#!/usr/bin/env python3
"""Builds assets/tables/interface/ from the designer's interface folder.

Usage: import_interface.py <interface-folder> <table-design-folder> [...]

<interface-folder> is tools/art/interface as exported from the art branch;
each table folder is tools/art/tables/<id>, whose export/ holds the pictures
that surround the table. Only what the game draws is copied, and the
surrounds, mostly hidden behind the table, at a smaller size (macOS sips).
A table not offered yet (its folder is under assets_off/) stays there.
"""
import ast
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
SKIN = (["hud_strip", "hud_deck", "hud_deck_side", "hud_panel"]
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


def number(node: ast.expr):
    """A value written out in the design's own build script: numbers, words,
    lists, dictionaries and divisions of numbers, nothing that runs."""
    if isinstance(node, ast.Dict):
        return {number(k): number(v) for k, v in zip(node.keys, node.values)}
    if isinstance(node, (ast.List, ast.Tuple)):
        return [number(v) for v in node.elts]
    if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Div):
        return number(node.left) / number(node.right)
    return ast.literal_eval(node)


def play_specs(interface: Path) -> dict:
    """TABLE_PLAY_SPECS of build_interface.py."""
    for node in ast.parse((interface / "build_interface.py").read_text()).body:
        if isinstance(node, ast.AnnAssign) and getattr(node.target, "id", "") == "TABLE_PLAY_SPECS":
            return number(node.value)
    raise SystemExit("build_interface.py has no TABLE_PLAY_SPECS")


def layouts(ui: dict, interface: Path, tables: list[str]) -> dict:
    """What the game reads of ui.json: the shared screens, and each table's own
    screens and measures. Where launch, pause and the jewels stand in the
    backbox of a screen the design does not list is only in its build script."""
    specs = play_specs(interface)
    skins = {}
    for table in tables:
        skin = ui["tableSkins"][table]
        kept = {k: v for k, v in skin.items() if k.endswith("Norm") or k == "layouts"}
        for key in ("panelTouchControlsNorm", "panelJewelsNorm"):
            kept[key] = specs[table][key]
        skins[table] = kept
    return {"schemaVersion": ui["schemaVersion"], "layouts": ui["layouts"], "tableSkins": skins}


def shrink(source: Path, target: Path) -> None:
    subprocess.run(["sips", "-Z", str(SURROUND_EDGE), str(source), "--out", str(target)],
                   check=True, capture_output=True)
    strip_metadata(target)


def main() -> int:
    if len(sys.argv) < 3:
        print(__doc__, file=sys.stderr)
        return 2
    interface = Path(sys.argv[1])
    root = Path(__file__).resolve().parents[2]
    out = root / "assets/tables/interface"
    off = root / "assets_off/tables/interface"
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)
    # Of ui.json the game reads the screen layouts (and no more than a
    # megabyte of anything).
    ui = json.loads((interface / "ui.json").read_text())
    text = json.dumps(layouts(ui, interface, [Path(t).name for t in sys.argv[2:]]),
                      separators=(",", ":"))
    assert len(text) < 1 << 20, len(text)
    (out / "ui.json").write_text(text)
    for name in SHARED:
        shutil.copyfile(interface / name, out / Path(name).name)
    for table in map(Path, sys.argv[2:]):
        skin = out / table.name
        if (off / table.name).is_dir():
            skin = off / table.name
            shutil.rmtree(skin)
        skin.mkdir()
        if ui["tableSkins"][table.name]["keyLegendNorm"].get("plateAsset"):
            shutil.copyfile(interface / ui["tableSkins"][table.name]["keyLegendNorm"]["plateAsset"],
                            skin / "hud_key_plate.png")
            strip_metadata(skin / "hud_key_plate.png")
        for name in SKIN:
            shutil.copyfile(interface / "export" / table.name / f"{name}.png", skin / f"{name}.png")
        for name in SURROUNDS:
            shrink(table / "export" / f"{name}.png", skin / f"{name}.png")
    files = [p for d in (out, off) for p in d.rglob("*") if p.is_file()]
    print(f"{out}: {len(files)} files, {sum(p.stat().st_size for p in files) / 1e6:.1f} MB")
    return 0


if __name__ == "__main__":
    sys.exit(main())
