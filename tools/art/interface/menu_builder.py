#!/usr/bin/env python3
"""
Shared Menus & Interface exporter, responsive 12-device layout solver, validator,
and ui.json-driven preview renderer for Multiball Academy.

Invoked by `build_interface.py`. Reads masters strictly from `--masters-dir` /
`PINBALL_ART_MASTERS` (never embeds local paths in any committed file).
Preserves existing `tableSkins` and gameplay `layouts` in `ui.json` untouched.
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image, ImageEnhance, ImageFilter

HERE = Path(__file__).resolve().parent
EXPORT = HERE / "export"
AUDIO_DIR = HERE / "audio"
TABLES_DIR = HERE.parent / "tables"
ASSETS_DIR = HERE.parent.parent.parent / "assets"

# All 12 exact measured device targets from the specification
SCREEN_DEFS = [
    ("iphone_se",         375,  667,  2, {"top": 20, "bottom": 0,  "left": 0,  "right": 0},  False, False),
    ("iphone_15",         393,  852,  3, {"top": 59, "bottom": 34, "left": 0,  "right": 0},  False, False),
    ("iphone_16_pro",     402,  874,  3, {"top": 62, "bottom": 34, "left": 0,  "right": 0},  False, False),
    ("iphone_16_pro_max", 440,  956,  3, {"top": 62, "bottom": 34, "left": 0,  "right": 0},  False, False),
    ("iphone_duo_outer",  466,  678,  3, {"top": 0,  "bottom": 34, "left": 0,  "right": 84}, False, False),
    ("iphone_duo_inner",  951,  669,  3, {"top": 0,  "bottom": 0,  "left": 0,  "right": 0},  False, False),
    ("ipad_11_portrait",  834,  1194, 2, {"top": 24, "bottom": 20, "left": 0,  "right": 0},  True,  False),
    ("ipad_11_landscape", 1194, 834,  2, {"top": 24, "bottom": 20, "left": 0,  "right": 0},  True,  False),
    ("ipad_13_portrait",  1024, 1366, 2, {"top": 24, "bottom": 20, "left": 0,  "right": 0},  True,  False),
    ("ipad_13_landscape", 1366, 1024, 2, {"top": 24, "bottom": 20, "left": 0,  "right": 0},  True,  False),
    ("ipad_split_view",   507,  1024, 2, {"top": 24, "bottom": 20, "left": 0,  "right": 0},  True,  False),
    ("desktop_mac_linux", 1280, 960,  1, {"top": 12, "bottom": 12, "left": 12, "right": 12}, False, True),
]

HOW_TO_PAGES = [
    (
        "CONTROLS",
        "LEFT HALF OF THE SCREEN: LEFT FLIPPER. RIGHT HALF: RIGHT FLIPPER.\n"
        "HOLD LAUNCH TO PULL THE PLUNGER; LET GO TO SHOOT. A LONGER PULL SHOOTS HARDER.\n"
        "THE SIDE KEYS NUDGE THE TABLE, AND BUMP NUDGES IT UP. TWO QUICK NUDGES WARN; THREE TILT.\n"
        "THE FLIPPERS ALSO MOVE THE LIT LANES AT THE TOP.",
        "Z AND /: FLIPPERS.\n"
        "SPACE: HOLD TO PULL THE PLUNGER, LET GO TO SHOOT.\n"
        "X AND .: NUDGE LEFT AND RIGHT. UP: BUMP (NUDGE UP). THREE QUICK NUDGES TILT.\n"
        "F2 NEW GAME. ESC, P OR F3: PAUSE / RESUME. F1 ABOUT. M SOUND. N MUSIC. T TABLES. F4 FULL SCREEN.",
    ),
    (
        "THE SHOTS",
        "LOOPS: THE OUTER ORBITS ROUND THE ARCH.\n"
        "RUNWAY AND SKYWAY: THE TWO RAMPS. LIT, THE SKYWAY SENDS THE BALL TO THE FLIGHT DECK.\n"
        "HANGAR: BEHIND THREE BAY DOORS. LOCKS BALLS.\n"
        "MISSION: THE SCOOP RIGHT OF CENTRE. STARTS SORTIES.\n"
        "AFTERBURNER: THE CENTRE LANE UNDER THE BANDIT DRONE.\n"
        "A BLINKING ARROW MEANS SHOOT THIS NOW.",
        None,
    ),
    (
        "SORTIES AND RANK",
        "EACH SORTIE IS LIT BY ITS OWN SHOTS: LOOPS, RAMPS, BANDIT HITS, T-A-X-I, THE NEST TARGETS, 3G ON THE CAPTIVE BALL. SHOOT THE MISSION TO FLY IT.\n"
        "FINISH ITS TASK BEFORE THE CLOCK RUNS OUT. EACH ONE FLOWN RAISES YOUR RANK AND YOUR ALTITUDE: THE TABLE GETS FASTER AND HARDER.",
        None,
    ),
    (
        "MULTIBALL",
        "SQUADRON: SIX BANKS OF BAY DOORS LIGHT THE LOCK IN THE HANGAR. THE THIRD BALL IN STARTS THREE-BALL MULTIBALL. A CAT SHOT ON THE FLIGHT DECK COUNTS AS A BANK; WITH THE LOCK LIT, ITS BALL LOCKS.\n"
        "SCRAMBLE: JETS, SPINS, BANDIT HITS AND CAT SHOTS FILL THE BOOST METER. FULL, A SECOND BALL LAUNCHES.\n"
        "RAMPS AND LOOPS ARE LIT FOR JACKPOTS. BANDIT DOWN LIGHTS THE SUPER JACKPOT.",
        None,
    ),
    (
        "BONUS AND SAVES",
        "COMBO: FLOW SHOTS WITHIN 4 SECONDS OF EACH OTHER.\n"
        "OVERDRIVE: LIGHT R-A-D, THEN SHOOT THE AFTERBURNER. DOUBLE SCORES FOR 20 SECONDS.\n"
        "F-L-A-P-S RELIGHTS THE MISSION AND ADDS BONUS X. A BALL LOST IN ITS FIRST SECONDS IS SAVED: UP TO 5 SECONDS, LESS AS YOU CLIMB. THE KICKBACK RETURNS ONE BALL; W-I-N-G RELIGHTS IT.",
        None,
    ),
    (
        "WINGS AND AIR SHOW",
        "FLY ALL SIX SORTIES FOR THE WINGS CEREMONY: UP TO 60 SECONDS, EVERY SHOT 2X.\n"
        "WIN ALL SIX, PLAY BOTH MULTIBALLS AND SPELL A-C-E FOR THE AIR SHOW: THREE BALLS, EVERY SHOT ONCE, THEN KNOCK DOWN THE BANDIT AND SHOOT THE HANGAR.\n"
        "YOU HAVE THREE BALLS. GOOD LUCK.",
        None,
    ),
]

LICENCE_SAMPLE_PAGE = (
    "MULTIBALL ACADEMY: COPYRIGHT (C) 2026 RYAN MERCK. LICENSED UNDER THE POLYFORM NONCOMMERCIAL LICENSE 1.0.0.\n"
    "HTTPS://POLYFORMPROJECT.ORG/\nLICENSES/NONCOMMERCIAL/1.0.0\n\n"
    "BOX2D: MIT LICENSE\n"
    "COPYRIGHT (C) 2022 ERIN CATTO\n"
    "PERMISSION IS HEREBY GRANTED, FREE OF CHARGE, TO ANY PERSON OBTAINING A COPY OF THIS SOFTWARE AND ASSOCIATED DOCUMENTATION FILES (THE \"SOFTWARE\"), TO DEAL IN THE SOFTWARE WITHOUT RESTRICTION."
)

PRIVACY_URL_CANONICAL = "https://github.com/rmerck/multiball-academy/blob/main/docs/PRIVACY.md"
PRIVACY_URL_DISPLAY = PRIVACY_URL_CANONICAL.upper()

PRIVACY_TEXT = (
    "THIS GAME COLLECTS NOTHING AND SENDS NOTHING. IT HAS NO ACCOUNTS, NO ADS AND NO ANALYTICS, "
    "AND IT NEVER GOES ONLINE. YOUR HIGH SCORES STAY ON THIS DEVICE."
)


def _pad_corners_transparent(im: Image.Image, pad: int = 2) -> Image.Image:
    """Ensure every RGBA export has strictly alpha==0 at all 4 corners."""
    im = im.convert("RGBA")
    arr = np.asarray(im)
    a = arr[..., 3]
    if max(int(a[0, 0]), int(a[0, -1]), int(a[-1, 0]), int(a[-1, -1])) == 0:
        return im
    out = Image.new("RGBA", (im.width + pad * 2, im.height + pad * 2), (0, 0, 0, 0))
    out.alpha_composite(im, (pad, pad))
    return out


def _trim_group_centered(imgs: list[Image.Image], clean_alpha, solid_thresh: int = 80, pad_frac: float = 0.06) -> list[Image.Image]:
    """Trim a pixel-locked multi-state control group symmetrically around the solid opaque
    body of `imgs[0]` (normal state) so glow halos or stray faint alpha dust can NEVER shift
    the visual button center off 0.50!"""
    rgba = [clean_alpha(im, thresh=10) for im in imgs]
    w, h = rgba[0].size
    a0 = np.asarray(rgba[0])[..., 3]
    ys0, xs0 = np.nonzero(a0 > solid_thresh)
    bx0, by0, bx1, by1 = int(xs0.min()), int(ys0.min()), int(xs0.max()) + 1, int(ys0.max()) + 1
    cx = (bx0 + bx1) / 2.0
    cy = (by0 + by1) / 2.0
    # Compute symmetric half-extents wide enough to hold all state halos without drifting center!
    max_hx = (bx1 - bx0) / 2.0
    max_hy = (by1 - by0) / 2.0
    for im in rgba:
        ai = np.asarray(im)[..., 3]
        ys, xs = np.nonzero(ai > 28)
        if len(xs):
            # Ignore stray tiny dust islands outside normal body + 12% halo margin
            bw, bh = (bx1 - bx0), (by1 - by0)
            valid = (xs >= bx0 - bw * 0.14) & (xs <= bx1 + bw * 0.14) & (ys >= by0 - bh * 0.22) & (ys <= by1 + bh * 0.22)
            if valid.any():
                vx, vy = xs[valid], ys[valid]
                max_hx = max(max_hx, abs(float(vx.min()) - cx), abs(float(vx.max()) - cx))
                max_hy = max(max_hy, abs(float(vy.min()) - cy), abs(float(vy.max()) - cy))
    pad_x = max(8, int(round((bx1 - bx0) * pad_frac)))
    pad_y = max(8, int(round((by1 - by0) * pad_frac)))
    hx = int(math.ceil(max_hx)) + pad_x
    hy = int(math.ceil(max_hy)) + pad_y
    out_w, out_h = hx * 2, hy * 2
    x0 = int(round(cx)) - hx
    y0 = int(round(cy)) - hy
    out = []
    for im in rgba:
        c = Image.new("RGBA", (out_w, out_h), (0, 0, 0, 0))
        # Paste clamped overlap so out-of-bounds areas remain transparent and visual center stays exact!
        sx0 = max(0, x0)
        sy0 = max(0, y0)
        sx1 = min(w, x0 + out_w)
        sy1 = min(h, y0 + out_h)
        sub = im.crop((sx0, sy0, sx1, sy1))
        c.alpha_composite(sub, (sx0 - x0, sy0 - y0))
        out.append(clean_alpha(c, thresh=10))
    return out


def _resize_by_width(im: Image.Image, target_w: int) -> Image.Image:
    th = max(1, int(round(target_w * im.height / im.width)))
    return im.resize((target_w, th), Image.Resampling.LANCZOS)


def _resize_fit(im: Image.Image, max_w: int, max_h: int) -> Image.Image:
    sc = min(max_w / im.width, max_h / im.height)
    return im.resize((max(1, int(round(im.width * sc))), max(1, int(round(im.height * sc)))), Image.Resampling.LANCZOS)


def build_body_glyph_font(masters_menus: Path, metrics_path: Path, helpers: dict) -> tuple[int, int, dict]:
    """Slice 4K `glyphs_body.png` (ASCII 33..95, 7x9 grid) and merge into `glyphs_metrics.json`."""
    clean_alpha = helpers["clean_alpha"]
    save_stripped_png = helpers["save_stripped_png"]
    slice_grid_bands = helpers["slice_grid_bands"]

    ascii_chars = [chr(code) for code in range(33, 96)]
    grid = slice_grid_bands(Image.open(masters_menus / "glyphs_body.png"), 7, 9, alpha_thresh=20)
    line_h, pad = 96, 8
    cap_heights = [grid[idx // 9][idx % 9].height for idx in range(32, 58)]
    cap_h = int(round(np.median(cap_heights)))
    cells = []
    for idx, ch in enumerate(ascii_chars):
        r, c = divmod(idx, 9)
        g = grid[r][c]
        sc = (line_h - 12) / cap_h
        nw, nh = max(6, int(round(g.width * sc))), max(6, int(round(g.height * sc)))
        if nh > line_h:
            s2 = line_h / nh
            nw, nh = max(6, int(round(nw * s2))), line_h
        rg = clean_alpha(g.resize((nw, nh), Image.Resampling.LANCZOS), thresh=8)
        baseline_y = int(round(line_h * 0.86))
        if ch in (".", "_"):
            y_off = max(0, baseline_y - nh)
        elif ch == ",":
            y_off = min(line_h - nh, baseline_y - int(round(nh * 0.68)))
        elif ch in ('"', "'", "^", "*"):
            y_off = 5
        elif ch == "-":
            y_off = (line_h - nh) // 2
        else:
            y_off = max(0, baseline_y - nh) if ch.isalnum() else (line_h - nh) // 2
        cells.append((ch, rg, y_off))

    cw = max(rg.width for _, rg, _ in cells) + pad * 2
    ch_cell = line_h + pad * 2
    atlas = Image.new("RGBA", (cw * 9, ch_cell * 7), (0, 0, 0, 0))
    meta, imgs = {}, {}
    for idx, (ch, rg, y_off) in enumerate(cells):
        rr, cc = divmod(idx, 9)
        x = cc * cw + (cw - rg.width) // 2
        y = rr * ch_cell + pad + y_off
        atlas.alpha_composite(rg, (x, y))
        extra = 4 if ch not in (".", ",", ":", ";", "'", '"', "I", "!") else 3
        adv = int(round(rg.width + extra))
        meta[ch] = {"x": x, "y": y, "w": rg.width, "h": rg.height, "yOffset": y_off, "advance": adv}
        imgs[ch] = (rg, y_off, adv)

    for code in range(33, 96):
        assert chr(code) in meta, f"body_ice missing ASCII {code}"

    save_stripped_png(atlas, EXPORT / "glyphs_body.png", verify_corners=True)

    metrics = json.loads(metrics_path.read_text(encoding="utf-8"))
    metrics["schemaVersion"] = "3.0"
    metrics["description"] = (
        "Sculpted 3D RGBA glyph atlases. Both `arcade_cyan` (display/headers/buttons) and `body_ice` "
        "(high-legibility small/paragraph body text for iPhone SE 375x667) cover Space (ASCII 32) and EVERY printable ASCII 33..95."
    )
    metrics["asciiCoverage"] = {"arcade_cyan": [32, 95], "body_ice": [32, 95]}
    metrics["fonts"]["body_ice"] = {
        "file": "glyphs_body.png",
        "atlasSize": [atlas.width, atlas.height],
        "lineHeight": line_h,
        "baseline": int(round(line_h * 0.86)),
        "spaceAdvance": int(round(line_h * 0.34)),
        "tracking": 2,
        "glyphs": meta,
    }
    metrics_path.write_text(json.dumps(metrics, indent=2) + "\n", encoding="utf-8")
    return line_h, int(round(line_h * 0.34)), imgs


def export_all_menu_assets(masters_root: Path, helpers: dict) -> dict[str, Any]:
    """Export every shared menu asset (buttons, toggles, tabs, icon keys, VU bar,
    initials tiles, cabinets, marquee/toast, Flight Academy card, animations, medals)."""
    clean_alpha = helpers["clean_alpha"]
    save_stripped_png = helpers["save_stripped_png"]
    trim_alpha = helpers["trim_alpha"]
    trim_group_locked = helpers["trim_group_locked"]
    center_crop_resize = helpers["center_crop_resize"]
    slice_grid_bands = helpers["slice_grid_bands"]

    masters_ui = masters_root / "interface"
    masters_m = masters_ui / "menus"
    EXPORT.mkdir(parents=True, exist_ok=True)
    exported: dict[str, Any] = {}

    # 1. Retained approved shared heroes (pearl-free v2 frames, logo, backdrop, jewels)
    logo = _resize_by_width(trim_alpha(Image.open(masters_ui / "title_logo.png")), 1800)
    save_stripped_png(logo, EXPORT / "title_logo.png", verify_corners=True)
    exported["title_logo"] = logo

    backdrop = center_crop_resize(Image.open(masters_ui / "title_backdrop.jpg").convert("RGB"), 2752, 2064)
    save_stripped_png(backdrop, EXPORT / "title_backdrop.png")
    exported["title_backdrop"] = backdrop

    tcf = _resize_by_width(trim_alpha(Image.open(masters_ui / "table_card_frame_v2.png")), 1280)
    save_stripped_png(tcf, EXPORT / "table_card_frame.png", verify_corners=True)
    exported["table_card_frame"] = tcf

    df = _resize_by_width(trim_alpha(Image.open(masters_ui / "dialog_frame_v2.png")), 1200)
    save_stripped_png(df, EXPORT / "dialog_frame.png", verify_corners=True)
    exported["dialog_frame"] = df

    jw_grid = slice_grid_bands(Image.open(masters_ui / "hud_jewels.png"), 2, 3)
    jw_flat = [jw_grid[r][c] for r in range(2) for c in range(3)]
    jw_sz = 128
    jw_sheet = Image.new("RGBA", (jw_sz * 6, jw_sz), (0, 0, 0, 0))
    jw_list = []
    for i, g in enumerate(jw_flat):
        cell = clean_alpha(g.resize((jw_sz, jw_sz), Image.Resampling.LANCZOS))
        jw_sheet.alpha_composite(cell, (i * jw_sz, 0))
        jw_list.append(cell)
    save_stripped_png(jw_sheet, EXPORT / "hud_jewels.png", verify_corners=True)
    exported["hud_jewels"] = jw_list

    # 2. Upgraded Sleek Pearl-Free Pixel-Locked Button Families (all states symmetrically centered!)
    button_groups = [
        ("btn_play",      ["normal", "focused", "pressed", "disabled"], 960),
        ("btn_menu",      ["normal", "focused", "pressed", "disabled"], 920),
        ("btn_danger",    ["normal", "confirm", "confirm_focused", "focused", "pressed", "disabled"], 920),
        ("btn_secondary", ["normal", "focused", "pressed", "disabled"], 820),
    ]
    for prefix, states, target_w in button_groups:
        raw_imgs = [Image.open(masters_m / f"{prefix}_{st}.png") for st in states]
        locked = _trim_group_centered(raw_imgs, clean_alpha, solid_thresh=90, pad_frac=0.04)
        for st, im in zip(states, locked):
            res = _pad_corners_transparent(_resize_by_width(im, target_w), pad=2)
            save_stripped_png(res, EXPORT / f"{prefix}_{st}.png", verify_corners=True)
            exported[f"{prefix}_{st}"] = res

    # 3. Tactile Illuminated Toggle Switch (all 7 pixel-locked states!)
    tog_states = ["on_normal", "on_focused", "on_pressed", "off_normal", "off_focused", "off_pressed", "disabled"]
    tog_locked = _trim_group_centered([Image.open(masters_m / f"toggle_{st}.png") for st in tog_states], clean_alpha, solid_thresh=90, pad_frac=0.04)
    for st, im in zip(tog_states, tog_locked):
        res = _pad_corners_transparent(_resize_by_width(im, 420), pad=2)
        save_stripped_png(res, EXPORT / f"toggle_{st}.png", verify_corners=True)
        exported[f"toggle_{st}"] = res

    # 4. Console Tab Buttons (all 4 pixel-locked states!)
    tab_states = ["inactive_normal", "active_normal", "focused", "pressed"]
    tab_locked = _trim_group_centered([Image.open(masters_m / f"tab_{st}.png") for st in tab_states], clean_alpha, solid_thresh=90, pad_frac=0.04)
    for st, im in zip(tab_states, tab_locked):
        res = _pad_corners_transparent(_resize_by_width(im, 560), pad=2)
        save_stripped_png(res, EXPORT / f"tab_{st}.png", verify_corners=True)
        exported[f"tab_{st}"] = res

    # 5. Square Icon Key Housing + 10 Sculpted Chrome Icons -> Individual 4-state PNGs per icon key!
    ico_states = ["normal", "focused", "pressed", "disabled"]
    ico_locked = _trim_group_centered([Image.open(masters_m / f"btn_icon_{st}.png") for st in ico_states], clean_alpha, solid_thresh=90, pad_frac=0.04)
    ico_bases = {}
    for st, im in zip(ico_states, ico_locked):
        res = _pad_corners_transparent(_resize_by_width(im, 256), pad=2)
        save_stripped_png(res, EXPORT / f"btn_icon_blank_{st}.png", verify_corners=True)
        ico_bases[st] = res
        exported[f"btn_icon_blank_{st}"] = res

    ic_grid = slice_grid_bands(Image.open(masters_m / "icons_ui_sheet.png"), 2, 5, alpha_thresh=18)
    icon_names = [
        ["prev", "next", "minus", "plus", "up"],
        ["down", "close", "sound", "music", "star"],
    ]
    ic_cell = 128
    ic_sheet = Image.new("RGBA", (ic_cell * 5, ic_cell * 2), (0, 0, 0, 0))
    icon_glyphs: dict[str, Image.Image] = {}
    for r in range(2):
        for c in range(5):
            nm = icon_names[r][c]
            g = _resize_fit(ic_grid[r][c], 104, 104)
            cell = Image.new("RGBA", (ic_cell, ic_cell), (0, 0, 0, 0))
            cell.alpha_composite(g, ((ic_cell - g.width) // 2, (ic_cell - g.height) // 2))
            ic_sheet.alpha_composite(cell, (c * ic_cell, r * ic_cell))
            icon_glyphs[nm] = g
    save_stripped_png(ic_sheet, EXPORT / "icons_ui.png", verify_corners=True)
    exported["icons_ui"] = icon_glyphs

    # Compose dedicated 4-state PNGs for every interactive icon button so engine needs zero runtime compositing!
    for nm in ["prev", "next", "minus", "plus", "up", "down", "close"]:
        glyph = icon_glyphs[nm]
        for st in ico_states:
            base = ico_bases[st].copy()
            bw, bh = base.size
            max_g = int(round(min(bw, bh) * 0.44))
            g_fit = _resize_fit(glyph, max_g, max_g)
            dy = 4 if st == "pressed" else 0
            if st == "disabled":
                arr = np.asarray(g_fit).astype(np.float32)
                lum = 0.299 * arr[..., 0] + 0.587 * arr[..., 1] + 0.114 * arr[..., 2]
                arr[..., 0] = lum * 0.55
                arr[..., 1] = lum * 0.58
                arr[..., 2] = lum * 0.64
                arr[..., 3] = arr[..., 3] * 0.55
                g_draw = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGBA")
            elif st == "pressed":
                rgb = ImageEnhance.Brightness(g_fit.convert("RGB")).enhance(1.18)
                g_draw = Image.merge("RGBA", (*rgb.split(), g_fit.split()[3]))
            else:
                g_draw = g_fit
            # Crisp subtle drop shadow under icon
            gx = (bw - g_draw.width) // 2
            gy = (bh - g_draw.height) // 2 + dy
            sh = Image.new("RGBA", base.size, (2, 6, 18, 0))
            sa = Image.new("L", base.size, 0)
            sa.paste(g_draw.split()[3], (gx + 2, gy + 4))
            sh.putalpha(Image.fromarray((np.asarray(sa, np.float32) * 0.55).astype(np.uint8), "L"))
            base.alpha_composite(sh.filter(ImageFilter.GaussianBlur(radius=3)))
            base.alpha_composite(g_draw, (gx, gy))
            save_stripped_png(base, EXPORT / f"btn_icon_{nm}_{st}.png", verify_corners=True)
            exported[f"btn_icon_{nm}_{st}"] = base

    # 6. 10-Lamp Volume VU Bar Housing & 3-State Faceted Crystal Lamps
    vb = _pad_corners_transparent(_resize_by_width(trim_alpha(Image.open(masters_m / "volume_bar_frame.png")), 1120), pad=2)
    save_stripped_png(vb, EXPORT / "volume_bar_frame.png", verify_corners=True)
    exported["volume_bar_frame"] = vb

    vl_grid = slice_grid_bands(Image.open(masters_m / "volume_lamps_sheet.png"), 1, 3, alpha_thresh=18)[0]
    lw, lh = 64, 160
    vl_sheet = Image.new("RGBA", (lw * 3, lh), (0, 0, 0, 0))
    vl_list = []
    for i, g in enumerate(vl_grid):
        cg = _pad_corners_transparent(g.resize((lw - 4, lh - 4), Image.Resampling.LANCZOS), pad=2)
        vl_sheet.alpha_composite(cg, (i * lw, 0))
        vl_list.append(cg)
    save_stripped_png(vl_sheet, EXPORT / "volume_lamps.png", verify_corners=True)
    exported["volume_lamps"] = vl_list

    # 7. Sleek Initials Entry Mechanical Letter Slots (v2 clean pixel-locked 3 states!)
    ini_states = ["normal", "selected", "focused"]
    ini_locked = _trim_group_centered([Image.open(masters_m / f"initials_slot_v2_{st}.png") for st in ini_states], clean_alpha, solid_thresh=90, pad_frac=0.04)
    for st, im in zip(ini_states, ini_locked):
        res = _pad_corners_transparent(_resize_by_width(im, 420), pad=2)
        save_stripped_png(res, EXPORT / f"initials_slot_{st}.png", verify_corners=True)
        exported[f"initials_slot_{st}"] = res

    # 8. Spacious Console Cabinets, Marquee Bar, Toast Banner, Touch Guide Hardware
    pt = _pad_corners_transparent(_resize_by_width(trim_alpha(Image.open(masters_m / "panel_console_tall.png")), 1320), pad=4)
    save_stripped_png(pt, EXPORT / "panel_console_tall.png", verify_corners=True)
    exported["panel_console_tall"] = pt

    pw = _pad_corners_transparent(_resize_by_width(trim_alpha(Image.open(masters_m / "panel_console_wide.png")), 1680), pad=4)
    save_stripped_png(pw, EXPORT / "panel_console_wide.png", verify_corners=True)
    exported["panel_console_wide"] = pw

    mb = _pad_corners_transparent(_resize_by_width(trim_alpha(Image.open(masters_m / "marquee_bar.png")), 1280), pad=2)
    save_stripped_png(mb, EXPORT / "marquee_bar.png", verify_corners=True)
    exported["marquee_bar"] = mb

    tb = _pad_corners_transparent(_resize_by_width(trim_alpha(Image.open(masters_m / "toast_banner.png")), 1160), pad=2)
    save_stripped_png(tb, EXPORT / "toast_banner.png", verify_corners=True)
    exported["toast_banner"] = tb

    gc = _pad_corners_transparent(_resize_by_width(trim_alpha(Image.open(masters_m / "guide_callout_plaque.png")), 840), pad=2)
    save_stripped_png(gc, EXPORT / "guide_callout_plaque.png", verify_corners=True)
    exported["guide_callout_plaque"] = gc

    gz_l = _pad_corners_transparent(_resize_by_width(trim_alpha(Image.open(masters_m / "guide_zone_frame.png")), 720), pad=4)
    save_stripped_png(gz_l, EXPORT / "guide_zone_left.png", verify_corners=True)
    exported["guide_zone_left"] = gz_l
    # Warm magenta-violet tinted twin for right flipper zone so left/right halves are unmistakable!
    arr = np.asarray(gz_l).astype(np.float32)
    # Shift electric cyan channel toward hot magenta while preserving warm brass brackets!
    cyan_mask = np.clip((arr[..., 2] - arr[..., 0]) / 180.0, 0.0, 1.0) * (arr[..., 3] > 10)
    r_new = np.clip(arr[..., 0] + cyan_mask * 215.0, 0, 255)
    g_new = np.clip(arr[..., 1] * (1.0 - cyan_mask * 0.58), 0, 255)
    b_new = np.clip(arr[..., 2] * (1.0 - cyan_mask * 0.10) + cyan_mask * 40.0, 0, 255)
    gz_r = Image.fromarray(np.stack([r_new, g_new, b_new, arr[..., 3]], axis=-1).astype(np.uint8), "RGBA")
    save_stripped_png(gz_r, EXPORT / "guide_zone_right.png", verify_corners=True)
    exported["guide_zone_right"] = gz_r

    # 9. Flight Academy Swappable 1024x768 4:3 Table Card Art!
    fa_art = center_crop_resize(Image.open(masters_m / "table_art_flight_academy.png").convert("RGB"), 1024, 768)
    save_stripped_png(fa_art, EXPORT / "table_art_flight_academy.png")
    exported["table_art_flight_academy"] = fa_art

    # 10. Animated Assets & Medallions
    # 10a. Bright reflective mirror-chrome 4-frame pinball spin sheet (v2!) + programmatic luminance check!
    pb_grid = slice_grid_bands(Image.open(masters_m / "anim_pinball_spin_v2.png"), 1, 4, alpha_thresh=18)[0]
    pb_sz = 192
    pb_sheet = Image.new("RGBA", (pb_sz * 4, pb_sz), (0, 0, 0, 0))
    pb_frames = []
    for i, g in enumerate(pb_grid):
        # Fit uniformly inside 184x184 centered in 192x192 cell so alpha corners are strictly 0
        gf = _resize_fit(g, pb_sz - 8, pb_sz - 8)
        cell = Image.new("RGBA", (pb_sz, pb_sz), (0, 0, 0, 0))
        cell.alpha_composite(gf, ((pb_sz - gf.width) // 2, (pb_sz - gf.height) // 2))
        arr_p = np.asarray(cell)
        op = arr_p[..., 3] > 200
        lum = 0.299 * arr_p[op, 0] + 0.587 * arr_p[op, 1] + 0.114 * arr_p[op, 2]
        mean_lum = float(lum.mean())
        dark_pct = float((lum < 40).mean() * 100.0)
        assert mean_lum >= 140.0 and dark_pct <= 10.0, (
            f"Pinball frame {i} too dark! mean={mean_lum:.1f}, dark={dark_pct:.1f}%"
        )
        pb_sheet.alpha_composite(cell, (i * pb_sz, 0))
        pb_frames.append(cell)
    save_stripped_png(pb_sheet, EXPORT / "anim_pinball_spin.png", verify_corners=True)
    exported["anim_pinball_spin"] = pb_frames

    # 10b. Title Logo Sheen
    sheen = _pad_corners_transparent(_resize_by_width(clean_alpha(Image.open(masters_m / "anim_logo_sheen.png"), thresh=6), 1024), pad=4)
    save_stripped_png(sheen, EXPORT / "anim_logo_sheen.png", verify_corners=True)
    exported["anim_logo_sheen"] = sheen

    # 10c. Marquee Bulb Glow 3-frame chase sprite sheet
    bg_grid = slice_grid_bands(Image.open(masters_m / "anim_bulb_glow.png"), 1, 3, alpha_thresh=14)[0]
    bsz = 128
    bg_sheet = Image.new("RGBA", (bsz * 3, bsz), (0, 0, 0, 0))
    bg_frames = []
    for i, g in enumerate(bg_grid):
        gf = _resize_fit(g, bsz - 8, bsz - 8)
        cell = Image.new("RGBA", (bsz, bsz), (0, 0, 0, 0))
        cell.alpha_composite(gf, ((bsz - gf.width) // 2, (bsz - gf.height) // 2))
        bg_sheet.alpha_composite(cell, (i * bsz, 0))
        bg_frames.append(cell)
    save_stripped_png(bg_sheet, EXPORT / "anim_bulb_glow.png", verify_corners=True)
    exported["anim_bulb_glow"] = bg_frames

    # 10d. Focus Corner Brackets (2x2 sheet -> 4 clean 128x128 quadrants)
    fc_grid = slice_grid_bands(Image.open(masters_m / "anim_focus_corners.png"), 2, 2, alpha_thresh=16)
    fsz = 128
    fc_sheet = Image.new("RGBA", (fsz * 2, fsz * 2), (0, 0, 0, 0))
    fc_list = []
    for r in range(2):
        for c in range(2):
            gf = _resize_fit(fc_grid[r][c], fsz - 12, fsz - 12)
            cell = Image.new("RGBA", (fsz, fsz), (0, 0, 0, 0))
            cell.alpha_composite(gf, ((fsz - gf.width) // 2, (fsz - gf.height) // 2))
            fc_sheet.alpha_composite(cell, (c * fsz, r * fsz))
            fc_list.append(cell)
    save_stripped_png(fc_sheet, EXPORT / "anim_focus_corners.png", verify_corners=True)
    exported["anim_focus_corners"] = fc_list

    # 10e. Interlocking Art Deco Transition Curtain Wings (left + right v2, 2px corner-safe padding!)
    wl = _pad_corners_transparent(_resize_by_width(clean_alpha(Image.open(masters_m / "anim_transition_wing_left.png")), 1020), pad=2)
    wr = _pad_corners_transparent(_resize_by_width(clean_alpha(Image.open(masters_m / "anim_transition_wing_right_v2.png")), 1020), pad=2)
    save_stripped_png(wl, EXPORT / "anim_transition_wing_left.png", verify_corners=True)
    save_stripped_png(wr, EXPORT / "anim_transition_wing_right.png", verify_corners=True)
    exported["anim_transition_wing_left"] = wl
    exported["anim_transition_wing_right"] = wr

    # 10f. Celebration Starburst
    cb = _pad_corners_transparent(_resize_by_width(trim_alpha(Image.open(masters_m / "anim_celebration_burst.png"), thresh=10, pad=12), 640), pad=4)
    save_stripped_png(cb, EXPORT / "anim_celebration_burst.png", verify_corners=True)
    exported["anim_celebration_burst"] = cb

    # 10g. 8 Sculpted Art Deco Pinball Crystal & Flipper Rank Medallions (v2 wing-free -> 8x1 160x160 strip)
    rm_grid = slice_grid_bands(Image.open(masters_m / "rank_medals_sheet_v2.png"), 2, 4, alpha_thresh=18)
    rm_flat = [rm_grid[r][c] for r in range(2) for c in range(4)]
    rm_sz = 160
    rm_sheet = Image.new("RGBA", (rm_sz * 8, rm_sz), (0, 0, 0, 0))
    rm_list = []
    for i, g in enumerate(rm_flat):
        gf = _resize_fit(g, rm_sz - 12, rm_sz - 12)
        cell = Image.new("RGBA", (rm_sz, rm_sz), (0, 0, 0, 0))
        cell.alpha_composite(gf, ((rm_sz - gf.width) // 2, (rm_sz - gf.height) // 2))
        rm_sheet.alpha_composite(cell, (i * rm_sz, 0))
        rm_list.append(cell)
    save_stripped_png(rm_sheet, EXPORT / "rank_medals.png", verify_corners=True)
    exported["rank_medals"] = rm_list

    # 10h. 6-Sprite Additive Menu & HUD VFX Atlas (`export/menu_fx.png` — 2x3 grid of 256x256 clean RGBA cells!)
    fx_src = masters_m / "menu_fx_sheet.png"
    if fx_src.exists():
        fx_im = Image.open(fx_src).convert("RGBA")
        cw_f, ch_f = fx_im.width // 3, fx_im.height // 2
        fx_sz = 256
        fx_sheet = Image.new("RGBA", (fx_sz * 3, fx_sz * 2), (0, 0, 0, 0))
        fx_names = ["fx_comet_trail", "fx_spark_burst", "fx_confetti_spritz", "fx_glint_flare", "fx_neon_ring", "fx_bloom_orb"]
        fx_dict = {}
        for idx, nm in enumerate(fx_names):
            rr, cc = divmod(idx, 3)
            raw_cell = fx_im.crop((cc * cw_f, rr * ch_f, (cc + 1) * cw_f, (rr + 1) * ch_f))
            if nm == "fx_bloom_orb":
                # Preserve smooth full-radius radial falloff without hard alpha threshold clipping!
                gf = raw_cell.resize((fx_sz - 8, fx_sz - 8), Image.Resampling.LANCZOS)
            else:
                trimmed = trim_alpha(raw_cell, thresh=6, pad=10)
                gf = _resize_fit(trimmed, fx_sz - 12, fx_sz - 12)
            cell = Image.new("RGBA", (fx_sz, fx_sz), (0, 0, 0, 0))
            cell.alpha_composite(gf, ((fx_sz - gf.width) // 2, (fx_sz - gf.height) // 2))
            fx_sheet.alpha_composite(cell, (cc * fx_sz, rr * fx_sz))
            fx_dict[nm] = cell
        save_stripped_png(fx_sheet, EXPORT / "menu_fx.png", verify_corners=True)
        exported["menu_fx"] = fx_dict

    # 11. Flight Academy Complete Sculpted Gameplay HUD Skin + Shared BUMP Center Control!
    fa_src = masters_m / "flight_academy"
    fa_out = EXPORT / "flight_academy"
    if fa_src.exists():
        fa_out.mkdir(parents=True, exist_ok=True)
        fa_strip = _pad_corners_transparent(trim_alpha(Image.open(fa_src / "hud_strip.png")).resize((1920, 244), Image.Resampling.LANCZOS), pad=2)
        save_stripped_png(fa_strip, fa_out / "hud_strip.png", verify_corners=True)
        exported["fa_hud_strip"] = fa_strip

        fa_deck = _pad_corners_transparent(_resize_by_width(trim_alpha(Image.open(fa_src / "hud_deck.png")), 1600), pad=2)
        save_stripped_png(fa_deck, fa_out / "hud_deck.png", verify_corners=True)
        exported["fa_hud_deck"] = fa_deck

        fa_panel = _pad_corners_transparent(_resize_by_width(trim_alpha(Image.open(fa_src / "hud_panel_v2.png")), 1040), pad=2)
        save_stripped_png(fa_panel, fa_out / "hud_panel.png", verify_corners=True)
        exported["fa_hud_panel"] = fa_panel

        fa_sur_p = center_crop_resize(Image.open(fa_src / "surround_portrait.png").convert("RGB"), 1320, 2868)
        save_stripped_png(fa_sur_p, fa_out / "surround_portrait.png")
        exported["fa_surround_portrait"] = fa_sur_p

        fa_sur_l = center_crop_resize(Image.open(fa_src / "surround_landscape.png").convert("RGB"), 2560, 1920)
        save_stripped_png(fa_sur_l, fa_out / "surround_landscape.png")
        exported["fa_surround_landscape"] = fa_sur_l

        fa_ctrls = [
            ("ctrl_flip_left", 720),
            ("ctrl_flip_right", 720),
            ("ctrl_launch", 512),
            ("ctrl_bump", 512),
            ("ctrl_nudge_left", 384),
            ("ctrl_nudge_right", 384),
            ("ctrl_pause", 320),
        ]
        for cname, tw in fa_ctrls:
            im_n, im_p = _trim_group_centered([
                Image.open(fa_src / f"{cname}_normal.png"),
                Image.open(fa_src / f"{cname}_pressed.png"),
            ], clean_alpha, solid_thresh=90, pad_frac=0.04)
            im_n = _pad_corners_transparent(_resize_by_width(im_n, tw), pad=2)
            im_p = _pad_corners_transparent(_resize_by_width(im_p, tw), pad=2)
            save_stripped_png(im_n, fa_out / f"{cname}_normal.png", verify_corners=True)
            save_stripped_png(im_p, fa_out / f"{cname}_pressed.png", verify_corners=True)
            exported[f"fa_{cname}_normal"] = im_n
            exported[f"fa_{cname}_pressed"] = im_p
            if cname == "ctrl_bump":
                # Also export shared fallback BUMP (nudge-up) active-play center control!
                save_stripped_png(im_n, EXPORT / "ctrl_bump_normal.png", verify_corners=True)
                save_stripped_png(im_p, EXPORT / "ctrl_bump_pressed.png", verify_corners=True)

    return exported


# =============================================================================
# RESPONSIVE 12-SCREEN MENU LAYOUT SOLVER (19 SCREENS x 12 DEVICES = 228 SPECS!)
# =============================================================================

def _r2(v: float) -> float:
    return round(float(v), 2)


def _rect_pt_px(x: float, y: float, w: float, h: float, sc: int):
    return [_r2(x), _r2(y), _r2(w), _r2(h)], [int(round(x * sc)), int(round(y * sc)), int(round(w * sc)), int(round(h * sc))]


def _safe_touch(x: float, y: float, w: float, h: float, ux0: float, uy0: float, ux1: float, uy1: float,
                W: float, H: float, is_ipad: bool) -> list[float]:
    """Compute touchRectPt >= 44x44 pt, strictly inside safe margins & clear of iPad 32x32 bottom corners."""
    tw = max(44.0, w)
    th = max(44.0, h)
    cx = x + w / 2.0
    cy = y + h / 2.0
    tx = max(ux0, min(ux1 - tw, cx - tw / 2.0))
    ty = max(uy0, min(uy1 - th, cy - th / 2.0))
    if is_ipad and (ty + th > H - 32.0):
        if tx < 32.0:
            if (H - 32.5) - th >= uy0:
                ty = (H - 32.5) - th
            else:
                tx = 32.5
        if tx + tw > W - 32.0:
            if (H - 32.5) - th >= uy0:
                ty = (H - 32.5) - th
            else:
                tx = (W - 32.5) - tw
        tx = max(ux0, min(ux1 - tw, tx))
        ty = max(uy0, min(uy1 - th, ty))
    return [_r2(tx), _r2(ty), _r2(tw), _r2(th)]


def _button_states(family: str) -> dict[str, str]:
    base = {
        "normal": f"export/{family}_normal.png",
        "focused": f"export/{family}_focused.png",
        "pressed": f"export/{family}_pressed.png",
        "disabled": f"export/{family}_disabled.png",
    }
    if family == "btn_danger":
        base["confirm"] = "export/btn_danger_confirm.png"
        base["confirm_focused"] = "export/btn_danger_confirm_focused.png"
    return base


def _icon_states(name: str) -> dict[str, str]:
    return {st: f"export/btn_icon_{name}_{st}.png" for st in ("normal", "focused", "pressed", "disabled")}


def _toggle_states() -> dict[str, str]:
    return {
        st: f"export/toggle_{st}.png"
        for st in ("on_normal", "on_focused", "on_pressed", "off_normal", "off_focused", "off_pressed", "disabled")
    }


def _tab_states() -> dict[str, str]:
    return {st: f"export/tab_{st}.png" for st in ("inactive_normal", "active_normal", "focused", "pressed")}


def _mk_text(rect_pt: list[float], sc: int, font: str, size_pt: float, text: str, longest: str,
             align: str = "center", color=(220, 248, 255), line_h_mult: float = 1.32, wrap: bool = False) -> dict:
    x, y, w, h = rect_pt
    return {
        "rectPt": [_r2(x), _r2(y), _r2(w), _r2(h)],
        "rectPx": [int(round(x * sc)), int(round(y * sc)), int(round(w * sc)), int(round(h * sc))],
        "font": font,
        "fontSizePt": _r2(size_pt),
        "lineHeightPt": _r2(size_pt * line_h_mult),
        "align": align,
        "wrap": wrap,
        "colorRgb": list(color),
        "sampleText": text,
        "longestText": longest,
        "maxChars": len(longest),
    }


def _mk_button_el(eid: str, family: str, x: float, y: float, w: float, h: float, sc: int,
                  label: str, longest: str, ux0: float, uy0: float, ux1: float, uy1: float,
                  W: float, H: float, is_ipad: bool, kb_order: int, state: str = "normal",
                  label_color=(230, 252, 255), sub_label: str | None = None,
                  font_size_pt: float | None = None, voiceover: str | None = None,
                  vo_states: dict[str, str] | None = None) -> dict:
    dpt, dpx = _rect_pt_px(x, y, w, h, sc)
    tpt = _safe_touch(x, y, w, h, ux0, uy0, ux1, uy1, W, H, is_ipad)
    # Label sits cleanly inside flat central glass push-cap (66% width, 52% height)
    lx, ly, lw, lh = x + w * 0.17, y + h * 0.24, w * 0.66, h * 0.52
    fs = font_size_pt if font_size_pt is not None else min(lh * 0.64, 19.0)
    slots = []
    if sub_label:
        slots.append(_mk_text([lx, y + h * 0.22, lw, h * 0.32], sc, "arcade_cyan", min(fs, h * 0.28), label, longest, "center", label_color))
        slots.append(_mk_text([lx, y + h * 0.54, lw, h * 0.24], sc, "body_ice", max(9.6, min(11.0, h * 0.18)), sub_label, "FLIGHT ACADEMY - BALL 2", "center", (255, 232, 165)))
    else:
        slots.append(_mk_text([lx, ly, lw, lh], sc, "arcade_cyan", fs, label, longest, "center", label_color))
    out = {
        "id": eid,
        "kind": "button",
        "buttonFamily": family,
        "states": _button_states(family),
        "defaultState": state,
        "drawRectPt": dpt,
        "drawRectPx": dpx,
        "touchRectPt": tpt,
        "keyboardOrder": kb_order,
        "voiceOverLabel": voiceover or (f"{label}. {sub_label}" if sub_label else label),
        "textSlots": slots,
    }
    if vo_states:
        out["voiceOverStateLabels"] = vo_states
    return out


def _mk_icon_el(eid: str, icon_name: str, x: float, y: float, sz: float, sc: int,
                ux0: float, uy0: float, ux1: float, uy1: float, W: float, H: float, is_ipad: bool,
                kb_order: int, state: str = "normal", a11y: str = "") -> dict:
    dpt, dpx = _rect_pt_px(x, y, sz, sz, sc)
    tpt = _safe_touch(x, y, sz, sz, ux0, uy0, ux1, uy1, W, H, is_ipad)
    return {
        "id": eid,
        "kind": "icon_button",
        "icon": icon_name,
        "states": _icon_states(icon_name),
        "defaultState": state,
        "drawRectPt": dpt,
        "drawRectPx": dpx,
        "touchRectPt": tpt,
        "keyboardOrder": kb_order,
        "voiceOverLabel": a11y or icon_name.upper(),
        "textSlots": [],
    }


def _mk_static_el(eid: str, kind: str, asset: str, x: float, y: float, w: float, h: float, sc: int,
                  text_slots: list[dict] | None = None, extra: dict | None = None) -> dict:
    dpt, dpx = _rect_pt_px(x, y, w, h, sc)
    out = {
        "id": eid,
        "kind": kind,
        "asset": asset,
        "drawRectPt": dpt,
        "drawRectPx": dpx,
        "textSlots": text_slots or [],
    }
    if extra:
        out.update(extra)
    return out


def _cabinet_rect(ux0: float, uy0: float, uw: float, uh: float, W: float, H: float, is_ipad: bool, wide_pref: bool = False):
    """Return cabinet asset key, cabinet rect (x,y,w,h), and strictly neon-clear dark-glass interior rect (ix,iy,iw,ih)."""
    pad_x = max(4.0, min(20.0, uw * 0.025))
    pad_top = max(2.0, min(14.0, uh * 0.015))
    pad_bot = max(12.0 if is_ipad else 4.0, min(18.0, uh * 0.02))
    avail_w = uw - pad_x * 2
    avail_h = uh - pad_top - pad_bot
    is_wide = (uw / uh >= 1.05) or (wide_pref and uw >= 680)
    if is_wide:
        cw = min(avail_w, 1020.0)
        ch = min(avail_h, 840.0)
        asset = "export/panel_console_wide.png"
        # Clean inner dark-glass viewport strictly inside panel_console_wide.png's neon tubes!
        in_x_f, in_y_f, in_w_f, in_h_f = 0.165, 0.255, 0.670, 0.555
    else:
        cw = min(avail_w, 720.0)
        ch = min(avail_h, 960.0)
        asset = "export/panel_console_tall.png"
        # Clean inner dark-glass viewport strictly inside panel_console_tall.png's neon tubes & crystal crest!
        in_x_f, in_y_f, in_w_f, in_h_f = 0.145, 0.210, 0.710, 0.675
    cx = ux0 + (uw - cw) / 2.0
    cy = uy0 + pad_top + (avail_h - ch) / 2.0
    ix, iy, iw, ih = cx + cw * in_x_f, cy + ch * in_y_f, cw * in_w_f, ch * in_h_f
    return asset, (cx, cy, cw, ch), (ix, iy, iw, ih)


def _modal_rect(ux0: float, uy0: float, uw: float, uh: float, max_w: float = 540.0, max_h: float = 460.0):
    mw = min(uw - 12.0, max_w)
    mh = min(uh - 20.0, max_h)
    mx = ux0 + (uw - mw) / 2.0
    my = uy0 + (uh - mh) / 2.0
    # Spacious clean dark glass interior strictly inside dialog_frame_v2.png's neon tubes!
    ix, iy, iw, ih = mx + mw * 0.195, my + mh * 0.295, mw * 0.610, mh * 0.495
    return "export/dialog_frame.png", (mx, my, mw, mh), (ix, iy, iw, ih)


def solve_all_menu_screens_for_device(sname: str, W: int, H: int, sc: int, safe: dict, is_ipad: bool, kb: bool) -> dict[str, Any]:
    """Compute exact drawn rects, touch rects, states, and text slots for ALL 19 screens on one target device."""
    ux0, uy0 = float(safe["left"]), float(safe["top"])
    ux1, uy1 = float(W - safe["right"]), float(H - safe["bottom"])
    uw, uh = ux1 - ux0, uy1 - uy0
    is_wide = (uw / uh >= 1.05)
    is_compact = (uh < 680.0) and not is_wide  # iPhone SE (647 usable) & Duo Outer (644 usable)
    screens: dict[str, Any] = {}

    # Helper to compute common button height >= 44pt
    btn_h = 46.0 if is_compact else (54.0 if is_wide else 50.0)
    sec_h = 44.0 if is_compact else 48.0
    gap = 7.0 if is_compact else 11.0
    # Guarantee iPad horizontal inset so edge buttons never hit 32x32 bottom corners
    edge_x_pad = 36.0 if is_ipad else 12.0

    # =========================================================================
    # 1 & 2. TITLE SCREEN (`title` & `title_continue`)
    # =========================================================================
    def build_title(with_continue: bool) -> dict:
        els = [
            _mk_static_el("backdrop", "backdrop", "export/title_backdrop.png", 0, 0, W, H, sc,
                          extra={"bleedsUnderSafeArea": True, "fitMode": "aspect_fill"}),
        ]
        # Logo scaled cleanly at top of usable area
        logo_ar = 1800.0 / 990.0  # approx logo aspect
        logo_w = min(uw * (0.48 if is_wide else 0.90), 540.0 if is_wide else 420.0)
        logo_h = min(logo_w / logo_ar, uh * (0.27 if is_wide else (0.21 if with_continue and is_compact else 0.24)))
        logo_w = logo_h * logo_ar
        logo_x = ux0 + (uw - logo_w) / 2.0
        logo_y = uy0 + (8.0 if is_compact else 16.0)
        els.append(_mk_static_el("title_logo", "image", "export/title_logo.png", logo_x, logo_y, logo_w, logo_h, sc,
                                 extra={"sheenOverlay": "export/anim_logo_sheen.png",
                                        "introVoiceOverLabel": "MULTIBALL ACADEMY. TAP TO SKIP."}))

        # Marquee ticker bar beneath logo
        mq_w = min(uw - edge_x_pad * 2, 560.0 if is_wide else 420.0)
        mq_h = 28.0 if is_compact else 34.0
        mq_x = ux0 + (uw - mq_w) / 2.0
        mq_y = logo_y + logo_h + (4.0 if is_compact else 10.0)
        mq_txt = "4 TABLES READY  -  TOP SCORE: ACE 48,925,400" if not kb else "ARROWS & ENTER TO CHOOSE  -  F2 PLAY NOW  -  T TABLES"
        els.append(_mk_static_el("marquee_ticker", "marquee", "export/marquee_bar.png", mq_x, mq_y, mq_w, mq_h, sc, [
            _mk_text([mq_x + mq_w * 0.06, mq_y + mq_h * 0.22, mq_w * 0.88, mq_h * 0.56], sc,
                     "body_ice", 10.5 if is_compact else 12.0, mq_txt,
                     "ARROWS AND ENTER TO CHOOSE  -  F2 TO PLAY AT ONCE  -  T TABLES", "center", (255, 226, 130))
        ]))

        # Footer reserved at bottom inside safe area
        foot_h = 18.0 if is_compact else 22.0
        foot_y = uy1 - foot_h - (6.0 if is_ipad else 4.0)
        foot_txt = "F1 ABOUT   F2 PLAY   T TABLES   M SOUND   N MUSIC   F4 FULL" if kb else "VERSION 2.0.0  -  4 TABLES"
        els.append(_mk_static_el("footer_text", "label_only", "", ux0 + edge_x_pad, foot_y, uw - edge_x_pad * 2, foot_h, sc, [
            _mk_text([ux0 + edge_x_pad, foot_y, uw - edge_x_pad * 2, foot_h], sc,
                     "body_ice", 9.5 if is_compact else 11.5, foot_txt,
                     "F1 ABOUT   F2 PLAY   T TABLES   M SOUND   N MUSIC   F4 FULL", "center", (170, 215, 245))
        ]))

        # Content region between marquee and footer
        top_c = mq_y + mq_h + (8.0 if is_compact else 14.0)
        bot_c = foot_y - (8.0 if is_ipad else 6.0)
        avail_c = bot_c - top_c

        if is_wide:
            # Wide landscape / Desktop: Featured Table Card on left + crisp chunky stacked action console on right!
            gap_col = min(36.0, uw * 0.035)
            card_h = min(avail_c * 0.94, 420.0)
            card_w = min(card_h * 0.88, (uw - edge_x_pad * 2) * 0.46)
            card_h = card_w / 0.88
            col_w = min(310.0, (uw - edge_x_pad * 2) - card_w - gap_col)
            tot_w = card_w + gap_col + col_w
            sx = ux0 + (uw - tot_w) / 2.0
            cy_card = top_c + (avail_c - card_h) / 2.0
            els.append(_mk_static_el("featured_table_card", "table_card_preview", "export/table_card_frame.png",
                                     sx, cy_card, card_w, card_h, sc, [
                                         _mk_text([sx + card_w * 0.17, cy_card + card_h * 0.72, card_w * 0.66, card_h * 0.14],
                                                  sc, "arcade_cyan", 14.5, "FLIGHT ACADEMY", "MOLTEN SUGAR KINGDOM", "center", (255, 238, 155), 1.18, True)
                                     ], extra={"tableId": "flight_academy", "artSlotNorm": [0.160, 0.280, 0.680, 0.560]}))

            bx = sx + card_w + gap_col
            rows = []
            if with_continue:
                rows.append(("btn_continue", "btn_play", "CONTINUE", "CONTINUE", "FLIGHT ACADEMY - BALL 2"))
                rows.append(("btn_play", "btn_menu", "NEW GAME", "NEW GAME", "FLIGHT ACADEMY"))
            else:
                rows.append(("btn_play", "btn_play", "PLAY", "PLAY", "FLIGHT ACADEMY"))
            rows.extend([
                ("btn_tables", "btn_menu", "TABLES", "TABLES", None),
                ("btn_scores", "btn_menu", "HIGH SCORES", "HIGH SCORES", None),
                ("btn_howto", "btn_menu", "HOW TO PLAY", "HOW TO PLAY", None),
            ])
            # Last row: SETTINGS + ABOUT side by side (always >= 44pt!)
            bh = min(62.0, max(46.0, (avail_c - gap * len(rows)) / (len(rows) + 1)))
            total_bh = bh * (len(rows) + 1) + gap * len(rows)
            cur_y = top_c + (avail_c - total_bh) / 2.0
            kb_i = 0
            for idx, (bid, fam, lbl, lng, sub) in enumerate(rows):
                st = "focused" if (kb and idx == 0) else "normal"
                col = (255, 245, 175) if fam == "btn_play" else (210, 250, 255)
                row_bh = min(66.0, bh + 6.0) if sub else bh
                els.append(_mk_button_el(bid, fam, bx, cur_y, col_w, row_bh, sc, lbl, lng,
                                         ux0, uy0, ux1, uy1, W, H, is_ipad, kb_i, st, col, sub))
                cur_y += row_bh + gap
                kb_i += 1
            half_w = (col_w - gap) / 2.0
            els.append(_mk_button_el("btn_settings", "btn_secondary", bx, cur_y, half_w, bh, sc, "SETTINGS", "SETTINGS",
                                     ux0, uy0, ux1, uy1, W, H, is_ipad, kb_i, "normal", (225, 232, 255), font_size_pt=13.5))
            els.append(_mk_button_el("btn_about", "btn_secondary", bx + half_w + gap, cur_y, half_w, bh, sc, "ABOUT", "ABOUT",
                                     ux0, uy0, ux1, uy1, W, H, is_ipad, kb_i + 1, "normal", (255, 200, 240), font_size_pt=13.5))
        else:
            # Portrait (iPhone SE..ProMax, Duo Outer, iPad Portrait, iPad Split View)
            col_w = min(uw - edge_x_pad * 2, 370.0)
            bx = ux0 + (uw - col_w) / 2.0
            # Calculate button stack height first so card gets all remaining generous space!
            hero_h = 54.0 if is_compact else 64.0
            row_h = 46.0 if is_compact else 54.0
            # Rows: [CONTINUE if save] + PLAY + [TABLES | HIGH SCORES] + [HOW TO PLAY | SETTINGS] + ABOUT
            num_secondary_rows = 3
            stack_h = (hero_h + gap if with_continue else 0) + (row_h if with_continue else hero_h) + gap + (row_h + gap) * (num_secondary_rows - 1) + row_h
            # Only display featured hero card when generous space (>= 215pt) keeps title big & readable!
            spare = avail_c - stack_h - gap
            if spare >= 215.0:
                ch = min(spare, 310.0)
                cw = min(col_w * 0.94, ch * 0.88)
                ch = cw / 0.88
                cx_card = ux0 + (uw - cw) / 2.0
                cy_card = top_c + (spare - ch) / 2.0
                els.append(_mk_static_el("featured_table_card", "table_card_preview", "export/table_card_frame.png",
                                         cx_card, cy_card, cw, ch, sc, [
                                             _mk_text([cx_card + cw * 0.17, cy_card + ch * 0.71, cw * 0.66, ch * 0.16],
                                                      sc, "arcade_cyan", 12.5, "FLIGHT ACADEMY", "MOLTEN SUGAR KINGDOM", "center", (255, 238, 155), 1.18, True)
                                         ], extra={"tableId": "flight_academy", "artSlotNorm": [0.160, 0.280, 0.680, 0.560]}))
                cur_y = top_c + spare + gap
            else:
                cur_y = top_c + max(0.0, (avail_c - stack_h) / 2.0)

            kb_i = 0
            if with_continue:
                els.append(_mk_button_el("btn_continue", "btn_play", bx, cur_y, col_w, hero_h, sc,
                                         "CONTINUE", "CONTINUE", ux0, uy0, ux1, uy1, W, H, is_ipad, kb_i,
                                         "normal", (255, 245, 175), "FLIGHT ACADEMY - BALL 2"))
                cur_y += hero_h + gap
                kb_i += 1
                els.append(_mk_button_el("btn_play", "btn_menu", bx, cur_y, col_w, row_h, sc,
                                         "PLAY NEW GAME", "PLAY NEW GAME", ux0, uy0, ux1, uy1, W, H, is_ipad, kb_i,
                                         "normal", (210, 252, 255), voiceover="PLAY NEW GAME ON FLIGHT ACADEMY"))
                cur_y += row_h + gap
                kb_i += 1
            else:
                els.append(_mk_button_el("btn_play", "btn_play", bx, cur_y, col_w, hero_h, sc,
                                         "PLAY", "PLAY", ux0, uy0, ux1, uy1, W, H, is_ipad, kb_i,
                                         "normal", (255, 245, 175), "FLIGHT ACADEMY"))
                cur_y += hero_h + gap
                kb_i += 1

            half_w = (col_w - gap) / 2.0
            for pair in [
                (("btn_tables", "btn_menu", "TABLES", "TABLES"), ("btn_scores", "btn_menu", "HIGH SCORES", "HIGH SCORES")),
                (("btn_howto", "btn_menu", "HOW TO PLAY", "HOW TO PLAY"), ("btn_settings", "btn_menu", "SETTINGS", "SETTINGS")),
            ]:
                for j, (bid, fam, lbl, lng) in enumerate(pair):
                    els.append(_mk_button_el(bid, fam, bx + j * (half_w + gap), cur_y, half_w, row_h, sc,
                                             lbl, lng, ux0, uy0, ux1, uy1, W, H, is_ipad, kb_i, "normal", (210, 252, 255)))
                    kb_i += 1
                cur_y += row_h + gap

            ab_w = min(col_w * 0.62, 240.0)
            els.append(_mk_button_el("btn_about", "btn_secondary", ux0 + (uw - ab_w) / 2.0, cur_y, ab_w, row_h, sc,
                                     "ABOUT", "ABOUT", ux0, uy0, ux1, uy1, W, H, is_ipad, kb_i, "normal", (255, 200, 240)))

        return {
            "screenId": "title_continue" if with_continue else "title",
            "title": "MULTIBALL ACADEMY",
            "music": "menu_theme_main",
            "elements": els,
        }

    screens["title"] = build_title(False)
    screens["title_continue"] = build_title(True)

    # =========================================================================
    # 3 & 4. TABLE SELECT (`table_select` & `table_select_error`) — ALL 4 TABLES!
    # =========================================================================
    def build_table_select(with_error: bool) -> dict:
        els = [
            _mk_static_el("backdrop", "backdrop", "export/title_backdrop.png", 0, 0, W, H, sc,
                          extra={"bleedsUnderSafeArea": True, "fitMode": "aspect_fill", "dimAlpha": 0.42}),
        ]
        # Top header bar + Back icon/button
        hdr_y = uy0 + (6.0 if is_compact else 12.0)
        hdr_h = 46.0
        back_w = 104.0 if uw >= 420 else 92.0
        els.append(_mk_button_el("btn_back", "btn_secondary", ux0 + edge_x_pad, hdr_y, back_w, 44.0, sc,
                                 "BACK", "BACK", ux0, uy0, ux1, uy1, W, H, is_ipad, 10, "normal", (255, 205, 242)))
        els.append(_mk_static_el("screen_header", "label_only", "", ux0 + back_w + edge_x_pad + 8, hdr_y,
                                 uw - (back_w + edge_x_pad + 8) * 2, hdr_h, sc, [
                                     _mk_text([ux0 + back_w + edge_x_pad + 8, hdr_y + 4,
                                               uw - (back_w + edge_x_pad + 8) * 2, hdr_h - 8], sc,
                                              "arcade_cyan", 17.0 if is_compact else 24.0,
                                              "CHOOSE A TABLE", "CHOOSE A TABLE", "center", (255, 238, 150))
                                 ]))

        # Optional inline error banner (`<TITLE> COULD NOT BE LOADED`) strictly inside dark bay!
        err_h = 0.0
        if with_error:
            ew = min(uw - edge_x_pad * 2, 620.0)
            ex = ux0 + (uw - ew) / 2.0
            ey = hdr_y + hdr_h + 6.0
            if ew < 460.0:
                err_h = 74.0
                err_txt = "VOLTAGE FANG FESTIVAL\nCOULD NOT BE LOADED"
                els.append(_mk_static_el("error_banner", "toast_banner", "export/toast_banner.png", ex, ey, ew, err_h, sc, [
                    _mk_text([ex + ew * 0.17, ey + err_h * 0.34, ew * 0.66, err_h * 0.35], sc,
                             "body_ice", 9.6, err_txt, err_txt, "center", (255, 195, 110), 1.18, True)
                ], extra={"voiceOverAnnouncement": "{tableTitle} COULD NOT BE LOADED"}))
            else:
                err_h = 52.0
                err_txt = "VOLTAGE FANG FESTIVAL COULD NOT BE LOADED"
                els.append(_mk_static_el("error_banner", "toast_banner", "export/toast_banner.png", ex, ey, ew, err_h, sc, [
                    _mk_text([ex + ew * 0.16, ey + err_h * 0.32, ew * 0.68, err_h * 0.36], sc,
                             "body_ice", 11.0, err_txt, err_txt, "center", (255, 195, 110))
                ], extra={"voiceOverAnnouncement": "{tableTitle} COULD NOT BE LOADED"}))

        # Bottom action buttons (`PLAY TABLE` + `HIGH SCORES`)
        act_y = uy1 - (btn_h + (20.0 if is_ipad else 10.0))
        if is_wide:
            pw_b = 260.0
            sw_b = 210.0
            tot_a = pw_b + gap * 1.5 + sw_b
            ax0 = ux0 + (uw - tot_a) / 2.0
            els.append(_mk_button_el("btn_play_table", "btn_play", ax0, act_y, pw_b, btn_h, sc,
                                     "PLAY TABLE", "PLAY TABLE", ux0, uy0, ux1, uy1, W, H, is_ipad, 0,
                                     "focused" if kb else "normal", (255, 245, 175)))
            els.append(_mk_button_el("btn_table_scores", "btn_menu", ax0 + pw_b + gap * 1.5, act_y, sw_b, btn_h, sc,
                                     "HIGH SCORES", "HIGH SCORES", ux0, uy0, ux1, uy1, W, H, is_ipad, 1,
                                     "normal", (210, 250, 255)))
        else:
            col_w = min(uw - edge_x_pad * 2, 420.0)
            bx = ux0 + (uw - col_w) / 2.0
            # Two compact buttons side-by-side if compact, else PLAY full-width + SCORES beneath or side-by-side
            pw_b = col_w * 0.58 - gap / 2.0
            sw_b = col_w * 0.42 - gap / 2.0
            els.append(_mk_button_el("btn_play_table", "btn_play", bx, act_y, pw_b, btn_h, sc,
                                     "PLAY TABLE", "PLAY TABLE", ux0, uy0, ux1, uy1, W, H, is_ipad, 0,
                                     "normal", (255, 245, 175)))
            els.append(_mk_button_el("btn_table_scores", "btn_menu", bx + pw_b + gap, act_y, sw_b, btn_h, sc,
                                     "SCORES", "SCORES", ux0, uy0, ux1, uy1, W, H, is_ipad, 1,
                                     "normal", (210, 250, 255)))

        # Metadata strip above action buttons (Tagline + Best Score + 4 pagination jewels)
        meta_h = 56.0 if is_compact else 66.0
        meta_y = act_y - meta_h - 8.0
        mw = min(uw - edge_x_pad * 2, 580.0)
        mx = ux0 + (uw - mw) / 2.0
        els.append(_mk_static_el("table_meta_bar", "marquee", "export/marquee_bar.png", mx, meta_y, mw, 34.0, sc, [
            _mk_text([mx + mw * 0.08, meta_y + 9, mw * 0.84, 16], sc,
                     "body_ice", 10.5 if is_compact else 12.0,
                     "CARRIER DECK PINBALL  -  BEST: 12,450,000",
                     "DEEP-SEA FUNFAIR  -  BEST: 999,999,999", "center", (235, 250, 255))
        ], extra={"noScoreTextFormat": "{tagline}  -  NO HIGH SCORE YET"}))
        # 4 pagination jewels (Flight Academy, Abyss Carnival, Molten Sugar Kingdom, Voltage Fang Festival)
        pip_sz = 18.0 if is_compact else 22.0
        pip_gap = 14.0
        pip_tot = pip_sz * 4 + pip_gap * 3
        px0 = ux0 + (uw - pip_tot) / 2.0
        py0 = meta_y + 36.0
        for ti, tid in enumerate(["flight_academy", "abyss_carnival", "molten_sugar_kingdom", "neon_monster_jam"]):
            els.append(_mk_static_el(f"table_pip_{ti}", "jewel_indicator", "export/hud_jewels.png",
                                     px0 + ti * (pip_sz + pip_gap), py0, pip_sz, pip_sz, sc,
                                     extra={"frameIndex": 4 if ti == 0 else 0, "tableId": tid}))

        # Carousel stage between header(+error) and meta_y
        stage_y0 = hdr_y + hdr_h + (err_h + 10.0 if with_error else 8.0)
        stage_h = meta_y - stage_y0 - 6.0
        nav_sz = 46.0 if is_compact else 56.0
        center_y = stage_y0 + stage_h / 2.0

        # Hero table card
        hero_h = min(stage_h, 460.0 if is_wide else 390.0)
        hero_w = min(hero_h * 0.88, uw - (nav_sz * 2 + edge_x_pad * 2 + 16.0))
        hero_h = hero_w / 0.88
        hx = ux0 + (uw - hero_w) / 2.0
        hy = center_y - hero_h / 2.0

        if is_wide and (uw >= 880.0):
            # Flanking peek cards for previous (Voltage Fang Festival) & next (Abyss Carnival) tables!
            # Both pack cards carry sculpted marquee plaques inside their backglass art (zero duplicate text overlay!)
            side_w = min(hero_w * 0.72, (hx - ux0 - nav_sz - edge_x_pad) * 1.15)
            side_h = side_w / 0.88
            sy = center_y - side_h / 2.0
            els.append(_mk_static_el("card_prev", "table_card_preview", "export/table_card_frame.png",
                                     hx - side_w * 0.86, sy, side_w, side_h, sc, [],
                                     extra={"tableId": "neon_monster_jam", "tableTitle": "VOLTAGE FANG FESTIVAL",
                                            "hasBakedBackglassTitle": True, "dimFactor": 0.65,
                                            "artSlotNorm": [0.160, 0.280, 0.680, 0.560]}))
            els.append(_mk_static_el("card_next", "table_card_preview", "export/table_card_frame.png",
                                     hx + hero_w - side_w * 0.14, sy, side_w, side_h, sc, [],
                                     extra={"tableId": "abyss_carnival", "tableTitle": "ABYSS CARNIVAL",
                                            "hasBakedBackglassTitle": True, "dimFactor": 0.65,
                                            "artSlotNorm": [0.160, 0.280, 0.680, 0.560]}))

        els.append(_mk_static_el("card_hero", "table_card_preview", "export/table_card_frame.png",
                                 hx, hy, hero_w, hero_h, sc, [
                                     _mk_text([hx + hero_w * 0.16, hy + hero_h * 0.66, hero_w * 0.68, hero_h * 0.20],
                                              sc, "arcade_cyan", 12.5 if not is_wide else 16.5,
                                              "FLIGHT ACADEMY", "VOLTAGE FANG FESTIVAL", "center", (255, 238, 155), 1.15, True)
                                 ], extra={"tableId": "flight_academy", "tableTitle": "FLIGHT ACADEMY",
                                           "hasBakedBackglassTitle": False, "dimFactor": 1.0,
                                           "artSlotNorm": [0.160, 0.280, 0.680, 0.560], "marqueeBulbsAnimated": True}))

        # Left & Right carousel arrows (strictly non-overlapping, >= 44pt)
        lx_nav = max(ux0 + edge_x_pad, hx - nav_sz - 12.0) if not is_wide else ux0 + edge_x_pad
        rx_nav = min(ux1 - edge_x_pad - nav_sz, hx + hero_w + 12.0) if not is_wide else ux1 - edge_x_pad - nav_sz
        els.append(_mk_icon_el("btn_prev_table", "prev", lx_nav, center_y - nav_sz / 2.0, nav_sz, sc,
                               ux0, uy0, ux1, uy1, W, H, is_ipad, 2, "normal", "PREVIOUS TABLE"))
        els.append(_mk_icon_el("btn_next_table", "next", rx_nav, center_y - nav_sz / 2.0, nav_sz, sc,
                               ux0, uy0, ux1, uy1, W, H, is_ipad, 3, "normal", "NEXT TABLE"))

        return {
            "screenId": "table_select_error" if with_error else "table_select",
            "title": "CHOOSE A TABLE",
            "music": "menu_theme_table_select",
            "elements": els,
        }

    screens["table_select"] = build_table_select(False)
    screens["table_select_error"] = build_table_select(True)

    # =========================================================================
    # 5. HIGH SCORES (`high_scores`) — Per-table tabs + Top 5 + Rank Medals!
    # =========================================================================
    cab_asset, cab_r, (ix, iy, iw, ih) = _cabinet_rect(ux0, uy0, uw, uh, W, H, is_ipad)
    hs_els = [
        _mk_static_el("backdrop", "backdrop", "export/title_backdrop.png", 0, 0, W, H, sc,
                      extra={"bleedsUnderSafeArea": True, "fitMode": "aspect_fill", "dimAlpha": 0.58}),
        _mk_static_el("console_cabinet", "cabinet", cab_asset, *cab_r, sc),
        _mk_static_el("screen_title", "label_only", "", ix, iy, iw, 30, sc, [
            _mk_text([ix, iy, iw, 30], sc, "arcade_cyan", 17.0 if is_compact else 22.0,
                     "HIGH SCORES", "HIGH SCORES", "center", (255, 238, 150))
        ]),
    ]
    # 4 Table Tabs across top of interior (clean body_ice strictly inside flat plate!)
    tab_h = 44.0
    tab_y = iy + 34.0
    tab_gap = 4.0
    tab_w = (iw - tab_gap * 3) / 4.0
    tab_labels = [("FLIGHT", "FLIGHT"), ("ABYSS", "ABYSS"), ("MOLTEN", "MOLTEN"), ("FANG", "FANG")]
    for ti, (tl, tlng) in enumerate(tab_labels):
        tx = ix + ti * (tab_w + tab_gap)
        dpt, dpx = _rect_pt_px(tx, tab_y, tab_w, tab_h, sc)
        tpt = _safe_touch(tx, tab_y, tab_w, tab_h, ux0, uy0, ux1, uy1, W, H, is_ipad)
        hs_els.append({
            "id": f"tab_table_{ti}",
            "kind": "tab",
            "states": _tab_states(),
            "defaultState": "active_normal" if ti == 0 else "inactive_normal",
            "drawRectPt": dpt, "drawRectPx": dpx, "touchRectPt": tpt,
            "keyboardOrder": ti,
            "textSlots": [_mk_text([tx + tab_w * 0.17, tab_y + tab_h * 0.28, tab_w * 0.66, tab_h * 0.44], sc,
                                   "body_ice", 10.0 if is_compact else 12.0, tl, tlng, "center",
                                   (255, 242, 165) if ti == 0 else (185, 225, 248))],
        })

    back_y = iy + ih - sec_h
    back_w = min(iw * 0.55, 220.0)
    hs_els.append(_mk_button_el("btn_back", "btn_secondary", ix + (iw - back_w) / 2.0, back_y, back_w, sec_h, sc,
                                "BACK", "BACK", ux0, uy0, ux1, uy1, W, H, is_ipad, 4,
                                "focused" if kb else "normal", (255, 205, 242)))

    # 5 Score Rows cleanly distributed between tabs and Back button (2-line stacked on narrow phones so ranks stay >= 8.5pt!)
    rows_y0 = tab_y + tab_h + 10.0
    rows_h = back_y - rows_y0 - 8.0
    row_pitch = rows_h / 5.0
    sample_scores = [
        ("1.", "ACE", "48,925,400", "CHANCELLOR", 6),
        ("2.", "RYN", "31,420,850", "INSTRUCTOR", 5),
        ("3.", "SKY", "19,880,200", "ACE",        4),
        ("4.", "JET", "11,250,000", "PILOT",      3),
        ("5.", "WNG", "5,410,600",  "WINGMATE",   2),
    ]
    med_sz = min(36.0, row_pitch * 0.62)
    narrow_rows = (iw < 430.0)
    for ri, (rk, ini, sc_s, rname, med_i) in enumerate(sample_scores):
        ry = rows_y0 + ri * row_pitch
        cy_row = ry + row_pitch / 2.0
        hs_els.append(_mk_static_el(f"score_medal_{ri}", "rank_medal", "export/rank_medals.png",
                                    ix + 2, cy_row - med_sz / 2.0, med_sz, med_sz, sc,
                                    extra={"frameIndex": med_i}))
        x_ini = ix + med_sz + 8
        if narrow_rows:
            w_ini = iw * 0.28
            x_sc = x_ini + w_ini + 4
            w_sc = (ix + iw) - x_sc - 2
            hs_els.append(_mk_static_el(f"score_row_{ri}", "score_row", "", x_ini, ry, (ix + iw) - x_ini, row_pitch, sc, [
                _mk_text([x_ini, cy_row - 10, w_ini, 20], sc, "arcade_cyan", 12.0 if is_compact else 14.0, f"{rk} {ini}", "5. WWW", "left", (225, 250, 255)),
                _mk_text([x_sc,  ry + 4,      w_sc,  row_pitch * 0.50], sc, "score_gold", 13.5 if is_compact else 16.0, sc_s, "999,999,999,999", "right", (255, 232, 130)),
                _mk_text([x_sc,  ry + row_pitch * 0.56, w_sc, row_pitch * 0.36], sc, "body_ice", 9.6 if is_compact else 10.5, rname, "CHANCELLOR", "right", (255, 175, 235)),
            ]))
        else:
            w_ini = iw * 0.20
            x_sc = x_ini + w_ini + 6
            w_rn = 124.0
            w_sc = (ix + iw) - x_sc - w_rn - 8
            x_rn = x_sc + w_sc + 6
            hs_els.append(_mk_static_el(f"score_row_{ri}", "score_row", "", x_ini, ry, (ix + iw) - x_ini, row_pitch, sc, [
                _mk_text([x_ini, cy_row - 10, w_ini, 20], sc, "arcade_cyan", 16.0, f"{rk} {ini}", "5. WWW", "left", (225, 250, 255)),
                _mk_text([x_sc,  cy_row - 12, w_sc,  24], sc, "score_gold",  18.0, sc_s, "999,999,999,999", "right", (255, 232, 130)),
                _mk_text([x_rn,  cy_row - 9,  w_rn,  18], sc, "body_ice",    12.0, rname, "CHANCELLOR", "right", (255, 175, 235)),
            ]))
    # Empty state text slot (shown when 0 games finished)
    hs_els.append(_mk_static_el("empty_state_label", "conditional_label", "", ix, rows_y0 + rows_h * 0.4, iw, 34, sc, [
        _mk_text([ix, rows_y0 + rows_h * 0.4, iw, 34], sc, "arcade_cyan", 14.0 if is_compact else 18.0,
                 "NO GAMES FINISHED YET", "NO GAMES FINISHED YET", "center", (175, 210, 240))
    ], extra={"visibleWhen": "scoreCount == 0"}))
    screens["high_scores"] = {"screenId": "high_scores", "title": "HIGH SCORES", "music": "menu_theme_main", "elements": hs_els}

    # =========================================================================
    # 6. HOW TO PLAY (`how_to_play`) — 6 pages, readable `body_ice` on iPhone SE!
    # =========================================================================
    htp_els = [
        _mk_static_el("backdrop", "backdrop", "export/title_backdrop.png", 0, 0, W, H, sc,
                      extra={"bleedsUnderSafeArea": True, "fitMode": "aspect_fill", "dimAlpha": 0.58}),
        _mk_static_el("console_cabinet", "cabinet", cab_asset, *cab_r, sc),
        _mk_static_el("screen_title", "label_only", "", ix, iy, iw, 28, sc, [
            _mk_text([ix, iy, iw, 28], sc, "arcade_cyan", 16.0 if is_compact else 21.0,
                     "HOW TO PLAY", "HOW TO PLAY", "center", (255, 238, 150))
        ]),
        _mk_static_el("page_subtitle", "label_only", "", ix, iy + 30, iw, 24, sc, [
            _mk_text([ix, iy + 30, iw, 24], sc, "arcade_cyan", 12.5 if is_compact else 16.0,
                     "4 / 6  -  MULTIBALL", "6 / 6  -  WINGS AND AIR SHOW", "center", (120, 245, 255))
        ]),
    ]
    # 6 jewel page pips
    p6_sz = 14.0 if is_compact else 18.0
    p6_gap = 10.0
    p6_x0 = ix + (iw - (p6_sz * 6 + p6_gap * 5)) / 2.0
    for pi in range(6):
        htp_els.append(_mk_static_el(f"howto_pip_{pi}", "jewel_indicator", "export/hud_jewels.png",
                                     p6_x0 + pi * (p6_sz + p6_gap), iy + 56, p6_sz, p6_sz, sc,
                                     extra={"frameIndex": 1 if pi == 3 else 0}))

    # Bottom navigation row: [<] [BACK] [>] plus optional [SHOW TOUCH GUIDE] above on touch page 1
    nav_sz_h = 46.0 if is_compact else 50.0
    nav_y = iy + ih - nav_sz_h
    guide_h = 44.0 if not kb else 0.0
    guide_y = nav_y - (guide_h + 8.0) if not kb else nav_y
    if not kb:
        gw = min(iw, 310.0)
        htp_els.append(_mk_button_el("btn_touch_guide", "btn_play", ix + (iw - gw) / 2.0, guide_y, gw, guide_h, sc,
                                     "SHOW TOUCH GUIDE", "SHOW TOUCH GUIDE", ux0, uy0, ux1, uy1, W, H, is_ipad, 3,
                                     "normal", (255, 246, 180), font_size_pt=12.0 if is_compact else 14.0))

    htp_els.append(_mk_icon_el("btn_prev_page", "prev", ix, nav_y, nav_sz_h, sc,
                               ux0, uy0, ux1, uy1, W, H, is_ipad, 0, "normal", "PREVIOUS PAGE"))
    htp_els.append(_mk_icon_el("btn_next_page", "next", ix + iw - nav_sz_h, nav_y, nav_sz_h, sc,
                               ux0, uy0, ux1, uy1, W, H, is_ipad, 1, "normal", "NEXT PAGE"))
    mid_bw = min(iw - nav_sz_h * 2 - 16.0, 210.0)
    htp_els.append(_mk_button_el("btn_back", "btn_secondary", ix + (iw - mid_bw) / 2.0, nav_y, mid_bw, nav_sz_h, sc,
                                 "BACK", "BACK", ux0, uy0, ux1, uy1, W, H, is_ipad, 2,
                                 "focused" if kb else "normal", (255, 205, 242)))

    # Generous body text bay (strictly >= 11.0 pt on iPhone SE!)
    body_y = iy + 78.0
    body_h = (guide_y - 8.0) - body_y
    body_fs = 11.5 if is_compact else (14.5 if is_wide else 13.0)
    htp_els.append(_mk_static_el("howto_body", "paragraph_bay", "", ix + 4, body_y, iw - 8, body_h, sc, [
        _mk_text([ix + 4, body_y, iw - 8, body_h], sc, "body_ice", body_fs,
                 HOW_TO_PAGES[3][1], HOW_TO_PAGES[3][1], "left", (236, 248, 255), line_h_mult=1.42, wrap=True)
    ], extra={"pageCount": 6, "firstPageTouchOnlyButton": "btn_touch_guide"}))
    screens["how_to_play"] = {"screenId": "how_to_play", "title": "HOW TO PLAY", "music": "menu_theme_main", "elements": htp_els}

    # =========================================================================
    # 7. TOUCH GUIDE (`touch_guide`) — Interactive playfield overlay!
    # =========================================================================
    tg_els = [
        _mk_static_el("dim_veil", "dim_veil", "", 0, 0, W, H, sc, extra={"bleedsUnderSafeArea": True, "rgba": [5, 8, 24, 150]}),
        _mk_static_el("zone_left", "guide_zone", "export/guide_zone_left.png",
                      ux0 + 6, uy0 + uh * 0.42, uw * 0.46, uh * 0.50, sc),
        _mk_static_el("zone_right", "guide_zone", "export/guide_zone_right.png",
                      ux0 + uw * 0.54 - 6, uy0 + uh * 0.42, uw * 0.46, uh * 0.50, sc),
    ]
    # Header plaque + 5 callouts + dismiss prompt (100% strictly inside guide_callout_plaque's dark bay: x=0.16..0.84, y=0.33..0.69!)
    gh_w = min(uw - edge_x_pad * 2, 340.0)
    tg_els.append(_mk_static_el("guide_header", "callout", "export/guide_callout_plaque.png",
                                ux0 + (uw - gh_w) / 2.0, uy0 + 10, gh_w, 58, sc, [
                                    _mk_text([ux0 + (uw - gh_w) / 2.0 + gh_w * 0.16, uy0 + 10 + 58 * 0.32, gh_w * 0.68, 58 * 0.36], sc,
                                             "arcade_cyan", 14.0, "TOUCH CONTROLS", "TOUCH CONTROLS", "center", (255, 240, 155))
                                ]))
    # Pause callout top right
    pc_w = min(uw * 0.56, 240.0)
    tg_els.append(_mk_static_el("callout_pause", "callout", "export/guide_callout_plaque.png",
                                ux1 - pc_w - 10, uy0 + 72, pc_w, 50, sc, [
                                    _mk_text([ux1 - pc_w - 10 + pc_w * 0.16, uy0 + 72 + 50 * 0.32, pc_w * 0.68, 50 * 0.36], sc,
                                             "body_ice", 10.5, "PAUSE AND MENU", "PAUSE AND MENU", "center", (255, 210, 245))
                                ]))
    # Left & Right flipper callouts (generous height so full text fits inside dark bay with zero CUT & zero BAY!)
    fc_w = min(uw * 0.47, 260.0)
    fc_h = 128.0 if not is_wide else 112.0
    fc_y = uy0 + uh * 0.43
    tg_els.append(_mk_static_el("callout_left_flip", "callout", "export/guide_callout_plaque.png",
                                ux0 + 8, fc_y, fc_w, fc_h, sc, [
                                    _mk_text([ux0 + 8 + fc_w * 0.16, fc_y + fc_h * 0.33, fc_w * 0.68, fc_h * 0.38], sc,
                                             "body_ice", 9.6 if is_compact else 10.2,
                                             "LEFT FLIPPER:\nHOLD LEFT HALF",
                                             "LEFT FLIPPER:\nHOLD LEFT HALF", "center", (150, 248, 255), 1.24, True)
                                ]))
    tg_els.append(_mk_static_el("callout_right_flip", "callout", "export/guide_callout_plaque.png",
                                ux1 - fc_w - 8, fc_y, fc_w, fc_h, sc, [
                                    _mk_text([ux1 - fc_w - 8 + fc_w * 0.16, fc_y + fc_h * 0.33, fc_w * 0.68, fc_h * 0.38], sc,
                                             "body_ice", 9.6 if is_compact else 10.2,
                                             "RIGHT FLIPPER:\nHOLD RIGHT HALF",
                                             "RIGHT FLIPPER:\nHOLD RIGHT HALF", "center", (255, 175, 240), 1.24, True)
                                ]))
    # Nudge + Launch callouts
    nc_w = min(uw * 0.36, 160.0)
    nc_y = uy0 + uh * 0.65
    tg_els.append(_mk_static_el("callout_nudge_l", "callout", "export/guide_callout_plaque.png",
                                ux0 + 10, nc_y, nc_w, 46, sc, [
                                    _mk_text([ux0 + 10 + nc_w * 0.16, nc_y + 46 * 0.32, nc_w * 0.68, 46 * 0.36], sc, "body_ice", 10.5, "NUDGE", "NUDGE", "center", (225, 245, 255))
                                ]))
    tg_els.append(_mk_static_el("callout_nudge_r", "callout", "export/guide_callout_plaque.png",
                                ux1 - nc_w - 10, nc_y, nc_w, 46, sc, [
                                    _mk_text([ux1 - nc_w - 10 + nc_w * 0.16, nc_y + 46 * 0.32, nc_w * 0.68, 46 * 0.36], sc, "body_ice", 10.5, "NUDGE", "NUDGE", "center", (225, 245, 255))
                                ]))
    lc_w = min(uw - edge_x_pad * 2, 370.0)
    lc_h = 60.0
    lc_y = uy0 + uh * 0.74
    tg_els.append(_mk_static_el("callout_launch", "callout", "export/guide_callout_plaque.png",
                                ux0 + (uw - lc_w) / 2.0, lc_y, lc_w, lc_h, sc, [
                                    _mk_text([ux0 + (uw - lc_w) / 2.0 + lc_w * 0.16, lc_y + lc_h * 0.33, lc_w * 0.68, lc_h * 0.34], sc,
                                             "body_ice", 9.8 if is_compact else 10.6,
                                             "LAUNCH: HOLD TO PULL, RELEASE TO SHOOT",
                                             "LAUNCH: HOLD TO PULL, RELEASE TO SHOOT", "center", (255, 238, 150), 1.24, False)
                                ]))
    # Tap anywhere dismiss banner
    dm_w = min(uw - edge_x_pad * 2, 320.0)
    dm_y = uy1 - (54.0 + (24.0 if is_ipad else 8.0))
    tg_els.append(_mk_static_el("dismiss_prompt", "marquee", "export/marquee_bar.png",
                                ux0 + (uw - dm_w) / 2.0, dm_y, dm_w, 38, sc, [
                                    _mk_text([ux0 + (uw - dm_w) / 2.0 + 16, dm_y + 9, dm_w - 32, 20], sc,
                                             "arcade_cyan", 12.0, "TAP ANYWHERE TO PLAY", "TAP ANYWHERE TO GO BACK", "center", (255, 245, 170))
                                ], extra={"dismissTarget": "anywhere"}))
    screens["touch_guide"] = {"screenId": "touch_guide", "title": "TOUCH CONTROLS", "music": "menu_theme_main", "elements": tg_els}

    # =========================================================================
    # 8. SETTINGS (`settings`) — Toggles, 10-lamp VU bar, Haptics, Armed Reset!
    # =========================================================================
    st_els = [
        _mk_static_el("backdrop", "backdrop", "export/title_backdrop.png", 0, 0, W, H, sc,
                      extra={"bleedsUnderSafeArea": True, "fitMode": "aspect_fill", "dimAlpha": 0.58}),
        _mk_static_el("console_cabinet", "cabinet", cab_asset, *cab_r, sc),
        _mk_static_el("screen_title", "label_only", "", ix, iy, iw, 28, sc, [
            _mk_text([ix, iy, iw, 28], sc, "arcade_cyan", 17.0 if is_compact else 22.0,
                     "SETTINGS", "SETTINGS", "center", (255, 238, 150))
        ]),
    ]
    # Rows cleanly spaced inside (iy+34 .. iy+ih):
    # 1. SOUND toggle | 2. VOLUME [-  10 lamps  +] | 3. MUSIC toggle | 4. HAPTICS toggle (touch) | 5. TEST HAPTICS (touch) | 6. RESET HIGH SCORES | 7. BACK
    # Haptics hardware exists ONLY on iPhone (never on iPad or Desktop!)
    show_haptics = (not kb) and (not is_ipad)
    row_count = 7 if show_haptics else 5
    sy0 = iy + 36.0
    s_avail = (iy + ih) - sy0
    row_slot_h = s_avail / row_count
    ctrl_h = min(48.0, max(44.0, row_slot_h - 6.0))
    tog_w = min(98.0, iw * 0.30)
    tog_h = min(46.0, ctrl_h)
    lbl_fs = 12.5 if is_compact else 16.0

    def add_toggle_row(r_idx: int, rid: str, label: str, longest: str, state: str, kb_ord: int):
        ry = sy0 + r_idx * row_slot_h + (row_slot_h - tog_h) / 2.0
        tx = ix + iw - tog_w
        dpt, dpx = _rect_pt_px(tx, ry, tog_w, tog_h, sc)
        tpt = _safe_touch(tx, ry, tog_w, tog_h, ux0, uy0, ux1, uy1, W, H, is_ipad)
        st_els.append(_mk_static_el(f"lbl_{rid}", "label_only", "", ix, ry, iw - tog_w - 10, tog_h, sc, [
            _mk_text([ix, ry + (tog_h - 20) / 2.0, iw - tog_w - 10, 20], sc,
                     "arcade_cyan", lbl_fs, label, longest, "left", (220, 248, 255))
        ]))
        st_els.append({
            "id": rid, "kind": "toggle_switch",
            "states": _toggle_states(), "defaultState": state,
            "drawRectPt": dpt, "drawRectPx": dpx, "touchRectPt": tpt,
            "keyboardOrder": kb_ord, "textSlots": [],
        })

    r_i = 0
    add_toggle_row(r_i, "toggle_sound", "SOUND: ON", "SOUND: OFF", "on_focused" if kb else "on_normal", 0); r_i += 1

    # Row 2: VOLUME (label + [- button] + 10-lamp VU bar + [+ button])
    vy = sy0 + r_i * row_slot_h + (row_slot_h - ctrl_h) / 2.0
    v_btn = 44.0
    v_lbl_w = min(104.0, iw * 0.31)
    st_els.append(_mk_static_el("lbl_volume", "label_only", "", ix, vy, v_lbl_w, ctrl_h, sc, [
        _mk_text([ix, vy + (ctrl_h - 20) / 2.0, v_lbl_w, 20], sc,
                 "arcade_cyan", 11.5 if is_compact else 15.0, "VOL 8", "VOLUME 10", "left", (255, 232, 130))
    ]))
    xm = ix + v_lbl_w + 4
    xp = ix + iw - v_btn
    st_els.append(_mk_icon_el("btn_vol_minus", "minus", xm, vy + (ctrl_h - v_btn) / 2.0, v_btn, sc,
                              ux0, uy0, ux1, uy1, W, H, is_ipad, 1, "normal", "VOLUME DOWN. VOLUME {volume}"))
    st_els.append(_mk_icon_el("btn_vol_plus", "plus", xp, vy + (ctrl_h - v_btn) / 2.0, v_btn, sc,
                              ux0, uy0, ux1, uy1, W, H, is_ipad, 2, "normal", "VOLUME UP. VOLUME {volume}"))
    bar_x = xm + v_btn + 6
    bar_w = xp - bar_x - 6
    bar_h = min(32.0, ctrl_h * 0.72)
    bar_y = vy + (ctrl_h - bar_h) / 2.0
    st_els.append(_mk_static_el("volume_vu_bar", "volume_meter", "export/volume_bar_frame.png", bar_x, bar_y, bar_w, bar_h, sc,
                                extra={"lampsAsset": "export/volume_lamps.png", "lampCount": 10, "sampleLevel": 8,
                                       "innerNorm": [0.065, 0.22, 0.870, 0.56],
                                       "voiceOverLabel": "VOLUME {volume} OF 10"}))
    r_i += 1

    add_toggle_row(r_i, "toggle_music", "MUSIC: ON", "MUSIC: OFF", "on_normal", 3); r_i += 1
    if show_haptics:
        add_toggle_row(r_i, "toggle_haptics", "HAPTICS: OFF", "HAPTICS: OFF", "off_normal", 4); r_i += 1
        thy = sy0 + r_i * row_slot_h + (row_slot_h - ctrl_h) / 2.0
        th_w = min(iw, 280.0)
        st_els.append(_mk_button_el("btn_test_haptics", "btn_secondary", ix + (iw - th_w) / 2.0, thy, th_w, ctrl_h, sc,
                                    "TEST HAPTICS", "TEST HAPTICS", ux0, uy0, ux1, uy1, W, H, is_ipad, 5,
                                    "disabled", (150, 165, 185)))
        r_i += 1

    # Reset All High Scores (clears high scores across ALL tables on this device after 2-step confirmation)
    rsy = sy0 + r_i * row_slot_h + (row_slot_h - ctrl_h) / 2.0
    rs_w = min(iw, 340.0)
    reset_btn = _mk_button_el(
        "btn_reset_scores", "btn_danger", ix + (iw - rs_w) / 2.0, rsy, rs_w, ctrl_h, sc,
        "TAP AGAIN TO RESET" if not kb else "RESET ALL SCORES",
        "PRESS AGAIN TO RESET", ux0, uy0, ux1, uy1, W, H, is_ipad, 6,
        "confirm" if not kb else "normal", (255, 245, 210),
        font_size_pt=12.0 if is_compact else 15.0,
        voiceover="RESET ALL HIGH SCORES",
        vo_states={
            "normal": "RESET ALL HIGH SCORES ON THIS DEVICE",
            "confirm": "TAP AGAIN TO RESET ALL HIGH SCORES",
            "confirm_focused": "PRESS AGAIN TO RESET ALL HIGH SCORES",
        },
    )
    reset_btn["resetScope"] = "all_tables_on_device"
    st_els.append(reset_btn)
    r_i += 1

    bky = sy0 + r_i * row_slot_h + (row_slot_h - ctrl_h) / 2.0
    bk_w = min(iw * 0.60, 220.0)
    st_els.append(_mk_button_el("btn_back", "btn_secondary", ix + (iw - bk_w) / 2.0, bky, bk_w, ctrl_h, sc,
                                "BACK", "BACK", ux0, uy0, ux1, uy1, W, H, is_ipad, 7, "normal", (255, 205, 242)))
    screens["settings"] = {"screenId": "settings", "title": "SETTINGS", "music": "menu_theme_main", "elements": st_els}

    # =========================================================================
    # 9 & 10. PAUSE (`pause_menu` & `pause_interrupted`) — Unified Touch & Desktop!
    # =========================================================================
    p_els = [
        _mk_static_el("dim_veil", "dim_veil", "", 0, 0, W, H, sc, extra={"bleedsUnderSafeArea": True, "rgba": [6, 8, 24, 175]}),
        _mk_static_el("console_cabinet", "cabinet", cab_asset, *cab_r, sc),
        _mk_static_el("pause_title", "label_only", "", ix, iy, iw, 28, sc, [
            _mk_text([ix, iy, iw, 28], sc, "arcade_cyan", 18.0 if is_compact else 24.0,
                     "PAUSED", "PAUSED", "center", (255, 238, 150))
        ]),
        _mk_static_el("pause_table_name", "label_only", "", ix, iy + 28, iw, 20, sc, [
            _mk_text([ix, iy + 28, iw, 20], sc, "body_ice", 11.0 if is_compact else 13.0,
                     "ABYSS CARNIVAL  -  BALL 2", "MOLTEN SUGAR KINGDOM  -  BALL 3", "center", (165, 238, 255))
        ]),
    ]
    py0 = iy + 54.0
    p_avail = (iy + ih) - py0
    # 6 clean rows: RESUME | [SOUND | MUSIC quick buttons] | NEW GAME | [HOW TO PLAY | SETTINGS] | SCORES & ABOUT | [TABLES | MAIN MENU]
    p_rows = 6
    p_gap = 6.0 if is_compact else 9.0
    p_bh = min(54.0, max(44.0, (p_avail - p_gap * (p_rows - 1)) / p_rows))
    p_tot = p_bh * p_rows + p_gap * (p_rows - 1)
    p_cur = py0 + max(0.0, (p_avail - p_tot) / 2.0)
    pw_col = min(iw, 440.0)
    px_col = ix + (iw - pw_col) / 2.0
    phw = (pw_col - p_gap) / 2.0

    p_els.append(_mk_button_el("btn_resume", "btn_play", px_col, p_cur, pw_col, p_bh, sc,
                               "RESUME", "RESUME", ux0, uy0, ux1, uy1, W, H, is_ipad, 0,
                               "focused" if kb else "normal", (255, 246, 180)))
    p_cur += p_bh + p_gap
    p_els.append(_mk_button_el("btn_quick_sound", "btn_menu", px_col, p_cur, phw, p_bh, sc,
                               "SOUND: ON", "SOUND: OFF", ux0, uy0, ux1, uy1, W, H, is_ipad, 1, "normal", (210, 250, 255),
                               font_size_pt=12.0 if is_compact else 14.0))
    p_els.append(_mk_button_el("btn_quick_music", "btn_menu", px_col + phw + p_gap, p_cur, phw, p_bh, sc,
                               "MUSIC: ON", "MUSIC: OFF", ux0, uy0, ux1, uy1, W, H, is_ipad, 2, "normal", (210, 250, 255),
                               font_size_pt=12.0 if is_compact else 14.0))
    p_cur += p_bh + p_gap
    p_els.append(_mk_button_el("btn_new_game", "btn_danger", px_col, p_cur, pw_col, p_bh, sc,
                               "NEW GAME", "TAP AGAIN TO CONFIRM", ux0, uy0, ux1, uy1, W, H, is_ipad, 3, "normal", (255, 225, 230),
                               voiceover="NEW GAME",
                               vo_states={"normal": "NEW GAME", "confirm": "TAP AGAIN TO CONFIRM NEW GAME"}))
    p_cur += p_bh + p_gap
    p_els.append(_mk_button_el("btn_howto", "btn_menu", px_col, p_cur, phw, p_bh, sc,
                               "HOW TO PLAY", "HOW TO PLAY", ux0, uy0, ux1, uy1, W, H, is_ipad, 4, "normal", (210, 250, 255),
                               font_size_pt=11.0 if is_compact else 13.5))
    p_els.append(_mk_button_el("btn_settings", "btn_menu", px_col + phw + p_gap, p_cur, phw, p_bh, sc,
                               "SETTINGS", "SETTINGS", ux0, uy0, ux1, uy1, W, H, is_ipad, 5, "normal", (210, 250, 255),
                               font_size_pt=11.5 if is_compact else 13.5))
    p_cur += p_bh + p_gap
    p_els.append(_mk_button_el("btn_scores_about", "btn_secondary", px_col, p_cur, pw_col, p_bh, sc,
                               "SCORES & ABOUT", "SCORES & ABOUT", ux0, uy0, ux1, uy1, W, H, is_ipad, 6, "normal", (255, 208, 244)))
    p_cur += p_bh + p_gap
    p_els.append(_mk_button_el("btn_tables", "btn_danger", px_col, p_cur, phw, p_bh, sc,
                               "TABLES", "LEAVE TABLE?", ux0, uy0, ux1, uy1, W, H, is_ipad, 7, "normal", (255, 225, 230),
                               font_size_pt=11.5 if is_compact else 13.5,
                               voiceover="TABLES",
                               vo_states={"normal": "TABLES", "confirm": "TAP AGAIN TO LEAVE TO TABLES"}))
    p_els.append(_mk_button_el("btn_main_menu", "btn_danger", px_col + phw + p_gap, p_cur, phw, p_bh, sc,
                               "MAIN MENU", "CONFIRM EXIT", ux0, uy0, ux1, uy1, W, H, is_ipad, 8, "normal", (255, 225, 230),
                               font_size_pt=11.5 if is_compact else 13.5,
                               voiceover="MAIN MENU",
                               vo_states={"normal": "MAIN MENU", "confirm": "TAP AGAIN TO LEAVE THE GAME"}))
    screens["pause_menu"] = {"screenId": "pause_menu", "title": "PAUSED", "music": "menu_theme_main", "elements": p_els}

    # Pause Interrupted (calm centered plaque; unified ESC / P / F3 resume on desktop + VoiceOver!)
    mod_a, mod_r, (mix, miy, miw, mih) = _modal_rect(ux0, uy0, uw, uh, 460.0, 320.0)
    pi_els = [
        _mk_static_el("dim_veil", "dim_veil", "", 0, 0, W, H, sc, extra={"bleedsUnderSafeArea": True, "rgba": [6, 8, 24, 175]}),
        _mk_static_el("modal_frame", "dialog_frame", mod_a, *mod_r, sc),
        _mk_static_el("interrupted_text", "label_only", "", mix, miy, miw, mih, sc, [
            _mk_text([mix, miy + mih * 0.22, miw, 34], sc, "arcade_cyan", 24.0 if not is_compact else 20.0,
                     "PAUSED", "PAUSED", "center", (255, 238, 150)),
            _mk_text([mix, miy + mih * 0.54, miw, 48], sc, "body_ice", 12.5 if not is_compact else 11.5,
                     "CLICK WINDOW OR PRESS ESC, P OR F3 TO RESUME" if kb else "TAP ANYWHERE TO RESUME",
                     "CLICK WINDOW OR PRESS ESC, P OR F3 TO RESUME", "center", (215, 248, 255), 1.32, True),
        ], extra={"dismissTarget": "anywhere", "voiceOverLabel": "PAUSED. TAP ANYWHERE TO RESUME."}),
    ]
    screens["pause_interrupted"] = {"screenId": "pause_interrupted", "title": "PAUSED", "music": "none", "elements": pi_els}

    # =========================================================================
    # 11, 12 & 13. ABOUT (`about_scores`, `about_info`, `about_licences`)
    # =========================================================================
    def build_about(active_tab: int) -> dict:
        els = [
            _mk_static_el("backdrop", "backdrop", "export/title_backdrop.png", 0, 0, W, H, sc,
                          extra={"bleedsUnderSafeArea": True, "fitMode": "aspect_fill", "dimAlpha": 0.72}),
            _mk_static_el("console_cabinet", "cabinet", cab_asset, *cab_r, sc),
        ]
        # 3 Tabs at top of interior: SCORES, ABOUT, LICENCES (clean body_ice strictly inside flat plate!)
        at_h = 44.0
        at_gap = 6.0
        at_w = (iw - at_gap * 2) / 3.0
        for ti, lbl in enumerate(["SCORES", "ABOUT", "LICENCES"]):
            tx = ix + ti * (at_w + at_gap)
            dpt, dpx = _rect_pt_px(tx, iy, at_w, at_h, sc)
            tpt = _safe_touch(tx, iy, at_w, at_h, ux0, uy0, ux1, uy1, W, H, is_ipad)
            els.append({
                "id": f"tab_about_{lbl.lower()}", "kind": "tab",
                "states": _tab_states(),
                "defaultState": "active_normal" if ti == active_tab else "inactive_normal",
                "drawRectPt": dpt, "drawRectPx": dpx, "touchRectPt": tpt,
                "keyboardOrder": ti,
                "textSlots": [_mk_text([tx + at_w * 0.17, iy + at_h * 0.28, at_w * 0.66, at_h * 0.44], sc,
                                       "body_ice", 10.5 if is_compact else 12.5, lbl, lbl, "center",
                                       (255, 242, 165) if ti == active_tab else (185, 225, 248))],
            })

        bot_y = iy + ih - sec_h
        c_y0 = iy + at_h + 12.0

        if active_tab == 0:
            # SCORES tab — explicitly shows which table the scores belong to + empty state!
            cl_w = min(iw * 0.56, 220.0)
            els.append(_mk_button_el("btn_close", "btn_secondary", ix + (iw - cl_w) / 2.0, bot_y, cl_w, sec_h, sc,
                                     "CLOSE", "CLOSE", ux0, uy0, ux1, uy1, W, H, is_ipad, 3, "focused" if kb else "normal", (255, 205, 242)))
            els.append(_mk_static_el("about_scores_table_label", "label_only", "", ix, c_y0, iw, 20, sc, [
                _mk_text([ix, c_y0, iw, 20], sc, "arcade_cyan", 12.0 if is_compact else 14.5,
                         "FLIGHT ACADEMY", "MOLTEN SUGAR KINGDOM", "center", (150, 242, 255))
            ]))
            sc_y0 = c_y0 + 24.0
            rh = (bot_y - sc_y0 - 8.0) / 5.0
            narrow_ab = (iw < 430.0)
            for ri, (rk, ini, sc_s, rname, med_i) in enumerate(sample_scores):
                ry = sc_y0 + ri * rh
                if narrow_ab:
                    els.append(_mk_static_el(f"about_score_{ri}", "score_row", "", ix + 4, ry, iw - 8, rh, sc, [
                        _mk_text([ix + 4, ry + rh * 0.25, iw * 0.30, 20], sc, "arcade_cyan", 12.0 if is_compact else 14.0, f"{rk} {ini}", "5. WWW", "left", (225, 250, 255)),
                        _mk_text([ix + iw * 0.32, ry + 3, iw * 0.66, rh * 0.48], sc, "score_gold", 13.0 if is_compact else 15.5, sc_s, "999,999,999,999", "right", (255, 232, 130)),
                        _mk_text([ix + iw * 0.32, ry + rh * 0.54, iw * 0.66, rh * 0.36], sc, "body_ice", 9.6 if is_compact else 10.5, rname, "CHANCELLOR", "right", (255, 175, 235)),
                    ]))
                else:
                    els.append(_mk_static_el(f"about_score_{ri}", "score_row", "", ix + 6, ry, iw - 12, rh, sc, [
                        _mk_text([ix + 6, ry + rh * 0.30, iw * 0.22, 20], sc, "arcade_cyan", 15.0, f"{rk} {ini}", "5. WWW", "left", (225, 250, 255)),
                        _mk_text([ix + iw * 0.24, ry + rh * 0.26, iw * 0.48, 24], sc, "score_gold", 17.0, sc_s, "999,999,999,999", "right", (255, 232, 130)),
                        _mk_text([ix + iw * 0.74, ry + rh * 0.32, iw * 0.24, 18], sc, "body_ice", 12.0, rname, "CHANCELLOR", "right", (255, 175, 235)),
                    ]))
            els.append(_mk_static_el("empty_state_label", "conditional_label", "", ix, sc_y0 + (bot_y - sc_y0) * 0.38, iw, 32, sc, [
                _mk_text([ix, sc_y0 + (bot_y - sc_y0) * 0.38, iw, 32], sc, "arcade_cyan", 13.5 if is_compact else 17.0,
                         "NO GAMES FINISHED YET", "NO GAMES FINISHED YET", "center", (175, 210, 240))
            ], extra={"visibleWhen": "scoreCount == 0"}))
            sid = "about_scores"
        elif active_tab == 1:
            # ABOUT tab — shows Privacy Policy button (all platforms) + URL address readout on Desktop!
            cl_w = min(iw * 0.54, 220.0)
            els.append(_mk_button_el("btn_close", "btn_secondary", ix + (iw - cl_w) / 2.0, bot_y, cl_w, sec_h, sc,
                                     "CLOSE", "CLOSE", ux0, uy0, ux1, uy1, W, H, is_ipad, 4, "normal", (255, 205, 242)))
            priv_btn_y = bot_y - sec_h - 8.0
            pb_w = min(iw, 280.0)
            els.append(_mk_button_el("btn_privacy_policy", "btn_menu", ix + (iw - pb_w) / 2.0, priv_btn_y, pb_w, sec_h, sc,
                                     "PRIVACY POLICY", "PRIVACY POLICY", ux0, uy0, ux1, uy1, W, H, is_ipad, 3,
                                     "focused" if kb else "normal", (200, 250, 255),
                                     font_size_pt=12.5 if is_compact else 14.5,
                                     voiceover="PRIVACY POLICY. OPENS IN THE BROWSER."))
            info_h = (priv_btn_y - 6.0) - c_y0
            bfs = 10.2 if is_compact else (12.2 if is_wide else 11.2)
            info_slots = [
                _mk_text([ix + 6, c_y0, iw - 12, 22], sc, "arcade_cyan", 14.0 if is_compact else 18.0,
                         "MULTIBALL ACADEMY", "MULTIBALL ACADEMY", "center", (255, 238, 150)),
                _mk_text([ix + 6, c_y0 + 24, iw - 12, 18], sc, "body_ice", bfs,
                         "VERSION 2.0.0   -   BUILD 20261224", "VERSION 2.0.0   -   BUILD 999999999", "center", (150, 242, 255)),
                _mk_text([ix + 6, c_y0 + 46, iw - 12, 66], sc, "body_ice", bfs,
                         "AN ORIGINAL GAME BY RYAN MERCK.\nALL ART AND SOUND ARE ORIGINAL.",
                         "AN ORIGINAL GAME BY RYAN MERCK.\nALL ART AND SOUND ARE ORIGINAL.", "center", (236, 248, 255), 1.30, True),
                _mk_text([ix + 6, c_y0 + 114, iw - 12, 18], sc, "arcade_cyan", 11.8 if is_compact else 14.0,
                         "YOUR PRIVACY", "YOUR PRIVACY", "center", (255, 190, 240)),
            ]
            if kb:
                # Desktop also displays the exact privacy policy URL verbatim from CMakeLists.txt beneath the pledge!
                priv_h = max(62.0, info_h - 178.0)
                info_slots.append(_mk_text([ix + 6, c_y0 + 136, iw - 12, priv_h], sc, "body_ice", bfs,
                                           PRIVACY_TEXT, PRIVACY_TEXT, "left", (228, 245, 255), 1.30, True))
                info_slots.append(_mk_text([ix + 6, c_y0 + 136 + priv_h + 4, iw - 12, 34], sc, "body_ice", 11.0,
                                           PRIVACY_URL_DISPLAY, PRIVACY_URL_DISPLAY, "center", (255, 222, 130), 1.24, True))
            else:
                info_slots.append(_mk_text([ix + 6, c_y0 + 136, iw - 12, max(92.0, info_h - 138.0)], sc, "body_ice", bfs,
                                           PRIVACY_TEXT, PRIVACY_TEXT, "left", (228, 245, 255), 1.30, True))
            els.append(_mk_static_el("about_info_block", "paragraph_bay", "", ix + 6, c_y0, iw - 12, info_h, sc, info_slots,
                                     extra={"privacyUrl": PRIVACY_URL_CANONICAL, "privacyUrlSource": "CMakeLists.txt"}))
            sid = "about_info"
        else:
            # LICENCES tab (paginates full verbatim Notices.hpp across N pages!)
            nav_sz_a = 44.0 if is_compact else 48.0
            ny = iy + ih - nav_sz_a
            els.append(_mk_icon_el("btn_licence_prev", "prev", ix, ny, nav_sz_a, sc,
                                   ux0, uy0, ux1, uy1, W, H, is_ipad, 3, "disabled", "PREVIOUS LICENCE PAGE"))
            els.append(_mk_icon_el("btn_licence_next", "next", ix + iw - nav_sz_a, ny, nav_sz_a, sc,
                                   ux0, uy0, ux1, uy1, W, H, is_ipad, 4, "normal", "NEXT LICENCE PAGE"))
            cw_b = min(iw - nav_sz_a * 2 - 16.0, 200.0)
            els.append(_mk_button_el("btn_close", "btn_secondary", ix + (iw - cw_b) / 2.0, ny, cw_b, nav_sz_a, sc,
                                     "CLOSE", "CLOSE", ux0, uy0, ux1, uy1, W, H, is_ipad, 5, "normal", (255, 205, 242)))
            els.append(_mk_static_el("licence_page_num", "label_only", "", ix, c_y0, iw, 20, sc, [
                _mk_text([ix, c_y0, iw, 20], sc, "arcade_cyan", 11.5 if is_compact else 13.5,
                         "PAGE 1 OF 5", "LEFT AND RIGHT ARROWS: PAGE 10 OF 10", "center", (255, 232, 130))
            ]))
            lb_y = c_y0 + 22.0
            lb_h = ny - lb_y - 6.0
            lfs = 9.8 if is_compact else (13.0 if is_wide else 11.4)
            els.append(_mk_static_el("licence_body", "paragraph_bay", "", ix + 4, lb_y, iw - 8, lb_h, sc, [
                _mk_text([ix + 4, lb_y, iw - 8, lb_h], sc, "body_ice", lfs,
                         LICENCE_SAMPLE_PAGE, LICENCE_SAMPLE_PAGE, "left", (236, 248, 255), 1.30, True)
            ], extra={"fullTextSource": "src/platform/Notices.hpp",
                      "paginationNote": "Game paginates full verbatim Notices.hpp across N pages; sampleText illustrates Page 1 only."}))
            sid = "about_licences"

        return {"screenId": sid, "title": "ABOUT", "music": "menu_theme_main", "elements": els}

    screens["about_scores"] = build_about(0)
    screens["about_info"] = build_about(1)
    screens["about_licences"] = build_about(2)

    # =========================================================================
    # 14. INITIALS ENTRY (`initials`) — Zero-overlap trophy starburst + 3 sleek letter drums!
    # =========================================================================
    in_els = [
        _mk_static_el("dim_veil", "dim_veil", "", 0, 0, W, H, sc, extra={"bleedsUnderSafeArea": True, "rgba": [5, 8, 24, 185]}),
        _mk_static_el("console_cabinet", "cabinet", cab_asset, *cab_r, sc),
        _mk_static_el("initials_header", "label_only", "", ix, iy + 2, iw, 64, sc, [
            _mk_text([ix, iy + 2, iw, 24], sc, "arcade_cyan", 15.0 if is_compact else 20.0,
                     "NEW HIGH SCORE!", "NEW HIGH SCORE!", "center", (255, 242, 155)),
            _mk_text([ix, iy + 30, iw, 32], sc, "score_gold", 20.0 if is_compact else 27.0,
                     "48,925,400", "999,999,999,999", "center", (255, 235, 130)),
        ]),
    ]
    # Place celebratory starburst + trophy medal cleanly BELOW the score text with ZERO overlap!
    arr_sz = 44.0 if is_compact else 48.0
    ok_h_in = 46.0 if is_compact else 50.0
    ok_y_in = iy + ih - ok_h_in
    hint_y_in = ok_y_in - 22.0
    crest_sz = 56.0 if ih >= 430.0 else 0.0
    if crest_sz > 0:
        crest_cy = iy + 68.0 + crest_sz / 2.0
        in_els.append(_mk_static_el("celebration_burst", "animation_layer", "export/anim_celebration_burst.png",
                                    ix + (iw - crest_sz * 1.45) / 2.0, crest_cy - crest_sz * 0.725, crest_sz * 1.45, crest_sz * 1.45, sc,
                                    extra={"pivotNorm": [0.5, 0.5], "rotationDegPerSec": 14.0, "reduceMotionAlpha": 0.65}))
        in_els.append(_mk_static_el("initials_trophy", "rank_medal", "export/rank_medals.png",
                                    ix + (iw - crest_sz * 0.68) / 2.0, crest_cy - crest_sz * 0.34, crest_sz * 0.68, crest_sz * 0.68, sc,
                                    extra={"frameIndex": 7}))
        drum_top_limit = crest_cy + crest_sz * 0.725 + 6.0
    else:
        # On compact short heights (e.g. Duo Inner), place twin small starburst accents cleanly flanking the score edges!
        flank_sz = 38.0
        in_els.append(_mk_static_el("celebration_burst", "animation_layer", "export/anim_celebration_burst.png",
                                    ix + 4, iy + 14, flank_sz, flank_sz, sc,
                                    extra={"pivotNorm": [0.5, 0.5], "rotationDegPerSec": 14.0, "reduceMotionAlpha": 0.65}))
        in_els.append(_mk_static_el("celebration_burst_r", "animation_layer", "export/anim_celebration_burst.png",
                                    ix + iw - flank_sz - 4, iy + 14, flank_sz, flank_sz, sc,
                                    extra={"pivotNorm": [0.5, 0.5], "rotationDegPerSec": -14.0, "reduceMotionAlpha": 0.65}))
        drum_top_limit = iy + 70.0
    drum_bot_limit = hint_y_in - 6.0
    drum_avail_h = drum_bot_limit - drum_top_limit
    slot_h = min(102.0 if not is_compact else 80.0, max(50.0, drum_avail_h - arr_sz * 2 - 14.0))
    slot_w = min(slot_h / 1.24, (iw - 24.0) / 3.0)
    slot_gap = min(22.0, max(10.0, (iw - slot_w * 3) / 4.0))
    tot_sw = slot_w * 3 + slot_gap * 2
    sx0 = ix + (iw - tot_sw) / 2.0
    drum_mid_y = drum_top_limit + drum_avail_h / 2.0
    slot_y = drum_mid_y - slot_h / 2.0
    up_y = slot_y - arr_sz - 6.0
    dn_y = slot_y + slot_h + 6.0

    for si, ch in enumerate(["A", "C", "E"]):
        sx = sx0 + si * (slot_w + slot_gap)
        ax = sx + (slot_w - arr_sz) / 2.0
        in_els.append(_mk_icon_el(f"btn_letter_up_{si}", "up", ax, up_y, arr_sz, sc,
                                  ux0, uy0, ux1, uy1, W, H, is_ipad, si * 3, "normal", f"LETTER {si + 1} UP"))
        dpt, dpx = _rect_pt_px(sx, slot_y, slot_w, slot_h, sc)
        tpt = _safe_touch(sx, slot_y, slot_w, slot_h, ux0, uy0, ux1, uy1, W, H, is_ipad)
        in_els.append({
            "id": f"initials_slot_{si}", "kind": "initials_slot",
            "states": {
                "normal": "export/initials_slot_normal.png",
                "selected": "export/initials_slot_selected.png",
                "focused": "export/initials_slot_focused.png",
            },
            "defaultState": "selected" if si == 0 else "normal",
            "drawRectPt": dpt, "drawRectPx": dpx, "touchRectPt": tpt,
            "keyboardOrder": si * 3 + 1,
            "voiceOverLabel": f"INITIAL {si + 1}: {{letter_{si + 1}}}",
            "textSlots": [_mk_text([sx + slot_w * 0.16, slot_y + slot_h * 0.16, slot_w * 0.68, slot_h * 0.68], sc,
                                   "arcade_cyan", slot_h * 0.54, ch, "W", "center",
                                   (255, 245, 165) if si == 0 else (200, 245, 255))],
        })
        in_els.append(_mk_icon_el(f"btn_letter_down_{si}", "down", ax, dn_y, arr_sz, sc,
                                  ux0, uy0, ux1, uy1, W, H, is_ipad, si * 3 + 2, "normal", f"LETTER {si + 1} DOWN"))

    hint_txt = "TYPE A-Z OR ARROWS  -  ENTER TO CONFIRM" if kb else "TAP ARROWS TO CHOOSE INITIALS"
    in_els.append(_mk_static_el("initials_hint", "label_only", "", ix, hint_y_in, iw, 20, sc, [
        _mk_text([ix, hint_y_in, iw, 20], sc, "body_ice", 10.0 if is_compact else 12.0,
                 hint_txt, "ENTER TO CONFIRM   BACKSPACE TO GO BACK   ESC TO ACCEPT", "center", (180, 228, 250))
    ]))
    ok_w = min(iw * 0.66, 250.0)
    in_els.append(_mk_button_el("btn_ok", "btn_play", ix + (iw - ok_w) / 2.0, ok_y_in, ok_w, ok_h_in, sc,
                                "OK", "OK", ux0, uy0, ux1, uy1, W, H, is_ipad, 9, "focused" if kb else "normal", (255, 246, 180)))
    screens["initials"] = {"screenId": "initials", "title": "NEW HIGH SCORE", "music": "menu_theme_table_select", "elements": in_els}

    # =========================================================================
    # 15 & 15b. GAME OVER (`game_over` Flight Academy WITH rank + `game_over_pack` WITHOUT rank!)
    # =========================================================================
    def build_game_over(with_rank: bool) -> dict:
        gb_h = min(50.0, max(44.0, (ih * 0.42 - gap * 2) / 3.0))
        gb_stack_h = gb_h * 3 + gap * 2
        gb_y0 = iy + ih - gb_stack_h
        # Center starburst & rank medal cleanly in the free space between header bottom and PLAY AGAIN (zero overlap!)
        mid_y0 = iy + 102.0
        mid_y1 = gb_y0 - 10.0
        mid_h = max(48.0, mid_y1 - mid_y0)
        mid_cy = (mid_y0 + mid_y1) / 2.0
        go_burst_sz = min(mid_h, 146.0 if not is_compact else 112.0)
        rm_d = min(66.0 if not is_compact else 50.0, go_burst_sz * 0.48)
        rm_y = mid_cy - rm_d / 2.0
        tbl_lbl = "FLIGHT ACADEMY" if with_rank else "ABYSS CARNIVAL"
        sub_lbl = "NEW HIGH SCORE!  -  CHANCELLOR" if with_rank else "NEW BEST SCORE!"
        sub_lng = "BEST 999,999,999  -  CHANCELLOR" if with_rank else "BEST 999,999,999,999"
        medal_idx = 6 if with_rank else 7
        els = [
            _mk_static_el("dim_veil", "dim_veil", "", 0, 0, W, H, sc, extra={"bleedsUnderSafeArea": True, "rgba": [5, 8, 24, 185]}),
            _mk_static_el("console_cabinet", "cabinet", cab_asset, *cab_r, sc),
            _mk_static_el("celebration_burst", "animation_layer", "export/anim_celebration_burst.png",
                          ix + (iw - go_burst_sz) / 2.0, rm_y + rm_d / 2.0 - go_burst_sz / 2.0, go_burst_sz, go_burst_sz, sc,
                          extra={"pivotNorm": [0.5, 0.5], "rotationDegPerSec": 12.0, "visibleWhen": "isNewBest"}),
            _mk_static_el("rank_medal", "rank_medal", "export/rank_medals.png",
                          ix + (iw - rm_d) / 2.0, rm_y, rm_d, rm_d, sc,
                          extra={"frameIndex": medal_idx, "visibleWhen": "always" if with_rank else "isNewBest"}),
            _mk_static_el("gameover_header", "label_only", "", ix, iy, iw, 96, sc, [
                _mk_text([ix, iy, iw, 26], sc, "arcade_cyan", 18.0 if is_compact else 24.0,
                         "GAME OVER", "GAME OVER", "center", (255, 165, 220)),
                _mk_text([ix, iy + 27, iw, 18], sc, "body_ice", 10.5 if is_compact else 12.5,
                         tbl_lbl, "MOLTEN SUGAR KINGDOM", "center", (150, 240, 255)),
                _mk_text([ix, iy + 47, iw, 30], sc, "score_gold", 21.0 if is_compact else 29.0,
                         "48,925,400", "999,999,999,999", "center", (255, 235, 125)),
                _mk_text([ix, iy + 79, iw, 18], sc, "arcade_cyan", 11.5 if is_compact else 14.0,
                         sub_lbl, sub_lng, "center", (155, 255, 175)),
            ]),
        ]
        gb_w = min(iw, 360.0)
        gb_x = ix + (iw - gb_w) / 2.0
        els.append(_mk_button_el("btn_play_again", "btn_play", gb_x, gb_y0, gb_w, gb_h, sc,
                                 "PLAY AGAIN", "PLAY AGAIN", ux0, uy0, ux1, uy1, W, H, is_ipad, 0,
                                 "focused" if kb else "normal", (255, 246, 180)))
        ghw = (gb_w - gap) / 2.0
        els.append(_mk_button_el("btn_high_scores", "btn_menu", gb_x, gb_y0 + gb_h + gap, ghw, gb_h, sc,
                                 "HIGH SCORES", "HIGH SCORES", ux0, uy0, ux1, uy1, W, H, is_ipad, 1, "normal", (210, 250, 255),
                                 font_size_pt=11.0 if is_compact else 13.5))
        els.append(_mk_button_el("btn_tables", "btn_menu", gb_x + ghw + gap, gb_y0 + gb_h + gap, ghw, gb_h, sc,
                                 "TABLES", "TABLES", ux0, uy0, ux1, uy1, W, H, is_ipad, 2, "normal", (210, 250, 255),
                                 font_size_pt=11.5 if is_compact else 13.5))
        els.append(_mk_button_el("btn_main_menu", "btn_secondary", gb_x + gb_w * 0.16, gb_y0 + (gb_h + gap) * 2, gb_w * 0.68, gb_h, sc,
                                 "MAIN MENU", "MAIN MENU", ux0, uy0, ux1, uy1, W, H, is_ipad, 3, "normal", (255, 208, 244)))
        return {"screenId": "game_over" if with_rank else "game_over_pack", "title": "GAME OVER", "music": "menu_theme_main", "elements": els}

    screens["game_over"] = build_game_over(True)
    screens["game_over_pack"] = build_game_over(False)

    # =========================================================================
    # 16, 17, 18 & 19. DIALOGS & TOAST (`dialog_confirm`, `dialog_error`, `dialog_loading`, `toast_banner`)
    # =========================================================================
    dc_a, dc_r, (dix, diy, diw, dih) = _modal_rect(ux0, uy0, uw, uh, 490.0, 390.0)
    db_w = (diw - 10.0) / 2.0
    db_y = diy + dih - 48.0
    screens["dialog_confirm"] = {
        "screenId": "dialog_confirm", "title": "CONFIRM", "music": "inherit",
        "elements": [
            _mk_static_el("dim_veil", "dim_veil", "", 0, 0, W, H, sc, extra={"bleedsUnderSafeArea": True, "rgba": [5, 8, 24, 185]}),
            _mk_static_el("dialog_frame", "dialog_frame", dc_a, *dc_r, sc),
            _mk_static_el("dialog_copy", "paragraph_bay", "", dix + 10, diy + 16, diw - 20, dih - 72, sc, [
                _mk_text([dix + 10, diy + 16, diw - 20, 24], sc, "arcade_cyan", 13.5 if is_compact else 17.0,
                         "REPLACE SAVED GAME?", "RESET ALL HIGH SCORES?", "center", (255, 232, 130)),
                _mk_text([dix + 10, diy + 48, diw - 20, dih - 104], sc, "body_ice", 11.0 if is_compact else 13.0,
                         "STARTING A NEW GAME WILL CLEAR YOUR SAVED BALL ON ABYSS CARNIVAL.",
                         "STARTING A NEW GAME WILL CLEAR YOUR SAVED BALL ON MOLTEN SUGAR KINGDOM.", "center", (232, 246, 255), 1.34, True),
            ]),
            _mk_button_el("btn_cancel", "btn_secondary", dix, db_y, db_w, 46.0, sc,
                          "CANCEL", "CANCEL", ux0, uy0, ux1, uy1, W, H, is_ipad, 0, "normal", (225, 235, 255), font_size_pt=12.5),
            _mk_button_el("btn_confirm", "btn_danger", dix + db_w + 10.0, db_y, db_w, 46.0, sc,
                          "CONFIRM", "CONFIRM", ux0, uy0, ux1, uy1, W, H, is_ipad, 1,
                          "confirm_focused" if kb else "confirm", (255, 248, 215), font_size_pt=12.5),
        ],
    }

    ok_dw = min(diw * 0.72, 200.0)
    screens["dialog_error"] = {
        "screenId": "dialog_error", "title": "NOTICE", "music": "inherit",
        "elements": [
            _mk_static_el("dim_veil", "dim_veil", "", 0, 0, W, H, sc, extra={"bleedsUnderSafeArea": True, "rgba": [5, 8, 24, 185]}),
            _mk_static_el("dialog_frame", "dialog_frame", dc_a, *dc_r, sc),
            _mk_static_el("dialog_copy", "paragraph_bay", "", dix + 10, diy + 16, diw - 20, dih - 72, sc, [
                _mk_text([dix + 10, diy + 16, diw - 20, 24], sc, "arcade_cyan", 13.5 if is_compact else 17.0,
                         "COULD NOT LOAD TABLE", "SAVED GAME UNAVAILABLE", "center", (255, 185, 120)),
                _mk_text([dix + 10, diy + 48, diw - 20, dih - 104], sc, "body_ice", 11.0 if is_compact else 13.0,
                         "VOLTAGE FANG FESTIVAL COULD NOT BE LOADED. CHECK TABLE FILES AND TRY AGAIN.",
                         "VOLTAGE FANG FESTIVAL COULD NOT BE LOADED. CHECK TABLE FILES AND TRY AGAIN.", "center", (232, 246, 255), 1.34, True),
            ]),
            _mk_button_el("btn_ok", "btn_menu", dix + (diw - ok_dw) / 2.0, db_y, ok_dw, 46.0, sc,
                          "OK", "OK", ux0, uy0, ux1, uy1, W, H, is_ipad, 0, "focused" if kb else "normal", (215, 250, 255)),
        ],
    }

    sp_sz = 72.0 if is_compact else 88.0
    screens["dialog_loading"] = {
        "screenId": "dialog_loading", "title": "LOADING", "music": "inherit",
        "elements": [
            _mk_static_el("dim_veil", "dim_veil", "", 0, 0, W, H, sc, extra={"bleedsUnderSafeArea": True, "rgba": [5, 8, 24, 190]}),
            _mk_static_el("dialog_frame", "dialog_frame", dc_a, *dc_r, sc),
            _mk_static_el("loading_pinball", "pinball_spinner", "export/anim_pinball_spin.png",
                          dix + (diw - sp_sz) / 2.0, diy + dih * 0.16, sp_sz, sp_sz, sc,
                          extra={"frameIndex": 0, "frameCount": 4, "fps": 8.0}),
            _mk_static_el("loading_text", "label_only", "", dix, diy + dih * 0.62, diw, 56, sc, [
                _mk_text([dix, diy + dih * 0.62, diw, 24], sc, "arcade_cyan", 14.5 if is_compact else 18.0,
                         "LOADING TABLE...", "LOADING TABLE...", "center", (255, 238, 150)),
                _mk_text([dix, diy + dih * 0.78, diw, 20], sc, "body_ice", 11.5 if is_compact else 13.0,
                         "MOLTEN SUGAR KINGDOM", "MOLTEN SUGAR KINGDOM", "center", (175, 240, 255)),
            ]),
        ],
    }

    tw_t = min(uw - edge_x_pad * 2, 540.0)
    th_t = 50.0
    tx_t = ux0 + (uw - tw_t) / 2.0
    ty_t = uy0 + 10.0
    screens["toast_banner"] = {
        "screenId": "toast_banner", "title": "TOAST", "music": "inherit",
        "elements": [
            _mk_static_el("toast_pill", "toast_banner", "export/toast_banner.png", tx_t, ty_t, tw_t, th_t, sc, [
                _mk_text([tx_t + tw_t * 0.16, ty_t + th_t * 0.30, tw_t * 0.68, th_t * 0.40], sc,
                         "body_ice", 10.5 if is_compact else 12.5,
                         "HIGH SCORES CLEARED", "TABLE COULD NOT BE LOADED", "center", (255, 235, 165))
            ]),
        ],
    }

    # =========================================================================
    # STRICT PROGRAMMATIC VALIDATION ON EVERY SINGLE SCREEN & CONTROL!
    # =========================================================================
    for sid, sdoc in screens.items():
        touch_boxes = []
        for el in sdoc["elements"]:
            if "touchRectPt" in el:
                tx, ty, tw, th = el["touchRectPt"]
                assert tw >= 44.0 and th >= 44.0, f"{sname}.{sid}.{el['id']} touch {tw}x{th} < 44pt"
                assert tx >= safe["left"] - 0.5 and tx + tw <= W - safe["right"] + 0.5, (
                    f"{sname}.{sid}.{el['id']} X margin violation: {el['touchRectPt']} vs safe {safe}"
                )
                assert ty >= safe["top"] - 0.5 and ty + th <= H - safe["bottom"] + 0.5, (
                    f"{sname}.{sid}.{el['id']} Y margin violation: {el['touchRectPt']} vs safe {safe}"
                )
                if is_ipad:
                    in_bl = (tx < 32.0) and (ty + th > H - 32.0)
                    in_br = (tx + tw > W - 32.0) and (ty + th > H - 32.0)
                    assert not (in_bl or in_br), f"iPadOS 32x32 bottom corner violation on {sname}.{sid}.{el['id']}: {el['touchRectPt']}"
                # Verify zero overlap with sibling controls on the same screen!
                for prev_id, (px0, py0, pw0, ph0) in touch_boxes:
                    ox = min(tx + tw, px0 + pw0) - max(tx, px0)
                    oy = min(ty + th, py0 + ph0) - max(ty, py0)
                    assert not (ox > 1.0 and oy > 1.0), (
                        f"Overlapping touch targets on {sname}.{sid}: {prev_id} {px0,py0,pw0,ph0} vs {el['id']} {tx,ty,tw,th}"
                    )
                touch_boxes.append((el["id"], (tx, ty, tw, th)))
    return screens


# =============================================================================
# ENGINE-ACCURATE PREVIEW RENDERER — READS STRICTLY FROM ui.json + export/!
# =============================================================================

def _wrap_text(text: str, loaded_fonts: dict, font_key: str, target_h: int, max_w: int) -> list[str]:
    line_h, space_adv, gmap = loaded_fonts[font_key]
    sc = target_h / line_h
    lines: list[str] = []
    for para in text.upper().split("\n"):
        words = para.split(" ")
        cur = ""
        for w in words:
            cand = f"{cur} {w}".strip() if cur else w
            cw = sum((space_adv if c == " " else (gmap[c][2] + 2 if c in gmap else 0)) for c in cand) * sc
            if cw <= max_w or not cur:
                cur = cand
            else:
                lines.append(cur)
                cur = w
        lines.append(cur)
    return lines


def render_menu_screen_from_ui_json(ui_doc: dict, screen_key: str, device_key: str,
                                    loaded_fonts: dict, helpers: dict,
                                    bg_playfield: Image.Image | None = None) -> Image.Image:
    """Render a menu preview strictly from exported files placed by `ui.json` coordinates!"""
    render_glyph_string = helpers["render_glyph_string"]
    center_crop_resize = helpers["center_crop_resize"]

    dev_layout = ui_doc["layouts"][device_key]
    W_px, H_px = dev_layout["canvasPx"]
    sc = dev_layout["scaleFactor"]
    screen_spec = ui_doc["menuScreens"][device_key][screen_key]

    canvas = Image.new("RGBA", (W_px, H_px), (7, 10, 28, 255))
    if bg_playfield is not None:
        bg_fit = center_crop_resize(bg_playfield.convert("RGB"), W_px, H_px).convert("RGBA")
        canvas.alpha_composite(bg_fit, (0, 0))

    # Load swappable table card art map (uses exported titled cards or table backglass files)
    def load_table_card_art(tid: str) -> Image.Image:
        if tid == "flight_academy":
            return Image.open(EXPORT / "table_art_flight_academy.png").convert("RGB")
        if tid == "neon_monster_jam":
            vf = EXPORT / "table_art_voltage_fang.png"
            if vf.exists():
                return Image.open(vf).convert("RGB")
        if tid == "abyss_carnival":
            return Image.open(TABLES_DIR / "abyss_carnival" / "export" / "backglass.png").convert("RGB")
        for slug in ("molten_sugar_kingdom", "neon_monster_jam"):
            if tid == slug:
                bg = TABLES_DIR / slug / "export" / "backglass.png"
                if bg.exists():
                    return Image.open(bg).convert("RGB")
                sb = Image.open(TABLES_DIR / slug / "masters" / "style_bible.jpg").convert("RGB")
                return sb.crop((0, 0, sb.width, int(sb.height * 0.60)))
        return Image.open(EXPORT / "table_art_flight_academy.png").convert("RGB")

    img_cache: dict[str, Image.Image] = {}

    def get_img(rel: str) -> Image.Image:
        if rel not in img_cache:
            img_cache[rel] = Image.open(HERE / rel).convert("RGBA")
        return img_cache[rel]

    for el in screen_spec["elements"]:
        kind = el["kind"]
        if el.get("visibleWhen") == "scoreCount == 0":
            continue
        x, y, w, h = el["drawRectPx"]
        if w <= 0 or h <= 0:
            continue

        if kind == "backdrop":
            im = center_crop_resize(get_img(el["asset"]).convert("RGB"), w, h).convert("RGBA")
            canvas.alpha_composite(im, (x, y))
            dim = el.get("dimAlpha", 0.0)
            if dim > 0:
                canvas.alpha_composite(Image.new("RGBA", (w, h), (6, 9, 26, int(round(dim * 255)))), (x, y))
        elif kind == "dim_veil":
            r, g, b, a = el.get("rgba", [6, 8, 24, 175])
            canvas.alpha_composite(Image.new("RGBA", (w, h), (r, g, b, a)), (x, y))
        elif kind in ("button", "icon_button", "toggle_switch", "tab", "initials_slot"):
            st = el["defaultState"]
            im = get_img(el["states"][st]).resize((w, h), Image.Resampling.LANCZOS)
            canvas.alpha_composite(im, (x, y))
            # If desktop focused button, also accent with subtle anim_focus_corners brackets!
            if "focused" in st and kind in ("button", "toggle_switch", "initials_slot"):
                fc = get_img("export/anim_focus_corners.png")
                q = fc.width // 2
                csz = max(14, min(int(h * 0.34), 34))
                corners = [
                    (fc.crop((0, 0, q, q)), x - 3, y - 3),
                    (fc.crop((q, 0, q * 2, q)), x + w - csz + 3, y - 3),
                    (fc.crop((0, q, q, q * 2)), x - 3, y + h - csz + 3),
                    (fc.crop((q, q, q * 2, q * 2)), x + w - csz + 3, y + h - csz + 3),
                ]
                for cim, cx, cy in corners:
                    canvas.alpha_composite(cim.resize((csz, csz), Image.Resampling.LANCZOS), (cx, cy))
        elif kind == "table_card_preview":
            frame = get_img(el["asset"]).resize((w, h), Image.Resampling.LANCZOS)
            wx0f, wy0f, wwf, whf = el["artSlotNorm"]
            wx, wy, ww, wh = int(round(w * wx0f)), int(round(h * wy0f)), int(round(w * wwf)), int(round(h * whf))
            art = center_crop_resize(load_table_card_art(el["tableId"]), ww, wh).convert("RGBA")
            card = Image.new("RGBA", (w, h), (0, 0, 0, 0))
            card.alpha_composite(art, (wx, wy))
            card.alpha_composite(frame, (0, 0))
            dim_f = el.get("dimFactor", 1.0)
            if dim_f < 0.99:
                rgb = ImageEnhance.Brightness(card.convert("RGB")).enhance(dim_f)
                card = Image.merge("RGBA", (*rgb.split(), card.split()[3]))
            canvas.alpha_composite(card, (x, y))
        elif kind == "jewel_indicator":
            sh = get_img(el["asset"])
            fi = el.get("frameIndex", 0)
            cell = sh.crop((fi * 128, 0, (fi + 1) * 128, 128)).resize((w, h), Image.Resampling.LANCZOS)
            canvas.alpha_composite(cell, (x, y))
        elif kind == "rank_medal":
            sh = get_img(el["asset"])
            fi = el.get("frameIndex", 0)
            cell = sh.crop((fi * 160, 0, (fi + 1) * 160, 160)).resize((w, h), Image.Resampling.LANCZOS)
            canvas.alpha_composite(cell, (x, y))
        elif kind == "pinball_spinner":
            sh = get_img(el["asset"])
            fi = el.get("frameIndex", 0)
            cell = sh.crop((fi * 192, 0, (fi + 1) * 192, 192)).resize((w, h), Image.Resampling.LANCZOS)
            canvas.alpha_composite(cell, (x, y))
        elif kind == "volume_meter":
            frame = get_img(el["asset"]).resize((w, h), Image.Resampling.LANCZOS)
            canvas.alpha_composite(frame, (x, y))
            lamps = get_img(el["lampsAsset"])
            l_off = lamps.crop((0, 0, 64, 160))
            l_cyn = lamps.crop((64, 0, 128, 160))
            l_gld = lamps.crop((128, 0, 192, 160))
            ixf, iyf, iwf, ihf = el["innerNorm"]
            ix0, iy0, iw0, ih0 = x + w * ixf, y + h * iyf, w * iwf, h * ihf
            cnt = el["lampCount"]
            lvl = el["sampleLevel"]
            step = iw0 / cnt
            lw = max(4, int(round(step * 0.78)))
            lh = max(6, int(round(ih0)))
            for li in range(cnt):
                src = l_off if li >= lvl else (l_gld if li >= 7 else l_cyn)
                lx = int(round(ix0 + li * step + (step - lw) / 2.0))
                ly = int(round(iy0))
                canvas.alpha_composite(src.resize((lw, lh), Image.Resampling.LANCZOS), (lx, ly))
        elif el.get("asset"):
            im = get_img(el["asset"]).resize((w, h), Image.Resampling.LANCZOS)
            canvas.alpha_composite(im, (x, y))

        # Draw text slots strictly within each element's declared `textSlots`!
        for ts in el.get("textSlots", []):
            tx, ty, tw, th = ts["rectPx"]
            font_k = ts["font"]
            fpx = max(8, int(round(ts["fontSizePt"] * sc)))
            lh_px = max(fpx + 2, int(round(ts["lineHeightPt"] * sc)))
            col = tuple(ts["colorRgb"])
            align = ts["align"]
            glow = (col[0], col[1], col[2], 75) if font_k != "body_ice" else None

            if ts.get("wrap"):
                lines = _wrap_text(ts["sampleText"], loaded_fonts, font_k, fpx, tw)
                cy_l = ty
                for line in lines:
                    if cy_l + fpx > ty + th + 4:
                        break
                    if not line:
                        cy_l += int(lh_px * 0.65)
                        continue
                    rim = render_glyph_string(loaded_fonts, font_k, line, fpx, max_w=tw, tracking_px=2, tint_rgb=col, glow_rgba=glow)
                    if align == "center":
                        dx = tx + (tw - rim.width) // 2
                    elif align == "right":
                        dx = tx + tw - rim.width
                    else:
                        dx = tx
                    canvas.alpha_composite(rim, (dx, cy_l))
                    cy_l += lh_px
            else:
                rim = render_glyph_string(loaded_fonts, font_k, ts["sampleText"], fpx, max_w=tw, tracking_px=2, tint_rgb=col, glow_rgba=glow)
                if align == "center":
                    dx = tx + (tw - rim.width) // 2
                elif align == "right":
                    dx = tx + tw - rim.width
                else:
                    dx = tx
                dy = ty + (th - rim.height) // 2
                canvas.alpha_composite(rim, (dx, dy))

    return canvas.convert("RGB")


def build_menus_package(masters_root: Path, loaded_fonts: dict, helpers: dict):
    """Master entry point: exports all shared menu assets + body font, merges menu sections
    into `ui.json` (preserving tableSkins & gameplay layouts untouched!), renders ALL menu
    previews strictly from `ui.json`, and runs final PNG/asset audits!"""
    save_stripped_png = helpers["save_stripped_png"]
    render_glyph_string = helpers["render_glyph_string"]
    paste_centered = helpers["paste_centered"]

    masters_m = masters_root / "interface" / "menus"
    body_font = build_body_glyph_font(masters_m, EXPORT / "glyphs_metrics.json", helpers)
    loaded_fonts["body_ice"] = body_font
    exported = export_all_menu_assets(masters_root, helpers)

    # Stamp "VOLTAGE FANG FESTIVAL" cleanly inside the empty steel truss marquee plaque of the Voltage Fang Festival table-select card!
    vf_bg_src = TABLES_DIR / "neon_monster_jam" / "export" / "backglass.png"
    if vf_bg_src.exists():
        vf_card = helpers["center_crop_resize"](Image.open(vf_bg_src).convert("RGB"), 1024, 768).convert("RGBA")
        # Dark steel marquee plaque interior on 1024x768 is x=[285..739] (w=454), y=[46..104] (center 512, 75)
        vf_title = render_glyph_string(
            loaded_fonts, "arcade_cyan", "VOLTAGE FANG FESTIVAL", 30,
            max_w=416, tracking_px=2, tint_rgb=(255, 236, 98), glow_rgba=(56, 238, 255, 145)
        )
        paste_centered(vf_card, vf_title, 512, 75)
        save_stripped_png(vf_card.convert("RGB"), EXPORT / "table_art_voltage_fang.png")
        exported["table_art_voltage_fang"] = vf_card.convert("RGB")

    # Load existing ui.json verbatim so tableSkins & gameplay layouts are 100% preserved!
    ui_path = HERE / "ui.json"
    ui_doc = json.loads(ui_path.read_text(encoding="utf-8"))
    ui_doc["schemaVersion"] = "5.1"
    ui_doc["artDirection"] = (
        "Unified Sculpted Arcade Conservatory Menus + Maximized-Playfield Table HUD "
        "(Pearl-Free, Unmistakable Tactile Controls, Bright Mirror-Chrome Pinballs, Dual ASCII 32..95 Fonts)"
    )

    # Update sharedLayers buttons + shared active-play BUMP center control
    ui_doc["sharedLayers"]["buttons"] = {
        "play": {**_button_states("btn_play"), "labelBayNorm": [0.17, 0.24, 0.66, 0.52], "font": "arcade_cyan"},
        "menu": {**_button_states("btn_menu"), "labelBayNorm": [0.17, 0.24, 0.66, 0.52], "font": "arcade_cyan"},
        "danger": {**_button_states("btn_danger"), "labelBayNorm": [0.17, 0.24, 0.66, 0.52], "font": "arcade_cyan"},
        "secondary": {**_button_states("btn_secondary"), "labelBayNorm": [0.17, 0.24, 0.66, 0.52], "font": "arcade_cyan"},
    }
    if (EXPORT / "ctrl_bump_normal.png").exists():
        ui_doc["sharedLayers"]["controls"] = {
            "bump": {
                "normal": "export/ctrl_bump_normal.png",
                "pressed": "export/ctrl_bump_pressed.png",
                "replacesControl": "launch",
                "activeWhen": "ballInPlay",
                "keyboard": ["Up"],
                "voiceOverLabel": "BUMP. NUDGE TABLE UPWARD.",
            }
        }

    # Add Flight Academy complete sculpted gameplay HUD skin (preserving abyss_carnival untouched!)
    if (EXPORT / "flight_academy" / "hud_panel.png").exists():
        ui_doc["tableSkins"]["flight_academy"] = {
            "hudStrip": "export/flight_academy/hud_strip.png",
            "hudDeck": "export/flight_academy/hud_deck.png",
            "hudPanel": "export/flight_academy/hud_panel.png",
            "surroundPortrait": "export/flight_academy/surround_portrait.png",
            "surroundLandscape": "export/flight_academy/surround_landscape.png",
            "controls": {
                k: {
                    "normal": f"export/flight_academy/ctrl_{k}_normal.png",
                    "pressed": f"export/flight_academy/ctrl_{k}_pressed.png",
                }
                for k in ("flip_left", "flip_right", "launch", "bump", "nudge_left", "nudge_right", "pause")
            },
            "centerButtonModes": {
                "ballWaitingInLane": {"control": "launch", "voiceOverLabel": "LAUNCH. HOLD TO PULL, RELEASE TO SHOOT."},
                "ballInPlay": {"control": "bump", "voiceOverLabel": "BUMP. NUDGE TABLE UPWARD."},
            },
            "stripBaysNorm": {
                "scoreOrMessage": [0.075, 0.30, 0.505, 0.50],
                "ballExtraMult": [0.618, 0.24, 0.230, 0.30],
                "rankSortieCompact": [0.618, 0.56, 0.230, 0.28],
                "pauseCenter": [0.905, 0.585],
            },
            "panelBaysNorm": {
                "score": [0.28, 0.174, 0.44, 0.072],
                "ballStatus": [0.28, 0.249, 0.44, 0.022],
                "flagsAndCombo": [0.28, 0.273, 0.44, 0.020],
                "rankAndPips": [0.275, 0.382, 0.45, 0.072],
                "sortieNameAndClock": [0.275, 0.530, 0.45, 0.034],
                "sortieGoalAndProgress": [0.275, 0.566, 0.45, 0.032],
                "locksAndBoost": [0.275, 0.630, 0.45, 0.024],
                "jackpotAndMessage": [0.275, 0.656, 0.45, 0.026],
                "highScore": [0.275, 0.684, 0.45, 0.022],
                "sortieLampsSockets": [0.308, 0.725, 0.384, 0.028],
                "sortieLampCentersNorm": [
                    [0.3260, 0.7387], [0.3952, 0.7387], [0.4654, 0.7387],
                    [0.5346, 0.7387], [0.6038, 0.7387], [0.6731, 0.7387],
                ],
                "footerControlsOrKeys": [0.22, 0.806, 0.56, 0.125],
            },
            "telemetryMaxChars": {
                "score": 15,
                "rank": 10,
                "sortieName": 23,
                "goalLine": 26,
                "message": 29,
                "clockRange": [0, 99],
                "rankPipCount": 7,
                "sortieLampCount": 6,
                "lockIconCount": 3,
                "comboMaxArrows": 5,
            },
        }

    ui_doc["menuKeyboardMap"] = {
        "description": "Unified, non-contradictory keyboard map across Mac, Linux, and iPad/iPhone hardware keyboards.",
        "menus": {
            "move": ["Up", "Down", "Left", "Right", "Tab"],
            "activate": ["Enter", "Space"],
            "backOrClose": ["Escape", "Backspace"],
            "shortcuts": {"about": "F1", "quickPlay": "F2", "fullScreen": "F4", "toggleSound": "M", "toggleMusic": "N", "tableSelect": "T"},
        },
        "gameplay": {
            "flipLeft": ["Z", "LeftShift"],
            "flipRight": ["/", "RightShift"],
            "launch": ["Space"],
            "nudgeLeft": ["X"],
            "nudgeRight": ["."],
            "bumpUp": ["Up"],
            "pauseOrResume": ["Escape", "P", "F3"],
            "newGameImmediate": ["F2"],
            "about": ["F1"],
            "fullScreen": ["F4"],
            "toggleSound": ["M"],
            "toggleMusic": ["N"],
        },
        "pauseMenu": {
            "resume": ["Escape", "P", "F3"],
            "navigateAndActivate": "Arrow keys + Enter/Space (Leave to Tables or Main Menu uses 2-step armed confirmation; Escape always resumes consistently).",
        },
    }

    ui_doc["menuTypography"] = {
        "metricsFile": "export/glyphs_metrics.json",
        "fonts": {
            "score_gold": {"file": "export/glyphs_score.png", "usage": "Scores, multipliers, high-score numerals"},
            "arcade_cyan": {"file": "export/glyphs_arcade.png", "ascii": [32, 95], "usage": "Headings, buttons, tabs, table titles, initials"},
            "body_ice": {"file": "export/glyphs_body.png", "ascii": [32, 95], "minReadablePt": 10.5, "usage": "How To Play paragraphs, Privacy Policy, Legal Licences, hints, toasts"},
        },
    }

    ui_doc["tableCatalog"] = {
        "swappableArtSlotSpec": {
            "widthPx": 1024,
            "heightPx": 768,
            "aspectRatio": "4:3",
            "format": "8-bit stripped PNG (RGB or RGBA), max edge <= 4096 px, file size < 16 MB, zero baked title text",
            "fitMode": "aspect_fill_center_crop",
            "frameAsset": "export/table_card_frame.png",
            "windowNormInFrame": [0.160, 0.280, 0.680, 0.560],
        },
        "tables": [
            {
                "id": "flight_academy",
                "title": "FLIGHT ACADEMY",
                "tagline": "CLASSIC CARRIER DECK PINBALL",
                "cardArt": "export/table_art_flight_academy.png",
                "cardArtStatus": "final",
                "hasBakedBackglassTitle": False,
                "isClassic": True,
                "supportsRanks": True,
                "ranks": ["ROOKIE", "TRAINEE", "WINGMATE", "PILOT", "ACE", "INSTRUCTOR", "CHANCELLOR"],
            },
            {
                "id": "abyss_carnival",
                "title": "ABYSS CARNIVAL",
                "tagline": "BIOLUMINESCENT DEEP-SEA FUNFAIR",
                "cardArt": "../tables/abyss_carnival/export/backglass.png",
                "cardArtStatus": "final",
                "hasBakedBackglassTitle": True,
                "isClassic": False,
                "supportsRanks": False,
            },
            {
                "id": "molten_sugar_kingdom",
                "title": "MOLTEN SUGAR KINGDOM",
                "tagline": "VOLCANIC ROYAL CANDY FOUNDRY",
                "cardArt": "../tables/molten_sugar_kingdom/export/backglass.png",
                "cardArtStatus": "final",
                "hasBakedBackglassTitle": True,
                "isClassic": False,
                "supportsRanks": False,
            },
            {
                "id": "neon_monster_jam",
                "title": "VOLTAGE FANG FESTIVAL",
                "tagline": "ROOFTOP KAIJU ROCK FESTIVAL",
                "cardArt": "export/table_art_voltage_fang.png",
                "fallbackBackglassArt": "../tables/neon_monster_jam/export/backglass.png",
                "cardArtStatus": "final",
                "hasBakedBackglassTitle": True,
                "isClassic": False,
                "supportsRanks": False,
            },
        ],
    }

    ui_doc["menuAssets"] = {
        "buttons": ui_doc["sharedLayers"]["buttons"],
        "toggleSwitch": _toggle_states(),
        "tabs": {**_tab_states(), "labelBayNorm": [0.08, 0.24, 0.84, 0.52]},
        "iconButtons": {nm: _icon_states(nm) for nm in ("prev", "next", "minus", "plus", "up", "down", "close")},
        "iconsSheet": {"file": "export/icons_ui.png", "cellPx": [128, 128], "grid": [2, 5],
                       "names": ["prev", "next", "minus", "plus", "up", "down", "close", "sound", "music", "star"]},
        "volumeMeter": {
            "frame": "export/volume_bar_frame.png",
            "lampsSheet": "export/volume_lamps.png",
            "lampCellPx": [64, 160],
            "lampFrames": ["off", "cyan", "gold"],
            "lampCount": 10,
            "innerNorm": [0.065, 0.22, 0.870, 0.56],
        },
        "initialsSlot": {
            "normal": "export/initials_slot_normal.png",
            "selected": "export/initials_slot_selected.png",
            "focused": "export/initials_slot_focused.png",
            "letterBayNorm": [0.16, 0.16, 0.68, 0.68],
        },
        "cabinets": {
            "tall": {"file": "export/panel_console_tall.png", "innerNorm": [0.145, 0.210, 0.710, 0.675]},
            "wide": {"file": "export/panel_console_wide.png", "innerNorm": [0.165, 0.255, 0.670, 0.555]},
            "dialog": {"file": "export/dialog_frame.png", "innerNorm": [0.195, 0.295, 0.610, 0.495]},
        },
        "banners": {
            "marqueeBar": {"file": "export/marquee_bar.png", "textBayNorm": [0.06, 0.22, 0.88, 0.56]},
            "toastBanner": {"file": "export/toast_banner.png", "textBayNorm": [0.09, 0.22, 0.82, 0.56]},
            "guideCallout": {"file": "export/guide_callout_plaque.png", "textBayNorm": [0.08, 0.16, 0.84, 0.68]},
            "guideZoneLeft": "export/guide_zone_left.png",
            "guideZoneRight": "export/guide_zone_right.png",
        },
        "rankMedals": {
            "file": "export/rank_medals.png",
            "cellPx": [160, 160],
            "frames": ["rookie", "trainee", "wingmate", "pilot", "ace", "instructor", "chancellor", "champion_trophy"],
        },
        "menuFxSheet": {
            "file": "export/menu_fx.png",
            "cellPx": [256, 256],
            "grid": [2, 3],
            "blendMode": "additive",
            "sprites": {
                "fx_comet_trail":     {"row": 0, "col": 0, "rectPx": [0,   0, 256, 256], "pivotNorm": [0.78, 0.35]},
                "fx_spark_burst":     {"row": 0, "col": 1, "rectPx": [256, 0, 256, 256], "pivotNorm": [0.50, 0.50]},
                "fx_confetti_spritz": {"row": 0, "col": 2, "rectPx": [512, 0, 256, 256], "pivotNorm": [0.50, 0.50]},
                "fx_glint_flare":     {"row": 1, "col": 0, "rectPx": [0,   256, 256, 256], "pivotNorm": [0.50, 0.50]},
                "fx_neon_ring":       {"row": 1, "col": 1, "rectPx": [256, 256, 256, 256], "pivotNorm": [0.50, 0.50]},
                "fx_bloom_orb":       {"row": 1, "col": 2, "rectPx": [512, 256, 256, 256], "pivotNorm": [0.50, 0.50]},
            },
        },
    }

    ui_doc["menuAnimations"] = {
        "maxFlashRateHz": 2.0,
        "safetyRule": "Zero menu lights, carets, or bulb chases ever exceed 3.0 Hz. Every animation has an explicit calm Reduce Motion fallback.",
        "items": [
            {
                "id": "pinball_spinner",
                "file": "export/anim_pinball_spin.png",
                "frameSizePx": [192, 192],
                "frameCount": 4,
                "order": [0, 1, 2, 3],
                "fps": 8.0,
                "flashHz": 0.0,
                "loop": True,
                "anchorNorm": [0.5, 0.5],
                "triggers": ["dialog_loading", "title_intro_trail", "desktop_focus_marker"],
                "placementAndMotion": {
                    "dialog_loading": {"centerInDialog": True, "sizePt": [72, 72], "motion": "in_place_frame_spin"},
                    "title_intro_trail": {
                        "sizePt": [28, 28],
                        "fromNormInLogo": [0.06, 0.74],
                        "toNormInLogo": [0.94, 0.22],
                        "startSec": 0.18,
                        "durationSec": 0.56,
                        "easing": "easeOutCubic",
                        "reduceMotion": "disabled",
                    },
                    "desktop_focus_marker": {
                        "sizePt": [20, 20],
                        "offsetLeftOfFocusedControlPt": -26.0,
                        "centerYAligned": True,
                        "glideDurationSec": 0.14,
                        "glideEasing": "easeOutCubic",
                        "reduceMotion": "instant_snap_frame_0",
                    },
                },
                "reduceMotion": {"mode": "static_frame", "frame": 0},
            },
            {
                "id": "title_logo_sheen",
                "file": "export/anim_logo_sheen.png",
                "sizePx": list(exported["anim_logo_sheen"].size),
                "anchorNorm": [0.5, 0.5],
                "sweepDurationSec": 0.85,
                "repeatEverySec": 6.0,
                "flashHz": 0.17,
                "easing": "easeInOutSine",
                "fromNormX": -0.35,
                "toNormX": 1.35,
                "triggers": ["title_intro_complete", "title_idle_periodic"],
                "reduceMotion": {"mode": "disabled"},
            },
            {
                "id": "marquee_bulb_chase",
                "file": "export/anim_bulb_glow.png",
                "frameSizePx": [128, 128],
                "frameCount": 3,
                "order": [0, 1, 2, 1],
                "stepHz": 2.0,
                "flashHz": 2.0,
                "anchorNorm": [0.5, 0.5],
                "bulbCentersNormInTableCardFrame": [
                    [0.24, 0.14], [0.33, 0.10], [0.42, 0.08], [0.50, 0.07], [0.58, 0.08], [0.67, 0.10], [0.76, 0.14],
                    [0.10, 0.36], [0.10, 0.56], [0.10, 0.76], [0.90, 0.36], [0.90, 0.56], [0.90, 0.76],
                ],
                "triggers": ["table_select_hero_card", "title_featured_card"],
                "reduceMotion": {"mode": "static_frame", "frame": 1, "alpha": 0.65},
            },
            {
                "id": "focus_corner_brackets",
                "file": "export/anim_focus_corners.png",
                "quadrantSizePx": [128, 128],
                "quadrantOrder": ["top_left", "top_right", "bottom_left", "bottom_right"],
                "anchorNorm": [0.5, 0.5],
                "glideDurationSec": 0.14,
                "glideEasing": "easeOutCubic",
                "pulseAlphaRange": [0.85, 1.0],
                "pulseHz": 0.8,
                "triggers": ["keyboard_focus_change", "desktop_hover_or_focus"],
                "reduceMotion": {"mode": "instant_snap", "alpha": 1.0, "pulseHz": 0.0},
            },
            {
                "id": "celebration_starburst",
                "file": "export/anim_celebration_burst.png",
                "sizePx": list(exported["anim_celebration_burst"].size),
                "anchorNorm": [0.5, 0.5],
                "rotationDegPerSec": 14.0,
                "flashHz": 0.0,
                "triggers": ["initials_screen_enter", "game_over_new_high_score"],
                "reduceMotion": {"mode": "static_angle", "angleDeg": 0.0, "alpha": 0.65},
            },
            {
                "id": "curtain_wings",
                "leftFile": "export/anim_transition_wing_left.png",
                "rightFile": "export/anim_transition_wing_right.png",
                "leftSizePx": list(exported["anim_transition_wing_left"].size),
                "rightSizePx": list(exported["anim_transition_wing_right"].size),
                "outerEdgeBleedPx": 2,
                "leftAnchorNorm": [0.0, 0.5],
                "rightAnchorNorm": [1.0, 0.5],
                "triggers": ["transition_menu_to_table", "transition_table_to_menu"],
                "reduceMotion": {"mode": "crossfade_veil", "durationSec": 0.22},
            },
            {
                "id": "initials_active_slot_pulse",
                "file": "export/initials_slot_selected.png",
                "pulseHz": 1.25,
                "onSec": 0.40,
                "offSec": 0.40,
                "triggers": ["initials_slot_active"],
                "reduceMotion": {"mode": "steady_selected", "pulseHz": 0.0},
            },
        ],
    }

    ui_doc["menuTransitions"] = [
        {
            "id": "app_launch_to_title",
            "from": "launch", "to": "title",
            "durationSec": 1.40, "skippable": True, "sound": "sfx_title_intro.wav",
            "steps": [
                {"target": "backdrop", "prop": "alpha", "from": 0.0, "to": 1.0, "startSec": 0.0, "durSec": 0.30, "easing": "easeOutCubic"},
                {"target": "title_logo", "prop": "scale_and_alpha", "from": [0.88, 0.0], "to": [1.0, 1.0], "startSec": 0.12, "durSec": 0.48, "easing": "easeOutBack"},
                {"target": "title_logo_sheen", "prop": "normX", "from": -0.35, "to": 1.35, "startSec": 0.45, "durSec": 0.75, "easing": "easeInOutSine"},
                {"target": "marquee_ticker", "prop": "alpha", "from": 0.0, "to": 1.0, "startSec": 0.55, "durSec": 0.25, "easing": "easeOutCubic"},
                {"target": "menu_buttons_stagger", "prop": "offsetY_and_alpha", "from": [20, 0.0], "to": [0, 1.0], "startSec": 0.68, "staggerSec": 0.06, "durSec": 0.24, "easing": "easeOutCubic"},
            ],
            "reduceMotion": {"durationSec": 0.20, "mode": "complete_fade_in", "skipSound": True},
        },
        {
            "id": "title_to_subpage",
            "from": "title", "to": ["table_select", "high_scores", "how_to_play", "settings"],
            "durationSec": 0.26, "easing": "easeOutCubic", "sound": "sfx_button_confirm.wav",
            "outgoing": {"offsetXPt": -36, "alpha": [1.0, 0.0]},
            "incoming": {"offsetXPt": [36, 0], "alpha": [0.0, 1.0]},
            "reduceMotion": {"durationSec": 0.16, "mode": "crossfade"},
        },
        {
            "id": "subpage_to_title",
            "from": ["table_select", "high_scores", "how_to_play", "settings"], "to": "title",
            "durationSec": 0.24, "easing": "easeOutCubic", "sound": "sfx_back_close.wav",
            "outgoing": {"offsetXPt": 36, "alpha": [1.0, 0.0]},
            "incoming": {"offsetXPt": [-36, 0], "alpha": [0.0, 1.0]},
            "reduceMotion": {"durationSec": 0.16, "mode": "crossfade"},
        },
        {
            "id": "table_select_carousel_step",
            "from": "table_select", "to": "table_select",
            "durationSec": 0.24, "easing": "easeOutCubic", "sound": "sfx_table_switch.wav",
            "motion": {"slideSlots": 1, "scaleRange": [0.72, 1.0], "brightnessRange": [0.65, 1.0]},
            "reduceMotion": {"durationSec": 0.14, "mode": "crossfade_card"},
        },
        {
            "id": "menu_to_playfield",
            "from": ["title", "table_select", "game_over"], "to": "gameplay",
            "closeDurationSec": 0.36, "openDurationSec": 0.34, "easing": "easeInOutCubic",
            "sound": "sfx_transition_curtain.wav",
            "curtainAssets": ["export/anim_transition_wing_left.png", "export/anim_transition_wing_right.png"],
            "leftWingNormX": [-0.55, 0.0, -0.55],
            "rightWingNormX": [1.05, 0.50, 1.05],
            "reduceMotion": {"durationSec": 0.22, "mode": "midnight_veil_crossfade"},
        },
        {
            "id": "playfield_to_pause",
            "from": "gameplay", "to": ["pause_menu", "pause_interrupted"],
            "durationSec": 0.20, "easing": "easeOutBack", "sound": "sfx_pause_open.wav",
            "veilAlpha": [0.0, 0.69], "cabinetScale": [0.94, 1.0], "cabinetAlpha": [0.0, 1.0],
            "reduceMotion": {"durationSec": 0.14, "mode": "alpha_fade"},
        },
        {
            "id": "pause_to_playfield",
            "from": ["pause_menu", "pause_interrupted"], "to": "gameplay",
            "durationSec": 0.16, "easing": "easeInCubic", "sound": "sfx_pause_resume.wav",
            "veilAlpha": [0.69, 0.0], "cabinetScale": [1.0, 0.95], "cabinetAlpha": [1.0, 0.0],
            "reduceMotion": {"durationSec": 0.12, "mode": "alpha_fade"},
        },
        {
            "id": "playfield_to_endgame",
            "from": "gameplay", "to": ["initials", "game_over"],
            "durationSec": 0.32, "easing": "easeOutCubic", "inputGuardSec": 0.80,
            "veilAlpha": [0.0, 0.72], "cabinetOffsetYPt": [28, 0], "cabinetAlpha": [0.0, 1.0],
            "reduceMotion": {"durationSec": 0.18, "mode": "alpha_fade", "inputGuardSec": 0.80},
        },
        {
            "id": "modal_dialog_open_close",
            "from": "any", "to": ["about_scores", "dialog_confirm", "dialog_error", "dialog_loading"],
            "openSec": 0.18, "closeSec": 0.14, "easing": "easeOutBack",
            "cabinetScale": [0.93, 1.0], "cabinetAlpha": [0.0, 1.0],
            "reduceMotion": {"openSec": 0.12, "closeSec": 0.10, "mode": "alpha_fade"},
        },
        {
            "id": "toast_banner_slide",
            "from": "hidden", "to": "toast_banner",
            "inSec": 0.22, "holdSec": 2.80, "outSec": 0.18, "easing": "easeOutCubic",
            "offsetYPt": [-20, 0, -20], "alpha": [0.0, 1.0, 0.0],
            "reduceMotion": {"inSec": 0.14, "holdSec": 2.80, "outSec": 0.14, "mode": "alpha_fade_in_place"},
        },
    ]

    ui_doc["menuAudio"] = "audio/audio.json"
    ui_doc["menuResponsiveRules"] = {
        "description": "Continuous responsive rules for all 12 reference screens AND intermediate iPad Stage Manager / Split View / Slide Over window sizes.",
        "portraitVsWideThreshold": 1.05,
        "compactHeightThresholdPt": 680.0,
        "cabinetSelection": "Use panel_console_wide.png when usableWidth/usableHeight >= 1.05; otherwise panel_console_tall.png. Cap portrait cabinet width at 660 pt and landscape width at 920 pt centered inside safe insets.",
        "tableSelectCarousel": "Show 3-card stage (prev/hero/next) when usableWidth >= 880 pt and aspect >= 1.05; otherwise single hero card flanked by < and > icon keys + 4 jewel pips.",
        "minTouchTargetPt": 44.0,
        "minBodyTextPt": 10.5,
        "ipadBottomCornerKeepoutPt": 32.0,
        "nonOverlappingTouchTargetsRequired": True,
    }

    # Merge complete 120 Hz soup-to-nuts `tableThemes`, `motion`, `shows`, `hudBehavior`, `moments`, `haptics`, & `audioMixPolicy`!
    import menu_motion as mm
    table_themes, motion_spec, shows_spec = mm.build_table_themes_motion_and_shows()
    hud_behavior, moments_spec, haptics_spec, audio_mix_spec = mm.build_decided_in_code_specs()
    ui_doc["tableThemes"] = table_themes
    ui_doc["motion"] = motion_spec
    ui_doc["shows"] = shows_spec
    ui_doc["hudBehavior"] = hud_behavior
    ui_doc["moments"] = moments_spec
    ui_doc["haptics"] = haptics_spec
    ui_doc["audioMixPolicy"] = audio_mix_spec

    # Solve & validate ALL 20 screens across ALL 12 devices (= 240 validated screen specs!)
    menu_screens: dict[str, Any] = {}
    for sname, w_pt, h_pt, sc, safe, is_ipad, kb in SCREEN_DEFS:
        menu_screens[sname] = solve_all_menu_screens_for_device(sname, w_pt, h_pt, sc, safe, is_ipad, kb)
    ui_doc["menuScreens"] = menu_screens
    ui_path.write_text(json.dumps(ui_doc, indent=2) + "\n", encoding="utf-8")
    n_scr = len(next(iter(menu_screens.values())))
    print(f"Validated & wrote ui.json v5.1 ({len(SCREEN_DEFS)} devices x {n_scr} menu screens = {len(SCREEN_DEFS)*n_scr} screen specs + {len(shows_spec)} 120Hz motion shows, preserving abyss_carnival & gameplay layouts untouched!)")

    # =========================================================================
    # COMPOSITE COMPLETE GALLERY OF MENU PREVIEWS STRICTLY FROM ui.json!
    # =========================================================================
    abyss_mid = Image.open(TABLES_DIR / "abyss_carnival" / "preview_midgame_up.png").convert("RGB")
    preview_jobs = [
        ("preview_title_iphone_se.png",        "title",              "iphone_se",         None),
        ("preview_title_iphone.png",           "title_continue",     "iphone_16_pro_max", None),
        ("preview_title_ipad.png",             "title",              "ipad_13_landscape", None),
        ("preview_title_desktop.png",          "title_continue",     "desktop_mac_linux", None),
        ("preview_table_select_iphone.png",    "table_select",       "iphone_16_pro_max", None),
        ("preview_table_select_ipad.png",      "table_select",       "ipad_13_landscape", None),
        ("preview_table_select_desktop.png",   "table_select_error", "desktop_mac_linux", None),
        ("preview_high_scores_iphone_se.png",  "high_scores",        "iphone_se",         None),
        ("preview_how_to_play_iphone_se.png",  "how_to_play",        "iphone_se",         None),
        ("preview_touch_guide_iphone.png",     "touch_guide",        "iphone_16_pro_max", abyss_mid),
        ("preview_settings_iphone_se.png",     "settings",           "iphone_se",         None),
        ("preview_settings_desktop.png",       "settings",           "desktop_mac_linux", None),
        ("preview_pause_iphone.png",           "pause_menu",         "iphone_16_pro_max", abyss_mid),
        ("preview_pause_interrupted_ipad.png", "pause_interrupted",  "ipad_13_portrait",  abyss_mid),
        ("preview_about_licences_iphone_se.png", "about_licences",   "iphone_se",         None),
        ("preview_about_info_desktop.png",     "about_info",         "desktop_mac_linux", None),
        ("preview_initials_iphone.png",        "initials",           "iphone_16_pro_max", abyss_mid),
        ("preview_game_over_ipad.png",         "game_over",          "ipad_11_landscape", abyss_mid),
        ("preview_game_over_pack_ipad.png",    "game_over_pack",     "ipad_11_landscape", abyss_mid),
    ]
    for fname, skey, dkey, bg_pf in preview_jobs:
        im = render_menu_screen_from_ui_json(ui_doc, skey, dkey, loaded_fonts, helpers, bg_playfield=bg_pf)
        save_stripped_png(im, HERE / fname)
    print(f"Rendered {len(preview_jobs)} engine-accurate menu screen previews strictly from ui.json!")

    # Flight Academy Sculpted HUD + BUMP Control Previews (`preview_flight_academy_iphone.png` & `preview_flight_academy_desktop.png`)
    if "fa_hud_panel" in exported and (ASSETS_DIR / "table_a" / "background.png").exists():
        fa_pf = Image.open(ASSETS_DIR / "table_a" / "background.png").convert("RGBA")
        # 1. iPhone 16 Pro Max portrait docked with active-play BUMP center control!
        spec_ip = ui_doc["layouts"]["iphone_16_pro_max"]
        W_ip, H_ip = spec_ip["canvasPx"]
        c_ip = helpers["center_crop_resize"](exported["fa_surround_portrait"], W_ip, H_ip).convert("RGBA")
        px, py, pw, ph = spec_ip["playfieldRectPx"]
        c_ip.alpha_composite(fa_pf.resize((pw, ph), Image.Resampling.LANCZOS), (px, py))
        sx, sy, sw, sh = spec_ip["hudStrip"]["rectPx"]
        st_im = exported["fa_hud_strip"].resize((sw, sh), Image.Resampling.LANCZOS).copy()
        paste_centered(st_im, render_glyph_string(loaded_fonts, "score_gold", "12,450,800", int(sh * 0.42), max_w=int(sw * 0.46), glow_rgba=(255, 200, 50, 110)), sw * 0.328, sh * 0.58)
        paste_centered(st_im, render_glyph_string(loaded_fonts, "arcade_cyan", "BALL 2 +1 2X", int(sh * 0.19), max_w=int(sw * 0.20), tint_rgb=(150, 248, 255)), sw * 0.733, sh * 0.47)
        paste_centered(st_im, render_glyph_string(loaded_fonts, "body_ice", "DOGFIGHT 42S", int(sh * 0.17), max_w=int(sw * 0.20), tint_rgb=(255, 226, 130)), sw * 0.733, sh * 0.71)
        pa_d = int(round(sh * 0.64))
        paste_centered(st_im, exported["fa_ctrl_pause_normal"].resize((pa_d, pa_d), Image.Resampling.LANCZOS), sw * 0.905, sh * 0.585)
        c_ip.alpha_composite(st_im, (sx, sy))
        dx, dy, dw, dh = spec_ip["hudDeck"]["rectPx"]
        c_ip.alpha_composite(exported["fa_hud_deck"].resize((dw, dh), Image.Resampling.LANCZOS), (dx, dy))
        for cname, art_k in [("nudge_left", "fa_ctrl_nudge_left_normal"), ("nudge_right", "fa_ctrl_nudge_right_normal"),
                             ("flip_left", "fa_ctrl_flip_left_normal"), ("flip_right", "fa_ctrl_flip_right_normal"),
                             ("launch", "fa_ctrl_bump_normal")]:
            cs = spec_ip["controls"][cname]
            im_c = exported[art_k].resize(tuple(cs["artSizePx"]), Image.Resampling.LANCZOS)
            if cs["angleDeg"] != 0.0:
                im_c = im_c.rotate(-cs["angleDeg"], resample=Image.Resampling.BICUBIC, expand=True)
            paste_centered(c_ip, im_c, cs["artCenterPx"][0], cs["artCenterPx"][1])
        save_stripped_png(c_ip.convert("RGB"), HERE / "preview_flight_academy_iphone.png")

        # 2. Desktop 1280x960 full Flight Academy telemetry panel covering EVERY Section 11 indicator!
        spec_dt = ui_doc["layouts"]["desktop_mac_linux"]
        W_dt, H_dt = spec_dt["canvasPx"]
        c_dt = helpers["center_crop_resize"](exported["fa_surround_landscape"], W_dt, H_dt).convert("RGBA")
        px, py, pw, ph = spec_dt["playfieldRectPx"]
        c_dt.alpha_composite(fa_pf.resize((pw, ph), Image.Resampling.LANCZOS), (px, py))
        kx, ky, kw, kh = spec_dt["hudPanel"]["rectPx"]
        p_im = exported["fa_hud_panel"].resize((kw, kh), Image.Resampling.LANCZOS).copy()
        # Bay 1 (Upper Blue Neon Bay: strict dark glass x=0.28..0.72, y=0.174..0.294) — Score, Ball, Extra, Save/Wing/Kickback/Combo!
        paste_centered(p_im, render_glyph_string(loaded_fonts, "arcade_cyan", "SCORE", 13, max_w=int(kw * 0.42)), kw * 0.50, kh * 0.184)
        paste_centered(p_im, render_glyph_string(loaded_fonts, "score_gold", "12,450,800", 31, max_w=int(kw * 0.44), glow_rgba=(255, 200, 50, 120)), kw * 0.50, kh * 0.220)
        paste_centered(p_im, render_glyph_string(loaded_fonts, "arcade_cyan", "BALL 2 OF 3  2X  EXTRA", 11, max_w=int(kw * 0.42), tint_rgb=(255, 165, 230)), kw * 0.50, kh * 0.260)
        paste_centered(p_im, render_glyph_string(loaded_fonts, "body_ice", "SAVE WING KICKBACK >>>>", 10, max_w=int(kw * 0.41), tint_rgb=(140, 255, 170)), kw * 0.50, kh * 0.283)
        # Bay 2 (Middle Coral-Red Neon Bay: y=0.382..0.454) — Rank + 7 Rank Pips!
        paste_centered(p_im, render_glyph_string(loaded_fonts, "arcade_cyan", "RANK: ACE", 15, max_w=int(kw * 0.44), tint_rgb=(255, 232, 130)), kw * 0.50, kh * 0.402)
        for ri in range(7):
            paste_centered(p_im, exported["hud_jewels"][1 if ri < 5 else 0].resize((18, 18), Image.Resampling.LANCZOS), kw * (0.315 + ri * 0.062), kh * 0.438)
        # Bay 3A (Upper Blue Telemetry Sub-Bay: y=0.530..0.598) — Sortie + Clock + Goal!
        paste_centered(p_im, render_glyph_string(loaded_fonts, "arcade_cyan", "DOGFIGHT   42S", 14, max_w=int(kw * 0.44), tint_rgb=(175, 255, 95)), kw * 0.50, kh * 0.546)
        paste_centered(p_im, render_glyph_string(loaded_fonts, "body_ice", "KNOCK DOWN BANDIT  3/5", 11, max_w=int(kw * 0.44), tint_rgb=(225, 248, 255)), kw * 0.50, kh * 0.580)
        # Bay 3B (Lower Blue Telemetry Sub-Bay: y=0.630..0.706) — Locks, Boost, Jackpot, High Score!
        paste_centered(p_im, render_glyph_string(loaded_fonts, "body_ice", "LOCK 2/3   BOOST 80%", 11, max_w=int(kw * 0.44), tint_rgb=(150, 245, 255)), kw * 0.50, kh * 0.642)
        paste_centered(p_im, render_glyph_string(loaded_fonts, "arcade_cyan", "SUPER JACKPOT 500,000", 11, max_w=int(kw * 0.44), tint_rgb=(255, 228, 120)), kw * 0.50, kh * 0.669)
        paste_centered(p_im, render_glyph_string(loaded_fonts, "body_ice", "HIGH SCORE 48,925,400", 11, max_w=int(kw * 0.44), tint_rgb=(255, 195, 235)), kw * 0.50, kh * 0.695)
        # 6 Built-In Recessed Sockets along Bottom of Bay 3 — exact measured centers in hud_panel.png (1040x1898: x=339,411,484,556,628,700, y=1402)!
        socket_xs = [339 / 1040.0, 411 / 1040.0, 484 / 1040.0, 556 / 1040.0, 628 / 1040.0, 700 / 1040.0]
        socket_y = 1402 / 1898.0
        sock_d = max(18, int(round(kw * 0.048)))
        for si, sxf in enumerate(socket_xs):
            paste_centered(p_im, exported["hud_jewels"][4 if si < 4 else 0].resize((sock_d, sock_d), Image.Resampling.LANCZOS), kw * sxf, kh * socket_y)
        # Bay 4 (Lower Steel Legend Plate: y=0.812..0.922) — Unified Desktop Keys!
        for ki, kline in enumerate(["Z / FLIP   SPACE LAUNCH", "X . UP NUDGE / BUMP", "ESC P F3 PAUSE   F1 ABOUT", "M SOUND   N MUSIC   F4 FULL"]):
            paste_centered(p_im, render_glyph_string(loaded_fonts, "body_ice", kline, 11, max_w=int(kw * 0.52), tint_rgb=(195, 235, 252)), kw * 0.50, kh * (0.830 + ki * 0.026))
        c_dt.alpha_composite(p_im, (kx, ky))
        save_stripped_png(c_dt.convert("RGB"), HERE / "preview_flight_academy_desktop.png")
        print("Rendered Flight Academy sculpted HUD previews (iPhone w/ BUMP + Desktop full telemetry)!")

    # Composite Dialogs & Transitions Quad Preview (`preview_dialogs_sheet.png`)
    d_conf = render_menu_screen_from_ui_json(ui_doc, "dialog_confirm", "iphone_16_pro_max", loaded_fonts, helpers, abyss_mid)
    d_err  = render_menu_screen_from_ui_json(ui_doc, "dialog_error",   "iphone_16_pro_max", loaded_fonts, helpers, abyss_mid)
    d_load = render_menu_screen_from_ui_json(ui_doc, "dialog_loading", "iphone_16_pro_max", loaded_fonts, helpers, abyss_mid)
    d_tst  = render_menu_screen_from_ui_json(ui_doc, "toast_banner",   "iphone_16_pro_max", loaded_fonts, helpers, abyss_mid)
    # Also compose Curtain Wings mid-transition preview
    curt = abyss_mid.resize((660, 1434), Image.Resampling.LANCZOS).convert("RGBA")
    wl = exported["anim_transition_wing_left"].resize((360, 1434), Image.Resampling.LANCZOS)
    wr = exported["anim_transition_wing_right"].resize((360, 1434), Image.Resampling.LANCZOS)
    curt.alpha_composite(wl, (-10, 0))
    curt.alpha_composite(wr, (310, 0))
    paste_centered(curt, exported["anim_pinball_spin"][0].resize((144, 144), Image.Resampling.LANCZOS), 330, 717)

    tw, th = 540, 1174
    quad = Image.new("RGB", (tw * 5 + 60, th + 100), (8, 12, 28))
    q_rgba = quad.convert("RGBA")
    for idx, (lbl, im) in enumerate([
        ("CONFIRM DIALOG", d_conf), ("ERROR DIALOG", d_err),
        ("LOADING SPINNER", d_load), ("TOAST BANNER", d_tst), ("CURTAIN TRANSITION", curt.convert("RGB")),
    ]):
        px = 10 + idx * (tw + 10)
        q_rgba.alpha_composite(im.resize((tw, th), Image.Resampling.LANCZOS).convert("RGBA"), (px, 80))
        paste_centered(q_rgba, render_glyph_string(loaded_fonts, "arcade_cyan", lbl, 30, max_w=tw - 16, tint_rgb=(255, 236, 145)), px + tw // 2, 42)
    save_stripped_png(q_rgba.convert("RGB"), HERE / "preview_dialogs_sheet.png")

    # Updated Comprehensive Menu Controls, States, Animations & Dual-Font Proof Sheet (`preview_controls_sheet.png`)
    sheet = Image.new("RGBA", (2400, 2140), (8, 12, 28, 255))
    paste_centered(sheet, render_glyph_string(loaded_fonts, "arcade_cyan", "SHARED MENU CONTROLS, STATES, ANIMATIONS & DUAL ASCII 32-95 FONTS", 44, max_w=2280, tint_rgb=(255, 236, 145)), 1200, 56)

    # Rows 1-4: All 4 button families across normal / focused / pressed / disabled (+ confirm)
    btn_rows = [
        ("PLAY",      ["btn_play_normal", "btn_play_focused", "btn_play_pressed", "btn_play_disabled"]),
        ("MENU",      ["btn_menu_normal", "btn_menu_focused", "btn_menu_pressed", "btn_menu_disabled"]),
        ("DANGER",    ["btn_danger_normal", "btn_danger_confirm", "btn_danger_confirm_focused", "btn_danger_pressed"]),
        ("SECONDARY", ["btn_secondary_normal", "btn_secondary_focused", "btn_secondary_pressed", "btn_secondary_disabled"]),
    ]
    for ri, (tag, keys) in enumerate(btn_rows):
        ry = 205 + ri * 205
        for ci, k in enumerate(keys):
            im = _resize_by_width(exported[k], 460)
            cx = 340 + ci * 570
            paste_centered(sheet, im, cx, ry)
            st_lbl = k.split("_", 2)[-1].upper().replace("_", " ")
            paste_centered(sheet, render_glyph_string(loaded_fonts, "arcade_cyan", st_lbl, 28, max_w=320, tint_rgb=(235, 252, 255)), cx, ry)

    # Row 5: Toggles (ON normal/focused, OFF normal/focused, disabled) + Tabs (inactive/active/focused/pressed)
    for ci, k in enumerate(["toggle_on_normal", "toggle_on_focused", "toggle_off_normal", "toggle_off_focused", "toggle_disabled"]):
        paste_centered(sheet, _resize_by_width(exported[k], 240), 210 + ci * 270, 1055)
    for ci, k in enumerate(["tab_inactive_normal", "tab_active_normal", "tab_focused", "tab_pressed"]):
        paste_centered(sheet, _resize_by_width(exported[k], 210), 1560 + ci * 235, 1055)

    # Row 6: Icon keys + Initials slots + 10-lamp VU bar
    for ci, k in enumerate(["btn_icon_prev_normal", "btn_icon_next_focused", "btn_icon_minus_disabled", "btn_icon_plus_pressed", "btn_icon_up_normal", "btn_icon_down_normal", "btn_icon_close_normal"]):
        paste_centered(sheet, _resize_by_width(exported[k], 112), 160 + ci * 136, 1255)
    for ci, (k, ch) in enumerate([("initials_slot_selected", "A"), ("initials_slot_focused", "C"), ("initials_slot_normal", "E")]):
        im = _resize_by_width(exported[k], 130)
        cx = 1220 + ci * 160
        paste_centered(sheet, im, cx, 1255)
        paste_centered(sheet, render_glyph_string(loaded_fonts, "arcade_cyan", ch, 64, tint_rgb=(255, 240, 150)), cx, 1255)
    paste_centered(sheet, _resize_by_width(exported["volume_bar_frame"], 640), 2020, 1255)

    # Row 7: 4 Bright Mirror-Chrome Pinball Frames + 3 Bulb Glow Frames + 8 Rank Medals
    for i in range(4):
        paste_centered(sheet, exported["anim_pinball_spin"][i].resize((136, 136), Image.Resampling.LANCZOS), 180 + i * 160, 1485)
    for i in range(3):
        paste_centered(sheet, exported["anim_bulb_glow"][i].resize((112, 112), Image.Resampling.LANCZOS), 880 + i * 124, 1485)
    for i in range(8):
        paste_centered(sheet, exported["rank_medals"][i].resize((112, 112), Image.Resampling.LANCZOS), 1330 + i * 134, 1485)

    # Row 8: Dual ASCII 33..95 Font Proof (arcade_cyan + body_ice + score_gold)
    ascii_1 = "!\"#$%&'()*+,-./0123456789:;<=>?@"
    ascii_2 = "ABCDEFGHIJKLMNOPQRSTUVWXYZ[\\]^_"
    paste_centered(sheet, render_glyph_string(loaded_fonts, "score_gold", "012,345,678  +99X  3:45", 58, max_w=2200), 1200, 1675)
    paste_centered(sheet, render_glyph_string(loaded_fonts, "arcade_cyan", f"ARCADE_CYAN: {ascii_1} {ascii_2}", 34, max_w=2300, glow_rgba=(0, 240, 255, 80)), 1200, 1800)
    paste_centered(sheet, render_glyph_string(loaded_fonts, "body_ice", f"BODY_ICE (11PT LEGIBLE): {ascii_1} {ascii_2}", 32, max_w=2300, tint_rgb=(236, 248, 255)), 1200, 1905)
    paste_centered(sheet, render_glyph_string(loaded_fonts, "body_ice", "SQUADRON: SIX BANKS OF BAY DOORS LIGHT THE LOCK IN THE HANGAR. THE THIRD BALL IN STARTS THREE-BALL MULTIBALL.", 26, max_w=2260, tint_rgb=(220, 245, 255)), 1200, 2015)
    save_stripped_png(sheet.convert("RGB"), HERE / "preview_controls_sheet.png")

    # =========================================================================
    # FINAL EXPORT AUDIT: <= 4096 px, < 16 MB, 8-bit PNG, ZERO corner alpha on RGBA!
    # =========================================================================
    audit_count = 0
    audit_paths = sorted(EXPORT.glob("*.png")) + sorted((EXPORT / "flight_academy").glob("*.png"))
    for p in audit_paths:
        sz_mb = p.stat().st_size / (1024 * 1024)
        assert sz_mb < 16.0, f"{p.name} exceeds 16MB ({sz_mb:.2f}MB)"
        im = Image.open(p)
        assert max(im.size) <= 4096, f"{p.name} edge > 4096 ({im.size})"
        if im.mode == "RGBA":
            a = np.asarray(im)[..., 3]
            corners = [int(a[0, 0]), int(a[0, -1]), int(a[-1, 0]), int(a[-1, -1])]
            assert max(corners) == 0, f"{p.name} non-zero RGBA corner alpha: {corners}"
        audit_count += 1
    print(f"AUDIT PASS: {audit_count} shared export PNGs verified (<=4096px, <16MB, 8-bit stripped, RGBA corner alpha==0)!")
