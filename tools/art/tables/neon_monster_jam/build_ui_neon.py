#!/usr/bin/env python3
"""
Exports the Voltage Fang Festival UI skin into `tools/art/interface/export/neon_monster_jam/`,
writes `tools/art/tables/neon_monster_jam/ui_neon.json` (identical schema to `tools/art/interface/ui.json`,
maximized for Neon's 576 x 980 playfield across ALL 12 reference device screens!),
and renders ONE normal mid-game gameplay preview for EVERY SINGLE ONE of the 12 screens into
`tools/art/tables/neon_monster_jam/previews/`.

Usage:
    python build_ui_neon.py --masters-dir <masters-dir>
  (or set PINBALL_ART_MASTERS environment variable)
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
NEON_EXPORT = HERE / "export"
UI_ROOT = HERE.parent.parent / "interface"
UI_EXPORT = UI_ROOT / "export"
SKIN_EXPORT = UI_EXPORT / "neon_monster_jam"
PREVIEWS_DIR = HERE / "previews"
LAYOUT = json.loads((HERE / "layout.json").read_text(encoding="utf-8"))
PF_AR = float(LAYOUT["units"]["width"]) / float(LAYOUT["units"]["height"])  # 576 / 980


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
    assert len(out) < 16 * 1024 * 1024, f"{path.name} exceeds 16 MB"
    path.write_bytes(bytes(out))


def trim_alpha(im: Image.Image, thresh: int = 16, pad: int = 6) -> Image.Image:
    im = clean_alpha(im, thresh=10)
    a = np.asarray(im)[..., 3]
    ys, xs = np.nonzero(a > thresh)
    if not len(xs):
        return im
    sub = im.crop((int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1))
    c = Image.new("RGBA", (sub.width + pad * 2, sub.height + pad * 2), (0, 0, 0, 0))
    c.alpha_composite(sub, (pad, pad))
    return clean_alpha(c)


def trim_group_locked(imgs: list, thresh: int = 16, pad: int = 6):
    rgba = [clean_alpha(im, thresh=10) for im in imgs]
    w, h = rgba[0].size
    rgba = [im if im.size == (w, h) else im.resize((w, h), Image.Resampling.LANCZOS) for im in rgba]
    mask = np.zeros((h, w), dtype=bool)
    for im in rgba:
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


def load_shared_fonts_and_jewels():
    meta = json.loads((UI_EXPORT / "glyphs_metrics.json").read_text(encoding="utf-8"))
    fonts = {}
    for fk, fd in meta["fonts"].items():
        atlas = Image.open(UI_EXPORT / fd["file"]).convert("RGBA")
        gmap = {}
        for ch, gm in fd["glyphs"].items():
            gmap[ch] = (atlas.crop((gm["x"], gm["y"], gm["x"] + gm["w"], gm["y"] + gm["h"])), gm["yOffset"], gm["advance"])
        fonts[fk] = (fd["lineHeight"], fd["spaceAdvance"], gmap)
    jw_sheet = Image.open(UI_EXPORT / "hud_jewels.png").convert("RGBA")
    jewels = [jw_sheet.crop((i * 128, 0, (i + 1) * 128, 128)) for i in range(6)]
    return fonts, jewels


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


def render_glyph_string(fonts: dict, font_key: str, text: str, target_h: int,
                        max_w: int = None, tracking_px: int = 2, tint_rgb=None, glow_rgba=None) -> Image.Image:
    line_h, space_adv, glyph_map = fonts[font_key]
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
    sf = Image.new("RGBA", sh.size, (2, 4, 16, 190))
    sf.putalpha(sa)
    paste_centered(canvas, sf.filter(ImageFilter.GaussianBlur(radius=10)), cx, cy)
    paste_centered(canvas, im, cx, cy)


def export_neon_skin(masters_ui: Path, jewels: list):
    SKIN_EXPORT.mkdir(parents=True, exist_ok=True)
    assets = {"hud_jewels": jewels}

    hs = trim_alpha(Image.open(masters_ui / "hud_strip.png")).resize((1920, 244), Image.Resampling.LANCZOS)
    save_stripped_png(hs, SKIN_EXPORT / "hud_strip.png", verify_corners=True)
    assets["hud_strip"] = hs

    hd = trim_alpha(Image.open(masters_ui / "hud_deck.png"))
    hd = hd.resize((1600, int(round(1600 * hd.height / hd.width))), Image.Resampling.LANCZOS)
    save_stripped_png(hd, SKIN_EXPORT / "hud_deck.png", verify_corners=True)
    assets["hud_deck"] = hd

    hp = trim_alpha(Image.open(masters_ui / "hud_panel.png"))
    hp = hp.resize((1040, int(round(1040 * hp.height / hp.width))), Image.Resampling.LANCZOS)
    save_stripped_png(hp, SKIN_EXPORT / "hud_panel.png", verify_corners=True)
    assets["hud_panel"] = hp

    for cname, target_w in [
        ("ctrl_flip_left", 720), ("ctrl_flip_right", 720), ("ctrl_launch", 512),
        ("ctrl_nudge_left", 384), ("ctrl_nudge_right", 384), ("ctrl_pause", 320),
    ]:
        im_n, im_p = trim_group_locked([
            Image.open(masters_ui / f"{cname}_normal.png"),
            Image.open(masters_ui / f"{cname}_pressed.png"),
        ])
        th = int(round(target_w * im_n.height / im_n.width))
        im_n, im_p = im_n.resize((target_w, th), Image.Resampling.LANCZOS), im_p.resize((target_w, th), Image.Resampling.LANCZOS)
        save_stripped_png(im_n, SKIN_EXPORT / f"{cname}_normal.png", verify_corners=True)
        save_stripped_png(im_p, SKIN_EXPORT / f"{cname}_pressed.png", verify_corners=True)
        assets[f"{cname}_normal"], assets[f"{cname}_pressed"] = im_n, im_p
    print("Exported Voltage Fang Festival UI skin (15 RGBA PNGs) into tools/art/interface/export/neon_monster_jam/")
    return assets


def clamp_touch_rect(cx_pt, cy_pt, w_pt, h_pt, ux0, uy0, ux1, uy1, screen_w, screen_h, is_ipad):
    tw, th = max(44.0, w_pt), max(44.0, h_pt)
    x0 = max(ux0, min(ux1 - tw, cx_pt - tw / 2.0))
    y0 = max(uy0, min(uy1 - th, cy_pt - th / 2.0))
    if is_ipad:
        if y0 + th > screen_h - 32.0:
            if x0 < 32.0:
                if (screen_h - 32.0) - th >= uy0 and (y0 + th - (screen_h - 32.0)) <= (32.0 - x0):
                    y0 = (screen_h - 32.0) - th
                else:
                    x0 = 32.5
            if x0 + tw > screen_w - 32.0:
                if (screen_h - 32.0) - th >= uy0 and (y0 + th - (screen_h - 32.0)) <= (x0 + tw - (screen_w - 32.0)):
                    y0 = (screen_h - 32.0) - th
                else:
                    x0 = (screen_w - 32.5) - tw
        x0 = max(ux0, min(ux1 - tw, x0))
        y0 = max(uy0, min(uy1 - th, y0))
    return [round(x0, 2), round(y0, 2), round(tw, 2), round(th, 2)]


def compute_layout(w_pt, h_pt, scale, safe, assets, is_ipad=False, keyboard_only=False):
    W_px, H_px = w_pt * scale, h_pt * scale
    ux0_pt, uy0_pt = float(safe["left"]), float(safe["top"])
    ux1_pt, uy1_pt = float(w_pt - safe["right"]), float(h_pt - safe["bottom"])
    uw_pt, uh_pt = ux1_pt - ux0_pt, uy1_pt - uy0_pt
    flip_ar = assets["ctrl_flip_left_normal"].height / assets["ctrl_flip_left_normal"].width
    panel_ar = assets["hud_panel"].width / assets["hud_panel"].height

    def mk_ctrl(cx_pt, cy_pt, art_w_pt, art_h_pt, min_tw_pt, min_th_pt, angle_deg=0.0):
        trect = clamp_touch_rect(cx_pt, cy_pt, max(min_tw_pt, art_w_pt), max(min_th_pt, art_h_pt),
                                 ux0_pt, uy0_pt, ux1_pt, uy1_pt, float(w_pt), float(h_pt), is_ipad)
        return {
            "artCenterPx": [int(round(cx_pt * scale)), int(round(cy_pt * scale))],
            "artSizePx": [int(round(art_w_pt * scale)), int(round(art_h_pt * scale))],
            "artSizePt": [round(art_w_pt, 2), round(art_h_pt, 2)],
            "angleDeg": angle_deg,
            "touchRectPt": trect,
        }

    if keyboard_only or (uw_pt / uh_pt >= 1.05):
        pf_h_pt = uh_pt * 0.98
        pf_w_pt = pf_h_pt * PF_AR
        pf_y_pt = uy0_pt + (uh_pt - pf_h_pt) / 2.0
        if keyboard_only:
            panel_h_pt = uh_pt * 0.88
            panel_w_pt = panel_h_pt * panel_ar
            gap_pt = 32.0
            pf_x_pt = ux0_pt + (uw_pt - (pf_w_pt + gap_pt + panel_w_pt)) / 2.0
            panel_x_pt = pf_x_pt + pf_w_pt + gap_pt
            panel_y_pt = uy0_pt + (uh_pt - panel_h_pt) / 2.0
        else:
            left_wing_pt = min(176.0, max(134.0, (uw_pt - pf_w_pt) * 0.34))
            pf_x_pt = ux0_pt + left_wing_pt
            right_avail_pt = ux1_pt - (pf_x_pt + pf_w_pt) - 10.0
            panel_h_pt = min(uh_pt * 0.80, (right_avail_pt - 12.0) / panel_ar)
            panel_w_pt = panel_h_pt * panel_ar
            panel_x_pt = pf_x_pt + pf_w_pt + max(8.0, (right_avail_pt - panel_w_pt) / 2.0)
            panel_y_pt = uy0_pt + 6.0

        def pbay(x0f, y0f, wf, hf):
            bx, by, bw, bh = panel_x_pt + panel_w_pt * x0f, panel_y_pt + panel_h_pt * y0f, panel_w_pt * wf, panel_h_pt * hf
            return [int(round(bx * scale)), int(round(by * scale)), int(round(bw * scale)), int(round(bh * scale))], [round(bx, 2), round(by, 2), round(bw, 2), round(bh, 2)]

        sb_px, sb_pt = pbay(0.305, 0.184, 0.390, 0.106)
        bb_px, bb_pt = pbay(0.275, 0.382, 0.450, 0.074)
        mb_px, mb_pt = pbay(0.315, 0.556, 0.370, 0.082)
        ob_px, ob_pt = pbay(0.315, 0.642, 0.370, 0.056)
        layout = {
            "mode": "desktop_keyboard" if keyboard_only else "landscape_side_panel",
            "canvasPt": [w_pt, h_pt], "canvasPx": [W_px, H_px], "scaleFactor": scale, "safeInsetsPt": safe,
            "playfieldRectPx": [int(round(pf_x_pt * scale)), int(round(pf_y_pt * scale)), int(round(pf_w_pt * scale)), int(round(pf_h_pt * scale))],
            "playfieldRectPt": [round(pf_x_pt, 2), round(pf_y_pt, 2), round(pf_w_pt, 2), round(pf_h_pt, 2)],
            "hudPanel": {
                "rectPx": [int(round(panel_x_pt * scale)), int(round(panel_y_pt * scale)), int(round(panel_w_pt * scale)), int(round(panel_h_pt * scale))],
                "scoreBayPx": sb_px, "scoreBayPt": sb_pt, "statusBayPx": bb_px, "statusBayPt": bb_pt,
                "modeBayPx": mb_px, "modeBayPt": mb_pt, "missionBayPx": ob_px, "missionBayPt": ob_pt,
                "jewelCentersPx": [[int(round((panel_x_pt + panel_w_pt * xf) * scale)), int(round((panel_y_pt + panel_h_pt * 0.720) * scale))] for xf in [0.358, 0.415, 0.472, 0.528, 0.585, 0.642]],
            },
            "controls": {},
        }
        if keyboard_only:
            layout["keyboardBindings"] = {"flip_left": ["Z", "LeftShift"], "flip_right": ["/", "RightShift"], "launch": ["Space", "Enter"], "nudge_left": ["X"], "nudge_right": ["."], "pause": ["Escape", "P"]}
            return layout

        fl_w_pt = min(148.0, max(116.0, left_wing_pt * 0.84))
        fl_h_pt = fl_w_pt * flip_ar
        nd_pt = min(72.0, max(52.0, left_wing_pt * 0.44))
        ln_d_pt = max(50.0, panel_w_pt * 0.275)
        pa_d_pt = max(44.0, panel_w_pt * 0.215)
        bottom_pad = 44.0 if is_ipad else 16.0
        fl_cy_pt = uy1_pt - max(fl_h_pt / 2.0 + bottom_pad, uh_pt * 0.11)
        fl_cx_pt = ux0_pt + max(left_wing_pt * 0.52, fl_w_pt * 0.52 + (36.0 if is_ipad else 8.0))
        nl_cy_pt = fl_cy_pt - fl_h_pt * 0.62 - nd_pt * 0.62 - 12.0
        fr_cx_pt = ux1_pt - max(fl_w_pt * 0.54 + (36.0 if is_ipad else 12.0), right_avail_pt * 0.30)
        nr_cx_pt = max(pf_x_pt + pf_w_pt + nd_pt * 0.58 + 10.0, fr_cx_pt - fl_w_pt * 0.58 - nd_pt * 0.56 - 14.0)
        layout["controls"] = {
            "flip_left":   mk_ctrl(fl_cx_pt, fl_cy_pt, fl_w_pt, fl_h_pt, 100.0, 68.0, angle_deg=12.0),
            "nudge_left":  mk_ctrl(fl_cx_pt, nl_cy_pt, nd_pt,   nd_pt,   54.0,  54.0),
            "flip_right":  mk_ctrl(fr_cx_pt, fl_cy_pt, fl_w_pt, fl_h_pt, 100.0, 68.0, angle_deg=-12.0),
            "nudge_right": mk_ctrl(nr_cx_pt, fl_cy_pt, nd_pt,   nd_pt,   54.0,  54.0),
            "launch":      mk_ctrl(panel_x_pt + panel_w_pt * 0.375, panel_y_pt + panel_h_pt * 0.878, ln_d_pt, ln_d_pt, 56.0, 56.0),
            "pause":       mk_ctrl(panel_x_pt + panel_w_pt * 0.665, panel_y_pt + panel_h_pt * 0.878, pa_d_pt, pa_d_pt, 48.0, 48.0),
        }
        return layout

    strip_w_pt = min(uw_pt, 620.0 if uw_pt > 660.0 else uw_pt)
    strip_h_pt = max(46.0, min(64.0, strip_w_pt / 7.85))
    strip_x_pt = ux0_pt + (uw_pt - strip_w_pt) / 2.0
    strip_y_pt = uy0_pt
    gap_pt = 4.0

    def mk_strip_meta():
        sb = [strip_x_pt + strip_w_pt * 0.095, strip_y_pt + strip_h_pt * 0.24, strip_w_pt * 0.475, strip_h_pt * 0.52]
        st = [strip_x_pt + strip_w_pt * 0.640, strip_y_pt + strip_h_pt * 0.24, strip_w_pt * 0.195, strip_h_pt * 0.52]
        return {
            "rectPx": [int(round(strip_x_pt * scale)), int(round(strip_y_pt * scale)), int(round(strip_w_pt * scale)), int(round(strip_h_pt * scale))],
            "scoreBayPx": [int(round(v * scale)) for v in sb], "scoreBayPt": [round(v, 2) for v in sb],
            "statusBayPx": [int(round(v * scale)) for v in st], "statusBayPt": [round(v, 2) for v in st],
        }

    pa_d_pt = max(42.0, strip_h_pt * 0.64)
    pa_cx_pt = strip_x_pt + strip_w_pt * 0.903
    pa_cy_pt = strip_y_pt + strip_h_pt * 0.500
    avail_h_pt = uh_pt - strip_h_pt - gap_pt

    if uw_pt / uh_pt >= 0.62:
        # iPad Portrait (`ipad_portrait_docked`): slim top strip + huge playfield + clean 5-well bottom dock (ZERO overlap & clear of 32pt iPad corners!)
        dock_w_pt = min(uw_pt - 72.0, 560.0)
        dock_h_pt = min(132.0, dock_w_pt * (assets["hud_deck"].height / assets["hud_deck"].width))
        dock_x_pt = ux0_pt + (uw_pt - dock_w_pt) / 2.0
        dock_y_pt = min(uy1_pt - dock_h_pt - 8.0, h_pt - 34.0 - dock_h_pt)
        pf_avail_h = dock_y_pt - (strip_y_pt + strip_h_pt + gap_pt) - 6.0
        pf_h_pt = pf_avail_h
        pf_w_pt = pf_h_pt * PF_AR
        if pf_w_pt > uw_pt * 0.92:
            pf_w_pt = uw_pt * 0.92
            pf_h_pt = pf_w_pt / PF_AR
        pf_x_pt = ux0_pt + (uw_pt - pf_w_pt) / 2.0
        pf_y_pt = strip_y_pt + strip_h_pt + gap_pt + (pf_avail_h - pf_h_pt) * 0.5
        fl_w_pt = dock_w_pt * 0.255
        fl_h_pt = fl_w_pt * flip_ar
        nd_pt = dock_h_pt * 0.40
        ln_d_pt = dock_h_pt * 0.64
        return {
            "mode": "ipad_portrait_docked",
            "canvasPt": [w_pt, h_pt], "canvasPx": [W_px, H_px], "scaleFactor": scale, "safeInsetsPt": safe,
            "playfieldRectPx": [int(round(pf_x_pt * scale)), int(round(pf_y_pt * scale)), int(round(pf_w_pt * scale)), int(round(pf_h_pt * scale))],
            "playfieldRectPt": [round(pf_x_pt, 2), round(pf_y_pt, 2), round(pf_w_pt, 2), round(pf_h_pt, 2)],
            "hudStrip": mk_strip_meta(),
            "hudDeck": {"rectPx": [int(round(dock_x_pt * scale)), int(round(dock_y_pt * scale)), int(round(dock_w_pt * scale)), int(round(dock_h_pt * scale))]},
            "controls": {
                "pause":       mk_ctrl(pa_cx_pt, pa_cy_pt, pa_d_pt, pa_d_pt, 48.0,  48.0),
                "flip_left":   mk_ctrl(dock_x_pt + dock_w_pt * 0.165, dock_y_pt + dock_h_pt * 0.54, fl_w_pt, fl_h_pt, 118.0, 68.0, angle_deg=21.0),
                "flip_right":  mk_ctrl(dock_x_pt + dock_w_pt * 0.835, dock_y_pt + dock_h_pt * 0.54, fl_w_pt, fl_h_pt, 118.0, 68.0, angle_deg=-21.0),
                "nudge_left":  mk_ctrl(dock_x_pt + dock_w_pt * 0.278, dock_y_pt + dock_h_pt * 0.31, nd_pt,   nd_pt,   48.0,  48.0),
                "nudge_right": mk_ctrl(dock_x_pt + dock_w_pt * 0.722, dock_y_pt + dock_h_pt * 0.31, nd_pt,   nd_pt,   48.0,  48.0),
                "launch":      mk_ctrl(dock_x_pt + dock_w_pt * 0.500, dock_y_pt + dock_h_pt * 0.50, ln_d_pt, ln_d_pt, 64.0,  64.0),
            },
        }

    # All Portrait Phones & iPad Split View: 100% NON-OVERLAPPING 5-well bottom `hud_deck.png`!
    deck_ar = assets["hud_deck"].height / assets["hud_deck"].width
    dock_w_pt = uw_pt - (66.0 if is_ipad else 0.0)
    dock_x_pt = ux0_pt + (uw_pt - dock_w_pt) / 2.0
    dock_h_pt = max(86.0, min(122.0, dock_w_pt * deck_ar))
    dock_y_pt = uy1_pt - dock_h_pt - (14.0 if is_ipad else 0.0)
    if is_ipad and dock_y_pt + dock_h_pt > h_pt - 33.0:
        dock_y_pt = h_pt - 33.0 - dock_h_pt
    pf_avail_h = dock_y_pt - (strip_y_pt + strip_h_pt + gap_pt) - 4.0
    pf_w_pt = uw_pt
    pf_h_pt = pf_w_pt / PF_AR
    if pf_h_pt > pf_avail_h:
        pf_h_pt = pf_avail_h
        pf_w_pt = pf_h_pt * PF_AR
    pf_x_pt = ux0_pt + (uw_pt - pf_w_pt) / 2.0
    pf_y_pt = strip_y_pt + strip_h_pt + gap_pt + (pf_avail_h - pf_h_pt) * 0.5
    fl_w_pt = dock_w_pt * 0.255
    fl_h_pt = fl_w_pt * flip_ar
    nd_pt = max(36.0, dock_h_pt * 0.39)
    ln_d_pt = max(52.0, dock_h_pt * 0.62)
    pmode = "portrait_compact_docked" if pf_w_pt < uw_pt * 0.97 else "portrait_docked"
    return {
        "mode": pmode,
        "canvasPt": [w_pt, h_pt], "canvasPx": [W_px, H_px], "scaleFactor": scale, "safeInsetsPt": safe,
        "playfieldRectPx": [int(round(pf_x_pt * scale)), int(round(pf_y_pt * scale)), int(round(pf_w_pt * scale)), int(round(pf_h_pt * scale))],
        "playfieldRectPt": [round(pf_x_pt, 2), round(pf_y_pt, 2), round(pf_w_pt, 2), round(pf_h_pt, 2)],
        "hudStrip": mk_strip_meta(),
        "hudDeck": {"rectPx": [int(round(dock_x_pt * scale)), int(round(dock_y_pt * scale)), int(round(dock_w_pt * scale)), int(round(dock_h_pt * scale))]},
        "controls": {
            "pause":       mk_ctrl(pa_cx_pt, pa_cy_pt, pa_d_pt, pa_d_pt, 46.0,  46.0),
            "flip_left":   mk_ctrl(dock_x_pt + dock_w_pt * 0.165, dock_y_pt + dock_h_pt * 0.54, fl_w_pt, fl_h_pt, 100.0, 58.0, angle_deg=21.0),
            "flip_right":  mk_ctrl(dock_x_pt + dock_w_pt * 0.835, dock_y_pt + dock_h_pt * 0.54, fl_w_pt, fl_h_pt, 100.0, 58.0, angle_deg=-21.0),
            "nudge_left":  mk_ctrl(dock_x_pt + dock_w_pt * 0.278, dock_y_pt + dock_h_pt * 0.31, nd_pt,   nd_pt,   44.0,  44.0),
            "nudge_right": mk_ctrl(dock_x_pt + dock_w_pt * 0.722, dock_y_pt + dock_h_pt * 0.31, nd_pt,   nd_pt,   44.0,  44.0),
            "launch":      mk_ctrl(dock_x_pt + dock_w_pt * 0.500, dock_y_pt + dock_h_pt * 0.50, ln_d_pt, ln_d_pt, 56.0,  56.0),
        },
    }


def render_gameplay_screen(spec: dict, assets: dict, fonts: dict, table_mid: Image.Image, surround_im: Image.Image) -> Image.Image:
    W_px, H_px = spec["canvasPx"]
    canvas = center_crop_resize(surround_im.convert("RGB"), W_px, H_px).convert("RGBA")
    px, py, pw, ph = spec["playfieldRectPx"]
    t_res = table_mid.resize((pw, ph), Image.Resampling.LANCZOS).convert("RGBA")
    # Soft dark silhouette drop shadow so the transparent-exterior Flying-V cabinet pops over the festival surround!
    pad = max(12, int(round(pw * 0.022)))
    sh = Image.new("RGBA", (pw + pad * 2, ph + pad * 2), (0, 0, 0, 0))
    sa = Image.new("L", sh.size, 0)
    sa.paste(t_res.split()[3], (pad + max(2, pad // 6), pad + max(4, pad // 3)))
    sa_s = Image.fromarray(np.clip(np.asarray(sa, np.float32) * 0.72, 0, 255).astype(np.uint8), "L")
    sf = Image.new("RGBA", sh.size, (3, 2, 12, 255))
    sf.putalpha(sa_s)
    sf = sf.filter(ImageFilter.GaussianBlur(radius=max(6, pad // 2)))
    # Clip shadow cleanly within canvas bounds via paste/crop
    sx0, sy0 = px - pad, py - pad
    cx0, cy0 = max(0, sx0), max(0, sy0)
    cx1, cy1 = min(W_px, sx0 + sf.width), min(H_px, sy0 + sf.height)
    if cx1 > cx0 and cy1 > cy0:
        canvas.alpha_composite(sf.crop((cx0 - sx0, cy0 - sy0, cx1 - sx0, cy1 - sy0)), (cx0, cy0))
    canvas.alpha_composite(t_res, (px, py))

    mode = spec["mode"]
    score_str, ball_str, mode_str, combo_str = "64,280,500", "BALL 2 6X", "FULL BAND LIVE!", "4-WAY SHRED +1.8M"
    if mode in ("portrait_docked", "portrait_compact_docked", "ipad_portrait_docked"):
        sx, sy, sw, sh = spec["hudStrip"]["rectPx"]
        strip = assets["hud_strip"].resize((sw, sh), Image.Resampling.LANCZOS).copy()
        # Vertically & horizontally centered inside the exact inner dark-glass bays of `hud_strip.png`!
        paste_centered(strip, render_glyph_string(fonts, "score_gold", score_str, int(round(sh * 0.36)), max_w=int(round(sw * 0.42)), glow_rgba=(255, 220, 40, 115)), sw * 0.332, sh * 0.500)
        paste_centered(strip, render_glyph_string(fonts, "arcade_cyan", ball_str, int(round(sh * 0.22)), max_w=int(round(sw * 0.158)), tint_rgb=(255, 115, 150), glow_rgba=(255, 30, 60, 105)), sw * 0.736, sh * 0.500)
        pa_d = max(18, int(round(sh * 0.60)))
        paste_centered(strip, assets["ctrl_pause_normal"].resize((pa_d, pa_d), Image.Resampling.LANCZOS), sw * 0.903, sh * 0.500)
        canvas.alpha_composite(strip, (sx, sy))
        if "hudDeck" in spec:
            dx, dy, dw, dh = spec["hudDeck"]["rectPx"]
            canvas.alpha_composite(assets["hud_deck"].resize((dw, dh), Image.Resampling.LANCZOS), (dx, dy))
        for cname in ["nudge_left", "nudge_right", "flip_left", "flip_right", "launch"]:
            cs = spec["controls"][cname]
            im = assets[f"ctrl_{cname}_normal"].resize(tuple(cs["artSizePx"]), Image.Resampling.LANCZOS)
            if cs["angleDeg"] != 0.0:
                im = im.rotate(-cs["angleDeg"], resample=Image.Resampling.BICUBIC, expand=True)
            paste_with_shadow(canvas, im, cs["artCenterPx"][0], cs["artCenterPx"][1])
    else:
        kx, ky, kw, kh = spec["hudPanel"]["rectPx"]
        kb = (mode == "desktop_keyboard")
        panel = assets["hud_panel"].resize((kw, kh), Image.Resampling.LANCZOS).copy()
        # Top Blue Score Bay (`x=0.305..0.695`, `y=0.184..0.290`) — cleanly centered with wide horizontal & vertical margins!
        paste_centered(panel, render_glyph_string(fonts, "arcade_cyan", "SCORE", max(10, int(round(kh * 0.018))), max_w=int(kw * 0.31), glow_rgba=(0, 180, 255, 105)), kw * 0.50, kh * 0.206)
        paste_centered(panel, render_glyph_string(fonts, "score_gold", score_str, max(15, int(round(kh * 0.042))), max_w=int(kw * 0.34), glow_rgba=(255, 220, 40, 120)), kw * 0.50, kh * 0.252)
        # Middle Crimson Status Bay (`x=0.275..0.725`, `y=0.382..0.456`)
        paste_centered(panel, render_glyph_string(fonts, "arcade_cyan", ball_str, max(11, int(round(kh * 0.027))), max_w=int(kw * 0.36), tint_rgb=(255, 115, 150), glow_rgba=(255, 30, 60, 105)), kw * 0.50, kh * 0.419)
        # Lower Purple Mode / Mission / Combo / Jewels Bay (`x=0.315..0.685`, `y=0.548..0.754`) — evenly spaced vertically with generous side margins!
        paste_centered(panel, render_glyph_string(fonts, "arcade_cyan", mode_str, max(10, int(round(kh * 0.021))), max_w=int(kw * 0.305), tint_rgb=(255, 236, 75), glow_rgba=(255, 220, 20, 110)), kw * 0.50, kh * 0.578)
        paste_centered(panel, render_glyph_string(fonts, "arcade_cyan", "BAND 3/4  SOLOS", max(9, int(round(kh * 0.017))), max_w=int(kw * 0.295), glow_rgba=(0, 180, 255, 95)), kw * 0.50, kh * 0.618)
        paste_centered(panel, render_glyph_string(fonts, "arcade_cyan", combo_str, max(9, int(round(kh * 0.019))), max_w=int(kw * 0.305), tint_rgb=(205, 155, 255), glow_rgba=(150, 50, 255, 105)), kw * 0.50, kh * 0.666)
        jw_d = max(8, int(round(kw * 0.046)))
        for xf, st in zip([0.358, 0.415, 0.472, 0.528, 0.585, 0.642], [1, 1, 2, 4, 5, 0]):
            paste_centered(panel, assets["hud_jewels"][st].resize((jw_d, jw_d), Image.Resampling.LANCZOS), kw * xf, kh * 0.720)
        if not kb:
            ln_d, pa_d = int(round(kw * 0.275)), int(round(kw * 0.215))
            paste_centered(panel, assets["ctrl_launch_normal"].resize((ln_d, ln_d), Image.Resampling.LANCZOS), kw * 0.375, kh * 0.878)
            paste_centered(panel, assets["ctrl_pause_normal"].resize((pa_d, pa_d), Image.Resampling.LANCZOS), kw * 0.665, kh * 0.878)
        else:
            # Desktop Mac/Linux: recessed dark smoked-glass key-help bezel completely shields key legends from hardware vents/latches!
            overlay = Image.new("RGBA", panel.size, (0, 0, 0, 0))
            dr = ImageDraw.Draw(overlay, "RGBA")
            bx0, by0, bx1, by1 = int(round(kw * 0.195)), int(round(kh * 0.816)), int(round(kw * 0.805)), int(round(kh * 0.938))
            dr.rounded_rectangle([bx0, by0, bx1, by1], radius=10, fill=(7, 10, 24, 244), outline=(120, 134, 160, 255), width=3)
            dr.rounded_rectangle([bx0 + 4, by0 + 4, bx1 - 4, by1 - 4], radius=7, outline=(0, 195, 255, 210), width=2)
            panel.alpha_composite(overlay)
            kb_lines = [
                "[Z] / [/]  FLIPPERS",
                "[SPACE]  LAUNCH",
                "[X]  NUDGE LEFT",
                "[.]  NUDGE RIGHT",
                "[ESC] / [P]  PAUSE",
            ]
            for i, line in enumerate(kb_lines):
                paste_centered(
                    panel,
                    render_glyph_string(fonts, "body_ice", line, max(10, int(round(kh * 0.0155))), max_w=int(kw * 0.52), glow_rgba=(0, 180, 255, 85)),
                    kw * 0.50,
                    kh * (0.836 + i * 0.0205),
                )
        canvas.alpha_composite(panel, (kx, ky))
        if not kb:
            for cname in ["flip_left", "nudge_left", "flip_right", "nudge_right"]:
                cs = spec["controls"][cname]
                im = assets[f"ctrl_{cname}_normal"].resize(tuple(cs["artSizePx"]), Image.Resampling.LANCZOS)
                if cs["angleDeg"] != 0.0:
                    im = im.rotate(-cs["angleDeg"], resample=Image.Resampling.BICUBIC, expand=True)
                paste_with_shadow(canvas, im, cs["artCenterPx"][0], cs["artCenterPx"][1])
    return canvas.convert("RGB")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--masters-dir", default=None, help="Path to external art masters root directory")
    args = ap.parse_args()
    root = resolve_masters_root(args.masters_dir)
    fonts, jewels = load_shared_fonts_and_jewels()
    assets = export_neon_skin(root / "interface" / "neon_monster_jam", jewels)

    table_mid = Image.open(HERE / "preview_midgame_up.png").convert("RGBA")
    sur_ip = Image.open(NEON_EXPORT / "surround_iphone.png").convert("RGB")
    sur_ipad_p = Image.open(NEON_EXPORT / "surround_ipad.png").convert("RGB")
    sur_ipad_l = Image.open(NEON_EXPORT / "surround_ipad_landscape.png").convert("RGB")
    sur_mac = Image.open(NEON_EXPORT / "surround_mac.png").convert("RGB")

    # ALL 12 EXACT MEASURED DEVICE SCREENS FROM BRIEF!
    screen_defs = [
        ("iphone_se",         375,  667,  2, {"top": 20, "bottom": 0,  "left": 0,  "right": 0},  False, False, sur_ip),
        ("iphone_15",         393,  852,  3, {"top": 59, "bottom": 34, "left": 0,  "right": 0},  False, False, sur_ip),
        ("iphone_16_pro",     402,  874,  3, {"top": 62, "bottom": 34, "left": 0,  "right": 0},  False, False, sur_ip),
        ("iphone_16_pro_max", 440,  956,  3, {"top": 62, "bottom": 34, "left": 0,  "right": 0},  False, False, sur_ip),
        ("iphone_duo_outer",  466,  678,  3, {"top": 0,  "bottom": 34, "left": 0,  "right": 84}, False, False, sur_ip),
        ("iphone_duo_inner",  951,  669,  3, {"top": 0,  "bottom": 0,  "left": 0,  "right": 0},  False, False, sur_ipad_l),
        ("ipad_11_portrait",  834,  1194, 2, {"top": 24, "bottom": 20, "left": 0,  "right": 0},  True,  False, sur_ipad_p),
        ("ipad_11_landscape", 1194, 834,  2, {"top": 24, "bottom": 20, "left": 0,  "right": 0},  True,  False, sur_ipad_l),
        ("ipad_13_portrait",  1024, 1366, 2, {"top": 24, "bottom": 20, "left": 0,  "right": 0},  True,  False, sur_ipad_p),
        ("ipad_13_landscape", 1366, 1024, 2, {"top": 24, "bottom": 20, "left": 0,  "right": 0},  True,  False, sur_ipad_l),
        ("ipad_split_view",   507,  1024, 2, {"top": 24, "bottom": 20, "left": 0,  "right": 0},  True,  False, sur_ipad_p),
        ("desktop_mac_linux", 1280, 960,  1, {"top": 12, "bottom": 12, "left": 12, "right": 12}, False, True,  sur_mac),
    ]

    PREVIEWS_DIR.mkdir(parents=True, exist_ok=True)
    layouts = {}
    print("Voltage Fang Festival 12-screen coverage & validation report (576x980):")
    for sname, w_pt, h_pt, sc, safe, is_ipad, kb, sur in screen_defs:
        ls = compute_layout(w_pt, h_pt, sc, safe, assets, is_ipad=is_ipad, keyboard_only=kb)
        layouts[sname] = ls
        uw, uh = w_pt - safe["left"] - safe["right"], h_pt - safe["top"] - safe["bottom"]
        _, _, pw, ph = ls["playfieldRectPt"]
        for cname, cs in ls["controls"].items():
            tx, ty, tw, th = cs["touchRectPt"]
            assert tw >= 44.0 and th >= 44.0, f"{sname}.{cname} touch {tw}x{th}pt < 44pt"
            assert tx >= safe["left"] - 0.5 and tx + tw <= w_pt - safe["right"] + 0.5, f"{sname}.{cname} X safe violation"
            assert ty >= safe["top"] - 0.5 and ty + th <= h_pt - safe["bottom"] + 0.5, f"{sname}.{cname} Y safe violation"
            if is_ipad:
                in_bl = (tx < 32.0) and (ty + th > h_pt - 32.0)
                in_br = (tx + tw > w_pt - 32.0) and (ty + th > h_pt - 32.0)
                assert not (in_bl or in_br), f"iPadOS 32x32 corner violation on {sname}.{cname}: {cs['touchRectPt']}"
        img = render_gameplay_screen(ls, assets, fonts, table_mid, sur)
        save_stripped_png(img, PREVIEWS_DIR / f"preview_{sname}.png")
        print(f"  {sname:18s} [{ls['mode']:24s}] table={pw:5.0f}x{ph:5.0f}pt -> W:{pw/uw*100:4.0f}% H:{ph/uh*100:4.0f}% Area:{(pw*ph)/(uw*uh)*100:4.0f}%")

    ui_neon = {
        "schemaVersion": "5.3",
        "tableId": "neon_monster_jam",
        "title": "Voltage Fang Festival",
        "artDirection": "Voltage Fang Festival Road-Case & Guitar-Amp Hardware Skin (Slim Top LED Status Bar + Zero-Overlap 5-Well Control Deck)",
        "glyphMetrics": "export/glyphs_metrics.json",
        "responsiveRules": {
            "tableScaling": "Scale evenly by layout.json units.width / units.height (576 / 980) inside playfieldRectPt.",
            "minTouchTargetPt": 44.0,
            "simultaneousFlippersRequired": True,
            "ipadCornerKeepoutPt": {"bottomLeft": [32, 32], "bottomRight": [32, 32]},
            "hudStripBaysNorm": {"score": [0.095, 0.24, 0.475, 0.52], "status": [0.640, 0.24, 0.195, 0.52], "pauseCenter": [0.903, 0.500]},
            "hudPanelBaysNorm": {"score": [0.305, 0.184, 0.390, 0.106], "status": [0.275, 0.382, 0.450, 0.074], "mode": [0.315, 0.556, 0.370, 0.082], "mission": [0.315, 0.642, 0.370, 0.056]},
            "widePanelTextPlacement": {
                "line1YNorm": 0.597,
                "line2YNorm": 0.670,
                "ornamentalDividerKeepoutYNorm": None,
                "hasStatusBulbs": True,
                "statusBulbsYNorm": 0.720,
            },
        },
        "tableSkins": {
            "neon_monster_jam": {
                "hudStrip": "export/neon_monster_jam/hud_strip.png",
                "hudDeck": "export/neon_monster_jam/hud_deck.png",
                "hudPanel": "export/neon_monster_jam/hud_panel.png",
                "controls": {
                    k: {"normal": f"export/neon_monster_jam/ctrl_{k}_normal.png", "pressed": f"export/neon_monster_jam/ctrl_{k}_pressed.png"}
                    for k in ("flip_left", "flip_right", "launch", "nudge_left", "nudge_right", "pause")
                },
            }
        },
        "layouts": layouts,
    }
    (HERE / "ui_neon.json").write_text(json.dumps(ui_neon, indent=2) + "\n", encoding="utf-8")
    print("Wrote tools/art/tables/neon_monster_jam/ui_neon.json + ALL 12 mid-game screen previews in previews/!")


if __name__ == "__main__":
    main()
