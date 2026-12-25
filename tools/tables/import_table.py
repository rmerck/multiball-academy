#!/usr/bin/env python3
"""Builds assets/tables/<id>/ from one of the designer's table design folders.

Usage: import_table.py <design-folder> [<out-folder>]

The design folder is tools/art/tables/<id> as exported from the art branch:
layout.json, export/ (with sheets.json) and audio/ (with audio.json). Sizes and
positions come from those files: each placed item carries
"placement": {"scale", "offset", "angle"} (jaw and diverter also "closed" and
"open"; a rising obstacle's layers "down" and "up"). The few effect sizes the
layout does not give are in EFFECTS below, and what the game knows about a
table that the design does not say is in TABLES. Only the pictures and sounds
the table needs are copied.
"""
import json
import math
import shutil
import sys
import wave
from pathlib import Path

# Sizes build_export.py uses for the effects, which the layout does not place.
EFFECTS = {"flasher_off": 0.85, "flasher_lit": 1.18, "spark": 0.9, "ring": 1.55}
TINTS = {"cyan": [0, 245, 255], "magenta": [255, 30, 185], "lime": [184, 255, 10],
         "gold": [255, 212, 50], "uv": [168, 60, 255]}
# The other colour names the design's shows use, as its preview renderer has
# them (render_shows.py). layout.json's "colors" overrides any of these.
COLORS = {"aqua": [0, 255, 210], "pink": [255, 34, 152], "lemon": [255, 232, 42],
          "yellow": [255, 230, 20], "orange": [255, 110, 18], "lava": [255, 86, 12],
          "turquoise": [0, 242, 224], "purple": [155, 42, 255], "blue": [20, 168, 255],
          "red": [255, 32, 60], "crimson": [255, 24, 58], "white": [255, 255, 255]}
# Lamps as the design's previews draw them: unlit dim and part clear, lit
# brighter than the tint alone.
UNLIT_ALPHA = 0.42
UNLIT_SHADE = 0.48
LIT_GLOW = 0.28
# The slowest shot, in units a second, that still gets over a ramp's crest.
RAMP_SHOT = 620.0
# Speed the plunger gives at full draw.
PLUNGER_SPEED = 1750.0
# And at a tap, measured in the game for each table. Abyss Carnival's is just
# short of leaving the lane, so that nearly the whole draw aims and only a very
# quick tap rolls back; the others' only just leave it.
PLUNGER_TAP = {"abyss_carnival": 1100.0, "molten_sugar_kingdom": 910.0,
               "neon_monster_jam": 630.0}


def launch_speeds(layout):
    """The plunger's speeds: the layout's own, or the ones above."""
    says = layout["plunger"].get("launchSpeedUnitsPerSec", {})
    tap = says.get("min", PLUNGER_TAP.get(layout["tableId"]))
    return {"maxSpeed": says.get("max", PLUNGER_SPEED),
            **({"minSpeed": tap} if tap is not None else {})}


def flipper_speeds(flipper):
    """How fast a flipper swings, by the strength of the press."""
    says = flipper.get("angularSpeedRadPerSec", {})
    names = {"min": "upSpeedMin", "max": "upSpeedMax", "curveExponent": "upSpeedExponent",
             "return": "returnSpeed"}
    return {names[key]: says[key] for key in names if key in says}
# Sides of the polygon that stands for a round opening.
OPENING_SIDES = 16
# Tables with rules written in code, by the script's name. The loader refuses a
# name it does not know, so a new table is listed here once it has one.
TABLES = {"abyss_carnival": {"script": "abyss_carnival"},
          # rules.ballSaveSeconds.ballStart.
          "neon_monster_jam": {"script": "voltage_fang_festival", "ballSaveSeconds": 11},
          # rules.ballSaveSeconds and tiltWarningDecaySec.
          "molten_sugar_kingdom": {"script": "molten_sugar_kingdom", "ballSaveSeconds": 11,
                                   "tiltDecaySeconds": 5.5}}
# presentation.ballTrails, in the order the table's script counts its stages
# (PackGame::setTrailStage).
TRAIL_STAGES = ("drumsOnly", "twoBandmates", "threeBandmates", "fullBand", "encoreFinale")
# Diverters that bar the way at rest: the blade stands at its rest angle until
# the rules open it. The others are down until the rules swing them out.
REST_BLOCKS = {"diverter_lava_gate"}
# Tables whose presentation.overlap.tableOverrides are added to the shared show
# policy (the other tables were built without them).
OVERLAP_OVERRIDES = {"molten_sugar_kingdom"}

# Triggers in audio.json that the engine knows by another name.
TRIGGERS = {
    # Under its own id the sensor would sound it on every crossing.
    "kickback_left": "kickback", "kickback_amp_left": "kickback",
    "ball_drain": "drain", "game_over": "gameOver"}
# Sounds for something the design's rules never do, so their files are not
# shipped: Voltage has no decibels.
NEVER_HEARD = {"neon_monster_jam": {"sfx_decibel_cool"}}
# What the game reads of a display line ("marqueeHz" is the design's alone).
MESSAGE_KEYS = {
    "t", "seconds", "title", "subtitle", "ballText", "jewelPattern", "marqueeHz",
    "boardMode", "transition", "replacesScoreOnPortraitStrip",
    "replacesScoreOnWidePanel", "widePanelTakeoverHoldSec", "stripBadge",
    "stripHoldSec", "stripPhaseMode", "stripTitle", "stripSubtitle",
    "tubePulseColor", "tubePulseHz", "boardFx", "boardAnim"}
# Keys the game does not read that a design is known to use, waiting on its
# designer: left out, and said so on every import.
REFUSED_MESSAGE_KEYS = {
    # stripHoldSec says the first; tubePulseColor is what the second is for.
    "molten_sugar_kingdom": {"stripReplacesScoreSec", "tintFlash"}}
# Sprites the rules know by a shorter name than their sheet's.
SPRITE_NAMES = {"toy_anglerfish_throat": "throat", "toy_anglerfish_jaw": "jaw",
                "toy_anglerfish_body": "canopy", "toy_ferris_base": "ferris_base",
                "toy_ferris_wheel": "ferris_wheel", "toy_ticket_booth": "booth",
                "char_octopus": "octopus"}
MUSIC = {"main": "music_main", "multiball": "music_multiball", "wizard": "music_wizard"}
# Sounds the design's shows name before it has recorded them. Their tracks are
# left out, so that the game's own sound plays; once audio.json lists one it is
# played. Any other unknown name still fails when the table loads.
NOT_YET = {"sfx_left_orbit", "sfx_mode_start", "sfx_mode_timeout", "sfx_mystery",
           "sfx_tilt_warn", "sfx_voltage_up"}


# What audio.json records of how a sound was made. It stays with the design (its
# PROVENANCE.md) and does not go into the game's table.
def provenance(key):
    return key in ("source", "model", "description", "prompt", "note") \
        or key.startswith("provenance") or key.endswith("Note")


def without_provenance(value):
    if isinstance(value, dict):
        return {k: without_provenance(v) for k, v in value.items() if not provenance(k)}
    if isinstance(value, list):
        return [without_provenance(v) for v in value]
    return value


# How much of a lane guide's end is bent onto the flipper's base.
BEND = 60.0

def moved(point, placement):
    return [point[0] + placement["offset"][0], point[1] + placement["offset"][1]]


def flipper_radii(flipper):
    scale = flipper["length"] / 84.0
    return (flipper.get("baseRadius", round(11.0 * scale, 2)),
            flipper.get("tipRadius", round(6.0 * scale, 2)))


def check_drain(walls, middle, radius, y, center, size):
    """Refuses a drain that a ball could pass beside: it must reach as near
    each side of the opening, at its foot y, as a ball's middle can."""
    crossed = [x0 + (x1 - x0) * (y - y0) / (y1 - y0)
               for w in walls
               for (x0, y0), (x1, y1) in zip(w["points"], w["points"][1:])
               if y0 != y1 and min(y0, y1) <= y <= max(y0, y1)]
    left = max((x for x in crossed if x < middle), default=None)
    right = min((x for x in crossed if x > middle), default=None)
    if (left is None or right is None or center[0] - size[0] / 2 > left + radius
            or center[0] + size[0] / 2 < right - radius):
        raise SystemExit(f"drain: {size[0]} wide at {center} does not span the opening "
                         f"from {left} to {right}")


def named_in(value, fx_sheets, sounds):
    """The sheets and sounds a piece of the ball's path names, at any depth."""
    if isinstance(value, dict):
        if "frames" in value and isinstance(value.get("sheet"), str):
            fx_sheets.add(value["sheet"])
        for key, v in value.items():
            if (key == "sound" or key.endswith("Sound")) and isinstance(v, str):
                sounds.add(v)
            else:
                named_in(v, fx_sheets, sounds)
    elif isinstance(value, list):
        for v in value:
            named_in(v, fx_sheets, sounds)


class Builder:
    def __init__(self, design: Path):
        self.design = design
        self.layout = json.loads((design / "layout.json").read_text())
        self.sheets = json.loads((design / "export/sheets.json").read_text())["sheets"]
        self.elements = []
        self.sprites = []
        self.lamps = []
        self.files = set()
        self.drawn = {}    # image file -> sheet name
        self.aliases = {}  # a design's name -> the sprites it stands for
        self.colors = {**COLORS, **TINTS, **self.layout.get("colors", {})}

    # ------------------------------------------------------------ pictures
    def image(self, sheet):
        name = self.sheets[sheet]["file"]
        self.files.add(("export/" + name, name))
        self.drawn[name] = sheet
        return name

    def frame(self, sheet, name):
        return self.sheets[sheet]["frameOrder"].index(name)

    def ending(self, sheet, suffix):
        """The frame so named, whatever the table calls the thing itself, if
        it calls it anything ("drop_up", "melt_up" or just "up")."""
        order = self.sheets[sheet]["frameOrder"]
        return next(i for i, name in enumerate(order)
                    if name.endswith(suffix) or name == suffix.lstrip("_"))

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

    def layering(self, spec):
        """A design entry's place in the draw order, and the pictures it is
        made of, as keys of its sprite. Nothing where the design says nothing."""
        out = {}
        if "zLayer" in spec:
            out["zLayer"] = spec["zLayer"]
        if spec.get("renderLayers"):
            out["layers"] = [
                {"image": self.image(part["sheet"]), "zLayer": part["zLayer"],
                 **({"opacity": part["opacity"]} if part.get("opacity", 1.0) != 1.0 else {}),
                 **({"blend": "additive"} if part.get("blend") == "additive" else {})}
                for part in spec["renderLayers"]]
        return out

    def element(self, **fields):
        self.elements.append(fields)

    def lamp(self, ident, sheet, frame_name, centre, size, **more):
        s = self.sheets[sheet]
        scale = size / s["cellUnits"][0]
        w, h = (v * scale for v in s["cellUnits"])
        self.lamps.append({"id": ident, "image": self.image(sheet), "columns": s["columns"],
                           "rows": -(-len(s["frameOrder"]) // s["columns"]),
                           "frame": self.frame(sheet, frame_name),
                           "x": round(centre[0] - w / 2, 2), "y": round(centre[1] - h / 2, 2),
                           "w": round(w, 2), "h": round(h, 2), **more})

    def save_post(self, post):
        """How a save post throws the ball back: the layout's numbers, or the
        ones the designs share where the layout has none."""
        shared = {}
        design = getattr(self, "design", None)  # A test builds without one.
        feel = design.parent / "gameplay_feel.json" if design else None
        if feel and feel.is_file():
            kicks = json.loads(feel.read_text()).get("tableKicksAndLaunchers", {})
            shared = kicks.get(self.layout["tableId"], {}).get("savePosts", {}).get(post["id"], {})
        says = {**shared, **post}
        return {"restitution": says.get("restitution", 0.55),
                **({"minRebound": says["minReboundSpeed"]} if "minReboundSpeed" in says else {})}

    # ------------------------------------------------------------ the table
    def build(self):
        d = self.layout
        plunger = d["plunger"]
        ball_radius = d["units"]["ballDiameter"] / 2.0

        self.under()
        self.walls()
        self.mechanisms(plunger, ball_radius)
        self.flippers()
        self.ramps()
        self.over()
        self.inserts()

        audio = json.loads((self.design / "audio/audio.json").read_text())
        sounds = self.sounds(audio)
        self.files.add(("export/background.png", "background.png"))
        self.files.add(("export/background_lit.png", "background_lit.png"))
        # Where the lit picture's light falls, for a design that says: the
        # game makes the light from the two by the design's rule.
        mask = {}
        if (self.design / "export/gi.png").is_file():
            self.files.add(("export/gi.png", "gi.png"))
            mask = {"giMask": "gi.png"}
        ball = self.sheets["ball"]
        self.files.add(("export/" + ball["file"], ball["file"]))
        way = self.ball_path()
        for sheet in sorted(self.path_names()[0]):
            if sheet in self.sheets:
                self.image(sheet)
        return {
            "format": 1, "id": d["tableId"], "title": d["title"],
            "width": d["units"]["width"], "height": d["units"]["height"],
            "ballDiameter": d["units"]["ballDiameter"], "balls": 3,
            "ballSaveSeconds": d.get("rules", {}).get("ballSaveStartSec", 12),
            "plunger": {"ball": [plunger["laneCenterX"], plunger["restTopY"] - ball_radius],
                        "travel": plunger["maxPullUnits"], **launch_speeds(d)},
            "art": {"background": "background.png", "backgroundLit": "background_lit.png",
                    **mask, "ball": ball["file"],
                    "ballSize": ball["cellUnits"][0]},
            **TABLES.get(d["tableId"], {}),
            "elements": self.elements, "sprites": self.sprites, "lamps": self.lamps,
            **({"mix": audio["mix"]} if "mix" in audio else {}),
            "sounds": sounds, "rules": [],
            **({"ballPath": way} if way else {}),
            # What the design says of the rules, as written: the table's script
            # asks it (PackGame::rule).
            **({"designRules": d["rules"]} if "rules" in d else {}),
            **self.shows(),
        }

    # ------------------------------------------------------------ the shows
    def shows(self):
        """The design's light shows and what they need to name things."""
        d = self.layout
        shows = d.get("shows")
        if shows is None and (self.design / "shows.json").exists():
            shows = json.loads((self.design / "shows.json").read_text())
            shows = shows["shows"] if isinstance(shows, dict) else shows
        out = {key: d[key] for key in ("presentation", "transitions") if key in d}
        # The trails of a table whose band grows, in the order its script counts.
        trails = out.get("presentation", {}).get("ballTrails")
        # A ribbon says its own stages (bandStageScaling).
        ribbon = out.get("presentation", {}).get("ballTrail", {}).get("shape")
        if trails and "ballTrail" in out["presentation"] and ribbon != "continuous_ribbon":
            stages = [trails[name] for name in TRAIL_STAGES]
            out["presentation"] = {**out["presentation"], "ballTrail": {
                **out["presentation"]["ballTrail"],
                "stages": [{key: s[key] for key in ("color", "lengthSamples", "alpha")}
                           for s in stages]}}
        if not shows and not out:
            return {}
        out["shows"] = shows or []
        # How shows share the table, if the design says, with its colour names.
        named = {}
        overlap = self.design.parent.parent / "interface/show_overlap_policy.json"
        if overlap.exists():
            policy = json.loads(overlap.read_text())
            out["showPolicy"] = policy
            for name, value in policy.get("trackPrimitives", {}).get("namedColors", {}).items():
                named[name] = [int(value[i:i + 2], 16) for i in (1, 3, 5)]
        out["colors"] = {**named, **COLORS, **TINTS, **d.get("colors", {})}
        if d.get("tableId") in OVERLAP_OVERRIDES and "showPolicy" in out:
            out["showPolicy"], out["shows"] = table_overrides(d, out["showPolicy"], out["shows"])

        groups = {}
        for lamp in d["lamps"]:
            for key in ("group", "bank"):
                if key in lamp:
                    groups.setdefault(lamp[key], []).append(lamp["id"])
        for riser in d.get("risingObstacles", []):
            if "lamps" in riser:
                groups.setdefault("ring", riser["lamps"])
        groups.update(d.get("lampGroups", {}))
        out["lampGroups"] = groups

        # Sheets that effects and the board's scenes draw from, whether or not
        # a part shows them.
        for anim in (out.get("presentation", {}).get("boardAnimations") or {}).values():
            for sprite in anim.get("sprites", []):
                self.image(sprite["sheet"])
        for show in out["shows"]:
            for track in show.get("tracks", []):
                name = track.get("sheet", "flashers_and_fx") if "fx" in track else None
                if name in self.sheets:
                    self.image(name)
        sheets = {}
        for image, name in sorted(self.drawn.items()):
            s = self.sheets[name]
            columns = s.get("columns", 1)
            sheets[name] = {"image": image, "columns": columns,
                            "rows": -(-len(s["frameOrder"]) // columns),
                            "cell": s["cellUnits"], "frames": s["frameOrder"]}
        out["sheets"] = sheets

        # A show can name a flasher the board does not have. There is nowhere
        # to put it, so it is left out, and said.
        have = {f["id"] for f in self.layout.get("flashers", [])}
        absent = set()
        for show in out["shows"]:
            for track in show.get("tracks", []):
                names = track.get("flashers")
                if isinstance(names, list):
                    absent |= {n for n in names if n.startswith("flasher_") and n not in have}
                    track["flashers"] = [n for n in names if n not in absent]
            show["tracks"] = [t for t in show.get("tracks", []) if t.get("flashers") != []]
        if absent:
            print("the board has no such flasher, so it is left out: " + ", ".join(sorted(absent)))

        # A show names a sound by the design's id; the table by its file.
        audio = json.loads((self.design / "audio/audio.json").read_text())
        files = {m["id"]: m["file"].rsplit(".", 1)[0]
                 for m in audio.get("sfx", []) + audio.get("music", []) if "id" in m and "file" in m}
        missing = sorted({t["sound"] for show in out["shows"] for t in show.get("tracks", [])
                          if t.get("sound") in NOT_YET and t["sound"] not in files})
        for show in out["shows"]:
            if missing:
                show["tracks"] = [t for t in show.get("tracks", []) if t.get("sound") not in missing]
        if missing:
            print("no recording yet, so the game's own sound plays: " + ", ".join(missing))
        # A song in tracks has no file of its own, so its shows use its name.
        files.update({m["id"]: name for name, ident in MUSIC.items()
                      for m in audio.get("music", []) if m.get("id") == ident and m.get("stems")})
        # A "music" that is one track of a song in tracks is no song of its
        # own: the rules fade that track in, so the show leaves it alone.
        stems = {s["file"] for m in audio.get("music", []) for s in m.get("stems", [])}
        layers = {m["id"] for m in audio.get("music", [])
                  if not m.get("stems") and m.get("file") in stems}
        for show in out["shows"]:
            if layers:
                show["tracks"] = [t for t in show.get("tracks", [])
                                  if t.get("music") not in layers]
        # A display line written as "hud" is a "message": the same line, its
        # own keys untouched.
        refused: set = set()
        for show in out["shows"]:
            for track in show.get("tracks", []):
                if "hud" in track:
                    track["message"] = track.pop("hud")
                if "message" in track:
                    refused.update(set(track["message"]) - MESSAGE_KEYS)
                    track["message"] = message_line(d["tableId"], show["id"], track["message"])
        if refused:
            print(f"REFUSED message keys, not in the table: {', '.join(sorted(refused))}",
                  file=sys.stderr)
        # A shake written {amp, freq} is the game's {units, freqHz}.
        for show in out["shows"]:
            for track in show.get("tracks", []):
                shake = track.get("shake")
                if shake and "amp" in shake:
                    shake["units"] = shake.pop("amp")
                    shake["freqHz"] = shake.pop("freq")
        for show in out["shows"]:
            for track in show.get("tracks", []):
                for key in ("sound", "music"):
                    if track.get(key) in files:
                        track[key] = files[track[key]]

        ids = {s["id"] for s in self.sprites}
        for toy in d["toys"]:
            every = []
            for name, layer in (toy.get("layers") or {"": toy}).items():
                ident = SPRITE_NAMES.get(layer.get("sheet"), layer.get("sheet"))
                if ident in ids:
                    every.append(ident)
                    if name:
                        self.aliases[toy["id"] + "." + name] = [ident]
            if every:
                self.aliases[toy["id"]] = every
            # A show's rpm turns what goes round of the toy: its layers on a
            # pivot that neither open nor close.
            turning = [SPRITE_NAMES.get(layer["sheet"], layer["sheet"])
                       for layer in (toy.get("layers") or {}).values()
                       if "pivot" in layer and not {"open", "closed"} & set(layer["placement"])]
            for show in out["shows"]:
                for track in show.get("tracks", []):
                    if track.get("toy") == toy["id"] and "rpm" in track and len(turning) == 1:
                        track["toy"] = turning[0]
        for riser in d.get("risingObstacles", []):
            self.aliases[riser["id"]] = [f"{riser['id']}_{name}" for name in riser["layers"]]
        out["aliases"] = {k: v for k, v in self.aliases.items() if k not in ids}
        return out

    def sounds(self, audio):
        audio = without_provenance(audio)
        out = []

        def named(entry):
            """The files an entry, band or layer names."""
            return entry.get("takes", []) + ([entry["file"]] if "file" in entry else [])

        def wanted(entry):
            for name in named(entry):
                self.files.add(("audio/" + name, name))

        # Every other key of an entry goes over as written; the game reads the
        # ones it knows (TABLES.md, "Sounds") and leaves the rest.
        for kind, extra in (("sfx", {}), ("voices", {"callout": True})):
            for fx in audio.get(kind, []):
                own = {n for p in [fx] + fx.get("strength", []) for n in named(p)}
                # A line the design has taken off every event is not shipped.
                if not fx["triggers"] or fx.get("id") in NEVER_HEARD.get(self.layout["tableId"], ()):
                    continue
                twice = own.intersection(n for p in fx.get("layers", []) for n in named(p))
                if twice:
                    raise SystemExit(f"sound {fx.get('id')}: lists its own file again under "
                                     f"layers, so it would play twice: {', '.join(sorted(twice))}")
                for part in [fx] + fx.get("strength", []) + fx.get("layers", []):
                    wanted(part)
                how = {k: v for k, v in fx.items() if k != "triggers"}
                # Named for what sets them off: an element's id, a cue, a moment.
                out += [{**how, **extra, "name": TRIGGERS.get(t, t)} for t in fx["triggers"]]
        # One the ball's path names is also called by its own id.
        named_by_path = self.path_names()[1]
        for fx in audio.get("sfx", []):
            ident = fx.get("id")
            if ident in named_by_path and all(e["name"] != ident for e in out):
                for part in [fx] + fx.get("strength", []) + fx.get("layers", []):
                    wanted(part)
                out.append({**{k: v for k, v in fx.items() if k != "triggers"}, "name": ident})
        for loop in audio.get("loops", []):
            wanted({"file": loop["loop"]})
            # The game plays one take of a loop: the others are not shipped.
            out.append({**{k: v for k, v in loop.items() if k != "takes"},
                        "name": loop["while"], "file": loop["loop"], "loop": True})
        music = {m["id"]: m for m in audio["music"]}
        for name, ident in MUSIC.items():
            m = music[ident]
            for part in [m] + m.get("stems", []):
                wanted(part)
            # Its tracks stand in place of a file of its own.
            skip = ("loop", "file") if m.get("stems") else ("loop",)
            out.append({**{k: v for k, v in m.items() if k not in skip},
                        "name": name, "music": True,
                        "loopStart": m.get("loopStartSample") or 0,
                        "loopEnd": m.get("loopEndSample") or 0})
        return out

    def toys(self, level):
        """The toys' layers that the design puts on this level."""
        for toy in self.layout["toys"]:
            # A toy of one piece is its own layer.
            for layer in (toy["layers"].values() if "layers" in toy else [toy]):
                if layer["layer"] != level:
                    continue
                sheet = self.sheets[layer["sheet"]]
                p = layer["placement"]
                # A layer with a pivot of its own stands there; a jaw on the
                # toy's; the rest on the toy's middle.
                hinge = layer.get("pivotNorm") or ("pivot" in layer and sheet.get("pivotNorm"))
                if "pivot" in layer:
                    at = layer["pivot"]
                else:
                    at = toy["jawPivot"] if hinge else toy["center"]
                # "toy_anglerfish_jaw" is the sprite "jaw", as the rules name it.
                ident = SPRITE_NAMES.get(layer["sheet"], layer["sheet"])
                more = {"under_ball": {"order": -1}, "over_ball": {"layer": 1}}.get(level, {})
                more = {**more, **self.layering(layer)}
                self.sprite(ident, layer["sheet"],
                            moved(at, p),
                            frame=0 if len(sheet["frameOrder"]) > 1 else None,
                            scale=p["scale"], angle=p.get("closed", p["angle"]),
                            anchor=hinge or None, **more)

    def under(self):
        self.toys("under_ball")
        for r in self.layout["rollovers"]:
            p = r["placement"]
            self.element(type="sensor", id=r["id"], center=r["center"], radius=r["radius"])
            self.sprite(r["id"], r["sheet"], moved(r["center"], p), frame=0, scale=p["scale"],
                        angle=p["angle"], follow=r["id"], hitFrame=1, hitSeconds=0.25,
                        order=-1)

    def walls(self):
        for w in self.layout["walls"]:
            radius = w.get("radius", 3.0)
            points = [list(q) for q in w["points"]]
            for end in (0, -1):
                self.flush(points, end, radius)
            self.element(type="wall", points=points, radius=radius,
                         restitution=w.get("restitution", 0.35))

    def flush(self, points, end, radius):
        """A lane guide ending at a flipper must run on to the bat: a base that
        stands above the guide would hold a rolling ball. Its last BEND units
        are turned to lie tangent to the top of the base; the rest stays as
        drawn, so the lane beside it is no narrower than designed."""
        before = 1 if end == 0 else -2
        for f in self.layout["flippers"]:
            pivot, tip = f["pivot"], points[end]
            if math.dist(tip, pivot) >= 16.0:
                continue
            start = points[before]
            if math.dist(start, pivot) > BEND:
                # The point of the last stretch BEND away from the pivot.
                dx, dy = tip[0] - start[0], tip[1] - start[1]
                fx, fy = start[0] - pivot[0], start[1] - pivot[1]
                a, b = dx * dx + dy * dy, 2.0 * (fx * dx + fy * dy)
                c = fx * fx + fy * fy - BEND * BEND
                along = (-b - math.sqrt(b * b - 4.0 * a * c)) / (2.0 * a)
                start = [round(start[0] + dx * along, 2), round(start[1] + dy * along, 2)]
                points.insert(1 if end == 0 else len(points) - 1, start)
            vx, vy = pivot[0] - start[0], pivot[1] - start[1]
            length = math.hypot(vx, vy)
            gap = max(0.0, flipper_radii(f)[0] - radius - 0.3)
            turn = math.asin(min(1.0, gap / length))
            heading = math.atan2(vy, vx) + (turn if vx < 0 else -turn)
            reach = math.sqrt(length * length - gap * gap)
            points[end] = [round(start[0] + reach * math.cos(heading), 2),
                           round(start[1] + reach * math.sin(heading), 2)]
            return

    def mechanisms(self, plunger, ball_radius):
        d = self.layout
        lane, top = plunger["laneCenterX"], plunger["restTopY"]
        half = plunger["laneWidth"] / 2.0
        self.element(type="wall", points=[[lane - half, top + 1], [lane + half, top + 1]],
                     radius=1.0, restitution=0.1)

        for dt in d["dropTargets"]:
            a, b, p = dt["a"], dt["b"], dt["placement"]
            mid = [(a[0] + b[0]) / 2.0, (a[1] + b[1]) / 2.0]
            self.element(type="drop", id=dt["id"], points=[a, b], radius=3.0)
            self.sprite(dt["id"], dt["sheet"], moved(mid, p),
                        frame=self.ending(dt["sheet"], "_up"), scale=p["scale"],
                        angle=p["angle"], follow=dt["id"],
                        hitFrame=self.ending(dt["sheet"], "_hit"),
                        downFrame=self.ending(dt["sheet"], "_down"))

        for st in d["standupTargets"]:
            c, angle, p = st["center"], math.radians(st["angleDeg"]), st["placement"]
            half_len = st["size"][1] / 2.0
            dx, dy = -math.sin(angle) * half_len, math.cos(angle) * half_len
            self.element(type="target", id=st["id"], radius=4.0,
                         points=[[round(c[0] - dx, 2), round(c[1] - dy, 2)],
                                 [round(c[0] + dx, 2), round(c[1] + dy, 2)]])
            self.sprite(st["id"], st["sheet"], moved(c, p), frame=0, scale=p["scale"],
                        angle=p["angle"], follow=st["id"],
                        hitFrame=self.frame(st["sheet"], "hit_flash"))

        cp = d["captivePrism"]
        p = cp["placement"]
        self.element(type="captive", id=cp["id"], radius=cp["radius"],
                     points=[cp["home"], cp["trackEnd"]])
        self.sprite(cp["id"], cp["sheet"], moved(cp["home"], p), frame=0, scale=p["scale"],
                    angle=p["angle"], follow=cp["id"], hitFrame=1)

        makers = {"one_way_gate": self.gate, "diverter": self.diverter,
                  "retractable_post": self.post, "kickback": self.kickback}
        for mech in d["gatesAndMechs"]:
            makers[mech["type"]](mech)

        p = plunger["placement"]
        spring = self.sheets[plunger["springSheet"]]
        x, y = moved([lane, top], p)
        # The spring sits this far under the resting rod, as the preview draws it.
        self.sprite("plunger_spring", plunger["springSheet"], [x, y + 58.0], scale=p["scale"],
                    anchor=[0.5, 0.0], follow="plunger", frames=len(spring["frameOrder"]),
                    **self.layering(plunger))
        self.sprite("plunger_rod", plunger["rodSheet"], [x, y], scale=p["scale"],
                    anchor=[0.5, 0.0], follow="plunger", **self.layering(plunger))

        for sling in d["slingshots"]:
            side = "left" if sling["id"].endswith("left") else "right"
            pts, edge, p = sling["points"], sling["kickerEdge"], sling["placement"]
            self.element(type="kicker", id=sling["id"], points=edge, kick=sling.get("kickSpeed", 560), radius=4.0)
            # The other two sides are plain rubber.
            corner = next(q for q in pts if q not in edge)
            self.element(type="wall", points=[edge[0], corner, edge[1]], radius=3.0)
            centre = [sum(q[0] for q in pts) / 3.0, sum(q[1] for q in pts) / 3.0]
            self.sprite(sling["id"], sling["sheet"], moved(centre, p),
                        frame=self.frame(sling["sheet"], side + "_rest"), scale=p["scale"],
                        angle=p["angle"], follow=sling["id"],
                        hitFrame=self.frame(sling["sheet"], side + "_kick"))

        for b in d["bumpers"]:
            p = b["placement"]
            self.element(type="bumper", id=b["id"], center=b["center"], radius=b["radius"],
                         kick=b.get("kickSpeed", 620))
            self.sprite(b["id"], b["sheet"], moved(b["center"], p),
                        frame=self.frame(b["sheet"], b["color"] + "_idle"),
                        scale=p["scale"], angle=p["angle"], follow=b["id"],
                        hitFrame=self.frame(b["sheet"], b["color"] + "_hit"))

        for sp in d["spinners"]:
            p = sp["placement"]
            self.element(type="spinner", id=sp["id"], center=sp["center"],
                         radius=sp["width"] / 2.0)
            self.sprite(sp["id"], sp["sheet"], moved(sp["center"], p), scale=p["scale"],
                        angle=p["angle"], follow=sp["id"],
                        frames=len(self.sheets[sp["sheet"]]["frameOrder"]))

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
            if "ballHandling" in h:
                out["ballHandling"] = h["ballHandling"]
            self.element(**out)

        for riser in d.get("risingObstacles", []):
            self.riser(riser)
        self.toys("ball_plane")

    def mech_sprite(self, mech, at, frame, angle=None, **more):
        """A mechanism's picture, from the sheet and frame its entry names."""
        sheet, p = mech["sheet"], mech["placement"]
        self.sprite(mech["id"], sheet, moved(at, p), frame=self.frame(sheet, frame),
                    scale=p["scale"], angle=p["angle"] if angle is None else angle,
                    anchor=self.sheets[sheet].get("pivotsNorm", {}).get(frame), **more)

    def gate(self, gate):
        a, b = gate["pivot"], gate["tip"]
        nx, ny = b[1] - a[1], a[0] - b[0]  # A normal of the gate.
        if ny > 0:
            nx, ny = -nx, -ny  # The one that points up: the way out of the lane.
        length = math.hypot(nx, ny)
        self.element(type="oneway", id=gate["id"], points=[a, b], radius=2.0,
                     **{"pass": [round(nx / length, 4), round(ny / length, 4)]})
        self.mech_sprite(gate, a, gate["frame"])

    def diverter(self, diverter):
        """The blade where it swings out to, down until the rules want it."""
        pivot = diverter["pivot"]

        def tip(degrees):
            turn = math.radians(degrees)
            return [round(pivot[0] + diverter["length"] * math.cos(turn), 2),
                    round(pivot[1] + diverter["length"] * math.sin(turn), 2)]
        bars = diverter["id"] in REST_BLOCKS
        self.element(type="wall", id=diverter["id"],
                     points=[pivot, tip(diverter["restAngleDeg" if bars else "activeAngleDeg"])],
                     radius=2.5, down=not bars, restitution=0.35)
        self.mech_sprite(diverter, pivot, diverter["frame"],
                         angle=diverter["placement"]["closed"])

    def post(self, post):
        down, up = (next(f for f in post["frames"] if f.endswith(end))
                    for end in ("_down", "_up"))
        self.element(type="post", id=post["id"], center=post["center"], radius=post["radius"],
                     down=True, **self.save_post(post))
        self.mech_sprite(post, post["center"], up, follow=post["id"],
                         downFrame=self.frame(post["sheet"], down))

    def kickback(self, kick):
        self.element(type="sensor", id=kick["id"], center=kick["center"], radius=12.0,
                     **({"kick": kick["speed"]} if "speed" in kick else {}))
        self.mech_sprite(kick, kick["center"], kick["frames"][0], follow=kick["id"])

    def riser(self, r):
        """An obstacle stored under the table, and its pictures: one layer may
        show in both places (the hatch), another only once it is up."""
        solid, opening = r["solid"], r["opening"]
        ox, oy = opening["center"]
        # Either outline may be drawn point by point or be a circle.
        ring = opening.get("points") or [
            [round(ox + opening["radius"] * math.cos(turn), 2),
             round(oy + opening["radius"] * math.sin(turn), 2)]
            for turn in (2.0 * math.pi * i / OPENING_SIDES for i in range(OPENING_SIDES))]
        shape = ({"points": solid["points"]} if "points" in solid
                 else {"center": solid["center"], "radius": solid["radius"]})
        self.element(type="riser", id=r["id"], **shape,
                     opening=ring, seconds=r["seconds"], hold=r["hold"],
                     kick=r["reboundImpulse"],
                     **{key: r[key] for key in ("solidUntilLowerHeightFrac",
                                                "hatchCloseAtLowerHeightFrac") if key in r})
        for name, layer in r["layers"].items():
            sheet = layer["sheet"]
            up = layer["placement"]["up"]
            # The frames it runs through as it rises; a struck one is apart.
            run = [f for f in layer["frames"] if not f.endswith("_hit")]
            more = {"order": -1} if layer["layer"] == "under_ball" else {}
            if layer["placement"]["down"]["scale"] == 0 or run[0].endswith("_hidden"):
                run = run[1:]  # Not there while down: no picture for that.
            else:
                more["downFrame"] = self.frame(sheet, run[0])
            first = self.frame(sheet, run[0])
            if [self.frame(sheet, f) for f in run] != list(range(first, first + len(run))):
                raise SystemExit(f"{r['id']}: the frames of {name} are not in a row")
            hit = [f for f in layer["frames"] if f.endswith("_hit")]
            if hit:
                more["hitFrame"] = self.frame(sheet, hit[0])
                more["hitSeconds"] = self.sheets[sheet]["timing"]["hitHoldMs"] / 1000.0
            more.update(self.layering(layer))
            over = r.get("overhangLayer")
            if over and layer["layer"] != "under_ball":
                # Drawn over the head, frame for frame with it.
                same = self.sheets[over["sheet"]]
                if (same["cellUnits"] != self.sheets[sheet]["cellUnits"]
                        or len(same["frameOrder"]) < len(self.sheets[sheet]["frameOrder"])):
                    raise SystemExit(f"{r['id']}: {over['sheet']} does not match {sheet}")
                more["layers"] = [
                    {"image": self.image(sheet), "zLayer": layer.get("zLayer", 20)},
                    {"image": self.image(over["sheet"]), "zLayer": over["zLayer"]}]
            self.sprite(f"{r['id']}_{name}", sheet, moved(opening["center"], up), frame=first,
                        frames=len(run), scale=up["scale"], angle=up["angle"],
                        follow=r["id"], **more)

    def flippers(self):
        for f in self.layout["flippers"]:
            sheet = self.sheets[f["sheet"]]
            p = f["placement"]
            base, tip = flipper_radii(f)
            # The layout's length runs to the end of the bat; the game's to the
            # middle of its round tip.
            self.element(type="flipper", id=f["id"], button=f["side"], pivot=f["pivot"],
                         length=round(f["length"] - tip, 2), baseRadius=base,
                         tipRadius=tip, restDeg=f["restAngleDeg"],
                         activeDeg=f["activeAngleDeg"], **flipper_speeds(f))
            rest = f["frame"] + "_rest"
            self.sprite(f["id"], f["sheet"], moved(f["pivot"], p),
                        frame=self.frame(f["sheet"], rest), scale=p["scale"],
                        anchor=sheet["pivotsNorm"][rest], angle=p["angle"], follow=f["id"],
                        pressedFrame=self.frame(f["sheet"], f["frame"] + "_flash"))
        self.drain()

    def drain(self):
        """The floor of the drain: the whole opening under the two lower
        flippers, between the walls that end there."""
        walls = self.layout["walls"]
        y = max(w["points"][-1][1] for w in walls if "apron" in w["id"])
        pivots = [f["pivot"][0] for f in self.layout["flippers"]
                  if f["id"] in ("flip_left", "flip_right")]
        middle = sum(pivots) / len(pivots)
        ends = [p[0] for w in walls for p in (w["points"][0], w["points"][-1])
                if p[1] >= y - 4]
        left = max((x for x in ends if x < middle), default=None)
        right = min((x for x in ends if x > middle), default=None)
        if left is None or right is None:
            raise SystemExit("drain: no wall ends on both sides of the opening")
        center, size = [(left + right) / 2, y - 6], [right - left + 24, 24]
        check_drain(walls, middle, self.layout["units"]["ballDiameter"] / 2.0, y, center, size)
        self.element(type="drain", center=center, size=size)

    def ramps(self):
        by_id = {r["id"]: r for r in self.layout["ramps"]}
        holes = {h["id"]: h for h in self.layout.get("holes", [])}
        for r in self.layout["ramps"]:
            if "exitTo" not in r:
                continue
            # It lets out on a wire, or drops the ball into a hole.
            more = {}
            if r["exitTo"] in by_id:
                path = r["path"] + by_id[r["exitTo"]]["path"][1:]
                # The wire keeps its name, for what is its own.
                length = sum(math.dist(a, b) for a, b in zip(r["path"], r["path"][1:]))
                more = {"join": r["exitTo"], "joinAt": round(length, 1)}
            else:
                path = r["path"] + [holes[r["exitTo"]]["center"]]
                more = {"into": r["exitTo"]}
            # The climb ends at the highest point of the ramp.
            top = min(range(len(r["path"])), key=lambda i: r["path"][i][1])
            crest = sum(math.dist(path[i], path[i + 1]) for i in range(top))
            more.update(self.rail_path(r, by_id.get(r["exitTo"])))
            self.element(type="rail", id=r["id"], radius=r["width"] / 2.0, points=path,
                         crest=round(crest, 1), climb=round(RAMP_SHOT ** 2 / (2.0 * crest), 1),
                         minSpeed=140, maxSpeed=900, **more)
        for r in self.layout["ramps"]:
            sheet = self.sheets[r["sheet"]]
            w, h = sheet["cellUnits"]
            self.sprites.append({"id": r["id"], "image": self.image(r["sheet"]),
                                 "x": sheet["anchor"][0], "y": sheet["anchor"][1],
                                 "w": w, "h": h, "layer": 1, "fps": 0,
                                 **self.layering(r)})

    def rail_path(self, ramp, wire):
        """What the design says of the ball's way along a ramp, the wire it
        runs on into and where either lets it go."""
        out = {}
        for key in ("zLayer", "ballZLayer"):
            if key in ramp:
                out[key] = ramp[key]
        rises = ramp.get("pathZ")
        covered = [dict(c) for c in ramp.get("coveredSegments", [])]
        over = ramp.get("exitTransition")
        if "rollbackTransition" in ramp:
            out["rollbackTransition"] = ramp["rollbackTransition"]
        if wire:
            for key in ("zLayer", "ballZLayer"):
                if key in wire:
                    out["join" + key[0].upper() + key[1:]] = wire[key]
            if rises and wire.get("pathZ"):
                # The shared point has a height on each: the ramp's up to
                # the join (joinZ) and the wire's from it.
                out["joinZ"] = rises[-1]
                rises = rises[:-1] + wire["pathZ"]
            else:
                rises = None
            # The wire's points come after the ramp's, whose last is its first.
            base = len(ramp["path"]) - 1
            covered += [{**c, "fromIndex": c["fromIndex"] + base, "toIndex": c["toIndex"] + base}
                        for c in wire.get("coveredSegments", [])]
            if over:
                out["joinTransition"] = over
                start = over.get("handoffTargetStartIndex")
                if start is not None:
                    path = ramp["path"] + wire["path"][1:start + 1]
                    out["joinTo"] = round(
                        sum(math.dist(a, b) for a, b in zip(path, path[1:])), 1)
            if "exitTransition" in wire:
                out["endTransition"] = wire["exitTransition"]
        else:
            if rises:
                rises = rises + rises[-1:]  # And on into the hole.
            if over:
                out["endTransition"] = over
        if rises:
            out["pathZ"] = rises
        if covered:
            out["coveredSegments"] = covered
        return out

    def ball_path(self):
        """The hand-overs that belong to no part: the plunger, the drain and
        the serve."""
        d = self.layout
        out = {}
        if "ballHandling" in d.get("plunger", {}):
            out["plunger"] = d["plunger"]["ballHandling"]
        drain = d.get("drain", {})
        if "transition" in drain:
            out["drain"] = drain["transition"]
        if "ballServe" in d:
            out["ballServe"] = d["ballServe"]
        return out

    def path_names(self):
        """The effect sheets and the sounds the ball's path names."""
        d = self.layout
        sheets, sounds = set(), set()
        named_in([self.ball_path(),
                  [[r.get("exitTransition"), r.get("rollbackTransition")]
                   for r in d.get("ramps", [])],
                  [h.get("ballHandling") for h in d.get("holes", [])]], sheets, sounds)
        for r in d.get("ramps", []):
            landing = (r.get("rollbackTransition") or {}).get("landingSound")
            if landing:
                sounds.add(landing)
        return sheets, sounds

    def over(self):
        self.toys("over_ball")
        above = {"layer": 1}
        # The design's own flasher sizes, if it gives them.
        look = self.layout.get("presentation", {}).get("flasherRendering", {})
        off = look.get("offScale", EFFECTS["flasher_off"])
        lit = look.get("litScale", EFFECTS["flasher_lit"])
        for f in self.layout["flashers"]:
            fx, p = f["sheet"], f["placement"]
            cell = self.sheets[fx]["cellUnits"][0]
            at = moved(f["center"], p)
            # A dome in its own colour where the sheet has one.
            dark, bright = "flasher_off", "flasher_lit"
            own = f.get("frame", "")
            order = self.sheets[fx]["frameOrder"]
            if own.endswith("_off") and own in order and own[:-4] + "_lit" in order:
                dark, bright = own, own[:-4] + "_lit"
            # A dome that stands on the deck, and its light, lie beneath a ball.
            place = f.get("layer", "fx_over_all")
            body, light = ({} if f.get(part, place) == "under_ball" else above
                           for part in ("bodyLayer", "lightLayer"))
            # Beneath the lamps (order below 0), or the dark dome covers its flash.
            self.sprite(f["id"], fx, at, order=-1, frame=self.frame(fx, dark),
                        scale=p["scale"] * off, angle=p["angle"], **body)
            self.lamp(f["id"], fx, bright, at, cell * p["scale"] * lit, **light,
                      tint=self.colors.get(f["color"], [255, 255, 255]))
        # Bursts the rules set off: a spark on a struck bumper, a ring at the lock.
        fx = "flashers_and_fx"
        for b in self.layout["bumpers"]:
            self.sprite("spark_" + b["id"], fx, b["center"], frame=self.frame(fx, "fx_spark_1"),
                        scale=EFFECTS["spark"], hidden=True, loop=False, frames=3, fps=18,
                        **above)
        for h in self.layout["holes"]:
            if h["type"] == "lock_hole":
                self.sprite("jackpot_ring", fx, h["center"],
                            frame=self.frame(fx, "fx_jackpot_ring"), scale=EFFECTS["ring"],
                            hidden=True, loop=False, **above)

    def inserts(self):
        for lamp in self.layout["lamps"]:
            self.lamp(lamp["id"], "inserts", lamp["shape"], lamp["center"], lamp["size"],
                      angle=lamp["angleDeg"], tint=self.colors.get(lamp["color"], TINTS["cyan"]),
                      offAlpha=UNLIT_ALPHA, offShade=UNLIT_SHADE, glow=LIT_GLOW)


def ship_wav(source: Path, target: Path) -> None:
    """Stereo is kept; a file whose two sides are the same ships as mono."""
    with wave.open(str(source), "rb") as w:
        channels, width, rate = w.getnchannels(), w.getsampwidth(), w.getframerate()
        data = w.readframes(w.getnframes())
    if width not in (2, 3) or channels not in (1, 2):
        raise SystemExit(f"{source.name}: expected 16 or 24 bit mono or stereo sound")
    if channels == 2:
        step = width * 2
        frames = range(0, len(data), step)
        if all(data[i:i + width] == data[i + width:i + step] for i in frames):
            data = b"".join(data[i:i + width] for i in frames)
            channels = 1
    # Written afresh, so that no metadata goes along.
    with wave.open(str(target), "wb") as w:
        w.setnchannels(channels)
        w.setsampwidth(width)
        w.setframerate(rate)
        w.writeframes(data)


def table_overrides(layout: dict, policy: dict, shows: list) -> tuple[dict, list]:
    """The shared policy with the table's own coalescing rules, and the shows
    with its other names for events turned into the ones the rules say."""
    own = layout["presentation"]["overlap"]["tableOverrides"]
    other = own.get("eventAliases", {})

    def known(name):
        return other.get(name, name)

    def rename(show):
        return {key: ([known(n) for n in value] if key in ("triggers", "until", "cancelOnEvents")
                      else known(value) if key == "trigger" else value)
                for key, value in show.items()}
    same = policy.get("sameFrameCoalescing", {})
    rules = same.get("rules", []) + [
        {"winner": known(rule["winner"]), "suppresses": [known(n) for n in rule["suppresses"]]}
        for rule in own.get("sameFrameCoalescingTableOverrides", [])]
    return ({**policy, "sameFrameCoalescing": {**same, "rules": rules}},
            [rename(show) for show in shows])


def message_line(table: str, show: str, line: dict) -> dict:
    """The line, or a refusal: a key the game does not read would be a message
    that silently does less than its design says."""
    refused = sorted(set(line) - MESSAGE_KEYS)
    known = REFUSED_MESSAGE_KEYS.get(table, set())
    if set(refused) - known:
        raise SystemExit(f"{show}: message keys the game does not read: "
                         f"{', '.join(sorted(set(refused) - known))}")
    return {key: value for key, value in line.items() if key in MESSAGE_KEYS}


def main() -> int:
    if len(sys.argv) not in (2, 3):
        print(__doc__, file=sys.stderr)
        return 2
    design = Path(sys.argv[1])
    root = Path(__file__).resolve().parents[2]
    builder = Builder(design)
    table = builder.build()
    off = root / "assets_off/tables" / table["id"]  # A table not offered yet stays there.
    home = off if off.is_dir() else root / "assets/tables" / table["id"]
    out = Path(sys.argv[2]) if len(sys.argv) == 3 else home
    out.mkdir(parents=True, exist_ok=True)
    wanted = {name for _, name in builder.files} | {"table.json"}
    for old in out.iterdir():
        if old.name not in wanted:
            old.unlink()
    for source, name in sorted(builder.files):
        if name.endswith(".wav"):
            ship_wav(design / source, out / name)
        else:
            shutil.copyfile(design / source, out / name)
    (out / "table.json").write_text(json.dumps(table, separators=(",", ":")) + "\n")
    size = sum(p.stat().st_size for p in out.iterdir())
    print(f"{out}: {len(wanted)} files, {size / 1e6:.1f} MB, "
          f"{len(table['elements'])} parts, {len(table['lamps'])} lamps")
    return 0


if __name__ == "__main__":
    sys.exit(main())
