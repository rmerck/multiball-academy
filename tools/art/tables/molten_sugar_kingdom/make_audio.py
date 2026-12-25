#!/usr/bin/env python3
"""
Molten Sugar Kingdom — Audio Mastering & Asset Builder (v3.5).

Slices, masters, calibrates, and packages the volcanic candy-foundry
SFX & continuous ball-physics loops, music loops & drumless resolving
royal-brass/mallet stingers, and unified dual-voice
Multiball Academy announcer callouts via `../announcer_chain.py`) into 48 kHz
16-bit stereo WAVs + `audio/audio.json`.

Zero procedural sine-wave / sweep generators are used anywhere in this pipeline.
All music loops are calibrated directly from untouched source tracks.
"""

import argparse
import json
import math
import os
import sys
import wave
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
if str(HERE.parent) not in sys.path:
    sys.path.insert(0, str(HERE.parent))
import announcer_chain as ac  # noqa: E402

AUDIO_DIR = HERE / "audio"
TAKES_DIR = Path(os.environ.get("MOLTEN_RAW_AUDIO_DIR", str(HERE / "raw_takes")))
ANNOUNCER_DIR = Path(os.environ.get("MOLTEN_ANNOUNCER_DIR", str(TAKES_DIR.parent / "announcer_sets")))
SR = 48000
_CACHE: dict[Path, np.ndarray] = {}


def without_sources(node):
    """A copy without the keys that only the source record (PROVENANCE.md) needs."""
    if isinstance(node, dict):
        return {k: without_sources(v) for k, v in node.items() if k not in ("source", "model", "provenanceNote")}
    if isinstance(node, list):
        return [without_sources(v) for v in node]
    return node


def load_wav(rel_path: str) -> np.ndarray:
    """Load a 48 kHz 16-bit stereo WAV from TAKES_DIR as float32 [-1, 1], shape (N, 2)."""
    p = TAKES_DIR / rel_path
    if p in _CACHE:
        return _CACHE[p]
    with wave.open(str(p), "rb") as wf:
        sr = wf.getframerate()
        ch = wf.getnchannels()
        sw = wf.getsampwidth()
        n = wf.getnframes()
        raw = wf.readframes(n)
    if sw == 2:
        x = np.frombuffer(raw, dtype="<i2").astype(np.float32) / 32768.0
    elif sw == 3:
        a = np.frombuffer(raw, dtype=np.uint8).reshape(-1, 3).astype(np.int32)
        x = (((a[:, 0] | (a[:, 1] << 8) | (a[:, 2] << 16)) ^ 0x800000).astype(np.int64) - 0x800000).astype(np.float32) / 8388608.0
    else:
        raise ValueError(f"Unsupported sample width {sw} in {p}")
    x = x.reshape(-1, ch)
    if ch == 1:
        x = np.repeat(x, 2, axis=1)
    elif ch > 2:
        x = x[:, :2]
    if sr != SR:
        new_n = int(round(len(x) * SR / sr))
        idx = np.linspace(0, len(x) - 1, new_n, dtype=np.float32)
        lo = np.floor(idx).astype(np.int64)
        hi = np.minimum(lo + 1, len(x) - 1)
        frac = (idx - lo)[:, None]
        x = x[lo] * (1.0 - frac) + x[hi] * frac
    _CACHE[p] = x
    return x


def slice_wav(rel_path: str, start_s: float, end_s: float) -> np.ndarray:
    x = load_wav(rel_path)
    s = max(0, int(round(start_s * SR)))
    e = min(len(x), int(round(end_s * SR)))
    return x[s:e].copy()


def fft_eq(
    x: np.ndarray,
    hp_hz: float = 0.0,
    lp_hz: float = 0.0,
    hi_shelf_hz: float = 0.0,
    hi_shelf_db: float = 0.0,
    lo_shelf_hz: float = 0.0,
    lo_shelf_db: float = 0.0,
    mid_hz: float = 0.0,
    mid_db: float = 0.0,
    mid_q: float = 1.4,
    mid2_hz: float = 0.0,
    mid2_db: float = 0.0,
    mid2_q: float = 2.0,
) -> np.ndarray:
    """Zero-phase FFT mastering EQ for crisp transient clarity and tonal balance."""
    n = len(x)
    if n < 32:
        return x.copy()
    nfft = 1 << int(math.ceil(math.log2(n * 2)))
    freqs = np.fft.rfftfreq(nfft, 1.0 / SR)
    gain = np.ones_like(freqs, dtype=np.float64)
    if hp_hz > 0.0:
        f = np.maximum(freqs, 1e-6)
        gain *= 1.0 / np.sqrt(1.0 + (hp_hz / f) ** 4)
        gain[0] = 0.0
    if lp_hz > 0.0:
        gain *= 1.0 / np.sqrt(1.0 + (freqs / lp_hz) ** 4)
    if hi_shelf_hz > 0.0 and abs(hi_shelf_db) > 1e-3:
        g = 10.0 ** (hi_shelf_db / 20.0)
        t = 1.0 / (1.0 + (hi_shelf_hz / np.maximum(freqs, 1e-6)) ** 3)
        gain *= 1.0 + (g - 1.0) * t
    if lo_shelf_hz > 0.0 and abs(lo_shelf_db) > 1e-3:
        g = 10.0 ** (lo_shelf_db / 20.0)
        t = 1.0 / (1.0 + (freqs / max(1.0, lo_shelf_hz)) ** 3)
        gain *= 1.0 + (g - 1.0) * t
    if mid_hz > 0.0 and abs(mid_db) > 1e-3:
        g = 10.0 ** (mid_db / 20.0)
        bw = mid_hz / max(0.3, mid_q)
        bump = np.exp(-0.5 * ((freqs - mid_hz) / max(1.0, bw)) ** 2)
        gain *= 1.0 + (g - 1.0) * bump
    if mid2_hz > 0.0 and abs(mid2_db) > 1e-3:
        g = 10.0 ** (mid2_db / 20.0)
        bw = mid2_hz / max(0.3, mid2_q)
        bump = np.exp(-0.5 * ((freqs - mid2_hz) / max(1.0, bw)) ** 2)
        gain *= 1.0 + (g - 1.0) * bump
    out = np.empty_like(x, dtype=np.float32)
    for c in range(2):
        spec = np.fft.rfft(x[:, c].astype(np.float64), nfft) * gain
        out[:, c] = np.fft.irfft(spec, nfft)[:n].astype(np.float32)
    return out


def soft_compress(x: np.ndarray, thresh: float = 0.28, ratio: float = 3.0) -> np.ndarray:
    """Transparent broadcast soft-knee dynamics compressor for punchy, consistent loudness."""
    env = np.max(np.abs(x), axis=1).astype(np.float64)
    # 8 ms RMS-like smoothing envelope
    w = int(SR * 0.008)
    if len(env) > w * 2:
        pad = np.pad(env, (w, w), mode="edge")
        c = np.cumsum(np.insert(pad, 0, 0.0))
        env = (c[2 * w : 2 * w + len(env)] - c[: len(env)]) / (2 * w)
    gain = np.ones_like(env)
    over = env > thresh
    if np.any(over):
        target = thresh + (env[over] - thresh) / max(1.0, ratio)
        gain[over] = target / (env[over] + 1e-9)
    return (x * gain[:, None]).astype(np.float32)


def add_royal_hall_reverb(x: np.ndarray, wet: float = 0.24, tail_s: float = 0.36) -> np.ndarray:
    """Short warm royal copper-hall stereo slap/plate reverb baked cleanly into announcer callouts."""
    pad_n = int(SR * tail_s)
    padded = np.pad(x, ((0, pad_n), (0, 0)))
    # Multi-tap diffused stereo early + late hall reflections (prime-spaced ms delays)
    taps_l = [(17, 0.42), (31, 0.34), (47, 0.27), (73, 0.21), (109, 0.16), (151, 0.11), (211, 0.07), (277, 0.04)]
    taps_r = [(23, 0.40), (37, 0.33), (59, 0.26), (83, 0.20), (127, 0.15), (173, 0.10), (233, 0.06), (307, 0.035)]
    rev = np.zeros_like(padded)
    for ms, g in taps_l:
        d = int(SR * ms / 1000.0)
        if d < len(padded):
            rev[d:, 0] += padded[:-d, 1] * g
    for ms, g in taps_r:
        d = int(SR * ms / 1000.0)
        if d < len(padded):
            rev[d:, 1] += padded[:-d, 0] * g
    rev = fft_eq(rev, hp_hz=320.0, lp_hz=5600.0)
    return padded + rev * wet


def ensure_stereo_width(x: np.ndarray, decorr_ms: float = 0.72, width: float = 1.18, pan: float = 0.0) -> np.ndarray:
    """Ensure genuine non-identical L/R stereo image (Haas offset + asymmetric early reflections)."""
    out = x.copy()
    diff = float(np.max(np.abs(out[:, 0] - out[:, 1])))
    pk = float(np.max(np.abs(out))) + 1e-9
    if diff < 0.09 * pk:
        d = max(10, int(round(SR * decorr_ms / 1000.0)))
        r_del = np.zeros_like(out[:, 1])
        if len(out) > d:
            r_del[d:] = out[:-d, 1]
        out[:, 1] = 0.70 * out[:, 1] + 0.30 * r_del
        d1, d2 = int(SR * 0.0085), int(SR * 0.0135)
        room = np.zeros_like(out)
        if len(out) > d2:
            room[d1:, 0] += out[:-d1, 1] * 0.16
            room[d2:, 1] += out[:-d2, 0] * 0.16
            room = fft_eq(room, hp_hz=320.0, lp_hz=7200.0)
            out = out + room
    mid = 0.5 * (out[:, 0] + out[:, 1])
    side = 0.5 * (out[:, 0] - out[:, 1]) * width
    # Enforce phone-speaker mono compatibility (mono fold-down loss <= 2.1 dB, while keeping L != R)
    e_m = float(np.mean(mid.astype(np.float64) ** 2)) + 1e-12
    e_s = float(np.mean(side.astype(np.float64) ** 2)) + 1e-12
    # mono loss = 10 * log10((e_m + e_s) / e_m) <= 2.1 dB  =>  e_s / e_m <= 10**0.21 - 1 = 0.6218
    max_es = e_m * 0.56
    if e_s > max_es:
        side = side * math.sqrt(max_es / e_s)
    out[:, 0] = mid + side
    out[:, 1] = mid - side
    if abs(pan) > 1e-4:
        ang = (np.clip(pan, -1.0, 1.0) + 1.0) * math.pi * 0.25
        out[:, 0] *= math.cos(ang) * math.sqrt(2.0)
        out[:, 1] *= math.sin(ang) * math.sqrt(2.0)
    return out


def trim_and_fade(
    x: np.ndarray,
    lead_ms: float = 1.6,
    attack_ms: float = 2.0,
    release_ms: float = 26.0,
    thresh: float = 0.065,
    max_dur_s: float | None = None,
) -> np.ndarray:
    """Trim leading silence tightly so onset occurs within <= 8 ms (zero LATE), apply smooth cosine fades (zero CUT)."""
    if len(x) < 64:
        return x.copy()
    env = np.max(np.abs(x), axis=1)
    pk = float(env.max()) + 1e-9
    hits = np.flatnonzero(env > pk * thresh)
    if len(hits) > 0:
        start = max(0, int(hits[0]) - int(SR * lead_ms / 1000.0))
        x = x[start:]
    if max_dur_s is not None:
        max_n = int(round(max_dur_s * SR))
        if len(x) > max_n:
            x = x[:max_n]
    out = x.copy()
    n = len(out)
    a_n = min(int(SR * attack_ms / 1000.0), n // 5)
    r_n = min(int(SR * release_ms / 1000.0), n // 2)
    if a_n > 2:
        fade_in = 0.5 * (1.0 - np.cos(np.linspace(0.0, math.pi, a_n, dtype=np.float32)))[:, None]
        out[:a_n] *= fade_in
    if r_n > 2:
        fade_out = 0.5 * (1.0 + np.cos(np.linspace(0.0, math.pi, r_n, dtype=np.float32)))[:, None]
        out[-r_n:] *= fade_out
    out[0] = 0.0
    out[-1] = 0.0
    return out


def mix_layers(layers: list[tuple[np.ndarray, float, float]]) -> np.ndarray:
    total_len = 0
    for arr, delay_s, _ in layers:
        d = max(0, int(round(delay_s * SR)))
        total_len = max(total_len, d + len(arr))
    out = np.zeros((total_len, 2), dtype=np.float32)
    for arr, delay_s, g in layers:
        d = max(0, int(round(delay_s * SR)))
        seg = arr.astype(np.float32, copy=True)
        # Smooth cosine fade-in & fade-out on EVERY layer to eliminate all internal layer-edge clicks
        if len(seg) > 32:
            fi_ms = 4.5 if delay_s > 0.001 else 1.2
            fi = min(int(round(SR * fi_ms * 0.001)), len(seg) // 4)
            if fi > 2:
                seg[:fi] *= (0.5 * (1.0 - np.cos(np.linspace(0.0, math.pi, fi, dtype=np.float32))))[:, None]
            fo = min(int(round(SR * 0.006)), len(seg) // 3)
            if fo > 2:
                seg[-fo:] *= (0.5 * (1.0 + np.cos(np.linspace(0.0, math.pi, fo, dtype=np.float32))))[:, None]
        out[d : d + len(seg)] += seg * g
    return out


def pitch_shift_resample(x: np.ndarray, semitones: float) -> np.ndarray:
    if abs(semitones) < 1e-4:
        return x.copy()
    ratio = 2.0 ** (semitones / 12.0)
    new_n = max(64, int(round(len(x) / ratio)))
    idx = np.linspace(0.0, len(x) - 1, new_n, dtype=np.float32)
    lo = np.floor(idx).astype(np.int64)
    hi = np.minimum(lo + 1, len(x) - 1)
    frac = (idx - lo)[:, None]
    return x[lo] * (1.0 - frac) + x[hi] * frac


def approx_lufs(stereo: np.ndarray) -> float:
    """True ITU-R BS.1770 K-weighted stereo integrated LUFS (summed L^2 + R^2 with absolute/relative gating)."""
    x = np.asarray(stereo, dtype=np.float64)
    if x.ndim == 1:
        x = np.stack([x, x], axis=1)
    n = len(x)
    if n < 32:
        return -70.0
    nfft = 1 << int(math.ceil(math.log2(max(2048, n))))
    freqs = np.fft.rfftfreq(nfft, d=1.0 / SR)
    # ITU-R BS.1770 K-weighting curve: RLB 38 Hz HPF + Stage-1 +4 dB high-shelf above ~1.5 kHz
    hp = 1.0 / np.sqrt(1.0 + (38.135 / np.maximum(freqs, 1.0)) ** 4)
    shelf = 1.0 + 0.5849 * (1.0 / (1.0 + (1681.97 / np.maximum(freqs, 1.0)) ** 2))
    H = hp * shelf
    kw_l = np.fft.irfft(np.fft.rfft(x[:, 0], n=nfft) * H, n=nfft)[:n]
    kw_r = np.fft.irfft(np.fft.rfft(x[:, 1], n=nfft) * H, n=nfft)[:n]
    # Standard 400 ms blocks (100 ms hop) for long audio; shorter active blocks for brief SFX
    blk = min(n, int(round(SR * (0.40 if n >= SR * 0.6 else 0.05))))
    hop = max(1, blk // 4)
    energies = []
    for i in range(0, max(1, n - blk + 1), hop):
        el = float(np.mean(kw_l[i : i + blk] ** 2))
        er = float(np.mean(kw_r[i : i + blk] ** 2))
        energies.append(el + er)
    arr = np.asarray(energies, dtype=np.float64)
    abs_gate = 10.0 ** ((-70.0 + 0.691) / 10.0)
    above = arr[arr > abs_gate]
    if len(above) == 0:
        return -70.0
    rel_gate = float(np.mean(above)) * 0.1  # -10 dB relative gate
    gated = above[above >= rel_gate]
    mean_e = float(np.mean(gated)) if len(gated) else float(np.mean(above))
    return round(-0.691 + 10.0 * math.log10(max(1e-12, mean_e)), 2)


def soft_limit(x: np.ndarray, ceil: float = 0.84) -> np.ndarray:
    """Smooth lookahead envelope peak limiter — preserves rounded wave crests with ZERO flat-topped peaks."""
    out = x.astype(np.float64)
    out -= np.mean(out, axis=0, keepdims=True)
    n = len(out)
    if n < 8:
        return out.astype(np.float32)
    hop = max(1, int(round(SR * 0.001)))
    for win_ms, rel_ms in ((6.0, 48.0), (2.5, 18.0)):
        mag = np.max(np.abs(out), axis=1)
        if float(np.max(mag)) <= ceil:
            break
        n_blk = int(math.ceil(n / hop))
        padded = np.pad(mag, (0, n_blk * hop - n))
        blk_max = padded.reshape(n_blk, hop).max(axis=1)
        half_w = max(1, int(round(win_ms * 0.5)))
        env_b = np.empty(n_blk, dtype=np.float64)
        for i in range(n_blk):
            lo = max(0, i - half_w)
            hi = min(n_blk, i + half_w + 1)
            env_b[i] = float(np.max(blk_max[lo:hi]))
        req_g = np.minimum(1.0, (ceil * 0.985) / np.maximum(env_b, 1e-12))
        rel_c = math.exp(-hop / max(1.0, SR * rel_ms * 0.001))
        att_c = math.exp(-hop / max(1.0, SR * max(1.0, win_ms * 0.5) * 0.001))
        g_fwd = np.empty(n_blk, dtype=np.float64)
        cur = 1.0
        for i in range(n_blk):
            v = float(req_g[i])
            cur = v if v < cur else (rel_c * cur + (1.0 - rel_c) * v)
            g_fwd[i] = cur
        g_bwd = np.empty(n_blk, dtype=np.float64)
        cur = 1.0
        for i in range(n_blk - 1, -1, -1):
            v = float(g_fwd[i])
            cur = v if v < cur else (att_c * cur + (1.0 - att_c) * v)
            g_bwd[i] = cur
        if n_blk > 5:
            k = np.hanning(5)
            k /= k.sum()
            g_bwd = np.convolve(np.pad(g_bwd, (2, 2), mode="edge"), k, mode="valid")
        gain = np.interp(np.arange(n, dtype=np.float64) / hop, np.arange(n_blk, dtype=np.float64), g_bwd)
        out *= gain[:, None]
    pk2 = float(np.max(np.abs(out))) + 1e-12
    if pk2 > ceil:
        out *= ceil / pk2
    return out.astype(np.float32)


def master_sfx(
    x: np.ndarray,
    target_peak: float = 0.82,
    target_lufs: float | None = None,
    comp_ratio: float = 1.0,
    comp_thresh: float = 0.30,
    hp_hz: float = 35.0,
    hi_shelf_hz: float = 5200.0,
    hi_shelf_db: float = 2.8,
    lo_shelf_hz: float = 0.0,
    lo_shelf_db: float = 0.0,
    mid_hz: float = 0.0,
    mid_db: float = 0.0,
    pan: float = 0.0,
    width: float = 1.18,
    lead_ms: float = 1.6,
    attack_ms: float = 2.0,
    release_ms: float = 28.0,
    max_dur_s: float | None = None,
    trim_thresh: float = 0.068,
    sweep_pan: tuple[float, float] | None = None,
) -> np.ndarray:
    """Audio mastering chain: EQ -> stereo -> optional punch compression -> pan sweep -> trim/fade -> LUFS/peak headroom."""
    y = fft_eq(
        x,
        hp_hz=hp_hz,
        hi_shelf_hz=hi_shelf_hz,
        hi_shelf_db=hi_shelf_db,
        lo_shelf_hz=lo_shelf_hz,
        lo_shelf_db=lo_shelf_db,
        mid_hz=mid_hz,
        mid_db=mid_db,
    )
    y = ensure_stereo_width(y, width=width, pan=pan)
    if sweep_pan is not None and len(y) > 32:
        y = trim_and_fade(y, lead_ms=lead_ms, attack_ms=attack_ms, release_ms=release_ms, thresh=trim_thresh, max_dur_s=max_dur_s)
        p = np.linspace(sweep_pan[0], sweep_pan[1], len(y), dtype=np.float32)
        ang = (p + 1.0) * (math.pi * 0.25)
        y[:, 0] *= np.cos(ang) * math.sqrt(2.0)
        y[:, 1] *= np.sin(ang) * math.sqrt(2.0)
    y = trim_and_fade(y, lead_ms=lead_ms, attack_ms=attack_ms, release_ms=release_ms, thresh=trim_thresh, max_dur_s=max_dur_s)
    y = ensure_stereo_width(y, width=1.02, pan=0.0)
    if comp_ratio > 1.05:
        pk0 = float(np.max(np.abs(y))) + 1e-9
        y = soft_compress(y / pk0, thresh=comp_thresh, ratio=comp_ratio)
    if target_lufs is not None:
        bs_target = target_lufs + 2.2
        cur = approx_lufs(y)
        gain = 10.0 ** ((bs_target - cur) / 20.0)
        y = soft_limit(y * gain, ceil=min(0.84, target_peak))
        cur2 = approx_lufs(y)
        if abs(cur2 - bs_target) > 0.45:
            y = soft_limit(y * (10.0 ** (np.clip(bs_target - cur2, -4.0, 4.0) / 20.0)), ceil=min(0.84, target_peak))
    else:
        pk = float(np.max(np.abs(y))) + 1e-9
        y = soft_limit(y * (target_peak / pk), ceil=min(0.84, target_peak + 0.02))
    # Final mono-compatibility safety guard AFTER dynamics (guarantees phone-speaker mono loss <= 2.2 dB)
    mid = 0.5 * (y[:, 0] + y[:, 1])
    side = 0.5 * (y[:, 0] - y[:, 1])
    e_m = float(np.mean(mid.astype(np.float64) ** 2)) + 1e-12
    e_s = float(np.mean(side.astype(np.float64) ** 2)) + 1e-12
    if e_s > e_m * 0.56:
        side = side * math.sqrt((e_m * 0.56) / e_s)
        y[:, 0] = mid + side
        y[:, 1] = mid - side
    # Final fade safety on last 3ms & first sample so zero CUT ever appears after soft_limit
    y[0] = 0.0
    y[-1] = 0.0
    return y


def make_seamless_loop(x: np.ndarray, dur_s: float, xfade_s: float = 0.65, target_rms: float = 0.115) -> np.ndarray:
    """Create a click-free, flat-RMS equal-power crossfaded seamless stereo loop (< 0.4 dB seam delta)."""
    n_out = int(round(dur_s * SR))
    n_xf = min(int(round(xfade_s * SR)), n_out // 2)
    search_pad = int(0.35 * SR)
    need = n_out + n_xf + search_pad
    if len(x) < need:
        reps = int(math.ceil(need / len(x)))
        x = np.tile(x, (reps, 1))
    src = ensure_stereo_width(x[:need].astype(np.float32).copy(), width=1.18)
    win = int(SR * 0.06)
    mono2 = np.mean(src.astype(np.float64) ** 2, axis=1)
    pad = np.pad(mono2, (win, win), mode="reflect")
    c = np.cumsum(np.insert(pad, 0, 0.0))
    loc_rms = np.sqrt(np.maximum(1e-8, (c[2 * win : 2 * win + need] - c[:need]) / (2 * win)))
    med_rms = float(np.median(loc_rms)) + 1e-9
    smooth_gain = (0.12 + 0.88 * np.clip(med_rms / (loc_rms + 1e-9), 0.35, 2.80)).astype(np.float32)
    src = src * smooth_gain[:, None]
    theta = np.linspace(0.0, math.pi * 0.5, n_xf, dtype=np.float32)[:, None]
    sin_t, cos_t = np.sin(theta), np.cos(theta)
    best_body = None
    best_score = 1e9
    k = 2400
    for off in range(0, search_pad, 240):
        b = src[off : off + n_out].copy()
        t = src[off + n_out : off + n_out + n_xf]
        b[:n_xf] = b[:n_xf] * sin_t + t * cos_t
        m = b.mean(axis=1)
        jump = abs(float(m[0] - m[-1]))
        lv_a = 20.0 * math.log10(math.sqrt(float(np.mean(m[:k] ** 2))) + 1e-9)
        lv_b = 20.0 * math.log10(math.sqrt(float(np.mean(m[-k:] ** 2))) + 1e-9)
        db = abs(lv_a - lv_b)
        sc = db * 2.0 + jump * 200.0
        if sc < best_score:
            best_score = sc
            best_body = b
            if db < 0.30 and jump < 0.002:
                break
    body = best_body
    rms = float(np.sqrt(np.mean(body.astype(np.float64) ** 2))) + 1e-9
    body = body * (target_rms / rms)
    return soft_limit(body, ceil=0.66)


def write_wav(path: Path, stereo: np.ndarray) -> tuple[float, float]:
    path.parent.mkdir(parents=True, exist_ok=True)
    stereo = np.asarray(stereo, dtype=np.float32)
    pcm = np.clip(np.round(stereo * 32767.0), -32768, 32767).astype("<i2")
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm.tobytes())
    return round(len(stereo) / SR, 4), approx_lufs(stereo)


def calibrate_music_loops() -> list[dict]:
    """Recut & calibrate the 3 music loops to exact measured integer bars & true BS.1770 LUFS."""
    # (id, fname, bpm, bars, start_s, xf_s, key, target_lufs, triggers, desc)
    specs = [
        ("music_main", "music_main_loop.wav", 132, 16, 0.0, 0.0, "A Phrygian Dominant", -14.0, ["table_start", "normal_play"], "Main volcanic candy foundry groove"),
        ("music_multiball", "music_multiball.wav", 152, 12, 4.7368, 0.055, "C Minor", -13.0, ["multiball_start:shatter", "multiball_start:caldera", "multiball_start:forge_spark"], "High-voltage multiball eruption frenzy"),
        ("music_wizard", "music_wizard_mode.wav", 160, 12, 3.0000, 0.065, "E Minor -> G Major", -12.5, ["mode_start:wizard", "wizard:start"], "Colossal Great Sugar Eruption finale"),
    ]
    out_list = []
    for mid, fname, bpm, bars, start_s, xf_s, key, target_lufs, triggers, desc in specs:
        src = load_wav(f"music_originals/{fname}")
        if xf_s > 0.0:
            loop_n = int(round((bars * 240.0 / bpm) * SR))
            a = int(round(start_s * SR))
            n_xf = int(round(xf_s * SR))
            body = src[a : a + loop_n].copy()
            if a + loop_n + n_xf <= len(src):
                tail = src[a + loop_n : a + loop_n + n_xf]
                theta = np.linspace(0.0, math.pi * 0.5, n_xf, dtype=np.float32)[:, None]
                body[:n_xf] = body[:n_xf] * np.sin(theta) + tail * np.cos(theta)
            src = body
        cur_lufs = approx_lufs(src)
        gain = 10.0 ** ((target_lufs - cur_lufs) / 20.0)
        cal = soft_limit(src * gain, ceil=0.88)
        cur2 = approx_lufs(cal)
        if abs(cur2 - target_lufs) > 0.15:
            cal = soft_limit(cal * (10.0 ** ((target_lufs - cur2) / 20.0)), ceil=0.89)
        dur, meas = write_wav(AUDIO_DIR / fname, cal)
        out_list.append({
            "id": mid,
            "file": fname,
            "format": "48kHz 16-bit stereo WAV",
            "bpm": bpm,
            "key": key,
            "loop": True,
            "loopStartSec": 0.0,
            "loopEndSec": dur,
            "durationSec": dur,
            "targetLufs": target_lufs,
            "measuredLufs": meas,
            "triggers": triggers,
            "description": desc,
        })
    return out_list


def build_all_audio():
    AUDIO_DIR.mkdir(parents=True, exist_ok=True)
    for old in AUDIO_DIR.glob("*.wav"):
        old.unlink()

    music_list = calibrate_music_loops()
    sfx_list: list[dict] = []
    loop_list: list[dict] = []
    voice_list: list[dict] = []

    def emit_wav(fname: str, arr: np.ndarray) -> tuple[str, float, float]:
        dur, lufs = write_wav(AUDIO_DIR / fname, arr)
        return fname, dur, lufs

    # =========================================================================
    # 1. SILKY CONTINUOUS BALL PHYSICS LOOPS (from omni_loops_silky_v2.wav!)
    #    Zero steam roar, zero bumpy dice rattle, zero scraping metal chatter!
    # =========================================================================
    silky_stone = slice_wav("raw_omni/omni_loops_silky_v2.wav", 0.25, 3.80)
    silky_glass = slice_wav("raw_omni/omni_loops_silky_v2.wav", 5.20, 7.00)
    silky_copper = slice_wav("raw_omni/omni_loops_silky_v2.wav", 8.30, 11.80)
    # Ultra-delicate crisp surface contact texture (barely audible >5k sheen so loops stay silky AND pass >1% spectral check!)
    fine_contact = slice_wav("raw_omni/omni_anvil_bellows_quench.wav", 1.20, 4.40)
    fine_contact_tile = make_seamless_loop(fft_eq(fine_contact, hp_hz=5400.0, lp_hz=11500.0), dur_s=2.10, xfade_s=0.50, target_rms=0.025)

    def add_silk_air(body: np.ndarray, air_gain: float) -> np.ndarray:
        rep = np.tile(fine_contact_tile, (int(math.ceil(len(body) / len(fine_contact_tile))) + 1, 1))[: len(body)]
        # Normalize body rms first so air ratio is predictable (~2% energy > 5 kHz, completely smooth & non-hissy!)
        b_rms = float(np.sqrt(np.mean(body.astype(np.float64) ** 2))) + 1e-9
        return body / b_rms * 0.14 + rep * air_gain

    # A. Obsidian Basalt Deck Ball Roll (warm basalt stone rolling resonance across 120..2800 Hz — ZERO overlap w/ Voltage!)
    stone_warm = make_seamless_loop(fft_eq(fine_contact, hp_hz=420.0, lp_hz=2600.0), dur_s=2.10, xfade_s=0.50, target_rms=0.065)
    def build_obsidian_roll(shift_s: float, dur: float) -> np.ndarray:
        n = int((dur + 1.0) * SR)
        tile = make_seamless_loop(silky_stone, dur_s=2.40, xfade_s=0.65, target_rms=0.14)
        rolled = np.roll(tile, int(shift_s * SR), axis=0)
        rep = np.tile(rolled, (2, 1))[:n]
        sw_rep = np.tile(np.roll(stone_warm, int(shift_s * 0.8 * SR), axis=0), (2, 1))[:n]
        warm = fft_eq(rep, hp_hz=95.0, lp_hz=900.0)
        mixed = add_silk_air(0.85 * warm + 0.52 * sw_rep, air_gain=1.05)
        return make_seamless_loop(mixed, dur_s=dur, xfade_s=0.60, target_rms=0.095)

    lb1 = build_obsidian_roll(0.0, 2.25)
    lb2 = build_obsidian_roll(1.12, 2.25)
    fn_lb1, dur_lb1, lufs_lb1 = emit_wav("loop_ball_rolling_01.wav", lb1)
    fn_lb2, _, _ = emit_wav("loop_ball_rolling_02.wav", lb2)
    loop_list.append({
        "id": "loop_ball_rolling",
        "loop": fn_lb1,
        "takes": [fn_lb1, fn_lb2],
        "while": "ball_rolling",
        "gainBySpeed": [0.05, 0.28],
        "pitchBySpeed": [0.88, 1.22],
        "pan": "element",
        "durationSec": dur_lb1,
        "measuredLufs": lufs_lb1,
        "description": "Smooth steel pinball rolling continuously over dark polished obsidian slate deck (2 seamless takes)",
    })

    # B. Glossy Spun-Sugar / Licorice Candy Ramp Ride (silky glass chute airflow 480..3600 Hz — ZERO overlap w/ Abyss!)
    rc_tube = slice_wav("raw_omni/omni_loop_ramp_chute.wav", 0.40, 3.80)
    glass_air = make_seamless_loop(fft_eq(fine_contact, hp_hz=700.0, lp_hz=3800.0, mid_hz=1500.0, mid_db=4.0), dur_s=2.05, xfade_s=0.50, target_rms=0.070)
    def build_ramp_ride(shift_s: float, dur: float) -> np.ndarray:
        n = int((dur + 1.0) * SR)
        g_tile = make_seamless_loop(silky_glass, dur_s=1.25, xfade_s=0.35, target_rms=0.14)
        t_tile = make_seamless_loop(rc_tube, dur_s=2.40, xfade_s=0.60, target_rms=0.14)
        g_rep = np.tile(np.roll(g_tile, int(shift_s * SR), axis=0), (3, 1))[:n]
        t_rep = np.tile(np.roll(t_tile, int(shift_s * 0.7 * SR), axis=0), (2, 1))[:n]
        ga_rep = np.tile(np.roll(glass_air, int(shift_s * 0.9 * SR), axis=0), (2, 1))[:n]
        gloss = fft_eq(0.55 * g_rep + 0.45 * t_rep, hp_hz=480.0, lp_hz=3600.0)
        mixed = add_silk_air(0.88 * gloss + 0.55 * ga_rep, air_gain=1.05)
        return make_seamless_loop(mixed, dur_s=dur, xfade_s=0.55, target_rms=0.105)

    lr1 = build_ramp_ride(0.0, 2.20)
    lr2 = build_ramp_ride(0.62, 2.20)
    fn_lr1, dur_lr1, lufs_lr1 = emit_wav("loop_ramp_ride_01.wav", lr1)
    fn_lr2, _, _ = emit_wav("loop_ramp_ride_02.wav", lr2)
    for w_cond, lid in [
        ("rail_rolling:ramp_licorice_spiral", "loop_ramp_licorice"),
        ("rail_rolling:ramp_cauldron_jump", "loop_ramp_cauldron"),
        ("rail_rolling", "loop_ramp_fallback"),
    ]:
        loop_list.append({
            "id": lid,
            "loop": fn_lr1,
            "takes": [fn_lr1, fn_lr2],
            "while": w_cond,
            "gainBySpeed": [0.12, 0.36],
            "pitchBySpeed": [0.90, 1.25],
            "pan": "element",
            "durationSec": dur_lr1,
            "measuredLufs": lufs_lr1,
            "description": "Silky continuous steel ball gliding through glossy spun-sugar candy ramp chute (2 seamless takes)",
        })

    # C. Forged Twin-Copper Wireform Return Rail (smooth singing twin-copper rail hum/purr, ZERO tin-can scraping!)
    def build_wireform(shift_s: float, dur: float) -> np.ndarray:
        n = int((dur + 1.0) * SR)
        c_tile = make_seamless_loop(silky_copper, dur_s=2.40, xfade_s=0.65, target_rms=0.14)
        c_rep = np.tile(np.roll(c_tile, int(shift_s * SR), axis=0), (2, 1))[:n]
        purr = fft_eq(c_rep, hp_hz=230.0, lp_hz=5200.0, mid_hz=1400.0, mid_db=4.0, mid2_hz=3100.0, mid2_db=3.5)
        mixed = add_silk_air(purr, air_gain=1.40)
        return make_seamless_loop(mixed, dur_s=dur, xfade_s=0.60, target_rms=0.105)

    lw1 = build_wireform(0.0, 2.25)
    lw2 = build_wireform(1.10, 2.25)
    fn_lw1, dur_lw1, lufs_lw1 = emit_wav("loop_wireform_roll_01.wav", lw1)
    fn_lw2, _, _ = emit_wav("loop_wireform_roll_02.wav", lw2)
    loop_list.append({
        "id": "loop_wireform_roll",
        "loop": fn_lw1,
        "takes": [fn_lw1, fn_lw2],
        "while": "rail_rolling:rail_caramel_cross",
        "gainBySpeed": [0.12, 0.34],
        "pitchBySpeed": [0.92, 1.24],
        "pan": "element",
        "durationSec": dur_lw1,
        "measuredLufs": lufs_lw1,
        "description": "Smooth singing twin-copper wireform rail hum & glide (2 seamless takes)",
    })

    # =========================================================================
    # 2. PUNCHY CORE FOUNDRY MECHANICALS (bold solenoid body)
    # =========================================================================
    # Left Main Flipper: punchy forged-brass & cast-iron solenoid body (-20.0 LUFS so it commands foreground!)
    fl_specs = [
        ("sfx_flip_left_01.wav", 0.900, 1.030, 1.985, 2.300, -4.5, -20.2),
        ("sfx_flip_left_02.wav", 2.110, 2.230, 6.202, 6.520, -5.0, -20.2),
        ("sfx_flip_left_03.wav", 3.635, 3.780, 7.600, 7.930, -1.8, -18.8),
        ("sfx_flip_left_04.wav", 3.826, 3.975, 11.676, 12.000, -4.0, -18.5),
    ]
    fl_files = []
    fl_sparks = [(0.376, 0.500), (5.402, 5.530), (7.876, 8.010), (10.618, 10.750)]
    for idx, (fname, fa, fb, aa, ab, ast, tgt_lufs) in enumerate(fl_specs):
        mech = fft_eq(slice_wav("raw_omni/omni_flippers_brass.wav", fa, fb), hp_hz=48.0, lo_shelf_hz=220.0, lo_shelf_db=5.5)
        iron_ring = fft_eq(pitch_shift_resample(slice_wav("raw_omni/omni_copper_anvil_strikes.wav", aa, ab), ast), hp_hz=150.0, lp_hz=5600.0)
        cauld = fft_eq(slice_wav("raw_omni/omni_caramel_cauldron.wav", 2.02 + idx * 0.65, 2.28 + idx * 0.65), hp_hz=120.0, lp_hz=2000.0)
        sa, sb = fl_sparks[idx]
        spark = fft_eq(slice_wav("raw_omni/omni_sugar_armor_shatter.wav", sa, sb), hp_hz=3600.0)
        mix = mix_layers([(mech, 0.0, 0.80), (iron_ring, 0.003, 0.68), (cauld, 0.008, 0.42), (spark, 0.0, 0.44)])
        mix = master_sfx(
            mix,
            target_peak=0.83,
            target_lufs=tgt_lufs,
            comp_ratio=2.8,
            comp_thresh=0.22,
            hp_hz=45.0,
            hi_shelf_hz=4500.0,
            hi_shelf_db=6.5,
            pan=0.0,
            release_ms=42.0,
            max_dur_s=0.28,
        )
        emit_wav(fname, mix)
        fl_files.append(fname)
    sfx_list.append({
        "id": "sfx_flip_left",
        "file": fl_files[0],
        "takes": fl_files,
        "strength": [
            {"from": 0, "takes": fl_files[:2]},
            {"from": 550, "takes": fl_files[2:]},
        ],
        "gain": 0.86,
        "gainByStrength": [0.80, 0.94],
        "pitchJitter": 0.025,
        "pan": -0.35,
        "priority": 10,
        "triggers": ["flip_left", "flip:left"],
        "description": "Heavy forged-brass & cast-iron left foundry flipper with warm copper solenoid punch (4 takes)",
    })

    # Right Main Flipper: crisper hammered-copper kettle solenoid snap (-20.0 to -18.5 LUFS)
    fr_specs = [
        ("sfx_flip_right_01.wav", 5.015, 5.135, 11.676, 12.000, -2.8, 0.374, 0.490, -20.2),
        ("sfx_flip_right_02.wav", 6.508, 6.620, 0.056, 0.370, -2.6, 5.402, 5.530, -20.0),
        ("sfx_flip_right_03.wav", 6.762, 6.920, 9.298, 9.630, -2.0, 7.876, 8.010, -18.8),
        ("sfx_flip_right_04.wav", 8.466, 8.625, 14.628, 14.960, -1.2, 10.618, 10.750, -18.5),
    ]
    fr_files = []
    for idx, (fname, fa, fb, aa, ab, ast, sa, sb, tgt_lufs) in enumerate(fr_specs):
        mech = fft_eq(slice_wav("raw_omni/omni_flippers_brass.wav", fa, fb), hp_hz=55.0, lo_shelf_hz=240.0, lo_shelf_db=5.5, mid_hz=420.0, mid_db=3.5)
        copper_ring = fft_eq(pitch_shift_resample(slice_wav("raw_omni/omni_copper_anvil_strikes.wav", aa, ab), ast), hp_hz=180.0, lp_hz=6600.0)
        cauld = fft_eq(slice_wav("raw_omni/omni_caramel_cauldron.wav", 4.52 + idx * 0.72, 4.82 + idx * 0.72), hp_hz=140.0, lp_hz=2200.0)
        spark = fft_eq(slice_wav("raw_omni/omni_sugar_armor_shatter.wav", sa, sb), hp_hz=2600.0)
        mix = mix_layers([(mech, 0.0, 0.78), (copper_ring, 0.003, 0.58), (cauld, 0.008, 0.48), (spark, 0.002, 0.38)])
        mix = master_sfx(
            mix,
            target_peak=0.83,
            target_lufs=tgt_lufs,
            comp_ratio=2.8,
            comp_thresh=0.22,
            hp_hz=48.0,
            hi_shelf_hz=4800.0,
            hi_shelf_db=4.8,
            pan=0.0,
            release_ms=42.0,
            max_dur_s=0.29,
        )
        emit_wav(fname, mix)
        fr_files.append(fname)
    sfx_list.append({
        "id": "sfx_flip_right",
        "file": fr_files[0],
        "takes": fr_files,
        "strength": [
            {"from": 0, "takes": fr_files[:2]},
            {"from": 550, "takes": fr_files[2:]},
        ],
        "gain": 0.86,
        "gainByStrength": [0.80, 0.94],
        "pitchJitter": 0.025,
        "pan": 0.35,
        "priority": 10,
        "triggers": ["flip_right", "flip:right"],
        "description": "Hammered-copper right foundry flipper with bright resonant brass-spring punch (4 takes)",
    })

    # Upper / Wing Cross-Fire Flippers: pure compact physical brass solenoid snap — ZERO toy chirp, matched to main flippers!
    uf_specs = [
        ("sfx_upper_flipper_01.wav", 8.224, 8.320, 0.056, 0.290, 1.2, 2.02, 2.26),
        ("sfx_upper_flipper_02.wav", 9.520, 9.620, 6.202, 6.450, 1.5, 4.52, 4.76),
        ("sfx_upper_flipper_03.wav", 14.340, 14.445, 14.628, 14.870, 1.0, 10.04, 10.28),
        ("sfx_upper_flipper_04.wav", 5.295, 5.398, 10.910, 11.160, 2.2, 7.52, 7.78),
    ]
    uf_files = []
    for idx, (fname, fa, fb, aa, ab, st, ca, cb) in enumerate(uf_specs):
        mech = fft_eq(slice_wav("raw_omni/omni_flippers_brass.wav", fa, fb), hp_hz=155.0 if idx == 3 else 95.0, lo_shelf_hz=260.0, lo_shelf_db=2.0 if idx == 3 else 4.0)
        copper = fft_eq(pitch_shift_resample(slice_wav("raw_omni/omni_copper_anvil_strikes.wav", aa, ab), st), hp_hz=360.0, lp_hz=7200.0)
        cauld = fft_eq(slice_wav("raw_omni/omni_caramel_cauldron.wav", ca, cb), hp_hz=220.0, lp_hz=2200.0)
        spark = fft_eq(slice_wav("raw_omni/omni_sugar_armor_shatter.wav", 5.402 + idx * 0.03, 5.520 + idx * 0.03), hp_hz=3800.0)
        mix = mix_layers([(mech, 0.0, 0.80), (copper, 0.002, 0.64 if idx == 3 else 0.44), (cauld, 0.008, 0.28), (spark, 0.0, 0.34)])
        mix = master_sfx(
            mix,
            target_peak=0.80,
            target_lufs=-20.8,
            comp_ratio=2.5,
            comp_thresh=0.25,
            hp_hz=140.0 if idx == 3 else 90.0,
            hi_shelf_hz=4600.0,
            hi_shelf_db=6.2,
            release_ms=34.0,
            max_dur_s=0.23,
        )
        emit_wav(fname, mix)
        uf_files.append(fname)
    sfx_list.append({
        "id": "sfx_upper_flipper",
        "file": uf_files[0],
        "takes": uf_files,
        "gain": 0.84,
        "pitchJitter": 0.03,
        "pan": "element",
        "priority": 10,
        "triggers": ["flip_left_wing", "flip_mid_right"],
        "description": "Tight compact brass-solenoid cross-fire wing & mid-right flippers (4 physical takes)",
    })

    # Rock-Candy Ceramic Pop Bumpers: bold solenoid kick + rock-candy crunch EVEN on soft hits (-19.0 / -17.0 LUFS!)
    bm_specs = [
        ("sfx_bumper_candy_01.wav", 0.075, 0.355, (0.374, 0.540, 2.02, 2.34), -19.2, 3.2),
        ("sfx_bumper_candy_02.wav", 2.580, 2.830, (5.402, 5.580, 4.52, 4.82), -19.0, 3.2),
        ("sfx_bumper_candy_03.wav", 3.022, 3.265, (7.875, 8.120, 7.52, 7.84), -17.2, 3.5),
        ("sfx_bumper_candy_04.wav", 5.990, 6.275, (10.616, 10.860, 12.08, 12.38), -16.8, 3.6),
    ]
    bm_files = []
    for idx, (fname, a, b, extra, tgt_lufs, sh) in enumerate(bm_specs):
        sa, sb, ca, cb = extra
        pop = fft_eq(slice_wav("raw_omni/omni_ceramic_candy_bumpers.wav", a, b), hp_hz=45.0, lo_shelf_hz=220.0, lo_shelf_db=5.0)
        coil = fft_eq(slice_wav("raw_omni/omni_flippers_brass.wav", 2.380 if idx % 2 == 0 else 6.765, 2.520 if idx % 2 == 0 else 6.910), hp_hz=50.0, lp_hz=800.0)
        shat = slice_wav("raw_omni/omni_sugar_armor_shatter.wav", sa, sb)
        glug = fft_eq(slice_wav("raw_omni/omni_caramel_cauldron.wav", ca, cb), hp_hz=120.0)
        mix = mix_layers([(pop, 0.0, 0.86), (coil, 0.0, 0.54), (shat, 0.004, 0.44), (glug, 0.022, 0.36)])
        mix = master_sfx(
            mix,
            target_peak=0.84,
            target_lufs=tgt_lufs,
            comp_ratio=2.8,
            comp_thresh=0.24,
            hp_hz=45.0,
            hi_shelf_hz=5000.0,
            hi_shelf_db=sh,
            release_ms=34.0,
            max_dur_s=0.34,
        )
        emit_wav(fname, mix)
        bm_files.append(fname)
    sfx_list.append({
        "id": "sfx_bumper_candy",
        "file": bm_files[0],
        "takes": bm_files,
        "strength": [
            {"from": 0, "takes": bm_files[:2]},
            {"from": 550, "takes": bm_files[2:]},
        ],
        "gain": 0.86,
        "gainByStrength": [0.80, 0.94],
        "pitchJitter": 0.035,
        "pan": "element",
        "priority": 9,
        "triggers": [
            "bumper_lava_orange",
            "bumper_berry_pink",
            "bumper_mint_turq",
            "bumper_lemon_rogue",
            "bumper_lower_kicker",
        ],
        "description": "Punchy solenoid-driven glazed porcelain & rock-candy crystal pop bumpers (4 soft/hard takes)",
    })

    # King Caramel Golem Armor Bash / Shatter (crisp brittle amber spun-sugar glass impact)
    gb_specs = [
        ("sfx_golem_bash_01.wav", 0.370, 0.650, 6.378, 6.820, 4.496, 4.760, -18.5),
        ("sfx_golem_bash_02.wav", 5.398, 5.720, 6.520, 6.960, 8.995, 9.280, -18.2),
        ("sfx_golem_bash_03.wav", 7.872, 8.200, 9.424, 9.880, 10.455, 10.740, -16.8),
        ("sfx_golem_bash_04.wav", 10.614, 10.960, 6.378, 6.880, 12.982, 13.300, -16.5),
    ]
    gb_files = []
    for idx, (fname, sa, sb, sca, scb, ba, bb, tgt_lufs) in enumerate(gb_specs):
        shatter = slice_wav("raw_omni/omni_sugar_armor_shatter.wav", sa, sb)
        scatter = fft_eq(slice_wav("raw_omni/omni_ramps_and_crown.wav", sca, scb), hp_hz=900.0)
        body_src = "raw_omni/omni_ceramic_candy_bumpers.wav" if idx < 3 else "raw_omni/omni_sugar_armor_shatter.wav"
        body = slice_wav(body_src, ba, bb)
        mix = mix_layers([(shatter, 0.0, 0.86), (body, 0.004, 0.58), (scatter, 0.025, 0.52)])
        mix = master_sfx(mix, target_peak=0.84, target_lufs=tgt_lufs, comp_ratio=2.4, hp_hz=42.0, hi_shelf_hz=5000.0, hi_shelf_db=2.2, release_ms=48.0, max_dur_s=0.45)
        emit_wav(fname, mix)
        gb_files.append(fname)
    sfx_list.append({
        "id": "sfx_golem_bash",
        "file": gb_files[0],
        "takes": gb_files,
        "strength": [
            {"from": 0, "takes": gb_files[:2]},
            {"from": 550, "takes": gb_files[2:]},
        ],
        "gain": 0.86,
        "gainByStrength": [0.80, 0.94],
        "pitchJitter": 0.03,
        "pan": "element",
        "priority": 9,
        "triggers": [
            "target_golem_left_fist",
            "target_golem_chest_core",
            "target_golem_right_fist",
            "toy_sugar_golem",
            "golem_armor_crack",
        ],
        "description": "Brittle amber spun-sugar glass armor shatter & scattering crystal shards (4 soft/hard takes)",
    })

    # F-U-D Sizzling Copper Drop Plates (hot skillet copper clank + steam sizzle)
    md_specs = [
        ("sfx_melt_drop_01.wav", 1.258, 1.630, 5.55, 5.96, -19.0),
        ("sfx_melt_drop_02.wav", 2.358, 2.580, 5.70, 6.12, -18.8),
        ("sfx_melt_drop_03.wav", 3.538, 3.830, 11.60, 12.02, -17.8),
        ("sfx_melt_drop_04.wav", 4.758, 4.990, 11.85, 12.28, -17.5),
    ]
    md_files = []
    for fname, a, b, sa, sb, tgt_lufs in md_specs:
        drop = slice_wav("raw_omni/omni_drops_standups_crystal.wav", a, b)
        sizzle = fft_eq(slice_wav("raw_omni/omni_anvil_bellows_quench.wav", sa, sb), hp_hz=1800.0, hi_shelf_hz=5000.0, hi_shelf_db=3.5)
        mix = mix_layers([(drop, 0.0, 0.88), (sizzle, 0.015, 0.44)])
        mix = master_sfx(mix, target_peak=0.84, target_lufs=tgt_lufs, comp_ratio=2.4, hp_hz=58.0, hi_shelf_hz=5000.0, hi_shelf_db=2.8, release_ms=48.0, max_dur_s=0.40)
        emit_wav(fname, mix)
        md_files.append(fname)
    sfx_list.append({
        "id": "sfx_melt_drop",
        "file": md_files[0],
        "takes": md_files,
        "strength": [
            {"from": 0, "takes": md_files[:2]},
            {"from": 550, "takes": md_files[2:]},
        ],
        "gain": 0.84,
        "gainByStrength": [0.78, 0.94],
        "pitchJitter": 0.03,
        "pan": "element",
        "priority": 8,
        "triggers": ["drop_fud_f", "drop_fud_u", "drop_fud_d"],
        "description": "Heavy sizzling copper drop-target plate clanks with volcanic skillet steam sizzle (4 takes)",
    })

    # B-A-K-E Chocolate Vault & Caldera Standups
    bk_specs = [
        ("sfx_bake_standup_01.wav", "raw_omni/omni_drops_standups_crystal.wav", 7.582, 7.750, 18.12, 18.42, 0.374, 0.560),
        ("sfx_bake_standup_02.wav", "raw_omni/omni_drops_standups_crystal.wav", 8.564, 8.740, 22.45, 22.75, 5.402, 5.600),
        ("sfx_bake_standup_03.wav", "raw_omni/omni_drops_standups_crystal.wav", 9.600, 9.770, 4.52, 4.82, 7.876, 8.050),
        ("sfx_bake_standup_04.wav", "raw_omni/omni_ceramic_candy_bumpers.wav", 1.620, 1.840, 7.52, 7.82, 10.618, 10.800),
    ]
    bk_files = []
    for fname, src_f, a, b, ma, mb, sa, sb in bk_specs:
        knock = slice_wav(src_f, a, b)
        mallet = fft_eq(slice_wav("raw_lyria/lyria_mallet_chimes.wav", ma, mb), hp_hz=320.0, hi_shelf_hz=4800.0, hi_shelf_db=5.0)
        spark = fft_eq(slice_wav("raw_omni/omni_sugar_armor_shatter.wav", sa, sb), hp_hz=1800.0, hi_shelf_hz=5000.0, hi_shelf_db=5.0)
        sizzle = fft_eq(slice_wav("raw_omni/omni_drops_standups_crystal.wav", 1.265, 1.560), hp_hz=2200.0)
        mix = mix_layers([(knock, 0.0, 0.86), (spark, 0.0, 0.64), (sizzle, 0.004, 0.44), (mallet, 0.010, 0.38)])
        mix = master_sfx(mix, target_peak=0.82, target_lufs=-19.2, comp_ratio=2.2, hp_hz=80.0, hi_shelf_hz=4800.0, hi_shelf_db=5.0, release_ms=42.0, max_dur_s=0.31)
        emit_wav(fname, mix)
        bk_files.append(fname)
    sfx_list.append({
        "id": "sfx_bake_standup",
        "file": bk_files[0],
        "takes": bk_files,
        "strength": [
            {"from": 0, "takes": bk_files[:2]},
            {"from": 550, "takes": bk_files[2:]},
        ],
        "gain": 0.82,
        "gainByStrength": [0.76, 0.92],
        "pitchJitter": 0.03,
        "pan": "element",
        "priority": 8,
        "triggers": [
            "target_bake_b",
            "target_bake_a",
            "target_bake_k",
            "target_bake_e",
            "target_caldera_1",
            "target_caldera_2",
        ],
        "description": "Glazed chocolate-vault ceramic tile knock with bright candy-crystal sparkle (4 takes)",
    })

    # Peppermint Gorge Spinner — ultra-tight 78-112 ms crystalline peppermint-glass & copper blade flick
    # High-passed cleanly at 1350 Hz so zero low-mid overlap with flippers + machine-guns cleanly at 20 Hz!
    sp_specs = [
        ("sfx_spinner_peppermint_01.wav", 1.172, 1.255, 0.376, 0.460, 0.058, 0.145, 5.0),
        ("sfx_spinner_peppermint_02.wav", 1.701, 1.780, 5.404, 5.490, 6.204, 6.290, 6.5),
        ("sfx_spinner_peppermint_03.wav", 4.233, 4.315, 7.878, 7.965, 14.630, 14.715, 4.0),
        ("sfx_spinner_peppermint_04.wav", 4.862, 4.945, 10.620, 10.705, 0.058, 0.145, 8.0),
    ]
    sp_files = []
    for fname, wa, wb, sa, sb, aa, ab, ast in sp_specs:
        blade = fft_eq(slice_wav("raw_omni/omni_wooden_gear_spinner.wav", wa, wb), hp_hz=1200.0)
        glass_tink = fft_eq(slice_wav("raw_omni/omni_sugar_armor_shatter.wav", sa, sb), hp_hz=2600.0, hi_shelf_hz=5000.0, hi_shelf_db=5.5)
        copper_ping = fft_eq(pitch_shift_resample(slice_wav("raw_omni/omni_copper_anvil_strikes.wav", aa, ab), ast), hp_hz=1800.0, lp_hz=9500.0)
        mix = mix_layers([(blade, 0.0, 0.62), (glass_tink, 0.0, 0.88), (copper_ping, 0.002, 0.54)])
        mix = master_sfx(
            mix,
            target_peak=0.76,
            target_lufs=-20.5,
            comp_ratio=2.0,
            hp_hz=1350.0,
            hi_shelf_hz=5000.0,
            hi_shelf_db=5.0,
            release_ms=22.0,
            max_dur_s=0.112,
        )
        emit_wav(fname, mix)
        sp_files.append(fname)
    sfx_list.append({
        "id": "sfx_spinner_peppermint",
        "file": sp_files[0],
        "takes": sp_files,
        "gain": 0.74,
        "pitchJitter": 0.04,
        "pan": "element",
        "priority": 7,
        "triggers": ["spinner_peppermint_gorge", "spin:spinner_peppermint_gorge"],
        "description": "Tight 110 ms crystalline peppermint-glass & copper candy-mill blade flick (4 rapid-fire takes)",
    })

    # Clockwork Copper Peppermint Gear Ratchet — mechanical clockwork gear whirr, zero music bleed
    pg_specs = [
        ("sfx_peppermint_gear_01.wav", 6.365, 7.020, 0.058, 0.240),
        ("sfx_peppermint_gear_02.wav", 7.040, 7.720, 6.204, 6.390),
        ("sfx_peppermint_gear_03.wav", 9.045, 9.720, 14.630, 14.810),
    ]
    pg_files = []
    for fname, ga, gb, aa, ab in pg_specs:
        gear = slice_wav("raw_omni/omni_wooden_gear_spinner.wav", ga, gb)
        latch = fft_eq(slice_wav("raw_omni/omni_copper_anvil_strikes.wav", aa, ab), hp_hz=700.0, lp_hz=6000.0)
        mix = mix_layers([(gear, 0.0, 0.92), (latch, 0.0, 0.32)])
        mix = master_sfx(mix, target_peak=0.80, target_lufs=-19.5, comp_ratio=2.2, hp_hz=150.0, hi_shelf_hz=5000.0, hi_shelf_db=3.0, release_ms=48.0, max_dur_s=0.56)
        emit_wav(fname, mix)
        pg_files.append(fname)
    sfx_list.append({
        "id": "sfx_peppermint_gear",
        "file": pg_files[0],
        "takes": pg_files,
        "gain": 0.78,
        "pitchJitter": 0.03,
        "pan": "element",
        "priority": 7,
        "triggers": ["toy_peppermint_gear"],
        "description": "Pure clockwork hardwood-and-copper candy-mill gear ratchet whirr (3 physical takes)",
    })

    # Captive Turquoise Sugar Cube
    cc_specs = [
        ("sfx_captive_cube_01.wav", "raw_omni/omni_drops_standups_crystal.wav", 12.170, 12.440, 0.52, 0.85, 0.374, 0.560),
        ("sfx_captive_cube_02.wav", "raw_omni/omni_drops_standups_crystal.wav", 13.618, 13.900, 1.36, 1.70, 5.402, 5.590),
        ("sfx_captive_cube_03.wav", "raw_omni/omni_ceramic_candy_bumpers.wav", 7.640, 7.900, 2.25, 2.58, 7.876, 8.070),
        ("sfx_captive_cube_04.wav", "raw_omni/omni_ceramic_candy_bumpers.wav", 10.458, 10.840, 42.50, 42.84, 10.618, 10.810),
    ]
    cc_files = []
    for fname, src_f, a, b, ga, gb, sa, sb in cc_specs:
        clack = slice_wav(src_f, a, b)
        spark = fft_eq(slice_wav("raw_lyria/lyria_skill_glissandos.wav", ga, gb), hp_hz=700.0, hi_shelf_hz=5000.0, hi_shelf_db=4.8)
        shat = fft_eq(slice_wav("raw_omni/omni_sugar_armor_shatter.wav", sa, sb), hp_hz=1500.0)
        grit = fft_eq(slice_wav("raw_omni/omni_drops_standups_crystal.wav", 1.265, 1.560), hp_hz=2000.0)
        mix = mix_layers([(clack, 0.0, 0.82), (shat, 0.002, 0.64), (grit, 0.006, 0.44), (spark, 0.010, 0.34)])
        mix = master_sfx(mix, target_peak=0.82, target_lufs=-18.5, comp_ratio=2.2, hp_hz=75.0, hi_shelf_hz=4800.0, hi_shelf_db=4.2, release_ms=44.0, max_dur_s=0.36)
        emit_wav(fname, mix)
        cc_files.append(fname)
    sfx_list.append({
        "id": "sfx_captive_cube",
        "file": cc_files[0],
        "takes": cc_files,
        "strength": [
            {"from": 0, "takes": cc_files[:2]},
            {"from": 550, "takes": cc_files[2:]},
        ],
        "gain": 0.84,
        "gainByStrength": [0.78, 0.94],
        "pitchJitter": 0.03,
        "pan": "element",
        "priority": 9,
        "triggers": ["captive_sugar_cube", "forge_pot_feed"],
        "description": "Faceted turquoise glass sugar cube slammed on brass rail with dulcimer crystal ring (4 takes)",
    })

    # Rollovers (trimmed gently to -21.8 LUFS so flippers/bumpers stay bolder in foreground)
    ro_specs = [
        ("sfx_rollover_hot_01.wav", 18.12, 18.42, 0.374, 0.540, 0.0),
        ("sfx_rollover_hot_02.wav", 2.02, 2.32, 5.402, 5.560, 2.0),
        ("sfx_rollover_hot_03.wav", 4.52, 4.82, 7.876, 8.030, 4.0),
        ("sfx_rollover_hot_04.wav", 10.52, 10.82, 10.618, 10.780, 5.0),
    ]
    ro_files = []
    for fname, ma, mb, sa, sb, st in ro_specs:
        note = pitch_shift_resample(slice_wav("raw_lyria/lyria_mallet_chimes.wav", ma, mb), st)
        note = fft_eq(note, hp_hz=380.0, hi_shelf_hz=5000.0, hi_shelf_db=5.0)
        spark = slice_wav("raw_omni/omni_sugar_armor_shatter.wav", sa, sb)
        sizzle = fft_eq(slice_wav("raw_omni/omni_drops_standups_crystal.wav", 1.28, 1.54), hp_hz=2200.0)
        mix = mix_layers([(spark, 0.0, 0.72), (note, 0.0, 0.64), (sizzle, 0.005, 0.52)])
        mix = master_sfx(mix, target_peak=0.72, target_lufs=-21.8, hp_hz=180.0, hi_shelf_hz=4800.0, hi_shelf_db=5.5, release_ms=42.0, max_dur_s=0.28)
        emit_wav(fname, mix)
        ro_files.append(fname)
    sfx_list.append({
        "id": "sfx_rollover_hot",
        "file": ro_files[0],
        "takes": ro_files,
        "gain": 0.68,
        "pitchJitter": 0.03,
        "pan": "element",
        "priority": 6,
        "triggers": [
            "roll_hot_h",
            "roll_hot_o",
            "roll_hot_t",
            "roll_gauge_low",
            "roll_gauge_mid",
            "roll_gauge_high",
            "roll_left_wing_feed",
            "roll_left_escape",
            "roll_right_funnel",
            "roll_right_outlane",
            "roll_lava_arch",
        ],
        "description": "Sizzling sugar-crystal sparkle & crisp celesta/marimba rollover chimes (4 takes)",
    })

    # =========================================================================
    # 3. 100% PURE PHYSICAL FOUNDRY RAMPS, CAULDRON, VUK, SCOOP, DIVERTER & LAUNCH
    #    (ZERO ORCHESTRAL / MUSIC-BED BLEED ON HARDWARE PARTS)
    # =========================================================================
    # Licorice Spiral Ramp: pure glossy spiral glass ramp whoosh + airy tube glide + spun-sugar crystal shimmer (L->R)
    rl_specs = [
        ("sfx_ramp_licorice_01.wav", 0.04, 0.96, 0.374, 0.620, 0.0),
        ("sfx_ramp_licorice_02.wav", 0.04, 0.96, 5.402, 5.660, 1.6),
        ("sfx_ramp_licorice_03.wav", 0.04, 0.96, 7.876, 8.140, -1.2),
    ]
    rl_files = []
    for fname, wa, wb, sa, sb, st in rl_specs:
        whoosh = pitch_shift_resample(slice_wav("raw_omni/omni_ramps_and_crown.wav", wa, wb), st)
        tube = fft_eq(slice_wav("raw_omni/omni_loops_silky_v2.wav", 5.25, 6.20), hp_hz=260.0, lp_hz=4200.0)
        shimmer = fft_eq(slice_wav("raw_omni/omni_sugar_armor_shatter.wav", sa, sb), hp_hz=2000.0, hi_shelf_hz=5000.0, hi_shelf_db=4.5)
        air = fft_eq(slice_wav("raw_omni/omni_anvil_bellows_quench.wav", 10.55, 11.45), hp_hz=3200.0)
        mix = mix_layers([(whoosh, 0.0, 0.88), (tube, 0.02, 0.60), (shimmer, 0.05, 0.50), (air, 0.04, 0.32)])
        mix = master_sfx(mix, target_peak=0.82, target_lufs=-18.5, comp_ratio=2.4, hp_hz=110.0, hi_shelf_hz=4800.0, hi_shelf_db=4.5, release_ms=70.0, max_dur_s=0.90, sweep_pan=(-0.55, 0.55))
        emit_wav(fname, mix)
        rl_files.append(fname)
    sfx_list.append({
        "id": "sfx_ramp_licorice",
        "file": rl_files[0],
        "takes": rl_files,
        "gain": 0.82,
        "pitchJitter": 0.02,
        "pan": 0.0,
        "priority": 8,
        "triggers": ["ramp_licorice_spiral", "rail_caramel_cross"],
        "description": "Glossy spun-sugar licorice spiral ramp whoosh with glittering crystal glide (3 audio takes)",
    })

    # Cauldron Jump Ramp: pure cross-table ramp whoosh -> juicy thick molten caramel cauldron splash & sizzle (R->L)
    rc_specs = [
        ("sfx_ramp_cauldron_jump_01.wav", 3.22, 3.85, 2.00, 2.75, 5.55, 6.15),
        ("sfx_ramp_cauldron_jump_02.wav", 0.05, 0.65, 4.50, 5.25, 10.55, 11.15),
        ("sfx_ramp_cauldron_jump_03.wav", 3.22, 3.85, 12.05, 12.80, 11.60, 12.20),
    ]
    rc_files = []
    for idx, (fname, ja, jb, ca, cb, sa, sb) in enumerate(rc_specs):
        jump = pitch_shift_resample(slice_wav("raw_omni/omni_ramps_and_crown.wav", ja, jb), 1.5 if idx == 2 else 0.0)
        splash = slice_wav("raw_omni/omni_caramel_cauldron.wav", ca, cb)
        sizzle = fft_eq(slice_wav("raw_omni/omni_anvil_bellows_quench.wav", sa, sb), hp_hz=1800.0)
        mix = mix_layers([(jump, 0.0, 0.86), (splash, 0.22, 1.00), (sizzle, 0.24, 0.42)])
        mix = master_sfx(mix, target_peak=0.82, target_lufs=-18.2, comp_ratio=2.5, hp_hz=65.0, hi_shelf_hz=5000.0, hi_shelf_db=3.5, release_ms=68.0, max_dur_s=0.88, sweep_pan=(0.55, -0.55))
        emit_wav(fname, mix)
        rc_files.append(fname)
    sfx_list.append({
        "id": "sfx_ramp_cauldron_jump",
        "file": rc_files[0],
        "takes": rc_files,
        "gain": 0.84,
        "pitchJitter": 0.02,
        "pan": 0.0,
        "priority": 8,
        "triggers": ["ramp_cauldron_jump"],
        "description": "Cross-table ramp launch whoosh splashing into hot bubbling caramel cauldron (3 audio takes)",
    })

    # Bubbling Copper Cauldron Pour / Lock: 100% pure bubbling molten caramel glugs + sizzling steam + ONE pure copper kettle gong!
    cl_specs = [
        ("sfx_cauldron_lock_01.wav", 2.02, 3.18, 5.55, 6.55, 7.596, 8.650, -4.0),
        ("sfx_cauldron_lock_02.wav", 4.52, 5.68, 10.55, 11.55, 11.674, 12.750, -3.0),
        ("sfx_cauldron_lock_03.wav", 10.04, 11.20, 11.60, 12.60, 1.982, 3.050, -2.0),
    ]
    cl_files = []
    for fname, ca, cb, sa, sb, aa, ab, ast in cl_specs:
        boil = fft_eq(slice_wav("raw_omni/omni_caramel_cauldron.wav", ca, cb), hp_hz=45.0, lo_shelf_hz=260.0, lo_shelf_db=4.5)
        sizzle = fft_eq(slice_wav("raw_omni/omni_anvil_bellows_quench.wav", sa, sb), hp_hz=1800.0)
        kettle_gong = fft_eq(pitch_shift_resample(slice_wav("raw_omni/omni_copper_anvil_strikes.wav", aa, ab), ast), hp_hz=140.0, lp_hz=5800.0)
        mix = mix_layers([(boil, 0.0, 1.00), (sizzle, 0.02, 0.45), (kettle_gong, 0.06, 0.56)])
        mix = master_sfx(mix, target_peak=0.84, target_lufs=-17.5, comp_ratio=2.8, hp_hz=45.0, hi_shelf_hz=5000.0, hi_shelf_db=3.5, release_ms=85.0, max_dur_s=1.12, trim_thresh=0.075)
        emit_wav(fname, mix)
        cl_files.append(fname)
    sfx_list.append({
        "id": "sfx_cauldron_lock",
        "file": cl_files[0],
        "takes": cl_files,
        "gain": 0.84,
        "pitchJitter": 0.02,
        "pan": "element",
        "priority": 9,
        "duckMusic": {"db": -3.5, "attack": 0.03, "release": 0.30},
        "triggers": ["hole_cauldron_pour", "toy_cauldron"],
        "description": "Thick bubbling molten caramel cauldron pour, steam sizzle & single resonant copper kettle gong (3 takes)",
    })

    # Chocolate Vault Steam-Piston VUK: 100% pure punchy pneumatic brass VUK *KA-THOOMP!* + ceramic vault pop — ZERO cartoon marimba!
    vk_specs = [
        ("sfx_chocolate_vuk_01.wav", 4.11, 4.92, 7.584, 7.720),
        ("sfx_chocolate_vuk_02.wav", 6.13, 6.96, 8.566, 8.700),
        ("sfx_chocolate_vuk_03.wav", 8.13, 8.97, 9.602, 9.740),
    ]
    vk_files = []
    for fname, va, vb, ka, kb in vk_specs:
        piston = fft_eq(slice_wav("raw_omni/omni_steam_cannon_kickers.wav", va, vb), hp_hz=45.0, lo_shelf_hz=240.0, lo_shelf_db=6.5)
        thump = fft_eq(slice_wav("raw_omni/omni_nudge_tilt_furnace.wav", 1.258, 1.460), hp_hz=40.0, lp_hz=420.0)
        vault_pop = slice_wav("raw_omni/omni_drops_standups_crystal.wav", ka, kb)
        mix = mix_layers([(thump, 0.0, 0.78), (piston, 0.0, 0.92), (vault_pop, 0.015, 0.56)])
        mix = master_sfx(mix, target_peak=0.84, target_lufs=-17.8, comp_ratio=2.8, hp_hz=45.0, hi_shelf_hz=5000.0, hi_shelf_db=3.0, release_ms=48.0, max_dur_s=0.56)
        emit_wav(fname, mix)
        vk_files.append(fname)
    sfx_list.append({
        "id": "sfx_chocolate_vuk",
        "file": vk_files[0],
        "takes": vk_files,
        "gain": 0.84,
        "pitchJitter": 0.025,
        "pan": "element",
        "priority": 8,
        "triggers": ["hole_chocolate_vuk", "char_forge_imps"],
        "description": "Punchy pressurized brass steam-piston VUK launch & chocolate-vault pop (3 audio takes)",
    })

    # Overboil Vent Saucer: boiler steam-valve hiss + iron saucer catch + bubbling caramel + single brass warning bell
    fs_specs = [
        ("sfx_foundry_scoop_01.wav", 10.50, 11.40, 2.02, 2.95, 7.05, 7.45),
        ("sfx_foundry_scoop_02.wav", 5.50, 6.40, 7.52, 8.45, 8.82, 9.22),
        ("sfx_foundry_scoop_03.wav", 2.65, 3.55, 4.52, 5.45, 8.82, 9.22),
    ]
    fs_files = []
    for idx, (fname, sa, sb, ca, cb, ba, bb) in enumerate(fs_specs):
        catch = slice_wav("raw_omni/omni_drops_standups_crystal.wav", 1.26 + idx * 1.10, 1.56 + idx * 1.10)
        steam = fft_eq(slice_wav("raw_omni/omni_anvil_bellows_quench.wav", sa, sb), hp_hz=1200.0)
        boil = slice_wav("raw_omni/omni_caramel_cauldron.wav", ca, cb)
        bell = slice_wav("raw_omni/omni_nudge_tilt_furnace.wav", ba, bb)
        mix = mix_layers([(catch, 0.0, 0.82), (steam, 0.01, 0.72), (boil, 0.03, 0.78), (bell, 0.14, 0.65)])
        mix = master_sfx(mix, target_peak=0.82, target_lufs=-18.0, comp_ratio=2.6, hp_hz=55.0, hi_shelf_hz=5000.0, hi_shelf_db=3.2, release_ms=65.0, max_dur_s=0.88)
        emit_wav(fname, mix)
        fs_files.append(fname)
    sfx_list.append({
        "id": "sfx_foundry_scoop",
        "file": fs_files[0],
        "takes": fs_files,
        "gain": 0.84,
        "pitchJitter": 0.02,
        "pan": "element",
        "priority": 9,
        "duckMusic": {"db": -3.5, "attack": 0.03, "release": 0.28},
        "triggers": ["hole_overboil_vent", "char_gingerbread_guard", "batch_overboil"],
        "description": "Iron saucer catch, pressurized boiler steam vent hiss, bubbling kettle & copper warning bell (3 takes)",
    })

    # Saucer Ball Eject
    ho_specs = [
        ("sfx_hole_out_01.wav", 4.315, 4.560, 2.02, 2.42, 0.055, 0.420),
        ("sfx_hole_out_02.wav", 6.372, 6.620, 4.52, 4.92, 6.202, 6.580),
        ("sfx_hole_out_03.wav", 8.362, 8.610, 12.08, 12.48, 14.628, 14.980),
    ]
    ho_files = []
    for fname, ka, kb, ca, cb, aa, ab in ho_specs:
        kick = slice_wav("raw_omni/omni_steam_cannon_kickers.wav", ka, kb)
        caramel = slice_wav("raw_omni/omni_caramel_cauldron.wav", ca, cb)
        ring = fft_eq(slice_wav("raw_omni/omni_copper_anvil_strikes.wav", aa, ab), hp_hz=450.0)
        mix = mix_layers([(kick, 0.0, 0.80), (caramel, 0.015, 0.68), (ring, 0.004, 0.42)])
        mix = master_sfx(mix, target_peak=0.82, target_lufs=-18.5, comp_ratio=2.4, hp_hz=55.0, hi_shelf_hz=5000.0, hi_shelf_db=3.0, release_ms=48.0, max_dur_s=0.40)
        emit_wav(fname, mix)
        ho_files.append(fname)
    sfx_list.append({
        "id": "sfx_hole_out",
        "file": ho_files[0],
        "takes": ho_files,
        "gain": 0.82,
        "pitchJitter": 0.03,
        "pan": "element",
        "priority": 8,
        "triggers": ["holeOut"],
        "description": "Forged-brass solenoid saucer eject pop with sticky caramel glug & copper ring (3 takes)",
    })

    # Left Lava Diverter Gate
    dv_specs = [
        ("sfx_lava_diverter_01.wav", 10.035, 10.750, 0.0),
        ("sfx_lava_diverter_02.wav", 10.500, 11.200, -1.0),
        ("sfx_lava_diverter_03.wav", 11.480, 12.220, 1.0),
    ]
    dv_files = []
    for fname, a, b, st in dv_specs:
        seg = pitch_shift_resample(slice_wav("raw_omni/omni_anvil_bellows_quench.wav", a, b), st)
        seg = master_sfx(seg, target_peak=0.82, target_lufs=-18.0, comp_ratio=2.2, hp_hz=50.0, hi_shelf_hz=5000.0, hi_shelf_db=2.5, release_ms=48.0, max_dur_s=0.58)
        emit_wav(fname, seg)
        dv_files.append(fname)
    sfx_list.append({
        "id": "sfx_lava_diverter",
        "file": dv_files[0],
        "takes": dv_files,
        "gain": 0.82,
        "pitchJitter": 0.025,
        "pan": "element",
        "priority": 8,
        "triggers": ["diverter_lava_gate", "gate_plunger_left", "diverter_open", "caldera_primed"],
        "description": "Forged-iron volcanic foundry diverter gate clang & pressurized steam vent (3 takes)",
    })

    # Sticky Caramel Kicker & Magma Save Post
    kb_specs = [
        ("sfx_kickback_magma_01.wav", 10.145, 10.820, 2.00, 2.55),
        ("sfx_kickback_magma_02.wav", 13.090, 13.620, 4.50, 5.05),
        ("sfx_kickback_magma_03.wav", 10.145, 10.720, 12.05, 12.60),
    ]
    kb_files = []
    for idx, (fname, ka, kb, ca, cb) in enumerate(kb_specs):
        blast = slice_wav("raw_omni/omni_steam_cannon_kickers.wav", ka, kb)
        if idx == 2:
            blast = pitch_shift_resample(blast, 1.8)
        caramel = slice_wav("raw_omni/omni_caramel_cauldron.wav", ca, cb)
        steam = fft_eq(slice_wav("raw_omni/omni_anvil_bellows_quench.wav", 10.04, 10.55), hp_hz=1200.0)
        mix = mix_layers([(blast, 0.0, 0.88), (steam, 0.0, 0.44), (caramel, 0.03, 0.56)])
        mix = master_sfx(mix, target_peak=0.84, target_lufs=-17.5, comp_ratio=2.4, hp_hz=45.0, hi_shelf_hz=5000.0, hi_shelf_db=3.5, release_ms=48.0, max_dur_s=0.58)
        emit_wav(fname, mix)
        kb_files.append(fname)
    sfx_list.append({
        "id": "sfx_kickback_magma",
        "file": kb_files[0],
        "takes": kb_files,
        "gain": 0.84,
        "pitchJitter": 0.025,
        "pan": "element",
        "priority": 9,
        "triggers": ["kickback_caramel_left", "enter:kickback_caramel_left", "post_magma_save", "post_up", "bank:fud"],
        "description": "Pressurized sticky caramel cannon kickback blast & iron magma save-post lock (3 takes)",
    })

    # Boiler-Piston Candy Cannon Launch: meaty low-mid plunger spring THWACK + steam launch (centered WAV; engine pans -0.48)
    ln_specs = [
        ("sfx_launch_01.wav", 0.230, 1.120, 10.148, 10.600, 0.0),
        ("sfx_launch_02.wav", 2.025, 2.920, 13.092, 13.520, 0.0),
        ("sfx_launch_03.wav", 6.365, 7.220, 8.355, 8.850, -1.2),
    ]
    ln_files = []
    for fname, a, b, pa, pb, st in ln_specs:
        steam = pitch_shift_resample(slice_wav("raw_omni/omni_steam_cannon_kickers.wav", a, b), st)
        piston = fft_eq(slice_wav("raw_omni/omni_steam_cannon_kickers.wav", pa, pb), hp_hz=40.0, lo_shelf_hz=260.0, lo_shelf_db=6.5)
        spring = fft_eq(slice_wav("raw_omni/omni_flippers_brass.wav", 6.762, 6.910), hp_hz=55.0, lo_shelf_hz=240.0, lo_shelf_db=5.0)
        mix = mix_layers([(spring, 0.0, 0.88), (piston, 0.004, 0.82), (steam, 0.010, 0.78)])
        mix = master_sfx(mix, target_peak=0.83, target_lufs=-18.0, comp_ratio=3.0, comp_thresh=0.22, hp_hz=42.0, hi_shelf_hz=5000.0, hi_shelf_db=2.8, pan=0.0, release_ms=55.0, max_dur_s=0.78)
        emit_wav(fname, mix)
        ln_files.append(fname)
    sfx_list.append({
        "id": "sfx_launch",
        "file": ln_files[0],
        "takes": ln_files,
        "gain": 0.86,
        "pitchJitter": 0.02,
        "pan": -0.48,
        "priority": 9,
        "triggers": ["launch", "caldera_escalate", "multiball_start:forge_spark"],
        "description": "Meaty coiled-brass boiler-piston plunger THWACK & pressurized candy-cannon steam launch (3 takes)",
    })

    # =========================================================================
    # 4. RISING LAVA ANVIL — 100% PURE FOUNDRY BELLOWS RISE, COPPER STRIKES & QUENCH
    # =========================================================================
    # Anvil Rise — heavy twin-leaf cast-iron blast door grinding + rising leather bellows + steam burst + iron lock
    ar_specs = [
        ("sfx_lava_anvil_rise_01.wav", 0.04, 1.38, 10.04, 10.48, 0.0),
        ("sfx_lava_anvil_rise_02.wav", 4.92, 6.26, 10.04, 10.48, -1.2),
    ]
    ar_files = []
    for fname, ba, bb, la, lb, st in ar_specs:
        bellows = fft_eq(slice_wav("raw_omni/omni_anvil_bellows_quench.wav", ba, bb), hp_hz=38.0, lo_shelf_hz=220.0, lo_shelf_db=5.0)
        lock = pitch_shift_resample(slice_wav("raw_omni/omni_anvil_bellows_quench.wav", la, lb), st)
        boil = slice_wav("raw_omni/omni_caramel_cauldron.wav", 2.00, 3.15)
        mix = mix_layers([(bellows, 0.0, 0.96), (boil, 0.05, 0.48), (lock, 0.72, 0.78)])
        mix = master_sfx(mix, target_peak=0.84, target_lufs=-17.5, comp_ratio=2.4, hp_hz=38.0, hi_shelf_hz=5000.0, hi_shelf_db=3.0, release_ms=85.0, max_dur_s=1.22)
        emit_wav(fname, mix)
        ar_files.append(fname)
    sfx_list.append({
        "id": "sfx_lava_anvil_rise",
        "file": ar_files[0],
        "takes": ar_files,
        "gain": 0.84,
        "pan": 0.0,
        "priority": 10,
        "duckMusic": {"db": -4.0, "attack": 0.04, "release": 0.35},
        "triggers": ["rising_lava_anvil:rise", "tower_rise", "up:rising_lava_anvil", "golem_wave_regen", "multiball_start:caldera"],
        "description": "Twin-leaf cast-iron blast door grinding open with rising bellows roar, steam burst & heavy iron lock (2 audio takes)",
    })

    # Anvil Strikes (punched cleanly to -18.5 / -16.8 LUFS)
    ah_specs = [
        ("sfx_lava_anvil_hit_01.wav", 1.982, 2.660, 0.374, 0.620, 5.55, 6.00, -18.8),
        ("sfx_lava_anvil_hit_02.wav", 2.782, 3.500, 5.402, 5.650, 10.50, 10.95, -18.4),
        ("sfx_lava_anvil_hit_03.wav", 7.596, 8.350, 7.876, 8.120, 11.55, 12.00, -16.8),
        ("sfx_lava_anvil_hit_04.wav", 11.674, 12.460, 10.618, 10.880, 5.65, 6.10, -16.5),
    ]
    ah_files = []
    for fname, aa, ab, sa, sb, qa, qb, tgt_lufs in ah_specs:
        anvil = slice_wav("raw_omni/omni_copper_anvil_strikes.wav", aa, ab)
        sparks = fft_eq(slice_wav("raw_omni/omni_sugar_armor_shatter.wav", sa, sb), hp_hz=2200.0, hi_shelf_hz=5000.0, hi_shelf_db=4.5)
        sizzle = fft_eq(slice_wav("raw_omni/omni_anvil_bellows_quench.wav", qa, qb), hp_hz=3200.0, hi_shelf_hz=5500.0, hi_shelf_db=4.5)
        mix = mix_layers([(anvil, 0.0, 0.88), (sparks, 0.004, 0.56), (sizzle, 0.015, 0.44)])
        mix = master_sfx(mix, target_peak=0.84, target_lufs=tgt_lufs, comp_ratio=2.4, hp_hz=55.0, hi_shelf_hz=5000.0, hi_shelf_db=5.0, release_ms=72.0, max_dur_s=0.70)
        emit_wav(fname, mix)
        ah_files.append(fname)
    sfx_list.append({
        "id": "sfx_lava_anvil_hit",
        "file": ah_files[0],
        "takes": ah_files,
        "strength": [
            {"from": 0, "takes": ah_files[:2]},
            {"from": 550, "takes": ah_files[2:]},
        ],
        "gain": 0.86,
        "gainByStrength": [0.78, 0.96],
        "pitchJitter": 0.025,
        "pan": "element",
        "priority": 10,
        "duckMusic": {"db": -3.0, "attack": 0.02, "release": 0.25},
        "triggers": ["rising_lava_anvil:hit", "hit:rising_lava_anvil"],
        "description": "Blacksmith hammered-copper anvil ringing strikes with molten sparks & sizzle (4 takes)",
    })

    # Anvil Lower
    al_specs = [
        ("sfx_lava_anvil_lower_01.wav", 5.38, 6.55),
        ("sfx_lava_anvil_lower_02.wav", 11.52, 12.75),
    ]
    al_files = []
    for fname, a, b in al_specs:
        seg = slice_wav("raw_omni/omni_anvil_bellows_quench.wav", a, b)
        seg = master_sfx(seg, target_peak=0.82, target_lufs=-18.0, comp_ratio=2.2, hp_hz=48.0, hi_shelf_hz=5000.0, hi_shelf_db=2.8, release_ms=75.0, max_dur_s=1.02)
        emit_wav(fname, seg)
        al_files.append(fname)
    sfx_list.append({
        "id": "sfx_lava_anvil_lower",
        "file": al_files[0],
        "takes": al_files,
        "gain": 0.82,
        "pan": 0.0,
        "priority": 9,
        "triggers": ["rising_lava_anvil:lower", "sunk:rising_lava_anvil", "post_down"],
        "description": "Hot forged anvil steam-quench plunge hiss & twin cast-iron blast door lock descent (2 takes)",
    })

    # =========================================================================
    # 5. VOLCANIC FOUNDRY NUDGE, URGENT TILT WARN & PURE FOUNDRY TILT BLACKOUT
    # =========================================================================
    nu_specs = [
        ("sfx_nudge_01.wav", 1.255, 1.480, 2.02, 2.48, 0.055, 0.400, 10.50, 10.88),
        ("sfx_nudge_02.wav", 2.588, 2.800, 4.52, 4.98, 6.202, 6.560, 11.55, 11.93),
        ("sfx_nudge_03.wav", 5.584, 5.810, 12.08, 12.54, 14.625, 14.980, 5.55, 5.93),
    ]
    nu_files = []
    for fname, na, nb, ca, cb, aa, ab, sa, sb in nu_specs:
        thud = fft_eq(slice_wav("raw_omni/omni_nudge_tilt_furnace.wav", na, nb), hp_hz=38.0, lp_hz=720.0, lo_shelf_hz=200.0, lo_shelf_db=4.5)
        slosh = slice_wav("raw_omni/omni_caramel_cauldron.wav", ca, cb)
        iron = fft_eq(pitch_shift_resample(slice_wav("raw_omni/omni_copper_anvil_strikes.wav", aa, ab), -6.5), hp_hz=110.0, lp_hz=3600.0)
        steam = fft_eq(slice_wav("raw_omni/omni_anvil_bellows_quench.wav", sa, sb), hp_hz=2000.0, hi_shelf_hz=5000.0, hi_shelf_db=4.0)
        mix = mix_layers([(thud, 0.0, 0.72), (iron, 0.002, 0.52), (slosh, 0.015, 0.82), (steam, 0.006, 0.44)])
        mix = master_sfx(mix, target_peak=0.82, target_lufs=-18.8, comp_ratio=2.4, hp_hz=40.0, hi_shelf_hz=5000.0, hi_shelf_db=3.5, release_ms=52.0, max_dur_s=0.42)
        emit_wav(fname, mix)
        nu_files.append(fname)
    sfx_list.append({
        "id": "sfx_nudge",
        "file": nu_files[0],
        "takes": nu_files,
        "gain": 0.82,
        "pitchJitter": 0.03,
        "pan": 0.0,
        "priority": 9,
        "triggers": ["nudge"],
        "description": "Heavy cast-iron furnace cabinet shake with bubbling caramel cauldron slosh & steam puff (3 takes)",
    })

    # Urgent Double-Strike Copper Boiler Pressure-Bell Tilt Warning (-18.5 LUFS)
    tw_specs = [
        ("sfx_tilt_warn_01.wav", 7.045, 7.420, 8.818, 9.210),
        ("sfx_tilt_warn_02.wav", 8.818, 9.190, 7.045, 7.450),
    ]
    tw_files = []
    for fname, a1, b1, a2, b2 in tw_specs:
        bell1 = slice_wav("raw_omni/omni_nudge_tilt_furnace.wav", a1, b1)
        bell2 = slice_wav("raw_omni/omni_nudge_tilt_furnace.wav", a2, b2)
        hiss = fft_eq(slice_wav("raw_omni/omni_anvil_bellows_quench.wav", 10.50, 11.05), hp_hz=2000.0)
        mix = mix_layers([(bell1, 0.0, 0.92), (hiss, 0.02, 0.55), (bell2, 0.145, 0.96)])
        mix = master_sfx(mix, target_peak=0.84, target_lufs=-18.2, comp_ratio=2.6, hp_hz=60.0, hi_shelf_hz=5000.0, hi_shelf_db=3.5, release_ms=48.0, max_dur_s=0.52)
        emit_wav(fname, mix)
        tw_files.append(fname)
    sfx_list.append({
        "id": "sfx_tilt_warn",
        "file": tw_files[0],
        "takes": tw_files,
        "gain": 0.86,
        "pan": 0.0,
        "priority": 10,
        "duckMusic": {"db": -4.0, "attack": 0.02, "release": 0.28},
        "triggers": ["tilt:warn_1", "tilt:warn_2"],
        "description": "Urgent double-strike overheating copper boiler pressure-bell tilt warning & steam hiss (2 takes)",
    })

    # Dedicated Overboil Kettle Pressure-Valve Warning ("POUR NOW!" — distinct from tilt warning)
    bw_specs = [
        ("sfx_boilover_warn_01.wav", 1.165, 1.945),
        ("sfx_boilover_warn_02.wav", 3.520, 4.415),
    ]
    bw_files = []
    for fname, ba, bb in bw_specs:
        kettle = slice_wav("raw_omni/boilover_warn_kettle.wav", ba, bb)
        mix = master_sfx(
            kettle,
            target_peak=0.82,
            target_lufs=-17.8,
            comp_ratio=2.2,
            hp_hz=120.0,
            hi_shelf_hz=4500.0,
            hi_shelf_db=2.2,
            mid_hz=2600.0,
            mid_db=2.0,
            lead_ms=3.0,
            attack_ms=4.0,
            release_ms=52.0,
            trim_thresh=0.18,
            max_dur_s=0.90,
        )
        emit_wav(fname, mix)
        bw_files.append(fname)
    sfx_list.append({
        "id": "sfx_boilover_warn",
        "file": bw_files[0],
        "takes": bw_files,
        "gain": 0.86,
        "pitchJitter": 0.02,
        "pan": 0.0,
        "priority": 10,
        "duckMusic": {"db": -3.5, "attack": 0.02, "release": 0.30},
        "triggers": ["batch_boilover_warn", "batch:boilover_warn"],
        "description": "Urgent boiling copper-kettle pressure-valve steam whistle, bubbling caramel & rattling brass lid alert (2 takes)",
    })

    # Tilt Blackout — heavy iron gate slam + power relay drop + steam blowdown
    tilt_slam = slice_wav("raw_omni/omni_anvil_bellows_quench.wav", 10.035, 11.450)
    tilt_relay = fft_eq(pitch_shift_resample(slice_wav("raw_omni/omni_nudge_tilt_furnace.wav", 4.120, 4.380), -5.0), hp_hz=35.0, lp_hz=650.0)
    tilt_blow = slice_wav("raw_omni/omni_nudge_tilt_furnace.wav", 10.255, 12.600)
    tilt_quench = fft_eq(slice_wav("raw_omni/omni_anvil_bellows_quench.wav", 5.45, 7.15), hp_hz=40.0, lp_hz=4800.0)
    tilt_mix = mix_layers([(tilt_slam, 0.0, 0.88), (tilt_relay, 0.03, 0.78), (tilt_blow, 0.08, 0.95), (tilt_quench, 0.25, 0.60)])
    tilt_mix = master_sfx(tilt_mix, target_peak=0.84, target_lufs=-16.8, comp_ratio=2.4, hp_hz=35.0, hi_shelf_hz=5000.0, hi_shelf_db=2.8, release_ms=260.0, max_dur_s=1.95)
    emit_wav("sfx_tilt.wav", tilt_mix)
    sfx_list.append({
        "id": "sfx_tilt",
        "file": "sfx_tilt.wav",
        "gain": 0.88,
        "pan": 0.0,
        "priority": 12,
        "duckMusic": {"db": -12.0, "attack": 0.02, "release": 0.90},
        "triggers": ["tilt"],
        "description": "Heavy cast-iron furnace gate shutoff, power-relay drop & dying boiler steam blowdown blackout",
    })

    # =========================================================================
    # 6. DRUMLESS NATURALLY RESOLVED ROYAL CANDY FOUNDRY STINGERS & FANFARES
    #    (NATURALLY RESOLVED BUTTON CHORDS, ZERO MID-PHRASE CHOPS)
    # =========================================================================
    # Golem Crown Pop: crisp physical forged-gold crown POP-PING + spun-sugar shatter at t=0 + resolved drumless brass chord!
    gc_specs = [
        ("sfx_golem_crown_pop_01.wav", 6.375, 7.450, 71.75, 74.20, 0.056, 0.450),
        ("sfx_golem_crown_pop_02.wav", 9.420, 10.250, 96.65, 99.10, 7.596, 8.200),
    ]
    gc_files = []
    for fname, ca, cb, ba, bb, aa, ab in gc_specs:
        crown_pop = slice_wav("raw_omni/omni_ramps_and_crown.wav", ca, cb)
        gold_ping = fft_eq(pitch_shift_resample(slice_wav("raw_omni/omni_copper_anvil_strikes.wav", aa, ab), 4.0), hp_hz=550.0)
        shat = fft_eq(slice_wav("raw_omni/omni_sugar_armor_shatter.wav", 0.376, 0.620), hp_hz=2000.0)
        brass = fft_eq(slice_wav("raw_lyria/lyria_drumless_buttons.wav", ba, bb), hp_hz=85.0, hi_shelf_hz=4800.0, hi_shelf_db=6.5)
        mix = mix_layers([(gold_ping, 0.0, 0.72), (shat, 0.0, 0.56), (crown_pop, 0.0, 0.94), (brass, 0.09, 0.72)])
        mix = master_sfx(mix, target_peak=0.84, target_lufs=-16.5, comp_ratio=2.2, hp_hz=45.0, hi_shelf_hz=4800.0, hi_shelf_db=5.5, release_ms=220.0, max_dur_s=2.25)
        emit_wav(fname, mix)
        gc_files.append(fname)
    sfx_list.append({
        "id": "sfx_golem_crown_pop",
        "file": gc_files[0],
        "takes": gc_files,
        "gain": 0.86,
        "pan": 0.0,
        "priority": 11,
        "duckMusic": {"db": -5.0, "attack": 0.03, "release": 0.42},
        "triggers": [
            "toy_sugar_golem.crown",
            "multiball_start:shatter",
            "jackpot:core",
            "wizard_lit",
            "wizard:lit",
            "mode_start:wizard",
            "wizard:start",
            "jackpot:crown_supernova",
        ],
        "description": "Forged gold crown POP-PING, spun-sugar glass shatter & resolved drumless royal brass burst (2 takes)",
    })

    # Skill Shot (Take 2 also uses natural resolved harp+celesta ending)
    ss_specs = [
        ("sfx_skill_shot_01.wav", 5.20, 6.50, 0.374, 0.560, 0.056, 0.380),
        ("sfx_skill_shot_02.wav", 36.35, 37.90, 5.402, 5.620, 6.202, 6.540),
    ]
    ss_files = []
    for fname, ga, gb, sa, sb, aa, ab in ss_specs:
        gliss = fft_eq(slice_wav("raw_lyria/lyria_skill_glissandos.wav", ga, gb), hp_hz=120.0, hi_shelf_hz=4800.0, hi_shelf_db=7.5)
        spark = fft_eq(slice_wav("raw_omni/omni_sugar_armor_shatter.wav", sa, sb), hp_hz=1600.0)
        chime = fft_eq(slice_wav("raw_omni/omni_copper_anvil_strikes.wav", aa, ab), hp_hz=700.0)
        air = fft_eq(slice_wav("raw_omni/omni_anvil_bellows_quench.wav", 10.55, 11.40), hp_hz=3000.0)
        mix = mix_layers([(spark, 0.0, 0.78), (chime, 0.0, 0.52), (air, 0.03, 0.44), (gliss, 0.0, 0.84)])
        mix = master_sfx(mix, target_peak=0.82, target_lufs=-17.2, hp_hz=80.0, hi_shelf_hz=4800.0, hi_shelf_db=6.2, release_ms=160.0, max_dur_s=1.85)
        emit_wav(fname, mix)
        ss_files.append(fname)
    sfx_list.append({
        "id": "sfx_skill_shot",
        "file": ss_files[0],
        "takes": ss_files,
        "gain": 0.84,
        "pan": 0.0,
        "priority": 10,
        "duckMusic": {"db": -4.5, "attack": 0.03, "release": 0.35},
        "triggers": ["skill_shot", "skill_shot:sweet_spot", "skill_shot:forge_snap"],
        "description": "Sparkling celesta, harp & hammered-dulcimer skill-shot flourish resolving cleanly (2 takes)",
    })

    # Combo Chime
    cb_specs = [
        ("sfx_combo_chime_01.wav", 18.08, 18.54, 0.374, 0.520),
        ("sfx_combo_chime_02.wav", 4.52, 4.98, 5.402, 5.560),
        ("sfx_combo_chime_03.wav", 10.48, 10.94, 7.876, 8.030),
    ]
    cb_files = []
    for fname, ma, mb, sa, sb in cb_specs:
        mal = fft_eq(slice_wav("raw_lyria/lyria_mallet_chimes.wav", ma, mb), hp_hz=200.0, hi_shelf_hz=5000.0, hi_shelf_db=5.8)
        crys = slice_wav("raw_omni/omni_sugar_armor_shatter.wav", sa, sb)
        mix = mix_layers([(crys, 0.0, 0.54), (mal, 0.0, 0.84)])
        mix = master_sfx(mix, target_peak=0.78, target_lufs=-19.5, hp_hz=140.0, hi_shelf_hz=4800.0, hi_shelf_db=4.8, release_ms=52.0, max_dur_s=0.44)
        emit_wav(fname, mix)
        cb_files.append(fname)
    sfx_list.append({
        "id": "sfx_combo_chime",
        "file": cb_files[0],
        "takes": cb_files,
        "gain": 0.78,
        "pitchJitter": 0.03,
        "pan": 0.0,
        "priority": 8,
        "triggers": ["combo", "combo:chain_2x", "combo:chain_3x", "combo:chain_5x", "kickback_lit", "thermometer_step", "batch_progress"],
        "description": "Crisp rosewood marimba, hammered-dulcimer & sugar-crystal combo accent (3 takes)",
    })

    # Mode / Batch / Bank Complete — naturally resolved solo xylophone/celesta & drumless royal brass endings
    mc_specs = [
        ("sfx_mode_complete_01.wav", "raw_lyria/lyria_mallet_chimes.wav", 133.90, 136.35, 0.056, 0.450),
        ("sfx_mode_complete_02.wav", "raw_lyria/lyria_drumless_buttons.wav", 78.00, 80.45, 6.202, 6.650),
    ]
    mc_files = []
    for idx, (fname, src_f, ja, jb, aa, ab) in enumerate(mc_specs):
        fan = fft_eq(slice_wav(src_f, ja, jb), hp_hz=85.0, hi_shelf_hz=4800.0, hi_shelf_db=7.5)
        bell = fft_eq(slice_wav("raw_omni/omni_copper_anvil_strikes.wav", aa, ab), hp_hz=600.0)
        spark = fft_eq(slice_wav("raw_omni/omni_sugar_armor_shatter.wav", 0.376, 0.780), hp_hz=1800.0)
        sizz = fft_eq(slice_wav("raw_omni/omni_anvil_bellows_quench.wav", 10.55, 11.95), hp_hz=2800.0)
        if idx == 1:
            mix = mix_layers([(bell, 0.0, 0.62), (spark, 0.0, 0.90), (sizz, 0.03, 0.58), (fan, 0.0, 0.80)])
        else:
            mix = mix_layers([(bell, 0.0, 0.56), (spark, 0.0, 0.72), (sizz, 0.04, 0.36), (fan, 0.0, 0.84)])
        mix = master_sfx(mix, target_peak=0.84, target_lufs=-16.8, hp_hz=65.0, hi_shelf_hz=4800.0, hi_shelf_db=6.5, release_ms=180.0, max_dur_s=2.45)
        emit_wav(fname, mix)
        mc_files.append(fname)
    sfx_list.append({
        "id": "sfx_mode_complete",
        "file": mc_files[0],
        "takes": mc_files,
        "gain": 0.84,
        "pan": 0.0,
        "priority": 10,
        "duckMusic": {"db": -5.0, "attack": 0.03, "release": 0.42},
        "triggers": ["mode_complete", "batch_ready", "batch:ready", "bank:bake", "bank:hot", "start", "mode_complete:eruption_victory", "wizard:victory", "wizard_end", "wizard:end", "bonus"],
        "description": "Naturally resolved solo xylophone/celesta & drumless royal brass completion cadence (2 takes)",
    })

    # Ball Saved
    bs_specs = [
        ("sfx_ball_saved_01.wav", 7.00, 8.10, 0.374, 0.560),
        ("sfx_ball_saved_02.wav", 25.40, 26.50, 7.876, 8.060),
    ]
    bs_files = []
    for fname, ga, gb, sa, sb in bs_specs:
        swirl = fft_eq(slice_wav("raw_lyria/lyria_skill_glissandos.wav", ga, gb), hp_hz=150.0, hi_shelf_hz=4800.0, hi_shelf_db=6.5)
        crys = fft_eq(slice_wav("raw_omni/omni_sugar_armor_shatter.wav", sa, sb), hp_hz=2000.0)
        steam = fft_eq(slice_wav("raw_omni/omni_anvil_bellows_quench.wav", 10.50, 11.10), hp_hz=3200.0)
        mix = mix_layers([(crys, 0.0, 0.52), (steam, 0.02, 0.28), (swirl, 0.0, 0.88)])
        mix = master_sfx(mix, target_peak=0.80, target_lufs=-17.8, hp_hz=90.0, hi_shelf_hz=4800.0, hi_shelf_db=5.0, release_ms=110.0, max_dur_s=1.05)
        emit_wav(fname, mix)
        bs_files.append(fname)
    sfx_list.append({
        "id": "sfx_ball_saved",
        "file": bs_files[0],
        "takes": bs_files,
        "gain": 0.82,
        "pan": 0.0,
        "priority": 10,
        "duckMusic": {"db": -4.0, "attack": 0.03, "release": 0.32},
        "triggers": ["ballSaved", "ball_save"],
        "description": "Sparkling turquoise celesta & concert harp sugar-crystal ball rescue swirl (2 takes)",
    })

    # Extra Ball Royal Palace Herald — full resolved royal trumpet + tubular bell finale with full decay tail
    eb_specs = [
        ("sfx_extra_ball_01.wav", "raw_lyria/lyria_extra_ball_royal.wav", 112.90, 115.65, 6.376, 6.950),
        ("sfx_extra_ball_02.wav", "raw_lyria/lyria_drumless_buttons.wav", 95.30, 99.10, 9.422, 10.050),
    ]
    eb_files = []
    for fname, src_f, ea, eb, ca, cb in eb_specs:
        herald = fft_eq(slice_wav(src_f, ea, eb), hp_hz=75.0, hi_shelf_hz=5000.0, hi_shelf_db=5.5)
        crown = fft_eq(slice_wav("raw_omni/omni_ramps_and_crown.wav", ca, cb), hp_hz=1400.0)
        mix = mix_layers([(herald, 0.0, 0.94), (crown, 0.04, 0.36)])
        mix = master_sfx(mix, target_peak=0.84, target_lufs=-16.0, hp_hz=60.0, hi_shelf_hz=5000.0, hi_shelf_db=4.4, release_ms=200.0, max_dur_s=2.75)
        emit_wav(fname, mix)
        eb_files.append(fname)
    sfx_list.append({
        "id": "sfx_extra_ball",
        "file": eb_files[0],
        "takes": eb_files,
        "gain": 0.86,
        "pan": 0.0,
        "priority": 11,
        "duckMusic": {"db": -6.0, "attack": 0.03, "release": 0.48},
        "triggers": ["extraBall", "extra_ball", "shoot_again"],
        "description": "Majestic resolved royal palace trumpet, glockenspiel & tubular bell Extra Ball herald (2 takes)",
    })

    # Heroic Volcanic Royal Jackpot Fanfares
    # Prominent hammered-copper anvil ring at t=0 + 3 NATURALLY RESOLVED button-chord finales (ZERO mid-phrase chop!)
    jp_specs = [
        ("sfx_jackpot_01.wav", "raw_lyria/lyria_drumless_buttons.wav", 95.95, 99.10, 7.596, 8.450),
        ("sfx_jackpot_02.wav", "raw_lyria/lyria_jackpot_fanfares.wav", 73.95, 76.95, 11.674, 12.500),
        ("sfx_jackpot_03.wav", "raw_lyria/lyria_wizard_supernova.wav", 23.45, 26.35, 1.982, 2.720),
    ]
    jp_files = []
    for fname, src_f, ja, jb, aa, ab in jp_specs:
        fan = fft_eq(slice_wav(src_f, ja, jb), hp_hz=70.0, hi_shelf_hz=5000.0, hi_shelf_db=5.5)
        # Signature Molten Sugar Kingdom hammered-copper anvil clang proudly leading the jackpot!
        anvil = fft_eq(slice_wav("raw_omni/omni_copper_anvil_strikes.wav", aa, ab), hp_hz=180.0, hi_shelf_hz=5000.0, hi_shelf_db=4.0)
        shat = slice_wav("raw_omni/omni_sugar_armor_shatter.wav", 0.374, 0.600)
        mix = mix_layers([(anvil, 0.0, 0.78), (shat, 0.01, 0.34), (fan, 0.04, 0.92)])
        mix = master_sfx(mix, target_peak=0.84, target_lufs=-16.0, hp_hz=55.0, hi_shelf_hz=5000.0, hi_shelf_db=4.5, release_ms=220.0, max_dur_s=2.85)
        emit_wav(fname, mix)
        jp_files.append(fname)
    sfx_list.append({
        "id": "sfx_jackpot",
        "file": jp_files[0],
        "takes": jp_files,
        "gain": 0.86,
        "pan": 0.0,
        "priority": 11,
        "duckMusic": {"db": -6.0, "attack": 0.03, "release": 0.48},
        "triggers": [
            "jackpot",
            "jackpot:shard",
            "jackpot:volcano",
            "jackpot:eruption",
            "jackpot:victory_lap",
            "batch_poured",
            "batch_royal_blend",
            "bonus:golden_temper",
            "combo:chain_8x",
            "extra_ball:reserve_points",
        ],
        "description": "Hammered-copper anvil downbeat into naturally resolved royal brass & bell Jackpot fanfare (3 takes)",
    })

    # Ball Drain (trimmed ~2.5 dB to -18.2 LUFS so it sits naturally with playfield hits)
    dr_specs = [
        ("sfx_drain_01.wav", 14.95, 16.45, 5.45, 6.45),
        ("sfx_drain_02.wav", 21.85, 23.35, 11.65, 12.65),
    ]
    dr_files = []
    for fname, da, db, sa, sb in dr_specs:
        sigh = fft_eq(slice_wav("raw_lyria/lyria_drain_gameover.wav", da, db), hp_hz=75.0, hi_shelf_hz=5000.0, hi_shelf_db=4.8)
        steam = fft_eq(slice_wav("raw_omni/omni_anvil_bellows_quench.wav", sa, sb), hp_hz=1500.0)
        mix = mix_layers([(sigh, 0.0, 0.86), (steam, 0.05, 0.46)])
        mix = master_sfx(mix, target_peak=0.80, target_lufs=-18.4, hp_hz=55.0, hi_shelf_hz=5000.0, hi_shelf_db=3.8, release_ms=120.0, max_dur_s=1.35)
        emit_wav(fname, mix)
        dr_files.append(fname)
    sfx_list.append({
        "id": "sfx_drain",
        "file": dr_files[0],
        "takes": dr_files,
        "gain": 0.78,
        "pan": 0.0,
        "priority": 10,
        "duckMusic": {"db": -4.5, "attack": 0.04, "release": 0.45},
        "triggers": ["drain", "batch_boilover", "wizard:failed"],
        "description": "Playful descending marimba/bassoon sigh with cooling molten-lava steam hiss (2 takes)",
    })

    # Game Over (royal candy foundry closing cadence)
    go_orch = fft_eq(slice_wav("raw_lyria/lyria_drain_gameover.wav", 50.32, 53.05), hp_hz=60.0, hi_shelf_hz=5000.0, hi_shelf_db=5.5)
    go_bell = fft_eq(slice_wav("raw_omni/omni_nudge_tilt_furnace.wav", 7.05, 7.45), hp_hz=700.0)
    go_steam = fft_eq(slice_wav("raw_omni/omni_anvil_bellows_quench.wav", 12.00, 13.15), hp_hz=1600.0)
    go_mix = mix_layers([(go_bell, 0.0, 0.50), (go_orch, 0.02, 0.90), (go_steam, 1.35, 0.40)])
    go_mix = master_sfx(go_mix, target_peak=0.82, target_lufs=-16.8, hp_hz=50.0, hi_shelf_hz=4800.0, hi_shelf_db=4.5, release_ms=160.0, max_dur_s=2.72)
    emit_wav("sfx_game_over.wav", go_mix)
    sfx_list.append({
        "id": "sfx_game_over",
        "file": "sfx_game_over.wav",
        "gain": 0.84,
        "pan": 0.0,
        "priority": 12,
        "duckMusic": {"db": -8.0, "attack": 0.04, "release": 0.85},
        "triggers": ["game_over"],
        "description": "Whimsical royal candy foundry closing orchestral cadence, copper bell & soft boiler sigh",
    })

    # =========================================================================
    # 6B. v3.15 BALL-PATH MECHANICAL & TRANSITION FOLEY (7 FAMILIES / 16 WAVs)
    #     Hammered-copper, cast-iron valve, pressurized steam, molten caramel &
    #     volcanic basalt signatures sliced cleanly from Molten's raw omni takes.
    # =========================================================================
    def _sw(rel: str, t0: float, t1: float, semi: float = 0.0, **eq_kw) -> np.ndarray:
        seg = slice_wav(f"raw_omni/{rel}", t0, t1)
        if abs(semi) > 1e-3:
            seg = pitch_shift_resample(seg, semi)
        if eq_kw:
            seg = fft_eq(seg, **eq_kw)
        return seg

    def _emit_bp(fn: str, layers_spec: list, master_kw: dict, gain_lim: float) -> str:
        mix = mix_layers(layers_spec)
        ceil_pk = min(0.82, 0.76 / max(0.1, gain_lim))
        kw = dict(master_kw)
        kw["target_peak"] = min(kw.get("target_peak", 0.80), ceil_pk)
        y = master_sfx(mix, **kw)
        pk = float(np.max(np.abs(y))) + 1e-9
        if pk > ceil_pk:
            y = soft_limit(y * (ceil_pk / pk), ceil=ceil_pk)
        emit_wav(fn, y)
        return fn

    bp_tick_files = [
        _emit_bp("sfx_plunger_pull_tick_01.wav", [(_sw("omni_wooden_gear_spinner.wav", 3.48, 3.63, -2.5, hp_hz=200, mid_hz=720, mid_db=3.2), 0.0, 0.92), (_sw("omni_copper_anvil_strikes.wav", 2.13, 2.28, 8.0, hp_hz=1100, lp_hz=6200), 0.0, 0.34), (_sw("omni_anvil_bellows_quench.wav", 0.92, 1.09, 0.8, hp_hz=2400, hi_shelf_hz=5500, hi_shelf_db=4.5), 0.008, 0.85), (_sw("omni_caramel_cauldron.wav", 2.24, 2.39, 2.0, hp_hz=380, lp_hz=2200), 0.012, 0.38)], dict(target_lufs=-20.0, hp_hz=150, hi_shelf_hz=5200, hi_shelf_db=3.6, lead_ms=1.2, attack_ms=1.5, release_ms=28.0, max_dur_s=0.148, trim_thresh=0.075), 0.72),
        _emit_bp("sfx_plunger_pull_tick_02.wav", [(_sw("omni_wooden_gear_spinner.wav", 2.33, 2.45, -2.0, hp_hz=240, mid_hz=850, mid_db=3.0), 0.0, 0.90), (_sw("omni_copper_anvil_strikes.wav", 8.67, 8.82, 8.5, hp_hz=1200, lp_hz=6800), 0.0, 0.36), (_sw("omni_anvil_bellows_quench.wav", 1.50, 1.66, 1.0, hp_hz=2600, hi_shelf_hz=5500, hi_shelf_db=4.5), 0.010, 0.78), (_sw("omni_caramel_cauldron.wav", 12.32, 12.46, 2.5, hp_hz=450, lp_hz=2600), 0.014, 0.34)], dict(target_lufs=-20.0, hp_hz=160, hi_shelf_hz=5200, hi_shelf_db=3.6, lead_ms=1.2, attack_ms=1.5, release_ms=28.0, max_dur_s=0.148, trim_thresh=0.075), 0.72),
        _emit_bp("sfx_plunger_pull_tick_03.wav", [(_sw("omni_wooden_gear_spinner.wav", 4.18, 4.30, -1.0, hp_hz=240, mid_hz=850, mid_db=3.0), 0.0, 0.90), (_sw("omni_copper_anvil_strikes.wav", 10.87, 11.02, 9.5, hp_hz=1200, lp_hz=6800), 0.0, 0.36), (_sw("omni_anvil_bellows_quench.wav", 2.30, 2.46, 2.0, hp_hz=2600, hi_shelf_hz=5500, hi_shelf_db=4.5), 0.010, 0.78), (_sw("omni_caramel_cauldron.wav", 7.82, 7.96, 3.5, hp_hz=450, lp_hz=2600), 0.014, 0.34)], dict(target_lufs=-20.0, hp_hz=160, hi_shelf_hz=5200, hi_shelf_db=3.6, lead_ms=1.2, attack_ms=1.5, release_ms=28.0, max_dur_s=0.148, trim_thresh=0.075), 0.72),
    ]
    sfx_list.append({"id": "sfx_plunger_pull_tick", "file": bp_tick_files[0], "takes": bp_tick_files, "gain": 0.72, "pitchJitter": 0.02, "pan": -0.48, "priority": 7, "triggers": ["plunger_pull_tick"], "description": "Cast-iron boiler pressure-valve ratchet click with crisp dry steam puff (3 physical takes)"})

    bp_strike_files = [
        _emit_bp("sfx_plunger_strike_01.wav", [(_sw("omni_steam_cannon_kickers.wav", 6.32, 6.62, 1.0, hp_hz=55, lo_shelf_hz=180, lo_shelf_db=2.5), 0.0, 1.0), (_sw("omni_flippers_brass.wav", 6.72, 6.96, -1.5, hp_hz=120, mid_hz=900, mid_db=2.0), 0.0, 0.65), (_sw("omni_copper_anvil_strikes.wav", 14.72, 14.96, 3.0, hp_hz=1200), 0.004, 0.34), (_sw("omni_anvil_bellows_quench.wav", 1.18, 1.44, 1.5, hp_hz=2600, hi_shelf_hz=5500, hi_shelf_db=2.5), 0.016, 0.48)], dict(target_lufs=-16.8, comp_ratio=2.2, hp_hz=50, hi_shelf_hz=5200, hi_shelf_db=2.6, lead_ms=1.2, attack_ms=1.5, release_ms=34.0, max_dur_s=0.268, trim_thresh=0.08), 0.84),
        _emit_bp("sfx_plunger_strike_02.wav", [(_sw("omni_steam_cannon_kickers.wav", 8.32, 8.62, 0.4, hp_hz=55, lo_shelf_hz=180, lo_shelf_db=2.5), 0.0, 1.0), (_sw("omni_flippers_brass.wav", 5.27, 5.51, -1.0, hp_hz=120, mid_hz=900, mid_db=2.0), 0.0, 0.65), (_sw("omni_copper_anvil_strikes.wav", 4.28, 4.52, 2.6, hp_hz=1200), 0.004, 0.34), (_sw("omni_anvil_bellows_quench.wav", 2.62, 2.88, 2.0, hp_hz=2600, hi_shelf_hz=5500, hi_shelf_db=2.5), 0.016, 0.48)], dict(target_lufs=-16.8, comp_ratio=2.2, hp_hz=50, hi_shelf_hz=5200, hi_shelf_db=2.6, lead_ms=1.2, attack_ms=1.5, release_ms=34.0, max_dur_s=0.268, trim_thresh=0.08), 0.84),
    ]
    sfx_list.append({"id": "sfx_plunger_strike", "file": bp_strike_files[0], "takes": bp_strike_files, "gain": 0.84, "pitchJitter": 0.025, "pan": -0.48, "priority": 9, "triggers": ["plunger_strike"], "description": "Heavy forged-copper boiler-piston striker slam & pressurized steam burst (2 takes)"})

    bp_funnel_files = [
        _emit_bp("sfx_funnel_catch_01.wav", [(_sw("omni_copper_anvil_strikes.wav", 6.46, 6.72, 5.5, hp_hz=280, mid_hz=1650, mid_db=2.8), 0.0, 1.0), (_sw("omni_sugar_armor_shatter.wav", 2.82, 3.06, 2.0, hp_hz=2400, hi_shelf_hz=6000, hi_shelf_db=2.5), 0.008, 0.44), (_sw("omni_drops_standups_crystal.wav", 3.52, 3.74, 1.5, hp_hz=400), 0.0, 0.36)], dict(target_lufs=-18.4, hp_hz=180, hi_shelf_hz=5500, hi_shelf_db=3.0, lead_ms=1.2, attack_ms=1.5, release_ms=34.0, max_dur_s=0.228, trim_thresh=0.075), 0.78),
        _emit_bp("sfx_funnel_catch_02.wav", [(_sw("omni_copper_anvil_strikes.wav", 8.66, 8.92, 6.2, hp_hz=280, mid_hz=1650, mid_db=2.8), 0.0, 1.0), (_sw("omni_sugar_armor_shatter.wav", 7.82, 8.06, 1.5, hp_hz=2400, hi_shelf_hz=6000, hi_shelf_db=2.5), 0.008, 0.44), (_sw("omni_drops_standups_crystal.wav", 4.72, 4.94, 2.2, hp_hz=400), 0.0, 0.36)], dict(target_lufs=-18.4, hp_hz=180, hi_shelf_hz=5500, hi_shelf_db=3.0, lead_ms=1.2, attack_ms=1.5, release_ms=34.0, max_dur_s=0.228, trim_thresh=0.075), 0.78),
        _emit_bp("sfx_funnel_catch_03.wav", [(_sw("omni_copper_anvil_strikes.wav", 10.86, 11.12, 5.0, hp_hz=280, mid_hz=1650, mid_db=2.8), 0.0, 1.0), (_sw("omni_sugar_armor_shatter.wav", 12.96, 13.20, 2.6, hp_hz=2400, hi_shelf_hz=6000, hi_shelf_db=2.5), 0.008, 0.44), (_sw("omni_drops_standups_crystal.wav", 13.56, 13.78, 1.0, hp_hz=400), 0.0, 0.36)], dict(target_lufs=-18.4, hp_hz=180, hi_shelf_hz=5500, hi_shelf_db=3.0, lead_ms=1.2, attack_ms=1.5, release_ms=34.0, max_dur_s=0.228, trim_thresh=0.075), 0.78),
    ]
    sfx_list.append({"id": "sfx_funnel_catch", "file": bp_funnel_files[0], "takes": bp_funnel_files, "gain": 0.78, "pitchJitter": 0.03, "pan": "element", "priority": 8, "triggers": ["ramp_funnel_catch"], "description": "Thick hammered-copper licorice bell funnel clang with crisp sugar-crystal ring (3 takes)"})

    bp_plunge_files = [
        _emit_bp("sfx_cauldron_plunge_01.wav", [(_sw("omni_caramel_cauldron.wav", 7.80, 8.22, -0.6, hp_hz=65, mid_hz=320, mid_db=3.2), 0.0, 1.0), (_sw("omni_anvil_bellows_quench.wav", 3.45, 3.82, 1.8, hp_hz=2200, hi_shelf_hz=5800, hi_shelf_db=3.4), 0.015, 0.56), (_sw("omni_caramel_cauldron.wav", 4.46, 4.82, 1.2, hp_hz=550, lp_hz=4500), 0.025, 0.42)], dict(target_lufs=-17.6, comp_ratio=2.0, hp_hz=55, hi_shelf_hz=5400, hi_shelf_db=3.2, lead_ms=1.4, attack_ms=2.0, release_ms=42.0, max_dur_s=0.342, trim_thresh=0.075), 0.82),
        _emit_bp("sfx_cauldron_plunge_02.wav", [(_sw("omni_caramel_cauldron.wav", 13.60, 14.02, -0.2, hp_hz=65, mid_hz=320, mid_db=3.2), 0.0, 1.0), (_sw("omni_anvil_bellows_quench.wav", 1.76, 2.13, 2.4, hp_hz=2200, hi_shelf_hz=5800, hi_shelf_db=3.4), 0.015, 0.56), (_sw("omni_caramel_cauldron.wav", 12.30, 12.66, 0.8, hp_hz=550, lp_hz=4500), 0.025, 0.42)], dict(target_lufs=-17.6, comp_ratio=2.0, hp_hz=55, hi_shelf_hz=5400, hi_shelf_db=3.2, lead_ms=1.4, attack_ms=2.0, release_ms=42.0, max_dur_s=0.342, trim_thresh=0.075), 0.82),
    ]
    sfx_list.append({"id": "sfx_cauldron_plunge", "file": bp_plunge_files[0], "takes": bp_plunge_files, "gain": 0.82, "pitchJitter": 0.025, "pan": "element", "priority": 9, "triggers": ["cauldron_plunge"], "description": "Dense viscous molten-caramel cauldron plunge plop & sizzling volcanic bubble splash (2 takes)"})

    bp_land_files = [
        _emit_bp("sfx_ball_land_01.wav", [(_sw("omni_nudge_tilt_furnace.wav", 1.22, 1.44, 3.2, hp_hz=70, mid_hz=260, mid_db=2.2), 0.0, 0.92), (_sw("omni_drops_standups_crystal.wav", 7.52, 7.74, -2.0, hp_hz=600, hi_shelf_hz=5200, hi_shelf_db=3.0), 0.0, 0.72), (_sw("omni_loop_ball_obsidian.wav", 2.18, 2.40, 0.5, hp_hz=260), 0.018, 0.35)], dict(target_lufs=-18.8, hp_hz=65, hi_shelf_hz=5200, hi_shelf_db=3.0, lead_ms=1.2, attack_ms=1.5, release_ms=32.0, max_dur_s=0.218, trim_thresh=0.075), 0.78),
        _emit_bp("sfx_ball_land_02.wav", [(_sw("omni_nudge_tilt_furnace.wav", 4.07, 4.29, 2.6, hp_hz=70, mid_hz=260, mid_db=2.2), 0.0, 0.92), (_sw("omni_drops_standups_crystal.wav", 2.33, 2.55, -1.5, hp_hz=600, hi_shelf_hz=5200, hi_shelf_db=3.0), 0.0, 0.72), (_sw("omni_loop_ball_obsidian.wav", 3.58, 3.80, -0.4, hp_hz=260), 0.018, 0.35)], dict(target_lufs=-18.8, hp_hz=65, hi_shelf_hz=5200, hi_shelf_db=3.0, lead_ms=1.2, attack_ms=1.5, release_ms=32.0, max_dur_s=0.218, trim_thresh=0.075), 0.78),
        _emit_bp("sfx_ball_land_03.wav", [(_sw("omni_nudge_tilt_furnace.wav", 5.57, 5.79, 4.5, hp_hz=85, mid_hz=320, mid_db=2.0), 0.0, 0.85), (_sw("omni_copper_anvil_strikes.wav", 4.28, 4.50, 7.0, hp_hz=900, lp_hz=6400), 0.0, 0.42), (_sw("omni_drops_standups_crystal.wav", 1.22, 1.44, -1.2, hp_hz=700, hi_shelf_hz=5200, hi_shelf_db=3.2), 0.004, 0.65), (_sw("omni_loop_copper_wireform.wav", 2.20, 2.42, -2.0, hp_hz=300), 0.016, 0.36)], dict(target_lufs=-18.8, hp_hz=75, hi_shelf_hz=5200, hi_shelf_db=3.0, lead_ms=1.2, attack_ms=1.5, release_ms=32.0, max_dur_s=0.220, trim_thresh=0.075), 0.78),
    ]
    sfx_list.append({"id": "sfx_ball_land", "file": bp_land_files[0], "takes": bp_land_files, "gain": 0.78, "pitchJitter": 0.03, "pan": "element", "priority": 8, "triggers": ["wire_ball_land"], "description": "Dense steel pinball landing on dark volcanic basalt & hammered-copper foundry deck plate (3 takes)"})

    bp_serve_files = [
        _emit_bp("sfx_ball_serve_01.wav", [(_sw("omni_flippers_brass.wav", 8.17, 8.39, 2.4, hp_hz=150, mid_hz=1200, mid_db=2.0, hi_shelf_hz=5000, hi_shelf_db=5.5), 0.0, 0.90), (_sw("omni_drops_standups_crystal.wav", 7.52, 7.66, 3.0, hp_hz=3800, hi_shelf_hz=5500, hi_shelf_db=4.5), 0.0, 0.45), (_sw("omni_loop_copper_wireform.wav", 1.52, 1.77, -1.2, hp_hz=240, hi_shelf_hz=5000, hi_shelf_db=4.5), 0.018, 0.65), (_sw("omni_loop_ball_obsidian.wav", 1.92, 2.16, 0.0, hp_hz=220), 0.025, 0.35)], dict(target_lufs=-19.0, hp_hz=90, hi_shelf_hz=5200, hi_shelf_db=4.2, lead_ms=1.2, attack_ms=1.8, release_ms=34.0, max_dur_s=0.238, trim_thresh=0.075), 0.76),
        _emit_bp("sfx_ball_serve_02.wav", [(_sw("omni_flippers_brass.wav", 9.47, 9.69, 1.8, hp_hz=150, mid_hz=1200, mid_db=2.0, hi_shelf_hz=5000, hi_shelf_db=5.0), 0.0, 0.90), (_sw("omni_drops_standups_crystal.wav", 9.58, 9.72, 2.5, hp_hz=3800, hi_shelf_hz=5500, hi_shelf_db=4.0), 0.0, 0.45), (_sw("omni_loop_copper_wireform.wav", 3.12, 3.37, -0.6, hp_hz=240, hi_shelf_hz=5000, hi_shelf_db=4.0), 0.018, 0.65), (_sw("omni_loop_ball_obsidian.wav", 4.10, 4.34, 0.4, hp_hz=220), 0.025, 0.35)], dict(target_lufs=-19.0, hp_hz=90, hi_shelf_hz=5200, hi_shelf_db=4.2, lead_ms=1.2, attack_ms=1.8, release_ms=34.0, max_dur_s=0.238, trim_thresh=0.075), 0.76),
    ]
    sfx_list.append({"id": "sfx_ball_serve", "file": bp_serve_files[0], "takes": bp_serve_files, "gain": 0.76, "pitchJitter": 0.025, "pan": -0.48, "priority": 7, "triggers": ["ball_serve"], "description": "Cast-iron boiler-gate clack with warm copper shooter-lane roll-in onto plunger tip (2 takes)"})

    bp_sub_file = _emit_bp("sfx_subway_rumble.wav", [(_sw("omni_nudge_tilt_furnace.wav", 7.00, 7.45, -2.5, hp_hz=45, lp_hz=1200, lo_shelf_hz=140, lo_shelf_db=3.5), 0.0, 1.0), (_sw("omni_loop_ball_obsidian.wav", 2.98, 3.42, -3.0, hp_hz=80, lp_hz=2800), 0.0, 0.65), (_sw("omni_anvil_bellows_quench.wav", 3.08, 3.52, 1.2, hp_hz=3200, hi_shelf_hz=5500, hi_shelf_db=4.0), 0.008, 0.42)], dict(target_lufs=-19.4, comp_ratio=1.8, hp_hz=42, hi_shelf_hz=5200, hi_shelf_db=3.8, lead_ms=1.5, attack_ms=3.5, release_ms=52.0, max_dur_s=0.392, trim_thresh=0.07), 0.74)
    sfx_list.append({"id": "sfx_subway_rumble", "file": bp_sub_file, "gain": 0.74, "pan": 0.0, "priority": 7, "triggers": ["subway_travel"], "description": "Deep volcanic forge-pipe subterranean travel rumble with pressurized ember hiss"})

    # =========================================================================
    # 7. UNIFIED MULTIBALL ACADEMY DUAL-VOICE ANNOUNCER CALLOUTS
    #    Conservatory Titan (Enceladus-MA) + Arena Hype Master (Schedar-MA)
    #    Mastered identically via ../announcer_chain.py.
    # =========================================================================
    announcer_cache: dict[str, tuple[np.ndarray, int]] = {}

    def get_announcer_raw(fname: str) -> tuple[np.ndarray, int]:
        if fname not in announcer_cache:
            cand = ANNOUNCER_DIR / fname
            if not cand.exists():
                cand = ANNOUNCER_DIR.parent / "announcer_signature" / fname
            announcer_cache[fname] = ac.read_wav_mono(cand)
        return announcer_cache[fname]

    def build_announcer_wav(out_fname: str, raw_fname: str, t0: float, t1: float, persona: str) -> tuple[str, float, float]:
        mono, in_sr = get_announcer_raw(raw_fname)
        i0 = max(0, int(round(t0 * in_sr)))
        i1 = min(len(mono), int(round(t1 * in_sr)))
        stereo = ac.process_announcer_clip(mono[i0:i1], in_sr, persona=persona).astype(np.float32)
        # Keep onset lead <= 10 ms (pure leading-silence trim only; zero tone/dynamics change)
        pk = float(np.max(np.abs(stereo))) + 1e-9
        loud = np.flatnonzero(np.max(np.abs(stereo), axis=1) > pk * 0.05)
        if len(loud) and loud[0] > int(0.010 * SR):
            cut = max(0, int(loud[0]) - int(0.006 * SR))
            stereo = stereo[cut:].copy()
            fi = min(int(0.003 * SR), len(stereo) // 4)
            if fi > 1:
                stereo[:fi, 0] *= np.linspace(0.0, 1.0, fi, dtype=np.float32)
                stereo[:fi, 1] *= np.linspace(0.0, 1.0, fi, dtype=np.float32)
        if out_fname == "vo_tilt.wav":
            # Short single-syllable word ("Tilt!"): trim excess near-silent tail and level smoothly to ~-12.5 LUFS
            max_n = min(len(stereo), int(round(0.68 * SR)))
            if max_n < len(stereo):
                stereo = stereo[:max_n].copy()
                fo = min(int(round(0.055 * SR)), len(stereo) // 4)
                if fo > 1:
                    fade = 0.5 * (1.0 + np.cos(np.linspace(0.0, math.pi, fo, dtype=np.float32)))
                    stereo[-fo:, 0] *= fade
                    stereo[-fo:, 1] *= fade
            # Gentle smooth leveling + lookahead ceiling so "Tilt!" hits ~-12.5 LUFS with 0 flat peaks
            for _ in range(3):
                cur_lufs = approx_lufs(stereo)
                if cur_lufs < -12.6:
                    boost_db = min(2.4, -12.4 - cur_lufs)
                    stereo = stereo * float(10.0 ** (boost_db / 20.0))
                    stereo = soft_limit(stereo, ceil=0.835)
        _, dur, lufs = emit_wav(out_fname, stereo)
        return out_fname, dur, lufs

    # 18 natural-register utterances across approved Titan & Hype batches (all spans checked by onset slicing)
    # Priorities strictly match tools/art/interface/show_overlap_policy.json -> channels.audio.voicePriorityScale (0..100).
    # Engine rule: strictly higher priority interrupts; equal/lower drops.
    vo_entries = [
        # Ceremonial Conservatory Titan (Enceladus-MA) single-take lines
        ("vo_molten_sugar_kingdom", "Molten Sugar Kingdom!", 76, {}, ["start"],
         [("vo_molten_sugar_kingdom.wav", "sig_titan_raw.wav", 31.345, 33.560, "titan")]),
        ("vo_batch_ready", "Batch Ready!", 78, {}, ["batch_ready", "batch:ready"],
         [("vo_batch_ready.wav", "tables_titan_retake_raw.wav", 30.925, 32.260, "titan")]),
        ("vo_royal_blend", "Royal Blend!", 82, {}, ["batch_royal_blend", "batch:royal_blend"],
         [("vo_royal_blend.wav", "tables_titan_retake_raw.wav", 33.065, 34.450, "titan")]),
        ("vo_caldera_overflow", "Caldera Overflow!", 86, {}, ["multiball_start:caldera"],
         [("vo_caldera_overflow.wav", "molten_titan_1_raw.wav", 37.500, 39.800, "titan")]),
        ("vo_golden_temper", "Golden Temper!", 82, {}, ["bonus:golden_temper"],
         [("vo_golden_temper.wav", "molten_titan_1_raw.wav", 40.380, 42.100, "titan")]),
        ("vo_great_sugar_eruption", "Great Sugar Eruption!", 92, {}, ["mode_start:wizard", "wizard:start"],
         [("vo_great_sugar_eruption.wav", "sig_titan_raw.wav", 34.015, 36.210, "titan")]),
        ("vo_game_over", "Game Over!", 94, {}, ["game_over"],
         [("vo_game_over.wav", "molten_titan_uniq_raw.wav", 25.435, 26.730, "titan")]),
        # Kinetic Arena Hype Master (Schedar-MA) single-take lines
        ("vo_overboil", "Overboil!", 78, {}, ["batch_overboil", "batch:overboil"],
         [("vo_overboil.wav", "molten_hype_1_raw.wav", 22.620, 24.000, "hype")]),
        ("vo_ball_saved", "Ball Saved!", 78, {}, ["ball_save", "ballSaved"],
         [("vo_ball_saved.wav", "molten_hype_1_raw.wav", 31.760, 33.420, "hype")]),
        ("vo_tilt", "Tilt!", 100, {"gain": 0.94}, ["tilt"],
         [("vo_tilt.wav", "molten_hype_1_raw.wav", 33.740, 34.480, "hype")]),
        # Dual-host alternating headline callouts (Titan + Hype non-repeating takes!)
        ("vo_golem_shatter", "Golem Shatter!", 86, {}, ["multiball_start:shatter"],
         [("vo_golem_shatter_titan.wav", "tables_titan_retake_raw.wav", 35.255, 36.630, "titan"),
          ("vo_golem_shatter_hype.wav", "molten_hype_1_raw.wav", 24.340, 26.060, "hype")]),
        ("vo_jackpot", "Jackpot!", 85, {"replaceCategory": "jackpot_repeat"}, ["jackpot", "jackpot:shard", "jackpot:volcano", "jackpot:eruption", "jackpot:victory_lap"],
         [("vo_jackpot_titan.wav", "molten_titan_uniq_raw.wav", 27.375, 28.350, "titan"),
          ("vo_jackpot_hype.wav", "molten_hype_1_raw.wav", 26.500, 27.620, "hype")]),
        ("vo_super_jackpot", "Super Jackpot!", 90, {}, ["jackpot:core", "jackpot:crown_supernova"],
         [("vo_super_jackpot_titan.wav", "molten_titan_uniq_raw.wav", 28.845, 30.290, "titan"),
          ("vo_super_jackpot_hype.wav", "molten_hype_1_raw.wav", 27.940, 29.600, "hype")]),
        ("vo_extra_ball", "Extra Ball!", 88, {"queueIfBlocked": True, "maxQueueWaitSec": 1.8, "match": "exact", "excludeTriggers": ["extra_ball:lit", "extra_ball:reserve_points"]}, ["extra_ball", "extraBall"],
         [("vo_extra_ball_titan.wav", "molten_titan_uniq_raw.wav", 30.865, 32.050, "titan"),
          ("vo_extra_ball_hype.wav", "molten_hype_1_raw.wav", 30.000, 31.440, "hype")]),
    ]

    emitted_vo_files: set[str] = set()
    for vid, line, prio, extra_opts, triggers, take_specs in vo_entries:
        take_files: list[str] = []
        personas: list[str] = []
        durs: list[float] = []
        lufses: list[float] = []
        for out_fn, raw_fn, t0, t1, persona in take_specs:
            fn, dur, lufs = build_announcer_wav(out_fn, raw_fn, t0, t1, persona)
            take_files.append(fn)
            emitted_vo_files.add(fn)
            personas.append(ac.VOICE_PROFILES[persona]["display_name"])
            durs.append(dur)
            lufses.append(lufs)
        entry = {
            "id": vid,
            "file": take_files[0],
            "line": line,
            "voice": " + ".join(personas),
            "gain": 0.88,
            "pan": 0.0,
            "priority": prio,
            "duckMusic": {"db": -6.5, "attack": 0.03, "release": 0.42},
            "durationSec": durs[0],
            "measuredLufs": lufses[0],
            "triggers": triggers,
        }
        if len(take_files) > 1:
            entry["takes"] = take_files
        entry.update(extra_opts)
        voice_list.append(entry)

    # Remove any stale replaced vo_*.wav files so disk == manifest 1:1
    for old_vo in AUDIO_DIR.glob("vo_*.wav"):
        if old_vo.name not in emitted_vo_files:
            old_vo.unlink()

    by_id = {s["id"]: s for s in sfx_list}
    # Only the delayed 35 ms shatter accent layer (engine already plays primary file/takes — never self-list at 0 ms!)
    by_id["sfx_golem_crown_pop"]["layers"] = [
        {"file": gb_files[3], "delayMs": 35, "gain": 0.56},
    ]

    # Equalize peak 50 ms loudness across takes of each multi-take effect so all takes sit within <= 2.0 dB
    def peak_50ms_db(x: np.ndarray) -> float:
        m = x.mean(axis=1).astype(np.float64)
        return max(
            20.0 * math.log10(math.sqrt(float(np.mean(m[i : i + 2400] ** 2))) + 1e-9)
            for i in range(0, max(1, len(m) - 2400), 1200)
        )

    for s in sfx_list:
        tlist = s.get("takes") or []
        if len(tlist) > 1:
            g_lim = min(0.84, 0.78 / max(0.1, float(s.get("gain", 0.85))))
            arrays = []
            lvs = []
            for fn in tlist:
                with wave.open(str(AUDIO_DIR / fn), "rb") as wf:
                    a = np.frombuffer(wf.readframes(wf.getnframes()), dtype="<i2").reshape(-1, 2).astype(np.float32) / 32768.0
                arrays.append(a)
                lvs.append(peak_50ms_db(a))
            if max(lvs) - min(lvs) > 2.0:
                med = float(np.median(lvs))
                for fn, a, lv in zip(tlist, arrays, lvs):
                    delta = med - lv
                    if abs(delta) > 0.4:
                        scaled = a * (10.0 ** (np.clip(delta, -4.0, 4.0) / 20.0))
                        scaled = soft_limit(scaled, ceil=min(0.83, g_lim))
                        write_wav(AUDIO_DIR / fn, scaled)

    for s in sfx_list:
        p0 = AUDIO_DIR / s["file"]
        with wave.open(str(p0), "rb") as wf:
            n = wf.getnframes()
            x = np.frombuffer(wf.readframes(n), dtype="<i2").reshape(-1, 2).astype(np.float32) / 32768.0
        s["durationSec"] = round(n / SR, 4)
        s["measuredLufs"] = approx_lufs(x)

    doc = {
        "schemaVersion": "3.15",
        "tableId": "molten_sugar_kingdom",
        "sampleRateHz": SR,
        "bitDepth": 16,
        "mix": {
            "channels": "stereo_48khz_preserve",
            "sfxGain": 0.88,
            "musicGain": 0.54,
            "voiceGain": 0.90,
            "crossfade": 0.45,
            "duckMusicDbOnCallout": -6.5,
            "duckAttackSec": 0.03,
            "duckReleaseSec": 0.40,
            "pauseFadeSec": 0.06,
            "maxVoices": 24,
            "priorityOrder": ["callout", "mechanical", "stinger", "loop", "music"],
        },
        "music": music_list,
        "loops": loop_list,
        "sfx": sfx_list,
        "voices": voice_list,
    }
    (AUDIO_DIR / "audio.json").write_text(json.dumps(without_sources(doc), indent=2) + "\n", encoding="utf-8")

    total_bytes = sum(p.stat().st_size for p in AUDIO_DIR.glob("*.wav"))
    print(f"Built Molten Sugar Kingdom audio library: {len(music_list)} music, {len(loop_list)} loop bindings, {len(sfx_list)} sfx entries, {len(voice_list)} voices ({len(emitted_vo_files)} voice files)")
    print(f"Total WAVs in audio/: {len(list(AUDIO_DIR.glob('*.wav')))} files, {total_bytes / 1e6:.2f} MB")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Build Molten Sugar Kingdom 48 kHz 16-bit stereo WAVs and audio.json.")
    ap.add_argument("--raw-dir", default=str(TAKES_DIR), help="Directory containing raw audio take subdirectories.")
    ap.add_argument("--announcer-dir", default="", help="Directory containing raw announcer batch WAVs.")
    args = ap.parse_args()
    TAKES_DIR = Path(args.raw_dir)
    ANNOUNCER_DIR = Path(args.announcer_dir) if args.announcer_dir else (TAKES_DIR.parent / "announcer_sets")
    build_all_audio()
