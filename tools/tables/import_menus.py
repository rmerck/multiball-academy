#!/usr/bin/env python3
"""Builds assets/tables/menu/ from the designer's interface folder: the shared menus.

Usage: import_menus.py <interface-folder> <tables-art-folder> <table-id> [...]

<interface-folder> is tools/art/interface and <tables-art-folder> is
tools/art/tables, as exported from the art branch. Name the tables the build
has; Flight Academy is always among them. Only what the game draws and plays
is copied, the large pictures smaller (macOS sips), and ui.json is cut down
to one small file for each reference screen.
"""
import json
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from import_interface import strip_metadata  # noqa: E402

# Pictures are kept at this share of the design's size.
SCALE = 2 / 3
# The screens the game shows; the rest of the design is not yet used.
# "table_select" is the same page as "title" (ui.json: unifiedWith) and is not kept twice.
SCREENS = ["title", "title_continue", "table_select_error", "touch_guide", "high_scores", "how_to_play",
           "settings", "pause_menu", "pause_interrupted", "about_scores",
           "about_info", "about_licences", "initials", "game_over_pack", "dialog_confirm",
           "dialog_error", "toast_banner"]
SHEETS = ["hud_jewels", "rank_medals", "anim_focus_corners", "anim_celebration_burst",
          "anim_bulb_glow", "anim_pinball_spin", "menu_fx", "volume_lamps",
          "toggle_track_off", "toggle_track_on", "toggle_knob_off", "toggle_knob_on"]
MUSIC = ["menu_theme_main", "menu_theme_table_select"]
SOUNDS = ["focus_move", "page_turn", "table_switch", "button_confirm", "back_close",
          "toggle_on", "toggle_off", "volume_step", "disabled_bump", "warning_arm",
          "reset_confirmed", "pause_open", "pause_resume", "new_high_score",
          "game_over_curtain", "title_intro", "initials_step", "initials_lock"]
VOICES = ["vo_multiball_academy", "vo_select_table", "vo_play_ball", "vo_new_high_score", "vo_game_over"]
NINE = {"buttons": ["play", "menu", "secondary", "danger"]}


def image_size(path: Path) -> tuple[int, int]:
    data = path.read_bytes()[:24]
    return int.from_bytes(data[16:20], "big"), int.from_bytes(data[20:24], "big")


class Pictures:
    def __init__(self, interface: Path, tables: Path, out: Path):
        self.interface, self.tables, self.out = interface, tables, out
        self.names: set[str] = set()

    def add(self, asset: str, name: str | None = None, scale: float = SCALE) -> str:
        """Copies the picture a design path names and returns the file's name."""
        if asset.startswith("../tables/"):
            source = self.tables / asset[len("../tables/"):]
        else:
            source = self.interface / asset
        name = name or source.name
        if name not in self.names:
            self.names.add(name)
            edge = round(max(image_size(source)) * scale)
            target = self.out / name
            if scale < 1:
                subprocess.run(["sips", "-Z", str(min(edge, 2048)), str(source), "--out",
                                str(target)], check=True, capture_output=True)
            else:
                shutil.copyfile(source, target)
            strip_metadata(target)
        return name


def rounded(values) -> list:
    return [round(float(v), 2) for v in values]


def element(e: dict, pictures: Pictures, cards: set[str]) -> dict | None:
    table = e.get("tableId")
    if e["kind"] == "tab" and table and table not in cards:
        return None
    kind = "rank_label" if "score_rank_" in e["id"] else e["kind"]
    out: dict = {"i": e["id"], "k": kind, "r": rounded(e["drawRectPt"])}
    if "states" in e:
        out["s"] = {state: pictures.add(path) for state, path in e["states"].items()}
    elif e.get("asset") and e["kind"] != "table_card_preview":
        sheet = Path(e["asset"]).stem in SHEETS
        out["a"] = pictures.add(e["asset"], scale=1 if sheet else SCALE)
    elif e.get("asset"):
        out["a"] = pictures.add(e["asset"])
    if "touchRectPt" in e:
        out["h"] = rounded(e["touchRectPt"])
    for key, short in (("keyboardOrder", "o"), ("defaultState", "d"), ("visibleWhen", "v"),
                       ("frameIndex", "f"), ("fitMode", "fit"), ("tableId", "table"),
                       ("dimFactor", "dim"), ("artSlotNorm", "slot"), ("rgba", "rgba"),
                       ("dimAlpha", "veil"), ("voiceOverLabel", "say"), ("stateLabels", "labels"),
                       ("clipRectPt", "clip"), ("stageEdgeFadePt", "fade"),
                       ("xByPageCountPt", "xs"), ("rotationDegPerSec", "spin"),
                       ("innerNorm", "inner"), ("hasBakedBackglassTitle", "baked"),
                       ("depthShadeRgb", "shade"), ("textTemplateSingle", "one"), ("zoneCutoutRectsPt", "cut")):
        if key in e:
            out[short] = e[key]
    if "savedCornerPill" in e:
        out["pill"] = rounded(e["savedCornerPill"]["rectPt"])
    if e.get("buttonHighlightFramesPt"):
        # Lit frames about the buttons that win a touch in a flipper's zone:
        # x, y, w, h, red, green, blue, opacity, line width, corner radius.
        out["frames"] = [rounded(f["rectPt"]) + [*f["colorRgb"], f["opacity"], f["widthPt"],
                                                 f["cornerRadiusPt"]]
                         for f in e["buttonHighlightFramesPt"]]
    if "enabledState" in e:
        # A button that looks and speaks otherwise while it can be pressed.
        on, off = e["enabledState"], e["disabledState"]
        said = lambda s: f'{s["voiceOverLabel"]} {s.get("voiceOverHint", "")}'.strip()
        out["say"], out["sayon"], out["on"] = said(off), said(on), on["textColorRgb"]
    if "voiceOverLabelSingle" in e:
        # What VoiceOver says where there is one table and nothing to switch to.
        out["say1"] = f'{e["voiceOverLabelSingle"]} {e.get("voiceOverHintSingle", "")}'.strip()
    if "voiceOverLabelSingleSaved" in e:
        # The main card: its words go by whether a game is saved, not the page.
        out["say1"] = f'{e["voiceOverLabelSingleFresh"]} {e["voiceOverHintSingleFresh"]}'
        out["saysaved"] = f'{e["voiceOverLabelSingleSaved"]} {e["voiceOverHintSingleSaved"]}'
    if "action" not in e and e["id"].startswith(("initials_slot_", "btn_letter_")):
        # ui.json gives the letter slots and their arrows no action of their own.
        way = {"btn_letter_up_": 1, "btn_letter_down_": -1}.get(e["id"].rstrip("012"), 0)
        out["x"] = {"type": "initials_letter" if way else "initials_slot", "delta": way}
    if "action" in e:
        a = e["action"]
        out["x"] = {k: a[k] for k in ("type", "target", "tableId", "delta", "key", "command",
                                       "result", "url", "fallbackTarget") if k in a}
    out["t"] = [rounded(t["rectPt"]) + [t["font"], t["fontSizePt"], t["align"], int(t["wrap"]),
                                        *t["colorRgb"], t.get("textTemplate") or (i == 0 and e.get("textTemplate"))
                 or t["sampleText"], t["lineHeightPt"]]
                for i, t in enumerate(e["textSlots"])]
    if e.get("textTemplate") == "{desktopKeysBarByTableCount}":
        # The footer's keys, for several tables and for one.
        out["t"][0][-2] = e["desktopKeysBarMultiTable"]
        out["one"] = e["desktopKeysBarSingleTable"]
    if e.get("textTemplate") == "{touchFooterByTableCount}":
        # The same line where there are no keys.
        out["t"][0][-2] = e["touchFooterPlural"]
        out["one"] = e["touchFooterSingle"]
    if "textLine2FromPauseSingle" in e:
        # The second line of How to Play's keys: several tables, then from the
        # pause with one table and with several.
        out["two"] = [e["textLine2MultiTable"], e["textLine2FromPauseSingle"],
                      e["textLine2FromPauseMulti"]]
    return out


def saved_game_words(screen: dict, elements: list) -> None:
    """The error dialog says what the game raises it for: a saved game that
    cannot be read (tableLoadErrorPolicy.fromGameOverOrUnavailableSave)."""
    for out, e in zip(elements, screen["elements"]):
        if e["id"] == "dialog_copy":
            out["t"][0][-2] = e["textSlots"][0]["longestText"]
            out["t"][1][-2] = screen["savedUnavailableBodyMultiTable"]


def one_table(ui: dict, device: str, pages: dict) -> None:
    """Where things stand with one table (ui.json modularTableScaling): the
    main page's card and ribbons, and High Scores and How to Play without
    their tabs. "w" is an element's place then, "wt" its words' places."""
    scaling = ui["modularTableScaling"]
    card = scaling["carousel"]["N_equals_1"]["soloLayoutByDevicePt"][device]
    scores = scaling["tableTabs"]["N_equals_1"]["soloHighScoresByDevicePt"][device]
    howto = scaling["tableTabs"]["N_equals_1"]["soloHowToPlayByDevicePt"][device]
    main_page = {"card_hero": "cardHeroRectPt", "table_meta_bar": "tableMetaBarRectPt",
                 "table_best_score": "tableBestScoreRectPt",
                 "saved_game_badge": "savedGameBadgeRectPt"}
    for name, page in pages.items():
        for e in page["elements"]:
            i = e["i"]
            if name.startswith(("title", "table_select")) and main_page.get(i) in card:
                e["w"] = rounded(card[main_page[i]])
            elif name == "high_scores":
                if i == "high_scores_table_name":
                    e["w"] = rounded(scores["highScoresTableNameRectPt"])
                elif i == "empty_state_label":
                    e["w"] = rounded(scores["emptyStateLabelRectPt"])
                elif i in scores.get("scoreRanks", {}):
                    e["w"] = rounded(scores["scoreRanks"][i]["drawRectPt"])
                elif i in scores["scoreMedals"]:
                    e["w"] = rounded(scores["scoreMedals"][i]["drawRectPt"])
                elif i in scores["scoreRows"]:
                    row = scores["scoreRows"][i]
                    e["w"] = rounded(row["drawRectPt"])
                    e["wt"] = [rounded(r) for r in row["textSlotRectsPt"]]
            elif name == "how_to_play":
                if i == "howto_table_name":
                    e["w"] = rounded(howto["howtoTableNameRectPt"])
                elif i == "page_subtitle":
                    e["w"] = rounded(howto["pageSubtitleRectPt"])
                elif i.startswith("howto_pip_"):
                    e["w"] = rounded([e["r"][0], howto["pagePipsYPt"], e["r"][2], e["r"][3]])
                elif i == "howto_body":
                    e["w"] = rounded(howto["howtoBodyRectPt"])
                    e["wt"] = [e["w"]]


def stems(ui: dict, device: str, pages: dict) -> None:
    """A callout's pointer down to its button, where the design draws one:
    [red, green, blue, the button's top]."""
    for e in ui["menuScreens"][device]["touch_guide"]["elements"]:
        if not e.get("drawConnectorStem"):
            continue
        button = ui["layouts"][device]["controls"][e["targetControlId"]]["touchRectPt"]
        for out in pages["touch_guide"]["elements"]:
            if out["i"] == e["id"]:
                out["stem"] = [*e["connectorColorRgb"], round(button[1], 2)]


def main() -> int:
    if len(sys.argv) < 4:
        print(__doc__, file=sys.stderr)
        return 2
    interface, tables, ids = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3:]
    ui = json.loads((interface / "ui.json").read_text())
    audio = json.loads((interface / "audio/audio.json").read_text())
    out = Path(__file__).resolve().parents[2] / "assets/tables/menu"
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)
    pictures = Pictures(interface, tables, out)
    cards = {"flight_academy", *ids}

    for device, screens in ui["menuScreens"].items():
        compact = {}
        for name in SCREENS:
            screen = screens[name]
            elements = [element(e, pictures, cards) for e in screen["elements"]]
            if bar := screen.get("ipadExternalKeyboardBar"):
                # How to Play's keys on an iPad with a keyboard
                # (howToPlayPolicy.ipadExternalKeyboardRule).
                elements.append(element(bar, pictures, cards))
            if name == "dialog_error":
                saved_game_words(screen, elements)
            compact[name] = {"music": screen.get("music", "none"),
                             "elements": [e for e in elements if e]}
            if "carouselStageRectPt" in screen:
                compact[name]["stage"] = rounded(screen["carouselStageRectPt"])
            if dots := screen.get("modularPageIndicator"):
                compact[name]["dots"] = rounded(
                    [dots["pipSizePt"], dots["pipGapPt"], dots["pipCenterXPt"], dots["pipYPt"],
                     *dots["counterPillRectPt"], dots["counterPillFontSizePt"]])
            if bar := screen.get("modularTabBarSpec"):
                compact[name]["tabs"] = rounded(
                    [*bar["barRectPt"], *bar["stepperPrevRectPt"], *bar["stepperNextRectPt"],
                     *bar["scrollViewportRectPt"], bar["edgeFadeWidthPt"], bar["minTabWidthPt"],
                     bar["tabGapPt"]])
                compact[name]["say"] = [bar["stepperPrevVoiceOver"], bar["stepperNextVoiceOver"]]
        one_table(ui, device, compact)
        stems(ui, device, compact)
        text = json.dumps(compact, separators=(",", ":"))
        assert len(text) < 1 << 20, device
        (out / f"{device}.json").write_text(text)

    catalog = []
    for t in ui["tableCatalog"]["tables"]:
        if t["id"] not in cards:
            continue
        art = pictures.add(t["cardArt"], f"card_{t['id']}.png", 1)
        catalog.append({"id": t["id"], "title": t["title"], "tagline": t["tagline"], "art": art,
                        "wash": ui["tableThemes"][t["id"]]["ambientWashRgb"],
                        "bulbs": [ui["tableThemes"][t["id"]][f"bulbChaseRgb{n}"] for n in "AB"],
                        "theme": [ui["tableThemes"][t["id"]][f"{n}Rgb"]
                                  for n in ("primary", "secondary", "accent")],
                        "ranks": t.get("ranks", [])})

    howto = {}
    for t in sorted(cards):  # The same file on every import.
        if t == "flight_academy":
            pages = ui["howToPlayData"][t]["pages"]
        else:
            pages = json.loads((tables / t / "layout.json").read_text())["howToPlay"]
        # [title, on a touch screen, with a keyboard]
        howto[t] = [[p["title"], p.get("textTouch", p.get("text")),
                     p.get("textDesktop", p.get("text"))] for p in pages]

    for sheet in SHEETS:
        pictures.add(f"export/{sheet}.png", scale=1)
    pictures.add("export/anim_logo_sheen.png", scale=1)
    pictures.add("export/marquee_bar.png")
    for way in ("prev", "next"):
        for state in ("normal", "focused", "pressed", "disabled"):
            pictures.add(f"export/btn_icon_{way}_{state}.png")

    # The still picture iOS shows while the app starts (ui.json iosLaunchScreen).
    launch = Path(__file__).resolve().parents[2] / "packaging/ios/Assets.xcassets/LaunchImage.imageset"
    launch.mkdir(parents=True, exist_ok=True)
    images = []
    for idiom, key in (("iphone", "iphoneAsset"), ("ipad", "ipadAsset")):
        name = Path(ui["iosLaunchScreen"][key]).name
        shutil.copyfile(interface / ui["iosLaunchScreen"][key], launch / name)
        strip_metadata(launch / name)
        # The game draws it too, until its menus are in.
        shutil.copyfile(launch / name, out / name)
        images.append({"idiom": idiom, "filename": name, "scale": "1x"})
    (launch / "Contents.json").write_text(json.dumps(
        {"images": images, "info": {"author": "xcode", "version": 1}}, indent=2) + "\n")

    slices = {}
    for family in (ui["menuAssets"]["buttons"], {"tab": ui["menuAssets"]["tabs"]},
                   ui["menuAssets"]["cabinets"], ui["menuAssets"]["banners"]):
        for spec in family.values():
            if spec.get("renderMode") != "nine_slice":
                continue
            files = [v for v in spec.values() if isinstance(v, str) and v.startswith("export/")]
            for path in files:
                name = Path(path).name
                if name in pictures.names:
                    width, _ = image_size(out / name)
                    k = width / spec["sourceSizePx"][0]
                    slices[name] = rounded(v * k for v in spec["nineSliceInsetsPx"])

    sounds = {}

    def clip(entry: dict, files: list[str]) -> dict:
        for f in files:
            shutil.copyfile(interface / "audio" / f, out / f)
        kept = {"files": files, "gain": entry.get("gain", 1.0)}
        for key in ("pan", "priority", "pitchJitter", "minIntervalSec"):
            if key in entry:
                kept[key] = entry[key]
        if "duckMusic" in entry:
            kept["duck"] = entry["duckMusic"]
        return kept

    for entry in audio["sfx"] + audio["loops"]:
        if entry["id"] in SOUNDS or entry["id"] == "loading_spin":
            files = entry.get("takes") or [entry.get("file") or entry["loop"]]
            sounds[entry["id"]] = clip(entry, files)
    for entry in audio["music"]:
        if entry["id"] in MUSIC:
            sounds[entry["id"]] = clip(entry, [entry["file"]])
            sounds[entry["id"]]["loop"] = [entry["loopStartSample"], entry["loopEndSample"]]
    for entry in audio["voices"]:
        wanted = entry["id"] in VOICES or (
            entry["id"].startswith("vo_table_")
            and entry["triggers"][0].split(":")[1] in cards)
        if wanted:
            key = entry["id"]
            if key.startswith("vo_table_"):
                key = "vo_table_" + entry["triggers"][0].split(":")[1]
            sounds[key] = clip(entry, entry.get("takes") or [entry["file"]])

    (out / "menu.json").write_text(json.dumps(
        {"tables": catalog, "howTo": howto, "slices": slices, "sounds": sounds},
        separators=(",", ":")))
    files = [p for p in out.iterdir() if p.is_file()]
    print(f"{out}: {len(files)} files, {sum(p.stat().st_size for p in files) / 1e6:.1f} MB")
    return 0


if __name__ == "__main__":
    sys.exit(main())
