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
    "amber":     (255, 184, 48),
    "lemon":     (255, 232, 42),
    "yellow":    (255, 230, 20),
    "orange":    (255, 110, 18),
    "lava":      (255, 86, 12),
    "turquoise": (0, 242, 224),
    "teal":      (0, 212, 200),
    "green":     (46, 240, 96),
    "uv":        (170, 56, 255),
    "purple":    (155, 42, 255),
    "violet":    (168, 64, 255),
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
    if name == "easeInQuad":
        return u * u
    if name == "easeOutQuad":
        return 1.0 - (1.0 - u) ** 2
    if name == "easeInOutQuad":
        return 2.0 * u * u if u < 0.5 else 1.0 - ((-2.0 * u + 2.0) ** 2) / 2.0
    if name == "easeInCubic":
        return u ** 3
    if name == "easeOutCubic":
        return 1.0 - (1.0 - u) ** 3
    if name == "easeInOutCubic":
        return 4.0 * u ** 3 if u < 0.5 else 1.0 - ((-2.0 * u + 2.0) ** 3) / 2.0
    if name == "easeOutQuart":
        return 1.0 - (1.0 - u) ** 4
    if name == "easeInOutSine":
        return 0.5 - 0.5 * math.cos(math.pi * u)
    if name == "easeOutBack":
        c1, c3 = 1.70158, 2.70158
        return 1.0 + c3 * ((u - 1.0) ** 3) + c1 * ((u - 1.0) ** 2)
    if name == "step":
        return 1.0 if u >= 1.0 else 0.0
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


def render_text_sprite(fonts, fk: str, text: str, target_h: int, max_w: int | None = None, tint_rgb=None, glow_rgba=None, stroke_px: int = 0) -> Image.Image:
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
        # Boost mid-luminance so tinted LED letters stay super-bright & high-contrast!
        lum_b = np.clip((lum / 255.0) ** 0.72 * 255.0, 0.0, 255.0)
        wh = np.clip((lum - 185.0) / 70.0, 0.0, 1.0)
        tr, tg, tb = tint_rgb
        raw = Image.fromarray(np.stack([
            np.clip(lum_b * (tr / 235.0) * (1 - wh * 0.55) + tr * wh * 0.55, 0, 255),
            np.clip(lum_b * (tg / 235.0) * (1 - wh * 0.55) + tg * wh * 0.55, 0, 255),
            np.clip(lum_b * (tb / 235.0) * (1 - wh * 0.55) + tb * wh * 0.55, 0, 255), a
        ], axis=-1).astype(np.uint8), "RGBA")
    sc = target_h / float(lh)
    if max_w is not None and raw.width * sc > max_w:
        sc = max_w / float(raw.width)
    nw, nh = max(1, int(round(raw.width * sc))), max(1, int(round(raw.height * sc)))
    res = raw.resize((nw, nh), Image.Resampling.LANCZOS)
    pad = max(8, target_h // 3 + stroke_px)
    out = Image.new("RGBA", (nw + pad * 2, nh + pad * 2), (0, 0, 0, 0))
    am = res.split()[3]
    # Vivid colored outer neon halo (drawn behind obsidian stroke so letter core stays crisp >=14:1 contrast!)
    if glow_rgba is not None:
        ga = Image.new("L", out.size, 0); ga.paste(am, (pad, pad))
        gl = Image.new("RGBA", out.size, glow_rgba)
        gl.putalpha(Image.fromarray(np.clip(np.asarray(ga, np.float32) * (glow_rgba[3] / 255.0), 0, 255).astype(np.uint8), "L"))
        out.alpha_composite(gl.filter(ImageFilter.GaussianBlur(radius=max(4, target_h // 7))))
    # Crisp dark obsidian stroke + tight drop shadow for razor-sharp LED legibility
    st_r = max(1, stroke_px if stroke_px > 0 else max(1, target_h // 18))
    sa = Image.new("L", out.size, 0); sa.paste(am, (pad, pad))
    sa_dil = sa.filter(ImageFilter.MaxFilter(size=st_r * 2 + 1))
    st_im = Image.new("RGBA", out.size, (3, 5, 14, 248)); st_im.putalpha(sa_dil)
    out.alpha_composite(st_im)
    sh_a = Image.new("L", out.size, 0); sh_a.paste(am, (pad + 2, pad + max(2, target_h // 14)))
    sh = Image.new("RGBA", out.size, (2, 3, 10, 225)); sh.putalpha(sh_a)
    out.alpha_composite(sh.filter(ImageFilter.GaussianBlur(radius=max(2, target_h // 14))))
    out.alpha_composite(res, (pad, pad))
    return out


def wrap_takeover_title(title: str) -> list[str]:
    """Split multi-word hero titles cleanly into 2 bold stacked lines so letters fill Window 1 at ~2x size!"""
    words = title.strip().split()
    if len(words) <= 1 or len(title) <= 9:
        return [title.strip()]
    best = None
    best_score = 1e9
    for i in range(1, len(words)):
        a = " ".join(words[:i])
        b = " ".join(words[i:])
        score = max(len(a), len(b)) * 2.0 + abs(len(a) - len(b)) * 0.4
        if score < best_score:
            best_score = score
            best = [a, b]
    return best or [title.strip()]


def draw_led_window(canvas_rgba: Image.Image, box: tuple[int, int, int, int], accent_rgb: tuple[int, int, int], t: float, pulse_hz: float = 2.0, active_rim: bool = True, radius: int = 10):
    """Draw deep obsidian LED-matrix glass (#030610) + subtle dark scanlines + vivid PERIMETER neon rim (NEVER same-hue wash behind text!)."""
    x0, y0, x1, y1 = box
    ov = Image.new("RGBA", canvas_rgba.size, (0, 0, 0, 0))
    dr = ImageDraw.Draw(ov, "RGBA")
    dr.rounded_rectangle([x0, y0, x1, y1], radius=radius, fill=(3, 6, 15, 236))
    # Subtle dark LED scanlines (keeps glass pitch-dark while giving authentic DMD texture)
    for yy in range(y0 + 3, y1 - 2, 4):
        dr.line([(x0 + 4, yy), (x1 - 4, yy)], fill=(1, 2, 7, 130), width=1)
    if active_rim:
        p = 0.65 + 0.35 * (0.5 + 0.5 * math.sin(2.0 * math.pi * pulse_hz * t))
        rim_a = int(np.clip(230 * p, 120, 255))
        # Outer rim glow only along the border (text center stays pure obsidian -> >= 14:1 contrast!)
        dr.rounded_rectangle([x0 + 1, y0 + 1, x1 - 1, y1 - 1], radius=max(4, radius - 1), outline=(*accent_rgb, rim_a), width=3)
        dr.rounded_rectangle([x0 + 4, y0 + 4, x1 - 4, y1 - 4], radius=max(3, radius - 3), outline=(*accent_rgb, int(rim_a * 0.35)), width=2)
    canvas_rgba.alpha_composite(ov)


def short_strip_badge(sub_line: str, hd: dict, show_id: str) -> str:
    """Compact high-impact right-bay payoff badge for portrait phone LED strips (<= 11 chars, never a bare digit)."""
    if hd.get("stripBadge"):
        return str(hd["stripBadge"])
    s = (sub_line or "").strip().upper()
    if not s:
        return "GO!"
    if len(s) <= 10:
        return s
    # Compact common arcade payoffs cleanly
    for pat, rep in [
        ("3 BALLS ARROWS LIT", "3 BALLS!"), ("3 BALLS RELEASED", "3 BALLS!"),
        ("2 BALLS RELEASED", "2 BALLS!"), ("4 BALLS RELEASED", "4 BALLS!"),
        ("3 BALLS 60S", "3 BALLS!"), ("BALLS RELEASED", "MULTIBALL"),
        ("BALLS LOOSE", "3 BALLS!"), ("6 HITS FOR SUPER", "HIT 6X!"),
        ("5 HITS FOR SUPER", "HIT 5X!"), ("HIT SPIRE", "HIT SPIRE!"),
        ("SHOOT JACKPOTS", "JACKPOTS!"), ("SHOOT LIT", "SHOOT LIT!"),
        (" BONUS", ""), (",000,000", "M"), ("000,000", "M"), (",500,000", ".5M"),
        (",000", "K"),
    ]:
        s = s.replace(pat, rep)
    s = s.strip()
    if len(s) <= 11:
        return s
    words = s.split()
    if len(words) >= 2 and len(words[0] + " " + words[1]) <= 11:
        return words[0] + " " + words[1]
    return words[0][:11]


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

        # Load playfield backgrounds & GI mask at exact viewport size (supports transparent RGBA shaped cabinets like Voltage Fang Flying-V!)
        bg_u_im = Image.open(self.export_dir / "background.png").convert("RGBA").resize((self.pf_w, self.pf_h), Image.Resampling.LANCZOS)
        bg_l_im = Image.open(self.export_dir / "background_lit.png").convert("RGBA").resize((self.pf_w, self.pf_h), Image.Resampling.LANCZOS)
        bg_u_arr = np.asarray(bg_u_im, dtype=np.float32)
        bg_l_arr = np.asarray(bg_l_im, dtype=np.float32)
        self.bg_unlit = bg_u_arr[..., :3]
        self.bg_lit = bg_l_arr[..., :3]
        self.pf_alpha = (bg_u_arr[..., 3:4] / 255.0)
        self.has_pf_alpha = bool(np.min(bg_u_arr[..., 3]) < 250)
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

        # Load authoritative cabinet window geometry, BALL accent color, and jewel strip sizing from ui.json!
        ui_doc = json.loads((IFACE_EXPORT.parent / "ui.json").read_text(encoding="utf-8"))
        tskin = (ui_doc.get("tableSkins") or {}).get(self.table_id) or {}
        dt_lays = ui_doc["layouts"] if self.table_id == "abyss_carnival" else (tskin.get("layouts") or ui_doc["layouts"])
        self.ui_hp = dt_lays["desktop_mac_linux"]["hudPanel"]
        self.ball_rgb = tuple((self.ui_hp.get("texts") or {}).get("ballStatus", {}).get("colorRgb") or [214, 252, 255])
        self.panel_jewels_norm = tskin.get("panelJewelsNorm")

        jw_atlas = Image.open(IFACE_EXPORT / "hud_jewels.png").convert("RGBA")
        jw_diam_norm = float((self.panel_jewels_norm or {}).get("diamWidthNorm", 0.058))
        jw_d = max(10, int(round(self.pn_w * jw_diam_norm)))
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
        if order in ("counter_clockwise", "counterclockwise"):
            return sorted(items, key=lambda x: -math.atan2(x["center"][1] - cy, x["center"][0] - cx))
        if order == "bottom_up":
            return sorted(items, key=lambda x: -x["center"][1])
        if order == "top_down":
            return sorted(items, key=lambda x: x["center"][1])
        if order in ("left_right", "left_to_right"):
            return sorted(items, key=lambda x: x["center"][0])
        if order in ("right_left", "right_to_left"):
            return sorted(items, key=lambda x: -x["center"][0])
        if order in ("radial_out", "radial"):
            return sorted(items, key=lambda x: math.hypot(x["center"][0] - cx, x["center"][1] - cy))
        if order == "radial_in":
            return sorted(items, key=lambda x: -math.hypot(x["center"][0] - cx, x["center"][1] - cy))
        return items

    def get_board_anim_def(self, anim_id: str | None) -> dict | None:
        if not anim_id:
            return None
        ba = self.pres.get("boardAnimations")
        if isinstance(ba, dict) and anim_id in ba:
            return ba[anim_id]
        hc = self.pres.get("hudChoreography") or {}
        ba2 = hc.get("boardAnimations")
        if isinstance(ba2, dict) and anim_id in ba2:
            return ba2[anim_id]
        return None

    def render_board_animation(self, canvas_rgba: Image.Image, box: tuple[int, int, int, int],
                               anim_def: dict, local_t: float, radius: int = 8,
                               is_portrait_strip: bool = False):
        """Render an executable 120 Hz multi-sprite boardAnimation clipped strictly to `box`."""
        sprites = anim_def.get("sprites")
        if not sprites:
            return
        x0, y0, x1, y1 = box
        bw, bh = max(1, x1 - x0), max(1, y1 - y0)
        cyc = max(0.05, float(anim_def.get("cycleSec", 1.2)))
        t_anim = (local_t % cyc) if anim_def.get("loop", True) else min(local_t, cyc)
        scale_mul = float(anim_def.get("portraitStripScaleMul", 0.85)) if is_portrait_strip else 1.0

        # Render into a window-local float32 RGBA layer so additive & alpha sprites composite crisply!
        win_rgb = np.zeros((bh, bw, 3), dtype=np.float32)
        win_a = np.zeros((bh, bw), dtype=np.float32)

        ordered_sprites = sorted(sprites, key=lambda sp: float(sp.get("zOrder", 0)))
        for sp in ordered_sprites:
            sname = sp.get("sheet")
            fr_list = sp.get("frames") or ([sp["frame"]] if "frame" in sp else [])
            if not sname or not fr_list:
                continue
            fr_hz = float(sp.get("frameRateHz", 0.0))
            if len(fr_list) > 1 and fr_hz > 0.0:
                fidx = int(t_anim * fr_hz) % len(fr_list)
            else:
                fidx = 0
            fname = fr_list[fidx]
            if (sname, fname) not in self.frames:
                continue
            ease = sp.get("ease") or sp.get("easing")
            nx, _ = eval_keyframes(sp.get("x", [[0.0, 0.5]]), t_anim, 0.5, ease=ease)
            ny, _ = eval_keyframes(sp.get("y", [[0.0, 0.5]]), t_anim, 0.5, ease=ease)
            sc_v, _ = eval_keyframes(sp.get("scale", [[0.0, 0.6]]), t_anim, 0.6, ease=ease)
            rot_v, _ = eval_keyframes(sp.get("rotateDeg", [[0.0, 0.0]]), t_anim, 0.0, ease=ease)
            al_v, _ = eval_keyframes(sp.get("alpha", [[0.0, 0.85]]), t_anim, 0.85, ease=ease)
            if al_v <= 0.01 or sc_v <= 0.01:
                continue
            base_im = self.frames[(sname, fname)]
            tint = sp.get("tint")
            if tint is not None:
                base_im = tint_fx_rgba(base_im, rgb_of(tint))
            ar = base_im.width / max(1.0, float(base_im.height))
            smode = sp.get("sizeMode", "window_height")
            eff_sc = max(0.02, sc_v * scale_mul)
            if smode == "window_width":
                tw = max(2, int(round(bw * eff_sc)))
                th = max(2, int(round(tw / ar)))
            elif smode == "window_min":
                m = min(bw, bh) * eff_sc
                if ar >= 1.0:
                    tw = max(2, int(round(m))); th = max(2, int(round(m / ar)))
                else:
                    th = max(2, int(round(m))); tw = max(2, int(round(m * ar)))
            else:  # window_height
                th = max(2, int(round(bh * eff_sc)))
                tw = max(2, int(round(th * ar)))
            im = base_im.resize((tw, th), Image.Resampling.LANCZOS)
            if abs(rot_v) > 0.25:
                im = im.rotate(-rot_v, resample=Image.Resampling.BICUBIC, expand=True)
            arr = np.asarray(im, dtype=np.float32)
            ph, pw = arr.shape[:2]
            cx = nx * bw
            cy = ny * bh
            px0 = int(round(cx - pw * 0.5))
            py0 = int(round(cy - ph * 0.5))
            sx0, sy0 = max(0, -px0), max(0, -py0)
            dx0, dy0 = max(0, px0), max(0, py0)
            cw = min(pw - sx0, bw - dx0)
            ch = min(ph - sy0, bh - dy0)
            if cw <= 0 or ch <= 0:
                continue
            sub = arr[sy0:sy0 + ch, sx0:sx0 + cw]
            sa = np.clip((sub[..., 3] / 255.0) * al_v, 0.0, 1.0)
            if sp.get("blend", "alpha") == "additive":
                win_rgb[dy0:dy0 + ch, dx0:dx0 + cw] += sub[..., :3] * sa[..., None]
                win_a[dy0:dy0 + ch, dx0:dx0 + cw] = np.clip(win_a[dy0:dy0 + ch, dx0:dx0 + cw] + sa * 0.85, 0.0, 1.0)
            else:
                # Standard Porter-Duff over on premultiplied-style window buffer
                dst_r = win_rgb[dy0:dy0 + ch, dx0:dx0 + cw]
                dst_a = win_a[dy0:dy0 + ch, dx0:dx0 + cw]
                out_a = sa + dst_a * (1.0 - sa)
                win_rgb[dy0:dy0 + ch, dx0:dx0 + cw] = sub[..., :3] * sa[..., None] + dst_r * (1.0 - sa[..., None])
                win_a[dy0:dy0 + ch, dx0:dx0 + cw] = out_a

        # Apply rounded-rect window clip mask strictly matching draw_led_window!
        mask_im = Image.new("L", (bw, bh), 0)
        ImageDraw.Draw(mask_im).rounded_rectangle([2, 2, bw - 3, bh - 3], radius=max(2, radius - 1), fill=255)
        mask_f = np.asarray(mask_im, dtype=np.float32) / 255.0

        # Composite onto canvas_rgba cleanly (support both alpha + additive glow inside clipped glass)
        base_crop = np.asarray(canvas_rgba.crop((x0, y0, x1, y1)), dtype=np.float32)
        eff_a = np.clip(win_a * mask_f, 0.0, 1.0)[..., None]
        # Un-premultiply safe blend: add win_rgb (already premultiplied by sa) over dimmed base_crop
        out_rgb = np.clip(base_crop[..., :3] * (1.0 - eff_a * 0.72) + win_rgb * mask_f[..., None], 0.0, 255.0)
        out_rgba = np.concatenate([out_rgb, base_crop[..., 3:4]], axis=-1)
        canvas_rgba.paste(Image.fromarray(out_rgba.astype(np.uint8), "RGBA"), (x0, y0))

        # Optional center text contrast protection scrim (#030610 soft band over central 62% of window)
        tb = anim_def.get("textBehavior") or {}
        scrim_a = float(tb.get("darkenCenterScrimAlpha", 0.0))
        if scrim_a > 0.01:
            xx = np.linspace(-1.0, 1.0, bw, dtype=np.float32)[None, :]
            yy = np.linspace(-1.0, 1.0, bh, dtype=np.float32)[:, None]
            band = np.exp(-((xx / 0.68) ** 4) - ((yy / 0.88) ** 4)) * scrim_a * mask_f
            sc_arr = np.zeros((bh, bw, 4), dtype=np.uint8)
            sc_arr[..., 0] = 3; sc_arr[..., 1] = 6; sc_arr[..., 2] = 15
            sc_arr[..., 3] = np.clip(band * 255.0, 0, 255).astype(np.uint8)
            canvas_rgba.alpha_composite(Image.fromarray(sc_arr, "RGBA"), (x0, y0))

    def draw_jewel_strip(self, hud_rgba: Image.Image, kw: int, kh: int, bulbs_y: float, pat: str, t: float, progress_count: int = 3):
        """Render all 7 canonical jewelPatterns verbatim from show_overlap_policy.json using ui.json panelJewelsNorm."""
        xs = list((self.panel_jewels_norm or {}).get("xsNorm") or [0.325, 0.395, 0.465, 0.535, 0.605, 0.675])
        bulbs_y = float((self.panel_jewels_norm or {}).get("yNorm", bulbs_y))
        pat = str(pat or "chase").lower()
        for j_idx, xf in enumerate(xs):
            cx, cy = kw * xf, kh * bulbs_y
            if pat == "off":
                im = self.jewels[0]
            elif pat == "steady_progress":
                im = self.jewels[((j_idx % 5) + 1) if j_idx < progress_count else 0]
            elif pat == "chase_fast":
                phase = int(t * 9.0)
                im = self.jewels[((j_idx + phase) % 5) + 1]
            elif pat == "chase":
                phase = int(t * 4.5)
                im = self.jewels[((j_idx + phase) % 5) + 1]
            elif pat == "burst":
                u = (t * 2.0) % 1.0
                cyc_n = int(t * 2.0)
                dist = 0 if j_idx in (2, 3) else (1 if j_idx in (1, 4) else 2)
                u0, u1 = (0.00, 0.55) if dist == 0 else ((0.16, 0.72) if dist == 1 else (0.32, 0.88))
                im = self.jewels[((cyc_n + dist) % 5) + 1] if (u0 <= u <= u1) else self.jewels[0]
            elif pat == "strobe":
                step = int(t * 2.2)
                im = self.jewels[((step % 5) + 1)] if ((j_idx + step) % 2 == 0) else self.jewels[0]
            elif pat == "fade":
                env = 0.5 - 0.5 * math.cos(2.0 * math.pi * 1.0 * t)
                op = 0.15 + 0.85 * env
                lit = self.jewels[(j_idx % 5) + 1]
                im = Image.blend(self.jewels[0], lit, op)
            else:
                phase = int(t * 4.5)
                im = self.jewels[((j_idx + phase) % 5) + 1]
            hud_rgba.alpha_composite(im, (int(round(cx - im.width * 0.5)), int(round(cy - im.height * 0.5))))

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
                gi_val, c = eval_keyframes(tr["gi"], t, gi_base, ease=tr.get("ease") or tr.get("easing"))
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
                    br, col = eval_keyframes(tr["keys"], t, 0.0, ease=tr.get("ease") or tr.get("easing"))
                    for lp in targets:
                        c_use = col if col is not None else rgb_of(lp["color"])
                        prev = lamp_states.get(lp["id"], (0.0, c_use))
                        if br >= prev[0]:
                            lamp_states[lp["id"]] = (br, c_use)
                else:
                    order = tr.get("order", "clockwise")
                    ordered = targets if order == "simultaneous" else self.sort_elements(targets, order, tr.get("origin"))
                    t0 = float(tr.get("t", 0.0))
                    step = 0.0 if order == "simultaneous" else float(tr.get("step", 0.05))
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
                t_ease = tr.get("ease") or tr.get("easing")
                if "angle" in tr:
                    ang, _ = eval_keyframes(tr["angle"], t, 0.0, ease=t_ease)
                    toy_angles[tr["toy"]] = ang
                if "rpm" in tr:
                    rpm, _ = eval_keyframes(tr["rpm"], t, 6.0, ease=t_ease)
                    toy_rpms[tr["toy"]] = rpm

            # 7. CAMERA SHAKE (WCAG-safe single_recoil_kick or low-freq compat)
            elif "shake" in tr:
                sh = tr["shake"]
                t0 = float(sh.get("t", 0.0))
                dur = float(sh.get("seconds", 0.20))
                if t0 <= t <= t0 + dur:
                    dt = t - t0
                    u = dt / max(1e-6, dur)
                    raw_amp = float(sh.get("units", sh.get("amp", 2.4)))
                    wf = sh.get("waveform", "single_recoil_kick")
                    if wf == "single_recoil_kick":
                        atk = min(0.035, dur * 0.25)
                        env = (dt / max(1e-6, atk)) if dt < atk else max(0.0, 1.0 - (dt - atk) / max(1e-6, dur - atk)) ** 2.2
                        shake_dx += raw_amp * env
                        shake_dy += raw_amp * 0.42 * env
                    else:
                        amp = raw_amp * math.exp(-6.5 * dt)
                        freq = float(sh.get("freqHz", sh.get("freq", 2.0)))
                        shake_dx += amp * math.sin(2.0 * math.pi * freq * dt)
                        shake_dy += amp * 0.42 * math.sin(2.0 * math.pi * freq * dt)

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
            # Physical surface-weighted GI tint: deep obsidian/basalt absorbs colored light
            # (zero milky haze on dark rock), while brass, chrome, coral, lava, and candy glow!
            pf_lum = (0.299 * pf[..., 0:1] + 0.587 * pf[..., 1:2] + 0.114 * pf[..., 2:3]) / 255.0
            surf_w = np.clip((pf_lum - 0.028) / 0.24, 0.03, 1.0)
            wash = np.array([tr, tg, tb], dtype=np.float32) * (0.26 * max(0.30, gi))
            pf += wash * self.gi_mask * surf_w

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
                rot_flag = lay.get("rotatesWithRpm")
                should_spin = (rot_flag is True) or (
                    rot_flag is None
                    and lname not in ("base", "tonearm", "canopy", "jaw")
                    and ("pivot" in lay or lname in ("gear", "turntable", "platter", "throat"))
                    and ("rpm" in str(toy).lower() or lname in ("gear", "turntable", "platter", "throat"))
                )
                if should_spin:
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
                rad_px = max(16, int(round(lp["size"] * 1.32 * self.S)))
                glow = self.get_glow(rad_px, col, core_hot=0.42, rays=False)
                add_rgb_patch(pf, glow, cx, cy, gain=0.86 * br)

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
                rot_flag = lay.get("rotatesWithRpm")
                should_spin = (rot_flag is True) or (
                    rot_flag is None
                    and "pivot" in lay
                    and "closed" not in p
                    and "open" not in p
                    and lname not in ("base", "tonearm", "canopy", "jaw")
                )
                if "pivot" in lay and tkey not in st["toy_angles"] and should_spin:
                    rpm = st["toy_rpms"].get(toy["id"], toy.get("spinRpmIdle", 6.0))
                    ang = p["angle"] + (rpm * 6.0) * t
                    self.draw_pivoted(pf, lay["sheet"], self.sheets[lay["sheet"]]["frameOrder"][0], [lay["pivot"][0] + p["offset"][0], lay["pivot"][1] + p["offset"][1]], lay.get("pivotNorm", [0.5, 0.5]), ang, scale=p["scale"])
                elif "pivot" in lay:
                    ang = st["toy_angles"].get(tkey, p.get("closed", p["angle"]))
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
                flare = self.get_glow(int(brad * self.S), col, core_hot=0.78, rays=True)
                add_rgb_patch(pf, flare, cx, cy, gain=1.08 * inten)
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
            if self.has_pf_alpha:
                pa = self.pf_alpha[sy0:sy0 + bh, sx0:sx0 + bw]
                frame[dy0:dy0 + bh, dx0:dx0 + bw] = frame[dy0:dy0 + bh, dx0:dx0 + bw] * (1.0 - pa) + pf_clamped[sy0:sy0 + bh, sx0:sx0 + bw] * pa
            else:
                frame[dy0:dy0 + bh, dx0:dx0 + bw] = pf_clamped[sy0:sy0 + bh, sx0:sx0 + bw]

        # Animated LED Status Board on the right (show_overlap_policy.json v2.1: true 3-window full_board_takeover + >=12:1 contrast!)
        hud_rgba = self.hud_panel_res.copy()
        kw, kh = hud_rgba.size
        hd = st["hud"] or {}
        score0 = int(show.get("demoScoreStart", 12450000))
        no_roll = any(k in show["id"] for k in ("attract", "tilt", "drain", "game_over"))
        score1 = int(show.get("demoScoreEnd", score0 if no_roll else score0 + 3000000))
        score_now = int(round(lerp(score0, score1, min(1.0, t / max(0.25, show["seconds"] * 0.72)))))
        score_pop = 1.0 + 0.12 * max(0.0, math.sin(min(1.0, t / 0.35) * math.pi)) if score1 > score0 else 1.0

        def paste_hud(fg, fx, fy):
            hud_rgba.alpha_composite(fg, (int(round(fx - fg.width * 0.5)), int(round(fy - fg.height * 0.5))))

        def paste_hud_clipped(fg: Image.Image, fx: float, fy: float, box: tuple[int, int, int, int], radius: int = 10):
            """Paste HUD text/overlay strictly clipped to the rounded interior glass bay (never over metal frame!)."""
            bx0, by0, bx1, by1 = box[0] + 2, box[1] + 2, box[2] - 2, box[3] - 2
            bw, bh = max(1, bx1 - bx0), max(1, by1 - by0)
            layer = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
            lx = int(round(fx - fg.width * 0.5)) - bx0
            ly = int(round(fy - fg.height * 0.5)) - by0
            dx0, dy0 = max(0, lx), max(0, ly)
            dx1, dy1 = min(bw, lx + fg.width), min(bh, ly + fg.height)
            if dx1 <= dx0 or dy1 <= dy0:
                return
            layer.alpha_composite(fg.crop((dx0 - lx, dy0 - ly, dx1 - lx, dy1 - ly)), (dx0, dy0))
            mask = Image.new("L", (bw, bh), 0)
            ImageDraw.Draw(mask).rounded_rectangle([0, 0, bw - 1, bh - 1], radius=max(2, radius - 2), fill=255)
            arr = np.asarray(layer).copy()
            arr[..., 3] = np.minimum(arr[..., 3], np.asarray(mask))
            hud_rgba.alpha_composite(Image.fromarray(arr, "RGBA"), (bx0, by0))

        # Exact per-skin inner glass window bounds read directly from ui.json (zero divergence from game engine!)
        hp_rx, hp_ry, hp_rw, hp_rh = self.ui_hp["rectPx"]
        def _bay_from_ui(key: str) -> tuple[int, int, int, int]:
            bx, by, bw, bh = self.ui_hp[key]
            return (
                int(round(((bx - hp_rx) / float(hp_rw)) * kw)),
                int(round(((by - hp_ry) / float(hp_rh)) * kh)),
                int(round(((bx + bw - hp_rx) / float(hp_rw)) * kw)),
                int(round(((by + bh - hp_ry) / float(hp_rh)) * kh)),
            )

        w1_box = _bay_from_ui("scoreBayPx")
        w2_box = _bay_from_ui("statusBayPx")
        w3_hi_box = _bay_from_ui("modeBayPx")
        w3_lo_box = _bay_from_ui("missionBayPx")
        w3_box = (min(w3_hi_box[0], w3_lo_box[0]), min(w3_hi_box[1], w3_lo_box[1]),
                  max(w3_hi_box[2], w3_lo_box[2]), max(w3_hi_box[3], w3_lo_box[3]))
        bay_rad = max(6, int(round(float(self.ui_hp.get("bayCornerRadiusPx", 10)) * (kw / float(hp_rw)))))
        has_divider = (self.table_id == "abyss_carnival")
        w3_hi_y = ((w3_hi_box[1] + w3_hi_box[3]) * 0.5) / float(kh)
        w3_lo_y = ((w3_lo_box[1] + w3_lo_box[3]) * 0.5) / float(kh)
        bulbs_y = float(self.panel_jewels_norm["yNorm"]) if self.panel_jewels_norm else None

        hd_t0 = float(hd.get("t", 0.0))
        hd_dur = max(0.2, float(hd.get("seconds", show["seconds"])))
        trans = hd.get("transition", "fade")
        bmode = hd.get("boardMode", "message_bay")
        # v2.4 postTakeoverBehavior: shows <= 2.4 s hold full takeover to end; shows > 2.4 s hold 2.4 s then return
        # directly to calm baseline live telemetry (NEVER re-drawing ended takeover text small in Window 3!).
        takeover_hold = min(2.4, hd_dur) if bmode == "full_board_takeover" else 0.0
        is_takeover = (bmode == "full_board_takeover") and bool(hd) and (hd_t0 <= t <= hd_t0 + takeover_hold)
        takeover_ended = (bmode == "full_board_takeover") and bool(hd) and (t > hd_t0 + takeover_hold)
        accent_rgb = rgb_of(hd.get("tubePulseColor", "gold" if is_takeover else "cyan"))
        pulse_hz = float(hd.get("tubePulseHz", 2.0))
        enter_frac = min(1.0, (t - hd_t0) / 0.22) if t >= hd_t0 else 0.0
        if trans == "zoom_slam":
            led_sc = 0.68 + 0.38 * apply_ease(enter_frac, "easeOutBack") if enter_frac < 1.0 else (1.0 + 0.03 * math.sin(2.0 * math.pi * 2.0 * t))
            led_dx = 0.0
        elif trans == "wipe_left":
            led_sc = 1.0
            led_dx = (1.0 - apply_ease(enter_frac, "easeOutCubic")) * (kw * 0.18)
        elif trans == "iris_burst":
            led_sc = 0.76 + 0.24 * apply_ease(enter_frac, "easeOutCubic")
            led_dx = 0.0
        else:
            led_sc = 1.0
            led_dx = 0.0

        # Never invent internal show IDs when a show has no message track (6:25 PM rule):
        # shows without a message/hud track hold live telemetry untouched!
        title_line = fmt_live(hd.get("title", "")) if hd else ""
        sub_line = fmt_live(hd.get("subtitle", "")) if hd else ""
        ball_line = fmt_live(hd.get("ballText", "BALL 2  3X"))

        anim_def = self.get_board_anim_def(hd.get("boardAnim")) if hd else None
        anim_local_t = max(0.0, t - hd_t0)
        tb_anim = (anim_def.get("textBehavior") or {}) if anim_def else {}
        text_ready = anim_local_t >= float(tb_anim.get("textStartSec", 0.0))

        if is_takeover:
            # === TRUE 3-WINDOW FULL-BOARD TAKEOVER (show_overlap_policy.json v2.7) ===
            draw_led_window(hud_rgba, w1_box, accent_rgb, t, pulse_hz=pulse_hz, active_rim=True, radius=10)
            draw_led_window(hud_rgba, w2_box, accent_rgb, t, pulse_hz=pulse_hz, active_rim=True, radius=8)
            if has_divider:
                draw_led_window(hud_rgba, w3_hi_box, accent_rgb, t, pulse_hz=pulse_hz, active_rim=True, radius=6)
                draw_led_window(hud_rgba, w3_lo_box, accent_rgb, t, pulse_hz=pulse_hz, active_rim=True, radius=6)
            else:
                draw_led_window(hud_rgba, w3_box, accent_rgb, t, pulse_hz=pulse_hz, active_rim=True, radius=10)

            # Executable 120 Hz boardAnimation supersedes simple boardFx!
            if anim_def and anim_def.get("sprites"):
                wt = (anim_def.get("target") or {}).get("widePanel", "window1")
                if wt in ("window1", "all_windows"):
                    self.render_board_animation(hud_rgba, w1_box, anim_def, anim_local_t, radius=10, is_portrait_strip=False)
                if wt in ("window2", "all_windows"):
                    self.render_board_animation(hud_rgba, w2_box, anim_def, anim_local_t, radius=8, is_portrait_strip=False)
                if wt in ("window3", "all_windows"):
                    self.render_board_animation(hud_rgba, w3_box, anim_def, anim_local_t, radius=10, is_portrait_strip=False)
            else:
                bfx_name = hd.get("boardFx")
                if bfx_name and ("flashers_and_fx", bfx_name) in self.frames:
                    bfx_im = tint_fx_rgba(self.frames[("flashers_and_fx", bfx_name)], accent_rgb)
                    bsz = int((w1_box[2] - w1_box[0]) * 0.62)
                    bfx_r = bfx_im.resize((bsz, bsz), Image.Resampling.LANCZOS).rotate(-(t * 50.0), resample=Image.Resampling.BICUBIC, expand=True)
                    arr_b = np.asarray(bfx_r).copy()
                    arr_b[..., 3] = np.clip(arr_b[..., 3].astype(np.float32) * 0.24, 0, 255).astype(np.uint8)
                    paste_hud(Image.fromarray(arr_b, "RGBA"), kw * 0.50, (w1_box[1] + w1_box[3]) * 0.5)

            # WINDOW 1 (TOP LARGE BAY): GIANT HERO CALLOUT TITLE clipped strictly inside glass!
            w1_w = (w1_box[2] - w1_box[0]) - 18
            w1_h = (w1_box[3] - w1_box[1]) - 12
            w1_cy = (w1_box[1] + w1_box[3]) * 0.5
            hero_lines = wrap_takeover_title(title_line)
            if text_ready:
                if len(hero_lines) == 1:
                    th_big = max(32, int(w1_h * 0.72 * min(1.08, led_sc)))
                    paste_hud_clipped(render_text_sprite(self.fonts, "arcade_cyan", hero_lines[0], th_big, int(w1_w * 0.94), tint_rgb=(255, 253, 245), glow_rgba=(*accent_rgb, 215), stroke_px=2), kw * 0.50 + led_dx, w1_cy, w1_box, bay_rad)
                else:
                    th_big = max(24, int(w1_h * 0.45 * min(1.06, led_sc)))
                    gap_y = int(w1_h * 0.24)
                    paste_hud_clipped(render_text_sprite(self.fonts, "arcade_cyan", hero_lines[0], th_big, int(w1_w * 0.94), tint_rgb=(255, 253, 245), glow_rgba=(*accent_rgb, 200), stroke_px=2), kw * 0.50 + led_dx, w1_cy - gap_y, w1_box, bay_rad)
                    paste_hud_clipped(render_text_sprite(self.fonts, "arcade_cyan", hero_lines[1], th_big, int(w1_w * 0.94), tint_rgb=(255, 253, 245), glow_rgba=(*accent_rgb, 220), stroke_px=2), kw * 0.50 + led_dx, w1_cy + gap_y, w1_box, bay_rad)

            # WINDOW 2 (MIDDLE NEON BAY): BIG KINETIC PAYOFF / AWARD LINE clipped strictly inside glass!
            w2_w = (w2_box[2] - w2_box[0]) - 18
            w2_h = (w2_box[3] - w2_box[1]) - 10
            w2_cy = (w2_box[1] + w2_box[3]) * 0.5
            mid_text = sub_line if sub_line else ball_line
            th_mid = max(20, int(w2_h * 0.66 * min(1.06, led_sc)))
            if text_ready:
                paste_hud_clipped(render_text_sprite(self.fonts, "arcade_cyan", mid_text, th_mid, int(w2_w * 0.94), tint_rgb=(255, 244, 166), glow_rgba=(255, 188, 36, 195), stroke_px=2), kw * 0.50 + led_dx, w2_cy, w2_box, max(6, bay_rad - 2))

            # WINDOW 3 (BOTTOM TALL BAY): LIVE ROLLING SCORE + TELEMETRY TICKER (per-table BALL accent color!)
            w3_w = (w3_box[2] - w3_box[0]) - 18
            paste_hud_clipped(render_text_sprite(self.fonts, "score_gold", f"{score_now:,}", max(22, int(kh * 0.044 * score_pop)), int(w3_w * 0.94), glow_rgba=(255, 200, 45, 160), stroke_px=2), kw * 0.50, kh * w3_hi_y, w3_hi_box if has_divider else w3_box, bay_rad)
            paste_hud_clipped(render_text_sprite(self.fonts, "arcade_cyan", ball_line, max(15, int(kh * 0.028)), int(w3_w * 0.90), tint_rgb=self.ball_rgb, glow_rgba=(*self.ball_rgb, 145), stroke_px=2), kw * 0.50, kh * w3_lo_y, w3_lo_box if has_divider else w3_box, bay_rad)
        else:
            # === NORMAL / MID-TIER MESSAGE BAY (Obsidian scanline glass in all 3 windows + per-table BALL color!) ===
            draw_led_window(hud_rgba, w1_box, accent_rgb, t, pulse_hz=pulse_hz, active_rim=False, radius=bay_rad)
            draw_led_window(hud_rgba, w2_box, accent_rgb, t, pulse_hz=pulse_hz, active_rim=False, radius=max(6, bay_rad - 2))
            if has_divider:
                draw_led_window(hud_rgba, w3_hi_box, accent_rgb, t, pulse_hz=pulse_hz, active_rim=bool(hd) and not takeover_ended, radius=6)
                draw_led_window(hud_rgba, w3_lo_box, accent_rgb, t, pulse_hz=pulse_hz, active_rim=bool(hd) and not takeover_ended, radius=6)
            else:
                draw_led_window(hud_rgba, w3_box, accent_rgb, t, pulse_hz=pulse_hz, active_rim=bool(hd) and not takeover_ended, radius=bay_rad)

            # On mid-tier strip_banner / message_bay shows, render boardAnim cleanly inside Window 3!
            if (not takeover_ended) and anim_def and anim_def.get("sprites"):
                if has_divider:
                    self.render_board_animation(hud_rgba, w3_hi_box, anim_def, anim_local_t, radius=6, is_portrait_strip=False)
                    self.render_board_animation(hud_rgba, w3_lo_box, anim_def, anim_local_t, radius=6, is_portrait_strip=False)
                else:
                    self.render_board_animation(hud_rgba, w3_box, anim_def, anim_local_t, radius=bay_rad, is_portrait_strip=False)
            elif (not takeover_ended) and hd.get("boardFx") and ("flashers_and_fx", hd["boardFx"]) in self.frames:
                bfx_im = tint_fx_rgba(self.frames[("flashers_and_fx", hd["boardFx"])], accent_rgb)
                bsz = int((w3_box[2] - w3_box[0]) * 0.56)
                bfx_r = bfx_im.resize((bsz, bsz), Image.Resampling.LANCZOS).rotate(-(t * 50.0), resample=Image.Resampling.BICUBIC, expand=True)
                arr_b = np.asarray(bfx_r).copy()
                arr_b[..., 3] = np.clip(arr_b[..., 3].astype(np.float32) * 0.22, 0, 255).astype(np.uint8)
                paste_hud(Image.fromarray(arr_b, "RGBA"), kw * 0.50, (w3_box[1] + w3_box[3]) * 0.5)

            w1_w = (w1_box[2] - w1_box[0]) - 16
            w1_cy = (w1_box[1] + w1_box[3]) * 0.5
            paste_hud_clipped(render_text_sprite(self.fonts, "arcade_cyan", "SCORE", max(11, int(kh * 0.019)), int(w1_w * 0.72), tint_rgb=(255, 240, 148), stroke_px=1), kw * 0.50, w1_cy - int(kh * 0.024), w1_box, bay_rad)
            paste_hud_clipped(render_text_sprite(self.fonts, "score_gold", f"{score_now:,}", max(20, int(kh * 0.044 * score_pop)), int(w1_w * 0.94), glow_rgba=(255, 196, 45, 155), stroke_px=2), kw * 0.50, w1_cy + int(kh * 0.014), w1_box, bay_rad)

            w2_w = (w2_box[2] - w2_box[0]) - 16
            w2_cy = (w2_box[1] + w2_box[3]) * 0.5
            paste_hud_clipped(render_text_sprite(self.fonts, "arcade_cyan", ball_line, max(14, int(kh * 0.027)), int(w2_w * 0.90), tint_rgb=self.ball_rgb, glow_rgba=(*self.ball_rgb, 145), stroke_px=2), kw * 0.50, w2_cy, w2_box, max(6, bay_rad - 2))

            w3_w = (w3_box[2] - w3_box[0]) - 16
            th1 = max(15, int(kh * 0.030 * led_sc))
            th2 = max(13, int(kh * 0.026 * led_sc))
            # v2.4 postTakeoverBehavior + v2.10 widePanelWindow3LineRule + ledTextSizing.cabinet.window3 (0.030 / 0.026)
            if (not takeover_ended) and text_ready:
                if title_line:
                    paste_hud_clipped(render_text_sprite(self.fonts, "arcade_cyan", title_line, th1, int(w3_w * 0.94), tint_rgb=(255, 253, 245), glow_rgba=(*accent_rgb, 200), stroke_px=2), kw * 0.50 + led_dx, kh * w3_hi_y, w3_hi_box if has_divider else w3_box, bay_rad)
                if sub_line:
                    paste_hud_clipped(render_text_sprite(self.fonts, "arcade_cyan", sub_line, th2, int(w3_w * 0.94), tint_rgb=(255, 244, 166), glow_rgba=(255, 188, 36, 175), stroke_px=2), kw * 0.50 + led_dx, kh * w3_lo_y, w3_lo_box if has_divider else w3_box, bay_rad)

        # Chasing animated jewel strip ONLY on panels that have painted indicator bulbs (canonical v2.7 jewelPatterns)!
        if bulbs_y is not None:
            pat = hd.get("jewelPattern", "chase")
            self.draw_jewel_strip(hud_rgba, kw, kh, bulbs_y, pat, t)

        # Crisp desktop keyboard legend plate read directly from ui.json `hudPanel.keyLegend` (exact painted recess!)
        kl = (self.ui_hp or {}).get("keyLegend") or {}
        hp_r = (self.ui_hp or {}).get("rectPx") or [0, 0, kw, kh]
        hp_x0, hp_y0, hp_w0, hp_h0 = float(hp_r[0]), float(hp_r[1]), max(1.0, float(hp_r[2])), max(1.0, float(hp_r[3]))
        if kl.get("plateAsset") and kl.get("plateRectPx"):
            pl_path = IFACE_EXPORT.parent / kl["plateAsset"]
            if pl_path.exists():
                px0, py0, pw0, ph0 = kl["plateRectPx"]
                pl_x = int(round(((px0 - hp_x0) / hp_w0) * kw))
                pl_y = int(round(((py0 - hp_y0) / hp_h0) * kh))
                pl_w = max(8, int(round((pw0 / hp_w0) * kw)))
                pl_h = max(8, int(round((ph0 / hp_h0) * kh)))
                pl_im = Image.open(pl_path).convert("RGBA").resize((pl_w, pl_h), Image.Resampling.LANCZOS)
                hud_rgba.alpha_composite(pl_im, (pl_x, pl_y))
        kl_lines = kl.get("lines") or []
        for ki, item in enumerate(kl_lines):
            if isinstance(item, dict):
                kline = str(item.get("text", ""))
                cx_k = (((float(item["centerPx"][0]) - hp_x0) / hp_w0) * kw) if "centerPx" in item else (kw * 0.50)
                ky = (((float(item["centerPx"][1]) - hp_y0) / hp_h0) * kh) if "centerPx" in item else (kh * (0.833 + ki * 0.031))
                kl_h_px = max(10, int(round((float(item.get("fontSizePx", hp_h0 * 0.018)) / hp_h0) * kh)))
                kl_max_w = int(round((float(item.get("maxWidthPx", hp_w0 * 0.56)) / hp_w0) * kw))
                kl_col = tuple(item.get("colorRgb") or ((255, 224, 100) if self.table_id == "molten_sugar_kingdom" else (125, 245, 255)))
            else:
                kline = str(item)
                cx_k, ky = kw * 0.50, kh * (0.833 + ki * 0.031)
                kl_h_px, kl_max_w = max(10, int(kh * 0.020)), int(kw * 0.54)
                kl_col = (255, 224, 100) if self.table_id == "molten_sugar_kingdom" else (125, 245, 255)
            paste_hud(render_text_sprite(self.fonts, "arcade_cyan", kline, kl_h_px, kl_max_w, tint_rgb=kl_col), cx_k, ky)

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

    def render_iphone_strip_clip(self, show: dict, out_root: Path, clip_name: str = "iphone_strip_takeover", fps: int = 30):
        """Render a 30 fps portrait iPhone 16 Pro clip (603 x 1311 = 0.5x of 1206 x 2622) showing the LED Status Strip
        in a real big moment: live score -> vertical_flip/zoom_slam strip takeover -> live score return!"""
        ui_doc = json.loads((TABLES_ROOT.parent / "interface" / "ui.json").read_text(encoding="utf-8"))
        spec = ui_doc["layouts"]["iphone_16_pro"]
        scale = 0.5  # 603 x 1311 crisp portrait phone resolution
        CW_p, CH_p = int(round(spec["canvasPx"][0] * scale)), int(round(spec["canvasPx"][1] * scale))
        px, py, pw, ph = [int(round(v * scale)) for v in spec["playfieldRectPx"]]
        sx, sy, sw, sh = [int(round(v * scale)) for v in spec["hudStrip"]["rectPx"]]
        skin_dir = IFACE_EXPORT / self.table_id
        hud_strip_base = Image.open(skin_dir / "hud_strip.png").convert("RGBA").resize((sw, sh), Image.Resampling.LANCZOS)
        pause_d = max(16, int(round(sh * 0.64)))
        pause_im = Image.open(skin_dir / "ctrl_pause_normal.png").convert("RGBA").resize((pause_d, pause_d), Image.Resampling.LANCZOS)
        sur_p = self.export_dir / "surround_iphone.png"
        base_canvas = center_crop_resize(Image.open(sur_p).convert("RGB"), CW_p, CH_p).convert("RGBA")
        if "hudDeck" in spec:
            dx, dy, dw, dh = [int(round(v * scale)) for v in spec["hudDeck"]["rectPx"]]
            deck_im = Image.open(skin_dir / "hud_deck.png").convert("RGBA").resize((dw, dh), Image.Resampling.LANCZOS)
            base_canvas.alpha_composite(deck_im, (dx, dy))
        ctrl_draws = []
        for cname in ("nudge_left", "nudge_right", "flip_left", "flip_right", "launch"):
            if cname not in (spec.get("controls") or {}):
                continue
            cs = spec["controls"][cname]
            aw, ah = max(8, int(round(cs["artSizePx"][0] * scale))), max(8, int(round(cs["artSizePx"][1] * scale)))
            im = Image.open(skin_dir / f"ctrl_{cname}_normal.png").convert("RGBA").resize((aw, ah), Image.Resampling.LANCZOS)
            if cs.get("angleDeg", 0.0) != 0.0:
                im = im.rotate(-cs["angleDeg"], resample=Image.Resampling.BICUBIC, expand=True)
            ctrl_draws.append((im, int(round(cs["artCenterPx"][0] * scale)), int(round(cs["artCenterPx"][1] * scale))))

        # Exact strip bay boxes read directly from ui.json `hudStrip` (single source of truth matching game 1:1!)
        hs_r = spec["hudStrip"]["rectPx"]
        sc_eff_s = float(spec.get("scaleFactor", 3.0)) * scale
        sb_r = spec["hudStrip"]["scoreBayPx"]
        tb_r = spec["hudStrip"]["statusBayPx"]
        lb = (
            int(round((sb_r[0] - hs_r[0]) * scale)), int(round((sb_r[1] - hs_r[1]) * scale)),
            int(round((sb_r[0] + sb_r[2] - hs_r[0]) * scale)), int(round((sb_r[1] + sb_r[3] - hs_r[1]) * scale)),
        )
        rb = (
            int(round((tb_r[0] - hs_r[0]) * scale)), int(round((tb_r[1] - hs_r[1]) * scale)),
            int(round((tb_r[0] + tb_r[2] - hs_r[0]) * scale)), int(round((tb_r[1] + tb_r[3] - hs_r[1]) * scale)),
        )
        strip_v_inset_total = int(round(4.0 * sc_eff_s))  # frameVerticalInsetPt = 2.0 pt per side (4.0 pt total)
        strip_lb_hpad_total = int(round(9.0 * sc_eff_s))  # leftBayTextHorizontalPaddingPt = 4.5 pt per side
        strip_rb_hpad_total = int(round(6.0 * sc_eff_s))  # rightBayTextHorizontalPaddingPt = 3.0 pt per side
        strip_rad = max(5, int(round(float(spec["hudStrip"].get("bayCornerRadiusPt", 5.0)) * sc_eff_s)))

        # Add 0.45 s pre-roll (normal rolling score) + show duration + 0.55 s post-roll (clean return to live score!)
        pre_s, post_s = 0.45, 0.55
        sh_dur = float(show["seconds"])
        total_dur = pre_s + sh_dur + post_s
        n_frames = max(1, int(round(total_dur * fps)))
        table_out = out_root / self.table_id
        clip_dir = table_out / clip_name
        clip_dir.mkdir(parents=True, exist_ok=True)
        for old in clip_dir.glob("*.jpg"):
            old.unlink()

        demo_vals = {
            "points": "3,000,000", "base": "450,000", "bonus_x": "5", "total": "2,250,000",
            "mult": "3", "ball": "2", "balls": "3", "locks": "2", "count": "4", "left": "2",
            "seconds": "30", "mode": "CORAL RUSH", "best": "48,925,400", "extra_balls": "1",
        }
        demo_vals.update({k: str(v) for k, v in (show.get("demoValues") or {}).items()})
        def fmt_live(s):
            if not s: return ""
            o = str(s)
            for k, v in demo_vals.items(): o = o.replace("{" + k + "}", v)
            return o

        t_start = time.time()
        key_indices = set(np.linspace(0, n_frames - 1, min(12, n_frames)).round().astype(int).tolist())
        story_imgs = []
        score0 = int(show.get("demoScoreStart", 12450000))
        score1 = int(show.get("demoScoreEnd", score0 + 3000000))

        for fi in range(n_frames):
            gt = fi / float(fps)
            st_t = max(0.0, min(sh_dur - 1e-4, gt - pre_s))
            # Render playfield at native desktop size, then crop just the playfield rect and scale cleanly to iPhone rect!
            full_fr = self.render_frame(show, st_t, fi)
            pf_crop = full_fr.crop((self.pf_x, self.pf_y, self.pf_x + self.pf_w, self.pf_y + self.pf_h)).resize((pw, ph), Image.Resampling.LANCZOS).convert("RGBA")
            if self.has_pf_alpha:
                a_mask = Image.fromarray(np.clip(self.pf_alpha[..., 0] * 255.0, 0, 255).astype(np.uint8), "L").resize((pw, ph), Image.Resampling.LANCZOS)
                pf_crop.putalpha(a_mask)
            canvas = base_canvas.copy()
            canvas.alpha_composite(pf_crop, (px, py))
            for cim, ccx, ccy in ctrl_draws:
                canvas.alpha_composite(cim, (ccx - cim.width // 2, ccy - cim.height // 2))

            # Build LIVE animated portrait LED Status Strip (show_overlap_policy.json v2.7!)
            strip = hud_strip_base.copy()
            st = self.evaluate_show(show, st_t)
            hd = st["hud"] or {}
            bmode_s = hd.get("boardMode", "message_bay")
            replaces_strip = bool(hd.get("replacesScoreOnPortraitStrip", bmode_s != "message_bay"))
            default_hold = min(sh_dur, 1.1) if bmode_s == "message_bay" else min(sh_dur, 1.8)
            raw_hold = hd.get("stripHoldSec")
            strip_hold = min(1.8, float(raw_hold if (raw_hold is not None and float(raw_hold) > 0.0) else default_hold))
            in_active = (pre_s <= gt < pre_s + strip_hold) and bool(hd)
            score_u = max(0.0, min(1.0, (gt - pre_s) / max(0.4, sh_dur * 0.85)))
            score_now = int(round(lerp(score0, score1, score_u)))
            accent_rgb = rgb_of(hd.get("tubePulseColor", "gold"))
            lb_cx, lb_cy = (lb[0] + lb[2]) * 0.5, (lb[1] + lb[3]) * 0.5
            rb_cx, rb_cy = (rb[0] + rb[2]) * 0.5, (rb[1] + rb[3]) * 0.5
            lb_w, lb_h = max(8, (lb[2] - lb[0]) - strip_lb_hpad_total), max(8, (lb[3] - lb[1]) - strip_v_inset_total)
            rb_w, rb_h = max(8, (rb[2] - rb[0]) - strip_rb_hpad_total), max(8, (rb[3] - rb[1]) - strip_v_inset_total)

            def paste_strip(fg, fx, fy):
                strip.alpha_composite(fg, (int(round(fx - fg.width * 0.5)), int(round(fy - fg.height * 0.5))))

            if in_active and replaces_strip:
                rel_t = gt - pre_s
                ent = min(1.0, rel_t / 0.20)
                sc_pop = 0.72 + 0.34 * apply_ease(ent, "easeOutBack") if ent < 1.0 else (1.0 + 0.03 * math.sin(2.0 * math.pi * 2.2 * gt))
                draw_led_window(strip, lb, accent_rgb, gt, pulse_hz=2.2, active_rim=True, radius=6)
                draw_led_window(strip, rb, accent_rgb, gt, pulse_hz=2.2, active_rim=True, radius=6)
                # v2.7 boardBackdropFxPolicy: simple boardFx is NEVER drawn on portrait strips;
                # only bespoke boardAnimations with portraitStripEnabled == True render on phone!
                anim_def_s = self.get_board_anim_def(hd.get("boardAnim"))
                if anim_def_s and anim_def_s.get("portraitStripEnabled", False) and anim_def_s.get("sprites"):
                    pt = (anim_def_s.get("target") or {}).get("portraitStrip", "none")
                    if pt in ("left_bay", "both_bays"):
                        self.render_board_animation(strip, lb, anim_def_s, rel_t, radius=6, is_portrait_strip=True)
                    if pt in ("right_bay", "both_bays"):
                        self.render_board_animation(strip, rb, anim_def_s, rel_t, radius=6, is_portrait_strip=True)
                t_txt = fmt_live(hd.get("stripTitle") or hd.get("title") or "")
                s_txt = fmt_live(hd.get("stripSubtitle") or hd.get("subtitle") or "")
                b_txt = fmt_live(hd.get("stripBadge")) if hd.get("stripBadge") else short_strip_badge(s_txt, hd, show["id"])
                is_two_phase = (bmode_s == "full_board_takeover") and (hd.get("stripPhaseMode") != "single_phase_only") and (strip_hold >= 1.5)
                use_phase2 = is_two_phase and (rel_t >= strip_hold * 0.50) and bool(s_txt) and (s_txt.upper() != t_txt.upper()) and (s_txt.upper() != b_txt.upper())
                left_txt = s_txt if use_phase2 else t_txt
                left_tint = (255, 244, 166) if use_phase2 else (255, 253, 245)
                is_hero_takeover = (bmode_s == "full_board_takeover")
                lb_frac = 0.86 if is_hero_takeover else 0.72
                rb_frac = 0.80 if is_hero_takeover else 0.68
                halo_a = 242 if is_hero_takeover else 155
                pop_mul = min(1.20, sc_pop) if is_hero_takeover else 1.00
                paste_strip(render_text_sprite(self.fonts, "arcade_cyan", left_txt, max(16, int(lb_h * lb_frac * pop_mul)), int(lb_w * 0.94), tint_rgb=left_tint, glow_rgba=(*accent_rgb, halo_a), stroke_px=2), lb_cx, lb_cy)
                paste_strip(render_text_sprite(self.fonts, "arcade_cyan", b_txt, max(15, int(rb_h * rb_frac * pop_mul)), int(rb_w * 0.94), tint_rgb=(255, 244, 166), glow_rgba=(255, 190, 40, halo_a), stroke_px=2), rb_cx, rb_cy)
            elif in_active and not replaces_strip:
                # v2.11 message_bay on phones: keep live score_gold untouched in Left Bay,
                # update ONLY narrow Right Bay with ONE SINGLE LINE >= 10 pt of stripBadge!
                draw_led_window(strip, lb, (0, 245, 255), gt, pulse_hz=1.0, active_rim=False, radius=6)
                draw_led_window(strip, rb, accent_rgb, gt, pulse_hz=1.8, active_rim=True, radius=6)
                paste_strip(render_text_sprite(self.fonts, "score_gold", f"{score_now:,}", max(18, int(lb_h * 0.78)), int(lb_w * 0.92), glow_rgba=(255, 200, 50, 150), stroke_px=2), lb_cx, lb_cy)
                b_txt = fmt_live(hd.get("stripBadge")) if hd.get("stripBadge") else short_strip_badge(fmt_live(hd.get("stripTitle") or hd.get("title") or ""), hd, show["id"])
                paste_strip(render_text_sprite(self.fonts, "arcade_cyan", b_txt, max(15, int(rb_h * 0.68)), int(rb_w * 0.94), tint_rgb=(255, 244, 166), glow_rgba=(*accent_rgb, 145), stroke_px=2), rb_cx, rb_cy)
            else:
                draw_led_window(strip, lb, (0, 245, 255), gt, pulse_hz=1.0, active_rim=False, radius=6)
                draw_led_window(strip, rb, (255, 40, 180), gt, pulse_hz=1.0, active_rim=False, radius=6)
                paste_strip(render_text_sprite(self.fonts, "score_gold", f"{score_now:,}", max(18, int(lb_h * 0.78)), int(lb_w * 0.92), glow_rgba=(255, 200, 50, 150), stroke_px=2), lb_cx, lb_cy)
                paste_strip(render_text_sprite(self.fonts, "arcade_cyan", fmt_live(hd.get("ballText", "BALL 2 3X")), max(13, int(rb_h * 0.62)), int(rb_w * 0.90), tint_rgb=(214, 252, 255), glow_rgba=(0, 225, 255, 145), stroke_px=2), rb_cx, rb_cy)
            paste_strip(pause_im, sw * 0.908, sh * 0.55)
            canvas.alpha_composite(strip, (sx, sy))

            out_im = canvas.convert("RGB")
            out_im.save(clip_dir / f"{fi + 1:04d}.jpg", quality=90)
            if fi in key_indices:
                story_imgs.append((gt, out_im.resize((270, 587), Image.Resampling.LANCZOS)))

        cols = 6
        rows = (len(story_imgs) + cols - 1) // cols
        sheet = Image.new("RGB", (cols * 270, rows * 587), (6, 8, 18))
        dr = ImageDraw.Draw(sheet)
        for idx, (ts, th) in enumerate(story_imgs):
            r, c = divmod(idx, cols)
            sheet.paste(th, (c * 270, r * 587))
            dr.rectangle([c * 270 + 4, r * 587 + 4, c * 270 + 76, r * 587 + 24], fill=(0, 0, 0))
            dr.text((c * 270 + 8, r * 587 + 8), f"{ts:4.2f}s", fill=(255, 235, 110))
        sheet.save(clip_dir / "contact_sheet.jpg", quality=88)
        # Register portrait phone clip into motion.json so automated clip builders include it!
        manifest_path = table_out / "motion.json"
        if manifest_path.exists():
            m = json.loads(manifest_path.read_text(encoding="utf-8"))
            clips = [c for c in (m.get("clips") or []) if c.get("id") != clip_name]
            sounds = [{"file": (tr["sound"] if tr["sound"].endswith(".wav") else tr["sound"] + ".wav"), "t": round(float(tr.get("t", 0.0)) + pre_s, 3)} for tr in (show.get("tracks") or []) if "sound" in tr]
            mus_tr = next((tr["music"] for tr in (show.get("tracks") or []) if "music" in tr), show.get("music"))
            clips.append({
                "id": clip_name, "trigger": show.get("trigger") or (show.get("triggers") or [""])[0],
                "frames": n_frames, "fps": fps, "seconds": round(total_dur, 3), "loop": False,
                "resolution": [CW_p, CH_p], "device": "iphone_16_pro",
                "music": (mus_tr + ".wav") if (isinstance(mus_tr, str) and mus_tr not in ("stop", "resume", "fade", "duck") and not mus_tr.endswith(".wav")) else mus_tr,
                "sounds": sounds,
            })
            m["clips"] = clips
            manifest_path.write_text(json.dumps(m, indent=2) + "\n", encoding="utf-8")
        print(f"  Rendered iPhone portrait strip clip {self.table_id}/{clip_name}: {n_frames} frames ({total_dur:.2f}s @ {fps}fps) in {time.time() - t_start:.1f}s")

    def render_iphone_handoff_clip(self, show_a: dict, show_b: dict, out_root: Path, clip_name: str = "iphone_strip_handoff", fps: int = 30):
        """Render a 30 fps phone-strip contact sheet demonstrating v2.7 `messageHandoffRule`
        (e.g. drain -> bonus_tally): outgoing message frozen on opaque #030610D9 glass while
        incoming wipes/slams directly over it with ZERO bare score flicker."""
        ui_doc = json.loads((TABLES_ROOT.parent / "interface" / "ui.json").read_text(encoding="utf-8"))
        t_lays = ui_doc["layouts"] if self.table_id == "abyss_carnival" else ui_doc["tableSkins"][self.table_id]["layouts"]
        spec = t_lays["iphone_16_pro"]
        scale = 0.5
        sx, sy, sw, sh = [int(round(v * scale)) for v in spec["hudStrip"]["rectPx"]]
        skin_dir = IFACE_EXPORT / self.table_id
        hud_strip_base = Image.open(skin_dir / "hud_strip.png").convert("RGBA").resize((sw, sh), Image.Resampling.LANCZOS)
        pc = spec["controls"]["pause"]
        pause_d = max(16, int(round(pc["artSizePx"][0] * scale)))
        pause_im = Image.open(skin_dir / "ctrl_pause_normal.png").convert("RGBA").resize((pause_d, pause_d), Image.Resampling.LANCZOS)
        pcx = pc["artCenterPx"][0] * scale - sx
        pcy = pc["artCenterPx"][1] * scale - sy

        hs_r = spec["hudStrip"]["rectPx"]
        sc_eff_h = float(spec.get("scaleFactor", 3.0)) * scale
        sb_r = spec["hudStrip"]["scoreBayPx"]
        tb_r = spec["hudStrip"]["statusBayPx"]
        lb = (
            int(round((sb_r[0] - hs_r[0]) * scale)), int(round((sb_r[1] - hs_r[1]) * scale)),
            int(round((sb_r[0] + sb_r[2] - hs_r[0]) * scale)), int(round((sb_r[1] + sb_r[3] - hs_r[1]) * scale)),
        )
        rb = (
            int(round((tb_r[0] - hs_r[0]) * scale)), int(round((tb_r[1] - hs_r[1]) * scale)),
            int(round((tb_r[0] + tb_r[2] - hs_r[0]) * scale)), int(round((tb_r[1] + tb_r[3] - hs_r[1]) * scale)),
        )

        lb_cx, lb_cy = (lb[0] + lb[2]) * 0.5, (lb[1] + lb[3]) * 0.5
        rb_cx, rb_cy = (rb[0] + rb[2]) * 0.5, (rb[1] + rb[3]) * 0.5
        lb_w, lb_h = max(8, (lb[2] - lb[0]) - int(round(9.0 * sc_eff_h))), max(8, (lb[3] - lb[1]) - int(round(4.0 * sc_eff_h)))
        rb_w, rb_h = max(8, (rb[2] - rb[0]) - int(round(6.0 * sc_eff_h))), max(8, (rb[3] - rb[1]) - int(round(4.0 * sc_eff_h)))

        def render_msg_strip(show_d, rel_t):
            st = self.evaluate_show(show_d, min(float(show_d["seconds"]) - 1e-4, max(0.0, rel_t)))
            hd = st["hud"] or {}
            demo_vals = {"points": "1,250,000", "base": "450,000", "bonus_x": "6", "total": "2,700,000", "mult": "3", "ball": "2", "balls": "3", "left": "2", "seconds": "25"}
            demo_vals.update({k: str(v) for k, v in (show_d.get("demoValues") or {}).items()})
            def fmt(s):
                o = str(s or "")
                for k, v in demo_vals.items(): o = o.replace("{" + k + "}", v)
                return o
            accent = rgb_of(hd.get("tubePulseColor", "gold"))
            im = hud_strip_base.copy()
            draw_led_window(im, lb, accent, rel_t, pulse_hz=2.0, active_rim=True, radius=6)
            draw_led_window(im, rb, accent, rel_t, pulse_hz=2.0, active_rim=True, radius=6)
            anim_def = self.get_board_anim_def(hd.get("boardAnim"))
            if anim_def and anim_def.get("portraitStripEnabled", False) and anim_def.get("sprites"):
                pt = (anim_def.get("target") or {}).get("portraitStrip", "none")
                if pt in ("left_bay", "both_bays"):
                    self.render_board_animation(im, lb, anim_def, rel_t, radius=6, is_portrait_strip=True)
                if pt in ("right_bay", "both_bays"):
                    self.render_board_animation(im, rb, anim_def, rel_t, radius=6, is_portrait_strip=True)
            t_txt = fmt(hd.get("stripTitle") or hd.get("title") or "")
            b_txt = fmt(hd.get("stripBadge")) if hd.get("stripBadge") else short_strip_badge(fmt(hd.get("subtitle") or ""), hd, show_d["id"])
            im_t = render_text_sprite(self.fonts, "arcade_cyan", t_txt, max(16, int(lb_h * 0.78)), int(lb_w * 0.94), tint_rgb=(255, 253, 245), glow_rgba=(*accent, 215), stroke_px=2)
            im_b = render_text_sprite(self.fonts, "arcade_cyan", b_txt, max(15, int(rb_h * 0.74)), int(rb_w * 0.94), tint_rgb=(255, 244, 166), glow_rgba=(255, 190, 40, 190), stroke_px=2)
            im.alpha_composite(im_t, (int(round(lb_cx - im_t.width * 0.5)), int(round(lb_cy - im_t.height * 0.5))))
            im.alpha_composite(im_b, (int(round(rb_cx - im_b.width * 0.5)), int(round(rb_cy - im_b.height * 0.5))))
            im.alpha_composite(pause_im, (int(round(pcx - pause_im.width * 0.5)), int(round(pcy - pause_im.height * 0.5))))
            return im, hd

        # 0.20 s of outgoing show_a, then immediate v2.7 zero-flicker handoff into show_b (0.50 s)
        pre_a = 0.20
        post_b = 0.50
        n_frames = int(round((pre_a + post_b) * fps))
        table_out = out_root / self.table_id
        clip_dir = table_out / clip_name
        clip_dir.mkdir(parents=True, exist_ok=True)
        for old in clip_dir.glob("*.jpg"):
            old.unlink()
        rows_im = []
        out_frozen, _ = render_msg_strip(show_a, float(show_a["seconds"]) * 0.65)
        for fi in range(n_frames):
            gt = fi / float(fps)
            if gt < pre_a:
                fr, _ = render_msg_strip(show_a, float(show_a["seconds"]) * 0.50 + gt)
            else:
                bt = gt - pre_a
                inc_im, hd_b = render_msg_strip(show_b, bt)
                trans = hd_b.get("transition", "wipe_left")
                enter_s = 0.20 if trans == "wipe_left" else 0.18
                u = apply_ease(min(1.0, bt / enter_s), "easeOutCubic")
                if u >= 1.0:
                    fr = inc_im
                elif trans == "wipe_left":
                    # Opaque right-to-left curtain wipe directly over frozen outgoing strip!
                    fr = out_frozen.copy()
                    for box in (lb, rb):
                        bx0, by0, bx1, by1 = box
                        cut = int(round(bx1 - (bx1 - bx0) * u))
                        if cut < bx1:
                            fr.paste(inc_im.crop((cut, by0, bx1, by1)), (cut, by0))
                else:
                    fr = Image.blend(out_frozen, inc_im, u)
            fr_rgb = fr.convert("RGB")
            fr_rgb.save(clip_dir / f"{fi + 1:04d}.jpg", quality=92)
            if fi % 2 == 0 and len(rows_im) < 12:
                rows_im.append((gt - pre_a, fr_rgb))

        sheet = Image.new("RGB", (sw + 90, len(rows_im) * (sh + 6) + 12), (8, 10, 18))
        dr = ImageDraw.Draw(sheet)
        for idx, (ts, rim) in enumerate(rows_im):
            yy = 6 + idx * (sh + 6)
            dr.text((8, yy + sh // 2 - 6), f"{ts:+5.2f}s", fill=(255, 232, 110))
            sheet.paste(rim, (84, yy))
        sheet.save(clip_dir / "contact_sheet.jpg", quality=92)
        print(f"  Rendered iPhone handoff clip {self.table_id}/{clip_name}: {n_frames} frames ({show_a['id']} -> {show_b['id']})")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--table", required=True, help="Path to table directory (e.g. tools/art/tables/abyss_carnival)")
    ap.add_argument("--out-root", required=True, help="External motion output root directory")
    ap.add_argument("--fps", type=int, default=30)
    ap.add_argument("--shows", default=None, help="Comma-separated subset of show IDs to render")
    ap.add_argument("--iphone-show", default=None, help="Optional show ID to also render as a portrait iPhone 16 Pro LED strip clip")
    ap.add_argument("--iphone-clip-name", default="iphone_strip_takeover", help="Output folder name for portrait iPhone strip clip")
    ap.add_argument("--handoff", default=None, help="Optional pair showA,showB for zero-flicker phone handoff proof")
    args = ap.parse_args()
    only = set(args.shows.split(",")) if args.shows else None
    rend = ShowRenderer(Path(args.table))
    if args.shows != "NONE":
        rend.render_shows(Path(args.out_root), fps=args.fps, only_ids=only)
    if args.iphone_show:
        sh = next(s for s in rend.layout["shows"] if s["id"] == args.iphone_show)
        rend.render_iphone_strip_clip(sh, Path(args.out_root), clip_name=args.iphone_clip_name, fps=args.fps)
    if args.handoff:
        sa, sb = args.handoff.split(",", 1)
        s1 = next(s for s in rend.layout["shows"] if s["id"] == sa.strip())
        s2 = next(s for s in rend.layout["shows"] if s["id"] == sb.strip())
        rend.render_iphone_handoff_clip(s1, s2, Path(args.out_root), clip_name=f"iphone_handoff_{sa.strip()}_{sb.strip()}", fps=args.fps)


if __name__ == "__main__":
    main()
