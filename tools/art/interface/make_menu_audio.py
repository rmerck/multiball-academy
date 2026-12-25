#!/usr/bin/env python3
"""
Multiball Academy — Shared Menus & Interface Audio Mastering Pipeline (v3.2).

Builds all 48 kHz 16-bit stereo PCM WAV menu SFX, seamless chrome-pinball loading loop,
BS.1770 LUFS-calibrated music loops, unified dual-voice announcer callouts (via
`../tables/announcer_chain.py`), and `audio/audio.json` strictly from archived
foley, ensemble and speech takes supplied via `--raw-dir` / `--announcer-dir` (outside git).

Each cue is cut, sculpted, loudness-matched per event via ITU-R BS.1770-4 K-weighted
LUFS with transparent soft-knee headroom limiting, and checked for zero impulse clicks,
zero flat-topped peaks, distinct inter-event character, and exact source provenance.

Usage:
  python tools/art/interface/make_menu_audio.py --raw-dir <dir> [--announcer-dir <dir>] [--audition-dir <dir>]
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import sys
import wave
from pathlib import Path
from typing import Dict, List, Optional, Set, Tuple

import numpy as np

SR = 48000
ROOT_DIR = Path(__file__).resolve().parent
AUDIO_DIR = ROOT_DIR / "audio"


# ---------------------------------------------------------------------------
# Low-level WAV I/O & ITU-R BS.1770-4 K-weighted Loudness Metering (numpy-only)
# ---------------------------------------------------------------------------

def without_sources(node):
    """A copy without the keys that only the source record (PROVENANCE.md) needs."""
    if isinstance(node, dict):
        return {k: without_sources(v) for k, v in node.items() if k not in ("source", "model", "provenanceNote")}
    if isinstance(node, list):
        return [without_sources(v) for v in node]
    return node


def read_wav(path: Path) -> np.ndarray:
    """Read 16-bit or 24-bit WAV into float64 stereo array shaped (N, 2) in [-1, 1]."""
    with wave.open(str(path), "rb") as w:
        ch = w.getnchannels()
        sr = w.getframerate()
        sw = w.getsampwidth()
        nf = w.getnframes()
        raw = w.readframes(nf)
    if sr != SR:
        raise ValueError(f"{path.name}: expected {SR} Hz, got {sr} Hz")
    if sw == 2:
        x = np.frombuffer(raw, dtype="<i2").astype(np.float64) / 32768.0
    elif sw == 3:
        a = np.frombuffer(raw, dtype=np.uint8).reshape(-1, 3).astype(np.int32)
        v = ((a[:, 0] | (a[:, 1] << 8) | (a[:, 2] << 16)) ^ 0x800000) - 0x800000
        x = v.astype(np.float64) / 8388608.0
    else:
        raise ValueError(f"{path.name}: unsupported sample width {sw}")
    x = x.reshape(-1, ch)
    if ch == 1:
        x = np.repeat(x, 2, axis=1)
    elif ch > 2:
        x = x[:, :2]
    return x


def write_wav(path: Path, x: np.ndarray) -> None:
    """Write float64 stereo (N, 2) to 48 kHz 16-bit stereo PCM WAV with TPDF dither."""
    path.parent.mkdir(parents=True, exist_ok=True)
    x = np.asarray(x, dtype=np.float64)
    if x.ndim == 1:
        x = np.stack([x, x], axis=1)
    x = np.clip(x, -0.999, 0.999)
    seed = int(hashlib.md5(path.name.encode("utf-8")).hexdigest()[:8], 16)
    rng = np.random.default_rng(seed)
    dither = (rng.random(x.shape) - rng.random(x.shape)) / 32768.0
    pcm = np.round(np.clip(x + dither * 0.45, -1.0, 0.999969) * 32767.0).astype("<i2")
    with wave.open(str(path), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())


def sha256_prefix(path: Path, n: int = 16) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()[:n]


def biquad_filter_fft(x: np.ndarray, b: Tuple[float, float, float], a: Tuple[float, float, float]) -> np.ndarray:
    n = x.shape[0]
    nfft = max(4096, 1 << (n - 1).bit_length())
    freqs = np.fft.rfftfreq(nfft, 1.0 / SR)
    w = 2.0 * np.pi * freqs / SR
    ejw = np.exp(-1j * w)
    ej2w = ejw * ejw
    H = (b[0] + b[1] * ejw + b[2] * ej2w) / (a[0] + a[1] * ejw + a[2] * ej2w)
    out = np.empty_like(x)
    for c in range(x.shape[1]):
        X = np.fft.rfft(x[:, c], n=nfft)
        out[:, c] = np.fft.irfft(X * H, n=nfft)[:n]
    return out


def measure_lufs(x: np.ndarray) -> float:
    """ITU-R BS.1770-4 K-weighted loudness (ungated for short SFX, gated for long audio)."""
    b1 = (1.53512485958697, -2.69169618940638, 1.19839281085285)
    a1 = (1.0, -1.69065929318241, 0.73248077421585)
    b2 = (1.0, -2.0, 1.0)
    a2 = (1.0, -1.99004745483398, 0.99007225036621)
    y = biquad_filter_fft(biquad_filter_fft(x, b1, a1), b2, a2)
    n = y.shape[0]
    block = int(0.400 * SR)
    hop = int(0.100 * SR)
    if n < block * 2:
        ms = float(np.mean(y[:, 0] ** 2 + y[:, 1] ** 2))
        return -0.691 + 10.0 * math.log10(max(ms, 1e-12))
    powers = []
    for s in range(0, n - block + 1, hop):
        seg = y[s:s + block]
        z = float(np.mean(seg[:, 0] ** 2 + seg[:, 1] ** 2))
        if -0.691 + 10.0 * math.log10(max(z, 1e-12)) > -70.0:
            powers.append(z)
    if not powers:
        return -70.0
    p_arr = np.array(powers)
    gamma_a = -0.691 + 10.0 * math.log10(float(np.mean(p_arr)))
    rel_p = p_arr[(-0.691 + 10.0 * np.log10(np.maximum(p_arr, 1e-12))) > (gamma_a - 10.0)]
    mean_p = float(np.mean(rel_p)) if len(rel_p) else float(np.mean(p_arr))
    return -0.691 + 10.0 * math.log10(max(mean_p, 1e-12))


def measure_metrics(x: np.ndarray, is_loop: bool = False) -> dict:
    """Mirror check_sounds.py measurements plus LUFS, RMS dBFS, tail dBFS, impulse jump, and seam step."""
    m = x.mean(axis=1)
    pk = float(np.max(np.abs(x)))
    rms_db = 20.0 * math.log10(float(np.sqrt(np.mean(x ** 2))) + 1e-12)
    loud = np.flatnonzero(np.max(np.abs(x), axis=1) > pk * 0.05)
    lead_ms = float(loud[0] / SR * 1000.0) if len(loud) else 0.0
    end_2ms = float(np.max(np.abs(x[-int(SR * 0.002):])))
    end_pct = end_2ms / max(pk, 1e-12) * 100.0
    end_db = 20.0 * math.log10(end_2ms + 1e-12)
    start_pct = float(np.max(np.abs(x[0])) / max(pk, 1e-12) * 100.0)
    P = np.abs(np.fft.rfft(m * np.hanning(len(m)))) ** 2
    P /= P.sum() + 1e-15
    hz = np.fft.rfftfreq(len(m), 1.0 / SR)
    tone = float(np.sort(P)[::-1][:max(1, len(P) // 100)].sum())
    high = float(P[hz > 5000.0].sum())
    lr_diff = float(np.max(np.abs(x[:, 0] - x[:, 1])))
    res = {
        "durSec": round(len(m) / SR, 3),
        "peak": round(pk, 4),
        "rmsDb": round(rms_db, 2),
        "lufs": round(measure_lufs(x), 2),
        "leadMs": round(lead_ms, 2),
        "startPct": round(start_pct, 2),
        "endPct": round(end_pct, 2),
        "endDb": round(end_db, 1),
        "tonePct": round(100.0 * tone, 1),
        "hi5kPct": round(100.0 * high, 2),
        "lrDiff": round(lr_diff, 4),
    }
    if is_loop:
        k = min(2400, len(m) // 4)
        rs = float(np.sqrt(np.mean(m[:k] ** 2)))
        re = float(np.sqrt(np.mean(m[-k:] ** 2)))
        res["seam50msDb"] = round(abs(20.0 * math.log10((rs + 1e-12) / (re + 1e-12))), 4)
        res["seamJump"] = round(float(abs(m[0] - m[-1])), 5)
        diffs = np.abs(np.diff(m))
        diffs2 = np.abs(np.diff(m, n=2))
        res["maxDiff"] = round(float(np.max(diffs)), 5)
        res["maxDiffSec"] = round(float(np.argmax(diffs) / SR), 4)
        res["maxDiff2"] = round(float(np.max(diffs2)), 5)
    return res


def mel_fingerprint(x: np.ndarray) -> np.ndarray:
    """Compact log-magnitude spectrogram vector (0.6 s from onset) matching cross-check metrics."""
    m = x.mean(axis=1)
    pk = float(np.max(np.abs(m))) + 1e-12
    hits = np.flatnonzero(np.abs(m) > pk * 0.05)
    i0 = int(hits[0]) if len(hits) else 0
    seg = m[i0:i0 + int(0.60 * SR)]
    if len(seg) < int(0.60 * SR):
        seg = np.pad(seg, (0, int(0.60 * SR) - len(seg)))
    win = 1024
    hop = 512
    hann = np.hanning(win)
    cols = []
    for s in range(0, len(seg) - win + 1, hop):
        spec = np.abs(np.fft.rfft(seg[s:s + win] * hann))
        cols.append(np.log1p(spec * 20.0))
    v = np.concatenate(cols)
    v -= np.mean(v)
    nrm = float(np.linalg.norm(v)) + 1e-12
    return v / nrm


# ---------------------------------------------------------------------------
# Mastering Utilities (Zero-Phase EQ, Harmonic Air Exciter, LUFS Match)
# ---------------------------------------------------------------------------

def slice_sec(x: np.ndarray, t0: float, t1: float) -> np.ndarray:
    i0 = max(0, int(round(t0 * SR)))
    i1 = min(len(x), int(round(t1 * SR)))
    return x[i0:i1].copy()


def fft_eq(
    x: np.ndarray,
    hp_hz: float = 35.0,
    lp_hz: Optional[float] = None,
    shelf_hz: float = 5500.0,
    shelf_db: float = 0.0,
    mid_hz: Optional[float] = None,
    mid_db: float = 0.0,
    mid_q: float = 1.2,
) -> np.ndarray:
    """Smooth zero-phase mastering EQ using FFT (preserves transient alignment)."""
    n = x.shape[0]
    pad = min(n, 2048)
    nfft = 1 << (n + pad - 1).bit_length()
    freqs = np.fft.rfftfreq(nfft, 1.0 / SR)
    gain = np.ones_like(freqs)

    if hp_hz and hp_hz > 0:
        gain *= 1.0 / np.sqrt(1.0 + (hp_hz / np.maximum(freqs, 1e-3)) ** 6)
    if lp_hz and lp_hz > 0:
        gain *= 1.0 / np.sqrt(1.0 + (freqs / lp_hz) ** 6)
    if abs(shelf_db) > 0.01:
        t = 1.0 / (1.0 + np.exp(-(np.log2(np.maximum(freqs, 1.0) / shelf_hz)) * 3.5))
        gain *= 10.0 ** ((shelf_db * t) / 20.0)
    if mid_hz and abs(mid_db) > 0.01:
        oct_dist = np.log2(np.maximum(freqs, 1.0) / mid_hz)
        bell = np.exp(-0.5 * (oct_dist * mid_q * 2.0) ** 2)
        gain *= 10.0 ** ((mid_db * bell) / 20.0)

    gain[0] = 0.0
    out = np.empty_like(x)
    for c in range(x.shape[1]):
        X = np.fft.rfft(x[:, c], n=nfft)
        out[:, c] = np.fft.irfft(X * gain, n=nfft)[:n]
    return out


def harmonic_air_exciter(
    x: np.ndarray,
    amount: float = 0.22,
    drive: float = 2.4,
    hp_src: float = 1600.0,
    hp_out: float = 5200.0,
    lp_out: float = 15000.0,
) -> np.ndarray:
    """Musical upper-harmonic sheen calculated from the clip's own partials."""
    if amount <= 0.0:
        return x
    band = fft_eq(x, hp_hz=hp_src, lp_hz=5800.0)
    pk = float(np.max(np.abs(band))) + 1e-12
    bn = band / pk
    sat = np.tanh(drive * bn) + 0.32 * (bn * bn) - 0.10 * (bn * bn * bn)
    sparkle = fft_eq(sat, hp_hz=hp_out, lp_hz=lp_out)
    rms_x = float(np.sqrt(np.mean(x ** 2))) + 1e-12
    rms_s = float(np.sqrt(np.mean(sparkle ** 2))) + 1e-12
    return x + sparkle * (rms_x / rms_s) * amount


def conservatory_hall_glow(x: np.ndarray, mix: float = 0.18, decay: float = 0.55) -> np.ndarray:
    """Short stereo early-reflection conservatory acoustic depth derived from the clip."""
    if mix <= 0.0:
        return x
    taps_l = [(7.3, 0.52), (16.1, 0.36), (27.8, 0.25), (43.5, 0.17), (64.2, 0.11)]
    taps_r = [(10.4, 0.50), (21.3, 0.35), (34.6, 0.24), (51.9, 0.16), (72.8, 0.10)]
    n = len(x)
    wet = np.zeros_like(x)
    src = fft_eq(x, hp_hz=300.0, lp_hz=11000.0)
    for ms, g in taps_l:
        d = int(round(ms * SR / 1000.0))
        if d < n:
            wet[d:, 0] += src[:n - d, 0] * (g * decay) + src[:n - d, 1] * (g * decay * 0.35)
    for ms, g in taps_r:
        d = int(round(ms * SR / 1000.0))
        if d < n:
            wet[d:, 1] += src[:n - d, 1] * (g * decay) + src[:n - d, 0] * (g * decay * 0.35)
    return x + wet * mix


def env_shape(x: np.ndarray, fade_in_ms: float = 2.0, fade_out_ms: float = 40.0, power: float = 1.45) -> np.ndarray:
    y = x.copy()
    fi = min(len(y) // 3, max(16, int(round(fade_in_ms * SR / 1000.0))))
    fo = min(len(y) // 2, max(32, int(round(fade_out_ms * SR / 1000.0))))
    y[:fi] *= (0.5 * (1.0 - np.cos(np.pi * np.linspace(0.0, 1.0, fi))))[:, None]
    y[-fo:] *= ((0.5 * (1.0 + np.cos(np.pi * np.linspace(0.0, 1.0, fo)))) ** power)[:, None]
    return y


def unit_rms(x: np.ndarray) -> np.ndarray:
    rms = float(np.sqrt(np.mean(x ** 2)))
    return x / rms if rms > 1e-9 else x


def ensure_stereo_dimension(x: np.ndarray, delay_ms: float = 0.28, width: float = 1.15, tilt_db: float = 0.9) -> np.ndarray:
    y = x.copy()
    lr_diff = float(np.max(np.abs(y[:, 0] - y[:, 1])))
    pk = float(np.max(np.abs(y))) + 1e-12
    if lr_diff / pk > 0.14:
        mid = 0.5 * (y[:, 0] + y[:, 1])
        side = 0.5 * (y[:, 0] - y[:, 1]) * width
        return np.stack([mid + side, mid - side], axis=1)
    d = max(1, int(round(delay_ms * SR / 1000.0)))
    r_shifted = np.zeros_like(y[:, 1])
    if d < len(y):
        r_shifted[d:] = y[:-d, 1]
    l_eq = fft_eq(y[:, :1], hp_hz=0, shelf_hz=3200.0, shelf_db=tilt_db)[:, 0]
    r_eq = fft_eq(r_shifted[:, None], hp_hz=0, shelf_hz=3200.0, shelf_db=-tilt_db)[:, 0]
    out_l = 0.68 * y[:, 0] + 0.32 * l_eq
    out_r = 0.68 * y[:, 1] + 0.32 * r_eq
    return np.stack([out_l, out_r], axis=1)


def pan_stereo(x: np.ndarray, pan: float) -> np.ndarray:
    pan = max(-1.0, min(1.0, pan))
    ang = (pan + 1.0) * 0.25 * math.pi
    gl = math.cos(ang) * math.sqrt(2.0)
    gr = math.sin(ang) * math.sqrt(2.0)
    out = x.copy()
    out[:, 0] *= gl
    out[:, 1] *= gr
    return out


def mix_layers(layers: List[Tuple[np.ndarray, float, float, float]]) -> np.ndarray:
    total_len = 0
    for arr, delay_s, _, _ in layers:
        total_len = max(total_len, int(round(delay_s * SR)) + len(arr))
    buf = np.zeros((total_len, 2), dtype=np.float64)
    for arr, delay_s, gain_db, pan in layers:
        i0 = max(0, int(round(delay_s * SR)))
        g = 10.0 ** (gain_db / 20.0)
        part = pan_stereo(arr * g, pan)
        buf[i0:i0 + len(part)] += part
    return buf


def trim_onset_and_tail(
    x: np.ndarray,
    max_dur_s: float,
    pre_ms: float = 2.0,
    fade_in_ms: float = 1.5,
    fade_out_ms: float = 55.0,
    onset_rel: float = 0.06,
    auto_trim_start: bool = True,
    tail_power: float = 1.8,
) -> np.ndarray:
    """Snap onset within 1.5-6 ms (zero LATE) and shape zero-click start/end decays (<= -80 dB)."""
    y = x.copy()
    pk = float(np.max(np.abs(y))) + 1e-12
    if auto_trim_start:
        hits = np.flatnonzero(np.max(np.abs(y), axis=1) > pk * onset_rel)
        if len(hits):
            start_idx = max(0, int(hits[0]) - int(round(pre_ms * SR / 1000.0)))
            y = y[start_idx:]
    max_n = int(round(max_dur_s * SR))
    if len(y) > max_n:
        y = y[:max_n]

    fi = min(len(y) // 4, max(24, int(round(fade_in_ms * SR / 1000.0))))
    ramp_in = 0.5 * (1.0 - np.cos(np.pi * np.linspace(0.0, 1.0, fi)))
    y[:fi] *= ramp_in[:, None]

    fo = min(len(y) // 2, max(144, int(round(fade_out_ms * SR / 1000.0))))
    ramp_out = (0.5 * (1.0 + np.cos(np.pi * np.linspace(0.0, 1.0, fo)))) ** tail_power
    y[-fo:] *= ramp_out[:, None]
    y[0] = 0.0
    y[-1] = 0.0
    return y


def soft_limit(x: np.ndarray, ceiling: float = 0.85, knee: float = 0.68) -> np.ndarray:
    """Transparent smooth-knee soft limiter (never hard-clips, preserves tactile snap)."""
    pk = float(np.max(np.abs(x)))
    if pk <= knee:
        return x
    y = x.copy()
    mag = np.abs(y)
    over = mag > knee
    if np.any(over):
        head = ceiling - knee
        y[over] = np.sign(y[over]) * (knee + head * np.tanh((mag[over] - knee) / max(head, 1e-6)))
    return y


def normalize_lufs_with_headroom(x: np.ndarray, target_lufs: float, max_peak: float = 0.80) -> np.ndarray:
    """
    Calibrate SFX cleanly to target ITU-R BS.1770 LUFS (eliminating take-to-take loudness
    swings) while protecting transient peaks smoothly below `max_peak` via soft-knee limiting.
    """
    cur = measure_lufs(x)
    if cur < -68.0:
        return x
    y = x.copy()
    for _ in range(3):
        cur = measure_lufs(y)
        diff = target_lufs - cur
        if abs(diff) < 0.15:
            break
        diff = max(-24.0, min(18.0, diff))
        y = y * (10.0 ** (diff / 20.0))
        y = soft_limit(y, ceiling=max_peak, knee=max_peak * 0.72)
    pk = float(np.max(np.abs(y)))
    if pk > max_peak:
        y *= (max_peak / pk)
    y[0] = 0.0
    y[-1] = 0.0
    return y


def make_silky_seamless_loop(src: np.ndarray, loop_dur_s: float = 2.0, xfade_s: float = 0.56) -> np.ndarray:
    """
    Gentle-gain dynamic leveling (max +4 dB, ZERO hard limiting!) and fine offset scan for
    a click-free, < 0.3 dB seamless stereo loop.
    """
    n_loop = int(round(loop_dur_s * SR))
    n_xf = int(round(xfade_s * SR))
    # Gentle 220 ms RMS envelope leveling strictly bounded to [0.65, 1.55] (<= +3.8 dB)
    rms_win = int(0.22 * SR)
    m = src.mean(axis=1)
    env = np.sqrt(np.convolve(m * m, np.ones(rms_win) / rms_win, mode="same") + 1e-10)
    med = float(np.median(env))
    gain_curve = np.clip((med / np.maximum(env, med * 0.50)) ** 0.75, 0.65, 1.55)
    sm_win = int(0.12 * SR)
    gain_curve = np.convolve(gain_curve, np.ones(sm_win) / sm_win, mode="same")
    leveled = src * gain_curve[:, None]

    best_score = 1e9
    best_loop = None
    step = int(0.015 * SR)
    max_start = len(leveled) - n_loop - n_xf
    for s0 in range(0, max(1, max_start), step):
        body = leveled[s0:s0 + n_loop].copy()
        tail = leveled[s0 + n_loop:s0 + n_loop + n_xf].copy()
        t = np.linspace(0.0, 0.5 * np.pi, n_xf)
        body[:n_xf] = body[:n_xf] * np.sin(t)[:, None] + tail * np.cos(t)[:, None]
        bm = body.mean(axis=1)
        k = min(2400, len(bm) // 4)
        l_start = 20.0 * math.log10(float(np.sqrt(np.mean(bm[:k] ** 2))) + 1e-9)
        l_end = 20.0 * math.log10(float(np.sqrt(np.mean(bm[-k:] ** 2))) + 1e-9)
        slices = np.array_split(bm, 8)
        s_db = [20.0 * math.log10(float(np.sqrt(np.mean(s ** 2))) + 1e-9) for s in slices]
        internal_spread = max(s_db) - min(s_db)
        db_diff = abs(l_start - l_end)
        jump = float(abs(bm[0] - bm[-1]))
        max_step = float(np.max(np.abs(np.diff(bm)))) / (float(np.max(np.abs(bm))) + 1e-9)
        score = db_diff * 3.0 + internal_spread * 0.9 + jump * 250.0 + max_step * 4.0
        if score < best_score:
            best_score = score
            best_loop = body
    assert best_loop is not None
    glue = 128
    end_avg = 0.5 * (best_loop[0] + best_loop[-1])
    w = np.linspace(1.0, 0.0, glue)[:, None]
    best_loop[:glue] = best_loop[:glue] * (1.0 - w) + end_avg * w
    best_loop[-glue:] = best_loop[-glue:] * (1.0 - w[::-1]) + end_avg * w[::-1]
    return best_loop


def cut_and_calibrate_music_loop(
    src_wav: Path,
    dst_wav: Path,
    t0_s: float,
    bpm: float,
    bars: int,
    target_lufs: float,
    xfade_s: float = 0.140,
    ceiling: float = 0.89,
) -> dict:
    """
    Slice an exact beat-locked N-bar seamless loop from a full-length raw lyria-4 take
    at its true measured BPM, equal-power crossfade the seam, and calibrate to target LUFS
    with zero flat-topped peaks. Falls back to direct calibration if src_wav is already cut.
    """
    x = read_wav(src_wav)
    n_loop = int(round(bars * 240.0 / bpm * SR))
    n_xf = int(round(xfade_s * SR))
    i0 = int(round(t0_s * SR))
    if len(x) >= i0 + n_loop + n_xf:
        body = x[i0:i0 + n_loop].copy()
        tail = x[i0 + n_loop:i0 + n_loop + n_xf].copy()
        t = np.linspace(0.0, 0.5 * np.pi, n_xf)[:, None]
        body[:n_xf] = body[:n_xf] * np.sin(t) + tail * np.cos(t)
        glue = 128
        end_avg = 0.5 * (body[0] + body[-1])
        w = np.linspace(1.0, 0.0, glue)[:, None]
        body[:glue] = body[:glue] * (1.0 - w) + end_avg * w
        body[-glue:] = body[-glue:] * (1.0 - w[::-1]) + end_avg * w[::-1]
    else:
        body = x.copy()
    cur_lufs = measure_lufs(body)
    gain_db = target_lufs - cur_lufs
    y = soft_limit(body * (10.0 ** (gain_db / 20.0)), ceiling=ceiling, knee=0.76)
    post_lufs = measure_lufs(y)
    if abs(post_lufs - target_lufs) > 0.08:
        y = soft_limit(y * (10.0 ** ((target_lufs - post_lufs) / 20.0)), ceiling=ceiling, knee=0.78)
    write_wav(dst_wav, y)
    m = measure_metrics(y, is_loop=True)
    m["gainAppliedDb"] = round(gain_db, 2)
    m["samples"] = len(y)
    m["bpm"] = bpm
    m["bars"] = bars
    return m


# ---------------------------------------------------------------------------
# Unified Dual-Voice Announcer Bank Spec (Conservatory Titan + Arena Hype)
# ---------------------------------------------------------------------------

# (raw_filename, expected_total_spans, persona, display_name, [(span_idx, out_wav, phrase), ...])
ANNOUNCER_RAW_SPEC = [
    (
        "menus_titan_1_raw.wav",
        7,
        "titan",
        "Conservatory Titan (Enceladus-MA)",
        [
            (0, "vo_multiball_academy_titan.wav", "Multiball Academy!"),
        ],
    ),
    (
        "menus_titan_retake_raw.wav",
        6,
        "titan",
        "Conservatory Titan (Enceladus-MA)",
        [
            (1, "vo_select_table.wav", "Select Your Table!"),
            (2, "vo_table_flight_academy.wav", "Flight Academy!"),
            (3, "vo_game_over.wav", "Game Over!"),
        ],
    ),
    (
        "sig_titan_raw.wav",
        7,
        "titan",
        "Conservatory Titan (Enceladus-MA)",
        [
            (0, "vo_table_abyss_carnival.wav", "Abyss Carnival!"),
            (3, "vo_table_molten_sugar_kingdom.wav", "Molten Sugar Kingdom!"),
            (5, "vo_table_voltage_fang_festival.wav", "Voltage Fang Festival!"),
        ],
    ),
    (
        "menus_hype_1_raw.wav",
        4,
        "hype",
        "Arena Hype Master (Schedar-MA)",
        [
            (0, "vo_new_high_score.wav", "New High Score!"),
            (1, "vo_rank_up.wav", "Rank Up!"),
            (2, "vo_play_ball.wav", "Play Ball!"),
            (3, "vo_multiball_academy_hype.wav", "Multiball Academy!"),
        ],
    ),
]


def _resolve_announcer_raw(announcer_dir: Optional[Path], raw_name: str) -> Optional[Path]:
    """Locate raw TTS take inside `--announcer-dir` or sibling `announcer_signature/` directory."""
    if announcer_dir is None:
        return None
    for cand in (
        announcer_dir / raw_name,
        announcer_dir.parent / "announcer_signature" / raw_name,
    ):
        if cand.exists():
            return cand
    return None


def build_menu_announcer_voices(announcer_dir: Optional[Path]) -> Dict[str, dict]:
    """
    Slice & master all 11 Shared Menus announcer WAVs cleanly via `../tables/announcer_chain.py`
    from natural-register raw takes (`menus_titan_1_raw.wav`, `menus_titan_retake_raw.wav`,
    `sig_titan_raw.wav`, `menus_hype_1_raw.wav`), or read/verify existing `audio/vo_*.wav` files.
    """
    tables_dir = str(ROOT_DIR.parent / "tables")
    if tables_dir not in sys.path:
        sys.path.insert(0, tables_dir)
    import announcer_chain as ac  # type: ignore

    resolved = {raw_name: _resolve_announcer_raw(announcer_dir, raw_name) for raw_name, *_ in ANNOUNCER_RAW_SPEC}
    can_rebuild = all(p is not None for p in resolved.values())
    voice_info: Dict[str, dict] = {}
    if can_rebuild:
        print(f"\nMastering 11 unified dual-voice menu announcer WAVs via announcer_chain.py from {announcer_dir}...")
        for raw_name, expected_spans, persona, display_name, items in ANNOUNCER_RAW_SPEC:
            raw_path = resolved[raw_name]
            assert raw_path is not None
            mono, in_sr = ac.read_wav_mono(raw_path)
            spans = ac.slice_utterances(mono, in_sr, expected_count=expected_spans)
            if len(spans) != expected_spans:
                raise RuntimeError(f"{raw_name}: expected {expected_spans} utterances, detected {len(spans)}")
            for span_idx, out_fn, phrase in items:
                s0, s1 = spans[span_idx]
                stereo = ac.process_announcer_clip(mono[s0:s1], in_sr, persona)
                ac.write_wav_stereo_48k(AUDIO_DIR / out_fn, stereo, SR)
                met = measure_metrics(stereo, is_loop=False)
                voice_info[out_fn] = {
                    "phrase": phrase,
                    "persona": persona,
                    "displayName": display_name,
                    "source": raw_name,
                    "spanIndex": span_idx,
                    "metrics": met,
                }
                print(
                    f"  {out_fn:34s} dur={met['durSec']:5.3f}s pk={met['peak']:.3f} "
                    f"lufs={met['lufs']:6.2f} lead={met['leadMs']:4.1f}ms ({persona} <- {raw_name}[{span_idx}])"
                )
    else:
        print("\nVerifying existing 11 unified dual-voice menu announcer WAVs in audio/...")
        for raw_name, _, persona, display_name, items in ANNOUNCER_RAW_SPEC:
            for span_idx, out_fn, phrase in items:
                p = AUDIO_DIR / out_fn
                if not p.exists():
                    raise FileNotFoundError(
                        f"Missing {p}. Supply --announcer-dir containing {raw_name} to build announcer WAVs."
                    )
                x = read_wav(p)
                met = measure_metrics(x, is_loop=False)
                voice_info[out_fn] = {
                    "phrase": phrase,
                    "persona": persona,
                    "displayName": display_name,
                    "source": raw_name,
                    "spanIndex": span_idx,
                    "metrics": met,
                }
    return voice_info


# ---------------------------------------------------------------------------
# Main Build & Mastering Recipe for Every Menu Cue (v3.2 — Unified Dual Voices)
# ---------------------------------------------------------------------------

def build_all(
    raw_dir: Path,
    music_orig_dir: Optional[Path] = None,
    audition_dir: Optional[Path] = None,
    announcer_dir: Optional[Path] = None,
) -> None:
    if music_orig_dir is None:
        music_orig_dir = raw_dir.parent / "music_orig"

    cache: Dict[str, np.ndarray] = {}
    # Exact automatic provenance tracker: out_fname -> set of raw filenames read
    out_to_raw: Dict[str, Set[str]] = {}
    current_target: List[str] = [""]

    def begin(fname: str) -> None:
        current_target[0] = fname
        out_to_raw.setdefault(fname, set())

    def raw(name: str) -> np.ndarray:
        if current_target[0]:
            out_to_raw[current_target[0]].add(name)
        if name not in cache:
            p = raw_dir / name
            if not p.exists():
                raise FileNotFoundError(f"Missing raw AI take: {p}")
            cache[name] = read_wav(p)
        return cache[name]

    def cut(
        name: str,
        t0: float,
        t1: float,
        hp: float = 35.0,
        lp: Optional[float] = None,
        shelf_db: float = 0.0,
        shelf_hz: float = 5500.0,
        mid_hz: Optional[float] = None,
        mid_db: float = 0.0,
        mid_q: float = 1.2,
        fi_ms: float = 2.0,
        fo_ms: float = 35.0,
    ) -> np.ndarray:
        seg = slice_sec(raw(name), t0, t1)
        seg = fft_eq(seg, hp_hz=hp, lp_hz=lp, shelf_hz=shelf_hz, shelf_db=shelf_db, mid_hz=mid_hz, mid_db=mid_db, mid_q=mid_q)
        return env_shape(seg, fade_in_ms=fi_ms, fade_out_ms=fo_ms)

    def cut_rms(name: str, t0: float, t1: float, **kw) -> np.ndarray:
        return unit_rms(cut(name, t0, t1, **kw))

    # 1. Cut & calibrate the 2 seamless beat-locked 16-bar lyria-4 music loops at true BPM (110 & 120 BPM)
    print("Cutting & calibrating seamless 16-bar beat-locked lyria-4 conservatory music loops...")
    m_theme_src = music_orig_dir / "music_menu_theme_raw.wav"
    m_select_src = music_orig_dir / "music_table_select_raw.wav"
    if not m_theme_src.exists():
        m_theme_src = music_orig_dir / "music_menu_theme.wav"
    if not m_theme_src.exists():
        m_theme_src = AUDIO_DIR / "music_menu_theme.wav"
    if not m_select_src.exists():
        m_select_src = music_orig_dir / "music_table_select.wav"
    if not m_select_src.exists():
        m_select_src = AUDIO_DIR / "music_table_select.wav"

    m_theme_stats = cut_and_calibrate_music_loop(
        m_theme_src, AUDIO_DIR / "music_menu_theme.wav",
        t0_s=105.60, bpm=110.0, bars=16, target_lufs=-15.0, ceiling=0.89,
    )
    m_select_stats = cut_and_calibrate_music_loop(
        m_select_src, AUDIO_DIR / "music_table_select.wav",
        t0_s=72.70, bpm=120.0, bars=16, target_lufs=-14.5, ceiling=0.89,
    )
    print(f"  music_menu_theme.wav   -> {m_theme_stats}")
    print(f"  music_table_select.wav -> {m_select_stats}")

    file_metrics: Dict[str, dict] = {}
    fingerprints: Dict[str, np.ndarray] = {}

    def save_sfx(
        fname: str,
        x: np.ndarray,
        target_lufs: float,
        max_peak: float,
        max_dur_s: float,
        fade_in_ms: float = 1.4,
        fade_out_ms: float = 55.0,
        pre_ms: float = 1.8,
        onset_rel: float = 0.06,
        auto_trim: bool = True,
        stereo_delay_ms: float = 0.28,
        stereo_width: float = 1.15,
        exciter_amt: float = 0.0,
        hall_amt: float = 0.0,
        tail_power: float = 1.8,
    ) -> None:
        y = x.copy()
        if hall_amt > 0.0:
            y = conservatory_hall_glow(y, mix=hall_amt)
        if exciter_amt > 0.0:
            y = harmonic_air_exciter(y, amount=exciter_amt)
        y = ensure_stereo_dimension(y, delay_ms=stereo_delay_ms, width=stereo_width)
        y = trim_onset_and_tail(
            y,
            max_dur_s=max_dur_s,
            pre_ms=pre_ms,
            fade_in_ms=fade_in_ms,
            fade_out_ms=fade_out_ms,
            onset_rel=onset_rel,
            auto_trim_start=auto_trim,
            tail_power=tail_power,
        )
        y = normalize_lufs_with_headroom(y, target_lufs=target_lufs, max_peak=max_peak)
        write_wav(AUDIO_DIR / fname, y)
        met = measure_metrics(y, is_loop=False)
        file_metrics[fname] = met
        fingerprints[fname] = mel_fingerprint(y)
        flag = ""
        if met["tonePct"] > 90.0:
            flag += " [TONE!]"
        if met["hi5kPct"] < 1.0:
            flag += " [DULL!]"
        if met["leadMs"] > 12.0:
            flag += " [LATE!]"
        if met["endDb"] > -50.0:
            flag += f" [TAIL {met['endDb']}dB]"
        print(
            f"  {fname:34s} dur={met['durSec']:5.3f}s pk={met['peak']:.3f} "
            f"lufs={met['lufs']:6.2f} rms={met['rmsDb']:6.2f} lead={met['leadMs']:4.1f}ms "
            f"tone={met['tonePct']:4.1f}% hi5k={met['hi5kPct']:5.2f}% end={met['endDb']:5.1f}dB{flag}"
        )

    print("\nMastering menu SFX & loop WAVs (v3.1 — zero shared snippet, click-free loop, tracked provenance)...")

    # --- 1. sfx_title_intro.wav ---
    begin("sfx_title_intro.wav")
    title_orch = cut_rms("lyria_title_intro.wav", 0.16, 2.00, hp=40.0, shelf_db=3.5, shelf_hz=4500.0, fi_ms=3.0, fo_ms=280.0)
    n_lift = int(0.28 * SR)
    title_orch[:n_lift] *= (1.0 + 0.55 * np.cos(0.5 * np.pi * np.linspace(0.0, 1.0, n_lift))[:, None])
    title_bell = cut_rms("foley_velvet_page_glass.wav", 9.02, 9.60, hp=2000.0, lp=13500.0, fi_ms=5.0, fo_ms=175.0)
    title_spark = cut_rms("foley_crystal_chimes.wav", 9.48, 10.60, hp=2400.0, lp=14000.0, fi_ms=8.0, fo_ms=240.0)
    title_mix = mix_layers([
        (title_orch, 0.00, 0.0, 0.0),
        (title_bell, 0.34, -10.5, 0.18),
        (title_spark, 0.56, -11.0, -0.18),
    ])
    save_sfx(
        "sfx_title_intro.wav", title_mix,
        target_lufs=-16.0, max_peak=0.82, max_dur_s=1.65, fade_in_ms=3.0, fade_out_ms=300.0, pre_ms=1.5, onset_rel=0.06,
        exciter_amt=0.49, hall_amt=0.38,
    )

    # --- 2. sfx_focus_move (3 takes — crisp brass-sapphire micro-switch press+rebound + bright sapphire celesta glint) ---
    focus_specs = [
        ("sfx_focus_move.wav", 0.49, 0.56, 0.80, 0.85, 1.75, 1.90, 0.65, 0.79, -0.06),
        ("sfx_focus_move_2.wav", 1.45, 1.52, 3.37, 3.43, 2.33, 2.48, 1.89, 2.03, 0.05),
        ("sfx_focus_move_3.wav", 2.36, 2.43, 8.36, 8.43, 2.72, 2.87, 3.10, 3.24, -0.03),
    ]
    for fn, t0, t1, r0, r1, l0, l1, c0, c1, pn in focus_specs:
        begin(fn)
        tick = cut_rms("foley_micro_clicks.wav", t0, t1, hp=300.0, mid_hz=2800.0, mid_db=4.5, mid_q=1.1, shelf_db=3.8, shelf_hz=5000.0, fi_ms=1.0, fo_ms=22.0)
        reb = cut_rms("foley_micro_clicks.wav", r0, r1, hp=520.0, shelf_db=3.2, shelf_hz=5000.0, fi_ms=1.5, fo_ms=24.0)
        glint = cut_rms("lyria_ui_chimes.wav", l0, l1, hp=750.0, shelf_db=2.8, shelf_hz=5000.0, fi_ms=2.0, fo_ms=56.0)
        spark = cut_rms("foley_crystal_chimes.wav", c0, c1, hp=2400.0, fi_ms=2.0, fo_ms=48.0)
        mix = mix_layers([
            (tick, 0.00, 0.0, pn),
            (reb, 0.038, -5.2, -pn),
            (glint, 0.004, -7.2, -pn),
            (spark, 0.006, -10.5, pn),
        ])
        save_sfx(fn, mix, target_lufs=-22.5, max_peak=0.68, max_dur_s=0.115, fade_in_ms=1.0, fade_out_ms=40.0, pre_ms=1.4, exciter_amt=0.16, hall_amt=0.14)

    # --- 3. sfx_page_turn (3 takes — silky gilded-vellum slide, softened 12 ms velvet swell-in) ---
    page_specs = [
        ("sfx_page_turn.wav", 1.72, 2.02, 1.22, 1.38, 1.75, 2.06, 0.08, 260.0),
        ("sfx_page_turn_2.wav", 3.27, 3.58, 2.77, 2.93, 2.33, 2.64, -0.08, 280.0),
        ("sfx_page_turn_3.wav", 4.72, 5.02, 4.18, 4.38, 3.63, 3.94, 0.04, 420.0),
    ]
    for fn, s0, s1, c0, c1, l0, l1, pn, hp_cut in page_specs:
        begin(fn)
        slide = cut_rms("foley_page_slides_v2.wav", s0, s1, hp=hp_cut, lp=12000.0, shelf_db=2.0, shelf_hz=5200.0, fi_ms=12.0, fo_ms=80.0)
        tap = cut_rms("foley_velvet_page_glass.wav", c0, c1, hp=1600.0, fi_ms=3.0, fo_ms=40.0)
        harp = cut_rms("lyria_ui_chimes.wav", l0, l1, hp=600.0, fi_ms=8.0, fo_ms=125.0)
        mix = mix_layers([
            (slide, 0.00, 0.0, pn),
            (harp, 0.022, -7.5, -pn * 1.2),
            (tap, 0.095, -13.0, pn),
        ])
        save_sfx(fn, mix, target_lufs=-21.5, max_peak=0.70, max_dur_s=0.31, fade_in_ms=6.0, fade_out_ms=95.0, pre_ms=1.0, onset_rel=0.05, exciter_amt=0.14, hall_amt=0.14)

    # --- 4. sfx_table_switch (3 takes — glass-and-chrome carousel detent + celesta shimmer) ---
    ts_specs = [
        ("sfx_table_switch.wav", 1.24, 1.58, 2.71, 3.12, 0.64, 0.90),
        ("sfx_table_switch_2.wav", 2.83, 3.22, 3.63, 4.02, 1.88, 2.15),
        ("sfx_table_switch_3.wav", 4.60, 4.98, 4.54, 4.92, 3.10, 3.36),
    ]
    for fn, g0, g1, l0, l1, ch0, ch1 in ts_specs:
        begin(fn)
        car = cut_rms("foley_glass_carousel.wav", g0, g1, hp=105.0, shelf_db=2.0, shelf_hz=5000.0, fi_ms=2.0, fo_ms=65.0)
        cel = cut_rms("lyria_ui_chimes.wav", l0, l1, hp=320.0, fi_ms=4.0, fo_ms=130.0)
        spark = cut_rms("foley_crystal_chimes.wav", ch0, ch1, hp=2800.0, fi_ms=2.0, fo_ms=80.0)
        mix = mix_layers([
            (car, 0.00, 0.0, -0.08),
            (cel, 0.032, -5.5, 0.14),
            (spark, 0.042, -11.5, 0.22),
        ])
        save_sfx(fn, mix, target_lufs=-20.5, max_peak=0.76, max_dur_s=0.36, fade_in_ms=2.0, fade_out_ms=100.0, pre_ms=1.8, exciter_amt=0.15, hall_amt=0.12)

    # --- 5. sfx_button_confirm (3 takes — walnut-and-brass arcade button press + matching spring release!) ---
    btn_specs = [
        ("sfx_button_confirm.wav", 5.13, 5.24, 5.45, 5.56, 0.65, 0.85, 1.75, 1.96),
        ("sfx_button_confirm_2.wav", 6.87, 6.98, 7.39, 7.50, 1.89, 2.09, 2.33, 2.54),
        ("sfx_button_confirm_3.wav", 8.67, 8.78, 9.37, 9.48, 3.10, 3.30, 2.72, 2.93),
    ]
    for fn, b0, b1, r0, r1, c0, c1, l0, l1 in btn_specs:
        begin(fn)
        mech = cut_rms("foley_arcade_buttons.wav", b0, b1, hp=85.0, shelf_db=2.5, shelf_hz=5000.0, fi_ms=1.0, fo_ms=30.0)
        rel = cut_rms("foley_arcade_buttons.wav", r0, r1, hp=140.0, shelf_db=3.0, shelf_hz=5000.0, fi_ms=1.5, fo_ms=36.0)
        crys = cut_rms("foley_crystal_chimes.wav", c0, c1, hp=2400.0, fi_ms=2.0, fo_ms=65.0)
        cel = cut_rms("lyria_ui_chimes.wav", l0, l1, hp=380.0, fi_ms=3.0, fo_ms=78.0)
        mix = mix_layers([
            (mech, 0.00, 0.0, -0.04),
            (rel, 0.068, -4.2, 0.05),
            (cel, 0.010, -12.5, -0.14),
            (crys, 0.012, -14.5, 0.16),
        ])
        save_sfx(fn, mix, target_lufs=-21.0, max_peak=0.76, max_dur_s=0.20, fade_in_ms=1.2, fade_out_ms=60.0, pre_ms=1.5, exciter_amt=0.16, hall_amt=0.14)

    # --- 6. sfx_play_start.wav ---
    begin("sfx_play_start.wav")
    sol = cut_rms("foley_carousel_wood.wav", 10.23, 10.48, hp=45.0, fi_ms=1.0, fo_ms=65.0)
    launch_harp_brass = cut_rms("lyria_high_score.wav", 98.60, 100.38, hp=40.0, lp=13500.0, shelf_db=3.0, shelf_hz=4500.0, fi_ms=3.0, fo_ms=340.0)
    launch_spark = cut_rms("foley_crystal_chimes.wav", 9.48, 10.50, hp=2400.0, lp=14000.0, fi_ms=4.0, fo_ms=240.0)
    play_mix = mix_layers([
        (sol, 0.00, -1.5, 0.0),
        (launch_harp_brass, 0.014, 0.5, 0.0),
        (launch_spark, 0.08, -11.5, 0.18),
    ])
    save_sfx(
        "sfx_play_start.wav", play_mix,
        target_lufs=-15.5, max_peak=0.84, max_dur_s=1.44, fade_in_ms=1.5, fade_out_ms=340.0, pre_ms=1.5,
        exciter_amt=0.24, hall_amt=0.18,
    )

    # --- 7. sfx_back_close (3 takes — woody-brass release + matching spring settle + distinct descending chimes) ---
    back_specs = [
        ("sfx_back_close.wav", 4.86, 4.96, 5.44, 5.56, 4.46, 4.72, 12.35, 12.60),
        ("sfx_back_close_2.wav", 6.25, 6.34, 6.48, 6.58, 5.65, 5.91, 13.05, 13.30),
        ("sfx_back_close_3.wav", 7.17, 7.26, 7.41, 7.51, 6.45, 6.71, 15.05, 15.30),
    ]
    for fn, m0, m1, r0, r1, c0, c1, l0, l1 in back_specs:
        begin(fn)
        rel = cut_rms("foley_micro_clicks.wav", m0, m1, hp=95.0, shelf_db=2.8, shelf_hz=5000.0, fi_ms=1.0, fo_ms=30.0)
        settle = cut_rms("foley_micro_clicks.wav", r0, r1, hp=140.0, shelf_db=3.2, shelf_hz=5000.0, fi_ms=1.5, fo_ms=36.0)
        desc = cut_rms("foley_crystal_chimes.wav", c0, c1, hp=1400.0, fi_ms=3.0, fo_ms=72.0)
        warm = cut_rms("lyria_ui_chimes.wav", l0, l1, hp=220.0, fi_ms=4.0, fo_ms=85.0)
        mix = mix_layers([
            (rel, 0.00, 0.0, -0.06),
            (settle, 0.072, -4.5, -0.04),
            (warm, 0.012, -10.5, -0.12),
            (desc, 0.018, -12.5, 0.12),
        ])
        save_sfx(fn, mix, target_lufs=-21.5, max_peak=0.72, max_dur_s=0.22, fade_in_ms=1.2, fade_out_ms=68.0, pre_ms=1.5, exciter_amt=0.18, hall_amt=0.14)

    # --- 8. sfx_toggle_on (3 takes — brass cabinet rocker UP snap + spring-detent lock + emerald glint) ---
    ton_specs = [
        ("sfx_toggle_on.wav", 1.15, 1.27, 0.88, 0.96, 0.65, 0.85, 1.75, 1.94),
        ("sfx_toggle_on_2.wav", 4.10, 4.22, 2.26, 2.33, 1.89, 2.09, 2.33, 2.52),
        ("sfx_toggle_on_3.wav", 7.07, 7.19, 3.70, 3.78, 3.10, 3.30, 2.72, 2.91),
    ]
    for fn, t0, t1, a0, a1, c0, c1, l0, l1 in ton_specs:
        begin(fn)
        sw = cut_rms("foley_toggles_switches.wav", t0, t1, hp=85.0, shelf_db=2.5, shelf_hz=5000.0, fi_ms=1.0, fo_ms=30.0)
        seat = cut_rms("foley_arcade_buttons.wav", a0, a1, hp=220.0, shelf_db=3.0, shelf_hz=5000.0, fi_ms=1.2, fo_ms=30.0)
        cel = cut_rms("lyria_ui_chimes.wav", l0, l1, hp=450.0, fi_ms=2.0, fo_ms=65.0)
        ping = cut_rms("foley_crystal_chimes.wav", c0, c1, hp=2600.0, fi_ms=2.0, fo_ms=52.0)
        mix = mix_layers([
            (sw, 0.00, 0.0, 0.05),
            (seat, 0.052, -4.5, 0.08),
            (cel, 0.010, -12.5, 0.14),
            (ping, 0.010, -14.5, 0.18),
        ])
        save_sfx(fn, mix, target_lufs=-21.0, max_peak=0.76, max_dur_s=0.18, fade_in_ms=1.0, fade_out_ms=54.0, pre_ms=1.5, exciter_amt=0.16, hall_amt=0.12)

    # --- 9. sfx_toggle_off (3 takes — brass rocker DOWN clunk + hardwood cabinet stop + warm glass settle) ---
    toff_specs = [
        ("sfx_toggle_off.wav", 2.82, 2.95, 0.74, 0.84, 10.55, 10.76, 7.20, 7.38),
        ("sfx_toggle_off_2.wav", 5.63, 5.76, 2.14, 2.34, 11.43, 11.64, 7.79, 7.97),
        ("sfx_toggle_off_3.wav", 8.64, 8.77, 4.10, 4.22, 14.11, 14.32, 8.35, 8.53),
    ]
    for fn, t0, t1, w0, w1, l0, l1, c0, c1 in toff_specs:
        begin(fn)
        sw = cut_rms("foley_toggles_switches.wav", t0, t1, hp=85.0, shelf_db=3.2, shelf_hz=4800.0, fi_ms=1.0, fo_ms=34.0)
        wood = cut_rms("foley_carousel_wood.wav", w0, w1, hp=75.0, shelf_db=3.0, shelf_hz=4500.0, fi_ms=1.5, fo_ms=40.0)
        warm = cut_rms("lyria_ui_chimes.wav", l0, l1, hp=220.0, lp=4200.0, fi_ms=4.0, fo_ms=85.0)
        glass = cut_rms("foley_crystal_chimes.wav", c0, c1, hp=1800.0, fi_ms=2.0, fo_ms=55.0)
        mix = mix_layers([
            (sw, 0.00, 0.0, -0.05),
            (wood, 0.056, -4.0, -0.10),
            (warm, 0.012, -9.2, -0.12),
            (glass, 0.018, -12.5, 0.08),
        ])
        save_sfx(fn, mix, target_lufs=-21.5, max_peak=0.74, max_dur_s=0.20, fade_in_ms=1.0, fade_out_ms=62.0, pre_ms=1.5, exciter_amt=0.22, hall_amt=0.14)

    # --- 10. sfx_volume_step (3 takes — precision brass rotary detent + crystal bell chime) ---
    vol_specs = [
        ("sfx_volume_step.wav", 8.33, 8.50, 0.65, 0.85),
        ("sfx_volume_step_2.wav", 9.55, 9.72, 1.89, 2.09),
        ("sfx_volume_step_3.wav", 10.45, 10.65, 3.10, 3.30),
    ]
    for fn, d0, d1, c0, c1 in vol_specs:
        begin(fn)
        det = cut_rms("foley_detents_reels.wav", d0, d1, hp=120.0, fi_ms=1.0, fo_ms=35.0)
        bell = cut_rms("foley_crystal_chimes.wav", c0, c1, hp=600.0, fi_ms=2.0, fo_ms=60.0)
        mix = mix_layers([
            (det, 0.00, 0.0, -0.06),
            (bell, 0.004, -5.0, 0.06),
        ])
        save_sfx(fn, mix, target_lufs=-20.5, max_peak=0.74, max_dur_s=0.18, fade_in_ms=1.0, fade_out_ms=55.0, pre_ms=1.5, exciter_amt=0.10, hall_amt=0.10)

    # --- 11. sfx_disabled_bump (3 takes — double-damped mahogany bumper + felt rebound, ZERO shared page snippet!) ---
    bump_specs = [
        ("sfx_disabled_bump.wav", 5.52, 5.68, 2.04, 2.13, 3.37, 3.45, 0.00, 0.22),
        ("sfx_disabled_bump_2.wav", 6.95, 7.11, 0.74, 0.83, 2.36, 2.44, 6.52, 6.74),
        ("sfx_disabled_bump_3.wav", 8.69, 8.85, 4.10, 4.19, 0.49, 0.57, 10.10, 10.32),
    ]
    for fn, w0, w1, rb0, rb1, e0, e1, r0, r1 in bump_specs:
        begin(fn)
        thud = cut_rms("foley_carousel_wood.wav", w0, w1, hp=55.0, shelf_db=2.5, shelf_hz=4500.0, fi_ms=1.2, fo_ms=42.0)
        rebound = cut_rms("foley_carousel_wood.wav", rb0, rb1, hp=80.0, shelf_db=3.5, shelf_hz=4500.0, fi_ms=1.5, fo_ms=36.0)
        edge = cut_rms("foley_micro_clicks.wav", e0, e1, hp=2000.0, shelf_db=3.5, shelf_hz=4800.0, fi_ms=1.0, fo_ms=22.0)
        rhod = cut_rms("lyria_game_over_clean.wav", r0, r1, hp=140.0, lp=1800.0, fi_ms=4.0, fo_ms=85.0)
        mix = mix_layers([
            (thud, 0.00, 0.0, 0.0),
            (edge, 0.002, -4.5, 0.10),
            (rebound, 0.068, -4.0, -0.06),
            (edge, 0.070, -6.5, -0.10),
            (rhod, 0.008, -13.0, 0.0),
        ])
        save_sfx(fn, mix, target_lufs=-21.5, max_peak=0.70, max_dur_s=0.21, fade_in_ms=1.2, fade_out_ms=64.0, pre_ms=1.5, exciter_amt=0.22, hall_amt=0.14)

    # --- 12. sfx_warning_arm (2 takes — two-step brass safety-guard detent + notched amber conservatory chime) ---
    warn_specs = [
        ("sfx_warning_arm.wav", 1.05, 1.13, 2.23, 2.31, 4.46, 5.05, 5.34, 5.82),
        ("sfx_warning_arm_2.wav", 2.39, 2.47, 7.20, 7.28, 5.65, 6.24, 16.02, 16.50),
    ]
    for fn, d1a, d1b, d2a, d2b, c0, c1, l0, l1 in warn_specs:
        begin(fn)
        det1 = cut_rms("foley_detents_reels.wav", d1a, d1b, hp=220.0, shelf_db=2.5, shelf_hz=4800.0, fi_ms=1.0, fo_ms=26.0)
        det2 = cut_rms("foley_detents_reels.wav", d2a, d2b, hp=240.0, shelf_db=2.5, shelf_hz=4800.0, fi_ms=1.0, fo_ms=30.0)
        chime = cut_rms("foley_crystal_chimes.wav", c0, c1, hp=420.0, lp=11500.0, mid_hz=1700.0, mid_db=-4.5, mid_q=1.2, fi_ms=3.0, fo_ms=120.0)
        amber_pad = cut_rms("lyria_ui_chimes.wav", l0, l1, hp=220.0, lp=5500.0, fi_ms=6.0, fo_ms=140.0)
        mix = mix_layers([
            (det1, 0.00, 0.0, -0.10),
            (det2, 0.145, -1.5, 0.10),
            (chime, 0.008, -8.5, 0.10),
            (amber_pad, 0.015, -8.0, -0.06),
        ])
        save_sfx(fn, mix, target_lufs=-20.0, max_peak=0.76, max_dur_s=0.42, fade_in_ms=2.0, fade_out_ms=115.0, pre_ms=1.6, exciter_amt=0.34, hall_amt=0.24)

    # --- 13. sfx_reset_confirmed.wav ---
    begin("sfx_reset_confirmed.wav")
    vault = cut_rms("foley_carousel_wood.wav", 10.97, 11.26, hp=55.0, fi_ms=1.0, fo_ms=60.0)
    clear_vibe = cut_rms("lyria_ui_chimes.wav", 12.30, 13.15, hp=150.0, shelf_db=2.5, shelf_hz=4500.0, fi_ms=4.0, fo_ms=160.0)
    reset_bell = cut_rms("foley_velvet_page_glass.wav", 9.02, 9.48, hp=2000.0, lp=13500.0, fi_ms=5.0, fo_ms=150.0)
    reset_mix = mix_layers([
        (vault, 0.00, 0.0, -0.08),
        (clear_vibe, 0.025, -2.0, 0.08),
        (reset_bell, 0.045, -11.0, 0.18),
    ])
    save_sfx("sfx_reset_confirmed.wav", reset_mix, target_lufs=-19.5, max_peak=0.78, max_dur_s=0.68, fade_in_ms=1.5, fade_out_ms=165.0, pre_ms=1.8, exciter_amt=0.22, hall_amt=0.18)

    # --- 14. sfx_pause_open (2 takes — soft velvet glass-shutter hush + warm settling lounge chord, matched -22.0 LUFS!) ---
    po_specs = [
        ("sfx_pause_open.wav", 0.16, 0.52, 5.34, 5.95),
        ("sfx_pause_open_2.wav", 5.16, 5.50, 16.46, 17.12),
    ]
    for fn, v0, v1, l0, l1 in po_specs:
        begin(fn)
        v_hush = cut_rms("foley_shutter_wings.wav", v0, v1, hp=140.0, lp=7200.0, fi_ms=20.0, fo_ms=130.0)
        chord = cut_rms("lyria_ui_chimes.wav", l0, l1, hp=140.0, lp=8200.0, fi_ms=10.0, fo_ms=155.0)
        p_bell = cut_rms("foley_velvet_page_glass.wav", 9.02, 9.34, hp=2000.0, lp=13500.0, fi_ms=5.0, fo_ms=130.0)
        mix = mix_layers([
            (v_hush, 0.00, -1.0, -0.10),
            (chord, 0.008, -0.8, 0.06),
            (p_bell, 0.032, -13.0, 0.14),
        ])
        save_sfx(fn, mix, target_lufs=-22.0, max_peak=0.72, max_dur_s=0.44, fade_in_ms=5.0, fade_out_ms=135.0, pre_ms=1.8, exciter_amt=0.28, hall_amt=0.24)

    # --- 15. sfx_pause_resume (2 takes — crisp brass unlatch + airy velvet lift + ascending conservatory chimes!) ---
    pr_specs = [
        ("sfx_pause_resume.wav", 0.49, 0.58, 1.00, 1.44, 9.47, 10.12, 8.43, 8.95),
        ("sfx_pause_resume_2.wav", 1.45, 1.54, 2.66, 3.10, 9.95, 10.55, 8.90, 9.42),
    ]
    for fn, m0, m1, v0, v1, c0, c1, l0, l1 in pr_specs:
        begin(fn)
        snap = cut_rms("foley_micro_clicks.wav", m0, m1, hp=160.0, shelf_db=2.0, shelf_hz=5000.0, fi_ms=1.0, fo_ms=28.0)
        lift = cut_rms("foley_velvet_page_glass.wav", v0, v1, hp=260.0, lp=9200.0, fi_ms=14.0, fo_ms=120.0)
        asc = cut_rms("foley_crystal_chimes.wav", c0, c1, hp=600.0, lp=13000.0, fi_ms=2.0, fo_ms=115.0)
        cel = cut_rms("lyria_ui_chimes.wav", l0, l1, hp=260.0, fi_ms=4.0, fo_ms=125.0)
        mix = mix_layers([
            (snap, 0.00, 0.0, -0.06),
            (lift, 0.012, -2.8, 0.10),
            (asc, 0.010, -7.2, 0.12),
            (cel, 0.020, -7.8, -0.10),
        ])
        save_sfx(fn, mix, target_lufs=-21.5, max_peak=0.74, max_dur_s=0.40, fade_in_ms=1.5, fade_out_ms=115.0, pre_ms=1.5, exciter_amt=0.28, hall_amt=0.22)

    # --- 16. sfx_initials_step (3 takes — tightened to 0.120 s for crisp 0.085 s rapid high-score stepping!) ---
    init_specs = [
        ("sfx_initials_step.wav", 1.20, 1.33, 1.75, 1.92, -0.05),
        ("sfx_initials_step_2.wav", 2.22, 2.35, 2.33, 2.50, 0.05),
        ("sfx_initials_step_3.wav", 3.43, 3.56, 2.72, 2.89, 0.00),
    ]
    for fn, t0, t1, l0, l1, pn in init_specs:
        begin(fn)
        flap = cut_rms("foley_detents_reels.wav", t0, t1, hp=120.0, fi_ms=1.0, fo_ms=24.0)
        glint = cut_rms("lyria_ui_chimes.wav", l0, l1, hp=700.0, fi_ms=2.0, fo_ms=52.0)
        mix = mix_layers([
            (flap, 0.00, 0.0, pn),
            (glint, 0.004, -10.0, -pn),
        ])
        save_sfx(fn, mix, target_lufs=-22.5, max_peak=0.70, max_dur_s=0.120, fade_in_ms=1.0, fade_out_ms=40.0, pre_ms=1.4, exciter_amt=0.10, hall_amt=0.08)

    # --- 17. sfx_initials_lock.wav ---
    begin("sfx_initials_lock.wav")
    stamp = cut_rms("foley_detents_reels.wav", 4.69, 4.92, hp=85.0, fi_ms=1.0, fo_ms=45.0)
    triad = cut_rms("lyria_rank_up.wav", 35.22, 36.45, hp=140.0, shelf_db=3.0, shelf_hz=4500.0, fi_ms=4.0, fo_ms=210.0)
    lock_bell = cut_rms("foley_velvet_page_glass.wav", 9.02, 9.60, hp=2000.0, lp=13500.0, fi_ms=5.0, fo_ms=175.0)
    lock_mix = mix_layers([
        (stamp, 0.00, 0.0, 0.0),
        (triad, 0.012, 0.5, 0.0),
        (lock_bell, 0.025, -9.0, 0.18),
    ])
    save_sfx("sfx_initials_lock.wav", lock_mix, target_lufs=-17.5, max_peak=0.80, max_dur_s=0.95, fade_in_ms=1.5, fade_out_ms=210.0, pre_ms=1.5, exciter_amt=0.20, hall_amt=0.16)

    # --- 18. sfx_new_high_score.wav ---
    begin("sfx_new_high_score.wav")
    hs_brass = cut_rms("lyria_high_score.wav", 111.55, 114.20, hp=40.0, shelf_db=3.5, shelf_hz=4500.0, fi_ms=3.0, fo_ms=280.0)
    hs_spark = cut_rms("foley_crystal_chimes.wav", 9.48, 10.65, hp=2400.0, lp=14000.0, fi_ms=4.0, fo_ms=220.0)
    hs_bell = cut_rms("foley_velvet_page_glass.wav", 9.02, 9.60, hp=2000.0, lp=13500.0, fi_ms=5.0, fo_ms=175.0)
    hs_mix = mix_layers([
        (hs_brass, 0.00, 0.0, 0.0),
        (hs_spark, 0.10, -10.5, 0.22),
        (hs_bell, 0.68, -10.5, -0.20),
    ])
    save_sfx(
        "sfx_new_high_score.wav", hs_mix,
        target_lufs=-15.0, max_peak=0.84, max_dur_s=1.85, fade_in_ms=3.0, fade_out_ms=280.0, pre_ms=2.0, onset_rel=0.05,
        exciter_amt=0.22, hall_amt=0.16,
    )

    # --- 19. sfx_rank_up.wav ---
    begin("sfx_rank_up.wav")
    ru_harp = cut_rms("lyria_rank_up.wav", 4.48, 6.22, hp=55.0, lp=14000.0, shelf_db=3.0, shelf_hz=4500.0, fi_ms=3.5, fo_ms=280.0)
    ru_horns = cut_rms("lyria_rank_up.wav", 20.66, 22.35, hp=45.0, lp=12500.0, fi_ms=10.0, fo_ms=300.0)
    ru_spark1 = cut_rms("foley_crystal_chimes.wav", 1.89, 2.60, hp=2400.0, lp=14000.0, fi_ms=4.0, fo_ms=160.0)
    ru_spark2 = cut_rms("foley_crystal_chimes.wav", 3.10, 3.85, hp=2400.0, lp=14000.0, fi_ms=4.0, fo_ms=180.0)
    ru_mix = mix_layers([
        (ru_harp, 0.00, 0.0, 0.0),
        (ru_horns, 0.14, -2.0, 0.0),
        (ru_spark1, 0.28, -11.5, -0.22),
        (ru_spark2, 0.62, -11.0, 0.22),
    ])
    save_sfx(
        "sfx_rank_up.wav", ru_mix,
        target_lufs=-15.5, max_peak=0.82, max_dur_s=1.55, fade_in_ms=3.5, fade_out_ms=280.0, pre_ms=1.8, onset_rel=0.05,
        exciter_amt=0.30, hall_amt=0.22,
    )

    # --- 20. sfx_game_over_curtain.wav ---
    begin("sfx_game_over_curtain.wav")
    go_cadence = cut_rms("lyria_game_over_clean.wav", 35.12, 37.65, hp=40.0, shelf_db=3.2, shelf_hz=4200.0, fi_ms=3.5, fo_ms=340.0)
    go_v1 = cut_rms("foley_shutter_wings.wav", 0.16, 0.52, hp=140.0, lp=7500.0, fi_ms=14.0, fo_ms=120.0)
    go_v2 = cut_rms("foley_shutter_wings.wav", 5.16, 5.50, hp=140.0, lp=7500.0, fi_ms=14.0, fo_ms=120.0)
    go_bell = cut_rms("foley_velvet_page_glass.wav", 9.02, 9.60, hp=2000.0, lp=13500.0, fi_ms=5.0, fo_ms=175.0)
    go_mix = mix_layers([
        (go_cadence, 0.00, 0.0, 0.0),
        (go_v1, 0.00, -2.5, -0.14),
        (go_v2, 0.42, -3.8, 0.14),
        (go_v1, 0.84, -5.5, -0.12),
        (go_bell, 0.30, -12.0, 0.14),
    ])
    save_sfx(
        "sfx_game_over_curtain.wav", go_mix,
        target_lufs=-17.5, max_peak=0.78, max_dur_s=1.65, fade_in_ms=3.5, fade_out_ms=340.0, pre_ms=2.0, onset_rel=0.05,
        exciter_amt=0.52, hall_amt=0.35,
    )

    # --- 21. sfx_error_alert (2 takes — warm wood-marimba & damped-brass two-tone alert) ---
    err_specs = [
        ("sfx_error_alert.wav", 2.07, 2.66, 5.52, 5.66, 2.36, 2.44, 0.49, 0.57),
        ("sfx_error_alert_2.wav", 3.88, 4.46, 6.95, 7.09, 1.45, 1.53, 3.37, 3.45),
    ]
    for fn, e0, e1, w0, w1, m1a, m1b, m2a, m2b in err_specs:
        begin(fn)
        mar = cut_rms("foley_error_alert.wav", e0, e1, hp=70.0, fi_ms=2.0, fo_ms=115.0)
        wood = cut_rms("foley_carousel_wood.wav", w0, w1, hp=75.0, fi_ms=1.0, fo_ms=40.0)
        atk1 = cut_rms("foley_micro_clicks.wav", m1a, m1b, hp=1800.0, fi_ms=1.0, fo_ms=24.0)
        atk2 = cut_rms("foley_micro_clicks.wav", m2a, m2b, hp=1800.0, fi_ms=1.0, fo_ms=24.0)
        mix = mix_layers([
            (mar, 0.00, 0.0, 0.0),
            (wood, 0.00, -5.0, -0.08),
            (wood, 0.155, -6.0, 0.08),
            (atk1, 0.002, -6.0, -0.14),
            (atk2, 0.155, -7.0, 0.14),
        ])
        save_sfx(fn, mix, target_lufs=-20.0, max_peak=0.76, max_dur_s=0.46, fade_in_ms=1.5, fade_out_ms=115.0, pre_ms=1.8, exciter_amt=0.26, hall_amt=0.20)

    # --- 22. sfx_transition_curtain (2 takes — DISTINCT plush velvet veil & conservatory harp glide, ZERO shutter_wings!) ---
    curt_specs = [
        ("sfx_transition_curtain.wav", 4.08, 4.78, 18.50, 19.22, 0.02, 0.48),
        ("sfx_transition_curtain_2.wav", 5.82, 6.52, 21.70, 22.42, 7.36, 7.92),
    ]
    for idx_c, (fn, v0, v1, l0, l1, a0, a1) in enumerate(curt_specs):
        begin(fn)
        drape = cut_rms("foley_velvet_page_glass.wav", v0, v1, hp=110.0, lp=6800.0, mid_hz=900.0, mid_db=2.5, mid_q=0.9, fi_ms=18.0, fo_ms=155.0)
        harp = cut_rms("lyria_ui_chimes.wav", l0, l1, hp=180.0, lp=10500.0, fi_ms=12.0, fo_ms=190.0)
        if idx_c == 0:
            air = cut_rms("foley_page_slides_v2.wav", a0, a1, hp=220.0, lp=5800.0, fi_ms=20.0, fo_ms=140.0)
        else:
            air = cut_rms("foley_velvet_page_glass.wav", a0, a1, hp=220.0, lp=6200.0, fi_ms=20.0, fo_ms=140.0)
        mix = mix_layers([
            (drape, 0.00, 0.0, -0.10),
            (air, 0.015, -3.5, 0.12),
            (harp, 0.020, -2.5, 0.04),
        ])
        save_sfx(fn, mix, target_lufs=-21.0, max_peak=0.74, max_dur_s=0.58, fade_in_ms=6.0, fade_out_ms=175.0, pre_ms=2.0, onset_rel=0.05, exciter_amt=0.22, hall_amt=0.24)

    # --- 23. sfx_transition_wings_close (2 takes — heavy mechanical twin brass shutter wings + magnetic latch!) ---
    wc_specs = [
        ("sfx_transition_wings_close.wav", 0.26, 0.94, 5.13, 5.24, True),
        ("sfx_transition_wings_close_2.wav", 5.24, 5.94, 6.87, 6.98, False),
    ]
    for fn, s0, s1, l0, l1, do_trim in wc_specs:
        begin(fn)
        sh = cut_rms("foley_shutter_wings.wav", s0, s1, hp=70.0, lp=9200.0, fi_ms=3.5, fo_ms=160.0)
        if not do_trim:
            n_g = min(len(sh), int(0.28 * SR))
            sh[:n_g] *= (1.0 + 0.9 * np.cos(0.5 * np.pi * np.linspace(0.0, 1.0, n_g))[:, None])
        latch = cut_rms("foley_arcade_buttons.wav", l0, l1, hp=120.0, lp=10500.0, fi_ms=1.0, fo_ms=40.0)
        mix = mix_layers([
            (sh, 0.00, 0.0, 0.0),
            (latch, 0.34, -3.5, 0.0),
        ])
        save_sfx(fn, mix, target_lufs=-21.0, max_peak=0.82, max_dur_s=0.58, fade_in_ms=3.0, fade_out_ms=170.0, pre_ms=2.0, onset_rel=0.06, auto_trim=do_trim, exciter_amt=0.16, hall_amt=0.15, tail_power=2.2)

    # --- 24. sfx_transition_wings_open (2 takes — silky warm brass latch release & airy twin wings opening) ---
    wo_specs = [
        ("sfx_transition_wings_open.wav", 2.71, 3.44, 8.43, 8.95, 9.00, 9.48),
        ("sfx_transition_wings_open_2.wav", 8.15, 8.88, 8.90, 9.42, 0.65, 1.10),
    ]
    for fn, s0, s1, l0, l1, c0, c1 in wo_specs:
        begin(fn)
        sh = cut_rms("foley_shutter_wings.wav", s0, s1, hp=80.0, lp=8200.0, mid_hz=4200.0, mid_db=-3.0, mid_q=1.1, fi_ms=4.0, fo_ms=155.0)
        cel = cut_rms("lyria_ui_chimes.wav", l0, l1, hp=260.0, lp=9000.0, fi_ms=8.0, fo_ms=165.0)
        src_ch = "foley_velvet_page_glass.wav" if c0 > 8.0 else "foley_crystal_chimes.wav"
        bloom = cut_rms(src_ch, c0, c1, hp=2200.0, lp=11500.0, fi_ms=6.0, fo_ms=140.0)
        mix = mix_layers([
            (sh, 0.00, 0.0, 0.0),
            (cel, 0.025, -6.5, 0.08),
            (bloom, 0.045, -13.0, -0.08),
        ])
        save_sfx(fn, mix, target_lufs=-21.0, max_peak=0.74, max_dur_s=0.56, fade_in_ms=3.5, fade_out_ms=160.0, pre_ms=2.0, onset_rel=0.06, exciter_amt=0.08, hall_amt=0.14)

    # --- 25. sfx_loading_spin.wav (100% click-free continuous chrome-orbit glide from clean 5.55-9.85 s window!) ---
    begin("sfx_loading_spin.wav")
    spin_src = cut(
        "foley_chrome_pinball_spin.wav", 5.55, 9.85,
        hp=105.0, lp=4800.0, mid_hz=3200.0, mid_db=-3.5, mid_q=1.1, fi_ms=20.0, fo_ms=20.0,
    )
    # Gentle smooth harmonic satin sheen keeps hi5k cleanly > 1.5% without clicks or glass clinks
    spin_src = harmonic_air_exciter(spin_src, amount=0.38, drive=2.0, hp_src=750.0, hp_out=5200.0, lp_out=10800.0)
    spin_loop = make_silky_seamless_loop(spin_src, loop_dur_s=2.00, xfade_s=0.56)
    k_edge = 2400
    m_lp = spin_loop.mean(axis=1)
    r_s = float(np.sqrt(np.mean(m_lp[:k_edge] ** 2))) + 1e-9
    r_e = float(np.sqrt(np.mean(m_lp[-k_edge:] ** 2))) + 1e-9
    if abs(20.0 * math.log10(r_s / r_e)) > 0.20:
        ramp_bal = np.linspace(math.sqrt(r_e / r_s), math.sqrt(r_s / r_e), len(spin_loop))[:, None]
        spin_loop *= ramp_bal
        end_avg = 0.5 * (spin_loop[0] + spin_loop[-1])
        w_g = np.linspace(1.0, 0.0, 128)[:, None]
        spin_loop[:128] = spin_loop[:128] * (1.0 - w_g) + end_avg * w_g
        spin_loop[-128:] = spin_loop[-128:] * (1.0 - w_g[::-1]) + end_avg * w_g[::-1]
    spin_loop = ensure_stereo_dimension(spin_loop, delay_ms=0.50, width=1.35, tilt_db=0.8)
    t_orb = np.linspace(0.0, 2.0 * np.pi, len(spin_loop), endpoint=False)
    spin_loop[:, 0] *= 1.0 + 0.14 * np.sin(t_orb)
    spin_loop[:, 1] *= 1.0 - 0.14 * np.sin(t_orb)
    # Pure linear LUFS scaling (ZERO hard/soft limiting distortion!)
    cur_spin_lufs = measure_lufs(spin_loop)
    spin_loop = spin_loop * (10.0 ** ((-25.5 - cur_spin_lufs) / 20.0))
    assert float(np.max(np.abs(spin_loop))) < 0.55, f"loading_spin peak unexpectedly high: {float(np.max(np.abs(spin_loop)))}"
    write_wav(AUDIO_DIR / "sfx_loading_spin.wav", spin_loop)
    spin_met = measure_metrics(spin_loop, is_loop=True)
    file_metrics["sfx_loading_spin.wav"] = spin_met
    print(
        f"  {'sfx_loading_spin.wav':34s} dur={spin_met['durSec']:5.3f}s pk={spin_met['peak']:.3f} "
        f"lufs={spin_met['lufs']:6.2f} seam={spin_met['seam50msDb']:.4f}dB jump={spin_met['seamJump']:.5f} "
        f"maxDiff={spin_met['maxDiff']:.5f}@{spin_met['maxDiffSec']:.2f}s d2={spin_met['maxDiff2']:.5f} "
        f"tone={spin_met['tonePct']:4.1f}% hi5k={spin_met['hi5kPct']:5.2f}%"
    )
    if spin_met["maxDiff"] / max(spin_met["peak"], 1e-9) > 0.45 or spin_met["maxDiff2"] / max(spin_met["peak"], 1e-9) > 0.45:
        raise RuntimeError(f"sfx_loading_spin.wav has impulse click: {spin_met}")

    # --- 26. Unified Dual-Voice Announcer Bank (11 WAVs via tools/art/tables/announcer_chain.py) ---
    voice_info = build_menu_announcer_voices(announcer_dir)
    for vfn, vdata in voice_info.items():
        file_metrics[vfn] = vdata["metrics"]

    # -----------------------------------------------------------------------
    # Write complete `audio/audio.json` (100% compatible with ui.json + v2 engine)
    # -----------------------------------------------------------------------
    def voice_entry(
        id_name: str,
        takes: List[str],
        triggers: List[str],
        line: str,
        voice_label: str,
        persona: str,
        gain: float = 0.88,
        priority: int = 72,
        duck_music: Optional[dict] = None,
        cooldown_sec: float = 0.8,
        queue_if_blocked: bool = False,
        max_queue_wait_sec: Optional[float] = None,
        replace_category: Optional[str] = None,
        only_if_table_has_no_own_game_over_voice: bool = False,
    ) -> dict:
        m0 = file_metrics[takes[0]]
        entry: dict = {
            "id": id_name,
            "file": takes[0],
            "line": line,
            "persona": persona,
            "voice": voice_label,
            "model": "gemini-3.8-flash-tts",
            "format": "48kHz 16-bit stereo WAV",
            "sampleRateHz": SR,
            "channels": 2,
            "durationSec": m0["durSec"],
            "measuredLufs": m0["lufs"],
            "gain": gain,
            "pan": 0.0,
            "priority": priority,
            "cooldownSec": cooldown_sec,
            "triggers": triggers,
        }
        if len(takes) > 1:
            entry["takes"] = takes
        if queue_if_blocked:
            entry["queueIfBlocked"] = True
        if max_queue_wait_sec is not None:
            entry["maxQueueWaitSec"] = max_queue_wait_sec
        if replace_category is not None:
            entry["replaceCategory"] = replace_category
        if only_if_table_has_no_own_game_over_voice:
            entry["onlyIfTableHasNoOwnGameOverVoice"] = True
        if duck_music is not None:
            entry["duckMusic"] = duck_music
        return entry

    def sfx_entry(
        id_name: str,
        takes: List[str],
        triggers: List[str],
        description: str,
        gain: float = 0.80,
        pitch_jitter: float = 0.0,
        pan: float = 0.0,
        priority: int = 3,
        duck_music: Optional[dict] = None,
        min_interval_sec: Optional[float] = None,
        max_concurrent: Optional[int] = None,
        steal_fade_sec: Optional[float] = None,
        source_model: str = "gemini-omni-1.2-flash",
    ) -> dict:
        m0 = file_metrics[takes[0]]
        entry: dict = {
            "id": id_name,
            "file": takes[0],
            "format": "48kHz 16-bit stereo WAV",
            "sampleRateHz": SR,
            "channels": 2,
            "durationSec": m0["durSec"],
            "approxLufs": m0["lufs"],
            "gain": gain,
            "pan": pan,
            "priority": priority,
            "triggers": triggers,
            "description": description,
            "source": source_model,
        }
        if len(takes) > 1:
            entry["takes"] = takes
        if pitch_jitter > 0:
            entry["pitchJitter"] = pitch_jitter
        if duck_music is not None:
            entry["duckMusic"] = duck_music
        if min_interval_sec is not None:
            entry["minIntervalSec"] = min_interval_sec
        if max_concurrent is not None:
            entry["maxConcurrent"] = max_concurrent
        if steal_fade_sec is not None:
            entry["stealOldestFadeSec"] = steal_fade_sec
        return entry

    audio_manifest = {
        "schemaVersion": "2.0",
        "scope": "shared_menus_and_interface",
        "provenanceNote": (
            "Luxury Arcade Conservatory menu music (lyria-4), tactile foley + conservatory ensemble SFX "
            "(gemini-omni-1.2-flash & lyria-4), and unified dual-voice announcer callouts "
            "(gemini-3.8-flash-tts via ../tables/announcer_chain.py, 48 kHz 16-bit stereo WAV), made for "
            "this game. AI-made with Google models, not recorded with a microphone. Zero audio files "
            "shared with any table or the classic game."
        ),
        "sampleRateHz": SR,
        "bitDepth": 16,
        "channels": 2,
        "mix": {
            "crossfade": 0.45,
            "musicGain": 0.72,
            "sfxHeadroomDb": -1.5,
            "maxVoices": 24,
            "quickRepeatDefault": {
                "minIntervalSec": 0.045,
                "maxConcurrent": 2,
                "stealOldestFadeSec": 0.025,
            },
            "mutePolicy": {
                "soundBusMuteRampSec": 0.03,
                "musicBusMuteRampSec": 0.03,
                "stopActiveSfxOnMute": True,
                "volumeZeroMutesImmediately": True,
                "musicUnmuteResumeBehavior": "fade_in_30ms_without_click",
            },
            "voicePolicy": {
                "priorityScale": [0, 100],
                "priorityScaleRef": "show_overlap_policy.json#channels.audio.voicePriorityScale",
                "singleChannelExclusive": True,
                "strictlyHigherPriorityInterrupts": True,
                "equalOrLowerPriorityDuringActive": "drop",
                "interruptFadeSec": 0.04,
                "muteWithSoundBus": True,
                "engineNote": "Real engine rule: a new voice line interrupts an active voice ONLY when its priority is strictly higher (new > current); equal or lower priority lines are dropped.",
            },
        },
        "music": [
            {
                "id": "menu_theme_main",
                "file": "music_menu_theme.wav",
                "format": "48kHz 16-bit stereo WAV",
                "sampleRateHz": SR,
                "channels": 2,
                "bpm": 110,
                "key": "F Major / D Minor7",
                "loop": True,
                "loopStartSec": 0.0,
                "loopEndSec": m_theme_stats["durSec"],
                "loopStartSample": 0,
                "loopEndSample": m_theme_stats["samples"],
                "durationSec": m_theme_stats["durSec"],
                "approxLufs": m_theme_stats["lufs"],
                "gain": 0.74,
                "seamStep50msDb": m_theme_stats["seam50msDb"],
                "triggers": [
                    "title_screen",
                    "high_scores",
                    "how_to_play",
                    "settings",
                    "about",
                    "pause_menu_quiet",
                ],
                "description": (
                    "Lush Neon Arcade Conservatory lounge theme — warm Rhodes, sparkling "
                    "celesta arpeggios, smooth brass horn stabs, inviting 110 BPM pocket groove"
                ),
                "model": "lyria-4",
            },
            {
                "id": "menu_theme_table_select",
                "file": "music_table_select.wav",
                "format": "48kHz 16-bit stereo WAV",
                "sampleRateHz": SR,
                "channels": 2,
                "bpm": 120,
                "key": "G Major / E Minor9",
                "loop": True,
                "loopStartSec": 0.0,
                "loopEndSec": m_select_stats["durSec"],
                "loopStartSample": 0,
                "loopEndSample": m_select_stats["samples"],
                "durationSec": m_select_stats["durSec"],
                "approxLufs": m_select_stats["lufs"],
                "gain": 0.72,
                "seamStep50msDb": m_select_stats["seam50msDb"],
                "triggers": [
                    "table_select",
                    "initials_entry",
                ],
                "description": (
                    "Upbeat Arcade Hall Showcase groove — glossy chrome synth leads, "
                    "shimmering glass bells, crisp upbeat 120 BPM rhythm for browsing Flight Academy, "
                    "Abyss Carnival, Molten Sugar Kingdom, and Voltage Fang Festival"
                ),
                "model": "lyria-4",
            },
        ],
        "sfx": [
            sfx_entry(
                "title_intro", ["sfx_title_intro.wav"],
                ["title_intro_reveal", "app_launch_fanfare"],
                "Shimmering concert harp sweep & warm Fmaj9 conservatory celesta/brass title reveal",
                gain=0.86, pan=0.0, priority=5,
                duck_music={"db": -6.0, "attack": 0.05, "release": 0.65},
                source_model="lyria-4 + gemini-omni-1.2-flash",
            ),
            sfx_entry(
                "focus_move", ["sfx_focus_move.wav", "sfx_focus_move_2.wav", "sfx_focus_move_3.wav"],
                ["menu_focus_move", "list_navigate", "tab_focus_move"],
                "Crisp feather-touch machined brass & sapphire crystal micro-switch focus ticks with warm tactile presence (3 takes)",
                gain=0.78, pitch_jitter=0.025, pan=0.0, priority=2,
                min_interval_sec=0.045, max_concurrent=2, steal_fade_sec=0.020,
                source_model="gemini-omni-1.2-flash + lyria-4",
            ),
            sfx_entry(
                "page_turn", ["sfx_page_turn.wav", "sfx_page_turn_2.wav", "sfx_page_turn_3.wav"],
                ["how_to_page_turn", "about_tab_switch", "licence_page_turn", "high_scores_table_tab"],
                "Silky gilded-vellum slide across brushed brass with soft conservatory harp whisper (3 takes)",
                gain=0.78, pitch_jitter=0.02, pan=0.0, priority=3,
                min_interval_sec=0.080, max_concurrent=2, steal_fade_sec=0.025,
                source_model="gemini-omni-1.2-flash + lyria-4",
            ),
            sfx_entry(
                "table_switch", ["sfx_table_switch.wav", "sfx_table_switch_2.wav", "sfx_table_switch_3.wav"],
                ["table_select_next", "table_select_prev"],
                "Tactile glass-and-chrome showcase carousel slide into brass indexing detent + celesta shimmer (3 takes)",
                gain=0.82, pitch_jitter=0.02, pan=0.0, priority=4,
                min_interval_sec=0.100, max_concurrent=2, steal_fade_sec=0.030,
                source_model="gemini-omni-1.2-flash + lyria-4",
            ),
            sfx_entry(
                "button_confirm", ["sfx_button_confirm.wav", "sfx_button_confirm_2.wav", "sfx_button_confirm_3.wav"],
                ["menu_open_screen", "button_activate", "dialog_ok"],
                "Walnut-and-brass arcade push-button snap with subtle sapphire crystal sheen (3 takes)",
                gain=0.82, pitch_jitter=0.02, pan=0.0, priority=4,
                min_interval_sec=0.060, max_concurrent=2, steal_fade_sec=0.020,
                source_model="gemini-omni-1.2-flash + lyria-4",
            ),
            sfx_entry(
                "play_start", ["sfx_play_start.wav"],
                ["menu_play_start", "menu_continue_start", "table_launch_enter", "game_over_play_again"],
                "Heavy pinball cabinet solenoid start kick straight into exhilarating harp & conservatory brass launch fanfare",
                gain=0.88, pan=0.0, priority=6,
                duck_music={"db": -7.5, "attack": 0.04, "release": 0.55},
                source_model="gemini-omni-1.2-flash + lyria-4",
            ),
            sfx_entry(
                "back_close", ["sfx_back_close.wav", "sfx_back_close_2.wav", "sfx_back_close_3.wav"],
                ["menu_back", "dialog_close", "about_close", "touch_guide_dismiss"],
                "Cushioned woody-brass mechanical release click with gentle descending conservatory glass tail (3 takes)",
                gain=0.80, pitch_jitter=0.02, pan=-0.06, priority=3,
                min_interval_sec=0.060, max_concurrent=2, steal_fade_sec=0.020,
                source_model="gemini-omni-1.2-flash + lyria-4",
            ),
            sfx_entry(
                "toggle_on", ["sfx_toggle_on.wav", "sfx_toggle_on_2.wav", "sfx_toggle_on_3.wav"],
                ["setting_toggle_on", "sfx_menu_toggle_on"],
                "Heavy machined-brass arcade cabinet rocker switch UP snap with subtle emerald crystal glint (3 takes)",
                gain=0.80, pitch_jitter=0.02, pan=0.08, priority=3,
                min_interval_sec=0.060, max_concurrent=1, steal_fade_sec=0.020,
                source_model="gemini-omni-1.2-flash + lyria-4",
            ),
            sfx_entry(
                "toggle_off", ["sfx_toggle_off.wav", "sfx_toggle_off_2.wav", "sfx_toggle_off_3.wav"],
                ["setting_toggle_off", "sfx_menu_toggle_off"],
                "Cushioned brass-and-hardwood cabinet rocker switch DOWN clunk with warm glass settle (3 takes)",
                gain=0.80, pitch_jitter=0.02, pan=-0.08, priority=3,
                min_interval_sec=0.060, max_concurrent=1, steal_fade_sec=0.020,
                source_model="gemini-omni-1.2-flash + lyria-4",
            ),
            sfx_entry(
                "volume_step", ["sfx_volume_step.wav", "sfx_volume_step_2.wav", "sfx_volume_step_3.wav"],
                ["setting_volume_step", "sfx_menu_slider_tick"],
                "Precision knurled brass rotary detent tick paired with clean calibrated crystal bell chime (3 takes)",
                gain=0.80, pitch_jitter=0.015, pan=0.0, priority=3,
                min_interval_sec=0.055, max_concurrent=2, steal_fade_sec=0.020,
                source_model="gemini-omni-1.2-flash",
            ),
            sfx_entry(
                "disabled_bump", ["sfx_disabled_bump.wav", "sfx_disabled_bump_2.wav", "sfx_disabled_bump_3.wav"],
                ["button_disabled_tap", "range_limit_bump"],
                "Polite muted solid mahogany-and-felt cabinet bumper thud with warm damped console resonance (3 takes)",
                gain=0.78, pitch_jitter=0.025, pan=0.0, priority=2,
                min_interval_sec=0.100, max_concurrent=1, steal_fade_sec=0.020,
                source_model="gemini-omni-1.2-flash + lyria-4",
            ),
            sfx_entry(
                "warning_arm", ["sfx_warning_arm.wav", "sfx_warning_arm_2.wav"],
                ["confirm_reset_arm", "confirm_new_game_arm", "confirm_leave_arm"],
                "Delicate brass safety-arm click & refined two-tone amber conservatory caution chime (2 takes)",
                gain=0.82, pitch_jitter=0.015, pan=0.0, priority=5,
                duck_music={"db": -3.5, "attack": 0.04, "release": 0.30},
                source_model="gemini-omni-1.2-flash + lyria-4",
            ),
            sfx_entry(
                "reset_confirmed", ["sfx_reset_confirmed.wav"],
                ["high_scores_reset_done"],
                "Heavy brass vault latch clear & clean descending conservatory vibraphone resolution",
                gain=0.82, pan=0.0, priority=5,
                duck_music={"db": -5.0, "attack": 0.04, "release": 0.40},
                source_model="gemini-omni-1.2-flash + lyria-4",
            ),
            sfx_entry(
                "pause_open", ["sfx_pause_open.wav", "sfx_pause_open_2.wav"],
                ["pause_open", "dialog_open", "dialog_confirm_open"],
                "Soft velvet glass-shutter hush & warm settling conservatory lounge chord for pause and standard dialogs (2 takes)",
                gain=0.80, pitch_jitter=0.015, pan=0.0, priority=5,
                duck_music={"db": -8.0, "attack": 0.05, "release": 0.35},
                source_model="gemini-omni-1.2-flash + lyria-4",
            ),
            sfx_entry(
                "pause_resume", ["sfx_pause_resume.wav", "sfx_pause_resume_2.wav"],
                ["pause_resume"],
                "Crisp brass unlatch snap & bright energizing ascending conservatory crystal chime (2 takes)",
                gain=0.80, pitch_jitter=0.015, pan=0.0, priority=5,
                source_model="gemini-omni-1.2-flash + lyria-4",
            ),
            sfx_entry(
                "initials_step", ["sfx_initials_step.wav", "sfx_initials_step_2.wav", "sfx_initials_step_3.wav"],
                ["initials_letter_step", "initials_slot_select"],
                "Vintage Art Deco brass split-flap mechanical letter-drum clicks with crystal wheel glint, tightened for 0.085 s repeats (3 takes)",
                gain=0.78, pitch_jitter=0.025, pan=0.0, priority=3,
                min_interval_sec=0.055, max_concurrent=2, steal_fade_sec=0.025,
                source_model="gemini-omni-1.2-flash + lyria-4",
            ),
            sfx_entry(
                "initials_lock", ["sfx_initials_lock.wav"],
                ["initials_confirm_ok", "new_high_score_lock"],
                "Authoritative brass letter-wheel lock stamp blooming into sparkling Hall-of-Fame chimes triad",
                gain=0.84, pan=0.0, priority=5,
                duck_music={"db": -5.5, "attack": 0.04, "release": 0.50},
                source_model="gemini-omni-1.2-flash + lyria-4",
            ),
            sfx_entry(
                "new_high_score", ["sfx_new_high_score.wav"],
                ["new_high_score_celebrate", "initials_screen_enter"],
                "Grand joyous conservatory big-band brass, concert harp & glockenspiel high-score celebration fanfare",
                gain=0.88, pan=0.0, priority=6,
                duck_music={"db": -8.5, "attack": 0.04, "release": 0.80},
                source_model="lyria-4 + gemini-omni-1.2-flash",
            ),
            sfx_entry(
                "rank_up", ["sfx_rank_up.wav"],
                ["rank_up_celebrate", "game_over_rank_reveal"],
                "Pure sparkling concert harp glissando braided with regal conservatory French horn & brass prestige flourish",
                gain=0.86, pan=0.0, priority=6,
                duck_music={"db": -7.5, "attack": 0.04, "release": 0.70},
                source_model="lyria-4 + gemini-omni-1.2-flash",
            ),
            sfx_entry(
                "game_over_curtain", ["sfx_game_over_curtain.wav"],
                ["game_over_screen_enter"],
                "Warm dignified conservatory Rhodes, celesta & velvet-shutter closing cadence",
                gain=0.84, pan=0.0, priority=6,
                duck_music={"db": -7.0, "attack": 0.05, "release": 0.75},
                source_model="lyria-4 + gemini-omni-1.2-flash",
            ),
            sfx_entry(
                "error_alert", ["sfx_error_alert.wav", "sfx_error_alert_2.wav"],
                ["table_load_error", "save_corrupted_alert", "dialog_error_open"],
                "Refined polite warm wood-marimba & damped-brass two-tone conservatory alert for errors (2 takes)",
                gain=0.82, pitch_jitter=0.015, pan=0.0, priority=5,
                duck_music={"db": -4.0, "attack": 0.04, "release": 0.35},
                source_model="gemini-omni-1.2-flash",
            ),
            sfx_entry(
                "transition_curtain", ["sfx_transition_curtain.wav", "sfx_transition_curtain_2.wav"],
                ["transition_menu_to_table", "transition_table_to_menu", "reduce_motion_veil"],
                "Plush velvet-drape sweep & airy conservatory harp bloom for soft veil and Menu <-> Playfield transitions (2 takes)",
                gain=0.80, pitch_jitter=0.015, pan=0.0, priority=5,
                source_model="gemini-omni-1.2-flash + lyria-4",
            ),
            sfx_entry(
                "transition_wings_close", ["sfx_transition_wings_close.wav", "sfx_transition_wings_close_2.wav"],
                ["transition_wings_close", "curtain_close"],
                "Heavy twin brushed-brass theater wing shutters gliding smoothly shut into precision magnetic latch (2 takes)",
                gain=0.80, pitch_jitter=0.015, pan=0.0, priority=5,
                source_model="gemini-omni-1.2-flash",
            ),
            sfx_entry(
                "transition_wings_open", ["sfx_transition_wings_open.wav", "sfx_transition_wings_open_2.wav"],
                ["transition_wings_open", "curtain_open"],
                "Silky warm brass latch release & airy twin velvet theater wings gliding open with subtle celesta bloom (2 takes)",
                gain=0.80, pitch_jitter=0.015, pan=0.0, priority=5,
                source_model="gemini-omni-1.2-flash + lyria-4",
            ),
        ],
        "loops": [
            {
                "id": "loading_spin",
                "loop": "sfx_loading_spin.wav",
                "format": "48kHz 16-bit stereo WAV",
                "sampleRateHz": SR,
                "channels": 2,
                "durationSec": spin_met["durSec"],
                "approxLufs": spin_met["lufs"],
                "seamStep50msDb": spin_met["seam50msDb"],
                "gain": 0.65,
                "pan": 0.0,
                "priority": 3,
                "triggers": ["dialog_loading_loop", "table_loading_spin"],
                "description": (
                    "Click-free, silky seamless stereo loop of a mirror-polished chrome pinball gliding smoothly "
                    "inside a precision brass and crystal bowl during extended async table loads"
                ),
                "source": "gemini-omni-1.2-flash",
            }
        ],
        "voices": [
            voice_entry(
                "vo_multiball_academy",
                ["vo_multiball_academy_titan.wav", "vo_multiball_academy_hype.wav"],
                ["title_intro"],
                "Multiball Academy!",
                "Conservatory Titan (Enceladus-MA) / Arena Hype Master (Schedar-MA)",
                "titan / hype",
                gain=0.88, priority=68,
                duck_music={"db": -6.5, "attack": 0.03, "release": 0.45},
                cooldown_sec=0.8,
            ),
            voice_entry(
                "vo_select_table",
                ["vo_select_table.wav"],
                ["table_select_open"],
                "Select Your Table!",
                "Conservatory Titan (Enceladus-MA)",
                "titan",
                gain=0.88, priority=70,
                duck_music={"db": -5.5, "attack": 0.03, "release": 0.40},
                cooldown_sec=0.6,
            ),
            voice_entry(
                "vo_table_flight_academy",
                ["vo_table_flight_academy.wav"],
                ["table_focus:flight_academy"],
                "Flight Academy!",
                "Conservatory Titan (Enceladus-MA)",
                "titan",
                gain=0.86, priority=72,
                replace_category="table_browse",
                duck_music={"db": -5.0, "attack": 0.03, "release": 0.35},
                cooldown_sec=0.35,
            ),
            voice_entry(
                "vo_table_abyss_carnival",
                ["vo_table_abyss_carnival.wav"],
                ["table_focus:abyss_carnival"],
                "Abyss Carnival!",
                "Conservatory Titan (Enceladus-MA)",
                "titan",
                gain=0.86, priority=72,
                replace_category="table_browse",
                duck_music={"db": -5.0, "attack": 0.03, "release": 0.35},
                cooldown_sec=0.35,
            ),
            voice_entry(
                "vo_table_molten_sugar_kingdom",
                ["vo_table_molten_sugar_kingdom.wav"],
                ["table_focus:molten_sugar_kingdom"],
                "Molten Sugar Kingdom!",
                "Conservatory Titan (Enceladus-MA)",
                "titan",
                gain=0.86, priority=72,
                replace_category="table_browse",
                duck_music={"db": -5.0, "attack": 0.03, "release": 0.35},
                cooldown_sec=0.35,
            ),
            voice_entry(
                "vo_table_voltage_fang_festival",
                ["vo_table_voltage_fang_festival.wav"],
                ["table_focus:neon_monster_jam"],
                "Voltage Fang Festival!",
                "Conservatory Titan (Enceladus-MA)",
                "titan",
                gain=0.86, priority=72,
                replace_category="table_browse",
                duck_music={"db": -5.0, "attack": 0.03, "release": 0.35},
                cooldown_sec=0.35,
            ),
            voice_entry(
                "vo_play_ball",
                ["vo_play_ball.wav"],
                ["play_start"],
                "Play Ball!",
                "Arena Hype Master (Schedar-MA)",
                "hype",
                gain=0.88, priority=78,
                queue_if_blocked=True, max_queue_wait_sec=1.40,
                duck_music={"db": -6.5, "attack": 0.03, "release": 0.45},
                cooldown_sec=0.8,
            ),
            voice_entry(
                "vo_new_high_score",
                ["vo_new_high_score.wav"],
                ["new_high_score"],
                "New High Score!",
                "Arena Hype Master (Schedar-MA)",
                "hype",
                gain=0.88, priority=98,
                queue_if_blocked=True, max_queue_wait_sec=1.80,
                duck_music={"db": -7.0, "attack": 0.03, "release": 0.50},
                cooldown_sec=1.0,
            ),
            voice_entry(
                "vo_rank_up",
                ["vo_rank_up.wav"],
                ["rank_up", "game_over_rank"],
                "Rank Up!",
                "Arena Hype Master (Schedar-MA)",
                "hype",
                gain=0.88, priority=97,
                queue_if_blocked=True, max_queue_wait_sec=1.80,
                duck_music={"db": -6.5, "attack": 0.03, "release": 0.45},
                cooldown_sec=0.8,
            ),
            voice_entry(
                "vo_game_over",
                ["vo_game_over.wav"],
                ["game_over"],
                "Game Over!",
                "Conservatory Titan (Enceladus-MA)",
                "titan",
                gain=0.88, priority=94,
                only_if_table_has_no_own_game_over_voice=True,
                duck_music={"db": -6.5, "attack": 0.03, "release": 0.50},
                cooldown_sec=1.0,
            ),
        ],
    }

    (AUDIO_DIR / "audio.json").write_text(json.dumps(without_sources(audio_manifest), indent=2) + "\n", encoding="utf-8")
    print(
        f"\nWrote {AUDIO_DIR / 'audio.json'} ({len(audio_manifest['sfx'])} sfx entries, "
        f"{len(audio_manifest['loops'])} loop, {len(audio_manifest['voices'])} voice entries, "
        f"{len(audio_manifest['music'])} music)."
    )

    # Verify take-to-take loudness spread across every multi-take event
    print("\nTake-to-take LUFS consistency check (target <= 1.5 dB spread):")
    for e in audio_manifest["sfx"]:
        takes = e.get("takes", [])
        if len(takes) > 1:
            vals = [file_metrics[t]["lufs"] for t in takes]
            spread = max(vals) - min(vals)
            status = "OK" if spread <= 1.5 else "WARN"
            print(f"  {e['id']:26s} takes={vals} spread={spread:.2f} dB [{status}]")

    # Verify cross-event similarity (especially curtain vs wings_close)
    print("\nInter-event similarity check (top 6 pairs across different event IDs):")
    fn_to_id = {}
    for e in audio_manifest["sfx"]:
        for t in e.get("takes", [e["file"]]):
            fn_to_id[t] = e["id"]
    pairs = []
    fnames = sorted(fingerprints.keys())
    for i, f1 in enumerate(fnames):
        for f2 in fnames[i + 1:]:
            if fn_to_id.get(f1) == fn_to_id.get(f2):
                continue
            sim = float(np.dot(fingerprints[f1], fingerprints[f2]))
            pairs.append((sim, f1, f2))
    pairs.sort(reverse=True)
    for sim, f1, f2 in pairs[:6]:
        print(f"  {sim:.3f}  {f1}  <->  {f2}")
    cw_max = max(
        float(np.dot(fingerprints[c], fingerprints[w]))
        for c in ("sfx_transition_curtain.wav", "sfx_transition_curtain_2.wav")
        for w in ("sfx_transition_wings_close.wav", "sfx_transition_wings_close_2.wav")
    )
    print(f"  curtain vs wings_close max Mel cosine similarity = {cw_max:.3f}")

    # Exact provenance report (both per-exported-WAV 54-row table AND raw-take table)
    raw_to_out: Dict[str, List[str]] = {}
    for out_fn, raw_set in sorted(out_to_raw.items()):
        for r_fn in sorted(raw_set):
            raw_to_out.setdefault(r_fn, []).append(out_fn)
    print("\nEXACT PROVENANCE MAP (raw take -> exported WAVs):")
    for p in sorted(raw_dir.glob("*.wav")):
        used_by = raw_to_out.get(p.name, [])
        sh = sha256_prefix(p, 16)
        tag = ", ".join(used_by) if used_by else "UNUSED (archived outside git)"
        print(f"  {p.name:32s}  sha={sh}  ->  {tag}")

    # Emit complete 54-file JSON provenance record if audition_dir is provided (for PROVENANCE.md & sound.md sync)
    if audition_dir is not None:
        audition_dir.mkdir(parents=True, exist_ok=True)
        per_file_rows = []
        music_sources = {
            "music_menu_theme.wav": ("Music Loop", "lyria-4", ["music_menu_theme_raw.wav"], m_theme_stats["durSec"]),
            "music_table_select.wav": ("Music Loop", "lyria-4", ["music_table_select_raw.wav"], m_select_stats["durSec"]),
        }
        for mfn in ("music_menu_theme.wav", "music_table_select.wav"):
            role, model, srcs, dur = music_sources[mfn]
            per_file_rows.append({
                "file": mfn,
                "role": role,
                "model": model,
                "date": "2026-12-24",
                "sources": srcs,
                "durationSec": dur,
                "sha256": sha256_prefix(AUDIO_DIR / mfn, 64),
            })
        for e in audio_manifest["sfx"]:
            for fn in e.get("takes", [e["file"]]):
                srcs = sorted(out_to_raw.get(fn, set()))
                has_omni = any(s.startswith("foley_") for s in srcs)
                has_lyria = any(s.startswith("lyria_") for s in srcs)
                if has_omni and has_lyria:
                    model = "gemini-omni-1.2-flash + lyria-4"
                elif has_lyria:
                    model = "lyria-4"
                else:
                    model = "gemini-omni-1.2-flash"
                per_file_rows.append({
                    "file": fn,
                    "role": "SFX",
                    "eventId": e["id"],
                    "model": model,
                    "date": "2026-12-24",
                    "sources": srcs,
                    "durationSec": file_metrics[fn]["durSec"],
                    "sha256": sha256_prefix(AUDIO_DIR / fn, 64),
                })
        lp_fn = "sfx_loading_spin.wav"
        per_file_rows.append({
            "file": lp_fn,
            "role": "Loop SFX",
            "eventId": "loading_spin",
            "model": "gemini-omni-1.2-flash",
            "date": "2026-12-24",
            "sources": sorted(out_to_raw.get(lp_fn, set())),
            "durationSec": spin_met["durSec"],
            "sha256": sha256_prefix(AUDIO_DIR / lp_fn, 64),
        })
        for ve in audio_manifest["voices"]:
            for vfn in ve.get("takes", [ve["file"]]):
                vinfo = voice_info[vfn]
                per_file_rows.append({
                    "file": vfn,
                    "role": f"Announcer Voice ({vinfo['displayName']})",
                    "eventId": ve["id"],
                    "phrase": vinfo["phrase"],
                    "model": "gemini-3.8-flash-tts",
                    "date": "2026-12-24",
                    "sources": [vinfo["source"]],
                    "durationSec": vinfo["metrics"]["durSec"],
                    "sha256": sha256_prefix(AUDIO_DIR / vfn, 64),
                })
        raw_rows = []
        for mf_orig, label, exported_name in (
            (m_theme_src, "music_menu_theme_raw.wav", "music_menu_theme.wav"),
            (m_select_src, "music_table_select_raw.wav", "music_table_select.wav"),
        ):
            raw_rows.append({
                "rawFile": label,
                "model": "lyria-4",
                "date": "2026-12-24",
                "sha256Prefix": sha256_prefix(mf_orig, 16),
                "usedBy": [exported_name],
            })
        for p in sorted(raw_dir.glob("*.wav")):
            raw_rows.append({
                "rawFile": p.name,
                "model": "lyria-4" if p.name.startswith("lyria_") else "gemini-omni-1.2-flash",
                "date": "2026-12-24",
                "sha256Prefix": sha256_prefix(p, 16),
                "usedBy": raw_to_out.get(p.name, []),
            })
        for raw_name, _, _, _, items in ANNOUNCER_RAW_SPEC:
            rp = _resolve_announcer_raw(announcer_dir, raw_name)
            raw_rows.append({
                "rawFile": raw_name,
                "model": "gemini-3.8-flash-tts",
                "date": "2026-12-24",
                "sha256Prefix": sha256_prefix(rp, 16) if rp is not None else "archived",
                "usedBy": [fn for _, fn, _ in items],
            })
        (audition_dir / "menus_provenance_audit.json").write_text(
            json.dumps({"files": per_file_rows, "rawTakes": raw_rows, "metrics": file_metrics}, indent=2) + "\n",
            encoding="utf-8",
        )

    # Remove stale WAVs (keep music, sfx, loops, and voices!)
    used_wavs = {m["file"] for m in audio_manifest["music"]}
    for e in audio_manifest["sfx"]:
        used_wavs.add(e["file"])
        used_wavs.update(e.get("takes", []))
    for lp in audio_manifest["loops"]:
        used_wavs.add(lp["loop"])
    for ve in audio_manifest["voices"]:
        used_wavs.add(ve["file"])
        used_wavs.update(ve.get("takes", []))
    for p in AUDIO_DIR.glob("*.wav"):
        if p.name not in used_wavs:
            print(f"  Removing unused stale WAV: {p.name}")
            p.unlink()

    if audition_dir is not None:
        build_audition_reels(audition_dir, audio_manifest)


def build_audition_reels(audition_dir: Path, manifest: dict) -> None:
    """Create solo catalog reel, 34s full in-mix menu journey, and 18.5s menus_showcase_mix.wav."""
    audition_dir.mkdir(parents=True, exist_ok=True)

    solo_chunks: List[np.ndarray] = []
    gap_short = np.zeros((int(0.30 * SR), 2), dtype=np.float64)
    gap_group = np.zeros((int(0.60 * SR), 2), dtype=np.float64)
    solo_timeline = []
    cursor = 0.0
    for e in manifest["sfx"]:
        takes = e.get("takes", [e["file"]])
        for t_idx, fn in enumerate(takes):
            x = read_wav(AUDIO_DIR / fn) * e.get("gain", 0.80)
            solo_timeline.append(f"{cursor:6.2f}s  {fn} ({e['id']} take {t_idx+1}/{len(takes)})")
            solo_chunks.append(x)
            cursor += len(x) / SR
            sep = gap_short if t_idx < len(takes) - 1 else gap_group
            solo_chunks.append(sep)
            cursor += len(sep) / SR
    lp_x = read_wav(AUDIO_DIR / "sfx_loading_spin.wav") * 0.65
    solo_timeline.append(f"{cursor:6.2f}s  sfx_loading_spin.wav (2x seamless loop check)")
    solo_chunks.append(np.concatenate([lp_x, lp_x], axis=0))
    cursor += (len(lp_x) * 2) / SR
    solo_chunks.append(gap_group)
    cursor += len(gap_group) / SR
    for ve in manifest.get("voices", []):
        takes = ve.get("takes", [ve["file"]])
        for t_idx, fn in enumerate(takes):
            vx = read_wav(AUDIO_DIR / fn) * ve.get("gain", 0.88)
            solo_timeline.append(f"{cursor:6.2f}s  {fn} ({ve['id']} '{ve['line']}' take {t_idx+1}/{len(takes)})")
            solo_chunks.append(vx)
            cursor += len(vx) / SR
            sep = gap_short if t_idx < len(takes) - 1 else gap_group
            solo_chunks.append(sep)
            cursor += len(sep) / SR
    solo_wav = soft_limit(np.concatenate(solo_chunks, axis=0), ceiling=0.92, knee=0.80)
    write_wav(audition_dir / "reel_solo_all_sfx.wav", solo_wav)
    (audition_dir / "reel_solo_all_sfx.txt").write_text("\n".join(solo_timeline) + "\n", encoding="utf-8")

    dur_mix = 34.0
    n_mix = int(dur_mix * SR)
    m_main = read_wav(AUDIO_DIR / "music_menu_theme.wav")
    m_sel = read_wav(AUDIO_DIR / "music_table_select.wav")
    bed = np.zeros((n_mix, 2), dtype=np.float64)

    xf = int(0.45 * SR)
    t_switch1 = int(15.5 * SR)
    t_switch2 = int(26.0 * SR)
    bed[:t_switch1] = m_main[:t_switch1] * 0.74
    fi0, fi1 = int(0.35 * SR), int(1.35 * SR)
    bed[:fi0] = 0.0
    bed[fi0:fi1] *= np.linspace(0.0, 1.0, fi1 - fi0)[:, None]
    bed[t_switch1:t_switch2] = m_sel[:t_switch2 - t_switch1] * 0.72
    t_xf = np.linspace(0.0, 1.0, xf)[:, None]
    bed[t_switch1:t_switch1 + xf] = (
        m_main[t_switch1:t_switch1 + xf] * 0.74 * (1.0 - t_xf)
        + m_sel[:xf] * 0.72 * t_xf
    )
    bed[t_switch2:n_mix] = m_main[:n_mix - t_switch2] * 0.74
    bed[t_switch2:t_switch2 + xf] = (
        m_sel[t_switch2 - t_switch1:t_switch2 - t_switch1 + xf] * 0.72 * (1.0 - t_xf)
        + m_main[:xf] * 0.74 * t_xf
    )

    duck_env = np.ones(n_mix, dtype=np.float64)
    sfx_bus = np.zeros((n_mix, 2), dtype=np.float64)
    by_id = {e["id"]: e for e in manifest["sfx"]}
    journey = [
        (0.05, "title_intro", 0),
        (2.30, "focus_move", 0),
        (2.65, "focus_move", 1),
        (3.00, "focus_move", 2),
        (3.45, "button_confirm", 0),
        (4.10, "page_turn", 0),
        (4.65, "page_turn", 1),
        (5.25, "toggle_on", 0),
        (5.85, "toggle_off", 0),
        (6.45, "volume_step", 0),
        (6.85, "volume_step", 1),
        (7.25, "volume_step", 2),
        (7.85, "disabled_bump", 0),
        (8.45, "warning_arm", 0),
        (9.35, "reset_confirmed", 0),
        (10.60, "back_close", 0),
        (11.35, "pause_open", 0),
        (12.35, "pause_resume", 0),
        (13.25, "error_alert", 0),
        (14.30, "button_confirm", 1),
        (16.20, "table_switch", 0),
        (17.10, "table_switch", 1),
        (18.00, "table_switch", 2),
        (19.00, "play_start", 0),
        (20.30, "transition_wings_close", 0),
        (23.35, "transition_wings_open", 0),
        (24.25, "initials_step", 0),
        (24.335, "initials_step", 1),
        (24.420, "initials_step", 2),
        (24.505, "initials_step", 0),
        (24.590, "initials_step", 1),
        (25.10, "initials_lock", 0),
        (26.65, "new_high_score", 0),
        (29.10, "rank_up", 0),
        (31.20, "game_over_curtain", 0),
    ]
    mix_log = []
    for t_ev, eid, take_idx in journey:
        e = by_id[eid]
        takes = e.get("takes", [e["file"]])
        fn = takes[take_idx % len(takes)]
        x = read_wav(AUDIO_DIR / fn) * e.get("gain", 0.80)
        x = pan_stereo(x, e.get("pan", 0.0))
        i0 = int(t_ev * SR)
        i1 = min(n_mix, i0 + len(x))
        sfx_bus[i0:i1] += x[:i1 - i0]
        mix_log.append(f"{t_ev:6.3f}s  {fn} (gain={e.get('gain', 0.80)})")
        dm = e.get("duckMusic")
        if dm:
            g_duck = 10.0 ** (dm["db"] / 20.0)
            att = max(1, int(dm["attack"] * SR))
            rel = max(1, int(dm["release"] * SR))
            hold_end = min(n_mix, i0 + len(x))
            env = np.ones(n_mix, dtype=np.float64)
            a1 = min(n_mix, i0 + att)
            env[i0:a1] = np.linspace(1.0, g_duck, a1 - i0)
            env[a1:hold_end] = g_duck
            r1 = min(n_mix, hold_end + rel)
            env[hold_end:r1] = np.linspace(g_duck, 1.0, r1 - hold_end)
            duck_env = np.minimum(duck_env, env)

    lp_seg = read_wav(AUDIO_DIR / "sfx_loading_spin.wav") * 0.65
    lp_i0 = int(20.85 * SR)
    lp_len = int(2.45 * SR)
    lp_rep = np.concatenate([lp_seg, lp_seg], axis=0)[:lp_len]
    lp_rep[:int(0.10 * SR)] *= np.linspace(0.0, 1.0, int(0.10 * SR))[:, None]
    lp_rep[-int(0.10 * SR):] *= np.linspace(1.0, 0.0, int(0.10 * SR))[:, None]
    sfx_bus[lp_i0:lp_i0 + lp_len] += lp_rep
    mix_log.append("20.850s  sfx_loading_spin.wav (during closed curtain load dwell)")

    # Layer unified dual-voice announcer calls into the 34s journey reel (with music ducking!)
    v_by_id = {v["id"]: v for v in manifest.get("voices", [])}
    journey_voices = [
        (0.32, "vo_multiball_academy", 0),
        (15.65, "vo_select_table", 0),
        (17.95, "vo_table_voltage_fang_festival", 0),
        (19.35, "vo_play_ball", 0),
        (26.95, "vo_new_high_score", 0),
        (29.35, "vo_rank_up", 0),
        (31.50, "vo_game_over", 0),
    ]
    for t_ev, vid, take_idx in journey_voices:
        if vid not in v_by_id:
            continue
        ve = v_by_id[vid]
        takes = ve.get("takes", [ve["file"]])
        fn = takes[take_idx % len(takes)]
        vx = read_wav(AUDIO_DIR / fn) * ve.get("gain", 0.88)
        i0 = int(t_ev * SR)
        i1 = min(n_mix, i0 + len(vx))
        sfx_bus[i0:i1] += vx[:i1 - i0]
        mix_log.append(f"{t_ev:6.3f}s  {fn} ('{ve['line']}', gain={ve.get('gain', 0.88)})")
        dm = ve.get("duckMusic")
        if dm:
            g_duck = 10.0 ** (dm["db"] / 20.0)
            att = max(1, int(dm["attack"] * SR))
            rel = max(1, int(dm["release"] * SR))
            hold_end = min(n_mix, i0 + len(vx))
            env = np.ones(n_mix, dtype=np.float64)
            a1 = min(n_mix, i0 + att)
            env[i0:a1] = np.linspace(1.0, g_duck, a1 - i0)
            env[a1:hold_end] = g_duck
            r1 = min(n_mix, hold_end + rel)
            env[hold_end:r1] = np.linspace(g_duck, 1.0, r1 - hold_end)
            duck_env = np.minimum(duck_env, env)

    mixed = soft_limit(bed * duck_env[:, None] + sfx_bus, ceiling=0.93, knee=0.82)
    fo = int(0.4 * SR)
    mixed[-fo:] *= np.linspace(1.0, 0.0, fo)[:, None]
    write_wav(audition_dir / "reel_in_mix_menu_journey.wav", mixed)
    (audition_dir / "reel_in_mix_menu_journey.txt").write_text("\n".join(mix_log) + "\n", encoding="utf-8")

    # Tight 18.5 s showcase mix
    dur_sc = 18.5
    n_sc = int(dur_sc * SR)
    sc_bed = np.zeros((n_sc, 2), dtype=np.float64)
    sw1 = int(9.2 * SR)
    sc_bed[:sw1] = m_main[:sw1] * 0.74
    sc_bed[:fi0] = 0.0
    sc_bed[fi0:fi1] *= np.linspace(0.0, 1.0, fi1 - fi0)[:, None]
    sc_bed[sw1:n_sc] = m_sel[:n_sc - sw1] * 0.72
    sc_bed[sw1:sw1 + xf] = (
        m_main[sw1:sw1 + xf] * 0.74 * (1.0 - t_xf)
        + m_sel[:xf] * 0.72 * t_xf
    )
    sc_duck = np.ones(n_sc, dtype=np.float64)
    sc_sfx = np.zeros((n_sc, 2), dtype=np.float64)
    sc_events = [
        (0.04, "title_intro", 0),
        (2.10, "focus_move", 0),
        (2.42, "focus_move", 1),
        (2.74, "focus_move", 2),
        (3.15, "button_confirm", 0),
        (3.85, "page_turn", 0),
        (4.40, "page_turn", 1),
        (5.05, "toggle_on", 0),
        (5.65, "toggle_off", 0),
        (6.25, "volume_step", 0),
        (6.62, "volume_step", 1),
        (7.05, "disabled_bump", 0),
        (7.65, "back_close", 0),
        (8.45, "transition_curtain", 0),
        (9.85, "table_switch", 0),
        (10.65, "table_switch", 1),
        (11.45, "play_start", 0),
        (12.80, "transition_wings_close", 0),
        (14.95, "transition_wings_open", 0),
        (15.70, "new_high_score", 0),
    ]
    for t_ev, eid, take_idx in sc_events:
        e = by_id[eid]
        takes = e.get("takes", [e["file"]])
        fn = takes[take_idx % len(takes)]
        x = pan_stereo(read_wav(AUDIO_DIR / fn) * e.get("gain", 0.80), e.get("pan", 0.0))
        i0 = int(t_ev * SR)
        i1 = min(n_sc, i0 + len(x))
        sc_sfx[i0:i1] += x[:i1 - i0]
        dm = e.get("duckMusic")
        if dm:
            g_duck = 10.0 ** (dm["db"] / 20.0)
            att = max(1, int(dm["attack"] * SR))
            rel = max(1, int(dm["release"] * SR))
            hold_end = min(n_sc, i0 + len(x))
            env = np.ones(n_sc, dtype=np.float64)
            a1 = min(n_sc, i0 + att)
            env[i0:a1] = np.linspace(1.0, g_duck, a1 - i0)
            env[a1:hold_end] = g_duck
            r1 = min(n_sc, hold_end + rel)
            env[hold_end:r1] = np.linspace(g_duck, 1.0, r1 - hold_end)
            sc_duck = np.minimum(sc_duck, env)
    lp_i0 = int(13.30 * SR)
    lp_len = int(1.60 * SR)
    lp_seg_sc = lp_seg[:lp_len].copy()
    lp_seg_sc[:int(0.08 * SR)] *= np.linspace(0.0, 1.0, int(0.08 * SR))[:, None]
    lp_seg_sc[-int(0.08 * SR):] *= np.linspace(1.0, 0.0, int(0.08 * SR))[:, None]
    sc_sfx[lp_i0:lp_i0 + lp_len] += lp_seg_sc

    # Layer 3 signature announcer calls cleanly into menus_showcase_mix.wav (Titan + Hype!)
    sc_voices = [
        (0.28, "vo_multiball_academy", 0),           # Conservatory Titan: "Multiball Academy!"
        (9.95, "vo_table_voltage_fang_festival", 0), # Conservatory Titan: "Voltage Fang Festival!"
        (16.00, "vo_new_high_score", 0),             # Arena Hype Master: "New High Score!"
    ]
    for t_ev, vid, take_idx in sc_voices:
        if vid not in v_by_id:
            continue
        ve = v_by_id[vid]
        takes = ve.get("takes", [ve["file"]])
        fn = takes[take_idx % len(takes)]
        vx = read_wav(AUDIO_DIR / fn) * ve.get("gain", 0.88)
        i0 = int(t_ev * SR)
        i1 = min(n_sc, i0 + len(vx))
        sc_sfx[i0:i1] += vx[:i1 - i0]
        dm = ve.get("duckMusic")
        if dm:
            g_duck = 10.0 ** (dm["db"] / 20.0)
            att = max(1, int(dm["attack"] * SR))
            rel = max(1, int(dm["release"] * SR))
            hold_end = min(n_sc, i0 + len(vx))
            env = np.ones(n_sc, dtype=np.float64)
            a1 = min(n_sc, i0 + att)
            env[i0:a1] = np.linspace(1.0, g_duck, a1 - i0)
            env[a1:hold_end] = g_duck
            r1 = min(n_sc, hold_end + rel)
            env[hold_end:r1] = np.linspace(g_duck, 1.0, r1 - hold_end)
            sc_duck = np.minimum(sc_duck, env)

    sc_mix = soft_limit(sc_bed * sc_duck[:, None] + sc_sfx, ceiling=0.93, knee=0.82)
    sc_mix[-fo:] *= np.linspace(1.0, 0.0, fo)[:, None]
    write_wav(audition_dir / "menus_showcase_mix.wav", sc_mix)

    # Also write 6-second music seam-check clips (last 3 s + first 3 s) for ears-on join inspection
    n3 = int(3.0 * SR)
    write_wav(audition_dir / "seam_test_menu_theme.wav", np.concatenate([m_main[-n3:], m_main[:n3]], axis=0))
    write_wav(audition_dir / "seam_test_table_select.wav", np.concatenate([m_sel[-n3:], m_sel[:n3]], axis=0))
    print(f"Wrote audition reels, seam tests & menus_showcase_mix.wav to {audition_dir}")


def main() -> None:
    ap = argparse.ArgumentParser(description="Build Multiball Academy shared menu audio.")
    ap.add_argument("--raw-dir", type=Path, required=True, help="Directory containing raw foley and ensemble WAV takes.")
    ap.add_argument("--music-orig-dir", type=Path, default=None, help="Optional directory containing untouched music loop takes.")
    ap.add_argument("--announcer-dir", type=Path, default=None, help="Optional directory containing raw menus_titan_1_raw.wav and menus_hype_1_raw.wav takes.")
    ap.add_argument("--audition-dir", type=Path, default=None, help="Optional output directory for solo and in-mix audition reels.")
    args = ap.parse_args()
    build_all(args.raw_dir, args.music_orig_dir, args.audition_dir, args.announcer_dir)


if __name__ == "__main__":
    main()
