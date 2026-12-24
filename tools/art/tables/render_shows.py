#!/usr/bin/env python3
"""
Engine-Faithful 30 FPS Show & Motion Sequence Renderer for Multiball Academy Tables.

Reads ONLY each table's committed `layout.json` ("presentation" + "shows"), `export/sheets.json`,
exported sprites/backgrounds, and HUD skin, and renders numbered JPEG frames (`0001.jpg`, `0002.jpg`, ...)
plus a `motion.json` audio/timing manifest and `contact_sheet.jpg` storyboard into `--out-root/<tableId>/<showId>/`.

Usage:
    python tools/art/tables/render_shows.py --table tools/art/tables/abyss_carnival --out-root <motion-dir>
    python tools/art/tables/render_shows.py --table tools/art/tables/abyss_carnival --out-root <motion-dir> --shows attract,maw_multiball_start
"""

import argparse
import json
import math
import time
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

TABLES_ROOT = Path(__file__).resolve().parent
IFACE_EXPORT = TABLES_ROOT.parent / "interface" / "export"

COLOR_RGB = {
    "cyan":      (0, 245, 255),
    "aqua":      (0, 255, 210),
    "magenta":   (255, 30, 188),
    "pink":      (255, 34, 152),
    "lime":      (184, 255, 16),
    "gold":      (255, 216, 48),
    "lemon":     (255, 232, 42),
    "yellow":    (255, 230, 20),
    "orange":    (255, 110, 18),
    "lava":      (255, 86, 12),
    "turquoise": (0, 242, 224),
    "uv":        (170, 56, 255),
    "purple":    (155, 42, 255),
    "blue":      (20, 168, 255),
    "red":       (255, 32, 60),
    "crimson":   (255, 24, 58),
    "white":     (255, 255, 255),
}


def rgb_of(col) -> tuple[int, int, int]:
    if isinstance(col, (list, tuple)) and len(col) >= 3:
        return (int(col[0]), int(col[1]), int(col[2]))
    return COLOR_RGB.get(str(col).lower(), (0, 245, 255))


def lerp(a: float, b: float, u: float) -> float:
    return a + (b - a) * u


def apply_ease(u: float, name: str | None) -> float:
    u = max(0.0, min(1.0, u))
    if not name or name == "linear":
        return u
    if name == "easeOutQuad":
        return 1.0 - (1.0 - u) ** 2
    if name == "easeOutCubic":
        return 1.0 - (1.0 - u) ** 3
    if name == "easeInOutSine":
        return 0.5 - 0.5 * math.cos(math.pi * u)
    if name == "easeOutBack":
        c1, c3 = 1.70158, 2.70158
        return 1.0 + c3 * ((u - 1.0) ** 3) + c1 * ((u - 1.0) ** 2)
    return u


def eval_keyframes(keys, t: float, default=0.0, ease: str | None = None):
    """Evaluate [[t0, v0, ...], [t1, v1, ...]] with smooth 120 Hz easing; returns (val, optional_extra)."""
    if not keys:
        return default, None
    if t <= keys[0][0]:
        return float(keys[0][1]), (rgb_of(keys[0][2]) if len(keys[0]) > 2 else None)
    for i in range(len(keys) - 1):
        k0, k1 = keys[i], keys[i + 1]
        if k0[0] <= t <= k1[0]:
            span = max(1e-6, float(k1[0] - k0[0]))
            u = apply_ease((t - k0[0]) / span, ease)
            val = lerp(float(k0[1]), float(k1[1]), u)
            c0 = k0[2] if len(k0) > 2 else None
            c1 = k1[2] if len(k1) > 2 else c0
            if c0 is not None and c1 is not None:
                r0, g0, b0 = rgb_of(c0)
                r1, g1, b1 = rgb_of(c1)
                col = (int(np.clip(lerp(r0, r1, u), 0, 255)), int(np.clip(lerp(g0, g1, u), 0, 255)), int(np.clip(lerp(b0, b1, u), 0, 255)))
            else:
                col = rgb_of(c0) if c0 is not None else None
            return val, col
    last = keys[-1]
    return float(last[1]), (rgb_of(last[2]) if len(last) > 2 else None)


def make_radial_glow(radius_px: int, rgb: tuple[int, int, int], core_hot: float = 0.45, rays: bool = False) -> np.ndarray:
    """Create float32 RGB additive glow sprite centered in (2*r, 2*r)."""
    sz = max(4, radius_px * 2)
    yy, xx = np.mgrid[0:sz, 0:sz].astype(np.float32)
    cx = (sz - 1) * 0.5
    dx, dy = (xx - cx) / max(1.0, radius_px), (yy - cx) / max(1.0, radius_px)
    d = np.hypot(dx, dy)
    g = np.exp(-(d ** 2) / 0.22) * 0.72 + np.exp(-(d ** 2) / 0.045) * core_hot
    if rays:
        ang = np.arctan2(dy, dx)
        star = (np.abs(np.cos(ang * 2.0)) ** 14 + np.abs(np.cos(ang * 2.0 + math.pi / 4.0)) ** 18 * 0.65)
        g += star * np.exp(-(d ** 2) / 0.38) * 0.60
    g *= np.clip(1.0 - d, 0.0, 1.0)
    r, gr, b = rgb
    out = np.zeros((sz, sz, 3), dtype=np.float32)
    out[..., 0] = g * r + np.exp(-(d ** 2) / 0.025) * 140.0 * core_hot
    out[..., 1] = g * gr + np.exp(-(d ** 2) / 0.025) * 140.0 * core_hot
    out[..., 2] = g * b + np.exp(-(d ** 2) / 0.025) * 140.0 * core_hot
    return np.clip(out, 0.0, 255.0)


def add_rgb_patch(dst_f32: np.ndarray, patch_f32: np.ndarray, cx: float, cy: float, gain: float = 1.0):
    """Additive blend float32 RGB patch centered at (cx, cy) onto dst_f32 (H, W, 3)."""
    if gain <= 0.004:
        return
    ph, pw = patch_f32.shape[:2]
    dh, dw = dst_f32.shape[:2]
    x0 = int(round(cx - pw * 0.5))
    y0 = int(round(cy - ph * 0.5))
    sx0, sy0 = max(0, -x0), max(0, -y0)
    dx0, dy0 = max(0, x0), max(0, y0)
    bw = min(pw - sx0, dw - dx0)
    bh = min(ph - sy0, dh - dy0)
    if bw <= 0 or bh <= 0:
        return
    dst_f32[dy0:dy0 + bh, dx0:dx0 + bw] += patch_f32[sy0:sy0 + bh, sx0:sx0 + bw] * gain


def add_rgba_additive(dst_f32: np.ndarray, im_rgba: Image.Image, cx: float, cy: float, alpha_mul: float = 1.0):
    """True additive blend of RGBA sprite centered at (cx, cy) onto float32 RGB buffer."""
    if alpha_mul <= 0.004:
        return
    arr = np.asarray(im_rgba.convert("RGBA"), dtype=np.float32)
    ph, pw = arr.shape[:2]
    dh, dw = dst_f32.shape[:2]
    x0 = int(round(cx - pw * 0.5))
    y0 = int(round(cy - ph * 0.5))
    sx0, sy0 = max(0, -x0), max(0, -y0)
    dx0, dy0 = max(0, x0), max(0, y0)
    bw = min(pw - sx0, dw - dx0)
    bh = min(ph - sy0, dh - dy0)
    if bw <= 0 or bh <= 0:
        return
    sub = arr[sy0:sy0 + bh, sx0:sx0 + bw]
    w = (sub[..., 3:4] / 255.0) * alpha_mul
    dst_f32[dy0:dy0 + bh, dx0:dx0 + bw] += sub[..., :3] * w


def alpha_blend_rgba(dst_f32: np.ndarray, im_rgba: Image.Image, cx: float, cy: float, alpha_mul: float = 1.0):
    """Standard premultiplied alpha composite onto float32 RGB buffer."""
    if alpha_mul <= 0.004:
        return
    arr = np.asarray(im_rgba.convert("RGBA"), dtype=np.float32)
    ph, pw = arr.shape[:2]
    dh, dw = dst_f32.shape[:2]
    x0 = int(round(cx - pw * 0.5))
    y0 = int(round(cy - ph * 0.5))
    sx0, sy0 = max(0, -x0), max(0, -y0)
    dx0, dy0 = max(0, x0), max(0, y0)
    bw = min(pw - sx0, dw - dx0)
    bh = min(ph - sy0, dh - dy0)
    if bw <= 0 or bh <= 0:
        return
    sub = arr[sy0:sy0 + bh, sx0:sx0 + bw]
    a = np.clip((sub[..., 3:4] / 255.0) * alpha_mul, 0.0, 1.0)
    region = dst_f32[dy0:dy0 + bh, dx0:dx0 + bw]
    dst_f32[dy0:dy0 + bh, dx0:dx0 + bw] = region * (1.0 - a) + sub[..., :3] * a


def tint_crystal_rgba(im: Image.Image, rgb: tuple[int, int, int], brightness: float = 1.0, alpha_scale: float = 1.0) -> Image.Image:
    arr = np.asarray(im.convert("RGBA"), dtype=np.float32)
    r, g, b, a = arr[..., 0], arr[..., 1], arr[..., 2], arr[..., 3]
    lum = (0.299 * r + 0.587 * g + 0.114 * b) / 255.0
    warmth = np.clip((r - b) / 90.0, 0.0, 1.0)
    glass = np.clip((lum - 0.25) / 0.34, 0.0, 1.0) * (1.0 - warmth * 0.85)
    tr, tg, tb = rgb
    gain = np.clip(lum * 1.18 * brightness, 0.12, 1.55)
    nr = r * (1.0 - glass) + tr * gain * glass
    ng = g * (1.0 - glass) + tg * gain * glass
    nb = b * (1.0 - glass) + tb * gain * glass
    out = np.stack([np.clip(nr, 0, 255), np.clip(ng, 0, 255), np.clip(nb, 0, 255), np.clip(a * alpha_scale, 0, 255)], axis=-1)
    return Image.fromarray(out.astype(np.uint8), "RGBA")


def tint_fx_rgba(im: Image.Image, rgb: tuple[int, int, int]) -> Image.Image:
    arr = np.asarray(im.convert("RGBA"), dtype=np.float32)
    lum = (0.299 * arr[..., 0] + 0.587 * arr[..., 1] + 0.114 * arr[..., 2]) / 255.0
    hot = np.clip((lum - 0.72) / 0.28, 0.0, 1.0)
    tr, tg, tb = rgb
    nr = np.clip(lum * tr * 1.35 * (1.0 - hot * 0.65) + 255.0 * hot * 0.65, 0, 255)
    ng = np.clip(lum * tg * 1.35 * (1.0 - hot * 0.65) + 255.0 * hot * 0.65, 0, 255)
    nb = np.clip(lum * tb * 1.35 * (1.0 - hot * 0.65) + 255.0 * hot * 0.65, 0, 255)
    return Image.fromarray(np.stack([nr, ng, nb, arr[..., 3]], axis=-1).astype(np.uint8), "RGBA")


def load_glyph_fonts():
    meta = json.loads((IFACE_EXPORT / "glyphs_metrics.json").read_text(encoding="utf-8"))["fonts"]
    fonts = {}
    for fk in ("score_gold", "arcade_cyan"):
        fm = meta[fk]
        atlas = Image.open(IFACE_EXPORT / fm["file"]).convert("RGBA")
        gmap = {ch: (atlas.crop((g["x"], g["y"], g["x"] + g["w"], g["y"] + g["h"])), g["yOffset"], g["advance"]) for ch, g in fm["glyphs"].items()}
        fonts[fk] = (fm["lineHeight"], fm["spaceAdvance"], gmap)
    return fonts


def render_text_sprite(fonts, fk: str, text: str, target_h: int, max_w: int | None = None, tint_rgb=None, glow_rgba=None) -> Image.Image:
    lh, sp_adv, gmap = fonts[fk]
    text = text.upper()
    tw, items = 0, []
    for ch in text:
        if ch == " ":
            items.append((None, 0, sp_adv)); tw += sp_adv
        elif ch in gmap:
            rg, yo, adv = gmap[ch]; items.append((rg, yo, adv)); tw += adv + 2
    if tw <= 0:
        return Image.new("RGBA", (2, 2), (0, 0, 0, 0))
    raw = Image.new("RGBA", (tw + 16, lh + 16), (0, 0, 0, 0))
    cx = 8
    for rg, yo, adv in items:
        if rg is not None:
            raw.alpha_composite(rg, (cx, 8 + yo)); cx += adv + 2
        else:
            cx += adv
    if tint_rgb is not None:
        arr = np.asarray(raw, dtype=np.float32)
        r, g, b, a = arr[..., 0], arr[..., 1], arr[..., 2], arr[..., 3]
        lum = 0.299 * r + 0.587 * g + 0.114 * b
        wh = np.clip((lum - 185.0) / 70.0, 0.0, 1.0)
        tr, tg, tb = tint_rgb
        raw = Image.fromarray(np.stack([
            np.clip(lum * (tr / 220.0) * (1 - wh * 0.65) + r * wh * 0.65, 0, 255),
            np.clip(lum * (tg / 220.0) * (1 - wh * 0.65) + g * wh * 0.65, 0, 255),
            np.clip(lum * (tb / 220.0) * (1 - wh * 0.65) + b * wh * 0.65, 0, 255), a
        ], axis=-1).astype(np.uint8), "RGBA")
    sc = target_h / float(lh)
    if max_w is not None and raw.width * sc > max_w:
        sc = max_w / float(raw.width)
    nw, nh = max(1, int(round(raw.width * sc))), max(1, int(round(raw.height * sc)))
    res = raw.resize((nw, nh), Image.Resampling.LANCZOS)
    pad = max(6, target_h // 4)
    out = Image.new("RGBA", (nw + pad * 2, nh + pad * 2), (0, 0, 0, 0))
    am = res.split()[3]
    sa = Image.new("L", out.size, 0); sa.paste(am, (pad + 2, pad + max(2, target_h // 14)))
    sh = Image.new("RGBA", out.size, (4, 4, 14, 240)); sh.putalpha(sa)
    out.alpha_composite(sh.filter(ImageFilter.GaussianBlur(radius=max(2, target_h // 14))))
    if glow_rgba is not None:
        ga = Image.new("L", out.size, 0); ga.paste(am, (pad, pad))
        gl = Image.new("RGBA", out.size, glow_rgba)
        gl.putalpha(Image.fromarray(np.clip(np.asarray(ga, np.float32) * (glow_rgba[3] / 255.0), 0, 255).astype(np.uint8), "L"))
        out.alpha_composite(gl.filter(ImageFilter.GaussianBlur(radius=max(3, target_h // 9))))
    out.alpha_composite(res, (pad, pad))
    return out


def center_crop_resize(im: Image.Image, tw: int, th: int) -> Image.Image:
    sw, sh = im.size
    tr, sr = tw / th, sw / sh
    if sr > tr:
        nw = int(round(sh * tr)); x0 = (sw - nw) // 2; im = im.crop((x0, 0, x0 + nw, sh))
    elif sr < tr:
        nh = int(round(sw / tr)); y0 = (sh - nh) // 2; im = im.crop((0, y0, sw, y0 + nh))
    return im.resize((tw, th), Image.Resampling.LANCZOS)


class ShowRenderer:
    def __init__(self, table_dir: Path):
        self.table_dir = table_dir.resolve()
        self.export_dir = self.table_dir / "export"
        self.layout = json.loads((self.table_dir / "layout.json").read_text(encoding="utf-8"))
        self.sheets = json.loads((self.export_dir / "sheets.json").read_text(encoding="utf-8"))["sheets"]
        self.table_id = self.layout["tableId"]
        self.W = float(self.layout["units"]["width"])
        self.H = float(self.layout["units"]["height"])
        self.pres = self.layout.get("presentation") or {}

        # Render 1280 x 960 desktop-style frame (exact aspect matching live video!)
        self.CW, self.CH = 1280, 960
        self.pf_h = 918
        self.pf_w = int(round(self.pf_h * (self.W / self.H)))
        self.S = self.pf_h / self.H  # pixels per table unit in playfield viewport

        # Load HUD panel skin & Mac surround
        skin_dir = IFACE_EXPORT / self.table_id
        self.hud_panel = Image.open(skin_dir / "hud_panel.png").convert("RGBA")
        pn_ar = self.hud_panel.width / self.hud_panel.height
        self.pn_h = 844
        self.pn_w = int(round(self.pn_h * pn_ar))
        gap = 28
        self.pf_x = (self.CW - (self.pf_w + gap + self.pn_w)) // 2
        self.pf_y = (self.CH - self.pf_h) // 2
        self.pn_x = self.pf_x + self.pf_w + gap
        self.pn_y = (self.CH - self.pn_h) // 2
        self.hud_panel_res = self.hud_panel.resize((self.pn_w, self.pn_h), Image.Resampling.LANCZOS)

        sur_path = self.export_dir / "surround_mac.png"
        if not sur_path.exists():
            sur_path = self.export_dir / "surround_ipad_landscape.png"
        self.surround_f32 = np.asarray(center_crop_resize(Image.open(sur_path).convert("RGB"), self.CW, self.CH), dtype=np.float32)

        # Load playfield backgrounds & GI mask at exact viewport size
        self.bg_unlit = np.asarray(Image.open(self.export_dir / "background.png").convert("RGB").resize((self.pf_w, self.pf_h), Image.Resampling.LANCZOS), dtype=np.float32)
        self.bg_lit = np.asarray(Image.open(self.export_dir / "background_lit.png").convert("RGB").resize((self.pf_w, self.pf_h), Image.Resampling.LANCZOS), dtype=np.float32)
        gi_l = np.asarray(Image.open(self.export_dir / "gi.png").convert("L").resize((self.pf_w, self.pf_h), Image.Resampling.LANCZOS), dtype=np.float32) / 255.0
        self.gi_mask = np.clip(0.35 + 0.65 * gi_l, 0.0, 1.0)[..., None]

        # Pre-slice all sprite sheets
        self.frames = {}
        for sname, sh in self.sheets.items():
            im = Image.open(self.export_dir / sh["file"]).convert("RGBA")
            cw, ch = sh["cellPixels"]
            cols = sh["columns"]
            for idx, fname in enumerate(sh["frameOrder"]):
                r, c = divmod(idx, cols)
                self.frames[(sname, fname)] = im.crop((c * cw, r * ch, (c + 1) * cw, (r + 1) * ch))

        # Pre-scale static overhead ramps & static HUD jewels
        self.ramp_scaled = {}
        for rm in self.layout.get("ramps") or []:
            rid = rm["id"]
            sh = self.sheets[rid]
            cell = self.frames[(rid, sh["frameOrder"][0])]
            tw = max(1, int(round(sh["cellUnits"][0] * self.S)))
            th = max(1, int(round(sh["cellUnits"][1] * self.S)))
            self.ramp_scaled[rid] = (cell.resize((tw, th), Image.Resampling.LANCZOS), sh["anchor"][0] * self.S + tw * 0.5, sh["anchor"][1] * self.S + th * 0.5)

        jw_atlas = Image.open(IFACE_EXPORT / "hud_jewels.png").convert("RGBA")
        jw_d = max(10, int(round(self.pn_w * 0.058)))
        self.jewels = [jw_atlas.crop((i * 128, 0, (i + 1) * 128, 128)).resize((jw_d, jw_d), Image.Resampling.LANCZOS) for i in range(6)]
        self.fonts = load_glyph_fonts()
        self.glow_cache = {}
        self.lamp_cache = {}
        self.text_cache = {}

        # Pre-index lamps & flashers for fast wave resolution
        self.lamps = self.layout.get("lamps") or []
        self.lamp_by_id = {lp["id"]: lp for lp in self.lamps}
        self.lamps_by_group = {}
        for lp in self.lamps:
            self.lamps_by_group.setdefault(lp.get("group", ""), []).append(lp)
        self.flashers = self.layout.get("flashers") or []
        self.flasher_by_id = {fl["id"]: fl for fl in self.flashers}

    def get_glow(self, radius_px: int, rgb: tuple[int, int, int], core_hot: float = 0.45, rays: bool = False) -> np.ndarray:
        key = (radius_px, rgb, round(core_hot, 2), rays)
        if key not in self.glow_cache:
            self.glow_cache[key] = make_radial_glow(radius_px, rgb, core_hot=core_hot, rays=rays)
        return self.glow_cache[key]

    def get_lamp_sprite(self, shape: str, size_u: float, angle_deg: float, rgb: tuple[int, int, int], is_lit: bool) -> Image.Image:
        key = (shape, round(size_u, 1), round(angle_deg, 1), rgb, is_lit)
        if key not in self.lamp_cache:
            sh = self.sheets["inserts"]
            base = self.frames[("inserts", shape)]
            sc = size_u / 34.0
            tw = max(4, int(round(sh["cellUnits"][0] * self.S * sc)))
            th = max(4, int(round(sh["cellUnits"][1] * self.S * sc)))
            im = base.resize((tw, th), Image.Resampling.LANCZOS)
            im = tint_crystal_rgba(im, rgb, brightness=1.38 if is_lit else 0.40, alpha_scale=0.98 if is_lit else 0.38)
            if abs(angle_deg) > 0.1:
                im = im.rotate(-angle_deg, resample=Image.Resampling.BICUBIC, expand=True)
            self.lamp_cache[key] = im
        return self.lamp_cache[key]

    def get_scaled(self, sheet_name: str, frame_name: str, scale: float = 1.0, angle_deg: float = 0.0) -> Image.Image:
        sh = self.sheets[sheet_name]
        cell = self.frames[(sheet_name, frame_name)]
        tw = max(1, int(round(sh["cellUnits"][0] * self.S * scale)))
        th = max(1, int(round(sh["cellUnits"][1] * self.S * scale)))
        im = cell.resize((tw, th), Image.Resampling.LANCZOS)
        if abs(angle_deg) > 0.1:
            im = im.rotate(-angle_deg, resample=Image.Resampling.BICUBIC, expand=True)
        return im

    def draw_pivoted(self, dst_f32: np.ndarray, sheet_name: str, frame_name: str, pivot_u, pivot_norm, angle_deg: float, scale: float = 1.0):
        sh = self.sheets[sheet_name]
        cell = self.frames[(sheet_name, frame_name)]
        tw = max(1, int(round(sh["cellUnits"][0] * self.S * scale)))
        th = max(1, int(round(sh["cellUnits"][1] * self.S * scale)))
        im = cell.resize((tw, th), Image.Resampling.LANCZOS)
        pad = max(tw, th) + 6
        holder = Image.new("RGBA", (pad * 2, pad * 2), (0, 0, 0, 0))
        holder.alpha_composite(im, (pad - int(round(tw * pivot_norm[0])), pad - int(round(th * pivot_norm[1]))))
        rot = holder.rotate(-angle_deg, resample=Image.Resampling.BICUBIC, expand=False)
        alpha_blend_rgba(dst_f32, rot, pivot_u[0] * self.S, pivot_u[1] * self.S)

    def resolve_lamps(self, spec) -> list[dict]:
        if spec == "all":
            return list(self.lamps)
        if spec == "ring":
            return list(self.lamps_by_group.get("modes", []))
        if isinstance(spec, str):
            if spec.startswith("group:"):
                return list(self.lamps_by_group.get(spec[6:], []))
            return [self.lamp_by_id[spec]] if spec in self.lamp_by_id else []
        out = []
        for item in spec:
            out.extend(self.resolve_lamps(item))
        return out

    def sort_elements(self, items: list[dict], order: str, origin=None) -> list[dict]:
        cx = origin[0] if origin else self.W * 0.5
        cy = origin[1] if origin else self.H * 0.52
        if order == "clockwise":
            return sorted(items, key=lambda x: math.atan2(x["center"][1] - cy, x["center"][0] - cx))
        if order == "counter_clockwise":
            return sorted(items, key=lambda x: -math.atan2(x["center"][1] - cy, x["center"][0] - cx))
        if order == "bottom_up":
            return sorted(items, key=lambda x: -x["center"][1])
        if order == "top_down":
            return sorted(items, key=lambda x: x["center"][1])
        if order == "left_right":
            return sorted(items, key=lambda x: x["center"][0])
        if order == "right_left":
            return sorted(items, key=lambda x: -x["center"][0])
        if order == "radial_out":
            return sorted(items, key=lambda x: math.hypot(x["center"][0] - cx, x["center"][1] - cy))
        if order == "radial_in":
            return sorted(items, key=lambda x: -math.hypot(x["center"][0] - cx, x["center"][1] - cy))
        return items

    def evaluate_show(self, show: dict, t: float):
        """Evaluate every track of `show` at time `t` seconds."""
        gi_base = float((self.pres.get("giBaseline") or {}).get("idlePlay", 0.48))
        gi_val = gi_base
        gi_tint = None
        lamp_states = {}  # id -> (brightness 0..1, rgb)
        flasher_states = {}  # id -> (intensity 0..1, rgb, bloom_radius_u)
        sprite_overrides = {}  # target -> frame
        toy_angles = {}  # target -> angle
        toy_rpms = {}  # target -> rpm
        fx_active = []
        popups_active = []
        hud_state = None
        shake_dx, shake_dy = 0.0, 0.0
        rising_state = show.get("demoRisingState", "down")  # "down" | "rising" | "up" | "hit"
        ball_trails = []

        for tr in show.get("tracks") or []:
            # 1. GI
            if "gi" in tr:
                gi_val, c = eval_keyframes(tr["gi"], t, gi_base, ease=tr.get("ease"))
                if "tint" in tr:
                    gi_tint = rgb_of(tr["tint"])
                elif c is not None:
                    gi_tint = c

            # 2. LAMPS (keyframed OR wave sweep)
            elif "lamps" in tr:
                targets = self.resolve_lamps(tr["lamps"])
                if not targets:
                    continue
                if "keys" in tr:
                    br, col = eval_keyframes(tr["keys"], t, 0.0, ease=tr.get("ease"))
                    for lp in targets:
                        c_use = col if col is not None else rgb_of(lp["color"])
                        prev = lamp_states.get(lp["id"], (0.0, c_use))
                        if br >= prev[0]:
                            lamp_states[lp["id"]] = (br, c_use)
                else:
                    order = tr.get("order", "clockwise")
                    ordered = self.sort_elements(targets, order, tr.get("origin"))
                    t0 = float(tr.get("t", 0.0))
                    step = float(tr.get("step", 0.05))
                    hold = float(tr.get("hold", 0.22))
                    fade = float(tr.get("fadeOut", 0.14))
                    repeats = int(tr.get("repeats", 1))
                    stride = float(tr.get("repeatInterval", len(ordered) * step + hold * 0.5))
                    col_ovr = rgb_of(tr["color"]) if "color" in tr else None
                    palette = [rgb_of(c) for c in tr["palette"]] if "palette" in tr else None
                    for rep in range(repeats):
                        base_t = t0 + rep * stride
                        for idx, lp in enumerate(ordered):
                            if order == "alternate_even" and idx % 2 != 0:
                                continue
                            if order == "alternate_odd" and idx % 2 != 1:
                                continue
                            lt = t - (base_t + idx * step)
                            if 0.0 <= lt <= hold + fade:
                                br = 1.0 if lt <= hold else max(0.0, 1.0 - (lt - hold) / max(1e-4, fade))
                                if palette:
                                    c_use = palette[(idx + rep) % len(palette)]
                                elif col_ovr is not None:
                                    c_use = col_ovr
                                else:
                                    c_use = rgb_of(lp["color"])
                                prev = lamp_states.get(lp["id"], (0.0, c_use))
                                if br >= prev[0]:
                                    lamp_states[lp["id"]] = (br, c_use)

            # 3. FLASHERS (blazing dome + huge additive bloom!)
            elif "flashers" in tr:
                fspec = tr["flashers"]
                fls = list(self.flashers) if fspec == "all" else [self.flasher_by_id[fid] for fid in (fspec if isinstance(fspec, list) else [fspec]) if fid in self.flasher_by_id]
                order = tr.get("order", "simultaneous")
                if order != "simultaneous":
                    fls = self.sort_elements(fls, order, tr.get("origin"))
                t0 = float(tr.get("t", 0.0))
                step = float(tr.get("step", 0.0 if order == "simultaneous" else 0.08))
                hold = float(tr.get("hold", 0.14))
                fade = float(tr.get("fadeOut", 0.16))
                repeats = int(tr.get("repeats", 1))
                interval = float(tr.get("repeatInterval", max(0.42, len(fls) * step + hold + fade)))
                peak = float(tr.get("intensity", 1.0))
                brad = float(tr.get("bloomRadius", 88.0))
                col_ovr = rgb_of(tr["color"]) if "color" in tr else None
                palette_f = [rgb_of(c) for c in tr["palette"]] if "palette" in tr else None
                for rep in range(repeats):
                    rt0 = t0 + rep * interval
                    for idx, fl in enumerate(fls):
                        if order == "alternating" and (idx + rep) % 2 != 0:
                            continue
                        st = rt0 + (0.0 if order in ("simultaneous", "alternating") else idx * step)
                        lt = t - st
                        if 0.0 <= lt <= hold + fade:
                            inten = peak * (1.0 if lt <= hold else max(0.0, 1.0 - (lt - hold) / max(1e-4, fade)))
                            if palette_f:
                                c_use = palette_f[(idx + rep) % len(palette_f)]
                            elif col_ovr is not None:
                                c_use = col_ovr
                            else:
                                c_use = rgb_of(fl["color"])
                            prev = flasher_states.get(fl["id"], (0.0, c_use, brad))
                            if inten >= prev[0]:
                                flasher_states[fl["id"]] = (inten, c_use, brad)

            # 4. FX SPRITES
            elif "fx" in tr:
                t0 = float(tr.get("t", 0.0))
                dur = float(tr.get("seconds", 0.5))
                if t0 <= t <= t0 + dur:
                    u = (t - t0) / max(1e-6, dur)
                    ue = 1.0 - (1.0 - u) ** 2  # crisp easeOutQuad
                    sc_rng = tr.get("scale", [0.5, 1.8])
                    al_rng = tr.get("alpha", [1.0, 0.0])
                    rot_rng = tr.get("rotate", [0.0, 0.0])
                    at = tr.get("at", [self.W * 0.5, self.H * 0.5])
                    if isinstance(at, str):
                        at = [self.W * 0.5, self.H * 0.45]
                    fx_active.append({
                        "sheet": tr.get("sheet", "flashers_and_fx"),
                        "frame": tr["fx"],
                        "at": at,
                        "scale": lerp(sc_rng[0], sc_rng[1], ue),
                        "alpha": lerp(al_rng[0], al_rng[1], u),
                        "angle": lerp(rot_rng[0], rot_rng[1], u),
                        "color": rgb_of(tr["color"]) if "color" in tr else None,
                        "additive": bool(tr.get("additive", True)),
                    })

            # 5. SPRITE / CHARACTER / RISING OVERRIDE
            elif "sprite" in tr:
                t0 = float(tr.get("t", 0.0))
                dur = float(tr.get("seconds", show["seconds"]))
                if t0 <= t <= t0 + dur:
                    sprite_overrides[tr["sprite"]] = tr["frame"]
                    if "rising" in tr["sprite"] or "spire" in tr["frame"] or "anvil" in tr["frame"] or "pyro" in tr["frame"]:
                        rising_state = tr["frame"]

            # 6. TOY MOTION (jaw angle, wheel/gear RPM, crown tilt!)
            elif "toy" in tr:
                if "angle" in tr:
                    ang, _ = eval_keyframes(tr["angle"], t, 0.0, ease=tr.get("ease"))
                    toy_angles[tr["toy"]] = ang
                if "rpm" in tr:
                    rpm, _ = eval_keyframes(tr["rpm"], t, 6.0, ease=tr.get("ease"))
                    toy_rpms[tr["toy"]] = rpm

            # 7. CAMERA SHAKE
            elif "shake" in tr:
                sh = tr["shake"]
                t0 = float(sh.get("t", 0.0))
                dur = float(sh.get("seconds", 0.25))
                if t0 <= t <= t0 + dur:
                    u = (t - t0) / max(1e-6, dur)
                    amp = float(sh.get("units", 6.0)) * math.exp(-3.2 * u)
                    freq = float(sh.get("freqHz", 26.0))
                    shake_dx += amp * math.sin(2.0 * math.pi * freq * (t - t0))
                    shake_dy += amp * 0.72 * math.cos(2.0 * math.pi * freq * 1.17 * (t - t0))

            # 8. ON-TABLE FLOATING POPUPS & CALLOUT BANNERS
            elif "popup" in tr:
                t0 = float(tr.get("t", 0.0))
                dur = float(tr.get("seconds", 1.2))
                if t0 <= t <= t0 + dur:
                    u = (t - t0) / max(1e-6, dur)
                    # Punchy spring overshoot in first 16%, hold, crisp fade in last 22%
                    if u < 0.16:
                        p = u / 0.16
                        sc = 0.40 + 0.78 * (1.0 - (1.0 - p) ** 3)
                    elif u < 0.30:
                        p = (u - 0.16) / 0.14
                        sc = lerp(1.18, 1.0, p)
                    else:
                        sc = 1.0
                    al = 1.0 if u < 0.78 else max(0.0, 1.0 - (u - 0.78) / 0.22)
                    rise = float(tr.get("riseUnits", 38.0)) * (1.0 - (1.0 - u) ** 2)
                    at = tr.get("at", [self.W * 0.5, self.H * 0.48])
                    popups_active.append({
                        "text": tr["popup"],
                        "subtext": tr.get("subtext"),
                        "at": [at[0], at[1] - rise],
                        "scale": sc,
                        "alpha": al,
                        "color": rgb_of(tr.get("color", "gold")),
                        "accent": rgb_of(tr.get("accentColor", "cyan")),
                        "style": tr.get("style", "score_pop"),
                    })

            # 9. HUD / MESSAGE CHOREOGRAPHY
            elif "hud" in tr or "message" in tr:
                hd = tr.get("hud") or tr.get("message")
                if isinstance(hd, dict):
                    t0 = float(hd.get("t", 0.0))
                    dur = float(hd.get("seconds", show["seconds"]))
                    if t0 <= t <= t0 + dur:
                        hud_state = hd

            # 10. BALL TRAIL
            elif "ballTrail" in tr:
                bt = tr["ballTrail"]
                t0 = float(bt.get("t", 0.0))
                dur = float(bt.get("seconds", show["seconds"]))
                if t0 <= t <= t0 + dur:
                    ball_trails.append(bt)

        return {
            "gi": max(0.0, min(1.0, gi_val)),
            "gi_tint": gi_tint,
            "lamps": lamp_states,
            "flashers": flasher_states,
            "sprites": sprite_overrides,
            "toy_angles": toy_angles,
            "toy_rpms": toy_rpms,
            "fx": fx_active,
            "popups": popups_active,
            "hud": hud_state,
            "shake": (shake_dx, shake_dy),
            "rising_state": rising_state,
            "ball_trails": ball_trails,
        }

    def render_frame(self, show: dict, t: float, frame_idx: int) -> Image.Image:
        st = self.evaluate_show(show, t)
        # 1. Playfield buffer with GI modulation + optional atmospheric tint
        gi = st["gi"]
        blend = np.clip(gi * self.gi_mask, 0.0, 1.0)
        pf = self.bg_unlit * (1.0 - blend) + self.bg_lit * blend
        if gi < 0.35:
            # Dramatic dark-room stage dim (pulls shadows down cleanly so lit lamps & flashers EXPLODE!)
            dark_k = 0.42 + 0.58 * (gi / 0.35)
            pf *= dark_k
        if st["gi_tint"] is not None:
            tr, tg, tb = st["gi_tint"]
            wash = np.array([tr, tg, tb], dtype=np.float32) * (0.14 * max(0.25, gi))
            pf += wash * self.gi_mask

        # 2. UNDER_BALL: toy bases, characters, rollovers, lamps + ADDITIVE LAMP BLOOMS, rising hatch
        for toy in self.layout.get("toys") or []:
            tid = toy["id"]
            if toy.get("type") == "animated_character":
                p = toy["placement"]
                fr = st["sprites"].get(tid, st["sprites"].get(tid.replace("char_", ""), "idle"))
                im = self.get_scaled(toy["sheet"], fr, scale=p["scale"], angle_deg=p["angle"])
                alpha_blend_rgba(pf, im, (toy["center"][0] + p["offset"][0]) * self.S, (toy["center"][1] + p["offset"][1]) * self.S)
                continue
            for lname, lay in (toy.get("layers") or {}).items():
                if lay.get("layer") != "under_ball":
                    continue
                p = lay["placement"]
                cx = (toy["center"][0] + p["offset"][0]) * self.S
                cy = (toy["center"][1] + p["offset"][1]) * self.S
                ang = p["angle"]
                if "rpm" in str(toy).lower() or lname in ("gear", "turntable", "platter", "throat"):
                    rpm = st["toy_rpms"].get(tid, toy.get("spinRpmIdle", 8.0))
                    ang += (rpm * 6.0) * t
                im = self.get_scaled(lay["sheet"], self.sheets[lay["sheet"]]["frameOrder"][0], scale=p["scale"], angle_deg=ang)
                alpha_blend_rgba(pf, im, cx, cy)

        for ro in self.layout.get("rollovers") or []:
            rp = ro["placement"]
            im = self.get_scaled("rollovers", "up", scale=rp["scale"], angle_deg=rp["angle"])
            alpha_blend_rgba(pf, im, (ro["center"][0] + rp["offset"][0]) * self.S, (ro["center"][1] + rp["offset"][1]) * self.S)

        # Single-source lamps + ADDITIVE HALO BLOOM!
        for lp in self.lamps:
            lid = lp["id"]
            br, col = st["lamps"].get(lid, (0.0, rgb_of(lp["color"])))
            is_lit = br > 0.12
            im = self.get_lamp_sprite(lp["shape"], lp["size"], lp["angleDeg"], col, is_lit)
            cx, cy = lp["center"][0] * self.S, lp["center"][1] * self.S
            alpha_blend_rgba(pf, im, cx, cy, alpha_mul=(0.38 + 0.62 * br) if is_lit else 1.0)
            if br > 0.08:
                rad_px = max(14, int(round(lp["size"] * 1.15 * self.S)))
                glow = self.get_glow(rad_px, col, core_hot=0.35, rays=False)
                add_rgb_patch(pf, glow, cx, cy, gain=0.68 * br)

        # Rising obstacle hatch (`under_ball`)
        for ro in self.layout.get("risingObstacles") or []:
            rc = ro["opening"]["center"]
            rs = st["rising_state"]
            is_open = rs not in ("down", "hatch_closed", "spire_hidden", "anvil_hidden", "pyro_hidden")
            hlay = ro["layers"]["hatch"]
            hfr = hlay["frames"][1] if is_open else hlay["frames"][0]
            hp = hlay["placement"]["up" if is_open else "down"]
            im = self.get_scaled(hlay["sheet"], hfr, scale=hp["scale"], angle_deg=hp["angle"])
            alpha_blend_rgba(pf, im, (rc[0] + hp["offset"][0]) * self.S, (rc[1] + hp["offset"][1]) * self.S)
            if is_open:
                add_rgb_patch(pf, self.get_glow(int(58 * self.S), (0, 245, 255) if self.table_id == "abyss_carnival" else (255, 120, 20), core_hot=0.3), rc[0] * self.S, rc[1] * self.S, gain=0.55)

        # 3. BALL_PLANE: drops, standups, captive, gates, plunger, slings, bumpers, spinners, rising tower, jaw, flippers, BALLS!
        for dt in self.layout.get("dropTargets") or []:
            dp = dt["placement"]
            fr = st["sprites"].get(dt["id"], self.sheets[dt["sheet"]]["frameOrder"][0])
            mx = (dt["a"][0] + dt["b"][0]) * 0.5 + dp["offset"][0]
            my = (dt["a"][1] + dt["b"][1]) * 0.5 + dp["offset"][1]
            alpha_blend_rgba(pf, self.get_scaled(dt["sheet"], fr, scale=dp["scale"], angle_deg=dp["angle"]), mx * self.S, my * self.S)

        for stg in self.layout.get("standupTargets") or []:
            sp = stg["placement"]
            fr = st["sprites"].get(stg["id"], "lit" if gi > 0.65 else "off")
            alpha_blend_rgba(pf, self.get_scaled(stg["sheet"], fr, scale=sp["scale"], angle_deg=sp["angle"]), (stg["center"][0] + sp["offset"][0]) * self.S, (stg["center"][1] + sp["offset"][1]) * self.S)

        cp = self.layout.get("captivePrism")
        if cp:
            cpp = cp["placement"]
            fr = st["sprites"].get(cp["id"], "hit_flare" if gi > 0.85 else "idle")
            alpha_blend_rgba(pf, self.get_scaled(cp["sheet"], fr, scale=cpp["scale"], angle_deg=cpp["angle"]), (cp["home"][0] + cpp["offset"][0]) * self.S, (cp["home"][1] + cpp["offset"][1]) * self.S)

        for gm in self.layout.get("gatesAndMechs") or []:
            gp = gm["placement"]
            if gm["type"] == "diverter":
                ang = st["toy_angles"].get(gm["id"], gp.get("closed", gp["angle"]))
                self.draw_pivoted(pf, gm["sheet"], gm["frame"], [gm["pivot"][0] + gp["offset"][0], gm["pivot"][1] + gp["offset"][1]], [0.16, 0.50], ang, scale=gp["scale"])
            elif gm["type"] == "one_way_gate":
                self.draw_pivoted(pf, gm["sheet"], gm["frame"], [gm["pivot"][0] + gp["offset"][0], gm["pivot"][1] + gp["offset"][1]], [0.50, 0.20], gp["angle"], scale=gp["scale"])
            else:
                fr = st["sprites"].get(gm["id"], gm["frames"][0])
                alpha_blend_rgba(pf, self.get_scaled(gm["sheet"], fr, scale=gp["scale"], angle_deg=gp["angle"]), (gm["center"][0] + gp["offset"][0]) * self.S, (gm["center"][1] + gp["offset"][1]) * self.S)

        pl = self.layout.get("plunger")
        if pl:
            plp = pl["placement"]
            spr_im = self.get_scaled(pl["springSheet"], "spring_rest", scale=plp["scale"])
            rod_im = self.get_scaled(pl["rodSheet"], "rod", scale=plp["scale"])
            alpha_blend_rgba(pf, spr_im, pl["laneCenterX"] * self.S, (pl["restTopY"] + 58 + self.sheets[pl["springSheet"]]["cellUnits"][1] * 0.5) * self.S)
            alpha_blend_rgba(pf, rod_im, pl["laneCenterX"] * self.S, (pl["restTopY"] + self.sheets[pl["rodSheet"]]["cellUnits"][1] * 0.5) * self.S)

        for sl_idx, sl in enumerate(self.layout.get("slingshots") or []):
            sp = sl["placement"]
            pts = sl["points"]
            cx = sum(p[0] for p in pts) / 3.0 + sp["offset"][0]
            cy = sum(p[1] for p in pts) / 3.0 + sp["offset"][1]
            side = "right" if "right" in sl["id"] else ("left" if sl_idx == 0 else "right")
            fr = st["sprites"].get(sl["id"], f"{side}_rest")
            alpha_blend_rgba(pf, self.get_scaled(sl["sheet"], fr, scale=sp["scale"], angle_deg=sp["angle"]), cx * self.S, cy * self.S)

        for bp in self.layout.get("bumpers") or []:
            bpp = bp["placement"]
            fr = st["sprites"].get(bp["id"], f"{bp['color']}_idle")
            is_hit = fr.endswith("_hit")
            im = self.get_scaled(bp["sheet"], fr, scale=bpp["scale"] * (1.06 if is_hit else 1.0), angle_deg=bpp["angle"])
            cx, cy = (bp["center"][0] + bpp["offset"][0]) * self.S, (bp["center"][1] + bpp["offset"][1]) * self.S
            alpha_blend_rgba(pf, im, cx, cy)
            if is_hit:
                add_rgb_patch(pf, self.get_glow(int(48 * self.S), rgb_of(bp["color"]), core_hot=0.55, rays=True), cx, cy, gain=0.85)

        for spn in self.layout.get("spinners") or []:
            spnp = spn["placement"]
            fr_list = self.sheets[spn["sheet"]]["frameOrder"]
            fr = st["sprites"].get(spn["id"], fr_list[0])
            alpha_blend_rgba(pf, self.get_scaled(spn["sheet"], fr, scale=spnp["scale"], angle_deg=spnp["angle"]), (spn["center"][0] + spnp["offset"][0]) * self.S, (spn["center"][1] + spnp["offset"][1]) * self.S)

        # Rising obstacle solid body (`ball_plane`) — stay hidden while hatch is still closed OR glowing open before emergence!
        for ro in self.layout.get("risingObstacles") or []:
            rs = st["rising_state"]
            if rs not in ("down", "hatch_closed", "hatch_open_glow", "spire_hidden", "anvil_hidden", "pyro_hidden") and not str(rs).startswith("hatch_"):
                rc = ro["opening"]["center"]
                body_key = next(k for k in ro["layers"] if k != "hatch")
                blay = ro["layers"][body_key]
                bfr = rs if rs in blay["frames"] else blay["frames"][2]
                bp = blay["placement"]["up"]
                im = self.get_scaled(blay["sheet"], bfr, scale=bp["scale"], angle_deg=bp["angle"])
                alpha_blend_rgba(pf, im, (rc[0] + bp["offset"][0]) * self.S, (rc[1] + bp["offset"][1]) * self.S)

        # Ball-plane toy layers (e.g. articulated jaws!)
        for toy in self.layout.get("toys") or []:
            for lname, lay in (toy.get("layers") or {}).items():
                if lay.get("layer") != "ball_plane":
                    continue
                p = lay["placement"]
                tkey = f"{toy['id']}.{lname}"
                ang = st["toy_angles"].get(tkey, p.get("closed", p["angle"]))
                piv = toy.get("jawPivot", toy["center"])
                self.draw_pivoted(pf, lay["sheet"], self.sheets[lay["sheet"]]["frameOrder"][0], [piv[0] + p["offset"][0], piv[1] + p["offset"][1]], lay.get("pivotNorm", [0.5, 0.2]), ang, scale=p["scale"])

        # Flippers
        for fl in self.layout.get("flippers") or []:
            fp = fl["placement"]
            fkey = st["sprites"].get(fl["id"], f"{fl['frame']}_rest")
            piv_norm = self.sheets["flippers"]["pivotsNorm"][fkey]
            ang = st["toy_angles"].get(fl["id"], fp["angle"])
            self.draw_pivoted(pf, "flippers", fkey, [fl["pivot"][0] + fp["offset"][0], fl["pivot"][1] + fp["offset"][1]], piv_norm, ang, scale=fp["scale"])

        # Demo moving pinballs (playfield layer vs elevated ramp layer) + live ball positions for banner ducking!
        demo_balls = show.get("demoBalls") or []
        ball_im = self.get_scaled("ball", "default", scale=1.0)
        elevated_ball_draws = []
        active_ball_pos_u = []
        for db in demo_balls:
            pts = db["path"]
            t0 = float(db.get("t", 0.0))
            dur = float(db.get("seconds", show["seconds"]))
            if not (t0 <= t <= t0 + dur):
                continue
            def sample_path(tau, _pts=pts, _t0=t0, _dur=dur):
                u = max(0.0, min(1.0, (tau - _t0) / max(1e-6, _dur))) * (len(_pts) - 1)
                i0 = min(len(_pts) - 2, int(u))
                f = u - i0
                return lerp(_pts[i0][0], _pts[i0 + 1][0], f), lerp(_pts[i0][1], _pts[i0 + 1][1], f)
            bx, by = sample_path(t)
            active_ball_pos_u.append((bx, by))
            trail_col = rgb_of(db.get("trailColor", st["ball_trails"][0]["color"] if st["ball_trails"] else "cyan"))
            is_elev = bool(db.get("elevated", False))
            if is_elev:
                elevated_ball_draws.append((sample_path, bx, by, trail_col, db))
            else:
                if st["ball_trails"] or db.get("trail", True):
                    for k in range(10, 0, -1):
                        tx, ty = sample_path(t - k * 0.016)
                        frac = 1.0 - k / 11.0
                        rad = max(6, int((5.0 + 12.0 * frac) * self.S))
                        add_rgb_patch(pf, self.get_glow(rad, trail_col, core_hot=0.55), tx * self.S, ty * self.S, gain=0.42 * frac)
                alpha_blend_rgba(pf, ball_im, bx * self.S, by * self.S)

        # 4. OVER_BALL: ramps, wireforms, spinning wheels, canopies, golem armor/crown
        for rm in self.layout.get("ramps") or []:
            im, cx, cy = self.ramp_scaled[rm["id"]]
            alpha_blend_rgba(pf, im, cx, cy)
        for toy in self.layout.get("toys") or []:
            for lname, lay in (toy.get("layers") or {}).items():
                if lay.get("layer") != "over_ball":
                    continue
                p = lay["placement"]
                tkey = f"{toy['id']}.{lname}"
                if "pivot" in lay and tkey not in st["toy_angles"]:
                    rpm = st["toy_rpms"].get(toy["id"], toy.get("spinRpmIdle", 6.0))
                    ang = p["angle"] + (rpm * 6.0) * t
                    self.draw_pivoted(pf, lay["sheet"], self.sheets[lay["sheet"]]["frameOrder"][0], [lay["pivot"][0] + p["offset"][0], lay["pivot"][1] + p["offset"][1]], lay.get("pivotNorm", [0.5, 0.5]), ang, scale=p["scale"])
                elif "pivot" in lay and tkey in st["toy_angles"]:
                    ang = st["toy_angles"][tkey]
                    self.draw_pivoted(pf, lay["sheet"], self.sheets[lay["sheet"]]["frameOrder"][0], [lay["pivot"][0] + p["offset"][0], lay["pivot"][1] + p["offset"][1]], lay.get("pivotNorm", [0.5, 0.5]), ang, scale=p["scale"])
                else:
                    ang = st["toy_angles"].get(tkey, p.get("closed", p["angle"]))
                    im = self.get_scaled(lay["sheet"], self.sheets[lay["sheet"]]["frameOrder"][0], scale=p["scale"], angle_deg=ang)
                    alpha_blend_rgba(pf, im, (toy["center"][0] + p["offset"][0]) * self.S, (toy["center"][1] + p["offset"][1]) * self.S)

        # 4B. ELEVATED_BALLS: balls visibly riding ON TOP of overhead ramps & wireforms!
        if elevated_ball_draws:
            elev_ball_im = self.get_scaled("ball", "default", scale=1.08)
            for sample_path, bx, by, trail_col, db in elevated_ball_draws:
                if st["ball_trails"] or db.get("trail", True):
                    for k in range(10, 0, -1):
                        tx, ty = sample_path(t - k * 0.016)
                        frac = 1.0 - k / 11.0
                        rad = max(6, int((5.0 + 13.0 * frac) * self.S))
                        add_rgb_patch(pf, self.get_glow(rad, trail_col, core_hot=0.58), tx * self.S, ty * self.S, gain=0.46 * frac)
                alpha_blend_rgba(pf, elev_ball_im, bx * self.S, by * self.S)

        # 5. FX_OVER_ALL: Flasher domes + BLAZING additive lens flares + FX bursts + Floating score popups!
        for fl in self.flashers:
            flp = fl["placement"]
            inten, col, brad = st["flashers"].get(fl["id"], (0.0, rgb_of(fl["color"]), 84.0))
            cx, cy = (fl["center"][0] + flp["offset"][0]) * self.S, (fl["center"][1] + flp["offset"][1]) * self.S
            if inten > 0.08:
                im = self.get_scaled("flashers_and_fx", "flasher_lit", scale=flp["scale"] * (1.05 + 0.25 * inten))
                alpha_blend_rgba(pf, im, cx, cy)
                flare = self.get_glow(int(brad * self.S), col, core_hot=0.72, rays=True)
                add_rgb_patch(pf, flare, cx, cy, gain=0.92 * inten)
            else:
                im = self.get_scaled("flashers_and_fx", "flasher_off", scale=flp["scale"] * 0.85)
                alpha_blend_rgba(pf, im, cx, cy)

        for fx in st["fx"]:
            base_im = self.get_scaled(fx["sheet"], fx["frame"], scale=fx["scale"], angle_deg=fx["angle"])
            if fx["color"] is not None:
                base_im = tint_fx_rgba(base_im, fx["color"])
            cx, cy = fx["at"][0] * self.S, fx["at"][1] * self.S
            if fx["additive"]:
                add_rgba_additive(pf, base_im, cx, cy, alpha_mul=fx["alpha"])
            else:
                alpha_blend_rgba(pf, base_im, cx, cy, alpha_mul=fx["alpha"])

        # Floating playfield popups DISABLED per Ryan's 5:25 PM directive (show_overlap_policy.json v2.0):
        # 100% of scoring, awards, modes, jackpots, and big moments live on the LED Status Board!
        demo_vals = {
            "points": "3,000,000", "base": "450,000", "bonus_x": "5", "total": "2,250,000",
            "mult": "3", "ball": "2", "balls": "3", "locks": "2", "count": "4", "left": "2",
            "seconds": "30", "mode": "CORAL RUSH", "best": "48,925,400", "extra_balls": "1",
            "db": "110", "rpm": "78", "fuses": "3",
        }
        demo_vals.update({k: str(v) for k, v in (show.get("demoValues") or {}).items()})

        def fmt_live(s: str | None) -> str:
            if not s:
                return ""
            out_s = str(s)
            for k, v in demo_vals.items():
                out_s = out_s.replace("{" + k + "}", v)
            return out_s

        # 6. Composite onto 1280 x 960 frame with camera shake + LIVE ANIMATED HUD PANEL!
        frame = self.surround_f32.copy()
        sdx, sdy = int(round(st["shake"][0] * self.S)), int(round(st["shake"][1] * self.S))
        pf_clamped = np.clip(pf, 0.0, 255.0)
        px0, py0 = self.pf_x + sdx, self.pf_y + sdy
        sx0, sy0 = max(0, -px0), max(0, -py0)
        dx0, dy0 = max(0, px0), max(0, py0)
        bw, bh = min(self.pf_w - sx0, self.CW - dx0), min(self.pf_h - sy0, self.CH - dy0)
        if bw > 0 and bh > 0:
            frame[dy0:dy0 + bh, dx0:dx0 + bw] = pf_clamped[sy0:sy0 + bh, sx0:sx0 + bw]

        # Animated HUD panel on the right
        hud_buf = np.asarray(self.hud_panel_res.convert("RGBA"), dtype=np.float32)
        hud_rgba = self.hud_panel_res.copy()
        kw, kh = hud_rgba.size
        hd = st["hud"] or {}
        score0 = int(show.get("demoScoreStart", 12450000))
        no_roll = any(k in show["id"] for k in ("attract", "tilt", "drain", "game_over"))
        score1 = int(show.get("demoScoreEnd", score0 if no_roll else score0 + 3000000))
        score_now = int(round(lerp(score0, score1, min(1.0, t / max(0.25, show["seconds"] * 0.72)))))
        score_pop = 1.0 + 0.14 * max(0.0, math.sin(min(1.0, t / 0.35) * math.pi)) if score1 > score0 else 1.0

        def paste_hud(fg, fx, fy):
            hud_rgba.alpha_composite(fg, (int(round(fx - fg.width * 0.5)), int(round(fy - fg.height * 0.5))))

        # Kinetic 120 Hz LED Status Board animations (wipes, slams, glowing LED glass wash, optional boardFx bursts!)
        hd_t0 = float(hd.get("t", 0.0))
        hd_dur = max(0.2, float(hd.get("seconds", show["seconds"])))
        hd_u = max(0.0, min(1.0, (t - hd_t0) / hd_dur))
        trans = hd.get("transition", "fade")
        bmode = hd.get("boardMode", "message_bay")
        is_takeover = (bmode == "full_board_takeover")
        # Compute entrance scale & horizontal slide for kinetic LED board feel
        enter_frac = min(1.0, (t - hd_t0) / 0.22) if t >= hd_t0 else 0.0
        if trans == "zoom_slam":
            led_sc = 0.55 + 0.62 * apply_ease(enter_frac, "easeOutBack") if enter_frac < 1.0 else (1.0 + 0.04 * math.sin(2.0 * math.pi * 2.0 * t))
            led_dx = 0.0
        elif trans == "wipe_left":
            led_sc = 1.0
            led_dx = (1.0 - apply_ease(enter_frac, "easeOutCubic")) * (kw * 0.22)
        elif trans == "iris_burst":
            led_sc = 0.72 + 0.28 * apply_ease(enter_frac, "easeOutCubic")
            led_dx = 0.0
        else:
            led_sc = 1.0
            led_dx = 0.0

        # LED glass inner tint wash + optional boardFx starburst on full_board_takeover!
        if is_takeover and hd:
            wash_rgb = rgb_of(hd.get("tubePulseColor", "gold"))
            wash_ov = Image.new("RGBA", (kw, kh), (0, 0, 0, 0))
            wdr = ImageDraw.Draw(wash_ov, "RGBA")
            w_pulse = int(42 + 34 * (0.5 + 0.5 * math.sin(2.0 * math.pi * 2.2 * t)))
            wdr.rounded_rectangle([int(kw * 0.20), int(kh * 0.515), int(kw * 0.80), int(kh * 0.715)], radius=12, fill=(*wash_rgb, w_pulse))
            hud_rgba.alpha_composite(wash_ov)
            bfx_name = hd.get("boardFx")
            if bfx_name and ("flashers_and_fx", bfx_name) in self.frames:
                bfx_im = tint_fx_rgba(self.frames[("flashers_and_fx", bfx_name)], wash_rgb)
                bsz = int(kw * (0.44 + 0.14 * (0.5 + 0.5 * math.sin(2.0 * math.pi * 1.8 * t))))
                bfx_r = bfx_im.resize((bsz, bsz), Image.Resampling.LANCZOS).rotate(-(t * 55.0), resample=Image.Resampling.BICUBIC, expand=True)
                arr_b = np.asarray(bfx_r).copy()
                arr_b[..., 3] = np.clip(arr_b[..., 3].astype(np.float32) * 0.52, 0, 255).astype(np.uint8)
                paste_hud(Image.fromarray(arr_b, "RGBA"), kw * 0.50, kh * 0.618)

        if self.table_id == "neon_monster_jam":
            paste_hud(render_text_sprite(self.fonts, "arcade_cyan", "SCORE", max(10, int(kh * 0.018)), int(kw * 0.34), tint_rgb=(255, 230, 50)), kw * 0.50, kh * 0.206)
            paste_hud(render_text_sprite(self.fonts, "score_gold", f"{score_now:,}", max(15, int(kh * 0.042 * score_pop)), int(kw * 0.35), glow_rgba=(255, 190, 40, 145)), kw * 0.50, kh * 0.252)
            paste_hud(render_text_sprite(self.fonts, "arcade_cyan", fmt_live(hd.get("ballText", "BALL 2  4X")), max(11, int(kh * 0.025)), int(kw * 0.34), tint_rgb=(0, 220, 255)), kw * 0.50, kh * 0.418)
            title_line = fmt_live(hd.get("title", show["id"].replace("_", " ").upper()))
            sub_line = fmt_live(hd.get("subtitle", ""))
            th1 = max(13, int(kh * (0.032 if is_takeover else 0.026) * led_sc))
            th2 = max(11, int(kh * (0.026 if is_takeover else 0.022) * led_sc))
            paste_hud(render_text_sprite(self.fonts, "arcade_cyan", title_line, th1, int(kw * 0.38), tint_rgb=rgb_of(hd.get("tubePulseColor", "yellow")), glow_rgba=(*rgb_of(hd.get("tubePulseColor", "purple")), 210)), kw * 0.50 + led_dx, kh * 0.576)
            if sub_line:
                paste_hud(render_text_sprite(self.fonts, "arcade_cyan", sub_line, th2, int(kw * 0.38), tint_rgb=(255, 238, 100), glow_rgba=(255, 190, 40, 160)), kw * 0.50 + led_dx, kh * 0.626)
        else:
            paste_hud(render_text_sprite(self.fonts, "arcade_cyan", "SCORE", max(10, int(kh * 0.020)), int(kw * 0.44), tint_rgb=(255, 224, 70)), kw * 0.50, kh * 0.214)
            paste_hud(render_text_sprite(self.fonts, "score_gold", f"{score_now:,}", max(16, int(kh * 0.049 * score_pop)), int(kw * 0.50), glow_rgba=(255, 190, 40, 145)), kw * 0.50, kh * 0.266)
            paste_hud(render_text_sprite(self.fonts, "arcade_cyan", fmt_live(hd.get("ballText", "BALL 2  3X")), max(12, int(kh * 0.029)), int(kw * 0.46), tint_rgb=(0, 245, 255)), kw * 0.50, kh * 0.418)
            title_line = fmt_live(hd.get("title", show["id"].replace("_", " ").upper()))
            sub_line = fmt_live(hd.get("subtitle", ""))
            # Place Line 1 strictly in UPPER glass window (0.562) and Line 2 strictly in LOWER glass window (0.678)
            # so NO two-line message EVER crosses Abyss Carnival's 63% horizontal gold ornament!
            l1_y = 0.562
            l2_y = 0.678 if self.table_id == "abyss_carnival" else 0.616
            th1 = max(14, int(kh * (0.036 if is_takeover else 0.030) * led_sc))
            th2 = max(12, int(kh * (0.030 if is_takeover else 0.025) * led_sc))
            paste_hud(render_text_sprite(self.fonts, "arcade_cyan", title_line, th1, int(kw * 0.54), tint_rgb=rgb_of(hd.get("tubePulseColor", "gold")), glow_rgba=(*rgb_of(hd.get("tubePulseColor", "cyan")), 215)), kw * 0.50 + led_dx, kh * l1_y)
            if sub_line:
                paste_hud(render_text_sprite(self.fonts, "arcade_cyan", sub_line, th2, int(kw * 0.54), tint_rgb=(255, 238, 100), glow_rgba=(255, 190, 40, 175)), kw * 0.50 + led_dx, kh * l2_y)

        # Chasing animated jewel strip!
        pat = hd.get("jewelPattern", "chase")
        phase = int(t * (9.0 if "fast" in pat else 4.5))
        for j_idx, xf in enumerate([0.325, 0.395, 0.465, 0.535, 0.605, 0.675]):
            j_state = ((j_idx + phase) % 5) + 1 if "chase" in pat else (0 if pat == "off" else ((phase % 5) + 1 if (j_idx + phase) % 2 == 0 else 0))
            paste_hud(self.jewels[j_state], kw * xf, kh * 0.736)

        # Crisp desktop keyboard legend plate at bottom of HUD panel
        if self.table_id in ("molten_sugar_kingdom", "neon_monster_jam"):
            pdr = ImageDraw.Draw(hud_rgba, "RGBA")
            px0, py0, px1, py1 = int(kw * 0.185), int(kh * 0.806), int(kw * 0.815), int(kh * 0.954)
            border_c = (212, 134, 68, 245) if self.table_id == "molten_sugar_kingdom" else (0, 195, 255, 240)
            pdr.rounded_rectangle([px0, py0, px1, py1], radius=max(8, int(kw * 0.032)), fill=(14, 8, 14, 238), outline=border_c, width=max(2, int(kw * 0.007)))
        kb_tint = (255, 224, 100) if self.table_id == "molten_sugar_kingdom" else (125, 245, 255)
        for ki, kline in enumerate(["[Z] / [/]  FLIP", "[SPACE]  LAUNCH", "[X] / [.]  NUDGE", "[ESC]  PAUSE"]):
            paste_hud(render_text_sprite(self.fonts, "arcade_cyan", kline, max(10, int(kh * 0.020)), int(kw * 0.54), tint_rgb=kb_tint), kw * 0.50, kh * (0.833 + ki * 0.031))

        # Composite HUD panel onto frame
        alpha_blend_rgba(frame, hud_rgba, self.pn_x + kw * 0.5, self.pn_y + kh * 0.5)

        # Pulsing additive neon glow around HUD tubes + chasing top marquee bulbs!
        pulse_hz = float(hd.get("tubePulseHz", 1.8))
        pulse_rgb = rgb_of(hd.get("tubePulseColor", "cyan"))
        pulse_v = 0.5 + 0.5 * math.sin(2.0 * math.pi * pulse_hz * t)
        if pulse_v > 0.15:
            g_hud = self.get_glow(44, pulse_rgb, core_hot=0.25)
            for fx, fy in [(0.16, 0.25), (0.84, 0.25), (0.16, 0.60), (0.84, 0.60)]:
                add_rgb_patch(frame, g_hud, self.pn_x + kw * fx, self.pn_y + kh * fy, gain=0.45 * pulse_v)
        # Top arch chasing bulbs (7 warm gold marquee lights!)
        m_hz = float(hd.get("marqueeHz", 2.0))
        m_step = int(t * m_hz * 3.0)
        g_bulb = self.get_glow(22, (255, 224, 96), core_hot=0.75, rays=True)
        for bi in range(7):
            if (bi + m_step) % 2 == 0:
                ang = math.radians(-150 + bi * 20)
                bx = self.pn_x + kw * (0.50 + 0.34 * math.cos(ang))
                by = self.pn_y + kh * (0.145 + 0.085 * math.sin(ang))
                add_rgb_patch(frame, g_bulb, bx, by, gain=0.65)

        return Image.fromarray(np.clip(frame, 0.0, 255.0).astype(np.uint8), "RGB")

    def render_shows(self, out_root: Path, fps: int = 30, only_ids: set[str] | None = None):
        shows = self.layout.get("shows") or []
        if only_ids:
            shows = [s for s in shows if s["id"] in only_ids]
        table_out = out_root / self.table_id
        table_out.mkdir(parents=True, exist_ok=True)
        manifest = {"tableId": self.table_id, "fps": fps, "resolution": [self.CW, self.CH], "clips": []}

        for sh in shows:
            sid = sh["id"]
            dur = float(sh["seconds"])
            n_frames = max(1, int(round(dur * fps)))
            clip_dir = table_out / sid
            clip_dir.mkdir(parents=True, exist_ok=True)
            for old in clip_dir.glob("*.jpg"):
                old.unlink()
            t_start = time.time()
            key_indices = set(np.linspace(0, n_frames - 1, min(12, n_frames)).round().astype(int).tolist())
            story_imgs = []
            for fi in range(n_frames):
                t = fi / float(fps)
                im = self.render_frame(sh, t, fi)
                im.save(clip_dir / f"{fi + 1:04d}.jpg", quality=90)
                if fi in key_indices:
                    story_imgs.append((t, im.resize((426, 320), Image.Resampling.LANCZOS)))

            # Build 4x3 storyboard contact sheet for instant visual review!
            cols = 4
            rows = (len(story_imgs) + cols - 1) // cols
            sheet = Image.new("RGB", (cols * 426, rows * 320), (6, 8, 18))
            dr = ImageDraw.Draw(sheet)
            for idx, (ts, th) in enumerate(story_imgs):
                r, c = divmod(idx, cols)
                sheet.paste(th, (c * 426, r * 320))
                dr.rectangle([c * 426 + 6, r * 320 + 6, c * 426 + 88, r * 320 + 28], fill=(0, 0, 0))
                dr.text((c * 426 + 12, r * 320 + 11), f"{ts:4.2f}s", fill=(255, 235, 110))
            sheet.save(clip_dir / "contact_sheet.jpg", quality=88)

            sounds = [{"file": (tr["sound"] if tr["sound"].endswith(".wav") else tr["sound"] + ".wav"), "t": float(tr.get("t", 0.0))} for tr in (sh.get("tracks") or []) if "sound" in tr]
            mus_tr = next((tr["music"] for tr in (sh.get("tracks") or []) if "music" in tr), sh.get("music"))
            manifest["clips"].append({
                "id": sid, "trigger": sh.get("trigger") or (sh.get("triggers") or [""])[0], "frames": n_frames, "fps": fps,
                "seconds": dur, "loop": bool(sh.get("loop", False)),
                "music": (mus_tr + ".wav") if (isinstance(mus_tr, str) and mus_tr not in ("stop", "resume", "fade", "duck") and not mus_tr.endswith(".wav")) else mus_tr,
                "sounds": sounds,
            })
            print(f"  Rendered {self.table_id}/{sid}: {n_frames} frames ({dur:.2f}s @ {fps}fps) in {time.time() - t_start:.1f}s")

        manifest_path = table_out / "motion.json"
        if only_ids and manifest_path.exists():
            prev = json.loads(manifest_path.read_text(encoding="utf-8"))
            by_id = {c["id"]: c for c in (prev.get("clips") or [])}
            for c in manifest["clips"]:
                by_id[c["id"]] = c
            manifest["clips"] = list(by_id.values())
        manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
        print(f"Wrote {manifest_path} ({len(manifest['clips'])} clips)")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--table", required=True, help="Path to table directory (e.g. tools/art/tables/abyss_carnival)")
    ap.add_argument("--out-root", required=True, help="External motion output root directory")
    ap.add_argument("--fps", type=int, default=30)
    ap.add_argument("--shows", default=None, help="Comma-separated subset of show IDs to render")
    args = ap.parse_args()
    only = set(args.shows.split(",")) if args.shows else None
    ShowRenderer(Path(args.table)).render_shows(Path(args.out_root), fps=args.fps, only_ids=only)


if __name__ == "__main__":
    main()
