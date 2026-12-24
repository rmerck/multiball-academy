# Multiball Academy — Art, Layout & Interface Handoff (`art/new-tables`)

## Current Stop-Gate Status (Blank-Page Abyss Carnival v2 + Refined Interface v3)

- **Branch:** `art/new-tables` (zero files touched outside `tools/art/tables/` and `tools/art/interface/`; history intact, zero force-pushes, **zero new/changed masters committed to git** — all new masters archived externally and passed via `--masters-dir`).
- **Paid Gemini API Spend:** **`$13.10 / $100.00`** (`$86.90` remaining for **Molten Sugar Kingdom** & **Neon Monster Jam**).
- **Awaiting User Approval Before Next Tables:** Molten Sugar Kingdom and Neon Monster Jam are paused until Ryan approves the blank-page **Abyss Carnival** layout, engine-accurate previews, and refined sculpted controls.

---

## 1. Research Foundation (`tools/art/tables/RESEARCH.md`)
Synthesizes layout flow, fan geometry, upper-flipper vectors, articulated mechanical toys, stackable rulesets (Lyman Sheats principles), widebody vs. standard playfield dimensions, light-show color guidance, and audio priority from IPDB Top 300, Pinside Top 100, and TWIPY Award winners — applied to 100% original table architectures with zero copying of any existing table or legacy `TableLayout.hpp`.

---

## 2. Blank-Page **Abyss Carnival** (`tools/art/tables/abyss_carnival/`)
- **Original Widebody Architecture (`600 x 1000` units = `3:5`, ball diameter `22` u, min lane `38` u):**
  - **Zero legacy Space Cadet / Table A reuse:** Asymmetric 3-lane left lower (Outlane w/ physical Kickback + Combo Inlane + Safe Inlane) vs. 2-lane right lower, Retractable Center Save Post (`post_reef_save`), **Floating Mid-Left Upper Flipper (`flip_upper_left`)**, unobstructed Left Orbit through a 6-frame spinning **Starfish Spinner**, elevated **Abyss Drop Ramp**, cross-playfield **Tidal Coaster Ramp**, angled right-center articulated **Anglerfish Maw** (`J-A-W` drops -> hinged lower jaw -> subway lock -> `hole_geyser_vuk`), rotating **Sunken Ferris Wheel** with active track diverter, **Ticket Booth Scoop**, `R-I-D-E` standup bank, hexagonal **Captive Crystal Prism**, and animated **Octopus Ringmaster**.
  - **Ball Clarity & Zero Pearls:** Blazingly bright mirror-chrome steel pinball (`export/ball.png`) with dark Fresnel rim; zero pearl/sphere props anywhere on the deck (replaced by faceted crystals, starfish, coral, shells, diamond tickets, and brass bells).
- **Strict Static vs. Moving Layer Separation:**
  - `export/background.png` & `export/background_lit.png` (`1200 x 2000` & `_hi` `1800 x 3000`) contain **ONLY bare static playfield deck art** — zero baked-in flippers, plunger, balls, bumpers, slingshots, ramps, wireforms, anglerfish, Ferris wheel, or animated characters.
  - **25 separate exported sprite sheets** documented in `export/sheets.json` with exact `cellUnits`, `cellPixels`, `frameOrder`, `timing`, `anchor`/`pivotNorm`, `layer` (`under_ball`, `ball_plane`, `over_ball`, `fx_over_all`), and `trigger` — **zero cross-faded/blended frames** (all discrete poses or pivoted modular layers!).
  - `preview.png`, `preview_iphone.png`, and `preview_ipad.png` are composited **strictly from `export/` files placed by `layout.json`** in exact engine draw order (`background -> under_ball -> ball_plane -> over_ball -> elevated_balls -> fx_over_all`), including all 4 overhead ramps & wireforms!

---

## 3. Refined Sculpted Interface (`tools/art/interface/`)
- **Clearer, Less-Busy Tactile Controls:** Sleek brushed-chrome & satin-brass push-buttons (`flip_left`, `flip_right`, `launch`, `nudge_left`, `nudge_right`, `pause`, each with pixel-locked `normal` & `pressed` states) mounted over a quieter dark satin-gunmetal lockdown console (`hud_deck.png`) so interactive controls read unmistakably as functional hardware.
- **Zero Stray Alpha:** Every transparent RGBA export is cleaned (`alpha <= 10 -> 0`) and verified `alpha == 0` in all corners.
- **Complete ASCII 32–95 Lettering:** `export/glyphs_arcade.png` + `export/glyphs_metrics.json` cover Space and EVERY printable ASCII 33..95 (`!` through `_`), alongside `export/glyphs_score.png` (`0-9 , : + X`).
- **All 12 Target Device Screens in `ui.json`:** Exact validated layouts (`>= 44 pt` hitboxes, exact `artSizePx`/`artSizePt` for every control, exact changing-text bay rectangles on every screen, and responsive mode selection rules) for:
  - iPhone: `375x667`, `393x852`, `402x874`, `440x956` pt
  - iPhone Duo: outer `466x678` pt (strictly clearing `34 pt` bottom & `84 pt` right!) and inner `951x669` pt
  - iPad: `834x1194` & `1024x1366` pt (both orientations) + Split View `507x1024` pt
  - Mac & Linux: `1280x960` keyboard layout (zero touch buttons + sculpted ASCII key legend)

---

## 4. Rebuilding from External Masters
Both scripts accept `--masters-dir <dir>` (or `PINBALL_ART_MASTERS`) without hardcoding private paths:
```bash
python tools/art/tables/abyss_carnival/build_export.py --masters-dir <masters-root>
python tools/art/interface/build_interface.py --masters-dir <masters-root>
```
