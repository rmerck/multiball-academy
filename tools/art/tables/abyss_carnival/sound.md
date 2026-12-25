# Abyss Carnival — Sound & Music Specification (v9)

All **134 active audio files** in [`audio/`](audio/) are delivered as **48 kHz 16-bit stereo WAV** files (`35.3 MB` total including all three music loops, comfortably under the 40 MB memory ceiling) with zero procedural sine-wave effects. **Every sound, music loop, and voice line is AI-made with Google models, not recorded with a microphone** (`gemini-omni-1.2-flash` for mechanical and environmental foley, `lyria-4` for music loops and Victorian brass/calliope/marimba/crystal stingers, and `gemini-3.8-flash-tts` processed through [`../announcer_chain.py`](../announcer_chain.py) for the unified dual-host announcer bank) and wired in [`audio/audio.json`](audio/audio.json) (schema v4.0).

---

## 1. Playback Architecture & Mastering (`audio/audio.json` Schema v4.0)

- **`mix`**: Preserves 48 kHz stereo output (`sfxGain: 0.80`, `musicGain: 0.58`, `voiceGain: 0.90`, `loopGain: 0.75`, `crossfade: 0.45`, `maxVoices: 24`, `maxConcurrentCallouts: 1`). Every SFX WAV is leveled via smooth lookahead gain-envelope peak limiting (`peak <= 0.82`, zero static waveshaping and zero flat-topped peaks) so `peak * gain <= 0.80` everywhere and dense multiball mixes stay dynamic without limiter pumping.
- **Mono-Compatible Stereo Width**: Raw `lyria-4` and `gemini-omni-1.2-flash` stereo takes are combined with subtle in-phase asymmetric early reflections (`6.8 ms` / `11.8 ms`) where near-mono, and M/S side energy is smoothly constrained so every single exported WAV stays genuinely stereo (`0` identical L/R files) while folding down to single-speaker phone mono with **`<= 1.35 dB`** maximum energy loss (loops `<= 0.23 dB`).
- **Layer Transition Hygiene**: Every layered sound slice enters and exits through raised-cosine fades (`8 ms` entry on delayed layers, `16 ms` exit) so zero layers start or stop abruptly mid-waveform.
- **`takes` & Loudness Consistency**: Frequent switches, flippers, ramps, bumpers, targets, combos, and jackpots rotate across **2–7 distinct takes** (never repeating the same take twice in a row), with sibling takes inside every effect and velocity band matched tightly within `<= 0.4 dB` peak short-term RMS.
- **`strength` & `gainByStrength`**: Velocity-split takes (in table units/sec: `from: 0` soft bank vs `from: 500–550` hard bank) on `sfx_bumper_jelly`, `sfx_slingshot`, `sfx_jaw_drop`, `sfx_ride_standup`, `sfx_captive_prism`, and `sfx_kraken_spire_hit`, with every hard bank strictly louder and punchier than its soft bank.
- **`pitchJitter` & `pan`**: Subtle per-trigger micro-detune (`0.01–0.045`) prevents machine-gun repetition; stereo placement uses `"element"` (live x-coordinate on the playfield) or fixed cabinet offsets (`-0.35` left flipper, `+0.35` right flipper, `-0.45` upper-left flipper, `+0.55` right plunger lane).
- **`duckMusic` & `priority`**: High-priority moments (`sfx_jackpot`, `sfx_extra_ball`, `sfx_ball_lock`, `sfx_kraken_spire_rise`, `sfx_mode_start/complete`, and all `voices`) smoothly dip the music bus by `-2.0` to `-9.0 dB`.
- **`loops`**: Continuous click-free equal-power cosine/sine overlap-crossfaded rolling beds driven by ball speed (`gainBySpeed`, `pitchBySpeed`) bound to `ball_rolling` and `rail_rolling:<ramp_or_rail_id>`.
- **`voices` Serialization**: Every spoken callout lives strictly inside `audio.json -> voices` (never inside any SFX `layers`) with `cooldownSec: 1.2` and `maxConcurrentCallouts: 1`, ensuring the engine voice serializer keeps spoken lines from overlapping.

---

## 2. Dynamic Music Loops (`lyria-4`, 48 kHz Stereo WAV, Beat-Locked Seamless Loops)

All three music loops are rebuilt deterministically by [`make_audio.py`](make_audio.py) from archived raw `lyria-4` masters with exact integer-bar durations matching each track's true measured tempo, equal-power wrap crossfades, and smooth lookahead headroom limiting (zero beat stumble, zero flat-topped peaks):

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

## 4. Sound Effects (`sfx` — 41 Playfield & Rule Events, 107 WAVs)

- **Victorian Brass Cabinet Mechanicals (`gemini-omni-1.2-flash` + subtle `lyria-4` accents):**
  - `sfx_flip_left` (3 takes, pan `-0.35`), `sfx_flip_right` (3 takes, pan `+0.35`), `sfx_upper_flipper` (3 takes, pan `-0.45`): Crisp electromechanical solenoid snaps with warm deep-sea brass and crystal cabinet resonance.
  - `sfx_slingshot` (2 soft + 3 hard), `sfx_bumper_jelly` (3 soft aquatic glass pops + 4 hard solenoid dome kicks), `sfx_jaw_drop` (2 soft + 3 hard brass-rimmed drop clacks), `sfx_ride_standup` (2 soft + 4 hard brass/steel carnival target pings for `R-I-D-E`, booth, and `target_ferris_1/2`), `sfx_captive_prism` (2 soft + 3 hard steel-on-faceted-crystal slams), `sfx_spinner_starfish` (4 rapid crystalline blade ticks), `sfx_rollover_tick` (3 shimmering glass-droplet switch chimes), `sfx_nudge` (3 flooded submarine brass-hull thuds).
- **Deep-Sea Launchers, Centerpiece Toys & Ramps (`gemini-omni-1.2-flash` + `lyria-4`):**
  - `sfx_ball_serve` (2 takes: brass shooter-trough ready clunk + crystal ping on `ball`), `sfx_launch` (2 takes: brass spring plunger + hydro-jet launch), `sfx_geyser_vuk` (2 takes: VUK solenoid thump + pressurized hydro-geyser jet whoosh), `sfx_hole_out` (2 takes: bubbling brass saucer eject), `sfx_save_post_kickback` (2 takes: heavy kickback coil + crystal lock chime).
  - `sfx_left_orbit` (3 takes), `sfx_ramp_abyss` (3 takes, entry-only on `ramp_abyss_drop`: acrylic whoosh + ascending celesta/marimba), `sfx_ramp_coaster` (3 takes, entry-only on `ramp_tidal_coaster`: rollercoaster rush + calliope flourish), `sfx_ticket_booth` (2 takes: antique brass ticket punch + service bell + fairground jingle), `sfx_ferris_diverter` (3 takes: pneumatic brass latch + carousel chime).
  - `sfx_maw_jaw_open` (heavy brass submarine vault latch unlatch + smooth hydraulic groan + warm low nautical brass swell), `sfx_ball_lock` (2 takes: iron-jaw chomp + lock clunk + brass fanfare).
  - `sfx_kraken_spire_rise` (submarine iris hatch unlatch + bubbling hydraulic rumble + heroic brass), `sfx_kraken_spire_hit` (2 soft + 4 resonant bronze submarine bell clangs), `sfx_kraken_spire_lower` (descending bronze bell + pneumatic depressurization hiss + heavy brass hatch seal).
- **Scoring Stingers, Modes, Saves, Tilt, Attract & Celebrations (`lyria-4` + `gemini-omni-1.2-flash`):**
  - `sfx_attract_chime` (delicate crystal-harp attract shimmer), `sfx_combo_chime` (3 sparkling glass-harp/marimba takes), `sfx_voltage_up` (2 crystal voltage surges, also `lanes:reef_surge`), `sfx_skill_shot` (2 harp-and-brass flourishes covering all skill-shot triggers), `sfx_mode_start` (2 fairground brass fanfares), `sfx_mode_complete` (2 resolving brass-marimba flourishes, also `multiplier_advance`, `wizard:lit`, `lanes:trench_sweep`, `extra_ball:lit`), `sfx_mode_timeout` (submarine air-sigh + descending muted brass, also `voltage:end`, `wizard:end`), `sfx_mystery` (2 carousel-harp flourishes), `sfx_ball_saved` (heroic rescue brass & chime on `ballSaved`/`ball_save`/`shoot_again`), `sfx_extra_ball` (soaring harp & big-band celebration on `extraBall`/`extra_ball`/`add_ball`/`wizard:victory`), `sfx_jackpot` (3 big-band brass/bell jackpot fanfares), `sfx_tilt_warn` (2 metallic tilt-bob pendulum clinks + deep submarine warning bells), `sfx_tilt` (submarine bell + relay power-down + ominous horn), `sfx_drain` (descending Victorian muted brass sigh + steel trough clunk), `sfx_game_over` (Victorian minor brass & bell curtain cadence).

---

## 5. Unified Dual-Host Announcer Callouts (`voices` — 20 WAVs across 15 Events)

Abyss Carnival uses Multiball Academy's shared dual-host announcer identity (full specification in [`../ANNOUNCER.md`](../ANNOUNCER.md), deterministic 7-stage mastering chain in [`../announcer_chain.py`](../announcer_chain.py)). All lines are AI-made with `gemini-3.8-flash-tts` (`Enceladus` and `Schedar`, not recorded with a microphone) and transformed into two complementary hosts sharing one Grand Conservatory stereo acoustic halo (`-13.2 LUFS`, peak `<= 0.83`, music duck `-6.0 dB`, strictly inside `audio.json -> voices`):

- **Dual-Host Alternating Headline Callouts (2 takes — Conservatory Titan `Enceladus-MA` + Arena Hype Master `Schedar-MA`):**
  - `vo_maw_multiball` (`vo_maw_multiball_titan.wav` / `vo_maw_multiball_hype.wav` — `multiball_start:maw`, `multiball_start`)
  - `vo_jackpot` (`vo_jackpot_titan.wav` / `vo_jackpot_hype.wav` — strictly jackpot events: `jackpot`, `jackpot:maw`, `jackpot:ferris`, `jackpot:showdown`, `jackpot:wizard`, `jackpot:victory`)
  - `vo_super_jackpot` (`vo_super_jackpot_titan.wav` / `vo_super_jackpot_hype.wav` — `super_jackpot`, `jackpot:super`, `jackpot:wizard_super`)
  - `vo_grand_combo` (`vo_grand_combo_titan.wav` / `vo_grand_combo_hype.wav` — `combo:grand`, `grand_midway_combo`)
  - `vo_extra_ball` (`vo_extra_ball_titan.wav` / `vo_extra_ball_hype.wav` — strictly earned extra ball: `extraBall`, `extra_ball`; never on `extra_ball:lit`)
- **Ceremonial Showstoppers — Conservatory Titan (`Enceladus-MA`, 7 single-take lines):**
  - `vo_table_start` (*"Abyss Carnival!"* — `start`), `vo_ball_locked` (*"Ball Locked!"* — `lock:1`, `lock:2`), `vo_ferris_multiball` (*"Ferris Multiball!"* — `multiball_start:ferris`), `vo_showdown` (*"Ringmaster Showdown!"* — `multiball_start:showdown`), `vo_wizard_finale` (*"Grand Abyssal Finale!"* — `mode_start:wizard`), `vo_kraken_rise` (*"Kraken Tower Rises!"* — `tower_rise`, `up:rising_kraken_spire`, `rising_kraken_spire:rise`), `vo_game_over` (*"Game Over!"* — `game_over`).
- **Kinetic Arcade Punctuation — Arena Hype Master (`Schedar-MA`, 3 single-take lines):**
  - `vo_skill_shot` (*"Skill Shot!"* — all skill-shot triggers: `skill_shot`, `skill_shot:soft`, `skill_shot:mid`, `skill_shot:blast`, `skill_shot:lane`, `skill_shot:super`), `vo_ball_saved` (*"Ball Saved!"* — `ballSaved`, `ball_save`, `shoot_again`), `vo_tilt` (*"Tilt!"* — `tilt`).

---

## 6. Audio Review & Audit Settlement History (v8 -> v9)

1. **v8 Listening Review (Gameplay Mix + Category Audition Reels + Automated Metrics):** An independent audio critic audited the 25-second in-play gameplay mix, category audition reels (3x rolling loops, music wrap seams, mechanical banks, centerpiece toys, and callouts), and automated acoustic checks. That round replaced the old EDM-leaning multiball track with a 150 BPM Victorian big-band brass & steam-calliope frenzy, rebuilt all 4 rolling loops from `omni_smooth_roll_v3`, replaced buzzer tilt warnings with brass tilt-bob clinks and submarine bells, replaced dead spire-hit takes `h03/h04` with resonant bronze bells, replaced `sfx_maw_jaw_open_01` and `sfx_geyser_vuk_01/02` from fresh `omni_maw_vuk_v4` takes, replaced cartoon drain bubbles with a somber brass sigh + steel trough clunk, and enforced strictly monotonic Soft < Hard banks across all 6 velocity-split families.
2. **v9 Engine-Integration, Signal-Hygiene & Unified-Voice Pass:** Settled every item from automated engine playback testing and signal-integrity inspection:
   - **Beat-Locked Music Rebuilds:** Rebuilt all 3 music loops cleanly from archived raw `lyria-4` masters inside `--raw-dir` (`135 BPM` / 12 bars = `21.3333 s` for `music_main_loop.wav`, `150 BPM` / 16 bars = `25.6000 s` for `music_multiball.wav`, `163 BPM` / 16 bars = `23.5583 s` for `music_wizard_mode.wav`), eliminating wrap beat stumbles (`0 TEMPO` issues).
   - **Zero Flat-Topped Peaks & Smooth Layer Transitions:** Replaced static `tanh` waveshaping with smooth lookahead gain-envelope limiting (`0` files with `>= 3` consecutive peak samples across all 134 WAVs), added automatic raised-cosine entry/exit fades on every layer in `mix_layers`, and removed endpoint sample clamping on the 4 rolling loops in favor of pure `280 ms` equal-power overlap crossfades (`seam RMS / interior <= 1.15x`).
   - **Mono Safety & Take Leveling:** Constrained M/S side energy and grain correlation so maximum mono fold-down loss across all 134 WAVs is `1.35 dB` (`0 MONO` flags; loops `<= 0.23 dB`), and equalized every sibling take group by peak 50 ms short-term RMS (`0 UNEVEN TAKES`).
   - **Event Routing & Unified Dual-Host Voices:** Replaced all 15 legacy `Charon` voice files with 20 unified `Conservatory Titan (Enceladus-MA)` + `Arena Hype Master (Schedar-MA)` files strictly under `voices`, fixed trigger boundaries (`vo_jackpot` strictly on jackpots, `vo_extra_ball` never on `extra_ball:lit`, `vo_skill_shot` on every skill-shot variant, entry-only ramp triggers, dedicated `sfx_ball_serve` and `sfx_attract_chime`, `0 NEVER HEARD`), and rebuilt `PROVENANCE.md` with a verified 1:1 per-file SHA-256 record for all 134 active WAVs.
