# Abyss Carnival — Sound & Music Specification (v9.5)

All **158 active audio files** in [`audio/`](audio/) are delivered as **48 kHz 16-bit stereo WAV** files (`36.2 MB` total including all three music loops, comfortably under the 40 MB memory ceiling) and wired in [`audio/audio.json`](audio/audio.json) (schema v4.0). All music, loops, voice callouts, and AI-sourced mechanical/carnival SFX are AI-made with Google models (`lyria-4`, `gemini-omni-1.2-flash`, `gemini-3.8-flash-tts`), not recorded with a microphone.

---

## 1. Playback Architecture & Mastering (`audio/audio.json` Schema v4.0)

- **`mix`**: Preserves 48 kHz stereo output (`sfxGain: 0.80`, `musicGain: 0.58`, `voiceGain: 0.90`, `loopGain: 0.75`, `crossfade: 0.45`, `maxVoices: 24`, `maxConcurrentCallouts: 1`). Every SFX WAV uses smooth lookahead gain-envelope peak limiting (`peak <= 0.82`, zero flat-topped peaks) so `peak * gain <= 0.80` everywhere and dense multiball mixes stay dynamic without limiter pumping.
- **Mono-Compatible Stereo Width**: Every exported WAV stays genuinely stereo (`0` identical L/R files) while folding down to single-speaker phone mono with **`<= 1.35 dB`** maximum energy loss (loops `<= 0.23 dB`).
- **Layer Transition Hygiene**: Every layered sound slice enters and exits through raised-cosine fades (`8 ms` entry on delayed layers, `16 ms` exit) so zero layers start or stop abruptly mid-waveform.
- **`takes` & Loudness Consistency**: Frequent switches, flippers, ramps, bumpers, targets, combos, and jackpots rotate across **2–7 distinct takes** (never repeating the same take twice in a row), with sibling takes inside every effect and velocity band matched tightly within `<= 0.4 dB` peak short-term RMS.
- **`strength`, `gainByStrength` & `pitchByStrength`**:
  - **3-Tier Dynamic Flippers (`strengthInput: "pressStrength01"`, aligned with `../gameplay_feel.json`)**: `sfx_flip_left`, `sfx_flip_right`, and `sfx_upper_flipper` each ship **7 takes** across 3 velocity tiers (`soft` `from: 0.0` [2 damped brass-linkage takes], `mid` `from: 0.35` [3 crisp solenoid takes], `hard` `from: 0.75` [2 visceral full-coil brass stop-bracket smack takes]), interpolating gain and pitch smoothly (`gainByStrength: [0.38, 0.98]`, `pitchByStrength: [0.90, 1.09]` for main flippers; `[0.36, 0.92]` and `[0.93, 1.12]` for upper flipper) while keeping base `gain` (`0.76` / `0.72`) and peak ceiling (`0.58–0.75`) safely below limiter saturation (`peak * gain <= 0.68`).
  - **Ball-Speed Velocity Split Impacts (table units/sec)**: `sfx_bumper_jelly` (`from: 880` hard), `sfx_slingshot` (`from: 820` hard), `sfx_kraken_spire_hit` (`from: 860` hard), `sfx_jaw_drop` (`from: 500`), `sfx_ride_standup` (`from: 500`), and `sfx_captive_prism` (`from: 550`), recalibrated for Abyss Carnival's faster kicks so hard banks trigger cleanly on energetic impacts and stay strictly louder and punchier than soft banks.
- **`pitchJitter` & `pan`**: Subtle per-trigger micro-detune (`0.01–0.045`) prevents machine-gun repetition; stereo placement uses `"element"` (live x-coordinate on the playfield) or fixed cabinet offsets (`-0.35` left flipper, `+0.35` right flipper, `-0.45` upper-left flipper, `+0.55` right plunger lane).
- **`duckMusic` & `priority`**: High-priority moments (`sfx_jackpot`, `sfx_extra_ball`, `sfx_ball_lock`, `sfx_kraken_spire_rise`, `sfx_mode_start/complete`, and all `voices`) smoothly dip the music bus by `-2.0` to `-9.0 dB`.
- **`loops`**: Continuous click-free equal-power cosine/sine overlap-crossfaded rolling beds driven by ball speed (`gainBySpeed`, `pitchBySpeed`) bound to `ball_rolling` and `rail_rolling:<ramp_or_rail_id>`.
- **`voices` Unified Global Arbitration (`0..100` Scale)**: Every spoken callout lives strictly inside `audio.json -> voices` (never inside any SFX `layers`) using the shared `0..100` global priority scale (`show_overlap_policy.json#channels.audio.voicePriorityScale`): only one announcer line speaks at a time, and a new line interrupts ONLY when its priority is strictly higher than the currently speaking line (`vo_tilt 100 > vo_game_over 94 > vo_wizard_finale 92 > vo_super_jackpot 90 > vo_extra_ball 88 > vo_maw/ferris/showdown/grand_combo 86 > vo_jackpot 85 > vo_kraken_rise/vo_ball_locked 82 > vo_ball_saved/vo_skill_shot 78 > vo_table_start 76`).

---

## 2. Dynamic Music Loops (48 kHz Stereo WAV, Beat-Locked Seamless Loops)

All three music loops are built with exact integer-bar durations matching each track's true measured tempo, equal-power wrap crossfades, and smooth lookahead headroom limiting (zero beat stumble, zero flat-topped peaks):

1. **`music_main` (`music_main_loop.wav`, 135 BPM, D Dorian, 12 bars / 48 beats, 21.3333 s, `-14.0 LUFS`):** Bouncy underwater carnival jazz-funk groove with electric piano/marimba ostinato, seaside brass stabs, and soaring carnival lead.
2. **`music_multiball` (`music_multiball.wav`, 150 BPM, E Minor, 16 bars / 64 beats, 25.6000 s, `-13.0 LUFS`):** High-velocity Victorian deep-sea carnival big-band brass, frenetic fairground steam calliope, rapid marimba/glockenspiel arpeggios, circus timpani, and walking upright bass for Maw Multiball, Ferris Multiball, and Ringmaster Showdown.
3. **`music_wizard` (`music_wizard_mode.wav`, 163 BPM, F# Minor -> A Major, 16 bars / 64 beats, 23.5583 s, `-12.5 LUFS`):** Celebratory big-band brass fanfares and cascading crystal runs for Grand Abyssal Finale.

---

## 3. Continuous Ball-Motion Loops (`loops`)

| Loop ID | File | Engine `while` Binding | Acoustic Character |
|---|---|---|---|
| `loop_playfield_glide` | `loop_playfield_glide.wav` | `ball_rolling` | Smooth steady steel pinball gliding over lacquered hardwood playfield (`2.00 s`, `-15.5 LUFS`, `0.23 dB` mono loss). |
| `loop_abyss_chute` | `loop_abyss_chute.wav` | `rail_rolling:ramp_abyss_drop` | High-speed translucent electric-cyan acrylic ramp glide (`2.00 s`, `-14.5 LUFS`, `0.17 dB` mono loss). |
| `loop_coaster_chute` | `loop_coaster_chute.wav` | `rail_rolling:ramp_tidal_coaster` | Bright curved coral rollercoaster acrylic glide (`2.00 s`, `-14.5 LUFS`, `0.14 dB` mono loss). |
| `loop_wireform_abyss` / `loop_wireform_coaster` | `loop_wireform_return.wav` | `rail_rolling:rail_abyss_return`, `rail_rolling:rail_coaster_return` | Smooth twin-rail polished chrome wireform habitrail glide (`2.00 s`, `-14.0 LUFS`, `0.22 dB` mono loss). |

---

## 4. Sound Effects (`sfx` — 46 Playfield, Ball-Path & Rule Events, 131 WAVs)

- **Victorian Brass Cabinet Mechanicals:**
  - `sfx_flip_left` (7 takes: 2 soft damped brass-linkage taps + 3 mid solenoid snaps + 2 hard full-coil bathysphere stop-bracket smacks, pan `-0.35`), `sfx_flip_right` (7 takes: 2 soft + 3 mid + 2 hard with distinct crisper right-channel brass articulation, pan `+0.35`), `sfx_upper_flipper` (7 takes: 2 soft upper-deck brass flicks + 3 mid crystal-brass snaps + 2 hard high-tension brass whips, pan `-0.45`): 3-tier `pressStrength01` dynamic solenoid audio with warm deep-sea brass and crystal cabinet resonance.
  - `sfx_slingshot` (2 soft + 3 hard), `sfx_bumper_jelly` (3 soft aquatic glass pops + 4 hard solenoid dome kicks), `sfx_jaw_drop` (2 soft + 3 hard brass-rimmed drop clacks), `sfx_ride_standup` (2 soft + 4 hard brass/steel carnival target pings for `R-I-D-E`, booth, and `target_ferris_1/2`), `sfx_captive_prism` (2 soft + 3 hard steel-on-faceted-crystal slams), `sfx_spinner_starfish` (4 rapid crystalline blade ticks), `sfx_rollover_tick` (3 shimmering glass-droplet switch chimes), `sfx_nudge` (3 flooded submarine brass-hull thuds).
- **Deep-Sea Launchers, Centerpiece Toys, Ball-Path Foley & Ramps:**
  - `sfx_ball_serve` (2 takes: brass shooter-trough ready clunk + crystal ping on `ball`/`ball_serve`), `sfx_plunger_pull_tick` (3 takes: Victorian brass diving-bell ratchet pawl tick + damp chamber shimmer on `plunger_pull_tick`), `sfx_plunger_strike` (2 takes: crisp brass-rod release snap + pressurized hydro-pop transient on `plunger_strike`), `sfx_launch` (2 takes: brass spring plunger + hydro-jet launch), `sfx_funnel_catch` (3 takes: spun-brass trumpet/funnel collar catch clink + aquatic droplet overtone on `ramp_funnel_catch`), `sfx_ball_land` (3 takes: heavy steel ball drop onto wet lacquered reef-pier deck + hollow submarine keel thump on `wire_ball_land`), `sfx_subway_rumble` (1 take: muffled submarine hull water-duct transit rumble & deep bubble whoosh on `subway_travel`), `sfx_geyser_vuk` (2 takes: VUK solenoid thump + pressurized hydro-geyser jet whoosh), `sfx_hole_out` (2 takes: bubbling brass saucer eject), `sfx_save_post_kickback` (2 takes: heavy kickback coil + crystal lock chime).
  - `sfx_left_orbit` (3 takes), `sfx_ramp_abyss` (3 takes, entry-only on `ramp_abyss_drop`: acrylic whoosh + ascending celesta/marimba), `sfx_ramp_coaster` (3 takes, entry-only on `ramp_tidal_coaster`: rollercoaster rush + calliope flourish), `sfx_ticket_booth` (2 takes: antique brass ticket punch + service bell + fairground jingle), `sfx_ferris_diverter` (3 takes: pneumatic brass latch + carousel chime).
  - `sfx_maw_jaw_open` (heavy brass submarine vault latch unlatch + smooth hydraulic groan + warm low nautical brass swell), `sfx_ball_lock` (2 takes: iron-jaw chomp + lock clunk + brass fanfare).
  - `sfx_kraken_spire_rise` (submarine iris hatch unlatch + bubbling hydraulic rumble + heroic brass), `sfx_kraken_spire_hit` (2 soft + 4 resonant bronze submarine bell clangs), `sfx_kraken_spire_lower` (descending bronze bell + pneumatic depressurization hiss + heavy brass hatch seal).
- **Scoring Stingers, Modes, Saves, Tilt, Attract & Celebrations:**
  - `sfx_attract_chime` (delicate crystal-harp table-start welcome shimmer on `start`; silent during looping `attract` / Game Over), `sfx_combo_chime` (3 sparkling glass-harp/marimba takes), `sfx_voltage_up` (2 crystal voltage surges, also `lanes:reef_surge`), `sfx_skill_shot` (2 harp-and-brass flourishes covering all skill-shot triggers), `sfx_mode_start` (2 fairground brass fanfares), `sfx_mode_complete` (2 resolving brass-marimba flourishes, also `multiplier_advance`, `multiball:showdown_lit`, `wizard:lit`, `lanes:trench_sweep`, `extra_ball:lit`), `sfx_mode_timeout` (submarine air-sigh + descending muted brass, also `voltage:end`, `wizard:end`), `sfx_mystery` (2 carousel-harp flourishes), `sfx_ball_saved` (heroic rescue brass & chime on `ballSaved`/`ball_save`/`shoot_again`), `sfx_extra_ball` (soaring harp & big-band celebration on `extraBall`/`extra_ball`/`add_ball`/`wizard:victory`), `sfx_jackpot` (3 big-band brass/bell jackpot fanfares), `sfx_tilt_warn` (2 metallic tilt-bob pendulum clinks + deep submarine warning bells), `sfx_tilt` (submarine bell + relay power-down + ominous horn), `sfx_drain` (descending Victorian muted brass sigh + steel trough clunk), `sfx_game_over` (Victorian minor brass & bell curtain cadence).

---

## 5. Dual-Host Announcer Callouts (`voices` — 20 WAVs across 15 Events)

Abyss Carnival uses Multiball Academy's shared dual-host announcer identity (`Conservatory Titan` + `Arena Hype Master`) sharing one Grand Conservatory stereo acoustic halo (`-10.0 to -13.5 LUFS`, peak `<= 0.83`, music duck `-6.0 dB`, strictly inside `audio.json -> voices`):

- **Dual-Host Alternating Headline Callouts (2 takes — Conservatory Titan + Arena Hype Master):**
  - `vo_maw_multiball` (`vo_maw_multiball_titan.wav` / `vo_maw_multiball_hype.wav` — `multiball_start:maw`, `multiball_start`, priority `86`)
  - `vo_jackpot` (`vo_jackpot_titan.wav` / `vo_jackpot_hype.wav` — strictly jackpot events: `jackpot`, `jackpot:maw`, `jackpot:ferris`, `jackpot:showdown`, `jackpot:wizard`, `jackpot:victory`, priority `85`)
  - `vo_super_jackpot` (`vo_super_jackpot_titan.wav` / `vo_super_jackpot_hype.wav` — `super_jackpot`, `jackpot:super`, `jackpot:wizard_super`, priority `90`)
  - `vo_grand_combo` (`vo_grand_combo_titan.wav` / `vo_grand_combo_hype.wav` — `combo:grand`, `grand_midway_combo`, priority `86`)
  - `vo_extra_ball` (`vo_extra_ball_titan.wav` / `vo_extra_ball_hype.wav` — strictly earned extra ball: `extraBall`, `extra_ball`, priority `88`; never on `extra_ball:lit`)
- **Ceremonial Showstoppers — Conservatory Titan (7 single-take lines):**
  - `vo_table_start` (*"Abyss Carnival!"* — `start`, priority `76`), `vo_ball_locked` (*"Ball Locked!"* — `lock:1`, `lock:2`, priority `82`), `vo_ferris_multiball` (*"Ferris Multiball!"* — `multiball_start:ferris`, priority `86`), `vo_showdown` (*"Ringmaster Showdown!"* — `multiball_start:showdown`, priority `86`), `vo_wizard_finale` (*"Grand Abyssal Finale!"* — `mode_start:wizard`, priority `92`), `vo_kraken_rise` (*"Kraken Tower Rises!"* — `tower_rise`, `up:rising_kraken_spire`, `rising_kraken_spire:rise`, priority `82`), `vo_game_over` (*"Game Over!"* — `game_over`, priority `94`).
- **Kinetic Arcade Punctuation — Arena Hype Master (3 single-take lines):**
  - `vo_skill_shot` (*"Skill Shot!"* — all skill-shot triggers, priority `78`), `vo_ball_saved` (*"Ball Saved!"* — `ballSaved`, `ball_save`, `shoot_again`, priority `78`), `vo_tilt` (*"Tilt!"* — `tilt`, priority `100`).
