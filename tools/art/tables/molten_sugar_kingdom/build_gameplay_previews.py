#!/usr/bin/env python3
"""
Standalone 12-Screen Maximized Gameplay Preview & Skin Exporter for Molten Sugar Kingdom (720 x 960, 3:4).
- Exports Molten HUD & controls strictly into `tools/art/interface/export/molten_sugar_kingdom/`.
- Writes `tools/art/tables/molten_sugar_kingdom/ui_molten.json` (same schema as `tools/art/interface/ui.json`,
  ZERO writes to shared `ui.json` or `build_interface.py`).
- Composites ALL 12 device mid-game gameplay previews into `tools/art/tables/molten_sugar_kingdom/previews/`
  strictly from exported files placed by `ui_molten.json`!
- Programmatically enforces ALL safe insets, >= 44x44 pt touch areas, iPad 32x32 pt bottom-corner keepout,
  and 0 corner alpha on every exported RGBA asset.
"""
import argparse
import io
import json
import os
import struct
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = Path(__file__).resolve().parent
IFACE_DIR = HERE.parent.parent / "interface"
IFACE_EXPORT = IFACE_DIR / "export"
SKIN_EXPORT = IFACE_EXPORT / "molten_sugar_kingdom"
PREVIEWS_DIR = HERE / "previews"
LAYOUT = json.loads((HERE / "layout.json").read_text(encoding="utf-8"))
PF_AR = float(LAYOUT["units"]["width"]) / float(LAYOUT["units"]["height"])  # 720/960 = 0.75

ALL_12_SCREENS = [
    ("iphone_se",        375,  667, 2, {"top": 20, "bottom": 0,  "left": 0,  "right": 0},  False, False, "surround_iphone.png"),
    ("iphone_15",        393,  852, 3, {"top": 59, "bottom": 34, "left": 0,  "right": 0},  False, False, "surround_iphone.png"),
    ("iphone_16_pro",    402,  874, 3, {"top": 62, "bottom": 34, "left": 0,  "right": 0},  False, False, "surround_iphone.png"),
    ("iphone_16_pro_max",440,  956, 3, {"top": 62, "bottom": 34, "left": 0,  "right": 0},  False, False, "surround_iphone.png"),
    ("iphone_duo_outer", 466,  678, 3, {"top": 0,  "bottom": 34, "left": 0,  "right": 84}, False, False, "surround_iphone.png"),
    ("iphone_duo_inner", 951,  669, 3, {"top": 0,  "bottom": 0,  "left": 0,  "right": 0},  False, False, "surround_ipad_landscape.png"),
    ("ipad_11_portrait", 834, 1194, 2, {"top": 24, "bottom": 20, "left": 0,  "right": 0},  True,  False, "surround_ipad.png"),
    ("ipad_11_landscape",1194, 834, 2, {"top": 24, "bottom": 20, "left": 0,  "right": 0},  True,  False, "surround_ipad_landscape.png"),
    ("ipad_13_portrait",1024, 1366, 2, {"top": 24, "bottom": 20, "left": 0,  "right": 0},  True,  False, "surround_ipad.png"),
    ("ipad_13_landscape",1366,1024, 2, {"top": 24, "bottom": 20, "left": 0,  "right": 0},  True,  False, "surround_ipad_landscape.png"),
    ("ipad_split_view",  507, 1024, 2, {"top": 24, "bottom": 20, "left": 0,  "right": 0},  True,  False, "surround_ipad.png"),
    ("desktop_mac_linux",1280, 960, 1, {"top": 12, "bottom": 12, "left": 12, "right": 12}, False, True,  "surround_mac.png"),
]


def resolve_masters_root(cli_dir: str | None) -> Path:
    raw = cli_dir or os.environ.get("PINBALL_ART_MASTERS")
    if raw:
        return Path(raw).expanduser().resolve()
    raise SystemExit("Pass --masters-dir <dir> or set PINBALL_ART_MASTERS.")


def clean_alpha(im: Image.Image, thresh: int = 10) -> Image.Image:
    im = im.convert("RGBA")
    arr = np.asarray(im).copy()
    arr[arr[..., 3] <= thresh] = 0
    return Image.fromarray(arr, "RGBA")


def save_stripped_png(im: Image.Image, path: Path, verify_corners: bool = False):
    if im.mode == "RGBA":
        im = clean_alpha(im)
        if verify_corners:
            a = np.asarray(im)[..., 3]
            assert max(int(a[0, 0]), int(a[0, -1]), int(a[-1, 0]), int(a[-1, -1])) == 0, f"Corner alpha != 0 in {path.name}"
    elif im.mode not in ("RGB", "L"):
        im = im.convert("RGBA")
    path.parent.mkdir(parents=True, exist_ok=True)
    buf = io.BytesIO()
    im.save(buf, format="PNG", optimize=True)
    raw = buf.getvalue()
    out = bytearray(raw[:8])
    pos = 8
    while pos + 12 <= len(raw):
        length, kind = struct.unpack(">I4s", raw[pos : pos + 8])
        if kind in (b"IHDR", b"IDAT", b"IEND"):
            out.extend(raw[pos : pos + 12 + length])
        pos += 12 + length
    path.write_bytes(bytes(out))


def trim_alpha(im: Image.Image, thresh: int = 16, pad: int = 6) -> Image.Image:
    im = clean_alpha(im, thresh=10)
    ys, xs = np.nonzero(np.asarray(im)[..., 3] > thresh)
    if not len(xs): return im
    sub = im.crop((int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1))
    c = Image.new("RGBA", (sub.width + pad * 2, sub.height + pad * 2), (0, 0, 0, 0))
    c.alpha_composite(sub, (pad, pad))
    return clean_alpha(c)


def trim_group_locked(imgs: list, thresh: int = 16, pad: int = 6):
    rgba = [clean_alpha(im, thresh=10) for im in imgs]
    w, h = rgba[0].size
    mask = np.zeros((h, w), dtype=bool)
    for im in rgba:
        if im.size != (w, h):
            im = im.resize((w, h), Image.Resampling.LANCZOS)
        mask |= (np.asarray(im)[..., 3] > thresh)
    ys, xs = np.nonzero(mask)
    x0, y0, x1, y1 = int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1
    out = []
    for im in rgba:
        if im.size != (w, h):
            im = im.resize((w, h), Image.Resampling.LANCZOS)
        sub = im.crop((x0, y0, x1, y1))
        c = Image.new("RGBA", (sub.width + pad * 2, sub.height + pad * 2), (0, 0, 0, 0))
        c.alpha_composite(sub, (pad, pad))
        out.append(clean_alpha(c))
    return out


def center_crop_resize(im: Image.Image, tw: int, th: int) -> Image.Image:
    sw, sh = im.size
    tr, sr = tw / th, sw / sh
    if sr > tr:
        nw = int(round(sh * tr)); x0 = (sw - nw) // 2; im = im.crop((x0, 0, x0 + nw, sh))
    elif sr < tr:
        nh = int(round(sw / tr)); y0 = (sh - nh) // 2; im = im.crop((0, y0, sw, y0 + nh))
    return im.resize((tw, th), Image.Resampling.LANCZOS)


def load_fonts():
    meta = json.loads((IFACE_EXPORT / "glyphs_metrics.json").read_text(encoding="utf-8"))["fonts"]
    loaded = {}
    for fk in ("score_gold", "arcade_cyan"):
        fm = meta[fk]
        atlas = Image.open(IFACE_EXPORT / fm["file"]).convert("RGBA")
        gmap = {}
        for ch, g in fm["glyphs"].items():
            gmap[ch] = (atlas.crop((g["x"], g["y"], g["x"] + g["w"], g["y"] + g["h"])), g["yOffset"], g["advance"])
        loaded[fk] = (fm["lineHeight"], fm["spaceAdvance"], gmap)
    return loaded


def tint_rgba(im: Image.Image, tint_rgb):
    if tint_rgb is None: return im
    arr = np.asarray(im.convert("RGBA")).astype(np.float32)
    r, g, b, a = arr[..., 0], arr[..., 1], arr[..., 2], arr[..., 3]
    lum = 0.299 * r + 0.587 * g + 0.114 * b
    wh = np.clip((lum - 185.0) / 70.0, 0.0, 1.0)
    tr, tg, tb = tint_rgb
    return Image.fromarray(np.stack([
        np.clip(lum * (tr / 220.0) * (1 - wh * 0.65) + r * wh * 0.65, 0, 255),
        np.clip(lum * (tg / 220.0) * (1 - wh * 0.65) + g * wh * 0.65, 0, 255),
        np.clip(lum * (tb / 220.0) * (1 - wh * 0.65) + b * wh * 0.65, 0, 255), a
    ], axis=-1).astype(np.uint8), "RGBA")


def render_glyphs(fonts, fk, text, target_h, max_w=None, tint_rgb=None, glow_rgba=None):
    lh, sp_adv, gmap = fonts[fk]
    text = text.upper()
    tw, items = 0, []
    for ch in text:
        if ch == " ": items.append((None, 0, sp_adv)); tw += sp_adv
        elif ch in gmap: rg, yo, adv = gmap[ch]; items.append((rg, yo, adv)); tw += adv + 2
    if tw <= 0: return Image.new("RGBA", (1, 1), (0, 0, 0, 0))
    raw = Image.new("RGBA", (max(1, tw) + 16, lh + 16), (0, 0, 0, 0))
    cx = 8
    for rg, yo, adv in items:
        if rg is not None: raw.alpha_composite(rg, (cx, 8 + yo)); cx += adv + 2
        else: cx += adv
    if tint_rgb is not None: raw = tint_rgba(raw, tint_rgb)
    sc = target_h / lh
    if max_w is not None and raw.width * sc > max_w: sc = max_w / raw.width
    nw, nh = max(1, int(round(raw.width * sc))), max(1, int(round(raw.height * sc)))
    res = raw.resize((nw, nh), Image.Resampling.LANCZOS)
    pad = max(6, target_h // 6)
    out = Image.new("RGBA", (nw + pad * 2, nh + pad * 2), (0, 0, 0, 0))
    am = res.split()[3]
    sh_a = Image.new("L", out.size, 0); sh_a.paste(am, (pad + 2, pad + max(2, target_h // 18)))
    sh = Image.new("RGBA", out.size, (8, 3, 5, 220)); sh.putalpha(sh_a)
    out.alpha_composite(sh.filter(ImageFilter.GaussianBlur(radius=max(2, target_h // 18))))
    if glow_rgba is not None:
        ga = Image.new("L", out.size, 0); ga.paste(am, (pad, pad))
        gl = Image.new("RGBA", out.size, glow_rgba)
        gl.putalpha(Image.fromarray(np.clip(np.asarray(ga, np.float32) * (glow_rgba[3] / 255.0), 0, 255).astype(np.uint8), "L"))
        out.alpha_composite(gl.filter(ImageFilter.GaussianBlur(radius=max(3, target_h // 10))))
    out.alpha_composite(res, (pad, pad))
    return out


def paste_centered(canvas, fg, cx, cy):
    canvas.alpha_composite(fg, (int(round(cx - fg.width / 2)), int(round(cy - fg.height / 2))))


def paste_with_shadow(canvas, im, cx, cy):
    pad = 18
    sh = Image.new("RGBA", (im.width + pad * 2, im.height + pad * 2), (0, 0, 0, 0))
    sa = Image.new("L", sh.size, 0); sa.paste(im.split()[3], (pad + 3, pad + 7))
    sf = Image.new("RGBA", sh.size, (6, 2, 4, 190)); sf.putalpha(sa)
    paste_centered(canvas, sf.filter(ImageFilter.GaussianBlur(radius=9)), cx, cy)
    paste_centered(canvas, im, cx, cy)


def export_molten_skin(masters_root: Path):
    SKIN_EXPORT.mkdir(parents=True, exist_ok=True)
    src_dir = masters_root / "interface" / "molten_sugar_kingdom"
    assets = {}

    hs = trim_alpha(Image.open(src_dir / "hud_strip.png")).resize((1920, 244), Image.Resampling.LANCZOS)
    save_stripped_png(hs, SKIN_EXPORT / "hud_strip.png", verify_corners=True)
    assets["hud_strip"] = hs

    hd = trim_alpha(Image.open(src_dir / "hud_deck.png"))
    hd = hd.resize((1600, int(round(1600 * hd.height / hd.width))), Image.Resampling.LANCZOS)
    save_stripped_png(hd, SKIN_EXPORT / "hud_deck.png", verify_corners=True)
    assets["hud_deck"] = hd

    hp = trim_alpha(Image.open(src_dir / "hud_panel.png"))
    hp = hp.resize((1040, int(round(1040 * hp.height / hp.width))), Image.Resampling.LANCZOS)
    # Cleanly smooth the interior dark smoked-glass of the lower message bay (removing the painted center seam bar behind live text!)
    hp_w, hp_h = hp.size
    gx0, gy0, gx1, gy1 = int(hp_w * 0.238), int(hp_h * 0.528), int(hp_w * 0.762), int(hp_h * 0.768)
    glass = Image.new("RGBA", (hp_w, hp_h), (0, 0, 0, 0))
    gdr = ImageDraw.Draw(glass, "RGBA")
    gdr.rounded_rectangle([gx0, gy0, gx1, gy1], radius=24, fill=(24, 15, 19, 250))
    gdr.rounded_rectangle([gx0 + 4, gy0 + 4, gx1 - 4, gy1 - 4], radius=20, outline=(52, 34, 42, 175), width=3)
    # Subtle glass top highlight gradient
    garr = np.asarray(glass).astype(np.float32)
    yy_g = np.linspace(0.0, 1.0, gy1 - gy0)[:, None]
    sheen = np.clip((1.0 - yy_g * 2.4) * 16.0, 0.0, 16.0)
    garr[gy0:gy1, gx0:gx1, 0] += sheen * 1.15
    garr[gy0:gy1, gx0:gx1, 1] += sheen * 0.90
    garr[gy0:gy1, gx0:gx1, 2] += sheen * 0.95
    glass = Image.fromarray(np.clip(garr, 0, 255).astype(np.uint8), "RGBA")
    mask = Image.new("L", (hp_w, hp_h), 0)
    ImageDraw.Draw(mask).rounded_rectangle([gx0 + 6, gy0 + 6, gx1 - 6, gy1 - 6], radius=18, fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(radius=6))
    glass.putalpha(mask)
    hp.alpha_composite(glass)
    save_stripped_png(hp, SKIN_EXPORT / "hud_panel.png", verify_corners=True)
    assets["hud_panel"] = hp

    for cname, tw in [("flip_left", 720), ("flip_right", 720), ("launch", 512), ("nudge_left", 384), ("nudge_right", 384), ("pause", 320)]:
        im_n, im_p = trim_group_locked([Image.open(src_dir / f"ctrl_{cname}_normal.png"), Image.open(src_dir / f"ctrl_{cname}_pressed.png")])
        th = int(round(tw * im_n.height / im_n.width))
        im_n, im_p = im_n.resize((tw, th), Image.Resampling.LANCZOS), im_p.resize((tw, th), Image.Resampling.LANCZOS)
        save_stripped_png(im_n, SKIN_EXPORT / f"ctrl_{cname}_normal.png", verify_corners=True)
        save_stripped_png(im_p, SKIN_EXPORT / f"ctrl_{cname}_pressed.png", verify_corners=True)
        assets[f"ctrl_{cname}_normal"], assets[f"ctrl_{cname}_pressed"] = im_n, im_p

    jw_atlas = Image.open(IFACE_EXPORT / "hud_jewels.png").convert("RGBA")
    assets["hud_jewels"] = [jw_atlas.crop((i * 128, 0, (i + 1) * 128, 128)) for i in range(6)]
    print(f"Exported Molten Sugar Kingdom UI skin into {SKIN_EXPORT.relative_to(HERE.parent.parent.parent)}")
    return assets


def clamp_touch(cx, cy, w, h, ux0, uy0, ux1, uy1, sw, sh, is_ipad):
    tw, th = max(44.0, w), max(44.0, h)
    x0 = max(ux0, min(ux1 - tw, cx - tw / 2.0))
    y0 = max(uy0, min(uy1 - th, cy - th / 2.0))
    if is_ipad and (y0 + th > sh - 32.0):
        if x0 < 32.0:
            if (sh - 32.5) - th >= uy0 and (y0 + th - (sh - 32.5)) <= (32.5 - x0): y0 = (sh - 32.5) - th
            else: x0 = 32.5
        if x0 + tw > sw - 32.0:
            if (sh - 32.5) - th >= uy0 and (y0 + th - (sh - 32.5)) <= (x0 + tw - (sw - 32.5)): y0 = (sh - 32.5) - th
            else: x0 = (sw - 32.5) - tw
        x0 = max(ux0, min(ux1 - tw, x0)); y0 = max(uy0, min(uy1 - th, y0))
    # Strict assertions
    assert tw >= 44.0 and th >= 44.0
    assert x0 >= ux0 - 0.1 and y0 >= uy0 - 0.1 and x0 + tw <= ux1 + 0.1 and y0 + th <= uy1 + 0.1
    if is_ipad:
        assert not (x0 < 32.0 and y0 + th > sh - 32.0), f"iPad BL corner hit: {x0},{y0},{tw},{th}"
        assert not (x0 + tw > sw - 32.0 and y0 + th > sh - 32.0), f"iPad BR corner hit: {x0},{y0},{tw},{th}"
    return [round(x0, 2), round(y0, 2), round(tw, 2), round(th, 2)]


def solve_layout(name, w_pt, h_pt, sc, safe, assets, is_ipad, kb):
    W_px, H_px = w_pt * sc, h_pt * sc
    ux0, uy0, ux1, uy1 = float(safe["left"]), float(safe["top"]), float(w_pt - safe["right"]), float(h_pt - safe["bottom"])
    uw, uh = ux1 - ux0, uy1 - uy0
    fl_ar = assets["ctrl_flip_left_normal"].height / assets["ctrl_flip_left_normal"].width
    pn_ar = assets["hud_panel"].width / assets["hud_panel"].height

    def ctrl(cx, cy, aw, ah, mtw, mth, ang=0.0):
        return {
            "artCenterPx": [int(round(cx * sc)), int(round(cy * sc))],
            "artSizePx": [int(round(aw * sc)), int(round(ah * sc))],
            "artSizePt": [round(aw, 2), round(ah, 2)],
            "angleDeg": ang,
            "touchRectPt": clamp_touch(cx, cy, max(mtw, aw), max(mth, ah), ux0, uy0, ux1, uy1, float(w_pt), float(h_pt), is_ipad),
        }

    if kb or (uw / uh >= 1.05):
        pf_h = uh * 0.98
        pf_w = pf_h * PF_AR
        if not kb and pf_w > uw * 0.62:
            pf_w = uw * 0.62; pf_h = pf_w / PF_AR
        pf_y = uy0 + (uh - pf_h) / 2.0
        if kb:
            pn_h = uh * 0.88; pn_w = pn_h * pn_ar; gap = 28.0
            pf_x = ux0 + (uw - (pf_w + gap + pn_w)) / 2.0
            pn_x, pn_y = pf_x + pf_w + gap, uy0 + (uh - pn_h) / 2.0
        else:
            lw = min(168.0, max(128.0, (uw - pf_w) * 0.34))
            pf_x = ux0 + lw
            rav = ux1 - (pf_x + pf_w) - 10.0
            pn_h = min(uh * 0.78, (rav - 10.0) / pn_ar); pn_w = pn_h * pn_ar
            pn_x = pf_x + pf_w + max(6.0, (rav - pn_w) / 2.0); pn_y = uy0 + 6.0

        def pbay(xf, yf, wf, hf):
            bx, by, bw, bh = pn_x + pn_w * xf, pn_y + pn_h * yf, pn_w * wf, pn_h * hf
            return [int(round(bx*sc)), int(round(by*sc)), int(round(bw*sc)), int(round(bh*sc))], [round(bx,2), round(by,2), round(bw,2), round(bh,2)]

        sb_px, sb_pt = pbay(0.22, 0.195, 0.56, 0.115); bb_px, bb_pt = pbay(0.22, 0.38, 0.56, 0.08)
        mb_px, mb_pt = pbay(0.23, 0.535, 0.54, 0.085); ob_px, ob_pt = pbay(0.23, 0.645, 0.54, 0.085)
        kb_px, kb_pt = pbay(0.19, 0.806, 0.62, 0.148)
        out = {
            "mode": "desktop_keyboard" if kb else "landscape_side_panel",
            "canvasPt": [w_pt, h_pt], "canvasPx": [W_px, H_px], "scaleFactor": sc, "safeInsetsPt": safe,
            "playfieldRectPx": [int(round(pf_x*sc)), int(round(pf_y*sc)), int(round(pf_w*sc)), int(round(pf_h*sc))],
            "playfieldRectPt": [round(pf_x,2), round(pf_y,2), round(pf_w,2), round(pf_h,2)],
            "hudPanel": {"rectPx": [int(round(pn_x*sc)), int(round(pn_y*sc)), int(round(pn_w*sc)), int(round(pn_h*sc))],
                         "scoreBayPx": sb_px, "scoreBayPt": sb_pt, "statusBayPx": bb_px, "statusBayPt": bb_pt,
                         "modeBayPx": mb_px, "modeBayPt": mb_pt, "missionBayPx": ob_px, "missionBayPt": ob_pt,
                         **({"keyboardLegendBayPx": kb_px, "keyboardLegendBayPt": kb_pt} if kb else {})},
            "controls": {},
        }
        if kb:
            out["keyboardBindings"] = {"flip_left": ["Z", "LeftShift"], "flip_right": ["/", "RightShift"], "launch": ["Space", "Enter"], "nudge_left": ["X"], "nudge_right": ["."], "pause": ["Escape", "P"]}
            return out
        fl_w = min(142.0, max(108.0, lw * 0.82)); fl_h = fl_w * fl_ar
        nd = min(68.0, max(48.0, lw * 0.42)); ln = max(48.0, pn_w * 0.27); pa = max(44.0, pn_w * 0.21)
        bpad = 44.0 if is_ipad else 16.0
        fl_cy = uy1 - max(fl_h / 2.0 + bpad, uh * 0.11)
        fl_cx = ux0 + max(lw * 0.52, fl_w * 0.52 + (36.0 if is_ipad else 8.0))
        fr_cx = ux1 - max(fl_w * 0.54 + (36.0 if is_ipad else 10.0), rav * 0.30)
        nr_cx = max(pf_x + pf_w + nd * 0.56 + 8.0, fr_cx - fl_w * 0.56 - nd * 0.54 - 12.0)
        out["controls"] = {
            "flip_left": ctrl(fl_cx, fl_cy, fl_w, fl_h, 96, 64, 12.0),
            "nudge_left": ctrl(fl_cx, fl_cy - fl_h*0.62 - nd*0.60 - 10.0, nd, nd, 50, 50),
            "flip_right": ctrl(fr_cx, fl_cy, fl_w, fl_h, 96, 64, -12.0),
            "nudge_right": ctrl(nr_cx, fl_cy, nd, nd, 50, 50),
            "launch": ctrl(pn_x + pn_w*0.375, pn_y + pn_h*0.878, ln, ln, 52, 52),
            "pause": ctrl(pn_x + pn_w*0.665, pn_y + pn_h*0.878, pa, pa, 46, 46),
        }
        return out

    # PORTRAIT MODES (Slim top strip + maximized 3:4 playfield!)
    sw = min(uw, 640.0 if uw > 680.0 else uw)
    sh = max(46.0, min(64.0, sw / 7.85))
    sx, sy, gap = ux0 + (uw - sw) / 2.0, uy0, 4.0
    sb = [sx + sw*0.075, sy + sh*0.26, sw*0.500, sh*0.52]
    st = [sx + sw*0.616, sy + sh*0.26, sw*0.214, sh*0.52]
    strip_meta = {"rectPx": [int(round(sx*sc)), int(round(sy*sc)), int(round(sw*sc)), int(round(sh*sc))],
                  "scoreBayPx": [int(round(v*sc)) for v in sb], "scoreBayPt": [round(v,2) for v in sb],
                  "statusBayPx": [int(round(v*sc)) for v in st], "statusBayPt": [round(v,2) for v in st]}
    pa_d = max(42.0, sh * 0.68); pa_cx, pa_cy = sx + sw * 0.905, sy + sh * 0.585
    avail_h = uh - sh - gap

    if uw / uh >= 0.62:  # iPad Portrait Flanked!
        pf_h = avail_h * 0.945; pf_w = pf_h * PF_AR
        if pf_w > uw * 0.92: pf_w = uw * 0.92; pf_h = pf_w / PF_AR
        pf_x, pf_y = ux0 + (uw - pf_w) / 2.0, sy + sh + gap + (avail_h - pf_h) * 0.30
        fl_w = min(146.0, max(120.0, uw * 0.145)); fl_h = fl_w * fl_ar
        nd = min(62.0, max(50.0, uw * 0.060)); ln = min(72.0, max(58.0, uw * 0.070))
        fl_cy = uy1 - max(fl_h / 2.0 + 36.0, 74.0)
        fl_cx = ux0 + max(fl_w / 2.0 + 38.0, pf_x + pf_w * 0.12)
        fr_cx = ux1 - max(fl_w / 2.0 + 38.0, pf_x + pf_w * 0.12)
        nl_cy = fl_cy - fl_h * 0.62 - nd * 0.60 - 16.0
        return {
            "mode": "ipad_portrait_flanked", "canvasPt": [w_pt, h_pt], "canvasPx": [W_px, H_px], "scaleFactor": sc, "safeInsetsPt": safe,
            "playfieldRectPx": [int(round(pf_x*sc)), int(round(pf_y*sc)), int(round(pf_w*sc)), int(round(pf_h*sc))],
            "playfieldRectPt": [round(pf_x,2), round(pf_y,2), round(pf_w,2), round(pf_h,2)], "hudStrip": strip_meta,
            "controls": {
                "pause": ctrl(pa_cx, pa_cy, pa_d, pa_d, 48, 48),
                "flip_left": ctrl(fl_cx, fl_cy, fl_w, fl_h, 124, 80, 18.0),
                "flip_right": ctrl(fr_cx, fl_cy, fl_w, fl_h, 124, 80, -18.0),
                "nudge_left": ctrl(ux0 + max(nd/2 + 18, pf_x * 0.56), nl_cy, nd, nd, 56, 56),
                "nudge_right": ctrl(ux1 - max(nd/2 + 18, pf_x * 0.56), nl_cy, nd, nd, 56, 56),
                "launch": ctrl(ux0 + uw/2, uy1 - ln/2 - 10, ln, ln, 66, 66),
            },
        }

    # Narrow portrait: 100%-width playfield!
    pf_w = uw; pf_h = pf_w / PF_AR
    if pf_h > avail_h * 0.96: pf_h = avail_h * 0.96; pf_w = pf_h * PF_AR
    pf_x, pf_y = ux0 + (uw - pf_w) / 2.0, sy + sh + gap
    spare = uy1 - (pf_y + pf_h)

    if spare >= 104.0:
        dh = min(spare - 2.0, 152.0); dy = pf_y + pf_h + (spare - dh) / 2.0
        fl_w = min(146.0, max(110.0, uw * 0.295)); fl_h = fl_w * fl_ar
        ln = min(76.0, max(56.0, dh * 0.56)); nd = min(54.0, max(44.0, uw * 0.115))
        ein = 36.0 if is_ipad else 8.0
        fl_cy = dy + dh * 0.56
        if is_ipad and fl_cy + max(fl_h, 62) / 2 > h_pt - 32: fl_cy = min(fl_cy, (h_pt - 33) - max(fl_h, 62) / 2)
        return {
            "mode": "portrait_docked", "canvasPt": [w_pt, h_pt], "canvasPx": [W_px, H_px], "scaleFactor": sc, "safeInsetsPt": safe,
            "playfieldRectPx": [int(round(pf_x*sc)), int(round(pf_y*sc)), int(round(pf_w*sc)), int(round(pf_h*sc))],
            "playfieldRectPt": [round(pf_x,2), round(pf_y,2), round(pf_w,2), round(pf_h,2)], "hudStrip": strip_meta,
            "hudDeck": {"rectPx": [int(round(ux0*sc)), int(round(dy*sc)), int(round(uw*sc)), int(round(dh*sc))]},
            "controls": {
                "pause": ctrl(pa_cx, pa_cy, pa_d, pa_d, 46, 46),
                "flip_left": ctrl(ux0 + max(fl_w/2 + ein, uw*0.194), fl_cy, fl_w, fl_h, 114, 66, 16.0),
                "flip_right": ctrl(ux1 - max(fl_w/2 + ein, uw*0.194), fl_cy, fl_w, fl_h, 114, 66, -16.0),
                "nudge_left": ctrl(ux0 + uw*0.272, dy + dh*0.305, nd, nd, 46, 46),
                "nudge_right": ctrl(ux1 - uw*0.272, dy + dh*0.305, nd, nd, 46, 46),
                "launch": ctrl(ux0 + uw*0.50, dy + dh*0.54, ln, ln, 58, 58),
            },
        }

    # Compact overlay (iPhone SE, Duo Outer): sleek controls anchored over lower dead apron!
    fl_w = max(98.0, uw * 0.275); fl_h = fl_w * fl_ar
    ln = max(50.0, uw * 0.145); nd = max(44.0, uw * 0.112)
    fl_cy = uy1 - fl_h / 2.0 - 8.0
    return {
        "mode": "portrait_compact_overlay", "canvasPt": [w_pt, h_pt], "canvasPx": [W_px, H_px], "scaleFactor": sc, "safeInsetsPt": safe,
        "playfieldRectPx": [int(round(pf_x*sc)), int(round(pf_y*sc)), int(round(pf_w*sc)), int(round(pf_h*sc))],
        "playfieldRectPt": [round(pf_x,2), round(pf_y,2), round(pf_w,2), round(pf_h,2)], "hudStrip": strip_meta,
        "controls": {
            "pause": ctrl(pa_cx, pa_cy, pa_d, pa_d, 44, 44),
            "flip_left": ctrl(ux0 + fl_w/2 + 6, fl_cy, fl_w, fl_h, 102, 58, 16.0),
            "flip_right": ctrl(ux1 - fl_w/2 - 6, fl_cy, fl_w, fl_h, 102, 58, -16.0),
            "nudge_left": ctrl(ux0 + nd/2 + 8, fl_cy - fl_h*0.60 - nd*0.54 - 6, nd, nd, 44, 44),
            "nudge_right": ctrl(ux1 - nd/2 - 8, fl_cy - fl_h*0.60 - nd*0.54 - 6, nd, nd, 44, 44),
            "launch": ctrl(ux0 + uw*0.50, uy1 - ln/2 - 6, ln, ln, 52, 52),
        },
    }


def render_screen(spec, assets, fonts, table_im, surround_im):
    W_px, H_px = spec["canvasPx"]
    canvas = center_crop_resize(surround_im.convert("RGB"), W_px, H_px).convert("RGBA")
    px, py, pw, ph = spec["playfieldRectPx"]
    canvas.alpha_composite(table_im.resize((pw, ph), Image.Resampling.LANCZOS).convert("RGBA"), (px, py))

    if spec["mode"] in ("portrait_docked", "portrait_compact_overlay", "ipad_portrait_flanked"):
        sx, sy, sw, sh = spec["hudStrip"]["rectPx"]
        strip = assets["hud_strip"].resize((sw, sh), Image.Resampling.LANCZOS).copy()
        paste_centered(strip, render_glyphs(fonts, "score_gold", "64,280,500", int(round(sh*0.42)), int(round(sw*0.45)), glow_rgba=(255, 165, 30, 125)), sw*0.325, sh*0.525)
        paste_centered(strip, render_glyphs(fonts, "arcade_cyan", "BALL 2 5X", int(round(sh*0.23)), int(round(sw*0.175)), tint_rgb=(0, 240, 216), glow_rgba=(0, 240, 216, 110)), sw*0.722, sh*0.525)
        pa_d = max(18, int(round(sh * 0.64)))
        paste_centered(strip, assets["ctrl_pause_normal"].resize((pa_d, pa_d), Image.Resampling.LANCZOS), sw*0.905, sh*0.525)
        canvas.alpha_composite(strip, (sx, sy))
        if "hudDeck" in spec:
            dx, dy, dw, dh = spec["hudDeck"]["rectPx"]
            canvas.alpha_composite(assets["hud_deck"].resize((dw, dh), Image.Resampling.LANCZOS), (dx, dy))
        for cname in ("nudge_left", "nudge_right", "flip_left", "flip_right", "launch"):
            cs = spec["controls"][cname]
            im = assets[f"ctrl_{cname}_normal"].resize(tuple(cs["artSizePx"]), Image.Resampling.LANCZOS)
            if cs["angleDeg"] != 0.0: im = im.rotate(-cs["angleDeg"], resample=Image.Resampling.BICUBIC, expand=True)
            paste_with_shadow(canvas, im, cs["artCenterPx"][0], cs["artCenterPx"][1])
    else:
        kx, ky, kw, kh = spec["hudPanel"]["rectPx"]
        panel = assets["hud_panel"].resize((kw, kh), Image.Resampling.LANCZOS).copy()
        paste_centered(panel, render_glyphs(fonts, "arcade_cyan", "SCORE", max(10, int(kh*0.019)), int(kw*0.44), tint_rgb=(255, 224, 60)), kw*0.50, kh*0.218)
        paste_centered(panel, render_glyphs(fonts, "score_gold", "64,280,500", max(16, int(kh*0.049)), int(kw*0.48), glow_rgba=(255, 165, 30, 125)), kw*0.50, kh*0.268)
        paste_centered(panel, render_glyphs(fonts, "arcade_cyan", "BALL 2  5X", max(12, int(kh*0.030)), int(kw*0.48), tint_rgb=(0, 240, 216)), kw*0.50, kh*0.418)
        paste_centered(panel, render_glyphs(fonts, "arcade_cyan", "GOLEM SIEGE!", max(11, int(kh*0.025)), int(kw*0.46), tint_rgb=(255, 70, 175)), kw*0.50, kh*0.564)
        paste_centered(panel, render_glyphs(fonts, "arcade_cyan", "ANVIL UP!", max(10, int(kh*0.020)), int(kw*0.44), tint_rgb=(255, 224, 60)), kw*0.50, kh*0.602)
        paste_centered(panel, render_glyphs(fonts, "arcade_cyan", "WING COMBO 3X", max(10, int(kh*0.021)), int(kw*0.46), tint_rgb=(255, 165, 45)), kw*0.50, kh*0.676)
        jw_d = max(8, int(round(kw * 0.058)))
        for xf, st in zip([0.325, 0.395, 0.465, 0.535, 0.605, 0.675], [4, 2, 1, 4, 0, 0]):
            paste_centered(panel, assets["hud_jewels"][st].resize((jw_d, jw_d), Image.Resampling.LANCZOS), kw * xf, kh * 0.736)
        if spec["mode"] != "desktop_keyboard":
            ln_d, pa_d = int(kw * 0.275), int(kw * 0.215)
            paste_centered(panel, assets["ctrl_launch_normal"].resize((ln_d, ln_d), Image.Resampling.LANCZOS), kw*0.375, kh*0.878)
            paste_centered(panel, assets["ctrl_pause_normal"].resize((pa_d, pa_d), Image.Resampling.LANCZOS), kw*0.665, kh*0.878)
        else:
            # Clean obsidian smoked-glass riveted nameplate over bottom mechanical levers so Mac/Linux keyboard legend is razor-legible!
            plate = Image.new("RGBA", panel.size, (0, 0, 0, 0))
            pdr = ImageDraw.Draw(plate, "RGBA")
            px0, py0, px1, py1 = int(kw*0.185), int(kh*0.806), int(kw*0.815), int(kh*0.954)
            pdr.rounded_rectangle([px0, py0, px1, py1], radius=max(8, int(kw*0.032)), fill=(16, 8, 11, 238), outline=(212, 134, 68, 245), width=max(2, int(kw*0.007)))
            pdr.rounded_rectangle([px0 + 4, py0 + 4, px1 - 4, py1 - 4], radius=max(6, int(kw*0.024)), outline=(92, 52, 28, 210), width=max(1, int(kw*0.004)))
            panel.alpha_composite(plate)
            for i, line in enumerate(["[Z] / [/]  FLIP", "[SPACE]  LAUNCH", "[X] / [.]  NUDGE", "[ESC]  PAUSE"]):
                paste_centered(panel, render_glyphs(fonts, "arcade_cyan", line, max(10, int(kh*0.020)), int(kw*0.54), tint_rgb=(255, 224, 100), glow_rgba=(255, 150, 30, 90)), kw*0.50, kh*(0.833 + i*0.031))
        canvas.alpha_composite(panel, (kx, ky))
        if spec["mode"] != "desktop_keyboard":
            for cname in ("flip_left", "nudge_left", "flip_right", "nudge_right"):
                cs = spec["controls"][cname]
                im = assets[f"ctrl_{cname}_normal"].resize(tuple(cs["artSizePx"]), Image.Resampling.LANCZOS)
                if cs["angleDeg"] != 0.0: im = im.rotate(-cs["angleDeg"], resample=Image.Resampling.BICUBIC, expand=True)
                paste_with_shadow(canvas, im, cs["artCenterPx"][0], cs["artCenterPx"][1])
    return canvas.convert("RGB")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--masters-dir", default=None)
    args = ap.parse_args()
    root = resolve_masters_root(args.masters_dir)
    assets = export_molten_skin(root)
    fonts = load_fonts()
    table_mid = Image.open(HERE / "preview_midgame_up.png").convert("RGB")
    sur_cache = {}
    layouts = {}
    PREVIEWS_DIR.mkdir(parents=True, exist_ok=True)
    for name, wp, hp, sc, safe, is_ipad, kb, sur_f in ALL_12_SCREENS:
        spec = solve_layout(name, wp, hp, sc, safe, assets, is_ipad, kb)
        layouts[name] = spec
        if sur_f not in sur_cache:
            sur_cache[sur_f] = Image.open(HERE / "export" / sur_f).convert("RGB")
        im = render_screen(spec, assets, fonts, table_mid, sur_cache[sur_f])
        save_stripped_png(im, PREVIEWS_DIR / f"preview_gameplay_{name}.png")
    ui_doc = {
        "schemaVersion": "4.0",
        "tableId": "molten_sugar_kingdom",
        "tableAspect": "3:4",
        "tableSkin": {
            "hudStrip": "export/molten_sugar_kingdom/hud_strip.png",
            "hudDeck": "export/molten_sugar_kingdom/hud_deck.png",
            "hudPanel": "export/molten_sugar_kingdom/hud_panel.png",
            "controls": {k: {"normal": f"export/molten_sugar_kingdom/ctrl_{k}_normal.png", "pressed": f"export/molten_sugar_kingdom/ctrl_{k}_pressed.png"} for k in ("flip_left", "flip_right", "launch", "nudge_left", "nudge_right", "pause")},
        },
        "layouts": layouts,
    }
    (HERE / "ui_molten.json").write_text(json.dumps(ui_doc, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote ui_molten.json + ALL 12 Molten Sugar Kingdom device gameplay previews in previews/!")


if __name__ == "__main__":
    main()
