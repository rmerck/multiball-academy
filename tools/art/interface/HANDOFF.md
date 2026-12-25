# Multiball Academy — Shared Menus, Launch Screens & Interface Handoff (v5.7)

## Overview

`tools/art/interface/` delivers the unified Shared Menus, static iOS Launch Screens, Flight Academy sculpted gameplay HUD, validated zero-overlap gameplay layouts across all 12 reference device profiles, and 120 Hz choreography in `ui.json` (v5.7), synchronized with `show_overlap_policy.json` (v2.6) and `audio/audio.json`.

---

## Core v5.7 Architecture

### 1. Unified Main Page with Live Table Carousel (`title`, `title_continue`, `table_select`, `table_select_error`)
- **Single Hero Landing Page:** Opening the app lands directly on the colorful Grand Neon Arcade Conservatory Main Page with the interactive Table Carousel centered directly beneath the sculpted `MULTIBALL ACADEMY` crest (`export/title_logo.png`).
- **Solid Opaque Depth-Shaded Peeking Cards:** Neighboring table backglass cards peek cleanly from the left and right edges at `0.80x` scale, `100%` opaque, shaded to `0.58x` brightness with midnight-indigo depth tint (`#0A0E22`) and soft drop shadows so they read as tactile solid cards receding in 3D depth.
- **Direct Controls & High Contrast:** Sculpted `<` / `>` chevron buttons (`>= 44x44 pt`) sit directly beside the center card frame on iPad landscape, iPad portrait, and desktop, and at the screen edges on phones. Table taglines and 12-digit best scores sit inside sculpted dark-glass marquee ribbons (`>= 12:1` contrast).
- **Dynamic Primary CTA & Utility Dock:** Centered directly below the carousel sits **`PLAY`** (with the centered table's name), switching dynamically to **`SAVED - BALL n`** plus side-by-side **`CONTINUE`** and **`NEW GAME`** (confirming via `dialog_confirm` `"REPLACE SAVED GAME?"`) whenever the centered table holds an unfinished saved ball. Beneath sits the compact 4-button utility dock (**`HIGH SCORES`**, **`HOW TO PLAY`**, **`SETTINGS`**, **`ABOUT`** — 2x2 on phones/Duo Inner, 1x4 horizontal bar on upright/landscape iPads and Mac/Linux).
- **Route Compatibility:** `table_select` aliases the exact same unified Main Carousel layout so leaving from Pause (`TABLES`) or Game Over (`TABLES`) returns directly to the carousel focused on the active table; `table_select_error` displays the inline error banner cleanly above the carousel.
- **Dynamic Counts:** All table counts read `len(bundledTables)` dynamically (`"VERSION {appVersion}  -  {tableCount} TABLES"`, `"TABLE {activeIndex1Based} OF {tableCount}"`).

### 2. Modular N-Table Scaling (`ui.json["modularTableScaling"]`)
- **Carousel:**
  - `N == 1`: single centered hero card; hide arrows, peeking cards, and page indicator; swipe disabled.
  - `N == 2`: centered active card + **1 peeking neighbor on its actual side only** (`card_next` on right at index 0; `card_prev` on left at index 1 — never duplicated), boundary chevron in `disabled` state, non-wrapping rubber-band edge bounce (`0.32x`), and **2 centered indicator jewels**.
  - `N in 3..7`: infinite cyclic wrap-around, both flanking peeking cards visible, both arrows active, and `N` centered indicator jewels.
  - `N >= 8` (8, 12, or more tables): infinite cyclic wrap-around, both flanking peeking cards visible, both arrows active, and a compact sculpted neon counter pill (`"{activeIndex1Based} / {tableCount}"`, e.g. `"3 / 12"`) replacing dots so narrow phones never crowd.
- **Table Switcher Tabs (`high_scores` & `how_to_play`):**
  - `N == 1`: hide tab bar and reclaim vertical height for scores/rules.
  - `N in 2..4`: equal-width centered sculpted pill tabs filling 100% of dialog interior width (`>= 44 pt` tall).
  - `N >= 5`: horizontally scrollable pill strip flanked by `>= 44x44 pt` `<` / `>` stepper chevrons and `18 pt` inner edge fade masks, auto-centering the active tab (`0.22 s easeOutCubic`).

### 3. Touch Swipe & Direct-Manipulation Gesture (`ui.json["carouselGesture"]`)
- Active across `carouselStageRectPt` (excluding `btn_prev_table` / `btn_next_table` touch rects).
- Horizontal axis lock at `|dx| >= 8 pt` and `|dx| > 1.25 * |dy|`.
- Live 120 Hz 1:1 tracking interpolating active <-> neighbor scale (`1.00 <-> 0.80`), brightness (`1.00 <-> 0.58`), depth shade (`#0A0E22`), subtle art parallax (`0.18`), and Conservatory theme wash.
- Commits `±1` step on `|dx| >= 0.22 * cardWidth` or flick `|vx| >= 420 pt/s`; settles via `0.28 s` critically damped spring (`stiffness: 340, damping: 32`; Reduce Motion: `0.18 s` crossfade).
- Triggers `sfx_table_switch.wav` (`table_select_next` / `table_select_prev`), `ui_table_switch` haptic (iPhone only), and `vo_table_<slug>` (priority `72`), coexisting seamlessly with chevron taps (`>= 44x44 pt`), tapping either peeking side card, and hardware `Left` / `Right` keys (jewels and `N>=8` counter pill are display-only indicators, `dotsInteractive: false`).

### 4. Static iOS Launch Screen Art (`ui.json["iosLaunchScreen"]`)
- **`export/launch_screen_crest.png`** (`1800 x 720` RGBA, transparent corners): standalone `MULTIBALL ACADEMY` crest + gleaming mirror-chrome pinball emblem over `#070B1E`.
- **`export/launch_screen_portrait.png`** (`1290 x 2796` RGB, `iphoneAsset`): full-bleed Conservatory portrait backdrop + centered crest + floating chrome pinball emblem for iPhone.
- **`export/launch_screen_landscape.png`** (`2732 x 2048` RGB, `ipadAsset`): full-bleed Conservatory landscape backdrop + centered crest + floating chrome pinball emblem for iPad (used across both iPad orientations while keeping the crest and chrome ball centered and uncropped).
- Exact `#070B1E` background alignment hands off with zero color flash straight into `app_launch_to_title` (`0.45 s` bloom).

### 5. Complete App-Tap to First-Ball Flow (`ui.json["launchToFirstBallFlow"]`)
1. `ios_launch_screen` (static full-bleed Conservatory launch art over `#070B1E`).
2. `app_launch_to_title` (`0.45 s` rapid bloom; crest glides into `title_logo`; unified Main Carousel + `PLAY` bloom in; `sfx_title_intro.wav` + `music_menu_theme.wav` + `vo_multiball_academy`).
3. `main_carousel_select` (finger swipe, chevrons, peeking side cards, or keyboard -> tap `PLAY` / `CONTINUE` / `NEW GAME`).
4. `table_loading_transition` (`menu_to_playfield`, `skippable: false`, `>= 0.60 s` async Conservatory shutter curtains with `0.36 s` close, `>= 0.28 s` anti-flicker spinning chrome pinball hold, `"LOADING TABLE..."` fade-in after `0.35 s` closed held `>= 0.40 s`, `0.34 s` reveal, or inline `table_select_error` on failure).
5. `first_run_touch_guide` (touch devices only when `!hasSeenTouchGuide`, over the live illuminated playfield; skipped on Mac/Linux and repeat plays; replayable from `how_to_play` Page 1).
6. `table_start_and_ball_serve` (GI settles to `0.36`, `ball_serve` table audio event at `t=0.00 s`, save post rises at `t=0.25 s`, chrome pinball on plunger ready for `LAUNCH`).

---

## Gameplay HUD, Layouts & Policy Parity

- **Gameplay Layouts (`ui.json["layouts"]`):** `0.00 sq pt` control-to-control overlap and `0.00 sq pt` playfield coverage across all 12 device profiles (`singleRowControls: true` on `iphone_se` `364.7 pt`, `iphone_duo_outer` `362.7 pt`, `ipad_11_portrait` `686.7 pt`, and `ipad_13_portrait` `798.7 pt`; docked 5-well controls on tall phones and split view; side-panel layouts on landscape iPads, Duo Inner, and Mac/Linux).
- **Flight Academy HUD (`tableSkins["flight_academy"]`):** Full `flightAcademyMissionShortForms` mapping all 9 sortie/ceremony names and all 17 `Courses.hpp` goal lines with always-visible inline countdown `{seconds}S` at `10.59 pt` caps beside live `score_gold` on portrait strips, plus full 4-bay desktop telemetry and 6 recessed sortie lamp sockets.
- **Policy Sync (`show_overlap_policy.json` v2.6):** Verbatim parity on `voicePriorityScale` (`0..100`, strictly higher interrupts with `40 ms` fade, equal/lower drops, `recentTableSelectDedupSec: 6.0`), `lifecycleAudioSequencing`, `baselineStatusPriority`, `portraitStripBadgeFallbackRule`, `widePanelReadoutMaxChars: 14`, physical surface-reflectance `surfW` `raveTint`, `bonusSkipInput: "either_flipper"`, and `howToPlayDeviceNeutralRule` (unified `NUDGE` terminology + bracketed desktop keycaps `[Z][SLASH] FLIP  -  [X][DOT][UP] NUDGE  -  [SPACE] LAUNCH  -  [ESC] PAUSE`).

---

## Build & Verification Summary

- **Command:** `python tools/art/interface/build_interface.py --masters-dir <masters-dir> --mode menus`
- **Exported Assets:** 118 shared + Flight Academy + Launch Screen PNGs (all `<= 4096 px`, `< 16 MB`, 8-bit stripped `IHDR`/`IDAT`/`IEND`, `alpha == 0` on RGBA corners).
- **Layout & Screen Matrix:** 12 reference devices x 20 screens = 240 validated screen specifications with zero touch-target, margin, corner, frame, bay, label, wrap, overlap, or typography issues.
