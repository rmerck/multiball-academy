# Multiball Academy — Art, Layout & Interface Handoff (`art/new-tables`)

## Status Overview
- **Branch:** `art/new-tables` (strictly inside `tools/art/tables/` and `tools/art/interface/`; history intact, zero force-pushes, **zero new/changed masters committed to git** — all new masters stored externally and passed via `--masters-dir`).
- **Paid Gemini API Spend:** **`$15.05 / $100.00`** (`$84.95` remaining for **Molten Sugar Kingdom** & **Neon Monster Jam**).
- **Table Pipeline:**
  1. **Abyss Carnival (v3 — COMPLETE & PUSHED):** Maximized `640 x 960` (`2:3`), calmer cobalt rolling lanes, pearl-free across all art/surrounds/frames, all 8 Claude technical items resolved, exact `"placement"` + `"baseRadius"`/`"tipRadius"` in `layout.json`, `0` playability/checker issues.
  2. **Molten Sugar Kingdom:** In progress (complete blank-page redesign next — zero structural reuse of Abyss Carnival or legacy table!).
  3. **Neon Monster Jam:** Queued immediately after Molten Sugar Kingdom.

---

## 1. Abyss Carnival v3 Fixes & Upgrades (`tools/art/tables/abyss_carnival/`)
- **1:1 Wall & Lamp Agreement:** Every solid painted boardwalk panel has an exact closed wall in `layout.json`, and all 64 lamps exist once as dark unlit circular deck sockets with matching `layout.json` dynamic crystal inserts (`under_ball`). Zero painted moving hardware, zero baked lit arrows.
- **Exact Engine Placement Contract:** Every rendered item and every articulated toy layer carries `"placement": {"scale", "offset", "angle"}` (plus `"inset"` on slingshots and `"closed"`/`"open"` angles on hinged jaws/diverters) and every flipper carries measured `"baseRadius"` & `"tipRadius"`. `build_export.py` reads the exact same `layout.json` values so previews and game match 1:1.
- **Zero Stuck / Zero Blocked:** Verified `No problems found` on `layout.json` (fixed left inlane clearance, top-pivoted non-blocking `diverter_ferris`, `drop_jaw_w` clearance, tall `1:2` slingshots with locked rest/kick housing scale, `plunger_rod`/`plunger_spring` sheet refs, curved chrome/brass lips on `ramp_tidal_coaster`, and 19 synced 48 kHz WAV SFX in `audio/audio.json`).
- **Hi-Res Export Coverage:** `background_hi.png` / `background_lit_hi.png` / `gi_hi.png` exported at **`1920 x 2880`** (`3 px/u`), exceeding the largest rendered table pixel footprint across every supported iPhone, iPad, Duo, and Desktop display while staying `<= 4096 px` and `< 16 MB`.

---

## 2. Maximized 12-Screen Sculpted Interface (`tools/art/interface/`)
- **Huge Table Area Jump Across All 12 Screens:** Replaced the tall baroque top strip with the sleek low-profile `hud_strip.png` (`~46–64 pt`), moved iPad Upright controls cleanly onto lower flanks/dead apron corners, and anchored tight-phone controls cleanly over dead apron corners:
  - **iPhone SE / Duo Outer:** **`87%`** usable screen area (`99–100%` width, `87–88%` height; up from `27–36%`!).
  - **iPhone 15 / 16 Pro / 16 Pro Max / iPad Split View:** **`77–78%`** usable screen area (`100%` width, dedicated dock below with zero playfield overlap!).
  - **iPad 11 / 13 Upright:** **`71–74%`** usable screen area (`78–83%` width, `90–91%` height; up from `28–29%`!).
  - **iPhone Duo Inner / iPad Landscape / Mac & Linux:** **`98%`** usable height!
- **Exact Hardware & OS Compliance:**
  - Fixed iPhone Duo scale to **`3 px/pt`** and exact margins (`0/34/0/84` outer, `0/0/0/0` inner).
  - Programmatically verified **ZERO touch rects intersect iPadOS's `32 x 32 pt` bottom-left or bottom-right corners** on all iPad layouts.
  - All touch hitboxes `>= 46 x 46 pt`, drawn controls `>= 42 pt`, simultaneous dual-flipper input supported, responsive rules included for arbitrary intermediate iPad windows.
  - Pearl-free `hud_panel.png`, `table_card_frame.png`, `dialog_frame.png`; full ASCII 32–95 `glyphs_arcade.png` + `glyphs_score.png`; zero corner alpha (`alpha == 0`) verified on every RGBA export.

---

## 3. Rebuild Commands
```bash
python tools/art/tables/abyss_carnival/build_export.py --masters-dir <masters-root>
python tools/art/interface/build_interface.py --masters-dir <masters-root>
```
