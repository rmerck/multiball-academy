#!/usr/bin/env python3
"""
Build the Apple Icon Composer bundle (`AppIcon.icon`) and App Store 1024x1024 PNG
(`icon_store_1024.png`) for Multiball Academy.

Pure Pinball Multiball Rocket emblem (3 Liquid Glass groups):
  1. Front: Three mirror-polished chrome steel pinballs launching in a dynamic arc
     (generously separated so all 3 balls remain distinct even at 16x16 px).
  2. Mid: Twin sculpted electric-cyan & hot-magenta arcade flippers with gold pivot caps.
  3. Rear: Three sleek, separated cyan/gold/magenta comet speed trails floating cleanly
     between the flippers and balls (rendered at subtle airy glass opacity in Clear/Tinted
     so the 3 pinballs and 2 flippers stay unmistakably crisp in monochrome too).

Usage:
    python build_app_icon.py --masters-dir /path/to/app_icon_masters
    python build_app_icon.py --store-only
"""
from __future__ import annotations

import argparse
import io
import json
import os
import shutil
import subprocess
import tempfile
from collections import deque
from pathlib import Path

import numpy as np
from PIL import Image, ImageCms, ImageFilter

HERE = Path(__file__).resolve().parent
ICON_DIR = HERE / "AppIcon.icon"
ASSETS_DIR = ICON_DIR / "Assets"
STORE_PNG = HERE / "icon_store_1024.png"
ICTOOL = "/Applications/Xcode.app/Contents/Applications/Icon Composer.app/Contents/Executables/ictool"

CANVAS = 1024

# Display-P3 deep midnight-sapphire to cosmic-violet gradient (matching Draft C & Conservatory palette)
DEFAULT_BG_TOP_P3 = (0.04200, 0.06800, 0.28500)
DEFAULT_BG_BOT_P3 = (0.12500, 0.04800, 0.28000)


def _label_components_mask(mask: np.ndarray, scale_down: int = 4) -> tuple[np.ndarray, int]:
    """Pure-Python/NumPy fast connected-component labeling via downsampled grid BFS."""
    h, w = mask.shape
    sh, sw = max(1, h // scale_down), max(1, w // scale_down)
    small = np.asarray(
        Image.fromarray((mask.astype(np.uint8) * 255)).resize((sw, sh), Image.Resampling.NEAREST)
    ) > 127
    lbl = np.zeros((sh, sw), dtype=np.int32)
    cur = 0
    for y in range(sh):
        for x in range(sw):
            if small[y, x] and lbl[y, x] == 0:
                cur += 1
                q = deque([(y, x)])
                lbl[y, x] = cur
                while q:
                    cy, cx = q.popleft()
                    for ny, nx in ((cy - 1, cx), (cy + 1, cx), (cy, cx - 1), (cy, cx + 1)):
                        if 0 <= ny < sh and 0 <= nx < sw and small[ny, nx] and lbl[ny, nx] == 0:
                            lbl[ny, nx] = cur
                            q.append((ny, nx))
    full_lbl = np.asarray(
        Image.fromarray(lbl.astype(np.int32)).resize((w, h), Image.Resampling.NEAREST),
        dtype=np.int32,
    )
    return full_lbl, cur


def clean_raw_rgba_smooth(arr: np.ndarray, min_area: int = 1000) -> np.ndarray:
    """
    Preserve natural silky anti-aliased alpha edges (zero double steepening / zero STEPS)
    while removing tiny isolated specks and zeroing RGB where alpha is effectively 0.
    """
    out = arr.copy()
    a = out[..., 3]
    # Remove tiny noise floor only (< 4/255) without altering the smooth anti-aliasing curve
    out[a <= 3, 3] = 0
    mask = out[..., 3] > 24
    lbl, n = _label_components_mask(mask, scale_down=4)
    if n > 0:
        keep = np.zeros(n + 1, dtype=bool)
        for idx in range(1, n + 1):
            if int((lbl == idx).sum()) >= min_area:
                keep[idx] = True
        # Expand keep mask slightly (8 px at 2048) so natural anti-aliased fringes are preserved intact
        keep_im = Image.fromarray((keep[lbl].astype(np.uint8) * 255), "L").filter(ImageFilter.MaxFilter(9))
        keep_mask = np.asarray(keep_im) > 127
        out[~keep_mask, 3] = 0
    zero_m = out[..., 3] == 0
    out[zero_m, :3] = 0
    return out


def extract_components(rgba: np.ndarray, min_area: int = 10000, pad: int = 12) -> list[tuple[tuple[int, int, int, int], np.ndarray]]:
    """Return sorted connected components [(bbox, cropped RGBA with full AA fringe), ...] left-to-right."""
    h, w = rgba.shape[:2]
    mask = rgba[..., 3] > 32
    lbl, n = _label_components_mask(mask, scale_down=4)
    comps = []
    for idx in range(1, n + 1):
        core = lbl == idx
        if int(core.sum()) < min_area:
            continue
        ys, xs = np.where(core)
        y0 = max(0, int(ys.min()) - pad)
        y1 = min(h, int(ys.max()) + 1 + pad)
        x0 = max(0, int(xs.min()) - pad)
        x1 = min(w, int(xs.max()) + 1 + pad)
        # Keep smooth AA border around this component only
        comp_crop_m = np.asarray(
            Image.fromarray((core[y0:y1, x0:x1].astype(np.uint8) * 255), "L").filter(ImageFilter.MaxFilter(11))
        ) > 127
        sub = rgba[y0:y1, x0:x1].copy()
        sub[~comp_crop_m] = 0
        comps.append(((x0, y0, x1, y1), sub))
    comps.sort(key=lambda item: (item[0][0] + item[0][2]) * 0.5)
    return comps


def paste_smooth_centered(canvas: Image.Image, patch_rgba: np.ndarray, cx: float, cy: float, target_w: int, target_h: int | None = None) -> None:
    """Downscale patch_rgba with silky LANCZOS anti-aliasing (zero edge stepping!) and composite at (cx, cy)."""
    im = Image.fromarray(patch_rgba, "RGBA")
    if target_h is None:
        scale = target_w / max(1, im.width)
        target_h = max(1, int(round(im.height * scale)))
    im = im.resize((target_w, target_h), Image.Resampling.LANCZOS)
    x0 = int(round(cx - im.width / 2.0))
    y0 = int(round(cy - im.height / 2.0))
    canvas.alpha_composite(im, (x0, y0))


def make_tinted_plate(im: Image.Image, floor: float = 0.42, gamma: float = 0.62, scale_luma: float = 1.0) -> Image.Image:
    """High-contrast monochrome glass plate for Apple's Clear/Tinted Light & Dark appearances."""
    arr = np.asarray(im.convert("RGBA"), dtype=np.float32)
    rgb = arr[..., :3] / 255.0
    a = arr[..., 3]
    lum = 0.2126 * rgb[..., 0] + 0.7152 * rgb[..., 1] + 0.0722 * rgb[..., 2]
    lifted = np.clip((floor + (1.0 - floor) * np.power(np.clip(lum, 0.0, 1.0), gamma)) * scale_luma, 0.0, 1.0)
    out = np.zeros_like(arr, dtype=np.uint8)
    v = np.clip(np.round(lifted * 255.0), 0, 255).astype(np.uint8)
    out[..., 0] = v
    out[..., 1] = v
    out[..., 2] = v
    out[..., 3] = np.clip(np.round(a), 0, 255).astype(np.uint8)
    out[out[..., 3] == 0, :3] = 0
    return Image.fromarray(out, "RGBA")


def build_multiballs_layer(raw_path: Path) -> Image.Image:
    """
    Place the 3 mirror-polished steel pinballs in an energetic, generously spaced upward cascade
    (matching Draft C's 16x16 readability: wide dark gaps between every ball, dynamic slight
    asymmetry between left & right balls, silky LANCZOS anti-aliased rims).
    """
    raw = clean_raw_rgba_smooth(np.asarray(Image.open(raw_path).convert("RGBA")))
    comps = extract_components(raw, min_area=10000)
    if len(comps) != 3:
        raise RuntimeError(f"Expected 3 pinball components in {raw_path.name}, found {len(comps)}")
    (_, left_ball), (_, hero_ball), (_, right_ball) = comps

    layer = Image.new("RGBA", (CANVAS, CANVAS), (0, 0, 0, 0))
    # Hero steel pinball soaring high-center (y=266, d=312 -> top y=110, bottom y=422)
    paste_smooth_centered(layer, hero_ball, cx=512.0, cy=266.0, target_w=312, target_h=312)
    # Left medium ball launched slightly higher-left (cx=206, cy=432, d=214 -> clear ~54 px gap to center ball!)
    paste_smooth_centered(layer, left_ball, cx=206.0, cy=432.0, target_w=214, target_h=214)
    # Right medium ball slightly staggered lower-right (cx=816, cy=466, d=206 -> dynamic action, zero static symmetry!)
    paste_smooth_centered(layer, right_ball, cx=816.0, cy=466.0, target_w=206, target_h=206)
    return layer


def build_flippers_layer(raw_path: Path) -> Image.Image:
    """
    Place the twin electric-cyan & hot-magenta sculpted arcade flippers cleanly at the bottom
    with generous separation from both the pinballs above and each other (instant pinball silhouette!).
    """
    raw = clean_raw_rgba_smooth(np.asarray(Image.open(raw_path).convert("RGBA")))
    comps = extract_components(raw, min_area=10000)
    if len(comps) != 2:
        raise RuntimeError(f"Expected 2 flipper components in {raw_path.name}, found {len(comps)}")
    (_, left_flip), (_, right_flip) = comps

    layer = Image.new("RGBA", (CANVAS, CANVAS), (0, 0, 0, 0))
    flip_w = 392
    flip_h = int(round(flip_w * (left_flip.shape[0] / max(1, left_flip.shape[1]))))
    # Wide open launch V at lower edge (safely inside squircle, crisp gap between tips at x=474..550)
    paste_smooth_centered(layer, left_flip, cx=278.0, cy=782.0, target_w=flip_w, target_h=flip_h)
    paste_smooth_centered(layer, right_flip, cx=746.0, cy=782.0, target_w=flip_w, target_h=flip_h)
    return layer


def build_comet_trails_layer(raw_path: Path) -> Image.Image:
    """
    Build the three luminous, gracefully curved, smoothly fading arcade comet launch trails
    directly from the 2K RGBA master (`layer_3_comet_trails_raw.png`) with clean per-trail
    color separation (zero gold bleed into cyan, zero hard threshold notches, zero sharp cone point).
    Soft fading comet tails dissolve naturally above the flippers just like Draft C.
    """
    raw = np.asarray(Image.open(raw_path).convert("RGBA"), dtype=np.uint8).copy()
    h, w = raw.shape[:2]

    # 1. Clean tiny stray cyan/green noise specks STRICTLY inside the center amber-gold core (never touching left cyan trail!)
    cx0, cx1 = int(w * 0.455), int(w * 0.555)
    mid = raw[:, cx0:cx1, :]
    speck = (mid[..., 3] > 16) & (mid[..., 2].astype(int) > mid[..., 0].astype(int) - 25) & (mid[..., 1].astype(int) > 140)
    if speck.any():
        mid[speck, 0] = 255
        mid[speck, 1] = 205
        mid[speck, 2] = 58
        raw[:, cx0:cx1, :] = mid

    # 2. Boost vibrancy gently so cyan / molten-amber / magenta trails stay brilliant over dark sapphire
    rgb = raw[..., :3].astype(np.float32)
    gray = 0.299 * rgb[..., 0:1] + 0.587 * rgb[..., 1:2] + 0.114 * rgb[..., 2:3]
    rgb = np.clip(gray + (rgb - gray) * 1.14, 0.0, 255.0)
    a = raw[..., 3].astype(np.float32)

    # 3. Cleanly separate each of the 3 trails using their actual connected cores (ZERO vertical shear cuts,
    # ZERO stray gold fragments leaking beside the cyan or magenta trails!).
    # Core masks at alpha > 45 cleanly isolate the 3 distinct trails with pure transparent valleys between them.
    yy, xx = np.mgrid[0:h, 0:w]
    yn = yy / float(h)
    r_c, g_c, b_c = rgb[..., 0], rgb[..., 1], rgb[..., 2]

    # Hue ownership (soft & clean): cyan (blue dominant), gold (red & green high, blue low), magenta (red & blue, green low)
    hue_left = (b_c > r_c + 10) & (g_c > 80)
    hue_mid = (r_c > b_c + 30) & (g_c > b_c + 20)
    hue_right = (r_c > g_c + 25) & (b_c > g_c * 0.45)

    # Label the single largest connected core for each trail so zero stray outer fragments survive
    def largest_trail_core(hue_mask: np.ndarray, x_min_f: float, x_max_f: float) -> np.ndarray:
        seed = hue_mask & (a > 40) & (xx >= int(w * x_min_f)) & (xx <= int(w * x_max_f))
        lbl, n = _label_components_mask(seed, scale_down=4)
        if n == 0:
            return seed
        best_i, best_sz = 0, 0
        for idx in range(1, n + 1):
            sz = int((lbl == idx).sum())
            if sz > best_sz:
                best_sz, best_i = sz, idx
        core = lbl == best_i
        # Dilate gently (22 px at 2048 -> 11 px at 1024) and feather smoothly to capture full natural halo
        dil = Image.fromarray((core.astype(np.uint8) * 255), "L").filter(ImageFilter.MaxFilter(25)).filter(ImageFilter.GaussianBlur(10.0))
        return (np.asarray(dil, dtype=np.float32) / 255.0) * hue_mask.astype(np.float32)

    w_left = largest_trail_core(hue_left, 0.05, 0.48)
    w_mid = largest_trail_core(hue_mid, 0.34, 0.66)
    w_right = largest_trail_core(hue_right, 0.52, 0.95)

    def extract_trail_patch(weight_f: np.ndarray) -> np.ndarray:
        # Smooth natural blur on weight so halo transitions are 100% seamless
        wf = np.asarray(
            Image.fromarray(np.clip(np.round(weight_f * 255.0), 0, 255).astype(np.uint8), "L").filter(ImageFilter.GaussianBlur(4.0)),
            dtype=np.float32,
        ) / 255.0
        sub_a = a * wf
        # Smooth natural comet tail fade near bottom (never a torn cut, never a sharp cone point!)
        tail_fade = np.clip((0.88 - yn) / 0.19, 0.0, 1.0)
        tail_fade = tail_fade * tail_fade * (3.0 - 2.0 * tail_fade)
        sub_a = sub_a * tail_fade
        ys, xs = np.where(sub_a > 6.0)
        y0, y1 = max(0, int(ys.min()) - 8), min(h, int(ys.max()) + 9)
        x0, x1 = max(0, int(xs.min()) - 8), min(w, int(xs.max()) + 9)
        patch = np.zeros((y1 - y0, x1 - x0, 4), dtype=np.uint8)
        patch[..., :3] = np.round(rgb[y0:y1, x0:x1]).astype(np.uint8)
        patch[..., 3] = np.clip(np.round(sub_a[y0:y1, x0:x1]), 0, 255).astype(np.uint8)
        patch[patch[..., 3] == 0, :3] = 0
        return patch

    left_tr = extract_trail_patch(w_left)
    mid_tr = extract_trail_patch(w_mid)
    right_tr = extract_trail_patch(w_right)

    layer = Image.new("RGBA", (CANVAS, CANVAS), (0, 0, 0, 0))
    # Tuck each glowing comet cradle strictly behind its chrome pinball's trailing hemisphere, dissolving cleanly above the flippers
    paste_smooth_centered(layer, left_tr, cx=310.0, cy=578.0, target_w=310)
    paste_smooth_centered(layer, mid_tr, cx=512.0, cy=506.0, target_w=268)
    paste_smooth_centered(layer, right_tr, cx=724.0, cy=590.0, target_w=286)
    return layer


def save_clean_png(im: Image.Image, path: Path, opaque_srgb: bool = False) -> None:
    """Save 8-bit PNG with metadata stripped (and standard sRGB ICC profile for App Store PNG)."""
    path.parent.mkdir(parents=True, exist_ok=True)
    if opaque_srgb:
        rgb = im.convert("RGB")
        srgb_profile = ImageCms.ImageCmsProfile(ImageCms.createProfile("sRGB")).tobytes()
        rgb.save(path, format="PNG", optimize=True, icc_profile=srgb_profile)
    else:
        im.convert("RGBA").save(path, format="PNG", optimize=True)


def build_icon_json() -> dict:
    """Verified Apple Icon Composer icon.json (iOS 26 / macOS Liquid Glass + all 6 appearances)."""
    r1, g1, b1 = DEFAULT_BG_TOP_P3
    r2, g2, b2 = DEFAULT_BG_BOT_P3
    return {
        "fill-specializations": [
            {
                "value": {
                    "linear-gradient": [
                        f"display-p3:{r1:.5f},{g1:.5f},{b1:.5f},1.00000",
                        f"display-p3:{r2:.5f},{g2:.5f},{b2:.5f},1.00000",
                    ],
                    "orientation": {
                        "start": {"x": 0.5, "y": 0.0},
                        "stop": {"x": 0.5, "y": 1.0},
                    },
                }
            },
            {
                "appearance": "dark",
                "value": {
                    "linear-gradient": [
                        "display-p3:0.02000,0.03600,0.15500,1.00000",
                        "display-p3:0.06800,0.02400,0.17500,1.00000",
                    ],
                    "orientation": {
                        "start": {"x": 0.5, "y": 0.0},
                        "stop": {"x": 0.5, "y": 1.0},
                    },
                },
            },
        ],
        "groups": [
            {
                "name": "multiballs",
                "lighting": "individual",
                "specular": True,
                "translucency-specializations": [
                    {"value": {"enabled": False, "value": 0.0}},
                    {"appearance": "tinted", "value": {"enabled": True, "value": 0.08}},
                ],
                "shadow": {"kind": "neutral", "opacity": 0.65},
                "refractivity": {"enabled": True, "depth": 0.68, "strength": 0.58},
                "layers": [
                    {
                        "name": "chrome_multiballs",
                        "image-name-specializations": [
                            {"value": "1_multiballs.png"},
                            {"appearance": "tinted", "value": "1_multiballs_tinted.png"},
                        ],
                        "glass": True,
                    }
                ],
            },
            {
                "name": "flippers",
                "lighting": "individual",
                "specular": True,
                "translucency-specializations": [
                    {"value": {"enabled": True, "value": 0.12}},
                    {"appearance": "tinted", "value": {"enabled": True, "value": 0.14}},
                ],
                "shadow": {"kind": "neutral", "opacity": 0.56},
                "refractivity": {"enabled": True, "depth": 0.52, "strength": 0.48},
                "layers": [
                    {
                        "name": "arcade_flippers",
                        "image-name-specializations": [
                            {"value": "2_flippers.png"},
                            {"appearance": "tinted", "value": "2_flippers_tinted.png"},
                        ],
                        "glass": True,
                    }
                ],
            },
            {
                "name": "comet_trails",
                "lighting": "combined",
                "specular": False,
                "opacity-specializations": [
                    {"value": 0.96},
                    {"appearance": "tinted", "value": 0.34},
                ],
                "translucency-specializations": [
                    {"value": {"enabled": False, "value": 0.0}},
                    {"appearance": "tinted", "value": {"enabled": True, "value": 0.48}},
                ],
                "shadow": {"kind": "none", "opacity": 0.0},
                "layers": [
                    {
                        "name": "launch_comet_trails",
                        "image-name-specializations": [
                            {"value": "3_comet_trails.png"},
                            {"appearance": "tinted", "value": "3_comet_trails_tinted.png"},
                        ],
                        "glass": False,
                    }
                ],
            },
        ],
        "supported-platforms": {"squares": "shared"},
    }


def _convert_icc_to_srgb_rgba(im: Image.Image) -> Image.Image:
    """Accurately convert an image's embedded ICC profile (Display P3 from ictool) into sRGB."""
    prof_bytes = im.info.get("icc_profile")
    rgba = im.convert("RGBA")
    if not prof_bytes:
        return rgba
    src_prof = ImageCms.ImageCmsProfile(io.BytesIO(prof_bytes))
    dst_prof = ImageCms.createProfile("sRGB")
    rgb = ImageCms.profileToProfile(rgba.convert("RGB"), src_prof, dst_prof, outputMode="RGB")
    out = rgb.convert("RGBA")
    out.putalpha(rgba.getchannel("A"))
    return out


def _build_exact_srgb_square_bg(ictool_srgb: Image.Image) -> Image.Image:
    """Sample ictool's interior background gradient and extrapolate seamlessly across full 1024x1024 square."""
    arr = np.asarray(ictool_srgb.convert("RGB"), dtype=np.float32)
    # Sample clean upper-left / upper-right background strips (clear of balls, flippers, and outer rim)
    ys_s1 = np.arange(100, 300, dtype=np.float32)
    ys_s2 = np.arange(580, 680, dtype=np.float32)
    ys_sample = np.concatenate([ys_s1, ys_s2])
    l1 = arr[100:300, 74:86, :].mean(axis=1)
    r1 = arr[100:300, 938:950, :].mean(axis=1)
    l2 = arr[580:680, 64:76, :].mean(axis=1)
    r2 = arr[580:680, 948:960, :].mean(axis=1)
    col_profile = np.concatenate([0.5 * (l1 + r1), 0.5 * (l2 + r2)], axis=0)

    ys_all = np.arange(CANVAS, dtype=np.float32)
    bg = np.zeros((CANVAS, CANVAS, 3), dtype=np.float32)
    for c in range(3):
        slope, intercept = np.polyfit(ys_sample, col_profile[:, c], 1)
        row_vals = np.clip(slope * ys_all + intercept, 0.0, 255.0)
        bg[:, :, c] = row_vals[:, None]
    return Image.fromarray(np.round(bg).astype(np.uint8), "RGB")


def export_store_png() -> None:
    """
    Render official 1024x1024 Default icon with Apple's ictool, convert Display P3 -> sRGB,
    and blend seamlessly onto the matching full-bleed square sRGB gradient (zero transparent corners,
    zero baked squircle rim, zero alpha channel, exact color match with AppIcon.icon).
    """
    if os.path.exists(ICTOOL):
        with tempfile.TemporaryDirectory(prefix="store_icon_") as td:
            rendered = Path(td) / "default_1024.png"
            q = subprocess.run(
                [
                    ICTOOL,
                    str(ICON_DIR),
                    "--export-image",
                    "--output-file",
                    str(rendered),
                    "--platform",
                    "iOS",
                    "--rendition",
                    "Default",
                    "--width",
                    str(CANVAS),
                    "--height",
                    str(CANVAS),
                    "--scale",
                    "1",
                ],
                capture_output=True,
                text=True,
            )
            if q.returncode == 0 and rendered.exists():
                fg_raw = Image.open(rendered)
                fg_srgb = _convert_icc_to_srgb_rgba(fg_raw)
                bg_sq = _build_exact_srgb_square_bg(fg_srgb)

                union_a = np.zeros((CANVAS, CANVAS), dtype=np.uint8)
                for name in ("1_multiballs.png", "2_flippers.png", "3_comet_trails.png"):
                    la = np.asarray(Image.open(ASSETS_DIR / name).convert("RGBA"))[..., 3]
                    union_a = np.maximum(union_a, la)
                halo = Image.fromarray(union_a, "L").filter(ImageFilter.MaxFilter(55)).filter(ImageFilter.GaussianBlur(20))
                halo_f = np.asarray(halo, dtype=np.float32) / 255.0
                yy, xx = np.mgrid[0:CANVAS, 0:CANVAS]
                u = np.abs(xx - 511.5) / 512.0
                v = np.abs(yy - 511.5) / 512.0
                sq_dist = u ** 5 + v ** 5
                rim_guard = np.clip((0.86 - sq_dist) / 0.14, 0.0, 1.0)
                blend = np.clip(halo_f * rim_guard, 0.0, 1.0)[..., None]

                fg_rgb = np.asarray(fg_srgb.convert("RGB"), dtype=np.float32)
                bg_rgb = np.asarray(bg_sq, dtype=np.float32)
                comp = np.clip(np.round(fg_rgb * blend + bg_rgb * (1.0 - blend)), 0, 255).astype(np.uint8)
                save_clean_png(Image.fromarray(comp, "RGB"), STORE_PNG, opaque_srgb=True)
                print(f"Exported {STORE_PNG} via ictool (Display P3 -> sRGB converted, full-bleed opaque 1024x1024 RGB).")
                return
            print(f"ictool unavailable or failed ({q.returncode}): {(q.stderr + q.stdout).strip()[:200]}")

    top = np.array([11.0, 17.0, 74.0], dtype=np.float32)
    bot = np.array([34.0, 12.0, 73.0], dtype=np.float32)
    t = np.linspace(0.0, 1.0, CANVAS, dtype=np.float32)[:, None, None]
    bg_arr = np.broadcast_to(np.clip(np.round(top * (1.0 - t) + bot * t), 0, 255).astype(np.uint8), (CANVAS, CANVAS, 3)).copy()
    bg = Image.fromarray(bg_arr, "RGB").convert("RGBA")
    for name in ("3_comet_trails.png", "2_flippers.png", "1_multiballs.png"):
        bg.alpha_composite(Image.open(ASSETS_DIR / name).convert("RGBA"))
    save_clean_png(bg, STORE_PNG, opaque_srgb=True)
    print(f"Exported {STORE_PNG} via fallback composite (opaque 1024x1024 sRGB RGB).")


def main() -> None:
    ap = argparse.ArgumentParser(description="Build Multiball Academy AppIcon.icon and icon_store_1024.png")
    ap.add_argument("--masters-dir", help="Directory holding raw 2K RGBA app icon layers")
    ap.add_argument("--store-only", action="store_true", help="Only render icon_store_1024.png from existing AppIcon.icon")
    args = ap.parse_args()
    if args.store_only:
        export_store_png()
        return
    if not args.masters_dir:
        raise SystemExit("--masters-dir is required unless --store-only is set")
    masters = Path(args.masters_dir)
    layers_dir = masters / "layers" if (masters / "layers").is_dir() else masters

    if ICON_DIR.exists():
        shutil.rmtree(ICON_DIR)
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)

    l1 = build_multiballs_layer(layers_dir / "layer_1_multiballs_raw.png")
    l2 = build_flippers_layer(layers_dir / "layer_2_flippers_raw.png")
    l3 = build_comet_trails_layer(layers_dir / "layer_3_comet_trails_raw.png")

    save_clean_png(l1, ASSETS_DIR / "1_multiballs.png")
    save_clean_png(l2, ASSETS_DIR / "2_flippers.png")
    save_clean_png(l3, ASSETS_DIR / "3_comet_trails.png")

    # Strong luminance hierarchy for Clear & Tinted variants:
    # Balls & Flippers blaze bright white-silver (0.48..1.00); comet trails sit softly translucent (0.28..0.64)
    # so the 3 pinballs and 2 flippers stand out cleanly as 5 separate pinball objects in monochrome!
    save_clean_png(make_tinted_plate(l1, floor=0.46, gamma=0.58, scale_luma=1.00), ASSETS_DIR / "1_multiballs_tinted.png")
    save_clean_png(make_tinted_plate(l2, floor=0.44, gamma=0.60, scale_luma=0.98), ASSETS_DIR / "2_flippers_tinted.png")
    save_clean_png(make_tinted_plate(l3, floor=0.22, gamma=0.80, scale_luma=0.68), ASSETS_DIR / "3_comet_trails_tinted.png")

    (ICON_DIR / "icon.json").write_text(json.dumps(build_icon_json(), indent=2) + "\n", encoding="utf-8")
    print(f"Built {ICON_DIR} (3 groups, 6 silky-edged 1024x1024 RGBA layers).")
    export_store_png()


if __name__ == "__main__":
    main()
