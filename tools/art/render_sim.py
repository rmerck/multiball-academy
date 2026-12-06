# The ball as the game's renderer draws it, for the visibility test (visibility_full.py): its contact shadow,
# the dark pool round it under the light show, and the sprite, from the shipped sprites and layout.json. The
# table under it is Table A's (tools/art/table_a/composite.py); revision 3's table and its furniture are gone.
import math
import os

import numpy as np
from PIL import Image

import palette as P
from common import ROOT, hexrgb, layout

L = layout()
# The light show (src/core/LightShow.*, src/platform/TableEffects.*): set True to draw the dark pool under each
# ball, as the game does with it.
FX = False
A = os.path.join(ROOT, "assets")
LAMP_NAMES = [n for n, _ in P.LAMPS]
LAMPS = {LAMP_NAMES[l["id"]]: (tuple(l["c"]), l["kind"]) for l in L["lamps"] if l["kind"] != "planned"}
PLANNED = {n: (col, shape, pos) for n, col, shape, pos in P.PLANNED_LAMPS}
DRONE_AT = ((L["drone"]["leftX"] + L["drone"]["rightX"]) / 2, L["drone"]["y"])   # where review frames show it
_cache = {}


def load(rel):
    if rel not in _cache:
        _cache[rel] = Image.open(os.path.join(A, rel)).convert("RGBA")
    return _cache[rel]


class Sim:
    def __init__(self, k, background):
        self.k = float(k)
        self.im = background.convert("RGB").resize((int(round(768 * k)), int(round(960 * k))), Image.LANCZOS)

    # ---- drawing in units -----------------------------------------------------
    def over(self, sp, cx, cy, w, h=None, angle=0.0, alpha=1.0):
        """Draw sprite centred at (cx, cy), w x h units, rotated clockwise by angle degrees."""
        h = h if h is not None else w * sp.height / sp.width
        s = sp.resize((max(1, int(round(w * self.k))), max(1, int(round(h * self.k)))), Image.LANCZOS)
        if angle:
            s = s.rotate(-angle, resample=Image.BICUBIC, expand=True)
        if alpha != 1.0:
            a = np.asarray(s).astype(np.float32); a[..., 3] *= alpha; s = Image.fromarray(a.astype(np.uint8), "RGBA")
        self.im.paste(s, (int(round(cx * self.k - s.width / 2)), int(round(cy * self.k - s.height / 2))), s)

    def ball(self, x, y, scale=1.0):
        k = self.k
        r = L["ballRadius"] * scale
        # Contact shadow (the renderer draws glow.png with a darkening blend; this is the same shape).
        n = int(round(r * 4.2 * k))
        yy, xx = np.mgrid[0:n, 0:n].astype(np.float32)
        d = np.hypot(xx - n / 2, yy - n / 2) / (r * 1.5 * k)
        a = np.clip(1 - d, 0, 1) ** 1.2 * P.BALL_SHADOW_ALPHA
        sh = np.zeros((n, n, 4), np.uint8); sh[..., :3] = hexrgb("#05030F"); sh[..., 3] = (np.clip(a * 1.25, 0, P.BALL_SHADOW_ALPHA) * 255).astype(np.uint8)
        if FX:
            # The dark pool round the ball (TableEffects::drawBallPools): pool.png, blended at its alpha.
            pr = r * P.BALL_POOL_RADII
            g = np.asarray(load("sprites/pool.png").resize((int(round(pr * 2 * k)),) * 2, Image.LANCZOS)).astype(np.float32)
            g[..., 3] *= P.BALL_POOL_ALPHA
            ps = Image.fromarray(np.clip(g, 0, 255).astype(np.uint8), "RGBA")
            self.im.paste(ps, (int(round(x * k - ps.width / 2)), int(round(y * k - ps.height / 2))), ps)
        lift = (scale - 1.0) * 40.0
        ox, oy = P.BALL_SHADOW_OFFSET
        s = Image.fromarray(sh, "RGBA")
        self.im.paste(s, (int(round((x + ox + lift) * k - n / 2)), int(round((y + oy + lift) * k - n / 2))), s)
        self.over(load("sprites/ball.png"), x, y, P.BALL_SPRITE_UNITS * scale)


def rail_point(rail, t):
    """Point a fraction t along a ramp rail polyline (how the game moves a ball on its ride)."""
    seg = [math.hypot(rail[i + 1][0] - rail[i][0], rail[i + 1][1] - rail[i][1]) for i in range(len(rail) - 1)]
    d = t * sum(seg)
    for i, s in enumerate(seg):
        if d <= s:
            f = d / s
            return rail[i][0] + (rail[i + 1][0] - rail[i][0]) * f, rail[i][1] + (rail[i + 1][1] - rail[i][1]) * f
        d -= s
    return tuple(rail[-1])
