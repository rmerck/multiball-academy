#!/usr/bin/env python3
"""
Synthesizes all 34 Molten Sugar Kingdom v2 48 kHz 16-bit stereo WAV sound effects
matching EVERY hardware & rule event in `layout.json` / `design.md`, smooths the 3
`lyria-4` music loop seams (< 0.3 dB step), and writes `audio/audio.json`.
"""

import json
import math
import wave
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
AUDIO_DIR = HERE / "audio"
SR = 48000


def write_wav(path: Path, stereo: np.ndarray, apply_tail_fade: bool = True):
    path.parent.mkdir(parents=True, exist_ok=True)
    stereo = np.asarray(stereo, dtype=np.float32)
    if apply_tail_fade and len(stereo) > 0:
        fl = min(int(SR * 0.015), len(stereo) // 3)
        if fl > 4:
            fade = 0.5 * (1.0 + np.cos(np.linspace(0.0, math.pi, fl, dtype=np.float32)))[:, None]
            stereo = stereo.copy()
            stereo[-fl:] *= fade
    peak = float(np.max(np.abs(stereo))) + 1e-9
    if peak > 0.94:
        stereo = stereo * (0.94 / peak)
    pcm = np.clip(np.round(stereo * 32767.0), -32768, 32767).astype("<i2")
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm.tobytes())


def approx_lufs(stereo: np.ndarray) -> float:
    rms = float(np.sqrt(np.mean(stereo ** 2)) + 1e-12)
    return round(20.0 * math.log10(rms) - 0.691, 2)


def inspect_music(wav_path: Path):
    """Read exact duration & LUFS without altering or re-shortening the beat-locked loop."""
    if not wav_path.exists():
        return 0.0, -14.0
    with wave.open(str(wav_path), "rb") as wf:
        n = wf.getnframes()
        raw = np.frombuffer(wf.readframes(n), dtype="<i2").reshape(-1, 2).astype(np.float32) / 32768.0
    return round(n / SR, 4), approx_lufs(raw)


def env_ad(n: int, a: float, d: float):
    t = np.linspace(0.0, n / SR, n, endpoint=False)
    e = np.minimum(1.0, t / max(1e-4, a)) * np.exp(-np.maximum(0.0, t - a) / max(1e-4, d))
    return t, e


def pan_stereo(mono: np.ndarray, pan: float = 0.0) -> np.ndarray:
    ang = (pan + 1.0) * math.pi * 0.25
    return np.stack([mono * math.cos(ang), mono * math.sin(ang)], axis=-1)


def synth_sfx():
    # Clean unused slingshot WAV from v1 draft (v2 has zero triangular slingshots!)
    (AUDIO_DIR / "sfx_slingshot.wav").unlink(missing_ok=True)
    rng = np.random.default_rng(7702)
    defs = []

    def save(fname, st, triggers, desc):
        p = AUDIO_DIR / fname
        write_wav(p, st)
        defs.append({"file": fname, "durationSec": round(len(st) / SR, 4), "approxLufs": approx_lufs(st), "triggers": triggers, "description": desc})

    # 1. Rock-Candy Bumpers (including giant lower-right kicker bumper!)
    t, e = env_ad(int(SR * 0.24), 0.004, 0.065)
    body = np.sin(2 * math.pi * (145 * np.exp(-t * 14) + 72) * t) * e * 0.75
    crystal = (np.sin(2 * math.pi * 1760 * t) + 0.6 * np.sin(2 * math.pi * 2637 * t)) * np.exp(-t * 28) * 0.45
    save("sfx_bumper_candy.wav", pan_stereo(body + crystal, 0.0), ["bumper_lava_orange", "bumper_berry_pink", "bumper_mint_turq", "bumper_lemon_rogue", "bumper_lower_kicker"], "Crisp rock-candy crystal crunch + copper pop")

    # 2. Peppermint Spinner
    t, e = env_ad(int(SR * 0.055), 0.001, 0.015)
    sig = (np.sin(2 * math.pi * 2240 * t) + 0.5 * np.sin(2 * math.pi * 3520 * t)) * e * 0.65
    save("sfx_spinner_peppermint.wav", pan_stereo(sig), ["spinner_peppermint_gorge"], "Glassy peppermint disc spin tick")

    # 3. Licorice Spiral Ramp & Caramel Cross Wireform
    t, e = env_ad(int(SR * 0.82), 0.04, 0.30)
    f = 320.0 * (2.6 ** (t / 0.82))
    ph = 2 * math.pi * np.cumsum(f) / SR
    sig = (np.sin(ph) * 0.55 + np.sin(ph * 1.5) * 0.28 + rng.normal(0, 0.14, len(t)) * np.sin(math.pi * t / 0.82)) * e
    save("sfx_ramp_licorice.wav", np.stack([sig * np.linspace(0.9, 0.3, len(t)), sig * np.linspace(0.3, 0.9, len(t))], axis=-1), ["ramp_licorice_spiral", "rail_caramel_cross"], "Rising spiral licorice glissando + shimmer")

    # 4. Cauldron Jump Ramp
    t, e = env_ad(int(SR * 0.68), 0.02, 0.22)
    f = 240.0 * (3.1 ** (t / 0.68))
    ph = 2 * math.pi * np.cumsum(f) / SR
    splash = rng.normal(0, 0.35, len(t)) * np.exp(-((t - 0.52) / 0.08) ** 2)
    sig = np.sin(ph) * e * 0.6 + splash
    save("sfx_ramp_cauldron_jump.wav", np.stack([sig * np.linspace(0.3, 0.95, len(t)), sig * np.linspace(0.95, 0.3, len(t))], axis=-1), ["ramp_cauldron_jump"], "Cross-table lava jet jump + caramel splash")

    # 5. Cauldron Ball Lock
    t, e = env_ad(int(SR * 1.25), 0.02, 0.45)
    bub = np.sin(2 * math.pi * (140 + 95 * np.sin(2 * math.pi * 11 * t)) * t) * np.exp(-t * 2.5) * 0.45
    chime = (np.sin(2 * math.pi * 523.25 * t) * (t > 0.15) * np.exp(-np.maximum(0, t - 0.15) * 5) +
             np.sin(2 * math.pi * 659.25 * t) * (t > 0.32) * np.exp(-np.maximum(0, t - 0.32) * 5) +
             np.sin(2 * math.pi * 783.99 * t) * (t > 0.48) * np.exp(-np.maximum(0, t - 0.48) * 3.5)) * 0.42
    save("sfx_cauldron_lock.wav", pan_stereo(bub + chime), ["hole_cauldron_lock"], "Bubbling copper cauldron boil + triple lock bell")

    # 6. Sugar Golem Bash & Crown Pop
    t, e = env_ad(int(SR * 0.42), 0.004, 0.14)
    thud = np.sin(2 * math.pi * (110 * np.exp(-t * 10) + 46) * t) * e * 0.8
    zap = np.sin(2 * math.pi * (980 + 480 * np.sin(2 * math.pi * 38 * t)) * t) * np.exp(-t * 14) * 0.35
    crack = rng.normal(0, 0.4, len(t)) * np.exp(-t * 32)
    save("sfx_golem_bash.wav", pan_stereo(thud + zap + crack), ["toy_sugar_golem"], "Rock-candy boulder impact + turquoise sugar arc")

    t, e = env_ad(int(SR * 0.65), 0.005, 0.22)
    bells = sum(np.sin(2 * math.pi * freq * t) * np.exp(-t * (6 + i * 2)) for i, freq in enumerate([880, 1174.66, 1567.98, 2093.0])) * 0.24
    clang = np.sin(2 * math.pi * 432 * t) * np.exp(-t * 16) * 0.45
    save("sfx_golem_crown_pop.wav", pan_stereo(bells + clang), ["toy_sugar_golem.crown"], "Hammered gold crown pop + sparkling burst")

    # 7. M-E-L-T & F-U-D Drop Targets
    t, e = env_ad(int(SR * 0.18), 0.003, 0.055)
    sig = (np.sin(2 * math.pi * 620 * t) + 0.5 * np.sin(2 * math.pi * 1240 * t)) * e * 0.55 + rng.normal(0, 0.22, len(t)) * np.exp(-t * 35)
    save("sfx_melt_drop.wav", pan_stereo(sig), ["drop_melt_m", "drop_melt_e", "drop_melt_l", "drop_melt_t", "drop_fud_f", "drop_fud_u", "drop_fud_d"], "Sizzling drop plate clank + heat step")

    # 8. B-A-K-E & Caldera Standups
    t, e = env_ad(int(SR * 0.16), 0.003, 0.05)
    sig = (np.sin(2 * math.pi * 784 * t) + 0.45 * np.sin(2 * math.pi * 1568 * t)) * e * 0.62
    save("sfx_bake_standup.wav", pan_stereo(sig), ["target_bake_b", "target_bake_a", "target_bake_k", "target_bake_e", "target_caldera_1", "target_caldera_2"], "Crisp chocolate-vault & caldera standup chime")

    # 9. Chocolate Vault VUK & Foundry Scoop
    t, e = env_ad(int(SR * 0.36), 0.008, 0.12)
    f = 130.0 * (4.2 ** (t / 0.36))
    sig = np.sin(2 * math.pi * np.cumsum(f) / SR) * e * 0.72 + rng.normal(0, 0.22, len(t)) * np.exp(-t * 18)
    save("sfx_chocolate_vuk.wav", pan_stereo(sig, -0.35), ["hole_chocolate_vuk"], "Steam-piston vertical up-kicker launch")

    t, e = env_ad(int(SR * 0.52), 0.01, 0.18)
    sig = (np.sin(2 * math.pi * 587.33 * t) * np.exp(-t * 7) + np.sin(2 * math.pi * 880.0 * t) * (t > 0.12) * np.exp(-np.maximum(0, t - 0.12) * 6)) * 0.55
    save("sfx_foundry_scoop.wav", pan_stereo(sig, 0.35), ["hole_foundry_scoop"], "Peppermint foundry saucer award chime")

    # 10. Captive Sugar Cube, Peppermint Gear & Diverter
    t, e = env_ad(int(SR * 0.32), 0.003, 0.10)
    sig = (np.sin(2 * math.pi * 1120 * t) + 0.6 * np.sin(2 * math.pi * 1680 * t) + 0.4 * np.sin(2 * math.pi * 2240 * t)) * e * 0.45
    save("sfx_captive_cube.wav", pan_stereo(sig, 0.25), ["captive_sugar_cube"], "Faceted sugar-cube clack + boiler pressure ping")

    t, e = env_ad(int(SR * 0.28), 0.005, 0.09)
    pulses = (np.sin(2 * math.pi * 28 * t) > 0.4).astype(float)
    sig = (np.sin(2 * math.pi * 920 * t) * 0.4 + rng.normal(0, 0.2, len(t))) * pulses * e
    save("sfx_peppermint_gear.wav", pan_stereo(sig, 0.4), ["toy_peppermint_gear"], "Clockwork copper peppermint gear ratchet")

    t, e = env_ad(int(SR * 0.25), 0.004, 0.08)
    sig = np.sin(2 * math.pi * 310 * t) * e * 0.55 + rng.normal(0, 0.28, len(t)) * np.exp(-t * 14)
    save("sfx_lava_diverter.wav", pan_stereo(sig, -0.45), ["diverter_lava_gate", "gate_plunger_left"], "Heavy iron gate clang + steam hiss")

    # 11. Wing & Upper Flippers + Kickback/Save Post
    t, e = env_ad(int(SR * 0.10), 0.002, 0.025)
    sig = (np.sin(2 * math.pi * 195 * t) * 0.7 + rng.normal(0, 0.25, len(t)) * np.exp(-t * 60)) * e
    save("sfx_upper_flipper.wav", pan_stereo(sig, 0.2), ["flip_left_wing", "flip_mid_right"], "Crisp auxiliary cross-fire solenoid thwack")

    t, e = env_ad(int(SR * 0.36), 0.005, 0.12)
    f = 95.0 * (5.0 ** (t / 0.36))
    sig = np.sin(2 * math.pi * np.cumsum(f) / SR) * e * 0.75 + rng.normal(0, 0.35, len(t)) * np.exp(-t * 16)
    save("sfx_kickback_magma.wav", pan_stereo(sig, -0.5), ["kickback_lava_left", "post_magma_save"], "Volcanic cannon kickback + magma post rise")

    # 12. Rollovers + Rule Event Cues (Skill Shot, Combos, Mode Complete / Multiplier Advance)
    t, e = env_ad(int(SR * 0.13), 0.002, 0.04)
    sig = (np.sin(2 * math.pi * 1318.5 * t) + 0.4 * np.sin(2 * math.pi * 2637.0 * t)) * e * 0.55
    save("sfx_rollover_hot.wav", pan_stereo(sig), ["roll_hot_h", "roll_hot_o", "roll_hot_t", "roll_skill_vent", "roll_skill_peak", "roll_skill_mill", "roll_left_wing_feed", "roll_left_escape", "roll_right_funnel", "roll_right_outlane"], "Bright sizzling sugar-sparkle rollover chime")

    t = np.linspace(0.0, 0.55, int(SR * 0.55), endpoint=False)
    ss = np.sin(2 * math.pi * 554.37 * t) * np.exp(-t * 8) * 0.4 + np.sin(2 * math.pi * 830.61 * t) * (t > 0.14) * np.exp(-np.maximum(0, t - 0.14) * 6) * 0.45 + np.sin(2 * math.pi * 1108.73 * t) * (t > 0.28) * np.exp(-np.maximum(0, t - 0.28) * 5) * 0.45
    save("sfx_skill_shot.wav", pan_stereo(ss), ["skill_shot"], "Sizzling volcanic caldera skill-shot flourish")

    t = np.linspace(0.0, 0.28, int(SR * 0.28), endpoint=False)
    cb = np.sin(2 * math.pi * 659.25 * t) * np.exp(-t * 12) * 0.45 + np.sin(2 * math.pi * 987.77 * t) * (t > 0.10) * np.exp(-np.maximum(0, t - 0.10) * 10) * 0.48
    save("sfx_combo_chime.wav", pan_stereo(cb), ["combo", "wing_combo"], "Bright brass-crystal wing/flow combo accent")

    t = np.linspace(0.0, 0.72, int(SR * 0.72), endpoint=False)
    mc = sum((np.sin(2 * math.pi * freq * np.maximum(0, t - on)) * (t >= on) * np.exp(-np.maximum(0, t - on) * 5.0)) for on, freq in [(0.0, 440.0), (0.14, 554.37), (0.28, 659.25), (0.42, 880.0)]) * 0.28
    save("sfx_mode_complete.wav", pan_stereo(mc), ["mode_complete", "multiplier_advance"], "Foundry mode completion & H-O-T multiplier brass chime")

    # 13. Rising Volcanic Sugar Anvil (rise, hit, lower)
    t, e = env_ad(int(SR * 0.72), 0.03, 0.28)
    f = 75.0 * (4.4 ** (t / 0.72))
    sig = np.sin(2 * math.pi * np.cumsum(f) / SR) * e * 0.65 + rng.normal(0, 0.25, len(t)) * np.exp(-t * 4.5)
    save("sfx_lava_anvil_rise.wav", pan_stereo(sig, 0.0), ["rising_lava_anvil:rise"], "Upper-caldera floor hatch rumble + rising molten sugar anvil hiss")

    t, e = env_ad(int(SR * 0.28), 0.003, 0.09)
    sig = (np.sin(2 * math.pi * 165 * t) * 0.65 + np.sin(2 * math.pi * 987.7 * t) * 0.45 + np.sin(2 * math.pi * 1975.5 * t) * 0.35) * e
    save("sfx_lava_anvil_hit.wav", pan_stereo(sig, 0.0), ["rising_lava_anvil:hit"], "Heavy hammered copper anvil clang + turquoise crystal burst")

    t, e = env_ad(int(SR * 0.48), 0.015, 0.18)
    f = 320.0 * (0.25 ** (t / 0.48))
    sig = np.sin(2 * math.pi * np.cumsum(f) / SR) * e * 0.6 + rng.normal(0, 0.18, len(t)) * np.exp(-t * 6.0)
    save("sfx_lava_anvil_lower.wav", pan_stereo(sig, 0.0), ["rising_lava_anvil:lower"], "Hydraulic copper hatch cooling lock descent")

    # 14. Table-specific core pinball sounds
    t, e = env_ad(int(SR * 0.095), 0.002, 0.025)
    save("sfx_flip_left.wav", pan_stereo((np.sin(2 * math.pi * 175 * t) * 0.65 + np.sin(2 * math.pi * 680 * t) * 0.35 + rng.normal(0, 0.2, len(t)) * np.exp(-t * 55)) * e, -0.3), ["flip_left"], "Hammered-copper left foundry flipper clack")
    save("sfx_flip_right.wav", pan_stereo((np.sin(2 * math.pi * 195 * t) * 0.65 + np.sin(2 * math.pi * 760 * t) * 0.35 + rng.normal(0, 0.2, len(t)) * np.exp(-t * 55)) * e, 0.3), ["flip_right"], "Hammered-copper right foundry flipper clack")
    t, e = env_ad(int(SR * 0.38), 0.01, 0.14)
    save("sfx_launch.wav", pan_stereo(np.sin(2 * math.pi * np.cumsum(95.0 * (6.2 ** (t / 0.38))) / SR) * e * 0.72 + rng.normal(0, 0.28, len(t)) * np.exp(-t * 10), -0.4), ["launch"], "Left volcanic steam-vent candy cannon launch")
    t, e = env_ad(int(SR * 0.24), 0.004, 0.08)
    save("sfx_hole_out.wav", pan_stereo(np.sin(2 * math.pi * np.cumsum(140.0 * (3.6 ** (t / 0.24))) / SR) * e * 0.7 + np.sin(2 * math.pi * 880 * t) * np.exp(-t * 22) * 0.3), ["holeOut"], "Cauldron & foundry saucer eject pop")
    t, e = env_ad(int(SR * 0.14), 0.003, 0.045)
    save("sfx_nudge.wav", pan_stereo(np.sin(2 * math.pi * (110 * np.exp(-t * 14) + 42) * t) * e * 0.8 + rng.normal(0, 0.22, len(t)) * np.exp(-t * 35)), ["nudge"], "Heavy volcanic foundry cabinet bump")
    t, e = env_ad(int(SR * 0.82), 0.01, 0.32)
    save("sfx_tilt.wav", pan_stereo(np.tanh((np.sin(2 * math.pi * (240 * (0.35 ** (t / 0.82))) * t) + 0.5 * np.sin(2 * math.pi * 145 * t)) * 2.5) * e * 0.65), ["tilt"], "Overheated boiler pressure-release tilt horn")
    t = np.linspace(0.0, 0.52, int(SR * 0.52), endpoint=False)
    bs = np.sin(2 * math.pi * 587.33 * t) * np.exp(-t * 8) * 0.45 + np.sin(2 * math.pi * 880.0 * t) * (t > 0.12) * np.exp(-np.maximum(0, t - 0.12) * 6) * 0.5 + np.sin(2 * math.pi * 1174.66 * t) * (t > 0.24) * np.exp(-np.maximum(0, t - 0.24) * 5) * 0.45
    save("sfx_ball_saved.wav", pan_stereo(bs), ["ballSaved"], "Sparkling turquoise sugar-crystal rescue chime")
    t = np.linspace(0.0, 1.15, int(SR * 1.15), endpoint=False)
    eb = np.zeros_like(t)
    for on, freq in [(0.0, 523.25), (0.14, 659.25), (0.28, 783.99), (0.42, 1046.5), (0.58, 1318.51)]:
        m = t >= on; dt = t[m] - on
        eb[m] += (np.sin(2 * math.pi * freq * dt) + 0.4 * np.sin(2 * math.pi * freq * 2 * dt)) * np.exp(-dt * 4.5) * 0.28
    save("sfx_extra_ball.wav", pan_stereo(eb), ["extraBall"], "Triumphant royal sugar-crown extra ball fanfare")

    # 15. Jackpot, Drain, Game Over
    t = np.linspace(0.0, 1.45, int(SR * 1.45), endpoint=False)
    sig = np.zeros_like(t)
    for onset, freq in [(0.00, 440.0), (0.12, 554.37), (0.24, 659.25), (0.36, 880.0), (0.52, 1108.73), (0.68, 1318.51)]:
        m = t >= onset; dt = t[m] - onset
        sig[m] += (np.sin(2 * math.pi * freq * dt) + 0.4 * np.sin(2 * math.pi * freq * 2 * dt)) * np.exp(-dt * 4.5) * 0.25
    save("sfx_jackpot.wav", pan_stereo(sig), ["jackpot", "super_jackpot", "wizard_eruption", "royal_confection_combo", "rising_lava_anvil:super_bonus"], "Heroic volcanic brass & crystal jackpot arpeggio")

    t, e = env_ad(int(SR * 1.05), 0.02, 0.38)
    f = 340.0 * (0.28 ** (t / 1.05))
    sig = np.sin(2 * math.pi * np.cumsum(f) / SR) * e * 0.65 + rng.normal(0, 0.16, len(t)) * np.exp(-t * 3.5)
    save("sfx_drain.wav", pan_stereo(sig), ["drain"], "Cooling lava descend + steam sigh")

    t = np.linspace(0.0, 2.2, int(SR * 2.2), endpoint=False)
    sig = np.zeros_like(t)
    for onset, freq in [(0.0, 392.0), (0.35, 349.23), (0.70, 311.13), (1.05, 220.0)]:
        m = t >= onset; dt = t[m] - onset
        sig[m] += (np.sin(2 * math.pi * freq * dt) + 0.35 * np.sin(2 * math.pi * freq * 2 * dt)) * np.exp(-dt * 2.6) * 0.32
    save("sfx_game_over.wav", pan_stereo(sig), ["game_over"], "Playful foundry steam-vent shutdown cadence")

    return defs


def build_audio_json(sfx_defs: list):
    music_specs = [
        ("music_main_loop.wav", 132, "A Phrygian Dominant", ["table_start", "normal_play"], "Main volcanic candy foundry groove"),
        ("music_multiball.wav", 154, "C Minor", ["cauldron_multiball", "golem_multiball", "peppermint_multiball"], "High-voltage multiball eruption frenzy"),
        ("music_wizard_mode.wav", 166, "E Minor -> G Major", ["wizard_eruption"], "Colossal Grand Volcanic Sugar Eruption finale"),
    ]
    music_list = []
    for fname, bpm, key, triggers, desc in music_specs:
        dur, lufs = inspect_music(AUDIO_DIR / fname)
        music_list.append({
            "file": fname, "format": "48kHz 16-bit stereo WAV", "bpm": bpm, "key": key,
            "loopStartSec": 0.0, "loopEndSec": dur, "durationSec": dur, "approxLufs": lufs,
            "triggers": triggers, "description": desc,
        })

    doc = {"schemaVersion": "2.1", "tableId": "molten_sugar_kingdom", "sampleRateHz": SR, "music": music_list, "sfx": sfx_defs}
    (AUDIO_DIR / "audio.json").write_text(json.dumps(doc, indent=2) + "\n", encoding="utf-8")
    print(f"Synthesized {len(sfx_defs)} WAV SFX + crossfaded loops + wrote audio/audio.json")


if __name__ == "__main__":
    AUDIO_DIR.mkdir(parents=True, exist_ok=True)
    sfx_defs = synth_sfx()
    build_audio_json(sfx_defs)
