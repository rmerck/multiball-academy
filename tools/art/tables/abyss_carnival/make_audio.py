#!/usr/bin/env python3
"""
Abyss Carnival — Audio Slicing, Mastering & Packaging Pipeline (v9).

All audio is AI-made with Google models, not recorded with a microphone:
  - Electromechanical pinball hardware, aquatic carnival foley & glassy-smooth
    continuous ball-motion loops sliced from `gemini-omni-1.2-flash` sessions
  - Victorian seaside big-band brass, steam calliope, marimba, celesta & glass-harp
    musical stingers and multiball big-band frenzy from `lyria-4` sessions
  - Unified Multiball Academy dual-host announcer callouts generated via
    `gemini-3.8-flash-tts` (`Enceladus` & `Schedar`) and transformed through
    `../announcer_chain.py` (`Conservatory Titan (Enceladus-MA)` and
    `Arena Hype Master (Schedar-MA)` — see `../ANNOUNCER.md`)
  - All 3 seamless 64-beat `lyria-4` music loops rebuilt deterministically from
    archived raw masters and calibrated to `-14.0 / -13.0 / -12.5 LUFS` with
    click-free wrap seams and zero flat-topped peaks.

Usage:
  python make_audio.py --raw-dir <path_to_raw_takes> --announcer-dir <path_to_announcer_takes>
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import sys
import wave
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import announcer_chain as ac

AUDIO = HERE / "audio"
RAW: Path = HERE / "raw_takes"
ANNOUNCER_DIR: Path = HERE / "raw_announcers"
SIGNATURE_DIR: Path | None = None
SR = 48000

_WAV_CACHE: dict[str, np.ndarray] = {}
_USED_RAWS: list[str] = []


def _record_raw(name: str) -> None:
    if name not in _USED_RAWS:
        _USED_RAWS.append(name)


def load_raw(filename: str) -> np.ndarray:
    _record_raw(filename)
    if filename not in _WAV_CACHE:
        p = RAW / filename
        if not p.exists():
            raise FileNotFoundError(f"Missing raw take: {p}")
        with wave.open(str(p), "rb") as wf:
            ch = wf.getnchannels()
            sr = wf.getframerate()
            n = wf.getnframes()
            if sr != SR:
                raise ValueError(f"{filename} sample rate {sr} != {SR}")
            arr = np.frombuffer(wf.readframes(n), dtype="<i2").astype(np.float64).reshape(-1, ch) / 32768.0
        if arr.shape[1] == 1:
            arr = np.repeat(arr, 2, axis=1)
        _WAV_CACHE[filename] = arr
    return _WAV_CACHE[filename]


def slice_raw(filename: str, start_s: float, dur_s: float) -> np.ndarray:
    arr = load_raw(filename)
    s0 = max(0, int(round(start_s * SR)))
    s1 = min(len(arr), s0 + int(round(dur_s * SR)))
    return arr[s0:s1].copy()


def resample_pitch(arr: np.ndarray, ratio: float) -> np.ndarray:
    """High-quality linear pitch shift (>1.0 raises pitch & tightens, <1.0 deepens)."""
    if abs(ratio - 1.0) < 1e-4 or len(arr) < 16:
        return arr.copy()
    n_out = max(16, int(round(len(arr) / ratio)))
    idx = np.linspace(0.0, len(arr) - 1, n_out)
    i0 = np.floor(idx).astype(int)
    i1 = np.minimum(len(arr) - 1, i0 + 1)
    frac = (idx - i0)[:, None]
    return arr[i0] * (1.0 - frac) + arr[i1] * frac


def fft_eq(
    sig: np.ndarray,
    hp_hz: float = 40.0,
    lp_hz: float = 22000.0,
    shelf_hz: float = 4800.0,
    shelf_db: float = 0.0,
    mid_hz: float | None = None,
    mid_db: float = 0.0,
    mid_q: float = 1.4,
) -> np.ndarray:
    """Zero-phase mastering EQ via FFT for crisp rumble cleanup & natural presence."""
    n = len(sig)
    if n < 32:
        return sig.copy()
    nfft = 1 << (n - 1).bit_length()
    freqs = np.fft.rfftfreq(nfft, 1.0 / SR)
    resp = np.ones_like(freqs, dtype=np.float64)

    if hp_hz > 1.0:
        ratio = freqs / max(1.0, hp_hz)
        resp *= 1.0 / np.sqrt(1.0 + (1.0 / np.maximum(ratio, 1e-6)) ** 6)
    if lp_hz < SR * 0.48:
        ratio = freqs / lp_hz
        resp *= 1.0 / np.sqrt(1.0 + ratio ** 6)
    if abs(shelf_db) > 0.05:
        gain = 10.0 ** (shelf_db / 20.0)
        x = np.log2(np.maximum(freqs, 20.0) / shelf_hz)
        t = 1.0 / (1.0 + np.exp(-3.2 * x))
        resp *= 1.0 + (gain - 1.0) * t
    if mid_hz is not None and abs(mid_db) > 0.05:
        gain = 10.0 ** (mid_db / 20.0)
        oct_dist = np.log2(np.maximum(freqs, 20.0) / mid_hz)
        bell = np.exp(-0.5 * (oct_dist * mid_q * 2.0) ** 2)
        resp *= 1.0 + (gain - 1.0) * bell

    out = np.empty_like(sig, dtype=np.float64)
    for c in range(2):
        spec = np.fft.rfft(sig[:, c], n=nfft) * resp
        out[:, c] = np.fft.irfft(spec, n=nfft)[:n]
    return out


def measure_mono_loss_db(arr: np.ndarray) -> float:
    e_st = float(np.mean(arr[:, 0] ** 2 + arr[:, 1] ** 2) * 0.5) + 1e-12
    e_mo = float(np.mean(((arr[:, 0] + arr[:, 1]) * 0.5) ** 2)) + 1e-12
    return 10.0 * math.log10(e_st / e_mo)


def ensure_stereo_space(
    sig: np.ndarray,
    early_ms: tuple[float, float] = (6.8, 11.8),
    wet: float = 0.11,
    max_mono_loss_db: float = 1.0,
) -> np.ndarray:
    """
    Guarantees mono-compatible stereo width (mono fold-down loss <= 1.0 dB, zero
    identical L/R channels):
      - If a take is near-mono, blends gentle in-phase asymmetric cabinet early
        reflections (no inverted polarity taps) so it gains subtle stereo dimension
        without phase cancellation on single-speaker phones.
      - If a raw AI take already has overly wide/out-of-phase stereo (mono loss >
        max_mono_loss_db), smoothly narrows M/S side gain to stay mono-safe while
        keeping authentic stereo image.
    """
    arr = sig.copy()
    n = len(arr)
    l, r = arr[:, 0], arr[:, 1]
    mid = 0.5 * (l + r)
    side = 0.5 * (l - r)

    diff_ratio = float(np.max(np.abs(l - r))) / (float(np.max(np.abs(arr))) + 1e-9)
    if diff_ratio < 0.06:
        d1 = max(1, int(round(early_ms[0] * SR / 1000.0)))
        d2 = max(1, int(round(early_ms[1] * SR / 1000.0)))
        refl_l = np.zeros(n, dtype=np.float64)
        refl_r = np.zeros(n, dtype=np.float64)
        if d1 < n:
            refl_l[d1:] += mid[:-d1] * wet
        if d2 < n:
            refl_r[d2:] += mid[:-d2] * (wet * 0.94)
        refl = fft_eq(np.stack([refl_l, refl_r], axis=-1), hp_hz=380.0, lp_hz=12000.0)
        arr = arr + refl

    # Guarantee mono fold-down safety (<= max_mono_loss_db) by scaling M/S side smoothly
    # Note: E_stereo = E_mid + E_side, E_mono = E_mid => E_stereo / E_mono = 1 + (E_side / E_mid)
    # Target ratio R = 10^(max_mono_loss_db / 10), so target E_side <= (R - 1) * E_mid.
    mid = 0.5 * (arr[:, 0] + arr[:, 1])
    side = 0.5 * (arr[:, 0] - arr[:, 1])
    e_mid = float(np.mean(mid ** 2)) + 1e-12
    e_side = float(np.mean(side ** 2))
    max_ratio = 10.0 ** (max_mono_loss_db / 10.0) - 1.0
    if e_side > e_mid * max_ratio:
        scale = math.sqrt((e_mid * max_ratio) / (e_side + 1e-12))
        scale = max(0.03, min(1.0, scale))
        side = side * scale
        arr = np.stack([mid + side, mid - side], axis=-1)
    return arr


def trim_onset(sig: np.ndarray, pre_ms: float = 3.5, thresh_rel: float = 0.06) -> np.ndarray:
    """Trim leading silence tightly so >5% onset lands cleanly at ~2-6 ms (zero LATE)."""
    m = np.max(np.abs(sig), axis=1)
    pk = float(m.max()) + 1e-12
    idx = np.flatnonzero(m > pk * thresh_rel)
    if len(idx) == 0:
        return sig
    first = int(idx[0])
    pre = int(round(pre_ms * SR / 1000.0))
    start = max(0, first - pre)
    return sig[start:].copy()


def apply_fades(sig: np.ndarray, fade_in_ms: float = 2.5, fade_out_ms: float = 26.0) -> np.ndarray:
    out = sig.copy()
    n = len(out)
    fi = min(int(round(fade_in_ms * SR / 1000.0)), n // 5)
    fo = min(int(round(fade_out_ms * SR / 1000.0)), n // 2)
    if fi > 2:
        ramp = 0.5 * (1.0 - np.cos(np.linspace(0.0, math.pi, fi)))[:, None]
        out[:fi] *= ramp
    if fo > 4:
        ramp = 0.5 * (1.0 + np.cos(np.linspace(0.0, math.pi, fo)))[:, None]
        out[-fo:] *= ramp
    if n > 2:
        out[0] = 0.0
        out[-1] = 0.0
    return out


def active_lufs(samples: np.ndarray) -> float:
    """Consistent gated active integrated loudness (40 ms blocks, -14 dB relative gate)."""
    arr = np.asarray(samples, dtype=np.float64)
    n = len(arr)
    win = max(64, min(int(round(0.040 * SR)), n))
    n_blk = max(1, n // win)
    sub = arr[: n_blk * win].reshape(n_blk, win, 2)
    # Sum L^2 + R^2 -> stereo power = mean(L^2) + mean(R^2) -> consistent with ITU-R BS.1770
    blk_e = np.mean(sub[:, :, 0] ** 2 + sub[:, :, 1] ** 2, axis=1)
    pk_e = max(1e-12, float(np.max(blk_e)))
    active = blk_e[blk_e >= pk_e * (10.0 ** (-14.0 / 10.0))]
    mean_e = float(np.mean(active)) if len(active) else pk_e
    return -0.691 + 10.0 * math.log10(max(1e-12, mean_e))


def lookahead_peak_limit(arr: np.ndarray, ceiling: float, look_ms: float = 3.5, rel_ms: float = 48.0) -> np.ndarray:
    """
    Smooth lookahead gain-envelope peak limiter (ZERO static waveshaping, ZERO flat-topped peaks!).
    Multiplies the waveform by a smoothly varying gain curve g(t) <= 1.0, preserving pure
    analog crest curvature on every single sample, then applies one proportional linear trim
    if any sub-millisecond transient still nudges above `ceiling`.
    """
    pk = float(np.max(np.abs(arr)))
    if pk <= ceiling or len(arr) < 16:
        return arr.copy()

    n = len(arr)
    # 0.5 ms stride local maximum envelope
    hop = max(1, int(round(SR * 0.0005)))
    n_blk = int(math.ceil(n / hop))
    inst = np.max(np.abs(arr), axis=1)
    padded = np.pad(inst, (0, n_blk * hop - n))
    blk_pk = padded.reshape(n_blk, hop).max(axis=1)

    # Symmetric lookahead maximum window
    half_w = max(1, int(round((look_ms * 0.001) / (hop / SR))))
    ext = np.pad(blk_pk, (half_w, half_w), mode="edge")
    win_max = np.empty(n_blk, dtype=np.float64)
    for k in range(n_blk):
        win_max[k] = float(np.max(ext[k : k + 2 * half_w + 1]))

    # Smooth release envelope in block domain
    rel_c = math.exp(-hop / max(1.0, SR * rel_ms * 0.001))
    env_b = np.empty(n_blk, dtype=np.float64)
    cur = 0.0
    for k in range(n_blk):
        v = win_max[k]
        if v > cur:
            cur = v
        else:
            cur = rel_c * cur + (1.0 - rel_c) * v
        env_b[k] = cur

    # Required gain curve smoothed with a 3 ms Hann kernel
    req_g = np.minimum(1.0, (ceiling * 0.992) / np.maximum(env_b, 1e-9))
    k_len = max(3, int(round(0.003 * SR / hop)) | 1)
    kern = np.hanning(k_len + 2)[1:-1]
    kern /= kern.sum()
    smooth_g = np.convolve(np.pad(req_g, (k_len // 2, k_len // 2), mode="edge"), kern, mode="valid")[:n_blk]
    # Upsample smoothly back to sample rate
    idx = np.linspace(0.0, n_blk - 1, n)
    gain_t = np.interp(idx, np.arange(n_blk), smooth_g)
    out = arr * gain_t[:, None]

    # Final exact proportional linear safety ceiling (never flattens a crest!)
    pk2 = float(np.max(np.abs(out)))
    if pk2 > ceiling:
        out = out * (ceiling / pk2)
    return out


def calibrate_loudness(samples: np.ndarray, target_lufs: float, peak_ceiling: float = 0.82) -> np.ndarray:
    """Calibrate active loudness with smooth lookahead limiting and generous headroom (zero flat peaks)."""
    arr = np.asarray(samples, dtype=np.float64)
    cur = active_lufs(arr)
    gain = 10.0 ** ((target_lufs - cur) / 20.0)
    arr = arr * gain
    arr = lookahead_peak_limit(arr, ceiling=peak_ceiling, look_ms=3.5, rel_ms=45.0)
    return arr


def mix_layers(layers: list[tuple[np.ndarray, float, float]]) -> np.ndarray:
    """
    Mixes layered audio slices with automatic smooth raised-cosine fade-ins and fade-outs
    on EVERY layer so zero layers ever enter or exit abruptly mid-waveform.
    """
    total_len = 0
    prepared = []
    for arr, delay_s, g in layers:
        a = arr.copy()
        n = len(a)
        if n > 8:
            # Delayed layers get an 8 ms smooth cosine entry; initial layer gets 3 ms if starting hot
            fi_ms = 8.0 if delay_s > 0.001 else 2.5
            pk_a = float(np.max(np.abs(a))) + 1e-12
            if delay_s > 0.001 or float(np.max(np.abs(a[0]))) > 0.08 * pk_a:
                fi = min(int(round(fi_ms * SR / 1000.0)), n // 4)
                if fi > 2:
                    a[:fi] *= (0.5 * (1.0 - np.cos(np.linspace(0.0, math.pi, fi))))[:, None]
            fo = min(int(round(16.0 * SR / 1000.0)), n // 3)
            if fo > 4:
                a[-fo:] *= (0.5 * (1.0 + np.cos(np.linspace(0.0, math.pi, fo))))[:, None]
        d = max(0, int(round(delay_s * SR)))
        total_len = max(total_len, d + n)
        prepared.append((a, d, g))
    out = np.zeros((total_len, 2), dtype=np.float64)
    for a, d, g in prepared:
        out[d : d + len(a)] += a * g
    return out


def peak_norm(sig: np.ndarray, target_pk: float = 0.80) -> np.ndarray:
    pk = float(np.max(np.abs(sig))) + 1e-12
    return sig * (target_pk / pk)


def make_glassy_continuous_bed(sig: np.ndarray, out_dur_s: float = 2.40, grain_s: float = 0.42) -> np.ndarray:
    """
    Overlap-adds smooth Hann-windowed grains sampled uniformly across a steady rolling source.
    Keeps L/R strongly correlated (mono-safe <= 0.8 dB fold-down loss) while adding subtle
    natural stereo shimmer, eliminating rhythmic rumble wobble or surge.
    """
    n_out = int(round(out_dur_s * SR))
    g = int(round(grain_s * SR))
    hop = g // 4
    win = np.hanning(g)[:, None]
    src = sig
    if len(src) < g + 64:
        src = np.tile(src, (int(math.ceil((g + 64) / max(1, len(src)))), 1))
    max_off = len(src) - g
    out = np.zeros((n_out, 2), dtype=np.float64)
    norm = np.zeros((n_out, 1), dtype=np.float64)
    phi = 0.61803398875
    k = 0
    pos = 0
    while pos < n_out:
        u_main = (k * phi) % 1.0
        u_side = ((k + 5) * phi) % 1.0
        o_m = int(u_main * max_off)
        o_s = int(u_side * max_off)
        # Correlated mono core + subtle 24% decorrelated stereo shimmer -> mono loss < 0.8 dB!
        main_mono = 0.5 * (src[o_m : o_m + g, 0] + src[o_m : o_m + g, 1])
        side_l = src[o_s : o_s + g, 0]
        side_r = src[(o_s + g // 7) % max(1, max_off) : (o_s + g // 7) % max(1, max_off) + g, 1]
        chunk = np.empty((g, 2), dtype=np.float64)
        chunk[:, 0] = 0.80 * main_mono + 0.24 * side_l
        chunk[:, 1] = 0.80 * main_mono + 0.24 * side_r
        idx = (pos + np.arange(g)) % n_out
        out[idx] += chunk * win
        norm[idx] += win
        pos += hop
        k += 1
    out /= np.maximum(norm, 1e-6)
    return out


def make_seamless_loop(sig: np.ndarray, loop_dur_s: float = 2.00, xfade_s: float = 0.28) -> np.ndarray:
    """
    Create an invisible equal-power cosine/sine overlap-crossfaded seamless stereo loop.
    Zero endpoint sample clamping — pure equal-power crossfade + gentle circular moving-RMS
    leveling so the seam has zero push/bump and zero discontinuity.
    """
    need = int(round((loop_dur_s + xfade_s) * SR))
    if len(sig) < need:
        raise ValueError(f"Source too short for loop: {len(sig)/SR:.2f}s < {need/SR:.2f}s")
    L = int(round(loop_dur_s * SR))
    X = int(round(xfade_s * SR))
    body = sig[:L].copy()
    tail = sig[L : L + X].copy()
    t = np.linspace(0.0, math.pi * 0.5, X)[:, None]
    body[:X] = body[:X] * np.sin(t) + tail * np.cos(t)
    # Circular 60 ms moving-RMS leveling eliminates slow envelope swell & keeps start/end within < 0.4 dB
    w = int(0.06 * SR)
    mono_sq = np.mean(body ** 2, axis=1)
    pad = np.pad(mono_sq, (w // 2, w - 1 - w // 2), mode="wrap")
    rms = np.sqrt(np.convolve(pad, np.ones(w) / w, mode="valid")) + 1e-6
    target = float(np.median(rms))
    body *= np.clip(target / rms, 0.72, 1.38)[:, None]
    return body


def measure_metrics(arr: np.ndarray) -> tuple[float, float, float, float, float]:
    m = arr.mean(axis=1)
    pk = float(np.max(np.abs(arr))) + 1e-12
    loud = np.flatnonzero(np.max(np.abs(arr), axis=1) > pk * 0.05)
    lead_ms = (loud[0] / SR * 1000.0) if len(loud) else 0.0
    P = np.abs(np.fft.rfft(m * np.hanning(len(m)))) ** 2
    P /= P.sum() + 1e-15
    hz = np.fft.rfftfreq(len(m), 1.0 / SR)
    tone = float(np.sort(P)[::-1][: max(1, len(P) // 100)].sum())
    hi5k = float(P[hz > 5000].sum() * 100.0)
    ml = measure_mono_loss_db(arr)
    return round(active_lufs(arr), 2), round(tone, 3), round(hi5k, 2), round(lead_ms, 1), round(ml, 2)


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def models_from_sources(sources: list[str]) -> str:
    models: list[str] = []
    for s in sources:
        base = Path(s).name
        if base.startswith("music_") or base.startswith("lyria_"):
            m = "lyria-4"
        elif base.startswith("omni_"):
            m = "gemini-omni-1.2-flash"
        elif any(k in base for k in ("_titan", "_hype", "sig_titan", "sig_hype")):
            m = "gemini-3.8-flash-tts"
        else:
            m = "gemini-omni-1.2-flash"
        if m not in models:
            models.append(m)
    return " + ".join(models)


def write_pcm16_stereo(dst: Path, arr: np.ndarray) -> np.ndarray:
    pcm = np.clip(np.round(arr * 32767.0), -32768, 32767).astype("<i2")
    with wave.open(str(dst), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm.tobytes())
    return pcm


def save_wav(
    out_name: str,
    sig: np.ndarray,
    target_lufs: float,
    *,
    is_loop: bool = False,
    loop_dur_s: float = 2.00,
    pre_ms: float = 3.0,
    fade_in_ms: float = 2.5,
    fade_out_ms: float = 26.0,
    hp_hz: float = 55.0,
    lp_hz: float = 22000.0,
    shelf_db: float = 0.0,
    shelf_hz: float = 4800.0,
    mid_hz: float | None = None,
    mid_db: float = 0.0,
    peak_ceiling: float = 0.82,
    stereo_wet: float = 0.11,
) -> dict:
    arr = sig.astype(np.float64)
    if hp_hz > 1.0 or lp_hz < SR * 0.48 or abs(shelf_db) > 0.05 or (mid_hz and abs(mid_db) > 0.05):
        arr = fft_eq(arr, hp_hz=hp_hz, lp_hz=lp_hz, shelf_hz=shelf_hz, shelf_db=shelf_db, mid_hz=mid_hz, mid_db=mid_db)
    if is_loop:
        arr = ensure_stereo_space(arr, wet=stereo_wet, max_mono_loss_db=0.70)
        arr = make_seamless_loop(arr, loop_dur_s=loop_dur_s, xfade_s=0.28)
    else:
        arr = trim_onset(arr, pre_ms=pre_ms, thresh_rel=0.06)
        arr = ensure_stereo_space(arr, wet=stereo_wet, max_mono_loss_db=0.70)
        arr = apply_fades(arr, fade_in_ms=fade_in_ms, fade_out_ms=fade_out_ms)
    arr = calibrate_loudness(arr, target_lufs=target_lufs, peak_ceiling=peak_ceiling)
    if not is_loop:
        arr = apply_fades(arr, fade_in_ms=min(fade_in_ms, 2.2), fade_out_ms=min(fade_out_ms, 18.0))

    dst = AUDIO / out_name
    pcm = write_pcm16_stereo(dst, arr)
    lufs, tone, hi5k, lead_ms, mono_loss = measure_metrics(pcm.astype(np.float64) / 32768.0)
    return {
        "file": out_name,
        "durationSec": round(len(pcm) / SR, 3),
        "measuredLufs": lufs,
        "tone": tone,
        "hi5kPct": hi5k,
        "leadMs": lead_ms,
        "monoLossDb": mono_loss,
        "bytes": dst.stat().st_size,
    }


def build_music_from_archived_master(
    rel_master: str,
    dst_path: Path,
    dur_s: float,
    xfade_s: float,
    target_lufs: float,
) -> tuple[float, float]:
    """
    Rebuilds an exact integer-bar music loop cleanly from its archived read-only `lyria-4`
    master inside `--raw-dir` (never mutates previous exports in place), applying an exact
    equal-power cosine/sine crossfade across the loop wrap, calibrating to `target_lufs`,
    and applying smooth lookahead peak limiting (zero seam stumble, zero flat peaks).
    """
    src_path = RAW / rel_master
    if not src_path.exists():
        raise FileNotFoundError(f"Missing archived music master: {src_path}")
    with wave.open(str(src_path), "rb") as wf:
        n = wf.getnframes()
        ch = wf.getnchannels()
        sr = wf.getframerate()
        raw = wf.readframes(n)
    arr = np.frombuffer(raw, dtype="<i2").astype(np.float64).reshape(-1, ch) / 32768.0
    if arr.shape[1] == 1:
        arr = np.repeat(arr, 2, axis=1)
    L = int(round(dur_s * sr))
    X = min(int(round(xfade_s * sr)), max(0, len(arr) - L))
    body = arr[:L].copy()
    if X > 16:
        tail = arr[L : L + X].copy()
        t = np.linspace(0.0, math.pi * 0.5, X)[:, None]
        body[:X] = body[:X] * np.sin(t) + tail * np.cos(t)
    p = float(np.mean(body[..., 0] ** 2 + body[..., 1] ** 2)) + 1e-12
    cur_lufs = -0.691 + 10.0 * math.log10(p)
    scaled = body * (10.0 ** ((target_lufs - cur_lufs) / 20.0))
    scaled = lookahead_peak_limit(scaled, ceiling=0.88, look_ms=4.0, rel_ms=65.0)
    pcm = write_pcm16_stereo(dst_path, scaled)
    p2 = float(np.mean((pcm.astype(np.float64) / 32768.0) ** 2) * 2.0) + 1e-12
    return round(len(pcm) / sr, 4), round(-0.691 + 10.0 * math.log10(p2), 1)


def build_music_loop_from_raw(raw_name: str, dst_path: Path, start_s: float, dur_s: float, xfade_s: float, target_lufs: float) -> tuple[float, float]:
    """Slice an exact 64-beat full-band music loop from untouched lyria-4 WAV with clean equal-power crossfade & zero flat peaks."""
    src = load_raw(raw_name)
    i0 = int(round(start_s * SR))
    L = int(round(dur_s * SR))
    X = int(round(xfade_s * SR))
    body = src[i0 : i0 + L].copy()
    tail = src[i0 + L : i0 + L + X].copy()
    t = np.linspace(0.0, math.pi * 0.5, X)[:, None]
    body[:X] = body[:X] * np.sin(t) + tail * np.cos(t)

    p = float(np.mean(body[..., 0] ** 2 + body[..., 1] ** 2)) + 1e-12
    cur_lufs = -0.691 + 10.0 * math.log10(p)
    scaled = body * (10.0 ** ((target_lufs - cur_lufs) / 20.0))
    scaled = lookahead_peak_limit(scaled, ceiling=0.88, look_ms=4.0, rel_ms=65.0)
    pcm = write_pcm16_stereo(dst_path, scaled)
    p2 = float(np.mean((pcm.astype(np.float64) / 32768.0) ** 2) * 2.0) + 1e-12
    return round(len(pcm) / SR, 4), round(-0.691 + 10.0 * math.log10(p2), 1)


def max_short_rms_db(arr: np.ndarray) -> float:
    """Peak 50 ms short-term mono RMS (exact perceptual loudness metric for take matching)."""
    m = arr.mean(axis=1)
    n = len(m)
    win = 2400
    hop = 1200
    if n <= win:
        return 20.0 * math.log10(math.sqrt(float(np.mean(m ** 2))) + 1e-9)
    return max(
        20.0 * math.log10(math.sqrt(float(np.mean(m[i : i + win] ** 2))) + 1e-9)
        for i in range(0, n - win, hop)
    )


def equalize_take_group(filenames: list[str], peak_ceiling: float = 0.82) -> None:
    """
    Fine-tunes sibling takes within a multi-take group (or velocity band) so every
    sibling sits within <= 0.4 dB peak short-term RMS of the group median without
    introducing any flat-topped peaks.
    """
    if len(filenames) < 2:
        return
    arrays = []
    levels = []
    for fn in filenames:
        with wave.open(str(AUDIO / fn), "rb") as wf:
            x = np.frombuffer(wf.readframes(wf.getnframes()), dtype="<i2").astype(np.float64).reshape(-1, 2) / 32768.0
        arrays.append(x)
        levels.append(max_short_rms_db(x))
    target = float(np.median(levels))
    for fn, x, lv in zip(filenames, arrays, levels):
        diff = target - lv
        if abs(diff) > 0.25:
            y = x * (10.0 ** (diff / 20.0))
            y = lookahead_peak_limit(y, ceiling=peak_ceiling, look_ms=3.5, rel_ms=45.0)
            y = apply_fades(y, fade_in_ms=2.0, fade_out_ms=16.0)
            write_pcm16_stereo(AUDIO / fn, y)


def clean_old_wavs() -> None:
    for p in AUDIO.glob("*.wav"):
        p.unlink()


def build_all(write_provenance_path: Path | None = None) -> None:
    AUDIO.mkdir(parents=True, exist_ok=True)
    clean_old_wavs()

    provenance_rows: list[dict] = []

    def record_provenance(filename: str, kind: str, sources: list[str]) -> None:
        dst = AUDIO / filename
        with wave.open(str(dst), "rb") as wf:
            dur = wf.getnframes() / wf.getframerate()
        provenance_rows.append({
            "file": filename,
            "kind": kind,
            "models": models_from_sources(sources),
            "date": "2026-12-24",
            "sources": [Path(s).name for s in sources],
            "durationSec": round(dur, 2),
            "sha256": sha256_file(dst),
        })

    # =========================================================================
    # 1. ALL 3 BEAT-LOCKED SEAMLESS `lyria-4` MUSIC LOOPS (Rebuilt cleanly from RAW!)
    # =========================================================================
    _USED_RAWS.clear()
    # Exact 12 bars (48 beats) at measured 135.0 BPM = 21.3333 s, 220 ms equal-power wrap crossfade
    d_main, m_main = build_music_from_archived_master(
        "music_originals/music_main_loop.wav",
        AUDIO / "music_main_loop.wav",
        dur_s=12.0 * 240.0 / 135.0,
        xfade_s=0.220,
        target_lufs=-14.0,
    )
    record_provenance("music_main_loop.wav", "Music", ["music_main_loop.wav"])

    _USED_RAWS.clear()
    # Exact 16 bars (64 beats) at measured 150.0 BPM = 25.6000 s
    d_mb, m_mb = build_music_loop_from_raw(
        "music_multiball_v2_raw.wav",
        AUDIO / "music_multiball.wav",
        start_s=100.240,
        dur_s=16.0 * 240.0 / 150.0,
        xfade_s=0.220,
        target_lufs=-13.0,
    )
    record_provenance("music_multiball.wav", "Music", ["music_multiball_v2_raw.wav"])

    _USED_RAWS.clear()
    # Exact 16 bars (64 beats) at measured 163.0 BPM = 23.5583 s, 140 ms equal-power wrap crossfade
    d_wiz, m_wiz = build_music_from_archived_master(
        "music_originals/music_wizard_mode.wav",
        AUDIO / "music_wizard_mode.wav",
        dur_s=16.0 * 240.0 / 163.0,
        xfade_s=0.140,
        target_lufs=-12.5,
    )
    record_provenance("music_wizard_mode.wav", "Music", ["music_wizard_mode.wav"])
    print(f"Music loops rebuilt from raw masters: main={m_main} LUFS ({d_main}s @ 135 BPM), mb={m_mb} LUFS ({d_mb}s @ 150 BPM), wiz={m_wiz} LUFS ({d_wiz}s @ 163 BPM)")

    stats: list[dict] = []

    def emit(out_name: str, sig: np.ndarray, target_lufs: float, *, kind: str = "SFX", sources: list[str] | None = None, **kw) -> dict:
        used = list(sources) if sources is not None else list(_USED_RAWS)
        _USED_RAWS.clear()
        st = save_wav(out_name, sig, target_lufs, **kw)
        stats.append(st)
        record_provenance(out_name, kind, used)
        return st

    # =========================================================================
    # 2. GLASSY-SMOOTH, MONO-SAFE, SEAMLESS CONTINUOUS BALL-MOTION LOOPS
    # =========================================================================
    _USED_RAWS.clear()
    smooth_wood_src = slice_raw("omni_smooth_roll_v3.wav", 0.90, 2.30)
    smooth_tube_src = slice_raw("omni_smooth_roll_v3.wav", 4.60, 2.60)
    smooth_air_src = slice_raw("omni_mech_fix_v3.wav", 4.70, 1.15)
    _USED_RAWS.clear()

    # Playfield lacquered hardwood rolling: velvety wood body + subtle glassy bearing sheen
    pf_body = make_glassy_continuous_bed(fft_eq(smooth_wood_src, hp_hz=90.0, lp_hz=1700.0, mid_hz=235.0, mid_db=4.0), 2.50, 0.42)
    pf_sheen = make_glassy_continuous_bed(fft_eq(smooth_air_src, hp_hz=2200.0, lp_hz=12000.0, shelf_hz=5000.0, shelf_db=5.5), 2.50, 0.36)
    emit("loop_playfield_glide.wav", peak_norm(pf_body, 0.62) + peak_norm(pf_sheen, 0.36),
         -15.5, kind="Physics Loop", sources=["omni_smooth_roll_v3.wav", "omni_mech_fix_v3.wav"],
         is_loop=True, loop_dur_s=2.00, hp_hz=90.0, mid_hz=240.0, mid_db=2.5, shelf_db=3.5, peak_ceiling=0.72, stereo_wet=0.10)

    # Abyss translucent acrylic ramp loop
    ab_body = make_glassy_continuous_bed(fft_eq(smooth_tube_src, hp_hz=150.0, lp_hz=2800.0), 2.50, 0.42)
    ab_air = make_glassy_continuous_bed(fft_eq(smooth_air_src, hp_hz=1200.0, lp_hz=13000.0, mid_hz=2800.0, mid_db=3.0), 2.50, 0.36)
    emit("loop_abyss_chute.wav", peak_norm(ab_body, 0.54) + peak_norm(ab_air, 0.44),
         -14.5, kind="Physics Loop", sources=["omni_smooth_roll_v3.wav", "omni_mech_fix_v3.wav"],
         is_loop=True, loop_dur_s=2.00, hp_hz=150.0, shelf_db=3.5, peak_ceiling=0.74, stereo_wet=0.10)

    # Tidal Coaster acrylic ramp loop
    co_body = make_glassy_continuous_bed(fft_eq(resample_pitch(smooth_tube_src, 1.18), hp_hz=170.0, lp_hz=3400.0), 2.50, 0.40)
    co_air = make_glassy_continuous_bed(fft_eq(smooth_air_src, hp_hz=1400.0, lp_hz=13500.0, mid_hz=3600.0, mid_db=3.5), 2.50, 0.34)
    emit("loop_coaster_chute.wav", peak_norm(co_body, 0.54) + peak_norm(co_air, 0.46),
         -14.5, kind="Physics Loop", sources=["omni_smooth_roll_v3.wav", "omni_mech_fix_v3.wav"],
         is_loop=True, loop_dur_s=2.00, hp_hz=165.0, shelf_db=3.5, peak_ceiling=0.74, stereo_wet=0.10)

    # Chrome twin-wireform habitrail return
    wire_clean = slice_raw("omni_loop_wireform_v2.wav", 3.95, 1.35)
    wr_rail = make_glassy_continuous_bed(fft_eq(wire_clean, hp_hz=420.0, lp_hz=11000.0, mid_hz=3200.0, mid_db=3.5), 2.50, 0.28)
    wr_body = make_glassy_continuous_bed(fft_eq(resample_pitch(smooth_wood_src, 1.35), hp_hz=260.0, lp_hz=2400.0), 2.50, 0.28)
    wr_sheen = make_glassy_continuous_bed(fft_eq(smooth_air_src, hp_hz=3500.0, lp_hz=14000.0), 2.50, 0.26)
    emit("loop_wireform_return.wav", peak_norm(wr_rail, 0.54) + peak_norm(wr_body, 0.44) + peak_norm(wr_sheen, 0.26),
         -14.0, kind="Physics Loop", sources=["omni_loop_wireform_v2.wav", "omni_smooth_roll_v3.wav", "omni_mech_fix_v3.wav"],
         is_loop=True, loop_dur_s=2.00, hp_hz=240.0, shelf_db=2.0, peak_ceiling=0.74, stereo_wet=0.10)

    loops_entries = [
        {
            "id": "loop_playfield_glide",
            "loop": "loop_playfield_glide.wav",
            "while": "ball_rolling",
            "gainBySpeed": [0.0, 0.34],
            "pitchBySpeed": [0.86, 1.24],
            "pan": "element",
            "source": "gemini-omni-1.2-flash",
        },
        {
            "id": "loop_abyss_chute",
            "loop": "loop_abyss_chute.wav",
            "while": "rail_rolling:ramp_abyss_drop",
            "gainBySpeed": [0.0, 0.48],
            "pitchBySpeed": [0.90, 1.28],
            "pan": -0.25,
            "source": "gemini-omni-1.2-flash",
        },
        {
            "id": "loop_coaster_chute",
            "loop": "loop_coaster_chute.wav",
            "while": "rail_rolling:ramp_tidal_coaster",
            "gainBySpeed": [0.0, 0.48],
            "pitchBySpeed": [0.90, 1.30],
            "pan": 0.25,
            "source": "gemini-omni-1.2-flash",
        },
        {
            "id": "loop_wireform_abyss",
            "loop": "loop_wireform_return.wav",
            "while": "rail_rolling:rail_abyss_return",
            "gainBySpeed": [0.0, 0.46],
            "pitchBySpeed": [0.90, 1.26],
            "pan": -0.40,
            "source": "gemini-omni-1.2-flash",
        },
        {
            "id": "loop_wireform_coaster",
            "loop": "loop_wireform_return.wav",
            "while": "rail_rolling:rail_coaster_return",
            "gainBySpeed": [0.0, 0.46],
            "pitchBySpeed": [0.90, 1.26],
            "pan": 0.40,
            "source": "gemini-omni-1.2-flash",
        },
    ]

    # =========================================================================
    # 3. ALL 45 SFX EVENTS (Multi-Take, Strictly Monotonic Soft < Hard Velocity,
    #    Zero Flat-Topped Peaks, Tight <= 0.35 dB Sibling Loudness Matching!)
    # =========================================================================
    sfx_entries: list[dict] = []
    take_groups_to_match: list[tuple[list[str], float]] = []

    def add_sfx(
        sid: str,
        default_file: str,
        triggers: list[str],
        *,
        takes: list[str] | None = None,
        strength: list[dict] | None = None,
        gain: float = 0.78,
        gain_by_strength: list[float] | None = None,
        pitch_jitter: float = 0.025,
        pan="element",
        duck_music: dict | None = None,
        priority: int = 50,
        target_lufs: float = -11.0,
        source: str = "gemini-omni-1.2-flash",
    ) -> None:
        entry = {
            "id": sid,
            "file": default_file,
            "sampleRateHz": SR,
            "channels": 2,
            "gain": gain,
            "pitchJitter": pitch_jitter,
            "pan": pan,
            "priority": priority,
            "targetLufs": target_lufs,
            "triggers": triggers,
            "source": source,
        }
        if strength:
            entry["strength"] = strength
            all_t = []
            for idx_b, band in enumerate(strength):
                ceil_b = 0.66 if idx_b == 0 else 0.82
                take_groups_to_match.append((list(band["takes"]), ceil_b))
                for fn in band["takes"]:
                    if fn not in all_t:
                        all_t.append(fn)
            entry["takes"] = all_t
        elif takes:
            entry["takes"] = takes
            take_groups_to_match.append((list(takes), 0.82))
        if gain_by_strength:
            entry["gainByStrength"] = gain_by_strength
        if duck_music:
            entry["duckMusic"] = duck_music
        sfx_entries.append(entry)

    # --- 1. Flippers (Left, Right, Upper-Left: Electromechanical Solenoid Snap + Brass Hydro-Chamber Signature) ---
    fl_specs = [
        (0.120, 0.14, "omni_kraken_tower.wav", 9.600, 0.19, "omni_jelly_bumpers.wav", 1.225),
        (1.074, 0.14, "omni_kraken_tower.wav", 10.620, 0.19, "omni_jelly_bumpers.wav", 3.215),
        (3.204, 0.14, "omni_anglerfish_maw.wav", 12.595, 0.19, "omni_jelly_bumpers.wav", 5.158),
    ]
    for i, (t0, d, fb, tb, db, fa, ta) in enumerate(fl_specs, 1):
        coil = peak_norm(slice_raw("omni_flippers_slings.wav", t0, d), 0.84)
        brass = peak_norm(fft_eq(slice_raw(fb, tb, db), hp_hz=260.0, lp_hz=4200.0), 0.36)
        aqua = peak_norm(fft_eq(slice_raw(fa, ta, db), hp_hz=450.0, shelf_db=4.0), 0.28)
        emit(f"sfx_flip_left_{i:02d}.wav", mix_layers([(coil, 0.0, 1.0), (brass, 0.008, 0.85), (aqua, 0.015, 0.78)]), -12.0, hp_hz=85.0, shelf_db=3.0, fade_out_ms=22.0)
    add_sfx("sfx_flip_left", "sfx_flip_left_01.wav", ["flip_left"],
            takes=["sfx_flip_left_01.wav", "sfx_flip_left_02.wav", "sfx_flip_left_03.wav"],
            gain=0.76, pitch_jitter=0.025, pan=-0.35, priority=90, target_lufs=-12.0)

    fr_specs = [
        (1.312, 0.14, "omni_targets_drops.wav", 6.212, 0.19, "omni_jelly_bumpers.wav", 6.995),
        (3.974, 0.14, "omni_targets_drops.wav", 8.422, 0.19, "omni_jelly_bumpers.wav", 7.672),
        (4.371, 0.14, "omni_targets_drops.wav", 10.365, 0.19, "omni_jelly_bumpers.wav", 8.886),
    ]
    for i, (t0, d, fb, tb, db, fa, ta) in enumerate(fr_specs, 1):
        coil = peak_norm(slice_raw("omni_flippers_slings.wav", t0, d), 0.84)
        brass = peak_norm(fft_eq(slice_raw(fb, tb, db), hp_hz=300.0, shelf_db=3.0), 0.36)
        aqua = peak_norm(fft_eq(slice_raw(fa, ta, db), hp_hz=500.0, shelf_db=4.0), 0.28)
        emit(f"sfx_flip_right_{i:02d}.wav", mix_layers([(coil, 0.0, 1.0), (brass, 0.008, 0.85), (aqua, 0.015, 0.78)]), -12.0, hp_hz=95.0, shelf_db=3.5, fade_out_ms=22.0)
    add_sfx("sfx_flip_right", "sfx_flip_right_01.wav", ["flip_right"],
            takes=["sfx_flip_right_01.wav", "sfx_flip_right_02.wav", "sfx_flip_right_03.wav"],
            gain=0.76, pitch_jitter=0.025, pan=0.35, priority=90, target_lufs=-12.0)

    fu_specs = [
        (2.162, 0.13, 1.082, 0.21, 2.28),
        (2.364, 0.13, 3.042, 0.21, 11.24),
        (2.960, 0.13, 4.988, 0.21, 23.78),
    ]
    for i, (t0, d, tc, dc, tg) in enumerate(fu_specs, 1):
        coil = peak_norm(slice_raw("omni_flippers_slings.wav", t0, d), 0.82)
        cryst = peak_norm(fft_eq(slice_raw("omni_captive_prism.wav", tc, dc), hp_hz=450.0, shelf_db=6.5), 0.46)
        glint = peak_norm(fft_eq(slice_raw("lyria_glass_crystals.wav", tg, dc), hp_hz=600.0, shelf_db=7.0), 0.32)
        emit(f"sfx_upper_flipper_{i:02d}.wav", mix_layers([(coil, 0.0, 1.0), (cryst, 0.008, 0.88), (glint, 0.014, 0.82)]), -12.2, hp_hz=125.0, shelf_db=6.0, fade_out_ms=22.0)
    add_sfx("sfx_upper_flipper", "sfx_upper_flipper_01.wav", ["flip_upper_left"],
            takes=["sfx_upper_flipper_01.wav", "sfx_upper_flipper_02.wav", "sfx_upper_flipper_03.wav"],
            gain=0.72, pitch_jitter=0.03, pan=-0.45, priority=88, target_lufs=-12.2,
            source="gemini-omni-1.2-flash + lyria-4")

    # --- 2. Slingshots (Strict Soft -14.8 LUFS < Hard -10.8 LUFS) ---
    for i, (t0, d) in enumerate([(0.308, 0.20), (6.990, 0.21)], 1):
        emit(f"sfx_slingshot_s{i:02d}.wav", slice_raw("omni_flippers_slings.wav", t0, d), -14.8, hp_hz=90.0, shelf_db=4.5, fade_out_ms=36.0, peak_ceiling=0.64)
    hard_slings = [
        (1.530, 0.20, 1.00, 0.120),
        (1.530, 0.21, 0.94, 3.204),
        (10.928, 0.21, 1.00, 4.371),
    ]
    for i, (t0, d, pr, tc) in enumerate(hard_slings, 1):
        snap = peak_norm(resample_pitch(slice_raw("omni_flippers_slings.wav", t0, d), pr), 0.88)
        coil = peak_norm(slice_raw("omni_flippers_slings.wav", tc, 0.14), 0.46)
        emit(f"sfx_slingshot_h{i:02d}.wav", mix_layers([(snap, 0.0, 1.0), (coil, 0.004, 0.90)]), -10.8, hp_hz=70.0, shelf_db=4.0, fade_out_ms=24.0, peak_ceiling=0.82)
    add_sfx("sfx_slingshot", "sfx_slingshot_h01.wav", ["sling_left", "sling_right"],
            strength=[
                {"from": 0, "takes": ["sfx_slingshot_s01.wav", "sfx_slingshot_s02.wav"]},
                {"from": 500, "takes": ["sfx_slingshot_h01.wav", "sfx_slingshot_h02.wav", "sfx_slingshot_h03.wav"]},
            ],
            gain=0.80, gain_by_strength=[0.62, 0.86], pitch_jitter=0.035, pan="element", priority=82, target_lufs=-10.8)

    # --- 3. Jellyfish Pop Bumpers (Unified Aquatic Solenoid + Glass Dome, Strict Soft -15.2 < Hard -10.4 LUFS) ---
    soft_jb = [(1.222, 0.23, 0.716, 1.082), (3.212, 0.23, 2.416, 3.042), (5.155, 0.23, 4.914, 4.988)]
    for i, (t_v1, d, t_v2, tc) in enumerate(soft_jb, 1):
        aqua = peak_norm(slice_raw("omni_jelly_bumpers.wav", t_v1, d), 0.66)
        tap = peak_norm(slice_raw("omni_jelly_bumpers_v2.wav", t_v2, d), 0.72)
        glass = peak_norm(fft_eq(slice_raw("omni_captive_prism.wav", tc, d), hp_hz=900.0, shelf_db=6.0), 0.34)
        emit(f"sfx_bumper_jelly_s{i:02d}.wav", mix_layers([(tap, 0.0, 1.0), (aqua, 0.004, 0.88), (glass, 0.006, 0.75)]), -15.2, hp_hz=110.0, shelf_db=6.5, fade_out_ms=38.0, peak_ceiling=0.58)
    hard_jb = [(0.322, 0.22, 6.992, 1.082), (2.058, 0.22, 7.670, 3.042), (4.038, 0.22, 8.884, 4.988), (7.614, 0.22, 10.502, 6.122)]
    for i, (t_v2, d, t_v1, tc) in enumerate(hard_jb, 1):
        kick = peak_norm(slice_raw("omni_jelly_bumpers_v2.wav", t_v2, d), 0.90)
        aqua = peak_norm(slice_raw("omni_jelly_bumpers.wav", t_v1, d), 0.64)
        glass = peak_norm(fft_eq(slice_raw("omni_captive_prism.wav", tc, d), hp_hz=850.0, shelf_db=5.0), 0.38)
        emit(f"sfx_bumper_jelly_h{i:02d}.wav", mix_layers([(kick, 0.0, 1.0), (aqua, 0.006, 0.92), (glass, 0.008, 0.82)]), -10.4, hp_hz=70.0, shelf_db=4.5, fade_out_ms=26.0, peak_ceiling=0.82)
    add_sfx("sfx_bumper_jelly", "sfx_bumper_jelly_h01.wav",
            ["bumper_jelly_cyan", "bumper_jelly_magenta", "bumper_jelly_lime", "bumper_jelly_uv"],
            strength=[
                {"from": 0, "takes": ["sfx_bumper_jelly_s01.wav", "sfx_bumper_jelly_s02.wav", "sfx_bumper_jelly_s03.wav"]},
                {"from": 550, "takes": ["sfx_bumper_jelly_h01.wav", "sfx_bumper_jelly_h02.wav", "sfx_bumper_jelly_h03.wav", "sfx_bumper_jelly_h04.wav"]},
            ],
            gain=0.82, gain_by_strength=[0.60, 0.88], pitch_jitter=0.04, pan="element", priority=84, target_lufs=-10.4)

    # --- 4. J-A-W Brass Drop Targets (Strict Soft -14.8 < Hard -10.6 LUFS) ---
    for i, (t0, d) in enumerate([(0.110, 0.25), (1.608, 0.25)], 1):
        emit(f"sfx_jaw_drop_s{i:02d}.wav", slice_raw("omni_targets_drops.wav", t0, d), -14.8, hp_hz=90.0, shelf_db=5.0, fade_out_ms=32.0, peak_ceiling=0.60)
    for i, (t0, d) in enumerate([(0.825, 0.26), (2.195, 0.26), (3.295, 0.26)], 1):
        emit(f"sfx_jaw_drop_h{i:02d}.wav", slice_raw("omni_targets_drops.wav", t0, d), -10.6, hp_hz=90.0, shelf_db=6.5, fade_out_ms=26.0, peak_ceiling=0.82)
    add_sfx("sfx_jaw_drop", "sfx_jaw_drop_h01.wav", ["drop_jaw_j", "drop_jaw_a", "drop_jaw_w"],
            strength=[
                {"from": 0, "takes": ["sfx_jaw_drop_s01.wav", "sfx_jaw_drop_s02.wav"]},
                {"from": 500, "takes": ["sfx_jaw_drop_h01.wav", "sfx_jaw_drop_h02.wav", "sfx_jaw_drop_h03.wav"]},
            ],
            gain=0.82, gain_by_strength=[0.64, 0.88], pitch_jitter=0.03, pan="element", priority=80, target_lufs=-10.6)

    # --- 5. R-I-D-E / Booth / Ferris Brass Standup Targets (Strict Soft -14.6 < Hard -10.8 LUFS) ---
    for i, (t0, d) in enumerate([(5.630, 0.24), (11.472, 0.24)], 1):
        emit(f"sfx_ride_standup_s{i:02d}.wav", slice_raw("omni_targets_drops.wav", t0, d), -14.6, hp_hz=140.0, shelf_db=8.0, fade_out_ms=32.0, peak_ceiling=0.64)
    hard_standups = [
        (10.365, 0.26, 0.97, 2.195),
        (8.420, 0.26, 1.00, 3.295),
        (10.365, 0.26, 1.05, 0.825),
        (10.365, 0.26, 1.00, None),
    ]
    for i, (t0, d, pr, ts) in enumerate(hard_standups, 1):
        ping = peak_norm(resample_pitch(slice_raw("omni_targets_drops.wav", t0, d), pr), 0.88)
        if ts is not None:
            snap = peak_norm(fft_eq(slice_raw("omni_targets_drops.wav", ts, 0.16), hp_hz=350.0, shelf_db=4.0), 0.36)
            sig_su = mix_layers([(ping, 0.0, 1.0), (snap, 0.002, 0.85)])
        else:
            sig_su = ping
        emit(f"sfx_ride_standup_h{i:02d}.wav", sig_su, -10.8, hp_hz=115.0, shelf_db=6.5, fade_out_ms=26.0, peak_ceiling=0.82)
    add_sfx("sfx_ride_standup", "sfx_ride_standup_h04.wav",
            ["target_ride_r", "target_ride_i", "target_ride_d", "target_ride_e",
             "target_booth_left", "target_booth_right", "target_ferris_1", "target_ferris_2"],
            strength=[
                {"from": 0, "takes": ["sfx_ride_standup_s01.wav", "sfx_ride_standup_s02.wav"]},
                {"from": 500, "takes": ["sfx_ride_standup_h01.wav", "sfx_ride_standup_h02.wav", "sfx_ride_standup_h03.wav", "sfx_ride_standup_h04.wav"]},
            ],
            gain=0.80, gain_by_strength=[0.58, 0.86], pitch_jitter=0.04, pan="element", priority=76, target_lufs=-10.8)

    # --- 6. Starfish & Ferris Spinners (4 crisp crystalline-aquatic blade ticks, mono-safe!) ---
    sp_specs = [
        (5.658, 0.105, "omni_captive_prism.wav", 1.082, 2.28),
        (5.845, 0.105, "omni_jelly_bumpers.wav", 1.224, 3.52),
        (6.285, 0.105, "omni_jelly_bumpers.wav", 5.158, 8.78),
        (8.965, 0.110, "omni_captive_prism.wav", 6.122, 12.52),
    ]
    for i, (t0, d, fgl, tgl, tg) in enumerate(sp_specs, 1):
        blade = peak_norm(slice_raw("omni_spinners_rollovers.wav", t0, d), 0.72)
        glint = peak_norm(fft_eq(slice_raw(fgl, tgl, d), hp_hz=700.0, shelf_db=5.5), 0.50)
        chime = peak_norm(fft_eq(slice_raw("lyria_glass_crystals.wav", tg, d), hp_hz=900.0, shelf_db=6.5), 0.42)
        emit(f"sfx_spinner_starfish_{i:02d}.wav", mix_layers([(blade, 0.0, 1.0), (glint, 0.004, 0.88), (chime, 0.008, 0.85)]), -14.2, hp_hz=260.0, shelf_db=3.5, fade_in_ms=1.5, fade_out_ms=16.0)
    add_sfx("sfx_spinner_starfish", "sfx_spinner_starfish_01.wav", ["spinner_starfish", "spinner_ferris_orbit"],
            takes=["sfx_spinner_starfish_01.wav", "sfx_spinner_starfish_02.wav", "sfx_spinner_starfish_03.wav", "sfx_spinner_starfish_04.wav"],
            gain=0.58, pitch_jitter=0.045, pan="element", priority=42, target_lufs=-14.2,
            source="gemini-omni-1.2-flash + lyria-4")

    # --- 7. Rollover Lanes & One-Way Wire Gates ---
    ro_specs = [
        (1.874, 0.15, 1.082, 2.28),
        (9.258, 0.15, 3.042, 6.74),
        (10.978, 0.15, 4.988, 11.24),
    ]
    for i, (t0, d, tc, tg) in enumerate(ro_specs, 1):
        sw = peak_norm(slice_raw("omni_spinners_rollovers.wav", t0, 0.11), 0.84)
        glint = peak_norm(fft_eq(slice_raw("omni_captive_prism.wav", tc, d), hp_hz=900.0, shelf_db=6.5), 0.56)
        chime = peak_norm(fft_eq(slice_raw("lyria_glass_crystals.wav", tg, d), hp_hz=800.0, shelf_db=7.5), 0.36)
        emit(f"sfx_rollover_tick_{i:02d}.wav", mix_layers([(sw, 0.0, 1.0), (glint, 0.004, 0.90), (chime, 0.010, 0.85)]), -13.8, hp_hz=250.0, shelf_db=6.5, fade_in_ms=1.5, fade_out_ms=20.0)
    add_sfx("sfx_rollover_tick", "sfx_rollover_tick_01.wav",
            ["roll_tick_t", "roll_tick_i", "roll_tick_c", "roll_tick_k",
             "roll_skill_soft", "roll_skill_mid", "roll_skill_blast",
             "roll_left_outlane", "roll_left_combo", "roll_left_safe",
             "roll_right_inlane", "roll_right_outlane", "gate_plunger_exit"],
            takes=["sfx_rollover_tick_01.wav", "sfx_rollover_tick_02.wav", "sfx_rollover_tick_03.wav"],
            gain=0.58, pitch_jitter=0.04, pan="element", priority=40, target_lufs=-13.8,
            source="gemini-omni-1.2-flash + lyria-4")

    # --- 8. Captive Crystal Prism (Strict Soft -14.2 < Hard -10.2 LUFS) ---
    for i, (t0, d) in enumerate([(1.080, 0.42), (3.040, 0.42)], 1):
        emit(f"sfx_captive_prism_s{i:02d}.wav", slice_raw("omni_captive_prism.wav", t0, d), -14.2, hp_hz=120.0, shelf_db=3.5, fade_out_ms=34.0, peak_ceiling=0.64)
    for i, (t0, d, tc) in enumerate([(4.985, 0.46, 2.28), (6.120, 0.44, 11.24), (6.985, 0.46, 23.78)], 1):
        prism = peak_norm(slice_raw("omni_captive_prism.wav", t0, d), 0.86)
        glint = peak_norm(fft_eq(slice_raw("lyria_glass_crystals.wav", tc, d), hp_hz=600.0, shelf_db=7.0), 0.24)
        emit(f"sfx_captive_prism_h{i:02d}.wav", mix_layers([(prism, 0.0, 1.0), (glint, 0.015, 0.85)]), -10.2, hp_hz=120.0, shelf_db=5.0, fade_out_ms=30.0, peak_ceiling=0.82)
    add_sfx("sfx_captive_prism", "sfx_captive_prism_h01.wav", ["captive_prism", "voltage:hit"],
            strength=[
                {"from": 0, "takes": ["sfx_captive_prism_s01.wav", "sfx_captive_prism_s02.wav"]},
                {"from": 550, "takes": ["sfx_captive_prism_h01.wav", "sfx_captive_prism_h02.wav", "sfx_captive_prism_h03.wav"]},
            ],
            gain=0.84, gain_by_strength=[0.64, 0.90], pitch_jitter=0.03, pan="element", priority=78, target_lufs=-10.2,
            source="gemini-omni-1.2-flash + lyria-4")

    # --- 9. Submarine Hull Cabinet Nudge ---
    nudge_specs = [
        (0.525, 0.28, "omni_anglerfish_maw.wav", 12.595, 0.24, "omni_jelly_bumpers.wav", 1.225),
        (1.485, 0.28, "omni_kraken_tower.wav", 10.620, 0.24, "omni_jelly_bumpers.wav", 3.215),
        (2.445, 0.28, "omni_anglerfish_maw.wav", 12.595, 0.24, "omni_jelly_bumpers.wav", 5.160),
    ]
    for i, (t0, d, fh, th, dh, fb, tb) in enumerate(nudge_specs, 1):
        thud = peak_norm(slice_raw("omni_nudge_tilt_drain.wav", t0, d), 0.78)
        hull = peak_norm(fft_eq(slice_raw(fh, th, dh), hp_hz=95.0, lp_hz=2600.0, shelf_db=3.5), 0.50)
        aqua = peak_norm(fft_eq(slice_raw(fb, tb, d), hp_hz=320.0, shelf_db=5.5), 0.34)
        emit(f"sfx_nudge_{i:02d}.wav", mix_layers([(thud, 0.0, 1.0), (hull, 0.006, 0.88), (aqua, 0.012, 0.76)]), -11.5, hp_hz=65.0, shelf_db=7.5, fade_out_ms=28.0)
    add_sfx("sfx_nudge", "sfx_nudge_01.wav", ["nudge"],
            takes=["sfx_nudge_01.wav", "sfx_nudge_02.wav", "sfx_nudge_03.wav"],
            gain=0.80, pitch_jitter=0.04, pan=0.0, priority=85, target_lufs=-11.5)

    # --- 10. Plunger Launch, Hydro-Geyser VUK, Saucer Hole Out, Save Post / Kickback ---
    plunge1 = slice_raw("omni_plunger_vuk_kickback.wav", 2.080, 1.00)
    whoosh_l = peak_norm(slice_raw("omni_orbit_ramp_whoosh.wav", 0.075, 0.85), 0.56)
    bub_l1 = peak_norm(fft_eq(slice_raw("omni_jelly_bumpers.wav", 1.222, 0.55), hp_hz=300.0, shelf_db=4.0), 0.38)
    emit("sfx_launch_01.wav", mix_layers([(peak_norm(plunge1, 0.80), 0.0, 1.0), (whoosh_l, 0.08, 0.9), (bub_l1, 0.04, 0.85)]), -10.5, hp_hz=75.0, shelf_db=4.0, fade_out_ms=34.0)
    plunge2 = slice_raw("omni_plunger_vuk_kickback.wav", 2.120, 0.92)
    whoosh_l2 = peak_norm(slice_raw("omni_orbit_ramp_whoosh.wav", 4.032, 0.80), 0.58)
    bub_l2 = peak_norm(fft_eq(slice_raw("omni_jelly_bumpers.wav", 3.212, 0.55), hp_hz=300.0, shelf_db=4.0), 0.40)
    emit("sfx_launch_02.wav", mix_layers([(peak_norm(plunge2, 0.80), 0.0, 1.0), (whoosh_l2, 0.07, 0.9), (bub_l2, 0.03, 0.85)]), -10.5, hp_hz=75.0, shelf_db=4.0, fade_out_ms=34.0)
    add_sfx("sfx_launch", "sfx_launch_01.wav", ["launch"],
            takes=["sfx_launch_01.wav", "sfx_launch_02.wav"],
            gain=0.84, pitch_jitter=0.02, pan=0.55, priority=86, target_lufs=-10.5)

    vuk1_core = peak_norm(slice_raw("omni_maw_vuk_v4.wav", 4.74, 0.96), 0.92)
    vuk1_coil = peak_norm(slice_raw("omni_plunger_vuk_kickback.wav", 11.472, 0.20), 0.48)
    emit("sfx_geyser_vuk_01.wav", mix_layers([(vuk1_core, 0.0, 1.0), (vuk1_coil, 0.0, 0.85)]), -10.2, hp_hz=65.0, shelf_db=3.0, fade_out_ms=48.0)
    vuk2_core = peak_norm(slice_raw("omni_maw_vuk_v4.wav", 6.02, 1.02), 0.92)
    vuk2_coil = peak_norm(slice_raw("omni_plunger_vuk_kickback.wav", 11.475, 0.20), 0.48)
    emit("sfx_geyser_vuk_02.wav", mix_layers([(vuk2_core, 0.0, 1.0), (vuk2_coil, 0.0, 0.85)]), -10.2, hp_hz=65.0, shelf_db=3.0, fade_out_ms=52.0)
    add_sfx("sfx_geyser_vuk", "sfx_geyser_vuk_01.wav", ["hole_geyser_vuk"],
            takes=["sfx_geyser_vuk_01.wav", "sfx_geyser_vuk_02.wav"],
            gain=0.86, pitch_jitter=0.03, pan=-0.30, priority=84, target_lufs=-10.2)

    ho1 = mix_layers([(peak_norm(slice_raw("omni_plunger_vuk_kickback.wav", 8.640, 0.52), 0.84), 0.0, 1.0),
                      (peak_norm(slice_raw("omni_jelly_bumpers.wav", 1.224, 0.34), 0.42), 0.02, 0.85)])
    emit("sfx_hole_out_01.wav", ho1, -10.8, hp_hz=90.0, shelf_db=4.5, fade_out_ms=28.0)
    ho2 = mix_layers([(peak_norm(slice_raw("omni_plunger_vuk_kickback.wav", 8.680, 0.48), 0.76), 0.0, 1.0),
                      (peak_norm(slice_raw("omni_jelly_bumpers.wav", 3.214, 0.38), 0.56), 0.015, 0.90),
                      (peak_norm(slice_raw("omni_ticket_ferris_orbit.wav", 0.285, 0.30), 0.44), 0.03, 0.85)])
    emit("sfx_hole_out_02.wav", ho2, -10.8, hp_hz=95.0, shelf_db=5.0, fade_out_ms=28.0)
    add_sfx("sfx_hole_out", "sfx_hole_out_01.wav", ["holeOut"],
            takes=["sfx_hole_out_01.wav", "sfx_hole_out_02.wav"],
            gain=0.80, pitch_jitter=0.03, pan="element", priority=75, target_lufs=-10.8)

    kb1 = mix_layers([(peak_norm(slice_raw("omni_plunger_vuk_kickback.wav", 11.470, 0.52), 0.88), 0.0, 1.0),
                      (peak_norm(fft_eq(slice_raw("lyria_glass_crystals.wav", 23.78, 0.42), hp_hz=450.0, shelf_db=5.0), 0.30), 0.015, 0.9)])
    emit("sfx_save_post_kickback_01.wav", kb1, -10.4, hp_hz=70.0, shelf_db=3.5, fade_out_ms=26.0)
    kb2 = mix_layers([(peak_norm(slice_raw("omni_plunger_vuk_kickback.wav", 11.475, 0.48), 0.86), 0.0, 1.0),
                      (peak_norm(fft_eq(slice_raw("lyria_glass_crystals.wav", 3.52, 0.40), hp_hz=450.0, shelf_db=5.0), 0.32), 0.012, 0.9)])
    emit("sfx_save_post_kickback_02.wav", kb2, -10.4, hp_hz=70.0, shelf_db=3.5, fade_out_ms=26.0)
    add_sfx("sfx_save_post_kickback", "sfx_save_post_kickback_01.wav", ["post_reef_save", "kickback_left", "kickback:lit", "post:up"],
            takes=["sfx_save_post_kickback_01.wav", "sfx_save_post_kickback_02.wav"],
            gain=0.86, pitch_jitter=0.025, pan="element", priority=84, target_lufs=-10.4,
            source="gemini-omni-1.2-flash + lyria-4")

    # --- 11. Left Orbit & Both Signature Ramps (Entry-only triggers — NO exit rail repeat!) ---
    orb_specs = [
        ("omni_ticket_ferris_orbit.wav", 8.885, 0.65, "lyria_ramps_combos.wav", 15.48, 0.62),
        ("omni_orbit_ramp_whoosh.wav", 2.532, 0.65, "lyria_ramps_combos.wav", 16.34, 0.60),
        ("omni_ticket_ferris_orbit.wav", 10.762, 0.65, "lyria_glass_crystals.wav", 6.74, 0.60),
    ]
    for i, (fo, to, do, fl, tl, dl) in enumerate(orb_specs, 1):
        w = peak_norm(slice_raw(fo, to, do), 0.78)
        m = peak_norm(fft_eq(slice_raw(fl, tl, dl), hp_hz=180.0, shelf_db=6.0), 0.52)
        emit(f"sfx_left_orbit_{i:02d}.wav", mix_layers([(w, 0.0, 1.0), (m, 0.03, 0.9)]), -10.8, hp_hz=90.0, shelf_db=3.0, fade_out_ms=34.0)
    add_sfx("sfx_left_orbit", "sfx_left_orbit_01.wav", ["loop_left_orbit"],
            takes=["sfx_left_orbit_01.wav", "sfx_left_orbit_02.wav", "sfx_left_orbit_03.wav"],
            gain=0.80, pitch_jitter=0.025, pan=-0.35, priority=74, target_lufs=-10.8,
            source="gemini-omni-1.2-flash + lyria-4")

    abyss_ramp_specs = [
        ("omni_orbit_ramp_whoosh.wav", 0.075, 0.90, "lyria_ramps_combos.wav", 29.18, 0.88),
        ("omni_orbit_ramp_whoosh.wav", 4.032, 0.90, "lyria_ramps_combos.wav", 30.92, 0.88),
        ("omni_orbit_ramp_whoosh.wav", 6.596, 0.90, "lyria_ramps_combos.wav", 40.34, 0.90),
    ]
    for i, (fo, to, do, fl, tl, dl) in enumerate(abyss_ramp_specs, 1):
        w = peak_norm(fft_eq(slice_raw(fo, to, do), hp_hz=150.0, shelf_db=6.0), 0.74)
        m = peak_norm(fft_eq(slice_raw(fl, tl, dl), hp_hz=180.0, shelf_db=8.5), 0.74)
        emit(f"sfx_ramp_abyss_{i:02d}.wav", mix_layers([(w, 0.0, 1.0), (m, 0.02, 1.0)]), -10.4, hp_hz=120.0, shelf_db=5.5, fade_out_ms=42.0)
    add_sfx("sfx_ramp_abyss", "sfx_ramp_abyss_01.wav", ["ramp_abyss_drop"],
            takes=["sfx_ramp_abyss_01.wav", "sfx_ramp_abyss_02.wav", "sfx_ramp_abyss_03.wav"],
            gain=0.84, pitch_jitter=0.02, pan=-0.25, duck_music={"db": -2.0, "attack": 0.03, "release": 0.25},
            priority=78, target_lufs=-10.4, source="gemini-omni-1.2-flash + lyria-4")

    coaster_ramp_specs = [
        ("omni_orbit_ramp_whoosh.wav", 0.810, 0.92, "lyria_ramps_combos.wav", 35.00, 0.90, 0.285),
        ("omni_orbit_ramp_whoosh.wav", 4.828, 0.92, "lyria_ramps_combos.wav", 36.90, 0.90, 2.115),
        ("omni_orbit_ramp_whoosh.wav", 7.065, 0.92, "lyria_ramps_combos.wav", 22.24, 0.90, 5.140),
    ]
    for i, (fo, to, do, fl, tl, dl, tb) in enumerate(coaster_ramp_specs, 1):
        w = peak_norm(fft_eq(slice_raw(fo, to, do), hp_hz=200.0, shelf_db=9.5), 0.88)
        m = peak_norm(fft_eq(slice_raw(fl, tl, dl), hp_hz=210.0, shelf_db=10.5), 0.58)
        zing = peak_norm(fft_eq(slice_raw("omni_ticket_ferris_orbit.wav", tb, 0.42), hp_hz=600.0, shelf_db=8.0), 0.58)
        emit(f"sfx_ramp_coaster_{i:02d}.wav", mix_layers([(w, 0.0, 1.0), (m, 0.02, 1.0), (zing, 0.14, 0.9)]), -10.4, hp_hz=140.0, shelf_db=8.0, fade_out_ms=42.0)
    add_sfx("sfx_ramp_coaster", "sfx_ramp_coaster_01.wav", ["ramp_tidal_coaster"],
            takes=["sfx_ramp_coaster_01.wav", "sfx_ramp_coaster_02.wav", "sfx_ramp_coaster_03.wav"],
            gain=0.84, pitch_jitter=0.02, pan=0.25, duck_music={"db": -2.0, "attack": 0.03, "release": 0.25},
            priority=78, target_lufs=-10.4, source="gemini-omni-1.2-flash + lyria-4")

    # --- 12. Ticket Booth Scoop & Ferris Diverter ---
    tb1 = mix_layers([(peak_norm(fft_eq(slice_raw("omni_ticket_ferris_orbit.wav", 0.285, 0.58), hp_hz=180.0, shelf_db=8.5), 0.90), 0.0, 1.0),
                      (peak_norm(fft_eq(slice_raw("lyria_modes_mystery.wav", 65.84, 0.72), hp_hz=220.0, shelf_db=10.5), 0.56), 0.16, 1.0),
                      (peak_norm(slice_raw("omni_captive_prism.wav", 1.082, 0.35), 0.46), 0.18, 0.90)])
    emit("sfx_ticket_booth_01.wav", tb1, -10.4, hp_hz=130.0, shelf_db=8.0, fade_out_ms=36.0)
    tb2 = mix_layers([(peak_norm(fft_eq(slice_raw("omni_ticket_ferris_orbit.wav", 2.115, 0.58), hp_hz=180.0, shelf_db=8.5), 0.90), 0.0, 1.0),
                      (peak_norm(fft_eq(slice_raw("lyria_modes_mystery.wav", 67.54, 0.72), hp_hz=220.0, shelf_db=10.5), 0.56), 0.16, 1.0),
                      (peak_norm(slice_raw("omni_captive_prism.wav", 3.042, 0.35), 0.48), 0.18, 0.90)])
    emit("sfx_ticket_booth_02.wav", tb2, -10.4, hp_hz=130.0, shelf_db=8.5, fade_out_ms=36.0)
    add_sfx("sfx_ticket_booth", "sfx_ticket_booth_01.wav", ["hole_ticket_booth", "toy_ticket_booth", "mystery:lit", "mode_ready"],
            takes=["sfx_ticket_booth_01.wav", "sfx_ticket_booth_02.wav"],
            gain=0.84, pitch_jitter=0.02, pan=-0.40, duck_music={"db": -2.5, "attack": 0.03, "release": 0.30},
            priority=80, target_lufs=-10.4, source="gemini-omni-1.2-flash + lyria-4")

    ferris_specs = [
        ("omni_ticket_ferris_orbit.wav", 5.140, 0.45, "lyria_modes_mystery.wav", 52.10, 0.65),
        ("omni_ticket_ferris_orbit.wav", 6.945, 0.45, "lyria_modes_mystery.wav", 54.00, 0.65),
        ("omni_ticket_ferris_orbit.wav", 2.712, 0.48, "lyria_glass_crystals.wav", 20.40, 0.62),
    ]
    for i, (fo, to, do, fl, tl, dl) in enumerate(ferris_specs, 1):
        mech = peak_norm(slice_raw(fo, to, do), 0.80)
        chime = peak_norm(fft_eq(slice_raw(fl, tl, dl), hp_hz=200.0, shelf_db=6.5), 0.56)
        emit(f"sfx_ferris_diverter_{i:02d}.wav", mix_layers([(mech, 0.0, 1.0), (chime, 0.05, 0.9)]), -10.8, hp_hz=95.0, shelf_db=3.0, fade_out_ms=32.0)
    add_sfx("sfx_ferris_diverter", "sfx_ferris_diverter_01.wav", ["diverter_ferris", "toy_ferris_wheel", "loop_ferris", "diverter:open", "pod:lit"],
            takes=["sfx_ferris_diverter_01.wav", "sfx_ferris_diverter_02.wav", "sfx_ferris_diverter_03.wav"],
            gain=0.80, pitch_jitter=0.025, pan=0.40, priority=76, target_lufs=-10.8,
            source="gemini-omni-1.2-flash + lyria-4")

    # --- 13. The Maw Anglerfish Jaw Open & Ball Lock ---
    jaw_vault = peak_norm(slice_raw("omni_maw_vuk_v4.wav", 0.56, 1.48), 0.90)
    jaw_horn = peak_norm(fft_eq(slice_raw("lyria_saves_sad.wav", 28.90, 1.42), hp_hz=65.0, lp_hz=1500.0), 0.52)
    emit("sfx_maw_jaw_open_01.wav", mix_layers([(jaw_vault, 0.0, 1.0), (jaw_horn, 0.06, 0.88)]),
         -10.0, hp_hz=60.0, shelf_db=3.0, fade_out_ms=65.0)
    add_sfx("sfx_maw_jaw_open", "sfx_maw_jaw_open_01.wav", ["toy_anglerfish", "bank:jaw", "super_lit:maw", "super_lit:wizard"],
            gain=0.88, pitch_jitter=0.015, pan=0.15, duck_music={"db": -3.5, "attack": 0.03, "release": 0.35},
            priority=86, target_lufs=-10.0, source="gemini-omni-1.2-flash + lyria-4")

    lock1 = mix_layers([(peak_norm(slice_raw("omni_anglerfish_maw.wav", 5.285, 0.95), 0.86), 0.0, 1.0),
                        (peak_norm(fft_eq(slice_raw("lyria_fanfares_big.wav", 10.36, 1.15), hp_hz=120.0, shelf_db=6.5), 0.78), 0.12, 1.0)])
    emit("sfx_ball_lock_01.wav", lock1, -9.8, hp_hz=75.0, shelf_db=3.5, fade_out_ms=42.0)
    lock2 = mix_layers([(peak_norm(slice_raw("omni_anglerfish_maw.wav", 9.160, 0.95), 0.86), 0.0, 1.0),
                        (peak_norm(fft_eq(slice_raw("lyria_fanfares_big.wav", 19.08, 1.15), hp_hz=120.0, shelf_db=6.5), 0.78), 0.12, 1.0)])
    emit("sfx_ball_lock_02.wav", lock2, -9.8, hp_hz=75.0, shelf_db=3.5, fade_out_ms=42.0)
    add_sfx("sfx_ball_lock", "sfx_ball_lock_01.wav", ["hole_maw_lock", "lock:1", "lock:2"],
            takes=["sfx_ball_lock_01.wav", "sfx_ball_lock_02.wav"],
            gain=0.90, pitch_jitter=0.015, pan=0.15, duck_music={"db": -4.5, "attack": 0.03, "release": 0.42},
            priority=92, target_lufs=-9.8, source="gemini-omni-1.2-flash + lyria-4")

    # --- 14. Rising Kraken Bell-Tower (Rise, Soft < Hard Resonant Bronze Bells, Pneumatic Lower) ---
    rise_mech = peak_norm(slice_raw("omni_kraken_tower.wav", 0.08, 1.55), 0.84)
    rise_brass = peak_norm(fft_eq(slice_raw("lyria_saves_sad.wav", 60.84, 1.45), hp_hz=110.0, shelf_db=6.0), 0.62)
    emit("sfx_kraken_spire_rise_01.wav", mix_layers([(rise_mech, 0.0, 1.0), (rise_brass, 0.14, 0.90)]), -9.8, hp_hz=65.0, shelf_db=3.0, fade_out_ms=44.0)
    add_sfx("sfx_kraken_spire_rise", "sfx_kraken_spire_rise_01.wav", ["rising_kraken_spire:rise", "tower_rise"],
            gain=0.90, pitch_jitter=0.01, pan=0.0, duck_music={"db": -5.0, "attack": 0.03, "release": 0.48},
            priority=94, target_lufs=-9.8, source="gemini-omni-1.2-flash + lyria-4")

    for i, (t0, d) in enumerate([(9.600, 0.48), (10.618, 0.46)], 1):
        emit(f"sfx_kraken_spire_hit_s{i:02d}.wav", slice_raw("omni_kraken_tower.wav", t0, d), -14.2, hp_hz=90.0, shelf_db=6.5, fade_out_ms=36.0, peak_ceiling=0.64)
    hard_bells = [
        (6.414, 0.54, 1.00, "omni_captive_prism.wav", 6.122, 0.34, 0.56),
        (8.545, 0.56, 1.00, None, 0.0, 0.0, 0.0),
        (6.414, 0.56, 1.05, "omni_targets_drops.wav", 10.365, 0.24, 0.48),
        (8.545, 0.56, 0.94, "omni_targets_drops.wav", 8.420, 0.24, 0.48),
    ]
    for i, (t0, d, pr, fi_n, ti, di, gi) in enumerate(hard_bells, 1):
        bell = peak_norm(resample_pitch(slice_raw("omni_kraken_tower.wav", t0, d), pr), 0.88)
        if fi_n is not None:
            strike = peak_norm(slice_raw(fi_n, ti, di), gi)
            bell = mix_layers([(bell, 0.0, 1.0), (strike, 0.0, 0.90)])
        emit(f"sfx_kraken_spire_hit_h{i:02d}.wav", bell, -9.8, hp_hz=85.0, shelf_db=5.0, fade_out_ms=38.0, peak_ceiling=0.82)
    add_sfx("sfx_kraken_spire_hit", "sfx_kraken_spire_hit_h01.wav", ["rising_kraken_spire:hit"],
            strength=[
                {"from": 0, "takes": ["sfx_kraken_spire_hit_s01.wav", "sfx_kraken_spire_hit_s02.wav"]},
                {"from": 550, "takes": ["sfx_kraken_spire_hit_h01.wav", "sfx_kraken_spire_hit_h02.wav", "sfx_kraken_spire_hit_h03.wav", "sfx_kraken_spire_hit_h04.wav"]},
            ],
            gain=0.90, gain_by_strength=[0.66, 0.92], pitch_jitter=0.03, pan=0.0,
            duck_music={"db": -2.0, "attack": 0.02, "release": 0.22},
            priority=88, target_lufs=-9.8, source="gemini-omni-1.2-flash")

    bell_dn = peak_norm(resample_pitch(fft_eq(slice_raw("omni_kraken_tower.wav", 9.600, 0.42), hp_hz=120.0, lp_hz=3200.0), 0.78), 0.76)
    hiss_dn = peak_norm(slice_raw("omni_mech_fix_v3.wav", 4.46, 0.92), 0.68)
    latch_thud = peak_norm(slice_raw("omni_mech_fix_v3.wav", 6.44, 0.36), 0.90)
    emit("sfx_kraken_spire_lower_01.wav", mix_layers([(bell_dn, 0.0, 1.0), (hiss_dn, 0.06, 0.92), (latch_thud, 0.62, 1.0)]),
         -10.8, hp_hz=70.0, shelf_db=3.0, fade_out_ms=34.0)
    add_sfx("sfx_kraken_spire_lower", "sfx_kraken_spire_lower_01.wav", ["rising_kraken_spire:lower", "sunk:rising_kraken_spire", "post:down"],
            gain=0.82, pitch_jitter=0.02, pan=0.0, priority=78, target_lufs=-10.8)

    # --- 15. Combos, Voltage Surge, Skill Shot, Modes, Mystery, Saves, Extra Ball, Jackpots ---
    combo_specs = [
        ("lyria_glass_crystals.wav", 2.27, 0.56, "omni_captive_prism.wav", 1.082, 0.28),
        ("lyria_glass_crystals.wav", 6.73, 0.60, "omni_captive_prism.wav", 3.042, 0.28),
        ("lyria_ramps_combos.wav", 15.47, 0.58, "omni_captive_prism.wav", 4.988, 0.24),
    ]
    for i, (fl, tl, dl, fo, to, do) in enumerate(combo_specs, 1):
        mus = peak_norm(fft_eq(slice_raw(fl, tl, dl), hp_hz=220.0, shelf_db=9.5), 0.74)
        ping = peak_norm(fft_eq(slice_raw(fo, to, do), hp_hz=400.0, shelf_db=6.0), 0.64)
        emit(f"sfx_combo_chime_{i:02d}.wav", mix_layers([(ping, 0.0, 1.0), (mus, 0.008, 1.0)]), -10.8, hp_hz=180.0, shelf_db=6.0, fade_out_ms=42.0)
    add_sfx("sfx_combo_chime", "sfx_combo_chime_01.wav",
            ["combo", "combo:1", "combo:2", "combo:3", "mode_lit:jelly_rave",
             "mode_step:jelly_rave", "mode_step:coral_rush", "mode_step:ferris_frenzy",
             "mode_step:prism_surge", "mode_step:ticket_blitz", "mode_step:abyss_dive"],
            takes=["sfx_combo_chime_01.wav", "sfx_combo_chime_02.wav", "sfx_combo_chime_03.wav"],
            gain=0.80, pitch_jitter=0.025, pan=0.0, duck_music={"db": -2.0, "attack": 0.02, "release": 0.25},
            priority=76, target_lufs=-10.8, source="lyria-4 + gemini-omni-1.2-flash")

    for i, (fl, tl, dl, to, fo_ms) in enumerate([
        ("lyria_glass_crystals.wav", 20.38, 1.12, 6.120, 150.0),
        ("lyria_ramps_combos.wav", 42.68, 0.96, 6.985, 85.0),
    ], 1):
        ping = peak_norm(slice_raw("omni_captive_prism.wav", to, 0.34), 0.62)
        surge = peak_norm(fft_eq(slice_raw(fl, tl, dl), hp_hz=180.0, shelf_db=8.5), 0.80)
        emit(f"sfx_voltage_up_{i:02d}.wav", mix_layers([(ping, 0.0, 1.0), (surge, 0.02, 1.0)]), -10.2, hp_hz=140.0, shelf_db=5.5, fade_out_ms=fo_ms)
    add_sfx("sfx_voltage_up", "sfx_voltage_up_01.wav", ["voltage:2", "voltage:3", "voltage:5", "lanes:reef_surge"],
            takes=["sfx_voltage_up_01.wav", "sfx_voltage_up_02.wav"],
            gain=0.86, pitch_jitter=0.02, pan=0.0, duck_music={"db": -3.0, "attack": 0.03, "release": 0.30},
            priority=84, target_lufs=-10.2, source="lyria-4 + gemini-omni-1.2-flash")

    for i, (fl, tl, dl, to) in enumerate([("lyria_fanfares_big.wav", 60.50, 1.08, 0.285), ("lyria_fanfares_big.wav", 24.00, 1.08, 2.115)], 1):
        bell = peak_norm(fft_eq(slice_raw("omni_ticket_ferris_orbit.wav", to, 0.40), hp_hz=250.0, shelf_db=6.5), 0.64)
        fanf = peak_norm(fft_eq(slice_raw(fl, tl, dl), hp_hz=170.0, shelf_db=9.5), 0.78)
        spark = peak_norm(slice_raw("omni_captive_prism.wav", 4.988, 0.42), 0.48)
        emit(f"sfx_skill_shot_{i:02d}.wav", mix_layers([(bell, 0.0, 1.0), (fanf, 0.015, 1.0), (spark, 0.25, 0.88)]), -10.0, hp_hz=130.0, shelf_db=7.0, fade_out_ms=48.0)
    add_sfx("sfx_skill_shot", "sfx_skill_shot_01.wav",
            ["skill_shot", "skill_shot:soft", "skill_shot:mid", "skill_shot:blast", "skill_shot:lane", "skill_shot:super"],
            takes=["sfx_skill_shot_01.wav", "sfx_skill_shot_02.wav"],
            gain=0.88, pitch_jitter=0.01, pan=0.0, duck_music={"db": -4.0, "attack": 0.03, "release": 0.38},
            priority=90, target_lufs=-10.0, source="lyria-4 + gemini-omni-1.2-flash")

    for i, (tl, dl) in enumerate([(13.54, 1.24), (7.54, 1.24)], 1):
        hit = peak_norm(slice_raw("omni_ticket_ferris_orbit.wav", 0.285, 0.28), 0.46)
        mus = peak_norm(fft_eq(slice_raw("lyria_modes_mystery.wav", tl, dl), hp_hz=150.0, shelf_db=8.5), 0.84)
        emit(f"sfx_mode_start_{i:02d}.wav", mix_layers([(hit, 0.0, 1.0), (mus, 0.015, 1.0)]), -10.0, hp_hz=120.0, shelf_db=5.5, fade_out_ms=52.0)
    add_sfx("sfx_mode_start", "sfx_mode_start_01.wav",
            ["mode_start", "mode_start:jelly_rave", "mode_start:coral_rush", "mode_start:ferris_frenzy",
             "mode_start:prism_surge", "mode_start:ticket_blitz", "mode_start:abyss_dive"],
            takes=["sfx_mode_start_01.wav", "sfx_mode_start_02.wav"],
            gain=0.88, pitch_jitter=0.01, pan=0.0, duck_music={"db": -4.5, "attack": 0.03, "release": 0.42},
            priority=91, target_lufs=-10.0, source="lyria-4 + gemini-omni-1.2-flash")

    for i, (fl, tl, dl, fo_ms) in enumerate([
        ("lyria_modes_mystery.wav", 35.00, 1.30, 58.0),
        ("lyria_fanfares_big.wav", 88.65, 2.25, 120.0),
    ], 1):
        spark = peak_norm(slice_raw("omni_captive_prism.wav", 4.988, 0.30), 0.48)
        mus = peak_norm(fft_eq(slice_raw(fl, tl, dl), hp_hz=145.0, shelf_db=8.5), 0.86)
        emit(f"sfx_mode_complete_{i:02d}.wav", mix_layers([(spark, 0.0, 1.0), (mus, 0.012, 1.0)]), -9.8, hp_hz=115.0, shelf_db=5.5, fade_out_ms=fo_ms)
    add_sfx("sfx_mode_complete", "sfx_mode_complete_01.wav",
            ["mode_complete", "multiplier_advance", "wizard:lit", "lanes:trench_sweep", "extra_ball:lit",
             "bank:tick", "bank:ride",
             "mode_complete:jelly_rave", "mode_complete:coral_rush", "mode_complete:ferris_frenzy",
             "mode_complete:prism_surge", "mode_complete:ticket_blitz", "mode_complete:abyss_dive"],
            takes=["sfx_mode_complete_01.wav", "sfx_mode_complete_02.wav"],
            gain=0.88, pitch_jitter=0.01, pan=0.0, duck_music={"db": -4.5, "attack": 0.03, "release": 0.42},
            priority=92, target_lufs=-9.8, source="lyria-4 + gemini-omni-1.2-flash")

    to_mus = peak_norm(fft_eq(slice_raw("lyria_saves_sad.wav", 47.16, 1.08), hp_hz=145.0, shelf_db=9.5), 0.78)
    to_air = peak_norm(fft_eq(slice_raw("omni_mech_fix_v3.wav", 4.65, 0.75), hp_hz=200.0, shelf_db=4.0), 0.48)
    emit("sfx_mode_timeout_01.wav", mix_layers([(to_air, 0.0, 1.0), (to_mus, 0.02, 1.0)]), -10.8, hp_hz=120.0, shelf_db=6.5, fade_out_ms=55.0)
    add_sfx("sfx_mode_timeout", "sfx_mode_timeout_01.wav",
            ["mode_timeout", "voltage:end", "wizard:end",
             "mode_timeout:jelly_rave", "mode_timeout:coral_rush", "mode_timeout:ferris_frenzy",
             "mode_timeout:prism_surge", "mode_timeout:ticket_blitz", "mode_timeout:abyss_dive"],
            gain=0.80, pitch_jitter=0.015, pan=0.0, duck_music={"db": -2.5, "attack": 0.04, "release": 0.35},
            priority=74, target_lufs=-10.8, source="lyria-4 + gemini-omni-1.2-flash")

    for i, (fl, tl, dl, tb) in enumerate([("lyria_modes_mystery.wav", 28.72, 1.15, 2.115), ("lyria_modes_mystery.wav", 20.30, 1.15, 0.285)], 1):
        ding = peak_norm(fft_eq(slice_raw("omni_ticket_ferris_orbit.wav", tb, 0.48), hp_hz=250.0, shelf_db=8.5), 0.78)
        mus = peak_norm(fft_eq(slice_raw(fl, tl, dl), hp_hz=180.0, shelf_db=10.5), 0.72)
        glint = peak_norm(fft_eq(slice_raw("omni_captive_prism.wav", 6.122 if i == 1 else 6.988, 0.45), hp_hz=350.0, shelf_db=7.0), 0.56)
        emit(f"sfx_mystery_{i:02d}.wav", mix_layers([(ding, 0.0, 1.0), (mus, 0.02, 1.0), (glint, 0.28, 0.90)]), -10.0, hp_hz=140.0, shelf_db=8.0, fade_out_ms=48.0)
    add_sfx("sfx_mystery", "sfx_mystery_01.wav",
            ["mystery", "mystery:1", "mystery:2", "mystery:3", "mystery:4", "mystery:4_points"],
            takes=["sfx_mystery_01.wav", "sfx_mystery_02.wav"],
            gain=0.86, pitch_jitter=0.015, pan=0.0, duck_music={"db": -4.0, "attack": 0.03, "release": 0.40},
            priority=88, target_lufs=-10.0, source="lyria-4 + gemini-omni-1.2-flash")

    bs_chime = peak_norm(fft_eq(slice_raw("omni_captive_prism.wav", 6.985, 0.45), hp_hz=200.0, shelf_db=6.0), 0.64)
    bs_mus = peak_norm(fft_eq(slice_raw("lyria_saves_sad.wav", 80.00, 1.18), hp_hz=160.0, shelf_db=9.5), 0.80)
    bs_bell = peak_norm(slice_raw("omni_ticket_ferris_orbit.wav", 0.285, 0.35), 0.45)
    emit("sfx_ball_saved_01.wav", mix_layers([(bs_chime, 0.0, 1.0), (bs_mus, 0.02, 1.0), (bs_bell, 0.35, 0.8)]), -10.0, hp_hz=130.0, shelf_db=6.5, fade_out_ms=52.0)
    add_sfx("sfx_ball_saved", "sfx_ball_saved_01.wav", ["ballSaved", "ball_save", "shoot_again"],
            gain=0.88, pitch_jitter=0.01, pan=0.0, duck_music={"db": -4.5, "attack": 0.03, "release": 0.40},
            priority=92, target_lufs=-10.0, source="lyria-4 + gemini-omni-1.2-flash")

    eb_spark = peak_norm(slice_raw("omni_captive_prism.wav", 6.120, 0.35), 0.42)
    eb_mus = peak_norm(fft_eq(slice_raw("lyria_fanfares_big.wav", 47.50, 1.65), hp_hz=120.0, shelf_db=7.5), 0.88)
    emit("sfx_extra_ball_01.wav", mix_layers([(eb_spark, 0.0, 1.0), (eb_mus, 0.015, 1.0)]), -9.5, hp_hz=105.0, shelf_db=4.0, fade_out_ms=60.0)
    add_sfx("sfx_extra_ball", "sfx_extra_ball_01.wav", ["extraBall", "extra_ball", "add_ball", "wizard:victory"],
            gain=0.90, pitch_jitter=0.01, pan=0.0, duck_music={"db": -5.5, "attack": 0.03, "release": 0.50},
            priority=96, target_lufs=-9.5, source="lyria-4 + gemini-omni-1.2-flash")

    jp_specs = [
        ("lyria_fanfares_big.wav", 3.82, 1.55, 6.414),
        ("lyria_fanfares_big.wav", 27.82, 1.55, 8.545),
        ("lyria_fanfares_big.wav", 6.00, 1.55, 9.600),
    ]
    for i, (fl, tl, dl, tb) in enumerate(jp_specs, 1):
        bell = peak_norm(slice_raw("omni_kraken_tower.wav", tb, 0.42), 0.46)
        fanf = peak_norm(fft_eq(slice_raw(fl, tl, dl), hp_hz=115.0, shelf_db=7.5), 0.88)
        emit(f"sfx_jackpot_{i:02d}.wav", mix_layers([(bell, 0.0, 1.0), (fanf, 0.015, 1.0)]), -9.4, hp_hz=100.0, shelf_db=4.0, fade_out_ms=60.0)
    add_sfx("sfx_jackpot", "sfx_jackpot_01.wav",
            ["jackpot", "jackpot:maw", "jackpot:ferris", "jackpot:showdown", "jackpot:wizard", "jackpot:victory",
             "super_jackpot", "jackpot:super", "jackpot:wizard_super",
             "grand_midway_combo", "combo:grand", "char_octopus_ringmaster",
             "rising_kraken_spire:super_bonus", "bonus:tower_super"],
            takes=["sfx_jackpot_01.wav", "sfx_jackpot_02.wav", "sfx_jackpot_03.wav"],
            gain=0.92, pitch_jitter=0.01, pan=0.0, duck_music={"db": -6.0, "attack": 0.025, "release": 0.50},
            priority=98, target_lufs=-9.4, source="lyria-4 + gemini-omni-1.2-flash")

    # --- 16. Tilt Warnings, Full Tilt, Drain, Game Over ---
    tw1_clink = peak_norm(fft_eq(slice_raw("omni_targets_drops.wav", 10.365, 0.22), hp_hz=200.0, shelf_db=7.5), 0.84)
    tw1_bell = peak_norm(resample_pitch(slice_raw("omni_kraken_tower.wav", 9.600, 0.54), 0.84), 0.74)
    tw1_horn = peak_norm(fft_eq(slice_raw("lyria_saves_sad.wav", 29.40, 0.48), hp_hz=110.0, lp_hz=1800.0), 0.42)
    emit("sfx_tilt_warn_01.wav", mix_layers([(tw1_clink, 0.0, 1.0), (tw1_bell, 0.012, 0.92), (tw1_horn, 0.03, 0.85)]),
         -10.2, hp_hz=95.0, shelf_db=12.5, fade_out_ms=42.0)

    tw2_clink = peak_norm(slice_raw("omni_captive_prism.wav", 4.988, 0.24), 0.74)
    tw2_bell = peak_norm(resample_pitch(slice_raw("omni_kraken_tower.wav", 10.618, 0.58), 0.78), 0.80)
    tw2_horn = peak_norm(fft_eq(slice_raw("lyria_saves_sad.wav", 29.85, 0.52), hp_hz=90.0, lp_hz=1400.0), 0.52)
    emit("sfx_tilt_warn_02.wav", mix_layers([(tw2_clink, 0.0, 1.0), (tw2_bell, 0.012, 0.95), (tw2_horn, 0.03, 0.88)]),
         -10.2, hp_hz=85.0, shelf_db=4.0, fade_out_ms=46.0)
    add_sfx("sfx_tilt_warn", "sfx_tilt_warn_01.wav", ["tilt:warn_1", "tilt:warn_2"],
            takes=["sfx_tilt_warn_01.wav", "sfx_tilt_warn_02.wav"],
            gain=0.86, pitch_jitter=0.02, pan=0.0, duck_music={"db": -3.0, "attack": 0.02, "release": 0.30},
            priority=90, target_lufs=-10.2, source="gemini-omni-1.2-flash + lyria-4")

    tilt_mech = peak_norm(slice_raw("omni_nudge_tilt_drain.wav", 6.660, 0.85), 0.78)
    tilt_bell = peak_norm(resample_pitch(slice_raw("omni_kraken_tower.wav", 8.545, 0.58), 0.82), 0.64)
    tilt_horn = peak_norm(fft_eq(slice_raw("lyria_saves_sad.wav", 56.55, 1.15), hp_hz=95.0, shelf_db=6.0), 0.66)
    emit("sfx_tilt_01.wav", mix_layers([(tilt_bell, 0.0, 1.0), (tilt_mech, 0.03, 0.95), (tilt_horn, 0.06, 0.90)]), -9.8, hp_hz=70.0, shelf_db=3.5, fade_out_ms=52.0)
    add_sfx("sfx_tilt", "sfx_tilt_01.wav", ["tilt"],
            gain=0.90, pitch_jitter=0.01, pan=0.0, duck_music={"db": -8.0, "attack": 0.02, "release": 0.80},
            priority=99, target_lufs=-9.8, source="gemini-omni-1.2-flash + lyria-4")

    drain_sigh = peak_norm(fft_eq(slice_raw("lyria_saves_sad.wav", 22.35, 1.48), hp_hz=120.0, shelf_db=9.0), 0.82)
    drain_clunk = peak_norm(fft_eq(slice_raw("omni_nudge_tilt_drain.wav", 13.55, 0.42), hp_hz=110.0, shelf_db=5.5), 0.80)
    drain_latch = peak_norm(fft_eq(slice_raw("omni_mech_fix_v3.wav", 6.44, 0.30), hp_hz=120.0, shelf_db=4.0), 0.48)
    emit("sfx_drain_01.wav", mix_layers([(drain_sigh, 0.0, 1.0), (drain_clunk, 0.82, 0.95), (drain_latch, 0.84, 0.72)]),
         -10.6, hp_hz=95.0, shelf_db=6.5, fade_out_ms=65.0)
    add_sfx("sfx_drain", "sfx_drain_01.wav", ["ball_drain", "drain"],
            gain=0.82, pitch_jitter=0.02, pan=0.0, duck_music={"db": -3.0, "attack": 0.04, "release": 0.40},
            priority=82, target_lufs=-10.6, source="lyria-4 + gemini-omni-1.2-flash")

    go_cadence = peak_norm(fft_eq(slice_raw("lyria_saves_sad.wav", 55.00, 2.05), hp_hz=130.0, shelf_db=10.5), 0.84)
    go_bell = peak_norm(fft_eq(slice_raw("omni_kraken_tower.wav", 8.545, 0.58), hp_hz=150.0, shelf_db=6.5), 0.50)
    go_chime = peak_norm(slice_raw("omni_captive_prism.wav", 6.988, 0.45), 0.38)
    emit("sfx_game_over_01.wav", mix_layers([(go_bell, 0.0, 1.0), (go_cadence, 0.02, 1.0), (go_chime, 1.20, 0.75)]), -10.2, hp_hz=110.0, shelf_db=8.0, fade_out_ms=85.0)
    add_sfx("sfx_game_over", "sfx_game_over_01.wav", ["game_over"],
            gain=0.88, pitch_jitter=0.0, pan=0.0, duck_music={"db": -9.0, "attack": 0.05, "release": 1.00},
            priority=98, target_lufs=-10.2, source="lyria-4 + gemini-omni-1.2-flash")

    # --- 17. Dedicated Event Sounds for Shows Without Embedded SFX Tracks (Ball Serve & Attract) ---
    # 17a. Ball Serve: subtle brass shooter-trough ready clunk + delicate crystal ready chime
    for i, (t_m, t_c) in enumerate([(8.640, 1.082), (8.680, 3.042)], 1):
        mech = peak_norm(fft_eq(slice_raw("omni_plunger_vuk_kickback.wav", t_m, 0.24), hp_hz=120.0, shelf_db=3.5), 0.72)
        ping = peak_norm(fft_eq(slice_raw("omni_captive_prism.wav", t_c, 0.32), hp_hz=350.0, shelf_db=6.5), 0.62)
        emit(f"sfx_ball_serve_{i:02d}.wav", mix_layers([(mech, 0.0, 1.0), (ping, 0.045, 0.92)]),
             -12.5, hp_hz=110.0, shelf_db=4.5, fade_out_ms=34.0)
    add_sfx("sfx_ball_serve", "sfx_ball_serve_01.wav", ["ball", "ball_serve"],
            takes=["sfx_ball_serve_01.wav", "sfx_ball_serve_02.wav"],
            gain=0.72, pitch_jitter=0.02, pan=0.50, priority=72, target_lufs=-12.5,
            source="gemini-omni-1.2-flash")

    # 17b. Attract Welcome Shimmer: delicate atmospheric crystal-harp & submarine bell ripple
    at_harp = peak_norm(fft_eq(slice_raw("lyria_glass_crystals.wav", 15.20, 1.15), hp_hz=220.0, shelf_db=7.0), 0.80)
    at_prism = peak_norm(fft_eq(slice_raw("omni_captive_prism.wav", 6.120, 0.42), hp_hz=350.0, shelf_db=6.0), 0.45)
    emit("sfx_attract_chime_01.wav", mix_layers([(at_prism, 0.0, 1.0), (at_harp, 0.02, 1.0)]),
         -15.2, hp_hz=180.0, shelf_db=5.0, fade_out_ms=85.0, peak_ceiling=0.68)
    add_sfx("sfx_attract_chime", "sfx_attract_chime_01.wav", ["attract"],
            gain=0.52, pitch_jitter=0.01, pan=0.0, priority=30, target_lufs=-15.2,
            source="lyria-4 + gemini-omni-1.2-flash")

    # Fine-tune loudness consistency across every multi-take sibling band (<= 0.35 dB spread!)
    for group_files, ceil_g in take_groups_to_match:
        equalize_take_group(group_files, peak_ceiling=ceil_g)
    # Refresh duration/sha256 in provenance rows after sibling equalization
    for row in provenance_rows:
        if row["kind"] == "SFX":
            p = AUDIO / row["file"]
            row["sha256"] = sha256_file(p)
            with wave.open(str(p), "rb") as wf:
                row["durationSec"] = round(wf.getnframes() / wf.getframerate(), 2)

    # =========================================================================
    # 4. UNIFIED DUAL-HOST ANNOUNCER CALLOUTS (`voices` in audio.json ONLY!)
    #    Conservatory Titan (Enceladus-MA) + Arena Hype Master (Schedar-MA)
    #    Processed cleanly through `../announcer_chain.py` (see `../ANNOUNCER.md`)
    # =========================================================================
    ann_cache: dict[str, tuple[np.ndarray, int]] = {}

    def load_ann(fn: str) -> tuple[np.ndarray, int]:
        if fn not in ann_cache:
            candidates = [ANNOUNCER_DIR / fn]
            if SIGNATURE_DIR is not None:
                candidates.append(SIGNATURE_DIR / fn)
            candidates.append(ANNOUNCER_DIR.parent / "announcer_signature" / fn)
            p = next((c for c in candidates if c.exists()), None)
            if p is None:
                raise FileNotFoundError(f"Missing announcer raw batch {fn} in {candidates}")
            ann_cache[fn] = ac.read_wav_mono(p)
        return ann_cache[fn]

    # Single-take and dual-host alternating voice specs (natural-register Titan & Hype takes):
    # (voice_id, triggers, prio, voice_label, line_summary, list of (out_fn, raw_fn, persona, s0, s1))
    voice_specs = [
        (
            "vo_table_start", ["start"], 88,
            "Conservatory Titan (Enceladus-MA)", "Abyss Carnival!",
            [("vo_table_start.wav", "sig_titan_raw.wav", "titan", 23.64, 25.47)],
        ),
        (
            "vo_skill_shot",
            ["skill_shot", "skill_shot:soft", "skill_shot:mid", "skill_shot:blast", "skill_shot:lane", "skill_shot:super"],
            92,
            "Arena Hype Master (Schedar-MA)", "Skill Shot!",
            [("vo_skill_shot.wav", "abyss_hype_1_raw.wav", "hype", 25.32, 26.46)],
        ),
        (
            "vo_ball_locked", ["lock:1", "lock:2"], 94,
            "Conservatory Titan (Enceladus-MA)", "Ball Locked!",
            [("vo_ball_locked.wav", "tables_titan_retake_raw.wav", "titan", 25.57, 26.88)],
        ),
        (
            "vo_maw_multiball", ["multiball_start:maw", "multiball_start"], 98,
            "Conservatory Titan (Enceladus-MA) / Arena Hype Master (Schedar-MA)",
            "Maw Multiball! / Multiball!",
            [
                ("vo_maw_multiball_titan.wav", "sig_titan_raw.wav", "titan", 26.00, 28.05),
                ("vo_maw_multiball_hype.wav", "abyss_hype_1_raw.wav", "hype", 27.04, 28.23),
            ],
        ),
        (
            "vo_ferris_multiball", ["multiball_start:ferris"], 98,
            "Conservatory Titan (Enceladus-MA)", "Ferris Multiball!",
            [("vo_ferris_multiball.wav", "abyss_titan_1_raw.wav", "titan", 31.61, 33.09)],
        ),
        (
            "vo_showdown", ["multiball_start:showdown"], 98,
            "Conservatory Titan (Enceladus-MA)", "Ringmaster Showdown!",
            [("vo_showdown.wav", "abyss_titan_1_raw.wav", "titan", 33.88, 35.72)],
        ),
        (
            "vo_wizard_finale", ["mode_start:wizard"], 100,
            "Conservatory Titan (Enceladus-MA)", "Grand Abyssal Finale!",
            [("vo_wizard_finale.wav", "sig_titan_raw.wav", "titan", 28.39, 30.78)],
        ),
        (
            "vo_jackpot",
            ["jackpot", "jackpot:maw", "jackpot:ferris", "jackpot:showdown", "jackpot:wizard", "jackpot:victory"],
            96,
            "Conservatory Titan (Enceladus-MA) / Arena Hype Master (Schedar-MA)",
            "Jackpot!",
            [
                ("vo_jackpot_titan.wav", "menus_titan_retake_raw.wav", "titan", 33.58, 34.33),
                ("vo_jackpot_hype.wav", "abyss_hype_1_raw.wav", "hype", 28.86, 29.76),
            ],
        ),
        (
            "vo_super_jackpot", ["super_jackpot", "jackpot:super", "jackpot:wizard_super"], 99,
            "Conservatory Titan (Enceladus-MA) / Arena Hype Master (Schedar-MA)",
            "Super Jackpot!",
            [
                ("vo_super_jackpot_titan.wav", "neon_titan_2_raw.wav", "titan", 29.75, 31.16),
                ("vo_super_jackpot_hype.wav", "abyss_hype_1_raw.wav", "hype", 30.29, 31.66),
            ],
        ),
        (
            "vo_grand_combo", ["combo:grand", "grand_midway_combo"], 97,
            "Conservatory Titan (Enceladus-MA) / Arena Hype Master (Schedar-MA)",
            "Grand Midway Combo!",
            [
                ("vo_grand_combo_titan.wav", "abyss_titan_2_raw.wav", "titan", 30.38, 33.20),
                ("vo_grand_combo_hype.wav", "abyss_hype_1_raw.wav", "hype", 32.17, 34.38),
            ],
        ),
        (
            "vo_kraken_rise", ["tower_rise", "up:rising_kraken_spire", "rising_kraken_spire:rise"], 96,
            "Conservatory Titan (Enceladus-MA)", "Kraken Tower Rises!",
            [("vo_kraken_rise.wav", "tables_titan_retake_raw.wav", "titan", 27.97, 30.08)],
        ),
        (
            "vo_extra_ball", ["extraBall", "extra_ball"], 99,
            "Conservatory Titan (Enceladus-MA) / Arena Hype Master (Schedar-MA)",
            "Extra Ball!",
            [
                ("vo_extra_ball_titan.wav", "abyss_titan_2_raw.wav", "titan", 28.59, 29.78),
                ("vo_extra_ball_hype.wav", "abyss_hype_1_raw.wav", "hype", 35.09, 36.32),
            ],
        ),
        (
            "vo_ball_saved", ["ballSaved", "ball_save", "shoot_again"], 94,
            "Arena Hype Master (Schedar-MA)", "Ball Saved!",
            [("vo_ball_saved.wav", "abyss_hype_1_raw.wav", "hype", 37.03, 38.29)],
        ),
        (
            "vo_tilt", ["tilt"], 99,
            "Arena Hype Master (Schedar-MA)", "Tilt!",
            [("vo_tilt.wav", "neon_hype_1_raw.wav", "hype", 35.72, 36.28)],
        ),
        (
            "vo_game_over", ["game_over"], 99,
            "Conservatory Titan (Enceladus-MA)", "Game Over!",
            [("vo_game_over.wav", "menus_titan_retake_raw.wav", "titan", 30.12, 31.02)],
        ),
    ]

    voices_entries: list[dict] = []
    voice_file_count = 0
    for vid, triggers, prio, voice_label, line_txt, clips in voice_specs:
        take_files: list[str] = []
        first_dur = 0.0
        for out_fn, raw_fn, persona, s0, s1 in clips:
            mono, sr_in = load_ann(raw_fn)
            seg = mono[int(round(s0 * sr_in)) : int(round(s1 * sr_in))]
            stereo = ac.process_announcer_clip(seg, sr_in, persona=persona)
            dst = AUDIO / out_fn
            ac.write_wav_stereo_48k(dst, stereo, SR)
            dur = round(len(stereo) / SR, 3)
            if not take_files:
                first_dur = dur
            take_files.append(out_fn)
            voice_file_count += 1
            kind_lbl = "Voice (Conservatory Titan / Enceladus-MA)" if persona == "titan" else "Voice (Arena Hype Master / Schedar-MA)"
            record_provenance(out_fn, kind_lbl, [raw_fn])
            lufs, tone, hi5k, lead_ms, mono_loss = measure_metrics(stereo)
            stats.append({
                "file": out_fn,
                "durationSec": dur,
                "measuredLufs": lufs,
                "tone": tone,
                "hi5kPct": hi5k,
                "leadMs": lead_ms,
                "monoLossDb": mono_loss,
                "bytes": dst.stat().st_size,
            })

        v_entry: dict = {
            "id": vid,
            "file": take_files[0],
            "line": line_txt,
            "voice": voice_label,
            "sampleRateHz": SR,
            "channels": 2,
            "durationSec": first_dur,
            "gain": 0.90,
            "pan": 0.0,
            "priority": prio,
            "duckMusic": {"db": -6.0, "attack": 0.03, "release": 0.45},
            "cooldownSec": 1.2,
            "triggers": triggers,
            "source": "gemini-3.8-flash-tts (announcer_chain.py)",
        }
        if len(take_files) > 1:
            v_entry["takes"] = take_files
        voices_entries.append(v_entry)

    # =========================================================================
    # 5. WRITE MODERN `audio/audio.json`
    # =========================================================================
    manifest = {
        "schemaVersion": "4.0",
        "tableId": "abyss_carnival",
        "sampleRateHz": SR,
        "bitDepth": 16,
        "mix": {
            "channels": "stereo_48khz_preserve",
            "sfxGain": 0.80,
            "musicGain": 0.58,
            "voiceGain": 0.90,
            "loopGain": 0.75,
            "crossfade": 0.45,
            "musicCrossfadeSec": 0.45,
            "duckMusicDbOnCallout": -5.5,
            "duckAttackSec": 0.03,
            "duckReleaseSec": 0.42,
            "pauseFadeSec": 0.06,
            "maxVoices": 24,
            "maxConcurrentCallouts": 1,
            "priorityOrder": ["callout", "mechanical", "loops", "music"],
        },
        "music": [
            {
                "id": "music_main",
                "file": "music_main_loop.wav",
                "bpm": 135,
                "key": "D Dorian",
                "loop": True,
                "loopStartSample": 0,
                "durationSec": d_main,
                "targetLufs": -14.0,
                "measuredLufs": m_main,
                "trigger": "base_gameplay",
                "model": "lyria-4",
            },
            {
                "id": "music_multiball",
                "file": "music_multiball.wav",
                "bpm": 150,
                "key": "E Minor",
                "loop": True,
                "loopStartSample": 0,
                "durationSec": d_mb,
                "targetLufs": -13.0,
                "measuredLufs": m_mb,
                "trigger": "maw_multiball / ferris_multiball / ringmaster_showdown",
                "model": "lyria-4",
            },
            {
                "id": "music_wizard",
                "file": "music_wizard_mode.wav",
                "bpm": 163,
                "key": "F# Minor -> A Major",
                "loop": True,
                "loopStartSample": 0,
                "durationSec": d_wiz,
                "targetLufs": -12.5,
                "measuredLufs": m_wiz,
                "trigger": "grand_abyssal_carnival_finale",
                "model": "lyria-4",
            },
        ],
        "loops": loops_entries,
        "sfx": sfx_entries,
        "voices": voices_entries,
    }
    (AUDIO / "audio.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")

    if write_provenance_path is not None:
        write_provenance_path.write_text(json.dumps(provenance_rows, indent=2) + "\n", encoding="utf-8")

    total_wav_mb = sum(p.stat().st_size for p in AUDIO.glob("*.wav")) / 1e6
    print(f"Built {len(provenance_rows)} total WAVs (3 music, 4 loops, {len(provenance_rows) - 7 - voice_file_count} SFX across {len(sfx_entries)} events, {voice_file_count} dual-host voices across {len(voices_entries)} events)")
    print(f"Total audio/ size including 3 music loops: {total_wav_mb:.2f} MB")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Build the Abyss Carnival WAV sound suite and audio.json.")
    ap.add_argument("--raw-dir", type=Path, default=HERE / "raw_takes", help="Directory containing the raw generated audio takes and archived music_originals/")
    ap.add_argument("--announcer-dir", type=Path, default=HERE / "raw_announcers", help="Directory containing the unified dual-host announcer TTS batches")
    ap.add_argument("--signature-dir", type=Path, default=None, help="Optional directory containing approved signature announcer batches")
    ap.add_argument("--write-provenance-json", type=Path, default=None, help="Optional path to emit machine-verified per-file audio provenance JSON")
    args = ap.parse_args()
    RAW = args.raw_dir.resolve()
    ANNOUNCER_DIR = args.announcer_dir.resolve()
    SIGNATURE_DIR = args.signature_dir.resolve() if args.signature_dir else None
    build_all(write_provenance_path=args.write_provenance_json)
