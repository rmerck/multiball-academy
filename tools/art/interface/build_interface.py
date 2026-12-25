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
    (EXPORT / "glyphs_metrics.json").write_text(json.dumps(metrics, indent=2) + "\n", encoding="utf-8")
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


def compose_slim_strip(assets: dict, fonts: dict, width: int, height: int, score_str="48,925,400", ball_str="BALL 2 3X"):
    canvas = assets["hud_strip"].resize((width, height), Image.Resampling.LANCZOS).copy()
    # Left cyan score bay: x=0.075..0.580, y=0.35..0.82
    sc_im = render_glyph_string(fonts, "score_gold", score_str, int(round(height * 0.42)), max_w=int(round(width * 0.46)), glow_rgba=(255, 200, 50, 120))
    paste_centered(canvas, sc_im, width * 0.328, height * 0.585)
    # Right magenta status bay: x=0.618..0.848, y=0.35..0.82
    st_im = render_glyph_string(fonts, "arcade_cyan", ball_str, int(round(height * 0.25)), max_w=int(round(width * 0.21)), tint_rgb=(255, 130, 230), glow_rgba=(255, 30, 175, 110))
    paste_centered(canvas, st_im, width * 0.733, height * 0.585)
    # Right brass circular pause socket: center x=0.905, y=0.585
    pa_d = max(18, int(round(height * 0.64)))
    paste_centered(canvas, assets["ctrl_pause_normal"].resize((pa_d, pa_d), Image.Resampling.LANCZOS), width * 0.905, height * 0.585)
    return canvas


def compose_hud_panel(assets: dict, fonts: dict, height: int, include_touch_dock: bool = True,
                      mode_str="MAW MULTIBALL!", score_str="48,925,400", ball_str="BALL 2  3X", combo_str="3X COMBO +250K"):
    base = assets["hud_panel"]
    w = int(round(height * base.width / base.height))
    canvas = base.resize((w, height), Image.Resampling.LANCZOS).copy()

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
                             pf_ar: float = 640.0 / 960.0, is_ipad: bool = False, keyboard_only: bool = False):
    """
    Universal maximized-playfield layout solver across ALL 12 screens + arbitrary iPad windows!
    Guarantees ZERO control-to-control overlap AND ZERO playfield/ball/plunger/flipper coverage
    on ALL 4 tables (Flight Academy, Abyss Carnival, Molten Sugar Kingdom, Voltage Fang Festival):
      1. `desktop_keyboard` (Mac/Linux): 98% usable height + side backbox, keyboard controls.
      2. `landscape_side_panel` (uw/uh >= 1.05): 98% usable height + left thumb wing + right backbox/controls.
      3. `ipad_portrait_docked` (0.62 <= uw/uh < 1.05, e.g. iPad 11 & 13 Portrait): Slim top bar +
         table spanning ~87-89% usable height + clean single-row bottom dock clear of 32pt corners!
      4. `portrait_docked` (uw/uh < 0.62 AND >= 104 pt spare height below 100%-width table, e.g.
         iPhone 15/16/ProMax, iPad Split View): Slim top bar + 100%-width table + clean 2-row
         non-overlapping dock below table (ZERO playfield overlap, ZERO control overlap!).
      5. `portrait_compact_docked` (tight portrait: iPhone SE, Duo Outer): Slim top bar +
         huge ~81% height playfield + sleek single-row 66pt bottom dock strictly BELOW playfield
         (ZERO ball, plunger, or flipper coverage on any table!).
    """
    W_px, H_px = w_pt * scale, h_pt * scale
    ux0_pt, uy0_pt = float(safe["left"]), float(safe["top"])
    ux1_pt, uy1_pt = float(w_pt - safe["right"]), float(h_pt - safe["bottom"])
    uw_pt, uh_pt = ux1_pt - ux0_pt, uy1_pt - uy0_pt
    flip_ar = assets["ctrl_flip_left_normal"].height / assets["ctrl_flip_left_normal"].width  # ~0.551
    panel_ar = assets["hud_panel"].width / assets["hud_panel"].height                        # ~0.513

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

    def mk_single_row_controls(dock_x_pt: float, dock_y_pt: float, dock_w_pt: float, dock_h_pt: float,
                               fl_w: float, nd_d: float, ln_d: float, fl_tw: float, nd_tw: float, ln_tw: float, gap_x: float,
                               nd_th_override: float | None = None, ln_th_override: float | None = None):
        """Sleek single-row ergonomic bottom control bar (`[FLIP L] [NUDGE L] [LAUNCH] [NUDGE R] [FLIP R]`)
        used across ALL portrait devices — keeps huge comfortable controls with >= 56-67 pt thumb clearance
        from flipper center to nudge edge (ZERO blade overlap!), 100% of every dedicated button's art strictly
        inside its own touchRectPt, ZERO playfield coverage, and ZERO overlap!"""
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
        pa_tcy = min(strip_y_pt + strip_h_pt - 22.0, pa_cy_pt)
        return {
            "pause":       mk_ctrl(pa_cx_pt, pa_cy_pt, pa_d_pt, pa_d_pt, 0.0, 0.0, touch_override=(pa_cx_pt, pa_tcy, 46.0, 44.0)),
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

    # -------------------------------------------------------------------------
    # MODE 1 & 2: LANDSCAPE & DESKTOP (98% usable height!)
    # -------------------------------------------------------------------------
    if keyboard_only or (uw_pt / uh_pt >= 1.05):
        pf_h_pt = uh_pt * 0.98
        pf_w_pt = pf_h_pt * pf_ar
        pf_y_pt = uy0_pt + (uh_pt - pf_h_pt) / 2.0

        if keyboard_only:
            panel_h_pt = uh_pt * 0.88
            panel_w_pt = panel_h_pt * panel_ar
            gap_pt = 32.0
            tot_w = pf_w_pt + gap_pt + panel_w_pt
            pf_x_pt = ux0_pt + (uw_pt - tot_w) / 2.0
            panel_x_pt = pf_x_pt + pf_w_pt + gap_pt
            panel_y_pt = uy0_pt + (uh_pt - panel_h_pt) / 2.0
        else:
            # Ergonomic left thumb wing sized strictly to fit flipper + nudge cleanly outside playfield!
            left_wing_pt = min(180.0, max(156.0, (uw_pt - pf_w_pt) * 0.34))
            pf_x_pt = ux0_pt + left_wing_pt
            right_avail_pt = ux1_pt - (pf_x_pt + pf_w_pt) - 10.0
            panel_h_pt = min(uh_pt * 0.76, (right_avail_pt - 12.0) / panel_ar)
            panel_w_pt = panel_h_pt * panel_ar
            panel_x_pt = pf_x_pt + pf_w_pt + max(8.0, (right_avail_pt - panel_w_pt) / 2.0)
            panel_y_pt = uy0_pt + 6.0

        def pbay(x0f, y0f, wf, hf):
            bx, by, bw, bh = panel_x_pt + panel_w_pt * x0f, panel_y_pt + panel_h_pt * y0f, panel_w_pt * wf, panel_h_pt * hf
            return [int(round(bx * scale)), int(round(by * scale)), int(round(bw * scale)), int(round(bh * scale))], [round(bx, 2), round(by, 2), round(bw, 2), round(bh, 2)]

        sb_px, sb_pt = pbay(0.245, 0.172, 0.510, 0.124)
        bb_px, bb_pt = pbay(0.245, 0.380, 0.510, 0.074)
        mb_px, mb_pt = pbay(0.245, 0.529, 0.510, 0.077)
        ob_px, ob_pt = pbay(0.245, 0.638, 0.510, 0.089)

        layout = {
            "mode": "desktop_keyboard" if keyboard_only else "landscape_side_panel",
            "canvasPt": [w_pt, h_pt],
            "canvasPx": [W_px, H_px],
            "scaleFactor": scale,
            "safeInsetsPt": safe,
            "playfieldRectPx": [int(round(pf_x_pt * scale)), int(round(pf_y_pt * scale)), int(round(pf_w_pt * scale)), int(round(pf_h_pt * scale))],
            "playfieldRectPt": [round(pf_x_pt, 2), round(pf_y_pt, 2), round(pf_w_pt, 2), round(pf_h_pt, 2)],
            "hudPanel": {
                "rectPx": [int(round(panel_x_pt * scale)), int(round(panel_y_pt * scale)), int(round(panel_w_pt * scale)), int(round(panel_h_pt * scale))],
                "scoreBayPx": sb_px, "scoreBayPt": sb_pt,
                "statusBayPx": bb_px, "statusBayPt": bb_pt,
                "modeBayPx": mb_px, "modeBayPt": mb_pt,
                "missionBayPx": ob_px, "missionBayPt": ob_pt,
                "jewelCentersPx": [[int(round((panel_x_pt + panel_w_pt * xf) * scale)), int(round((panel_y_pt + panel_h_pt * 0.742) * scale))] for xf in [0.325, 0.395, 0.465, 0.535, 0.605, 0.675]],
            },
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

        fl_w_pt = min(142.0, max(116.0, left_wing_pt - 20.0))
        fl_h_pt = fl_w_pt * flip_ar
        nd_pt = min(66.0, max(52.0, left_wing_pt * 0.40))
        ln_d_pt = max(50.0, panel_w_pt * 0.275)
        pa_d_pt = max(44.0, panel_w_pt * 0.215)

        # Keep bottom controls cleanly ABOVE iPad 32pt corner zone AND strictly OUTSIDE playfield!
        fl_touch_h = max(68.0, fl_h_pt)
        bottom_clear = max(36.0, float(safe["bottom"]) + 8.0) if is_ipad else 12.0
        fl_cy_pt = min(uy1_pt - fl_touch_h / 2.0 - 8.0, float(h_pt) - bottom_clear - fl_touch_h / 2.0)
        fl_cx_pt = ux0_pt + left_wing_pt * 0.50
        nl_cx_pt = fl_cx_pt
        nl_cy_pt = fl_cy_pt - fl_touch_h / 2.0 - nd_pt / 2.0 - 16.0

        fr_cx_pt = ux1_pt - fl_w_pt / 2.0 - 14.0
        fr_cy_pt = fl_cy_pt
        nr_cx_pt = pf_x_pt + pf_w_pt + nd_pt / 2.0 + 16.0
        if nr_cx_pt + nd_pt / 2.0 + 10.0 > fr_cx_pt - fl_w_pt / 2.0:
            nr_cx_pt = fr_cx_pt
            nr_cy_pt = fl_cy_pt - fl_touch_h / 2.0 - nd_pt / 2.0 - 14.0
        else:
            nr_cy_pt = fl_cy_pt
        ln_cx_pt, ln_cy_pt = panel_x_pt + panel_w_pt * 0.375, panel_y_pt + panel_h_pt * 0.878
        pa_cx_pt, pa_cy_pt = panel_x_pt + panel_w_pt * 0.665, panel_y_pt + panel_h_pt * 0.878

        layout["controls"] = {
            "flip_left":   mk_ctrl(fl_cx_pt, fl_cy_pt, fl_w_pt, fl_h_pt, 100.0, 68.0, angle_deg=12.0),
            "nudge_left":  mk_ctrl(nl_cx_pt, nl_cy_pt, nd_pt,   nd_pt,   nd_pt + 1.0,  nd_pt + 1.0),
            "flip_right":  mk_ctrl(fr_cx_pt, fr_cy_pt, fl_w_pt, fl_h_pt, 100.0, 68.0, angle_deg=-12.0),
            "nudge_right": mk_ctrl(nr_cx_pt, nr_cy_pt, nd_pt,   nd_pt,   nd_pt + 1.0,  nd_pt + 1.0),
            "launch":      mk_ctrl(ln_cx_pt, ln_cy_pt, ln_d_pt, ln_d_pt, ln_d_pt + 1.0, ln_d_pt + 1.0),
            "pause":       mk_ctrl(pa_cx_pt, pa_cy_pt, pa_d_pt, pa_d_pt, pa_d_pt + 1.0, pa_d_pt + 1.0),
        }
        return layout

    # -------------------------------------------------------------------------
    # ALL PORTRAIT MODES SHARE THE ULTRA-SLIM TOP LED SCOREBOARD BAR (`hud_strip_slim`)
    # Sized cleanly (`46-60 pt`) so LED Status Board callouts stay >= 10.5 pt caps while maximizing playfield!
    # -------------------------------------------------------------------------
    is_compact_portrait = (uw_pt / uh_pt < 0.62) and ((uh_pt - 46.0 - (uw_pt / pf_ar)) < 104.0)
    is_ipad_portrait = (uw_pt / uh_pt >= 0.62)
    strip_w_pt = min(uw_pt, 580.0 if uw_pt > 680.0 else uw_pt)
    if is_compact_portrait:
        strip_h_pt = 46.0
        gap_pt = 0.0
    elif is_ipad_portrait:
        strip_h_pt = 46.0
        gap_pt = 0.0
    else:
        strip_h_pt = max(50.0, min(60.0, strip_w_pt / 7.35))
        gap_pt = 4.0
    strip_x_pt = ux0_pt + (uw_pt - strip_w_pt) / 2.0
    strip_y_pt = uy0_pt

    def mk_strip_meta():
        sb = [strip_x_pt + strip_w_pt * 0.056, strip_y_pt + strip_h_pt * 0.395, strip_w_pt * 0.526, strip_h_pt * 0.360]
        st = [strip_x_pt + strip_w_pt * 0.616, strip_y_pt + strip_h_pt * 0.395, strip_w_pt * 0.238, strip_h_pt * 0.360]
        return {
            "rectPx": [int(round(strip_x_pt * scale)), int(round(strip_y_pt * scale)), int(round(strip_w_pt * scale)), int(round(strip_h_pt * scale))],
            "scoreBayPx": [int(round(v * scale)) for v in sb], "scoreBayPt": [round(v, 2) for v in sb],
            "statusBayPx": [int(round(v * scale)) for v in st], "statusBayPt": [round(v, 2) for v in st],
        }

    pa_d_pt = min(42.0, max(36.0, strip_h_pt * 0.78))
    pa_cx_pt = strip_x_pt + strip_w_pt * 0.905
    pa_cy_pt = strip_y_pt + strip_h_pt * 0.585

    avail_h_pt = uh_pt - strip_h_pt - gap_pt

    # -------------------------------------------------------------------------
    # MODE 3: IPAD UPRIGHT SINGLE-ROW ERGONOMIC BAR (`0.62 <= uw/uh < 1.05` — iPad 11 & 13 Portrait!)
    # Reclaims FULL playfield width (686.7 pt on iPad 11 / 798.7 pt on iPad 13 — matching/exceeding v1!)
    # with BIGGER full-size controls (154x85 / 76 / 52 on iPad 11; 164x91 / 80 / 54 on iPad 13) in one
    # sleek floating row clear of iPadOS 32pt bottom corners and with 0.00 sq pt playfield overlap!
    # -------------------------------------------------------------------------
    if is_ipad_portrait:
        is_13 = (uw_pt >= 960.0)
        dock_h_pt = 78.0 if is_13 else 74.0
        dock_x_pt = ux0_pt + 34.0
        dock_w_pt = uw_pt - 68.0
        dock_y_pt = uy1_pt - dock_h_pt
        pf_avail_h_pt = (dock_y_pt - gap_pt) - (strip_y_pt + strip_h_pt + gap_pt)
        pf_h_pt = pf_avail_h_pt
        pf_w_pt = pf_h_pt * pf_ar
        if pf_w_pt > uw_pt * 0.96:
            pf_w_pt = uw_pt * 0.96
            pf_h_pt = pf_w_pt / pf_ar
        pf_x_pt = ux0_pt + (uw_pt - pf_w_pt) / 2.0
        pf_y_pt = strip_y_pt + strip_h_pt + gap_pt + (pf_avail_h_pt - pf_h_pt) / 2.0

        ctrls = mk_single_row_controls(
            dock_x_pt, dock_y_pt, dock_w_pt, dock_h_pt,
            fl_w=164.0 if is_13 else 154.0,
            nd_d=54.0 if is_13 else 52.0,
            ln_d=78.0 if is_13 else 74.0,
            fl_tw=172.0 if is_13 else 162.0,
            nd_tw=56.0 if is_13 else 54.0,
            ln_tw=82.0 if is_13 else 78.0,
            gap_x=58.0 if is_13 else 46.0,
        )
        ctrl_x0 = ctrls["flip_left"]["artCenterPx"][0] / scale - ctrls["flip_left"]["artSizePt"][0] / 2.0
        ctrl_x1 = ctrls["flip_right"]["artCenterPx"][0] / scale + ctrls["flip_right"]["artSizePt"][0] / 2.0
        deck_w_pt = min(uw_pt - 32.0, (ctrl_x1 - ctrl_x0) + 60.0)
        deck_x_pt = ux0_pt + (uw_pt - deck_w_pt) / 2.0
        deck_y_pt = pf_y_pt + pf_h_pt
        deck_h_pt = min(float(h_pt) - deck_y_pt - 2.0, dock_h_pt + min(18.0, float(safe["bottom"])))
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
    # MODE 4 & 5: NARROW PORTRAIT (`uw/uh < 0.62`: All iPhones + Duo Outer + iPad Split View!)
    # - Tall-spare portrait (`iphone_15`, `iphone_16_pro`, `iphone_16_pro_max`, `ipad_split_view`):
    #   100%-width playfield + well-free flat dark single-row control tray with >= 58-67 pt thumb clearance!
    # - Tight portrait (`iphone_se`, `iphone_duo_outer`): sleek 54pt single-row control bar backed by a
    #   flush well-free dark control tray strictly below maximized playfield (ZERO playfield coverage!).
    # -------------------------------------------------------------------------
    pf_w_pt = uw_pt
    pf_h_pt = pf_w_pt / pf_ar
    pf_x_pt = ux0_pt + (uw_pt - pf_w_pt) / 2.0
    pf_y_pt = strip_y_pt + strip_h_pt + gap_pt
    spare_h_pt = uy1_pt - (pf_y_pt + pf_h_pt)

    if spare_h_pt >= 104.0:
        # Tall-spare portrait (`iphone_15`, `iphone_16_pro`, `iphone_16_pro_max`, `ipad_split_view`):
        # Clean, uncluttered single-row control console centered vertically in the generous spare band
        # below the 100%-width playfield — backed by the well-free dark matte `hud_deck.png` tray so all
        # 5 buttons pop cleanly off the scenery with 58-67 pt thumb clearance (0.0 pt blade overlap) and
        # 100% of every dedicated button's visible artwork inside its own touchRectPt!
        dock_x_pt = ux0_pt + (34.0 if is_ipad else 0.0)
        dock_w_pt = uw_pt - (68.0 if is_ipad else 0.0)
        if dock_w_pt >= 430.0:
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
        else:
            fl_w_d, fl_tw_d = 104.0, 111.0
            nd_d_d, nd_tw_d = 45.0, 46.5
            ln_d_d, ln_tw_d = 58.0, 60.0
            gap_d = 3.0
            dock_h_pref = 72.0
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
        # Tight portrait (iPhone SE, Duo Outer): sleek 54pt single-row control bar backed by flush well-free dark tray!
        dock_x_pt = ux0_pt
        dock_w_pt = uw_pt
        dock_h_pt = 54.0
        dock_y_pt = uy1_pt - dock_h_pt
        pf_avail_h_pt = (dock_y_pt - gap_pt) - (strip_y_pt + strip_h_pt + gap_pt)
        pf_h_pt = pf_avail_h_pt
        pf_w_pt = pf_h_pt * pf_ar
        if pf_w_pt > uw_pt:
            pf_w_pt = uw_pt
            pf_h_pt = pf_w_pt / pf_ar
        pf_x_pt = ux0_pt + (uw_pt - pf_w_pt) / 2.0
        pf_y_pt = strip_y_pt + strip_h_pt + gap_pt + (pf_avail_h_pt - pf_h_pt) / 2.0
        fl_tw_c = 111.0 if uw_pt >= 380.0 else 107.0
        ctrls = mk_single_row_controls(
            dock_x_pt, dock_y_pt, dock_w_pt, dock_h_pt,
            fl_w=108.0 if uw_pt >= 380.0 else 104.0,
            nd_d=44.0,
            ln_d=54.0,
            fl_tw=fl_tw_c,
            nd_tw=44.0,
            ln_tw=56.0,
            gap_x=2.5,
        )
        deck_y_pt = pf_y_pt + pf_h_pt
        deck_h_pt = min(float(h_pt) - deck_y_pt, dock_h_pt + min(22.0, float(safe["bottom"])))
        return {
            "mode": "portrait_compact_docked",
            "singleRowControls": True,
            "canvasPt": [w_pt, h_pt], "canvasPx": [W_px, H_px], "scaleFactor": scale, "safeInsetsPt": safe,
            "playfieldRectPx": [int(round(pf_x_pt * scale)), int(round(pf_y_pt * scale)), int(round(pf_w_pt * scale)), int(round(pf_h_pt * scale))],
            "playfieldRectPt": [round(pf_x_pt, 2), round(pf_y_pt, 2), round(pf_w_pt, 2), round(pf_h_pt, 2)],
            "hudStrip": mk_strip_meta(),
            "hudDeck": mk_hud_deck(dock_x_pt, deck_y_pt, dock_w_pt, deck_h_pt),
            "controls": ctrls,
        }


def render_gameplay_from_spec(spec: dict, assets: dict, fonts: dict, table_lit: Image.Image, surround_im: Image.Image,
                              mode_str="MAW MULTIBALL!", score_str="48,925,400", ball_str="BALL 2 3X", combo_str="3X COMBO +250K") -> Image.Image:
    W_px, H_px = spec["canvasPx"]
    canvas = center_crop_resize(surround_im.convert("RGB"), W_px, H_px).convert("RGBA")

    # Playfield
    px, py, pw, ph = spec["playfieldRectPx"]
    canvas.alpha_composite(table_lit.resize((pw, ph), Image.Resampling.LANCZOS), (px, py))

    mode = spec["mode"]
    if mode in ("portrait_docked", "portrait_compact_docked", "portrait_compact_overlay", "ipad_portrait_docked", "ipad_portrait_flanked"):
        sx, sy, sw, sh = spec["hudStrip"]["rectPx"]
        canvas.alpha_composite(compose_slim_strip(assets, fonts, sw, sh, score_str=score_str, ball_str=ball_str), (sx, sy))
        if "hudDeck" in spec:
            dx, dy, dw, dh = spec["hudDeck"]["rectPx"]
            canvas.alpha_composite(assets["hud_deck"].resize((dw, dh), Image.Resampling.LANCZOS), (dx, dy))
        for cname in ["nudge_left", "nudge_right", "flip_left", "flip_right", "launch"]:
            cs = spec["controls"][cname]
            im = assets[f"ctrl_{cname}_normal"].resize(tuple(cs["artSizePx"]), Image.Resampling.LANCZOS)
            if cs["angleDeg"] != 0.0:
                im = im.rotate(-cs["angleDeg"], resample=Image.Resampling.BICUBIC, expand=True)
            paste_with_shadow(canvas, im, cs["artCenterPx"][0], cs["artCenterPx"][1])
    else:
        kx, ky, kw, kh = spec["hudPanel"]["rectPx"]
        kb = (mode == "desktop_keyboard")
        panel_im = compose_hud_panel(assets, fonts, kh, include_touch_dock=not kb, mode_str=mode_str, score_str=score_str, ball_str=ball_str, combo_str=combo_str)
        canvas.alpha_composite(panel_im, (kx, ky))
        if not kb:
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
            "hudStripBaysNorm": {"score": [0.075, 0.34, 0.505, 0.48], "status": [0.618, 0.34, 0.230, 0.48], "pauseCenter": [0.905, 0.585]},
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


def solve_validated_gameplay_layouts() -> tuple[dict, list[str]]:
    """Recompute & strictly validate all 12 gameplay layouts using existing exported aspect ratios (read-only!).
    Never touches sibling table export folders or `preview_gameplay_*.png`."""
    flip_im = Image.open(EXPORT / "abyss_carnival" / "ctrl_flip_left_normal.png")
    panel_im = Image.open(EXPORT / "abyss_carnival" / "hud_panel.png")
    dummy_assets = {"ctrl_flip_left_normal": flip_im, "hud_panel": panel_im}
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
        ls = compute_maximized_layout(sname, w_pt, h_pt, sc, safe, dummy_assets, pf_ar=640.0 / 960.0, is_ipad=is_ipad, keyboard_only=kb)
        pf_x0, pf_y0, pf_w0, pf_h0 = ls["playfieldRectPt"]
        ctrl_boxes = []
        for cname, cs in ls["controls"].items():
            tx, ty, tw, th = cs["touchRectPt"]
            assert tw >= 44.0 and th >= 44.0, f"{sname}.{cname} touch {tw}x{th}pt < 44pt"
            assert tx >= safe["left"] - 0.5 and tx + tw <= w_pt - safe["right"] + 0.5, f"{sname}.{cname} X safe violation"
            assert ty >= safe["top"] - 0.5 and ty + th <= h_pt - safe["bottom"] + 0.5, f"{sname}.{cname} Y safe violation"
            if is_ipad:
                assert not ((tx < 32.0 and ty + th > h_pt - 32.0) or (tx + tw > w_pt - 32.0 and ty + th > h_pt - 32.0)), f"iPad corner violation {sname}.{cname}"
            for prev_name, (px0, py0, pw0, ph0) in ctrl_boxes:
                ox = min(tx + tw, px0 + pw0) - max(tx, px0)
                oy = min(ty + th, py0 + ph0) - max(ty, py0)
                assert not (ox > 0.5 and oy > 0.5), f"Gameplay touch overlap on {sname}: {prev_name} vs {cname} ({ox:.1f}x{oy:.1f}pt)"
            ctrl_boxes.append((cname, (tx, ty, tw, th)))
            pox = min(tx + tw, pf_x0 + pf_w0) - max(tx, pf_x0)
            poy = min(ty + th, pf_y0 + pf_h0) - max(ty, pf_y0)
            assert not (pox > 0.5 and poy > 0.5), f"Control {cname} overlaps playfield on {sname} ({pox:.1f}x{poy:.1f}pt)"
            if cname in ("nudge_left", "nudge_right", "launch", "pause"):
                acx, acy = cs["artCenterPx"][0] / sc, cs["artCenterPx"][1] / sc
                aaw, aah = cs["artSizePt"]
                assert tx <= acx - aaw / 2.0 + 0.15 and tx + tw >= acx + aaw / 2.0 - 0.15, (
                    f"{sname}.{cname} horizontal art [{acx - aaw/2:.1f}..{acx + aaw/2:.1f}] outside touch [{tx:.1f}..{tx+tw:.1f}]"
                )
                assert ty <= acy - aah / 2.0 + 0.15 and ty + th >= acy + aah / 2.0 - 0.15, (
                    f"{sname}.{cname} vertical art [{acy - aah/2:.1f}..{acy + aah/2:.1f}] outside touch [{ty:.1f}..{ty+th:.1f}]"
                )
        layouts[sname] = ls
        if "hudDeck" in ls:
            dx0, dy0, dw0, dh0 = ls["hudDeck"]["rectPt"]
            assert dx0 >= -0.5 and dy0 >= -0.5 and dx0 + dw0 <= w_pt + 0.5 and dy0 + dh0 <= h_pt + 0.5, (
                f"{sname} hudDeck {ls['hudDeck']['rectPt']} outside canvas {w_pt}x{h_pt}"
            )
            dox = min(dx0 + dw0, pf_x0 + pf_w0) - max(dx0, pf_x0)
            doy = min(dy0 + dh0, pf_y0 + pf_h0) - max(dy0, pf_y0)
            assert not (dox > 0.5 and doy > 0.5), f"{sname} hudDeck overlaps playfield ({dox:.1f}x{doy:.1f}pt)"
    mode_selection = [
        "1. If desktop (Mac/Linux): use `desktop_keyboard` (table = 98% usable height + side backbox, keyboard controls).",
        "2. Else if usableWidth / usableHeight >= 1.05: use `landscape_side_panel` (table = 98% usable height, left thumb wing + right backbox/controls, ZERO playfield overlap).",
        "3. Else if usableWidth / usableHeight >= 0.62: use `ipad_portrait_docked` (slim top bar 46 pt, maximized playfield strictly above single-row bottom control bar backed by well-free flat dark `hud_deck.png` flush below playfield into the bottom safe margin, clear of 32pt corners, ZERO playfield overlap).",
        "4. Else if spareHeight below 100%-width table >= 104 pt: use `portrait_docked` (slim top bar + 100%-width playfield + single-row control bar backed by well-free flat dark `hud_deck.png` centered below playfield with >= 58 pt flipper-to-nudge thumb clearance, ZERO playfield/control overlap).",
        "5. Else: use `portrait_compact_docked` (slim top bar + maximized playfield strictly above sleek 54pt single-row control bar backed by flush well-free flat dark `hud_deck.png`, ZERO playfield overlap).",
    ]
    return layouts, mode_selection


def export_flat_control_decks(masters_ui: Path):
    """Export well-free flat matte-dark single-row `hud_deck.png` control trays for every table skin
    without touching any other file in sibling skin folders."""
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
    for fname, skey, sur in preview_map:
        save_stripped_png(render_gameplay_from_spec(layouts[skey], assets, fonts, abyss_lit, sur), HERE / fname)
    print(f"Redrew all {len(preview_map)} `preview_gameplay_*.png` directly from updated ui.json['layouts']!")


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
        }
        export_flat_control_decks(masters_ui)
        new_layouts_pre, _ = solve_validated_gameplay_layouts()
        refresh_interface_gameplay_previews(new_layouts_pre, fonts)
        build_menus_package(root, fonts, helpers)


if __name__ == "__main__":
    main()
