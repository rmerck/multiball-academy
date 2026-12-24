#!/usr/bin/env python3
"""
Standalone 12-Screen Gameplay Preview Refresher for Abyss Carnival v5 (640 x 960, 2:3).
Reads exported `tools/art/interface/export/abyss_carnival/` + `tools/art/interface/ui.json` (READ-ONLY)
and composites ALL 12 device mid-game gameplay previews from the latest Abyss Carnival v5 table
into `tools/art/tables/abyss_carnival/previews/` AND refreshes the legacy Abyss gameplay previews
in `tools/art/interface/preview_gameplay_*.png` (ZERO writes to `ui.json` or `build_interface.py`).
"""
import io
import json
import struct
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter

HERE = Path(__file__).resolve().parent
IFACE_DIR = HERE.parent.parent / "interface"
IFACE_EXPORT = IFACE_DIR / "export"
SKIN_EXPORT = IFACE_EXPORT / "abyss_carnival"
PREVIEWS_DIR = HERE / "previews"


def save_stripped_png(im: Image.Image, path: Path):
    if im.mode not in ("RGB", "L"): im = im.convert("RGB")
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
        loaded[fk] = (fm["lineHeight"], fm["spaceAdvance"], {ch: (atlas.crop((g["x"], g["y"], g["x"]+g["w"], g["y"]+g["h"])), g["yOffset"], g["advance"]) for ch, g in fm["glyphs"].items()})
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
    sh = Image.new("RGBA", out.size, (3, 5, 18, 220)); sh.putalpha(sh_a)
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
    sf = Image.new("RGBA", sh.size, (2, 4, 16, 190)); sf.putalpha(sa)
    paste_centered(canvas, sf.filter(ImageFilter.GaussianBlur(radius=9)), cx, cy)
    paste_centered(canvas, im, cx, cy)


def main():
    ui_doc = json.loads((IFACE_DIR / "ui.json").read_text(encoding="utf-8"))
    layouts = ui_doc["layouts"]
    fonts = load_fonts()
    assets = {
        "hud_strip": Image.open(SKIN_EXPORT / "hud_strip.png").convert("RGBA"),
        "hud_deck": Image.open(SKIN_EXPORT / "hud_deck.png").convert("RGBA"),
        "hud_panel": Image.open(SKIN_EXPORT / "hud_panel.png").convert("RGBA"),
    }
    for k in ("flip_left", "flip_right", "launch", "nudge_left", "nudge_right", "pause"):
        assets[f"ctrl_{k}_normal"] = Image.open(SKIN_EXPORT / f"ctrl_{k}_normal.png").convert("RGBA")
    jw_atlas = Image.open(IFACE_EXPORT / "hud_jewels.png").convert("RGBA")
    assets["hud_jewels"] = [jw_atlas.crop((i * 128, 0, (i + 1) * 128, 128)) for i in range(6)]

    table_mid = Image.open(HERE / "preview_midgame_up.png").convert("RGB")
    surs = {
        "iphone": Image.open(HERE / "export/surround_iphone.png").convert("RGB"),
        "ipad": Image.open(HERE / "export/surround_ipad.png").convert("RGB"),
        "ipad_land": Image.open(HERE / "export/surround_ipad_landscape.png").convert("RGB"),
        "mac": Image.open(HERE / "export/surround_mac.png").convert("RGB"),
    }
    legacy_map = {
        "iphone_16_pro_max": "preview_gameplay_iphone.png",
        "iphone_se": "preview_gameplay_iphone_se.png",
        "iphone_duo_outer": "preview_gameplay_duo_outer.png",
        "iphone_duo_inner": "preview_gameplay_duo_inner.png",
        "ipad_11_portrait": "preview_gameplay_ipad_11_port.png",
        "ipad_13_portrait": "preview_gameplay_ipad_portrait.png",
        "ipad_13_landscape": "preview_gameplay_ipad_landscape.png",
        "ipad_split_view": "preview_gameplay_ipad_split.png",
        "desktop_mac_linux": "preview_gameplay_desktop.png",
    }

    PREVIEWS_DIR.mkdir(parents=True, exist_ok=True)
    for name, spec in layouts.items():
        if name.startswith("title") or "playfieldRectPx" not in spec:
            continue
        W_px, H_px = spec["canvasPx"]
        sk = "mac" if "desktop" in name else ("ipad_land" if ("landscape" in name or "inner" in name) else ("ipad" if "ipad" in name else "iphone"))
        canvas = center_crop_resize(surs[sk], W_px, H_px).convert("RGBA")
        px, py, pw, ph = spec["playfieldRectPx"]
        canvas.alpha_composite(table_mid.resize((pw, ph), Image.Resampling.LANCZOS).convert("RGBA"), (px, py))
        if spec["mode"] in ("portrait_docked", "portrait_compact_overlay", "ipad_portrait_flanked"):
            sx, sy, sw, sh = spec["hudStrip"]["rectPx"]
            strip = assets["hud_strip"].resize((sw, sh), Image.Resampling.LANCZOS).copy()
            paste_centered(strip, render_glyphs(fonts, "score_gold", "48,925,400", int(round(sh*0.42)), int(round(sw*0.46)), glow_rgba=(255, 200, 50, 120)), sw*0.328, sh*0.585)
            paste_centered(strip, render_glyphs(fonts, "arcade_cyan", "BALL 2 3X", int(round(sh*0.25)), int(round(sw*0.21)), tint_rgb=(255, 130, 230), glow_rgba=(255, 30, 175, 110)), sw*0.733, sh*0.585)
            pa_d = max(18, int(round(sh * 0.64)))
            paste_centered(strip, assets["ctrl_pause_normal"].resize((pa_d, pa_d), Image.Resampling.LANCZOS), sw*0.905, sh*0.585)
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
            paste_centered(panel, render_glyphs(fonts, "arcade_cyan", "SCORE", max(10, int(kh*0.022)), int(kw*0.44)), kw*0.50, kh*0.195)
            paste_centered(panel, render_glyphs(fonts, "score_gold", "48,925,400", max(16, int(kh*0.056)), int(kw*0.48), glow_rgba=(255, 200, 50, 125)), kw*0.50, kh*0.254)
            paste_centered(panel, render_glyphs(fonts, "arcade_cyan", "BALL 2  3X", max(12, int(kh*0.032)), int(kw*0.46), tint_rgb=(255, 120, 225)), kw*0.50, kh*0.418)
            paste_centered(panel, render_glyphs(fonts, "arcade_cyan", "MAW MULTIBALL!", max(11, int(kh*0.028)), int(kw*0.48), tint_rgb=(180, 255, 65)), kw*0.50, kh*0.562)
            paste_centered(panel, render_glyphs(fonts, "arcade_cyan", "KRAKEN UP!", max(10, int(kh*0.020)), int(kw*0.44)), kw*0.50, kh*0.598)
            paste_centered(panel, render_glyphs(fonts, "arcade_cyan", "3X COMBO +250K", max(10, int(kh*0.023)), int(kw*0.48), tint_rgb=(255, 215, 70)), kw*0.50, kh*0.680)
            jw_d = max(8, int(round(kw * 0.060)))
            for xf, st in zip([0.325, 0.395, 0.465, 0.535, 0.605, 0.675], [1, 1, 2, 3, 4, 0]):
                paste_centered(panel, assets["hud_jewels"][st].resize((jw_d, jw_d), Image.Resampling.LANCZOS), kw * xf, kh * 0.742)
            if spec["mode"] != "desktop_keyboard":
                ln_d, pa_d = int(kw * 0.275), int(kw * 0.215)
                paste_centered(panel, assets["ctrl_launch_normal"].resize((ln_d, ln_d), Image.Resampling.LANCZOS), kw*0.375, kh*0.878)
                paste_centered(panel, assets["ctrl_pause_normal"].resize((pa_d, pa_d), Image.Resampling.LANCZOS), kw*0.665, kh*0.878)
            else:
                for i, line in enumerate(["[Z] / [/]  FLIP", "[SPACE]  LAUNCH", "[X] / [.]  NUDGE", "[ESC]  PAUSE"]):
                    paste_centered(panel, render_glyphs(fonts, "arcade_cyan", line, max(10, int(kh*0.021)), int(kw*0.56)), kw*0.50, kh*(0.832 + i*0.032))
            canvas.alpha_composite(panel, (kx, ky))
            if spec["mode"] != "desktop_keyboard":
                for cname in ("flip_left", "nudge_left", "flip_right", "nudge_right"):
                    cs = spec["controls"][cname]
                    im = assets[f"ctrl_{cname}_normal"].resize(tuple(cs["artSizePx"]), Image.Resampling.LANCZOS)
                    if cs["angleDeg"] != 0.0: im = im.rotate(-cs["angleDeg"], resample=Image.Resampling.BICUBIC, expand=True)
                    paste_with_shadow(canvas, im, cs["artCenterPx"][0], cs["artCenterPx"][1])
        out_im = canvas.convert("RGB")
        save_stripped_png(out_im, PREVIEWS_DIR / f"preview_gameplay_{name}.png")
        if name in legacy_map:
            save_stripped_png(out_im, IFACE_DIR / legacy_map[name])
    print("Refreshed ALL 12 Abyss Carnival v5 gameplay previews!")


if __name__ == "__main__":
    main()
