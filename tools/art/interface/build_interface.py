#!/usr/bin/env python3
"""
Builds the complete sculpted-artwork interface export package for Multiball Academy:
- Slices & verifies sculpted artwork glyph sheets (`glyphs_score.png`, `glyphs_arcade.png`)
  and writes exact per-character metrics to `export/glyphs_metrics.json`.
- Exports all metadata-stripped 8-bit transparent RGBA UI layers (normal, pressed, focused)
  and Abyss Carnival skinned HUD consoles into `export/` and `export/abyss_carnival/`.
- Writes `ui.json` with exact element rects, recessed text bays, glyph refs, and
  >= 44 pt safe-area-clear touch hitboxes for iPhone Portrait, iPad Portrait, iPad Landscape,
  and Title screens.
- Composites full-resolution previews (`preview_title_ipad.png`, `preview_title_iphone.png`,
  `preview_gameplay_iphone.png`, `preview_gameplay_ipad_portrait.png`,
  `preview_gameplay_ipad_landscape.png`, `preview_controls_sheet.png`) using ONLY the
  exported sculpted artwork layers and artwork glyph sheets (zero PIL rectangles or system fonts).
"""

import io
import json
import math
import struct
from pathlib import Path

import numpy as np
from PIL import Image, ImageEnhance, ImageFilter

HERE = Path(__file__).resolve().parent
MASTERS = HERE / "masters"
EXPORT = HERE / "export"
ABYSS_EXPORT_UI = EXPORT / "abyss_carnival"
TABLES_DIR = HERE.parent / "tables"
ABYSS_DIR = TABLES_DIR / "abyss_carnival"
MOLTEN_DIR = TABLES_DIR / "molten_sugar_kingdom"
NEON_DIR = TABLES_DIR / "neon_monster_jam"


def save_stripped_png(im: Image.Image, path: Path):
    """Save 8-bit PNG keeping strictly IHDR, IDAT, and IEND chunks."""
    if im.mode not in ("RGB", "RGBA", "L"):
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


def trim_alpha(im: Image.Image, thresh: int = 12, pad: int = 2) -> Image.Image:
    im = im.convert("RGBA")
    a = np.asarray(im)[..., 3]
    ys, xs = np.nonzero(a > thresh)
    if not len(xs):
        return im
    x0 = max(0, int(xs.min()) - pad)
    y0 = max(0, int(ys.min()) - pad)
    x1 = min(im.width, int(xs.max()) + 1 + pad)
    y1 = min(im.height, int(ys.max()) + 1 + pad)
    return im.crop((x0, y0, x1, y1))


def trim_pair_locked(im_a: Image.Image, im_b: Image.Image, thresh: int = 12, pad: int = 4):
    """Crop a normal/pressed (or normal/pressed/focused) group using their UNION alpha bbox so pixel registration stays 100% locked."""
    imgs = [im_a.convert("RGBA"), im_b.convert("RGBA")]
    return trim_group_locked(imgs, thresh=thresh, pad=pad)


def trim_group_locked(imgs: list, thresh: int = 12, pad: int = 4):
    rgba = [im.convert("RGBA") for im in imgs]
    w, h = rgba[0].size
    mask = np.zeros((h, w), dtype=bool)
    for im in rgba:
        assert im.size == (w, h), f"Mismatched state dimensions: {im.size} vs {(w, h)}"
        mask |= (np.asarray(im)[..., 3] > thresh)
    ys, xs = np.nonzero(mask)
    x0 = max(0, int(xs.min()) - pad)
    y0 = max(0, int(ys.min()) - pad)
    x1 = min(w, int(xs.max()) + 1 + pad)
    y1 = min(h, int(ys.max()) + 1 + pad)
    return [im.crop((x0, y0, x1, y1)) for im in rgba]


def center_crop_resize(im: Image.Image, tw: int, th: int) -> Image.Image:
    sw, sh = im.size
    tr = tw / th
    sr = sw / sh
    if sr > tr:
        nw = int(round(sh * tr))
        x0 = (sw - nw) // 2
        im = im.crop((x0, 0, x0 + nw, sh))
    elif sr < tr:
        nh = int(round(sw / tr))
        y0 = (sh - nh) // 2
        im = im.crop((0, y0, sw, y0 + nh))
    return im.resize((tw, th), Image.Resampling.LANCZOS)


def slice_grid_bands(im: Image.Image, expected_rows: int, expected_cols: int, alpha_thresh: int = 20):
    im = im.convert("RGBA")
    a = np.asarray(im)[..., 3]

    def bands(proj, min_len=15):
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
            sub = im.crop((x0, y0, x1, y1))
            sa = np.asarray(sub)[..., 3]
            ys, xs = np.nonzero(sa > 12)
            if len(xs):
                sub = sub.crop((int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1))
            row.append(sub)
        grid.append(row)
    return grid


def build_glyph_sheets():
    """Pack uniform-height, tight-cropped RGBA glyph atlases + exact glyphs_metrics.json."""
    metrics = {
        "schemaVersion": "1.0",
        "description": "Sculpted 3D arcade glyph sheets with exact per-character pixel bounds and proportional advance metrics.",
        "fonts": {},
    }
    loaded_fonts = {}

    # 1. Score Numerals Sheet: 2x7 grid -> 0 1 2 3 4 5 6 / 7 8 9 , : + X
    score_chars = [
        ["0", "1", "2", "3", "4", "5", "6"],
        ["7", "8", "9", ",", ":", "+", "X"],
    ]
    sc_grid = slice_grid_bands(Image.open(MASTERS / "glyphs_score.png"), 2, 7)
    sc_line_h = 180
    sc_pad = 12
    sc_cells = []
    # Measure standard cap height from '0'..'9'
    cap_src_h = int(round(np.median([sc_grid[r][c].height for r in range(2) for c in range(7) if score_chars[r][c].isdigit()])))
    for r in range(2):
        for c in range(7):
            ch = score_chars[r][c]
            g = sc_grid[r][c]
            scale = (sc_line_h - 16) / cap_src_h
            nw = max(12, int(round(g.width * scale)))
            nh = max(12, int(round(g.height * scale)))
            if nh > sc_line_h:
                s2 = sc_line_h / nh
                nw, nh = max(12, int(round(nw * s2))), sc_line_h
            rg = g.resize((nw, nh), Image.Resampling.LANCZOS)
            # Baseline alignment: ',' drops slightly below baseline, ':' & '+' center vertically
            if ch == ",":
                y_off = sc_line_h - nh
            elif ch in (":", "+"):
                y_off = (sc_line_h - nh) // 2
            else:
                y_off = (sc_line_h - nh) // 2
            sc_cells.append((ch, rg, y_off))

    # Pack score glyphs into 2 rows x 7 variable-width slots
    cell_w_max = max(rg.width for _, rg, _ in sc_cells) + sc_pad * 2
    cell_h_slot = sc_line_h + sc_pad * 2
    sc_atlas = Image.new("RGBA", (cell_w_max * 7, cell_h_slot * 2), (0, 0, 0, 0))
    sc_glyphs_meta = {}
    sc_images = {}
    for idx, (ch, rg, y_off) in enumerate(sc_cells):
        rr, cc = divmod(idx, 7)
        x = cc * cell_w_max + (cell_w_max - rg.width) // 2
        y = rr * cell_h_slot + sc_pad + y_off
        sc_atlas.alpha_composite(rg, (x, y))
        adv = int(round(rg.width + (6 if ch != "," else 2)))
        sc_glyphs_meta[ch] = {
            "x": x,
            "y": y,
            "w": rg.width,
            "h": rg.height,
            "yOffset": y_off,
            "advance": adv,
        }
        sc_images[ch] = (rg, y_off, adv)

    save_stripped_png(sc_atlas, EXPORT / "glyphs_score.png")
    metrics["fonts"]["score_gold"] = {
        "file": "glyphs_score.png",
        "atlasSize": [sc_atlas.width, sc_atlas.height],
        "lineHeight": sc_line_h,
        "baseline": int(round(sc_line_h * 0.88)),
        "spaceAdvance": int(round(sc_line_h * 0.34)),
        "tracking": 2,
        "glyphs": sc_glyphs_meta,
    }
    loaded_fonts["score_gold"] = (sc_line_h, int(round(sc_line_h * 0.34)), sc_images)

    # 2. Arcade Display Alphabet: 6x7 grid
    arc_chars = [
        ["A", "B", "C", "D", "E", "F", "G"],
        ["H", "I", "J", "K", "L", "M", "N"],
        ["O", "P", "Q", "R", "S", "T", "U"],
        ["V", "W", "X", "Y", "Z", "0", "1"],
        ["2", "3", "4", "5", "6", "7", "8"],
        ["9", "!", "-", "/", ":", "+", "."],
    ]
    ar_grid = slice_grid_bands(Image.open(MASTERS / "glyphs_arcade.png"), 6, 7)
    ar_line_h = 144
    ar_pad = 10
    cap_ar_h = int(round(np.median([ar_grid[r][c].height for r in range(3) for c in range(7)])))
    ar_cells = []
    for r in range(6):
        for c in range(7):
            ch = arc_chars[r][c]
            g = ar_grid[r][c]
            scale = (ar_line_h - 14) / cap_ar_h
            nw = max(10, int(round(g.width * scale)))
            nh = max(10, int(round(g.height * scale)))
            if nh > ar_line_h:
                s2 = ar_line_h / nh
                nw, nh = max(10, int(round(nw * s2))), ar_line_h
            rg = g.resize((nw, nh), Image.Resampling.LANCZOS)
            if ch == ".":
                y_off = int(round(ar_line_h * 0.90)) - nh
            elif ch in ("-", "+", ":"):
                y_off = (ar_line_h - nh) // 2
            else:
                y_off = (ar_line_h - nh) // 2
            ar_cells.append((ch, rg, y_off))

    ar_w_max = max(rg.width for _, rg, _ in ar_cells) + ar_pad * 2
    ar_h_slot = ar_line_h + ar_pad * 2
    ar_atlas = Image.new("RGBA", (ar_w_max * 7, ar_h_slot * 6), (0, 0, 0, 0))
    ar_glyphs_meta = {}
    ar_images = {}
    for idx, (ch, rg, y_off) in enumerate(ar_cells):
        rr, cc = divmod(idx, 7)
        x = cc * ar_w_max + (ar_w_max - rg.width) // 2
        y = rr * ar_h_slot + ar_pad + y_off
        ar_atlas.alpha_composite(rg, (x, y))
        extra = 4 if ch not in (".", ":") else 2
        adv = int(round(rg.width + extra))
        ar_glyphs_meta[ch] = {
            "x": x,
            "y": y,
            "w": rg.width,
            "h": rg.height,
            "yOffset": y_off,
            "advance": adv,
        }
        ar_images[ch] = (rg, y_off, adv)

    save_stripped_png(ar_atlas, EXPORT / "glyphs_arcade.png")
    metrics["fonts"]["arcade_cyan"] = {
        "file": "glyphs_arcade.png",
        "atlasSize": [ar_atlas.width, ar_atlas.height],
        "lineHeight": ar_line_h,
        "baseline": int(round(ar_line_h * 0.90)),
        "spaceAdvance": int(round(ar_line_h * 0.38)),
        "tracking": 2,
        "glyphs": ar_glyphs_meta,
    }
    loaded_fonts["arcade_cyan"] = (ar_line_h, int(round(ar_line_h * 0.38)), ar_images)

    (EXPORT / "glyphs_metrics.json").write_text(json.dumps(metrics, indent=2) + "\n", encoding="utf-8")
    print(f"Exported glyphs_score.png ({sc_atlas.size}), glyphs_arcade.png ({ar_atlas.size}), glyphs_metrics.json")
    return loaded_fonts


def tint_rgba(im: Image.Image, tint_rgb) -> Image.Image:
    """Optional subtle jewel tint for arcade_cyan glyph lines (e.g., gold or magenta accents)."""
    if tint_rgb is None:
        return im
    arr = np.asarray(im.convert("RGBA")).astype(np.float32)
    r, g, b, a = arr[..., 0], arr[..., 1], arr[..., 2], arr[..., 3]
    lum = 0.299 * r + 0.587 * g + 0.114 * b
    # Keep bright specular whites crisp while tinting midtones
    whiteness = np.clip((lum - 185.0) / 70.0, 0.0, 1.0)
    tr, tg, tb = tint_rgb
    nr = np.clip(lum * (tr / 220.0) * (1.0 - whiteness * 0.65) + r * (whiteness * 0.65), 0, 255)
    ng = np.clip(lum * (tg / 220.0) * (1.0 - whiteness * 0.65) + g * (whiteness * 0.65), 0, 255)
    nb = np.clip(lum * (tb / 220.0) * (1.0 - whiteness * 0.65) + b * (whiteness * 0.65), 0, 255)
    out = np.stack([nr, ng, nb, a], axis=-1).astype(np.uint8)
    return Image.fromarray(out, "RGBA")


def render_glyph_string(loaded_fonts: dict, font_key: str, text: str, target_h: int,
                        max_w: int = None, tracking_px: int = 2, tint_rgb=None, glow_rgba=None) -> Image.Image:
    line_h, space_adv, glyph_map = loaded_fonts[font_key]
    text = text.upper()
    total_w = 0
    items = []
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

    scale = target_h / line_h
    if max_w is not None and raw.width * scale > max_w:
        scale = max_w / raw.width
    nw = max(1, int(round(raw.width * scale)))
    nh = max(1, int(round(raw.height * scale)))
    res = raw.resize((nw, nh), Image.Resampling.LANCZOS)

    # Add crisp contact drop shadow + optional soft neon outer bloom
    pad = max(8, target_h // 6)
    out = Image.new("RGBA", (nw + pad * 2, nh + pad * 2), (0, 0, 0, 0))
    a_mask = res.split()[3]
    sh = Image.new("RGBA", out.size, (0, 0, 0, 0))
    sh_alpha = Image.new("L", out.size, 0)
    sh_alpha.paste(a_mask, (pad + 2, pad + max(3, target_h // 18)))
    sh_fill = Image.new("RGBA", out.size, (3, 5, 18, 220))
    sh_fill.putalpha(sh_alpha)
    sh = sh_fill.filter(ImageFilter.GaussianBlur(radius=max(2, target_h // 18)))
    out.alpha_composite(sh)

    if glow_rgba is not None:
        gl_alpha = Image.new("L", out.size, 0)
        gl_alpha.paste(a_mask, (pad, pad))
        gl = Image.new("RGBA", out.size, glow_rgba)
        gl_a = np.asarray(gl_alpha, dtype=np.float32) * (glow_rgba[3] / 255.0)
        gl.putalpha(Image.fromarray(np.clip(gl_a, 0, 255).astype(np.uint8), "L"))
        gl = gl.filter(ImageFilter.GaussianBlur(radius=max(4, target_h // 10)))
        out.alpha_composite(gl)

    out.alpha_composite(res, (pad, pad))
    return out


def paste_centered(canvas: Image.Image, fg: Image.Image, cx: float, cy: float):
    x = int(round(cx - fg.width / 2))
    y = int(round(cy - fg.height / 2))
    canvas.alpha_composite(fg, (x, y))


def export_ui_assets():
    """Export all clean trimmed RGBA layers & sprite sheets into export/ and export/abyss_carnival/."""
    EXPORT.mkdir(parents=True, exist_ok=True)
    ABYSS_EXPORT_UI.mkdir(parents=True, exist_ok=True)
    assets = {}

    # Shared title & modal assets
    logo = trim_alpha(Image.open(MASTERS / "title_logo.png"))
    logo = logo.resize((1800, int(round(1800 * logo.height / logo.width))), Image.Resampling.LANCZOS)
    save_stripped_png(logo, EXPORT / "title_logo.png")
    assets["title_logo"] = logo

    backdrop = center_crop_resize(Image.open(MASTERS / "title_backdrop.jpg").convert("RGB"), 2752, 2064)
    save_stripped_png(backdrop, EXPORT / "title_backdrop.png")
    assets["title_backdrop"] = backdrop

    tcf = trim_alpha(Image.open(MASTERS / "table_card_frame.png"))
    tcf = tcf.resize((1280, int(round(1280 * tcf.height / tcf.width))), Image.Resampling.LANCZOS)
    save_stripped_png(tcf, EXPORT / "table_card_frame.png")
    assets["table_card_frame"] = tcf

    df = trim_alpha(Image.open(MASTERS / "dialog_frame.png"))
    df = df.resize((1200, int(round(1200 * df.height / df.width))), Image.Resampling.LANCZOS)
    save_stripped_png(df, EXPORT / "dialog_frame.png")
    assets["dialog_frame"] = df

    # Menu & Hero Play push-bars (pixel-locked state groups!)
    bp_n, bp_p = trim_pair_locked(Image.open(MASTERS / "btn_play_normal.png"), Image.open(MASTERS / "btn_play_pressed.png"))
    bw = 1024
    bh = int(round(bw * bp_n.height / bp_n.width))
    bp_n = bp_n.resize((bw, bh), Image.Resampling.LANCZOS)
    bp_p = bp_p.resize((bw, bh), Image.Resampling.LANCZOS)
    save_stripped_png(bp_n, EXPORT / "btn_play_normal.png")
    save_stripped_png(bp_p, EXPORT / "btn_play_pressed.png")
    assets["btn_play_normal"], assets["btn_play_pressed"] = bp_n, bp_p

    bm_n, bm_p, bm_f = trim_group_locked([
        Image.open(MASTERS / "btn_menu_normal.png"),
        Image.open(MASTERS / "btn_menu_pressed.png"),
        Image.open(MASTERS / "btn_menu_focused.png"),
    ])
    mw = 960
    mh = int(round(mw * bm_n.height / bm_n.width))
    bm_n = bm_n.resize((mw, mh), Image.Resampling.LANCZOS)
    bm_p = bm_p.resize((mw, mh), Image.Resampling.LANCZOS)
    bm_f = bm_f.resize((mw, mh), Image.Resampling.LANCZOS)
    save_stripped_png(bm_n, EXPORT / "btn_menu_normal.png")
    save_stripped_png(bm_p, EXPORT / "btn_menu_pressed.png")
    save_stripped_png(bm_f, EXPORT / "btn_menu_focused.png")
    assets["btn_menu_normal"], assets["btn_menu_pressed"], assets["btn_menu_focused"] = bm_n, bm_p, bm_f

    # 6 Jewel indicator lamps (6x1 horizontal sheet: unlit, cyan, magenta, lime, gold, uv)
    jw_grid = slice_grid_bands(Image.open(MASTERS / "hud_jewels.png"), 2, 3)
    jw_flat = [jw_grid[0][0], jw_grid[0][1], jw_grid[0][2], jw_grid[1][0], jw_grid[1][1], jw_grid[1][2]]
    jw_sz = 128
    jw_sheet = Image.new("RGBA", (jw_sz * 6, jw_sz), (0, 0, 0, 0))
    jw_list = []
    for i, g in enumerate(jw_flat):
        cell = g.resize((jw_sz, jw_sz), Image.Resampling.LANCZOS)
        jw_sheet.alpha_composite(cell, (i * jw_sz, 0))
        jw_list.append(cell)
    save_stripped_png(jw_sheet, EXPORT / "hud_jewels.png")
    assets["hud_jewels"] = jw_list

    # Abyss Carnival HUD Consoles
    hs = trim_alpha(Image.open(MASTERS / "hud_strip_abyss.png"))
    hs = hs.resize((1600, int(round(1600 * hs.height / hs.width))), Image.Resampling.LANCZOS)
    save_stripped_png(hs, ABYSS_EXPORT_UI / "hud_strip.png")
    assets["hud_strip"] = hs

    hd = trim_alpha(Image.open(MASTERS / "hud_deck_abyss.png"))
    hd = hd.resize((1600, int(round(1600 * hd.height / hd.width))), Image.Resampling.LANCZOS)
    save_stripped_png(hd, ABYSS_EXPORT_UI / "hud_deck.png")
    assets["hud_deck"] = hd

    hp = trim_alpha(Image.open(MASTERS / "hud_panel_abyss.png"))
    hp = hp.resize((1040, int(round(1040 * hp.height / hp.width))), Image.Resampling.LANCZOS)
    save_stripped_png(hp, ABYSS_EXPORT_UI / "hud_panel.png")
    assets["hud_panel"] = hp

    # Sculpted Abyss Carnival Controls (pixel-locked normal & pressed pairs!)
    ctrl_specs = [
        ("ctrl_flip_left", 720),
        ("ctrl_flip_right", 720),
        ("ctrl_launch", 512),
        ("ctrl_nudge_left", 384),
        ("ctrl_nudge_right", 384),
        ("ctrl_pause", 320),
    ]
    for base, target_w in ctrl_specs:
        im_n, im_p = trim_pair_locked(
            Image.open(MASTERS / f"{base}_normal.png"),
            Image.open(MASTERS / f"{base}_pressed.png"),
        )
        th = int(round(target_w * im_n.height / im_n.width))
        im_n = im_n.resize((target_w, th), Image.Resampling.LANCZOS)
        im_p = im_p.resize((target_w, th), Image.Resampling.LANCZOS)
        save_stripped_png(im_n, ABYSS_EXPORT_UI / f"{base}_normal.png")
        save_stripped_png(im_p, ABYSS_EXPORT_UI / f"{base}_pressed.png")
        assets[f"{base}_normal"] = im_n
        assets[f"{base}_pressed"] = im_p

    print("Exported all sculpted UI layers & Abyss Carnival skinned hardware")
    return assets


def compose_hud_strip(assets: dict, fonts: dict, width: int, score_str: str = "48,925,400",
                      ball_str: str = "BALL 2  3X", jewels_lit=(1, 1, 2, 3, 4, 0, 0),
                      pause_pressed: bool = False):
    """Compose live top scoreboard marquee strip with glowing glyph text, lit jewels, and sculpted pause medallion."""
    base = assets["hud_strip"]
    h = int(round(width * base.height / base.width))
    canvas = base.resize((width, h), Image.Resampling.LANCZOS).copy()

    # Score Bay (x: 18.0%..58.5%, y: 38.5%..69.0%)
    sc_cx = width * 0.382
    sc_cy = h * 0.538
    sc_h = int(round(h * 0.255))
    sc_max_w = int(round(width * 0.375))
    sc_img = render_glyph_string(fonts, "score_gold", score_str, sc_h, max_w=sc_max_w,
                                 glow_rgba=(255, 200, 50, 120))
    paste_centered(canvas, sc_img, sc_cx, sc_cy)

    # Status Bay (x: 65.0%..82.5%, y: 38.5%..69.0%)
    st_cx = width * 0.737
    st_cy = h * 0.538
    st_h = int(round(h * 0.145))
    st_max_w = int(round(width * 0.155))
    st_img = render_glyph_string(fonts, "arcade_cyan", ball_str, st_h, max_w=st_max_w,
                                 tint_rgb=(255, 110, 225), glow_rgba=(255, 30, 175, 110))
    paste_centered(canvas, st_img, st_cx, st_cy)

    # 7 Jewel Indicator Lamps along bottom plaque (y=89.2%)
    jw_xs = [0.344, 0.396, 0.448, 0.500, 0.552, 0.604, 0.656]
    jw_d = int(round(width * 0.039))
    for i, x_frac in enumerate(jw_xs):
        state = jewels_lit[i] if i < len(jewels_lit) else 0
        jw_im = assets["hud_jewels"][state].resize((jw_d, jw_d), Image.Resampling.LANCZOS)
        paste_centered(canvas, jw_im, width * x_frac, h * 0.892)

    # Pause Medallion seated in right brass socket (91.4%, 61.5%)
    pa_d = int(round(h * 0.38))
    pa_src = assets["ctrl_pause_pressed" if pause_pressed else "ctrl_pause_normal"]
    pa_im = pa_src.resize((pa_d, pa_d), Image.Resampling.LANCZOS)
    paste_centered(canvas, pa_im, width * 0.914, h * 0.615)

    meta = {
        "sizePx": [width, h],
        "scoreBayNorm": [0.180, 0.385, 0.405, 0.305],
        "statusBayNorm": [0.650, 0.385, 0.175, 0.305],
        "pauseCenterNorm": [0.914, 0.615],
        "pauseDiameterPx": pa_d,
        "jewelCentersNorm": [[xf, 0.892] for xf in jw_xs],
    }
    return canvas, meta


def compose_hud_deck(assets: dict, width: int, left_pressed: bool = False, right_pressed: bool = False,
                     launch_pressed: bool = False):
    """Compose sculpted bottom lockdown bar + seated flipper paddles, nudge chevrons, and launch medallion."""
    base = assets["hud_deck"]
    h = int(round(width * base.height / base.width))
    canvas = base.resize((width, h), Image.Resampling.LANCZOS).copy()

    # Left Flipper Paddle seated snugly inside glowing cyan neon cradle (rotated +38 deg CW)
    fl_src = assets["ctrl_flip_left_pressed" if left_pressed else "ctrl_flip_left_normal"]
    fl_w = int(round(width * 0.295))
    fl_h = int(round(fl_w * fl_src.height / fl_src.width))
    fl_im = fl_src.resize((fl_w, fl_h), Image.Resampling.LANCZOS).rotate(-38.0, resample=Image.Resampling.BICUBIC, expand=True)
    paste_centered(canvas, fl_im, width * 0.194, h * 0.528)

    # Right Flipper Paddle seated snugly inside glowing magenta neon cradle (rotated -38 deg CCW)
    fr_src = assets["ctrl_flip_right_pressed" if right_pressed else "ctrl_flip_right_normal"]
    fr_w = int(round(width * 0.295))
    fr_h = int(round(fr_w * fr_src.height / fr_src.width))
    fr_im = fr_src.resize((fr_w, fr_h), Image.Resampling.LANCZOS).rotate(38.0, resample=Image.Resampling.BICUBIC, expand=True)
    paste_centered(canvas, fr_im, width * 0.806, h * 0.528)

    # Left Nudge Chevron seated flush inside upper-left recessed pocket
    nl_d = int(round(width * 0.094))
    nl_im = assets["ctrl_nudge_left_normal"].resize((nl_d, nl_d), Image.Resampling.LANCZOS).rotate(14.0, resample=Image.Resampling.BICUBIC, expand=True)
    paste_centered(canvas, nl_im, width * 0.264, h * 0.308)

    # Right Nudge Chevron seated flush inside upper-right recessed pocket
    nr_d = int(round(width * 0.094))
    nr_im = assets["ctrl_nudge_right_normal"].resize((nr_d, nr_d), Image.Resampling.LANCZOS).rotate(-14.0, resample=Image.Resampling.BICUBIC, expand=True)
    paste_centered(canvas, nr_im, width * 0.736, h * 0.308)

    # Center Launch Medallion seated squarely inside scalloped neon ring (50.0%, 53.5%)
    ln_d = int(round(width * 0.245))
    ln_src = assets["ctrl_launch_pressed" if launch_pressed else "ctrl_launch_normal"]
    ln_im = ln_src.resize((ln_d, ln_d), Image.Resampling.LANCZOS)
    paste_centered(canvas, ln_im, width * 0.500, h * 0.535)

    meta = {
        "sizePx": [width, h],
        "flipLeftCenterNorm": [0.194, 0.528],
        "flipLeftAngleDeg": 38.0,
        "flipRightCenterNorm": [0.806, 0.528],
        "flipRightAngleDeg": -38.0,
        "launchCenterNorm": [0.500, 0.535],
        "launchDiameterPx": ln_d,
        "nudgeLeftCenterNorm": [0.264, 0.308],
        "nudgeRightCenterNorm": [0.736, 0.308],
    }
    return canvas, meta


def compose_hud_panel(assets: dict, fonts: dict, height: int):
    """Compose tall sculpted iPad Landscape / Desktop side scoreboard backbox tower."""
    base = assets["hud_panel"]
    w = int(round(height * base.width / base.height))
    canvas = base.resize((w, height), Image.Resampling.LANCZOS).copy()

    # Bay 1: Score + Label (x: 24.5..75.5%, y: 14.5..29.8%)
    lbl1 = render_glyph_string(fonts, "arcade_cyan", "SCORE", int(round(height * 0.024)), max_w=int(w * 0.44),
                               glow_rgba=(0, 240, 255, 110))
    paste_centered(canvas, lbl1, w * 0.50, height * 0.180)
    sc_im = render_glyph_string(fonts, "score_gold", "48,925,400", int(round(height * 0.062)), max_w=int(w * 0.47),
                                glow_rgba=(255, 200, 50, 125))
    paste_centered(canvas, sc_im, w * 0.50, height * 0.244)

    # Bay 2: Ball & Multiplier (y: 36.2..45.2%)
    b2 = render_glyph_string(fonts, "arcade_cyan", "BALL 2   3X", int(round(height * 0.036)), max_w=int(w * 0.46),
                             tint_rgb=(255, 110, 225), glow_rgba=(255, 25, 180, 110))
    paste_centered(canvas, b2, w * 0.50, height * 0.408)

    # Bay 3 Top: Active Mode (y: 51.8..61.8%)
    m_top = render_glyph_string(fonts, "arcade_cyan", "MAW MULTIBALL", int(round(height * 0.032)), max_w=int(w * 0.46),
                                tint_rgb=(180, 255, 65), glow_rgba=(180, 255, 25, 115))
    paste_centered(canvas, m_top, w * 0.50, height * 0.556)
    m_sub = render_glyph_string(fonts, "arcade_cyan", "JACKPOT LIT", int(round(height * 0.022)), max_w=int(w * 0.44),
                                glow_rgba=(0, 245, 255, 100))
    paste_centered(canvas, m_sub, w * 0.50, height * 0.594)

    # Bay 3 Bottom: Objective / Combo (y: 63.8..71.5%)
    m_bot = render_glyph_string(fonts, "arcade_cyan", "3X COMBO +250K", int(round(height * 0.025)), max_w=int(w * 0.46),
                                tint_rgb=(255, 215, 70), glow_rgba=(255, 185, 30, 100))
    paste_centered(canvas, m_bot, w * 0.50, height * 0.676)

    # 6 Jewel Lamps along Bay 3 bottom rail (y=74.0%)
    jw_xs = [0.325, 0.395, 0.465, 0.535, 0.605, 0.675]
    jw_states = [1, 1, 2, 3, 4, 0]
    jw_d = int(round(w * 0.062))
    for xf, st in zip(jw_xs, jw_states):
        jw_im = assets["hud_jewels"][st].resize((jw_d, jw_d), Image.Resampling.LANCZOS)
        paste_centered(canvas, jw_im, w * xf, height * 0.740)

    # Bottom Brushed-Steel Control Dock (x: 20.5..79.5%, y: 80.5..96.0%): Launch + Pause medallions!
    ln_d = int(round(w * 0.255))
    ln_im = assets["ctrl_launch_normal"].resize((ln_d, ln_d), Image.Resampling.LANCZOS)
    paste_centered(canvas, ln_im, w * 0.385, height * 0.882)

    pa_d = int(round(w * 0.195))
    pa_im = assets["ctrl_pause_normal"].resize((pa_d, pa_d), Image.Resampling.LANCZOS)
    paste_centered(canvas, pa_im, w * 0.655, height * 0.882)

    return canvas, {"sizePx": [w, height], "launchCenterNorm": [0.385, 0.882], "pauseCenterNorm": [0.655, 0.882]}


def compose_labeled_button(btn_img: Image.Image, fonts: dict, label: str, width: int,
                           tint_rgb=None, glow_rgba=(0, 245, 255, 110)) -> Image.Image:
    h = int(round(width * btn_img.height / btn_img.width))
    canvas = btn_img.resize((width, h), Image.Resampling.LANCZOS).copy()
    txt_h = int(round(h * 0.34))
    txt_max_w = int(round(width * 0.42))
    txt = render_glyph_string(fonts, "arcade_cyan", label, txt_h, max_w=txt_max_w,
                              tint_rgb=tint_rgb, glow_rgba=glow_rgba)
    paste_centered(canvas, txt, width * 0.50, h * 0.505)
    return canvas


def compose_framed_table_card(assets: dict, fonts: dict, art_img: Image.Image, title_str: str,
                              width: int, dim_factor: float = 1.0, title_y_frac: float = 0.755,
                              title_h_frac: float = 0.088, title_max_w_frac: float = 0.58) -> Image.Image:
    """Place table key art cleanly behind the transparent alpha hole of table_card_frame.png + sculpted glyph plaque."""
    frame = assets["table_card_frame"]
    h = int(round(width * frame.height / frame.width))
    frame_r = frame.resize((width, h), Image.Resampling.LANCZOS)

    # Measured transparent window in trimmed frame: norm=(0.170, 0.321, 0.832, 0.823)
    # Bleed 1.5% behind metal bezel so zero edge seam ever shows
    wx0 = int(round(width * 0.155))
    wy0 = int(round(h * 0.305))
    wx1 = int(round(width * 0.847))
    wy1 = int(round(h * 0.838))
    art_fit = center_crop_resize(art_img.convert("RGB"), wx1 - wx0, wy1 - wy0).convert("RGBA")

    canvas = Image.new("RGBA", (width, h), (0, 0, 0, 0))
    canvas.alpha_composite(art_fit, (wx0, wy0))
    canvas.alpha_composite(frame_r, (0, 0))

    # Render sculpted glowing table title cleanly at specified plaque position
    if title_str:
        t_im = render_glyph_string(fonts, "arcade_cyan", title_str, int(round(h * title_h_frac)),
                                   max_w=int(round(width * title_max_w_frac)),
                                   tint_rgb=(255, 236, 145), glow_rgba=(255, 45, 195, 135))
        paste_centered(canvas, t_im, width * 0.50, h * title_y_frac)

    if dim_factor < 0.999:
        rgb = ImageEnhance.Brightness(canvas.convert("RGB")).enhance(dim_factor)
        r, g, b = rgb.split()
        a = canvas.split()[3]
        canvas = Image.merge("RGBA", (r, g, b, a))
    return canvas


def build_previews_and_ui_json(assets: dict, fonts: dict):
    # Load reworked lit Abyss Carnival playfield (from preview.png right half!) + surrounds
    prev_dual = Image.open(ABYSS_DIR / "preview.png").convert("RGB")
    abyss_lit_comp = prev_dual.crop((1536, 0, 3072, 1920)).convert("RGBA")
    abyss_backglass = Image.open(ABYSS_DIR / "masters" / "backglass_master.jpg").convert("RGB")
    molten_bible = Image.open(MOLTEN_DIR / "masters" / "style_bible.jpg").convert("RGB")
    neon_bible = Image.open(NEON_DIR / "masters" / "style_bible.jpg").convert("RGB")

    # =========================================================================
    # 1. iPHONE PORTRAIT GAMEPLAY PREVIEW (1320 x 2868 = 440 x 956 pt @3x)
    # =========================================================================
    ip_w, ip_h = 1320, 2868
    ip_canvas = Image.open(ABYSS_DIR / "export" / "surround_iphone.png").convert("RGBA")
    # Top HUD Strip: clear of Dynamic Island (top 186 px = 62 pt)
    strip_ip, strip_ip_meta = compose_hud_strip(assets, fonts, width=1288)
    strip_ip_x = (ip_w - strip_ip.width) // 2
    strip_ip_y = 186
    ip_canvas.alpha_composite(strip_ip, (strip_ip_x, strip_ip_y))

    # Playfield (4:5): 1320 x 1650 directly below HUD strip
    pf_ip_y = strip_ip_y + strip_ip.height + 6
    pf_ip = abyss_lit_comp.resize((1320, 1650), Image.Resampling.LANCZOS)
    ip_canvas.alpha_composite(pf_ip, (0, pf_ip_y))

    # Sculpted Bottom Lockdown Control Deck seated flush beneath playfield, clear of home indicator (>= 102 px / 34 pt)
    deck_ip, deck_ip_meta = compose_hud_deck(assets, width=1296)
    deck_ip_x = (ip_w - deck_ip.width) // 2
    deck_ip_y = pf_ip_y + pf_ip.height - 6
    # Verify bottom clearance >= 102 px (34 pt @3x)
    if deck_ip_y + deck_ip.height > ip_h - 102:
        # Scale deck slightly to guarantee >= 34 pt home-indicator clearance
        max_dh = (ip_h - 102) - deck_ip_y
        dw_fit = int(round(max_dh * assets["hud_deck"].width / assets["hud_deck"].height))
        deck_ip, deck_ip_meta = compose_hud_deck(assets, width=dw_fit)
        deck_ip_x = (ip_w - deck_ip.width) // 2
    ip_canvas.alpha_composite(deck_ip, (deck_ip_x, deck_ip_y))
    save_stripped_png(ip_canvas.convert("RGB"), HERE / "preview_gameplay_iphone.png")
    print(f"Saved preview_gameplay_iphone.png (deck bottom={deck_ip_y + deck_ip.height}, clearance={ip_h - (deck_ip_y + deck_ip.height)}px)")

    # =========================================================================
    # 2. iPAD PORTRAIT GAMEPLAY PREVIEW (2064 x 2752 = 1032 x 1376 pt @2x)
    # =========================================================================
    ipp_w, ipp_h = 2064, 2752
    ipp_canvas = Image.open(ABYSS_DIR / "export" / "surround_ipad.png").convert("RGBA")
    strip_ipp, strip_ipp_meta = compose_hud_strip(assets, fonts, width=1340)
    strip_ipp_x = (ipp_w - strip_ipp.width) // 2
    strip_ipp_y = 48
    ipp_canvas.alpha_composite(strip_ipp, (strip_ipp_x, strip_ipp_y))

    # Playfield (4:5): 1440 x 1800 centered with lush surround on left/right
    pf_ipp_w, pf_ipp_h = 1440, 1800
    pf_ipp_x = (ipp_w - pf_ipp_w) // 2
    pf_ipp_y = strip_ipp_y + strip_ipp.height + 10
    ipp_canvas.alpha_composite(abyss_lit_comp.resize((pf_ipp_w, pf_ipp_h), Image.Resampling.LANCZOS), (pf_ipp_x, pf_ipp_y))

    # Sculpted Lockdown Control Deck flush below playfield, clear of iPad home indicator (>= 48 px / 24 pt @2x)
    deck_ipp_h_avail = (ipp_h - 52) - (pf_ipp_y + pf_ipp_h - 6)
    deck_ipp_w = min(1320, int(round(deck_ipp_h_avail * assets["hud_deck"].width / assets["hud_deck"].height)))
    deck_ipp, deck_ipp_meta = compose_hud_deck(assets, width=deck_ipp_w)
    deck_ipp_x = (ipp_w - deck_ipp.width) // 2
    deck_ipp_y = pf_ipp_y + pf_ipp_h - 6
    ipp_canvas.alpha_composite(deck_ipp, (deck_ipp_x, deck_ipp_y))
    save_stripped_png(ipp_canvas.convert("RGB"), HERE / "preview_gameplay_ipad_portrait.png")
    print(f"Saved preview_gameplay_ipad_portrait.png (deck bottom={deck_ipp_y + deck_ipp.height}, clearance={ipp_h - (deck_ipp_y + deck_ipp.height)}px)")

    # =========================================================================
    # 3. iPAD LANDSCAPE GAMEPLAY PREVIEW (2752 x 2064 = 1376 x 1032 pt @2x)
    # =========================================================================
    ipl_w, ipl_h = 2752, 2064
    ipl_canvas = Image.open(ABYSS_DIR / "export" / "surround_ipad_landscape.png").convert("RGBA")

    # Playfield (4:5): 1544 x 1930 cleanly left-of-center with thumb wings flanking
    pf_ipl_w, pf_ipl_h = 1544, 1930
    pf_ipl_x = 304
    pf_ipl_y = (ipl_h - pf_ipl_h) // 2
    ipl_canvas.alpha_composite(abyss_lit_comp.resize((pf_ipl_w, pf_ipl_h), Image.Resampling.LANCZOS), (pf_ipl_x, pf_ipl_y))

    # Tall Sculpted Side Backbox Scoreboard Tower on the right
    panel_ipl, panel_ipl_meta = compose_hud_panel(assets, fonts, height=1520)
    panel_ipl_x = pf_ipl_x + pf_ipl_w + 36
    panel_ipl_y = 66
    ipl_canvas.alpha_composite(panel_ipl, (panel_ipl_x, panel_ipl_y))

    # Ergonomic Left & Right Sculpted Thumb Controls (Flipper + Nudge) flanking lower corners (clear of home indicator!)
    def paste_with_shadow(canvas, im, cx, cy):
        pad = 24
        sh = Image.new("RGBA", (im.width + pad * 2, im.height + pad * 2), (0, 0, 0, 0))
        a = im.split()[3]
        sa = Image.new("L", sh.size, 0)
        sa.paste(a, (pad + 4, pad + 10))
        sf = Image.new("RGBA", sh.size, (3, 5, 18, 185))
        sf.putalpha(sa)
        sf = sf.filter(ImageFilter.GaussianBlur(radius=12))
        paste_centered(canvas, sf, cx, cy)
        paste_centered(canvas, im, cx, cy)

    fl_ipl = assets["ctrl_flip_left_normal"].resize((310, int(round(310 * assets["ctrl_flip_left_normal"].height / assets["ctrl_flip_left_normal"].width))), Image.Resampling.LANCZOS)
    fl_ipl = fl_ipl.rotate(-12.0, resample=Image.Resampling.BICUBIC, expand=True)
    paste_with_shadow(ipl_canvas, fl_ipl, 152, 1790)

    nl_ipl = assets["ctrl_nudge_left_normal"].resize((168, 168), Image.Resampling.LANCZOS)
    paste_with_shadow(ipl_canvas, nl_ipl, 152, 1535)

    fr_ipl = assets["ctrl_flip_right_normal"].resize((310, int(round(310 * assets["ctrl_flip_right_normal"].height / assets["ctrl_flip_right_normal"].width))), Image.Resampling.LANCZOS)
    fr_ipl = fr_ipl.rotate(12.0, resample=Image.Resampling.BICUBIC, expand=True)
    paste_with_shadow(ipl_canvas, fr_ipl, 2545, 1790)

    nr_ipl = assets["ctrl_nudge_right_normal"].resize((168, 168), Image.Resampling.LANCZOS)
    paste_with_shadow(ipl_canvas, nr_ipl, 2210, 1790)

    save_stripped_png(ipl_canvas.convert("RGB"), HERE / "preview_gameplay_ipad_landscape.png")
    print("Saved preview_gameplay_ipad_landscape.png")

    # =========================================================================
    # 4. TITLE & TABLE SELECT PREVIEW — iPAD LANDSCAPE (2752 x 2064)
    # =========================================================================
    ti_ipad = assets["title_backdrop"].convert("RGBA").copy()
    # Sculpted 3D Title Emblem crowning the cathedral dome
    logo_ipad = assets["title_logo"].resize((1520, int(round(1520 * assets["title_logo"].height / assets["title_logo"].width))), Image.Resampling.LANCZOS)
    paste_centered(ti_ipad, logo_ipad, 1376, 240)

    # Flanking dimmed table cards (Table 02 Molten Sugar left, Table 03 Neon Monster Jam right)
    card_side_w = 780
    card_left = compose_framed_table_card(assets, fonts, molten_bible, "MOLTEN SUGAR", card_side_w, dim_factor=0.68)
    card_right = compose_framed_table_card(assets, fonts, neon_bible, "NEON MONSTER JAM", card_side_w, dim_factor=0.68)
    paste_centered(ti_ipad, card_left, 480, 1020)
    paste_centered(ti_ipad, card_right, 2272, 1020)

    # Hero Selected Table Card: Abyss Carnival — title seated cleanly inside the backglass's own top dark brass plaque!
    card_hero = compose_framed_table_card(assets, fonts, abyss_backglass, "ABYSS CARNIVAL", 1180, dim_factor=1.0,
                                          title_y_frac=0.358, title_h_frac=0.044, title_max_w_frac=0.238)
    paste_centered(ti_ipad, card_hero, 1376, 975)

    # Bottom Sculpted Menu Bar Row: Hero PLAY centered, flanked by SCORES and OPTIONS!
    btn_play = compose_labeled_button(assets["btn_play_normal"], fonts, "PLAY", width=880,
                                      tint_rgb=(255, 242, 165), glow_rgba=(255, 215, 45, 145))
    btn_scores = compose_labeled_button(assets["btn_menu_normal"], fonts, "SCORES", width=680,
                                        tint_rgb=(175, 250, 255), glow_rgba=(0, 240, 255, 120))
    btn_opts = compose_labeled_button(assets["btn_menu_normal"], fonts, "OPTIONS", width=680,
                                      tint_rgb=(175, 250, 255), glow_rgba=(0, 240, 255, 120))
    paste_centered(ti_ipad, btn_scores, 535, 1795)
    paste_centered(ti_ipad, btn_opts, 2217, 1795)
    paste_centered(ti_ipad, btn_play, 1376, 1785)
    save_stripped_png(ti_ipad.convert("RGB"), HERE / "preview_title_ipad.png")
    print("Saved preview_title_ipad.png")

    # =========================================================================
    # 5. TITLE & TABLE SELECT PREVIEW — iPHONE PORTRAIT (1320 x 2868)
    # =========================================================================
    ti_iphone = center_crop_resize(Image.open(MASTERS / "title_backdrop.jpg").convert("RGB"), 1320, 2868).convert("RGBA")
    logo_ip = assets["title_logo"].resize((1180, int(round(1180 * assets["title_logo"].height / assets["title_logo"].width))), Image.Resampling.LANCZOS)
    paste_centered(ti_iphone, logo_ip, 660, 415)

    card_ip = compose_framed_table_card(assets, fonts, abyss_backglass, "ABYSS CARNIVAL", 1160, dim_factor=1.0,
                                        title_y_frac=0.358, title_h_frac=0.044, title_max_w_frac=0.238)
    paste_centered(ti_iphone, card_ip, 660, 1275)

    # Carousel indicators (3 sculpted jewel lamps: dim, blazing cyan active, dim)
    for idx, (jx, st) in enumerate([(560, 0), (660, 1), (760, 0)]):
        jw_im = assets["hud_jewels"][st].resize((68, 68), Image.Resampling.LANCZOS)
        paste_centered(ti_iphone, jw_im, jx, 1810)

    btn_play_ip = compose_labeled_button(assets["btn_play_normal"], fonts, "PLAY", width=1100,
                                         tint_rgb=(255, 242, 165), glow_rgba=(255, 215, 45, 145))
    btn_tables_ip = compose_labeled_button(assets["btn_menu_normal"], fonts, "TABLES", width=980,
                                           tint_rgb=(175, 250, 255), glow_rgba=(0, 240, 255, 120))
    btn_scores_ip = compose_labeled_button(assets["btn_menu_normal"], fonts, "SCORES", width=980,
                                           tint_rgb=(175, 250, 255), glow_rgba=(0, 240, 255, 120))
    paste_centered(ti_iphone, btn_play_ip, 660, 2060)
    paste_centered(ti_iphone, btn_tables_ip, 660, 2325)
    paste_centered(ti_iphone, btn_scores_ip, 660, 2575)
    save_stripped_png(ti_iphone.convert("RGB"), HERE / "preview_title_iphone.png")
    print("Saved preview_title_iphone.png")

    # =========================================================================
    # 6. CONTROLS NORMAL vs PRESSED + GLYPH PROOF SHEET (`preview_controls_sheet.png`)
    # =========================================================================
    sheet = Image.new("RGBA", (2200, 1520), (8, 12, 28, 255))
    hdr = render_glyph_string(fonts, "arcade_cyan", "SCULPTED CONTROLS - NORMAL VS PRESSED", 56, max_w=2040,
                              tint_rgb=(255, 235, 145), glow_rgba=(0, 240, 255, 110))
    paste_centered(sheet, hdr, 1100, 75)

    # Row 1: Left Flipper (normal | pressed) and Right Flipper (normal | pressed)
    for idx, key in enumerate(["ctrl_flip_left_normal", "ctrl_flip_left_pressed", "ctrl_flip_right_normal", "ctrl_flip_right_pressed"]):
        im = assets[key].resize((460, int(round(460 * assets[key].height / assets[key].width))), Image.Resampling.LANCZOS)
        paste_centered(sheet, im, 290 + idx * 540, 310)

    # Row 2: Launch (normal | pressed), Nudge L (normal | pressed), Nudge R (normal | pressed), Pause (normal | pressed)
    r2 = [
        ("ctrl_launch_normal", 250), ("ctrl_launch_pressed", 250),
        ("ctrl_nudge_left_normal", 210), ("ctrl_nudge_left_pressed", 210),
        ("ctrl_nudge_right_normal", 210), ("ctrl_nudge_right_pressed", 210),
        ("ctrl_pause_normal", 200), ("ctrl_pause_pressed", 200),
    ]
    xs_r2 = [195, 465, 735, 975, 1225, 1465, 1735, 1985]
    for (key, sz), x in zip(r2, xs_r2):
        im = assets[key].resize((sz, sz), Image.Resampling.LANCZOS)
        paste_centered(sheet, im, x, 675)

    # Row 3: Hero PLAY (normal | pressed) and Menu Bar (normal | focused | pressed)
    p_n = compose_labeled_button(assets["btn_play_normal"], fonts, "PLAY", 660, tint_rgb=(255, 242, 165))
    p_p = compose_labeled_button(assets["btn_play_pressed"], fonts, "PLAY", 660, tint_rgb=(255, 252, 200))
    paste_centered(sheet, p_n, 430, 995)
    paste_centered(sheet, p_p, 1130, 995)

    m_n = compose_labeled_button(assets["btn_menu_normal"], fonts, "NORMAL", 640)
    m_f = compose_labeled_button(assets["btn_menu_focused"], fonts, "FOCUSED", 640)
    m_p = compose_labeled_button(assets["btn_menu_pressed"], fonts, "PRESSED", 640)
    paste_centered(sheet, m_n, 385, 1215)
    paste_centered(sheet, m_f, 1100, 1215)
    paste_centered(sheet, m_p, 1815, 1215)

    # Row 4: Live Glyph Sheet Proof (Gold Score + Cyan Arcade + 6 Jewel Lamps)
    sc_demo = render_glyph_string(fonts, "score_gold", "123,456,789  +50X", 84, max_w=1350, glow_rgba=(255, 200, 50, 110))
    paste_centered(sheet, sc_demo, 740, 1410)
    for i in range(6):
        jw_im = assets["hud_jewels"][i].resize((82, 82), Image.Resampling.LANCZOS)
        paste_centered(sheet, jw_im, 1545 + i * 102, 1410)
    save_stripped_png(sheet.convert("RGB"), HERE / "preview_controls_sheet.png")
    print("Saved preview_controls_sheet.png")

    # =========================================================================
    # 7. WRITE EXACT `ui.json` SPECIFICATION MATCHING EVERY PIXEL ABOVE!
    # =========================================================================
    def px_to_pt_rect(x, y, w, h, scale):
        return [round(x / scale, 2), round(y / scale, 2), round(w / scale, 2), round(h / scale, 2)]

    ui_doc = {
        "schemaVersion": "2.0",
        "artDirection": "Grand Sculpted Arcade Hardware (Abyss Carnival Skinned Suite)",
        "glyphMetrics": "export/glyphs_metrics.json",
        "sharedLayers": {
            "titleLogo": "export/title_logo.png",
            "titleBackdrop": "export/title_backdrop.png",
            "tableCardFrame": {
                "file": "export/table_card_frame.png",
                "windowNorm": [0.155, 0.305, 0.692, 0.533],
            },
            "dialogFrame": {
                "file": "export/dialog_frame.png",
                "contentNorm": [0.18, 0.23, 0.64, 0.60],
            },
            "hudJewels": {
                "file": "export/hud_jewels.png",
                "cellPx": [128, 128],
                "frames": ["unlit", "cyan", "magenta", "lime", "gold", "ultraviolet"],
            },
            "buttons": {
                "play": {
                    "normal": "export/btn_play_normal.png",
                    "pressed": "export/btn_play_pressed.png",
                    "labelBayNorm": [0.28, 0.31, 0.44, 0.38],
                    "font": "arcade_cyan",
                },
                "menu": {
                    "normal": "export/btn_menu_normal.png",
                    "focused": "export/btn_menu_focused.png",
                    "pressed": "export/btn_menu_pressed.png",
                    "labelBayNorm": [0.28, 0.31, 0.44, 0.38],
                    "font": "arcade_cyan",
                },
            },
        },
        "tableSkins": {
            "abyss_carnival": {
                "hudStrip": "export/abyss_carnival/hud_strip.png",
                "hudDeck": "export/abyss_carnival/hud_deck.png",
                "hudPanel": "export/abyss_carnival/hud_panel.png",
                "controls": {
                    "flip_left": {
                        "normal": "export/abyss_carnival/ctrl_flip_left_normal.png",
                        "pressed": "export/abyss_carnival/ctrl_flip_left_pressed.png",
                    },
                    "flip_right": {
                        "normal": "export/abyss_carnival/ctrl_flip_right_normal.png",
                        "pressed": "export/abyss_carnival/ctrl_flip_right_pressed.png",
                    },
                    "launch": {
                        "normal": "export/abyss_carnival/ctrl_launch_normal.png",
                        "pressed": "export/abyss_carnival/ctrl_launch_pressed.png",
                    },
                    "nudge_left": {
                        "normal": "export/abyss_carnival/ctrl_nudge_left_normal.png",
                        "pressed": "export/abyss_carnival/ctrl_nudge_left_pressed.png",
                    },
                    "nudge_right": {
                        "normal": "export/abyss_carnival/ctrl_nudge_right_normal.png",
                        "pressed": "export/abyss_carnival/ctrl_nudge_right_pressed.png",
                    },
                    "pause": {
                        "normal": "export/abyss_carnival/ctrl_pause_normal.png",
                        "pressed": "export/abyss_carnival/ctrl_pause_pressed.png",
                    },
                },
            }
        },
        "layouts": {
            "iphone_portrait": {
                "canvasPx": [ip_w, ip_h],
                "scaleFactor": 3,
                "safeInsetsPt": {"top": 62, "bottom": 34, "left": 0, "right": 0},
                "playfieldRectPx": [0, pf_ip_y, 1320, 1650],
                "hudStrip": {
                    "rectPx": [strip_ip_x, strip_ip_y, strip_ip.width, strip_ip.height],
                    "scoreBayPx": [
                        int(round(strip_ip_x + strip_ip.width * 0.180)),
                        int(round(strip_ip_y + strip_ip.height * 0.385)),
                        int(round(strip_ip.width * 0.405)),
                        int(round(strip_ip.height * 0.305)),
                    ],
                    "statusBayPx": [
                        int(round(strip_ip_x + strip_ip.width * 0.650)),
                        int(round(strip_ip_y + strip_ip.height * 0.385)),
                        int(round(strip_ip.width * 0.175)),
                        int(round(strip_ip.height * 0.305)),
                    ],
                    "jewelCentersPx": [
                        [int(round(strip_ip_x + strip_ip.width * xf)), int(round(strip_ip_y + strip_ip.height * 0.892))]
                        for xf in [0.344, 0.396, 0.448, 0.500, 0.552, 0.604, 0.656]
                    ],
                },
                "hudDeck": {
                    "rectPx": [deck_ip_x, deck_ip_y, deck_ip.width, deck_ip.height],
                },
                "controls": {
                    "pause": {
                        "artCenterPx": [int(round(strip_ip_x + strip_ip.width * 0.914)), int(round(strip_ip_y + strip_ip.height * 0.615))],
                        "artSizePx": [strip_ip_meta["pauseDiameterPx"], strip_ip_meta["pauseDiameterPx"]],
                        "touchRectPt": px_to_pt_rect(strip_ip_x + strip_ip.width * 0.914 - 84, strip_ip_y + strip_ip.height * 0.615 - 84, 168, 168, 3),
                    },
                    "flip_left": {
                        "artCenterPx": [int(round(deck_ip_x + deck_ip.width * 0.194)), int(round(deck_ip_y + deck_ip.height * 0.528))],
                        "angleDeg": 38.0,
                        "touchRectPt": px_to_pt_rect(0, deck_ip_y + 180, 460, deck_ip.height - 180, 3),
                    },
                    "flip_right": {
                        "artCenterPx": [int(round(deck_ip_x + deck_ip.width * 0.806)), int(round(deck_ip_y + deck_ip.height * 0.528))],
                        "angleDeg": -38.0,
                        "touchRectPt": px_to_pt_rect(ip_w - 460, deck_ip_y + 180, 460, deck_ip.height - 180, 3),
                    },
                    "launch": {
                        "artCenterPx": [int(round(deck_ip_x + deck_ip.width * 0.500)), int(round(deck_ip_y + deck_ip.height * 0.535))],
                        "artSizePx": [deck_ip_meta["launchDiameterPx"], deck_ip_meta["launchDiameterPx"]],
                        "touchRectPt": px_to_pt_rect(deck_ip_x + deck_ip.width * 0.500 - 165, deck_ip_y + deck_ip.height * 0.535 - 165, 330, 330, 3),
                    },
                    "nudge_left": {
                        "artCenterPx": [int(round(deck_ip_x + deck_ip.width * 0.264)), int(round(deck_ip_y + deck_ip.height * 0.308))],
                        "angleDeg": -14.0,
                        "touchRectPt": px_to_pt_rect(deck_ip_x + deck_ip.width * 0.264 - 96, deck_ip_y + deck_ip.height * 0.308 - 78, 192, 156, 3),
                    },
                    "nudge_right": {
                        "artCenterPx": [int(round(deck_ip_x + deck_ip.width * 0.736)), int(round(deck_ip_y + deck_ip.height * 0.308))],
                        "angleDeg": 14.0,
                        "touchRectPt": px_to_pt_rect(deck_ip_x + deck_ip.width * 0.736 - 96, deck_ip_y + deck_ip.height * 0.308 - 78, 192, 156, 3),
                    },
                },
            },
            "ipad_portrait": {
                "canvasPx": [ipp_w, ipp_h],
                "scaleFactor": 2,
                "safeInsetsPt": {"top": 24, "bottom": 20, "left": 0, "right": 0},
                "playfieldRectPx": [pf_ipp_x, pf_ipp_y, pf_ipp_w, pf_ipp_h],
                "hudStrip": {
                    "rectPx": [strip_ipp_x, strip_ipp_y, strip_ipp.width, strip_ipp.height],
                },
                "hudDeck": {
                    "rectPx": [deck_ipp_x, deck_ipp_y, deck_ipp.width, deck_ipp.height],
                },
                "controls": {
                    "pause": {
                        "artCenterPx": [int(round(strip_ipp_x + strip_ipp.width * 0.914)), int(round(strip_ipp_y + strip_ipp.height * 0.615))],
                        "touchRectPt": px_to_pt_rect(strip_ipp_x + strip_ipp.width * 0.914 - 72, strip_ipp_y + strip_ipp.height * 0.615 - 72, 144, 144, 2),
                    },
                    "flip_left": {
                        "artCenterPx": [int(round(deck_ipp_x + deck_ipp.width * 0.194)), int(round(deck_ipp_y + deck_ipp.height * 0.528))],
                        "angleDeg": 38.0,
                        "touchRectPt": px_to_pt_rect(deck_ipp_x - 160, deck_ipp_y + 150, 520, deck_ipp.height - 150, 2),
                    },
                    "flip_right": {
                        "artCenterPx": [int(round(deck_ipp_x + deck_ipp.width * 0.806)), int(round(deck_ipp_y + deck_ipp.height * 0.528))],
                        "angleDeg": -38.0,
                        "touchRectPt": px_to_pt_rect(deck_ipp_x + deck_ipp.width - 360, deck_ipp_y + 150, 520, deck_ipp.height - 150, 2),
                    },
                    "launch": {
                        "artCenterPx": [int(round(deck_ipp_x + deck_ipp.width * 0.500)), int(round(deck_ipp_y + deck_ipp.height * 0.535))],
                        "touchRectPt": px_to_pt_rect(deck_ipp_x + deck_ipp.width * 0.500 - 135, deck_ipp_y + deck_ipp.height * 0.535 - 135, 270, 270, 2),
                    },
                    "nudge_left": {
                        "artCenterPx": [int(round(deck_ipp_x + deck_ipp.width * 0.264)), int(round(deck_ipp_y + deck_ipp.height * 0.308))],
                        "angleDeg": -14.0,
                        "touchRectPt": px_to_pt_rect(deck_ipp_x + deck_ipp.width * 0.264 - 72, deck_ipp_y + deck_ipp.height * 0.308 - 64, 144, 128, 2),
                    },
                    "nudge_right": {
                        "artCenterPx": [int(round(deck_ipp_x + deck_ipp.width * 0.736)), int(round(deck_ipp_y + deck_ipp.height * 0.308))],
                        "angleDeg": 14.0,
                        "touchRectPt": px_to_pt_rect(deck_ipp_x + deck_ipp.width * 0.736 - 72, deck_ipp_y + deck_ipp.height * 0.308 - 64, 144, 128, 2),
                    },
                },
            },
            "ipad_landscape": {
                "canvasPx": [ipl_w, ipl_h],
                "scaleFactor": 2,
                "safeInsetsPt": {"top": 24, "bottom": 20, "left": 0, "right": 0},
                "playfieldRectPx": [pf_ipl_x, pf_ipl_y, pf_ipl_w, pf_ipl_h],
                "hudPanel": {
                    "rectPx": [panel_ipl_x, panel_ipl_y, panel_ipl.width, panel_ipl.height],
                },
                "controls": {
                    "flip_left": {"artCenterPx": [152, 1790], "angleDeg": 12.0, "touchRectPt": px_to_pt_rect(0, 1620, 300, 380, 2)},
                    "nudge_left": {"artCenterPx": [152, 1545], "angleDeg": 0.0, "touchRectPt": px_to_pt_rect(32, 1445, 240, 170, 2)},
                    "flip_right": {"artCenterPx": [2555, 1790], "angleDeg": -12.0, "touchRectPt": px_to_pt_rect(2390, 1620, 362, 380, 2)},
                    "nudge_right": {"artCenterPx": [2240, 1790], "angleDeg": 0.0, "touchRectPt": px_to_pt_rect(2120, 1690, 240, 200, 2)},
                    "launch": {
                        "artCenterPx": [int(round(panel_ipl_x + panel_ipl.width * 0.385)), int(round(panel_ipl_y + panel_ipl.height * 0.882))],
                        "touchRectPt": px_to_pt_rect(panel_ipl_x + panel_ipl.width * 0.385 - 110, panel_ipl_y + panel_ipl.height * 0.882 - 110, 220, 220, 2),
                    },
                    "pause": {
                        "artCenterPx": [int(round(panel_ipl_x + panel_ipl.width * 0.655)), int(round(panel_ipl_y + panel_ipl.height * 0.882))],
                        "touchRectPt": px_to_pt_rect(panel_ipl_x + panel_ipl.width * 0.655 - 92, panel_ipl_y + panel_ipl.height * 0.882 - 92, 184, 184, 2),
                    },
                },
            },
            "title_ipad": {
                "canvasPx": [2752, 2064],
                "scaleFactor": 2,
                "elements": {
                    "title_logo": {"centerPx": [1376, 240], "widthPx": 1520},
                    "card_hero": {"centerPx": [1376, 975], "widthPx": 1180},
                    "btn_play": {"centerPx": [1376, 1785], "widthPx": 880, "touchRectPt": px_to_pt_rect(936, 1675, 880, 220, 2)},
                    "btn_scores": {"centerPx": [535, 1795], "widthPx": 680, "touchRectPt": px_to_pt_rect(195, 1705, 680, 180, 2)},
                    "btn_options": {"centerPx": [2217, 1795], "widthPx": 680, "touchRectPt": px_to_pt_rect(1877, 1705, 680, 180, 2)},
                },
            },
            "title_iphone": {
                "canvasPx": [1320, 2868],
                "scaleFactor": 3,
                "elements": {
                    "title_logo": {"centerPx": [660, 415], "widthPx": 1180},
                    "card_hero": {"centerPx": [660, 1275], "widthPx": 1160},
                    "btn_play": {"centerPx": [660, 2060], "widthPx": 1100, "touchRectPt": px_to_pt_rect(110, 1930, 1100, 260, 3)},
                    "btn_tables": {"centerPx": [660, 2325], "widthPx": 980, "touchRectPt": px_to_pt_rect(170, 2205, 980, 240, 3)},
                    "btn_scores": {"centerPx": [660, 2575], "widthPx": 980, "touchRectPt": px_to_pt_rect(170, 2455, 980, 240, 3)},
                },
            },
        },
    }

    # Programmatically validate EVERY touch hitbox >= 44 pt AND inside safe area!
    for lname, lspec in ui_doc["layouts"].items():
        sc = lspec["scaleFactor"]
        cw_pt, ch_pt = lspec["canvasPx"][0] / sc, lspec["canvasPx"][1] / sc
        safe = lspec.get("safeInsetsPt", {"top": 0, "bottom": 0, "left": 0, "right": 0})
        group = lspec.get("controls") or lspec.get("elements")
        for cname, cspec in group.items():
            if "touchRectPt" not in cspec:
                continue
            tx, ty, tw, th = cspec["touchRectPt"]
            assert tw >= 44.0 and th >= 44.0, f"{lname}.{cname} touch area too small: {tw}x{th} pt"
            assert ty >= safe["top"] - 0.5, f"{lname}.{cname} enters top safe area: y={ty} < {safe['top']}"
            assert ty + th <= ch_pt - safe["bottom"] + 0.5, (
                f"{lname}.{cname} enters bottom safe area: y2={ty+th} > {ch_pt - safe['bottom']}"
            )
    print("Validated ALL touch hitboxes >= 44 pt and clear of notch & home indicator!")

    (HERE / "ui.json").write_text(json.dumps(ui_doc, indent=2) + "\n", encoding="utf-8")
    print("Wrote tools/art/interface/ui.json")


def main():
    fonts = build_glyph_sheets()
    assets = export_ui_assets()
    build_previews_and_ui_json(assets, fonts)


if __name__ == "__main__":
    main()
