# Multiball Academy — Shared Menus, Flight Academy HUD, LED Status Board & Interface Handoff (v5.4)

## Executive Summary

All shared menus, Flight Academy sculpted gameplay HUD & active-play `BUMP` control, comfortable maximized zero-overlap 5-well docked gameplay layouts across all 12 devices, `show_overlap_policy.json` **v2.4** LED Status Board alignment, 10 standalone announcer voice triggers, 120 Hz choreography, and **ALL Round 1 (#1–#30), Round 2 (A–I), and Round 3 (9:10 PM & 9:20 PM) findings in `findings/menus.md`** are complete, audited, and exported in `tools/art/interface/` (strictly leaving `audio/`, `make_menu_audio.py`, `sound.md`, `PROVENANCE.md`, `show_overlap_policy.json`, and sibling `export/<table_slug>/` untouched).

- **`check_menus.py --all` Result:** **`0 place(s) found on 12 devices, 20 screens`** (240 validated screen specs + all 4 tables' `howToPlay` pages + `touch_guide` zone & callout checks!).
- **Gameplay Layouts Audit (`ui.json["layouts"]`):** **`0.00 sq pt` control-to-control overlap** AND **`0.00 sq pt` playfield coverage** across ALL 12 devices & ALL 4 tables, comfortable upright iPad control artwork (`151x83` / `161x89` flippers, `74` / `78` launch, `48` / `50` nudge), and ALL 9 `preview_gameplay_*.png` redrawn directly from `ui.json["layouts"]`!
- **Zero command refusals** occurred during execution.
- **Zero cost figures, private paths, secrets, or bare trademarked names** exist in any committed file.

---

## Self-Check Against All 9:10 PM & 9:20 PM Critic Findings + v2.4 Sync

| Category / Finding | Status | Verification Evidence |
|---|---|---|
| **9:20 PM Double-Printed `table_art_voltage_fang.png`** | **PASS** | Removed redundant glyph stamp in `menu_builder.py`; `export/table_art_voltage_fang.png` (`1024x768`) center-crops `neon_monster_jam/export/backglass.png` directly with ONE crisp title (visually verified!). |
| **`show_overlap_policy.json` v2.4 Sync & Audio/Voice Wiring** | **PASS** | Synced `ui.json["hudBehavior"]` (v2.4) verbatim: `widePanelPlacementByTable` (Abyss `0.566/0.680/0.736`, Molten `0.578/0.687/no bulbs`, Voltage `0.597/0.670/0.720`, Flight `0.566/0.680/0.736`), `postTakeoverBehavior` (`return_directly_to_baseline_never_repeat_small`), 100% of v2.4 `priorityTiers` events (zero untiered Molten/Voltage events!). Preserved 100% of Menu Sound Designer's `ui.json` audio wiring (`audioMixPolicy` quick-repeat/mute, `sfx_disabled_bump`, `sfx_reset_confirmed`, `sfx_rank_up`, `sfx_error_alert`, `sfx_transition_wings_close/open`, `sfx_loading_spin`, `music_table_select`) AND added all 10 standalone announcer voice triggers (`menuVoiceTriggers` + standalone `voice` entries in `motion`/`shows`). |
| **9:10 PM #23 (Flipper Callout Proximity `<= 88 pt`)** | **PASS** | `callout_pause`, `callout_nudge_l`, `callout_nudge_r`, `callout_launch` sit **4–8 pt** from controls on all 11 touch devices; `callout_left_flip` & `callout_right_flip` sit **6–8 pt** beside controls on all 3 landscape devices & upright iPads, and **81–86 pt** (strictly within `60–88 pt`) on phones, Duo outer, and split view! |
| **9:10 PM #G & #3 (Playfield Size, Comfortable Upright iPad Controls & Redrawn Previews)** | **PASS** | Upright iPads restored to comfortable sculpted control artwork (`150.5x82.9` / `160.7x88.6 pt` flippers, `74.1` / `78.0 pt` launch, `47.9` / `50.4 pt` nudge) with maximized `653.3 x 980.0 pt` (iPad 11) / `764.0 x 1146.0 pt` (iPad 13) playfields; iPhone SE (`335.3 x 503.0 pt`) & Duo Outer (`333.3 x 500.0 pt`) at exact geometric maximum with `0.0%` ball/plunger/flipper coverage and `>= 10.0 pt` narrow strip readability. Redrew ALL 9 `preview_gameplay_*.png` directly from `ui.json["layouts"]`! |
| **9:10 PM #5 & #7 (Flight Academy Narrow Strip `>= 10.0 pt` Caps & Zero Rim Crossing)** | **PASS** | Left Bay (`[0.060, 0.395, 0.520, 0.360]`) renders single-line gold score & single-line `11.4 pt body_ice` (`10.06 pt` caps >= 10.0 pt!) telemetry; Upper Right Bay (`[0.616, 0.395, 0.238, 0.240]`) renders single-line `BALL 2 +1 2X` (`10.06 pt` caps >= 10.0 pt!); Lower Right Bay (`[0.625, 0.650, 0.218, 0.105]`, centered `y = 0.702`, bottom `0.755 << 0.828` neon rim!) seats all 6 sortie jewel lamps cleanly inside dark obsidian glass with `0%` rim crossing! |
| **9:10 PM #6, #8, #9 (Idle Hint, Game Over Main Menu, Interrupted Pause Hit Rect, Spelling & 5-Page Dots)** | **PASS** | (#6) Idle hints shortened cleanly (`"HOLD SIDES TO FLIP"` 18 chars / `"HOLD TO LAUNCH"` 14 chars on touch; `"Z / FLIP  X . NUDGE"` 19 chars / `"HOLD SPACE TO LAUNCH"` 20 chars on desktop); (#8) Game Over `MAIN MENU` sets `preservesOtherTableSavedGames: true` & targets `title_if_no_save_else_title_continue`, and `pause_interrupted` sets full-screen `dim_veil.touchRectPt` across the entire usable screen (clear of iPadOS 32pt corners); (#9) `"CENTRE"` -> `"CENTER"` on Flight Academy, precomputed `xByPageCountPt` / `pagePipCentersByCountPt` centers 4-, 5-, and 6-page dots to **`0.00 pt`** error across all 12 devices, and `how_to_play_switch` refreshed against live `layout.json` pages! |
| **PNG Technical Limits & Public Repo Hygiene** | **PASS** | All **115 shared + Flight Academy `export/**/*.png`** pass `<= 4096 px`, `< 16 MB`, 8-bit stripped `IHDR`/`IDAT`/`IEND`, and `alpha == 0` on RGBA corners. Zero cost figures, zero private paths, zero old table names. |

---

## Integration Notes

- **Swappable Table Card Slot (`1024 x 768 px`, 4:3):** `tableCatalog` binds `flight_academy` (`export/table_art_flight_academy.png`), `abyss_carnival` (`../tables/abyss_carnival/export/backglass.png`), `molten_sugar_kingdom` (`../tables/molten_sugar_kingdom/export/backglass.png`), and `neon_monster_jam` (**Voltage Fang Festival**, `export/table_art_voltage_fang.png` with fallback `../tables/neon_monster_jam/export/backglass.png`).
- **Gameplay Previews Ready for Refresh:** Parent can now re-run `abyss_carnival/build_gameplay_previews.py` directly from our updated zero-overlap `ui.json["layouts"]`.
- **Zero Git Commands Run:** All files are saved cleanly in `tools/art/interface/` ready for parent verification and `FINISHED.md` logging.
