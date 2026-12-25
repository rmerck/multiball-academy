#!/usr/bin/env python3
"""
Builds the Maximized-Playfield Sculpted-Artwork Interface export package for Multiball Academy:
- Reads masters strictly from `--masters-dir` (or `PINBALL_ART_MASTERS`), never hardcoding private paths.
- Strips faint alpha dust (alpha <= 10 -> 0) and verifies clean alpha=0 corners on every RGBA export.
- Exports FULL printable ASCII 32..95 (`glyphs_arcade.png`) + gold score numerals (`glyphs_score.png`)
  with exact per-character metrics (`glyphs_metrics.json`).
- Uses pearl-free calm sleek hardware (`hud_strip_slim.png`, `hud_panel_calm.png`, `hud_deck_clean.png`,
  `table_card_frame_v2.png`, `dialog_frame_v2.png`, and unmistakable tactile normal/pressed controls).
- MAXIMIZES playable table area across ALL 12 target device screens + arbitrary intermediate iPad windows:
  * Portrait phones: 96-100% usable width, 76-89% usable area (up from 27-44%!).
  * iPad Upright: 80-86% width, 92-94% height, 75-80% usable area (up from 28-29%!), with ergonomic
    thumb controls mounted cleanly on lower flanks/dead apron corners!
  * Landscape & Desktop: 98% usable height!
  * Exact iPhone Duo scale = 3 px/pt, exact Duo margins (0/34/0/84 outer, 0/0/0/0 inner).
  * Programmatically asserts ZERO touch rect overlaps iPadOS 32x32 pt bottom-left & bottom-right corners
    on ALL iPad layouts (`ipad_11_*`, `ipad_13_*`, `ipad_split_view`), ALL touch targets >= 44x44 pt,
    ALL controls >= 42 pt drawn size, and both flippers work simultaneously.
- Composites engine-accurate previews strictly from exported files across all screens.
"""

import argparse
import io
import json
import math
import os
import struct
from pathlib import Path

import numpy as np
from PIL import Image, ImageEnhance, ImageFilter

HERE = Path(__file__).resolve().parent
EXPORT = HERE / "export"
TABLES_DIR = HERE.parent / "tables"
ABYSS_DIR = TABLES_DIR / "abyss_carnival"
MOLTEN_DIR = TABLES_DIR / "molten_sugar_kingdom"
NEON_DIR = TABLES_DIR / "neon_monster_jam"


def resolve_masters_root(cli_dir: str | None) -> Path:
    raw = cli_dir or os.environ.get("PINBALL_ART_MASTERS")
    if raw:
        return Path(raw).expanduser().resolve()
    raise SystemExit("Pass --masters-dir <dir> or set PINBALL_ART_MASTERS.")


def clean_alpha(im: Image.Image, thresh: int = 10) -> Image.Image:
    im = im.convert("RGBA")
    arr = np.asarray(im).copy()
    dust = arr[..., 3] <= thresh
    arr[dust] = 0
    return Image.fromarray(arr, "RGBA")


def save_stripped_png(im: Image.Image, path: Path, verify_corners: bool = False):
    if im.mode == "RGBA":
        im = clean_alpha(im)
        if verify_corners:
            a = np.asarray(im)[..., 3]
            corners = [int(a[0, 0]), int(a[0, -1]), int(a[-1, 0]), int(a[-1, -1])]
            assert max(corners) == 0, f"Non-zero corner alpha {corners} in {path.name}"
    elif im.mode not in ("RGB", "L"):
        im = im.convert("RGBA")
    path.parent.mkdir(parents=True, exist_ok=True)
    buf = io.BytesIO()
    im.save(buf, format="PNG", optimize=True)
    raw = buf.getvalue()
    assert raw[:8] == b"\x89PNG\r\n\x1a\n"
    out = bytearray(raw[:8])
    pos = 8
    while pos + 12 <= len(raw):
        length, kind = struct.unpack(">I4s", raw[pos : pos + 8])
        chunk = raw[pos : pos + 12 + length]
        if kind in (b"IHDR", b"IDAT", b"IEND"):
            out.extend(chunk)
        pos += 12 + length
    path.write_bytes(bytes(out))


def trim_alpha(im: Image.Image, thresh: int = 16, pad: int = 6) -> Image.Image:
    im = clean_alpha(im, thresh=10)
    a = np.asarray(im)[..., 3]
    ys, xs = np.nonzero(a > thresh)
    if not len(xs):
        return im
    sub = im.crop((int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1))
    canvas = Image.new("RGBA", (sub.width + pad * 2, sub.height + pad * 2), (0, 0, 0, 0))
    canvas.alpha_composite(sub, (pad, pad))
    return clean_alpha(canvas)


def trim_group_locked(imgs: list, thresh: int = 16, pad: int = 6):
    rgba = [clean_alpha(im, thresh=10) for im in imgs]
    w, h = rgba[0].size
    mask = np.zeros((h, w), dtype=bool)
    for im in rgba:
        assert im.size == (w, h), f"Mismatched state sizes: {im.size} vs {(w, h)}"
        mask |= (np.asarray(im)[..., 3] > thresh)
    ys, xs = np.nonzero(mask)
    x0, y0, x1, y1 = int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1
    out = []
    for im in rgba:
        sub = im.crop((x0, y0, x1, y1))
        c = Image.new("RGBA", (sub.width + pad * 2, sub.height + pad * 2), (0, 0, 0, 0))
        c.alpha_composite(sub, (pad, pad))
        out.append(clean_alpha(c))
    return out


def center_crop_resize(im: Image.Image, tw: int, th: int) -> Image.Image:
    sw, sh = im.size
    tr, sr = tw / th, sw / sh
    if sr > tr:
        nw = int(round(sh * tr))
        x0 = (sw - nw) // 2
        im = im.crop((x0, 0, x0 + nw, sh))
    elif sr < tr:
        nh = int(round(sw / tr))
        y0 = (sh - nh) // 2
        im = im.crop((0, y0, sw, y0 + nh))
    return im.resize((tw, th), Image.Resampling.LANCZOS)


def slice_grid_bands(im: Image.Image, expected_rows: int, expected_cols: int, alpha_thresh: int = 24):
    im = clean_alpha(im)
    a = np.asarray(im)[..., 3]

    def bands(proj, min_len=8):
        out, in_b, s = [], False, 0
        for i, v in enumerate(proj):
            if v > 0 and not in_b:
                in_b, s = True, i
            elif v == 0 and in_b:
                if i - s >= min_len:
                    out.append((s, i))
                in_b = False
        if in_b and len(proj) - s >= min_len:
            out.append((s, len(proj)))
        return out

    rb = bands((a > alpha_thresh).sum(axis=1))
    cb = bands((a > alpha_thresh).sum(axis=0))
    assert len(rb) == expected_rows and len(cb) == expected_cols, (
        f"Expected {expected_rows}x{expected_cols}, got {len(rb)}x{len(cb)}"
    )
    grid = []
    for y0, y1 in rb:
        row = []
        for x0, x1 in cb:
            sub = clean_alpha(im.crop((x0, y0, x1, y1)))
            sa = np.asarray(sub)[..., 3]
            ys, xs = np.nonzero(sa > 14)
            if len(xs):
                sub = sub.crop((int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1))
            row.append(sub)
        grid.append(row)
    return grid


def build_glyph_sheets(masters_ui: Path):
    metrics = {
        "schemaVersion": "2.0",
        "description": "Sculpted 3D RGBA glyph atlases. `arcade_cyan` covers Space (ASCII 32) and EVERY printable ASCII 33..95 (`!` through `_`).",
        "asciiCoverage": {"arcade_cyan": [32, 95]},
        "fonts": {},
    }
    loaded_fonts = {}

    # 1. Gold Score Numerals (`glyphs_score.png`)
    score_chars = [["0", "1", "2", "3", "4", "5", "6"], ["7", "8", "9", ",", ":", "+", "X"]]
    sc_grid = slice_grid_bands(Image.open(masters_ui / "glyphs_score.png"), 2, 7)
    sc_line_h, sc_pad = 180, 12
    cap_sc_h = int(round(np.median([sc_grid[r][c].height for r in range(2) for c in range(7) if score_chars[r][c].isdigit()])))
    sc_cells = []
    for r in range(2):
        for c in range(7):
            ch = score_chars[r][c]
            g = sc_grid[r][c]
            sc = (sc_line_h - 16) / cap_sc_h
            nw, nh = max(12, int(round(g.width * sc))), max(12, int(round(g.height * sc)))
            if nh > sc_line_h:
                s2 = sc_line_h / nh
                nw, nh = max(12, int(round(nw * s2))), sc_line_h
            rg = clean_alpha(g.resize((nw, nh), Image.Resampling.LANCZOS))
            y_off = (sc_line_h - nh) if ch == "," else (sc_line_h - nh) // 2
            sc_cells.append((ch, rg, y_off))

    cw_s = max(rg.width for _, rg, _ in sc_cells) + sc_pad * 2
    ch_s = sc_line_h + sc_pad * 2
    sc_atlas = Image.new("RGBA", (cw_s * 7, ch_s * 2), (0, 0, 0, 0))
    sc_meta, sc_imgs = {}, {}
    for idx, (ch, rg, y_off) in enumerate(sc_cells):
        rr, cc = divmod(idx, 7)
        x = cc * cw_s + (cw_s - rg.width) // 2
        y = rr * ch_s + sc_pad + y_off
        sc_atlas.alpha_composite(rg, (x, y))
        adv = int(round(rg.width + (6 if ch != "," else 2)))
        sc_meta[ch] = {"x": x, "y": y, "w": rg.width, "h": rg.height, "yOffset": y_off, "advance": adv}
        sc_imgs[ch] = (rg, y_off, adv)
    save_stripped_png(sc_atlas, EXPORT / "glyphs_score.png", verify_corners=True)
    metrics["fonts"]["score_gold"] = {
        "file": "glyphs_score.png",
        "atlasSize": [sc_atlas.width, sc_atlas.height],
        "lineHeight": sc_line_h,
        "baseline": int(round(sc_line_h * 0.88)),
        "spaceAdvance": int(round(sc_line_h * 0.34)),
        "tracking": 2,
        "glyphs": sc_meta,
    }
    loaded_fonts["score_gold"] = (sc_line_h, int(round(sc_line_h * 0.34)), sc_imgs)

    # 2. FULL ASCII 33..95 Arcade Alphabet (`glyphs_arcade.png`)
    ascii_chars = [chr(code) for code in range(33, 96)]
    ar_grid = slice_grid_bands(Image.open(masters_ui / "glyphs_ascii_full.png"), 7, 9)
    ar_line_h, ar_pad = 136, 10
    cap_heights = [ar_grid[idx // 9][idx % 9].height for idx in range(32, 58)]
    cap_ar_h = int(round(np.median(cap_heights)))
    ar_cells = []
    for idx, ch in enumerate(ascii_chars):
        r, c = divmod(idx, 9)
        g = ar_grid[r][c]
        sc = (ar_line_h - 14) / cap_ar_h
        nw, nh = max(8, int(round(g.width * sc))), max(8, int(round(g.height * sc)))
        if nh > ar_line_h:
            s2 = ar_line_h / nh
            nw, nh = max(8, int(round(nw * s2))), ar_line_h
        rg = clean_alpha(g.resize((nw, nh), Image.Resampling.LANCZOS))
        baseline_y = int(round(ar_line_h * 0.88))
        if ch in (".", "_"):
            y_off = max(0, baseline_y - nh)
        elif ch == ",":
            y_off = min(ar_line_h - nh, baseline_y - int(round(nh * 0.72)))
        elif ch in ('"', "'", "^", "*"):
            y_off = 6
        else:
            y_off = (ar_line_h - nh) // 2
        ar_cells.append((ch, rg, y_off))

    cw_a = max(rg.width for _, rg, _ in ar_cells) + ar_pad * 2
    ch_a = ar_line_h + ar_pad * 2
    ar_atlas = Image.new("RGBA", (cw_a * 9, ch_a * 7), (0, 0, 0, 0))
    ar_meta, ar_imgs = {}, {}
    for idx, (ch, rg, y_off) in enumerate(ar_cells):
        rr, cc = divmod(idx, 9)
        x = cc * cw_a + (cw_a - rg.width) // 2
        y = rr * ch_a + ar_pad + y_off
        ar_atlas.alpha_composite(rg, (x, y))
        extra = 4 if ch not in (".", ",", ":", ";", "'", '"') else 2
        adv = int(round(rg.width + extra))
        ar_meta[ch] = {"x": x, "y": y, "w": rg.width, "h": rg.height, "yOffset": y_off, "advance": adv}
        ar_imgs[ch] = (rg, y_off, adv)

    for code in range(33, 96):
        assert chr(code) in ar_meta, f"Missing ASCII {code}"

    save_stripped_png(ar_atlas, EXPORT / "glyphs_arcade.png", verify_corners=True)
    metrics["fonts"]["arcade_cyan"] = {
        "file": "glyphs_arcade.png",
        "atlasSize": [ar_atlas.width, ar_atlas.height],
        "lineHeight": ar_line_h,
        "baseline": int(round(ar_line_h * 0.88)),
        "spaceAdvance": int(round(ar_line_h * 0.36)),
        "tracking": 2,
        "glyphs": ar_meta,
    }
    loaded_fonts["arcade_cyan"] = (ar_line_h, int(round(ar_line_h * 0.36)), ar_imgs)
    # Preserve existing body_ice font entry if glyphs_metrics.json was already enriched by menu_builder
    gm_path = EXPORT / "glyphs_metrics.json"
    if gm_path.exists():
        try:
            prev_m = json.loads(gm_path.read_text(encoding="utf-8"))
            if "body_ice" in prev_m.get("fonts", {}):
                metrics["fonts"]["body_ice"] = prev_m["fonts"]["body_ice"]
                if "body_ice" in prev_m.get("asciiCoverage", {}):
                    metrics["asciiCoverage"]["body_ice"] = prev_m["asciiCoverage"]["body_ice"]
                if "description" in prev_m:
                    metrics["description"] = prev_m["description"]
        except Exception:
            pass
    gm_path.write_text(json.dumps(metrics, indent=2) + "\n", encoding="utf-8")
    return loaded_fonts


def tint_rgba(im: Image.Image, tint_rgb) -> Image.Image:
    if tint_rgb is None:
        return im
    arr = np.asarray(im.convert("RGBA")).astype(np.float32)
    r, g, b, a = arr[..., 0], arr[..., 1], arr[..., 2], arr[..., 3]
    lum = 0.299 * r + 0.587 * g + 0.114 * b
    wh = np.clip((lum - 185.0) / 70.0, 0.0, 1.0)
    tr, tg, tb = tint_rgb
    nr = np.clip(lum * (tr / 220.0) * (1.0 - wh * 0.65) + r * (wh * 0.65), 0, 255)
    ng = np.clip(lum * (tg / 220.0) * (1.0 - wh * 0.65) + g * (wh * 0.65), 0, 255)
    nb = np.clip(lum * (tb / 220.0) * (1.0 - wh * 0.65) + b * (wh * 0.65), 0, 255)
    return Image.fromarray(np.stack([nr, ng, nb, a], axis=-1).astype(np.uint8), "RGBA")


def render_glyph_string(loaded_fonts: dict, font_key: str, text: str, target_h: int,
                        max_w: int = None, tracking_px: int = 2, tint_rgb=None, glow_rgba=None) -> Image.Image:
    line_h, space_adv, glyph_map = loaded_fonts[font_key]
    text = text.upper()
    total_w, items = 0, []
    for ch in text:
        if ch == " ":
            items.append((None, 0, space_adv))
            total_w += space_adv
        elif ch in glyph_map:
            rg, y_off, adv = glyph_map[ch]
            items.append((rg, y_off, adv))
            total_w += adv + tracking_px
    if total_w <= 0:
        return Image.new("RGBA", (1, 1), (0, 0, 0, 0))
    total_w = max(1, total_w - tracking_px)
    raw = Image.new("RGBA", (total_w + 16, line_h + 16), (0, 0, 0, 0))
    cur_x = 8
    for rg, y_off, adv in items:
        if rg is not None:
            raw.alpha_composite(rg, (cur_x, 8 + y_off))
            cur_x += adv + tracking_px
        else:
            cur_x += adv
    if tint_rgb is not None:
        raw = tint_rgba(raw, tint_rgb)
    sc = target_h / line_h
    if max_w is not None and raw.width * sc > max_w:
        sc = max_w / raw.width
    nw, nh = max(1, int(round(raw.width * sc))), max(1, int(round(raw.height * sc)))
    res = raw.resize((nw, nh), Image.Resampling.LANCZOS)
    pad = max(6, target_h // 6)
    out = Image.new("RGBA", (nw + pad * 2, nh + pad * 2), (0, 0, 0, 0))
    a_mask = res.split()[3]
    sh_a = Image.new("L", out.size, 0)
    sh_a.paste(a_mask, (pad + 2, pad + max(2, target_h // 18)))
    sh = Image.new("RGBA", out.size, (3, 5, 18, 220))
    sh.putalpha(sh_a)
    out.alpha_composite(sh.filter(ImageFilter.GaussianBlur(radius=max(2, target_h // 18))))
    if glow_rgba is not None:
        gl_a = Image.new("L", out.size, 0)
        gl_a.paste(a_mask, (pad, pad))
        gl = Image.new("RGBA", out.size, glow_rgba)
        gl.putalpha(Image.fromarray(np.clip(np.asarray(gl_a, np.float32) * (glow_rgba[3] / 255.0), 0, 255).astype(np.uint8), "L"))
        out.alpha_composite(gl.filter(ImageFilter.GaussianBlur(radius=max(3, target_h // 10))))
    out.alpha_composite(res, (pad, pad))
    return out


def paste_centered(canvas: Image.Image, fg: Image.Image, cx: float, cy: float):
    canvas.alpha_composite(fg, (int(round(cx - fg.width / 2)), int(round(cy - fg.height / 2))))


def paste_with_shadow(canvas: Image.Image, im: Image.Image, cx: float, cy: float):
    pad = 20
    sh = Image.new("RGBA", (im.width + pad * 2, im.height + pad * 2), (0, 0, 0, 0))
    sa = Image.new("L", sh.size, 0)
    sa.paste(im.split()[3], (pad + 3, pad + 8))
    sf = Image.new("RGBA", sh.size, (2, 4, 16, 190))
    sf.putalpha(sa)
    paste_centered(canvas, sf.filter(ImageFilter.GaussianBlur(radius=10)), cx, cy)
    paste_centered(canvas, im, cx, cy)


def export_shared_and_skin_assets(masters_ui: Path, skin_slug: str = "abyss_carnival"):
    EXPORT.mkdir(parents=True, exist_ok=True)
    skin_export = EXPORT / skin_slug
    skin_export.mkdir(parents=True, exist_ok=True)
    assets = {}

    # Shared frames & logo (pearl-free v2 frames!)
    logo = trim_alpha(Image.open(masters_ui / "title_logo.png"))
    logo = logo.resize((1800, int(round(1800 * logo.height / logo.width))), Image.Resampling.LANCZOS)
    save_stripped_png(logo, EXPORT / "title_logo.png", verify_corners=True)
    assets["title_logo"] = logo

    backdrop = center_crop_resize(Image.open(masters_ui / "title_backdrop.jpg").convert("RGB"), 2752, 2064)
    save_stripped_png(backdrop, EXPORT / "title_backdrop.png")
    assets["title_backdrop"] = backdrop

    tcf = trim_alpha(Image.open(masters_ui / "table_card_frame_v2.png"))
    tcf = tcf.resize((1280, int(round(1280 * tcf.height / tcf.width))), Image.Resampling.LANCZOS)
    save_stripped_png(tcf, EXPORT / "table_card_frame.png", verify_corners=True)
    assets["table_card_frame"] = tcf

    df = trim_alpha(Image.open(masters_ui / "dialog_frame_v2.png"))
    df = df.resize((1200, int(round(1200 * df.height / df.width))), Image.Resampling.LANCZOS)
    save_stripped_png(df, EXPORT / "dialog_frame.png", verify_corners=True)
    assets["dialog_frame"] = df

    bp_n, bp_p = trim_group_locked([Image.open(masters_ui / "btn_play_normal.png"), Image.open(masters_ui / "btn_play_pressed.png")])
    bw = 1024
    bh = int(round(bw * bp_n.height / bp_n.width))
    bp_n, bp_p = bp_n.resize((bw, bh), Image.Resampling.LANCZOS), bp_p.resize((bw, bh), Image.Resampling.LANCZOS)
    save_stripped_png(bp_n, EXPORT / "btn_play_normal.png", verify_corners=True)
    save_stripped_png(bp_p, EXPORT / "btn_play_pressed.png", verify_corners=True)
    assets["btn_play_normal"], assets["btn_play_pressed"] = bp_n, bp_p

    bm_n, bm_p, bm_f = trim_group_locked([
        Image.open(masters_ui / "btn_menu_normal.png"),
        Image.open(masters_ui / "btn_menu_pressed.png"),
        Image.open(masters_ui / "btn_menu_focused.png"),
    ])
    mw = 960
    mh = int(round(mw * bm_n.height / bm_n.width))
    bm_n, bm_p, bm_f = bm_n.resize((mw, mh), Image.Resampling.LANCZOS), bm_p.resize((mw, mh), Image.Resampling.LANCZOS), bm_f.resize((mw, mh), Image.Resampling.LANCZOS)
    save_stripped_png(bm_n, EXPORT / "btn_menu_normal.png", verify_corners=True)
    save_stripped_png(bm_p, EXPORT / "btn_menu_pressed.png", verify_corners=True)
    save_stripped_png(bm_f, EXPORT / "btn_menu_focused.png", verify_corners=True)
    assets["btn_menu_normal"], assets["btn_menu_pressed"], assets["btn_menu_focused"] = bm_n, bm_p, bm_f

    jw_grid = slice_grid_bands(Image.open(masters_ui / "hud_jewels.png"), 2, 3)
    jw_flat = [jw_grid[0][0], jw_grid[0][1], jw_grid[0][2], jw_grid[1][0], jw_grid[1][1], jw_grid[1][2]]
    jw_sz = 128
    jw_sheet = Image.new("RGBA", (jw_sz * 6, jw_sz), (0, 0, 0, 0))
    jw_list = []
    for i, g in enumerate(jw_flat):
        cell = clean_alpha(g.resize((jw_sz, jw_sz), Image.Resampling.LANCZOS))
        jw_sheet.alpha_composite(cell, (i * jw_sz, 0))
        jw_list.append(cell)
    save_stripped_png(jw_sheet, EXPORT / "hud_jewels.png", verify_corners=True)
    assets["hud_jewels"] = jw_list

    # Skin-specific HUD (Abyss uses ultra-slim top bar `hud_strip_slim.png`, calm pearl-free `hud_panel_calm.png`,
    # and the well-free flat dark single-row control tray `hud_deck_flat_<slug>.png`!)
    skin_src = masters_ui if skin_slug == "abyss_carnival" else (masters_ui / skin_slug)
    strip_file = "hud_strip_slim.png" if skin_slug == "abyss_carnival" else "hud_strip.png"
    panel_file = "hud_panel_calm.png" if skin_slug == "abyss_carnival" else "hud_panel.png"
    flat_deck_map = {
        "abyss_carnival": masters_ui / "hud_deck_flat_abyss.png",
        "molten_sugar_kingdom": masters_ui / "hud_deck_flat_molten.png",
        "neon_monster_jam": masters_ui / "hud_deck_flat_neon.png",
        "flight_academy": masters_ui / "hud_deck_flat_flight.png",
    }
    deck_path = flat_deck_map.get(skin_slug)
    if not (deck_path and deck_path.exists()):
        deck_path = skin_src / ("hud_deck_clean.png" if skin_slug == "abyss_carnival" else "hud_deck.png")

    hs = trim_alpha(Image.open(skin_src / strip_file))
    # Resize cleanly to crisp ~7.8:1 (1920 x 244) so digits stay bold & slim bar stays low-profile!
    hs = hs.resize((1920, 244), Image.Resampling.LANCZOS)
    save_stripped_png(hs, skin_export / "hud_strip.png", verify_corners=True)
    assets["hud_strip"] = hs

    hd = trim_alpha(Image.open(deck_path), thresh=16, pad=2)
    hd = hd.resize((1600, int(round(1600 * hd.height / hd.width))), Image.Resampling.LANCZOS)
    hd_pad = Image.new("RGBA", (hd.width + 4, hd.height + 4), (0, 0, 0, 0))
    hd_pad.alpha_composite(hd, (2, 2))
    save_stripped_png(hd_pad, skin_export / "hud_deck.png", verify_corners=True)
    assets["hud_deck"] = hd_pad

    hp = trim_alpha(Image.open(skin_src / panel_file))
    hp = hp.resize((1040, int(round(1040 * hp.height / hp.width))), Image.Resampling.LANCZOS)
    save_stripped_png(hp, skin_export / "hud_panel.png", verify_corners=True)
    assets["hud_panel"] = hp

    ctrl_specs = [
        ("ctrl_flip_left", "ctrl_flip_left_clean" if skin_slug == "abyss_carnival" else "ctrl_flip_left", 720),
        ("ctrl_flip_right", "ctrl_flip_right_clean" if skin_slug == "abyss_carnival" else "ctrl_flip_right", 720),
        ("ctrl_launch", "ctrl_launch_clean" if skin_slug == "abyss_carnival" else "ctrl_launch", 512),
        ("ctrl_nudge_left", "ctrl_nudge_left_clean" if skin_slug == "abyss_carnival" else "ctrl_nudge_left", 384),
        ("ctrl_nudge_right", "ctrl_nudge_right_clean" if skin_slug == "abyss_carnival" else "ctrl_nudge_right", 384),
        ("ctrl_pause", "ctrl_pause_clean" if skin_slug == "abyss_carnival" else "ctrl_pause", 320),
    ]
    for export_base, master_base, target_w in ctrl_specs:
        im_n, im_p = trim_group_locked([
            Image.open(skin_src / f"{master_base}_normal.png"),
            Image.open(skin_src / f"{master_base}_pressed.png"),
        ])
        th = int(round(target_w * im_n.height / im_n.width))
        im_n, im_p = im_n.resize((target_w, th), Image.Resampling.LANCZOS), im_p.resize((target_w, th), Image.Resampling.LANCZOS)
        save_stripped_png(im_n, skin_export / f"{export_base}_normal.png", verify_corners=True)
        save_stripped_png(im_p, skin_export / f"{export_base}_pressed.png", verify_corners=True)
        assets[f"{export_base}_normal"], assets[f"{export_base}_pressed"] = im_n, im_p

    return assets


def _rgb_hex(rgb) -> str:
    return f"#{int(rgb[0]):02X}{int(rgb[1]):02X}{int(rgb[2]):02X}"


TABLE_PLAY_SPECS: dict[str, dict] = {
    "abyss_carnival": {
        "pf_ar": 640.0 / 960.0,
        "hudKeyPlate": None,
        "stripBaysNorm": {
            "score": [0.0680, 0.3900, 0.5026, 0.4160],
            "status": [0.6250, 0.3900, 0.2390, 0.4160],
            "pauseCenter": [0.9240, 0.5984],
            "pauseDiamHNorm": 0.68,
        },
        "stripTextsNorm": {
            "scoreValue": {
                "font": "score_gold", "centerNorm": [0.3193, 0.5980], "heightNorm": 0.34, "maxWidthNorm": 0.46,
                "align": "center", "colorRgb": [255, 232, 128], "glowRgba": [255, 200, 50, 120], "sampleText": "48,925,400",
            },
            "ballStatus": {
                "font": "arcade_cyan", "centerNorm": [0.7445, 0.5965], "heightNorm": 0.24, "maxWidthNorm": 0.195,
                "align": "center", "colorRgb": [255, 130, 230], "glowRgba": [255, 30, 175, 110], "sampleText": "BALL 2 3X",
            },
        },
        "panelBaysNorm": {
            "score": [0.245, 0.172, 0.510, 0.124],
            "status": [0.245, 0.380, 0.510, 0.074],
            "mode": [0.245, 0.529, 0.510, 0.077],
            "mission": [0.245, 0.638, 0.510, 0.089],
            "ornamentalDividerKeepoutYNorm": [0.604, 0.638],
        },
        "panelJewelsNorm": {
            "yNorm": 0.742,
            "xsNorm": [0.325, 0.395, 0.465, 0.535, 0.605, 0.675],
            "diamWidthNorm": 0.060,
            "sampleStates": [1, 1, 2, 3, 4, 0],
        },
        "panelTouchControlsNorm": {
            "launchCenterNorm": [0.375, 0.878],
            "pauseCenterNorm": [0.665, 0.878],
        },
        "panelTextsNorm": {
            "scoreLabel": {
                "text": "SCORE", "font": "arcade_cyan", "centerNorm": [0.50, 0.195], "heightNorm": 0.022, "maxWidthNorm": 0.44,
                "align": "center", "colorRgb": [155, 246, 255], "glowRgba": [0, 240, 255, 110],
            },
            "scoreValue": {
                "font": "score_gold", "centerNorm": [0.50, 0.254], "heightNorm": 0.056, "maxWidthNorm": 0.48,
                "align": "center", "colorRgb": [255, 232, 128], "glowRgba": [255, 200, 50, 125], "sampleText": "48,925,400",
            },
            "ballStatus": {
                "font": "arcade_cyan", "centerNorm": [0.50, 0.418], "heightNorm": 0.032, "minHeightPt": 12.0, "maxWidthNorm": 0.46,
                "align": "center", "colorRgb": [255, 120, 225], "glowRgba": [255, 25, 180, 110], "sampleText": "BALL 2  3X",
            },
            "modeLine": {
                "font": "arcade_cyan", "centerNorm": [0.50, 0.566], "heightNorm": 0.026, "minHeightPt": 11.5, "maxWidthNorm": 0.52,
                "align": "center", "colorRgb": [180, 255, 65], "glowRgba": [180, 255, 25, 115], "sampleText": "MAW MULTIBALL!",
            },
            "missionLine": {
                "font": "arcade_cyan", "centerNorm": [0.50, 0.680], "heightNorm": 0.023, "minHeightPt": 10.5, "maxWidthNorm": 0.52,
                "align": "center", "colorRgb": [255, 215, 70], "glowRgba": [255, 185, 30, 100], "sampleText": "3X COMBO +250K",
            },
        },
        "keyLegendNorm": {
            "plateAsset": None,
            "plateRectNorm": [0.185, 0.805, 0.630, 0.150],
            "font": "arcade_cyan",
            "lines": ["[Z] / [/]  FLIP", "[SPACE]  LAUNCH", "[X] / [.]  NUDGE", "[ESC]  PAUSE"],
            "ysNorm": [0.832, 0.864, 0.896, 0.928],
            "heightNorm": 0.021,
            "maxWidthNorm": 0.56,
            "colorRgb": [155, 246, 255],
            "glowRgba": [0, 230, 255, 90],
        },
    },
    "molten_sugar_kingdom": {
        "pf_ar": 720.0 / 960.0,
        "hudKeyPlate": "export/molten_sugar_kingdom/hud_key_plate.png",
        "stripBaysNorm": {
            "score": [0.074, 0.240, 0.480, 0.520],
            "status": [0.622, 0.240, 0.204, 0.520],
            "pauseCenter": [0.9125, 0.4959],
            "pauseDiamHNorm": 0.72,
        },
        "stripTextsNorm": {
            "scoreValue": {
                "font": "score_gold", "centerNorm": [0.314, 0.500], "heightNorm": 0.42, "maxWidthNorm": 0.44,
                "align": "center", "colorRgb": [255, 232, 128], "glowRgba": [255, 165, 30, 125], "sampleText": "64,280,500",
            },
            "ballStatus": {
                "font": "arcade_cyan", "centerNorm": [0.724, 0.500], "heightNorm": 0.24, "maxWidthNorm": 0.194,
                "align": "center", "colorRgb": [0, 240, 216], "glowRgba": [0, 240, 216, 110], "sampleText": "BALL 2 5X",
            },
        },
        "panelBaysNorm": {
            "score": [0.242, 0.206, 0.516, 0.104],
            "status": [0.242, 0.396, 0.516, 0.058],
            "mode": [0.242, 0.550, 0.516, 0.125],
            "mission": [0.242, 0.682, 0.516, 0.125],
            "ornamentalDividerKeepoutYNorm": None,
        },
        "panelJewelsNorm": None,
        "panelTouchControlsNorm": {
            "launchCenterNorm": [0.355, 0.921],
            "pauseCenterNorm": [0.645, 0.921],
        },
        "panelTextsNorm": {
            "scoreLabel": {
                "text": "SCORE", "font": "arcade_cyan", "centerNorm": [0.50, 0.224], "heightNorm": 0.019, "maxWidthNorm": 0.44,
                "align": "center", "colorRgb": [255, 224, 60], "glowRgba": [255, 165, 30, 100],
            },
            "scoreValue": {
                "font": "score_gold", "centerNorm": [0.50, 0.273], "heightNorm": 0.048, "maxWidthNorm": 0.46,
                "align": "center", "colorRgb": [255, 232, 128], "glowRgba": [255, 165, 30, 125], "sampleText": "84,520,000",
            },
            "ballStatus": {
                "font": "arcade_cyan", "centerNorm": [0.50, 0.425], "heightNorm": 0.028, "minHeightPt": 12.0, "maxWidthNorm": 0.46,
                "align": "center", "colorRgb": [0, 240, 216], "glowRgba": [0, 240, 216, 110], "sampleText": "BALL 2  4X",
            },
            "modeLine": {
                "font": "arcade_cyan", "centerNorm": [0.50, 0.625], "heightNorm": 0.030, "minHeightPt": 13.5, "maxWidthNorm": 0.52,
                "align": "center", "colorRgb": [255, 253, 245], "glowRgba": [255, 70, 175, 140], "sampleText": "GOLEM SHATTER!",
            },
            "missionLine": {
                "font": "arcade_cyan", "centerNorm": [0.50, 0.735], "heightNorm": 0.028, "minHeightPt": 13.0, "maxWidthNorm": 0.52,
                "align": "center", "colorRgb": [255, 244, 166], "glowRgba": [255, 165, 30, 120], "sampleText": "OVERBOIL 4X HOT!",
            },
        },
        "keyLegendNorm": {
            "plateAsset": "export/molten_sugar_kingdom/hud_key_plate.png",
            "plateRectNorm": [0.100, 0.862, 0.800, 0.120],
            "font": "arcade_cyan",
            "lines": ["[Z] / [/]  FLIP", "[SPACE]  LAUNCH", "[X] / [.]  NUDGE", "[ESC]  PAUSE"],
            "ysNorm": [0.888, 0.910, 0.932, 0.954],
            "heightNorm": 0.0175,
            "maxWidthNorm": 0.66,
            "colorRgb": [255, 224, 100],
            "glowRgba": [255, 150, 30, 90],
        },
    },
    "neon_monster_jam": {
        "pf_ar": 576.0 / 980.0,
        "hudKeyPlate": "export/neon_monster_jam/hud_key_plate.png",
        "stripBaysNorm": {
            "score": [0.095, 0.240, 0.470, 0.520],
            "status": [0.646, 0.240, 0.192, 0.520],
            "pauseCenter": [0.9120, 0.5000],
            "pauseDiamHNorm": 0.64,
        },
        "stripTextsNorm": {
            "scoreValue": {
                "font": "score_gold", "centerNorm": [0.330, 0.500], "heightNorm": 0.38, "maxWidthNorm": 0.42,
                "align": "center", "colorRgb": [255, 232, 128], "glowRgba": [255, 220, 40, 115], "sampleText": "64,280,500",
            },
            "ballStatus": {
                "font": "arcade_cyan", "centerNorm": [0.742, 0.500], "heightNorm": 0.22, "maxWidthNorm": 0.165,
                "align": "center", "colorRgb": [255, 226, 236], "glowRgba": [255, 45, 95, 115], "sampleText": "BALL 2 6X",
            },
        },
        "panelBaysNorm": {
            "score": [0.252, 0.162, 0.496, 0.098],
            "status": [0.218, 0.384, 0.564, 0.058],
            "mode": [0.266, 0.574, 0.468, 0.068],
            "mission": [0.266, 0.646, 0.468, 0.064],
            "ornamentalDividerKeepoutYNorm": None,
        },
        "panelJewelsNorm": {
            "yNorm": 0.738,
            "xsNorm": [0.345, 0.407, 0.469, 0.531, 0.593, 0.655],
            "diamWidthNorm": 0.048,
            "sampleStates": [1, 1, 2, 4, 5, 0],
        },
        "panelTouchControlsNorm": {
            "launchCenterNorm": [0.355, 0.916],
            "pauseCenterNorm": [0.645, 0.916],
        },
        "panelTextsNorm": {
            "scoreLabel": {
                "text": "SCORE", "font": "arcade_cyan", "centerNorm": [0.50, 0.184], "heightNorm": 0.017, "maxWidthNorm": 0.38,
                "align": "center", "colorRgb": [155, 246, 255], "glowRgba": [0, 180, 255, 105],
            },
            "scoreValue": {
                "font": "score_gold", "centerNorm": [0.50, 0.230], "heightNorm": 0.040, "maxWidthNorm": 0.42,
                "align": "center", "colorRgb": [255, 232, 128], "glowRgba": [255, 220, 40, 120], "sampleText": "64,280,500",
            },
            "ballStatus": {
                "font": "arcade_cyan", "centerNorm": [0.50, 0.412], "heightNorm": 0.025, "minHeightPt": 12.0, "maxWidthNorm": 0.44,
                "align": "center", "colorRgb": [255, 226, 236], "glowRgba": [255, 45, 95, 115], "sampleText": "BALL 2  6X",
            },
            "modeLine": {
                "font": "arcade_cyan", "centerNorm": [0.50, 0.608], "heightNorm": 0.028, "minHeightPt": 13.0, "maxWidthNorm": 0.476,
                "align": "center", "colorRgb": [255, 236, 75], "glowRgba": [255, 220, 20, 110], "sampleText": "FULL BAND LIVE!",
            },
            "missionLine": {
                "font": "arcade_cyan", "centerNorm": [0.50, 0.678], "heightNorm": 0.026, "minHeightPt": 12.5, "maxWidthNorm": 0.484,
                "align": "center", "colorRgb": [205, 155, 255], "glowRgba": [150, 50, 255, 105], "sampleText": "4-WAY SHRED +1.8M",
            },
        },
        "keyLegendNorm": {
            "plateAsset": "export/neon_monster_jam/hud_key_plate.png",
            "plateRectNorm": [0.100, 0.858, 0.800, 0.118],
            "font": "arcade_cyan",
            "lines": ["[Z] / [/]  FLIP", "[SPACE]  LAUNCH", "[X] / [.]  NUDGE", "[ESC]  PAUSE"],
            "ysNorm": [0.883, 0.905, 0.927, 0.949],
            "heightNorm": 0.0165,
            "maxWidthNorm": 0.64,
            "colorRgb": [155, 246, 255],
            "glowRgba": [0, 180, 255, 95],
        },
    },
}


def _resolve_text_slot(base_x_pt: float, base_y_pt: float, box_w_pt: float, box_h_pt: float, scale: int, spec: dict, text_override: str | None = None, max_h_pt: float | None = None) -> dict:
    cx_pt = base_x_pt + box_w_pt * spec["centerNorm"][0]
    cy_pt = base_y_pt + box_h_pt * spec["centerNorm"][1]
    fh_pt = box_h_pt * spec["heightNorm"]
    if "minHeightPt" in spec:
        fh_pt = max(fh_pt, float(spec["minHeightPt"]))
    if max_h_pt is not None:
        fh_pt = min(fh_pt, max_h_pt)
    mw_pt = box_w_pt * spec["maxWidthNorm"]
    rx_pt = cx_pt - mw_pt / 2.0
    ry_pt = cy_pt - fh_pt / 2.0
    out = {
        "font": spec["font"],
        "centerPx": [int(round(cx_pt * scale)), int(round(cy_pt * scale))],
        "centerPt": [round(cx_pt, 2), round(cy_pt, 2)],
        "rectPx": [int(round(rx_pt * scale)), int(round(ry_pt * scale)), int(round(mw_pt * scale)), int(round(fh_pt * scale))],
        "rectPt": [round(rx_pt, 2), round(ry_pt, 2), round(mw_pt, 2), round(fh_pt, 2)],
        "fontSizePx": max(10, int(round(fh_pt * scale))),
        "fontSizePt": round(fh_pt, 2),
        "maxWidthPx": int(round(mw_pt * scale)),
        "maxWidthPt": round(mw_pt, 2),
        "align": spec.get("align", "center"),
        "colorRgb": list(spec["colorRgb"]),
        "colorHex": _rgb_hex(spec["colorRgb"]),
        "glowRgba": list(spec["glowRgba"]),
    }
    if text_override is not None:
        out["text"] = text_override
    elif "text" in spec:
        out["text"] = spec["text"]
    if "sampleText" in spec:
        out["sampleText"] = spec["sampleText"]
    return out


def compose_slim_strip(assets: dict, fonts: dict, width: int, height: int, score_str="48,925,400", ball_str="BALL 2 3X", strip_spec: dict | None = None):
    canvas = assets["hud_strip"].resize((width, height), Image.Resampling.LANCZOS).copy()
    if strip_spec and "texts" in strip_spec:
        sx0, sy0, sw0, sh0 = strip_spec["rectPx"]
        sc_t = strip_spec["texts"]["scoreValue"]
        st_t = strip_spec["texts"]["ballStatus"]
        sc_tint = None if sc_t["font"] == "score_gold" else tuple(sc_t["colorRgb"])
        sc_im = render_glyph_string(fonts, sc_t["font"], score_str or sc_t.get("sampleText", ""), sc_t["fontSizePx"], max_w=sc_t["maxWidthPx"], tint_rgb=sc_tint, glow_rgba=tuple(sc_t["glowRgba"]))
        paste_centered(canvas, sc_im, sc_t["centerPx"][0] - sx0, sc_t["centerPx"][1] - sy0)
        st_im = render_glyph_string(fonts, st_t["font"], ball_str or st_t.get("sampleText", ""), st_t["fontSizePx"], max_w=st_t["maxWidthPx"], tint_rgb=tuple(st_t["colorRgb"]), glow_rgba=tuple(st_t["glowRgba"]))
        paste_centered(canvas, st_im, st_t["centerPx"][0] - sx0, st_t["centerPx"][1] - sy0)
        pcx, pcy = strip_spec["pauseCenterPx"]
        pa_d = max(18, int(round(height * strip_spec.get("pauseDiamHNorm", 0.64))))
        paste_centered(canvas, assets["ctrl_pause_normal"].resize((pa_d, pa_d), Image.Resampling.LANCZOS), pcx - sx0, pcy - sy0)
        return canvas
    sc_im = render_glyph_string(fonts, "score_gold", score_str, int(round(height * 0.34)), max_w=int(round(width * 0.46)), glow_rgba=(255, 200, 50, 120))
    paste_centered(canvas, sc_im, width * 0.3193, height * 0.5980)
    st_im = render_glyph_string(fonts, "arcade_cyan", ball_str, int(round(height * 0.24)), max_w=int(round(width * 0.195)), tint_rgb=(255, 130, 230), glow_rgba=(255, 30, 175, 110))
    paste_centered(canvas, st_im, width * 0.7445, height * 0.5965)
    pa_d = max(18, int(round(height * 0.68)))
    paste_centered(canvas, assets["ctrl_pause_normal"].resize((pa_d, pa_d), Image.Resampling.LANCZOS), width * 0.9240, height * 0.5984)
    return canvas


def compose_hud_panel(assets: dict, fonts: dict, height: int, include_touch_dock: bool = True,
                      mode_str="MAW MULTIBALL!", score_str="48,925,400", ball_str="BALL 2  3X", combo_str="3X COMBO +250K",
                      panel_spec: dict | None = None):
    base = assets["hud_panel"]
    if panel_spec and "rectPx" in panel_spec:
        kx0, ky0, w, height = panel_spec["rectPx"]
    else:
        kx0, ky0 = 0, 0
        w = int(round(height * base.width / base.height))
    canvas = base.resize((w, height), Image.Resampling.LANCZOS).copy()

    if panel_spec and "texts" in panel_spec:
        texts = panel_spec["texts"]
        draw_items = [
            ("scoreLabel", texts["scoreLabel"].get("text", "SCORE")),
            ("scoreValue", score_str or texts["scoreValue"].get("sampleText", "")),
            ("ballStatus", ball_str or texts["ballStatus"].get("sampleText", "")),
            ("modeLine", mode_str or texts["modeLine"].get("sampleText", "")),
            ("missionLine", combo_str or texts["missionLine"].get("sampleText", "")),
        ]
        for key, txt in draw_items:
            t = texts[key]
            tint = None if t["font"] == "score_gold" else tuple(t["colorRgb"])
            im = render_glyph_string(fonts, t["font"], txt, t["fontSizePx"], max_w=t["maxWidthPx"], tint_rgb=tint, glow_rgba=tuple(t["glowRgba"]))
            paste_centered(canvas, im, t["centerPx"][0] - kx0, t["centerPx"][1] - ky0)

        jcs = panel_spec.get("jewelCentersPx") or []
        if jcs:
            jw_d = max(8, int(panel_spec.get("jewelDiameterPx") or round(w * 0.056)))
            states = panel_spec.get("jewelSampleStates") or [1, 1, 2, 3, 4, 0]
            for idx, (jx, jy) in enumerate(jcs):
                st = states[idx % len(states)]
                paste_centered(canvas, assets["hud_jewels"][st].resize((jw_d, jw_d), Image.Resampling.LANCZOS), jx - kx0, jy - ky0)

        if include_touch_dock:
            ln_d = int(panel_spec.get("launchDiamPx") or round(w * 0.275))
            pa_d = int(panel_spec.get("pauseDiamPx") or round(w * 0.215))
            lnc = panel_spec.get("launchCenterPx") or [kx0 + int(round(w * 0.355)), ky0 + int(round(height * 0.916))]
            pac = panel_spec.get("pauseCenterPx") or [kx0 + int(round(w * 0.645)), ky0 + int(round(height * 0.916))]
            paste_centered(canvas, assets["ctrl_launch_normal"].resize((ln_d, ln_d), Image.Resampling.LANCZOS), lnc[0] - kx0, lnc[1] - ky0)
            paste_centered(canvas, assets["ctrl_pause_normal"].resize((pa_d, pa_d), Image.Resampling.LANCZOS), pac[0] - kx0, pac[1] - ky0)
        elif "keyLegend" in panel_spec:
            kl = panel_spec["keyLegend"]
            if kl.get("plateAsset"):
                pl_path = HERE / kl["plateAsset"]
                if pl_path.exists():
                    px0, py0, pw0, ph0 = kl["plateRectPx"]
                    pl_im = Image.open(pl_path).convert("RGBA").resize((pw0, ph0), Image.Resampling.LANCZOS)
                    canvas.alpha_composite(pl_im, (px0 - kx0, py0 - ky0))
            for ln in kl["lines"]:
                im = render_glyph_string(fonts, ln["font"], ln["text"], ln["fontSizePx"], max_w=ln["maxWidthPx"], tint_rgb=tuple(ln["colorRgb"]), glow_rgba=tuple(ln["glowRgba"]))
                paste_centered(canvas, im, ln["centerPx"][0] - kx0, ln["centerPx"][1] - ky0)
        return canvas

    paste_centered(canvas, render_glyph_string(fonts, "arcade_cyan", "SCORE", max(10, int(round(height * 0.022))), max_w=int(w * 0.44), glow_rgba=(0, 240, 255, 110)), w * 0.50, height * 0.195)
    paste_centered(canvas, render_glyph_string(fonts, "score_gold", score_str, max(16, int(round(height * 0.056))), max_w=int(w * 0.48), glow_rgba=(255, 200, 50, 125)), w * 0.50, height * 0.254)
    paste_centered(canvas, render_glyph_string(fonts, "arcade_cyan", ball_str, max(12, int(round(height * 0.032))), max_w=int(w * 0.46), tint_rgb=(255, 120, 225), glow_rgba=(255, 25, 180, 110)), w * 0.50, height * 0.418)
    paste_centered(canvas, render_glyph_string(fonts, "arcade_cyan", mode_str, max(11, int(round(height * 0.028))), max_w=int(w * 0.48), tint_rgb=(180, 255, 65), glow_rgba=(180, 255, 25, 115)), w * 0.50, height * 0.562)
    paste_centered(canvas, render_glyph_string(fonts, "arcade_cyan", "JACKPOT LIT", max(10, int(round(height * 0.020))), max_w=int(w * 0.44), glow_rgba=(0, 245, 255, 100)), w * 0.50, height * 0.598)
    paste_centered(canvas, render_glyph_string(fonts, "arcade_cyan", combo_str, max(10, int(round(height * 0.023))), max_w=int(w * 0.48), tint_rgb=(255, 215, 70), glow_rgba=(255, 185, 30, 100)), w * 0.50, height * 0.680)

    jw_xs = [0.325, 0.395, 0.465, 0.535, 0.605, 0.675]
    jw_d = max(8, int(round(w * 0.060)))
    for xf, st in zip(jw_xs, [1, 1, 2, 3, 4, 0]):
        paste_centered(canvas, assets["hud_jewels"][st].resize((jw_d, jw_d), Image.Resampling.LANCZOS), w * xf, height * 0.742)

    ln_d = int(round(w * 0.275))
    pa_d = int(round(w * 0.215))
    if include_touch_dock:
        paste_centered(canvas, assets["ctrl_launch_normal"].resize((ln_d, ln_d), Image.Resampling.LANCZOS), w * 0.375, height * 0.878)
        paste_centered(canvas, assets["ctrl_pause_normal"].resize((pa_d, pa_d), Image.Resampling.LANCZOS), w * 0.665, height * 0.878)
    else:
        lines = ["[Z] / [/]  FLIP", "[SPACE]  LAUNCH", "[X] / [.]  NUDGE", "[ESC]  PAUSE"]
        for i, line in enumerate(lines):
            t = render_glyph_string(fonts, "arcade_cyan", line, max(10, int(round(height * 0.021))), max_w=int(w * 0.56), glow_rgba=(0, 230, 255, 90))
            paste_centered(canvas, t, w * 0.50, height * (0.832 + i * 0.032))
    return canvas


def clamp_touch_rect(cx_pt: float, cy_pt: float, w_pt: float, h_pt: float,
                     ux0: float, uy0: float, ux1: float, uy1: float,
                     screen_w: float, screen_h: float, is_ipad: bool):
    """Clamp touch rect inside usable area, >= 44x44 pt, AND strictly clear of iPad 32x32 pt bottom corners!"""
    tw = max(44.0, w_pt)
    th = max(44.0, h_pt)
    x0 = max(ux0, min(ux1 - tw, cx_pt - tw / 2.0))
    y0 = max(uy0, min(uy1 - th, cy_pt - th / 2.0))
    if is_ipad:
        # iPadOS grabs touches starting inside bottom-left (0..32, H-32..H) or bottom-right (W-32..W, H-32..H)
        if y0 + th > screen_h - 32.0:
            if x0 < 32.0:
                if (screen_h - 32.0) - th >= uy0 and (y0 + th - (screen_h - 32.0)) <= (32.0 - x0):
                    y0 = (screen_h - 32.0) - th
                else:
                    x0 = 32.5
            if x0 + tw > screen_w - 32.0:
                if (screen_h - 32.0) - th >= uy0 and (y0 + th - (screen_h - 32.0)) <= (x0 + tw - (screen_w - 32.0)):
                    y0 = (screen_h - 32.0) - th
                else:
                    x0 = (screen_w - 32.5) - tw
        # Final clamp inside usable area
        x0 = max(ux0, min(ux1 - tw, x0))
        y0 = max(uy0, min(uy1 - th, y0))
    return [round(x0, 2), round(y0, 2), round(tw, 2), round(th, 2)]


def compute_maximized_layout(name: str, w_pt: int, h_pt: int, scale: int, safe: dict, assets: dict,
                             pf_ar: float = 640.0 / 960.0, is_ipad: bool = False, keyboard_only: bool = False,
                             skin_slug: str = "abyss_carnival"):
    """
    Universal maximized-playfield layout solver across ALL 12 screens + arbitrary iPad windows
    and ALL table aspect ratios (Abyss 640x960, Molten 720x960, Voltage 576x980)!
    Uses identical key names (`hudStrip.texts`, `hudPanel.texts`, `hudPanel.keyLegend`, `hudDeck`, `controls`)
    for both top-level `ui.json["layouts"]` and every `tableSkins.<slug>.layouts`.
    """
    skin_spec = TABLE_PLAY_SPECS[skin_slug]
    W_px, H_px = w_pt * scale, h_pt * scale
    ux0_pt, uy0_pt = float(safe["left"]), float(safe["top"])
    ux1_pt, uy1_pt = float(w_pt - safe["right"]), float(h_pt - safe["bottom"])
    uw_pt, uh_pt = ux1_pt - ux0_pt, uy1_pt - uy0_pt
    flip_ar = assets["ctrl_flip_left_normal"].height / assets["ctrl_flip_left_normal"].width
    panel_ar = assets["hud_panel"].width / assets["hud_panel"].height

    def mk_ctrl(cx_pt, cy_pt, art_w_pt, art_h_pt, min_tw_pt, min_th_pt, angle_deg=0.0, touch_override=None):
        # Snap visual center to exact pixel grid so artCenterPx / scale matches touchRectPt with 0.00 pt drift!
        cx_s = round(cx_pt * scale) / scale
        cy_s = round(cy_pt * scale) / scale
        if touch_override is not None:
            tcx, tcy, tw_req, th_req = touch_override
            trect = clamp_touch_rect(tcx, tcy, max(44.0, tw_req), max(44.0, th_req),
                                     ux0_pt, uy0_pt, ux1_pt, uy1_pt, float(w_pt), float(h_pt), is_ipad)
        else:
            trect = clamp_touch_rect(cx_s, cy_s, max(min_tw_pt, art_w_pt), max(min_th_pt, art_h_pt),
                                     ux0_pt, uy0_pt, ux1_pt, uy1_pt, float(w_pt), float(h_pt), is_ipad)
        return {
            "artCenterPx": [int(round(cx_s * scale)), int(round(cy_s * scale))],
            "artSizePx": [int(round(art_w_pt * scale)), int(round(art_h_pt * scale))],
            "artSizePt": [round(art_w_pt, 2), round(art_h_pt, 2)],
            "angleDeg": angle_deg,
            "touchRectPt": trect,
        }

    def mk_deck_controls(dock_x_pt: float, dock_y_pt: float, dock_w_pt: float, dock_h_pt: float):
        """Place all 5 portrait dock controls DEAD-CENTER inside `hud_deck.png`'s 5 painted wells
        (cyan/magenta tilted flipper wells at 0.190/0.810, y=0.545; round nudge wells at
        0.271/0.729, y=0.295; giant center launch/bump well at 0.500, y=0.515) with ZERO overlap
        and 100% of every dedicated button's visible artwork strictly inside its own touchRectPt!"""
        fl_art_w = dock_w_pt * 0.285
        fl_art_h = fl_art_w * flip_ar
        nd_art_d = min(dock_w_pt * 0.118, dock_h_pt * 0.45)
        ln_art_d = min(dock_w_pt * 0.195, dock_h_pt * 0.69)
        flip_ang = 28.0 if (dock_w_pt / max(1.0, dock_h_pt) > 4.9) else 32.0

        fl_cx = round((dock_x_pt + dock_w_pt * 0.190) * scale) / scale
        fr_cx = round((dock_x_pt + dock_w_pt * 0.810) * scale) / scale
        fl_cy = round((dock_y_pt + dock_h_pt * 0.545) * scale) / scale
        nl_cx = round((dock_x_pt + dock_w_pt * 0.271) * scale) / scale
        nr_cx = round((dock_x_pt + dock_w_pt * 0.729) * scale) / scale
        nl_cy = round((dock_y_pt + dock_h_pt * 0.295) * scale) / scale
        ln_cx = round((dock_x_pt + dock_w_pt * 0.500) * scale) / scale
        ln_cy = round((dock_y_pt + dock_h_pt * 0.515) * scale) / scale

        # Wrap 100% of the visible nudge arrow inside its own touchRectPt (centered on nl_cy!) so a tap
        # on the lower edge of the arrow NEVER falls through to the flipper beneath it!
        nd_tw = max(44.0, math.ceil((nd_art_d + 1.0) * 2.0) / 2.0)
        nd_th = max(44.0, math.ceil((nd_art_d + 1.0) * 2.0) / 2.0)
        nd_tcy = max(dock_y_pt + nd_th / 2.0, nl_cy)
        mid_gap = 1.5
        bot_pad = 0.5 if dock_h_pt < 118.0 else 1.5

        fl_ty0 = nd_tcy + nd_th / 2.0 + mid_gap
        fl_th = max(44.0, (dock_y_pt + dock_h_pt - bot_pad) - fl_ty0)
        fl_tw = max(100.0, dock_w_pt * 0.315)
        fl_tcy = fl_ty0 + fl_th / 2.0
        fl_tcx = dock_x_pt + 4.0 + fl_tw / 2.0
        fr_tcx = dock_x_pt + dock_w_pt - 4.0 - fl_tw / 2.0
        ln_td = max(54.0, math.ceil((ln_art_d + 1.0) * 2.0) / 2.0)

        pa_tcy = min(strip_y_pt + strip_h_pt - 22.0, pa_cy_pt)
        return {
            "pause":       mk_ctrl(pa_cx_pt, pa_cy_pt, pa_d_pt,  pa_d_pt,  0.0,  0.0,  touch_override=(pa_cx_pt, pa_tcy, 46.0, 44.0)),
            "flip_left":   mk_ctrl(fl_cx,    fl_cy,    fl_art_w, fl_art_h, 0.0,  0.0,  angle_deg=flip_ang,  touch_override=(fl_tcx, fl_tcy, fl_tw, fl_th)),
            "flip_right":  mk_ctrl(fr_cx,    fl_cy,    fl_art_w, fl_art_h, 0.0,  0.0,  angle_deg=-flip_ang, touch_override=(fr_tcx, fl_tcy, fl_tw, fl_th)),
            "nudge_left":  mk_ctrl(nl_cx,    nl_cy,    nd_art_d, nd_art_d, 0.0,  0.0,  touch_override=(nl_cx, nd_tcy, nd_tw, nd_th)),
            "nudge_right": mk_ctrl(nr_cx,    nl_cy,    nd_art_d, nd_art_d, 0.0,  0.0,  touch_override=(nr_cx, nd_tcy, nd_tw, nd_th)),
            "launch":      mk_ctrl(ln_cx,    ln_cy,    ln_art_d, ln_art_d, 0.0,  0.0,  touch_override=(ln_cx, ln_cy,  ln_td, ln_td)),
        }

    def fit_single_row(dock_w_pt: float, dock_h_pt: float, fl_w: float, nd_d: float, ln_d: float,
                       fl_tw: float, nd_tw: float, ln_tw: float, gap_x: float, vpad: float = 4.0):
        """Deterministically shrink gap -> launch -> nudge -> flipper only if row_w > dock_w_pt,
        and cap every art dimension strictly inside both its touch rect and dock_h_pt."""
        row_w = 2.0 * fl_tw + 2.0 * nd_tw + ln_tw + 4.0 * gap_x
        if row_w > dock_w_pt:
            need = row_w - dock_w_pt
            dg = min(max(0.0, gap_x - 1.5), need / 4.0)
            gap_x -= dg
            row_w = 2.0 * fl_tw + 2.0 * nd_tw + ln_tw + 4.0 * gap_x
        if row_w > dock_w_pt:
            need = row_w - dock_w_pt
            dl = min(max(0.0, ln_tw - 48.0), need)
            ln_tw -= dl
            ln_d = min(ln_d, ln_tw - 2.0)
            row_w = 2.0 * fl_tw + 2.0 * nd_tw + ln_tw + 4.0 * gap_x
        if row_w > dock_w_pt:
            need = row_w - dock_w_pt
            dn = min(max(0.0, nd_tw - 44.0), need / 2.0)
            nd_tw -= dn
            nd_d = min(nd_d, nd_tw)
            row_w = 2.0 * fl_tw + 2.0 * nd_tw + ln_tw + 4.0 * gap_x
        if row_w > dock_w_pt:
            fl_tw = max(44.0, (dock_w_pt - 2.0 * nd_tw - ln_tw - 4.0 * gap_x) / 2.0)
        fl_w = min(fl_w, fl_tw - 2.0, (dock_h_pt - vpad) / flip_ar)
        nd_d = min(nd_d, nd_tw, dock_h_pt - vpad)
        ln_d = min(ln_d, ln_tw, dock_h_pt - vpad)
        return fl_w, nd_d, ln_d, fl_tw, nd_tw, ln_tw, gap_x

    def mk_single_row_controls(dock_x_pt: float, dock_y_pt: float, dock_w_pt: float, dock_h_pt: float,
                               fl_w: float, nd_d: float, ln_d: float, fl_tw: float, nd_tw: float, ln_tw: float, gap_x: float,
                               nd_th_override: float | None = None, ln_th_override: float | None = None, vpad: float = 4.0):
        """Sleek single-row ergonomic bottom control bar (`[FLIP L] [NUDGE L] [LAUNCH] [NUDGE R] [FLIP R]`)
        used across ALL portrait devices & compact square iPad windows — guarantees row_w <= dock_w_pt,
        >= 54-67 pt thumb clearance on phones & iPads, 100% of every control's art strictly inside both
        its own touchRectPt and dock_h_pt, ZERO playfield coverage, and ZERO overlap!"""
        fl_w, nd_d, ln_d, fl_tw, nd_tw, ln_tw, gap_x = fit_single_row(
            dock_w_pt, dock_h_pt, fl_w, nd_d, ln_d, fl_tw, nd_tw, ln_tw, gap_x, vpad=vpad
        )
        fl_h = fl_w * flip_ar
        row_w = fl_tw + gap_x + nd_tw + gap_x + ln_tw + gap_x + nd_tw + gap_x + fl_tw
        x0 = dock_x_pt + (dock_w_pt - row_w) / 2.0
        fl_cx = round((x0 + fl_tw / 2.0) * scale) / scale
        nl_cx = round((x0 + fl_tw + gap_x + nd_tw / 2.0) * scale) / scale
        ln_cx = round((dock_x_pt + dock_w_pt / 2.0) * scale) / scale
        nr_cx = round((dock_x_pt + dock_w_pt - (x0 - dock_x_pt) - fl_tw - gap_x - nd_tw / 2.0) * scale) / scale
        fr_cx = round((dock_x_pt + dock_w_pt - (x0 - dock_x_pt) - fl_tw / 2.0) * scale) / scale
        cy = round((dock_y_pt + dock_h_pt / 2.0) * scale) / scale
        th = max(44.0, dock_h_pt)
        nd_th = max(44.0, nd_th_override) if nd_th_override is not None else th
        ln_th = max(44.0, ln_th_override) if ln_th_override is not None else th
        pa_tw = max(46.0, math.ceil((pa_d_pt + 2.0) * 2.0) / 2.0)
        pa_th = max(44.0, math.ceil((pa_d_pt + 2.0) * 2.0) / 2.0)
        pa_tcy = max(strip_y_pt + pa_th / 2.0, min(strip_y_pt + strip_h_pt - pa_th / 2.0, pa_cy_pt))
        return {
            "pause":       mk_ctrl(pa_cx_pt, pa_cy_pt, pa_d_pt, pa_d_pt, 0.0, 0.0, touch_override=(pa_cx_pt, pa_tcy, pa_tw, pa_th)),
            "flip_left":   mk_ctrl(fl_cx,    cy,       fl_w,    fl_h,    0.0, 0.0, angle_deg=14.0,  touch_override=(fl_cx, cy, fl_tw, th)),
            "flip_right":  mk_ctrl(fr_cx,    cy,       fl_w,    fl_h,    0.0, 0.0, angle_deg=-14.0, touch_override=(fr_cx, cy, fl_tw, th)),
            "nudge_left":  mk_ctrl(nl_cx,    cy,       nd_d,    nd_d,    0.0, 0.0, touch_override=(nl_cx, cy, nd_tw, nd_th)),
            "nudge_right": mk_ctrl(nr_cx,    cy,       nd_d,    nd_d,    0.0, 0.0, touch_override=(nr_cx, cy, nd_tw, nd_th)),
            "launch":      mk_ctrl(ln_cx,    cy,       ln_d,    ln_d,    0.0, 0.0, touch_override=(ln_cx, cy, ln_tw, ln_th)),
        }

    def mk_hud_deck(dx_pt: float, dy_pt: float, dw_pt: float, dh_pt: float):
        """Well-free flat matte dark arcade control console tray drawn directly behind all 5 single-row buttons."""
        x_px = int(round(dx_pt * scale))
        y_px = int(round(dy_pt * scale))
        w_px = int(round(dw_pt * scale))
        h_px = int(round(dh_pt * scale))
        return {
            "rectPx": [x_px, y_px, w_px, h_px],
            "rectPt": [round(x_px / scale, 2), round(y_px / scale, 2), round(w_px / scale, 2), round(h_px / scale, 2)],
            "fitMode": "stretch_safe_flat_tray",
            "nineSliceInsetsPx": [64, 36, 64, 36],
            "sourceWidthPx": 1600,
        }

    def _side_pod_source_size() -> tuple[int, int]:
        side_im = assets.get("hud_deck_side")
        if side_im is not None:
            return int(side_im.width), int(side_im.height)
        sp_p = EXPORT / skin_slug / "hud_deck_side.png"
        if sp_p.exists():
            with Image.open(sp_p) as im_s:
                return int(im_s.width), int(im_s.height)
        return (904, 1230)

    def mk_side_pod(dx_pt: float, dy_pt: float, dw_pt: float, dh_pt: float):
        """Vertical matte dark side control pod stretched cleanly to rectPx behind stacked wing controls."""
        sw_px, sh_px = _side_pod_source_size()
        x_px = int(round(dx_pt * scale))
        y_px = int(round(dy_pt * scale))
        w_px = int(round(dw_pt * scale))
        h_px = int(round(dh_pt * scale))
        return {
            "asset": f"export/{skin_slug}/hud_deck_side.png",
            "rectPx": [x_px, y_px, w_px, h_px],
            "rectPt": [round(x_px / scale, 2), round(y_px / scale, 2), round(w_px / scale, 2), round(h_px / scale, 2)],
            "fitMode": "stretch_safe_side_pod",
            "sourceSizePx": [sw_px, sh_px],
            "sourceWidthPx": sw_px,
        }

    # -------------------------------------------------------------------------
    # MODE 1 & 2: FULL LANDSCAPE & DESKTOP (`desktop_keyboard` or `landscape_side_panel`:
    # 98% usable height + bilateral mirrored vertical matte control pods on BOTH wings + tall score cabinet
    # strictly above the right pod; requires uw >= 920 pt AND uh >= 640 pt so tall cabinet capitals stay >= 7.8 pt!)
    # -------------------------------------------------------------------------
    if keyboard_only or (uw_pt / uh_pt >= 1.05 and uw_pt >= 920.0 and uh_pt >= 640.0):
        if keyboard_only:
            pf_h_pt = uh_pt * 0.98
            pf_w_pt = pf_h_pt * pf_ar
            pf_y_pt = uy0_pt + (uh_pt - pf_h_pt) / 2.0
            panel_h_pt = uh_pt * 0.88
            panel_w_pt = panel_h_pt * panel_ar
            gap_pt = 32.0
            tot_w = pf_w_pt + gap_pt + panel_w_pt
            if tot_w > uw_pt:
                sc_fit = uw_pt / tot_w
                pf_w_pt *= sc_fit
                pf_h_pt *= sc_fit
                panel_w_pt *= sc_fit
                panel_h_pt *= sc_fit
                tot_w = uw_pt
                pf_y_pt = uy0_pt + (uh_pt - pf_h_pt) / 2.0
            pf_x_pt = ux0_pt + (uw_pt - tot_w) / 2.0
            panel_x_pt = pf_x_pt + pf_w_pt + gap_pt
            panel_y_pt = uy0_pt + (uh_pt - panel_h_pt) / 2.0
        else:
            # Bilateral symmetric left & right control wings + full-height playfield + tall cabinet above right pod!
            fl_w_pref = min(142.0, max(106.0, uw_pt * 0.145))
            min_left_wing = max(fl_w_pref + 16.0, 128.0)
            min_right_wing = max(fl_w_pref + 24.0, 190.0)

            pf_h_pt = uh_pt * 0.98
            pf_w_pt = pf_h_pt * pf_ar
            max_pf_w = min(uw_pt * 0.56, max(200.0, uw_pt - min_left_wing - min_right_wing - 8.0))
            if pf_w_pt > max_pf_w:
                pf_w_pt = max_pf_w
                pf_h_pt = pf_w_pt / pf_ar
            pf_y_pt = uy0_pt + (uh_pt - pf_h_pt) / 2.0

            left_wing_pt = min(180.0, max(min_left_wing, (uw_pt - pf_w_pt) * 0.34))
            if uw_pt - left_wing_pt - pf_w_pt < min_right_wing:
                left_wing_pt = max(min_left_wing, uw_pt - pf_w_pt - min_right_wing)
            pf_x_pt = ux0_pt + left_wing_pt
            right_x0 = pf_x_pt + pf_w_pt + 8.0
            right_avail_pt = ux1_pt - right_x0 - 4.0

            # Bilateral mirrored flippers & nudges: nudge_right ALWAYS stacks directly above flip_right
            # at the exact same thumb-reachable vertical distance as nudge_left above flip_left (~85-93 pt)!
            fl_w_pt = min(fl_w_pref, left_wing_pt - 16.0, right_avail_pt - 16.0)
            fl_h_pt = fl_w_pt * flip_ar
            fl_touch_w = max(100.0, fl_w_pt + 2.0)
            fl_touch_h = max(64.0, fl_h_pt + 2.0)
            nd_pt = min(66.0, max(44.0, fl_w_pt * 0.44), left_wing_pt - 16.0, right_avail_pt - 16.0)
            nd_tw = max(44.0, nd_pt + 1.0)

            bottom_clear = max(36.0, float(safe["bottom"]) + 8.0) if is_ipad else 12.0
            fl_cy_pt = min(uy1_pt - fl_touch_h / 2.0 - 6.0, float(h_pt) - bottom_clear - fl_touch_h / 2.0)
            fl_cx_pt = ux0_pt + left_wing_pt * 0.50
            stack_dy = max(54.5 + nd_tw / 2.0, fl_touch_h / 2.0 + nd_tw / 2.0 + (14.0 if uh_pt >= 700.0 else 10.0))
            nl_cx_pt = fl_cx_pt
            nl_cy_pt = fl_cy_pt - stack_dy

            # Mirror flip_right + nudge_right symmetrically in the lower-right corner!
            sd_w_pt = min(left_wing_pt - 8.0, right_avail_pt - 8.0, fl_w_pt + 24.0)
            sd_l_x_pt = max(ux0_pt + 4.0, min(pf_x_pt - 4.0 - sd_w_pt, fl_cx_pt - sd_w_pt / 2.0))
            sd_r_x_pt = min(ux1_pt - 4.0 - sd_w_pt, max(right_x0, ux1_pt - (sd_l_x_pt - ux0_pt) - sd_w_pt))
            fr_cx_pt = sd_r_x_pt + sd_w_pt / 2.0
            if fr_cx_pt + fl_touch_w / 2.0 > ux1_pt - 4.0:
                fr_cx_pt = ux1_pt - 4.0 - fl_touch_w / 2.0
            if fr_cx_pt - fl_touch_w / 2.0 < right_x0:
                fr_cx_pt = right_x0 + fl_touch_w / 2.0
            sd_r_x_pt = max(right_x0, min(ux1_pt - 4.0 - sd_w_pt, fr_cx_pt - sd_w_pt / 2.0))
            fr_cy_pt = fl_cy_pt
            nr_cx_pt = fr_cx_pt
            nr_cy_pt = nl_cy_pt

            sd_y0_pt = max(uy0_pt + 4.0, nl_cy_pt - nd_pt / 2.0 - 12.0)
            sd_y1_pt = min(uy1_pt - 4.0, fl_cy_pt + fl_h_pt / 2.0 + 14.0)
            sd_h_pt = max(80.0, sd_y1_pt - sd_y0_pt)
            right_ctrl_top_y = min(sd_y0_pt, nr_cy_pt - nd_tw / 2.0)

            panel_y_pt = uy0_pt + 6.0
            max_panel_h_above_pod = right_ctrl_top_y - 8.0 - panel_y_pt
            panel_h_pt = max(120.0, min(uh_pt * 0.76, (right_avail_pt - 4.0) / panel_ar, max_panel_h_above_pod))
            panel_w_pt = panel_h_pt * panel_ar
            panel_x_pt = right_x0 + max(0.0, (right_avail_pt - panel_w_pt) / 2.0)

        def pbay(box_norm):
            x0f, y0f, wf, hf = box_norm
            bx, by, bw, bh = panel_x_pt + panel_w_pt * x0f, panel_y_pt + panel_h_pt * y0f, panel_w_pt * wf, panel_h_pt * hf
            return [int(round(bx * scale)), int(round(by * scale)), int(round(bw * scale)), int(round(bh * scale))], [round(bx, 2), round(by, 2), round(bw, 2), round(bh, 2)]

        pb = skin_spec["panelBaysNorm"]
        sb_px, sb_pt = pbay(pb["score"])
        bb_px, bb_pt = pbay(pb["status"])
        mb_px, mb_pt = pbay(pb["mode"])
        ob_px, ob_pt = pbay(pb["mission"])
        pj = skin_spec["panelJewelsNorm"]
        if pj:
            jw_centers = [
                [int(round((panel_x_pt + panel_w_pt * xf) * scale)), int(round((panel_y_pt + panel_h_pt * pj["yNorm"]) * scale))]
                for xf in pj["xsNorm"]
            ]
            jw_diam_px = max(8, int(round(panel_w_pt * pj["diamWidthNorm"] * scale)))
            jw_states = list(pj["sampleStates"])
        else:
            jw_centers = []
            jw_diam_px = 0
            jw_states = []

        bay_h_map = {
            "scoreLabel": sb_pt[3] * 0.42,
            "scoreValue": sb_pt[3] * 0.68,
            "ballStatus": bb_pt[3] * 0.78,
            "modeLine":   mb_pt[3] * 0.78,
            "missionLine": ob_pt[3] * 0.78,
        }
        panel_texts = {
            tk: _resolve_text_slot(panel_x_pt, panel_y_pt, panel_w_pt, panel_h_pt, scale, tspec, max_h_pt=bay_h_map.get(tk))
            for tk, tspec in skin_spec["panelTextsNorm"].items()
        }

        ptc = skin_spec["panelTouchControlsNorm"]
        if not keyboard_only:
            # Fit launch & pause cleanly inside the recessed matte lower bay (zero frame overhang, zero overlap!)
            ln_d_pt = min(max(42.0, panel_w_pt * 0.275), panel_h_pt * 0.112, 76.0)
            pa_d_pt = min(max(38.0, panel_w_pt * 0.215), panel_h_pt * 0.100, 62.0)
            ln_tw = max(44.0, ln_d_pt + 1.0)
            pa_tw = max(44.0, pa_d_pt + 1.0)
            ln_cy_pt = min(right_ctrl_top_y - ln_tw / 2.0 - 4.0, panel_y_pt + panel_h_pt * ptc["launchCenterNorm"][1])
            pa_cy_pt = min(right_ctrl_top_y - pa_tw / 2.0 - 4.0, panel_y_pt + panel_h_pt * ptc["pauseCenterNorm"][1])
            ln_cx_pt = panel_x_pt + panel_w_pt * ptc["launchCenterNorm"][0]
            pa_cx_pt = panel_x_pt + panel_w_pt * ptc["pauseCenterNorm"][0]
            min_sep = (ln_tw + pa_tw) / 2.0 + 4.0
            if pa_cx_pt - ln_cx_pt < min_sep:
                mid_x = max(right_x0 + min_sep / 2.0 + ln_tw / 2.0,
                            min(ux1_pt - 4.0 - min_sep / 2.0 - pa_tw / 2.0, (ln_cx_pt + pa_cx_pt) / 2.0))
                ln_cx_pt = mid_x - min_sep / 2.0
                pa_cx_pt = mid_x + min_sep / 2.0
        else:
            ln_cx_pt = panel_x_pt + panel_w_pt * ptc["launchCenterNorm"][0]
            ln_cy_pt = panel_y_pt + panel_h_pt * ptc["launchCenterNorm"][1]
            pa_cx_pt = panel_x_pt + panel_w_pt * ptc["pauseCenterNorm"][0]
            pa_cy_pt = panel_y_pt + panel_h_pt * ptc["pauseCenterNorm"][1]

        hud_panel_doc = {
            "rectPx": [int(round(panel_x_pt * scale)), int(round(panel_y_pt * scale)), int(round(panel_w_pt * scale)), int(round(panel_h_pt * scale))],
            "rectPt": [round(panel_x_pt, 2), round(panel_y_pt, 2), round(panel_w_pt, 2), round(panel_h_pt, 2)],
            "bayCornerRadiusPt": round(panel_w_pt * 0.028, 2),
            "bayCornerRadiusPx": int(round(panel_w_pt * 0.028 * scale)),
            "scoreBayPx": sb_px, "scoreBayPt": sb_pt,
            "statusBayPx": bb_px, "statusBayPt": bb_pt,
            "modeBayPx": mb_px, "modeBayPt": mb_pt,
            "missionBayPx": ob_px, "missionBayPt": ob_pt,
            "jewelCentersPx": jw_centers,
            "jewelDiameterPx": jw_diam_px,
            "jewelSampleStates": jw_states,
            "texts": panel_texts,
        }
        if not keyboard_only:
            hud_panel_doc["launchCenterPx"] = [int(round(ln_cx_pt * scale)), int(round(ln_cy_pt * scale))]
            hud_panel_doc["pauseCenterPx"] = [int(round(pa_cx_pt * scale)), int(round(pa_cy_pt * scale))]
            hud_panel_doc["launchDiamPx"] = int(round(ln_d_pt * scale))
            hud_panel_doc["pauseDiamPx"] = int(round(pa_d_pt * scale))
        else:
            kl = skin_spec["keyLegendNorm"]
            pl_px, pl_pt = pbay(kl["plateRectNorm"])
            kl_lines = []
            for txt, y_n in zip(kl["lines"], kl["ysNorm"]):
                lspec = {
                    "font": kl["font"],
                    "centerNorm": [0.50, y_n],
                    "heightNorm": kl["heightNorm"],
                    "maxWidthNorm": kl["maxWidthNorm"],
                    "align": "center",
                    "colorRgb": kl["colorRgb"],
                    "glowRgba": kl["glowRgba"],
                }
                kl_lines.append(_resolve_text_slot(panel_x_pt, panel_y_pt, panel_w_pt, panel_h_pt, scale, lspec, text_override=txt))
            hud_panel_doc["keyLegend"] = {
                "plateAsset": kl["plateAsset"],
                "plateRectPx": pl_px,
                "plateRectPt": pl_pt,
                "lines": kl_lines,
            }

        layout = {
            "mode": "desktop_keyboard" if keyboard_only else "landscape_side_panel",
            "canvasPt": [w_pt, h_pt],
            "canvasPx": [W_px, H_px],
            "scaleFactor": scale,
            "safeInsetsPt": safe,
            "playfieldRectPx": [int(round(pf_x_pt * scale)), int(round(pf_y_pt * scale)), int(round(pf_w_pt * scale)), int(round(pf_h_pt * scale))],
            "playfieldRectPt": [round(pf_x_pt, 2), round(pf_y_pt, 2), round(pf_w_pt, 2), round(pf_h_pt, 2)],
            "hudPanel": hud_panel_doc,
            "controls": {},
        }
        if keyboard_only:
            layout["keyboardBindings"] = {
                "flip_left": ["Z", "LeftShift"],
                "flip_right": ["/", "RightShift"],
                "launch": ["Space"],
                "nudge_left": ["X"],
                "nudge_right": ["."],
                "bump_up": ["Up"],
                "pause": ["Escape", "P", "F3"],
            }
            return layout

        # Matching vertical matte dark side control pods behind BOTH left-wing (flip_left + nudge_left)
        # and right-wing (flip_right + nudge_right) controls — 100% bilateral thumb symmetry & crisp pop!
        layout["hudDeck"] = mk_side_pod(sd_l_x_pt, sd_y0_pt, sd_w_pt, sd_h_pt)
        layout["hudDeckRight"] = mk_side_pod(sd_r_x_pt, sd_y0_pt, sd_w_pt, sd_h_pt)
        layout["controls"] = {
            "flip_left":   mk_ctrl(fl_cx_pt, fl_cy_pt, fl_w_pt, fl_h_pt, fl_touch_w, fl_touch_h, angle_deg=12.0),
            "nudge_left":  mk_ctrl(nl_cx_pt, nl_cy_pt, nd_pt,   nd_pt,   nd_tw,      nd_tw),
            "flip_right":  mk_ctrl(fr_cx_pt, fr_cy_pt, fl_w_pt, fl_h_pt, fl_touch_w, fl_touch_h, angle_deg=-12.0),
            "nudge_right": mk_ctrl(nr_cx_pt, nr_cy_pt, nd_pt,   nd_pt,   nd_tw,      nd_tw),
            "launch":      mk_ctrl(ln_cx_pt, ln_cy_pt, ln_d_pt, ln_d_pt, ln_tw,      ln_tw),
            "pause":       mk_ctrl(pa_cx_pt, pa_cy_pt, pa_d_pt, pa_d_pt, pa_tw,      pa_tw),
        }
        return layout

    # -------------------------------------------------------------------------
    # ALL STRIP-BASED MODES SHARE THE TOP LED SCOREBOARD BAR (`hud_strip`):
    # `compact_landscape_strip` (600..899 pt wide or uh < 620 pt square/landscape iPad windows)
    # PLUS all upright modes (`ipad_portrait_docked`, `portrait_docked`, `portrait_compact_docked`)!
    # -------------------------------------------------------------------------
    is_compact_landscape = (uw_pt >= 600.0 and (uw_pt / uh_pt >= 0.90))
    is_ipad_portrait = (not is_compact_landscape) and (uw_pt / uh_pt >= 0.62)
    is_tall_narrow_portrait = (not is_compact_landscape) and (not is_ipad_portrait) and (uh_pt >= 720.0)
    is_compact_portrait = (not is_compact_landscape) and (not is_ipad_portrait) and (not is_tall_narrow_portrait)
    if is_compact_landscape:
        strip_w_pt = min(uw_pt - 16.0, 680.0)
        strip_h_pt = max(46.0, min(56.0, strip_w_pt / 12.2))
        gap_pt = 2.0
    elif is_ipad_portrait:
        if uw_pt >= 960.0:
            strip_w_pt = 760.0
            strip_h_pt = 72.0
        elif uw_pt >= 700.0:
            strip_w_pt = min(uw_pt - 32.0, 680.0)
            strip_h_pt = 64.0
        else:
            strip_w_pt = uw_pt
            strip_h_pt = max(48.0, min(60.0, strip_w_pt / 9.2))
        gap_pt = 2.0
    elif is_compact_portrait:
        strip_w_pt = min(uw_pt, 580.0 if uw_pt > 680.0 else uw_pt)
        strip_h_pt = 46.0
        gap_pt = 0.0
    else:
        strip_w_pt = min(uw_pt, 580.0 if uw_pt > 680.0 else uw_pt)
        strip_h_pt = max(50.0, min(60.0, strip_w_pt / 7.35))
        gap_pt = 4.0
    strip_x_pt = ux0_pt + (uw_pt - strip_w_pt) / 2.0
    strip_y_pt = uy0_pt

    sb_n = skin_spec["stripBaysNorm"]
    pa_d_pt = round(strip_h_pt * sb_n.get("pauseDiamHNorm", 0.68), 2)
    pa_cx_pt = strip_x_pt + strip_w_pt * sb_n["pauseCenter"][0]
    pa_cy_pt = strip_y_pt + strip_h_pt * sb_n["pauseCenter"][1]

    def mk_strip_meta():
        def sbay(bn):
            bx, by, bw, bh = strip_x_pt + strip_w_pt * bn[0], strip_y_pt + strip_h_pt * bn[1], strip_w_pt * bn[2], strip_h_pt * bn[3]
            return [int(round(bx * scale)), int(round(by * scale)), int(round(bw * scale)), int(round(bh * scale))], [round(bx, 2), round(by, 2), round(bw, 2), round(bh, 2)]
        sb_px, sb_pt = sbay(sb_n["score"])
        st_px, st_pt = sbay(sb_n["status"])
        st_texts = {
            tk: _resolve_text_slot(strip_x_pt, strip_y_pt, strip_w_pt, strip_h_pt, scale, tspec)
            for tk, tspec in skin_spec["stripTextsNorm"].items()
        }
        return {
            "rectPx": [int(round(strip_x_pt * scale)), int(round(strip_y_pt * scale)), int(round(strip_w_pt * scale)), int(round(strip_h_pt * scale))],
            "rectPt": [round(strip_x_pt, 2), round(strip_y_pt, 2), round(strip_w_pt, 2), round(strip_h_pt, 2)],
            "bayCornerRadiusHNorm": 0.11,
            "bayCornerRadiusPt": round(strip_h_pt * 0.11, 2),
            "bayCornerRadiusPx": int(round(strip_h_pt * 0.11 * scale)),
            "scoreBayPx": sb_px, "scoreBayPt": sb_pt,
            "statusBayPx": st_px, "statusBayPt": st_pt,
            "pauseCenterPx": [int(round(pa_cx_pt * scale)), int(round(pa_cy_pt * scale))],
            "pauseCenterPt": [round(pa_cx_pt, 2), round(pa_cy_pt, 2)],
            "pauseDiamHNorm": sb_n.get("pauseDiamHNorm", 0.64),
            "texts": st_texts,
        }

    avail_h_pt = uh_pt - strip_h_pt - gap_pt

    # -------------------------------------------------------------------------
    # MODE 2B: COMPACT LANDSCAPE / SQUARE WINDOW WITH TOP SCORE BAR + BILATERAL SIDE PODS
    # (`uw >= 600 pt` and `uw / uh >= 0.90`, e.g., 640x600, 720x700, 780x700, 800x600, 1024x600):
    # Gives BOTH maximum playfield height (NO bottom dock stealing vertical space!) AND generous
    # readable top score bar text (`score 17-23 pt`, `ball 11-13.5 pt`), with symmetric bilateral
    # left/right side pods (`hudDeck` = flip_left + nudge_left; `hudDeckRight` = launch + nudge_right + flip_right)!
    # -------------------------------------------------------------------------
    if is_compact_landscape:
        fl_w_pref = min(116.0, max(92.0, uw_pt * 0.145))
        wing_min = max(fl_w_pref + 16.0, 114.0)
        pf_avail_h_pt = max(200.0, avail_h_pt - 2.0)
        pf_h_pt = pf_avail_h_pt
        pf_w_pt = pf_h_pt * pf_ar
        max_pf_w = max(200.0, uw_pt - 2.0 * wing_min - 12.0)
        if pf_w_pt > max_pf_w:
            pf_w_pt = max_pf_w
            pf_h_pt = pf_w_pt / pf_ar
        pf_x_pt = ux0_pt + (uw_pt - pf_w_pt) / 2.0
        pf_y_pt = strip_y_pt + strip_h_pt + gap_pt + (pf_avail_h_pt - pf_h_pt) / 2.0
        wing_w = (uw_pt - pf_w_pt) / 2.0

        fl_w_pt = min(fl_w_pref, wing_w - 16.0)
        fl_h_pt = fl_w_pt * flip_ar
        fl_touch_w = max(92.0, fl_w_pt + 2.0)
        fl_touch_h = max(56.0, fl_h_pt + 2.0)
        nd_pt = min(52.0, max(44.0, fl_w_pt * 0.44), wing_w - 16.0)
        nd_tw = max(44.0, nd_pt + 1.0)
        ln_pt = min(60.0, max(48.0, fl_w_pt * 0.52), wing_w - 16.0)
        ln_tw = max(48.0, ln_pt + 1.0)

        pod_w_pt = min(wing_w - 8.0, fl_w_pt + 24.0)
        # Anchor pods comfortably near outer screen edges for thumb reach (centered in tight wings, edge-anchored in wide wings!)
        edge_inset = min(wing_w * 0.5, pod_w_pt * 0.5 + 12.0)
        fl_cx_pt = max(ux0_pt + max(fl_touch_w / 2.0 + 4.0, pod_w_pt / 2.0 + 4.0), ux0_pt + edge_inset)
        if fl_cx_pt + pod_w_pt / 2.0 > pf_x_pt - 4.0:
            fl_cx_pt = ux0_pt + wing_w * 0.5
        fr_cx_pt = ux1_pt - (fl_cx_pt - ux0_pt)

        bottom_clear = max(34.0, float(safe["bottom"]) + 6.0) if is_ipad else 12.0
        fl_cy_pt = min(uy1_pt - fl_touch_h / 2.0 - 4.0, float(h_pt) - bottom_clear - fl_touch_h / 2.0)
        stack_dy = max(54.5 + nd_tw / 2.0, fl_touch_h / 2.0 + nd_tw / 2.0 + 10.0)
        nl_cy_pt = fl_cy_pt - stack_dy
        nr_cy_pt = nl_cy_pt
        ln_cy_pt = nr_cy_pt - nd_tw / 2.0 - ln_tw / 2.0 - 14.0
        strip_bot_pt = strip_y_pt + strip_h_pt
        if ln_cy_pt - ln_tw / 2.0 < strip_bot_pt + 10.0:
            ln_cy_pt = max(strip_bot_pt + 6.0 + ln_tw / 2.0, nr_cy_pt - nd_tw / 2.0 - ln_tw / 2.0 - 4.0)

        sd_l_x_pt = max(ux0_pt + 4.0, min(pf_x_pt - 4.0 - pod_w_pt, fl_cx_pt - pod_w_pt / 2.0))
        sd_r_x_pt = max(pf_x_pt + pf_w_pt + 4.0, min(ux1_pt - 4.0 - pod_w_pt, fr_cx_pt - pod_w_pt / 2.0))
        sd_l_y0_pt = max(strip_bot_pt + 4.0, nl_cy_pt - nd_pt / 2.0 - 10.0)
        sd_r_y0_pt = max(strip_bot_pt + 4.0, ln_cy_pt - ln_pt / 2.0 - 10.0)
        sd_y1_pt = min(uy1_pt - 4.0, fl_cy_pt + fl_h_pt / 2.0 + 12.0)

        pa_tw = max(46.0, math.ceil((pa_d_pt + 2.0) * 2.0) / 2.0)
        pa_th = max(44.0, math.ceil((pa_d_pt + 2.0) * 2.0) / 2.0)
        pa_tcy = max(strip_y_pt + pa_th / 2.0, min(strip_y_pt + strip_h_pt - pa_th / 2.0, pa_cy_pt))
        return {
            "mode": "compact_landscape_strip",
            "canvasPt": [w_pt, h_pt], "canvasPx": [W_px, H_px], "scaleFactor": scale, "safeInsetsPt": safe,
            "playfieldRectPx": [int(round(pf_x_pt * scale)), int(round(pf_y_pt * scale)), int(round(pf_w_pt * scale)), int(round(pf_h_pt * scale))],
            "playfieldRectPt": [round(pf_x_pt, 2), round(pf_y_pt, 2), round(pf_w_pt, 2), round(pf_h_pt, 2)],
            "hudStrip": mk_strip_meta(),
            "hudDeck": mk_side_pod(sd_l_x_pt, sd_l_y0_pt, pod_w_pt, max(80.0, sd_y1_pt - sd_l_y0_pt)),
            "hudDeckRight": mk_side_pod(sd_r_x_pt, sd_r_y0_pt, pod_w_pt, max(120.0, sd_y1_pt - sd_r_y0_pt)),
            "controls": {
                "pause":       mk_ctrl(pa_cx_pt, pa_cy_pt, pa_d_pt, pa_d_pt, 0.0,        0.0,        touch_override=(pa_cx_pt, pa_tcy, pa_tw, pa_th)),
                "flip_left":   mk_ctrl(fl_cx_pt, fl_cy_pt, fl_w_pt, fl_h_pt, fl_touch_w, fl_touch_h, angle_deg=12.0),
                "nudge_left":  mk_ctrl(fl_cx_pt, nl_cy_pt, nd_pt,   nd_pt,   nd_tw,      nd_tw),
                "flip_right":  mk_ctrl(fr_cx_pt, fl_cy_pt, fl_w_pt, fl_h_pt, fl_touch_w, fl_touch_h, angle_deg=-12.0),
                "nudge_right": mk_ctrl(fr_cx_pt, nr_cy_pt, nd_pt,   nd_pt,   nd_tw,      nd_tw),
                "launch":      mk_ctrl(fr_cx_pt, ln_cy_pt, ln_pt,   ln_pt,   ln_tw,      ln_tw),
            },
        }

    # -------------------------------------------------------------------------
    # MODE 3: IPAD UPRIGHT & COMPACT SQUARE WINDOW SINGLE-ROW ERGONOMIC BAR
    # (`0.62 <= uw/uh < 1.05`, or compact square iPad window with `uw < 640 pt`)
    # -------------------------------------------------------------------------
    if is_ipad_portrait:
        is_13 = (uw_pt >= 960.0 and uh_pt >= 800.0)
        dock_x_pt = ux0_pt + (34.0 if is_ipad else 0.0)
        dock_w_pt = uw_pt - (68.0 if is_ipad else 0.0)
        dock_h_pt = 94.0 if is_13 else (88.0 if (dock_w_pt >= 580.0 and uh_pt >= 720.0) else 72.0)
        dock_y_pt = uy1_pt - dock_h_pt
        pf_avail_h_pt = (dock_y_pt - 2.0) - (strip_y_pt + strip_h_pt + gap_pt)
        pf_h_pt = pf_avail_h_pt
        pf_w_pt = pf_h_pt * pf_ar
        if pf_w_pt > uw_pt * 0.96:
            pf_w_pt = uw_pt * 0.96
            pf_h_pt = pf_w_pt / pf_ar
        pf_x_pt = ux0_pt + (uw_pt - pf_w_pt) / 2.0
        pf_y_pt = strip_y_pt + strip_h_pt + gap_pt + (pf_avail_h_pt - pf_h_pt) / 2.0

        if dock_w_pt >= 580.0:
            fl_tw_i = 172.0 if is_13 else 162.0
            nd_tw_i = 56.0 if is_13 else 54.0
            ln_tw_i = 82.0 if is_13 else 78.0
            gap_i = min(58.0 if is_13 else 46.0, max(12.0, (dock_w_pt - (2.0 * fl_tw_i + 2.0 * nd_tw_i + ln_tw_i)) / 4.0))
            fl_w_i = min(162.0 if is_13 else 150.0, (dock_h_pt - 6.0) / flip_ar)
            nd_d_i = 54.0 if is_13 else 52.0
            ln_d_i = 76.0 if is_13 else 72.0
        else:
            fl_tw_i, nd_tw_i, ln_tw_i = 113.0, 48.0, 62.0
            gap_i = min(14.0, max(2.5, (dock_w_pt - (2.0 * fl_tw_i + 2.0 * nd_tw_i + ln_tw_i)) / 4.0))
            fl_w_i, nd_d_i, ln_d_i = 106.0, 46.0, 60.0
        ctrls = mk_single_row_controls(
            dock_x_pt, dock_y_pt, dock_w_pt, dock_h_pt,
            fl_w=fl_w_i, nd_d=nd_d_i, ln_d=ln_d_i,
            fl_tw=fl_tw_i, nd_tw=nd_tw_i, ln_tw=ln_tw_i, gap_x=gap_i, vpad=6.0,
        )
        ctrl_x0 = ctrls["flip_left"]["artCenterPx"][0] / scale - ctrls["flip_left"]["artSizePt"][0] / 2.0
        ctrl_x1 = ctrls["flip_right"]["artCenterPx"][0] / scale + ctrls["flip_right"]["artSizePt"][0] / 2.0
        deck_w_pt = min(uw_pt - 32.0, (ctrl_x1 - ctrl_x0) + 60.0)
        deck_x_pt = ux0_pt + (uw_pt - deck_w_pt) / 2.0
        deck_y_pt = dock_y_pt
        deck_h_pt = dock_h_pt
        return {
            "mode": "ipad_portrait_docked",
            "singleRowControls": True,
            "canvasPt": [w_pt, h_pt], "canvasPx": [W_px, H_px], "scaleFactor": scale, "safeInsetsPt": safe,
            "playfieldRectPx": [int(round(pf_x_pt * scale)), int(round(pf_y_pt * scale)), int(round(pf_w_pt * scale)), int(round(pf_h_pt * scale))],
            "playfieldRectPt": [round(pf_x_pt, 2), round(pf_y_pt, 2), round(pf_w_pt, 2), round(pf_h_pt, 2)],
            "hudStrip": mk_strip_meta(),
            "hudDeck": mk_hud_deck(deck_x_pt, deck_y_pt, deck_w_pt, deck_h_pt),
            "controls": ctrls,
        }

    # -------------------------------------------------------------------------
    # MODE 4: TALL NARROW PORTRAIT (`uw/uh < 0.62` and `uh >= 720`:
    # iPhone 13 mini 375x812, 390x844, 393x852, 402x874, 414x896, 420x912, 428x926, 430x932, 440x956, iPad Split View)
    # -------------------------------------------------------------------------
    if is_tall_narrow_portrait:
        dock_x_pt = ux0_pt + (34.0 if is_ipad else 0.0)
        dock_w_pt = uw_pt - (68.0 if is_ipad else 0.0)
        if dock_w_pt >= 438.0:
            fl_w_d, fl_tw_d = 118.0, 125.0
            nd_d_d, nd_tw_d = 50.0, 52.0
            ln_d_d, ln_tw_d = 66.0, 68.0
            gap_d = 4.0
            dock_h_pref = 84.0 if is_ipad else 82.0
        elif dock_w_pt >= 398.0:
            fl_w_d, fl_tw_d = 106.0, 113.0
            nd_d_d, nd_tw_d = 46.0, 48.0
            ln_d_d, ln_tw_d = 60.0, 62.0
            gap_d = 3.0
            dock_h_pref = 74.0
        elif dock_w_pt >= 388.0:
            fl_w_d, fl_tw_d = 104.0, 111.0
            nd_d_d, nd_tw_d = 45.0, 46.5
            ln_d_d, ln_tw_d = 58.0, 60.0
            gap_d = 3.0
            dock_h_pref = 72.0
        else:
            fl_w_d, fl_tw_d = 104.0, 107.0
            nd_d_d, nd_tw_d = 44.0, 44.0
            ln_d_d, ln_tw_d = 54.0, 56.0
            gap_d = 2.5
            dock_h_pref = 70.0

        min_spare_req = max(dock_h_pref + 32.0, ln_d_d + 44.0) + 6.0
        pf_max_h_pt = max(200.0, uy1_pt - (strip_y_pt + strip_h_pt + gap_pt) - min_spare_req)
        pf_w_pt = uw_pt
        pf_h_pt = pf_w_pt / pf_ar
        if pf_h_pt > pf_max_h_pt:
            pf_h_pt = pf_max_h_pt
            pf_w_pt = pf_h_pt * pf_ar
        pf_x_pt = ux0_pt + (uw_pt - pf_w_pt) / 2.0
        pf_y_pt = strip_y_pt + strip_h_pt + gap_pt
        spare_h_pt = uy1_pt - (pf_y_pt + pf_h_pt)

        dock_h_pt = min(spare_h_pt - 4.0, dock_h_pref)
        dock_y_pt = pf_y_pt + pf_h_pt + (spare_h_pt - dock_h_pt) / 2.0
        ctrls = mk_single_row_controls(
            dock_x_pt, dock_y_pt, dock_w_pt, dock_h_pt,
            fl_w=fl_w_d, nd_d=nd_d_d, ln_d=ln_d_d,
            fl_tw=fl_tw_d, nd_tw=nd_tw_d, ln_tw=ln_tw_d, gap_x=gap_d,
            nd_th_override=nd_tw_d, ln_th_override=ln_tw_d,
        )
        ctrl_x0 = ctrls["flip_left"]["artCenterPx"][0] / scale - ctrls["flip_left"]["artSizePt"][0] / 2.0
        ctrl_x1 = ctrls["flip_right"]["artCenterPx"][0] / scale + ctrls["flip_right"]["artSizePt"][0] / 2.0
        if is_ipad:
            deck_w_pt = min(uw_pt - 16.0, (ctrl_x1 - ctrl_x0) + 60.0)
            deck_x_pt = ux0_pt + (uw_pt - deck_w_pt) / 2.0
        else:
            deck_x_pt = ux0_pt
            deck_w_pt = uw_pt
        pf_bot_pt = pf_y_pt + pf_h_pt
        deck_h_pt = min(spare_h_pt - 6.0, max(dock_h_pt + 32.0, ln_d_d + 44.0))
        ctrl_cy_pt = dock_y_pt + dock_h_pt / 2.0
        deck_y_pt = max(pf_bot_pt + 2.0, min(uy1_pt - deck_h_pt, ctrl_cy_pt - deck_h_pt / 2.0))
        return {
            "mode": "portrait_docked",
            "singleRowControls": True,
            "canvasPt": [w_pt, h_pt], "canvasPx": [W_px, H_px], "scaleFactor": scale, "safeInsetsPt": safe,
            "playfieldRectPx": [int(round(pf_x_pt * scale)), int(round(pf_y_pt * scale)), int(round(pf_w_pt * scale)), int(round(pf_h_pt * scale))],
            "playfieldRectPt": [round(pf_x_pt, 2), round(pf_y_pt, 2), round(pf_w_pt, 2), round(pf_h_pt, 2)],
            "hudStrip": mk_strip_meta(),
            "hudDeck": mk_hud_deck(deck_x_pt, deck_y_pt, deck_w_pt, deck_h_pt),
            "controls": ctrls,
        }
    else:
        # MODE 5: COMPACT PORTRAIT (iPhone SE, 414x736, Duo Outer, narrow short iPad window):
        dock_x_pt = ux0_pt + (34.0 if is_ipad else 0.0)
        dock_w_pt = uw_pt - (68.0 if is_ipad else 0.0)
        dock_h_min = 64.0
        pf_avail_h_pt = (uy1_pt - dock_h_min - 2.0) - (strip_y_pt + strip_h_pt + gap_pt)
        pf_h_pt = pf_avail_h_pt
        pf_w_pt = pf_h_pt * pf_ar
        if pf_w_pt > uw_pt:
            pf_w_pt = uw_pt
            pf_h_pt = pf_w_pt / pf_ar
        pf_x_pt = ux0_pt + (uw_pt - pf_w_pt) / 2.0
        pf_y_pt = strip_y_pt + strip_h_pt + gap_pt
        pf_bot_pt = pf_y_pt + pf_h_pt
        spare_c_pt = uy1_pt - pf_bot_pt
        if spare_c_pt >= 74.0:
            dock_h_pt = 72.0
            dock_y_pt = pf_bot_pt + (spare_c_pt - dock_h_pt) / 2.0
            deck_h_pt = min(spare_c_pt - 4.0, dock_h_pt + 18.0)
            ctrl_cy_pt = dock_y_pt + dock_h_pt / 2.0
            deck_y_pt = max(pf_bot_pt + 2.0, min(uy1_pt - deck_h_pt, ctrl_cy_pt - deck_h_pt / 2.0))
        else:
            dock_h_pt = dock_h_min
            dock_y_pt = uy1_pt - dock_h_pt
            deck_y_pt = dock_y_pt
            deck_h_pt = dock_h_pt
        fl_tw_c = 111.0 if dock_w_pt >= 380.0 else 107.0
        fl_w_c = 108.0 if dock_w_pt >= 380.0 else 104.0
        ctrls = mk_single_row_controls(
            dock_x_pt, dock_y_pt, dock_w_pt, dock_h_pt,
            fl_w=fl_w_c,
            nd_d=44.0,
            ln_d=54.0,
            fl_tw=fl_tw_c,
            nd_tw=44.0,
            ln_tw=56.0,
            gap_x=2.5,
            nd_th_override=46.0,
            ln_th_override=56.0,
        )
        return {
            "mode": "portrait_compact_docked",
            "singleRowControls": True,
            "canvasPt": [w_pt, h_pt], "canvasPx": [W_px, H_px], "scaleFactor": scale, "safeInsetsPt": safe,
            "playfieldRectPx": [int(round(pf_x_pt * scale)), int(round(pf_y_pt * scale)), int(round(pf_w_pt * scale)), int(round(pf_h_pt * scale))],
            "playfieldRectPt": [round(pf_x_pt, 2), round(pf_y_pt, 2), round(pf_w_pt, 2), round(pf_h_pt, 2)],
            "hudStrip": mk_strip_meta(),
            "hudDeck": mk_hud_deck(ux0_pt, deck_y_pt, uw_pt, deck_h_pt),
            "controls": ctrls,
        }


def render_gameplay_from_spec(spec: dict, assets: dict, fonts: dict, table_lit: Image.Image, surround_im: Image.Image,
                              mode_str: str | None = None, score_str: str | None = None, ball_str: str | None = None, combo_str: str | None = None,
                              playfield_drop_shadow: bool = False) -> Image.Image:
    W_px, H_px = spec["canvasPx"]
    canvas = center_crop_resize(surround_im.convert("RGB"), W_px, H_px).convert("RGBA")

    # Playfield
    px, py, pw, ph = spec["playfieldRectPx"]
    t_res = table_lit.resize((pw, ph), Image.Resampling.LANCZOS).convert("RGBA")
    if playfield_drop_shadow:
        pad = max(12, int(round(pw * 0.022)))
        sh = Image.new("RGBA", (pw + pad * 2, ph + pad * 2), (0, 0, 0, 0))
        sa = Image.new("L", sh.size, 0)
        sa.paste(t_res.split()[3], (pad + max(2, pad // 6), pad + max(4, pad // 3)))
        sa_s = Image.fromarray(np.clip(np.asarray(sa, np.float32) * 0.72, 0, 255).astype(np.uint8), "L")
        sf = Image.new("RGBA", sh.size, (3, 2, 12, 255))
        sf.putalpha(sa_s)
        sf = sf.filter(ImageFilter.GaussianBlur(radius=max(6, pad // 2)))
        sx0, sy0 = px - pad, py - pad
        cx0, cy0 = max(0, sx0), max(0, sy0)
        cx1, cy1 = min(W_px, sx0 + sf.width), min(H_px, sy0 + sf.height)
        if cx1 > cx0 and cy1 > cy0:
            canvas.alpha_composite(sf.crop((cx0 - sx0, cy0 - sy0, cx1 - sx0, cy1 - sy0)), (cx0, cy0))
    canvas.alpha_composite(t_res, (px, py))

    def _draw_deck_box(deck_spec: dict, fallback_key: str):
        dx, dy, dw, dh = deck_spec["rectPx"]
        deck_im = None
        if deck_spec.get("asset"):
            sp_p = HERE / deck_spec["asset"]
            if sp_p.exists():
                deck_im = Image.open(sp_p).convert("RGBA")
        if deck_im is None:
            deck_im = assets.get(fallback_key)
        if deck_im is not None:
            canvas.alpha_composite(deck_im.resize((dw, dh), Image.Resampling.LANCZOS), (dx, dy))

    mode = spec["mode"]
    if "hudStrip" in spec:
        sx, sy, sw, sh = spec["hudStrip"]["rectPx"]
        canvas.alpha_composite(compose_slim_strip(assets, fonts, sw, sh, score_str=score_str, ball_str=ball_str, strip_spec=spec["hudStrip"]), (sx, sy))
        if "hudDeck" in spec:
            _draw_deck_box(spec["hudDeck"], "hud_deck_side" if mode == "compact_landscape_strip" else "hud_deck")
        if "hudDeckRight" in spec:
            _draw_deck_box(spec["hudDeckRight"], "hud_deck_side")
        for cname in ["nudge_left", "nudge_right", "flip_left", "flip_right", "launch"]:
            if cname not in spec["controls"]:
                continue
            cs = spec["controls"][cname]
            im = assets[f"ctrl_{cname}_normal"].resize(tuple(cs["artSizePx"]), Image.Resampling.LANCZOS)
            if cs["angleDeg"] != 0.0:
                im = im.rotate(-cs["angleDeg"], resample=Image.Resampling.BICUBIC, expand=True)
            paste_with_shadow(canvas, im, cs["artCenterPx"][0], cs["artCenterPx"][1])
    else:
        kx, ky, kw, kh = spec["hudPanel"]["rectPx"]
        kb = (mode == "desktop_keyboard")
        panel_im = compose_hud_panel(assets, fonts, kh, include_touch_dock=not kb, mode_str=mode_str, score_str=score_str, ball_str=ball_str, combo_str=combo_str, panel_spec=spec["hudPanel"])
        canvas.alpha_composite(panel_im, (kx, ky))
        if not kb:
            if "hudDeck" in spec:
                _draw_deck_box(spec["hudDeck"], "hud_deck_side")
            if "hudDeckRight" in spec:
                _draw_deck_box(spec["hudDeckRight"], "hud_deck_side")
            for cname in ["flip_left", "nudge_left", "flip_right", "nudge_right"]:
                cs = spec["controls"][cname]
                im = assets[f"ctrl_{cname}_normal"].resize(tuple(cs["artSizePx"]), Image.Resampling.LANCZOS)
                if cs["angleDeg"] != 0.0:
                    im = im.rotate(-cs["angleDeg"], resample=Image.Resampling.BICUBIC, expand=True)
                paste_with_shadow(canvas, im, cs["artCenterPx"][0], cs["artCenterPx"][1])
    return canvas.convert("RGB")


def compose_labeled_button(btn_img: Image.Image, fonts: dict, label: str, width: int, tint_rgb=None, glow_rgba=(0, 245, 255, 110)) -> Image.Image:
    h = int(round(width * btn_img.height / btn_img.width))
    canvas = btn_img.resize((width, h), Image.Resampling.LANCZOS).copy()
    txt = render_glyph_string(fonts, "arcade_cyan", label, int(round(h * 0.34)), max_w=int(round(width * 0.42)), tint_rgb=tint_rgb, glow_rgba=glow_rgba)
    paste_centered(canvas, txt, width * 0.50, h * 0.505)
    return canvas


def compose_framed_table_card(assets: dict, fonts: dict, art_img: Image.Image, title_str: str,
                              width: int, dim_factor: float = 1.0, title_y_frac: float = 0.755,
                              title_h_frac: float = 0.088, title_max_w_frac: float = 0.58) -> Image.Image:
    frame = assets["table_card_frame"]
    h = int(round(width * frame.height / frame.width))
    frame_r = frame.resize((width, h), Image.Resampling.LANCZOS)
    wx0, wy0, wx1, wy1 = int(round(width * 0.160)), int(round(h * 0.280)), int(round(width * 0.840)), int(round(h * 0.840))
    art_fit = center_crop_resize(art_img.convert("RGB"), wx1 - wx0, wy1 - wy0).convert("RGBA")
    canvas = Image.new("RGBA", (width, h), (0, 0, 0, 0))
    canvas.alpha_composite(art_fit, (wx0, wy0))
    canvas.alpha_composite(frame_r, (0, 0))
    if title_str:
        t_im = render_glyph_string(fonts, "arcade_cyan", title_str, int(round(h * title_h_frac)), max_w=int(round(width * title_max_w_frac)), tint_rgb=(255, 236, 145), glow_rgba=(255, 45, 195, 135))
        paste_centered(canvas, t_im, width * 0.50, h * title_y_frac)
    if dim_factor < 0.999:
        rgb = ImageEnhance.Brightness(canvas.convert("RGB")).enhance(dim_factor)
        r, g, b = rgb.split()
        canvas = Image.merge("RGBA", (r, g, b, canvas.split()[3]))
    return canvas


def build_all_screens_and_ui_json(masters_root: Path, assets: dict, fonts: dict):
    mid_path = ABYSS_DIR / "preview_midgame_up.png"
    if mid_path.exists():
        abyss_lit = Image.open(mid_path).convert("RGBA")
    else:
        prev_dual = Image.open(ABYSS_DIR / "preview.png").convert("RGB")
        abyss_lit = prev_dual.crop((prev_dual.width // 2, 0, prev_dual.width, prev_dual.height)).convert("RGBA")
    sur_ip = Image.open(ABYSS_DIR / "export" / "surround_iphone.png").convert("RGB")
    sur_ipad_p = Image.open(ABYSS_DIR / "export" / "surround_ipad.png").convert("RGB")
    sur_ipad_l = Image.open(ABYSS_DIR / "export" / "surround_ipad_landscape.png").convert("RGB")
    sur_mac = Image.open(ABYSS_DIR / "export" / "surround_mac.png").convert("RGB")

    # ALL 12 EXACT MEASURED DEVICE SCREENS (Duo = 3 px/pt, exact margins, iPad 32x32 bottom-corner keepout!)
    screen_defs = [
        ("iphone_se",         375,  667,  2, {"top": 20, "bottom": 0,  "left": 0,  "right": 0},  False, False),
        ("iphone_15",         393,  852,  3, {"top": 59, "bottom": 34, "left": 0,  "right": 0},  False, False),
        ("iphone_16_pro",     402,  874,  3, {"top": 62, "bottom": 34, "left": 0,  "right": 0},  False, False),
        ("iphone_16_pro_max", 440,  956,  3, {"top": 62, "bottom": 34, "left": 0,  "right": 0},  False, False),
        ("iphone_duo_outer",  466,  678,  3, {"top": 0,  "bottom": 34, "left": 0,  "right": 84}, False, False),
        ("iphone_duo_inner",  951,  669,  3, {"top": 0,  "bottom": 0,  "left": 0,  "right": 0},  False, False),
        ("ipad_11_portrait",  834,  1194, 2, {"top": 24, "bottom": 20, "left": 0,  "right": 0},  True,  False),
        ("ipad_11_landscape", 1194, 834,  2, {"top": 24, "bottom": 20, "left": 0,  "right": 0},  True,  False),
        ("ipad_13_portrait",  1024, 1366, 2, {"top": 24, "bottom": 20, "left": 0,  "right": 0},  True,  False),
        ("ipad_13_landscape", 1366, 1024, 2, {"top": 24, "bottom": 20, "left": 0,  "right": 0},  True,  False),
        ("ipad_split_view",   507,  1024, 2, {"top": 24, "bottom": 20, "left": 0,  "right": 0},  True,  False),
        ("desktop_mac_linux", 1280, 960,  1, {"top": 12, "bottom": 12, "left": 12, "right": 12}, False, True),
    ]

    layouts = {}
    print("Screen coverage & validation report (Abyss Carnival 640x960):")
    for sname, w_pt, h_pt, sc, safe, is_ipad, kb in screen_defs:
        ls = compute_maximized_layout(sname, w_pt, h_pt, sc, safe, assets, pf_ar=640.0 / 960.0, is_ipad=is_ipad, keyboard_only=kb)
        layouts[sname] = ls
        uw = w_pt - safe["left"] - safe["right"]
        uh = h_pt - safe["top"] - safe["bottom"]
        _, _, pw, ph = ls["playfieldRectPt"]
        min_art = min((min(c["artSizePt"]) for c in ls["controls"].values()), default=999.0)
        # Strict programmatic assertions!
        if ls["mode"] in ("portrait_docked", "portrait_compact_docked", "portrait_compact_overlay", "ipad_portrait_docked", "ipad_portrait_flanked"):
            assert "scoreBayPt" in ls["hudStrip"] and "statusBayPt" in ls["hudStrip"]
        else:
            for k in ("scoreBayPt", "statusBayPt", "modeBayPt", "missionBayPt"):
                assert k in ls["hudPanel"], f"Missing {k} on {sname}"
        ctrl_boxes = []
        pf_x0, pf_y0, pf_w0, pf_h0 = ls["playfieldRectPt"]
        for cname, cs in ls["controls"].items():
            tx, ty, tw, th = cs["touchRectPt"]
            assert tw >= 44.0 and th >= 44.0, f"{sname}.{cname} touch {tw}x{th}pt < 44pt"
            assert tx >= safe["left"] - 0.5 and tx + tw <= w_pt - safe["right"] + 0.5, f"{sname}.{cname} X safe violation"
            assert ty >= safe["top"] - 0.5 and ty + th <= h_pt - safe["bottom"] + 0.5, f"{sname}.{cname} Y safe violation"
            if is_ipad:
                in_bl = (tx < 32.0) and (ty + th > h_pt - 32.0)
                in_br = (tx + tw > w_pt - 32.0) and (ty + th > h_pt - 32.0)
                assert not (in_bl or in_br), f"iPadOS 32x32 bottom-corner violation on {sname}.{cname}: {cs['touchRectPt']}"
            # Strict ZERO control-to-control overlap!
            for prev_name, (px0, py0, pw0, ph0) in ctrl_boxes:
                ox = min(tx + tw, px0 + pw0) - max(tx, px0)
                oy = min(ty + th, py0 + ph0) - max(ty, py0)
                assert not (ox > 0.5 and oy > 0.5), f"Gameplay touch overlap on {sname}: {prev_name} vs {cname} ({ox:.1f}x{oy:.1f}pt)"
            ctrl_boxes.append((cname, (tx, ty, tw, th)))
            # Strict ZERO playfield coverage by any touch control!
            pox = min(tx + tw, pf_x0 + pf_w0) - max(tx, pf_x0)
            poy = min(ty + th, pf_y0 + pf_h0) - max(ty, pf_y0)
            assert not (pox > 0.5 and poy > 0.5), f"Control {cname} overlaps playfield on {sname} ({pox:.1f}x{poy:.1f}pt)"
        print(f"  {sname:18s} [{ls['mode']:24s}] table={pw:5.0f}x{ph:5.0f}pt -> W:{pw/uw*100:4.0f}% H:{ph/uh*100:4.0f}% UsableArea:{(pw*ph)/(uw*uh)*100:4.0f}% | minArt={min_art:4.1f}pt")

    # Render gameplay previews covering ALL major screen families!
    preview_map = [
        ("preview_gameplay_iphone.png",         "iphone_16_pro_max", sur_ip),
        ("preview_gameplay_iphone_se.png",      "iphone_se",         sur_ip),
        ("preview_gameplay_duo_outer.png",      "iphone_duo_outer",  sur_ip),
        ("preview_gameplay_duo_inner.png",      "iphone_duo_inner",  sur_ipad_l),
        ("preview_gameplay_ipad_portrait.png",  "ipad_13_portrait",  sur_ipad_p),
        ("preview_gameplay_ipad_11_port.png",   "ipad_11_portrait",  sur_ipad_p),
        ("preview_gameplay_ipad_landscape.png", "ipad_13_landscape", sur_ipad_l),
        ("preview_gameplay_ipad_split.png",     "ipad_split_view",   sur_ipad_p),
        ("preview_gameplay_desktop.png",        "desktop_mac_linux", sur_mac),
    ]
    for fname, skey, sur in preview_map:
        save_stripped_png(render_gameplay_from_spec(layouts[skey], assets, fonts, abyss_lit, sur), HERE / fname)

    # Title previews (using pearl-free backglass_master_v2 & table_card_frame_v2!)
    abyss_bg = Image.open(ABYSS_DIR / "export" / "backglass.png").convert("RGB")
    molten_bg_path = MOLTEN_DIR / "export" / "backglass.png"
    molten_card_art = Image.open(molten_bg_path if molten_bg_path.exists() else (MOLTEN_DIR / "masters" / "style_bible.jpg")).convert("RGB")
    neon_bg_path = NEON_DIR / "export" / "backglass.png"
    neon_card_art = Image.open(neon_bg_path if neon_bg_path.exists() else (NEON_DIR / "masters" / "style_bible.jpg")).convert("RGB")

    ti_ipad = assets["title_backdrop"].convert("RGBA").copy()
    logo_ipad = assets["title_logo"].resize((1520, int(round(1520 * assets["title_logo"].height / assets["title_logo"].width))), Image.Resampling.LANCZOS)
    paste_centered(ti_ipad, logo_ipad, 1376, 240)
    paste_centered(ti_ipad, compose_framed_table_card(assets, fonts, molten_card_art, "MOLTEN SUGAR KINGDOM", 780, dim_factor=0.72), 480, 1020)
    paste_centered(ti_ipad, compose_framed_table_card(assets, fonts, neon_card_art, "VOLTAGE FANG FESTIVAL", 780, dim_factor=0.72), 2272, 1020)
    paste_centered(ti_ipad, compose_framed_table_card(assets, fonts, abyss_bg, "ABYSS CARNIVAL", 1180, title_y_frac=0.355, title_h_frac=0.044, title_max_w_frac=0.25), 1376, 975)
    paste_centered(ti_ipad, compose_labeled_button(assets["btn_menu_normal"], fonts, "SCORES", 680, tint_rgb=(175, 250, 255)), 535, 1795)
    paste_centered(ti_ipad, compose_labeled_button(assets["btn_menu_normal"], fonts, "OPTIONS", 680, tint_rgb=(175, 250, 255)), 2217, 1795)
    paste_centered(ti_ipad, compose_labeled_button(assets["btn_play_normal"], fonts, "PLAY", 880, tint_rgb=(255, 242, 165), glow_rgba=(255, 215, 45, 145)), 1376, 1785)
    save_stripped_png(ti_ipad.convert("RGB"), HERE / "preview_title_ipad.png")

    ti_ip = center_crop_resize(Image.open(masters_root / "interface" / "title_backdrop.jpg").convert("RGB"), 1320, 2868).convert("RGBA")
    logo_ip = assets["title_logo"].resize((1180, int(round(1180 * assets["title_logo"].height / assets["title_logo"].width))), Image.Resampling.LANCZOS)
    paste_centered(ti_ip, logo_ip, 660, 415)
    paste_centered(ti_ip, compose_framed_table_card(assets, fonts, abyss_bg, "ABYSS CARNIVAL", 1160, title_y_frac=0.355, title_h_frac=0.044, title_max_w_frac=0.25), 660, 1275)
    for jx, st in [(560, 0), (660, 1), (760, 0)]:
        paste_centered(ti_ip, assets["hud_jewels"][st].resize((68, 68), Image.Resampling.LANCZOS), jx, 1810)
    paste_centered(ti_ip, compose_labeled_button(assets["btn_play_normal"], fonts, "PLAY", 1100, tint_rgb=(255, 242, 165), glow_rgba=(255, 215, 45, 145)), 660, 2060)
    paste_centered(ti_ip, compose_labeled_button(assets["btn_menu_normal"], fonts, "TABLES", 980, tint_rgb=(175, 250, 255)), 660, 2325)
    paste_centered(ti_ip, compose_labeled_button(assets["btn_menu_normal"], fonts, "SCORES", 980, tint_rgb=(175, 250, 255)), 660, 2575)
    save_stripped_png(ti_ip.convert("RGB"), HERE / "preview_title_iphone.png")

    # Controls & Full ASCII 33..95 Proof Sheet
    sheet = Image.new("RGBA", (2200, 1620), (8, 12, 28, 255))
    paste_centered(sheet, render_glyph_string(fonts, "arcade_cyan", "MAXIMIZED INTERFACE CONTROLS & ASCII 33-95", 48, max_w=2040, tint_rgb=(255, 235, 145)), 1100, 72)
    for idx, key in enumerate(["ctrl_flip_left_normal", "ctrl_flip_left_pressed", "ctrl_flip_right_normal", "ctrl_flip_right_pressed"]):
        im = assets[key].resize((450, int(round(450 * assets[key].height / assets[key].width))), Image.Resampling.LANCZOS)
        paste_centered(sheet, im, 290 + idx * 540, 290)
    r2 = [("ctrl_launch_normal", 240), ("ctrl_launch_pressed", 240), ("ctrl_nudge_left_normal", 205), ("ctrl_nudge_left_pressed", 205),
          ("ctrl_nudge_right_normal", 205), ("ctrl_nudge_right_pressed", 205), ("ctrl_pause_normal", 195), ("ctrl_pause_pressed", 195)]
    for (key, sz), x in zip(r2, [195, 465, 735, 975, 1225, 1465, 1735, 1985]):
        paste_centered(sheet, assets[key].resize((sz, sz), Image.Resampling.LANCZOS), x, 640)
    paste_centered(sheet, compose_labeled_button(assets["btn_play_normal"], fonts, "PLAY", 640, tint_rgb=(255, 242, 165)), 430, 945)
    paste_centered(sheet, compose_labeled_button(assets["btn_play_pressed"], fonts, "PLAY", 640, tint_rgb=(255, 252, 200)), 1120, 945)
    paste_centered(sheet, compose_labeled_button(assets["btn_menu_normal"], fonts, "NORMAL", 620), 385, 1145)
    paste_centered(sheet, compose_labeled_button(assets["btn_menu_focused"], fonts, "FOCUSED", 620), 1100, 1145)
    paste_centered(sheet, compose_labeled_button(assets["btn_menu_pressed"], fonts, "PRESSED", 620), 1815, 1145)
    paste_centered(sheet, render_glyph_string(fonts, "score_gold", "123,456,789  +50X", 74, max_w=1320), 740, 1340)
    for i in range(6):
        paste_centered(sheet, assets["hud_jewels"][i].resize((76, 76), Image.Resampling.LANCZOS), 1545 + i * 100, 1340)
    ascii_proof = "!\"#$%&'()*+,-./0123456789:;<=>?@ [\\]^_"
    paste_centered(sheet, render_glyph_string(fonts, "arcade_cyan", ascii_proof, 52, max_w=2080, glow_rgba=(0, 240, 255, 95)), 1100, 1515)
    save_stripped_png(sheet.convert("RGB"), HERE / "preview_controls_sheet.png")

    ui_doc = {
        "schemaVersion": "4.0",
        "artDirection": "Maximized-Playfield Sculpted Arcade Hardware (Slim Top Bar, Apron/Flank Controls, Pearl-Free, Full ASCII 32..95)",
        "glyphMetrics": "export/glyphs_metrics.json",
        "responsiveRules": {
            "description": "Applies to ALL 12 reference devices AND arbitrary intermediate iPad Stage Manager / Split View / Slide Over window sizes.",
            "modeSelection": [
                "1. If desktop (Mac/Linux): use `desktop_keyboard` (table = 98% usable height + side backbox, keyboard controls).",
                "2. Else if usableWidth / usableHeight >= 1.05: use `landscape_side_panel` (table = 98% usable height, left thumb wing + right backbox/controls, ZERO playfield overlap).",
                "3. Else if usableWidth / usableHeight >= 0.62: use `ipad_portrait_docked` (slim top bar 46-64 pt, table ~87-89% usable height strictly above clean single-row bottom dock clear of 32pt corners, ZERO playfield overlap).",
                "4. Else if spareHeight below 100%-width table >= 104 pt: use `portrait_docked` (slim top bar + 100%-width table + clean single-row floating control dock centered below table with >= 58 pt flipper-to-nudge thumb clearance, ZERO playfield/control overlap).",
                "5. Else: use `portrait_compact_docked` (slim top bar + huge ~81% height table strictly above sleek 66pt single-row bottom dock, ZERO ball/plunger/flipper coverage on any table).",
            ],
            "tableScaling": "Scale each table evenly by its own layout.json units.width / units.height inside playfieldRectPt.",
            "minTouchTargetPt": 44.0,
            "simultaneousFlippersRequired": True,
            "ipadCornerKeepoutPt": {"bottomLeft": [32, 32], "bottomRight": [32, 32], "rule": "No control touchRectPt may intersect either 32x32 pt bottom window corner on iPadOS."},
            "hudStripBaysNorm": {"score": [0.0680, 0.3900, 0.5026, 0.4160], "status": [0.6250, 0.3900, 0.2390, 0.4160], "pauseCenter": [0.9240, 0.5984], "pauseDiamHNorm": 0.68},
            "hudPanelBaysNorm": {"score": [0.245, 0.172, 0.510, 0.124], "status": [0.245, 0.380, 0.510, 0.074], "mode": [0.245, 0.529, 0.510, 0.077], "mission": [0.245, 0.638, 0.510, 0.089]},
        },
        "sharedLayers": {
            "titleLogo": "export/title_logo.png",
            "titleBackdrop": "export/title_backdrop.png",
            "tableCardFrame": {"file": "export/table_card_frame.png", "windowNorm": [0.160, 0.280, 0.680, 0.560]},
            "dialogFrame": {"file": "export/dialog_frame.png", "contentNorm": [0.18, 0.23, 0.64, 0.60]},
            "hudJewels": {"file": "export/hud_jewels.png", "cellPx": [128, 128], "frames": ["unlit", "cyan", "magenta", "lime", "gold", "ultraviolet"]},
            "buttons": {
                "play": {"normal": "export/btn_play_normal.png", "pressed": "export/btn_play_pressed.png", "labelBayNorm": [0.28, 0.31, 0.44, 0.38], "font": "arcade_cyan"},
                "menu": {"normal": "export/btn_menu_normal.png", "focused": "export/btn_menu_focused.png", "pressed": "export/btn_menu_pressed.png", "labelBayNorm": [0.28, 0.31, 0.44, 0.38], "font": "arcade_cyan"},
            },
        },
        "tableSkins": {
            "abyss_carnival": {
                "hudStrip": "export/abyss_carnival/hud_strip.png",
                "hudDeck": "export/abyss_carnival/hud_deck.png",
                "hudPanel": "export/abyss_carnival/hud_panel.png",
                "controls": {
                    k: {"normal": f"export/abyss_carnival/ctrl_{k}_normal.png", "pressed": f"export/abyss_carnival/ctrl_{k}_pressed.png"}
                    for k in ("flip_left", "flip_right", "launch", "nudge_left", "nudge_right", "pause")
                },
            }
        },
        "layouts": layouts,
    }
    (HERE / "ui.json").write_text(json.dumps(ui_doc, indent=2) + "\n", encoding="utf-8")
    print("Wrote tools/art/interface/ui.json (v4.0) and ALL 9 maximized device gameplay + title previews!")


def _solve_and_validate_table_layouts(skin_slug: str) -> dict:
    """Compute & strictly validate all 12 gameplay layouts for a table skin using its real exported
    `hud_panel.png` and `ctrl_flip_left_normal.png` aspect ratios and its `TABLE_PLAY_SPECS` metrics."""
    skin_dir = EXPORT / skin_slug
    flip_im = Image.open(skin_dir / "ctrl_flip_left_normal.png")
    panel_im = Image.open(skin_dir / "hud_panel.png")
    dummy_assets = {"ctrl_flip_left_normal": flip_im, "hud_panel": panel_im}
    pf_ar = TABLE_PLAY_SPECS[skin_slug]["pf_ar"]
    panel_ar_real = panel_im.width / panel_im.height
    screen_defs = [
        ("iphone_se",         375,  667,  2, {"top": 20, "bottom": 0,  "left": 0,  "right": 0},  False, False),
        ("iphone_15",         393,  852,  3, {"top": 59, "bottom": 34, "left": 0,  "right": 0},  False, False),
        ("iphone_16_pro",     402,  874,  3, {"top": 62, "bottom": 34, "left": 0,  "right": 0},  False, False),
        ("iphone_16_pro_max", 440,  956,  3, {"top": 62, "bottom": 34, "left": 0,  "right": 0},  False, False),
        ("iphone_duo_outer",  466,  678,  3, {"top": 0,  "bottom": 34, "left": 0,  "right": 84}, False, False),
        ("iphone_duo_inner",  951,  669,  3, {"top": 0,  "bottom": 0,  "left": 0,  "right": 0},  False, False),
        ("ipad_11_portrait",  834,  1194, 2, {"top": 24, "bottom": 20, "left": 0,  "right": 0},  True,  False),
        ("ipad_11_landscape", 1194, 834,  2, {"top": 24, "bottom": 20, "left": 0,  "right": 0},  True,  False),
        ("ipad_13_portrait",  1024, 1366, 2, {"top": 24, "bottom": 20, "left": 0,  "right": 0},  True,  False),
        ("ipad_13_landscape", 1366, 1024, 2, {"top": 24, "bottom": 20, "left": 0,  "right": 0},  True,  False),
        ("ipad_split_view",   507,  1024, 2, {"top": 24, "bottom": 20, "left": 0,  "right": 0},  True,  False),
        ("desktop_mac_linux", 1280, 960,  1, {"top": 12, "bottom": 12, "left": 12, "right": 12}, False, True),
    ]
    layouts = {}
    for sname, w_pt, h_pt, sc, safe, is_ipad, kb in screen_defs:
        ls = compute_maximized_layout(sname, w_pt, h_pt, sc, safe, dummy_assets, pf_ar=pf_ar, is_ipad=is_ipad, keyboard_only=kb, skin_slug=skin_slug)
        pf_x0, pf_y0, pf_w0, pf_h0 = ls["playfieldRectPt"]
        if "hudPanel" in ls:
            _, _, pnw, pnh = ls["hudPanel"]["rectPt"]
            assert abs((pnw / pnh) - panel_ar_real) < 0.008, f"{skin_slug}.{sname} hudPanel AR drift {pnw/pnh:.4f} vs {panel_ar_real:.4f}"
        ctrl_boxes = []
        for cname, cs in ls["controls"].items():
            tx, ty, tw, th = cs["touchRectPt"]
            assert tw >= 44.0 and th >= 44.0, f"{skin_slug}.{sname}.{cname} touch {tw}x{th}pt < 44pt"
            assert tx >= safe["left"] - 0.5 and tx + tw <= w_pt - safe["right"] + 0.5, f"{skin_slug}.{sname}.{cname} X safe violation"
            assert ty >= safe["top"] - 0.5 and ty + th <= h_pt - safe["bottom"] + 0.5, f"{skin_slug}.{sname}.{cname} Y safe violation"
            if is_ipad:
                assert not ((tx < 32.0 and ty + th > h_pt - 32.0) or (tx + tw > w_pt - 32.0 and ty + th > h_pt - 32.0)), f"iPad corner violation {skin_slug}.{sname}.{cname}"
            for prev_name, (px0, py0, pw0, ph0) in ctrl_boxes:
                ox = min(tx + tw, px0 + pw0) - max(tx, px0)
                oy = min(ty + th, py0 + ph0) - max(ty, py0)
                assert not (ox > 0.5 and oy > 0.5), f"Gameplay touch overlap on {skin_slug}.{sname}: {prev_name} vs {cname} ({ox:.1f}x{oy:.1f}pt)"
            ctrl_boxes.append((cname, (tx, ty, tw, th)))
            pox = min(tx + tw, pf_x0 + pf_w0) - max(tx, pf_x0)
            poy = min(ty + th, pf_y0 + pf_h0) - max(ty, pf_y0)
            assert not (pox > 0.5 and poy > 0.5), f"Control {cname} overlaps playfield on {skin_slug}.{sname} ({pox:.1f}x{poy:.1f}pt)"
            if cname in ("nudge_left", "nudge_right", "launch", "pause"):
                acx, acy = cs["artCenterPx"][0] / sc, cs["artCenterPx"][1] / sc
                aaw, aah = cs["artSizePt"]
                assert tx <= acx - aaw / 2.0 + 0.15 and tx + tw >= acx + aaw / 2.0 - 0.15, (
                    f"{skin_slug}.{sname}.{cname} horizontal art outside touch"
                )
                assert ty <= acy - aah / 2.0 + 0.15 and ty + th >= acy + aah / 2.0 - 0.15, (
                    f"{skin_slug}.{sname}.{cname} vertical art outside touch"
                )
        if not kb:
            # Verify >= 54.0 pt thumb clearance from flipper center to nearest nudge touch edge!
            c_dists = {}
            for fc, nc in (("flip_left", "nudge_left"), ("flip_right", "nudge_right")):
                fx = ls["controls"][fc]["artCenterPx"][0] / sc
                fy = ls["controls"][fc]["artCenterPx"][1] / sc
                nx = ls["controls"][nc]["artCenterPx"][0] / sc
                ny = ls["controls"][nc]["artCenterPx"][1] / sc
                c_dists[fc] = math.hypot(fx - nx, fy - ny)
                ntx, nty, ntw, nth = ls["controls"][nc]["touchRectPt"]
                dx = max(ntx - fx, 0.0, fx - (ntx + ntw))
                dy = max(nty - fy, 0.0, fy - (nty + nth))
                dist = math.hypot(dx, dy)
                assert dist >= 54.0, f"{skin_slug}.{sname} {fc}->{nc} clearance {dist:.1f}pt < 54pt"
            if ls["mode"] in ("landscape_side_panel", "compact_landscape_strip"):
                assert abs(c_dists["flip_left"] - c_dists["flip_right"]) <= 1.0, (
                    f"{skin_slug}.{sname} asymmetric L/R nudge reach: L={c_dists['flip_left']:.1f} R={c_dists['flip_right']:.1f}"
                )
                assert c_dists["flip_right"] <= 100.0, f"{skin_slug}.{sname} right nudge too far ({c_dists['flip_right']:.1f}pt)"
        for dk in ("hudDeck", "hudDeckRight"):
            if dk not in ls:
                continue
            dx0, dy0, dw0, dh0 = ls[dk]["rectPt"]
            assert dx0 >= -0.5 and dy0 >= -0.5 and dx0 + dw0 <= w_pt + 0.5 and dy0 + dh0 <= h_pt + 0.5, (
                f"{skin_slug}.{sname} {dk} {ls[dk]['rectPt']} outside canvas {w_pt}x{h_pt}"
            )
            dox = min(dx0 + dw0, pf_x0 + pf_w0) - max(dx0, pf_x0)
            doy = min(dy0 + dh0, pf_y0 + pf_h0) - max(dy0, pf_y0)
            assert not (dox > 0.5 and doy > 0.5), f"{skin_slug}.{sname} {dk} overlaps playfield ({dox:.1f}x{doy:.1f}pt)"
            if "hudPanel" in ls:
                px0, py0, pw0, ph0 = ls["hudPanel"]["rectPt"]
                pox = min(dx0 + dw0, px0 + pw0) - max(dx0, px0)
                poy = min(dy0 + dh0, py0 + ph0) - max(dy0, py0)
                assert not (pox > 0.5 and poy > 0.5), f"{skin_slug}.{sname} {dk} overlaps hudPanel ({pox:.1f}x{poy:.1f}pt)"
            if ls["mode"] not in ("landscape_side_panel", "compact_landscape_strip"):
                # Strictly assert EVERY upright dock button's visible artwork lies inside screen, inside hudDeck, AND strictly below playfield!
                for cn in ("flip_left", "flip_right", "nudge_left", "nudge_right", "launch"):
                    cs = ls["controls"][cn]
                    acy = cs["artCenterPx"][1] / sc
                    aah = cs["artSizePt"][1]
                    ay0, ay1 = acy - aah / 2.0, acy + aah / 2.0
                    assert ay0 >= pf_y0 + pf_h0 - 0.15, f"{skin_slug}.{sname}.{cn} art top {ay0:.2f} overlaps playfield bottom {pf_y0+pf_h0:.2f}"
                    assert ay1 <= h_pt - safe["bottom"] + 0.15, f"{skin_slug}.{sname}.{cn} art bottom {ay1:.2f} exceeds usable bottom {h_pt - safe['bottom']:.2f}"
                    assert ay0 >= dy0 - 0.15 and ay1 <= dy0 + dh0 + 0.15, f"{skin_slug}.{sname}.{cn} art [{ay0:.2f},{ay1:.2f}] exceeds hudDeck [{dy0:.2f},{dy0+dh0:.2f}]"
            else:
                pod_btns = ("flip_left", "nudge_left") if dk == "hudDeck" else (
                    ("flip_right", "nudge_right", "launch") if ls["mode"] == "compact_landscape_strip" else ("flip_right", "nudge_right")
                )
                for cn in pod_btns:
                    cs = ls["controls"][cn]
                    acx, acy = cs["artCenterPx"][0] / sc, cs["artCenterPx"][1] / sc
                    aaw, aah = cs["artSizePt"]
                    assert acx - aaw / 2.0 >= dx0 - 0.25 and acx + aaw / 2.0 <= dx0 + dw0 + 0.25, f"{skin_slug}.{sname}.{cn} X outside {dk}"
                    assert acy - aah / 2.0 >= dy0 - 0.25 and acy + aah / 2.0 <= dy0 + dh0 + 0.25, f"{skin_slug}.{sname}.{cn} Y outside {dk}"
        layouts[sname] = ls

    # Also validate 16 unlisted common phones/iPads (incl. 375x812, 430x932, home-button iPads) & key resizable iPad windows >= 500x600!
    unlisted_extra = [
        ("iphone_13_mini",     375,  812, 3, {"top": 50, "bottom": 34, "left": 0, "right": 0}, False, False),
        ("iphone_390x844",     390,  844, 3, {"top": 47, "bottom": 34, "left": 0, "right": 0}, False, False),
        ("iphone_414x896",     414,  896, 2, {"top": 48, "bottom": 34, "left": 0, "right": 0}, False, False),
        ("iphone_420x912",     420,  912, 3, {"top": 68, "bottom": 34, "left": 0, "right": 0}, False, False),
        ("iphone_428x926",     428,  926, 3, {"top": 47, "bottom": 34, "left": 0, "right": 0}, False, False),
        ("iphone_430x932",     430,  932, 3, {"top": 59, "bottom": 34, "left": 0, "right": 0}, False, False),
        ("iphone_414x736",     414,  736, 3, {"top": 20, "bottom": 0,  "left": 0, "right": 0}, False, False),
        ("ipad_home_768x1024", 768, 1024, 2, {"top": 20, "bottom": 0,  "left": 0, "right": 0}, True,  False),
        ("ipad_home_810x1080", 810, 1080, 2, {"top": 20, "bottom": 0,  "left": 0, "right": 0}, True,  False),
        ("ipad_home_834x1112", 834, 1112, 2, {"top": 20, "bottom": 0,  "left": 0, "right": 0}, True,  False),
        ("ipad_mini_744x1133", 744, 1133, 2, {"top": 24, "bottom": 20, "left": 0, "right": 0}, True,  False),
        ("ipad_820x1180",      820, 1180, 2, {"top": 24, "bottom": 20, "left": 0, "right": 0}, True,  False),
        ("ipad_win_500x600",   500,  600, 2, {"top": 24, "bottom": 20, "left": 0, "right": 0}, True,  False),
        ("ipad_win_640x600",   640,  600, 2, {"top": 24, "bottom": 20, "left": 0, "right": 0}, True,  False),
        ("ipad_win_720x700",   720,  700, 2, {"top": 24, "bottom": 20, "left": 0, "right": 0}, True,  False),
        ("ipad_win_780x700",   780,  700, 2, {"top": 24, "bottom": 20, "left": 0, "right": 0}, True,  False),
        ("ipad_win_800x600",   800,  600, 2, {"top": 24, "bottom": 20, "left": 0, "right": 0}, True,  False),
        ("ipad_win_900x600",   900,  600, 2, {"top": 24, "bottom": 20, "left": 0, "right": 0}, True,  False),
        ("ipad_win_1024x768", 1024,  768, 2, {"top": 20, "bottom": 0,  "left": 0, "right": 0}, True,  False),
    ]
    for uname, uw_u, uh_u, usc, usafe, uipad, ukb in unlisted_extra:
        uls = compute_maximized_layout(uname, uw_u, uh_u, usc, usafe, dummy_assets, pf_ar=pf_ar, is_ipad=uipad, keyboard_only=ukb, skin_slug=skin_slug)
        pf_x0, pf_y0, pf_w0, pf_h0 = uls["playfieldRectPt"]
        if uls["mode"] == "landscape_side_panel":
            assert uls["hudPanel"]["texts"]["missionLine"]["fontSizePt"] >= 10.4, f"{skin_slug}.{uname} missionLine too small"
        if uls["mode"] == "compact_landscape_strip":
            assert uls["hudStrip"]["texts"]["ballStatus"]["fontSizePt"] >= 10.5, f"{skin_slug}.{uname} strip ballStatus too small"
            if uname == "ipad_win_640x600":
                assert pf_h0 >= 490.0, f"{skin_slug}.{uname} playfield height {pf_h0:.1f} too small"
            if uname in ("ipad_win_720x700", "ipad_win_780x700"):
                assert pf_h0 >= 585.0, f"{skin_slug}.{uname} playfield height {pf_h0:.1f} too small"
        for dk in ("hudDeck", "hudDeckRight"):
            if dk in uls:
                dx0, dy0, dw0, dh0 = uls[dk]["rectPt"]
                assert dx0 >= -0.5 and dy0 >= -0.5 and dx0 + dw0 <= uw_u + 0.5 and dy0 + dh0 <= uh_u + 0.5, f"Unlisted {skin_slug}.{uname}.{dk} off screen"
                assert not (min(dx0 + dw0, pf_x0 + pf_w0) - max(dx0, pf_x0) > 0.5 and min(dy0 + dh0, pf_y0 + pf_h0) - max(dy0, pf_y0) > 0.5), f"Unlisted {skin_slug}.{uname}.{dk} over table"
        uboxes = []
        for cn, cs in uls["controls"].items():
            acx, acy = cs["artCenterPx"][0] / usc, cs["artCenterPx"][1] / usc
            aaw, aah = cs["artSizePt"]
            ax0, ay0, ax1, ay1 = acx - aaw / 2.0, acy - aah / 2.0, acx + aaw / 2.0, acy + aah / 2.0
            tx, ty, tw, th = cs["touchRectPt"]
            assert ax0 >= -0.25 and ax1 <= uw_u + 0.25 and ay0 >= -0.25 and ay1 <= uh_u + 0.25, f"Unlisted {skin_slug}.{uname}.{cn} off screen"
            assert tx <= ax0 + 0.5 and tx + tw >= ax1 - 0.5 and ty <= ay0 + 0.5 and ty + th >= ay1 - 0.5, f"Unlisted {skin_slug}.{uname}.{cn} past touch"
            assert not (min(ax1, pf_x0 + pf_w0) - max(ax0, pf_x0) > 0.5 and min(ay1, pf_y0 + pf_h0) - max(ay0, pf_y0) > 0.5), f"Unlisted {skin_slug}.{uname}.{cn} over table"
            for pn, (px0, py0, pw0, ph0) in uboxes:
                assert not (min(tx + tw, px0 + pw0) - max(tx, px0) > 0.5 and min(ty + th, py0 + ph0) - max(ty, py0) > 0.5), f"Unlisted {skin_slug}.{uname} {pn} overlaps {cn}"
            uboxes.append((cn, (tx, ty, tw, th)))
    return layouts


def solve_validated_gameplay_layouts() -> tuple[dict, list[str]]:
    """Recompute & strictly validate all 12 gameplay layouts for the default shared skin (`abyss_carnival`)."""
    layouts = _solve_and_validate_table_layouts("abyss_carnival")
    mode_selection = [
        "1. If desktop (Mac/Linux): use `desktop_keyboard` (table = 98% usable height + native-aspect side backbox + exported Mac key legend plate & text specs, keyboard controls).",
        "2. Else if usableWidth / usableHeight >= 1.05 AND usableWidth >= 920 pt AND usableHeight >= 640 pt: use `landscape_side_panel` (table = 98% usable height, bilateral mirrored vertical matte side control pods `hudDeck` & `hudDeckRight` using `hud_deck_side.png` stretched cleanly behind left/right flipper+nudge stacks with identical ~85-93 pt thumb reach, native-aspect right score cabinet strictly above `hudDeckRight` with >= 7.8 pt real-text capitals across every table, ZERO playfield overlap).",
        "3. Else if usableWidth >= 600 pt AND usableWidth / usableHeight >= 0.90: use `compact_landscape_strip` (compact/short landscape & square iPad windows such as 640x600, 720x700, 780x700, 800x600, 900x664: readable 46-56 pt top LED score bar + full-height playfield with ZERO bottom dock stealing height + symmetric left `hudDeck` [flip_left + nudge_left] and right `hudDeckRight` [launch + nudge_right + flip_right] vertical matte pods).",
        "4. Else if usableWidth / usableHeight >= 0.62: use `ipad_portrait_docked` (generous readable 48-72 pt top bar on upright iPads & narrow 500-599 pt windows, maximized playfield with 2 pt breathing gap above 72-94 pt single-row bottom control bar backed by well-free flat dark `hud_deck.png`, flipper art height capped <= dockHeight - 6 pt, clear of 32pt corners, ZERO screen-edge clipping and ZERO playfield overlap).",
        "5. Else if usableHeight >= 720 pt: use `portrait_docked` (slim top bar + maximized playfield + single-row control bar backed by well-free flat dark `hud_deck.png` with width tiers 438/398/388/else + deterministic fitSingleRow shrink guarantee, ZERO playfield/control overlap or edge clipping including 375x812 and 430x932).",
        "6. Else: use `portrait_compact_docked` (slim top bar + maximized playfield with 2 pt breathing gap above sleek 64 pt [72 pt when spareHeight >= 74 pt] single-row control bar backed by well-free flat dark `hud_deck.png`, flipper art height capped <= dockHeight - 4 pt, ZERO screen-edge clipping and ZERO playfield overlap).",
    ]
    return layouts, mode_selection


def solve_all_table_gameplay_layouts() -> tuple[dict[str, dict], dict[str, dict]]:
    """Compute & strictly validate all 36 layouts (Abyss, Molten, Voltage x 12 devices) plus normalized skin specs."""
    all_layouts = {
        slug: _solve_and_validate_table_layouts(slug)
        for slug in ("abyss_carnival", "molten_sugar_kingdom", "neon_monster_jam")
    }
    return all_layouts, TABLE_PLAY_SPECS


def _normalize_control_pair_centered(src_n: Path, src_p: Path, canvas_w: int, canvas_h: int, target_max_w: int, target_max_h: int, thresh: int = 64) -> tuple[Image.Image, Image.Image, tuple[int, int]]:
    """Trim faint alpha dust cleanly (`alpha > thresh`) while keeping normal & pressed 100% pixel-locked,
    scale uniformly into `(target_max_w, target_max_h)`, and center dead-on `(canvas_w/2, canvas_h/2)`."""
    im_n = clean_alpha(Image.open(src_n), thresh=10)
    im_p = clean_alpha(Image.open(src_p), thresh=10)
    if im_p.size != im_n.size:
        im_p = im_p.resize(im_n.size, Image.Resampling.LANCZOS)
    mask = (np.asarray(im_n)[..., 3] > thresh) | (np.asarray(im_p)[..., 3] > thresh)
    ys, xs = np.nonzero(mask)
    x0, y0, x1, y1 = int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1
    bw, bh = x1 - x0, y1 - y0
    sc = min(target_max_w / bw, target_max_h / bh)
    nw, nh = max(1, int(round(bw * sc))), max(1, int(round(bh * sc)))
    ox, oy = (canvas_w - nw) // 2, (canvas_h - nh) // 2
    out = []
    for im in (im_n, im_p):
        sub = im.crop((x0, y0, x1, y1)).resize((nw, nh), Image.Resampling.LANCZOS)
        c = Image.new("RGBA", (canvas_w, canvas_h), (0, 0, 0, 0))
        c.alpha_composite(sub, (ox, oy))
        out.append(clean_alpha(c, thresh=10))
    return out[0], out[1], (nw, nh)


def export_flat_control_decks(masters_ui: Path):
    """Export well-free flat matte-dark single-row `hud_deck.png` control trays for every table skin,
    plus sculpted Mac keyboard legend plates (`hud_key_plate.png`) and exact-symmetry normalized nudge &
    flipper pairs for Molten Sugar Kingdom and Voltage Fang Festival."""
    deck_map = {
        "abyss_carnival": masters_ui / "hud_deck_flat_abyss.png",
        "molten_sugar_kingdom": masters_ui / "hud_deck_flat_molten.png",
        "neon_monster_jam": masters_ui / "hud_deck_flat_neon.png",
        "flight_academy": masters_ui / "hud_deck_flat_flight.png",
    }
    for slug, src in deck_map.items():
        if not src.exists():
            continue
        out_dir = EXPORT / slug
        if not out_dir.exists():
            continue
        hd = trim_alpha(Image.open(src), thresh=16, pad=2)
        hd = hd.resize((1600, int(round(1600 * hd.height / hd.width))), Image.Resampling.LANCZOS)
        hd_pad = Image.new("RGBA", (hd.width + 4, hd.height + 4), (0, 0, 0, 0))
        hd_pad.alpha_composite(hd, (2, 2))
        save_stripped_png(hd_pad, out_dir / "hud_deck.png", verify_corners=True)

    # Export vertical matte side control pods (`hud_deck_side.png`) for landscape left-wing controls
    side_deck_map = {
        "abyss_carnival": masters_ui / "hud_deck_side_abyss.png",
        "molten_sugar_kingdom": masters_ui / "hud_deck_side_molten.png",
        "neon_monster_jam": masters_ui / "hud_deck_side_neon.png",
    }
    for slug, src in side_deck_map.items():
        if not src.exists():
            continue
        out_dir = EXPORT / slug
        if not out_dir.exists():
            continue
        sd = trim_alpha(Image.open(src), thresh=16, pad=2)
        sd = sd.resize((900, int(round(900 * sd.height / sd.width))), Image.Resampling.LANCZOS)
        sd_pad = Image.new("RGBA", (sd.width + 4, sd.height + 4), (0, 0, 0, 0))
        sd_pad.alpha_composite(sd, (2, 2))
        save_stripped_png(sd_pad, out_dir / "hud_deck_side.png", verify_corners=True)

    # Export clean-glass & matte-control-bay tall cabinets for Molten Sugar Kingdom & Voltage Fang Festival
    panel_map = {
        "molten_sugar_kingdom": masters_ui / "hud_panel_molten_v2.png",
        "neon_monster_jam": masters_ui / "hud_panel_neon_v2.png",
    }
    for slug, src in panel_map.items():
        if not src.exists():
            continue
        out_dir = EXPORT / slug
        if not out_dir.exists():
            continue
        hp = trim_alpha(Image.open(src), thresh=16, pad=2)
        hp = hp.resize((1040, int(round(1040 * hp.height / hp.width))), Image.Resampling.LANCZOS)
        hp_pad = Image.new("RGBA", (hp.width + 4, hp.height + 4), (0, 0, 0, 0))
        hp_pad.alpha_composite(hp, (2, 2))
        save_stripped_png(hp_pad, out_dir / "hud_panel.png", verify_corners=True)

    # Export sculpted Mac keyboard help plates for Molten Sugar Kingdom & Voltage Fang Festival
    plate_map = {
        "molten_sugar_kingdom": masters_ui / "hud_key_plate_molten.png",
        "neon_monster_jam": masters_ui / "hud_key_plate_neon.png",
    }
    for slug, src in plate_map.items():
        if not src.exists():
            continue
        out_dir = EXPORT / slug
        if not out_dir.exists():
            continue
        pl = trim_alpha(Image.open(src), thresh=16, pad=2)
        pl = pl.resize((840, int(round(840 * pl.height / pl.width))), Image.Resampling.LANCZOS)
        pl_pad = Image.new("RGBA", (pl.width + 4, pl.height + 4), (0, 0, 0, 0))
        pl_pad.alpha_composite(pl, (2, 2))
        save_stripped_png(pl_pad, out_dir / "hud_key_plate.png", verify_corners=True)

    # Normalize Abyss Carnival square circular/chevron controls (exact 1:1 square & dead-centered 0.0%!)
    abyss_out = EXPORT / "abyss_carnival"
    if abyss_out.exists():
        for cname, csz, tsz in (
            ("launch", 512, 492),
            ("nudge_left", 384, 364),
            ("nudge_right", 384, 364),
            ("pause", 320, 304),
        ):
            sn = masters_ui / f"ctrl_{cname}_clean_normal.png"
            sp = masters_ui / f"ctrl_{cname}_clean_pressed.png"
            if sn.exists() and sp.exists():
                cn_im, cp_im, _ = _normalize_control_pair_centered(sn, sp, csz, csz, tsz, tsz, thresh=64)
                save_stripped_png(cn_im, abyss_out / f"ctrl_{cname}_normal.png", verify_corners=True)
                save_stripped_png(cp_im, abyss_out / f"ctrl_{cname}_pressed.png", verify_corners=True)

    # Normalize Molten Sugar Kingdom & Voltage Fang Festival controls (dead-centered, pixel-locked, twin-matched!)
    for slug, flip_canvas in (("molten_sugar_kingdom", (720, 464)), ("neon_monster_jam", (720, 412))):
        src_dir = masters_ui / slug
        out_dir = EXPORT / slug
        if not (src_dir.exists() and out_dir.exists()):
            continue
        # Center launch (512x512) & pause (320x320) cleanly on both skins (fixes neon pause -2.7%/-2.5%!)
        for cname, csz, tsz in (("launch", 512, 492), ("pause", 320, 304)):
            sn, sp = src_dir / f"ctrl_{cname}_normal.png", src_dir / f"ctrl_{cname}_pressed.png"
            if sn.exists() and sp.exists():
                cn_im, cp_im, _ = _normalize_control_pair_centered(sn, sp, csz, csz, tsz, tsz, thresh=64)
                save_stripped_png(cn_im, out_dir / f"ctrl_{cname}_normal.png", verify_corners=True)
                save_stripped_png(cp_im, out_dir / f"ctrl_{cname}_pressed.png", verify_corners=True)

        # Nudge pair: exact 384x384 square canvas, identical 364x364 centered opaque fill
        nl_n, nl_p, (nl_w, nl_h) = _normalize_control_pair_centered(
            src_dir / "ctrl_nudge_left_normal.png", src_dir / "ctrl_nudge_left_pressed.png", 384, 384, 364, 364, thresh=64
        )
        if slug == "molten_sugar_kingdom":
            # Mirror Molten's 4-cog clockwork copper frame so left & right nudges form a true matched pair!
            nr_n = nl_n.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
            nr_p = nl_p.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
            nr_w, nr_h = nl_w, nl_h
        else:
            nr_n, nr_p, (nr_w, nr_h) = _normalize_control_pair_centered(
                src_dir / "ctrl_nudge_right_normal.png", src_dir / "ctrl_nudge_right_pressed.png", 384, 384, 364, 364, thresh=64
            )
        assert abs(nl_w - nr_w) / max(nl_w, nr_w) <= 0.02 and abs(nl_h - nr_h) / max(nl_h, nr_h) <= 0.02, (
            f"{slug} nudge mismatch: L={nl_w}x{nl_h} vs R={nr_w}x{nr_h}"
        )
        save_stripped_png(nl_n, out_dir / "ctrl_nudge_left_normal.png", verify_corners=True)
        save_stripped_png(nl_p, out_dir / "ctrl_nudge_left_pressed.png", verify_corners=True)
        save_stripped_png(nr_n, out_dir / "ctrl_nudge_right_normal.png", verify_corners=True)
        save_stripped_png(nr_p, out_dir / "ctrl_nudge_right_pressed.png", verify_corners=True)

        # Flipper pair: pixel-locked identical silhouette & color-faithful pressed state!
        fw, fh = flip_canvas
        for side in ("flip_left", "flip_right"):
            if slug == "molten_sugar_kingdom":
                if side == "flip_left":
                    fn_p = masters_ui / "molten_ctrl_flip_left_normal_v2.png"
                    fp_p = masters_ui / "molten_ctrl_flip_left_pressed_v2.png"
                else:
                    fn_p = src_dir / "ctrl_flip_right_normal.png"
                    fp_p = masters_ui / "molten_ctrl_flip_right_pressed_v2.png"
            else:
                fn_p, fp_p = src_dir / f"ctrl_{side}_normal.png", src_dir / f"ctrl_{side}_pressed.png"
            if fn_p.exists() and fp_p.exists():
                fl_n, fl_p, _ = _normalize_control_pair_centered(fn_p, fp_p, fw, fh, fw - 24, fh - 20, thresh=64)
                save_stripped_png(fl_n, out_dir / f"ctrl_{side}_normal.png", verify_corners=True)
                save_stripped_png(fl_p, out_dir / f"ctrl_{side}_pressed.png", verify_corners=True)


def refresh_interface_gameplay_previews(layouts: dict, fonts: dict):
    """Redraw ALL 9 `tools/art/interface/preview_gameplay_*.png` directly from `ui.json["layouts"]`
    (reading `export/abyss_carnival/` and `tables/abyss_carnival/` strictly READ-ONLY!)."""
    mid_path = ABYSS_DIR / "preview_midgame_up.png"
    if not mid_path.exists():
        return
    abyss_lit = Image.open(mid_path).convert("RGBA")
    sur_ip = Image.open(ABYSS_DIR / "export" / "surround_iphone.png").convert("RGB")
    sur_ipad_p = Image.open(ABYSS_DIR / "export" / "surround_ipad.png").convert("RGB")
    sur_ipad_l = Image.open(ABYSS_DIR / "export" / "surround_ipad_landscape.png").convert("RGB")
    sur_mac = Image.open(ABYSS_DIR / "export" / "surround_mac.png").convert("RGB")

    skin = EXPORT / "abyss_carnival"
    jw_sh = Image.open(EXPORT / "hud_jewels.png").convert("RGBA")
    assets = {
        "hud_strip": Image.open(skin / "hud_strip.png").convert("RGBA"),
        "hud_deck": Image.open(skin / "hud_deck.png").convert("RGBA"),
        "hud_panel": Image.open(skin / "hud_panel.png").convert("RGBA"),
        "hud_jewels": [jw_sh.crop((i * 128, 0, (i + 1) * 128, 128)) for i in range(6)],
    }
    for cname in ("flip_left", "flip_right", "launch", "nudge_left", "nudge_right", "pause"):
        assets[f"ctrl_{cname}_normal"] = Image.open(skin / f"ctrl_{cname}_normal.png").convert("RGBA")

    preview_map = [
        ("preview_gameplay_iphone.png",         "iphone_16_pro_max", sur_ip),
        ("preview_gameplay_iphone_se.png",      "iphone_se",         sur_ip),
        ("preview_gameplay_duo_outer.png",      "iphone_duo_outer",  sur_ip),
        ("preview_gameplay_duo_inner.png",      "iphone_duo_inner",  sur_ipad_l),
        ("preview_gameplay_ipad_portrait.png",  "ipad_13_portrait",  sur_ipad_p),
        ("preview_gameplay_ipad_11_port.png",   "ipad_11_portrait",  sur_ipad_p),
        ("preview_gameplay_ipad_landscape.png", "ipad_13_landscape", sur_ipad_l),
        ("preview_gameplay_ipad_split.png",     "ipad_split_view",   sur_ipad_p),
        ("preview_gameplay_desktop.png",        "desktop_mac_linux", sur_mac),
    ]
    rendered_cache = {}
    for fname, skey, sur in preview_map:
        im = render_gameplay_from_spec(layouts[skey], assets, fonts, abyss_lit, sur)
        rendered_cache[skey] = im
        save_stripped_png(im, HERE / fname)

    # Also keep `tables/abyss_carnival/previews/preview_gameplay_<device>.png` 100% synced with ui.json!
    abyss_prev_dir = ABYSS_DIR / "previews"
    if abyss_prev_dir.is_dir():
        abyss_sur = {
            "iphone_se": sur_ip, "iphone_15": sur_ip, "iphone_16_pro": sur_ip,
            "iphone_16_pro_max": sur_ip, "iphone_duo_outer": sur_ip, "iphone_duo_inner": sur_ipad_l,
            "ipad_11_portrait": sur_ipad_p, "ipad_11_landscape": sur_ipad_l,
            "ipad_13_portrait": sur_ipad_p, "ipad_13_landscape": sur_ipad_l,
            "ipad_split_view": sur_ipad_p, "desktop_mac_linux": sur_mac,
        }
        for skey, sur in abyss_sur.items():
            im = rendered_cache.get(skey) or render_gameplay_from_spec(layouts[skey], assets, fonts, abyss_lit, sur)
            save_stripped_png(im, abyss_prev_dir / f"preview_gameplay_{skey}.png")
    print(f"Redrew all {len(preview_map)} `interface/preview_gameplay_*.png` + 12 `abyss_carnival/previews/preview_gameplay_*.png` strictly from ui.json['layouts']!")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--masters-dir", default=None, help="Path to external art masters root directory")
    ap.add_argument(
        "--mode",
        choices=["menus", "all", "gameplay"],
        default="menus",
        help="menus (default): build shared menu assets, refresh validated gameplay layouts & menuScreens in ui.json (preserving tableSkins), and menu previews; all: rebuild gameplay + menus; gameplay: legacy table HUD only.",
    )
    args = ap.parse_args()
    root = resolve_masters_root(args.masters_dir)
    masters_ui = root / "interface"
    fonts = build_glyph_sheets(masters_ui)
    if args.mode in ("all", "gameplay"):
        assets = export_shared_and_skin_assets(masters_ui, "abyss_carnival")
        build_all_screens_and_ui_json(root, assets, fonts)
    if args.mode in ("all", "menus"):
        import sys
        if str(HERE) not in sys.path:
            sys.path.insert(0, str(HERE))
        from menu_builder import build_menus_package
        helpers = {
            "clean_alpha": clean_alpha,
            "save_stripped_png": save_stripped_png,
            "trim_alpha": trim_alpha,
            "trim_group_locked": trim_group_locked,
            "center_crop_resize": center_crop_resize,
            "slice_grid_bands": slice_grid_bands,
            "render_glyph_string": render_glyph_string,
            "paste_centered": paste_centered,
            "solve_validated_gameplay_layouts": solve_validated_gameplay_layouts,
            "solve_all_table_gameplay_layouts": solve_all_table_gameplay_layouts,
        }
        export_flat_control_decks(masters_ui)
        new_layouts_pre, _ = solve_validated_gameplay_layouts()
        refresh_interface_gameplay_previews(new_layouts_pre, fonts)
        build_menus_package(root, fonts, helpers)


if __name__ == "__main__":
    main()
