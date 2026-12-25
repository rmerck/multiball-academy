#!/usr/bin/env python3
"""
12-Screen Engine-Parity Gameplay Preview Renderer for Molten Sugar Kingdom (720 x 960, 3:4).
- Reads layouts, score panel windows, text positions/sizes/colors, Mac key plate placement,
  and control artwork paths strictly from the single source of truth:
  `tools/art/interface/ui.json` -> `tableSkins["molten_sugar_kingdom"]["layouts"]`.
- Composites ALL 12 device mid-game gameplay previews into
  `tools/art/tables/molten_sugar_kingdom/previews/preview_gameplay_<device>.png`
  strictly from exported files placed by `ui.json`.
"""

import argparse
import json
import sys
from pathlib import Path
from PIL import Image

HERE = Path(__file__).resolve().parent
IFACE_DIR = HERE.parent.parent / "interface"
IFACE_EXPORT = IFACE_DIR / "export"
SKIN_EXPORT = IFACE_EXPORT / "molten_sugar_kingdom"
PREVIEWS_DIR = HERE / "previews"

SURROUND_BY_DEVICE = {
    "iphone_se":         "surround_iphone.png",
    "iphone_15":         "surround_iphone.png",
    "iphone_16_pro":     "surround_iphone.png",
    "iphone_16_pro_max": "surround_iphone.png",
    "iphone_duo_outer":  "surround_iphone.png",
    "iphone_duo_inner":  "surround_ipad_landscape.png",
    "ipad_11_portrait":  "surround_ipad.png",
    "ipad_11_landscape": "surround_ipad_landscape.png",
    "ipad_13_portrait":  "surround_ipad.png",
    "ipad_13_landscape": "surround_ipad_landscape.png",
    "ipad_split_view":   "surround_ipad.png",
    "desktop_mac_linux": "surround_mac.png",
}


def load_shared_fonts():
    meta = json.loads((IFACE_EXPORT / "glyphs_metrics.json").read_text(encoding="utf-8"))["fonts"]
    loaded = {}
    for fk in ("score_gold", "arcade_cyan", "body_ice"):
        if fk not in meta:
            continue
        fm = meta[fk]
        atlas = Image.open(IFACE_EXPORT / fm["file"]).convert("RGBA")
        gmap = {
            ch: (atlas.crop((g["x"], g["y"], g["x"] + g["w"], g["y"] + g["h"])), g["yOffset"], g["advance"])
            for ch, g in fm["glyphs"].items()
        }
        loaded[fk] = (fm["lineHeight"], fm["spaceAdvance"], gmap)
    return loaded


def load_molten_assets():
    jw_atlas = Image.open(IFACE_EXPORT / "hud_jewels.png").convert("RGBA")
    assets = {
        "hud_strip": Image.open(SKIN_EXPORT / "hud_strip.png").convert("RGBA"),
        "hud_deck": Image.open(SKIN_EXPORT / "hud_deck.png").convert("RGBA"),
        "hud_panel": Image.open(SKIN_EXPORT / "hud_panel.png").convert("RGBA"),
        "hud_jewels": [jw_atlas.crop((i * 128, 0, (i + 1) * 128, 128)) for i in range(6)],
    }
    for cname in ("flip_left", "flip_right", "launch", "nudge_left", "nudge_right", "pause"):
        assets[f"ctrl_{cname}_normal"] = Image.open(SKIN_EXPORT / f"ctrl_{cname}_normal.png").convert("RGBA")
        assets[f"ctrl_{cname}_pressed"] = Image.open(SKIN_EXPORT / f"ctrl_{cname}_pressed.png").convert("RGBA")
    return assets


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--masters-dir", default=None, help="Unused when rendering from ui.json exports (kept for CLI parity)")
    ap.parse_args()

    if str(IFACE_DIR) not in sys.path:
        sys.path.insert(0, str(IFACE_DIR))
    from build_interface import render_gameplay_from_spec, save_stripped_png

    ui_doc = json.loads((IFACE_DIR / "ui.json").read_text(encoding="utf-8"))
    layouts = ui_doc["tableSkins"]["molten_sugar_kingdom"]["layouts"]
    fonts = load_shared_fonts()
    assets = load_molten_assets()
    table_mid = Image.open(HERE / "preview_midgame_up.png").convert("RGBA")

    sur_cache = {}
    PREVIEWS_DIR.mkdir(parents=True, exist_ok=True)
    for dev, sur_f in SURROUND_BY_DEVICE.items():
        if sur_f not in sur_cache:
            sur_cache[sur_f] = Image.open(HERE / "export" / sur_f).convert("RGB")
        im = render_gameplay_from_spec(
            layouts[dev], assets, fonts, table_mid, sur_cache[sur_f],
            playfield_drop_shadow=False,
        )
        save_stripped_png(im, PREVIEWS_DIR / f"preview_gameplay_{dev}.png")
    print(f"Rendered ALL {len(SURROUND_BY_DEVICE)} Molten Sugar Kingdom previews strictly from tools/art/interface/ui.json!")


if __name__ == "__main__":
    main()
