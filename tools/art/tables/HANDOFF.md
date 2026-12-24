# Multiball Academy — Art & Design Handoff (`art/new-tables`)

## Current Milestone Status (STOP-GATE FOR USER REVIEW)

- **Branch:** `art/new-tables` (branched from `origin/main` `08f1bf8`; zero files touched outside `tools/art/tables/` and `tools/art/interface/`).
- **Paid Gemini API Spend:** **`$8.90 / $100.00`** (`$91.10` remaining — `gemini-nano-banana-3` `HIGH` thinking 2K/4K artwork + `lyria-4` original music).
- **Approved Style Bibles (All 3 Tables, 4K `3634 x 4544`):**
  - `tools/art/tables/abyss_carnival/masters/style_bible.jpg`
  - `tools/art/tables/molten_sugar_kingdom/masters/style_bible.jpg`
  - `tools/art/tables/neon_monster_jam/masters/style_bible.jpg`
- **Completed & Reworked for Review:**
  1. **Abyss Carnival (Full Table Rework — `tools/art/tables/abyss_carnival/`):**
     - Replaced the earlier dark-bordered playfield with full-bleed 4K (`3634 x 4544`) `background_master.jpg` and pixel-locked `background_lit_master.jpg` (zero Ferris wheel scale drift, crisp unlit crystal inserts lighting into blazing jewel fire, verified exact alignment against `layout_guide.png`).
     - Replaced **every** earlier PIL-drawn hardware piece (`ramp_coral`, `ramp_abyss`, `rail_pearl_cannon`, `plastic_pier_deck`, `drop_targets`, `standup_target`, `inserts`) with genuine 2K sculpted 3D RGBA Nano Banana 3 renders (`masters/*_master.png`, exported at 4 px/unit in `export/` + `sheets.json`).
     - Complete rules (`design.md`), audio spec (`sound.md`), 214-ID validated `layout.json`, 3 looping 48 kHz WAV tracks via `lyria-4` + 13 synthesized 48 kHz WAV SFX (`audio/` + `audio.json`), 4 device surrounds (`surround_iphone.png`, `surround_ipad.png`, `surround_ipad_landscape.png`, `surround_mac.png`), and updated `preview.png`, `preview_iphone.png`, `preview_ipad.png`.
  2. **Brand-New Sculpted Arcade Interface (`tools/art/interface/`):**
     - Rejected and removed both earlier flat-PIL interface directions (`direction_a_arcade_palace` and `direction_b_synthwave_prism`).
     - Authored 100% sculpted 3D RGBA image-model artwork (`gemini-nano-banana-3`, `HIGH` thinking) for every button, paddle, medallion, nudge chevron, scoreboard marquee, lockdown deck, vertical backbox tower, modal dialog frame, table backbox frame, jewel indicator lamp, title emblem, and 4K cathedral backdrop.
     - Removed all wing-like side flourishes during originality self-audit (replaced with baroque brass scallop shells, coral branches, pearl rosettes, and chrome pinball bumper/plunger finials).
     - Delivered two sculpted 3D RGBA artwork glyph sheets (`export/glyphs_score.png` + `export/glyphs_arcade.png`) with exact per-character metrics in `export/glyphs_metrics.json`.
     - Delivered `ui.json` with exact coordinates and programmatically validated `>= 44 pt` safe-area-clear touch hitboxes for iPhone Portrait, iPad Portrait, iPad Landscape, and Title screens (`preview_title_ipad.png`, `preview_title_iphone.png`, `preview_gameplay_iphone.png`, `preview_gameplay_ipad_portrait.png`, `preview_gameplay_ipad_landscape.png`, `preview_controls_sheet.png`).
- **Awaiting User Approval Before Next Phase:**
  - **Molten Sugar Kingdom** and **Neon Monster Jam** full tables + their matching sculpted HUD/control skins are intentionally paused until the user reviews and approves the reworked Abyss Carnival and new sculpted interface.

---

## Asset Verification & Quality Checks

- **67 / 67** exported and preview PNGs across `tools/art/tables/abyss_carnival/` and `tools/art/interface/` verified as 8-bit, `<= 4096 px` per edge, `< 16 MB`, strictly `IHDR`/`IDAT`/`IEND` chunks, and `[a-z0-9_-]` lowercase filenames.
- **Note on High-Res Playfield Naming:** `background_hi.png`, `background_lit_hi.png`, and `gi_hi.png` are exported at `2304 x 2880` (`~11.1–11.5 MB`) from the `3634 x 4544` 4K masters so every PNG stays strictly under the 16 MB repo limit and obeys `[a-z0-9_-]` naming (no `@` character). Full 4K masters remain untouched in `masters/`.
- **Touch & Safe-Area Audit (`ui.json`):** Every required action (`flip_left`, `flip_right`, `launch`, `nudge_left`, `nudge_right`, `pause`) is always accessible with hitboxes `>= 48 x 48 pt` (flippers `>= 150 x 125 pt`) and strictly outside Dynamic Island (`62 pt`) and home-indicator (`34 pt` iPhone / `20 pt` iPad) insets.

---

## Engine Handoff Notes (New Behavior Needed in Code)

1. **Bitmap Glyph-Sheet Renderer:** Load `tools/art/interface/export/glyphs_metrics.json` to draw dynamic scores (`score_gold`) and HUD/button strings (`arcade_cyan` with optional additive RGB tint) into the recessed bays defined in `tools/art/interface/ui.json`.
2. **State-Swapped Sculpted Controls:** Bind `normal` / `pressed` / `focused` RGBA sprites from `ui.json` using the documented `artCenterPx` and `angleDeg` transforms (0 ms swap on touch-down; subtle press scale/recoil; `<= 2.5 Hz` launch-charge glow pulse).
3. **Abyss Carnival Table Engine Hooks (from `tables/abyss_carnival/layout.json` & `design.md`):**
   - 3-ball lock + multiball support (note: `Abyssal Carnival Wizard Mode` specifies optional 4-ball mode if engine cap increases beyond 3 balls; graceful 3-ball fallback noted in `design.md`).
   - Animated 2-toy state machines (`toy_anglerfish` 4-frame jaw open/swallow; `toy_ferris_wheel` 8-frame continuous rotation) and `plastic_pier_deck` elevated upper flipper mini-playfield.
   - `audio/audio.json` event triggers and seamless sample-accurate WAV loop points.
