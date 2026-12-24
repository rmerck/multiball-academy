#!/usr/bin/env python3
"""
Builds the refined sculpted-artwork interface export package for Multiball Academy:
- Reads masters strictly from `--masters-dir` (or `PINBALL_ART_MASTERS`), never hardcoding private paths.
- Strips faint alpha dust (alpha <= 10 -> 0) and verifies clean alpha=0 corners on every RGBA export.
- Slices & exports FULL printable ASCII 32..95 (`glyphs_arcade.png`, 7x9 = 63 glyphs + space) AND
  gold score numerals (`glyphs_score.png`) with exact per-character pixel bounds in `glyphs_metrics.json`.
- Exports sleeker, clearer, unmistakably tactile controls (`normal` / `pressed` / `focused`) and quiet
  brushed-gunmetal lockdown console (`hud_deck.png`).
- Computes, validates, and writes exact layouts & responsive rules for ALL 12 target device screens
  (iPhone 375x667 / 393x852 / 402x874 / 440x956, iPhone Duo outer 466x678 w/ 34pt bottom & 84pt right
  clearance, Duo inner 951x669, iPad 834x1194 & 1024x1366 both orientations, Split View 507x1024,
  and Mac/Linux 1280x960 keyboard play) into `ui.json`, including `artSizePx`/`artSizePt` for EVERY
  control and changing-text bay rectangles for EVERY layout!
- Composites engine-accurate previews strictly from exported files.
"""

import argparse
import io
import json
import os
import struct
from pathlib import Path

import numpy as np
from PIL import Image, ImageEnhance, ImageFilter

HERE = Path(__file__).resolve().parent
EXPORT = HERE / "export"
ABYSS_EXPORT_UI = EXPORT / "abyss_carnival"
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
    """Zero faint leftover alpha dust (1..thresh) so transparent backgrounds & corners are strictly alpha=0."""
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
    """Export gold score numerals + FULL ASCII 32..95 arcade display alphabet + exact `glyphs_metrics.json`."""
    metrics = {
        "schemaVersion": "2.0",
        "description": "Sculpted 3D RGBA glyph atlases. `arcade_cyan` covers Space (ASCII 32) and EVERY printable ASCII 33..95 (`!` through `_`).",
        "asciiCoverage": {"arcade_cyan": [32, 95]},
        "fonts": {},
    }
    loaded_fonts = {}

    # 1. Gold Score Numerals (`glyphs_score.png`: 0-9 , : + X)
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

    # 2. FULL ASCII 33..95 Arcade Alphabet (`glyphs_arcade.png`, 7x9 = 63 chars: `!` through `_`!)
    ascii_chars = [chr(code) for code in range(33, 96)]
    assert len(ascii_chars) == 63
    ar_grid = slice_grid_bands(Image.open(masters_ui / "glyphs_ascii_full.png"), 7, 9)
    ar_line_h, ar_pad = 136, 10
    # Measure standard cap height from A..Z (ASCII 65..90 -> indices 32..57)
    cap_heights = []
    for idx in range(32, 58):
        r, c = divmod(idx, 9)
        cap_heights.append(ar_grid[r][c].height)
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
        # True typographic baseline positioning per punctuation symbol!
        baseline_y = int(round(ar_line_h * 0.88))
        if ch in (".", "_"):
            y_off = max(0, baseline_y - nh)
        elif ch == ",":
            y_off = min(ar_line_h - nh, baseline_y - int(round(nh * 0.72)))
        elif ch in ('"', "'", "^", "*"):
            y_off = 6
        elif ch in ("-", "+", "=", ":", ";", "<", ">"):
            y_off = (ar_line_h - nh) // 2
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

    # Verify EVERY ASCII 33..95 character exists!
    for code in range(33, 96):
        assert chr(code) in ar_meta, f"Missing ASCII {code} ({chr(code)})"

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
    print(f"Exported glyphs_score.png ({sc_atlas.size}), FULL ASCII 32..95 glyphs_arcade.png ({ar_atlas.size}), glyphs_metrics.json")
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
    sf = Image.new("RGBA", sh.size, (2, 4, 16, 185))
    sf.putalpha(sa)
    paste_centered(canvas, sf.filter(ImageFilter.GaussianBlur(radius=10)), cx, cy)
    paste_centered(canvas, im, cx, cy)


def export_ui_assets(masters_ui: Path):
    EXPORT.mkdir(parents=True, exist_ok=True)
    ABYSS_EXPORT_UI.mkdir(parents=True, exist_ok=True)
    assets = {}

    # Shared frames & logo
    logo = trim_alpha(Image.open(masters_ui / "title_logo.png"))
    logo = logo.resize((1800, int(round(1800 * logo.height / logo.width))), Image.Resampling.LANCZOS)
    save_stripped_png(logo, EXPORT / "title_logo.png", verify_corners=True)
    assets["title_logo"] = logo

    backdrop = center_crop_resize(Image.open(masters_ui / "title_backdrop.jpg").convert("RGB"), 2752, 2064)
    save_stripped_png(backdrop, EXPORT / "title_backdrop.png")
    assets["title_backdrop"] = backdrop

    tcf = trim_alpha(Image.open(masters_ui / "table_card_frame.png"))
    tcf = tcf.resize((1280, int(round(1280 * tcf.height / tcf.width))), Image.Resampling.LANCZOS)
    save_stripped_png(tcf, EXPORT / "table_card_frame.png", verify_corners=True)
    assets["table_card_frame"] = tcf

    df = trim_alpha(Image.open(masters_ui / "dialog_frame.png"))
    df = df.resize((1200, int(round(1200 * df.height / df.width))), Image.Resampling.LANCZOS)
    save_stripped_png(df, EXPORT / "dialog_frame.png", verify_corners=True)
    assets["dialog_frame"] = df

    # Menu & Hero PLAY buttons (pixel-locked!)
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
    bm_n = bm_n.resize((mw, mh), Image.Resampling.LANCZOS)
    bm_p = bm_p.resize((mw, mh), Image.Resampling.LANCZOS)
    bm_f = bm_f.resize((mw, mh), Image.Resampling.LANCZOS)
    save_stripped_png(bm_n, EXPORT / "btn_menu_normal.png", verify_corners=True)
    save_stripped_png(bm_p, EXPORT / "btn_menu_pressed.png", verify_corners=True)
    save_stripped_png(bm_f, EXPORT / "btn_menu_focused.png", verify_corners=True)
    assets["btn_menu_normal"], assets["btn_menu_pressed"], assets["btn_menu_focused"] = bm_n, bm_p, bm_f

    # Jewel lamps (6x1)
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

    # Abyss Carnival HUD consoles (using NEW quiet satin-gunmetal `hud_deck_clean.png`!)
    hs = trim_alpha(Image.open(masters_ui / "hud_strip_abyss.png"))
    hs = hs.resize((1600, int(round(1600 * hs.height / hs.width))), Image.Resampling.LANCZOS)
    save_stripped_png(hs, ABYSS_EXPORT_UI / "hud_strip.png", verify_corners=True)
    assets["hud_strip"] = hs

    hd = trim_alpha(Image.open(masters_ui / "hud_deck_clean.png"))
    hd = hd.resize((1600, int(round(1600 * hd.height / hd.width))), Image.Resampling.LANCZOS)
    save_stripped_png(hd, ABYSS_EXPORT_UI / "hud_deck.png", verify_corners=True)
    assets["hud_deck"] = hd

    hp = trim_alpha(Image.open(masters_ui / "hud_panel_abyss.png"))
    hp = hp.resize((1040, int(round(1040 * hp.height / hp.width))), Image.Resampling.LANCZOS)
    save_stripped_png(hp, ABYSS_EXPORT_UI / "hud_panel.png", verify_corners=True)
    assets["hud_panel"] = hp

    # Sleeker, Clearer, Unmistakably Tactile Controls (pixel-locked normal & pressed pairs, alpha=0 corners verified!)
    ctrl_specs = [
        ("ctrl_flip_left", "ctrl_flip_left_clean", 720),
        ("ctrl_flip_right", "ctrl_flip_right_clean", 720),
        ("ctrl_launch", "ctrl_launch_clean", 512),
        ("ctrl_nudge_left", "ctrl_nudge_left_clean", 384),
        ("ctrl_nudge_right", "ctrl_nudge_right_clean", 384),
        ("ctrl_pause", "ctrl_pause_clean", 320),
    ]
    for export_base, master_base, target_w in ctrl_specs:
        im_n, im_p = trim_group_locked([
            Image.open(masters_ui / f"{master_base}_normal.png"),
            Image.open(masters_ui / f"{master_base}_pressed.png"),
        ])
        th = int(round(target_w * im_n.height / im_n.width))
        im_n, im_p = im_n.resize((target_w, th), Image.Resampling.LANCZOS), im_p.resize((target_w, th), Image.Resampling.LANCZOS)
        save_stripped_png(im_n, ABYSS_EXPORT_UI / f"{export_base}_normal.png", verify_corners=True)
        save_stripped_png(im_p, ABYSS_EXPORT_UI / f"{export_base}_pressed.png", verify_corners=True)
        assets[f"{export_base}_normal"], assets[f"{export_base}_pressed"] = im_n, im_p

    print("Exported all sleek sculpted UI controls & verified zero corner alpha on every RGBA PNG!")
    return assets


def compose_hud_strip(assets: dict, fonts: dict, width: int, score_str="48,925,400", ball_str="BALL 2 3X"):
    base = assets["hud_strip"]
    h = int(round(width * base.height / base.width))
    canvas = base.resize((width, h), Image.Resampling.LANCZOS).copy()

    sc_im = render_glyph_string(fonts, "score_gold", score_str, int(round(h * 0.255)), max_w=int(round(width * 0.375)), glow_rgba=(255, 200, 50, 120))
    paste_centered(canvas, sc_im, width * 0.382, h * 0.538)

    st_im = render_glyph_string(fonts, "arcade_cyan", ball_str, int(round(h * 0.145)), max_w=int(round(width * 0.155)), tint_rgb=(255, 110, 225), glow_rgba=(255, 30, 175, 110))
    paste_centered(canvas, st_im, width * 0.737, h * 0.538)

    jw_xs = [0.344, 0.396, 0.448, 0.500, 0.552, 0.604, 0.656]
    jw_states = [1, 1, 2, 3, 4, 0, 0]
    jw_d = max(8, int(round(width * 0.039)))
    for xf, st in zip(jw_xs, jw_states):
        paste_centered(canvas, assets["hud_jewels"][st].resize((jw_d, jw_d), Image.Resampling.LANCZOS), width * xf, h * 0.892)

    pa_d = max(16, int(round(h * 0.38)))
    paste_centered(canvas, assets["ctrl_pause_normal"].resize((pa_d, pa_d), Image.Resampling.LANCZOS), width * 0.914, h * 0.615)
    return canvas


def compose_hud_deck(assets: dict, width: int):
    base = assets["hud_deck"]
    h = int(round(width * base.height / base.width))
    canvas = base.resize((width, h), Image.Resampling.LANCZOS).copy()

    # Left & Right Sleek Flipper Paddles seated snugly into the cyan/magenta cradles of hud_deck_clean!
    fl_src = assets["ctrl_flip_left_normal"]
    fl_w = int(round(width * 0.292))
    fl_h = int(round(fl_w * fl_src.height / fl_src.width))
    fl_im = fl_src.resize((fl_w, fl_h), Image.Resampling.LANCZOS).rotate(-44.0, resample=Image.Resampling.BICUBIC, expand=True)
    paste_centered(canvas, fl_im, width * 0.194, h * 0.520)

    fr_src = assets["ctrl_flip_right_normal"]
    fr_w = int(round(width * 0.292))
    fr_h = int(round(fr_w * fr_src.height / fr_src.width))
    fr_im = fr_src.resize((fr_w, fr_h), Image.Resampling.LANCZOS).rotate(44.0, resample=Image.Resampling.BICUBIC, expand=True)
    paste_centered(canvas, fr_im, width * 0.806, h * 0.520)

    # Sleek Left & Right Nudge Buttons seated cleanly inside upper-left & upper-right circular wells!
    nd = int(round(width * 0.104))
    paste_centered(canvas, assets["ctrl_nudge_left_normal"].resize((nd, nd), Image.Resampling.LANCZOS), width * 0.272, h * 0.300)
    paste_centered(canvas, assets["ctrl_nudge_right_normal"].resize((nd, nd), Image.Resampling.LANCZOS), width * 0.728, h * 0.300)

    # Center Launch Medallion seated cleanly inside center brass ring!
    ln_d = int(round(width * 0.246))
    paste_centered(canvas, assets["ctrl_launch_normal"].resize((ln_d, ln_d), Image.Resampling.LANCZOS), width * 0.500, h * 0.530)

    art_sizes = {
        "flip_left": [fl_w, fl_h],
        "flip_right": [fr_w, fr_h],
        "nudge_left": [nd, nd],
        "nudge_right": [nd, nd],
        "launch": [ln_d, ln_d],
    }
    return canvas, art_sizes


def compose_hud_panel(assets: dict, fonts: dict, height: int, include_touch_dock: bool = True):
    base = assets["hud_panel"]
    w = int(round(height * base.width / base.height))
    canvas = base.resize((w, height), Image.Resampling.LANCZOS).copy()

    paste_centered(canvas, render_glyph_string(fonts, "arcade_cyan", "SCORE", max(10, int(round(height * 0.023))), max_w=int(w * 0.44), glow_rgba=(0, 240, 255, 110)), w * 0.50, height * 0.178)
    paste_centered(canvas, render_glyph_string(fonts, "score_gold", "48,925,400", max(16, int(round(height * 0.060))), max_w=int(w * 0.47), glow_rgba=(255, 200, 50, 125)), w * 0.50, height * 0.244)
    paste_centered(canvas, render_glyph_string(fonts, "arcade_cyan", "BALL 2  3X", max(12, int(round(height * 0.034))), max_w=int(w * 0.46), tint_rgb=(255, 110, 225), glow_rgba=(255, 25, 180, 110)), w * 0.50, height * 0.408)
    paste_centered(canvas, render_glyph_string(fonts, "arcade_cyan", "MAW MULTIBALL!", max(11, int(round(height * 0.030))), max_w=int(w * 0.46), tint_rgb=(180, 255, 65), glow_rgba=(180, 255, 25, 115)), w * 0.50, height * 0.556)
    paste_centered(canvas, render_glyph_string(fonts, "arcade_cyan", "JACKPOT LIT", max(10, int(round(height * 0.021))), max_w=int(w * 0.44), glow_rgba=(0, 245, 255, 100)), w * 0.50, height * 0.594)
    paste_centered(canvas, render_glyph_string(fonts, "arcade_cyan", "3X COMBO +250K", max(10, int(round(height * 0.024))), max_w=int(w * 0.46), tint_rgb=(255, 215, 70), glow_rgba=(255, 185, 30, 100)), w * 0.50, height * 0.676)

    jw_xs = [0.325, 0.395, 0.465, 0.535, 0.605, 0.675]
    jw_d = max(8, int(round(w * 0.062)))
    for xf, st in zip(jw_xs, [1, 1, 2, 3, 4, 0]):
        paste_centered(canvas, assets["hud_jewels"][st].resize((jw_d, jw_d), Image.Resampling.LANCZOS), w * xf, height * 0.740)

    ln_d = int(round(w * 0.255))
    pa_d = int(round(w * 0.195))
    if include_touch_dock:
        paste_centered(canvas, assets["ctrl_launch_normal"].resize((ln_d, ln_d), Image.Resampling.LANCZOS), w * 0.385, height * 0.882)
        paste_centered(canvas, assets["ctrl_pause_normal"].resize((pa_d, pa_d), Image.Resampling.LANCZOS), w * 0.655, height * 0.882)
    else:
        # Keyboard legend cleanly rendered using full ASCII sculpted glyphs!
        lines = ["[Z] / [/]  FLIP", "[SPACE]  LAUNCH", "[X] / [.]  NUDGE", "[ESC]  PAUSE"]
        for i, line in enumerate(lines):
            t = render_glyph_string(fonts, "arcade_cyan", line, max(10, int(round(height * 0.021))), max_w=int(w * 0.52), glow_rgba=(0, 230, 255, 90))
            paste_centered(canvas, t, w * 0.50, height * (0.835 + i * 0.032))
    return canvas, {"launch_d": ln_d, "pause_d": pa_d}


def compute_stacked_layout(name: str, w_pt: int, h_pt: int, scale: int, safe: dict, assets: dict):
    """Deterministic responsive layout for ANY portrait / split / outer-foldable screen!"""
    W_px, H_px = w_pt * scale, h_pt * scale
    st_t, st_b, st_l, st_r = safe["top"] * scale, safe["bottom"] * scale, safe["left"] * scale, safe["right"] * scale
    ux0, uy0, ux1, uy1 = st_l, st_t, W_px - st_r, H_px - st_b
    uw, uh = ux1 - ux0, uy1 - uy0

    strip_ar = assets["hud_strip"].width / assets["hud_strip"].height   # ~3.42
    deck_ar = assets["hud_deck"].width / assets["hud_deck"].height      # ~2.31
    pf_ar = 600.0 / 1000.0                                              # 0.60 (3:5!)

    # Target crisp readable strip & deck widths constrained to usable width & compact vertical budget
    max_strip_h = int(round(uh * 0.145))
    strip_w = min(int(round(uw * 0.97)), int(round(max_strip_h * strip_ar)))
    strip_h = int(round(strip_w / strip_ar))

    # Guarantee deck height leaves >= 44 pt per control button (especially launch & nudge!)
    min_deck_h = int(round(108 * scale)) if uh / scale < 680 else int(round(138 * scale))
    max_deck_h = int(round(uh * 0.24))
    deck_h = max(min_deck_h, min(max_deck_h, int(round(uw * 0.98 / deck_ar))))
    deck_w = min(int(round(uw * 0.98)), int(round(deck_h * deck_ar)))
    deck_h = int(round(deck_w / deck_ar))

    gap = max(2, int(round(4 * scale)))
    pf_h_avail = uh - strip_h - deck_h - gap * 2
    pf_w = min(uw, int(round(pf_h_avail * pf_ar)))
    pf_h = int(round(pf_w / pf_ar))
    if pf_h > pf_h_avail:
        pf_h = pf_h_avail
        pf_w = int(round(pf_h * pf_ar))

    # Vertically center the assembled cabinet stack inside the safe usable box!
    total_h = strip_h + gap + pf_h + gap + deck_h
    top_y = uy0 + max(0, (uh - total_h) // 2)
    cx = ux0 + uw // 2

    strip_x, strip_y = cx - strip_w // 2, top_y
    pf_x, pf_y = cx - pf_w // 2, strip_y + strip_h + gap
    deck_x, deck_y = cx - deck_w // 2, pf_y + pf_h + gap - max(2, int(round(2 * scale)))

    # Exact changing-text bays
    score_bay = [int(round(strip_x + strip_w * 0.180)), int(round(strip_y + strip_h * 0.385)), int(round(strip_w * 0.405)), int(round(strip_h * 0.305))]
    status_bay = [int(round(strip_x + strip_w * 0.650)), int(round(strip_y + strip_h * 0.385)), int(round(strip_w * 0.175)), int(round(strip_h * 0.305))]

    # Control art sizes & touch rects (clamped strictly inside usable safe rect AND >= 44 pt!)
    fl_ar = assets["ctrl_flip_left_normal"].height / assets["ctrl_flip_left_normal"].width
    fl_w = int(round(deck_w * 0.292))
    fl_h = int(round(fl_w * fl_ar))
    nd = int(round(deck_w * 0.104))
    ln_d = int(round(deck_w * 0.246))
    pa_d = max(16, int(round(strip_h * 0.38)))

    def mk_touch(cx_px, cy_px, min_w_pt, min_h_pt, art_w, art_h):
        tw = max(int(round(min_w_pt * scale)), art_w)
        th = max(int(round(min_h_pt * scale)), art_h)
        x0 = max(ux0, min(ux1 - tw, int(round(cx_px - tw / 2))))
        y0 = max(uy0, min(uy1 - th, int(round(cy_px - th / 2))))
        return [round(x0 / scale, 2), round(y0 / scale, 2), round(tw / scale, 2), round(th / scale, 2)]

    fl_cx, fl_cy = deck_x + deck_w * 0.194, deck_y + deck_h * 0.520
    fr_cx, fr_cy = deck_x + deck_w * 0.806, deck_y + deck_h * 0.520
    nl_cx, nl_cy = deck_x + deck_w * 0.272, deck_y + deck_h * 0.300
    nr_cx, nr_cy = deck_x + deck_w * 0.728, deck_y + deck_h * 0.300
    ln_cx, ln_cy = deck_x + deck_w * 0.500, deck_y + deck_h * 0.530
    pa_cx, pa_cy = strip_x + strip_w * 0.914, strip_y + strip_h * 0.615

    return {
        "mode": "stacked_portrait",
        "canvasPt": [w_pt, h_pt],
        "canvasPx": [W_px, H_px],
        "scaleFactor": scale,
        "safeInsetsPt": safe,
        "playfieldRectPx": [pf_x, pf_y, pf_w, pf_h],
        "hudStrip": {
            "rectPx": [strip_x, strip_y, strip_w, strip_h],
            "scoreBayPx": score_bay,
            "scoreBayPt": [round(v / scale, 2) for v in score_bay],
            "statusBayPx": status_bay,
            "statusBayPt": [round(v / scale, 2) for v in status_bay],
            "jewelCentersPx": [[int(round(strip_x + strip_w * xf)), int(round(strip_y + strip_h * 0.892))] for xf in [0.344, 0.396, 0.448, 0.500, 0.552, 0.604, 0.656]],
        },
        "hudDeck": {"rectPx": [deck_x, deck_y, deck_w, deck_h]},
        "controls": {
            "pause": {"artCenterPx": [int(round(pa_cx)), int(round(pa_cy))], "artSizePx": [pa_d, pa_d], "artSizePt": [round(pa_d / scale, 2), round(pa_d / scale, 2)], "angleDeg": 0.0, "touchRectPt": mk_touch(pa_cx, pa_cy, 46, 46, pa_d, pa_d)},
            "flip_left": {"artCenterPx": [int(round(fl_cx)), int(round(fl_cy))], "artSizePx": [fl_w, fl_h], "artSizePt": [round(fl_w / scale, 2), round(fl_h / scale, 2)], "angleDeg": 44.0, "touchRectPt": mk_touch(fl_cx, fl_cy, 88, 60, fl_w, fl_h)},
            "flip_right": {"artCenterPx": [int(round(fr_cx)), int(round(fr_cy))], "artSizePx": [fl_w, fl_h], "artSizePt": [round(fl_w / scale, 2), round(fl_h / scale, 2)], "angleDeg": -44.0, "touchRectPt": mk_touch(fr_cx, fr_cy, 88, 60, fl_w, fl_h)},
            "launch": {"artCenterPx": [int(round(ln_cx)), int(round(ln_cy))], "artSizePx": [ln_d, ln_d], "artSizePt": [round(ln_d / scale, 2), round(ln_d / scale, 2)], "angleDeg": 0.0, "touchRectPt": mk_touch(ln_cx, ln_cy, 62, 62, ln_d, ln_d)},
            "nudge_left": {"artCenterPx": [int(round(nl_cx)), int(round(nl_cy))], "artSizePx": [nd, nd], "artSizePt": [round(nd / scale, 2), round(nd / scale, 2)], "angleDeg": 0.0, "touchRectPt": mk_touch(nl_cx, nl_cy, 46, 46, nd, nd)},
            "nudge_right": {"artCenterPx": [int(round(nr_cx)), int(round(nr_cy))], "artSizePx": [nd, nd], "artSizePt": [round(nd / scale, 2), round(nd / scale, 2)], "angleDeg": 0.0, "touchRectPt": mk_touch(nr_cx, nr_cy, 46, 46, nd, nd)},
        },
    }


def compute_landscape_layout(name: str, w_pt: int, h_pt: int, scale: int, safe: dict, assets: dict, keyboard_only: bool = False):
    """Deterministic responsive layout for iPad Landscape, iPhone Duo Inner, and Mac/Linux 1280x960!"""
    W_px, H_px = w_pt * scale, h_pt * scale
    st_t, st_b, st_l, st_r = safe["top"] * scale, safe["bottom"] * scale, safe["left"] * scale, safe["right"] * scale
    ux0, uy0, ux1, uy1 = st_l, st_t, W_px - st_r, H_px - st_b
    uw, uh = ux1 - ux0, uy1 - uy0

    pf_ar = 600.0 / 1000.0
    panel_ar = assets["hud_panel"].width / assets["hud_panel"].height  # ~0.513

    pf_h = int(round(uh * 0.96))
    pf_w = int(round(pf_h * pf_ar))
    pf_y = uy0 + (uh - pf_h) // 2

    if keyboard_only:
        # Center playfield + tall side backbox cleanly with balanced surround wings
        panel_h = int(round(uh * 0.88))
        panel_w = int(round(panel_h * panel_ar))
        gap = int(round(36 * scale))
        tot_w = pf_w + gap + panel_w
        pf_x = ux0 + (uw - tot_w) // 2
        panel_x = pf_x + pf_w + gap
        panel_y = uy0 + (uh - panel_h) // 2
    else:
        # Leave ergonomic left thumb wing (~14% width) for Left Flipper + Left Nudge!
        left_wing = max(int(round(132 * scale)), int(round(uw * 0.145)))
        pf_x = ux0 + left_wing
        right_avail = ux1 - (pf_x + pf_w) - int(round(16 * scale))
        panel_h = min(int(round(uh * 0.78)), int(round(right_avail / panel_ar)))
        panel_w = int(round(panel_h * panel_ar))
        panel_x = pf_x + pf_w + max(int(round(12 * scale)), (right_avail - panel_w) // 2)
        panel_y = uy0 + int(round(10 * scale))

    # Exact changing-text bays inside hud_panel!
    def bay(x0f, y0f, wf, hf):
        b = [int(round(panel_x + panel_w * x0f)), int(round(panel_y + panel_h * y0f)), int(round(panel_w * wf)), int(round(panel_h * hf))]
        return b, [round(v / scale, 2) for v in b]

    sb_px, sb_pt = bay(0.245, 0.145, 0.510, 0.153)
    bb_px, bb_pt = bay(0.245, 0.362, 0.510, 0.090)
    mb_px, mb_pt = bay(0.245, 0.518, 0.510, 0.100)
    ob_px, ob_pt = bay(0.245, 0.638, 0.510, 0.077)

    layout = {
        "mode": "desktop_keyboard" if keyboard_only else "landscape_side_panel",
        "canvasPt": [w_pt, h_pt],
        "canvasPx": [W_px, H_px],
        "scaleFactor": scale,
        "safeInsetsPt": safe,
        "playfieldRectPx": [pf_x, pf_y, pf_w, pf_h],
        "hudPanel": {
            "rectPx": [panel_x, panel_y, panel_w, panel_h],
            "scoreBayPx": sb_px, "scoreBayPt": sb_pt,
            "statusBayPx": bb_px, "statusBayPt": bb_pt,
            "modeBayPx": mb_px, "modeBayPt": mb_pt,
            "missionBayPx": ob_px, "missionBayPt": ob_pt,
            "jewelCentersPx": [[int(round(panel_x + panel_w * xf)), int(round(panel_y + panel_h * 0.740))] for xf in [0.325, 0.395, 0.465, 0.535, 0.605, 0.675]],
        },
        "controls": {},
    }

    if keyboard_only:
        layout["keyboardBindings"] = {
            "flip_left": ["Z", "LeftShift"], "flip_right": ["/", "RightShift"],
            "launch": ["Space", "Enter"], "nudge_left": ["X"], "nudge_right": ["."], "pause": ["Escape", "P"],
        }
        return layout

    fl_ar = assets["ctrl_flip_left_normal"].height / assets["ctrl_flip_left_normal"].width
    fl_w = min(int(round(left_wing * 0.88)), int(round(164 * scale)))
    fl_h = int(round(fl_w * fl_ar))
    nd = min(int(round(left_wing * 0.56)), int(round(88 * scale)))
    ln_d = int(round(panel_w * 0.255))
    pa_d = int(round(panel_w * 0.195))

    def mk_touch(cx_px, cy_px, min_w_pt, min_h_pt, art_w, art_h):
        tw = max(int(round(min_w_pt * scale)), art_w)
        th = max(int(round(min_h_pt * scale)), art_h)
        x0 = max(ux0, min(ux1 - tw, int(round(cx_px - tw / 2))))
        y0 = max(uy0, min(uy1 - th, int(round(cy_px - th / 2))))
        return [round(x0 / scale, 2), round(y0 / scale, 2), round(tw / scale, 2), round(th / scale, 2)]

    fl_cx, fl_cy = ux0 + left_wing * 0.50, uy1 - max(fl_h // 2 + int(round(14 * scale)), int(round(uh * 0.10)))
    nl_cx, nl_cy = ux0 + left_wing * 0.50, fl_cy - fl_h * 0.55 - nd * 0.62 - int(round(10 * scale))
    fr_cx, fr_cy = ux1 - fl_w * 0.56 - int(round(14 * scale)), fl_cy
    nr_cx, nr_cy = fr_cx - fl_w * 0.55 - nd * 0.60 - int(round(16 * scale)), fl_cy
    ln_cx, ln_cy = panel_x + panel_w * 0.385, panel_y + panel_h * 0.882
    pa_cx, pa_cy = panel_x + panel_w * 0.655, panel_y + panel_h * 0.882

    layout["controls"] = {
        "flip_left": {"artCenterPx": [int(round(fl_cx)), int(round(fl_cy))], "artSizePx": [fl_w, fl_h], "artSizePt": [round(fl_w / scale, 2), round(fl_h / scale, 2)], "angleDeg": 12.0, "touchRectPt": mk_touch(fl_cx, fl_cy, 88, 64, fl_w, fl_h)},
        "nudge_left": {"artCenterPx": [int(round(nl_cx)), int(round(nl_cy))], "artSizePx": [nd, nd], "artSizePt": [round(nd / scale, 2), round(nd / scale, 2)], "angleDeg": 0.0, "touchRectPt": mk_touch(nl_cx, nl_cy, 52, 52, nd, nd)},
        "flip_right": {"artCenterPx": [int(round(fr_cx)), int(round(fr_cy))], "artSizePx": [fl_w, fl_h], "artSizePt": [round(fl_w / scale, 2), round(fl_h / scale, 2)], "angleDeg": -12.0, "touchRectPt": mk_touch(fr_cx, fr_cy, 88, 64, fl_w, fl_h)},
        "nudge_right": {"artCenterPx": [int(round(nr_cx)), int(round(nr_cy))], "artSizePx": [nd, nd], "artSizePt": [round(nd / scale, 2), round(nd / scale, 2)], "angleDeg": 0.0, "touchRectPt": mk_touch(nr_cx, nr_cy, 52, 52, nd, nd)},
        "launch": {"artCenterPx": [int(round(ln_cx)), int(round(ln_cy))], "artSizePx": [ln_d, ln_d], "artSizePt": [round(ln_d / scale, 2), round(ln_d / scale, 2)], "angleDeg": 0.0, "touchRectPt": mk_touch(ln_cx, ln_cy, 56, 56, ln_d, ln_d)},
        "pause": {"artCenterPx": [int(round(pa_cx)), int(round(pa_cy))], "artSizePx": [pa_d, pa_d], "artSizePt": [round(pa_d / scale, 2), round(pa_d / scale, 2)], "angleDeg": 0.0, "touchRectPt": mk_touch(pa_cx, pa_cy, 48, 48, pa_d, pa_d)},
    }
    return layout


def render_gameplay_from_spec(spec: dict, assets: dict, fonts: dict, abyss_lit: Image.Image, surround_im: Image.Image) -> Image.Image:
    W_px, H_px = spec["canvasPx"]
    canvas = center_crop_resize(surround_im.convert("RGB"), W_px, H_px).convert("RGBA")

    # Playfield
    px, py, pw, ph = spec["playfieldRectPx"]
    canvas.alpha_composite(abyss_lit.resize((pw, ph), Image.Resampling.LANCZOS), (px, py))

    if spec["mode"] == "stacked_portrait":
        sx, sy, sw, sh = spec["hudStrip"]["rectPx"]
        canvas.alpha_composite(compose_hud_strip(assets, fonts, sw), (sx, sy))
        dx, dy, dw, dh = spec["hudDeck"]["rectPx"]
        deck_im, _ = compose_hud_deck(assets, dw)
        canvas.alpha_composite(deck_im, (dx, dy))
    else:
        kx, ky, kw, kh = spec["hudPanel"]["rectPx"]
        kb = (spec["mode"] == "desktop_keyboard")
        panel_im, _ = compose_hud_panel(assets, fonts, kh, include_touch_dock=not kb)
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
    wx0, wy0, wx1, wy1 = int(round(width * 0.155)), int(round(h * 0.305)), int(round(width * 0.847)), int(round(h * 0.838))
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
    # Engine-accurate LIT playfield directly from Abyss Carnival's `preview.png` right half (1200x2000)!
    prev_dual = Image.open(ABYSS_DIR / "preview.png").convert("RGB")
    abyss_lit = prev_dual.crop((prev_dual.width // 2, 0, prev_dual.width, prev_dual.height)).convert("RGBA")
    sur_ip = Image.open(ABYSS_DIR / "export" / "surround_iphone.png").convert("RGB")
    sur_ipad_p = Image.open(ABYSS_DIR / "export" / "surround_ipad.png").convert("RGB")
    sur_ipad_l = Image.open(ABYSS_DIR / "export" / "surround_ipad_landscape.png").convert("RGB")
    sur_mac = Image.open(ABYSS_DIR / "export" / "surround_mac.png").convert("RGB")

    # Compute ALL 12 real device layouts!
    layouts = {
        "iphone_se":          compute_stacked_layout("iphone_se",          375,  667, 2, {"top": 20, "bottom": 0,  "left": 0, "right": 0},  assets),
        "iphone_15":          compute_stacked_layout("iphone_15",          393,  852, 3, {"top": 59, "bottom": 34, "left": 0, "right": 0},  assets),
        "iphone_16_pro":      compute_stacked_layout("iphone_16_pro",      402,  874, 3, {"top": 62, "bottom": 34, "left": 0, "right": 0},  assets),
        "iphone_16_pro_max":  compute_stacked_layout("iphone_16_pro_max",  440,  956, 3, {"top": 62, "bottom": 34, "left": 0, "right": 0},  assets),
        "iphone_duo_outer":   compute_stacked_layout("iphone_duo_outer",   466,  678, 2, {"top": 20, "bottom": 34, "left": 0, "right": 84}, assets),
        "iphone_duo_inner":   compute_landscape_layout("iphone_duo_inner", 951,  669, 2, {"top": 20, "bottom": 20, "left": 0, "right": 0},  assets),
        "ipad_11_portrait":   compute_stacked_layout("ipad_11_portrait",   834,  1194, 2, {"top": 24, "bottom": 20, "left": 0, "right": 0}, assets),
        "ipad_11_landscape":  compute_landscape_layout("ipad_11_landscape", 1194, 834, 2, {"top": 24, "bottom": 20, "left": 0, "right": 0}, assets),
        "ipad_13_portrait":   compute_stacked_layout("ipad_13_portrait",   1024, 1366, 2, {"top": 24, "bottom": 20, "left": 0, "right": 0}, assets),
        "ipad_13_landscape":  compute_landscape_layout("ipad_13_landscape", 1366, 1024, 2, {"top": 24, "bottom": 20, "left": 0, "right": 0}, assets),
        "ipad_split_view":    compute_stacked_layout("ipad_split_view",    507,  1024, 2, {"top": 24, "bottom": 20, "left": 0, "right": 0}, assets),
        "desktop_mac_linux":  compute_landscape_layout("desktop_mac_linux", 1280, 960, 1, {"top": 12, "bottom": 12, "left": 12, "right": 12}, assets, keyboard_only=True),
    }

    # Validate EVERY SINGLE SCREEN mathematically (>= 44pt touch hitboxes, artSize present, text bays present, zero keepout violation!)
    for lname, ls in layouts.items():
        w_pt, h_pt = ls["canvasPt"]
        safe = ls["safeInsetsPt"]
        if ls["mode"] == "stacked_portrait":
            assert "scoreBayPt" in ls["hudStrip"] and "statusBayPt" in ls["hudStrip"]
        else:
            for k in ("scoreBayPt", "statusBayPt", "modeBayPt", "missionBayPt"):
                assert k in ls["hudPanel"], f"Missing {k} on {lname}"
        for cname, cs in ls["controls"].items():
            assert "artSizePx" in cs and "artSizePt" in cs, f"Missing artSize on {lname}.{cname}"
            tx, ty, tw, th = cs["touchRectPt"]
            assert tw >= 44.0 and th >= 44.0, f"{lname}.{cname} touch {tw}x{th}pt < 44pt"
            assert tx >= safe["left"] - 0.5 and tx + tw <= w_pt - safe["right"] + 0.5, f"{lname}.{cname} violates horizontal safe inset!"
            assert ty >= safe["top"] - 0.5 and ty + th <= h_pt - safe["bottom"] + 0.5, f"{lname}.{cname} violates vertical safe inset!"
    print(f"VALIDATED ALL {len(layouts)} DEVICE SCREEN LAYOUTS (touch >= 44 pt, safe keepouts, artSize, text bays)!")

    # Render showcase gameplay previews proving tightest phone, flagship phone, Duo outer, iPad Portrait, iPad Landscape, and Desktop!
    save_stripped_png(render_gameplay_from_spec(layouts["iphone_16_pro_max"], assets, fonts, abyss_lit, sur_ip), HERE / "preview_gameplay_iphone.png")
    save_stripped_png(render_gameplay_from_spec(layouts["iphone_se"], assets, fonts, abyss_lit, sur_ip), HERE / "preview_gameplay_iphone_se.png")
    save_stripped_png(render_gameplay_from_spec(layouts["iphone_duo_outer"], assets, fonts, abyss_lit, sur_ip), HERE / "preview_gameplay_duo_outer.png")
    save_stripped_png(render_gameplay_from_spec(layouts["ipad_13_portrait"], assets, fonts, abyss_lit, sur_ipad_p), HERE / "preview_gameplay_ipad_portrait.png")
    save_stripped_png(render_gameplay_from_spec(layouts["ipad_13_landscape"], assets, fonts, abyss_lit, sur_ipad_l), HERE / "preview_gameplay_ipad_landscape.png")
    save_stripped_png(render_gameplay_from_spec(layouts["desktop_mac_linux"], assets, fonts, abyss_lit, sur_mac), HERE / "preview_gameplay_desktop.png")

    # Title previews (iPad & iPhone)
    abyss_bg = Image.open(masters_root / "tables" / "abyss_carnival" / "backglass_master.jpg").convert("RGB")
    molten_sb = Image.open(MOLTEN_DIR / "masters" / "style_bible.jpg").convert("RGB")
    neon_sb = Image.open(NEON_DIR / "masters" / "style_bible.jpg").convert("RGB")

    ti_ipad = assets["title_backdrop"].convert("RGBA").copy()
    logo_ipad = assets["title_logo"].resize((1520, int(round(1520 * assets["title_logo"].height / assets["title_logo"].width))), Image.Resampling.LANCZOS)
    paste_centered(ti_ipad, logo_ipad, 1376, 240)
    paste_centered(ti_ipad, compose_framed_table_card(assets, fonts, molten_sb, "MOLTEN SUGAR", 780, dim_factor=0.68), 480, 1020)
    paste_centered(ti_ipad, compose_framed_table_card(assets, fonts, neon_sb, "NEON MONSTER JAM", 780, dim_factor=0.68), 2272, 1020)
    paste_centered(ti_ipad, compose_framed_table_card(assets, fonts, abyss_bg, "ABYSS CARNIVAL", 1180, title_y_frac=0.358, title_h_frac=0.044, title_max_w_frac=0.238), 1376, 975)
    paste_centered(ti_ipad, compose_labeled_button(assets["btn_menu_normal"], fonts, "SCORES", 680, tint_rgb=(175, 250, 255)), 535, 1795)
    paste_centered(ti_ipad, compose_labeled_button(assets["btn_menu_normal"], fonts, "OPTIONS", 680, tint_rgb=(175, 250, 255)), 2217, 1795)
    paste_centered(ti_ipad, compose_labeled_button(assets["btn_play_normal"], fonts, "PLAY", 880, tint_rgb=(255, 242, 165), glow_rgba=(255, 215, 45, 145)), 1376, 1785)
    save_stripped_png(ti_ipad.convert("RGB"), HERE / "preview_title_ipad.png")

    ti_ip = center_crop_resize(Image.open(masters_root / "interface" / "title_backdrop.jpg").convert("RGB"), 1320, 2868).convert("RGBA")
    logo_ip = assets["title_logo"].resize((1180, int(round(1180 * assets["title_logo"].height / assets["title_logo"].width))), Image.Resampling.LANCZOS)
    paste_centered(ti_ip, logo_ip, 660, 415)
    paste_centered(ti_ip, compose_framed_table_card(assets, fonts, abyss_bg, "ABYSS CARNIVAL", 1160, title_y_frac=0.358, title_h_frac=0.044, title_max_w_frac=0.238), 660, 1275)
    for jx, st in [(560, 0), (660, 1), (760, 0)]:
        paste_centered(ti_ip, assets["hud_jewels"][st].resize((68, 68), Image.Resampling.LANCZOS), jx, 1810)
    paste_centered(ti_ip, compose_labeled_button(assets["btn_play_normal"], fonts, "PLAY", 1100, tint_rgb=(255, 242, 165), glow_rgba=(255, 215, 45, 145)), 660, 2060)
    paste_centered(ti_ip, compose_labeled_button(assets["btn_menu_normal"], fonts, "TABLES", 980, tint_rgb=(175, 250, 255)), 660, 2325)
    paste_centered(ti_ip, compose_labeled_button(assets["btn_menu_normal"], fonts, "SCORES", 980, tint_rgb=(175, 250, 255)), 660, 2575)
    save_stripped_png(ti_ip.convert("RGB"), HERE / "preview_title_iphone.png")

    # Controls & Full ASCII 33..95 Proof Sheet
    sheet = Image.new("RGBA", (2200, 1620), (8, 12, 28, 255))
    paste_centered(sheet, render_glyph_string(fonts, "arcade_cyan", "CLEAN SCULPTED CONTROLS & FULL ASCII 33-95", 50, max_w=2040, tint_rgb=(255, 235, 145)), 1100, 72)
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
    # Full ASCII punctuation + symbol proof line!
    ascii_proof = "!\"#$%&'()*+,-./0123456789:;<=>?@ [\\]^_"
    paste_centered(sheet, render_glyph_string(fonts, "arcade_cyan", ascii_proof, 52, max_w=2080, glow_rgba=(0, 240, 255, 95)), 1100, 1515)
    save_stripped_png(sheet.convert("RGB"), HERE / "preview_controls_sheet.png")

    ui_doc = {
        "schemaVersion": "3.0",
        "artDirection": "Refined Tactile Sculpted Arcade Hardware (Clearer Controls, Full ASCII 32..95)",
        "glyphMetrics": "export/glyphs_metrics.json",
        "responsiveRules": {
            "modeSelection": "Use `desktop_keyboard` when pointer/keyboard desktop; else `landscape_side_panel` when usableWidth / usableHeight >= 1.10; else `stacked_portrait`.",
            "tableAspect": "3:5 (600 x 1000 units for Abyss Carnival)",
            "minTouchTargetPt": 44.0,
        },
        "sharedLayers": {
            "titleLogo": "export/title_logo.png",
            "titleBackdrop": "export/title_backdrop.png",
            "tableCardFrame": {"file": "export/table_card_frame.png", "windowNorm": [0.155, 0.305, 0.692, 0.533]},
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
    print("Wrote tools/art/interface/ui.json and ALL gameplay/title/control previews!")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--masters-dir", default=None, help="Path to external pinball-art-masters root directory")
    args = ap.parse_args()
    root = resolve_masters_root(args.masters_dir)
    masters_ui = root / "interface"
    fonts = build_glyph_sheets(masters_ui)
    assets = export_ui_assets(masters_ui)
    build_all_screens_and_ui_json(root, assets, fonts)


if __name__ == "__main__":
    main()
