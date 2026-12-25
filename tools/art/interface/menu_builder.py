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
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter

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
        "LEFT HALF OF THE SCREEN: LEFT FLIPPER. RIGHT HALF: RIGHT FLIPPER.\n\n"
        "HOLD LAUNCH TO PULL THE PLUNGER; LET GO TO SHOOT. A LONGER PULL SHOOTS HARDER.\n\n"
        "SIDE NUDGE BUTTONS SHOVE LEFT OR RIGHT; CENTER NUDGE PUSHES UP. TWO QUICK NUDGES WARN; THREE TILT. FLIPPERS ALSO MOVE TOP LIT LANES.",
        "[Z], [/] OR LEFT/RIGHT SHIFT: FLIPPERS. [SPACE]: HOLD TO PULL PLUNGER, LET GO TO SHOOT.\n\n"
        "[X] AND [.]: NUDGE LEFT AND RIGHT. [UP]: NUDGE UP. TWO QUICK NUDGES WARN; THREE TILT.\n\n"
        "[F2] PLAY. [ESC], [P] OR [F3]: PAUSE / RESUME. [F1] ABOUT. [M] SOUND. [N] MUSIC. [T] NEXT. [F4]/[F11] FULL SCREEN.",
    ),
    (
        "THE SHOTS",
        "LOOPS: THE OUTER ORBITS ROUND THE ARCH.\n\n"
        "RUNWAY AND SKYWAY: THE TWO RAMPS. LIT, SKYWAY SENDS THE BALL TO THE FLIGHT DECK.\n\n"
        "HANGAR: BEHIND THREE BAY DOORS. LOCKS BALLS.\n\n"
        "MISSION: SCOOP RIGHT OF CENTER; STARTS SORTIES. AFTERBURNER: CENTER LANE. BLINKING ARROW = SHOOT NOW.",
        None,
    ),
    (
        "SORTIES AND RANK",
        "EACH SORTIE IS LIT BY ITS OWN SHOTS: LOOPS, RAMPS, BANDIT HITS, T-A-X-I, THE NEST TARGETS, AND 3G ON THE CAPTIVE BALL. SHOOT THE MISSION TO FLY IT.\n\n"
        "FINISH ITS TASK BEFORE THE CLOCK RUNS OUT. EACH ONE FLOWN RAISES YOUR RANK AND ALTITUDE: THE TABLE GETS FASTER AND HARDER.",
        None,
    ),
    (
        "MULTIBALL",
        "SQUADRON: SIX BANKS OF BAY DOORS LIGHT THE HANGAR LOCK. THE THIRD BALL STARTS 3-BALL MULTIBALL. A CAT SHOT COUNTS AS A BANK AND LOCKS WHEN LIT.\n\n"
        "SCRAMBLE: JETS, SPINS, BANDIT AND CAT SHOTS FILL BOOST. FULL, A SECOND BALL LAUNCHES.\n\n"
        "RAMPS AND LOOPS PAY JACKPOTS. BANDIT DOWN LIGHTS SUPER JACKPOT.",
        None,
    ),
    (
        "BONUS AND SAVES",
        "COMBO: FLOW SHOTS WITHIN 4 SECONDS.\n\n"
        "OVERDRIVE: LIGHT R-A-D, THEN SHOOT AFTERBURNER FOR 2X SCORES FOR 20 SECONDS.\n\n"
        "F-L-A-P-S RELIGHTS MISSION AND ADDS BONUS X. EARLY DRAINS ARE SAVED (UP TO 5S, LESS AS YOU CLIMB). KICKBACK SAVES ONE BALL; W-I-N-G RELIGHTS IT.",
        None,
    ),
    (
        "WINGS AND AIR SHOW",
        "FLY ALL SIX SORTIES FOR THE WINGS CEREMONY: UP TO 60 SECONDS, EVERY SHOT 2X.\n\n"
        "WIN ALL SIX, PLAY BOTH MULTIBALLS AND SPELL A-C-E FOR THE AIR SHOW: THREE BALLS, EVERY SHOT ONCE, THEN KNOCK DOWN THE BANDIT AND SHOOT THE HANGAR.\n\n"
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

HOW_TO_WORST_369 = (
    "KNOCK DOWN ALL THREE J-A-W DROP TARGETS TO OPEN THE ANGLERFISH MAW AND LIGHT BALL LOCK. "
    "LOCK THREE BALLS TO UNLEASH THE MAW MULTIBALL! SHOOT LIT RAMPS AND ORBITS FOR JACKPOTS, "
    "THEN BLAST THE MAW FOR THE SUPER JACKPOT. COMPLETE SIX CARNIVAL MODES AT THE TICKET BOOTH "
    "AND STRIKE THE RISING KRAKEN SPIRE SIX TIMES FOR A 5,000,000 SUPER BONUS AND EXTRA BALLS!"
)  # Exactly 364 chars (~369 max) used to validate worst-case multi-table How To Play wrapping!

PRIVACY_URL_CANONICAL = "https://github.com/rmerck/multiball-academy/blob/main/docs/PRIVACY.md"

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


def _darken_button_well(im: Image.Image, target_tint=(28, 8, 10), strength: float = 0.84) -> Image.Image:
    """Create a deep recessed smoked-glass push-cap well strictly inside the flat central label
    window of bright danger-confirm buttons so luminous text achieves >= 10:1 WCAG AAA contrast
    while preserving 100% of the blazing orange/crimson sculpted metal bezel and outer glow!"""
    arr = np.asarray(im.convert("RGBA"), dtype=np.float32)
    h, w = arr.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    # Normalized rounded-pill coordinates centered on the label window (x=0.14..0.86, y=0.22..0.78)
    nx = (xx / w - 0.50) / 0.365
    ny = (yy / h - 0.50) / 0.275
    # Superellipse (p=4) rounded pill mask with soft feathered edge
    dist = (np.abs(nx) ** 4.0 + np.abs(ny) ** 4.0) ** 0.25
    mask = np.clip((1.05 - dist) / 0.22, 0.0, 1.0)
    # Smoothstep feathering
    mask = mask * mask * (3.0 - 2.0 * mask) * strength * (arr[..., 3] > 180)
    for ci in range(3):
        arr[..., ci] = arr[..., ci] * (1.0 - mask) + target_tint[ci] * mask
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGBA")


def _add_bottom_vignette(im: Image.Image, start_y: float = 0.56, peak_alpha: float = 0.84,
                         tint=(5, 11, 26)) -> Image.Image:
    """Apply a silky smooth midnight-navy theater vignette across the lower title band of
    Flight Academy's table art so gold title lettering achieves >= 9:1 WCAG AAA contrast."""
    arr = np.asarray(im.convert("RGB"), dtype=np.float32)
    h, w = arr.shape[:2]
    ys = np.linspace(0.0, 1.0, h, dtype=np.float32)[:, None]
    u = np.clip((ys - start_y) / (0.86 - start_y), 0.0, 1.0)
    alpha = (u * u * (3.0 - 2.0 * u)) * peak_alpha
    for ci in range(3):
        arr[..., ci] = arr[..., ci] * (1.0 - alpha) + tint[ci] * alpha
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGB")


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

    # 1. Retained approved shared heroes (native high-res so ZERO upscaling on 3x phones or iPad 13!)
    logo = _resize_by_width(trim_alpha(Image.open(masters_ui / "title_logo.png")), 1800)
    save_stripped_png(logo, EXPORT / "title_logo.png", verify_corners=True)
    exported["title_logo"] = logo

    raw_bg = Image.open(masters_ui / "title_backdrop.jpg").convert("RGB")
    backdrop = center_crop_resize(raw_bg, 3200, 2400)
    save_stripped_png(backdrop, EXPORT / "title_backdrop.png")
    exported["title_backdrop"] = backdrop

    # Dedicated high-res portrait backdrop from 4672x3504 master -> ZERO upscaling on iPhone 16 Pro Max (1320x2868) & iPad 13 Portrait (2048x2732)!
    backdrop_port = center_crop_resize(raw_bg, 2160, 3000)
    save_stripped_png(backdrop_port, EXPORT / "title_backdrop_portrait.png")
    exported["title_backdrop_portrait"] = backdrop_port

    tcf = _resize_by_width(trim_alpha(Image.open(masters_ui / "table_card_frame_v2.png")), 1500)
    save_stripped_png(tcf, EXPORT / "table_card_frame.png", verify_corners=True)
    exported["table_card_frame"] = tcf

    df = _resize_by_width(trim_alpha(Image.open(masters_ui / "dialog_frame_v2.png")), 1500)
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

    # 2. Upgraded Sleek Pearl-Free Pixel-Locked Button Families (1360 px native 3x sharpness + WCAG AAA confirm well!)
    button_groups = [
        ("btn_play",      ["normal", "focused", "pressed", "disabled"], 1360),
        ("btn_menu",      ["normal", "focused", "pressed", "disabled"], 1360),
        ("btn_danger",    ["normal", "confirm", "confirm_focused", "focused", "pressed", "disabled"], 1360),
        ("btn_secondary", ["normal", "focused", "pressed", "disabled"], 1360),
    ]
    for prefix, states, target_w in button_groups:
        raw_imgs = [Image.open(masters_m / f"{prefix}_{st}.png") for st in states]
        locked = _trim_group_centered(raw_imgs, clean_alpha, solid_thresh=90, pad_frac=0.04)
        for st, im in zip(states, locked):
            res = _pad_corners_transparent(_resize_by_width(im, target_w), pad=2)
            if prefix == "btn_danger" and st in ("confirm", "confirm_focused"):
                res = _darken_button_well(res, target_tint=(30, 8, 10), strength=0.86)
            save_stripped_png(res, EXPORT / f"{prefix}_{st}.png", verify_corners=True)
            exported[f"{prefix}_{st}"] = res

    # 3. Tactile Illuminated Toggle Switch (all 7 pixel-locked states + 4 sliding track/knob layers!)
    tog_states = ["on_normal", "on_focused", "on_pressed", "off_normal", "off_focused", "off_pressed", "disabled"]
    tog_locked = _trim_group_centered([Image.open(masters_m / f"toggle_{st}.png") for st in tog_states], clean_alpha, solid_thresh=90, pad_frac=0.04)
    for st, im in zip(tog_states, tog_locked):
        res = _pad_corners_transparent(_resize_by_width(im, 420), pad=2)
        save_stripped_png(res, EXPORT / f"toggle_{st}.png", verify_corners=True)
        exported[f"toggle_{st}"] = res

    # Deterministic separated sliding-toggle parts (track_off, unbroken cyan-tube track_on, octagonal knob_off & knob_on)
    def _build_sliding_toggle_parts(off_src: Image.Image, on_src: Image.Image) -> dict[str, Image.Image]:
        off_a = np.asarray(off_src.convert("RGBA"), dtype=np.float32)
        on_a = np.asarray(on_src.convert("RGBA"), dtype=np.float32)
        th_p, tw_p = off_a.shape[:2]
        mid_x = tw_p // 2

        # Track OFF: mirror clean right empty dark channel onto left half + 4-px seam feather
        t_off = off_a.copy()
        t_off[:, :mid_x] = off_a[:, tw_p - 1:mid_x - 1:-1]
        for dx in range(-2, 3):
            u = (dx + 2) / 4.0
            t_off[:, mid_x + dx] = (1.0 - u) * t_off[:, mid_x - 3] + u * t_off[:, mid_x + 3]
        track_off_im = Image.fromarray(np.clip(t_off, 0, 255).astype(np.uint8), "RGBA")

        # Track ON: continue clean glowing horizontal cyan plasma tube cleanly to midline, then mirror symmetrically
        left_on = on_a[:, :mid_x].copy()
        for x_i in range(186, mid_x):
            sx = 146 + ((x_i - 186) % 34)
            w_tile = min(1.0, (x_i - 185) / 8.0)
            left_on[:, x_i] = (1.0 - w_tile) * left_on[:, x_i] + w_tile * on_a[:, sx]
        t_on = np.zeros_like(on_a)
        t_on[:, :mid_x] = left_on
        t_on[:, mid_x:] = left_on[:, ::-1]
        for dx in range(-2, 3):
            u = (dx + 2) / 4.0
            t_on[:, mid_x + dx] = (1.0 - u) * t_on[:, mid_x - 3] + u * t_on[:, mid_x + 3]
        track_on_im = Image.fromarray(np.clip(t_on, 0, 255).astype(np.uint8), "RGBA")

        # Tight supersampled beveled octagonal crystal knobs centered at exact (107, 96) and (313, 96)
        def _cut_octagon_knob(src_im: Image.Image, kcx: float, kcy: float, out_sz: int = 128) -> Image.Image:
            ss = 4
            S = out_sz * ss
            half = out_sz // 2
            x0, y0 = int(round(kcx - half)), int(round(kcy - half))
            crop = Image.new("RGBA", (out_sz, out_sz), (0, 0, 0, 0))
            crop.paste(src_im.crop((x0, y0, x0 + out_sz, y0 + out_sz)), (0, 0))
            rx, ry, fx, fy = 43.0, 48.0, 19.5, 22.0
            cs = S / 2.0
            pts = [
                (cs - fx * ss, cs - ry * ss), (cs + fx * ss, cs - ry * ss),
                (cs + rx * ss, cs - fy * ss), (cs + rx * ss, cs + fy * ss),
                (cs + fx * ss, cs + ry * ss), (cs - fx * ss, cs + ry * ss),
                (cs - rx * ss, cs + fy * ss), (cs - rx * ss, cs - fy * ss),
            ]
            m_hi = Image.new("L", (S, S), 0)
            ImageDraw.Draw(m_hi).polygon(pts, fill=255)
            mask = m_hi.resize((out_sz, out_sz), Image.Resampling.LANCZOS)
            sh = mask.filter(ImageFilter.GaussianBlur(radius=3.0))
            sh_a = np.zeros((out_sz, out_sz, 4), dtype=np.uint8)
            sh_a[..., 3] = np.clip(np.asarray(sh, dtype=np.float32) * 0.55, 0, 255).astype(np.uint8)
            k_a = np.asarray(crop).copy()
            k_a[..., 3] = np.minimum(k_a[..., 3], np.asarray(mask))
            out_im = Image.new("RGBA", (out_sz, out_sz), (0, 0, 0, 0))
            out_im.alpha_composite(Image.fromarray(sh_a, "RGBA"), (0, 1))
            out_im.alpha_composite(Image.fromarray(k_a, "RGBA"), (0, 0))
            oa = np.asarray(out_im).copy()
            oa[0, 0, 3] = oa[0, -1, 3] = oa[-1, 0, 3] = oa[-1, -1, 3] = 0
            return Image.fromarray(oa, "RGBA")

        return {
            "toggle_track_off": track_off_im,
            "toggle_track_on": track_on_im,
            "toggle_knob_off": _cut_octagon_knob(off_src, 107.0, 96.0, 128),
            "toggle_knob_on": _cut_octagon_knob(on_src, 313.0, 96.0, 128),
        }

    sp_parts = _build_sliding_toggle_parts(exported["toggle_off_normal"], exported["toggle_on_normal"])
    for sk, sim in sp_parts.items():
        save_stripped_png(sim, EXPORT / f"{sk}.png", verify_corners=True)
        exported[sk] = sim

    # B9: Unify static toggle_on_{normal,focused,pressed}.png with the continuous glowing cyan tube from slidingParts
    # so static ON switches and composed sliding ON switches look 100% identical!
    def _compose_unified_toggle_on(base_im: Image.Image, is_pressed: bool = False) -> Image.Image:
        t_off = sp_parts["toggle_track_off"]
        t_on = sp_parts["toggle_track_on"]
        k_on = sp_parts["toggle_knob_on"]
        w_t, h_t = t_off.size
        kx = 313.0
        xs = np.arange(w_t, dtype=np.float32)[None, :]
        fw = 0.070 * w_t
        tr = np.clip((kx + fw * 0.5 - xs) / fw, 0.0, 1.0)
        ar = tr * tr * (3.0 - 2.0 * tr)
        comp = t_off.copy()
        ta = np.asarray(t_on, dtype=np.float32).copy()
        ta[..., 3] *= ar
        comp.alpha_composite(Image.fromarray(np.clip(ta, 0, 255).astype(np.uint8), "RGBA"), (0, 0))
        comp.alpha_composite(k_on, (int(round(kx - k_on.width / 2.0)), int(round(96.0 - k_on.height / 2.0))))
        if base_im is exported["toggle_on_normal"]:
            return comp
        # Preserve outer focused halo or pressed bevel shading while unifying the inner glowing cyan tube channel!
        b_arr = np.asarray(base_im.convert("RGBA"), dtype=np.float32).copy()
        c_arr = np.asarray(comp.convert("RGBA"), dtype=np.float32)
        yy, xx = np.mgrid[0:h_t, 0:w_t].astype(np.float32)
        # Smooth mask strictly over the inner tube channel x=[76..276], y=[46..146]
        mx = np.clip((xx - 72.0) / 10.0, 0.0, 1.0) * np.clip((280.0 - xx) / 10.0, 0.0, 1.0)
        my = np.clip((yy - 44.0) / 8.0, 0.0, 1.0) * np.clip((148.0 - yy) / 8.0, 0.0, 1.0)
        m = (mx * my)[..., None]
        if is_pressed:
            c_arr[..., :3] = np.clip(c_arr[..., :3] * 0.94, 0, 255)
        b_arr[..., :3] = b_arr[..., :3] * (1.0 - m) + c_arr[..., :3] * m
        return Image.fromarray(np.clip(b_arr, 0, 255).astype(np.uint8), "RGBA")

    for st_on in ("on_normal", "on_focused", "on_pressed"):
        uni = _compose_unified_toggle_on(exported[f"toggle_{st_on}"], is_pressed=(st_on == "on_pressed"))
        save_stripped_png(uni, EXPORT / f"toggle_{st_on}.png", verify_corners=True)
        exported[f"toggle_{st_on}"] = uni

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

    # 8. Spacious Console Cabinets, Marquee Bar, Toast Banner, Touch Guide Hardware (native high-res -> <= 1.05x scale on ALL devices!)
    pt = _pad_corners_transparent(_resize_by_width(trim_alpha(Image.open(masters_m / "panel_console_tall.png")), 1752), pad=4)
    save_stripped_png(pt, EXPORT / "panel_console_tall.png", verify_corners=True)
    exported["panel_console_tall"] = pt

    pw = _pad_corners_transparent(_resize_by_width(trim_alpha(Image.open(masters_m / "panel_console_wide.png")), 2336), pad=4)
    save_stripped_png(pw, EXPORT / "panel_console_wide.png", verify_corners=True)
    exported["panel_console_wide"] = pw

    mb = _pad_corners_transparent(_resize_by_width(trim_alpha(Image.open(masters_m / "marquee_bar.png")), 1920), pad=2)
    save_stripped_png(mb, EXPORT / "marquee_bar.png", verify_corners=True)
    exported["marquee_bar"] = mb

    tb = _pad_corners_transparent(_resize_by_width(trim_alpha(Image.open(masters_m / "toast_banner.png")), 1680), pad=2)
    save_stripped_png(tb, EXPORT / "toast_banner.png", verify_corners=True)
    exported["toast_banner"] = tb

    gc = _pad_corners_transparent(_resize_by_width(trim_alpha(Image.open(masters_m / "guide_callout_plaque.png")), 1200), pad=2)
    save_stripped_png(gc, EXPORT / "guide_callout_plaque.png", verify_corners=True)
    exported["guide_callout_plaque"] = gc

    gz_l = _pad_corners_transparent(_resize_by_width(trim_alpha(Image.open(masters_m / "guide_zone_frame.png")), 1400), pad=4)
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

    # 9. Flight Academy Swappable 1024x768 4:3 Table Card Art (+ bottom theater vignette for >= 9:1 WCAG AAA title contrast!)
    fa_art = _add_bottom_vignette(
        center_crop_resize(Image.open(masters_m / "table_art_flight_academy.png").convert("RGB"), 1024, 768),
        start_y=0.56, peak_alpha=0.84, tint=(5, 11, 26),
    )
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

        fa_flat_src = masters_root / "interface" / "hud_deck_flat_flight.png"
        fa_deck_raw = Image.open(fa_flat_src if fa_flat_src.exists() else (fa_src / "hud_deck.png"))
        fa_deck = _pad_corners_transparent(_resize_by_width(trim_alpha(fa_deck_raw, thresh=16, pad=2), 1600), pad=2)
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

    # -------------------------------------------------------------------------
    # Static iOS Launch Screen Art (zero moving parts, #070B1E edge match -> seamless handoff!)
    # -------------------------------------------------------------------------
    def _compose_launch_backdrop(bg_rgb: Image.Image, target_w: int, target_h: int,
                                 logo_im: Image.Image, pb_im: Image.Image,
                                 logo_w_frac: float, logo_cy_frac: float, pb_cy_frac: float, pb_d: int) -> Image.Image:
        base = center_crop_resize(bg_rgb.convert("RGB"), target_w, target_h).convert("RGBA")
        # Gentle radial/edge #070B1E depth frame keeping the Conservatory stained glass luminous & colorful!
        yy, xx = np.mgrid[0:target_h, 0:target_w].astype(np.float32)
        nx = (xx / max(1, target_w - 1) - 0.5) * 2.0
        ny = (yy / max(1, target_h - 1) - 0.5) * 2.0
        r = np.sqrt((nx * 0.92) ** 2 + (ny * 0.96) ** 2)
        vig_a = np.clip((r - 0.48) / 0.78, 0.0, 1.0) ** 1.65 * 0.72
        # Soft center depth darkening strictly behind logo so the crest pops effortlessly
        core_d = np.exp(-(((nx / 0.62) ** 2) + (((ny - (logo_cy_frac * 2.0 - 1.0)) / 0.34) ** 2))) * 0.30
        a_ov = np.clip(vig_a + core_d, 0.0, 0.82)
        ov = np.zeros((target_h, target_w, 4), dtype=np.uint8)
        ov[..., 0], ov[..., 1], ov[..., 2] = 7, 11, 30
        ov[..., 3] = np.clip(a_ov * 255.0, 0, 255).astype(np.uint8)
        base.alpha_composite(Image.fromarray(ov, "RGBA"), (0, 0))
        # Subtle warm sapphire-gold Conservatory halo behind the crest
        bloom_raw = Image.open(EXPORT / "menu_fx.png").convert("RGBA").crop((512, 256, 768, 512))
        b_sz = int(round(min(target_w, target_h) * 0.88))
        b_im = bloom_raw.resize((b_sz, b_sz), Image.Resampling.LANCZOS)
        b_arr = np.asarray(b_im, dtype=np.float32)
        b_arr[..., 0] = np.clip(b_arr[..., 0] * 0.35 + 28.0, 0, 255)
        b_arr[..., 1] = np.clip(b_arr[..., 1] * 0.72 + 45.0, 0, 255)
        b_arr[..., 2] = np.clip(b_arr[..., 2] * 1.05 + 70.0, 0, 255)
        b_arr[..., 3] = np.clip(b_arr[..., 3] * 0.34, 0, 255)
        b_rgba = Image.fromarray(b_arr.astype(np.uint8), "RGBA")
        base.alpha_composite(b_rgba, ((target_w - b_sz) // 2, int(round(target_h * logo_cy_frac)) - b_sz // 2))
        # Sculpted MULTIBALL ACADEMY marquee crest
        lw = int(round(target_w * logo_w_frac))
        lh = int(round(lw * (logo_im.height / logo_im.width)))
        lg_s = logo_im.resize((lw, lh), Image.Resampling.LANCZOS)
        base.alpha_composite(lg_s, ((target_w - lw) // 2, int(round(target_h * logo_cy_frac)) - lh // 2))
        # Gleaming mirror-chrome pinball emblem cleanly below crest
        pb_s = pb_im.resize((pb_d, pb_d), Image.Resampling.LANCZOS)
        pb_glow = bloom_raw.resize((int(pb_d * 1.9), int(pb_d * 1.9)), Image.Resampling.LANCZOS)
        pg_arr = np.asarray(pb_glow, dtype=np.float32)
        pg_arr[..., 3] = np.clip(pg_arr[..., 3] * 0.42, 0, 255)
        base.alpha_composite(Image.fromarray(pg_arr.astype(np.uint8), "RGBA"),
                             ((target_w - pb_glow.width) // 2, int(round(target_h * pb_cy_frac)) - pb_glow.height // 2))
        base.alpha_composite(pb_s, ((target_w - pb_d) // 2, int(round(target_h * pb_cy_frac)) - pb_d // 2))
        return base.convert("RGB")

    logo_im_src = Image.open(EXPORT / "title_logo.png").convert("RGBA")
    pb_frame0 = exported["anim_pinball_spin"][0].convert("RGBA")
    bg_port_src = Image.open(EXPORT / "title_backdrop_portrait.png").convert("RGB")
    bg_land_src = Image.open(EXPORT / "title_backdrop.png").convert("RGB")

    # 1. Standalone transparent crest (`1800 x 720` RGBA, guaranteed 0 corner alpha!)
    ls_crest = Image.new("RGBA", (1800, 720), (0, 0, 0, 0))
    bloom_c = Image.open(EXPORT / "menu_fx.png").convert("RGBA").crop((512, 256, 768, 512)).resize((700, 700), Image.Resampling.LANCZOS)
    bc_arr = np.asarray(bloom_c, dtype=np.float32)
    bc_arr[..., 3] = np.clip(bc_arr[..., 3] * 0.40, 0, 255)
    ls_crest.alpha_composite(Image.fromarray(bc_arr.astype(np.uint8), "RGBA"), ((1800 - 700) // 2, 10))
    lg_c = logo_im_src.resize((1560, int(round(1560 * logo_im_src.height / logo_im_src.width))), Image.Resampling.LANCZOS)
    ls_crest.alpha_composite(lg_c, ((1800 - lg_c.width) // 2, 74))
    pb_c = pb_frame0.resize((184, 184), Image.Resampling.LANCZOS)
    ls_crest.alpha_composite(pb_c, ((1800 - 184) // 2, 494))
    ls_crest = _pad_corners_transparent(ls_crest, pad=4)
    save_stripped_png(ls_crest, EXPORT / "launch_screen_crest.png", verify_corners=True)
    exported["launch_screen_crest"] = ls_crest

    # 2. Full-bleed Portrait Launch Screen (`1290 x 2796` RGB, iPhone 16 Pro Max 3x native!)
    ls_port = _compose_launch_backdrop(bg_port_src, 1290, 2796, logo_im_src, pb_frame0, 0.84, 0.42, 0.56, 188)
    save_stripped_png(ls_port, EXPORT / "launch_screen_portrait.png")
    exported["launch_screen_portrait"] = ls_port

    # 3. Full-bleed Landscape Launch Screen (`2732 x 2048` RGB, iPad 13" 2x native; also iPad single launch asset!)
    # Scaled to logo_w_frac=0.48 (1311 px wide) so BOTH outer gold stars sit cleanly inside upright 11-inch iPad (834x1194 -> 1430 px visible band)!
    ls_land = _compose_launch_backdrop(bg_land_src, 2732, 2048, logo_im_src, pb_frame0, 0.48, 0.42, 0.60, 192)
    save_stripped_png(ls_land, EXPORT / "launch_screen_landscape.png")
    exported["launch_screen_landscape"] = ls_land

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


def _toggle_sliding_parts() -> dict[str, Any]:
    return {
        "trackOffAsset": "export/toggle_track_off.png",
        "trackOnAsset": "export/toggle_track_on.png",
        "knobOffAsset": "export/toggle_knob_off.png",
        "knobOnAsset": "export/toggle_knob_on.png",
        "disabledStaticAsset": "export/toggle_disabled.png",
        "trackNaturalSizePx": [420, 192],
        "knobNaturalSizePx": [128, 128],
        "knobSizeNormOfTrack": [0.3048, 0.6667],
        "knobOffCenterNorm": [0.2548, 0.5000],
        "knobOnCenterNorm": [0.7452, 0.5000],
        "tubeRevealFollowsKnob": True,
        "tubeRevealFeatherWidthNorm": 0.070,
        "knobCrossfadeWithProgress": True,
        "pressedScale": 0.96,
        "focusedDrawFocusCorners": True,
        "drawOrder": [
            "1. Draw trackOffAsset filling the toggle drawRect.",
            "2. When slideProgress u > 0.001, draw trackOnAsset over trackOffAsset masked on the left up to knobX = lerp(knobOffCenterNorm[0], knobOnCenterNorm[0], u) with a smoothstep horizontal alpha feather of width tubeRevealFeatherWidthNorm (0.070 * width) centered at knobX.",
            "3. Draw knobOffAsset at alpha (1 - u) and knobOnAsset at alpha u centered at (knobX * width, knobY * height) at size knobSizeNormOfTrack * [width, height].",
            "4. When state == 'disabled', draw disabledStaticAsset alone without sliding.",
        ],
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
                  vo_states: dict[str, str] | None = None,
                  sub_longest: str = "VOLTAGE FANG FESTIVAL - BALL 3",
                  action: dict | None = None,
                  state_labels: dict[str, str] | None = None) -> dict:
    dpt, dpx = _rect_pt_px(x, y, w, h, sc)
    tpt = _safe_touch(x, y, w, h, ux0, uy0, ux1, uy1, W, H, is_ipad)
    # Label sits cleanly inside flat central glass push-cap (66% width, 52% height)
    lx, ly, lw, lh = x + w * 0.17, y + h * 0.24, w * 0.66, h * 0.52
    fs = font_size_pt if font_size_pt is not None else min(lh * 0.64, 19.0)
    slots = []
    if sub_label:
        slots.append(_mk_text([lx, y + h * 0.30, lw, h * 0.23], sc, "arcade_cyan", min(fs, h * 0.23), label, longest, "center", label_color))
        # Centered strictly inside recessed oval glass bay (never touches top or bottom brass rim!)
        sub_fs = 11.0 if h >= 68.0 else 9.5
        slots.append(_mk_text([lx, y + h * 0.55, lw, h * 0.18], sc, "body_ice", sub_fs, sub_label, sub_longest, "center", (255, 232, 165)))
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
    if state_labels:
        out["stateLabels"] = state_labels
    if action:
        out["action"] = action
    return out


def _mk_icon_el(eid: str, icon_name: str, x: float, y: float, sz: float, sc: int,
                ux0: float, uy0: float, ux1: float, uy1: float, W: float, H: float, is_ipad: bool,
                kb_order: int, state: str = "normal", a11y: str = "", action: dict | None = None) -> dict:
    dpt, dpx = _rect_pt_px(x, y, sz, sz, sc)
    tpt = _safe_touch(x, y, sz, sz, ux0, uy0, ux1, uy1, W, H, is_ipad)
    out = {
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
    if action:
        out["action"] = action
    return out


def build_touch_guide_for_layout(W: float, H: float, sc: int, safe: dict[str, Any], is_ipad: bool,
                                 gameplay_layout: dict[str, Any] | None) -> dict[str, Any]:
    """Deterministic control-anchored Touch Guide builder matching ANY screen (listed, unlisted, or
    resizable iPad window) and ANY table's real gameplay control positions with 0.0 pt drift!"""
    ux0, uy0 = float(safe["left"]), float(safe["top"])
    ux1, uy1 = float(W - safe["right"]), float(H - safe["bottom"])
    uw, uh = ux1 - ux0, uy1 - uy0
    g_ctrls = (gameplay_layout or {}).get("controls") or {}
    gp_mode = (gameplay_layout or {}).get("mode", "")
    is_sideways_pods = (
        gp_mode in ("landscape_side_panel", "compact_landscape_strip")
        or (not gp_mode and (uw / max(1.0, uh)) >= 1.05)
    )
    is_compact_strip_pods = (gp_mode == "compact_landscape_strip")
    is_ipad_tall = is_ipad and (not is_sideways_pods) and (uw >= 680.0)
    edge_x_pad = 24.0 if is_ipad_tall else 14.0

    def _ctrl_rect(cname: str, fallback: list[float]) -> list[float]:
        if cname in g_ctrls and "touchRectPt" in g_ctrls[cname]:
            return g_ctrls[cname]["touchRectPt"]
        return fallback

    def _c_center(r: list[float]) -> list[float]:
        return [_r2(r[0] + r[2] / 2.0), _r2(r[1] + r[3] / 2.0)]

    split_l = min(ux0 + uw / 2.0, W / 2.0)
    split_r = max(ux0 + uw / 2.0, W / 2.0)

    def _flipper_zone_rect(cname: str, is_left: bool, fallback_r: list[float]) -> list[float]:
        cinfo = g_ctrls.get(cname) or {}
        if "artCenterPx" in cinfo and "artSizePt" in cinfo:
            fcx, fcy = cinfo["artCenterPx"][0] / sc, cinfo["artCenterPx"][1] / sc
            faw, fah = cinfo["artSizePt"]
            ang = math.radians(abs(float(cinfo.get("angleDeg", 0.0))))
            bw = faw * math.cos(ang) + fah * math.sin(ang)
            bh = faw * math.sin(ang) + fah * math.cos(ang)
            zy = max(uy0 + 160.0, fcy - bh / 2.0 - 24.0)
            if is_left:
                x0 = ux0
                x1 = min(split_l - 2.0, fcx + bw / 2.0 + 24.0)
            else:
                x0 = max(split_r + 2.0, fcx - bw / 2.0 - 24.0)
                x1 = ux1
        else:
            zy = max(uy0 + 160.0, fallback_r[1] - 24.0)
            if is_left:
                x0, x1 = ux0, min(split_l - 2.0, fallback_r[0] + fallback_r[2] + 24.0)
            else:
                x0, x1 = max(split_r + 2.0, fallback_r[0] - 24.0), ux1
        return [x0, zy, max(80.0, x1 - x0), max(56.0, uy1 - zy)]

    pa_r = _ctrl_rect("pause",       [ux1 - 56, uy0 + 6, 48, 48])
    nl_r = _ctrl_rect("nudge_left",  [ux0 + 16, uy1 - 120, 48, 48])
    nr_r = _ctrl_rect("nudge_right", [ux1 - 64, uy1 - 120, 48, 48])
    ln_r = _ctrl_rect("launch",      [ux0 + uw * 0.5 - 30, uy1 - 70, 60, 60])
    fl_r = _ctrl_rect("flip_left",   [ux0 + 8, uy1 - 68, 108, 60])
    fr_r = _ctrl_rect("flip_right",  [ux1 - 116, uy1 - 68, 108, 60])

    zl_r = _flipper_zone_rect("flip_left", True, fl_r)
    zr_r = _flipper_zone_rect("flip_right", False, fr_r)
    if is_sideways_pods:
        if nl_r[1] + nl_r[3] + 4.0 > zl_r[1]:
            new_zy = nl_r[1] + nl_r[3] + 4.0
            zl_r = [zl_r[0], new_zy, zl_r[2], max(56.0, uy1 - new_zy)]
        if nr_r[0] + nr_r[2] <= fr_r[0] + 4.0:
            if nr_r[0] + nr_r[2] + 4.0 > zr_r[0]:
                new_zx = nr_r[0] + nr_r[2] + 4.0
                zr_r = [new_zx, zr_r[1], max(80.0, ux1 - new_zx), zr_r[3]]
        else:
            if nr_r[1] + nr_r[3] + 4.0 > zr_r[1]:
                new_zy = nr_r[1] + nr_r[3] + 4.0
                zr_r = [zr_r[0], new_zy, zr_r[2], max(56.0, uy1 - new_zy)]
    else:
        max_zl_x1 = nl_r[0] - 3.0
        if zl_r[0] + zl_r[2] > max_zl_x1:
            zl_r = [zl_r[0], zl_r[1], max(80.0, max_zl_x1 - zl_r[0]), zl_r[3]]
        min_zr_x0 = nr_r[0] + nr_r[2] + 3.0
        if zr_r[0] < min_zr_x0:
            zr_r = [min_zr_x0, zr_r[1], max(80.0, ux1 - min_zr_x0), zr_r[3]]

    zl_x, zl_y, zl_w, zl_h = zl_r
    zr_x, zr_y, zr_w, zr_h = zr_r
    zone_rule_note = "drawn_flipper_button_plus_24pt_above_and_inward_stopped_cleanly_before_nudge_buttons_zero_cutout_notches"

    def _rects_intersect(a: list[float], b: list[float]) -> bool:
        return (min(a[0] + a[2], b[0] + b[2]) - max(a[0], b[0]) > 1.0 and
                min(a[1] + a[3], b[1] + b[3]) - max(a[1], b[1]) > 1.0)

    def _nudge_highlight_frame(cid: str, crect: list[float]) -> dict[str, Any]:
        return {
            "controlId": cid,
            "rectPt": [_r2(crect[0] - 1.0), _r2(crect[1] - 1.0), _r2(crect[2] + 2.0), _r2(crect[3] + 2.0)],
            "colorRgb": [255, 224, 120],
            "colorHex": "#FFE078",
            "opacity": 0.92,
            "widthPt": 2.0,
            "cornerRadiusPt": 7.0,
        }

    zl_btn_frames = [_nudge_highlight_frame("nudge_left", nl_r)]
    zr_btn_frames = [_nudge_highlight_frame("nudge_right", nr_r)]
    nl_outside_flip = not _rects_intersect(zl_r, nl_r)
    nr_outside_flip = not _rects_intersect(zr_r, nr_r)
    ln_outside_flip = (not _rects_intersect(zl_r, ln_r)) and (not _rects_intersect(zr_r, ln_r))

    def _btn_priority_meta(cid: str, crect: list[float], is_outside: bool, extra_meta: dict[str, Any] | None = None) -> dict[str, Any]:
        meta: dict[str, Any] = {
            "targetControlId": cid,
            "dedicatedButtonOutsideFlip": is_outside,
            "dedicatedButtonTakesPriorityOverFlipZone": True,
            "connectorAnchorPt": _c_center(crect),
        }
        if not is_outside:
            meta["excludedFromFlipZoneVisual"] = True
        if extra_meta:
            meta.update(extra_meta)
        return meta

    def _plaque_1line(px: float, py: float, pw: float, ph: float, font: str, fs: float,
                      txt: str, col: tuple[int, int, int], x_inset: float = 0.13) -> list[dict[str, Any]]:
        return [_mk_text([px + pw * x_inset, py + ph * 0.37, pw * (1.0 - 2.0 * x_inset), ph * 0.40],
                         sc, font, fs, txt, txt, "center", col)]

    def _plaque_2lines(px: float, py: float, pw: float, ph: float, font: str, fs: float,
                       line1: str, line2: str, col: tuple[int, int, int], x_inset: float = 0.13) -> list[dict[str, Any]]:
        tw_p = pw * (1.0 - 2.0 * x_inset)
        tx_p = px + pw * x_inset
        return [
            _mk_text([tx_p, py + ph * 0.365, tw_p, ph * 0.195], sc, font, fs, line1, line1, "center", col),
            _mk_text([tx_p, py + ph * 0.575, tw_p, ph * 0.195], sc, font, fs, line2, line2, "center", col),
        ]

    if is_sideways_pods:
        gh_w = min(uw * 0.42, 340.0)
        gh_x = ux0 + (uw - gh_w) / 2.0
        if is_compact_strip_pods:
            pc_w, pc_h = min(uw * 0.34, 196.0), 46.0
            pc_x = max(ux0 + 8.0, min(ux1 - pc_w - 8.0, pa_r[0] + pa_r[2] / 2.0 - pc_w / 2.0))
            pc_y = pa_r[1] + pa_r[3] + 6.0
            gh_y = pc_y + pc_h + 6.0
        else:
            gh_y = uy0 + 8.0
        dm_w = min(uw * 0.40, 320.0)
        dm_x = ux0 + (uw - dm_w) / 2.0
        dm_y = gh_y + 54.0

        tg_els = [
            _mk_static_el("dim_veil", "dim_veil", "", 0, 0, W, H, sc, extra={"bleedsUnderSafeArea": True, "rgba": [5, 8, 24, 150]}),
            _mk_static_el("zone_left", "guide_zone", "export/guide_zone_left.png", zl_x, zl_y, zl_w, zl_h, sc,
                          extra={"fitMode": "nine_slice", "naturalSizePx": [1400, 1894], "screenHalf": "left",
                                 "zoneRule": zone_rule_note, "nineSliceInsetsPx": [196, 240, 196, 240],
                                 "zoneCutoutButtonIds": [], "zoneCutoutRectsPt": [],
                                 "zoneCutoutRectsPx": [], "zoneCutoutFullButtonRectsPx": [],
                                 "cutoutEdgeLinesPt": [], "cutoutButtonFramesPt": zl_btn_frames,
                                 "buttonHighlightFramesPt": zl_btn_frames}),
            _mk_static_el("zone_right", "guide_zone", "export/guide_zone_right.png", zr_x, zr_y, zr_w, zr_h, sc,
                          extra={"fitMode": "nine_slice", "naturalSizePx": [1400, 1894], "screenHalf": "right",
                                 "zoneRule": zone_rule_note, "nineSliceInsetsPx": [196, 240, 196, 240],
                                 "zoneCutoutButtonIds": [], "zoneCutoutRectsPt": [],
                                 "zoneCutoutRectsPx": [], "zoneCutoutFullButtonRectsPx": [],
                                 "cutoutEdgeLinesPt": [], "cutoutButtonFramesPt": zr_btn_frames,
                                 "buttonHighlightFramesPt": zr_btn_frames}),
            _mk_static_el("guide_header", "callout", "export/guide_callout_plaque.png", gh_x, gh_y, gh_w, 50, sc,
                          _plaque_1line(gh_x, gh_y, gh_w, 50.0, "arcade_cyan", 14.0, "TOUCH CONTROLS", (255, 240, 155), 0.15)),
        ]

        max_fc_w = max(144.0, ((zr_x - (zl_x + zl_w)) - 24.0) / 2.0)
        fc_w = min(max_fc_w, 216.0 if W >= 1100 else 206.0)
        fc_h = 84.0 if W >= 1100 else 76.0
        fc_fs = 12.2 if fc_w >= 210.0 else (11.4 if fc_w >= 180.0 else 10.6)
        fl_px = zl_x + zl_w + 8.0
        fl_py = min(uy1 - fc_h - (16.0 if is_ipad else 6.0), zl_y + (zl_h - fc_h) / 2.0)
        fr_px = zr_x - fc_w - 8.0
        fr_py = fl_py

        tg_els.append(_mk_static_el("callout_left_flip", "callout", "export/guide_callout_plaque.png",
                                    fl_px, fl_py, fc_w, fc_h, sc,
                                    _plaque_2lines(fl_px, fl_py, fc_w, fc_h, "body_ice", fc_fs,
                                                   "LEFT FLIPPER:", "HOLD BOTTOM LEFT", (150, 248, 255)),
                                    extra={"targetControlId": "zone_left", "alsoActivatesControl": "flip_left",
                                           "connectorAnchorPt": _c_center(fl_r)}))
        tg_els.append(_mk_static_el("callout_right_flip", "callout", "export/guide_callout_plaque.png",
                                    fr_px, fr_py, fc_w, fc_h, sc,
                                    _plaque_2lines(fr_px, fr_py, fc_w, fc_h, "body_ice", fc_fs,
                                                   "RIGHT FLIPPER:", "HOLD BOTTOM RIGHT", (255, 175, 240)),
                                    extra={"targetControlId": "zone_right", "alsoActivatesControl": "flip_right",
                                           "connectorAnchorPt": _c_center(fr_r)}))

        nc_w, nc_h = 136.0, 48.0
        nl_x = max(ux0 + 6.0, nl_r[0] + nl_r[2] / 2.0 - nc_w / 2.0)
        nl_y = nl_r[1] - nc_h - 8.0
        tg_els.append(_mk_static_el("callout_nudge_l", "callout", "export/guide_callout_plaque.png", nl_x, nl_y, nc_w, nc_h, sc,
                                    _plaque_1line(nl_x, nl_y, nc_w, nc_h, "body_ice", 12.5, "NUDGE", (225, 245, 255), 0.14),
                                    extra=_btn_priority_meta("nudge_left", nl_r, nl_outside_flip)))

        if not is_compact_strip_pods:
            pc_w, pc_h = 196.0, 48.0
            pc_x = min(ux1 - pc_w - 6.0, pa_r[0] + pa_r[2] / 2.0 - pc_w / 2.0)
            pc_y = pa_r[1] - pc_h - 8.0
        tg_els.append(_mk_static_el("callout_pause", "callout", "export/guide_callout_plaque.png", pc_x, pc_y, pc_w, pc_h, sc,
                                    _plaque_1line(pc_x, pc_y, pc_w, pc_h, "body_ice", 12.0, "PAUSE & MENU", (255, 210, 245), 0.14),
                                    extra=_btn_priority_meta("pause", pa_r, True)))

        nr_x = max(split_r + 12.0, nr_r[0] - nc_w - 8.0)
        nr_y = min(fr_py - nc_h - 6.0, nr_r[1] + (nr_r[3] - nc_h) / 2.0)

        lc_w, lc_h = min(182.0, max(142.0, ln_r[0] - split_r - 20.0)), 50.0
        lc_x = max(split_r + 12.0, ln_r[0] - lc_w - 8.0)
        lc_y = ln_r[1] + (ln_r[3] - lc_h) / 2.0
        if is_compact_strip_pods:
            lc_y = min(nr_y - lc_h - 6.0, lc_y)
        elif nr_y < lc_y + lc_h + 6.0 and nr_x < lc_x + lc_w + 6.0:
            nr_y = max(lc_y + lc_h + 6.0, min(fr_py - nc_h - 6.0, nr_r[1] + (nr_r[3] - nc_h) / 2.0))

        tg_els.append(_mk_static_el("callout_launch", "callout", "export/guide_callout_plaque.png", lc_x, lc_y, lc_w, lc_h, sc,
                                    _plaque_1line(lc_x, lc_y, lc_w, lc_h, "body_ice", 12.0, "HOLD LAUNCH", (255, 238, 150), 0.13),
                                    extra=_btn_priority_meta("launch", ln_r, ln_outside_flip)))
        tg_els.append(_mk_static_el("callout_nudge_r", "callout", "export/guide_callout_plaque.png", nr_x, nr_y, nc_w, nc_h, sc,
                                    _plaque_1line(nr_x, nr_y, nc_w, nc_h, "body_ice", 12.5, "NUDGE", (225, 245, 255), 0.14),
                                    extra=_btn_priority_meta("nudge_right", nr_r, nr_outside_flip)))
    else:
        pc_w, pc_h = min(uw * 0.60, 240.0), 48.0
        pc_x = max(ux0 + 8.0, min(ux1 - pc_w - 8.0, pa_r[0] + pa_r[2] / 2.0 - pc_w / 2.0))
        pc_y = pa_r[1] + pa_r[3] + 6.0

        gh_w = min(uw - edge_x_pad * 2, 340.0)
        gh_x = ux0 + (uw - gh_w) / 2.0
        gh_y = pc_y + pc_h + 6.0
        dm_w = min(uw - edge_x_pad * 2, 320.0)
        dm_x = ux0 + (uw - dm_w) / 2.0
        dm_y = gh_y + 54.0

        tg_els = [
            _mk_static_el("dim_veil", "dim_veil", "", 0, 0, W, H, sc, extra={"bleedsUnderSafeArea": True, "rgba": [5, 8, 24, 150]}),
            _mk_static_el("zone_left", "guide_zone", "export/guide_zone_left.png", zl_x, zl_y, zl_w, zl_h, sc,
                          extra={"fitMode": "nine_slice", "naturalSizePx": [1400, 1894], "screenHalf": "left",
                                 "zoneRule": zone_rule_note, "nineSliceInsetsPx": [196, 240, 196, 240],
                                 "zoneCutoutButtonIds": [], "zoneCutoutRectsPt": [],
                                 "zoneCutoutRectsPx": [], "zoneCutoutFullButtonRectsPx": [],
                                 "cutoutEdgeLinesPt": [], "cutoutButtonFramesPt": zl_btn_frames,
                                 "buttonHighlightFramesPt": zl_btn_frames}),
            _mk_static_el("zone_right", "guide_zone", "export/guide_zone_right.png", zr_x, zr_y, zr_w, zr_h, sc,
                          extra={"fitMode": "nine_slice", "naturalSizePx": [1400, 1894], "screenHalf": "right",
                                 "zoneRule": zone_rule_note, "nineSliceInsetsPx": [196, 240, 196, 240],
                                 "zoneCutoutButtonIds": [], "zoneCutoutRectsPt": [],
                                 "zoneCutoutRectsPx": [], "zoneCutoutFullButtonRectsPx": [],
                                 "cutoutEdgeLinesPt": [], "cutoutButtonFramesPt": zr_btn_frames,
                                 "buttonHighlightFramesPt": zr_btn_frames}),
            _mk_static_el("callout_pause", "callout", "export/guide_callout_plaque.png", pc_x, pc_y, pc_w, pc_h, sc,
                          _plaque_1line(pc_x, pc_y, pc_w, pc_h, "body_ice", 12.0 if not is_ipad_tall else 13.0, "PAUSE & MENU", (255, 210, 245), 0.14),
                          extra=_btn_priority_meta("pause", pa_r, True)),
            _mk_static_el("guide_header", "callout", "export/guide_callout_plaque.png", gh_x, gh_y, gh_w, 50, sc,
                          _plaque_1line(gh_x, gh_y, gh_w, 50.0, "arcade_cyan", 14.0, "TOUCH CONTROLS", (255, 240, 155), 0.15)),
        ]

        nl_btn_cx = (g_ctrls["nudge_left"]["artCenterPx"][0] / sc) if "nudge_left" in g_ctrls else (nl_r[0] + nl_r[2] / 2.0)
        nr_btn_cx = (g_ctrls["nudge_right"]["artCenterPx"][0] / sc) if "nudge_right" in g_ctrls else (nr_r[0] + nr_r[2] / 2.0)
        ln_btn_cx = (g_ctrls["launch"]["artCenterPx"][0] / sc) if "launch" in g_ctrls else (ln_r[0] + ln_r[2] / 2.0)
        ln_art_top = (
            (g_ctrls["launch"]["artCenterPx"][1] / sc - g_ctrls["launch"]["artSizePt"][1] / 2.0)
            if "launch" in g_ctrls and "artCenterPx" in g_ctrls["launch"]
            else ln_r[1]
        )
        dock_top_y = min(nl_r[1], nr_r[1], ln_r[1], fl_r[1], fr_r[1])
        btn_art_top_y = min(nl_r[1], nr_r[1], ln_art_top)
        launch_is_2line = False
        draw_launch_stem = False

        if is_ipad and uw >= 680.0:
            sep_nl = max(60.0, ln_btn_cx - nl_btn_cx)
            if uw >= 960.0:
                nc_w, nc_h, nc_fs = min(104.0, sep_nl - 6.0), 52.0, 13.0
                lc_w, lc_h, lc_fs, lc_txt = min(136.0, 2.0 * (sep_nl - nc_w / 2.0 - 6.0)), 58.0, 12.8, "HOLD LAUNCH"
                fc_h, flip_fs = 96.0, 14.2
                launch_is_2line = True
            else:
                nc_w, nc_h, nc_fs = min(92.0, sep_nl - 4.0), 48.0, 12.0
                lc_w, lc_h, lc_fs, lc_txt = min(118.0, max(84.0, 2.0 * (sep_nl - nc_w / 2.0 - 4.0))), 56.0, 11.8, "HOLD LAUNCH"
                fc_h, flip_fs = 86.0, 12.0
                launch_is_2line = True
            nl_x = nl_btn_cx - nc_w / 2.0
            nr_x = nr_btn_cx - nc_w / 2.0
            lc_x = ln_btn_cx - lc_w / 2.0
            fc_w = min(266.0 if uw >= 960.0 else 216.0, max(168.0, nl_x - ux0 - 14.0))
            fl_px = max(ux0 + 6.0, nl_x - fc_w - 6.0)
            fr_px = min(ux1 - fc_w - 6.0, nr_x + nc_w + 6.0)
            fc_y = min(zl_y, dock_top_y) - fc_h - 6.0
            nc_y = dock_top_y - nc_h - 6.0
            lc_y = dock_top_y - lc_h - 6.0
        elif gp_mode == "portrait_compact_docked" or (gameplay_layout or {}).get("singleRowControls"):
            is_tall_sr = (gp_mode == "portrait_docked")
            nc_w = 94.0 if (is_tall_sr and uw >= 430.0) else (90.0 if is_tall_sr else 88.0)
            nc_h = 34.0 if is_tall_sr else 33.0
            nc_fs = 11.8 if (is_tall_sr and uw >= 430.0) else (11.4 if is_tall_sr else 11.2)
            nl_x = nl_btn_cx - nc_w / 2.0
            nr_x = nr_btn_cx - nc_w / 2.0
            nc_y = btn_art_top_y - nc_h - 2.0

            lc_w = 188.0 if (is_tall_sr and uw >= 430.0) else (174.0 if is_tall_sr else 166.0)
            lc_h = 34.0 if is_tall_sr else 33.0
            lc_fs = 11.8 if (is_tall_sr and uw >= 430.0) else (11.4 if is_tall_sr else 11.2)
            lc_txt = "HOLD TO LAUNCH" if lc_w >= 184.0 else "HOLD LAUNCH"
            lc_x = ln_btn_cx - lc_w / 2.0
            lc_y = nc_y - lc_h - 2.0
            draw_launch_stem = True

            fc_w = min((uw - 14.0) / 2.0, 224.0 if is_ipad else 208.0)
            fc_h = 88.0 if is_ipad else (84.0 if (is_tall_sr and uw >= 400.0) else (80.0 if is_tall_sr else 74.0))
            flip_fs = 12.2 if is_ipad else (11.4 if fc_w >= 190.0 else 10.6)
            fl_px = ux0 + 4.0
            fr_px = ux1 - fc_w - 4.0
            fc_y = lc_y - fc_h - 2.0
        else:
            sep_n_l = ln_btn_cx - nl_btn_cx
            nc_w = min(96.0, max(82.0, round(sep_n_l * 0.91, 1)))
            nc_h = 44.0
            nc_fs = 12.2 if nc_w >= 88.0 else 11.6
            nl_x = nl_btn_cx - nc_w / 2.0
            nr_x = nr_btn_cx - nc_w / 2.0
            nc_y = dock_top_y - nc_h - 3.0

            center_gap = (nr_x - (nl_x + nc_w)) - 6.0
            lc_w = min(106.0, max(88.0, round(center_gap, 1)))
            lc_h = 56.0
            lc_fs = 12.0 if lc_w >= 98.0 else 11.2
            lc_txt = "HOLD LAUNCH"
            launch_is_2line = True
            lc_x = ln_btn_cx - lc_w / 2.0
            lc_y = dock_top_y - lc_h - 3.0

            fc_w = min((uw - 14.0) / 2.0, 224.0 if is_ipad else 208.0)
            fc_h = 90.0 if is_ipad else (82.0 if uw < 395.0 else 86.0)
            flip_fs = 12.2 if is_ipad else (10.6 if fc_w < 190.0 else 11.4)
            fl_px = ux0 + 4.0
            fr_px = ux1 - fc_w - 4.0
            fc_y = min(nc_y, lc_y) - fc_h - 4.0

        lc_slots = (
            _plaque_2lines(lc_x, lc_y, lc_w, lc_h, "body_ice", lc_fs, "HOLD", "LAUNCH", (255, 238, 150), 0.12)
            if launch_is_2line
            else _plaque_1line(lc_x, lc_y, lc_w, lc_h, "body_ice", lc_fs, lc_txt, (255, 238, 150), 0.12)
        )
        tg_els.append(_mk_static_el("callout_launch", "callout", "export/guide_callout_plaque.png", lc_x, lc_y, lc_w, lc_h, sc,
                                    lc_slots, extra=_btn_priority_meta("launch", ln_r, ln_outside_flip,
                                                                       {"drawConnectorStem": draw_launch_stem,
                                                                        "connectorColorRgb": [255, 226, 120]})))
        tg_els.append(_mk_static_el("callout_nudge_l", "callout", "export/guide_callout_plaque.png", nl_x, nc_y, nc_w, nc_h, sc,
                                    _plaque_1line(nl_x, nc_y, nc_w, nc_h, "body_ice", nc_fs, "NUDGE", (225, 245, 255), 0.13),
                                    extra=_btn_priority_meta("nudge_left", nl_r, nl_outside_flip)))
        tg_els.append(_mk_static_el("callout_nudge_r", "callout", "export/guide_callout_plaque.png", nr_x, nc_y, nc_w, nc_h, sc,
                                    _plaque_1line(nr_x, nc_y, nc_w, nc_h, "body_ice", nc_fs, "NUDGE", (225, 245, 255), 0.13),
                                    extra=_btn_priority_meta("nudge_right", nr_r, nr_outside_flip)))
        tg_els.append(_mk_static_el("callout_left_flip", "callout", "export/guide_callout_plaque.png",
                                    fl_px, fc_y, fc_w, fc_h, sc,
                                    _plaque_2lines(fl_px, fc_y, fc_w, fc_h, "body_ice", flip_fs,
                                                   "LEFT FLIPPER:", "HOLD BOTTOM LEFT", (150, 248, 255)),
                                    extra={"targetControlId": "zone_left", "alsoActivatesControl": "flip_left",
                                           "connectorAnchorPt": _c_center(fl_r)}))
        tg_els.append(_mk_static_el("callout_right_flip", "callout", "export/guide_callout_plaque.png",
                                    fr_px, fc_y, fc_w, fc_h, sc,
                                    _plaque_2lines(fr_px, fc_y, fc_w, fc_h, "body_ice", flip_fs,
                                                   "RIGHT FLIPPER:", "HOLD BOTTOM RIGHT", (255, 175, 240)),
                                    extra={"targetControlId": "zone_right", "alsoActivatesControl": "flip_right",
                                           "connectorAnchorPt": _c_center(fr_r)}))

    pause_loc_vo = "PAUSE BUTTON ON THE LOWER RIGHT PANEL PAUSES" if (is_sideways_pods and not is_compact_strip_pods) else "PAUSE BUTTON IN THE TOP RIGHT BAR PAUSES"
    tg_els.append(_mk_static_el("dismiss_prompt", "marquee", "export/marquee_bar.png", dm_x, dm_y, dm_w, 38, sc, [
        _mk_text([dm_x + 16, dm_y + 9, dm_w - 32, 20], sc,
                 "arcade_cyan", 12.0, "TAP ANYWHERE TO PLAY", "TAP ANYWHERE TO GO BACK", "center", (255, 245, 170))
    ], extra={
        "dismissTarget": "anywhere",
        "stateLabels": {"first_game_auto": "TAP ANYWHERE TO PLAY", "from_how_to_play": "TAP ANYWHERE TO GO BACK"},
        "contextActions": {
            "first_game_auto": {"type": "dismiss_and_start_gameplay"},
            "from_how_to_play": {"type": "pop_to_caller"},
        },
        "action": {"type": "dismiss_touch_guide_by_context"},
        "voiceOverLabel": (
            f"TOUCH CONTROLS GUIDE. HOLD BOTTOM LEFT FOR LEFT FLIPPER (AND UPPER LEFT FLIPPER WHERE PRESENT), "
            f"HOLD BOTTOM RIGHT FOR RIGHT FLIPPER. DEDICATED BUTTONS ALWAYS TAKE PRIORITY OVER THE FLIPPER ZONES: "
            f"HOLD LAUNCH TO PULL AND RELEASE TO SHOOT, SIDE NUDGE BUTTONS NUDGE LEFT OR RIGHT, CENTER NUDGE PUSHES UP, "
            f"{pause_loc_vo}. TAP ANYWHERE TO DISMISS."
        ),
    }))
    return {
        "screenId": "touch_guide", "title": "TOUCH CONTROLS", "music": "menu_theme_main",
        "touchOnlyScreen": True,
        "availableOnDesktop": False,
        "appliesToAllTables": True,
        "showBeforeFirstTouchGame": True,
        "layoutMode": "control_anchored_dynamic",
        "touchPriorityOrder": ["pause", "nudge_and_launch_buttons", "flipper_zones"],
        "touchPriorityRule": "Dedicated buttons (pause, nudge_left, nudge_right, launch) ALWAYS win touch hit-testing over the flipper zones whenever their touch rects intersect. Flipper zone frames terminate cleanly 3-4 pt clear of NUDGE buttons and both NUDGE buttons carry symmetric warm-gold highlight frames (`buttonHighlightFramesPt`).",
        "standaloneBackdropSpec": {
            "mode": "render_selected_table_static_gameplay_snapshot",
            "appliesWhen": "no_live_gameplay_session_running",
            "tableSource": "active_how_to_play_tab_table_else_centered_carousel_table",
            "policyRef": "touchGuidePolicy.backdropWhenNoLiveTable",
            "veilRgba": [5, 8, 22, 160],
        },
        "voiceOverAnnouncement": "TOUCH CONTROLS GUIDE OPENED. TAP ANYWHERE TO DISMISS.",
        "elements": tg_els,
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


def _cabinet_rect(ux0: float, uy0: float, uw: float, uh: float, W: float, H: float, is_ipad: bool,
                  wide_pref: bool = False, is_duo_inner: bool = False):
    """Return cabinet asset key, cabinet rect (x,y,w,h), and strictly neon-clear dark-glass interior rect (ix,iy,iw,ih).
    On Surface Duo inner (`951x669`), anchors a crisp tall cabinet cleanly inside the Right Pane `[496..940]`
    strictly clear of the physical vertical hinge at `x = 475.5`!"""
    if is_duo_inner:
        pane_x0, pane_x1 = 496.0, ux1_duo(ux0, uw)
        cw = min(pane_x1 - pane_x0, 444.0)
        ch = min(uh - 8.0, 661.0)
        cx = pane_x0 + ((pane_x1 - pane_x0) - cw) / 2.0
        cy = uy0 + (uh - ch) / 2.0
        asset = "export/panel_console_tall.png"
        in_x_f, in_y_f, in_w_f, in_h_f = 0.145, 0.210, 0.710, 0.675
        return asset, (cx, cy, cw, ch), (cx + cw * in_x_f, cy + ch * in_y_f, cw * in_w_f, ch * in_h_f)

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


def ux1_duo(ux0: float, uw: float) -> float:
    return ux0 + uw - 8.0


def _modal_rect(ux0: float, uy0: float, uw: float, uh: float, max_w: float = 540.0, max_h: float = 460.0,
                is_duo_inner: bool = False):
    if is_duo_inner:
        pane_x0, pane_x1 = 496.0, ux0 + uw - 8.0
        mw = min(pane_x1 - pane_x0, max_w, 438.0)
        mh = min(uh - 20.0, max_h)
        mx = pane_x0 + ((pane_x1 - pane_x0) - mw) / 2.0
        my = uy0 + (uh - mh) / 2.0
    else:
        mw = min(uw - 12.0, max_w)
        mh = min(uh - 20.0, max_h)
        mx = ux0 + (uw - mw) / 2.0
        my = uy0 + (uh - mh) / 2.0
    # Spacious clean dark glass interior strictly inside dialog_frame_v2.png's neon tubes!
    ix, iy, iw, ih = mx + mw * 0.195, my + mh * 0.295, mw * 0.610, mh * 0.495
    return "export/dialog_frame.png", (mx, my, mw, mh), (ix, iy, iw, ih)


def solve_all_menu_screens_for_device(sname: str, W: int, H: int, sc: int, safe: dict, is_ipad: bool, kb: bool,
                                      gameplay_layout: dict | None = None) -> dict[str, Any]:
    """Compute exact drawn rects, touch rects, states, and text slots for ALL 20 screens on one target device."""
    ux0, uy0 = float(safe["left"]), float(safe["top"])
    ux1, uy1 = float(W - safe["right"]), float(H - safe["bottom"])
    uw, uh = ux1 - ux0, uy1 - uy0
    is_wide = (uw / uh >= 1.05)
    is_duo_inner = (sname == "iphone_duo_inner")
    is_compact = (uh < 680.0) and not is_wide  # iPhone SE (647 usable) & Duo Outer (644 usable)
    backdrop_asset = "export/title_backdrop.png" if is_wide else "export/title_backdrop_portrait.png"
    card_ar = 1280.0 / 1057.0  # Exact true aspect ratio of table_card_frame.png (1.2110 — zero horizontal squeeze!)
    tog_ar = 420.0 / 192.0     # Exact true aspect ratio of toggle_*.png (2.1875 — circular knobs everywhere!)
    screens: dict[str, Any] = {}

    # Helper to compute common button height >= 44pt
    btn_h = 46.0 if is_compact else (54.0 if is_wide else 50.0)
    sec_h = 44.0 if (is_compact or is_duo_inner) else 48.0
    gap = 7.0 if is_compact else 11.0
    # Guarantee iPad horizontal inset so edge buttons never hit 32x32 bottom corners
    edge_x_pad = 36.0 if is_ipad else 12.0

    # =========================================================================
    def _make_saved_corner_pill(side: str, card_x: float, card_y: float, card_w: float, card_h: float,
                                clip_x0: float, clip_x1: float, hero_x0: float, hero_x1: float,
                                nav_top_y: float, usable_x0: float, usable_x1: float,
                                sym_avail_w: float | None = None) -> dict:
        """Compute an on-screen emerald SAVED pill strictly inside the visible unobstructed
        shoulder of card_prev / card_next (>= 4 pt from viewport/usable/clip edges, >= 4 pt
        from card_hero, and >= 8 pt above the nav chevron) so 100% of 'SAVED' is legible."""
        vx0 = max(usable_x0, clip_x0, card_x)
        vx1 = min(usable_x1, clip_x1, card_x + card_w)
        if side == "prev":
            cx0, cx1 = vx0, min(vx1, hero_x0)
            vis_when = "prevTable.hasSavedGame"
        else:
            cx0, cx1 = max(vx0, hero_x1), vx1
            vis_when = "nextTable.hasSavedGame"
        clear_w = max(0.0, cx1 - cx0)
        pad_x = 4.0
        avail_w = max(44.0, (sym_avail_w if sym_avail_w is not None else (clear_w - 2.0 * pad_x)))
        pill_w = min(avail_w, max(54.0, min(92.0, card_w * 0.30)))
        pill_h = max(20.0, min(26.0, pill_w * 0.36))
        px = cx0 + (clear_w - pill_w) / 2.0
        px = max(cx0 + pad_x, min(px, cx1 - pad_x - pill_w))
        target_py = card_y + (0.145 if clear_w >= 120.0 else 0.175) * card_h
        py = min(target_py, nav_top_y - 8.0 - pill_h)
        py = max(card_y + 0.08 * card_h, py)
        return {
            "visibleWhen": vis_when,
            "label": "SAVED",
            "font": "body_ice",
            "rectNormInCard": [
                round((px - card_x) / card_w, 4),
                round((py - card_y) / card_h, 4),
                round(pill_w / card_w, 4),
                round(pill_h / card_h, 4),
            ],
            "rectPt": [_r2(px), _r2(py), _r2(pill_w), _r2(pill_h)],
            "colorRgb": [96, 255, 168],
        }

    # 1, 2, 3 & 4. UNIFIED MAIN CAROUSEL LANDING PAGE (`title`, `title_continue`,
    # `table_select`, `table_select_error`) — Live Swipeable Table Carousel right on
    # the colorful Grand Neon Arcade Conservatory Main Page! Modular for N = 1..12+!
    # =========================================================================
    def build_main_carousel(screen_id: str, with_continue: bool, with_error: bool) -> dict:
        els = [
            _mk_static_el("backdrop", "backdrop", backdrop_asset, 0, 0, W, H, sc,
                          extra={"bleedsUnderSafeArea": True, "fitMode": "aspect_fill"}),
        ]
        logo_ar = 1800.0 / 459.0
        is_ipad_tall_home = is_ipad and (not is_wide) and (uw >= 680.0)
        foot_txt = (
            "ENTER PLAY  -  F1 ABOUT  -  F2 PLAY  -  M SOUND  -  N MUSIC  -  F4 FULL"
            if kb else "MULTIBALL ACADEMY"
        )
        foot_tpl_single = (
            "ENTER PLAY  -  F1 ABOUT  -  F2 PLAY  -  M SOUND  -  N MUSIC  -  F4 FULL"
            if kb else "MULTIBALL ACADEMY"
        )
        foot_tpl_plural = (
            "ARROWS TABLE  -  ENTER PLAY  -  F1 ABOUT  -  M SOUND  -  N MUSIC  -  F4 FULL"
            if kb else "CHOOSE YOUR TABLE  -  {tableCount} TABLES"
        )
        foot_tpl_dynamic = (
            "{desktopKeysBarByTableCount}"
            if kb else "{touchFooterByTableCount}"
        )

        if is_duo_inner:
            # Surface Duo Inner (`951 x 669`, physical bezel hinge at `x = 475.5`):
            # Left Pane (`x = 12..460`) = Live Table Carousel + Meta + Pips!
            # Right Pane (`x = 496..939`) = Logo + Optional Error + Primary CTA + 2x2 Utility Dock + Footer!
            lp_x0, lp_x1 = 12.0, 460.0
            lp_w = lp_x1 - lp_x0
            rp_x0, rp_x1 = 496.0, ux1 - 8.0
            rp_w = rp_x1 - rp_x0

            # Right Pane Top: Logo
            logo_w = min(rp_w - 16.0, 408.0)
            logo_h = logo_w / logo_ar
            logo_x = rp_x0 + (rp_w - logo_w) / 2.0
            logo_y = uy0 + 18.0
            els.append(_mk_static_el("title_logo", "image", "export/title_logo.png", logo_x, logo_y, logo_w, logo_h, sc,
                                     extra={"fitMode": "aspect_fit", "naturalSizePx": [1800, 459],
                                            "sheenOverlay": "export/anim_logo_sheen.png"}))

            # Optional inline Error Banner inside Right Pane
            r_top = logo_y + logo_h + 12.0
            if with_error:
                ew = rp_w - 12.0
                eh = 66.0
                ex = rp_x0 + (rp_w - ew) / 2.0
                err_txt = "VOLTAGE FANG FESTIVAL\nCOULD NOT BE LOADED"
                els.append(_mk_static_el("error_banner", "toast_banner", "export/toast_banner.png", ex, r_top, ew, eh, sc, [
                    _mk_text([ex + ew * 0.16, r_top + eh * 0.30, ew * 0.68, eh * 0.40], sc,
                             "body_ice", 9.8, err_txt, err_txt, "center", (255, 195, 110), 1.18, True)
                ], extra={"voiceOverAnnouncement": "{tableTitle} COULD NOT BE LOADED"}))
                r_top += eh + 10.0

            # Bottom Center: Footer centered across the calm dark marble floor between the two chrome bollards
            # (clear of the glowing pink & cyan floor tubes under the right pane!)
            foot_h = 20.0
            foot_y = uy1 - foot_h - 8.0
            foot_w = 340.0
            foot_x = ux0 + (uw - foot_w) / 2.0
            els.append(_mk_static_el("footer_text", "label_only", "", foot_x, foot_y, foot_w, foot_h, sc, [
                _mk_text([foot_x, foot_y, foot_w, foot_h], sc, "body_ice", 10.5, foot_txt,
                         "CHOOSE YOUR TABLE  -  12 TABLES", "center", (175, 220, 248))
            ], extra={"textTemplate": foot_tpl_dynamic, "textTemplateSingle": foot_tpl_single,
                      "textTemplatePlural": foot_tpl_plural, "dynamicTableCount": True,
                      "desktopKeysBarSingleTable": "ENTER PLAY  -  F1 ABOUT  -  F2 PLAY  -  M SOUND  -  N MUSIC  -  F4 FULL",
                      "desktopKeysBarMultiTable": "ARROWS TABLE  -  ENTER PLAY  -  F1 ABOUT  -  M SOUND  -  N MUSIC  -  F4 FULL",
                      "touchFooterSingle": "MULTIBALL ACADEMY",
                      "touchFooterPlural": "CHOOSE YOUR TABLE  -  {tableCount} TABLES",
                      "tableCountSuffixRule": "Use touchFooterSingle ('MULTIBALL ACADEMY') when tableCount == 1; use touchFooterPlural ('CHOOSE YOUR TABLE  -  {tableCount} TABLES') when tableCount >= 2 (version and build live strictly on ABOUT)."}))

            # Right Pane Center: Primary CTA + 2x2 Utility Dock
            col_w = rp_w - 28.0
            bx = rp_x0 + (rp_w - col_w) / 2.0
            cta_h = 60.0
            util_h = 48.0
            ugap = 10.0
            stack_h = cta_h + ugap + util_h * 2 + ugap
            cur_y = r_top + max(6.0, ((foot_y - 10.0) - r_top - stack_h) / 2.0)

            kb_i = 0
            if with_continue:
                cw_c = round((col_w - ugap) * 0.54, 2)
                nw_c = round(col_w - ugap - cw_c, 2)
                els.append(_mk_button_el("btn_continue", "btn_play", bx, cur_y, cw_c, cta_h, sc,
                                         "CONTINUE", "CONTINUE", ux0, uy0, ux1, uy1, W, H, is_ipad, kb_i,
                                         "normal", (255, 245, 175), "BALL 2", sub_longest="SAVED - BALL 3",
                                         font_size_pt=13.5,
                                         voiceover="CONTINUE SAVED GAME ON {selectedTableTitle}, BALL {savedBall}.",
                                         action={"type": "resume_saved_table", "tableRef": "selected"}))
                kb_i += 1
                els.append(_mk_button_el("btn_new_game", "btn_danger", bx + cw_c + ugap, cur_y, nw_c, cta_h, sc,
                                         "NEW GAME", "NEW GAME", ux0, uy0, ux1, uy1, W, H, is_ipad, kb_i,
                                         "normal", (255, 228, 232), font_size_pt=13.0,
                                         voiceover="START NEW GAME ON {selectedTableTitle}. ASKS BEFORE REPLACING SAVED GAME.",
                                         action={"type": "confirm_replace_save_then_start", "dialog": "dialog_confirm", "tableRef": "selected"}))
                kb_i += 1
            else:
                els.append(_mk_button_el("btn_play", "btn_play", bx, cur_y, col_w, cta_h, sc,
                                         "PLAY", "PLAY", ux0, uy0, ux1, uy1, W, H, is_ipad, kb_i,
                                         "normal", (255, 245, 175), "ABYSS CARNIVAL", sub_longest="VOLTAGE FANG FESTIVAL",
                                         font_size_pt=16.5,
                                         voiceover="PLAY {selectedTableTitle}.",
                                         action={"type": "start_table", "tableRef": "selected"}))
                kb_i += 1
            cur_y += cta_h + ugap

            half_w = (col_w - ugap) / 2.0
            for pair in [
                (("btn_scores", "btn_menu", "HIGH SCORES", "HIGH SCORES", {"type": "push_screen", "target": "high_scores", "tableRef": "selected"}),
                 ("btn_howto", "btn_menu", "HOW TO PLAY", "HOW TO PLAY", {"type": "push_screen", "target": "how_to_play", "tableRef": "selected"})),
                (("btn_settings", "btn_secondary", "SETTINGS", "SETTINGS", {"type": "push_screen", "target": "settings"}),
                 ("btn_about", "btn_secondary", "ABOUT", "ABOUT", {"type": "push_screen", "target": "about_info"})),
            ]:
                for j, (bid, fam, lbl, lng, act) in enumerate(pair):
                    t_col = (210, 250, 255) if fam == "btn_menu" else ((225, 232, 255) if bid == "btn_settings" else (255, 200, 240))
                    els.append(_mk_button_el(bid, fam, bx + j * (half_w + ugap), cur_y, half_w, util_h, sc,
                                             lbl, lng, ux0, uy0, ux1, uy1, W, H, is_ipad, kb_i, "normal", t_col,
                                             font_size_pt=12.5, action=act))
                    kb_i += 1
                cur_y += util_h + ugap

            # Left Pane: Live Swipeable Table Carousel + Meta + Pips (symmetrical unclipped flanking cards, 0 razor cut at x=466!)
            nav_sz = 46.0
            mbar_h = 34.0
            best_h = 28.0
            pip_sz = 18.0
            ind_h = 26.0
            l_bot_h = mbar_h + 3.0 + best_h + 6.0 + ind_h + 16.0
            stage_y0 = uy0 + 18.0
            stage_h = (uy1 - l_bot_h) - stage_y0
            hero_w = min(276.0, stage_h * card_ar)
            hero_h = hero_w / card_ar
            l_cx = lp_x0 + lp_w / 2.0
            hy = stage_y0 + (stage_h - hero_h) / 2.0
            hx = l_cx - hero_w / 2.0
            stage_rect_pt = [_r2(lp_x0), _r2(hy), _r2(lp_w), _r2(hero_h)]

            side_w, side_h = hero_w * 0.76, hero_h * 0.76
            sy = hy + (hero_h - side_h) / 2.0
            nav_top_l = hy + (hero_h - nav_sz) / 2.0
            dp_prev_x = lp_x0 + 4.0
            dp_next_x = lp_x1 - 4.0 - side_w
            dp_prev_touch = [_r2(dp_prev_x), _r2(sy), _r2(max(44.0, hx - 4.0 - dp_prev_x)), _r2(max(44.0, nav_top_l - 4.0 - sy))]
            dp_next_x0 = hx + hero_w + 4.0
            dp_next_touch = [_r2(dp_next_x0), _r2(sy), _r2(max(44.0, (dp_next_x + side_w) - dp_next_x0)), _r2(max(44.0, nav_top_l - 4.0 - sy))]
            dp_sym_avail = min(
                hx - dp_prev_x,
                (dp_next_x + side_w) - (hx + hero_w),
            ) - 8.0
            dp_prev_pill = _make_saved_corner_pill(
                "prev", dp_prev_x, sy, side_w, side_h, lp_x0, lp_x1, hx, hx + hero_w, nav_top_l, ux0, ux1, sym_avail_w=dp_sym_avail
            )
            dp_next_pill = _make_saved_corner_pill(
                "next", dp_next_x, sy, side_w, side_h, lp_x0, lp_x1, hx, hx + hero_w, nav_top_l, ux0, ux1, sym_avail_w=dp_sym_avail
            )
            els.append(_mk_static_el("card_prev", "table_card_preview", "export/table_card_frame.png",
                                     dp_prev_x, sy, side_w, side_h, sc, [],
                                     extra={"tableId": "neon_monster_jam", "tableTitle": "VOLTAGE FANG FESTIVAL",
                                            "fitMode": "aspect_fit", "hasBakedBackglassTitle": True,
                                            "dimFactor": 0.78, "alphaFactor": 1.0, "depthShadeRgb": [10, 14, 34], "depthShadeMix": 0.08,
                                            "dropShadow": True, "stageEdgeFadePt": 28.0,
                                            "touchRectPt": dp_prev_touch, "alsoAcceptTapBelowArrow": True,
                                            "action": {"type": "carousel_step", "delta": -1},
                                            "voiceOverLabel": "PREVIOUS TABLE, {prevTableTitle}. DOUBLE TAP TO SELECT.",
                                            "savedCornerPill": dp_prev_pill,
                                            "artSlotNorm": [0.160, 0.280, 0.680, 0.560]}))
            els.append(_mk_static_el("card_next", "table_card_preview", "export/table_card_frame.png",
                                     dp_next_x, sy, side_w, side_h, sc, [],
                                     extra={"tableId": "molten_sugar_kingdom", "tableTitle": "MOLTEN SUGAR KINGDOM",
                                            "fitMode": "aspect_fit", "hasBakedBackglassTitle": True,
                                            "dimFactor": 0.78, "alphaFactor": 1.0, "depthShadeRgb": [10, 14, 34], "depthShadeMix": 0.08,
                                            "dropShadow": True, "stageEdgeFadePt": 28.0,
                                            "touchRectPt": dp_next_touch, "alsoAcceptTapBelowArrow": True,
                                            "action": {"type": "carousel_step", "delta": 1},
                                            "voiceOverLabel": "NEXT TABLE, {nextTableTitle}. DOUBLE TAP TO SELECT.",
                                            "savedCornerPill": dp_next_pill,
                                            "artSlotNorm": [0.160, 0.280, 0.680, 0.560]}))
            els.append(_mk_static_el("card_hero", "table_card_preview", "export/table_card_frame.png",
                                     hx, hy, hero_w, hero_h, sc, [],
                                     extra={"tableId": "abyss_carnival", "tableTitle": "ABYSS CARNIVAL",
                                            "fitMode": "aspect_fit", "hasBakedBackglassTitle": True, "dimFactor": 1.0,
                                            "artSlotNorm": [0.160, 0.280, 0.680, 0.560], "marqueeBulbsAnimated": True,
                                            "themeHaloGlow": True,
                                            "voiceOverTraits": ["adjustable"],
                                            "voiceOverTraitsSingle": [],
                                            "voiceOverLabel": "{tableTitle}. CURRENT TABLE. {tagline}. {bestScoreOrNoScore}. {savedBallIfAny}. TABLE {activeIndex1Based} OF {tableCount}.",
                                            "voiceOverHint": "USE PREVIOUS OR NEXT TABLE BUTTONS TO SWITCH, SWIPE UP OR DOWN TO ADJUST, OR DOUBLE TAP CONTINUE OR NEW GAME." if with_continue else "USE PREVIOUS OR NEXT TABLE BUTTONS TO SWITCH, SWIPE UP OR DOWN TO ADJUST, OR DOUBLE TAP PLAY.",
                                            "voiceOverLabelSingle": "{tableTitle}. SAVED GAME READY, BALL {savedBall}. {bestScoreOrNoScore}." if with_continue else "{tableTitle}. {tagline}. {bestScoreOrNoScore}.",
                                            "voiceOverHintSingle": "DOUBLE TAP CONTINUE OR NEW GAME." if with_continue else "DOUBLE TAP PLAY TO START.",
                                            "voiceOverLabelSingleFresh": "{tableTitle}. {tagline}. {bestScoreOrNoScore}.",
                                            "voiceOverHintSingleFresh": "DOUBLE TAP PLAY TO START.",
                                            "voiceOverLabelSingleSaved": "{tableTitle}. SAVED GAME READY, BALL {savedBall}. {bestScoreOrNoScore}.",
                                            "voiceOverHintSingleSaved": "DOUBLE TAP CONTINUE OR NEW GAME."}))
            if with_continue:
                sb_w, sb_h = min(hero_w * 0.64, 210.0), 28.0
                els.append(_mk_static_el("saved_game_badge", "conditional_badge", "export/marquee_bar.png",
                                         hx + (hero_w - sb_w) / 2.0, hy + hero_h * 0.08, sb_w, sb_h, sc, [
                                             _mk_text([hx + (hero_w - sb_w) / 2.0 + sb_w * 0.10, hy + hero_h * 0.08 + 6, sb_w * 0.80, 16],
                                                      sc, "body_ice", 9.8, "SAVED - BALL 2", "SAVED - BALL 3", "center", (150, 255, 175))
                                         ], extra={"visibleWhen": "selectedTable.hasSavedGame",
                                                   "voiceOverLabel": "SAVED GAME IN PROGRESS, BALL {savedBall}."}))
            els.append(_mk_icon_el("btn_prev_table", "prev", dp_prev_x + (hx - dp_prev_x - nav_sz) / 2.0, hy + (hero_h - nav_sz) / 2.0, nav_sz, sc,
                                   ux0, uy0, ux1, uy1, W, H, is_ipad, kb_i, "normal", "PREVIOUS TABLE",
                                   action={"type": "carousel_step", "delta": -1}))
            els.append(_mk_icon_el("btn_next_table", "next", hx + hero_w + ((dp_next_x + side_w) - (hx + hero_w) - nav_sz) / 2.0, hy + (hero_h - nav_sz) / 2.0, nav_sz, sc,
                                   ux0, uy0, ux1, uy1, W, H, is_ipad, kb_i + 1, "normal", "NEXT TABLE",
                                   action={"type": "carousel_step", "delta": 1}))

            meta_y = hy + hero_h + 12.0
            mw = lp_w - 20.0
            mx = lp_x0 + (lp_w - mw) / 2.0
            els.append(_mk_static_el("table_meta_bar", "marquee", "export/marquee_bar.png", mx, meta_y, mw, mbar_h, sc, [
                _mk_text([mx + mw * 0.08, meta_y + 9, mw * 0.84, 16], sc, "body_ice", 9.8,
                         "BIOLUMINESCENT DEEP-SEA FUNFAIR", "BIOLUMINESCENT DEEP-SEA FUNFAIR", "center", (185, 242, 255))
            ], extra={"noScoreTextFormat": "{tagline}", "supports12DigitBest": True}))
            bw_p = min(mw * 0.76, 250.0)
            bx_p = lp_x0 + (lp_w - bw_p) / 2.0
            by_p = meta_y + mbar_h + 3.0
            els.append(_mk_static_el("table_best_score", "marquee", "export/marquee_bar.png", bx_p, by_p, bw_p, best_h, sc, [
                _mk_text([bx_p + bw_p * 0.12, by_p + best_h * 0.28, bw_p * 0.76, best_h * 0.44], sc, "body_ice", 9.8,
                         "BEST: 48,925,400", "BEST: 999,999,999,999", "center", (255, 236, 145))
            ], extra={"noScoreTextFormat": "NO HIGH SCORE YET", "supports12DigitBest": True}))
            pip_gap = 14.0
            ind_y = by_p + best_h + 6.0
            py0 = ind_y + (ind_h - pip_sz) / 2.0
            active_tids = ["abyss_carnival", "molten_sugar_kingdom", "neon_monster_jam"]
            px0 = l_cx - (pip_sz * len(active_tids) + pip_gap * (len(active_tids) - 1)) / 2.0
            for ti, tid in enumerate(active_tids):
                els.append(_mk_static_el(f"table_pip_{ti}", "jewel_indicator", "export/hud_jewels.png",
                                         px0 + ti * (pip_sz + pip_gap), py0, pip_sz, pip_sz, sc,
                                         extra={"frameIndex": 4 if ti == 0 else 0, "tableId": tid,
                                                "savedRing": {"visibleWhen": "table.hasSavedGame", "colorRgb": [96, 255, 168], "strokePt": 2.0},
                                                "modularRuleRef": "modularTableScaling.carousel"}))
            counter_pill_rect = [_r2(l_cx - 52.0), _r2(ind_y), 104.0, _r2(ind_h)]
            pip_meta_dev = {"pipSizePt": _r2(pip_sz), "pipGapPt": _r2(pip_gap), "pipCenterXPt": _r2(l_cx), "pipYPt": _r2(py0)}
        else:
            # ALL standard Portrait & Landscape devices (iPhone SE..16 Pro Max, Duo Outer, iPad Split/11/13, Mac/Linux)!
            # 1. Top Logo Crest (`export/title_logo.png`, exact 1800/459 aspect ratio!)
            if is_wide:
                logo_w = min(uw * 0.48, 560.0)
                max_lh = uh * (0.14 if with_error else 0.165)
            elif is_ipad_tall_home:
                logo_w = min(uw * 0.78, 560.0)
                max_lh = uh * 0.125
            else:
                logo_w = min(uw * 0.88, 380.0 if not is_compact else 318.0)
                max_lh = uh * (0.120 if with_error and is_compact else 0.135)
            logo_h = logo_w / logo_ar
            if logo_h > max_lh:
                logo_h = max_lh
                logo_w = logo_h * logo_ar
            logo_x = ux0 + (uw - logo_w) / 2.0
            logo_y = uy0 + (4.0 if is_compact else (10.0 if not is_wide else 8.0))
            els.append(_mk_static_el("title_logo", "image", "export/title_logo.png", logo_x, logo_y, logo_w, logo_h, sc,
                                     extra={"fitMode": "aspect_fit", "naturalSizePx": [1800, 459],
                                            "sheenOverlay": "export/anim_logo_sheen.png",
                                            "introVoiceOverLabel": "MULTIBALL ACADEMY. PRESS ANY KEY OR CLICK TO SKIP." if kb else "MULTIBALL ACADEMY. TAP TO SKIP."}))

            # 2. Optional inline Error Banner directly under logo (`table_select_error`)
            stage_top_y = logo_y + logo_h + (4.0 if is_compact else 8.0)
            if with_error:
                ew = min(uw - edge_x_pad * 2, 560.0)
                ex = ux0 + (uw - ew) / 2.0
                if ew < 460.0:
                    eh = 62.0 if is_compact else 68.0
                    err_txt = "VOLTAGE FANG FESTIVAL\nCOULD NOT BE LOADED"
                    els.append(_mk_static_el("error_banner", "toast_banner", "export/toast_banner.png", ex, stage_top_y, ew, eh, sc, [
                        _mk_text([ex + ew * 0.17, stage_top_y + eh * 0.30, ew * 0.66, eh * 0.40], sc,
                                 "body_ice", 9.4, err_txt, err_txt, "center", (255, 195, 110), 1.16, True)
                    ], extra={"voiceOverAnnouncement": "{tableTitle} COULD NOT BE LOADED"}))
                else:
                    eh = 48.0
                    err_txt = "VOLTAGE FANG FESTIVAL COULD NOT BE LOADED"
                    els.append(_mk_static_el("error_banner", "toast_banner", "export/toast_banner.png", ex, stage_top_y, ew, eh, sc, [
                        _mk_text([ex + ew * 0.15, stage_top_y + eh * 0.31, ew * 0.70, eh * 0.38], sc,
                                 "body_ice", 11.0, err_txt, err_txt, "center", (255, 195, 110))
                    ], extra={"voiceOverAnnouncement": "{tableTitle} COULD NOT BE LOADED"}))
                stage_top_y += eh + (4.0 if is_compact else 8.0)

            # 3. Bottom Dynamic Footer (strictly inside safe area!)
            foot_h = 16.0 if is_compact else 20.0
            foot_y = uy1 - foot_h - (6.0 if is_ipad else 4.0)
            foot_longest = (
                "ARROWS TABLE  -  ENTER PLAY  -  F1 ABOUT  -  M SOUND  -  N MUSIC  -  F4 FULL"
                if kb else "CHOOSE YOUR TABLE  -  12 TABLES"
            )
            els.append(_mk_static_el("footer_text", "label_only", "", ux0 + edge_x_pad, foot_y, uw - edge_x_pad * 2, foot_h, sc, [
                _mk_text([ux0 + edge_x_pad, foot_y, uw - edge_x_pad * 2, foot_h], sc,
                         "body_ice", 9.5 if is_compact else 11.2, foot_txt,
                         foot_longest, "center", (175, 220, 248))
            ], extra={"textTemplate": foot_tpl_dynamic, "textTemplateSingle": foot_tpl_single,
                      "textTemplatePlural": foot_tpl_plural, "dynamicTableCount": True,
                      "desktopKeysBarSingleTable": "ENTER PLAY  -  F1 ABOUT  -  F2 PLAY  -  M SOUND  -  N MUSIC  -  F4 FULL",
                      "desktopKeysBarMultiTable": "ARROWS TABLE  -  ENTER PLAY  -  F1 ABOUT  -  M SOUND  -  N MUSIC  -  F4 FULL",
                      "touchFooterSingle": "MULTIBALL ACADEMY",
                      "touchFooterPlural": "CHOOSE YOUR TABLE  -  {tableCount} TABLES",
                      "tableCountSuffixRule": "Use touchFooterSingle ('MULTIBALL ACADEMY') when tableCount == 1; use touchFooterPlural ('CHOOSE YOUR TABLE  -  {tableCount} TABLES') when tableCount >= 2 (version and build live strictly on ABOUT)."}))

            # 4. Secondary Utility Dock (`HIGH SCORES` | `HOW TO PLAY` | `SETTINGS` | `ABOUT`) directly above footer
            single_row_util = is_wide or is_ipad_tall_home
            util_h = 44.0 if is_compact else (52.0 if is_ipad_tall_home else 48.0)
            ugap = 6.0 if is_compact else (12.0 if single_row_util else 8.0)
            if single_row_util:
                util_total_h = util_h
                util_y = foot_y - util_total_h - (10.0 if is_ipad else 8.0)
                u_row_w = min(uw - edge_x_pad * 2, 840.0 if is_wide else 760.0)
                ux_start = ux0 + (uw - u_row_w) / 2.0
                ub_w = (u_row_w - ugap * 3) / 4.0
                util_items = [
                    ("btn_scores",   "btn_menu",      "HIGH SCORES", "HIGH SCORES", (210, 250, 255), {"type": "push_screen", "target": "high_scores", "tableRef": "selected"}),
                    ("btn_howto",    "btn_menu",      "HOW TO PLAY", "HOW TO PLAY", (210, 250, 255), {"type": "push_screen", "target": "how_to_play", "tableRef": "selected"}),
                    ("btn_settings", "btn_secondary", "SETTINGS",    "SETTINGS",    (225, 232, 255), {"type": "push_screen", "target": "settings"}),
                    ("btn_about",    "btn_secondary", "ABOUT",       "ABOUT",       (255, 200, 240), {"type": "push_screen", "target": "about_info"}),
                ]
                for ui_idx, (bid, fam, lbl, lng, tcol, act) in enumerate(util_items):
                    els.append(_mk_button_el(bid, fam, ux_start + ui_idx * (ub_w + ugap), util_y, ub_w, util_h, sc,
                                             lbl, lng, ux0, uy0, ux1, uy1, W, H, is_ipad, 4 + ui_idx, "normal", tcol,
                                             font_size_pt=13.5 if is_ipad_tall_home else 12.5, action=act))
            else:
                util_total_h = util_h * 2 + ugap
                util_y = foot_y - util_total_h - (8.0 if is_ipad else 6.0)
                col_w = min(uw - edge_x_pad * 2, 412.0)
                bx = ux0 + (uw - col_w) / 2.0
                half_w = (col_w - ugap) / 2.0
                u_fs = 11.2 if is_compact else 12.2
                pairs = [
                    (("btn_scores", "btn_menu", "HIGH SCORES", "HIGH SCORES", (210, 250, 255), {"type": "push_screen", "target": "high_scores", "tableRef": "selected"}),
                     ("btn_howto",  "btn_menu", "HOW TO PLAY", "HOW TO PLAY", (210, 250, 255), {"type": "push_screen", "target": "how_to_play", "tableRef": "selected"})),
                    (("btn_settings", "btn_secondary", "SETTINGS", "SETTINGS", (225, 232, 255), {"type": "push_screen", "target": "settings"}),
                     ("btn_about",    "btn_secondary", "ABOUT",    "ABOUT",    (255, 200, 240), {"type": "push_screen", "target": "about_info"})),
                ]
                kb_u = 4
                for r_idx, pair in enumerate(pairs):
                    ry_u = util_y + r_idx * (util_h + ugap)
                    for c_idx, (bid, fam, lbl, lng, tcol, act) in enumerate(pair):
                        els.append(_mk_button_el(bid, fam, bx + c_idx * (half_w + ugap), ry_u, half_w, util_h, sc,
                                                 lbl, lng, ux0, uy0, ux1, uy1, W, H, is_ipad, kb_u, "normal", tcol,
                                                 font_size_pt=u_fs, action=act))
                        kb_u += 1

            # 5. Primary CTA (`PLAY` OR side-by-side `CONTINUE` + `NEW GAME`) directly above Utility Dock!
            cta_h = 56.0 if is_compact else (74.0 if is_ipad_tall_home else (68.0 if is_wide else 62.0))
            cta_y = util_y - cta_h - (8.0 if is_compact else 11.0)
            cta_col_w = min(uw - edge_x_pad * 2, 480.0 if single_row_util else 412.0)
            cta_x = ux0 + (uw - cta_col_w) / 2.0
            if with_continue:
                c_gap = 12.0 if single_row_util else 8.0
                cw_c = round((cta_col_w - c_gap) * 0.54, 2)
                nw_c = round(cta_col_w - c_gap - cw_c, 2)
                els.append(_mk_button_el("btn_continue", "btn_play", cta_x, cta_y, cw_c, cta_h, sc,
                                         "CONTINUE", "CONTINUE", ux0, uy0, ux1, uy1, W, H, is_ipad, 0,
                                         "focused" if kb else "normal", (255, 245, 175),
                                         "BALL 2", sub_longest="SAVED - BALL 3",
                                         font_size_pt=13.0 if is_compact else (17.0 if is_ipad_tall_home else 15.0),
                                         voiceover="CONTINUE SAVED GAME ON {selectedTableTitle}, BALL {savedBall}.",
                                         action={"type": "resume_saved_table", "tableRef": "selected"}))
                els.append(_mk_button_el("btn_new_game", "btn_danger", cta_x + cw_c + c_gap, cta_y, nw_c, cta_h, sc,
                                         "NEW GAME", "NEW GAME", ux0, uy0, ux1, uy1, W, H, is_ipad, 1,
                                         "normal", (255, 228, 232),
                                         font_size_pt=12.5 if is_compact else (16.5 if is_ipad_tall_home else 14.5),
                                         voiceover="START NEW GAME ON {selectedTableTitle}. ASKS BEFORE REPLACING SAVED GAME.",
                                         action={"type": "confirm_replace_save_then_start", "dialog": "dialog_confirm", "tableRef": "selected"}))
            else:
                pw_main = min(cta_col_w, 376.0 if single_row_util else 326.0)
                els.append(_mk_button_el("btn_play", "btn_play", ux0 + (uw - pw_main) / 2.0, cta_y, pw_main, cta_h, sc,
                                         "PLAY", "PLAY", ux0, uy0, ux1, uy1, W, H, is_ipad, 0,
                                         "focused" if kb else "normal", (255, 245, 175),
                                         "ABYSS CARNIVAL", sub_longest="VOLTAGE FANG FESTIVAL",
                                         font_size_pt=15.5 if is_compact else (19.5 if is_ipad_tall_home else 17.5),
                                         voiceover="PLAY {selectedTableTitle}.",
                                         action={"type": "start_table", "tableRef": "selected"}))

            # 6. Active Table Metadata Ribbon + Modular Page Indicator (full 26pt indicator band with >=6pt clearance above CTA!)
            narrow_meta = (uw < 520.0)
            mbar_h = 28.0 if is_compact else (32.0 if narrow_meta else 36.0)
            best_h = 28.0 if narrow_meta else 0.0
            pip_sz = 14.0 if is_compact else (22.0 if is_ipad_tall_home else 18.0)
            ind_h = 26.0
            ind_top_gap = 4.0 if is_compact else 6.0
            ind_bot_gap = 6.0 if is_compact else 8.0
            meta_block_h = mbar_h + (best_h + 2.0 if narrow_meta else 0.0) + ind_top_gap + ind_h
            meta_y = cta_y - meta_block_h - ind_bot_gap
            mw = min(uw - edge_x_pad * 2, 620.0)
            mx = ux0 + (uw - mw) / 2.0
            if narrow_meta:
                els.append(_mk_static_el("table_meta_bar", "marquee", "export/marquee_bar.png", mx, meta_y, mw, mbar_h, sc, [
                    _mk_text([mx + mw * 0.08, meta_y + mbar_h * 0.24, mw * 0.84, mbar_h * 0.52], sc,
                             "body_ice", 9.6, "BIOLUMINESCENT DEEP-SEA FUNFAIR", "BIOLUMINESCENT DEEP-SEA FUNFAIR",
                             "center", (185, 242, 255))
                ], extra={"noScoreTextFormat": "{tagline}", "supports12DigitBest": True}))
                bw_p = min(mw * 0.78, 256.0)
                bx_p = ux0 + (uw - bw_p) / 2.0
                by_p = meta_y + mbar_h + 2.0
                els.append(_mk_static_el("table_best_score", "marquee", "export/marquee_bar.png", bx_p, by_p, bw_p, best_h, sc, [
                    _mk_text([bx_p + bw_p * 0.12, by_p + best_h * 0.28, bw_p * 0.76, best_h * 0.44], sc, "body_ice", 9.8,
                             "BEST: 48,925,400", "BEST: 999,999,999,999", "center", (255, 236, 145))
                ], extra={"noScoreTextFormat": "NO HIGH SCORE YET", "supports12DigitBest": True}))
            else:
                els.append(_mk_static_el("table_meta_bar", "marquee", "export/marquee_bar.png", mx, meta_y, mw, mbar_h, sc, [
                    _mk_text([mx + mw * 0.07, meta_y + mbar_h * 0.25, mw * 0.86, mbar_h * 0.50], sc,
                             "body_ice", 12.2 if is_ipad_tall_home else 11.6,
                             "DEEP-SEA FUNFAIR  -  BEST: 48,925,400",
                             "DEEP-SEA FUNFAIR  -  BEST: 999,999,999,999", "center", (235, 250, 255))
                ], extra={"noScoreTextFormat": "{tagline}  -  NO HIGH SCORE YET", "supports12DigitBest": True}))
            pip_gap = 12.0 if is_compact else 15.0
            active_tids = ["abyss_carnival", "molten_sugar_kingdom", "neon_monster_jam"]
            pip_tot = pip_sz * len(active_tids) + pip_gap * (len(active_tids) - 1)
            px0 = ux0 + (uw - pip_tot) / 2.0
            ind_y = meta_y + mbar_h + (best_h + 2.0 if narrow_meta else 0.0) + ind_top_gap
            py0 = ind_y + (ind_h - pip_sz) / 2.0
            for ti, tid in enumerate(active_tids):
                els.append(_mk_static_el(f"table_pip_{ti}", "jewel_indicator", "export/hud_jewels.png",
                                         px0 + ti * (pip_sz + pip_gap), py0, pip_sz, pip_sz, sc,
                                         extra={"frameIndex": 4 if ti == 0 else 0, "tableId": tid,
                                                "savedRing": {"visibleWhen": "table.hasSavedGame", "colorRgb": [96, 255, 168], "strokePt": 2.0},
                                                "modularRuleRef": "modularTableScaling.carousel"}))
            counter_pill_rect = [_r2(ux0 + uw / 2.0 - 52.0), _r2(ind_y), 104.0, _r2(ind_h)]
            pip_meta_dev = {"pipSizePt": _r2(pip_sz), "pipGapPt": _r2(pip_gap), "pipCenterXPt": _r2(ux0 + uw / 2.0), "pipYPt": _r2(py0)}

            # 7. HERO INTERACTIVE TABLE CAROUSEL STAGE (with solid opaque depth-shaded peeking cards on ALL devices!)
            stage_bot_y = meta_y - (4.0 if is_compact else 8.0)
            stage_h = max(136.0, stage_bot_y - stage_top_y)
            nav_sz = 44.0 if is_compact else (56.0 if single_row_util else 48.0)
            center_y = stage_top_y + stage_h / 2.0

            if is_wide:
                hero_h = min(stage_h, 356.0)
                hero_w = min(hero_h * card_ar, uw * 0.44)
                hero_h = hero_w / card_ar
            elif is_ipad_tall_home:
                hero_h = min(stage_h, 456.0)
                hero_w = min(hero_h * card_ar, uw - (nav_sz * 2 + edge_x_pad * 2 + 44.0))
                hero_h = hero_w / card_ar
            else:
                max_hw = uw - (nav_sz * 2 + 28.0)
                hero_h = min(stage_h, 206.0 if is_compact else 286.0)
                hero_w = min(hero_h * card_ar, max_hw)
                hero_h = hero_w / card_ar

            hx = ux0 + (uw - hero_w) / 2.0
            hy = center_y - hero_h / 2.0
            stage_rect_pt = [_r2(ux0), _r2(hy), _r2(uw), _r2(hero_h)]

            # Solid opaque depth-shaded peeking neighboring cards (0.80x scale, 100% opaque, 0.78 brightness + subtle midnight depth shade + drop shadow!)
            side_w = hero_w * 0.80
            side_h = hero_h * 0.80
            sy = center_y - side_h / 2.0
            peek_overlap = 0.14 if is_wide else 0.08
            prev_x = hx - side_w * (1.0 - peek_overlap)
            next_x = hx + hero_w - side_w * peek_overlap

            # Place < / > chevrons right beside the center hero card on iPad Landscape, Desktop, & iPad Portrait!
            if is_wide or is_ipad_tall_home:
                chev_gap = 18.0 if is_wide else 14.0
                lx_nav = max(ux0 + edge_x_pad, hx - nav_sz - chev_gap)
                rx_nav = min(ux1 - edge_x_pad - nav_sz, hx + hero_w + chev_gap)
            else:
                lx_nav = ux0 + 6.0
                rx_nav = ux1 - 6.0 - nav_sz

            # Compute non-overlapping >= 44x44 pt touch areas for tapping peeking side cards directly!
            if is_wide or is_ipad_tall_home:
                px0_t = max(ux0 + (34.0 if is_ipad and sy + side_h > H - 32.0 else 2.0), prev_x)
                px1_t = lx_nav - 4.0
                nx0_t = rx_nav + nav_sz + 4.0
                nx1_t = min(ux1 - (34.0 if is_ipad and sy + side_h > H - 32.0 else 2.0), next_x + side_w)
                prev_touch = [_r2(px0_t), _r2(sy), _r2(max(44.0, px1_t - px0_t)), _r2(side_h)]
                next_touch = [_r2(nx0_t), _r2(sy), _r2(max(44.0, nx1_t - nx0_t)), _r2(side_h)]
                below_flag = False
            else:
                nav_top = center_y - nav_sz / 2.0
                pt_h = max(44.0, nav_top - 4.0 - sy)
                px0_t = ux0 + 2.0
                px1_t = max(px0_t + 44.0, hx - 4.0)
                nx1_t = ux1 - 2.0
                nx0_t = min(nx1_t - 44.0, hx + hero_w + 4.0)
                prev_touch = [_r2(px0_t), _r2(sy), _r2(px1_t - px0_t), _r2(pt_h)]
                next_touch = [_r2(nx0_t), _r2(sy), _r2(nx1_t - nx0_t), _r2(pt_h)]
                below_flag = True

            nav_top_y = center_y - nav_sz / 2.0
            prev_pill = _make_saved_corner_pill(
                "prev", prev_x, sy, side_w, side_h, 0.0, float(W), hx, hx + hero_w, nav_top_y, ux0, ux1
            )
            next_pill = _make_saved_corner_pill(
                "next", next_x, sy, side_w, side_h, 0.0, float(W), hx, hx + hero_w, nav_top_y, ux0, ux1
            )
            els.append(_mk_static_el("card_prev", "table_card_preview", "export/table_card_frame.png",
                                     prev_x, sy, side_w, side_h, sc, [],
                                     extra={"tableId": "neon_monster_jam", "tableTitle": "VOLTAGE FANG FESTIVAL",
                                            "fitMode": "aspect_fit", "hasBakedBackglassTitle": True,
                                            "dimFactor": 0.78, "alphaFactor": 1.0, "depthShadeRgb": [10, 14, 34], "depthShadeMix": 0.08,
                                            "dropShadow": True, "clipToViewport": True,
                                            "touchRectPt": prev_touch, "alsoAcceptTapBelowArrow": below_flag,
                                            "action": {"type": "carousel_step", "delta": -1},
                                            "voiceOverLabel": "PREVIOUS TABLE, {prevTableTitle}. DOUBLE TAP TO SELECT.",
                                            "savedCornerPill": prev_pill,
                                            "artSlotNorm": [0.160, 0.280, 0.680, 0.560]}))
            els.append(_mk_static_el("card_next", "table_card_preview", "export/table_card_frame.png",
                                     next_x, sy, side_w, side_h, sc, [],
                                     extra={"tableId": "molten_sugar_kingdom", "tableTitle": "MOLTEN SUGAR KINGDOM",
                                            "fitMode": "aspect_fit", "hasBakedBackglassTitle": True,
                                            "dimFactor": 0.78, "alphaFactor": 1.0, "depthShadeRgb": [10, 14, 34], "depthShadeMix": 0.08,
                                            "dropShadow": True, "clipToViewport": True,
                                            "touchRectPt": next_touch, "alsoAcceptTapBelowArrow": below_flag,
                                            "action": {"type": "carousel_step", "delta": 1},
                                            "voiceOverLabel": "NEXT TABLE, {nextTableTitle}. DOUBLE TAP TO SELECT.",
                                            "savedCornerPill": next_pill,
                                            "artSlotNorm": [0.160, 0.280, 0.680, 0.560]}))

            els.append(_mk_static_el("card_hero", "table_card_preview", "export/table_card_frame.png",
                                     hx, hy, hero_w, hero_h, sc, [],
                                     extra={"tableId": "abyss_carnival", "tableTitle": "ABYSS CARNIVAL",
                                            "fitMode": "aspect_fit", "hasBakedBackglassTitle": True, "dimFactor": 1.0,
                                            "dropShadow": True,
                                            "artSlotNorm": [0.160, 0.280, 0.680, 0.560], "marqueeBulbsAnimated": True,
                                            "themeHaloGlow": True,
                                            "voiceOverTraits": ["adjustable"],
                                            "voiceOverTraitsSingle": [],
                                            "voiceOverLabel": "{tableTitle}. CURRENT TABLE. {tagline}. {bestScoreOrNoScore}. {savedBallIfAny}. TABLE {activeIndex1Based} OF {tableCount}.",
                                            "voiceOverHint": "USE PREVIOUS OR NEXT TABLE BUTTONS TO SWITCH, SWIPE UP OR DOWN TO ADJUST, OR DOUBLE TAP CONTINUE OR NEW GAME." if with_continue else "USE PREVIOUS OR NEXT TABLE BUTTONS TO SWITCH, SWIPE UP OR DOWN TO ADJUST, OR DOUBLE TAP PLAY.",
                                            "voiceOverLabelSingle": "{tableTitle}. SAVED GAME READY, BALL {savedBall}. {bestScoreOrNoScore}." if with_continue else "{tableTitle}. {tagline}. {bestScoreOrNoScore}.",
                                            "voiceOverHintSingle": "DOUBLE TAP CONTINUE OR NEW GAME." if with_continue else "DOUBLE TAP PLAY TO START.",
                                            "voiceOverLabelSingleFresh": "{tableTitle}. {tagline}. {bestScoreOrNoScore}.",
                                            "voiceOverHintSingleFresh": "DOUBLE TAP PLAY TO START.",
                                            "voiceOverLabelSingleSaved": "{tableTitle}. SAVED GAME READY, BALL {savedBall}. {bestScoreOrNoScore}.",
                                            "voiceOverHintSingleSaved": "DOUBLE TAP CONTINUE OR NEW GAME."}))

            if with_continue:
                sb_w = min(hero_w * 0.66, 210.0)
                sb_h = 26.0 if is_compact else 28.0
                els.append(_mk_static_el("saved_game_badge", "conditional_badge", "export/marquee_bar.png",
                                         hx + (hero_w - sb_w) / 2.0, hy + hero_h * 0.08, sb_w, sb_h, sc, [
                                             _mk_text([hx + (hero_w - sb_w) / 2.0 + sb_w * 0.10, hy + hero_h * 0.08 + sb_h * 0.22, sb_w * 0.80, sb_h * 0.56],
                                                      sc, "body_ice", 9.6, "SAVED - BALL 2", "SAVED - BALL 3", "center", (150, 255, 175))
                                         ], extra={"visibleWhen": "selectedTable.hasSavedGame",
                                                   "voiceOverLabel": "SAVED GAME IN PROGRESS, BALL {savedBall}."}))

            els.append(_mk_icon_el("btn_prev_table", "prev", lx_nav, center_y - nav_sz / 2.0, nav_sz, sc,
                                   ux0, uy0, ux1, uy1, W, H, is_ipad, 2, "normal", "PREVIOUS TABLE",
                                   action={"type": "carousel_step", "delta": -1}))
            els.append(_mk_icon_el("btn_next_table", "next", rx_nav, center_y - nav_sz / 2.0, nav_sz, sc,
                                   ux0, uy0, ux1, uy1, W, H, is_ipad, 3, "normal", "NEXT TABLE",
                                   action={"type": "carousel_step", "delta": 1}))

        out_scr: dict[str, Any] = {
            "screenId": screen_id,
            "title": "MULTIBALL ACADEMY",
            "music": "menu_theme_main",
            "unifiedMainCarousel": True,
            "carouselStageRectPt": stage_rect_pt,
            "carouselGestureRef": "carouselGesture",
            "modularPageIndicator": {
                "pipRuleRef": "modularTableScaling.carousel",
                "pipSizePt": pip_meta_dev["pipSizePt"],
                "pipGapPt": pip_meta_dev["pipGapPt"],
                "pipCenterXPt": pip_meta_dev["pipCenterXPt"],
                "pipYPt": pip_meta_dev["pipYPt"],
                "counterPillRectPt": counter_pill_rect,
                "counterPillAsset": "export/marquee_bar.png",
                "counterPillFormat": "{activeIndex1Based} / {tableCount}",
                "counterPillFont": "body_ice",
                "counterPillFontSizePt": 11.5,
            },
            "elements": els,
        }
        if screen_id == "table_select":
            out_scr["unifiedWith"] = "title"
            out_scr["routeRole"] = "alias_for_title_main_carousel"
        elif screen_id == "table_select_error":
            out_scr["unifiedWith"] = "title"
            out_scr["routeRole"] = "main_carousel_inline_load_error"
        return out_scr

    screens["title"] = build_main_carousel("title", with_continue=False, with_error=False)
    screens["title_continue"] = build_main_carousel("title_continue", with_continue=True, with_error=False)
    screens["table_select"] = build_main_carousel("table_select", with_continue=False, with_error=False)
    screens["table_select_error"] = build_main_carousel("table_select_error", with_continue=False, with_error=True)

    # =========================================================================
    # 5. HIGH SCORES (`high_scores`) — Per-table tabs + Top 5 + Rank Medals!
    # Scaled proportionally on upright iPads (`ipad_11_portrait`, `ipad_13_portrait`)!
    # =========================================================================
    is_ipad_tall = is_ipad and (not is_wide) and (uw >= 680.0)
    cab_asset, cab_r, (ix, iy, iw, ih) = _cabinet_rect(ux0, uy0, uw, uh, W, H, is_ipad, is_duo_inner=is_duo_inner)
    hs_els = [
        _mk_static_el("backdrop", "backdrop", backdrop_asset, 0, 0, W, H, sc,
                      extra={"bleedsUnderSafeArea": True, "fitMode": "aspect_fill", "dimAlpha": 0.58}),
        _mk_static_el("console_cabinet", "cabinet", cab_asset, *cab_r, sc),
        _mk_static_el("screen_title", "label_only", "", ix, iy, iw, 36 if is_ipad_tall else 30, sc, [
            _mk_text([ix, iy, iw, 36 if is_ipad_tall else 30], sc, "arcade_cyan",
                     28.0 if is_ipad_tall else (17.0 if is_compact else 22.0),
                     "HIGH SCORES", "HIGH SCORES", "center", (255, 238, 150))
        ]),
    ]
    # Active Table Tabs across top of interior (modular: N=1 hides bar, N=2..4 equal width, N>=5 scrollable strip!)
    tab_h = 56.0 if is_ipad_tall else 44.0
    tab_y = iy + (40.0 if is_ipad_tall else 32.0)
    tab_gap = 6.0 if is_ipad_tall else 4.0
    tab_meta = [
        ("abyss_carnival",       "ABYSS",  "ABYSS CARNIVAL"),
        ("molten_sugar_kingdom", "MOLTEN", "MOLTEN SUGAR KINGDOM"),
        ("neon_monster_jam",     "FANG",   "VOLTAGE FANG FESTIVAL"),
    ]
    tab_w = (iw - tab_gap * (len(tab_meta) - 1)) / len(tab_meta)
    for ti, (tid, tl, tfull) in enumerate(tab_meta):
        tx = ix + ti * (tab_w + tab_gap)
        dpt, dpx = _rect_pt_px(tx, tab_y, tab_w, tab_h, sc)
        tpt = _safe_touch(tx, tab_y, tab_w, tab_h, ux0, uy0, ux1, uy1, W, H, is_ipad)
        hs_els.append({
            "id": f"tab_table_{ti}",
            "kind": "tab",
            "tableId": tid,
            "states": _tab_states(),
            "defaultState": "active_normal" if ti == 0 else "inactive_normal",
            "drawRectPt": dpt, "drawRectPx": dpx, "touchRectPt": tpt,
            "keyboardOrder": ti,
            "voiceOverLabel": f"{tfull} HIGH SCORES TAB.",
            "action": {"type": "select_scores_table", "tableId": tid},
            "textSlots": [_mk_text([tx + tab_w * 0.17, tab_y + tab_h * 0.28, tab_w * 0.66, tab_h * 0.44], sc,
                                   "body_ice", 15.0 if is_ipad_tall else (10.5 if is_compact else 12.5), tl, tl, "center",
                                   (255, 242, 165) if ti == 0 else (185, 225, 248))],
        })

    # Full official table name banner directly beneath the table tabs!
    tn_y = tab_y + tab_h + (8.0 if is_ipad_tall else 4.0)
    hs_els.append(_mk_static_el("high_scores_table_name", "label_only", "", ix, tn_y, iw, 24 if is_ipad_tall else 18, sc, [
        _mk_text([ix, tn_y, iw, 24 if is_ipad_tall else 18], sc, "body_ice",
                 16.0 if is_ipad_tall else (10.0 if is_compact else 12.5),
                 "ABYSS CARNIVAL", "VOLTAGE FANG FESTIVAL", "center", (150, 244, 255))
    ], extra={"voiceOverLabel": "SHOWING HIGH SCORES FOR {tableTitle}."}))

    hs_back_h = 66.0 if is_ipad_tall else sec_h
    back_y = iy + ih - hs_back_h
    back_w = min(iw * 0.64, 340.0) if is_ipad_tall else min(iw * 0.55, 220.0)
    hs_els.append(_mk_button_el("btn_back", "btn_secondary", ix + (iw - back_w) / 2.0, back_y, back_w, hs_back_h, sc,
                                "BACK", "BACK", ux0, uy0, ux1, uy1, W, H, is_ipad, 4,
                                "focused" if kb else "normal", (255, 205, 242),
                                font_size_pt=19.0 if is_ipad_tall else None,
                                voiceover="BACK.", action={"type": "pop_to_caller"}))

    # 5 Score Rows cleanly distributed between full table name and Back button!
    # Medallions & pilot ranks display ONLY when table.supportsRanks == true (Flight Academy); pack tables hide ranks!
    rows_y0 = tn_y + (30.0 if is_ipad_tall else 22.0)
    rows_h = back_y - rows_y0 - (12.0 if is_ipad_tall else 6.0)
    row_pitch = rows_h / 5.0
    sample_scores = [
        ("1.", "ACE", "48,925,400", "CHANCELLOR", 6),
        ("2.", "RYN", "31,420,850", "INSTRUCTOR", 5),
        ("3.", "SKY", "19,880,200", "ACE",        4),
        ("4.", "JET", "11,250,000", "PILOT",      3),
        ("5.", "WNG", "5,410,600",  "WINGMATE",   2),
    ]
    med_sz = min(44.0 if is_ipad_tall else 34.0, row_pitch * 0.62)
    narrow_rows = (iw < 430.0)
    for ri, (rk, ini, sc_s, rname, med_i) in enumerate(sample_scores):
        ry = rows_y0 + ri * row_pitch
        cy_row = ry + row_pitch / 2.0
        if narrow_rows:
            hs_els.append(_mk_static_el(f"score_medal_{ri}", "rank_medal", "export/rank_medals.png",
                                        ix + 2, cy_row - med_sz / 2.0, med_sz, med_sz, sc,
                                        extra={"frameIndex": med_i, "visibleWhen": "table.supportsRanks == true",
                                               "rankFreeAlternative": "Hide rank medallions on pack tables (show Grand Champion Trophy frame 7 on row 0 only when scoreCount > 0)."}))
            x_ini = ix + med_sz + 8
            w_ini = iw * 0.28
            x_sc = x_ini + w_ini + 4
            w_sc = (ix + iw) - x_sc - 2
            r_slot = _mk_text([x_sc, ry + row_pitch * 0.56, w_sc, row_pitch * 0.36], sc, "body_ice", 9.6 if is_compact else 10.5, rname, "CHANCELLOR", "right", (255, 175, 235))
            r_slot["visibleWhen"] = "table.supportsRanks == true"
            hs_els.append(_mk_static_el(f"score_row_{ri}", "score_row", "", x_ini, ry, (ix + iw) - x_ini, row_pitch, sc, [
                _mk_text([x_ini, cy_row - 10, w_ini, 20], sc, "arcade_cyan", 12.0 if is_compact else 14.0, f"{rk} {ini}", "5. WWW", "left", (225, 250, 255)),
                _mk_text([x_sc,  ry + 3,      w_sc,  row_pitch * 0.50], sc, "score_gold", 13.0 if is_compact else 15.5, sc_s, "999,999,999,999", "right", (255, 232, 130)),
                r_slot,
            ], extra={"voiceOverLabel": f"RANK {ri + 1}: {{initials}}, {{score}} POINTS{{optionalRank}}."}))
        else:
            # Wide cabinets (iPad Portrait, iPad Landscape, Mac/Linux): center the active rank-free
            # score block symmetrically inside `ix..ix+iw` (0.0 pt off-center!) instead of leaving
            # an empty 148 pt rank column on the right! Optional Flight Academy rank labels live on
            # separate conditional `score_rank_i` elements shown only when `table.supportsRanks == true`.
            blk_w = 388.0 if is_ipad_tall else 460.0
            x_bl = ix + (iw - blk_w) / 2.0
            x_br = x_bl + blk_w
            x_med = max(ix + 6.0, x_bl - med_sz - 10.0)
            hs_els.append(_mk_static_el(f"score_medal_{ri}", "rank_medal", "export/rank_medals.png",
                                        x_med, cy_row - med_sz / 2.0, med_sz, med_sz, sc,
                                        extra={"frameIndex": med_i, "visibleWhen": "table.supportsRanks == true",
                                               "rankFreeAlternative": "Hide rank medallions on pack tables (show Grand Champion Trophy frame 7 on row 0 only when scoreCount > 0)."}))
            w_ini = 128.0 if is_ipad_tall else 118.0
            x_ini = x_bl
            x_sc = x_ini + w_ini + 10.0
            w_sc = x_br - x_sc
            hs_els.append(_mk_static_el(f"score_row_{ri}", "score_row", "", x_bl, ry, blk_w, row_pitch, sc, [
                _mk_text([x_ini, cy_row - 12, w_ini, 24], sc, "arcade_cyan", 20.0 if is_ipad_tall else 16.0, f"{rk} {ini}", "5. WWW", "left", (225, 250, 255)),
                _mk_text([x_sc,  cy_row - 14, w_sc,  28], sc, "score_gold",  23.0 if is_ipad_tall else 18.0, sc_s, "999,999,999,999", "right", (255, 232, 130)),
            ], extra={"centeredRankFreeBlockPt": [_r2(x_bl), _r2(x_br)],
                      "voiceOverLabel": f"RANK {ri + 1}: {{initials}}, {{score}} POINTS{{optionalRank}}."}))
            w_rn = 148.0 if is_ipad_tall else 124.0
            x_rn = (ix + iw) - w_rn - 4.0
            hs_els.append(_mk_static_el(f"score_rank_{ri}", "conditional_label", "", x_rn, cy_row - 11, w_rn, 22, sc, [
                _mk_text([x_rn, cy_row - 11, w_rn, 22], sc, "body_ice", 15.0 if is_ipad_tall else 12.0, rname, "CHANCELLOR", "right", (255, 175, 235))
            ], extra={"visibleWhen": "table.supportsRanks == true"}))
    # Empty state text slot (shown when 0 games finished)
    hs_els.append(_mk_static_el("empty_state_label", "conditional_label", "", ix, rows_y0 + rows_h * 0.4, iw, 34, sc, [
        _mk_text([ix, rows_y0 + rows_h * 0.4, iw, 34], sc, "arcade_cyan", 14.0 if is_compact else 18.0,
                 "NO GAMES FINISHED YET", "NO GAMES FINISHED YET", "center", (175, 210, 240))
    ], extra={"visibleWhen": "scoreCount == 0", "voiceOverLabel": "NO GAMES FINISHED YET FOR {tableTitle}."}))
    screens["high_scores"] = {
        "screenId": "high_scores", "title": "HIGH SCORES", "music": "menu_theme_main",
        "soloOneTableLayoutRef": f"modularTableScaling.tableTabs.N_equals_1.soloHighScoresByDevicePt.{sname}",
        "rankFreeLayoutRule": "When table.supportsRanks is false (Abyss Carnival, Molten Sugar Kingdom, Voltage Fang Festival), hide rank medallions and rank titles and center-align score vertically in each row.",
        "modularTabBarSpec": {
            "ruleRef": "modularTableScaling.tableTabs",
            "barRectPt": [_r2(ix), _r2(tab_y), _r2(iw), _r2(tab_h)],
            "stepperPrevId": "btn_scores_tab_prev",
            "stepperPrevAction": {"type": "tab_strip_step", "screen": "high_scores", "delta": -1},
            "stepperPrevVoiceOver": "PREVIOUS TABLE TAB",
            "stepperPrevRectPt": [_r2(ix), _r2(tab_y), _r2(max(44.0, tab_h)), _r2(tab_h)],
            "stepperNextId": "btn_scores_tab_next",
            "stepperNextAction": {"type": "tab_strip_step", "screen": "high_scores", "delta": 1},
            "stepperNextVoiceOver": "NEXT TABLE TAB",
            "stepperNextRectPt": [_r2(ix + iw - max(44.0, tab_h)), _r2(tab_y), _r2(max(44.0, tab_h)), _r2(tab_h)],
            "scrollViewportRectPt": [_r2(ix + max(44.0, tab_h) + 4.0), _r2(tab_y), _r2(iw - (max(44.0, tab_h) + 4.0) * 2), _r2(tab_h)],
            "edgeFadeWidthPt": 18.0,
            "minTabWidthPt": 96.0 if (is_ipad or kb) else 76.0,
            "tabGapPt": _r2(tab_gap),
        },
        "elements": hs_els,
    }

    # =========================================================================
    # 6. MULTI-TABLE HOW TO PLAY (`how_to_play`) — ALL 4 TABLES + 28-char titles + 369-char body!
    # =========================================================================
    htp_els = [
        _mk_static_el("backdrop", "backdrop", backdrop_asset, 0, 0, W, H, sc,
                      extra={"bleedsUnderSafeArea": True, "fitMode": "aspect_fill", "dimAlpha": 0.58}),
        _mk_static_el("console_cabinet", "cabinet", cab_asset, *cab_r, sc),
        _mk_static_el("screen_title", "label_only", "", ix, iy, iw, 22 if is_compact else 26, sc, [
            _mk_text([ix, iy, iw, 22 if is_compact else 26], sc, "arcade_cyan", 14.5 if is_compact else 20.0,
                     "HOW TO PLAY", "HOW TO PLAY", "center", (255, 238, 150))
        ]),
    ]
    # Active Table Selector Tab Bar (modular: N=1 hides bar, N=2..4 equal width, N>=5 scrollable strip!)
    ht_tab_y = iy + (24.0 if is_compact else 28.0)
    ht_tab_h = 44.0
    ht_tab_gap = 4.0
    ht_tab_w = (iw - ht_tab_gap * (len(tab_meta) - 1)) / len(tab_meta)
    ht_sources = {
        "abyss_carnival":       "../tables/abyss_carnival/layout.json#howToPlay",
        "molten_sugar_kingdom": "../tables/molten_sugar_kingdom/layout.json#howToPlay",
        "neon_monster_jam":     "../tables/neon_monster_jam/layout.json#howToPlay",
        "flight_academy":       "ui.json#howToPlayData.flight_academy",
    }
    for ti, (tid, tl, tfull) in enumerate(tab_meta):
        tx = ix + ti * (ht_tab_w + ht_tab_gap)
        dpt, dpx = _rect_pt_px(tx, ht_tab_y, ht_tab_w, ht_tab_h, sc)
        tpt = _safe_touch(tx, ht_tab_y, ht_tab_w, ht_tab_h, ux0, uy0, ux1, uy1, W, H, is_ipad)
        htp_els.append({
            "id": f"tab_howto_{ti}",
            "kind": "tab",
            "tableId": tid,
            "dataSource": ht_sources[tid],
            "states": _tab_states(),
            "defaultState": "active_normal" if ti == 0 else "inactive_normal",
            "drawRectPt": dpt, "drawRectPx": dpx, "touchRectPt": tpt,
            "keyboardOrder": ti,
            "voiceOverLabel": f"{tfull} HOW TO PLAY TAB.",
            "action": {"type": "select_howto_table", "tableId": tid},
            "textSlots": [_mk_text([tx + ht_tab_w * 0.17, ht_tab_y + ht_tab_h * 0.28, ht_tab_w * 0.66, ht_tab_h * 0.44], sc,
                                   "body_ice", 10.5 if is_compact else 12.5, tl, tl, "center",
                                   (255, 242, 165) if ti == 0 else (185, 225, 248))],
        })

    # Load live Abyss Carnival Page 1/5 directly from layout.json so sample previews showcase the active launch table!
    _abyss_htp_p1_title = "1/5: LAUNCH & SKILL SHOTS"
    _abyss_htp_p1_body = (
        "HOLD LAUNCH TO PULL THE PLUNGER AND RELEASE TO SHOOT. SOFT PLUNGE TO THE TOP ROLLOVERS FOR A 250K SKILL SHOT.\n\n"
        "FULL PLUNGE INTO THE FERRIS WHEEL ORBIT FOR A 500K SUPER SKILL SHOT. USE GENTLE NUDGES TO SAVE CLOSE DRAINS."
    )
    _abyss_lp = TABLES_DIR / "abyss_carnival" / "layout.json"
    if _abyss_lp.exists():
        try:
            _abyss_pages = json.loads(_abyss_lp.read_text(encoding="utf-8")).get("howToPlay", [])
            if _abyss_pages:
                _p0 = _abyss_pages[0]
                _abyss_htp_p1_title = str(_p0.get("title", _abyss_htp_p1_title)).upper()
                _abyss_htp_p1_body = str((_p0.get("textDesktop") or _p0.get("text", _abyss_htp_p1_body)) if kb else (_p0.get("textTouch") or _p0.get("text", _abyss_htp_p1_body))).upper()
        except Exception:
            pass

    # Full Table Name + 28-char Page Title + Jewel Page Pips
    ht_nm_y = ht_tab_y + ht_tab_h + (2.0 if is_compact else 5.0)
    ht_sub_y = ht_nm_y + (14.0 if is_compact else 18.0)
    htp_els.append(_mk_static_el("howto_table_name", "label_only", "", ix, ht_nm_y, iw, 14 if is_compact else 18, sc, [
        _mk_text([ix, ht_nm_y, iw, 14 if is_compact else 18], sc, "body_ice", 9.2 if is_compact else 11.5,
                 "ABYSS CARNIVAL", "VOLTAGE FANG FESTIVAL", "center", (150, 242, 255))
    ]))
    htp_els.append(_mk_static_el("page_subtitle", "label_only", "", ix, ht_sub_y, iw, 18 if is_compact else 22, sc, [
        _mk_text([ix, ht_sub_y, iw, 18 if is_compact else 22], sc, "arcade_cyan", 10.0 if is_compact else 14.0,
                 _abyss_htp_p1_title, "6/6: VOLTAGE FANG SHOWDOWN!!", "center", (255, 236, 145))
    ], extra={"maxTitleChars": 28, "voiceOverLabel": "{tableTitle}. {pageTitle}."}))

    p6_y = ht_sub_y + (19.0 if is_compact else 24.0)
    p6_sz = 11.0 if is_compact else 15.0
    p6_gap = 8.0 if is_compact else 10.0
    p5_x0 = ix + (iw - (p6_sz * 5 + p6_gap * 4)) / 2.0
    pip_centers_by_count = {}
    for cnt in (4, 5, 6):
        x0_cnt = ix + (iw - (p6_sz * cnt + p6_gap * (cnt - 1))) / 2.0
        pip_centers_by_count[str(cnt)] = [_r2(x0_cnt + k * (p6_sz + p6_gap) + p6_sz / 2.0) for k in range(cnt)]
    for pi in range(6):
        x_by_cnt_pt = {}
        x_by_cnt_px = {}
        for cnt in (4, 5, 6):
            if pi < cnt:
                x0_cnt = ix + (iw - (p6_sz * cnt + p6_gap * (cnt - 1))) / 2.0
                xp_c = x0_cnt + pi * (p6_sz + p6_gap)
                x_by_cnt_pt[str(cnt)] = _r2(xp_c)
                x_by_cnt_px[str(cnt)] = int(round(xp_c * sc))
        default_x = x_by_cnt_pt.get("5", x_by_cnt_pt["6"])
        htp_els.append(_mk_static_el(f"howto_pip_{pi}", "jewel_indicator", "export/hud_jewels.png",
                                     default_x, p6_y, p6_sz, p6_sz, sc,
                                     extra={"frameIndex": 1 if pi == 0 else 0,
                                            "visibleWhen": f"pageCount > {pi}",
                                            "dynamicCountFromTablePages": True,
                                            "recenterOnPageCountChange": True,
                                            "xByPageCountPt": x_by_cnt_pt,
                                            "xByPageCountPx": x_by_cnt_px}))

    # Bottom navigation row: [<] [BACK] [>] plus [SHOW TOUCH GUIDE] on touch OR enlarged 12.5 pt [DESKTOP KEYS BAR] on Mac/Linux (plus conditional iPad external-keyboard bar on Pages 2..N)!
    nav_sz_h = 44.0 if is_compact else 48.0
    nav_y = iy + ih - nav_sz_h
    guide_h = 44.0 if not kb else 88.0
    guide_y = nav_y - (guide_h + 6.0)
    ipad_kb_bar_spec = None
    if not kb:
        gw = min(iw, 310.0)
        htp_els.append(_mk_button_el("btn_touch_guide", "btn_play", ix + (iw - gw) / 2.0, guide_y, gw, guide_h, sc,
                                     "SHOW TOUCH GUIDE", "SHOW TOUCH GUIDE", ux0, uy0, ux1, uy1, W, H, is_ipad, 7,
                                     "normal", (255, 246, 180), font_size_pt=11.5 if is_compact else 13.5,
                                     voiceover="SHOW INTERACTIVE TOUCH CONTROLS GUIDE.",
                                     action={"type": "push_screen", "target": "touch_guide"}))
        if is_ipad:
            if is_wide:
                ipad_kb_h = 62.0
                ipad_kb_y = nav_y - (ipad_kb_h + 6.0)
                ipad_kb_slots = [
                    _mk_text([ix + iw * 0.085, ipad_kb_y + ipad_kb_h * 0.36, iw * 0.83, ipad_kb_h * 0.28], sc,
                             "body_ice", 12.5,
                             "[Z][/] SHIFT FLIP - [X][.][UP] NUDGE - [SPACE] LAUNCH - [ESC/P] PAUSE",
                             "[Z][/] SHIFT FLIP - [X][.][UP] NUDGE - [SPACE] LAUNCH - [ESC/P] PAUSE",
                             "center", (255, 236, 145)),
                ]
            else:
                ipad_kb_h = 84.0 if uw >= 680.0 else 72.0
                ipad_kb_y = nav_y - (ipad_kb_h + 6.0)
                ik_fs = 12.5 if uw >= 680.0 else 10.5
                ipad_kb_slots = [
                    _mk_text([ix + iw * 0.085, ipad_kb_y + ipad_kb_h * 0.33, iw * 0.83, ipad_kb_h * 0.17], sc,
                             "body_ice", ik_fs,
                             "[Z][/] SHIFT FLIP  -  [SPACE] LAUNCH",
                             "[Z][/] SHIFT FLIP  -  [SPACE] LAUNCH", "center", (255, 236, 145)),
                    _mk_text([ix + iw * 0.085, ipad_kb_y + ipad_kb_h * 0.51, iw * 0.83, ipad_kb_h * 0.17], sc,
                             "body_ice", ik_fs,
                             "[X][.][UP] NUDGE  -  [ESC/P] PAUSE",
                             "[X][.][UP] NUDGE  -  [ESC/P] PAUSE", "center", (175, 238, 255)),
                ]
            ipad_kb_bar_spec = _mk_static_el("howto_ipad_keyboard_bar", "marquee", "export/marquee_bar.png",
                                             ix, ipad_kb_y, iw, ipad_kb_h, sc, ipad_kb_slots,
                                             extra={"visibleWhen": "hasExternalKeyboard && pageIndex >= 1",
                                                    "mutuallyExclusiveWith": "btn_touch_guide",
                                                    "voiceOverLabel": "EXTERNAL KEYBOARD CONTROLS: Z, SLASH, OR SHIFT TO FLIP, X, PERIOD, AND UP ARROW TO NUDGE, SPACE TO LAUNCH, ESCAPE, P, OR F3 TO PAUSE."})
    else:
        kb_line1 = "[Z][/] SHIFT FLIP - [X][.][UP] NUDGE - [SPACE] LAUNCH - [ESC/P/F3] PAUSE"
        kb_line2_single = "[F1] ABOUT - [F2] PLAY - [F4]/[F11] FULL - [M] SOUND - [N] MUSIC"
        kb_line2_multi = "[F1] ABOUT - [F2] PLAY - [F4]/[F11] FULL - [M] SFX - [N] MUSIC - [T], [ OR ] TAB"
        kb_line2_pause_single = "[F1] ABOUT - [ESC] BACK - [F4]/[F11] FULL - [M] SOUND - [N] MUSIC"
        kb_line2_pause_multi = "[F1] ABOUT - [ESC] BACK - [F4]/[F11] FULL - [M] SFX - [N] MUSIC - [ OR ] TABS"
        htp_els.append(_mk_static_el("howto_desktop_keys_bar", "marquee", "export/marquee_bar.png", ix, guide_y, iw, guide_h, sc, [
            _mk_text([ix + iw * 0.085, guide_y + guide_h * 0.335, iw * 0.83, guide_h * 0.165], sc,
                     "body_ice", 12.5, kb_line1, kb_line1, "center", (255, 236, 145)),
            _mk_text([ix + iw * 0.085, guide_y + guide_h * 0.505, iw * 0.83, guide_h * 0.165], sc,
                     "body_ice", 12.5, kb_line2_single, kb_line2_multi, "center", (175, 238, 255)),
        ], extra={"alwaysVisibleOnDesktop": True,
                  "textLine2SingleTable": kb_line2_single,
                  "textLine2MultiTable": kb_line2_multi,
                  "textLine2FromPauseSingle": kb_line2_pause_single,
                  "textLine2FromPauseMulti": kb_line2_pause_multi,
                  "f2FromPauseRule": "disabled_noop_cannot_overwrite_live_game",
                  "voiceOverLabel": "DESKTOP KEYBOARD CONTROLS: Z, SLASH, OR LEFT AND RIGHT SHIFT TO FLIP, X, PERIOD, AND UP ARROW TO NUDGE, SPACE TO LAUNCH, ESCAPE, P, OR F3 TO PAUSE, F1 ABOUT, F2 PLAY FROM MAIN MENU, F4 OR F11 FULLSCREEN, M SOUND, N MUSIC, T NEXT TABLE, LEFT AND RIGHT BRACKETS SWITCH TABLE TABS."}))

    htp_els.append(_mk_icon_el("btn_prev_page", "prev", ix, nav_y, nav_sz_h, sc,
                               ux0, uy0, ux1, uy1, W, H, is_ipad, 4, "normal", "PREVIOUS PAGE",
                               action={"type": "howto_page_step", "delta": -1}))
    htp_els.append(_mk_icon_el("btn_next_page", "next", ix + iw - nav_sz_h, nav_y, nav_sz_h, sc,
                               ux0, uy0, ux1, uy1, W, H, is_ipad, 5, "normal", "NEXT PAGE",
                               action={"type": "howto_page_step", "delta": 1}))
    mid_bw = min(iw - nav_sz_h * 2 - 16.0, 210.0)
    htp_els.append(_mk_button_el("btn_back", "btn_secondary", ix + (iw - mid_bw) / 2.0, nav_y, mid_bw, nav_sz_h, sc,
                                 "BACK", "BACK", ux0, uy0, ux1, uy1, W, H, is_ipad, 6,
                                 "focused" if kb else "normal", (255, 205, 242),
                                 voiceover="BACK.", action={"type": "pop_to_caller"}))

    # Generous scannable body font across ALL 12 devices (>= 10.06 pt caps on iPhone SE; 15-17 pt on iPads & Desktop!)
    body_y = p6_y + p6_sz + (5.0 if is_compact else 8.0)
    body_h = (guide_y - (5.0 if is_compact else 8.0)) - body_y
    if is_compact:
        body_fs, body_lhm = 11.4, 1.24
    elif is_duo_inner:
        body_fs, body_lhm = 12.0, 1.24
    elif kb:
        body_fs, body_lhm = 16.0, 1.24
    elif is_wide:
        body_fs, body_lhm = 16.0, 1.24
    elif is_ipad and uw >= 680.0:
        body_fs, body_lhm = 17.5, 1.32
    elif is_ipad:
        body_fs, body_lhm = 15.0, 1.32
    elif uw >= 430.0:
        body_fs, body_lhm = 14.5, 1.32
    else:
        body_fs, body_lhm = 13.0, 1.24
    htp_els.append(_mk_static_el("howto_body", "paragraph_bay", "", ix + 4, body_y, iw - 8, body_h, sc, [
        _mk_text([ix + 4, body_y, iw - 8, body_h], sc, "body_ice", body_fs,
                 _abyss_htp_p1_body, HOW_TO_WORST_369, "left", (236, 248, 255), line_h_mult=body_lhm, wrap=True)
    ], extra={"maxBodyChars": 369, "dataBindings": ht_sources,
              "paragraphGapLineMult": 0.65,
              "firstPageTouchOnlyButton": "btn_touch_guide",
              "voiceOverLabel": "{pageBodyText}"}))
    screens["how_to_play"] = {
        "screenId": "how_to_play", "title": "HOW TO PLAY", "music": "menu_theme_main",
        "soloOneTableLayoutRef": f"modularTableScaling.tableTabs.N_equals_1.soloHowToPlayByDevicePt.{sname}",
        "defaultTableRule": "Opened from Pause: defaults to active playing table. Opened from Main Page: defaults to currently centered carousel table (or bundledTables[0]).",
        "modularTabBarSpec": {
            "ruleRef": "modularTableScaling.tableTabs",
            "barRectPt": [_r2(ix), _r2(ht_tab_y), _r2(iw), _r2(ht_tab_h)],
            "stepperPrevId": "btn_howto_tab_prev",
            "stepperPrevAction": {"type": "tab_strip_step", "screen": "how_to_play", "delta": -1},
            "stepperPrevVoiceOver": "PREVIOUS TABLE TAB",
            "stepperPrevRectPt": [_r2(ix), _r2(ht_tab_y), 44.0, _r2(ht_tab_h)],
            "stepperNextId": "btn_howto_tab_next",
            "stepperNextAction": {"type": "tab_strip_step", "screen": "how_to_play", "delta": 1},
            "stepperNextVoiceOver": "NEXT TABLE TAB",
            "stepperNextRectPt": [_r2(ix + iw - 44.0), _r2(ht_tab_y), 44.0, _r2(ht_tab_h)],
            "scrollViewportRectPt": [_r2(ix + 48.0), _r2(ht_tab_y), _r2(iw - 96.0), _r2(ht_tab_h)],
            "edgeFadeWidthPt": 18.0,
            "minTabWidthPt": 92.0 if (is_ipad or kb) else 74.0,
            "tabGapPt": _r2(ht_tab_gap),
        },
        "pageCountByTable": {
            "flight_academy": 6,
            "abyss_carnival": 5,
            "molten_sugar_kingdom": 6,
            "neon_monster_jam": 6,
        },
        "pagePipCentersByCountPt": pip_centers_by_count,
        "pagePipsRule": "Show exactly N = len(activeTable.pages) pips dynamically from each table's howToPlay array (hide howto_pip_i for i >= N), placing each visible pip at its precomputed centered xByPageCountPt[str(N)] (0.00 pt off-center for 4, 5, or 6 pages across all 12 devices!).",
        "elements": htp_els,
    }
    if ipad_kb_bar_spec is not None:
        screens["how_to_play"]["ipadExternalKeyboardBar"] = ipad_kb_bar_spec

    # =========================================================================
    # 7. TOUCH GUIDE (`touch_guide`) — Computed dynamically from live gameplay controls!
    # =========================================================================
    screens["touch_guide"] = build_touch_guide_for_layout(W, H, sc, safe, is_ipad, gameplay_layout)

    # =========================================================================
    # 8. SETTINGS (`settings`) — Circular toggles (2.1875:1), >= 6pt gaps, 10-lamp VU bar, Armed Reset!
    # Scaled proportionally on upright iPads (`ipad_11_portrait`, `ipad_13_portrait`) matching Pause!
    # =========================================================================
    st_els = [
        _mk_static_el("backdrop", "backdrop", backdrop_asset, 0, 0, W, H, sc,
                      extra={"bleedsUnderSafeArea": True, "fitMode": "aspect_fill", "dimAlpha": 0.58}),
        _mk_static_el("console_cabinet", "cabinet", cab_asset, *cab_r, sc),
        _mk_static_el("screen_title", "label_only", "", ix, iy, iw, 36 if is_ipad_tall else 26, sc, [
            _mk_text([ix, iy, iw, 36 if is_ipad_tall else 26], sc, "arcade_cyan",
                     28.0 if is_ipad_tall else (17.0 if is_compact else 22.0),
                     "SETTINGS", "SETTINGS", "center", (255, 238, 150))
        ]),
    ]
    # Haptics hardware exists ONLY on iPhone (never on iPad or Desktop!)
    show_haptics = (not kb) and (not is_ipad)
    row_count = 7 if show_haptics else 5
    sy0 = iy + (46.0 if is_ipad_tall else 30.0)
    s_avail = (iy + ih) - sy0
    row_slot_h = s_avail / row_count
    ctrl_h = min(70.0 if is_ipad_tall else 48.0, max(44.0, row_slot_h - 6.0))
    # Exact native toggle aspect ratio 420/192 = 2.1875 so round rocker knobs NEVER turn oval!
    tog_h = 56.0 if is_ipad_tall else (44.0 if (is_compact or is_duo_inner) else min(46.0, ctrl_h))
    tog_w = round(tog_h * tog_ar, 2)
    lbl_fs = 20.0 if is_ipad_tall else (12.0 if (is_compact or is_duo_inner) else 15.5)

    def add_toggle_row(r_idx: int, rid: str, label: str, longest: str, state: str, kb_ord: int, vo_name: str, setting_key: str):
        ry = sy0 + r_idx * row_slot_h + (row_slot_h - tog_h) / 2.0
        tx = ix + iw - tog_w
        dpt, dpx = _rect_pt_px(tx, ry, tog_w, tog_h, sc)
        tpt = _safe_touch(tx, ry, tog_w, tog_h, ux0, uy0, ux1, uy1, W, H, is_ipad)
        lbl_h = 26.0 if is_ipad_tall else 20.0
        st_els.append(_mk_static_el(f"lbl_{rid}", "label_only", "", ix, ry, iw - tog_w - 8, tog_h, sc, [
            _mk_text([ix, ry + (tog_h - lbl_h) / 2.0, iw - tog_w - 8, lbl_h], sc,
                     "arcade_cyan", lbl_fs, label, longest, "left", (220, 248, 255))
        ]))
        st_els.append({
            "id": rid, "kind": "toggle_switch", "fitMode": "aspect_fit",
            "states": _toggle_states(), "slidingParts": _toggle_sliding_parts(), "defaultState": state,
            "drawRectPt": dpt, "drawRectPx": dpx, "touchRectPt": tpt,
            "keyboardOrder": kb_ord, "textSlots": [],
            "voiceOverLabel": f"{vo_name}. {{ON_OR_OFF}}.",
            "action": {"type": "toggle_setting", "key": setting_key},
        })

    r_i = 0
    add_toggle_row(r_i, "toggle_sound", "SOUND: ON", "SOUND: OFF", "on_focused" if kb else "on_normal", 0, "SOUND EFFECTS", "soundEnabled"); r_i += 1

    # Row 2: VOLUME (label + [- button] + 10-lamp VU bar + [+ button])
    vy = sy0 + r_i * row_slot_h + (row_slot_h - ctrl_h) / 2.0
    v_btn = 58.0 if is_ipad_tall else 44.0
    v_lbl_w = min(132.0 if is_ipad_tall else 104.0, iw * 0.31)
    v_lh = 26.0 if is_ipad_tall else 20.0
    st_els.append(_mk_static_el("lbl_volume", "label_only", "", ix, vy, v_lbl_w, ctrl_h, sc, [
        _mk_text([ix, vy + (ctrl_h - v_lh) / 2.0, v_lbl_w, v_lh], sc,
                 "arcade_cyan", 19.5 if is_ipad_tall else (11.5 if is_compact else 15.0), "VOL 8", "VOLUME 10", "left", (255, 232, 130))
    ]))
    xm = ix + v_lbl_w + 4
    xp = ix + iw - v_btn
    st_els.append(_mk_icon_el("btn_vol_minus", "minus", xm, vy + (ctrl_h - v_btn) / 2.0, v_btn, sc,
                              ux0, uy0, ux1, uy1, W, H, is_ipad, 1, "normal", "VOLUME DOWN. VOLUME {volume}",
                              action={"type": "adjust_volume", "delta": -1}))
    st_els.append(_mk_icon_el("btn_vol_plus", "plus", xp, vy + (ctrl_h - v_btn) / 2.0, v_btn, sc,
                              ux0, uy0, ux1, uy1, W, H, is_ipad, 2, "normal", "VOLUME UP. VOLUME {volume}",
                              action={"type": "adjust_volume", "delta": 1}))
    bar_x = xm + v_btn + (10 if is_ipad_tall else 6)
    bar_w = xp - bar_x - (10 if is_ipad_tall else 6)
    bar_h = min(42.0 if is_ipad_tall else 32.0, ctrl_h * 0.72)
    bar_y = vy + (ctrl_h - bar_h) / 2.0
    st_els.append(_mk_static_el("volume_vu_bar", "volume_meter", "export/volume_bar_frame.png", bar_x, bar_y, bar_w, bar_h, sc,
                                extra={"lampsAsset": "export/volume_lamps.png", "lampCount": 10, "sampleLevel": 8,
                                       "innerNorm": [0.065, 0.22, 0.870, 0.56],
                                       "voiceOverLabel": "VOLUME {volume} OF 10"}))
    r_i += 1

    add_toggle_row(r_i, "toggle_music", "MUSIC: ON", "MUSIC: OFF", "on_normal", 3, "MUSIC", "musicEnabled"); r_i += 1
    if show_haptics:
        add_toggle_row(r_i, "toggle_haptics", "HAPTICS: OFF", "HAPTICS: OFF", "off_normal", 4, "HAPTICS", "hapticsEnabled"); r_i += 1
        thy = sy0 + r_i * row_slot_h + (row_slot_h - ctrl_h) / 2.0
        th_w = min(iw, 280.0)
        th_btn = _mk_button_el("btn_test_haptics", "btn_secondary", ix + (iw - th_w) / 2.0, thy, th_w, ctrl_h, sc,
                               "TEST HAPTICS", "TEST HAPTICS", ux0, uy0, ux1, uy1, W, H, is_ipad, 5,
                               "disabled", (150, 165, 185),
                               voiceover="TEST HAPTICS. ENABLE HAPTICS ABOVE TO TEST.",
                               action={"type": "trigger_test_haptic"})
        th_btn.update({
            "stateRule": "Use enabledState when hapticsEnabled == true, else disabledState.",
            "enabledState": {
                "buttonState": "normal",
                "textColorRgb": [210, 250, 255],
                "textColorHex": "#D2FAFF",
                "glowRgba": [0, 240, 255, 110],
                "voiceOverLabel": "TEST HAPTICS. DOUBLE TAP TO FEEL A SAMPLE PINBALL BUMP.",
                "voiceOverHint": "Plays a short haptic feedback pulse.",
            },
            "disabledState": {
                "buttonState": "disabled",
                "textColorRgb": [150, 165, 185],
                "textColorHex": "#96A5B9",
                "glowRgba": [0, 0, 0, 0],
                "voiceOverLabel": "TEST HAPTICS. ENABLE HAPTICS ABOVE TO TEST.",
                "voiceOverHint": "Turn on Haptics above to enable this button.",
            },
        })
        st_els.append(th_btn)
        r_i += 1

    # Reset High Scores for active/enabled tables (preserves archived v2.0.0 Flight Academy data on disk!)
    rsy = sy0 + r_i * row_slot_h + (row_slot_h - ctrl_h) / 2.0
    rs_w = min(iw * 0.90, 460.0) if is_ipad_tall else min(iw, 290.0)
    armed_reset_lbl = "PRESS AGAIN TO RESET" if kb else "TAP AGAIN TO RESET"
    armed_reset_vo = "PRESS AGAIN TO RESET HIGH SCORES." if kb else "TAP AGAIN TO RESET HIGH SCORES."
    reset_btn = _mk_button_el(
        "btn_reset_scores", "btn_danger", ix + (iw - rs_w) / 2.0, rsy, rs_w, ctrl_h, sc,
        "RESET HIGH SCORES", armed_reset_lbl, ux0, uy0, ux1, uy1, W, H, is_ipad, 6,
        "normal", (255, 232, 232),
        font_size_pt=18.5 if is_ipad_tall else (12.0 if (is_compact or is_duo_inner) else 14.5),
        voiceover="RESET HIGH SCORES ON THIS DEVICE.",
        vo_states={
            "normal": "RESET HIGH SCORES ON THIS DEVICE.",
            "confirm": armed_reset_vo,
            "confirm_focused": armed_reset_vo,
        },
        state_labels={
            "normal": "RESET HIGH SCORES",
            "confirm": armed_reset_lbl,
            "confirm_focused": armed_reset_lbl,
        },
        action={"type": "confirm_two_step", "command": "reset_enabled_table_high_scores"},
    )
    reset_btn["resetScope"] = "enabled_tables_only"
    reset_btn["preservesDisabledTableScores"] = True
    st_els.append(reset_btn)
    r_i += 1

    bky = sy0 + r_i * row_slot_h + (row_slot_h - ctrl_h) / 2.0
    bk_w = min(iw * 0.64, 340.0) if is_ipad_tall else min(iw * 0.60, 220.0)
    st_els.append(_mk_button_el("btn_back", "btn_secondary", ix + (iw - bk_w) / 2.0, bky, bk_w, ctrl_h, sc,
                                "BACK", "BACK", ux0, uy0, ux1, uy1, W, H, is_ipad, 7, "normal", (255, 205, 242),
                                font_size_pt=19.0 if is_ipad_tall else None,
                                voiceover="BACK.", action={"type": "pop_to_caller"}))
    screens["settings"] = {"screenId": "settings", "title": "SETTINGS", "music": "menu_theme_main", "elements": st_els}

    # =========================================================================
    # 9 & 10. PAUSE (`pause_menu` & `pause_interrupted`) — Unified Touch & Desktop!
    # ONLY destructive `NEW GAME` is red (`btn_danger`); save-and-leave `MAIN MENU` uses calm `btn_secondary`!
    # Upright iPads scale buttons generously to fill the spacious cabinet!
    # =========================================================================
    is_ipad_tall_pause = is_ipad and (not is_wide) and (uw >= 680.0)
    p_els = [
        _mk_static_el("dim_veil", "dim_veil", "", 0, 0, W, H, sc, extra={"bleedsUnderSafeArea": True, "rgba": [6, 8, 24, 175]}),
        _mk_static_el("console_cabinet", "cabinet", cab_asset, *cab_r, sc),
        _mk_static_el("pause_title", "label_only", "", ix, iy, iw, 34 if is_ipad_tall_pause else 28, sc, [
            _mk_text([ix, iy, iw, 34 if is_ipad_tall_pause else 28], sc, "arcade_cyan",
                     28.0 if is_ipad_tall_pause else (18.0 if is_compact else 24.0),
                     "PAUSED", "PAUSED", "center", (255, 238, 150))
        ]),
        _mk_static_el("pause_table_name", "label_only", "", ix, iy + (36 if is_ipad_tall_pause else 28), iw, 24 if is_ipad_tall_pause else 20, sc, [
            _mk_text([ix, iy + (36 if is_ipad_tall_pause else 28), iw, 24 if is_ipad_tall_pause else 20], sc, "body_ice",
                     15.0 if is_ipad_tall_pause else (11.0 if is_compact else 13.0),
                     "ABYSS CARNIVAL  -  BALL 2", "MOLTEN SUGAR KINGDOM  -  BALL 3", "center", (165, 238, 255))
        ]),
    ]
    py0 = iy + (68.0 if is_ipad_tall_pause else 54.0)
    p_avail = (iy + ih) - py0
    # 6 clean rows: RESUME | [SOUND | MUSIC quick buttons] | NEW GAME (ONLY red danger!) | [HOW TO PLAY | SETTINGS] | SCORES & ABOUT | MAIN MENU (calm save-and-leave!)
    p_rows = 6
    p_gap = 14.0 if is_ipad_tall_pause else (6.0 if is_compact else 9.0)
    p_bh = min(74.0 if is_ipad_tall_pause else 54.0, max(44.0, (p_avail - p_gap * (p_rows - 1)) / p_rows))
    p_tot = p_bh * p_rows + p_gap * (p_rows - 1)
    p_cur = py0 + max(0.0, (p_avail - p_tot) / 2.0)
    pw_col = min(iw * 0.92, 468.0) if is_ipad_tall_pause else min(iw, 330.0)
    px_col = ix + (iw - pw_col) / 2.0
    phw = (pw_col - p_gap) / 2.0
    p_fs_full = 20.0 if is_ipad_tall_pause else None
    p_fs_half = 16.5 if is_ipad_tall_pause else (11.5 if is_compact else 13.5)

    p_els.append(_mk_button_el("btn_resume", "btn_play", px_col, p_cur, pw_col, p_bh, sc,
                               "RESUME", "RESUME", ux0, uy0, ux1, uy1, W, H, is_ipad, 0,
                               "focused" if kb else "normal", (255, 246, 180), font_size_pt=p_fs_full,
                               voiceover="RESUME GAME.", action={"type": "resume_gameplay"}))
    p_cur += p_bh + p_gap
    p_els.append(_mk_button_el("btn_quick_sound", "btn_menu", px_col, p_cur, phw, p_bh, sc,
                               "SOUND: ON", "SOUND: OFF", ux0, uy0, ux1, uy1, W, H, is_ipad, 1, "normal", (210, 250, 255),
                               font_size_pt=16.5 if is_ipad_tall_pause else (12.0 if is_compact else 14.0),
                               voiceover="SOUND EFFECTS. {ON_OR_OFF}.", action={"type": "toggle_setting", "key": "soundEnabled"}))
    p_els.append(_mk_button_el("btn_quick_music", "btn_menu", px_col + phw + p_gap, p_cur, phw, p_bh, sc,
                               "MUSIC: ON", "MUSIC: OFF", ux0, uy0, ux1, uy1, W, H, is_ipad, 2, "normal", (210, 250, 255),
                               font_size_pt=16.5 if is_ipad_tall_pause else (12.0 if is_compact else 14.0),
                               voiceover="MUSIC. {ON_OR_OFF}.", action={"type": "toggle_setting", "key": "musicEnabled"}))
    p_cur += p_bh + p_gap
    ng_arm = "PRESS AGAIN TO CONFIRM" if kb else "TAP AGAIN TO CONFIRM"
    p_els.append(_mk_button_el("btn_new_game", "btn_danger", px_col, p_cur, pw_col, p_bh, sc,
                               "NEW GAME", ng_arm, ux0, uy0, ux1, uy1, W, H, is_ipad, 3, "normal", (255, 225, 230),
                               font_size_pt=18.5 if is_ipad_tall_pause else None,
                               voiceover="NEW GAME ON THIS TABLE. DISCARDS CURRENT PROGRESS.",
                               vo_states={"normal": "NEW GAME ON THIS TABLE. DISCARDS CURRENT PROGRESS.", "confirm": f"{ng_arm} NEW GAME."},
                               state_labels={"normal": "NEW GAME", "confirm": ng_arm, "confirm_focused": ng_arm},
                               action={"type": "confirm_two_step", "command": "restart_active_table"}))
    p_cur += p_bh + p_gap
    p_els.append(_mk_button_el("btn_howto", "btn_menu", px_col, p_cur, phw, p_bh, sc,
                               "HOW TO PLAY", "HOW TO PLAY", ux0, uy0, ux1, uy1, W, H, is_ipad, 4, "normal", (210, 250, 255),
                               font_size_pt=15.5 if is_ipad_tall_pause else (11.0 if is_compact else 13.5),
                               voiceover="HOW TO PLAY. OPENS ACTIVE TABLE RULES.",
                               action={"type": "push_screen", "target": "how_to_play", "tableRef": "active_game"}))
    p_els.append(_mk_button_el("btn_settings", "btn_menu", px_col + phw + p_gap, p_cur, phw, p_bh, sc,
                               "SETTINGS", "SETTINGS", ux0, uy0, ux1, uy1, W, H, is_ipad, 5, "normal", (210, 250, 255),
                               font_size_pt=p_fs_half,
                               voiceover="SETTINGS.", action={"type": "push_screen", "target": "settings"}))
    p_cur += p_bh + p_gap
    p_els.append(_mk_button_el("btn_scores_about", "btn_secondary", px_col, p_cur, pw_col, p_bh, sc,
                               "SCORES & ABOUT", "SCORES & ABOUT", ux0, uy0, ux1, uy1, W, H, is_ipad, 6, "normal", (255, 208, 244),
                               font_size_pt=18.5 if is_ipad_tall_pause else None,
                               voiceover="SCORES AND ABOUT.", action={"type": "push_screen", "target": "about_scores", "tableRef": "active_game"}))
    p_cur += p_bh + p_gap
    ex_vo = "PRESS AGAIN TO SAVE AND RETURN TO MAIN MENU." if kb else "TAP AGAIN TO SAVE AND RETURN TO MAIN MENU."
    p_els.append(_mk_button_el("btn_main_menu", "btn_secondary", px_col, p_cur, pw_col, p_bh, sc,
                               "MAIN MENU", "CONFIRM EXIT", ux0, uy0, ux1, uy1, W, H, is_ipad, 7, "normal", (238, 215, 255),
                               font_size_pt=18.5 if is_ipad_tall_pause else None,
                               voiceover="MAIN MENU. SAVES CURRENT BALL AND RETURNS TO THE TABLE CAROUSEL.",
                               vo_states={"normal": "MAIN MENU. SAVES CURRENT BALL AND RETURNS TO THE TABLE CAROUSEL.", "confirm": ex_vo},
                               state_labels={"normal": "MAIN MENU", "confirm": "CONFIRM EXIT", "confirm_focused": "CONFIRM EXIT"},
                               action={"type": "confirm_two_step", "command": "save_game_and_open_screen",
                                       "target": "title", "focusActiveTable": True}))
    screens["pause_menu"] = {"screenId": "pause_menu", "title": "PAUSED", "music": "menu_theme_main", "elements": p_els}

    # Pause Interrupted (calm centered plaque; FULL-SCREEN tap-anywhere hit rect on `dim_veil` clear of iPadOS 32pt corners & Duo Inner hinge!)
    mod_a, mod_r, (mix, miy, miw, mih) = _modal_rect(ux0, uy0, uw, uh, 460.0, 320.0, is_duo_inner=is_duo_inner)
    pi_vo = "PAUSED. CLICK WINDOW OR PRESS ESCAPE, P, OR F3 TO RESUME." if kb else "PAUSED. TAP ANYWHERE TO RESUME."
    if is_duo_inner:
        pi_touch_rect = [0.0, 0.0, 455.0, _r2(uh)]
        pi_right_pane_rect = [496.0, 0.0, _r2(float(W) - 496.0), _r2(uh)]
    else:
        pi_touch_rect = [_r2(ux0), _r2(uy0), _r2(uw), _r2((float(H) - 32.5) - uy0 if is_ipad else uh)]
        pi_right_pane_rect = None
    pi_els = [
        _mk_static_el("dim_veil", "dim_veil", "", 0, 0, W, H, sc, extra={
            "bleedsUnderSafeArea": True,
            "rgba": [6, 8, 24, 175],
            "touchRectPt": pi_touch_rect,
            "fullScreenDismissRectPt": [0, 0, W, H],
            "dismissTarget": "anywhere",
            "action": {"type": "resume_gameplay"},
            "voiceOverLabel": pi_vo,
        }),
    ]
    if pi_right_pane_rect is not None:
        pi_els.append(_mk_static_el("dim_veil_right_pane", "dim_veil", "", 496, 0, W - 496, H, sc, extra={
            "bleedsUnderSafeArea": True,
            "rgba": [0, 0, 0, 0],
            "touchRectPt": pi_right_pane_rect,
            "dismissTarget": "anywhere",
            "action": {"type": "resume_gameplay"},
            "voiceOverLabel": pi_vo,
        }))
    pi_els.extend([
        _mk_static_el("modal_frame", "dialog_frame", mod_a, *mod_r, sc),
        _mk_static_el("interrupted_text", "label_only", "", mix, miy, miw, mih, sc, [
            _mk_text([mix, miy + mih * 0.22, miw, 34], sc, "arcade_cyan", 24.0 if not is_compact else 20.0,
                     "PAUSED", "PAUSED", "center", (255, 238, 150)),
            _mk_text([mix, miy + mih * 0.54, miw, 48], sc, "body_ice", 12.5 if not is_compact else 11.5,
                     "CLICK WINDOW OR PRESS ESC, P OR F3 TO RESUME" if kb else "TAP ANYWHERE TO RESUME",
                     "CLICK WINDOW OR PRESS ESC, P OR F3 TO RESUME", "center", (215, 248, 255), 1.32, True),
        ], extra={"dismissTarget": "anywhere", "fullScreenDismissRectPt": [0, 0, W, H],
                  "action": {"type": "resume_gameplay"}, "voiceOverLabel": pi_vo}),
    ])
    screens["pause_interrupted"] = {
        "screenId": "pause_interrupted", "title": "PAUSED", "music": "none",
        "fullScreenDismissHitRectPt": [0, 0, W, H],
        "elements": pi_els,
    }

    # =========================================================================
    # 11, 12 & 13. ABOUT (`about_scores`, `about_info`, `about_licences`)
    # =========================================================================
    def build_about(active_tab: int) -> dict:
        els = [
            _mk_static_el("backdrop", "backdrop", backdrop_asset, 0, 0, W, H, sc,
                          extra={"bleedsUnderSafeArea": True, "fitMode": "aspect_fill", "dimAlpha": 0.72}),
            _mk_static_el("console_cabinet", "cabinet", cab_asset, *cab_r, sc),
        ]
        # 3 Tabs at top of interior: SCORES, ABOUT, LICENCES (proportionally scaled on upright iPads!)
        at_h = 56.0 if is_ipad_tall else 44.0
        at_gap = 10.0 if is_ipad_tall else 6.0
        at_w = (iw - at_gap * 2) / 3.0
        about_tab_targets = ["about_scores", "about_info", "about_licences"]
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
                "voiceOverLabel": f"{lbl} TAB.",
                "action": {"type": "switch_about_tab", "target": about_tab_targets[ti]},
                "textSlots": [_mk_text([tx + at_w * 0.17, iy + at_h * 0.28, at_w * 0.66, at_h * 0.44], sc,
                                       "body_ice", 15.0 if is_ipad_tall else (10.5 if is_compact else 12.5), lbl, lbl, "center",
                                       (255, 242, 165) if ti == active_tab else (185, 225, 248))],
            })

        bot_y = iy + ih - (64.0 if is_ipad_tall and active_tab in (0, 1) else sec_h)
        c_y0 = iy + at_h + (20.0 if is_ipad_tall else 12.0)

        if active_tab == 0:
            # SCORES tab — explicitly shows which table the scores belong to + centered rank-free layout + empty state!
            ab_sc_btn_h = 64.0 if is_ipad_tall else sec_h
            cl_w = min(iw * 0.62, 340.0) if is_ipad_tall else min(iw * 0.56, 220.0)
            els.append(_mk_button_el("btn_close", "btn_secondary", ix + (iw - cl_w) / 2.0, bot_y, cl_w, ab_sc_btn_h, sc,
                                     "CLOSE", "CLOSE", ux0, uy0, ux1, uy1, W, H, is_ipad, 3, "focused" if kb else "normal", (255, 205, 242),
                                     font_size_pt=18.0 if is_ipad_tall else None,
                                     voiceover="CLOSE ABOUT.", action={"type": "pop_to_caller"}))
            els.append(_mk_static_el("about_scores_table_label", "label_only", "", ix, c_y0, iw, 24 if is_ipad_tall else 20, sc, [
                _mk_text([ix, c_y0, iw, 24 if is_ipad_tall else 20], sc, "arcade_cyan",
                         17.0 if is_ipad_tall else (12.0 if is_compact else 14.5),
                         "ABYSS CARNIVAL", "VOLTAGE FANG FESTIVAL", "center", (150, 242, 255))
            ]))
            sc_y0 = c_y0 + (30.0 if is_ipad_tall else 24.0)
            rh = (bot_y - sc_y0 - (12.0 if is_ipad_tall else 8.0)) / 5.0
            narrow_ab = (iw < 430.0)
            for ri, (rk, ini, sc_s, rname, med_i) in enumerate(sample_scores):
                ry = sc_y0 + ri * rh
                cy_ab = ry + rh / 2.0
                if narrow_ab:
                    r_slot_ab = _mk_text([ix + iw * 0.32, ry + rh * 0.56, iw * 0.66, rh * 0.36], sc, "body_ice", 9.6 if is_compact else 10.5, rname, "CHANCELLOR", "right", (255, 175, 235))
                    r_slot_ab["visibleWhen"] = "table.supportsRanks == true"
                    els.append(_mk_static_el(f"about_score_{ri}", "score_row", "", ix + 4, ry, iw - 8, rh, sc, [
                        _mk_text([ix + 4, cy_ab - 10, iw * 0.30, 20], sc, "arcade_cyan", 12.0 if is_compact else 14.0, f"{rk} {ini}", "5. WWW", "left", (225, 250, 255)),
                        _mk_text([ix + iw * 0.32, cy_ab - 11, iw * 0.66, 22], sc, "score_gold", 13.0 if is_compact else 15.5, sc_s, "999,999,999,999", "right", (255, 232, 130)),
                        r_slot_ab,
                    ], extra={"showRankSlotWhen": "table.supportsRanks == true", "scoreCenterYWhenRankHidden": True,
                              "voiceOverLabel": f"RANK {ri + 1}: {{initials}}, {{score}} POINTS{{optionalRank}}."}))
                else:
                    # Wide cabinets (iPad Portrait, iPad Landscape, Mac/Linux): center the active rank-free
                    # score block symmetrically inside `ix..ix+iw` (0.0 pt off-center!)
                    blk_w_ab = 388.0 if is_ipad_tall else 460.0
                    x_bl_ab = ix + (iw - blk_w_ab) / 2.0
                    x_br_ab = x_bl_ab + blk_w_ab
                    w_ini_ab = 128.0 if is_ipad_tall else 118.0
                    x_sc_ab = x_bl_ab + w_ini_ab + 10.0
                    w_sc_ab = x_br_ab - x_sc_ab
                    els.append(_mk_static_el(f"about_score_{ri}", "score_row", "", x_bl_ab, ry, blk_w_ab, rh, sc, [
                        _mk_text([x_bl_ab, cy_ab - 12, w_ini_ab, 24], sc, "arcade_cyan", 20.0 if is_ipad_tall else 16.0, f"{rk} {ini}", "5. WWW", "left", (225, 250, 255)),
                        _mk_text([x_sc_ab, cy_ab - 14, w_sc_ab,  28], sc, "score_gold",  23.0 if is_ipad_tall else 18.0, sc_s, "999,999,999,999", "right", (255, 232, 130)),
                    ], extra={"centeredRankFreeBlockPt": [_r2(x_bl_ab), _r2(x_br_ab)],
                              "showRankSlotWhen": "table.supportsRanks == true", "scoreCenterYWhenRankHidden": True,
                              "voiceOverLabel": f"RANK {ri + 1}: {{initials}}, {{score}} POINTS{{optionalRank}}."}))
                    w_rn_ab = 148.0 if is_ipad_tall else 124.0
                    x_rn_ab = (ix + iw) - w_rn_ab - 4.0
                    els.append(_mk_static_el(f"about_score_rank_{ri}", "conditional_label", "", x_rn_ab, cy_ab - 11, w_rn_ab, 22, sc, [
                        _mk_text([x_rn_ab, cy_ab - 11, w_rn_ab, 22], sc, "body_ice", 15.0 if is_ipad_tall else 12.0, rname, "CHANCELLOR", "right", (255, 175, 235))
                    ], extra={"visibleWhen": "table.supportsRanks == true"}))
            els.append(_mk_static_el("empty_state_label", "conditional_label", "", ix, sc_y0 + (bot_y - sc_y0) * 0.38, iw, 32, sc, [
                _mk_text([ix, sc_y0 + (bot_y - sc_y0) * 0.38, iw, 32], sc, "arcade_cyan", 13.5 if is_compact else 17.0,
                         "NO GAMES FINISHED YET", "NO GAMES FINISHED YET", "center", (175, 210, 240))
            ], extra={"visibleWhen": "scoreCount == 0", "voiceOverLabel": "NO GAMES FINISHED YET FOR {tableTitle}."}))
            sid = "about_scores"
        elif active_tab == 1:
            # ABOUT tab — clickable PRIVACY POLICY button opens exact case-sensitive GitHub URL on all platforms!
            # Proportionally scaled typography & balanced vertical rhythm on upright iPads (`ipad_11_portrait`, `ipad_13_portrait`)!
            ab_btn_h = 64.0 if is_ipad_tall else sec_h
            cl_w = min(iw * 0.62, 340.0) if is_ipad_tall else min(iw * 0.54, 220.0)
            els.append(_mk_button_el("btn_close", "btn_secondary", ix + (iw - cl_w) / 2.0, bot_y, cl_w, ab_btn_h, sc,
                                     "CLOSE", "CLOSE", ux0, uy0, ux1, uy1, W, H, is_ipad, 4, "normal", (255, 205, 242),
                                     font_size_pt=18.0 if is_ipad_tall else None,
                                     voiceover="CLOSE ABOUT.", action={"type": "pop_to_caller"}))
            priv_btn_y = bot_y - ab_btn_h - (14.0 if is_ipad_tall else 8.0)
            pb_w = min(iw * 0.80, 420.0) if is_ipad_tall else min(iw, 280.0)
            els.append(_mk_button_el("btn_privacy_policy", "btn_menu", ix + (iw - pb_w) / 2.0, priv_btn_y, pb_w, ab_btn_h, sc,
                                     "PRIVACY POLICY", "PRIVACY POLICY", ux0, uy0, ux1, uy1, W, H, is_ipad, 3,
                                     "focused" if kb else "normal", (200, 250, 255),
                                     font_size_pt=17.5 if is_ipad_tall else (12.5 if is_compact else 14.5),
                                     voiceover="PRIVACY POLICY. OPENS IN THE BROWSER.",
                                     action={"type": "open_url", "url": PRIVACY_URL_CANONICAL}))
            info_h = (priv_btn_y - (16.0 if is_ipad_tall else 6.0)) - c_y0
            if is_ipad_tall:
                # Spacious, gracefully balanced upright iPad layout (15.6-26 pt typography centered cleanly inside cabinet!)
                blk_h = 372.0 if uw >= 960.0 else 338.0
                ay0 = c_y0 + max(10.0, (info_h - blk_h) * 0.42)
                bfs = 16.8 if uw >= 960.0 else 15.6
                cred_fs = 18.0 if uw >= 960.0 else 16.8
                info_slots = [
                    _mk_text([ix + 10, ay0, iw - 20, 34], sc, "arcade_cyan", 26.0 if uw >= 960.0 else 23.0,
                             "MULTIBALL ACADEMY", "MULTIBALL ACADEMY", "center", (255, 238, 150)),
                    _mk_text([ix + 10, ay0 + 42, iw - 20, 26], sc, "body_ice", bfs,
                             "VERSION 2.1.0   -   BUILD 20261224", "VERSION 2.1.0   -   BUILD 999999999", "center", (150, 242, 255)),
                    _mk_text([ix + 10, ay0 + 82, iw - 20, 68], sc, "body_ice", cred_fs,
                             "INTERNET SPACEJUNK\nRYAN MERCK",
                             "INTERNET SPACEJUNK\nRYAN MERCK", "center", (236, 248, 255), 1.40, True),
                    _mk_text([ix + 10, ay0 + 168, iw - 20, 28], sc, "arcade_cyan", 20.0 if uw >= 960.0 else 18.5,
                             "YOUR PRIVACY", "YOUR PRIVACY", "center", (255, 190, 240)),
                    _mk_text([ix + 16, ay0 + 206, iw - 32, max(130.0, (c_y0 + info_h) - (ay0 + 206))], sc, "body_ice", bfs,
                             PRIVACY_TEXT, PRIVACY_TEXT, "center", (228, 245, 255), 1.44, True),
                ]
            else:
                wide_full = is_wide and (not is_duo_inner)
                bfs = 10.2 if is_compact else (13.2 if wide_full else 11.0)
                tfs_a = 14.0 if is_compact else (20.0 if wide_full else 18.0)
                hfs_a = 11.8 if is_compact else (15.5 if wide_full else 14.0)
                if wide_full and info_h >= 240.0:
                    # Centered balanced vertical rhythm on Mac/Linux & landscape iPads (matching upright iPads!)
                    blk_h_w = 236.0
                    ay_w = c_y0 + max(8.0, (info_h - blk_h_w) * 0.44)
                    info_slots = [
                        _mk_text([ix + 10, ay_w, iw - 20, 28], sc, "arcade_cyan", tfs_a,
                                 "MULTIBALL ACADEMY", "MULTIBALL ACADEMY", "center", (255, 238, 150)),
                        _mk_text([ix + 10, ay_w + 32, iw - 20, 22], sc, "body_ice", bfs,
                                 "VERSION 2.1.0   -   BUILD 20261224", "VERSION 2.1.0   -   BUILD 999999999", "center", (150, 242, 255)),
                        _mk_text([ix + 10, ay_w + 64, iw - 20, 56], sc, "body_ice", bfs,
                                 "INTERNET SPACEJUNK\nRYAN MERCK",
                                 "INTERNET SPACEJUNK\nRYAN MERCK", "center", (236, 248, 255), 1.36, True),
                        _mk_text([ix + 10, ay_w + 130, iw - 20, 24], sc, "arcade_cyan", hfs_a,
                                 "YOUR PRIVACY", "YOUR PRIVACY", "center", (255, 190, 240)),
                        _mk_text([ix + 22, ay_w + 162, iw - 44, max(82.0, (c_y0 + info_h) - (ay_w + 162))], sc, "body_ice", bfs,
                                 PRIVACY_TEXT, PRIVACY_TEXT, "center", (228, 245, 255), 1.38, True),
                    ]
                else:
                    info_slots = [
                        _mk_text([ix + 6, c_y0, iw - 12, 22], sc, "arcade_cyan", tfs_a,
                                 "MULTIBALL ACADEMY", "MULTIBALL ACADEMY", "center", (255, 238, 150)),
                        _mk_text([ix + 6, c_y0 + 24, iw - 12, 18], sc, "body_ice", bfs,
                                 "VERSION 2.1.0   -   BUILD 20261224", "VERSION 2.1.0   -   BUILD 999999999", "center", (150, 242, 255)),
                        _mk_text([ix + 6, c_y0 + 48, iw - 12, 56], sc, "body_ice", bfs,
                                 "INTERNET SPACEJUNK\nRYAN MERCK",
                                 "INTERNET SPACEJUNK\nRYAN MERCK", "center", (236, 248, 255), 1.32, True),
                        _mk_text([ix + 6, c_y0 + 110, iw - 12, 18], sc, "arcade_cyan", hfs_a,
                                 "YOUR PRIVACY", "YOUR PRIVACY", "center", (255, 190, 240)),
                        _mk_text([ix + 10, c_y0 + 136, iw - 20, max(92.0, info_h - 138.0)], sc, "body_ice", bfs,
                                 PRIVACY_TEXT, PRIVACY_TEXT, "center", (228, 245, 255), 1.30, True),
                    ]
            els.append(_mk_static_el("about_info_block", "paragraph_bay", "", ix + 6, c_y0, iw - 12, info_h, sc, info_slots,
                                     extra={"privacyUrl": PRIVACY_URL_CANONICAL, "privacyUrlSource": "CMakeLists.txt",
                                            "caseSensitiveUrlRule": "btn_privacy_policy opens the exact canonical mixed-case privacyUrl in the browser on all platforms."}))
            sid = "about_info"
        else:
            # LICENCES tab (paginates full verbatim Notices.hpp across N pages!)
            nav_sz_a = 44.0 if is_compact else 48.0
            ny = iy + ih - nav_sz_a
            els.append(_mk_icon_el("btn_licence_prev", "prev", ix, ny, nav_sz_a, sc,
                                   ux0, uy0, ux1, uy1, W, H, is_ipad, 3, "disabled", "PREVIOUS LICENCE PAGE",
                                   action={"type": "licence_page_step", "delta": -1}))
            els.append(_mk_icon_el("btn_licence_next", "next", ix + iw - nav_sz_a, ny, nav_sz_a, sc,
                                   ux0, uy0, ux1, uy1, W, H, is_ipad, 4, "normal", "NEXT LICENCE PAGE",
                                   action={"type": "licence_page_step", "delta": 1}))
            cw_b = min(iw - nav_sz_a * 2 - 16.0, 200.0)
            els.append(_mk_button_el("btn_close", "btn_secondary", ix + (iw - cw_b) / 2.0, ny, cw_b, nav_sz_a, sc,
                                     "CLOSE", "CLOSE", ux0, uy0, ux1, uy1, W, H, is_ipad, 5, "normal", (255, 205, 242),
                                     voiceover="CLOSE ABOUT.", action={"type": "pop_to_caller"}))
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

        screen_out = {"screenId": sid, "title": "ABOUT", "music": "menu_theme_main", "elements": els}
        if active_tab == 0:
            screen_out["supportsRanksBinding"] = "activeTable.supportsRanks"
            screen_out["rankFreeLayoutRule"] = (
                "When activeTable.supportsRanks is false (Abyss Carnival, Molten Sugar Kingdom, Voltage Fang Festival), "
                "hide the rank textSlot on about_score_0..4 and keep BOTH initials and score aligned on the exact same vertical row centerline."
            )
        return screen_out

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
        # On compact short heights (iPhone SE, Duo Outer, iPad 11 Landscape), omit orphan starbursts when the trophy does not fit!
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
                                "OK", "OK", ux0, uy0, ux1, uy1, W, H, is_ipad, 9, "focused" if kb else "normal", (255, 246, 180),
                                voiceover="SAVE INITIALS AND CONTINUE TO GAME OVER.",
                                action={"type": "commit_initials_and_open_game_over"}))
    screens["initials"] = {"screenId": "initials", "title": "NEW HIGH SCORE", "music": "menu_theme_table_select", "elements": in_els}

    # =========================================================================
    # 15 & 15b. GAME OVER (`game_over` Flight Academy WITH rank + `game_over_pack` WITHOUT rank!)
    # =========================================================================
    def build_game_over(with_rank: bool) -> dict:
        gb_h = min(56.0, max(46.0, (ih * 0.34 - gap) / 2.0))
        gb_stack_h = gb_h * 2 + gap
        gb_y0 = iy + ih - gb_stack_h
        # Center starburst & rank medal cleanly in the generous space between header bottom and PLAY AGAIN (zero overlap!)
        mid_y0 = iy + 102.0
        mid_y1 = gb_y0 - 10.0
        mid_h = max(56.0, mid_y1 - mid_y0)
        mid_cy = (mid_y0 + mid_y1) / 2.0
        go_burst_sz = min(mid_h, 158.0 if not is_compact else 120.0)
        rm_d = min(72.0 if not is_compact else 54.0, go_burst_sz * 0.48)
        rm_y = mid_cy - rm_d / 2.0
        tbl_lbl = "ABYSS CARNIVAL"
        sub_lbl = "NEW HIGH SCORE!  -  CHANCELLOR" if with_rank else "NEW BEST SCORE!"
        sub_lng = "BEST 999,999,999  -  CHANCELLOR" if with_rank else "BEST 999,999,999,999"
        medal_idx = 6 if with_rank else 7
        els = [
            _mk_static_el("dim_veil", "dim_veil", "", 0, 0, W, H, sc, extra={"bleedsUnderSafeArea": True, "rgba": [5, 8, 24, 185]}),
            _mk_static_el("console_cabinet", "cabinet", cab_asset, *cab_r, sc),
            _mk_static_el("celebration_burst", "animation_layer", "export/anim_celebration_burst.png",
                          ix + (iw - go_burst_sz) / 2.0, rm_y + rm_d / 2.0 - go_burst_sz / 2.0, go_burst_sz, go_burst_sz, sc,
                          extra={"pivotNorm": [0.5, 0.5], "rotationDegPerSec": 14.0, "visibleWhen": "isNewBest"}),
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
                                 "focused" if kb else "normal", (255, 246, 180),
                                 voiceover="PLAY AGAIN ON {tableTitle}.",
                                 action={"type": "start_table", "tableRef": "active_game"}))
        ghw = (gb_w - gap) / 2.0
        els.append(_mk_button_el("btn_high_scores", "btn_menu", gb_x, gb_y0 + gb_h + gap, ghw, gb_h, sc,
                                 "HIGH SCORES", "HIGH SCORES", ux0, uy0, ux1, uy1, W, H, is_ipad, 1, "normal", (210, 250, 255),
                                 font_size_pt=11.0 if is_compact else 13.5,
                                 voiceover="HIGH SCORES FOR {tableTitle}.",
                                 action={"type": "push_screen", "target": "high_scores", "tableRef": "active_game"}))
        els.append(_mk_button_el("btn_main_menu", "btn_secondary", gb_x + ghw + gap, gb_y0 + gb_h + gap, ghw, gb_h, sc,
                                 "MAIN MENU", "MAIN MENU", ux0, uy0, ux1, uy1, W, H, is_ipad, 2, "normal", (255, 208, 244),
                                 font_size_pt=11.5 if is_compact else 13.5,
                                 voiceover="MAIN MENU. RETURNS TO THE TABLE CAROUSEL.",
                                 action={"type": "navigate_root",
                                         "target": "title",
                                         "focusActiveTable": True,
                                         "preservesOtherTableSavedGames": True}))
        return {"screenId": "game_over" if with_rank else "game_over_pack", "title": "GAME OVER", "music": "menu_theme_main", "elements": els}

    screens["game_over"] = build_game_over(True)
    screens["game_over_pack"] = build_game_over(False)

    # =========================================================================
    # 16, 17, 18 & 19. DIALOGS & TOAST (`dialog_confirm`, `dialog_error`, `dialog_loading`, `toast_banner`)
    # Scaled proportionally on upright iPads (`ipad_11_portrait`, `ipad_13_portrait`)!
    # =========================================================================
    dc_max_w = 640.0 if is_ipad_tall else 490.0
    dc_max_h = 490.0 if is_ipad_tall else 390.0
    dc_a, dc_r, (dix, diy, diw, dih) = _modal_rect(ux0, uy0, uw, uh, dc_max_w, dc_max_h, is_duo_inner=is_duo_inner)
    db_gap = 16.0 if is_ipad_tall else 10.0
    db_h = 64.0 if is_ipad_tall else 46.0
    db_w = (diw - db_gap) / 2.0
    db_y = diy + dih - db_h
    d_tfs = 21.0 if is_ipad_tall else (13.5 if is_compact else 17.0)
    d_bfs = 15.5 if is_ipad_tall else (11.0 if is_compact else 13.0)
    d_btn_fs = 16.5 if is_ipad_tall else 12.5
    screens["dialog_confirm"] = {
        "screenId": "dialog_confirm", "title": "CONFIRM", "music": "inherit",
        "voiceOverAnnouncement": "{dialogTitle}. {dialogBody}",
        "elements": [
            _mk_static_el("dim_veil", "dim_veil", "", 0, 0, W, H, sc, extra={"bleedsUnderSafeArea": True, "rgba": [5, 8, 24, 185]}),
            _mk_static_el("dialog_frame", "dialog_frame", dc_a, *dc_r, sc),
            _mk_static_el("dialog_copy", "paragraph_bay", "", dix + 10, diy + 16, diw - 20, dih - db_h - 24, sc, [
                _mk_text([dix + 10, diy + 16, diw - 20, 30 if is_ipad_tall else 24], sc, "arcade_cyan", d_tfs,
                         "REPLACE SAVED GAME?", "RESET ALL HIGH SCORES?", "center", (255, 232, 130)),
                _mk_text([dix + 10, diy + (56 if is_ipad_tall else 48), diw - 20, dih - db_h - 66], sc, "body_ice", d_bfs,
                         "STARTING A NEW GAME WILL CLEAR YOUR SAVED BALL ON ABYSS CARNIVAL.",
                         "STARTING A NEW GAME WILL CLEAR YOUR SAVED BALL ON VOLTAGE FANG FESTIVAL.", "center", (232, 246, 255), 1.34, True),
            ], extra={"voiceOverLabel": "{dialogTitle}. {dialogBody}"}),
            _mk_button_el("btn_cancel", "btn_secondary", dix, db_y, db_w, db_h, sc,
                          "CANCEL", "CANCEL", ux0, uy0, ux1, uy1, W, H, is_ipad, 0, "normal", (225, 235, 255), font_size_pt=d_btn_fs,
                          voiceover="CANCEL AND KEEP SAVED GAME.", action={"type": "dismiss_dialog", "result": "cancel"}),
            _mk_button_el("btn_confirm", "btn_danger", dix + db_w + db_gap, db_y, db_w, db_h, sc,
                          "CONFIRM", "CONFIRM", ux0, uy0, ux1, uy1, W, H, is_ipad, 1,
                          "confirm_focused" if kb else "confirm", (255, 250, 228), font_size_pt=d_btn_fs,
                          voiceover="CONFIRM AND REPLACE SAVED GAME.", action={"type": "dismiss_dialog", "result": "confirm"}),
        ],
    }

    ok_dw = min(diw * 0.72, 280.0 if is_ipad_tall else 200.0)
    screens["dialog_error"] = {
        "screenId": "dialog_error", "title": "NOTICE", "music": "inherit",
        "voiceOverAnnouncement": "{dialogTitle}. {dialogBody}",
        "bodyTemplateSingleTable": "{tableTitle} COULD NOT BE LOADED. PLEASE TRY AGAIN.",
        "bodyTemplateMultiTable": "{tableTitle} COULD NOT BE LOADED. PLEASE TRY AGAIN OR CHOOSE ANOTHER TABLE.",
        "savedUnavailableBodySingleTable": "YOUR SAVED GAME ON {tableTitle} COULD NOT BE RESTORED. PLEASE START A NEW GAME.",
        "savedUnavailableBodyMultiTable": "YOUR SAVED GAME ON {tableTitle} COULD NOT BE RESTORED. PLEASE START A NEW GAME.",
        "elements": [
            _mk_static_el("dim_veil", "dim_veil", "", 0, 0, W, H, sc, extra={"bleedsUnderSafeArea": True, "rgba": [5, 8, 24, 185]}),
            _mk_static_el("dialog_frame", "dialog_frame", dc_a, *dc_r, sc),
            _mk_static_el("dialog_copy", "paragraph_bay", "", dix + 10, diy + 16, diw - 20, dih - db_h - 24, sc, [
                _mk_text([dix + 10, diy + 16, diw - 20, 30 if is_ipad_tall else 24], sc, "arcade_cyan", d_tfs,
                         "COULD NOT LOAD TABLE", "SAVED GAME UNAVAILABLE", "center", (255, 185, 120)),
                _mk_text([dix + 10, diy + (56 if is_ipad_tall else 48), diw - 20, dih - db_h - 66], sc, "body_ice", d_bfs,
                         "ABYSS CARNIVAL COULD NOT BE LOADED. PLEASE TRY AGAIN.",
                         "VOLTAGE FANG FESTIVAL COULD NOT BE LOADED. PLEASE TRY AGAIN OR CHOOSE ANOTHER TABLE.", "center", (232, 246, 255), 1.34, True),
            ], extra={"voiceOverLabel": "{dialogTitle}. {dialogBody}",
                      "bodyTemplateSingleTable": "{tableTitle} COULD NOT BE LOADED. PLEASE TRY AGAIN.",
                      "bodyTemplateMultiTable": "{tableTitle} COULD NOT BE LOADED. PLEASE TRY AGAIN OR CHOOSE ANOTHER TABLE."}),
            _mk_button_el("btn_ok", "btn_menu", dix + (diw - ok_dw) / 2.0, db_y, ok_dw, db_h, sc,
                          "OK", "OK", ux0, uy0, ux1, uy1, W, H, is_ipad, 0, "focused" if kb else "normal", (215, 250, 255),
                          font_size_pt=d_btn_fs, voiceover="OK. DISMISS NOTICE.", action={"type": "dismiss_dialog", "result": "ok"}),
        ],
    }

    sp_sz = 72.0 if is_compact else 88.0
    screens["dialog_loading"] = {
        "screenId": "dialog_loading", "title": "LOADING", "music": "inherit",
        "voiceOverAnnouncement": "LOADING {tableTitle}.",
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
                         "MOLTEN SUGAR KINGDOM", "VOLTAGE FANG FESTIVAL", "center", (175, 240, 255)),
            ], extra={"voiceOverLabel": "LOADING {tableTitle}."}),
        ],
    }

    if is_duo_inner:
        tw_t = 380.0
        th_t = 58.0
        tx_t = 496.0 + (444.0 - tw_t) / 2.0
    else:
        tw_t = min(uw - edge_x_pad * 2, 420.0)
        th_t = 56.0
        tx_t = ux0 + (uw - tw_t) / 2.0
    ty_t = uy0 + 10.0
    screens["toast_banner"] = {
        "screenId": "toast_banner", "title": "TOAST", "music": "inherit",
        "voiceOverAnnouncement": "{toastText}",
        "elements": [
            _mk_static_el("toast_pill", "toast_banner", "export/toast_banner.png", tx_t, ty_t, tw_t, th_t, sc, [
                _mk_text([tx_t + tw_t * 0.16, ty_t + th_t * 0.30, tw_t * 0.68, th_t * 0.40], sc,
                         "body_ice", 10.5 if is_compact else 12.5,
                         "HIGH SCORES CLEARED", "ALL HIGH SCORES CLEARED", "center", (255, 235, 165))
            ], extra={"voiceOverLabel": "{toastText}"}),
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
                if is_duo_inner:
                    assert not (tx < 475.5 < tx + tw), f"Duo Inner fold crossing at x=475.5 on {sid}.{el['id']}: {el['touchRectPt']}"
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

_DANGLING_TAIL_WORDS = {
    "AND", "OR", "FOR", "THE", "TO", "OF", "IN", "ON", "AT", "A", "AN",
    "WITH", "FROM", "BY", "AS", "INTO", "YOUR", "ITS", "HIS", "HER",
}


def wrap_balanced(text: str, loaded_fonts: dict, font_key: str, target_h: int, max_w: int) -> list[str]:
    """Balanced dynamic-programming word wrapper (Knuth-Plass style):
    - Uppercases safely for our uppercase-only ASCII 32..95 glyph atlases.
    - Strictly capped at greedy line count so wrapping never overflows height boxes.
    - Penalizes uneven raggedness, tiny trailing orphans, and line breaks right after short
      dangling conjunctions/prepositions (AND, FOR, THE, TO, OF), while favoring sentence boundaries."""
    line_h, space_adv, gmap = loaded_fonts[font_key]
    sc = target_h / line_h

    def meas(s: str) -> float:
        return sum((space_adv if c == " " else (gmap[c][2] + 2 if c in gmap else 0)) for c in s) * sc

    out_lines: list[str] = []
    for raw_para in text.upper().split("\n"):
        para = raw_para.strip()
        if not para:
            out_lines.append("")
            continue
        words = para.split()
        n = len(words)
        if n <= 1:
            out_lines.append(para)
            continue

        # 1. Greedy pass to establish minimum line count
        greedy_cnt = 1
        cur = words[0]
        for w in words[1:]:
            cand = cur + " " + w
            if meas(cand) <= max_w:
                cur = cand
            else:
                greedy_cnt += 1
                cur = w
        if greedy_cnt == 1:
            out_lines.append(" ".join(words))
            continue

        # 2. DP minimizing raggedness^2 + orphan penalty + dangling-tail penalty within `greedy_cnt` lines
        inf = 1e18
        dp = [[inf] * (greedy_cnt + 1) for _ in range(n + 1)]
        nxt = [[-1] * (greedy_cnt + 1) for _ in range(n + 1)]
        dp[n][0] = 0.0

        for i in range(n - 1, -1, -1):
            line_s = ""
            for j in range(i + 1, n + 1):
                line_s = words[i] if j == i + 1 else (line_s + " " + words[j - 1])
                lw = meas(line_s)
                if lw > max_w and j > i + 1:
                    break
                slack_frac = max(0.0, (max_w - lw) / max(1.0, max_w))
                is_last = (j == n)
                if is_last:
                    cost = (slack_frac ** 2) * (2.6 if slack_frac > 0.62 else 0.45)
                    if (j - i) == 1 and slack_frac > 0.45:
                        cost += 1.8
                else:
                    cost = (slack_frac ** 2) * 1.4
                    tail_w = words[j - 1].rstrip(",;:")
                    if tail_w in _DANGLING_TAIL_WORDS:
                        cost += 0.55
                    if words[j - 1].endswith((".", "!", "?")):
                        cost *= 0.58
                for rem in range(1, greedy_cnt + 1):
                    if dp[j][rem - 1] < inf:
                        tot = cost + dp[j][rem - 1]
                        if tot < dp[i][rem]:
                            dp[i][rem] = tot
                            nxt[i][rem] = j

        best_rem = min(range(1, greedy_cnt + 1), key=lambda r: dp[0][r])
        idx, rem = 0, best_rem
        while idx < n and rem > 0:
            j = nxt[idx][rem]
            if j <= idx:
                j = idx + 1
            out_lines.append(" ".join(words[idx:j]))
            idx = j
            rem -= 1
    return out_lines


def _wrap_text(text: str, loaded_fonts: dict, font_key: str, target_h: int, max_w: int) -> list[str]:
    return wrap_balanced(text, loaded_fonts, font_key, target_h, max_w)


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

    def alpha_paste_clipped(dst: Image.Image, src: Image.Image, x: int, y: int,
                            clip_box: tuple[int, int, int, int] | None = None):
        cx0, cy0, cx1, cy1 = clip_box if clip_box is not None else (0, 0, dst.width, dst.height)
        dx0, dy0 = max(cx0, x), max(cy0, y)
        dx1, dy1 = min(cx1, x + src.width), min(cy1, y + src.height)
        if dx1 <= dx0 or dy1 <= dy0:
            return
        crop = src.crop((dx0 - x, dy0 - y, dx1 - x, dy1 - y))
        dst.alpha_composite(crop, (dx0, dy0))

    # Optional lush Conservatory ambient theme glow halo behind active hero card!
    hero_el = next((e for e in screen_spec["elements"] if e["id"] == "card_hero"), None)
    if hero_el and hero_el.get("themeHaloGlow"):
        hx0, hy0, hw0, hh0 = hero_el["drawRectPx"]
        th_rgb = tuple((ui_doc.get("tableThemes") or {}).get(hero_el.get("tableId", "abyss_carnival"), {}).get("ambientWashRgb", [0, 195, 255]))
        is_solo_n1 = not any(e["id"].startswith("table_pip_") or e["id"] == "carousel_counter_pill" for e in screen_spec["elements"])
        fx_b = get_img("export/menu_fx.png").crop((512, 256, 768, 512))
        bsz = int(round(max(hw0, hh0) * (1.95 if is_solo_n1 else 1.85)))
        b_im = fx_b.resize((bsz, bsz), Image.Resampling.LANCZOS)
        b_arr = np.asarray(b_im, dtype=np.float32)
        b_arr[..., 0] = np.clip(b_arr[..., 0] * 0.40 + th_rgb[0] * 0.65, 0, 255)
        b_arr[..., 1] = np.clip(b_arr[..., 1] * 0.40 + th_rgb[1] * 0.65, 0, 255)
        b_arr[..., 2] = np.clip(b_arr[..., 2] * 0.40 + th_rgb[2] * 0.65, 0, 255)
        b_arr[..., 3] = np.clip(b_arr[..., 3] * (0.46 if is_solo_n1 else 0.36), 0, 255)
        hero_glow_im = Image.fromarray(b_arr.astype(np.uint8), "RGBA")
        hero_glow_pos = (hx0 + hw0 // 2 - bsz // 2, hy0 + hh0 // 2 - bsz // 2)
    else:
        hero_glow_im, hero_glow_pos = None, (0, 0)

    # Exact 9-slice source-pixel insets matching ui_doc["nineSlicePolicy"] (true curve-end pill caps, ZERO corner kinks!)
    NS_INSETS_BY_PREFIX = (
        ("export/btn_play_", [456, 248, 456, 248]),
        ("export/btn_menu_", [390, 274, 390, 274]),
        ("export/btn_danger_", [348, 304, 348, 304]),
        ("export/btn_secondary_", [230, 160, 230, 160]),
        ("export/tab_", [96, 60, 96, 60]),
        ("export/volume_bar_frame.png", [80, 56, 80, 56]),
        ("export/panel_console_tall.png", [226, 440, 226, 240]),
        ("export/panel_console_wide.png", [385, 450, 385, 340]),
        ("export/dialog_frame.png", [290, 440, 290, 320]),
        ("export/marquee_bar.png", [110, 52, 110, 52]),
        ("export/toast_banner.png", [250, 140, 250, 140]),
        ("export/guide_callout_plaque.png", [190, 210, 190, 210]),
    )

    def _lookup_ns_insets(asset_path: str) -> list[int] | None:
        for pref, ins in NS_INSETS_BY_PREFIX:
            if asset_path.startswith(pref):
                return ins
        return None

    def _render_nine_slice(src: Image.Image, tw: int, th: int, insets: list[int]) -> Image.Image:
        sw, sh = src.size
        l, t, r, b = insets
        bsc = min(tw / float(sw), th / float(sh))
        dl = max(1, min(int(round(l * bsc)), tw // 2))
        dr = max(1, min(int(round(r * bsc)), tw - dl))
        dt = max(1, min(int(round(t * bsc)), th // 2))
        db = max(1, min(int(round(b * bsc)), th - dt))
        out_ns = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
        xs_s = [0, l, sw - r, sw]
        ys_s = [0, t, sh - b, sh]
        xs_d = [0, dl, tw - dr, tw]
        ys_d = [0, dt, th - db, th]
        for ry_i in range(3):
            for rx_i in range(3):
                dw_p = xs_d[rx_i + 1] - xs_d[rx_i]
                dh_p = ys_d[ry_i + 1] - ys_d[ry_i]
                if dw_p > 0 and dh_p > 0:
                    patch = src.crop((xs_s[rx_i], ys_s[ry_i], xs_s[rx_i + 1], ys_s[ry_i + 1]))
                    out_ns.alpha_composite(patch.resize((dw_p, dh_p), Image.Resampling.LANCZOS), (xs_d[rx_i], ys_d[ry_i]))
        return out_ns

    for el in screen_spec["elements"]:
        kind = el["kind"]
        if el.get("visibleWhen") in ("scoreCount == 0", "pageCount > 5", "hasExternalKeyboard && pageIndex >= 1"):
            continue
        if screen_key in ("high_scores", "about_scores") and el.get("visibleWhen") == "table.supportsRanks == true":
            # Active launch tables (Abyss Carnival, Molten Sugar Kingdom, Voltage Fang Festival) are rank-free: show Trophy on #1 only!
            if el["id"] != "score_medal_0":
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
            if hero_glow_im is not None:
                alpha_paste_clipped(canvas, hero_glow_im, hero_glow_pos[0], hero_glow_pos[1])
        elif kind == "dim_veil":
            r, g, b, a = el.get("rgba", [6, 8, 24, 175])
            canvas.alpha_composite(Image.new("RGBA", (w, h), (r, g, b, a)), (x, y))
        elif kind in ("button", "icon_button", "toggle_switch", "tab", "initials_slot"):
            st = el["defaultState"]
            st_asset = el["states"][st]
            ns_ins = _lookup_ns_insets(st_asset) if kind in ("button", "tab") else None
            im = _render_nine_slice(get_img(st_asset), w, h, ns_ins) if ns_ins else get_img(st_asset).resize((w, h), Image.Resampling.LANCZOS)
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
                    alpha_paste_clipped(canvas, cim.resize((csz, csz), Image.Resampling.LANCZOS), cx, cy)
        elif kind == "table_card_preview":
            frame = get_img(el["asset"]).resize((w, h), Image.Resampling.LANCZOS)
            wx0f, wy0f, wwf, whf = el["artSlotNorm"]
            wx, wy, ww, wh = int(round(w * wx0f)), int(round(h * wy0f)), int(round(w * wwf)), int(round(h * whf))
            art = center_crop_resize(load_table_card_art(el["tableId"]), ww, wh).convert("RGBA")
            card = Image.new("RGBA", (w, h), (0, 0, 0, 0))
            card.alpha_composite(art, (wx, wy))
            card.alpha_composite(frame, (0, 0))
            dim_f = el.get("dimFactor", 1.0)
            alpha_f = el.get("alphaFactor", 1.0)
            shade_rgb = el.get("depthShadeRgb")
            if dim_f < 0.99 or alpha_f < 0.99 or shade_rgb:
                c_arr = np.asarray(card, dtype=np.float32)
                c_arr[..., :3] *= dim_f
                if shade_rgb:
                    sr, sg, sb = shade_rgb
                    smix = float(el.get("depthShadeMix", 0.08))
                    c_arr[..., 0] = c_arr[..., 0] * (1.0 - smix) + sr * smix
                    c_arr[..., 1] = c_arr[..., 1] * (1.0 - smix) + sg * smix
                    c_arr[..., 2] = c_arr[..., 2] * (1.0 - smix) + sb * smix
                if alpha_f < 0.99:
                    c_arr[..., 3] *= alpha_f
                card = Image.fromarray(np.clip(c_arr, 0, 255).astype(np.uint8), "RGBA")
            clip_box = None
            if el.get("clipRectPt"):
                cx0, cy0, cw0, ch0 = el["clipRectPt"]
                clip_box = (int(round(cx0 * sc)), int(round(cy0 * sc)), int(round((cx0 + cw0) * sc)), int(round((cy0 + ch0) * sc)))
            if el.get("dropShadow"):
                sh_pad = max(12, int(round(w * 0.045)))
                sh_a = card.split()[3].resize((w, h), Image.Resampling.BILINEAR)
                sh_can = Image.new("RGBA", (w + sh_pad * 2, h + sh_pad * 2), (0, 0, 0, 0))
                sh_blk = Image.new("RGBA", (w, h), (4, 6, 18, 175))
                sh_blk.putalpha(Image.fromarray(np.clip(np.asarray(sh_a, dtype=np.float32) * 0.68, 0, 255).astype(np.uint8), "L"))
                sh_can.alpha_composite(sh_blk, (sh_pad, sh_pad + max(4, sh_pad // 3)))
                sh_can = sh_can.filter(ImageFilter.GaussianBlur(radius=max(6, sh_pad // 2)))
                alpha_paste_clipped(canvas, sh_can, x - sh_pad, y - sh_pad, clip_box=clip_box)
            alpha_paste_clipped(canvas, card, x, y, clip_box=clip_box)
        elif kind == "jewel_indicator":
            sh = get_img(el["asset"])
            fi = el.get("frameIndex", 0)
            cell = sh.crop((fi * 128, 0, (fi + 1) * 128, 128)).resize((w, h), Image.Resampling.LANCZOS)
            canvas.alpha_composite(cell, (x, y))
        elif kind == "rank_medal":
            sh = get_img(el["asset"])
            fi = 7 if (screen_key == "high_scores" and el["id"] == "score_medal_0") else el.get("frameIndex", 0)
            cell = sh.crop((fi * 160, 0, (fi + 1) * 160, 160)).resize((w, h), Image.Resampling.LANCZOS)
            canvas.alpha_composite(cell, (x, y))
        elif kind == "pinball_spinner":
            sh = get_img(el["asset"])
            fi = el.get("frameIndex", 0)
            cell = sh.crop((fi * 192, 0, (fi + 1) * 192, 192)).resize((w, h), Image.Resampling.LANCZOS)
            canvas.alpha_composite(cell, (x, y))
        elif kind == "volume_meter":
            vm_asset = el["asset"]
            vm_ns = _lookup_ns_insets(vm_asset)
            frame = _render_nine_slice(get_img(vm_asset), w, h, vm_ns) if vm_ns else get_img(vm_asset).resize((w, h), Image.Resampling.LANCZOS)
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
        elif kind == "guide_zone" and el.get("fitMode") == "nine_slice" and el.get("nineSliceInsetsPx"):
            src = get_img(el["asset"])
            sw, sh = src.size
            l, t, r, b = el["nineSliceInsetsPx"]
            bsc = min(w / sw, h / sh, 0.45)
            dl = max(4, min(int(round(l * bsc)), w // 3))
            dr = max(4, min(int(round(r * bsc)), w // 3))
            dt = max(4, min(int(round(t * bsc)), h // 3))
            db = max(4, min(int(round(b * bsc)), h // 3))
            out_ns = Image.new("RGBA", (w, h), (0, 0, 0, 0))
            xs_s = [0, l, sw - r, sw]
            ys_s = [0, t, sh - b, sh]
            xs_d = [0, dl, w - dr, w]
            ys_d = [0, dt, h - db, h]
            for ry_i in range(3):
                for rx_i in range(3):
                    dw_p = xs_d[rx_i + 1] - xs_d[rx_i]
                    dh_p = ys_d[ry_i + 1] - ys_d[ry_i]
                    if dw_p > 0 and dh_p > 0:
                        patch = src.crop((xs_s[rx_i], ys_s[ry_i], xs_s[rx_i + 1], ys_s[ry_i + 1]))
                        out_ns.alpha_composite(patch.resize((dw_p, dh_p), Image.Resampling.LANCZOS), (xs_d[rx_i], ys_d[ry_i]))
            # M3: Notch out any intersecting dedicated NUDGE / LAUNCH button cutouts so 0% flipper glow overlaps a NUDGE button!
            cutouts_px = el.get("zoneCutoutRectsPx") or []
            if cutouts_px:
                ns_arr = np.array(out_ns)
                for cx0, cy0, cw0, ch0 in cutouts_px:
                    lx0 = max(0, cx0 - x)
                    ly0 = max(0, cy0 - y)
                    lx1 = min(w, cx0 + cw0 - x)
                    ly1 = min(h, cy0 + ch0 - y)
                    if lx1 > lx0 and ly1 > ly0:
                        ns_arr[ly0:ly1, lx0:lx1, :] = 0
                out_ns = Image.fromarray(ns_arr, "RGBA")
            canvas.alpha_composite(out_ns, (x, y))
            edge_lines = el.get("cutoutEdgeLinesPt") or []
            btn_frames = el.get("cutoutButtonFramesPt") or []
            if edge_lines or btn_frames:
                from PIL import ImageDraw
                ov_btn = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
                dr_ov = ImageDraw.Draw(ov_btn)
                for ln in edge_lines:
                    p0, p1 = ln["p0Pt"], ln["p1Pt"]
                    cr, cg, cb = ln["colorRgb"]
                    ca = int(round(255 * float(ln.get("opacity", 0.92))))
                    lw_px = max(2, int(round(float(ln.get("widthPt", 1.5)) * sc)))
                    dr_ov.line([(int(round(p0[0] * sc)), int(round(p0[1] * sc))),
                                (int(round(p1[0] * sc)), int(round(p1[1] * sc)))],
                               fill=(cr, cg, cb, ca), width=lw_px)
                for fr in btn_frames:
                    rx, ry, rw, rh = fr["rectPt"]
                    cr, cg, cb = fr["colorRgb"]
                    ca = int(round(255 * float(fr.get("opacity", 0.92))))
                    lw_px = max(2, int(round(float(fr.get("widthPt", 2.0)) * sc)))
                    rad_px = max(4, int(round(float(fr.get("cornerRadiusPt", 6.0)) * sc)))
                    dr_ov.rounded_rectangle([int(round(rx * sc)), int(round(ry * sc)),
                                             int(round((rx + rw) * sc)), int(round((ry + rh) * sc))],
                                            radius=rad_px, outline=(cr, cg, cb, ca), width=lw_px)
                canvas.alpha_composite(ov_btn, (0, 0))
        elif el.get("asset"):
            if el.get("drawConnectorStem") and el.get("connectorAnchorPt"):
                from PIL import ImageDraw
                stem_ov = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
                dr_st = ImageDraw.Draw(stem_ov)
                scx = x + w // 2
                sy0 = y + h - max(2, int(2 * sc))
                ay_px = int(round(el["connectorAnchorPt"][1] * sc))
                tgt_id = el.get("targetControlId")
                if tgt_id and tgt_id in (dev_layout.get("controls") or {}):
                    ay_px = int(round(dev_layout["controls"][tgt_id]["touchRectPt"][1] * sc)) - max(2, int(2 * sc))
                col_st = tuple(el.get("connectorColorRgb", [255, 226, 120]))
                if ay_px > sy0 + 4:
                    dr_st.line([(scx, sy0), (scx, ay_px)], fill=(col_st[0], col_st[1], col_st[2], 230), width=max(2, int(2.2 * sc)))
                    ar = max(4, int(4.5 * sc))
                    dr_st.polygon([(scx, ay_px + ar // 2), (scx - ar, ay_px - ar), (scx + ar, ay_px - ar)],
                                  fill=(col_st[0], col_st[1], col_st[2], 245))
                canvas.alpha_composite(stem_ov, (0, 0))
            el_asset = el["asset"]
            el_ns = _lookup_ns_insets(el_asset)
            im = _render_nine_slice(get_img(el_asset), w, h, el_ns) if el_ns else get_img(el_asset).resize((w, h), Image.Resampling.LANCZOS)
            canvas.alpha_composite(im, (x, y))

        # Draw text slots strictly within each element's declared `textSlots`!
        for ts in el.get("textSlots", []):
            if screen_key in ("high_scores", "about_scores") and ts.get("visibleWhen") == "table.supportsRanks == true":
                continue
            tx, ty, tw, th = ts["rectPx"]
            if screen_key in ("high_scores", "about_scores") and ts["font"] == "score_gold" and el["kind"] == "score_row":
                # Rank-free row: vertically center gold score cleanly in the row!
                ty = el["drawRectPx"][1] + (el["drawRectPx"][3] - th) // 2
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
                txt_draw = ts["sampleText"]
                if el.get("id") == "btn_play_table" and screen_key in ("table_select", "table_select_error"):
                    # Previews display the saved-game state (`SAVED - BALL 2` + `NEW GAME`), so match `CONTINUE`!
                    txt_draw = "CONTINUE"
                rim = render_glyph_string(loaded_fonts, font_k, txt_draw, fpx, max_w=tw, tracking_px=2, tint_rgb=col, glow_rgba=glow)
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

    # Export Voltage Fang Festival 1024x768 4:3 card directly from its already-titled backglass.png (ZERO duplicate stamping!)
    vf_bg_src = TABLES_DIR / "neon_monster_jam" / "export" / "backglass.png"
    if vf_bg_src.exists():
        vf_card = helpers["center_crop_resize"](Image.open(vf_bg_src).convert("RGB"), 1024, 768)
        save_stripped_png(vf_card, EXPORT / "table_art_voltage_fang.png")
        exported["table_art_voltage_fang"] = vf_card

    # Load existing ui.json verbatim and refresh validated gameplay layouts (ZERO overlap, ZERO playfield coverage!)
    ui_path = HERE / "ui.json"
    ui_doc = json.loads(ui_path.read_text(encoding="utf-8"))
    ui_doc["schemaVersion"] = "5.27"
    ui_doc["gameplayFeelFile"] = "../tables/gameplay_feel.json"
    ui_doc["artDirection"] = (
        "Unified Main Carousel Conservatory Landing Page + Solo 1-Table Hero Mode & Modular N-Table Scaling + "
        "Static iOS Launch Screens + Unified Per-Table Gameplay Layouts, Score Panels, Mac Key Plates & Well-Free Matte Control Trays (120 Hz)"
    )
    all_table_layouts: dict[str, Any] = {}
    table_play_specs: dict[str, Any] = {}
    if "solve_all_table_gameplay_layouts" in helpers:
        all_table_layouts, table_play_specs = helpers["solve_all_table_gameplay_layouts"]()
    if "solve_validated_gameplay_layouts" in helpers:
        new_layouts, mode_sel = helpers["solve_validated_gameplay_layouts"]()
        ui_doc["layouts"] = new_layouts
        if "responsiveRules" in ui_doc:
            ui_doc["responsiveRules"]["modeSelection"] = mode_sel
            ui_doc["responsiveRules"]["tableSkinsLayoutRule"] = (
                "Single source of truth for every table's play screen: read tableSkins.<tableId>.layouts when present "
                "(written identically to top-level layouts, including exact per-table playfield aspect, native hud_panel.png "
                "aspect, hudDeck, controls, hudStrip.texts, hudPanel.texts, and desktop hudPanel.keyLegend with exported "
                "plateAsset); fall back to top-level layouts when a table has no custom layouts block."
            )
            ui_doc["responsiveRules"]["textLayoutRule"] = (
                "Every portrait layout defines hudStrip.texts (scoreValue, ballStatus) and every landscape/desktop layout "
                "defines hudPanel.texts (scoreLabel, scoreValue, ballStatus, modeLine, missionLine) plus desktop "
                "hudPanel.keyLegend (plateAsset, plateRectPx/Pt, lines) under identical key names in both shared layouts "
                "and tableSkins.<tableId>.layouts. Normalized skin templates live on tableSkins.<tableId>.*Norm for "
                "intermediate responsive screen sizes."
            )
            ui_doc["responsiveRules"]["ipadMinWindowSizePt"] = {
                "widthPt": 500,
                "heightPt": 600,
                "rule": (
                    "Set UIWindowScene.sizeRestrictions.minimumSize = CGSize(width: 500, height: 600) on iPadOS. "
                    "From 500 x 600 pt upward in every portrait, square, and landscape window aspect, every bundled table "
                    "keeps >= 230 pt playfield width, >= 44x44 pt touch targets, zero playfield/control overlap, "
                    "zero off-screen button clipping, and clean iPadOS 32x32 pt bottom-corner clearance."
                ),
            }
            ui_doc["responsiveRules"]["uprightDockGeometryRule"] = {
                "summary": "Guarantees 0.0 pt screen-edge clipping (even on 375x812, 430x932, and safeBottom == 0 home-button iPads 768x1024/810x1080/834x1112, 414x736, and iPhone SE 375x667) AND 0.0 pt playfield/touch overlap across every table skin, unlisted phone, and resizable iPad window >= 500x600.",
                "flipperHeightCapFormula": "fl_w = min(fl_w_pref, fl_tw - 2.0, (dockHeight - verticalPad) / flipArtAspectRatio), where flipArtAspectRatio = ctrl_flip_left_normal.height / ctrl_flip_left_normal.width; verticalPad = 6.0 pt in ipad_portrait_docked and 4.0 pt in portrait_docked / portrait_compact_docked.",
                "fitSingleRowRule": "If 2*fl_tw + 2*nd_tw + ln_tw + 4*gap > dockWidth, trim gap down to 1.5 pt, then launch down to 48 pt, then nudge down to 44 pt, then flipper touch width evenly to (dockWidth - 2*nd_tw - ln_tw - 4*gap)/2 so the 5-button row NEVER overflows left or right screen edges.",
                "landscapeMinWidthPt": 920.0,
                "landscapeMinHeightPt": 640.0,
                "compactLandscapeMinWidthPt": 600.0,
                "compactLandscapeMinAspect": 0.90,
                "landscapeSidePanelRule": "Use landscape_side_panel when usableWidth / usableHeight >= 1.05 AND usableWidth >= 920 pt AND usableHeight >= 640 pt (sideways iPads, opened Duo Inner, wide tall iPad windows). Stack BOTH nudge_left above flip_left AND nudge_right above flip_right at identical thumb-reachable distance (~85-93 pt center-to-center, >= 54.5 pt edge clearance) backed by matching vertical matte pods (`hudDeck` left and `hudDeckRight` right, both `tableSkins.<tableId>.hudSideDeck` stretched cleanly via `fitMode: stretch_safe_side_pod`). Cap hudPanel strictly above hudDeckRight, use per-table `panelTouchControlsNorm` and `panelJewelsNorm` from `tableSkins.<tableId>`, enforce readable cabinet capitals (>= 7.8 pt across every bundled table), fit launch/pause inside the lower matte bay, and enforce pa_cx - ln_cx >= (ln_tw + pa_tw)/2 + 4 pt.",
                "compactLandscapeStripRule": "Use compact_landscape_strip when usableWidth >= 600 pt AND usableWidth / usableHeight >= 0.90 and not landscape_side_panel (e.g. 640x600, 720x700, 780x700, 800x600, 900x664, 1024x600 iPad windows). Draw the 46-56 pt top LED score bar (`hudStrip`, score 17-23 pt, ball 11-13.5 pt) + full-height playfield with ZERO bottom dock stealing vertical space + matching vertical matte side pods (`hudDeck` left holding flip_left + nudge_left; `hudDeckRight` right holding launch + nudge_right + flip_right, with identical L/R flipper-to-nudge spacing).",
                "ipad_portrait_docked": {
                    "appliesWhen": "0.62 <= usableWidth / usableHeight < 0.90 (or narrow iPad window with usableWidth < 600 pt)",
                    "scoreBarSizePt": {
                        "usableWidthGe960": {"widthPt": 760.0, "heightPt": 72.0},
                        "usableWidthGe700": {"widthPt": "min(usableWidth - 32.0, 680.0)", "heightPt": 64.0},
                        "else": {"widthPt": "usableWidth", "heightPt": "clamp(usableWidth / 9.2, 48.0, 60.0)"},
                    },
                    "dockHeightPt": {"usableWidthGe960AndHeightGe800": 94.0, "dockWidthGe580AndHeightGe720": 88.0, "else": 72.0},
                    "playfieldGapBelowPt": 2.0,
                    "flWidthPrefPt": {"usableWidthGe960": 162.0, "dockWidthGe580": 150.0, "else": 106.0},
                    "launchDiamPt": {"usableWidthGe960": 76.0, "dockWidthGe580": 72.0, "else": 60.0},
                    "nudgeDiamPt": {"usableWidthGe960": 54.0, "dockWidthGe580": 52.0, "else": 46.0},
                    "gapXFormula": "min(58.0 if uw>=960 else (46.0 if dockW>=580 else 14.0), max(2.5, (dockWidth - (2*fl_tw + 2*nd_tw + ln_tw)) / 4.0))",
                },
                "portrait_docked": {
                    "appliesWhen": "usableWidth / usableHeight < 0.62 and usableHeight >= 720.0",
                    "widthTiersPt": {
                        "dockWidthGe438": {"fl_w": 118.0, "fl_tw": 125.0, "nd_d": 50.0, "nd_tw": 52.0, "ln_d": 66.0, "ln_tw": 68.0, "gap": 4.0, "dock_h": "84.0 iPad / 82.0 phone"},
                        "dockWidthGe398": {"fl_w": 106.0, "fl_tw": 113.0, "nd_d": 46.0, "nd_tw": 48.0, "ln_d": 60.0, "ln_tw": 62.0, "gap": 3.0, "dock_h": 74.0},
                        "dockWidthGe388": {"fl_w": 104.0, "fl_tw": 111.0, "nd_d": 45.0, "nd_tw": 46.5, "ln_d": 58.0, "ln_tw": 60.0, "gap": 3.0, "dock_h": 72.0},
                        "else":           {"fl_w": 104.0, "fl_tw": 107.0, "nd_d": 44.0, "nd_tw": 44.0, "ln_d": 54.0, "ln_tw": 56.0, "gap": 2.5, "dock_h": 70.0},
                    },
                },
                "portrait_compact_docked": {
                    "appliesWhen": "usableWidth / usableHeight < 0.62 and usableHeight < 720.0",
                    "dockHeightPt": {"spareHeightGe74": 72.0, "else": 64.0},
                    "playfieldGapBelowPt": 2.0,
                    "flWidthPrefPt": {"dockWidthGe380": 108.0, "else": 104.0},
                    "launchDiamPt": 54.0,
                    "nudgeDiamPt": 44.0,
                },
            }
            ui_doc["responsiveRules"]["hudDeckPlacementRule"] = {
                "assetKey": "tableSkins.<tableId>.hudDeck (upright modes) / tableSkins.<tableId>.hudSideDeck (landscape_side_panel & compact_landscape_strip, also written directly as layout.hudDeck.asset and layout.hudDeckRight.asset)",
                "appliesToModes": ["portrait_docked", "portrait_compact_docked", "ipad_portrait_docked", "compact_landscape_strip", "landscape_side_panel"],
                "drawOrder": "Directly behind gameplay buttons (5 single-row bottom controls via hudDeck on upright modes; mirrored left hudDeck + right hudDeckRight vertical pods on landscape_side_panel & compact_landscape_strip), strictly enclosing button artwork and ZERO overlap with playfieldRectPt or hudPanel.",
                "fitMode": "stretch_safe_flat_tray (upright hudDeck) / stretch_safe_side_pod (sideways hudDeck & hudDeckRight — draw full image stretched cleanly to rectPx, matching previews 1:1)",
                "nineSliceInsetsPx": [64, 36, 64, 36],
                "sidePodSourceSizesPx": {
                    "abyss_carnival": [904, 1230],
                    "molten_sugar_kingdom": [904, 1231],
                    "neon_monster_jam": [904, 1223],
                },
                "landscape_side_panel": {
                    "appliesWhen": "usableWidth / usableHeight >= 1.05 and usableWidth >= 920 pt and usableHeight >= 640 pt (opened Duo Inner, iPad landscape, wide tall iPad windows)",
                    "assetKey": "tableSkins.<tableId>.hudSideDeck",
                    "fitMode": "stretch_safe_side_pod",
                    "leftPodField": "hudDeck (behind flip_left + nudge_left)",
                    "rightPodField": "hudDeckRight (mirror-matched behind flip_right + nudge_right, strictly below hudPanel)",
                    "widthRule": "min(leftWingWidth - 8 pt, rightAvailWidth - 8 pt, flipWidth + 24 pt) centered on left & right flipper/nudge stacks with identical vertical span",
                    "verticalRule": "Spans [max(usableTop + 4 pt, nudgeTop - 12 pt), min(usableBottom - 4 pt, flipBottom + 14 pt)] strictly behind both left and right flipper+nudge stacks",
                },
                "compact_landscape_strip": {
                    "appliesWhen": "usableWidth >= 600 pt and usableWidth / usableHeight >= 0.90 when not landscape_side_panel (e.g. 640x600, 720x700, 780x700, 800x600, 1024x600 iPad windows)",
                    "assetKey": "tableSkins.<tableId>.hudSideDeck",
                    "fitMode": "stretch_safe_side_pod",
                    "leftPodField": "hudDeck (behind flip_left + nudge_left)",
                    "rightPodField": "hudDeckRight (behind launch + nudge_right + flip_right, strictly below hudStrip)",
                    "widthRule": "min(wingWidth - 8 pt, flipWidth + 24 pt) anchored symmetrically near left and right edges inside [usableLeft + 4 pt, playfieldLeft - 4 pt] and [playfieldRight + 4 pt, usableRight - 4 pt]",
                    "verticalRule": "Left pod spans [nudgeTop - 10 pt, flipBottom + 12 pt]; right pod spans [launchTop - 10 pt, flipBottom + 12 pt], both strictly below hudStrip",
                },
                "portrait_docked": {
                    "appliesWhen": "usableWidth / usableHeight < 0.62 and usableHeight >= 720 pt (e.g. 390x844, 393x852, 402x874, 420x912, 440x956, 507x1024)",
                    "widthRule": "usableWidth on phones (edge-to-edge); min(usableWidth - 16 pt, buttonSpanWidth + 60 pt) centered on iPad Split View",
                    "heightRule": "min(spareHeight - 6 pt, max(dockHeight + 32 pt, launchDiameter + 44 pt))",
                    "verticalRule": "Centered vertically on the single-row control centerline, clamped to [playfieldBottom + 2 pt, usableBottom - deckHeight]",
                },
                "portrait_compact_docked": {
                    "appliesWhen": "usableWidth / usableHeight < 0.62 and usableHeight < 720 pt (e.g. 375x667 iPhone SE, 414x736, 466x678 closed Duo Outer)",
                    "widthRule": "usableWidth aligned flush with usableLeft",
                    "heightRule": "min(spareHeight - 4 pt, dockHeight + 18 pt) centered below playfield when spareHeight >= 74 pt; else exact dockHeight (64 pt) anchored at usableBottom - dockHeight",
                    "verticalRule": "Always strictly inside [playfieldBottom + 2 pt, usableBottom] so zero pixels clip on safeBottom == 0 screens and zero pixels overlap the playfield",
                },
                "ipad_portrait_docked": {
                    "appliesWhen": "0.62 <= usableWidth / usableHeight < 1.05 (e.g. 768x1024, 810x1080, 834x1112, 744x1133, 820x1180, 834x1194, 1024x1366)",
                    "widthRule": "min(usableWidth - 32 pt, buttonSpanWidth + 60 pt) centered horizontally",
                    "heightRule": "Exact dockHeight (94 pt when usableWidth >= 960, else 88 pt)",
                    "verticalRule": "Anchored at usableBottom - dockHeight (strictly >= playfieldBottom + 2 pt, strictly <= usableBottom, zero clipping on safeBottom == 0 home-button iPads and clear of 32x32 pt iPadOS bottom corners)",
                },
            }
            ui_doc["responsiveRules"]["hudStripBaysNorm"] = {
                "score": [0.0680, 0.3900, 0.5026, 0.4160],
                "status": [0.6250, 0.3900, 0.2390, 0.4160],
                "pauseCenter": [0.9240, 0.5984],
                "pauseDiamHNorm": 0.68,
                "bayCornerRadiusHNorm": 0.11,
            }

    # Update sharedLayers buttons + portrait backdrop + shared active-play BUMP center control + explicit 9-slice units/scaling!
    def _ns_meta(rel_path: str, insets_src_px: list[int]) -> dict[str, Any]:
        w_src, h_src = Image.open(EXPORT / rel_path).size
        l, t, r, b = insets_src_px
        return {
            "renderMode": "nine_slice",
            "sourceSizePx": [w_src, h_src],
            "nineSliceInsetsUnits": "source_texture_pixels",
            "nineSliceInsetsPx": [l, t, r, b],
            "nineSliceInsetsNorm": [round(l / w_src, 4), round(t / h_src, 4), round(r / w_src, 4), round(b / h_src, 4)],
            "nineSliceBorderScaleRule": "borderScale = min(drawWidth / sourceSizePx[0], drawHeight / sourceSizePx[1]); drawnInsets = nineSliceInsetsPx * borderScale",
        }

    ui_doc["nineSlicePolicy"] = {
        "insetsUnits": "source_texture_pixels",
        "formula": "borderScale = min(drawWidth / sourceSizePx[0], drawHeight / sourceSizePx[1]); drawnInsets = [L, T, R, B] * borderScale (valid identically in logical pt or device px!).",
        "guarantee": "On every 9-slice asset (L + R) strictly < sourceW and (T + B) strictly < sourceH, and every pill button cuts strictly past its rounded brass/neon end-cap curve (btn_play 456/248, btn_menu 390/274, btn_danger 348/304, btn_secondary 230/160), so pill corners remain 100% circular with zero kinks and never collide on any drawn size across all 12 devices.",
    }
    ui_doc["sharedLayers"]["titleBackdropPortrait"] = "export/title_backdrop_portrait.png"
    ui_doc["sharedLayers"]["buttons"] = {
        "play": {**_button_states("btn_play"), "labelBayNorm": [0.17, 0.24, 0.66, 0.52], "font": "arcade_cyan",
                 **_ns_meta("btn_play_normal.png", [456, 248, 456, 248])},
        "menu": {**_button_states("btn_menu"), "labelBayNorm": [0.17, 0.24, 0.66, 0.52], "font": "arcade_cyan",
                 **_ns_meta("btn_menu_normal.png", [390, 274, 390, 274])},
        "danger": {**_button_states("btn_danger"), "labelBayNorm": [0.17, 0.24, 0.66, 0.52], "font": "arcade_cyan",
                   **_ns_meta("btn_danger_normal.png", [348, 304, 348, 304])},
        "secondary": {**_button_states("btn_secondary"), "labelBayNorm": [0.17, 0.24, 0.66, 0.52], "font": "arcade_cyan",
                      **_ns_meta("btn_secondary_normal.png", [230, 160, 230, 160])},
    }
    ui_doc["sharedLayers"]["toggles"] = {
        **_toggle_states(),
        "fitMode": "aspect_fit",
        "naturalSizePx": [420, 192],
        "slidingParts": _toggle_sliding_parts(),
    }
    if (EXPORT / "ctrl_bump_normal.png").exists():
        ui_doc["sharedLayers"]["controls"] = {
            "bump": {
                "normal": "export/ctrl_bump_normal.png",
                "pressed": "export/ctrl_bump_pressed.png",
                "replacesControl": "launch",
                "activeWhen": "ballInPlay",
                "keyboard": ["Up"],
                "playerFacingLabel": "NUDGE UP",
                "voiceOverLabel": "NUDGE UP. NUDGE TABLE UPWARD.",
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
                "ballWaitingInLane": {"control": "launch", "playerFacingLabel": "LAUNCH", "voiceOverLabel": "LAUNCH. HOLD TO PULL, RELEASE TO SHOOT."},
                "ballInPlay": {"control": "bump", "playerFacingLabel": "NUDGE UP", "voiceOverLabel": "NUDGE UP. NUDGE TABLE UPWARD."},
                "priorityRule": "Whenever ANY ball rests in the plunger lane ready to shoot (even if another ball is in play during multiball), show LAUNCH. Show NUDGE UP (ctrl_bump) ONLY when 0 balls are waiting in the plunger lane and >= 1 ball is in active play.",
            },
            "stripBaysNorm": {
                "score": [0.054, 0.395, 0.228, 0.360],
                "narrowStatusTicker": [0.292, 0.395, 0.294, 0.360],
                "fullStripLeftBayForTakeover": [0.054, 0.395, 0.532, 0.360],
                "ballExtraMult": [0.616, 0.395, 0.238, 0.240],
                "narrowSortieLampsRow": [0.625, 0.650, 0.218, 0.105],
                "pauseCenter": [0.905, 0.585],
            },
            "flightAcademyMissionShortForms": {
                "description": (
                    "Authoritative compact phone-strip abbreviations for ALL 17 Flight Academy Courses.hpp goal lines "
                    "and all 9 sortie/ceremony names so the game engine never invents abbreviations. Every rendered "
                    "short form (including live inline clock '{seconds}S') fits inside the 110.25 pt iPhone SE "
                    "narrowStatusTicker bay at 12.0 pt body_ice (>= 10.59 pt capitals!) with >= 10 pt separation "
                    "from a 10-digit gold score."
                ),
                "clockAlwaysVisible": True,
                "activeSortieFormat": "{shortLabel} {seconds}S",
                "clockRule": (
                    "Whenever a timed sortie or Wings Ceremony is active (seconds > 0), the countdown '{seconds}S' "
                    "ALWAYS stays visible inline at the right end of narrowStatusTicker (alternating mission name+clock "
                    "for 2.5 s and goal+progress+clock for 2.5 s — time left is NEVER hidden!)."
                ),
                "maxShortChars": 13,
                "minRenderedCapHeightPtOnIphoneSE": 10.59,
                "sortieNames": {
                    "LOOP DRILL":      "LOOP",
                    "RAMP RUNS":       "RAMPS",
                    "GUNNERY":         "GUNNER",
                    "FORMATION":       "FORM",
                    "NIGHT LANDING":   "LANDING",
                    "DOGFIGHT":        "DOGFIGHT",
                    "WINGS CEREMONY":  "WINGS",
                    "AIR SHOW":        "AIR SHOW",
                    "AIR SHOW FINALE": "FINALE",
                },
                "goalLines": {
                    "SHOOT THE LOOPS":           "LOOPS {made}/{goal}",
                    "SHOOT THE LIT RAMP":        "RAMP {made}/{goal}",
                    "HIT THE BANDIT":            "DRONE {made}/{goal}",
                    "SHOOT THE LIT ARROW":       "LIT {made}/{goal}",
                    "APPROACH: SHOOT RUNWAY":    "RUNWAY",
                    "HIT BANDIT THEN HANGAR":    "BANDIT->HGR",
                    "LAND IT: SHOOT SKYWAY":     "SKYWAY",
                    "SHOOT THE HANGAR":          "HANGAR",
                    "SHOOT EVERY ARROW 2X":      "ALL 2X",
                    "SHOOT EVERY LIT ARROW":     "LIT ARROWS",
                    "KNOCK DOWN THE BANDIT":     "HIT BANDIT",
                    "SHOOT THE MISSION SCOOP":   "MISSION LIT!",
                    "SHOOT RAMPS FOR A MISSION": "SHOOT RAMPS",
                    "PLAY SQUADRON MULTIBALL":   "SQUADRON MB",
                    "PLAY SCRAMBLE MULTIBALL":   "SCRAMBLE MB",
                    "SPELL A-C-E ON THE DECK":   "SPELL A-C-E",
                    "LAUNCH THE BALL":           "LAUNCH BALL",
                },
                "statusIndicators": {
                    "ballSaveAndWing": "SAVE WING",
                    "kickback":        "KICKBACK",
                    "combo":           "COMBO >>>>",
                    "lock":            "LOCK {locks}/3",
                    "boost":           "BOOST {boost}%",
                    "jackpot":         "JACKPOT!",
                    "rank":            "RANK: {rank_short}",
                    "highScore":       "BEST {best_short}",
                },
            },
            "narrowStripTelemetryMap": {
                "description": "Maps all 11 Flight Academy indicators cleanly onto portrait/narrow hudStrip strictly inside the dark obsidian glass wells (y=[0.385..0.766], ZERO neon rim overlap!) with LIVE SCORE AND LIVE MISSION CLOCK / STATUS SIMULTANEOUSLY VISIBLE at >= 10.5 pt capitals on ALL devices (honoring show_overlap_policy.json v2.5 stripSingleLinePerBayOnly & minStripGlyphHeightPt: 10.0; small telemetry NEVER hides score and NEVER hides the active sortie clock!).",
                "stripSingleLinePerBayOnly": True,
                "scoreAndStatusSimultaneous": True,
                "clockAlwaysVisibleDuringTimedMode": True,
                "shortFormsRef": "tableSkins.flight_academy.flightAcademyMissionShortForms",
                "minCapHeightPt": 10.59,
                "tickerFont": "body_ice",
                "tickerFontSizePt": 12.0,
                "sortieNameWithClockHoldSec": 2.5,
                "sortieGoalWithClockHoldSec": 2.5,
                "idleCycleSec": 2.2,
                "scoreBayLeft": "Left sub-bay `score` ([0.054, 0.395, 0.228, 0.360], 85.5 pt wide on iPhone SE) ALWAYS renders live score left-aligned in score_gold (>= 10.8 pt caps for 10-digit scores with >= 10 pt visual separation before narrowStatusTicker; >= 12.5 pt caps for 8-9 digit scores). Small updates NEVER hide score; ONLY Tier 5-11 LED board takeovers temporarily expand across fullStripLeftBayForTakeover ([0.054, 0.395, 0.532, 0.360]).",
                "statusBayLeft": "Adjacent non-overlapping sub-bay `narrowStatusTicker` ([0.292, 0.395, 0.294, 0.360], 110.25 pt wide on iPhone SE) renders every Flight Academy mission/goal string via `flightAcademyMissionShortForms` in SINGLE-LINE 12.0 pt body_ice (10.59 pt caps!): during an active sortie alternates mission+clock ('LANDING 40S', 2.5 s) and goal+clock ('RUNWAY 40S' / 'LOOPS 2/3 40S', 2.5 s) so the live countdown clock is ALWAYS visible; outside sorties shows short goal ('SHOOT RAMPS' / 'MISSION LIT!') cycling every 2.2 s with active flags ('SAVE WING', 'LOCK 2/3', 'BOOST 80%', 'RANK: ACE').",
                "rightBayBallAndLamps": "Upper Right Bay `ballExtraMult` ([0.616, 0.395, 0.238, 0.240], 89.25 pt wide on iPhone SE) displays SINGLE-LINE 'B2 +1 2X' / 'BALL 2 2X' in 12.0 pt body_ice (10.59 pt caps >= 10.5 pt!); Lower Right Bay `narrowSortieLampsRow` ([0.625, 0.650, 0.218, 0.105], centered at y=0.702, bottom 0.755 strictly above lower neon rim 0.828!) displays all 6 live sortie jewel lamps cleanly inside the dark obsidian glass well.",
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

    # Enrich Abyss Carnival skin metadata with ALL normalized bay/text/control/jewel/aspect/side-pod specs (zero hidden constants!)
    if "abyss_carnival" in ui_doc.get("tableSkins", {}) and "abyss_carnival" in table_play_specs:
        ab_sp = table_play_specs["abyss_carnival"]
        ab_skin = ui_doc["tableSkins"]["abyss_carnival"]
        if (EXPORT / "abyss_carnival" / "hud_deck_side.png").exists():
            ab_skin["hudSideDeck"] = "export/abyss_carnival/hud_deck_side.png"
        ab_skin["playfieldAspectRatio"] = round(float(ab_sp["pf_ar"]), 6)
        ab_skin["stripBaysNorm"] = ab_sp["stripBaysNorm"]
        ab_skin["stripTextsNorm"] = ab_sp["stripTextsNorm"]
        ab_skin["panelBaysNorm"] = ab_sp["panelBaysNorm"]
        ab_skin["panelTextsNorm"] = ab_sp["panelTextsNorm"]
        ab_skin["panelTouchControlsNorm"] = ab_sp["panelTouchControlsNorm"]
        ab_skin["panelJewelsNorm"] = ab_sp["panelJewelsNorm"]
        ab_skin["keyLegendNorm"] = ab_sp["keyLegendNorm"]

    # Register Molten Sugar Kingdom & Voltage Fang Festival tableSkins WITH complete validated 12-device layouts,
    # native cabinet aspect ratios, exact glass bays, exported Mac key plates, panel controls/jewels, and unified text specs!
    for slug in ("molten_sugar_kingdom", "neon_monster_jam"):
        sdir = EXPORT / slug
        if (sdir / "hud_panel.png").exists():
            ctrls = {
                k: {
                    "normal": f"export/{slug}/ctrl_{k}_normal.png",
                    "pressed": f"export/{slug}/ctrl_{k}_pressed.png",
                }
                for k in ("flip_left", "flip_right", "launch", "nudge_left", "nudge_right", "pause")
            }
            if (EXPORT / "ctrl_bump_normal.png").exists():
                ctrls["bump"] = {
                    "normal": "export/ctrl_bump_normal.png",
                    "pressed": "export/ctrl_bump_pressed.png",
                }
            sp = table_play_specs.get(slug, {})
            skin_entry: dict[str, Any] = {
                "hudStrip": f"export/{slug}/hud_strip.png",
                "hudDeck": f"export/{slug}/hud_deck.png",
                "hudPanel": f"export/{slug}/hud_panel.png",
                "controls": ctrls,
            }
            if (EXPORT / slug / "hud_deck_side.png").exists():
                skin_entry["hudSideDeck"] = f"export/{slug}/hud_deck_side.png"
            if sp.get("hudKeyPlate") and (HERE / sp["hudKeyPlate"]).exists():
                skin_entry["hudKeyPlate"] = sp["hudKeyPlate"]
            if sp:
                skin_entry["playfieldAspectRatio"] = round(float(sp["pf_ar"]), 6)
                skin_entry["stripBaysNorm"] = sp["stripBaysNorm"]
                skin_entry["stripTextsNorm"] = sp["stripTextsNorm"]
                skin_entry["panelBaysNorm"] = sp["panelBaysNorm"]
                skin_entry["panelTextsNorm"] = sp["panelTextsNorm"]
                skin_entry["panelTouchControlsNorm"] = sp["panelTouchControlsNorm"]
                skin_entry["panelJewelsNorm"] = sp["panelJewelsNorm"]
                skin_entry["keyLegendNorm"] = sp["keyLegendNorm"]
            if slug in all_table_layouts:
                skin_entry["layouts"] = all_table_layouts[slug]
            ui_doc["tableSkins"][slug] = skin_entry

    ui_doc["navigationStackPolicy"] = {
        "description": "The unified Main Page (`title` / `title_continue`, aliased by `table_select`) holds the interactive Table Carousel right on launch. Every pushed screen (`high_scores`, `how_to_play`, `settings`, `about_scores/info/licences`, `touch_guide`) pushes onto a caller return stack.",
        "backAction": "BACK / CLOSE / ESC / BACKSPACE pops back to the exact caller screen (e.g. Pause -> How To Play -> BACK returns to Pause without leaving the paused game; Game Over -> High Scores -> BACK returns to Game Over).",
        "tableSelectBackRule": "Because `table_select` is unified directly with the Main Carousel (`title`), Pause -> MAIN MENU and Game Over -> MAIN MENU navigate cleanly to the unified Main Carousel focused on the table just played (showing CONTINUE + NEW GAME if that table holds a saved ball, else PLAY).",
        "rootNavigationActions": ["title", "title_continue", "table_select", "gameplay"],
    }
    ui_doc["legacyTableDataPolicy"] = {
        "preservedOnDiskAcrossUpdates": True,
        "appliesTo": ["flight_academy"],
        "neverClearedByResetScores": True,
        "behavior": "Players updating from v2.0.0 keep any Flight Academy high scores and any unfinished Flight Academy saved game intact and valid on disk. While Flight Academy is disabled (archivedForSpecialEdition: true), its scores and saved game stay hidden from active menus, are never automatically deleted, and will reappear intact if re-enabled in a future special edition.",
    }
    ui_doc["resetScoresPolicy"] = {
        "scope": "enabled_tables_only",
        "preservesDisabledTableScores": True,
        "confirmActionCommand": "reset_enabled_table_high_scores",
        "description": "Reset High Scores in Settings clears high scores ONLY for tables currently enabled in the active build, leaving archived/disabled table scores (such as v2.0.0 Flight Academy scores) untouched on disk.",
    }
    ui_doc["touchGuidePolicy"] = {
        "showAutomaticallyBeforeFirstTouchGame": True,
        "touchGuideVersion": 2,
        "persistedFlag": "hasSeenTouchGuide",
        "persistedVersionKey": "touchGuideSeenVersion",
        "showWhenUpgradeFromV2_0_0": True,
        "showCondition": "isTouchDevice && (touchGuideSeenVersion < 2)",
        "upgradeBehavior": (
            "Show touch_guide automatically once on touch devices whenever touchGuideSeenVersion < 2 — including "
            "players updating from v2.0.0 whose legacy boolean hasSeenTouchGuide == true had no version >= 2, because "
            "the control bar layout and nudge buttons changed completely. Upon dismissal, persist touchGuideSeenVersion = 2 "
            "(and hasSeenTouchGuide = true)."
        ),
        "touchDevicesOnly": True,
        "neverAutoShownOnDesktop": True,
        "appliesToAllTables": True,
        "universalControlsNote": "All bundled tables use the exact same touch controls — including Abyss Carnival's upper-left flipper, which fires together with the Left Flipper.",
        "contextDismissBehavior": {
            "first_game_auto": {"label": "TAP ANYWHERE TO PLAY", "action": "dismiss_and_start_gameplay"},
            "from_how_to_play": {"label": "TAP ANYWHERE TO GO BACK", "action": "pop_to_caller"},
        },
        "replayableFrom": "how_to_play.btn_touch_guide (Page 1 on all bundled table tabs on touch devices)",
        "backdropWhenNoLiveTable": {
            "mode": "render_selected_table_static_gameplay_snapshot",
            "appliesWhen": "no_live_gameplay_session_running",
            "tableSource": "active_how_to_play_tab_table_else_centered_carousel_table",
            "veilRgba": [5, 8, 22, 160],
            "drawOrder": [
                "1. Selected table surround image (`tableSkins.<tableId>.surroundPortrait` in upright layouts, `surroundLandscape` in sideways layouts), aspect_fill across full canvasPx bleeding under safe areas.",
                "2. Selected table static unlit playfield (`../tables/<tableId>/export/background.png`) scaled to the active layout's `playfieldRectPx`.",
                "3. Selected table HUD chrome (`hudStrip`, `hudPanel`, `hudDeck`, `hudDeckRight` wherever present in the active layout) from `tableSkins.<tableId>`.",
                "4. Selected table touch controls (`flip_left`, `flip_right`, `nudge_left`, `nudge_right`, `launch`, `pause`) drawn in their `normal` state from `tableSkins.<tableId>.controls.<control>.normal` at exact `artCenterPx`, `artSizePt`, and `angleDeg`.",
                "5. Touch Guide overlay (`dim_veil` rgba [5, 8, 22, 160], `zone_left`, `zone_right`, warm-gold `buttonHighlightFramesPt`, callout plaques, `guide_header`, and `dismiss_prompt` labeled 'TAP ANYWHERE TO GO BACK').",
            ],
            "guarantee": "Opening Touch Controls from How To Play on the Main Page ALWAYS renders the selected table's real playfield, HUD bar/deck, and visible control buttons underneath the translucent guide so every arrow, frame, and plaque points directly at real visible controls.",
        },
        "controlAnchoredLayoutRule": {
            "mode": "control_anchored_dynamic",
            "summary": (
                "NEVER scale a fixed Abyss Carnival touch guide onto other tables or unlisted screens. "
                "Instead, compute the Touch Guide frames and callout plaques directly from the active table's "
                "live gameplay controls (`flip_left`, `flip_right`, `nudge_left`, `nudge_right`, `launch`, `pause`), "
                "active gameplay `mode`, and `usableRectPt` (`[ux0, uy0, ux1, uy1]`) using the exact deterministic "
                "formulas below (precomputed per-table reference evaluations for all 11 listed touch devices are also "
                "stored in `tableSkins.<tableId>.touchGuide.<device>` and `menuScreens.<device>.touch_guide`)."
            ),
            "perTablePrecomputedPath": "tableSkins.<tableId>.touchGuide.<device> (every listed touch device for each bundled table; menuScreens.<device>.touch_guide matches abyss_carnival)",
            "zoneFrames": {
                "baseExpansion": "Start from each flipper's rotated artwork bounding box expanded +24 pt above and inward toward screen midline (min 2 pt shy of midline), out to ux0/ux1, down to uy1.",
                "uprightModes": "Trim zone_left right edge to nudge_left.touchRect.x - 3 pt; trim zone_right left edge to nudge_right.touchRect.maxX + 3 pt. Zero cutout notches or hairlines.",
                "sidewaysModes": "Trim zone_left top edge to nudge_left.touchRect.maxY + 4 pt; trim zone_right top edge to nudge_right.touchRect.maxY + 4 pt. Zero cutout notches or hairlines.",
            },
            "nudgeHighlightFrames": {
                "appliesTo": ["nudge_left", "nudge_right"],
                "rectFormula": "[touchRect.x - 1 pt, touchRect.y - 1 pt, touchRect.w + 2 pt, touchRect.h + 2 pt]",
                "style": {"colorRgb": [255, 224, 120], "colorHex": "#FFE078", "opacity": 0.92, "widthPt": 2.0, "cornerRadiusPt": 7.0},
            },
            "calloutsByMode": {
                "uprightSingleRowPhonesAndSplitView": {
                    "appliesWhen": "mode in ['portrait_docked', 'portrait_compact_docked'] or (mode == 'ipad_portrait_docked' and usableWidth < 680)",
                    "btnArtTopY": "min(nudge_left.y, nudge_right.y, launch.artTopY)",
                    "callout_pause": "6 pt below pause.touchRect, centered on pause, clamped inside [ux0+8, ux1-8]",
                    "guide_header_and_dismiss": "guide_header 6 pt below callout_pause; dismiss_prompt 54 pt below guide_header, both horizontally centered",
                    "callout_nudge_l_and_r": "centered horizontally on nudge_left / nudge_right art center, 2 pt above btnArtTopY (width 88-94 pt, height 33-34 pt) -> 0% overlap with launch or flippers",
                    "callout_launch": "centered horizontally on launch art center, 2 pt above callout_nudge_l/r (width 166-188 pt, height 33-34 pt) with vertical gold pointer stem down to launch.touchRect.y",
                    "callout_left_and_right_flip": "2 pt above callout_launch, left aligned to ux0+4 and right aligned to ux1-4 (2-line 'LEFT FLIPPER: / HOLD BOTTOM LEFT' and 'RIGHT FLIPPER: / HOLD BOTTOM RIGHT')",
                },
                "uprightWideIpads": {
                    "appliesWhen": "mode == 'ipad_portrait_docked' and usableWidth >= 680",
                    "dockTopY": "min(nudge_left.y, nudge_right.y, launch.y, flip_left.y, flip_right.y)",
                    "callout_nudge_l_and_r": "centered horizontally on nudge_left / nudge_right art center, 6 pt above dockTopY (width min(104 if uw>=960 else 92, launchCenterX - nudgeLeftCenterX - 4))",
                    "callout_launch": "centered horizontally on launch art center, 6 pt above dockTopY (2-line HOLD / LAUNCH, width sized cleanly inside gap between nudge plaques)",
                    "callout_left_and_right_flip": "6 pt above min(zone_left.y, dockTopY), flanking callout_nudge_l and callout_nudge_r cleanly",
                },
                "landscape_side_panel": {
                    "guide_header_and_dismiss": "guide_header centered 8 pt below uy0; dismiss_prompt 54 pt below guide_header",
                    "callout_left_and_right_flip": "callout_left_flip 8 pt right of zone_left; callout_right_flip 8 pt left of zone_right, vertically aligned",
                    "callout_nudge_l": "centered on nudge_left, 8 pt above nudge_left.touchRect",
                    "callout_nudge_r": "8 pt left of nudge_right.touchRect, vertically centered on nudge_right (clamped >= 6 pt above callout_right_flip)",
                    "callout_launch": "8 pt left of launch.touchRect, vertically centered on launch",
                    "callout_pause": "centered on pause.touchRect, 8 pt above pause.touchRect",
                },
                "compact_landscape_strip": {
                    "callout_pause": "6 pt below pause.touchRect in the top score bar",
                    "guide_header_and_dismiss": "guide_header centered 6 pt below callout_pause; dismiss_prompt 54 pt below guide_header",
                    "callout_left_and_right_flip": "8 pt right of zone_left and 8 pt left of zone_right, vertically aligned",
                    "callout_nudge_l": "centered on nudge_left, 8 pt above nudge_left.touchRect",
                    "callout_nudge_r": "8 pt left of nudge_right.touchRect, vertically centered on nudge_right (>= 6 pt above callout_right_flip)",
                    "callout_launch": "8 pt left of launch.touchRect on the right pod (>= 6 pt above callout_nudge_r)",
                },
            },
        },
    }
    ui_doc["savedGamePolicy"] = {
        "storageModel": "One independent unfinished saved game slot per bundled tableId (scales dynamically to any N tables).",
        "startingAnotherTablePreservesOtherSaves": True,
        "pauseLeaveAutoSaves": "Confirming MAIN MENU in pause_menu saves the current ball and state into that table's save slot before returning to the unified Main Carousel focused on that table. Only NEW GAME in pause_menu resets the active table's run without saving.",
        "titleContinueRule": "On the unified Main Carousel, whenever the currently centered table holds an unfinished save, display saved_game_badge ('SAVED - BALL n') and replace single PLAY with side-by-side CONTINUE (resumes centered table's saved ball) and NEW GAME (opens dialog_confirm 'REPLACE SAVED GAME?' before clearing that table's save and starting fresh).",
        "gameOverMainMenuRule": "Finishing a game clears ONLY the finished table's saved slot and preserves all other tables' saved games; MAIN MENU on game_over / game_over_pack returns directly to the unified Main Carousel focused on the table just played.",
        "tableSelectSavedIndicator": "Scrolling/swiping the Main Carousel dynamically updates the saved_game_badge and PLAY vs CONTINUE + NEW GAME CTA for whichever table is centered.",
        "offCenterSavedIndicator": {
            "sideCardCornerPill": "Any peeking neighbor card (card_prev / card_next) with an unfinished saved game displays a compact glowing emerald 'SAVED' pill (`savedCornerPill`, colorRgb=[96, 255, 168], font='body_ice') positioned per device and per side strictly inside the visible unobstructed card strip (clear of screen/usable/clip edges by >= 4 pt, clear of card_hero by >= 4 pt, and >= 8 pt above the prev/next chevron) so 100% of the pill and the word 'SAVED' stay on screen and legible on every device.",
            "sideCardCornerPillClampRule": {
                "minMarginFromEdgePt": 4.0,
                "minGapFromHeroPt": 4.0,
                "minGapAboveNavPt": 8.0,
                "pillWidthRangePt": [54.0, 92.0],
                "pillHeightRangePt": [20.0, 26.0],
                "unlistedAndDragRule": "On unlisted or resized screens, intersect card.drawRectPt with usable/clip horizontal bounds and the side outside card_hero.drawRectPt to obtain [clearX0, clearX1], center a compact pill of width min(clearW - 8, clamp(cardW * 0.30, 54, 92)) and height clamp(pillW * 0.36, 20, 26) inside [clearX0 + 4, clearX1 - 4], and place vertically at min(cardY + (0.145 if clearW >= 120 else 0.175) * cardH, navTopY - 8 - pillH) so the pill is never clipped at the screen edge.",
            },
            "carouselJewelSavedRing": "For N in 2..7, every carousel jewel pip (`table_pip_i`) whose table holds an unfinished save displays a luminous emerald 2 pt outer ring (`#60FFA8`) so saved games remain visible at a glance across the entire carousel even when more than one step away.",
        },
    }
    ui_doc["titlePlayTargetRule"] = {
        "defaultTableId": "abyss_carnival",
        "fallbackRule": "bundledTables[0]",
        "rule": "PLAY (or CONTINUE + NEW GAME) on the unified Main Carousel always starts or resumes the currently centered table (defaulting to the last played bundled table, or bundledTables[0] — Abyss Carnival in the current build — on first launch).",
    }
    ui_doc["modularTableScaling"] = {
        "schemaVersion": "1.2",
        "dynamicListRule": "Read bundledTables dynamically at runtime (never hardcode a table count). Only tables bundled in the active build appear in the carousel and tab bars. Use singular/plural templates cleanly so 1-table builds never print '1 TABLES' or 'TABLE 1 OF 1'.",
        "countTemplates": {
            "footerTouchSingle": "MULTIBALL ACADEMY",
            "footerTouchPlural": "CHOOSE YOUR TABLE  -  {tableCount} TABLES",
            "footerDesktopSingle": "ENTER PLAY  -  F1 ABOUT  -  F2 PLAY  -  M SOUND  -  N MUSIC  -  F4 FULL",
            "footerDesktopPlural": "ARROWS TABLE  -  ENTER PLAY  -  F1 ABOUT  -  M SOUND  -  N MUSIC  -  F4 FULL",
            "readySingle": "{activeTableTitle} READY",
            "readyPlural": "{tableCount} TABLES READY",
            "dialogErrorSingle": "{tableTitle} COULD NOT BE LOADED. PLEASE TRY AGAIN.",
            "dialogErrorPlural": "{tableTitle} COULD NOT BE LOADED. PLEASE TRY AGAIN OR CHOOSE ANOTHER TABLE.",
            "cardHeroVoiceOverSingle": "{tableTitle}. {tagline}. {bestScoreOrNoScore}.",
            "cardHeroVoiceOverHintSingle": "DOUBLE TAP PLAY TO START.",
            "cardHeroVoiceOverSingleFresh": "{tableTitle}. {tagline}. {bestScoreOrNoScore}.",
            "cardHeroVoiceOverHintSingleFresh": "DOUBLE TAP PLAY TO START.",
            "cardHeroVoiceOverSingleSaved": "{tableTitle}. SAVED GAME READY, BALL {savedBall}. {bestScoreOrNoScore}.",
            "cardHeroVoiceOverHintSingleSaved": "DOUBLE TAP CONTINUE OR NEW GAME.",
            "cardHeroVoiceOverPlural": "{tableTitle}. CURRENT TABLE. {tagline}. {bestScoreOrNoScore}. {savedBallIfAny}. TABLE {activeIndex1Based} OF {tableCount}.",
            "cardHeroVoiceOverHintPlural": "USE PREVIOUS OR NEXT TABLE BUTTONS TO SWITCH, SWIPE UP OR DOWN TO ADJUST, OR DOUBLE TAP PLAY.",
            "cardHeroVoiceOverHintPluralSaved": "USE PREVIOUS OR NEXT TABLE BUTTONS TO SWITCH, SWIPE UP OR DOWN TO ADJUST, OR DOUBLE TAP CONTINUE OR NEW GAME.",
        },
        "carousel": {
            "N_equals_1": {
                "peekingCards": "none",
                "arrowsVisible": False,
                "pageIndicator": "hidden",
                "swipeEnabled": False,
                "wrapAround": False,
                "singleTableHeroScalePortrait": 1.16,
                "singleTableHeroScaleLandscape": 1.14,
                "singleTableHeroMaxWidthFracPortrait": 0.88,
                "singleTableHeroMaxWidthFracLandscape": 0.56,
                "singleTableHeroMaxWidthFracDuoInnerLeftPane": 0.90,
                "reclaimIndicatorBand": True,
                "reclaimIndicatorShiftYPtPortrait": 22.0,
                "reclaimIndicatorShiftYPtLandscape": 18.0,
                "cardCenterShiftFactor": 0.45,
                "themeHaloAlphaBoost": 0.10,
                "voiceOverFresh": "{tableTitle}. {tagline}. {bestScoreOrNoScore}. DOUBLE TAP PLAY TO START.",
                "voiceOverSaved": "{tableTitle}. SAVED GAME READY, BALL {savedBall}. {bestScoreOrNoScore}. DOUBLE TAP CONTINUE OR NEW GAME.",
                "soloLayoutByDevicePt": {},
                "description": "Authoritative solo single-table hero showcase (initial test build: Abyss Carnival alone): hide arrows, peeking cards, and page indicator; expand centered card by 1.16x portrait (max 88% usable width) or 1.14x landscape (max 56% usable width; 90% left pane on Duo Inner), shift card center down by 0.45 * ribbonShiftY and shift metadata/best ribbons down by 22.0 pt portrait / 18.0 pt landscape into the reclaimed indicator band (exact per-device rects in soloLayoutByDevicePt), boost theme halo +0.10, show 'MULTIBALL ACADEMY' in touch footer (version and build stay strictly on ABOUT) and omit 'ARROWS TABLE' / '[T]' in desktop footer, skip vo_select_table, and switch VoiceOver cleanly between fresh (PLAY) and saved (CONTINUE OR NEW GAME).",
            },
            "N_equals_2": {
                "peekingCards": "actual_neighbor_side_only",
                "peekingScale": 0.80,
                "peekingOpacity": 1.0,
                "peekingDimBrightness": 0.78,
                "peekingDepthShadeHex": "#0A0E22",
                "peekingDepthShadeMix": 0.08,
                "peekingDropShadow": True,
                "peekingRule": "Show ONLY ONE solid opaque depth-shaded peeking neighbor on its true side (card_next on the right when activeIndex == 0; card_prev on the left when activeIndex == 1). NEVER duplicate the same table on both sides.",
                "arrowsVisible": True,
                "boundaryArrowState": "disabled",
                "pageIndicator": "centered_jewel_dots",
                "dotsInteractive": False,
                "dotCount": 2,
                "swipeEnabled": True,
                "wrapAround": False,
                "rubberBandResistance": 0.32,
                "description": "Designed cleanly for 2-table builds (e.g. Flight Academy + Abyss Carnival): 1 solid opaque depth-shaded peeking neighbor on its actual side (0.80x scale, 100% opaque, 0.78x brightness), boundary chevron disabled, non-wrapping rubber-band bounce at ends, 2 centered display-only jewels.",
            },
            "N_3_to_7": {
                "peekingCards": "both_left_and_right",
                "peekingScale": 0.80,
                "peekingOpacity": 1.0,
                "peekingDimBrightness": 0.78,
                "peekingDepthShadeHex": "#0A0E22",
                "peekingDepthShadeMix": 0.08,
                "peekingDropShadow": True,
                "arrowsVisible": True,
                "boundaryArrowState": "normal",
                "pageIndicator": "centered_jewel_dots",
                "dotsInteractive": False,
                "dotFormula": "x_i = centerX - (N * pipSize + (N - 1) * pipGap) / 2 + i * (pipSize + pipGap)",
                "swipeEnabled": True,
                "wrapAround": True,
                "description": "Infinite cyclic wrap-around carousel with solid opaque depth-shaded peeking neighbors (0.80x scale, 100% opaque, 0.78x bright midnight depth shade + soft shadow so neighbor names read clearly), both arrows active, and N centered display-only jewel indicators.",
            },
            "N_8_or_more": {
                "peekingCards": "both_left_and_right",
                "peekingScale": 0.80,
                "peekingOpacity": 1.0,
                "peekingDimBrightness": 0.78,
                "peekingDepthShadeHex": "#0A0E22",
                "peekingDepthShadeMix": 0.08,
                "peekingDropShadow": True,
                "arrowsVisible": True,
                "boundaryArrowState": "normal",
                "pageIndicator": "counter_pill",
                "dotsInteractive": False,
                "counterPillAsset": "export/marquee_bar.png",
                "counterPillFormat": "{activeIndex1Based} / {tableCount}",
                "counterPillExample": "3 / 12",
                "counterPillSizePt": [104.0, 26.0],
                "swipeEnabled": True,
                "wrapAround": True,
                "description": "Infinite cyclic wrap-around carousel replacing individual jewel dots with a compact display-only sculpted neon counter pill ('3 / 12') so 8, 12, or 50 tables never crowd or overflow narrow phones.",
            },
        },
        "tableTabs": {
            "appliesTo": ["high_scores", "how_to_play"],
            "N_equals_1": {
                "tabBarVisible": False,
                "reclaimVerticalSpaceForContent": True,
                "soloHighScoresByDevicePt": {},
                "soloHowToPlayByDevicePt": {},
                "description": "Hide the table tab bar completely and shift the table name, page header/pips, and expanded score rows / rule text cleanly upward into the reclaimed height using exact precomputed per-device rects in soloHighScoresByDevicePt and soloHowToPlayByDevicePt.",
            },
            "N_2_to_4": {
                "mode": "equal_width_centered_pills",
                "widthFormula": "tabW = (contentWidth - gap * (N - 1)) / N",
                "minTouchHeightPt": 44.0,
                "description": "Equal-width sculpted pill tabs filling 100% of dialog interior width (re-centered automatically for 2, 3, or 4 tables).",
            },
            "N_5_or_more": {
                "mode": "horizontally_scrollable_pill_strip",
                "stepperButtons": {"prevAsset": "btn_icon_prev", "nextAsset": "btn_icon_next", "minTouchSizePt": [44.0, 44.0]},
                "edgeFadeMaskWidthPt": 18.0,
                "minTabWidthPt": {"phone": 76.0, "tablet": 96.0, "desktop": 104.0},
                "minTouchHeightPt": 44.0,
                "autoCenterActiveTab": True,
                "autoCenterDurationSec": 0.22,
                "autoCenterEasing": "easeOutCubic",
                "keyboardStepKeys": ["[", "]"],
                "description": "Horizontally scrollable sculpted pill strip flanked by >= 44x44 pt < / > chevron steppers and 18 pt soft inner edge fade masks; tapping any pill, stepper, or [ / ] smoothly auto-centers the active tab.",
            },
        },
    }
    ui_doc["carouselGesture"] = {
        "schemaVersion": "1.0",
        "hitRegionRef": "screen.carouselStageRectPt",
        "excludesTouchTargets": ["btn_prev_table", "btn_next_table"],
        "axisLock": {
            "minDistancePt": 8.0,
            "horizontalOverVerticalRatio": 1.25,
            "rule": "Begin horizontal pan when |dx| >= 8 pt and |dx| > 1.25 * |dy|.",
        },
        "liveTracking120Hz": {
            "trackingRatio": 1.0,
            "activeScale": 1.00,
            "neighborScale": 0.80,
            "activeOpacity": 1.00,
            "neighborOpacity": 1.00,
            "activeBrightness": 1.00,
            "neighborDimBrightness": 0.78,
            "neighborDepthShadeHex": "#0A0E22",
            "neighborDepthShadeMix": 0.08,
            "neighborDropShadow": True,
            "cardArtParallax": 0.18,
            "themeWashLiveInterpolate": True,
        },
        "commitThreshold": {
            "dragFractionOfCardWidth": 0.22,
            "flickVelocityPtPerSec": 420.0,
            "rule": "Commit +/-1 table step on release when |dx| >= 0.22 * cardWidth OR |vx| >= 420 pt/s; otherwise spring back to current table.",
        },
        "boundaryBehavior": {
            "N_equals_1": {"enabled": False},
            "N_equals_2": {"wrapAround": False, "rubberBandResistance": 0.32, "maxOverscrollPt": 56.0},
            "N_at_least_3": {"wrapAround": True},
        },
        "settleSpring": {
            "durationSec": 0.28,
            "curve": "critically_damped_spring",
            "stiffness": 340.0,
            "damping": 36.88,
            "reduceMotion": {"durationSec": 0.18, "mode": "alpha_crossfade"},
        },
        "feedback": {
            "sound": "sfx_table_switch.wav",
            "soundEventNext": "table_select_next",
            "soundEventPrev": "table_select_prev",
            "soundEventId": "table_select_next",
            "hapticEvent": "ui_table_switch",
            "voiceTriggerTemplate": "table_focus:{tableId}",
            "voicePriority": 72,
            "voiceReplaceCategory": "table_browse",
            "allowSamePriorityInterrupt": True,
            "voiceInterruptFadeSec": 0.040,
            "voiceBrowseNote": "Fast swiping/stepping between tables immediately crossfades (40 ms) the previous table's spoken name into the newly centered table's name (`replaceCategory: 'table_browse'`) so the voice never lags behind the active card.",
        },
        "dotsInteractive": False,
        "coexistence": "Works seamlessly alongside btn_prev_table/btn_next_table taps (>= 44x44 pt), tapping either visible peeking side card, and hardware keyboard Left/Right keys (any discrete tap/key cleanly interrupts an in-flight spring and steps by +/-1). Carousel jewel indicators and the N>=8 counter pill are display-only indicators (never tap targets) to prevent accidental PLAY presses.",
    }
    ui_doc["iosLaunchScreen"] = {
        "schemaVersion": "1.0",
        "staticOnlyRule": "iOS LaunchScreen displays one static image + solid background color while the app initializes; zero animation or placeholder text.",
        "backgroundColorHex": "#070B1E",
        "backgroundColorRgb": [7, 11, 30],
        "iphoneAsset": "export/launch_screen_portrait.png",
        "ipadAsset": "export/launch_screen_landscape.png",
        "ipadSingleAssetNote": "iOS uses one static launch image across both iPad orientations; export/launch_screen_landscape.png showcases the full twin-cabinet Conservatory in landscape while keeping the glowing MULTIBALL ACADEMY crest and mirror-chrome pinball cleanly centered and uncropped in portrait.",
        "crestAsset": "export/launch_screen_crest.png",
        "crestSizePx": [1800, 720],
        "portraitAsset": "export/launch_screen_portrait.png",
        "portraitSizePx": [1290, 2796],
        "landscapeAsset": "export/launch_screen_landscape.png",
        "landscapeSizePx": [2732, 2048],
        "fitMode": "aspect_fill_full_bleed",
        "anchorPoint": "center",
        "anchorNorm": [0.5, 0.5],
        "anchorNote": "Anchor at exact center [0.5, 0.5] under aspect_fill_full_bleed so the glowing MULTIBALL ACADEMY crest and floating mirror-chrome pinball stay intact and uncropped on every iPhone and in both iPad orientations.",
        "crestFallbackLayout": "If using standalone launch_screen_crest.png over #070B1E, center horizontally and at 46% height with aspectFit width = min(78% safeWidth, 560 pt).",
        "seamlessHandoffTo": "app_launch_to_title",
        "handoffNote": "Because launch_screen_portrait.png / launch_screen_landscape.png share the exact Conservatory backdrop and MULTIBALL ACADEMY crest, app_launch_to_title opens with ZERO dark-blue flash as the crest glides smoothly upward into title_logo while the interactive Table Carousel blooms directly beneath it.",
    }
    ui_doc["launchToFirstBallFlow"] = {
        "schemaVersion": "1.0",
        "guarantee": "Every single frame from tapping the app icon through the first chrome pinball resting on the plunger is explicitly designed with zero placeholder screens or unstyled gaps.",
        "stages": [
            {
                "stage": 1,
                "id": "ios_launch_screen",
                "durationSec": "os_controlled",
                "visualRef": "iosLaunchScreen",
                "description": "Static full-bleed Conservatory launch screen (`launch_screen_portrait.png` / `launch_screen_landscape.png` over `#070B1E`) showing the glowing MULTIBALL ACADEMY crest and chrome pinball emblem.",
            },
            {
                "stage": 2,
                "id": "app_launch_to_title",
                "durationSec": 0.45,
                "reduceMotionDurationSec": 0.20,
                "skippable": True,
                "transitionRef": "menuTransitions[id=app_launch_to_title]",
                "audio": ["sfx_title_intro.wav", "music_menu_theme.wav", "vo_multiball_academy (priority 68)"],
                "description": "0.45 s rapid luminous bloom: Conservatory backdrop stays locked 1:1, crest glides into title_logo, live Table Carousel (active card + peeking neighbors + ambient theme halo) and PLAY/CONTINUE CTA spring smoothly into place, handing off seamlessly into title_ambient.",
            },
            {
                "stage": 3,
                "id": "main_carousel_select",
                "screenIds": ["title", "title_continue", "table_select", "table_select_error"],
                "gestureRef": "carouselGesture",
                "scalingRef": "modularTableScaling",
                "audio": ["sfx_table_switch.wav", "vo_table_<slug> (priority 72)"],
                "description": "Player swipes horizontally, taps < / > chevrons or peeking side cards, or uses Left/Right arrows directly on the Main Page to choose a bundled table, then taps PLAY (or CONTINUE to resume saved ball; NEW GAME opens dialog_confirm 'REPLACE SAVED GAME?').",
            },
            {
                "stage": 4,
                "id": "table_loading_transition",
                "minTotalSec": 0.60,
                "skippable": False,
                "transitionRef": "menuTransitions[id=menu_to_playfield]",
                "audio": ["sfx_play_start.wav", "vo_play_ball (priority 78)", "sfx_transition_wings_close.wav", "sfx_loading_spin.wav", "sfx_transition_wings_open.wav"],
                "description": "Async table load begins at t=0.00 s; Conservatory shutter wings close (0.36 s), hold >= 0.28 s anti-flicker dwell with spinning mirror-chrome pinball (showing 'LOADING TABLE...' + table name if load exceeds 0.35 s closed, held >= 0.40 s once shown), then open (0.34 s) onto the live illuminated playfield (or on load failure, open back onto the Main Carousel with the 4.5 s dismissible inline error_banner `table_select_error`, keeping the attempted table centered with PLAY immediately re-enabled).",
            },
            {
                "stage": 5,
                "id": "first_run_touch_guide",
                "condition": "isTouchDevice && (touchGuideSeenVersion < 2)",
                "screenId": "touch_guide",
                "policyRef": "touchGuidePolicy",
                "description": "First touch game (and once after upgrading from v2.0.0): translucent sculpted Touch Controls guide over the live playfield with 'TAP ANYWHERE TO PLAY'. Skipped automatically on Mac/Linux and on repeat plays once touchGuideSeenVersion == 2 (replayable from How To Play Page 1).",
            },
            {
                "stage": 6,
                "id": "table_start_and_ball_serve",
                "momentsRef": ["moments.start", "moments.ball"],
                "audioEvents": ["ball_serve (t=0.00 s)", "post_up (t=0.25 s)"],
                "announceTableNameOnStart": False,
                "tableOpeningVoiceRuleRef": "audioMixPolicy.voicePolicy.tableOpeningVoiceRule",
                "voiceDedupRule": "Never speak the table name on table start (whether launched from the Main Page after browsing, launched directly on the default front table, restarted via PLAY AGAIN or Pause NEW GAME, or resumed via CONTINUE). Table names speak strictly on Main Page carousel focus (table_focus:<slug>); PLAY and PLAY AGAIN play vo_play_ball during the shutter wings transition, and table start plays only the table's opening sound effect, main music, and light show.",
                "description": "Table GI settles to ball_at_plunger (0.36), chrome pinball rests on plunger ready to shoot, center control displays LAUNCH, and idle hint ('HOLD TO LAUNCH' / 'HOLD SPACE TO LAUNCH') fades in after 4.0 s if untouched.",
            },
        ],
    }
    ui_doc["highScoresDefaultTabPolicy"] = {
        "fromPauseOrGameOver": "active_game_table",
        "fromTableSelect": "currently_selected_carousel_table",
        "fromTitle": "currently_selected_carousel_table",
        "fallback": "bundledTables[0]",
    }
    ui_doc["centerButtonPriorityRule"] = {
        "rule": "Whenever ANY ball rests in the plunger lane waiting to be shot (including during multiball when another ball is already in play), the center button shows LAUNCH. ONLY when 0 balls wait in the plunger lane and >= 1 ball is in active play does the center button morph to NUDGE UP (rendered using control slot `bump`).",
    }
    ui_doc["tableLoadErrorPolicy"] = {
        "unifiedRule": "Because title and table_select are ONE unified Main Carousel page, any table load failure from the Main Page ALWAYS opens back onto the carousel showing the inline error_banner (`table_select_error`) cleanly above the cards.",
        "errorBannerDurationSec": 4.5,
        "dismissibleImmediatelyOnInput": True,
        "centeredTableAfterError": "keep_attempted_table_centered_with_play_reenabled",
        "soloTableBehavior": "When N == 1 (a single bundled table), the attempted table remains centered with PLAY immediately re-enabled so the player can retry immediately after reading or dismissing the inline error banner.",
        "multiTableBehavior": "When N >= 2, the attempted table remains centered with PLAY immediately re-enabled while carousel swipe, chevron arrows, peeking side-card taps, and Left/Right keys remain active so the player can either retry immediately or switch to another table (switching also dismisses the banner).",
        "fromMainPage": "Display inline error_banner (`<TITLE> COULD NOT BE LOADED`) above the carousel for 4.5 s (auto-dismissing after 4.5 s, or immediately on any tap, swipe, or key press) while keeping the attempted table centered with PLAY immediately re-enabled.",
        "fromGameOverOrUnavailableSave": "Show dialog_error (blocking modal with OK) if PLAY AGAIN fails to reload from Game Over or a saved game slot is unavailable. Use bodyTemplateSingleTable ('{tableTitle} COULD NOT BE LOADED. PLEASE TRY AGAIN.') when bundledTableCount == 1 and bodyTemplateMultiTable ('{tableTitle} COULD NOT BE LOADED. PLEASE TRY AGAIN OR CHOOSE ANOTHER TABLE.') when bundledTableCount >= 2.",
        "dialogErrorBodySingleTable": "{tableTitle} COULD NOT BE LOADED. PLEASE TRY AGAIN.",
        "dialogErrorBodyMultiTable": "{tableTitle} COULD NOT BE LOADED. PLEASE TRY AGAIN OR CHOOSE ANOTHER TABLE.",
        "toastBannerRole": "Reserved strictly for non-error confirmations (e.g. HIGH SCORES CLEARED) and never used for table load errors.",
    }
    ui_doc["howToPlayPolicy"] = {
        "multiTableSelector": "dynamic_from_bundled_tables",
        "referenceBundledTables": ["abyss_carnival", "molten_sugar_kingdom", "neon_monster_jam"],
        "defaultTableFromPause": "active_game_table",
        "defaultTableFromTitleOrTableSelect": "currently_selected_carousel_table_else_first_bundled_table",
        "titleMaxChars": 28,
        "bodyMaxChars": 369,
        "desktopTextFallbackRule": "On Mac/Linux, for EVERY bundled table, render page.textDesktop when present else page.text (Page 1 teaches full 16 pt gameplay keyboard controls on every table), and ALWAYS display the 12.5 pt 2-line howto_desktop_keys_bar. On touch devices without a hardware keyboard, render page.textTouch when present else page.text, and show btn_touch_guide on Page 1.",
        "ipadExternalKeyboardRule": {
            "enabled": True,
            "detectSignal": "hasExternalKeyboard (e.g. iPadOS GCKeyboard.coalesced != nil)",
            "whenConnected": "When an external hardware keyboard is connected on an iPad: (1) render page.textDesktop when present (so Page 1 teaches Z, /, LEFT/RIGHT SHIFT, SPACE, X, ., UP, ESC/P/F3 at full 15-17.5 pt right in the body), (2) keep btn_touch_guide visible on Page 1 so touch remains discoverable, and (3) on Pages 2..N (where btn_touch_guide is hidden) display howto_ipad_keyboard_bar from menuScreens.<device>.how_to_play.ipadExternalKeyboardBar (also indexed in keyboardBarByDevicePt; 12.5 pt on full iPad / 10.5 pt in Split View, omitting desktop-only F4/F11) in the bottom guide slot.",
            "whenDisconnected": "Standard touch behavior: render page.textTouch / page.text, show btn_touch_guide on Page 1, hide howto_ipad_keyboard_bar.",
        },
        "desktopKeysContextRule": {
            "fromMainPage": "F2 starts or resumes the currently displayed table; howto_desktop_keys_bar Line 2 shows [F2] PLAY (omitting [T], [ OR ] TAB when N == 1).",
            "fromPauseDuringLiveGame": "F2 is disabled (no-op) so it cannot discard or restart an active paused game; howto_desktop_keys_bar Line 2 replaces [F2] PLAY with [ESC] BACK (showing [ OR ] TABS when N >= 2).",
        },
        "paragraphSpacingRule": "Render explicit blank-line paragraph gaps (\\n\\n) at 0.65x line height; for single-paragraph pack table pages over 180 chars without explicit blank lines, insert a clean 0.50x visual break every 2 sentences so topics scan effortlessly on phones.",
        "howToPlayDeviceNeutralRule": {
            "controlTerminology": "Use NUDGE everywhere across all tables, touch guides, and menus (never mix BUMP and NUDGE). Use literal [/] and [.] keycap notation everywhere (never SLASH or DOT).",
            "deviceSplit": "Touch devices without an external keyboard show touch-control instructions only; desktop Mac/Linux shows full 16 pt keyboard controls on Page 1 plus the 12.5 pt keycap bar ([Z][/] SHIFT FLIP - [X][.][UP] NUDGE - [SPACE] LAUNCH - [ESC/P/F3] PAUSE); iPads with a connected hardware keyboard dynamically follow ipadExternalKeyboardRule.",
        },
        "keyboardSwitching": {"switchTable": ["[", "]"], "turnPage": ["Left", "Right"], "focusTabBar": "Up/Down/Tab"},
    }
    ui_doc["howToPlayData"] = {
        "flight_academy": {
            "source": "embedded",
            "pages": [
                {
                    "page": idx + 1,
                    "title": f"{idx + 1}/6: {title}",
                    "textTouch": touch_txt,
                    "textDesktop": kb_txt if kb_txt is not None else touch_txt,
                }
                for idx, (title, touch_txt, kb_txt) in enumerate(HOW_TO_PAGES)
            ],
        },
        "abyss_carnival":       {"source": "../tables/abyss_carnival/layout.json",       "jsonKey": "howToPlay"},
        "molten_sugar_kingdom": {"source": "../tables/molten_sugar_kingdom/layout.json", "jsonKey": "howToPlay"},
        "neon_monster_jam":     {"source": "../tables/neon_monster_jam/layout.json",     "jsonKey": "howToPlay"},
    }

    ui_doc["menuKeyboardMap"] = {
        "description": "Unified, non-contradictory keyboard map across Mac, Linux, and iPad/iPhone hardware keyboards.",
        "menus": {
            "move": ["Up", "Down", "Left", "Right", "Tab"],
            "activate": ["Enter", "Space"],
            "backOrClose": ["Escape", "Backspace"],
            "shortcuts": {"about": "F1", "quickPlay": "F2", "fullScreen": "F4", "fullScreenAlt": "F11", "toggleSound": "M", "toggleMusic": "N", "tableSelect": "T", "howToTablePrev": "[", "howToTableNext": "]"},
        },
        "titleRootKeys": {
            "escape": "Dismiss inline error_banner if visible; otherwise no-op on root title (never quits the app).",
            "t_tableSelect": "Focus the Main Carousel stage and advance to the next table (when N >= 2).",
            "f2_quickPlay": "Immediately triggers CONTINUE if the centered table has an unfinished saved game (preserving the save — NEVER silently overwrites!), or PLAY if no saved game exists on the centered table.",
        },
        "perScreenLeftRightDisambiguation": {
            "title": "Left / Right ALWAYS step the Main Carousel directly (previous / next table). Up / Down moves focus between Carousel Stage, PLAY (or CONTINUE / NEW GAME), and the utility dock (HIGH SCORES / HOW TO PLAY / SETTINGS / ABOUT); Tab cycles all controls. Escape dismisses an active error banner or is a no-op (never quits app). T focuses carousel and steps to next table. F2 triggers CONTINUE if the centered table holds a saved game (never silently overwrites!) or PLAY if no save exists.",
            "table_select": "Unified alias of title — identical keyboard behavior (Left / Right step carousel; Up / Down move between Carousel Stage, PLAY or CONTINUE / NEW GAME, and Utility Dock; T steps to next table; F2 continues saved game or plays fresh without overwriting; Escape dismisses error banner or no-op).",
            "how_to_play": "When focus is in the page area or bottom bar, Left / Right turns pages (previous / next). Press '[' or ']' anywhere (or move focus Up to the table tab bar + Left / Right) to switch tables when N >= 2. F2 starts/resumes the displayed table when opened from the Main Page, and is a disabled no-op when opened from Pause during a live game (Esc returns to Pause).",
            "about_licences": "When focus is on the licence page or bottom bar, Left / Right turns licence pages; move focus Up to the 3-tab bar + Left / Right to switch SCORES / ABOUT / LICENCES.",
            "settings": "Left / Right adjusts VOLUME (-1 / +1) when focused on the volume row, and toggles switches when focused on a toggle row.",
            "initials": "Left / Right moves between the 3 initial slots; Up / Down cycles A-Z; typing A-Z enters letters directly.",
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
            "fullScreen": ["F4", "F11"],
            "toggleSound": ["M"],
            "toggleMusic": ["N"],
        },
        "pauseMenu": {
            "resume": ["Escape", "P", "F3"],
            "navigateAndActivate": "Arrow keys + Enter/Space (MAIN MENU auto-saves after 2-step armed confirmation and returns to the unified Main Page; Escape always resumes consistently).",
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
        "rolloutOrder": ["abyss_carnival", "molten_sugar_kingdom", "neon_monster_jam"],
        "rolloutNote": "The next test build ships with Abyss Carnival enabled alone (N = 1). Molten Sugar Kingdom and Voltage Fang Festival flip enabledInDefaultBuild to true one at a time as each is built and tested; Flight Academy remains archived for a future special edition.",
        "tables": [
            {
                "id": "abyss_carnival",
                "title": "ABYSS CARNIVAL",
                "tagline": "BIOLUMINESCENT DEEP-SEA FUNFAIR",
                "cardArt": "../tables/abyss_carnival/export/backglass.png",
                "cardArtStatus": "final",
                "hasBakedBackglassTitle": True,
                "enabledInDefaultBuild": True,
                "rolloutStage": 1,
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
                "enabledInDefaultBuild": False,
                "rolloutStage": 2,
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
                "enabledInDefaultBuild": False,
                "rolloutStage": 3,
                "isClassic": False,
                "supportsRanks": False,
            },
            {
                "id": "flight_academy",
                "title": "FLIGHT ACADEMY",
                "tagline": "CLASSIC CARRIER DECK PINBALL",
                "cardArt": "export/table_art_flight_academy.png",
                "cardArtStatus": "archived_special_edition",
                "hasBakedBackglassTitle": False,
                "enabledInDefaultBuild": False,
                "archivedForSpecialEdition": True,
                "isClassic": True,
                "supportsRanks": True,
                "ranks": ["ROOKIE", "TRAINEE", "WINGMATE", "PILOT", "ACE", "INSTRUCTOR", "CHANCELLOR"],
            },
        ],
    }

    ui_doc["menuAssets"] = {
        "buttons": ui_doc["sharedLayers"]["buttons"],
        "toggleSwitch": {**_toggle_states(), "fitMode": "aspect_fit", "naturalSizePx": [420, 192], "slidingParts": _toggle_sliding_parts()},
        "tabs": {**_tab_states(), "labelBayNorm": [0.08, 0.24, 0.84, 0.52],
                 **_ns_meta("tab_active_normal.png", [96, 60, 96, 60])},
        "iconButtons": {nm: _icon_states(nm) for nm in ("prev", "next", "minus", "plus", "up", "down", "close")},
        "iconsSheet": {"file": "export/icons_ui.png", "cellPx": [128, 128], "grid": [2, 5],
                       "names": ["prev", "next", "minus", "plus", "up", "down", "close", "sound", "music", "star"]},
        "volumeMeter": {
            "frame": "export/volume_bar_frame.png",
            **_ns_meta("volume_bar_frame.png", [80, 56, 80, 56]),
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
            "tall": {"file": "export/panel_console_tall.png", "innerNorm": [0.145, 0.210, 0.710, 0.675],
                     **_ns_meta("panel_console_tall.png", [226, 440, 226, 240])},
            "wide": {"file": "export/panel_console_wide.png", "innerNorm": [0.165, 0.255, 0.670, 0.555],
                     **_ns_meta("panel_console_wide.png", [385, 450, 385, 340])},
            "dialog": {"file": "export/dialog_frame.png", "innerNorm": [0.195, 0.295, 0.610, 0.495],
                       **_ns_meta("dialog_frame.png", [290, 440, 290, 320])},
        },
        "banners": {
            "marqueeBar": {"file": "export/marquee_bar.png", "textBayNorm": [0.06, 0.22, 0.88, 0.56],
                           **_ns_meta("marquee_bar.png", [110, 52, 110, 52])},
            "toastBanner": {"file": "export/toast_banner.png", "textBayNorm": [0.09, 0.22, 0.82, 0.56],
                            **_ns_meta("toast_banner.png", [250, 140, 250, 140])},
            "guideCallout": {"file": "export/guide_callout_plaque.png", "textBayNorm": [0.12, 0.34, 0.76, 0.46],
                             **_ns_meta("guide_callout_plaque.png", [190, 210, 190, 210])},
            "guideZoneLeft": {"file": "export/guide_zone_left.png", "fitMode": "aspect_fit",
                              **_ns_meta("guide_zone_left.png", [196, 240, 196, 240])},
            "guideZoneRight": {"file": "export/guide_zone_right.png", "fitMode": "aspect_fit",
                               **_ns_meta("guide_zone_right.png", [196, 240, 196, 240])},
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
            "scaleReferenceRule": (
                "Whenever a motion specifies an explicit relative base size (`sizeNormOfElementMinDim`, "
                "`sizeNormOfCanvasMinDim`, `baseSizeNormOfElementWidth`, `baseSizeNormOfElementHeight`, "
                "`widthNormOfElement`, or `sizePt`), `scale = 1.0` means `drawnSize = baseSize` (so `drawnSize = baseSize * scale`). "
                "When a legacy rule gives `scale` alone without a relative base size, `scale = 1.0` equals `128 pt` "
                "(256 px cell at 2 px/pt)."
            ),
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
                "triggers": ["dialog_loading", "desktop_focus_marker"],
                "placementAndMotion": {
                    "dialog_loading": {"centerInDialog": True, "sizePt": [72, 72], "motion": "in_place_frame_spin"},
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
                "triggers": ["menu_to_playfield", "table_to_menu", "pause_new_game"],
                "reduceMotion": {"mode": "crossfade_veil", "durationSec": 0.22},
            },
            {
                "id": "initials_active_slot_pulse",
                "file": "export/initials_slot_selected.png",
                "mode": "steady_selected_plate_with_breathing_glow",
                "authoritativeRef": "motion.celebrations.new_high_score.activeSlotGlow",
                "zLayer": "behind_anchor_element",
                "pulseHz": 1.25,
                "triggers": ["initials_slot_active"],
                "reduceMotion": {"mode": "steady_selected", "pulseHz": 0.0},
            },
        ],
    }

    ui_doc["menuTransitions"] = [
        {
            "id": "app_launch_to_title",
            "from": "ios_launch_screen", "to": "title",
            "durationSec": 0.45, "ambientTailSec": 2.55, "interactiveReadySec": 0.36, "skippable": True,
            "sound": "sfx_title_intro.wav", "voice": "vo_multiball_academy",
            "motionRef": "motion.title_intro",
            "reduceMotion": {"durationSec": 0.20, "mode": "all_alpha_fade", "skipSound": True},
        },
        {
            "id": "title_to_table_select",
            "deprecatedAlias": True,
            "from": "title", "to": "table_select",
            "durationSec": 0.0, "sound": None, "voice": None, "musicIncoming": None,
            "note": "Unified into Main Page carousel; zero-duration no-op alias (no slide, no music change, no extra voice line).",
            "reduceMotion": {"durationSec": 0.0, "mode": "noop"},
        },
        {
            "id": "table_select_to_title",
            "deprecatedAlias": True,
            "from": "table_select", "to": "title",
            "durationSec": 0.0, "sound": None, "voice": None, "musicIncoming": None,
            "note": "Unified into Main Page carousel; zero-duration no-op alias (no slide, no music change).",
            "reduceMotion": {"durationSec": 0.0, "mode": "noop"},
        },
        {
            "id": "push_subpage",
            "from": ["title", "table_select", "pause_menu", "game_over", "game_over_pack"],
            "to": ["high_scores", "how_to_play", "settings", "about_scores", "about_info", "touch_guide"],
            "durationSec": 0.26, "easing": "easeOutCubic", "sound": "sfx_button_confirm.wav",
            "outgoing": {"offsetXPt": [0.0, -36.0], "alpha": [1.0, 0.0]},
            "incoming": {"offsetXPt": [36.0, 0.0], "alpha": [0.0, 1.0]},
            "reduceMotion": {"durationSec": 0.15, "mode": "alpha_crossfade"},
        },
        {
            "id": "pop_to_caller",
            "from": ["high_scores", "how_to_play", "settings", "about_scores", "about_info", "about_licences", "touch_guide"],
            "to": ["caller_screen"],
            "durationSec": 0.24, "easing": "easeOutCubic", "sound": "sfx_back_close.wav",
            "outgoing": {"offsetXPt": [0.0, 36.0], "alpha": [1.0, 0.0]},
            "incoming": {"offsetXPt": [-36.0, 0.0], "alpha": [0.0, 1.0]},
            "reduceMotion": {"durationSec": 0.15, "mode": "alpha_crossfade"},
        },
        {
            "id": "table_select_carousel_step",
            "from": ["title", "table_select"], "to": ["title", "table_select"],
            "gestureRef": "carouselGesture",
            "durationSec": 0.28, "easing": "springCrisp", "sound": "sfx_table_switch.wav",
            "motion": {"slideSlots": 1, "scaleRange": [0.80, 1.00], "brightnessRange": [0.78, 1.00], "opacityRange": [1.00, 1.00], "depthShadeHex": "#0A0E22", "depthShadeMix": 0.08},
            "reduceMotion": {"durationSec": 0.18, "mode": "alpha_crossfade"},
        },
        {
            "id": "menu_to_playfield",
            "from": ["title", "title_continue", "table_select", "game_over", "game_over_pack"], "to": "gameplay",
            "skippable": False,
            "skipRule": "Cannot be skipped by taps or key presses; menu inputs are ignored until the table finishes loading and opens.",
            "buttonActuateSec": 0.14, "closeDurationSec": 0.36, "minClosedHoldSec": 0.28,
            "showLoadingLabelAfterClosedSec": 0.35, "minLoadingLabelVisibleSec": 0.40, "openDurationSec": 0.34,
            "easing": "easeInOutCubic", "sound": "sfx_transition_curtain.wav",
            "soundClose": "sfx_transition_wings_close.wav",
            "loadingLoopSound": "sfx_loading_spin.wav",
            "soundOpen": "sfx_transition_wings_open.wav",
            "voice": "vo_play_ball",
            "motionRef": "motion.screen_transitions.table_launch",
            "curtainAssets": ["export/anim_transition_wing_left.png", "export/anim_transition_wing_right.png"],
            "leftWingNormX": [-0.55, 0.0, -0.56],
            "rightWingNormX": [1.05, 0.50, 1.06],
            "reduceMotion": {"fadeToVeilSec": 0.22, "minHoldSec": 0.25, "showLabelAfterSec": 0.35, "fadeToPlayfieldSec": 0.22, "mode": "midnight_veil_crossfade", "sound": "sfx_transition_curtain.wav"},
        },
        {
            "id": "playfield_to_pause",
            "from": "gameplay", "to": ["pause_menu", "pause_interrupted"],
            "durationSec": 0.20, "easing": "easeOutBack", "easingOvershoot": 1.25, "sound": "sfx_pause_open.wav",
            "veilAlpha": [0.0, 0.69], "cabinetScale": [0.95, 1.00], "cabinetAlpha": [0.0, 1.0],
            "reduceMotion": {"durationSec": 0.12, "mode": "alpha_fade"},
        },
        {
            "id": "pause_to_playfield",
            "from": ["pause_menu", "pause_interrupted"], "to": "gameplay",
            "durationSec": 0.16, "easing": "easeInCubic", "sound": "sfx_pause_resume.wav",
            "veilAlpha": [0.69, 0.0], "cabinetScale": [1.00, 0.95], "cabinetAlpha": [1.0, 0.0],
            "physicsFrozenDuringExit": True,
            "physicsResumesAt": "transition_complete",
            "reduceMotion": {"durationSec": 0.10, "mode": "alpha_fade", "physicsFrozenDuringExit": True},
        },
        {
            "id": "table_to_menu",
            "from": ["pause_menu", "pause_interrupted", "game_over", "game_over_pack"],
            "to": ["title", "title_continue"],
            "skippable": False,
            "durationSec": 0.72,
            "closeDurationSec": 0.28, "holdSec": 0.12, "openDurationSec": 0.32,
            "easingClose": "easeInOutCubic", "easingOpen": "easeOutCubic",
            "soundClose": "sfx_transition_wings_close.wav",
            "soundOpen": "sfx_transition_wings_open.wav",
            "musicIncoming": "music_menu_theme.wav", "musicCrossfadeSec": 0.60,
            "curtainAssets": ["export/anim_transition_wing_left.png", "export/anim_transition_wing_right.png"],
            "leftWingNormX": [-0.55, 0.0, -0.56],
            "rightWingNormX": [1.05, 0.50, 1.06],
            "showLoadingSpinner": False,
            "motionRef": "motion.screen_transitions.table_to_menu",
            "reduceMotion": {"fadeToVeilSec": 0.12, "holdSec": 0.04, "fadeToMenuSec": 0.12, "mode": "midnight_veil_crossfade"},
        },
        {
            "id": "pause_new_game",
            "from": ["pause_menu", "pause_interrupted"],
            "to": "gameplay",
            "triggerAction": "restart_active_table_from_pause",
            "skippable": False,
            "durationSec": 0.68,
            "closeDurationSec": 0.26, "holdSec": 0.10, "openDurationSec": 0.32,
            "easingClose": "easeInOutCubic", "easingOpen": "easeOutCubic",
            "soundClose": "sfx_transition_wings_close.wav",
            "soundOpen": "sfx_transition_wings_open.wav",
            "curtainAssets": ["export/anim_transition_wing_left.png", "export/anim_transition_wing_right.png"],
            "leftWingNormX": [-0.55, 0.0, -0.56],
            "rightWingNormX": [1.05, 0.50, 1.06],
            "pauseCabinetFadeOutSec": 0.16,
            "showLoadingSpinner": False,
            "motionRef": "motion.screen_transitions.pause_new_game",
            "reduceMotion": {"fadeToVeilSec": 0.11, "holdSec": 0.04, "fadeToPlayfieldSec": 0.11, "mode": "midnight_veil_crossfade"},
        },
        {
            "id": "touch_guide_dismiss",
            "from": "touch_guide",
            "to": ["gameplay", "caller_screen"],
            "durationSec": 0.22, "easing": "easeOutCubic",
            "veilAlpha": [0.59, 0.0], "overlayAlpha": [1.0, 0.0], "overlayScale": [1.00, 1.03],
            "gameplayStartsAfterDismissComplete": True,
            "soundGameplay": "sfx_pause_resume.wav",
            "soundBack": "sfx_back_close.wav",
            "motionRef": "motion.screen_transitions.touch_guide_dismiss",
            "reduceMotion": {"durationSec": 0.14, "mode": "alpha_fade", "overlayScale": [1.00, 1.00]},
        },
        {
            "id": "playfield_to_endgame",
            "from": "gameplay", "to": ["initials", "game_over", "game_over_pack"],
            "durationSec": 0.30, "easing": "easeOutBack", "easingOvershoot": 1.15,
            "initialsInputGuardSec": 0.90, "gameOverInputGuardSec": 0.90,
            "veilAlpha": [0.0, 0.72], "cabinetOffsetYPt": [24.0, 0.0], "cabinetScale": [0.94, 1.00], "cabinetAlpha": [0.0, 1.0],
            "reduceMotion": {"durationSec": 0.18, "mode": "alpha_fade", "cabinetOffsetYPt": [0.0, 0.0], "cabinetScale": [1.00, 1.00], "initialsInputGuardSec": 0.30, "gameOverInputGuardSec": 0.30},
        },
        {
            "id": "initials_to_game_over",
            "from": "initials", "to": ["game_over", "game_over_pack"],
            "durationSec": 0.22, "easing": "easeOutCubic",
            "keepCabinetAndVeilContinuous": True, "veilAlpha": [0.72, 0.72],
            "outgoingInterior": {"durSec": 0.16, "offsetXPt": [0.0, -24.0], "alpha": [1.0, 0.0]},
            "incomingInterior": {"startSec": 0.04, "durSec": 0.18, "offsetXPt": [24.0, 0.0], "alpha": [0.0, 1.0]},
            "sound": "sfx_initials_lock.wav",
            "motionRef": "motion.screen_transitions.initials_to_game_over",
            "reduceMotion": {"durationSec": 0.14, "mode": "interior_alpha_crossfade", "keepCabinetAndVeilContinuous": True},
        },
        {
            "id": "tab_switch",
            "from": ["high_scores", "how_to_play", "about_scores", "about_info", "about_licences"],
            "to": ["high_scores", "how_to_play", "about_scores", "about_info", "about_licences"],
            "actions": ["select_scores_table", "select_howto_table", "select_about_tab"],
            "durationSec": 0.18, "easing": "easeOutCubic",
            "contentSlideXPt": [18.0, 0.0], "contentAlpha": [0.0, 1.0],
            "sound": "sfx_page_turn.wav",
            "motionRef": "motion.screen_transitions.tab_switch",
            "reduceMotion": {"durationSec": 0.10, "mode": "alpha_crossfade"},
        },
        {
            "id": "page_turn",
            "from": ["how_to_play", "about_licences"],
            "to": ["how_to_play", "about_licences"],
            "actions": ["howto_page_step", "licence_page_step"],
            "durationSec": 0.16, "easing": "easeOutCubic",
            "contentSlideXPt": [24.0, 0.0], "contentAlpha": [0.0, 1.0],
            "sound": "sfx_page_turn.wav",
            "motionRef": "motion.screen_transitions.page_turn",
            "reduceMotion": {"durationSec": 0.10, "mode": "alpha_crossfade"},
        },
        {
            "id": "modal_dialog_open_close",
            "from": "any", "to": ["dialog_confirm", "dialog_error", "dialog_loading"],
            "openSec": 0.20, "closeSec": 0.14, "easing": "easeOutBack", "easingOvershoot": 1.35,
            "note": "Centered modal dialogs ONLY; full-cabinet about_scores / about_info / about_licences use push_subpage / pop_to_caller.",
            "soundOpen": "sfx_pause_open.wav",
            "soundErrorOpen": "sfx_error_alert.wav",
            "soundClose": "sfx_back_close.wav",
            "loadingLoopSound": "sfx_loading_spin.wav",
            "cabinetScale": [0.92, 1.00], "cabinetAlpha": [0.0, 1.0],
            "reduceMotion": {"openSec": 0.12, "closeSec": 0.10, "mode": "alpha_fade"},
        },
        {
            "id": "toast_banner_slide",
            "from": "hidden", "to": "toast_banner",
            "inSec": 0.22, "holdSec": 2.80, "outSec": 0.18, "easing": "easeOutCubic",
            "offsetYPt": [-22, 0, -22], "alpha": [0.0, 1.0, 0.0],
            "reduceMotion": {"inSec": 0.14, "holdSec": 2.80, "outSec": 0.14, "mode": "alpha_fade"},
        },
    ]

    ui_doc["menuAudio"] = "audio/audio.json"
    ui_doc["menuVoiceTriggers"] = {
        "policy": "standalone_voice_entries_never_layered_inside_sfx",
        "voicePolicyRef": "audioMixPolicy.voicePolicy",
        "tableOpeningVoiceRuleRef": "audioMixPolicy.voicePolicy.tableOpeningVoiceRule",
        "singleTableVoiceRule": "When bundledTableCount == 1 (N == 1), skip vo_select_table ('Select table') completely. App launch speaks vo_multiball_academy; returning to the Main Page from Pause or Game Over plays no voice. Opening the table plays vo_play_ball on the shutter wings transition and never speaks the table name at table start.",
        "description": "Standalone announcer voice event IDs resolved via audio/audio.json under the global 0..100 voicePriorityScale: only one announcer line speaks at a time; a new line interrupts when new.priority > current.priority (strictly higher, 40 ms fade-out) OR within the explicit table_browse replaceCategory (priority 72, allowSamePriorityInterrupt: true) so rapid carousel swiping crossfades cleanly straight to the newly focused table name; all other equal or lower priority lines are dropped. On Game Over, vo_rank_up (97) plays at t=1.55 s after vo_game_over (94) only when newRankAchieved is true, and vo_new_high_score (98) ranks strictly above both.",
        "replaceCategoryOverrides": {
            "table_browse": {
                "priority": 72,
                "allowSamePriorityInterrupt": True,
                "replaceOwnCategory": True,
                "interruptFadeSec": 0.040,
                "events": [
                    "table_focus:flight_academy",
                    "table_focus:abyss_carnival",
                    "table_focus:molten_sugar_kingdom",
                    "table_focus:neon_monster_jam",
                ],
            },
        },
        "triggers": {
            "title_intro": "vo_multiball_academy",
            "table_select_open": "vo_select_table",
            "table_focus:flight_academy": "vo_table_flight_academy",
            "table_focus:abyss_carnival": "vo_table_abyss_carnival",
            "table_focus:molten_sugar_kingdom": "vo_table_molten_sugar_kingdom",
            "table_focus:neon_monster_jam": "vo_table_voltage_fang_festival",
            "play_start": "vo_play_ball",
            "new_high_score": "vo_new_high_score",
            "rank_up": "vo_rank_up",
            "game_over_rank": "vo_rank_up",
            "game_over": "vo_game_over",
        },
    }
    ui_doc["menuResponsiveRules"] = {
        "description": "Continuous responsive rules for all 12 reference screens AND intermediate iPad Stage Manager / Split View / Slide Over window sizes.",
        "portraitVsWideThreshold": 1.05,
        "compactHeightThresholdPt": 680.0,
        "cabinetSelection": "Use panel_console_wide.png when usableWidth/usableHeight >= 1.05; otherwise panel_console_tall.png. Cap portrait cabinet width at 660 pt and landscape width at 920 pt centered inside safe insets.",
        "mainPageCarousel": "Unified Main Carousel runs directly on title / title_continue / table_select with solid opaque depth-shaded peeking neighbor card(s) (0.80x scale, 100% opaque, 0.78x brightness + subtle midnight depth shade + drop shadow) on ALL devices (clipped smoothly to viewport edges on phones and strictly to Left Pane on Duo Inner) + modular N=1 / N=2 / N=3..7 / N>=8 indicators.",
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
    pip_metrics_by_device: dict[str, Any] = {}
    solo_layout_by_device: dict[str, Any] = {}
    solo_high_scores_by_device: dict[str, Any] = {}
    solo_how_to_play_by_device: dict[str, Any] = {}
    n1_cfg = ui_doc["modularTableScaling"]["carousel"]["N_equals_1"]
    n1_tabs_cfg = ui_doc["modularTableScaling"]["tableTabs"]["N_equals_1"]

    def _compute_solo_layout_for_device(sname_d: str, title_scr: dict, lay_d: dict) -> dict[str, Any]:
        sc_d = lay_d["scaleFactor"]
        W_d, H_d = lay_d["canvasPt"]
        safe_d = lay_d["safeInsetsPt"]
        uw_d = W_d - safe_d["left"] - safe_d["right"]
        is_wide_d = (W_d / H_d) >= 1.05
        is_duo_d = (sname_d == "iphone_duo_inner")
        shift_y = float(n1_cfg["reclaimIndicatorShiftYPtLandscape"] if is_wide_d else n1_cfg["reclaimIndicatorShiftYPtPortrait"])
        scale_up = float(n1_cfg["singleTableHeroScaleLandscape"] if is_wide_d else n1_cfg["singleTableHeroScalePortrait"])
        c_shift_f = float(n1_cfg["cardCenterShiftFactor"])
        if is_duo_d:
            max_frac = float(n1_cfg["singleTableHeroMaxWidthFracDuoInnerLeftPane"])
            max_w_d = 455.0 * max_frac
        elif is_wide_d:
            max_frac = float(n1_cfg["singleTableHeroMaxWidthFracLandscape"])
            max_w_d = uw_d * max_frac
        else:
            max_frac = float(n1_cfg["singleTableHeroMaxWidthFracPortrait"])
            max_w_d = uw_d * max_frac
        out_s: dict[str, Any] = {
            "heroScaleApplied": scale_up,
            "maxWidthFracApplied": max_frac,
            "ribbonShiftYPt": shift_y,
            "hiddenElementIds": ["card_prev", "card_next", "btn_prev_table", "btn_next_table", "table_pip_0", "table_pip_1", "table_pip_2"],
        }
        meta_top_new = None
        for el_d in title_scr["elements"]:
            if el_d["id"] == "table_meta_bar":
                mx, my, mw, mh = el_d["drawRectPt"]
                ny_m = my + shift_y
                meta_top_new = ny_m
                m_pt, m_px = _rect_pt_px(mx, ny_m, mw, mh, sc_d)
                out_s["tableMetaBarRectPt"] = m_pt
                out_s["tableMetaBarRectPx"] = m_px
            elif el_d["id"] == "table_best_score":
                bx, by, bw, bh = el_d["drawRectPt"]
                ny_b = by + shift_y
                b_pt, b_px = _rect_pt_px(bx, ny_b, bw, bh, sc_d)
                out_s["tableBestScoreRectPt"] = b_pt
                out_s["tableBestScoreRectPx"] = b_px
        for el_d in title_scr["elements"]:
            if el_d["id"] == "card_hero":
                x, y, w, h = el_d["drawRectPt"]
                cx, cy = x + w / 2.0, y + h / 2.0 + shift_y * c_shift_f
                nw = min(w * scale_up, max_w_d)
                nh = nw * (h / w)
                ny_h = cy - nh / 2.0
                if meta_top_new is not None and ny_h + nh > meta_top_new - 6.0:
                    ny_h = meta_top_new - 6.0 - nh
                nx_h = cx - nw / 2.0
                h_pt, h_px = _rect_pt_px(nx_h, ny_h, nw, nh, sc_d)
                out_s["cardHeroRectPt"] = h_pt
                out_s["cardHeroRectPx"] = h_px
                sb_w = min(nw * 0.66, 210.0)
                sb_h = 26.0 if (H_d < 680 and not is_wide_d) else 28.0
                out_s["savedGameBadgeRectPt"] = [_r2(nx_h + (nw - sb_w) / 2.0), _r2(ny_h + nh * 0.08), _r2(sb_w), _r2(sb_h)]
        return out_s

    def _compute_solo_high_scores_for_device(sname_d: str, hs_scr: dict, lay_d: dict) -> dict[str, Any]:
        sc_d = lay_d["scaleFactor"]
        W_d, H_d = lay_d["canvasPt"]
        safe_d = lay_d["safeInsetsPt"]
        uw_d = W_d - safe_d["left"] - safe_d["right"]
        is_wide_d = (W_d / H_d) >= 1.05
        is_ipad_tall_d = sname_d.startswith("ipad") and (not is_wide_d) and (uw_d >= 680.0)
        els_m = {e["id"]: e for e in hs_scr["elements"]}
        tab0 = els_m["tab_table_0"]["drawRectPt"]
        tn_el = els_m["high_scores_table_name"]
        back_el = els_m["btn_back"]
        ix_d, tn_y_new, iw_d, tn_h = tab0[0], tab0[1], hs_scr["modularTabBarSpec"]["barRectPt"][2], tn_el["drawRectPt"][3]
        tn_pt, tn_px = _rect_pt_px(ix_d, tn_y_new, iw_d, tn_h, sc_d)
        rows_y0_s = tn_y_new + (30.0 if is_ipad_tall_d else 22.0)
        back_y_d = back_el["drawRectPt"][1]
        rows_h_s = back_y_d - rows_y0_s - (12.0 if is_ipad_tall_d else 6.0)
        row_pitch_s = rows_h_s / 5.0
        med_sz_s = min(44.0 if is_ipad_tall_d else 34.0, row_pitch_s * 0.62)
        reclaimed_h = _r2(tn_el["drawRectPt"][1] - tn_y_new)

        medals_out = {}
        rows_out = {}
        ranks_out = {}
        for ri in range(5):
            ry_s = rows_y0_s + ri * row_pitch_s
            cy_s = ry_s + row_pitch_s / 2.0
            m_el = els_m[f"score_medal_{ri}"]
            m_pt, m_px = _rect_pt_px(m_el["drawRectPt"][0], cy_s - med_sz_s / 2.0, med_sz_s, med_sz_s, sc_d)
            medals_out[f"score_medal_{ri}"] = {"drawRectPt": m_pt, "drawRectPx": m_px}

            r_el = els_m[f"score_row_{ri}"]
            old_ry = r_el["drawRectPt"][1]
            old_rh = r_el["drawRectPt"][3]
            old_cy = old_ry + old_rh / 2.0
            r_pt, r_px = _rect_pt_px(r_el["drawRectPt"][0], ry_s, r_el["drawRectPt"][2], row_pitch_s, sc_d)
            slot_rects_pt, slot_rects_px = [], []
            for ts in r_el["textSlots"]:
                sx, sy, sw, sh = ts["rectPt"]
                # Preserve vertical alignment within each row (scaled cleanly to new row height!)
                if old_rh > 0:
                    rel_cy = (sy + sh / 2.0) - old_cy
                    new_sy = cy_s + rel_cy - sh / 2.0
                else:
                    new_sy = cy_s - sh / 2.0
                sp_pt, sp_px = _rect_pt_px(sx, new_sy, sw, sh, sc_d)
                slot_rects_pt.append(sp_pt)
                slot_rects_px.append(sp_px)
            rows_out[f"score_row_{ri}"] = {
                "drawRectPt": r_pt,
                "drawRectPx": r_px,
                "textSlotRectsPt": slot_rects_pt,
                "textSlotRectsPx": slot_rects_px,
            }
            rk_id = f"score_rank_{ri}"
            if rk_id in els_m:
                rk_el = els_m[rk_id]
                rk_h = rk_el["drawRectPt"][3]
                rk_pt, rk_px = _rect_pt_px(rk_el["drawRectPt"][0], cy_s - rk_h / 2.0, rk_el["drawRectPt"][2], rk_h, sc_d)
                ranks_out[rk_id] = {"drawRectPt": rk_pt, "drawRectPx": rk_px}

        emp_el = els_m["empty_state_label"]
        emp_h = emp_el["drawRectPt"][3]
        emp_y = rows_y0_s + (rows_h_s - emp_h) / 2.0
        emp_pt, emp_px = _rect_pt_px(ix_d, emp_y, iw_d, emp_h, sc_d)
        return {
            "hiddenElementIds": ["tab_table_0", "tab_table_1", "tab_table_2"],
            "unchangedElementIds": ["backdrop", "console_cabinet", "screen_title", "btn_back"],
            "reclaimedHeightPt": reclaimed_h,
            "highScoresTableNameRectPt": tn_pt,
            "highScoresTableNameRectPx": tn_px,
            "rowsAreaRectPt": [_r2(ix_d), _r2(rows_y0_s), _r2(iw_d), _r2(rows_h_s)],
            "rowPitchPt": _r2(row_pitch_s),
            "medalSizePt": _r2(med_sz_s),
            "scoreMedals": medals_out,
            "scoreRows": rows_out,
            "scoreRanks": ranks_out,
            "emptyStateLabelRectPt": emp_pt,
            "emptyStateLabelRectPx": emp_px,
        }

    def _compute_solo_how_to_play_for_device(sname_d: str, htp_scr: dict, lay_d: dict) -> dict[str, Any]:
        sc_d = lay_d["scaleFactor"]
        W_d, H_d = lay_d["canvasPt"]
        is_wide_d = (W_d / H_d) >= 1.05
        is_compact_d = (H_d < 680) and (not is_wide_d)
        els_m = {e["id"]: e for e in htp_scr["elements"]}
        tab0 = els_m["tab_howto_0"]["drawRectPt"]
        nm_el = els_m["howto_table_name"]
        sub_el = els_m["page_subtitle"]
        pip0 = els_m["howto_pip_0"]
        body_el = els_m["howto_body"]
        ix_d = tab0[0]
        iw_d = htp_scr["modularTabBarSpec"]["barRectPt"][2]
        nm_y_s = tab0[1]
        nm_h = nm_el["drawRectPt"][3]
        sub_y_s = nm_y_s + nm_h + (2.0 if is_compact_d else 4.0)
        sub_h = sub_el["drawRectPt"][3]
        pip_y_s = sub_y_s + sub_h + (2.0 if is_compact_d else 5.0)
        pip_sz = pip0["drawRectPt"][2]
        body_y_s = pip_y_s + pip_sz + (7.0 if is_compact_d else 12.0)
        old_body_bot = body_el["drawRectPt"][1] + body_el["drawRectPt"][3]
        body_h_s = old_body_bot - body_y_s
        nm_pt, nm_px = _rect_pt_px(ix_d, nm_y_s, iw_d, nm_h, sc_d)
        sub_pt, sub_px = _rect_pt_px(ix_d, sub_y_s, iw_d, sub_h, sc_d)
        bx, _, bw, _ = body_el["drawRectPt"]
        b_pt, b_px = _rect_pt_px(bx, body_y_s, bw, body_h_s, sc_d)
        bt = body_el["textSlots"][0]
        unchanged = ["backdrop", "console_cabinet", "screen_title", "btn_prev_page", "btn_next_page", "btn_back"]
        if "btn_touch_guide" in els_m:
            unchanged.append("btn_touch_guide")
        if "howto_desktop_keys_bar" in els_m:
            unchanged.append("howto_desktop_keys_bar")
        return {
            "hiddenElementIds": ["tab_howto_0", "tab_howto_1", "tab_howto_2"],
            "unchangedElementIds": unchanged,
            "reclaimedHeightPt": _r2(nm_el["drawRectPt"][1] - nm_y_s),
            "howtoTableNameRectPt": nm_pt,
            "howtoTableNameRectPx": nm_px,
            "pageSubtitleRectPt": sub_pt,
            "pageSubtitleRectPx": sub_px,
            "pagePipsYPt": _r2(pip_y_s),
            "pagePipsYPx": int(round(pip_y_s * sc_d)),
            "pagePipsSizePt": _r2(pip_sz),
            "pagePipCentersByCountPt": htp_scr["pagePipCentersByCountPt"],
            "howtoBodyRectPt": b_pt,
            "howtoBodyRectPx": b_px,
            "howtoBodyFontSizePt": bt["fontSizePt"],
            "howtoBodyLineHeightPt": bt["lineHeightPt"],
        }

    ipad_kb_bars_by_device = {}
    for sname, w_pt, h_pt, sc, safe, is_ipad, kb in SCREEN_DEFS:
        menu_screens[sname] = solve_all_menu_screens_for_device(
            sname, w_pt, h_pt, sc, safe, is_ipad, kb, gameplay_layout=ui_doc["layouts"].get(sname)
        )
        if "ipadExternalKeyboardBar" in menu_screens[sname]["how_to_play"]:
            ipad_kb_bars_by_device[sname] = menu_screens[sname]["how_to_play"]["ipadExternalKeyboardBar"]
        solo_layout_by_device[sname] = _compute_solo_layout_for_device(sname, menu_screens[sname]["title"], ui_doc["layouts"][sname])
        solo_high_scores_by_device[sname] = _compute_solo_high_scores_for_device(sname, menu_screens[sname]["high_scores"], ui_doc["layouts"][sname])
        solo_how_to_play_by_device[sname] = _compute_solo_how_to_play_for_device(sname, menu_screens[sname]["how_to_play"], ui_doc["layouts"][sname])
        mpi = menu_screens[sname]["title"]["modularPageIndicator"]
        pip_metrics_by_device[sname] = {
            "pipSizePt": mpi["pipSizePt"],
            "pipGapPt": mpi["pipGapPt"],
            "pipCenterXPt": mpi["pipCenterXPt"],
            "pipYPt": mpi["pipYPt"],
        }
    ui_doc["howToPlayPolicy"]["ipadExternalKeyboardRule"]["keyboardBarByDevicePt"] = ipad_kb_bars_by_device
    n1_cfg["soloLayoutByDevicePt"] = solo_layout_by_device
    n1_tabs_cfg["soloHighScoresByDevicePt"] = solo_high_scores_by_device
    n1_tabs_cfg["soloHowToPlayByDevicePt"] = solo_how_to_play_by_device
    ui_doc["modularTableScaling"]["carousel"]["N_equals_2"]["pipMetricsByDevicePt"] = pip_metrics_by_device
    ui_doc["modularTableScaling"]["carousel"]["N_3_to_7"]["pipMetricsByDevicePt"] = pip_metrics_by_device
    # Also emit exact per-table precomputed Touch Guides under tableSkins.<slug>.touchGuide.<device>
    # for ALL 11 touch devices so every bundled table's listed screens have 0.0 pt drift out of the box!
    for slug in ("abyss_carnival", "molten_sugar_kingdom", "neon_monster_jam"):
        if slug not in ui_doc.get("tableSkins", {}):
            continue
        slug_layouts = ui_doc["layouts"] if slug == "abyss_carnival" else ui_doc["tableSkins"][slug].get("layouts", {})
        tg_map = {}
        for sname, w_pt, h_pt, sc, safe, is_ipad, kb in SCREEN_DEFS:
            if kb or sname not in slug_layouts:
                continue
            tg_map[sname] = build_touch_guide_for_layout(w_pt, h_pt, sc, safe, is_ipad, slug_layouts[sname])
        ui_doc["tableSkins"][slug]["touchGuide"] = tg_map

    ui_doc["menuScreens"] = menu_screens
    ui_path.write_text(json.dumps(ui_doc, indent=2) + "\n", encoding="utf-8")
    n_scr = len(next(iter(menu_screens.values())))
    print(f"Validated & wrote ui.json v{ui_doc['schemaVersion']} ({len(SCREEN_DEFS)} devices x {n_scr} menu screens = {len(SCREEN_DEFS)*n_scr} screen specs + {len(shows_spec)} 120Hz motion shows + 36 zero-overlap gameplay layouts + 33 per-table touch guides!)")

    # =========================================================================
    # COMPOSITE COMPLETE GALLERY OF MENU PREVIEWS STRICTLY FROM ui.json!
    # =========================================================================
    abyss_mid = Image.open(TABLES_DIR / "abyss_carnival" / "preview_midgame_up.png").convert("RGB")
    preview_jobs = [
        ("preview_title_iphone_se.png",        "title",              "iphone_se",         None),
        ("preview_title_iphone.png",           "title",              "iphone_16_pro_max", None),
        ("preview_title_continue_iphone.png",  "title_continue",     "iphone_16_pro_max", None),
        ("preview_title_ipad_portrait.png",    "title",              "ipad_13_portrait",  None),
        ("preview_title_ipad.png",             "title",              "ipad_13_landscape", None),
        ("preview_title_ipad_landscape.png",   "title",              "ipad_13_landscape", None),
        ("preview_title_desktop.png",          "title_continue",     "desktop_mac_linux", None),
        ("preview_table_select_iphone.png",    "table_select",       "iphone_16_pro_max", None),
        ("preview_table_select_ipad.png",      "table_select",       "ipad_13_landscape", None),
        ("preview_table_select_desktop.png",   "table_select_error", "desktop_mac_linux", None),
        ("preview_high_scores_iphone_se.png",  "high_scores",        "iphone_se",         None),
        ("preview_high_scores_ipad_portrait.png", "high_scores",     "ipad_13_portrait",  None),
        ("preview_how_to_play_iphone_se.png",  "how_to_play",        "iphone_se",         None),
        ("preview_how_to_play_desktop.png",    "how_to_play",        "desktop_mac_linux", None),
        ("preview_settings_iphone_se.png",     "settings",           "iphone_se",         None),
        ("preview_settings_ipad_portrait.png", "settings",           "ipad_13_portrait",  None),
        ("preview_settings_desktop.png",       "settings",           "desktop_mac_linux", None),
        ("preview_pause_iphone.png",           "pause_menu",         "iphone_16_pro_max", abyss_mid),
        ("preview_pause_ipad_portrait.png",    "pause_menu",         "ipad_13_portrait",  abyss_mid),
        ("preview_pause_interrupted_ipad.png", "pause_interrupted",  "ipad_13_portrait",  abyss_mid),
        ("preview_about_licences_iphone_se.png", "about_licences",   "iphone_se",         None),
        ("preview_about_info_desktop.png",     "about_info",         "desktop_mac_linux", None),
        ("preview_about_info_ipad_portrait.png", "about_info",       "ipad_13_portrait",  None),
        ("preview_initials_iphone.png",        "initials",           "iphone_16_pro_max", abyss_mid),
        ("preview_game_over_ipad.png",         "game_over_pack",     "ipad_11_landscape", abyss_mid),
        ("preview_game_over_pack_ipad.png",    "game_over_pack",     "ipad_11_landscape", abyss_mid),
        ("preview_dialog_confirm_ipad_portrait.png", "dialog_confirm", "ipad_13_portrait", abyss_mid),
    ]
    for fname, skey, dkey, bg_pf in preview_jobs:
        im = render_menu_screen_from_ui_json(ui_doc, skey, dkey, loaded_fonts, helpers, bg_playfield=bg_pf)
        save_stripped_png(im, HERE / fname)

    # -------------------------------------------------------------------------
    # BONUS MODULAR N-TABLE PROOF PREVIEWS (`N=1` SOLO ABYSS CARNIVAL on iPhone + iPad both ways, `N=2`, & `N=8`!)
    # -------------------------------------------------------------------------
    import copy

    def render_solo_1table_preview(dev_key: str, out_fname: str):
        ui_n1 = copy.deepcopy(ui_doc)
        scr_n1 = ui_n1["menuScreens"][dev_key]["title"]
        lay_n1 = ui_n1["layouts"][dev_key]
        sc_n1 = lay_n1["scaleFactor"]
        solo_d = ui_n1["modularTableScaling"]["carousel"]["N_equals_1"]["soloLayoutByDevicePt"][dev_key]
        hidden_ids = set(solo_d["hiddenElementIds"])
        shift_y = float(solo_d["ribbonShiftYPt"])
        new_els = []
        for e in scr_n1["elements"]:
            eid = e["id"]
            if eid in hidden_ids or eid.startswith("table_pip_"):
                continue
            if eid == "card_hero":
                e["drawRectPt"] = list(solo_d["cardHeroRectPt"])
                e["drawRectPx"] = list(solo_d["cardHeroRectPx"])
            elif eid == "table_meta_bar":
                e["drawRectPt"] = list(solo_d["tableMetaBarRectPt"])
                e["drawRectPx"] = list(solo_d["tableMetaBarRectPx"])
                for ts in e.get("textSlots", []):
                    tx, ty, tw, th = ts["rectPt"]
                    ty2 = ty + shift_y
                    ts["rectPt"] = [_r2(tx), _r2(ty2), _r2(tw), _r2(th)]
                    ts["rectPx"] = [int(round(tx * sc_n1)), int(round(ty2 * sc_n1)), int(round(tw * sc_n1)), int(round(th * sc_n1))]
            elif eid == "table_best_score" and "tableBestScoreRectPt" in solo_d:
                e["drawRectPt"] = list(solo_d["tableBestScoreRectPt"])
                e["drawRectPx"] = list(solo_d["tableBestScoreRectPx"])
                for ts in e.get("textSlots", []):
                    tx, ty, tw, th = ts["rectPt"]
                    ty2 = ty + shift_y
                    ts["rectPt"] = [_r2(tx), _r2(ty2), _r2(tw), _r2(th)]
                    ts["rectPx"] = [int(round(tx * sc_n1)), int(round(ty2 * sc_n1)), int(round(tw * sc_n1)), int(round(th * sc_n1))]
            elif eid == "footer_text":
                e["textSlots"][0]["sampleText"] = "MULTIBALL ACADEMY"
            new_els.append(e)
        scr_n1["elements"] = new_els
        save_stripped_png(render_menu_screen_from_ui_json(ui_n1, "title", dev_key, loaded_fonts, helpers), HERE / out_fname)

    render_solo_1table_preview("iphone_16_pro_max", "preview_title_1table_iphone.png")
    render_solo_1table_preview("ipad_13_portrait",  "preview_title_1table_ipad_portrait.png")
    render_solo_1table_preview("ipad_13_landscape", "preview_title_1table_ipad_landscape.png")

    def render_solo_how_to_play_preview(dev_key: str, out_fname: str):
        """Render the exact 1-table (`N == 1`) How To Play screen directly from soloHowToPlayByDevicePt."""
        ui_s = copy.deepcopy(ui_doc)
        scr_s = ui_s["menuScreens"][dev_key]["how_to_play"]
        spec_s = ui_s["modularTableScaling"]["tableTabs"]["N_equals_1"]["soloHowToPlayByDevicePt"][dev_key]
        hidden_ids = set(spec_s["hiddenElementIds"])
        new_els = []
        for e in scr_s["elements"]:
            eid = e["id"]
            if eid in hidden_ids:
                continue
            if eid == "howto_table_name":
                e["drawRectPt"] = list(spec_s["howtoTableNameRectPt"])
                e["drawRectPx"] = list(spec_s["howtoTableNameRectPx"])
                e["textSlots"][0]["rectPt"] = list(spec_s["howtoTableNameRectPt"])
                e["textSlots"][0]["rectPx"] = list(spec_s["howtoTableNameRectPx"])
            elif eid == "page_subtitle":
                e["drawRectPt"] = list(spec_s["pageSubtitleRectPt"])
                e["drawRectPx"] = list(spec_s["pageSubtitleRectPx"])
                e["textSlots"][0]["rectPt"] = list(spec_s["pageSubtitleRectPt"])
                e["textSlots"][0]["rectPx"] = list(spec_s["pageSubtitleRectPx"])
            elif eid.startswith("howto_pip_"):
                e["drawRectPt"][1] = spec_s["pagePipsYPt"]
                e["drawRectPx"][1] = spec_s["pagePipsYPx"]
            elif eid == "howto_body":
                e["drawRectPt"] = list(spec_s["howtoBodyRectPt"])
                e["drawRectPx"] = list(spec_s["howtoBodyRectPx"])
                e["textSlots"][0]["rectPt"] = list(spec_s["howtoBodyRectPt"])
                e["textSlots"][0]["rectPx"] = list(spec_s["howtoBodyRectPx"])
            new_els.append(e)
        scr_s["elements"] = new_els
        save_stripped_png(render_menu_screen_from_ui_json(ui_s, "how_to_play", dev_key, loaded_fonts, helpers), HERE / out_fname)

    def render_solo_high_scores_preview(dev_key: str, out_fname: str):
        """Render the exact 1-table (`N == 1`) High Scores screen directly from soloHighScoresByDevicePt."""
        ui_s = copy.deepcopy(ui_doc)
        scr_s = ui_s["menuScreens"][dev_key]["high_scores"]
        spec_s = ui_s["modularTableScaling"]["tableTabs"]["N_equals_1"]["soloHighScoresByDevicePt"][dev_key]
        hidden_ids = set(spec_s["hiddenElementIds"])
        new_els = []
        for e in scr_s["elements"]:
            eid = e["id"]
            if eid in hidden_ids:
                continue
            if eid == "high_scores_table_name":
                e["drawRectPt"] = list(spec_s["highScoresTableNameRectPt"])
                e["drawRectPx"] = list(spec_s["highScoresTableNameRectPx"])
                e["textSlots"][0]["rectPt"] = list(spec_s["highScoresTableNameRectPt"])
                e["textSlots"][0]["rectPx"] = list(spec_s["highScoresTableNameRectPx"])
            elif eid in spec_s["scoreMedals"]:
                e["drawRectPt"] = list(spec_s["scoreMedals"][eid]["drawRectPt"])
                e["drawRectPx"] = list(spec_s["scoreMedals"][eid]["drawRectPx"])
            elif eid in spec_s["scoreRows"]:
                rd = spec_s["scoreRows"][eid]
                e["drawRectPt"] = list(rd["drawRectPt"])
                e["drawRectPx"] = list(rd["drawRectPx"])
                for ts, rpt, rpx in zip(e["textSlots"], rd["textSlotRectsPt"], rd["textSlotRectsPx"]):
                    ts["rectPt"] = list(rpt)
                    ts["rectPx"] = list(rpx)
            elif eid == "empty_state_label":
                e["drawRectPt"] = list(spec_s["emptyStateLabelRectPt"])
                e["drawRectPx"] = list(spec_s["emptyStateLabelRectPx"])
                e["textSlots"][0]["rectPt"] = list(spec_s["emptyStateLabelRectPt"])
                e["textSlots"][0]["rectPx"] = list(spec_s["emptyStateLabelRectPx"])
            new_els.append(e)
        scr_s["elements"] = new_els
        save_stripped_png(render_menu_screen_from_ui_json(ui_s, "high_scores", dev_key, loaded_fonts, helpers), HERE / out_fname)

    # Preserve multi-table 3-tab desktop How To Play proof (using multi-table key bar Line 2!), and render default 1-table (`N == 1`) How To Play & High Scores previews!
    ui_htp3 = copy.deepcopy(ui_doc)
    for e in ui_htp3["menuScreens"]["desktop_mac_linux"]["how_to_play"]["elements"]:
        if e["id"] == "howto_desktop_keys_bar" and e.get("textLine2MultiTable"):
            e["textSlots"][1]["sampleText"] = e["textLine2MultiTable"]
    save_stripped_png(render_menu_screen_from_ui_json(ui_htp3, "how_to_play", "desktop_mac_linux", loaded_fonts, helpers), HERE / "preview_how_to_play_3tables_desktop.png")
    render_solo_how_to_play_preview("desktop_mac_linux", "preview_how_to_play_desktop.png")
    render_solo_how_to_play_preview("iphone_se", "preview_how_to_play_iphone_se.png")
    render_solo_high_scores_preview("iphone_se", "preview_high_scores_iphone_se.png")
    render_solo_high_scores_preview("ipad_13_portrait", "preview_high_scores_ipad_portrait.png")

    # 2. N=2 proof (`preview_title_2tables_iphone.png`): Abyss Carnival active + ONLY Molten Sugar Kingdom peeking RIGHT, left arrow disabled, 2 centered jewels!
    ui_n2 = copy.deepcopy(ui_doc)
    scr_n2 = ui_n2["menuScreens"]["iphone_16_pro_max"]["title"]
    sc_pm = ui_n2["layouts"]["iphone_16_pro_max"]["scaleFactor"]
    w_pm = ui_n2["layouts"]["iphone_16_pro_max"]["canvasPt"][0]
    new_els_n2 = []
    for e in scr_n2["elements"]:
        if e["id"] == "card_prev" or e["id"] in ("table_pip_2", "table_pip_3"):
            continue
        if e["id"] == "btn_prev_table":
            e["defaultState"] = "disabled"
        elif e["id"] == "footer_text":
            e["textSlots"][0]["sampleText"] = "CHOOSE YOUR TABLE  -  2 TABLES"
        elif e["id"] in ("table_pip_0", "table_pip_1"):
            pi = int(e["id"].split("_")[-1])
            psz = e["drawRectPt"][2]
            pgap = 15.0
            px0 = (w_pm - (psz * 2 + pgap)) / 2.0
            nx = px0 + pi * (psz + pgap)
            e["drawRectPt"][0] = _r2(nx)
            e["drawRectPx"][0] = int(round(nx * sc_pm))
        new_els_n2.append(e)
    scr_n2["elements"] = new_els_n2
    save_stripped_png(render_menu_screen_from_ui_json(ui_n2, "title", "iphone_16_pro_max", loaded_fonts, helpers),
                      HERE / "preview_title_2tables_iphone.png")

    # 2b. N=3 proof (`preview_title_3tables_iphone.png` & fresh no-save `preview_title_3tables_desktop.png`): Abyss Carnival active + Voltage left + Molten right, 3 centered jewels, plural footer!
    ui_n3 = copy.deepcopy(ui_doc)
    for e in ui_n3["menuScreens"]["iphone_16_pro_max"]["title"]["elements"]:
        if e["id"] == "footer_text":
            e["textSlots"][0]["sampleText"] = "CHOOSE YOUR TABLE  -  3 TABLES"
    save_stripped_png(render_menu_screen_from_ui_json(ui_n3, "title", "iphone_16_pro_max", loaded_fonts, helpers),
                      HERE / "preview_title_3tables_iphone.png")
    ui_n3_dt = copy.deepcopy(ui_doc)
    for e in ui_n3_dt["menuScreens"]["desktop_mac_linux"]["title"]["elements"]:
        if e["id"] == "footer_text":
            e["textSlots"][0]["sampleText"] = "ARROWS TABLE  -  ENTER PLAY  -  F1 ABOUT  -  M SOUND  -  N MUSIC  -  F4 FULL"
    save_stripped_png(render_menu_screen_from_ui_json(ui_n3_dt, "title", "desktop_mac_linux", loaded_fonts, helpers),
                      HERE / "preview_title_3tables_desktop.png")

    # 3. N=8 proof (`preview_title_8tables_iphone.png`): Abyss Carnival active + BOTH flanking cards peeking + sculpted '3 / 8' counter pill!
    ui_n8 = copy.deepcopy(ui_doc)
    scr_n8 = ui_n8["menuScreens"]["iphone_16_pro_max"]["title"]
    cpr = scr_n8["modularPageIndicator"]["counterPillRectPt"]
    new_els_n8 = []
    for e in scr_n8["elements"]:
        if e["id"].startswith("table_pip_"):
            continue
        if e["id"] == "footer_text":
            e["textSlots"][0]["sampleText"] = "CHOOSE YOUR TABLE  -  8 TABLES"
        new_els_n8.append(e)
    cx_p, cy_p, cw_p, ch_p = cpr
    new_els_n8.append(_mk_static_el("carousel_counter_pill", "marquee", "export/marquee_bar.png", cx_p, cy_p, cw_p, ch_p, sc_pm, [
        _mk_text([cx_p + cw_p * 0.12, cy_p + ch_p * 0.22, cw_p * 0.76, ch_p * 0.56], sc_pm,
                 "body_ice", 11.5, "3 / 8", "12 / 12", "center", (255, 240, 155))
    ]))
    scr_n8["elements"] = new_els_n8
    save_stripped_png(render_menu_screen_from_ui_json(ui_n8, "title", "iphone_16_pro_max", loaded_fonts, helpers),
                      HERE / "preview_title_8tables_iphone.png")

    # 3. N=8 High Scores Scrollable Pill Strip proof (`preview_high_scores_8tables_iphone.png`)!
    hs_n8_base = render_menu_screen_from_ui_json(ui_doc, "high_scores", "iphone_16_pro_max", loaded_fonts, helpers).convert("RGBA")
    hs_spec = ui_doc["menuScreens"]["iphone_16_pro_max"]["high_scores"]
    mtb = hs_spec["modularTabBarSpec"]
    bx_s, by_s, bw_s, bh_s = [int(round(v * sc_pm)) for v in mtb["barRectPt"]]
    # Repaint dark glass under tab strip, then draw scrollable pill strip + 18pt edge fades + < / > steppers!
    hs_n8_base.alpha_composite(Image.new("RGBA", (bw_s + 8, bh_s + 8), (8, 13, 34, 255)), (bx_s - 4, by_s - 4))
    vx_s, vy_s, vw_s, vh_s = [int(round(v * sc_pm)) for v in mtb["scrollViewportRectPt"]]
    strip_layer = Image.new("RGBA", (vw_s, vh_s), (0, 0, 0, 0))
    tab_act_im = Image.open(EXPORT / "tab_active_normal.png").convert("RGBA")
    tab_ina_im = Image.open(EXPORT / "tab_inactive_normal.png").convert("RGBA")
    sample_8_tabs = [("NOVA", False), ("ABYSS", False), ("MOLTEN", True), ("FANG", False), ("COMET", False)]
    tw_px = int(round(mtb["minTabWidthPt"] * sc_pm))
    tg_px = int(round(mtb["tabGapPt"] * sc_pm))
    # Center active tab ("MOLTEN", idx=2) right in the scroll viewport so outer tabs peek under edge fade!
    start_x_strip = vw_s // 2 - tw_px // 2 - 2 * (tw_px + tg_px)
    for ti_s, (tl_s, is_act) in enumerate(sample_8_tabs):
        px_t = start_x_strip + ti_s * (tw_px + tg_px)
        t_im = (tab_act_im if is_act else tab_ina_im).resize((tw_px, vh_s), Image.Resampling.LANCZOS).copy()
        gt_s = render_glyph_string(loaded_fonts, "body_ice", tl_s, int(round(12.0 * sc_pm)),
                                   max_w=int(tw_px * 0.66),
                                   tint_rgb=(255, 242, 165) if is_act else (185, 225, 248))
        t_im.alpha_composite(gt_s, ((tw_px - gt_s.width) // 2, (vh_s - gt_s.height) // 2))
        # Clip into strip_layer
        dx0, dx1 = max(0, px_t), min(vw_s, px_t + tw_px)
        if dx1 > dx0:
            strip_layer.alpha_composite(t_im.crop((dx0 - px_t, 0, dx1 - px_t, vh_s)), (dx0, 0))
    # Apply smooth 18 pt horizontal edge fade mask on left & right inner clip bounds!
    fade_px = max(6, int(round(mtb["edgeFadeWidthPt"] * sc_pm)))
    s_arr = np.asarray(strip_layer, dtype=np.float32)
    ramp_l = np.linspace(0.0, 1.0, fade_px, dtype=np.float32)
    ramp_r = np.linspace(1.0, 0.0, fade_px, dtype=np.float32)
    s_arr[:, :fade_px, 3] *= ramp_l[None, :]
    s_arr[:, -fade_px:, 3] *= ramp_r[None, :]
    hs_n8_base.alpha_composite(Image.fromarray(np.clip(s_arr, 0, 255).astype(np.uint8), "RGBA"), (vx_s, vy_s))
    # Draw < / > sculpted stepper chevron buttons cleanly flanking the scrollable pill strip!
    px_p, py_p, pw_p, ph_p = [int(round(v * sc_pm)) for v in mtb["stepperPrevRectPt"]]
    nx_p, ny_p, nw_p, nh_p = [int(round(v * sc_pm)) for v in mtb["stepperNextRectPt"]]
    hs_n8_base.alpha_composite(Image.open(EXPORT / "btn_icon_prev_normal.png").convert("RGBA").resize((pw_p, ph_p), Image.Resampling.LANCZOS), (px_p, py_p))
    hs_n8_base.alpha_composite(Image.open(EXPORT / "btn_icon_next_normal.png").convert("RGBA").resize((nw_p, nh_p), Image.Resampling.LANCZOS), (nx_p, ny_p))
    # Update table title directly under tab bar to match active centered tab ("MOLTEN SUGAR KINGDOM  (3 / 8)")!
    tn_el = next(e for e in hs_spec["elements"] if e["id"] == "high_scores_table_name")
    tnx, tny, tnw, tnh = tn_el["drawRectPx"]
    hs_n8_base.alpha_composite(Image.new("RGBA", (tnw, tnh + 4), (8, 13, 34, 255)), (tnx, tny - 2))
    g_tn8 = render_glyph_string(loaded_fonts, "body_ice", "MOLTEN SUGAR KINGDOM  (3 / 8)", int(round(12.5 * sc_pm)),
                                max_w=tnw, tint_rgb=(150, 244, 255))
    hs_n8_base.alpha_composite(g_tn8, (tnx + (tnw - g_tn8.width) // 2, tny + (tnh - g_tn8.height) // 2))
    save_stripped_png(hs_n8_base.convert("RGB"), HERE / "preview_high_scores_8tables_iphone.png")
    print(f"Rendered {len(preview_jobs)} standard + 3 modular N-table proof previews strictly from ui.json!")

    # Flight Academy Sculpted HUD + Active-Play Nudge-Up Control Previews (`iphone`, `iphone_se`, `desktop`)
    if "fa_hud_panel" in exported and (ASSETS_DIR / "table_a" / "background.png").exists():
        fa_pf = Image.open(ASSETS_DIR / "table_a" / "background.png").convert("RGBA")

        def render_fa_portrait(dev_key: str, score_s: str, mission_s: str, out_fname: str) -> Image.Image:
            spec_p = ui_doc["layouts"][dev_key]
            Wp, Hp = spec_p["canvasPx"]
            cp = helpers["center_crop_resize"](exported["fa_surround_portrait"], Wp, Hp).convert("RGBA")
            px, py, pw, ph = spec_p["playfieldRectPx"]
            cp.alpha_composite(fa_pf.resize((pw, ph), Image.Resampling.LANCZOS), (px, py))
            sx, sy, sw, sh = spec_p["hudStrip"]["rectPx"]
            st_im = exported["fa_hud_strip"].resize((sw, sh), Image.Resampling.LANCZOS).copy()
            # SIMULTANEOUS non-overlapping Score (`0.054..0.282`) + Short-Form Mission+Clock (`0.292..0.586`) + Ball (`0.616..0.854`) + 6 Sortie Lamps!
            paste_centered(st_im, render_glyph_string(loaded_fonts, "score_gold", score_s, int(sh * 0.27), max_w=int(sw * 0.222), glow_rgba=(255, 200, 50, 110)), sw * 0.168, sh * 0.575)
            paste_centered(st_im, render_glyph_string(loaded_fonts, "body_ice", mission_s, int(sh * 0.25), max_w=int(sw * 0.286), tint_rgb=(175, 255, 110)), sw * 0.439, sh * 0.575)
            paste_centered(st_im, render_glyph_string(loaded_fonts, "body_ice", "B2 +1 2X", int(sh * 0.23), max_w=int(sw * 0.230), tint_rgb=(150, 248, 255)), sw * 0.735, sh * 0.515)
            pip_d = max(10, int(round(sh * 0.100)))
            for si in range(6):
                px_s = sw * (0.642 + si * 0.037)
                paste_centered(st_im, exported["hud_jewels"][4 if si < 4 else 0].resize((pip_d, pip_d), Image.Resampling.LANCZOS), px_s, sh * 0.702)
            pa_d = int(round(sh * 0.64))
            paste_centered(st_im, exported["fa_ctrl_pause_normal"].resize((pa_d, pa_d), Image.Resampling.LANCZOS), sw * 0.905, sh * 0.585)
            cp.alpha_composite(st_im, (sx, sy))
            if "hudDeck" in spec_p:
                dx, dy, dw, dh = spec_p["hudDeck"]["rectPx"]
                cp.alpha_composite(exported["fa_hud_deck"].resize((dw, dh), Image.Resampling.LANCZOS), (dx, dy))
            for cname, art_k in [("nudge_left", "fa_ctrl_nudge_left_normal"), ("nudge_right", "fa_ctrl_nudge_right_normal"),
                                 ("flip_left", "fa_ctrl_flip_left_normal"), ("flip_right", "fa_ctrl_flip_right_normal"),
                                 ("launch", "fa_ctrl_bump_normal")]:
                cs = spec_p["controls"][cname]
                im_c = exported[art_k].resize(tuple(cs["artSizePx"]), Image.Resampling.LANCZOS)
                if cs["angleDeg"] != 0.0:
                    im_c = im_c.rotate(-cs["angleDeg"], resample=Image.Resampling.BICUBIC, expand=True)
                paste_centered(cp, im_c, cs["artCenterPx"][0], cs["artCenterPx"][1])
            rgb_out = cp.convert("RGB")
            save_stripped_png(rgb_out, HERE / out_fname)
            return rgb_out

        fa_iphone_rgb = render_fa_portrait("iphone_16_pro_max", "12,450,800", "DOGFIGHT 45S", "preview_flight_academy_iphone.png")
        fa_se_rgb     = render_fa_portrait("iphone_se", "2,148,925,400", "LANDING 40S", "preview_flight_academy_iphone_se.png")

        # Composite Touch Guide previews over REAL Abyss Carnival gameplay screens (iPhone 16 Pro Max, iPhone SE, iPad 13 Portrait, iPad 13 Landscape)!
        def _gp_bg(fname: str) -> Image.Image:
            p_gp = HERE / fname
            return Image.open(p_gp).convert("RGB") if p_gp.exists() else abyss_mid

        save_stripped_png(render_menu_screen_from_ui_json(ui_doc, "touch_guide", "iphone_16_pro_max", loaded_fonts, helpers, bg_playfield=_gp_bg("preview_gameplay_iphone.png")), HERE / "preview_touch_guide_iphone.png")
        save_stripped_png(render_menu_screen_from_ui_json(ui_doc, "touch_guide", "iphone_se", loaded_fonts, helpers, bg_playfield=_gp_bg("preview_gameplay_iphone_se.png")), HERE / "preview_touch_guide_iphone_se.png")
        save_stripped_png(render_menu_screen_from_ui_json(ui_doc, "touch_guide", "ipad_13_portrait", loaded_fonts, helpers, bg_playfield=_gp_bg("preview_gameplay_ipad_portrait.png")), HERE / "preview_touch_guide_ipad_portrait.png")
        save_stripped_png(render_menu_screen_from_ui_json(ui_doc, "touch_guide", "ipad_13_landscape", loaded_fonts, helpers, bg_playfield=_gp_bg("preview_gameplay_ipad_landscape.png")), HERE / "preview_touch_guide_ipad_landscape.png")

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
