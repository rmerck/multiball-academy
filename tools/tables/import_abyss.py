#!/usr/bin/env python3
"""Builds assets/tables/abyss_carnival/ from Antigravity's design folder.

Usage: import_abyss.py <design-folder> [<out-folder>]

The design folder is tools/art/tables/abyss_carnival as exported from the art
branch: layout.json, export/ (with sheets.json) and audio/ (with audio.json).
Sizes and positions come from those files. An item in layout.json may carry
"placement": {"scale", "offset", "angle"} to say how its picture sits; where
it does not, PLACEMENT below holds what the design's preview renderer uses.
Only the pictures and sounds the table needs are copied.
"""
import array
import json
import math
import shutil
import sys
import wave
from pathlib import Path

# How the pictures sit on their parts, as build_export.py composites them.
PLACEMENT = {
    "throat": {"offset": [-10.0, 10.0], "scale": 0.92},
    "octopus": {"scale": 0.94},
    "rollover": {"scale": 0.95},
    "drop": {"scale": 1.02},
    "standup": {"scale": 0.92},
    "captive": {"scale": 0.96},
    "gate": {"scale": 0.80, "angle": 26.0},
    "post": {"scale": 0.72},
    "kickback": {"scale": 0.88},
    "sling": {"scale": 0.94, "inset": 4.0},
    "bumper": {"scale": 0.90},
    "spinner": {"scale": 0.96},
    "jaw": {"offset": [6.0, -8.0], "scale": 0.90, "closed": 6.0, "open": -36.0},
    "wheel": {"scale": 0.98},
    "canopy": {"offset": [10.0, -18.0], "scale": 0.98},
    "spring": {"offset": [0.0, 62.0]},
    "diverter": {"scale": 0.92},
    "flasher": {"scale": 0.36, "lit": 0.52},
    "ring": {"scale": 1.65},
    "spark": {"scale": 0.92},
}
TINTS = {"cyan": [0, 245, 255], "magenta": [255, 30, 185], "lime": [184, 255, 10],
         "gold": [255, 212, 50], "uv": [168, 60, 255]}
UNLIT_ALPHA = 0.62
# The slowest shot, in units a second, that still gets over a ramp's crest.
RAMP_SHOT = 620.0
# Speed the plunger gives at full draw.
PLUNGER_SPEED = 1750.0

SOUNDS = {  # engine name: (file in audio/, gain)
    "bumper": ("sfx_bumper_jelly", 0.9),
    "kicker": ("sfx_slingshot", 0.9),
    "target": ("sfx_standup_target", 0.8),
    "drop": ("sfx_drop_target", 0.9),
    "rail": ("sfx_ramp_whoosh", 0.8),
    "spinner": ("sfx_spinner_tick", 0.6),
    "holeIn": ("sfx_ball_lock", 0.9),
    "captive": ("sfx_captive_nautilus", 0.9),
    "jaw": ("sfx_anglerfish_jaw", 0.9),
    "jackpot": ("sfx_jackpot", 1.0),
    "kickback": ("sfx_kickback", 1.0),
    "drain": ("sfx_drain", 0.9),
    "gameOver": ("sfx_game_over", 1.0),
}
MUSIC = {"main": "music_main_loop", "multiball": "music_multiball",
         "wizard": "music_wizard_mode"}


def flipper_radii(flipper):
    scale = flipper["length"] / 84.0
    return (flipper.get("baseRadius", round(11.0 * scale, 2)),
            flipper.get("tipRadius", round(6.0 * scale, 2)))


class Builder:
    def __init__(self, design: Path):
        self.design = design
        self.layout = json.loads((design / "layout.json").read_text())
        self.sheets = json.loads((design / "export/sheets.json").read_text())["sheets"]
        self.elements = []
        self.sprites = []
        self.lamps = []
        self.files = set()

    # ------------------------------------------------------------ pictures
    def image(self, sheet):
        name = self.sheets[sheet]["file"]
        self.files.add(("export/" + name, name))
        return name

    def frame(self, sheet, name):
        return self.sheets[sheet]["frameOrder"].index(name)

    def place(self, kind, item=None):
        out = {"offset": [0.0, 0.0], "scale": 1.0, "angle": 0.0}
        out.update(PLACEMENT.get(kind, {}))
        out.update((item or {}).get("placement", {}))
        return out

    def sprite(self, ident, sheet, at, frame=None, scale=1.0, angle=0.0, anchor=None, **more):
        """A picture from a sheet, its anchor put at `at`."""
        s = self.sheets[sheet]
        w, h = (v * scale for v in s["cellUnits"])
        columns = s.get("columns", 1)
        rows = -(-len(s["frameOrder"]) // columns)
        if anchor is None:
            anchor = [0.5, 0.5]
        out = {"id": ident, "image": self.image(sheet), "columns": columns, "rows": rows,
               "x": round(at[0] - anchor[0] * w, 2), "y": round(at[1] - anchor[1] * h, 2),
               "w": round(w, 2), "h": round(h, 2), "pivot": [round(at[0], 2), round(at[1], 2)],
               "fps": 0}
        if frame is not None:
            out["frame"] = frame
        if angle:
            out["angle"] = round(angle, 2)
        out.update(more)
        self.sprites.append(out)

    def element(self, **fields):
        self.elements.append(fields)

    def lamp(self, ident, sheet, frame_name, centre, size, **more):
        s = self.sheets[sheet]
        scale = size / s["cellUnits"][0]
        w, h = (v * scale for v in s["cellUnits"])
        self.lamps.append({"id": ident, "image": self.image(sheet), "columns": s["columns"],
                           "frame": self.frame(sheet, frame_name),
                           "x": round(centre[0] - w / 2, 2), "y": round(centre[1] - h / 2, 2),
                           "w": round(w, 2), "h": round(h, 2), **more})

    # ------------------------------------------------------------ the table
    def build(self):
        d = self.layout
        toys = {t["id"]: t for t in d["toys"]}
        maw = toys["toy_anglerfish"]
        wheel = toys["toy_ferris_wheel"]
        plunger = d["plunger"]
        ball_radius = d["units"]["ballDiameter"] / 2.0

        self.under(toys, maw, wheel)
        self.walls()
        self.mechanisms(maw, plunger, ball_radius)
        self.flippers()
        self.ramps()
        self.over(toys, maw, wheel)
        self.inserts()

        audio = json.loads((self.design / "audio/audio.json").read_text())
        loops = {Path(f["file"]).stem: f for f in audio["files"]}
        sounds = []
        for name, (stem, gain) in SOUNDS.items():
            self.files.add((f"audio/{stem}.wav", stem + ".wav"))
            sounds.append({"name": name, "file": stem + ".wav", "gain": gain})
        for name, stem in MUSIC.items():
            self.files.add((f"audio/{stem}.wav", stem + ".wav"))
            sounds.append({"name": name, "file": stem + ".wav", "gain": 0.7, "music": True,
                           "loopStart": loops[stem]["loopStartSample"] or 0,
                           "loopEnd": loops[stem]["loopEndSample"] or 0})

        self.files.add(("export/background.png", "background.png"))
        ball = self.sheets["ball"]
        self.files.add(("export/" + ball["file"], ball["file"]))
        return {
            "format": 1, "id": "abyss_carnival", "title": "Abyss Carnival",
            "width": d["units"]["width"], "height": d["units"]["height"],
            "ballDiameter": d["units"]["ballDiameter"], "balls": 3, "ballSaveSeconds": 12,
            "plunger": {"ball": [plunger["laneCenterX"], plunger["restTopY"] - ball_radius],
                        "travel": plunger["maxPullUnits"], "maxSpeed": PLUNGER_SPEED},
            "art": {"background": "background.png", "ball": ball["file"],
                    "ballSize": ball["cellUnits"][0]},
            "script": "abyss_carnival",
            "elements": self.elements, "sprites": self.sprites, "lamps": self.lamps,
            "sounds": sounds, "rules": [],
        }

    def under(self, toys, maw, wheel):
        below = {"order": -1}
        self.sprite("ferris_base", "toy_ferris_base", wheel["center"], **below)
        p = self.place("throat", maw)
        self.sprite("throat", "toy_anglerfish_throat",
                    [maw["center"][0] + p["offset"][0], maw["center"][1] + p["offset"][1]],
                    scale=p["scale"], **below)
        octopus = toys["char_octopus_ringmaster"]
        self.sprite("octopus", "char_octopus", octopus["center"], frame=0,
                    scale=self.place("octopus", octopus)["scale"], **below)
        for r in self.layout["rollovers"]:
            self.element(type="sensor", id=r["id"], center=r["center"], radius=r["radius"])
            self.sprite(r["id"], "rollovers", r["center"], frame=0,
                        scale=self.place("rollover", r)["scale"], follow=r["id"], hitFrame=1,
                        hitSeconds=0.25, **below)

    def walls(self):
        for w in self.layout["walls"]:
            radius = w.get("radius", 3.0)
            points = [list(q) for q in w["points"]]
            for end, before in ((0, 1), (-1, -2)):
                points[end] = self.flush(points[before], points[end], radius)
            self.element(type="wall", points=points, radius=radius,
                         restitution=w.get("restitution", 0.35))

    def flush(self, before, end, radius):
        """A lane guide ending at a flipper must run on to the bat: a base that
        stands above the guide would hold a rolling ball. The guide's last
        stretch is turned to lie tangent to the top of the base."""
        for f in self.layout["flippers"]:
            pivot = f["pivot"]
            if math.dist(end, pivot) >= 16.0:
                continue
            vx, vy = pivot[0] - before[0], pivot[1] - before[1]
            length = math.hypot(vx, vy)
            gap = max(0.0, flipper_radii(f)[0] - radius - 0.3)
            turn = math.asin(min(1.0, gap / length))
            heading = math.atan2(vy, vx) + (turn if vx < 0 else -turn)
            reach = math.sqrt(length * length - gap * gap)
            return [round(before[0] + reach * math.cos(heading), 2),
                    round(before[1] + reach * math.sin(heading), 2)]
        return end

    def mechanisms(self, maw, plunger, ball_radius):
        d = self.layout
        lane, top = plunger["laneCenterX"], plunger["restTopY"]
        half = plunger["laneWidth"] / 2.0
        self.element(type="wall", points=[[lane - half, top + 1], [lane + half, top + 1]],
                     radius=1.0, restitution=0.1)

        for dt in d["dropTargets"]:
            a, b = dt["a"], dt["b"]
            mid = [(a[0] + b[0]) / 2.0, (a[1] + b[1]) / 2.0]
            self.element(type="drop", id=dt["id"], points=[a, b], radius=3.0)
            self.sprite(dt["id"], "drop_targets", mid, frame=self.frame("drop_targets", "jaw_up"),
                        scale=self.place("drop", dt)["scale"],
                        angle=math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])), follow=dt["id"],
                        hitFrame=self.frame("drop_targets", "jaw_hit"),
                        downFrame=self.frame("drop_targets", "jaw_down"))

        for st in d["standupTargets"]:
            c, angle = st["center"], math.radians(st["angleDeg"])
            half_len = st["size"][1] / 2.0
            dx, dy = -math.sin(angle) * half_len, math.cos(angle) * half_len
            self.element(type="target", id=st["id"], radius=4.0,
                         points=[[round(c[0] - dx, 2), round(c[1] - dy, 2)],
                                 [round(c[0] + dx, 2), round(c[1] + dy, 2)]])
            self.sprite(st["id"], "standup_targets", c, frame=0,
                        scale=self.place("standup", st)["scale"], angle=st["angleDeg"],
                        follow=st["id"], hitFrame=self.frame("standup_targets", "hit_flash"))

        cp = d["captivePrism"]
        self.element(type="captive", id=cp["id"], radius=cp["radius"],
                     points=[cp["home"], cp["trackEnd"]])
        self.sprite(cp["id"], "captive_prism", cp["home"], frame=0,
                    scale=self.place("captive", cp)["scale"], follow=cp["id"], hitFrame=1)

        mechs = {g["id"]: g for g in d["gatesAndMechs"]}
        sheet = "gates_and_diverters"
        pivots = self.sheets[sheet]["pivotsNorm"]

        gate = mechs["gate_plunger_exit"]
        a, b = gate["pivot"], gate["tip"]
        nx, ny = b[1] - a[1], a[0] - b[0]  # A normal of the gate.
        if ny > 0:
            nx, ny = -nx, -ny  # The one that points up: the way out of the lane.
        length = math.hypot(nx, ny)
        self.element(type="oneway", id=gate["id"], points=[a, b], radius=2.0,
                     **{"pass": [round(nx / length, 4), round(ny / length, 4)]})
        p = self.place("gate", gate)
        self.sprite(gate["id"], sheet, a, frame=self.frame(sheet, "one_way_gate"),
                    scale=p["scale"], angle=p["angle"], anchor=pivots["one_way_gate"])

        diverter = mechs["diverter_ferris"]
        self.sprite(diverter["id"], sheet, diverter["pivot"],
                    frame=self.frame(sheet, "diverter_blade"),
                    scale=self.place("diverter", diverter)["scale"],
                    angle=diverter["restAngleDeg"], anchor=pivots["diverter_blade"])

        post = mechs["post_reef_save"]
        self.element(type="post", id=post["id"], center=post["center"], radius=post["radius"],
                     down=True, restitution=0.55)
        self.sprite(post["id"], sheet, post["center"], frame=self.frame(sheet, "post_up"),
                    scale=self.place("post", post)["scale"], follow=post["id"],
                    downFrame=self.frame(sheet, "post_down"))

        kick = mechs["kickback_left"]
        self.element(type="sensor", id=kick["id"], center=kick["center"], radius=12.0)
        self.sprite(kick["id"], sheet, kick["center"],
                    frame=self.frame(sheet, "kickback_rest"),
                    scale=self.place("kickback", kick)["scale"], follow=kick["id"])

        offset = self.place("spring", plunger)["offset"]
        spring = self.sheets[plunger.get("springSheet", "plunger_spring")]
        self.sprite("plunger_spring", plunger.get("springSheet", "plunger_spring"),
                    [lane, top + offset[1]], anchor=[0.5, 0.0], follow="plunger",
                    frames=len(spring["frameOrder"]))
        self.sprite("plunger_rod", plunger.get("rodSheet", "plunger_rod"), [lane, top],
                    anchor=[0.5, 0.0], follow="plunger")

        p = self.place("sling")
        for sling in d["slingshots"]:
            side = "left" if sling["id"].endswith("left") else "right"
            pts, edge = sling["points"], sling["kickerEdge"]
            self.element(type="kicker", id=sling["id"], points=edge, kick=560, radius=4.0)
            # The other two sides are plain rubber.
            corner = next(q for q in pts if q not in edge)
            self.element(type="wall", points=[edge[0], corner, edge[1]], radius=3.0)
            inset = p["inset"] if side == "left" else -p["inset"]
            centre = [sum(q[0] for q in pts) / 3.0 + inset, sum(q[1] for q in pts) / 3.0]
            self.sprite(sling["id"], "slingshots", centre,
                        frame=self.frame("slingshots", side + "_rest"), scale=p["scale"],
                        follow=sling["id"], hitFrame=self.frame("slingshots", side + "_kick"))

        for b in d["bumpers"]:
            self.element(type="bumper", id=b["id"], center=b["center"], radius=b["radius"],
                         kick=620)
            self.sprite(b["id"], "bumper_jelly", b["center"],
                        frame=self.frame("bumper_jelly", b["color"] + "_idle"),
                        scale=self.place("bumper", b)["scale"], follow=b["id"],
                        hitFrame=self.frame("bumper_jelly", b["color"] + "_hit"))

        for sp in d["spinners"]:
            self.element(type="spinner", id=sp["id"], center=sp["center"],
                         radius=sp["width"] / 2.0)
            self.sprite(sp["id"], "spinner_starfish", sp["center"],
                        scale=self.place("spinner", sp)["scale"], follow=sp["id"], frames=6)

        holes = {h["id"]: h for h in d["holes"]}
        for h in d["holes"]:
            out = {"type": "hole", "id": h["id"], "center": h["center"], "radius": h["radius"],
                   "hold": h.get("ejectDelayMs", 900) / 1000.0, "exitVelocity": [0, 0]}
            if "subwayTo" in h:
                # Under the table to the other hole, which throws it out.
                out["exit"] = holes[h["subwayTo"]]["center"]
            else:
                vx, vy = h["ejectVector"]
                out["exitVelocity"] = [round(vx * h["ejectSpeed"], 1),
                                       round(vy * h["ejectSpeed"], 1)]
                if h["type"] == "vuk_eject":
                    out["hold"] = 0.35
            self.element(**out)

        p = self.place("jaw", maw)
        jaw = self.sheets["toy_anglerfish_jaw"]
        self.sprite("jaw", "toy_anglerfish_jaw",
                    [maw["jawPivot"][0] + p["offset"][0], maw["jawPivot"][1] + p["offset"][1]],
                    scale=p["scale"], angle=maw["angleDeg"] + p["closed"],
                    anchor=jaw["pivotNorm"])

    def flippers(self):
        sheet = self.sheets["flippers"]
        for f in self.layout["flippers"]:
            right = f["side"] == "right"
            scale = f["length"] / 84.0
            base, tip = flipper_radii(f)
            # The layout's length runs to the end of the bat; the game's to the
            # middle of its round tip.
            self.element(type="flipper", id=f["id"], button=f["side"], pivot=f["pivot"],
                         length=round(f["length"] - tip, 2), baseRadius=base,
                         tipRadius=tip, restDeg=f["restAngleDeg"],
                         activeDeg=f["activeAngleDeg"])
            rest = f["frame"] + "_rest"
            # The right flipper's picture points left as drawn.
            self.sprite(f["id"], "flippers", f["pivot"], frame=self.frame("flippers", rest),
                        scale=scale, anchor=sheet["pivotsNorm"][rest],
                        angle=f["restAngleDeg"] - (180.0 if right else 0.0), follow=f["id"],
                        pressedFrame=self.frame("flippers", f["frame"] + "_flash"))
        # The floor of the drain, between the two halves of the apron.
        aprons = [w["points"][-1] for w in self.layout["walls"] if "apron" in w["id"]]
        xs = [p[0] for p in aprons]
        y = max(p[1] for p in aprons)
        self.element(type="drain", center=[sum(xs) / len(xs), y - 6],
                     size=[max(xs) - min(xs) + 24, 24])

    def ramps(self):
        by_id = {r["id"]: r for r in self.layout["ramps"]}
        for r in self.layout["ramps"]:
            if "exitTo" not in r:
                continue
            path = r["path"] + by_id[r["exitTo"]]["path"][1:]
            # The climb ends at the highest point of the ramp.
            top = min(range(len(r["path"])), key=lambda i: r["path"][i][1])
            crest = sum(math.dist(path[i], path[i + 1]) for i in range(top))
            self.element(type="rail", id=r["id"], radius=r["width"] / 2.0, points=path,
                         crest=round(crest, 1), climb=round(RAMP_SHOT ** 2 / (2.0 * crest), 1),
                         minSpeed=140, maxSpeed=900)
        for r in self.layout["ramps"]:
            sheet = self.sheets[r["sheet"]]
            w, h = sheet["cellUnits"]
            self.sprites.append({"id": r["id"], "image": self.image(r["sheet"]),
                                 "x": sheet["anchor"][0], "y": sheet["anchor"][1],
                                 "w": w, "h": h, "layer": 1, "fps": 0})

    def over(self, toys, maw, wheel):
        above = {"layer": 1}
        self.sprite("ferris_wheel", "toy_ferris_wheel", wheel["center"],
                    scale=self.place("wheel", wheel)["scale"], **above)
        p = self.place("canopy", maw)
        self.sprite("canopy", "toy_anglerfish_body",
                    [maw["center"][0] + p["offset"][0], maw["center"][1] + p["offset"][1]],
                    scale=p["scale"], angle=maw["angleDeg"], **above)
        booth = toys["toy_ticket_booth"]
        self.sprite("booth", "toy_ticket_booth", booth["center"],
                    scale=self.place("booth", booth)["scale"], **above)
        fx = "flashers_and_fx"
        cell = self.sheets[fx]["cellUnits"][0]
        for f in self.layout["flashers"]:
            p = self.place("flasher", f)
            scale = p["scale"] * f["radius"] / 12.0
            self.sprite(f["id"], fx, f["center"], frame=self.frame(fx, "flasher_off"),
                        scale=scale, **above)
            self.lamp(f["id"], fx, "flasher_lit", f["center"],
                      cell * p["lit"] * f["radius"] / 12.0, layer=1,
                      tint=TINTS.get(f["color"], [255, 255, 255]))
        # Bursts the rules set off: a spark on a struck bumper, a ring at the Maw.
        for b in self.layout["bumpers"]:
            self.sprite("spark_" + b["id"], fx, b["center"], frame=self.frame(fx, "fx_spark_2"),
                        scale=self.place("spark")["scale"], hidden=True, loop=False, **above)
        mouth = next(h for h in self.layout["holes"] if h["id"] == "hole_maw_lock")
        self.sprite("jackpot_ring", fx, mouth["center"], frame=self.frame(fx, "fx_jackpot_ring"),
                    scale=self.place("ring")["scale"], hidden=True, loop=False, **above)

    def inserts(self):
        for lamp in self.layout["lamps"]:
            self.lamp(lamp["id"], "inserts", lamp["shape"], lamp["center"], lamp["size"],
                      angle=lamp["angleDeg"], tint=TINTS.get(lamp["color"], TINTS["cyan"]),
                      offAlpha=UNLIT_ALPHA)


def to_mono(source: Path, target: Path) -> None:
    """The game plays in mono, so only that is shipped: half the size."""
    with wave.open(str(source), "rb") as w:
        channels, width, rate = w.getnchannels(), w.getsampwidth(), w.getframerate()
        data = w.readframes(w.getnframes())
    if width != 2:
        raise SystemExit(f"{source.name}: expected 16 bit sound")
    samples = array.array("h", data)
    if channels > 1:
        samples = array.array("h", (sum(samples[i:i + channels]) // channels
                                    for i in range(0, len(samples), channels)))
    with wave.open(str(target), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(samples.tobytes())


def main() -> int:
    if len(sys.argv) not in (2, 3):
        print(__doc__, file=sys.stderr)
        return 2
    design = Path(sys.argv[1])
    root = Path(__file__).resolve().parents[2]
    out = Path(sys.argv[2]) if len(sys.argv) == 3 else root / "assets/tables/abyss_carnival"
    builder = Builder(design)
    table = builder.build()
    out.mkdir(parents=True, exist_ok=True)
    wanted = {name for _, name in builder.files} | {"table.json"}
    for old in out.iterdir():
        if old.name not in wanted:
            old.unlink()
    for source, name in sorted(builder.files):
        if name.endswith(".wav"):
            to_mono(design / source, out / name)
        else:
            shutil.copyfile(design / source, out / name)
    (out / "table.json").write_text(json.dumps(table, separators=(",", ":")) + "\n")
    size = sum(p.stat().st_size for p in out.iterdir())
    print(f"{out}: {len(wanted)} files, {size / 1e6:.1f} MB, "
          f"{len(table['elements'])} parts, {len(table['lamps'])} lamps")
    return 0


if __name__ == "__main__":
    sys.exit(main())
