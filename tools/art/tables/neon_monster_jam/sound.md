# Voltage Fang Festival — Studio Audio, SFX & Mix Architecture

Midnight **rooftop rock-festival** pinball audio made for this table. **The sounds are AI-made with Google models, not recorded with a microphone**, and contain no calculated tones. Zero similarity to Abyss Carnival's aquatic funfair or Molten Sugar Kingdom's candy foundry. Every sound effect, continuous rolling loop, and stadium announcement is mastered at **48 kHz, 16-bit stereo PCM WAV** from generated acoustic/mechanical foley (`gemini-omni-1.2-flash`), high-gain tube-amp electric guitar/bass/arena-rock stems (`lyria-4`), and wet-PA rooftop stadium announcer callouts (`gemini-3.8-flash-tts`, `Algenib` placeholders pending shared-voice swap) with authentic stereo stage acoustics and calibrated headroom baked directly into every WAV.

---

## 1. Music Loops (`lyria-4`, 48 kHz 16-bit Stereo PCM WAV)
All three loops are sliced from full-length `lyria-4` tracks at high-continuity musical downbeats, preserving exact **64-beat lengths** with a real **bar-65 musical tail carry-over equal-power crossfade** (`0.42 s`), an **8 ms cosine boundary join** (`0.0000` sample step at the wrap boundary), and transparent true-peak limiting (`-2.0 dBFS` ceiling):
1. **`music_main_loop.wav` (`id: "music_main"`, 138 BPM, E Minor Pentatonic, `27.8261 s`, `-14.12 LUFS`, `gain: 0.56`):** Driving rooftop rock-funk concert groove — crunchy rhythm guitars, tight bass, live rock drums, bright keytar hooks, and turntable accents.
2. **`music_multiball.wav` (`id: "music_multiball"`, 158 BPM, F# Minor, `24.3038 s`, `-13.05 LUFS`, `gain: 0.60`):** Blistering double-kick stadium thrash & synthwave multiball frenzy for **Vinyl Scratch Duel** and **Kaiju Feedback Multiball**.
3. **`music_wizard_mode.wav` (`id: "music_wizard"`, 170 BPM, G Minor -> B-flat Major, `22.5882 s`, `-12.58 LUFS`, `gain: 0.62`):** Colossal dual-lead arena-rock finale anthem for **Headliner Rooftop Meltdown**.

---

## 2. Playback Schema & Headroom Engineering (`audio/audio.json`, Schema `4.0`)
Designed for the 48 kHz stereo multi-take playback engine (24 voices, soft master limiter, total memory footprint **32.9 MB** across 120 WAVs / 122 referenced sound files including music):
- **`takes` (`string[]`)**: Round-robin / no-immediate-repeat pool of 2–4 distinct takes on every repeatable switch, bumper, flipper, ramp, spinner, rollover, toy, rolling loop, and fanfare. Every multi-take SFX family is RMS-locked within `<= 0.53 dB` and every rolling loop pair within `<= 0.08 dB`. Primary hero take is mirrored in `file` for deterministic show lookup.
- **`strength` (`[{"from": 0, "takes": [...]}, {"from": 540..560, "takes": [...]}]`) + `gainByStrength` (`[soft, hard]`)**: Velocity-switched soft vs. hard studio takes (~4.8–5.2 dB step) on drum bumpers, slingshot, `R-O-K` drop bank, `A-M-P` / `Solo` / `Speaker` standups, and the rising Pyro Amp-Tower.
- **`pan` (`"element"` or `-1.0..1.0`)**: Hardware-positioned stereo imaging across the playfield (`flip_left` `-0.35`, `flip_right` `+0.35`, `kickback_amp_left` `-0.45`, `turntable` `+0.35`, ramps with baked left-to-right / right-to-left stereo sweep, and `"element"` dynamic panning on playfield parts and rolling loops).
- **`pitchJitter`**: Subtle micro-variation (`0.015–0.055`) preventing machine-gun repetition on rapid spinners, bumpers, and flippers.
- **`layers`**: Synchronized multi-layer cues (up to 4 layers with `delayMs` and per-layer `gain`) pairing hero fanfares and mode stingers with stadium PA callouts (`sfx_extra_ball`, `sfx_stinger_blackout`, `sfx_stinger_skyline_detonation`, `sfx_stinger_super_jackpot`, `sfx_stinger_meltdown_start`).
- **`duckMusic` (`{"db", "attack", "release"}`) & `priority` (`1..4`)**: Clean music ducking (`-1.2 dB` on light hits, `-3.0 dB` on ramps/pyro/kickback, `-4.5..-6.0 dB` on jackpots/callouts, `-10..-12 dB` on tilt/game over) and `mix.crossfade: 0.45 s` between music beds.
- **Baked Room, EQ & Headroom**: Rooftop stage reflections, stereo stadium PA slapback, console EQ, and calibrated peaks (`peak * gain <= 0.80`) are mastered directly into every WAV so dense multiball mixes stay wide and punchy without riding the limiter.

---

## 3. Complete Sound Effect Palette (`36` SFX Groups + `3` Loops + `10` Stadium PA Callouts)

### Mechanical, Drum-Kit & Stage Hardware (`gemini-omni-1.2-flash` + `lyria-4`)
- **Flippers (`sfx_flip_left`, `sfx_flip_right`, 4 takes each):** Heavy hardwood-cabinet solenoid thump (`18–32% <200 Hz` cabinet body) paired with rock guitar-pedal stomp clicks and 2-stage stop-post snaps (left with snare-rim snap, right with crisp bronze rim tick).
- **3-Drum Crescent Bumper Nest (`sfx_drum_snare`, `sfx_drum_tom`, `sfx_drum_cymbal`, 4 velocity takes each):** Pure live acoustic rock snare cracks with overhead stage bloom (`bumper_drum_snare`), resonant concert tom booms with kit sympathy (`bumper_drum_tom_l`), and hammered bronze splash & crash cymbals (`bumper_drum_cymbal`).
- **Amp-Cabinet Slingshot (`sfx_slingshot`, 4 velocity takes):** Tight `~250 ms` elastic tube-amp cabinet solenoid kick layered with a single palm-muted electric guitar punch (`sling_amp_right`).
- **Vinyl & Lightning Spinners (`sfx_spinner_vinyl`, 4 takes) & Turntable Whirl (`sfx_turntable_whirl`, 3 takes):** Razor-crisp single-stroke DJ needle-zip ticks (`~160 ms`) engineered for rapid-fire spins, plus real vinyl needle drops and motorized platter backspins (`spinner_vinyl_record`, `spinner_left_lightning`, `toy_vinyl_turntable`, `mode:vinyl_rpm_up`, `bank:speakers`).
- **`R-O-K` Circuit-Breaker Drop Bank (`sfx_drop_jam_rok`, 4 velocity takes):** Tight tactile plastic-and-steel drop-target slams + heavy breaker toggle clacks + muted bass thump (`drop_rok_r/o/k`, `bank:rok`).
- **`A-M-P` / `Solo` / `Speaker` Standups (`sfx_amp_standup`, 4 velocity takes) & Captive Crystal Guitar Pick (`sfx_captive_pick`, 4 takes):** Crisp acrylic standup target thwacks with tight guitar-pick accents, plus heavy steel-on-steel captive ball clacks blossoming into overdriven pinch harmonics (`captive_guitar_pick`).
- **Rollovers (`sfx_rollover_amp`, 4 takes), Stage Diverter/Gate (`sfx_diverter_stage`, 3 takes), Stage VUK (`sfx_stage_vuk`, 3 takes), Soundboard Scoop (`sfx_soundboard_scoop`, 3 takes), Hole Eject (`sfx_hole_out`, 3 takes), Amp-Cannon Launch (`sfx_launch`, 3 takes):** Cohesive pentatonic wire rollover clicks, pure heavy chrome truss-gate solenoid clanks, pressurized backstage confetti-cannon VUK pops, heavy steel saucer ball-catch clunks into distorted rock chords, crisp single-impulse saucer kickouts, and heavy metal spring-plunger cannon launches.
- **Nudge (`sfx_nudge`, 3 takes), Kickback (`sfx_kickback_amp`, 3 takes) & Tilt (`sfx_tilt`):** Heavy hardwood road-case cabinet shove + cabinet-foot settle double-thud and vintage guitar-amp spring-reverb tank shimmer (`21–28% <200 Hz`), explosive amp-coil kickback feedback blasts, and industrial circuit-breaker trip BANG into electric arc short-circuit blackout.

### Ramps, Centerpiece Toys, Pyrotechnics & Arena-Rock Fanfares
- **Guitar-Fretboard Ramp (`sfx_ramp_guitar`, 3 takes) & Crowd-Surf Ramp (`sfx_ramp_crowd_surf`, 3 takes):** Blistering ascending two-hand electric-guitar tap-shred runs sweeping left-to-right, contrasted with roaring rooftop festival crowd cheers + sliding punk power-chord riffs sweeping right-to-left.
- **Rex Decibel Kaiju (`sfx_kaiju_jaw`, 3 takes; `sfx_kaiju_lock`, 2 takes):** Heavy articulated chrome jaw hinges + guttural stadium Kaiju roar (`lock:kaiju_open`, `lock:kaiju_charge`, `jackpot:kaiju_super_lit`), and chrome jaw gulp + colossal drop-E lock power chords (`hole_kaiju_mouth`, `lock:kaiju_fed`).
- **Rising Pyro Amp-Tower (`sfx_pyro_riser_rise`, 2 takes; `sfx_pyro_riser_hit`, 4 velocity takes; `sfx_pyro_riser_lower`, 2 takes):** Hydraulic scissor-lift motor + flame ignition, rooftop pyrotechnic mortar explosions with titanium firework crackle + rock power-chord slams, and compressed-air pneumatic vent hiss + heavy steel trapdoor lock.
- **Jackpots, Rescue, Drain, Game Over & Act Stingers (`sfx_jackpot` 3 takes, `sfx_extra_ball`, `sfx_ball_saved` 2 takes, `sfx_drain` 2 takes, `sfx_game_over`, `sfx_stinger_blackout`, `sfx_stinger_skyline_detonation`, `sfx_stinger_super_jackpot`, `sfx_stinger_meltdown_start`):** 100% cohesive heavy distorted dual-guitar arena-rock fanfares & rooftop fireworks (zero game-show brass), soaring electric-guitar rescue shreds, steel trough clanks with dark distorted whammy-bar dive-bombs, brooding heavy midnight power-chord game-over cadence into hard breaker shutoff, and dedicated multi-layered stingers for every major festival act.

### Continuous Seamless Rolling Loops (`loops`, 2 RMS-locked seamless takes each)
Built via real-spectrum circular overlap-add resynthesis (`spectral_smooth_texture`) blended with transient-tamed real surface grain for completely continuous, non-rhythmic rolling beds (`0.0000` seam jump, `<= 0.08 dB` pair spread):
- **`loop_ball_rolling_01..02.wav` (`while: "ball_rolling"`, `-23.5 dB RMS`):** Polished steel pinball rolling across resonant hollow hardwood concert stage decking (`gainBySpeed: [0.10, 0.44]`, `pitchBySpeed: [0.84, 1.24]`).
- **`loop_ramp_ride_01..02.wav` (`while: "rail_rolling:ramp_guitar_fretboard"`, `-25.5 dB RMS`):** Fast glossy acrylic electric-blue guitar fretboard ramp glide (`gainBySpeed: [0.22, 0.56]`, `pitchBySpeed: [0.88, 1.32]`).
- **`loop_wireform_roll_01..02.wav` (`while: "rail_rolling"`, `-25.5 dB RMS`):** Continuous singing twin chrome stage-truss wireform rails (`gainBySpeed: [0.20, 0.54]`, `pitchBySpeed: [0.90, 1.30]`).

### Rooftop Stadium PA Callouts (`voices`, `gemini-3.8-flash-tts`, `Algenib` Placeholders)
10 stereo wet-PA callouts processed with warm mic-preamp drive, open-air PA slapback, and rooftop arena reflections (clean pronunciation verified; ready for drop-in replacement once the shared cross-table thunderous announcer voice is selected):
- `vo_voltage_fang.wav` (*"Voltage Fang Festival!"*), `vo_blackout_surge.wav` (*"Blackout Surge!"*), `vo_vinyl_duel.wav` (*"Vinyl Scratch Duel!"*), `vo_drum_thunder.wav` (*"Drum Thunder!"*), `vo_kaiju_feedback.wav` (*"Kaiju Feedback Multiball!"*), `vo_skyline_detonation.wav` (*"Skyline Detonation!"*), `vo_jackpot.wav` (*"Jackpot!"*), `vo_super_jackpot.wav` (*"Super Jackpot!"*), `vo_headliner_meltdown.wav` (*"Headliner Meltdown!"*), and `vo_extra_ball.wav` (*"Extra Ball!"*).

---

## 4. Verification & Independent Second-Pair-of-Ears Audio Review
- **Automated Checks:**
  - `check_sounds.py`: **0** `MISSING`, **0** `NOT USED`, **0** `FORMAT`, **0** `CLIPPED`, **0** `CUT`, **0** `LATE`, **0** `KEY`, **0** `SEAM`, **0** `TONE`, **0** `DULL`, **0** `LOUD`, **0** `SAME SIDES`, **0** `ONE TAKE` across all 122 referenced sound files (**32.9 MB** total with music).
  - `check_shows.py`: **87 shows, 0 points**.
  - `check_unique.py`: **0** waveform collisions (`>= 0.6`) and **0** acoustic spectrogram collisions (`>= 0.85`) against Abyss Carnival, Molten Sugar Kingdom, and Shared Menus.
- **Independent Blind Audio Critic Review (`6.0/10` -> `8.6/10` -> `PASS 9.1/10`):**
  - *Round 1 (6.0/10 — Needs Fixes):* Flagged thin `<200 Hz` flippers & nudge, clean-guitar plunger launch, vinyl-scratch diverter, overly musical snare/slingshot/drop/standup/scoop decays, double-stroke vinyl spinner, bongo-like hole eject, metallic cutlery/cowbell clinks in rolling loops, a musical cliff on `music_multiball` loop wrap, disco/funk brass in jackpots & game over, uneven within-family RMS jumps, and dry/goofy `Fenrir` voice takes.
  - *Pass 2 + Pass 3 Settlement:* Restored heavy hardwood `<200 Hz` body on flippers & nudge, pure spring-plunger launch, pure steel-gate diverter, pure acoustic rock drums, tight `~250 ms` slingshots/drops/standups, single-stroke `~160 ms` vinyl spinner, steel-catch scoop, single-impulse saucer kickout, beat-snapped 64-beat music wraps with bar-65 carry-over, 100% pure arena-rock guitar fanfares & dark power-cut game over, RMS-locked families (`<= 0.53 dB`), and wet-PA `Algenib` placeholders.
  - *Round 2 (8.6/10 -> Final Spot-Check **PASS 9.1/10**):* Caught two final details — a muted wah-horn slip-through in `sfx_drain_02.wav` and a 4–5 dB `_01/_02` spread + slight breathiness on rolling loops. Replaced `sfx_drain_02.wav` with a dark distorted electric-guitar dive-bomb matching `_01` (`0.02 dB` match) and RMS-locked all three rolling loop pairs (`<= 0.08 dB` spread) with tighter tactile surface micro-grain. Re-verified by ear for **PASS (9.1/10)**; noted inflection polish targets (`vo_super_jackpot`, `vo_skyline_detonation`, `vo_headliner_meltdown`) for the upcoming shared-voice announcer pass.
