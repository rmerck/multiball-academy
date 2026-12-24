#!/usr/bin/env python3
"""
Builds high-resolution Title and Gameplay mockups (iPhone 1320x2868 and
iPad Landscape 2752x2064) for both global interface directions:
  - direction_a_arcade_palace
  - direction_b_synthwave_prism
using the live lit Abyss Carnival playfield and surrounds, exact ScreenLayout /
PanelLayout / FrontLayout proportions, SIL OFL fonts, and stripped 8-bit PNGs.
"""

import io
import math
import struct
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = Path(__file__).resolve().parent
DIRS = HERE / "directions"
FONTS = HERE.parent / "sources" / "fonts"
ABYSS = HERE.parent / "tables" / "abyss_carnival"


def save_stripped_png(im: Image.Image, path: Path):
    if im.mode not in ("RGB", "RGBA", "L"):
        im = im.convert("RGB")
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
        nw = int(round(sh * tr))
        im = im.crop(((sw - nw) // 2, 0, (sw - nw) // 2 + nw, sh))
    elif sr < tr:
        nh = int(round(sw / tr))
        im = im.crop((0, (sh - nh) // 2, sw, (sh - nh) // 2 + nh))
    return im.resize((tw, th), Image.Resampling.LANCZOS)


def fnt(name: str, size: int):
    return ImageFont.truetype(str(FONTS / name), size)


def draw_glow_text(im: Image.Image, text: str, xy, font, fill_top, fill_bot, glow_col, stroke_col=(8, 6, 24), align="center"):
    tmp = ImageDraw.Draw(im)
    bb = tmp.textbbox((0, 0), text, font=font)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    cx, cy = xy
    if align == "center":
        x = int(cx - tw / 2 - bb[0])
    elif align == "right":
        x = int(cx - tw - bb[0])
    else:
        x = int(cx - bb[0])
    y = int(cy - th / 2 - bb[1])

    glow = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(glow).text((x, y), text, font=font, fill=glow_col + (210,), stroke_width=max(3, th // 14), stroke_fill=glow_col + (210,))
    glow = glow.filter(ImageFilter.GaussianBlur(radius=max(5, th // 9)))
    im.alpha_composite(glow)

    stroke_w = max(2, th // 18)
    outl = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(outl).text((x, y), text, font=font, fill=stroke_col + (255,), stroke_width=stroke_w, stroke_fill=stroke_col + (255,))
    im.alpha_composite(outl)

    mask = Image.new("L", im.size, 0)
    ImageDraw.Draw(mask).text((x, y), text, font=font, fill=255)
    g_arr = np.zeros((im.size[1], im.size[0], 4), dtype=np.uint8)
    y0, y1 = max(0, y + bb[1]), min(im.size[1], y + bb[3] + 1)
    if y1 > y0:
        t = np.linspace(0.0, 1.0, y1 - y0)[:, None, None]
        row = np.clip(np.round(np.array(fill_top, np.float32) * (1 - t) + np.array(fill_bot, np.float32) * t), 0, 255).astype(np.uint8)
        g_arr[y0:y1, :, :3] = row
        g_arr[:, :, 3] = np.asarray(mask)
    im.alpha_composite(Image.fromarray(g_arr, "RGBA"))


def chamfer_poly(x, y, w, h, cut):
    return [(x + cut, y), (x + w - cut, y), (x + w, y + cut), (x + w, y + h - cut),
            (x + w - cut, y + h), (x + cut, y + h), (x, y + h - cut), (x, y + cut)]


def draw_panel_box(im: Image.Image, rect, style: str, border_col, fill_col, glow_col=None, radius=18, cut=18):
    x, y, w, h = rect
    if glow_col:
        gl = Image.new("RGBA", im.size, (0, 0, 0, 0))
        dg = ImageDraw.Draw(gl, "RGBA")
        if style == "palace":
            dg.rounded_rectangle([x, y, x + w, y + h], radius=radius, outline=glow_col + (190,), width=8)
        else:
            dg.polygon(chamfer_poly(x, y, w, h, cut), outline=glow_col + (195,))
            for o in range(-3, 4):
                dg.polygon(chamfer_poly(x + o, y + o, w - 2 * o, h - 2 * o, cut), outline=glow_col + (120,))
        gl = gl.filter(ImageFilter.GaussianBlur(radius=8))
        im.alpha_composite(gl)

    # Always draw onto a clean RGBA overlay and alpha_composite so translucent fills/gloss blend properly!
    ov = Image.new("RGBA", im.size, (0, 0, 0, 0))
    dr = ImageDraw.Draw(ov, "RGBA")
    has_fill = fill_col is not None and len(fill_col) == 4 and fill_col[3] > 0
    if style == "palace":
        if has_fill:
            dr.rounded_rectangle([x - 4, y - 4, x + w + 4, y + h + 4], radius=radius + 4, fill=(18, 22, 48, 235), outline=(225, 240, 255, 245), width=4)
            dr.rounded_rectangle([x, y, x + w, y + h], radius=radius, fill=fill_col, outline=border_col + (255,), width=3)
            # Subtle translucent glass top-sheen on its own layer
            sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
            ImageDraw.Draw(sh, "RGBA").rounded_rectangle([x + 6, y + 4, x + w - 6, y + max(10, int(h * 0.24))], radius=max(4, radius - 4), fill=(255, 255, 255, 26))
            ov.alpha_composite(sh)
        else:
            dr.rounded_rectangle([x - 4, y - 4, x + w + 4, y + h + 4], radius=radius + 4, outline=(225, 240, 255, 245), width=5)
            dr.rounded_rectangle([x, y, x + w, y + h], radius=radius, outline=border_col + (255,), width=4)
        for rx, ry in [(x + 12, y + 12), (x + w - 12, y + 12), (x + 12, y + h - 12), (x + w - 12, y + h - 12)]:
            dr.ellipse([rx - 4, ry - 4, rx + 4, ry + 4], fill=(255, 210, 85, 255), outline=(45, 25, 10, 255), width=1)
    else:
        if has_fill:
            dr.polygon(chamfer_poly(x - 3, y - 3, w + 6, h + 6, cut + 2), fill=(12, 6, 30, 240), outline=(230, 246, 255, 240))
            dr.polygon(chamfer_poly(x, y, w, h, cut), fill=fill_col, outline=border_col + (255,))
            sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
            ImageDraw.Draw(sh, "RGBA").polygon(chamfer_poly(x + 4, y + 4, w - 8, max(12, int(h * 0.22)), max(4, cut - 4)), fill=(255, 255, 255, 22))
            ov.alpha_composite(sh)
        else:
            for woff, col in [(3, (230, 246, 255, 240)), (0, border_col + (255,)), (-2, border_col + (220,))]:
                dr.polygon(chamfer_poly(x - woff, y - woff, w + 2 * woff, h + 2 * woff, max(6, cut + woff)), outline=col)
        dr.polygon(chamfer_poly(x + 3, y + 3, w - 6, h - 6, max(4, cut - 2)), outline=(255, 255, 255, 95))
    im.alpha_composite(ov)


def draw_arcade_button(im: Image.Image, rect, label: str, style: str, col_top, col_bot, text_col=(10, 8, 26),
                       focused=False, font_size=36, sublabel=None):
    x, y, w, h = rect
    if focused:
        fc = (255, 230, 40) if style == "palace" else (0, 255, 209)
        gl = Image.new("RGBA", im.size, (0, 0, 0, 0))
        dg = ImageDraw.Draw(gl, "RGBA")
        if style == "palace":
            dg.rounded_rectangle([x - 10, y - 10, x + w + 10, y + h + 10], radius=28, outline=fc + (245,), width=10)
        else:
            dg.polygon(chamfer_poly(x - 10, y - 10, w + 20, h + 20, 22), outline=fc + (245,))
        gl = gl.filter(ImageFilter.GaussianBlur(radius=9))
        im.alpha_composite(gl)
        ovf = Image.new("RGBA", im.size, (0, 0, 0, 0))
        dr0 = ImageDraw.Draw(ovf, "RGBA")
        if style == "palace":
            dr0.rounded_rectangle([x - 8, y - 8, x + w + 8, y + h + 8], radius=26, outline=fc + (255,), width=5)
        else:
            dr0.polygon(chamfer_poly(x - 8, y - 8, w + 16, h + 16, 20), outline=fc + (255,))
        im.alpha_composite(ovf)

    # Vertical gradient fill inside rounded/chamfered mask
    mask = Image.new("L", im.size, 0)
    dm = ImageDraw.Draw(mask)
    if style == "palace":
        dm.rounded_rectangle([x, y, x + w, y + h], radius=22, fill=255)
    else:
        dm.polygon(chamfer_poly(x, y, w, h, 16), fill=255)

    grad = np.zeros((im.size[1], im.size[0], 4), dtype=np.uint8)
    y0, y1 = max(0, int(y)), min(im.size[1], int(y + h))
    if y1 > y0:
        t = np.linspace(0.0, 1.0, y1 - y0)[:, None, None]
        row = np.clip(np.round(np.array(col_top, np.float32) * (1 - t) + np.array(col_bot, np.float32) * t), 0, 255).astype(np.uint8)
        grad[y0:y1, :, :3] = row
        grad[:, :, 3] = np.asarray(mask)
    im.alpha_composite(Image.fromarray(grad, "RGBA"))

    # Proper alpha-blended specular gloss cap & crisp chrome rim
    gloss = Image.new("RGBA", im.size, (0, 0, 0, 0))
    dg2 = ImageDraw.Draw(gloss, "RGBA")
    if style == "palace":
        dg2.rounded_rectangle([x + 10, y + 7, x + w - 10, y + int(h * 0.42)], radius=14, fill=(255, 255, 255, 78))
        dg2.rounded_rectangle([x, y, x + w, y + h], radius=22, outline=(245, 252, 255, 240), width=4)
    else:
        dg2.polygon(chamfer_poly(x + 6, y + 5, w - 12, int(h * 0.38), 10), fill=(255, 255, 255, 62))
        dg2.polygon(chamfer_poly(x, y, w, h, 16), outline=(235, 252, 255, 245))
        dg2.polygon(chamfer_poly(x + 2, y + 2, w - 4, h - 4, 15), outline=(235, 252, 255, 190))
    im.alpha_composite(gloss)

    txt_ov = Image.new("RGBA", im.size, (0, 0, 0, 0))
    dr = ImageDraw.Draw(txt_ov, "RGBA")
    fn = fnt("RussoOne-Regular.ttf" if style == "palace" else "Audiowide-Regular.ttf", font_size)
    cy = y + h * (0.40 if sublabel else 0.50)
    dr.text((x + w / 2, cy), label, font=fn, fill=text_col + (255,), anchor="mm")
    if sublabel:
        fn2 = fnt("Audiowide-Regular.ttf", max(14, int(font_size * 0.42)))
        dr.text((x + w / 2, y + h * 0.77), sublabel, font=fn2, fill=text_col + (235,), anchor="mm")
    im.alpha_composite(txt_ov)


def draw_dmd_marquee(im: Image.Image, rect, text: str, style: str):
    x, y, w, h = rect
    dot_col = (255, 190, 42) if style == "palace" else (0, 255, 209)
    border = (255, 200, 40) if style == "palace" else (157, 0, 255)
    draw_panel_box(im, rect, style, border, (14, 7, 18, 245), glow_col=dot_col, radius=14, cut=12)
    # Subtle LED dot matrix texture
    dr = ImageDraw.Draw(im, "RGBA")
    pitch = max(6, int(h // 10))
    for gx in range(int(x + 12), int(x + w - 12), pitch):
        for gy in range(int(y + 10), int(y + h - 10), pitch):
            dr.ellipse([gx - 1, gy - 1, gx + 1, gy + 1], fill=(55, 32, 18, 130) if style == "palace" else (25, 45, 75, 130))
    fn = fnt("Silkscreen-Regular.ttf", max(18, int(h * 0.38)))
    draw_glow_text(im, text, (x + w / 2, y + h / 2), fn, (255, 245, 180) if style == "palace" else (225, 255, 250),
                   dot_col, dot_col, stroke_col=(18, 8, 22))


def draw_marquee_bulbs(im: Image.Image, rect, step=42, col=(255, 220, 95)):
    x, y, w, h = rect
    dr = ImageDraw.Draw(im, "RGBA")
    pts = []
    for px in range(int(x), int(x + w) + 1, step):
        pts.append((px, y))
        pts.append((px, y + h))
    for py in range(int(y + step), int(y + h), step):
        pts.append((x, py))
        pts.append((x + w, py))
    for bx, by in pts:
        dr.ellipse([bx - 8, by - 8, bx + 8, by + 8], fill=col + (90,))
        dr.ellipse([bx - 4, by - 4, bx + 4, by + 4], fill=(255, 252, 220, 255))


def build_title_mockup(dir_path: Path, style: str, device: str, lit_table: Image.Image):
    W, H = (2752, 2064) if device == "ipad_landscape" else (1320, 2868)
    bg = center_crop_resize(Image.open(dir_path / "masters" / "title_backdrop.jpg").convert("RGB"), W, H).convert("RGBA")

    # Live lit Abyss Carnival table playing itself in the center portal
    if device == "ipad_landscape":
        tw, th = 1480, 1850
        tx, ty = (W - tw) // 2, (H - th) // 2 + 18
    else:
        tw, th = 1240, 1550
        tx, ty = (W - tw) // 2, 760
    t_live = lit_table.resize((tw, th), Image.Resampling.LANCZOS).convert("RGBA")
    # Soft atmospheric darken over live table so menu buttons pop with > 10:1 legibility
    dim = Image.new("RGBA", (tw, th), (6, 8, 28, 128 if style == "palace" else 140))
    t_live.alpha_composite(dim)
    bg.alpha_composite(t_live, (tx, ty))

    # Ornate bezel around live table showcase
    b_col = (255, 200, 40) if style == "palace" else (0, 255, 209)
    draw_panel_box(bg, (tx - 6, ty - 6, tw + 12, th + 12), style, b_col, (0, 0, 0, 0), glow_col=b_col, radius=24, cut=24)

    # Top Title Logo "MULTIBALL ACADEMY"
    cx = W // 2
    if device == "ipad_landscape":
        logo_y1, logo_y2 = 245, 390
        sz1, sz2 = 158, 92
        dmd_rect = (cx - 640, 470, 1280, 108)
        menu_y0, bw, bh, gap = 640, 740, 142, 26
        foot_y = 1865
    else:
        logo_y1, logo_y2 = 240, 365
        sz1, sz2 = 124, 74
        dmd_rect = (90, 455, W - 180, 104)
        menu_y0, bw, bh, gap = 820, 880, 156, 30
        foot_y = 2440

    if style == "palace":
        # Marquee header backing plaque with bulbs
        p_rect = (cx - (780 if device == "ipad_landscape" else 590), logo_y1 - 110,
                  1560 if device == "ipad_landscape" else 1180, 290 if device == "ipad_landscape" else 245)
        draw_panel_box(bg, p_rect, "palace", (255, 200, 40), (9, 13, 43, 232), glow_col=(255, 30, 142), radius=34)
        draw_marquee_bulbs(bg, (p_rect[0] + 14, p_rect[1] + 14, p_rect[2] - 28, p_rect[3] - 28), step=56)
        draw_glow_text(bg, "MULTIBALL", (cx, logo_y1), fnt("RussoOne-Regular.ttf", sz1),
                       (255, 252, 210), (255, 192, 32), (255, 30, 142))
        draw_glow_text(bg, "ACADEMY", (cx, logo_y2), fnt("Audiowide-Regular.ttf", sz2),
                       (230, 255, 255), (0, 240, 255), (0, 240, 255))
    else:
        p_rect = (cx - (800 if device == "ipad_landscape" else 590), logo_y1 - 110,
                  1600 if device == "ipad_landscape" else 1180, 290 if device == "ipad_landscape" else 245)
        draw_panel_box(bg, p_rect, "prism", (0, 255, 209), (18, 7, 43, 232), glow_col=(157, 0, 255), cut=32)
        draw_glow_text(bg, "MULTIBALL", (cx, logo_y1), fnt("Audiowide-Regular.ttf", int(sz1 * 0.90)),
                       (245, 255, 255), (0, 255, 209), (157, 0, 255))
        draw_glow_text(bg, "ACADEMY", (cx, logo_y2), fnt("RussoOne-Regular.ttf", sz2),
                       (255, 240, 140), (255, 46, 126), (255, 46, 126))

    # Dot-matrix scrolling marquee
    draw_dmd_marquee(bg, dmd_rect, "FOUR TABLES  *  ABYSS CARNIVAL  *  TAP PLAY", style)

    # 6 Menu Buttons matching FrontMenu.hpp (CONTINUE, PLAY, HIGH SCORES, HOW TO PLAY, SETTINGS, ABOUT)
    if style == "palace":
        items = [
            ("CONTINUE", (60, 245, 185), (10, 165, 130), False),
            ("PLAY  •  SELECT TABLE", (255, 240, 110), (255, 145, 15), True),
            ("HIGH SCORES", (255, 110, 200), (195, 20, 125), False),
            ("HOW TO PLAY", (110, 240, 255), (15, 140, 215), False),
            ("SETTINGS", (200, 145, 255), (110, 50, 210), False),
            ("ABOUT", (180, 205, 240), (95, 115, 165), False),
        ]
    else:
        items = [
            ("CONTINUE", (120, 255, 230), (0, 175, 165), False),
            ("PLAY  •  SELECT TABLE", (255, 245, 115), (255, 46, 126), True),
            ("HIGH SCORES", (215, 125, 255), (125, 15, 235), False),
            ("HOW TO PLAY", (105, 235, 255), (25, 110, 245), False),
            ("SETTINGS", (255, 135, 195), (190, 20, 115), False),
            ("ABOUT", (180, 195, 250), (85, 75, 165), False),
        ]

    for i, (lbl, ct, cb, foc) in enumerate(items):
        ry = menu_y0 + i * (bh + gap)
        draw_arcade_button(bg, (cx - bw // 2, ry, bw, bh), lbl, style, ct, cb,
                           text_col=(8, 8, 24), focused=foc, font_size=46 if device == "ipad_landscape" else 48)

    # Footer bar
    foot_rect = (cx - (680 if device == "ipad_landscape" else 560), foot_y,
                 1360 if device == "ipad_landscape" else 1120, 66)
    draw_panel_box(bg, foot_rect, style, b_col, (8, 10, 32, 225), radius=14, cut=12)
    draw_glow_text(bg, "ABYSS CARNIVAL  •  HIGH SCORE 42,950,000  •  NO ADS • NO ACCOUNTS",
                   (cx, foot_y + 33), fnt("Audiowide-Regular.ttf", 24 if device == "ipad_landscape" else 20),
                   (245, 250, 255), (175, 235, 255), b_col)

    out_path = dir_path / f"mockup_title_{device}.png"
    save_stripped_png(bg.convert("RGB"), out_path)
    print("Saved", out_path)


def build_gameplay_ipad_landscape(dir_path: Path, style: str, lit_table: Image.Image):
    """2752 x 2064 Classic layout over Abyss Carnival landscape surround: table left + skinned 512x960 side panel right."""
    W, H = 2752, 2064
    bg = Image.open(ABYSS / "export" / "surround_ipad_landscape.png").convert("RGBA")
    # Center Classic 1280 x 960 scaled at 2x = 2560 x 1920 -> origin (96, 72)
    ox, oy = 96, 72
    t_im = lit_table.resize((1536, 1920), Image.Resampling.LANCZOS).convert("RGBA")
    bg.alpha_composite(t_im, (ox, oy))

    # Side panel (1024 x 1920) skinned for Abyss Carnival in Direction A or Direction B
    px, py, pw, ph = ox + 1536, oy, 1024, 1920
    panel_fill = (8, 14, 48, 242) if style == "palace" else (16, 8, 42, 242)
    border_main = (255, 196, 48) if style == "palace" else (0, 255, 209)
    accent_2 = (255, 0, 184) if style == "palace" else (157, 0, 255)
    draw_panel_box(bg, (px, py, pw, ph), style, border_main, panel_fill, glow_col=(0, 245, 255), radius=22, cut=24)
    if style == "palace":
        draw_marquee_bulbs(bg, (px + 18, py + 18, pw - 36, 210), step=54, col=(255, 210, 80))

    # Title area + Pause button (PanelLayout.hpp exact scaled x2)
    draw_glow_text(bg, "MULTIBALL", (px + 390, py + 95), fnt("RussoOne-Regular.ttf", 74),
                   (255, 250, 205), (255, 184, 48) if style == "palace" else (0, 245, 255), accent_2)
    draw_glow_text(bg, "ABYSS CARNIVAL", (px + 390, py + 178), fnt("Audiowide-Regular.ttf", 38),
                   (220, 255, 255), (0, 245, 255) if style == "palace" else (255, 46, 126), (0, 245, 255))
    draw_arcade_button(bg, (px + 816, py + 44, 156, 156), "II", style, (255, 95, 195), (185, 15, 120),
                       text_col=(255, 252, 240), font_size=64)

    # Panel Wells (matching PanelLayout.hpp y=150..862 scaled x2)
    wx = px + 48
    ww = pw - 96

    # 1. Score Well
    draw_panel_box(bg, (wx, py + 296, ww, 200), style, (0, 245, 255), (6, 8, 28, 248), glow_col=(0, 245, 255), radius=16, cut=16)
    draw_glow_text(bg, "SCORE", (wx + 28, py + 336), fnt("Audiowide-Regular.ttf", 26), (200, 245, 255), (0, 245, 255), (0, 245, 255), align="left")
    draw_glow_text(bg, "14,825,000", (wx + ww - 28, py + 422), fnt("RussoOne-Regular.ttf", 98),
                   (255, 252, 195), (255, 195, 38) if style == "palace" else (0, 255, 209), (255, 184, 48), align="right")

    # 2. Status Well
    draw_panel_box(bg, (wx, py + 522, ww, 114), style, border_main, (7, 10, 32, 245), radius=14, cut=14)
    dr = ImageDraw.Draw(bg, "RGBA")
    dr.text((wx + 24, py + 544), "BALL 2 OF 3   +1 EXTRA BALL", font=fnt("Audiowide-Regular.ttf", 26), fill=(245, 252, 255, 255))
    dr.text((wx + ww - 24, py + 544), "SAVE ON", font=fnt("RussoOne-Regular.ttf", 28), fill=(184, 255, 0, 255), anchor="ra")
    dr.text((wx + 24, py + 586), "3X  >>>>   T-I-D-E", font=fnt("Audiowide-Regular.ttf", 28), fill=(0, 245, 255, 255))
    dr.text((wx + ww - 24, py + 586), "KICKBACK LIT", font=fnt("RussoOne-Regular.ttf", 28), fill=(255, 184, 48, 255), anchor="ra")

    # 3. Rank Well
    draw_panel_box(bg, (wx, py + 660, ww, 160), style, accent_2, (8, 10, 34, 245), radius=14, cut=14)
    dr.text((wx + 24, py + 682), "CARNIVAL DEPTH RANK", font=fnt("Audiowide-Regular.ttf", 24), fill=(210, 175, 255, 255))
    draw_glow_text(bg, "LEVIATHAN TAMER", (wx + 24, py + 748), fnt("RussoOne-Regular.ttf", 48),
                   (255, 240, 255), (255, 0, 184), (255, 0, 184), align="left")
    # 5 Rank pips
    for k in range(5):
        rx = wx + ww - 230 + k * 42
        col = (184, 255, 0, 255) if k < 4 else (42, 48, 86, 255)
        dr.ellipse([rx, py + 734, rx + 28, py + 762], fill=col, outline=(255, 255, 255, 200), width=2)

    # 4. Mission / Mode Well + 7 Mode Lamps
    draw_panel_box(bg, (wx, py + 846, ww, 300), style, (0, 255, 209), (6, 11, 34, 248), glow_col=(255, 0, 184), radius=16, cut=16)
    draw_glow_text(bg, "FEEDING FRENZY", (wx + 24, py + 894), fnt("RussoOne-Regular.ttf", 46),
                   (255, 250, 190), (184, 255, 0), (184, 255, 0), align="left")
    draw_glow_text(bg, "0:34", (wx + ww - 24, py + 894), fnt("RussoOne-Regular.ttf", 48),
                   (255, 255, 255), (0, 245, 255), (0, 245, 255), align="right")
    dr.text((wx + 24, py + 940), "SHOOT THE MAW  •  2 / 3 JACKPOTS", font=fnt("Audiowide-Regular.ttf", 27), fill=(235, 250, 255, 255))
    # Progress bar
    dr.rounded_rectangle([wx + 24, py + 992, wx + ww - 24, py + 1036], radius=12, fill=(18, 26, 62, 255), outline=(140, 220, 255, 200), width=2)
    dr.rounded_rectangle([wx + 28, py + 996, wx + int((ww - 56) * 0.68), py + 1032], radius=10, fill=(0, 245, 255, 255))
    # 7 mode jewel lamps (6 modes + wizard)
    lamp_cols = [(0, 245, 255), (255, 0, 184), (255, 184, 48), (0, 255, 209), (123, 43, 255), (184, 255, 0), (255, 220, 65)]
    for k, lc in enumerate(lamp_cols):
        lx = wx + 58 + k * 124
        lit_on = k < 5
        dr.ellipse([lx - 20, py + 1068, lx + 20, py + 1108], fill=lc + (255 if lit_on else 65,), outline=(255, 255, 255, 230), width=3)

    # 5. Meter Well (Locks + Voltage Boost + Jackpot)
    draw_panel_box(bg, (wx, py + 1172, ww, 168), style, border_main, (7, 10, 32, 245), radius=14, cut=14)
    dr.text((wx + 24, py + 1194), "MAW LOCKS", font=fnt("Audiowide-Regular.ttf", 24), fill=(184, 255, 0, 255))
    for k in range(3):
        dr.ellipse([wx + 220 + k * 46, py + 1192, wx + 252 + k * 46, py + 1224],
                   fill=(184, 255, 0, 255) if k < 2 else (40, 48, 78, 255), outline=(255, 255, 255, 220), width=2)
    draw_glow_text(bg, "JACKPOT 750,000", (wx + ww - 24, py + 1210), fnt("RussoOne-Regular.ttf", 34),
                   (255, 250, 185), (255, 184, 48), (255, 184, 48), align="right")
    dr.text((wx + 24, py + 1258), "JELLY VOLTAGE", font=fnt("Audiowide-Regular.ttf", 24), fill=(0, 245, 255, 255))
    for seg in range(14):
        sx = wx + 256 + seg * 46
        c = (0, 245, 255, 255) if seg < 6 else ((255, 0, 184, 255) if seg < 11 else (36, 40, 74, 255))
        dr.rounded_rectangle([sx, py + 1254, sx + 36, py + 1296], radius=6, fill=c)

    # 6. Message Well
    draw_panel_box(bg, (wx, py + 1364, ww, 182), style, (255, 0, 184), (12, 8, 34, 248), glow_col=(255, 0, 184), radius=16, cut=16)
    draw_glow_text(bg, "SUPER JACKPOT LIT!", (wx + ww // 2, py + 1428), fnt("RussoOne-Regular.ttf", 52),
                   (255, 252, 195), (255, 45, 175), (255, 0, 184))
    dr.text((wx + ww // 2, py + 1498), "BLAST THE MAW'S OPEN JAW", font=fnt("Audiowide-Regular.ttf", 28), fill=(0, 245, 255, 255), anchor="mm")

    # 7. High Score Well
    draw_panel_box(bg, (wx, py + 1572, ww, 126), style, (123, 43, 255), (7, 10, 32, 245), radius=14, cut=14)
    dr.text((wx + 24, py + 1635), "HIGH SCORE", font=fnt("Audiowide-Regular.ttf", 28), fill=(195, 175, 255, 255), anchor="lm")
    draw_glow_text(bg, "42,950,000", (wx + ww - 24, py + 1635), fnt("RussoOne-Regular.ttf", 54),
                   (235, 255, 255), (0, 245, 255), (0, 245, 255), align="right")

    # 8. Bottom Touch Control Row (PanelLayout.hpp exact row)
    by = py + 1732
    bh = 148
    draw_arcade_button(bg, (wx, by, 186, bh), "<", style, (215, 145, 255), (120, 45, 220), text_col=(255, 255, 255), font_size=54, sublabel="NUDGE")
    draw_arcade_button(bg, (wx + 206, by, 260, bh), "BUMP", style, (110, 255, 225), (0, 175, 155), text_col=(8, 12, 32), font_size=44)
    draw_arcade_button(bg, (wx + 486, by, 186, bh), ">", style, (215, 145, 255), (120, 45, 220), text_col=(255, 255, 255), font_size=54, sublabel="NUDGE")
    draw_arcade_button(bg, (wx + 696, by, 232, bh), "FLIP", style, (255, 100, 195), (200, 15, 125), text_col=(255, 255, 255), font_size=46)

    out_path = dir_path / "mockup_gameplay_ipad_landscape.png"
    save_stripped_png(bg.convert("RGB"), out_path)
    print("Saved", out_path)


def build_gameplay_iphone(dir_path: Path, style: str, lit_table: Image.Image):
    """1320 x 2868 Stack layout: safe top -> 1320x398 skinned HUD strip -> 1320x1650 Abyss table -> skinned control deck."""
    W, H = 1320, 2868
    bg = Image.open(ABYSS / "export" / "surround_iphone.png").convert("RGBA")
    # Safe top inset below Dynamic Island
    top_y = 136
    strip_h = 402
    table_y = top_y + strip_h + 10
    table_h = 1650
    deck_y = table_y + table_h + 10
    deck_h = 540

    panel_fill = (8, 14, 48, 242) if style == "palace" else (16, 8, 42, 242)
    border_main = (255, 196, 48) if style == "palace" else (0, 255, 209)
    accent_2 = (255, 0, 184) if style == "palace" else (157, 0, 255)

    # 1. Top Status Strip (skinned Abyss Carnival HUD)
    draw_panel_box(bg, (10, top_y, W - 20, strip_h), style, border_main, panel_fill, glow_col=(0, 245, 255), radius=24, cut=22)
    # Pause button top-left
    draw_arcade_button(bg, (28, top_y + 22, 120, 120), "II", style, (255, 95, 195), (185, 15, 120), text_col=(255, 252, 240), font_size=48)
    # Score well center-top
    draw_panel_box(bg, (166, top_y + 20, 690, 124), style, (0, 245, 255), (6, 8, 28, 248), radius=14, cut=14)
    draw_glow_text(bg, "14,825,000", (166 + 668, top_y + 78), fnt("RussoOne-Regular.ttf", 82),
                   (255, 252, 195), (255, 192, 32) if style == "palace" else (0, 255, 209), (255, 184, 48), align="right")
    # Ball / Status top-right
    draw_panel_box(bg, (872, top_y + 20, 418, 124), style, accent_2, (7, 10, 32, 245), radius=14, cut=14)
    dr = ImageDraw.Draw(bg, "RGBA")
    dr.text((890, top_y + 34), "BALL 2 OF 3  +1", font=fnt("Audiowide-Regular.ttf", 24), fill=(245, 252, 255, 255))
    dr.text((890, top_y + 68), "3X  >>>>   SAVE", font=fnt("Audiowide-Regular.ttf", 24), fill=(184, 255, 0, 255))
    dr.text((890, top_y + 102), "T-I-D-E   KICKBACK", font=fnt("Audiowide-Regular.ttf", 22), fill=(0, 245, 255, 255))

    # Row 2: Rank + Active Mission + Locks/Voltage
    draw_panel_box(bg, (28, top_y + 160, 330, 124), style, accent_2, (8, 10, 34, 245), radius=12, cut=12)
    dr.text((44, top_y + 174), "DEPTH RANK 4", font=fnt("Audiowide-Regular.ttf", 20), fill=(210, 175, 255, 255))
    dr.text((44, top_y + 206), "LEVIATHAN", font=fnt("RussoOne-Regular.ttf", 34), fill=(255, 0, 184, 255))
    for k in range(5):
        dr.ellipse([44 + k * 34, top_y + 252, 64 + k * 34, top_y + 272], fill=(184, 255, 0, 255) if k < 4 else (42, 48, 86, 255))

    draw_panel_box(bg, (374, top_y + 160, 560, 124), style, (0, 255, 209), (6, 11, 34, 248), radius=12, cut=12)
    dr.text((392, top_y + 172), "FEEDING FRENZY", font=fnt("RussoOne-Regular.ttf", 32), fill=(184, 255, 0, 255))
    dr.text((916, top_y + 172), "0:34", font=fnt("RussoOne-Regular.ttf", 34), fill=(0, 245, 255, 255), anchor="ra")
    dr.text((392, top_y + 210), "SHOOT THE MAW  2/3", font=fnt("Audiowide-Regular.ttf", 22), fill=(235, 250, 255, 255))
    dr.rounded_rectangle([392, top_y + 246, 916, top_y + 270], radius=8, fill=(18, 26, 62, 255))
    dr.rounded_rectangle([394, top_y + 248, 750, top_y + 268], radius=7, fill=(0, 245, 255, 255))

    draw_panel_box(bg, (950, top_y + 160, 340, 124), style, border_main, (7, 10, 32, 245), radius=12, cut=12)
    dr.text((968, top_y + 174), "LOCK", font=fnt("Audiowide-Regular.ttf", 22), fill=(184, 255, 0, 255))
    for k in range(3):
        dr.ellipse([1066 + k * 38, top_y + 172, 1094 + k * 38, top_y + 200], fill=(184, 255, 0, 255) if k < 2 else (40, 48, 78, 255))
    dr.text((968, top_y + 214), "VOLT", font=fnt("Audiowide-Regular.ttf", 22), fill=(0, 245, 255, 255))
    for seg in range(7):
        dr.rounded_rectangle([1062 + seg * 30, top_y + 214, 1084 + seg * 30, top_y + 244], radius=4,
                             fill=(0, 245, 255, 255) if seg < 5 else (38, 42, 76, 255))

    # Row 3: Message line + 7 mode lamps
    draw_panel_box(bg, (28, top_y + 298, 906, 84), style, (255, 0, 184), (12, 8, 34, 248), radius=12, cut=12)
    draw_glow_text(bg, "SUPER JACKPOT LIT AT THE MAW!", (28 + 453, top_y + 340), fnt("RussoOne-Regular.ttf", 36),
                   (255, 252, 195), (255, 45, 175), (255, 0, 184))
    draw_panel_box(bg, (950, top_y + 298, 340, 84), style, (0, 245, 255), (7, 10, 32, 245), radius=12, cut=12)
    lamp_cols = [(0, 245, 255), (255, 0, 184), (255, 184, 48), (0, 255, 209), (123, 43, 255), (184, 255, 0), (255, 220, 65)]
    for k, lc in enumerate(lamp_cols):
        lx = 980 + k * 46
        dr.ellipse([lx - 13, top_y + 327, lx + 13, top_y + 353], fill=lc + (255 if k < 5 else 75,), outline=(255, 255, 255, 220), width=2)

    # 2. Live Lit Abyss Carnival Table
    t_im = lit_table.resize((1320, table_h), Image.Resampling.LANCZOS).convert("RGBA")
    bg.alpha_composite(t_im, (0, table_y))

    # 3. Bottom Control Deck (clear of home indicator)
    draw_panel_box(bg, (10, deck_y, W - 20, deck_h), style, border_main, panel_fill, glow_col=(255, 0, 184), radius=24, cut=22)
    # Row 1 of Deck: Left Nudge, Giant LAUNCH, Right Nudge
    draw_arcade_button(bg, (34, deck_y + 26, 280, 176), "<", style, (215, 145, 255), (120, 45, 220), text_col=(255, 255, 255), font_size=72, sublabel="NUDGE")
    draw_arcade_button(bg, (344, deck_y + 26, 632, 176), "LAUNCH", style, (255, 245, 115), (255, 140, 15) if style == "palace" else (255, 46, 126),
                       text_col=(10, 8, 24), focused=True, font_size=68)
    draw_arcade_button(bg, (1006, deck_y + 26, 280, 176), ">", style, (215, 145, 255), (120, 45, 220), text_col=(255, 255, 255), font_size=72, sublabel="NUDGE")
    # Row 2 of Deck: Giant Left Flipper & Right Flipper Pads
    draw_arcade_button(bg, (34, deck_y + 230, 610, 276), "LEFT FLIP", style, (95, 250, 255), (0, 155, 215), text_col=(8, 12, 32), font_size=62)
    draw_arcade_button(bg, (676, deck_y + 230, 610, 276), "RIGHT FLIP", style, (255, 105, 200), (205, 15, 130), text_col=(255, 252, 255), font_size=62)

    out_path = dir_path / "mockup_gameplay_iphone.png"
    save_stripped_png(bg.convert("RGB"), out_path)
    print("Saved", out_path)


def main():
    # Crop right half (LIT composite) from abyss_carnival/preview.png (3072 x 1920 -> right 1536 x 1920)
    prev = Image.open(ABYSS / "preview.png").convert("RGB")
    lit_table = prev.crop((1536, 0, 3072, 1920))

    for slug, style in [
        ("direction_a_arcade_palace", "palace"),
        ("direction_b_synthwave_prism", "prism"),
    ]:
        dp = DIRS / slug
        build_title_mockup(dp, style, "ipad_landscape", lit_table)
        build_title_mockup(dp, style, "iphone", lit_table)
        build_gameplay_ipad_landscape(dp, style, lit_table)
        build_gameplay_iphone(dp, style, lit_table)


if __name__ == "__main__":
    main()
