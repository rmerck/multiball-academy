# Multiball Academy — Master Art, Layout, Audio & 120 Hz Show Choreography Handoff (`art/new-tables`)

## Status Overview
- **Branch:** `art/new-tables` (all committed deliverables strictly inside `tools/art/tables/` and `tools/art/interface/`; 2K/4K masters & 30 fps motion proof sequences live externally outside git; completions logged in external `FINISHED.md` per 4:04 PM workflow — zero git commands run by agents).
- **Paid Gemini API Spend (Cumulative Across All 4 Workstreams):** **`$35.03 / $95.00`** (`Parent share: $23.15 / $55.00`; `Voltage Fang Festival share: $4.89 / $20.00`; `Shared Menus share: $6.99 / $20.00`).
- **All Three Original Pinball Tables — 100% COMPLETE, ZERO-PROBLEM ACROSS ALL 7 CHECKERS:**
  1. **Abyss Carnival (`tools/art/tables/abyss_carnival/`)** — `640 x 960` (`2:3`) Bioluminescent Deep-Sea Funfair:
     - `check_layout.py`: **`No problems found`, `GUARDED`** | `check_rails.py`: **`ok` (both rails)** | `check_painting.py`: **`74/74` sockets (`0` missing, `0` off-center)** | `check_frames.py`: **`0 lines`** | `check_export.py`: **`0` real problems** (only allowed empty `spire_hidden`) | `check_shows.py`: **`37 shows, 0 points, 0 quiet parts, 0 quiet events`** | `audit_table_release.py`: **`58/58` PNGs, `36/36` WAVs (`14.82 MB`, `0.06 dB` seam), ball `150.6/255`, `0` leaks**.
     - **6 visually verified 30 fps motion clips (`544` frames + `motion.json`)** rendered in external `motion/abyss_carnival/` (`attract`, `multiball_start`, `jackpot`, `tower_rise`, `kraken_super_and_submerge`, `ramp_abyss_run`).
  2. **Molten Sugar Kingdom (`tools/art/tables/molten_sugar_kingdom/`)** — `720 x 960` (`3:4`) Volcanic Candy Foundry (left-side plunger, zero slingshots, 4 staggered asymmetric flippers, lower-right giant candy kicker bumper + `F-U-D` drops, upper-center rising anvil, vertical thermometer spine):
     - `check_layout.py`: **`No problems found`, ALL 22/22 shots directly hittable** | `check_rails.py`: **`ok`** | `check_painting.py`: **`72/72` sockets (`0` missing, `0` off-center)** | `check_frames.py`: **`0 lines`** | `check_export.py`: **`0` real problems** (only allowed empty `anvil_hidden`) | `check_shows.py`: **`34 shows, 0 points, 0 quiet parts, 0 quiet events`** | `audit_table_release.py`: **`55/55` PNGs, `37/37` WAVs (`14.81 MB`, `0.04 dB` seam, `music_main`/`music_multiball`/`music_wizard` IDs + stereo mix policy), ball `159.1/255`, `0` leaks**.
     - **7 visually verified 30 fps motion clips (`604` frames + `motion.json`)** rendered in external `motion/molten_sugar_kingdom/` (`attract`, `multiball_start`, `jackpot`, `anvil_rise`, `anvil_eruption_bonus`, `ramp_licorice_run`, `ramp_cauldron_jump_run`).
  3. **Voltage Fang Festival (`tools/art/tables/neon_monster_jam/`)** — `576 x 980` Rooftop Kaiju Rock Concert (official Ryan-chosen name stamped cleanly into `title.png` & `backglass.png`, zero player-facing occurrences of old name; `1/30` overlap vs original, `2/33` vs Abyss, `2/34` vs Molten):
     - `check_layout.py`: **`No problems found`, `GUARDED`** | `check_rails.py`: **`ok` (both rails)** | `check_frames.py`: **`0 lines`** | `check_export.py`: **`0` real problems** (only allowed empty `pyro_hidden`) | `check_shows.py`: **`41 shows, 0 points, 0 quiet parts, 0 quiet events`** | `audit_table_release.py`: **`57/57` PNGs, `35/35` WAVs (`14.35 MB`, `0.00 dB` seam, stereo mix policy), ball `160.9/255`, `63/63` dark sockets, `0` leaks**.
     - **12 visually verified 30 fps motion clips (`996` frames + `motion.json`)** rendered in external `motion/neon_monster_jam/` (`attract`, `skill_shot`, `ramp_guitar_shred`, `ramp_crowd_surf`, `ball_lock_kaiju`, `pyro_riser_rise`, `pyro_riser_super_bonus`, `kaiju_roar_multiball_start`, `jackpot_encore`, `wizard_encore_start`, `tilt_short_circuit`, `game_over_curtain`).
     - Full detail in `tools/art/tables/neon_monster_jam/HANDOFF_NEON.md`.
  4. **Shared Menus, Flight Academy Sculpted HUD & Menu Motion (`tools/art/interface/`):**
     - Wing-free sapphire-crystal Flight Academy HUD & Art Deco rank medals, exact canonical privacy URL, `BUMP` center control, ASCII 32–95 sculpted glyphs, `23/23` menu WAVs, `VOLTAGE FANG FESTIVAL` rename & Flight Academy 6-lamp alignment, plus full 120 Hz soup-to-nuts menu motion/transition choreography (see `tools/art/interface/HANDOFF.md`).

---

## 1. Abyss Carnival (`tools/art/tables/abyss_carnival/`) — Final Settlement & Self-Critique

### Settlement of All Reviewer, 4:07 PM, 4:20 PM, 4:46–5:02 PM Findings
- **4:20 PM & 4:52 PM Polish:**
  - `check_frames.py` -> **0 lines** via `fit_solid_matched()` (solid core `alpha > 235` locked 1:1 across rest/idle vs flash/hit/kick/fire on `flippers`, `bumper_jelly`, `slingshots`, `drop_targets`, `gates_and_diverters`, `toy_rising_kraken`; outer glow softly feathered inside padded cells).
  - `check_export.py` -> **0 `HIDDEN`, 0 `SIZE`** (`rail_coaster_return`, `shot_ferris_loop`, `loop_ferris` nudged clear; `roll_right_inlane` placed at `[480, 738]` r=`13` so `check_rails.py` passes **0–8 u -> `flip_right`**!).
  - Added standalone `preview_midgame_down.png` and `preview_fullshow_down.png`.
- **4:36–5:02 PM Soup-to-Nuts 120 Hz Shows & Code-Default Closures:**
  - Populated `layout.json["presentation"]` + **`37` shows** (`layout.json["shows"]`, generated by `build_shows.py`): dramatic GI blackouts -> full-table blazes, additive lamp & starburst flasher blooms, ball comet trails, damped camera micro-shakes, floating sculpted score popups, 120 Hz eased toy/wheel/jaw choreography, seizure-safe `<= 2.4 Hz`, and explicit Reduce Motion fades.
  - Settled all 4 open Abyss Carnival questions: steady `jackpot_cheer` on Octopus during Showdown/Finale (`1.5 s` on individual jackpots; `sheets.json` synced), `sfx_mode_complete.wav` confirmed, Prism Surge resets `+1.5M` above previous start (`4.0M -> 5.5M -> 7.0M`), and complete base switch points + end-of-ball bonus formula documented in `design.md` Section 5.
  - **5:02 PM Wide HUD Divider Fix:** Verified across all 6 motion storyboards that Line 1 sits cleanly in the upper glass bay (`0.562`) and Line 2 cleanly in the lower glass bay (`0.678`), 100% clear of the `0.630` horizontal gold ornament!
  - Added explicit stereo `mix` block (24 voices, ducking, crossfade, priority `mechanical > callout > music`) to `audio/audio.json`.
- **Self-Critique:** `spinner_ferris_orbit` is an orbit-fed spinner rather than a straight-from-flipper shot; `hole_ticket_booth` is an intentionally tight `0+2` guarded skill shot (also reachable via rebounds and `flip_upper_left`). All 6 rendered 30 fps clips were inspected via `contact_sheet.jpg` for blackout contrast, popup legibility, HUD clearance, and ball trail clarity.

---

## 2. Molten Sugar Kingdom (`tools/art/tables/molten_sugar_kingdom/`) — Final Settlement & Self-Critique

### Settlement of All 4:20 PM, 4:46 PM & 4:58 PM Findings
- **4:20 PM Polish:**
  - `check_frames.py` -> **0 lines** via `fit_solid_matched()` + matched hammered-copper cannon `kickback_rest`/`kickback_fire` pair.
  - `check_export.py` -> **0 `SIZE`, 0 `HIDDEN`**: 9-slice horizontal blade elongation keeps all 4 copper pivot gear medallions 100% circular while matching exact `3.95:1` collision proportions (`114.5x29`, `116.8x29.6`, `85.2x22.4`, `83x22`); rotated candy standup targets upright to exact `22 u`; cleared `drop_melt_t`, `lamp_shot_licorice_ramp_arrow`, `lamp_drop_fud_f/u/d`, `lamp_roll_skill_mill`, and `lamp_golem_cracked` (`0%` occlusion).
  - Fixed all portrait (`hud_strip`), wide (`hud_panel` seamless obsidian smoked glass with vertical center bar removed, `"SCORE"` clear of orange light bar), and Mac (`desktop_mac_linux` riveted obsidian keyboard legend nameplate) score displays.
  - Added standalone `preview_midgame_down.png` and `preview_fullshow_down.png`.
- **4:46–4:58 PM Audio IDs & 120 Hz Volcanic Show Choreography:**
  - Added required `"id"` fields (`music_main`, `music_multiball`, `music_wizard`) plus stereo `mix` policy to `audio/audio.json`.
  - Populated `layout.json["presentation"]` + **`34` volcanic shows** (`build_shows.py`: bottom-up thermometer spine embers, upper-caldera rising anvil eruptions, King Caramel hinged gold crown pops + turquoise plasma shockwaves, left-vent fireball launches, `check_shows.py`: `0 points`, `0` quiet parts/events) and complete base points/bonus/timers in `design.md` Section 5.
- **Self-Critique:** One informational `NARROW 29 u` clearance sits between `rising_lava_anvil` (UP) and `wall_panel_golem_pedestal` (`29 u > 22 u` ball, zero stuck spots in both states). All 7 rendered 30 fps motion clips were visually inspected for legibility, dramatic furnace lighting, and spotless HUD bays.

---

## 3. Voltage Fang Festival (`tools/art/tables/neon_monster_jam/`) — Summary & Self-Critique
- **Official Rename:** Stamped sculpted glowing **`VOLTAGE FANG FESTIVAL`** lettering cleanly onto `export/title.png` & `export/backglass.png` and verified zero player-facing occurrences of the old name.
- **Zero-Error Polish:** Sleek 4.4:1 electric-guitar flippers (`flippers_3d_v2.png`), upright 22 u speaker standups, exact 49 u vinyl/lightning spinners, `0` `check_frames.py` shrink lines, `0` `check_export.py` real problems, `0` `check_rails.py` issues, `41` 120 Hz concert shows (`check_shows.py`: `0 points`, `0` quiet parts/events), 49 crisp 2-line messages, complete base points/bonus rules, stereo `mix` policy in `audio/audio.json`, and 12 visually verified 30 fps motion clips.
- **Self-Critique:** `target_amp_m`, `target_speaker_hi`, `target_speaker_sub`, and `hole_stage_vuk` are intentionally rebound/orbit/eject targets rather than straight-from-flipper shots; full breakdown in `tools/art/tables/neon_monster_jam/HANDOFF_NEON.md`.

---

## 4. Rebuild & Motion Rendering Commands
```bash
# Tables (pass external masters dir via --masters-dir)
python tools/art/tables/abyss_carnival/make_layout_guide.py
python tools/art/tables/abyss_carnival/build_export.py --masters-dir <masters-dir>
python tools/art/tables/abyss_carnival/build_gameplay_previews.py

python tools/art/tables/molten_sugar_kingdom/make_layout_guide.py
python tools/art/tables/molten_sugar_kingdom/build_export.py --masters-dir <masters-dir>
python tools/art/tables/molten_sugar_kingdom/build_gameplay_previews.py --masters-dir <masters-dir>

python tools/art/tables/neon_monster_jam/make_layout_guide.py
python tools/art/tables/neon_monster_jam/build_export.py --masters-dir <masters-dir>
python tools/art/tables/neon_monster_jam/build_ui_neon.py --masters-dir <masters-dir>

# Shared 30 FPS Engine-Faithful Show Renderer (writes outside git to --out-root)
python tools/art/tables/render_shows.py --table tools/art/tables/abyss_carnival --out-root <motion-dir> --fps 30
python tools/art/tables/render_shows.py --table tools/art/tables/molten_sugar_kingdom --out-root <motion-dir> --fps 30
python tools/art/tables/render_shows.py --table tools/art/tables/neon_monster_jam --out-root <motion-dir> --fps 30
```
