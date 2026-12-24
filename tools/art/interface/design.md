# Multiball Academy — Maximized-Playfield Sculpted Interface Design (v4)

## 1. Visual Direction: Maximum Playfield + Sleek Tactile Controls

Every UI element is authored as photorealistic 3D arcade hardware (`gemini-nano-banana-3`, `thinkingLevel=HIGH`, native transparent RGBA) — **zero flat PIL rectangles, zero scripted gradients, zero system fonts, zero spherical pearls**:
- **Ultra-Slim Top Scoreboard Bar (`hud_strip.png`, `46–64 pt` tall):** Replaces bulky baroque crests with a razor-sleek brushed-gunmetal & brass bezel housing twin cyan/magenta neon display bays and an integrated circular pause dial — reclaiming `~65 pt` of pure table height on every portrait device.
- **Unmistakable Interactive Controls (`normal` & `pressed` pixel-locked pairs):** Clean brushed-chrome & satin-brass push-buttons (`flip_left`, `flip_right`, `launch`, `nudge_left`, `nudge_right`, `pause`) over a quiet satin-gunmetal lockdown console (`hud_deck.png`) or clean lower flanks/dead apron corners so interactive controls never blend into scenery.
- **Pearl-Free Calm Backbox & Frames:** `hud_panel.png`, `table_card_frame.png`, and `dialog_frame.png` use angular faceted crystals and brass stars with zero pearl orbs.
- **Strict Clean Alpha:** Every transparent RGBA export is threshold-cleaned (`alpha <= 10 -> 0`) with programmatically verified `alpha == 0` corners.

---

## 2. Complete ASCII 32–95 Artwork Glyph Pipeline

All changing text and numbers live on their own dynamic overlay layer driven by [`export/glyphs_metrics.json`](export/glyphs_metrics.json):
- **`score_gold` (`export/glyphs_score.png`):** Riveted steel & warm-gold neon tube numerals `0-9 , : + X`.
- **`arcade_cyan` (`export/glyphs_arcade.png`):** Complete sculpted chrome-and-cyan display font covering **Space (ASCII 32) and EVERY printable ASCII character 33 through 95** (`!` through `_`).

---

## 3. All 12 Target Screen Layouts & Responsive Rules (`ui.json`)

Every screen layout in [`ui.json`](ui.json) maximizes playable table size while preserving comfortable drawn control sizes (`>= 42 pt`), generous touch targets (`>= 46 x 46 pt`), simultaneous dual-flipper actuation, exact `artSizePx`/`artSizePt`, exact changing-text bay rectangles, exact safe-area insets, and **strict `32 x 32 pt` bottom-left & bottom-right iPadOS corner keepout** on every iPad layout:

| Screen Key in `ui.json` | Points (`W x H`) | `px/pt` | Margins (`T/B/L/R`) | Mode | Table Share (Abyss `2:3`) |
|---|---|---|---|---|---|
| `iphone_se` | `375 x 667` | `2` | `20 / 0 / 0 / 0` | `portrait_compact_overlay` | **100% W, 87% H, 87% Usable Area** |
| `iphone_15` | `393 x 852` | `3` | `59 / 34 / 0 / 0` | `portrait_docked` | **100% W, 78% H, 78% Usable Area** |
| `iphone_16_pro` | `402 x 874` | `3` | `62 / 34 / 0 / 0` | `portrait_docked` | **100% W, 78% H, 78% Usable Area** |
| `iphone_16_pro_max` | `440 x 956` | `3` | `62 / 34 / 0 / 0` | `portrait_docked` | **100% W, 77% H, 77% Usable Area** |
| `iphone_duo_outer` | `466 x 678` | `3` | `0 / 34 / 0 / 84` | `portrait_compact_overlay` | **99% W, 88% H, 87% Usable Area** |
| `iphone_duo_inner` | `951 x 669` | `3` | `0 / 0 / 0 / 0` | `landscape_side_panel` | **46% W, 98% H, 45% Usable Area** |
| `ipad_11_portrait` | `834 x 1194` | `2` | `24 / 20 / 0 / 0` | `ipad_portrait_flanked` | **83% W, 90% H, 74% Usable Area** |
| `ipad_11_landscape` | `1194 x 834` | `2` | `24 / 20 / 0 / 0` | `landscape_side_panel` | **43% W, 98% H, 42% Usable Area** |
| `ipad_13_portrait` | `1024 x 1366` | `2` | `24 / 20 / 0 / 0` | `ipad_portrait_flanked` | **78% W, 91% H, 71% Usable Area** |
| `ipad_13_landscape` | `1366 x 1024` | `2` | `24 / 20 / 0 / 0` | `landscape_side_panel` | **47% W, 98% H, 46% Usable Area** |
| `ipad_split_view` | `507 x 1024` | `2` | `24 / 20 / 0 / 0` | `portrait_docked` | **100% W, 78% H, 78% Usable Area** |
| `desktop_mac_linux` | `1280 x 960` | `1–2` | `12 / 12 / 12 / 12` | `desktop_keyboard` | **49% W, 98% H, 48% Usable Area** |

Arbitrary intermediate iPad window sizes (Stage Manager / Split View / Slide Over) follow `ui.json`'s `responsiveRules` continuously by usable aspect ratio (`uw / uh`) while scaling each table evenly by its own `layout.json` proportions.

---

## 4. Build Usage (External Masters Archive)

Large 2K/4K masters live outside git so the public repository stays lean. Rebuild all interface exports and previews by passing `--masters-dir`:

```bash
python tools/art/interface/build_interface.py --masters-dir <masters-dir>
```
