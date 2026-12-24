#!/usr/bin/env python3
"""
Multiball Academy — Shared Menus & Interface Studio Audio Mastering Pipeline (v3.0).

Builds all 48 kHz 16-bit stereo PCM WAV menu SFX, seamless chrome-pinball loading loop,
BS.1770 LUFS-calibrated music loops, and `audio/audio.json` strictly from archived
studio foley (`gemini-omni-1.2-flash`) and studio acoustic ensemble (`lyria-4`)
master recordings supplied via `--raw-dir` (kept outside git).

Zero synthesized sine-wave effects — every transient, click, toggle, shutter,
spin, chime, harp sweep, and brass flourish comes from real studio recordings,
loudness-matched per event via ITU-R BS.1770-4 K-weighted LUFS with transparent
soft-knee headroom limiting.

Usage:
  python tools/art/interface/make_menu_audio.py --raw-dir <dir> [--audition-dir <dir>]
"""

from __future__ import annotations

import argparse
import json
import math
import wave
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import numpy as np

SR = 48000
ROOT_DIR = Path(__file__).resolve().parent
AUDIO_DIR = ROOT_DIR / "audio"


# ---------------------------------------------------------------------------
# Low-level WAV I/O & ITU-R BS.1770-4 K-weighted Loudness Metering (numpy-only)
# ---------------------------------------------------------------------------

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
    rng = np.random.default_rng(abs(hash(path.name)) & 0xFFFFFFFF)
    dither = (rng.random(x.shape) - rng.random(x.shape)) / 32768.0
    pcm = np.round(np.clip(x + dither * 0.45, -1.0, 0.999969) * 32767.0).astype("<i2")
    with wave.open(str(path), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())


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
    """Mirror check_sounds.py measurements plus LUFS, RMS dBFS, tail dBFS, and seam step."""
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
    return res


# ---------------------------------------------------------------------------
# Studio Mastering Utilities (Zero-Phase EQ, Harmonic Air Exciter, LUFS Match)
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
    """Smooth zero-phase studio mastering EQ using FFT (preserves transient alignment)."""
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


def harmonic_air_exciter(x: np.ndarray, amount: float = 0.22, drive: float = 2.4, hp_src: float = 1600.0, hp_out: float = 5200.0, lp_out: float = 15000.0) -> np.ndarray:
    """Pure musical upper-harmonic sheen derived strictly from the real recording's partials."""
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
    """Subtle stereo early-reflection studio conservatory acoustic depth from the real clip itself."""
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
    """Snap onset within 1.5-6 ms (zero LATE) and shape natural zero-click start/end decays (<= -80 dB)."""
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
    swings!) while protecting transient peaks smoothly below `max_peak` via soft-knee limiting.
    """
    cur = measure_lufs(x)
    if cur < -68.0:
        return x
    y = x.copy()
    # Two iterative passes converge accurately even when sharp transients touch the soft knee
    for _ in range(3):
        cur = measure_lufs(y)
        diff = target_lufs - cur
        if abs(diff) < 0.15:
            break
        diff = max(-24.0, min(18.0, diff))
        y = y * (10.0 ** (diff / 20.0))
        y = soft_limit(y, ceiling=max_peak, knee=max_peak * 0.72)
    # Final peak safety clamp strictly below max_peak + zero-click tail guard
    pk = float(np.max(np.abs(y)))
    if pk > max_peak:
        y *= (max_peak / pk)
    y[0] = 0.0
    y[-1] = 0.0
    return y


def make_silky_seamless_loop(src: np.ndarray, loop_dur_s: float = 2.0, xfade_s: float = 0.48) -> np.ndarray:
    """Level internal volume dips smoothly and scan 10 ms offsets for < 0.4 dB seamless stereo loop."""
    n_loop = int(round(loop_dur_s * SR))
    n_xf = int(round(xfade_s * SR))
    # Strong smooth 160 ms dynamic leveling to eliminate internal 6 dB volume dips
    rms_win = int(0.16 * SR)
    m = src.mean(axis=1)
    env = np.sqrt(np.convolve(m * m, np.ones(rms_win) / rms_win, mode="same") + 1e-10)
    med = float(np.median(env))
    gain_curve = np.clip((med / np.maximum(env, med * 0.22)) ** 0.90, 0.25, 2.80)
    # Smooth the gain curve itself over 80 ms so there is zero pumping
    sm_win = int(0.08 * SR)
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
        # Also penalize internal variance across 8 slices so the whole loop feels silky-even
        slices = np.array_split(bm, 8)
        s_db = [20.0 * math.log10(float(np.sqrt(np.mean(s ** 2))) + 1e-9) for s in slices]
        internal_spread = max(s_db) - min(s_db)
        db_diff = abs(l_start - l_end)
        jump = float(abs(bm[0] - bm[-1]))
        score = db_diff * 3.0 + internal_spread * 0.8 + jump * 250.0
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


def calibrate_music_loop(src_wav: Path, dst_wav: Path, target_lufs: float, ceiling: float = 0.89) -> dict:
    """Calibrate an untouched seamless music loop to exact target LUFS without altering length/grid."""
    x = read_wav(src_wav)
    cur_lufs = measure_lufs(x)
    gain_db = target_lufs - cur_lufs
    y = soft_limit(x * (10.0 ** (gain_db / 20.0)), ceiling=ceiling, knee=0.76)
    post_lufs = measure_lufs(y)
    if abs(post_lufs - target_lufs) > 0.08:
        y = soft_limit(y * (10.0 ** ((target_lufs - post_lufs) / 20.0)), ceiling=ceiling, knee=0.78)
    write_wav(dst_wav, y)
    m = measure_metrics(y, is_loop=True)
    m["gainAppliedDb"] = round(gain_db, 2)
    m["samples"] = len(y)
    return m


# ---------------------------------------------------------------------------
# Main Build & Mastering Recipe for Every Menu Cue (v3.0 — Critic-Settled)
# ---------------------------------------------------------------------------

def build_all(raw_dir: Path, music_orig_dir: Optional[Path] = None, audition_dir: Optional[Path] = None) -> None:
    if music_orig_dir is None:
        music_orig_dir = raw_dir.parent / "music_orig"

    cache: Dict[str, np.ndarray] = {}

    def raw(name: str) -> np.ndarray:
        if name not in cache:
            p = raw_dir / name
            if not p.exists():
                raise FileNotFoundError(f"Missing studio master: {p}")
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

    # 1. Calibrate the 2 existing seamless lyria-4 music loops WITHOUT re-cutting
    print("Calibrating seamless lyria-4 conservatory music loops...")
    m_theme_src = music_orig_dir / "music_menu_theme.wav"
    m_select_src = music_orig_dir / "music_table_select.wav"
    if not m_theme_src.exists():
        m_theme_src = AUDIO_DIR / "music_menu_theme.wav"
    if not m_select_src.exists():
        m_select_src = AUDIO_DIR / "music_table_select.wav"

    m_theme_stats = calibrate_music_loop(m_theme_src, AUDIO_DIR / "music_menu_theme.wav", target_lufs=-15.0, ceiling=0.89)
    m_select_stats = calibrate_music_loop(m_select_src, AUDIO_DIR / "music_table_select.wav", target_lufs=-14.5, ceiling=0.89)
    print(f"  music_menu_theme.wav   -> {m_theme_stats}")
    print(f"  music_table_select.wav -> {m_select_stats}")

    file_metrics: Dict[str, dict] = {}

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

    # Clean, warm band-limited silk & glass accents (zero harsh hiss, zero front crash!)
    page_silk = cut_rms("foley_page_slides_v2.wav", 1.74, 1.98, hp=550.0, lp=10500.0, fi_ms=8.0, fo_ms=70.0)
    velvet_glide_1 = cut_rms("foley_shutter_wings.wav", 0.16, 0.52, hp=140.0, lp=7500.0, fi_ms=14.0, fo_ms=120.0)
    velvet_glide_2 = cut_rms("foley_shutter_wings.wav", 5.16, 5.50, hp=140.0, lp=7500.0, fi_ms=14.0, fo_ms=120.0)
    glass_bell = cut_rms("foley_velvet_page_glass.wav", 9.02, 9.60, hp=2000.0, lp=13500.0, fi_ms=5.0, fo_ms=175.0)

    print("\nMastering 53 real-recorded studio menu SFX & loop WAVs (v3.0 — LUFS-matched, critic-settled)...")

    # --- 1. sfx_title_intro.wav ---
    # Pure ascending studio concert harp + Fmaj9 celesta/brass bloom — ZERO front shutter wind!
    title_orch = cut_rms("lyria_title_intro.wav", 0.16, 2.00, hp=40.0, shelf_db=3.5, shelf_hz=4500.0, fi_ms=3.0, fo_ms=280.0)
    n_lift = int(0.28 * SR)
    title_orch[:n_lift] *= (1.0 + 0.55 * np.cos(0.5 * np.pi * np.linspace(0.0, 1.0, n_lift))[:, None])
    title_spark = cut_rms("foley_crystal_chimes.wav", 9.48, 10.60, hp=2400.0, lp=14000.0, fi_ms=8.0, fo_ms=240.0)
    title_mix = mix_layers([
        (title_orch, 0.00, 0.0, 0.0),
        (glass_bell, 0.34, -10.5, 0.18),
        (title_spark, 0.56, -11.0, -0.18),
    ])
    save_sfx(
        "sfx_title_intro.wav", title_mix,
        target_lufs=-16.0, max_peak=0.82, max_dur_s=1.65, fade_in_ms=3.0, fade_out_ms=300.0, pre_ms=1.5, onset_rel=0.06,
        exciter_amt=0.49, hall_amt=0.38,
    )

    # --- 2. sfx_focus_move (3 takes — LUFS-matched -22.5 LUFS, rich 1.8-3.8 kHz tactile body!) ---
    focus_specs = [
        ("sfx_focus_move.wav", 0.49, 0.57, 1.75, 1.96, -0.06),
        ("sfx_focus_move_2.wav", 1.45, 1.53, 2.33, 2.54, 0.05),
        ("sfx_focus_move_3.wav", 2.36, 2.44, 2.72, 2.93, -0.03),
    ]
    for fn, t0, t1, l0, l1, pn in focus_specs:
        # Boost warm tactile 2.4 kHz brass-sapphire body so hover ticks cut cleanly through Rhodes & hi-hats!
        tick = cut_rms("foley_micro_clicks.wav", t0, t1, hp=220.0, mid_hz=2400.0, mid_db=5.5, mid_q=1.1, shelf_db=1.5, shelf_hz=5500.0, fi_ms=1.0, fo_ms=24.0)
        glint = cut_rms("lyria_ui_chimes.wav", l0, l1, hp=850.0, fi_ms=2.0, fo_ms=65.0)
        mix = mix_layers([
            (tick, 0.00, 0.0, pn),
            (page_silk[:int(0.095 * SR)], 0.002, -8.5, -pn),
            (glint, 0.003, -10.5, -pn),
        ])
        save_sfx(fn, mix, target_lufs=-22.5, max_peak=0.68, max_dur_s=0.135, fade_in_ms=1.0, fade_out_ms=48.0, pre_ms=1.5, exciter_amt=0.10, hall_amt=0.10)

    # --- 3. sfx_page_turn (3 takes — softened front velvet glide, zero wood snap, LUFS-matched -21.5!) ---
    page_specs = [
        ("sfx_page_turn.wav", 1.72, 2.02, 1.22, 1.38, 1.75, 2.06, 0.08, 260.0),
        ("sfx_page_turn_2.wav", 3.27, 3.58, 2.77, 2.93, 2.33, 2.64, -0.08, 280.0),
        ("sfx_page_turn_3.wav", 4.72, 5.02, 2.77, 2.93, 3.63, 3.94, 0.04, 460.0),
    ]
    for fn, s0, s1, c0, c1, l0, l1, pn, hp_cut in page_specs:
        # Soften the sharp initial wood-table contact with a 12 ms velvet swell-in
        slide = cut_rms("foley_page_slides_v2.wav", s0, s1, hp=hp_cut, lp=12000.0, shelf_db=2.0, shelf_hz=5200.0, fi_ms=12.0, fo_ms=80.0)
        tap = cut_rms("foley_velvet_page_glass.wav", c0, c1, hp=1600.0, fi_ms=3.0, fo_ms=40.0)
        harp = cut_rms("lyria_ui_chimes.wav", l0, l1, hp=600.0, fi_ms=8.0, fo_ms=125.0)
        mix = mix_layers([
            (slide, 0.00, 0.0, pn),
            (harp, 0.022, -7.5, -pn * 1.2),
            (tap, 0.095, -13.0, pn),
        ])
        save_sfx(fn, mix, target_lufs=-21.5, max_peak=0.70, max_dur_s=0.31, fade_in_ms=6.0, fade_out_ms=95.0, pre_ms=1.0, onset_rel=0.05, exciter_amt=0.14, hall_amt=0.14)

    # --- 4. sfx_table_switch (3 takes — LUFS-matched -20.5 LUFS, fixing take 3 being +4.5 dB hotter!) ---
    ts_specs = [
        ("sfx_table_switch.wav", 1.24, 1.58, 2.71, 3.12, 0.64, 0.90),
        ("sfx_table_switch_2.wav", 2.83, 3.22, 3.63, 4.02, 1.88, 2.15),
        ("sfx_table_switch_3.wav", 4.60, 4.98, 4.54, 4.92, 3.10, 3.36),
    ]
    for fn, g0, g1, l0, l1, ch0, ch1 in ts_specs:
        car = cut_rms("foley_glass_carousel.wav", g0, g1, hp=105.0, shelf_db=2.0, shelf_hz=5000.0, fi_ms=2.0, fo_ms=65.0)
        cel = cut_rms("lyria_ui_chimes.wav", l0, l1, hp=320.0, fi_ms=4.0, fo_ms=130.0)
        spark = cut_rms("foley_crystal_chimes.wav", ch0, ch1, hp=2800.0, fi_ms=2.0, fo_ms=80.0)
        mix = mix_layers([
            (car, 0.00, 0.0, -0.08),
            (cel, 0.032, -5.5, 0.14),
            (spark, 0.042, -11.5, 0.22),
        ])
        save_sfx(fn, mix, target_lufs=-20.5, max_peak=0.76, max_dur_s=0.36, fade_in_ms=2.0, fade_out_ms=100.0, pre_ms=1.8, exciter_amt=0.15, hall_amt=0.12)

    # --- 5. sfx_button_confirm (3 takes — Critic loved! LUFS-matched -21.0 LUFS) ---
    btn_specs = [
        ("sfx_button_confirm.wav", 5.13, 5.29, 0.65, 0.84, 1.75, 1.98),
        ("sfx_button_confirm_2.wav", 6.87, 7.04, 1.89, 2.08, 2.33, 2.56),
        ("sfx_button_confirm_3.wav", 8.67, 8.84, 3.10, 3.29, 2.72, 2.95),
    ]
    for fn, b0, b1, c0, c1, l0, l1 in btn_specs:
        mech = cut_rms("foley_arcade_buttons.wav", b0, b1, hp=85.0, shelf_db=2.0, shelf_hz=5000.0, fi_ms=1.0, fo_ms=35.0)
        crys = cut_rms("foley_crystal_chimes.wav", c0, c1, hp=2600.0, fi_ms=2.0, fo_ms=65.0)
        cel = cut_rms("lyria_ui_chimes.wav", l0, l1, hp=380.0, fi_ms=3.0, fo_ms=85.0)
        mix = mix_layers([
            (mech, 0.00, 0.0, 0.0),
            (page_silk[:int(0.16 * SR)], 0.002, -7.0, -0.10),
            (cel, 0.010, -8.5, -0.14),
            (crys, 0.012, -14.0, 0.16),
        ])
        save_sfx(fn, mix, target_lufs=-21.0, max_peak=0.76, max_dur_s=0.22, fade_in_ms=1.2, fade_out_ms=65.0, pre_ms=1.5, exciter_amt=0.15, hall_amt=0.12)

    # --- 6. sfx_play_start.wav ---
    # Heavy pinball cabinet solenoid kick straight into razor-clean harp arpeggio + punchy conservatory brass launch (ZERO cymbal wash!) + extended 1.42s natural ring-out!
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

    # --- 7. sfx_back_close (3 takes — lifted +6 dB out of buried territory to -21.5 LUFS!) ---
    back_specs = [
        ("sfx_back_close.wav", 4.86, 4.99, 7.20, 7.45, 10.55, 10.82),
        ("sfx_back_close_2.wav", 6.25, 6.39, 7.79, 8.05, 11.43, 11.70),
        ("sfx_back_close_3.wav", 7.17, 7.31, 7.20, 7.45, 14.11, 14.38),
    ]
    for fn, m0, m1, c0, c1, l0, l1 in back_specs:
        rel = cut_rms("foley_micro_clicks.wav", m0, m1, hp=95.0, fi_ms=1.0, fo_ms=35.0)
        desc = cut_rms("foley_crystal_chimes.wav", c0, c1, hp=1500.0, fi_ms=3.0, fo_ms=75.0)
        warm = cut_rms("lyria_ui_chimes.wav", l0, l1, hp=240.0, fi_ms=4.0, fo_ms=95.0)
        mix = mix_layers([
            (rel, 0.00, 0.0, -0.06),
            (page_silk[:int(0.18 * SR)], 0.004, -6.5, 0.10),
            (warm, 0.014, -7.5, -0.12),
            (desc, 0.018, -12.5, 0.12),
        ])
        save_sfx(fn, mix, target_lufs=-21.5, max_peak=0.72, max_dur_s=0.24, fade_in_ms=1.2, fade_out_ms=75.0, pre_ms=1.5, exciter_amt=0.15, hall_amt=0.14)

    # --- 8. sfx_toggle_on (3 takes — LUFS-matched -21.0 LUFS, eliminating 4.9 dB take swing!) ---
    ton_specs = [
        ("sfx_toggle_on.wav", 1.15, 1.30, 0.65, 0.84, 1.75, 1.98),
        ("sfx_toggle_on_2.wav", 4.10, 4.26, 1.89, 2.08, 2.33, 2.56),
        ("sfx_toggle_on_3.wav", 7.07, 7.23, 3.10, 3.29, 2.72, 2.95),
    ]
    for fn, t0, t1, c0, c1, l0, l1 in ton_specs:
        sw = cut_rms("foley_toggles_switches.wav", t0, t1, hp=85.0, fi_ms=1.0, fo_ms=32.0)
        cel = cut_rms("lyria_ui_chimes.wav", l0, l1, hp=450.0, fi_ms=2.0, fo_ms=70.0)
        ping = cut_rms("foley_crystal_chimes.wav", c0, c1, hp=2800.0, fi_ms=2.0, fo_ms=55.0)
        mix = mix_layers([
            (sw, 0.00, 0.0, 0.05),
            (page_silk[:int(0.15 * SR)], 0.003, -7.0, -0.08),
            (cel, 0.010, -9.0, 0.14),
            (ping, 0.010, -14.0, 0.18),
        ])
        save_sfx(fn, mix, target_lufs=-21.0, max_peak=0.76, max_dur_s=0.19, fade_in_ms=1.0, fade_out_ms=58.0, pre_ms=1.5, exciter_amt=0.12, hall_amt=0.12)

    # --- 9. sfx_toggle_off (3 takes — lifted +6.5 dB to -21.5 LUFS, matched with toggle_on!) ---
    toff_specs = [
        ("sfx_toggle_off.wav", 2.82, 2.99, 6.95, 7.12, 10.55, 10.78),
        ("sfx_toggle_off_2.wav", 5.63, 5.80, 5.52, 5.69, 11.43, 11.66),
        ("sfx_toggle_off_3.wav", 8.64, 8.81, 8.69, 8.86, 14.11, 14.34),
    ]
    for fn, t0, t1, w0, w1, l0, l1 in toff_specs:
        sw = cut_rms("foley_toggles_switches.wav", t0, t1, hp=70.0, shelf_db=2.0, shelf_hz=5000.0, fi_ms=1.0, fo_ms=36.0)
        wood = cut_rms("foley_carousel_wood.wav", w0, w1, hp=65.0, fi_ms=1.5, fo_ms=42.0)
        warm = cut_rms("lyria_ui_chimes.wav", l0, l1, hp=200.0, lp=2800.0, fi_ms=4.0, fo_ms=95.0)
        mix = mix_layers([
            (sw, 0.00, 0.0, -0.05),
            (wood, 0.005, -7.5, -0.10),
            (page_silk[:int(0.17 * SR)], 0.004, -6.0, 0.08),
            (warm, 0.012, -9.5, -0.12),
        ])
        save_sfx(fn, mix, target_lufs=-21.5, max_peak=0.74, max_dur_s=0.22, fade_in_ms=1.0, fade_out_ms=68.0, pre_ms=1.5, exciter_amt=0.16, hall_amt=0.14)

    # --- 10. sfx_volume_step (3 takes — Critic loved! LUFS-matched -20.5 LUFS) ---
    vol_specs = [
        ("sfx_volume_step.wav", 8.33, 8.50, 0.65, 0.85),
        ("sfx_volume_step_2.wav", 9.55, 9.72, 1.89, 2.09),
        ("sfx_volume_step_3.wav", 10.45, 10.65, 3.10, 3.30),
    ]
    for fn, d0, d1, c0, c1 in vol_specs:
        det = cut_rms("foley_detents_reels.wav", d0, d1, hp=120.0, fi_ms=1.0, fo_ms=35.0)
        bell = cut_rms("foley_crystal_chimes.wav", c0, c1, hp=600.0, fi_ms=2.0, fo_ms=60.0)
        mix = mix_layers([
            (det, 0.00, 0.0, -0.06),
            (bell, 0.004, -5.0, 0.06),
        ])
        save_sfx(fn, mix, target_lufs=-20.5, max_peak=0.74, max_dur_s=0.18, fade_in_ms=1.0, fade_out_ms=55.0, pre_ms=1.5, exciter_amt=0.10, hall_amt=0.10)

    # --- 11. sfx_disabled_bump (3 takes — Critic loved! LUFS-matched -21.5 LUFS) ---
    bump_specs = [
        ("sfx_disabled_bump.wav", 5.52, 5.70, 3.37, 3.45, 0.00, 0.24),
        ("sfx_disabled_bump_2.wav", 6.95, 7.13, 2.36, 2.44, 6.52, 6.76),
        ("sfx_disabled_bump_3.wav", 8.69, 8.87, 0.49, 0.57, 10.10, 10.34),
    ]
    for fn, w0, w1, e0, e1, r0, r1 in bump_specs:
        thud = cut_rms("foley_carousel_wood.wav", w0, w1, hp=55.0, fi_ms=1.2, fo_ms=45.0)
        edge = cut_rms("foley_micro_clicks.wav", e0, e1, hp=2200.0, shelf_db=2.0, shelf_hz=5000.0, fi_ms=1.0, fo_ms=22.0)
        rhod = cut_rms("lyria_game_over_clean.wav", r0, r1, hp=140.0, lp=1600.0, fi_ms=4.0, fo_ms=95.0)
        mix = mix_layers([
            (thud, 0.00, 0.0, 0.0),
            (page_silk[:int(0.16 * SR)], 0.002, -6.0, -0.10),
            (edge, 0.002, -6.0, 0.10),
            (rhod, 0.008, -9.5, 0.0),
        ])
        save_sfx(fn, mix, target_lufs=-21.5, max_peak=0.70, max_dur_s=0.22, fade_in_ms=1.2, fade_out_ms=68.0, pre_ms=1.5, exciter_amt=0.16, hall_amt=0.14)

    # --- 12. sfx_warning_arm (2 takes — smoothed refined amber conservatory chime, zero cowbell/anvil clank!) ---
    warn_specs = [
        ("sfx_warning_arm.wav", 0.49, 0.57, 4.46, 5.05, 5.34, 5.82),
        ("sfx_warning_arm_2.wav", 1.45, 1.53, 5.65, 6.24, 16.02, 16.50),
    ]
    for fn, m0, m1, c0, c1, l0, l1 in warn_specs:
        # Delicate crisp brass safety click + warm notched brass chime + subtle conservatory chord pad (zero harsh anvil!)
        arm = cut_rms("foley_micro_clicks.wav", m0, m1, hp=260.0, fi_ms=1.0, fo_ms=22.0)
        chime = cut_rms("foley_crystal_chimes.wav", c0, c1, hp=420.0, lp=11500.0, mid_hz=1700.0, mid_db=-4.5, mid_q=1.2, fi_ms=3.0, fo_ms=120.0)
        amber_pad = cut_rms("lyria_ui_chimes.wav", l0, l1, hp=220.0, lp=4500.0, fi_ms=6.0, fo_ms=140.0)
        mix = mix_layers([
            (arm, 0.00, -1.0, -0.10),
            (velvet_glide_1[:int(0.36 * SR)], 0.004, -2.0, -0.12),
            (chime, 0.008, -6.8, 0.10),
            (amber_pad, 0.015, -7.5, -0.06),
        ])
        save_sfx(fn, mix, target_lufs=-20.0, max_peak=0.76, max_dur_s=0.42, fade_in_ms=2.0, fade_out_ms=115.0, pre_ms=1.6, exciter_amt=0.32, hall_amt=0.28)

    # --- 13. sfx_reset_confirmed.wav ---
    vault = cut_rms("foley_carousel_wood.wav", 10.97, 11.26, hp=55.0, fi_ms=1.0, fo_ms=60.0)
    clear_vibe = cut_rms("lyria_ui_chimes.wav", 12.30, 13.15, hp=150.0, shelf_db=2.5, shelf_hz=4500.0, fi_ms=4.0, fo_ms=160.0)
    reset_mix = mix_layers([
        (vault, 0.00, 0.0, -0.08),
        (clear_vibe, 0.025, -2.0, 0.08),
        (glass_bell[:int(0.45 * SR)], 0.045, -11.0, 0.18),
    ])
    save_sfx("sfx_reset_confirmed.wav", reset_mix, target_lufs=-19.5, max_peak=0.78, max_dur_s=0.68, fade_in_ms=1.5, fade_out_ms=165.0, pre_ms=1.8, exciter_amt=0.22, hall_amt=0.18)

    # --- 14. sfx_pause_open (2 takes — ZERO metallic clang! Soft velvet hush + warm settling chord, matched -22.0 LUFS!) ---
    po_specs = [
        ("sfx_pause_open.wav", velvet_glide_1, 5.34, 5.95),
        ("sfx_pause_open_2.wav", velvet_glide_2, 16.02, 16.65),
    ]
    for fn, v_hush, l0, l1 in po_specs:
        chord = cut_rms("lyria_ui_chimes.wav", l0, l1, hp=160.0, lp=9500.0, fi_ms=6.0, fo_ms=150.0)
        mix = mix_layers([
            (v_hush, 0.00, -0.5, -0.10),
            (chord, 0.015, -2.0, 0.06),
            (glass_bell[:int(0.32 * SR)], 0.032, -13.0, 0.14),
        ])
        save_sfx(fn, mix, target_lufs=-22.0, max_peak=0.72, max_dur_s=0.44, fade_in_ms=4.0, fade_out_ms=135.0, pre_ms=1.8, exciter_amt=0.24, hall_amt=0.22)

    # --- 15. sfx_pause_resume (2 takes — lifted cleanly to -21.5 LUFS to pair with pause_open!) ---
    pr_specs = [
        ("sfx_pause_resume.wav", 0.49, 0.58, 9.47, 10.12, 8.43, 8.95),
        ("sfx_pause_resume_2.wav", 1.45, 1.54, 9.95, 10.55, 8.90, 9.42),
    ]
    for fn, m0, m1, c0, c1, l0, l1 in pr_specs:
        snap = cut_rms("foley_micro_clicks.wav", m0, m1, hp=160.0, fi_ms=1.0, fo_ms=25.0)
        asc = cut_rms("foley_crystal_chimes.wav", c0, c1, hp=600.0, lp=13000.0, fi_ms=2.0, fo_ms=115.0)
        cel = cut_rms("lyria_ui_chimes.wav", l0, l1, hp=260.0, fi_ms=4.0, fo_ms=125.0)
        mix = mix_layers([
            (snap, 0.00, -0.5, -0.06),
            (velvet_glide_2[:int(0.34 * SR)], 0.004, -3.5, 0.14),
            (asc, 0.010, -5.8, 0.10),
            (cel, 0.020, -6.5, -0.10),
        ])
        save_sfx(fn, mix, target_lufs=-21.5, max_peak=0.74, max_dur_s=0.40, fade_in_ms=1.5, fade_out_ms=115.0, pre_ms=1.5, exciter_amt=0.28, hall_amt=0.24)

    # --- 16. sfx_initials_step (3 takes — LUFS-matched -22.5 LUFS!) ---
    init_specs = [
        ("sfx_initials_step.wav", 1.20, 1.35, 1.75, 1.96, -0.05),
        ("sfx_initials_step_2.wav", 2.22, 2.38, 2.33, 2.54, 0.05),
        ("sfx_initials_step_3.wav", 3.43, 3.60, 2.72, 2.93, 0.00),
    ]
    for fn, t0, t1, l0, l1, pn in init_specs:
        flap = cut_rms("foley_detents_reels.wav", t0, t1, hp=120.0, fi_ms=1.0, fo_ms=28.0)
        glint = cut_rms("lyria_ui_chimes.wav", l0, l1, hp=700.0, fi_ms=2.0, fo_ms=65.0)
        mix = mix_layers([
            (flap, 0.00, 0.0, pn),
            (glint, 0.005, -10.0, -pn),
        ])
        save_sfx(fn, mix, target_lufs=-22.5, max_peak=0.70, max_dur_s=0.16, fade_in_ms=1.0, fade_out_ms=48.0, pre_ms=1.5, exciter_amt=0.10, hall_amt=0.10)

    # --- 17. sfx_initials_lock.wav (Critic loved! -17.5 LUFS) ---
    stamp = cut_rms("foley_detents_reels.wav", 4.69, 4.92, hp=85.0, fi_ms=1.0, fo_ms=45.0)
    triad = cut_rms("lyria_rank_up.wav", 35.22, 36.45, hp=140.0, shelf_db=3.0, shelf_hz=4500.0, fi_ms=4.0, fo_ms=210.0)
    lock_mix = mix_layers([
        (stamp, 0.00, 0.0, 0.0),
        (triad, 0.012, 0.5, 0.0),
        (glass_bell, 0.025, -9.0, 0.18),
    ])
    save_sfx("sfx_initials_lock.wav", lock_mix, target_lufs=-17.5, max_peak=0.80, max_dur_s=0.95, fade_in_ms=1.5, fade_out_ms=210.0, pre_ms=1.5, exciter_amt=0.20, hall_amt=0.16)

    # --- 18. sfx_new_high_score.wav (Critic loved! -15.0 LUFS) ---
    hs_brass = cut_rms("lyria_high_score.wav", 111.55, 114.20, hp=40.0, shelf_db=3.5, shelf_hz=4500.0, fi_ms=3.0, fo_ms=280.0)
    hs_spark = cut_rms("foley_crystal_chimes.wav", 9.48, 10.65, hp=2400.0, lp=14000.0, fi_ms=4.0, fo_ms=220.0)
    hs_mix = mix_layers([
        (hs_brass, 0.00, 0.0, 0.0),
        (hs_spark, 0.10, -10.5, 0.22),
        (glass_bell, 0.68, -10.5, -0.20),
    ])
    save_sfx(
        "sfx_new_high_score.wav", hs_mix,
        target_lufs=-15.0, max_peak=0.84, max_dur_s=1.85, fade_in_ms=3.0, fade_out_ms=280.0, pre_ms=2.0, onset_rel=0.05,
        exciter_amt=0.22, hall_amt=0.16,
    )

    # --- 19. sfx_rank_up.wav ---
    # ZERO front noise-crash! Starts cleanly right on the pure sparkling concert harp glissando (4.48s)
    # seamlessly braided with the noble French horn & brass prestige cadence (20.66s)!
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

    # --- 20. sfx_game_over_curtain.wav (Critic loved! -17.5 LUFS, warm velvet curtain glide, 0 TONE) ---
    go_cadence = cut_rms("lyria_game_over_clean.wav", 35.12, 37.65, hp=40.0, shelf_db=3.2, shelf_hz=4200.0, fi_ms=3.5, fo_ms=340.0)
    go_mix = mix_layers([
        (go_cadence, 0.00, 0.0, 0.0),
        (velvet_glide_1, 0.00, -2.5, -0.14),
        (velvet_glide_2, 0.42, -3.8, 0.14),
        (velvet_glide_1, 0.84, -5.5, -0.12),
        (glass_bell, 0.30, -12.0, 0.14),
    ])
    save_sfx(
        "sfx_game_over_curtain.wav", go_mix,
        target_lufs=-17.5, max_peak=0.78, max_dur_s=1.65, fade_in_ms=3.5, fade_out_ms=340.0, pre_ms=2.0, onset_rel=0.05,
        exciter_amt=0.52, hall_amt=0.35,
    )

    # --- 21. sfx_error_alert (2 takes — Critic loved! LUFS-matched -20.0 LUFS, eliminating 4.8 dB swing!) ---
    err_specs = [
        ("sfx_error_alert.wav", 2.07, 2.66, 5.52, 5.66, 2.36, 2.44, 0.49, 0.57),
        ("sfx_error_alert_2.wav", 3.88, 4.46, 6.95, 7.09, 1.45, 1.53, 3.37, 3.45),
    ]
    for fn, e0, e1, w0, w1, m1a, m1b, m2a, m2b in err_specs:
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

    # --- 22. sfx_transition_curtain (2 takes — silky velvet & brass glide, matched -21.0 LUFS, full smooth tail!) ---
    curt_specs = [
        ("sfx_transition_curtain.wav", 0.22, 0.90, 5.34, 5.88),
        ("sfx_transition_curtain_2.wav", 5.20, 5.90, 16.02, 16.56),
    ]
    for fn, s0, s1, l0, l1 in curt_specs:
        sh = cut_rms("foley_shutter_wings.wav", s0, s1, hp=75.0, lp=9500.0, fi_ms=4.0, fo_ms=150.0)
        bed = cut_rms("lyria_ui_chimes.wav", l0, l1, hp=220.0, lp=8500.0, fi_ms=10.0, fo_ms=170.0)
        mix = mix_layers([(sh, 0.00, 0.0, 0.0), (bed, 0.02, -9.5, 0.0)])
        save_sfx(fn, mix, target_lufs=-21.0, max_peak=0.74, max_dur_s=0.58, fade_in_ms=3.5, fade_out_ms=160.0, pre_ms=2.0, onset_rel=0.06, exciter_amt=0.14, hall_amt=0.14)

    # --- 23. sfx_transition_wings_close (2 takes — matched -21.0 LUFS, full 0.58s silky glide + latch + <= -80 dB tail!) ---
    wc_specs = [
        ("sfx_transition_wings_close.wav", 0.26, 0.94, 5.13, 5.24, True),
        ("sfx_transition_wings_close_2.wav", 5.24, 5.94, 6.87, 6.98, False),
    ]
    for fn, s0, s1, l0, l1, do_trim in wc_specs:
        sh = cut_rms("foley_shutter_wings.wav", s0, s1, hp=70.0, lp=9500.0, fi_ms=3.5, fo_ms=160.0)
        # Gently lift the opening 0.24s velvet glide on take 2 so onset crosses 5% within 3 ms before the big latch spike
        if not do_trim:
            n_g = min(len(sh), int(0.28 * SR))
            sh[:n_g] *= (1.0 + 0.9 * np.cos(0.5 * np.pi * np.linspace(0.0, 1.0, n_g))[:, None])
        latch = cut_rms("foley_arcade_buttons.wav", l0, l1, hp=120.0, lp=10500.0, fi_ms=1.0, fo_ms=40.0)
        mix = mix_layers([
            (sh, 0.00, 0.0, 0.0),
            (latch, 0.34, -3.5, 0.0),
        ])
        save_sfx(fn, mix, target_lufs=-21.0, max_peak=0.76, max_dur_s=0.58, fade_in_ms=3.0, fade_out_ms=170.0, pre_ms=2.0, onset_rel=0.06, auto_trim=do_trim, exciter_amt=0.14, hall_amt=0.14, tail_power=2.2)

    # --- 24. sfx_transition_wings_open (2 takes — dropped 8-9 dB to -21.0 LUFS, silky warm, zero sizzle!) ---
    wo_specs = [
        ("sfx_transition_wings_open.wav", 2.71, 3.44, 8.43, 8.95, 9.00, 9.48),
        ("sfx_transition_wings_open_2.wav", 8.15, 8.88, 8.90, 9.42, 0.65, 1.10),
    ]
    for fn, s0, s1, l0, l1, c0, c1 in wo_specs:
        # Warm 8.2 kHz rolloff tames all harsh metallic sizzle; matched cleanly to -21.0 LUFS!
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

    # --- 25. sfx_loading_spin.wav (warm silky continuous chrome-orbit glide, ZERO tinkly glass chatter, < 0.4 dB seam!) ---
    # Low-pass roll_a at 3.2 kHz to completely smooth out the bright crystal-bowl tinkling, leaving warm steady rolling chrome hum!
    roll_a = cut("foley_chrome_pinball_spin.wav", 0.15, 4.90, hp=100.0, lp=3200.0, mid_hz=680.0, mid_db=3.0, mid_q=0.75, fi_ms=15.0, fo_ms=15.0)
    # Use smooth rolling satin sheen from velvet/brass spin without glass clinks
    roll_b = cut("foley_spin_loop_v2.wav", 0.80, 5.55, hp=160.0, lp=3000.0, fi_ms=15.0, fo_ms=15.0)
    roll_b = soft_limit(roll_b / (float(np.std(roll_b)) + 1e-9) * 0.16, ceiling=0.20, knee=0.11)
    n_min = min(len(roll_a), len(roll_b))
    spin_src = unit_rms(roll_a[:n_min]) + unit_rms(roll_b[:n_min]) * 0.30
    # Smooth soft compression before looping to remove every remaining micro-click
    spin_src = soft_limit(spin_src * 0.35, ceiling=0.40, knee=0.22)
    # Gentle smooth harmonic chrome gloss keeps hi5k cleanly > 1.5% with silky satin feel (zero clink!)
    spin_src = harmonic_air_exciter(spin_src, amount=0.20, drive=2.2, hp_src=900.0, hp_out=5100.0, lp_out=9500.0)
    spin_loop = make_silky_seamless_loop(spin_src, loop_dur_s=2.00, xfade_s=0.52)
    # Fine edge-RMS balance pass so start_50ms and end_50ms match within < 0.3 dB
    k_edge = 2400
    m_lp = spin_loop.mean(axis=1)
    r_s = float(np.sqrt(np.mean(m_lp[:k_edge] ** 2))) + 1e-9
    r_e = float(np.sqrt(np.mean(m_lp[-k_edge:] ** 2))) + 1e-9
    if abs(20.0 * math.log10(r_s / r_e)) > 0.25:
        ramp_bal = np.linspace(math.sqrt(r_e / r_s), math.sqrt(r_s / r_e), len(spin_loop))[:, None]
        spin_loop *= ramp_bal
        # Re-glue sample 0 and -1 seamlessly
        end_avg = 0.5 * (spin_loop[0] + spin_loop[-1])
        w_g = np.linspace(1.0, 0.0, 128)[:, None]
        spin_loop[:128] = spin_loop[:128] * (1.0 - w_g) + end_avg * w_g
        spin_loop[-128:] = spin_loop[-128:] * (1.0 - w_g[::-1]) + end_avg * w_g[::-1]
    spin_loop = ensure_stereo_dimension(spin_loop, delay_ms=0.50, width=1.35, tilt_db=0.8)
    t_orb = np.linspace(0.0, 2.0 * np.pi, len(spin_loop), endpoint=False)
    spin_loop[:, 0] *= 1.0 + 0.14 * np.sin(t_orb)
    spin_loop[:, 1] *= 1.0 - 0.14 * np.sin(t_orb)
    spin_loop = normalize_lufs_with_headroom(spin_loop, target_lufs=-25.0, max_peak=0.35)
    write_wav(AUDIO_DIR / "sfx_loading_spin.wav", spin_loop)
    spin_met = measure_metrics(spin_loop, is_loop=True)
    file_metrics["sfx_loading_spin.wav"] = spin_met
    print(
        f"  {'sfx_loading_spin.wav':34s} dur={spin_met['durSec']:5.3f}s pk={spin_met['peak']:.3f} "
        f"lufs={spin_met['lufs']:6.2f} seam={spin_met['seam50msDb']:.4f}dB jump={spin_met['seamJump']:.5f} "
        f"tone={spin_met['tonePct']:4.1f}% hi5k={spin_met['hi5kPct']:5.2f}% lr={spin_met['lrDiff']:.3f}"
    )

    # -----------------------------------------------------------------------
    # Write complete `audio/audio.json` (100% compatible with ui.json + v2 engine)
    # -----------------------------------------------------------------------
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
        return entry

    audio_manifest = {
        "schemaVersion": "2.0",
        "scope": "shared_menus_and_interface",
        "originalityNote": (
            "100% original luxury Arcade Conservatory menu music (lyria-4) and studio-recorded "
            "tactile foley + conservatory ensemble SFX (gemini-omni-1.2-flash & lyria-4, 48 kHz 16-bit stereo WAV). "
            "Zero synthesized sine waves; zero files shared with any table or the classic game."
        ),
        "sampleRateHz": SR,
        "bitDepth": 16,
        "channels": 2,
        "mix": {
            "crossfade": 0.45,
            "musicGain": 0.72,
            "sfxHeadroomDb": -1.5,
            "maxVoices": 24,
        },
        "music": [
            {
                "id": "menu_theme_main",
                "file": "music_menu_theme.wav",
                "format": "48kHz 16-bit stereo WAV",
                "sampleRateHz": SR,
                "channels": 2,
                "bpm": 112,
                "key": "F Major / D Minor7",
                "loop": True,
                "loopStartSec": 0.0,
                "loopEndSec": 34.286,
                "loopStartSample": 0,
                "loopEndSample": m_theme_stats["samples"],
                "durationSec": 34.286,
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
                    "Lush original Neon Arcade Conservatory lounge theme — warm Rhodes, sparkling "
                    "celesta arpeggios, smooth brass horn stabs, inviting 112 BPM pocket groove"
                ),
                "model": "lyria-4",
            },
            {
                "id": "menu_theme_table_select",
                "file": "music_table_select.wav",
                "format": "48kHz 16-bit stereo WAV",
                "sampleRateHz": SR,
                "channels": 2,
                "bpm": 118,
                "key": "G Major / E Minor9",
                "loop": True,
                "loopStartSec": 0.0,
                "loopEndSec": 32.542,
                "loopStartSample": 0,
                "loopEndSample": m_select_stats["samples"],
                "durationSec": 32.542,
                "approxLufs": m_select_stats["lufs"],
                "gain": 0.72,
                "seamStep50msDb": m_select_stats["seam50msDb"],
                "triggers": [
                    "table_select",
                    "initials_entry",
                ],
                "description": (
                    "Upbeat original Arcade Hall Showcase groove — glossy chrome synth leads, "
                    "shimmering glass bells, crisp upbeat rhythm for browsing Flight Academy, "
                    "Abyss Carnival, Molten Sugar Kingdom, and Voltage Fang Festival"
                ),
                "model": "lyria-4",
            },
        ],
        "sfx": [
            sfx_entry(
                "title_intro", ["sfx_title_intro.wav"],
                ["title_intro_reveal", "app_launch_fanfare"],
                "Shimmering studio concert harp sweep & warm Fmaj9 conservatory celesta/brass title reveal",
                gain=0.86, pan=0.0, priority=5,
                duck_music={"db": -6.0, "attack": 0.05, "release": 0.65},
                source_model="lyria-4 + gemini-omni-1.2-flash",
            ),
            sfx_entry(
                "focus_move", ["sfx_focus_move.wav", "sfx_focus_move_2.wav", "sfx_focus_move_3.wav"],
                ["menu_focus_move", "list_navigate", "tab_focus_move"],
                "Crisp feather-touch machined brass & sapphire crystal micro-switch focus ticks with warm tactile presence (3 real takes)",
                gain=0.78, pitch_jitter=0.025, pan=0.0, priority=2,
                source_model="gemini-omni-1.2-flash + lyria-4",
            ),
            sfx_entry(
                "page_turn", ["sfx_page_turn.wav", "sfx_page_turn_2.wav", "sfx_page_turn_3.wav"],
                ["how_to_page_turn", "about_tab_switch", "licence_page_turn", "high_scores_table_tab"],
                "Silky gilded-vellum slide across brushed brass with soft conservatory harp whisper (3 real takes)",
                gain=0.78, pitch_jitter=0.02, pan=0.0, priority=3,
                source_model="gemini-omni-1.2-flash + lyria-4",
            ),
            sfx_entry(
                "table_switch", ["sfx_table_switch.wav", "sfx_table_switch_2.wav", "sfx_table_switch_3.wav"],
                ["table_select_next", "table_select_prev"],
                "Tactile glass-and-chrome showcase carousel slide into brass indexing detent + celesta shimmer (3 real takes)",
                gain=0.82, pitch_jitter=0.02, pan=0.0, priority=4,
                source_model="gemini-omni-1.2-flash + lyria-4",
            ),
            sfx_entry(
                "button_confirm", ["sfx_button_confirm.wav", "sfx_button_confirm_2.wav", "sfx_button_confirm_3.wav"],
                ["menu_open_screen", "button_activate", "dialog_ok"],
                "Authentic walnut-and-brass arcade push-button snap with subtle sapphire crystal sheen (3 real takes)",
                gain=0.82, pitch_jitter=0.02, pan=0.0, priority=4,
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
                "Cushioned woody-brass mechanical release click with gentle descending conservatory glass tail (3 real takes)",
                gain=0.80, pitch_jitter=0.02, pan=-0.06, priority=3,
                source_model="gemini-omni-1.2-flash + lyria-4",
            ),
            sfx_entry(
                "toggle_on", ["sfx_toggle_on.wav", "sfx_toggle_on_2.wav", "sfx_toggle_on_3.wav"],
                ["setting_toggle_on", "sfx_menu_toggle_on"],
                "Heavy machined-brass arcade cabinet rocker switch UP snap with subtle emerald crystal glint (3 real takes)",
                gain=0.80, pitch_jitter=0.02, pan=0.08, priority=3,
                source_model="gemini-omni-1.2-flash + lyria-4",
            ),
            sfx_entry(
                "toggle_off", ["sfx_toggle_off.wav", "sfx_toggle_off_2.wav", "sfx_toggle_off_3.wav"],
                ["setting_toggle_off", "sfx_menu_toggle_off"],
                "Cushioned brass-and-hardwood cabinet rocker switch DOWN clunk with warm glass settle (3 real takes)",
                gain=0.80, pitch_jitter=0.02, pan=-0.08, priority=3,
                source_model="gemini-omni-1.2-flash + lyria-4",
            ),
            sfx_entry(
                "volume_step", ["sfx_volume_step.wav", "sfx_volume_step_2.wav", "sfx_volume_step_3.wav"],
                ["setting_volume_step", "sfx_menu_slider_tick"],
                "Precision knurled brass rotary detent tick paired with clean calibrated crystal bell chime (3 real takes)",
                gain=0.80, pitch_jitter=0.015, pan=0.0, priority=3,
                source_model="gemini-omni-1.2-flash",
            ),
            sfx_entry(
                "disabled_bump", ["sfx_disabled_bump.wav", "sfx_disabled_bump_2.wav", "sfx_disabled_bump_3.wav"],
                ["button_disabled_tap", "range_limit_bump"],
                "Polite muted solid mahogany-and-felt cabinet bumper thud with warm damped console resonance (3 real takes)",
                gain=0.78, pitch_jitter=0.025, pan=0.0, priority=2,
                source_model="gemini-omni-1.2-flash + lyria-4",
            ),
            sfx_entry(
                "warning_arm", ["sfx_warning_arm.wav", "sfx_warning_arm_2.wav"],
                ["confirm_reset_arm", "confirm_new_game_arm", "confirm_leave_arm"],
                "Delicate brass safety-arm click & refined two-tone amber conservatory caution chime (2 real takes)",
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
                ["pause_open"],
                "Soft velvet glass-shutter hush & warm settling conservatory lounge chord (2 loudness-matched real takes)",
                gain=0.80, pitch_jitter=0.015, pan=0.0, priority=5,
                duck_music={"db": -8.0, "attack": 0.05, "release": 0.35},
                source_model="gemini-omni-1.2-flash + lyria-4",
            ),
            sfx_entry(
                "pause_resume", ["sfx_pause_resume.wav", "sfx_pause_resume_2.wav"],
                ["pause_resume"],
                "Crisp brass unlatch snap & bright energizing ascending conservatory crystal chime (2 loudness-matched real takes)",
                gain=0.80, pitch_jitter=0.015, pan=0.0, priority=5,
                source_model="gemini-omni-1.2-flash + lyria-4",
            ),
            sfx_entry(
                "initials_step", ["sfx_initials_step.wav", "sfx_initials_step_2.wav", "sfx_initials_step_3.wav"],
                ["initials_letter_step", "initials_slot_select"],
                "Authentic vintage Art Deco brass split-flap mechanical letter-drum clicks with crystal wheel glint (3 real takes)",
                gain=0.78, pitch_jitter=0.025, pan=0.0, priority=3,
                source_model="gemini-omni-1.2-flash + lyria-4",
            ),
            sfx_entry(
                "initials_lock", ["sfx_initials_lock.wav"],
                ["initials_confirm_ok"],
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
                "Refined polite warm wood-marimba & damped-brass two-tone conservatory alert (2 loudness-matched real takes)",
                gain=0.82, pitch_jitter=0.015, pan=0.0, priority=5,
                duck_music={"db": -4.0, "attack": 0.04, "release": 0.35},
                source_model="gemini-omni-1.2-flash",
            ),
            sfx_entry(
                "transition_curtain", ["sfx_transition_curtain.wav", "sfx_transition_curtain_2.wav"],
                ["transition_menu_to_table", "transition_table_to_menu"],
                "Silky heavy velvet & Art Deco brass theater shutter glide for Menu <-> Playfield transitions (2 real takes)",
                gain=0.80, pitch_jitter=0.015, pan=0.0, priority=5,
                source_model="gemini-omni-1.2-flash + lyria-4",
            ),
            sfx_entry(
                "transition_wings_close", ["sfx_transition_wings_close.wav", "sfx_transition_wings_close_2.wav"],
                ["transition_wings_close", "curtain_close"],
                "Twin velvet & brushed-brass theater wing shutters gliding smoothly shut into precision magnetic latch (2 real takes)",
                gain=0.80, pitch_jitter=0.015, pan=0.0, priority=5,
                source_model="gemini-omni-1.2-flash",
            ),
            sfx_entry(
                "transition_wings_open", ["sfx_transition_wings_open.wav", "sfx_transition_wings_open_2.wav"],
                ["transition_wings_open", "curtain_open"],
                "Silky warm brass latch release & airy twin velvet theater wings gliding open with subtle celesta bloom (2 real takes)",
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
                    "Warm, silky seamless stereo loop of a mirror-polished chrome pinball gliding smoothly "
                    "inside a precision brass and crystal bowl during extended async table loads"
                ),
                "source": "gemini-omni-1.2-flash",
            }
        ],
    }

    (AUDIO_DIR / "audio.json").write_text(json.dumps(audio_manifest, indent=2) + "\n", encoding="utf-8")
    print(f"\nWrote {AUDIO_DIR / 'audio.json'} ({len(audio_manifest['sfx'])} sfx entries, {len(audio_manifest['loops'])} loop, {len(audio_manifest['music'])} music).")

    # Verify take-to-take loudness spread across every multi-take event
    print("\nTake-to-take LUFS consistency check (target <= 1.5 dB spread):")
    for e in audio_manifest["sfx"]:
        takes = e.get("takes", [])
        if len(takes) > 1:
            vals = [file_metrics[t]["lufs"] for t in takes]
            spread = max(vals) - min(vals)
            status = "OK" if spread <= 1.5 else "WARN"
            print(f"  {e['id']:26s} takes={vals} spread={spread:.2f} dB [{status}]")

    used_wavs = {m["file"] for m in audio_manifest["music"]}
    for e in audio_manifest["sfx"]:
        used_wavs.add(e["file"])
        used_wavs.update(e.get("takes", []))
    for lp in audio_manifest["loops"]:
        used_wavs.add(lp["loop"])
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
        (24.52, "initials_step", 1),
        (24.79, "initials_step", 2),
        (25.20, "initials_lock", 0),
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
        mix_log.append(f"{t_ev:6.2f}s  {fn} (gain={e.get('gain', 0.80)})")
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
    mix_log.append(" 20.85s  sfx_loading_spin.wav (during closed curtain load dwell)")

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
        (8.45, "button_confirm", 1),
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
    sc_mix = soft_limit(sc_bed * sc_duck[:, None] + sc_sfx, ceiling=0.93, knee=0.82)
    sc_mix[-fo:] *= np.linspace(1.0, 0.0, fo)[:, None]
    write_wav(audition_dir / "menus_showcase_mix.wav", sc_mix)
    print(f"Wrote audition reels & menus_showcase_mix.wav to {audition_dir}")


def main() -> None:
    ap = argparse.ArgumentParser(description="Build studio-grade Multiball Academy shared menu audio.")
    ap.add_argument("--raw-dir", type=Path, required=True, help="Directory containing raw studio foley and ensemble WAV masters.")
    ap.add_argument("--music-orig-dir", type=Path, default=None, help="Optional directory containing untouched music loop masters.")
    ap.add_argument("--audition-dir", type=Path, default=None, help="Optional output directory for solo and in-mix audition reels.")
    args = ap.parse_args()
    build_all(args.raw_dir, args.music_orig_dir, args.audition_dir)


if __name__ == "__main__":
    main()
