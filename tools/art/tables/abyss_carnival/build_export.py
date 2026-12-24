#!/usr/bin/env python3
"""
Builds all exported art assets and scripted previews for Abyss Carnival
(`tools/art/tables/abyss_carnival/export/`, `preview.png`, `preview_iphone.png`,
`preview_ipad.png`) directly from `masters/` and `layout.json`.

Every exported PNG is 8-bit, <= 4096 px per edge, < 16 MB, and stripped to
IHDR / IDAT / IEND chunks only (matching tools/check_assets.py).
"""

import json
import math
import struct
import zlib
from pathlib import Path

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter, ImageFont

HERE = Path(__file__).resolve().parent
MASTERS = HERE / "masters"
EXPORT = HERE / "export"
FONTS = HERE.parents[1] / "sources" / "fonts"
LAYOUT = json.loads((HERE / "layout.json").read_text(encoding="utf-8"))

W = int(LAYOUT["units"]["width"])
H = int(LAYOUT["units"]["height"])
PPU = 4  # 4 pixels per table unit for sprite sheets


def save_stripped_png(im: Image.Image, path: Path):
    """Save 8-bit PNG with IHDR, IDAT, and IEND chunks only (zero metadata)."""
    if im.mode not in ("RGB", "RGBA", "L"):
        im = im.convert("RGBA")
    path.parent.mkdir(parents=True, exist_ok=True)
    # Encode via Pillow into memory, then keep only IHDR, IDAT, IEND chunks
    import io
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
    target_ratio = tw / th
    src_ratio = sw / sh
    if src_ratio > target_ratio:
        nw = int(round(sh * target_ratio))
        x0 = (sw - nw) // 2
        im = im.crop((x0, 0, x0 + nw, sh))
    elif src_ratio < target_ratio:
        nh = int(round(sw / target_ratio))
        y0 = (sh - nh) // 2
        im = im.crop((0, y0, sw, y0 + nh))
    assert im.size[0] >= tw and im.size[1] >= th, f"Master {im.size} smaller than target {(tw, th)}!"
    return im.resize((tw, th), Image.Resampling.LANCZOS)


def trim_and_fit_square(im: Image.Image, cell_w: int, cell_h: int, pad_frac: float = 0.04) -> Image.Image:
    im = im.convert("RGBA")
    alpha = np.asarray(im)[..., 3]
    ys, xs = np.nonzero(alpha > 12)
    if len(xs):
        im = im.crop((int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1))
    iw, ih = im.size
    mw = int(round(cell_w * (1.0 - 2 * pad_frac)))
    mh = int(round(cell_h * (1.0 - 2 * pad_frac)))
    scale = min(mw / iw, mh / ih)
    nw, nh = max(1, int(round(iw * scale))), max(1, int(round(ih * scale)))
    resized = im.resize((nw, nh), Image.Resampling.LANCZOS)
    canvas = Image.new("RGBA", (cell_w, cell_h), (0, 0, 0, 0))
    canvas.alpha_composite(resized, ((cell_w - nw) // 2, (cell_h - nh) // 2))
    return canvas


def pack_sheet(cells: list, cols: int) -> Image.Image:
    cw, ch = cells[0].size
    rows = (len(cells) + cols - 1) // cols
    sheet = Image.new("RGBA", (cw * cols, ch * rows), (0, 0, 0, 0))
    for i, c in enumerate(cells):
        r, k = divmod(i, cols)
        sheet.paste(c, (k * cw, r * ch))
    return sheet


def hue_shift_glass(im: Image.Image, target_hue_deg: float, sat_boost: float = 1.08, lit_boost: float = 1.0) -> Image.Image:
    """Shift only saturated colored glass pixels (preserving neutral mirror-chrome bezel & rivets)."""
    arr = np.asarray(im.convert("RGBA")).astype(np.float32) / 255.0
    r, g, b, a = arr[..., 0], arr[..., 1], arr[..., 2], arr[..., 3]
    mx = np.maximum(np.maximum(r, g), b)
    mn = np.minimum(np.minimum(r, g), b)
    df = mx - mn
    sat = np.where(mx > 1e-6, df / np.maximum(mx, 1e-6), 0.0)
    # Chromatic mask: smooth ramp for pixels with real saturation (chrome bezel stays untouched!)
    mask = np.clip((sat - 0.16) / 0.18, 0.0, 1.0)
    # Convert target_hue_deg (0..360) with current sat & val
    h = (target_hue_deg % 360.0) / 60.0
    s_new = np.clip(sat * sat_boost, 0.0, 1.0)
    v_new = np.clip(mx * lit_boost, 0.0, 1.0)
    c = v_new * s_new
    x = c * (1.0 - abs((h % 2.0) - 1.0))
    m = v_new - c
    if 0 <= h < 1:
        rr, gg, bb = c, x, 0
    elif 1 <= h < 2:
        rr, gg, bb = x, c, 0
    elif 2 <= h < 3:
        rr, gg, bb = 0, c, x
    elif 3 <= h < 4:
        rr, gg, bb = 0, x, c
    elif 4 <= h < 5:
        rr, gg, bb = x, 0, c
    else:
        rr, gg, bb = c, 0, x
    nr = r * (1.0 - mask) + (rr + m) * mask
    ng = g * (1.0 - mask) + (gg + m) * mask
    nb = b * (1.0 - mask) + (bb + m) * mask
    if lit_boost > 1.0:
        glow = mask * (lit_boost - 1.0) * 0.45
        nr = np.clip(nr + glow * (rr + 0.3), 0.0, 1.0)
        ng = np.clip(ng + glow * (gg + 0.3), 0.0, 1.0)
        nb = np.clip(nb + glow * (bb + 0.3), 0.0, 1.0)
    out = np.stack([nr, ng, nb, a], axis=-1)
    return Image.fromarray(np.clip(np.round(out * 255.0), 0, 255).astype(np.uint8), "RGBA")


def slice_grid_bands(im: Image.Image, expected_rows: int, expected_cols: int, alpha_thresh: int = 20):
    """Find clean transparent gutters and return [row][col] cropped RGBA cells."""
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
        f"Expected {expected_rows}x{expected_cols} bands, got {len(rb)}x{len(cb)}"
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


def build_backgrounds_and_gi():
    bg_m = Image.open(MASTERS / "background_master.jpg").convert("RGB")
    lit_m = Image.open(MASTERS / "background_lit_master.jpg").convert("RGB")
    assert bg_m.size == lit_m.size, (bg_m.size, lit_m.size)
    mw, mh = bg_m.size
    assert mw >= 3072 and mh >= 3840, f"Playfield master too small for hi-res export: {bg_m.size}"

    bg_arr = np.asarray(bg_m).astype(np.float32)
    lit_arr = np.asarray(lit_m).astype(np.float32)
    ys, xs = np.mgrid[0:mh, 0:mw].astype(np.float32)
    nx, ny = xs / mw, ys / mh

    # Build greyscale GI light map from positive lit-vs-unlit delta + gentle ambient GI pools
    diff = np.maximum(0.0, lit_arr - bg_arr)
    lum_diff = 0.2126 * diff[..., 0] + 0.7152 * diff[..., 1] + 0.0722 * diff[..., 2]
    gi_base = np.clip(lum_diff * 2.2, 0.0, 220.0)
    pools = [
        (355.5 / W, 130.0 / H, 0.22, 110.0),
        (340.0 / W, 235.0 / H, 0.20, 130.0),
        (294.0 / W, 342.0 / H, 0.14, 140.0),
        (522.0 / W, 240.0 / H, 0.16, 120.0),
        (355.5 / W, 560.0 / H, 0.18, 125.0),
        (165.0 / W, 715.0 / H, 0.13, 115.0),
        (546.0 / W, 715.0 / H, 0.13, 115.0),
    ]
    for cx, cy, rad, strength in pools:
        d = np.hypot(nx - cx, (ny - cy) * (H / W))
        gi_base += strength * np.exp(-(d ** 2) / (2.0 * (rad * 0.65) ** 2))
    gi_img = Image.fromarray(np.clip(np.round(gi_base), 0, 255).astype(np.uint8), "L")
    gi_img = gi_img.filter(ImageFilter.GaussianBlur(radius=10))

    sizes = [
        ("", (1536, 1920)),
        ("_hi", (2304, 2880)),
    ]
    out_bg = {}
    for suf, sz in sizes:
        b = bg_m.resize(sz, Image.Resampling.LANCZOS)
        l = lit_m.resize(sz, Image.Resampling.LANCZOS)
        g = gi_img.resize(sz, Image.Resampling.LANCZOS)
        save_stripped_png(b, EXPORT / f"background{suf}.png")
        save_stripped_png(l, EXPORT / f"background_lit{suf}.png")
        save_stripped_png(g, EXPORT / f"gi{suf}.png")
        out_bg[suf] = (b, l, g)
        print(f"Exported background{suf}, background_lit{suf}, gi{suf} at {sz}")
    return out_bg[""][0], out_bg[""][1]


def fit_ramp_master(ramp_obj: dict, master_path: Path):
    """Fit a sculpted 3D RGBA ramp/wireform master cleanly to its layout.json bounding box at 4 px/unit."""
    pts = ramp_obj["path"]
    rw = ramp_obj["width"]
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    pad = rw * 0.65 + 8.0
    x0 = math.floor(min(xs) - pad)
    y0 = math.floor(min(ys) - pad)
    x1 = math.ceil(max(xs) + pad)
    y1 = math.ceil(max(ys) + pad)
    uw, uh = int(x1 - x0), int(y1 - y0)
    pw, ph = uw * PPU, uh * PPU
    src = Image.open(master_path).convert("RGBA")
    a = np.asarray(src)[..., 3]
    ys_a, xs_a = np.nonzero(a > 12)
    src = src.crop((int(xs_a.min()), int(ys_a.min()), int(xs_a.max()) + 1, int(ys_a.max()) + 1))
    fitted = src.resize((pw, ph), Image.Resampling.LANCZOS)
    return fitted, (uw, uh), [x0, y0]


def build_hardware_sheets():
    sheets = {}

    # 1. THE MAW Anglerfish Centerpiece Toy (4 animation frames: closed, ajar, open, swallow_flash)
    maw_u = (132, 132)
    maw_px = (maw_u[0] * PPU, maw_u[1] * PPU)
    f_closed = trim_and_fit_square(Image.open(MASTERS / "toy_anglerfish_closed.png"), *maw_px, pad_frac=0.05)
    f_open = trim_and_fit_square(Image.open(MASTERS / "toy_anglerfish_open.png"), *maw_px, pad_frac=0.05)
    f_ajar = Image.blend(f_closed, f_open, 0.5)
    # Swallow flash: blazing neon cyan/magenta/lime overdrive glow on open frame
    arr_o = np.asarray(f_open).astype(np.float32)
    a_o = arr_o[..., 3:4] / 255.0
    flash_rgb = np.clip(arr_o[..., :3] * 1.24 + np.array([20.0, 35.0, 28.0], np.float32) * a_o, 0.0, 255.0)
    f_flash = Image.fromarray(np.concatenate([flash_rgb, arr_o[..., 3:4]], axis=-1).astype(np.uint8), "RGBA")
    save_stripped_png(pack_sheet([f_closed, f_ajar, f_open, f_flash], cols=4), EXPORT / "toy_anglerfish.png")
    sheets["toy_anglerfish"] = {
        "file": "toy_anglerfish.png",
        "cellUnits": list(maw_u),
        "cellPixels": list(maw_px),
        "columns": 4,
        "anchor": "centre",
        "frames": ["jaw_closed", "jaw_ajar", "jaw_open", "jaw_swallow_flash"],
    }

    # 2. SUNKEN FERRIS WHEEL (8 smooth rotation frames across 45 deg = full 8-fold cycle)
    fw_u = (148, 148)
    fw_px = (fw_u[0] * PPU, fw_u[1] * PPU)
    fw_base = trim_and_fit_square(Image.open(MASTERS / "toy_ferris_wheel.png"), *fw_px, pad_frac=0.04)
    fw_frames = []
    for i in range(8):
        ang = -i * (45.0 / 8.0)
        fw_frames.append(fw_base.rotate(ang, resample=Image.Resampling.BICUBIC, expand=False))
    save_stripped_png(pack_sheet(fw_frames, cols=4), EXPORT / "toy_ferris_wheel.png")
    sheets["toy_ferris_wheel"] = {
        "file": "toy_ferris_wheel.png",
        "cellUnits": list(fw_u),
        "cellPixels": list(fw_px),
        "columns": 4,
        "anchor": "centre",
        "frames": [f"rot_{i}" for i in range(8)],
    }

    # 3. 4 JELLYFISH POP BUMPER CAPS (off + lit for cyan, magenta, lime, uv)
    bp_u = (52, 52)
    bp_px = (bp_u[0] * PPU, bp_u[1] * PPU)
    bp_src = trim_and_fit_square(Image.open(MASTERS / "bumper_jelly_cyan.png"), *bp_px, pad_frac=0.06)
    bp_specs = [
        ("cyan", 186.0),
        ("magenta", 316.0),
        ("lime", 84.0),
        ("uv", 268.0),
    ]
    bp_cells, bp_labels = [], []
    for name, hue in bp_specs:
        off = bp_src if name == "cyan" else hue_shift_glass(bp_src, hue, sat_boost=1.08, lit_boost=1.0)
        lit = hue_shift_glass(bp_src, hue, sat_boost=1.22, lit_boost=1.32)
        bp_cells.extend([off, lit])
        bp_labels.extend([f"{name}_off", f"{name}_lit"])
    save_stripped_png(pack_sheet(bp_cells, cols=4), EXPORT / "bumper_jelly.png")
    sheets["bumper_jelly"] = {
        "file": "bumper_jelly.png",
        "cellUnits": list(bp_u),
        "cellPixels": list(bp_px),
        "columns": 4,
        "anchor": "centre",
        "frames": bp_labels,
    }

    # 4. SLINGSHOT PLASTICS (left + mirrored right, off + flash)
    sl_u = (96, 120)
    sl_px = (sl_u[0] * PPU, sl_u[1] * PPU)
    sl_left = trim_and_fit_square(Image.open(MASTERS / "plastic_sling_left.png"), *sl_px, pad_frac=0.04)
    sl_left_flash = ImageEnhance.Brightness(sl_left).enhance(1.32)
    sl_right = sl_left.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    sl_right_flash = sl_left_flash.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    save_stripped_png(pack_sheet([sl_left, sl_left_flash], cols=2), EXPORT / "plastic_sling_left.png")
    save_stripped_png(pack_sheet([sl_right, sl_right_flash], cols=2), EXPORT / "plastic_sling_right.png")
    for side in ("left", "right"):
        sheets[f"plastic_sling_{side}"] = {
            "file": f"plastic_sling_{side}.png",
            "cellUnits": list(sl_u),
            "cellPixels": list(sl_px),
            "columns": 2,
            "anchor": "centre",
            "frames": ["off", "flash"],
        }

    # 5. PIER DECK OVERLAY PLASTIC (sculpted 3D master: off + lit)
    pd_u = (116, 168)
    pd_px = (pd_u[0] * PPU, pd_u[1] * PPU)
    pd_src = Image.open(MASTERS / "plastic_pier_deck_master.png").convert("RGBA").rotate(90, expand=True)
    pd_off = trim_and_fit_square(pd_src, *pd_px, pad_frac=0.03)
    pd_lit = ImageEnhance.Brightness(ImageEnhance.Color(pd_off).enhance(1.18)).enhance(1.26)
    save_stripped_png(pack_sheet([pd_off, pd_lit], cols=2), EXPORT / "plastic_pier_deck.png")
    sheets["plastic_pier_deck"] = {
        "file": "plastic_pier_deck.png",
        "cellUnits": list(pd_u),
        "cellPixels": list(pd_px),
        "columns": 2,
        "anchor": "centre",
        "frames": ["off", "lit"],
    }

    # 6. RAMPS & HABITRAIL (sculpted 3D RGBA masters fitted to layout.json bounding boxes at 4 px/unit!)
    ramp_masters = {
        "ramp_coral_coaster": ("ramp_coral.png", MASTERS / "ramp_coral_master.png"),
        "ramp_abyss_drop": ("ramp_abyss.png", MASTERS / "ramp_abyss_master.png"),
        "rail_pearl_cannon": ("rail_pearl_cannon.png", MASTERS / "rail_pearl_cannon_master.png"),
    }
    for rm in LAYOUT["ramps"]:
        if rm["id"] in ramp_masters:
            fname, mpath = ramp_masters[rm["id"]]
            im, u_sz, anchor_xy = fit_ramp_master(rm, mpath)
            save_stripped_png(im, EXPORT / fname)
            sheets[fname[:-4]] = {
                "file": fname,
                "cellUnits": list(u_sz),
                "cellPixels": [u_sz[0] * PPU, u_sz[1] * PPU],
                "columns": 1,
                "anchor": anchor_xy,
                "frames": ["default"],
            }

    # 7. STARFISH SPINNER (4 spin-phase frames)
    sp_u = (60, 60)
    sp_px = (sp_u[0] * PPU, sp_u[1] * PPU)
    sp_flat = trim_and_fit_square(Image.open(MASTERS / "spinner_starfish.png"), *sp_px, pad_frac=0.05)
    sp_frames = []
    for scale_y in (1.0, 0.72, 0.36, 0.14):
        nh = max(8, int(round(sp_px[1] * scale_y)))
        sq = sp_flat.resize((sp_px[0], nh), Image.Resampling.LANCZOS)
        c = Image.new("RGBA", sp_px, (0, 0, 0, 0))
        c.alpha_composite(sq, (0, (sp_px[1] - nh) // 2))
        sp_frames.append(c)
    save_stripped_png(pack_sheet(sp_frames, cols=4), EXPORT / "spinner_starfish.png")
    sheets["spinner_starfish"] = {
        "file": "spinner_starfish.png",
        "cellUnits": list(sp_u),
        "cellPixels": list(sp_px),
        "columns": 4,
        "anchor": "centre",
        "frames": ["flat", "tilt_35", "tilt_70", "edge"],
    }

    # 8. CAPTIVE NAUTILUS PEARL (2 frames: rest, hit_glow)
    cn_u = (30, 30)
    cn_px = (cn_u[0] * PPU, cn_u[1] * PPU)
    cn_rest = trim_and_fit_square(Image.open(MASTERS / "captive_nautilus.png"), *cn_px, pad_frac=0.06)
    cn_hit = ImageEnhance.Brightness(cn_rest).enhance(1.30)
    save_stripped_png(pack_sheet([cn_rest, cn_hit], cols=2), EXPORT / "captive_nautilus.png")
    sheets["captive_nautilus"] = {
        "file": "captive_nautilus.png",
        "cellUnits": list(cn_u),
        "cellPixels": list(cn_px),
        "columns": 2,
        "anchor": "centre",
        "frames": ["rest", "hit_glow"],
    }

    # 9. FLASHER DOMES (2 frames: off, lit)
    fd_u = (22, 22)
    fd_px = (fd_u[0] * PPU, fd_u[1] * PPU)
    fd_off = trim_and_fit_square(Image.open(MASTERS / "flasher_dome.png"), *fd_px, pad_frac=0.08)
    fd_lit = ImageEnhance.Brightness(fd_off).enhance(1.45)
    save_stripped_png(pack_sheet([fd_off, fd_lit], cols=2), EXPORT / "flasher_domes.png")
    sheets["flasher_domes"] = {
        "file": "flasher_domes.png",
        "cellUnits": list(fd_u),
        "cellPixels": list(fd_px),
        "columns": 2,
        "anchor": "centre",
        "frames": ["off", "lit"],
    }

    # 10. DROP TARGETS & 11. STANDUP TARGETS (sliced from genuine 3D RGBA master targets_3d_master.png!)
    t_grid = slice_grid_bands(Image.open(MASTERS / "targets_3d_master.png"), 2, 2)
    dt_u = (28, 18)
    dt_px = (dt_u[0] * PPU, dt_u[1] * PPU)
    maw_up = trim_and_fit_square(t_grid[0][0], *dt_px, pad_frac=0.04)
    maw_hit = ImageEnhance.Brightness(ImageEnhance.Contrast(maw_up).enhance(1.12)).enhance(1.38)
    ride_up = trim_and_fit_square(t_grid[0][1], *dt_px, pad_frac=0.04)
    ride_hit = ImageEnhance.Brightness(ImageEnhance.Contrast(ride_up).enhance(1.12)).enhance(1.38)
    slot_down = trim_and_fit_square(t_grid[1][1].rotate(90, expand=True), *dt_px, pad_frac=0.04)
    save_stripped_png(pack_sheet([maw_up, maw_hit, slot_down, ride_up, ride_hit, slot_down], cols=3), EXPORT / "drop_targets.png")
    sheets["drop_targets"] = {
        "file": "drop_targets.png",
        "cellUnits": list(dt_u),
        "cellPixels": list(dt_px),
        "columns": 3,
        "anchor": "centre",
        "frames": ["maw_up", "maw_hit", "maw_down", "ride_up", "ride_hit", "ride_down"],
    }

    st_u = (18, 36)
    st_px = (st_u[0] * PPU, st_u[1] * PPU)
    st_base = trim_and_fit_square(t_grid[1][0], *st_px, pad_frac=0.04)
    st_off = ImageEnhance.Brightness(st_base).enhance(0.76)
    st_lit = st_base
    st_flash = ImageEnhance.Brightness(ImageEnhance.Contrast(st_base).enhance(1.10)).enhance(1.40)
    save_stripped_png(pack_sheet([st_off, st_lit, st_flash], cols=3), EXPORT / "standup_target.png")
    sheets["standup_target"] = {
        "file": "standup_target.png",
        "cellUnits": list(st_u),
        "cellPixels": list(st_px),
        "columns": 3,
        "anchor": "centre",
        "frames": ["off", "lit", "flash"],
    }

    # 12. JEWEL-CUT LAMP INSERTS (7 tintable shapes from genuine 3D RGBA master inserts_3d_master.png!)
    i_grid = slice_grid_bands(Image.open(MASTERS / "inserts_3d_master.png"), 2, 3)
    ins_u = (36, 36)
    ins_px = (ins_u[0] * PPU, ins_u[1] * PPU)
    ins_names = ["arrow", "pearl_round", "shell_round", "hex", "chevron", "starburst", "pip"]
    ins_sources = [
        i_grid[0][0], i_grid[0][1], i_grid[0][2],
        i_grid[1][0], i_grid[1][1], i_grid[1][2],
    ]
    ins_cells = [trim_and_fit_square(src, *ins_px, pad_frac=0.06) for src in ins_sources]
    ins_cells.append(trim_and_fit_square(i_grid[0][1], *ins_px, pad_frac=0.28))  # crisp small pip
    save_stripped_png(pack_sheet(ins_cells, cols=7), EXPORT / "inserts.png")
    sheets["inserts"] = {
        "file": "inserts.png",
        "cellUnits": list(ins_u),
        "cellPixels": list(ins_px),
        "columns": 7,
        "anchor": "centre",
        "frames": ins_names,
    }

    # 13. SKINS: ball.png (32x32u = 128x128px, 24u ball inside), flipper.png, plunger.png
    ball_im = trim_and_fit_square(Image.open(MASTERS / "ball_skin.png"), 128, 128, pad_frac=0.125)
    save_stripped_png(ball_im, EXPORT / "ball.png")

    flip_im = trim_and_fit_square(Image.open(MASTERS / "flipper_skin.png"), 532, 160, pad_frac=0.06)
    save_stripped_png(flip_im, EXPORT / "flipper.png")

    plun_im = trim_and_fit_square(Image.open(MASTERS / "plunger_skin.png"), 160, 280, pad_frac=0.05)
    save_stripped_png(plun_im, EXPORT / "plunger.png")

    sheets_doc = {
        "schemaVersion": "1.0",
        "tableId": "abyss_carnival",
        "pixelsPerUnit": PPU,
        "sheets": sheets,
        "skins": {
            "ball": {"file": "ball.png", "units": [32, 32], "ballDiameterUnits": 24},
            "flipper": {"file": "flipper.png", "units": [133, 40], "pivotUnits": [20, 20]},
            "plunger": {"file": "plunger.png", "units": [40, 70], "anchor": "top_centre"},
        },
    }
    (EXPORT / "sheets.json").write_text(json.dumps(sheets_doc, indent=2) + "\n", encoding="utf-8")
    print(f"Exported {len(sheets)} sprite sheets + 3 skins + sheets.json")
    return sheets_doc


def draw_neon_title_text(im: Image.Image, text: str, center_xy, font_path: Path, size: int,
                         fill_top=(255, 245, 175), fill_bot=(255, 184, 48), glow_col=(0, 245, 255), stroke_col=(18, 10, 48)):
    fnt = ImageFont.truetype(str(font_path), size)
    cx, cy = center_xy
    # Measure
    tmp = ImageDraw.Draw(im)
    bbox = tmp.textbbox((0, 0), text, font=fnt)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    x = int(cx - tw / 2 - bbox[0])
    y = int(cy - th / 2 - bbox[1])

    # Outer neon bloom
    glow = Image.new("RGBA", im.size, (0, 0, 0, 0))
    dg = ImageDraw.Draw(glow)
    dg.text((x, y), text, font=fnt, fill=glow_col + (220,), stroke_width=max(4, size // 12), stroke_fill=glow_col + (220,))
    glow = glow.filter(ImageFilter.GaussianBlur(radius=max(6, size // 8)))
    im.alpha_composite(glow)

    # Dark drop shadow + beveled outline
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ds = ImageDraw.Draw(sh)
    ds.text((x + size // 18, y + size // 14), text, font=fnt, fill=(4, 7, 32, 235), stroke_width=max(3, size // 16), stroke_fill=(4, 7, 32, 235))
    sh = sh.filter(ImageFilter.GaussianBlur(radius=4))
    im.alpha_composite(sh)

    # Vertical gradient fill masked by text glyphs
    mask = Image.new("L", im.size, 0)
    ImageDraw.Draw(mask).text((x, y), text, font=fnt, fill=255)
    grad = Image.new("RGBA", im.size, (0, 0, 0, 0))
    g_arr = np.zeros((im.size[1], im.size[0], 4), dtype=np.uint8)
    y_min = max(0, y + bbox[1])
    y_max = min(im.size[1], y + bbox[3] + 1)
    if y_max > y_min:
        t = np.linspace(0.0, 1.0, y_max - y_min)[:, None, None]
        c0 = np.array(fill_top, np.float32)
        c1 = np.array(fill_bot, np.float32)
        row_rgb = np.clip(np.round(c0 * (1.0 - t) + c1 * t), 0, 255).astype(np.uint8)
        g_arr[y_min:y_max, :, :3] = row_rgb
        g_arr[:, :, 3] = np.asarray(mask)
    grad = Image.fromarray(g_arr, "RGBA")

    # Crisp dark outline under gradient
    out_layer = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(out_layer).text((x, y), text, font=fnt, fill=stroke_col + (255,), stroke_width=max(3, size // 18), stroke_fill=stroke_col + (255,))
    im.alpha_composite(out_layer)
    im.alpha_composite(grad)


def build_showcase_and_surrounds():
    # Backglass (2048 x 1536) with OFL "ABYSS CARNIVAL" centered inside top brass marquee
    bg_g = center_crop_resize(Image.open(MASTERS / "backglass_master.jpg").convert("RGB"), 2048, 1536).convert("RGBA")
    draw_neon_title_text(bg_g, "ABYSS CARNIVAL", (1024, 196), FONTS / "RussoOne-Regular.ttf", 78,
                         fill_top=(255, 250, 195), fill_bot=(0, 245, 255), glow_col=(255, 0, 184))
    save_stripped_png(bg_g.convert("RGB"), EXPORT / "backglass.png")

    # Title (1920 x 1080) with giant glowing "ABYSS CARNIVAL" + subtitle in glass crest
    ti = center_crop_resize(Image.open(MASTERS / "title_master.jpg").convert("RGB"), 1920, 1080).convert("RGBA")
    draw_neon_title_text(ti, "ABYSS", (960, 485), FONTS / "RussoOne-Regular.ttf", 156,
                         fill_top=(255, 252, 210), fill_bot=(0, 245, 255), glow_col=(0, 245, 255))
    draw_neon_title_text(ti, "CARNIVAL", (960, 625), FONTS / "RussoOne-Regular.ttf", 122,
                         fill_top=(255, 230, 120), fill_bot=(255, 45, 175), glow_col=(255, 0, 184))
    draw_neon_title_text(ti, "DEEP-SEA BIOMAGIC FUNFAIR", (960, 720), FONTS / "Audiowide-Regular.ttf", 34,
                         fill_top=(210, 255, 245), fill_bot=(184, 255, 0), glow_col=(0, 255, 209))
    save_stripped_png(ti.convert("RGB"), EXPORT / "title.png")

    # Table-select card (960 x 1200, 4:5)
    card = center_crop_resize(Image.open(MASTERS / "backglass_master.jpg").convert("RGB"), 960, 1200).convert("RGBA")
    dr = ImageDraw.Draw(card, "RGBA")
    dr.rounded_rectangle([12, 12, 948, 1188], radius=36, outline=(0, 245, 255, 235), width=8)
    dr.rounded_rectangle([22, 22, 938, 1178], radius=28, outline=(255, 184, 48, 235), width=4)
    dr.rectangle([26, 940, 934, 1174], fill=(4, 7, 32, 210))
    draw_neon_title_text(card, "ABYSS CARNIVAL", (480, 1020), FONTS / "RussoOne-Regular.ttf", 72,
                         fill_top=(255, 250, 195), fill_bot=(0, 245, 255), glow_col=(255, 0, 184))
    draw_neon_title_text(card, "MULTIBALL ACADEMY  •  TABLE 02", (480, 1106), FONTS / "Audiowide-Regular.ttf", 28,
                         fill_top=(220, 255, 240), fill_bot=(184, 255, 0), glow_col=(0, 245, 255))
    save_stripped_png(card.convert("RGB"), EXPORT / "table_card.png")

    # 4 Device Surrounds (exact sizes, opaque, no lettering)
    sur_specs = [
        ("surround_iphone_master.jpg", "surround_iphone.png", (1320, 2868)),
        ("surround_ipad_master.jpg", "surround_ipad.png", (2064, 2752)),
        ("surround_ipad_landscape_master.jpg", "surround_ipad_landscape.png", (2752, 2064)),
        ("surround_mac_master.jpg", "surround_mac.png", (2880, 1800)),
    ]
    for src_name, dst_name, sz in sur_specs:
        im = center_crop_resize(Image.open(MASTERS / src_name).convert("RGB"), *sz)
        save_stripped_png(im, EXPORT / dst_name)
        print(f"Exported {dst_name} at {sz}")


def composite_playfield(bg_im: Image.Image, lit: bool, sheets_doc: dict) -> Image.Image:
    """Composite full Abyss Carnival table at 1536 x 1920 (2 px/unit) with all toys, bumpers, ramps, flippers, plunger & balls."""
    S = 2
    canvas = bg_im.convert("RGBA").copy()

    def paste_cell(sheet_name: str, frame_idx: int, cx_u: float, cy_u: float, angle_deg: float = 0.0, scale: float = 1.0):
        sh = sheets_doc["sheets"][sheet_name]
        im = Image.open(EXPORT / sh["file"]).convert("RGBA")
        cw, ch = sh["cellPixels"]
        r, c = divmod(frame_idx, sh["columns"])
        cell = im.crop((c * cw, r * ch, (c + 1) * cw, (r + 1) * ch))
        tw = max(1, int(round(sh["cellUnits"][0] * S * scale)))
        th = max(1, int(round(sh["cellUnits"][1] * S * scale)))
        cell = cell.resize((tw, th), Image.Resampling.LANCZOS)
        if angle_deg != 0.0:
            cell = cell.rotate(-angle_deg, resample=Image.Resampling.BICUBIC, expand=True)
        if sh["anchor"] == "centre":
            x = int(round(cx_u * S - cell.width / 2))
            y = int(round(cy_u * S - cell.height / 2))
        else:
            x = int(round(sh["anchor"][0] * S))
            y = int(round(sh["anchor"][1] * S))
        canvas.alpha_composite(cell, (x, y))

    # Note: the 4K playfield painting already integrates the sculpted Coral & Abyss ramps,
    # Pearl Cannon rail, and Sunken Pier boardwalk seamlessly into the lighting; we composite
    # the live animated hardware (bumpers, targets, spinners, captive ball, slingshots, Anglerfish Maw,
    # Ferris wheel, flippers, plunger, flashers, and steel pinballs) cleanly on top so there is ZERO
    # double-edge ghosting while every standalone 3D ramp/pier sprite sheet lives cleanly in export/.

    # Spinners
    for sp in LAYOUT["spinners"]:
        mx = (sp["a"][0] + sp["b"][0]) * 0.5
        my = (sp["a"][1] + sp["b"][1]) * 0.5
        paste_cell("spinner_starfish", 1 if lit else 0, mx, my, scale=0.85)

    # Captive Nautilus ball
    cb = LAYOUT["captiveBall"]["home"]
    paste_cell("captive_nautilus", 1 if lit else 0, cb[0], cb[1])

    # Drop targets (M-A-W down when lit so jaw opens; R-I-D up)
    for dt in LAYOUT["dropTargets"]:
        mx = (dt["a"][0] + dt["b"][0]) * 0.5
        my = (dt["a"][1] + dt["b"][1]) * 0.5
        ang = math.degrees(math.atan2(dt["b"][1] - dt["a"][1], dt["b"][0] - dt["a"][0]))
        if dt["bank"] == "maw":
            fidx = 2 if lit else 0
        else:
            fidx = 4 if lit else 3
        paste_cell("drop_targets", fidx, mx, my, angle_deg=ang)

    # 4 Jellyfish Pop Bumpers
    for i, bp in enumerate(LAYOUT["bumpers"]):
        fidx = i * 2 + (1 if lit else 0)
        paste_cell("bumper_jelly", fidx, bp["center"][0], bp["center"][1], scale=bp["radius"] * 2.15 / 52.0)

    # Slingshot plastics
    sl_l = LAYOUT["slingshots"][0]["points"]
    sl_r = LAYOUT["slingshots"][1]["points"]
    lx = sum(p[0] for p in sl_l) / 3.0
    ly = sum(p[1] for p in sl_l) / 3.0
    rx = sum(p[0] for p in sl_r) / 3.0
    ry = sum(p[1] for p in sl_r) / 3.0
    paste_cell("plastic_sling_left", 1 if lit else 0, lx, ly)
    paste_cell("plastic_sling_right", 1 if lit else 0, rx, ry)

    # Centerpiece Moving Toy #1: THE MAW Anglerfish (closed unlit / open lit!)
    maw = LAYOUT["toys"][0]
    paste_cell("toy_anglerfish", 3 if lit else 0, maw["center"][0], maw["center"][1] - 4.0)

    # Secondary Moving Toy #2: SUNKEN FERRIS WHEEL
    fw = LAYOUT["toys"][1]
    paste_cell("toy_ferris_wheel", 3 if lit else 0, fw["center"][0], fw["center"][1])

    # Plunger
    pl = LAYOUT["plunger"]
    pl_im = Image.open(EXPORT / "plunger.png").convert("RGBA").resize((int(round(pl["width"] * S)), int(round(pl["height"] * 1.15 * S))), Image.Resampling.LANCZOS)
    canvas.alpha_composite(pl_im, (int(round((pl["laneCenterX"] - pl["width"] / 2) * S)), int(round(pl["restTopY"] * S))))

    # Flippers (left, right, upper pier)
    fl_base = Image.open(EXPORT / "flipper.png").convert("RGBA")
    for fl in LAYOUT["flippers"]:
        sc = fl["length"] / 98.0
        fw_px = int(round(126 * S * sc))
        fh_px = int(round(38 * S * sc))
        bat = fl_base.resize((fw_px, fh_px), Image.Resampling.LANCZOS)
        # Pivot sits near left hub (16% width, 50% height)
        if fl["pivot"][0] > 355.5:
            bat = bat.transpose(Image.Transpose.FLIP_TOP_BOTTOM)
        # Place bat into centered canvas with pivot at exact image center, then rotate
        pad = fw_px
        holder = Image.new("RGBA", (pad * 2, pad * 2), (0, 0, 0, 0))
        piv_x = int(round(fw_px * 0.16))
        holder.alpha_composite(bat, (pad - piv_x, pad - fh_px // 2))
        rot = holder.rotate(-fl["restAngleDeg"], resample=Image.Resampling.BICUBIC, expand=False)
        px, py = int(round(fl["pivot"][0] * S)), int(round(fl["pivot"][1] * S))
        canvas.alpha_composite(rot, (px - pad, py - pad))

    # Flasher domes + additive burst when lit
    for fl in LAYOUT["flashers"]:
        paste_cell("flasher_domes", 1 if lit else 0, fl["center"][0], fl["center"][1])

    # Silver steel pinballs with realistic contact shadows (dynamic gameplay positions!)
    ball_im = Image.open(EXPORT / "ball.png").convert("RGBA").resize((32 * S, 32 * S), Image.Resampling.LANCZOS)
    sample_balls = [
        (250.0, 792.0),   # Approaching left flipper in lower cobalt lane
        (114.0, 560.0),   # Left orbit beneath Coral ramp
        (294.0, 366.0) if lit else (704.5, 883.0),  # Inside open Maw throat (lit) or on plunger (unlit)
    ]
    for bx, by in sample_balls:
        # Contact shadow
        sh = Image.new("RGBA", (40 * S, 40 * S), (0, 0, 0, 0))
        ImageDraw.Draw(sh, "RGBA").ellipse([10, 12, 34 * S, 36 * S], fill=(4, 6, 20, 155))
        sh = sh.filter(ImageFilter.GaussianBlur(radius=6))
        canvas.alpha_composite(sh, (int(round(bx * S - 20 * S + 4)), int(round(by * S - 20 * S + 6))))
        canvas.alpha_composite(ball_im, (int(round(bx * S - 16 * S)), int(round(by * S - 16 * S))))

    return canvas.convert("RGB")


def build_previews_and_verify(bg_1x: Image.Image, lit_1x: Image.Image, sheets_doc: dict):
    unlit_comp = composite_playfield(bg_1x, lit=False, sheets_doc=sheets_doc)
    lit_comp = composite_playfield(lit_1x, lit=True, sheets_doc=sheets_doc)

    # preview.png: side-by-side UNLIT | LIT full-size 3072 x 1920
    prev = Image.new("RGB", (3072, 1920), (4, 7, 32))
    prev.paste(unlit_comp, (0, 0))
    prev.paste(lit_comp, (1536, 0))
    save_stripped_png(prev, HERE / "preview.png")

    # preview_iphone.png: lit table composited over surround_iphone.png (1320 x 2868), scaled to width & centered
    ip_sur = Image.open(EXPORT / "surround_iphone.png").convert("RGBA")
    t_ip = lit_comp.resize((1320, 1650), Image.Resampling.LANCZOS).convert("RGBA")
    ip_sur.alpha_composite(t_ip, (0, (2868 - 1650) // 2))
    save_stripped_png(ip_sur.convert("RGB"), HERE / "preview_iphone.png")

    # preview_ipad.png: lit table composited over surround_ipad.png (2064 x 2752), centered at Stack scale (showing side margins)
    ipad_sur = Image.open(EXPORT / "surround_ipad.png").convert("RGBA")
    tw_ipad = 1560
    th_ipad = int(round(tw_ipad * 5 / 4))  # 1950
    t_ipad = lit_comp.resize((tw_ipad, th_ipad), Image.Resampling.LANCZOS).convert("RGBA")
    ipad_sur.alpha_composite(t_ipad, ((2064 - tw_ipad) // 2, (2752 - th_ipad) // 2))
    save_stripped_png(ipad_sur.convert("RGB"), HERE / "preview_ipad.png")

    # Ball visibility check across reachable playfield lanes on LIT table
    lit_arr = np.asarray(lit_comp).astype(np.float64) / 255.0
    def rel_lum(rgb):
        c = np.where(rgb <= 0.04045, rgb / 12.92, ((rgb + 0.055) / 1.055) ** 2.4)
        return 0.2126 * c[..., 0] + 0.7152 * c[..., 1] + 0.0722 * c[..., 2]

    lum_map = rel_lum(lit_arr)
    ball_lum = 0.78  # mirror-silver steel ball mean highlight luminance
    lane_pts = [
        ("left_orbit", 116, 480), ("right_orbit", 594, 480),
        ("center_lane", 372, 430), ("octopus_center", 355, 735),
        ("left_inlane", 107, 720), ("right_inlane", 604, 720),
        ("flipper_zone", 355, 830), ("plunger_lane", 704, 650),
    ]
    print("Ball visibility contrast audit (LIT playfield vs silver steel ball):")
    for name, x, y in lane_pts:
        patch = lum_map[y * 2 - 16 : y * 2 + 16, x * 2 - 16 : x * 2 + 16]
        bg_l = float(np.median(patch))
        contrast = (max(ball_lum, bg_l) + 0.05) / (min(ball_lum, bg_l) + 0.05)
        print(f"  {name:16s} bg_lum={bg_l:.3f} -> contrast={contrast:.2f}:1")

    print("Saved preview.png, preview_iphone.png, preview_ipad.png")


def main():
    EXPORT.mkdir(parents=True, exist_ok=True)
    bg_1x, lit_1x = build_backgrounds_and_gi()
    sheets_doc = build_hardware_sheets()
    build_showcase_and_surrounds()
    build_previews_and_verify(bg_1x, lit_1x, sheets_doc)


if __name__ == "__main__":
    main()
