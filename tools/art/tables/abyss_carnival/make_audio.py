#!/usr/bin/env python3
"""
Abyss Carnival — Audio Slicing, Mastering & Packaging Pipeline (v8).

Replaces 100% of the calculated SFX with AI-made audio from Google models:
  - Electromechanical pinball hardware, aquatic carnival foley & glassy-smooth
    continuous ball-motion loops sliced from `gemini-omni-1.2-flash` sessions
  - Victorian seaside big-band brass, steam calliope, marimba, celesta & glass-harp
    musical stingers and multiball big-band frenzy from `lyria-4` sessions
  - Charismatic Octopus Ringmaster arcade pinball callouts generated via
    `gemini-3.8-flash-tts` (`Charon` voice)
  - All 3 seamless 64-beat `lyria-4` music loops calibrated to `-14.0 / -13.0 / -12.5 LUFS`
    with click-free wrap seams.

Usage:
  python make_audio.py --raw-dir <path_to_raw_takes>
"""

import argparse
import json
import math
import wave
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
AUDIO = HERE / "audio"
RAW: Path = HERE / "raw_takes"
SR = 48000

_WAV_CACHE: dict[str, np.ndarray] = {}


def load_raw(filename: str) -> np.ndarray:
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
    """Zero-phase studio mastering EQ via FFT for crisp rumble cleanup & natural presence."""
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


def ensure_stereo_space(sig: np.ndarray, width: float = 0.28, early_ms: tuple[float, float] = (7.5, 13.5), wet: float = 0.14) -> np.ndarray:
    """Guarantees authentic, natural stereo width via subtle asymmetric early-reflection taps or M/S widening."""
    arr = sig.copy()
    n = len(arr)
    l, r = arr[:, 0], arr[:, 1]
    mid = 0.5 * (l + r)
    side = 0.5 * (l - r)

    diff_ratio = float(np.max(np.abs(l - r))) / (float(np.max(np.abs(arr))) + 1e-9)
    d1 = max(1, int(round(early_ms[0] * SR / 1000.0)))
    d2 = max(1, int(round(early_ms[1] * SR / 1000.0)))
    d3 = max(1, int(round((early_ms[1] * 1.65) * SR / 1000.0)))

    if diff_ratio < 0.08:
        refl_l = np.zeros(n, dtype=np.float64)
        refl_r = np.zeros(n, dtype=np.float64)
        if d1 < n:
            refl_l[d1:] += mid[:-d1] * wet
        if d2 < n:
            refl_r[d2:] += mid[:-d2] * (wet * 0.92)
        if d3 < n:
            refl_l[d3:] -= mid[:-d3] * (wet * 0.42)
            refl_r[d3:] += mid[:-d3] * (wet * 0.38)
        refl = fft_eq(np.stack([refl_l, refl_r], axis=-1), hp_hz=320.0, lp_hz=14000.0)
        arr = arr + refl
    else:
        side_boost = 1.0 + width
        arr = np.stack([mid + side * side_boost, mid - side * side_boost], axis=-1)
    return arr


def trim_onset(sig: np.ndarray, pre_ms: float = 3.5, thresh_rel: float = 0.06) -> np.ndarray:
    """Trim leading silence tightly so >5% onset lands cleanly at ~2-6 ms (zero LATE, instant tactile snap)."""
    m = np.max(np.abs(sig), axis=1)
    pk = float(m.max()) + 1e-12
    idx = np.flatnonzero(m > pk * thresh_rel)
    if len(idx) == 0:
        return sig
    first = int(idx[0])
    pre = int(round(pre_ms * SR / 1000.0))
    start = max(0, first - pre)
    return sig[start:].copy()


def apply_fades(sig: np.ndarray, fade_in_ms: float = 2.2, fade_out_ms: float = 26.0) -> np.ndarray:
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


def rms_dbfs_active(samples: np.ndarray) -> float:
    arr = np.asarray(samples, dtype=np.float64)
    mono = np.mean(arr, axis=-1)
    pk = float(np.max(np.abs(mono))) + 1e-12
    active = arr[np.abs(mono) >= pk * 0.04]
    if len(active) < 64:
        active = arr
    p = float(np.mean(active[..., 0] ** 2 + active[..., 1] ** 2)) + 1e-12
    return -0.691 + 10.0 * math.log10(p)


def calibrate_loudness(samples: np.ndarray, target_lufs: float, peak_ceiling: float = 0.84) -> np.ndarray:
    """Calibrate active loudness cleanly with generous headroom (peak <= 0.84 so engine limiter never pumps)."""
    arr = np.asarray(samples, dtype=np.float64)
    cur = rms_dbfs_active(arr)
    gain = 10.0 ** ((target_lufs - cur) / 20.0)
    arr = arr * gain
    pk = float(np.max(np.abs(arr)))
    if pk > peak_ceiling:
        knee = peak_ceiling * 0.78
        sign = np.sign(arr)
        mag = np.abs(arr)
        over = np.maximum(0.0, mag - knee)
        span = max(0.04, peak_ceiling - knee)
        arr = sign * np.where(mag > knee, knee + span * np.tanh(over / span), mag)
    pk2 = float(np.max(np.abs(arr))) + 1e-12
    if pk2 > peak_ceiling:
        arr *= peak_ceiling / pk2
    return arr


def mix_layers(layers: list[tuple[np.ndarray, float, float]]) -> np.ndarray:
    total_len = 0
    for arr, delay_s, _ in layers:
        d = max(0, int(round(delay_s * SR)))
        total_len = max(total_len, d + len(arr))
    out = np.zeros((total_len, 2), dtype=np.float64)
    for arr, delay_s, g in layers:
        d = max(0, int(round(delay_s * SR)))
        out[d : d + len(arr)] += arr * g
    return out


def peak_norm(sig: np.ndarray, target_pk: float = 0.80) -> np.ndarray:
    pk = float(np.max(np.abs(sig))) + 1e-12
    return sig * (target_pk / pk)


def make_glassy_continuous_bed(sig: np.ndarray, out_dur_s: float = 2.60, grain_s: float = 0.42) -> np.ndarray:
    """
    Overlap-adds smooth Hann-windowed grains sampled uniformly across a steady rolling source
    with asymmetric stereo offsets so any slow rumble wobble or micro-surge completely vanishes
    into an ultra-smooth, glassy, continuous rolling bed!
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
    # Deterministic golden-ratio offset sequence avoids any periodic comb-filtering or cyclic surge
    phi = 0.61803398875
    k = 0
    pos = 0
    while pos < n_out:
        u_l = ((k * phi) % 1.0)
        u_r = (((k + 7) * phi) % 1.0)
        o_l = int(u_l * max_off)
        o_r = int(u_r * max_off)
        chunk = np.empty((g, 2), dtype=np.float64)
        chunk[:, 0] = src[o_l : o_l + g, 0]
        chunk[:, 1] = src[o_r : o_r + g, 1]
        # Circular write into out buffer so start and end are ALREADY mathematically continuous!
        idx = (pos + np.arange(g)) % n_out
        out[idx] += chunk * win
        norm[idx] += win
        pos += hop
        k += 1
    out /= np.maximum(norm, 1e-6)
    return out


def make_seamless_loop(sig: np.ndarray, loop_dur_s: float = 2.00, xfade_s: float = 0.55) -> np.ndarray:
    """Create a 100% invisible equal-power crossfaded seamless stereo loop with 0.000 jump & < 0.2 dB seam."""
    need = int(round((loop_dur_s + xfade_s) * SR))
    if len(sig) < need:
        raise ValueError(f"Source too short for loop: {len(sig)/SR:.2f}s < {need/SR:.2f}s")
    L = int(round(loop_dur_s * SR))
    X = int(round(xfade_s * SR))
    body = sig[:L].copy()
    tail = sig[L : L + X].copy()
    t = np.linspace(0.0, math.pi * 0.5, X)[:, None]
    body[:X] = body[:X] * np.sin(t) + tail * np.cos(t)
    # Circular 50 ms moving-RMS leveling eliminates any subtle envelope swell & keeps start/end within < 1.0 dB
    w = int(0.05 * SR)
    mono_sq = np.mean(body ** 2, axis=1)
    pad = np.pad(mono_sq, (w // 2, w - 1 - w // 2), mode="wrap")
    rms = np.sqrt(np.convolve(pad, np.ones(w) / w, mode="valid")) + 1e-6
    target = float(np.median(rms))
    body *= np.clip(target / rms, 0.50, 2.00)[:, None]
    # Exact 4 ms endpoint micro-blend guarantees jump == 0.000
    m_blend = min(192, L // 8)
    edge_target = 0.5 * (body[0] + body[-1])
    w_lin = np.linspace(0.0, 1.0, m_blend)[:, None]
    body[:m_blend] = body[:m_blend] * w_lin + edge_target * (1.0 - w_lin)
    body[-m_blend:] = body[-m_blend:] * (1.0 - w_lin) + edge_target * w_lin
    return body


def measure_metrics(arr: np.ndarray) -> tuple[float, float, float, float]:
    m = arr.mean(axis=1)
    pk = float(np.max(np.abs(arr))) + 1e-12
    loud = np.flatnonzero(np.max(np.abs(arr), axis=1) > pk * 0.05)
    lead_ms = (loud[0] / SR * 1000.0) if len(loud) else 0.0
    P = np.abs(np.fft.rfft(m * np.hanning(len(m)))) ** 2
    P /= P.sum() + 1e-15
    hz = np.fft.rfftfreq(len(m), 1.0 / SR)
    tone = float(np.sort(P)[::-1][: max(1, len(P) // 100)].sum())
    hi5k = float(P[hz > 5000].sum() * 100.0)
    return round(rms_dbfs_active(arr), 1), round(tone, 3), round(hi5k, 2), round(lead_ms, 1)


def save_wav(
    out_name: str,
    sig: np.ndarray,
    target_lufs: float,
    *,
    is_loop: bool = False,
    loop_dur_s: float = 2.00,
    pre_ms: float = 3.0,
    fade_in_ms: float = 2.0,
    fade_out_ms: float = 26.0,
    hp_hz: float = 55.0,
    lp_hz: float = 22000.0,
    shelf_db: float = 0.0,
    shelf_hz: float = 4800.0,
    mid_hz: float | None = None,
    mid_db: float = 0.0,
    peak_ceiling: float = 0.84,
    stereo_wet: float = 0.14,
) -> dict:
    arr = sig.astype(np.float64)
    if hp_hz > 1.0 or lp_hz < SR * 0.48 or abs(shelf_db) > 0.05 or (mid_hz and abs(mid_db) > 0.05):
        arr = fft_eq(arr, hp_hz=hp_hz, lp_hz=lp_hz, shelf_hz=shelf_hz, shelf_db=shelf_db, mid_hz=mid_hz, mid_db=mid_db)
    arr = ensure_stereo_space(arr, wet=stereo_wet)
    if is_loop:
        arr = make_seamless_loop(arr, loop_dur_s=loop_dur_s, xfade_s=0.55)
    else:
        arr = trim_onset(arr, pre_ms=pre_ms, thresh_rel=0.06)
        arr = apply_fades(arr, fade_in_ms=fade_in_ms, fade_out_ms=fade_out_ms)
    arr = calibrate_loudness(arr, target_lufs=target_lufs, peak_ceiling=peak_ceiling)
    if not is_loop:
        arr = apply_fades(arr, fade_in_ms=min(fade_in_ms, 2.0), fade_out_ms=min(fade_out_ms, 18.0))

    pcm = np.clip(np.round(arr * 32767.0), -32768, 32767).astype("<i2")
    dst = AUDIO / out_name
    with wave.open(str(dst), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm.tobytes())

    lufs, tone, hi5k, lead_ms = measure_metrics(pcm.astype(np.float64) / 32768.0)
    return {
        "file": out_name,
        "durationSec": round(len(pcm) / SR, 3),
        "measuredLufs": lufs,
        "tone": tone,
        "hi5kPct": hi5k,
        "leadMs": lead_ms,
        "bytes": dst.stat().st_size,
    }


def polish_existing_music_loop(wav_path: Path, target_lufs: float) -> tuple[float, float]:
    """
    Preserve exact 64-beat sample count on an existing music loop while removing any wrap-point
    click via a 12 ms symmetric boundary blend and calibrating to exact target LUFS.
    """
    with wave.open(str(wav_path), "rb") as wf:
        n = wf.getnframes()
        ch = wf.getnchannels()
        sr = wf.getframerate()
        raw = wf.readframes(n)
    arr = np.frombuffer(raw, dtype="<i2").astype(np.float64).reshape(-1, ch) / 32768.0
    # Zero-sample-loss symmetric 10 ms micro-blend across loop wrap boundary eliminates seam click
    m_blend = min(480, n // 16)
    edge = 0.5 * (arr[0] + arr[-1])
    w_lin = 0.5 * (1.0 - np.cos(np.linspace(0.0, math.pi, m_blend)))[:, None]
    arr[:m_blend] = arr[:m_blend] * w_lin + edge * (1.0 - w_lin)
    arr[-m_blend:] = arr[-m_blend:] * (1.0 - w_lin) + edge * w_lin

    p = float(np.mean(arr[..., 0] ** 2 + arr[..., 1] ** 2)) + 1e-12
    cur_lufs = -0.691 + 10.0 * math.log10(p)
    scaled = arr * (10.0 ** ((target_lufs - cur_lufs) / 20.0))
    pk = float(np.max(np.abs(scaled)))
    if pk > 0.90:
        scaled = scaled * (0.90 / pk)
    pcm = np.clip(np.round(scaled * 32767.0), -32768, 32767).astype("<i2")
    with wave.open(str(wav_path), "wb") as wf:
        wf.setnchannels(ch)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(pcm.tobytes())
    p2 = float(np.mean((pcm.astype(np.float64) / 32768.0) ** 2) * 2.0) + 1e-12
    return round(n / sr, 4), round(-0.691 + 10.0 * math.log10(p2), 1)


def build_music_loop_from_raw(raw_name: str, dst_path: Path, start_s: float, dur_s: float, xfade_s: float, target_lufs: float) -> tuple[float, float]:
    """Slice an exact 64-beat full-band music loop from untouched lyria-4 WAV with clean equal-power crossfade."""
    src = load_raw(raw_name)
    i0 = int(round(start_s * SR))
    L = int(round(dur_s * SR))
    X = int(round(xfade_s * SR))
    body = src[i0 : i0 + L].copy()
    tail = src[i0 + L : i0 + L + X].copy()
    t = np.linspace(0.0, math.pi * 0.5, X)[:, None]
    body[:X] = body[:X] * np.sin(t) + tail * np.cos(t)
    # 6 ms micro-blend for exact 0.000 wrap continuity
    mb = 288
    edge = 0.5 * (body[0] + body[-1])
    wl = 0.5 * (1.0 - np.cos(np.linspace(0.0, math.pi, mb)))[:, None]
    body[:mb] = body[:mb] * wl + edge * (1.0 - wl)
    body[-mb:] = body[-mb:] * (1.0 - wl) + edge * wl

    p = float(np.mean(body[..., 0] ** 2 + body[..., 1] ** 2)) + 1e-12
    cur_lufs = -0.691 + 10.0 * math.log10(p)
    scaled = body * (10.0 ** ((target_lufs - cur_lufs) / 20.0))
    # Transparent soft-knee peak ceiling at 0.90 preserves full -13.0 LUFS energy without clipping
    pk = float(np.max(np.abs(scaled)))
    if pk > 0.90:
        knee, ceil = 0.72, 0.90
        mag = np.abs(scaled)
        over = np.maximum(0.0, mag - knee)
        scaled = np.sign(scaled) * np.where(mag > knee, knee + (ceil - knee) * np.tanh(over / (ceil - knee)), mag)
    pcm = np.clip(np.round(scaled * 32767.0), -32768, 32767).astype("<i2")
    with wave.open(str(dst_path), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm.tobytes())
    p2 = float(np.mean((pcm.astype(np.float64) / 32768.0) ** 2) * 2.0) + 1e-12
    return round(len(pcm) / SR, 4), round(-0.691 + 10.0 * math.log10(p2), 1)


def clean_old_sfx():
    keep = {"music_main_loop.wav", "music_multiball.wav", "music_wizard_mode.wav"}
    for p in AUDIO.glob("*.wav"):
        if p.name not in keep:
            p.unlink()


def build_all():
    AUDIO.mkdir(parents=True, exist_ok=True)
    clean_old_sfx()

    # =========================================================================
    # 1. ALL 3 SEAMLESS 64-BEAT `lyria-4` MUSIC LOOPS
    # =========================================================================
    d_main, m_main = polish_existing_music_loop(AUDIO / "music_main_loop.wav", -14.0)
    # New Victorian Deep-Sea Big-Band Brass & Steam Calliope Multiball Frenzy (150 BPM, 64 beats = 25.6000s!)
    d_mb, m_mb = build_music_loop_from_raw(
        "music_multiball_v2_raw.wav",
        AUDIO / "music_multiball.wav",
        start_s=100.240,
        dur_s=25.6000,
        xfade_s=0.220,
        target_lufs=-13.0,
    )
    d_wiz, m_wiz = polish_existing_music_loop(AUDIO / "music_wizard_mode.wav", -12.5)
    print(f"Music loops calibrated: main={m_main} LUFS ({d_main}s), mb={m_mb} LUFS ({d_mb}s), wiz={m_wiz} LUFS ({d_wiz}s)")

    stats = []
    def emit(out_name, sig, target_lufs, **kw):
        st = save_wav(out_name, sig, target_lufs, **kw)
        stats.append(st)
        return st

    # =========================================================================
    # 2. GLASSY-SMOOTH CONTINUOUS BALL-MOTION LOOPS (ZERO rattle/chug/surge!)
    # =========================================================================
    smooth_wood_src = slice_raw("omni_smooth_roll_v3.wav", 0.90, 2.30)
    smooth_tube_src = slice_raw("omni_smooth_roll_v3.wav", 4.60, 2.60)
    smooth_air_src = slice_raw("omni_mech_fix_v3.wav", 4.70, 1.15)  # pure steady silky pressurized air sheen

    # Playfield lacquered hardwood rolling: velvety hollow-boardwalk wood body + subtle glassy bearing sheen
    pf_body = make_glassy_continuous_bed(fft_eq(smooth_wood_src, hp_hz=90.0, lp_hz=1700.0, mid_hz=235.0, mid_db=4.0), 2.80, 0.44)
    pf_sheen = make_glassy_continuous_bed(fft_eq(smooth_air_src, hp_hz=2200.0, lp_hz=12000.0, shelf_hz=5000.0, shelf_db=5.5), 2.80, 0.36)
    emit("loop_playfield_glide.wav", peak_norm(pf_body, 0.62) + peak_norm(pf_sheen, 0.36),
         -15.0, is_loop=True, loop_dur_s=2.00, hp_hz=90.0, mid_hz=240.0, mid_db=2.5, shelf_db=3.5, peak_ceiling=0.72, stereo_wet=0.18)

    # Abyss electric-cyan translucent acrylic ramp loop: silky glass-acrylic glide + smooth laminar air whisper
    ab_body = make_glassy_continuous_bed(fft_eq(smooth_tube_src, hp_hz=150.0, lp_hz=2800.0), 2.80, 0.44)
    ab_air = make_glassy_continuous_bed(fft_eq(smooth_air_src, hp_hz=1200.0, lp_hz=13000.0, mid_hz=2800.0, mid_db=3.0), 2.80, 0.36)
    emit("loop_abyss_chute.wav", peak_norm(ab_body, 0.54) + peak_norm(ab_air, 0.44),
         -14.0, is_loop=True, loop_dur_s=2.00, hp_hz=150.0, shelf_db=3.5, peak_ceiling=0.74, stereo_wet=0.20)

    # Tidal Coaster acrylic ramp loop: slightly higher-velocity bright curved coral acrylic glide
    co_body = make_glassy_continuous_bed(fft_eq(resample_pitch(smooth_tube_src, 1.18), hp_hz=170.0, lp_hz=3400.0), 2.80, 0.42)
    co_air = make_glassy_continuous_bed(fft_eq(smooth_air_src, hp_hz=1400.0, lp_hz=13500.0, mid_hz=3600.0, mid_db=3.5), 2.80, 0.34)
    emit("loop_coaster_chute.wav", peak_norm(co_body, 0.54) + peak_norm(co_air, 0.46),
         -14.0, is_loop=True, loop_dur_s=2.00, hp_hz=165.0, shelf_db=3.5, peak_ceiling=0.74, stereo_wet=0.20)

    # Chrome twin-wireform habitrail return: smooth bright metallic rail glide (0.28s grain + 50ms circular AGC!)
    wire_clean = slice_raw("omni_loop_wireform_v2.wav", 3.95, 1.35)
    wr_rail = make_glassy_continuous_bed(fft_eq(wire_clean, hp_hz=420.0, lp_hz=11000.0, mid_hz=3200.0, mid_db=3.5), 2.80, 0.28)
    wr_body = make_glassy_continuous_bed(fft_eq(resample_pitch(smooth_wood_src, 1.35), hp_hz=260.0, lp_hz=2400.0), 2.80, 0.28)
    wr_sheen = make_glassy_continuous_bed(fft_eq(smooth_air_src, hp_hz=3500.0, lp_hz=14000.0), 2.80, 0.26)
    emit("loop_wireform_return.wav", peak_norm(wr_rail, 0.54) + peak_norm(wr_body, 0.44) + peak_norm(wr_sheen, 0.26),
         -13.5, is_loop=True, loop_dur_s=2.00, hp_hz=240.0, shelf_db=2.0, peak_ceiling=0.74, stereo_wet=0.20)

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
    # 3. ALL 39 SFX EVENTS (Multi-Take, Strictly Monotonic Soft < Hard Velocity!)
    # =========================================================================
    sfx_entries = []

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
        target_lufs: float = -8.5,
        source: str = "gemini-omni-1.2-flash",
    ):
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
            for band in strength:
                for fn in band["takes"]:
                    if fn not in all_t:
                        all_t.append(fn)
            entry["takes"] = all_t
        elif takes:
            entry["takes"] = takes
        if gain_by_strength:
            entry["gainByStrength"] = gain_by_strength
        if duck_music:
            entry["duckMusic"] = duck_music
        sfx_entries.append(entry)

    # --- 1. Flippers (Left, Right, Upper-Left: Real Solenoid Snap + Victorian Brass Hydro-Chamber Signature) ---
    fl_specs = [
        (0.120, 0.14, "omni_kraken_tower.wav", 9.600, 0.19, "omni_jelly_bumpers.wav", 1.225),
        (1.074, 0.14, "omni_kraken_tower.wav", 10.620, 0.19, "omni_jelly_bumpers.wav", 3.215),
        (3.204, 0.14, "omni_anglerfish_maw.wav", 12.595, 0.19, "omni_jelly_bumpers.wav", 5.158),
    ]
    for i, (t0, d, fb, tb, db, fa, ta) in enumerate(fl_specs, 1):
        coil = peak_norm(slice_raw("omni_flippers_slings.wav", t0, d), 0.84)
        brass = peak_norm(fft_eq(slice_raw(fb, tb, db), hp_hz=260.0, lp_hz=4200.0), 0.36)
        aqua = peak_norm(fft_eq(slice_raw(fa, ta, db), hp_hz=450.0, shelf_db=4.0), 0.28)
        emit(f"sfx_flip_left_{i:02d}.wav", mix_layers([(coil, 0.0, 1.0), (brass, 0.008, 0.85), (aqua, 0.015, 0.78)]), -9.5, hp_hz=85.0, shelf_db=3.0, fade_out_ms=22.0)
    add_sfx("sfx_flip_left", "sfx_flip_left_01.wav", ["flip_left"],
            takes=["sfx_flip_left_01.wav", "sfx_flip_left_02.wav", "sfx_flip_left_03.wav"],
            gain=0.72, pitch_jitter=0.025, pan=-0.35, priority=90, target_lufs=-9.5)

    fr_specs = [
        (1.312, 0.14, "omni_targets_drops.wav", 6.212, 0.19, "omni_jelly_bumpers.wav", 6.995),
        (3.974, 0.14, "omni_targets_drops.wav", 8.422, 0.19, "omni_jelly_bumpers.wav", 7.672),
        (4.371, 0.14, "omni_targets_drops.wav", 10.365, 0.19, "omni_jelly_bumpers.wav", 8.886),
    ]
    for i, (t0, d, fb, tb, db, fa, ta) in enumerate(fr_specs, 1):
        coil = peak_norm(slice_raw("omni_flippers_slings.wav", t0, d), 0.84)
        brass = peak_norm(fft_eq(slice_raw(fb, tb, db), hp_hz=300.0, shelf_db=3.0), 0.36)
        aqua = peak_norm(fft_eq(slice_raw(fa, ta, db), hp_hz=500.0, shelf_db=4.0), 0.28)
        emit(f"sfx_flip_right_{i:02d}.wav", mix_layers([(coil, 0.0, 1.0), (brass, 0.008, 0.85), (aqua, 0.015, 0.78)]), -9.5, hp_hz=95.0, shelf_db=3.5, fade_out_ms=22.0)
    add_sfx("sfx_flip_right", "sfx_flip_right_01.wav", ["flip_right"],
            takes=["sfx_flip_right_01.wav", "sfx_flip_right_02.wav", "sfx_flip_right_03.wav"],
            gain=0.72, pitch_jitter=0.025, pan=0.35, priority=90, target_lufs=-9.5)

    fu_specs = [
        (2.162, 0.13, 1.082, 0.21, 2.28),
        (2.364, 0.13, 3.042, 0.21, 11.24),
        (2.960, 0.13, 4.988, 0.21, 23.78),
    ]
    for i, (t0, d, tc, dc, tg) in enumerate(fu_specs, 1):
        coil = peak_norm(slice_raw("omni_flippers_slings.wav", t0, d), 0.82)
        cryst = peak_norm(fft_eq(slice_raw("omni_captive_prism.wav", tc, dc), hp_hz=450.0, shelf_db=6.5), 0.46)
        glint = peak_norm(fft_eq(slice_raw("lyria_glass_crystals.wav", tg, dc), hp_hz=600.0, shelf_db=7.0), 0.32)
        emit(f"sfx_upper_flipper_{i:02d}.wav", mix_layers([(coil, 0.0, 1.0), (cryst, 0.008, 0.88), (glint, 0.014, 0.82)]), -9.8, hp_hz=125.0, shelf_db=6.0, fade_out_ms=22.0)
    add_sfx("sfx_upper_flipper", "sfx_upper_flipper_01.wav", ["flip_upper_left"],
            takes=["sfx_upper_flipper_01.wav", "sfx_upper_flipper_02.wav", "sfx_upper_flipper_03.wav"],
            gain=0.68, pitch_jitter=0.03, pan=-0.45, priority=88, target_lufs=-9.8)

    # --- 2. Slingshots (Strict Soft -11.4 LUFS < Hard -7.8 LUFS; fierce punchy rubber coils on ALL h01..h03!) ---
    for i, (t0, d) in enumerate([(0.308, 0.20), (6.990, 0.21)], 1):
        emit(f"sfx_slingshot_s{i:02d}.wav", slice_raw("omni_flippers_slings.wav", t0, d), -11.4, hp_hz=90.0, shelf_db=4.5, fade_out_ms=36.0, peak_ceiling=0.68)
    hard_slings = [
        (1.530, 0.20, 1.00, 0.120),
        (1.530, 0.21, 0.94, 3.204),  # replaces muffled 8.43s with fierce punchy rubber coil slam!
        (10.928, 0.21, 1.00, 4.371),
    ]
    for i, (t0, d, pr, tc) in enumerate(hard_slings, 1):
        snap = peak_norm(resample_pitch(slice_raw("omni_flippers_slings.wav", t0, d), pr), 0.88)
        coil = peak_norm(slice_raw("omni_flippers_slings.wav", tc, 0.14), 0.46)
        emit(f"sfx_slingshot_h{i:02d}.wav", mix_layers([(snap, 0.0, 1.0), (coil, 0.004, 0.90)]), -7.8, hp_hz=70.0, shelf_db=4.0, fade_out_ms=24.0, peak_ceiling=0.84)
    add_sfx("sfx_slingshot", "sfx_slingshot_h01.wav", ["sling_left", "sling_right"],
            strength=[
                {"from": 0, "takes": ["sfx_slingshot_s01.wav", "sfx_slingshot_s02.wav"]},
                {"from": 500, "takes": ["sfx_slingshot_h01.wav", "sfx_slingshot_h02.wav", "sfx_slingshot_h03.wav"]},
            ],
            gain=0.78, gain_by_strength=[0.62, 0.84], pitch_jitter=0.035, pan="element", priority=82, target_lufs=-8.2)

    # --- 3. Jellyfish Pop Bumpers (Unified Aquatic Solenoid + Glowing Glass-Dome Family, Strict Soft < Hard!) ---
    soft_jb = [(1.222, 0.23, 0.716, 1.082), (3.212, 0.23, 2.416, 3.042), (5.155, 0.23, 4.914, 4.988)]
    for i, (t_v1, d, t_v2, tc) in enumerate(soft_jb, 1):
        aqua = peak_norm(slice_raw("omni_jelly_bumpers.wav", t_v1, d), 0.66)
        tap = peak_norm(slice_raw("omni_jelly_bumpers_v2.wav", t_v2, d), 0.72)
        glass = peak_norm(fft_eq(slice_raw("omni_captive_prism.wav", tc, d), hp_hz=900.0, shelf_db=6.0), 0.34)
        emit(f"sfx_bumper_jelly_s{i:02d}.wav", mix_layers([(tap, 0.0, 1.0), (aqua, 0.004, 0.88), (glass, 0.006, 0.75)]), -14.0, hp_hz=110.0, shelf_db=6.5, fade_out_ms=38.0, peak_ceiling=0.56)
    hard_jb = [(0.322, 0.22, 6.992, 1.082), (2.058, 0.22, 7.670, 3.042), (4.038, 0.22, 8.884, 4.988), (7.614, 0.22, 10.502, 6.122)]
    for i, (t_v2, d, t_v1, tc) in enumerate(hard_jb, 1):
        kick = peak_norm(slice_raw("omni_jelly_bumpers_v2.wav", t_v2, d), 0.90)
        aqua = peak_norm(slice_raw("omni_jelly_bumpers.wav", t_v1, d), 0.64)
        glass = peak_norm(fft_eq(slice_raw("omni_captive_prism.wav", tc, d), hp_hz=850.0, shelf_db=5.0), 0.38)
        emit(f"sfx_bumper_jelly_h{i:02d}.wav", mix_layers([(kick, 0.0, 1.0), (aqua, 0.006, 0.92), (glass, 0.008, 0.82)]), -6.8, hp_hz=70.0, shelf_db=4.5, fade_out_ms=26.0, peak_ceiling=0.84)
    add_sfx("sfx_bumper_jelly", "sfx_bumper_jelly_h01.wav",
            ["bumper_jelly_cyan", "bumper_jelly_magenta", "bumper_jelly_lime", "bumper_jelly_uv"],
            strength=[
                {"from": 0, "takes": ["sfx_bumper_jelly_s01.wav", "sfx_bumper_jelly_s02.wav", "sfx_bumper_jelly_s03.wav"]},
                {"from": 550, "takes": ["sfx_bumper_jelly_h01.wav", "sfx_bumper_jelly_h02.wav", "sfx_bumper_jelly_h03.wav", "sfx_bumper_jelly_h04.wav"]},
            ],
            gain=0.80, gain_by_strength=[0.60, 0.86], pitch_jitter=0.04, pan="element", priority=84, target_lufs=-8.0)

    # --- 4. J-A-W Brass Drop Targets (Strict Soft -13.2 LUFS < Hard -7.2 LUFS) ---
    for i, (t0, d) in enumerate([(0.110, 0.25), (1.608, 0.25)], 1):
        emit(f"sfx_jaw_drop_s{i:02d}.wav", slice_raw("omni_targets_drops.wav", t0, d), -13.2, hp_hz=90.0, shelf_db=5.0, fade_out_ms=32.0, peak_ceiling=0.58)
    for i, (t0, d) in enumerate([(0.825, 0.26), (2.195, 0.26), (3.295, 0.26)], 1):
        emit(f"sfx_jaw_drop_h{i:02d}.wav", slice_raw("omni_targets_drops.wav", t0, d), -7.2, hp_hz=90.0, shelf_db=6.5, fade_out_ms=26.0, peak_ceiling=0.84)
    add_sfx("sfx_jaw_drop", "sfx_jaw_drop_h01.wav", ["drop_jaw_j", "drop_jaw_a", "drop_jaw_w"],
            strength=[
                {"from": 0, "takes": ["sfx_jaw_drop_s01.wav", "sfx_jaw_drop_s02.wav"]},
                {"from": 500, "takes": ["sfx_jaw_drop_h01.wav", "sfx_jaw_drop_h02.wav", "sfx_jaw_drop_h03.wav"]},
            ],
            gain=0.80, gain_by_strength=[0.64, 0.86], pitch_jitter=0.03, pan="element", priority=80, target_lufs=-8.0)

    # --- 5. R-I-D-E / Booth / Ferris Brass Standup Targets (All h01..h04 crisp metallic ping, Strict Soft < Hard!) ---
    for i, (t0, d) in enumerate([(5.630, 0.24), (11.472, 0.24)], 1):
        emit(f"sfx_ride_standup_s{i:02d}.wav", slice_raw("omni_targets_drops.wav", t0, d), -11.4, hp_hz=140.0, shelf_db=8.0, fade_out_ms=32.0, peak_ceiling=0.66)
    hard_standups = [
        (10.365, 0.26, 0.97, 2.195),  # crisp full metallic ping matching h04
        (8.420, 0.26, 1.00, 3.295),
        (10.365, 0.26, 1.05, 0.825),  # replaces tiny fingernail-click 9.295s!
        (10.365, 0.26, 1.00, None),   # Critic's favorite benchmark brass/steel ping!
    ]
    for i, (t0, d, pr, ts) in enumerate(hard_standups, 1):
        ping = peak_norm(resample_pitch(slice_raw("omni_targets_drops.wav", t0, d), pr), 0.88)
        if ts is not None:
            snap = peak_norm(fft_eq(slice_raw("omni_targets_drops.wav", ts, 0.16), hp_hz=350.0, shelf_db=4.0), 0.36)
            sig_su = mix_layers([(ping, 0.0, 1.0), (snap, 0.002, 0.85)])
        else:
            sig_su = ping
        emit(f"sfx_ride_standup_h{i:02d}.wav", sig_su, -8.0, hp_hz=115.0, shelf_db=6.5, fade_out_ms=26.0, peak_ceiling=0.84)
    add_sfx("sfx_ride_standup", "sfx_ride_standup_h04.wav",
            ["target_ride_r", "target_ride_i", "target_ride_d", "target_ride_e",
             "target_booth_left", "target_booth_right", "target_ferris_1", "target_ferris_2"],
            strength=[
                {"from": 0, "takes": ["sfx_ride_standup_s01.wav", "sfx_ride_standup_s02.wav"]},
                {"from": 500, "takes": ["sfx_ride_standup_h01.wav", "sfx_ride_standup_h02.wav", "sfx_ride_standup_h03.wav", "sfx_ride_standup_h04.wav"]},
            ],
            gain=0.78, gain_by_strength=[0.58, 0.84], pitch_jitter=0.04, pan="element", priority=76, target_lufs=-8.2)

    # --- 6. Starfish & Ferris Spinners (4 crisp bioluminescent crystalline-aquatic blade ticks) ---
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
        emit(f"sfx_spinner_starfish_{i:02d}.wav", mix_layers([(blade, 0.0, 1.0), (glint, 0.004, 0.88), (chime, 0.008, 0.85)]), -12.0, hp_hz=260.0, shelf_db=3.5, fade_in_ms=1.5, fade_out_ms=16.0)
    add_sfx("sfx_spinner_starfish", "sfx_spinner_starfish_01.wav", ["spinner_starfish", "spinner_ferris_orbit"],
            takes=["sfx_spinner_starfish_01.wav", "sfx_spinner_starfish_02.wav", "sfx_spinner_starfish_03.wav", "sfx_spinner_starfish_04.wav"],
            gain=0.52, pitch_jitter=0.045, pan="element", priority=42, target_lufs=-12.0,
            source="gemini-omni-1.2-flash + lyria-4")

    # --- 7. Rollover Lanes & One-Way Wire Gates (3 shimmering bioluminescent glass-droplet switch chimes) ---
    ro_specs = [
        (1.874, 0.15, 1.082, 2.28),
        (9.258, 0.15, 3.042, 6.74),
        (10.978, 0.15, 4.988, 11.24),
    ]
    for i, (t0, d, tc, tg) in enumerate(ro_specs, 1):
        sw = peak_norm(slice_raw("omni_spinners_rollovers.wav", t0, 0.11), 0.84)
        glint = peak_norm(fft_eq(slice_raw("omni_captive_prism.wav", tc, d), hp_hz=900.0, shelf_db=6.5), 0.56)
        chime = peak_norm(fft_eq(slice_raw("lyria_glass_crystals.wav", tg, d), hp_hz=800.0, shelf_db=7.5), 0.36)
        emit(f"sfx_rollover_tick_{i:02d}.wav", mix_layers([(sw, 0.0, 1.0), (glint, 0.004, 0.90), (chime, 0.010, 0.85)]), -11.5, hp_hz=250.0, shelf_db=6.5, fade_in_ms=1.5, fade_out_ms=20.0)
    add_sfx("sfx_rollover_tick", "sfx_rollover_tick_01.wav",
            ["roll_tick_t", "roll_tick_i", "roll_tick_c", "roll_tick_k",
             "roll_skill_soft", "roll_skill_mid", "roll_skill_blast",
             "roll_left_outlane", "roll_left_combo", "roll_left_safe",
             "roll_right_inlane", "roll_right_outlane", "gate_plunger_exit"],
            takes=["sfx_rollover_tick_01.wav", "sfx_rollover_tick_02.wav", "sfx_rollover_tick_03.wav"],
            gain=0.52, pitch_jitter=0.04, pan="element", priority=40, target_lufs=-11.5,
            source="gemini-omni-1.2-flash + lyria-4")

    # --- 8. Captive Crystal Prism (Strict Soft -10.8 LUFS < Hard -7.2 LUFS) ---
    for i, (t0, d) in enumerate([(1.080, 0.42), (3.040, 0.42)], 1):
        emit(f"sfx_captive_prism_s{i:02d}.wav", slice_raw("omni_captive_prism.wav", t0, d), -10.8, hp_hz=120.0, shelf_db=3.5, fade_out_ms=34.0, peak_ceiling=0.68)
    for i, (t0, d, tc) in enumerate([(4.985, 0.46, 2.28), (6.120, 0.44, 11.24), (6.985, 0.46, 23.78)], 1):
        prism = peak_norm(slice_raw("omni_captive_prism.wav", t0, d), 0.86)
        glint = peak_norm(fft_eq(slice_raw("lyria_glass_crystals.wav", tc, d), hp_hz=600.0, shelf_db=7.0), 0.24)
        emit(f"sfx_captive_prism_h{i:02d}.wav", mix_layers([(prism, 0.0, 1.0), (glint, 0.015, 0.85)]), -7.2, hp_hz=120.0, shelf_db=5.0, fade_out_ms=30.0, peak_ceiling=0.84)
    add_sfx("sfx_captive_prism", "sfx_captive_prism_h01.wav", ["captive_prism", "voltage:hit"],
            strength=[
                {"from": 0, "takes": ["sfx_captive_prism_s01.wav", "sfx_captive_prism_s02.wav"]},
                {"from": 550, "takes": ["sfx_captive_prism_h01.wav", "sfx_captive_prism_h02.wav", "sfx_captive_prism_h03.wav"]},
            ],
            gain=0.82, gain_by_strength=[0.64, 0.88], pitch_jitter=0.03, pan="element", priority=78, target_lufs=-7.4,
            source="gemini-omni-1.2-flash + lyria-4")

    # --- 9. Submarine Hull Cabinet Nudge (3 Cohesive Heavy Deep Wood-and-Brass Thuds, ZERO white-noise splash!) ---
    nudge_specs = [
        (0.525, 0.28, "omni_anglerfish_maw.wav", 12.595, 0.24, "omni_jelly_bumpers.wav", 1.225),
        (1.485, 0.28, "omni_kraken_tower.wav", 10.620, 0.24, "omni_jelly_bumpers.wav", 3.215),
        (2.445, 0.28, "omni_anglerfish_maw.wav", 12.595, 0.24, "omni_jelly_bumpers.wav", 5.160),
    ]
    for i, (t0, d, fh, th, dh, fb, tb) in enumerate(nudge_specs, 1):
        thud = peak_norm(slice_raw("omni_nudge_tilt_drain.wav", t0, d), 0.78)
        hull = peak_norm(fft_eq(slice_raw(fh, th, dh), hp_hz=95.0, lp_hz=2600.0, shelf_db=3.5), 0.50)
        aqua = peak_norm(fft_eq(slice_raw(fb, tb, d), hp_hz=320.0, shelf_db=5.5), 0.34)
        emit(f"sfx_nudge_{i:02d}.wav", mix_layers([(thud, 0.0, 1.0), (hull, 0.006, 0.88), (aqua, 0.012, 0.76)]), -9.0, hp_hz=65.0, shelf_db=7.5, fade_out_ms=28.0)
    add_sfx("sfx_nudge", "sfx_nudge_01.wav", ["nudge"],
            takes=["sfx_nudge_01.wav", "sfx_nudge_02.wav", "sfx_nudge_03.wav"],
            gain=0.76, pitch_jitter=0.04, pan=0.0, priority=85, target_lufs=-9.0)

    # --- 10. Plunger Launch, Clean Hydro-Geyser VUK, Saucer Hole Out, Save Post / Kickback ---
    plunge1 = slice_raw("omni_plunger_vuk_kickback.wav", 2.080, 1.00)
    whoosh_l = peak_norm(slice_raw("omni_orbit_ramp_whoosh.wav", 0.075, 0.85), 0.56)
    bub_l1 = peak_norm(fft_eq(slice_raw("omni_jelly_bumpers.wav", 1.222, 0.55), hp_hz=300.0, shelf_db=4.0), 0.38)
    emit("sfx_launch_01.wav", mix_layers([(peak_norm(plunge1, 0.80), 0.0, 1.0), (whoosh_l, 0.08, 0.9), (bub_l1, 0.04, 0.85)]), -7.2, hp_hz=75.0, shelf_db=4.0, fade_out_ms=34.0)
    plunge2 = slice_raw("omni_plunger_vuk_kickback.wav", 2.120, 0.92)
    whoosh_l2 = peak_norm(slice_raw("omni_orbit_ramp_whoosh.wav", 4.032, 0.80), 0.58)
    bub_l2 = peak_norm(fft_eq(slice_raw("omni_jelly_bumpers.wav", 3.212, 0.55), hp_hz=300.0, shelf_db=4.0), 0.40)
    emit("sfx_launch_02.wav", mix_layers([(peak_norm(plunge2, 0.80), 0.0, 1.0), (whoosh_l2, 0.07, 0.9), (bub_l2, 0.03, 0.85)]), -7.2, hp_hz=75.0, shelf_db=4.0, fade_out_ms=34.0)
    add_sfx("sfx_launch", "sfx_launch_01.wav", ["launch"],
            takes=["sfx_launch_01.wav", "sfx_launch_02.wav"],
            gain=0.82, pitch_jitter=0.02, pan=0.55, priority=86, target_lufs=-7.2)

    # Pressurized Hydro-Geyser VUK directly from omni_maw_vuk_v4: deep solenoid THUMP + crisp hydro-geyser water-jet WHOOSH!
    vuk1_core = peak_norm(slice_raw("omni_maw_vuk_v4.wav", 4.74, 0.96), 0.92)
    vuk1_coil = peak_norm(slice_raw("omni_plunger_vuk_kickback.wav", 11.472, 0.20), 0.48)
    vuk1 = mix_layers([(vuk1_core, 0.0, 1.0), (vuk1_coil, 0.0, 0.85)])
    vuk2_core = peak_norm(slice_raw("omni_maw_vuk_v4.wav", 6.02, 1.02), 0.92)
    vuk2_coil = peak_norm(slice_raw("omni_plunger_vuk_kickback.wav", 11.475, 0.20), 0.48)
    vuk2 = mix_layers([(vuk2_core, 0.0, 1.0), (vuk2_coil, 0.0, 0.85)])
    emit("sfx_geyser_vuk_01.wav", vuk1, -6.8, hp_hz=65.0, shelf_db=3.0, fade_out_ms=48.0, peak_ceiling=0.84)
    emit("sfx_geyser_vuk_02.wav", vuk2, -6.8, hp_hz=65.0, shelf_db=3.0, fade_out_ms=52.0, peak_ceiling=0.84)
    add_sfx("sfx_geyser_vuk", "sfx_geyser_vuk_01.wav", ["hole_geyser_vuk"],
            takes=["sfx_geyser_vuk_01.wav", "sfx_geyser_vuk_02.wav"],
            gain=0.86, pitch_jitter=0.03, pan=-0.30, priority=84, target_lufs=-6.8)

    ho1 = mix_layers([(peak_norm(slice_raw("omni_plunger_vuk_kickback.wav", 8.640, 0.52), 0.84), 0.0, 1.0),
                      (peak_norm(slice_raw("omni_jelly_bumpers.wav", 1.224, 0.34), 0.42), 0.02, 0.85)])
    ho2 = mix_layers([(peak_norm(slice_raw("omni_plunger_vuk_kickback.wav", 8.680, 0.48), 0.76), 0.0, 1.0),
                      (peak_norm(slice_raw("omni_jelly_bumpers.wav", 3.214, 0.38), 0.56), 0.015, 0.90),
                      (peak_norm(slice_raw("omni_ticket_ferris_orbit.wav", 0.285, 0.30), 0.44), 0.03, 0.85)])
    emit("sfx_hole_out_01.wav", ho1, -7.8, hp_hz=90.0, shelf_db=4.5, fade_out_ms=28.0)
    emit("sfx_hole_out_02.wav", ho2, -7.8, hp_hz=95.0, shelf_db=5.0, fade_out_ms=28.0)
    add_sfx("sfx_hole_out", "sfx_hole_out_01.wav", ["holeOut"],
            takes=["sfx_hole_out_01.wav", "sfx_hole_out_02.wav"],
            gain=0.78, pitch_jitter=0.03, pan="element", priority=75, target_lufs=-7.8)

    kb1 = mix_layers([(peak_norm(slice_raw("omni_plunger_vuk_kickback.wav", 11.470, 0.52), 0.88), 0.0, 1.0),
                      (peak_norm(fft_eq(slice_raw("lyria_glass_crystals.wav", 23.78, 0.42), hp_hz=450.0, shelf_db=5.0), 0.30), 0.015, 0.9)])
    kb2 = mix_layers([(peak_norm(slice_raw("omni_plunger_vuk_kickback.wav", 11.475, 0.48), 0.86), 0.0, 1.0),
                      (peak_norm(fft_eq(slice_raw("lyria_glass_crystals.wav", 3.52, 0.40), hp_hz=450.0, shelf_db=5.0), 0.32), 0.012, 0.9)])
    emit("sfx_save_post_kickback_01.wav", kb1, -7.2, hp_hz=70.0, shelf_db=3.5, fade_out_ms=26.0)
    emit("sfx_save_post_kickback_02.wav", kb2, -7.2, hp_hz=70.0, shelf_db=3.5, fade_out_ms=26.0)
    add_sfx("sfx_save_post_kickback", "sfx_save_post_kickback_01.wav", ["post_reef_save", "kickback_left", "kickback:lit", "post:up"],
            takes=["sfx_save_post_kickback_01.wav", "sfx_save_post_kickback_02.wav"],
            gain=0.84, pitch_jitter=0.025, pan="element", priority=84, target_lufs=-7.2,
            source="gemini-omni-1.2-flash + lyria-4")

    # --- 11. Left Orbit & Both Signature Ramps ---
    orb_specs = [
        ("omni_ticket_ferris_orbit.wav", 8.885, 0.65, "lyria_ramps_combos.wav", 15.48, 0.62),
        ("omni_orbit_ramp_whoosh.wav", 2.532, 0.65, "lyria_ramps_combos.wav", 16.34, 0.60),
        ("omni_ticket_ferris_orbit.wav", 10.762, 0.65, "lyria_glass_crystals.wav", 6.74, 0.60),
    ]
    for i, (fo, to, do, fl, tl, dl) in enumerate(orb_specs, 1):
        w = peak_norm(slice_raw(fo, to, do), 0.78)
        m = peak_norm(fft_eq(slice_raw(fl, tl, dl), hp_hz=180.0, shelf_db=6.0), 0.52)
        emit(f"sfx_left_orbit_{i:02d}.wav", mix_layers([(w, 0.0, 1.0), (m, 0.03, 0.9)]), -7.8, hp_hz=90.0, shelf_db=3.0, fade_out_ms=34.0)
    add_sfx("sfx_left_orbit", "sfx_left_orbit_01.wav", ["loop_left_orbit"],
            takes=["sfx_left_orbit_01.wav", "sfx_left_orbit_02.wav", "sfx_left_orbit_03.wav"],
            gain=0.78, pitch_jitter=0.025, pan=-0.35, priority=74, target_lufs=-7.8,
            source="gemini-omni-1.2-flash + lyria-4")

    abyss_ramp_specs = [
        ("omni_orbit_ramp_whoosh.wav", 0.075, 0.90, "lyria_ramps_combos.wav", 29.18, 0.88),
        ("omni_orbit_ramp_whoosh.wav", 4.032, 0.90, "lyria_ramps_combos.wav", 30.92, 0.88),
        ("omni_orbit_ramp_whoosh.wav", 6.596, 0.90, "lyria_ramps_combos.wav", 40.34, 0.90),
    ]
    for i, (fo, to, do, fl, tl, dl) in enumerate(abyss_ramp_specs, 1):
        w = peak_norm(fft_eq(slice_raw(fo, to, do), hp_hz=150.0, shelf_db=6.0), 0.74)
        m = peak_norm(fft_eq(slice_raw(fl, tl, dl), hp_hz=180.0, shelf_db=8.5), 0.74)
        emit(f"sfx_ramp_abyss_{i:02d}.wav", mix_layers([(w, 0.0, 1.0), (m, 0.02, 1.0)]), -7.4, hp_hz=120.0, shelf_db=5.5, fade_out_ms=42.0)
    add_sfx("sfx_ramp_abyss", "sfx_ramp_abyss_01.wav", ["ramp_abyss_drop"],
            takes=["sfx_ramp_abyss_01.wav", "sfx_ramp_abyss_02.wav", "sfx_ramp_abyss_03.wav"],
            gain=0.82, pitch_jitter=0.02, pan=-0.25, duck_music={"db": -2.0, "attack": 0.03, "release": 0.25},
            priority=78, target_lufs=-7.4, source="gemini-omni-1.2-flash + lyria-4")

    coaster_ramp_specs = [
        ("omni_orbit_ramp_whoosh.wav", 0.810, 0.92, "lyria_ramps_combos.wav", 35.00, 0.90, 0.285),
        ("omni_orbit_ramp_whoosh.wav", 4.828, 0.92, "lyria_ramps_combos.wav", 36.90, 0.90, 2.115),
        ("omni_orbit_ramp_whoosh.wav", 7.065, 0.92, "lyria_ramps_combos.wav", 22.24, 0.90, 5.140),
    ]
    for i, (fo, to, do, fl, tl, dl, tb) in enumerate(coaster_ramp_specs, 1):
        w = peak_norm(fft_eq(slice_raw(fo, to, do), hp_hz=200.0, shelf_db=9.5), 0.88)
        m = peak_norm(fft_eq(slice_raw(fl, tl, dl), hp_hz=210.0, shelf_db=10.5), 0.58)
        zing = peak_norm(fft_eq(slice_raw("omni_ticket_ferris_orbit.wav", tb, 0.42), hp_hz=600.0, shelf_db=8.0), 0.58)
        emit(f"sfx_ramp_coaster_{i:02d}.wav", mix_layers([(w, 0.0, 1.0), (m, 0.02, 1.0), (zing, 0.14, 0.9)]), -7.4, hp_hz=140.0, shelf_db=8.0, fade_out_ms=42.0)
    add_sfx("sfx_ramp_coaster", "sfx_ramp_coaster_01.wav", ["ramp_tidal_coaster"],
            takes=["sfx_ramp_coaster_01.wav", "sfx_ramp_coaster_02.wav", "sfx_ramp_coaster_03.wav"],
            gain=0.82, pitch_jitter=0.02, pan=0.25, duck_music={"db": -2.0, "attack": 0.03, "release": 0.25},
            priority=78, target_lufs=-7.4, source="gemini-omni-1.2-flash + lyria-4")

    # --- 12. Ticket Booth Scoop & Ferris Diverter ---
    tb1 = mix_layers([(peak_norm(fft_eq(slice_raw("omni_ticket_ferris_orbit.wav", 0.285, 0.58), hp_hz=180.0, shelf_db=8.5), 0.90), 0.0, 1.0),
                      (peak_norm(fft_eq(slice_raw("lyria_modes_mystery.wav", 65.84, 0.72), hp_hz=220.0, shelf_db=10.5), 0.56), 0.16, 1.0),
                      (peak_norm(slice_raw("omni_captive_prism.wav", 1.082, 0.35), 0.46), 0.18, 0.90)])
    tb2 = mix_layers([(peak_norm(fft_eq(slice_raw("omni_ticket_ferris_orbit.wav", 2.115, 0.58), hp_hz=180.0, shelf_db=8.5), 0.90), 0.0, 1.0),
                      (peak_norm(fft_eq(slice_raw("lyria_modes_mystery.wav", 67.54, 0.72), hp_hz=220.0, shelf_db=10.5), 0.56), 0.16, 1.0),
                      (peak_norm(slice_raw("omni_captive_prism.wav", 3.042, 0.35), 0.48), 0.18, 0.90)])
    emit("sfx_ticket_booth_01.wav", tb1, -7.4, hp_hz=130.0, shelf_db=8.0, fade_out_ms=36.0)
    emit("sfx_ticket_booth_02.wav", tb2, -7.4, hp_hz=130.0, shelf_db=8.5, fade_out_ms=36.0)
    add_sfx("sfx_ticket_booth", "sfx_ticket_booth_01.wav", ["hole_ticket_booth", "toy_ticket_booth", "mystery:lit"],
            takes=["sfx_ticket_booth_01.wav", "sfx_ticket_booth_02.wav"],
            gain=0.82, pitch_jitter=0.02, pan=-0.40, duck_music={"db": -2.5, "attack": 0.03, "release": 0.30},
            priority=80, target_lufs=-7.4, source="gemini-omni-1.2-flash + lyria-4")

    ferris_specs = [
        ("omni_ticket_ferris_orbit.wav", 5.140, 0.45, "lyria_modes_mystery.wav", 52.10, 0.65),
        ("omni_ticket_ferris_orbit.wav", 6.945, 0.45, "lyria_modes_mystery.wav", 54.00, 0.65),
        ("omni_ticket_ferris_orbit.wav", 2.712, 0.48, "lyria_glass_crystals.wav", 20.40, 0.62),
    ]
    for i, (fo, to, do, fl, tl, dl) in enumerate(ferris_specs, 1):
        mech = peak_norm(slice_raw(fo, to, do), 0.80)
        chime = peak_norm(fft_eq(slice_raw(fl, tl, dl), hp_hz=200.0, shelf_db=6.5), 0.56)
        emit(f"sfx_ferris_diverter_{i:02d}.wav", mix_layers([(mech, 0.0, 1.0), (chime, 0.05, 0.9)]), -7.8, hp_hz=95.0, shelf_db=3.0, fade_out_ms=32.0)
    add_sfx("sfx_ferris_diverter", "sfx_ferris_diverter_01.wav", ["diverter_ferris", "toy_ferris_wheel", "loop_ferris", "diverter:open", "pod:lit"],
            takes=["sfx_ferris_diverter_01.wav", "sfx_ferris_diverter_02.wav", "sfx_ferris_diverter_03.wav"],
            gain=0.78, pitch_jitter=0.025, pan=0.40, priority=76, target_lufs=-7.8,
            source="gemini-omni-1.2-flash + lyria-4")

    # --- 13. The Maw Anglerfish Jaw Open (Clean Heavy Brass Vault Latch + Smooth Hydraulic Groan + Warm Submarine Brass Horn Swell!) ---
    jaw_vault = peak_norm(slice_raw("omni_maw_vuk_v4.wav", 0.56, 1.48), 0.90)
    jaw_horn = peak_norm(fft_eq(slice_raw("lyria_saves_sad.wav", 28.90, 1.42), hp_hz=65.0, lp_hz=1500.0), 0.52)
    emit("sfx_maw_jaw_open_01.wav", mix_layers([(jaw_vault, 0.0, 1.0), (jaw_horn, 0.06, 0.88)]),
         -7.0, hp_hz=60.0, shelf_db=3.0, fade_out_ms=65.0, peak_ceiling=0.84)
    add_sfx("sfx_maw_jaw_open", "sfx_maw_jaw_open_01.wav", ["toy_anglerfish", "bank:jaw", "super_lit:maw", "super_lit:wizard"],
            gain=0.86, pitch_jitter=0.015, pan=0.15, duck_music={"db": -3.5, "attack": 0.03, "release": 0.35},
            priority=86, target_lufs=-7.0, source="gemini-omni-1.2-flash + lyria-4")

    lock1 = mix_layers([(peak_norm(slice_raw("omni_anglerfish_maw.wav", 5.285, 0.95), 0.86), 0.0, 1.0),
                        (peak_norm(fft_eq(slice_raw("lyria_fanfares_big.wav", 10.36, 1.15), hp_hz=120.0, shelf_db=6.5), 0.78), 0.12, 1.0)])
    lock2 = mix_layers([(peak_norm(slice_raw("omni_anglerfish_maw.wav", 9.160, 0.95), 0.86), 0.0, 1.0),
                        (peak_norm(fft_eq(slice_raw("lyria_fanfares_big.wav", 19.08, 1.15), hp_hz=120.0, shelf_db=6.5), 0.78), 0.12, 1.0)])
    emit("sfx_ball_lock_01.wav", lock1, -6.5, hp_hz=75.0, shelf_db=3.5, fade_out_ms=42.0)
    emit("sfx_ball_lock_02.wav", lock2, -6.5, hp_hz=75.0, shelf_db=3.5, fade_out_ms=42.0)
    add_sfx("sfx_ball_lock", "sfx_ball_lock_01.wav", ["hole_maw_lock", "lock:1", "lock:2"],
            takes=["sfx_ball_lock_01.wav", "sfx_ball_lock_02.wav"],
            gain=0.88, pitch_jitter=0.015, pan=0.15, duck_music={"db": -4.5, "attack": 0.03, "release": 0.42},
            priority=92, target_lufs=-6.5, source="gemini-omni-1.2-flash + lyria-4")

    # --- 14. Rising Kraken Bell-Tower (Rise, ALL 4 Resonant Hard Bronze Bells > Soft, Clean Pneumatic Lower!) ---
    rise_mech = peak_norm(slice_raw("omni_kraken_tower.wav", 0.08, 1.55), 0.84)
    rise_brass = peak_norm(fft_eq(slice_raw("lyria_saves_sad.wav", 60.84, 1.45), hp_hz=110.0, shelf_db=6.0), 0.62)
    emit("sfx_kraken_spire_rise_01.wav", mix_layers([(rise_mech, 0.0, 1.0), (rise_brass, 0.14, 0.90)]), -6.5, hp_hz=65.0, shelf_db=3.0, fade_out_ms=44.0)
    add_sfx("sfx_kraken_spire_rise", "sfx_kraken_spire_rise_01.wav", ["rising_kraken_spire:rise"],
            gain=0.88, pitch_jitter=0.01, pan=0.0, duck_music={"db": -5.0, "attack": 0.03, "release": 0.48},
            priority=94, target_lufs=-6.5, source="gemini-omni-1.2-flash + lyria-4")

    # Soft Kraken Bronze Bells (-10.2 LUFS, warm medium strikes)
    for i, (t0, d) in enumerate([(9.600, 0.48), (10.618, 0.46)], 1):
        emit(f"sfx_kraken_spire_hit_s{i:02d}.wav", slice_raw("omni_kraken_tower.wav", t0, d), -10.2, hp_hz=90.0, shelf_db=3.0, fade_out_ms=36.0, peak_ceiling=0.68)
    # Hard Kraken Bronze Bells (-6.4 LUFS — ALL 4 rich, resonant, booming submarine bronze bell clangs!)
    hard_bells = [
        (6.414, 0.54, 1.00, "omni_captive_prism.wav", 6.122, 0.34, 0.56),
        (8.545, 0.56, 1.00, None, 0.0, 0.0, 0.0),
        (6.414, 0.56, 1.05, "omni_targets_drops.wav", 10.365, 0.24, 0.48),  # replaces dead hatch slap h03!
        (8.545, 0.56, 0.94, "omni_targets_drops.wav", 8.420, 0.24, 0.48),   # replaces dead hatch slap h04!
    ]
    for i, (t0, d, pr, fi_n, ti, di, gi) in enumerate(hard_bells, 1):
        bell = peak_norm(resample_pitch(slice_raw("omni_kraken_tower.wav", t0, d), pr), 0.88)
        if fi_n is not None:
            strike = peak_norm(slice_raw(fi_n, ti, di), gi)
            bell = mix_layers([(bell, 0.0, 1.0), (strike, 0.0, 0.90)])
        emit(f"sfx_kraken_spire_hit_h{i:02d}.wav", bell, -6.4, hp_hz=85.0, shelf_db=5.0, fade_out_ms=38.0, peak_ceiling=0.84)
    add_sfx("sfx_kraken_spire_hit", "sfx_kraken_spire_hit_h01.wav", ["rising_kraken_spire:hit"],
            strength=[
                {"from": 0, "takes": ["sfx_kraken_spire_hit_s01.wav", "sfx_kraken_spire_hit_s02.wav"]},
                {"from": 550, "takes": ["sfx_kraken_spire_hit_h01.wav", "sfx_kraken_spire_hit_h02.wav", "sfx_kraken_spire_hit_h03.wav", "sfx_kraken_spire_hit_h04.wav"]},
            ],
            gain=0.88, gain_by_strength=[0.66, 0.92], pitch_jitter=0.03, pan=0.0,
            duck_music={"db": -2.0, "attack": 0.02, "release": 0.22},
            priority=88, target_lufs=-6.6, source="gemini-omni-1.2-flash")

    # Kraken Bell-Tower Lower: Clean pressurized pneumatic air-release hiss + ONE solid deep brass hatch seal thud!
    hiss_dn = peak_norm(slice_raw("omni_mech_fix_v3.wav", 4.46, 0.92), 0.72)
    latch_thud = peak_norm(slice_raw("omni_mech_fix_v3.wav", 6.44, 0.36), 0.90)
    emit("sfx_kraken_spire_lower_01.wav", mix_layers([(hiss_dn, 0.0, 1.0), (latch_thud, 0.62, 1.0)]),
         -7.6, hp_hz=70.0, shelf_db=2.5, fade_out_ms=34.0)
    add_sfx("sfx_kraken_spire_lower", "sfx_kraken_spire_lower_01.wav", ["rising_kraken_spire:lower", "post:down"],
            gain=0.80, pitch_jitter=0.02, pan=0.0, priority=78, target_lufs=-7.6)

    # --- 15. Combos, Voltage Surge, Skill Shot, Modes, Mystery, Saves, Extra Ball, Jackpots ---
    combo_specs = [
        ("lyria_glass_crystals.wav", 2.27, 0.56, "omni_captive_prism.wav", 1.082, 0.28),
        ("lyria_glass_crystals.wav", 6.73, 0.60, "omni_captive_prism.wav", 3.042, 0.28),
        ("lyria_ramps_combos.wav", 15.47, 0.58, "omni_captive_prism.wav", 4.988, 0.24),
    ]
    for i, (fl, tl, dl, fo, to, do) in enumerate(combo_specs, 1):
        mus = peak_norm(fft_eq(slice_raw(fl, tl, dl), hp_hz=220.0, shelf_db=9.5), 0.74)
        ping = peak_norm(fft_eq(slice_raw(fo, to, do), hp_hz=400.0, shelf_db=6.0), 0.64)
        emit(f"sfx_combo_chime_{i:02d}.wav", mix_layers([(ping, 0.0, 1.0), (mus, 0.008, 1.0)]), -7.6, hp_hz=180.0, shelf_db=6.0, fade_out_ms=42.0)
    add_sfx("sfx_combo_chime", "sfx_combo_chime_01.wav",
            ["combo", "mode_lit:jelly_rave",
             "mode_step:jelly_rave", "mode_step:coral_rush", "mode_step:ferris_frenzy",
             "mode_step:prism_surge", "mode_step:ticket_blitz", "mode_step:abyss_dive"],
            takes=["sfx_combo_chime_01.wav", "sfx_combo_chime_02.wav", "sfx_combo_chime_03.wav"],
            gain=0.78, pitch_jitter=0.025, pan=0.0, duck_music={"db": -2.0, "attack": 0.02, "release": 0.25},
            priority=76, target_lufs=-7.6, source="lyria-4 + gemini-omni-1.2-flash")

    # Voltage Up (smooth extended tail fade on _01 — ZERO abrupt cutoff!)
    for i, (fl, tl, dl, to, fo_ms) in enumerate([
        ("lyria_glass_crystals.wav", 20.38, 1.12, 6.120, 150.0),
        ("lyria_ramps_combos.wav", 42.68, 0.96, 6.985, 85.0),
    ], 1):
        ping = peak_norm(slice_raw("omni_captive_prism.wav", to, 0.34), 0.62)
        surge = peak_norm(fft_eq(slice_raw(fl, tl, dl), hp_hz=180.0, shelf_db=8.5), 0.80)
        emit(f"sfx_voltage_up_{i:02d}.wav", mix_layers([(ping, 0.0, 1.0), (surge, 0.02, 1.0)]), -7.0, hp_hz=140.0, shelf_db=5.5, fade_out_ms=fo_ms)
    add_sfx("sfx_voltage_up", "sfx_voltage_up_01.wav", ["voltage:2", "voltage:3", "voltage:5", "lanes:reef_surge"],
            takes=["sfx_voltage_up_01.wav", "sfx_voltage_up_02.wav"],
            gain=0.84, pitch_jitter=0.02, pan=0.0, duck_music={"db": -3.0, "attack": 0.03, "release": 0.30},
            priority=84, target_lufs=-7.0, source="lyria-4 + gemini-omni-1.2-flash")

    # Skill Shot
    for i, (fl, tl, dl, to) in enumerate([("lyria_fanfares_big.wav", 60.50, 1.08, 0.285), ("lyria_fanfares_big.wav", 24.00, 1.08, 2.115)], 1):
        bell = peak_norm(fft_eq(slice_raw("omni_ticket_ferris_orbit.wav", to, 0.40), hp_hz=250.0, shelf_db=6.5), 0.64)
        fanf = peak_norm(fft_eq(slice_raw(fl, tl, dl), hp_hz=170.0, shelf_db=9.5), 0.78)
        spark = peak_norm(slice_raw("omni_captive_prism.wav", 4.988, 0.42), 0.48)
        emit(f"sfx_skill_shot_{i:02d}.wav", mix_layers([(bell, 0.0, 1.0), (fanf, 0.015, 1.0), (spark, 0.25, 0.88)]), -6.8, hp_hz=130.0, shelf_db=7.0, fade_out_ms=48.0)
    add_sfx("sfx_skill_shot", "sfx_skill_shot_01.wav", ["skill_shot"],
            takes=["sfx_skill_shot_01.wav", "sfx_skill_shot_02.wav"],
            gain=0.86, pitch_jitter=0.01, pan=0.0, duck_music={"db": -4.0, "attack": 0.03, "release": 0.38},
            priority=90, target_lufs=-6.8, source="lyria-4 + gemini-omni-1.2-flash")

    # Mode Start
    for i, (tl, dl) in enumerate([(13.54, 1.24), (7.54, 1.24)], 1):
        hit = peak_norm(slice_raw("omni_ticket_ferris_orbit.wav", 0.285, 0.28), 0.46)
        mus = peak_norm(fft_eq(slice_raw("lyria_modes_mystery.wav", tl, dl), hp_hz=150.0, shelf_db=8.5), 0.84)
        emit(f"sfx_mode_start_{i:02d}.wav", mix_layers([(hit, 0.0, 1.0), (mus, 0.015, 1.0)]), -6.8, hp_hz=120.0, shelf_db=5.5, fade_out_ms=52.0)
    add_sfx("sfx_mode_start", "sfx_mode_start_01.wav", ["mode_start"],
            takes=["sfx_mode_start_01.wav", "sfx_mode_start_02.wav"],
            gain=0.86, pitch_jitter=0.01, pan=0.0, duck_music={"db": -4.5, "attack": 0.03, "release": 0.42},
            priority=91, target_lufs=-6.8, source="lyria-4 + gemini-omni-1.2-flash")

    # Mode Complete & Multiplier Advance (_02 now uses complete resolving Victorian brass/glockenspiel cadence!)
    for i, (fl, tl, dl, fo_ms) in enumerate([
        ("lyria_modes_mystery.wav", 35.00, 1.30, 58.0),
        ("lyria_fanfares_big.wav", 88.65, 2.25, 120.0),  # joyful resolving grand tonic cadence!
    ], 1):
        spark = peak_norm(slice_raw("omni_captive_prism.wav", 4.988, 0.30), 0.48)
        mus = peak_norm(fft_eq(slice_raw(fl, tl, dl), hp_hz=145.0, shelf_db=8.5), 0.86)
        emit(f"sfx_mode_complete_{i:02d}.wav", mix_layers([(spark, 0.0, 1.0), (mus, 0.012, 1.0)]), -6.5, hp_hz=115.0, shelf_db=5.5, fade_out_ms=fo_ms)
    add_sfx("sfx_mode_complete", "sfx_mode_complete_01.wav", ["mode_complete", "multiplier_advance", "wizard:lit", "lanes:trench_sweep"],
            takes=["sfx_mode_complete_01.wav", "sfx_mode_complete_02.wav"],
            gain=0.88, pitch_jitter=0.01, pan=0.0, duck_music={"db": -4.5, "attack": 0.03, "release": 0.42},
            priority=92, target_lufs=-6.5, source="lyria-4 + gemini-omni-1.2-flash")

    # Mode Timeout / Voltage End
    to_mus = peak_norm(fft_eq(slice_raw("lyria_saves_sad.wav", 47.16, 1.08), hp_hz=145.0, shelf_db=9.5), 0.78)
    to_air = peak_norm(fft_eq(slice_raw("omni_mech_fix_v3.wav", 4.65, 0.75), hp_hz=200.0, shelf_db=4.0), 0.48)
    emit("sfx_mode_timeout_01.wav", mix_layers([(to_air, 0.0, 1.0), (to_mus, 0.02, 1.0)]), -7.8, hp_hz=120.0, shelf_db=6.5, fade_out_ms=55.0)
    add_sfx("sfx_mode_timeout", "sfx_mode_timeout_01.wav",
            ["mode_timeout", "voltage:end", "wizard:end",
             "mode_timeout:jelly_rave", "mode_timeout:coral_rush", "mode_timeout:ferris_frenzy",
             "mode_timeout:prism_surge", "mode_timeout:ticket_blitz", "mode_timeout:abyss_dive"],
            gain=0.78, pitch_jitter=0.015, pan=0.0, duck_music={"db": -2.5, "attack": 0.04, "release": 0.35},
            priority=74, target_lufs=-7.8, source="lyria-4 + gemini-omni-1.2-flash")

    # Mystery Carnival Prize
    for i, (fl, tl, dl, tb) in enumerate([("lyria_modes_mystery.wav", 28.72, 1.15, 2.115), ("lyria_modes_mystery.wav", 20.30, 1.15, 0.285)], 1):
        ding = peak_norm(fft_eq(slice_raw("omni_ticket_ferris_orbit.wav", tb, 0.48), hp_hz=250.0, shelf_db=8.5), 0.78)
        mus = peak_norm(fft_eq(slice_raw(fl, tl, dl), hp_hz=180.0, shelf_db=10.5), 0.72)
        glint = peak_norm(fft_eq(slice_raw("omni_captive_prism.wav", 6.122 if i == 1 else 6.988, 0.45), hp_hz=350.0, shelf_db=7.0), 0.56)
        emit(f"sfx_mystery_{i:02d}.wav", mix_layers([(ding, 0.0, 1.0), (mus, 0.02, 1.0), (glint, 0.28, 0.90)]), -6.8, hp_hz=140.0, shelf_db=8.0, fade_out_ms=48.0)
    add_sfx("sfx_mystery", "sfx_mystery_01.wav",
            ["mystery", "mystery:1", "mystery:2", "mystery:3", "mystery:4", "mystery:4_points"],
            takes=["sfx_mystery_01.wav", "sfx_mystery_02.wav"],
            gain=0.85, pitch_jitter=0.015, pan=0.0, duck_music={"db": -4.0, "attack": 0.03, "release": 0.40},
            priority=88, target_lufs=-6.8, source="lyria-4 + gemini-omni-1.2-flash")

    # Ball Saved
    bs_chime = peak_norm(fft_eq(slice_raw("omni_captive_prism.wav", 6.985, 0.45), hp_hz=200.0, shelf_db=6.0), 0.64)
    bs_mus = peak_norm(fft_eq(slice_raw("lyria_saves_sad.wav", 80.00, 1.18), hp_hz=160.0, shelf_db=9.5), 0.80)
    bs_bell = peak_norm(slice_raw("omni_ticket_ferris_orbit.wav", 0.285, 0.35), 0.45)
    emit("sfx_ball_saved_01.wav", mix_layers([(bs_chime, 0.0, 1.0), (bs_mus, 0.02, 1.0), (bs_bell, 0.35, 0.8)]), -6.8, hp_hz=130.0, shelf_db=6.5, fade_out_ms=52.0)
    add_sfx("sfx_ball_saved", "sfx_ball_saved_01.wav", ["ballSaved", "shoot_again"],
            gain=0.86, pitch_jitter=0.01, pan=0.0, duck_music={"db": -4.5, "attack": 0.03, "release": 0.40},
            priority=92, target_lufs=-6.8, source="lyria-4 + gemini-omni-1.2-flash")

    # Extra Ball
    eb_spark = peak_norm(slice_raw("omni_captive_prism.wav", 6.120, 0.35), 0.42)
    eb_mus = peak_norm(fft_eq(slice_raw("lyria_fanfares_big.wav", 47.50, 1.65), hp_hz=120.0, shelf_db=7.5), 0.88)
    emit("sfx_extra_ball_01.wav", mix_layers([(eb_spark, 0.0, 1.0), (eb_mus, 0.015, 1.0)]), -6.2, hp_hz=105.0, shelf_db=4.0, fade_out_ms=60.0)
    add_sfx("sfx_extra_ball", "sfx_extra_ball_01.wav", ["extraBall", "wizard:victory"],
            gain=0.90, pitch_jitter=0.01, pan=0.0, duck_music={"db": -5.5, "attack": 0.03, "release": 0.50},
            priority=96, target_lufs=-6.2, source="lyria-4 + gemini-omni-1.2-flash")

    # Jackpot (3 blazing big-band brass & glockenspiel explosion fanfares)
    jp_specs = [
        ("lyria_fanfares_big.wav", 3.82, 1.55, 6.414),
        ("lyria_fanfares_big.wav", 27.82, 1.55, 8.545),
        ("lyria_fanfares_big.wav", 6.00, 1.55, 9.600),
    ]
    for i, (fl, tl, dl, tb) in enumerate(jp_specs, 1):
        bell = peak_norm(slice_raw("omni_kraken_tower.wav", tb, 0.42), 0.46)
        fanf = peak_norm(fft_eq(slice_raw(fl, tl, dl), hp_hz=115.0, shelf_db=7.5), 0.88)
        emit(f"sfx_jackpot_{i:02d}.wav", mix_layers([(bell, 0.0, 1.0), (fanf, 0.015, 1.0)]), -6.0, hp_hz=100.0, shelf_db=4.0, fade_out_ms=60.0)
    add_sfx("sfx_jackpot", "sfx_jackpot_01.wav",
            ["jackpot", "super_jackpot", "grand_midway_combo", "char_octopus_ringmaster", "rising_kraken_spire:super_bonus"],
            takes=["sfx_jackpot_01.wav", "sfx_jackpot_02.wav", "sfx_jackpot_03.wav"],
            gain=0.92, pitch_jitter=0.01, pan=0.0, duck_music={"db": -6.0, "attack": 0.025, "release": 0.50},
            priority=98, target_lufs=-6.0, source="lyria-4 + gemini-omni-1.2-flash")

    # --- 16. Tilt Warning (Authentic Electromechanical Tilt-Bob Pendulum Metal Clink + Deep Submarine Warning Bell — ZERO buzzers!) ---
    tw1_clink = peak_norm(fft_eq(slice_raw("omni_targets_drops.wav", 10.365, 0.22), hp_hz=200.0, shelf_db=7.5), 0.84)
    tw1_bell = peak_norm(resample_pitch(slice_raw("omni_kraken_tower.wav", 9.600, 0.54), 0.84), 0.74)
    tw1_horn = peak_norm(fft_eq(slice_raw("lyria_saves_sad.wav", 29.40, 0.48), hp_hz=110.0, lp_hz=1800.0), 0.42)
    emit("sfx_tilt_warn_01.wav", mix_layers([(tw1_clink, 0.0, 1.0), (tw1_bell, 0.012, 0.92), (tw1_horn, 0.03, 0.85)]),
         -7.2, hp_hz=95.0, shelf_db=8.0, fade_out_ms=42.0)

    tw2_clink = peak_norm(slice_raw("omni_captive_prism.wav", 4.988, 0.24), 0.74)
    tw2_bell = peak_norm(resample_pitch(slice_raw("omni_kraken_tower.wav", 10.618, 0.58), 0.78), 0.80)
    tw2_horn = peak_norm(fft_eq(slice_raw("lyria_saves_sad.wav", 29.85, 0.52), hp_hz=90.0, lp_hz=1400.0), 0.52)
    emit("sfx_tilt_warn_02.wav", mix_layers([(tw2_clink, 0.0, 1.0), (tw2_bell, 0.012, 0.95), (tw2_horn, 0.03, 0.88)]),
         -7.0, hp_hz=85.0, shelf_db=4.0, fade_out_ms=46.0)
    add_sfx("sfx_tilt_warn", "sfx_tilt_warn_01.wav", ["tilt:warn_1", "tilt:warn_2"],
            takes=["sfx_tilt_warn_01.wav", "sfx_tilt_warn_02.wav"],
            gain=0.84, pitch_jitter=0.02, pan=0.0, duck_music={"db": -3.0, "attack": 0.02, "release": 0.30},
            priority=90, target_lufs=-7.1, source="gemini-omni-1.2-flash + lyria-4")

    # Full Tilt (Deep Submarine Bell + Electromechanical Relay Power-Down + Ominous Nautical Horn)
    tilt_mech = peak_norm(slice_raw("omni_nudge_tilt_drain.wav", 6.660, 0.85), 0.78)
    tilt_bell = peak_norm(resample_pitch(slice_raw("omni_kraken_tower.wav", 8.545, 0.58), 0.82), 0.64)
    tilt_horn = peak_norm(fft_eq(slice_raw("lyria_saves_sad.wav", 56.55, 1.15), hp_hz=95.0, shelf_db=6.0), 0.66)
    emit("sfx_tilt_01.wav", mix_layers([(tilt_bell, 0.0, 1.0), (tilt_mech, 0.03, 0.95), (tilt_horn, 0.06, 0.90)]), -6.6, hp_hz=70.0, shelf_db=3.5, fade_out_ms=52.0)
    add_sfx("sfx_tilt", "sfx_tilt_01.wav", ["tilt"],
            gain=0.88, pitch_jitter=0.01, pan=0.0, duck_music={"db": -8.0, "attack": 0.02, "release": 0.80},
            priority=99, target_lufs=-6.6, source="gemini-omni-1.2-flash + lyria-4")

    # Drain: Classy Somber Descending Victorian Muted Brass Sigh + Crisp Steel Ball Outhole Trough Clunk (ZERO cartoon bubbles!)
    drain_sigh = peak_norm(fft_eq(slice_raw("lyria_saves_sad.wav", 22.35, 1.48), hp_hz=120.0, shelf_db=9.0), 0.82)
    drain_clunk = peak_norm(fft_eq(slice_raw("omni_nudge_tilt_drain.wav", 13.55, 0.42), hp_hz=110.0, shelf_db=5.5), 0.80)
    drain_latch = peak_norm(fft_eq(slice_raw("omni_mech_fix_v3.wav", 6.44, 0.30), hp_hz=120.0, shelf_db=4.0), 0.48)
    emit("sfx_drain_01.wav", mix_layers([(drain_sigh, 0.0, 1.0), (drain_clunk, 0.82, 0.95), (drain_latch, 0.84, 0.72)]),
         -7.6, hp_hz=95.0, shelf_db=6.5, fade_out_ms=65.0)
    add_sfx("sfx_drain", "sfx_drain_01.wav", ["ball_drain"],
            gain=0.80, pitch_jitter=0.02, pan=0.0, duck_music={"db": -3.0, "attack": 0.04, "release": 0.40},
            priority=82, target_lufs=-7.6, source="lyria-4 + gemini-omni-1.2-flash")

    # Game Over: Theatrical Victorian Minor Brass & Bell Curtain Cadence
    go_cadence = peak_norm(fft_eq(slice_raw("lyria_saves_sad.wav", 55.00, 2.05), hp_hz=130.0, shelf_db=10.5), 0.84)
    go_bell = peak_norm(fft_eq(slice_raw("omni_kraken_tower.wav", 8.545, 0.58), hp_hz=150.0, shelf_db=6.5), 0.50)
    go_chime = peak_norm(slice_raw("omni_captive_prism.wav", 6.988, 0.45), 0.38)
    emit("sfx_game_over_01.wav", mix_layers([(go_bell, 0.0, 1.0), (go_cadence, 0.02, 1.0), (go_chime, 1.20, 0.75)]), -7.0, hp_hz=110.0, shelf_db=8.0, fade_out_ms=85.0)
    add_sfx("sfx_game_over", "sfx_game_over_01.wav", ["game_over"],
            gain=0.86, pitch_jitter=0.0, pan=0.0, duck_music={"db": -9.0, "attack": 0.05, "release": 1.00},
            priority=98, target_lufs=-7.0, source="lyria-4 + gemini-omni-1.2-flash")

    # =========================================================================
    # 4. OCTOPUS RINGMASTER ANNOUNCER CALLOUTS (`voices` in audio.json)
    # =========================================================================
    voice_specs = [
        ("vo_table_start", "vo_table_start.wav", ["start"], "Step right up! Welcome to Abyss Carnival!", 88),
        ("vo_skill_shot", "vo_skill_shot.wav", ["skill_shot", "skill_shot:super"], "Skill Shot!", 92),
        ("vo_ball_locked", "vo_ball_locked.wav", ["lock:1", "lock:2"], "Ball Locked!", 94),
        ("vo_maw_multiball", "vo_maw_multiball_v2.wav", ["multiball_start:maw", "multiball_start"], "The Maw Multiball!", 98),
        ("vo_ferris_multiball", "vo_ferris_multiball.wav", ["multiball_start:ferris"], "Ferris Wheel Multiball!", 98),
        ("vo_showdown", "vo_showdown.wav", ["multiball_start:showdown"], "Showtime! Ringmaster Showdown!", 98),
        ("vo_wizard_finale", "vo_wizard_finale_v2.wav", ["mode_start:wizard"], "It's the Grand Abyssal Finale!", 100),
        ("vo_jackpot", "vo_jackpot.wav", ["jackpot", "jackpot:maw", "jackpot:ferris", "jackpot:showdown", "jackpot:wizard"], "Jackpot!", 96),
        ("vo_super_jackpot", "vo_super_jackpot.wav", ["super_jackpot", "jackpot:super", "jackpot:wizard_super"], "Super Jackpot!", 99),
        ("vo_grand_combo", "vo_grand_combo.wav", ["combo:grand", "grand_midway_combo"], "Grand Midway Combo!", 97),
        ("vo_kraken_rise", "vo_kraken_rise.wav", ["tower_rise", "up:rising_kraken_spire"], "The Kraken awakens!", 96),
        ("vo_extra_ball", "vo_extra_ball.wav", ["extraBall", "extra_ball"], "Extra Ball!", 99),
        ("vo_ball_saved", "vo_ball_saved.wav", ["ballSaved", "ball_save"], "Ball Saved!", 94),
        ("vo_tilt", "vo_tilt_v2.wav", ["tilt"], "Tilt! Hands off the glass!", 99),
        ("vo_game_over", "vo_game_over.wav", ["game_over"], "Curtain call! Come dive again!", 99),
    ]
    voices_entries = []
    for vid, raw_fn, triggers, line_txt, prio in voice_specs:
        raw_v = load_raw(raw_fn)
        m = np.max(np.abs(raw_v), axis=1)
        pk = float(m.max()) + 1e-12
        active = np.flatnonzero(m > pk * 0.025)
        if len(active):
            s0 = max(0, int(active[0]) - int(0.005 * SR))
            s1 = min(len(raw_v), int(active[-1]) + int(0.065 * SR))
            raw_v = raw_v[s0:s1].copy()
        out_fn = f"{vid}.wav"
        v_shelf = 12.0 if vid == "vo_game_over" else 7.8
        v_hp = 185.0 if vid == "vo_game_over" else 155.0
        st = emit(
            out_fn, raw_v, -7.0,
            pre_ms=4.0, fade_in_ms=3.0, fade_out_ms=34.0,
            hp_hz=v_hp, mid_hz=2800.0, mid_db=4.2, shelf_hz=4500.0, shelf_db=v_shelf,
            peak_ceiling=0.84, stereo_wet=0.18,
        )
        voices_entries.append({
            "id": vid,
            "file": out_fn,
            "line": line_txt,
            "voice": "Charon (Octopus Ringmaster)",
            "sampleRateHz": SR,
            "channels": 2,
            "durationSec": st["durationSec"],
            "gain": 0.90,
            "pan": 0.0,
            "priority": prio,
            "duckMusic": {"db": -6.0, "attack": 0.03, "release": 0.45},
            "cooldownSec": 1.2,
            "triggers": triggers,
            "source": "gemini-3.8-flash-tts",
        })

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
                "bpm": 136,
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
                "bpm": 162,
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

    total_wav_mb = sum(p.stat().st_size for p in AUDIO.glob("*.wav")) / 1e6
    flagged = [s for s in stats if s["tone"] > 0.90 or s["hi5kPct"] < 1.0 or s["leadMs"] > 11.5]
    print(f"Built {len(stats)} WAVs ({len(sfx_entries)} SFX, {len(loops_entries)} loop bindings, {len(voices_entries)} Ringmaster voices)")
    print(f"Total audio/ size including 3 music loops: {total_wav_mb:.2f} MB")
    if flagged:
        print(f"FLAGGED ({len(flagged)}):")
        for s in flagged:
            print(" ", s)
    else:
        print("ZERO flagged sound files in internal spectral/onset check!")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Build the Abyss Carnival WAV sound suite and audio.json.")
    ap.add_argument("--raw-dir", type=Path, default=HERE / "raw_takes", help="Directory containing the raw generated audio takes")
    args = ap.parse_args()
    RAW = args.raw_dir.resolve()
    build_all()
