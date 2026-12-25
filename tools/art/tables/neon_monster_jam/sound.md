# Voltage Fang Festival — Audio, Build-the-Band Music & Mix Architecture

Midnight **rooftop rock-festival** pinball audio — acoustically distinct from Abyss Carnival's aquatic funfair and Molten Sugar Kingdom's volcanic candy foundry. All **177 active WAV files** (`48 kHz, 16-bit PCM`: **4 synced mono music stems** + **173 stereo music, SFX, rolling-loop, and announcer files**, **`34.8 MB`** total including all music stems and loops) are mastered deterministically from archived Google model takes (`PROVENANCE.md`, with unified dual-voice announcer personas processed via `../announcer_chain.py` and Round 27 ball-path physical-modeling Foley documented in `PROVENANCE.md` Section 3b). Zero flat-topped peaks (smooth lookahead envelope limiting) and true ITU-R BS.1770 K-weighted integrated LUFS loudness measurements throughout.

---

## 1. "Build the Monster Band" Synced Multi-Stem Music System (Schema `4.1`)

Voltage Fang Festival's signature audio mechanic lets the player **build the rooftop monster band piece by piece** during play. Four sample-accurate, phase-aligned **148.0 BPM** mono stems (`48 kHz, 16-bit mono PCM`, `32 beats / 8 whole bars`, **exact identical length `622,703` samples = `12.9730 s`**, starting together on Bar 1 Beat 1 with zero lead-in and `0.0000` cosine-pinned loop seams) are declared directly on `music_main` (`"bpm": 148`, `"beatsPerBar": 4`, `"stems": [{"name", "file", "gain", "on"}]`) plus mirrored in `musicLayers` and auxiliary `music` references for fallback loaders. **Full Band Multiball (`multiball_start:full_band`) keeps `music_main` playing with ALL 4 synced stems ON (`drums + bass + guitar + lead`) at `148 BPM` for the entire multiball** so the full recruited band plays through the whole multiball. All four stems are harmonically locked across all 8 bars (`Am -> G -> C -> C -> Am -> G -> C -> G/B`) and headroom-calibrated so summing every stem simultaneously peaks cleanly at **`0.776` (`-2.20 dBFS`, `-13.94 LUFS`)** with zero clipping:

1. **`music_stem_drums.wav` (stem `drums`, `on: true`, `148 BPM`, 32 beats, `12.9730 s`, mono, `-15.97 LUFS`, `gain: 0.56`):** Driving arena-rock drum kit alone with full low-end kick-drum chest punch (`61%` energy below `100 Hz`) — plays from ball start (`table_start`, `normal_play`, `start`, `ball`, `multiballEnd`) while the Yellow Drummer holds down the beat.
2. **`music_stem_bass.wav` (stem `bass`, `on: false`, `148 BPM`, 32 beats, `12.9730 s`, mono, `-16.00 LUFS`, `gain: 0.54`):** Snarling distorted electric rock bass locked sample-for-sample to the drum groove (gently pocketed beneath kick strikes) — fades in on the beat ONLY when the Bassist joins (`mode_start:band_bass`, `multiball_start:full_band`).
3. **`music_stem_guitar.wav` (stem `guitar`, `on: false`, `148 BPM`, 32 beats, `12.9730 s`, mono, `-15.50 LUFS`, `gain: 0.46`):** Twin crunchy power-chord rhythm electric guitars locked sample-for-sample — fades in on the beat ONLY when the Blue Guitarist joins (`mode_start:band_guitar`, `multiball_start:full_band`).
4. **`music_stem_lead.wav` (stem `lead`, `on: false`, `148 BPM`, 32 beats, `12.9730 s`, mono, `-15.60 LUFS`, `gain: 0.48`):** **Kaiju Vocals + Lead Guitar** (Rex Decibel roaring stadium vocals braided with harmonically locked lead guitar across Bars 1, 5, and 7) — fades in on the beat ONLY when Kaiju Vocals join (`mode_start:band_vocals`, `multiball_start:full_band`) to complete the 4-member band.

### Dedicated Crowd Hype Duel Multiball & Encore Wizard Finale Loops (Exact Beat-Measured Stereo Cuts)
5. **`music_multiball.wav` (`id: "music_multiball"`, measured `155.0 BPM`, 32 beats, `12.3871 s`, stereo, `-12.82 LUFS`, `gain: 0.60`, triggers: `["multiball_start:hype_duel"]`):** Blistering double-kick stadium thrash Crowd Hype Duel multiball frenzy loop with bar-9 tail carry-over and zero tempo drift.
6. **`music_encore_finale.wav` (`id: "music_wizard"`, measured `172.0 BPM`, 32 beats, `11.1628 s`, stereo, `-12.23 LUFS`, `gain: 0.62`, triggers: `["mode_start:encore_finale", "multiball_start:encore_chant"]`):** Colossal dual-lead arena-rock Headliner Finale anthem loop with exact beat alignment.

---

## 2. Playback Schema & Headroom Engineering (`audio/audio.json`, Schema `4.1`)

- **Engine Bus Gains (`mix`):** Uses exact engine-read keys `"musicGain": 0.58`, `"sfxGain": 0.80`, and `"voiceGain": 0.90` (`"masterGain": 0.94`, `"limiterCeilingDb": -1.0`), matching Abyss Carnival and Molten Sugar Kingdom so music, effects, and announcer dialogue sit in balanced proportions.
- **`takes` (`string[]`) & Short-Term Loudness Matching:** Round-robin / no-immediate-repeat pools of 2–4 distinct takes on every repeatable mechanical part, ramp, stinger, jackpot, and alternating announcer callout. Every multi-take family is locked within `<= 2.5 dB` peak 50 ms short-term RMS (`0 UNEVEN TAKES`).
- **`strength`, `strengthInput` & `gainByStrength` / `pitchByStrength`:**
  - **3-Tier Velocity-Layered Flippers (`strengthInput: "pressStrength01"`):** `sfx_flip_left` and `sfx_flip_right` scale smoothly across `soft` (`0.00..0.34`, `gainRange [0.38, 0.56]`, `pitchRange [0.90, 0.96]`), `mid` (`0.35..0.74`, `gainRange [0.62, 0.82]`, `pitchRange [0.97, 1.02]`), and `hard` (`0.75..1.00`, `gainRange [0.86, 0.98]`, `pitchRange [1.03, 1.09]`) with `"gain": 0.80`, `"gainByStrength": [0.38, 0.98]`, and `"pitchByStrength": [0.90, 1.09]`.
  - **Faster-Table Velocity Thresholds:** Soft vs. hard impact tiers recalibrated for Round 32 arcade table speeds (`from: 880` on `sfx_drum_snare` / `sfx_drum_tom` / `sfx_drum_cymbal`, `from: 820` on `sfx_slingshot`, `from: 860` on `sfx_pyro_riser_hit`, plus `R-O-K` drops and `A-M-P` / `Solo` / `Speaker` standups).
- **Accurate Spatial Panning (Zero Double-Panning, Zero Against-the-Ball):**
  - `sfx_ramp_guitar_01..03.wav` sweeps **right-to-left** (`+0.44 -> -0.44`, matching `ramp_guitar_fretboard` path `x: 330 -> 64`) with `"pan": 0.0`.
  - `sfx_ramp_crowd_surf_01..03.wav` sweeps **left-to-right** (`-0.44 -> +0.44`, matching `ramp_crowd_surf` path `x: 176 -> 506`) with `"pan": 0.0`.
  - All hardware-panned and `"pan": "element"` assets (flippers, slingshot, standups, rollovers, drums, drops, launch, kickback, turntable, VUK, scoop, truss rails) are centered inside the WAV (`pan: 0.0`) so the game's spatial mixer positions each part accurately once.
- **Clean Separation of Effects & Speech:** Zero `0 ms` self-layer duplicates (`0 TWICE`), zero spoken lines inside SFX `layers` (`0 VOICE LAYER`), midrange vocal-clarity pockets (`-3.4` to `-5.0 dB` at `2.1–2.3 kHz`) carved into `sfx_game_over`, `sfx_jackpot_01..04`, `sfx_skill_shot`, `sfx_band_recruit`, and `sfx_bonus_tally` so deep and high voices cut clearly over dense rock guitars, and zero unreferenced or unreachable effects (`0 NOT USED`, `0 NEVER HEARD`).
- **Lookahead Limiting & Mono Compatibility:** Smooth lookahead envelope limiting replaces hard peak clipping (`0 FLAT PEAK`, `0 CLIPPED`), and side-width control preserves mono fold-down (`0 MONO`, `0 SAME SIDES`, `0 LOUD`).

---

## 3. Sound Effect, Loop & Unified Dual-Voice Announcer Palette

### Hardware, Drum-Kit, Stingers & Stage Mechanics (`42` SFX Groups)
- **Flippers (`sfx_flip_left`, `sfx_flip_right`, 8 takes each across 3 velocity tiers):** 2 `soft` damped hardwood guitar-pedal / bronze rim-tap takes (`0.17 s`), 4 `mid` hardwood-cabinet solenoid thump takes (`0.19–0.21 s`), and 2 `hard` explosive rock-cabinet bass-thump + stop-bracket solenoid slam takes (`0.23–0.24 s`), driven continuously by `pressStrength01`.
- **3-Drum Crescent Bumper Nest (`sfx_drum_snare`, `sfx_drum_tom`, `sfx_drum_cymbal`, 4 velocity takes each):** Matched-shell rock snare hits (all 4 takes share a cohesive snare-shell fundamental with natural stick-impact variation), resonant concert tom booms with kit sympathy, and hammered bronze splash/crash cymbals.
- **Amp Slingshot (`sfx_slingshot`, 4 velocity takes), `R-O-K` Drop Bank (`sfx_drop_jam_rok`, 4 crisp single-hit velocity takes), `A-M-P` / `Solo` / `Speaker` Standups (`sfx_amp_standup`, 4 crisp single-hit velocity takes), Captive Crystal Guitar Pick (`sfx_captive_pick`, 4 takes), Rollovers (`sfx_rollover_amp`, 4 takes):** Single-strike mechanical impacts (~160–230 ms, zero double-hit bounce) accented with muted guitar punches, breaker clacks, pinch harmonics, and centered pentatonic rollover pings.
- **Vinyl Spinners (`sfx_spinner_vinyl`, 4 takes) & Turntable Whirl (`sfx_turntable_whirl`, 3 takes):** Short single-stroke DJ needle-zip ticks built for rapid spins, plus needle drops and platter backspins.
- **Launch (`sfx_launch`, 3 takes), Stage VUK (`sfx_stage_vuk`, 3 takes), Soundboard Scoop (`sfx_soundboard_scoop`, 3 takes), Diverter (`sfx_diverter_stage`, 3 takes), Hole Eject (`sfx_hole_out`, 3 takes), Nudge (`sfx_nudge`, 3 takes), Kickback (`sfx_kickback_amp`, 3 takes), Tilt (`sfx_tilt`):** Diversified spring-plunger launches separated completely from pneumatic backstage confetti-cannon VUK pops, steel saucer catch + rock chord scoops, truss-gate clanks, hardwood road-case cabinet shoves with spring-reverb tank shimmer, coil kickback feedback blasts, and breaker-trip arc short-circuit blackouts.
- **Distinct Concert Fanfares & Stingers:**
  - **`sfx_jackpot_01..04.wav`** (`gain: 0.74`, midrange vocal pocket): Four distinct distorted dual-guitar stadium rock jackpot fanfares + rooftop pyro, reserved for Jackpots and Super Jackpots so real Jackpots are unmistakable by ear.
  - **`sfx_skill_shot_01..02.wav`** (`gain: 0.78`): Punchy stadium power-chord double-stab + bronze bell chime for skill shots and grand combos.
  - **`sfx_band_recruit_01..02.wav`** (`gain: 0.74`, deep midrange vocal pocket): Soaring concert bass/guitar riff, snare crash, and crowd cheer for band member recruitments and mode launches.
  - **`sfx_bonus_tally_01..02.wav`** (`gain: 0.78`): Crisp rock snare-tom fill into resolving stadium power chord for end-of-ball bonus tally.
  - **`sfx_extra_ball.wav`**, **`sfx_ball_saved_01..02.wav`**, **`sfx_drain_01..02.wav`**, and vocal-pocketed **`sfx_game_over.wav`** (`gain: 0.70`, letting `vo_game_over` lead cleanly by `+9.7 dB`).
- **Ramps, Centerpieces, Pyrotechnics & Event Coverage:** Ball-tracking `sfx_ramp_guitar` (R->L) and `sfx_ramp_crowd_surf` (L->R), Rex Decibel Kaiju jaw/roar (`sfx_kaiju_jaw`, `sfx_kaiju_lock`), Rising Pyro Amp-Tower (`sfx_pyro_riser_rise.wav`, `sfx_pyro_riser_hit.wav`, `sfx_pyro_riser_lower.wav` + extra takes), `sfx_attract`, `sfx_ball_serve`, `sfx_ball_save_ending`, `sfx_tower_ending`, `sfx_truss_rail_left` / `sfx_truss_rail_right`, and **`sfx_crowd_encore_chant_01..02.wav`** (rooftop stadium crowd chanting *"EN-CORE!"* with stomping arena drums for `multiball_start:encore_chant`).

### Seamless Single-File Rolling Loops (`loops`)
Single seamless stereo WAV per rolling surface (no unused duplicate loop files, `0.0000` seam jump, pure time-domain crossfading):
- **`loop_ball_glide.wav`** (`id: "loop_ball_glide"`, `while: "ball_rolling"`, `1.55 s`, `-23.5 dB RMS`)
- **`loop_fretboard_chute.wav`** (`id: "loop_fretboard_chute"`, `while: "rail_rolling:ramp_guitar_fretboard"`, `1.45 s`, `-25.5 dB RMS`)
- **`loop_truss_wireform.wav`** (`id: "loop_truss_wireform"`, `while: "rail_rolling"`, `1.45 s`, `-25.5 dB RMS`)

### Unified Dual-Voice Announcer Callouts (`voices`, `20` events / `31` WAV files)
Standalone entries inside `audio.json -> voices` ONLY (never inside SFX `layers`), mastered through `../announcer_chain.py` with opt-in tail-consonant preservation (`preserve_tail_consonants=True`, retaining crisp trailing `t`, `v`, and `n` endings across all 31 WAVs without altering other tables), synchronized 1:1 with Voltage Fang Festival's live display text, and ranked on the canonical global **`0..100` voice priority scale** (strictly higher interrupts; equal/lower drops):

- **Intentional Multiball Override:** When the 3rd band member joins (`priority 82`), `vo_full_band_live` (`priority 86`) intentionally supersedes the 3rd recruit line immediately so the player hears the Full Band Multiball announcement right as multiball erupts.
- **Skill Shot Clarity:** `vo_soundcheck` (`83`) sits strictly above `vo_bass_drop` (`82`) so `"Soundcheck!"` is always heard on normal skill shots even when a bass event occurs simultaneously, and `vo_amp_strobe` (`84`) fires cleanly on `skill_shot:super` and `mode:amp_strobe`.

| Voice ID | Spoken Text | Persona | Live Trigger(s) | Priority |
| :--- | :--- | :---: | :--- | :---: |
| `vo_tilt` | `"Tilt!"` (`-12.7 LUFS`, `gain: 0.94`) | `hype` | `tilt` | **100** |
| `vo_game_over` | `"Game Over!"` (`gain: 0.96`) | `titan` | `game_over` | **94** |
| `vo_headliner_finale` | `"Headliner Finale!"` | `titan` | `mode_start:encore_finale` | **92** |
| `vo_encore` | `"Encore!"` | `dual` | `multiball_start:encore_chant`, `mode_start:encore_ball`, `bonus:standing_ovation` | **92** |
| `vo_super_jackpot` | `"Super Jackpot!"` (`gain: 0.94`) | `dual` | `jackpot:band_super`, `jackpot:super` | **90** |
| `vo_extra_ball` | `"Extra Ball!"` (`queueIfBlocked: true`) | `dual` | `extra_ball`, `shoot_again` | **88** |
| `vo_full_band_live` | `"Full Band Live!"` | `dual` | `multiball_start:full_band` | **86** |
| `vo_crowd_hype_duel` | `"Crowd Hype Duel!"` | `dual` | `multiball_start:hype_duel` | **86** |
| `vo_jackpot` | `"Jackpot!"` (`gain: 0.94`, `replaceCategory: "jackpot_repeat"`) | `dual` | `jackpot:encore_spotlight` | **85** |
| `vo_amp_strobe` | `"Amp Strobe Live!"` | `titan` | `mode:amp_strobe`, `skill_shot:super` | **84** |
| `vo_soundcheck` | `"Soundcheck!"` | `dual` | `skill_shot:soundcheck`, `skill_shot:arch_chord` | **83** |
| `vo_pyro_detonation` | `"Pyro Detonation!"` | `dual` | `bonus:tower_super` | **82** |
| `vo_bass_drop` | `"Bass Drop!"` | `dual` | `mode_start:band_bass`, `jackpot:solo_bass` | **82** |
| `vo_guitar_shred` | `"Guitar Shred!"` | `dual` | `mode_start:band_guitar`, `jackpot:solo_guitar`, `combo:grand` | **82** |
| `vo_vocals_join` | `"Vocals Join!"` | `dual` | `mode_start:band_vocals` | **82** |
| `vo_vocal_solo` | `"Vocal Solo!"` | `hype` | `jackpot:solo_vocals` | **82** |
| `vo_drum_solo` | `"Drum Solo!"` | `hype` | `jackpot:solo_drums` | **82** |
| `vo_ball_saved` | `"Ball Saved!"` | `hype` | `ball_save` | **78** |
| `vo_encore_reserve` | `"Encore Reserve!"` | `titan` | `bonus:encore_reserve`, `extra_ball:reserve_points` | **78** |
| `vo_voltage_fang` | `"Voltage Fang Festival!"` | `titan` | `start` | **76** |

---

## 4. Verification Summary

- **Automated Audio Verification:** `171` active sound files across `47` effects + `6` music/stem loops (**`34.8 MB`**) -> **0** missing, **0** unused, **0** format/clipped/cut/late/seam/tone/dull/flat-peak/mono/uneven/loud/same-sides/one-take issues.
- **Voice Pitch Verification (voice consistency checks):** **0** lines more than two half steps outside the approved `titan` (`93–109 Hz`) / `hype` (`139–182 Hz`) reference range across all `31` spoken WAVs.
- **Show & Cross-Table Uniqueness Verification (automated show checks, cross-table uniqueness checks):** **104 shows, 0 points**; **0** waveform collisions (`>= 0.6`) and **0** spectrogram collisions (`>= 0.85`) against Abyss Carnival, Molten Sugar Kingdom, and Shared Menus.
