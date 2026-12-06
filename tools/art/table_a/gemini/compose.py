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


def propwash():
    """The turntable from one master, made exactly three-fold symmetric (one blade's 120-degree sector,
    repeated, cross-faded where sectors meet between the blades), so a third of a turn is the whole loop.
    The disc turns clockwise; its chrome hub and rim do not (they look the same at any angle, and their
    highlights stay where the light is). The sharp sheet turns it 5 degrees a frame; the blur sheet 10 degrees a
    frame, each averaging 30 degrees of turn (in polar terms, so the blur is smooth). Graded under the floor's
    limits (check.py FLOOR)."""
    src = gem.load("prop_v1.png")
    scx, scy, sr = gem.find_disc(src, 0.06)
    cell = 84
    n = cell * PPU
    R = PROP_R * PPU
    ss = 2                                               # work at twice the cell's resolution
    N = n * ss
    lum = gem.lum(src)
    # the reference blade: the brightest angle in the blade band, near the top
    yy, xx = np.mgrid[0:src.shape[0], 0:src.shape[1]].astype(np.float64)
    rr = np.hypot(xx + 0.5 - scx, yy + 0.5 - scy)
    th = np.degrees(np.arctan2(yy + 0.5 - scy, xx + 0.5 - scx))
    band = (rr > 0.45 * sr) & (rr < 0.8 * sr) & (th > -150) & (th < -30)
    w = lum * band
    tb = math.degrees(math.atan2((w * np.sin(np.radians(th))).sum(), (w * np.cos(np.radians(th))).sum()))
    ref = math.radians(tb)
    fade = math.radians(9.0)

    def fold(t, centre):
        rel = gem.angle_wrap(t - centre)
        return t - np.round(rel / (2 * math.pi / 3)) * (2 * math.pi / 3)

    reach = sr * (cell / 2.0) / PROP_R                   # the master's radius at the cell's edge
    # one blade's sector, repeated; where those copies meet (between the blades) the sector centred between
    # the blades takes over, which is whole there. Both maps repeat every 120 degrees: the disc is exactly
    # three-fold symmetric, so frame 24 (120 degrees) is frame 0 again.
    near = gem.polar_sample(src, scx, scy, reach, N, lambda r, t: fold(t, ref))
    between = gem.polar_sample(src, scx, scy, reach, N, lambda r, t: fold(t, ref + math.pi / 3))
    raw = gem.polar_sample(src, scx, scy, reach, N, lambda r, t: t)
    _, T = radial(N)
    rel = gem.angle_wrap(T - ref)
    dseam = np.abs(np.abs(gem.angle_wrap(rel * 3)) - math.pi) / 3      # angular distance to the nearest seam
    w = smooth(0.0, fade, dseam)[..., None]
    disc = near * w + between * (1 - w)
    Rr, _ = radial(N)
    rr_units = Rr / (ss * PPU)
    hub_r, rim_r = 0.115 * PROP_R, 0.94 * PROP_R      # the master's chrome hub and rim (blade tips end at 0.92)
    static = smooth(hub_r - 0.4, hub_r + 0.2, rr_units) * (1 - smooth(rim_r - 0.1, rim_r + 0.3, rr_units))
    still = raw                                          # hub and rim as the master has them (static)
    # grade: the floor's paint (the disc) stays dark; the hub and rim highlights are rolled off
    disc = gem.grade_luminance(disc, gain=1.0, knee=0.12, ceiling=0.36)
    still = gem.grade_luminance(still, gain=1.0, knee=0.16, ceiling=0.40)
    alpha = gem.mask_disc(N, N, N / 2.0, N / 2.0, R * ss - 0.5 * ss, soft=0.75 * ss)
    half = lambda f: gem.resize_premul(f, n, n)  # noqa: E731

    def finish(turning):
        rgb = turning * static[..., None] + still * (1 - static[..., None])
        return half(rgba(rgb, alpha))

    sharp = [finish(gem.rotate(rgba(disc, np.ones((N, N))), 5.0 * k)[..., :3]) for k in range(24)]
    # motion blur: the disc in polar terms (0.1 degree columns), averaged over 30 degrees of turn (a circular
    # moving average), then turned to each 10-degree step
    cols = 3600
    rows = N // 2 + 2
    rad_ = (np.arange(rows) + 0.5)
    ang = (np.arange(cols) + 0.5) * (2 * math.pi / cols)
    px = N / 2.0 + rad_[:, None] * np.cos(ang)[None, :] - 0.5
    py = N / 2.0 + rad_[:, None] * np.sin(ang)[None, :] - 0.5
    pol = gem.bilinear(disc, px, py)
    span = 301                                           # +-15 degrees
    cs = np.cumsum(np.concatenate([pol[:, -(span // 2):], pol, pol[:, :span // 2]], axis=1), axis=1)
    cs = np.concatenate([np.zeros((rows, 1, 3)), cs], axis=1)
    pol_blur = (cs[:, span:] - cs[:, :-span]) / span
    yy, xx = np.mgrid[0:N, 0:N].astype(np.float64)
    dx, dy = xx + 0.5 - N / 2.0, yy + 0.5 - N / 2.0
    rr_ = np.hypot(dx, dy)
    tt = np.arctan2(dy, dx) % (2 * math.pi)
    blurred = []
    for j in range(12):
        src_t = (tt - math.radians(10.0 * j)) % (2 * math.pi)
        cx_ = src_t / (2 * math.pi) * cols - 0.5
        cy_ = rr_ - 0.5
        # wrap the angle: sample with an extended polar image
        ext = np.concatenate([pol_blur, pol_blur[:, :2]], axis=1)
        turning = gem.bilinear(ext, np.where(cx_ < 0, cx_ + cols, cx_), np.clip(cy_, 0, rows - 1))
        blurred.append(finish(turning))
    sheet("propwash", (cell, cell), 6, ["rot%03d" % (k * 5) for k in range(24)], sharp)
    sheet("propwash_blur", (cell, cell), 6, ["blur%03d" % (k * 10) for k in range(12)], blurred)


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


BUILDERS = {"jet_caps": jet_caps, "drone": drone, "pylon": pylon, "propwash": propwash, "flight_deck": flight_deck,
            "ramps": ramps, "plastics": plastics, "nameplates": nameplates}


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
