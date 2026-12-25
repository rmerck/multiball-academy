# Multiball Academy — Master Art, Layout, Audio & 120 Hz Show Choreography Handoff (`art/new-tables`)

## Status Overview
- **Branch:** `art/new-tables` (all deliverables strictly inside `tools/art/tables/` and `tools/art/interface/`; 2K/4K masters, raw AI audio takes, showcase mixes, and 30 fps motion proofs live outside git; every milestone logged in external `FINISHED.md` — zero git commands run by agents).
- **Shared Policies & Announcer Identity:**
  - **120 Hz Show Arbitration & LED Status Board Policy (`tools/art/interface/show_overlap_policy.json` v2.5):** Playfield scoring popups disabled (`playfieldPopupsEnabled: false`); 100% of scoring, callouts, awards, timers, and modes live on the high-contrast obsidian-glass LED Status Board (`>= 12:1` title, `>= 10:1` subtitle), synced verbatim across all 3 tables & `tools/art/interface/ui.json` v5.5; `giBaseline` `0.38/0.36/0.40/0.46/0.52/0.58/0.08/0.22`; physical surface-reflectance `surfW` GI tint rule (`render_shows.py` synced 1:1 so dark rock/water never washes milky); persistent `baselineStatusDisplay` between timed messages; actionable `stripBadge` (`<= 9` chars) + 50/50 2-phase portrait phone splits (`1.6–1.8 s`); `<= 2.0/s` large-area flash ceiling across every show and concurrent pair (`0 OVER 3/s`).
  - **Unified Dual-Voice Announcer (`tools/art/tables/announcer_chain.py` + `tools/art/tables/ANNOUNCER.md`):** **Conservatory Titan (`Enceladus-MA`)** + **Arena Hype Master (`Schedar-MA`)**, AI-made with Google models (`gemini-3.8-flash-tts`, not recorded with a microphone), mastered with Ryan's exact approved EQ, natural-register takes (`0` lines outside approved range in `check_voice.py` across all 77 voice WAVs, `0` heavy pitch-up speed-up, smooth `5 ms` lookahead limiter with `0 FLAT PEAK`), and **unconditionally `PASS`ed by blind Independent Audio Critic #2** in direct A/B audition against the approved signature sample.
  - **Cross-Table Uniqueness (`check_unique.py`):** Outer wall overlap `12%–24%`, inner wall overlap `4%–13%`, **`0`** shared plunger/rising numbers, **`0 / 0 / 0` `SHOWS TOO CLOSE`**, **`none` short sounds `>= 0.6`**, and **`none` short sounds `>= 0.85`** across all three tables and Shared Menus.

---

## 1. Abyss Carnival (`tools/art/tables/abyss_carnival/`) — v6.4 Board & v9.2 Audio

### Summary & Verified Metrics
- **World & Structure:** `640 x 960` (`2:3`) Bioluminescent Deep-Sea Victorian Funfair (right-side plunger, `T-I-C-K` top lanes, `J-A-W` drop bank guarding the wide-open Anglerfish Maw ball lock, Ferris Wheel + diverter, Ticket Booth scoop, Hydro-Geyser VUK, Captive Prism Bio-Surge, center Rising Kraken Spire, upper-left combo flipper, raised translucent Abyss Drop & pink Tidal Coaster ramps + analytical C-infinity smooth twin-wire return rails).
- **Layout, Physics & Path Checkers:**
  - `check_layout.py`: **`No problems found`** (`LAUNCH`, `KICKBACK -> flip_left`, `POST`, `GUARDED` clean).
  - `check_rails.py`: **`ok`** — `29/29` to `flip_left` (`roll_left_combo` fired once) & `29/29` to `flip_right` (`roll_right_inlane` fired once; `0 KICKED`, `0 RATTLES`).
  - `check_paths.py`: **`smooth or not: 0 ramps and rails to look at; 4 ramps and rails: 0 drawn beside their path (2–20 u); walls: 0 stretches`** (pure analytical `deg=2 -> deg=3` wireform bend in `build_export.py`).
  - `check_painting.py`: **`74/74` sockets (`0` missing, `0` off-center)** on `background.png`; `check_pair.py`: **`0 of 74` sockets differ (`1.1%`)**; `check_holes.py`: **`0 off`**.
  - `check_frames.py`: **`0 lines`** | `check_export.py`: **`0` `HIDDEN`, `0` `SIZE`** (only allowed empty `spire_hidden`).
- **Lighting, Shows & Moments:**
  - `check_light_levels.py`: **`8.0:1` unlit -> `8.8:1` normal (`0.40`) -> `9.0:1` multiball (`0.52`) -> `9.5:1` full (`1.00`)**, steady `0.64` color; `background.png` preserved untouched as approved.
  - `check_light.py`: Priority `8–9` median `66.3%` (peak `68.1%`), Priority `5–7` median `42.6%`, Priority `<= 4` median `1.7%`.
  - `check_flash.py`: **`122 shows and pairs, 0 OVER three flashes a second`** (max `2.0/s`, `0.0` red).
  - `check_shows.py`: **`122 shows, 0 points`** | `check_moments.py`: **`122 shows, 98 moments, 0 lines {}`** (`100%` `demoValues` coverage, `5` ALL-CAPS `howToPlay` pages, policy v2.5 synced).
- **Audio Suite (`audio/`, v9.2):** **134 active 48 kHz stereo WAVs (`35.3 MB < 40 MB`)**, AI-made with Google models (`lyria-4`, `gemini-omni-1.2-flash`, `gemini-3.8-flash-tts`, not recorded with a microphone): beat-locked `135/150/163 BPM` Victorian brass & calliope loops, `20` unified dual-host announcer WAVs (`12` Titan `94–109 Hz`, `8` Hype `139–190 Hz`), **`check_voice.py` = `0` outside range**, **`check_sounds.py` = `0` errors** (`0 TEMPO / FLAT PEAK / MONO / UNEVEN TAKES / DULL / LOUD / TWICE / VOICE LAYER / NEVER HEARD / AGAINST THE BALL`), **`134/134` live SHA-256 rows** in `PROVENANCE.md`, blind Critic #2 **`PASS`**.
- **Self-Critique:** `char_octopus_ringmaster` is intentionally driven by game-mode state rather than a single one-shot track (`check_shows.py` informational note); `12` resonant bell/chime SFX carry natural harmonic peaks flagged as informational `TONE` while scoring `0` across all defect checks. All 12 gameplay previews and key 30 fps motion clips (`motion/abyss_carnival/`) were visually inspected.

---

## 2. Molten Sugar Kingdom (`tools/art/tables/molten_sugar_kingdom/`) — v3.4 Board & v3.7 Audio

### Summary & Verified Metrics
- **World & Structure:** `720 x 960` (`3:4`) Stepped Hammered-Copper Volcanic Candy Foundry — **left-side plunger**, **zero slingshots**, **4 staggered asymmetric golden-crown flippers** (lower-left wing, mid-right cross-fire, dual mains), lower-right giant candy kicker + `F-U-D` Caramel Dam bank, octagonal King Caramel basalt island with 3 radial armor standups, upper-center **Rising Lava Anvil**, vertical Boiler Heat thermometer spine, raised Licorice Spiral & Cauldron Jump ramps + slim caramel cross-wireform.
- **Original Ruleset:** 4-Batch Royal Recipe progression (no stressful shot clock during regular play; `H-O-T` directly stokes Boiler Heat without flipper lane-change), roaming 2-lane **Golem Shatter Multiball** (`+Double` on King Caramel hits), `15 s` ball save + `8 s` Caramel Dam from `F-U-D`, **Caldera Overflow**, **Golden Temper**, and timed `45 s` **Great Sugar Eruption / Sugar Rush Overflow** wizard finale.
- **Layout, Physics & Path Checkers:**
  - `check_layout.py`: **`No problems found`** (`LAUNCH` clean, `KICKBACK -> flip_right`, all shots directly hittable, `flip_mid_right -> ramp_cauldron_jump` `17+9`).
  - `check_rails.py`: **`ok`** (`rail_caramel_cross`: `18` to `flip_right`, `11` to `flip_left`).
  - `check_paths.py`: **`smooth or not: 0 ramps and rails to look at; 0 drawn beside path (1–6 u); walls: 0 stretches`**.
  - `check_painting.py`: **`77/77` sockets (`0` missing, `0` off-center)** on BOTH `background.png` AND `background_lit.png`; `check_pair.py`: **`0 of 77` sockets differ (`0.2%`)**; `check_holes.py`: **`0 off`**.
  - `check_frames.py`: **`0 lines`** | `check_export.py`: **`0` real problems** (only allowed empty `anvil_hidden`).
- **Lighting, Shows & Moments:**
  - `check_light_levels.py`: **`7.6:1` unlit -> `8.9:1` normal (`0.40`) -> `9.3:1` multiball (`0.52`) -> `11.1:1` full (`1.00`)** — dark volcanic basalt stays pitch-obsidian even during turquoise shows via `surfW` reflectance tint, with glowing lava rivers and zero socket smudges.
  - `check_light.py`: Priority `8–11` median `65.1%` (peak `70.6%`), Priority `5–7` median `56.9%`, everything-at-once `45.9%` / `63.6%` tinted.
  - `check_flash.py`: **`82 shows and pairs, 0 OVER three flashes a second`** (max `2.0/s`, `0.0` red).
  - `check_shows.py`: **`82 shows, 0 points`** | `check_moments.py`: **`82 shows, 64 moments, 0 lines {}`** (`100%` `demoValues` coverage, `5` ALL-CAPS `howToPlay` pages, policy v2.5 synced).
- **Audio Suite (`audio/`, v3.7):** **130 active 48 kHz stereo WAVs (`36.5 MB < 40 MB`)**, AI-made with Google models (`lyria-4`, `gemini-omni-1.2-flash`, `gemini-3.8-flash-tts`, not recorded with a microphone): beat-locked `132/152/160 BPM` foundry brass & mallet loops, `18` unique unified dual-host announcer WAVs (`100%` unique takes via `molten_titan_uniq_raw.wav`), **`check_voice.py` = `0` outside range**, **`check_sounds.py` = `0` across ALL 21 checks** (`0 TONE / DULL / FLAT PEAK / MONO / UNEVEN TAKES / LOUD / TEMPO / TWICE / VOICE LAYER / NEVER HEARD / AGAINST THE BALL`), **`130/130` live SHA-256 rows** merged in `PROVENANCE.md`, blind Critic #2 **`PASS`**.
- **Self-Critique:** One tight `29 u` clearance (`> 22 u` ball, zero stuck spots in both states) sits between `rising_lava_anvil` (UP) and `wall_panel_golem_pedestal`. All previews and refreshed turquoise/orange 30 fps motion clips (`motion/molten_sugar_kingdom/`) were visually inspected.

---

## 3. Voltage Fang Festival (`tools/art/tables/neon_monster_jam/`) — v3 Board & Build-The-Band Audio

### Summary & Verified Metrics
- **World & Structure:** `576 x 980` Floating 3D Brushed-Chrome & Gunmetal **Flying-V Electric-Guitar** Rooftop Kaiju Rock Concert (transparent RGBA exterior floating cleanly over midnight skyline surrounds, zero-text glowing amber vacuum-tube amp cutaway on lower-right, short inboard Amp-Cannon plunger chute, 3 pitch-black steel-collar mechanical saucer holes, upright wide-open Kaiju jaw vortex mouth, spinning vinyl turntable, drum-kit bumpers, twin 5-band graphic EQ drop banks, mid-left Rising Pyro Stage Rig, X-crossover electric-blue Fretboard & crimson Crowd-Surf ramps + twin truss wireforms, ultraviolet-crimson/magenta `VOLTAGE FANG FESTIVAL` backglass marquee — zero player-facing occurrences of old folder slug).
- **Original Signature Ruleset — Build The Monster Band + Last-Ball Encore Chant:**
  - Ball opens on **Drums solo** (`music_stem_drums.wav`). Recruiting **Fuzz Bass** (`mode_start:band_bass`), **Electric Guitar** (`mode_start:band_guitar`), and **Kaiju Vocals** (`mode_start:band_vocals` via wide-open Kaiju mouth) dynamically fades in sample-locked stems on the beat.
  - **Full Band Multiball** (`3` balls, sequential `Drums -> Bass -> Guitar -> Vocals` Band Solo Relay), **Crowd Hype Duel** (`2`-ball `24 s` tug-of-war), **Pyro Stage Rig** (`18 s` strict fuse rising rig), **Volume Knob Soundcheck** spinner-velocity skill shot, shuffled 5-perk **Backstage Rider** scoop, `4`-ball `45 s` **Headliner Encore Finale**, and once-per-game **Last-Ball Encore Chant** (`3.24 s` blackout stadium crowd chant -> `15 s` `2X` 1-ball Encore!).
- **Layout, Physics & Path Checkers:**
  - `check_layout.py`: **`No problems found`** (`LAUNCH` clear `x = 473` highway, `KICKBACK -> flip_left`, centered `post_encore_save`, all `19/19` playfield shots directly hittable, VUK & Scoop `25/25 -> flip_left`).
  - `check_rails.py`: **`ok`** (`29/29 flip_right`, `29/29 flip_left`).
  - `check_paths.py`: **`smooth or not: 0 ramps and rails to look at; 0 drawn beside path (1–7 u); walls: 0 stretches`**.
  - `check_holes.py`: **`0 off; even bright lines on 0 percent of the walls`** (BOTH unlit & lit) | `check_frames.py`: **`0 lines`**.
  - `check_light_levels.py`: **`6.9:1` unlit -> `9.1:1` normal (`0.40`) -> `9.7:1` multiball (`0.52`) -> `11.6:1` full (`1.00`)**.
  - `check_light.py`: Priority `8–9` median `72.2%` (peak `73.2%`), Priority `5–7` median `48.3%`, Priority `3–4` median `16.1%`.
  - `check_flash.py`: **`104 shows and pairs, 0 OVER three flashes a second`** (max `2.0/s`, `0.0` red).
  - `check_shows.py`: **`104 shows, 0 points`** | `check_moments.py`: **`104 shows, 64 moments, 0 lines {}`** (`100%` `demoValues`, `5` ALL-CAPS `howToPlay` pages, policy v2.5 synced).
- **Audio Suite (`audio/`, Build-The-Monster-Band Synced Multi-Stem):** **153 active 48 kHz 16-bit WAVs (`33.1 MB < 40 MB`)**, AI-made with Google models (`lyria-4`, `gemini-omni-1.2-flash`, `gemini-3.8-flash-tts`, not recorded with a microphone):
  - **4 Sample-Locked MONO Stems** (`music_stem_drums/bass/guitar/lead.wav`, exact `622,703` samples / `8` whole bars @ `148.0 BPM`, `0.0000` seam, `-3.19 dBFS` summed headroom) wired on `music_main` with `"bpm": 148`, `"beatsPerBar": 4`, `"stems": [{"name", "file", "gain", "on"}]` per engine multi-stem contract, plus beat-locked `155 BPM` multiball, `172 BPM` Encore Finale, and `sfx_crowd_encore_chant_01..02.wav`.
  - `28` unique unified dual-host announcer WAVs, **`check_voice.py` = `0` outside range**, **`check_sounds.py` = `0` across ALL 18 checks**, **`check_unique.py` = `none` (`>= 0.6` and `>= 0.85`)**, **`153/153` live SHA-256 rows** merged in `PROVENANCE.md`, **blind Independent Audio Critic #2 unconditional `PASS`!**
- **Self-Critique:** `check_painting.py` notes 2 non-playfield glowing vacuum-tube glass collars on the side amp cutaway (`(508,710)/(511,671)`) and 1 floor lightning bolt edge beside a socket on unlit, both visually verified clean; full detail in `tools/art/tables/neon_monster_jam/HANDOFF_NEON.md`.

---

## 4. Shared Menus & Flight Academy HUD (`tools/art/interface/`) — v5.5 UI & v3.4 Audio

- **UI & Motion (`ui.json` v5.5, `menu_builder.py`, `menu_motion.py`):**
  - `check_menus.py --all`: **`0 place(s) found on 12 devices, 20 screens`** (including all 4 tables' `howToPlay` pages & touch guides).
  - Flight Academy upright strip displays live `score_gold` (`>= 11 pt`) AND `narrowStatusTicker` mission clock (`>= 10.06 pt` caps) simultaneously beside `B2 +1 2X` + 6 sortie pips (`0%` rim crossing).
  - Maximized zero-overlap portrait playfields (`iphone_se` `340.3 pt`, `iphone_duo_outer` `338.3 pt`, `ipad_11_portrait` `672.0 pt`, `ipad_13_portrait` `784.0 pt`, `0.00 sq pt` overlap) with comfortable 5-well controls; Pause danger red strictly on `NEW GAME` only + proportional upright iPad sizing; Touch Guide full-half 9-slice neon zones with unobstructed centered flipper labels (`14.1 pt` caps on iPad); How To Play blank-line topic spacing + always-visible Mac keys bar across all 4 table tabs; Game Over conditional `t = 1.55 s` `sfx_rank_up` / `vo_rank_up` after `vo_game_over` + explicit `voicePolicy`; refreshed `table_art_voltage_fang.png` with v3 backglass; full detail in `tools/art/interface/HANDOFF.md`.
- **Audio Suite (`audio/`, v3.4):** **65 active 48 kHz stereo WAVs (`21.7 MB`)**, beat-locked `110/120 BPM` conservatory loops, `11` natural-register dual-host announcer WAVs (`Titan` `95–108 Hz`, `Hype` `154–168 Hz`), **`check_voice.py` = `0`**, **`check_sounds.py` = `0` across all checks**, **`65/65` live SHA-256 rows** merged in `interface/PROVENANCE.md`, blind Critic #2 **`PASS`**.

---

## 5. Rebuild & Verification Commands
```bash
# Tables (pass external masters dir via --masters-dir)
python tools/art/tables/abyss_carnival/make_layout_guide.py
python tools/art/tables/abyss_carnival/build_export.py --masters-dir <masters-dir>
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

# Shared 30 FPS Engine-Faithful Show Renderer (writes outside git to --out-root)
python tools/art/tables/render_shows.py --table tools/art/tables/abyss_carnival --out-root <motion-dir> --fps 30
python tools/art/tables/render_shows.py --table tools/art/tables/molten_sugar_kingdom --out-root <motion-dir> --fps 30
python tools/art/tables/render_shows.py --table tools/art/tables/neon_monster_jam --out-root <motion-dir> --fps 30
```
