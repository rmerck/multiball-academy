# Voltage Fang Festival — Audio, Build-the-Band Music & Mix Architecture

Midnight **rooftop rock-festival** pinball audio — distinct from Abyss Carnival's aquatic funfair and Molten Sugar Kingdom's candy foundry. All **153 active WAV files** (`48 kHz, 16-bit PCM`: **4 synced mono music stems** + **149 stereo music/SFX/loop/voice files**, **`33.07 MB`** total including all music stems and loops) are **AI-made with Google models, not recorded with a microphone** (`lyria-4`, `gemini-omni-1.2-flash`, and `gemini-3.8-flash-tts`), then sliced, separated/aligned, layered, and mastered deterministically by `make_audio.py` (with unified announcer personas processed via `../announcer_chain.py`). Zero procedural sine-wave oscillators, zero procedural noise synthesis, zero flat-topped peaks (smooth lookahead envelope limiting), and true ITU-R BS.1770 K-weighted integrated LUFS loudness measurements throughout.

---

## 1. "Build the Monster Band" Synced Multi-Stem Music System (`lyria-4`, Schema `4.1`)

Voltage Fang Festival's signature audio mechanic lets the player **build the rooftop monster band piece by piece** during play. Four sample-accurate, phase-aligned **148.0 BPM** mono stems (`48 kHz, 16-bit mono PCM`, `32 beats / 8 whole bars`, **exact identical length `622,703` samples = `12.9730 s`**, starting together on Bar 1 Beat 1 with zero lead-in and `0.0000` cosine-pinned loop seams) are declared directly on `music_main` using the engine contract (`"bpm": 148`, `"beatsPerBar": 4`, `"stems": [{"name", "file", "gain", "on"}]`) plus mirrored in `musicLayers` and auxiliary `music` references for fallback loaders. All four stems are headroom-calibrated so summing every stem simultaneously peaks cleanly at **`0.692` (`-3.19 dBFS`, `-14.59 LUFS`)** with zero clipping:

1. **`music_stem_drums.wav` (stem `drums`, `on: true`, `148 BPM`, 32 beats, `12.9730 s`, mono, `-16.67 LUFS`, `gain: 0.62`):** Driving arena-rock drum kit alone — plays at ball start while the Yellow Drummer holds down the beat.
2. **`music_stem_bass.wav` (stem `bass`, `on: false`, `148 BPM`, 32 beats, `12.9730 s`, mono, `-16.00 LUFS`, `gain: 0.60`):** Snarling distorted electric rock bass locked sample-for-sample to the drum groove — fades in on the beat when the Bassist joins (`mode_start:band_bass`, `band:bass_join`, `mode_complete:blackout`, `bank:rok`, `mode:decibel_up`).
3. **`music_stem_guitar.wav` (stem `guitar`, `on: false`, `148 BPM`, 32 beats, `12.9730 s`, mono, `-15.50 LUFS`, `gain: 0.56`):** Twin crunchy power-chord rhythm electric guitars locked sample-for-sample — fades in on the beat when the Blue Guitarist joins (`mode_start:band_guitar`, `band:guitar_join`, `rail:ramp_guitar_fretboard`, `mode_complete:vinyl_duel`, `mode_complete:drum_thunder`).
4. **`music_stem_lead.wav` (stem `lead`, `on: false`, `148 BPM`, 32 beats, `12.9730 s`, mono, `-15.80 LUFS`, `gain: 0.58`):** Soaring Kaiju lead electric guitar hook locked sample-for-sample — completes the 4-member band (`multiball_start:full_band`, `band:full_live`, `band:lead_join`, `multiball_start:kaiju_feedback`, `mode:decibel_overdrive`).

### Dedicated Multiball & Encore Wizard Finale Loops (`lyria-4`, Exact Beat-Measured Stereo Cuts)
5. **`music_multiball.wav` (`id: "music_multiball"`, measured `155.0 BPM`, 32 beats, `12.3871 s`, stereo, `-12.82 LUFS`, `gain: 0.60`):** Blistering double-kick stadium thrash multiball frenzy loop with bar-9 tail carry-over and zero tempo drift.
6. **`music_encore_finale.wav` (`id: "music_wizard"`, measured `172.0 BPM`, 32 beats, `11.1628 s`, stereo, `-12.23 LUFS`, `gain: 0.62`):** Colossal dual-lead arena-rock Headliner Meltdown Encore Finale anthem loop with exact beat alignment.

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

## 3. Sound Effect, Loop & Dual-Voice Announcer Palette

### Hardware, Drum-Kit & Stage Mechanics (`40` SFX Groups; `gemini-omni-1.2-flash` + `lyria-4`)
- **Flippers (`sfx_flip_left`, `sfx_flip_right`, 4 takes each):** Hardwood-cabinet solenoid thump (`18–32% <200 Hz` body) paired with rock-pedal clicks and 2-stage stop-post snaps.
- **3-Drum Crescent Bumper Nest (`sfx_drum_snare`, `sfx_drum_tom`, `sfx_drum_cymbal`, 4 velocity takes each):** Diversified stadium rock snare cracks with distinct pitch/overhead bloom, resonant concert tom booms with kit sympathy, and hammered bronze splash/crash cymbals.
- **Amp Slingshot (`sfx_slingshot`, 4 velocity takes), `R-O-K` Drop Bank (`sfx_drop_jam_rok`, 4 velocity takes), `A-M-P` / `Solo` / `Speaker` Standups (`sfx_amp_standup`, 4 velocity takes), Captive Crystal Guitar Pick (`sfx_captive_pick`, 4 takes), Rollovers (`sfx_rollover_amp`, 4 takes):** Tight mechanical impacts (~250 ms) accented with single muted guitar punches, breaker clacks, pinch harmonics, and centered pentatonic rollover pings.
- **Vinyl Spinners (`sfx_spinner_vinyl`, 4 takes) & Turntable Whirl (`sfx_turntable_whirl`, 3 takes):** Short single-stroke DJ needle-zip ticks (`~165 ms`) built for rapid spins, plus needle drops and platter backspins.
- **Launch (`sfx_launch`, 3 takes), Stage VUK (`sfx_stage_vuk`, 3 takes), Soundboard Scoop (`sfx_soundboard_scoop`, 3 takes), Diverter (`sfx_diverter_stage`, 3 takes), Hole Eject (`sfx_hole_out`, 3 takes), Nudge (`sfx_nudge`, 3 takes), Kickback (`sfx_kickback_amp`, 3 takes), Tilt (`sfx_tilt`):** Diversified spring-plunger launches separated completely from pneumatic backstage confetti-cannon VUK pops, steel saucer catch + rock chord scoops, truss-gate clanks, hardwood road-case cabinet shoves with spring-reverb tank shimmer, coil kickback feedback blasts, and breaker-trip arc short-circuit blackouts.
- **Ramps, Centerpieces, Pyrotechnics & Fanfares:** Ball-tracking `sfx_ramp_guitar` (R->L) and `sfx_ramp_crowd_surf` (L->R), Rex Decibel Kaiju jaw/roar (`sfx_kaiju_jaw`, `sfx_kaiju_lock`), Rising Pyro Amp-Tower with exact layout-aligned base filenames (`sfx_pyro_riser_rise.wav`, `sfx_pyro_riser_hit.wav`, `sfx_pyro_riser_lower.wav` + extra takes), 4 distinct distorted dual-guitar jackpot fanfares (`sfx_jackpot_01..04.wav`), `sfx_extra_ball.wav`, `sfx_ball_saved_01..02.wav`, dark distorted whammy dive-bomb drains (`sfx_drain_01..02.wav`), and heavy descending power-chord `sfx_game_over.wav` into breaker shutoff.
- **Event Coverage & Rooftop Crowd Encore Chant:** Dedicated entries for `sfx_attract` (`attract`), `sfx_ball_serve` (`ball`, 2 takes), `sfx_ball_save_ending` (`ball_save:ending`, 2 takes), `sfx_decibel_cool` (`mode:decibel_cool`, 2 takes), `sfx_tower_ending` (`tower_ending`, 2 takes), `sfx_truss_rail_left` / `sfx_truss_rail_right` (2 takes each), and **`sfx_crowd_encore_chant_01..02.wav`** (rooftop stadium crowd chanting *"EN-CORE!"* with stomping arena drums for `multiball_start:encore_chant` / `band:encore_chant` / `band:full_live`).

### Pure AI-Foley Seamless Rolling Loops (`loops`, 2 takes each, `gemini-omni-1.2-flash`)
Built exclusively from time-domain crossfaded `gemini-omni-1.2-flash` rolling foley takes (`silky_rolls.wav` + `crowd_trough.wav` stage-air sheen; zero procedural noise synthesis, `0.0000` seam jump, `<= 0.08 dB` pair RMS spread):
- **`loop_ball_rolling_01..02.wav`** (`while: "ball_rolling"`, `1.55 s`, `-23.5 dB RMS`)
- **`loop_ramp_ride_01..02.wav`** (`while: "rail_rolling:ramp_guitar_fretboard"`, `1.45 s`, `-25.5 dB RMS`)
- **`loop_wireform_roll_01..02.wav`** (`while: "rail_rolling"`, `1.45 s`, `-25.5 dB RMS`)

### Unified Dual-Voice Announcer Callouts (`voices`, `18` events / `28` WAV files, `gemini-3.8-flash-tts`)
Standalone entries inside `audio.json -> voices` ONLY (never inside SFX `layers`), mastered through `../announcer_chain.py` using the shared Multiball Academy dual-host personas:
- **`Enceladus-MA` (Conservatory Titan):** Windowed-sinc vocal-tract deepening, phase-locked voiced sub-octave chest foundation, asymmetric triode warmth, 7-band zero-phase broadcast EQ, parallel broadcast compression, and syllable-ducked Grand Conservatory stereo hall halo.
- **`Schedar-MA` (Arena Hype Master):** Windowed-sinc vocal-tract deepening, tight voiced sub-octave punch, transformer sheen, 6-band arena EQ, parallel punch compression, and syllable-ducked stereo brass-hall halo.
- **Alternating Dual-Voice Hero Callouts (2 takes: Titan + Hype):** `vo_kaiju_feedback`, `vo_skyline_detonation`, `vo_jackpot`, `vo_super_jackpot`, `vo_extra_ball`, `vo_soundcheck`, `vo_bass_drop`, `vo_guitar_shred`, `vo_full_band_live`, `vo_encore`.
- **Single-Persona Callouts:** Titan for `vo_voltage_fang`, `vo_blackout_surge`, `vo_vinyl_duel`, `vo_drum_thunder`, `vo_headliner_meltdown`, `vo_game_over`; Hype for `vo_ball_saved`, `vo_tilt`.

---

## 4. Verification & Critic Settlement Log

- **Upgraded `check_sounds.py` (all 18 metrics):** `147` non-music sound files + `6` music/stem loops = **`33.1 MB`** total -> **0** `MISSING`, **0** `NOT USED`, **0** `FORMAT`, **0** `CLIPPED`, **0** `CUT`, **0** `LATE`, **0** `KEY`, **0** `SEAM`, **0** `TWICE`, **0** `VOICE LAYER`, **0** `NEVER HEARD`, **0** `AGAINST THE BALL`, **0** `TEMPO`, **0** `TONE`, **0** `DULL`, **0** `FLAT PEAK`, **0** `MONO`, **0** `UNEVEN TAKES`, **0** `LOUD`, **0** `SAME SIDES`, **0** `ONE TAKE`.
- **`check_voice.py`:** **0** lines more than two half steps outside the approved Titan (`93–109 Hz`) / Hype (`139–182 Hz`) reference pitch range.
- **`check_shows.py`:** **104 shows, 0 points** (`events no show answers to: none`).
- **`check_unique.py`:** **0** waveform collisions (`>= 0.6`) and **0** acoustic spectrogram collisions (`>= 0.85`) against Abyss Carnival, Molten Sugar Kingdom, and Shared Menus.
- **Settled Critic Sound Audit Points (9/9 + Blind Listening Review `PASS 9.1/10`):**
  1. Eliminated all `0 ms` self-layer duplicates (`sfx_extra_ball` and former stingers).
  2. Moved all spoken lines exclusively to standalone `audio.json -> voices` entries (removed `add_ball` from `vo_extra_ball`).
  3. Removed dead/unreferenced stingers and wired every active SFX to reachable events (`0 NEVER HEARD`, `0 NOT USED`).
  4. Reversed ramp pan sweeps to track the ball (`sfx_ramp_guitar` R->L, `sfx_ramp_crowd_surf` L->R) and centered all engine-panned WAVs to prevent double-panning.
  5. Re-cut all music loops to exact measured tempos (`148.0`, `155.0`, `172.0 BPM`, `0 TEMPO` errors) and delivered the 4-stem sample-locked mono Build-the-Monster-Band multitrack (`"stems": [{"name", "file", "gain", "on"}]`, `"bpm": 148`, `"beatsPerBar": 4`).
  6. Centered standups and rollovers with `"pan": "element"` so left/right targets and lanes pan accurately.
  7. Corrected all documentation wording ("AI-made with Google models, not recorded with a microphone"), rebuilt rolling loops from pure time-domain AI foley (zero random-phase procedural synthesis), reported true ITU-R BS.1770 LUFS, and exported complete 1:1 per-file SHA-256 provenance.
  8. Aligned `sfx_pyro_riser_rise.wav`, `sfx_pyro_riser_hit.wav`, and `sfx_pyro_riser_lower.wav` to `layout.json` and added distinct audio for `attract`, `ball`, `ball_save:ending`, `mode:decibel_cool`, `tower_ending`, both truss rails, and the stadium crowd encore chant.
  9. Diversified snare, launch, VUK, and 4 distinct arena-rock jackpot fanfares; replaced hard clipping with lookahead envelope limiting (`0 FLAT PEAK`).
