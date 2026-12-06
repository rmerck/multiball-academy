# Table A toys: pre-rendered sprite sheets (Blender, Cycles CPU, headless).
#
# Build 4: the drone, the Prop Wash turntable, the Flight Deck, the Runway and Skyway ramps and the jet bumper
# caps are no longer modelled here; they are built from Gemini masters by tools/art/table_a/gemini/compose.py.
# This script makes the pylon, the bay doors, the G-FORCE housing, the flasher domes and the Prop Wash's ground ring.
#
# Build every toy, save its .blend, render its frames and pack the sheet:
#   Blender --background --factory-startup --python tools/art/table_a/blender/toys.py -- [--toy NAME] [--samples N]
# Re-render from a committed .blend (the .blend alone holds every state as a keyframe):
#   Blender --background --factory-startup tools/art/table_a/blender/<toy>.blend \
#           --python tools/art/table_a/blender/toys.py -- --from-blend --toy <toy>
#
# Output: tools/art/table_a/out/<toy>.png (straight alpha, IHDR/IDAT/IEND only) and out/sheets.json.
# Scale: 4 pixels per playfield unit, as assets/sprites. View: straight down (orthographic), light from the
# upper left, contact shadows from a shadow catcher. Everything here is modelled by this script; the only
# outside inputs are the OFL fonts in tools/art/sources/fonts.
import json
import math
import os
import struct
import sys
import zlib

import bpy
from mathutils import Vector

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
TA = os.path.normpath(os.path.join(HERE, ".."))
ROOT = os.path.normpath(os.path.join(TA, "..", "..", ".."))
FONTS = os.path.join(ROOT, "tools", "art", "sources", "fonts")
OUT = os.path.join(TA, "out")
PPU = 4  # pixels per playfield unit

# ---- palette (tools/art/palette.py names; Table A additions in STYLE.md) ----------------------------
HEX = {
    "INK": "#0A0920", "NIGHT": "#12123A", "DECK_A": "#141A44", "DECK_B": "#1A2152", "DECK_HI": "#2C3A7C",
    "VIOLET": "#6A35C9", "ORCHID": "#B98CFF", "TEAL": "#00A7A5", "AQUA": "#63E6D8", "PINK": "#FF2E88",
    "ORANGE": "#FF6B1A", "YELLOW": "#FFD23C", "GREEN": "#2ED16B", "BLUE": "#2F8CFF", "CREAM": "#FFF4D6",
    "WHITE": "#FFFFFF", "CH_MID": "#9FB4CC",
    # Table A: the Altitude GI ladder and the academy trainer livery
    "DAY": "#6FB4FF", "CLEAR": "#F2F4FF", "DUSK": "#FFB050", "SUNSET": "#FF8A5C", "NIGHTV": "#9A6BFF",
    "CORAL": "#FF5A4E", "SLATE": "#2A3048",
    # floor paint for flush pieces under ball paths: deck-dark so the ball keeps 3:1 (palette LUM_DECK_MAX)
    "F_DECK": "#161B3C", "F_PAINT_W": "#3E4670", "F_PAINT_Y": "#5A4A1E", "F_BLADE": "#191F46",
    "F_BAND": "#6A5418", "F_TIP": "#B04428", "F_RING1": "#123E46", "F_RING2": "#1E365E", "F_RING3": "#302458",
    "F_STENCIL": "#262C52", "F_EDGE": "#38427C", "F_RINGBG": "#10163A",
}


def lin(hexstr, a=1.0):
    h = hexstr.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4)]
    c = [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
    return (c[0], c[1], c[2], a)


# ---- the sheets: frames, cell size (units), columns, and where the cell sits ------------------------
# "anchor": "centre" = the cell is centred on the toy's position; [x, y] = the cell's top-left corner in
# playfield units (pieces drawn in table coordinates, such as the ramps).
GI_LEVELS = ["DAY", "CLEAR", "DUSK", "SUNSET", "NIGHTV"]   # FL100..FL500 (palette.py ALTITUDE_GI)
SHEETS = {
    "propwash_ring": {"cell": (100, 100), "cols": 1, "anchor": "centre", "frames": ["ring"]},
    "pylon": {"cell": (64, 64), "cols": 4, "anchor": "centre", "frames": ["down", "rise1", "rise2", "up"]},
    "bay_door": {"cell": (40, 32), "cols": 3, "anchor": "centre", "frames": ["closed", "dropping", "open"]},
    "gforce": {"cell": (88, 88), "cols": 1, "anchor": [128.0, 224.0], "frames": ["housing"]},
    "flasher_domes": {"cell": (28, 28), "cols": 10, "anchor": "centre",
                      "frames": ["%s_%s" % (n, s) for s in ("off", "on") for n in
                                 ("hangar", "mission", "afterburner", "runway", "skyway", "nest",
                                  "sling_left", "sling_right", "deck", "left_arch")]},
}
DOME_COLOURS = ["ORANGE", "YELLOW", "GREEN", "ORCHID", "PINK", "CREAM", "AQUA", "AQUA", "AQUA", "ORCHID"]


# ---- PNG: decode Blender's 8-bit RGBA, write IHDR/IDAT/IEND only -----------------------------------
def tga_read(path):
    """Blender's uncompressed 32-bit Targa (straight alpha) as an RGBA array, top row first."""
    data = open(path, "rb").read()
    idlen, cmap, itype = data[0], data[1], data[2]
    assert cmap == 0 and itype == 2, (path, cmap, itype)
    w, h = struct.unpack("<HH", data[12:16])
    bpp, desc = data[16], data[17]
    assert bpp == 32, (path, bpp)
    px = np.frombuffer(data, dtype=np.uint8, count=w * h * 4, offset=18 + idlen).reshape(h, w, 4)
    px = px[:, :, [2, 1, 0, 3]]
    if not desc & 0x20:
        px = px[::-1]
    return np.ascontiguousarray(px)


def png_write(path, rgba):
    h, w, _ = rgba.shape
    raw = b"".join(b"\x00" + rgba[y].tobytes() for y in range(h))

    def chunk(t, b):
        return struct.pack(">I", len(b)) + t + b + struct.pack(">I", zlib.crc32(t + b) & 0xFFFFFFFF)

    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0))
                + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))


# ---- scene helpers ---------------------------------------------------------------------------------
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.edit.keyframe_new_interpolation_type = "CONSTANT"
    bpy.context.preferences.filepaths.save_version = 0   # no .blend1 backups


def setup_scene(name, samples, cell, centre, shadow=True):
    sc = bpy.context.scene
    sc.name = name
    r = sc.render
    r.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = samples
    sc.cycles.seed = 7
    sc.cycles.use_animated_seed = False
    sc.cycles.use_adaptive_sampling = False
    sc.cycles.use_denoising = False
    sc.cycles.film_transparent_glass = True
    sc.cycles.max_bounces = 8
    sc.cycles.transmission_bounces = 8
    sc.cycles.pixel_filter_type = "BLACKMAN_HARRIS"
    r.film_transparent = True
    r.threads_mode = "FIXED"
    r.threads = 8
    r.resolution_x, r.resolution_y = int(cell[0] * PPU), int(cell[1] * PPU)
    r.resolution_percentage = 100
    r.image_settings.file_format = "TARGA_RAW"
    r.image_settings.color_mode = "RGBA"
    r.use_stamp = False
    sc.view_settings.view_transform = "Standard"
    sc.view_settings.look = "None"
    sc.display_settings.display_device = "sRGB"
    # world: a faint night-blue ambient so shade sides are never black
    w = bpy.data.worlds.new("World")
    sc.world = w
    w.use_nodes = True
    nt = w.node_tree
    bg = nt.nodes.get("Background")
    bg.inputs[1].default_value = 0.7
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    cr = ramp.color_ramp
    cr.elements[0].position, cr.elements[0].color = 0.0, lin("#0A0920")
    cr.elements[1].position, cr.elements[1].color = 1.0, lin("#9FB4CC")
    mid = cr.elements.new(0.55)
    mid.color = lin("#2C3A7C")
    nt.links.new(tc.outputs["Generated"], sep.inputs[0])
    nt.links.new(sep.outputs["Z"], ramp.inputs[0])
    nt.links.new(ramp.outputs["Color"], bg.inputs[0])
    # camera straight down, orthographic, framing the cell
    cam = bpy.data.objects.new("Camera", bpy.data.cameras.new("Camera"))
    sc.collection.objects.link(cam)
    cam.data.type = "ORTHO"
    cam.data.ortho_scale = float(max(cell))
    cam.data.clip_start, cam.data.clip_end = 1.0, 1000.0
    cam.location = (centre[0], centre[1], 400.0)
    sc.camera = cam
    # key: a sun from the upper left; fill: a weak sun from the lower right
    sun = bpy.data.objects.new("Key", bpy.data.lights.new("Key", "SUN"))
    sc.collection.objects.link(sun)
    sun.data.energy = 3.6
    sun.data.angle = math.radians(6)
    sun.rotation_euler = Vector((-1.0, 1.0, 1.7)).normalized().to_track_quat("Z", "Y").to_euler()
    fill = bpy.data.objects.new("Fill", bpy.data.lights.new("Fill", "SUN"))
    sc.collection.objects.link(fill)
    fill.data.energy = 0.7
    fill.data.angle = math.radians(30)
    fill.rotation_euler = Vector((1.0, -0.6, 1.2)).normalized().to_track_quat("Z", "Y").to_euler()
    # softbox: a bright card up and to the left, seen only in reflections (chrome needs something to show)
    bpy.ops.mesh.primitive_plane_add(size=1.0, location=(centre[0] - 300, centre[1] + 300, 420))
    box_ = bpy.context.active_object
    box_.name = "Softbox"
    box_.scale = (320.0, 120.0, 1.0)
    box_.rotation_euler = Vector((-1.0, 1.0, 1.4)).normalized().to_track_quat("Z", "Y").to_euler()
    sm = bpy.data.materials.new("Softbox")
    sm.use_nodes = True
    nt = sm.node_tree
    for n in list(nt.nodes):
        if n.type != "OUTPUT_MATERIAL":
            nt.nodes.remove(n)
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs[0].default_value = lin("#FFF4E6")
    em.inputs[1].default_value = 6.0
    nt.links.new(em.outputs[0], nt.nodes.get("Material Output").inputs[0])
    box_.data.materials.append(sm)
    box_.visible_camera = False
    box_.visible_shadow = False
    if shadow:
        bpy.ops.mesh.primitive_plane_add(size=2000, location=(centre[0], centre[1], 0.0))
        p = bpy.context.active_object
        p.name = "ShadowCatcher"
        p.is_shadow_catcher = True
    return sc


def mat(name, colour, metallic=0.0, rough=0.35, coat=0.0, trans=0.0, ior=1.45, emit=None, strength=0.0,
        alpha=1.0, spec=0.5):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = lin(colour) if isinstance(colour, str) else colour
    b.inputs["Metallic"].default_value = metallic
    b.inputs["Roughness"].default_value = rough
    b.inputs["IOR"].default_value = ior
    b.inputs["Coat Weight"].default_value = coat
    b.inputs["Coat Roughness"].default_value = 0.05
    b.inputs["Transmission Weight"].default_value = trans
    b.inputs["Alpha"].default_value = alpha
    b.inputs["Specular IOR Level"].default_value = spec
    b.inputs["Emission Color"].default_value = lin(emit) if emit else (0, 0, 0, 1)
    b.inputs["Emission Strength"].default_value = strength
    return m


def chrome(floor=False):
    """Polished chrome; floor=True: the duller trim of flush pieces (highlights held under LUM_STATIC_MAX)."""
    if floor:
        return mat("FloorChrome", "#5A6478", metallic=1.0, rough=0.34)
    return mat("Chrome", "#E8F0FA", metallic=1.0, rough=0.12)


def plastic(c, rough=0.18, coat=0.6):
    return mat("Plastic_" + c, HEX[c], rough=rough, coat=coat)


def clear_plastic(c, tint=0.35, alpha=0.30):
    """Clear tinted plastic as a thin alpha-blended sheet with a hard clearcoat (top-down glass refraction
    reads as smoked glass at sprite size)."""
    col = lin(HEX[c])
    col = tuple(1.0 - tint + tint * x for x in col[:3]) + (1.0,)
    return mat("Clear_" + c, col, rough=0.05, coat=1.0, alpha=alpha)


def assign(obj, m):
    obj.data.materials.clear()
    obj.data.materials.append(m)
    return obj


def smooth(obj, bevel=0.0, segs=3):
    if bevel > 0:
        md = obj.modifiers.new("Bevel", "BEVEL")
        md.width = bevel
        md.segments = segs
        md.limit_method = "ANGLE"
    for poly in obj.data.polygons:
        poly.use_smooth = True
    return obj


def cyl(r, depth, loc, verts=48, m=None, r2=None):
    if r2 is None:
        bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=depth, location=loc)
    else:
        bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=r, radius2=r2, depth=depth, location=loc)
    o = bpy.context.active_object
    if m:
        assign(o, m)
    return o


def box(size, loc, m=None, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot)
    o = bpy.context.active_object
    o.scale = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if m:
        assign(o, m)
    return o


def sphere(r, loc, m=None, segs=32):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=segs, ring_count=segs // 2, radius=r, location=loc)
    o = bpy.context.active_object
    smooth(o)
    if m:
        assign(o, m)
    return o


def prism(points2d, z0, z1, m=None, name="Prism"):
    """A vertical prism over a convex or concave 2D outline (Blender XY)."""
    me = bpy.data.meshes.new(name)
    n = len(points2d)
    verts = [(x, y, z0) for x, y in points2d] + [(x, y, z1) for x, y in points2d]
    faces = [tuple(range(n - 1, -1, -1)), tuple(range(n, 2 * n))]
    faces += [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    me.from_pydata(verts, [], faces)
    me.update()
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    if m:
        assign(o, m)
    return o


def text(body, size, loc, m, font="RussoOne-Regular.ttf", rot=(0, 0, 0), extrude=0.0, align="CENTER"):
    cu = bpy.data.curves.new("T_" + body, "FONT")
    cu.body = body
    cu.font = bpy.data.fonts.load(os.path.join(FONTS, font), check_existing=True)
    cu.size = size
    cu.align_x = align
    cu.align_y = "CENTER"
    cu.extrude = extrude
    o = bpy.data.objects.new("T_" + body, cu)
    bpy.context.scene.collection.objects.link(o)
    o.location = loc
    o.rotation_euler = rot
    o.data.materials.append(m)
    return o


def group(objs, name):
    e = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(e)
    for o in objs:
        o.parent = e
    return e


def key(obj, path, frame, value, index=-1):
    if index >= 0:
        getattr(obj, path)[index] = value
        obj.keyframe_insert(path, index=index, frame=frame)
    else:
        setattr(obj, path, value)
        obj.keyframe_insert(path, frame=frame)


def key_show(obj, frame, show):
    obj.hide_render = not show
    obj.keyframe_insert("hide_render", frame=frame)
    for c in obj.children:
        key_show(c, frame, show)


def key_emit(m, frame, strength):
    sock = m.node_tree.nodes.get("Principled BSDF").inputs["Emission Strength"]
    sock.default_value = strength
    sock.keyframe_insert("default_value", frame=frame)


# ---- toys --------------------------------------------------------------------------------------------
def build_propwash_ring():
    """The static ground ring round the turntable (r 39-47): floor-dark, twelve chevrons pointing clockwise
    (the turntable's normal sense; mirror the sprite for Dogfight's reverse)."""
    cyl(47.0, 0.6, (0, 0, -0.3), 128, mat("RingFloor", HEX["F_RINGBG"], rough=0.6))
    cyl(47.6, 0.5, (0, 0, -0.35), 128, chrome(True))
    hole = cyl(38.6, 1.0, (0, 0, -0.2), 128, mat("Hole", HEX["INK"], rough=0.9))
    paint = plastic("F_PAINT_Y", 0.6, 0.0)
    for k in range(12):
        a = math.radians(30 * k)
        # a chevron at radius 43, pointing clockwise (towards decreasing angle seen from above)
        tip = (43.0 * math.cos(a - 0.10), 43.0 * math.sin(a - 0.10))
        arms = []
        for side in (-1, 1):
            rr = 43.0 + side * 2.6
            back = (rr * math.cos(a + 0.05), rr * math.sin(a + 0.05))
            arms.append(back)
        for back in arms:
            dx, dy = tip[0] - back[0], tip[1] - back[1]
            L = math.hypot(dx, dy)
            box((L + 1.2, 1.3, 0.12), ((tip[0] + back[0]) / 2, (tip[1] + back[1]) / 2, 0.06), paint,
                rot=(0, 0, math.atan2(dy, dx)))
    _ = hole


def build_pylon():
    """Pylon pop-up (r 10): an air-race pylon that rises through a chrome bezel."""
    bezel = cyl(11.8, 0.6, (0, 0, 0.3), 64, chrome())
    pit = cyl(10.4, 0.7, (0, 0, 0.32), 64, mat("Pit", HEX["INK"], rough=0.8))
    parts = []
    H = 26.0
    body = cyl(10.0, H, (0, 0, H / 2), 64, plastic("CORAL", 0.2), r2=7.0)
    smooth(body)
    parts.append(body)
    for z in (6.0, 14.0):
        rb = 10.0 - 3.0 * z / H
        band = cyl(rb + 0.08, 3.0, (0, 0, z), 64, plastic("WHITE", 0.2), r2=rb - 0.35 + 0.08)
        parts.append(band)
    # chequered cap
    for k in range(8):
        a0, a1 = math.radians(45 * k), math.radians(45 * (k + 1))
        tri = [(0, 0), (6.8 * math.cos(a0), 6.8 * math.sin(a0)), (6.8 * math.cos(a1), 6.8 * math.sin(a1))]
        parts.append(prism(tri, H, H + 0.6, plastic("WHITE" if k % 2 else "INK", 0.25), "Cheq%d" % k))
    parts.append(cyl(1.6, 1.4, (0, 0, H + 0.6), 24, chrome()))
    root = group(parts, "Pylon")
    tops = {"down": 0.6, "rise1": 9.0, "rise2": 17.5, "up": H + 0.6}
    for f, label in enumerate(SHEETS["pylon"]["frames"], start=1):
        key(root, "location", f, (0, 0, tops[label] - (H + 0.6)))
    _ = (bezel, pit)


def build_bay_door():
    """One Hangar bay door (drop target, 13.5 + 2 x 5 wide): ribbed hangar shutter, light grey so the game can
    tint it (as door.png)."""
    W, D, H = 23.0, 7.0, 16.0
    slot = box((W + 2.4, D + 2.4, 0.6), (0, 0, 0.3), mat("Slot", HEX["INK"], rough=0.8))
    rim = box((W + 3.6, D + 3.6, 0.5), (0, 0, 0.2), chrome())
    parts = []
    face = box((W, D, H), (0, 0, H / 2), mat("Door", "#D8DEE8", rough=0.3, coat=0.6))
    smooth(face, 0.6)
    parts.append(face)
    for k in range(5):
        x = -W / 2 + 2.6 + k * (W - 5.2) / 4
        parts.append(box((1.0, D + 0.3, 0.7), (x, 0, H + 0.1), mat("Rib", "#8C96AA", rough=0.4)))
    parts.append(box((W - 3, 1.2, 0.5), (0, -D / 2 + 1.0, H + 0.2), plastic("ORANGE", 0.3)))
    root = group(parts, "Door")
    zs = {"closed": 0.0, "dropping": -8.0, "open": -H + 0.4}
    for f, label in enumerate(SHEETS["bay_door"]["frames"], start=1):
        key(root, "location", f, (0, 0, zs[label]))
    _ = (slot, rim)


def load_layout():
    path = os.environ.get("PINBALL_LAYOUT", os.path.join(TA, "layout_a.json"))
    with open(path) as f:
        return json.load(f)


def build_gforce():
    """G-FORCE captive ball housing: the two channel walls (layout captiveBall.walls, r 5) as chrome-capped
    rails, a rear stop post past the switch, and a clear sign plate over the rear end."""
    lay = load_layout()
    cb = lay["captiveBall"]
    cm = chrome()
    body = plastic("VIOLET", 0.25, 0.7)
    for w in cb["walls"]:
        (ax, ay), (bx, by) = w["a"], w["b"]
        dx, dy = bx - ax, by - ay
        L = math.hypot(dx, dy)
        ang = math.atan2(-dy, dx)
        mx, my = (ax + bx) / 2, (ay + by) / 2
        box((L, 2 * w["r"], 10.0), (mx, -my, 5.0), body, rot=(0, 0, ang))
        rail = box((L + 2, 3.2, 1.4), (mx, -my, 10.6), cm, rot=(0, 0, ang))
        smooth(rail, 0.5)
        for (px, py) in ((ax, ay), (bx, by)):
            cyl(w["r"] + 0.3, 11.5, (px, -py, 5.75), 32, cm)
    # rear stop beyond the switch (along -axis from the switch centre)
    sw = cb["switch"]
    sx, sy = (sw["a"][0] + sw["b"][0]) / 2, (sw["a"][1] + sw["b"][1]) / 2
    ax_, ay_ = cb["axis"]
    rx, ry = sx + ax_ * 7.0, sy + ay_ * 7.0
    stop = cyl(7.0, 9.0, (rx, -ry, 4.5), 48, plastic("INK", 0.5, 0.3))
    cyl(5.0, 1.0, (rx, -ry, 9.5), 48, mat("StopRubber", "#262233", rough=0.8))
    # switch blade
    box((math.hypot(sw["b"][0] - sw["a"][0], sw["b"][1] - sw["a"][1]), 1.0, 3.0), (sx, -sy, 1.5), cm,
        rot=(0, 0, math.atan2(-(sw["b"][1] - sw["a"][1]), sw["b"][0] - sw["a"][0])))
    # clear sign over the rear: "G-FORCE", raised on two posts, reading along the channel
    yaw = math.atan2(-ay_, ax_)
    mx, my = sx + ax_ * 2.0, sy + ay_ * 2.0
    sign = box((26.0, 15.0, 1.0), (mx, -my, 17.0), clear_plastic("AQUA", 0.5), rot=(0, 0, yaw + math.pi / 2))
    smooth(sign, 0.6)
    lab = text("G-FORCE", 5.0, (mx, -my, 17.6), plastic("AQUA", 0.3, 0.3), rot=(0, 0, yaw + math.pi))
    text("G-FORCE", 5.0, (mx + 0.4, -my - 0.4, 17.55), mat("GInk", HEX["INK"], rough=0.5), rot=(0, 0, yaw + math.pi))
    _ = (stop, lab)


def build_flasher_domes():
    """Flasher domes (16 units drawn): chrome base, coloured glass dome; on = lit from inside, white-hot core."""
    cm = chrome()
    roots = []
    for k, cname in enumerate(DOME_COLOURS):
        parts = [cyl(7.8, 2.0, (0, 0, 1.0), 64, cm)]
        gm = mat("Dome%d" % k, HEX[cname], rough=0.08, coat=1.0, trans=0.55, emit=HEX[cname], strength=0.0)
        d = sphere(6.3, (0, 0, 2.0), gm, 48)
        d.scale = (1, 1, 0.95)
        parts.append(d)
        core_m = mat("Core%d" % k, HEX["WHITE"], emit=HEX[cname], strength=0.0)
        parts.append(sphere(2.2, (0, 0, 4.0), core_m, 24))
        roots.append((group(parts, "Dome%d" % k), gm, core_m))
    frames = SHEETS["flasher_domes"]["frames"]
    n = len(DOME_COLOURS)
    for f, label in enumerate(frames, start=1):
        i = (f - 1) % n
        on = label.endswith("_on")
        for k, (root, gm, core_m) in enumerate(roots):
            key_show(root, f, k == i)
            key_emit(gm, f, 1.1 if (on and k == i) else 0.15)
            key_emit(core_m, f, 2.5 if (on and k == i) else 0.0)


BUILD = {
    "pylon": build_pylon, "bay_door": build_bay_door, "propwash_ring": build_propwash_ring,
    "gforce": build_gforce, "flasher_domes": build_flasher_domes,
}
NO_SHADOW_CATCHER = {"propwash_ring"}   # a floor piece is the floor


def cell_centre(name):
    sh = SHEETS[name]
    w, h = sh["cell"]
    if sh["anchor"] == "centre":
        return (0.0, 0.0)
    x0, y0 = sh["anchor"]
    return (x0 + w / 2.0, -(y0 + h / 2.0))


def timeline(name):
    return SHEETS[name].get("timeline", len(SHEETS[name]["frames"]))


def build(name, samples, blend_dir):
    reset()
    setup_scene(name, samples, SHEETS[name]["cell"], cell_centre(name), shadow=name not in NO_SHADOW_CATCHER)
    BUILD[name]()
    sc = bpy.context.scene
    sc.frame_start, sc.frame_end = 1, timeline(name)
    os.makedirs(blend_dir, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(blend_dir, name + ".blend"), compress=True,
                                relative_remap=True)


def render_frames(name, tmp):
    sc = bpy.context.scene
    sh = SHEETS[name]
    cw, ch = sh["cell"][0] * PPU, sh["cell"][1] * PPU
    os.makedirs(tmp, exist_ok=True)
    out = []
    for i in range(timeline(name)):
        sc.frame_set(i + 1)
        path = os.path.join(tmp, "%s_%02d.tga" % (name, i))
        sc.render.filepath = path
        bpy.ops.render.render(write_still=True)
        px = tga_read(path)
        assert px.shape == (ch, cw, 4), (px.shape, ch, cw)
        out.append(px)
    return out


def pack(name, frames):
    sh = SHEETS[name]
    cw, ch = sh["cell"][0] * PPU, sh["cell"][1] * PPU
    cols = sh["cols"]
    rows = (len(frames) + cols - 1) // cols
    sheet = np.zeros((rows * ch, cols * cw, 4), dtype=np.uint8)
    for i, px in enumerate(frames):
        px = px.copy()
        # fully transparent pixels carry no colour: zero them so the bytes do not depend on the renderer's
        # choice of colour under alpha 0
        px[px[..., 3] == 0] = 0
        r, c = divmod(i, cols)
        sheet[r * ch:(r + 1) * ch, c * cw:(c + 1) * cw] = px
    png_write(os.path.join(OUT, name + ".png"), sheet)


def render_and_pack(name, tmp):
    pack(name, render_frames(name, tmp))


def write_manifest():
    meta = {"pixelsPerUnit": PPU, "note": "cells left to right, top to bottom, in frame order", "sheets": {}}
    for name, sh in SHEETS.items():
        meta["sheets"][name] = {"file": name + ".png", "cellUnits": list(sh["cell"]),
                                "cellPixels": [sh["cell"][0] * PPU, sh["cell"][1] * PPU], "columns": sh["cols"],
                                "anchor": sh["anchor"], "frames": sh["frames"]}
    meta["sheets"]["flasher_domes"]["colours"] = DOME_COLOURS
    with open(os.path.join(OUT, "sheets.json"), "w") as f:
        json.dump(meta, f, indent=1, sort_keys=True)
        f.write("\n")


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    toys = list(SHEETS)
    samples = 96
    from_blend = "--from-blend" in argv
    if "--toy" in argv:
        toys = argv[argv.index("--toy") + 1].split(",")
    if "--samples" in argv:
        samples = int(argv[argv.index("--samples") + 1])
    tmp = os.environ.get("TABLE_A_TMP", "/tmp/table_a_frames")
    for name in toys:
        if not from_blend:
            build(name, samples, HERE)
        render_and_pack(name, tmp)
        print("table_a: %s done" % name, flush=True)
    write_manifest()


main()
