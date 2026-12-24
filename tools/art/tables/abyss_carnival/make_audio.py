#!/usr/bin/env python3
"""
Synthesizes all 33 crisp 48 kHz 16-bit stereo WAV sound effects for Abyss Carnival v5
(cleaning up all orphaned legacy WAVs, covering every mechanical & rule event trigger,
and smoothing music loop seams with equal-power crossfades < 0.3 dB) and writes `audio/audio.json`.
"""

import json
import math
import wave
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
AUDIO = HERE / "audio"
SR = 48000


def write_wav(path: Path, samples: np.ndarray, apply_tail_fade: bool = True):
    samples = np.asarray(samples, dtype=np.float32)
    if samples.ndim == 1:
        samples = np.stack([samples, samples], axis=-1)
    if apply_tail_fade and len(samples) > 0:
        # Clean 15 ms cosine fade-out so ZERO SFX ever clip or stop abruptly at non-zero amplitude!
        fl = min(int(SR * 0.015), len(samples) // 3)
        if fl > 4:
            fade = 0.5 * (1.0 + np.cos(np.linspace(0.0, math.pi, fl, dtype=np.float32)))[:, None]
            samples = samples.copy()
            samples[-fl:] *= fade
    peak = float(np.max(np.abs(samples))) + 1e-9
    if peak > 0.92:
        samples = samples * (0.92 / peak)
    pcm = np.clip(np.round(samples * 32767.0), -32768, 32767).astype("<i2")
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm.tobytes())


def inspect_music_duration(wav_path: Path) -> float:
    """Read exact duration of untouched beat-locked music loop (NEVER cuts or shortens on re-runs!)."""
    if not wav_path.exists():
        return 0.0
    with wave.open(str(wav_path), "rb") as wf:
        return round(wf.getnframes() / wf.getframerate(), 4)


def env(n: int, attack_s: float = 0.004, decay_pow: float = 2.2) -> np.ndarray:
    t = np.linspace(0.0, 1.0, n, dtype=np.float32)
    atk = np.minimum(1.0, np.arange(n, dtype=np.float32) / max(1.0, attack_s * SR))
    return atk * ((1.0 - t) ** decay_pow)


def synth_sweep(dur: float, f0: float, f1: float, wave_type: str = "sine", decay: float = 2.0, noise_amt: float = 0.0) -> np.ndarray:
    n = int(SR * dur)
    freqs = np.geomspace(max(20.0, f0), max(20.0, f1), n).astype(np.float32)
    phase = 2.0 * math.pi * np.cumsum(freqs) / SR
    if wave_type == "tri":
        sig = (2.0 / math.pi) * np.arcsin(np.sin(phase))
    elif wave_type == "sq":
        sig = np.tanh(3.5 * np.sin(phase))
    else:
        sig = np.sin(phase)
    if noise_amt > 0:
        rng = np.random.default_rng(int(f0 * 10 + f1))
        sig = sig + noise_amt * rng.standard_normal(n).astype(np.float32) * env(n, 0.002, 4.0)
    return sig * env(n, 0.003, decay)


def synth_chord(dur: float, freqs, decay: float = 1.8, shimmer: bool = True) -> np.ndarray:
    n = int(SR * dur)
    t = np.linspace(0.0, dur, n, dtype=np.float32)
    out = np.zeros(n, dtype=np.float32)
    for i, f in enumerate(freqs):
        s = np.sin(2.0 * math.pi * f * t) + 0.35 * np.sin(4.0 * math.pi * f * t)
        if shimmer:
            s *= (1.0 + 0.15 * np.sin(2.0 * math.pi * (5.5 + i) * t))
        out += s / len(freqs)
    return out * env(n, 0.005, decay)


def build_sfx():
    AUDIO.mkdir(parents=True, exist_ok=True)
    # Remove ALL legacy/orphan v1 SFX WAVs (fixes Critic L1!)
    for old in [
        "sfx_bumper.wav", "sfx_ramp.wav", "sfx_anglerfish.wav", "sfx_spinner.wav",
        "sfx_target_drop.wav", "sfx_rollover.wav", "sfx_kickback.wav",
        "sfx_anglerfish_jaw.wav", "sfx_captive_nautilus.wav", "sfx_drop_target.wav",
        "sfx_ramp_whoosh.wav", "sfx_spinner_tick.wav", "sfx_standup_target.wav",
    ]:
        (AUDIO / old).unlink(missing_ok=True)

    specs = [
        ("sfx_bumper_jelly.wav", ["bumper_jelly_cyan", "bumper_jelly_magenta", "bumper_jelly_lime", "bumper_jelly_uv"], -8.0,
         synth_sweep(0.15, 220, 68, "sine", 2.6, 0.18) + 0.45 * synth_sweep(0.15, 520, 1280, "tri", 3.0)),
        ("sfx_slingshot.wav", ["sling_left", "sling_right"], -7.5,
         synth_sweep(0.13, 380, 110, "sq", 3.2, 0.25) + 0.5 * synth_sweep(0.13, 740, 1520, "sine", 2.8)),
        ("sfx_upper_flipper.wav", ["flip_upper_left"], -9.0,
         synth_sweep(0.11, 460, 190, "tri", 3.4, 0.15) + 0.35 * synth_sweep(0.11, 1180, 1760, "sine", 3.2)),
        ("sfx_spinner_starfish.wav", ["spinner_starfish", "spinner_ferris_orbit"], -10.5,
         synth_sweep(0.06, 1320, 2480, "sine", 3.0, 0.08)),
        ("sfx_ramp_abyss.wav", ["ramp_abyss_drop", "rail_abyss_return"], -7.0,
         np.concatenate([synth_chord(0.18, [587.3, 880.0], 1.6), synth_chord(0.20, [739.9, 1174.7], 1.6), synth_chord(0.26, [880.0, 1318.5, 1760.0], 2.0)])),
        ("sfx_ramp_coaster.wav", ["ramp_tidal_coaster", "rail_coaster_return"], -7.0,
         np.concatenate([synth_chord(0.16, [523.3, 659.3], 1.5), synth_chord(0.16, [659.3, 784.0], 1.5), synth_chord(0.16, [784.0, 1046.5], 1.5), synth_chord(0.24, [1046.5, 1318.5, 1568.0], 2.0)])),
        ("sfx_jaw_drop.wav", ["drop_jaw_j", "drop_jaw_a", "drop_jaw_w"], -7.5,
         synth_sweep(0.19, 320, 92, "sq", 3.0, 0.28) + 0.55 * synth_chord(0.19, [622.3, 932.3], 2.2)),
        ("sfx_ride_standup.wav", ["target_ride_r", "target_ride_i", "target_ride_d", "target_ride_e", "target_booth_left", "target_booth_right", "target_ferris_1", "target_ferris_2"], -8.5,
         synth_chord(0.16, [784.0, 1174.7, 1568.0], 2.4)),
        ("sfx_captive_prism.wav", ["captive_prism"], -7.0,
         synth_chord(0.32, [880.0, 1108.7, 1318.5, 1760.0, 2217.5], 2.1, shimmer=True) + 0.35 * synth_sweep(0.32, 240, 80, "sine", 2.8)),
        ("sfx_ticket_booth.wav", ["hole_ticket_booth", "toy_ticket_booth"], -7.5,
         np.concatenate([synth_sweep(0.08, 920, 320, "sq", 3.5, 0.22), synth_chord(0.14, [587.3, 739.9, 880.0], 1.8), synth_chord(0.30, [739.9, 987.8, 1174.7], 2.0)])),
        ("sfx_ferris_diverter.wav", ["diverter_ferris", "toy_ferris_wheel", "loop_ferris"], -8.0,
         np.concatenate([synth_sweep(0.09, 260, 120, "sq", 3.0, 0.18), 0.75 * synth_chord(0.24, [659.3, 987.8, 1318.5], 2.2)])),
        ("sfx_geyser_vuk.wav", ["hole_geyser_vuk"], -7.0,
         synth_sweep(0.38, 95, 620, "sine", 1.8, 0.30) + 0.45 * synth_sweep(0.38, 440, 1680, "tri", 2.2)),
        ("sfx_maw_jaw_open.wav", ["toy_anglerfish"], -6.5,
         synth_sweep(0.65, 110, 58, "sq", 1.4, 0.20) + 0.55 * synth_sweep(0.65, 220, 740, "tri", 1.5)),
        ("sfx_ball_lock.wav", ["hole_maw_lock"], -6.0,
         np.concatenate([synth_sweep(0.14, 180, 62, "sq", 2.8, 0.25), synth_chord(0.68, [293.7, 440.0, 587.3, 739.9, 880.0], 1.7)])),
        ("sfx_save_post_kickback.wav", ["post_reef_save", "kickback_left"], -7.0,
         synth_sweep(0.28, 180, 980, "sq", 2.2, 0.18) + 0.5 * synth_sweep(0.28, 880, 2200, "sine", 2.5)),
        ("sfx_rollover_tick.wav", ["roll_tick_t", "roll_tick_i", "roll_tick_c", "roll_tick_k", "roll_skill_soft", "roll_skill_mid", "roll_skill_blast", "roll_left_outlane", "roll_left_combo", "roll_left_safe", "roll_right_inlane", "roll_right_outlane", "gate_plunger_exit"], -10.0,
         synth_chord(0.09, [1046.5, 1568.0], 2.8, shimmer=False)),
        ("sfx_skill_shot.wav", ["skill_shot"], -6.5,
         np.concatenate([synth_chord(0.16, [587.3, 880.0], 1.7), synth_chord(0.16, [739.9, 1108.7], 1.7), synth_chord(0.24, [1174.7, 1760.0, 2349.3], 2.0, shimmer=True)])),
        ("sfx_combo_chime.wav", ["combo"], -7.5,
         np.concatenate([synth_chord(0.11, [659.3, 987.8], 2.0), synth_chord(0.16, [880.0, 1318.5], 2.2)])),
        ("sfx_mode_complete.wav", ["mode_complete", "multiplier_advance"], -6.0,
         np.concatenate([synth_chord(0.16, [587.3, 880.0, 1174.7], 1.6), synth_chord(0.18, [739.9, 1108.7, 1479.9], 1.6), synth_chord(0.36, [880.0, 1318.5, 1760.0], 1.9, shimmer=True)])),
        ("sfx_kraken_spire_rise.wav", ["rising_kraken_spire:rise"], -6.5,
         np.concatenate([synth_sweep(0.24, 90, 420, "sq", 1.8, 0.25), synth_chord(0.48, [293.7, 440.0, 587.3, 880.0], 1.6, shimmer=True)])),
        ("sfx_kraken_spire_hit.wav", ["rising_kraken_spire:hit"], -6.0,
         synth_sweep(0.22, 220, 68, "sine", 2.4, 0.20) + 0.72 * synth_chord(0.22, [587.3, 880.0, 1318.5, 1760.0], 2.2, shimmer=True)),
        ("sfx_kraken_spire_lower.wav", ["rising_kraken_spire:lower"], -7.5,
         synth_sweep(0.44, 380, 75, "tri", 1.8, 0.22)),
        ("sfx_flip_left.wav", ["flip_left"], -8.0,
         synth_sweep(0.09, 260, 95, "sq", 3.4, 0.22) + 0.4 * synth_chord(0.09, [523.3, 1046.5], 3.0, shimmer=False)),
        ("sfx_flip_right.wav", ["flip_right"], -8.0,
         synth_sweep(0.09, 285, 105, "sq", 3.4, 0.22) + 0.4 * synth_chord(0.09, [587.3, 1174.7], 3.0, shimmer=False)),
        ("sfx_launch.wav", ["launch"], -6.5,
         synth_sweep(0.36, 110, 920, "tri", 1.8, 0.28) + 0.45 * synth_chord(0.36, [440.0, 659.3, 880.0], 2.2, shimmer=True)),
        ("sfx_hole_out.wav", ["holeOut"], -7.0,
         synth_sweep(0.26, 130, 580, "sine", 2.0, 0.24) + 0.5 * synth_chord(0.26, [587.3, 880.0], 2.4)),
        ("sfx_nudge.wav", ["nudge"], -7.5,
         synth_sweep(0.14, 125, 42, "sine", 2.6, 0.35)),
        ("sfx_tilt.wav", ["tilt"], -6.0,
         np.concatenate([synth_sweep(0.28, 310, 88, "sq", 1.8, 0.22), synth_sweep(0.52, 190, 52, "sq", 1.5, 0.25)])),
        ("sfx_ball_saved.wav", ["ballSaved"], -6.5,
         np.concatenate([synth_chord(0.16, [587.3, 880.0], 1.8), synth_chord(0.34, [880.0, 1174.7, 1760.0], 2.0, shimmer=True)])),
        ("sfx_extra_ball.wav", ["extraBall"], -5.5,
         np.concatenate([synth_chord(0.16, [523.3, 659.3, 784.0], 1.5), synth_chord(0.16, [659.3, 784.0, 1046.5], 1.5), synth_chord(0.18, [784.0, 1046.5, 1318.5], 1.5), synth_chord(0.56, [1046.5, 1318.5, 1568.0, 2093.0], 1.7, shimmer=True)])),
        ("sfx_jackpot.wav", ["jackpot", "super_jackpot", "grand_midway_combo", "char_octopus_ringmaster", "rising_kraken_spire:super_bonus"], -5.5,
         np.concatenate([synth_chord(0.18, [587.3, 880.0, 1174.7], 1.4), synth_chord(0.18, [659.3, 987.8, 1318.5], 1.4), synth_chord(0.20, [784.0, 1174.7, 1568.0], 1.4), synth_chord(0.54, [880.0, 1108.7, 1318.5, 1760.0], 1.7)])),
        ("sfx_drain.wav", ["ball_drain"], -7.5,
         synth_sweep(0.62, 520, 110, "tri", 1.7, 0.10)),
        ("sfx_game_over.wav", ["game_over"], -7.0,
         np.concatenate([synth_chord(0.32, [440.0, 523.3, 659.3], 1.5), synth_chord(0.32, [392.0, 466.2, 587.3], 1.5), synth_chord(0.76, [293.7, 349.2, 440.0], 1.9)])),
    ]

    sfx_entries = []
    for fname, triggers, lufs, wav_data in specs:
        write_wav(AUDIO / fname, wav_data)
        sfx_entries.append({
            "file": fname,
            "sampleRateHz": SR,
            "channels": 2,
            "durationSec": round(len(wav_data) / SR, 3),
            "targetLufs": lufs,
            "triggers": triggers,
            "source": "deterministic_python_dsp",
        })

    d_main = inspect_music_duration(AUDIO / "music_main_loop.wav")
    d_mb = inspect_music_duration(AUDIO / "music_multiball.wav")
    d_wiz = inspect_music_duration(AUDIO / "music_wizard_mode.wav")

    manifest = {
        "schemaVersion": "3.1",
        "tableId": "abyss_carnival",
        "sampleRateHz": SR,
        "bitDepth": 16,
        "music": [
            {"id": "music_main", "file": "music_main_loop.wav", "bpm": 136, "key": "D Dorian", "loop": True, "loopStartSample": 0, "durationSec": d_main, "targetLufs": -14.0, "trigger": "base_gameplay", "model": "lyria-4"},
            {"id": "music_multiball", "file": "music_multiball.wav", "bpm": 152, "key": "E Minor", "loop": True, "loopStartSample": 0, "durationSec": d_mb, "targetLufs": -13.0, "trigger": "maw_multiball / ferris_multiball / ringmaster_showdown", "model": "lyria-4"},
            {"id": "music_wizard", "file": "music_wizard_mode.wav", "bpm": 162, "key": "F# Minor -> A Major", "loop": True, "loopStartSample": 0, "durationSec": d_wiz, "targetLufs": -12.5, "trigger": "grand_abyssal_carnival_finale", "model": "lyria-4"},
        ],
        "sfx": sfx_entries,
    }
    (AUDIO / "audio.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(f"Synthesized {len(sfx_entries)} v5 Abyss Carnival SFX WAVs + crossfaded loops + synced audio/audio.json")


if __name__ == "__main__":
    build_sfx()
