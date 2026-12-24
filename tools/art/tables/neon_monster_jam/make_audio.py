#!/usr/bin/env python3
"""
Voltage Fang Festival — Audio Mastering & Packager (`make_audio.py`).

AI-made audio (no microphone recordings), generated exclusively with Google models:
  - `gemini-omni-1.2-flash` close-mic stereo physical pinball & stage foley
  - `lyria-4` 48 kHz stereo distorted electric guitar, slap-bass, and arena-rock fanfares
  - `gemini-3.8-flash-tts` (`Algenib`) gravelly rooftop stadium rock MC callouts
  - `lyria-4` full-length music tracks looped at exact 64-beat downbeats with real bar-65
    tail carry-over crossfade + calibrated LUFS headroom

Zero synthetic sine oscillators or procedural noise effects.
Produces 48 kHz 16-bit stereo PCM WAVs + full stereo multi-take `audio/audio.json`.
"""

from __future__ import annotations

import argparse
import json
import math
import wave
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
AUDIO_DIR = HERE / "audio"
DEFAULT_RAW_DIR = HERE / "raw_takes"
SR = 48000

_WAV_CACHE: dict[Path, np.ndarray] = {}


def load_wav(path: Path) -> np.ndarray:
    if path in _WAV_CACHE:
        return _WAV_CACHE[path]
    with wave.open(str(path), "rb") as wf:
        ch = wf.getnchannels()
        sr = wf.getframerate()
        sw = wf.getsampwidth()
        n = wf.getnframes()
        raw = wf.readframes(n)
    if sr != SR:
        raise ValueError(f"Expected {SR} Hz, got {sr} Hz for {path}")
    if sw == 2:
        x = np.frombuffer(raw, "<i2").astype(np.float64) / 32768.0
    elif sw == 3:
        a = np.frombuffer(raw, np.uint8).reshape(-1, 3).astype(np.int32)
        x = (((a[:, 0] | (a[:, 1] << 8) | (a[:, 2] << 16)) ^ 0x800000).astype(np.int64) - 0x800000) / 8388608.0
    else:
        raise ValueError(f"Unsupported sample width {sw} for {path}")
    x = x.reshape(-1, ch)
    if ch == 1:
        x = np.repeat(x, 2, axis=1)
    elif ch > 2:
        x = x[:, :2]
    _WAV_CACHE[path] = x
    return x


def write_wav_16bit(path: Path, stereo: np.ndarray):
    path.parent.mkdir(parents=True, exist_ok=True)
    x = np.asarray(stereo, dtype=np.float64)
    if x.ndim == 1:
        x = np.stack([x, x], axis=-1)
    pcm = np.clip(np.round(x * 32767.0), -32768, 32767).astype(np.int16)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm.tobytes())


def db_to_lin(db: float) -> float:
    return 10.0 ** (db / 20.0)


def rms_db(x: np.ndarray) -> float:
    return round(20.0 * math.log10(float(np.sqrt(np.mean(x ** 2))) + 1e-12), 2)


def approx_lufs(x: np.ndarray) -> float:
    return round(rms_db(x) - 0.691, 2)


def slice_raw(src: Path, start_s: float, dur_s: float, trim_lead: bool = True, lead_ms: float = 2.0) -> np.ndarray:
    x = load_wav(src)
    i0 = max(0, int(round(start_s * SR)))
    i1 = min(len(x), i0 + int(round(dur_s * SR)))
    seg = x[i0:i1].copy()
    if len(seg) < 64:
        raise ValueError(f"Slice too short from {src} @ {start_s}s ({len(seg)} samples)")
    seg -= np.mean(seg, axis=0, keepdims=True)
    if trim_lead:
        pk = float(np.max(np.abs(seg))) + 1e-12
        hot = np.flatnonzero(np.max(np.abs(seg), axis=1) > pk * 0.06)
        if len(hot) > 0:
            onset = int(hot[0])
            keep_pre = int(SR * lead_ms / 1000.0)
            cut = max(0, onset - keep_pre)
            if cut > 0 and len(seg) - cut >= int(SR * 0.045):
                seg = seg[cut:]
    return seg


def resample_pitch(x: np.ndarray, semitones: float) -> np.ndarray:
    if abs(semitones) < 1e-4:
        return x.copy()
    rate = 2.0 ** (semitones / 12.0)
    n_out = max(64, int(round(len(x) / rate)))
    idx = np.linspace(0.0, len(x) - 1, n_out)
    out = np.empty((n_out, 2), dtype=np.float64)
    for c in range(2):
        out[:, c] = np.interp(idx, np.arange(len(x)), x[:, c])
    return out


def eq_sculpt(
    x: np.ndarray,
    hp_hz: float = 0.0,
    lp_hz: float = 0.0,
    shelf_hz: float = 5200.0,
    shelf_db: float = 0.0,
    peak_hz: float = 0.0,
    peak_db: float = 0.0,
    peak_q: float = 1.2,
    low_shelf_hz: float = 140.0,
    low_shelf_db: float = 0.0,
) -> np.ndarray:
    """Zero-phase FFT studio mastering console EQ."""
    n = len(x)
    nfft = 1 << int(math.ceil(math.log2(max(256, n))))
    freqs = np.fft.rfftfreq(nfft, 1.0 / SR)
    gain = np.ones_like(freqs)

    if hp_hz > 0.0:
        gain *= 1.0 / np.sqrt(1.0 + (hp_hz / np.maximum(freqs, 1.0)) ** 4)
        gain[0] = 0.0
    if lp_hz > 0.0:
        gain *= 1.0 / np.sqrt(1.0 + (freqs / lp_hz) ** 4)
    if abs(shelf_db) > 1e-3:
        t = 1.0 / (1.0 + np.exp(-(freqs - shelf_hz) / max(300.0, shelf_hz * 0.18)))
        gain *= 10.0 ** ((shelf_db * t) / 20.0)
    if abs(low_shelf_db) > 1e-3:
        t = 1.0 / (1.0 + np.exp((freqs - low_shelf_hz) / max(35.0, low_shelf_hz * 0.28)))
        gain *= 10.0 ** ((low_shelf_db * t) / 20.0)
    if peak_hz > 0.0 and abs(peak_db) > 1e-3:
        bw = peak_hz / max(0.3, peak_q)
        bell = np.exp(-0.5 * ((freqs - peak_hz) / bw) ** 2)
        gain *= 10.0 ** ((peak_db * bell) / 20.0)

    out = np.empty_like(x)
    for c in range(2):
        spec = np.fft.rfft(x[:, c], nfft)
        out[:, c] = np.fft.irfft(spec * gain, nfft)[:n]
    return out


def stereo_stage(
    x: np.ndarray,
    pan: float = 0.0,
    width: float = 1.15,
    haas_ms: float = 0.0,
    room_wet: float = 0.0,
    room_taps: list[tuple[float, float, float]] | None = None,
) -> np.ndarray:
    """Stereo imaging + optional baked concert-stage / cabinet early reflections."""
    out = x.copy()
    mid = 0.5 * (out[:, 0] + out[:, 1])
    side = 0.5 * (out[:, 0] - out[:, 1])
    out[:, 0] = mid + side * width
    out[:, 1] = mid - side * width

    if abs(haas_ms) > 0.05:
        shift = int(round(abs(haas_ms) * SR / 1000.0))
        if shift > 0 and shift < len(out):
            if haas_ms > 0:
                out[:, 1] = np.concatenate([np.zeros(shift), out[:-shift, 1]])
            else:
                out[:, 0] = np.concatenate([np.zeros(shift), out[:-shift, 0]])

    if room_wet > 1e-4:
        taps = room_taps or [
            (9.5, 0.42, -0.55),
            (16.2, 0.34, 0.62),
            (25.8, 0.24, -0.70),
            (37.4, 0.17, 0.72),
            (53.0, 0.11, -0.45),
        ]
        max_delay = int(math.ceil((max(t[0] for t in taps) + 25.0) * SR / 1000.0))
        buf = np.zeros((len(out) + max_delay, 2), dtype=np.float64)
        buf[:len(out)] = out
        wet = np.zeros_like(buf)
        mono = 0.5 * (out[:, 0] + out[:, 1])
        for d_ms, g, p in taps:
            d = int(round(d_ms * SR / 1000.0))
            ang = (p + 1.0) * math.pi * 0.25
            wet[d : d + len(mono), 0] += mono * g * math.cos(ang)
            wet[d : d + len(mono), 1] += mono * g * math.sin(ang)
        wet = eq_sculpt(wet, hp_hz=180.0, lp_hz=8800.0)
        out = buf + wet * room_wet

    if abs(pan) > 1e-3:
        p = max(-1.0, min(1.0, pan))
        lg = math.cos((p + 1.0) * math.pi * 0.25) * math.sqrt(2.0)
        rg = math.sin((p + 1.0) * math.pi * 0.25) * math.sqrt(2.0)
        out[:, 0] *= lg
        out[:, 1] *= rg
    return out


def pan_sweep(x: np.ndarray, pan_start: float, pan_end: float) -> np.ndarray:
    n = len(x)
    p = np.linspace(pan_start, pan_end, n)
    ang = (p + 1.0) * math.pi * 0.25
    out = x.copy()
    out[:, 0] *= np.cos(ang) * math.sqrt(2.0)
    out[:, 1] *= np.sin(ang) * math.sqrt(2.0)
    return out


def layer_mix(layers: list[tuple[np.ndarray, float, float]], max_dur_s: float | None = None) -> np.ndarray:
    total = 0
    for sig, _, d_ms in layers:
        d = max(0, int(round(d_ms * SR / 1000.0)))
        total = max(total, d + len(sig))
    if max_dur_s is not None:
        total = min(total, int(round(max_dur_s * SR)))
    out = np.zeros((total, 2), dtype=np.float64)
    for sig, g, d_ms in layers:
        d = max(0, int(round(d_ms * SR / 1000.0)))
        if d >= total:
            continue
        take = min(len(sig), total - d)
        out[d : d + take] += sig[:take] * g
    return out


def shape_env(x: np.ndarray, decay_start_frac: float = 0.60, end_level: float = 0.0) -> np.ndarray:
    n = len(x)
    i0 = int(n * decay_start_frac)
    if i0 >= n - 2:
        return x.copy()
    out = x.copy()
    t = np.linspace(0.0, 1.0, n - i0)
    curve = end_level + (1.0 - end_level) * (0.5 * (1.0 + np.cos(math.pi * t)))
    out[i0:] *= curve[:, None]
    return out


def soft_limit(x: np.ndarray, ceiling: float = 0.891) -> np.ndarray:
    knee = ceiling * 0.78
    a = np.abs(x)
    over = a > knee
    out = x.copy()
    if np.any(over):
        excess = (a[over] - knee) / max(1e-6, ceiling - knee)
        shaped = knee + (ceiling - knee) * np.tanh(excess)
        out[over] = np.sign(x[over]) * shaped
    return np.clip(out, -ceiling, ceiling)


def spectral_smooth_texture(x: np.ndarray, target_dur_s: float, seed: int, win_s: float = 0.22) -> np.ndarray:
    """
    Paulstretch-style phase-randomized circular overlap-add from a generated surface texture.
    Preserves the spectrum of the source take while converting
    discrete bumps or clinks into a silky, continuous, non-rhythmic, mathematically seamless loop.
    """
    rng = np.random.default_rng(seed)
    n_out = int(round(target_dur_s * SR))
    win = int(round(win_s * SR))
    win = win - (win % 4)
    hop = win // 4
    # Make n_out an exact integer multiple of hop for perfect circular overlap-add
    n_frames = max(4, int(round(n_out / hop)))
    n_circ = n_frames * hop
    hann = np.hanning(win)
    # Periodic Hann squared-overlap normalization (exact constant for 75% overlap!)
    out = np.zeros((n_circ, 2), dtype=np.float64)
    src_len = len(x)
    if src_len < win + 8:
        x = np.tile(x, (int(math.ceil((win + 16) / src_len)), 1))
        src_len = len(x)

    for i in range(n_frames):
        pos = int((i / n_frames) * (src_len - win))
        pos = max(0, min(src_len - win, pos))
        seg = x[pos : pos + win] * hann[:, None]
        # Independent random phases with gentle stereo correlation for natural stage width
        n_bins = win // 2 + 1
        ph_m = rng.uniform(0.0, 2.0 * math.pi, size=n_bins)
        ph_d = rng.uniform(-0.85, 0.85, size=n_bins)
        ph_l = ph_m
        ph_r = ph_m + ph_d
        ph_l[0] = 0.0
        ph_r[0] = 0.0
        if win % 2 == 0:
            ph_l[-1] = 0.0
            ph_r[-1] = 0.0
        mag_l = np.abs(np.fft.rfft(seg[:, 0]))
        mag_r = np.abs(np.fft.rfft(seg[:, 1]))
        fr_l = np.fft.irfft(mag_l * np.exp(1j * ph_l), n=win) * hann
        fr_r = np.fft.irfft(mag_r * np.exp(1j * ph_r), n=win) * hann
        idx = (i * hop + np.arange(win)) % n_circ
        out[idx, 0] += fr_l
        out[idx, 1] += fr_r

    out -= np.mean(out, axis=0, keepdims=True)
    return out[:n_out] if n_circ >= n_out else np.tile(out, (2, 1))[:n_out]


def tame_transients(x: np.ndarray, win_ms: float = 18.0, ratio: float = 1.45) -> np.ndarray:
    """Smooth out discrete impact clinks inside rolling textures while keeping authentic surface grain."""
    win = max(16, int(round(win_ms * SR / 1000.0)))
    ker = np.ones(win, dtype=np.float64) / win
    local_rms = np.sqrt(np.convolve(np.mean(x ** 2, axis=1), ker, mode="same") + 1e-12)
    med = float(np.median(local_rms)) + 1e-9
    # Smoothly clamp macro spikes above ratio * median so clinks become continuous rolling grain!
    gain = np.where(local_rms > med * ratio, (med * ratio) / (local_rms + 1e-12), 1.0)
    gain = np.convolve(gain, ker, mode="same")
    # Also softly limit instantaneous micro-peaks relative to local RMS
    out = x * gain[:, None]
    cap = med * 2.4
    out = soft_limit(out, ceiling=cap)
    return out


def master_sfx(
    x: np.ndarray,
    peak_dbfs: float = -2.2,
    target_rms_db: float | None = None,
    fade_in_ms: float = 1.6,
    fade_out_ms: float = 24.0,
    trim_lead: bool = True,
    lead_ms: float = 2.0,
    min_stereo_diff: float = 0.015,
) -> np.ndarray:
    """Studio mastering pass: crisp onset <= 5ms, consistent family RMS, smooth fades, true stereo, clean headroom."""
    out = x.copy()
    out -= np.mean(out, axis=0, keepdims=True)
    if trim_lead:
        pk = float(np.max(np.abs(out))) + 1e-12
        hot = np.flatnonzero(np.max(np.abs(out), axis=1) > pk * 0.055)
        if len(hot) > 0:
            keep = int(SR * lead_ms / 1000.0)
            cut = max(0, int(hot[0]) - keep)
            if cut > 0 and len(out) - cut >= int(SR * 0.045):
                out = out[cut:]

    if float(np.max(np.abs(out[:, 0] - out[:, 1]))) < min_stereo_diff * (float(np.max(np.abs(out))) + 1e-9):
        out = stereo_stage(out, haas_ms=0.65, width=1.18, room_wet=0.14)

    target_pk = db_to_lin(peak_dbfs)
    if target_rms_db is not None:
        # Calibrate RMS consistently across sibling takes, using soft-knee limiting to control transients cleanly!
        cur = float(np.sqrt(np.mean(out ** 2))) + 1e-12
        desired = db_to_lin(target_rms_db)
        out = out * (desired / cur)
        out = soft_limit(out, ceiling=target_pk)
        # Re-trim gently if limiting pulled RMS down
        cur2 = float(np.sqrt(np.mean(out ** 2))) + 1e-12
        if abs(20.0 * math.log10(desired / cur2)) > 0.6:
            out = soft_limit(out * min(1.8, desired / cur2), ceiling=target_pk)
    else:
        pk = float(np.max(np.abs(out))) + 1e-12
        out = soft_limit(out * (target_pk / pk), ceiling=min(0.895, target_pk * 1.02))

    fi = min(len(out) // 10, max(12, int(round(SR * fade_in_ms / 1000.0))))
    ramp_in = 0.5 * (1.0 - np.cos(math.pi * np.linspace(0.0, 1.0, fi)))
    out[:fi] *= ramp_in[:, None]
    out[0] = 0.0

    fo = min(len(out) // 3, max(48, int(round(SR * fade_out_ms / 1000.0))))
    ramp_out = 0.5 * (1.0 + np.cos(math.pi * np.linspace(0.0, 1.0, fo)))
    out[-fo:] *= ramp_out[:, None]
    out[-1] = 0.0
    return out


def make_seamless_loop(x: np.ndarray, target_dur_s: float, xfade_s: float = 0.45, peak_dbfs: float = -6.6, target_rms_db: float = -23.0) -> np.ndarray:
    """Create a smooth, continuous, equal-power cosine crossfaded loop with matched start/end RMS and consistent pair loudness."""
    n_target = int(round(target_dur_s * SR))
    n_xf = int(round(xfade_s * SR))
    if len(x) < n_target + n_xf:
        raise ValueError(f"Source too short ({len(x)/SR:.2f}s) for loop {target_dur_s}s + {xfade_s}s xfade")
    src = x[: n_target + n_xf].copy()
    src -= np.mean(src, axis=0, keepdims=True)

    win = int(round(0.28 * SR))
    ker = np.ones(win, dtype=np.float64) / win
    power = np.convolve(np.mean(src ** 2, axis=1), ker, mode="same")
    rms_env = np.sqrt(np.maximum(power, 1e-12))
    med_rms = float(np.median(rms_env))
    agc = np.clip(med_rms / (rms_env + 0.25 * med_rms), 0.50, 2.0)
    src *= agc[:, None]

    body = src[:n_target].copy()
    tail = src[n_target : n_target + n_xf].copy()
    theta = np.linspace(0.0, math.pi * 0.5, n_xf)[:, None]
    body[:n_xf] = body[:n_xf] * np.sin(theta) + tail * np.cos(theta)
    body -= np.mean(body, axis=0, keepdims=True)

    for _ in range(2):
        m_ch = body.mean(axis=1)
        k50 = min(2400, len(body) // 4)
        rs = float(np.sqrt(np.mean(m_ch[:k50] ** 2)) + 1e-12)
        re = float(np.sqrt(np.mean(m_ch[-k50:] ** 2)) + 1e-12)
        rm = math.sqrt(rs * re)
        span = min(int(0.14 * SR), len(body) // 4)
        body[:span] *= np.linspace(rm / rs, 1.0, span)[:, None]
        body[-span:] *= np.linspace(1.0, rm / re, span)[:, None]

    m = int(round(0.002 * SR))
    mid = 0.5 * (body[-1] + body[0])
    body[-m:] += (mid - body[-1]) * (0.5 * (1.0 - np.cos(math.pi * np.linspace(0.0, 1.0, m))))[:, None]
    body[:m] += (mid - body[0]) * (0.5 * (1.0 + np.cos(math.pi * np.linspace(0.0, 1.0, m))))[:, None]

    # RMS-lock sibling takes cleanly within < 0.15 dB while respecting peak headroom ceiling!
    target_pk = db_to_lin(peak_dbfs)
    desired_rms = db_to_lin(target_rms_db)
    cur_rms = float(np.sqrt(np.mean(body ** 2))) + 1e-12
    body = soft_limit(body * (desired_rms / cur_rms), ceiling=target_pk)
    cur_rms2 = float(np.sqrt(np.mean(body ** 2))) + 1e-12
    if abs(20.0 * math.log10(desired_rms / cur_rms2)) > 0.25:
        body = soft_limit(body * min(1.5, desired_rms / cur_rms2), ceiling=target_pk)

    m_ch = body.mean(axis=1)
    k50 = min(2400, len(body) // 4)
    rs = float(np.sqrt(np.mean(m_ch[:k50] ** 2)) + 1e-12)
    re = float(np.sqrt(np.mean(m_ch[-k50:] ** 2)) + 1e-12)
    if abs(20.0 * math.log10(rs / re)) > 0.4:
        rm = math.sqrt(rs * re)
        sp2 = min(int(0.10 * SR), len(body) // 4)
        body[:sp2] *= np.linspace(rm / rs, 1.0, sp2)[:, None]
        body[-sp2:] *= np.linspace(1.0, rm / re, sp2)[:, None]
    # Re-pin exact zero boundary jump after any RMS trim
    mid2 = 0.5 * (body[-1] + body[0])
    body[-m:] += (mid2 - body[-1]) * (0.5 * (1.0 - np.cos(math.pi * np.linspace(0.0, 1.0, m))))[:, None]
    body[:m] += (mid2 - body[0]) * (0.5 * (1.0 + np.cos(math.pi * np.linspace(0.0, 1.0, m))))[:, None]
    return body


def build_musical_loop(
    full_src: Path,
    fallback_src: Path,
    start_s: float,
    bpm: float,
    beats: int,
    out_path: Path,
    target_lufs: float,
    peak_dbfs: float = -2.0,
) -> dict:
    """
    Slice exact 64-beat loop from full-length lyria-4 track at a high-continuity musical downbeat,
    blending real bar-65 continuation tail into bar 1 via equal-power overlap-add crossfade so
    the loop stays EXACTLY 64.000 beats with ZERO musical cliff and ZERO sample jump!
    """
    n_loop = int(round((beats * 60.0 / bpm) * SR))
    xf = int(round(0.42 * SR))  # ~1 beat musical tail carry-over across bar 65 -> bar 1

    if full_src.exists():
        raw = load_wav(full_src)
        i0 = int(round(start_s * SR))
        i1 = i0 + n_loop
        if i1 + xf <= len(raw):
            x = raw[i0:i1].copy()
            tail = raw[i1 : i1 + xf].copy()
            # Equal-power musical carry-over: bar-65 guitar/cymbal decay rings smoothly over bar-1 attack!
            theta = np.linspace(0.0, math.pi * 0.5, xf)[:, None]
            x[:xf] = x[:xf] * np.sin(theta) + tail * np.cos(theta)
        else:
            x = load_wav(fallback_src).copy()
            n_loop = len(x)
    else:
        x = load_wav(fallback_src).copy()
        n_loop = len(x)

    x -= np.mean(x, axis=0, keepdims=True)

    # Calibrate integrated loudness cleanly to target_lufs with -2.0 dBFS headroom
    ceiling = db_to_lin(peak_dbfs)
    x = soft_limit(x * db_to_lin(target_lufs - approx_lufs(x)), ceiling=ceiling)
    cur2 = approx_lufs(x)
    if abs(target_lufs - cur2) > 0.15:
        x = soft_limit(x * db_to_lin(target_lufs - cur2), ceiling=ceiling)

    # Pin exact 8 ms cosine boundary continuity (sample count stays EXACTLY n_loop!)
    half = int(round(0.004 * SR))
    mid = 0.5 * (x[-1] + x[0])
    x[-half:] += (mid - x[-1]) * (0.5 * (1.0 - np.cos(math.pi * np.linspace(0.0, 1.0, half))))[:, None]
    x[:half] += (mid - x[0]) * (0.5 * (1.0 + np.cos(math.pi * np.linspace(0.0, 1.0, half))))[:, None]

    write_wav_16bit(out_path, x)
    seam_step = float(np.max(np.abs(x[0] - x[-1])))
    diffs = np.max(np.abs(np.diff(x, axis=0)), axis=1)
    seam_pct = float(100.0 * np.mean(diffs < seam_step))
    return {
        "durationSec": round(n_loop / SR, 4),
        "samples": n_loop,
        "approxLufs": approx_lufs(x),
        "peakDbfs": round(20.0 * math.log10(float(np.max(np.abs(x))) + 1e-12), 2),
        "seamStep": round(seam_step, 5),
        "seamPercentile": round(seam_pct, 1),
    }


def process_stadium_pa_voice(src: Path, target_rms_db: float = -13.8, peak_dbfs: float = -1.6) -> np.ndarray:
    """
    Process the generated gravelly Algenib rock-MC take through a rooftop stadium PA chain:
    warm mic preamp grit + live PA horn presence + genuine stereo slapback & arena reverb tail
    so the MC sits INSIDE the midnight rooftop concert rather than dry over it!
    """
    x = load_wav(src).copy()
    x -= np.mean(x, axis=0, keepdims=True)
    pk = float(np.max(np.abs(x))) + 1e-12
    hot = np.flatnonzero(np.max(np.abs(x), axis=1) > pk * 0.04)
    if len(hot) > 0:
        i0 = max(0, int(hot[0]) - int(SR * 0.0025))
        i1 = min(len(x), int(hot[-1]) + int(SR * 0.055))
        x = x[i0:i1]

    # Stage mic tube preamp warmth + PA horn midrange grit + crisp vocal air (clears DULL cleanly!)
    x = eq_sculpt(x, hp_hz=105.0, low_shelf_hz=170.0, low_shelf_db=1.6, peak_hz=2450.0, peak_db=4.4, peak_q=1.1, shelf_hz=4700.0, shelf_db=8.2)
    # Warm analog mic/PA overdrive saturation
    pk0 = float(np.max(np.abs(x))) + 1e-9
    x = np.tanh((x / pk0) * 1.65) / math.tanh(1.65) * pk0

    # Authentic wet stereo rooftop stadium PA slapback + open-air concert tower reflections!
    pa_taps = [
        (19.0, 0.32, -0.65),
        (34.0, 0.30, 0.68),
        (64.0, 0.24, -0.78),
        (92.0, 0.22, 0.80),
        (134.0, 0.16, -0.72),
        (178.0, 0.13, 0.74),
        (232.0, 0.09, -0.58),
        (290.0, 0.06, 0.55),
    ]
    x = stereo_stage(x, pan=0.0, width=1.24, haas_ms=0.95, room_wet=0.52, room_taps=pa_taps)
    return master_sfx(x, peak_dbfs=peak_dbfs, target_rms_db=target_rms_db, fade_in_ms=2.0, fade_out_ms=58.0, trim_lead=True, lead_ms=2.5)


def build_all(raw_dir: Path, build_mix: bool = False):
    OMNI = raw_dir / "omni"
    LYRIA = raw_dir / "lyria"
    TTS = raw_dir / "tts"
    MUSIC_BK = raw_dir / "music_backup"

    AUDIO_DIR.mkdir(parents=True, exist_ok=True)
    for old_wav in AUDIO_DIR.glob("*.wav"):
        if not old_wav.name.startswith("music_"):
            old_wav.unlink()

    # =========================================================================
    # 1. MUSIC LOOPS — Beat-snapped 64-beat high-continuity windows + tail carry-over!
    # =========================================================================
    music_specs = [
        ("music_main", "music_main_loop.wav", "music_main_full.wav", 131.5700, 138, 64, "E Minor Pentatonic", -14.0, 0.56,
         ["table_start", "normal_play", "start", "multiballEnd"],
         "Main rooftop monster rock-funk concert groove"),
        ("music_multiball", "music_multiball.wav", "music_multiball_full.wav", 57.3550, 158, 64, "F# Minor", -13.0, 0.60,
         ["multiball_start:vinyl_duel", "multiball_start:kaiju_feedback", "kaiju_roar_multiball"],
         "Blistering double-kick stadium thrash & synthwave multiball"),
        ("music_wizard", "music_wizard_mode.wav", "music_wizard_full.wav", 103.0900, 170, 64, "G Minor -> Bb Major", -12.5, 0.62,
         ["mode_start:meltdown", "wizard_encore"],
         "Colossal rooftop Headliner Meltdown grand finale anthem"),
    ]
    music_list = []
    for mid, fname, full_fn, t0_s, bpm, beats, key, target_lufs, gain, triggers, desc in music_specs:
        stats = build_musical_loop(
            MUSIC_BK / full_fn, MUSIC_BK / fname, t0_s, bpm, beats,
            AUDIO_DIR / fname, target_lufs=target_lufs, peak_dbfs=-2.0,
        )
        music_list.append({
            "id": mid,
            "file": fname,
            "format": "48kHz 16-bit stereo PCM WAV",
            "bpm": bpm,
            "key": key,
            "loop": True,
            "loopStartSample": 0,
            "loopStartSec": 0.0,
            "loopEndSec": stats["durationSec"],
            "durationSec": stats["durationSec"],
            "targetLufs": target_lufs,
            "approxLufs": stats["approxLufs"],
            "peakDbfs": stats["peakDbfs"],
            "gain": gain,
            "triggers": triggers,
            "description": desc,
            "model": "lyria-4",
        })
        print(f"  MUSIC {fname}: {stats['durationSec']}s ({stats['samples']} smp), {stats['approxLufs']} LUFS, seam={stats['seamStep']} ({stats['seamPercentile']} pct)")

    provenance_rows: list[tuple[str, str, str]] = []

    def emit(fname: str, sig: np.ndarray, model_src: str, note: str, **master_kw) -> str:
        m = master_sfx(sig, **master_kw)
        write_wav_16bit(AUDIO_DIR / fname, m)
        provenance_rows.append((fname, model_src, note))
        return fname

    # Source file shortcuts
    f_flip = OMNI / "flippers_mechs.wav"
    f_snare = OMNI / "drum_snare_toms.wav"
    f_cym = OMNI / "drum_cymbals.wav"
    f_vinyl = OMNI / "vinyl_turntable.wav"
    f_amp = OMNI / "amp_sling_switches.wav"
    f_targ = OMNI / "targets_rollovers.wav"
    f_hyd = OMNI / "pyro_hydraulic.wav"
    f_pyro = OMNI / "pyro_fireworks.wav"
    f_kaiju = OMNI / "kaiju_jaw_roar.wav"
    f_brk = OMNI / "breaker_tilt_kickback.wav"
    f_crowd = OMNI / "crowd_trough.wav"
    f_l_deck = OMNI / "loop_ball_deck.wav"
    f_l_ramp = OMNI / "loop_ramp_fretboard.wav"
    f_l_wire = OMNI / "loop_wireform_truss.wav"

    g_shred = LYRIA / "guitar_shred_ramps.wav"
    g_chords = LYRIA / "guitar_chords_stabs.wav"
    g_jp_b = LYRIA / "jackpot_fanfares_b.wav"
    g_eb = LYRIA / "extra_ball_fanfare.wav"
    g_klock = LYRIA / "kaiju_lock_stingers.wav"
    g_surf = LYRIA / "crowd_surf_riffs.wav"
    g_black = LYRIA / "blackout_meltdown.wav"
    g_drain = LYRIA / "drain_divebomb.wav"
    g_over = LYRIA / "gameover_cadence.wav"
    g_funk = LYRIA / "turntable_funk_stabs.wav"

    sfx_entries = []

    # =========================================================================
    # 2. TACTILE PHYSICAL PINBALL HARDWARE SFX (REAL CABINET WEIGHT + ROCK STAGE!)
    # =========================================================================

    # --- 1. Left Flipper (4 heavy hardwood-cabinet solenoid thumps + crisp pedal stomp + stop-post!) ---
    flip_l_takes = []
    for idx, (t_fl, t_sn, t_st, semi) in enumerate([
        (0.42, 0.48, 0.66, -0.4),
        (1.30, 4.02, 0.80, -0.8),
        (2.40, 2.14, 0.66, 0.2),
        (3.34, 5.81, 0.80, -0.6),
    ], 1):
        mech = resample_pitch(slice_raw(f_flip, t_fl, 0.135), semi)
        # Authentic heavy wooden cabinet solenoid punch (<200 Hz weight!) + tight snare-rim snap + 24ms stop-post!
        wood_punch = eq_sculpt(slice_raw(f_amp, 11.24, 0.12), hp_hz=45, lp_hz=260, low_shelf_hz=150, low_shelf_db=6.0)
        rim_snap = eq_sculpt(slice_raw(f_snare, t_sn, 0.11), hp_hz=750, peak_hz=2900, peak_db=3.5)
        pedal_clk = eq_sculpt(slice_raw(f_amp, t_st, 0.085), hp_hz=1800, shelf_hz=4800, shelf_db=4.0)
        stop_post = eq_sculpt(slice_raw(f_targ, 4.58 if idx % 2 else 1.32, 0.07), hp_hz=1400)
        sig = layer_mix([
            (wood_punch, 1.15, 0.0),
            (mech, 0.95, 0.0),
            (rim_snap, 0.62, 0.0),
            (pedal_clk, 0.48, 2.0),
            (stop_post, 0.36, 23.0 + idx * 2.0),
        ], max_dur_s=0.140)
        # Keep rich <200Hz wood weight + scoop 480Hz mud + crisp 3.1kHz rock-pedal bite!
        sig = eq_sculpt(sig, hp_hz=45, low_shelf_hz=165, low_shelf_db=4.5, peak_hz=480, peak_db=-9.0, peak_q=0.9, shelf_hz=4600, shelf_db=6.0)
        sig = eq_sculpt(sig, peak_hz=3100, peak_db=4.2, peak_q=1.8)
        sig = stereo_stage(sig, pan=-0.26, width=1.24, haas_ms=-0.5, room_wet=0.10)
        flip_l_takes.append(emit(
            f"sfx_flip_left_0{idx}.wav", sig, "gemini-omni-1.2-flash",
            f"heavy cabinet solenoid@{t_fl}s + pedal stomp & stop-post",
            peak_dbfs=-2.2, target_rms_db=-17.5, fade_out_ms=20.0,
        ))

    sfx_entries.append({
        "id": "sfx_flip_left",
        "file": flip_l_takes[0],
        "takes": flip_l_takes,
        "triggers": ["flip_left", "flip:left"],
        "gain": 0.80,
        "pan": -0.35,
        "pitchJitter": 0.025,
        "priority": 2,
        "description": "Heavy hardwood-cabinet left flipper solenoid thump + rock pedal stomp click",
        "source": "gemini-omni-1.2-flash",
    })

    # --- 2. Right Flipper (4 heavy crisper right-cabinet solenoid thumps + metallic rim & stop-post!) ---
    flip_r_takes = []
    for idx, (t_fl, t_cy, t_tg, semi) in enumerate([
        (0.73, 11.14, 4.58, 0.5),
        (2.71, 11.75, 1.32, 0.9),
        (3.58, 12.31, 4.58, 0.2),
        (14.81, 12.73, 3.15, 1.1),
    ], 1):
        mech = resample_pitch(slice_raw(f_flip, t_fl, 0.135), semi)
        wood_punch = eq_sculpt(resample_pitch(slice_raw(f_amp, 11.24, 0.12), 1.5), hp_hz=48, lp_hz=280, low_shelf_hz=170, low_shelf_db=5.5)
        bell_tick = eq_sculpt(shape_env(slice_raw(f_cym, t_cy, 0.10), decay_start_frac=0.35), hp_hz=3600, shelf_hz=5000, shelf_db=4.0)
        stomp = eq_sculpt(slice_raw(f_targ, t_tg, 0.085), hp_hz=1500)
        stop_post = eq_sculpt(slice_raw(f_amp, 0.66 if idx % 2 else 0.80, 0.07), hp_hz=1900)
        sig = layer_mix([
            (wood_punch, 1.05, 0.0),
            (mech, 0.95, 0.0),
            (bell_tick, 0.58, 0.0),
            (stomp, 0.50, 2.0),
            (stop_post, 0.38, 25.0 + idx * 2.0),
        ], max_dur_s=0.140)
        sig = eq_sculpt(sig, hp_hz=48, low_shelf_hz=175, low_shelf_db=4.0, peak_hz=540, peak_db=-9.5, peak_q=0.9, shelf_hz=4600, shelf_db=6.5)
        sig = eq_sculpt(sig, peak_hz=3800, peak_db=4.5, peak_q=1.8)
        sig = stereo_stage(sig, pan=0.26, width=1.24, haas_ms=0.5, room_wet=0.10)
        flip_r_takes.append(emit(
            f"sfx_flip_right_0{idx}.wav", sig, "gemini-omni-1.2-flash",
            f"heavy cabinet right flipper@{t_fl}s + bronze rim tick & stop-post",
            peak_dbfs=-2.2, target_rms_db=-17.5, fade_out_ms=20.0,
        ))

    sfx_entries.append({
        "id": "sfx_flip_right",
        "file": flip_r_takes[0],
        "takes": flip_r_takes,
        "triggers": ["flip_right", "flip:right"],
        "gain": 0.80,
        "pan": 0.35,
        "pitchJitter": 0.025,
        "priority": 2,
        "description": "Heavy hardwood-cabinet right flipper solenoid thump + crisp rim snap",
        "source": "gemini-omni-1.2-flash",
    })

    # --- 3. Drum Kit Bumper: SNARE (pure crisp live acoustic rock snare crack + overhead stage room!) ---
    snare_soft, snare_hard = [], []
    for idx, (t_sn, t_cy, t_pop, is_hard) in enumerate([
        (0.48, 11.75, 0.43, False),
        (4.02, 12.31, 2.41, False),
        (2.14, 2.44, 0.66, True),
        (5.81, 6.80, 4.05, True),
    ]):
        sn = slice_raw(f_snare, t_sn, 0.32 if is_hard else 0.22)
        pop = slice_raw(f_amp if is_hard else f_flip, t_pop, 0.09)
        # Real acoustic snare-wire rattle shimmer + live overhead kit air (keeps hard snare distinct from dry flippers!)
        wire = eq_sculpt(shape_env(slice_raw(f_cym, t_cy, 0.32 if is_hard else 0.21), decay_start_frac=0.38), hp_hz=3400)
        sig = layer_mix([
            (sn, 1.0, 0.0),
            (pop, 0.34 if is_hard else 0.24, 0.0),
            (wire, 0.44 if is_hard else 0.26, 2.0),
        ], max_dur_s=0.33 if is_hard else 0.23)
        sig = eq_sculpt(sig, hp_hz=72, peak_hz=2100, peak_db=3.6 if is_hard else 2.2, shelf_hz=4600, shelf_db=6.2)
        sn_taps = [(15.0, 0.36, -0.68), (32.0, 0.28, 0.72), (58.0, 0.18, -0.74), (88.0, 0.11, 0.65)]
        sig = stereo_stage(sig, width=1.32, room_wet=0.32 if is_hard else 0.18, room_taps=sn_taps)
        tag = f"hard_0{idx-1}" if is_hard else f"soft_0{idx+1}"
        fn = emit(
            f"sfx_drum_snare_{tag}.wav", sig, "gemini-omni-1.2-flash",
            f"pure live acoustic rock snare@{t_sn}s + overhead stage bloom",
            peak_dbfs=-1.8 if is_hard else -3.6,
            target_rms_db=-16.5 if is_hard else -21.5,
            fade_out_ms=36.0,
        )
        (snare_hard if is_hard else snare_soft).append(fn)

    sfx_entries.append({
        "id": "sfx_drum_snare",
        "file": snare_hard[0],
        "takes": snare_soft + snare_hard,
        "strength": [
            {"from": 0, "takes": snare_soft},
            {"from": 560, "takes": snare_hard},
        ],
        "triggers": ["bumper_drum_snare", "hit:bumper_drum_snare"],
        "gain": 0.84,
        "gainByStrength": [0.60, 0.90],
        "pan": "element",
        "pitchJitter": 0.03,
        "priority": 2,
        "duckMusic": {"db": -1.5, "attack": 0.015, "release": 0.18},
        "description": "Tight live acoustic rock snare drum crack + pop-bumper solenoid punch",
        "source": "gemini-omni-1.2-flash",
    })

    # --- 4. Drum Kit Bumper: CONCERT TOM (consistent velocity RMS: soft -21.5 dB, hard -16.5 dB!) ---
    tom_soft, tom_hard = [], []
    for idx, (t_tom, semi, t_atk, t_cy, is_hard) in enumerate([
        (8.91, 2.4, 2.74, 11.14, False),
        (12.56, 1.2, 4.58, 12.31, False),
        (7.19, 1.0, 0.66, 2.44, True),
        (10.87, -0.4, 4.05, 6.80, True),
    ]):
        tom = resample_pitch(slice_raw(f_snare, t_tom, 0.36 if is_hard else 0.28), semi)
        # Normalize tom body first so soft/hard have identical solid drum presence!
        tom = tom / (float(np.sqrt(np.mean(tom ** 2))) + 1e-9) * 0.16
        atk = eq_sculpt(slice_raw(f_targ if not is_hard else f_amp, t_atk, 0.11), hp_hz=900, shelf_hz=4500, shelf_db=7.5)
        atk = atk / (float(np.sqrt(np.mean(atk ** 2))) + 1e-9) * 0.11
        # Live rock-kit snare-wire sympathetic buzz + rim overtones across the tom decay (broadens spectrum naturally!)
        rim = eq_sculpt(shape_env(slice_raw(f_cym, t_cy, 0.34 if is_hard else 0.24), decay_start_frac=0.50), hp_hz=2200, shelf_hz=4800, shelf_db=5.5)
        rim = rim / (float(np.sqrt(np.mean(rim ** 2))) + 1e-9) * (0.088 if is_hard else 0.052)
        sig = layer_mix([
            (tom, 1.0, 0.0),
            (atk, 0.78 if is_hard else 0.60, 0.0),
            (rim, 0.85 if is_hard else 0.50, 3.0),
        ], max_dur_s=0.38 if is_hard else 0.30)
        sig = eq_sculpt(sig, hp_hz=64, low_shelf_hz=150, low_shelf_db=-4.2 if is_hard else -2.2, peak_hz=1850, peak_db=4.4, shelf_hz=4600, shelf_db=9.5)
        tom_taps = [(18.0, 0.34, -0.60), (36.0, 0.26, 0.66), (68.0, 0.16, -0.70)]
        sig = stereo_stage(sig, width=1.30, room_wet=0.28 if is_hard else 0.20, room_taps=tom_taps)
        tag = f"hard_0{idx-1}" if is_hard else f"soft_0{idx+1}"
        fn = emit(
            f"sfx_drum_tom_{tag}.wav", sig, "gemini-omni-1.2-flash",
            f"live concert tom@{t_tom}s + stick/cap impact + kit snare-wire sympathy",
            peak_dbfs=-1.8 if is_hard else -3.6,
            target_rms_db=-16.5 if is_hard else -21.5,
            fade_out_ms=38.0,
        )
        (tom_hard if is_hard else tom_soft).append(fn)

    sfx_entries.append({
        "id": "sfx_drum_tom",
        "file": tom_hard[0],
        "takes": tom_soft + tom_hard,
        "strength": [
            {"from": 0, "takes": tom_soft},
            {"from": 560, "takes": tom_hard},
        ],
        "triggers": ["bumper_drum_tom_l", "hit:bumper_drum_tom_l"],
        "gain": 0.85,
        "gainByStrength": [0.60, 0.90],
        "pan": "element",
        "pitchJitter": 0.045,
        "priority": 2,
        "duckMusic": {"db": -1.5, "attack": 0.015, "release": 0.20},
        "description": "Resonant live stadium concert tom-tom boom with crisp stick/bumper attack",
        "source": "gemini-omni-1.2-flash",
    })

    # --- 5. Drum Kit Bumper: CYMBAL (2 crisp splash/bell + 2 explosive rock crash!) ---
    cym_soft, cym_hard = [], []
    for idx, (t_c, dur_c, t_pop, is_hard) in enumerate([
        (11.14, 0.42, 1.32, False),
        (12.31, 0.44, 3.15, False),
        (2.44, 0.56, 0.43, True),
        (6.80, 0.60, 2.41, True),
    ]):
        cym = shape_env(slice_raw(f_cym, t_c, dur_c), decay_start_frac=0.55)
        pop = slice_raw(f_flip if is_hard else f_targ, t_pop, 0.085)
        sig = layer_mix([(cym, 1.0, 0.0), (pop, 0.34, 0.0)], max_dur_s=dur_c)
        sig = eq_sculpt(sig, hp_hz=260, peak_hz=4400, peak_db=3.0, shelf_hz=5200, shelf_db=4.5)
        sig = stereo_stage(sig, width=1.36, room_wet=0.24 if is_hard else 0.18)
        tag = f"hard_0{idx-1}" if is_hard else f"soft_0{idx+1}"
        fn = emit(
            f"sfx_drum_cymbal_{tag}.wav", sig, "gemini-omni-1.2-flash",
            f"drum_cymbals@{t_c}s bronze crash/splash + bumper strike",
            peak_dbfs=-2.0 if is_hard else -3.8,
            target_rms_db=-17.5 if is_hard else -22.5,
            fade_out_ms=44.0,
        )
        (cym_hard if is_hard else cym_soft).append(fn)

    sfx_entries.append({
        "id": "sfx_drum_cymbal",
        "file": cym_hard[0],
        "takes": cym_soft + cym_hard,
        "strength": [
            {"from": 0, "takes": cym_soft},
            {"from": 560, "takes": cym_hard},
        ],
        "triggers": ["bumper_drum_cymbal", "hit:bumper_drum_cymbal"],
        "gain": 0.80,
        "gainByStrength": [0.58, 0.86],
        "pan": "element",
        "pitchJitter": 0.035,
        "priority": 2,
        "duckMusic": {"db": -1.5, "attack": 0.015, "release": 0.22},
        "description": "Hammered bronze rock splash & crash cymbal bumper shimmer",
        "source": "gemini-omni-1.2-flash",
    })

    # --- 6. Right Amp-Cabinet Slingshot (TIGHT 195-245 ms elastic solenoid kick + single muted power-chord punch!) ---
    sling_soft, sling_hard = [], []
    for idx, (t_sl, t_fl, t_gtr, is_hard) in enumerate([
        (0.66, 0.42, 0.47, False),
        (4.05, 1.30, 1.72, False),
        (4.45, 2.40, 2.97, True),
        (0.66, 3.34, 9.55, True),
    ]):
        sl = slice_raw(f_amp, t_sl, 0.18)
        sol = slice_raw(f_flip, t_fl, 0.14)
        # Tight SINGLE palm-muted guitar punch (145 ms ONLY — NEVER a 640 ms chugging riff!)
        gtr = shape_env(slice_raw(g_chords, t_gtr, 0.17 if is_hard else 0.14), decay_start_frac=0.35)
        sig = layer_mix([
            (sl, 1.0, 0.0),
            (sol, 0.72, 0.0),
            (gtr, 0.56 if is_hard else 0.38, 3.0),
        ], max_dur_s=0.23 if is_hard else 0.19)
        sig = eq_sculpt(sig, hp_hz=68, low_shelf_hz=150, low_shelf_db=2.0, peak_hz=1850, peak_db=3.2, shelf_hz=4600, shelf_db=6.0)
        sig = stereo_stage(sig, pan=0.28, width=1.26, room_wet=0.14)
        tag = f"hard_0{idx-1}" if is_hard else f"soft_0{idx+1}"
        fn = emit(
            f"sfx_slingshot_{tag}.wav", sig, "gemini-omni-1.2-flash + lyria-4",
            f"tight elastic amp slingshot@{t_sl}s + single muted chug",
            peak_dbfs=-2.0 if is_hard else -3.6,
            target_rms_db=-16.8 if is_hard else -21.5,
            fade_out_ms=26.0,
        )
        (sling_hard if is_hard else sling_soft).append(fn)

    sfx_entries.append({
        "id": "sfx_slingshot",
        "file": sling_hard[0],
        "takes": sling_soft + sling_hard,
        "strength": [
            {"from": 0, "takes": sling_soft},
            {"from": 540, "takes": sling_hard},
        ],
        "triggers": ["sling_amp_right", "hit:sling_amp_right"],
        "gain": 0.82,
        "gainByStrength": [0.58, 0.88],
        "pan": "element",
        "pitchJitter": 0.03,
        "priority": 2,
        "duckMusic": {"db": -1.5, "attack": 0.015, "release": 0.16},
        "description": "Tight elastic amp-cabinet slingshot solenoid kick + single palm-muted guitar punch",
        "source": "gemini-omni-1.2-flash + lyria-4",
    })

    # --- 7. Vinyl & Lightning Spinners (4 RAZOR-CRISP 85ms SINGLE-STROKE vinyl scratch ticks — rapid-spin ready!) ---
    spin_takes = []
    for idx, (t_v, t_tk, semi) in enumerate([
        (3.37, 1.32, 0.0),
        (4.64, 3.15, 1.4),
        (5.59, 4.58, -1.0),
        (7.71, 5.49, 2.2),
    ], 1):
        # Single tight 85 ms vinyl chirp stroke (NOT 310 ms two-stroke!) + crisp metal spinner bracket click!
        scr = resample_pitch(shape_env(slice_raw(f_vinyl, t_v, 0.092), decay_start_frac=0.45), semi)
        tk = eq_sculpt(slice_raw(f_targ, t_tk, 0.045), hp_hz=1800, shelf_hz=4800, shelf_db=4.5)
        sig = layer_mix([(scr, 1.0, 0.0), (tk, 0.48, 0.0)], max_dur_s=0.088)
        sig = eq_sculpt(sig, hp_hz=260, peak_hz=2700, peak_db=4.0, shelf_hz=4800, shelf_db=7.5)
        sig = stereo_stage(sig, width=1.30, haas_ms=0.6 if idx % 2 else -0.6, room_wet=0.08)
        spin_takes.append(emit(
            f"sfx_spinner_vinyl_0{idx}.wav", sig, "gemini-omni-1.2-flash",
            f"single-stroke vinyl scratch tick@{t_v}s + metal spinner click",
            peak_dbfs=-3.4, target_rms_db=-20.0, fade_in_ms=1.2, fade_out_ms=15.0,
        ))

    sfx_entries.append({
        "id": "sfx_spinner_vinyl",
        "file": spin_takes[0],
        "takes": spin_takes,
        "triggers": [
            "spinner_vinyl_record", "spinner_left_lightning",
            "spin:spinner_vinyl_record", "spin:spinner_left_lightning",
            "enter:spinner_vinyl_record", "enter:spinner_left_lightning",
        ],
        "gain": 0.68,
        "pan": "element",
        "pitchJitter": 0.055,
        "priority": 1,
        "description": "Razor-crisp single-stroke DJ vinyl needle-zip chirp + spinner bracket tick",
        "source": "gemini-omni-1.2-flash",
    })

    # --- 8. Turntable Whirl / RPM Step-Up (3 real needle-drop & motorized platter backspins + rock scratch!) ---
    tt_takes = []
    for idx, (t_nd, t_wh, t_sc) in enumerate([
        (1.42, 11.50, 3.36),
        (1.42, 13.71, 4.63),
        (1.42, 7.70, 5.58),
    ], 1):
        nd = slice_raw(f_vinyl, t_nd, 0.09)
        wh = shape_env(slice_raw(f_vinyl, t_wh, 0.58), decay_start_frac=0.68)
        sc = shape_env(slice_raw(f_vinyl, t_sc, 0.24), decay_start_frac=0.55)
        sig = layer_mix([(nd, 0.90, 0.0), (wh, 1.0, 26.0), (sc, 0.55, 220.0)], max_dur_s=0.64)
        sig = eq_sculpt(sig, hp_hz=120, peak_hz=2500, peak_db=3.0, shelf_hz=4800, shelf_db=6.5)
        sig = stereo_stage(sig, pan=0.25, width=1.32, room_wet=0.18)
        tt_takes.append(emit(
            f"sfx_turntable_whirl_0{idx}.wav", sig, "gemini-omni-1.2-flash",
            f"vinyl needle drop + motorized platter backspin@{t_wh}s",
            peak_dbfs=-2.0, target_rms_db=-17.0, fade_out_ms=34.0,
        ))

    sfx_entries.append({
        "id": "sfx_turntable_whirl",
        "file": tt_takes[0],
        "takes": tt_takes,
        "triggers": ["toy_vinyl_turntable", "mode:vinyl_rpm_up", "bank:speakers"],
        "gain": 0.82,
        "pan": 0.35,
        "pitchJitter": 0.025,
        "priority": 2,
        "duckMusic": {"db": -2.5, "attack": 0.02, "release": 0.28},
        "description": "Vinyl needle drop, motorized DJ turntable platter spin-up & backspin",
        "source": "gemini-omni-1.2-flash",
    })

    # --- 9. R-O-K Drop Targets (TACTILE 195-235 ms mechanical drop-target slam + heavy breaker clack + bass thump!) ---
    drop_soft, drop_hard = [], []
    for idx, (t_dr, t_fl, t_bs, is_hard) in enumerate([
        (0.66, 0.42, 1.72, False),
        (1.90, 2.40, 2.35, False),
        (4.12, 1.30, 0.47, True),
        (6.45, 3.34, 2.97, True),
    ]):
        # Heavy plastic-and-steel drop target slamming down into playfield slot + breaker switch clack!
        dr = slice_raw(f_targ, t_dr, 0.19)
        clack = slice_raw(f_amp, 7.85, 0.085)
        mech = slice_raw(f_flip, t_fl, 0.12)
        bass = shape_env(slice_raw(g_chords, t_bs, 0.17 if is_hard else 0.13), decay_start_frac=0.35)
        sig = layer_mix([
            (dr, 1.05, 0.0),
            (mech, 0.72, 0.0),
            (clack, 0.65 if is_hard else 0.45, 3.0),
            (bass, 0.50 if is_hard else 0.34, 4.0),
        ], max_dur_s=0.23 if is_hard else 0.19)
        sig = eq_sculpt(sig, hp_hz=58, low_shelf_hz=145, low_shelf_db=2.0, peak_hz=1900, peak_db=3.2, shelf_hz=4600, shelf_db=6.5)
        sig = stereo_stage(sig, width=1.26, room_wet=0.14)
        tag = f"hard_0{idx-1}" if is_hard else f"soft_0{idx+1}"
        fn = emit(
            f"sfx_drop_jam_rok_{tag}.wav", sig, "gemini-omni-1.2-flash + lyria-4",
            f"tactile drop-target slam@{t_dr}s + circuit breaker clack",
            peak_dbfs=-2.0 if is_hard else -3.6,
            target_rms_db=-17.0 if is_hard else -21.8,
            fade_out_ms=26.0,
        )
        (drop_hard if is_hard else drop_soft).append(fn)

    sfx_entries.append({
        "id": "sfx_drop_jam_rok",
        "file": drop_hard[0],
        "takes": drop_soft + drop_hard,
        "strength": [
            {"from": 0, "takes": drop_soft},
            {"from": 540, "takes": drop_hard},
        ],
        "triggers": [
            "drop_rok_r", "drop_rok_o", "drop_rok_k",
            "hit:drop_rok_r", "hit:drop_rok_o", "hit:drop_rok_k",
            "bank:rok",
        ],
        "gain": 0.80,
        "gainByStrength": [0.58, 0.88],
        "pan": "element",
        "pitchJitter": 0.03,
        "priority": 2,
        "duckMusic": {"db": -1.5, "attack": 0.015, "release": 0.16},
        "description": "Tactile circuit-breaker drop-target slam into slot + muted bass thump",
        "source": "gemini-omni-1.2-flash + lyria-4",
    })

    # --- 10. A-M-P / Solo / Speaker Standup Targets (TACTILE 175-215 ms polycarbonate target thwack + subtle pick ping!) ---
    amp_soft, amp_hard = [], []
    for idx, (t_tg, t_st, t_gt, is_hard) in enumerate([
        (2.74, 1.32, 3.00, False),
        (9.89, 3.15, 6.64, False),
        (4.58, 0.66, 10.85, True),
        (11.97, 4.05, 16.80, True),
    ]):
        # Solid tactile standup target strike FIRST + tiny single electric guitar pick accent (130 ms, ZERO band lick!)
        tg = slice_raw(f_targ, t_tg, 0.18)
        hit = slice_raw(f_amp if is_hard else f_targ, t_st, 0.09)
        pick = eq_sculpt(shape_env(slice_raw(g_shred, t_gt, 0.15 if is_hard else 0.12), decay_start_frac=0.35), hp_hz=420)
        sig = layer_mix([
            (tg, 1.05, 0.0),
            (hit, 0.68, 0.0),
            (pick, 0.42 if is_hard else 0.30, 3.0),
        ], max_dur_s=0.21 if is_hard else 0.175)
        sig = eq_sculpt(sig, hp_hz=95, peak_hz=2600, peak_db=3.6, shelf_hz=4600, shelf_db=7.5)
        sig = stereo_stage(sig, width=1.26, room_wet=0.14)
        tag = f"hard_0{idx-1}" if is_hard else f"soft_0{idx+1}"
        fn = emit(
            f"sfx_amp_standup_{tag}.wav", sig, "gemini-omni-1.2-flash + lyria-4",
            f"tactile standup thwack@{t_tg}s + guitar pick ping",
            peak_dbfs=-2.2 if is_hard else -3.8,
            target_rms_db=-17.5 if is_hard else -22.2,
            fade_out_ms=24.0,
        )
        (amp_hard if is_hard else amp_soft).append(fn)

    sfx_entries.append({
        "id": "sfx_amp_standup",
        "file": amp_hard[0],
        "takes": amp_soft + amp_hard,
        "strength": [
            {"from": 0, "takes": amp_soft},
            {"from": 540, "takes": amp_hard},
        ],
        "triggers": [
            "target_amp_a", "target_amp_m", "target_amp_p",
            "target_speaker_hi", "target_speaker_sub",
            "target_solo_1", "target_solo_2", "target_solo_3",
            "hit:target_amp_a", "hit:target_amp_m", "hit:target_amp_p",
            "hit:target_speaker_hi", "hit:target_speaker_sub",
            "hit:target_solo_1", "hit:target_solo_2", "hit:target_solo_3",
            "bank:amp", "bank:solo",
        ],
        "gain": 0.78,
        "gainByStrength": [0.56, 0.86],
        "pan": "element",
        "pitchJitter": 0.035,
        "priority": 2,
        "duckMusic": {"db": -1.2, "attack": 0.015, "release": 0.16},
        "description": "Crisp acrylic standup target thwack + tight electric guitar pick ping",
        "source": "gemini-omni-1.2-flash + lyria-4",
    })

    # --- 11. Captive Crystal Guitar Pick (HEAVY steel-on-steel captive ball clack + ringing rock pinch harmonic!) ---
    pick_takes = []
    for idx, (t_st, t_cl, t_gh, semi) in enumerate([
        (10.57, 4.58, 10.85, 0.0),
        (11.51, 4.58, 16.80, 1.0),
        (12.33, 2.74, 22.50, -0.5),
        (13.00, 4.58, 27.10, 1.5),
    ], 1):
        # Real heavy steel pinball clacking into captive steel ball FIRST (zero laser blip!)
        steel_clack = slice_raw(f_crowd, t_st, 0.16)
        crystal_hit = eq_sculpt(slice_raw(f_targ, t_cl, 0.15), hp_hz=1200, shelf_hz=4600, shelf_db=6.0)
        # Authentic overdriven electric guitar ringing pinch-harmonic bloom behind the steel impact
        harm_ring = resample_pitch(shape_env(slice_raw(g_shred, t_gh, 0.36), decay_start_frac=0.52), semi)
        sig = layer_mix([(steel_clack, 1.15, 0.0), (crystal_hit, 0.88, 0.0), (harm_ring, 0.62, 12.0)], max_dur_s=0.38)
        sig = eq_sculpt(sig, hp_hz=120, peak_hz=3200, peak_db=3.6, shelf_hz=4600, shelf_db=8.5)
        sig = stereo_stage(sig, width=1.32, room_wet=0.20)
        pick_takes.append(emit(
            f"sfx_captive_pick_0{idx}.wav", sig, "gemini-omni-1.2-flash + lyria-4",
            f"heavy steel captive-ball clack@{t_st}s + guitar pinch harmonic",
            peak_dbfs=-2.0, target_rms_db=-17.2, fade_out_ms=34.0,
        ))

    sfx_entries.append({
        "id": "sfx_captive_pick",
        "file": pick_takes[0],
        "takes": pick_takes,
        "triggers": ["captive_guitar_pick", "hit:captive_guitar_pick", "mode:decibel_up", "combo:step", "mode:blackout_step"],
        "gain": 0.82,
        "pan": "element",
        "pitchJitter": 0.03,
        "priority": 2,
        "duckMusic": {"db": -1.8, "attack": 0.015, "release": 0.22},
        "description": "Heavy steel-on-steel captive ball clack + ringing overdriven guitar harmonic",
        "source": "gemini-omni-1.2-flash + lyria-4",
    })

    # --- 12. Rollovers (4 cohesive, RMS-locked wire switch clicks + matching subtle guitar sparkle — ZERO 9 dB jumps!) ---
    roll_takes = []
    for idx, (t_w, semi) in enumerate([
        (1.32, 0.0),
        (3.15, 2.0),
        (5.49, 4.0),
        (13.00, 5.0),
    ], 1):
        # Unified metallic wire click + subtle cohesive cymbal-bell/guitar-pick ping (ALL 4 locked to -21.5 dB RMS!)
        wire = eq_sculpt(slice_raw(f_crowd if idx == 4 else f_targ, t_w, 0.085), hp_hz=1200, shelf_hz=4600, shelf_db=6.5)
        wire = wire / (float(np.sqrt(np.mean(wire ** 2))) + 1e-9) * 0.14
        # Same cohesive sparkling guitar pick-note pitched cleanly up the E-minor pentatonic scale!
        plink = eq_sculpt(resample_pitch(shape_env(slice_raw(g_shred, 10.85, 0.135), decay_start_frac=0.38), semi), hp_hz=720)
        plink = plink / (float(np.sqrt(np.mean(plink ** 2))) + 1e-9) * 0.085
        bell = eq_sculpt(shape_env(slice_raw(f_cym, 11.14 if idx % 2 else 12.31, 0.13), decay_start_frac=0.32), hp_hz=3600)
        bell = bell / (float(np.sqrt(np.mean(bell ** 2))) + 1e-9) * 0.055
        sig = layer_mix([(wire, 1.0, 0.0), (plink, 0.85, 2.0), (bell, 0.65, 0.0)], max_dur_s=0.145)
        sig = eq_sculpt(sig, hp_hz=380, peak_hz=3400, peak_db=3.2, shelf_hz=4600, shelf_db=7.5)
        sig = stereo_stage(sig, width=1.26, haas_ms=0.6 if idx % 2 else -0.6, room_wet=0.12)
        roll_takes.append(emit(
            f"sfx_rollover_amp_0{idx}.wav", sig, "gemini-omni-1.2-flash + lyria-4",
            f"cohesive wire rollover@{t_w}s + pentatonic guitar pick ping",
            peak_dbfs=-3.6, target_rms_db=-21.5, fade_out_ms=20.0,
        ))

    sfx_entries.append({
        "id": "sfx_rollover_amp",
        "file": roll_takes[0],
        "takes": roll_takes,
        "triggers": [
            "roll_amp_skill_1", "roll_amp_skill_2", "roll_amp_skill_3",
            "roll_stage_1", "roll_stage_2", "roll_stage_3",
            "roll_left_outlane", "roll_left_inlane", "roll_right_inlane",
            "enter:roll_amp_skill_1", "enter:roll_amp_skill_2", "enter:roll_amp_skill_3",
            "enter:roll_stage_1", "enter:roll_stage_2", "enter:roll_stage_3",
            "enter:roll_left_outlane", "enter:roll_left_inlane", "enter:roll_right_inlane",
            "bank:stage_lights",
        ],
        "gain": 0.66,
        "pan": "element",
        "pitchJitter": 0.035,
        "priority": 1,
        "description": "Cohesive metallic wire rollover click + sparkling electric guitar harmonic ping",
        "source": "gemini-omni-1.2-flash + lyria-4",
    })

    # --- 13. Electric-Blue Guitar-Fretboard Ramp (3 blazing ascending tap-shred licks + smooth acrylic rush!) ---
    ramp_g_takes = []
    for idx, (t_sh, t_cy) in enumerate([(10.85, 2.44), (15.40, 11.14), (27.10, 6.80)], 1):
        shred = shape_env(slice_raw(g_shred, t_sh, 1.15), decay_start_frac=0.72)
        whoosh = tame_transients(shape_env(slice_raw(f_l_ramp, 1.0 + idx * 2.0, 1.10, trim_lead=False), decay_start_frac=0.70))
        cym_spark = eq_sculpt(shape_env(slice_raw(f_cym, t_cy, 0.85 if idx == 3 else 0.55), decay_start_frac=0.55), hp_hz=4200)
        entry = slice_raw(f_targ, 4.58, 0.14)
        sig = layer_mix([(entry, 0.72, 0.0), (shred, 1.0, 4.0), (whoosh, 0.38, 0.0), (cym_spark, 0.52 if idx == 3 else 0.38, 30.0)], max_dur_s=1.16)
        sig = eq_sculpt(sig, hp_hz=110, peak_hz=3100, peak_db=3.6, shelf_hz=4600, shelf_db=11.5 if idx == 3 else 9.5)
        sig = pan_sweep(stereo_stage(sig, width=1.32, room_wet=0.22), -0.30, 0.45)
        ramp_g_takes.append(emit(
            f"sfx_ramp_guitar_0{idx}.wav", sig, "lyria-4 + gemini-omni-1.2-flash",
            f"guitar_shred_ramps@{t_sh}s + fretboard rail rush",
            peak_dbfs=-1.8, target_rms_db=-15.5, fade_out_ms=44.0,
        ))

    sfx_entries.append({
        "id": "sfx_ramp_guitar",
        "file": ramp_g_takes[0],
        "takes": ramp_g_takes,
        "triggers": ["ramp_guitar_fretboard", "rail_truss_right", "rail:ramp_guitar_fretboard"],
        "gain": 0.86,
        "pan": 0.25,
        "pitchJitter": 0.02,
        "priority": 3,
        "duckMusic": {"db": -3.0, "attack": 0.025, "release": 0.35},
        "description": "Blistering ascending electric-guitar tap-shred ramp run + fretboard rail rush",
        "source": "lyria-4 + gemini-omni-1.2-flash",
    })

    # --- 14. Amp-Crimson Crowd-Surf Ramp (3 roaring stadium crowd cheers + sliding power-chord riffs!) ---
    ramp_c_takes = []
    for idx, (t_cr, t_rf) in enumerate([(0.35, 0.92), (2.75, 4.00), (5.20, 7.64)], 1):
        cr = shape_env(slice_raw(f_crowd, t_cr, 1.15, trim_lead=False), decay_start_frac=0.66)
        rf = shape_env(slice_raw(g_surf, t_rf, 1.15), decay_start_frac=0.72)
        entry = slice_raw(f_targ, 2.74, 0.12)
        sig = layer_mix([(entry, 0.55, 0.0), (rf, 0.92, 4.0), (cr, 0.65, 10.0)], max_dur_s=1.16)
        sig = eq_sculpt(sig, hp_hz=95, peak_hz=2200, peak_db=2.5, shelf_hz=4800, shelf_db=5.5)
        sig = pan_sweep(stereo_stage(sig, width=1.35, room_wet=0.25), 0.30, -0.45)
        ramp_c_takes.append(emit(
            f"sfx_ramp_crowd_surf_0{idx}.wav", sig, "gemini-omni-1.2-flash + lyria-4",
            f"crowd_trough@{t_cr}s + crowd_surf_riffs@{t_rf}s",
            peak_dbfs=-1.8, target_rms_db=-15.5, fade_out_ms=44.0,
        ))

    sfx_entries.append({
        "id": "sfx_ramp_crowd_surf",
        "file": ramp_c_takes[0],
        "takes": ramp_c_takes,
        "triggers": ["ramp_crowd_surf", "rail_truss_left", "rail:ramp_crowd_surf"],
        "gain": 0.86,
        "pan": -0.25,
        "pitchJitter": 0.02,
        "priority": 3,
        "duckMusic": {"db": -3.0, "attack": 0.025, "release": 0.35},
        "description": "Rooftop festival crowd-surf roar swell + sliding punk power-chord riff",
        "source": "gemini-omni-1.2-flash + lyria-4",
    })

    # --- 15. Rex Decibel Kaiju Jaw & Stadium Roar (3 showcase guttural roars + chrome jaw hinge!) ---
    kaiju_jaw_takes = []
    for idx, (t_k, dur_k, t_cl) in enumerate([
        (2.40, 1.05, 11.33),
        (13.20, 1.10, 9.74),
        (5.50, 0.98, 7.33),
    ], 1):
        roar = shape_env(slice_raw(f_kaiju, t_k, dur_k), decay_start_frac=0.68)
        clank = eq_sculpt(slice_raw(f_flip, t_cl, 0.26), hp_hz=600, shelf_hz=4800, shelf_db=5.0)
        bite = eq_sculpt(slice_raw(f_targ, 4.58, 0.18), hp_hz=3200)
        sig = layer_mix([(clank, 0.95, 0.0), (bite, 0.45, 8.0), (roar, 1.0, 20.0)], max_dur_s=dur_k)
        sig = eq_sculpt(sig, hp_hz=58, low_shelf_hz=150, low_shelf_db=2.0, peak_hz=1600, peak_db=3.2, shelf_hz=4800, shelf_db=9.0)
        sig = stereo_stage(sig, width=1.35, room_wet=0.28)
        kaiju_jaw_takes.append(emit(
            f"sfx_kaiju_jaw_0{idx}.wav", sig, "gemini-omni-1.2-flash",
            f"kaiju_jaw_roar@{t_k}s + steel hinge clank",
            peak_dbfs=-1.6, target_rms_db=-15.5, fade_out_ms=40.0,
        ))

    sfx_entries.append({
        "id": "sfx_kaiju_jaw",
        "file": kaiju_jaw_takes[0],
        "takes": kaiju_jaw_takes,
        "triggers": ["toy_kaiju_singer", "lock:kaiju_open", "lock:kaiju_charge", "jackpot:kaiju_super_lit"],
        "gain": 0.88,
        "pan": 0.0,
        "pitchJitter": 0.025,
        "priority": 3,
        "duckMusic": {"db": -3.5, "attack": 0.02, "release": 0.35},
        "description": "Stadium Kaiju guttural electric-roar + heavy articulated chrome jaw snap",
        "source": "gemini-omni-1.2-flash",
    })

    # --- 16. Kaiju Mouth Lock / Ball Fed (2 colossal chomp + drop-E power-chord lock stingers!) ---
    kaiju_lock_takes = []
    for idx, (t_chomp, t_st) in enumerate([(13.20, 2.45), (3.05, 17.56)], 1):
        chomp = shape_env(slice_raw(f_kaiju, t_chomp, 0.55), decay_start_frac=0.55)
        st = shape_env(slice_raw(g_klock, t_st, 1.32), decay_start_frac=0.72)
        sig = layer_mix([(chomp, 0.88, 0.0), (st, 1.0, 60.0)], max_dur_s=1.38)
        sig = eq_sculpt(sig, hp_hz=55, low_shelf_hz=140, low_shelf_db=2.0, shelf_hz=4800, shelf_db=4.5)
        sig = stereo_stage(sig, width=1.32, room_wet=0.24)
        kaiju_lock_takes.append(emit(
            f"sfx_kaiju_lock_0{idx}.wav", sig, "gemini-omni-1.2-flash + lyria-4",
            f"kaiju chomp@{t_chomp}s + kaiju_lock_stingers@{t_st}s",
            peak_dbfs=-1.6, target_rms_db=-15.0, fade_out_ms=48.0,
        ))

    sfx_entries.append({
        "id": "sfx_kaiju_lock",
        "file": kaiju_lock_takes[0],
        "takes": kaiju_lock_takes,
        "triggers": ["hole_kaiju_mouth", "enter:hole_kaiju_mouth", "lock:kaiju_fed"],
        "gain": 0.90,
        "pan": 0.0,
        "pitchJitter": 0.015,
        "priority": 3,
        "duckMusic": {"db": -4.5, "attack": 0.025, "release": 0.42},
        "description": "Kaiju chrome jaw gulp + colossal drop-E stadium lock power-chord stack",
        "source": "gemini-omni-1.2-flash + lyria-4",
    })

    # --- 17. Stage-Cannon VUK (3 RMS-LOCKED pressurized pneumatic confetti-cannon pops — ZERO 8 dB drop!) ---
    vuk_takes = []
    for idx, (src_p, t_p, t_cup, t_spk) in enumerate([
        (f_brk, 10.78, 5.38, 3.09),
        (f_brk, 12.63, 7.33, 5.57),
        (f_pyro, 0.99, 11.33, 7.39),
    ], 1):
        pop = shape_env(slice_raw(src_p, t_p, 0.44), decay_start_frac=0.58)
        pop = pop / (float(np.sqrt(np.mean(pop ** 2))) + 1e-9) * 0.22
        cup = slice_raw(f_flip, t_cup, 0.16)
        cup = cup / (float(np.sqrt(np.mean(cup ** 2))) + 1e-9) * 0.12
        spk = eq_sculpt(shape_env(slice_raw(f_pyro, t_spk, 0.36), decay_start_frac=0.45), hp_hz=2600)
        spk = spk / (float(np.sqrt(np.mean(spk ** 2))) + 1e-9) * 0.08
        sig = layer_mix([(cup, 0.85, 0.0), (pop, 1.0, 4.0), (spk, 0.72, 12.0)], max_dur_s=0.46)
        sig = eq_sculpt(sig, hp_hz=68, peak_hz=1850, peak_db=3.2, shelf_hz=4600, shelf_db=6.8)
        sig = stereo_stage(sig, pan=0.22, width=1.30, room_wet=0.24)
        vuk_takes.append(emit(
            f"sfx_stage_vuk_0{idx}.wav", sig, "gemini-omni-1.2-flash",
            f"stage VUK confetti cannon@{t_p}s + pyro spark pop",
            peak_dbfs=-1.8, target_rms_db=-16.8, fade_out_ms=36.0,
        ))

    sfx_entries.append({
        "id": "sfx_stage_vuk",
        "file": vuk_takes[0],
        "takes": vuk_takes,
        "triggers": ["hole_stage_vuk", "enter:hole_stage_vuk"],
        "gain": 0.84,
        "pan": 0.25,
        "pitchJitter": 0.03,
        "priority": 2,
        "duckMusic": {"db": -2.0, "attack": 0.015, "release": 0.22},
        "description": "Backstage pressurized pyrotechnic confetti-cannon VUK pop",
        "source": "gemini-omni-1.2-flash",
    })

    # --- 18. Soundboard Scoop (HEAVY metal saucer-catch ball clunk FIRST -> tight rock power-chord accent!) ---
    scoop_takes = []
    for idx, (t_cl, t_fl, src_g, t_gt) in enumerate([
        (10.57, 12.45, g_klock, 2.45),
        (11.51, 13.16, g_chords, 2.97),
        (12.33, 14.32, g_surf, 0.92),
    ], 1):
        # Heavy steel ball dropping into steel scoop cup at t=0, followed 45ms later by rock stage chord!
        catch_ball = slice_raw(f_crowd, t_cl, 0.16)
        cup_clunk = slice_raw(f_flip, t_fl, 0.20)
        chord = shape_env(slice_raw(src_g, t_gt, 0.44), decay_start_frac=0.55)
        sig = layer_mix([(catch_ball, 1.05, 0.0), (cup_clunk, 0.95, 4.0), (chord, 0.82, 48.0)], max_dur_s=0.50)
        sig = eq_sculpt(sig, hp_hz=72, peak_hz=2300, peak_db=2.8, shelf_hz=4600, shelf_db=5.5)
        sig = stereo_stage(sig, pan=0.22, width=1.28, room_wet=0.20)
        scoop_takes.append(emit(
            f"sfx_soundboard_scoop_0{idx}.wav", sig, "gemini-omni-1.2-flash + lyria-4",
            f"metal saucer catch@{t_cl}s + distorted rock scoop chord@{t_gt}s",
            peak_dbfs=-2.0, target_rms_db=-16.8, fade_out_ms=34.0,
        ))

    sfx_entries.append({
        "id": "sfx_soundboard_scoop",
        "file": scoop_takes[0],
        "takes": scoop_takes,
        "triggers": ["hole_soundboard_scoop", "enter:hole_soundboard_scoop", "backstage_lit", "bonus:backstage_perk", "bonus"],
        "gain": 0.84,
        "pan": 0.30,
        "pitchJitter": 0.025,
        "priority": 2,
        "duckMusic": {"db": -2.5, "attack": 0.02, "release": 0.26},
        "description": "Heavy steel saucer ball catch clunk + overdriven rock soundboard chord",
        "source": "gemini-omni-1.2-flash + lyria-4",
    })

    # --- 19. Stage Diverter & Plunger Gate (PURE heavy chrome steel truss-gate & solenoid clank — ZERO vinyl scratch!) ---
    div_takes = []
    for idx, (t_m, t_t, semi) in enumerate([
        (9.74, 6.46, 0.0),
        (11.33, 9.89, 1.2),
        (7.33, 4.12, -0.8),
    ], 1):
        # Heavy steel solenoid gate slamming open/shut against chrome truss rail (ZERO DJ scratch!)
        gate_clank = resample_pitch(shape_env(slice_raw(f_flip, t_m, 0.24), decay_start_frac=0.58), semi)
        latch_snap = eq_sculpt(slice_raw(f_amp, 7.85, 0.085), hp_hz=300, lp_hz=7500)
        metal_ring = eq_sculpt(slice_raw(f_targ, t_t, 0.16), hp_hz=1200, shelf_hz=4800, shelf_db=5.0)
        sig = layer_mix([(gate_clank, 1.0, 0.0), (latch_snap, 0.78, 3.0), (metal_ring, 0.62, 6.0)], max_dur_s=0.26)
        sig = eq_sculpt(sig, hp_hz=95, peak_hz=2400, peak_db=3.6, shelf_hz=4600, shelf_db=6.0)
        sig = stereo_stage(sig, width=1.28, room_wet=0.16)
        div_takes.append(emit(
            f"sfx_diverter_stage_0{idx}.wav", sig, "gemini-omni-1.2-flash",
            f"heavy steel stage truss diverter solenoid clank@{t_m}s",
            peak_dbfs=-2.4, target_rms_db=-18.5, fade_out_ms=26.0,
        ))

    sfx_entries.append({
        "id": "sfx_diverter_stage",
        "file": div_takes[0],
        "takes": div_takes,
        "triggers": ["diverter_stage_right", "gate_plunger_exit", "diverter_open", "post_down"],
        "gain": 0.76,
        "pan": "element",
        "pitchJitter": 0.03,
        "priority": 2,
        "description": "Heavy steel truss diverter gate & road-case latch solenoid clank",
        "source": "gemini-omni-1.2-flash",
    })

    # --- 20. Left Kickback & Encore Save Post (3 explosive coil kickback blasts + screaming feedback burst!) ---
    kb_takes = []
    for idx, (t_kb, src_fb, t_fb) in enumerate([(10.78, g_black, 0.98), (12.63, g_shred, 16.80), (0.58, g_black, 8.00)], 1):
        kb = shape_env(slice_raw(f_brk, t_kb, 0.48), decay_start_frac=0.58)
        fb = shape_env(slice_raw(src_fb, t_fb, 0.56), decay_start_frac=0.62)
        sig = layer_mix([(kb, 0.85, 0.0), (fb, 1.0, 8.0)], max_dur_s=0.58)
        sig = eq_sculpt(sig, hp_hz=68, peak_hz=2500, peak_db=3.4, shelf_hz=4600, shelf_db=7.0)
        sig = stereo_stage(sig, pan=-0.35, width=1.34, room_wet=0.24)
        kb_takes.append(emit(
            f"sfx_kickback_amp_0{idx}.wav", sig, "gemini-omni-1.2-flash + lyria-4",
            f"kickback blast@{t_kb}s + guitar feedback@{t_fb}s",
            peak_dbfs=-1.6, target_rms_db=-15.5, fade_out_ms=44.0,
        ))

    sfx_entries.append({
        "id": "sfx_kickback_amp",
        "file": kb_takes[0],
        "takes": kb_takes,
        "triggers": ["kickback_amp_left", "post_encore_save", "enter:kickback_amp_left", "kickback_lit", "post_up"],
        "gain": 0.86,
        "pan": -0.45,
        "pitchJitter": 0.025,
        "priority": 3,
        "duckMusic": {"db": -3.0, "attack": 0.02, "release": 0.30},
        "description": "Explosive amp-coil kickback cannon blast + distorted feedback burst",
        "source": "gemini-omni-1.2-flash + lyria-4",
    })

    # --- 21-23. Rising Pyro Riser (RISE / HIT / LOWER — showcase hydraulics, mortar explosions, pneumatic vent!) ---
    pr_rise_takes = []
    for idx, (t_lift, t_jet, t_spk) in enumerate([(4.28, 6.92, 3.09), (0.92, 7.20, 5.57)], 1):
        lift = shape_env(slice_raw(f_hyd, t_lift, 0.90), decay_start_frac=0.72)
        jet = shape_env(slice_raw(f_hyd, t_jet, 0.75), decay_start_frac=0.65)
        spk = shape_env(slice_raw(f_pyro, t_spk, 0.65), decay_start_frac=0.60)
        sig = layer_mix([(lift, 0.90, 0.0), (jet, 0.72, 110.0), (spk, 0.58, 190.0)], max_dur_s=0.96)
        sig = eq_sculpt(sig, hp_hz=55, peak_hz=1800, peak_db=2.2, shelf_hz=4800, shelf_db=4.8)
        sig = stereo_stage(sig, pan=-0.15, width=1.32, room_wet=0.22)
        pr_rise_takes.append(emit(
            f"sfx_pyro_riser_rise_0{idx}.wav", sig, "gemini-omni-1.2-flash",
            f"pyro_hydraulic@{t_lift}s + flame jet + spark ignition",
            peak_dbfs=-1.8, target_rms_db=-16.0, fade_out_ms=40.0,
        ))

    sfx_entries.append({
        "id": "sfx_pyro_riser_rise",
        "file": pr_rise_takes[0],
        "takes": pr_rise_takes,
        "triggers": ["rising_pyro_riser:rise", "tower_rise"],
        "gain": 0.86,
        "pan": -0.15,
        "pitchJitter": 0.02,
        "priority": 3,
        "duckMusic": {"db": -3.0, "attack": 0.025, "release": 0.35},
        "description": "Rooftop hydraulic stage scissor-lift rise + pyrotechnic flame ignition",
        "source": "gemini-omni-1.2-flash",
    })

    pr_hit_soft, pr_hit_hard = [], []
    for idx, (t_py, src_g, t_gt, is_hard) in enumerate([
        (0.99, g_klock, 2.45, False),
        (5.57, g_surf, 0.92, False),
        (3.09, g_klock, 3.75, True),
        (7.39, g_black, 3.35, True),
    ]):
        py = shape_env(slice_raw(f_pyro, t_py, 0.52 if is_hard else 0.44), decay_start_frac=0.60)
        gt = shape_env(slice_raw(src_g, t_gt, 0.48 if is_hard else 0.40), decay_start_frac=0.58)
        sig = layer_mix([(py, 0.98, 0.0), (gt, 0.88 if is_hard else 0.72, 5.0)], max_dur_s=0.54 if is_hard else 0.46)
        sig = eq_sculpt(sig, hp_hz=58, low_shelf_hz=125, low_shelf_db=2.0 if is_hard else 0.0, shelf_hz=4600, shelf_db=7.0)
        sig = stereo_stage(sig, width=1.36, room_wet=0.26 if is_hard else 0.20)
        tag = f"hard_0{idx-1}" if is_hard else f"soft_0{idx+1}"
        fn = emit(
            f"sfx_pyro_riser_hit_{tag}.wav", sig, "gemini-omni-1.2-flash + lyria-4",
            f"pyro_fireworks@{t_py}s + power slam@{t_gt}s",
            peak_dbfs=-1.6 if is_hard else -3.2,
            target_rms_db=-15.5 if is_hard else -20.2,
            fade_out_ms=42.0,
        )
        (pr_hit_hard if is_hard else pr_hit_soft).append(fn)

    sfx_entries.append({
        "id": "sfx_pyro_riser_hit",
        "file": pr_hit_hard[0],
        "takes": pr_hit_soft + pr_hit_hard,
        "strength": [
            {"from": 0, "takes": pr_hit_soft},
            {"from": 560, "takes": pr_hit_hard},
        ],
        "triggers": ["rising_pyro_riser:hit", "hit:rising_pyro_riser"],
        "gain": 0.88,
        "gainByStrength": [0.64, 0.92],
        "pan": "element",
        "pitchJitter": 0.03,
        "priority": 3,
        "duckMusic": {"db": -2.8, "attack": 0.02, "release": 0.28},
        "description": "Pyrotechnic mortar canister thump, firework crackle burst & rock chord slam",
        "source": "gemini-omni-1.2-flash + lyria-4",
    })

    pr_low_takes = []
    for idx, (t_vent, t_lock) in enumerate([(11.80, 12.79), (11.95, 13.05)], 1):
        vent = shape_env(slice_raw(f_hyd, t_vent, 0.42), decay_start_frac=0.60)
        lock = shape_env(slice_raw(f_hyd, t_lock, 0.46), decay_start_frac=0.62)
        sig = layer_mix([(vent, 0.92, 0.0), (lock, 1.0, 210.0)], max_dur_s=0.68)
        sig = eq_sculpt(sig, hp_hz=70, shelf_hz=5000, shelf_db=2.8)
        sig = stereo_stage(sig, pan=-0.15, width=1.26, room_wet=0.18)
        pr_low_takes.append(emit(
            f"sfx_pyro_riser_lower_0{idx}.wav", sig, "gemini-omni-1.2-flash",
            f"pyro_hydraulic pneumatic vent@{t_vent}s + trapdoor lock",
            peak_dbfs=-2.0, target_rms_db=-17.0, fade_out_ms=34.0,
        ))

    sfx_entries.append({
        "id": "sfx_pyro_riser_lower",
        "file": pr_low_takes[0],
        "takes": pr_low_takes,
        "triggers": ["rising_pyro_riser:lower", "sunk:rising_pyro_riser"],
        "gain": 0.82,
        "pan": -0.15,
        "pitchJitter": 0.02,
        "priority": 3,
        "duckMusic": {"db": -2.0, "attack": 0.02, "release": 0.26},
        "description": "Compressed-air pneumatic stage vent hiss & heavy steel trapdoor lock",
        "source": "gemini-omni-1.2-flash",
    })

    # --- 24. Amp-Cannon Plunger Launch (HEAVY real metal spring-rod snap + pneumatic cannon + rail rush — ZERO clean guitar!) ---
    launch_takes = []
    for idx, (t_pl, t_cn, t_fb) in enumerate([
        (5.38, 10.78, 0.98),
        (7.33, 12.63, 3.80),
        (11.33, 10.78, 8.00),
    ], 1):
        # Heavy real metal plunger spring pull & snap + shooter-lane steel launch thump + fast rail whoosh!
        pl_snap = slice_raw(f_flip, t_pl, 0.34)
        cannon = shape_env(slice_raw(f_brk, t_cn, 0.34), decay_start_frac=0.52)
        rail_zip = tame_transients(shape_env(slice_raw(f_l_ramp, 1.5 + idx * 2.0, 0.42, trim_lead=False), decay_start_frac=0.55))
        # Subtle dark gritty tube-amp feedback surge (NOT a clean country guitar strum!)
        amp_surge = eq_sculpt(shape_env(slice_raw(g_black, t_fb, 0.36), decay_start_frac=0.45), hp_hz=280)
        sig = layer_mix([
            (pl_snap, 1.15, 0.0),
            (cannon, 0.82, 8.0),
            (rail_zip, 0.65, 25.0),
            (amp_surge, 0.42, 35.0),
        ], max_dur_s=0.48)
        sig = eq_sculpt(sig, hp_hz=55, low_shelf_hz=150, low_shelf_db=2.5, peak_hz=2200, peak_db=3.0, shelf_hz=4600, shelf_db=6.8)
        sig = pan_sweep(stereo_stage(sig, width=1.26, room_wet=0.18), 0.48, 0.12)
        launch_takes.append(emit(
            f"sfx_launch_0{idx}.wav", sig, "gemini-omni-1.2-flash + lyria-4",
            f"heavy metal plunger spring snap@{t_pl}s + pneumatic cannon & rail rush",
            peak_dbfs=-1.8, target_rms_db=-16.5, fade_out_ms=34.0,
        ))

    sfx_entries.append({
        "id": "sfx_launch",
        "file": launch_takes[0],
        "takes": launch_takes,
        "triggers": ["launch"],
        "gain": 0.86,
        "pan": 0.40,
        "pitchJitter": 0.025,
        "priority": 2,
        "duckMusic": {"db": -2.0, "attack": 0.015, "release": 0.25},
        "description": "Heavy Amp-Cannon metal spring-plunger release snap & shooter-lane rail rush",
        "source": "gemini-omni-1.2-flash + lyria-4",
    })

    # --- 25. Hole Out / Saucer Kickout (CRISP high-voltage mechanical solenoid kickout — ZERO bongo roll!) ---
    hout_takes = []
    for idx, (t_ej, t_bk, semi) in enumerate([
        (5.38, 0.58, 0.5),
        (7.33, 10.78, -0.4),
        (12.45, 12.63, 1.0),
    ], 1):
        # Sharp single-impulse high-voltage saucer kicker solenoid + steel cup pop (NO multi-hit tom/bongo roll!)
        kicker = resample_pitch(slice_raw(f_flip, t_ej, 0.18), semi)
        coil_pop = eq_sculpt(shape_env(slice_raw(f_brk, t_bk, 0.19), decay_start_frac=0.40), hp_hz=75)
        cup_ping = eq_sculpt(slice_raw(f_crowd, 10.57 if idx % 2 else 12.33, 0.10), hp_hz=1500)
        sig = layer_mix([(kicker, 1.05, 0.0), (coil_pop, 0.82, 0.0), (cup_ping, 0.52, 2.0)], max_dur_s=0.22)
        sig = eq_sculpt(sig, hp_hz=62, low_shelf_hz=150, low_shelf_db=2.2, peak_hz=2300, peak_db=3.4, shelf_hz=4600, shelf_db=6.5)
        sig = stereo_stage(sig, width=1.24, room_wet=0.14)
        hout_takes.append(emit(
            f"sfx_hole_out_0{idx}.wav", sig, "gemini-omni-1.2-flash",
            f"high-voltage saucer kicker solenoid@{t_ej}s + steel cup eject",
            peak_dbfs=-2.0, target_rms_db=-17.2, fade_out_ms=26.0,
        ))

    sfx_entries.append({
        "id": "sfx_hole_out",
        "file": hout_takes[0],
        "takes": hout_takes,
        "triggers": ["holeOut"],
        "gain": 0.82,
        "pan": "element",
        "pitchJitter": 0.03,
        "priority": 2,
        "description": "High-voltage saucer kickout solenoid snap + steel cup eject",
        "source": "gemini-omni-1.2-flash",
    })

    # --- 26. Wood Cabinet Nudge (HEAVY hardwood cabinet shove double-thud + tube-amp spring-reverb tank rattle!) ---
    nudge_takes = []
    for idx, (t_sp, t_tm, semi) in enumerate([
        (4.05, 7.19, 0.0),
        (4.45, 10.87, -0.7),
        (4.05, 10.87, 0.8),
    ], 1):
        # Solid heavy hardwood cabinet shove + cabinet-foot settle thump at 62ms + vintage spring-reverb tank shimmer!
        wood = resample_pitch(slice_raw(f_amp, 11.24, 0.22), semi)
        wood = wood / (float(np.sqrt(np.mean(wood ** 2))) + 1e-9) * 0.16
        settle = eq_sculpt(resample_pitch(slice_raw(f_amp, 11.24, 0.20), semi - 2.4), hp_hz=45, lp_hz=900)
        settle = settle / (float(np.sqrt(np.mean(settle ** 2))) + 1e-9) * 0.12
        cab_mass = eq_sculpt(resample_pitch(slice_raw(f_snare, t_tm, 0.24), semi - 1.5), hp_hz=48, lp_hz=280)
        cab_mass = cab_mass / (float(np.sqrt(np.mean(cab_mass ** 2))) + 1e-9) * 0.11
        # Authentic vintage tube-amp spring-reverb tank metallic rattle blooming after the shove!
        spring = eq_sculpt(resample_pitch(shape_env(slice_raw(f_amp, t_sp, 0.44), decay_start_frac=0.62), semi), hp_hz=350, lp_hz=9500, peak_hz=1850, peak_db=4.2, shelf_hz=4800, shelf_db=5.5)
        spring = spring / (float(np.sqrt(np.mean(spring ** 2))) + 1e-9) * 0.14
        cab_creak = eq_sculpt(shape_env(slice_raw(f_amp, 7.85, 0.42), decay_start_frac=0.58), hp_hz=480, lp_hz=9800)
        cab_creak = cab_creak / (float(np.sqrt(np.mean(cab_creak ** 2))) + 1e-9) * 0.105
        sig = layer_mix([
            (wood, 0.96, 0.0),
            (cab_mass, 0.82, 0.0),
            (settle, 0.88, 62.0 + idx * 6.0),
            (spring, 0.95, 22.0),
            (cab_creak, 0.88, 36.0),
        ], max_dur_s=0.48)
        sig = eq_sculpt(sig, hp_hz=46, low_shelf_hz=160, low_shelf_db=1.6, peak_hz=1550, peak_db=3.6, shelf_hz=4600, shelf_db=7.2)
        sig = stereo_stage(sig, width=1.28, room_wet=0.25)
        nudge_takes.append(emit(
            f"sfx_nudge_0{idx}.wav", sig, "gemini-omni-1.2-flash",
            f"heavy hardwood road-case cabinet shove + foot settle + tube-amp spring tank@{t_sp}s",
            peak_dbfs=-1.8, target_rms_db=-16.0, fade_out_ms=42.0,
        ))

    sfx_entries.append({
        "id": "sfx_nudge",
        "file": nudge_takes[0],
        "takes": nudge_takes,
        "triggers": ["nudge", "tilt:warn_1", "tilt:warn_2"],
        "gain": 0.84,
        "pan": 0.0,
        "pitchJitter": 0.04,
        "priority": 2,
        "description": "Heavy hardwood road-case cabinet shove + vintage guitar-amp spring-reverb tank bump",
        "source": "gemini-omni-1.2-flash",
    })

    # --- 27. TILT — Heavy Industrial Breaker Trip + Electric Arc Short-Circuit Blackout ---
    brk_bang = shape_env(slice_raw(f_brk, 0.44, 0.65), decay_start_frac=0.55)
    arc_buzz = shape_env(slice_raw(f_brk, 2.30, 1.05), decay_start_frac=0.62)
    amp_die = shape_env(slice_raw(f_amp, 7.85, 0.85), decay_start_frac=0.50)
    sig_tilt = layer_mix([(brk_bang, 1.0, 0.0), (arc_buzz, 0.88, 120.0), (amp_die, 0.60, 260.0)], max_dur_s=1.25)
    sig_tilt = eq_sculpt(sig_tilt, hp_hz=45, peak_hz=2400, peak_db=2.5, shelf_hz=5000, shelf_db=3.8)
    sig_tilt = stereo_stage(sig_tilt, width=1.32, room_wet=0.22)
    fn_tilt = emit("sfx_tilt.wav", sig_tilt, "gemini-omni-1.2-flash", "breaker_tilt_kickback industrial breaker trip + arc short-circuit", peak_dbfs=-1.6, target_rms_db=-14.5, fade_out_ms=48.0)

    sfx_entries.append({
        "id": "sfx_tilt",
        "file": fn_tilt,
        "triggers": ["tilt"],
        "gain": 0.90,
        "pan": 0.0,
        "priority": 4,
        "duckMusic": {"db": -12.0, "attack": 0.015, "release": 0.80},
        "description": "Industrial circuit-breaker trip BANG + electrical arc short-circuit blackout",
        "source": "gemini-omni-1.2-flash",
    })

    # --- 28. Ball Saved (2 scorching 100% pure electric-guitar arena-rock rescue surges — ZERO brass/funk!) ---
    bs_takes = []
    for idx, (t_sh, src_ch, t_ch) in enumerate([
        (10.85, g_eb, 28.45),
        (22.50, g_klock, 17.65),
    ], 1):
        sh = shape_env(slice_raw(g_shred, t_sh, 0.62), decay_start_frac=0.58)
        ch = shape_env(slice_raw(src_ch, t_ch, 0.78), decay_start_frac=0.64)
        sig = layer_mix([(sh, 0.85, 0.0), (ch, 0.96, 85.0)], max_dur_s=0.86)
        sig = eq_sculpt(sig, hp_hz=80, peak_hz=2800, peak_db=2.6, shelf_hz=4800, shelf_db=5.8)
        sig = stereo_stage(sig, width=1.32, room_wet=0.24)
        bs_takes.append(emit(
            f"sfx_ball_saved_0{idx}.wav", sig, "lyria-4",
            f"rock shred rescue@{t_sh}s + twin-guitar power chord@{t_ch}s",
            peak_dbfs=-1.6, target_rms_db=-15.0, fade_out_ms=42.0,
        ))

    sfx_entries.append({
        "id": "sfx_ball_saved",
        "file": bs_takes[0],
        "takes": bs_takes,
        "triggers": ["ballSaved", "ball_save"],
        "gain": 0.88,
        "pan": 0.0,
        "pitchJitter": 0.02,
        "priority": 4,
        "duckMusic": {"db": -4.0, "attack": 0.02, "release": 0.35},
        "description": "Soaring overdriven electric guitar shred rescue + stadium rock power chord",
        "source": "lyria-4",
    })

    # --- 29. Extra Ball Fanfare (hero soaring dual-guitar stadium encore fanfare + pyro crackle) ---
    eb_fan = shape_env(slice_raw(g_eb, 1.75, 1.70), decay_start_frac=0.72)
    eb_py = shape_env(slice_raw(f_pyro, 10.11, 1.20), decay_start_frac=0.62)
    sig_eb = layer_mix([(eb_fan, 1.0, 0.0), (eb_py, 0.44, 40.0)], max_dur_s=1.72)
    sig_eb = eq_sculpt(sig_eb, hp_hz=70, peak_hz=2600, peak_db=2.2, shelf_hz=4800, shelf_db=4.8)
    sig_eb = stereo_stage(sig_eb, width=1.34, room_wet=0.24)
    fn_eb = emit("sfx_extra_ball.wav", sig_eb, "lyria-4 + gemini-omni-1.2-flash", "extra_ball_fanfare dual-guitar encore + pyro burst", peak_dbfs=-1.5, target_rms_db=-14.2, fade_out_ms=55.0)

    # --- 30. Jackpot Fanfare (ALL 3 100% SCORCHING DISTORTED DUAL-GUITAR ARENA ROCK — ZERO brass/funk horns!) ---
    jp_takes = []
    for idx, (src_j, t_j, t_py) in enumerate([
        (g_eb, 9.45, 12.61),
        (g_eb, 22.80, 5.57),
        (g_jp_b, 24.20, 10.11),
    ], 1):
        fan = shape_env(slice_raw(src_j, t_j, 1.60), decay_start_frac=0.72)
        py = shape_env(slice_raw(f_pyro, t_py, 1.10), decay_start_frac=0.62)
        sig = layer_mix([(fan, 1.0, 0.0), (py, 0.42, 25.0)], max_dur_s=1.64)
        sig = eq_sculpt(sig, hp_hz=68, peak_hz=2700, peak_db=2.4, shelf_hz=4800, shelf_db=5.2)
        sig = stereo_stage(sig, width=1.34, room_wet=0.24)
        jp_takes.append(emit(
            f"sfx_jackpot_0{idx}.wav", sig, "lyria-4 + gemini-omni-1.2-flash",
            f"distorted twin-guitar arena-rock fanfare@{t_j}s + pyro spark shower",
            peak_dbfs=-1.5, target_rms_db=-14.2, fade_out_ms=55.0,
        ))

    sfx_entries.append({
        "id": "sfx_jackpot",
        "file": jp_takes[0],
        "takes": jp_takes,
        "triggers": ["jackpot", "super_jackpot", "wizard_encore", "rising_pyro_riser:super_bonus", "char_blue_guitarist", "char_yellow_drummer"],
        "gain": 0.90,
        "pan": 0.0,
        "pitchJitter": 0.015,
        "priority": 3,
        "duckMusic": {"db": -5.0, "attack": 0.025, "release": 0.45},
        "description": "Scorching distorted dual-guitar stadium rock jackpot fanfare + rooftop pyro",
        "source": "lyria-4 + gemini-omni-1.2-flash",
    })

    # --- 31. Drain (BOTH takes heavy steel trough clank + DARK distorted electric-guitar power-chord dive-bomb — ZERO wah horn!) ---
    drain_takes = []
    for idx, (t_tr, t_dv) in enumerate([(10.57, 2.05), (11.51, 11.00)], 1):
        tr = eq_sculpt(shape_env(slice_raw(f_crowd, t_tr, 1.05), decay_start_frac=0.65), hp_hz=110, shelf_hz=4800, shelf_db=5.5)
        dv = shape_env(slice_raw(g_drain, t_dv, 1.24), decay_start_frac=0.70)
        # Normalize both layers cleanly so take 1 & take 2 match in dark heavy rock weight!
        tr = tr / (float(np.sqrt(np.mean(tr ** 2))) + 1e-9) * 0.14
        dv = dv / (float(np.sqrt(np.mean(dv ** 2))) + 1e-9) * 0.20
        sig = layer_mix([(tr, 1.0, 0.0), (dv, 1.0, 35.0)], max_dur_s=1.28)
        sig = eq_sculpt(sig, hp_hz=58, low_shelf_hz=140, low_shelf_db=2.2, peak_hz=2100, peak_db=2.5, shelf_hz=4600, shelf_db=8.5)
        sig = stereo_stage(sig, width=1.30, room_wet=0.22)
        drain_takes.append(emit(
            f"sfx_drain_0{idx}.wav", sig, "gemini-omni-1.2-flash + lyria-4",
            f"steel trough clank@{t_tr}s + dark distorted guitar dive-bomb@{t_dv}s",
            peak_dbfs=-1.8, target_rms_db=-16.0, fade_out_ms=52.0,
        ))

    sfx_entries.append({
        "id": "sfx_drain",
        "file": drain_takes[0],
        "takes": drain_takes,
        "triggers": ["ball_drain", "drain"],
        "gain": 0.88,
        "pan": 0.0,
        "pitchJitter": 0.02,
        "priority": 4,
        "duckMusic": {"db": -4.5, "attack": 0.02, "release": 0.45},
        "description": "Steel pinball metal-trough clank + dark electric guitar whammy-bar dive-bomb",
        "source": "gemini-omni-1.2-flash + lyria-4",
    })

    # --- 32. Game Over (DARK heavy midnight-metal descending power-chord cadence into amp breaker power-down!) ---
    go_cad = shape_env(slice_raw(g_over, 0.38, 2.45, trim_lead=False), decay_start_frac=0.70)
    go_cym = eq_sculpt(shape_env(slice_raw(f_cym, 6.80, 2.30), decay_start_frac=0.68), hp_hz=2600, shelf_hz=4800, shelf_db=5.0)
    go_cym = go_cym / (float(np.sqrt(np.mean(go_cym ** 2))) + 1e-9) * 0.095
    go_brk = shape_env(slice_raw(f_brk, 0.44, 0.65), decay_start_frac=0.55)
    sig_go = layer_mix([(go_cad, 1.0, 0.0), (go_cym, 0.82, 0.0), (go_brk, 0.68, 1980.0)], max_dur_s=2.55)
    sig_go = eq_sculpt(sig_go, hp_hz=58, low_shelf_hz=140, low_shelf_db=-2.8, peak_hz=2300, peak_db=3.6, shelf_hz=4600, shelf_db=10.5)
    sig_go = stereo_stage(sig_go, width=1.36, room_wet=0.28)
    fn_go = emit(
        "sfx_game_over.wav", sig_go, "lyria-4 + gemini-omni-1.2-flash",
        "gameover_cadence@0.38s heavy midnight power-chord descent + bronze crash + breaker shutoff",
        peak_dbfs=-1.5, target_rms_db=-14.5, fade_out_ms=90.0, trim_lead=False,
    )

    sfx_entries.append({
        "id": "sfx_game_over",
        "file": fn_go,
        "triggers": ["game_over"],
        "gain": 0.90,
        "pan": 0.0,
        "priority": 3,
        "duckMusic": {"db": -10.0, "attack": 0.04, "release": 1.0},
        "description": "Heavy midnight arena-rock descending power-chord cadence into amp breaker shutoff",
        "source": "lyria-4 + gemini-omni-1.2-flash",
    })

    # =========================================================================
    # 3. 10 GRAVELLY ROOFTOP STADIUM PA ROCK MC CALLOUTS (`gemini-3.8-flash-tts`, Algenib)
    # =========================================================================
    voice_specs = [
        ("vo_voltage_fang", "vo_voltage_fang.wav", "algenib_voltage_fang.wav",
         ["start", "table_start"], "Voltage Fang Festival!"),
        ("vo_blackout_surge", "vo_blackout_surge.wav", "algenib_blackout_surge.wav",
         ["mode_start:blackout"], "Blackout Surge!"),
        ("vo_vinyl_duel", "vo_vinyl_duel.wav", "algenib_vinyl_duel.wav",
         ["multiball_start:vinyl_duel"], "Vinyl Scratch Duel!"),
        ("vo_drum_thunder", "vo_drum_thunder.wav", "algenib_drum_thunder.wav",
         ["mode_start:drum_thunder"], "Drum Thunder!"),
        ("vo_kaiju_feedback", "vo_kaiju_feedback.wav", "algenib_kaiju.wav",
         ["multiball_start:kaiju_feedback"], "Kaiju Feedback Multiball!"),
        ("vo_skyline_detonation", "vo_skyline_detonation.wav", "algenib_skyline.wav",
         ["bonus:skyline_detonation"], "Skyline Detonation!"),
        ("vo_jackpot", "vo_jackpot.wav", "algenib_jackpot.wav",
         ["jackpot:kaiju_feedback", "jackpot:vinyl_reverse", "jackpot:fuse_blow"], "Jackpot!"),
        ("vo_super_jackpot", "vo_super_jackpot.wav", "algenib_super_jackpot.wav",
         ["jackpot:kaiju_super", "jackpot:vinyl_double", "jackpot:festival_immortal"], "Super Jackpot!"),
        ("vo_headliner_meltdown", "vo_headliner_meltdown.wav", "algenib_headliner_meltdown.wav",
         ["mode_start:meltdown"], "Headliner Meltdown!"),
        ("vo_extra_ball", "vo_extra_ball.wav", "algenib_extra_ball.wav",
         ["extra_ball", "extraBall", "shoot_again"], "Extra Ball!"),
    ]
    voice_entries = []
    for vid, out_fn, src_fn, triggers, text in voice_specs:
        v_sig = process_stadium_pa_voice(TTS / src_fn, target_rms_db=-14.0, peak_dbfs=-1.6)
        write_wav_16bit(AUDIO_DIR / out_fn, v_sig)
        provenance_rows.append((out_fn, "gemini-3.8-flash-tts (Algenib)", f"Wet rooftop stadium PA rock MC callout: \"{text}\" (source {src_fn})"))
        voice_entries.append({
            "id": vid,
            "file": out_fn,
            "triggers": triggers,
            "text": text,
            "gain": 0.88,
            "pan": 0.0,
            "priority": 4,
            "duckMusic": {"db": -5.5, "attack": 0.025, "release": 0.40},
            "model": "gemini-3.8-flash-tts",
            "voice": "Algenib",
        })

    sfx_entries.append({
        "id": "sfx_extra_ball",
        "file": fn_eb,
        "layers": [
            {"file": fn_eb, "delayMs": 0, "gain": 0.88},
            {"file": "vo_extra_ball.wav", "delayMs": 140, "gain": 0.88},
        ],
        "triggers": ["extraBall", "extra_ball", "shoot_again", "add_ball"],
        "gain": 0.90,
        "pan": 0.0,
        "priority": 3,
        "duckMusic": {"db": -5.5, "attack": 0.025, "release": 0.45},
        "description": "Stadium encore dual-guitar extra-ball fanfare layered with MC callout",
        "source": "lyria-4 + gemini-omni-1.2-flash + gemini-3.8-flash-tts",
    })

    # =========================================================================
    # 4. 4 SIGNATURE VOLTAGE FANG HERO EVENT STINGERS (100% PURE ROCK/METAL!)
    # =========================================================================

    # Blackout Surge stinger
    blk_sw = slice_raw(f_brk, 0.44, 0.48)
    blk_arc = eq_sculpt(shape_env(slice_raw(f_brk, 2.30, 0.85), decay_start_frac=0.58), hp_hz=1400)
    blk_gt = shape_env(slice_raw(g_black, 3.35, 1.25), decay_start_frac=0.68)
    sig_blk = layer_mix([(blk_sw, 0.95, 0.0), (blk_arc, 0.58, 35.0), (blk_gt, 0.92, 85.0)], max_dur_s=1.35)
    sig_blk = eq_sculpt(sig_blk, hp_hz=60, shelf_hz=4800, shelf_db=7.5)
    sig_blk = stereo_stage(sig_blk, width=1.34, room_wet=0.24)
    fn_blk = emit("sfx_stinger_blackout.wav", sig_blk, "gemini-omni-1.2-flash + lyria-4", "breaker slam + electric arc + blackout_meltdown feedback surge", peak_dbfs=-1.6, target_rms_db=-14.2, fade_out_ms=48.0)
    sfx_entries.append({
        "id": "sfx_stinger_blackout",
        "file": fn_blk,
        "layers": [
            {"file": fn_blk, "delayMs": 0, "gain": 0.88},
            {"file": "vo_blackout_surge.wav", "delayMs": 180, "gain": 0.88},
        ],
        "triggers": ["mode_start:blackout"],
        "gain": 0.88,
        "pan": 0.0,
        "priority": 3,
        "duckMusic": {"db": -5.5, "attack": 0.02, "release": 0.45},
        "description": "Act 1 Blackout Circuit Breaker slam + high-voltage guitar feedback surge",
        "source": "gemini-omni-1.2-flash + lyria-4 + gemini-3.8-flash-tts",
    })

    # Skyline Detonation stinger (double rooftop pyro mortar explosions + HEAVY DISTORTED METAL GUITAR CLIMAX — ZERO brass!)
    sky_m1 = shape_env(slice_raw(f_pyro, 10.11, 1.45), decay_start_frac=0.66)
    sky_m2 = shape_env(slice_raw(f_pyro, 12.61, 1.45), decay_start_frac=0.66)
    sky_gt = shape_env(slice_raw(g_klock, 27.55, 1.55), decay_start_frac=0.70)
    sig_sky = layer_mix([(sky_m1, 1.0, 0.0), (sky_m2, 0.88, 200.0), (sky_gt, 0.98, 55.0)], max_dur_s=1.70)
    sig_sky = eq_sculpt(sig_sky, hp_hz=48, low_shelf_hz=120, low_shelf_db=2.4, shelf_hz=4800, shelf_db=5.5)
    sig_sky = stereo_stage(sig_sky, width=1.38, room_wet=0.28)
    fn_sky = emit("sfx_stinger_skyline_detonation.wav", sig_sky, "gemini-omni-1.2-flash + lyria-4", "double rooftop mortar fireworks + kaiju_lock_stingers heavy metal climax", peak_dbfs=-1.4, target_rms_db=-13.8, fade_out_ms=58.0)
    sfx_entries.append({
        "id": "sfx_stinger_skyline_detonation",
        "file": fn_sky,
        "layers": [
            {"file": fn_sky, "delayMs": 0, "gain": 0.88},
            {"file": "vo_skyline_detonation.wav", "delayMs": 160, "gain": 0.88},
        ],
        "triggers": ["bonus:skyline_detonation"],
        "gain": 0.90,
        "pan": 0.0,
        "priority": 4,
        "duckMusic": {"db": -6.0, "attack": 0.02, "release": 0.50},
        "description": "3-Hit Pyro Amp-Tower Skyline Detonation rooftop fireworks + distorted guitar climax",
        "source": "gemini-omni-1.2-flash + lyria-4 + gemini-3.8-flash-tts",
    })

    # Super Jackpot stinger (100% pure soaring twin-guitar stadium rock climax + Kaiju roar + rooftop pyro!)
    sjp_fn = shape_env(slice_raw(g_eb, 16.45, 1.80), decay_start_frac=0.72)
    sjp_kj = shape_env(slice_raw(f_kaiju, 2.80, 0.95), decay_start_frac=0.60)
    sjp_py = shape_env(slice_raw(f_pyro, 7.39, 1.10), decay_start_frac=0.62)
    sig_sjp = layer_mix([(sjp_fn, 1.0, 0.0), (sjp_kj, 0.56, 30.0), (sjp_py, 0.54, 80.0)], max_dur_s=1.86)
    sig_sjp = eq_sculpt(sig_sjp, hp_hz=55, peak_hz=2600, peak_db=2.2, shelf_hz=4800, shelf_db=5.2)
    sig_sjp = stereo_stage(sig_sjp, width=1.38, room_wet=0.28)
    fn_sjp = emit("sfx_stinger_super_jackpot.wav", sig_sjp, "lyria-4 + gemini-omni-1.2-flash", "extra_ball_fanfare@16.45s twin-guitar stadium climax + Kaiju roar + rooftop pyro", peak_dbfs=-1.4, target_rms_db=-13.8, fade_out_ms=60.0)
    sfx_entries.append({
        "id": "sfx_stinger_super_jackpot",
        "file": fn_sjp,
        "layers": [
            {"file": fn_sjp, "delayMs": 0, "gain": 0.88},
            {"file": "vo_super_jackpot.wav", "delayMs": 140, "gain": 0.88},
        ],
        "triggers": ["jackpot:kaiju_super", "jackpot:vinyl_double", "jackpot:festival_immortal"],
        "gain": 0.90,
        "pan": 0.0,
        "priority": 4,
        "duckMusic": {"db": -6.0, "attack": 0.02, "release": 0.50},
        "description": "Colossal twin-guitar Super Jackpot climax + Kaiju roar + MC callout",
        "source": "lyria-4 + gemini-omni-1.2-flash + gemini-3.8-flash-tts",
    })

    # Headliner Meltdown Wizard Finale start stinger
    mlt_gt = shape_env(slice_raw(g_black, 8.00, 1.82), decay_start_frac=0.72)
    mlt_hy = shape_env(slice_raw(f_hyd, 6.85, 1.30), decay_start_frac=0.62)
    mlt_py = shape_env(slice_raw(f_pyro, 12.61, 1.40), decay_start_frac=0.64)
    sig_mlt = layer_mix([(mlt_gt, 1.0, 0.0), (mlt_hy, 0.58, 25.0), (mlt_py, 0.55, 120.0)], max_dur_s=1.88)
    sig_mlt = eq_sculpt(sig_mlt, hp_hz=50, low_shelf_hz=130, low_shelf_db=2.2, shelf_hz=4800, shelf_db=4.8)
    sig_mlt = stereo_stage(sig_mlt, width=1.40, room_wet=0.28)
    fn_mlt = emit("sfx_stinger_meltdown_start.wav", sig_mlt, "lyria-4 + gemini-omni-1.2-flash", "blackout_meltdown drop-G siren + pyro stage ignition", peak_dbfs=-1.4, target_rms_db=-13.8, fade_out_ms=60.0)
    sfx_entries.append({
        "id": "sfx_stinger_meltdown_start",
        "file": fn_mlt,
        "layers": [
            {"file": fn_mlt, "delayMs": 0, "gain": 0.88},
            {"file": "vo_headliner_meltdown.wav", "delayMs": 180, "gain": 0.88},
        ],
        "triggers": ["mode_start:meltdown"],
        "gain": 0.90,
        "pan": 0.0,
        "priority": 4,
        "duckMusic": {"db": -6.0, "attack": 0.02, "release": 0.52},
        "description": "Headliner Rooftop Meltdown 5-ball finale overload siren + pyro ignition",
        "source": "lyria-4 + gemini-omni-1.2-flash + gemini-3.8-flash-tts",
    })

    # =========================================================================
    # 5. 3 CONTINUOUS SILKY ROLLING LOOPS (RMS-LOCKED REAL-SPECTRUM RESYNTHESIS — ZERO CLINKS/KNOCKS!)
    # =========================================================================
    def build_loop_pair(prefix: str, builder_fn, offsets: list[tuple[float, float, int]], dur_s: float, target_rms_db: float, desc_src: str) -> list[str]:
        fns = []
        for idx, offs in enumerate(offsets, 1):
            comb = builder_fn(*offs)
            lp = make_seamless_loop(comb, target_dur_s=dur_s, xfade_s=0.45, peak_dbfs=-6.6, target_rms_db=target_rms_db)
            fn = f"{prefix}_0{idx}.wav"
            write_wav_16bit(AUDIO_DIR / fn, lp)
            provenance_rows.append((fn, "gemini-omni-1.2-flash", f"{desc_src} (take {idx})"))
            fns.append(fn)
        return fns

    # 1. Steel ball rolling over resonant hollow hardwood rooftop stage deck (TACTILE continuous rolling grain, RMS-locked!)
    def _deck_bed(o1: float, o2: float, seed: int) -> np.ndarray:
        raw_d = slice_raw(f_l_deck, o1, 5.20, trim_lead=False)
        raw_r = slice_raw(f_l_ramp, o2, 4.80, trim_lead=False)
        # Tight 85ms real-spectrum overlap-add + organic transient-tamed deck roll -> tactile wood grain, zero wind swish!
        smooth_wood = spectral_smooth_texture(raw_d, 2.85, seed=seed, win_s=0.088)
        smooth_grain = spectral_smooth_texture(raw_r, 2.85, seed=seed + 101, win_s=0.072)
        org = tame_transients(slice_raw(f_l_deck, o1 + 0.4, 2.85, trim_lead=False), win_ms=16.0, ratio=1.18)
        wood = eq_sculpt(smooth_wood * 0.68 + org * 0.38, hp_hz=62, lp_hz=2400, peak_hz=440, peak_db=5.5, peak_q=1.1)
        wood = wood / (float(np.sqrt(np.mean(wood ** 2))) + 1e-9) * 0.130
        contact = eq_sculpt(smooth_grain, hp_hz=1750, lp_hz=11000, peak_hz=3500, peak_db=5.0, shelf_hz=5000, shelf_db=6.2)
        contact = contact / (float(np.sqrt(np.mean(contact ** 2))) + 1e-9) * 0.105
        return stereo_stage(eq_sculpt(wood + contact, hp_hz=62, lp_hz=11000, shelf_hz=4800, shelf_db=5.5), width=1.26, haas_ms=0.7)

    deck_loops = build_loop_pair(
        "loop_ball_rolling", _deck_bed,
        [(0.5, 1.0, 4101), (3.1, 3.8, 4102)],
        dur_s=2.25, target_rms_db=-23.5, desc_src="Seamless tactile hollow hardwood concert stage-deck steel ball rolling loop",
    )

    # 2. Steel ball rushing fast up glossy acrylic guitar-fretboard ramp (TACTILE fast acrylic glide, RMS-locked!)
    def _ramp_bed(o1: float, o2: float, seed: int) -> np.ndarray:
        raw_r = slice_raw(f_l_ramp, o1, 5.20, trim_lead=False)
        raw_d = slice_raw(f_l_deck, o2, 4.80, trim_lead=False)
        smooth_r = spectral_smooth_texture(raw_r, 2.65, seed=seed, win_s=0.080)
        smooth_d = spectral_smooth_texture(raw_d, 2.65, seed=seed + 202, win_s=0.096)
        glide = eq_sculpt(smooth_r, hp_hz=260, lp_hz=11000, peak_hz=920, peak_db=-6.5, peak_q=1.2)
        glide = eq_sculpt(glide, peak_hz=1750, peak_db=4.6, peak_q=1.3, shelf_hz=4600, shelf_db=7.8)
        glide = glide / (float(np.sqrt(np.mean(glide ** 2))) + 1e-9) * 0.145
        body = eq_sculpt(smooth_d, hp_hz=120, lp_hz=850)
        body = body / (float(np.sqrt(np.mean(body ** 2))) + 1e-9) * 0.060
        return stereo_stage(eq_sculpt(glide + body, hp_hz=120, lp_hz=11000, shelf_hz=4600, shelf_db=6.8), width=1.32, haas_ms=0.8)

    ramp_loops = build_loop_pair(
        "loop_ramp_ride", _ramp_bed,
        [(0.6, 1.2, 4201), (3.4, 4.2, 4202)],
        dur_s=2.10, target_rms_db=-25.5, desc_src="Seamless continuous glossy acrylic guitar-fretboard ramp glide loop",
    )

    # 3. Steel ball singing smoothly along twin chrome truss wireforms (CONTINUOUS brushed-steel rail hum, RMS-locked!)
    def _wire_bed(o1: float, o2: float, seed: int) -> np.ndarray:
        raw_w = slice_raw(f_l_wire, o1, 5.20, trim_lead=False)
        raw_r = slice_raw(f_l_ramp, o2, 4.80, trim_lead=False)
        smooth_w = spectral_smooth_texture(raw_w, 2.65, seed=seed, win_s=0.084)
        smooth_r = spectral_smooth_texture(raw_r, 2.65, seed=seed + 303, win_s=0.092)
        rail = eq_sculpt(smooth_w, hp_hz=520, lp_hz=10800, peak_hz=2100, peak_db=4.8, peak_q=1.4, shelf_hz=5000, shelf_db=3.5)
        rail = rail / (float(np.sqrt(np.mean(rail ** 2))) + 1e-9) * 0.125
        hum = eq_sculpt(smooth_r, hp_hz=260, lp_hz=4200, peak_hz=900, peak_db=-5.0)
        hum = hum / (float(np.sqrt(np.mean(hum ** 2))) + 1e-9) * 0.082
        return stereo_stage(eq_sculpt(rail + hum, hp_hz=220, lp_hz=10800, shelf_hz=5000, shelf_db=3.5), width=1.34, haas_ms=-0.85)

    wire_loops = build_loop_pair(
        "loop_wireform_roll", _wire_bed,
        [(0.5, 1.1, 4301), (3.0, 3.7, 4302)],
        dur_s=2.10, target_rms_db=-25.5, desc_src="Seamless continuous twin chrome stage-truss wireform steel rolling loop",
    )

    loops_list = [
        {
            "id": "loop_ball_rolling",
            "loop": deck_loops[0],
            "takes": deck_loops,
            "while": "ball_rolling",
            "gainBySpeed": [0.10, 0.44],
            "pitchBySpeed": [0.84, 1.24],
            "pan": "element",
            "priority": 1,
            "description": "Continuous steel pinball rolling over resonant hardwood concert stage deck",
            "source": "gemini-omni-1.2-flash",
        },
        {
            "id": "loop_ramp_ride",
            "loop": ramp_loops[0],
            "takes": ramp_loops,
            "while": "rail_rolling:ramp_guitar_fretboard",
            "gainBySpeed": [0.22, 0.56],
            "pitchBySpeed": [0.88, 1.32],
            "pan": "element",
            "priority": 2,
            "description": "Continuous high-speed steel ball gliding along electric-blue guitar fretboard ramp",
            "source": "gemini-omni-1.2-flash",
        },
        {
            "id": "loop_wireform_roll",
            "loop": wire_loops[0],
            "takes": wire_loops,
            "while": "rail_rolling",
            "gainBySpeed": [0.20, 0.54],
            "pitchBySpeed": [0.90, 1.30],
            "pan": "element",
            "priority": 2,
            "description": "Continuous steel pinball singing along twin chrome stage-truss wireforms",
            "source": "gemini-omni-1.2-flash",
        },
    ]

    # =========================================================================
    # 6. WRITE `audio/audio.json` (Schema 4.0 — Full Stereo Multi-Take Engine)
    # =========================================================================
    doc = {
        "schemaVersion": "4.0",
        "tableId": "neon_monster_jam",
        "title": "Voltage Fang Festival",
        "sampleRateHz": SR,
        "bitDepth": 16,
        "channels": 2,
        "mix": {
            "voices": 24,
            "masterGain": 0.94,
            "musicBaseGain": 0.58,
            "sfxBaseGain": 0.86,
            "crossfade": 0.45,
            "musicCrossfadeSec": 0.45,
            "pauseFadeSec": 0.08,
            "duckAttackSec": 0.03,
            "duckReleaseSec": 0.40,
            "preserveStereo": True,
            "limiterCeilingDb": -1.0,
            "priorityOrder": [
                "4_system_tilt_voice",
                "3_fanfare_stinger_ramp_pyro",
                "2_mechanical_bumper_target_0ms",
                "1_spinner_rollover_loop",
                "0_music",
            ],
        },
        "music": music_list,
        "sfx": sfx_entries,
        "loops": loops_list,
        "voices": voice_entries,
    }
    (AUDIO_DIR / "audio.json").write_text(json.dumps(doc, indent=2) + "\n", encoding="utf-8")

    all_wavs = sorted(AUDIO_DIR.glob("*.wav"))
    total_mb = sum(p.stat().st_size for p in all_wavs) / 1e6
    print(f"\nBuilt {len(all_wavs)} WAV files ({len(sfx_entries)} SFX groups, {len(loops_list)} loops, {len(voice_entries)} MC callouts, {len(music_list)} music loops) = {total_mb:.2f} MB total!")

    prov_path = raw_dir / "provenance_manifest.json"
    prov_path.write_text(json.dumps([{"file": f, "model": m, "notes": n} for f, m, n in provenance_rows], indent=2) + "\n", encoding="utf-8")

    if build_mix:
        render_gameplay_mix_and_audition(raw_dir)


def render_gameplay_mix_and_audition(raw_dir: Path):
    """Render spacious 26-second gameplay mix + solo audition reel + loop-wrap verification clip."""
    print("\nRendering 26-second gameplay mix, solo audition reel, and loop-wrap reel...")
    dur_s = 26.0
    n = int(round(dur_s * SR))

    m_main = load_wav(AUDIO_DIR / "music_main_loop.wav")
    m_multi = load_wav(AUDIO_DIR / "music_multiball.wav")
    m_wiz = load_wav(AUDIO_DIR / "music_wizard_mode.wav")

    music = np.zeros((n, 2), dtype=np.float64)
    xf = int(round(0.50 * SR))
    t1 = int(round(11.6 * SR))
    t2 = int(round(21.4 * SR))

    music[:t1] = m_main[:t1] * 0.50
    c = np.linspace(0.0, math.pi * 0.5, xf)[:, None]
    music[t1 - xf : t1] = m_main[t1 - xf : t1] * 0.50 * np.cos(c) + m_multi[:xf] * 0.54 * np.sin(c)
    len_m2 = t2 - t1
    music[t1:t2] = m_multi[xf : xf + len_m2] * 0.54
    music[t2 - xf : t2] = m_multi[xf + len_m2 - xf : xf + len_m2] * 0.54 * np.cos(c) + m_wiz[:xf] * 0.56 * np.sin(c)
    rem = n - t2
    music[t2:] = m_wiz[xf : xf + rem] * 0.56

    duck_db = np.zeros(n, dtype=np.float64)
    sfx_bus = np.zeros((n, 2), dtype=np.float64)

    def place(t_s: float, fname: str, gain: float = 0.86, pan: float = 0.0, duck: float = 0.0):
        sig = load_wav(AUDIO_DIR / fname).copy()
        if abs(pan) > 1e-3:
            sig = stereo_stage(sig, pan=pan, width=1.0)
        i0 = int(round(t_s * SR))
        if i0 >= n:
            return
        take = min(len(sig), n - i0)
        sfx_bus[i0 : i0 + take] += sig[:take] * gain
        if duck < -0.1:
            d_end = min(n, i0 + take + int(0.18 * SR))
            atk = int(0.025 * SR)
            rel = int(0.28 * SR)
            env = np.full(d_end - i0, duck, dtype=np.float64)
            if atk < len(env):
                env[:atk] = np.linspace(0.0, duck, atk)
            if rel < len(env):
                env[-rel:] = np.linspace(duck, 0.0, rel)
            duck_db[i0:d_end] = np.minimum(duck_db[i0:d_end], env)

    def place_loop(t0_s: float, t1_s: float, fname: str, gain: float):
        lp = load_wav(AUDIO_DIR / fname)
        i0, i1 = int(round(t0_s * SR)), min(n, int(round(t1_s * SR)))
        L = i1 - i0
        reps = int(math.ceil(L / len(lp)))
        tiled = np.tile(lp, (reps, 1))[:L]
        fe = min(L // 4, int(0.08 * SR))
        tiled[:fe] *= np.linspace(0.0, 1.0, fe)[:, None]
        tiled[-fe:] *= np.linspace(1.0, 0.0, fe)[:, None]
        sfx_bus[i0:i1] += tiled * gain

    # ACT 0: Intro + Spring-Plunger Launch + Smooth Rolling Deck
    place(0.20, "vo_voltage_fang.wav", 0.88, 0.0, -5.5)
    place(2.05, "sfx_launch_01.wav", 0.90, 0.35, -2.5)
    place_loop(2.40, 6.40, "loop_ball_rolling_01.wav", 0.36)
    place(2.75, "sfx_rollover_amp_01.wav", 0.70, 0.20)
    place(2.96, "sfx_rollover_amp_02.wav", 0.70, 0.30)

    # 3-Drum Crescent Bumper Nest (crisp snare -> resonant tom -> bronze crash -> snare!)
    place(3.30, "sfx_drum_snare_soft_01.wav", 0.84, 0.15, -2.0)
    place(3.58, "sfx_drum_tom_hard_01.wav", 0.90, 0.32, -2.0)
    place(3.88, "sfx_drum_cymbal_hard_01.wav", 0.84, 0.15, -2.0)
    place(4.20, "sfx_drum_snare_hard_01.wav", 0.90, 0.15, -2.0)

    # Slingshot + Heavy Flippers + R-O-K Drop + Captive Pick + Guitar Fretboard Ramp!
    place(4.65, "sfx_slingshot_hard_01.wav", 0.88, 0.32, -2.0)
    place(5.10, "sfx_flip_left_01.wav", 0.86, -0.35, -1.5)
    place(5.26, "sfx_drop_jam_rok_hard_01.wav", 0.88, -0.30, -2.0)
    place(5.68, "sfx_flip_right_01.wav", 0.86, 0.35, -1.5)
    place(5.84, "sfx_captive_pick_01.wav", 0.88, -0.10, -2.2)
    place(6.40, "sfx_flip_left_02.wav", 0.86, -0.35, -1.5)
    place(6.55, "sfx_ramp_guitar_01.wav", 0.90, 0.25, -3.5)
    place_loop(6.55, 7.80, "loop_ramp_ride_01.wav", 0.42)
    place_loop(7.75, 8.85, "loop_wireform_roll_01.wav", 0.40)

    # Crisp rapid single-stroke Vinyl Spinner -> Turntable Whirl -> Vinyl Scratch Duel!
    place(9.15, "sfx_flip_right_02.wav", 0.86, 0.35, -1.5)
    for k, dt in enumerate([9.30, 9.40, 9.50, 9.61, 9.73, 9.86]):
        place(dt, f"sfx_spinner_vinyl_0{(k % 4) + 1}.wav", 0.74, 0.30, -1.2)
    place(10.15, "sfx_turntable_whirl_01.wav", 0.88, 0.30, -3.2)
    place(10.95, "vo_vinyl_duel.wav", 0.88, 0.0, -5.8)

    # Multiball Action: Crowd-Surf Ramp + Heavy Flippers + Pyro Riser -> 3 mortar slams -> Skyline Detonation!
    place(12.50, "sfx_flip_right_03.wav", 0.88, 0.35, -2.0)
    place(12.66, "sfx_ramp_crowd_surf_01.wav", 0.90, -0.25, -3.8)
    place(13.85, "sfx_pyro_riser_rise_01.wav", 0.88, -0.15, -3.5)
    place(14.80, "sfx_pyro_riser_hit_soft_01.wav", 0.86, -0.15, -3.0)
    place(15.22, "sfx_pyro_riser_hit_hard_01.wav", 0.92, -0.15, -3.5)
    place(15.65, "sfx_stinger_skyline_detonation.wav", 0.92, 0.0, -5.8)
    place(15.85, "vo_skyline_detonation.wav", 0.88, 0.0, -6.0)

    # Kaiju Jaw + Lock + Super Jackpot (spacious separation before Meltdown!)
    place(17.75, "sfx_kaiju_jaw_01.wav", 0.90, 0.0, -4.0)
    place(18.65, "sfx_kaiju_lock_01.wav", 0.90, 0.0, -4.8)
    place(19.60, "sfx_stinger_super_jackpot.wav", 0.90, 0.0, -5.8)
    place(19.75, "vo_super_jackpot.wav", 0.88, 0.0, -6.0)

    # Clean breath -> Headliner Meltdown Wizard Finale -> Kickback + Rock Jackpot!
    place(21.65, "sfx_stinger_meltdown_start.wav", 0.90, 0.0, -5.8)
    place(21.85, "vo_headliner_meltdown.wav", 0.88, 0.0, -6.0)
    place(23.75, "sfx_kickback_amp_01.wav", 0.88, -0.40, -3.5)
    place(24.25, "sfx_jackpot_02.wav", 0.90, 0.0, -4.8)

    music_ducked = music * (10.0 ** (duck_db / 20.0))[:, None]
    mix = soft_limit(music_ducked + sfx_bus, ceiling=0.91)
    fi = int(0.04 * SR)
    fo = int(0.75 * SR)
    mix[:fi] *= (0.5 * (1.0 - np.cos(math.pi * np.linspace(0, 1, fi))))[:, None]
    mix[-fo:] *= (0.5 * (1.0 + np.cos(math.pi * np.linspace(0, 1, fo))))[:, None]
    mix_path = raw_dir / "voltage_fang_gameplay_mix.wav"
    write_wav_16bit(mix_path, mix)
    print(f"  Wrote 26s gameplay mix: {mix_path.name} ({approx_lufs(mix)} LUFS)")

    # Solo audition reel
    gap = np.zeros((int(0.22 * SR), 2), dtype=np.float64)
    reel_items = [
        "sfx_flip_left_01.wav", "sfx_flip_right_01.wav",
        "sfx_drum_snare_soft_01.wav", "sfx_drum_snare_hard_01.wav",
        "sfx_drum_tom_soft_01.wav", "sfx_drum_tom_hard_01.wav", "sfx_drum_tom_hard_02.wav",
        "sfx_drum_cymbal_hard_01.wav", "sfx_slingshot_hard_01.wav",
        "sfx_spinner_vinyl_01.wav", "sfx_spinner_vinyl_02.wav", "sfx_turntable_whirl_01.wav",
        "sfx_drop_jam_rok_hard_01.wav", "sfx_amp_standup_hard_01.wav",
        "sfx_captive_pick_01.wav", "sfx_rollover_amp_01.wav", "sfx_rollover_amp_03.wav",
        "sfx_diverter_stage_01.wav", "sfx_stage_vuk_01.wav", "sfx_stage_vuk_03.wav",
        "sfx_soundboard_scoop_01.wav", "sfx_hole_out_01.wav",
        "sfx_launch_01.wav", "sfx_nudge_01.wav", "sfx_kickback_amp_01.wav",
        "sfx_ramp_guitar_01.wav", "sfx_ramp_crowd_surf_01.wav",
        "sfx_kaiju_jaw_01.wav", "sfx_kaiju_lock_01.wav",
        "sfx_pyro_riser_rise_01.wav", "sfx_pyro_riser_hit_hard_01.wav", "sfx_pyro_riser_lower_01.wav",
        "sfx_tilt.wav", "sfx_ball_saved_01.wav", "sfx_drain_01.wav", "sfx_drain_02.wav",
        "sfx_jackpot_01.wav", "sfx_jackpot_02.wav", "sfx_extra_ball.wav",
        "sfx_stinger_blackout.wav", "sfx_stinger_skyline_detonation.wav",
        "sfx_stinger_super_jackpot.wav", "sfx_stinger_meltdown_start.wav", "sfx_game_over.wav",
        "vo_voltage_fang.wav", "vo_blackout_surge.wav", "vo_vinyl_duel.wav",
        "vo_drum_thunder.wav", "vo_kaiju_feedback.wav", "vo_skyline_detonation.wav",
        "vo_jackpot.wav", "vo_super_jackpot.wav", "vo_headliner_meltdown.wav", "vo_extra_ball.wav",
    ]
    parts = []
    for fn in reel_items:
        parts.append(load_wav(AUDIO_DIR / fn))
        parts.append(gap)
    reel = np.concatenate(parts, axis=0)
    write_wav_16bit(raw_dir / "audition_all_sfx.wav", reel)
    print(f"  Wrote solo audition reel ({len(reel_items)} clips, {len(reel)/SR:.1f}s): audition_all_sfx.wav")

    # Loop-wrap audition reel (2x each rolling loop + 4s musical wrap across each music boundary!)
    lgap = np.zeros((int(0.35 * SR), 2), dtype=np.float64)
    lparts = []
    for fn in ["loop_ball_rolling_01.wav", "loop_ramp_ride_01.wav", "loop_wireform_roll_01.wav"]:
        x = load_wav(AUDIO_DIR / fn)
        lparts += [np.concatenate([x, x]), lgap]
    for fn in ["music_main_loop.wav", "music_multiball.wav", "music_wizard_mode.wav"]:
        x = load_wav(AUDIO_DIR / fn)
        lparts += [np.concatenate([x[-2 * SR :], x[: 2 * SR]]), lgap]
    write_wav_16bit(raw_dir / "audition_loops.wav", np.concatenate(lparts, axis=0))
    print("  Wrote loop-wrap audition reel: audition_loops.wav")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--raw-dir", type=Path, default=DEFAULT_RAW_DIR, help="Directory containing raw studio omni/, lyria/, tts/, and music_backup/ WAVs")
    ap.add_argument("--build-mix", action="store_true")
    args = ap.parse_args()
    build_all(args.raw_dir, build_mix=args.build_mix)


if __name__ == "__main__":
    main()
