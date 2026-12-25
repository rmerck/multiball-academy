# Molten Sugar Kingdom — Soundtrack, Audio & SFX Design (v3.16)

## 1. Sonic Identity: Volcanic Royal Candy Foundry
**Molten Sugar Kingdom** uses a **Volcanic Royal Candy Foundry** audio library, derived from the raw takes listed in `PROVENANCE.md` and acoustically separated from every other table in the collection:

- **Physical Mechanicals:** Heavy forged-brass & cast-iron cabinet flippers with warm copper solenoid heft, glazed porcelain and rock-candy crystal pop bumpers, brittle amber spun-sugar glass armor shatters, thick bubbling molten-caramel cauldron pours and viscous plunge splashes, pressurized boiler-piston plunger ticks/strikes & kickback blasts, crystalline peppermint-glass spinner clicks, hammered-copper bell funnel catches, volcanic basalt wireform landings, cast-iron boiler-gate ball serves, subterranean volcanic forge-pipe subway rumbles, and a signature **blacksmith hammered-copper Rising Lava Anvil** (hydraulic bellows rise, resonant forged-anvil strikes, and hot steam-quench descent).
- **Musical Accents & Fanfares:** Warm rosewood marimba, xylophone, celesta, concert harp, hammered dulcimer, tubular bells, and drumless royal palace brass fanfares resolving onto clean sustained button chords with natural reverberant decay — completely distinct from aquatic calliope or arena rock guitar.
- **Continuous Rolling Physics:** Three distinct surface-specific seamless rolling loops — dark obsidian slate deck, glossy spun-sugar candy ramp chute, and singing twin-copper wireform rail.

---

## 2. Format, Engine Schema & Headroom Architecture
All **160 active WAV files** inside `audio/` (`38.0 MB` total, safely under the `40 MB` playback ceiling) are mastered to **48 kHz, 16-bit true stereo WAV** using smooth lookahead envelope peak limiting (**0 flat-topped peaks**), mono-compatible stereo imaging (**<= 2.2 dB** fold-down loss on phone speakers), and `4.5–6.0 ms` cosine layer-edge fades (zero internal layer-boundary clicks), with all room tone, EQ, compression, stereo width, fade tails, and loop seams baked directly into the audio files.

`audio/audio.json` (`schemaVersion: "3.16"`) drives the stereo multi-take playback engine with:
- **Bus Balance (`mix`):** `sfxGain: 0.88`, `musicGain: 0.54`, `voiceGain: 0.90`, `crossfade: 0.45 s`, `duckMusicDbOnCallout: -6.5 dB` (`0.03 s` attack / `0.40 s` release), `pauseFadeSec: 0.06 s`, `maxVoices: 24`, priority order `callout > mechanical > stinger > loop > music`.
- **Headroom & Loudness Hierarchy (True ITU-R BS.1770 K-Weighted Integrated LUFS):**
  - Every SFX and voice entry obeys `peak * gain <= 0.80` with **0 flat-topped peaks** and **<= 2.0 dB** inter-take loudness spread (`UNEVEN TAKES: 0`), preserving clean polyphonic headroom during chaotic multiball play.
  - Core mechanicals (flippers, bumpers, plunger, anvil hits, armor shatters) sit around `-18.5` to `-14.6 LUFS` (true BS.1770) so they punch cleanly above the `-14.0` to `-12.5 LUFS` music bed (`musicGain: 0.54`).
  - Flagship fanfares sit around `-14.6` to `-13.8 LUFS` and dynamically duck the music bus by `-4.0` to `-12.0 dB`; unified dual-host announcer callouts are mastered through `../announcer_chain.py` to `-10.3` to `-13.5 LUFS` integrated BS.1770 (`<= 0.84` peak ceiling, `gain: 0.88`, `vo_tilt` leveled to `-12.8 LUFS` at `gain: 0.94`, ducking music `-6.5 dB`).
- **Anti-Fatigue & Spatial Realism:**
  - **Multi-take rotation (`takes`):** 3–4 distinct takes on every frequent playfield event, 2 seamless takes on every continuous loop, and 2 alternating dual-host takes (`titan` + `hype`) on recurring headline callouts.
  - **Velocity dynamics (`strength` + `strengthInput` + `gainByStrength` + `pitchByStrength`):** 3-tier `pressStrength01` velocity-layered flipper audio (`soft` `0.00..0.34`, `mid` `0.35..0.74`, `hard` `0.75..1.00`) across `sfx_flip_left`, `sfx_flip_right`, and `sfx_upper_flipper` (8 takes each: 2 soft, 4 mid, 2 hard, `gain: 0.82`) synced to `../gameplay_feel.json`, plus velocity-split soft/hard takes on bumpers (`from: 880` u/s), rising lava anvil strikes (`from: 860` u/s), golem armor bashes, drop targets, standups, and the captive sugar cube.
  - **Spatial stereo panning (`pan`):** Flipper and launch WAVs are mastered centered (`pan=0.0` in the audio files) so the engine's `audio.json` panning (`-0.35` / `+0.35` / `-0.48`) applies cleanly once without double-panning; dynamic `"pan": "element"` handles playfield toys, targets, rollovers, and rolling loops.
  - **Layered accents (`layers`):** `sfx_golem_crown_pop` attaches a single delayed (`35 ms`) heavy crystal shatter layer (`sfx_golem_bash_04.wav`) beneath the primary forged gold crown pop-ping and royal brass burst (never self-listing its primary file at `0 ms`, and never placing spoken callouts inside SFX `layers`).

---

## 3. Music Loops
All three seamless equal-power crossfaded music loops are beat-verified to exact measured integer bar counts (`TEMPO: 0`) and calibrated to exact **ITU-R BS.1770 K-weighted integrated LUFS** targets:

| ID | File | Measured BPM / Bars | Key | Duration | Target / Measured BS.1770 LUFS | Triggers |
| :--- | :--- | :---: | :--- | :---: | :---: | :--- |
| `music_main` | `music_main_loop.wav` | 132 BPM (16 bars) | A Phrygian Dominant | 29.09 s | -14.0 / -14.01 LUFS | `table_start`, `normal_play` |
| `music_multiball` | `music_multiball.wav` | 152 BPM (12 bars) | C Minor | 18.95 s | -13.0 / -13.13 LUFS | `multiball_start:shatter`, `multiball_start:caldera`, `multiball_start:forge_spark` |
| `music_wizard` | `music_wizard_mode.wav` | 160 BPM (12 bars) | E Minor -> G Major | 18.00 s | -12.5 / -12.60 LUFS | `mode_start:wizard`, `wizard:start` |

---

## 4. Seamless Continuous Physics Loops (`audio.json -> loops`)
Each rolling surface provides **2 distinct phase-matched seamless loop takes** modulated in real time by ball velocity (`gainBySpeed`, `pitchBySpeed`) and horizontal position (`pan: "element"`):

| Loop ID | Files (2 takes) | `while` Condition | Speed Gain / Pitch | Surface Texture |
| :--- | :--- | :--- | :---: | :--- |
| `loop_ball_rolling` | `loop_ball_rolling_01.wav`, `loop_ball_rolling_02.wav` | `ball_rolling` | `0.05..0.28` / `0.88..1.22` | Smooth steel ball rolling on polished dark obsidian slate deck (`-21.1 LUFS`) |
| `loop_ramp_licorice` | `loop_ramp_ride_01.wav`, `loop_ramp_ride_02.wav` | `rail_rolling:ramp_licorice_spiral` | `0.12..0.36` / `0.90..1.25` | Silky hollow glide through glossy spun-sugar licorice ramp chute (`-20.3 LUFS`) |
| `loop_ramp_cauldron` | `loop_ramp_ride_01.wav`, `loop_ramp_ride_02.wav` | `rail_rolling:ramp_cauldron_jump` | `0.12..0.36` / `0.90..1.25` | Silky hollow glide up the cauldron jump ramp chute (`-20.3 LUFS`) |
| `loop_ramp_fallback` | `loop_ramp_ride_01.wav`, `loop_ramp_ride_02.wav` | `rail_rolling` | `0.12..0.36` / `0.90..1.25` | Default candy chute glide fallback for any unnamed elevated rail (`-20.3 LUFS`) |
| `loop_wireform_roll` | `loop_wireform_roll_01.wav`, `loop_wireform_roll_02.wav` | `rail_rolling:rail_caramel_cross` | `0.12..0.34` / `0.92..1.24` | Smooth singing twin-copper wireform rail hum and glide (`-20.3 LUFS`) |

---

## 5. Sound Effects Catalog (43 SFX IDs)

### Core Mechanicals, Ball-Path Transitions & Cabinet Hardware
- **`sfx_flip_left` (8 takes: 2 soft, 4 mid, 2 hard; `pressStrength01`, `gain: 0.82`, pan `-0.35`):** Heavy forged-brass & cast-iron left foundry flipper — gentle damped linkage tap (`soft`), crisp everyday solenoid snap (`mid`), and thunderous stop-bracket clang-thump (`hard`) (`flip_left`, `flip:left`).
- **`sfx_flip_right` (8 takes: 2 soft, 4 mid, 2 hard; `pressStrength01`, `gain: 0.82`, pan `+0.35`):** Distinct hammered-copper right foundry flipper — delicate bright-spring tap (`soft`), crisp copper punch (`mid`), and resonant brass-spring stop-bracket snap-thump (`hard`) (`flip_right`, `flip:right`).
- **`sfx_upper_flipper` (8 takes: 2 soft, 4 mid, 2 hard; `pressStrength01`, `gain: 0.82`, `pan: "element"`):** Tight compact brass-solenoid cross-fire wing & mid-right flippers (`flip_left_wing`, `flip_mid_right`) scaled `0.94x` gain / `+0.03` pitch offset.
- **`sfx_plunger_pull_tick` (3 takes, pan `-0.48`):** Cast-iron boiler pressure-valve ratchet click with crisp dry steam puff (`plunger_pull_tick`).
- **`sfx_plunger_strike` (2 takes, pan `-0.48`):** Heavy forged-copper boiler-piston striker slam & pressurized steam burst (`plunger_strike`).
- **`sfx_ball_serve` (2 takes, pan `-0.48`):** Cast-iron boiler-gate clack with warm copper shooter-lane roll-in onto the plunger tip (`ball_serve`).
- **`sfx_funnel_catch` (3 takes, `pan: "element"`):** Thick hammered-copper licorice bell funnel clang with crisp sugar-crystal ring (`ramp_funnel_catch`).
- **`sfx_cauldron_plunge` (2 takes, `pan: "element"`):** Dense viscous molten-caramel cauldron plunge plop & sizzling volcanic bubble splash (`cauldron_plunge`).
- **`sfx_ball_land` (3 takes, `pan: "element"`):** Dense steel pinball landing on dark volcanic basalt & hammered-copper foundry deck plate (`wire_ball_land`).
- **`sfx_subway_rumble` (1 take, pan `0.0`):** Deep volcanic forge-pipe subterranean travel rumble with pressurized ember hiss (`subway_travel`).
- **`sfx_launch` (3 takes, pan `-0.48`):** Meaty coiled-brass boiler-piston plunger thwack & pressurized candy-cannon steam launch (`launch`, `caldera_escalate`, `multiball_start:forge_spark`).
- **`sfx_nudge` (3 takes):** Heavy cast-iron furnace cabinet shake with bubbling caramel cauldron slosh & steam puff (`nudge`).
- **`sfx_tilt_warn` (2 takes, ducks music `-4 dB`):** Urgent double-strike overheating copper boiler pressure-bell tilt warning & steam hiss (`tilt:warn_1`, `tilt:warn_2`).
- **`sfx_boilover_warn` (2 takes, ducks music `-3.5 dB`):** Dedicated urgent boiling copper-kettle pressure-valve steam whistle, rapid bubbling caramel & rattling brass lid alert signaling `"POUR NOW!"` (`batch_boilover_warn`, `batch:boilover_warn`).
- **`sfx_tilt` (1 blackout take, ducks music `-12 dB`):** Heavy cast-iron furnace gate shutoff, power-relay drop & dying boiler steam blowdown (`tilt`).

### Playfield Targets, Bumpers, Spinner & Toys
- **`sfx_bumper_candy` (4 soft/hard takes, `pan: "element"`):** Solenoid-driven glazed porcelain & rock-candy crystal pop bumpers (`bumper_lava_orange`, `bumper_berry_pink`, `bumper_mint_turq`, `bumper_lemon_rogue`, `bumper_lower_kicker`).
- **`sfx_golem_bash` (4 soft/hard takes, `pan: "element"`):** Brittle amber spun-sugar glass armor shatter & scattering crystal shards (`target_golem_left_fist`, `target_golem_chest_core`, `target_golem_right_fist`, `toy_sugar_golem`, `golem_armor_crack`).
- **`sfx_melt_drop` (4 soft/hard takes, `pan: "element"`):** Sizzling copper drop-target plate clanks with hot volcanic skillet steam (`drop_fud_f`, `drop_fud_u`, `drop_fud_d`).
- **`sfx_bake_standup` (4 soft/hard takes, `pan: "element"`):** Glazed chocolate-vault ceramic tile knocks with candy-crystal sparkle (`target_bake_b/a/k/e`, `target_caldera_1/2`).
- **`sfx_spinner_peppermint` (4 rapid-fire 78–112 ms takes, `pan: "element"`):** Crisp crystalline peppermint-glass & copper candy-mill blade flicks (`spinner_peppermint_gorge`, `spin:spinner_peppermint_gorge`).
- **`sfx_peppermint_gear` (3 audio takes, `pan: "element"`):** Clockwork hardwood-and-copper candy-mill gear ratchet whirr (`toy_peppermint_gear`).
- **`sfx_captive_cube` (4 soft/hard takes, `pan: "element"`):** Faceted turquoise glass sugar cube slammed on brass rail with crystal ring (`captive_sugar_cube`, `forge_pot_feed`).
- **`sfx_rollover_hot` (4 takes, `pan: "element"`):** Sizzling sugar-crystal sparkle & delicate celesta/marimba rollover chimes (`roll_hot_h/o/t`, `roll_gauge_low/mid/high`, `roll_left_wing_feed`, `roll_left_escape`, `roll_right_funnel`, `roll_right_outlane`, `roll_lava_arch`).

### Ramps, Cauldron, VUK, Scoops, Gates & Rising Lava Anvil
- **`sfx_ramp_licorice` (3 audio takes):** Glossy spun-sugar licorice spiral ramp whoosh with glittering crystal glide (`ramp_licorice_spiral`, `rail_caramel_cross`).
- **`sfx_ramp_cauldron_jump` (3 audio takes):** Cross-table ramp launch whoosh splashing into the hot bubbling caramel cauldron (`ramp_cauldron_jump`).
- **`sfx_cauldron_lock` (3 audio takes, ducks music `-3.5 dB`):** Thick bubbling molten caramel pour, steam sizzle & single resonant copper kettle gong (`hole_cauldron_pour`, `toy_cauldron`).
- **`sfx_chocolate_vuk` (3 audio takes):** Pressurized brass steam-piston VUK launch & chocolate-vault pop (`hole_chocolate_vuk`, `char_forge_imps`).
- **`sfx_foundry_scoop` (3 audio takes, ducks music `-3.5 dB`):** Iron saucer catch, boiler steam vent hiss, bubbling kettle & copper chime (`hole_overboil_vent`, `char_gingerbread_guard`, `batch_overboil`).
- **`sfx_hole_out` (3 takes):** Forged-brass solenoid saucer eject pop with caramel glug & copper ring (`holeOut`).
- **`sfx_lava_diverter` (3 takes):** Forged-iron volcanic foundry diverter gate clang & pressurized steam vent (`diverter_lava_gate`, `gate_plunger_left`, `diverter_open`, `caldera_primed`).
- **`sfx_kickback_magma` (3 takes):** Pressurized caramel cannon kickback blast & iron magma save-post lock (`kickback_caramel_left`, `enter:kickback_caramel_left`, `post_magma_save`, `post_up`, `bank:fud`).
- **`sfx_lava_anvil_rise` (2 audio takes, ducks music `-4 dB`):** Twin-leaf cast-iron blast door grinding open with rising bellows roar, steam burst & heavy iron lock (`rising_lava_anvil:rise`, `tower_rise`, `up:rising_lava_anvil`, `golem_wave_regen`, `multiball_start:caldera`).
- **`sfx_lava_anvil_hit` (4 soft/hard takes, ducks music `-3 dB`):** Blacksmith hammered-copper anvil ringing strikes with molten sparks & sizzle (`rising_lava_anvil:hit`, `hit:rising_lava_anvil`).
- **`sfx_lava_anvil_lower` (2 audio takes):** Hot forged anvil steam-quench plunge hiss & twin cast-iron blast door lock descent (`rising_lava_anvil:lower`, `sunk:rising_lava_anvil`, `post_down`).

### Naturally Resolved Stingers & Royal Fanfares
- **`sfx_golem_crown_pop` (2 takes + `35 ms` shatter layer, ducks music `-5 dB`):** Forged gold crown pop-ping, spun-sugar glass shatter & resolved drumless royal brass burst (`toy_sugar_golem.crown`, `multiball_start:shatter`, `jackpot:core`, `wizard_lit`, `wizard:lit`, `mode_start:wizard`, `wizard:start`, `jackpot:crown_supernova`).
- **`sfx_skill_shot` (2 takes, ducks music `-4.5 dB`):** Sparkling celesta, concert harp & hammered-dulcimer skill-shot flourish (`skill_shot`, `skill_shot:sweet_spot`, `skill_shot:forge_snap`).
- **`sfx_combo_chime` (3 takes):** Crisp rosewood marimba, hammered-dulcimer & sugar-crystal combo accent (`combo`, `combo:chain_2x/3x/5x`, `kickback_lit`, `thermometer_step`, `batch_progress`).
- **`sfx_mode_complete` (2 takes, ducks music `-5 dB`):** Resolved solo xylophone/celesta & drumless royal brass completion cadence (`mode_complete`, `batch_ready`, `batch:ready`, `bank:bake`, `bank:hot`, `start`, `mode_complete:eruption_victory`, `wizard:victory`, `wizard_end`, `wizard:end`, `bonus`).
- **`sfx_ball_saved` (2 takes, ducks music `-4 dB`):** Sparkling turquoise celesta & concert harp sugar-crystal ball rescue swirl (`ballSaved`, `ball_save`).
- **`sfx_extra_ball` (2 takes, ducks music `-6 dB`):** Majestic resolved royal palace trumpet, glockenspiel & tubular bell Extra Ball herald (`extraBall`, `extra_ball`, `shoot_again`).
- **`sfx_jackpot` (3 takes, ducks music `-6 dB`):** Signature hammered-copper anvil downbeat into naturally resolved royal brass & bell Jackpot fanfares (`jackpot`, `jackpot:shard`, `jackpot:volcano`, `jackpot:eruption`, `jackpot:victory_lap`, `batch_poured`, `batch_royal_blend`, `bonus:golden_temper`, `combo:chain_8x`, `extra_ball:reserve_points`).
- **`sfx_drain` (2 takes, ducks music `-4.5 dB`):** Playful descending marimba/bassoon sigh with cooling molten-lava steam hiss (`drain`, `batch_boilover`, `wizard:failed`).
- **`sfx_game_over` (1 take, ducks music `-8 dB`):** Whimsical royal candy foundry closing orchestral cadence, copper bell & soft boiler sigh (`game_over`).

---

## 6. Unified Dual-Voice Announcer Callouts (`audio.json -> voices`)
All **14 voice entries (18 WAV files)** come from the raw takes listed in `PROVENANCE.md` and are mastered through the shared Multiball Academy signature vocal chain ([`../announcer_chain.py`](../announcer_chain.py), full architecture in [`../ANNOUNCER.md`](../ANNOUNCER.md)). Every spoken callout lives strictly inside `audio.json -> voices` (never inside any SFX `layers` entry) and uses the canonical unified `0..100` `voicePriorityScale` (`tools/art/interface/show_overlap_policy.json -> channels.audio.voicePriorityScale`, where a strictly higher priority interrupts and equal/lower drops) so cross-layer menu and table announcements arbitrate cleanly while ducking music by `-6.5 dB`:

- **Conservatory Titan (`Enceladus-MA`) — Ceremonial & Mythic Lines (7 single-take files):**
  - `vo_molten_sugar_kingdom` (`vo_molten_sugar_kingdom.wav`, `"Molten Sugar Kingdom!"`, priority `76` — `start`)
  - `vo_batch_ready` (`vo_batch_ready.wav`, `"Batch Ready!"`, priority `78` — `batch_ready`, `batch:ready`)
  - `vo_royal_blend` (`vo_royal_blend.wav`, `"Royal Blend!"`, priority `82` — `batch_royal_blend`, `batch:royal_blend`)
  - `vo_caldera_overflow` (`vo_caldera_overflow.wav`, `"Caldera Overflow!"`, priority `86` — `multiball_start:caldera`)
  - `vo_golden_temper` (`vo_golden_temper.wav`, `"Golden Temper!"`, priority `82` — `bonus:golden_temper`)
  - `vo_great_sugar_eruption` (`vo_great_sugar_eruption.wav`, `"Great Sugar Eruption!"`, priority `92` — `mode_start:wizard`, `wizard:start`)
  - `vo_game_over` (`vo_game_over.wav`, `"Game Over!"`, priority `94` — `game_over`)
- **Arena Hype Master (`Schedar-MA`) — Kinetic Arcade Punctuation (3 single-take files):**
  - `vo_overboil` (`vo_overboil.wav`, `"Overboil!"`, priority `78` — `batch_overboil`, `batch:overboil`)
  - `vo_ball_saved` (`vo_ball_saved.wav`, `"Ball Saved!"`, priority `78` — `ball_save`, `ballSaved`)
  - `vo_tilt` (`vo_tilt.wav`, `"Tilt!"`, priority `100`, `gain: 0.94` — `tilt`)
- **Alternating Dual-Host Co-Host Callouts (`titan` + `hype`, 4 × 2 takes = 8 files):**
  - `vo_golem_shatter` (`vo_golem_shatter_titan.wav`, `vo_golem_shatter_hype.wav`, `"Golem Shatter!"`, priority `86` — `multiball_start:shatter`)
  - `vo_jackpot` (`vo_jackpot_titan.wav`, `vo_jackpot_hype.wav`, `"Jackpot!"`, priority `85`, `replaceCategory: "jackpot_repeat"` — `jackpot`, `jackpot:shard`, `jackpot:volcano`, `jackpot:eruption`, `jackpot:victory_lap`)
  - `vo_super_jackpot` (`vo_super_jackpot_titan.wav`, `vo_super_jackpot_hype.wav`, `"Super Jackpot!"`, priority `90` — `jackpot:core`, `jackpot:crown_supernova`)
  - `vo_extra_ball` (`vo_extra_ball_titan.wav`, `vo_extra_ball_hype.wav`, `"Extra Ball!"`, priority `88`, `queueIfBlocked: true`, `maxQueueWaitSec: 1.8`, `match: "exact"`, excludes `extra_ball:lit` and `extra_ball:reserve_points` so `"Extra Ball!"` never plays on Royal Reserve point awards — `extra_ball`, `extraBall`)

---

## 7. Quality Review & v3.15–v3.16 Engineering Hardening
All audio assets were verified by automated measurement covering all 18 unified dual-host announcer clips, music loop joins, individual SFX (including all 7 v3.15 Ball-Path Foley families), and a full-gameplay mix:

- **Design & Mix Refinements Settled (v3.4–v3.5):**
  - Tightened `sfx_spinner_peppermint` to crisp `78–112 ms` crystalline peppermint-glass & copper blade clicks; removed all orchestral bleed from the 7 hardware/ramp/cauldron/VUK/scoop/gear SFX; rebuilt all 3 rolling loop pairs with smooth continuous textures and RMS-matched phase crossfades; rebuilt all flagship fanfares with drumless resolved sustained chords (adding a hammered-copper anvil downbeat to `sfx_jackpot`); boosted cabinet punch on flippers, bumpers, and plunger under `mix.musicGain: 0.54` / `mix.sfxGain: 0.88`; rebuilt `sfx_tilt` and `sfx_tilt_warn`; split `batch_boilover_warn` onto a dedicated whistling copper-kettle pressure-valve alert (`sfx_boilover_warn`).
  - Replaced all temporary placeholder voice files with the unified Multiball Academy dual-host announcer bank (**Conservatory Titan `Enceladus-MA`** + **Arena Hype Master `Schedar-MA`**, 18 WAVs across 14 `voices` entries, processed through `../announcer_chain.py`, strictly in `audio.json -> voices`).
  - Recut `music_multiball.wav` (`152 BPM`, 12 exact bars / `18.95 s`) and `music_wizard_mode.wav` (`160 BPM`, 12 exact bars / `18.00 s`) to exact measured integer bars and calibrated all 3 music tracks to true **ITU-R BS.1770 K-weighted LUFS**.
  - Smooth lookahead envelope peak limiting (**0 flat-topped peaks**), `4.5–6.0 ms` cosine fades on every mixed layer, phone-speaker mono compatibility (**0 mono loss alerts**), equalized multi-take loudness spread (**0 uneven takes**), and centered flipper/launch WAVs so `audio.json` panning applies once without double-panning.
- **v3.15 Ball-Path Foley Expansion:**
  - Added 7 distinct Volcanic Candy Foundry Foley families (`16` new 48 kHz stereo WAVs) mastered directly from Molten Sugar Kingdom's raw foundry takes: `sfx_plunger_pull_tick` (3 takes), `sfx_plunger_strike` (2 takes), `sfx_funnel_catch` (3 takes), `sfx_cauldron_plunge` (2 takes), `sfx_ball_land` (3 takes), `sfx_ball_serve` (2 takes), and `sfx_subway_rumble` (1 take), all obeying `peak * gain <= 0.78`, `<= 1.5 dB` inter-take spread, zero flat peaks, and zero acoustic similarity collisions across sibling tables or shared menus.
- **v3.16 3-Tier Dynamic Flipper Velocity Layers & Faster-Table Thresholds (`gameplay_feel.json` v1.0):**
  - Added `12` new 48 kHz 16-bit stereo WAVs (`sfx_flip_left_soft/hard_01..02`, `sfx_flip_right_soft/hard_01..02`, `sfx_upper_flipper_soft/hard_01..02`) mastered strictly from Molten Sugar Kingdom's archived `gemini-omni-1.2-flash` foundry raw takes while keeping all 12 existing `mid` takes untouched; upgraded all three flipper events to 3-tier `pressStrength01` interpolation (`soft` `0.00`, `mid` `0.35`, `hard` `0.75`, `gain: 0.82`) and raised faster-table hard impact thresholds on `sfx_bumper_candy` (`880` u/s) and `sfx_lava_anvil_hit` (`860` u/s).

---

## 8. Validation & Rebuild
- **Audio verification:** 162 referenced audio takes across 43 SFX + 3 music loops + 5 continuous loop bindings + 14 voice callouts (`160` active WAV files, `38.0 MB < 40 MB`), zero clipping, zero flat peaks, zero late onsets, zero dull/pure-tone flags, zero mono fold-down issues, zero uneven takes, zero loud headroom alerts, and zero voice pitch outliers.
- **Cross-table uniqueness:** Zero hash or acoustic spectrogram similarity collisions across all tables and shared menus.
- **Rebuild command:** `python make_audio.py --raw-dir <path_to_raw_audio_takes> --announcer-dir <path_to_announcer_sets>`
