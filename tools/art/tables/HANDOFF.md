# Multiball Academy — Master Art, Layout, Audio & 120 Hz Show Choreography Handoff (`art/new-tables`)

## Status Overview
- **Branch:** `art/new-tables` (all deliverables strictly inside `tools/art/tables/` and `tools/art/interface/`; high-resolution source masters and 30 fps motion render sequences live outside git).
- **Shared Policies & Announcer Identity:**
  - **120 Hz Show Arbitration & LED Status Board Policy (`tools/art/interface/show_overlap_policy.json` v2.6):** Playfield scoring popups disabled (`playfieldPopupsEnabled: false`); 100% of scoring, callouts, awards, timers, and modes live on the high-contrast obsidian-glass LED Status Board (`>= 12:1` title, `>= 10:1` subtitle), synced verbatim across all 3 tables & `tools/art/interface/ui.json` v5.7; `giBaseline` `0.38/0.36/0.40/0.46/0.52/0.58/0.08/0.22`; physical surface-reflectance `surfW` GI tint rule; persistent `baselineStatusDisplay` & `baselineStatusPriority` between timed messages; actionable `stripBadge` (`<= 9` chars) + 50/50 2-phase portrait phone splits (`1.6–1.8 s`); `<= 2.0/s` large-area flash ceiling across every show and concurrent pair (`0 OVER 3/s`).
  - **Unified Global Voice Arbitration & Lifecycle Audio (`show_overlap_policy.json` v2.6 + `tools/art/tables/announcer_chain.py`):** Single `0..100` voice priority scale across all tables and menus (`100` tilt > `98` new_high_score > `97` rank_up > `94` game_over > `92` wizard > `90` super_jackpot > `88` extra_ball > `86` multiball_start > `85` jackpot > `82` rising/feature > `78` play_ball/skill_shot/save > `76` table_intro > `72` table_browse > `70` select_table > `68` title_welcome) using strict higher-priority interruption (`new.priority > current.priority`), staggered `onDrain` and `onNewGameStart` lifecycle audio sequencing, and dual-host personas (**Conservatory Titan** + **Arena Hype Master**; `0` lines outside approved pitch band across all tables and menus).
  - **Cross-Table Uniqueness:** Outer wall overlap `12%–24%`, inner wall overlap `3%–13%`, **`0`** shared plunger/rising parameters, **`0 / 0 / 0`** show similarity collisions, and **`0`** short-sound collisions across all three tables and Shared Menus.

---

## 1. Abyss Carnival (`tools/art/tables/abyss_carnival/`) — v6.6 Board & v9.3 Audio

### Summary & Verified Metrics
- **World & Structure:** `640 x 960` (`2:3`) Bioluminescent Deep-Sea Victorian Funfair (right-side plunger, `T-I-C-K` top lanes, `J-A-W` drop bank guarding the wide-open Anglerfish Maw ball lock, Sunken Ferris Wheel + diverter, Ticket Booth scoop, Hydro-Geyser VUK, Captive Prism Bio-Surge, center Rising Kraken Bell-Tower spire, upper-left combo flipper, raised translucent Abyss Drop & pink Tidal Coaster ramps + analytical C-infinity smooth twin-wire return rails, liquid-chrome steel pinball `export/ball.png`, pearl-free surrounds & backglass).
- **Layout, Real-Engine Physics & Path Verification:**
  - `check_ball.py` (real engine): **`come to rest with the post up: 2 of 588 | caught on a held flipper: abyss 1018 of 1269 (141/141 through 1.2 s), coaster 1104 of 1269 (138/141 through 1.2 s)`** (`post_reef_save` at `[299, 844]`, main flippers `restAngleDeg: 27 / 153`, `activeAngleDeg: -30.0 / 210.0`, `kickback_left` speed `1350.0`).
  - `check_board.py` (2,000 real-engine balls + 121 plunges): **`median 9.7 s random, 22.2 s simple | plunges lost untouched 5 of 121 | resting at the raised post 6 of 570`** (`0` permanent traps).
  - `check_layout.py`: **`No problems found`** (`LAUNCH`, `KICKBACK -> flip_left`, `GUARDED` clean).
  - `check_rails.py`: **`ok`** — `29/29` to `flip_left` (`roll_left_combo` fired once) & `29/29` to `flip_right` (`roll_right_inlane` fired once; `0` rattles).
  - `check_paths.py`: **`rail_abyss_return: 2 u, rail_coaster_return: 2 u, ramp_tidal_coaster: 6 u, ramp_abyss_drop: 20 u; smooth or not: 0; 0 drawn beside path; walls: 0`**.
  - `check_painting.py`: **`74/74` sockets (`0` missing, `0` off-center)** on `background.png`; `check_pair.py`: **`0 of 74` sockets differ**; `check_holes.py`: **`0 off`**.
  - `check_frames.py`: **`0 lines`** | `check_export.py`: **`0` `HIDDEN`, `0` `SIZE`** (only intentional transparent `spire_hidden`).
- **Lighting, Shows & Moments:**
  - `check_light_levels.py`: **`8.0:1` unlit -> `8.7:1` normal (`0.40`) -> `8.9:1` multiball (`0.52`) -> `9.6:1` full (`1.00`)**, steady `0.64–0.66` color.
  - `check_flash.py`: **`122 shows and pairs, 0 OVER three flashes a second`** (max `2.0/s`, `0.0` red).
  - `check_shows.py`: **`122 shows, 0 points`** | `check_moments.py`: **`122 shows, 98 moments, 0 lines {}`** (`5` pure-ASCII ALL-CAPS `howToPlay` pages, enlarged `32 u` shot arrows & `28 u` Ticket Booth arrow, policy v2.6 synced).
- **Audio Suite (`audio/`, v9.3):** **134 active 48 kHz 16-bit stereo WAVs (`35.3 MB < 40 MB`)** — beat-locked `135/150/163 BPM` Victorian brass & calliope loops, `4` seamless rolling loops, `107` multi-take SFX across `41` events, `20` unified dual-host announcer WAVs (`12` Titan `94–109 Hz`, `8` Hype `139–190 Hz`, unified `0..100` voice priorities); `check_voice.py` = **`0` outside range**, `check_sounds.py` = **`0` defects**.
- **Self-Check Notes:** `char_octopus_ringmaster` is driven by mode/jackpot state rather than a single one-shot track; `12` resonant bell/chime SFX carry natural harmonic peaks while clearing every defect threshold. All 12 device gameplay previews and 12 curated 30 fps motion clips were visually verified.

---

## 2. Molten Sugar Kingdom (`tools/art/tables/molten_sugar_kingdom/`) — v3.6 Board & v3.8 Audio

### Summary & Verified Metrics
- **World & Structure:** `720 x 960` (`3:4`) Stepped Hammered-Copper Volcanic Candy Foundry — **left-side plunger**, **zero slingshots**, **4 staggered asymmetric golden-crown flippers** (turquoise-mint `flip_left` popping cleanly over the orange lava river, amber `flip_mid_right` cross-fire, lower-left wing, main right), lower-right giant candy kicker + `F-U-D` Caramel Dam bank, octagonal King Caramel basalt island with 3 radial armor standups, upper-center **Octagonal Twin-Leaf Cast-Iron Blast Door & Hold-the-Anvil Temper Forge (`rising_lava_anvil`)**, vertical Boiler Heat thermometer spine, raised pink Licorice Spiral & amber Cauldron Jump ramps + slim caramel cross-wireform, molten-gold & ruby-orange title/backglass crest.
- **Original Ruleset:** 4-Batch Royal Recipe progression with **two clean multipliers** (`Overboil Heat 1X..4X` + `Anvil Temper 1X..5X`; `H-O-T` advances Foundry Yield Bonus `2X..12X` only), untimed **Hold-the-Anvil Temper Forge** (`hold: 0.0`, rises on Ready Batch / 100% Boiler, forges `+1X..5X` & `+500K` pot per hit until quenched by pour or drain), roaming 2-lane **Golem Shatter Multiball**, `15 s` ball save + `8 s` Caramel Dam from `F-U-D`, **Caldera Overflow**, and **Great Sugar Eruption / Candy Cataclysm** (`45 s` `40M` ramps, `120M–250M+` finale with separate `wizard_end` victory vs `wizard:failed` defeat).
- **Layout, Real-Engine Physics & Path Verification:**
  - `check_board.py` (2,000 real-engine balls + 121 plunges): **`stuck 0 of 2000 | median 8.6 s random, 23.9 s simple | plunges lost untouched 1 of 121 | resting at the raised post 6 of 570`** (`ramp_licorice_spiral` `68/68` `roll_right_funnel` & `63/68` `flip_right`; `ramp_cauldron_jump` `68/68` `flip_right` & `43/43` rollbacks `flip_mid_right`; `hole_overboil_vent` `58/63` `flip_mid_right`; `H/O/T` `43/63/85`; `51/121` plunges -> `flip_mid_right`; `kickback_caramel_left` speed `1350.0`).
  - `check_layout.py`: **`No problems found`** | `check_rails.py`: **`ok`** (`29/29 flip_right`).
  - `check_paths.py`: **`smooth or not: 0; 0 drawn beside path; 0 outer-wall stretches`**.
  - `check_painting.py`: **`77/77` sockets (`0` missing, `0` off-center)** on BOTH `background.png` AND `background_lit.png`; `check_pair.py`: **`0 of 77` sockets differ (`0.3%`)**; `check_holes.py`: **`0 off`**.
  - `check_frames.py`: **`0 lines`** | `check_export.py`: **`0` real problems** (only intentional transparent `anvil_hidden`).
- **Lighting, Shows & Moments:**
  - `check_light_levels.py`: **`7.6:1` unlit -> `9.0:1` normal (`0.40`) -> `9.5:1` multiball (`0.52`) -> `11.5:1` full (`1.00`)** — basalt stays crisp dark stone even under turquoise shows via `surfW` reflectance weighting, cool/crimson dim loss cues, live shot arrows protected (`DECO_NO_ARROWS`), exact LED takeover keys (`replacesScoreOnWidePanel`/`replacesScoreOnPortraitStrip`/`stripHoldSec`).
  - `check_flash.py`: **`82 shows and pairs, 0 OVER three flashes a second`** (max `2.0/s`, `0.0` red).
  - `check_shows.py`: **`82 shows, 0 points`** | `check_moments.py`: **`82 shows, 64 moments, 0 lines {}`** (`5` pure-ASCII ALL-CAPS device-neutral `howToPlay` pages, policy v2.6 synced).
- **Audio Suite (`audio/`, v3.8):** **130 active 48 kHz 16-bit stereo WAVs (`36.5 MB < 40 MB`)** — beat-locked `132/152/160 BPM` foundry brass & mallet loops, `3` rolling loops, `35` SFX families, `18` unique unified dual-host announcer WAVs (unified `0..100` voice priorities, crisp `"Tilt!"` `-12.81 LUFS`, `"Extra Ball!"` excluded from points-only Royal Reserve); `check_voice.py` = **`0`**, `check_sounds.py` = **`0` across all checks**.
- **Self-Check Notes:** Two short `wall_panel_chocolate_vault` segments sit intentionally flush behind the 4 `B-A-K-E` standups to seal the old notch (`0/2000` stuck). All previews and refreshed 30 fps motion clips were visually verified.

---

## 3. Voltage Fang Festival (`tools/art/tables/neon_monster_jam/`) — v4 Board & v4.1 Audio

### Summary & Verified Metrics
- **World & Structure:** `576 x 980` Floating 3D Brushed-Chrome & Gunmetal **Flying-V Electric-Guitar** Rooftop Kaiju Rock Concert (transparent RGBA exterior over midnight skyline surrounds, zero-text glowing amber vacuum-tube amp cutaway on lower-right, short inboard Amp-Cannon plunger chute, 3 pitch-black steel-collar mechanical saucer holes, upright wide-open Kaiju jaw vortex mouth, spinning vinyl turntable, drum-kit bumpers, twin 5-band graphic EQ drop banks, mid-left **One-Shot Rising Pyro Detonator**, X-crossover electric-blue Fretboard & crimson Crowd-Surf ramps + twin truss wireforms, 4-bandmate backglass featuring Rex Decibel, Fuzz the Bassist, Riff, and Sparks, asymmetric `+10.9°` angled rock marquee `title.png`).
- **Original Signature Ruleset — Build The Monster Band + One-Shot Pyro Detonator + Last-Ball Encore Chant:**
  - Ball opens on **Drums solo** (`music_stem_drums.wav`). Recruiting **Fuzz Bass**, **Electric Guitar**, and **Kaiju Vocals** dynamically unmutes sample-locked stems on the beat.
  - **Full Band Multiball** (`3` balls, `>= 1` Band Solo milestone), **Crowd Hype Duel** (`2`-ball `24 s` 50%-start tug-of-war), untimed **One-Shot Pyro Detonator** (`hold: 0.0`, charges passively `+300K`/shot while shielding center-left, 1 direct slam detonates full Pyro Bank + Add-A-Ball/10s Save and drops flush), 3-band **Volume Knob Soundcheck** skill shot, shuffled 5-perk **Backstage Rider** scoop, `4`-ball `45 s` **Headliner Encore Finale**, and once-per-game **Last-Ball Encore Chant** (`8 s` Encore Ball Save).
- **Layout, Real-Engine Physics & Path Verification:**
  - `check_board.py` (2,000 real-engine balls + 121 plunges): **`stuck 0 of 2000 | median 7.1 s random, 21.5 s simple | hopping under taps 0 of 80 | plunges lost untouched 1 of 121 | resting at the raised post 6 of 570`** (`post_encore_save [248.5, 886.0]` `0/570` flipper-tip traps, Soundboard Scoop / Stage VUK / Kaiju Mouth `63/63` safe feeds & `0` drains, `kickback_amp_left` `242/243` safe feeds & `0` drains, `ramp_crowd_surf` & `ramp_guitar_fretboard` `68/68` cross inlanes once -> flippers, `rising_pyro_riser` slimmed `r=13.5` keeping Crowd Surf open even while UP, every part directly hittable with lowest hit count `289/2000`).
  - `check_layout.py`: **`No problems found`** | `check_rails.py`: **`ok`** (`29/29` BOTH rails).
  - `check_paths.py`: **`0 ramps/rails to look at; 0 drawn beside path; walls: 0`** | `check_holes.py`: **`0 off; 0% bright lines`** (BOTH unlit & lit) | `check_painting.py`: **`63/63` sockets (`0` missing, `0` off-center)** on BOTH unlit & lit | `check_frames.py`: **`0 lines`**.
- **Lighting, Shows & Moments:**
  - `check_light_levels.py`: **`6.9:1` unlit -> `9.1:1` normal (`0.40`) -> `9.7:1` multiball (`0.52`) -> `11.6:1` full (`1.00`)**.
  - `check_flash.py`: **`104 shows and pairs, 0 OVER three flashes a second`** (max `1.5/s`, `0.0` red, ball-safe flasher cap `<= 68 u`, `0` gameplay shows hijacking `group:shot_arrows`).
  - `check_shows.py`: **`104 shows, 0 points`** | `check_moments.py`: **`104 shows, 64 moments, 0 lines {}`** (`5` pure-ASCII ALL-CAPS `howToPlay` pages, exact engine LED takeover keys, policy v2.6 synced).
- **Audio Suite (`audio/`, v4.1 Build-The-Monster-Band Synced Multi-Stem):** **154 active 48 kHz 16-bit WAVs (`32.87 MB < 40 MB`)** — **4 sample-locked MONO stems** (`music_stem_drums/bass/guitar/lead.wav`, `622,703` samples / `8` bars @ `148.0 BPM`, `0.0000` seam, `-3.19 dBFS` summed headroom) + beat-locked `155 BPM` multiball & `172 BPM` Encore Finale + `sfx_crowd_encore_chant_01..02.wav` + `31` rule-synced dual-host announcer WAVs (`"Amp Strobe Live!"`, `"Crowd Hype Duel!"`, `"Drum Solo!"`, `"Vocals Join!"`, `"Vocal Solo!"`, `"Pyro Curtain!"`, `"Headliner Finale!"`, `"Encore Reserve!"`, loud `"Tilt!"` `-12.7 LUFS`, unified `0..100` voice priorities); `check_voice.py` = **`0`**, `check_sounds.py` = **`0` across all 18 checks**.
- **Self-Check Notes:** The 4 `music_stem_*.wav` tracks are intentionally 1-channel mono per the engine's multi-stem memory budget; full detail in `tools/art/tables/neon_monster_jam/HANDOFF_NEON.md`.

---

## 4. Shared Menus & Flight Academy HUD (`tools/art/interface/`) — v5.7 UI & v3.5 Audio

- **Unified Main Carousel, Modular N-Table Scaling & Static Launch Screen (`ui.json` v5.7, `menu_builder.py`, `menu_motion.py`):**
  - Unified colorful Grand Neon Arcade Conservatory Main Page (`title`, with `table_select` preserved as an alias) placing the interactive Table Carousel right on the first screen with solid dimmed flanking neighbor cards, `<`/`>` chevrons beside the hero card, direct 120 Hz touch swipe/drag (`carouselGesture`), centered `PLAY` / `CONTINUE` + `NEW GAME` CTA, high-contrast best-score backing, and bottom utility dock.
  - Fully modular scaling for `N = 1, 2, 4, 5, 8, 12+` tables (`N=1` single card, `N=2` non-wrapping 1-neighbor peek + 2 dots, `N=3..7` cyclic wrap + `N` dots, `N>=8` cyclic wrap + sculpted `"3 / 12"` counter pill; High Scores & How To Play hide tabs at `N=1`, use equal-width tabs for `N=2..4`, and switch to a horizontally scrollable pill strip with edge fades + chevrons for `N>=5`).
  - Static iOS Launch Screen artwork (`export/launch_screen_portrait.png` for iPhone, `export/launch_screen_landscape.png` for iPad, `export/launch_screen_crest.png` over `#070B1E`) and gap-free `launchToFirstBallFlow` from app tap through `tableLoadingTransition` and first-run `touch_guide` to `ball_serve`.
  - Complete Flight Academy `flightAcademyMissionShortForms` (all 9 sorties + 17 `Courses.hpp` goals `>= 10.59 pt` caps beside score with `clockAlwaysVisible: true`), floating single-row bottom portrait dock (`0.00 sq pt` overlap, full playfield width + larger upright iPad flippers clear of 32 pt corners), full-half Touch Guide frames, pure-ASCII bracketed Mac keycaps, and unified `NUDGE` wording; full detail in `tools/art/interface/HANDOFF.md`.
- **Audio Suite (`audio/`, v3.5):** **65 active 48 kHz 16-bit stereo WAVs (`21.7 MB`)** — beat-locked `110/120 BPM` conservatory loops, `24` UI SFX families, `11` dual-host announcer WAVs synced to the unified `0..100` voice priority scale; `check_voice.py` = **`0`**, `check_sounds.py` = **`0` across all checks**.

---

## 5. Rebuild Commands
```bash
# Tables (pass external masters dir via --masters-dir)
python tools/art/tables/abyss_carnival/make_layout_guide.py
python tools/art/tables/abyss_carnival/build_shows.py
python tools/art/tables/abyss_carnival/build_export.py --masters <masters-dir>
python tools/art/tables/abyss_carnival/build_gameplay_previews.py
python tools/art/tables/abyss_carnival/make_audio.py --raw-dir <raw-dir> --announcer-dir <announcer-dir>

python tools/art/tables/molten_sugar_kingdom/make_layout_guide.py
python tools/art/tables/molten_sugar_kingdom/build_export.py --masters-dir <masters-dir>
python tools/art/tables/molten_sugar_kingdom/build_gameplay_previews.py --masters-dir <masters-dir>
python tools/art/tables/molten_sugar_kingdom/make_audio.py --raw-dir <raw-dir> --announcer-dir <announcer-dir>

python tools/art/tables/neon_monster_jam/make_layout_guide.py
python tools/art/tables/neon_monster_jam/build_export.py --masters-dir <masters-dir>
python tools/art/tables/neon_monster_jam/build_ui_neon.py --masters-dir <masters-dir>
python tools/art/tables/neon_monster_jam/make_audio.py --raw-dir <raw-dir> --announcer-dir <announcer-dir>

# Shared Menus & Flight Academy HUD
python tools/art/interface/build_interface.py --masters-dir <masters-dir>
python tools/art/interface/menu_builder.py --masters-dir <masters-dir>
python tools/art/interface/make_menu_audio.py --raw-dir <raw-dir> --announcer-dir <announcer-dir>

# Shared 30 FPS Show Renderer (writes outside git to --out-root)
python tools/art/tables/render_shows.py --table tools/art/tables/abyss_carnival --out-root <motion-dir> --fps 30
python tools/art/tables/render_shows.py --table tools/art/tables/molten_sugar_kingdom --out-root <motion-dir> --fps 30
python tools/art/tables/render_shows.py --table tools/art/tables/neon_monster_jam --out-root <motion-dir> --fps 30
```
