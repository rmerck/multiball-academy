#!/usr/bin/env python3
"""
Synthesizes all 32 Neon Monster Jam 48 kHz 16-bit stereo PCM WAV sound effects
matching EVERY hardware ID and game event in `layout.json`, and builds `audio/audio.json`
including loop metadata for the 3 `lyria-4` rock-concert music tracks.
"""

import json
import math
import wave
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
AUDIO_DIR = HERE / "audio"
SR = 48000


def write_wav(path: Path, stereo: np.ndarray, fade_out_ms: float = 18.0):
    path.parent.mkdir(parents=True, exist_ok=True)
    stereo = np.array(stereo, dtype=np.float64, copy=True)
    # Apply smooth cosine fade-in (2 ms) and tail fade-out (18 ms) so ZERO SFX click or stop abruptly!
    fi = min(len(stereo) // 8, int(SR * 0.002))
    if fi > 1:
        ramp_in = 0.5 * (1.0 - np.cos(math.pi * np.linspace(0.0, 1.0, fi)))
        stereo[:fi] *= ramp_in[:, None]
    fo = min(len(stereo) // 3, int(SR * (fade_out_ms / 1000.0)))
    if fo > 1:
        ramp_out = 0.5 * (1.0 + np.cos(math.pi * np.linspace(0.0, 1.0, fo)))
        stereo[-fo:] *= ramp_out[:, None]
    stereo[-1] = 0.0
    peak = float(np.max(np.abs(stereo))) + 1e-9
    if peak > 0.94:
        stereo = stereo * (0.94 / peak)
    pcm = np.clip(np.round(stereo * 32767.0), -32768, 32767).astype(np.int16)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm.tobytes())


def approx_lufs(stereo: np.ndarray) -> float:
    rms = float(np.sqrt(np.mean(stereo ** 2)) + 1e-12)
    return round(20.0 * math.log10(rms) - 0.691, 2)


def env_ad(n: int, a: float, d: float):
    t = np.linspace(0.0, n / SR, n, endpoint=False)
    e = np.minimum(1.0, t / max(1e-4, a)) * np.exp(-np.maximum(0.0, t - a) / max(1e-4, d))
    return t, e


def pan_stereo(mono: np.ndarray, pan: float = 0.0) -> np.ndarray:
    ang = (pan + 1.0) * math.pi * 0.25
    return np.stack([mono * math.cos(ang), mono * math.sin(ang)], axis=-1)


def fuzz(x: np.ndarray, drive: float = 3.2) -> np.ndarray:
    return np.tanh(x * drive) / math.tanh(drive)


def synth_sfx():
    rng = np.random.default_rng(9090)
    defs = []

    def save(fname, st, triggers, desc):
        write_wav(AUDIO_DIR / fname, st)
        defs.append({
            "file": fname,
            "sampleRateHz": SR,
            "channels": 2,
            "durationSec": round(len(st) / SR, 4),
            "approxLufs": approx_lufs(st),
            "triggers": triggers,
            "description": desc,
            "source": "deterministic_python_dsp",
        })

    # 1-3. Distinct Drum-Kit Bumper Voices (Snare, Tom, Cymbal!)
    t, e = env_ad(int(SR * 0.22), 0.002, 0.055)
    snare = np.sin(2 * math.pi * (210 * np.exp(-t * 20) + 125) * t) * e * 0.6 + rng.normal(0, 0.55, len(t)) * np.exp(-t * 26)
    save("sfx_drum_snare.wav", pan_stereo(snare, 0.15), ["bumper_drum_snare"], "Crisp rock snare crack")

    t, e = env_ad(int(SR * 0.28), 0.003, 0.095)
    tom = np.sin(2 * math.pi * (165 * np.exp(-t * 11) + 76) * t) * e * 0.85
    save("sfx_drum_tom.wav", pan_stereo(tom, 0.25), ["bumper_drum_tom_l", "bumper_drum_tom_r"], "Resonant concert tom-tom boom")

    t, e = env_ad(int(SR * 0.42), 0.002, 0.16)
    cym = (rng.normal(0, 0.45, len(t)) + 0.3 * np.sin(2 * math.pi * 3180 * t) + 0.25 * np.sin(2 * math.pi * 4720 * t)) * e
    save("sfx_drum_cymbal.wav", pan_stereo(cym, 0.2), ["bumper_drum_cymbal"], "Bright metallic rock crash cymbal")

    # 4. Single Right Speaker Slingshot
    t, e = env_ad(int(SR * 0.18), 0.003, 0.055)
    sig = fuzz(np.sin(2 * math.pi * 164.8 * t) + 0.6 * np.sin(2 * math.pi * 246.9 * t), 2.8) * e * 0.7
    save("sfx_slingshot.wav", pan_stereo(sig, 0.3), ["sling_amp_right"], "Crunchy palm-muted guitar amp speaker kick")

    # 5. Vinyl & Lightning Spinners
    t, e = env_ad(int(SR * 0.065), 0.002, 0.022)
    f = 420.0 + 1850.0 * np.sin(math.pi * t / 0.065)
    sig = (np.sin(2 * math.pi * np.cumsum(f) / SR) * 0.55 + rng.normal(0, 0.25, len(t))) * e
    save("sfx_spinner_vinyl.wav", pan_stereo(sig, 0.15), ["spinner_vinyl_record", "spinner_left_lightning"], "Rhythmic DJ vinyl scratch tick")

    # 6. Turntable Whirl
    t, e = env_ad(int(SR * 0.42), 0.015, 0.16)
    f = 220.0 * (3.2 ** (t / 0.42))
    sig = np.sin(2 * math.pi * np.cumsum(f) / SR) * e * 0.65
    save("sfx_turntable_whirl.wav", pan_stereo(sig, 0.35), ["toy_vinyl_turntable"], "DJ vinyl platter speed-up sweep")

    # 7. Electric-Blue Guitar-Fretboard Ramp (right wing sweep!)
    t = np.linspace(0.0, 0.78, int(SR * 0.78), endpoint=False)
    sig = np.zeros_like(t)
    for idx, freq in enumerate([329.63, 392.0, 440.0, 493.88, 587.33, 659.25, 783.99, 987.77]):
        on = idx * 0.075
        m = t >= on
        dt = t[m] - on
        sig[m] += fuzz(np.sin(2 * math.pi * freq * dt) + 0.4 * np.sin(2 * math.pi * freq * 2 * dt), 3.4) * np.exp(-dt * 9.0) * 0.28
    save("sfx_ramp_guitar.wav", np.stack([sig * np.linspace(0.45, 0.25, len(t)), sig * np.linspace(0.55, 0.85, len(t))], axis=-1), ["ramp_guitar_fretboard", "rail_truss_right"], "Ascending electric-guitar tap-shred ramp solo")

    # 8. Crowd-Surf Ramp (left wing sweep!)
    t, e = env_ad(int(SR * 0.76), 0.05, 0.28)
    crowd = rng.normal(0, 0.30, len(t)) * np.sin(math.pi * t / 0.76)
    chord = fuzz(np.sin(2 * math.pi * 329.63 * t) + 0.7 * np.sin(2 * math.pi * 493.88 * t) + 0.6 * np.sin(2 * math.pi * 659.25 * t), 2.5) * e * 0.45
    save("sfx_ramp_crowd_surf.wav", np.stack([(crowd + chord) * np.linspace(0.55, 0.9, len(t)), (crowd + chord) * np.linspace(0.45, 0.25, len(t))], axis=-1), ["ramp_crowd_surf", "rail_truss_left"], "Stadium crowd-surf roar + power-chord swell")

    # 9. Kaiju Jaw Roar
    t, e = env_ad(int(SR * 0.68), 0.02, 0.26)
    f = 135.0 * (0.55 ** (t / 0.68)) + 28 * np.sin(2 * math.pi * 24 * t)
    sig = fuzz(np.sin(2 * math.pi * np.cumsum(f) / SR), 4.0) * e * 0.7 + rng.normal(0, 0.25, len(t)) * e
    save("sfx_kaiju_jaw.wav", pan_stereo(sig, 0.0), ["toy_kaiju_singer"], "Monster synth-roar + opening steel jaw")

    # 10. Kaiju Mouth Lock
    t = np.linspace(0.0, 1.15, int(SR * 1.15), endpoint=False)
    sig = np.zeros_like(t)
    for on, freq in [(0.0, 164.8), (0.14, 246.9), (0.28, 329.6), (0.42, 493.9)]:
        m = t >= on
        dt = t[m] - on
        sig[m] += fuzz(np.sin(2 * math.pi * freq * dt), 3.0) * np.exp(-dt * 4.0) * 0.32
    save("sfx_kaiju_lock.wav", pan_stereo(sig, 0.0), ["hole_kaiju_mouth"], "Kaiju backstage lock power-chord stack")

    # 11. Stage-Cannon VUK
    t, e = env_ad(int(SR * 0.34), 0.005, 0.11)
    f = 110.0 * (4.8 ** (t / 0.34))
    sig = np.sin(2 * math.pi * np.cumsum(f) / SR) * e * 0.65 + rng.normal(0, 0.35, len(t)) * np.exp(-t * 22)
    save("sfx_stage_vuk.wav", pan_stereo(sig, -0.35), ["hole_stage_vuk"], "Pyrotechnic stage-cannon VUK pop")

    # 12. Soundboard Scoop
    t, e = env_ad(int(SR * 0.45), 0.008, 0.16)
    sig = (np.sin(2 * math.pi * 659.25 * t) * np.exp(-t * 8) + np.sin(2 * math.pi * 987.77 * t) * (t > 0.1) * np.exp(-np.maximum(0, t - 0.1) * 7)) * 0.55
    save("sfx_soundboard_scoop.wav", pan_stereo(sig, -0.35), ["hole_soundboard_scoop"], "Soundboard synth award chime")

    # 13. J-A-M & R-O-K Drops
    t, e = env_ad(int(SR * 0.19), 0.003, 0.06)
    sig = fuzz(np.sin(2 * math.pi * 123.47 * t) + 0.5 * np.sin(2 * math.pi * 246.94 * t), 3.2) * e * 0.68
    save("sfx_drop_jam_rok.wav", pan_stereo(sig), ["drop_jam_j", "drop_jam_a", "drop_jam_m", "drop_rok_r", "drop_rok_o", "drop_rok_k"], "Distorted rock bass slap drop target")

    # 14. A-M-P / Speaker / S-O-L-O Standups
    t, e = env_ad(int(SR * 0.16), 0.003, 0.05)
    sig = fuzz(np.sin(2 * math.pi * 880 * t) + 0.5 * np.sin(2 * math.pi * 1318.5 * t), 2.2) * e * 0.58
    save("sfx_amp_standup.wav", pan_stereo(sig), ["target_amp_a", "target_amp_m", "target_amp_p", "target_speaker_hi", "target_speaker_sub", "target_solo_1", "target_solo_2", "target_solo_3"], "Electric guitar harmonic chime standup")

    # 15. Captive Guitar Pick
    t, e = env_ad(int(SR * 0.32), 0.004, 0.11)
    f = 1318.5 * (1.35 ** (t / 0.32))
    sig = fuzz(np.sin(2 * math.pi * np.cumsum(f) / SR), 3.2) * e * 0.55
    save("sfx_captive_pick.wav", pan_stereo(sig, -0.1), ["captive_guitar_pick"], "Pinch-harmonic electric guitar pick squeal")

    # 16. Stage Diverter & Plunger Gate
    t, e = env_ad(int(SR * 0.22), 0.004, 0.07)
    sig = np.sin(2 * math.pi * 280 * t) * e * 0.5 + rng.normal(0, 0.25, len(t)) * np.exp(-t * 18)
    save("sfx_diverter_stage.wav", pan_stereo(sig, 0.4), ["diverter_stage_right", "gate_plunger_exit"], "Road-case steel diverter & amp-cannon gate clank")

    # 17. Left Kickback & Encore Save Post
    t, e = env_ad(int(SR * 0.36), 0.004, 0.12)
    f = 120.0 * (5.5 ** (t / 0.36))
    sig = fuzz(np.sin(2 * math.pi * np.cumsum(f) / SR), 3.4) * e * 0.65 + rng.normal(0, 0.35, len(t)) * np.exp(-t * 16)
    save("sfx_kickback_amp.wav", pan_stereo(sig, -0.45), ["kickback_amp_left", "post_encore_save"], "High-gain guitar feedback kickback blast")

    # 18. Rollovers
    t, e = env_ad(int(SR * 0.12), 0.002, 0.038)
    sig = (np.sin(2 * math.pi * 1174.66 * t) + 0.4 * np.sin(2 * math.pi * 2349.32 * t)) * e * 0.55
    save("sfx_rollover_amp.wav", pan_stereo(sig), ["roll_amp_skill_1", "roll_amp_skill_2", "roll_amp_skill_3", "roll_stage_1", "roll_stage_2", "roll_stage_3", "roll_left_outlane", "roll_left_inlane", "roll_right_inlane"], "Bright stage synth rollover ping")

    # 19-21. Rising Pyro Amp-Tower Stage Lift (rise, hit, lower!)
    t, e = env_ad(int(SR * 0.74), 0.02, 0.28)
    f = 82.4 * (4.8 ** (t / 0.74))
    sig = fuzz(np.sin(2 * math.pi * np.cumsum(f) / SR), 3.0) * e * 0.62 + rng.normal(0, 0.30, len(t)) * np.exp(-t * 4.5)
    save("sfx_pyro_riser_rise.wav", pan_stereo(sig, -0.2), ["rising_pyro_riser:rise"], "Hydraulic stage-lift rise + pyrotechnic flame whoosh")

    t, e = env_ad(int(SR * 0.28), 0.003, 0.09)
    sig = fuzz(np.sin(2 * math.pi * 164.8 * t) + 0.7 * np.sin(2 * math.pi * 329.6 * t) + 0.6 * np.sin(2 * math.pi * 659.2 * t), 3.6) * e * 0.68 + rng.normal(0, 0.35, len(t)) * np.exp(-t * 20)
    save("sfx_pyro_riser_hit.wav", pan_stereo(sig, -0.2), ["rising_pyro_riser:hit"], "Pyro amp-tower power-chord explosion slam")

    t, e = env_ad(int(SR * 0.46), 0.015, 0.18)
    f = 330.0 * (0.24 ** (t / 0.46))
    sig = np.sin(2 * math.pi * np.cumsum(f) / SR) * e * 0.62 + rng.normal(0, 0.16, len(t)) * np.exp(-t * 6.0)
    save("sfx_pyro_riser_lower.wav", pan_stereo(sig, -0.2), ["rising_pyro_riser:lower"], "Hydraulic stage trapdoor retract & lock")

    # 22-29. Core table-unique game event cues (flip_left, flip_right, launch, holeOut, nudge, tilt, ballSaved, extraBall!)
    t, e = env_ad(int(SR * 0.095), 0.002, 0.025)
    save("sfx_flip_left.wav", pan_stereo(fuzz(np.sin(2 * math.pi * 164.8 * t) + 0.5 * np.sin(2 * math.pi * 329.6 * t), 2.4) * e * 0.65, -0.3), ["flip_left"], "Punchy left stage-monitor flipper slap")
    save("sfx_flip_right.wav", pan_stereo(fuzz(np.sin(2 * math.pi * 185.0 * t) + 0.5 * np.sin(2 * math.pi * 370.0 * t), 2.4) * e * 0.65, 0.3), ["flip_right"], "Punchy right stage-monitor flipper slap")
    t, e = env_ad(int(SR * 0.36), 0.008, 0.13)
    save("sfx_launch.wav", pan_stereo(fuzz(np.sin(2 * math.pi * np.cumsum(110.0 * (5.8 ** (t / 0.36))) / SR), 3.0) * e * 0.68, 0.35), ["launch"], "Amp-Cannon feedback slide launch")
    t, e = env_ad(int(SR * 0.25), 0.004, 0.08)
    save("sfx_hole_out.wav", pan_stereo(fuzz(np.sin(2 * math.pi * np.cumsum(150.0 * (3.8 ** (t / 0.25))) / SR), 2.6) * e * 0.65), ["holeOut"], "Backstage & soundboard cannon eject")
    t, e = env_ad(int(SR * 0.14), 0.003, 0.045)
    save("sfx_nudge.wav", pan_stereo(np.sin(2 * math.pi * (105 * np.exp(-t * 14) + 38) * t) * e * 0.85 + rng.normal(0, 0.25, len(t)) * np.exp(-t * 35)), ["nudge"], "Road-case stage-deck cabinet thump")
    t, e = env_ad(int(SR * 0.82), 0.01, 0.32)
    save("sfx_tilt.wav", pan_stereo(fuzz(np.sin(2 * math.pi * (280 * (0.3 ** (t / 0.82))) * t) + 0.6 * np.sin(2 * math.pi * 110 * t), 4.0) * e * 0.68), ["tilt"], "Blown guitar-amp short-circuit tilt buzz")
    t = np.linspace(0.0, 0.52, int(SR * 0.52), endpoint=False)
    bs = fuzz(np.sin(2 * math.pi * 659.25 * t), 2.2) * np.exp(-t * 8) * 0.4 + fuzz(np.sin(2 * math.pi * 987.77 * t), 2.2) * (t > 0.12) * np.exp(-np.maximum(0, t - 0.12) * 5) * 0.45
    save("sfx_ball_saved.wav", pan_stereo(bs), ["ballSaved"], "Encore synth-chord ball-saved rescue")
    t = np.linspace(0.0, 1.15, int(SR * 1.15), endpoint=False)
    eb = np.zeros_like(t)
    for on, freq in [(0.0, 329.63), (0.14, 440.0), (0.28, 493.88), (0.42, 659.25), (0.58, 987.77)]:
        m = t >= on; dt = t[m] - on
        eb[m] += fuzz(np.sin(2 * math.pi * freq * dt) + 0.45 * np.sin(2 * math.pi * freq * 1.5 * dt), 2.8) * np.exp(-dt * 4.2) * 0.26
    save("sfx_extra_ball.wav", pan_stereo(eb), ["extraBall"], "Stadium encore guitar-shred extra ball fanfare")

    # 30. Jackpot Fanfare
    t = np.linspace(0.0, 1.5, int(SR * 1.5), endpoint=False)
    sig = np.zeros_like(t)
    for on, freq in [(0.0, 329.63), (0.12, 392.0), (0.24, 493.88), (0.36, 659.25), (0.52, 783.99), (0.68, 987.77)]:
        m = t >= on
        dt = t[m] - on
        sig[m] += fuzz(np.sin(2 * math.pi * freq * dt) + 0.5 * np.sin(2 * math.pi * freq * 1.5 * dt), 2.8) * np.exp(-dt * 4.2) * 0.24
    save("sfx_jackpot.wav", pan_stereo(sig), ["jackpot", "super_jackpot", "wizard_encore", "rising_pyro_riser:super_bonus", "char_blue_guitarist", "char_yellow_drummer"], "Stadium encore guitar & synth power fanfare")

    # 31-32. Drain & Game Over
    t, e = env_ad(int(SR * 1.0), 0.02, 0.36)
    f = 360.0 * (0.22 ** (t / 1.0))
    sig = fuzz(np.sin(2 * math.pi * np.cumsum(f) / SR), 2.4) * e * 0.62
    save("sfx_drain.wav", pan_stereo(sig), ["ball_drain", "drain"], "Whammy-bar dive-bomb ball drain")

    t = np.linspace(0.0, 2.2, int(SR * 2.2), endpoint=False)
    sig = np.zeros_like(t)
    for on, freq in [(0.0, 329.63), (0.34, 293.66), (0.68, 246.94), (1.02, 164.81)]:
        m = t >= on
        dt = t[m] - on
        sig[m] += fuzz(np.sin(2 * math.pi * freq * dt), 2.6) * np.exp(-dt * 2.5) * 0.32
    save("sfx_game_over.wav", pan_stereo(sig), ["game_over"], "Amp power-down stadium show-over cadence")

    return defs


def build_audio_json(sfx_defs: list):
    music_specs = [
        ("music_main", "music_main_loop.wav", 138, "E Minor Pentatonic", ["table_start", "normal_play"], "Main rooftop monster rock concert groove"),
        ("music_multiball", "music_multiball.wav", 158, "F# Minor", ["kaiju_roar_multiball", "encore_multiball", "headliner_jam"], "Blistering stadium thrash & synthwave multiball"),
        ("music_wizard", "music_wizard_mode.wav", 170, "G Minor -> Bb Major", ["wizard_encore"], "Colossal Monster Stadium Grand Finale anthem"),
    ]
    music_list = []
    for mid, fname, bpm, key, triggers, desc in music_specs:
        p = AUDIO_DIR / fname
        dur, lufs = 0.0, -14.0
        if p.exists():
            with wave.open(str(p), "rb") as wf:
                n = wf.getnframes()
                dur = round(n / wf.getframerate(), 4)
                raw = np.frombuffer(wf.readframes(n), dtype=np.int16).astype(np.float32) / 32768.0
                lufs = approx_lufs(raw)
        music_list.append({
            "id": mid,
            "file": fname,
            "format": "48kHz 16-bit stereo PCM WAV",
            "bpm": bpm,
            "key": key,
            "loop": True,
            "loopStartSample": 0,
            "loopStartSec": 0.0,
            "loopEndSec": dur,
            "durationSec": dur,
            "approxLufs": lufs,
            "gain": 0.68 if mid == "music_main" else (0.72 if mid == "music_multiball" else 0.74),
            "triggers": triggers,
            "description": desc,
            "model": "lyria-4",
        })
    # Assign explicit per-cue gain, voice priority (1..4), and music ducking (dB) so C++ never guesses mix levels!
    for s in sfx_defs:
        fn = s["file"]
        if fn in ("sfx_jackpot.wav", "sfx_extra_ball.wav", "sfx_kaiju_lock.wav", "sfx_game_over.wav"):
            s["gain"], s["priority"], s["duckMusicDb"] = 1.00, 3, -5.0
        elif fn in ("sfx_tilt.wav", "sfx_drain.wav", "sfx_ball_saved.wav"):
            s["gain"], s["priority"], s["duckMusicDb"] = 0.96, 4, -4.5
        elif fn in ("sfx_pyro_riser_rise.wav", "sfx_pyro_riser_hit.wav", "sfx_pyro_riser_lower.wav", "sfx_kaiju_jaw.wav", "sfx_ramp_guitar.wav", "sfx_ramp_crowd_surf.wav", "sfx_kickback_amp.wav"):
            s["gain"], s["priority"], s["duckMusicDb"] = 0.94, 3, -3.0
        elif fn in ("sfx_spinner_vinyl.wav", "sfx_rollover_amp.wav"):
            s["gain"], s["priority"], s["duckMusicDb"] = 0.68, 1, 0.0
        elif fn in ("sfx_flip_left.wav", "sfx_flip_right.wav", "sfx_nudge.wav", "sfx_diverter_stage.wav"):
            s["gain"], s["priority"], s["duckMusicDb"] = 0.86, 2, 0.0
        else:
            s["gain"], s["priority"], s["duckMusicDb"] = 0.90, 2, -1.0

    doc = {
        "schemaVersion": "3.1",
        "tableId": "neon_monster_jam",
        "title": "Voltage Fang Festival",
        "sampleRateHz": SR,
        "bitDepth": 16,
        "mix": {
            "voices": 24,
            "masterGain": 0.95,
            "musicBaseGain": 0.68,
            "sfxBaseGain": 0.92,
            "musicCrossfadeSec": 0.50,
            "pauseFadeSec": 0.08,
            "duckAttackSec": 0.04,
            "duckReleaseSec": 0.45,
            "preserveStereo": True,
            "priorityOrder": ["4_system_tilt", "3_callout_fanfare", "2_mechanical_0ms", "1_spinner_rollover", "0_music"],
        },
        "music": music_list,
        "sfx": sfx_defs,
    }
    (AUDIO_DIR / "audio.json").write_text(json.dumps(doc, indent=2) + "\n", encoding="utf-8")
    print(f"Synthesized {len(sfx_defs)} WAV SFX + wrote Voltage Fang Festival audio/audio.json (with mix/gain/priority)")


if __name__ == "__main__":
    AUDIO_DIR.mkdir(parents=True, exist_ok=True)
    # Remove obsolete sfx_kickback_stagedive.wav if present
    old = AUDIO_DIR / "sfx_kickback_stagedive.wav"
    if old.exists():
        old.unlink()
    build_audio_json(synth_sfx())
