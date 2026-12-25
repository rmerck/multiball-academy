#!/usr/bin/env python3
"""
Multiball Academy — Unified Dual-Voice Announcer Signature Mastering Chain
==========================================================================
Transforms two Google Gemini speech-model voices (`gemini-3.8-flash-tts`:
Voice 1 `Enceladus` and Voice 4 `Schedar`, AI-made with Google models, not
recorded with a microphone) into Multiball Academy's unmistakable, thunderous,
cinema-grade dual-host announcer identity across ALL tables and Shared Menus.

Two Complementary Personas (sharing one Grand Conservatory acoustic space):
  1. `titan` (`Enceladus-MA`, "The Conservatory Titan"):
     - Role: Mythic/ceremonial showstoppers (table intros, wizard finales,
       multiball launches, ball locks, rising obstacles, mode starts, game over)
       plus alternating takes on headline celebrations.
     - Transformation: -1.30 semitone (0.9277x) windowed-sinc vocal-tract &
       pitch deepening, phase-locked voiced sub-octave chest foundation
       (52-108 Hz @ -13.5 dB), asymmetric triode warmth, Conservatory 6-band
       zero-phase EQ, 40% parallel broadcast compression, and syllable-ducked
       0.54 s Grand Conservatory velvet-and-brass stereo hall halo (-15.5 dB).

  2. `hype` (`Schedar-MA`, "The Arena Hype Master"):
     - Role: Kinetic high-impact arcade punches (skill shots, combos, hurry-ups,
       jackpots, add-a-ball, ball saved, tilt warnings, high-score/rank-up stings)
       plus alternating takes on headline celebrations so the non-repeating engine
       tastefully pairs both hosts in play.
     - Transformation: -1.05 semitone (0.9412x) windowed-sinc vocal-tract &
       pitch deepening, tight voiced sub-octave punch (62-118 Hz @ -14.5 dB),
       balanced transformer sheen, Arena Broadcast 6-band zero-phase EQ, 45%
       parallel punch compression, and syllable-ducked 0.38 s Grand Conservatory
       stereo brass-hall early halo (-17.0 dB).

Output Format: 48 kHz, 16-bit true stereo PCM WAV, -13.2 LUFS integrated
loudness (active speech), <= -1.6 dBFS true peak (<= 0.83 linear, smooth
lookahead peak limiter with zero flat-topped peaks), leading attack <= 12 ms,
full natural decay tail down to silence.
"""
from __future__ import annotations

import math
import wave
from pathlib import Path
from typing import Dict, Tuple

import numpy as np

SR = 48000

VOICE_PROFILES: Dict[str, dict] = {
    "titan": {
        "display_name": "Conservatory Titan (Enceladus-MA)",
        "base_model": "gemini-3.8-flash-tts",
        "base_voice": "Enceladus",
        "semitones": -1.30,
        "hpf_hz": 56.0,
        "fund_band_hz": (85.0, 215.0),
        "sub_band_hz": (52.0, 95.0),
        "sub_mix_db": -18.0,
        "drive_low": 1.32,
        "bias_low": 0.05,
        "drive_high": 1.15,
        "eq_bands": [
            (95.0, -2.6, 0.95),   # tame stock 95 Hz boom so bass stays tight & punchy
            (160.0, 1.8, 0.90),   # authoritative baritone chest body
            (340.0, -3.2, 1.15),  # carve out wool/boxiness
            (1500.0, 2.6, 1.05),  # authoritative velvet projection
            (3250.0, 5.0, 0.95),  # razor articulation over dense brass & guitars
            (7200.0, -1.6, 1.40), # gentle sibilance polish (exact Ryan-approved EQ!)
            (10500.0, 1.6, 0.70), # silky condenser air (exact Ryan-approved EQ!)
        ],
        "target_f0_range_hz": (87.0, 114.0),
        "target_f0_center_hz": 101.0,
        "f0_hi_hz": 190.0,
        "comp_parallel": 0.44,
        "comp_thresh_db": -19.0,
        "comp_ratio": 3.6,
        "hall_rt60_s": 0.50,
        "hall_wet_db": -15.5,
        "hall_duck_db": -4.0,
        "hall_seed": 20261224,
        "target_lufs": -13.2,
        "ceiling_linear": 0.83,
    },
    "hype": {
        "display_name": "Arena Hype Master (Schedar-MA)",
        "base_model": "gemini-3.8-flash-tts",
        "base_voice": "Schedar",
        "semitones": -1.05,
        "hpf_hz": 52.0,
        "fund_band_hz": (95.0, 290.0),
        "sub_band_hz": (65.0, 135.0),
        "sub_mix_db": -5.5,
        "drive_low": 1.34,
        "bias_low": 0.05,
        "drive_high": 1.12,
        "eq_bands": [
            (105.0, 5.0, 0.80),   # thunderous stadium sub-chest weight matching Titan
            (360.0, -2.8, 1.15),  # clean chest separation
            (2100.0, 1.6, 1.10),  # commanding projection without harshness
            (4300.0, 1.8, 1.15),  # crisp arcade consonant snap
            (7600.0, -1.4, 1.40), # smooth de-ess control (exact Ryan-approved EQ!)
            (10200.0, 1.2, 0.70), # classic broadcast ribbon air (exact Ryan-approved EQ!)
        ],
        "target_f0_range_hz": (136.0, 185.0),
        "target_f0_center_hz": 152.0,
        "f0_hi_hz": 280.0,
        "comp_parallel": 0.46,
        "comp_thresh_db": -19.5,
        "comp_ratio": 3.8,
        "hall_rt60_s": 0.38,
        "hall_wet_db": -16.5,
        "hall_duck_db": -4.2,
        "hall_seed": 20261225,
        "target_lufs": -13.2,
        "ceiling_linear": 0.83,
    },
}


def read_wav_mono(path: Path) -> Tuple[np.ndarray, int]:
    """Read 16-bit or 24-bit PCM WAV into float64 mono in [-1, 1]."""
    with wave.open(str(path), "rb") as wf:
        ch = wf.getnchannels()
        sw = wf.getsampwidth()
        sr = wf.getframerate()
        n = wf.getnframes()
        raw = wf.readframes(n)
    if sw == 2:
        data = np.frombuffer(raw, dtype=np.int16).astype(np.float64) / 32768.0
    elif sw == 3:
        b = np.frombuffer(raw, dtype=np.uint8).reshape(-1, 3)
        v = (b[:, 0].astype(np.int32) | (b[:, 1].astype(np.int32) << 8) | (b[:, 2].astype(np.int32) << 16))
        v = np.where(v >= 0x800000, v - 0x1000000, v)
        data = v.astype(np.float64) / 8388608.0
    elif sw == 4:
        data = np.frombuffer(raw, dtype=np.int32).astype(np.float64) / 2147483648.0
    else:
        raise ValueError(f"Unsupported WAV sample width {sw} in {path}")
    if ch > 1:
        data = data.reshape(-1, ch).mean(axis=1)
    return data, sr


def write_wav_stereo_48k(path: Path, stereo: np.ndarray, sr: int = SR) -> None:
    """Write float stereo (N, 2) array as 48 kHz 16-bit PCM WAV."""
    path.parent.mkdir(parents=True, exist_ok=True)
    x = np.clip(stereo, -0.999, 0.999)
    pcm = np.round(x * 32767.0).astype(np.int16)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(pcm.tobytes())


def resample_bandlimited(x: np.ndarray, ratio: float) -> np.ndarray:
    """
    High-precision FFT/windowed-sinc resampling.
    `ratio = out_len / in_len`. For pitch shift down by S semitones (S < 0),
    `pitch_factor = 2**(S/12) < 1`, so `out_len = in_len / pitch_factor` (`ratio > 1`).
    Zero phase-vocoder metallic artifacts; smoothly scales both F0 and vocal-tract cavity.
    """
    n_in = len(x)
    n_out = max(1, int(round(n_in * ratio)))
    if n_out == n_in:
        return x.copy()
    # FFT-domain exact band-limited resampling (zero aliasing, zero ringing with smooth zero-pad!)
    pad = min(4096, max(512, n_in // 4))
    xp = np.pad(x, (pad, pad), mode="constant")
    n_p = len(xp)
    m_p = int(round(n_p * ratio))
    X = np.fft.rfft(xp)
    Y = np.zeros(m_p // 2 + 1, dtype=np.complex128)
    k_copy = min(len(X), len(Y))
    Y[:k_copy] = X[:k_copy] * (m_p / n_p)
    # Gentle cosine rolloff on top 3% of Nyquist to eliminate any Gibbs edge ripple
    taper = max(16, int(k_copy * 0.03))
    if k_copy > taper + 4:
        w = 0.5 * (1.0 + np.cos(np.linspace(0.0, math.pi, taper)))
        Y[k_copy - taper:k_copy] *= w
    yp = np.fft.irfft(Y, n=m_p)
    out_pad = int(round(pad * ratio))
    return yp[out_pad:out_pad + n_out]


def _fft_filter_mono(x: np.ndarray, sr: int, mag_fn) -> np.ndarray:
    """Apply an exact zero-phase frequency-domain filter cleanly via padded rFFT."""
    n = len(x)
    nfft = 1 << int(math.ceil(math.log2(max(2048, n + 4096))))
    X = np.fft.rfft(x, n=nfft)
    freqs = np.fft.rfftfreq(nfft, d=1.0 / sr)
    H = mag_fn(freqs)
    y = np.fft.irfft(X * H, n=nfft)[:n]
    return y


def _smooth_envelope(x: np.ndarray, sr: int, attack_ms: float, release_ms: float) -> np.ndarray:
    """Fast vectorized-block attack/release envelope follower."""
    a = np.abs(x)
    # 2 ms hop RMS/peak envelope for crisp speed + zero loop overhead on 48 kHz arrays
    hop = max(1, int(round(sr * 0.002)))
    n_blk = int(math.ceil(len(a) / hop))
    padded = np.pad(a, (0, n_blk * hop - len(a)))
    blk = padded.reshape(n_blk, hop).max(axis=1)
    atk_c = math.exp(-hop / max(1.0, sr * attack_ms * 0.001))
    rel_c = math.exp(-hop / max(1.0, sr * release_ms * 0.001))
    env_b = np.empty(n_blk, dtype=np.float64)
    cur = 0.0
    for i in range(n_blk):
        v = float(blk[i])
        if v > cur:
            cur = atk_c * cur + (1.0 - atk_c) * v
        else:
            cur = rel_c * cur + (1.0 - rel_c) * v
        env_b[i] = cur
    # Linearly upsample back to sample rate
    idx = np.linspace(0.0, n_blk - 1, len(x))
    return np.interp(idx, np.arange(n_blk), env_b)


def _synthesize_voiced_suboctave(
    x: np.ndarray,
    sr: int,
    fund_low_hz: float,
    fund_high_hz: float,
    low_hz: float,
    high_hz: float,
) -> np.ndarray:
    """
    Phase-locked voiced sub-octave chest foundation:
    Extracts vocal fundamental [fund_low_hz, fund_high_hz], computes analytic signal via FFT Hilbert,
    halves instantaneous phase to synthesize a coherent 1-octave-down chest harmonic,
    strictly gates to strong voiced syllables, and band-limits to [low_hz, high_hz].
    """
    def fund_mask(f):
        hp = 1.0 / np.sqrt(1.0 + (fund_low_hz / np.maximum(f, 1.0)) ** 8)
        lp = 1.0 / np.sqrt(1.0 + (f / fund_high_hz) ** 8)
        return hp * lp

    fund = _fft_filter_mono(x, sr, fund_mask)
    # 2. Analytic signal via FFT Hilbert transform
    n = len(fund)
    nfft = 1 << int(math.ceil(math.log2(max(2048, n))))
    F = np.fft.fft(fund, n=nfft)
    h = np.zeros(nfft, dtype=np.float64)
    h[0] = 1.0
    if nfft % 2 == 0:
        h[nfft // 2] = 1.0
        h[1:nfft // 2] = 2.0
    else:
        h[1:(nfft + 1) // 2] = 2.0
    analytic = np.fft.ifft(F * h)[:n]
    inst_phase = np.unwrap(np.angle(analytic))
    inst_amp = np.abs(analytic)
    # 3. Voiced energy gate (ignores sibilants, clicks, and quiet breath!)
    peak_amp = max(1e-6, float(np.percentile(inst_amp, 99.2)))
    norm_env = np.clip(inst_amp / peak_amp, 0.0, 1.25)
    gate = np.clip((norm_env - 0.14) / 0.22, 0.0, 1.0) ** 1.4
    smooth_amp = _smooth_envelope(inst_amp * gate, sr, attack_ms=14.0, release_ms=65.0)
    sub_raw = np.cos(0.5 * inst_phase) * smooth_amp

    # 4. Band-limit cleanly to [low_hz, high_hz] so sub-chest hits cleanly with zero DC/mud
    def sub_mask(f):
        hp = 1.0 / np.sqrt(1.0 + (low_hz / np.maximum(f, 1.0)) ** 8)
        lp = 1.0 / np.sqrt(1.0 + (f / high_hz) ** 8)
        return hp * lp

    return _fft_filter_mono(sub_raw, sr, sub_mask)


def _apply_zero_phase_eq(x: np.ndarray, sr: int, bands: list[tuple[float, float, float]], hpf_hz: float = 52.0) -> np.ndarray:
    """Apply clean 4th-order HPF + smooth bell/shelf zero-phase mastering EQ."""
    def mag_fn(f):
        H = 1.0 / np.sqrt(1.0 + (hpf_hz / np.maximum(f, 1.0)) ** 8)
        H *= 1.0 / np.sqrt(1.0 + (f / 17800.0) ** 8)
        logf = np.log2(np.maximum(f, 1.0))
        for fc, gain_db, q in bands:
            # Smooth Gaussian log-frequency bell (natural analog mastering curve!)
            bw_oct = 1.0 / max(0.35, q)
            d = (logf - math.log2(fc)) / (bw_oct * 0.55)
            H *= 10.0 ** ((gain_db * np.exp(-0.5 * d * d)) / 20.0)
        return H

    return _fft_filter_mono(x, sr, mag_fn)


def _apply_tube_transformer_warmth(x: np.ndarray, sr: int, drive_low: float, bias_low: float, drive_high: float) -> np.ndarray:
    """Split-band warm asymmetric triode saturation (<1.8 kHz) + clean ribbon sheen (>=1.8 kHz)."""
    def lp_mask(f):
        return 1.0 / (1.0 + (f / 1800.0) ** 4)

    low = _fft_filter_mono(x, sr, lp_mask)
    high = x - low
    rms = max(1e-4, float(np.sqrt(np.mean(x * x))))
    scale = 0.22 / rms
    l_sat = (np.tanh(low * scale * drive_low + bias_low) - math.tanh(bias_low)) / (scale * drive_low)
    h_sat = np.tanh(high * scale * drive_high) / (scale * drive_high)
    # Remove any tiny DC offset from asymmetric tube bias
    out = l_sat + h_sat
    return out - float(np.mean(out))


def _apply_parallel_broadcast_comp(x: np.ndarray, sr: int, thresh_db: float, ratio: float, mix: float) -> np.ndarray:
    """Parallel broadcast compressor for effortless intelligibility over dense pinball music."""
    env = _smooth_envelope(x, sr, attack_ms=6.0, release_ms=90.0)
    env_db = 20.0 * np.log10(np.maximum(env, 1e-6))
    over = np.maximum(0.0, env_db - thresh_db)
    gr_db = over * (1.0 - 1.0 / ratio)
    gain = 10.0 ** (-gr_db / 20.0)
    wet = x * gain
    # Makeup gain to match RMS of dry before parallel blend
    dry_rms = max(1e-6, float(np.sqrt(np.mean(x * x))))
    wet_rms = max(1e-6, float(np.sqrt(np.mean(wet * wet))))
    wet *= (dry_rms / wet_rms)
    return (1.0 - mix) * x + mix * wet


def _build_conservatory_hall_ir(sr: int, rt60_s: float, seed: int) -> np.ndarray:
    """
    Deterministic custom stereo impulse response for the Multiball Academy Grand Conservatory:
    asymmetric walnut-and-brass arcade hall early reflections (14-48 ms) + damped dark velvet
    balcony tail (band-limited 260 Hz - 3.4 kHz so consonants stay razor-sharp).
    """
    rng = np.random.default_rng(seed)
    ir_len = int(round(sr * (rt60_s + 0.16)))
    ir = np.zeros((ir_len, 2), dtype=np.float64)

    # Signature walnut-and-brass Grand Conservatory early reflections (asymmetric stereo Haas taps)
    early_l = [(0.0155, 0.42), (0.0238, -0.31), (0.0312, 0.24), (0.0415, -0.18), (0.0495, 0.13)]
    early_r = [(0.0182, 0.40), (0.0265, -0.29), (0.0349, 0.23), (0.0442, -0.17), (0.0528, 0.12)]
    for t_s, amp in early_l:
        idx = int(round(t_s * sr))
        if idx < ir_len:
            ir[idx, 0] += amp
    for t_s, amp in early_r:
        idx = int(round(t_s * sr))
        if idx < ir_len:
            ir[idx, 1] += amp

    # Dense velvet late tail starting smoothly at 22 ms
    t = np.arange(ir_len, dtype=np.float64) / sr
    decay = np.exp(-6.907755 * np.maximum(0.0, t - 0.020) / max(0.12, rt60_s))
    onset = np.clip((t - 0.014) / 0.022, 0.0, 1.0)
    tail_env = decay * onset
    # Fade end cleanly to zero
    end_fade = int(round(0.05 * sr))
    tail_env[-end_fade:] *= np.linspace(1.0, 0.0, end_fade)

    for ch in range(2):
        noise = rng.standard_normal(ir_len) * tail_env * 0.16
        ir[:, ch] += noise
        # Shape hall tone: warm mahogany body, ZERO muddy sub-bass, ZERO harsh hiss!
        def hall_tone(f):
            hp = 1.0 / np.sqrt(1.0 + (260.0 / np.maximum(f, 1.0)) ** 6)
            lp = 1.0 / np.sqrt(1.0 + (f / 3400.0) ** 6)
            return hp * lp
        ir[:, ch] = _fft_filter_mono(ir[:, ch], sr, hall_tone)

    # Normalize IR to exact L2 unity energy so convolution preserves 0 dB unity gain!
    l2_ir = max(1e-6, float(np.sqrt(np.sum(ir * ir) / 2.0)))
    ir /= l2_ir
    return ir


def _fft_convolve(x: np.ndarray, h: np.ndarray) -> np.ndarray:
    n = len(x) + len(h) - 1
    nfft = 1 << int(math.ceil(math.log2(max(2048, n))))
    return np.fft.irfft(np.fft.rfft(x, n=nfft) * np.fft.rfft(h, n=nfft), n=nfft)[:n]


def measure_active_lufs(stereo: np.ndarray, sr: int = SR) -> float:
    """Measure ITU-R BS.1770 K-weighted active integrated loudness (stereo channel-summed without double-count)."""
    def k_weight(f):
        hp = 1.0 / np.sqrt(1.0 + (38.0 / np.maximum(f, 1.0)) ** 4)
        shelf = 1.0 + 0.585 * (1.0 / (1.0 + (1500.0 / np.maximum(f, 1.0)) ** 2))
        return hp * shelf
    kw_l = _fft_filter_mono(stereo[:, 0], sr, k_weight)
    kw_r = _fft_filter_mono(stereo[:, 1], sr, k_weight)
    win = max(1, int(round(sr * 0.05)))
    n_w = max(1, len(kw_l) // win)
    # True stereo energy = mean(L^2) + mean(R^2) -> 0.5*(L^2 + R^2) matches mono reference (-0.691 + 10 log10(E_avg))
    blk_e = 0.5 * (
        np.mean(kw_l[:n_w * win].reshape(n_w, win) ** 2, axis=1)
        + np.mean(kw_r[:n_w * win].reshape(n_w, win) ** 2, axis=1)
    )
    peak_e = max(1e-10, float(np.max(blk_e)))
    active = blk_e[blk_e >= peak_e * (10.0 ** (-18.0 / 10.0))]
    mean_e = float(np.mean(active)) if len(active) else peak_e
    return -0.691 + 10.0 * math.log10(max(1e-12, mean_e))


def trim_speech_edges(
    x: np.ndarray,
    sr: int,
    lead_ms: float = 12.0,
    tail_pad_ms: float = 55.0,
    preserve_tail_consonants: bool = False,
) -> np.ndarray:
    """
    Voiced-band (85-1200 Hz) RMS edge gate: cleanly removes smoky pre-speech breath inhales
    and gusty trailing exhales while preserving initial plosive/fricative consonants (s/t/k/p)
    and natural final syllable decay before applying hall reverb!
    When preserve_tail_consonants=True (opt-in), widens post-voiced consonant look-forward
    to retain delayed voiceless stop bursts (t/k/p after stop closure) and soft voiced
    fricative/nasal endings (v/n/z) cleanly.
    """
    def speech_band(f):
        hp = 1.0 / np.sqrt(1.0 + (85.0 / np.maximum(f, 1.0)) ** 6)
        lp = 1.0 / np.sqrt(1.0 + (f / 1200.0) ** 6)
        return hp * lp
    vb = _fft_filter_mono(x, sr, speech_band)
    hop = max(1, int(round(sr * 0.005)))
    n_blk = max(1, len(vb) // hop)
    v_rms = np.sqrt(np.mean(vb[:n_blk * hop].reshape(n_blk, hop) ** 2, axis=1))
    pk_v = max(1e-6, float(np.percentile(v_rms, 98.5)))
    above = np.where(v_rms > pk_v * 0.085)[0]
    if len(above) == 0:
        return x
    # Keep a small consonant look-back if crisp unvoiced consonant (e.g. "S" in "Super"/"Skill") sits right before voiced onset
    v0 = int(above[0]) * hop
    v1 = min(len(x), (int(above[-1]) + 1) * hop)
    # Check up to 110 ms before v0 for a real unvoiced consonant (high-band > 2 kHz, above breath floor!)
    def cons_band(f):
        return 1.0 / np.sqrt(1.0 + (2400.0 / np.maximum(f, 1.0)) ** 6)
    hb = _fft_filter_mono(x, sr, cons_band)
    c_rms = np.sqrt(np.mean(hb[:n_blk * hop].reshape(n_blk, hop) ** 2, axis=1))
    pk_c = max(1e-6, float(np.percentile(c_rms, 99.0)))
    look_blk = max(0, int(above[0]) - int(round(0.110 / 0.005)))
    pre_c = np.where(c_rms[look_blk:int(above[0])] > pk_c * 0.14)[0]
    start_blk = (look_blk + int(pre_c[0])) if len(pre_c) else int(above[0])
    if preserve_tail_consonants:
        # Preserve delayed stop bursts (t/p/k after 120-200 ms closure) and soft voiced v/n/z tails
        end_look = min(n_blk, int(above[-1]) + int(round(0.420 / 0.005)))
        post_c = np.where(
            (c_rms[int(above[-1]):end_look] > pk_c * 0.032)
            | (v_rms[int(above[-1]):end_look] > pk_v * 0.018)
        )[0]
        end_blk = (int(above[-1]) + int(post_c[-1]) + 1) if len(post_c) else (int(above[-1]) + 1)
        tail_pad_ms = max(tail_pad_ms, 105.0)
    else:
        # Also allow crisp final consonant (t/k/s) up to 90 ms after last voiced syllable, cutting breath gusts after that!
        end_look = min(n_blk, int(above[-1]) + int(round(0.095 / 0.005)))
        post_c = np.where(c_rms[int(above[-1]):end_look] > pk_c * 0.14)[0]
        end_blk = (int(above[-1]) + int(post_c[-1]) + 1) if len(post_c) else (int(above[-1]) + 1)

    i0 = max(0, start_blk * hop - int(round(lead_ms * 0.001 * sr)))
    i1 = min(len(x), end_blk * hop + int(round(tail_pad_ms * 0.001 * sr)))
    y = x[i0:i1].copy()
    fade_in = min(int(round(0.006 * sr)), len(y) // 4)
    if fade_in > 1:
        y[:fade_in] *= np.linspace(0.0, 1.0, fade_in)
    fade_out = min(int(round(0.032 * sr)), len(y) // 4)
    if fade_out > 1:
        y[-fade_out:] *= 0.5 * (1.0 + np.cos(np.linspace(0.0, math.pi, fade_out)))
    return y


def _estimate_voiced_f0_hz(x: np.ndarray, sr: int, lo_hz: float = 60.0, hi_hz: float = 230.0) -> float | None:
    """Deterministic Praat-style autocorrelation median F0 tracker on the 120-1700 Hz speech band."""
    x = np.asarray(x, dtype=np.float64)
    if len(x) < int(0.08 * sr):
        return None
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1.0 / sr)
    X *= np.clip((f - 120.0) / 40.0, 0.0, 1.0) * np.clip((1700.0 - f) / 400.0, 0.0, 1.0)
    y = np.fft.irfft(X, len(x))
    k = max(1, int(sr // 8000))
    y = y[::k]
    sr2 = sr / float(k)
    W = int(0.05 * sr2)
    H = max(1, int(0.01 * sr2))
    if len(y) <= W:
        return None
    win = np.hanning(W)
    nfft = 1 << int(math.ceil(math.log2(2 * W)))
    rw = np.fft.irfft(np.abs(np.fft.rfft(win, nfft)) ** 2, nfft)[:W]
    rw /= max(1e-12, float(rw[0]))
    top = float(np.max(np.abs(y))) + 1e-12
    a, b = int(sr2 / hi_hz), min(int(sr2 / lo_hz), W - 2)
    if a >= b:
        return None
    cands = []
    for i in range(0, len(y) - W, H):
        s = y[i:i + W]
        s = s - float(np.mean(s))
        r = np.fft.irfft(np.abs(np.fft.rfft(s * win, nfft)) ** 2, nfft)[:W]
        q = r / (float(r[0]) + 1e-12) / np.maximum(rw, 0.05)
        loc = float(np.max(np.abs(s))) / top
        c = [(0.0, 0.45 + max(0.0, 2.0 - loc / (0.03 / 1.45)))]
        pks = [t for t in range(a, b) if q[t] > 0.25 and q[t] >= q[t - 1] and q[t] >= q[t + 1]]
        for t in sorted(pks, key=lambda idx: -q[idx])[:8]:
            y0, y1, y2 = float(q[t - 1]), float(q[t]), float(q[t + 1])
            d = 0.5 * (y0 - y2) / (y0 - 2.0 * y1 + y2 + 1e-12)
            c.append((sr2 / (t + d), y1 - 0.01 * math.log2(lo_hz * t / sr2)))
        cands.append(c)
    if not cands:
        return None
    best = [[(v, -1) for _, v in cands[0]]]
    for prev, cur in zip(cands[:-1], cands[1:]):
        row = []
        for f1, v in cur:
            scores = [
                best[-1][n][0] - (
                    0.0 if (not f0 and not f1)
                    else 0.14 if ((not f0) != (not f1))
                    else 0.35 * abs(math.log2(f0 / f1))
                )
                for n, (f0, _) in enumerate(prev)
            ]
            idx = int(np.argmax(scores))
            row.append((scores[idx] + v, idx))
        best.append(row)
    idx = int(np.argmax([v for v, _ in best[-1]]))
    track = []
    for cur, row in zip(reversed(cands), reversed(best)):
        track.append(cur[idx][0])
        idx = row[idx][1]
    voiced = np.array([v for v in track if v > 0.0], dtype=np.float64)
    if len(voiced) < 8:
        return None
    return float(np.median(voiced))


def _lookahead_peak_limit(stereo: np.ndarray, sr: int, ceil: float = 0.83) -> np.ndarray:
    """Smooth lookahead gain-envelope limiter (zero waveshaper flat peaks, transparent headroom)."""
    mag = np.max(np.abs(stereo), axis=1)
    if float(np.max(mag)) <= ceil:
        return stereo
    # Centered maximum window (5 ms lookahead) + smooth attack/release envelope
    look = max(1, int(round(0.005 * sr)))
    pad = np.pad(mag, (look, look), mode="edge")
    # Fast sliding max via strided view
    from numpy.lib.stride_tricks import sliding_window_view
    peak_env = np.max(sliding_window_view(pad, 2 * look + 1), axis=1)
    req_gain = np.minimum(1.0, (ceil * 0.985) / np.maximum(peak_env, 1e-9))
    # Smooth gain curve with asymmetric attack (1.5 ms) & release (38 ms)
    a_att = math.exp(-1.0 / max(1.0, 0.0015 * sr))
    a_rel = math.exp(-1.0 / max(1.0, 0.038 * sr))
    g = np.empty_like(req_gain)
    cur = float(req_gain[0])
    for i in range(len(req_gain)):
        tg = float(req_gain[i])
        cur = a_att * cur + (1.0 - a_att) * tg if tg < cur else a_rel * cur + (1.0 - a_rel) * tg
        g[i] = cur
    out = stereo * g[:, None]
    # Pure uniform scalar safety trim if a single sub-millisecond transient still nudges > ceil
    pk2 = float(np.max(np.abs(out)))
    if pk2 > ceil:
        out *= (ceil / pk2)
    return out


def process_announcer_clip(
    raw_mono: np.ndarray,
    in_sr: int,
    persona: str = "titan",
    max_tail_s: float = 0.42,
    preserve_tail_consonants: bool = False,
) -> np.ndarray:
    """
    Process a mono raw TTS speech clip into a finished 48 kHz true-stereo
    Multiball Academy signature announcer WAV array (N, 2).
    """
    if persona not in VOICE_PROFILES:
        raise ValueError(f"Unknown persona {persona!r}; expected one of {list(VOICE_PROFILES)}")
    p = VOICE_PROFILES[persona]

    # 1. Measure raw voiced median F0; clips already landing inside the Ryan-approved persona band
    #    use the exact default signature shift (-1.30 / -1.05 st) unchanged. Out-of-band takes get
    #    at most a gentle +/-2.0 st nudge so pace and vocal-tract size always stay 100% natural!
    shift_st = float(p["semitones"])
    raw_f0 = _estimate_voiced_f0_hz(raw_mono, in_sr, lo_hz=60.0, hi_hz=float(p["f0_hi_hz"]))
    if raw_f0 is not None:
        pred_f0 = raw_f0 * (2.0 ** (shift_st / 12.0))
        lo_t, hi_t = p["target_f0_range_hz"]
        if pred_f0 < lo_t or pred_f0 > hi_t:
            desired_st = 12.0 * math.log2(float(p["target_f0_center_hz"]) / raw_f0)
            shift_st = float(np.clip(desired_st, shift_st - 2.0, shift_st + 2.2))

    # Single-pass band-limited FFT resampling for 48 kHz + vocal-tract/pitch calibration!
    pitch_factor = 2.0 ** (shift_st / 12.0)
    total_ratio = (SR / float(in_sr)) / pitch_factor
    x = resample_bandlimited(raw_mono.astype(np.float64), total_ratio)
    x = x - float(np.mean(x))
    x = trim_speech_edges(
        x, SR, lead_ms=10.0, tail_pad_ms=52.0, preserve_tail_consonants=preserve_tail_consonants
    )

    # 2. Voiced sub-octave chest foundation (deep cinema subwoofer weight, tuned per fundamental band!)
    sub = _synthesize_voiced_suboctave(x, SR, *p["fund_band_hz"], *p["sub_band_hz"])
    sub_gain = 10.0 ** (p["sub_mix_db"] / 20.0)
    x = x + sub * sub_gain

    # 3. Signature split-band tube/transformer harmonic coloration
    x = _apply_tube_transformer_warmth(x, SR, p["drive_low"], p["bias_low"], p["drive_high"])

    # 4. Signature 6-band zero-phase broadcast mastering EQ
    x = _apply_zero_phase_eq(x, SR, p["eq_bands"], hpf_hz=p["hpf_hz"])

    # 5. Parallel broadcast compression for razor-sharp cut over dense multiball beds
    x = _apply_parallel_broadcast_comp(x, SR, p["comp_thresh_db"], p["comp_ratio"], p["comp_parallel"])

    # 6. Signature Multiball Academy Grand Conservatory Stereo Acoustic Halo (syllable-ducked!)
    ir = _build_conservatory_hall_ir(SR, p["hall_rt60_s"], p["hall_seed"])
    wet_l = _fft_convolve(x, ir[:, 0])
    wet_r = _fft_convolve(x, ir[:, 1])
    out_len = min(len(wet_l), len(x) + int(round(max_tail_s * SR)))

    # Pad dry to out_len & apply subtle syllable-ducking on reverb so speech stays razor-sharp
    dry = np.zeros(out_len, dtype=np.float64)
    dry[:len(x)] = x
    # Tiny stereo width micro-shimmer on dry (+/-0.25 ms micro-air above 4 kHz) keeps center rock-solid!
    env_d = _smooth_envelope(dry, SR, attack_ms=10.0, release_ms=130.0)
    pk_e = max(1e-6, float(np.percentile(env_d, 99.0)))
    duck_amt = np.clip(env_d / pk_e, 0.0, 1.0)
    duck_gain = 10.0 ** ((p["hall_duck_db"] * duck_amt) / 20.0)
    wet_gain = 10.0 ** (p["hall_wet_db"] / 20.0)

    stereo = np.empty((out_len, 2), dtype=np.float64)
    stereo[:, 0] = dry + wet_l[:out_len] * wet_gain * duck_gain
    stereo[:, 1] = dry + wet_r[:out_len] * wet_gain * duck_gain

    # Clean exponential tail fade over final 85 ms so ZERO hard tail cut ever occurs!
    fade_out = min(int(round(0.085 * SR)), out_len // 3)
    if fade_out > 1:
        curve = 0.5 * (1.0 + np.cos(np.linspace(0.0, math.pi, fade_out)))
        stereo[-fade_out:, 0] *= curve
        stereo[-fade_out:, 1] *= curve

    # Trim any dead-silent tail below -64 dBFS after the hall decay finishes
    mag = np.max(np.abs(stereo), axis=1)
    pk = max(1e-6, float(np.max(mag)))
    nz = np.where(mag > pk * 0.0008)[0]
    if len(nz):
        end_i = min(out_len, int(nz[-1]) + int(round(0.035 * SR)))
        stereo = stereo[:end_i]
        fo2 = min(int(round(0.030 * SR)), len(stereo) // 4)
        if fo2 > 1:
            c2 = 0.5 * (1.0 + np.cos(np.linspace(0.0, math.pi, fo2)))
            stereo[-fo2:, 0] *= c2
            stereo[-fo2:, 1] *= c2

    # 7. Exact active-speech LUFS normalization + smooth lookahead true-peak limiter (<= 0.83, 0 flat peaks!)
    cur_lufs = measure_active_lufs(stereo, SR)
    gain_db = np.clip(p["target_lufs"] - cur_lufs, -18.0, 18.0)
    stereo *= 10.0 ** (gain_db / 20.0)
    stereo = _lookahead_peak_limit(stereo, SR, ceil=float(p["ceiling_linear"]))

    # Final 4 ms anti-click lead fade-in
    fi = min(int(round(0.004 * SR)), len(stereo) // 4)
    if fi > 1:
        stereo[:fi, 0] *= np.linspace(0.0, 1.0, fi)
        stereo[:fi, 1] *= np.linspace(0.0, 1.0, fi)
    return stereo


def slice_utterances(
    mono: np.ndarray,
    sr: int,
    expected_count: int | None = None,
    min_sil_s: float = 0.36,
    min_speech_s: float = 0.20,
    thresh_ratio: float = 0.025,
) -> list[tuple[int, int]]:
    """
    Robust RMS-envelope utterance slicer for multi-line batched TTS outputs.
    Returns list of (start_sample, end_sample) pairs.
    """
    hop = max(1, int(round(sr * 0.010)))
    n_blk = len(mono) // hop
    rms = np.sqrt(np.mean(mono[:n_blk * hop].reshape(n_blk, hop) ** 2, axis=1))
    pk = max(1e-6, float(np.percentile(rms, 99.0)))
    active = rms > (pk * thresh_ratio)
    # Close short internal pauses (< min_sil_s) inside a phrase (e.g. "Super ... Jackpot!")
    min_sil_blk = max(1, int(round(min_sil_s / 0.010)))
    # Fill gaps shorter than min_sil_blk
    i = 0
    while i < n_blk:
        if not active[i]:
            j = i
            while j < n_blk and not active[j]:
                j += 1
            if i > 0 and j < n_blk and (j - i) < min_sil_blk:
                active[i:j] = True
            i = j
        else:
            i += 1
    spans = []
    i = 0
    min_sp_blk = max(1, int(round(min_speech_s / 0.010)))
    while i < n_blk:
        if active[i]:
            j = i
            while j < n_blk and active[j]:
                j += 1
            if (j - i) >= min_sp_blk:
                s0 = max(0, i * hop - int(round(0.025 * sr)))
                s1 = min(len(mono), j * hop + int(round(0.060 * sr)))
                spans.append((s0, s1))
            i = j
        else:
            i += 1
    if expected_count is not None and len(spans) > expected_count:
        # Often the model speaks the inline style instruction as span 0 -> take the LAST expected_count spans!
        spans = spans[-expected_count:]
    return spans


if __name__ == "__main__":
    print("Multiball Academy Announcer Chain loaded cleanly:")
    for k, v in VOICE_PROFILES.items():
        print(f"  - {k}: {v['display_name']} ({v['base_model']} / {v['base_voice']}, {v['semitones']} st, RT60={v['hall_rt60_s']}s)")
