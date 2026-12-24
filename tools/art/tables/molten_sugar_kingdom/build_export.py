#!/usr/bin/env python3
"""
Builds ALL exported art assets (`export/`), `export/sheets.json`, and 4-state engine-accurate
composited previews (`preview.png`, `preview_midgame_up.png`, `preview_iphone.png`, `preview_ipad.png`)
for the blank-page 720 x 960 (3:4) Molten Sugar Kingdom pinball table.

Usage:
    python build_export.py --masters-dir <masters-dir>
  (or set PINBALL_ART_MASTERS environment variable)

Guarantees:
- `background.png` (1440 x 1920) & `background_hi.png` (2160 x 2880) contain ONLY static deck art.
- Every sprite's scale, offset, inset, and rotation is read strictly from `layout.json` `"placement"`
  (and `risingObstacles`) so previews and live engine render identically.
- Every PNG is 8-bit, <= 4096 px/edge, < 16 MB, IHDR/IDAT/IEND-only, alpha dust <= 8 -> 0.
"""

import argparse
import io
import json
import math
import os
import struct
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter

HERE = Path(__file__).resolve().parent
EXPORT = HERE / "export"
LAYOUT = json.loads((HERE / "layout.json").read_text(encoding="utf-8"))

W = int(LAYOUT["units"]["width"])    # 720
H = int(LAYOUT["units"]["height"])   # 960
PPU = 4


def resolve_masters_dir(cli_dir: str | None) -> Path:
    raw = cli_dir or os.environ.get("PINBALL_ART_MASTERS")
    if raw:
        p = Path(raw).expanduser().resolve()
        sub = p / "tables" / "molten_sugar_kingdom"
        return sub if sub.is_dir() else p
    raise SystemExit("Pass --masters-dir <dir> or set PINBALL_ART_MASTERS.")


def clean_alpha(im: Image.Image, thresh: int = 8) -> Image.Image:
    im = im.convert("RGBA")
    arr = np.asarray(im).copy()
    arr[arr[..., 3] <= thresh] = 0
    return Image.fromarray(arr, "RGBA")


def save_stripped_png(im: Image.Image, path: Path):
    if im.mode == "RGBA":
        im = clean_alpha(im)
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


def trim_alpha(im: Image.Image, thresh: int = 16) -> Image.Image:
    im = clean_alpha(im, thresh=8)
    a = np.asarray(im)[..., 3]
    ys, xs = np.nonzero(a > thresh)
    if not len(xs):
        return im
    return im.crop((int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1))


def fit_in_cell(im: Image.Image, cell_w: int, cell_h: int, pad_frac: float = 0.05, align: str = "center") -> Image.Image:
    im = trim_alpha(im)
    iw, ih = im.size
    mw = max(1, int(round(cell_w * (1.0 - 2 * pad_frac))))
    mh = max(1, int(round(cell_h * (1.0 - 2 * pad_frac))))
    sc = min(mw / iw, mh / ih)
    nw, nh = max(1, int(round(iw * sc))), max(1, int(round(ih * sc)))
    res = im.resize((nw, nh), Image.Resampling.LANCZOS)
    canvas = Image.new("RGBA", (cell_w, cell_h), (0, 0, 0, 0))
    x = (cell_w - nw) // 2
    if align == "bottom":
        y = cell_h - nh - int(round(cell_h * pad_frac))
    elif align == "top":
        y = int(round(cell_h * pad_frac))
    else:
        y = (cell_h - nh) // 2
    canvas.alpha_composite(res, (x, y))
    return clean_alpha(canvas)


def solid_bbox(im: Image.Image, alpha_thresh: int = 235):
    """Exact same solid-body bbox measurement as check_frames.py (alpha > 235, row/col coverage > 10/255)."""
    a = np.asarray(im.convert("RGBA"))[..., 3]
    solid = (a > alpha_thresh).astype(np.float32) * 255.0
    xs = np.where(solid.mean(axis=0) > 10.0)[0]
    ys = np.where(solid.mean(axis=1) > 10.0)[0]
    if not len(xs) or not len(ys):
        ys2, xs2 = np.nonzero(a > 128)
        if not len(xs2):
            return 0, 0, im.width, im.height
        return int(xs2.min()), int(ys2.min()), int(xs2.max()) + 1, int(ys2.max()) + 1
    return int(xs[0]), int(ys[0]), int(xs[-1]) + 1, int(ys[-1]) + 1


def fit_solid_matched(hit_im: Image.Image, base_cell: Image.Image, cap_outer_glow: bool = True) -> Image.Image:
    """
    Scale and align `hit_im` inside `base_cell.size` so its solid body (`alpha > 235`) matches
    `base_cell`'s exact solid width, height, and center — ZERO shrinking or jumping on hit!
    Glow/sparks extending outside the resting solid silhouette stay bright and soft (`alpha <= 226`)
    and feather smoothly to 0 across the outer 4 px cell border so corners remain strictly alpha=0.
    """
    cw, ch = base_cell.size
    hit_im = clean_alpha(hit_im)
    rx0, ry0, rx1, ry1 = solid_bbox(base_cell)
    rw, rh = max(1, rx1 - rx0), max(1, ry1 - ry0)
    rcx, rcy = (rx0 + rx1) / 2.0, (ry0 + ry1) / 2.0

    hx0, hy0, hx1, hy1 = solid_bbox(hit_im)
    hw, hh = max(1, hx1 - hx0), max(1, hy1 - hy0)
    hcx, hcy = (hx0 + hx1) / 2.0, (hy0 + hy1) / 2.0

    sx, sy = rw / hw, rh / hh
    if 0.92 <= (sx / sy) <= 1.08:
        sc = 0.5 * (sx + sy)
        sx = sy = sc
    nw = max(1, int(round(hit_im.width * sx)))
    nh = max(1, int(round(hit_im.height * sy)))
    res = hit_im.resize((nw, nh), Image.Resampling.LANCZOS)

    ox = int(round(rcx - hcx * sx))
    oy = int(round(rcy - hcy * sy))
    canvas = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    sx0, sy0 = max(0, -ox), max(0, -oy)
    dx0, dy0 = max(0, ox), max(0, oy)
    bw, bh = min(nw - sx0, cw - dx0), min(nh - sy0, ch - dy0)
    if bw > 0 and bh > 0:
        canvas.alpha_composite(res.crop((sx0, sy0, sx0 + bw, sy0 + bh)), (dx0, dy0))

    arr = np.asarray(canvas).copy()
    if cap_outer_glow:
        base_a = np.asarray(base_cell.convert("RGBA"))[..., 3]
        core_mask = Image.fromarray(np.where(base_a > 235, 255, 0).astype(np.uint8), "L").filter(ImageFilter.MaxFilter(7))
        outside = np.asarray(core_mask) < 128
        arr[..., 3] = np.where(outside & (arr[..., 3] > 226), 226, arr[..., 3])

    edge = 4
    yy, xx = np.mgrid[0:ch, 0:cw]
    d_edge = np.minimum(np.minimum(xx, cw - 1 - xx), np.minimum(yy, ch - 1 - yy)).astype(np.float32)
    fade = np.clip(d_edge / float(edge), 0.0, 1.0)
    arr[..., 3] = np.round(arr[..., 3].astype(np.float32) * fade).astype(np.uint8)
    return clean_alpha(Image.fromarray(arr, "RGBA"))


def elongate_flipper(im: Image.Image, pivot_left: bool, target_w: int, target_h: int) -> Image.Image:
    """
    9-slice horizontal blade elongation: keeps the round copper gear pivot medallion 100% circular (1:1)
    while extending ONLY the tapered faceted candy-crystal blade to exact arcade flipper proportions (3.95:1)!
    """
    src = clean_alpha(im)
    if not pivot_left:
        src = src.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    hx0, hy0, hx1, hy1 = solid_bbox(src)
    sh = max(1, hy1 - hy0)
    sw = max(1, hx1 - hx0)
    # Round copper pivot cap sits cleanly within the first 0.88 * sh of solid width
    split_x = min(src.width - 4, hx0 + int(round(sh * 0.88)))
    left_part = src.crop((0, 0, split_x, src.height))
    right_part = src.crop((split_x, 0, src.width, src.height))

    sc_y = target_h / float(sh)
    out_h = max(1, int(round(src.height * sc_y)))
    left_w = max(1, int(round(left_part.width * sc_y)))
    solid_left_w = (split_x - hx0) * sc_y
    solid_right_src_w = max(1.0, float(hx1 - split_x))
    target_solid_right_w = max(8.0, float(target_w) - solid_left_w)
    sc_rx = target_solid_right_w / solid_right_src_w
    right_w = max(1, int(round(right_part.width * sc_rx)))

    out = Image.new("RGBA", (left_w + right_w, out_h), (0, 0, 0, 0))
    out.alpha_composite(left_part.resize((left_w, out_h), Image.Resampling.LANCZOS), (0, 0))
    out.alpha_composite(right_part.resize((right_w, out_h), Image.Resampling.LANCZOS), (left_w, 0))
    if not pivot_left:
        out = out.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    return clean_alpha(out)


def pack_sheet(cells: list, cols: int) -> Image.Image:
    cw, ch = cells[0].size
    rows = (len(cells) + cols - 1) // cols
    sheet = Image.new("RGBA", (cw * cols, ch * rows), (0, 0, 0, 0))
    for i, c in enumerate(cells):
        r, k = divmod(i, cols)
        sheet.paste(c, (k * cw, r * ch))
    return clean_alpha(sheet)


def slice_grid_bands(im: Image.Image, expected_rows: int, expected_cols: int, alpha_thresh: int = 24, force_uniform_cols: bool = False, force_uniform_rows: bool = False):
    im = clean_alpha(im)
    a = np.asarray(im)[..., 3]

    def bands(proj, min_len=10):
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

    if force_uniform_rows:
        step = im.height / expected_rows
        rb = [(int(round(i * step)), int(round((i + 1) * step))) for i in range(expected_rows)]
    else:
        rb = bands((a > alpha_thresh).sum(axis=1))
        if len(rb) != expected_rows:
            step = im.height / expected_rows
            rb = [(int(round(i * step)), int(round((i + 1) * step))) for i in range(expected_rows)]
    if force_uniform_cols:
        step = im.width / expected_cols
        cb = [(int(round(i * step)), int(round((i + 1) * step))) for i in range(expected_cols)]
    else:
        cb = bands((a > alpha_thresh).sum(axis=0))
        if len(cb) != expected_cols:
            step = im.width / expected_cols
            cb = [(int(round(i * step)), int(round((i + 1) * step))) for i in range(expected_cols)]

    grid = []
    for y0, y1 in rb:
        row = []
        for x0, x1 in cb:
            row.append(trim_alpha(im.crop((x0, y0, x1, y1))))
        grid.append(row)
    return grid


def tint_crystal(im: Image.Image, rgb, brightness: float = 1.0, alpha_scale: float = 1.0) -> Image.Image:
    arr = np.asarray(im.convert("RGBA")).astype(np.float32)
    r, g, b, a = arr[..., 0], arr[..., 1], arr[..., 2], arr[..., 3]
    lum = (0.299 * r + 0.587 * g + 0.114 * b) / 255.0
    warmth = np.clip((r - b) / 85.0, 0.0, 1.0)
    glass_mask = np.clip((lum - 0.28) / 0.34, 0.0, 1.0) * (1.0 - warmth * 0.85)
    tr, tg, tb = rgb
    nr = r * (1.0 - glass_mask) + (tr * np.clip(lum * 1.15 * brightness, 0.15, 1.35)) * glass_mask
    ng = g * (1.0 - glass_mask) + (tg * np.clip(lum * 1.15 * brightness, 0.15, 1.35)) * glass_mask
    nb = b * (1.0 - glass_mask) + (tb * np.clip(lum * 1.15 * brightness, 0.15, 1.35)) * glass_mask
    out = np.stack([np.clip(nr, 0, 255), np.clip(ng, 0, 255), np.clip(nb, 0, 255), np.clip(a * alpha_scale, 0, 255)], axis=-1)
    return Image.fromarray(out.astype(np.uint8), "RGBA")


def slice_connected_components(im: Image.Image, expected_count: int, alpha_thresh: int = 24) -> list[Image.Image]:
    """Segment sprites by true 2D connected components (ordered left-to-right), never clipping overlapping x-extents!"""
    im = clean_alpha(im)
    arr = np.asarray(im)
    mask = arr[..., 3] > alpha_thresh
    h, w = mask.shape
    # Downsample 2x for fast BFS connected components, then map component mask back to full-res crop!
    small = mask[::2, ::2]
    sh, sw = small.shape
    labels = np.zeros((sh, sw), dtype=np.int32)
    comps = []
    cur = 0
    for y in range(sh):
        for x in range(sw):
            if small[y, x] and labels[y, x] == 0:
                cur += 1
                stack = [(y, x)]
                labels[y, x] = cur
                cnt = 0; x0 = x1 = x; y0 = y1 = y
                while stack:
                    cy, cx = stack.pop()
                    cnt += 1
                    if cx < x0: x0 = cx
                    if cx > x1: x1 = cx
                    if cy < y0: y0 = cy
                    if cy > y1: y1 = cy
                    for ny, nx in ((cy - 1, cx), (cy + 1, cx), (cy, cx - 1), (cy, cx + 1)):
                        if 0 <= ny < sh and 0 <= nx < sw and small[ny, nx] and labels[ny, nx] == 0:
                            labels[ny, nx] = cur
                            stack.append((ny, nx))
                if cnt >= 200:
                    comps.append((cnt, cur, (x0 + x1) * 0.5, x0, y0, x1, y1))
    # Keep top `expected_count` components by pixel area, ordered left-to-right by x-center!
    comps.sort(key=lambda c: -c[0])
    chosen = sorted(comps[:expected_count], key=lambda c: c[2])
    out = []
    for _, cid, _, x0, y0, x1, y1 in chosen:
        # Dilate component mask slightly (2 px in small space) to retain smooth anti-aliased edge halo
        cm = Image.fromarray(np.where(labels == cid, 255, 0).astype(np.uint8), "L").filter(ImageFilter.MaxFilter(5))
        cm_full = np.asarray(cm.resize((w, h), Image.Resampling.NEAREST)) > 127
        sub_arr = arr.copy()
        sub_arr[~cm_full] = 0
        out.append(trim_alpha(Image.fromarray(sub_arr, "RGBA")))
    return out


def reinforce_dark_sockets(bg_im: Image.Image, lit_im: Image.Image):
    """Ensure all 77 layout.json lamps sit dead-center on crisp dark obsidian + beveled hammered-copper recessed sockets on BOTH unlit and lit decks (ZERO smudge patches!)."""
    bg_out = bg_im.convert("RGBA")
    lit_out = lit_im.convert("RGBA")
    mw, mh = bg_out.size
    sx, sy = mw / W, mh / H
    bg_g = np.asarray(bg_out.convert("L"), dtype=np.float32)
    lit_g = np.asarray(lit_out.convert("L"), dtype=np.float32)
    for lp in LAYOUT["lamps"]:
        cx, cy = lp["center"][0] * sx, lp["center"][1] * sy
        is_bar = (lp["shape"] == "bar_rect")
        ru = max(5.2, min(11.0, lp["size"] * 0.44))
        r = ru * sx
        sz_chk = int(math.ceil(r * 2.8))
        x0, y0 = max(0, int(cx - sz_chk // 2)), max(0, int(cy - sz_chk // 2))
        x1, y1 = min(mw, x0 + sz_chk), min(mh, y0 + sz_chk)
        yy, xx = np.mgrid[y0:y1, x0:x1]
        dd = np.hypot(xx - cx, yy - cy)
        in_m = dd < r * 0.68
        rim_m = (dd >= r * 0.96) & (dd <= r * 1.28)
        bg_sub = bg_g[y0:y1, x0:x1]
        lit_sub = lit_g[y0:y1, x0:x1]
        bg_in = float(bg_sub[in_m].mean()) if in_m.any() else 99.0
        bg_rim = float(bg_sub[rim_m].mean()) if rim_m.any() else 0.0
        lit_in = float(lit_sub[in_m].mean()) if in_m.any() else 99.0
        lit_rim = float(lit_sub[rim_m].mean()) if rim_m.any() else 0.0
        if is_bar:
            if bg_in > 38.0 or lit_in > 38.0:
                bw, bh = int(round(46 * sx)), int(round(18 * sy))
                ov = Image.new("RGBA", (bw + 16, bh + 16), (0, 0, 0, 0))
                dr = ImageDraw.Draw(ov, "RGBA")
                dr.rounded_rectangle([6, 6, bw + 10, bh + 10], radius=8, fill=(162, 102, 54, 242), outline=(64, 34, 18, 245), width=3)
                dr.rounded_rectangle([11, 11, bw + 5, bh + 5], radius=6, fill=(14, 7, 10, 252))
                ov = ov.filter(ImageFilter.GaussianBlur(radius=0.7))
                px, py = int(round(cx - ov.width / 2)), int(round(cy - ov.height / 2))
                bg_out.alpha_composite(ov, (px, py))
                lit_out.alpha_composite(ov, (px, py))
        else:
            need_bg = (bg_in > 52.0 or (bg_rim - bg_in) < 28.0)
            need_lit = (lit_in > 46.0 or (lit_rim - lit_in) < 34.0) or lp["id"] == "lamp_shot_gorge_bumpers_pip_2"
            if need_bg or need_lit:
                r_draw = max(5.8, ru) * sx
                sz = int(math.ceil(r_draw * 3.2))
                ov = Image.new("RGBA", (sz, sz), (0, 0, 0, 0))
                dr = ImageDraw.Draw(ov, "RGBA")
                c = sz / 2.0
                dr.ellipse([c - r_draw * 1.32, c - r_draw * 1.32, c + r_draw * 1.32, c + r_draw * 1.32], fill=(12, 6, 8, 175))
                dr.ellipse([c - r_draw * 1.18, c - r_draw * 1.18, c + r_draw * 1.18, c + r_draw * 1.18], fill=(192, 124, 68, 250), outline=(68, 36, 18, 245), width=max(2, int(r_draw * 0.14)))
                dr.arc([c - r_draw * 1.12, c - r_draw * 1.12, c + r_draw * 1.12, c + r_draw * 1.12], start=200, end=330, fill=(248, 198, 128, 235), width=max(2, int(r_draw * 0.12)))
                dr.ellipse([c - r_draw * 0.84, c - r_draw * 0.84, c + r_draw * 0.84, c + r_draw * 0.84], fill=(10, 5, 8, 255), outline=(56, 32, 22, 230), width=max(1, int(r_draw * 0.08)))
                ov = ov.filter(ImageFilter.GaussianBlur(radius=0.6))
                px, py = int(round(cx - c)), int(round(cy - c))
                # Always stamp identically onto BOTH unlit and lit so zero sockets ever morph during GI blending!
                bg_out.alpha_composite(ov, (px, py))
                lit_out.alpha_composite(ov, (px, py))
    # Keep the recessed interior of the rising anvil pit evenly dark in both unlit & lit (covered by hatch in play)
    acx, acy, ar = 323.5 * sx, 196.5 * sy, 31.0 * sx
    pit_ov = Image.new("RGBA", (int(math.ceil(ar * 2.4)), int(math.ceil(ar * 2.4))), (0, 0, 0, 0))
    pc = pit_ov.width / 2.0
    ImageDraw.Draw(pit_ov, "RGBA").ellipse([pc - ar, pc - ar, pc + ar, pc + ar], fill=(16, 7, 9, 245))
    pit_ov = pit_ov.filter(ImageFilter.GaussianBlur(radius=3.5))
    lit_out.alpha_composite(pit_ov, (int(round(acx - pc)), int(round(acy - pc))))
    return bg_out.convert("RGB"), lit_out.convert("RGB")


def build_backgrounds_and_gi(masters: Path):
    bg_m = Image.open(masters / "deck_unlit_v3b.jpg").convert("RGB")
    lit_m = Image.open(masters / "deck_lit_v3c.jpg").convert("RGB")
    assert bg_m.size == lit_m.size, (bg_m.size, lit_m.size)
    bg_m, lit_m = reinforce_dark_sockets(bg_m, lit_m)
    mw, mh = bg_m.size

    bg_arr = np.asarray(bg_m).astype(np.float32)
    lit_arr = np.asarray(lit_m).astype(np.float32)
    diff = np.maximum(0.0, lit_arr - bg_arr)
    lum_diff = 0.2126 * diff[..., 0] + 0.7152 * diff[..., 1] + 0.0722 * diff[..., 2]
    gi_base = np.clip(lum_diff * 2.4, 0.0, 225.0)
    ys, xs = np.mgrid[0:mh, 0:mw].astype(np.float32)
    nx, ny = xs / mw, ys / mh
    for cx, cy, rad, strength in [
        (202.0 / W, 222.0 / H, 0.20, 125.0),
        (323.5 / W, 196.5 / H, 0.18, 125.0),
        (444.0 / W, 266.0 / H, 0.22, 130.0),
        (628.0 / W, 154.0 / H, 0.18, 115.0),
        (384.0 / W, 650.0 / H, 0.22, 130.0),
        (134.0 / W, 720.0 / H, 0.16, 110.0),
        (546.0 / W, 718.0 / H, 0.16, 115.0),
    ]:
        d = np.hypot(nx - cx, (ny - cy) * (H / W))
        gi_base += strength * np.exp(-(d ** 2) / (2.0 * (rad * 0.65) ** 2))
    gi_img = Image.fromarray(np.clip(np.round(gi_base), 0, 255).astype(np.uint8), "L").filter(ImageFilter.GaussianBlur(radius=10))

    # 1440 x 1920 (2 px/u) and 2160 x 2880 (3 px/u)
    for suf, sz in [("", (W * 2, H * 2)), ("_hi", (W * 3, H * 3))]:
        save_stripped_png(bg_m.resize(sz, Image.Resampling.LANCZOS), EXPORT / f"background{suf}.png")
        save_stripped_png(lit_m.resize(sz, Image.Resampling.LANCZOS), EXPORT / f"background_lit{suf}.png")
        save_stripped_png(gi_img.resize(sz, Image.Resampling.LANCZOS), EXPORT / f"gi{suf}.png")
        print(f"Exported clean static background{suf}, background_lit{suf}, gi{suf} at {sz}")


def build_all_sheets(masters: Path):
    sheets = {}

    # 1. BRIGHT REFLECTIVE CHROME PINBALL (boost specular mirror-chrome gleam to >=155/255 like Abyss!)
    ball_u = (32, 32)
    ball_raw = fit_in_cell(Image.open(masters / "ball_bright_chrome.png"), ball_u[0] * PPU, ball_u[1] * PPU, pad_frac=0.156)
    barr = np.asarray(ball_raw).astype(np.float32)
    rgb_b = np.clip((barr[..., :3] / 255.0) ** 0.62 * 255.0 * 1.10, 0.0, 255.0)
    ball_bright = Image.fromarray(np.concatenate([rgb_b, barr[..., 3:4]], axis=-1).astype(np.uint8), "RGBA")
    save_stripped_png(ball_bright, EXPORT / "ball.png")
    sheets["ball"] = {
        "file": "ball.png", "layer": "ball_plane", "cellUnits": list(ball_u), "cellPixels": [ball_u[0] * PPU, ball_u[1] * PPU],
        "ballDiameterUnits": LAYOUT["units"]["ballDiameter"], "columns": 1, "anchor": "centre",
        "frameOrder": ["default"], "timing": {"mode": "static_physics_actor"}, "trigger": "always_active_per_ball",
    }

    # 2. FOUR ASYMMETRIC FLIPPERS (4x2 discrete rest + flash, 9-slice elongated to EXACT 114.5x29u collision proportions & solid-matched 1:1!)
    fl_grid = slice_grid_bands(Image.open(masters / "flippers_3d.png"), 4, 2)
    fl_u = (132, 38)
    fl_px = (fl_u[0] * PPU, fl_u[1] * PPU)
    target_bat_w, target_bat_h = int(round(114.5 * PPU)), int(round(29.0 * PPU))
    fl_cells = []
    for r in range(4):
        pivot_left = (r in (0, 3))
        src_rest = fl_grid[r][0].transpose(Image.Transpose.FLIP_LEFT_RIGHT) if r == 3 else fl_grid[r][0]
        src_flash = fl_grid[r][1].transpose(Image.Transpose.FLIP_LEFT_RIGHT) if r == 3 else fl_grid[r][1]
        el_rest = elongate_flipper(src_rest, pivot_left=pivot_left, target_w=target_bat_w, target_h=target_bat_h)
        el_flash = elongate_flipper(src_flash, pivot_left=pivot_left, target_w=target_bat_w, target_h=target_bat_h)
        rest_c = Image.new("RGBA", fl_px, (0, 0, 0, 0))
        rx0, ry0, rx1, ry1 = solid_bbox(el_rest)
        rcx, rcy = (rx0 + rx1) / 2.0, (ry0 + ry1) / 2.0
        ox, oy = int(round(fl_px[0] / 2.0 - rcx)), int(round(fl_px[1] / 2.0 - rcy))
        sx0, sy0 = max(0, -ox), max(0, -oy)
        dx0, dy0 = max(0, ox), max(0, oy)
        bw, bh = min(el_rest.width - sx0, fl_px[0] - dx0), min(el_rest.height - sy0, fl_px[1] - dy0)
        if bw > 0 and bh > 0:
            rest_c.alpha_composite(el_rest.crop((sx0, sy0, sx0 + bw, sy0 + bh)), (dx0, dy0))
        rest_c = clean_alpha(rest_c)
        flash_c = fit_solid_matched(el_flash, rest_c)
        fl_cells.extend([rest_c, flash_c])
    save_stripped_png(pack_sheet(fl_cells, cols=2), EXPORT / "flippers.png")
    sheets["flippers"] = {
        "file": "flippers.png", "layer": "ball_plane", "cellUnits": list(fl_u), "cellPixels": list(fl_px),
        "columns": 2, "anchor": "pivot",
        "pivotsNorm": {
            "main_left_rest": [0.176, 0.50], "main_left_flash": [0.176, 0.50],
            "main_right_rest": [0.824, 0.50], "main_right_flash": [0.824, 0.50],
            "upper_right_rest": [0.824, 0.50], "upper_right_flash": [0.824, 0.50],
            "caldera_right_rest": [0.176, 0.50], "caldera_right_flash": [0.176, 0.50],
        },
        "frameOrder": [
            "main_left_rest", "main_left_flash", "main_right_rest", "main_right_flash",
            "upper_right_rest", "upper_right_flash", "caldera_right_rest", "caldera_right_flash",
        ],
        "timing": {"flashDurationMs": 95, "rotationDrivenByPhysics": True},
        "trigger": "flip_left / flip_left_wing / flip_right / flip_mid_right input actuation and ball contact",
    }

    # 3. INSET LEFT BOILER-PISTON PLUNGER ASSEMBLY (unique thick 34u piston, 62u rod, 52u spring, 52u travel!)
    pl_grid = slice_grid_bands(Image.open(masters / "plunger_parts.png"), 1, 5)
    rod_u = (36, 68)
    save_stripped_png(fit_in_cell(pl_grid[0][0], rod_u[0] * PPU, rod_u[1] * PPU, pad_frac=0.04, align="top"), EXPORT / "plunger_rod.png")
    sheets["plunger_rod"] = {
        "file": "plunger_rod.png", "layer": "ball_plane", "cellUnits": list(rod_u), "cellPixels": [rod_u[0] * PPU, rod_u[1] * PPU],
        "columns": 1, "anchor": "top_centre", "slideAxis": [0.0, 1.0], "maxSlideUnits": 52.0,
        "frameOrder": ["rod"], "timing": {"mode": "continuous_translation"}, "trigger": "launch_pull_fraction (0.0 .. 1.0)",
    }
    spr_u = (36, 56)
    spr_px = (spr_u[0] * PPU, spr_u[1] * PPU)
    spr_cells = []
    for idx, hf in enumerate([0.92, 0.72, 0.52, 0.34]):
        src = pl_grid[0][1 + idx]
        th = max(16, int(round(spr_px[1] * hf)))
        tw = min(int(round(spr_px[0] * 0.88)), max(16, int(round(th * src.width / src.height))))
        if idx >= 2:
            tw = int(round(spr_px[0] * 0.82))
        c = Image.new("RGBA", spr_px, (0, 0, 0, 0))
        c.alpha_composite(src.resize((tw, th), Image.Resampling.LANCZOS), ((spr_px[0] - tw) // 2, spr_px[1] - th - 4))
        spr_cells.append(clean_alpha(c))
    save_stripped_png(pack_sheet(spr_cells, cols=4), EXPORT / "plunger_spring.png")
    sheets["plunger_spring"] = {
        "file": "plunger_spring.png", "layer": "ball_plane", "cellUnits": list(spr_u), "cellPixels": list(spr_px),
        "columns": 4, "anchor": "bottom_centre", "frameOrder": ["spring_rest", "spring_pull_1", "spring_pull_2", "spring_pull_3"],
        "timing": {"pullThresholds": [0.0, 0.33, 0.66, 0.90]}, "trigger": "launch_pull_fraction discrete spring compression step",
    }

    # 4. FOUR ROCK-CANDY POP BUMPERS (2x4 discrete idle + hit, solid-body matched 1:1!)
    bp_grid = slice_grid_bands(Image.open(masters / "bumper_candy.png"), 2, 4)
    bp_u = (62, 62)
    bp_px = (bp_u[0] * PPU, bp_u[1] * PPU)
    bp_idle = [fit_in_cell(bp_grid[0][c], *bp_px, pad_frac=0.05) for c in range(4)]
    bp_hit = [fit_solid_matched(bp_grid[1][c], bp_idle[c]) for c in range(4)]
    bp_cells = bp_idle + bp_hit
    save_stripped_png(pack_sheet(bp_cells, cols=4), EXPORT / "bumper_candy.png")
    sheets["bumper_candy"] = {
        "file": "bumper_candy.png", "layer": "ball_plane", "cellUnits": list(bp_u), "cellPixels": list(bp_px),
        "columns": 4, "anchor": "centre",
        "frameOrder": ["orange_idle", "pink_idle", "turquoise_idle", "lemon_idle", "orange_hit", "pink_hit", "turquoise_hit", "lemon_hit"],
        "timing": {"hitHoldMs": 110, "returnEasing": "instant"}, "trigger": "pop_bumper ball collision impulse",
    }

    # 5. ZERO TRIANGULAR SLINGSHOTS IN MOLTEN v2 (replaced by flip_left_wing + bumper_lower_kicker + drop_fud_f/u/d!)

    # 6. PEPPERMINT DISC SPINNER (1x6 discrete 3D rotation angles!)
    sp_grid = slice_grid_bands(Image.open(masters / "spinner_peppermint.png"), 1, 6)
    sp_u = (52, 52)
    sp_px = (sp_u[0] * PPU, sp_u[1] * PPU)
    save_stripped_png(pack_sheet([fit_in_cell(sp_grid[0][c], *sp_px, 0.06) for c in range(6)], cols=6), EXPORT / "spinner_peppermint.png")
    sheets["spinner_peppermint"] = {
        "file": "spinner_peppermint.png", "layer": "ball_plane", "cellUnits": list(sp_u), "cellPixels": list(sp_px),
        "columns": 6, "anchor": "centre", "frameOrder": ["rot_0", "rot_30", "rot_60", "rot_90", "rot_120", "rot_150"],
        "timing": {"mode": "angular_velocity_phase", "framesPerHalfRevolution": 6}, "trigger": "spinner_peppermint_gorge / right pass",
    }

    # 7. ROLLOVERS, M-E-L-T DROPS (solid-matched!) & UPRIGHT 22u STANDUPS (matching collision 1:1!)
    rt_grid = slice_grid_bands(Image.open(masters / "rollovers_and_targets.png"), 2, 3)
    ro_u, dt_u, st_u = (26, 26), (28, 16), (24, 26)
    save_stripped_png(pack_sheet([fit_in_cell(rt_grid[0][0], ro_u[0]*PPU, ro_u[1]*PPU, 0.08), fit_in_cell(rt_grid[0][1], ro_u[0]*PPU, ro_u[1]*PPU, 0.08)], cols=2), EXPORT / "rollovers.png")
    sheets["rollovers"] = {
        "file": "rollovers.png", "layer": "under_ball", "cellUnits": list(ro_u), "cellPixels": [ro_u[0]*PPU, ro_u[1]*PPU],
        "columns": 2, "anchor": "centre", "frameOrder": ["up", "pressed"], "timing": {"pressedHoldMs": 120}, "trigger": "rollover sensor",
    }
    dt_up = fit_in_cell(rt_grid[0][2], dt_u[0]*PPU, dt_u[1]*PPU, 0.05)
    dt_hit = fit_solid_matched(rt_grid[1][0], dt_up)
    dt_down = fit_in_cell(rt_grid[1][1], dt_u[0]*PPU, dt_u[1]*PPU, 0.05)
    save_stripped_png(pack_sheet([dt_up, dt_hit, dt_down], cols=3), EXPORT / "drop_targets.png")
    sheets["drop_targets"] = {
        "file": "drop_targets.png", "layer": "ball_plane", "cellUnits": list(dt_u), "cellPixels": [dt_u[0]*PPU, dt_u[1]*PPU],
        "columns": 3, "anchor": "centre", "frameOrder": ["melt_up", "melt_hit", "melt_down"], "timing": {"hitFlashMs": 75}, "trigger": "drop_fud_f/u/d impact",
    }
    # Rotate standup upright (bracket on left against wall, crystal face facing right) so drawn height = 22.0u matching collision 1:1!
    st_upright = rt_grid[1][2].transpose(Image.Transpose.ROTATE_90)
    st_lit = fit_in_cell(st_upright, st_u[0]*PPU, st_u[1]*PPU, 0.075)
    save_stripped_png(pack_sheet([ImageEnhance.Brightness(st_lit).enhance(0.65), st_lit, ImageEnhance.Brightness(st_lit).enhance(1.42)], cols=3), EXPORT / "standup_targets.png")
    sheets["standup_targets"] = {
        "file": "standup_targets.png", "layer": "ball_plane", "cellUnits": list(st_u), "cellPixels": [st_u[0]*PPU, st_u[1]*PPU],
        "columns": 3, "anchor": "centre", "frameOrder": ["off", "lit", "hit_flash"], "timing": {"hitFlashMs": 100}, "trigger": "B-A-K-E / caldera / guard standup hit",
    }

    # 8. CAPTIVE SUGAR CUBE & GATES/MECHS (with TRUE flush post_down & calm flame-free kickback_rest!)
    mc_grid = slice_grid_bands(Image.open(masters / "mechs_and_cube.png"), 2, 3)
    mr_grid = slice_grid_bands(Image.open(masters / "mech_rest_v2.png"), 1, 2, force_uniform_cols=True)
    cp_u, gm_u = (32, 32), (48, 48)
    save_stripped_png(pack_sheet([fit_in_cell(mc_grid[0][0], cp_u[0]*PPU, cp_u[1]*PPU, 0.06), fit_in_cell(mc_grid[0][1], cp_u[0]*PPU, cp_u[1]*PPU, 0.06)], cols=2), EXPORT / "captive_sugar_cube.png")
    sheets["captive_sugar_cube"] = {
        "file": "captive_sugar_cube.png", "layer": "ball_plane", "cellUnits": list(cp_u), "cellPixels": [cp_u[0]*PPU, cp_u[1]*PPU],
        "columns": 2, "anchor": "centre", "frameOrder": ["idle", "hit_flare"], "timing": {"flareMs": 140}, "trigger": "captive_sugar_cube newton hit",
    }
    post_down = fit_in_cell(mr_grid[0][0], gm_u[0]*PPU, gm_u[1]*PPU, 0.14)
    post_up = fit_in_cell(mc_grid[1][1], gm_u[0]*PPU, gm_u[1]*PPU, 0.14)
    # Match kickback_rest and kickback_fire to the SAME hammered-copper mortar housing (zero perspective jump or shrink!)
    kb_src_fire = trim_alpha(mc_grid[1][2])
    # Extract the calm hammered-copper cannon body below the flame muzzle (bottom ~67% of kb_src_fire)
    rim_y = int(round(kb_src_fire.height * 0.34))
    kb_barrel = kb_src_fire.crop((0, rim_y, kb_src_fire.width, kb_src_fire.height))
    kb_rest = fit_in_cell(kb_barrel, gm_u[0]*PPU, gm_u[1]*PPU, 0.16, align="bottom")
    # Scale kb_src_fire by the EXACT same barrel factor and paste bottom-aligned so cannon body stays 100% locked while flame blazes upward!
    rx0, ry0, rx1, ry1 = solid_bbox(kb_rest)
    rw_kb, rh_kb = max(1, rx1 - rx0), max(1, ry1 - ry0)
    sc_kb = rw_kb / float(kb_barrel.width)
    fw_kb, fh_kb = max(1, int(round(kb_src_fire.width * sc_kb))), max(1, int(round(kb_src_fire.height * sc_kb)))
    kb_f_res = kb_src_fire.resize((fw_kb, fh_kb), Image.Resampling.LANCZOS)
    kb_fire = Image.new("RGBA", (gm_u[0]*PPU, gm_u[1]*PPU), (0, 0, 0, 0))
    ox_kb = (gm_u[0]*PPU - fw_kb) // 2
    oy_kb = ry1 - fh_kb
    sx0_k, sy0_k = max(0, -ox_kb), max(0, -oy_kb)
    dx0_k, dy0_k = max(0, ox_kb), max(0, oy_kb)
    bw_k, bh_k = min(fw_kb - sx0_k, gm_u[0]*PPU - dx0_k), min(fh_kb - sy0_k, gm_u[1]*PPU - dy0_k)
    if bw_k > 0 and bh_k > 0:
        kb_fire.alpha_composite(kb_f_res.crop((sx0_k, sy0_k, sx0_k + bw_k, sy0_k + bh_k)), (dx0_k, dy0_k))
    # Keep blazing flame vibrant & luminous (alpha <= 226 above barrel rim) so solid cannon housing stays 100% locked!
    kba = np.asarray(kb_fire).copy()
    kba[:max(0, ry0 - 3), :, 3] = np.minimum(kba[:max(0, ry0 - 3), :, 3], 226)
    yy_k, xx_k = np.mgrid[0:gm_u[1]*PPU, 0:gm_u[0]*PPU]
    de_k = np.minimum(np.minimum(xx_k, gm_u[0]*PPU - 1 - xx_k), np.minimum(yy_k, gm_u[1]*PPU - 1 - yy_k)).astype(np.float32)
    kba[..., 3] = np.round(kba[..., 3].astype(np.float32) * np.clip(de_k / 4.0, 0.0, 1.0)).astype(np.uint8)
    kb_fire = clean_alpha(Image.fromarray(kba, "RGBA"))
    save_stripped_png(pack_sheet([fit_in_cell(mc_grid[0][2], gm_u[0]*PPU, gm_u[1]*PPU, 0.06), fit_in_cell(mc_grid[1][0], gm_u[0]*PPU, gm_u[1]*PPU, 0.06), post_down, post_up, kb_rest, kb_fire], cols=6), EXPORT / "gates_and_mechs.png")
    sheets["gates_and_mechs"] = {
        "file": "gates_and_mechs.png", "layer": "ball_plane", "cellUnits": list(gm_u), "cellPixels": [gm_u[0]*PPU, gm_u[1]*PPU],
        "columns": 6, "anchor": "centre", "pivotsNorm": {"diverter_blade": [0.16, 0.50], "one_way_gate": [0.50, 0.20]},
        "frameOrder": ["diverter_blade", "one_way_gate", "post_down", "post_up", "kickback_rest", "kickback_fire"],
        "timing": {"diverterSweepMs": 120, "postToggleMs": 150, "kickbackFireMs": 110}, "trigger": "lava diverter, plunger gate, save post, kickback",
    }

    # 9. ARTICULATED 3-LAYER BREAK-APART KING CARAMEL GOLEM (True connected-components slice: complete fists, ZERO stray rock!)
    gl_parts = slice_connected_components(Image.open(masters / "toy_sugar_golem_parts.png"), 3)
    for idx, (sname, u_sz, layer, trig) in enumerate([
        ("toy_sugar_golem_core", (112, 112), "under_ball", "exposed magma core when radial armor plates shatter"),
        ("toy_sugar_golem_armor", (128, 128), "over_ball", "faceted rock-candy King Caramel torso & both complete fists"),
        ("toy_sugar_golem_crown", (82, 62), "over_ball", "hinged gold crown tilting 0 -> -28 deg on bash"),
    ]):
        save_stripped_png(fit_in_cell(gl_parts[idx], u_sz[0]*PPU, u_sz[1]*PPU, 0.04), EXPORT / f"{sname}.png")
        sheets[sname] = {
            "file": f"{sname}.png", "layer": layer, "cellUnits": list(u_sz), "cellPixels": [u_sz[0]*PPU, u_sz[1]*PPU],
            "columns": 1, "anchor": "centre", "frameOrder": ["default"], "timing": {"mode": "articulated_layer"}, "trigger": trig,
        }

    # 10. BUBBLING COPPER CAULDRON + ROTATING PEPPERMINT GEAR
    cg_grid = slice_grid_bands(Image.open(masters / "toy_cauldron_and_gear.png"), 1, 2)
    save_stripped_png(fit_in_cell(cg_grid[0][0], 116*PPU, 108*PPU, 0.04), EXPORT / "toy_cauldron.png")
    sheets["toy_cauldron"] = {
        "file": "toy_cauldron.png", "layer": "over_ball", "cellUnits": [116, 108], "cellPixels": [116*PPU, 108*PPU],
        "columns": 1, "anchor": "centre", "frameOrder": ["default"], "timing": {"pulseHz": 1.2}, "trigger": "hole_cauldron_pour batch pour & royal blend",
    }
    save_stripped_png(fit_in_cell(cg_grid[0][1], 112*PPU, 112*PPU, 0.04), EXPORT / "toy_peppermint_gear.png")
    sheets["toy_peppermint_gear"] = {
        "file": "toy_peppermint_gear.png", "layer": "under_ball", "cellUnits": [112, 112], "cellPixels": [112*PPU, 112*PPU],
        "columns": 1, "anchor": "pivot", "pivotNorm": [0.50, 0.50], "frameOrder": ["gear_wheel"],
        "timing": {"idleRpm": 8.0, "multiballRpm": 34.0, "continuousRotation": True}, "trigger": "continuous_spin",
    }

    # 11. RISING UNDER-TABLE VOLCANIC SUGAR ANVIL (1x6 discrete frames incl. transparent `anvil_hidden` for pure frame-by-frame rise!)
    an_grid = slice_grid_bands(Image.open(masters / "toy_rising_anvil.png"), 1, 5)
    an_u = (84, 84)
    an_hidden = Image.new("RGBA", (an_u[0]*PPU, an_u[1]*PPU), (0, 0, 0, 0))
    an_idle = fit_in_cell(an_grid[0][3], an_u[0]*PPU, an_u[1]*PPU, 0.04)
    an_hit = fit_solid_matched(an_grid[0][4], an_idle)
    save_stripped_png(pack_sheet([fit_in_cell(an_grid[0][c], an_u[0]*PPU, an_u[1]*PPU, 0.04) for c in range(3)] + [an_idle, an_hit, an_hidden], cols=6), EXPORT / "toy_rising_anvil.png")
    sheets["toy_rising_anvil"] = {
        "file": "toy_rising_anvil.png", "layer": "ball_plane", "cellUnits": list(an_u), "cellPixels": [an_u[0]*PPU, an_u[1]*PPU],
        "columns": 6, "anchor": "centre", "frameOrder": ["hatch_closed", "hatch_open_lava", "anvil_emerging", "anvil_up_idle", "anvil_up_hit", "anvil_hidden"],
        "timing": {"secondsPerFrame": 0.12, "hitHoldMs": 130}, "trigger": "rising_lava_anvil batch pour / score milestones / 4 forge strikes",
    }

    # 12. ANIMATED FORGE IMPS & GINGERBREAD GUARD (2x2!)
    ch_grid = slice_grid_bands(Image.open(masters / "chars_foundry.png"), 2, 2)
    for r, (sname, u_sz) in enumerate([("char_forge_imps", (124, 110)), ("char_gingerbread_guard", (116, 110))]):
        save_stripped_png(pack_sheet([fit_in_cell(ch_grid[r][0], u_sz[0]*PPU, u_sz[1]*PPU, 0.05), fit_in_cell(ch_grid[r][1], u_sz[0]*PPU, u_sz[1]*PPU, 0.05)], cols=2), EXPORT / f"{sname}.png")
        sheets[sname] = {
            "file": f"{sname}.png", "layer": "under_ball", "cellUnits": list(u_sz), "cellPixels": [u_sz[0]*PPU, u_sz[1]*PPU],
            "columns": 2, "anchor": "centre", "frameOrder": ["idle", "cheer"], "timing": {"cheerDurationMs": 1400}, "trigger": "combos, B-A-K-E, guard hits, multiball",
        }

    # 13. THREE LAYOUT-LOCKED OVERHEAD RAMPS & CROSS WIREFORM (`over_ball`, zero lamp/bumper/target occlusion!)
    ramp_pads = {
        "ramp_licorice_spiral": (26.0, 26.0, 26.0, 16.0),
        "ramp_cauldron_jump": (44.0, -2.0, 0.0, 26.0),
    }
    for rm in LAYOUT["ramps"]:
        rid = rm["id"]
        pts = rm["path"]
        pad = rm["width"] * 0.72 + 12.0
        pl, pt, pr, pb = ramp_pads.get(rid, (pad, pad, pad, pad))
        xs, ys = [p[0] for p in pts], [p[1] for p in pts]
        x0, y0 = math.floor(min(xs) - pl), math.floor(min(ys) - pt)
        x1, y1 = math.ceil(max(xs) + pr), math.ceil(max(ys) + pb)
        uw, uh = int(x1 - x0), int(y1 - y0)
        src = trim_alpha(Image.open(masters / f"{rid}.png"))
        save_stripped_png(clean_alpha(src.resize((uw * PPU, uh * PPU), Image.Resampling.LANCZOS)), EXPORT / f"{rid}.png")
        sheets[rid] = {
            "file": f"{rid}.png", "layer": "over_ball", "cellUnits": [uw, uh], "cellPixels": [uw * PPU, uh * PPU],
            "columns": 1, "anchor": [x0, y0], "frameOrder": ["default"],
            "timing": {"mode": "static_overhead_track"}, "trigger": "always_visible_over_playfield_balls",
        }

    # 14. EIGHT FACETED INSERTS & FLASHERS/VFX
    ins_grid = slice_grid_bands(Image.open(masters / "inserts_molten.png"), 2, 4)
    ins_names = ["arrow", "diamond", "starburst", "bar_rect", "chevron", "hex", "crown", "pip"]
    ins_u = (36, 36)
    save_stripped_png(pack_sheet([fit_in_cell(ins_grid[r][c], ins_u[0]*PPU, ins_u[1]*PPU, 0.06) for r in range(2) for c in range(4)], cols=8), EXPORT / "inserts.png")
    sheets["inserts"] = {
        "file": "inserts.png", "layer": "under_ball", "cellUnits": list(ins_u), "cellPixels": [ins_u[0]*PPU, ins_u[1]*PPU],
        "columns": 8, "anchor": "centre", "frameOrder": ins_names, "timing": {"pulseHzMax": 2.4, "rgbTintable": True}, "trigger": "per-lamp ruleset state",
    }

    fx_grid = slice_grid_bands(Image.open(masters / "fx_and_flashers.png"), 2, 4)
    fx_u = (56, 56)
    fl_off = fit_in_cell(fx_grid[0][0], fx_u[0]*PPU, fx_u[1]*PPU, 0.05)
    fl_lit = fit_solid_matched(fx_grid[0][1], fl_off)
    fx_cells = [fl_off, fl_lit] + [fit_in_cell(fx_grid[r][c], fx_u[0]*PPU, fx_u[1]*PPU, 0.05) for r in range(2) for c in range(4) if not (r == 0 and c in (0, 1))]
    save_stripped_png(pack_sheet(fx_cells, cols=4), EXPORT / "flashers_and_fx.png")
    sheets["flashers_and_fx"] = {
        "file": "flashers_and_fx.png", "layer": "fx_over_all", "cellUnits": list(fx_u), "cellPixels": [fx_u[0]*PPU, fx_u[1]*PPU],
        "columns": 4, "anchor": "centre", "frameOrder": ["flasher_off", "flasher_lit", "fx_spark_1", "fx_spark_2", "fx_spark_3", "fx_eruption_ring", "fx_ripple", "fx_comet_trail"],
        "timing": {"sparkFps": 24, "flasherBurstMs": 120}, "trigger": "impacts, flasher shows, jackpots, eruptions",
    }

    sheets_doc = {"schemaVersion": "2.0", "tableId": "molten_sugar_kingdom", "units": LAYOUT["units"], "pixelsPerUnit": PPU, "sheets": sheets}
    (EXPORT / "sheets.json").write_text(json.dumps(sheets_doc, indent=2) + "\n", encoding="utf-8")
    print(f"Exported {len(sheets)} complete animated/articulated Molten Sugar Kingdom sheets + export/sheets.json")
    return sheets_doc


def stamp_marquee_glyphs(im: Image.Image, lines: list[tuple[str, int, tuple[int, int, int], tuple[int, int, int, int]]], cx: int, cy: int, max_w: int, line_gap: int = 12) -> Image.Image:
    """Render sculpted arcade/score glyph atlas lettering cleanly inside an ornate marquee plaque."""
    iface_exp = HERE.parent.parent / "interface" / "export"
    meta_path = iface_exp / "glyphs_metrics.json"
    if not meta_path.exists():
        return im
    meta = json.loads(meta_path.read_text(encoding="utf-8"))["fonts"]
    fm = meta["arcade_cyan"]
    atlas = Image.open(iface_exp / fm["file"]).convert("RGBA")
    lh, sp_adv = fm["lineHeight"], fm["spaceAdvance"]
    gmap = {ch: (atlas.crop((g["x"], g["y"], g["x"] + g["w"], g["y"] + g["h"])), g["yOffset"], g["advance"]) for ch, g in fm["glyphs"].items()}

    rendered = []
    for text, target_h, tint_rgb, glow_rgba in lines:
        tw, items = 0, []
        for ch in text.upper():
            if ch == " ":
                items.append((None, 0, sp_adv)); tw += sp_adv
            elif ch in gmap:
                rg, yo, adv = gmap[ch]; items.append((rg, yo, adv)); tw += adv + 2
        if tw <= 0:
            continue
        raw = Image.new("RGBA", (tw + 16, lh + 16), (0, 0, 0, 0))
        x = 8
        for rg, yo, adv in items:
            if rg is not None:
                raw.alpha_composite(rg, (x, 8 + yo)); x += adv + 2
            else:
                x += adv
        arr = np.asarray(raw).astype(np.float32)
        r, g, b, a = arr[..., 0], arr[..., 1], arr[..., 2], arr[..., 3]
        lum = 0.299 * r + 0.587 * g + 0.114 * b
        wh = np.clip((lum - 190.0) / 65.0, 0.0, 1.0)
        tr, tg, tb = tint_rgb
        tinted = Image.fromarray(np.stack([
            np.clip(lum * (tr / 215.0) * (1 - wh * 0.65) + r * wh * 0.65, 0, 255),
            np.clip(lum * (tg / 215.0) * (1 - wh * 0.65) + g * wh * 0.65, 0, 255),
            np.clip(lum * (tb / 215.0) * (1 - wh * 0.65) + b * wh * 0.65, 0, 255),
            a,
        ], axis=-1).astype(np.uint8), "RGBA")
        sc = min(target_h / lh, max_w / max(1, tinted.width))
        nw, nh = max(1, int(round(tinted.width * sc))), max(1, int(round(tinted.height * sc)))
        res = tinted.resize((nw, nh), Image.Resampling.LANCZOS)
        pad = max(10, target_h // 4)
        layer = Image.new("RGBA", (nw + pad * 2, nh + pad * 2), (0, 0, 0, 0))
        am = res.split()[3]
        sa = Image.new("L", layer.size, 0); sa.paste(am, (pad + 3, pad + max(3, target_h // 14)))
        sh = Image.new("RGBA", layer.size, (18, 5, 4, 240)); sh.putalpha(sa)
        layer.alpha_composite(sh.filter(ImageFilter.GaussianBlur(radius=max(3, target_h // 14))))
        ga = Image.new("L", layer.size, 0); ga.paste(am, (pad, pad))
        gl = Image.new("RGBA", layer.size, glow_rgba)
        gl.putalpha(Image.fromarray(np.clip(np.asarray(ga, np.float32) * (glow_rgba[3] / 255.0), 0, 255).astype(np.uint8), "L"))
        layer.alpha_composite(gl.filter(ImageFilter.GaussianBlur(radius=max(5, target_h // 8))))
        layer.alpha_composite(res, (pad, pad))
        rendered.append((layer, nh))

    if not rendered:
        return im
    out = im.convert("RGBA")
    total_h = sum(nh for _, nh in rendered) + line_gap * (len(rendered) - 1)
    y_cur = cy - total_h // 2
    for layer, nh in rendered:
        out.alpha_composite(layer, (int(round(cx - layer.width / 2)), int(round(y_cur + nh / 2 - layer.height / 2))))
        y_cur += nh + line_gap
    return out.convert("RGB")


def build_surrounds(masters: Path):
    for src_name, dst_name, sz in [
        ("surround_iphone.jpg", "surround_iphone.png", (1320, 2868)),
        ("surround_ipad_v2.jpg", "surround_ipad.png", (2064, 2752)),
        ("surround_ipad_land.jpg", "surround_ipad_landscape.png", (2752, 2064)),
        ("surround_mac.jpg", "surround_mac.png", (2880, 1800)),
        ("backglass_master_v2.jpg", "backglass.png", (1600, 1200)),
        ("title_master.jpg", "title.png", (1600, 900)),
    ]:
        src = masters / src_name
        if not src.exists():
            src = masters / src_name.replace("_v2", "")
        if src.exists():
            im = center_crop_resize(Image.open(src).convert("RGB"), *sz)
            if dst_name == "backglass.png":
                im = stamp_marquee_glyphs(
                    im,
                    [("MOLTEN SUGAR", 58, (255, 224, 96), (255, 95, 18, 220)), ("KINGDOM", 58, (115, 255, 240), (255, 40, 150, 210))],
                    cx=800, cy=188, max_w=460, line_gap=8,
                )
            elif dst_name == "title.png":
                im = stamp_marquee_glyphs(
                    im,
                    [("MOLTEN SUGAR", 122, (255, 224, 88), (255, 100, 20, 225)), ("KINGDOM", 118, (110, 255, 240), (255, 35, 150, 220))],
                    cx=800, cy=515, max_w=780, line_gap=20,
                )
            save_stripped_png(im, EXPORT / dst_name)
    print("Exported all Molten Sugar Kingdom surrounds, titled backglass, and titled title")


def composite_engine_accurate(mode: str, rising_up: bool, sheets_doc: dict) -> Image.Image:
    full = (mode == "full_show")
    S = 2  # 1440 x 1920
    if full:
        canvas = Image.open(EXPORT / "background_lit.png").convert("RGBA")
    else:
        u_im = Image.open(EXPORT / "background.png").convert("RGB")
        l_im = Image.open(EXPORT / "background_lit.png").convert("RGB")
        canvas = Image.blend(u_im, l_im, 0.45).convert("RGBA")
    cache = {}

    def get_frame(sheet_name: str, frame_name_or_idx):
        sh = sheets_doc["sheets"][sheet_name]
        if sheet_name not in cache:
            cache[sheet_name] = Image.open(EXPORT / sh["file"]).convert("RGBA")
        im = cache[sheet_name]
        idx = sh["frameOrder"].index(frame_name_or_idx) if isinstance(frame_name_or_idx, str) else int(frame_name_or_idx)
        cw, ch = sh["cellPixels"]
        r, c = divmod(idx, sh["columns"])
        return im.crop((c * cw, r * ch, (c + 1) * cw, (r + 1) * ch)), sh

    def place_centered(sheet_name: str, frame, cx_u: float, cy_u: float, angle_deg: float = 0.0, scale: float = 1.0, tint_rgb=None, alpha_mul: float = 1.0, is_lit_lamp: bool = True):
        cell, sh = get_frame(sheet_name, frame)
        tw = max(1, int(round(sh["cellUnits"][0] * S * scale)))
        th = max(1, int(round(sh["cellUnits"][1] * S * scale)))
        cell = cell.resize((tw, th), Image.Resampling.LANCZOS)
        if tint_rgb is not None:
            cell = tint_crystal(cell, tint_rgb, brightness=1.28 if is_lit_lamp else 0.48, alpha_scale=alpha_mul)
        elif alpha_mul < 0.999:
            arr = np.asarray(cell).copy()
            arr[..., 3] = np.clip(arr[..., 3].astype(np.float32) * alpha_mul, 0, 255).astype(np.uint8)
            cell = Image.fromarray(arr, "RGBA")
        if angle_deg != 0.0:
            cell = cell.rotate(-angle_deg, resample=Image.Resampling.BICUBIC, expand=True)
        canvas.alpha_composite(cell, (int(round(cx_u * S - cell.width / 2)), int(round(cy_u * S - cell.height / 2))))

    def place_pivoted(sheet_name: str, frame, pivot_u, pivot_norm, angle_deg: float, scale: float = 1.0):
        cell, sh = get_frame(sheet_name, frame)
        tw = max(1, int(round(sh["cellUnits"][0] * S * scale)))
        th = max(1, int(round(sh["cellUnits"][1] * S * scale)))
        cell = cell.resize((tw, th), Image.Resampling.LANCZOS)
        pad = max(tw, th) + 8
        holder = Image.new("RGBA", (pad * 2, pad * 2), (0, 0, 0, 0))
        holder.alpha_composite(cell, (pad - int(round(tw * pivot_norm[0])), pad - int(round(th * pivot_norm[1]))))
        rot = holder.rotate(-angle_deg, resample=Image.Resampling.BICUBIC, expand=False)
        canvas.alpha_composite(rot, (int(round(pivot_u[0] * S - pad)), int(round(pivot_u[1] * S - pad))))

    def place_ball(bx_u: float, by_u: float, shadow_offset=(4, 6)):
        ball_cell, sh = get_frame("ball", "default")
        bw, bh = int(round(sh["cellUnits"][0] * S)), int(round(sh["cellUnits"][1] * S))
        ball_r = ball_cell.resize((bw, bh), Image.Resampling.LANCZOS)
        sh_im = Image.new("RGBA", (bw + 16, bh + 16), (0, 0, 0, 0))
        ImageDraw.Draw(sh_im, "RGBA").ellipse([12, 12, bw + 2, bh + 2], fill=(6, 2, 4, 185))
        canvas.alpha_composite(sh_im.filter(ImageFilter.GaussianBlur(radius=5)), (int(round(bx_u * S - sh_im.width / 2 + shadow_offset[0])), int(round(by_u * S - sh_im.height / 2 + shadow_offset[1]))))
        canvas.alpha_composite(ball_r, (int(round(bx_u * S - bw / 2)), int(round(by_u * S - bh / 2))))

    mid_lit = {
        "lamp_shot_licorice_ramp_arrow", "lamp_shot_licorice_ramp_pip_1",
        "lamp_shot_cauldron_jump_arrow", "lamp_shot_golem_core_arrow",
        "lamp_batch_caramel_glaze", "lamp_batch_magma_brittle", "lamp_overboil_2x", "lamp_thermo_1", "lamp_thermo_2",
        "lamp_roll_hot_h", "lamp_roll_hot_o", "lamp_target_bake_b", "lamp_target_bake_a",
        "lamp_kickback_ready", "lamp_shoot_again", "lamp_mult_2x", "lamp_mult_4x", "lamp_mid_right_lit",
    }
    if rising_up:
        mid_lit |= {"lamp_anvil_strike_1", "lamp_anvil_strike_2", "lamp_anvil_strike_3", "lamp_anvil_strike_4"}

    # LAYER 1: under_ball
    golem, cauld, gear, imps, guard = LAYOUT["toys"]
    gp = gear["layers"]["gear"]["placement"]
    place_pivoted("toy_peppermint_gear", "gear_wheel", [gear["center"][0] + gp["offset"][0], gear["center"][1] + gp["offset"][1]], [0.5, 0.5], gp["angle"] + (24.0 if full else 10.0), scale=gp["scale"])
    gcp = golem["layers"]["magma_core"]["placement"]
    place_centered("toy_sugar_golem_core", "default", golem["center"][0] + gcp["offset"][0], golem["center"][1] + gcp["offset"][1], angle_deg=gcp["angle"], scale=gcp["scale"])
    for ch_obj in (imps, guard):
        p = ch_obj["placement"]
        place_centered(ch_obj["sheet"], "cheer" if (full or rising_up) else "idle", ch_obj["center"][0] + p["offset"][0], ch_obj["center"][1] + p["offset"][1], angle_deg=p["angle"], scale=p["scale"])
    for ro in LAYOUT["rollovers"]:
        rp = ro["placement"]
        pressed = (full and ro["group"] == "hot") or (not full and ro["id"] == "roll_hot_h")
        place_centered("rollovers", "pressed" if pressed else "up", ro["center"][0] + rp["offset"][0], ro["center"][1] + rp["offset"][1], angle_deg=rp["angle"], scale=rp["scale"])
    rgb_map = {"orange": (255, 112, 18), "pink": (255, 34, 152), "lemon": (255, 224, 38), "turquoise": (0, 245, 225)}
    for lp in LAYOUT["lamps"]:
        is_on = full or (lp["id"] in mid_lit)
        place_centered("inserts", lp["shape"], lp["center"][0], lp["center"][1], angle_deg=lp["angleDeg"],
                       scale=lp["size"] / 34.0, tint_rgb=rgb_map.get(lp["color"], (255, 140, 25)),
                       alpha_mul=0.96 if is_on else 0.44, is_lit_lamp=is_on)
    # Rising Volcanic Sugar Anvil Flush Hatch (`under_ball`)
    an = LAYOUT["risingObstacles"][0]
    an_c = an["opening"]["center"]
    an_hp = an["layers"]["hatch"]["placement"]["up" if rising_up else "down"]
    place_centered("toy_rising_anvil", "hatch_open_lava" if rising_up else "hatch_closed", an_c[0] + an_hp["offset"][0], an_c[1] + an_hp["offset"][1], angle_deg=an_hp["angle"], scale=an_hp["scale"])

    # LAYER 2: ball_plane
    for dt in LAYOUT["dropTargets"]:
        dp = dt["placement"]
        mx, my = (dt["a"][0] + dt["b"][0]) * 0.5 + dp["offset"][0], (dt["a"][1] + dt["b"][1]) * 0.5 + dp["offset"][1]
        place_centered("drop_targets", "melt_down" if (full or dt["letter"] == "F") else "melt_up", mx, my, angle_deg=dp["angle"], scale=dp["scale"])
    for st in LAYOUT["standupTargets"]:
        sp = st["placement"]
        st_on = full or st["id"] in ("target_bake_b", "target_bake_a")
        place_centered("standup_targets", "lit" if st_on else "off", st["center"][0] + sp["offset"][0], st["center"][1] + sp["offset"][1], angle_deg=sp["angle"], scale=sp["scale"])
    cp = LAYOUT["captivePrism"]
    cpp = cp["placement"]
    place_centered("captive_sugar_cube", "hit_flare" if full else "idle", cp["home"][0] + cpp["offset"][0], cp["home"][1] + cpp["offset"][1], angle_deg=cpp["angle"], scale=cpp["scale"])
    for gm in LAYOUT["gatesAndMechs"]:
        gp = gm["placement"]
        if gm["id"] == "diverter_lava_gate":
            place_pivoted("gates_and_mechs", "diverter_blade", [gm["pivot"][0] + gp["offset"][0], gm["pivot"][1] + gp["offset"][1]], [0.16, 0.50], gp["open"] if full else gp["closed"], scale=gp["scale"])
        elif gm["id"] == "gate_plunger_left":
            place_pivoted("gates_and_mechs", "one_way_gate", [gm["pivot"][0] + gp["offset"][0], gm["pivot"][1] + gp["offset"][1]], [0.50, 0.20], gp["angle"], scale=gp["scale"])
        elif gm["id"] == "post_magma_save":
            place_centered("gates_and_mechs", "post_up" if (full or rising_up) else "post_down", gm["center"][0] + gp["offset"][0], gm["center"][1] + gp["offset"][1], angle_deg=gp["angle"], scale=gp["scale"])
        elif gm["id"] == "kickback_caramel_left":
            place_centered("gates_and_mechs", "kickback_fire" if full else "kickback_rest", gm["center"][0] + gp["offset"][0], gm["center"][1] + gp["offset"][1], angle_deg=gp["angle"], scale=gp["scale"])

    # Inset Elevated Left Boiler-Piston Plunger
    pl = LAYOUT["plunger"]
    plp = pl["placement"]
    pull_px = int(round((18.0 if full else 0.0) * S))
    spr_cell, spr_sh = get_frame(pl["springSheet"], "spring_pull_2" if full else "spring_rest")
    spr_r = spr_cell.resize((int(spr_sh["cellUnits"][0] * S * plp["scale"]), int(spr_sh["cellUnits"][1] * S * plp["scale"])), Image.Resampling.LANCZOS)
    canvas.alpha_composite(spr_r, (int(round((pl["laneCenterX"] + plp["offset"][0]) * S - spr_r.width / 2)), int(round((pl["restTopY"] + 50 + plp["offset"][1]) * S))))
    rod_cell, rod_sh = get_frame(pl["rodSheet"], "rod")
    rod_r = rod_cell.resize((int(rod_sh["cellUnits"][0] * S * plp["scale"]), int(rod_sh["cellUnits"][1] * S * plp["scale"])), Image.Resampling.LANCZOS)
    canvas.alpha_composite(rod_r, (int(round((pl["laneCenterX"] + plp["offset"][0]) * S - rod_r.width / 2)), int(round((pl["restTopY"] + plp["offset"][1]) * S + pull_px))))

    for sl_idx, sl in enumerate(LAYOUT["slingshots"]):
        sp = sl["placement"]
        pts = sl["points"]
        cx, cy = sum(p[0] for p in pts) / 3.0 + sp["offset"][0], sum(p[1] for p in pts) / 3.0 + sp["offset"][1]
        place_centered("slingshots", f"{'left' if sl_idx == 0 else 'right'}_{'kick' if full else 'rest'}", cx, cy, angle_deg=sp["angle"], scale=sp["scale"])
    for bp in LAYOUT["bumpers"]:
        bpp = bp["placement"]
        hit = full or (bp["color"] == "orange")
        place_centered("bumper_candy", f"{bp['color']}_{'hit' if hit else 'idle'}", bp["center"][0] + bpp["offset"][0], bp["center"][1] + bpp["offset"][1], angle_deg=bpp["angle"], scale=bpp["scale"] * (1.06 if hit else 1.0))
    for idx_sp, spn in enumerate(LAYOUT["spinners"]):
        spnp = spn["placement"]
        place_centered("spinner_peppermint", "rot_30" if (full or idx_sp == 0) else "rot_0", spn["center"][0] + spnp["offset"][0], spn["center"][1] + spnp["offset"][1], angle_deg=spnp["angle"], scale=spnp["scale"])

    # Rising Volcanic Sugar Anvil SPIRE when UP!
    if rising_up:
        an_sp = an["layers"]["anvil"]["placement"]["up"]
        place_centered("toy_rising_anvil", "anvil_up_hit" if full else "anvil_up_idle", an_c[0] + an_sp["offset"][0], an_c[1] + an_sp["offset"][1], angle_deg=an_sp["angle"], scale=an_sp["scale"])

    for fl in LAYOUT["flippers"]:
        fp = fl["placement"]
        fkey = f"{fl['frame']}_{'flash' if full else 'rest'}"
        piv_norm = sheets_doc["sheets"]["flippers"]["pivotsNorm"][fkey]
        ang = fp["angle"]
        if full and fl["id"] == "flip_mid_right":
            ang = 12.0
        place_pivoted("flippers", fkey, [fl["pivot"][0] + fp["offset"][0], fl["pivot"][1] + fp["offset"][1]], piv_norm, ang, scale=fp["scale"])

    # Bright Chrome Steel Pinballs on playfield!
    if full:
        place_ball(314.0, 818.0)
        place_ball(202.0, 224.0)
    else:
        place_ball(374.0 if rising_up else 323.5, 200.0 if rising_up else 196.5)
        place_ball(314.0, 818.0)

    # LAYER 3: over_ball (Ramps, Cross Wireform, Sugar Golem Armor + Crown, Copper Cauldron)
    for rid in ["rail_caramel_cross", "ramp_licorice_spiral", "ramp_cauldron_jump"]:
        cell, sh = get_frame(rid, "default")
        ax, ay = sh["anchor"]
        canvas.alpha_composite(cell.resize((int(sh["cellUnits"][0] * S), int(sh["cellUnits"][1] * S)), Image.Resampling.LANCZOS), (int(round(ax * S)), int(round(ay * S))))

    gap = golem["layers"]["chest_armor"]["placement"]
    place_centered("toy_sugar_golem_armor", "default", golem["center"][0] + gap["offset"][0], golem["center"][1] + gap["offset"][1], angle_deg=gap["angle"], scale=gap["scale"])
    gcr = golem["layers"]["crown"]["placement"]
    place_centered("toy_sugar_golem_crown", "default", golem["center"][0] + gcr["offset"][0], golem["center"][1] + gcr["offset"][1] - (8.0 if full else 0.0), angle_deg=gcr["open"] if full else gcr["closed"], scale=gcr["scale"])
    cpot = cauld["layers"]["pot"]["placement"]
    place_centered("toy_cauldron", "default", cauld["center"][0] + cpot["offset"][0], cauld["center"][1] + cpot["offset"][1], angle_deg=cpot["angle"], scale=cpot["scale"])

    # LAYER 4: elevated_balls
    if full:
        place_centered("flashers_and_fx", "fx_comet_trail", 446.0, 168.0, angle_deg=82.0, scale=1.18)
        place_ball(498.0, 168.0, shadow_offset=(8, 12))

    # LAYER 5: fx_over_all
    for fl in LAYOUT["flashers"]:
        flp = fl["placement"]
        fl_on = full or (rising_up and fl["id"] in ("flasher_golem_crown", "flasher_vault_imp"))
        place_centered("flashers_and_fx", "flasher_lit" if fl_on else "flasher_off", fl["center"][0] + flp["offset"][0], fl["center"][1] + flp["offset"][1], angle_deg=flp["angle"], scale=flp["scale"] * (1.18 if fl_on else 0.85))
    if full:
        place_centered("flashers_and_fx", "fx_eruption_ring", 202.0, 222.0, scale=1.50, alpha_mul=0.72)
        place_centered("flashers_and_fx", "fx_spark_2", 444.0, 266.0, scale=0.95, alpha_mul=0.85)
    elif rising_up:
        place_centered("flashers_and_fx", "fx_spark_1", 323.5, 196.5, scale=0.88, alpha_mul=0.88)

    return canvas.convert("RGB")


def draw_banner(im: Image.Image, text: str) -> Image.Image:
    bh = 64
    out = Image.new("RGB", (im.width, im.height + bh), (26, 10, 14))
    out.paste(im, (0, bh))
    dr = ImageDraw.Draw(out)
    dr.rectangle([0, 0, im.width, bh - 2], fill=(38, 14, 18))
    dr.line([(0, bh - 2), (im.width, bh - 2)], fill=(255, 165, 30), width=3)
    ui_export = HERE.parent.parent / "interface" / "export"
    m_path = ui_export / "glyphs_metrics.json"
    if m_path.exists():
        meta = json.loads(m_path.read_text())["fonts"]["arcade_cyan"]
        atlas = Image.open(ui_export / meta["file"]).convert("RGBA")
        sc = 34.0 / meta["lineHeight"]
        gmap = meta["glyphs"]
        items, tw = [], 0
        for ch in text.upper():
            if ch == " ":
                adv = int(meta["spaceAdvance"] * sc); items.append((None, 0, adv)); tw += adv
            elif ch in gmap:
                gm = gmap[ch]
                crop = atlas.crop((gm["x"], gm["y"], gm["x"] + gm["w"], gm["y"] + gm["h"]))
                nw, nh = max(1, int(round(gm["w"] * sc))), max(1, int(round(gm["h"] * sc)))
                adv = max(nw + 2, int(round(gm["advance"] * sc)))
                items.append((crop.resize((nw, nh), Image.Resampling.LANCZOS), int(round(gm["yOffset"] * sc)), adv))
                tw += adv
        cx, oy = (im.width - tw) // 2, (bh - 36) // 2
        out_rgba = out.convert("RGBA")
        for g_im, yo, adv in items:
            if g_im is not None: out_rgba.alpha_composite(g_im, (cx, oy + yo))
            cx += adv
        return out_rgba.convert("RGB")
    dr.text((24, 22), text, fill=(255, 228, 120))
    return out


def build_previews_and_audit(sheets_doc: dict):
    mid_down = composite_engine_accurate("midgame", False, sheets_doc)
    mid_up   = composite_engine_accurate("midgame", True,  sheets_doc)
    lit_down = composite_engine_accurate("full_show", False, sheets_doc)
    lit_up   = composite_engine_accurate("full_show", True,  sheets_doc)

    save_stripped_png(mid_down, HERE / "preview_midgame_down.png")
    save_stripped_png(mid_up, HERE / "preview_midgame_up.png")
    save_stripped_png(lit_down, HERE / "preview_fullshow_down.png")
    save_stripped_png(lit_up, HERE / "preview_fullshow_up.png")

    pw, ph = 1020, 1360
    p1 = draw_banner(mid_down.resize((pw, ph), Image.Resampling.LANCZOS), "MID-GAME PLAY (VOLCANO ANVIL DOWN)")
    p2 = draw_banner(mid_up.resize((pw, ph), Image.Resampling.LANCZOS),   "MID-GAME PLAY (VOLCANO ANVIL UP)")
    p3 = draw_banner(lit_down.resize((pw, ph), Image.Resampling.LANCZOS), "FULL LIGHT SHOW (VOLCANO ANVIL DOWN)")
    p4 = draw_banner(lit_up.resize((pw, ph), Image.Resampling.LANCZOS),   "FULL LIGHT SHOW (VOLCANO ANVIL UP)")
    gap = 16
    grid = Image.new("RGB", (p1.width * 2 + gap, p1.height * 2 + gap), (18, 7, 10))
    grid.paste(p1, (0, 0)); grid.paste(p2, (p1.width + gap, 0))
    grid.paste(p3, (0, p1.height + gap)); grid.paste(p4, (p1.width + gap, p1.height + gap))
    save_stripped_png(grid, HERE / "preview.png")

    ip_sur = Image.open(EXPORT / "surround_iphone.png").convert("RGBA")
    t_ip = mid_up.resize((1290, 1720), Image.Resampling.LANCZOS).convert("RGBA")
    ip_sur.alpha_composite(t_ip, ((1320 - 1290) // 2, (2868 - 1720) // 2))
    save_stripped_png(ip_sur.convert("RGB"), HERE / "preview_iphone.png")

    ipad_sur = Image.open(EXPORT / "surround_ipad.png").convert("RGBA")
    t_ipad = mid_up.resize((1740, 2320), Image.Resampling.LANCZOS).convert("RGBA")
    ipad_sur.alpha_composite(t_ipad, ((2064 - 1740) // 2, (2752 - 2320) // 2))
    save_stripped_png(ipad_sur.convert("RGB"), HERE / "preview_ipad.png")
    print("Saved Molten Sugar Kingdom 4-state labeled preview.png + iPhone/iPad previews!")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--masters-dir", default=None, help="Path to external art masters directory")
    args = ap.parse_args()
    masters = resolve_masters_dir(args.masters_dir)
    EXPORT.mkdir(parents=True, exist_ok=True)
    build_backgrounds_and_gi(masters)
    sheets_doc = build_all_sheets(masters)
    build_surrounds(masters)
    build_previews_and_audit(sheets_doc)


if __name__ == "__main__":
    main()
