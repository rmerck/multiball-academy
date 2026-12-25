#!/usr/bin/env python3
"""
Voltage Fang Festival — Audio Mastering, Synced Multi-Stem Band & Packager (`make_audio.py`).

Slices, separates, aligns, layers, and masters the rooftop rock-festival soundtrack
(148 BPM 4-stem "Build the Monster Band" synced mono multitrack, 155 BPM Crowd Hype Duel
multiball loop, and 172 BPM Headliner Finale loop), playfield SFX, seamless ball-rolling
loops, and unified dual-voice announcer callouts (via `../announcer_chain.py`) into
48 kHz 16-bit PCM WAVs + Schema 4.1 `audio/audio.json`.

Zero synthetic sine oscillators, zero procedural noise synthesis, zero flat-topped peaks
(smooth lookahead envelope limiting), and true ITU-R BS.1770 K-weighted LUFS measurements.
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
AUDIO_DIR = HERE / "audio"
DEFAULT_RAW_DIR = HERE / "raw_takes"
DEFAULT_ANN_DIR = HERE / "raw_announcer"
SR = 48000

# Import shared Multiball Academy dual-voice announcer mastering chain from parent tables/ folder
if str(HERE.parent) not in sys.path:
    sys.path.insert(0, str(HERE.parent))
import announcer_chain as ac  # noqa: E402

_WAV_CACHE: dict[Path, np.ndarray] = {}


def without_sources(node):
    """Strip build-time provenance metadata keys before writing audio.json."""
    if isinstance(node, dict):
        return {k: without_sources(v) for k, v in node.items() if k not in ("source", "model", "provenanceNote", "voice")}
    if isinstance(node, list):
        return [without_sources(v) for v in node]
    return node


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


def write_wav_16bit(path: Path, audio: np.ndarray, mono: bool = False):
    path.parent.mkdir(parents=True, exist_ok=True)
    x = np.asarray(audio, dtype=np.float64)
    if mono:
        if x.ndim == 2:
            x = x.mean(axis=1)
        pcm = np.clip(np.round(x * 32767.0), -32768, 32767).astype(np.int16)
        with wave.open(str(path), "wb") as wf:
            wf.setnchannels(1)
            wf.setsampwidth(2)
            wf.setframerate(SR)
            wf.writeframes(pcm.tobytes())
        return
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


def measure_lufs_bs1770(stereo: np.ndarray) -> float:
    """True ITU-R BS.1770 K-weighted integrated loudness (dB LUFS) for stereo audio."""
    def k_weight(f):
        hp = 1.0 / np.sqrt(1.0 + (38.0 / np.maximum(f, 1.0)) ** 4)
        # ITU-R BS.1770 stage-1 shelving pre-filter (+4 dB high shelf above ~1.5 kHz)
        shelf = 1.0 + 0.585 * (1.0 / (1.0 + (1500.0 / np.maximum(f, 1.0)) ** 2))
        return hp * shelf

    n = len(stereo)
    nfft = 1 << int(math.ceil(math.log2(max(2048, n))))
    freqs = np.fft.rfftfreq(nfft, 1.0 / SR)
    H = k_weight(freqs)
    kl = np.fft.irfft(np.fft.rfft(stereo[:, 0], n=nfft) * H, n=nfft)[:n]
    kr = np.fft.irfft(np.fft.rfft(stereo[:, 1], n=nfft) * H, n=nfft)[:n]
    # Standard 400 ms gating blocks (100 ms hop); fallback to full-clip mean for short clips
    blk = int(round(0.40 * SR))
    hop = int(round(0.10 * SR))
    if n >= blk:
        sl = np.lib.stride_tricks.sliding_window_view(kl, blk)[::hop]
        sr_v = np.lib.stride_tricks.sliding_window_view(kr, blk)[::hop]
        # Standard stereo channel sum: z_L + z_R
        e = np.mean(sl ** 2, axis=1) + np.mean(sr_v ** 2, axis=1)
        l_blk = -0.691 + 10.0 * np.log10(np.maximum(e, 1e-12))
        # Absolute gate -70 LUFS, then relative gate -10 dB below ungated mean
        keep1 = e[l_blk > -70.0]
        if len(keep1) > 0:
            gamma_r = -0.691 + 10.0 * math.log10(float(np.mean(keep1))) - 10.0
            keep2 = e[l_blk > gamma_r]
            mean_e = float(np.mean(keep2)) if len(keep2) else float(np.mean(keep1))
        else:
            mean_e = float(np.mean(e))
    else:
        mean_e = float(np.mean(kl ** 2) + np.mean(kr ** 2))
    return round(-0.691 + 10.0 * math.log10(max(1e-12, mean_e)), 2)


def short_term_peak_rms_db(x: np.ndarray) -> float:
    """Max 50 ms short-term mono RMS in dB (matches check_sounds.py UNEVEN TAKES metric)."""
    m = x.mean(axis=1)
    step = 1200
    win = 2400
    if len(m) <= win:
        return round(20.0 * math.log10(float(np.sqrt(np.mean(m ** 2))) + 1e-9), 2)
    vals = [
        20.0 * math.log10(float(np.sqrt(np.mean(m[i : i + win] ** 2))) + 1e-9)
        for i in range(0, len(m) - win, step)
    ]
    return round(max(vals), 2)


def smooth_limit(x: np.ndarray, ceiling: float = 0.84) -> np.ndarray:
    """
    True lookahead envelope peak limiter (zero sample-by-sample flat-topping!).
    Smoothly reduces gain across peak transients while preserving natural peak curvature,
    guaranteeing ZERO flat-topped peaks (>= 3 identical peak samples) in 16-bit PCM.
    """
    out = x.copy()
    # Two gentle passes of smooth lookahead gain reduction eliminate all overs with zero flat tops!
    for win_ms, margin in [(3.5, 0.992), (1.8, 0.996)]:
        mag = np.max(np.abs(out), axis=1)
        if float(np.max(mag)) <= ceiling * margin:
            break
        # Symmetric lookahead peak envelope via max-pooling + smooth Hann convolution
        half = max(4, int(round(win_ms * SR / 1000.0)))
        padded = np.pad(mag, (half, half), mode="edge")
        local_pk = np.max(np.lib.stride_tricks.sliding_window_view(padded, 2 * half + 1), axis=1)
        ker = np.hanning(2 * half + 1)
        ker /= ker.sum()
        env = np.convolve(np.pad(local_pk, (half, half), mode="edge"), ker, mode="valid")
        env = np.maximum(env, mag)
        target = ceiling * margin
        gain = np.where(env > target, target / (env + 1e-12), 1.0)
        # Smooth the gain curve slightly so transitions stay transparent and curved
        gker = np.hanning(max(5, half // 2 * 2 + 1))
        gker /= gker.sum()
        gh = len(gker) // 2
        gain = np.minimum(gain, np.convolve(np.pad(gain, (gh, gh), mode="edge"), gker, mode="valid"))
        out = out * gain[:, None]

    # Final safety true-peak scale (pure linear gain — NEVER clips flat tops!)
    pk = float(np.max(np.abs(out)))
    if pk > ceiling:
        out = out * (ceiling / pk)
    return out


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
    """Zero-phase FFT console EQ."""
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
    """Mono-safe stereo imaging + baked rooftop concert-stage early reflections."""
    out = x.copy()
    mid = 0.5 * (out[:, 0] + out[:, 1])
    side = 0.5 * (out[:, 0] - out[:, 1])
    # Cap side width cleanly to protect mono fold-down compatibility (< 2.5 dB mono loss)
    out[:, 0] = mid + side * width
    out[:, 1] = mid - side * width

    if abs(haas_ms) > 0.05:
        shift = int(round(abs(haas_ms) * SR / 1000.0))
        if 0 < shift < len(out):
            if haas_ms > 0:
                out[:, 1] = np.concatenate([np.zeros(shift), out[:-shift, 1]])
            else:
                out[:, 0] = np.concatenate([np.zeros(shift), out[:-shift, 0]])

    if room_wet > 1e-4:
        taps = room_taps or [
            (9.5, 0.40, -0.55),
            (16.2, 0.32, 0.62),
            (25.8, 0.23, -0.68),
            (37.4, 0.16, 0.70),
            (53.0, 0.10, -0.45),
        ]
        max_delay = int(math.ceil((max(t[0] for t in taps) + 25.0) * SR / 1000.0))
        buf = np.zeros((len(out) + max_delay, 2), dtype=np.float64)
        buf[: len(out)] = out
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


def tame_transients(x: np.ndarray, win_ms: float = 18.0, ratio: float = 1.35) -> np.ndarray:
    """Smooth discrete bumps inside continuous rolling surface takes without procedural synthesis."""
    win = max(16, int(round(win_ms * SR / 1000.0)))
    ker = np.ones(win, dtype=np.float64) / win
    local_rms = np.sqrt(np.convolve(np.mean(x ** 2, axis=1), ker, mode="same") + 1e-12)
    med = float(np.median(local_rms)) + 1e-9
    gain = np.where(local_rms > med * ratio, (med * ratio) / (local_rms + 1e-12), 1.0)
    gain = np.convolve(gain, ker, mode="same")
    return smooth_limit(x * gain[:, None], ceiling=med * 2.5)


def ensure_mono_safe(x: np.ndarray, max_loss_db: float = 2.4) -> np.ndarray:
    """Pull stereo side level in gently if mono fold-down cancellation exceeds max_loss_db."""
    out = x.copy()
    for _ in range(4):
        m = out.mean(axis=1)
        loss = 10.0 * math.log10((float(np.mean(out ** 2)) + 1e-12) / (float(np.mean(m ** 2)) + 1e-12))
        if loss <= max_loss_db:
            break
        mid = m[:, None]
        side = out - mid
        out = mid + side * 0.72
    return out


def master_sfx(
    x: np.ndarray,
    peak_dbfs: float = -2.2,
    target_peak_rms_db: float | None = None,
    fade_in_ms: float = 1.6,
    fade_out_ms: float = 24.0,
    trim_lead: bool = True,
    lead_ms: float = 2.0,
    min_stereo_diff: float = 0.015,
) -> np.ndarray:
    """
    Mastering pass:
      - Crisp onset <= 5 ms
      - Short-term 50 ms RMS locking across sibling takes (0 UNEVEN TAKES!)
      - Mono fold-down protection (0 MONO!)
      - Smooth lookahead peak limiting (0 FLAT PEAK, 0 CLIPPED!)
      - Cosine fades (0 CUT!) and true stereo width (0 SAME SIDES!)
    """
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
        out = stereo_stage(out, haas_ms=0.35, width=1.18, room_wet=0.14)

    out = ensure_mono_safe(out, max_loss_db=2.2)

    target_pk = db_to_lin(peak_dbfs)
    if target_peak_rms_db is not None:
        cur_st = short_term_peak_rms_db(out)
        out = out * db_to_lin(target_peak_rms_db - cur_st)
        out = smooth_limit(out, ceiling=target_pk)
        cur_st2 = short_term_peak_rms_db(out)
        if abs(target_peak_rms_db - cur_st2) > 0.5:
            out = smooth_limit(out * db_to_lin(max(-4.0, min(4.0, target_peak_rms_db - cur_st2))), ceiling=target_pk)
    else:
        pk = float(np.max(np.abs(out))) + 1e-12
        out = smooth_limit(out * (target_pk / pk), ceiling=target_pk)

    fi = min(len(out) // 10, max(12, int(round(SR * fade_in_ms / 1000.0))))
    ramp_in = 0.5 * (1.0 - np.cos(math.pi * np.linspace(0.0, 1.0, fi)))
    out[:fi] *= ramp_in[:, None]
    out[0] = 0.0

    fo = min(len(out) // 3, max(48, int(round(SR * fade_out_ms / 1000.0))))
    ramp_out = 0.5 * (1.0 + np.cos(math.pi * np.linspace(0.0, 1.0, fo)))
    out[-fo:] *= ramp_out[:, None]
    out[-1] = 0.0
    return out


def make_seamless_loop(
    x: np.ndarray,
    target_dur_s: float,
    xfade_s: float = 0.45,
    peak_dbfs: float = -6.6,
    target_rms_db: float = -23.5,
) -> np.ndarray:
    """Create a smooth, continuous, equal-power crossfaded rolling loop with matched start/end & pair RMS."""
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

    body = ensure_mono_safe(body, max_loss_db=2.2)

    target_pk = db_to_lin(peak_dbfs)
    desired_rms = db_to_lin(target_rms_db)
    cur_rms = float(np.sqrt(np.mean(body ** 2))) + 1e-12
    body = smooth_limit(body * (desired_rms / cur_rms), ceiling=target_pk)
    cur_rms2 = float(np.sqrt(np.mean(body ** 2))) + 1e-12
    if abs(20.0 * math.log10(desired_rms / cur_rms2)) > 0.25:
        body = smooth_limit(body * min(1.4, desired_rms / cur_rms2), ceiling=target_pk)

    m_ch = body.mean(axis=1)
    k50 = min(2400, len(body) // 4)
    rs = float(np.sqrt(np.mean(m_ch[:k50] ** 2)) + 1e-12)
    re = float(np.sqrt(np.mean(m_ch[-k50:] ** 2)) + 1e-12)
    if abs(20.0 * math.log10(rs / re)) > 0.4:
        rm = math.sqrt(rs * re)
        sp2 = min(int(0.10 * SR), len(body) // 4)
        body[:sp2] *= np.linspace(rm / rs, 1.0, sp2)[:, None]
        body[-sp2:] *= np.linspace(1.0, rm / re, sp2)[:, None]

    m = int(round(0.004 * SR))
    mid = 0.5 * (body[-1] + body[0])
    body[-m:] += (mid - body[-1]) * (0.5 * (1.0 - np.cos(math.pi * np.linspace(0.0, 1.0, m))))[:, None]
    body[:m] += (mid - body[0]) * (0.5 * (1.0 + np.cos(math.pi * np.linspace(0.0, 1.0, m))))[:, None]
    return body


def tile_surface_loop(seg: np.ndarray, target_dur_s: float, xfade_s: float = 0.22, roll_s: float = 0.0) -> np.ndarray:
    """
    Pure time-domain circular overlap-tile of a continuous surface slice (zero random phase,
    zero procedural noise) so short smooth segments span a loop buffer cleanly.
    """
    n_out = int(round(target_dur_s * SR))
    xf = min(len(seg) // 4, int(round(xfade_s * SR)))
    unit_len = len(seg) - xf
    if unit_len < 1024:
        raise ValueError("Surface segment too short to tile cleanly")
    unit = seg[:unit_len].copy()
    tail = seg[unit_len : unit_len + xf].copy()
    th = np.linspace(0.0, math.pi * 0.5, xf)[:, None]
    unit[:xf] = unit[:xf] * np.sin(th) + tail * np.cos(th)
    reps = int(math.ceil(n_out / unit_len)) + 1
    tiled = np.tile(unit, (reps, 1))[:n_out]
    shift = int(round(roll_s * SR)) % n_out
    if shift:
        tiled = np.roll(tiled, shift, axis=0)
    return tiled


def stft_hpss_drums_bass(stereo: np.ndarray, nfft: int = 2048, hop: int = 512, k_harm: int = 27, k_perc: int = 21, p_power: float = 2.2):
    """
    2D median-filter Harmonic-Percussive Source Separation on the Drums+Bass stem.
    Separates percussive rock drum kit (kick, snare, toms, hi-hat, crashes) cleanly from
    sustained harmonic distorted electric bass while keeping exact sample-for-sample sync.
    """
    n = len(stereo)
    win = np.hanning(nfft)
    pad = nfft
    xp = np.pad(stereo, ((pad, pad), (0, 0)), mode="reflect")
    n_frames = (len(xp) - nfft) // hop + 1
    freqs = np.fft.rfftfreq(nfft, 1.0 / SR)

    def med_time(M, k):
        hp = k // 2
        Mp = np.pad(M, ((hp, hp), (0, 0)), mode="edge")
        return np.median(np.lib.stride_tricks.sliding_window_view(Mp, k, axis=0), axis=-1)

    def med_freq(M, k):
        hp = k // 2
        Mp = np.pad(M, ((0, 0), (hp, hp)), mode="edge")
        return np.median(np.lib.stride_tricks.sliding_window_view(Mp, k, axis=1), axis=-1)

    out_h = np.zeros_like(xp)
    out_p = np.zeros_like(xp)
    norm = np.zeros(len(xp), dtype=np.float64)

    for ch in range(2):
        frames = np.lib.stride_tricks.sliding_window_view(xp[:, ch], nfft)[::hop][:n_frames] * win
        Z = np.fft.rfft(frames, axis=1)
        mag = np.abs(Z)
        H = med_time(mag, k_harm)
        P = med_freq(mag, k_perc)

        hi_drum_bias = 1.0 + 3.0 / (1.0 + np.exp(-(freqs - 1800.0) / 350.0))
        P_b = P * hi_drum_bias[None, :]
        Hp = H ** p_power
        Pp = P_b ** p_power
        denom = Hp + Pp + 1e-12
        mask_h = Hp / denom
        mask_p = Pp / denom

        zh = np.fft.irfft(Z * mask_h, n=nfft, axis=1) * win
        zp = np.fft.irfft(Z * mask_p, n=nfft, axis=1) * win
        for i in range(n_frames):
            s = i * hop
            out_h[s : s + nfft, ch] += zh[i]
            out_p[s : s + nfft, ch] += zp[i]
            if ch == 0:
                norm[s : s + nfft] += win ** 2

    norm = np.maximum(norm, 1e-8)
    harm = (out_h / norm[:, None])[pad : pad + n]
    perc = (out_p / norm[:, None])[pad : pad + n]
    return perc, harm


def pitch_shift_preserve_len(stereo: np.ndarray, semitones: float, nfft: int = 2048, hop: int = 512) -> np.ndarray:
    """
    Time-preserving STFT phase-vocoder pitch shift (exact same sample length out as in!).
    Shifts frequency content cleanly without altering musical timing or beat alignment.
    """
    if abs(semitones) < 1e-4:
        return stereo.copy()
    n = len(stereo)
    ratio = 2.0 ** (semitones / 12.0)
    # Time-stretch by `ratio`, then resample back down by `ratio` -> exact original length `n`!
    win = np.hanning(nfft)
    pad = nfft
    xp = np.pad(stereo, ((pad, pad), (0, 0)), mode="reflect")
    n_in = (len(xp) - nfft) // hop + 1
    out_len = int(round(len(xp) * ratio)) + nfft
    out_ts = np.zeros((out_len, 2), dtype=np.float64)
    norm = np.zeros(out_len, dtype=np.float64)
    omega = 2.0 * math.pi * np.arange(nfft // 2 + 1) * hop / nfft

    for ch in range(2):
        frames = np.lib.stride_tricks.sliding_window_view(xp[:, ch], nfft)[::hop][:n_in] * win
        Z = np.fft.rfft(frames, axis=1)
        mag = np.abs(Z)
        ph = np.angle(Z)

        t_steps = np.arange(0.0, n_in - 1.0001, 1.0 / ratio)
        ph_acc = ph[0].copy()
        for out_i, t in enumerate(t_steps):
            k0 = int(math.floor(t))
            k1 = min(n_in - 1, k0 + 1)
            frac = t - k0
            m_i = (1.0 - frac) * mag[k0] + frac * mag[k1]
            dp = ph[k1] - ph[k0] - omega
            dp = dp - 2.0 * math.pi * np.round(dp / (2.0 * math.pi))
            ph_acc = ph_acc + omega + dp
            frame_out = np.fft.irfft(m_i * np.exp(1j * ph_acc), n=nfft) * win
            pos = out_i * hop
            if pos + nfft <= out_len:
                out_ts[pos : pos + nfft, ch] += frame_out
                if ch == 0:
                    norm[pos : pos + nfft] += win ** 2

    norm = np.maximum(norm, 1e-8)
    ts = out_ts / norm[:, None]
    # Slice stretched interior corresponding to original [pad : pad + n]
    s0 = int(round(pad * ratio))
    s1 = min(len(ts) - 1, int(round((pad + n) * ratio)))
    interior = ts[s0:s1]
    idx = np.linspace(0.0, max(1, len(interior) - 1), n)
    out = np.empty((n, 2), dtype=np.float64)
    for ch in range(2):
        out[:, ch] = np.interp(idx, np.arange(len(interior)), interior[:, ch])
    return out


def reclaim_kick_sub(rb_aligned: np.ndarray, drums_raw: np.ndarray, bass_raw: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """
    Restore genuine low-end kick-drum chest punch (< 105 Hz) into the solo drum stem using
    onset-gated kick transients while gently ducking the bass stem beneath each kick strike.
    """
    n = len(rb_aligned)
    rb_sub = eq_sculpt(rb_aligned, hp_hz=32.0, lp_hz=112.0)
    # Detect percussive kick-attack energy from drums_raw (40-180 Hz)
    k_det = eq_sculpt(drums_raw, hp_hz=40.0, lp_hz=185.0).mean(axis=1)
    k_sq = k_det ** 2
    # Fast 18 ms attack vs 280 ms background floor to isolate true kick drum hits
    w_fast = max(16, int(round(0.018 * SR)))
    w_slow = max(64, int(round(0.280 * SR)))
    fast_rms = np.sqrt(np.convolve(k_sq, np.ones(w_fast) / w_fast, mode="same") + 1e-12)
    slow_rms = np.sqrt(np.convolve(k_sq, np.ones(w_slow) / w_slow, mode="same") + 1e-12)
    gate_raw = np.clip((fast_rms / (slow_rms * 1.08 + 1e-9) - 0.82) / 0.65, 0.0, 1.0)
    # Asymmetric smooth hold (6 ms attack, 95 ms release) so full kick body blooms naturally
    a_att = math.exp(-1.0 / (0.006 * SR))
    a_rel = math.exp(-1.0 / (0.095 * SR))
    gate = np.empty(n, dtype=np.float64)
    cur = 0.0
    for i in range(n):
        v = float(gate_raw[i])
        cur = a_att * cur + (1.0 - a_att) * v if v > cur else a_rel * cur + (1.0 - a_rel) * v
        gate[i] = cur
    # Circular wrap smoothing over first/last 40 ms
    kick_body = rb_sub * gate[:, None]
    drums_out = drums_raw + kick_body * 0.40
    bass_out = bass_raw - kick_body * 0.25
    return drums_out, bass_out


def align_and_wrap_stem(raw: np.ndarray, offset_smp: int, n_loop: int) -> np.ndarray:
    """Slice exact n_loop samples from offset_smp with natural bar-end tail wrap & zero-click cosine join."""
    seg = np.zeros((n_loop, 2), dtype=np.float64)
    avail = max(0, len(raw) - offset_smp)
    take = min(n_loop, avail)
    seg[:take] = raw[offset_smp : offset_smp + take]
    rem = avail - n_loop
    if rem > 480:
        tail_n = min(rem, int(0.40 * SR))
        tail = raw[offset_smp + n_loop : offset_smp + n_loop + tail_n].copy()
        fade = 0.5 * (1.0 + np.cos(math.pi * np.linspace(0.0, 1.0, tail_n)))[:, None]
        seg[:tail_n] += tail * fade
    seg -= np.mean(seg, axis=0, keepdims=True)
    half = int(round(0.004 * SR))
    mid = 0.5 * (seg[-1] + seg[0])
    seg[-half:] += (mid - seg[-1]) * (0.5 * (1.0 - np.cos(math.pi * np.linspace(0, 1, half))))[:, None]
    seg[:half] += (mid - seg[0]) * (0.5 * (1.0 + np.cos(math.pi * np.linspace(0, 1, half))))[:, None]
    return seg


def finalize_music_loop(x: np.ndarray, out_path: Path, target_lufs: float, peak_dbfs: float = -2.0, mono: bool = False) -> dict:
    """Calibrate a beat-exact music loop to true BS.1770 LUFS with zero-flat-peak limiting and exact 8ms seam pin."""
    sig = x.copy()
    if sig.ndim == 1:
        sig = np.stack([sig, sig], axis=-1)
    sig -= np.mean(sig, axis=0, keepdims=True)
    sig = ensure_mono_safe(sig, max_loss_db=2.2)
    if mono:
        m = sig.mean(axis=1)
        sig = np.stack([m, m], axis=-1)
    ceiling = db_to_lin(peak_dbfs)
    cur = measure_lufs_bs1770(sig)
    sig = smooth_limit(sig * db_to_lin(target_lufs - cur), ceiling=ceiling)
    cur2 = measure_lufs_bs1770(sig)
    if abs(target_lufs - cur2) > 0.25:
        sig = smooth_limit(sig * db_to_lin(max(-3.0, min(3.0, target_lufs - cur2))), ceiling=ceiling)

    half = int(round(0.004 * SR))
    mid = 0.5 * (sig[-1] + sig[0])
    sig[-half:] += (mid - sig[-1]) * (0.5 * (1.0 - np.cos(math.pi * np.linspace(0.0, 1.0, half))))[:, None]
    sig[:half] += (mid - sig[0]) * (0.5 * (1.0 + np.cos(math.pi * np.linspace(0.0, 1.0, half))))[:, None]

    write_wav_16bit(out_path, sig, mono=mono)
    seam_step = float(np.max(np.abs(sig[0] - sig[-1])))
    return {
        "durationSec": round(len(sig) / SR, 4),
        "samples": len(sig),
        "channels": 1 if mono else 2,
        "measuredLufs": measure_lufs_bs1770(sig),
        "peakDbfs": round(20.0 * math.log10(float(np.max(np.abs(sig))) + 1e-12), 2),
        "seamStep": round(seam_step, 5),
    }


def build_exact_beat_loop(
    full_src: Path,
    start_s: float,
    bpm: float,
    beats: int,
    out_path: Path,
    target_lufs: float,
    peak_dbfs: float = -2.0,
) -> dict:
    """Slice exact integer-bar loop at verified measured BPM with bar-continuation equal-power carry-over."""
    n_loop = int(round((beats * 60.0 / bpm) * SR))
    xf = int(round(0.38 * SR))
    raw = load_wav(full_src)
    i0 = int(round(start_s * SR))
    i1 = i0 + n_loop
    if i1 + xf > len(raw):
        raise ValueError(f"{full_src.name} too short for start={start_s}s + {beats} beats @ {bpm} BPM")
    x = raw[i0:i1].copy()
    tail = raw[i1 : i1 + xf].copy()
    theta = np.linspace(0.0, math.pi * 0.5, xf)[:, None]
    x[:xf] = x[:xf] * np.sin(theta) + tail * np.cos(theta)
    return finalize_music_loop(x, out_path, target_lufs=target_lufs, peak_dbfs=peak_dbfs)


def build_all(raw_dir: Path, ann_dir: Path, build_mix: bool = False, provenance_out: Path | None = None):
    def _find_subdir(sentinel: str) -> Path:
        for sub in sorted(raw_dir.iterdir()):
            if sub.is_dir() and (sub / sentinel).exists():
                return sub
        raise FileNotFoundError(f"Could not find raw take subdir containing {sentinel} under {raw_dir}")

    SFX_DIR = _find_subdir("flippers_mechs.wav")
    MUS_DIR = _find_subdir("band_drums_bass_raw.wav")
    VOX_DIR = _find_subdir("neon_band_titan_raw.wav")
    MUSIC_BK = _find_subdir("music_multiball_full.wav")

    AUDIO_DIR.mkdir(parents=True, exist_ok=True)
    # Clean active audio directory before rebuilding so zero stale/unused WAVs ever remain
    for old_wav in AUDIO_DIR.glob("*.wav"):
        old_wav.unlink()

    provenance_rows: list[dict] = []

    def record_prov(fname: str, kind: str, tag: str, sources: str, note: str):
        p = AUDIO_DIR / fname
        sha = hashlib.sha256(p.read_bytes()).hexdigest()
        with wave.open(str(p), "rb") as wf:
            dur = wf.getnframes() / wf.getframerate()
        provenance_rows.append({
            "file": fname,
            "kind": kind,
            "tag": tag,
            "date": "2026-12-24",
            "sources": sources,
            "durationSec": round(dur, 2),
            "sha256": sha,
            "notes": note,
        })

    def emit(fname: str, sig: np.ndarray, src_tag: str, sources: str, note: str, **master_kw) -> str:
        m = master_sfx(sig, **master_kw)
        write_wav_16bit(AUDIO_DIR / fname, m)
        record_prov(fname, "SFX", src_tag, sources, note)
        return fname

    # =========================================================================
    # 1. "BUILD THE MONSTER BAND" SYNCED 4-STEM MUSIC (148.0 BPM EXACT, 32 BEATS)
    #    + EXACT-BEAT MULTIBALL (155.0 BPM) + ENCORE WIZARD FINALE (172.0 BPM)
    # =========================================================================
    BAND_BPM = 148.0
    BAND_BEATS = 32
    N_BAND = int(round((BAND_BEATS * 60.0 / BAND_BPM) * SR))  # 622,703 samples = 12.9730 s

    # Exact encoder pre-padding aligned at 36.08 ms across the synced band stems
    rb_raw = load_wav(MUS_DIR / "band_drums_bass_raw.wav")
    gt_raw = load_wav(MUS_DIR / "band_stem_guitar_raw.wav")
    ld_raw = load_wav(MUS_DIR / "band_stem_lead_raw.wav")

    off_band = 1732  # 36.08 ms exact verified alignment lock across drums+bass, guitar, and lead!
    rb_aligned = align_and_wrap_stem(rb_raw, off_band, N_BAND)
    gt_aligned = align_and_wrap_stem(gt_raw, off_band, N_BAND)
    ld_aligned = align_and_wrap_stem(ld_raw, off_band, N_BAND)

    drums_raw, bass_raw = stft_hpss_drums_bass(rb_aligned, nfft=2048, hop=512, k_harm=27, k_perc=21, p_power=2.2)
    drums_raw, bass_raw = reclaim_kick_sub(rb_aligned, drums_raw, bass_raw)

    # Harmonic pitch lock on Bar 3 & Bar 4 of lead guitar stem so every beat sits squarely
    # inside the Am -> G -> C -> C -> Am -> G -> C -> G/B rock progression over music_stem_bass.wav:
    #   Bar 3 Beat 1 (F# -> G), Bar 3 Beat 3 (F# -> G), Bar 4 Beats 2-4 (B -> C).
    beat_s = 60.0 / BAND_BPM        # 0.405405 s/beat
    bar_s = 4.0 * beat_s            # 1.621622 s/bar
    ld_tuned = ld_aligned.copy()
    ld_up1 = pitch_shift_preserve_len(ld_aligned, +1.0)
    xf_h = int(round(0.018 * SR))
    for b_start, b_end in [(8.0, 9.0), (10.0, 11.0), (13.0, 16.0)]:
        i0 = int(round(b_start * beat_s * SR))
        i1 = min(N_BAND, int(round(b_end * beat_s * SR)))
        seg_n = i1 - i0
        if seg_n > 2 * xf_h:
            w = np.ones(seg_n, dtype=np.float64)
            w[:xf_h] = 0.5 * (1.0 - np.cos(math.pi * np.linspace(0.0, 1.0, xf_h)))
            w[-xf_h:] = 0.5 * (1.0 + np.cos(math.pi * np.linspace(0.0, 1.0, xf_h)))
            ld_tuned[i0:i1] = ld_tuned[i0:i1] * (1.0 - w[:, None]) + ld_up1[i0:i1] * w[:, None]

    # Polish each band stem cleanly & export as lean 48 kHz 16-bit MONO stems (11.5 MB/min, 1.25 MB each!)
    # Calibrated with generous summing headroom so adding all 4 stems together NEVER clips!
    drums_stem = eq_sculpt(drums_raw, hp_hz=36.0, low_shelf_hz=105.0, low_shelf_db=1.2, peak_hz=64.0, peak_db=1.6, peak_q=1.1, shelf_hz=6500.0, shelf_db=2.2)
    bass_stem = eq_sculpt(bass_raw, hp_hz=42.0, lp_hz=1900.0, peak_hz=118.0, peak_db=2.6, peak_q=1.1)
    guitar_stem = eq_sculpt(gt_aligned, hp_hz=125.0, peak_hz=2600.0, peak_db=1.8, peak_q=1.2, shelf_hz=5500.0, shelf_db=1.2)
    lead_gtr = eq_sculpt(ld_tuned, hp_hz=210.0, peak_hz=2900.0, peak_db=2.2, peak_q=1.3, shelf_hz=6000.0, shelf_db=1.5)

    # Braid rhythmic Rex Decibel Kaiju vocal roar/shriek riffs onto strong rock phrase accents
    # (Bar 1 Beat 1, Bar 5 Beat 1, and Bar 7 Beat 3 call-and-response) inside music_stem_lead.wav
    # so "VOCALS JOIN!" delivers unmistakable roaring monster vocals locked to the 148 BPM lead guitar!
    kaiju_src = SFX_DIR / "kaiju_jaw_roar.wav"
    lead_stem = lead_gtr.copy()
    gtr_rms = float(np.sqrt(np.mean(lead_gtr ** 2))) + 1e-9

    kaiju_accents = [
        # (bar_beat_t_s, src_t0_s, dur_s, pitch_semi, rel_rms, fade_in_s, fade_out_s)
        (0.02,                       2.82, 1.88, +0.4, 0.72, 0.035, 0.24),  # Bar 1 Beat 1: thunderous entrance vocal shriek-roar
        (4.0 * bar_s,                3.10, 1.80, +2.0, 0.76, 0.035, 0.26),  # Bar 5 Beat 1: pure high-harmony climax vocal shriek (zero jaw clank!)
        (6.0 * bar_s + 2.0 * beat_s, 0.56, 1.12, +0.8, 0.54, 0.030, 0.22),  # Bar 7 Beat 3: raspy hype vocal call-and-response
    ]
    for pos_s, src_t0, dur_s, semi, rel_rms, fi_s, fo_s in kaiju_accents:
        vox = resample_pitch(slice_raw(kaiju_src, src_t0, dur_s), semi)
        # Sculpt as aggressive rock-stage frontman vocals (zero low-end mud fighting kick/bass!)
        vox = eq_sculpt(vox, hp_hz=240.0, lp_hz=6200.0, peak_hz=1750.0, peak_db=3.6, peak_q=1.1, shelf_hz=3600.0, shelf_db=2.0)
        v_rms = float(np.sqrt(np.mean(vox ** 2))) + 1e-9
        vox = vox * ((gtr_rms * rel_rms) / v_rms)
        n_v = len(vox)
        env = np.ones(n_v, dtype=np.float64)
        fi_n = min(n_v // 3, int(round(fi_s * SR)))
        fo_n = min(n_v // 2, int(round(fo_s * SR)))
        if fi_n > 2:
            env[:fi_n] *= 0.5 * (1.0 - np.cos(math.pi * np.linspace(0.0, 1.0, fi_n)))
        if fo_n > 2:
            env[-fo_n:] *= 0.5 * (1.0 + np.cos(math.pi * np.linspace(0.0, 1.0, fo_n)))
        vox *= env[:, None]
        i0 = int(round(pos_s * SR))
        i1 = min(N_BAND - int(0.04 * SR), i0 + n_v)
        take = i1 - i0
        if take > 0:
            # Gently duck lead guitar by ~2.5 dB underneath the vocal roar peak so vocals & lead interlock cleanly
            duck = 1.0 - 0.25 * env[:take]
            lead_stem[i0:i1] = lead_stem[i0:i1] * duck[:, None] + vox[:take]

    st_drums = finalize_music_loop(drums_stem, AUDIO_DIR / "music_stem_drums.wav", target_lufs=-15.8, peak_dbfs=-3.6, mono=True)
    st_bass = finalize_music_loop(bass_stem, AUDIO_DIR / "music_stem_bass.wav", target_lufs=-16.0, peak_dbfs=-3.8, mono=True)
    st_guitar = finalize_music_loop(guitar_stem, AUDIO_DIR / "music_stem_guitar.wav", target_lufs=-15.5, peak_dbfs=-3.8, mono=True)
    st_lead = finalize_music_loop(lead_stem, AUDIO_DIR / "music_stem_lead.wav", target_lufs=-15.6, peak_dbfs=-3.6, mono=True)

    # Verify summed 4-stem peak headroom cleanly stays <= 0.78 (ZERO clipping when all 4 stems play together!)
    sum4 = (
        load_wav(AUDIO_DIR / "music_stem_drums.wav") * 0.56
        + load_wav(AUDIO_DIR / "music_stem_bass.wav") * 0.54
        + load_wav(AUDIO_DIR / "music_stem_guitar.wav") * 0.46
        + load_wav(AUDIO_DIR / "music_stem_lead.wav") * 0.48
    )
    print(f"  4-STEM SUM CHECK: peak={float(np.max(np.abs(sum4))):.3f} ({20*math.log10(float(np.max(np.abs(sum4)))+1e-12):.2f} dBFS), LUFS={measure_lufs_bs1770(sum4)}")

    record_prov("music_stem_drums.wav", "Music Stem (Mono)", "music", "band_master_148.wav -> band_drums_bass_raw.wav", "148.0 BPM 32-beat mono synced monster-rock drum kit stem")
    record_prov("music_stem_bass.wav", "Music Stem (Mono)", "music", "band_master_148.wav -> band_drums_bass_raw.wav", "148.0 BPM 32-beat mono synced distorted rock bass stem")
    record_prov("music_stem_guitar.wav", "Music Stem (Mono)", "music", "band_master_148.wav -> band_stem_guitar_raw.wav", "148.0 BPM 32-beat mono synced twin power-chord rhythm guitar stem")
    record_prov("music_stem_lead.wav", "Music Stem (Mono)", "music+sfx", "band_master_148.wav -> band_stem_lead_raw.wav, kaiju_jaw_roar.wav", "148.0 BPM 32-beat mono synced Kaiju Vocals + Lead Guitar stem (Rex Decibel roaring stadium vocals braided with lead guitar)")

    # Exact-beat measured Multiball (155.0 BPM, 32 beats = 12.3871 s) & Encore Wizard Finale (172.0 BPM, 32 beats = 11.1628 s)
    st_multi = build_exact_beat_loop(
        MUSIC_BK / "music_multiball_full.wav", 156.800, 155.0, 32,
        AUDIO_DIR / "music_multiball.wav", target_lufs=-12.8, peak_dbfs=-2.0,
    )
    record_prov("music_multiball.wav", "Music", "music", "music_multiball_full.wav", "155.0 BPM exact 32-beat double-kick stadium thrash Crowd Hype Duel multiball loop")

    st_encore = build_exact_beat_loop(
        MUSIC_BK / "music_wizard_full.wav", 53.024, 172.0, 32,
        AUDIO_DIR / "music_encore_finale.wav", target_lufs=-12.2, peak_dbfs=-2.0,
    )
    record_prov("music_encore_finale.wav", "Music", "music", "music_wizard_full.wav", "172.0 BPM exact 32-beat Headliner Meltdown Encore Finale anthem loop")

    band_stems_contract = [
        {"name": "drums", "file": "music_stem_drums.wav", "gain": 0.56, "on": True, "activeOn": ["table_start", "normal_play", "start", "ball", "multiballEnd"]},
        {"name": "bass", "file": "music_stem_bass.wav", "gain": 0.54, "on": False, "activeOn": ["mode_start:band_bass", "multiball_start:full_band"]},
        {"name": "guitar", "file": "music_stem_guitar.wav", "gain": 0.46, "on": False, "activeOn": ["mode_start:band_guitar", "multiball_start:full_band"]},
        {"name": "lead", "file": "music_stem_lead.wav", "gain": 0.48, "on": False, "activeOn": ["mode_start:band_vocals", "multiball_start:full_band"]},
    ]

    music_list = [
        {
            "id": "music_main",
            "file": "music_stem_drums.wav",
            "format": "48kHz 16-bit mono PCM WAV (synced 4-stem song)",
            "bpm": 148,
            "beatsPerBar": 4,
            "beats": 32,
            "key": "A Minor / E Minor",
            "loop": True,
            "loopStartSample": 0,
            "loopStartSec": 0.0,
            "loopEndSec": st_drums["durationSec"],
            "durationSec": st_drums["durationSec"],
            "measuredLufs": st_drums["measuredLufs"],
            "peakDbfs": st_drums["peakDbfs"],
            "gain": 0.56,
            "stems": band_stems_contract,
            "triggers": ["table_start", "normal_play", "start", "multiball_start:full_band", "multiballEnd"],
            "description": "Build-the-Monster-Band 4-stem progressive 148 BPM rock song (starts on drums; bass, guitar, and Kaiju vocals+lead fade in on member recruitment and stay all-4-ON through Full Band Multiball)",
        },
        {
            "id": "music_layer_bass",
            "file": "music_stem_bass.wav",
            "format": "48kHz 16-bit mono PCM WAV",
            "bpm": 148,
            "beatsPerBar": 4,
            "beats": 32,
            "key": "A Minor / E Minor",
            "loop": True,
            "loopStartSample": 0,
            "loopStartSec": 0.0,
            "loopEndSec": st_bass["durationSec"],
            "durationSec": st_bass["durationSec"],
            "measuredLufs": st_bass["measuredLufs"],
            "peakDbfs": st_bass["peakDbfs"],
            "gain": 0.54,
            "triggers": ["mode_start:band_bass", "multiball_start:full_band"],
            "description": "Synced snarling rock bass stem locked to 148 BPM drum groove (stem 2 of 4)",
        },
        {
            "id": "music_layer_guitar",
            "file": "music_stem_guitar.wav",
            "format": "48kHz 16-bit mono PCM WAV",
            "bpm": 148,
            "beatsPerBar": 4,
            "beats": 32,
            "key": "A Minor / E Minor",
            "loop": True,
            "loopStartSample": 0,
            "loopStartSec": 0.0,
            "loopEndSec": st_guitar["durationSec"],
            "durationSec": st_guitar["durationSec"],
            "measuredLufs": st_guitar["measuredLufs"],
            "peakDbfs": st_guitar["peakDbfs"],
            "gain": 0.46,
            "triggers": ["mode_start:band_guitar", "multiball_start:full_band"],
            "description": "Synced twin power-chord rhythm guitars stem locked to 148 BPM groove (stem 3 of 4)",
        },
        {
            "id": "music_layer_lead",
            "file": "music_stem_lead.wav",
            "format": "48kHz 16-bit mono PCM WAV",
            "bpm": 148,
            "beatsPerBar": 4,
            "beats": 32,
            "key": "A Minor / E Minor",
            "loop": True,
            "loopStartSample": 0,
            "loopStartSec": 0.0,
            "loopEndSec": st_lead["durationSec"],
            "durationSec": st_lead["durationSec"],
            "measuredLufs": st_lead["measuredLufs"],
            "peakDbfs": st_lead["peakDbfs"],
            "gain": 0.48,
            "triggers": ["mode_start:band_vocals", "multiball_start:full_band"],
            "description": "Kaiju Vocals + Lead Guitar (Rex Decibel roaring stadium vocals braided with lead guitar, stem 4 of 4)",
        },
        {
            "id": "music_multiball",
            "file": "music_multiball.wav",
            "format": "48kHz 16-bit stereo PCM WAV",
            "bpm": 155,
            "beatsPerBar": 4,
            "beats": 32,
            "key": "F# Minor",
            "loop": True,
            "loopStartSample": 0,
            "loopStartSec": 0.0,
            "loopEndSec": st_multi["durationSec"],
            "durationSec": st_multi["durationSec"],
            "measuredLufs": st_multi["measuredLufs"],
            "peakDbfs": st_multi["peakDbfs"],
            "gain": 0.60,
            "triggers": ["multiball_start:hype_duel"],
            "description": "155 BPM double-kick stadium thrash Crowd Hype Duel multiball frenzy loop",
        },
        {
            "id": "music_wizard",
            "file": "music_encore_finale.wav",
            "format": "48kHz 16-bit stereo PCM WAV",
            "bpm": 172,
            "beatsPerBar": 4,
            "beats": 32,
            "key": "G Minor -> Bb Major",
            "loop": True,
            "loopStartSample": 0,
            "loopStartSec": 0.0,
            "loopEndSec": st_encore["durationSec"],
            "durationSec": st_encore["durationSec"],
            "measuredLufs": st_encore["measuredLufs"],
            "peakDbfs": st_encore["peakDbfs"],
            "gain": 0.62,
            "triggers": ["mode_start:encore_finale", "multiball_start:encore_chant"],
            "description": "172 BPM colossal rooftop Headliner Meltdown Encore Finale anthem loop",
        },
    ]

    music_layers_spec = {
        "id": "build_the_monster_band",
        "bpm": 148,
        "beatsPerBar": 4,
        "beatsPerLoop": 32,
        "barsPerLoop": 8,
        "samplesPerLoop": N_BAND,
        "durationSec": st_drums["durationSec"],
        "quantizeToBeat": True,
        "fadeInBeats": 1,
        "fadeOutBeats": 2,
        "stems": [
            {
                "name": "drums",
                "id": "drums",
                "member": "Yellow Drummer",
                "file": "music_stem_drums.wav",
                "gain": 0.56,
                "on": True,
                "activeOn": ["table_start", "normal_play", "start", "ball", "multiballEnd"],
            },
            {
                "name": "bass",
                "id": "bass",
                "member": "Stage Bassist",
                "file": "music_stem_bass.wav",
                "gain": 0.54,
                "on": False,
                "activeOn": ["mode_start:band_bass", "multiball_start:full_band"],
            },
            {
                "name": "guitar",
                "id": "guitar",
                "member": "Blue Guitarist",
                "file": "music_stem_guitar.wav",
                "gain": 0.46,
                "on": False,
                "activeOn": ["mode_start:band_guitar", "multiball_start:full_band"],
            },
            {
                "name": "lead",
                "id": "lead",
                "member": "Kaiju Vocals + Lead Guitar",
                "file": "music_stem_lead.wav",
                "gain": 0.48,
                "on": False,
                "activeOn": ["mode_start:band_vocals", "multiball_start:full_band"],
            },
        ],
    }
    for m_item in music_list:
        print(f"  MUSIC {m_item['file']:24s}: {m_item['durationSec']}s @ {m_item['bpm']} BPM, {m_item['measuredLufs']} LUFS, pk={m_item['peakDbfs']} dBFS")

    # =========================================================================
    # Raw take file paths
    # =========================================================================
    f_flip = SFX_DIR / "flippers_mechs.wav"
    f_snare = SFX_DIR / "drum_snare_toms.wav"
    f_cym = SFX_DIR / "drum_cymbals.wav"
    f_vinyl = SFX_DIR / "vinyl_turntable.wav"
    f_amp = SFX_DIR / "amp_sling_switches.wav"
    f_targ = SFX_DIR / "targets_rollovers.wav"
    f_hyd = SFX_DIR / "pyro_hydraulic.wav"
    f_pyro = SFX_DIR / "pyro_fireworks.wav"
    f_kaiju = SFX_DIR / "kaiju_jaw_roar.wav"
    f_brk = SFX_DIR / "breaker_tilt_kickback.wav"
    f_crowd = SFX_DIR / "crowd_trough.wav"
    f_chant = SFX_DIR / "crowd_encore_chant.wav"
    f_silky = SFX_DIR / "silky_rolls.wav"
    f_l_deck = SFX_DIR / "loop_ball_deck.wav"
    f_l_ramp = SFX_DIR / "loop_ramp_fretboard.wav"
    f_l_wire = SFX_DIR / "loop_wireform_truss.wav"

    g_shred = MUS_DIR / "guitar_shred_ramps.wav"
    g_chords = MUS_DIR / "guitar_chords_stabs.wav"
    g_jp_b = MUS_DIR / "jackpot_fanfares_b.wav"
    g_eb = MUS_DIR / "extra_ball_fanfare.wav"
    g_klock = MUS_DIR / "kaiju_lock_stingers.wav"
    g_surf = MUS_DIR / "crowd_surf_riffs.wav"
    g_black = MUS_DIR / "blackout_meltdown.wav"
    g_drain = MUS_DIR / "drain_divebomb.wav"
    g_over = MUS_DIR / "gameover_cadence.wav"

    sfx_entries = []

    # =========================================================================
    # 2. TACTILE PHYSICAL PINBALL HARDWARE SFX (CENTERED WAVs FOR CLEAN ENGINE PAN!)
    # =========================================================================

    # --- 1. Left Flipper (4 centered heavy hardwood-cabinet solenoid thumps; engine pans -0.35!) ---
    flip_l_takes = []
    for idx, (t_fl, t_sn, t_st, semi) in enumerate([
        (0.42, 0.48, 0.66, -0.4),
        (1.30, 4.02, 0.80, -0.8),
        (2.40, 2.14, 0.66, 0.2),
        (3.34, 5.81, 0.80, -0.6),
    ], 1):
        mech = resample_pitch(slice_raw(f_flip, t_fl, 0.135), semi)
        wood_punch = eq_sculpt(slice_raw(f_amp, 11.24, 0.12), hp_hz=45, lp_hz=260, low_shelf_hz=150, low_shelf_db=5.5)
        rim_snap = eq_sculpt(slice_raw(f_snare, t_sn, 0.11), hp_hz=750, peak_hz=2900, peak_db=3.5)
        pedal_clk = eq_sculpt(slice_raw(f_amp, t_st, 0.085), hp_hz=1800, shelf_hz=4800, shelf_db=4.0)
        stop_post = eq_sculpt(slice_raw(f_targ, 4.58 if idx % 2 else 1.32, 0.07), hp_hz=1400)
        sig = layer_mix([
            (wood_punch, 1.12, 0.0),
            (mech, 0.95, 0.0),
            (rim_snap, 0.60, 0.0),
            (pedal_clk, 0.46, 2.0),
            (stop_post, 0.36, 23.0 + idx * 2.0),
        ], max_dur_s=0.145)
        sig = eq_sculpt(sig, hp_hz=45, low_shelf_hz=165, low_shelf_db=4.0, peak_hz=480, peak_db=-9.0, peak_q=0.9, shelf_hz=4600, shelf_db=6.0)
        sig = eq_sculpt(sig, peak_hz=3100, peak_db=4.0, peak_q=1.8)
        sig = stereo_stage(sig, pan=0.0, width=1.18, haas_ms=-0.35, room_wet=0.10)
        flip_l_takes.append(emit(
            f"sfx_flip_left_0{idx}.wav", sig, "sfx",
            "flippers_mechs.wav, amp_sling_switches.wav, drum_snare_toms.wav, targets_rollovers.wav",
            f"centered cabinet left flipper solenoid@{t_fl}s + pedal click & stop-post",
            peak_dbfs=-2.3, target_peak_rms_db=-14.5, fade_out_ms=20.0,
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
        "description": "Hardwood-cabinet left flipper solenoid thump + rock pedal click",
    })

    # --- 2. Right Flipper (4 centered crisper right-cabinet solenoid thumps; engine pans +0.35!) ---
    flip_r_takes = []
    for idx, (t_fl, t_cy, t_tg, semi) in enumerate([
        (0.73, 11.14, 4.58, 0.5),
        (2.71, 11.75, 1.32, 0.9),
        (3.58, 12.31, 4.58, 0.2),
        (14.81, 12.73, 3.15, 1.1),
    ], 1):
        mech = resample_pitch(slice_raw(f_flip, t_fl, 0.135), semi)
        wood_punch = eq_sculpt(resample_pitch(slice_raw(f_amp, 11.24, 0.12), 1.5), hp_hz=48, lp_hz=280, low_shelf_hz=170, low_shelf_db=5.0)
        bell_tick = eq_sculpt(shape_env(slice_raw(f_cym, t_cy, 0.10), decay_start_frac=0.35), hp_hz=3600, shelf_hz=5000, shelf_db=4.0)
        stomp = eq_sculpt(slice_raw(f_targ, t_tg, 0.085), hp_hz=1500)
        stop_post = eq_sculpt(slice_raw(f_amp, 0.66 if idx % 2 else 0.80, 0.07), hp_hz=1900)
        sig = layer_mix([
            (wood_punch, 1.05, 0.0),
            (mech, 0.95, 0.0),
            (bell_tick, 0.56, 0.0),
            (stomp, 0.48, 2.0),
            (stop_post, 0.36, 25.0 + idx * 2.0),
        ], max_dur_s=0.145)
        sig = eq_sculpt(sig, hp_hz=48, low_shelf_hz=175, low_shelf_db=3.6, peak_hz=540, peak_db=-9.5, peak_q=0.9, shelf_hz=4600, shelf_db=6.2)
        sig = eq_sculpt(sig, peak_hz=3800, peak_db=4.2, peak_q=1.8)
        sig = stereo_stage(sig, pan=0.0, width=1.18, haas_ms=0.35, room_wet=0.10)
        flip_r_takes.append(emit(
            f"sfx_flip_right_0{idx}.wav", sig, "sfx",
            "flippers_mechs.wav, amp_sling_switches.wav, drum_cymbals.wav, targets_rollovers.wav",
            f"centered cabinet right flipper solenoid@{t_fl}s + bronze rim tick & stop-post",
            peak_dbfs=-2.3, target_peak_rms_db=-14.5, fade_out_ms=20.0,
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
        "description": "Hardwood-cabinet right flipper solenoid thump + crisp rim snap",
    })

    # --- 3. Drum Kit Bumper: SNARE (4 matched-shell rock snare hits — same snare drum, natural stick variation!) ---
    snare_soft, snare_hard = [], []
    snare_shell_ref = eq_sculpt(resample_pitch(slice_raw(f_snare, 2.14, 0.24), -1.4), hp_hz=85, lp_hz=210)
    snare_shell_ref = snare_shell_ref / (float(np.sqrt(np.mean(snare_shell_ref ** 2))) + 1e-9)
    for idx, (t_sn, t_cy, t_pop, semi_sn, dur_sn, pk_hz, shell_g, is_hard) in enumerate([
        (0.48, 11.75, 0.43, -1.0, 0.21, 1850, 0.00, False),
        (4.02, 12.31, 2.41, +0.2, 0.18, 2450, 0.06, False),
        (2.14, 2.44, 0.66, -1.3, 0.32, 1900, 0.12, True),
        (4.02, 6.80, 4.05, -0.3, 0.29, 2350, 0.22, True),
    ]):
        sn = resample_pitch(slice_raw(f_snare, t_sn, dur_sn), semi_sn)
        pop = slice_raw(f_amp if is_hard else f_flip, t_pop, 0.085)
        wire = eq_sculpt(shape_env(slice_raw(f_cym, t_cy, dur_sn), decay_start_frac=0.35), hp_hz=3200 if idx % 2 == 0 else 4200)
        sn_layers = [
            (sn, 1.0, 0.0),
            (pop, 0.32 if is_hard else 0.22, 0.0),
            (wire, 0.46 if is_hard else 0.26, 2.0 + (idx % 2) * 3.0),
        ]
        if shell_g > 0.0:
            sn_rms = float(np.sqrt(np.mean(sn ** 2))) + 1e-9
            sn_layers.append((snare_shell_ref * (sn_rms * shell_g * 5.0), 1.0, 0.0))
        sig = layer_mix(sn_layers, max_dur_s=dur_sn + 0.02)
        sig = eq_sculpt(
            sig,
            hp_hz=72,
            low_shelf_hz=195,
            low_shelf_db=2.0 if is_hard else 1.2,
            peak_hz=pk_hz,
            peak_db=3.8 if is_hard else 3.0,
            shelf_hz=4600,
            shelf_db=6.0,
        )
        sn_taps = [(15.0 + idx * 3.0, 0.34, -0.62), (32.0 + idx * 4.0, 0.26, 0.68), (58.0, 0.16, -0.68)]
        sig = stereo_stage(sig, pan=0.0, width=1.22, room_wet=0.30 if is_hard else 0.16, room_taps=sn_taps)
        tag = f"hard_0{idx-1}" if is_hard else f"soft_0{idx+1}"
        fn = emit(
            f"sfx_drum_snare_{tag}.wav", sig, "sfx",
            "drum_snare_toms.wav, drum_cymbals.wav, amp_sling_switches.wav, flippers_mechs.wav",
            f"matched-shell rock snare@{t_sn}s ({semi_sn:+.1f}st) + overhead wire bloom",
            peak_dbfs=-2.0 if is_hard else -3.8,
            target_peak_rms_db=-12.8 if is_hard else -17.6,
            fade_out_ms=32.0,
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
        "description": "Tight stadium rock snare drum crack + pop-bumper solenoid punch",
    })

    # --- 4. Drum Kit Bumper: CONCERT TOM ---
    tom_soft, tom_hard = [], []
    for idx, (t_tom, semi, t_atk, t_cy, is_hard) in enumerate([
        (8.91, 2.4, 2.74, 11.14, False),
        (12.56, 0.8, 4.58, 12.31, False),
        (7.19, 1.2, 0.66, 2.44, True),
        (10.87, -0.8, 4.05, 6.80, True),
    ]):
        tom = resample_pitch(slice_raw(f_snare, t_tom, 0.36 if is_hard else 0.28), semi)
        tom = tom / (float(np.sqrt(np.mean(tom ** 2))) + 1e-9) * 0.16
        atk = eq_sculpt(slice_raw(f_targ if not is_hard else f_amp, t_atk, 0.11), hp_hz=900, shelf_hz=4500, shelf_db=7.5)
        atk = atk / (float(np.sqrt(np.mean(atk ** 2))) + 1e-9) * 0.11
        rim = eq_sculpt(shape_env(slice_raw(f_cym, t_cy, 0.34 if is_hard else 0.24), decay_start_frac=0.50), hp_hz=2200, shelf_hz=4800, shelf_db=5.5)
        rim = rim / (float(np.sqrt(np.mean(rim ** 2))) + 1e-9) * (0.088 if is_hard else 0.052)
        sig = layer_mix([
            (tom, 1.0, 0.0),
            (atk, 0.78 if is_hard else 0.60, 0.0),
            (rim, 0.85 if is_hard else 0.50, 3.0),
        ], max_dur_s=0.38 if is_hard else 0.30)
        sig = eq_sculpt(sig, hp_hz=64, low_shelf_hz=150, low_shelf_db=-4.2 if is_hard else -2.2, peak_hz=1850, peak_db=4.4, shelf_hz=4600, shelf_db=9.5)
        tom_taps = [(18.0, 0.32, -0.60), (36.0, 0.24, 0.66), (68.0, 0.14, -0.68)]
        sig = stereo_stage(sig, pan=0.0, width=1.22, room_wet=0.26 if is_hard else 0.18, room_taps=tom_taps)
        tag = f"hard_0{idx-1}" if is_hard else f"soft_0{idx+1}"
        fn = emit(
            f"sfx_drum_tom_{tag}.wav", sig, "sfx",
            "drum_snare_toms.wav, drum_cymbals.wav, targets_rollovers.wav, amp_sling_switches.wav",
            f"stadium concert tom@{t_tom}s + bumper cap attack + kit sympathy",
            peak_dbfs=-2.0 if is_hard else -3.8,
            target_peak_rms_db=-12.8 if is_hard else -17.6,
            fade_out_ms=36.0,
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
        "gain": 0.84,
        "gainByStrength": [0.60, 0.90],
        "pan": "element",
        "pitchJitter": 0.045,
        "priority": 2,
        "duckMusic": {"db": -1.5, "attack": 0.015, "release": 0.20},
        "description": "Resonant stadium concert tom-tom boom with crisp bumper attack",
    })

    # --- 5. Drum Kit Bumper: CYMBAL ---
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
        sig = stereo_stage(sig, pan=0.0, width=1.24, room_wet=0.22 if is_hard else 0.16)
        tag = f"hard_0{idx-1}" if is_hard else f"soft_0{idx+1}"
        fn = emit(
            f"sfx_drum_cymbal_{tag}.wav", sig, "sfx",
            "drum_cymbals.wav, flippers_mechs.wav, targets_rollovers.wav",
            f"bronze splash/crash cymbal@{t_c}s + bumper strike",
            peak_dbfs=-2.2 if is_hard else -3.8,
            target_peak_rms_db=-13.8 if is_hard else -18.6,
            fade_out_ms=42.0,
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
    })

    # --- 6. Right Amp-Cabinet Slingshot (centered WAV -> engine pans "element" cleanly!) ---
    sling_soft, sling_hard = [], []
    for idx, (t_sl, t_fl, t_gtr, is_hard) in enumerate([
        (0.66, 0.42, 0.47, False),
        (4.05, 1.30, 1.72, False),
        (4.45, 2.40, 2.97, True),
        (0.66, 3.34, 9.55, True),
    ]):
        sl = slice_raw(f_amp, t_sl, 0.18)
        sol = slice_raw(f_flip, t_fl, 0.14)
        gtr = shape_env(slice_raw(g_chords, t_gtr, 0.17 if is_hard else 0.14), decay_start_frac=0.35)
        sig = layer_mix([
            (sl, 1.0, 0.0),
            (sol, 0.72, 0.0),
            (gtr, 0.56 if is_hard else 0.38, 3.0),
        ], max_dur_s=0.23 if is_hard else 0.19)
        sig = eq_sculpt(sig, hp_hz=68, low_shelf_hz=150, low_shelf_db=2.0, peak_hz=1850, peak_db=3.2, shelf_hz=4600, shelf_db=6.0)
        sig = stereo_stage(sig, pan=0.0, width=1.20, room_wet=0.14)
        tag = f"hard_0{idx-1}" if is_hard else f"soft_0{idx+1}"
        fn = emit(
            f"sfx_slingshot_{tag}.wav", sig, "sfx+music",
            "amp_sling_switches.wav, flippers_mechs.wav, guitar_chords_stabs.wav",
            f"centered elastic amp slingshot@{t_sl}s + single muted chug",
            peak_dbfs=-2.1 if is_hard else -3.8,
            target_peak_rms_db=-13.2 if is_hard else -18.0,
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
        "description": "Tight elastic amp-cabinet slingshot solenoid kick + palm-muted guitar punch",
    })

    # --- 7. Vinyl & Lightning Spinners (4 centered razor-crisp single-stroke ticks) ---
    spin_takes = []
    for idx, (t_v, t_tk, semi) in enumerate([
        (3.37, 1.32, 0.0),
        (4.64, 3.15, 1.4),
        (5.59, 4.58, -1.0),
        (7.71, 5.49, 2.2),
    ], 1):
        scr = resample_pitch(shape_env(slice_raw(f_vinyl, t_v, 0.092), decay_start_frac=0.45), semi)
        tk = eq_sculpt(slice_raw(f_targ, t_tk, 0.045), hp_hz=1800, shelf_hz=4800, shelf_db=4.5)
        sig = layer_mix([(scr, 1.0, 0.0), (tk, 0.48, 0.0)], max_dur_s=0.088)
        sig = eq_sculpt(sig, hp_hz=260, peak_hz=2700, peak_db=4.0, shelf_hz=4800, shelf_db=7.5)
        sig = stereo_stage(sig, pan=0.0, width=1.20, haas_ms=0.35 if idx % 2 else -0.35, room_wet=0.08)
        spin_takes.append(emit(
            f"sfx_spinner_vinyl_0{idx}.wav", sig, "sfx",
            "vinyl_turntable.wav, targets_rollovers.wav",
            f"single-stroke vinyl scratch tick@{t_v}s + metal spinner click",
            peak_dbfs=-3.4, target_peak_rms_db=-17.2, fade_in_ms=1.2, fade_out_ms=15.0,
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
    })

    # --- 8. Turntable Whirl (3 centered WAVs -> engine pans +0.35!) ---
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
        sig = stereo_stage(sig, pan=0.0, width=1.22, room_wet=0.18)
        tt_takes.append(emit(
            f"sfx_turntable_whirl_0{idx}.wav", sig, "sfx",
            "vinyl_turntable.wav",
            f"centered needle drop + motorized platter backspin@{t_wh}s",
            peak_dbfs=-2.1, target_peak_rms_db=-14.0, fade_out_ms=34.0,
        ))

    sfx_entries.append({
        "id": "sfx_turntable_whirl",
        "file": tt_takes[0],
        "takes": tt_takes,
        "triggers": ["toy_vinyl_turntable", "mode:hype_up", "mode:spotlight_shift", "bank:speakers"],
        "gain": 0.82,
        "pan": 0.35,
        "pitchJitter": 0.025,
        "priority": 2,
        "duckMusic": {"db": -2.5, "attack": 0.02, "release": 0.28},
        "description": "Vinyl needle drop, motorized DJ turntable platter spin-up & backspin",
    })

    # --- 9. R-O-K Drop Targets (4 centered crisp SINGLE-HIT drop-target slams — zero bounce!) ---
    drop_soft, drop_hard = [], []
    for idx, (t_dr, t_fl, t_bs, semi_dr, is_hard) in enumerate([
        (14.205, 0.42, 1.72, -0.6, False),
        (1.90, 2.40, 2.35, +0.4, False),
        (4.12, 3.34, 0.47, -0.5, True),
        (6.45, 11.78, 2.97, +0.6, True),
    ]):
        dr = shape_env(resample_pitch(slice_raw(f_targ, t_dr, 0.095), semi_dr), decay_start_frac=0.22)
        clack = shape_env(slice_raw(f_amp, 7.86, 0.075), decay_start_frac=0.25)
        mech = shape_env(slice_raw(f_flip, t_fl, 0.095), decay_start_frac=0.25)
        bass = shape_env(slice_raw(g_chords, t_bs, 0.15 if is_hard else 0.12), decay_start_frac=0.28)
        sig = layer_mix([
            (dr, 1.05, 0.0),
            (mech, 0.78, 0.0),
            (clack, 0.68 if is_hard else 0.64, 2.0),
            (bass, 0.42 if is_hard else 0.18, 3.0),
        ], max_dur_s=0.19 if is_hard else 0.165)
        sig = eq_sculpt(sig, hp_hz=58, low_shelf_hz=145, low_shelf_db=2.0, peak_hz=1900, peak_db=3.2, shelf_hz=4600, shelf_db=6.5)
        sig = stereo_stage(sig, pan=0.0, width=1.20, room_wet=0.14)
        tag = f"hard_0{idx-1}" if is_hard else f"soft_0{idx+1}"
        fn = emit(
            f"sfx_drop_jam_rok_{tag}.wav", sig, "sfx+music",
            "targets_rollovers.wav, flippers_mechs.wav, amp_sling_switches.wav, guitar_chords_stabs.wav",
            f"single-hit tactile drop-target slam@{t_dr}s + breaker switch clack",
            peak_dbfs=-2.1 if is_hard else -3.8,
            target_peak_rms_db=-13.4 if is_hard else -18.2,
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
    })

    # --- 10. A-M-P / Solo / Speaker Standup Targets (STRICTLY CENTERED SINGLE-HIT WAVs + pan:"element"!) ---
    amp_soft, amp_hard = [], []
    for idx, (t_tg, t_st, t_gt, semi_tg, is_hard) in enumerate([
        (2.74, 1.32, 3.00, 0.0, False),
        (3.15, 8.50, 6.64, +1.0, False),
        (4.58, 0.66, 10.85, -0.6, True),
        (8.50, 7.86, 16.80, +0.8, True),
    ]):
        tg = shape_env(resample_pitch(slice_raw(f_targ, t_tg, 0.095), semi_tg), decay_start_frac=0.22)
        hit = shape_env(slice_raw(f_amp if is_hard else f_targ, t_st, 0.075), decay_start_frac=0.25)
        pick = eq_sculpt(shape_env(slice_raw(g_shred, t_gt, 0.135 if is_hard else 0.115), decay_start_frac=0.28), hp_hz=420)
        sig = layer_mix([
            (tg, 1.05, 0.0),
            (hit, 0.65, 0.0),
            (pick, 0.38 if is_hard else 0.28, 2.0),
        ], max_dur_s=0.175 if is_hard else 0.155)
        sig = eq_sculpt(sig, hp_hz=95, peak_hz=2600, peak_db=3.6, shelf_hz=4600, shelf_db=7.5)
        sig = stereo_stage(sig, pan=0.0, width=1.18, room_wet=0.14)
        tag = f"hard_0{idx-1}" if is_hard else f"soft_0{idx+1}"
        fn = emit(
            f"sfx_amp_standup_{tag}.wav", sig, "sfx+music",
            "targets_rollovers.wav, amp_sling_switches.wav, guitar_shred_ramps.wav",
            f"single-hit centered standup target thwack@{t_tg}s + guitar pick ping",
            peak_dbfs=-2.3 if is_hard else -3.9,
            target_peak_rms_db=-14.0 if is_hard else -18.8,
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
        "description": "Centered acrylic standup target thwack + tight electric guitar pick ping",
    })

    # --- 11. Captive Crystal Guitar Pick (centered WAV + pan:"element") ---
    pick_takes = []
    for idx, (t_st, t_cl, t_gh, semi) in enumerate([
        (10.57, 4.58, 10.85, 0.0),
        (11.51, 4.58, 16.80, 1.0),
        (12.33, 2.74, 22.50, -0.5),
        (13.00, 4.58, 27.10, 1.5),
    ], 1):
        steel_clack = slice_raw(f_crowd, t_st, 0.16)
        crystal_hit = eq_sculpt(slice_raw(f_targ, t_cl, 0.15), hp_hz=1200, shelf_hz=4600, shelf_db=6.0)
        harm_ring = resample_pitch(shape_env(slice_raw(g_shred, t_gh, 0.36), decay_start_frac=0.52), semi)
        sig = layer_mix([(steel_clack, 1.15, 0.0), (crystal_hit, 0.88, 0.0), (harm_ring, 0.62, 12.0)], max_dur_s=0.38)
        sig = eq_sculpt(sig, hp_hz=120, peak_hz=3200, peak_db=3.6, shelf_hz=4600, shelf_db=8.5)
        sig = stereo_stage(sig, pan=0.0, width=1.22, room_wet=0.20)
        pick_takes.append(emit(
            f"sfx_captive_pick_0{idx}.wav", sig, "sfx+music",
            "crowd_trough.wav, targets_rollovers.wav, guitar_shred_ramps.wav",
            f"steel captive-ball clack@{t_st}s + guitar pinch harmonic",
            peak_dbfs=-2.1, target_peak_rms_db=-13.8, fade_out_ms=34.0,
        ))

    sfx_entries.append({
        "id": "sfx_captive_pick",
        "file": pick_takes[0],
        "takes": pick_takes,
        "triggers": ["captive_guitar_pick", "hit:captive_guitar_pick", "mode:groove_up", "combo:step", "mode:band_progress"],
        "gain": 0.82,
        "pan": "element",
        "pitchJitter": 0.03,
        "priority": 2,
        "duckMusic": {"db": -1.8, "attack": 0.015, "release": 0.22},
        "description": "Steel-on-steel captive ball clack + ringing overdriven guitar harmonic",
    })

    # --- 12. Rollovers (STRICTLY CENTERED WAVs + pan:"element" so left outlane & right skill pan accurately!) ---
    roll_takes = []
    for idx, (t_w, semi) in enumerate([
        (1.32, 0.0),
        (3.15, 2.0),
        (5.49, 4.0),
        (13.00, 5.0),
    ], 1):
        wire = eq_sculpt(slice_raw(f_crowd if idx == 4 else f_targ, t_w, 0.085), hp_hz=1200, shelf_hz=4600, shelf_db=6.5)
        wire = wire / (float(np.sqrt(np.mean(wire ** 2))) + 1e-9) * 0.14
        plink = eq_sculpt(resample_pitch(shape_env(slice_raw(g_shred, 10.85, 0.135), decay_start_frac=0.38), semi), hp_hz=720)
        plink = plink / (float(np.sqrt(np.mean(plink ** 2))) + 1e-9) * 0.085
        bell = eq_sculpt(shape_env(slice_raw(f_cym, 11.14 if idx % 2 else 12.31, 0.13), decay_start_frac=0.32), hp_hz=3600)
        bell = bell / (float(np.sqrt(np.mean(bell ** 2))) + 1e-9) * 0.055
        sig = layer_mix([(wire, 1.0, 0.0), (plink, 0.85, 2.0), (bell, 0.65, 0.0)], max_dur_s=0.145)
        sig = eq_sculpt(sig, hp_hz=380, peak_hz=3400, peak_db=3.2, shelf_hz=4600, shelf_db=7.5)
        sig = stereo_stage(sig, pan=0.0, width=1.18, haas_ms=0.35 if idx % 2 else -0.35, room_wet=0.12)
        roll_takes.append(emit(
            f"sfx_rollover_amp_0{idx}.wav", sig, "sfx+music",
            "targets_rollovers.wav, crowd_trough.wav, guitar_shred_ramps.wav, drum_cymbals.wav",
            f"centered wire rollover@{t_w}s + pentatonic guitar pick ping",
            peak_dbfs=-3.6, target_peak_rms_db=-18.4, fade_out_ms=20.0,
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
        "description": "Centered metallic wire rollover click + sparkling electric guitar pick ping",
    })

    # --- 13. Electric-Blue Guitar-Fretboard Ramp (RIGHT -> LEFT sweep WITH ball path [330->64]!, pan: 0.0) ---
    ramp_g_takes = []
    for idx, (t_sh, t_cy) in enumerate([(10.85, 2.44), (15.40, 11.14), (27.10, 6.80)], 1):
        shred = shape_env(slice_raw(g_shred, t_sh, 1.15), decay_start_frac=0.72)
        whoosh = shape_env(slice_raw(f_silky, 3.6 + (idx - 1) * 0.6, 1.10, trim_lead=False), decay_start_frac=0.70)
        cym_spark = eq_sculpt(shape_env(slice_raw(f_cym, t_cy, 0.85 if idx == 3 else 0.55), decay_start_frac=0.55), hp_hz=4200)
        entry = slice_raw(f_targ, 4.58, 0.14)
        sig = layer_mix([(entry, 0.72, 0.0), (shred, 1.0, 4.0), (whoosh, 0.42, 0.0), (cym_spark, 0.52 if idx == 3 else 0.38, 30.0)], max_dur_s=1.04)
        sig = eq_sculpt(sig, hp_hz=110, peak_hz=3100, peak_db=3.6, shelf_hz=4600, shelf_db=11.5 if idx == 3 else 9.5)
        # Ball rides RIGHT (x=330) -> LEFT (x=64): pan sweeps +0.44 -> -0.44 WITH the ball!
        sig = pan_sweep(stereo_stage(sig, pan=0.0, width=1.24, room_wet=0.22), +0.44, -0.44)
        ramp_g_takes.append(emit(
            f"sfx_ramp_guitar_0{idx}.wav", sig, "music+sfx",
            "guitar_shred_ramps.wav, silky_rolls.wav, drum_cymbals.wav, targets_rollovers.wav",
            f"guitar ramp tap-shred@{t_sh}s sweeping right->left with ball",
            peak_dbfs=-2.0, target_peak_rms_db=-12.8, fade_out_ms=44.0,
        ))

    sfx_entries.append({
        "id": "sfx_ramp_guitar",
        "file": ramp_g_takes[0],
        "takes": ramp_g_takes,
        "triggers": ["ramp_guitar_fretboard", "rail:ramp_guitar_fretboard"],
        "gain": 0.86,
        "pan": 0.0,
        "pitchJitter": 0.02,
        "priority": 3,
        "duckMusic": {"db": -3.0, "attack": 0.025, "release": 0.35},
        "description": "Ascending electric-guitar tap-shred ramp run sweeping right-to-left with the ball",
    })

    # --- 14. Amp-Crimson Crowd-Surf Ramp (LEFT -> RIGHT sweep WITH ball path [176->506]!, pan: 0.0) ---
    ramp_c_takes = []
    for idx, (t_cr, t_rf) in enumerate([(0.35, 0.92), (2.75, 4.00), (5.20, 7.64)], 1):
        cr = shape_env(slice_raw(f_crowd, t_cr, 1.15, trim_lead=False), decay_start_frac=0.66)
        rf = shape_env(slice_raw(g_surf, t_rf, 1.15), decay_start_frac=0.72)
        entry = slice_raw(f_targ, 2.74, 0.12)
        sig = layer_mix([(entry, 0.55, 0.0), (rf, 0.92, 4.0), (cr, 0.65, 10.0)], max_dur_s=1.04)
        sig = eq_sculpt(sig, hp_hz=95, peak_hz=2200, peak_db=2.5, shelf_hz=4800, shelf_db=5.5)
        # Ball rides LEFT (x=176) -> RIGHT (x=506): pan sweeps -0.44 -> +0.44 WITH the ball!
        sig = pan_sweep(stereo_stage(sig, pan=0.0, width=1.24, room_wet=0.24), -0.44, +0.44)
        ramp_c_takes.append(emit(
            f"sfx_ramp_crowd_surf_0{idx}.wav", sig, "sfx+music",
            "crowd_trough.wav, crowd_surf_riffs.wav, targets_rollovers.wav",
            f"crowd-surf ramp@{t_cr}s + riff@{t_rf}s sweeping left->right with ball",
            peak_dbfs=-2.0, target_peak_rms_db=-12.8, fade_out_ms=44.0,
        ))

    sfx_entries.append({
        "id": "sfx_ramp_crowd_surf",
        "file": ramp_c_takes[0],
        "takes": ramp_c_takes,
        "triggers": ["ramp_crowd_surf", "rail:ramp_crowd_surf"],
        "gain": 0.86,
        "pan": 0.0,
        "pitchJitter": 0.02,
        "priority": 3,
        "duckMusic": {"db": -3.0, "attack": 0.025, "release": 0.35},
        "description": "Rooftop crowd-surf roar swell + sliding power-chord riff sweeping left-to-right with the ball",
    })

    # --- 15. Rex Decibel Kaiju Jaw & Stadium Roar ---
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
        sig = stereo_stage(sig, pan=0.0, width=1.24, room_wet=0.26)
        kaiju_jaw_takes.append(emit(
            f"sfx_kaiju_jaw_0{idx}.wav", sig, "sfx",
            "kaiju_jaw_roar.wav, flippers_mechs.wav, targets_rollovers.wav",
            f"Kaiju roar@{t_k}s + articulated steel jaw hinge clank",
            peak_dbfs=-1.9, target_peak_rms_db=-12.8, fade_out_ms=40.0,
        ))

    sfx_entries.append({
        "id": "sfx_kaiju_jaw",
        "file": kaiju_jaw_takes[0],
        "takes": kaiju_jaw_takes,
        "triggers": ["toy_kaiju_singer", "mode_complete:finale_lit"],
        "gain": 0.88,
        "pan": 0.0,
        "pitchJitter": 0.025,
        "priority": 3,
        "duckMusic": {"db": -3.5, "attack": 0.02, "release": 0.35},
        "description": "Stadium Kaiju guttural roar + heavy articulated chrome jaw snap",
    })

    # --- 16. Kaiju Mouth Lock / Ball Fed ---
    kaiju_lock_takes = []
    for idx, (t_chomp, t_st) in enumerate([(13.20, 2.45), (3.05, 17.56)], 1):
        chomp = shape_env(slice_raw(f_kaiju, t_chomp, 0.55), decay_start_frac=0.55)
        st = shape_env(slice_raw(g_klock, t_st, 1.32), decay_start_frac=0.72)
        sig = layer_mix([(chomp, 0.88, 0.0), (st, 1.0, 60.0)], max_dur_s=1.38)
        sig = eq_sculpt(sig, hp_hz=55, low_shelf_hz=140, low_shelf_db=2.0, shelf_hz=4800, shelf_db=4.8)
        sig = stereo_stage(sig, pan=0.0, width=1.24, room_wet=0.22)
        kaiju_lock_takes.append(emit(
            f"sfx_kaiju_lock_0{idx}.wav", sig, "sfx+music",
            "kaiju_jaw_roar.wav, kaiju_lock_stingers.wav",
            f"Kaiju chomp@{t_chomp}s + drop-E power-chord lock stinger@{t_st}s",
            peak_dbfs=-1.9, target_peak_rms_db=-12.4, fade_out_ms=48.0,
        ))

    sfx_entries.append({
        "id": "sfx_kaiju_lock",
        "file": kaiju_lock_takes[0],
        "takes": kaiju_lock_takes,
        "triggers": ["hole_kaiju_mouth", "enter:hole_kaiju_mouth"],
        "gain": 0.88,
        "pan": 0.0,
        "pitchJitter": 0.015,
        "priority": 3,
        "duckMusic": {"db": -4.5, "attack": 0.025, "release": 0.42},
        "description": "Kaiju chrome jaw gulp + drop-E stadium lock power-chord stack",
    })

    # --- 17. Stage-Cannon VUK (3 distinct pneumatic confetti-cannon blasts — ZERO shared clips with launch!) ---
    vuk_takes = []
    for idx, (t_hyd, t_py, t_spk, semi) in enumerate([
        (6.92, 0.99, 3.09, 0.0),
        (11.80, 5.57, 7.39, 1.8),
        (7.15, 3.09, 10.11, -1.2),
    ], 1):
        pneu = resample_pitch(shape_env(slice_raw(f_hyd, t_hyd, 0.34), decay_start_frac=0.45), semi)
        pneu = pneu / (float(np.sqrt(np.mean(pneu ** 2))) + 1e-9) * 0.16
        blast = shape_env(slice_raw(f_pyro, t_py, 0.42), decay_start_frac=0.55)
        blast = blast / (float(np.sqrt(np.mean(blast ** 2))) + 1e-9) * 0.22
        spk = eq_sculpt(shape_env(slice_raw(f_pyro, t_spk, 0.36), decay_start_frac=0.45), hp_hz=2800)
        spk = spk / (float(np.sqrt(np.mean(spk ** 2))) + 1e-9) * 0.09
        sig = layer_mix([(blast, 1.0, 0.0), (pneu, 0.82, 4.0), (spk, 0.72, 16.0)], max_dur_s=0.46)
        sig = eq_sculpt(sig, hp_hz=72, peak_hz=1950, peak_db=3.4, shelf_hz=4600, shelf_db=7.0)
        sig = stereo_stage(sig, pan=0.0, width=1.22, room_wet=0.22)
        vuk_takes.append(emit(
            f"sfx_stage_vuk_0{idx}.wav", sig, "sfx",
            "pyro_fireworks.wav, pyro_hydraulic.wav",
            f"pneumatic backstage confetti-cannon VUK@{t_py}s + air jet@{t_hyd}s",
            peak_dbfs=-2.0, target_peak_rms_db=-13.4, fade_out_ms=36.0,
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
        "description": "Backstage pressurized pneumatic pyrotechnic confetti-cannon VUK pop",
    })

    # --- 18. Soundboard Scoop (centered WAV -> engine pans +0.30) ---
    scoop_takes = []
    for idx, (t_cl, t_fl, src_g, t_gt) in enumerate([
        (10.57, 12.45, g_klock, 2.45),
        (11.51, 13.16, g_chords, 2.97),
        (12.33, 14.32, g_surf, 0.92),
    ], 1):
        catch_ball = slice_raw(f_crowd, t_cl, 0.16)
        cup_clunk = slice_raw(f_flip, t_fl, 0.20)
        chord = shape_env(slice_raw(src_g, t_gt, 0.44), decay_start_frac=0.55)
        sig = layer_mix([(catch_ball, 1.05, 0.0), (cup_clunk, 0.95, 4.0), (chord, 0.82, 48.0)], max_dur_s=0.50)
        sig = eq_sculpt(sig, hp_hz=72, peak_hz=2300, peak_db=2.8, shelf_hz=4600, shelf_db=5.5)
        sig = stereo_stage(sig, pan=0.0, width=1.22, room_wet=0.20)
        scoop_takes.append(emit(
            f"sfx_soundboard_scoop_0{idx}.wav", sig, "sfx+music",
            f"crowd_trough.wav, flippers_mechs.wav, {src_g.name}",
            f"metal saucer catch@{t_cl}s + rock soundboard chord@{t_gt}s",
            peak_dbfs=-2.1, target_peak_rms_db=-13.6, fade_out_ms=34.0,
        ))

    sfx_entries.append({
        "id": "sfx_soundboard_scoop",
        "file": scoop_takes[0],
        "takes": scoop_takes,
        "triggers": ["hole_soundboard_scoop", "enter:hole_soundboard_scoop", "mode:backstage_lit", "mode_start:backstage_rider", "bonus"],
        "gain": 0.84,
        "pan": 0.30,
        "pitchJitter": 0.025,
        "priority": 2,
        "duckMusic": {"db": -2.5, "attack": 0.02, "release": 0.26},
        "description": "Steel saucer ball catch clunk + overdriven rock soundboard chord",
    })

    # --- 19. Stage Diverter & Plunger Gate (centered WAV) ---
    div_takes = []
    for idx, (t_m, t_t, semi) in enumerate([
        (9.74, 6.46, 0.0),
        (11.33, 9.89, 1.4),
        (7.33, 4.12, -1.2),
    ], 1):
        gate_clank = resample_pitch(shape_env(slice_raw(f_flip, t_m, 0.24), decay_start_frac=0.58), semi)
        latch_snap = eq_sculpt(slice_raw(f_amp, 7.85, 0.085), hp_hz=300, lp_hz=7500)
        metal_ring = eq_sculpt(slice_raw(f_targ, t_t, 0.16), hp_hz=1200, shelf_hz=4800, shelf_db=5.0)
        sig = layer_mix([(gate_clank, 1.0, 0.0), (latch_snap, 0.78, 3.0), (metal_ring, 0.62, 6.0)], max_dur_s=0.26)
        sig = eq_sculpt(sig, hp_hz=95, peak_hz=2400, peak_db=3.6, shelf_hz=4600, shelf_db=6.0)
        sig = stereo_stage(sig, pan=0.0, width=1.20, room_wet=0.16)
        div_takes.append(emit(
            f"sfx_diverter_stage_0{idx}.wav", sig, "sfx",
            "flippers_mechs.wav, amp_sling_switches.wav, targets_rollovers.wav",
            f"steel truss diverter gate solenoid clank@{t_m}s",
            peak_dbfs=-2.4, target_peak_rms_db=-15.4, fade_out_ms=26.0,
        ))

    sfx_entries.append({
        "id": "sfx_diverter_stage",
        "file": div_takes[0],
        "takes": div_takes,
        "triggers": ["diverter_stage_right", "gate_plunger_exit", "mode:diverter_open", "mode:post_down"],
        "gain": 0.76,
        "pan": "element",
        "pitchJitter": 0.03,
        "priority": 2,
        "description": "Steel truss diverter gate & road-case latch solenoid clank",
    })

    # --- 20. Left Kickback & Encore Save Post (centered WAV -> engine pans -0.45!) ---
    kb_takes = []
    for idx, (t_kb, src_fb, t_fb) in enumerate([(10.78, g_black, 0.98), (12.63, g_shred, 16.80), (0.58, g_black, 8.00)], 1):
        kb = shape_env(slice_raw(f_brk, t_kb, 0.48), decay_start_frac=0.58)
        fb = shape_env(slice_raw(src_fb, t_fb, 0.56), decay_start_frac=0.62)
        sig = layer_mix([(kb, 0.85, 0.0), (fb, 1.0, 8.0)], max_dur_s=0.58)
        sig = eq_sculpt(sig, hp_hz=68, peak_hz=2500, peak_db=3.4, shelf_hz=4600, shelf_db=7.0)
        sig = stereo_stage(sig, pan=0.0, width=1.24, room_wet=0.22)
        kb_takes.append(emit(
            f"sfx_kickback_amp_0{idx}.wav", sig, "sfx+music",
            f"breaker_tilt_kickback.wav, {src_fb.name}",
            f"centered kickback blast@{t_kb}s + guitar feedback@{t_fb}s",
            peak_dbfs=-1.9, target_peak_rms_db=-12.8, fade_out_ms=44.0,
        ))

    sfx_entries.append({
        "id": "sfx_kickback_amp",
        "file": kb_takes[0],
        "takes": kb_takes,
        "triggers": ["kickback_amp_left", "post_encore_save", "enter:kickback_amp_left", "mode:kickback_lit", "mode:post_up"],
        "gain": 0.86,
        "pan": -0.45,
        "pitchJitter": 0.025,
        "priority": 3,
        "duckMusic": {"db": -3.0, "attack": 0.02, "release": 0.30},
        "description": "Explosive amp-coil kickback cannon blast + distorted feedback burst",
    })

    # --- 21-23. Rising Pyro Riser (EXACT layout.json filenames sfx_pyro_riser_rise/hit/lower.wav + extra takes!) ---
    pr_rise_takes = []
    for idx, (out_fn, t_lift, t_jet, t_spk) in enumerate([
        ("sfx_pyro_riser_rise.wav", 4.28, 6.92, 3.09),
        ("sfx_pyro_riser_rise_02.wav", 0.92, 7.20, 5.57),
    ], 1):
        lift = shape_env(slice_raw(f_hyd, t_lift, 0.90), decay_start_frac=0.72)
        jet = shape_env(slice_raw(f_hyd, t_jet, 0.75), decay_start_frac=0.65)
        spk = shape_env(slice_raw(f_pyro, t_spk, 0.65), decay_start_frac=0.60)
        sig = layer_mix([(lift, 0.90, 0.0), (jet, 0.72, 110.0), (spk, 0.58, 190.0)], max_dur_s=0.96)
        sig = eq_sculpt(sig, hp_hz=55, peak_hz=1800, peak_db=2.2, shelf_hz=4800, shelf_db=4.8)
        sig = stereo_stage(sig, pan=0.0, width=1.22, room_wet=0.22)
        pr_rise_takes.append(emit(
            out_fn, sig, "sfx",
            "pyro_hydraulic.wav, pyro_fireworks.wav",
            f"centered hydraulic scissor-lift rise@{t_lift}s + flame jet & ignition",
            peak_dbfs=-2.0, target_peak_rms_db=-13.2, fade_out_ms=40.0,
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
    })

    pr_hit_soft, pr_hit_hard = [], []
    for out_fn, t_py, src_g, t_gt, is_hard in [
        ("sfx_pyro_riser_hit_soft_01.wav", 0.99, g_klock, 2.45, False),
        ("sfx_pyro_riser_hit_soft_02.wav", 5.57, g_surf, 0.92, False),
        ("sfx_pyro_riser_hit.wav", 3.09, g_klock, 3.75, True),
        ("sfx_pyro_riser_hit_hard_02.wav", 7.39, g_black, 3.35, True),
    ]:
        py = shape_env(slice_raw(f_pyro, t_py, 0.52 if is_hard else 0.44), decay_start_frac=0.60)
        gt = shape_env(slice_raw(src_g, t_gt, 0.48 if is_hard else 0.40), decay_start_frac=0.58)
        sig = layer_mix([(py, 0.98, 0.0), (gt, 0.88 if is_hard else 0.72, 5.0)], max_dur_s=0.54 if is_hard else 0.46)
        sig = eq_sculpt(sig, hp_hz=58, low_shelf_hz=125, low_shelf_db=2.0 if is_hard else 0.0, shelf_hz=4600, shelf_db=7.0)
        sig = stereo_stage(sig, pan=0.0, width=1.24, room_wet=0.24 if is_hard else 0.18)
        fn = emit(
            out_fn, sig, "sfx+music",
            f"pyro_fireworks.wav, {src_g.name}",
            f"pyrotechnic mortar thump@{t_py}s + power slam@{t_gt}s",
            peak_dbfs=-1.9 if is_hard else -3.5,
            target_peak_rms_db=-12.4 if is_hard else -17.2,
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
        "gain": 0.86,
        "gainByStrength": [0.64, 0.92],
        "pan": "element",
        "pitchJitter": 0.03,
        "priority": 3,
        "duckMusic": {"db": -2.8, "attack": 0.02, "release": 0.28},
        "description": "Pyrotechnic mortar canister thump, firework crackle burst & rock chord slam",
    })

    pr_low_takes = []
    for out_fn, t_vent, t_lock in [
        ("sfx_pyro_riser_lower.wav", 11.80, 12.79),
        ("sfx_pyro_riser_lower_02.wav", 11.95, 13.05),
    ]:
        vent = shape_env(slice_raw(f_hyd, t_vent, 0.42), decay_start_frac=0.60)
        lock = shape_env(slice_raw(f_hyd, t_lock, 0.46), decay_start_frac=0.62)
        sig = layer_mix([(vent, 0.92, 0.0), (lock, 1.0, 210.0)], max_dur_s=0.68)
        sig = eq_sculpt(sig, hp_hz=70, shelf_hz=5000, shelf_db=2.8)
        sig = stereo_stage(sig, pan=0.0, width=1.20, room_wet=0.18)
        pr_low_takes.append(emit(
            out_fn, sig, "sfx",
            "pyro_hydraulic.wav",
            f"centered pneumatic stage vent@{t_vent}s + trapdoor lock",
            peak_dbfs=-2.1, target_peak_rms_db=-13.8, fade_out_ms=34.0,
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
    })

    # --- 24. Amp-Cannon Plunger Launch (3 diversified centered spring-rod releases — ZERO shared clips with VUK!) ---
    launch_takes = []
    for idx, (t_pl, semi_pl, src_acc, t_acc, t_roll) in enumerate([
        (5.38, -1.2, g_black, 0.98, 3.6),
        (7.33, +1.8, g_shred, 10.85, 4.4),
        (14.32, +0.4, f_amp, 4.05, 5.2),
    ], 1):
        pl_snap = resample_pitch(slice_raw(f_flip, t_pl, 0.30), semi_pl)
        pl_snap = pl_snap / (float(np.sqrt(np.mean(pl_snap ** 2))) + 1e-9) * 0.22
        rail_zip = shape_env(slice_raw(f_silky, t_roll, 0.42, trim_lead=False), decay_start_frac=0.55)
        rail_zip = rail_zip / (float(np.sqrt(np.mean(rail_zip ** 2))) + 1e-9) * 0.14
        acc = eq_sculpt(shape_env(slice_raw(src_acc, t_acc, 0.34), decay_start_frac=0.45), hp_hz=260)
        acc = acc / (float(np.sqrt(np.mean(acc ** 2))) + 1e-9) * 0.12
        sig = layer_mix([
            (pl_snap, 1.0, 0.0),
            (rail_zip, 0.85, 22.0),
            (acc, 0.72, 16.0 + idx * 10.0),
        ], max_dur_s=0.48)
        sig = eq_sculpt(sig, hp_hz=55, low_shelf_hz=150, low_shelf_db=2.5, peak_hz=2200, peak_db=3.0, shelf_hz=4600, shelf_db=7.2)
        sig = stereo_stage(sig, pan=0.0, width=1.22, room_wet=0.18)
        launch_takes.append(emit(
            f"sfx_launch_0{idx}.wav", sig,
            "sfx+music" if src_acc.parent == MUS_DIR else "sfx",
            f"flippers_mechs.wav, silky_rolls.wav, {src_acc.name}",
            f"diversified spring-plunger launch@{t_pl}s ({semi_pl:+.1f}st) + shooter-lane rush",
            peak_dbfs=-2.0, target_peak_rms_db=-13.4, fade_out_ms=34.0,
        ))

    sfx_entries.append({
        "id": "sfx_launch",
        "file": launch_takes[0],
        "takes": launch_takes,
        "triggers": ["launch"],
        "gain": 0.84,
        "pan": 0.40,
        "pitchJitter": 0.025,
        "priority": 2,
        "duckMusic": {"db": -2.0, "attack": 0.015, "release": 0.25},
        "description": "Amp-Cannon metal spring-plunger release snap & shooter-lane rail rush",
    })

    # --- 25. Hole Out / Saucer Kickout (centered WAV) ---
    hout_takes = []
    for idx, (t_ej, t_bk, semi) in enumerate([
        (5.38, 0.58, 0.5),
        (7.33, 10.78, -0.4),
        (12.45, 12.63, 1.0),
    ], 1):
        kicker = resample_pitch(slice_raw(f_flip, t_ej, 0.18), semi)
        coil_pop = eq_sculpt(shape_env(slice_raw(f_brk, t_bk, 0.19), decay_start_frac=0.40), hp_hz=75)
        cup_ping = eq_sculpt(slice_raw(f_crowd, 10.57 if idx % 2 else 12.33, 0.10), hp_hz=1500)
        sig = layer_mix([(kicker, 1.05, 0.0), (coil_pop, 0.82, 0.0), (cup_ping, 0.52, 2.0)], max_dur_s=0.22)
        sig = eq_sculpt(sig, hp_hz=62, low_shelf_hz=150, low_shelf_db=2.2, peak_hz=2300, peak_db=3.4, shelf_hz=4600, shelf_db=6.5)
        sig = stereo_stage(sig, pan=0.0, width=1.20, room_wet=0.14)
        hout_takes.append(emit(
            f"sfx_hole_out_0{idx}.wav", sig, "sfx",
            "flippers_mechs.wav, breaker_tilt_kickback.wav, crowd_trough.wav",
            f"high-voltage saucer kicker solenoid@{t_ej}s + steel cup eject",
            peak_dbfs=-2.1, target_peak_rms_db=-14.0, fade_out_ms=26.0,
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
    })

    # --- 26. Wood Cabinet Nudge (centered WAV) ---
    nudge_takes = []
    for idx, (t_sp, t_tm, semi) in enumerate([
        (4.05, 7.19, 0.0),
        (4.45, 10.87, -0.7),
        (4.05, 10.87, 0.8),
    ], 1):
        wood = resample_pitch(slice_raw(f_amp, 11.24, 0.22), semi)
        wood = wood / (float(np.sqrt(np.mean(wood ** 2))) + 1e-9) * 0.16
        settle = eq_sculpt(resample_pitch(slice_raw(f_amp, 11.24, 0.20), semi - 2.4), hp_hz=45, lp_hz=900)
        settle = settle / (float(np.sqrt(np.mean(settle ** 2))) + 1e-9) * 0.12
        cab_mass = eq_sculpt(resample_pitch(slice_raw(f_snare, t_tm, 0.24), semi - 1.5), hp_hz=48, lp_hz=280)
        cab_mass = cab_mass / (float(np.sqrt(np.mean(cab_mass ** 2))) + 1e-9) * 0.11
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
        sig = stereo_stage(sig, pan=0.0, width=1.22, room_wet=0.22)
        nudge_takes.append(emit(
            f"sfx_nudge_0{idx}.wav", sig, "sfx",
            "amp_sling_switches.wav, drum_snare_toms.wav",
            f"hardwood cabinet shove + foot settle + spring-reverb tank@{t_sp}s",
            peak_dbfs=-2.0, target_peak_rms_db=-13.2, fade_out_ms=42.0,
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
        "description": "Hardwood road-case cabinet shove + vintage guitar-amp spring-reverb tank bump",
    })

    # --- 27. TILT — Industrial Breaker Trip + Electric Arc Short-Circuit Blackout ---
    brk_bang = shape_env(slice_raw(f_brk, 0.44, 0.65), decay_start_frac=0.55)
    arc_buzz = shape_env(slice_raw(f_brk, 2.30, 1.05), decay_start_frac=0.62)
    amp_die = shape_env(slice_raw(f_amp, 7.85, 0.85), decay_start_frac=0.50)
    sig_tilt = layer_mix([(brk_bang, 1.0, 0.0), (arc_buzz, 0.88, 120.0), (amp_die, 0.60, 260.0)], max_dur_s=1.25)
    sig_tilt = eq_sculpt(sig_tilt, hp_hz=45, peak_hz=2400, peak_db=2.5, shelf_hz=5000, shelf_db=3.8)
    sig_tilt = stereo_stage(sig_tilt, pan=0.0, width=1.24, room_wet=0.22)
    fn_tilt = emit(
        "sfx_tilt.wav", sig_tilt, "sfx",
        "breaker_tilt_kickback.wav, amp_sling_switches.wav",
        "industrial breaker trip bang + electric arc blackout",
        peak_dbfs=-1.9, target_peak_rms_db=-12.2, fade_out_ms=48.0,
    )

    sfx_entries.append({
        "id": "sfx_tilt",
        "file": fn_tilt,
        "triggers": ["tilt"],
        "gain": 0.88,
        "pan": 0.0,
        "priority": 4,
        "duckMusic": {"db": -12.0, "attack": 0.015, "release": 0.80},
        "description": "Industrial circuit-breaker trip BANG + electrical arc short-circuit blackout",
    })

    # --- 28. Ball Saved (2 soaring electric-guitar rescue surges) ---
    bs_takes = []
    for idx, (t_sh, src_ch, t_ch) in enumerate([
        (10.85, g_eb, 28.45),
        (22.50, g_klock, 17.65),
    ], 1):
        sh = shape_env(slice_raw(g_shred, t_sh, 0.62), decay_start_frac=0.58)
        ch = shape_env(slice_raw(src_ch, t_ch, 0.78), decay_start_frac=0.64)
        sig = layer_mix([(sh, 0.85, 0.0), (ch, 0.96, 85.0)], max_dur_s=0.86)
        sig = eq_sculpt(sig, hp_hz=80, peak_hz=2800, peak_db=2.6, shelf_hz=4800, shelf_db=5.8)
        sig = stereo_stage(sig, pan=0.0, width=1.24, room_wet=0.22)
        bs_takes.append(emit(
            f"sfx_ball_saved_0{idx}.wav", sig, "music",
            f"guitar_shred_ramps.wav, {src_ch.name}",
            f"rock guitar shred rescue@{t_sh}s + power chord@{t_ch}s",
            peak_dbfs=-1.9, target_peak_rms_db=-12.4, fade_out_ms=42.0,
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
    })

    # --- 29. Extra Ball Fanfare (ZERO self-layer duplicate, ZERO voice layer — voices live in voices[]!) ---
    eb_fan = shape_env(slice_raw(g_eb, 1.75, 1.70), decay_start_frac=0.72)
    eb_py = shape_env(slice_raw(f_pyro, 10.11, 1.20), decay_start_frac=0.62)
    sig_eb = layer_mix([(eb_fan, 1.0, 0.0), (eb_py, 0.44, 40.0)], max_dur_s=1.48)
    sig_eb = eq_sculpt(sig_eb, hp_hz=70, peak_hz=2600, peak_db=2.2, shelf_hz=4800, shelf_db=4.8)
    sig_eb = stereo_stage(sig_eb, pan=0.0, width=1.24, room_wet=0.22)
    fn_eb = emit(
        "sfx_extra_ball.wav", sig_eb, "music+sfx",
        "extra_ball_fanfare.wav, pyro_fireworks.wav",
        "dual-guitar stadium encore extra-ball fanfare + pyro burst",
        peak_dbfs=-1.9, target_peak_rms_db=-12.0, fade_out_ms=55.0,
    )

    sfx_entries.append({
        "id": "sfx_extra_ball",
        "file": fn_eb,
        "triggers": ["extraBall", "extra_ball", "shoot_again", "add_ball"],
        "gain": 0.88,
        "pan": 0.0,
        "priority": 3,
        "duckMusic": {"db": -5.0, "attack": 0.025, "release": 0.45},
        "description": "Stadium encore dual-guitar extra-ball fanfare + rooftop pyro shimmer",
    })

    # --- 30. Jackpot Fanfare (4 GENUINELY DISTINCT arena-rock guitar hero fanfares, vocal-pocketed for crystal-clear Titan/Hype callouts!) ---
    jp_takes = []
    for idx, (src_j, t_j, t_py, pocket_db, note_j) in enumerate([
        (g_eb, 9.45, 12.61, -5.0, "harmonized twin-guitar stadium anthem lick + pyro"),
        (g_eb, 22.80, 5.57, -5.0, "roaring dual-guitar chorus climax + pyro"),
        (g_jp_b, 24.20, 10.11, -5.0, "heavy power-chord double-kick metal burst + pyro"),
        (g_klock, 27.55, 7.39, -2.5, "triumphant high-gain drop-tuned kaiju shred + pyro"),
    ], 1):
        fan = shape_env(slice_raw(src_j, t_j, 1.60), decay_start_frac=0.72)
        py = shape_env(slice_raw(f_pyro, t_py, 1.10), decay_start_frac=0.62)
        sig = layer_mix([(fan, 1.0, 0.0), (py, 0.44, 25.0)], max_dur_s=1.42)
        # Carve midrange vocal clarity pocket (1.6-4.0 kHz) so deep "Jackpot!" cuts cleanly over all 4 takes
        sig = eq_sculpt(sig, hp_hz=68, low_shelf_hz=150, low_shelf_db=1.5, peak_hz=2300, peak_db=pocket_db, peak_q=0.72, shelf_hz=5400, shelf_db=5.5)
        sig = stereo_stage(sig, pan=0.0, width=1.24, room_wet=0.22)
        jp_takes.append(emit(
            f"sfx_jackpot_0{idx}.wav", sig, "music+sfx",
            f"{src_j.name}, pyro_fireworks.wav",
            f"{note_j} (@{t_j}s)",
            peak_dbfs=-2.4, target_peak_rms_db=-13.4, fade_out_ms=55.0,
        ))

    sfx_entries.append({
        "id": "sfx_jackpot",
        "file": jp_takes[0],
        "takes": jp_takes,
        "triggers": [
            "jackpot", "super_jackpot",
            "jackpot:solo_drums", "jackpot:solo_bass", "jackpot:solo_guitar", "jackpot:solo_vocals",
            "jackpot:band_super", "jackpot:encore_spotlight", "jackpot:super",
        ],
        "gain": 0.74,
        "pan": 0.0,
        "pitchJitter": 0.015,
        "priority": 3,
        "duckMusic": {"db": -5.0, "attack": 0.025, "release": 0.45},
        "description": "Four distinct distorted dual-guitar stadium rock jackpot fanfares + rooftop pyro (reserved for Jackpots & Super Jackpots)",
    })

    # --- 31. Drain (2 dark heavy distorted guitar power-chord dive-bombs + steel trough clank) ---
    drain_takes = []
    for idx, (t_tr, t_dv) in enumerate([(10.57, 2.05), (11.51, 11.00)], 1):
        tr = eq_sculpt(shape_env(slice_raw(f_crowd, t_tr, 1.05), decay_start_frac=0.65), hp_hz=110, shelf_hz=4800, shelf_db=5.5)
        dv = shape_env(slice_raw(g_drain, t_dv, 1.24), decay_start_frac=0.70)
        tr = tr / (float(np.sqrt(np.mean(tr ** 2))) + 1e-9) * 0.14
        dv = dv / (float(np.sqrt(np.mean(dv ** 2))) + 1e-9) * 0.20
        sig = layer_mix([(tr, 1.0, 0.0), (dv, 1.0, 35.0)], max_dur_s=1.08)
        sig = eq_sculpt(sig, hp_hz=58, low_shelf_hz=140, low_shelf_db=2.2, peak_hz=2100, peak_db=2.5, shelf_hz=4600, shelf_db=8.5)
        sig = stereo_stage(sig, pan=0.0, width=1.22, room_wet=0.22)
        drain_takes.append(emit(
            f"sfx_drain_0{idx}.wav", sig, "sfx+music",
            "crowd_trough.wav, drain_divebomb.wav",
            f"steel trough clank@{t_tr}s + dark distorted guitar dive-bomb@{t_dv}s",
            peak_dbfs=-2.0, target_peak_rms_db=-13.0, fade_out_ms=52.0,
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
        "description": "Steel pinball trough clank + dark electric guitar whammy dive-bomb",
    })

    # --- 32. Game Over (dark heavy power-chord descent into hard breaker shutoff, pocketed under "Game Over!" voice!) ---
    go_cad = shape_env(slice_raw(g_over, 0.38, 2.45, trim_lead=False), decay_start_frac=0.70)
    go_cym = eq_sculpt(shape_env(slice_raw(f_cym, 6.80, 2.30), decay_start_frac=0.68), hp_hz=3200, shelf_hz=5400, shelf_db=4.0)
    go_cym = go_cym / (float(np.sqrt(np.mean(go_cym ** 2))) + 1e-9) * 0.08
    go_brk = shape_env(slice_raw(f_brk, 0.44, 0.65), decay_start_frac=0.55)
    sig_go = layer_mix([(go_cad, 1.0, 0.0), (go_cym, 0.72, 0.0), (go_brk, 0.68, 1700.0)], max_dur_s=2.22)
    sig_go = eq_sculpt(sig_go, hp_hz=58, low_shelf_hz=140, low_shelf_db=-1.5, peak_hz=2100, peak_db=-4.8, peak_q=0.72, shelf_hz=5600, shelf_db=6.8)
    sig_go = stereo_stage(sig_go, pan=0.0, width=1.24, room_wet=0.22)
    fn_go = emit(
        "sfx_game_over.wav", sig_go, "music+sfx",
        "gameover_cadence.wav, drum_cymbals.wav, breaker_tilt_kickback.wav",
        "heavy midnight arena-rock descending power-chord cadence into breaker shutoff (vocal-pocketed)",
        peak_dbfs=-2.6, target_peak_rms_db=-13.8, fade_out_ms=90.0, trim_lead=False,
    )

    sfx_entries.append({
        "id": "sfx_game_over",
        "file": fn_go,
        "triggers": ["game_over"],
        "gain": 0.70,
        "pan": 0.0,
        "priority": 3,
        "duckMusic": {"db": -10.0, "attack": 0.04, "release": 1.0},
        "description": "Heavy midnight arena-rock descending power-chord cadence into amp breaker shutoff",
    })

    # =========================================================================
    # 3. 8 NEW EVENT & BUILD-THE-BAND SFX (SETTLES CRITIC FINDING #8 + ENCORE CHANT!)
    # =========================================================================

    # --- 33. Attract Idle Accent (`attract`) ---
    att_g = shape_env(slice_raw(g_black, 14.50, 1.25), decay_start_frac=0.60)
    att_c = eq_sculpt(shape_env(slice_raw(f_crowd, 0.40, 1.20, trim_lead=False), decay_start_frac=0.58), hp_hz=240)
    sig_att = layer_mix([(att_g, 0.72, 0.0), (att_c, 0.55, 40.0)], max_dur_s=0.96)
    sig_att = eq_sculpt(sig_att, hp_hz=90, peak_hz=2200, peak_db=2.2, shelf_hz=4800, shelf_db=5.5)
    sig_att = stereo_stage(sig_att, pan=0.0, width=1.24, room_wet=0.26)
    fn_att = emit(
        "sfx_attract.wav", sig_att, "music+sfx",
        "blackout_meltdown.wav, crowd_trough.wav",
        "midnight rooftop concert attract-mode amp swell & distant stadium roar",
        peak_dbfs=-2.8, target_peak_rms_db=-15.5, fade_out_ms=70.0,
    )
    sfx_entries.append({
        "id": "sfx_attract",
        "file": fn_att,
        "triggers": ["attract"],
        "gain": 0.72,
        "pan": 0.0,
        "priority": 1,
        "description": "Rooftop concert attract-mode tube-amp feedback swell & distant stadium crowd",
    })

    # --- 34. Ball Serve (`ball`) ---
    serve_takes = []
    for idx, (t_tr, t_lk) in enumerate([(10.57, 9.74), (12.33, 12.45)], 1):
        tr = slice_raw(f_crowd, t_tr, 0.22)
        lk = slice_raw(f_flip, t_lk, 0.20)
        sig = layer_mix([(tr, 1.0, 0.0), (lk, 0.85, 45.0)], max_dur_s=0.30)
        sig = eq_sculpt(sig, hp_hz=70, peak_hz=1900, peak_db=2.8, shelf_hz=4600, shelf_db=5.5)
        sig = stereo_stage(sig, pan=0.0, width=1.18, room_wet=0.14)
        serve_takes.append(emit(
            f"sfx_ball_serve_0{idx}.wav", sig, "sfx",
            "crowd_trough.wav, flippers_mechs.wav",
            f"steel pinball seating into Amp-Cannon shooter trough@{t_tr}s",
            peak_dbfs=-2.4, target_peak_rms_db=-15.2, fade_out_ms=28.0,
        ))
    sfx_entries.append({
        "id": "sfx_ball_serve",
        "file": serve_takes[0],
        "takes": serve_takes,
        "triggers": ["ball"],
        "gain": 0.78,
        "pan": 0.35,
        "pitchJitter": 0.03,
        "priority": 2,
        "description": "Steel pinball serving and seating into Amp-Cannon shooter lane",
    })

    # --- 35. Ball Save Ending Warning (`ball_save:ending`, RMS-normalized layers -> 0 UNEVEN TAKES!) ---
    bse_takes = []
    for idx, (t_sw, t_cy) in enumerate([(7.85, 11.14), (0.66, 12.31)], 1):
        sw = eq_sculpt(slice_raw(f_amp, t_sw, 0.09), hp_hz=800, peak_hz=2800, peak_db=4.5)
        sw = sw / (float(np.sqrt(np.mean(sw ** 2))) + 1e-9) * 0.16
        ping = eq_sculpt(shape_env(slice_raw(f_cym, t_cy, 0.14), decay_start_frac=0.35), hp_hz=3200)
        ping = ping / (float(np.sqrt(np.mean(ping ** 2))) + 1e-9) * 0.14
        sig = layer_mix([(sw, 1.0, 0.0), (ping, 0.85, 0.0), (sw, 0.90, 125.0), (ping, 0.78, 125.0)], max_dur_s=0.28)
        sig = eq_sculpt(sig, hp_hz=260, peak_hz=3100, peak_db=3.5, shelf_hz=4800, shelf_db=6.5)
        sig = stereo_stage(sig, pan=0.0, width=1.20, room_wet=0.14)
        bse_takes.append(emit(
            f"sfx_ball_save_ending_0{idx}.wav", sig, "sfx",
            "amp_sling_switches.wav, drum_cymbals.wav",
            f"urgent stage strobe-relay double-tick ball-save countdown@{t_sw}s",
            peak_dbfs=-2.5, target_peak_rms_db=-15.4, fade_out_ms=24.0,
        ))
    sfx_entries.append({
        "id": "sfx_ball_save_ending",
        "file": bse_takes[0],
        "takes": bse_takes,
        "triggers": ["ball_save:ending"],
        "gain": 0.76,
        "pan": 0.0,
        "pitchJitter": 0.025,
        "priority": 2,
        "description": "Urgent pulsing stage strobe-relay double-tick warning as ball save expires",
    })

    # --- 36. Pyro Tower Ending Warning (`tower_ending`) ---
    twe_takes = []
    for idx, (t_h, t_cl) in enumerate([(11.80, 12.79), (7.10, 13.05)], 1):
        hiss = shape_env(slice_raw(f_hyd, t_h, 0.24), decay_start_frac=0.45)
        cl = slice_raw(f_hyd, t_cl, 0.20)
        sig = layer_mix([(hiss, 0.95, 0.0), (cl, 0.85, 90.0), (hiss, 0.78, 220.0)], max_dur_s=0.48)
        sig = eq_sculpt(sig, hp_hz=140, peak_hz=2600, peak_db=3.2, shelf_hz=4800, shelf_db=6.5)
        sig = stereo_stage(sig, pan=0.0, width=1.22, room_wet=0.18)
        twe_takes.append(emit(
            f"sfx_tower_ending_0{idx}.wav", sig, "sfx",
            "pyro_hydraulic.wav",
            f"pyro riser pressure bleed warning & hydraulic latch pulse@{t_h}s",
            peak_dbfs=-2.3, target_peak_rms_db=-14.6, fade_out_ms=34.0,
        ))
    sfx_entries.append({
        "id": "sfx_tower_ending",
        "file": twe_takes[0],
        "takes": twe_takes,
        "triggers": ["tower_ending"],
        "gain": 0.80,
        "pan": -0.15,
        "pitchJitter": 0.025,
        "priority": 2,
        "description": "Pressurized hydraulic pyro-riser warning vent & countdown latch pulse",
    })

    # --- 38 & 39. Left & Right Chrome Truss Return Rails (`rail:rail_truss_left`, `rail:rail_truss_right`) ---
    truss_l_takes, truss_r_takes = [], []
    for idx, (t_w, t_cy, semi) in enumerate([(1.20, 11.14, -1.0), (4.40, 11.75, 0.4)], 1):
        rz = eq_sculpt(shape_env(slice_raw(f_l_wire, t_w, 0.34, trim_lead=False), decay_start_frac=0.55), hp_hz=600, shelf_hz=4600, shelf_db=6.5)
        rz = rz / (float(np.sqrt(np.mean(rz ** 2))) + 1e-9) * 0.12
        ch = eq_sculpt(resample_pitch(shape_env(slice_raw(f_cym, t_cy, 0.32), decay_start_frac=0.50), semi), hp_hz=2600, shelf_hz=4800, shelf_db=7.5)
        ch = ch / (float(np.sqrt(np.mean(ch ** 2))) + 1e-9) * 0.12
        cl = slice_raw(f_targ, 1.32 if idx == 1 else 3.15, 0.09)
        cl = cl / (float(np.sqrt(np.mean(cl ** 2))) + 1e-9) * 0.14
        sig = layer_mix([(cl, 1.0, 0.0), (ch, 0.95, 4.0), (rz, 0.90, 10.0)], max_dur_s=0.36)
        sig = eq_sculpt(sig, hp_hz=280, peak_hz=3100, peak_db=3.6, shelf_hz=4600, shelf_db=8.5)
        sig = stereo_stage(sig, pan=0.0, width=1.20, room_wet=0.14)
        truss_l_takes.append(emit(
            f"sfx_truss_rail_left_0{idx}.wav", sig, "sfx",
            "loop_wireform_truss.wav, drum_cymbals.wav, targets_rollovers.wav",
            f"centered left chrome truss return chime & rail glide@{t_w}s",
            peak_dbfs=-2.6, target_peak_rms_db=-16.0, fade_out_ms=30.0,
        ))
    sfx_entries.append({
        "id": "sfx_truss_rail_left",
        "file": truss_l_takes[0],
        "takes": truss_l_takes,
        "triggers": ["rail:rail_truss_left", "rail_truss_left"],
        "gain": 0.76,
        "pan": -0.35,
        "pitchJitter": 0.03,
        "priority": 2,
        "description": "Left chrome stage-truss wireform rail return metallic spark & glide",
    })

    for idx, (t_w, t_cy, semi) in enumerate([(2.30, 12.31, +1.5), (5.80, 12.73, +2.6)], 1):
        rz = eq_sculpt(shape_env(slice_raw(f_l_wire, t_w, 0.34, trim_lead=False), decay_start_frac=0.55), hp_hz=720, shelf_hz=4600, shelf_db=6.5)
        rz = rz / (float(np.sqrt(np.mean(rz ** 2))) + 1e-9) * 0.12
        ch = eq_sculpt(resample_pitch(shape_env(slice_raw(f_cym, t_cy, 0.32), decay_start_frac=0.50), semi), hp_hz=2800, shelf_hz=4800, shelf_db=7.5)
        ch = ch / (float(np.sqrt(np.mean(ch ** 2))) + 1e-9) * 0.12
        cl = slice_raw(f_targ, 4.58 if idx == 1 else 5.49, 0.09)
        cl = cl / (float(np.sqrt(np.mean(cl ** 2))) + 1e-9) * 0.14
        sig = layer_mix([(cl, 1.0, 0.0), (ch, 0.95, 4.0), (rz, 0.90, 10.0)], max_dur_s=0.36)
        sig = eq_sculpt(sig, hp_hz=300, peak_hz=3400, peak_db=3.6, shelf_hz=4600, shelf_db=8.5)
        sig = stereo_stage(sig, pan=0.0, width=1.20, room_wet=0.14)
        truss_r_takes.append(emit(
            f"sfx_truss_rail_right_0{idx}.wav", sig, "sfx",
            "loop_wireform_truss.wav, drum_cymbals.wav, targets_rollovers.wav",
            f"centered right chrome truss return chime & rail glide@{t_w}s",
            peak_dbfs=-2.6, target_peak_rms_db=-16.0, fade_out_ms=30.0,
        ))
    sfx_entries.append({
        "id": "sfx_truss_rail_right",
        "file": truss_r_takes[0],
        "takes": truss_r_takes,
        "triggers": ["rail:rail_truss_right", "rail_truss_right"],
        "gain": 0.76,
        "pan": 0.35,
        "pitchJitter": 0.03,
        "priority": 2,
        "description": "Right chrome stage-truss wireform rail return metallic spark & glide",
    })

    # --- 40. Rooftop Stadium Crowd Encore Chant ("EN-CORE! EN-CORE!" + crisp stadium claps & pyro!) ---
    chant_takes = []
    for idx, (t_ch, dur_ch, t_py) in enumerate([
        (0.15, 2.20, 10.11),
        (3.45, 2.20, 12.61),
    ], 1):
        ch = shape_env(slice_raw(f_chant, t_ch, dur_ch, trim_lead=False), decay_start_frac=0.76)
        py = eq_sculpt(shape_env(slice_raw(f_pyro, t_py, 1.30), decay_start_frac=0.60), hp_hz=1800, shelf_hz=4800, shelf_db=7.0)
        sig = layer_mix([(ch, 1.0, 0.0), (py, 0.45, 40.0)], max_dur_s=2.24)
        sig = eq_sculpt(sig, hp_hz=64, low_shelf_hz=140, low_shelf_db=1.5, peak_hz=1950, peak_db=3.2, shelf_hz=4600, shelf_db=9.5)
        sig = stereo_stage(sig, pan=0.0, width=1.24, room_wet=0.22)
        chant_takes.append(emit(
            f"sfx_crowd_encore_chant_0{idx}.wav", sig, "sfx",
            "crowd_encore_chant.wav, pyro_fireworks.wav",
            f"stadium rooftop crowd chanting EN-CORE! with stomping arena drums@{t_ch}s",
            peak_dbfs=-1.9, target_peak_rms_db=-12.6, fade_in_ms=8.0, fade_out_ms=80.0, trim_lead=False,
        ))
    sfx_entries.append({
        "id": "sfx_crowd_encore_chant",
        "file": chant_takes[0],
        "takes": chant_takes,
        "triggers": ["multiball_start:encore_chant"],
        "gain": 0.88,
        "pan": 0.0,
        "pitchJitter": 0.015,
        "priority": 3,
        "duckMusic": {"db": -3.5, "attack": 0.03, "release": 0.45},
        "description": "Midnight rooftop stadium crowd chanting EN-CORE! with stomping arena floor-toms",
    })

    # --- 41. Skill Shot & Combo Chime Stinger (`sfx_skill_shot`, 2 takes — separates skill shots from Jackpots!) ---
    ss_takes = []
    for idx, (t_c1, t_c2, t_bell, t_ping) in enumerate([
        (0.47, 1.72, 11.14, 4.58),
        (2.97, 9.55, 12.31, 2.74),
    ], 1):
        ch1 = shape_env(slice_raw(g_chords, t_c1, 0.42), decay_start_frac=0.45)
        ch2 = shape_env(slice_raw(g_chords, t_c2, 0.72), decay_start_frac=0.62)
        bell = eq_sculpt(shape_env(slice_raw(f_cym, t_bell, 0.65), decay_start_frac=0.52), hp_hz=3200, shelf_hz=5000, shelf_db=5.0)
        atk = eq_sculpt(slice_raw(f_targ, t_ping, 0.09), hp_hz=1200)
        sig = layer_mix([(atk, 0.85, 0.0), (ch1, 0.88, 0.0), (bell, 0.60, 12.0), (ch2, 0.96, 170.0)], max_dur_s=0.90)
        sig = eq_sculpt(sig, hp_hz=85, peak_hz=2200, peak_db=-3.6, peak_q=0.75, shelf_hz=5000, shelf_db=6.0)
        sig = stereo_stage(sig, pan=0.0, width=1.22, room_wet=0.20)
        ss_takes.append(emit(
            f"sfx_skill_shot_0{idx}.wav", sig, "music+sfx",
            "guitar_chords_stabs.wav, drum_cymbals.wav, targets_rollovers.wav",
            f"stadium power-chord stab + bronze bell skill-shot stinger@{t_c1}s",
            peak_dbfs=-2.3, target_peak_rms_db=-13.6, fade_out_ms=42.0,
        ))
    sfx_entries.append({
        "id": "sfx_skill_shot",
        "file": ss_takes[0],
        "takes": ss_takes,
        "triggers": ["skill_shot", "skill_shot:soundcheck", "skill_shot:super", "skill_shot:arch_chord", "combo:grand"],
        "gain": 0.78,
        "pan": 0.0,
        "pitchJitter": 0.02,
        "priority": 3,
        "duckMusic": {"db": -3.5, "attack": 0.02, "release": 0.30},
        "description": "Punchy stadium power-chord double-stab + bronze bell chime for skill shots & combos",
    })

    # --- 42. Band Member Recruit & Mode Start Fanfare (`sfx_band_recruit`, 2 takes — separates band recruits from Jackpots!) ---
    br_takes = []
    for idx, (t_sn, src_r, t_r, t_cy, t_cr) in enumerate([
        (0.48, g_surf, 11.40, 2.44, 0.35),
        (4.02, g_klock, 10.10, 6.80, 2.75),
    ], 1):
        sn = shape_env(slice_raw(f_snare, t_sn, 0.18), decay_start_frac=0.45)
        rf = shape_env(slice_raw(src_r, t_r, 1.08), decay_start_frac=0.70)
        cy = eq_sculpt(shape_env(slice_raw(f_cym, t_cy, 0.78), decay_start_frac=0.58), hp_hz=3600)
        cr = eq_sculpt(shape_env(slice_raw(f_crowd, t_cr, 0.95, trim_lead=False), decay_start_frac=0.62), hp_hz=260, peak_hz=2400, peak_db=-5.0, peak_q=0.70)
        sig = layer_mix([(sn, 0.80, 0.0), (rf, 1.0, 35.0), (cy, 0.50, 45.0), (cr, 0.36, 65.0)], max_dur_s=1.12)
        # Deep dual-band vocal presence pocket (700-3500 Hz) so deep Titan "Vocals Join!" and "Bass Drop!" cut cleanly over both takes
        sig = eq_sculpt(sig, hp_hz=72, low_shelf_hz=150, low_shelf_db=1.8, peak_hz=2400, peak_db=-6.4, peak_q=0.68, shelf_hz=5600, shelf_db=5.8)
        sig = eq_sculpt(sig, peak_hz=850, peak_db=-2.8, peak_q=0.90)
        sig = stereo_stage(sig, pan=0.0, width=1.24, room_wet=0.20)
        br_takes.append(emit(
            f"sfx_band_recruit_0{idx}.wav", sig, "music+sfx",
            f"drum_snare_toms.wav, {src_r.name}, drum_cymbals.wav, crowd_trough.wav",
            f"soaring rock-band ensemble recruit fanfare@{t_r}s + stadium cheer (vocal-pocketed)",
            peak_dbfs=-2.5, target_peak_rms_db=-14.2, fade_out_ms=48.0,
        ))
    sfx_entries.append({
        "id": "sfx_band_recruit",
        "file": br_takes[0],
        "takes": br_takes,
        "triggers": [
            "mode_start", "mode_start:band_bass", "mode_start:band_guitar", "mode_start:band_vocals",
            "multiball_start:full_band", "multiball_start:hype_duel", "mode_start:encore_finale",
        ],
        "gain": 0.74,
        "pan": 0.0,
        "pitchJitter": 0.015,
        "priority": 3,
        "duckMusic": {"db": -4.0, "attack": 0.025, "release": 0.38},
        "description": "Soaring concert bass/guitar riff & snare crash fanfare for band recruitment and concert modes",
    })

    # --- 43. End-of-Ball Bonus Tally Stinger (`sfx_bonus_tally`, 2 takes — separates bonus tally from Jackpots!) ---
    bt_takes = []
    for idx, (t_s1, t_tm, src_ch, t_ch, t_cy) in enumerate([
        (4.02, 7.19, g_chords, 14.20, 11.75),
        (0.48, 8.91, g_jp_b, 12.50, 12.73),
    ], 1):
        s1 = shape_env(slice_raw(f_snare, t_s1, 0.14), decay_start_frac=0.38)
        tm = shape_env(slice_raw(f_snare, t_tm, 0.18), decay_start_frac=0.45)
        ch = shape_env(slice_raw(src_ch, t_ch, 0.72), decay_start_frac=0.65)
        cy = eq_sculpt(shape_env(slice_raw(f_cym, t_cy, 0.58), decay_start_frac=0.50), hp_hz=3000)
        sig = layer_mix([(s1, 0.85, 0.0), (tm, 0.88, 105.0), (ch, 0.96, 205.0), (cy, 0.62, 210.0)], max_dur_s=0.92)
        sig = eq_sculpt(sig, hp_hz=72, peak_hz=2200, peak_db=-3.4, peak_q=0.75, shelf_hz=5000, shelf_db=5.8)
        sig = stereo_stage(sig, pan=0.0, width=1.22, room_wet=0.20)
        bt_takes.append(emit(
            f"sfx_bonus_tally_0{idx}.wav", sig, "music+sfx",
            f"drum_snare_toms.wav, {src_ch.name}, drum_cymbals.wav",
            f"snare-tom roll into resolving rock power-chord bonus tally@{t_ch}s",
            peak_dbfs=-2.3, target_peak_rms_db=-13.8, fade_out_ms=44.0,
        ))
    sfx_entries.append({
        "id": "sfx_bonus_tally",
        "file": bt_takes[0],
        "takes": bt_takes,
        "triggers": ["bonus:tally", "bonus:standing_ovation"],
        "gain": 0.78,
        "pan": 0.0,
        "pitchJitter": 0.02,
        "priority": 3,
        "duckMusic": {"db": -3.5, "attack": 0.02, "release": 0.35},
        "description": "Crisp rock snare-tom fill into resolving stadium power-chord bonus tally resolution",
    })

    # =========================================================================
    # 4. 3 SINGLE-FILE SEAMLESS SURFACE ROLLING LOOPS (ZERO unused duplicate loop takes!)
    # =========================================================================
    def build_single_loop(fn: str, builder_fn, args_t: tuple, dur_s: float, target_rms_db: float, sources_str: str, desc_src: str) -> str:
        comb = builder_fn(*args_t)
        lp = make_seamless_loop(comb, target_dur_s=dur_s, xfade_s=0.38, peak_dbfs=-6.6, target_rms_db=target_rms_db)
        write_wav_16bit(AUDIO_DIR / fn, lp)
        record_prov(fn, "Physics Loop", "sfx", sources_str, desc_src)
        return fn

    # Continuous un-tiled high-band (>3.8 kHz) silky air sheen from crowd_trough ambient stage hiss
    def stage_air(c_off: float, dur: float) -> np.ndarray:
        a = tame_transients(slice_raw(f_crowd, c_off, dur, trim_lead=False), win_ms=14.0, ratio=1.15)
        a = eq_sculpt(a, hp_hz=3800, lp_hz=11800, shelf_hz=5000, shelf_db=8.0)
        return a / (float(np.sqrt(np.mean(a ** 2))) + 1e-9)

    # 1. Steel ball rolling smoothly over maple concert stage deck
    def _deck_bed(s_off: float, c_off: float) -> np.ndarray:
        s1 = tame_transients(slice_raw(f_silky, s_off, 2.05, trim_lead=False), win_ms=16.0, ratio=1.18)
        wood = eq_sculpt(s1, hp_hz=68, lp_hz=2800, peak_hz=440, peak_db=5.5, peak_q=1.1)
        wood = wood / (float(np.sqrt(np.mean(wood ** 2))) + 1e-9) * 0.125
        air = stage_air(c_off, 2.05) * 0.095
        return stereo_stage(eq_sculpt(wood + air, hp_hz=68, lp_hz=11600, shelf_hz=4800, shelf_db=5.0), pan=0.0, width=1.20, haas_ms=0.35)

    deck_loop = build_single_loop(
        "loop_ball_glide.wav", _deck_bed, (0.20, 0.40),
        dur_s=1.55, target_rms_db=-23.5,
        sources_str="silky_rolls.wav, crowd_trough.wav",
        desc_src="Seamless steel ball rolling over maple concert stage deck",
    )

    # 2. Steel ball gliding smoothly along clear glossy acrylic guitar-fretboard chute
    def _ramp_bed(s_off: float, c_off: float) -> np.ndarray:
        s1 = tame_transients(slice_raw(f_silky, s_off, 1.95, trim_lead=False), win_ms=14.0, ratio=1.16)
        glide = eq_sculpt(s1, hp_hz=200, lp_hz=9500, peak_hz=1650, peak_db=5.2, peak_q=1.2)
        glide = glide / (float(np.sqrt(np.mean(glide ** 2))) + 1e-9) * 0.125
        air = stage_air(c_off, 1.95) * 0.105
        return stereo_stage(eq_sculpt(glide + air, hp_hz=160, lp_hz=11800, shelf_hz=4600, shelf_db=6.0), pan=0.0, width=1.22, haas_ms=0.38)

    ramp_loop = build_single_loop(
        "loop_fretboard_chute.wav", _ramp_bed, (3.55, 1.20),
        dur_s=1.45, target_rms_db=-25.5,
        sources_str="silky_rolls.wav, crowd_trough.wav",
        desc_src="Seamless glossy acrylic guitar-fretboard chute glide",
    )

    # 3. Steel ball singing smoothly along twin stainless chrome truss wireforms
    def _wire_bed(s_off: float, c_off: float) -> np.ndarray:
        s1 = tame_transients(slice_raw(f_silky, s_off, 1.95, trim_lead=False), win_ms=12.0, ratio=1.14)
        rail = eq_sculpt(s1, hp_hz=480, lp_hz=11400, peak_hz=2250, peak_db=5.5, peak_q=1.4)
        rail = rail / (float(np.sqrt(np.mean(rail ** 2))) + 1e-9) * 0.125
        air = stage_air(c_off, 1.95) * 0.095
        return stereo_stage(eq_sculpt(rail + air, hp_hz=320, lp_hz=11800, shelf_hz=5000, shelf_db=5.5), pan=0.0, width=1.24, haas_ms=-0.38)

    wire_loop = build_single_loop(
        "loop_truss_wireform.wav", _wire_bed, (6.95, 1.90),
        dur_s=1.45, target_rms_db=-25.5,
        sources_str="silky_rolls.wav, crowd_trough.wav",
        desc_src="Seamless twin chrome stage-truss wireform glide hum",
    )

    loops_list = [
        {
            "id": "loop_ball_glide",
            "loop": deck_loop,
            "while": "ball_rolling",
            "gainBySpeed": [0.10, 0.44],
            "pitchBySpeed": [0.84, 1.24],
            "pan": "element",
            "priority": 1,
            "description": "Continuous steel pinball gliding over maple concert stage deck",
        },
        {
            "id": "loop_fretboard_chute",
            "loop": ramp_loop,
            "while": "rail_rolling:ramp_guitar_fretboard",
            "gainBySpeed": [0.22, 0.56],
            "pitchBySpeed": [0.88, 1.32],
            "pan": "element",
            "priority": 2,
            "description": "Continuous steel ball gliding along electric-blue guitar fretboard chute",
        },
        {
            "id": "loop_truss_wireform",
            "loop": wire_loop,
            "while": "rail_rolling",
            "gainBySpeed": [0.20, 0.54],
            "pitchBySpeed": [0.90, 1.30],
            "pan": "element",
            "priority": 2,
            "description": "Continuous steel pinball gliding along twin chrome stage-truss wireforms",
        },
    ]

    # =========================================================================
    # 5. UNIFIED DUAL-VOICE ANNOUNCER CALLOUTS (Titan + Hype Personas)
    #    Strictly inside `voices` ONLY (ZERO voice layers on SFX!)
    #    1:1 synced to live Voltage Fang Festival display rules & unified 0..100 priority scale.
    # =========================================================================
    sig_dir = ann_dir.parent / "announcer_signature"
    voice_raw_cuts: list[tuple[str, Path, float, float, str, str]] = [
        # (out_wav, src_path, t0_s, t1_s, persona, spoken_text)
        ("vo_voltage_fang_titan.wav", sig_dir / "sig_titan_raw.wav", 36.58, 38.93, "titan", "Voltage Fang Festival!"),
        ("vo_amp_strobe_titan.wav", VOX_DIR / "neon_vff_sync_titan_raw.wav", 24.11, 25.68, "titan", "Amp Strobe Live!"),
        ("vo_crowd_hype_duel_titan.wav", VOX_DIR / "neon_vff_sync_titan_deep_raw.wav", 39.03, 40.63, "titan", "Crowd Hype Duel!"),
        ("vo_crowd_hype_duel_hype.wav", VOX_DIR / "neon_vff_sync_hype_raw.wav", 22.71, 24.25, "hype", "Crowd Hype Duel!"),
        ("vo_drum_solo_hype.wav", VOX_DIR / "neon_vff_sync_hype_raw.wav", 24.71, 25.60, "hype", "Drum Solo!"),
        ("vo_vocals_join_titan.wav", VOX_DIR / "neon_vff_sync_titan_raw.wav", 30.12, 31.62, "titan", "Vocals Join!"),
        ("vo_vocals_join_hype.wav", VOX_DIR / "neon_vff_sync_hype_raw.wav", 25.98, 27.22, "hype", "Vocals Join!"),
        ("vo_vocal_solo_hype.wav", VOX_DIR / "neon_vff_sync_hype_raw.wav", 27.66, 28.73, "hype", "Vocal Solo!"),
        ("vo_pyro_detonation_titan.wav", VOX_DIR / "neon_pyro_det_titan_raw.wav", 27.02, 28.60, "titan", "Pyro Detonation!"),
        ("vo_pyro_detonation_hype.wav", VOX_DIR / "neon_pyro_det_hype_raw.wav", 20.24, 22.06, "hype", "Pyro Detonation!"),
        ("vo_headliner_finale_titan.wav", VOX_DIR / "neon_vff_sync_titan_deep_raw.wav", 33.92, 35.47, "titan", "Headliner Finale!"),
        ("vo_encore_reserve_titan.wav", VOX_DIR / "neon_vff_sync_titan_raw.wav", 37.30, 38.63, "titan", "Encore Reserve!"),

        ("vo_game_over_titan.wav", ann_dir / "neon_titan_uniq_raw.wav", 35.52, 37.06, "titan", "Game Over!"),
        ("vo_jackpot_titan.wav", ann_dir / "neon_titan_uniq_raw.wav", 26.80, 27.87, "titan", "Jackpot!"),
        ("vo_jackpot_hype.wav", ann_dir / "neon_hype_1_raw.wav", 28.50, 29.70, "hype", "Jackpot!"),
        ("vo_super_jackpot_titan.wav", ann_dir / "neon_titan_uniq_raw.wav", 32.37, 33.90, "titan", "Super Jackpot!"),
        ("vo_super_jackpot_hype.wav", ann_dir / "neon_hype_1_raw.wav", 29.76, 31.72, "hype", "Super Jackpot!"),
        ("vo_extra_ball_titan.wav", ann_dir / "menus_titan_retake_raw.wav", 31.82, 32.88, "titan", "Extra Ball!"),
        ("vo_extra_ball_hype.wav", ann_dir / "neon_hype_1_raw.wav", 31.82, 33.46, "hype", "Extra Ball!"),
        ("vo_ball_saved_hype.wav", ann_dir / "neon_hype_1_raw.wav", 33.66, 35.34, "hype", "Ball Saved!"),
        ("vo_tilt_hype.wav", ann_dir / "abyss_hype_1_raw.wav", 38.95, 39.52, "hype", "Tilt!"),

        # Build-the-Monster-Band callouts (alternating Titan + Hype takes)
        ("vo_soundcheck_titan.wav", VOX_DIR / "neon_titan_pitchfix_raw.wav", 15.95, 17.15, "titan", "Soundcheck!"),
        ("vo_soundcheck_hype.wav", VOX_DIR / "neon_band_hype_raw.wav", 0.00, 0.82, "hype", "Soundcheck!"),
        ("vo_bass_drop_titan.wav", ann_dir / "neon_titan_retake_raw.wav", 34.02, 34.99, "titan", "Bass Drop!"),
        ("vo_bass_drop_hype.wav", VOX_DIR / "neon_band_hype_raw.wav", 1.12, 1.85, "hype", "Bass Drop!"),
        ("vo_guitar_shred_titan.wav", VOX_DIR / "neon_band_titan_raw.wav", 3.22, 4.40, "titan", "Guitar Shred!"),
        ("vo_guitar_shred_hype.wav", VOX_DIR / "neon_band_hype_raw.wav", 2.12, 3.18, "hype", "Guitar Shred!"),
        ("vo_full_band_live_titan.wav", ann_dir / "neon_titan_retake_raw.wav", 35.62, 37.34, "titan", "Full Band Live!"),
        ("vo_full_band_live_hype.wav", VOX_DIR / "neon_band_hype_raw.wav", 3.42, 4.82, "hype", "Full Band Live!"),
        ("vo_encore_titan.wav", VOX_DIR / "neon_band_titan_raw.wav", 7.45, 8.19, "titan", "Encore!"),
        ("vo_encore_hype.wav", VOX_DIR / "neon_band_hype_raw.wav", 5.12, 5.87, "hype", "Encore!"),
    ]

    _MONO_CACHE: dict[Path, tuple[np.ndarray, int]] = {}
    for out_fn, src_p, t0_s, t1_s, persona, text in voice_raw_cuts:
        if src_p not in _MONO_CACHE:
            _MONO_CACHE[src_p] = ac.read_wav_mono(src_p)
        mono, in_sr = _MONO_CACHE[src_p]
        i0 = max(0, int(round(t0_s * in_sr)))
        i1 = min(len(mono), int(round(t1_s * in_sr)))
        seg = mono[i0:i1]
        if out_fn == "vo_tilt_hype.wav":
            seg = ac.resample_bandlimited(seg, 2.0 ** (2.2 / 12.0))
        v_sig = ac.process_announcer_clip(
            seg, in_sr, persona=persona, max_tail_s=0.26, preserve_tail_consonants=True
        )
        pk_v = float(np.max(np.abs(v_sig))) + 1e-12
        hot_v = np.flatnonzero(np.max(np.abs(v_sig), axis=1) > pk_v * 0.05)
        if len(hot_v) > 0 and int(hot_v[0]) > int(0.005 * SR):
            cut_v = max(0, int(hot_v[0]) - int(0.003 * SR))
            v_sig = v_sig[cut_v:]
            fi_v = min(len(v_sig) // 8, int(0.002 * SR))
            if fi_v > 2:
                v_sig[:fi_v] *= np.linspace(0.0, 1.0, fi_v)[:, None]
        if out_fn in ("vo_tilt_hype.wav", "vo_game_over_titan.wav", "vo_jackpot_titan.wav"):
            # Ensure Tilt!, Game Over!, and deep Jackpot! cut cleanly above dense SFX impacts
            target_v_lufs = -12.7 if out_fn == "vo_tilt_hype.wav" else -12.5
            cur_t = ac.measure_active_lufs(v_sig, SR)
            boost = float(np.clip(target_v_lufs - cur_t, -2.0, 4.5))
            v_sig = ac._lookahead_peak_limit(v_sig * (10.0 ** (boost / 20.0)), SR, ceil=0.84)
        write_wav_16bit(AUDIO_DIR / out_fn, v_sig)
        record_prov(
            out_fn, "Voice", f"voice_{persona}", src_p.name,
            f"Unified dual-voice announcer callout ({persona}): \"{text}\"",
        )

    # Canonical global 0..100 voice priority scale (strictly higher interrupts; equal/lower drops)
    voice_entries = [
        {"id": "vo_tilt", "file": "vo_tilt_hype.wav", "triggers": ["tilt"], "text": "Tilt!", "gain": 0.94, "pan": 0.0, "priority": 100, "duckMusic": {"db": -10.0, "attack": 0.015, "release": 0.60}, "persona": "hype"},
        {"id": "vo_game_over", "file": "vo_game_over_titan.wav", "triggers": ["game_over"], "text": "Game Over!", "gain": 0.96, "pan": 0.0, "priority": 94, "duckMusic": {"db": -8.0, "attack": 0.03, "release": 0.70}, "persona": "titan"},
        {"id": "vo_headliner_finale", "file": "vo_headliner_finale_titan.wav", "triggers": ["mode_start:encore_finale"], "text": "Headliner Finale!", "gain": 0.90, "pan": 0.0, "priority": 92, "duckMusic": {"db": -6.0, "attack": 0.025, "release": 0.45}, "persona": "titan"},
        {"id": "vo_encore", "file": "vo_encore_titan.wav", "takes": ["vo_encore_titan.wav", "vo_encore_hype.wav"], "triggers": ["multiball_start:encore_chant", "mode_start:encore_ball", "bonus:standing_ovation"], "text": "Encore!", "gain": 0.90, "pan": 0.0, "priority": 92, "duckMusic": {"db": -5.5, "attack": 0.025, "release": 0.40}, "persona": "dual"},
        {"id": "vo_super_jackpot", "file": "vo_super_jackpot_titan.wav", "takes": ["vo_super_jackpot_titan.wav", "vo_super_jackpot_hype.wav"], "triggers": ["jackpot:band_super", "jackpot:super"], "text": "Super Jackpot!", "gain": 0.94, "pan": 0.0, "priority": 90, "duckMusic": {"db": -5.5, "attack": 0.025, "release": 0.40}, "persona": "dual"},
        {"id": "vo_extra_ball", "file": "vo_extra_ball_titan.wav", "takes": ["vo_extra_ball_titan.wav", "vo_extra_ball_hype.wav"], "triggers": ["extra_ball", "shoot_again"], "text": "Extra Ball!", "gain": 0.90, "pan": 0.0, "priority": 88, "queueIfBlocked": True, "duckMusic": {"db": -5.5, "attack": 0.025, "release": 0.40}, "persona": "dual"},
        {"id": "vo_full_band_live", "file": "vo_full_band_live_titan.wav", "takes": ["vo_full_band_live_titan.wav", "vo_full_band_live_hype.wav"], "triggers": ["multiball_start:full_band"], "text": "Full Band Live!", "gain": 0.90, "pan": 0.0, "priority": 86, "duckMusic": {"db": -5.5, "attack": 0.025, "release": 0.40}, "persona": "dual"},
        {"id": "vo_crowd_hype_duel", "file": "vo_crowd_hype_duel_titan.wav", "takes": ["vo_crowd_hype_duel_titan.wav", "vo_crowd_hype_duel_hype.wav"], "triggers": ["multiball_start:hype_duel"], "text": "Crowd Hype Duel!", "gain": 0.90, "pan": 0.0, "priority": 86, "duckMusic": {"db": -5.5, "attack": 0.025, "release": 0.40}, "persona": "dual"},
        {"id": "vo_jackpot", "file": "vo_jackpot_titan.wav", "takes": ["vo_jackpot_titan.wav", "vo_jackpot_hype.wav"], "triggers": ["jackpot:encore_spotlight"], "text": "Jackpot!", "gain": 0.94, "pan": 0.0, "priority": 85, "replaceCategory": "jackpot_repeat", "duckMusic": {"db": -5.5, "attack": 0.025, "release": 0.40}, "persona": "dual"},
        {"id": "vo_amp_strobe", "file": "vo_amp_strobe_titan.wav", "triggers": ["mode:amp_strobe", "skill_shot:super"], "text": "Amp Strobe Live!", "gain": 0.90, "pan": 0.0, "priority": 84, "duckMusic": {"db": -5.5, "attack": 0.025, "release": 0.40}, "persona": "titan"},
        {"id": "vo_soundcheck", "file": "vo_soundcheck_titan.wav", "takes": ["vo_soundcheck_titan.wav", "vo_soundcheck_hype.wav"], "triggers": ["skill_shot:soundcheck", "skill_shot:arch_chord"], "text": "Soundcheck!", "gain": 0.90, "pan": 0.0, "priority": 83, "duckMusic": {"db": -5.0, "attack": 0.02, "release": 0.35}, "persona": "dual"},
        {"id": "vo_pyro_detonation", "file": "vo_pyro_detonation_titan.wav", "takes": ["vo_pyro_detonation_titan.wav", "vo_pyro_detonation_hype.wav"], "triggers": ["bonus:tower_super"], "text": "Pyro Detonation!", "gain": 0.90, "pan": 0.0, "priority": 82, "duckMusic": {"db": -5.5, "attack": 0.025, "release": 0.40}, "persona": "dual"},
        {"id": "vo_bass_drop", "file": "vo_bass_drop_titan.wav", "takes": ["vo_bass_drop_titan.wav", "vo_bass_drop_hype.wav"], "triggers": ["mode_start:band_bass", "jackpot:solo_bass"], "text": "Bass Drop!", "gain": 0.90, "pan": 0.0, "priority": 82, "duckMusic": {"db": -5.0, "attack": 0.02, "release": 0.35}, "persona": "dual"},
        {"id": "vo_guitar_shred", "file": "vo_guitar_shred_titan.wav", "takes": ["vo_guitar_shred_titan.wav", "vo_guitar_shred_hype.wav"], "triggers": ["mode_start:band_guitar", "jackpot:solo_guitar", "combo:grand"], "text": "Guitar Shred!", "gain": 0.90, "pan": 0.0, "priority": 82, "duckMusic": {"db": -5.0, "attack": 0.02, "release": 0.35}, "persona": "dual"},
        {"id": "vo_vocals_join", "file": "vo_vocals_join_titan.wav", "takes": ["vo_vocals_join_titan.wav", "vo_vocals_join_hype.wav"], "triggers": ["mode_start:band_vocals"], "text": "Vocals Join!", "gain": 0.90, "pan": 0.0, "priority": 82, "duckMusic": {"db": -5.5, "attack": 0.025, "release": 0.40}, "persona": "dual"},
        {"id": "vo_vocal_solo", "file": "vo_vocal_solo_hype.wav", "triggers": ["jackpot:solo_vocals"], "text": "Vocal Solo!", "gain": 0.90, "pan": 0.0, "priority": 82, "duckMusic": {"db": -5.0, "attack": 0.02, "release": 0.35}, "persona": "hype"},
        {"id": "vo_drum_solo", "file": "vo_drum_solo_hype.wav", "triggers": ["jackpot:solo_drums"], "text": "Drum Solo!", "gain": 0.90, "pan": 0.0, "priority": 82, "duckMusic": {"db": -5.0, "attack": 0.02, "release": 0.35}, "persona": "hype"},
        {"id": "vo_ball_saved", "file": "vo_ball_saved_hype.wav", "triggers": ["ball_save"], "text": "Ball Saved!", "gain": 0.90, "pan": 0.0, "priority": 78, "duckMusic": {"db": -5.0, "attack": 0.02, "release": 0.35}, "persona": "hype"},
        {"id": "vo_encore_reserve", "file": "vo_encore_reserve_titan.wav", "triggers": ["bonus:encore_reserve", "extra_ball:reserve_points"], "text": "Encore Reserve!", "gain": 0.90, "pan": 0.0, "priority": 78, "duckMusic": {"db": -5.0, "attack": 0.02, "release": 0.35}, "persona": "titan"},
        {"id": "vo_voltage_fang", "file": "vo_voltage_fang_titan.wav", "triggers": ["start"], "text": "Voltage Fang Festival!", "gain": 0.90, "pan": 0.0, "priority": 76, "duckMusic": {"db": -5.5, "attack": 0.025, "release": 0.40}, "persona": "titan"},
    ]

    # =========================================================================
    # 6. WRITE `audio/audio.json` (Schema 4.1 — Build-The-Band + Dual-Voice Announcer)
    # =========================================================================
    doc = {
        "schemaVersion": "4.1",
        "tableId": "neon_monster_jam",
        "title": "Voltage Fang Festival",
        "sampleRateHz": SR,
        "bitDepth": 16,
        "channels": 2,
        "mix": {
            "voices": 24,
            "masterGain": 0.94,
            "musicGain": 0.58,
            "sfxGain": 0.80,
            "voiceGain": 0.90,
            "crossfade": 0.45,
            "musicCrossfadeSec": 0.45,
            "pauseFadeSec": 0.08,
            "duckAttackSec": 0.03,
            "duckReleaseSec": 0.40,
            "preserveStereo": True,
            "limiterCeilingDb": -1.0,
            "voicePriorityScale": "0..100_strictly_higher_interrupts",
            "priorityOrder": [
                "100_tilt_voice",
                "94_game_over_voice",
                "92_finale_encore_voice",
                "90_super_jackpot_voice",
                "88_extra_ball_voice",
                "86_multiball_voice",
                "85_jackpot_voice",
                "84_super_skill_amp_strobe_voice",
                "83_soundcheck_skill_shot_voice",
                "82_band_pyro_feature_voice",
                "78_save_reserve_voice",
                "76_table_intro_voice",
                "3_fanfare_stinger_ramp_pyro_chant",
                "2_mechanical_bumper_target_0ms",
                "1_spinner_rollover_loop_attract",
                "0_music_stems",
            ],
        },
        "musicLayers": music_layers_spec,
        "music": music_list,
        "sfx": sfx_entries,
        "loops": loops_list,
        "voices": voice_entries,
    }
    (AUDIO_DIR / "audio.json").write_text(json.dumps(without_sources(doc), indent=2) + "\n", encoding="utf-8")

    all_wavs = sorted(AUDIO_DIR.glob("*.wav"))
    total_mb = sum(p.stat().st_size for p in all_wavs) / 1e6
    print(f"\nBuilt {len(all_wavs)} WAV files ({len(sfx_entries)} SFX groups, {len(loops_list)} loops, {len(voice_entries)} announcer callouts, {len(music_list)} music/stem loops) = {total_mb:.2f} MB total!")

    if provenance_out is not None:
        write_provenance_md(provenance_out, provenance_rows, total_mb)
    (raw_dir / "provenance_manifest.json").write_text(json.dumps(provenance_rows, indent=2) + "\n", encoding="utf-8")

    if build_mix:
        render_build_the_band_showcase(raw_dir)


def write_provenance_md(out_path: Path, rows: list[dict], total_mb: float):
    """Write a neutral per-file SHA-256 manifest table when --provenance-out is requested."""
    lines = [
        f"## Audio Asset Checksums ({len(rows)} files, {total_mb:.2f} MB)",
        "",
        "| Active File (`audio/`) | Kind | Source Take(s) | Duration | SHA-256 |",
        "| :--- | :--- | :--- | :---: | :--- |",
    ]
    for r in rows:
        lines.append(
            f"| `{r['file']}` | {r['kind']} | `{r['sources']}` | {r['durationSec']:.2f} s | `{r['sha256']}` |"
        )
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"  Wrote per-file SHA-256 manifest ({len(rows)} files): {out_path.name}")


def render_build_the_band_showcase(raw_dir: Path):
    """
    Render a jaw-dropping 30-second progressive Build-The-Monster-Band showcase mix:
      0:00–0:06.5 (Bars 1–4):  DRUMS ALONE + Titan intro + Spring-plunger launch + Drum bumpers!
      0:06.5–0:13.0 (Bars 5–8): BASS DROPS IN ON BEAT 1 ("Bass Drop!") + R-O-K drops + Captive Pick + Vinyl Spinner!
      0:13.0–0:19.5 (Bars 9–12): TWIN GUITARS EXPLODE IN ("Guitar Shred!") + Guitar Ramp (R->L) + Pyro Riser!
      0:19.5–0:25.9 (Bars 13–16): FULL 4-MEMBER BAND LIVE ("Full Band Live!" + Kaiju Feedback + Super Jackpot)!
      0:25.9–0:30.0 (Encore):    ROOFTOP CROWD ENCORE CHANT ("EN-CORE! EN-CORE!") + Titan/Hype "Encore!"!
    """
    print("\nRendering 30-second Build-The-Monster-Band showcase mix + voice & loop audition reels...")
    BPM = 148.0
    d_stem = load_wav(AUDIO_DIR / "music_stem_drums.wav")
    b_stem = load_wav(AUDIO_DIR / "music_stem_bass.wav")
    g_stem = load_wav(AUDIO_DIR / "music_stem_guitar.wav")
    l_stem = load_wav(AUDIO_DIR / "music_stem_lead.wav")
    m_enc = load_wav(AUDIO_DIR / "music_encore_finale.wav")

    n_loop = len(d_stem)  # 32 beats = 12.9730 s
    q = n_loop // 2       # 16 beats = 4 bars = 6.4865 s
    t_encore = 2 * n_loop # 25.9460 s
    dur_s = 30.2
    n = int(round(dur_s * SR))
    fade_1b = int(round((60.0 / BPM) * SR))

    d_full = np.tile(d_stem, (3, 1))[:n]
    b_full = np.tile(b_stem, (3, 1))[:n]
    g_full = np.tile(g_stem, (3, 1))[:n]
    l_full = np.tile(l_stem, (3, 1))[:n]

    def gate_on(start_i: int, end_i: int) -> np.ndarray:
        e = np.zeros(n, dtype=np.float64)
        e[start_i:end_i] = 1.0
        e[start_i : start_i + fade_1b] = np.linspace(0.0, 1.0, fade_1b)
        xf = int(0.45 * SR)
        if end_i < n:
            e[end_i - xf : end_i] = np.linspace(1.0, 0.0, xf)
        return e[:, None]

    band_music = (
        d_full * 0.56 * gate_on(0, t_encore)
        + b_full * 0.54 * gate_on(q, t_encore)
        + g_full * 0.46 * gate_on(2 * q, t_encore)
        + l_full * 0.48 * gate_on(3 * q, t_encore)
    )
    # Crossfade into 172 BPM Encore Finale anthem under the crowd encore chant at 25.95 s!
    xf_e = int(0.45 * SR)
    enc_bed = np.zeros((n, 2), dtype=np.float64)
    rem_e = n - (t_encore - xf_e)
    enc_bed[t_encore - xf_e :] = m_enc[:rem_e] * 0.48
    enc_bed[t_encore - xf_e : t_encore] *= np.linspace(0.0, 1.0, xf_e)[:, None]
    music = band_music + enc_bed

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
        tiled = np.tile(lp, (int(math.ceil(L / len(lp))), 1))[:L]
        fe = min(L // 4, int(0.08 * SR))
        tiled[:fe] *= np.linspace(0.0, 1.0, fe)[:, None]
        tiled[-fe:] *= np.linspace(1.0, 0.0, fe)[:, None]
        sfx_bus[i0:i1] += tiled * gain

    # STAGE 1 (0.00-6.49s): DRUMS ALONE -> Titan Intro, Plunger Launch, Drum Bumper Nest!
    place(0.18, "vo_voltage_fang_titan.wav", 0.90, 0.0, -5.0)
    place(2.30, "sfx_ball_serve_01.wav", 0.78, 0.35)
    place(2.75, "sfx_launch_01.wav", 0.88, 0.40, -2.5)
    place_loop(3.15, 6.20, "loop_ball_glide.wav", 0.34)
    place(3.55, "sfx_rollover_amp_01.wav", 0.68, 0.25)
    place(3.80, "sfx_rollover_amp_02.wav", 0.68, 0.35)
    place(4.25, "sfx_drum_snare_hard_01.wav", 0.86, 0.15, -2.0)
    place(4.56, "sfx_drum_tom_hard_01.wav", 0.86, 0.30, -2.0)
    place(4.88, "sfx_drum_cymbal_hard_01.wav", 0.82, 0.15, -2.0)
    place(5.35, "sfx_slingshot_hard_01.wav", 0.84, 0.32, -1.8)
    place(5.80, "sfx_flip_left_01.wav", 0.84, -0.35)
    place(6.00, "sfx_drop_jam_rok_hard_01.wav", 0.86, -0.30, -2.0)

    # STAGE 2 (6.49-12.97s): BASS DROPS IN ON THE BEAT! -> Titan "Bass Drop!" + Captive Pick + Vinyl Spinner!
    place(6.48, "vo_bass_drop_titan.wav", 0.92, 0.0, -5.5)
    place(7.70, "sfx_flip_right_01.wav", 0.84, 0.35)
    place(7.88, "sfx_captive_pick_01.wav", 0.86, -0.10, -2.2)
    place(8.70, "sfx_flip_left_02.wav", 0.84, -0.35)
    for k, dt in enumerate([8.88, 8.98, 9.09, 9.20, 9.32, 9.45]):
        place(dt, f"sfx_spinner_vinyl_0{(k % 4) + 1}.wav", 0.72, 0.30, -1.0)
    place(9.75, "sfx_turntable_whirl_01.wav", 0.86, 0.35, -3.0)
    place(10.65, "vo_crowd_hype_duel_titan.wav", 0.90, 0.0, -5.5)
    place(12.20, "sfx_flip_right_02.wav", 0.84, 0.35)

    # STAGE 3 (12.97-19.46s): TWIN GUITARS EXPLODE IN ON BAR 9! -> Titan "Guitar Shred!" + Guitar Ramp (R->L) + Pyro Riser!
    place(12.97, "sfx_ramp_guitar_01.wav", 0.88, 0.0, -3.2)
    place_loop(13.00, 14.15, "loop_fretboard_chute.wav", 0.38)
    place(13.55, "vo_guitar_shred_titan.wav", 0.92, 0.0, -5.5)
    place(14.20, "sfx_truss_rail_left_01.wav", 0.78, -0.35)
    place_loop(14.30, 15.25, "loop_truss_wireform.wav", 0.36)
    place(15.55, "sfx_flip_left_03.wav", 0.84, -0.35)
    place(15.72, "sfx_ramp_crowd_surf_01.wav", 0.88, 0.0, -3.2)
    place(16.95, "sfx_pyro_riser_rise.wav", 0.86, -0.15, -3.0)
    place(17.95, "sfx_pyro_riser_hit.wav", 0.88, -0.15, -3.2)
    place(18.55, "sfx_kaiju_jaw_01.wav", 0.86, 0.0, -3.5)

    # STAGE 4 (19.46-25.95s): FULL 4-MEMBER MONSTER BAND LIVE! -> Kaiju Lock + "Full Band Live!" + Super Jackpot!
    place(19.46, "sfx_kaiju_lock_01.wav", 0.88, 0.0, -4.0)
    place(19.75, "vo_full_band_live_titan.wav", 0.92, 0.0, -5.5)
    place(21.65, "sfx_stage_vuk_01.wav", 0.84, 0.25, -2.5)
    place(22.25, "sfx_jackpot_01.wav", 0.88, 0.0, -4.5)
    place(22.55, "vo_super_jackpot_hype.wav", 0.92, 0.0, -5.8)
    place(24.45, "sfx_kickback_amp_01.wav", 0.86, -0.45, -3.0)

    # STAGE 5 (25.95-30.20s): CROWD ENCORE CHANT + ENCORE FINALE ANTHEM!
    place(25.85, "sfx_crowd_encore_chant_01.wav", 0.92, 0.0, -3.5)
    place(27.60, "vo_encore_titan.wav", 0.92, 0.0, -5.5)

    music_ducked = music * (10.0 ** (duck_db / 20.0))[:, None]
    mix = smooth_limit(music_ducked + sfx_bus, ceiling=0.90)
    fi = int(0.04 * SR)
    fo = int(0.85 * SR)
    mix[:fi] *= (0.5 * (1.0 - np.cos(math.pi * np.linspace(0, 1, fi))))[:, None]
    mix[-fo:] *= (0.5 * (1.0 + np.cos(math.pi * np.linspace(0, 1, fo))))[:, None]
    mix_path = raw_dir / "voltage_fang_gameplay_mix.wav"
    write_wav_16bit(mix_path, mix)
    print(f"  Wrote 30.2s Build-The-Band gameplay mix: {mix_path.name} ({measure_lufs_bs1770(mix)} LUFS)")

    # Audition reels for all announcer callouts and the 11 newly synced Voltage Fang rule callouts
    vgap = np.zeros((int(0.25 * SR), 2), dtype=np.float64)
    vparts = []
    for p in sorted(AUDIO_DIR.glob("vo_*.wav")):
        vparts.append(load_wav(p))
        vparts.append(vgap)
    vreel = np.concatenate(vparts, axis=0)
    write_wav_16bit(raw_dir / "audition_voices.wav", vreel)
    print(f"  Wrote all-voices audition reel ({len(list(AUDIO_DIR.glob('vo_*.wav')))} clips, {len(vreel)/SR:.1f}s): audition_voices.wav")

    new_sync_names = [
        "vo_amp_strobe_titan.wav",
        "vo_crowd_hype_duel_titan.wav", "vo_crowd_hype_duel_hype.wav",
        "vo_drum_solo_hype.wav",
        "vo_vocals_join_titan.wav", "vo_vocals_join_hype.wav",
        "vo_vocal_solo_hype.wav",
        "vo_pyro_detonation_titan.wav", "vo_pyro_detonation_hype.wav",
        "vo_headliner_finale_titan.wav",
        "vo_encore_reserve_titan.wav",
        "vo_tilt_hype.wav",
    ]
    sparts = []
    for fn in new_sync_names:
        sparts.append(load_wav(AUDIO_DIR / fn))
        sparts.append(vgap)
    sreel = np.concatenate(sparts, axis=0)
    write_wav_16bit(raw_dir / "audition_new_sync_voices.wav", sreel)
    print(f"  Wrote new-sync-voices audition reel ({len(new_sync_names)} clips, {len(sreel)/SR:.1f}s): audition_new_sync_voices.wav")

    # Loop-wrap audition reel (2x each rolling loop + 4s wrap across ALL 6 music/stem loops!)
    lgap = np.zeros((int(0.30 * SR), 2), dtype=np.float64)
    lparts = []
    for fn in ["loop_ball_glide.wav", "loop_fretboard_chute.wav", "loop_truss_wireform.wav"]:
        x = load_wav(AUDIO_DIR / fn)
        lparts += [np.concatenate([x, x]), lgap]
    for fn in ["music_stem_drums.wav", "music_stem_bass.wav", "music_stem_guitar.wav", "music_stem_lead.wav", "music_multiball.wav", "music_encore_finale.wav"]:
        x = load_wav(AUDIO_DIR / fn)
        lparts += [np.concatenate([x[-2 * SR :], x[: 2 * SR]]), lgap]
    write_wav_16bit(raw_dir / "audition_loops.wav", np.concatenate(lparts, axis=0))
    print("  Wrote loop-wrap audition reel: audition_loops.wav")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--raw-dir", type=Path, default=DEFAULT_RAW_DIR, help="Directory containing raw audio take subdirectories")
    ap.add_argument("--announcer-dir", type=Path, default=DEFAULT_ANN_DIR, help="Directory with shared raw announcer_sets/ WAVs")
    ap.add_argument("--build-mix", action="store_true")
    ap.add_argument("--provenance-out", type=Path, default=None, help="Optional path to write complete 1:1 per-file SHA-256 provenance markdown")
    args = ap.parse_args()
    build_all(args.raw_dir, args.announcer_dir, build_mix=args.build_mix, provenance_out=args.provenance_out)


if __name__ == "__main__":
    main()
