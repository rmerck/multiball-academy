#!/usr/bin/env python3
"""Builds assets/tables/interface/ from the designer's interface folder.

Usage: import_interface.py <interface-folder> <table-design-folder> [...]

<interface-folder> is tools/art/interface as exported from the art branch;
each table folder is tools/art/tables/<id>, whose export/ holds the pictures
that surround the table. Only what the game draws is copied, and the
surrounds, mostly hidden behind the table, at a smaller size (macOS sips).
"""
import json
import shutil
import struct
import subprocess
import sys
from pathlib import Path

SHARED = ["export/glyphs_metrics.json", "export/glyphs_score.png",
          "export/glyphs_arcade.png", "export/hud_jewels.png",
          # The way from the menu to a table: the loading curtain.
          "export/glyphs_body.png", "export/anim_transition_wing_left.png",
          "export/anim_transition_wing_right.png", "export/anim_pinball_spin.png",
          "export/menu_fx.png", "audio/sfx_play_start.wav",
          "audio/sfx_transition_curtain.wav", "audio/sfx_error_alert.wav"]
SKIN = (["hud_strip", "hud_deck", "hud_panel"]
        + [f"ctrl_{c}_{s}" for c in ("flip_left", "flip_right", "launch", "nudge_left",
                                     "nudge_right", "pause") for s in ("normal", "pressed")])
SURROUNDS = ["surround_iphone", "surround_ipad", "surround_ipad_landscape", "surround_mac"]


# The longest side of a surround, in pixels.
SURROUND_EDGE = 1600


def strip_metadata(path: Path) -> None:
    """Keeps only the chunks that make up the picture."""
    data = path.read_bytes()
    out, at = [data[:8]], 8
    while at < len(data):
        length = struct.unpack(">I", data[at:at + 4])[0]
        if data[at + 4:at + 8] in (b"IHDR", b"PLTE", b"tRNS", b"IDAT", b"IEND"):
            out.append(data[at:at + 12 + length])
        at += 12 + length
    path.write_bytes(b"".join(out))


def shrink(source: Path, target: Path) -> None:
    subprocess.run(["sips", "-Z", str(SURROUND_EDGE), str(source), "--out", str(target)],
                   check=True, capture_output=True)
    strip_metadata(target)


def main() -> int:
    if len(sys.argv) < 3:
        print(__doc__, file=sys.stderr)
        return 2
    interface = Path(sys.argv[1])
    out = Path(__file__).resolve().parents[2] / "assets/tables/interface"
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)
    # Of ui.json the game reads the screen layouts (and no more than a
    # megabyte of anything).
    ui = json.loads((interface / "ui.json").read_text())
    (out / "ui.json").write_text(json.dumps(
        {key: ui[key] for key in ("schemaVersion", "layouts", "tableSkins")},
        separators=(",", ":")))
    for name in SHARED:
        shutil.copyfile(interface / name, out / Path(name).name)
    for table in map(Path, sys.argv[2:]):
        skin = out / table.name
        skin.mkdir()
        for name in SKIN:
            shutil.copyfile(interface / "export" / table.name / f"{name}.png", skin / f"{name}.png")
        for name in SURROUNDS:
            shrink(table / "export" / f"{name}.png", skin / f"{name}.png")
    files = [p for p in out.rglob("*") if p.is_file()]
    print(f"{out}: {len(files)} files, {sum(p.stat().st_size for p in files) / 1e6:.1f} MB")
    return 0


if __name__ == "__main__":
    sys.exit(main())
