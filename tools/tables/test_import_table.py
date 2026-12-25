#!/usr/bin/env python3
"""Checks import_table.py on the two ways a design may name what it draws."""
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent))
import import_table  # noqa: E402


def builder(sheets):
    b = import_table.Builder.__new__(import_table.Builder)
    b.sheets, b.elements, b.sprites = sheets, [], []
    b.files, b.drawn = set(), {}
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
    # Every take of a loop is copied, not only the first.
    b = builder({})
    music = [{"id": ident, "file": ident + ".wav"} for ident in import_table.MUSIC.values()]
    out = b.sounds({"music": music,
                    "loops": [{"loop": "r1.wav", "takes": ["r1.wav", "r2.wav"], "while": "x"}]})
    assert {"r1.wav", "r2.wav"} <= {name for _, name in b.files}
    assert out[0]["takes"] == ["r1.wav", "r2.wav"]

    print("import_table: ok")
    return 0


if __name__ == "__main__":
    sys.exit(main())
