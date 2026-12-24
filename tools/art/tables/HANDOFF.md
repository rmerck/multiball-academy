# Multiball Academy — Art, Layout & Interface Handoff (`art/new-tables`)

## Status Overview
- **Branch:** `art/new-tables` (strictly inside `tools/art/tables/` and `tools/art/interface/`; history intact, zero force-pushes, **zero new/changed masters committed to git** — all new masters stored externally and passed via `--masters-dir`).
- **Paid Gemini API Spend:** **`$17.30 / $100.00`** (`$82.70` remaining for **Molten Sugar Kingdom** & **Neon Monster Jam**).
- **Table Pipeline:**
  1. **Abyss Carnival (v4 — COMPLETE & PUSHED):** Lush "happy-medium" underwater carnival playfield (`640 x 960` `2:3`), **4 Jellyfish Pop Bumpers** (cyan/magenta/lime/uv), **2 Starfish Spinners**, **Rising Under-Table Obstacle (`rising_kraken_spire` — The Rising Kraken Bell-Tower)**, **30 custom theme-centric 48 kHz WAV SFX** (including all 8 core table sounds: `flip_left`, `flip_right`, `launch`, `holeOut`, `nudge`, `tilt`, `ballSaved`, `extraBall`), 3 `lyria-4` music loops, exact `"placement"` + `"baseRadius"`/`"tipRadius"`, **4-state labeled `preview.png`** (Mid-Game Down/Up + Full Show Down/Up), and `0` checker problems under 6-unit walls.
  2. **Molten Sugar Kingdom (`720 x 960` `3:4`):** Layout (`0` checker problems), `rising_lava_anvil` rising obstacle, 32 custom SFX, 3 `lyria-4` music loops, and 4K deck/surrounds/backglass/title complete; building sprites, UI skin, and exports next.
  3. **Neon Monster Jam (`576 x 1024` `9:16`):** Layout (`0` checker problems), `rising_pyro_riser` rising obstacle, and 32 custom SFX complete; generating art, music, UI skin, and exports immediately after Molten Sugar Kingdom.

---

## 1. Abyss Carnival v4 Highlights (`tools/art/tables/abyss_carnival/`)
- **Lush Happy-Medium Playfield (`1280 x 1920` + `1920 x 2880` `_hi`):** Combines Ryan's favorite storybook reef-carnival artwork (sunken striped circus tents, rollercoaster silhouette, seahorse carousel, swirling luminous aqua floor currents, colorful compass medallion, coral gardens, painted seahorses) with **100% 1:1 painted wall alignment**, **64 dark unlit single-source lamp sockets**, zero baked moving parts, and zero pearls.
- **High-Action Obstacles & `risingObstacles`:**
  - **4-Bumper Bioluminescent Jellyfish Diamond** (`cyan`, `magenta`, `lime`, `uv`) + **2 Orbit Spinners** (`spinner_starfish`, `spinner_ferris_orbit`).
  - **`rising_kraken_spire` (`export/toy_rising_kraken.png`, 5 discrete frames):** Flush brass submarine iris hatch (`opening`: `[299, 584]` r=`42`, `solid`: r=`28`, `seconds`: `0.48`, `hold`: `35.0`) that rises on score threshold (`1.5M`, every `+3M`), Multiball start, or `R-I-D-E` completion into a high-rebound central power bumper (`500K`/hit + `+1X` Voltage, `5M` 6-hit super bonus!).
- **6-Unit Wall Clearance:** Fixed `(152, 767)` left inlane/slingshot gap (`wall_left_combo_div` vs `sling_left`), verified `No problems found` both with `rising_kraken_spire` hidden and raised!
- **4-State Labeled Preview (`preview.png`):** Clearly distinguishes realistic **Mid-Game Play** (down & up) from **Full Light Show** (down & up), and all iPhone/iPad gameplay previews show realistic Mid-Game Play!

---

## 2. Maximized 12-Screen Sculpted Interface (`tools/art/interface/`)
- Covers all 12 reference displays (`iphone_se`, `iphone_15`, `iphone_16_pro`, `iphone_16_pro_max`, `iphone_duo_outer` @ `3 px/pt` & `0/34/0/84`, `iphone_duo_inner` @ `3 px/pt` & `0/0/0/0`, `ipad_11_*`, `ipad_13_*`, `ipad_split_view`, `desktop_mac_linux`) + continuous intermediate iPad window rules.
- Strict `32 x 32 pt` bottom-left & bottom-right iPadOS corner keepout verified programmatically on every iPad layout; all touch targets `>= 46 x 46 pt`; full ASCII 32–95 glyph atlas (`glyphs_arcade.png` + `glyphs_score.png`).

---

## 3. Rebuild Commands
```bash
python tools/art/tables/abyss_carnival/build_export.py --masters-dir <masters-dir>
python tools/art/interface/build_interface.py --masters-dir <masters-dir>
```
