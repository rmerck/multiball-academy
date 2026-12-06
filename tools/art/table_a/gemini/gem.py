# Helpers for building Table A art from the Gemini masters (tools/art/table_a/gemini/masters).
#
# The masters are the image generator's PNGs exactly as it wrote them (RGB on a flat background; hashes in
# tools/art/table_a/SHA256SUMS, prompts in tools/art/table_a/PROVENANCE.md). Nothing here asks the generator
# for exact geometry: the scripts cut each master to an exact shape from layout_a.json (a disc, a hexagon, a
# triangle, a rail), grade its brightness to the table's limits (palette.py LUM_*) and add what must sit at an
# exact place (cups, lights, letters) themselves. Plain numpy and Pillow (the pinned art venv), fixed
# parameters only: two runs give the same bytes.
import math
import os

import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
MASTERS = os.path.join(HERE, "masters")


def load(name):
    """A master as float RGB in 0..1 (sRGB-encoded), shape (h, w, 3)."""
    return np.asarray(Image.open(os.path.join(MASTERS, name)).convert("RGB")).astype(np.float64) / 255.0


def to_lin(c):
    c = np.clip(c, 0.0, 1.0)
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def to_srgb(c):
    c = np.clip(c, 0.0, 1.0)
    return np.where(c <= 0.0031308, c * 12.92, 1.055 * np.power(c, 1 / 2.4) - 0.055)


def lum(c):
    """Relative luminance (linear) of sRGB-encoded float RGB."""
    li = to_lin(c)
    return 0.2126 * li[..., 0] + 0.7152 * li[..., 1] + 0.0722 * li[..., 2]


def hexrgb(h):
    h = h.lstrip("#")
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], np.float64) / 255.0


def resize(arr, w, h):
    """Resample float RGB/RGBA (0..1) to w x h with Lanczos, per channel in 16-bit precision."""
    arr = np.clip(arr, 0.0, 1.0)
    out = []
    for i in range(arr.shape[2]):
        im = Image.fromarray(np.round(arr[..., i] * 65535.0).astype(np.uint16).astype(np.int32), "I")
        im = im.resize((int(w), int(h)), Image.LANCZOS)
        out.append(np.asarray(im, np.float64) / 65535.0)
    return np.clip(np.stack(out, axis=2), 0.0, 1.0)


def resize_premul(rgba, w, h):
    """Resample straight-alpha float RGBA through premultiplied alpha (no dark or coloured fringes)."""
    pre = np.concatenate([rgba[..., :3] * rgba[..., 3:4], rgba[..., 3:4]], axis=2)
    pre = resize(pre, w, h)
    a = pre[..., 3:4]
    rgb = np.where(a > 1e-6, pre[..., :3] / np.maximum(a, 1e-6), 0.0)
    return np.concatenate([np.clip(rgb, 0, 1), a], axis=2)


def mask_poly(w, h, pts, ss=8):
    """Anti-aliased coverage (0..1) of a polygon given in pixel coordinates, w x h."""
    im = Image.new("L", (w * ss, h * ss), 0)
    ImageDraw.Draw(im).polygon([(x * ss, y * ss) for x, y in pts], fill=255)
    return np.asarray(im.resize((w, h), Image.BOX), np.float64) / 255.0


def mask_disc(w, h, cx, cy, r, soft=0.75):
    """Coverage of a disc (pixel units): a linear ramp `soft` pixels wide across the edge."""
    ys, xs = np.mgrid[0:h, 0:w].astype(np.float64)
    d = np.hypot(xs + 0.5 - cx, ys + 0.5 - cy)
    return np.clip((r - d) / (2 * soft) + 0.5, 0.0, 1.0)


def blur(a, sigma):
    """Gaussian blur of a float array (h, w) or (h, w, c): separable, edges held, numpy only."""
    if sigma <= 0:
        return a
    if a.ndim == 2:
        return blur(a[..., None], sigma)[..., 0]
    rad = max(1, int(math.ceil(sigma * 3.0)))
    x = np.arange(-rad, rad + 1, dtype=np.float64)
    k = np.exp(-0.5 * (x / sigma) ** 2)
    k /= k.sum()
    out = a.astype(np.float64)
    for axis in (0, 1):
        pad = [(0, 0)] * out.ndim
        pad[axis] = (rad, rad)
        p = np.pad(out, pad, mode="edge")
        acc = np.zeros_like(out)
        n = out.shape[axis]
        for i, kv in enumerate(k):
            sl = [slice(None)] * out.ndim
            sl[axis] = slice(i, i + n)
            acc += kv * p[tuple(sl)]
        out = acc
    return out


def shift(a, dx, dy):
    """Shift a (h, w[, c]) array by whole pixels, filling with zeros."""
    out = np.zeros_like(a)
    h, w = a.shape[:2]
    xs0, xd0 = (0, dx) if dx >= 0 else (-dx, 0)
    ys0, yd0 = (0, dy) if dy >= 0 else (-dy, 0)
    cw, chh = w - abs(dx), h - abs(dy)
    if cw > 0 and chh > 0:
        out[yd0:yd0 + chh, xd0:xd0 + cw] = a[ys0:ys0 + chh, xs0:xs0 + cw]
    return out


def over(top, bottom):
    """Straight-alpha float RGBA `top` over `bottom` (both h x w x 4)."""
    ta, ba = top[..., 3:4], bottom[..., 3:4]
    oa = ta + ba * (1 - ta)
    rgb = np.where(oa > 1e-6, (top[..., :3] * ta + bottom[..., :3] * ba * (1 - ta)) / np.maximum(oa, 1e-6), 0.0)
    return np.concatenate([rgb, oa], axis=2)


def shadow_layer(alpha, dx, dy, sigma, strength, colour="#04030E"):
    """A soft cast shadow (RGBA) of a coverage mask, offset down-right as the table's light gives it."""
    a = blur(shift(alpha, int(round(dx)), int(round(dy))), sigma) * strength
    rgba = np.zeros(alpha.shape + (4,))
    rgba[..., :3] = hexrgb(colour)
    rgba[..., 3] = np.clip(a, 0, 1)
    return rgba


def grade_luminance(rgb, gain=1.0, knee=0.2, ceiling=0.4, sat=1.0):
    """Scale an image's linear light by `gain`, then roll highlights off softly above `knee` so none exceeds
    `ceiling` (relative luminance). Hue is kept; `sat` scales the chroma. sRGB-encoded float in and out."""
    li = to_lin(rgb) * gain
    y = 0.2126 * li[..., 0] + 0.7152 * li[..., 1] + 0.0722 * li[..., 2]
    span = ceiling - knee
    yc = np.where(y > knee, knee + span * (1.0 - np.exp(-(y - knee) / max(span, 1e-6))), y)
    li = li * (yc / np.maximum(y, 1e-9))[..., None]
    if sat != 1.0:
        g = (0.2126 * li[..., 0] + 0.7152 * li[..., 1] + 0.0722 * li[..., 2])[..., None]
        li = g + (li - g) * sat
    return to_srgb(np.clip(li, 0.0, 1.0))


def find_disc(rgb, threshold=0.16):
    """Centre and radius (pixels) of the round object on a black ground: bounding box of the bright pixels."""
    m = rgb.max(axis=2) > threshold
    ys, xs = np.nonzero(m)
    return (xs.min() + xs.max() + 1) / 2.0, (ys.min() + ys.max() + 1) / 2.0, (xs.max() - xs.min() + 1 + ys.max() - ys.min() + 1) / 4.0


def chroma_key_green(rgb):
    """Coverage of a subject on a flat chroma-green ground (1 = subject), with the green spill removed."""
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    excess = g - np.maximum(r, b)                 # how green-screen a pixel is
    a = np.clip(1.0 - (excess - 0.18) / 0.32, 0.0, 1.0)
    despill = rgb.copy()
    lim = np.maximum(r, b)
    despill[..., 1] = np.where(g > lim, lim + (g - lim) * 0.15, g)
    return a, despill


def rotate(rgba, degrees, cx=None, cy=None):
    """Rotate float RGBA about (cx, cy) by `degrees` clockwise on screen (bilinear, premultiplied)."""
    h, w = rgba.shape[:2]
    cx = w / 2.0 if cx is None else cx
    cy = h / 2.0 if cy is None else cy
    pre = np.concatenate([rgba[..., :3] * rgba[..., 3:4], rgba[..., 3:4]], axis=2)
    a = math.radians(degrees)
    ys, xs = np.mgrid[0:h, 0:w].astype(np.float64)
    dx, dy = xs + 0.5 - cx, ys + 0.5 - cy
    # the output at angle t shows the source at t - a (clockwise on screen, y down)
    sx = cx + dx * math.cos(a) + dy * math.sin(a) - 0.5
    sy = cy - dx * math.sin(a) + dy * math.cos(a) - 0.5
    res = bilinear(pre, sx, sy)
    inside = (sx >= -0.5) & (sx <= w - 0.5) & (sy >= -0.5) & (sy <= h - 0.5)
    res = res * inside[..., None]
    al = res[..., 3:4]
    rgb = np.where(al > 1e-6, res[..., :3] / np.maximum(al, 1e-6), 0.0)
    return np.concatenate([np.clip(rgb, 0, 1), np.clip(al, 0, 1)], axis=2)


def to_u8(rgba):
    out = np.round(np.clip(rgba, 0.0, 1.0) * 255.0).astype(np.uint8)
    if out.shape[2] == 4:
        out[out[..., 3] == 0] = 0                  # no colour under clear pixels: stable bytes
    return out


def polar_sample(rgb, cx, cy, radius_px, out_size, angle_map):
    """Resample a disc image in polar terms: output pixel at (r, theta) takes the source at (r, angle_map(r,
    theta)) (radians, screen angles, y down). Bilinear. Returns (out_size, out_size, c)."""
    n = out_size
    ys, xs = np.mgrid[0:n, 0:n].astype(np.float64)
    ox = xs + 0.5 - n / 2.0
    oy = ys + 0.5 - n / 2.0
    r = np.hypot(ox, oy) * (radius_px / (n / 2.0))
    th = np.arctan2(oy, ox)
    th2 = angle_map(r, th)
    sx = cx + r * np.cos(th2) - 0.5
    sy = cy + r * np.sin(th2) - 0.5
    return bilinear(rgb, sx, sy)


def bilinear(img, sx, sy):
    h, w = img.shape[:2]
    x0 = np.floor(sx).astype(np.int64)
    y0 = np.floor(sy).astype(np.int64)
    fx = (sx - x0)[..., None]
    fy = (sy - y0)[..., None]
    x0c, x1c = np.clip(x0, 0, w - 1), np.clip(x0 + 1, 0, w - 1)
    y0c, y1c = np.clip(y0, 0, h - 1), np.clip(y0 + 1, 0, h - 1)
    a = img[y0c, x0c] * (1 - fx) + img[y0c, x1c] * fx
    b = img[y1c, x0c] * (1 - fx) + img[y1c, x1c] * fx
    return a * (1 - fy) + b * fy


def tile(tex, w, h, ox=0, oy=0):
    """Repeat a texture to w x h, starting at offset (ox, oy) pixels into it."""
    th, tw = tex.shape[:2]
    ys = (np.arange(h) + oy) % th
    xs = (np.arange(w) + ox) % tw
    return tex[ys][:, xs]


def make_seamless(tex, band=0.25):
    """A tileable version of a stochastic texture: the texture rolled by half its size (whose own edges then
    meet seamlessly) shows at the edges, the texture itself in the middle, cross-faded over `band`."""
    h, w = tex.shape[:2]
    rolled = np.roll(np.roll(tex, h // 2, axis=0), w // 2, axis=1)

    def edge_weight(n):
        d = np.minimum(np.arange(n) + 0.5, n - np.arange(n) - 0.5) / n      # 0 at the edges, 0.5 in the middle
        return np.clip(1.0 - d / band, 0.0, 1.0)
    m = np.maximum(edge_weight(h)[:, None], edge_weight(w)[None, :])[..., None]
    return tex * (1 - m) + rolled * m


def angle_wrap(a):
    return (a + math.pi) % (2 * math.pi) - math.pi
