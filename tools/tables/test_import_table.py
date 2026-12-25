#!/usr/bin/env python3
"""Checks import_table.py on the two ways a design may name what it draws."""
import math
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent))
import import_table  # noqa: E402


def builder(sheets):
    b = import_table.Builder.__new__(import_table.Builder)
    b.sheets, b.elements, b.sprites = sheets, [], []
    b.files, b.drawn = set(), {}
    b.layout = {"tableId": "abyss_carnival"}
    return b


def sheet(*frames):
    return {"file": "s.png", "frameOrder": list(frames), "columns": len(frames),
            "cellUnits": [10, 10], "pivotsNorm": {}}


def main() -> int:
    for frames in (("drop_up", "drop_hit", "drop_down"), ("up", "hit", "down"),
                   ("melt_up", "melt_hit", "melt_down")):
        b = builder({"drops": sheet(*frames)})
        assert [b.ending("drops", end) for end in ("_up", "_hit", "_down")] == [0, 1, 2]

    # Mechanisms are told apart by "type", and drawn from the sheet and frame
    # they name, whatever their ids.
    b = builder({"mechs": sheet("blade", "flap", "low_down", "low_up", "rest", "fire")})
    place = {"scale": 1.0, "offset": [0, 0], "angle": 0, "closed": 90}
    common = {"sheet": "mechs", "placement": place}
    b.gate({"id": "a", "pivot": [0, 0], "tip": [-10, 5], "frame": "flap", **common})
    b.diverter({"id": "b", "pivot": [0, 0], "length": 30, "activeAngleDeg": 0,
                "frame": "blade", **common})
    b.post({"id": "c", "center": [0, 0], "radius": 5, "frames": ["low_down", "low_up"],
            **common})
    b.kickback({"id": "d", "center": [0, 0], "frames": ["rest", "fire"], **common})
    assert [e["type"] for e in b.elements] == ["oneway", "wall", "post", "sensor"]
    assert [s["frame"] for s in b.sprites] == [1, 0, 3, 4]
    assert b.sprites[1]["angle"] == 90 and b.sprites[2]["downFrame"] == 2
    # The ball's path: a ramp and the wire it runs on into become one rail, and
    # what is said of each goes with its own part of it.
    b = builder({})
    over = {"waypoints": [[0, 90]], "handoffTargetStartIndex": 1}
    rail = b.rail_path(
        {"path": [[0, 0], [0, 100]], "pathZ": [0, 1], "zLayer": 50, "ballZLayer": 55,
         "exitTransition": over},
        {"path": [[0, 100], [0, 150], [0, 180]], "pathZ": [1, 0.5, 0], "zLayer": 30,
         "ballZLayer": 35, "exitTransition": {"durationSec": 0.1},
         "coveredSegments": [{"fromIndex": 0, "toIndex": 1}]})
    assert rail == {"zLayer": 50, "ballZLayer": 55, "joinZLayer": 30, "joinBallZLayer": 35,
                    "joinZ": 1, "pathZ": [0, 1, 0.5, 0], "joinTransition": over, "joinTo": 150.0,
                    "endTransition": {"durationSec": 0.1},
                    "coveredSegments": [{"fromIndex": 1, "toIndex": 2}]}
    assert b.rail_path({"path": [[0, 0], [0, 1]]}, None) == {}
    found, heard = set(), set()
    import_table.named_in({"events": [{"sound": "a", "fx": {"sheet": "s", "frames": ["f"]}}],
                           "travelSound": "b"}, found, heard)
    assert found == {"s"} and heard == {"a", "b"}
    # How a sound was made is not copied into the table, at any depth.
    b = builder({})
    b.layout = {"tableId": "a"}
    made = {"source": "s", "model": "m", "description": "d", "provenanceNote": "p"}
    out = b.sounds({
        "sfx": [{"id": "a", "file": "a.wav", "triggers": ["x"], "gain": 0.5, **made,
                 "layers": [{"file": "b.wav", **made}],
                 "strength": [{"file": "c.wav", **made}]}],
        "voices": [{"id": "v", "file": "v.wav", "triggers": ["y"], **made}],
        "loops": [{"id": "l", "loop": "l.wav", "while": "ball_rolling", **made}],
        "music": [{"id": ident, "file": ident + ".wav", "bpm": 120, **made,
                   "stems": [{"file": ident + "_s.wav", **made}]}
                  for ident in import_table.MUSIC.values()]})

    def keys(value):
        if isinstance(value, dict):
            return set(value).union(*map(keys, value.values()))
        return set().union(*map(keys, value)) if isinstance(value, list) else set()

    assert not keys(out) & set(made)
    assert {"file", "gain", "layers", "strength", "stems", "bpm"} <= keys(out)
    assert ("audio/b.wav", "b.wav") in b.files
    # A ramp may let out on a wire, or into a hole, which the ball drops into
    # where the path ends.
    ramp = {"sheet": "r", "width": 20, "path": [[0, 100], [0, 50]]}
    b = builder({"r": {**sheet("r"), "anchor": [0, 0]}})
    b.layout.update(holes=[{"id": "cup", "center": [10, 20]}], ramps=[
        {"id": "up", "exitTo": "wire", **ramp}, {"id": "jump", "exitTo": "cup", **ramp},
        {"id": "wire", **ramp, "path": [[0, 50], [30, 80]]}])
    b.ramps()
    assert [e["points"] for e in b.elements] == [
        [[0, 100], [0, 50], [30, 80]], [[0, 100], [0, 50], [10, 20]]]
    assert [e.get("into") for e in b.elements] == [None, "cup"]
    assert [e["crest"] for e in b.elements] == [50.0, 50.0]
    # A layer with a pivot of its own stands there, offset and all, by the
    # point of its picture that the layer or else the sheet names; it turns
    # about it from its closed angle. A layer without one stays on the toy.
    place = {"scale": 1.0, "offset": [6, -6], "angle": 0, "closed": 0, "open": 22}
    b = builder({"arm": {**sheet("a"), "pivotNorm": [0.8, 0.2]},
                 "disc": sheet("a"), "own": {**sheet("a"), "pivotNorm": [0.8, 0.2]}})
    common = {"layer": "over_ball", "placement": place}
    b.layout.update(toys=[{"id": "t", "center": [100, 200], "layers": {
        "arm": {"sheet": "arm", "pivot": [140, 160], **common},
        "own": {"sheet": "own", "pivot": [140, 160], "pivotNorm": [0.1, 0.9], **common},
        "disc": {"sheet": "disc", **common}}}])
    b.toys("over_ball")
    assert [(s["pivot"], s["x"], s["y"]) for s in b.sprites] == [
        ([146, 154], 138, 152), ([146, 154], 145, 145), ([106, 194], 101, 189)]
    assert not any("angle" in s for s in b.sprites)
    line = {"title": "A", "tintFlash": True}
    for table in ("abyss_carnival", "molten_sugar_kingdom"):
        try:
            kept = import_table.message_line(table, "s", line)
        except SystemExit:
            assert table == "abyss_carnival"
        else:
            assert table == "molten_sugar_kingdom" and kept == {"title": "A"}
    # A blade that bars the way at rest is there until the rules open it; the
    # others' blades stay away until wanted.
    blade = {"id": "diverter_lava_gate", "pivot": [100, 244], "length": 34.0,
             "restAngleDeg": 32.0, "activeAngleDeg": 108.0, "sheet": "m", "frame": "b",
             "placement": {"closed": 32.0, "open": 108.0, "offset": [0, 0], "scale": 1.0}}
    for ident, angle, down in (("diverter_lava_gate", 32.0, False), ("diverter_other", 108.0, True)):
        b = builder({"m": sheet("b")})
        b.diverter({**blade, "id": ident})
        wall = b.elements[0]
        assert wall["down"] is down, wall
        assert wall["points"][1] == [round(100 + 34 * math.cos(math.radians(angle)), 2),
                                     round(244 + 34 * math.sin(math.radians(angle)), 2)], wall

    # A table's own overlap rules and event names are added to the shared
    # policy, for the tables that ask; the shared one is not changed.
    layout = {"presentation": {"overlap": {"tableOverrides": {
        "eventAliases": {"wizard:lit": "wizard_lit"},
        "sameFrameCoalescingTableOverrides": [
            {"winner": "wizard:lit", "suppresses": ["batch_poured"]}]}}}}
    shared = {"sameFrameCoalescing": {"windowSec": 0.1, "rules": [
        {"winner": "tilt", "suppresses": ["nudge"]}]}}
    shows = [{"trigger": "wizard:lit", "until": ["wizard:lit"]}, {"triggers": ["wizard:lit", "a"]}]
    policy, renamed = import_table.table_overrides(layout, shared, shows)
    assert policy["sameFrameCoalescing"]["rules"][1] == {
        "winner": "wizard_lit", "suppresses": ["batch_poured"]}
    assert len(shared["sameFrameCoalescing"]["rules"]) == 1
    assert renamed == [{"trigger": "wizard_lit", "until": ["wizard_lit"]},
                       {"triggers": ["wizard_lit", "a"]}]
    # The drain spans the whole opening, between whatever walls end there: an
    # apron on one side may face the outer shell on the other.
    b = builder({})
    walls = [{"id": "wall_apron_left", "points": [[76, 830], [322, 956]]},
             {"id": "wall_outer_shell", "points": [[30, 956], [30, 300], [586, 868], [444, 956]]},
             {"id": "wall_plunger_inner", "points": [[76, 956], [76, 300]]}]
    b.layout.update(walls=walls, units={"ballDiameter": 27},
                    flippers=[{"id": "flip_left", "pivot": [280, 868]},
                              {"id": "flip_right", "pivot": [502, 848]},
                              {"id": "flip_upper", "pivot": [90, 470]}])
    b.drain()
    assert b.elements == [{"type": "drain", "center": [383.0, 950], "size": [146, 24]}]
    # A sensor at the apron's end alone leaves the rest of the opening open.
    try:
        import_table.check_drain(walls, 391, 13.5, 956, [322, 950], [24, 24])
    except SystemExit:
        pass
    else:
        raise AssertionError("a drain narrower than the opening was taken")
    print("import_table: ok")
    return 0


if __name__ == "__main__":
    sys.exit(main())
