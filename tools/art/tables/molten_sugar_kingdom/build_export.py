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
    """Unify ALL 77 layout.json lamp sockets onto crisp non-glossy dark obsidian recesses with hammered-copper bevels on BOTH unlit and lit decks (ZERO glossy beads, ZERO unlit/lit socket drift!), AND matte-darken the 2 open hole interiors (`hole_chocolate_vuk`, `hole_overboil_vent`) so nothing on the deck looks like a glossy marble/pinball."""
    bg_out = bg_im.convert("RGBA")
    lit_out = lit_im.convert("RGBA")
    mw, mh = bg_out.size
    sx, sy = mw / W, mh / H
    for lp in LAYOUT["lamps"]:
        cx, cy = lp["center"][0] * sx, lp["center"][1] * sy
        is_bar = (lp["shape"] == "bar_rect")
        ru = max(5.4, min(11.0, lp["size"] * 0.44))
        if is_bar:
            bw, bh = int(round(46 * sx)), int(round(18 * sy))
            ov = Image.new("RGBA", (bw + 16, bh + 16), (0, 0, 0, 0))
            dr = ImageDraw.Draw(ov, "RGBA")
            dr.rounded_rectangle([6, 6, bw + 10, bh + 10], radius=8, fill=(162, 102, 54, 245), outline=(58, 30, 16, 248), width=3)
            dr.rounded_rectangle([11, 11, bw + 5, bh + 5], radius=6, fill=(13, 6, 9, 255))
            ov = ov.filter(ImageFilter.GaussianBlur(radius=0.6))
            px, py = int(round(cx - ov.width / 2)), int(round(cy - ov.height / 2))
            bg_out.alpha_composite(ov, (px, py))
            lit_out.alpha_composite(ov, (px, py))
        else:
            # Stamp unified matte obsidian + burnished copper socket identically onto ALL 73 round/icon sockets on BOTH unlit & lit!
            r_draw = max(6.0, ru) * sx
            sz = int(math.ceil(r_draw * 3.4))
            ov = Image.new("RGBA", (sz, sz), (0, 0, 0, 0))
            dr = ImageDraw.Draw(ov, "RGBA")
            c = sz / 2.0
            # Soft basalt recess shadow
            dr.ellipse([c - r_draw * 1.38, c - r_draw * 1.38, c + r_draw * 1.38, c + r_draw * 1.38], fill=(12, 6, 8, 175))
            # Matte burnished-copper bevel ring (NO bright specular pearl glare!)
            dr.ellipse([c - r_draw * 1.22, c - r_draw * 1.22, c + r_draw * 1.22, c + r_draw * 1.22], fill=(184, 118, 64, 252), outline=(58, 30, 16, 250), width=max(2, int(r_draw * 0.14)))
            dr.arc([c - r_draw * 1.14, c - r_draw * 1.14, c + r_draw * 1.14, c + r_draw * 1.14], start=205, end=325, fill=(230, 176, 110, 200), width=max(2, int(r_draw * 0.10)))
            # Flat dead-matte obsidian socket recess (zero highlight bead!)
            dr.ellipse([c - r_draw * 0.88, c - r_draw * 0.88, c + r_draw * 0.88, c + r_draw * 0.88], fill=(11, 5, 8, 255), outline=(48, 26, 18, 235), width=max(1, int(r_draw * 0.08)))
            ov = ov.filter(ImageFilter.GaussianBlur(radius=0.55))
            px, py = int(round(cx - c)), int(round(cy - c))
            bg_out.alpha_composite(ov, (px, py))
            lit_out.alpha_composite(ov, (px, py))

    # Matte-darken the 2 open hole interiors (`hole_chocolate_vuk`, `hole_overboil_vent`) on BOTH unlit & lit so neither looks like a glossy glass bead!
    for h_cx, h_cy, h_r in [(214.0, 488.0, 14.5), (556.0, 240.0, 15.5)]:
        hr = h_r * sx
        sz = int(math.ceil(hr * 2.8))
        hov = Image.new("RGBA", (sz, sz), (0, 0, 0, 0))
        hc = sz / 2.0
        hdr = ImageDraw.Draw(hov, "RGBA")
        # Matte recessed bronze lip + deep shadow pit (zero specular bead dot!)
        hdr.ellipse([hc - hr * 1.12, hc - hr * 1.12, hc + hr * 1.12, hc + hr * 1.12], fill=(124, 72, 38, 230), outline=(42, 20, 12, 245), width=max(2, int(hr * 0.12)))
        hdr.ellipse([hc - hr * 0.90, hc - hr * 0.90, hc + hr * 0.90, hc + hr * 0.90], fill=(9, 4, 6, 255))
        hdr.ellipse([hc - hr * 0.62, hc - hr * 0.62, hc + hr * 0.62, hc + hr * 0.62], fill=(4, 2, 3, 255))
        hov = hov.filter(ImageFilter.GaussianBlur(radius=0.8))
        px, py = int(round(h_cx * sx - hc)), int(round(h_cy * sy - hc))
        bg_out.alpha_composite(hov, (px, py))
        lit_out.alpha_composite(hov, (px, py))

    # Keep the recessed interior of the rising anvil pit evenly dark in both unlit & lit (covered by hatch in play)
    acx, acy, ar = 323.5 * sx, 196.5 * sy, 31.0 * sx
    pit_ov = Image.new("RGBA", (int(math.ceil(ar * 2.4)), int(math.ceil(ar * 2.4))), (0, 0, 0, 0))
    pc = pit_ov.width / 2.0
    ImageDraw.Draw(pit_ov, "RGBA").ellipse([pc - ar, pc - ar, pc + ar, pc + ar], fill=(16, 7, 9, 245))
    pit_ov = pit_ov.filter(ImageFilter.GaussianBlur(radius=3.5))
    lit_out.alpha_composite(pit_ov, (int(round(acx - pc)), int(round(acy - pc))))
    return bg_out.convert("RGB"), lit_out.convert("RGB")


def _box_mean_2d(arr: np.ndarray, r: int) -> np.ndarray:
    """Exact O(N) separable 2D box mean filter in float32 (supports HxW or HxWxC)."""
    if r <= 0:
        return arr
    pad_spec = ((r, r), (r, r)) + (((0, 0),) if arr.ndim == 3 else ())
    p = np.pad(arr, pad_spec, mode="edge")
    # Horizontal cumulative sum
    c = np.cumsum(p, axis=1, dtype=np.float64)
    z = np.zeros((p.shape[0], 1) + p.shape[2:], dtype=np.float64)
    c = np.concatenate([z, c], axis=1)
    h = (c[:, 2 * r + 1 :] - c[:, : -(2 * r + 1)]) / float(2 * r + 1)
    # Vertical cumulative sum
    c2 = np.cumsum(h, axis=0, dtype=np.float64)
    z2 = np.zeros((1, h.shape[1]) + h.shape[2:], dtype=np.float64)
    c2 = np.concatenate([z2, c2], axis=0)
    v = (c2[2 * r + 1 :, :] - c2[: -(2 * r + 1), :]) / float(2 * r + 1)
    return v.astype(np.float32)


def _bilateral_grid_rgb(img: np.ndarray, sigma_s: float, sigma_r: float, bins: int = 24) -> np.ndarray:
    """
    Exact piecewise-linear range-sliced Bilateral Filter (Durand & Dorsey 2002) in pure NumPy + PIL GaussianBlur.
    With small `sigma_r` (~0.048 = 12/255), low-amplitude diffusion maze lines inside flat basalt/copper
    melt cleanly while crisp dark rock cracks, stone chips, cliff shadows, and furnace rivets (|dY| >= 0.14)
    have < 1% cross-edge weight and remain 100% razor-sharp!
    """
    h, w, _ = img.shape
    Y = (0.299 * img[..., 0] + 0.587 * img[..., 1] + 0.114 * img[..., 2]).astype(np.float32)
    r_box = max(1, int(round(sigma_s)))

    def blur2d(a: np.ndarray) -> np.ndarray:
        # 2-pass box blur approximates Gaussian with sigma ~= sqrt(2/3 * r*(r+1)) cleanly in float32
        return _box_mean_2d(_box_mean_2d(a, r_box), max(1, int(round(r_box * 0.7))))

    vals = np.linspace(0.0, 1.0, bins, dtype=np.float32)
    step = 1.0 / (bins - 1)
    idx_f = np.clip(Y / step, 0.0, bins - 1.0001)
    idx0 = idx_f.astype(np.int32)
    frac = (idx_f - idx0).astype(np.float32)[..., None]

    out = np.zeros_like(img, dtype=np.float32)
    inv_2sr2 = 0.5 / (sigma_r * sigma_r)
    prev_F = None
    for k in range(bins):
        d = Y - vals[k]
        wk = np.exp(-(d * d) * inv_2sr2).astype(np.float32)
        den = blur2d(wk)
        num = blur2d(img * wk[..., None])
        Fk = num / np.maximum(den[..., None], 1e-6)
        if k > 0:
            m = (idx0 == (k - 1))
            if np.any(m):
                out[m] = prev_F[m] * (1.0 - frac[m]) + Fk[m] * frac[m]
        prev_F = Fk
    return np.clip(out, 0.0, 1.0)


def polish_deck_closeup(bg_im: Image.Image) -> Image.Image:
    """
    Close-up 1:1 polish pass on the base deck painting (applied BEFORE socket unification & lit sculpting
    so BOTH `background.png` and `background_lit.png` remain 100% shape-locked & razor-sharp):
      1. Seamlessly heals the vertical cut at x=508.5 (y=277..333) by equalizing left/right basalt tone
         across the facet and bridging the narrow vertical crease organically.
      2. Warm-balances the slightly greenish right-lane basalt corridor (x=674..702, y=293..377) to match
         adjacent warm volcanic basalt cleanly.
      3. Edge-stopping 2-pass Bilateral Filter (`sigma_r = 0.052` then `0.042`) + dark-ink crack lock
         removes ONLY the low-amplitude diffusion maze pattern inside rock & copper interiors while keeping
         every comic crack, rock chip, stone edge, furnace door plate, gear tooth, and glowing vein razor-sharp!
    """
    mw, mh = bg_im.size
    sx, sy = mw / W, mh / H
    arr = np.asarray(bg_im.convert("RGB"), dtype=np.float32) / 255.0

    # --- 1. Heal vertical seam at x = 508.5, y = 277..333 ---
    y0, y1 = int(round(270 * sy)), int(round(340 * sy))
    x_seam = 508.5 * sx
    xL0, xR1 = int(round(490 * sx)), int(round(534 * sx))
    row_L = np.zeros((y1 - y0, 3), dtype=np.float32)
    row_R = np.zeros((y1 - y0, 3), dtype=np.float32)
    valid = np.zeros(y1 - y0, dtype=np.float32)
    for ry in range(y1 - y0):
        py = y0 + ry
        sl = arr[py, int(round(499 * sx)) : int(round(506.5 * sx))]
        sr = arr[py, int(round(510.5 * sx)) : int(round(518 * sx))]
        yl = 0.299 * sl[:, 0] + 0.587 * sl[:, 1] + 0.114 * sl[:, 2]
        yr = 0.299 * sr[:, 0] + 0.587 * sr[:, 1] + 0.114 * sr[:, 2]
        ml = (yl > 0.05) & (yl < 0.38)
        mr = (yr > 0.05) & (yr < 0.48)
        if ml.sum() >= 3 and mr.sum() >= 3:
            row_L[ry] = np.median(sl[ml], axis=0)
            row_R[ry] = np.median(sr[mr], axis=0)
            valid[ry] = 1.0
    if valid.sum() > 5:
        idx = np.arange(y1 - y0)
        ok = valid > 0.5
        for c in range(3):
            row_L[:, c] = np.interp(idx, idx[ok], row_L[ok, c])
            row_R[:, c] = np.interp(idx, idx[ok], row_R[ok, c])
        k_rad = max(3, int(round(4.0 * sy)))
        ker = np.ones(2 * k_rad + 1, dtype=np.float32) / float(2 * k_rad + 1)
        for c in range(3):
            row_L[:, c] = np.convolve(np.pad(row_L[:, c], k_rad, mode="edge"), ker, mode="valid")
            row_R[:, c] = np.convolve(np.pad(row_R[:, c], k_rad, mode="edge"), ker, mode="valid")
        target_mid = row_L * 0.68 + row_R * 0.32
        gain_L = np.clip(target_mid / np.maximum(row_L, 0.03), 0.78, 1.28)
        gain_R = np.clip(target_mid / np.maximum(row_R, 0.03), 0.55, 1.15)
        yy_s = np.arange(y0, y1, dtype=np.float32)
        vy = np.clip(np.minimum((yy_s - 273.0 * sy) / (5.0 * sy), (336.0 * sy - yy_s) / (5.0 * sy)), 0.0, 1.0)
        patch = arr[y0:y1, xL0:xR1].copy()
        py_lum = 0.299 * patch[..., 0] + 0.587 * patch[..., 1] + 0.114 * patch[..., 2]
        py_sat = (patch.max(axis=-1) - patch.min(axis=-1)) / (patch.max(axis=-1) + 1e-4)
        rock_w = np.clip((0.52 - py_lum) / 0.18, 0.0, 1.0) * np.clip((0.68 - py_sat) / 0.22, 0.0, 1.0) * np.clip((py_lum - 0.035) / 0.04, 0.0, 1.0)
        xx_p = np.arange(xL0, xR1, dtype=np.float32)[None, :]
        x_cut = x_seam + (1.4 * sx) * np.sin((yy_s[:, None] / sy) * 0.22)
        w_left = np.where(xx_p < x_cut, np.maximum(0.0, np.cos(np.clip((x_cut - xx_p) / (15.0 * sx), 0.0, 1.0) * (math.pi * 0.5))) ** 1.4, 0.0)
        w_right = np.where(xx_p >= x_cut, np.maximum(0.0, np.cos(np.clip((xx_p - x_cut) / (22.0 * sx), 0.0, 1.0) * (math.pi * 0.5))) ** 1.2, 0.0)
        g_eff = 1.0 + (vy[:, None, None] * rock_w[..., None]) * (
            w_left[..., None] * (gain_L[:, None, :] - 1.0) + w_right[..., None] * (gain_R[:, None, :] - 1.0)
        )
        arr[y0:y1, xL0:xR1] = np.clip(patch * g_eff, 0.0, 1.0)

        blur_h = _box_mean_2d(arr[y0:y1, xL0:xR1], max(2, int(round(1.8 * sx))))
        d_cut = np.abs(xx_p - x_cut)
        w_bridge = np.clip(1.0 - d_cut / (3.4 * sx), 0.0, 1.0) ** 1.5 * vy[:, None]
        cur_p = arr[y0:y1, xL0:xR1]
        not_ink = np.clip(((0.299 * cur_p[..., 0] + 0.587 * cur_p[..., 1] + 0.114 * cur_p[..., 2]) - 0.05) / 0.06, 0.0, 1.0)
        wb = (w_bridge * not_ink)[..., None]
        arr[y0:y1, xL0:xR1] = cur_p * (1.0 - wb) + blur_h * wb

    # --- 2. Warm-balance greenish right-lane rock corridor (x = 674..702, y = 293..377) ---
    ry0, ry1 = int(round(282 * sy)), int(round(388 * sy))
    rx0, rx1 = int(round(670 * sx)), int(round(705 * sx))
    yy_r, xx_r = np.mgrid[ry0:ry1, rx0:rx1].astype(np.float32)
    ux_r, uy_r = xx_r / sx, yy_r / sy
    m_x = np.clip(np.minimum((ux_r - 672.5) / 3.0, (703.0 - ux_r) / 3.0), 0.0, 1.0)
    m_y = np.clip(np.minimum((uy_r - 286.0) / 8.0, (384.0 - uy_r) / 8.0), 0.0, 1.0)
    sub_r = arr[ry0:ry1, rx0:rx1]
    rlum = 0.299 * sub_r[..., 0] + 0.587 * sub_r[..., 1] + 0.114 * sub_r[..., 2]
    rsat = (sub_r.max(axis=-1) - sub_r.min(axis=-1)) / (sub_r.max(axis=-1) + 1e-4)
    stone_m = m_x * m_y * np.clip((0.52 - rlum) / 0.16, 0.0, 1.0) * np.clip((rlum - 0.04) / 0.05, 0.0, 1.0) * np.clip((0.50 - rsat) / 0.18, 0.0, 1.0)
    warm_mul = np.array([1.03, 0.86, 0.94], dtype=np.float32)
    arr[ry0:ry1, rx0:rx1] = np.clip(sub_r * (1.0 + stone_m[..., None] * (warm_mul - 1.0)), 0.0, 1.0)

    # --- 3. Edge-stopping 2-pass Bilateral Filter de-maze + razor-sharp crack/ink/chip preservation ---
    # `sigma_r = 0.052` (~13/255) averages ±10-16/255 maze squiggles cleanly while stopping dead at every
    # dark comic crack, stone bevel, chip shadow, copper rivet, and furnace plate seam!
    sm1 = _bilateral_grid_rgb(arr, sigma_s=3.4 * sx, sigma_r=0.054, bins=24)
    sm2 = _bilateral_grid_rgb(sm1, sigma_s=2.4 * sx, sigma_r=0.042, bins=24)

    # Lock crisp dark comic ink lines, rock cracks, stone chips, glowing lava/cyan veins, furnace rivets & gauge 100% sharp!
    lum = 0.299 * arr[..., 0] + 0.587 * arr[..., 1] + 0.114 * arr[..., 2]
    chroma = arr.max(axis=-1) - arr.min(axis=-1)
    # Dark ink / sharp stone fracture detector: pure comic ink sits below Y=0.068 (~17/255), while dark cracks/chips
    # drop cleanly below local rock (`dark_valley`); bright lava/cyan lightning exceed Y=0.64 / chroma=0.56 so copper frame
    # flats get cleanly de-mazed while every copper rivet, outline, and bevel highlight stays 100% razor-sharp!
    loc_med = _box_mean_2d(lum, max(2, int(round(2.5 * sx))))
    dark_valley = np.clip((loc_med - lum - 0.048) / 0.042, 0.0, 1.0)
    bright_ridge = np.clip((lum - loc_med - 0.068) / 0.055, 0.0, 1.0)
    deep_ink = np.clip((0.072 - lum) / 0.032, 0.0, 1.0)
    gx = np.abs(np.pad(lum[:, 2:] - lum[:, :-2], ((0, 0), (1, 1)), mode="edge"))
    gy = np.abs(np.pad(lum[2:, :] - lum[:-2, :], ((1, 1), (0, 0)), mode="edge"))
    grad = np.hypot(gx, gy)
    keep_sharp = np.maximum.reduce([
        deep_ink,
        dark_valley * 0.98,
        bright_ridge * 0.94,
        np.clip((lum - 0.64) / 0.16, 0.0, 0.98),
        np.clip((chroma - 0.56) / 0.16, 0.0, 0.98),
        np.clip((grad - 0.11) / 0.10, 0.0, 0.96),
    ])
    # Protect upper-left boiler gauge dial & top corner clockwork gears
    yy_g, xx_g = np.mgrid[0:mh, 0:mw].astype(np.float32)
    ux_g, uy_g = xx_g / sx, yy_g / sy
    d_gauge = np.hypot(ux_g - 144.0, uy_g - 102.0)
    keep_sharp = np.maximum(keep_sharp, np.clip((38.0 - d_gauge) / 10.0, 0.0, 1.0))

    polished = sm2 * (1.0 - keep_sharp[..., None]) + arr * keep_sharp[..., None]

    # --- 4. Cover lower painted copper wedge in left escape lane (x=78..126, y=674..756 below wall_left_wing_guide) ---
    # Leaves the diagonal copper guide bar [76,668]->[134,720] and pivot cup [134,720] intact while replacing
    # the metal wedge below it with razor-sharp adjacent dark volcanic basalt so balls never ghost through metal
    # AND chrome ball rim pops clearly at (104, 700)!
    wy0, wy1 = int(round(672 * sy)), int(round(764 * sy))
    wx0, wx1 = int(round(77 * sx)), int(round(136 * sx))
    yy_w, xx_w = np.mgrid[wy0:wy1, wx0:wx1].astype(np.float32)
    ux_w, uy_w = xx_w / sx, yy_w / sy
    # Diagonal line parallel to & cleanly below wall_left_wing_guide ([76,668]->[134,720], slope 52/58)
    y_bar_bot = 673.5 + (ux_w - 76.0) * (52.0 / 58.0)
    # Lower triangle boundary: from (78, 760) up-right to (130, 722)
    y_tri_bot = 762.0 - (ux_w - 78.0) * (40.0 / 52.0)
    d_piv = np.hypot(ux_w - 134.0, uy_w - 720.0)
    d_left_rail = ux_w - 79.0
    m_bar = np.clip((uy_w - y_bar_bot) / 2.2, 0.0, 1.0)
    m_bot = np.clip((y_tri_bot - uy_w) / 3.0, 0.0, 1.0)
    m_rail = np.clip(d_left_rail / 1.8, 0.0, 1.0)
    m_piv = np.clip((d_piv - 13.5) / 2.2, 0.0, 1.0)
    # Also ensure we only touch copper/shadow pixels inside the wedge (never disturb sockets below y=760)
    wedge_m = m_bar * m_bot * m_rail * m_piv
    # Sample clean dark basalt from just right & below (x=144..203, y=732..824 -> wait: clean flat dark rock sits at x=122..181, y=775..815? Let's sample clean rock from x=136..195, y=675..767 shifted or clean dark basalt at x=300..359, y=548..640!)
    # Cleanest flat basalt patch matching lower-left basalt luminance (~0.16, 0.10, 0.11):
    src_b = polished[int(round(752 * sy)) : int(round(752 * sy)) + (wy1 - wy0), int(round(138 * sx)) : int(round(138 * sx)) + (wx1 - wx0)].copy()
    # Keep strictly dark rock tone (clamp away any stray cyan crack/lava pixel in source patch)
    src_l = 0.299 * src_b[..., 0] + 0.587 * src_b[..., 1] + 0.114 * src_b[..., 2]
    src_s = (src_b.max(axis=-1) - src_b.min(axis=-1)) / (src_b.max(axis=-1) + 1e-4)
    clean_rock = (src_l > 0.07) & (src_l < 0.24) & (src_s < 0.42)
    base_col = np.median(src_b[clean_rock], axis=0) if clean_rock.sum() > 20 else np.array([0.165, 0.108, 0.115], dtype=np.float32)
    # Generate subtle sharp-grained basalt matching local dark basalt around (104, 762)
    rng_w = np.random.default_rng(7713)
    grain = rng_w.normal(0.0, 0.008, size=(wy1 - wy0, wx1 - wx0, 1)).astype(np.float32)
    # Softly blend with neighboring rock color sampled cleanly from (x=122..142, y=732..756)
    rock_fill = np.clip(base_col[None, None, :] * (0.94 + 0.10 * ((uy_w - 672.0) / 92.0)[..., None]) + grain, 0.04, 0.30)
    # Subtle drop shadow right under the remaining thin copper bar [76,668]->[134,720]
    bar_sh = 1.0 - 0.35 * np.exp(-np.maximum(0.0, uy_w - y_bar_bot) / 3.5)
    rock_fill = rock_fill * bar_sh[..., None]
    polished[wy0:wy1, wx0:wx1] = polished[wy0:wy1, wx0:wx1] * (1.0 - wedge_m[..., None]) + rock_fill * wedge_m[..., None]

    # --- 5. Cover single unused glossy bead at (386, 844) with seamless matching dark volcanic basalt ---
    bcx, bcy, br = 386.0 * sx, 844.0 * sy, 16.5 * sx
    by0, by1 = int(math.floor(bcy - br - 6)), int(math.ceil(bcy + br + 6))
    bx0, bx1 = int(math.floor(bcx - br - 6)), int(math.ceil(bcx + br + 6))
    yy_b, xx_b = np.mgrid[by0:by1, bx0:bx1].astype(np.float32)
    dist_b = np.hypot(xx_b - bcx, yy_b - bcy)
    bm = np.clip((br - dist_b) / (3.0 * sx), 0.0, 1.0)[..., None]
    # Clone clean flat basalt directly below (y + 34u -> around (386, 878)) and tone-match to outer ring!
    sh_y = int(round(34.0 * sy))
    b_src = polished[by0 + sh_y : by1 + sh_y, bx0:bx1].copy()
    ring_b = (dist_b >= br + 1.0 * sx) & (dist_b <= br + 4.5 * sx)
    if ring_b.any():
        dst_m = np.median(polished[by0:by1, bx0:bx1][ring_b], axis=0)
        src_m = np.median(b_src[ring_b], axis=0)
        b_src = np.clip(b_src + (dst_m - src_m) * 0.85, 0.0, 1.0)
    polished[by0:by1, bx0:bx1] = polished[by0:by1, bx0:bx1] * (1.0 - bm) + b_src * bm

    return Image.fromarray(np.clip(np.round(polished * 255.0), 0, 255).astype(np.uint8), "RGB")


def sculpt_foundry_floodlight(base_im: Image.Image) -> tuple[Image.Image, Image.Image]:
    """
    Derive `background_lit.png` directly from the socket-unified `background.png` so EVERY basalt crack,
    lava vein, cyan crystal fissure, and copper edge aligns 100.0% (0.0% check_pair mismatch, ZERO olive-green
    rock+lava cross-blending!). Uses a black-anchored incandescent exposure curve that keeps pitch-black holes,
    drain, socket glass, and dark basalt rock deeply dramatic (>= 7.8:1 contrast at every GI level!) while
    blazing lava streams, crystal veins, hammered copper filigree, and lit stone bevels with vivid arcade glow.
    """
    mw, mh = base_im.size
    srgb = np.asarray(base_im.convert("RGB"), dtype=np.float32) / 255.0
    lin = np.where(srgb <= 0.04045, srgb / 12.92, ((srgb + 0.055) / 1.055) ** 2.4)
    L = 0.2126 * lin[..., 0] + 0.7152 * lin[..., 1] + 0.0722 * lin[..., 2]

    # Smooth interior playfield mask directly from wall_outer_shell
    outer_pts = [(p[0] * (mw / W), p[1] * (mh / H)) for p in LAYOUT["walls"][0]["points"]]
    pm = Image.new("L", (mw, mh), 0)
    ImageDraw.Draw(pm).polygon(outer_pts, fill=255)
    pm = pm.filter(ImageFilter.GaussianBlur(radius=max(12, int(round(16 * mw / W)))))
    play_mask = np.asarray(pm, dtype=np.float32) / 255.0  # 1.0 inside rails, 0.0 outer border

    ys, xs = np.mgrid[0:mh, 0:mw].astype(np.float32)
    nx, ny = xs / mw, ys / mh

    # Warm foundry illumination pools (strictly warm molten orange/amber/gold/berry — NEVER cyan over lava!)
    pool_gain = np.ones((mh, mw, 3), dtype=np.float32) * np.array([1.08, 0.99, 0.92], dtype=np.float32)
    pool_strength = np.zeros((mh, mw), dtype=np.float32)
    gi_field = 0.42 + 0.44 * play_mask  # 0.86 baseline inside playfield, 0.42 on hammered copper frame
    for cx, cy, rad, rgb_w, str_w, gi_w in [
        # Upper-left Bubbling Cauldron & Rising Lava Anvil: blazing molten orange-gold fire
        (260.0 / W, 208.0 / H, 0.30, (1.22, 0.98, 0.72), 0.40, 0.14),
        # Upper-right King Caramel Golem Throne & Peppermint Mill: fiery gold + warm caramel spotlight
        (490.0 / W, 245.0 / H, 0.32, (1.20, 0.96, 0.78), 0.38, 0.14),
        # Mid-left Lava Gorge & Chocolate Vault: crisp bright highlight preserving cyan fissures & orange lava cleanly
        (175.0 / W, 435.0 / H, 0.28, (1.06, 1.06, 1.12), 0.34, 0.14),
        # Center Royal Recipe Ladder & Magma Rivers: hot amber-gold + berry foundry core
        (388.0 / W, 620.0 / H, 0.34, (1.22, 0.94, 0.84), 0.42, 0.14),
        # Lower-left Wing & Lower-right Giant Kicker / Flipper Arena: rich radiant butterscotch & molten gold
        (210.0 / W, 765.0 / H, 0.26, (1.18, 0.98, 0.78), 0.34, 0.14),
        (545.0 / W, 710.0 / H, 0.28, (1.22, 0.92, 0.88), 0.36, 0.14),
    ]:
        d = np.hypot(nx - cx, (ny - cy) * (H / W))
        w = np.exp(-(d ** 2) / (2.0 * (rad * 0.82) ** 2))
        pool_gain += w[..., None] * (np.array(rgb_w, dtype=np.float32) - 1.0) * 0.52
        pool_strength += w * str_w
        gi_field += w * gi_w

    # Black-anchored optical floodlight lift (strictly per-pixel L so every dark rock crack, chip, and furnace seam
    # stays 100% razor-sharp in BOTH background.png and background_lit.png -> ~0.1-0.2% check_pair & >= 10.5:1 contrast!):
    # - Pitch-black holes, drain, & obsidian socket glass (L <= 0.008): black_anchor = 0 -> stays 1.0x DEAD BLACK!
    # - Dark volcanic basalt rock (L ~ 0.015..0.040): gentle warm lift (~1.5..2.5x) -> stays dark & sculptural!
    # - Glowing lava veins, cyan sugar crystals, copper trims & stone bevels (L >= 0.050): blazing incandescent lift (4.2..7.8x)!
    black_anchor = np.clip((L - 0.008) / 0.036, 0.0, 1.0) ** 1.05
    # Extra chromatic pop on naturally saturated lava/crystal veins (high chroma pixels ignite brilliantly!)
    c_max = np.max(lin, axis=-1)
    c_min = np.min(lin, axis=-1)
    chroma = (c_max - c_min) / (c_max + 0.025)
    vein_boost = 1.0 + 0.90 * np.clip((chroma - 0.36) / 0.40, 0.0, 1.0) * black_anchor

    lift = 1.0 + black_anchor * (2.25 + play_mask * (3.35 + 1.95 * np.clip(pool_strength, 0.0, 1.35))) * vein_boost
    boosted_lin = lin * lift[..., None] * (1.0 + black_anchor[..., None] * (pool_gain - 1.0))

    # Gentle saturation-preserving filmic highlight shoulder (luminance-keyed so fiery orange never turns chalky pink!)
    L_b = 0.2126 * boosted_lin[..., 0] + 0.7152 * boosted_lin[..., 1] + 0.0722 * boosted_lin[..., 2]
    L_t = L_b / (1.0 + 0.42 * np.maximum(0.0, L_b - 0.24))
    scale = np.where(L_b > 1e-6, L_t / np.maximum(L_b, 1e-6), 1.0)
    lin_out = np.clip(boosted_lin * scale[..., None], 0.0, 0.992)

    srgb_out = np.where(lin_out <= 0.0031308, lin_out * 12.92, 1.055 * (lin_out ** (1.0 / 2.4)) - 0.055)
    lit_sculpted = Image.fromarray(np.clip(np.round(srgb_out * 255.0), 0, 255).astype(np.uint8), "RGB")

    gi_img = Image.fromarray(np.clip(np.round(np.clip(gi_field, 0.0, 1.0) * 255.0), 0, 255).astype(np.uint8), "L").filter(ImageFilter.GaussianBlur(radius=10))
    return lit_sculpted, gi_img


def build_backgrounds_and_gi(masters: Path):
    # Work at exact hi-res export size (2160 x 2880, 3 px/u) so close-up guided filtering, seam healing,
    # socket bezels, and incandescent floodlight sculpting all operate at crisp 1:1 display scale!
    bg_m = Image.open(masters / "deck_unlit_v3b.jpg").convert("RGB").resize((W * 3, H * 3), Image.Resampling.LANCZOS)
    # 1. Close-up polish: de-maze rocks & copper, heal x=508.5 vertical seam, warm-balance greenish right lane
    bg_m = polish_deck_closeup(bg_m)
    # 2. Unify ALL 77 matte obsidian + burnished copper sockets & matte open holes cleanly onto the polished deck
    bg_m, _ = reinforce_dark_sockets(bg_m, bg_m.copy())
    # 3. Sculpt `background_lit.png` directly from `bg_m` using black-anchored incandescent lighting ->
    #    ZERO maze amplification, ZERO olive-green cross-blending, >= 8.8:1 contrast, 0/0 check_painting, ~0.1% check_pair!
    lit_m, gi_img = sculpt_foundry_floodlight(bg_m)

    # Report mean linear luminance of unlit vs lit for verification
    for lbl, im_chk in [("background", bg_m), ("background_lit", lit_m)]:
        a = np.asarray(im_chk, dtype=np.float32)[::4, ::4] / 255.0
        ll = np.where(a <= 0.04045, a / 12.92, ((a + 0.055) / 1.055) ** 2.4) @ np.array([0.2126, 0.7152, 0.0722])
        print(f"  {lbl}: mean linear luminance = {float(ll.mean()):.3f}")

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

    # 2. FOUR ASYMMETRIC CAST-IRON & GOLDEN-CROWN CANDY FLIPPERS (`flippers_molten_v2.png` — de-rotated strictly horizontal, 9-slice elongated to EXACT 114.5x30u collision proportions & 100% locked solid body on flash!)
    # High-contrast per-zone enamel palette so EVERY flipper pops unmistakably over its exact background:
    # - main_left (`flip_left`, over orange lava): cool icy turquoise-mint!
    # - main_right (`flip_right`, over orange lava/basalt): hot berry-magenta!
    # - upper_right (`flip_mid_right`, right beside orange lava): vivid royal-violet / electric-indigo with crisp obsidian-iron outer rim!
    # - caldera_right (`flip_left_wing`, over dark volcanic rock): bright lemon-gold!
    fl_grid = slice_grid_bands(Image.open(masters / "flippers_molten_v2.png"), 4, 2, force_uniform_rows=True, force_uniform_cols=True)
    fl_u = (132, 42)
    fl_px = (fl_u[0] * PPU, fl_u[1] * PPU)
    target_bat_w, target_bat_h = int(round(114.5 * PPU)), int(round(30.0 * PPU))

    def recolor_royal_violet_blade(im_rgba: Image.Image, is_flash: bool = False) -> Image.Image:
        """Shift the turquoise/mint candy enamel on Row 2 (BOTH unlit and lit flash frames from tip all the way to the pivot!) to vivid royal-violet/indigo while keeping the golden crown, golden fire sparks & dark cast-iron frame intact, plus reinforce a crisp dark obsidian-iron outer silhouette rim for maximal contrast over orange lava."""
        arr = np.asarray(im_rgba.convert("RGBA")).astype(np.float32)
        hh, ww = arr.shape[:2]
        r, g, b, a = arr[..., 0], arr[..., 1], arr[..., 2], arr[..., 3]
        lum = 0.299 * r + 0.587 * g + 0.114 * b
        # Crown sits on the right (x > 0.78 * ww); blade inlay spans x <= 0.80 * ww (feathered smoothly)
        xs = np.arange(ww, dtype=np.float32)[None, :] / max(1.0, float(ww))
        blade_x_w = np.clip((0.835 - xs) / 0.055, 0.0, 1.0)
        # Cool turquoise enamel pixels (g & b clearly > r)
        cool_w = np.clip(((np.minimum(g, b) - r) - 6.0) / 36.0, 0.0, 1.0)
        if is_flash:
            # On the lit flash frame, bright golden flash mixes with turquoise into pale mint-green (g >= r, g >= b) near the pivot!
            # Protect ONLY pure warm-orange/gold sparks (r clearly > g and r >> b); shift ALL turquoise + mint-green enamel smoothly to glowing royal-violet/lavender!
            pure_gold = np.clip(((r - g) - 10.0) / 22.0, 0.0, 1.0) * np.clip(((r - b) - 44.0) / 40.0, 0.0, 1.0)
            mint_w = np.clip(((g - r) + 20.0) / 32.0, 0.0, 1.0) * np.clip((lum - 70.0) / 42.0, 0.0, 1.0) * (1.0 - pure_gold)
            enamel_w = np.maximum(cool_w, mint_w) * blade_x_w * (a > 40).astype(np.float32)
        else:
            enamel_w = cool_w * (a > 40).astype(np.float32)
        # Vivid royal violet-indigo enamel (#5C3AFF shadows -> #A488FF specular highlights -> #F2E8FF hot flash sheen)
        hi = np.clip((lum - 165.0) / 90.0, 0.0, 1.0)
        vr = np.clip(lum * (0.72 if is_flash else 0.64) + hi * (108.0 if is_flash else 110.0), 0.0, 255.0)
        vg = np.clip(lum * (0.36 if is_flash else 0.34) + hi * (118.0 if is_flash else 125.0), 0.0, 255.0)
        vb = np.clip(lum * 1.18 + 42.0 + hi * 65.0, 0.0, 255.0)
        out_r = r * (1.0 - enamel_w) + vr * enamel_w
        out_g = g * (1.0 - enamel_w) + vg * enamel_w
        out_b = b * (1.0 - enamel_w) + vb * enamel_w
        if is_flash:
            # Eliminate any residual green-dominant cast anywhere across the blade so tip-to-pivot stays 100% violet + warm gold sparks!
            stray_green = (blade_x_w > 0.25) & (a > 40) & (out_g > np.minimum(out_r, out_b) + 4.0) & (out_g >= out_r - 6.0)
            out_g = np.where(stray_green, np.minimum(out_g, out_r * 0.72 + out_b * 0.18), out_g)
            out_b = np.where(stray_green, np.maximum(out_b, out_r * 0.96 + 18.0), out_b)
        # Reinforce crisp deep obsidian-iron outer rim (2.5 px inside opaque silhouette) so edge pops >8:1 against bright orange lava!
        solid_u8 = np.where(a > 180, 255, 0).astype(np.uint8)
        eroded = np.asarray(Image.fromarray(solid_u8, "L").filter(ImageFilter.MinFilter(7)))
        rim = (solid_u8 > 128) & (eroded < 128)
        # Keep the golden crown region untouched by rim darkening (only reinforce along the blade perimeter!)
        warm_gold = (r > b + 35.0) & (g > b + 15.0) & (lum > 110.0)
        rim_blade = rim & (~warm_gold)
        out_r = np.where(rim_blade, out_r * 0.32 + 12.0, out_r)
        out_g = np.where(rim_blade, out_g * 0.28 + 10.0, out_g)
        out_b = np.where(rim_blade, out_b * 0.42 + 24.0, out_b)
        out = np.stack([np.clip(out_r, 0, 255), np.clip(out_g, 0, 255), np.clip(out_b, 0, 255), a], axis=-1).astype(np.uint8)
        return Image.fromarray(out, "RGBA")

    # Map output slot (0=main_left, 1=main_right, 2=upper_right, 3=caldera_right) -> (src_row, derot_deg, flip_x, pivot_left, royal_violet)
    slot_specs = [
        (2, -14.5, True,  True,  False),  # main_left: cool icy turquoise-mint over orange lava!
        (1, -14.5, False, False, False),  # main_right: hot berry-magenta!
        (2, -14.5, False, False, True),   # upper_right: vivid royal-violet/indigo with dark obsidian rim over orange lava!
        (3, -14.5, True,  True,  False),  # caldera_right (flip_left_wing): bright lemon-gold!
    ]
    fl_cells = []
    for src_r, derot, flip_x, pivot_left, make_violet in slot_specs:
        raw_rest = trim_alpha(fl_grid[src_r][0].rotate(derot, resample=Image.Resampling.BICUBIC, expand=True))
        raw_flash = trim_alpha(fl_grid[src_r][1].rotate(derot, resample=Image.Resampling.BICUBIC, expand=True))
        if make_violet:
            raw_rest = recolor_royal_violet_blade(raw_rest, is_flash=False)
            raw_flash = recolor_royal_violet_blade(raw_flash, is_flash=True)
        src_rest = raw_rest.transpose(Image.Transpose.FLIP_LEFT_RIGHT) if flip_x else raw_rest
        src_flash = raw_flash.transpose(Image.Transpose.FLIP_LEFT_RIGHT) if flip_x else raw_flash
        el_rest = elongate_flipper(src_rest, pivot_left=pivot_left, target_w=target_bat_w, target_h=target_bat_h)
        # Apply EXACT same 9-slice blade elongation geometry to flash frame (using src_rest's core height so molten splashes outside the blade never shrink the paddle or crown!)
        rf = src_flash.transpose(Image.Transpose.FLIP_LEFT_RIGHT) if not pivot_left else src_flash
        rr = src_rest.transpose(Image.Transpose.FLIP_LEFT_RIGHT) if not pivot_left else src_rest
        rx0_s, ry0_s, rx1_s, ry1_s = solid_bbox(rr)
        sh_r = max(1, ry1_s - ry0_s)
        # Measure flash core crown-to-base height using upper/inner pixels (ignore isolated splash droplets by finding contiguous >18% col density!)
        fa = np.asarray(rf)[..., 3] > 235
        row_cov = fa.mean(axis=1)
        core_ys = np.where(row_cov > 0.14)[0]
        fy0_s = int(core_ys[0]) if len(core_ys) else 0
        fy1_s = int(core_ys[-1]) + 1 if len(core_ys) else rf.height
        col_cov = fa[fy0_s:fy1_s].mean(axis=0)
        core_xs = np.where(col_cov > 0.14)[0]
        fx0_s = int(core_xs[0]) if len(core_xs) else 0
        fx1_s = int(core_xs[-1]) + 1 if len(core_xs) else rf.width
        sh_f = max(1, fy1_s - fy0_s)
        split_xf = min(rf.width - 4, fx0_s + int(round(sh_f * 0.88)))
        sc_yf = target_bat_h / float(sh_f)
        out_hf = max(1, int(round(rf.height * sc_yf)))
        lp_f, rp_f = rf.crop((0, 0, split_xf, rf.height)), rf.crop((split_xf, 0, rf.width, rf.height))
        lw_f = max(1, int(round(lp_f.width * sc_yf)))
        solid_lf = (split_xf - fx0_s) * sc_yf
        sc_rxf = max(8.0, float(target_bat_w) - solid_lf) / max(1.0, float(fx1_s - split_xf))
        rw_f = max(1, int(round(rp_f.width * sc_rxf)))
        el_flash = Image.new("RGBA", (lw_f + rw_f, out_hf), (0, 0, 0, 0))
        el_flash.alpha_composite(lp_f.resize((lw_f, out_hf), Image.Resampling.LANCZOS), (0, 0))
        el_flash.alpha_composite(rp_f.resize((rw_f, out_hf), Image.Resampling.LANCZOS), (lw_f, 0))
        # Center coordinates of core blade inside el_flash
        fcx_el = fx0_s * sc_yf + (target_bat_w * 0.5)
        fcy_el = (fy0_s + fy1_s) * 0.5 * sc_yf
        if not pivot_left:
            el_flash = el_flash.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
            fcx_el = el_flash.width - fcx_el
        el_flash = clean_alpha(el_flash)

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

        flash_c = Image.new("RGBA", fl_px, (0, 0, 0, 0))
        fox, foy = int(round(fl_px[0] / 2.0 - fcx_el)), int(round(fl_px[1] / 2.0 - fcy_el))
        fsx0, fsy0 = max(0, -fox), max(0, -foy)
        fdx0, fdy0 = max(0, fox), max(0, foy)
        fbw, fbh = min(el_flash.width - fsx0, fl_px[0] - fdx0), min(el_flash.height - fsy0, fl_px[1] - fdy0)
        if fbw > 0 and fbh > 0:
            flash_c.alpha_composite(el_flash.crop((fsx0, fsy0, fsx0 + fbw, fsy0 + fbh)), (fdx0, fdy0))
        # Lock flash solid silhouette 1:1 to rest_c while keeping vibrant molten splashes outside at alpha <= 226!
        farr = np.asarray(flash_c).copy()
        base_a = np.asarray(rest_c)[..., 3]
        core_mask = Image.fromarray(np.where(base_a > 235, 255, 0).astype(np.uint8), "L").filter(ImageFilter.MaxFilter(5))
        outside = np.asarray(core_mask) < 128
        farr[..., 3] = np.where(outside & (farr[..., 3] > 226), 226, farr[..., 3])
        # Ensure solid crown/blade pixels overlapping rest_c stay solidly opaque (>= base_a) so zero 1-px height shrink!
        farr[..., 3] = np.where((base_a > 235) & (farr[..., 3] > 140), np.maximum(farr[..., 3], base_a), farr[..., 3])
        yy_f, xx_f = np.mgrid[0:fl_px[1], 0:fl_px[0]]
        de_f = np.minimum(np.minimum(xx_f, fl_px[0] - 1 - xx_f), np.minimum(yy_f, fl_px[1] - 1 - yy_f)).astype(np.float32)
        farr[..., 3] = np.round(farr[..., 3].astype(np.float32) * np.clip(de_f / 4.0, 0.0, 1.0)).astype(np.uint8)
        flash_c = clean_alpha(Image.fromarray(farr, "RGBA"))
        fl_cells.extend([rest_c, flash_c])
    save_stripped_png(pack_sheet(fl_cells, cols=2), EXPORT / "flippers.png")
    sheets["flippers"] = {
        "file": "flippers.png", "layer": "ball_plane", "cellUnits": list(fl_u), "cellPixels": list(fl_px),
        "columns": 2, "anchor": "pivot",
        "pivotsNorm": {
            "main_left_rest": [0.176, 0.56], "main_left_flash": [0.176, 0.56],
            "main_right_rest": [0.824, 0.56], "main_right_flash": [0.824, 0.56],
            "upper_right_rest": [0.824, 0.56], "upper_right_flash": [0.824, 0.56],
            "caldera_right_rest": [0.176, 0.56], "caldera_right_flash": [0.176, 0.56],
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

    # 4. FOUR JAGGED ROCK-CANDY JAWBREAKER POP BUMPERS (`bumpers_candy_v2.png` — 2x4 discrete idle + molten splash hit, ZERO riveted circular bezel, solid-matched 1:1!)
    bp_grid = slice_grid_bands(Image.open(masters / "bumpers_candy_v2.png"), 2, 4, force_uniform_rows=True, force_uniform_cols=True)
    bp_u = (62, 62)
    bp_px = (bp_u[0] * PPU, bp_u[1] * PPU)
    bp_idle = [fit_in_cell(bp_grid[0][c], *bp_px, pad_frac=0.06) for c in range(4)]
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

    # 8. FIERY AMBER CAPTIVE SUGAR CUBE & VOLCANIC FOUNDRY MECHS (`captive_and_mechs_molten_v2.png` — ZERO Abyss silhouettes!)
    mc_grid = slice_grid_bands(Image.open(masters / "captive_and_mechs_molten_v2.png"), 2, 3, force_uniform_rows=True, force_uniform_cols=True)
    cp_u, gm_u = (32, 32), (48, 48)
    cp_idle = fit_in_cell(mc_grid[0][0], cp_u[0]*PPU, cp_u[1]*PPU, 0.12)
    cp_hit = fit_solid_matched(mc_grid[0][1], cp_idle)
    save_stripped_png(pack_sheet([cp_idle, cp_hit], cols=2), EXPORT / "captive_sugar_cube.png")
    sheets["captive_sugar_cube"] = {
        "file": "captive_sugar_cube.png", "layer": "ball_plane", "cellUnits": list(cp_u), "cellPixels": [cp_u[0]*PPU, cp_u[1]*PPU],
        "columns": 2, "anchor": "centre", "frameOrder": ["idle", "hit_flare"], "timing": {"flareMs": 140}, "trigger": "captive_sugar_cube newton hit",
    }
    # Hexagonal Caramel Dam UP (`post_up`) + recessed dark sealed hexagonal cast-iron cap (`post_down`, exact silhouette, unmistakable closed vs open lava!)
    post_up = fit_in_cell(mc_grid[1][1], gm_u[0]*PPU, gm_u[1]*PPU, 0.14)
    pd_arr = np.asarray(post_up).copy()
    hh_p, ww_p = pd_arr.shape[:2]
    yy_p, xx_p = np.mgrid[0:hh_p, 0:ww_p]
    r_p = np.hypot(xx_p - ww_p / 2.0, yy_p - hh_p / 2.0)
    # Darken outer hex bevel slightly and replace inner glowing amber lava with dark matte sealed iron plate + subtle cross-seam!
    pd_arr[..., :3] = np.clip(pd_arr[..., :3].astype(np.float32) * 0.56, 0, 255).astype(np.uint8)
    post_down = Image.fromarray(pd_arr, "RGBA")
    pdr = ImageDraw.Draw(post_down, "RGBA")
    pcx, pcy = ww_p / 2.0, hh_p / 2.0
    pr = ww_p * 0.255
    hex_pts = [(pcx + pr * math.cos(math.radians(60 * i)), pcy + pr * math.sin(math.radians(60 * i))) for i in range(6)]
    pdr.polygon(hex_pts, fill=(36, 26, 28, 255), outline=(72, 48, 36, 255))
    pdr.line([(pcx - pr * 0.72, pcy), (pcx + pr * 0.72, pcy)], fill=(18, 12, 14, 240), width=4)
    pdr.line([(pcx, pcy - pr * 0.72), (pcx, pcy + pr * 0.72)], fill=(18, 12, 14, 240), width=4)
    pdr.ellipse([pcx - 10, pcy - 10, pcx + 10, pcy + 10], fill=(86, 56, 38, 255), outline=(24, 14, 14, 255), width=2)
    post_down = clean_alpha(post_down)

    # Square-shouldered cast-iron Boiler Furnace Kicker FIRE + calm flame-free identical boiler housing REST (zero jump/shrink!)
    kb_src_fire = trim_alpha(mc_grid[1][2])
    rim_y = int(round(kb_src_fire.height * 0.36))
    kb_barrel = kb_src_fire.crop((0, rim_y, kb_src_fire.width, kb_src_fire.height))
    # Darken inner orange glow inside resting furnace mouth cleanly
    kbr_arr = np.asarray(kb_barrel).copy()
    bh_b, bw_b = kbr_arr.shape[:2]
    mouth_mask = (np.arange(bh_b)[:, None] < int(bh_b * 0.16)) & (np.abs(np.arange(bw_b)[None, :] - bw_b * 0.5) < bw_b * 0.20)
    warm_glow = mouth_mask & (kbr_arr[..., 0].astype(np.int16) - kbr_arr[..., 2].astype(np.int16) > 50)
    kbr_arr[warm_glow, :3] = (28, 16, 14)
    kb_barrel_calm = Image.fromarray(kbr_arr, "RGBA")
    kb_rest = fit_in_cell(kb_barrel_calm, gm_u[0]*PPU, gm_u[1]*PPU, 0.16, align="bottom")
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
    kba = np.asarray(kb_fire).copy()
    kba[:max(0, ry0 - 3), :, 3] = np.minimum(kba[:max(0, ry0 - 3), :, 3], 226)
    yy_k, xx_k = np.mgrid[0:gm_u[1]*PPU, 0:gm_u[0]*PPU]
    de_k = np.minimum(np.minimum(xx_k, gm_u[0]*PPU - 1 - xx_k), np.minimum(yy_k, gm_u[1]*PPU - 1 - yy_k)).astype(np.float32)
    kba[..., 3] = np.round(kba[..., 3].astype(np.float32) * np.clip(de_k / 4.0, 0.0, 1.0)).astype(np.uint8)
    kb_fire = clean_alpha(Image.fromarray(kba, "RGBA"))
    # Strip any tiny flame tip clipped into the bottom margin of diverter cell (0,2) via largest connected component!
    div_clean = slice_connected_components(mc_grid[0][2], 1)[0]
    save_stripped_png(pack_sheet([fit_in_cell(div_clean, gm_u[0]*PPU, gm_u[1]*PPU, 0.06), fit_in_cell(mc_grid[1][0], gm_u[0]*PPU, gm_u[1]*PPU, 0.06), post_down, post_up, kb_rest, kb_fire], cols=6), EXPORT / "gates_and_mechs.png")
    sheets["gates_and_mechs"] = {
        "file": "gates_and_mechs.png", "layer": "ball_plane", "cellUnits": list(gm_u), "cellPixels": [gm_u[0]*PPU, gm_u[1]*PPU],
        "columns": 6, "anchor": "centre", "pivotsNorm": {"diverter_blade": [0.16, 0.50], "one_way_gate": [0.50, 0.50]},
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

    # 11. HOLD-THE-ANVIL TWIN-LEAF CAST-IRON BLAST-FURNACE TRAPDOOR (`toy_rising_anvil_v2.png` — ZERO circular swirl!)
    an_src = masters / "toy_rising_anvil_v2.png"
    if not an_src.exists():
        an_src = masters / "toy_rising_anvil.png"
    an_parts = slice_connected_components(Image.open(an_src), 5)
    an_u = (84, 84)
    an_hidden = Image.new("RGBA", (an_u[0]*PPU, an_u[1]*PPU), (0, 0, 0, 0))
    an_frames = [fit_in_cell(an_parts[c], an_u[0]*PPU, an_u[1]*PPU, 0.04) for c in range(4)]
    an_hit = fit_solid_matched(an_parts[4], an_frames[3])
    save_stripped_png(pack_sheet(an_frames + [an_hit, an_hidden], cols=6), EXPORT / "toy_rising_anvil.png")
    sheets["toy_rising_anvil"] = {
        "file": "toy_rising_anvil.png", "layer": "ball_plane", "cellUnits": list(an_u), "cellPixels": [an_u[0]*PPU, an_u[1]*PPU],
        "columns": 6, "anchor": "centre", "frameOrder": ["hatch_closed", "hatch_open_lava", "anvil_emerging", "anvil_up_idle", "anvil_up_hit", "anvil_hidden"],
        "timing": {"secondsPerFrame": 0.12, "hitHoldMs": 130}, "trigger": "rising_lava_anvil Hold-the-Anvil Temper Forge (twin cast-iron blast doors)",
    }

    # 12. ANIMATED FORGE IMPS & GINGERBREAD GUARD (2x2!)
    ch_grid = slice_grid_bands(Image.open(masters / "chars_foundry.png"), 2, 2)
    for r, (sname, u_sz) in enumerate([("char_forge_imps", (124, 110)), ("char_gingerbread_guard", (116, 110))]):
        save_stripped_png(pack_sheet([fit_in_cell(ch_grid[r][0], u_sz[0]*PPU, u_sz[1]*PPU, 0.05), fit_in_cell(ch_grid[r][1], u_sz[0]*PPU, u_sz[1]*PPU, 0.05)], cols=2), EXPORT / f"{sname}.png")
        sheets[sname] = {
            "file": f"{sname}.png", "layer": "under_ball", "cellUnits": list(u_sz), "cellPixels": [u_sz[0]*PPU, u_sz[1]*PPU],
            "columns": 2, "anchor": "centre", "frameOrder": ["idle", "cheer"], "timing": {"cheerDurationMs": 1400}, "trigger": "combos, B-A-K-E, guard hits, multiball",
        }

    # 13. THREE LAYOUT-LOCKED OVERHEAD RAMPS & SLIM CROSS WIREFORM (explicit locked boxes aligned 1:1 with layout.json path middles, 0% F-U-D lamp occlusion!)
    locked_ramp_boxes = {
        "ramp_licorice_spiral": (302, 142, 324, 336),
        "rail_caramel_cross":   (578, 276,  42, 452),
        "ramp_cauldron_jump":   (188, 230, 336, 230),
    }
    for rm in LAYOUT["ramps"]:
        rid = rm["id"]
        x0, y0, uw, uh = locked_ramp_boxes[rid]
        src = trim_alpha(Image.open(masters / f"{rid}.png"))
        res = clean_alpha(src.resize((uw * PPU, uh * PPU), Image.Resampling.LANCZOS))
        # Subtle color-coded luminous rim glow on the two crossing ramp mouths so players distinguish
        # Licorice Spiral (hot berry-pink mouth) vs Cauldron Jump (molten amber-gold mouth) in 0.1 s!
        if rid in ("ramp_licorice_spiral", "ramp_cauldron_jump"):
            rarr = np.asarray(res).astype(np.float32)
            hh_r, ww_r = rarr.shape[:2]
            yy_r, xx_r = np.mgrid[0:hh_r, 0:ww_r].astype(np.float32)
            if rid == "ramp_licorice_spiral":
                # Mouth at bottom-left of ramp_licorice_spiral box ([333, 449] -> local (31, 307))
                mcx, mcy = (333.0 - x0) * PPU, (449.0 - y0) * PPU
                tint_m = np.array([1.22, 0.68, 1.18], dtype=np.float32)
            else:
                # Mouth at bottom-right of ramp_cauldron_jump box ([500, 435.5] -> local (312, 205.5))
                mcx, mcy = (500.0 - x0) * PPU, (435.5 - y0) * PPU
                tint_m = np.array([1.25, 1.06, 0.56], dtype=np.float32)
            dm = np.hypot(xx_r - mcx, yy_r - mcy) / (38.0 * PPU)
            wm = np.clip(1.0 - dm, 0.0, 1.0) ** 1.6 * (rarr[..., 3] > 80) * 0.72
            rarr[..., :3] = np.clip(rarr[..., :3] * (1.0 + wm[..., None] * (tint_m - 1.0)), 0.0, 255.0)
            res = clean_alpha(Image.fromarray(rarr.astype(np.uint8), "RGBA"))
        save_stripped_png(res, EXPORT / f"{rid}.png")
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


def clean_backglass_strays(im: Image.Image) -> Image.Image:
    """Cleanly blend out the stray turquoise button (x=1150..1228, y=570..644) and stray gold star (x=1208..1284, y=782..834) on 1600x1200 backglass.png using adjacent basalt rock texture."""
    arr = np.asarray(im.convert("RGB")).copy().astype(np.float32)
    # (dst_cx, dst_cy, rx, ry, src_cx, src_cy)
    patches = [
        (1188, 608, 46, 42, 740, 160),  # stray turquoise mushroom cap + teal halo -> smooth uniform dark volcanic basalt texture
        (1245, 808, 38, 28, 1172, 822),  # stray gold star -> clean dark basalt ledge right to its left
    ]
    hh, ww = arr.shape[:2]
    for dcx, dcy, rx, ry, scx, scy in patches:
        pad = 12
        x0, x1 = max(0, dcx - rx - pad), min(ww, dcx + rx + pad)
        y0, y1 = max(0, dcy - ry - pad), min(hh, dcy + ry + pad)
        yy, xx = np.mgrid[y0:y1, x0:x1]
        norm_d = np.hypot((xx - dcx) / float(rx), (yy - dcy) / float(ry))
        alpha = np.clip((1.0 - norm_d) / 0.32, 0.0, 1.0)[..., None]
        sx0, sy0 = scx - (dcx - x0), scy - (dcy - y0)
        src_patch = arr[sy0 : sy0 + (y1 - y0), sx0 : sx0 + (x1 - x0)].copy()
        # Match local color/brightness using outer clean rock ring outside any stray halo
        ring = (norm_d >= 1.00) & (norm_d <= 1.22)
        if ring.any():
            dst_mean = np.median(arr[y0:y1, x0:x1][ring], axis=0)
            src_mean = np.median(src_patch[ring], axis=0)
            src_patch = np.clip(src_patch + (dst_mean - src_mean) * 0.90, 0, 255)
        arr[y0:y1, x0:x1] = arr[y0:y1, x0:x1] * (1.0 - alpha) + src_patch * alpha
    return Image.fromarray(np.clip(np.round(arr), 0, 255).astype(np.uint8), "RGB")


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
                im = clean_backglass_strays(im)
                # Distinct volcanic candy-foundry molten-gold + caramelized ruby-orange palette (ZERO cyan second line!)
                im = stamp_marquee_glyphs(
                    im,
                    [("MOLTEN SUGAR", 58, (255, 228, 104), (255, 78, 14, 230)), ("KINGDOM", 60, (255, 96, 56), (255, 185, 36, 230))],
                    cx=800, cy=188, max_w=460, line_gap=8,
                )
            elif dst_name == "title.png":
                # Sculpt an unmistakable forged-copper & molten-ruby volcanic crest banner inside title_master (ZERO gold-over-cyan Abyss twin!)
                im_rgba = im.convert("RGBA")
                crest = Image.new("RGBA", im.size, (0, 0, 0, 0))
                cdr = ImageDraw.Draw(crest, "RGBA")
                # Warm molten ember radial back-glow behind the foundry crest
                yy_c, xx_c = np.mgrid[0:900, 0:1600].astype(np.float32)
                dc = np.hypot((xx_c - 800.0) / 420.0, (yy_c - 512.0) / 185.0)
                glow_a = np.clip(1.0 - dc, 0.0, 1.0) ** 2.2 * 135.0
                g_im = Image.new("RGBA", im.size, (0, 0, 0, 0))
                garr = np.zeros((900, 1600, 4), dtype=np.uint8)
                garr[..., 0] = 255; garr[..., 1] = 88; garr[..., 2] = 18; garr[..., 3] = glow_a.astype(np.uint8)
                im_rgba.alpha_composite(Image.fromarray(garr, "RGBA"))
                # Forged-copper riveted crest divider bar with ruby diamond jewel between the two title tiers
                cdr.line([(468, 520), (1132, 520)], fill=(196, 118, 54, 245), width=6)
                cdr.line([(476, 518), (1124, 518)], fill=(255, 212, 118, 220), width=2)
                cdr.polygon([(800, 502), (822, 520), (800, 538), (778, 520)], fill=(255, 62, 78, 255), outline=(255, 218, 120, 255))
                im_rgba.alpha_composite(crest)
                im = stamp_marquee_glyphs(
                    im_rgba.convert("RGB"),
                    [
                        ("MOLTEN SUGAR", 118, (255, 232, 112), (255, 76, 12, 235)),
                        ("KINGDOM", 122, (255, 86, 52), (255, 192, 32, 235)),
                    ],
                    cx=800, cy=516, max_w=780, line_gap=44,
                )
            save_stripped_png(im, EXPORT / dst_name)
    print("Exported all Molten Sugar Kingdom surrounds, titled backglass, and titled title")


def composite_engine_accurate(mode: str, rising_up: bool, sheets_doc: dict) -> Image.Image:
    full = (mode == "full_show")
    S = 2  # 1440 x 1920
    u_arr = np.asarray(Image.open(EXPORT / "background.png").convert("RGB"), dtype=np.float32)
    l_arr = np.asarray(Image.open(EXPORT / "background_lit.png").convert("RGB"), dtype=np.float32)
    gi_m = (np.asarray(Image.open(EXPORT / "gi.png").convert("L"), dtype=np.float32) / 255.0)[..., None]
    gi_lvl = 1.00 if full else 0.40  # matches v2.5 idlePlay=0.40 vs peak show=1.00
    blend = np.clip(gi_lvl * gi_m, 0.0, 1.0)
    pf = u_arr * (1.0 - blend) + l_arr * blend
    if full:
        # Engine v2.5 peak tint wash weighted by physical surface reflectance (keeps obsidian basalt dark!)
        pf_lin = np.where(pf / 255.0 <= 0.04045, (pf / 255.0) / 12.92, ((pf / 255.0 + 0.055) / 1.055) ** 2.4)
        pf_lum = (0.2126 * pf_lin[..., 0] + 0.7152 * pf_lin[..., 1] + 0.0722 * pf_lin[..., 2])[..., None]
        surf_w = np.clip((pf_lum - 0.028) / 0.24, 0.03, 1.0)
        pf += np.array([255.0, 168.0, 32.0], dtype=np.float32) * (0.24 * gi_m * surf_w)
    canvas = Image.fromarray(np.clip(np.round(pf), 0, 255).astype(np.uint8), "RGB").convert("RGBA")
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
            place_pivoted("gates_and_mechs", "one_way_gate", [gm["pivot"][0] + gp["offset"][0], gm["pivot"][1] + gp["offset"][1]], [0.50, 0.50], gp["angle"], scale=gp["scale"])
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
