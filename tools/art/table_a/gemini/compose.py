# Table A sheets built from the Gemini masters (build 4): the jet bumper caps, the BANDIT drone, the Pylon, the
# Prop Wash turntable, the Flight Deck, the Runway and Skyway ramps, the slingshot plastics and the nameplates.
#
#   build/art-venv/bin/python tools/art/table_a/gemini/compose.py [--only name,name]
#
# Each master (tools/art/table_a/gemini/masters, the generator's PNGs as written; prompts and hashes in
# tools/art/table_a/PROVENANCE.md) gives a look: a material, a texture or a whole toy seen from above. The shape
# that look is cut to, and everything that must sit at an exact place, comes from layout_a.json and from here:
# discs and hexagons of the layout's radii, the ramps' rails, the slingshots' triangles, the deck's cups,
# lights and markings, the lettering (OFL fonts). Writes tools/art/table_a/out/<sheet>.png (4 px per unit,
# straight alpha, IHDR/IDAT/IEND only) and out/gemini_sheets.json, in the same form as sheets.json.
import json
import math
import os
import sys

import numpy as np
import skia
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
TA = os.path.normpath(os.path.join(HERE, ".."))
ART = os.path.normpath(os.path.join(TA, ".."))
sys.path.insert(0, ART)
sys.path.insert(0, HERE)
import gem  # noqa: E402
import palette as P  # noqa: E402
from common import font as art_font, save_png  # noqa: E402

OUT = os.path.join(TA, "out")
PPU = 4
L = json.load(open(os.path.join(TA, "layout_a.json")))
SHEETS = {}
SHADOW = "#04030E"
# The table's light comes from the upper left: a part raised z units casts its shadow this far down-right.
SHADOW_PER_Z = (0.40, 0.55)


def sheet(name, cell, cols, frames, cells, anchor="centre", **extra):
    """Pack float RGBA cells (each cell[1] x cell[0] units at PPU) into out/<name>.png and record the sheet."""
    cw, ch = cell[0] * PPU, cell[1] * PPU
    rows = (len(cells) + cols - 1) // cols
    arr = np.zeros((rows * ch, cols * cw, 4), np.uint8)
    for i, c in enumerate(cells):
        assert c.shape[:2] == (ch, cw), (name, c.shape, ch, cw)
        r, k = divmod(i, cols)
        arr[r * ch:(r + 1) * ch, k * cw:(k + 1) * cw] = gem.to_u8(c)
    save_png(Image.fromarray(arr, "RGBA"), os.path.join(OUT, name + ".png"))
    SHEETS[name] = dict({"file": name + ".png", "cellUnits": list(cell), "cellPixels": [cw, ch], "columns": cols,
                         "anchor": anchor, "frames": frames}, **extra)


def rgba(rgb, a):
    return np.concatenate([rgb, a[..., None]], axis=2)


def screen(base, add):
    return 1.0 - (1.0 - base) * (1.0 - np.clip(add, 0, 1))


def hsv_sv(rgb):
    mx = rgb.max(axis=2)
    mn = rgb.min(axis=2)
    return np.where(mx > 1e-6, (mx - mn) / np.maximum(mx, 1e-6), 0.0), mx


def radial(n, cx=None, cy=None):
    ys, xs = np.mgrid[0:n, 0:n].astype(np.float64)
    cx = n / 2.0 if cx is None else cx
    cy = n / 2.0 if cy is None else cy
    return np.hypot(xs + 0.5 - cx, ys + 0.5 - cy), np.arctan2(ys + 0.5 - cy, xs + 0.5 - cx)


def smooth(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0.0, 1.0)
    return t * t * (3 - 2 * t)


# ---- jet bumper caps -----------------------------------------------------------------------------------------
JET_RADII = [b["r"] for b in L["bumpers"]]     # layout bumpers 0, 1, 2 (24, 20, 24)
JET_ACCENT = [P.PINK, P.AQUA, P.YELLOW]        # the master's caps, left to right


def jet_caps():
    """Three caps from one master (left to right: pink, aqua, yellow), each cut to a disc of its bumper's
    radius. On: the coloured ring and the hub ring light up in the accent's neon and the intake glows between
    the fan blades; the cut is the same, so the renderer can fade one over the other."""
    src = gem.load("jetcaps_v1.png")
    m = src.max(axis=2) > 40 / 255.0
    cols = np.nonzero(m.sum(axis=0))[0]
    runs, start = [], cols[0]
    for a, b in zip(cols[:-1], cols[1:]):
        if b != a + 1:
            runs.append((start, a))
            start = b
    runs.append((start, cols[-1]))
    assert len(runs) == 3, runs
    cell = 56
    n = cell * PPU
    cells, frames = [], []
    for j, (x0, x1) in enumerate(runs):
        rows = np.nonzero(m[:, x0:x1 + 1].sum(axis=1))[0]
        cx, cy = (x0 + x1 + 1) / 2.0, (rows[0] + rows[-1] + 1) / 2.0
        rs = ((x1 - x0 + 1) + (rows[-1] - rows[0] + 1)) / 4.0           # the cap's radius in the master
        R = JET_RADII[j] * PPU                                           # and in the cell
        half = int(math.ceil(rs * 1.04))
        crop = src[int(round(cy)) - half:int(round(cy)) + half, int(round(cx)) - half:int(round(cx)) + half]
        size = int(round(2 * half * R / rs))
        cap = gem.resize(crop, size, size)
        rgb = np.zeros((n, n, 3))
        o = (n - size) // 2
        rgb[o:o + size, o:o + size] = cap
        r, _ = radial(n)
        alpha = gem.mask_disc(n, n, n / 2.0, n / 2.0, R - 0.4)
        off = rgba(rgb, alpha)
        # lit: the plastic ring (0.66-0.95 R) and the hub's ring (0.13-0.21 R) glow in neon, the intake too
        neon = gem.hexrgb(P.NEON[JET_ACCENT[j]])
        s, v = hsv_sv(rgb)
        ring = smooth(0.25, 0.5, s) * (smooth(0.64 * R, 0.68 * R, r) * (1 - smooth(0.93 * R, 0.96 * R, r)) +
                                       smooth(0.12 * R, 0.14 * R, r) * (1 - smooth(0.19 * R, 0.21 * R, r)))
        lit = screen(rgb, neon[None, None, :] * (0.55 * ring)[..., None])
        intake = smooth(0.17 * R, 0.24 * R, r) * (1 - smooth(0.58 * R, 0.66 * R, r))
        gaps = np.clip(1.0 - v / 0.55, 0.0, 1.0)                    # dark gaps between the blades
        hot = neon * 0.65 + 0.35                                    # the intake's light, paler than the plastic
        lit = screen(lit, hot[None, None, :] * (intake * (0.30 + 0.45 * gaps) * 0.85)[..., None])
        on = rgba(lit, alpha)
        cells += [off, on]
        frames += ["jet%d_off" % (j + 1), "jet%d_on" % (j + 1)]
    sheet("jet_caps", (cell, cell), 2, frames, cells, radii=JET_RADII)


# ---- the BANDIT drone ------------------------------------------------------------------------------------------
DRONE_HULL = 13.0       # the hull's corner radius (units); a corner points down the table
DRONE_ARMOUR = 16.6     # the armour plates' outer corner radius
ARMOUR_ORDER = [3, 2, 4, 1, 5, 0]   # plates by edge (0 = upper right, clockwise): the front (bottom) ones go first


def hex_corners(cx, cy, r):
    """Corners of a hexagon standing on a point (one corner straight down), clockwise from the top."""
    return [(cx + r * math.cos(math.radians(-90 + 60 * k)), cy + r * math.sin(math.radians(-90 + 60 * k)))
            for k in range(6)]


def drone():
    """BANDIT from one master: the hull (the master keyed off its green ground and fitted to a hexagon of
    DRONE_HULL), six armour plates round it cut from the armour master to the hexagon's edges (teal 6-4,
    yellow 3-2, coral 1, gone 0, front first), a white hit flash, the dive (pitched nose-down: foreshortened,
    the eye brighter) and two knocked-down frames (bare, tilted, sinking, eye out). Each with its shadow."""
    cell = 48
    n = cell * PPU
    src = gem.load("drone_v4.png")
    key, clean = gem.chroma_key_green(src)
    ys, xs = np.nonzero(key > 0.5)
    sx0, sx1, sy0, sy1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
    scx, scy = (sx0 + sx1) / 2.0, (sy0 + sy1) / 2.0
    k = 2 * DRONE_HULL * PPU / (sy1 - sy0)                 # corner to corner, top to bottom
    size = int(round(src.shape[0] * k))
    hull_rgb = gem.resize(clean, size, size)
    hull_key = gem.resize(key[..., None], size, size)[..., 0]
    c = n / 2.0
    ox = int(round(c - scx * k))
    oy = int(round(c - scy * k))
    rgb = np.zeros((n, n, 3))
    a = np.zeros((n, n))
    ys0, xs0 = max(0, oy), max(0, ox)
    ys1, xs1 = min(n, oy + size), min(n, ox + size)
    rgb[ys0:ys1, xs0:xs1] = hull_rgb[ys0 - oy:ys1 - oy, xs0 - ox:xs1 - ox]
    a[ys0:ys1, xs0:xs1] = hull_key[ys0 - oy:ys1 - oy, xs0 - ox:xs1 - ox]
    hexa = gem.mask_poly(n, n, hex_corners(c, c, DRONE_HULL * PPU + 1.0))
    hull = rgba(rgb, np.minimum(a, hexa))
    # eye: where the master is hot pink, near the middle
    r, _ = radial(n)
    pinkish = (rgb[..., 0] > 0.6) & (rgb[..., 2] > 0.35) & (rgb[..., 1] < 0.45)
    eye = gem.blur(pinkish.astype(np.float64) * (r < 4.5 * PPU), 1.0)
    # armour plates: the edge band between the hull (inset 0.6) and DRONE_ARMOUR, split at the corners
    tex = gem.load("armour_v1.png")
    tex = gem.resize(tex, n * 2, n * 2)[n // 2:n // 2 + n, n // 2:n // 2 + n]
    inner = hex_corners(c, c, (DRONE_HULL - 0.8) * PPU)
    outer = hex_corners(c, c, DRONE_ARMOUR * PPU)
    plates = []
    gap = 0.55 * PPU
    for e in range(6):
        i0, i1 = inner[e], inner[(e + 1) % 6]
        o0, o1 = outer[e], outer[(e + 1) % 6]
        # pull each plate's corner ends in along the edge so neighbours leave a gap at the hexagon's corners
        def pull(p, q, d):
            L_ = math.hypot(q[0] - p[0], q[1] - p[1])
            return (p[0] + (q[0] - p[0]) * d / L_, p[1] + (q[1] - p[1]) * d / L_)
        poly = [pull(o0, o1, gap * 1.6), pull(o1, o0, gap * 1.6), pull(i1, i0, gap * 0.6), pull(i0, i1, gap * 0.6)]
        m_ = gem.mask_poly(n, n, poly)
        # bevel: the plate's coverage blurred and offset tells which edges face the light (upper left)
        hi = np.clip(m_ - gem.shift(m_, 2, 2), 0, 1)
        lo = np.clip(m_ - gem.shift(m_, -2, -2), 0, 1)
        plates.append((m_, hi, lo, poly))
    tints = {"teal": None, "yellow": gem.hexrgb("#FFC83C"), "coral": gem.hexrgb("#FF5A4E")}

    def plate_layer(m_, hi, lo, poly, tint):
        t = tex.copy()
        if tint is not None:
            g = gem.lum(t)[..., None]
            t = np.clip(tint[None, None, :] * (0.35 + 1.6 * np.sqrt(g)), 0, 1)
        t = screen(t, np.ones(3)[None, None, :] * (0.55 * hi)[..., None])
        t = t * (1 - 0.45 * lo)[..., None]
        # two chrome bolts on each plate, a third of the way in from each end, on the band's middle
        mx = [(poly[0][0] + poly[3][0]) / 2, (poly[1][0] + poly[2][0]) / 2]
        my = [(poly[0][1] + poly[3][1]) / 2, (poly[1][1] + poly[2][1]) / 2]
        for f in (0.28, 0.72):
            bx, by = mx[0] + (mx[1] - mx[0]) * f, my[0] + (my[1] - my[0]) * f
            d = gem.mask_disc(n, n, bx, by, 0.75 * PPU)
            dh = gem.mask_disc(n, n, bx - 0.3 * PPU, by - 0.3 * PPU, 0.35 * PPU)
            t = t * (1 - d[..., None]) + (np.array([0.45, 0.5, 0.58]) * d[..., None])
            t = screen(t, np.ones(3)[None, None, :] * (0.9 * dh)[..., None])
        return rgba(t, m_)

    def compose_frame(count, flash=False):
        img = hull.copy()
        col = "teal" if count >= 4 else ("yellow" if count >= 2 else "coral")
        for idx in range(6):
            e = ARMOUR_ORDER[idx]
            if (6 - idx) <= count:
                img = gem.over(plate_layer(*plates[e], tints[col]), img)
        if flash:
            r_ = np.clip(r / (DRONE_ARMOUR * PPU), 0, 1)
            k_ = (0.62 + 0.36 * (1 - r_) ** 2)[..., None]
            img[..., :3] = img[..., :3] * (1 - k_) + k_ * gem.hexrgb("#FFF8EC")[None, None, :]
        return img

    def with_shadow(img, z=3.0, strength=0.55):
        sh = gem.shadow_layer(img[..., 3], SHADOW_PER_Z[0] * z * PPU, SHADOW_PER_Z[1] * z * PPU, 1.4 * PPU, strength)
        return gem.over(img, sh)

    def eye_glow(img, level):
        g = gem.blur(eye, 2.0 * PPU) * level
        out = img.copy()
        out[..., :3] = screen(out[..., :3], gem.hexrgb(P.NEON[P.PINK])[None, None, :] * g[..., None])
        out[..., :3] = screen(out[..., :3], np.ones(3)[None, None, :] * (eye * 0.35 * level)[..., None])
        return out

    def warp(img, sx, sy, shear=0.0, rot=0.0, scale=1.0):
        """Scale about the centre (foreshortening), shear x by y, rotate (degrees, clockwise)."""
        pre = np.concatenate([img[..., :3] * img[..., 3:4], img[..., 3:4]], axis=2)
        a_ = math.radians(rot)
        # inverse map: output -> input
        M = np.array([[sx * scale * math.cos(a_), -sy * scale * math.sin(a_) + shear],
                      [sx * scale * math.sin(a_), sy * scale * math.cos(a_)]])
        Mi = np.linalg.inv(M)
        yy, xx = np.mgrid[0:n, 0:n].astype(np.float64)
        dx, dy = xx + 0.5 - c, yy + 0.5 - c
        sxp = Mi[0, 0] * dx + Mi[0, 1] * dy + c - 0.5
        syp = Mi[1, 0] * dx + Mi[1, 1] * dy + c - 0.5
        res = gem.bilinear(pre, sxp, syp)
        inside = (sxp >= -0.5) & (sxp <= n - 0.5) & (syp >= -0.5) & (syp <= n - 0.5)
        res = res * inside[..., None]
        al = res[..., 3:4]
        return np.concatenate([np.where(al > 1e-6, res[..., :3] / np.maximum(al, 1e-6), 0), al], axis=2)

    cells, frames = [], []
    for count in (6, 5, 4, 3, 2, 1, 0):
        cells.append(with_shadow(eye_glow(compose_frame(count), 0.35)))
        frames.append("armour%d" % count)
    cells.append(with_shadow(compose_frame(6, flash=True)))
    frames.append("hit")
    dive = eye_glow(compose_frame(6), 1.0)
    dive[..., :3] *= 0.9
    cells.append(with_shadow(warp(dive, 1.0, math.cos(math.radians(24))), z=4.0))
    frames.append("dive")
    bare = hull.copy()
    out_eye = gem.blur(eye, 0.6)[..., None]
    bare[..., :3] = bare[..., :3] * (1 - out_eye) + gem.hexrgb("#1A1030")[None, None, :] * out_eye
    for label, sc, dark in (("down1", 0.94, 0.72), ("down2", 0.84, 0.52)):
        d = warp(bare, math.cos(math.radians(14)), math.cos(math.radians(10)), shear=0.06, rot=8.0, scale=sc)
        d[..., :3] *= dark
        cells.append(with_shadow(d, z=1.5, strength=0.45))
        frames.append(label)
    sheet("drone", (cell, cell), 6, frames, cells)


# ---- the Pylon -----------------------------------------------------------------------------------------------------
def pylon():
    """The Pylon pop-up (layout pylon, r 10) from one master: a glossy coral dome with a chrome base ring and an
    amber beacon, seen from above, rising through a chrome bezel in the floor. Down: the dome sunk in its pit,
    dark. Rising and up: the dome lit, a little larger as it nears the eye, its shadow longer with its height.
    (It replaces phase 1's pylon, whose chequered cap read like a well-known eight-segment mark.)"""
    cell = 64
    n = cell * PPU
    R = L["pylon"]["r"] * PPU
    src = gem.load("pylon_v1.png")
    scx, scy, sr = gem.find_disc(src, 0.08)
    half = int(math.ceil(sr * 1.02))
    crop = src[int(round(scy)) - half:int(round(scy)) + half, int(round(scx)) - half:int(round(scx)) + half]
    c = n / 2.0
    r, _ = radial(n)

    def dome(scale, light):
        size = int(round(2 * half * R * scale / sr))
        d = gem.resize(crop, size, size) * light
        rgb = np.zeros((n, n, 3))
        o = (n - size) // 2
        rgb[o:o + size, o:o + size] = d
        a = gem.mask_disc(n, n, c, c, R * scale - 0.4)
        return rgba(rgb, a)

    # the bezel: a chrome ring (r 10.4-11.8) round a dark pit, flush with the floor
    ring_a = gem.mask_disc(n, n, c, c, 11.8 * PPU) * (1 - gem.mask_disc(n, n, c, c, 10.4 * PPU))
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float64)
    lit_side = np.clip(0.5 - ((xx - c) + (yy - c)) / (2 * 11.8 * PPU), 0, 1)       # brighter toward the upper left
    ring_rgb = (gem.hexrgb(P.CH_LO) * (1 - lit_side[..., None]) + gem.hexrgb(P.CH_HI) * lit_side[..., None])
    bezel = rgba(ring_rgb, ring_a)
    pit = rgba(np.ones((n, n, 3)) * gem.hexrgb("#0C0A20"), gem.mask_disc(n, n, c, c, 10.6 * PPU))
    cells = []
    for label, z, scale, light in (("down", 0.0, 0.94, 0.42), ("rise1", 9.0, 1.0, 1.0), ("rise2", 17.5, 1.04, 1.0),
                                   ("up", 26.6, 1.08, 1.0)):
        img = gem.over(bezel, pit)
        if z > 0:
            # the post's shadow: its disc swept from the base to the top's shadow, down-right with its height
            sh = np.zeros((n, n))
            steps = 12
            for k in range(steps + 1):
                t = k / steps
                sh = np.maximum(sh, gem.mask_disc(n, n, c + RAMP_SHADOW[0] * z * t * PPU, c + RAMP_SHADOW[1] * z * t * PPU,
                                                   R * (0.9 + 0.1 * t)))
            shadow = rgba(np.ones((n, n, 3)) * gem.hexrgb(SHADOW), gem.blur(sh, 0.9 * PPU) * 0.55)
            img = gem.over(shadow, img)
        img = gem.over(dome(scale, light), img)
        cells.append(img)
    sheet("pylon", (cell, cell), 4, ["down", "rise1", "rise2", "up"], cells)


# ---- the Prop Wash turntable -----------------------------------------------------------------------------------
PROP_R = L["propWash"]["r"]     # 38
PROP_CELL = 84                  # the sheets' cell (units)
PROP_MASTER = "prop_v2.png"     # build 5: a bright propeller on a swirl disc (build 4's prop_v1.png read too dark)
PROP_REF_DEG = 90.0             # the master's blade that makes all three: the one pointing straight down
PROP_REF = math.radians(PROP_REF_DEG)
PROP_HUB = 4.8                  # the spinner (units): the master's chrome cap, magnified over the blade roots
PROP_HUB_SRC = 0.075            # the master's spinner radius, as a share of its disc's
PROP_RIM = 36.6                 # the master's chrome rim, from here to the disc's edge (it does not turn)
PROP_TIPS = 34.6                # the blades end inside this radius (the master's reach 34.1)
PROP_WIDEN = 1.25               # the blades are drawn this much wider than the master's, so they read at phone size
PROP_SWIRL = 3.2                # how far the printed swirl winds: 3 t + PROP_SWIRL ln r is constant along an arm
# The printed disc's colours, from the master (sRGB): its teal middle, indigo edge and the swirl's violet; the arms
# lean violet and blue, which cost little luminance (the disc is floor paint: check.py FLOOR).
PROP_DECK = {"mid": "#0E5A6F", "edge": "#1E1452", "teal": "#3FB8BC", "violet": "#6C5CE8", "line": "#BFE8F2"}
PROP_TIP_RING = (31.0, 33.6)    # where the blades' yellow tips run (units): the blur's bright ring
PROP_TIP = "#FFC23A"
# Luminance (relative, knee and ceiling): the disc's paint stays at the floor's level, the blades and the chrome
# well above it, the blur's still part at the paint's level but for its ring.
PROP_DECK_LUM = (0.034, 0.057)
PROP_BLADE_LUM = (0.24, 0.43)
PROP_CHROME_LUM = (0.22, 0.42)
PROP_HAZE_LUM = (0.026, 0.036)
PROP_RING_LUM = (0.035, 0.06)  # the tips' still ring, dimmer: the tip arcs run over it
# The blur sheet turns at 9 rad/s (FL400 and FL500): 4.3 blade passes a second. WCAG 2.3.1 allows three flashes a
# second, so no pixel of it may move 0.10 in relative luminance over its frames (tools/fxreel/FlashMeter.hpp
# counts a change from 0.10; check.py checks the sheet): the trail's swing is held to PROP_BLUR_SWING.
PROP_BLUR_SWING = 0.085
PROP_GHOST_SWING = 0.022        # of which the blades' ghost; the rest is the speed lines'
PROP_TRAIL = 50.0               # degrees of the clockwise turn the ghost behind a blade covers
PROP_LEAD = 5.0                 # and how far its soft head runs ahead of the blade
PROP_LINES = (12.0, 19.0, 26.0) # the speed lines' radii (units): on the disc's printed rings
PROP_LINE_RUN = 46.0            # degrees behind the blade a speed line fades out over
PROP_LINE = "#D2F6FF"
PROP_TIP_RUN = 75.0             # degrees behind a blade its tip's bright arc fades out over


def prop_master():
    """The master as float RGB, its disc's centre and radius (pixels), and its spinner's centre."""
    src = gem.load(PROP_MASTER)
    scx, scy, sr = gem.find_disc(src, 0.06)
    # the spinner: the neutral (chrome) pixels near the middle
    yy, xx = np.mgrid[0:src.shape[0], 0:src.shape[1]].astype(np.float64)
    near = np.hypot(xx + 0.5 - scx, yy + 0.5 - scy) < PROP_HUB_SRC * sr
    chrome = near & (np.abs(src[..., 0] - src[..., 2]) < 0.08) & (gem.lum(src) > 0.2)
    return src, scx, scy, sr, ((xx + 0.5)[chrome].mean(), (yy + 0.5)[chrome].mean())


def prop_fold(t, centre):
    """Angles folded into the 120-degree sector round `centre`: every blade is the master's blade there."""
    rel = gem.angle_wrap(t - centre)
    return t - np.round(rel / (2 * math.pi / 3)) * (2 * math.pi / 3)


def prop_deck(ru, t):
    """The printed disc (sRGB float) at radius ru (units) and screen angle t (radians, clockwise from +x): the
    master's teal middle fading to its indigo edge, a three-armed airflow swirl in teal and violet that trails the
    clockwise spin, and three faint rings. Exactly three-fold symmetric, graded to the floor's paint."""
    k = smooth(5.0, 34.0, ru)[..., None]
    rgb = gem.hexrgb(PROP_DECK["mid"]) * (1 - k) + gem.hexrgb(PROP_DECK["edge"]) * k
    phase = 3.0 * t + PROP_SWIRL * np.log(np.maximum(ru, 0.5) / 12.0)
    env = smooth(PROP_HUB + 0.5, PROP_HUB + 5.0, ru) * (1 - smooth(30.0, 35.5, ru))
    teal = ((0.5 + 0.5 * np.cos(phase)) ** 4 * env)[..., None] * 0.55
    violet = ((0.5 + 0.5 * np.cos(phase + math.pi)) ** 3 * env)[..., None] * 0.75
    rgb = rgb * (1 - teal - violet) + gem.hexrgb(PROP_DECK["teal"]) * teal + gem.hexrgb(PROP_DECK["violet"]) * violet
    for rr in PROP_LINES:
        line = (np.clip(1 - np.abs(ru - rr) / 0.4, 0, 1) * 0.25)[..., None]
        rgb = rgb * (1 - line) + gem.hexrgb(PROP_DECK["line"]) * line
    return gem.grade_luminance(rgb, gain=0.7, knee=PROP_DECK_LUM[0], ceiling=PROP_DECK_LUM[1])


def prop_disc_profile(src, scx, scy, sr):
    """The master's disc colour at each radius away from its blades (a median per 1/400 of the radius): what a
    blade's anti-aliased edge is mixed with there, to be taken back out."""
    yy, xx = np.mgrid[0:src.shape[0], 0:src.shape[1]].astype(np.float64)
    r = np.hypot(xx + 0.5 - scx, yy + 0.5 - scy) / sr
    t = np.arctan2(yy + 0.5 - scy, xx + 0.5 - scx)
    away = np.ones(r.shape, bool)
    for k in range(3):
        away &= np.abs(gem.angle_wrap(t - PROP_REF - k * 2 * math.pi / 3)) > math.radians(32)
    bins = np.clip((r * 400).astype(np.int64), 0, 400)
    prof = np.zeros((401, 3))
    for b in range(401):
        m = away & (bins == b)
        prof[b] = np.median(src[m], axis=0) if m.any() else prof[b - 1]
    return prof


def prop_blades(master, prof, N, turn):
    """The three blades turned `turn` radians clockwise, straight-alpha RGBA at N x N: in each 120-degree sector the
    master's reference blade, cut out by colour (the blades are cream, orange and yellow, the disc under them
    blue), its edge un-mixed from the master's disc (prof), graded bright."""
    src, scx, scy, sr, _ = master
    reach = sr * (PROP_CELL / 2.0) / PROP_R
    rgb = gem.polar_sample(src, scx, scy, reach, N, lambda r, t: PROP_REF + gem.angle_wrap(
        prop_fold(t - turn, PROP_REF) - PROP_REF) / PROP_WIDEN)
    Rr, T = radial(N)
    ru = Rr / (N / PROP_CELL)
    rel = np.abs(gem.angle_wrap(prop_fold(T - turn, PROP_REF) - PROP_REF))
    a = smooth(-0.20, -0.04, rgb[..., 0] - rgb[..., 2])
    a = a * (1 - smooth(math.radians(22), math.radians(28), rel)) * (1 - smooth(PROP_TIPS - 0.6, PROP_TIPS, ru))
    a = a * smooth(PROP_HUB - 2.0, PROP_HUB - 1.0, ru)
    under = prof[np.clip((ru / PROP_R * 400).astype(np.int64), 0, 400)]
    clean = np.clip((rgb - (1 - a[..., None]) * under) / np.maximum(a[..., None], 0.05), 0, 1)
    clean = np.where(a[..., None] > 0.05, clean, rgb)
    clean = gem.grade_luminance(clean, gain=0.85, knee=PROP_BLADE_LUM[0], ceiling=PROP_BLADE_LUM[1], sat=1.5)
    return rgba(clean, a)


def prop_static(master, N):
    """The parts that do not turn (they look the same at any angle, and their highlights stay where the light is):
    the chrome spinner, the master's magnified so it covers the blade roots, with its shadow; and the master's
    chrome rim. Straight-alpha RGBA layers, N x N, bottom first."""
    src, scx, scy, sr, (hx, hy) = master
    ppu = N / PROP_CELL
    Rr, _ = radial(N)
    ru = Rr / ppu
    hub_rgb = gem.polar_sample(src, hx, hy, PROP_HUB_SRC * sr * (PROP_CELL / 2.0) / PROP_HUB, N, lambda r, t: t)
    hub_rgb = gem.grade_luminance(hub_rgb, gain=0.85, knee=PROP_CHROME_LUM[0], ceiling=PROP_CHROME_LUM[1])
    hub_a = gem.mask_disc(N, N, N / 2.0, N / 2.0, PROP_HUB * ppu, soft=0.15 * ppu)
    shadow = gem.shadow_layer(hub_a, SHADOW_PER_Z[0] * 2.0 * ppu, SHADOW_PER_Z[1] * 2.0 * ppu, 0.7 * ppu, 0.6, SHADOW)
    rim_rgb = gem.polar_sample(src, scx, scy, sr * (PROP_CELL / 2.0) / PROP_R, N, lambda r, t: t)
    rim_rgb = gem.grade_luminance(rim_rgb, gain=0.6, knee=PROP_CHROME_LUM[0], ceiling=PROP_CHROME_LUM[1])
    rim = rgba(rim_rgb, smooth(PROP_RIM - 0.3, PROP_RIM + 0.2, ru))
    return [shadow, rgba(hub_rgb, hub_a), rim]


def prop_turning(master, prof, N, turn):
    """The disc and blades turned `turn` radians clockwise, with the blades' shadow on the disc (cast down-right,
    where the table's light puts it, whatever the turn): float sRGB, N x N."""
    Rr, T = radial(N)
    ppu = N / PROP_CELL
    deck = prop_deck(Rr / ppu, T - turn)
    blades = prop_blades(master, prof, N, turn)
    sh = gem.blur(gem.shift(blades[..., 3], int(round(SHADOW_PER_Z[0] * 2.5 * ppu)),
                            int(round(SHADOW_PER_Z[1] * 2.5 * ppu))), 1.0 * ppu) * 0.6
    deck = deck * (1 - sh[..., None]) + gem.hexrgb(SHADOW) * sh[..., None]
    a = blades[..., 3:4]
    return blades[..., :3] * a + deck * (1 - a)


def lum_lin(li):
    return 0.2126 * li[..., 0] + 0.7152 * li[..., 1] + 0.0722 * li[..., 2]


def prop_blur_polar(master, prof, N, cols=3600):
    """The blur sheet's turning part in polar terms (rows: radius in pixels from the middle, 0.5 apart from 0.5;
    columns: screen angle in 0.1-degree steps, clockwise from +x), float sRGB, in linear light where it mixes (a
    blur averages light). Still (the same at every angle): the turning part averaged round each circle, held to
    the disc's paint, with the blades' yellow tips run into a ring; on that ring a bright arc behind each tip. Moving with the blades: a faint ghost of
    each (what passed a point in the last PROP_TRAIL degrees of the clockwise turn, the newest the most, less that
    average), and three speed lines behind each blade on the disc's printed rings, bright at the blade and
    fading behind it, so the way it turns reads at a glance. The moving part's swing in luminance at any point
    stays under PROP_BLUR_SWING (WCAG 2.3.1)."""
    ppu = N / PROP_CELL
    base = gem.to_lin(prop_turning(master, prof, N, 0.0))
    rows = N // 2 + 2
    rad_ = np.arange(rows) + 0.5
    ang = (np.arange(cols) + 0.5) * (2 * math.pi / cols)
    px = N / 2.0 + rad_[:, None] * np.cos(ang)[None, :] - 0.5
    py = N / 2.0 + rad_[:, None] * np.sin(ang)[None, :] - 0.5
    pol = gem.bilinear(base, px, py)
    span = int(round(PROP_TRAIL / 360.0 * cols))
    lead = int(round(PROP_LEAD / 360.0 * cols))
    m = np.arange(-lead, span)
    w = np.where(m < 0, (1.0 + m / lead) ** 2, (1.0 - m / span) ** 2)
    w /= w.sum()
    kern = np.zeros(cols)
    kern[m % cols] = w
    # trail(theta) = sum_m w[m] pol(theta + m): the disc as it stood m columns of turn ago (m < 0: the soft
    # head, a little ahead), a circular correlation round each circle through the FFT
    trail = np.fft.irfft(np.fft.rfft(pol, axis=1) * np.conj(np.fft.rfft(kern))[None, :, None], n=cols, axis=1)
    mean = pol.mean(axis=1, keepdims=True)
    swing = trail - mean
    ls = lum_lin(swing)
    gain = np.minimum(1.0, PROP_GHOST_SWING / np.maximum(ls.max(axis=1) - ls.min(axis=1), 1e-9))
    k = int(round(ppu))                        # the ghost's strength changes gently with the radius
    gain = np.array([gain[max(0, i - k):i + k + 1].min() for i in range(rows)])
    ru = rad_ / ppu
    ring = (smooth(PROP_TIP_RING[0] - 0.8, PROP_TIP_RING[0] + 0.4, ru) *
            (1 - smooth(PROP_TIP_RING[1] - 0.4, PROP_TIP_RING[1] + 0.6, ru)))[:, None, None]
    # the haze: that average, half of it the printed disc's own colours run together (teal in the middle, violet,
    # indigo at the edge), so the blur keeps the disc's colour rather than going grey
    kr = smooth(4.0, 20.0, ru)[:, None, None]
    ke = smooth(22.0, 34.0, ru)[:, None, None]
    tint = gem.to_lin(gem.hexrgb(PROP_DECK["mid"])) * (1 - kr) + gem.to_lin(gem.hexrgb(PROP_DECK["violet"])) * kr
    tint = tint * (1 - ke) + gem.to_lin(gem.hexrgb(PROP_DECK["edge"])) * ke
    haze = gem.grade_luminance(gem.to_srgb(0.5 * mean + 0.5 * tint * (lum_lin(mean) / np.maximum(lum_lin(tint), 1e-6))[..., None]),
                               gain=1.0, knee=PROP_HAZE_LUM[0], ceiling=PROP_HAZE_LUM[1], sat=1.3)
    tip = gem.to_srgb(mean * 0.4 + gem.to_lin(gem.hexrgb(PROP_TIP))[None, None, :] * 0.6)
    tip = gem.grade_luminance(tip, gain=1.0, knee=PROP_RING_LUM[0], ceiling=PROP_RING_LUM[1])
    out = gem.to_lin(haze) * (1 - ring) + gem.to_lin(tip) * ring + gain[:, None, None] * swing
    # the speed lines: behind each blade's axis (PROP_REF + 120 k), PROP_LINE_RUN degrees long
    deg = np.degrees(ang)
    def behind(length):
        """How bright a mark that trails each blade's axis (PROP_REF + 120 k) by up to `length` degrees is."""
        run = np.zeros(cols)
        for b in range(3):
            phi = (PROP_REF_DEG + 120.0 * b - deg + 180.0) % 360.0 - 180.0     # degrees behind the blade's axis
            run = np.maximum(run, np.where(phi < 0, np.clip(1.0 + phi / 6.0, 0, 1) ** 2,
                                           np.clip(1.0 - phi / length, 0, 1) ** 1.5))
        return run
    run = behind(PROP_LINE_RUN)
    across = np.zeros(rows)
    for r0 in PROP_LINES:
        across = np.maximum(across, np.exp(-0.5 * ((ru - r0) / 0.55) ** 2))
    line = gem.to_lin(gem.hexrgb(PROP_LINE))
    out = out + (PROP_BLUR_SWING - PROP_GHOST_SWING) / lum_lin(line) * line[None, None, :] * \
        (across[:, None] * run[None, :])[..., None]
    # the three tips: a bright yellow arc over the still ring behind each, so the spin keeps its three blades
    tip_lin = gem.to_lin(gem.hexrgb(PROP_TIP))
    out = out + (PROP_BLUR_SWING - PROP_GHOST_SWING) / lum_lin(tip_lin) * tip_lin[None, None, :] * \
        (ring[:, :, 0] * behind(PROP_TIP_RUN)[None, :])[..., None]
    return gem.to_srgb(np.clip(out, 0.0, 1.0))


def propwash():
    """The Prop Wash turntable from prop_v2.png: a bright three-blade propeller on a printed disc, exactly three-fold
    symmetric (every blade is the master's downward blade; the swirl under it is drawn three-armed), so a third of
    a turn is the whole loop and frame 24 (120 degrees) is frame 0 again. The disc turns clockwise; the chrome
    spinner and rim do not. The sharp sheet turns it 5 degrees a frame (FL200 and FL300); the blur sheet, 10
    degrees a frame (FL400 and FL500), is prop_blur_polar turned. Graded to the floor's limits (check.py FLOOR)."""
    master = prop_master()
    prof = prop_disc_profile(*master[:4])
    n = PROP_CELL * PPU
    ss = 2
    N = n * ss
    R = PROP_R * PPU * ss
    alpha = gem.mask_disc(N, N, N / 2.0, N / 2.0, R - 0.5 * ss, soft=0.75 * ss)
    static = prop_static(master, N)

    def finish(turning):
        img = rgba(turning, np.ones((N, N)))
        for layer in static:
            img = gem.over(layer, img)
        img[..., 3] = alpha
        return gem.resize_premul(img, n, n)

    sharp = [finish(prop_turning(master, prof, N, math.radians(5.0 * k))) for k in range(24)]
    cols = 3600
    pol = prop_blur_polar(master, prof, N, cols)
    ext = np.concatenate([pol, pol[:, :2]], axis=1)
    rows = pol.shape[0]
    yy, xx = np.mgrid[0:N, 0:N].astype(np.float64)
    dx, dy = xx + 0.5 - N / 2.0, yy + 0.5 - N / 2.0
    rr_ = np.hypot(dx, dy)
    tt = np.arctan2(dy, dx) % (2 * math.pi)
    blurred = []
    for j in range(12):
        col = ((tt - math.radians(10.0 * j)) % (2 * math.pi)) / (2 * math.pi) * cols - 0.5
        turning = gem.bilinear(ext, np.where(col < 0, col + cols, col), np.clip(rr_ - 0.5, 0, rows - 1))
        blurred.append(finish(turning))
    sheet("propwash", (PROP_CELL, PROP_CELL), 6, ["rot%03d" % (k * 5) for k in range(24)], sharp)
    sheet("propwash_blur", (PROP_CELL, PROP_CELL), 6, ["blur%03d" % (k * 10) for k in range(12)], blurred)


# The Prop Wash's ground ring (build 5; it was a Blender sheet): flush round the turntable, r 38.6 to 48.4, three
# curved arrows on it pointing the way the disc turns (clockwise), each running from a faint teal tail to the
# blades' yellow at its head. Flush with the playfield: under check.py's floor limits.
RING_CELL = 100
RING_PIT = 38.6                 # the turntable's pit (under the disc; a dark gap shows round its edge)
RING_BAND = (40.6, 45.2)        # an arrow's body
RING_HEAD = (39.6, 46.2)        # its head, at its widest
RING_RIM = (47.2, 48.4)         # the chrome edge
RING_HEADS = (100.0, 220.0, 340.0)   # where the heads' bases stand (screen degrees, clockwise from +x)
RING_RUN = 92.0                 # degrees of body behind each head
RING_TIP = 10.0                 # degrees from a head's base to its point


def propwash_ring():
    """The ground ring: a dark plate round the turntable's pit with a chrome edge, and on it three curved arrows
    that say which way the disc turns (clockwise, as it always does). Each arrow runs RING_RUN degrees from a
    faint teal tail to a yellow body, then a head RING_TIP degrees long, with an ink outline. Drawn analytically
    at twice the cell's resolution, then halved."""
    ss = 2
    n = RING_CELL * PPU * ss
    ppu = PPU * ss
    Rr, T = radial(n)
    ru = Rr / ppu
    deg = np.degrees(T) % 360.0
    px = 1.0 / ppu                                # a pixel, in units: the soft edge

    def band(r0, r1):
        return np.clip((ru - r0) / px + 0.5, 0, 1) * np.clip((r1 - ru) / px + 0.5, 0, 1)

    # the plate: ink pit, a dark violet band lighter toward its outer edge, a dark lip at the pit
    rgb = np.ones((n, n, 3)) * gem.hexrgb(P.INK)
    plate = band(RING_PIT, RING_RIM[0] + 0.2)[..., None]
    shade_ = smooth(RING_PIT, RING_RIM[0], ru)[..., None]
    rgb = rgb * (1 - plate) + (gem.hexrgb("#12143E") * (1 - shade_) + gem.hexrgb("#1E2260") * shade_) * plate
    lip = band(RING_PIT, RING_PIT + 0.7)[..., None] * 0.8
    rgb = rgb * (1 - lip) + gem.hexrgb(P.CH_LO) * 0.7 * lip
    # the arrows: coverage of a body (an annular sector) and a head (a triangle in angle and radius), each with
    # an ink outline 0.45 units round it
    mid = (RING_HEAD[0] + RING_HEAD[1]) / 2.0
    half = (RING_HEAD[1] - RING_HEAD[0]) / 2.0

    def arrow(grow):
        cover = np.zeros((n, n))
        along = np.zeros((n, n))                  # 0 at a tail, 1 at a head's base
        for h in RING_HEADS:
            phi = (deg - (h - RING_RUN)) % 360.0             # degrees from the tail, clockwise
            # body: from the tail to the head's base, between RING_BAND's radii
            ang = np.minimum(phi, RING_RUN - phi) * np.pi / 180.0 * ru     # distance to the ends (units)
            body = np.clip((ang + grow) / px + 0.5, 0, 1) * band(RING_BAND[0] - grow, RING_BAND[1] + grow)
            body = np.where(phi <= RING_RUN + 1.0, body, 0.0)
            # head: its half-width shrinks from `half` at the base to 0 at the point
            q = phi - RING_RUN                                # degrees past the base
            w = half * (1.0 - q / RING_TIP)
            inside = (w + grow) - np.abs(ru - mid)
            back = q * np.pi / 180.0 * ru + grow             # past the base (units)
            # the head's slanted sides: distance across them, roughly (the head is small)
            side = inside / math.sqrt(1.0 + (half / (RING_TIP * np.pi / 180.0 * mid)) ** 2)
            head = np.clip(side / px + 0.5, 0, 1) * np.clip(back / px + 0.5, 0, 1)
            head = np.where((q > -1.0) & (q < RING_TIP + 2.0), head, 0.0)
            c = np.maximum(body, head)
            cover = np.maximum(cover, c)
            along = np.where(c > 0, np.clip(phi / RING_RUN, 0, 1), along)
        return cover, along

    outline, _ = arrow(0.45)
    cover, along = arrow(0.0)
    rgb = rgb * (1 - outline[..., None]) + gem.hexrgb(P.INK) * outline[..., None]
    # colour along an arrow: teal, then yellow from two thirds on; faint at the tail
    teal, yellow, hot = gem.hexrgb("#1FA2AE"), gem.hexrgb(PROP_TIP), gem.hexrgb("#FF8A2A")
    k1 = smooth(0.35, 0.80, along)[..., None]
    col = teal * (1 - k1) + yellow * k1
    k2 = smooth(0.98, 1.0, along)[..., None] * smooth(RING_HEAD[0], mid, ru)[..., None] * 0.35
    col = col * (1 - k2) + hot * k2               # the head's inner edge a little hotter
    fade = (0.25 + 0.75 * smooth(0.0, 0.45, along))[..., None]
    a = cover[..., None] * fade
    rgb = rgb * (1 - a) + col * a
    # the chrome edge, lit from the upper left
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float64)
    lit = np.clip(0.5 - ((xx - n / 2.0) + (yy - n / 2.0)) / (2 * RING_RIM[1] * ppu), 0, 1)[..., None]
    chrome = gem.hexrgb(P.CH_LO) * (1 - lit) + gem.hexrgb(P.CH_MID) * lit
    rim = band(*RING_RIM)[..., None]
    rgb = rgb * (1 - rim) + chrome * rim
    rgb = gem.grade_luminance(rgb, gain=1.0, knee=0.22, ceiling=0.40)
    alpha = np.clip((RING_RIM[1] - ru) / px + 0.5, 0, 1)
    sheet("propwash_ring", (RING_CELL, RING_CELL), 1, ["ring"], [gem.resize_premul(rgba(rgb, alpha), n // ss, n // ss)],
          note="flush; baked into the floor round the turntable by make_floor.py")


# ---- the Flight Deck ---------------------------------------------------------------------------------------------
def C(h, a=255):
    r, g, b = (int(round(v * 255)) for v in gem.hexrgb(h))
    return skia.Color(r, g, b, int(a))


def paint_fill(col, a=255, blur_sigma=0.0):
    p = skia.Paint(AntiAlias=True, Color=C(col, a))
    if blur_sigma > 0:
        p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur_sigma))
    return p


def paint_stroke(col, w, a=255, cap=skia.Paint.kRound_Cap, blur_sigma=0.0):
    p = paint_fill(col, a, blur_sigma)
    p.setStyle(skia.Paint.kStroke_Style)
    p.setStrokeWidth(w)
    p.setStrokeCap(cap)
    p.setStrokeJoin(skia.Paint.kRound_Join)
    return p


def poly_path(pts, close=True):
    path = skia.Path()
    path.moveTo(*pts[0])
    for q in pts[1:]:
        path.lineTo(*q)
    if close:
        path.close()
    return path


class Canvas:
    """A transparent skia canvas in playfield units: PPU * ss pixels per unit, origin at a playfield point."""

    def __init__(self, w_units, h_units, origin, ss=2):
        self.k = PPU * ss
        self.ss = ss
        self.w, self.h = int(round(w_units * self.k)), int(round(h_units * self.k))
        self.origin = origin
        self.arr = np.zeros((self.h, self.w, 4), np.uint8)
        info = skia.ImageInfo.Make(self.w, self.h, skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType)
        self.surface = skia.Surface.MakeRasterDirect(info, self.arr)
        self.c = self.surface.getCanvas()
        self.c.scale(self.k, self.k)
        self.c.translate(-origin[0], -origin[1])

    def grid(self):
        ys, xs = np.mgrid[0:self.h, 0:self.w].astype(np.float64)
        return (xs + 0.5) / self.k + self.origin[0], (ys + 0.5) / self.k + self.origin[1]

    def put(self, rgba_f, clip=None):
        """Draw a straight-alpha float RGBA array of the canvas's pixel size over it."""
        u8 = gem.to_u8(rgba_f)
        img = skia.Image.fromarray(np.ascontiguousarray(u8), colorType=skia.kRGBA_8888_ColorType,
                                   alphaType=skia.kUnpremul_AlphaType)
        c = self.c
        c.save()
        if clip is not None:
            c.clipPath(clip, skia.ClipOp.kIntersect, True)
        c.resetMatrix()
        c.drawImage(img, 0, 0)
        c.restore()

    def rgba(self):
        """Straight-alpha float RGBA at PPU pixels per unit (downsampled through premultiplied alpha)."""
        self.surface.flushAndSubmit()
        pre = self.arr.astype(np.float64) / 255.0
        a = pre[..., 3:4]
        rgb = np.where(a > 1e-6, pre[..., :3] / np.maximum(a, 1e-6), 0.0)
        f = np.concatenate([np.clip(rgb, 0, 1), a], axis=2)
        return gem.resize_premul(f, self.w // self.ss, self.h // self.ss)


def deck_walls():
    """The Flight Deck's walls (layout): its left and bottom walls, the right wall's top, the arc of its back
    wall, and the shelf under the resting deck bat."""
    out = []
    for w in L["walls"]:
        (ax, ay), (bx, by) = w["a"], w["b"]
        if 460 <= min(ax, bx) and max(ax, bx) <= 570 and 145 <= min(ay, by) and max(ay, by) <= 315:
            out.append(w)
        elif (ax, ay) == (566.0, 300.0) and bx == 566.0:
            out.append({"a": [566.0, 300.0], "b": [566.0, 316.0], "r": w["r"]})
    return out


def deck_plate_path():
    """The deck's floor: the area its walls enclose, up to each wall's face (the walls themselves stay the
    background's chrome rails)."""
    walls = deck_walls()
    arc = [w for w in walls if w["a"][0] != w["b"][0] and w["a"][1] != w["b"][1]]
    arc_pts = [tuple(arc[0]["a"])] + [tuple(w["b"]) for w in arc]
    outline = [(476.0, 157.0), (476.0, 312.0), (566.0, 312.0)] + arc_pts
    region = poly_path(outline)
    for w in walls:
        stroke = skia.Path()
        stroke.moveTo(*w["a"])
        stroke.lineTo(*w["b"])
        p = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=2 * w["r"],
                       StrokeCap=skia.Paint.kRound_Cap)
        fat = skia.Path()
        p.getFillPath(stroke, fat)
        region = skia.Op(region, fat, skia.PathOp.kDifference_PathOp)
    return region


def flight_deck():
    """The Flight Deck's floor plate inside its walls: the deck master (a carrier deck, no markings) graded
    dark, with the landing area, centreline, threshold bars, catapult track, the CAT SHOT and deck-drain cups,
    hazard bars, deck lights and the FLIGHT DECK stencil drawn at their places, the paint worn by the plate's
    own grime. Frames: off, and lit (the deck open) in each Altitude GI colour."""
    x0, y0, cw, ch = 465.0, 140.0, 112, 184
    plate = deck_plate_path()
    tex = gem.load("deckplate_v1.png")
    # graded deck-dark and toned into the table's navy (the master is a neutral gunmetal)
    g = gem.lum(tex)[..., None]
    navy = gem.to_lin(gem.hexrgb("#2C3A7C"))
    tex = gem.to_srgb(np.clip(g * navy / max(0.2126 * navy[0] + 0.7152 * navy[1] + 0.0722 * navy[2], 1e-6), 0, 1))
    tex = gem.grade_luminance(tex, gain=0.62, knee=0.05, ceiling=0.12)
    (cx, cy), (hw, hh) = L["flightDeck"]["center"], L["flightDeck"]["halfSize"]     # (521, 232), (45, 80)
    cups = [(h["c"][0], h["c"][1], h["halfSize"][0], h["halfSize"][1]) for h in L["holes"]
            if h["type"] in ("catShot", "deckDrain")]                                    # CAT SHOT, deck drain
    assert len(cups) == 2, cups
    sx, sy, ex, ey = 532.0, 300.0, 495.0, 160.0      # the landing area's axis (as the phase 1 deck drew it)
    ang = math.atan2(ey - sy, ex - sx)
    nx, ny = -math.sin(ang), math.cos(ang)
    lights = []
    for sd in (-1, 1):
        for k in range(8):
            t = (k + 0.5) / 8
            lights.append((sx + (ex - sx) * t + sd * 19.5 * nx, sy + (ey - sy) * t + sd * 19.5 * ny, 1.15))
    for k in range(8):
        t = (k + 1.0) / 9 - 0.028
        lights.append((sx + (ex - sx) * t, sy + (ey - sy) * t, 0.95))
    for k in range(7):
        y = cy - hh + 14 + k * (2 * hh - 28) / 6
        lights.append((cx - hw + 9.0, y, 1.4))
    frames = ["off"] + ["lit_fl%d00" % (k + 1) for k in range(5)]
    cells = []
    for label in frames:
        cv = Canvas(cw, ch, (x0, y0))
        c = cv.c
        xs, ys = cv.grid()
        # the plate: the master stretched over the deck's box, graded deck-dark
        t = gem.resize(tex, int(round(hw * 2 * cv.k)), int(round(hh * 2 * cv.k)))
        full = np.zeros((cv.h, cv.w, 3))
        ox, oy = int(round((cx - hw - x0) * cv.k)), int(round((cy - hh - y0) * cv.k))
        full[oy:oy + t.shape[0], ox:ox + t.shape[1]] = t
        cv.put(rgba(full, np.ones((cv.h, cv.w))), clip=plate)
        # wear: the paint takes the plate's own grime (its luminance), as worn deck paint does
        grime = gem.lum(full)
        g0, g1 = np.percentile(grime, [5, 95])
        wear = np.clip(0.55 + 0.6 * (grime - g0) / max(g1 - g0, 1e-6), 0.5, 1.0)
        paint = Canvas(cw, ch, (x0, y0))
        p = paint.c
        p.save()
        p.clipPath(plate, skia.ClipOp.kIntersect, True)
        for sd in (-1, 1):
            p.drawLine(sx + sd * 16 * nx, sy + sd * 16 * ny, ex + sd * 16 * nx, ey + sd * 16 * ny,
                       paint_stroke(P.TABLE_A["F_PAINT_Y"], 1.4, cap=skia.Paint.kButt_Cap))
        for k in range(9):
            t0, t1 = k / 9.0, k / 9.0 + 0.055
            p.drawLine(sx + (ex - sx) * t0, sy + (ey - sy) * t0, sx + (ex - sx) * t1, sy + (ey - sy) * t1,
                       paint_stroke(P.TABLE_A["F_PAINT_W"], 1.6, cap=skia.Paint.kButt_Cap))
        for k in range(-3, 4):
            if k:
                o = k * 4.0
                p.drawLine(sx + o * nx - 4 * math.cos(ang), sy + o * ny - 4 * math.sin(ang),
                           sx + o * nx + 4 * math.cos(ang), sy + o * ny + 4 * math.sin(ang),
                           paint_stroke(P.TABLE_A["F_PAINT_W"], 1.8, cap=skia.Paint.kButt_Cap))
        for k in range(4):
            x = 483.0 + k * 8
            p.drawLine(x, 302.0, x + 4, 305.0, paint_stroke(P.TABLE_A["F_PAINT_Y"], 1.2, cap=skia.Paint.kButt_Cap))
        # the stencil, reading up the deck's left side
        f = art_font("SairaStencilOne-Regular.ttf", 7.0)
        p.save()
        p.translate(cx - hw + 15.5, cy + 2)
        p.rotate(-90)
        wtxt = f.measureText("FLIGHT DECK")
        p.drawString("FLIGHT DECK", -wtxt / 2, 2.5, f, paint_fill(P.TABLE_A["F_STENCIL"]))
        p.restore()
        p.restore()
        pa = paint.rgba()
        pa_up = gem.resize_premul(pa, cv.w, cv.h)
        pa_up[..., 3] *= wear
        cv.put(pa_up)
        # inner shade along the walls (the deck sits below its rails)
        edge = skia.Path(plate)
        c.save()
        c.clipPath(plate, skia.ClipOp.kIntersect, True)
        c.drawPath(edge, paint_stroke(P.INK, 4.0, a=150, blur_sigma=1.6))
        c.restore()
        # the catapult track: a floor-chrome slot to the CAT SHOT
        c.drawLine(532.0, 252.0, 498.0, 212.0, paint_stroke("#5A6478", 2.6))
        c.drawLine(532.0, 252.0, 498.0, 212.0, paint_stroke(P.INK, 1.1))
        c.drawLine(531.6, 251.4, 497.6, 211.4, paint_stroke("#8A96AC", 0.45, a=160))
        # the cups: a floor-chrome frame round a dark recess, shaded deeper toward the upper left
        for (hx, hy, ax, ay) in cups:
            outer = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(hx - ax - 1.5, hy - ay - 1.5, hx + ax + 1.5,
                                                             hy + ay + 1.5), 3.0, 3.0)
            inner = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(hx - ax, hy - ay, hx + ax, hy + ay), 2.2, 2.2)
            frame = skia.Paint(AntiAlias=True)
            frame.setShader(skia.GradientShader.MakeLinear([(hx - ax, hy - ay), (hx + ax, hy + ay)],
                                                           [C("#7A8498"), C("#3A4258"), C("#232838")]))
            c.drawRRect(outer, frame)
            c.drawRRect(inner, paint_fill("#06061A"))
            sh = skia.Paint(AntiAlias=True)
            sh.setShader(skia.GradientShader.MakeLinear([(hx - ax, hy - ay), (hx, hy)],
                                                        [C(P.INK, 230), C(P.INK, 0)]))
            c.drawRRect(inner, sh)
            wall = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=1.6)
            wall.setShader(skia.GradientShader.MakeLinear([(hx - ax, hy - ay), (hx + ax, hy + ay)],
                                                          [C("#2C3A7C", 0), C("#2C3A7C", 0), C("#46548E", 230)],
                                                          [0.0, 0.55, 1.0]))
            c.save(); c.clipRRect(inner, skia.ClipOp.kIntersect, True); c.drawRRect(inner, wall); c.restore()
        # deck lights: dark lenses; lit, in the Altitude's GI colour with a small glow
        lit = label != "off"
        col = P.ALTITUDE_GI[int(label[-3]) - 1] if lit else None
        for (lx, ly, r) in lights:
            if not all(plate.contains(lx + dx, ly + dy) for dx, dy in ((-r - 1, 0), (r + 1, 0), (0, -r - 1),
                                                                      (0, r + 1))):
                continue                    # a light the deck's walls would cover
            if any(abs(lx - hx) < ax + 2.5 + r and abs(ly - hy) < ay + 2.5 + r for (hx, hy, ax, ay) in cups):
                continue                    # or a cup's frame
            c.drawCircle(lx, ly, r + 0.5, paint_fill(P.INK))
            if lit:
                c.drawCircle(lx, ly, r * 3.2, paint_fill(col, 70, blur_sigma=r * 1.4))
                c.drawCircle(lx, ly, r, paint_fill(gem_mix(col, "#FFFFFF", 0.45)))
            else:
                c.drawCircle(lx, ly, r, paint_fill("#1E3048"))
            c.drawCircle(lx - r * 0.35, ly - r * 0.35, r * 0.35, paint_fill("#FFFFFF", 150 if lit else 70))
        cells.append(cv.rgba())
    sheet("flight_deck", (cw, ch), 3, frames, cells, anchor=[x0, y0])


def gem_mix(a, b, t):
    ca, cb = gem.hexrgb(a), gem.hexrgb(b)
    v = ca + (cb - ca) * t
    return "#%02X%02X%02X" % tuple(int(round(x * 255)) for x in v)


# ---- the Runway and Skyway ramps -------------------------------------------------------------------------------
RAMP_HEIGHT = 34.0
RAMP_HALF = 15.6        # the clear channel's half width (units)
WIRE_FLOOR, WIRE_SIDE, WIRE_LIFT = 7.0, 12.0, 7.0
RAMP_SHADOW = (0.30, 0.40)      # a raised part's shadow, per unit of height (the light is high, upper left)


def densify(pts, step=2.0):
    out = []
    for a, b in zip(pts[:-1], pts[1:]):
        n = max(1, int(math.hypot(b[0] - a[0], b[1] - a[1]) / step))
        for k in range(n):
            out.append((a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n))
    out.append(tuple(pts[-1]))
    return out


def offset(pts, d):
    """The polyline moved d units to its left (screen, y down: left of the direction of travel)."""
    out = []
    for i, (x, y) in enumerate(pts):
        a = pts[max(i - 1, 0)]
        b = pts[min(i + 1, len(pts) - 1)]
        tx, ty = b[0] - a[0], b[1] - a[1]
        n = math.hypot(tx, ty) or 1.0
        out.append((x + ty / n * d, y - tx / n * d))
    return out


def arclen(pts):
    s = [0.0]
    for a, b in zip(pts[:-1], pts[1:]):
        s.append(s[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    return s


def polyline_sd(pts, X, Y):
    """For points (X, Y): the arc length s of the nearest point on the polyline, and the signed distance d to
    it (positive to the polyline's left, as offset())."""
    best = np.full(X.shape, np.inf)
    S = np.zeros(X.shape)
    D = np.zeros(X.shape)
    cum = arclen(pts)
    for i, (a, b) in enumerate(zip(pts[:-1], pts[1:])):
        vx, vy = b[0] - a[0], b[1] - a[1]
        l2 = vx * vx + vy * vy
        if l2 < 1e-9:
            continue
        t = np.clip(((X - a[0]) * vx + (Y - a[1]) * vy) / l2, 0.0, 1.0)
        px, py = a[0] + t * vx, a[1] + t * vy
        dist = np.hypot(X - px, Y - py)
        cross = (vx * (Y - a[1]) - vy * (X - a[0])) / math.sqrt(l2)
        take = dist < best
        best = np.where(take, dist, best)
        S = np.where(take, cum[i] + t * math.sqrt(l2), S)
        D = np.where(take, -cross, D)
    return S, D


def tube(c, pts, width, lo=P.CH_LO, mid=P.CH_MID, hi=P.CH_HI):
    """A chrome wire seen from above, lit from the upper left."""
    path = poly_path(pts, close=False)
    c.drawPath(path, paint_stroke(P.INK, width + 0.5))
    c.drawPath(path, paint_stroke(lo, width))
    c.save(); c.translate(-0.12 * width, -0.16 * width); c.drawPath(path, paint_stroke(mid, width * 0.62)); c.restore()
    c.save(); c.translate(-0.24 * width, -0.30 * width); c.drawPath(path, paint_stroke(hi, width * 0.24)); c.restore()


def ramp_profile(rail, plastic_until):
    pts = densify(rail)
    s = arclen(pts)
    apex = rail[plastic_until]
    i_ap = min(range(len(pts)), key=lambda i: math.hypot(pts[i][0] - apex[0], pts[i][1] - apex[1]))
    S_ap, S_end = s[i_ap], s[-1]

    def z_at(si):
        if si <= S_ap:
            t = si / S_ap
            return 1.5 + RAMP_HEIGHT * (3 * t * t - 2 * t * t * t)
        t = (si - S_ap) / (S_end - S_ap)
        return 1.5 + RAMP_HEIGHT * (1 - t) ** 1.3
    return pts, [z_at(v) for v in s], i_ap


def lifted(pts, zs, k=1.0):
    return [(x + RAMP_SHADOW[0] * z * k, y + RAMP_SHADOW[1] * z * k) for (x, y), z in zip(pts, zs)]


def ramp_cells(name, rail, colour, label, anchor, cell, frames, deck=None):
    """One ramp's frames. The clear channel from the mouth to the apex (rail points 0-3): a light tint, deeper
    walls with glossy rims, edge stripes, the decal master screen-printed on its straight entrance (its
    chevrons lit in the shot's neon in the lit frames), the acrylic master's reflections along it, the name,
    a floor-chrome apron with hazard bars at the mouth; then the two-wire chrome rail on posts down to the
    inlane; every part's shadow cast down-right by its height. deck: the Skyway's branch to the Flight Deck
    (layout deckRail from the diverter) and its diverter flap (turned 35 degrees in the to_deck frames)."""
    x0, y0 = anchor
    pts, zs, i_ap = ramp_profile(rail, 3)
    plastic = pts[:i_ap + 1]
    pz = zs[:i_ap + 1]
    wire = pts[i_ap:]
    wz = zs[i_ap:]
    shot = gem.hexrgb(colour)
    neon = gem.hexrgb(P.NEON[colour])
    decal = gem.load("ramp_decal_v1.png")
    acryl = gem.load("acrylic_v1.png")
    left = offset(plastic, RAMP_HALF)
    right = offset(plastic, -RAMP_HALF)
    channel = poly_path(left + right[::-1])
    branch = None
    if deck is not None:
        bpts = densify(deck)
        n = len(bpts)
        bz = [(1 - k / (n - 1)) * 9.7 + 1.5 * (k / (n - 1)) + 14.0 * math.sin(math.pi * k / (n - 1)) for k in range(n)]
        branch = (bpts, bz)
    # the entrance segment (mouth to rail point 1) carries the decal
    (ax_, ay_), (bx_, by_) = rail[0], rail[1]
    seg_len = math.hypot(bx_ - ax_, by_ - ay_)
    ux, uy = (bx_ - ax_) / seg_len, (by_ - ay_) / seg_len          # up the ramp
    vx, vy = uy, -ux                                                # its left
    cells = []
    probe = Canvas(cell[0], cell[1], (x0, y0))
    X, Y = probe.grid()
    S, D = polyline_sd(plastic, X, Y)
    for lab in frames:
        cv = Canvas(cell[0], cell[1], (x0, y0))
        c = cv.c
        # ---- shadows, all parts, softened ----
        shade = Canvas(cell[0], cell[1], (x0, y0))
        sc = shade.c
        sl, sr = lifted(left, pz), lifted(right, pz)
        sc.drawPath(poly_path(sl + sr[::-1]), paint_fill(SHADOW, 105))
        for d, dz in ((-WIRE_FLOOR, 0.0), (WIRE_FLOOR, 0.0), (-WIRE_SIDE, WIRE_LIFT), (WIRE_SIDE, WIRE_LIFT)):
            sc.drawPath(poly_path(lifted(offset(wire, d), [z + dz for z in wz]), close=False),
                        paint_stroke(SHADOW, 2.2, 150))
            if branch is not None:
                sc.drawPath(poly_path(lifted(offset(branch[0], d), [z + dz for z in branch[1]]), close=False),
                            paint_stroke(SHADOW, 2.0, 150))
        sh = shade.rgba()
        sh = gem.resize_premul(sh, cv.w, cv.h)
        sh[..., 3] = gem.blur(sh[..., 3], 1.4 * cv.k)
        cv.put(sh)
        # ---- the clear plastic channel ----
        tint = 1.0 - 0.35 + 0.35 * shot
        film = np.zeros((cv.h, cv.w, 4))
        film[..., :3] = tint
        film[..., 3] = 0.20
        # the acrylic master's reflections, lengthwise along the channel
        ah, aw = acryl.shape[:2]
        S_ap = arclen(plastic)[-1]
        au = np.clip((D / RAMP_HALF * 0.5 + 0.5) * (aw - 1), 0, aw - 1)
        av = np.clip((1.0 - S / S_ap) * (ah - 1), 0, ah - 1)
        refl = gem.lum(gem.bilinear(acryl, au, av))
        film[..., :3] = screen(film[..., :3], np.ones(3)[None, None, :] * (0.55 * refl)[..., None])
        film[..., 3] = np.clip(film[..., 3] + 0.55 * refl, 0, 0.9)
        # the decal on the entrance: rows 360-1200 of the master over 3-50 units up, 80% of its width across
        su = (X - ax_) * ux + (Y - ay_) * uy
        sv = (X - ax_) * vx + (Y - ay_) * vy
        dh, dw = decal.shape[:2]
        du = (0.5 - sv / (2 * 15.0)) * (dw * 0.8) + dw * 0.1
        dv = 1200.0 - (su - 3.0) / 47.0 * 840.0
        inside = (su > 3.0) & (su < 50.0) & (np.abs(sv) < 15.0)
        ink = gem.lum(gem.bilinear(decal, np.clip(du, 0, dw - 1), np.clip(dv, 0, dh - 1))) * inside
        fade = smooth(13.0, 18.0, su) * (1 - smooth(44.0, 50.0, su))
        ink = ink * fade
        chev = ink * ((dv > 470) & (dv < 950) & (np.abs(du - dw / 2) < dw * 0.14))
        print_col = 0.45 * shot + 0.55
        film[..., :3] = film[..., :3] * (1 - (0.75 * ink)[..., None]) + print_col[None, None, :] * (0.75 * ink)[..., None]
        film[..., 3] = np.clip(film[..., 3] + 0.40 * ink, 0, 0.92)
        lit = lab.endswith("lit")
        if lit:
            # lit: the chevrons turn the shot's neon, white-hot at their cores, with a halo in the plastic
            glow = np.clip(gem.blur(chev, 1.4 * cv.k) * 1.8, 0, 1)
            film[..., :3] = film[..., :3] * (1 - glow[..., None]) + neon[None, None, :] * glow[..., None]
            core = np.clip(chev * 1.3, 0, 1)
            hotc = neon * 0.55 + 0.45
            film[..., :3] = film[..., :3] * (1 - core[..., None]) + hotc[None, None, :] * core[..., None]
            film[..., 3] = np.clip(film[..., 3] + 0.55 * glow + 0.5 * chev, 0, 0.95)
        cv.put(film, clip=channel)
        # walls (deeper tint), their glossy rims, the edge stripes
        wall = 1.0 - 0.70 + 0.70 * shot
        wall_hex = "#%02X%02X%02X" % tuple(int(round(v * 255)) for v in wall)
        shot_hex = "#%02X%02X%02X" % tuple(int(round(v * 255)) for v in shot)
        for d in (-RAMP_HALF + 0.2, RAMP_HALF - 0.2):
            line = poly_path(offset(plastic, d), close=False)
            c.drawPath(line, paint_stroke(wall_hex, 1.6, 140))
            c.save(); c.translate(-0.25, -0.3); c.drawPath(line, paint_stroke("#FFFFFF", 0.7, 215)); c.restore()
        for d in (-11.5, 11.5):
            c.drawPath(poly_path(offset(plastic, d), close=False), paint_stroke(shot_hex, 1.3))
        # the name, across the channel just inside the mouth, where no wire crosses it
        f = art_font("RussoOne-Regular.ttf", 5.6)
        wtxt = f.measureText(label)
        nx_, ny_ = ax_ + ux * 9.0, ay_ + uy * 9.0
        for (dx, dy, col_, a_) in ((0.45, 0.45, P.INK, 220), (0.0, 0.0, "#FFF4D6", 240)):
            c.drawString(label, nx_ - wtxt / 2 + dx, ny_ + 2.0 + dy, f, paint_fill(col_, a_))
        # the mouth: a floor-chrome apron with hazard bars in the shot colour, and a chrome lip
        def at(u, v_):
            return (ax_ + ux * u + vx * v_, ay_ + uy * u + vy * v_)
        apron = poly_path([at(-11, -19), at(0, -16.5), at(0, 16.5), at(-11, 19)])
        ap = skia.Paint(AntiAlias=True)
        ap.setShader(skia.GradientShader.MakeLinear([at(-11, -19), at(0, 19)], [C("#6C768C"), C("#2E3448")]))
        c.drawPath(apron, ap)
        c.save()
        c.clipPath(apron, skia.ClipOp.kIntersect, True)
        for k in range(-4, 5):
            v_ = k * 4.6
            c.drawPath(poly_path([at(-10, v_ - 1.0), at(-1, v_ + 1.6), at(-1, v_ + 3.4), at(-10, v_ + 0.8)]),
                       paint_fill(shot_hex))
        c.restore()
        c.drawPath(apron, paint_stroke(P.INK, 0.6))
        c.drawLine(*at(0.4, -17.0), *at(0.4, 17.0), paint_stroke(P.INK, 2.8))
        c.drawLine(*at(0.4, -17.0), *at(0.4, 17.0), paint_stroke(P.CH_MID, 2.0))
        c.drawLine(*at(0.0, -16.6), *at(0.0, 16.6), paint_stroke(P.CH_HI, 0.6))
        # ---- the wire rail and its posts ----
        acc = 0.0
        for i in range(1, len(wire)):
            a, b = wire[i - 1], wire[i]
            acc += math.hypot(b[0] - a[0], b[1] - a[1])
            if acc >= 70.0 and wz[i] > 6:
                acc = 0.0
                for d in (-WIRE_SIDE, WIRE_SIDE):
                    px, py = offset([a, b], d)[1]
                    c.drawCircle(px, py, 1.6, paint_fill(P.INK))
                    c.drawCircle(px, py, 1.15, paint_fill(P.CH_MID))
                    c.drawCircle(px - 0.35, py - 0.35, 0.45, paint_fill(P.CH_HI))
        for d in (-WIRE_FLOOR, WIRE_FLOOR):
            tube(c, offset(wire, d), 2.3)
        for d in (-WIRE_SIDE, WIRE_SIDE):
            tube(c, offset(wire, d), 2.5)
        if branch is not None:
            bpts, _ = branch
            for d in (-WIRE_FLOOR, WIRE_FLOOR):
                tube(c, offset(bpts, d), 2.2)
            for d in (-WIRE_SIDE, WIRE_SIDE):
                tube(c, offset(bpts, d), 2.3)
            # the diverter flap at the split: across the Skyway, or turned 35 degrees to send the ball to the deck
            hx, hy = 519.0 - 13.0, 380.0
            turn = -35.0 if lab.startswith("to_deck") else 0.0
            c.save(); c.translate(hx, hy); c.rotate(turn)
            flap = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(0.0, -1.2, 22.0, 1.2), 0.8, 0.8)
            c.save(); c.translate(1.4, 1.9); c.drawRRect(flap, paint_fill(SHADOW, 140, blur_sigma=0.8)); c.restore()
            fp = skia.Paint(AntiAlias=True)
            fp.setShader(skia.GradientShader.MakeLinear([(0, -1.2), (0, 1.2)], [C("#FFD9A0"), C(P.ALTITUDE_GI[2]),
                                                                              C("#A0602A")]))
            c.drawRRect(flap, fp)
            c.drawRRect(flap, paint_stroke(P.INK, 0.45))
            c.restore()
            c.drawCircle(hx, hy, 1.9, paint_fill(P.INK))
            c.drawCircle(hx, hy, 1.4, paint_fill(P.CH_MID))
            c.drawCircle(hx - 0.4, hy - 0.4, 0.5, paint_fill(P.CH_HI))
        cells.append(cv.rgba())
    return cells


def ramps():
    run = L["runwayRail"]
    sky = L["skywayRail"]
    deck = L["deckRail"][1:]
    assert tuple(L["deckRail"][1]) == tuple(sky[1]), "the deck branch leaves the Skyway at its rail point 1"
    assert tuple(L["flightDeck"]["setDown"]) == tuple(deck[-1])
    cells = ramp_cells("Runway", run, P.ORCHID, "RUNWAY", (40.0, 276.0), (176, 412), ["normal", "lit"])
    sheet("ramp_runway", (176, 412), 2, ["normal", "lit"], cells, anchor=[40.0, 276.0])
    # the Skyway's cell reaches up to the deck set-down (layout flightDeck.setDown) and its side wires
    frames = ["normal", "lit", "to_deck", "to_deck_lit"]
    cells = ramp_cells("Skyway", sky, P.PINK, "SKYWAY", (495.0, 212.0), (176, 476), frames, deck=deck)
    sheet("ramp_skyway", (176, 476), 2, frames, cells, anchor=[495.0, 212.0])


# ---- the slingshot plastics ------------------------------------------------------------------------------------
def inset_triangle(tri, d):
    (ax, ay), (bx, by), (cx_, cy_) = tri
    la, lb, lc = (math.hypot(bx - cx_, by - cy_), math.hypot(ax - cx_, ay - cy_), math.hypot(ax - bx, ay - by))
    ix = (la * ax + lb * bx + lc * cx_) / (la + lb + lc)
    iy = (la * ay + lb * by + lc * cy_) / (la + lb + lc)
    s2 = (la + lb + lc) / 2
    rin = math.sqrt(s2 * (s2 - la) * (s2 - lb) * (s2 - lc)) / s2
    k = (rin - d) / rin
    return [(ix + (x - ix) * k, iy + (y - iy) * k) for x, y in tri], (ix, iy)


def plastic_cell(tri, anchor, mirror):
    """A slingshot plastic over the layout's triangle inset 7 units: the sling art master cut to it (mirrored
    for the right), a polished bevelled edge lit from the upper left, a gloss sheen, and its cast shadow. (No
    emblem: the phase 1 wings could be read as an aviator's wings badge.)"""
    cw, ch = 100, 128
    pts, _ = inset_triangle(tri, 7.0)
    cv = Canvas(cw, ch, anchor)
    c = cv.c
    path = poly_path(pts)
    c.save(); c.translate(3.5, 5.0); c.drawPath(path, paint_fill(SHADOW, 150, blur_sigma=1.6)); c.restore()
    art = gem.load("sling_art_v1.png")
    if mirror:
        art = art[:, ::-1]
    xs_ = [p_[0] for p_ in pts]
    ys_ = [p_[1] for p_ in pts]
    bx0, bx1, by0, by1 = min(xs_) - 2, max(xs_) + 2, min(ys_) - 2, max(ys_) + 2
    t = gem.resize(art, int(round((bx1 - bx0) * cv.k)), int(round((by1 - by0) * cv.k)))
    full = np.zeros((cv.h, cv.w, 3))
    ox, oy = int(round((bx0 - anchor[0]) * cv.k)), int(round((by0 - anchor[1]) * cv.k))
    full[oy:oy + t.shape[0], ox:ox + t.shape[1]] = t[:cv.h - oy, :cv.w - ox]
    cv.put(rgba(full, np.ones((cv.h, cv.w))), clip=path)
    # gloss sheen across the upper left
    sheen = skia.Paint(AntiAlias=True)
    sheen.setShader(skia.GradientShader.MakeLinear([(bx0, by0), (bx0 + 0.5 * (bx1 - bx0), by0 + 0.5 * (by1 - by0))],
                                                   [C("#FFFFFF", 70), C("#FFFFFF", 0)]))
    c.save(); c.clipPath(path, skia.ClipOp.kIntersect, True); c.drawPath(path, sheen); c.restore()
    # the polished edge: a bevel lit from the upper left
    edge = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=2.0,
                      StrokeJoin=skia.Paint.kRound_Join)
    edge.setShader(skia.GradientShader.MakeLinear([(bx0, by0), (bx1, by1)], [C("#FFE6F6"), C("#FF8AD0"),
                                                                             C("#7A2C78")]))
    c.save(); c.clipPath(path, skia.ClipOp.kIntersect, True); c.drawPath(path, edge); c.restore()
    c.drawPath(path, paint_stroke(P.INK, 0.6))
    return cv.rgba()


def plastics():
    left, right = L["slingshots"][0], L["slingshots"][1]
    xl = 120.0
    xr = round(2 * L["fieldCenterX"] - xl - 100, 1)
    sheet("plastic_sling_left", (100, 128), 1, ["plastic"], [plastic_cell(left, (xl, 656.0), False)],
          anchor=[xl, 656.0], note="over slingshots[0], inset 7")
    sheet("plastic_sling_right", (100, 128), 1, ["plastic"], [plastic_cell(right, (xr, 656.0), True)],
          anchor=[xr, 656.0], note="over slingshots[1], the left one's mirror")


# ---- the nameplates -----------------------------------------------------------------------------------------------
NAMEPLATES = [("HANGAR", P.ORANGE), ("MISSION", P.YELLOW), ("AFTERBURNER", P.AQUA), ("FLIGHT DECK", P.PINK)]


def nameplates():
    """Four plates from the blank plate master (stretched to 69 x 15.5 units by its middle, its rounded ends
    kept), the pink pinstripe turned to each name's shot colour, and our lettering: Russo One in cream with a
    hot offset shadow and an ink shadow (the 90s treatment of STYLE.md). Baked into the background's apron by
    make_floor.py."""
    src = gem.load("nameplate_v1.png")
    m = src.max(axis=2) > 0.1
    ys, xs = np.nonzero(m)
    plate = src[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    key = m[ys.min():ys.max() + 1, xs.min():xs.max() + 1].astype(np.float64)
    ph, pw = plate.shape[:2]
    cw, ch = 72, 18
    k = PPU * 2
    W, H = int(round(69 * k)), int(round(15.5 * k))
    cap = int(ph * 0.42)
    scale = H / ph
    capw = int(round(cap * scale))
    mid_src = plate[:, cap:pw - cap]
    parts = [gem.resize(plate[:, :cap], capw, H), gem.resize(mid_src, W - 2 * capw, H),
             gem.resize(plate[:, pw - cap:], capw, H)]
    kparts = [gem.resize(key[:, :cap, None], capw, H), gem.resize(key[:, cap:pw - cap, None], W - 2 * capw, H),
              gem.resize(key[:, pw - cap:, None], capw, H)]
    body = np.concatenate(parts, axis=1)
    alpha = np.concatenate(kparts, axis=1)[..., 0]
    alpha = np.clip((alpha - 0.15) / 0.7, 0, 1)
    mx, mn = body.max(axis=2), body.min(axis=2)
    sat = np.where(mx > 1e-6, (mx - mn) / np.maximum(mx, 1e-6), 0)
    # hue of each pixel, to find the pink pinstripe (hue about 330 degrees)
    r, g, b = body[..., 0], body[..., 1], body[..., 2]
    hue = (np.degrees(np.arctan2(math.sqrt(3) * (g - b), 2 * r - g - b)) + 360) % 360
    stripe = smooth(0.35, 0.5, sat) * (1 - smooth(18, 30, np.abs(hue - 330))) * smooth(0.45, 0.6, mx)
    cells = []
    for name, accent in NAMEPLATES:
        acc = gem.hexrgb(accent)
        rgb = body * (1 - stripe[..., None]) + (acc * mx[..., None]) * stripe[..., None]
        cv = Canvas(cw, ch, (0.0, 0.0))
        c = cv.c
        plate_rgba = rgba(rgb, alpha)
        full = np.zeros((cv.h, cv.w, 4))
        ox, oy = int(round(1.0 * cv.k)), int(round(0.8 * cv.k))
        sh = gem.shadow_layer(np.pad(alpha, ((oy, cv.h - oy - H), (ox, cv.w - ox - W))), 1.2 * cv.k, 1.6 * cv.k,
                              0.6 * cv.k, 0.65)
        full[oy:oy + H, ox:ox + W] = plate_rgba
        cv.put(gem.over(full, sh))
        size = 9.0
        f = art_font("RussoOne-Regular.ttf", size)
        wtxt = f.measureText(name)
        while wtxt > 56.0:
            size -= 0.25
            f = art_font("RussoOne-Regular.ttf", size)
            wtxt = f.measureText(name)
        x = 1.0 + 34.5 - wtxt / 2
        y = 0.8 + 7.75 + size * 0.36
        hot = P.VIOLET if accent == P.PINK else P.PINK
        c.drawString(name, x + 1.0, y + 1.0, f, paint_fill(P.INK, 230))
        c.drawString(name, x + 0.55, y + 0.55, f, paint_fill(hot))
        c.drawString(name, x, y, f, paint_fill(P.CREAM))
        cells.append(cv.rgba())
    sheet("decals_nameplates", (cw, ch), 1, [n for n, _ in NAMEPLATES], cells,
          note="printed plates, own colours; baked into the background's apron by make_floor.py")


BUILDERS = {"jet_caps": jet_caps, "drone": drone, "pylon": pylon, "propwash": propwash, "propwash_ring": propwash_ring,
            "flight_deck": flight_deck, "ramps": ramps, "plastics": plastics, "nameplates": nameplates}


def main():
    argv = sys.argv[1:]
    only = argv[argv.index("--only") + 1].split(",") if "--only" in argv else list(BUILDERS)
    path = os.path.join(OUT, "gemini_sheets.json")
    if os.path.isfile(path):
        SHEETS.update(json.load(open(path))["sheets"])
    for name in only:
        BUILDERS[name]()
        print("gemini compose: %s done" % name, flush=True)
    with open(path, "w") as f:
        json.dump({"pixelsPerUnit": PPU, "note": "made by tools/art/table_a/gemini/compose.py from the Gemini masters "
                   "(tools/art/table_a/PROVENANCE.md); cells left to right, top to bottom, in frame order",
                   "sheets": {k: SHEETS[k] for k in sorted(SHEETS)}}, f, indent=1, sort_keys=True)
        f.write("\n")


if __name__ == "__main__":
    main()
