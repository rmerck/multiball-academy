# Multiball Academy — Refined Sculpted Interface Design (v3)

## 1. Visual Direction: Sleek Tactile Controls Over Quiet Hardware

Every UI element is authored as photorealistic 3D arcade hardware (`gemini-nano-banana-3`, `thinkingLevel=HIGH`, native transparent RGBA) — **zero flat PIL rectangles, zero scripted gradients, zero system fonts** — refined to maximize instant functional clarity:
- **Unmistakable Interactive Controls:** Sleek, uncluttered brushed-chrome and satin antique-brass bezels framing large, high-contrast translucent colored push-lenses with bold white-chrome functional icons:
  - **Left Flipper:** Electric-cyan translucent paddle + gleaming chrome flipper bat inlay.
  - **Right Flipper:** Hot-magenta translucent paddle + gleaming chrome flipper bat inlay.
  - **Launch:** Machined dark-chrome ring + faceted emerald-gold dome + bold white-chrome launch rocket.
  - **Left / Right Nudge:** Satin gunmetal & brass beveled shields + amethyst crystal + bold chrome `<<` / `>>` chevrons.
  - **Pause:** Circular brushed-steel & brass button + vivid magenta dome + bold chrome `||` bars.
- **Quieter Control Chassis (`hud_deck.png`):** Low-noise dark satin gunmetal & riveted brass lockdown bar so the illuminated tactile buttons pop forward unmistakably as interactive controls rather than decorative artwork.
- **Strict Clean Alpha:** Every transparent RGBA export is threshold-cleaned (`alpha <= 10 -> 0`) with programmatically verified `alpha == 0` corners.

---

## 2. Complete ASCII 32–95 Artwork Glyph Pipeline

All changing text and numbers live on their own dynamic overlay layer driven by [`export/glyphs_metrics.json`](export/glyphs_metrics.json):
- **`score_gold` (`export/glyphs_score.png`):** Riveted steel & warm-gold neon tube numerals `0-9 , : + X`.
- **`arcade_cyan` (`export/glyphs_arcade.png`):** Complete sculpted chrome-and-cyan display font covering **Space (ASCII 32) and EVERY printable ASCII character 33 through 95** (`!` through `_`, including quotes, brackets, commas, `&`, `@`, `*`, `<`, `>`, `/`, `\`, `^`, `_`), verified 63/63 glyphs.

---

## 3. All 12 Target Screen Layouts (`ui.json`)

Every screen layout in [`ui.json`](ui.json) defines exact `playfieldRectPx`, exact changing-text bays (`scoreBayPx`/`Pt`, `statusBayPx`/`Pt`, and `modeBayPx`/`Pt` + `missionBayPx`/`Pt` on side panels), exact `artSizePx`/`artSizePt` for every control, and programmatically verified `>= 44 x 44 pt` safe-area-clear touch hitboxes:

| Screen Key in `ui.json` | Points (`W x H`) | Mode | Key Safe-Area / Ergonomic Guarantees |
|---|---|---|---|
| `iphone_se` | `375 x 667` | Stacked Portrait | Tightest screen fit; compact strip + `3:5` table + full tactile deck; all hitboxes `>= 46 pt`. |
| `iphone_15` | `393 x 852` | Stacked Portrait | Clears `59 pt` Dynamic Island & `34 pt` home indicator. |
| `iphone_16_pro` | `402 x 874` | Stacked Portrait | Clears `62 pt` Dynamic Island & `34 pt` home indicator. |
| `iphone_16_pro_max` | `440 x 956` | Stacked Portrait | Full-width flagship cabinet stack; `34 pt` bottom clearance. |
| `iphone_duo_outer` | `466 x 678` | Stacked Portrait | Strictly clears **`84 pt` on the right** and **`34 pt` at the bottom** (all UI & table inside `382 x 624 pt` usable area). |
| `iphone_duo_inner` | `951 x 669` | Landscape Side-Panel | Full-height `3:5` table + side scoreboard tower + flanking left/right thumb controls. |
| `ipad_11_portrait` | `834 x 1194` | Stacked Portrait | Centered cabinet over full-bleed Abyss surround; all text bays defined. |
| `ipad_11_landscape` | `1194 x 834` | Landscape Side-Panel | Full-height table + vertical backbox tower + lower-corner thumb controls. |
| `ipad_13_portrait` | `1024 x 1366` | Stacked Portrait | Centered deluxe cabinet with lush surround flanks. |
| `ipad_13_landscape` | `1366 x 1024` | Landscape Side-Panel | Flagship tablet landscape showcase. |
| `ipad_split_view` | `507 x 1024` | Stacked Portrait | Fills 94% of Split View width cleanly with full tactile deck. |
| `desktop_mac_linux` | `1280 x 960` | Desktop Keyboard | Full-height table + sculpted vertical backbox tower + sculpted ASCII keyboard legend (`[Z] / [/]`, `[SPACE]`, `[X] / [.]`, `[ESC]`); zero touch clutter. |

---

## 4. Build Usage (External Masters Archive)

Large 2K/4K masters live outside git so the public repository stays lean. Rebuild all interface exports and previews by passing `--masters-dir`:

```bash
python tools/art/interface/build_interface.py --masters-dir <path-to-pinball-art-masters>
```
