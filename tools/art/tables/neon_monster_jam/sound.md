# Voltage Fang Festival — Audio, Build-the-Band Music & Mix Architecture

Midnight **rooftop rock-festival** pinball audio — acoustically distinct from Abyss Carnival's aquatic funfair and Molten Sugar Kingdom's volcanic candy foundry. All **154 active WAV files** (`48 kHz, 16-bit PCM`: **4 synced mono music stems** + **150 stereo music, SFX, rolling-loop, and announcer files**, **`32.87 MB`** total including all music stems and loops) are mastered deterministically by `make_audio.py` (with unified dual-voice announcer personas processed via `../announcer_chain.py`), using source takes listed in `PROVENANCE.md`. Zero procedural sine-wave oscillators, zero procedural noise synthesis, zero flat-topped peaks (smooth lookahead envelope limiting), and true ITU-R BS.1770 K-weighted integrated LUFS loudness measurements throughout.

---

## 1. "Build the Monster Band" Synced Multi-Stem Music System (Schema `4.1`)

Voltage Fang Festival's signature audio mechanic lets the player **build the rooftop monster band piece by piece** during play. Four sample-accurate, phase-aligned **148.0 BPM** mono stems (`48 kHz, 16-bit mono PCM`, `32 beats / 8 whole bars`, **exact identical length `622,703` samples = `12.9730 s`**, starting together on Bar 1 Beat 1 with zero lead-in and `0.0000` cosine-pinned loop seams) are declared directly on `music_main` (`"bpm": 148`, `"beatsPerBar": 4`, `"stems": [{"name", "file", "gain", "on"}]`) plus mirrored in `musicLayers` and auxiliary `music` references for fallback loaders. **Full Band Multiball (`multiball_start:full_band`) keeps `music_main` playing with ALL 4 synced stems ON (`drums + bass + guitar + lead`) at `148 BPM` for the entire multiball** so the full recruited band plays through the whole multiball. All four stems are headroom-calibrated so summing every stem simultaneously peaks cleanly at **`0.711` (`-2.96 dBFS`, `-14.56 LUFS`)** with zero clipping:

1. **`music_stem_drums.wav` (stem `drums`, `on: true`, `148 BPM`, 32 beats, `12.9730 s`, mono, `-16.67 LUFS`, `gain: 0.56`):** Driving arena-rock drum kit alone — plays from ball start (`table_start`, `normal_play`, `start`, `ball`, `multiballEnd`) while the Yellow Drummer holds down the beat.
2. **`music_stem_bass.wav` (stem `bass`, `on: false`, `148 BPM`, 32 beats, `12.9730 s`, mono, `-16.00 LUFS`, `gain: 0.54`):** Snarling distorted electric rock bass locked sample-for-sample to the drum groove — fades in on the beat ONLY when the Bassist joins (`mode_start:band_bass`, `multiball_start:full_band`).
3. **`music_stem_guitar.wav` (stem `guitar`, `on: false`, `148 BPM`, 32 beats, `12.9730 s`, mono, `-15.50 LUFS`, `gain: 0.46`):** Twin crunchy power-chord rhythm electric guitars locked sample-for-sample — fades in on the beat ONLY when the Blue Guitarist joins (`mode_start:band_guitar`, `multiball_start:full_band`).
4. **`music_stem_lead.wav` (stem `lead`, `on: false`, `148 BPM`, 32 beats, `12.9730 s`, mono, `-15.60 LUFS`, `gain: 0.48`):** **Kaiju Vocals + Lead Guitar** (Rex Decibel roaring stadium vocals braided with lead guitar, locked sample-for-sample on Bars 1, 5, and 7) — fades in on the beat ONLY when Kaiju Vocals join (`mode_start:band_vocals`, `multiball_start:full_band`) to complete the 4-member band.

### Dedicated Crowd Hype Duel Multiball & Encore Wizard Finale Loops (Exact Beat-Measured Stereo Cuts)
5. **`music_multiball.wav` (`id: "music_multiball"`, measured `155.0 BPM`, 32 beats, `12.3871 s`, stereo, `-12.82 LUFS`, `gain: 0.60`, triggers: `["multiball_start:hype_duel"]`):** Blistering double-kick stadium thrash Crowd Hype Duel multiball frenzy loop with bar-9 tail carry-over and zero tempo drift.
6. **`music_encore_finale.wav` (`id: "music_wizard"`, measured `172.0 BPM`, 32 beats, `11.1628 s`, stereo, `-12.23 LUFS`, `gain: 0.62`, triggers: `["mode_start:encore_finale", "multiball_start:encore_chant"]`):** Colossal dual-lead arena-rock Headliner Finale anthem loop with exact beat alignment.

---

## 2. Playback Schema & Headroom Engineering (`audio/audio.json`, Schema `4.1`)

- **`takes` (`string[]`) & Short-Term Loudness Matching:** Round-robin / no-immediate-repeat pools of 2–4 distinct takes on every repeatable mechanical part, ramp, rolling loop, jackpot, and alternating announcer callout. Every multi-take family is locked within `<= 2.5 dB` peak 50 ms short-term RMS (`0 UNEVEN TAKES`).
- **`strength` & `gainByStrength`:** Soft vs. hard velocity tiers (~4.8 dB separation) on drum bumpers, amp slingshot, `R-O-K` drop bank, `A-M-P` / `Solo` / `Speaker` standups, and the rising Pyro Amp-Tower.
- **Accurate Spatial Panning (Zero Double-Panning, Zero Against-the-Ball):**
  - `sfx_ramp_guitar_01..03.wav` sweeps **right-to-left** (`+0.44 -> -0.44`, matching `ramp_guitar_fretboard` path `x: 330 -> 64`) with `"pan": 0.0`.
  - `sfx_ramp_crowd_surf_01..03.wav` sweeps **left-to-right** (`-0.44 -> +0.44`, matching `ramp_crowd_surf` path `x: 176 -> 506`) with `"pan": 0.0`.
  - All hardware-panned and `"pan": "element"` assets (flippers, slingshot, standups, rollovers, drums, drops, launch, kickback, turntable, VUK, scoop, truss rails) are centered inside the WAV (`pan: 0.0`) so the game's spatial mixer positions each part accurately once.
- **Clean Separation of Effects & Speech:** Zero `0 ms` self-layer duplicates (`0 TWICE`), zero spoken lines inside SFX `layers` (`0 VOICE LAYER`), and zero unreferenced or unreachable effects (`0 NOT USED`, `0 NEVER HEARD`).
- **Lookahead Limiting & Mono Compatibility:** Smooth lookahead envelope limiting replaces hard peak clipping (`0 FLAT PEAK`, `0 CLIPPED`), and side-width control preserves mono fold-down (`0 MONO`, `0 SAME SIDES`, `0 LOUD`).

---

## 3. Sound Effect, Loop & Unified Dual-Voice Announcer Palette

### Hardware, Drum-Kit & Stage Mechanics (`39` SFX Groups)
- **Flippers (`sfx_flip_left`, `sfx_flip_right`, 4 takes each):** Hardwood-cabinet solenoid thump (`18–32% <200 Hz` body) paired with rock-pedal clicks and 2-stage stop-post snaps.
- **3-Drum Crescent Bumper Nest (`sfx_drum_snare`, `sfx_drum_tom`, `sfx_drum_cymbal`, 4 velocity takes each):** Diversified stadium rock snare cracks with distinct pitch and wire bloom, resonant concert tom booms with kit sympathy, and hammered bronze splash/crash cymbals.
- **Amp Slingshot (`sfx_slingshot`, 4 velocity takes), `R-O-K` Drop Bank (`sfx_drop_jam_rok`, 4 velocity takes), `A-M-P` / `Solo` / `Speaker` Standups (`sfx_amp_standup`, 4 velocity takes), Captive Crystal Guitar Pick (`sfx_captive_pick`, 4 takes), Rollovers (`sfx_rollover_amp`, 4 takes):** Tight mechanical impacts (~250 ms) accented with single muted guitar punches, breaker clacks, pinch harmonics, and centered pentatonic rollover pings.
- **Vinyl Spinners (`sfx_spinner_vinyl`, 4 takes) & Turntable Whirl (`sfx_turntable_whirl`, 3 takes):** Short single-stroke DJ needle-zip ticks (`~165 ms`) built for rapid spins, plus needle drops and platter backspins.
- **Launch (`sfx_launch`, 3 takes), Stage VUK (`sfx_stage_vuk`, 3 takes), Soundboard Scoop (`sfx_soundboard_scoop`, 3 takes), Diverter (`sfx_diverter_stage`, 3 takes), Hole Eject (`sfx_hole_out`, 3 takes), Nudge (`sfx_nudge`, 3 takes), Kickback (`sfx_kickback_amp`, 3 takes), Tilt (`sfx_tilt`):** Diversified spring-plunger launches separated completely from pneumatic backstage confetti-cannon VUK pops, steel saucer catch + rock chord scoops, truss-gate clanks, hardwood road-case cabinet shoves with spring-reverb tank shimmer, coil kickback feedback blasts, and breaker-trip arc short-circuit blackouts.
- **Ramps, Centerpieces, Pyrotechnics & Fanfares:** Ball-tracking `sfx_ramp_guitar` (R->L) and `sfx_ramp_crowd_surf` (L->R), Rex Decibel Kaiju jaw/roar (`sfx_kaiju_jaw`, `sfx_kaiju_lock`), Rising Pyro Amp-Tower (`sfx_pyro_riser_rise.wav`, `sfx_pyro_riser_hit.wav`, `sfx_pyro_riser_lower.wav` + extra takes), 4 distinct distorted dual-guitar jackpot fanfares (`sfx_jackpot_01..04.wav`), `sfx_extra_ball.wav`, `sfx_ball_saved_01..02.wav`, dark distorted whammy dive-bomb drains (`sfx_drain_01..02.wav`), and heavy descending power-chord `sfx_game_over.wav` into breaker shutoff.
- **Event Coverage & Rooftop Crowd Encore Chant:** Dedicated entries for `sfx_attract` (`attract`), `sfx_ball_serve` (`ball`, 2 takes), `sfx_ball_save_ending` (`ball_save:ending`, 2 takes), `sfx_tower_ending` (`tower_ending`, 2 takes), `sfx_truss_rail_left` / `sfx_truss_rail_right` (2 takes each), and **`sfx_crowd_encore_chant_01..02.wav`** (rooftop stadium crowd chanting *"EN-CORE!"* with stomping arena drums for `multiball_start:encore_chant`).

### Seamless Continuous Rolling Loops (`loops`, 2 takes each)
Built with pure time-domain crossfading (`0.0000` seam jump, `<= 0.08 dB` pair RMS spread, zero procedural noise):
- **`loop_ball_rolling_01..02.wav`** (`while: "ball_rolling"`, `1.55 s`, `-23.5 dB RMS`)
- **`loop_ramp_ride_01..02.wav`** (`while: "rail_rolling:ramp_guitar_fretboard"`, `1.45 s`, `-25.5 dB RMS`)
- **`loop_wireform_roll_01..02.wav`** (`while: "rail_rolling"`, `1.45 s`, `-25.5 dB RMS`)

### Unified Dual-Voice Announcer Callouts (`voices`, `20` events / `31` WAV files)
Standalone entries inside `audio.json -> voices` ONLY (never inside SFX `layers`), mastered through `../announcer_chain.py` using the shared Multiball Academy dual-host personas (`titan` deep dramatic host + `hype` punchy arcade host), synchronized 1:1 with Voltage Fang Festival's live display text, and ranked on the canonical global **`0..100` voice priority scale** (strictly higher interrupts; equal/lower drops):

| Voice ID | Spoken Text | Persona | Live Trigger(s) | Priority |
| :--- | :--- | :---: | :--- | :---: |
| `vo_tilt` | `"Tilt!"` (`-12.7 LUFS`, `gain: 0.94`) | `hype` | `tilt` | **100** |
| `vo_game_over` | `"Game Over!"` | `titan` | `game_over` | **94** |
| `vo_headliner_finale` | `"Headliner Finale!"` | `titan` | `mode_start:encore_finale` | **92** |
| `vo_encore` | `"Encore!"` | `dual` | `multiball_start:encore_chant`, `mode_start:encore_ball`, `bonus:standing_ovation` | **92** |
| `vo_super_jackpot` | `"Super Jackpot!"` | `dual` | `jackpot:band_super`, `jackpot:super` | **90** |
| `vo_extra_ball` | `"Extra Ball!"` (`queueIfBlocked: true`) | `dual` | `extra_ball`, `shoot_again` | **88** |
| `vo_full_band_live` | `"Full Band Live!"` | `dual` | `multiball_start:full_band` | **86** |
| `vo_crowd_hype_duel` | `"Crowd Hype Duel!"` | `dual` | `multiball_start:hype_duel` | **86** |
| `vo_jackpot` | `"Jackpot!"` (`replaceCategory: "jackpot_repeat"`) | `dual` | `jackpot:encore_spotlight` | **85** |
| `vo_pyro_curtain` | `"Pyro Curtain!"` | `dual` | `bonus:tower_super` | **82** |
| `vo_bass_drop` | `"Bass Drop!"` | `dual` | `mode_start:band_bass`, `jackpot:solo_bass` | **82** |
| `vo_guitar_shred` | `"Guitar Shred!"` | `dual` | `mode_start:band_guitar`, `jackpot:solo_guitar`, `combo:grand` | **82** |
| `vo_vocals_join` | `"Vocals Join!"` | `dual` | `mode_start:band_vocals` | **82** |
| `vo_vocal_solo` | `"Vocal Solo!"` | `hype` | `jackpot:solo_vocals` | **82** |
| `vo_drum_solo` | `"Drum Solo!"` | `hype` | `jackpot:solo_drums` | **82** |
| `vo_amp_strobe` | `"Amp Strobe Live!"` | `titan` | `mode:amp_strobe` | **82** |
| `vo_ball_saved` | `"Ball Saved!"` | `hype` | `ball_save` | **78** |
| `vo_soundcheck` | `"Soundcheck!"` | `dual` | `skill_shot:soundcheck`, `skill_shot:super`, `skill_shot:arch_chord` | **78** |
| `vo_encore_reserve` | `"Encore Reserve!"` | `titan` | `bonus:encore_reserve`, `extra_ball:reserve_points` | **78** |
| `vo_voltage_fang` | `"Voltage Fang Festival!"` | `titan` | `start` | **76** |

---

## 4. Verification Summary

- **Automated Audio Check Suite (`check_sounds.py`):** `148` non-music sound files + `6` music/stem loops (`154` files total, **`32.9 MB`**) -> **0** `MISSING`, **0** `NOT USED`, **0** `FORMAT`, **0** `CLIPPED`, **0** `CUT`, **0** `LATE`, **0** `KEY`, **0** `SEAM`, **0** `TWICE`, **0** `VOICE LAYER`, **0** `NEVER HEARD`, **0** `AGAINST THE BALL`, **0** `TEMPO`, **0** `TONE`, **0** `DULL`, **0** `FLAT PEAK`, **0** `MONO`, **0** `UNEVEN TAKES`, **0** `LOUD`, **0** `SAME SIDES`, **0** `ONE TAKE`.
- **Voice Pitch Verification (`check_voice.py`):** **0** lines more than two half steps outside the approved `titan` (`93–109 Hz`) / `hype` (`139–182 Hz`) reference range across all `31` spoken WAVs.
- **Show & Cross-Table Uniqueness Verification (`check_shows.py`, `check_unique.py`):** **104 shows, 0 points**; **0** waveform collisions (`>= 0.6`) and **0** spectrogram collisions (`>= 0.85`) against Abyss Carnival, Molten Sugar Kingdom, and Shared Menus.
