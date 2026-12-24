#!/usr/bin/env python3
"""
Builds tools/art/tables/abyss_carnival/audio/:
  - Decodes Lyria 4 music masters to 48 kHz 16-bit stereo WAV, aligns exact
    musical bar lengths, applies equal-power seamless loop crossfading, and
    normalizes loudness.
  - Synthesizes 13 layered 48 kHz 16-bit stereo arcade pinball SFX WAVs
    deterministically using numpy DSP.
  - Writes audio/audio.json with loop points, loudness stats, and event triggers.
"""

import json
import math
import os
import subprocess
import tempfile
import wave
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
AUDIO_DIR = HERE / "audio"
RAW_DIR = Path(os.environ.get("ABYSS_AUDIO_RAW", str(HERE / "masters")))
SR = 48000


def write_wav_stereo(path: Path, data: np.ndarray):
    """Write float32/float64 stereo array [-1, 1] as 48 kHz 16-bit PCM WAV."""
    if data.ndim == 1:
        data = np.stack([data, data], axis=1)
    peak = float(np.max(np.abs(data))) if data.size else 0.0
    if peak > 0.96:
        data = data * (0.96 / peak)
    pcm = np.clip(np.round(data * 32767.0), -32768, 32767).astype(np.int16)
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm.tobytes())
    return measure_stats(pcm.astype(np.float64) / 32768.0)


def read_wav_stereo(path: Path) -> np.ndarray:
    with wave.open(str(path), "rb") as wf:
        assert wf.getframerate() == SR
        assert wf.getsampwidth() == 2
        ch = wf.getnchannels()
        raw = np.frombuffer(wf.readframes(wf.getnframes()), dtype=np.int16).astype(np.float64) / 32768.0
    if ch == 1:
        return np.stack([raw, raw], axis=1)
    return raw.reshape(-1, ch)[:, :2]


def measure_stats(stereo: np.ndarray):
    rms = float(np.sqrt(np.mean(stereo ** 2) + 1e-12))
    peak = float(np.max(np.abs(stereo)) + 1e-12)
    rms_db = round(20.0 * math.log10(rms), 2)
    peak_db = round(20.0 * math.log10(peak), 2)
    # K-weighting approximation for broadband stereo music/SFX (~rms_db - 0.6)
    approx_lufs = round(rms_db - 0.6, 2)
    return {
        "samples": int(stereo.shape[0]),
        "durationSeconds": round(stereo.shape[0] / SR, 4),
        "rmsDbfs": rms_db,
        "peakDbfs": peak_db,
        "approxLufs": approx_lufs,
    }


def process_music_track(raw_file: Path, out_name: str, bpm: float, bars: int, skip_bars: int, target_rms_db: float):
    """Decode MP3 -> 48k WAV via afconvert, cut exact musical bars, fold crossfade for clickless looping."""
    with tempfile.TemporaryDirectory() as td:
        tmp_mp3 = Path(td) / "in.mp3"
        tmp_wav = Path(td) / "out.wav"
        tmp_mp3.write_bytes(raw_file.read_bytes())
        subprocess.run(
            ["/usr/bin/afconvert", "-f", "WAVE", "-d", f"LEI16@{SR}", "-c", "2", str(tmp_mp3), str(tmp_wav)],
            check=True,
        )
        audio = read_wav_stereo(tmp_wav)

    # Trim leading near-silence (< -48 dBFS)
    env = np.max(np.abs(audio), axis=1)
    nz = np.nonzero(env > 0.004)[0]
    start_idx = int(nz[0]) if len(nz) else 0

    bar_sec = 4.0 * 60.0 / bpm
    loop_len = int(round(bars * bar_sec * SR))
    skip_len = int(round(skip_bars * bar_sec * SR))
    xfade = int(round(0.18 * SR))  # 180 ms equal-power loop seam crossfade

    # Make sure we have enough audio; fall back if shorter
    s0 = start_idx + skip_len
    if s0 + loop_len + xfade > audio.shape[0]:
        s0 = start_idx
    if s0 + loop_len + xfade > audio.shape[0]:
        loop_len = max(SR * 8, audio.shape[0] - s0 - xfade)

    body = audio[s0 : s0 + loop_len].copy()
    tail = audio[s0 + loop_len : s0 + loop_len + xfade].copy()
    if tail.shape[0] == xfade:
        t = np.linspace(0.0, 1.0, xfade)[:, None]
        fade_in = np.sin(t * math.pi * 0.5)
        fade_out = np.cos(t * math.pi * 0.5)
        body[:xfade] = body[:xfade] * fade_in + tail * fade_out

    # Normalize RMS to target_rms_db with gentle tanh soft-clip safety
    cur_rms = float(np.sqrt(np.mean(body ** 2) + 1e-12))
    target_rms = 10.0 ** (target_rms_db / 20.0)
    gain = min(target_rms / cur_rms, 4.0)
    body = np.tanh(body * gain * 0.92) / math.tanh(0.92) * 0.89

    out_path = AUDIO_DIR / out_name
    stats = write_wav_stereo(out_path, body)
    return stats


# ---- DSP Helpers for Arcade SFX ---------------------------------------------
def t_arr(dur: float) -> np.ndarray:
    return np.arange(int(round(dur * SR)), dtype=np.float64) / SR


def env_ad(t: np.ndarray, a: float, d: float) -> np.ndarray:
    att = np.clip(t / max(a, 1e-5), 0.0, 1.0)
    dec = np.exp(-np.maximum(0.0, t - a) / max(d, 1e-5))
    return att * dec


def stereo_chorus_reverb(mono: np.ndarray, wet=0.28, seed=1) -> np.ndarray:
    rng = np.random.default_rng(seed)
    n = len(mono)
    L = mono.copy()
    R = mono.copy()
    taps = [(0.013, 0.35), (0.021, 0.28), (0.034, 0.22), (0.052, 0.16), (0.079, 0.11)]
    for idx, (delay_s, g) in enumerate(taps):
        d_l = int((delay_s + rng.uniform(-0.002, 0.002)) * SR)
        d_r = int((delay_s * 1.13 + rng.uniform(-0.002, 0.002)) * SR)
        if d_l < n:
            L[d_l:] += mono[: n - d_l] * g * wet * (1 if idx % 2 == 0 else -1)
        if d_r < n:
            R[d_r:] += mono[: n - d_r] * g * wet * (-1 if idx % 2 == 0 else 1)
    return np.stack([L, R], axis=1)


def fm_tone(t: np.ndarray, f0: np.ndarray, ratio: float, idx_env: np.ndarray) -> np.ndarray:
    phase_c = 2.0 * math.pi * np.cumsum(f0) / SR
    phase_m = 2.0 * math.pi * np.cumsum(f0 * ratio) / SR
    return np.sin(phase_c + idx_env * np.sin(phase_m))


def build_sfx():
    specs = []

    # 1. Jellyfish Bumper: electric zap + watery boing + glass ping
    t = t_arr(0.24)
    f = 190.0 + 760.0 * np.exp(-t / 0.028) + 45.0 * np.sin(2 * math.pi * 28.0 * t)
    body = fm_tone(t, f, 2.5, 3.2 * np.exp(-t / 0.04)) * env_ad(t, 0.002, 0.065)
    sparkle = np.sin(2 * math.pi * 2960.0 * t) * env_ad(t, 0.001, 0.035) * 0.35
    sig = stereo_chorus_reverb(body * 0.85 + sparkle, wet=0.22, seed=11)
    specs.append(("sfx_bumper_jelly.wav", ["bumper_jelly_cyan", "bumper_jelly_magenta", "bumper_jelly_lime", "bumper_jelly_uv"],
                  "Electric jellyfish zap-boing with bubbly FM overtone and glass chime", write_wav_stereo(AUDIO_DIR / "sfx_bumper_jelly.wav", sig * 0.85)))

    # 2. Slingshot: crisp rubber punch + twin carnival chirp
    t = t_arr(0.18)
    rng = np.random.default_rng(12)
    snap = rng.normal(0, 1, len(t)) * env_ad(t, 0.001, 0.012) * 0.45
    f = 320.0 + 540.0 * (1.0 - np.exp(-t / 0.045))
    chirp = fm_tone(t, f, 2.0, 1.8 * np.exp(-t / 0.05)) * env_ad(t, 0.002, 0.055)
    sig = stereo_chorus_reverb(snap + chirp * 0.8, wet=0.18, seed=12)
    specs.append(("sfx_slingshot.wav", ["slingshot_left", "slingshot_right"],
                  "Pneumatic arcade rubber snap plus rising brass-marimba chirp", write_wav_stereo(AUDIO_DIR / "sfx_slingshot.wav", sig * 0.88)))

    # 3. Ramp Whoosh: sweeping aquatic neon filter + sparkling ascending bell arpeggio
    t = t_arr(0.78)
    f_sweep = 260.0 * (12.0 ** (t / 0.78))
    whoosh = fm_tone(t, f_sweep, 1.5, 2.0 * np.sin(math.pi * t / 0.78)) * np.sin(math.pi * t / 0.78) * 0.35
    notes = [587.33, 698.46, 880.0, 1046.5, 1174.66, 1396.91, 1760.0]
    arp = np.zeros_like(t)
    for k, nf in enumerate(notes):
        t0 = k * 0.085
        m = np.maximum(0.0, t - t0)
        mask = (t >= t0).astype(np.float64)
        arp += mask * (np.sin(2 * math.pi * nf * m) + 0.4 * np.sin(2 * math.pi * nf * 2.0 * m)) * np.exp(-m / 0.12) * 0.25
    sig = stereo_chorus_reverb(whoosh + arp, wet=0.38, seed=13)
    specs.append(("sfx_ramp_whoosh.wav", ["ramp_coral_coaster", "ramp_abyss_drop", "ramp_pier_diverter"],
                  "Rising liquid-neon sweep with sparkling 7-note D Dorian bell cascade", write_wav_stereo(AUDIO_DIR / "sfx_ramp_whoosh.wav", sig * 0.85)))

    # 4. Anglerfish Jaw / Gulp: mechanical brass gear groan + deep sub-bass monster gulp + electric lure crackle
    t = t_arr(0.72)
    rng = np.random.default_rng(14)
    f_sub = 135.0 * np.exp(-t / 0.22) + 46.0
    sub = np.tanh(2.4 * fm_tone(t, f_sub, 1.5, 2.5 * np.exp(-t / 0.25))) * env_ad(t, 0.015, 0.28)
    gear = np.sin(2 * math.pi * 62.0 * t + 4.0 * np.sin(2 * math.pi * 19.0 * t)) * env_ad(t, 0.01, 0.16) * 0.35
    crackle = (rng.normal(0, 1, len(t)) * (np.sin(2 * math.pi * 45.0 * t) > 0.6)) * env_ad(t, 0.04, 0.25) * 0.22
    sig = stereo_chorus_reverb(sub * 0.78 + gear + crackle, wet=0.32, seed=14)
    specs.append(("sfx_anglerfish_jaw.wav", ["toy_anglerfish_open", "toy_anglerfish_bash"],
                  "Riveted brass gear groan, cavernous sub-bass gulp, and neon lure arc", write_wav_stereo(AUDIO_DIR / "sfx_anglerfish_jaw.wav", sig * 0.90)))

    # 5. Ball Lock: mechanical clunk + rising 4-note brass-and-bell fanfare
    t = t_arr(1.20)
    clunk = np.sin(2 * math.pi * 140.0 * t) * env_ad(t, 0.002, 0.045) * 0.75
    fanfare = np.zeros_like(t)
    chord_notes = [(0.06, 293.66), (0.20, 349.23), (0.34, 440.0), (0.50, 587.33), (0.50, 880.0), (0.50, 1174.66)]
    for t0, nf in chord_notes:
        m = np.maximum(0.0, t - t0)
        mask = (t >= t0).astype(np.float64)
        brass = np.tanh(1.8 * (np.sin(2 * math.pi * nf * m) + 0.6 * np.sin(4 * math.pi * nf * m) + 0.3 * np.sin(6 * math.pi * nf * m)))
        fanfare += mask * brass * env_ad(m, 0.012, 0.32) * 0.24
    sig = stereo_chorus_reverb(clunk + fanfare, wet=0.35, seed=15)
    specs.append(("sfx_ball_lock.wav", ["hole_maw_lock", "hole_pearl_cannon"],
                  "Mechanical throat lock clunk into triumphant 4-note brass carnival fanfare", write_wav_stereo(AUDIO_DIR / "sfx_ball_lock.wav", sig * 0.88)))

    # 6. Jackpot / Super Jackpot: explosive brass chord + gleaming bell waterfall + neon laser sweep
    t = t_arr(1.48)
    chord = np.zeros_like(t)
    for nf in (293.66, 440.0, 587.33, 739.99, 880.0):
        chord += np.tanh(2.0 * (np.sin(2 * math.pi * nf * t) + 0.5 * np.sin(4 * math.pi * nf * t))) * env_ad(t, 0.008, 0.55) * 0.18
    bells = np.zeros_like(t)
    scale = [587.33, 659.25, 739.99, 880.0, 987.77, 1174.66, 1318.51, 1479.98, 1760.0, 2349.32]
    for k, nf in enumerate(scale):
        t0 = 0.08 + k * 0.068
        m = np.maximum(0.0, t - t0)
        mask = (t >= t0).astype(np.float64)
        bells += mask * fm_tone(m, np.full_like(m, nf), 3.0, 2.2 * np.exp(-m / 0.14)) * env_ad(m, 0.002, 0.22) * 0.18
    laser = fm_tone(t, 280.0 + 1800.0 * np.exp(-t / 0.22), 1.0, np.zeros_like(t)) * env_ad(t, 0.005, 0.24) * 0.22
    sig = stereo_chorus_reverb(chord + bells + laser, wet=0.40, seed=16)
    specs.append(("sfx_jackpot.wav", ["multiball_jackpot", "multiball_super_jackpot", "wizard_super_jackpot"],
                  "Explosive arcade brass stab with sparkling 10-bell waterfall and neon sweep", write_wav_stereo(AUDIO_DIR / "sfx_jackpot.wav", sig * 0.90)))

    # 7. Spinner Tick: ultra-crisp 50 ms brass starfish click
    t = t_arr(0.055)
    tick = (np.sin(2 * math.pi * 1680.0 * t) + 0.7 * np.sin(2 * math.pi * 3140.0 * t)) * env_ad(t, 0.001, 0.014)
    sig = stereo_chorus_reverb(tick, wet=0.10, seed=17)
    specs.append(("sfx_spinner_tick.wav", ["spinner_left_orbit", "spinner_center_jelly"],
                  "Crisp metallic brass starfish click (pitch-shifted per spin by engine)", write_wav_stereo(AUDIO_DIR / "sfx_spinner_tick.wav", sig * 0.85)))

    # 8. Drop Target: punchy carnival booth knock + glassy pop
    t = t_arr(0.16)
    f = 420.0 * np.exp(-t / 0.03) + 160.0
    knock = fm_tone(t, f, 2.4, 2.8 * np.exp(-t / 0.025)) * env_ad(t, 0.001, 0.045)
    sig = stereo_chorus_reverb(knock, wet=0.16, seed=18)
    specs.append(("sfx_drop_target.wav", ["drop_maw_m", "drop_maw_a", "drop_maw_w", "drop_ride_r", "drop_ride_i", "drop_ride_d"],
                  "Punchy brass-and-wood carnival target knock with glassy resonance", write_wav_stereo(AUDIO_DIR / "sfx_drop_target.wav", sig * 0.88)))

    # 9. Standup Target: bright shell ping
    t = t_arr(0.15)
    ping = fm_tone(t, np.full_like(t, 1174.66), 2.756, 2.0 * np.exp(-t / 0.03)) * env_ad(t, 0.001, 0.055)
    sig = stereo_chorus_reverb(ping, wet=0.22, seed=19)
    specs.append(("sfx_standup_target.wav", ["standup_c", "standup_a1", "standup_r", "standup_n", "standup_i", "standup_v", "standup_a2", "standup_l", "standup_fun_f", "standup_fun_u", "standup_fun_n"],
                  "Bright crystalline sea-shell target ping", write_wav_stereo(AUDIO_DIR / "sfx_standup_target.wav", sig * 0.84)))

    # 10. Captive Nautilus: resonant hollow sonar/conch bell
    t = t_arr(0.38)
    sonar = (np.sin(2 * math.pi * 783.99 * t) + 0.55 * np.sin(2 * math.pi * 1567.98 * t) + 0.3 * np.sin(2 * math.pi * 2351.97 * t)) * env_ad(t, 0.002, 0.14)
    sig = stereo_chorus_reverb(sonar, wet=0.36, seed=20)
    specs.append(("sfx_captive_nautilus.wav", ["captive_nautilus"],
                  "Resonant submarine sonar and nautilus bell strike", write_wav_stereo(AUDIO_DIR / "sfx_captive_nautilus.wav", sig * 0.85)))

    # 11. Kickback: hydraulic piston punch + upward aqua laser whip
    t = t_arr(0.34)
    f = 180.0 + 1350.0 * (t / 0.34) ** 1.4
    whip = fm_tone(t, f, 2.0, 2.5 * np.exp(-t / 0.14)) * env_ad(t, 0.003, 0.14)
    thump = np.sin(2 * math.pi * 95.0 * t) * env_ad(t, 0.002, 0.05) * 0.7
    sig = stereo_chorus_reverb(whip * 0.75 + thump, wet=0.25, seed=21)
    specs.append(("sfx_kickback.wav", ["kickback_left"],
                  "Pressurized hydraulic piston kick plus upward neon laser whip", write_wav_stereo(AUDIO_DIR / "sfx_kickback.wav", sig * 0.90)))

    # 12. Ball Drain: comic descending bubbling synth trombone glissando + rising bubbles
    t = t_arr(1.12)
    f_down = 440.0 * np.exp(-t / 0.38) + 65.0
    gliss = np.tanh(1.6 * fm_tone(t, f_down, 2.0, 1.5 * np.exp(-t / 0.45))) * env_ad(t, 0.01, 0.45) * 0.65
    bub = np.zeros_like(t)
    for k in range(7):
        t0 = 0.25 + k * 0.105
        m = np.maximum(0.0, t - t0)
        mask = (t >= t0).astype(np.float64)
        fb = (280.0 + k * 75.0) * (1.0 + 1.4 * np.minimum(m / 0.07, 1.0))
        bub += mask * np.sin(2 * math.pi * np.cumsum(fb) / SR) * env_ad(m, 0.004, 0.03) * 0.22
    sig = stereo_chorus_reverb(gliss + bub, wet=0.35, seed=22)
    specs.append(("sfx_drain.wav", ["ball_drain"],
                  "Descending bubbly underwater trombone glissando into rising bubbles", write_wav_stereo(AUDIO_DIR / "sfx_drain.wav", sig * 0.85)))

    # 13. Game Over: wistful descending fairground calliope cadence into deep trench gong
    t = t_arr(2.35)
    cadence = [(0.0, 587.33, 0.28), (0.30, 523.25, 0.28), (0.60, 440.0, 0.32), (0.95, 392.0, 0.36), (1.32, 293.66, 0.95)]
    out = np.zeros_like(t)
    for t0, nf, dc in cadence:
        m = np.maximum(0.0, t - t0)
        mask = (t >= t0).astype(np.float64)
        vib = 1.0 + 0.008 * np.sin(2 * math.pi * 5.2 * m)
        organ = np.sin(2 * math.pi * nf * vib * m) + 0.45 * np.sin(4 * math.pi * nf * vib * m) + 0.2 * np.sin(6 * math.pi * nf * m)
        out += mask * organ * env_ad(m, 0.015, dc) * 0.28
    # Deep resonant gong on final note
    m_g = np.maximum(0.0, t - 1.32)
    gong = (t >= 1.32) * (np.sin(2 * math.pi * 73.42 * m_g) + 0.5 * np.sin(2 * math.pi * 146.83 * m_g) + 0.3 * np.sin(2 * math.pi * 224.0 * m_g)) * env_ad(m_g, 0.01, 0.65) * 0.45
    sig = stereo_chorus_reverb(out + gong, wet=0.45, seed=23)
    specs.append(("sfx_game_over.wav", ["game_over"],
                  "Descending fairground calliope cadence resolving into deep ocean-trench gong", write_wav_stereo(AUDIO_DIR / "sfx_game_over.wav", sig * 0.88)))

    return specs


def main():
    AUDIO_DIR.mkdir(parents=True, exist_ok=True)
    entries = []

    music_defs = [
        ("main_raw.bin", "music_main_loop.wav", 136.0, 16, 4, -14.0, ["gameplay_main", "mode_default"], "136 BPM D Dorian bioluminescent deep-sea carnival main loop"),
        ("multiball_raw.bin", "music_multiball.wav", 152.0, 16, 4, -12.5, ["multiball_feeding_frenzy", "multiball_tidal_surge", "multiball_carousel_chaos"], "152 BPM E Minor high-adrenaline multiball loop"),
        ("wizard_raw.bin", "music_wizard_mode.wav", 162.0, 16, 4, -12.0, ["wizard_grand_abyss_parade"], "162 BPM F# Minor -> A Major Grand Abyss Parade wizard loop"),
    ]
    for raw_name, out_name, bpm, bars, skip_bars, lufs, triggers, desc in music_defs:
        raw_p = RAW_DIR / raw_name
        stats = process_music_track(raw_p, out_name, bpm, bars, skip_bars, lufs)
        entries.append({
            "file": out_name,
            "category": "music",
            "source": "lyria-4",
            "description": desc,
            "sampleRate": SR,
            "channels": 2,
            "bitDepth": 16,
            "bpm": bpm,
            "loopable": True,
            "loopStartSample": 0,
            "loopEndSample": stats["samples"],
            "triggerEvents": triggers,
            **stats,
        })
        print(f"Music {out_name}: {stats}")

    for fname, triggers, desc, stats in build_sfx():
        entries.append({
            "file": fname,
            "category": "sfx",
            "source": "python_dsp_synth (make_audio.py)",
            "description": desc,
            "sampleRate": SR,
            "channels": 2,
            "bitDepth": 16,
            "loopable": False,
            "loopStartSample": None,
            "loopEndSample": None,
            "triggerEvents": triggers,
            **stats,
        })
        print(f"SFX   {fname}: {stats}")

    manifest = {
        "schemaVersion": "1.0",
        "tableId": "abyss_carnival",
        "format": "48 kHz 16-bit PCM WAV (stereo)",
        "files": entries,
    }
    (AUDIO_DIR / "audio.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {AUDIO_DIR / 'audio.json'} ({len(entries)} tracks/SFX)")


if __name__ == "__main__":
    main()
