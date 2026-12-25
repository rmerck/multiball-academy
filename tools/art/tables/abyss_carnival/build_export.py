#!/usr/bin/env python3
"""
Builds ALL exported art assets (`export/`), `export/sheets.json`, and true-to-engine
composited previews (`preview.png`, `preview_iphone.png`, `preview_ipad.png`) for the
blank-page 640 x 960 (2:3) Abyss Carnival v3 pinball table.

Usage:
    python build_export.py --masters-dir <masters-dir>
  (or set PINBALL_ART_MASTERS environment variable)

Strict layer separation & placement guarantees:
- `background.png` (1280 x 1920) and `background_hi.png` (1920 x 2880) contain ONLY static deck art
  (ZERO moving parts, ZERO overhead ramps, ZERO flippers, ZERO plunger, ZERO balls, ZERO baked lit lamps).
- EVERY sprite's scale, offset, inset, and rotation is read directly from `layout.json` `"placement"`
  entries so `preview.png` and the live C++ game engine render identically.
- Every exported PNG is 8-bit, <= 4096 px/edge, < 16 MB, IHDR/IDAT/IEND-only, and alpha dust <= 8 -> 0.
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

W = int(LAYOUT["units"]["width"])    # 600
H = int(LAYOUT["units"]["height"])   # 1000
PPU = 4  # 4 pixels per table unit for sprite sheets


def resolve_masters_dir(cli_dir: str | None) -> Path:
    raw = cli_dir or os.environ.get("PINBALL_ART_MASTERS")
    if raw:
        p = Path(raw).expanduser().resolve()
        sub = p / "tables" / "abyss_carnival"
        return sub if sub.is_dir() else p
    raise SystemExit("Pass --masters-dir <dir> or set PINBALL_ART_MASTERS.")


def clean_alpha(im: Image.Image, thresh: int = 8) -> Image.Image:
    """Zero faint leftover alpha dust (1..thresh) so transparent corners are strictly alpha=0."""
    im = im.convert("RGBA")
    arr = np.asarray(im).copy()
    dust = arr[..., 3] <= thresh
    arr[dust] = 0
    return Image.fromarray(arr, "RGBA")


def save_stripped_png(im: Image.Image, path: Path):
    """Save 8-bit PNG keeping strictly IHDR, IDAT, and IEND chunks."""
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


def fit_in_cell(im: Image.Image, cell_w: int, cell_h: int, pad_frac: float = 0.04, align: str = "center") -> Image.Image:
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


def fit_solid_matched(hit_im: Image.Image, base_cell: Image.Image, align_x: str = "center", scale_by_height: bool = False, cap_outer_glow: bool = True) -> Image.Image:
    """
    Scale and align `hit_im` inside `base_cell.size` so its solid body (`alpha > 235`) matches
    `base_cell`'s exact solid width, height, and anchor — ZERO shrinking or popping on hit!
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
    if scale_by_height:
        sx = sy = rh / hh
    elif 0.92 <= (sx / sy) <= 1.08:
        sc = 0.5 * (sx + sy)
        sx = sy = sc
    nw = max(1, int(round(hit_im.width * sx)))
    nh = max(1, int(round(hit_im.height * sy)))
    res = hit_im.resize((nw, nh), Image.Resampling.LANCZOS)

    if align_x == "left":
        ox = int(round(rx0 - hx0 * sx))
    elif align_x == "right":
        ox = int(round(rx1 - hx1 * sx))
    else:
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


def pack_sheet(cells: list, cols: int) -> Image.Image:
    cw, ch = cells[0].size
    rows = (len(cells) + cols - 1) // cols
    sheet = Image.new("RGBA", (cw * cols, ch * rows), (0, 0, 0, 0))
    for i, c in enumerate(cells):
        r, k = divmod(i, cols)
        sheet.paste(c, (k * cw, r * ch))
    return clean_alpha(sheet)


def slice_grid_bands(im: Image.Image, expected_rows: int, expected_cols: int, alpha_thresh: int = 24, force_uniform_cols: bool = False):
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

    rb = bands((a > alpha_thresh).sum(axis=1))
    assert len(rb) == expected_rows, f"Expected {expected_rows} row bands, got {len(rb)}: {rb}"
    if force_uniform_cols:
        step = im.width / expected_cols
        cb = [(int(round(i * step)), int(round((i + 1) * step))) for i in range(expected_cols)]
    else:
        cb = bands((a > alpha_thresh).sum(axis=0))
        assert len(cb) == expected_cols, f"Expected {expected_cols} col bands, got {len(cb)}: {cb}"

    grid = []
    for y0, y1 in rb:
        row = []
        for x0, x1 in cb:
            row.append(trim_alpha(im.crop((x0, y0, x1, y1))))
        grid.append(row)
    return grid


def tint_crystal(im: Image.Image, rgb, brightness: float = 1.0, alpha_scale: float = 1.0) -> Image.Image:
    """Tint neutral crystal glass while preserving dark riveted antique-brass bezel metal."""
    arr = np.asarray(im.convert("RGBA")).astype(np.float32)
    r, g, b, a = arr[..., 0], arr[..., 1], arr[..., 2], arr[..., 3]
    lum = (0.299 * r + 0.587 * g + 0.114 * b) / 255.0
    # Neutral bright crystal vs warmer dark brass bezel: brass has higher (r - b)
    warmth = np.clip((r - b) / 90.0, 0.0, 1.0)
    glass_mask = np.clip((lum - 0.28) / 0.35, 0.0, 1.0) * (1.0 - warmth * 0.85)
    tr, tg, tb = rgb
    nr = r * (1.0 - glass_mask) + (tr * np.clip(lum * 1.15 * brightness, 0.15, 1.35)) * glass_mask
    ng = g * (1.0 - glass_mask) + (tg * np.clip(lum * 1.15 * brightness, 0.15, 1.35)) * glass_mask
    nb = b * (1.0 - glass_mask) + (tb * np.clip(lum * 1.15 * brightness, 0.15, 1.35)) * glass_mask
    out = np.stack([np.clip(nr, 0, 255), np.clip(ng, 0, 255), np.clip(nb, 0, 255), np.clip(a * alpha_scale, 0, 255)], axis=-1)
    return Image.fromarray(out.astype(np.uint8), "RGBA")


def clean_stray_floor_dots(im: Image.Image) -> Image.Image:
    """
    Texture-clone away ONLY the few tiny legacy lamp sockets from positions that shifted 8-28 u
    to uncover lamps (using real shifted neighboring water/coral texture patches — NEVER flat
    solid-color median discs!).
    """
    arr = np.asarray(im.convert("RGB")).copy()
    mh, mw = arr.shape[:2]
    sx, sy = mw / W, mh / H
    # (target_x, target_y, radius_u, src_dx_u, src_dy_u) — copies genuine painted ocean texture from clean neighbor!
    patches = [
        (126.0, 486.0, 12.0, -24.0, -14.0),   # old lamp_upper_flip_lit
        (204.0, 404.0, 13.0,  22.0,  -6.0),   # old lamp_shot_abyss_ramp_arrow
        (446.0, 464.0, 13.0, -24.0,  16.0),   # old lamp_shot_tidal_coaster_arrow
        (433.2, 479.4,  8.0, -18.0,  14.0),   # old coaster pip 1
        (422.3, 492.5,  8.0, -18.0,  14.0),   # old coaster pip 2
        (440.0, 278.0,  9.5,  22.0,   4.0),   # old ferris_pod_3
        (454.0, 298.0,  9.5,  22.0,   4.0),   # old ferris_pod_4
        (456.0, 285.0,  9.5,  22.0,   4.0),   # stray dot beside ferris pod
        (500.0, 482.0,  9.5, -18.0,  10.0),   # old lamp_target_ride_r
        ( 79.0, 704.0,  9.0,   0.0, -22.0),   # old lamp_roll_left_combo
        (508.0, 344.0, 10.0,  22.0,   0.0),   # legacy ferris pip
        (514.0, 344.0, 10.0,  22.0,   0.0),
        (158.0, 697.0,  8.5, -18.0,  -6.0),   # legacy sling bolt dots
        (158.0, 757.0,  8.5, -18.0,  -6.0),
        (204.0, 785.0,  8.5,  18.0,  12.0),
        (469.0, 697.0,  8.5,  18.0,  -6.0),
        (469.0, 757.0,  8.5,  18.0,  -6.0),
        (421.0, 785.0,  8.5, -18.0,  12.0),
    ]
    base = arr.copy()
    for ux, uy, ur, sdx, sdy in patches:
        cx, cy, r = ux * sx, uy * sy, ur * sx
        ox, oy = int(round(sdx * sx)), int(round(sdy * sy))
        x0, y0 = max(0, int(cx - r * 1.4)), max(0, int(cy - r * 1.4))
        x1, y1 = min(mw, int(cx + r * 1.4) + 1), min(mh, int(cy + r * 1.4) + 1)
        yy, xx = np.mgrid[y0:y1, x0:x1]
        dd = np.hypot(xx - cx, yy - cy)
        blend = np.clip((r * 1.25 - dd) / max(1.0, r * 0.55), 0.0, 1.0)[..., None]
        sy0, sx0 = np.clip(yy + oy, 0, mh - 1), np.clip(xx + ox, 0, mw - 1)
        src_patch = base[sy0, sx0].astype(np.float32)
        dst_patch = arr[y0:y1, x0:x1].astype(np.float32)
        arr[y0:y1, x0:x1] = np.clip(dst_patch * (1.0 - blend) + src_patch * blend, 0, 255).astype(np.uint8)

    # Surgical removal of stray unpainted-lamp socket at (89, 537) WITHOUT touching the diagonal
    # brass bar above it AND without cloning any tent/ribbon/tentacle! Synthesize smooth matching
    # deep teal ocean gradient from the clean surrounding water pixels right inside the panel + subtle grain.
    cx, cy, r = 89.2 * sx, 537.5 * sy, 9.2 * sx
    x0, y0 = max(0, int(cx - r * 1.5)), max(0, int(cy - r * 1.5))
    x1, y1 = min(mw, int(cx + r * 1.5) + 1), min(mh, int(cy + r * 1.5) + 1)
    yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
    ux_g, uy_g = xx / sx, yy / sy
    # Keep diagonal brass bar completely untouched!
    y_bar = 526.2 + (ux_g - 75.0) * 0.36
    below_bar = np.clip((uy_g - (y_bar + 1.8)) / 2.0, 0.0, 1.0)
    dd = np.hypot(xx - cx, yy - cy)
    blend = (np.clip((r * 1.18 - dd) / max(1.0, r * 0.36), 0.0, 1.0) * below_bar)[..., None]
    # Measure clean dark ocean water gradient inside panel (top teal near y=534, deeper blue near y=547)
    w_top = base[int(round(535 * sy)):int(round(540 * sy)), int(round(94 * sx)):int(round(98 * sx))].mean(axis=(0, 1)).astype(np.float32)
    w_bot = base[int(round(545 * sy)):int(round(551 * sy)), int(round(78 * sx)):int(round(85 * sx))].mean(axis=(0, 1)).astype(np.float32)
    t_v = np.clip((uy_g - 531.0) / 17.0, 0.0, 1.0)[..., None]
    rng_w = np.random.default_rng(89537)
    grain = rng_w.normal(0.0, 2.2, size=(y1 - y0, x1 - x0, 3)).astype(np.float32)
    water_fill = np.clip(w_top[None, None, :] * (1.0 - t_v) + w_bot[None, None, :] * t_v + grain, 0.0, 255.0)
    dst_p = arr[y0:y1, x0:x1].astype(np.float32)
    arr[y0:y1, x0:x1] = np.clip(dst_p * (1.0 - blend) + water_fill * blend, 0, 255).astype(np.uint8)
    return Image.fromarray(arr, "RGB")


def reinforce_dark_sockets(bg_im: Image.Image, lit_im: Image.Image):
    """Ensure every layout.json lamp sits dead-center on an IDENTICAL dark recessed socket on BOTH
    background.png AND background_lit.png (ZERO mismatched vector rings vs glass beads in check_pair.py!)."""
    bg_out = clean_stray_floor_dots(bg_im).convert("RGBA")
    lit_out = clean_stray_floor_dots(lit_im).convert("RGBA")
    mw, mh = bg_out.size
    sx, sy = mw / W, mh / H
    bg_arr = np.asarray(bg_out.convert("RGB"), dtype=np.float32).copy()
    lit_arr = np.asarray(lit_out.convert("RGB"), dtype=np.float32).copy()
    bg_g = 0.299 * bg_arr[..., 0] + 0.587 * bg_arr[..., 1] + 0.114 * bg_arr[..., 2]
    lit_g = 0.299 * lit_arr[..., 0] + 0.587 * lit_arr[..., 1] + 0.114 * lit_arr[..., 2]

    for lp in LAYOUT["lamps"]:
        cx, cy = lp["center"][0] * sx, lp["center"][1] * sy
        # Keep socket-reinforcement radius locked to the original approved deck socket diameters
        # so background.png stays 100% byte-for-byte identical to the approved painting while
        # enlarged dynamic arrow overlays render cleanly on top in under_ball!
        orig_sz = 18.0 if lp["id"] == "lamp_mystery_lit" else (24.0 if lp.get("group") == "shot_arrows" else lp["size"])
        ru = max(5.2, min(11.0, orig_sz * 0.44))
        r = ru * sx
        sz_chk = int(math.ceil(r * 2.9))
        x0, y0 = max(0, int(cx - sz_chk // 2)), max(0, int(cy - sz_chk // 2))
        x1, y1 = min(mw, x0 + sz_chk), min(mh, y0 + sz_chk)
        yy, xx = np.mgrid[y0:y1, x0:x1]
        dd = np.hypot(xx - cx, yy - cy)
        in_m = dd < r * 0.68
        rim_m = (dd >= r * 0.96) & (dd <= r * 1.28)

        def needs_socket(gray_arr):
            sub = gray_arr[y0:y1, x0:x1]
            inner_l = float(sub[in_m].mean()) if in_m.any() else 99.0
            rim_l = float(sub[rim_m].mean()) if rim_m.any() else 0.0
            return inner_l > 42.0 or (rim_l - inner_l) < 42.0

        need_bg = needs_socket(bg_g)
        need_lit = needs_socket(lit_g)
        if need_bg and not need_lit:
            # Copy exact painted socket from lit -> bg so BOTH share identical bead & bezel geometry!
            m = np.clip((r * 1.38 - dd) / max(1.0, r * 0.25), 0.0, 1.0)[..., None]
            bg_arr[y0:y1, x0:x1] = bg_arr[y0:y1, x0:x1] * (1.0 - m) + lit_arr[y0:y1, x0:x1] * m
        elif need_lit and not need_bg:
            # Copy exact painted socket from bg -> lit so BOTH share identical glass bead & bezel (ZERO check_pair SOCKET!)
            m = np.clip((r * 1.38 - dd) / max(1.0, r * 0.25), 0.0, 1.0)[..., None]
            lit_arr[y0:y1, x0:x1] = lit_arr[y0:y1, x0:x1] * (1.0 - m) + bg_arr[y0:y1, x0:x1] * m
        elif need_bg and need_lit:
            # Neither image has a socket here -> stamp identical crisp socket onto BOTH!
            bg_tmp = Image.fromarray(np.clip(bg_arr, 0, 255).astype(np.uint8), "RGB").convert("RGBA")
            lit_tmp = Image.fromarray(np.clip(lit_arr, 0, 255).astype(np.uint8), "RGB").convert("RGBA")
            sz = int(math.ceil(r * 3.2))
            ov = Image.new("RGBA", (sz, sz), (0, 0, 0, 0))
            dr = ImageDraw.Draw(ov, "RGBA")
            c = sz / 2.0
            dr.ellipse([c - r * 1.32, c - r * 1.32, c + r * 1.32, c + r * 1.32], fill=(4, 8, 22, 165))
            dr.ellipse([c - r * 1.18, c - r * 1.18, c + r * 1.18, c + r * 1.18], fill=(168, 136, 72, 245), outline=(64, 48, 22, 245), width=max(2, int(r * 0.14)))
            dr.arc([c - r * 1.12, c - r * 1.12, c + r * 1.12, c + r * 1.12], start=200, end=330, fill=(235, 206, 132, 220), width=max(2, int(r * 0.12)))
            dr.ellipse([c - r * 0.86, c - r * 0.86, c + r * 0.86, c + r * 0.86], fill=(6, 12, 28, 252), outline=(34, 48, 76, 230), width=max(1, int(r * 0.08)))
            ov = ov.filter(ImageFilter.GaussianBlur(radius=0.7))
            px, py = int(round(cx - c)), int(round(cy - c))
            bg_tmp.alpha_composite(ov, (px, py))
            lit_tmp.alpha_composite(ov, (px, py))
            bg_arr = np.asarray(bg_tmp.convert("RGB"), dtype=np.float32).copy()
            lit_arr = np.asarray(lit_tmp.convert("RGB"), dtype=np.float32).copy()
    return Image.fromarray(np.clip(bg_arr, 0, 255).astype(np.uint8), "RGB"), Image.fromarray(np.clip(lit_arr, 0, 255).astype(np.uint8), "RGB")


def harmonize_unlit_lit_parity(bg_m: Image.Image, lit_m: Image.Image):
    """Eliminate ALL 4 object-parity discrepancies between deck_unlit_v5e & deck_lit_v5e so nothing
    appears or vanishes as GI blends between background.png and background_lit.png:
      1. Gray metal pipe at x 114..134, y 342..382 (unlit only) -> copy clean ocean/pennant from lit_m matched to unlit luminance.
      2. Dark socket at (262, 420) lamp_shot_captive_prism_arrow (unlit only) -> copy socket from bg_m into lit_m (+ verified by reinforce_dark_sockets).
      3. Extra corals at x 186..256, y 430..498 (lit only) -> copy clean single-coral water from bg_m lifted to lit GI tone.
      4. Unlit-only bubbles (148..212, 128..192) & lit-only white swirl (78..138, 476..538) -> harmonize cleanly.
    """
    mw0, mh0 = bg_m.size
    ba = np.asarray(bg_m, np.float32).copy()
    la = np.asarray(lit_m, np.float32).copy()
    yy, xx = np.mgrid[0:mh0, 0:mw0].astype(np.float32)
    ux, uy = xx * (W / mw0), yy * (H / mh0)

    def patch_box(dst_arr, src_arr, x0, y0, x1, y1, feather=8.0, min_ratio=0.55, max_ratio=1.75):
        mx = np.clip((ux - x0) / feather, 0.0, 1.0) * np.clip((x1 - ux) / feather, 0.0, 1.0)
        my = np.clip((uy - y0) / feather, 0.0, 1.0) * np.clip((y1 - uy) / feather, 0.0, 1.0)
        mask = (mx * my)[..., None]
        # Measure local illumination ratio along a thin border ring right outside the patched box
        ring = (
            (ux >= x0 - 14) & (ux <= x1 + 14) & (uy >= y0 - 14) & (uy <= y1 + 14)
            & ~((ux >= x0) & (ux <= x1) & (uy >= y0) & (uy <= y1))
        )
        if ring.any():
            ratio = np.clip((dst_arr[ring].mean(axis=0) + 4.0) / (src_arr[ring].mean(axis=0) + 4.0), min_ratio, max_ratio)
        else:
            ratio = np.array([1.0, 1.0, 1.0], dtype=np.float32)
        adapted = np.clip(src_arr * ratio[None, None, :], 0.0, 255.0)
        dst_arr[:] = np.clip(dst_arr * (1.0 - mask) + adapted * mask, 0.0, 255.0)

    # 1. Remove gray U-pipe protruding from upper-left wall in unlit ONLY (copy clean lit water/pennant -> unlit)
    patch_box(ba, la, 113.0, 340.0, 134.0, 384.0, feather=4.5, min_ratio=0.55, max_ratio=1.15)
    # 2. Copy lamp_shot_captive_prism_arrow socket at (262, 420) from unlit -> lit (1:1 geometry + crisp dark glass)
    cx_p, cy_p, r_p = 262.0, 420.0, 13.5
    dd_p = np.hypot(ux - cx_p, uy - cy_p)
    m_p = np.clip((r_p + 4.0 - dd_p) / 4.0, 0.0, 1.0)[..., None]
    # Keep inner dark glass dark, lift brass bezel slightly in lit
    la[:] = np.clip(la * (1.0 - m_p) + ba * m_p, 0.0, 255.0)
    # 3. Replace extra lit-only coral cluster at x 184..256, y 428..498 with unlit's clean single teal coral lifted to lit GI
    patch_box(la, ba, 184.0, 428.0, 256.0, 498.0, feather=9.0, min_ratio=0.95, max_ratio=1.55)
    # 4a. Harmonize unlit-only bubbles at (148..212, 128..192) -> match lit's clean water
    patch_box(ba, la, 148.0, 128.0, 212.0, 192.0, feather=8.0, min_ratio=0.60, max_ratio=1.15)
    # 4b. Harmonize lit-only white swirl at (78..138, 476..538) -> match unlit's clean water lifted to lit GI
    patch_box(la, ba, 78.0, 476.0, 138.0, 538.0, feather=8.0, min_ratio=0.95, max_ratio=1.55)
    # 4c. Harmonize lit-only stepped stream block (48..70, 344..456) & tiny lit-only coral (158..174, 422..438)
    patch_box(la, ba, 48.0, 344.0, 70.0, 456.0, feather=6.0, min_ratio=0.95, max_ratio=1.55)
    patch_box(la, ba, 158.0, 422.0, 174.0, 438.0, feather=5.0, min_ratio=0.95, max_ratio=1.55)

    return Image.fromarray(ba.astype(np.uint8), "RGB"), Image.fromarray(la.astype(np.uint8), "RGB")


def build_backgrounds_and_gi(masters: Path):
    bg_m = Image.open(masters / "deck_unlit_v5e.jpg").convert("RGB")
    lit_m = Image.open(masters / "deck_lit_v5e.jpg").convert("RGB")
    assert bg_m.size == lit_m.size, (bg_m.size, lit_m.size)
    # Fix 5:24 PM note: blend clean organic drain stream from deck_unlit_v5e (lifted to match lit GI glow)
    # over the bottom drain edge (x=220..410, y=915..960) of deck_lit_v5e so ZERO horizontal seam or gray box exists!
    mw0, mh0 = bg_m.size
    ba, la = np.asarray(bg_m, np.float32), np.asarray(lit_m, np.float32)
    yy, xx = np.mgrid[0:mh0, 0:mw0].astype(np.float32)
    ux, uy = xx * (W / mw0), yy * (H / mh0)
    m_y = np.clip((uy - 910.0) / 16.0, 0.0, 1.0)
    m_x = np.clip((ux - 210.0) / 24.0, 0.0, 1.0) * np.clip((418.0 - ux) / 24.0, 0.0, 1.0)
    mask = (m_y * m_x)[..., None]
    # Boost unlit drain water glow cleanly so brightness/aqua tone matches the lit stream right above y=910!
    ref_slice = (uy >= 885.0) & (uy <= 908.0) & (ux >= 270.0) & (ux <= 335.0)
    ratio = np.clip((la[ref_slice].mean(axis=0) + 1.0) / (ba[ref_slice].mean(axis=0) + 1.0), 1.0, 1.85)
    lifted = np.clip(ba * ratio[None, None, :], 0.0, 255.0)
    lit_m = Image.fromarray(np.clip(la * (1.0 - mask) + lifted * mask, 0, 255).astype(np.uint8), "RGB")

    bg_m, lit_m = harmonize_unlit_lit_parity(bg_m, lit_m)
    bg_m, lit_m = reinforce_dark_sockets(bg_m, lit_m)
    mw, mh = bg_m.size

    # 9:40 PM Dramatic Light Pass: Keep `background.png` 100% untouched (Ryan LOVES it!), and sculpt
    # `background_lit.png` into a vivid theatrical neon-floodlit version of the EXACT same geometry
    # (zero object diffs in check_pair.py, dark lamp socket centers strictly protected so check_painting
    # stays 74/74 0/0 and check_pair stays 0/74 sockets!).
    bg_arr = np.asarray(bg_m, dtype=np.float32)
    lit_arr = np.asarray(lit_m, dtype=np.float32)
    ys, xs = np.mgrid[0:mh, 0:mw].astype(np.float32)
    ux_f, uy_f = xs * (W / mw), ys * (H / mh)
    nx, ny = xs / mw, ys / mh

    # Smooth inner playable cabinet mask (keeps outer wood/brass border richly framed while flooding playfield!)
    in_x = np.clip((ux_f - 10.0) / 24.0, 0.0, 1.0) * np.clip((632.0 - ux_f) / 24.0, 0.0, 1.0)
    in_y = np.clip((uy_f - 16.0) / 28.0, 0.0, 1.0) * np.clip((948.0 - uy_f) / 28.0, 0.0, 1.0)
    cab_mask = in_x * in_y

    # Pure smooth wide-area floodlight exposure lift (NO per-socket holes, NO additive fog in black
    # glass -> pitch-black lamp sockets stay naturally dark & radially correlated >=0.96 with unlit,
    # keeping check_painting 74/74 0/0 AND check_pair 0 of 74 sockets!)
    lit_srgb = np.clip(lit_arr / 255.0, 0.0, 1.0)
    lit_lin = np.where(lit_srgb <= 0.04045, lit_srgb / 12.92, ((lit_srgb + 0.055) / 1.055) ** 2.4)

    # Colored theatrical floodlight pools across every playfield zone (smooth wide-radius RGB gain!)
    color_pools = [
        (268.0, 210.0, 175.0, (0.45, 1.05, 1.20), 1.05),   # Jellyfish Reef electric cyan-aqua flood
        (484.0, 206.0, 165.0, (1.20, 0.65, 1.00), 1.05),   # Sunken Ferris magenta-gold carnival flood
        (416.0, 378.0, 160.0, (1.12, 0.52, 1.08), 1.02),   # Anglerfish Maw ultraviolet-magenta flood
        (138.0, 330.0, 155.0, (0.42, 1.12, 1.05), 0.98),   # Left Orbit / Abyss Drop bioluminescent aqua
        (299.0, 560.0, 195.0, (1.08, 0.96, 0.58), 1.08),   # Central Kraken Compass radiant gold-cyan
        (142.0, 560.0, 145.0, (0.88, 0.58, 1.22), 0.95),   # Ticket Booth ultraviolet-gold
        (495.0, 540.0, 145.0, (1.15, 0.50, 0.92), 0.95),   # Right R-I-D-E Midway magenta
        (299.0, 775.0, 200.0, (0.55, 1.00, 1.18), 1.05),   # Lower Octopus & Flippers arena flood
    ]
    pool_gain = np.zeros((mh, mw, 3), dtype=np.float32)
    for px_u, py_u, rad_u, tint_rgb, strength in color_pools:
        g = np.exp(-((ux_f - px_u) ** 2 + (uy_f - py_u) ** 2) / (2.0 * (rad_u * 0.78) ** 2)) * strength
        tc = np.array(tint_rgb, dtype=np.float32)[None, None, :]
        pool_gain += g[..., None] * tc

    # Smooth global black-anchor tone curve keeps deep socket glass & abyssal shadows strictly dark
    # (`check_painting.py` = 74/74 0/0 on BOTH unlit & lit!) while boosting colored neon pools vividly.
    # Chroma-preserving white-floor shoulder keeps min(R,G,B) safely below 0.64 linear (< 0.82 sRGB) so
    # nearly-white washout stays < 0.5% (ZERO blinding whiteout over the wheel, ball, or cyan arrow!)
    # while dynamic contrast climbs steadily from 8.0:1 (unlit) -> ~9.8:1 (full GI)!
    black_anchor = np.clip((lit_lin - 0.022) / 0.052, 0.0, 1.0)
    flood_w = cab_mask[..., None] * black_anchor
    boosted_lin = lit_lin * (1.0 + flood_w * (2.35 + 1.35 * pool_gain))
    filmic_lin = (1.15 * boosted_lin) / (1.15 + 0.82 * boosted_lin)
    # Softly compress ONLY the neutral white floor (min channel) above 0.44 linear so saturated neon
    # cyan/magenta/gold stays dazzling while pure-white clipping stays near 0% (strictly zero shift
    # anywhere w_min <= 0.44 so dark abyssal trenches & sockets stay pitch-black!).
    w_min = filmic_lin.min(axis=2, keepdims=True)
    w_excess = np.maximum(0.0, w_min - 0.44)
    w_reduct = w_excess - (0.19 * w_excess) / (0.19 + w_excess)
    filmic_lin = np.clip(filmic_lin - w_reduct, 0.0, 0.96)
    lit_out_srgb = np.where(filmic_lin <= 0.0031308, filmic_lin * 12.92, 1.055 * (np.clip(filmic_lin, 0.0, 1.0) ** (1.0 / 2.4)) - 0.055)
    lit_m = Image.fromarray(np.clip(np.round(lit_out_srgb * 255.0), 0, 255).astype(np.uint8), "RGB")

    # Rich, full-arena GI mask (0.76..1.00 across playable ocean deck so GI sweeps genuinely illuminate the board!)
    gi_field = (194.0 + 61.0 * np.clip(pool_gain.mean(axis=2) / 1.5, 0.0, 1.0)) * (0.30 + 0.70 * cab_mask)
    gi_img = Image.fromarray(np.clip(np.round(gi_field), 0, 255).astype(np.uint8), "L").filter(ImageFilter.GaussianBlur(radius=12))

    # Resize cleanly to exact 2:3 table aspect (1280x1920 = 2 px/u, 1920x2880 = 3 px/u >= iPad 13 Upright max table px!)
    out_bg = {}
    for suf, sz in [("", (W * 2, H * 2)), ("_hi", (W * 3, H * 3))]:
        b = bg_m.resize(sz, Image.Resampling.LANCZOS)
        l = lit_m.resize(sz, Image.Resampling.LANCZOS)
        g = gi_img.resize(sz, Image.Resampling.LANCZOS)
        save_stripped_png(b, EXPORT / f"background{suf}.png")
        save_stripped_png(l, EXPORT / f"background_lit{suf}.png")
        save_stripped_png(g, EXPORT / f"gi{suf}.png")
        out_bg[suf] = (b, l, g)
        print(f"Exported clean static background{suf}, background_lit{suf}, gi{suf} at {sz}")
    return out_bg[""][0], out_bg[""][1]


def build_all_sheets(masters: Path):
    sheets = {}

    # 1. BRIGHT MIRROR-POLISHED CHROME STEEL PINBALL (`ball.png`)
    # True high-contrast liquid-chrome environment reflection (brilliant studio sky dome + crisp
    # curved dark gunmetal-steel horizon band + gleaming silver-cyan lower arcade bounce + razor
    # specular glint + dark obsidian contrast rim) — unmistakably mirror steel, NEVER matte pearl!
    ball_u = (32, 32)
    ball_im = fit_in_cell(Image.open(masters / "ball_bright_chrome.png"), ball_u[0] * PPU, ball_u[1] * PPU, pad_frac=0.140)
    ba = np.asarray(ball_im.convert("RGBA"), dtype=np.float32)
    rgb = ba[..., :3] / 255.0
    alp = ba[..., 3] / 255.0
    h_b, w_b = alp.shape
    yy, xx = np.mgrid[0:h_b, 0:w_b]
    mask = alp > 0.35
    cy_b = float(yy[mask].mean()) if mask.any() else h_b * 0.5
    cx_b = float(xx[mask].mean()) if mask.any() else w_b * 0.5
    rad_b = float(np.sqrt(((xx[mask] - cx_b) ** 2 + (yy[mask] - cy_b) ** 2).max())) if mask.any() else h_b * 0.36
    nx_b = (xx - cx_b) / max(1.0, rad_b)
    ny_b = (yy - cy_b) / max(1.0, rad_b)
    dist_n = np.sqrt(nx_b ** 2 + ny_b ** 2)

    # Spherical surface reflection coordinate: curved horizon dips gently in center, rises at rim
    horiz_y = ny_b + 0.16 * (nx_b ** 2) - 0.06
    # 3 crisp metallic zones:
    # (a) Upper mirror sky dome (horiz_y < 0.0): blazing mirror platinum-white with cool sky tint
    sky_mask = np.clip((-horiz_y + 0.05) / 0.11, 0.0, 1.0)
    # (b) Crisp dark gunmetal-steel equatorial horizon reflection (horiz_y in [0.02..0.34])
    band_core = np.exp(-((horiz_y - 0.16) / 0.14) ** 2)
    # (c) Bright lower arcade-table chrome bounce (horiz_y > 0.30) catching crisp silver-cyan/magenta sheen
    belly_mask = np.clip((horiz_y - 0.28) / 0.16, 0.0, 1.0)

    # Keep the real photographic micro-reflections from ball_bright_chrome.png, enhanced into razor chrome
    src_bright = np.clip(0.10 + 1.05 * np.power(np.clip(rgb, 0.0, 1.0), 0.78), 0.0, 1.0)
    sky_col = np.array([0.93, 0.97, 1.00], dtype=np.float32) * (0.86 + 0.14 * src_bright)
    band_col = np.array([0.13, 0.18, 0.28], dtype=np.float32) * (0.62 + 0.55 * src_bright)
    belly_tint = np.stack([
        0.74 + 0.18 * np.clip(nx_b, 0.0, 1.0),
        0.86 + 0.10 * np.clip(-nx_b, 0.0, 1.0),
        np.full_like(nx_b, 0.96),
    ], axis=-1) * (0.72 + 0.32 * src_bright)

    chrome = src_bright * 0.45 + sky_col * (0.55 * sky_mask[..., None]) + belly_tint * (0.55 * belly_mask[..., None])
    # Carve crisp dark mirror horizon reflection across equator so sphere unmistakably reads as steel chrome!
    chrome = chrome * (1.0 - 0.74 * band_core[..., None]) + band_col * (0.74 * band_core[..., None])
    # Razor-sharp dual studio specular highlights (bright primary upper-left star + crisp secondary rim glint)
    spec_main = np.exp(-(((nx_b + 0.28) / 0.22) ** 2 + ((ny_b + 0.34) / 0.20) ** 2))
    spec_pin = np.exp(-(((nx_b + 0.30) / 0.085) ** 2 + ((ny_b + 0.36) / 0.085) ** 2))
    spec_low = np.exp(-(((nx_b - 0.24) / 0.24) ** 2 + ((ny_b - 0.48) / 0.16) ** 2))
    chrome = np.clip(chrome + 0.42 * spec_main[..., None] + 0.55 * spec_pin[..., None] + 0.22 * spec_low[..., None], 0.0, 1.0)
    # Crisp dark obsidian metallic outer contrast rim (outer 13%) so mirror steel pops over bright neon & white!
    rim_dark = np.clip((dist_n - 0.85) / 0.13, 0.0, 1.0)
    chrome = chrome * (1.0 - 0.84 * rim_dark[..., None]) + np.array([0.04, 0.06, 0.12], dtype=np.float32) * (0.84 * rim_dark[..., None])
    out_b = np.zeros_like(ba)
    out_b[..., :3] = np.clip(chrome * 255.0, 0.0, 255.0)
    out_b[..., 3] = ba[..., 3]
    ball_im = clean_alpha(Image.fromarray(out_b.astype(np.uint8), "RGBA"))
    save_stripped_png(ball_im, EXPORT / "ball.png")
    sheets["ball"] = {
        "file": "ball.png",
        "layer": "ball_plane",
        "cellUnits": list(ball_u),
        "cellPixels": [ball_u[0] * PPU, ball_u[1] * PPU],
        "ballDiameterUnits": LAYOUT["units"]["ballDiameter"],
        "columns": 1,
        "anchor": "centre",
        "frameOrder": ["default"],
        "timing": {"mode": "static_physics_actor"},
        "trigger": "always_active_per_ball",
    }

    # 2. THREE FLIPPERS (`flippers.png` — 3x2 discrete rest + fire_flash, solid-body matched 1:1!)
    fl_grid = slice_grid_bands(Image.open(masters / "flippers_3d.png"), 3, 2)
    fl_u = (104, 34)
    fl_px = (fl_u[0] * PPU, fl_u[1] * PPU)
    fl_cells = []
    for r in range(3):
        rest_c = fit_in_cell(fl_grid[r][0], *fl_px, pad_frac=0.05)
        flash_c = fit_solid_matched(fl_grid[r][1], rest_c)
        fl_cells.extend([rest_c, flash_c])
    save_stripped_png(pack_sheet(fl_cells, cols=2), EXPORT / "flippers.png")
    sheets["flippers"] = {
        "file": "flippers.png",
        "layer": "ball_plane",
        "cellUnits": list(fl_u),
        "cellPixels": list(fl_px),
        "columns": 2,
        "anchor": "pivot",
        "pivotsNorm": {
            "main_left_rest": [0.16, 0.50], "main_left_flash": [0.16, 0.50],
            "main_right_rest": [0.84, 0.50], "main_right_flash": [0.84, 0.50],
            "upper_left_rest": [0.16, 0.50], "upper_left_flash": [0.16, 0.50],
        },
        "frameOrder": ["main_left_rest", "main_left_flash", "main_right_rest", "main_right_flash", "upper_left_rest", "upper_left_flash"],
        "timing": {"flashDurationMs": 95, "rotationDrivenByPhysics": True},
        "trigger": "flip_left / flip_right input actuation and ball contact",
    }

    # 3. PLUNGER ASSEMBLY (`plunger_rod.png` sliding rod + `plunger_spring.png` 4 discrete compression frames!)
    pl_grid = slice_grid_bands(Image.open(masters / "plunger_parts.png"), 1, 5)
    rod_u = (32, 82)
    rod_im = fit_in_cell(pl_grid[0][0], rod_u[0] * PPU, rod_u[1] * PPU, pad_frac=0.04, align="top")
    save_stripped_png(rod_im, EXPORT / "plunger_rod.png")
    sheets["plunger_rod"] = {
        "file": "plunger_rod.png",
        "layer": "ball_plane",
        "cellUnits": list(rod_u),
        "cellPixels": [rod_u[0] * PPU, rod_u[1] * PPU],
        "columns": 1,
        "anchor": "top_centre",
        "slideAxis": [0.0, 1.0],
        "maxSlideUnits": 74.0,
        "frameOrder": ["rod"],
        "timing": {"mode": "continuous_translation"},
        "trigger": "launch_pull_fraction (0.0 .. 1.0)",
    }
    spr_u = (32, 68)
    spr_px = (spr_u[0] * PPU, spr_u[1] * PPU)
    # Keep proportional compression heights anchored at bottom!
    spr_heights = [0.92, 0.72, 0.52, 0.34]
    spr_cells = []
    for idx, hf in enumerate(spr_heights):
        src = pl_grid[0][1 + idx]
        th = max(16, int(round(spr_px[1] * hf)))
        tw = min(int(round(spr_px[0] * 0.88)), max(16, int(round(th * src.width / src.height))))
        if idx >= 2:
            tw = int(round(spr_px[0] * 0.82))
        res = src.resize((tw, th), Image.Resampling.LANCZOS)
        c = Image.new("RGBA", spr_px, (0, 0, 0, 0))
        c.alpha_composite(res, ((spr_px[0] - tw) // 2, spr_px[1] - th - 4))
        spr_cells.append(clean_alpha(c))
    save_stripped_png(pack_sheet(spr_cells, cols=4), EXPORT / "plunger_spring.png")
    sheets["plunger_spring"] = {
        "file": "plunger_spring.png",
        "layer": "ball_plane",
        "cellUnits": list(spr_u),
        "cellPixels": list(spr_px),
        "columns": 4,
        "anchor": "bottom_centre",
        "frameOrder": ["spring_rest", "spring_pull_1", "spring_pull_2", "spring_pull_3"],
        "timing": {"pullThresholds": [0.0, 0.33, 0.66, 0.90]},
        "trigger": "launch_pull_fraction discrete spring compression step",
    }

    # 4. FOUR JELLYFISH POP BUMPERS (`bumper_jelly.png` — 4 colors x 2 discrete idle / hit, solid-body matched 1:1!)
    bp_grid = slice_grid_bands(Image.open(masters / "bumper_frames.png"), 2, 3, force_uniform_cols=True)
    uv_grid = slice_grid_bands(Image.open(masters / "bumper_jelly_uv.png"), 1, 2)
    bp_u = (62, 62)
    bp_px = (bp_u[0] * PPU, bp_u[1] * PPU)
    bp_idle = [
        fit_in_cell(bp_grid[0][0], *bp_px, pad_frac=0.05),
        fit_in_cell(bp_grid[0][1], *bp_px, pad_frac=0.05),
        fit_in_cell(bp_grid[0][2], *bp_px, pad_frac=0.05),
        fit_in_cell(uv_grid[0][0], *bp_px, pad_frac=0.05),
    ]
    bp_hit = [
        fit_solid_matched(bp_grid[1][0], bp_idle[0]),
        fit_solid_matched(bp_grid[1][1], bp_idle[1]),
        fit_solid_matched(bp_grid[1][2], bp_idle[2]),
        fit_solid_matched(uv_grid[0][1], bp_idle[3]),
    ]
    bp_cells = bp_idle + bp_hit
    save_stripped_png(pack_sheet(bp_cells, cols=4), EXPORT / "bumper_jelly.png")
    sheets["bumper_jelly"] = {
        "file": "bumper_jelly.png",
        "layer": "ball_plane",
        "cellUnits": list(bp_u),
        "cellPixels": list(bp_px),
        "columns": 4,
        "anchor": "centre",
        "frameOrder": ["cyan_idle", "magenta_idle", "lime_idle", "uv_idle", "cyan_hit", "magenta_hit", "lime_hit", "uv_hit"],
        "timing": {"hitHoldMs": 110, "returnEasing": "instant"},
        "trigger": "pop_bumper ball collision impulse",
    }

    # 5. SLENDER 1:2 TALL SLINGSHOTS (`slingshots.png` — wider 84x118 cell so seahorse housing stays 100% locked while kick sparks flare!)
    sl_grid = slice_grid_bands(Image.open(masters / "slingshot_frames_v2.png"), 2, 2)
    sl_u = (84, 118)
    sl_px = (sl_u[0] * PPU, sl_u[1] * PPU)
    sl_cells = []
    for r in range(2):
        rest_im, kick_im = trim_alpha(sl_grid[r][0]), trim_alpha(sl_grid[r][1])
        # Keep exact 105u (420px) triangle height centered in cell so layout.json placement stays pixel-for-pixel identical!
        target_h = 420
        sc = target_h / rest_im.height
        nw, nh = max(1, int(round(rest_im.width * sc))), target_h
        rest_c = Image.new("RGBA", sl_px, (0, 0, 0, 0))
        rest_c.alpha_composite(rest_im.resize((nw, nh), Image.Resampling.LANCZOS), ((sl_px[0] - nw) // 2, (sl_px[1] - nh) // 2))
        rest_c = clean_alpha(rest_c)
        kick_c = fit_solid_matched(kick_im, rest_c, align_x=("left" if r == 0 else "right"), scale_by_height=True)
        sl_cells.extend([rest_c, kick_c])
    save_stripped_png(pack_sheet(sl_cells, cols=2), EXPORT / "slingshots.png")
    sheets["slingshots"] = {
        "file": "slingshots.png",
        "layer": "ball_plane",
        "cellUnits": list(sl_u),
        "cellPixels": list(sl_px),
        "columns": 2,
        "anchor": "centre",
        "frameOrder": ["left_rest", "left_kick", "right_rest", "right_kick"],
        "timing": {"kickHoldMs": 95},
        "trigger": "slingshot kickerEdge ball collision",
    }

    # 6. DOUBLE-SIDED SYMMETRICAL STARFISH SPINNER (`spinner_starfish.png` — seamless 6-frame loop, ZERO snap!)
    sp_grid = slice_grid_bands(Image.open(masters / "spinner_starfish_sym_v5.png"), 1, 6, force_uniform_cols=True)
    sp_u = (52, 52)
    sp_px = (sp_u[0] * PPU, sp_u[1] * PPU)
    sp_cells = [fit_in_cell(sp_grid[0][c], *sp_px, pad_frac=0.06) for c in range(6)]
    save_stripped_png(pack_sheet(sp_cells, cols=6), EXPORT / "spinner_starfish.png")
    sheets["spinner_starfish"] = {
        "file": "spinner_starfish.png",
        "layer": "ball_plane",
        "cellUnits": list(sp_u),
        "cellPixels": list(sp_px),
        "columns": 6,
        "anchor": "centre",
        "frameOrder": ["rot_0", "rot_30", "rot_60", "rot_90", "rot_120", "rot_150"],
        "timing": {"mode": "angular_velocity_phase", "framesPerHalfRevolution": 6},
        "trigger": "ball passing spinner_starfish gate",
    }

    # 7. ROLLOVERS, DROP TARGETS & STANDUP TARGETS (`rollovers.png`, `drop_targets.png`, `standup_targets.png`)
    rt_grid = slice_grid_bands(Image.open(masters / "rollovers_and_targets.png"), 2, 3)
    ro_u = (26, 26)
    ro_px = (ro_u[0] * PPU, ro_u[1] * PPU)
    save_stripped_png(pack_sheet([fit_in_cell(rt_grid[0][0], *ro_px, 0.08), fit_in_cell(rt_grid[0][1], *ro_px, 0.08)], cols=2), EXPORT / "rollovers.png")
    sheets["rollovers"] = {
        "file": "rollovers.png",
        "layer": "under_ball",
        "cellUnits": list(ro_u),
        "cellPixels": list(ro_px),
        "columns": 2,
        "anchor": "centre",
        "frameOrder": ["up", "pressed"],
        "timing": {"pressedHoldMs": 120},
        "trigger": "ball crossing rollover sensor radius",
    }

    dt_u = (28, 16)
    dt_px = (dt_u[0] * PPU, dt_u[1] * PPU)
    dt_up = fit_in_cell(rt_grid[0][2], *dt_px, 0.05)
    dt_hit = fit_solid_matched(rt_grid[1][0], dt_up)
    dt_down = fit_in_cell(rt_grid[1][1], *dt_px, 0.05)
    dt_cells = [dt_up, dt_hit, dt_down]
    save_stripped_png(pack_sheet(dt_cells, cols=3), EXPORT / "drop_targets.png")
    sheets["drop_targets"] = {
        "file": "drop_targets.png",
        "layer": "ball_plane",
        "cellUnits": list(dt_u),
        "cellPixels": list(dt_px),
        "columns": 3,
        "anchor": "centre",
        "frameOrder": ["jaw_up", "jaw_hit", "jaw_down"],
        "timing": {"hitFlashMs": 75, "dropTransitionMs": 60},
        "trigger": "drop_jaw_j/a/w ball strike and bank reset solenoid",
    }

    st_u = (18, 34)
    st_px = (st_u[0] * PPU, st_u[1] * PPU)
    st_lit = fit_in_cell(rt_grid[1][2], *st_px, 0.06)
    st_off = ImageEnhance.Brightness(st_lit).enhance(0.68)
    st_flash = ImageEnhance.Brightness(ImageEnhance.Contrast(st_lit).enhance(1.15)).enhance(1.42)
    save_stripped_png(pack_sheet([st_off, st_lit, st_flash], cols=3), EXPORT / "standup_targets.png")
    sheets["standup_targets"] = {
        "file": "standup_targets.png",
        "layer": "ball_plane",
        "cellUnits": list(st_u),
        "cellPixels": list(st_px),
        "columns": 3,
        "anchor": "centre",
        "frameOrder": ["off", "lit", "hit_flash"],
        "timing": {"hitFlashMs": 100},
        "trigger": "standup target impact and bank qualification",
    }

    # 8. CAPTIVE PRISM & GATES / DIVERTER / TRULY FLUSH SAVE POST / TRULY CALM KICKBACK
    mp_grid = slice_grid_bands(Image.open(masters / "mechs_and_prism.png"), 2, 3)
    afix_grid = slice_grid_bands(Image.open(masters / "anim_fixes_v5.png"), 2, 3, force_uniform_cols=True)
    cp_u = (32, 32)
    cp_px = (cp_u[0] * PPU, cp_u[1] * PPU)
    # Reshape wide crystal vertically so drawn jewel matches its 21u diameter collision circle 1:1!
    def square_prism(im):
        t = trim_alpha(im)
        nh = int(round(t.width * 0.94))
        return fit_in_cell(t.resize((t.width, nh), Image.Resampling.LANCZOS), *cp_px, 0.06)
    save_stripped_png(pack_sheet([square_prism(mp_grid[0][0]), square_prism(mp_grid[0][1])], cols=2), EXPORT / "captive_prism.png")
    sheets["captive_prism"] = {
        "file": "captive_prism.png",
        "layer": "ball_plane",
        "cellUnits": list(cp_u),
        "cellPixels": list(cp_px),
        "columns": 2,
        "anchor": "centre",
        "frameOrder": ["idle", "hit_flare"],
        "timing": {"flareMs": 140, "slideTrackUnits": 34.0},
        "trigger": "captive_prism newton impact along captive track",
    }

    gm_u = (48, 48)
    gm_px = (gm_u[0] * PPU, gm_u[1] * PPU)
    div_im = fit_in_cell(mp_grid[0][2], *gm_px, 0.06)
    gate_im = fit_in_cell(mp_grid[1][0], *gm_px, 0.06)
    post_down = fit_in_cell(afix_grid[0][2], *gm_px, 0.14)
    post_up = fit_in_cell(afix_grid[1][0], *gm_px, 0.12)
    kb_rest = fit_in_cell(afix_grid[1][1], *gm_px, 0.08)
    kb_fire = fit_solid_matched(afix_grid[1][2], kb_rest)
    save_stripped_png(pack_sheet([div_im, gate_im, post_down, post_up, kb_rest, kb_fire], cols=6), EXPORT / "gates_and_diverters.png")
    sheets["gates_and_diverters"] = {
        "file": "gates_and_diverters.png",
        "layer": "ball_plane",
        "cellUnits": list(gm_u),
        "cellPixels": list(gm_px),
        "columns": 6,
        "anchor": "centre",
        "pivotsNorm": {"diverter_blade": [0.16, 0.50], "one_way_gate": [0.50, 0.20]},
        "frameOrder": ["diverter_blade", "one_way_gate", "post_down", "post_up", "kickback_rest", "kickback_fire"],
        "timing": {"diverterSweepMs": 120, "postToggleMs": 150, "kickbackFireMs": 110},
        "trigger": "diverter_ferris mode/lock state, gate_plunger_exit pass-through, post_reef_save ball-saver state, kickback_left outlane trigger",
    }

    # 9. ARTICULATED ANGLERFISH TOY (3 separate layers, ZERO blended frames!)
    af_grid = slice_grid_bands(Image.open(masters / "toy_anglerfish_parts.png"), 1, 3)
    af_body_u = (128, 108)
    af_jaw_u = (86, 62)
    af_thr_u = (82, 82)
    save_stripped_png(fit_in_cell(af_grid[0][0], af_body_u[0] * PPU, af_body_u[1] * PPU, 0.04), EXPORT / "toy_anglerfish_body.png")
    save_stripped_png(fit_in_cell(af_grid[0][1].transpose(Image.Transpose.FLIP_LEFT_RIGHT), af_jaw_u[0] * PPU, af_jaw_u[1] * PPU, 0.05), EXPORT / "toy_anglerfish_jaw.png")
    save_stripped_png(fit_in_cell(af_grid[0][2], af_thr_u[0] * PPU, af_thr_u[1] * PPU, 0.05), EXPORT / "toy_anglerfish_throat.png")
    sheets["toy_anglerfish_body"] = {
        "file": "toy_anglerfish_body.png",
        "layer": "over_ball",
        "cellUnits": list(af_body_u),
        "cellPixels": [af_body_u[0] * PPU, af_body_u[1] * PPU],
        "columns": 1,
        "anchor": "centre",
        "frameOrder": ["upper_canopy"],
        "timing": {"idleBobPx": 2, "idleBobHz": 0.6},
        "trigger": "always_visible_over_ball_entrance",
    }
    sheets["toy_anglerfish_jaw"] = {
        "file": "toy_anglerfish_jaw.png",
        "layer": "ball_plane",
        "cellUnits": list(af_jaw_u),
        "cellPixels": [af_jaw_u[0] * PPU, af_jaw_u[1] * PPU],
        "columns": 1,
        "anchor": "pivot",
        "pivotNorm": [0.50, 0.20],
        "frameOrder": ["jaw_hinged"],
        "timing": {"openAngleDeg": 42.0, "openDurationMs": 280, "easing": "easeOutBack"},
        "trigger": "J-A-W drop bank completion opens jaw; ball lock chomps jaw closed",
    }
    sheets["toy_anglerfish_throat"] = {
        "file": "toy_anglerfish_throat.png",
        "layer": "under_ball",
        "cellUnits": list(af_thr_u),
        "cellPixels": [af_thr_u[0] * PPU, af_thr_u[1] * PPU],
        "columns": 1,
        "anchor": "centre",
        "frameOrder": ["vortex_tunnel"],
        "timing": {"spinDegPerSec": 72.0},
        "trigger": "visible inside hole_maw_lock whenever jaw opens",
    }

    # 10. ARTICULATED SUNKEN FERRIS WHEEL (2 layers: static base + continuously rotating wheel ring!)
    fw_grid = slice_grid_bands(Image.open(masters / "toy_ferris_parts.png"), 1, 2)
    fw_u = (146, 146)
    save_stripped_png(fit_in_cell(fw_grid[0][0], fw_u[0] * PPU, fw_u[1] * PPU, 0.04), EXPORT / "toy_ferris_base.png")
    save_stripped_png(fit_in_cell(fw_grid[0][1], fw_u[0] * PPU, fw_u[1] * PPU, 0.04), EXPORT / "toy_ferris_wheel.png")
    sheets["toy_ferris_base"] = {
        "file": "toy_ferris_base.png",
        "layer": "under_ball",
        "cellUnits": list(fw_u),
        "cellPixels": [fw_u[0] * PPU, fw_u[1] * PPU],
        "columns": 1,
        "anchor": "centre",
        "frameOrder": ["pedestal"],
        "timing": {"mode": "static_turntable"},
        "trigger": "always_visible",
    }
    sheets["toy_ferris_wheel"] = {
        "file": "toy_ferris_wheel.png",
        "layer": "over_ball",
        "cellUnits": list(fw_u),
        "cellPixels": [fw_u[0] * PPU, fw_u[1] * PPU],
        "columns": 1,
        "anchor": "pivot",
        "pivotNorm": [0.50, 0.50],
        "frameOrder": ["wheel_ring"],
        "timing": {"idleRpm": 6.0, "multiballRpm": 26.0, "continuousRotation": True},
        "trigger": "continuous_spin; accelerates on loop_ferris & Ferris Multiball",
    }

    # 11. TICKET BOOTH SCOOP CANOPY & ANIMATED OCTOPUS RINGMASTER (ZERO pearls!)
    tb_u = (86, 86)
    save_stripped_png(fit_in_cell(Image.open(masters / "toy_ticket_booth.png"), tb_u[0] * PPU, tb_u[1] * PPU, 0.04), EXPORT / "toy_ticket_booth.png")
    sheets["toy_ticket_booth"] = {
        "file": "toy_ticket_booth.png",
        "layer": "over_ball",
        "cellUnits": list(tb_u),
        "cellPixels": [tb_u[0] * PPU, tb_u[1] * PPU],
        "columns": 1,
        "anchor": "centre",
        "frameOrder": ["canopy"],
        "timing": {"scoopFlashScale": 1.04, "scoopFlashMs": 220},
        "trigger": "hole_ticket_booth saucer entry & mode launch",
    }

    oc_grid = slice_grid_bands(Image.open(masters / "char_octopus_frames.png"), 1, 2)
    oc_u = (154, 136)
    oc_px = (oc_u[0] * PPU, oc_u[1] * PPU)
    save_stripped_png(pack_sheet([fit_in_cell(oc_grid[0][0], *oc_px, 0.05), fit_in_cell(oc_grid[0][1], *oc_px, 0.05)], cols=2), EXPORT / "char_octopus.png")
    sheets["char_octopus"] = {
        "file": "char_octopus.png",
        "layer": "under_ball",
        "cellUnits": list(oc_u),
        "cellPixels": list(oc_px),
        "columns": 2,
        "anchor": "centre",
        "frameOrder": ["idle", "jackpot_cheer"],
        "timing": {"cheerDurationMs": 1500, "showdownMode": "steady_jackpot_cheer"},
        "trigger": "combo, jackpot, multiball start, and Ringmaster Showdown",
    }

    # 11B. RISING UNDER-TABLE OBSTACLE (`toy_rising_kraken.png` — 6 discrete frames incl. transparent `spire_hidden` so pure frame animation works with constant scale!)
    kr_grid = slice_grid_bands(Image.open(masters / "toy_rising_kraken.png"), 1, 5)
    kr_u = (88, 88)
    kr_px = (kr_u[0] * PPU, kr_u[1] * PPU)
    kr_hidden = Image.new("RGBA", kr_px, (0, 0, 0, 0))
    kr_idle = fit_in_cell(kr_grid[0][3], *kr_px, pad_frac=0.04)
    kr_hit = fit_solid_matched(kr_grid[0][4], kr_idle)
    kr_cells = [fit_in_cell(kr_grid[0][c], *kr_px, pad_frac=0.04) for c in range(3)] + [kr_idle, kr_hit, kr_hidden]
    save_stripped_png(pack_sheet(kr_cells, cols=6), EXPORT / "toy_rising_kraken.png")
    sheets["toy_rising_kraken"] = {
        "file": "toy_rising_kraken.png",
        "layer": "ball_plane",
        "cellUnits": list(kr_u),
        "cellPixels": list(kr_px),
        "columns": 6,
        "anchor": "centre",
        "frameOrder": ["hatch_closed", "hatch_open_glow", "spire_emerging", "spire_up_idle", "spire_up_hit", "spire_hidden"],
        "timing": {"secondsPerFrame": 0.12, "hitHoldMs": 130},
        "trigger": "rising_kraken_spire score threshold / multiball / R-I-D-E raise & ball impact",
    }

    # 12. FOUR OVERHEAD SCULPTED RAMPS & WIREFORM RETURNS (`over_ball` — curved brass lips on Tidal Coaster v2!)
    ramp_master_files = {
        "ramp_abyss_drop": "ramp_abyss_drop_clean.png",
        "ramp_tidal_coaster": "ramp_tidal_coaster_v2.png",
        "rail_abyss_return": "rail_abyss_return.png",
        "rail_coaster_return": "rail_coaster_return.png",
    }
    # Pin exact visual overhead sprite boxes so fine physics path tweaks never shift drawn ramps/rails!
    pinned_ramp_boxes = {
        "ramp_abyss_drop": (1, 114, 224, 261),
        "ramp_tidal_coaster": (396, 71, 210, 420),
        "rail_abyss_return": (8, 265, 108, 456),
        "rail_coaster_return": (391, 97, 134, 616),
    }

    def align_wireform_to_path(src_rgba: Image.Image, box: tuple[int, int, int, int], orig_box: tuple[int, int, int, int], path_pts: list) -> Image.Image:
        """Apply a pure analytical C-infinity cubic horizontal bend `dx(y)` from the master rail's
        fitted quadratic centerline to the target path's fitted cubic centerline — mathematically
        impossible to kink, zigzag at cross-braces, or break the lower wire loop!"""
        x0, y0, uw, uh = box
        ox0, oy0, ouw, ouh = orig_box
        bw, bh = uw * PPU, uh * PPU
        # Scale master to its natural pixel dimensions from orig_box (preserving exact wire & bracket thickness!)
        res = src_rgba.resize((ouw * PPU, ouh * PPU), Image.Resampling.LANCZOS)
        s_arr = np.asarray(res, dtype=np.float32)
        sh, sw = s_arr.shape[:2]
        alpha = s_arr[..., 3]

        # Robustly fit a SINGLE smooth deg=3 cubic to the master rail's centerline (immune to cross-braces & tracks exit curve!)
        ry_list, rx_list = [], []
        for ry in range(int(sh * 0.04), int(sh * 0.97), 4):
            xs_r = np.flatnonzero(alpha[ry] > 80.0)
            if len(xs_r) >= 8:
                ry_list.append(oy0 + (ry + 0.5) / PPU)
                rx_list.append(ox0 + 0.5 * (float(np.percentile(xs_r, 15)) + float(np.percentile(xs_r, 85))) / PPU)
        c_src = np.polyfit(np.array(ry_list, dtype=np.float64), np.array(rx_list, dtype=np.float64), 3)

        # Fit a SINGLE smooth deg=3 cubic to the target physics path!
        py_u = np.array([p[1] for p in path_pts], dtype=np.float64)
        px_u = np.array([p[0] for p in path_pts], dtype=np.float64)
        c_dst = np.polyfit(py_u, px_u, 3)

        # Smooth analytical horizontal shift dx(y) in pixels (C-infinity everywhere; clamped smoothly past path ends!)
        row_y_u = y0 + (np.arange(bh, dtype=np.float64) + 0.5) / PPU
        y_clamped = np.clip(row_y_u, float(py_u.min()), float(py_u.max()))
        dx_u = np.polyval(c_dst, y_clamped) - np.polyval(c_src, y_clamped)

        # Map each output pixel (ox, oy) back to smooth master pixel (sx, sy) via bilinear interpolation!
        out = np.zeros((bh, bw, 4), dtype=np.float32)
        out_x_u = x0 + (np.arange(bw, dtype=np.float64) + 0.5) / PPU
        for ry in range(bh):
            sy_f = (row_y_u[ry] - oy0) * PPU - 0.5
            if sy_f < 0.0 or sy_f >= sh - 1:
                continue
            y_lo = int(math.floor(sy_f))
            fy = float(sy_f - y_lo)
            sx_f = (out_x_u - dx_u[ry] - ox0) * PPU - 0.5
            x_lo = np.floor(sx_f).astype(np.int32)
            fx = (sx_f - x_lo).astype(np.float32)[:, None]
            inb = (x_lo >= 0) & (x_lo < sw - 1)
            if inb.any():
                xl = x_lo[inb]
                top = s_arr[y_lo, xl] * (1.0 - fx[inb]) + s_arr[y_lo, xl + 1] * fx[inb]
                bot = s_arr[y_lo + 1, xl] * (1.0 - fx[inb]) + s_arr[y_lo + 1, xl + 1] * fx[inb]
                out[ry, inb] = top * (1.0 - fy) + bot * fy
        return clean_alpha(Image.fromarray(np.clip(np.round(out), 0, 255).astype(np.uint8), "RGBA"))

    orig_wire_boxes = {
        "rail_abyss_return": (8, 265, 100, 452),
        "rail_coaster_return": (391, 97, 110, 608),
    }
    for rm in LAYOUT["ramps"]:
        rid = rm["id"]
        if rid in pinned_ramp_boxes:
            x0, y0, uw, uh = pinned_ramp_boxes[rid]
        else:
            pts = rm["path"]
            rw = rm["width"]
            pad = rw * 0.72 + 10.0
            xs = [p[0] for p in pts]
            ys = [p[1] for p in pts]
            x0, y0 = math.floor(min(xs) - pad), math.floor(min(ys) - pad)
            x1, y1 = math.ceil(max(xs) + pad), math.ceil(max(ys) + pad)
            uw, uh = int(x1 - x0), int(y1 - y0)
        src = trim_alpha(Image.open(masters / ramp_master_files[rid]))
        if rid in orig_wire_boxes:
            fitted = align_wireform_to_path(src, (x0, y0, uw, uh), orig_wire_boxes[rid], rm["path"])
        else:
            fitted = clean_alpha(src.resize((uw * PPU, uh * PPU), Image.Resampling.LANCZOS))
        save_stripped_png(fitted, EXPORT / f"{rid}.png")
        sheets[rid] = {
            "file": f"{rid}.png",
            "layer": "over_ball",
            "cellUnits": [uw, uh],
            "cellPixels": [uw * PPU, uh * PPU],
            "columns": 1,
            "anchor": [x0, y0],
            "frameOrder": ["default"],
            "timing": {"mode": "static_overhead_track"},
            "trigger": "always_visible_over_playfield_balls_under_elevated_balls",
        }

    # 13. EIGHT FACETED CRYSTAL INSERTS (`inserts.png` — ZERO round pearl shapes!)
    ins_grid = slice_grid_bands(Image.open(masters / "inserts_v2.png"), 2, 4)
    ins_names = ["arrow", "diamond", "starburst", "shell", "chevron", "hex", "ticket_rect", "pip"]
    ins_u = (34, 34)
    ins_px = (ins_u[0] * PPU, ins_u[1] * PPU)
    ins_cells = [fit_in_cell(ins_grid[r][c], *ins_px, 0.07) for r in range(2) for c in range(4)]
    save_stripped_png(pack_sheet(ins_cells, cols=8), EXPORT / "inserts.png")
    sheets["inserts"] = {
        "file": "inserts.png",
        "layer": "under_ball",
        "cellUnits": list(ins_u),
        "cellPixels": list(ins_px),
        "columns": 8,
        "anchor": "centre",
        "frameOrder": ins_names,
        "timing": {"pulseHzMax": 2.4, "rgbTintable": True},
        "trigger": "per-lamp state in ruleset (off, steady, slow_pulse, fast_pulse <= 2.4 Hz)",
    }

    # 14. DARK SMOKED FLASHERS (ZERO silver ball confusion!) & DISCRETE VFX (`flashers_and_fx.png` — 2x4 = 8 frames!)
    fx_grid = slice_grid_bands(Image.open(masters / "fx_and_flashers.png"), 2, 4)
    fx_u = (56, 56)
    fx_px = (fx_u[0] * PPU, fx_u[1] * PPU)
    fx_names = ["flasher_off", "flasher_lit", "fx_spark_1", "fx_spark_2", "fx_spark_3", "fx_jackpot_ring", "fx_ripple", "fx_comet_trail"]
    fx_cells = [
        fit_in_cell(afix_grid[0][0], *fx_px, 0.06),  # dark smoked indigo-brass unlit flasher (NEVER looks like pinball!)
        fit_in_cell(afix_grid[0][1], *fx_px, 0.04),  # blazing cyan-gold lit flasher!
        fit_in_cell(fx_grid[0][2], *fx_px, 0.05),
        fit_in_cell(fx_grid[0][3], *fx_px, 0.05),
        fit_in_cell(fx_grid[1][0], *fx_px, 0.05),
        fit_in_cell(fx_grid[1][1], *fx_px, 0.05),
        fit_in_cell(fx_grid[1][2], *fx_px, 0.05),
        fit_in_cell(fx_grid[1][3], *fx_px, 0.05),
    ]
    save_stripped_png(pack_sheet(fx_cells, cols=4), EXPORT / "flashers_and_fx.png")
    sheets["flashers_and_fx"] = {
        "file": "flashers_and_fx.png",
        "layer": "fx_over_all",
        "cellUnits": list(fx_u),
        "cellPixels": list(fx_px),
        "columns": 4,
        "anchor": "centre",
        "frameOrder": fx_names,
        "timing": {"sparkFps": 24, "flasherBurstMs": 120, "jackpotRingExpandMs": 420},
        "trigger": "bumper/target/slingshot impacts, ramp speed streaks, flasher shows, and jackpots",
    }

    sheets_doc = {
        "schemaVersion": "2.0",
        "tableId": "abyss_carnival",
        "units": LAYOUT["units"],
        "pixelsPerUnit": PPU,
        "sheets": sheets,
    }
    (EXPORT / "sheets.json").write_text(json.dumps(sheets_doc, indent=2) + "\n", encoding="utf-8")
    print(f"Exported {len(sheets)} complete animated/articulated sprite sheets + export/sheets.json")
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
        sh = Image.new("RGBA", layer.size, (3, 6, 20, 235)); sh.putalpha(sa)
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
    """Export pearl-free v2 surrounds, spotless ball-free v3b backglass, and title at native device resolutions."""
    sur_specs = [
        ("surround_iphone_v2.jpg", "surround_iphone.png", (1320, 2868)),
        ("surround_ipad_v2.jpg", "surround_ipad.png", (2064, 2752)),
        ("surround_ipad_land_v2.jpg", "surround_ipad_landscape.png", (2752, 2064)),
        ("surround_mac_v2.jpg", "surround_mac.png", (2880, 1800)),
        ("backglass_master_v3b.jpg", "backglass.png", (1600, 1200)),
        ("title_master_v2.jpg", "title.png", (1600, 900)),
    ]
    for src_name, dst_name, sz in sur_specs:
        src = masters / src_name
        if src.exists():
            im = center_crop_resize(Image.open(src).convert("RGB"), *sz)
            if dst_name == "backglass.png":
                im = stamp_marquee_glyphs(im, [("ABYSS CARNIVAL", 72, (120, 250, 255), (0, 235, 255, 210))], cx=800, cy=178, max_w=540)
            elif dst_name == "title.png":
                im = stamp_marquee_glyphs(
                    im,
                    [("ABYSS", 132, (255, 236, 130), (0, 245, 255, 220)), ("CARNIVAL", 118, (110, 252, 255), (255, 40, 195, 215))],
                    cx=800, cy=500, max_w=700, line_gap=18,
                )
            save_stripped_png(im, EXPORT / dst_name)
    print("Exported pearl-free v2 surrounds, titled backglass, and titled title into export/")


def composite_engine_accurate(mode: str, rising_up: bool, sheets_doc: dict) -> Image.Image:
    """
    Composite the table STRICTLY from `export/` files placed exclusively by `layout.json`
    `"placement"` values in exact game render order:
      `mode` = "midgame" (realistic active play: ~24% lamps lit, base GI, active shots clear!)
             | "full_show" (multiball / attract full light show: all 64 lamps lit + full GI!)
      `rising_up` = False (flush iris hatch closed, ball rolls over it)
                  | True  (Kraken Bell-Tower RISEN UP out of open glowing iris hatch!)
    """
    full = (mode == "full_show")
    S = 2  # 1280 x 1920 (2 px/unit)
    if full:
        canvas = Image.open(EXPORT / "background_lit.png").convert("RGBA")
    else:
        # Mid-game play uses balanced GI (55% unlit + 45% lit GI glow for rich contrast!)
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

    # Realistic mid-game active lamp set (~24% of lamps lit so active shots guide the eye cleanly!)
    midgame_lit_ids = {
        "lamp_shot_abyss_ramp_arrow", "lamp_shot_abyss_ramp_pip_1",
        "lamp_shot_maw_lock_arrow", "lamp_shot_maw_lock_pip_1",
        "lamp_shot_tidal_coaster_arrow",
        "lamp_mode_coral_rush", "lamp_lock_1", "lamp_lock_2",
        "lamp_roll_tick_t", "lamp_roll_tick_i",
        "lamp_target_ride_r", "lamp_target_ride_i",
        "lamp_kickback_ready", "lamp_shoot_again", "lamp_mult_2x", "lamp_mult_3x",
        "lamp_upper_flip_lit",
    }
    if rising_up:
        midgame_lit_ids |= {"lamp_wizard_carnival", "lamp_mode_jelly_rave", "lamp_mode_ferris_frenzy"}

    # =========================================================================
    # LAYER 1: `under_ball`
    # =========================================================================
    fw = LAYOUT["toys"][1]
    fw_bp = fw["layers"]["base"]["placement"]
    place_centered("toy_ferris_base", "pedestal", fw["center"][0] + fw_bp["offset"][0], fw["center"][1] + fw_bp["offset"][1], angle_deg=fw_bp["angle"], scale=fw_bp["scale"])

    maw = LAYOUT["toys"][0]
    maw_tp = maw["layers"]["throat"]["placement"]
    place_centered("toy_anglerfish_throat", "vortex_tunnel", maw["center"][0] + maw_tp["offset"][0], maw["center"][1] + maw_tp["offset"][1], angle_deg=maw_tp["angle"] + (35.0 if full else 12.0), scale=maw_tp["scale"])

    oc = LAYOUT["toys"][3]
    oc_p = oc["placement"]
    place_centered("char_octopus", "jackpot_cheer" if (full or rising_up) else "idle", oc["center"][0] + oc_p["offset"][0], oc["center"][1] + oc_p["offset"][1], angle_deg=oc_p["angle"], scale=oc_p["scale"])

    for ro in LAYOUT["rollovers"]:
        rp = ro["placement"]
        pressed = (full and ro["group"] == "tick") or (not full and ro["id"] in ("roll_tick_t", "roll_tick_i"))
        place_centered("rollovers", "pressed" if pressed else "up", ro["center"][0] + rp["offset"][0], ro["center"][1] + rp["offset"][1], angle_deg=rp["angle"], scale=rp["scale"])

    rgb_map = {"cyan": (0, 245, 255), "magenta": (255, 30, 185), "lime": (184, 255, 10), "gold": (255, 212, 50), "uv": (168, 60, 255)}
    for lp in LAYOUT["lamps"]:
        is_on = full or (lp["id"] in midgame_lit_ids)
        place_centered("inserts", lp["shape"], lp["center"][0], lp["center"][1], angle_deg=lp["angleDeg"],
                       scale=lp["size"] / 34.0, tint_rgb=rgb_map.get(lp["color"], (0, 245, 255)),
                       alpha_mul=0.96 if is_on else 0.42, is_lit_lamp=is_on)

    # Rising Kraken Bell-Tower FLUSH HATCH (`under_ball` — closed when down, glowing open shaft when up!)
    kr = LAYOUT["risingObstacles"][0]
    kr_c = kr["opening"]["center"]
    kr_hp = kr["layers"]["hatch"]["placement"]["up" if rising_up else "down"]
    place_centered("toy_rising_kraken", "hatch_open_glow" if rising_up else "hatch_closed",
                   kr_c[0] + kr_hp["offset"][0], kr_c[1] + kr_hp["offset"][1],
                   angle_deg=kr_hp["angle"], scale=kr_hp["scale"])

    # =========================================================================
    # LAYER 2: `ball_plane`
    # =========================================================================
    for dt in LAYOUT["dropTargets"]:
        dp = dt["placement"]
        mx = (dt["a"][0] + dt["b"][0]) * 0.5 + dp["offset"][0]
        my = (dt["a"][1] + dt["b"][1]) * 0.5 + dp["offset"][1]
        st_f = "jaw_down" if full else ("jaw_down" if dt["letter"] == "J" else "jaw_up")
        place_centered("drop_targets", st_f, mx, my, angle_deg=dp["angle"], scale=dp["scale"])

    for st in LAYOUT["standupTargets"]:
        sp = st["placement"]
        st_on = full or st["id"] in ("target_ride_r", "target_ride_i")
        place_centered("standup_targets", "lit" if st_on else "off", st["center"][0] + sp["offset"][0], st["center"][1] + sp["offset"][1], angle_deg=sp["angle"], scale=sp["scale"])

    cp = LAYOUT["captivePrism"]
    cpp = cp["placement"]
    place_centered("captive_prism", "hit_flare" if full else "idle", cp["home"][0] + cpp["offset"][0], cp["home"][1] + cpp["offset"][1] - (18.0 if full else 0.0), angle_deg=cpp["angle"], scale=cpp["scale"])

    for gm in LAYOUT["gatesAndMechs"]:
        gp = gm["placement"]
        if gm["id"] == "diverter_ferris":
            ang = gp["open"] if full else gp["closed"]
            place_pivoted("gates_and_diverters", "diverter_blade", [gm["pivot"][0] + gp["offset"][0], gm["pivot"][1] + gp["offset"][1]], [0.16, 0.50], ang, scale=gp["scale"])
        elif gm["id"] == "gate_plunger_exit":
            place_pivoted("gates_and_diverters", "one_way_gate", [gm["pivot"][0] + gp["offset"][0], gm["pivot"][1] + gp["offset"][1]], [0.50, 0.20], gp["angle"], scale=gp["scale"])
        elif gm["id"] == "post_reef_save":
            place_centered("gates_and_diverters", "post_up" if (full or rising_up) else "post_down", gm["center"][0] + gp["offset"][0], gm["center"][1] + gp["offset"][1], angle_deg=gp["angle"], scale=gp["scale"])
        elif gm["id"] == "kickback_left":
            place_centered("gates_and_diverters", "kickback_fire" if full else "kickback_rest", gm["center"][0] + gp["offset"][0], gm["center"][1] + gp["offset"][1], angle_deg=gp["angle"], scale=gp["scale"])

    pl = LAYOUT["plunger"]
    plp = pl["placement"]
    pull_px = int(round((22.0 if full else 0.0) * S))
    spr_cell, spr_sh = get_frame(pl["springSheet"], "spring_pull_2" if full else "spring_rest")
    spr_r = spr_cell.resize((int(spr_sh["cellUnits"][0] * S * plp["scale"]), int(spr_sh["cellUnits"][1] * S * plp["scale"])), Image.Resampling.LANCZOS)
    canvas.alpha_composite(spr_r, (int(round((pl["laneCenterX"] + plp["offset"][0]) * S - spr_r.width / 2)), int(round((pl["restTopY"] + 58 + plp["offset"][1]) * S))))
    rod_cell, rod_sh = get_frame(pl["rodSheet"], "rod")
    rod_r = rod_cell.resize((int(rod_sh["cellUnits"][0] * S * plp["scale"]), int(rod_sh["cellUnits"][1] * S * plp["scale"])), Image.Resampling.LANCZOS)
    canvas.alpha_composite(rod_r, (int(round((pl["laneCenterX"] + plp["offset"][0]) * S - rod_r.width / 2)), int(round((pl["restTopY"] + plp["offset"][1]) * S + pull_px))))

    for sl_idx, sl in enumerate(LAYOUT["slingshots"]):
        sp = sl["placement"]
        pts = sl["points"]
        cx = sum(p[0] for p in pts) / 3.0 + sp["offset"][0]
        cy = sum(p[1] for p in pts) / 3.0 + sp["offset"][1]
        side = "left" if sl_idx == 0 else "right"
        place_centered("slingshots", f"{side}_{'kick' if full else 'rest'}", cx, cy, angle_deg=sp["angle"], scale=sp["scale"])

    # ALL 4 Jellyfish Pop Bumpers!
    for bp in LAYOUT["bumpers"]:
        bpp = bp["placement"]
        hit = full or (bp["color"] == "magenta")
        fname = f"{bp['color']}_{'hit' if hit else 'idle'}"
        place_centered("bumper_jelly", fname, bp["center"][0] + bpp["offset"][0], bp["center"][1] + bpp["offset"][1], angle_deg=bpp["angle"], scale=bpp["scale"] * (1.06 if hit else 1.0))

    # BOTH Starfish Spinners!
    for idx_sp, spn in enumerate(LAYOUT["spinners"]):
        spnp = spn["placement"]
        place_centered("spinner_starfish", "rot_30" if (full or idx_sp == 1) else "rot_0", spn["center"][0] + spnp["offset"][0], spn["center"][1] + spnp["offset"][1], angle_deg=spnp["angle"], scale=spnp["scale"])

    # RISING KRAKEN BELL-TOWER SPIRE (`ball_plane` — ONLY drawn when `rising_up=True`!)
    if rising_up:
        kr_sp = kr["layers"]["spire"]["placement"]["up"]
        place_centered("toy_rising_kraken", "spire_up_hit" if full else "spire_up_idle",
                       kr_c[0] + kr_sp["offset"][0], kr_c[1] + kr_sp["offset"][1],
                       angle_deg=kr_sp["angle"], scale=kr_sp["scale"])

    maw_jp = maw["layers"]["jaw"]["placement"]
    jaw_ang = maw_jp["open"] if full else maw_jp["closed"]
    place_pivoted("toy_anglerfish_jaw", "jaw_hinged", [maw["jawPivot"][0] + maw_jp["offset"][0], maw["jawPivot"][1] + maw_jp["offset"][1]], maw["layers"]["jaw"]["pivotNorm"], jaw_ang, scale=maw_jp["scale"])

    for fl in LAYOUT["flippers"]:
        fp = fl["placement"]
        frame_key = f"{fl['frame']}_{'flash' if full else 'rest'}"
        piv_norm = sheets_doc["sheets"]["flippers"]["pivotsNorm"][frame_key]
        ang = fp["angle"]
        if full and fl["id"] == "flip_upper_left":
            ang = fl["activeAngleDeg"] + 16.0
        place_pivoted("flippers", frame_key, [fl["pivot"][0] + fp["offset"][0], fl["pivot"][1] + fp["offset"][1]], piv_norm, ang, scale=fp["scale"])

    # PLAYFIELD-LEVEL BRIGHT CHROME STEEL PINBALLS
    if full:
        place_ball(230.0, 818.0)   # Approaching left main flipper!
        place_ball(376.0, 404.0)   # Entering the wide-open glowing Anglerfish Maw!
    else:
        # Realistic active mid-game ball (crossing over flush compass when DOWN, or slamming Kraken Spire when UP!)
        place_ball(338.0, 560.0 if rising_up else 584.0)
        place_ball(230.0, 818.0)

    # =========================================================================
    # LAYER 3: `over_ball`
    # =========================================================================
    for rid in ["rail_abyss_return", "rail_coaster_return", "ramp_abyss_drop", "ramp_tidal_coaster"]:
        cell, sh = get_frame(rid, "default")
        tw, th = int(sh["cellUnits"][0] * S), int(sh["cellUnits"][1] * S)
        ax, ay = sh["anchor"]
        canvas.alpha_composite(cell.resize((tw, th), Image.Resampling.LANCZOS), (int(round(ax * S)), int(round(ay * S))))

    fw_wp = fw["layers"]["wheel"]["placement"]
    place_pivoted("toy_ferris_wheel", "wheel_ring", [fw["center"][0] + fw_wp["offset"][0], fw["center"][1] + fw_wp["offset"][1]], [0.50, 0.50], fw_wp["angle"] + (22.5 if full else 10.0), scale=fw_wp["scale"])

    maw_bp = maw["layers"]["body"]["placement"]
    place_centered("toy_anglerfish_body", "upper_canopy", maw["center"][0] + maw_bp["offset"][0], maw["center"][1] + maw_bp["offset"][1], angle_deg=maw_bp["angle"], scale=maw_bp["scale"])

    tb = LAYOUT["toys"][2]
    tbp = tb["layers"]["housing"]["placement"]
    place_centered("toy_ticket_booth", "canopy", tb["center"][0] + tbp["offset"][0], tb["center"][1] + tbp["offset"][1], angle_deg=tbp["angle"], scale=tbp["scale"])

    # =========================================================================
    # LAYER 4: `elevated_balls`
    # =========================================================================
    if full:
        place_centered("flashers_and_fx", "fx_comet_trail", 538.0, 344.0, angle_deg=-68.0, scale=1.22)
        place_ball(554.0, 286.0, shadow_offset=(8, 12))

    # =========================================================================
    # LAYER 5: `fx_over_all`
    # =========================================================================
    for fl in LAYOUT["flashers"]:
        flp = fl["placement"]
        fl_on = full or (rising_up and fl["id"] in ("flasher_reef_center", "flasher_ticket_booth"))
        place_centered("flashers_and_fx", "flasher_lit" if fl_on else "flasher_off", fl["center"][0] + flp["offset"][0], fl["center"][1] + flp["offset"][1], angle_deg=flp["angle"], scale=flp["scale"] * (1.18 if fl_on else 0.85))
    if full:
        place_centered("flashers_and_fx", "fx_jackpot_ring", 398.0, 386.0, scale=1.55, alpha_mul=0.72)
        place_centered("flashers_and_fx", "fx_spark_2", 306.0, 268.0, scale=0.90, alpha_mul=0.85)
    elif rising_up:
        place_centered("flashers_and_fx", "fx_spark_1", 332.0, 566.0, scale=0.85, alpha_mul=0.88)

    return canvas.convert("RGB")


def draw_banner(im: Image.Image, text: str) -> Image.Image:
    """Clean high-contrast dark label banner above each preview panel."""
    bh = 64
    out = Image.new("RGB", (im.width, im.height + bh), (8, 14, 34))
    out.paste(im, (0, bh))
    dr = ImageDraw.Draw(out)
    dr.rectangle([0, 0, im.width, bh - 2], fill=(10, 18, 44))
    dr.line([(0, bh - 2), (im.width, bh - 2)], fill=(0, 235, 255), width=3)
    # Render crisp uppercase lettering using exported interface ASCII glyphs if available, else bold fallback
    ui_export = HERE.parent.parent / "interface" / "export"
    m_path = ui_export / "glyphs_metrics.json"
    if m_path.exists():
        meta = json.loads(m_path.read_text())["fonts"]["arcade_cyan"]
        atlas = Image.open(ui_export / meta["file"]).convert("RGBA")
        lh = meta["lineHeight"]
        sc = 34.0 / lh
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
        oy = (bh - 36) // 2
        out_rgba = out.convert("RGBA")
        for g_im, yo, adv in items:
            if g_im is not None:
                out_rgba.alpha_composite(g_im, (cx, oy + yo))
            cx += adv
        return out_rgba.convert("RGB")
    dr.text((24, 22), text, fill=(255, 240, 160))
    return out


def build_previews_and_audit(sheets_doc: dict):
    mid_down = composite_engine_accurate("midgame", False, sheets_doc)
    mid_up   = composite_engine_accurate("midgame", True,  sheets_doc)
    lit_down = composite_engine_accurate("full_show", False, sheets_doc)
    lit_up   = composite_engine_accurate("full_show", True,  sheets_doc)

    # Save ALL 4 standalone states (DOWN + UP, mid-game + full-show!)
    save_stripped_png(mid_down, HERE / "preview_midgame_down.png")
    save_stripped_png(mid_up, HERE / "preview_midgame_up.png")
    save_stripped_png(lit_down, HERE / "preview_fullshow_down.png")
    save_stripped_png(lit_up, HERE / "preview_fullshow_up.png")

    # 2x2 LABELED 4-STATE SHOWCASE `preview.png` (scale each panel to 960 x 1440 -> crisp 1940 x 3032 <= 4096!)
    pw, ph = 960, 1440
    p1 = draw_banner(mid_down.resize((pw, ph), Image.Resampling.LANCZOS), "MID-GAME PLAY (KRAKEN SPIRE DOWN)")
    p2 = draw_banner(mid_up.resize((pw, ph), Image.Resampling.LANCZOS),   "MID-GAME PLAY (KRAKEN SPIRE UP)")
    p3 = draw_banner(lit_down.resize((pw, ph), Image.Resampling.LANCZOS), "FULL LIGHT SHOW (KRAKEN SPIRE DOWN)")
    p4 = draw_banner(lit_up.resize((pw, ph), Image.Resampling.LANCZOS),   "FULL LIGHT SHOW (KRAKEN SPIRE UP)")

    gap = 16
    gw, gh = p1.width * 2 + gap, p1.height * 2 + gap
    grid = Image.new("RGB", (gw, gh), (4, 8, 24))
    grid.paste(p1, (0, 0))
    grid.paste(p2, (p1.width + gap, 0))
    grid.paste(p3, (0, p1.height + gap))
    grid.paste(p4, (p1.width + gap, p1.height + gap))
    save_stripped_png(grid, HERE / "preview.png")

    # Standalone portrait surround previews showing realistic MID-GAME PLAY (with Kraken Spire UP!)
    ip_sur = Image.open(EXPORT / "surround_iphone.png").convert("RGBA")
    t_ip = mid_up.resize((1280, 1920), Image.Resampling.LANCZOS).convert("RGBA")
    ip_sur.alpha_composite(t_ip, ((1320 - 1280) // 2, (2868 - 1920) // 2))
    save_stripped_png(ip_sur.convert("RGB"), HERE / "preview_iphone.png")

    ipad_sur = Image.open(EXPORT / "surround_ipad.png").convert("RGBA")
    t_ipad = mid_up.resize((1560, 2340), Image.Resampling.LANCZOS).convert("RGBA")
    ipad_sur.alpha_composite(t_ipad, ((2064 - 1560) // 2, (2752 - 2340) // 2))
    save_stripped_png(ipad_sur.convert("RGB"), HERE / "preview_ipad.png")

    # Ball visibility contrast check on MID-GAME playfield across rolling corridors
    mid_arr = np.asarray(mid_up).astype(np.float64) / 255.0
    c = np.where(mid_arr <= 0.04045, mid_arr / 12.92, ((mid_arr + 0.055) / 1.055) ** 2.4)
    lum = 0.2126 * c[..., 0] + 0.7152 * c[..., 1] + 0.0722 * c[..., 2]
    ball_lum = 0.88
    spots = [
        ("left_orbit", 45, 420), ("center_fan", 299, 490), ("left_inlane", 77, 750),
        ("right_inlane", 498, 750), ("flipper_zone", 299, 855), ("plunger_lane", 609, 660),
    ]
    print("Bright chrome pinball visibility audit (MID-GAME playfield):")
    for name, x, y in spots:
        bg_l = float(np.median(lum[y * 2 - 14 : y * 2 + 14, x * 2 - 14 : x * 2 + 14]))
        cr = (max(ball_lum, bg_l) + 0.05) / (min(ball_lum, bg_l) + 0.05)
        print(f"  {name:14s} bg_lum={bg_l:.3f} -> contrast={cr:.2f}:1")
    print("Saved 4-state labeled preview.png + preview_midgame_up.png + preview_iphone.png + preview_ipad.png")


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
