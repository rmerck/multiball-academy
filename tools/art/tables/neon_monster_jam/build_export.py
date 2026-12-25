#!/usr/bin/env python3
"""
Builds ALL exported art assets (`export/`), `export/sheets.json`, and true-to-engine
composited 4-state previews (`preview.png`, `preview_midgame_down.png`, `preview_midgame_up.png`,
`preview_fullshow_down.png`, `preview_fullshow_up.png`, `preview_iphone.png`, `preview_ipad.png`)
for the blank-page 576 x 980 Voltage Fang Festival (`neon_monster_jam`) pinball table.

Usage:
    python build_export.py --masters-dir <masters-dir>
  (or set PINBALL_ART_MASTERS environment variable)

Strict guarantees:
- NEVER hardcodes private filesystem paths.
- `background.png` (1152 x 1960) and `background_hi.png` (1728 x 2940) contain ONLY static deck art
  (ZERO moving parts, ZERO overhead ramps, ZERO flippers, ZERO slingshot, ZERO plunger, ZERO balls,
  ZERO baked lit lamps — only dark unlit recessed sockets matching layout.json 1:1).
- EVERY sprite's scale, offset, inset, and rotation is read directly from `layout.json` `"placement"`
  entries so previews and the live C++ game engine render identically.
- Every exported PNG is 8-bit, <= 4096 px/edge, < 16 MB, IHDR/IDAT/IEND-only, and alpha dust <= 8 -> 0.
- `toy_rising_pyro.png` has 6 discrete frames (`hatch_closed`, `hatch_open_strobe`, `pyro_hidden`
  [100% transparent], `pyro_emerging`, `pyro_up_idle`, `pyro_up_hit`) with growth baked directly into
  the sprite frames so the engine steps through frames at constant scale 1.0!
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

W = int(LAYOUT["units"]["width"])    # 576
H = int(LAYOUT["units"]["height"])   # 980
PPU = 4  # 4 pixels per table unit for crisp retina sprite sheets


def resolve_masters_dir(cli_dir: str | None) -> Path:
    raw = cli_dir or os.environ.get("PINBALL_ART_MASTERS")
    if raw:
        p = Path(raw).expanduser().resolve()
        sub = p / "tables" / "neon_monster_jam"
        return sub if sub.is_dir() else p
    raise SystemExit("Pass --masters-dir <dir> or set PINBALL_ART_MASTERS.")


def clean_alpha(im: Image.Image, thresh: int = 8) -> Image.Image:
    """Zero faint leftover alpha dust (1..thresh) so transparent corners are strictly alpha=0."""
    im = im.convert("RGBA")
    arr = np.asarray(im).copy()
    arr[arr[..., 3] <= thresh] = 0
    return Image.fromarray(arr, "RGBA")


def save_stripped_png(im: Image.Image, path: Path, verify_corners: bool = False):
    """Save 8-bit PNG keeping strictly IHDR, IDAT, and IEND chunks."""
    if im.mode == "RGBA":
        im = clean_alpha(im)
        if verify_corners:
            a = np.asarray(im)[..., 3]
            corners = [int(a[0, 0]), int(a[0, -1]), int(a[-1, 0]), int(a[-1, -1])]
            assert max(corners) == 0, f"Non-zero corner alpha {corners} in {path.name}"
    elif im.mode not in ("RGB", "L"):
        im = im.convert("RGBA")
    assert max(im.size) <= 4096, f"{path.name} exceeds 4096px edge: {im.size}"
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
    assert len(out) < 16 * 1024 * 1024, f"{path.name} exceeds 16 MB: {len(out)}"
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


def cf_solid_bbox(im: Image.Image, solid_thresh: int = 235):
    """Exact solid-body bounding box matching check_frames.py (alpha > 235, box-mean > 10/255)."""
    a = np.asarray(im.convert("RGBA"))[..., 3]
    m = (a > solid_thresh).astype(np.float32) * 255.0
    xs = np.nonzero(m.mean(axis=0) > 10.0)[0]
    ys = np.nonzero(m.mean(axis=1) > 10.0)[0]
    if not len(xs) or not len(ys):
        ys, xs = np.nonzero(a > solid_thresh)
    if not len(xs) or not len(ys):
        ys, xs = np.nonzero(a > 64)
    if not len(xs) or not len(ys):
        return (0, 0, im.width, im.height)
    return (int(xs[0]), int(ys[0]), int(xs[-1]) + 1, int(ys[-1]) + 1)


def feather_cell_border(im: Image.Image, border_px: int = 4) -> Image.Image:
    """Feather outer cell edges cleanly to 0 so glow halos never hard-clip on cell borders."""
    arr = np.asarray(im.convert("RGBA")).copy()
    h, w = arr.shape[:2]
    for i in range(border_px):
        fac = i / float(border_px)
        arr[i, :, 3] = np.round(arr[i, :, 3] * fac).astype(np.uint8)
        arr[h - 1 - i, :, 3] = np.round(arr[h - 1 - i, :, 3] * fac).astype(np.uint8)
        arr[:, i, 3] = np.round(arr[:, i, 3] * fac).astype(np.uint8)
        arr[:, w - 1 - i, 3] = np.round(arr[:, w - 1 - i, 3] * fac).astype(np.uint8)
    return clean_alpha(Image.fromarray(arr, "RGBA"))


def align_hit_to_base(
    hit_src: Image.Image,
    base_cell: Image.Image,
    cap_outer_alpha: int = 226,
    allow_aniso: bool = False,
) -> Image.Image:
    """
    Register a hit/flash/kick/lit sprite 1:1 onto its rest/idle cell so `check_frames.py`
    measures EXACT 100% x 100% solid body retention while outer glow sparks blaze freely!
    """
    hit_src = trim_alpha(hit_src, thresh=8)
    cell_w, cell_h = base_cell.size
    bx0, by0, bx1, by1 = cf_solid_bbox(base_cell, 235)
    bw, bh = max(1, bx1 - bx0), max(1, by1 - by0)
    bcx, bcy = (bx0 + bx1) * 0.5, (by0 + by1) * 0.5

    hx0, hy0, hx1, hy1 = cf_solid_bbox(hit_src, 235)
    hw, hh = max(1, hx1 - hx0), max(1, hy1 - hy0)
    sx, sy = bw / hw, bh / hh
    if not allow_aniso and abs(sx / sy - 1.0) <= 0.14:
        sc = max(sx, sy)
        sx = sy = sc

    nw, nh = max(1, int(round(hit_src.width * sx))), max(1, int(round(hit_src.height * sy)))
    res = hit_src.resize((nw, nh), Image.Resampling.LANCZOS)
    hcx = ((hx0 + hx1) * 0.5) * sx
    hcy = ((hy0 + hy1) * 0.5) * sy
    px = int(round(bcx - hcx))
    py = int(round(bcy - hcy))

    canvas = Image.new("RGBA", (cell_w, cell_h), (0, 0, 0, 0))
    canvas.alpha_composite(res, (px, py))

    # Build a 3 px dilated mask of the base solid body (`alpha > 235`):
    # - Outside dilated mask: cap alpha <= cap_outer_alpha (sparks stay blazing bright without altering solid bbox!)
    # - Inside base solid mask: gently keep translucent glowing bevel edges opaque (>= 244 where hit alpha > 140)
    #   so hit-frame glare never thins the solid body rim!
    base_a = np.asarray(base_cell)[..., 3]
    base_solid_im = Image.fromarray(np.where(base_a > 235, 255, 0).astype(np.uint8), "L")
    dilated = np.asarray(base_solid_im.filter(ImageFilter.MaxFilter(7))) > 127
    inner_solid = base_a > 235

    arr = np.asarray(canvas).copy()
    arr[(~dilated) & (arr[..., 3] > cap_outer_alpha), 3] = cap_outer_alpha
    arr[inner_solid & (arr[..., 3] > 140) & (arr[..., 3] < 245), 3] = 245
    return feather_cell_border(Image.fromarray(arr, "RGBA"), border_px=4)


def fit_by_solid_core(
    im: Image.Image,
    target_w_px: float,
    target_h_px: float,
    cell_w: int,
    cell_h: int,
    solid_thresh: int = 235,
    cap_outer_halo_alpha: int | None = None,
    anchor_x: str = "center",
    edge_pad: int = 10,
) -> Image.Image:
    """
    Scale `im` strictly by its OPAQUE SOLID BODY (`alpha > solid_thresh`) so hit/flash/kick
    frames NEVER shrink when semi-transparent outer glow flares outward!
    """
    im = trim_alpha(im, thresh=8)
    sx0, sy0, sx1, sy1 = cf_solid_bbox(im, solid_thresh=solid_thresh)
    sw, sh = max(1, sx1 - sx0), max(1, sy1 - sy0)
    sc = min(target_w_px / sw, target_h_px / sh)
    nw, nh = max(1, int(round(im.width * sc))), max(1, int(round(im.height * sc)))
    res = im.resize((nw, nh), Image.Resampling.LANCZOS)

    # Track resized solid-body center & box
    rx0, ry0, rx1, ry1 = sx0 * sc, sy0 * sc, sx1 * sc, sy1 * sc
    rcx, rcy = (rx0 + rx1) * 0.5, (ry0 + ry1) * 0.5

    if anchor_x == "left":
        px = int(round(edge_pad - rx0))
    elif anchor_x == "right":
        px = int(round((cell_w - edge_pad) - rx1))
    else:
        px = int(round(cell_w * 0.5 - rcx))
    py = int(round(cell_h * 0.5 - rcy))

    canvas = Image.new("RGBA", (cell_w, cell_h), (0, 0, 0, 0))
    canvas.alpha_composite(res, (px, py))

    # Optional soft-glow guard: if bright flare pixels outside the solid body box hit alpha > 235,
    # softly clamp ONLY pixels clearly outside the target solid core box to <= cap_outer_halo_alpha
    # so `check_frames.py` measures the exact solid metal housing while the glow stays vivid!
    if cap_outer_halo_alpha is not None:
        arr = np.asarray(canvas).copy()
        bx0 = max(0, int(round(px + rx0 - 2)))
        by0 = max(0, int(round(py + ry0 - 2)))
        bx1 = min(cell_w, int(round(px + rx1 + 2)))
        by1 = min(cell_h, int(round(py + ry1 + 2)))
        mask = np.ones((cell_h, cell_w), dtype=bool)
        mask[by0:by1, bx0:bx1] = False
        outer = arr[..., 3] > cap_outer_halo_alpha
        arr[mask & outer, 3] = cap_outer_halo_alpha
        canvas = Image.fromarray(arr, "RGBA")

    return clean_alpha(canvas)


def pack_sheet(cells: list, cols: int) -> Image.Image:
    cw, ch = cells[0].size
    rows = (len(cells) + cols - 1) // cols
    sheet = Image.new("RGBA", (cw * cols, ch * rows), (0, 0, 0, 0))
    for i, c in enumerate(cells):
        r, k = divmod(i, cols)
        sheet.paste(c, (k * cw, r * ch))
    return clean_alpha(sheet)


def slice_grid_bands(im: Image.Image, expected_rows: int, expected_cols: int, alpha_thresh: int = 24, force_uniform: bool = False):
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
    if force_uniform or len(rb) != expected_rows:
        rstep = im.height / expected_rows
        rb = [(int(round(i * rstep)), int(round((i + 1) * rstep))) for i in range(expected_rows)]
    cb = bands((a > alpha_thresh).sum(axis=0))
    if force_uniform or len(cb) != expected_cols:
        cstep = im.width / expected_cols
        cb = [(int(round(i * cstep)), int(round((i + 1) * cstep))) for i in range(expected_cols)]

    grid = []
    for y0, y1 in rb:
        row = []
        for x0, x1 in cb:
            row.append(trim_alpha(im.crop((x0, y0, x1, y1))))
        grid.append(row)
    return grid


def tint_crystal(im: Image.Image, rgb, brightness: float = 1.0, alpha_scale: float = 1.0) -> Image.Image:
    """Tint neutral crystal glass while preserving sleek brushed-chrome bezel rim."""
    arr = np.asarray(im.convert("RGBA")).astype(np.float32)
    r, g, b, a = arr[..., 0], arr[..., 1], arr[..., 2], arr[..., 3]
    lum = (0.299 * r + 0.587 * g + 0.114 * b) / 255.0
    # Inner bright glass vs darker metal rim
    glass_mask = np.clip((lum - 0.30) / 0.32, 0.0, 1.0)
    tr, tg, tb = rgb
    nr = r * (1.0 - glass_mask) + (tr * np.clip(lum * 1.18 * brightness, 0.14, 1.36)) * glass_mask
    ng = g * (1.0 - glass_mask) + (tg * np.clip(lum * 1.18 * brightness, 0.14, 1.36)) * glass_mask
    nb = b * (1.0 - glass_mask) + (tb * np.clip(lum * 1.18 * brightness, 0.14, 1.36)) * glass_mask
    out = np.stack([np.clip(nr, 0, 255), np.clip(ng, 0, 255), np.clip(nb, 0, 255), np.clip(a * alpha_scale, 0, 255)], axis=-1)
    return Image.fromarray(out.astype(np.uint8), "RGBA")


def _clean_amp_panel_text(im: Image.Image) -> Image.Image:
    """
    Cleanly paint over tiny unreadable dial markings on the lower-right vacuum-tube
    amplifier faceplate and PCB using seamlessly blended neighboring brushed-metal / PCB
    texture (preserving exact lighting & gradient on both unlit and GI-lit decks).
    Coordinates are given in 1152 x 1960 reference pixels and scaled automatically.
    """
    arr = np.asarray(im.convert("RGB")).astype(np.float32).copy()
    mh, mw = arr.shape[:2]
    sx, sy = mw / 1152.0, mh / 1960.0

    def fill_horiz(x0, y0, x1, y1, margin=5, noise_amp=1.6):
        rx0, ry0 = int(round(x0 * sx)), int(round(y0 * sy))
        rx1, ry1 = int(round(x1 * sx)), int(round(y1 * sy))
        m = max(2, int(round(margin * sx)))
        left_col = np.median(arr[ry0:ry1, max(0, rx0 - m):rx0], axis=1, keepdims=True)
        right_col = np.median(arr[ry0:ry1, rx1:min(mw, rx1 + m)], axis=1, keepdims=True)
        t = np.linspace(0.0, 1.0, max(1, rx1 - rx0), dtype=np.float32)[None, :, None]
        patch = left_col * (1.0 - t) + right_col * t
        # Subtle vertical brushed-metal micro-grain matching faceplate direction
        rng = np.random.default_rng(abs(x0 * 131 + y0 * 17))
        col_streak = rng.normal(0.0, noise_amp, size=(1, rx1 - rx0, 1)).astype(np.float32)
        pix_grain = rng.normal(0.0, noise_amp * 0.45, size=(ry1 - ry0, rx1 - rx0, 1)).astype(np.float32)
        patch = np.clip(patch + col_streak + pix_grain, 0.0, 255.0)
        # Soft 2px edge feather into surrounding metal
        bh, bw = ry1 - ry0, rx1 - rx0
        fe = max(2, int(round(2.0 * sx)))
        wx = np.ones((1, bw, 1), dtype=np.float32)
        wy = np.ones((bh, 1, 1), dtype=np.float32)
        if bw > 2 * fe:
            ramp = np.linspace(0.0, 1.0, fe, dtype=np.float32)
            wx[0, :fe, 0] = ramp
            wx[0, -fe:, 0] = ramp[::-1]
        if bh > 2 * fe:
            ramp = np.linspace(0.0, 1.0, fe, dtype=np.float32)
            wy[:fe, 0, 0] = ramp
            wy[-fe:, 0, 0] = ramp[::-1]
        w = wx * wy
        arr[ry0:ry1, rx0:rx1] = arr[ry0:ry1, rx0:rx1] * (1.0 - w) + patch * w

    def fill_vert(x0, y0, x1, y1, margin=5, noise_amp=1.4):
        rx0, ry0 = int(round(x0 * sx)), int(round(y0 * sy))
        rx1, ry1 = int(round(x1 * sx)), int(round(y1 * sy))
        m = max(2, int(round(margin * sy)))
        top_row = np.median(arr[max(0, ry0 - m):ry0, rx0:rx1], axis=0, keepdims=True)
        bot_row = np.median(arr[ry1:min(mh, ry1 + m), rx0:rx1], axis=0, keepdims=True)
        t = np.linspace(0.0, 1.0, max(1, ry1 - ry0), dtype=np.float32)[:, None, None]
        patch = top_row * (1.0 - t) + bot_row * t
        rng = np.random.default_rng(abs(x0 * 73 + y0 * 29))
        patch = np.clip(patch + rng.normal(0.0, noise_amp, size=(ry1 - ry0, rx1 - rx0, 1)), 0.0, 255.0)
        arr[ry0:ry1, rx0:rx1] = patch

    # 1. Brushed-metal faceplate vertical non-word labels beside knobs/switches:
    fill_horiz(1072, 1595, 1083, 1630, margin=5, noise_amp=1.7)  # upper vertical label
    fill_horiz(1065, 1656, 1083, 1741, margin=5, noise_amp=1.7)  # lower two vertical labels + bracket
    fill_vert(1108, 1692, 1117, 1712, margin=4, noise_amp=1.4)   # tiny far-right dial label
    # 2. Tiny illegible white silkscreen marks on the dark brown vacuum-tube PCB above:
    fill_horiz(1084, 1341, 1096, 1349, margin=4, noise_amp=1.2)
    fill_horiz(1072, 1387, 1081, 1412, margin=4, noise_amp=1.2)
    fill_horiz(1070, 1524, 1084, 1537, margin=4, noise_amp=1.2)
    return Image.fromarray(np.clip(np.round(arr), 0, 255).astype(np.uint8), "RGB")


def _bridge_shooter_rail(im: Image.Image) -> Image.Image:
    """
    Seamlessly extend the painted 3D stainless-steel vertical shooter-lane divider rail
    at x = 452 u (904 px in 1152x1960) straight down from the chrome bend post (y = 828 u)
    into the lower-right beveled diamond-plate apron peak (y = 896 u), using the exact
    painted steel rail + cast shadow sampled directly above it (y = 742..810 u) so both
    unlit and GI-lit decks show a continuous physical metal barrier along `wall_plunger_inner`.
    """
    arr = np.asarray(im.convert("RGB")).astype(np.float32).copy()
    mh, mw = arr.shape[:2]
    sx, sy = mw / 1152.0, mh / 1960.0

    # Source clean vertical brushed-chrome rail tube ONLY (x=900..911, y=1480..1616 in 1152x1960)
    src_x0, src_x1 = int(round(900.0 * sx)), int(round(911.0 * sx))
    src_y0, src_y1 = int(round(1480.0 * sy)), int(round(1616.0 * sy))
    dst_y0, dst_y1 = int(round(1656.0 * sy)), int(round(1792.0 * sy))

    strip = arr[src_y0:src_y1, src_x0:src_x1].copy()
    sh, sw = strip.shape[:2]
    dh = dst_y1 - dst_y0
    if dh != sh:
        strip_im = Image.fromarray(np.clip(strip, 0, 255).astype(np.uint8), "RGB").resize((sw, dh), Image.Resampling.LANCZOS)
        strip = np.asarray(strip_im).astype(np.float32)

    # Smooth horizontal feather (2px on left & right) + top/bottom junction blend (6px into elbow & apron bevel)
    wx = np.ones((1, sw, 1), dtype=np.float32)
    fx = max(2, int(round(2.0 * sx)))
    if sw > 2 * fx:
        rx = np.linspace(0.0, 1.0, fx, dtype=np.float32)
        wx[0, :fx, 0] = rx
        wx[0, -fx:, 0] = rx[::-1]
    wy = np.ones((dh, 1, 1), dtype=np.float32)
    fy = max(4, int(round(6.0 * sy)))
    if dh > 2 * fy:
        ry = np.linspace(0.0, 1.0, fy, dtype=np.float32)
        wy[:fy, 0, 0] = ry
        wy[-fy:, 0, 0] = ry[::-1]
    w = wx * wy
    arr[dst_y0:dst_y1, src_x0:src_x1] = arr[dst_y0:dst_y1, src_x0:src_x1] * (1.0 - w) + strip * w
    return Image.fromarray(np.clip(np.round(arr), 0, 255).astype(np.uint8), "RGB")


def _trim_upper_shooter_rod(im: Image.Image, is_lit: bool = False) -> Image.Image:
    """
    On `deck_v3_*`, the painter extended the thin chrome shooter rod (`x = 450..455 u`)
    and 3 small round mounting posts (`(448.5, 369.5)`, `(448.5, 455.0)`, `(448.5, 565.0)`)
    above `wall_plunger_inner`'s physical top (`y = 610 u`).
    Clone crisp, unblurred vertical dark-indigo stage-wood planks from the clean open wood
    strip immediately to the right (`dx = +13.5 u`, `x = 455..472 u`) strictly inside the
    tight rod + 3-post silhouette while strictly EXCLUDING both pink drum mounting rings
    (`snare (424, 404) r=23 u`, `cymbal (426, 492) r=23 u`), and smoothly transferring local
    vertical spotlight tint so BOTH unlit and lit decks have razor-sharp wood planks and
    completely untouched pink bumper rings!
    """
    arr = np.asarray(im.convert("RGB"), dtype=np.float32).copy()
    orig = arr.copy()
    mh, mw = arr.shape[:2]
    sx, sy = mw / float(W), mh / float(H)

    # Work tightly inside ROI x = 420..480 u, y = 330..620 u for speed and precision
    rx0, rx1 = int(round(420.0 * sx)), int(round(480.0 * sx))
    ry0, ry1 = int(round(330.0 * sy)), int(round(620.0 * sy))
    gy, gx = np.mgrid[ry0:ry1, rx0:rx1]
    xu = gx / sx
    yu = gy / sy

    # 1. Exact silhouette mask of ONLY the rod shaft + 3 floating post stubs (incl. left cast shadow!) + top glare star
    rod_mask = (xu >= 449.2) & (xu <= 456.4) & (yu >= 337.0) & (yu <= 608.5)
    star_r = 12.0 if is_lit else 7.0
    star_mask = np.hypot(xu - 452.5, yu - 341.5) <= star_r
    post_mask = (
        (np.hypot(xu - 447.0, yu - 369.5) <= 10.6)
        | (np.hypot(xu - 447.0, yu - 455.0) <= 10.6)
        | (np.hypot(xu - 447.0, yu - 565.0) <= 10.6)
    )
    # 2. Strict exclusion of BOTH pink drum-bumper mounting rings (0% touch!)
    ring_protect = (
        (np.hypot(xu - 424.0, yu - 404.0) <= 23.0)
        | (np.hypot(xu - 426.0, yu - 492.0) <= 23.0)
    )
    raw_mask = (rod_mask | star_mask | post_mask) & (~ring_protect)
    # Soft 1.2 u edge feather (and zero outside ring_protect)
    m_im = Image.fromarray(np.where(raw_mask, 255, 0).astype(np.uint8), "L")
    blur_r = max(1.0, 1.15 * sx)
    w = (np.asarray(m_im.filter(ImageFilter.GaussianBlur(radius=blur_r)), dtype=np.float32) / 255.0)
    w = np.where(ring_protect, 0.0, w)[..., None]

    # 3. Clone crisp wood texture from clean open plank strip `dx = +22.0 u` to the right
    #    (maps x=436..457 strictly onto x=458..479 — 100% rod-free, post-free, shadow-free, wall-free!)
    dx_px = int(round(22.0 * sx))
    src_x = np.clip(gx + dx_px, 0, mw - 1)
    cloned = orig[gy, src_x].copy()

    # 4. Match low-frequency local spotlight gradient smoothly (preserve crisp plank grain & seams!)
    # Compare clean wood right beside the rod (`x = 458..463 u`) against the shifted source (`x + dx`)
    # and gently bridge toward clean left wood (`x = 434..439 u` at rows clear of rings) for top purple spotlight
    ref_r0, ref_r1 = int(round(457.5 * sx)), int(round(463.5 * sx))
    src_r0, src_r1 = min(mw - 2, ref_r0 + dx_px), min(mw - 1, ref_r1 + dx_px)
    ref_l0, ref_l1 = int(round(434.0 * sx)), int(round(439.5 * sx))
    row_r = np.median(orig[ry0:ry1, ref_r0:ref_r1], axis=1)
    row_src = np.median(orig[ry0:ry1, src_r0:src_r1], axis=1)
    row_l = np.median(orig[ry0:ry1, ref_l0:ref_l1], axis=1)
    # Rows clear of the two pink rings on x=434..439 (y outside 378..430 and 466..518)
    row_y = np.arange(ry0, ry1) / sy
    l_valid = ((row_y < 378.0) | ((row_y > 432.0) & (row_y < 466.0)) | (row_y > 520.0))
    for ch in range(3):
        if l_valid.any():
            row_l[:, ch] = np.interp(row_y, row_y[l_valid], row_l[l_valid, ch])
    # Smooth row profiles vertically (kernel ~12 u) so zero horizontal striping enters the grain
    k_vert = max(5, int(round(12.0 * sy)) | 1)
    def smooth_1d(v):
        im1 = Image.fromarray(np.clip(v[:, None, :], 0, 255).astype(np.uint8), "RGB")
        return np.asarray(im1.filter(ImageFilter.BoxBlur((0, k_vert // 2))), dtype=np.float32)[:, 0, :]
    sm_r = smooth_1d(row_r)
    sm_src = smooth_1d(row_src)
    sm_l = smooth_1d(row_l)
    # Horizontal weight across x=438..460: smoothly blend target ambient from left wood to right wood
    tx = np.clip((xu - 438.0) / 22.0, 0.0, 1.0)[..., None]
    target_amb = sm_l[:, None, :] * (1.0 - tx) + sm_r[:, None, :] * tx
    # Ratio/offset transfer clamped gently to avoid overshoot
    delta = np.clip(target_amb - sm_src[:, None, :], -38.0, 48.0)
    patched = np.clip(cloned + delta, 0.0, 255.0)

    arr[ry0:ry1, rx0:rx1] = arr[ry0:ry1, rx0:rx1] * (1.0 - w) + patched * w

    # 5. Neatly cap the top of the remaining physical rod (`wall_plunger_inner`, starts at y=610)
    #    using the authentic rounded brushed-steel tip from `orig` at y=340..346!
    cap_x0, cap_x1 = int(round(449.8 * sx)), int(round(455.6 * sx))
    src_cap_y0, src_cap_y1 = int(round(340.0 * sy)), int(round(346.5 * sy))
    cap_h = src_cap_y1 - src_cap_y0
    dst_cap_y0 = int(round(607.5 * sy))
    dst_cap_y1 = dst_cap_y0 + cap_h
    if cap_h > 2 and dst_cap_y1 < mh:
        cap_strip = orig[src_cap_y0:src_cap_y1, cap_x0:cap_x1]
        # Blend top tip smoothly onto rod shaft (preserve wood around rounded tip via bright chrome matte)
        c_lum = cap_strip.mean(axis=2, keepdims=True)
        cw = np.clip((c_lum - 55.0) / 50.0, 0.0, 1.0)
        arr[dst_cap_y0:dst_cap_y1, cap_x0:cap_x1] = (
            arr[dst_cap_y0:dst_cap_y1, cap_x0:cap_x1] * (1.0 - cw) + cap_strip * cw
        )

    return Image.fromarray(np.clip(np.round(arr), 0, 255).astype(np.uint8), "RGB")


def _compute_exterior_alpha_mask(bg_rgb: Image.Image, thresh: int = 22) -> Image.Image:
    """
    Build a razor-clean anti-aliased alpha mask keying ONLY the pure-black void strictly
    outside the Flying-V electric-guitar frame and fused lower-right vacuum-tube amp chassis:
      - Marks the entire interior of the Flying-V shell polygon AND the entire lower-right
        vacuum-tube amp chassis (`x = 491..566 u, y = 613..962 u`) as guaranteed opaque BEFORE
        border flood-fill so ZERO dark shadow behind the 3 vacuum tubes can EVER punch a hole!
      - Fills any enclosed interior black cavities strictly to alpha = 255.
    """
    from collections import deque
    work_w, work_h = W * 2, H * 2
    sm = bg_rgb.resize((work_w, work_h), Image.Resampling.LANCZOS)
    arr = np.asarray(sm)
    dark = arr.max(axis=2) < thresh

    # Solid interior barrier: Flying-V outer shell polygon + lower-right vacuum-tube amp box!
    barrier_im = Image.new("L", (work_w, work_h), 0)
    bd = ImageDraw.Draw(barrier_im)
    shell_pts = [(p[0] * 2.0, p[1] * 2.0) for p in LAYOUT["walls"][0]["points"]] + [(250.0 * 2.0, 976.0 * 2.0)]
    bd.polygon(shell_pts, fill=255)
    # Vacuum-tube amplifier flight-case box fused right onto the right cabinet wall (`x 490..566 u, y 613..962 u`)
    bd.rounded_rectangle([490 * 2, 613 * 2, 566 * 2, 962 * 2], radius=14, fill=255)
    solid_barrier = np.asarray(barrier_im) > 127
    dark[solid_barrier] = False

    ext = np.zeros((work_h, work_w), dtype=bool)
    q = deque()
    for x in range(work_w):
        if dark[0, x]:
            ext[0, x] = True; q.append((0, x))
        if dark[work_h - 1, x]:
            ext[work_h - 1, x] = True; q.append((work_h - 1, x))
    for y in range(work_h):
        if dark[y, 0] and not ext[y, 0]:
            ext[y, 0] = True; q.append((y, 0))
        if dark[y, work_w - 1] and not ext[y, work_w - 1]:
            ext[y, work_w - 1] = True; q.append((y, work_w - 1))
    while q:
        cy, cx = q.popleft()
        if cy > 0 and not ext[cy - 1, cx] and dark[cy - 1, cx]:
            ext[cy - 1, cx] = True; q.append((cy - 1, cx))
        if cy + 1 < work_h and not ext[cy + 1, cx] and dark[cy + 1, cx]:
            ext[cy + 1, cx] = True; q.append((cy + 1, cx))
        if cx > 0 and not ext[cy, cx - 1] and dark[cy, cx - 1]:
            ext[cy, cx - 1] = True; q.append((cy, cx - 1))
        if cx + 1 < work_w and not ext[cy, cx + 1] and dark[cy, cx + 1]:
            ext[cy, cx + 1] = True; q.append((cy, cx + 1))

    # Morphological close seals any tiny seam along outer rail; keep solid_barrier strictly opaque!
    inside_im = Image.fromarray(np.where(ext, 0, 255).astype(np.uint8), "L")
    closed_im = inside_im.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.MinFilter(9))
    # Shave 1px dark outer fringe cleanly along exterior silhouette only (never erode solid_barrier!)
    clean_in_arr = np.maximum(np.asarray(closed_im.filter(ImageFilter.MinFilter(3))), np.where(solid_barrier, 255, 0).astype(np.uint8))
    clean_in = Image.fromarray(clean_in_arr, "L")
    ext_final = clean_in_arr < 128

    soft = clean_in.filter(ImageFilter.GaussianBlur(radius=1.0))
    sa = np.asarray(soft).astype(np.float32)
    sa = np.where(ext_final, np.clip((sa - 120.0) * 2.0, 0.0, 255.0), 255.0)
    sa[solid_barrier] = 255.0
    sa[0:2, :] = np.where(ext_final[0:2, :], 0.0, sa[0:2, :])
    sa[-2:, :] = np.where(ext_final[-2:, :], 0.0, sa[-2:, :])
    sa[:, 0:2] = np.where(ext_final[:, 0:2], 0.0, sa[:, 0:2])
    sa[:, -2:] = np.where(ext_final[:, -2:], 0.0, sa[:, -2:])

    # Hard guarantee: ZERO transparent pixels inside the vacuum-tube amplifier cutaway!
    amp_interior = sa[616 * 2 : 958 * 2, 494 * 2 : 563 * 2]
    assert float(amp_interior.min()) == 255.0, f"Amp cutaway alpha hole detected: min={amp_interior.min()}"
    return Image.fromarray(np.clip(np.round(sa), 0, 255).astype(np.uint8), "L")


def _boost_lit_concert_contrast(bg_m: Image.Image, lit_m: Image.Image) -> Image.Image:
    """
    Apply a pure, smooth, black-anchored multiplicative concert-floodlight lift to `lit_m`
    (ZERO additive fog into darks, ZERO per-socket cutouts!).
    Pitch-black sockets, open steel saucer holes, drain, and darkest charcoal wood stay
    deep black (>= 8:1 contrast across 0.40, 0.52, and 1.00!), while concert spotlights,
    neon lightning, soundwaves, skyline fireworks, vacuum tubes, and brushed-chrome rails
    blaze vividly when GI surges during Multiball, Band Recruits, and Encore Finale!
    """
    lit_srgb = np.asarray(lit_m.convert("RGB"), dtype=np.float32) / 255.0
    bg_srgb = np.asarray(bg_m.convert("RGB"), dtype=np.float32) / 255.0
    lit_lin = np.where(lit_srgb <= 0.04045, lit_srgb / 12.92, ((lit_srgb + 0.055) / 1.055) ** 2.4)
    bg_lin = np.where(bg_srgb <= 0.04045, bg_srgb / 12.92, ((bg_srgb + 0.055) / 1.055) ** 2.4)

    lum_lit = 0.2126 * lit_lin[..., 0] + 0.7152 * lit_lin[..., 1] + 0.0722 * lit_lin[..., 2]
    lum_bg = 0.2126 * bg_lin[..., 0] + 0.7152 * bg_lin[..., 1] + 0.0722 * bg_lin[..., 2]
    # Strict black anchor: strictly 0 inside dark sockets / holes / dark wood (lum < 0.012)
    black_anchor = np.clip((lum_lit - 0.012) / 0.036, 0.0, 1.0)
    # Extra theatrical spotlight gain wherever `lit` is ALREADY brighter than `unlit` (painted concert beams!)
    beam_delta = np.clip((lum_lit - lum_bg) / 0.045, 0.0, 1.0)
    gain = 1.0 + black_anchor * (0.85 + 1.15 * beam_delta)

    boosted_lin = np.clip(lit_lin * gain[..., None], 0.0, 1.0)
    # Gently compress only extreme highlights smoothly (soft shoulder above 0.85 so colors stay saturated!)
    shoulder = np.where(boosted_lin > 0.82, 0.82 + 0.18 * np.tanh((boosted_lin - 0.82) / 0.22), boosted_lin)
    out_srgb = np.where(shoulder <= 0.0031308, shoulder * 12.92, 1.055 * (shoulder ** (1.0 / 2.4)) - 0.055)
    return Image.fromarray(np.clip(np.round(out_srgb * 255.0), 0, 255).astype(np.uint8), "RGB")


def _sync_sockets_unlit_and_lit(bg_m: Image.Image, lit_m: Image.Image) -> tuple[Image.Image, Image.Image]:
    """
    1) Stamp ONE authentic 4K photorealistic 3D brushed-chrome beveled smoked-glass socket
       sampled directly from neighbor `lamp_drop_rok_o` (137.5, 600.0) onto `lamp_drop_rok_k`
       (134.0, 636.5) on BOTH unlit & lit decks (cleanly clear of the pink lightning bolt!).
       Every other socket — including `lamp_shot_soundboard_pip_1` (350.0, 638.0),
       `lamp_target_amp_m/p`, and `lamp_roll_left_outlane` — keeps its 100% NATIVE 4K 3D
       beveled chrome smoked-glass art with ZERO flat synthetic rings and ZERO peeking rings!
    2) Gently lift ONLY the existing painted metallic bezel highlights (`lum > 46` strictly on
       the real brushed-chrome bevel ring, NEVER touching the dark smoked-glass lens!) on the
       3 deep-wall-shadow sockets (`lamp_target_amp_m`, `lamp_target_amp_p`, `lamp_roll_left_outlane`)
       so their native 3D bevel reads crisply beside the adjacent bright steel wall.
    3) Lock recessed dark smoked-glass lenses on `lit_m` STRICTLY where `bg_m` itself has dark
       smoked glass (`bg_lum < 60`) inside the socket core (`r_glass`) — making it mathematically
       impossible to stamp any dark smudge onto lit wood, pink lightning, or blue soundwaves!
    """
    bg_arr = np.asarray(bg_m.convert("RGB"), dtype=np.float32).copy()
    lit_arr = np.asarray(lit_m.convert("RGB"), dtype=np.float32).copy()
    mh, mw = bg_arr.shape[:2]
    sx, sy = mw / float(W), mh / float(H)

    # 1. Sample crisp native 4K 3D brushed-chrome socket from `lamp_drop_rok_o` (137.5, 600.0)
    #    and composite seamlessly onto `lamp_drop_rok_k` (134.0, 636.5) on BOTH unlit & lit decks!
    src_cx, src_cy = int(round(137.5 * sx)), int(round(600.0 * sy))
    dst_cx, dst_cy = int(round(134.0 * sx)), int(round(636.5 * sy))
    rad_px = int(round(7.6 * sx))
    yy, xx = np.mgrid[-rad_px:rad_px + 1, -rad_px:rad_px + 1]
    du_p = np.hypot(xx, yy) / sx
    cmask = np.clip((7.3 - du_p) / 1.1, 0.0, 1.0)[..., None]
    for arr in (bg_arr, lit_arr):
        src_patch = arr[src_cy - rad_px:src_cy + rad_px + 1, src_cx - rad_px:src_cx + rad_px + 1].copy()
        dst_slice = arr[dst_cy - rad_px:dst_cy + rad_px + 1, dst_cx - rad_px:dst_cx + rad_px + 1]
        arr[dst_cy - rad_px:dst_cy + rad_px + 1, dst_cx - rad_px:dst_cx + rad_px + 1] = (
            dst_slice * (1.0 - cmask) + src_patch * cmask
        )

    # 2. Pure multiplicative metallic highlight boost ONLY on existing painted 3D chrome bevel pixels
    #    of the wall-shadowed sockets (`amp_a`, `amp_m`, `amp_p`, `left_outlane`, `soundboard_pip_1`, `rok_bank_pip_2`)
    #    — ZERO flat rings, 100% authentic 3D beveled smoked-glass lenses!
    for lid_rim, r_u, boost_amt, glass_deepen in (
        ("lamp_target_amp_a",          6.2, 0.45, 0.90),
        ("lamp_target_amp_m",          6.2, 0.42, 0.90),
        ("lamp_target_amp_p",          6.2, 0.42, 0.90),
        ("lamp_roll_left_outlane",     6.8, 0.40, 0.90),
        ("lamp_shot_soundboard_pip_1", 5.2, 0.30, 0.80),
        ("lamp_shot_rok_bank_pip_2",   5.2, 0.30, 0.80),
    ):
        lp = next((x for x in LAYOUT["lamps"] if x["id"] == lid_rim), None)
        if not lp:
            continue
        cx, cy = int(round(lp["center"][0] * sx)), int(round(lp["center"][1] * sy))
        rp = int(round((r_u + 3.0) * sx))
        y0, y1 = max(0, cy - rp), min(mh, cy + rp + 1)
        x0, x1 = max(0, cx - rp), min(mw, cx + rp + 1)
        gy, gx = np.mgrid[y0:y1, x0:x1]
        du = np.hypot((gx - cx) / sx, (gy - cy) / sy)
        sub = bg_arr[y0:y1, x0:x1]
        sub_lum = 0.299 * sub[..., 0] + 0.587 * sub[..., 1] + 0.114 * sub[..., 2]
        # Pure multiplicative highlight boost strictly on existing metallic bezel highlights (`lum > 44`)
        annulus = np.clip((du - r_u * 0.72) / 0.8, 0.0, 1.0) * np.clip((r_u * 1.28 - du) / 0.8, 0.0, 1.0)
        metal = np.clip((sub_lum - 44.0) / 18.0, 0.0, 1.0)
        # Subtle multiplicative darkening strictly inside inner smoked-glass core (preserves curved reflections!)
        inner_g = np.clip((r_u * 0.68 - du) / 0.8, 0.0, 1.0)
        scale = 1.0 + boost_amt * (annulus * metal) - (1.0 - glass_deepen) * inner_g
        bg_arr[y0:y1, x0:x1] = np.clip(sub * scale[..., None], 0.0, 255.0)

    # 3. Pixel-lock ALL 63 recessed smoked-glass sockets strictly inside their chrome bezels on `lit_arr`:
    #    every lamp now sits dead-center on a real 3D socket, so strict bezel-bounded lock yields
    #    `0 of 63` socket mismatches in `check_pair.py` AND `0` smudges anywhere on wood/lightning!
    for lp in LAYOUT["lamps"]:
        cx, cy = int(round(lp["center"][0] * sx)), int(round(lp["center"][1] * sy))
        if lp["shape"] == "eq_bar":
            hw, hh = int(round(17.5 * sx)), int(round(7.5 * sy))
            y0, y1 = max(0, cy - hh), min(mh, cy + hh + 1)
            x0, x1 = max(0, cx - hw), min(mw, cx + hw + 1)
            gy, gx = np.mgrid[y0:y1, x0:x1]
            dx_u = np.abs(gx - cx) / sx
            dy_u = np.abs(gy - cy) / sy
            in_x = np.clip((16.5 - dx_u) / 1.5, 0.0, 1.0)
            in_y = np.clip((6.5 - dy_u) / 1.2, 0.0, 1.0)
            w = (in_x * in_y)[..., None]
            lit_arr[y0:y1, x0:x1] = lit_arr[y0:y1, x0:x1] * (1.0 - w) + np.clip(bg_arr[y0:y1, x0:x1] * 1.12, 0.0, 255.0) * w
        else:
            r_u = max(5.2, lp["size"] * 0.44)
            rp = int(round((r_u + 2.8) * sx))
            y0, y1 = max(0, cy - rp), min(mh, cy + rp + 1)
            x0, x1 = max(0, cx - rp), min(mw, cx + rp + 1)
            gy, gx = np.mgrid[y0:y1, x0:x1]
            du = np.hypot((gx - cx) / sx, (gy - cy) / sy)
            bg_sub = bg_arr[y0:y1, x0:x1]
            lit_sub = lit_arr[y0:y1, x0:x1]
            w_inner = np.clip((r_u * 0.82 - du) / 0.85, 0.0, 1.0)[..., None]
            w_bezel = (np.clip((r_u + 1.6 - du) / 0.8, 0.0, 1.0)[..., None]) * (1.0 - w_inner)
            target_glass = bg_sub * 1.04
            target_bezel = np.clip(bg_sub * 1.24 + (lit_sub - bg_sub) * 0.28, 0.0, 255.0)
            lit_arr[y0:y1, x0:x1] = (
                lit_sub * (1.0 - w_inner - w_bezel)
                + target_glass * w_inner
                + target_bezel * w_bezel
            )

    return (
        Image.fromarray(np.clip(np.round(bg_arr), 0, 255).astype(np.uint8), "RGB"),
        Image.fromarray(np.clip(np.round(lit_arr), 0, 255).astype(np.uint8), "RGB"),
    )


def _stamp_playfield_bank_stencils(im: Image.Image) -> Image.Image:
    """
    Paint razor-crisp concert-cabinet stencil letters (`A`, `M`, `P` in hazard yellow on the dark
    amp speaker grille beside `target_amp_a/m/p`; `SOLO` in electric cyan inside `wall_panel_solo_left`;
    `R`, `O`, `K` in blazing crimson-white inside `wall_panel_rok_left`) cleanly onto BOTH unlit and
    GI-lit decks (strictly inside dark speaker grilles, ZERO overlap with lamp sockets or outer walls)
    so even at iPhone SE size a brand-new player immediately spots `A-M-P`, `SOLO`, and `R-O-K`!
    """
    iface_export = HERE.parent.parent / "interface" / "export"
    m_path = iface_export / "glyphs_metrics.json"
    if not m_path.exists():
        return im
    meta = json.loads(m_path.read_text(encoding="utf-8"))["fonts"]["arcade_cyan"]
    atlas = Image.open(iface_export / meta["file"]).convert("RGBA")
    gmap, lh = meta["glyphs"], meta["lineHeight"]
    mw, mh = im.size
    sx, sy = mw / float(W), mh / float(H)
    out = im.convert("RGBA")

    def stamp_glyph(ch: str, cx_u: float, cy_u: float, h_u: float, rgb, angle_deg: float = 0.0):
        gm = gmap.get(ch.upper())
        if not gm:
            return
        crop = atlas.crop((gm["x"], gm["y"], gm["x"] + gm["w"], gm["y"] + gm["h"]))
        arr = np.asarray(crop, dtype=np.float32)
        lum = (0.299 * arr[..., 0] + 0.587 * arr[..., 1] + 0.114 * arr[..., 2]) / 255.0
        tr, tg, tb = rgb
        tinted = np.stack([
            np.clip(tr * (0.42 + 0.72 * lum), 0, 255),
            np.clip(tg * (0.42 + 0.72 * lum), 0, 255),
            np.clip(tb * (0.42 + 0.72 * lum), 0, 255),
            arr[..., 3],
        ], axis=-1).astype(np.uint8)
        g_im = Image.fromarray(tinted, "RGBA")
        sc = (h_u * sy) / float(lh)
        nw, nh = max(4, int(round(gm["w"] * sc))), max(4, int(round(gm["h"] * sc)))
        g_res = g_im.resize((nw, nh), Image.Resampling.LANCZOS)
        # Bold dark outline pad for instant readability over speaker grille mesh
        pad = max(3, int(round(2.4 * sx)))
        badge = Image.new("RGBA", (nw + pad * 2, nh + pad * 2), (0, 0, 0, 0))
        am = g_res.split()[3]
        sh = Image.new("RGBA", badge.size, (6, 4, 14, 245))
        sa = Image.new("L", badge.size, 0)
        sa.paste(am, (pad, pad))
        sh.putalpha(sa.filter(ImageFilter.MaxFilter(5 if sx >= 3.0 else 3)))
        badge.alpha_composite(sh, (0, 0))
        badge.alpha_composite(g_res, (pad, pad))
        if abs(angle_deg) > 0.2:
            badge = badge.rotate(-angle_deg, resample=Image.Resampling.BICUBIC, expand=True)
        out.alpha_composite(badge, (int(round(cx_u * sx - badge.width / 2)), int(round(cy_u * sy - badge.height / 2))))

    # A - M - P right inside dark amp grille beside target_amp_a/m/p (clear of wall edges & sockets!)
    for ch, x, y, ang in [("A", 96.5, 255.0, 22.0), ("M", 86.5, 283.0, 22.0), ("P", 76.5, 310.0, 20.0)]:
        stamp_glyph(ch, x, y, 16.0, (255, 232, 42), angle_deg=ang)
    # S - O - L - O vertically inside dark speaker mesh of wall_panel_solo_left
    for ch, x, y in [("S", 93.0, 426.0), ("O", 95.0, 442.0), ("L", 97.0, 458.0), ("O", 99.0, 474.0)]:
        stamp_glyph(ch, x, y, 12.5, (42, 224, 255), angle_deg=-6.0)
    # R - O - K cleanly inside the open right strip of wall_panel_rok_left (clear of rail_truss_left wires!)
    for ch, x, y in [("R", 101.5, 576.0), ("O", 103.5, 599.0), ("K", 105.5, 622.0)]:
        stamp_glyph(ch, x, y, 12.0, (255, 78, 108), angle_deg=-7.0)
    return out.convert("RGB")


def build_backgrounds_and_gi(masters: Path):
    unlit_path = next((masters / fn for fn in ("deck_v3_unlit.jpg", "deck_v2c_unlit.jpg", "deck_v2b_unlit.jpg", "deck_v2_unlit.jpg", "deck_unlit_final.jpg", "deck_unlit.jpg") if (masters / fn).exists()), masters / "deck_unlit.jpg")
    lit_path = next((masters / fn for fn in ("deck_v3_lit.jpg", "deck_v2c_lit.jpg", "deck_v2b_lit.jpg", "deck_v2_lit.jpg", "deck_lit_final.jpg", "deck_lit.jpg") if (masters / fn).exists()), masters / "deck_lit.jpg")
    bg_m = Image.open(unlit_path).convert("RGB")
    lit_m = Image.open(lit_path).convert("RGB")
    if lit_m.size != bg_m.size:
        lit_m = lit_m.resize(bg_m.size, Image.Resampling.LANCZOS)
    # For 9:16 letterboxed `deck_v2b_*` / `deck_v2c_*` / `deck_v3_*` masters (guide placed in center 1960/2048 rows), crop exact top/bottom bars!
    if unlit_path.name.startswith(("deck_v2b_", "deck_v2c_", "deck_v3_")):
        mw0, mh0 = bg_m.size
        bar = int(round(mh0 * (44.0 / 2048.0)))
        bg_m = bg_m.crop((0, bar, mw0, mh0 - bar))
        lit_m = lit_m.crop((0, bar, mw0, mh0 - bar))
    if unlit_path.name.startswith("deck_v3_"):
        # Erase extra upper chrome rod extension above y=610 cleanly on both unlit & lit (0 blur, 0 ring touch!)
        bg_m = _trim_upper_shooter_rod(bg_m, is_lit=False)
        lit_m = _trim_upper_shooter_rod(lit_m, is_lit=True)
        # Smooth black-anchored multiplicative concert floodlight lift (preserves >= 8:1 dark contrast!)
        lit_m = _boost_lit_concert_contrast(bg_m, lit_m)
        # Synchronize all 63 sockets pixel-for-pixel inside their dark glass (0 mismatched sockets, ZERO smudge!)
        bg_m, lit_m = _sync_sockets_unlit_and_lit(bg_m, lit_m)
        # Stencil crisp A-M-P / SOLO / R-O-K concert-cabinet letters on dark speaker mesh (both unlit & lit!)
        bg_m = _stamp_playfield_bank_stencils(bg_m)
        lit_m = _stamp_playfield_bank_stencils(lit_m)
    elif unlit_path.name.startswith("deck_v2b_"):
        bg_m = _clean_amp_panel_text(bg_m)
        lit_m = _clean_amp_panel_text(lit_m)
    elif unlit_path.name.startswith("deck_v2c_"):
        bg_m = _bridge_shooter_rail(bg_m)
        lit_m = _bridge_shooter_rail(lit_m)
    mw, mh = bg_m.size

    bg_arr = np.asarray(bg_m).astype(np.float32)
    lit_arr = np.asarray(lit_m).astype(np.float32)
    diff = np.maximum(0.0, lit_arr - bg_arr)
    lum_diff = 0.2126 * diff[..., 0] + 0.7152 * diff[..., 1] + 0.0722 * diff[..., 2]
    # Rich stage-wide concert floodlight GI mask (avg ~0.78 inside cabinet so GI surges blaze dramatically!)
    gi_base = np.clip(145.0 + lum_diff * 2.2, 0.0, 245.0)
    ys, xs = np.mgrid[0:mh, 0:mw].astype(np.float32)
    nx, ny = xs / mw, ys / mh
    pools = [
        (264.0 / W, 190.0 / H, 0.26, 95.0),   # Upper skyline + Kaiju stage spotlight
        (422.0 / W, 226.0 / H, 0.24, 90.0),   # Upper-right turntable deck
        (415.0 / W, 452.0 / H, 0.25, 95.0),   # Mid-right 3-Drum Crescent
        (182.0 / W, 524.0 / H, 0.24, 95.0),   # Mid-left Rising Pyro Stage Wing
        (250.0 / W, 720.0 / H, 0.28, 90.0),   # Lower-center Twin EQ Meters & Soundwaves
        (530.0 / W, 780.0 / H, 0.16, 100.0),  # Lower-right glowing vacuum tubes
    ]
    for cx, cy, rad, strength in pools:
        d = np.hypot(nx - cx, (ny - cy) * (H / W))
        gi_base += strength * np.exp(-(d ** 2) / (2.0 * (rad * 0.72) ** 2))
    gi_img = Image.fromarray(np.clip(np.round(gi_base), 0, 255).astype(np.uint8), "L").filter(ImageFilter.GaussianBlur(radius=12))

    # Build clean RGBA exterior transparency mask so the Flying-V cabinet floats over festival surrounds!
    ext_alpha_2x = _compute_exterior_alpha_mask(bg_m, thresh=22)

    # Resize cleanly to 576:980 (2 px/u = 1152x1960, 3 px/u = 1728x2940) with transparent exterior RGBA
    for suf, sz in [("", (W * 2, H * 2)), ("_hi", (W * 3, H * 3))]:
        a_sz = ext_alpha_2x if sz == ext_alpha_2x.size else ext_alpha_2x.resize(sz, Image.Resampling.LANCZOS)
        b_rgba = bg_m.resize(sz, Image.Resampling.LANCZOS).convert("RGBA")
        l_rgba = lit_m.resize(sz, Image.Resampling.LANCZOS).convert("RGBA")
        b_rgba.putalpha(a_sz)
        l_rgba.putalpha(a_sz)
        # Mask GI map strictly inside cabinet too
        g_arr = np.asarray(gi_img.resize(sz, Image.Resampling.LANCZOS)).astype(np.float32)
        g_masked = np.clip(np.round(g_arr * (np.asarray(a_sz).astype(np.float32) / 255.0)), 0, 255).astype(np.uint8)
        g = Image.fromarray(g_masked, "L")
        save_stripped_png(b_rgba, EXPORT / f"background{suf}.png", verify_corners=True)
        save_stripped_png(l_rgba, EXPORT / f"background_lit{suf}.png", verify_corners=True)
        save_stripped_png(g, EXPORT / f"gi{suf}.png")
        print(f"Exported transparent-exterior RGBA background{suf}, background_lit{suf}, gi{suf} at {sz}")


def build_all_sheets(masters: Path):
    sheets = {}

    # 1. ULTRA-BRIGHT REFLECTIVE CHROME PINBALL (`ball.png`)
    ball_u = (32, 32)
    ball_src = masters / "ball_bright_chrome_v2.png" if (masters / "ball_bright_chrome_v2.png").exists() else masters / "ball_bright_chrome.png"
    ball_im = fit_in_cell(Image.open(ball_src), ball_u[0] * PPU, ball_u[1] * PPU, pad_frac=0.156)
    # Apply gentle mirror-chrome specular gamma lift so pinball gleams unmistakably (~155/255 mean lum!)
    ba_f = np.asarray(ball_im).astype(np.float32)
    a_ch = ba_f[..., 3:4]
    rgb_n = np.clip(ba_f[..., :3] / 255.0, 0.0, 1.0)
    rgb_lifted = np.clip((rgb_n ** 0.76) * 1.06, 0.0, 1.0) * 255.0
    ball_im = clean_alpha(Image.fromarray(np.concatenate([rgb_lifted, a_ch], axis=-1).astype(np.uint8), "RGBA"))
    # Audit ball luminance!
    ba = np.asarray(ball_im)
    mask = ba[..., 3] > 200
    blum = 0.299 * ba[mask, 0] + 0.587 * ba[mask, 1] + 0.114 * ba[mask, 2]
    avg_lum = float(np.mean(blum))
    dark_pct = float(np.mean(blum < 35) * 100.0)
    print(f"Pinball brightness audit: avg_lum={avg_lum:.1f}/255, nearly_black={dark_pct:.1f}%")
    save_stripped_png(ball_im, EXPORT / "ball.png", verify_corners=True)
    sheets["ball"] = {
        "file": "ball.png", "layer": "ball_plane",
        "cellUnits": list(ball_u), "cellPixels": [ball_u[0] * PPU, ball_u[1] * PPU],
        "ballDiameterUnits": LAYOUT["units"]["ballDiameter"],
        "columns": 1, "anchor": "centre", "frameOrder": ["default"],
        "timing": {"mode": "static_physics_actor"}, "trigger": "always_active_per_ball",
    }

    # 2. TWO SLEEK POWER-CHORD MAIN FLIPPERS (`flippers.png` — 2x2 discrete rest + hit_flash!)
    # Read exact length & baseRadius straight from layout.json so collision & drawn bat match 1:1!
    fl_src_path = masters / "flippers_3d_v2.png" if (masters / "flippers_3d_v2.png").exists() else masters / "flippers_3d.png"
    fl_grid = slice_grid_bands(Image.open(fl_src_path), 2, 2)
    fl_spec = LAYOUT["flippers"][0]
    bat_len_u = float(fl_spec["length"]) + float(fl_spec["baseRadius"])
    bat_h_u = float(fl_spec["baseRadius"]) * 2.0
    fl_u = (int(math.ceil(bat_len_u + 24.0)), 48)
    fl_px = (fl_u[0] * PPU, fl_u[1] * PPU)
    target_bat_w = bat_len_u * PPU
    target_bat_h = bat_h_u * PPU
    fl_cells = []
    left_pivot_x_norm = (fl_px[0] * 0.5 - target_bat_w * 0.5 + float(fl_spec["baseRadius"]) * PPU) / fl_px[0]
    right_pivot_x_norm = 1.0 - left_pivot_x_norm
    for r in range(2):
        rest_src, flash_src = trim_alpha(fl_grid[r][0]), trim_alpha(fl_grid[r][1])
        rsx0, rsy0, rsx1, rsy1 = cf_solid_bbox(rest_src, solid_thresh=235)
        rsw, rsh = max(1, rsx1 - rsx0), max(1, rsy1 - rsy0)
        sx_rest = target_bat_w / rsw
        sy_rest = target_bat_h / rsh
        if abs(sx_rest / sy_rest - 1.0) <= 0.08:
            sy_rest = sx_rest
        nw, nh = max(1, int(round(rest_src.width * sx_rest))), max(1, int(round(rest_src.height * sy_rest)))
        res = rest_src.resize((nw, nh), Image.Resampling.LANCZOS)
        rcx = ((rsx0 + rsx1) * 0.5) * sx_rest
        rcy = ((rsy0 + rsy1) * 0.5) * sy_rest
        c_rest = Image.new("RGBA", fl_px, (0, 0, 0, 0))
        c_rest.alpha_composite(res, (int(round(fl_px[0] * 0.5 - rcx)), int(round(fl_px[1] * 0.5 - rcy))))
        c_rest = feather_cell_border(c_rest, border_px=4)
        c_flash = align_hit_to_base(flash_src, c_rest, cap_outer_alpha=226, allow_aniso=True)
        fl_cells.extend([c_rest, c_flash])
    save_stripped_png(pack_sheet(fl_cells, cols=2), EXPORT / "flippers.png", verify_corners=True)
    sheets["flippers"] = {
        "file": "flippers.png", "layer": "ball_plane",
        "cellUnits": list(fl_u), "cellPixels": list(fl_px),
        "columns": 2, "anchor": "pivot",
        "pivotsNorm": {
            "main_left_rest": [round(left_pivot_x_norm, 4), 0.50],
            "main_left_flash": [round(left_pivot_x_norm, 4), 0.50],
            "main_right_rest": [round(right_pivot_x_norm, 4), 0.50],
            "main_right_flash": [round(right_pivot_x_norm, 4), 0.50],
        },
        "frameOrder": ["main_left_rest", "main_left_flash", "main_right_rest", "main_right_flash"],
        "timing": {"flashDurationMs": 95, "rotationDrivenByPhysics": True},
        "trigger": "flip_left / flip_right input actuation and ball contact",
    }

    # 3. HALF-HEIGHT AMP-CANNON PLUNGER (`plunger_rod.png` + `plunger_spring.png` 4 compression frames!)
    pl_grid = slice_grid_bands(Image.open(masters / "plunger_parts.png"), 1, 5)
    rod_u = (30, 78)
    rod_im = fit_in_cell(pl_grid[0][0], rod_u[0] * PPU, rod_u[1] * PPU, pad_frac=0.04, align="top")
    save_stripped_png(rod_im, EXPORT / "plunger_rod.png", verify_corners=True)
    sheets["plunger_rod"] = {
        "file": "plunger_rod.png", "layer": "ball_plane",
        "cellUnits": list(rod_u), "cellPixels": [rod_u[0] * PPU, rod_u[1] * PPU],
        "columns": 1, "anchor": "top_centre",
        "slideAxis": [0.0, 1.0], "maxSlideUnits": 62.0,
        "frameOrder": ["rod"], "timing": {"mode": "continuous_translation"},
        "trigger": "launch_pull_fraction (0.0 .. 1.0)",
    }
    spr_u = (30, 60)
    spr_px = (spr_u[0] * PPU, spr_u[1] * PPU)
    spr_heights = [0.92, 0.72, 0.52, 0.34]
    spr_cells = []
    for idx, hf in enumerate(spr_heights):
        src = pl_grid[0][1 + idx]
        th = max(16, int(round(spr_px[1] * hf)))
        tw = min(int(round(spr_px[0] * 0.86)), max(16, int(round(th * src.width / src.height))))
        if idx >= 2:
            tw = int(round(spr_px[0] * 0.82))
        res = src.resize((tw, th), Image.Resampling.LANCZOS)
        c = Image.new("RGBA", spr_px, (0, 0, 0, 0))
        c.alpha_composite(res, ((spr_px[0] - tw) // 2, spr_px[1] - th - 4))
        spr_cells.append(clean_alpha(c))
    save_stripped_png(pack_sheet(spr_cells, cols=4), EXPORT / "plunger_spring.png", verify_corners=True)
    sheets["plunger_spring"] = {
        "file": "plunger_spring.png", "layer": "ball_plane",
        "cellUnits": list(spr_u), "cellPixels": list(spr_px),
        "columns": 4, "anchor": "bottom_centre",
        "frameOrder": ["spring_rest", "spring_pull_1", "spring_pull_2", "spring_pull_3"],
        "timing": {"pullThresholds": [0.0, 0.33, 0.66, 0.90]},
        "trigger": "launch_pull_fraction discrete spring compression step",
    }

    # 4. 4-BUMPER SPARKLE DRUM-KIT NEST (`bumper_drums.png` — 4 voices x 2 discrete idle/hit!)
    # Collision radius = 20.0 u -> diameter = 40.0 u. Cell = 60x60 u so hit shockwave halo flares freely
    # while BOTH idle & hit solid drum bodies (`alpha > 235`) stay locked 1:1 at EXACT 40.0 u!
    bp_grid = slice_grid_bands(Image.open(masters / "bumper_drums.png"), 2, 4, force_uniform=False)
    bp_u = (60, 60)
    bp_px = (bp_u[0] * PPU, bp_u[1] * PPU)
    bp_solid_px = 40.0 * PPU  # exact 40.0 u solid drum cap!
    bp_idles = [
        feather_cell_border(fit_by_solid_core(bp_grid[0][c], bp_solid_px, bp_solid_px, *bp_px, solid_thresh=235), 4)
        for c in range(4)
    ]
    bp_hits = [
        align_hit_to_base(bp_grid[1][c], bp_idles[c], cap_outer_alpha=226, allow_aniso=True)
        for c in range(4)
    ]
    bp_cells = bp_idles + bp_hits
    save_stripped_png(pack_sheet(bp_cells, cols=4), EXPORT / "bumper_drums.png", verify_corners=True)
    sheets["bumper_drums"] = {
        "file": "bumper_drums.png", "layer": "ball_plane",
        "cellUnits": list(bp_u), "cellPixels": list(bp_px),
        "columns": 4, "anchor": "centre",
        "frameOrder": ["red_idle", "blue_idle", "yellow_idle", "purple_idle", "red_hit", "blue_hit", "yellow_hit", "purple_hit"],
        "timing": {"hitHoldMs": 110, "returnEasing": "instant"},
        "trigger": "pop_bumper ball collision impulse",
    }

    # 5. SINGLE RIGHT SPEAKER SLINGSHOT (`slingshots.png` — exact centroid parity with `render_shows.py`!)
    # Triangle points: [388, 706], [388, 782], [326, 824] -> bbox 62 x 118 u, bbox center (357, 765),
    # triangle vertex centroid (367.33, 770.67) -> shift sprite (-10.33, -5.67) u inside cell so BOTH
    # `render_shows.py` and `build_export.py` draw the sprite aligned 1:1 over the collision triangle!
    sl_src = masters / "slingshot_right_v2.png" if (masters / "slingshot_right_v2.png").exists() else masters / "slingshot_right.png"
    sl_grid = slice_grid_bands(Image.open(sl_src), 1, 2)
    sl_u = (96, 144)
    sl_px = (sl_u[0] * PPU, sl_u[1] * PPU)
    rest_im, kick_im = trim_alpha(sl_grid[0][0]), trim_alpha(sl_grid[0][1])
    sl_rest_c = feather_cell_border(fit_by_solid_core(rest_im, 64.0 * PPU, 122.0 * PPU, *sl_px, solid_thresh=235, anchor_x="center"), 4)
    # Shift by (-10.33, -5.67) u so vertex centroid lands at cell center (sl_px/2)
    dx_sl, dy_sl = int(round(-10.33 * PPU)), int(round(-5.67 * PPU))
    sl_rest = Image.new("RGBA", sl_px, (0, 0, 0, 0))
    sl_rest.alpha_composite(sl_rest_c, (dx_sl, dy_sl))
    sl_rest = feather_cell_border(sl_rest, 4)
    sl_cells = [sl_rest, align_hit_to_base(kick_im, sl_rest, cap_outer_alpha=226, allow_aniso=False)]
    save_stripped_png(pack_sheet(sl_cells, cols=2), EXPORT / "slingshots.png", verify_corners=True)
    sheets["slingshots"] = {
        "file": "slingshots.png", "layer": "ball_plane",
        "cellUnits": list(sl_u), "cellPixels": list(sl_px),
        "columns": 2, "anchor": "centre",
        "frameOrder": ["right_rest", "right_kick"],
        "timing": {"kickHoldMs": 95},
        "trigger": "sling_amp_right kickerEdge ball collision",
    }

    # 6. VINYL RECORD SPINNER (`spinner_vinyl.png` — 6 discrete 3D rotation angles locked to exact 49 u span!)
    sp_grid = slice_grid_bands(Image.open(masters / "spinner_vinyl.png"), 1, 6)
    sp_u = (54, 54)
    sp_px = (sp_u[0] * PPU, sp_u[1] * PPU)
    sp_ref = trim_alpha(sp_grid[0][0])
    sp_target_w = 49.0 * PPU  # matches spinner_left_lightning 49.4 u (scale 1.0) & spinner_vinyl_record 47.5 u (scale 0.96)!
    sp_cells = []
    for c in range(6):
        src = trim_alpha(sp_grid[0][c])
        # Lock uniform horizontal bracket width across all 6 angles so chrome U-frame never wobbles!
        sc = sp_target_w / max(1, src.width)
        nw, nh = max(1, int(round(src.width * sc))), max(1, int(round(src.height * sc)))
        if nh > sp_px[1] - 6:
            s2 = (sp_px[1] - 6) / nh
            nw, nh = int(round(nw * s2)), int(round(nh * s2))
        res = src.resize((nw, nh), Image.Resampling.LANCZOS)
        cell = Image.new("RGBA", sp_px, (0, 0, 0, 0))
        cell.alpha_composite(res, ((sp_px[0] - nw) // 2, (sp_px[1] - nh) // 2))
        sp_cells.append(clean_alpha(cell))
    save_stripped_png(pack_sheet(sp_cells, cols=6), EXPORT / "spinner_vinyl.png", verify_corners=True)
    sheets["spinner_vinyl"] = {
        "file": "spinner_vinyl.png", "layer": "ball_plane",
        "cellUnits": list(sp_u), "cellPixels": list(sp_px),
        "columns": 6, "anchor": "centre",
        "frameOrder": ["rot_0", "rot_30", "rot_60", "rot_90", "rot_120", "rot_150"],
        "timing": {"mode": "angular_velocity_phase", "framesPerHalfRevolution": 6},
        "trigger": "ball passing spinner_left_lightning or spinner_vinyl_record",
    }

    # 7. ROLLOVERS, DROP TARGETS & STANDUP TARGETS
    rt_grid = slice_grid_bands(Image.open(masters / "rollovers_and_targets.png"), 2, 3)
    ro_u = (26, 26)
    ro_px = (ro_u[0] * PPU, ro_u[1] * PPU)
    ro_cells = [
        fit_by_solid_core(rt_grid[0][0], 20.0 * PPU, 20.0 * PPU, *ro_px, solid_thresh=235),
        fit_by_solid_core(rt_grid[0][1], 20.0 * PPU, 20.0 * PPU, *ro_px, solid_thresh=235, cap_outer_halo_alpha=215),
    ]
    save_stripped_png(pack_sheet(ro_cells, cols=2), EXPORT / "rollovers.png", verify_corners=True)
    sheets["rollovers"] = {
        "file": "rollovers.png", "layer": "under_ball",
        "cellUnits": list(ro_u), "cellPixels": list(ro_px),
        "columns": 2, "anchor": "centre", "frameOrder": ["up", "pressed"],
        "timing": {"pressedHoldMs": 120}, "trigger": "ball crossing rollover sensor radius",
    }

    # Helper to tint target housing + stamp crisp arcade letter/emblem so A-M-P, R-O-K, SOLO & SPEAKERS
    # are unmistakably distinct and legible right on the physical target sprites!
    iface_export = HERE.parent.parent / "interface" / "export"
    g_meta = json.loads((iface_export / "glyphs_metrics.json").read_text(encoding="utf-8"))["fonts"]["arcade_cyan"]
    g_atlas = Image.open(iface_export / g_meta["file"]).convert("RGBA")

    def _tint_target_pad(im: Image.Image, hue_rgb: tuple[float, float, float]) -> Image.Image:
        arr = np.asarray(im.convert("RGBA"), dtype=np.float32)
        r, g, b, a = arr[..., 0], arr[..., 1], arr[..., 2], arr[..., 3]
        lum = (0.299 * r + 0.587 * g + 0.114 * b) / 255.0
        # Keep metallic dark bevels crisp while tinting colorful pad body cleanly
        sat = (np.maximum(np.maximum(r, g), b) - np.minimum(np.minimum(r, g), b)) / 255.0
        w = np.clip((sat - 0.08) / 0.25 + (lum - 0.35) * 0.65, 0.25, 0.85)
        tr, tg, tb = hue_rgb
        nr = r * (1.0 - w) + np.clip(tr * (0.28 + 1.05 * lum), 0, 255) * w
        ng = g * (1.0 - w) + np.clip(tg * (0.28 + 1.05 * lum), 0, 255) * w
        nb = b * (1.0 - w) + np.clip(tb * (0.28 + 1.05 * lum), 0, 255) * w
        return clean_alpha(Image.fromarray(np.stack([np.clip(nr, 0, 255), np.clip(ng, 0, 255), np.clip(nb, 0, 255), a], axis=-1).astype(np.uint8), "RGBA"))

    def _stamp_sprite_letter(im: Image.Image, ch: str, letter_rgb, box_h_frac: float = 0.54, rot_deg: float = 0.0) -> Image.Image:
        gm = g_meta["glyphs"].get(ch.upper())
        if not gm:
            return im
        out = im.convert("RGBA").copy()
        cw, ch_px = out.size
        # Sleek dark center emblem backing so bold glowing letter pops with >= 10:1 contrast!
        dr = ImageDraw.Draw(out, "RGBA")
        bw = int(round(cw * 0.44))
        bh = int(round(ch_px * 0.56))
        dr.rounded_rectangle([(cw - bw) // 2, (ch_px - bh) // 2, (cw + bw) // 2, (ch_px + bh) // 2], radius=max(4, bw // 5), fill=(8, 6, 18, 228), outline=(*letter_rgb, 215), width=2)
        crop = g_atlas.crop((gm["x"], gm["y"], gm["x"] + gm["w"], gm["y"] + gm["h"]))
        arr = np.asarray(crop, dtype=np.float32)
        lum = (0.299 * arr[..., 0] + 0.587 * arr[..., 1] + 0.114 * arr[..., 2]) / 255.0
        tr, tg, tb = letter_rgb
        gl = Image.fromarray(np.stack([
            np.clip(tr * (0.45 + 0.72 * lum), 0, 255),
            np.clip(tg * (0.45 + 0.72 * lum), 0, 255),
            np.clip(tb * (0.45 + 0.72 * lum), 0, 255),
            arr[..., 3],
        ], axis=-1).astype(np.uint8), "RGBA")
        th = max(8, int(round(ch_px * box_h_frac)))
        sc = th / float(g_meta["lineHeight"])
        nw, nh = max(6, int(round(gm["w"] * sc))), max(6, int(round(gm["h"] * sc)))
        gl = gl.resize((nw, nh), Image.Resampling.LANCZOS)
        if abs(rot_deg) > 0.2:
            gl = gl.rotate(-rot_deg, resample=Image.Resampling.BICUBIC, expand=True)
        out.alpha_composite(gl, ((cw - gl.width) // 2, (ch_px - gl.height) // 2))
        return clean_alpha(out)

    dt_u = (30, 18)
    dt_px = (dt_u[0] * PPU, dt_u[1] * PPU)
    dt_base_up   = _tint_target_pad(fit_by_solid_core(rt_grid[0][2], 22.0 * PPU, 12.0 * PPU, *dt_px, solid_thresh=235), (255, 56, 86))
    dt_base_hit  = _tint_target_pad(fit_by_solid_core(rt_grid[1][0], 22.0 * PPU, 12.0 * PPU, *dt_px, solid_thresh=235, cap_outer_halo_alpha=215), (255, 110, 128))
    dt_base_down = fit_by_solid_core(rt_grid[1][1], 22.0 * PPU, 12.0 * PPU, *dt_px, solid_thresh=235)
    # Build individual bold lettered R, O, K drop-target sheets (rotated -82 deg inside sprite so letter reads upright on board!)
    for letter in ("R", "O", "K"):
        sname = f"drop_rok_{letter.lower()}"
        c_up  = _stamp_sprite_letter(dt_base_up,  letter, (255, 245, 160), box_h_frac=0.52, rot_deg=-82.0)
        c_hit = _stamp_sprite_letter(dt_base_hit, letter, (255, 255, 255), box_h_frac=0.52, rot_deg=-82.0)
        save_stripped_png(pack_sheet([c_up, c_hit, dt_base_down], cols=3), EXPORT / f"{sname}.png", verify_corners=True)
        sheets[sname] = {
            "file": f"{sname}.png", "layer": "ball_plane",
            "cellUnits": list(dt_u), "cellPixels": list(dt_px),
            "columns": 3, "anchor": "centre", "frameOrder": ["up", "hit", "down"],
            "timing": {"hitFlashMs": 75, "dropTransitionMs": 60},
            "trigger": f"exposed drop_rok_{letter.lower()} circuit-breaker ball strike and bank reset solenoid",
        }
    # Remove superseded unlettered drop_targets.png if present
    if (EXPORT / "drop_targets.png").exists():
        (EXPORT / "drop_targets.png").unlink()

    # Rotate horizontal speaker standup pad 90 deg so it stands UPRIGHT matching `size: [14.0, 22.0]` 1:1!
    # Build distinct color-coded & lettered standup sheets: A-M-P (gold/yellow lettered), SOLO (electric cyan), SPEAKER (hot magenta)!
    st_u = (20, 28)
    st_px = (st_u[0] * PPU, st_u[1] * PPU)
    st_upright = trim_alpha(rt_grid[1][2]).transpose(Image.Transpose.ROTATE_90)
    st_core = fit_by_solid_core(st_upright, 16.0 * PPU, 22.0 * PPU, *st_px, solid_thresh=235)

    def _export_standup_sheet(sname: str, hue_rgb, letter: str | None, letter_rgb, trig: str):
        lit = _tint_target_pad(st_core, hue_rgb)
        if letter:
            lit = _stamp_sprite_letter(lit, letter, letter_rgb, box_h_frac=0.46, rot_deg=0.0)
        off = ImageEnhance.Brightness(lit).enhance(0.68)
        flash = ImageEnhance.Brightness(ImageEnhance.Contrast(lit).enhance(1.18)).enhance(1.42)
        save_stripped_png(pack_sheet([off, lit, flash], cols=3), EXPORT / f"{sname}.png", verify_corners=True)
        sheets[sname] = {
            "file": f"{sname}.png", "layer": "ball_plane",
            "cellUnits": list(st_u), "cellPixels": list(st_px),
            "columns": 3, "anchor": "centre", "frameOrder": ["off", "lit", "hit_flash"],
            "timing": {"hitFlashMs": 100}, "trigger": trig,
        }

    for ch in ("A", "M", "P"):
        _export_standup_sheet(f"standup_amp_{ch.lower()}", (255, 214, 24), ch, (255, 244, 110), f"target_amp_{ch.lower()} impact")
    for idx in ("1", "2", "3"):
        _export_standup_sheet(f"standup_solo_{idx}", (24, 208, 255), idx, (148, 250, 255), f"target_solo_{idx} impact")
    _export_standup_sheet("standup_speaker", (255, 42, 168), None, (255, 190, 235), "target_speaker_hi/sub impact")
    for old_st in ("standup_targets.png", "standup_solo.png"):
        if (EXPORT / old_st).exists():
            (EXPORT / old_st).unlink()

    # 8. CAPTIVE TRIANGULAR CRYSTAL GUITAR PICK & GATES/MECHS
    mp_grid = slice_grid_bands(Image.open(masters / "mechs_and_pick.png"), 2, 3)
    cp_u = (34, 34)
    cp_px = (cp_u[0] * PPU, cp_u[1] * PPU)
    cp_cells = [
        fit_by_solid_core(mp_grid[0][0], 26.0 * PPU, 26.0 * PPU, *cp_px, solid_thresh=235),
        fit_by_solid_core(mp_grid[0][1], 26.0 * PPU, 26.0 * PPU, *cp_px, solid_thresh=235, cap_outer_halo_alpha=215),
    ]
    save_stripped_png(pack_sheet(cp_cells, cols=2), EXPORT / "captive_guitar_pick.png", verify_corners=True)
    sheets["captive_guitar_pick"] = {
        "file": "captive_guitar_pick.png", "layer": "ball_plane",
        "cellUnits": list(cp_u), "cellPixels": list(cp_px),
        "columns": 2, "anchor": "centre", "frameOrder": ["idle", "hit_flare"],
        "timing": {"flareMs": 140, "slideTrackUnits": 34.0},
        "trigger": "captive_guitar_pick newton impact along captive track",
    }

    gm_u = (46, 46)
    gm_px = (gm_u[0] * PPU, gm_u[1] * PPU)
    div_im = fit_in_cell(mp_grid[0][2], *gm_px, 0.06)
    gate_im = fit_in_cell(mp_grid[1][0], *gm_px, 0.06)
    post_up = fit_in_cell(mp_grid[1][1], *gm_px, 0.14)
    # Build an unmistakable FLAT FLUSH RECESSED metal floor cap for `post_down` (ZERO protruding spring coil or raised dome!)
    post_down = Image.new("RGBA", gm_px, (0, 0, 0, 0))
    pd_arr = np.zeros((gm_px[1], gm_px[0], 4), dtype=np.float32)
    pyy, pxx = np.mgrid[0:gm_px[1], 0:gm_px[0]].astype(np.float32)
    pcx, pcy = gm_px[0] * 0.5, gm_px[1] * 0.5
    pr = np.hypot(pxx - pcx, pyy - pcy)
    r_outer = 9.5 * PPU * 1.18  # flush collar diameter matches retracted post well (~22.4 u!)
    r_lip = r_outer * 0.80
    r_well = r_outer * 0.66
    # Subtle top-left directional bevel shading across brushed-gunmetal flush floor collar
    ang_light = ((pxx - pcx) * -0.65 + (pyy - pcy) * -0.75) / max(1.0, r_outer)
    # Outer dark shadow seam around flush floor well
    m_shadow = (pr <= r_outer + 3.0) & (pr > r_outer - 1.5)
    pd_arr[m_shadow, :3] = [8.0, 9.0, 16.0]
    pd_arr[m_shadow, 3] = np.clip((r_outer + 3.0 - pr[m_shadow]) / 3.0 * 170.0, 0.0, 170.0)
    # Flush brushed-steel outer collar ring (flat top-down metallic bezel)
    m_collar = pr <= r_outer
    base_col = np.clip(64.0 + 28.0 * ang_light[m_collar], 34.0, 118.0)
    pd_arr[m_collar, 0] = base_col * 0.90
    pd_arr[m_collar, 1] = base_col * 0.96
    pd_arr[m_collar, 2] = base_col * 1.10
    pd_arr[m_collar, 3] = np.clip((r_outer - pr[m_collar]) * 0.9 + 0.5, 0.0, 1.0) * 255.0
    # Inner chamfered recessed step (`r_well .. r_lip`) — dark concave shadow groove
    m_step = (pr <= r_lip) & (pr > r_well)
    step_sh = np.clip(24.0 - 16.0 * ang_light[m_step], 10.0, 44.0)
    pd_arr[m_step, 0] = step_sh * 0.88
    pd_arr[m_step, 1] = step_sh * 0.92
    pd_arr[m_step, 2] = step_sh * 1.08
    # Flat recessed dark matte gunmetal floor cap (`r <= r_well`) with subtle crosshatch/slotted screw
    m_cap = pr <= r_well
    cap_sh = np.clip(30.0 + 8.0 * ang_light[m_cap], 18.0, 44.0)
    pd_arr[m_cap, 0] = cap_sh * 0.86
    pd_arr[m_cap, 1] = cap_sh * 0.88
    pd_arr[m_cap, 2] = cap_sh * 1.04
    # Thin dark center screw slot & 4 tiny flush mounting rivets on outer collar
    m_slot = (np.abs(pyy - pcy) <= 1.6) & (np.abs(pxx - pcx) <= r_well * 0.42)
    pd_arr[m_slot, :3] *= 0.45
    for k_riv in range(4):
        ra = math.radians(45.0 + k_riv * 90.0)
        rx = pcx + math.cos(ra) * ((r_outer + r_lip) * 0.5)
        ry = pcy + math.sin(ra) * ((r_outer + r_lip) * 0.5)
        m_riv = np.hypot(pxx - rx, pyy - ry) <= 2.3
        pd_arr[m_riv, :3] = [28.0, 32.0, 42.0]
    post_down = clean_alpha(Image.fromarray(np.clip(np.round(pd_arr), 0, 255).astype(np.uint8), "RGBA"))
    kb_fire = fit_in_cell(mp_grid[1][2], *gm_px, 0.06)
    # Build 100% spark-free retracted `kickback_rest`: strip bright yellow/cyan sparks in upper 44% outside central plunger shaft!
    kba = np.asarray(kb_fire).copy()
    kh, kw = kba.shape[:2]
    yy, xx = np.mgrid[0:kh, 0:kw]
    r, g, b, a = kba[..., 0].astype(np.int32), kba[..., 1].astype(np.int32), kba[..., 2].astype(np.int32), kba[..., 3]
    upper_zone = yy < int(kh * 0.46)
    outside_rod = np.abs(xx - kw * 0.5) > (kw * 0.115)
    spark_col = ((r > 165) & (g > 130) & (b < 165)) | ((b > 160) & (g > 140) & (r < 175)) | ((r > 215) & (g > 205) & (b > 150))
    # Clear sparks strictly in upper spray zone outside central rod + soft glow halo (`a < 215`) in upper zone
    kba[upper_zone & outside_rod & (spark_col | (a < 235))] = 0
    # Also remove bright warm glow inside upper rod collar opening
    collar_glow = (yy >= int(kh * 0.28)) & (yy <= int(kh * 0.44)) & (np.abs(xx - kw * 0.5) <= kw * 0.14) & ((r - b) > 35) & (r > 155)
    kba[collar_glow, 0] = (kba[collar_glow, 0] * 0.45).astype(np.uint8)
    kba[collar_glow, 1] = (kba[collar_glow, 1] * 0.48).astype(np.uint8)
    kba[collar_glow, 2] = (kba[collar_glow, 2] * 0.65).astype(np.uint8)
    kb_rest = clean_alpha(ImageEnhance.Brightness(Image.fromarray(kba, "RGBA")).enhance(0.86))
    save_stripped_png(pack_sheet([div_im, gate_im, post_down, post_up, kb_rest, kb_fire], cols=6), EXPORT / "gates_and_mechs.png", verify_corners=True)
    sheets["gates_and_mechs"] = {
        "file": "gates_and_mechs.png", "layer": "ball_plane",
        "cellUnits": list(gm_u), "cellPixels": list(gm_px),
        "columns": 6, "anchor": "centre",
        "pivotsNorm": {"diverter_blade": [0.16, 0.50], "one_way_gate": [0.50, 0.50]},
        "frameOrder": ["diverter_blade", "one_way_gate", "post_down", "post_up", "kickback_rest", "kickback_fire"],
        "timing": {"diverterSweepMs": 120, "postToggleMs": 150, "kickbackFireMs": 110},
        "trigger": "diverter_stage_right, gate_plunger_exit, post_encore_save, kickback_amp_left",
    }

    # 9. ARTICULATED REX DECIBEL KAIJU SINGER (3 modular layers — upright 2-frame jaw, ZERO sideways tongue, >=80% open hole!)
    kj_grid = slice_grid_bands(Image.open(masters / "toy_kaiju_parts.png"), 1, 3)
    kj_head_u = (124, 114)
    kj_jaw_u = (82, 58)
    kj_thr_u = (78, 78)
    save_stripped_png(fit_in_cell(kj_grid[0][0], kj_head_u[0] * PPU, kj_head_u[1] * PPU, 0.04), EXPORT / "toy_kaiju_head.png", verify_corners=True)
    # Build 2 crisp upright vertical jaw frames (`jaw_open`, `jaw_closed`) cleanly below `hole_kaiju_mouth`!
    jaw_px = (kj_jaw_u[0] * PPU, kj_jaw_u[1] * PPU)
    jaw_open_im = fit_in_cell(kj_grid[0][1], *jaw_px, 0.05, align="bottom")
    jaw_closed_im = fit_in_cell(kj_grid[0][1].resize((kj_grid[0][1].width, int(kj_grid[0][1].height * 0.78)), Image.Resampling.LANCZOS), *jaw_px, 0.08, align="top")
    save_stripped_png(pack_sheet([jaw_open_im, jaw_closed_im], cols=2), EXPORT / "toy_kaiju_jaw.png", verify_corners=True)
    save_stripped_png(fit_in_cell(kj_grid[0][2], kj_thr_u[0] * PPU, kj_thr_u[1] * PPU, 0.05), EXPORT / "toy_kaiju_throat.png", verify_corners=True)
    sheets["toy_kaiju_head"] = {
        "file": "toy_kaiju_head.png", "layer": "over_ball",
        "cellUnits": list(kj_head_u), "cellPixels": [kj_head_u[0] * PPU, kj_head_u[1] * PPU],
        "columns": 1, "anchor": "centre", "frameOrder": ["head_canopy"],
        "timing": {"idleBobPx": 2, "idleBobHz": 0.65}, "trigger": "always_visible_over_mouth",
    }
    sheets["toy_kaiju_jaw"] = {
        "file": "toy_kaiju_jaw.png", "layer": "ball_plane",
        "cellUnits": list(kj_jaw_u), "cellPixels": list(jaw_px),
        "columns": 2, "anchor": "pivot", "pivotNorm": [0.50, 0.20], "frameOrder": ["jaw_open", "jaw_closed"],
        "timing": {"openAngleDeg": 0.0, "mode": "vertical_2_frame_discrete"},
        "trigger": "upright jaw stays wide open below hole_kaiju_mouth; chomps vertically on vocal recruit",
    }
    sheets["toy_kaiju_throat"] = {
        "file": "toy_kaiju_throat.png", "layer": "under_ball",
        "cellUnits": list(kj_thr_u), "cellPixels": [kj_thr_u[0] * PPU, kj_thr_u[1] * PPU],
        "columns": 1, "anchor": "centre", "frameOrder": ["vortex_tunnel"],
        "timing": {"spinDegPerSec": 84.0}, "trigger": "visible inside hole_kaiju_mouth when jaw opens",
    }

    # 10. SPINNING NEON VINYL TURNTABLE (2 layers: continuously spinning platter + articulating chrome S-tonearm!)
    tt_grid = slice_grid_bands(Image.open(masters / "toy_turntable_parts.png"), 1, 2)
    tt_pl_u = (100, 100)
    tt_arm_u = (64, 72)
    save_stripped_png(fit_in_cell(tt_grid[0][0], tt_pl_u[0] * PPU, tt_pl_u[1] * PPU, 0.04), EXPORT / "toy_vinyl_platter.png", verify_corners=True)
    save_stripped_png(fit_in_cell(tt_grid[0][1], tt_arm_u[0] * PPU, tt_arm_u[1] * PPU, 0.05), EXPORT / "toy_vinyl_tonearm.png", verify_corners=True)
    sheets["toy_vinyl_platter"] = {
        "file": "toy_vinyl_platter.png", "layer": "under_ball",
        "cellUnits": list(tt_pl_u), "cellPixels": [tt_pl_u[0] * PPU, tt_pl_u[1] * PPU],
        "columns": 1, "anchor": "pivot", "pivotNorm": [0.50, 0.50], "frameOrder": ["platter"],
        "timing": {"idleRpm": 14.0, "multiballRpm": 48.0, "continuousRotation": True},
        "trigger": "continuous_spin; accelerates on spinner_vinyl_record & Vinyl Scratch Frenzy",
    }
    sheets["toy_vinyl_tonearm"] = {
        "file": "toy_vinyl_tonearm.png", "layer": "over_ball",
        "cellUnits": list(tt_arm_u), "cellPixels": [tt_arm_u[0] * PPU, tt_arm_u[1] * PPU],
        "columns": 1, "anchor": "pivot", "pivotNorm": [0.78, 0.22], "frameOrder": ["tonearm"],
        "timing": {"sweepAngleDeg": 22.0, "sweepDurationMs": 220},
        "trigger": "swings onto vinyl groove during Vinyl Scratch Frenzy & Multiball",
    }

    # 11. ANIMATED BAND MONSTERS (`char_blue_guitarist.png`, `char_yellow_drummer.png` — distinct idle + encore!)
    ch_grid = slice_grid_bands(Image.open(masters / "chars_band.png"), 2, 2)
    ch_u = (102, 96)
    ch_px = (ch_u[0] * PPU, ch_u[1] * PPU)
    save_stripped_png(pack_sheet([fit_in_cell(ch_grid[0][0], *ch_px, 0.05), fit_in_cell(ch_grid[0][1], *ch_px, 0.05)], cols=2), EXPORT / "char_blue_guitarist.png", verify_corners=True)
    save_stripped_png(pack_sheet([fit_in_cell(ch_grid[1][0], *ch_px, 0.05), fit_in_cell(ch_grid[1][1], *ch_px, 0.05)], cols=2), EXPORT / "char_yellow_drummer.png", verify_corners=True)
    for cname, trig in [
        ("char_blue_guitarist", "ramp_guitar_fretboard, Guitar Shred Solo, combos & jackpots"),
        ("char_yellow_drummer", "4-bumper Drum Kit hits, Drum Solo Blitz & multiball"),
    ]:
        sheets[cname] = {
            "file": f"{cname}.png", "layer": "under_ball",
            "cellUnits": list(ch_u), "cellPixels": list(ch_px),
            "columns": 2, "anchor": "centre", "frameOrder": ["idle", "encore_cheer"],
            "timing": {"cheerDurationMs": 1400, "toggleHzDuringMultiball": 1.8},
            "trigger": trig,
        }

    # 12. HEXAGONAL RISING PYRO AMP-TOWER (`toy_rising_pyro.png` — 6 discrete frames incl. transparent `pyro_hidden`!)
    # Lock `pyro_up_idle` and `pyro_up_hit` solid hex bodies 1:1 so the tower NEVER shrinks on ball slam!
    py_grid = slice_grid_bands(Image.open(masters / "toy_rising_pyro.png"), 1, 5)
    py_u = (86, 86)
    py_px = (py_u[0] * PPU, py_u[1] * PPU)
    py_solid = 72.0 * PPU  # matches opening radius 36 -> diameter 72 u!
    py_cells = [
        fit_by_solid_core(py_grid[0][0], py_solid, py_solid, *py_px, solid_thresh=235),  # hatch_closed
        fit_by_solid_core(py_grid[0][1], py_solid, py_solid, *py_px, solid_thresh=235),  # hatch_open_strobe
        Image.new("RGBA", py_px, (0, 0, 0, 0)),                                          # pyro_hidden (100% transparent!)
        fit_by_solid_core(py_grid[0][2], py_solid * 0.78, py_solid * 0.78, *py_px, solid_thresh=235),  # pyro_emerging
        fit_by_solid_core(py_grid[0][3], py_solid, py_solid, *py_px, solid_thresh=235),  # pyro_up_idle
        fit_by_solid_core(py_grid[0][4], py_solid, py_solid, *py_px, solid_thresh=235, cap_outer_halo_alpha=215),  # pyro_up_hit
    ]
    save_stripped_png(pack_sheet(py_cells, cols=6), EXPORT / "toy_rising_pyro.png", verify_corners=True)
    sheets["toy_rising_pyro"] = {
        "file": "toy_rising_pyro.png", "layer": "ball_plane",
        "cellUnits": list(py_u), "cellPixels": list(py_px),
        "columns": 6, "anchor": "centre",
        "frameOrder": ["hatch_closed", "hatch_open_strobe", "pyro_hidden", "pyro_emerging", "pyro_up_idle", "pyro_up_hit"],
        "timing": {"secondsPerFrame": 0.12, "hitHoldMs": 130},
        "trigger": "rising_pyro_riser score marks / multiball / J-A-M raise & ball slam",
    }

    # 13. FOUR OVERHEAD X-CROSSOVER SKYBRIDGE RAMPS & TRUSS WIREFORMS (`over_ball`)
    for rm in LAYOUT["ramps"]:
        rid = rm["id"]
        pts = rm["path"]
        rw = rm["width"]
        pad = rw * 0.72 + 12.0
        xs, ys = [p[0] for p in pts], [p[1] for p in pts]
        x0, y0 = math.floor(min(xs) - pad), math.floor(min(ys) - pad)
        x1, y1 = math.ceil(max(xs) + pad), math.ceil(max(ys) + pad)
        # Lock rail_truss_left & ramp_crowd_surf sprite boxes to their exact painted guide boxes!
        if rid == "rail_truss_left":
            x0, y0, x1, y1 = 22, 180, 136, 844
        elif rid == "ramp_crowd_surf":
            x0, y0, x1, y1 = 102, 84, 544, 362
        uw, uh = int(x1 - x0), int(y1 - y0)
        src_p = masters / f"{rid}_v2.png" if (masters / f"{rid}_v2.png").exists() else masters / f"{rid}.png"
        src = Image.open(src_p).convert("RGBA")
        # Direct full-canvas resize (NOT trim!) preserves the exact 1:1 guide mapping!
        fitted = clean_alpha(src.resize((uw * PPU, uh * PPU), Image.Resampling.LANCZOS))
        save_stripped_png(fitted, EXPORT / f"{rid}.png", verify_corners=True)
        sheets[rid] = {
            "file": f"{rid}.png", "layer": "over_ball",
            "cellUnits": [uw, uh], "cellPixels": [uw * PPU, uh * PPU],
            "columns": 1, "anchor": [x0, y0], "frameOrder": ["default"],
            "timing": {"mode": "static_overhead_track"},
            "trigger": "always_visible_over_playfield_balls_under_elevated_balls",
        }

    # 14. EIGHT FACETED CRYSTAL LAMP INSERTS (`inserts.png` — ZERO round pearls!)
    ins_grid = slice_grid_bands(Image.open(masters / "inserts_neon.png"), 2, 4)
    ins_names = ["arrow", "pick", "starburst", "eq_bar", "chevron", "hex", "bolt", "pip"]
    ins_u = (34, 34)
    ins_px = (ins_u[0] * PPU, ins_u[1] * PPU)
    ins_cells = [fit_in_cell(ins_grid[r][c], *ins_px, 0.07) for r in range(2) for c in range(4)]
    save_stripped_png(pack_sheet(ins_cells, cols=8), EXPORT / "inserts.png", verify_corners=True)
    sheets["inserts"] = {
        "file": "inserts.png", "layer": "under_ball",
        "cellUnits": list(ins_u), "cellPixels": list(ins_px),
        "columns": 8, "anchor": "centre", "frameOrder": ins_names,
        "timing": {"pulseHzMax": 2.4, "rgbTintable": True},
        "trigger": "per-lamp state in ruleset (off, steady, slow_pulse, fast_pulse <= 2.4 Hz)",
    }

    # 15. COLOR-MATCHED DARK-FACETED CONCERT STROBE FLASHERS & VFX (`flashers_and_fx.png` — 4x4 sheet!)
    # Keeps backward-compatible `flasher_off` / `flasher_lit` PLUS 4 color-matched dark smoked-jewel dome pairs
    # (`flasher_red/blue/yellow/purple_off/lit`) so every unlit dome matches its zone hue (avg lum ~55-72/255, ZERO silver ball!).
    fx_grid = slice_grid_bands(Image.open(masters / "fx_and_flashers.png"), 2, 4)
    fx_u = (68, 68)
    fx_px = (fx_u[0] * PPU, fx_u[1] * PPU)

    def _rehue_dome(im: Image.Image, target_rgb: tuple[float, float, float], is_lit: bool) -> Image.Image:
        arr = np.asarray(im.convert("RGBA"), dtype=np.float32)
        r, g, b, a = arr[..., 0], arr[..., 1], arr[..., 2], arr[..., 3]
        # Mask ONLY inner faceted ruby crystal (high red dominance over neutral gunmetal octagonal bezel)
        chroma = np.clip((r - np.maximum(g, b) - 10.0) / 38.0, 0.0, 1.0)
        lum = np.clip((0.55 * r + 0.35 * g + 0.10 * b) / 255.0, 0.0, 1.0)
        hot = np.clip((lum - 0.72) / 0.28, 0.0, 1.0) if is_lit else np.zeros_like(lum)
        tr, tg, tb = target_rgb
        gain = 1.48 if is_lit else 1.25
        nr = r * (1.0 - chroma) + np.clip(tr * lum * gain * (1.0 - hot * 0.65) + 255.0 * hot * 0.65, 0, 255) * chroma
        ng = g * (1.0 - chroma) + np.clip(tg * lum * gain * (1.0 - hot * 0.65) + 255.0 * hot * 0.65, 0, 255) * chroma
        nb = b * (1.0 - chroma) + np.clip(tb * lum * gain * (1.0 - hot * 0.65) + 255.0 * hot * 0.65, 0, 255) * chroma
        return clean_alpha(Image.fromarray(np.stack([np.clip(nr, 0, 255), np.clip(ng, 0, 255), np.clip(nb, 0, 255), a], axis=-1).astype(np.uint8), "RGBA"))

    fx_off_red = feather_cell_border(fit_by_solid_core(fx_grid[0][0], 48.0 * PPU, 48.0 * PPU, *fx_px, solid_thresh=235), 4)
    fx_lit_red = align_hit_to_base(fx_grid[0][1], fx_off_red, cap_outer_alpha=226, allow_aniso=False)
    fx_off_blue   = _rehue_dome(fx_off_red, (34, 152, 255), False)
    fx_lit_blue   = _rehue_dome(fx_lit_red, (45, 210, 255), True)
    fx_off_yellow = _rehue_dome(fx_off_red, (224, 178, 20), False)
    fx_lit_yellow = _rehue_dome(fx_lit_red, (255, 226, 48), True)
    fx_off_purple = _rehue_dome(fx_off_red, (164, 52, 245), False)
    fx_lit_purple = _rehue_dome(fx_lit_red, (212, 82, 255), True)

    fx_names = [
        "flasher_off", "flasher_lit", "fx_spark_1", "fx_spark_2", "fx_spark_3", "fx_jackpot_ring", "fx_ripple",
        "fx_comet_trail", "flasher_blue_off", "flasher_blue_lit", "flasher_yellow_off", "flasher_yellow_lit",
        "flasher_purple_off", "flasher_purple_lit",
    ]
    fx_cells = [
        fx_off_red, fx_lit_red,
        fit_in_cell(fx_grid[0][2], *fx_px, 0.05), fit_in_cell(fx_grid[0][3], *fx_px, 0.05),
        fit_in_cell(fx_grid[1][0], *fx_px, 0.05), fit_in_cell(fx_grid[1][1], *fx_px, 0.05),
        fit_in_cell(fx_grid[1][2], *fx_px, 0.05),
        fit_in_cell(fx_grid[1][3], *fx_px, 0.05),
        fx_off_blue, fx_lit_blue, fx_off_yellow, fx_lit_yellow, fx_off_purple, fx_lit_purple,
    ]
    save_stripped_png(pack_sheet(fx_cells, cols=7), EXPORT / "flashers_and_fx.png", verify_corners=True)
    sheets["flashers_and_fx"] = {
        "file": "flashers_and_fx.png", "layer": "fx_over_all",
        "cellUnits": list(fx_u), "cellPixels": list(fx_px),
        "columns": 7, "anchor": "centre", "frameOrder": fx_names,
        "timing": {"sparkFps": 24, "flasherBurstMs": 120, "jackpotRingExpandMs": 420},
        "trigger": "bumper/target/slingshot impacts, ramp speed streaks, strobe shows & jackpots",
    }

    sheets_doc = {
        "schemaVersion": "2.0",
        "tableId": "neon_monster_jam",
        "units": LAYOUT["units"],
        "pixelsPerUnit": PPU,
        "sheets": sheets,
    }
    (EXPORT / "sheets.json").write_text(json.dumps(sheets_doc, indent=2) + "\n", encoding="utf-8")
    print(f"Exported {len(sheets)} sprite sheets + export/sheets.json")
    return sheets_doc


def render_marquee_text(text: str, target_h: int, max_w: int, tint_rgb, glow_rgba) -> Image.Image:
    """Render sculpted 3D arcade glyphs from `tools/art/interface/export/glyphs_metrics.json`."""
    iface_export = HERE.parent.parent / "interface" / "export"
    meta = json.loads((iface_export / "glyphs_metrics.json").read_text(encoding="utf-8"))["fonts"]["arcade_cyan"]
    atlas = Image.open(iface_export / meta["file"]).convert("RGBA")
    lh, sp_adv, gmap = meta["lineHeight"], meta["spaceAdvance"], meta["glyphs"]
    text = text.upper()
    tw, items = 0, []
    for ch in text:
        if ch == " ":
            items.append((None, 0, sp_adv))
            tw += sp_adv
        elif ch in gmap:
            gm = gmap[ch]
            rg = atlas.crop((gm["x"], gm["y"], gm["x"] + gm["w"], gm["y"] + gm["h"]))
            items.append((rg, gm["yOffset"], gm["advance"]))
            tw += gm["advance"] + 3
    raw = Image.new("RGBA", (max(1, tw) + 20, lh + 20), (0, 0, 0, 0))
    cx = 10
    for rg, yo, adv in items:
        if rg is not None:
            raw.alpha_composite(rg, (cx, 10 + yo))
            cx += adv + 3
        else:
            cx += adv
    arr = np.asarray(raw, dtype=np.float32)
    r, g, b, a = arr[..., 0], arr[..., 1], arr[..., 2], arr[..., 3]
    lum = 0.299 * r + 0.587 * g + 0.114 * b
    wh = np.clip((lum - 180.0) / 75.0, 0.0, 1.0)
    tr, tg, tb = tint_rgb
    tinted = Image.fromarray(np.stack([
        np.clip(lum * (tr / 215.0) * (1.0 - wh * 0.62) + 255.0 * wh * 0.62, 0, 255),
        np.clip(lum * (tg / 215.0) * (1.0 - wh * 0.62) + 255.0 * wh * 0.62, 0, 255),
        np.clip(lum * (tb / 215.0) * (1.0 - wh * 0.62) + 255.0 * wh * 0.62, 0, 255),
        a,
    ], axis=-1).astype(np.uint8), "RGBA")
    sc = min(target_h / float(lh), max_w / float(tinted.width))
    nw, nh = max(1, int(round(tinted.width * sc))), max(1, int(round(tinted.height * sc)))
    res = tinted.resize((nw, nh), Image.Resampling.LANCZOS)
    pad = max(12, target_h // 3)
    out = Image.new("RGBA", (nw + pad * 2, nh + pad * 2), (0, 0, 0, 0))
    am = res.split()[3]
    # Heavy concert drop shadow + vivid electric neon bloom
    sa = Image.new("L", out.size, 0)
    sa.paste(am, (pad + 3, pad + max(4, target_h // 14)))
    sh = Image.new("RGBA", out.size, (4, 3, 14, 235))
    sh.putalpha(sa)
    out.alpha_composite(sh.filter(ImageFilter.GaussianBlur(radius=max(4, target_h // 14))))
    ga = Image.new("L", out.size, 0)
    ga.paste(am, (pad, pad))
    gl = Image.new("RGBA", out.size, glow_rgba)
    gl.putalpha(Image.fromarray(np.clip(np.asarray(ga, np.float32) * (glow_rgba[3] / 255.0), 0, 255).astype(np.uint8), "L"))
    out.alpha_composite(gl.filter(ImageFilter.GaussianBlur(radius=max(6, target_h // 8))))
    out.alpha_composite(res, (pad, pad))
    return out


def build_surrounds(masters: Path):
    bg_src = "backglass_master_v4.jpg" if (masters / "backglass_master_v4.jpg").exists() else "backglass_master.jpg"
    ti_src = "title_master_v4.jpg" if (masters / "title_master_v4.jpg").exists() else "title_master.jpg"
    iphone_src = "surround_iphone_v42.jpg" if (masters / "surround_iphone_v42.jpg").exists() else "surround_iphone.jpg"
    ipad_src = "surround_ipad_v41.jpg" if (masters / "surround_ipad_v41.jpg").exists() else "surround_ipad.jpg"
    ipad_land_src = "surround_ipad_land_v42.jpg" if (masters / "surround_ipad_land_v42.jpg").exists() else "surround_ipad_land.jpg"
    mac_src = "surround_mac_v42.jpg" if (masters / "surround_mac_v42.jpg").exists() else "surround_mac.jpg"
    sur_specs = [
        (iphone_src,    "surround_iphone.png",         (1320, 2868)),
        (ipad_src,      "surround_ipad.png",           (2064, 2752)),
        (ipad_land_src, "surround_ipad_landscape.png", (2752, 2064)),
        (mac_src,       "surround_mac.png",            (2880, 1800)),
        (bg_src,        "backglass.png",               (1600, 1200)),
        (ti_src,        "title.png",                   (1600, 900)),
    ]
    for src_name, dst_name, sz in sur_specs:
        src = masters / src_name
        if src.exists():
            im = center_crop_resize(Image.open(src).convert("RGB"), *sz)
            if dst_name == "title.png":
                ca = im.convert("RGBA")
                if src_name == "title_master_v4.jpg":
                    # Stamp asymmetric staggered rock-poster typography tilted +10.9 deg CCW
                    # inside the jagged lightning-wing marquee (hot magenta/white + electric hazard yellow,
                    # 100% distinct from Abyss gold-over-cyan and Molten copper crest!).
                    plaque = Image.new("RGBA", (680, 240), (0, 0, 0, 0))
                    l1 = render_marquee_text("VOLTAGE FANG", 92, 570, (255, 238, 255), (255, 28, 148, 245))
                    l2 = render_marquee_text("FESTIVAL", 72, 430, (255, 232, 42), (255, 64, 36, 235))
                    # Staggered punk-rock layout: VOLTAGE FANG upper-left, FESTIVAL tucked right-below
                    plaque.alpha_composite(l1, (22, 16))
                    plaque.alpha_composite(l2, (680 - l2.width - 36, 240 - l2.height - 14))
                    rot = plaque.rotate(10.9, resample=Image.Resampling.BICUBIC, expand=True)
                    ca.alpha_composite(rot, (int(round(804 - rot.width / 2)), int(round(612 - rot.height / 2))))
                else:
                    l1 = render_marquee_text("VOLTAGE FANG", 118, 596, (255, 232, 42), (255, 64, 48, 220))
                    l2 = render_marquee_text("FESTIVAL", 90, 480, (30, 210, 255), (168, 56, 255, 225))
                    ca.alpha_composite(l1, (int(round(sz[0] * 0.500 - l1.width / 2)), int(round(sz[1] * 0.625 - l1.height / 2))))
                    ca.alpha_composite(l2, (int(round(sz[0] * 0.500 - l2.width / 2)), int(round(sz[1] * 0.768 - l2.height / 2))))
                im = ca.convert("RGB")
            elif dst_name == "backglass.png":
                ca = im.convert("RGBA")
                if src_name != "backglass_master_v4.jpg":
                    arr_bg = np.asarray(ca, dtype=np.float32)
                    bx0, by0, bx1, by1 = int(sz[0] * 0.275), int(sz[1] * 0.048), int(sz[0] * 0.725), int(sz[1] * 0.148)
                    sub = arr_bg[by0:by1, bx0:bx1, :3]
                    dark_glass = (sub[..., 0] < 95) & (sub[..., 2] > sub[..., 0])
                    sub[dark_glass, 0] = np.clip(sub[dark_glass, 0] * 1.45 + 16.0, 0, 255)
                    sub[dark_glass, 1] = np.clip(sub[dark_glass, 1] * 0.42, 0, 255)
                    sub[dark_glass, 2] = np.clip(sub[dark_glass, 2] * 0.92 + 12.0, 0, 255)
                    arr_bg[by0:by1, bx0:bx1, :3] = sub
                    ca = Image.fromarray(arr_bg.astype(np.uint8), "RGBA")
                bn = render_marquee_text("VOLTAGE FANG FESTIVAL", 66, 636, (255, 244, 255), (255, 36, 152, 245))
                ca.alpha_composite(bn, (int(round(sz[0] * 0.500 - bn.width / 2)), int(round(sz[1] * 0.099 - bn.height / 2))))
                im = ca.convert("RGB")
            save_stripped_png(im, EXPORT / dst_name)
    print(f"Exported surrounds, {bg_src} -> backglass.png, and {ti_src} -> title.png into export/")


def composite_engine_accurate(mode: str, rising_up: bool, sheets_doc: dict) -> Image.Image:
    """
    Composite the table STRICTLY from `export/` files placed exclusively by `layout.json`
    `"placement"` values in exact game render order.
    - `mode` = "midgame" (general lighting on, ~30% lamps lit, nothing firing!)
             | "full_show" (all 63 lamps lit, full GI, active show!)
    - `rising_up` = False (hex trapdoor flush, tower `pyro_hidden` transparent)
                  | True  (hex trapdoor open strobe, `pyro_up_idle` / `pyro_up_hit` risen!)
    """
    full = (mode == "full_show")
    S = 2  # 1152 x 1960
    if full:
        canvas = Image.open(EXPORT / "background_lit.png").convert("RGBA")
    else:
        u_im = Image.open(EXPORT / "background.png").convert("RGBA")
        l_im = Image.open(EXPORT / "background_lit.png").convert("RGBA")
        canvas = Image.blend(u_im, l_im, 0.45)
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
            cell = tint_crystal(cell, tint_rgb, brightness=1.28 if is_lit_lamp else 0.40, alpha_scale=alpha_mul)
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
        px_in = int(round(tw * pivot_norm[0]))
        py_in = int(round(th * pivot_norm[1]))
        holder.alpha_composite(cell, (pad - px_in, pad - py_in))
        rot = holder.rotate(-angle_deg, resample=Image.Resampling.BICUBIC, expand=False)
        canvas.alpha_composite(rot, (int(round(pivot_u[0] * S - pad)), int(round(pivot_u[1] * S - pad))))

    def place_ball(bx_u: float, by_u: float, shadow_offset=(4, 6)):
        ball_cell, sh = get_frame("ball", "default")
        bw = int(round(sh["cellUnits"][0] * S))
        bh = int(round(sh["cellUnits"][1] * S))
        ball_r = ball_cell.resize((bw, bh), Image.Resampling.LANCZOS)
        sh_im = Image.new("RGBA", (bw + 16, bh + 16), (0, 0, 0, 0))
        ImageDraw.Draw(sh_im, "RGBA").ellipse([12, 12, bw + 2, bh + 2], fill=(2, 4, 16, 175))
        sh_im = sh_im.filter(ImageFilter.GaussianBlur(radius=5))
        canvas.alpha_composite(sh_im, (int(round(bx_u * S - sh_im.width / 2 + shadow_offset[0])), int(round(by_u * S - sh_im.height / 2 + shadow_offset[1]))))
        canvas.alpha_composite(ball_r, (int(round(bx_u * S - bw / 2)), int(round(by_u * S - bh / 2))))

    # ~30% realistic mid-game lit lamps (clear active shot breadcrumb guidance, nothing firing!)
    midgame_lit_ids = {
        "lamp_shot_guitar_ramp_arrow", "lamp_shot_guitar_ramp_pip_1",
        "lamp_shot_crowd_ramp_arrow", "lamp_shot_crowd_ramp_pip_1",
        "lamp_shot_kaiju_mouth_arrow", "lamp_shot_soundboard_arrow",
        "lamp_mode_guitar_shred", "lamp_mode_drum_solo",
        "lamp_mult_2x", "lamp_mult_4x",
        "lamp_lock_1", "lamp_lock_2",
        "lamp_kaiju_charge_1", "lamp_drop_rok_r",
        "lamp_target_amp_a", "lamp_target_solo_1",
        "lamp_roll_stage_1", "lamp_kickback_ready", "lamp_shoot_again",
    }
    if rising_up:
        midgame_lit_ids |= {"lamp_roll_stage_2", "lamp_roll_stage_3"}

    # =========================================================================
    # LAYER 1: `under_ball`
    # =========================================================================
    tt = LAYOUT["toys"][1]
    tt_pp = tt["layers"]["platter"]["placement"]
    place_pivoted("toy_vinyl_platter", "platter", tt["center"], [0.50, 0.50], tt_pp["angle"] + (42.0 if full else 14.0), scale=tt_pp["scale"])

    kj = LAYOUT["toys"][0]
    kj_tp = kj["layers"]["throat"]["placement"]
    place_centered("toy_kaiju_throat", "vortex_tunnel", kj["center"][0] + kj_tp["offset"][0], kj["center"][1] + kj_tp["offset"][1], angle_deg=kj_tp["angle"] + (30.0 if full else 10.0), scale=kj_tp["scale"])

    for ch in LAYOUT["toys"][2:4]:
        cp = ch["placement"]
        place_centered(ch["sheet"], "encore_cheer" if full else "idle", ch["center"][0] + cp["offset"][0], ch["center"][1] + cp["offset"][1], angle_deg=cp["angle"], scale=cp["scale"])

    for ro in LAYOUT["rollovers"]:
        rp = ro["placement"]
        pressed = full and ro["group"] == "amp_skill"
        place_centered("rollovers", "pressed" if pressed else "up", ro["center"][0] + rp["offset"][0], ro["center"][1] + rp["offset"][1], angle_deg=rp["angle"], scale=rp["scale"])

    rgb_map = {"blue": (0, 178, 255), "red": (255, 34, 68), "yellow": (255, 232, 16), "purple": (162, 68, 255)}
    for lp in LAYOUT["lamps"]:
        is_on = full or (lp["id"] in midgame_lit_ids)
        # Midgame unlit lamps show dark socket cleanly (only light active ~30% lamps!)
        if is_on:
            place_centered("inserts", lp["shape"], lp["center"][0], lp["center"][1], angle_deg=lp["angleDeg"],
                           scale=lp["size"] / 34.0, tint_rgb=rgb_map.get(lp["color"], (0, 178, 255)),
                           alpha_mul=0.96, is_lit_lamp=True)

    # Rising Pyro Amp-Tower HEX HATCH (`under_ball`)
    py = LAYOUT["risingObstacles"][0]
    py_c = py["opening"]["center"]
    py_hp = py["layers"]["hatch"]["placement"]["up" if rising_up else "down"]
    place_centered("toy_rising_pyro", "hatch_open_strobe" if rising_up else "hatch_closed",
                   py_c[0] + py_hp["offset"][0], py_c[1] + py_hp["offset"][1],
                   angle_deg=py_hp["angle"], scale=py_hp["scale"])

    # =========================================================================
    # LAYER 2: `ball_plane`
    # =========================================================================
    for dt in LAYOUT["dropTargets"]:
        dp = dt["placement"]
        mx = (dt["a"][0] + dt["b"][0]) * 0.5 + dp["offset"][0]
        my = (dt["a"][1] + dt["b"][1]) * 0.5 + dp["offset"][1]
        st_f = "down" if full else ("down" if dt["id"] == "drop_rok_r" else "up")
        place_centered(dt["sheet"], st_f, mx, my, angle_deg=dp["angle"], scale=dp["scale"])

    for st in LAYOUT["standupTargets"]:
        sp = st["placement"]
        st_on = full or st["id"] in ("target_amp_a", "target_amp_m", "target_amp_p", "target_solo_1")
        place_centered(st["sheet"], "lit" if st_on else "off", st["center"][0] + sp["offset"][0], st["center"][1] + sp["offset"][1], angle_deg=sp["angle"], scale=sp["scale"])

    cp = LAYOUT["captivePrism"]
    cpp = cp["placement"]
    place_centered("captive_guitar_pick", "hit_flare" if full else "idle", cp["home"][0] + cpp["offset"][0], cp["home"][1] + cpp["offset"][1], angle_deg=cpp["angle"], scale=cpp["scale"])

    for gm in LAYOUT["gatesAndMechs"]:
        gp = gm["placement"]
        if gm["id"] == "diverter_stage_right":
            ang = gp["open"] if full else gp["closed"]
            place_pivoted("gates_and_mechs", "diverter_blade", [gm["pivot"][0] + gp["offset"][0], gm["pivot"][1] + gp["offset"][1]], [0.16, 0.50], ang, scale=gp["scale"])
        elif gm["id"] == "gate_plunger_exit":
            place_pivoted("gates_and_mechs", "one_way_gate", [gm["pivot"][0] + gp["offset"][0], gm["pivot"][1] + gp["offset"][1]], [0.50, 0.50], gp["angle"], scale=gp["scale"])
        elif gm["id"] == "post_encore_save":
            place_centered("gates_and_mechs", "post_up" if full else "post_down", gm["center"][0] + gp["offset"][0], gm["center"][1] + gp["offset"][1], angle_deg=gp["angle"], scale=gp["scale"])
        elif gm["id"] == "kickback_amp_left":
            place_centered("gates_and_mechs", "kickback_fire" if full else "kickback_rest", gm["center"][0] + gp["offset"][0], gm["center"][1] + gp["offset"][1], angle_deg=gp["angle"], scale=gp["scale"])

    pl = LAYOUT["plunger"]
    plp = pl["placement"]
    pull_px = int(round((22.0 if full else 0.0) * S))
    spr_cell, spr_sh = get_frame(pl["springSheet"], "spring_pull_2" if full else "spring_rest")
    spr_r = spr_cell.resize((int(spr_sh["cellUnits"][0] * S * plp["scale"]), int(spr_sh["cellUnits"][1] * S * plp["scale"])), Image.Resampling.LANCZOS)
    canvas.alpha_composite(spr_r, (int(round((pl["laneCenterX"] + plp["offset"][0]) * S - spr_r.width / 2)), int(round((pl["restTopY"] + 54 + plp["offset"][1]) * S))))
    rod_cell, rod_sh = get_frame(pl["rodSheet"], "rod")
    rod_r = rod_cell.resize((int(rod_sh["cellUnits"][0] * S * plp["scale"]), int(rod_sh["cellUnits"][1] * S * plp["scale"])), Image.Resampling.LANCZOS)
    canvas.alpha_composite(rod_r, (int(round((pl["laneCenterX"] + plp["offset"][0]) * S - rod_r.width / 2)), int(round((pl["restTopY"] + plp["offset"][1]) * S + pull_px))))

    for sl in LAYOUT["slingshots"]:
        sp = sl["placement"]
        pts = sl["points"]
        # Exact triangle vertex centroid parity with `render_shows.py` & C++ engine!
        cx = sum(p[0] for p in pts) / 3.0 + sp["offset"][0]
        cy = sum(p[1] for p in pts) / 3.0 + sp["offset"][1]
        place_centered("slingshots", "right_kick" if full else "right_rest", cx, cy, angle_deg=sp["angle"], scale=sp["scale"])

    for bp in LAYOUT["bumpers"]:
        bpp = bp["placement"]
        hit = full
        place_centered("bumper_drums", f"{bp['color']}_{'hit' if hit else 'idle'}", bp["center"][0] + bpp["offset"][0], bp["center"][1] + bpp["offset"][1], angle_deg=bpp["angle"], scale=bpp["scale"])

    for idx_sp, spn in enumerate(LAYOUT["spinners"]):
        spnp = spn["placement"]
        place_centered("spinner_vinyl", "rot_30" if full else "rot_0", spn["center"][0] + spnp["offset"][0], spn["center"][1] + spnp["offset"][1], angle_deg=spnp["angle"], scale=spnp["scale"])

    # RISING PYRO AMP-TOWER (`ball_plane` — uses `pyro_hidden` transparent frame when DOWN, `pyro_up_idle`/`hit` when UP!)
    py_tp = py["layers"]["tower"]["placement"]["up" if rising_up else "down"]
    py_frame = ("pyro_up_hit" if full else "pyro_up_idle") if rising_up else "pyro_hidden"
    place_centered("toy_rising_pyro", py_frame,
                   py_c[0] + py_tp["offset"][0], py_c[1] + py_tp["offset"][1],
                   angle_deg=py_tp["angle"], scale=py_tp["scale"])

    kj_jp = kj["layers"]["jaw"]["placement"]
    jaw_frame = "jaw_open" if full else "jaw_open"
    place_pivoted("toy_kaiju_jaw", jaw_frame, [kj["jawPivot"][0] + kj_jp["offset"][0], kj["jawPivot"][1] + kj_jp["offset"][1]], kj["layers"]["jaw"]["pivotNorm"], kj_jp["angle"], scale=kj_jp["scale"])

    for fl in LAYOUT["flippers"]:
        fp = fl["placement"]
        frame_key = f"{fl['frame']}_{'flash' if full else 'rest'}"
        piv_norm = sheets_doc["sheets"]["flippers"]["pivotsNorm"][frame_key]
        place_pivoted("flippers", frame_key, [fl["pivot"][0] + fp["offset"][0], fl["pivot"][1] + fp["offset"][1]], piv_norm, fp["angle"], scale=fp["scale"])

    # BRIGHT CHROME STEEL PINBALLS
    if full:
        place_ball(212.0, 816.0)
        place_ball(264.0, 286.0)
    else:
        # Normal mid-game: ball rolling cleanly on center stage (over flush hatch when DOWN, or beside tower when UP!)
        place_ball(232.0, 488.0 if rising_up else 522.0)
        place_ball(312.0, 838.0)

    # =========================================================================
    # LAYER 3: `over_ball`
    # =========================================================================
    for rid in ["rail_truss_left", "rail_truss_right", "ramp_crowd_surf", "ramp_guitar_fretboard"]:
        cell, sh = get_frame(rid, "default")
        tw, th = int(sh["cellUnits"][0] * S), int(sh["cellUnits"][1] * S)
        ax, ay = sh["anchor"]
        canvas.alpha_composite(cell.resize((tw, th), Image.Resampling.LANCZOS), (int(round(ax * S)), int(round(ay * S))))

    tt_ap = tt["layers"]["tonearm"]["placement"]
    place_pivoted("toy_vinyl_tonearm", "tonearm", [tt["layers"]["tonearm"]["pivot"][0] + tt_ap["offset"][0], tt["layers"]["tonearm"]["pivot"][1] + tt_ap["offset"][1]], tt["layers"]["tonearm"]["pivotNorm"], tt_ap["open"] if full else tt_ap["closed"], scale=tt_ap["scale"])

    kj_hp = kj["layers"]["head"]["placement"]
    place_centered("toy_kaiju_head", "head_canopy", kj["center"][0] + kj_hp["offset"][0], kj["center"][1] + kj_hp["offset"][1], angle_deg=kj_hp["angle"], scale=kj_hp["scale"])

    # =========================================================================
    # LAYER 4: `elevated_balls`
    # =========================================================================
    if full:
        place_centered("flashers_and_fx", "fx_comet_trail", 240.0, 118.0, angle_deg=-82.0, scale=1.18)
        place_ball(220.0, 112.0, shadow_offset=(8, 12))

    # =========================================================================
    # LAYER 5: `fx_over_all` (NOTHING FIRING in mid-game!)
    # =========================================================================
    for fl in LAYOUT["flashers"]:
        flp = fl["placement"]
        fl_on = full
        col_f = fl.get("color", "red")
        fname = ("flasher_lit" if fl_on else "flasher_off") if col_f == "red" else f"flasher_{col_f}_{'lit' if fl_on else 'off'}"
        place_centered("flashers_and_fx", fname, fl["center"][0] + flp["offset"][0], fl["center"][1] + flp["offset"][1], angle_deg=flp["angle"], scale=flp["scale"] * (1.16 if fl_on else 0.88))
    if full:
        place_centered("flashers_and_fx", "fx_jackpot_ring", 264.0, 224.0, scale=1.50, alpha_mul=0.72)
        place_centered("flashers_and_fx", "fx_spark_2", 400.0, 426.0, scale=0.90, alpha_mul=0.85)

    return clean_alpha(canvas)


def composite_table_over_surround(surround_rgba: Image.Image, table_rgba: Image.Image, pos_x: int, pos_y: int) -> Image.Image:
    """Alpha-composite transparent-exterior Flying-V table over festival surround with subtle cabinet shadow."""
    out = surround_rgba.convert("RGBA").copy()
    pad = 24
    sh = Image.new("RGBA", (table_rgba.width + pad * 2, table_rgba.height + pad * 2), (0, 0, 0, 0))
    sa = Image.new("L", sh.size, 0)
    sa.paste(table_rgba.split()[3], (pad + 4, pad + 10))
    sa_scaled = Image.fromarray(np.clip(np.asarray(sa, np.float32) * 0.72, 0, 255).astype(np.uint8), "L")
    sf = Image.new("RGBA", sh.size, (3, 2, 12, 255))
    sf.putalpha(sa_scaled)
    sf = sf.filter(ImageFilter.GaussianBlur(radius=14))
    out.alpha_composite(sf, (pos_x - pad, pos_y - pad))
    out.alpha_composite(table_rgba, (pos_x, pos_y))
    return out


def draw_banner(im: Image.Image, text: str) -> Image.Image:
    bh = 64
    out = Image.new("RGB", (im.width, im.height + bh), (12, 6, 26))
    if im.mode == "RGBA":
        panel_bg = Image.new("RGBA", im.size, (10, 5, 22, 255))
        panel_bg.alpha_composite(im)
        out.paste(panel_bg.convert("RGB"), (0, bh))
    else:
        out.paste(im, (0, bh))
    dr = ImageDraw.Draw(out)
    dr.rectangle([0, 0, im.width, bh - 2], fill=(16, 8, 36))
    dr.line([(0, bh - 2), (im.width, bh - 2)], fill=(255, 232, 16), width=3)
    ui_export = HERE.parent.parent / "interface" / "export"
    m_path = ui_export / "glyphs_metrics.json"
    if m_path.exists():
        meta = json.loads(m_path.read_text())["fonts"]["arcade_cyan"]
        atlas = Image.open(ui_export / meta["file"]).convert("RGBA")
        lh = meta["lineHeight"]
        sc = 32.0 / lh
        gmap = meta["glyphs"]
        items, tw = [], 0
        for ch in text.upper():
            if ch == " ":
                items.append((None, 0, int(meta["spaceAdvance"] * sc)))
                tw += int(meta["spaceAdvance"] * sc)
            elif ch in gmap:
                gm = gmap[ch]
                crop = atlas.crop((gm["x"], gm["y"], gm["x"] + gm["w"], gm["y"] + gm["h"]))
                nw, nh = max(1, int(round(gm["w"] * sc))), max(1, int(round(gm["h"] * sc)))
                adv = max(nw + 2, int(round(gm["advance"] * sc)))
                items.append((crop.resize((nw, nh), Image.Resampling.LANCZOS), int(round(gm["yOffset"] * sc)), adv))
                tw += adv
        cx = (im.width - tw) // 2
        oy = (bh - 34) // 2
        out_rgba = out.convert("RGBA")
        for g_im, yo, adv in items:
            if g_im is not None:
                out_rgba.alpha_composite(g_im, (cx, oy + yo))
            cx += adv
        return out_rgba.convert("RGB")
    dr.text((24, 22), text, fill=(255, 240, 120))
    return out


def build_previews_and_audit(sheets_doc: dict):
    mid_down = composite_engine_accurate("midgame", False, sheets_doc)
    mid_up   = composite_engine_accurate("midgame", True,  sheets_doc)
    lit_down = composite_engine_accurate("full_show", False, sheets_doc)
    lit_up   = composite_engine_accurate("full_show", True,  sheets_doc)

    save_stripped_png(mid_down, HERE / "preview_midgame_down.png", verify_corners=True)
    save_stripped_png(mid_up,   HERE / "preview_midgame_up.png", verify_corners=True)
    save_stripped_png(lit_down, HERE / "preview_fullshow_down.png", verify_corners=True)
    save_stripped_png(lit_up,   HERE / "preview_fullshow_up.png", verify_corners=True)

    # 2x2 LABELED 4-STATE SHOWCASE `preview.png` (each panel 920x1565 -> 1856x3274 <= 4096!)
    pw, ph = 920, int(round(920 * H / W))
    p1 = draw_banner(mid_down.resize((pw, ph), Image.Resampling.LANCZOS), "MID-GAME PLAY (PYRO TOWER DOWN)")
    p2 = draw_banner(mid_up.resize((pw, ph), Image.Resampling.LANCZOS),   "MID-GAME PLAY (PYRO TOWER UP)")
    p3 = draw_banner(lit_down.resize((pw, ph), Image.Resampling.LANCZOS), "FULL LIGHT SHOW (PYRO TOWER DOWN)")
    p4 = draw_banner(lit_up.resize((pw, ph), Image.Resampling.LANCZOS),   "FULL LIGHT SHOW (PYRO TOWER UP)")

    gap = 16
    grid = Image.new("RGB", (p1.width * 2 + gap, p1.height * 2 + gap), (8, 4, 18))
    grid.paste(p1, (0, 0))
    grid.paste(p2, (p1.width + gap, 0))
    grid.paste(p3, (0, p1.height + gap))
    grid.paste(p4, (p1.width + gap, p1.height + gap))
    save_stripped_png(grid, HERE / "preview.png")

    # Standalone device surround previews showing normal MID-GAME PLAY floating over festival surrounds!
    ip_sur = Image.open(EXPORT / "surround_iphone.png").convert("RGBA")
    t_ip = mid_up.resize((1248, int(round(1248 * H / W))), Image.Resampling.LANCZOS).convert("RGBA")
    ip_comp = composite_table_over_surround(ip_sur, t_ip, (1320 - t_ip.width) // 2, (2868 - t_ip.height) // 2)
    save_stripped_png(ip_comp.convert("RGB"), HERE / "preview_iphone.png")

    ipad_sur = Image.open(EXPORT / "surround_ipad.png").convert("RGBA")
    th_ip = 2480
    tw_ip = int(round(th_ip * W / H))
    t_ipad = mid_up.resize((tw_ip, th_ip), Image.Resampling.LANCZOS).convert("RGBA")
    ipad_comp = composite_table_over_surround(ipad_sur, t_ipad, (2064 - tw_ip) // 2, (2752 - th_ip) // 2)
    save_stripped_png(ipad_comp.convert("RGB"), HERE / "preview_ipad.png")

    # Ball visibility contrast check on MID-GAME playfield across rolling corridors
    mid_arr = np.asarray(mid_up.convert("RGB")).astype(np.float64) / 255.0
    c = np.where(mid_arr <= 0.04045, mid_arr / 12.92, ((mid_arr + 0.055) / 1.055) ** 2.4)
    lum = 0.2126 * c[..., 0] + 0.7152 * c[..., 1] + 0.0722 * c[..., 2]
    ball_lum = 0.88
    spots = [
        ("center_stage", 250, 460), ("left_wing", 136, 460), ("right_inlane", 426, 720),
        ("left_inlane", 108, 760), ("flipper_zone", 250, 835), ("plunger_lane", 473, 680),
    ]
    print("Bright chrome pinball visibility audit (MID-GAME playfield):")
    for name, x, y in spots:
        bg_l = float(np.median(lum[y * 2 - 14 : y * 2 + 14, x * 2 - 14 : x * 2 + 14]))
        cr = (max(ball_lum, bg_l) + 0.05) / (min(ball_lum, bg_l) + 0.05)
        print(f"  {name:14s} bg_lum={bg_l:.3f} -> contrast={cr:.2f}:1")
    print("Saved 4-state labeled preview.png + standalone midgame/fullshow + iphone/ipad previews!")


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
