#!/usr/bin/env python3
"""
Voltage Fang Festival (`neon_monster_jam`) — 100% Original "BUILD THE MONSTER BAND"
Concert Ruleset, Synchronized 4-Stem Music Progression, Last-Ball Encore Chant,
120 Hz Zero-Popup LED Status Board Presentation, High-Contrast Concert Lighting,
and Complete Show Choreography (148 BPM beat grid: 0.405 s / 0.811 s / 1.622 s).

Imported by `make_layout_guide.py` to populate:
  - `layout.json["presentation"]` (`show_overlap_policy.json` v2.8, zero playfield popups,
    11 executable 120 Hz rock-concert `boardAnimations`)
  - `layout.json["rules"]` (Build The Monster Band 4-stem live progression, Full Band
    Multiball Sequential Band Solo Relay, Crowd Hype Duel 24 s Tug-of-War Multiball,
    Pyro Stage Rig 0.36 s / 18 s 3-Hit Curtain Blast, Volume Knob Soundcheck Spinner
    Skill Shot, Shuffled 5-Perk Backstage Rider Bag, 4-Ball 45 s Jumping-Spotlight
    Headliner Encore Finale, Once-Per-Game Last-Ball Encore Chant, all per-ball/tilt/
    drain/save-resume endings, and 63-lamp `lampStates`)
  - `layout.json["momentValues"]`, `layout.json["moments"]`, `layout.json["quietOnPurpose"]`
  - `layout.json["messages"]` (100% unified with LED Status Board shows, ZERO hardcoded numbers)
  - `layout.json["howToPlay"]` (6 ALL-CAPS pages, unified `"N/6  TITLE"` format with touch/desktop split on Page 1)
  - `layout.json["shows"]` (ZERO playfield popups, ZERO truncated stripBadges, ZERO >20 char lines)
"""

ALL_FLASHERS = [
    "flasher_roof_left", "flasher_kaiju_top", "flasher_vinyl_top",
    "flasher_amp_left", "flasher_vuk_right", "flasher_solo_left",
    "flasher_scoop_r", "flasher_eq_crown", "flasher_sling_r",
]

# Non-arrow stage perimeter & EQ groups so live gameplay shot arrows (`group:shot_arrows`)
# remain 100% readable throughout multiballs, solos, recruits, and big celebrations!
STAGE_PERIMETER_LAMPS = [
    "group:eq_left", "group:eq_right", "group:locks",
    "group:stage_lights", "group:plunger_chase", "group:amp_skill",
]


def build_board_animations() -> dict:
    """
    11 executable 120 Hz Rock-Concert LED Status Board scenes (`show_overlap_policy.json` v2.8),
    using ONLY Voltage Fang Festival's GPU-resident sprite sheets (`export/sheets.json`).
    Mirrored identically at `presentation.boardAnimations` and `presentation.hudChoreography.boardAnimations`.
    """
    # 1. eq_spectrum_wave — true bottom-grounded 7-band studio equalizer (cycleSec 1.08 s):
    # Each of the 7 vertical columns uses two vertically locked `inserts:eq_bar` segments
    # (`scale=0.49`, `step_y=0.395`, `blend="alpha"`) so every column stays razor-crisp with dark
    # separation channels while its bottom edge always extends past `y=1.0` and clips flush to the
    # window floor — only the top audio peaks rise and fall across all 7 frequency bands!
    cyc_eq = 1.08
    eq_scale = 0.49
    eq_half_h = 0.4338 * eq_scale
    eq_step_y = 0.395
    eq_profiles = [
        ("eq_col_1", 0.14, "cyan",    [(0.00, 0.25), (0.27, 0.74), (0.54, 0.21), (0.81, 0.68), (1.08, 0.25)]),
        ("eq_col_2", 0.26, "magenta", [(0.00, 0.62), (0.27, 0.21), (0.54, 0.76), (0.81, 0.31), (1.08, 0.62)]),
        ("eq_col_3", 0.38, "yellow",  [(0.00, 0.38), (0.22, 0.19), (0.54, 0.70), (0.86, 0.25), (1.08, 0.38)]),
        ("eq_col_4", 0.50, "purple",  [(0.00, 0.78), (0.32, 0.29), (0.60, 0.19), (0.88, 0.74), (1.08, 0.78)]),
        ("eq_col_5", 0.62, "blue",    [(0.00, 0.23), (0.30, 0.78), (0.62, 0.34), (0.90, 0.21), (1.08, 0.23)]),
        ("eq_col_6", 0.74, "cyan",    [(0.00, 0.70), (0.24, 0.36), (0.50, 0.21), (0.78, 0.78), (1.08, 0.70)]),
        ("eq_col_7", 0.86, "magenta", [(0.00, 0.46), (0.27, 0.78), (0.54, 0.38), (0.81, 0.19), (1.08, 0.46)]),
    ]
    eq_sprites = [
        {
            "id": "eq_floor_glow_left",
            "sheet": "flashers_and_fx",
            "frames": ["fx_comet_trail"],
            "frameRateHz": 0.0,
            "sizeMode": "window_height",
            "blend": "additive",
            "zOrder": 0,
            "x": [[0.0, 0.32], [cyc_eq, 0.32]],
            "y": [[0.0, 0.98], [cyc_eq, 0.98]],
            "scale": [[0.0, 0.95], [0.54, 1.05], [cyc_eq, 0.95]],
            "rotateDeg": [[0.0, 90.0], [cyc_eq, 90.0]],
            "alpha": [[0.0, 0.22], [0.54, 0.34], [cyc_eq, 0.22]],
            "tint": "cyan",
            "ease": "easeInOutSine",
        },
        {
            "id": "eq_floor_glow_right",
            "sheet": "flashers_and_fx",
            "frames": ["fx_comet_trail"],
            "frameRateHz": 0.0,
            "sizeMode": "window_height",
            "blend": "additive",
            "zOrder": 0,
            "x": [[0.0, 0.68], [cyc_eq, 0.68]],
            "y": [[0.0, 0.98], [cyc_eq, 0.98]],
            "scale": [[0.0, 0.95], [0.54, 1.05], [cyc_eq, 0.95]],
            "rotateDeg": [[0.0, -90.0], [cyc_eq, -90.0]],
            "alpha": [[0.0, 0.22], [0.54, 0.34], [cyc_eq, 0.22]],
            "tint": "magenta",
            "ease": "easeInOutSine",
        },
    ]
    for cid, cx, col, prof in eq_profiles:
        y_top = [[t, round(top_y + eq_half_h, 3)] for t, top_y in prof]
        y_bot = [[t, round(top_y + eq_half_h + eq_step_y, 3)] for t, top_y in prof]
        a_k = [[t, round(0.96 - 0.26 * ((top_y - 0.19) / 0.59), 2)] for t, top_y in prof]
        eq_sprites.append({
            "id": f"{cid}_base",
            "sheet": "inserts",
            "frames": ["eq_bar"],
            "frameRateHz": 0.0,
            "sizeMode": "window_height",
            "blend": "alpha",
            "zOrder": 2,
            "x": [[0.0, cx], [cyc_eq, cx]],
            "y": y_bot,
            "scale": [[0.0, eq_scale], [cyc_eq, eq_scale]],
            "rotateDeg": [[0.0, 90.0], [cyc_eq, 90.0]],
            "alpha": a_k,
            "tint": col,
            "ease": "easeInOutSine",
        })
        eq_sprites.append({
            "id": cid,
            "sheet": "inserts",
            "frames": ["eq_bar"],
            "frameRateHz": 0.0,
            "sizeMode": "window_height",
            "blend": "alpha",
            "zOrder": 3,
            "x": [[0.0, cx], [cyc_eq, cx]],
            "y": y_top,
            "scale": [[0.0, eq_scale], [cyc_eq, eq_scale]],
            "rotateDeg": [[0.0, 90.0], [cyc_eq, 90.0]],
            "alpha": a_k,
            "tint": col,
            "ease": "easeInOutSine",
        })

    return {
        "eq_spectrum_wave": {
            "target": {"widePanel": "window1", "portraitStrip": "none"},
            "layering": "behind_text",
            "textBehavior": {
                "mode": "stay_readable_above",
                "textStartSec": 0.0,
                "widePanelAlpha": 1.0,
                "portraitStripAlpha": 1.0,
                "darkenCenterScrimAlpha": 0.44,
            },
            "loop": True,
            "cycleSec": 1.08,
            "portraitStripEnabled": False,
            "portraitStripScaleMul": 0.88,
            "reduceMotion": {
                "mode": "calm_static_fade",
                "sampleAtSec": 0.24,
                "alphaScale": 0.45,
                "fadeInSec": 0.16,
                "fadeOutSec": 0.16,
            },
            "sprites": eq_sprites,
        },
        "band_bass_groove": {
            "target": {"widePanel": "window1", "portraitStrip": "none"},
            "layering": "flanking_text",
            "textBehavior": {
                "mode": "stay_readable_above",
                "textStartSec": 0.0,
                "widePanelAlpha": 1.0,
                "portraitStripAlpha": 1.0,
                "darkenCenterScrimAlpha": 0.42,
            },
            "loop": True,
            "cycleSec": 0.77,
            "portraitStripEnabled": False,
            "portraitStripScaleMul": 0.84,
            "reduceMotion": {
                "mode": "calm_static_fade",
                "sampleAtSec": 0.28,
                "alphaScale": 0.48,
                "fadeInSec": 0.16,
                "fadeOutSec": 0.16,
            },
            "sprites": [
                {
                    "id": "bass_sub_wave_crimson",
                    "sheet": "flashers_and_fx",
                    "frames": ["fx_ripple"],
                    "frameRateHz": 0.0,
                    "sizeMode": "window_height",
                    "blend": "additive",
                    "zOrder": 1,
                    "x": [[0.0, 0.22], [0.77, 0.90]],
                    "y": [[0.0, 0.52], [0.77, 0.52]],
                    "scale": [[0.0, 0.36], [0.77, 1.04]],
                    "rotateDeg": [[0.0, 0.0], [0.77, 45.0]],
                    "alpha": [[0.0, 0.0], [0.18, 0.84], [0.62, 0.54], [0.77, 0.0]],
                    "tint": "crimson",
                    "ease": "easeOutQuad",
                },
                {
                    "id": "bass_sub_wave_purple",
                    "sheet": "flashers_and_fx",
                    "frames": ["fx_ripple"],
                    "frameRateHz": 0.0,
                    "sizeMode": "window_height",
                    "blend": "additive",
                    "zOrder": 2,
                    "x": [[0.0, 0.56], [0.38, 0.92], [0.39, 0.22], [0.77, 0.56]],
                    "y": [[0.0, 0.52], [0.77, 0.52]],
                    "scale": [[0.0, 0.70], [0.38, 1.06], [0.39, 0.34], [0.77, 0.70]],
                    "rotateDeg": [[0.0, 0.0], [0.77, -45.0]],
                    "alpha": [[0.0, 0.70], [0.36, 0.0], [0.40, 0.0], [0.56, 0.80], [0.77, 0.70]],
                    "tint": "purple",
                    "ease": "linear",
                },
                {
                    "id": "bass_vinyl_platter",
                    "sheet": "toy_vinyl_platter",
                    "frames": ["platter"],
                    "frameRateHz": 0.0,
                    "sizeMode": "window_height",
                    "blend": "alpha",
                    "zOrder": 3,
                    "x": [[0.0, 0.16], [0.77, 0.16]],
                    "y": [[0.0, 0.54], [0.77, 0.54]],
                    "scale": [[0.0, 0.78], [0.385, 0.84], [0.77, 0.78]],
                    "rotateDeg": [[0.0, 0.0], [0.77, 360.0]],
                    "alpha": [[0.0, 0.94], [0.77, 0.94]],
                    "tint": None,
                    "ease": "linear",
                },
                {
                    "id": "bass_right_eq_meter",
                    "sheet": "inserts",
                    "frames": ["eq_bar"],
                    "frameRateHz": 0.0,
                    "sizeMode": "window_height",
                    "blend": "additive",
                    "zOrder": 2,
                    "x": [[0.0, 0.88], [0.77, 0.88]],
                    "y": [[0.0, 0.78], [0.385, 0.54], [0.77, 0.78]],
                    "scale": [[0.0, 0.42], [0.385, 0.62], [0.77, 0.42]],
                    "rotateDeg": [[0.0, 90.0], [0.77, 90.0]],
                    "alpha": [[0.0, 0.55], [0.385, 0.92], [0.77, 0.55]],
                    "tint": "magenta",
                    "ease": "easeInOutSine",
                },
            ],
        },
        "band_guitar_shred": {
            "target": {"widePanel": "window1", "portraitStrip": "none"},
            "layering": "flanking_text",
            "textBehavior": {
                "mode": "stay_readable_above",
                "textStartSec": 0.0,
                "widePanelAlpha": 1.0,
                "portraitStripAlpha": 1.0,
                "darkenCenterScrimAlpha": 0.44,
            },
            "loop": True,
            "cycleSec": 1.00,
            "portraitStripEnabled": False,
            "portraitStripScaleMul": 0.84,
            "reduceMotion": {
                "mode": "calm_static_fade",
                "sampleAtSec": 0.35,
                "alphaScale": 0.48,
                "fadeInSec": 0.16,
                "fadeOutSec": 0.16,
            },
            "sprites": [
                {
                    "id": "guitar_comet_streak",
                    "sheet": "flashers_and_fx",
                    "frames": ["fx_comet_trail"],
                    "frameRateHz": 0.0,
                    "sizeMode": "window_height",
                    "blend": "additive",
                    "zOrder": 2,
                    "x": [[0.0, 0.22], [1.0, 0.96]],
                    "y": [[0.0, 0.44], [0.50, 0.38], [1.0, 0.44]],
                    "scale": [[0.0, 0.54], [0.45, 0.92], [1.0, 0.52]],
                    "rotateDeg": [[0.0, -90.0], [1.0, -90.0]],
                    "alpha": [[0.0, 0.0], [0.18, 0.90], [0.76, 0.72], [1.0, 0.0]],
                    "tint": "cyan",
                    "ease": "easeOutCubic",
                },
                {
                    "id": "guitar_spin_pick_hi",
                    "sheet": "inserts",
                    "frames": ["pick"],
                    "frameRateHz": 0.0,
                    "sizeMode": "window_height",
                    "blend": "additive",
                    "zOrder": 3,
                    "x": [[0.0, 0.24], [1.0, 0.94]],
                    "y": [[0.0, 0.44], [0.50, 0.34], [1.0, 0.46]],
                    "scale": [[0.0, 0.32], [0.45, 0.46], [1.0, 0.30]],
                    "rotateDeg": [[0.0, 0.0], [1.0, 540.0]],
                    "alpha": [[0.0, 0.0], [0.15, 0.95], [0.82, 0.85], [1.0, 0.0]],
                    "tint": "cyan",
                    "ease": "linear",
                },
                {
                    "id": "guitar_spin_pick_lo",
                    "sheet": "inserts",
                    "frames": ["pick"],
                    "frameRateHz": 0.0,
                    "sizeMode": "window_height",
                    "blend": "additive",
                    "zOrder": 2,
                    "x": [[0.0, 0.58], [0.48, 0.94], [0.50, 0.24], [1.0, 0.58]],
                    "y": [[0.0, 0.72], [0.48, 0.66], [0.50, 0.74], [1.0, 0.72]],
                    "scale": [[0.0, 0.36], [1.0, 0.36]],
                    "rotateDeg": [[0.0, 180.0], [1.0, 720.0]],
                    "alpha": [[0.0, 0.78], [0.45, 0.0], [0.52, 0.0], [0.68, 0.82], [1.0, 0.78]],
                    "tint": "blue",
                    "ease": "linear",
                },
                {
                    "id": "guitar_blue_character",
                    "sheet": "char_blue_guitarist",
                    "frames": ["idle", "encore_cheer"],
                    "frameRateHz": 4.0,
                    "sizeMode": "window_height",
                    "blend": "alpha",
                    "zOrder": 4,
                    "x": [[0.0, 0.15], [0.50, 0.17], [1.0, 0.15]],
                    "y": [[0.0, 0.56], [0.25, 0.46], [0.50, 0.56], [0.75, 0.46], [1.0, 0.56]],
                    "scale": [[0.0, 0.84], [0.25, 0.90], [0.50, 0.84], [0.75, 0.90], [1.0, 0.84]],
                    "rotateDeg": [[0.0, -5.0], [0.25, 6.0], [0.50, -5.0], [0.75, 6.0], [1.0, -5.0]],
                    "alpha": [[0.0, 0.96], [1.0, 0.96]],
                    "tint": None,
                    "ease": "easeInOutSine",
                },
            ],
        },
        "band_drums_thunder": {
            "target": {"widePanel": "window1", "portraitStrip": "none"},
            "layering": "flanking_text",
            "textBehavior": {
                "mode": "stay_readable_above",
                "textStartSec": 0.0,
                "widePanelAlpha": 1.0,
                "portraitStripAlpha": 1.0,
                "darkenCenterScrimAlpha": 0.44,
            },
            "loop": True,
            "cycleSec": 0.80,
            "portraitStripEnabled": False,
            "portraitStripScaleMul": 0.84,
            "reduceMotion": {
                "mode": "calm_static_fade",
                "sampleAtSec": 0.20,
                "alphaScale": 0.48,
                "fadeInSec": 0.16,
                "fadeOutSec": 0.16,
            },
            "sprites": [
                {
                    "id": "drums_yellow_character",
                    "sheet": "char_yellow_drummer",
                    "frames": ["idle", "encore_cheer"],
                    "frameRateHz": 5.0,
                    "sizeMode": "window_height",
                    "blend": "alpha",
                    "zOrder": 4,
                    "x": [[0.0, 0.15], [0.80, 0.15]],
                    "y": [[0.0, 0.56], [0.20, 0.46], [0.40, 0.56], [0.60, 0.46], [0.80, 0.56]],
                    "scale": [[0.0, 0.84], [0.20, 0.90], [0.40, 0.84], [0.60, 0.90], [0.80, 0.84]],
                    "rotateDeg": [[0.0, -4.0], [0.20, 5.0], [0.40, -4.0], [0.60, 5.0], [0.80, -4.0]],
                    "alpha": [[0.0, 0.96], [0.80, 0.96]],
                    "tint": None,
                    "ease": "easeInOutSine",
                },
                {
                    "id": "drums_flank_bumper_main",
                    "sheet": "bumper_drums",
                    "frames": ["yellow_hit", "red_hit"],
                    "frameRateHz": 5.0,
                    "sizeMode": "window_height",
                    "blend": "alpha",
                    "zOrder": 3,
                    "x": [[0.0, 0.86], [0.80, 0.86]],
                    "y": [[0.0, 0.50], [0.80, 0.50]],
                    "scale": [[0.0, 0.56], [0.20, 0.70], [0.40, 0.56], [0.60, 0.70], [0.80, 0.56]],
                    "rotateDeg": [[0.0, 0.0], [0.40, 14.0], [0.80, 0.0]],
                    "alpha": [[0.0, 0.94], [0.80, 0.94]],
                    "tint": None,
                    "ease": "easeOutQuad",
                },
                {
                    "id": "drums_flank_bumper_accent",
                    "sheet": "bumper_drums",
                    "frames": ["red_hit", "yellow_hit"],
                    "frameRateHz": 5.0,
                    "sizeMode": "window_height",
                    "blend": "alpha",
                    "zOrder": 2,
                    "x": [[0.0, 0.77], [0.80, 0.77]],
                    "y": [[0.0, 0.76], [0.80, 0.76]],
                    "scale": [[0.0, 0.42], [0.40, 0.54], [0.80, 0.42]],
                    "rotateDeg": [[0.0, 0.0], [0.80, 0.0]],
                    "alpha": [[0.0, 0.86], [0.80, 0.86]],
                    "tint": None,
                    "ease": "easeOutQuad",
                },
                {
                    "id": "drums_cymbal_burst_left",
                    "sheet": "flashers_and_fx",
                    "frames": ["fx_spark_1"],
                    "frameRateHz": 0.0,
                    "sizeMode": "window_height",
                    "blend": "additive",
                    "zOrder": 5,
                    "x": [[0.0, 0.27], [0.80, 0.27]],
                    "y": [[0.0, 0.26], [0.80, 0.26]],
                    "scale": [[0.0, 0.34], [0.22, 0.76], [0.52, 0.30], [0.80, 0.34]],
                    "rotateDeg": [[0.0, 0.0], [0.80, 90.0]],
                    "alpha": [[0.0, 0.20], [0.20, 0.96], [0.55, 0.08], [0.80, 0.20]],
                    "tint": "gold",
                    "ease": "easeOutCubic",
                },
                {
                    "id": "drums_cymbal_burst_right",
                    "sheet": "flashers_and_fx",
                    "frames": ["fx_spark_1"],
                    "frameRateHz": 0.0,
                    "sizeMode": "window_height",
                    "blend": "additive",
                    "zOrder": 5,
                    "x": [[0.0, 0.84], [0.80, 0.84]],
                    "y": [[0.0, 0.28], [0.80, 0.28]],
                    "scale": [[0.0, 0.32], [0.40, 0.30], [0.62, 0.78], [0.80, 0.32]],
                    "rotateDeg": [[0.0, 30.0], [0.80, 120.0]],
                    "alpha": [[0.0, 0.18], [0.40, 0.12], [0.60, 0.96], [0.80, 0.18]],
                    "tint": "yellow",
                    "ease": "easeOutCubic",
                },
            ],
        },
        "band_vocals_kaiju": {
            "target": {"widePanel": "window1", "portraitStrip": "none"},
            "layering": "flanking_text",
            "textBehavior": {
                "mode": "stay_readable_above",
                "textStartSec": 0.0,
                "widePanelAlpha": 1.0,
                "portraitStripAlpha": 1.0,
                "darkenCenterScrimAlpha": 0.44,
            },
            "loop": True,
            "cycleSec": 1.00,
            "portraitStripEnabled": False,
            "portraitStripScaleMul": 0.82,
            "reduceMotion": {
                "mode": "calm_static_fade",
                "sampleAtSec": 0.36,
                "alphaScale": 0.48,
                "fadeInSec": 0.16,
                "fadeOutSec": 0.16,
            },
            "sprites": [
                {
                    "id": "kaiju_throat_vortex",
                    "sheet": "toy_kaiju_throat",
                    "frames": ["vortex_tunnel"],
                    "frameRateHz": 0.0,
                    "sizeMode": "window_height",
                    "blend": "additive",
                    "zOrder": 1,
                    "x": [[0.0, 0.16], [1.0, 0.16]],
                    "y": [[0.0, 0.58], [1.0, 0.58]],
                    "scale": [[0.0, 0.42], [0.50, 0.52], [1.0, 0.42]],
                    "rotateDeg": [[0.0, 0.0], [1.0, 180.0]],
                    "alpha": [[0.0, 0.38], [0.50, 0.78], [1.0, 0.38]],
                    "tint": "magenta",
                    "ease": "linear",
                },
                {
                    "id": "kaiju_sonic_ring",
                    "sheet": "flashers_and_fx",
                    "frames": ["fx_jackpot_ring"],
                    "frameRateHz": 0.0,
                    "sizeMode": "window_height",
                    "blend": "additive",
                    "zOrder": 2,
                    "x": [[0.0, 0.28], [1.0, 0.88]],
                    "y": [[0.0, 0.54], [1.0, 0.54]],
                    "scale": [[0.0, 0.34], [0.55, 0.94], [1.0, 1.06]],
                    "rotateDeg": [[0.0, 0.0], [1.0, 90.0]],
                    "alpha": [[0.0, 0.0], [0.22, 0.84], [0.76, 0.52], [1.0, 0.0]],
                    "tint": "gold",
                    "ease": "easeOutQuad",
                },
                {
                    "id": "kaiju_roar_beam",
                    "sheet": "flashers_and_fx",
                    "frames": ["fx_comet_trail"],
                    "frameRateHz": 0.0,
                    "sizeMode": "window_height",
                    "blend": "additive",
                    "zOrder": 3,
                    "x": [[0.0, 0.26], [1.0, 0.96]],
                    "y": [[0.0, 0.54], [1.0, 0.54]],
                    "scale": [[0.0, 0.56], [0.46, 0.96], [1.0, 0.60]],
                    "rotateDeg": [[0.0, -90.0], [1.0, -90.0]],
                    "alpha": [[0.0, 0.0], [0.16, 0.94], [0.74, 0.68], [1.0, 0.0]],
                    "tint": "magenta",
                    "ease": "easeOutCubic",
                },
                {
                    "id": "kaiju_articulated_jaw",
                    "sheet": "toy_kaiju_jaw",
                    "frames": ["jaw_closed", "jaw_open"],
                    "frameRateHz": 3.0,
                    "sizeMode": "window_height",
                    "blend": "alpha",
                    "zOrder": 4,
                    "x": [[0.0, 0.16], [1.0, 0.16]],
                    "y": [[0.0, 0.64], [0.33, 0.72], [0.66, 0.64], [1.0, 0.64]],
                    "scale": [[0.0, 0.42], [1.0, 0.42]],
                    "rotateDeg": [[0.0, 0.0], [1.0, 0.0]],
                    "alpha": [[0.0, 0.96], [1.0, 0.96]],
                    "tint": None,
                    "ease": "easeInOutSine",
                },
                {
                    "id": "kaiju_singer_head",
                    "sheet": "toy_kaiju_head",
                    "frames": ["head_canopy"],
                    "frameRateHz": 0.0,
                    "sizeMode": "window_height",
                    "blend": "alpha",
                    "zOrder": 5,
                    "x": [[0.0, 0.16], [1.0, 0.16]],
                    "y": [[0.0, 0.40], [0.33, 0.35], [0.66, 0.40], [1.0, 0.40]],
                    "scale": [[0.0, 0.66], [0.33, 0.70], [1.0, 0.66]],
                    "rotateDeg": [[0.0, -3.0], [0.33, 4.0], [0.66, -3.0], [1.0, -3.0]],
                    "alpha": [[0.0, 0.98], [1.0, 0.98]],
                    "tint": None,
                    "ease": "easeInOutSine",
                },
            ],
        },
        "hype_duel_vinyl": {
            "target": {"widePanel": "window1", "portraitStrip": "none"},
            "layering": "flanking_text",
            "textBehavior": {
                "mode": "stay_readable_above",
                "textStartSec": 0.0,
                "widePanelAlpha": 1.0,
                "portraitStripAlpha": 1.0,
                "darkenCenterScrimAlpha": 0.44,
            },
            "loop": True,
            "cycleSec": 0.77,
            "portraitStripEnabled": False,
            "portraitStripScaleMul": 0.84,
            "reduceMotion": {
                "mode": "calm_static_fade",
                "sampleAtSec": 0.25,
                "alphaScale": 0.48,
                "fadeInSec": 0.16,
                "fadeOutSec": 0.16,
            },
            "sprites": [
                {
                    "id": "duel_platter_left",
                    "sheet": "toy_vinyl_platter",
                    "frames": ["platter"],
                    "frameRateHz": 0.0,
                    "sizeMode": "window_height",
                    "blend": "alpha",
                    "zOrder": 2,
                    "x": [[0.0, 0.16], [0.77, 0.16]],
                    "y": [[0.0, 0.54], [0.77, 0.54]],
                    "scale": [[0.0, 0.78], [0.77, 0.78]],
                    "rotateDeg": [[0.0, 0.0], [0.77, 360.0]],
                    "alpha": [[0.0, 0.94], [0.77, 0.94]],
                    "tint": None,
                    "ease": "linear",
                },
                {
                    "id": "duel_platter_right",
                    "sheet": "toy_vinyl_platter",
                    "frames": ["platter"],
                    "frameRateHz": 0.0,
                    "sizeMode": "window_height",
                    "blend": "alpha",
                    "zOrder": 2,
                    "x": [[0.0, 0.84], [0.77, 0.84]],
                    "y": [[0.0, 0.54], [0.77, 0.54]],
                    "scale": [[0.0, 0.78], [0.77, 0.78]],
                    "rotateDeg": [[0.0, 0.0], [0.77, -360.0]],
                    "alpha": [[0.0, 0.94], [0.77, 0.94]],
                    "tint": None,
                    "ease": "linear",
                },
                {
                    "id": "duel_tonearm_left",
                    "sheet": "toy_vinyl_tonearm",
                    "frames": ["tonearm"],
                    "frameRateHz": 0.0,
                    "sizeMode": "window_height",
                    "blend": "alpha",
                    "zOrder": 4,
                    "x": [[0.0, 0.25], [0.77, 0.25]],
                    "y": [[0.0, 0.38], [0.77, 0.38]],
                    "scale": [[0.0, 0.56], [0.77, 0.56]],
                    "rotateDeg": [[0.0, -10.0], [0.385, 14.0], [0.77, -10.0]],
                    "alpha": [[0.0, 0.94], [0.77, 0.94]],
                    "tint": None,
                    "ease": "easeInOutSine",
                },
                {
                    "id": "duel_tonearm_right",
                    "sheet": "toy_vinyl_tonearm",
                    "frames": ["tonearm"],
                    "frameRateHz": 0.0,
                    "sizeMode": "window_height",
                    "blend": "alpha",
                    "zOrder": 4,
                    "x": [[0.0, 0.92], [0.77, 0.92]],
                    "y": [[0.0, 0.38], [0.77, 0.38]],
                    "scale": [[0.0, 0.54], [0.77, 0.54]],
                    "rotateDeg": [[0.0, 12.0], [0.385, -12.0], [0.77, 12.0]],
                    "alpha": [[0.0, 0.94], [0.77, 0.94]],
                    "tint": None,
                    "ease": "easeInOutSine",
                },
                {
                    "id": "duel_clash_spark_cyan",
                    "sheet": "flashers_and_fx",
                    "frames": ["fx_spark_3"],
                    "frameRateHz": 0.0,
                    "sizeMode": "window_height",
                    "blend": "additive",
                    "zOrder": 5,
                    "x": [[0.0, 0.42], [0.385, 0.54], [0.77, 0.42]],
                    "y": [[0.0, 0.46], [0.77, 0.46]],
                    "scale": [[0.0, 0.36], [0.24, 0.88], [0.60, 0.32], [0.77, 0.36]],
                    "rotateDeg": [[0.0, 0.0], [0.77, 120.0]],
                    "alpha": [[0.0, 0.14], [0.22, 0.92], [0.58, 0.10], [0.77, 0.14]],
                    "tint": "cyan",
                    "ease": "easeOutQuad",
                },
                {
                    "id": "duel_clash_spark_magenta",
                    "sheet": "flashers_and_fx",
                    "frames": ["fx_spark_3"],
                    "frameRateHz": 0.0,
                    "sizeMode": "window_height",
                    "blend": "additive",
                    "zOrder": 5,
                    "x": [[0.0, 0.58], [0.385, 0.46], [0.77, 0.58]],
                    "y": [[0.0, 0.56], [0.77, 0.56]],
                    "scale": [[0.0, 0.34], [0.36, 0.32], [0.60, 0.90], [0.77, 0.34]],
                    "rotateDeg": [[0.0, 45.0], [0.77, -75.0]],
                    "alpha": [[0.0, 0.14], [0.36, 0.10], [0.60, 0.92], [0.77, 0.14]],
                    "tint": "magenta",
                    "ease": "easeOutQuad",
                },
            ],
        },
        "pyro_curtain_blast": {
            "target": {"widePanel": "window1", "portraitStrip": "none"},
            "layering": "flanking_text",
            "textBehavior": {
                "mode": "stay_readable_above",
                "textStartSec": 0.0,
                "widePanelAlpha": 1.0,
                "portraitStripAlpha": 1.0,
                "darkenCenterScrimAlpha": 0.44,
            },
            "loop": True,
            "cycleSec": 1.00,
            "portraitStripEnabled": False,
            "portraitStripScaleMul": 0.84,
            "reduceMotion": {
                "mode": "calm_static_fade",
                "sampleAtSec": 0.62,
                "alphaScale": 0.48,
                "fadeInSec": 0.16,
                "fadeOutSec": 0.16,
            },
            "sprites": [
                {
                    "id": "pyro_firework_ring_left",
                    "sheet": "flashers_and_fx",
                    "frames": ["fx_jackpot_ring"],
                    "frameRateHz": 0.0,
                    "sizeMode": "window_height",
                    "blend": "additive",
                    "zOrder": 2,
                    "x": [[0.0, 0.17], [1.0, 0.17]],
                    "y": [[0.0, 0.40], [1.0, 0.34]],
                    "scale": [[0.0, 0.24], [0.55, 1.08], [1.0, 1.18]],
                    "rotateDeg": [[0.0, 0.0], [1.0, 90.0]],
                    "alpha": [[0.0, 0.0], [0.34, 0.88], [0.80, 0.56], [1.0, 0.0]],
                    "tint": "gold",
                    "ease": "easeOutCubic",
                },
                {
                    "id": "pyro_firework_ring_right",
                    "sheet": "flashers_and_fx",
                    "frames": ["fx_jackpot_ring"],
                    "frameRateHz": 0.0,
                    "sizeMode": "window_height",
                    "blend": "additive",
                    "zOrder": 2,
                    "x": [[0.0, 0.83], [1.0, 0.83]],
                    "y": [[0.0, 0.40], [1.0, 0.34]],
                    "scale": [[0.0, 0.24], [0.55, 1.08], [1.0, 1.18]],
                    "rotateDeg": [[0.0, 0.0], [1.0, -90.0]],
                    "alpha": [[0.0, 0.0], [0.34, 0.88], [0.80, 0.56], [1.0, 0.0]],
                    "tint": "red",
                    "ease": "easeOutCubic",
                },
                {
                    "id": "pyro_canister_left",
                    "sheet": "toy_rising_pyro",
                    "frames": ["hatch_open_strobe", "pyro_emerging", "pyro_up_hit"],
                    "frameRateHz": 4.0,
                    "sizeMode": "window_height",
                    "blend": "alpha",
                    "zOrder": 3,
                    "x": [[0.0, 0.15], [1.0, 0.15]],
                    "y": [[0.0, 0.90], [0.46, 0.52], [0.84, 0.56], [1.0, 0.90]],
                    "scale": [[0.0, 0.62], [0.50, 0.86], [0.86, 0.80], [1.0, 0.62]],
                    "rotateDeg": [[0.0, 0.0], [1.0, 0.0]],
                    "alpha": [[0.0, 0.55], [0.22, 0.98], [0.84, 0.96], [1.0, 0.55]],
                    "tint": None,
                    "ease": "easeOutCubic",
                },
                {
                    "id": "pyro_canister_right",
                    "sheet": "toy_rising_pyro",
                    "frames": ["hatch_open_strobe", "pyro_emerging", "pyro_up_hit"],
                    "frameRateHz": 4.0,
                    "sizeMode": "window_height",
                    "blend": "alpha",
                    "zOrder": 3,
                    "x": [[0.0, 0.85], [1.0, 0.85]],
                    "y": [[0.0, 0.90], [0.46, 0.52], [0.84, 0.56], [1.0, 0.90]],
                    "scale": [[0.0, 0.62], [0.50, 0.86], [0.86, 0.80], [1.0, 0.62]],
                    "rotateDeg": [[0.0, 0.0], [1.0, 0.0]],
                    "alpha": [[0.0, 0.55], [0.22, 0.98], [0.84, 0.96], [1.0, 0.55]],
                    "tint": None,
                    "ease": "easeOutCubic",
                },
                {
                    "id": "pyro_spark_left",
                    "sheet": "flashers_and_fx",
                    "frames": ["fx_spark_1"],
                    "frameRateHz": 0.0,
                    "sizeMode": "window_height",
                    "blend": "additive",
                    "zOrder": 5,
                    "x": [[0.0, 0.16], [1.0, 0.16]],
                    "y": [[0.0, 0.28], [1.0, 0.24]],
                    "scale": [[0.0, 0.26], [0.55, 0.84], [1.0, 0.26]],
                    "rotateDeg": [[0.0, 0.0], [1.0, 120.0]],
                    "alpha": [[0.0, 0.0], [0.48, 0.96], [0.86, 0.45], [1.0, 0.0]],
                    "tint": "orange",
                    "ease": "easeOutQuad",
                },
                {
                    "id": "pyro_spark_right",
                    "sheet": "flashers_and_fx",
                    "frames": ["fx_spark_1"],
                    "frameRateHz": 0.0,
                    "sizeMode": "window_height",
                    "blend": "additive",
                    "zOrder": 5,
                    "x": [[0.0, 0.84], [1.0, 0.84]],
                    "y": [[0.0, 0.28], [1.0, 0.24]],
                    "scale": [[0.0, 0.26], [0.55, 0.84], [1.0, 0.26]],
                    "rotateDeg": [[0.0, 20.0], [1.0, -100.0]],
                    "alpha": [[0.0, 0.0], [0.48, 0.96], [0.86, 0.45], [1.0, 0.0]],
                    "tint": "gold",
                    "ease": "easeOutQuad",
                },
            ],
        },
        "encore_chant_crowd": {
            "target": {"widePanel": "window1", "portraitStrip": "none"},
            "layering": "behind_text",
            "textBehavior": {
                "mode": "pulse_with_beat",
                "textStartSec": 0.0,
                "widePanelAlpha": 1.0,
                "portraitStripAlpha": 1.0,
                "darkenCenterScrimAlpha": 0.44,
            },
            "loop": True,
            "cycleSec": 0.81,
            "portraitStripEnabled": False,
            "portraitStripScaleMul": 0.86,
            "reduceMotion": {
                "mode": "calm_static_fade",
                "sampleAtSec": 0.40,
                "alphaScale": 0.45,
                "fadeInSec": 0.16,
                "fadeOutSec": 0.16,
            },
            "sprites": [
                {
                    "id": "encore_stadium_ring_inner",
                    "sheet": "flashers_and_fx",
                    "frames": ["fx_jackpot_ring"],
                    "frameRateHz": 0.0,
                    "sizeMode": "window_height",
                    "blend": "additive",
                    "zOrder": 1,
                    "x": [[0.0, 0.50], [0.81, 0.50]],
                    "y": [[0.0, 0.50], [0.81, 0.50]],
                    "scale": [[0.0, 0.48], [0.405, 1.24], [0.81, 0.48]],
                    "rotateDeg": [[0.0, 0.0], [0.81, 90.0]],
                    "alpha": [[0.0, 0.24], [0.405, 0.78], [0.81, 0.24]],
                    "tint": "violet",
                    "ease": "easeInOutSine",
                },
                {
                    "id": "encore_stadium_ring_outer",
                    "sheet": "flashers_and_fx",
                    "frames": ["fx_jackpot_ring"],
                    "frameRateHz": 0.0,
                    "sizeMode": "window_height",
                    "blend": "additive",
                    "zOrder": 1,
                    "x": [[0.0, 0.50], [0.81, 0.50]],
                    "y": [[0.0, 0.50], [0.81, 0.50]],
                    "scale": [[0.0, 0.76], [0.405, 1.38], [0.81, 0.76]],
                    "rotateDeg": [[0.0, 0.0], [0.81, -90.0]],
                    "alpha": [[0.0, 0.18], [0.405, 0.56], [0.81, 0.18]],
                    "tint": "purple",
                    "ease": "easeInOutSine",
                },
                {
                    "id": "encore_bolt_left",
                    "sheet": "inserts",
                    "frames": ["bolt"],
                    "frameRateHz": 0.0,
                    "sizeMode": "window_height",
                    "blend": "additive",
                    "zOrder": 3,
                    "x": [[0.0, 0.13], [0.81, 0.13]],
                    "y": [[0.0, 0.50], [0.81, 0.50]],
                    "scale": [[0.0, 0.54], [0.405, 0.86], [0.81, 0.54]],
                    "rotateDeg": [[0.0, -10.0], [0.405, -4.0], [0.81, -10.0]],
                    "alpha": [[0.0, 0.36], [0.405, 0.96], [0.81, 0.36]],
                    "tint": "cyan",
                    "ease": "easeInOutSine",
                },
                {
                    "id": "encore_bolt_right",
                    "sheet": "inserts",
                    "frames": ["bolt"],
                    "frameRateHz": 0.0,
                    "sizeMode": "window_height",
                    "blend": "additive",
                    "zOrder": 3,
                    "x": [[0.0, 0.87], [0.81, 0.87]],
                    "y": [[0.0, 0.50], [0.81, 0.50]],
                    "scale": [[0.0, 0.54], [0.405, 0.86], [0.81, 0.54]],
                    "rotateDeg": [[0.0, 10.0], [0.405, 4.0], [0.81, 10.0]],
                    "alpha": [[0.0, 0.36], [0.405, 0.96], [0.81, 0.36]],
                    "tint": "violet",
                    "ease": "easeInOutSine",
                },
            ],
        },
        "encore_finale_show": {
            "target": {"widePanel": "window1", "portraitStrip": "none"},
            "layering": "flanking_text",
            "textBehavior": {
                "mode": "stay_readable_above",
                "textStartSec": 0.0,
                "widePanelAlpha": 1.0,
                "portraitStripAlpha": 1.0,
                "darkenCenterScrimAlpha": 0.46,
            },
            "loop": True,
            "cycleSec": 1.62,
            "portraitStripEnabled": False,
            "portraitStripScaleMul": 0.82,
            "reduceMotion": {
                "mode": "calm_static_fade",
                "sampleAtSec": 0.81,
                "alphaScale": 0.48,
                "fadeInSec": 0.16,
                "fadeOutSec": 0.16,
            },
            "sprites": [
                {
                    "id": "finale_kaiju_jaw_center",
                    "sheet": "toy_kaiju_jaw",
                    "frames": ["jaw_open"],
                    "frameRateHz": 0.0,
                    "sizeMode": "window_height",
                    "blend": "alpha",
                    "zOrder": 1,
                    "x": [[0.0, 0.50], [1.62, 0.50]],
                    "y": [[0.0, 0.72], [0.81, 0.66], [1.62, 0.72]],
                    "scale": [[0.0, 0.40], [0.81, 0.44], [1.62, 0.40]],
                    "rotateDeg": [[0.0, 0.0], [1.62, 0.0]],
                    "alpha": [[0.0, 0.38], [0.81, 0.54], [1.62, 0.38]],
                    "tint": None,
                    "ease": "easeInOutSine",
                },
                {
                    "id": "finale_kaiju_head_center",
                    "sheet": "toy_kaiju_head",
                    "frames": ["head_canopy"],
                    "frameRateHz": 0.0,
                    "sizeMode": "window_height",
                    "blend": "alpha",
                    "zOrder": 1,
                    "x": [[0.0, 0.50], [1.62, 0.50]],
                    "y": [[0.0, 0.42], [0.81, 0.34], [1.62, 0.42]],
                    "scale": [[0.0, 0.64], [0.81, 0.70], [1.62, 0.64]],
                    "rotateDeg": [[0.0, -2.0], [0.81, 2.0], [1.62, -2.0]],
                    "alpha": [[0.0, 0.40], [0.81, 0.58], [1.62, 0.40]],
                    "tint": None,
                    "ease": "easeInOutSine",
                },
                {
                    "id": "finale_spotlight_gold",
                    "sheet": "flashers_and_fx",
                    "frames": ["fx_jackpot_ring"],
                    "frameRateHz": 0.0,
                    "sizeMode": "window_height",
                    "blend": "additive",
                    "zOrder": 2,
                    "x": [[0.0, 0.22], [0.81, 0.78], [1.62, 0.22]],
                    "y": [[0.0, 0.50], [1.62, 0.50]],
                    "scale": [[0.0, 0.86], [0.81, 1.06], [1.62, 0.86]],
                    "rotateDeg": [[0.0, 0.0], [1.62, 180.0]],
                    "alpha": [[0.0, 0.46], [0.81, 0.74], [1.62, 0.46]],
                    "tint": "gold",
                    "ease": "easeInOutSine",
                },
                {
                    "id": "finale_spotlight_magenta",
                    "sheet": "flashers_and_fx",
                    "frames": ["fx_jackpot_ring"],
                    "frameRateHz": 0.0,
                    "sizeMode": "window_height",
                    "blend": "additive",
                    "zOrder": 2,
                    "x": [[0.0, 0.78], [0.81, 0.22], [1.62, 0.78]],
                    "y": [[0.0, 0.50], [1.62, 0.50]],
                    "scale": [[0.0, 0.84], [0.81, 1.02], [1.62, 0.84]],
                    "rotateDeg": [[0.0, 0.0], [1.62, -180.0]],
                    "alpha": [[0.0, 0.42], [0.81, 0.70], [1.62, 0.42]],
                    "tint": "magenta",
                    "ease": "easeInOutSine",
                },
                {
                    "id": "finale_guitarist_left",
                    "sheet": "char_blue_guitarist",
                    "frames": ["encore_cheer"],
                    "frameRateHz": 0.0,
                    "sizeMode": "window_height",
                    "blend": "alpha",
                    "zOrder": 4,
                    "x": [[0.0, 0.14], [1.62, 0.14]],
                    "y": [[0.0, 0.54], [0.405, 0.46], [0.81, 0.54], [1.215, 0.46], [1.62, 0.54]],
                    "scale": [[0.0, 0.84], [0.405, 0.90], [0.81, 0.84], [1.215, 0.90], [1.62, 0.84]],
                    "rotateDeg": [[0.0, -5.0], [0.405, 6.0], [0.81, -5.0], [1.215, 6.0], [1.62, -5.0]],
                    "alpha": [[0.0, 0.96], [1.62, 0.96]],
                    "tint": None,
                    "ease": "easeInOutSine",
                },
                {
                    "id": "finale_drummer_right",
                    "sheet": "char_yellow_drummer",
                    "frames": ["encore_cheer"],
                    "frameRateHz": 0.0,
                    "sizeMode": "window_height",
                    "blend": "alpha",
                    "zOrder": 4,
                    "x": [[0.0, 0.86], [1.62, 0.86]],
                    "y": [[0.0, 0.54], [0.405, 0.46], [0.81, 0.54], [1.215, 0.46], [1.62, 0.54]],
                    "scale": [[0.0, 0.84], [0.405, 0.90], [0.81, 0.84], [1.215, 0.90], [1.62, 0.84]],
                    "rotateDeg": [[0.0, 5.0], [0.405, -6.0], [0.81, 5.0], [1.215, -6.0], [1.62, 5.0]],
                    "alpha": [[0.0, 0.96], [1.62, 0.96]],
                    "tint": None,
                    "ease": "easeInOutSine",
                },
                {
                    "id": "finale_roof_spark_left",
                    "sheet": "flashers_and_fx",
                    "frames": ["fx_spark_1"],
                    "frameRateHz": 0.0,
                    "sizeMode": "window_height",
                    "blend": "additive",
                    "zOrder": 5,
                    "x": [[0.0, 0.26], [1.62, 0.26]],
                    "y": [[0.0, 0.24], [1.62, 0.24]],
                    "scale": [[0.0, 0.30], [0.405, 0.72], [0.81, 0.28], [1.62, 0.30]],
                    "rotateDeg": [[0.0, 0.0], [1.62, 180.0]],
                    "alpha": [[0.0, 0.16], [0.405, 0.90], [0.81, 0.14], [1.62, 0.16]],
                    "tint": "gold",
                    "ease": "easeOutQuad",
                },
                {
                    "id": "finale_roof_spark_right",
                    "sheet": "flashers_and_fx",
                    "frames": ["fx_spark_1"],
                    "frameRateHz": 0.0,
                    "sizeMode": "window_height",
                    "blend": "additive",
                    "zOrder": 5,
                    "x": [[0.0, 0.74], [1.62, 0.74]],
                    "y": [[0.0, 0.24], [1.62, 0.24]],
                    "scale": [[0.0, 0.28], [0.81, 0.30], [1.215, 0.72], [1.62, 0.28]],
                    "rotateDeg": [[0.0, 45.0], [1.62, -135.0]],
                    "alpha": [[0.0, 0.14], [0.81, 0.16], [1.215, 0.90], [1.62, 0.14]],
                    "tint": "magenta",
                    "ease": "easeOutQuad",
                },
            ],
        },
        "riff_pick_shred": {
            "target": {"widePanel": "window1", "portraitStrip": "none"},
            "layering": "behind_text",
            "textBehavior": {
                "mode": "stay_readable_above",
                "textStartSec": 0.0,
                "widePanelAlpha": 1.0,
                "portraitStripAlpha": 1.0,
                "darkenCenterScrimAlpha": 0.42,
            },
            "loop": True,
            "cycleSec": 0.81,
            "portraitStripEnabled": False,
            "portraitStripScaleMul": 0.86,
            "reduceMotion": {
                "mode": "calm_static_fade",
                "sampleAtSec": 0.40,
                "alphaScale": 0.48,
                "fadeInSec": 0.16,
                "fadeOutSec": 0.16,
            },
            "sprites": [
                {
                    "id": "riff_comet_wake",
                    "sheet": "flashers_and_fx",
                    "frames": ["fx_comet_trail"],
                    "frameRateHz": 0.0,
                    "sizeMode": "window_height",
                    "blend": "additive",
                    "zOrder": 2,
                    "x": [[0.0, 0.04], [0.81, 0.84]],
                    "y": [[0.0, 0.56], [0.405, 0.42], [0.81, 0.54]],
                    "scale": [[0.0, 0.54], [0.405, 0.94], [0.81, 0.50]],
                    "rotateDeg": [[0.0, -90.0], [0.81, -90.0]],
                    "alpha": [[0.0, 0.0], [0.16, 0.88], [0.68, 0.72], [0.81, 0.0]],
                    "tint": "cyan",
                    "ease": "easeOutCubic",
                },
                {
                    "id": "riff_spark_wake_1",
                    "sheet": "flashers_and_fx",
                    "frames": ["fx_spark_2"],
                    "frameRateHz": 0.0,
                    "sizeMode": "window_height",
                    "blend": "additive",
                    "zOrder": 3,
                    "x": [[0.0, 0.34], [0.81, 0.34]],
                    "y": [[0.0, 0.48], [0.81, 0.48]],
                    "scale": [[0.0, 0.24], [0.30, 0.78], [0.62, 0.26], [0.81, 0.24]],
                    "rotateDeg": [[0.0, 0.0], [0.81, 90.0]],
                    "alpha": [[0.0, 0.0], [0.28, 0.90], [0.60, 0.0], [0.81, 0.0]],
                    "tint": "blue",
                    "ease": "easeOutQuad",
                },
                {
                    "id": "riff_spark_wake_2",
                    "sheet": "flashers_and_fx",
                    "frames": ["fx_spark_2"],
                    "frameRateHz": 0.0,
                    "sizeMode": "window_height",
                    "blend": "additive",
                    "zOrder": 3,
                    "x": [[0.0, 0.68], [0.81, 0.68]],
                    "y": [[0.0, 0.46], [0.81, 0.46]],
                    "scale": [[0.0, 0.24], [0.38, 0.24], [0.62, 0.80], [0.81, 0.24]],
                    "rotateDeg": [[0.0, 30.0], [0.81, -60.0]],
                    "alpha": [[0.0, 0.0], [0.38, 0.0], [0.60, 0.92], [0.81, 0.0]],
                    "tint": "cyan",
                    "ease": "easeOutQuad",
                },
                {
                    "id": "riff_blazing_pick",
                    "sheet": "captive_guitar_pick",
                    "frames": ["idle", "hit_flare"],
                    "frameRateHz": 6.0,
                    "sizeMode": "window_height",
                    "blend": "alpha",
                    "zOrder": 4,
                    "x": [[0.0, 0.08], [0.81, 0.94]],
                    "y": [[0.0, 0.56], [0.405, 0.40], [0.81, 0.54]],
                    "scale": [[0.0, 0.48], [0.405, 0.66], [0.81, 0.46]],
                    "rotateDeg": [[0.0, 0.0], [0.81, 540.0]],
                    "alpha": [[0.0, 0.0], [0.12, 1.0], [0.72, 1.0], [0.81, 0.0]],
                    "tint": None,
                    "ease": "linear",
                },
            ],
        },
        "amp_short_static": {
            "target": {"widePanel": "window1", "portraitStrip": "none"},
            "layering": "flanking_text",
            "textBehavior": {
                "mode": "stay_readable_above",
                "textStartSec": 0.0,
                "widePanelAlpha": 1.0,
                "portraitStripAlpha": 1.0,
                "darkenCenterScrimAlpha": 0.46,
            },
            "loop": True,
            "cycleSec": 0.72,
            "portraitStripEnabled": False,
            "portraitStripScaleMul": 0.86,
            "reduceMotion": {
                "mode": "calm_static_fade",
                "sampleAtSec": 0.18,
                "alphaScale": 0.45,
                "fadeInSec": 0.16,
                "fadeOutSec": 0.16,
            },
            "sprites": [
                {
                    "id": "amp_static_spark_left",
                    "sheet": "flashers_and_fx",
                    "frames": ["fx_spark_2"],
                    "frameRateHz": 0.0,
                    "sizeMode": "window_height",
                    "blend": "additive",
                    "zOrder": 3,
                    "x": [[0.0, 0.24], [0.72, 0.24]],
                    "y": [[0.0, 0.48], [0.72, 0.48]],
                    "scale": [[0.0, 0.46], [0.20, 0.88], [0.54, 0.42], [0.72, 0.46]],
                    "rotateDeg": [[0.0, 0.0], [0.72, 90.0]],
                    "alpha": [[0.0, 0.22], [0.18, 0.94], [0.52, 0.16], [0.72, 0.22]],
                    "tint": "crimson",
                    "ease": "easeOutQuad",
                },
                {
                    "id": "amp_static_spark_right",
                    "sheet": "flashers_and_fx",
                    "frames": ["fx_spark_2"],
                    "frameRateHz": 0.0,
                    "sizeMode": "window_height",
                    "blend": "additive",
                    "zOrder": 3,
                    "x": [[0.0, 0.76], [0.72, 0.76]],
                    "y": [[0.0, 0.52], [0.72, 0.52]],
                    "scale": [[0.0, 0.48], [0.34, 0.42], [0.56, 0.88], [0.72, 0.48]],
                    "rotateDeg": [[0.0, 45.0], [0.72, -45.0]],
                    "alpha": [[0.0, 0.24], [0.34, 0.16], [0.54, 0.94], [0.72, 0.24]],
                    "tint": "amber",
                    "ease": "easeOutQuad",
                },
                {
                    "id": "amp_overload_bolt_left",
                    "sheet": "inserts",
                    "frames": ["bolt"],
                    "frameRateHz": 0.0,
                    "sizeMode": "window_height",
                    "blend": "additive",
                    "zOrder": 4,
                    "x": [[0.0, 0.12], [0.72, 0.12]],
                    "y": [[0.0, 0.50], [0.72, 0.50]],
                    "scale": [[0.0, 0.58], [0.22, 0.82], [0.54, 0.54], [0.72, 0.58]],
                    "rotateDeg": [[0.0, -12.0], [0.36, -6.0], [0.72, -12.0]],
                    "alpha": [[0.0, 0.34], [0.20, 0.96], [0.54, 0.28], [0.72, 0.34]],
                    "tint": "red",
                    "ease": "easeInOutSine",
                },
                {
                    "id": "amp_overload_bolt_right",
                    "sheet": "inserts",
                    "frames": ["bolt"],
                    "frameRateHz": 0.0,
                    "sizeMode": "window_height",
                    "blend": "additive",
                    "zOrder": 4,
                    "x": [[0.0, 0.88], [0.72, 0.88]],
                    "y": [[0.0, 0.50], [0.72, 0.50]],
                    "scale": [[0.0, 0.60], [0.36, 0.54], [0.56, 0.82], [0.72, 0.60]],
                    "rotateDeg": [[0.0, 12.0], [0.36, 6.0], [0.72, 12.0]],
                    "alpha": [[0.0, 0.38], [0.36, 0.28], [0.56, 0.96], [0.72, 0.38]],
                    "tint": "amber",
                    "ease": "easeInOutSine",
                },
            ],
        },
    }


def build_presentation() -> dict:
    board_anims = build_board_animations()
    return {
        "schemaVersion": "2.8",
        "targetFps": 120,
        "frameBudgetMs": 8.0,
        "ringCenter": [250.0, 480.0],
        "ringGroup": "stage_lights",
        "playfieldPopupsEnabled": False,
        "backgroundTransparency": {
            "enabled": True,
            "mode": "alpha_over_surround",
            "assets": [
                "export/background.png",
                "export/background_hi.png",
                "export/background_lit.png",
                "export/background_lit_hi.png",
            ],
            "note": "Pixels outside the sculpted 3D brushed-chrome Flying-V electric-guitar frame and fused lower-right vacuum-tube amplifier chassis are transparent (alpha=0) so the rooftop festival surround frames the cabinet seamlessly on every device.",
        },
        "gpuNotes": "Batch additive lamp and flasher blooms into a single half-res additive pass; route 100% of text, score awards, and animated callout graphics to the 120 Hz LED Status Board so the playfield stays unobstructed at locked 120 Hz.",
        "overlap": {
            "policyFile": "../../interface/show_overlap_policy.json",
            "policyVersion": "2.10",
            "popup": "disabled_all_callouts_on_led_hud",
            "giReleaseSec": 0.30,
            "giReleaseEasing": "easeOutQuad",
            "giRestoresTo": "liveGameState.baseGI",
            "lampReleaseSec": 0.18,
            "lampRestoresTo": "rules.lampStates",
            "toyReleaseSec": 0.22,
            "toyRestoresTo": "livePhysicalToyState",
            "sameFrameWindowSec": 0.12,
            "sameFrameCoalescing": [
                {"winner": "mode_start:encore_finale", "suppresses": ["enter:hole_*", "mode_complete:*", "multiball_start:*"]},
                {"winner": "multiball_start:*", "suppresses": ["mode_start:band_*", "enter:hole_*", "rail:*"]},
                {"winner": "bonus:tower_super", "suppresses": ["hit:rising_pyro_riser", "sunk:rising_pyro_riser"]},
                {"winner": "bonus:standing_ovation", "suppresses": ["rail:*", "enter:hole_*", "hit:bumper_*"]},
                {"winner": "jackpot:band_super", "suppresses": ["jackpot:*", "rail:*", "enter:hole_*"]},
                {"winner": "jackpot:super", "suppresses": ["jackpot:encore_spotlight", "rail:*", "enter:hole_*"]},
                {"winner": "jackpot:*", "suppresses": ["rail:*", "enter:hole_*"]},
                {"winner": "combo:grand", "suppresses": ["rail:*", "combo:step"]},
                {"winner": "mode_complete:*", "suppresses": ["rail:*", "enter:hole_*"]},
                {"winner": "mode_start:band_*", "suppresses": ["rail:*", "enter:hole_*", "bank:*"]},
                {"winner": "mode_start:backstage_rider", "suppresses": ["enter:hole_soundboard_scoop"]},
                {"winner": "skill_shot:*", "suppresses": ["enter:roll_*", "spin:*", "enter:spinner_*"]},
                {"winner": "tilt", "suppresses": ["tilt:warn_1", "tilt:warn_2", "nudge"]},
            ],
        },
        "giBaseline": {
            "attract": 0.38,
            "ballAtPlunger": 0.36,
            "idlePlay": 0.40,
            "modeActive": 0.46,
            "multiballActive": 0.52,
            "wizardActive": 0.58,
            "encoreChant": 0.14,
            "tiltLocked": 0.08,
            "gameOver": 0.22,
            "transitionEasing": "easeInOutSine",
        },
        "lampRendering": {
            "unlitAlpha": 0.0,
            "litAlpha": 1.0,
            "litBrightness": 1.48,
            "litAdditiveHalo": {"enabled": True, "radiusMultiplier": 2.15, "alpha": 0.78},
            "additiveBloom": True,
            "bloomRadiusMultiplier": 1.38,
            "bloomStrength": 0.84,
            "maxLargeFlashHz": 2.2,
            "ratesHz": {"blink_slow": 1.2, "blink_fast": 2.0, "pulse_smooth": 1.2},
            "namedColors": {"amber": "#FFB830"},
            "defaultEasing": "easeOutCubic",
        },
        "flasherRendering": {
            "unlitScale": 0.86,
            "litScale": 1.28,
            "additiveStarburst": True,
            "defaultBloomRadiusUnits": 128.0,
            "peakGain": 1.0,
            "attackMs": 22,
            "releaseMs": 220,
            "defaultEasing": "easeOutCubic",
        },
        "ballTrail": {
            "normalMinSpeedUnitsPerSec": 490.0,
            "normalColor": "cyan",
            "normalSamples": 10,
            "normalAlpha": 0.46,
            "rampColor": "magenta",
            "perBallMultiballColors": True,
            "multiballColors": ["cyan", "magenta", "gold", "lime"],
            "additive": True,
        },
        "ballTrails": {
            "normalMinSpeedUnitsPerSec": 490.0,
            "rampColor": "magenta",
            "perBallMultiballColors": True,
            "multiballColors": ["cyan", "magenta", "gold", "lime"],
            "drumsOnly": {"enabled": True, "lengthSamples": 8, "color": "blue", "alpha": 0.36},
            "twoBandmates": {"enabled": True, "lengthSamples": 10, "color": "cyan", "alpha": 0.52},
            "threeBandmates": {"enabled": True, "lengthSamples": 13, "color": "purple", "alpha": 0.68},
            "fullBand": {"enabled": True, "lengthSamples": 16, "color": "yellow", "alpha": 0.84},
            "encoreFinale": {"enabled": True, "lengthSamples": 18, "color": "gold", "alpha": 0.94},
        },
        "cameraShake": {
            "waveform": "single_recoil_kick",
            "maxAmplitudeUnits": 6.0,
            "maxDisplacementPt": 4.9,
            "screenScaleMode": "proportional_by_table_scale",
            "screenScaleFormula": "screenScale = min(1.0, maxDisplacementPt / max(0.001, maxAmplitudeUnits * pointsPerTableUnit)); renderedDisplacementPt = effectiveAmplitudeUnits * pointsPerTableUnit * screenScale",
            "logicalThresholdEvaluatedBeforeScreenScale": True,
            "defaultFreqHz": 2.0,
            "maxFreqHz": 2.2,
            "attackSec": 0.035,
            "attackMaxFracOfDuration": 0.25,
            "returnExponent": 2.2,
            "yShare": 0.42,
            "dampingDecay": 6.5,
            "maxDurationSec": 0.22,
            "minIntervalBetweenShakesSec": 0.50,
            "maxShakesPerSec": 2.0,
            "majorThresholdUnits": 3.0,
            "minorCooldownSec": 0.50,
            "majorPreemptsMinorCooldown": True,
            "majorPreemptsRunningMinor": True,
            "majorFullStrengthCooldownSec": 1.00,
            "majorMinIntervalSec": 0.50,
            "secondMajorWithinOneSecAmplitudeScale": 0.48,
            "secondMajorWithinOneSecMaxUnits": 2.8,
            "coalesceDuringCooldown": "major_preempts_minor_else_half_scale_within_1s",
            "disabledInReduceMotion": True,
            "reduceMotionScale": 0.0,
        },
        "playfieldPopups": {
            "enabled": False,
            "policy": "DISABLED across Voltage Fang Festival. Zero floating score numbers or banners ever appear over the playfield. All live scores, band recruits, solo jackpots, hype duels, pyro countdowns, encore chants, and finale callouts render exclusively on the 120 Hz LED Status Board.",
        },
        "hudChoreography": {
            "role": "120 Hz Concert LED Status Board owning 100% of scores, band-roster status, solo jackpots, hype meter callouts, and animated concert backdrops on wide panels and compact portrait strips.",
            "tubePulseMaxHz": 2.2,
            "jewelStepHz": 2.8,
            "twoLineTakeover": True,
            "contrastRule": {
                "minTitleContrastRatio": 12.0,
                "minSubtitleContrastRatio": 10.0,
                "backdropFill": "#030610D9",
                "titleCoreColor": "#FFFDF5",
                "subtitleCoreColor": "#FFF4A6",
                "tickerCoreColor": "#FFF4A6",
                "neverSameHueFillBehindText": True,
            },
            "widePanelMessageWindow": "open_unbroken_dark_glass_y_0.548_to_0.754",
            "widePanelLine1YNorm": 0.597,
            "widePanelLine2YNorm": 0.670,
            "hasStatusBulbs": True,
            "statusBulbsYNorm": 0.720,
            "widePanelMaxCharsPerLine": 20,
            "widePanelReplacesScoreOnTakeover": True,
            "widePanelTakeoverAllWindows": True,
            "widePanelTakeoverHoldRule": "min(2.4, show.seconds)",
            "postTakeoverBehavior": "return_directly_to_baseline_never_repeat_small",
            "portraitStripContainer": "hud_strip_center_bay",
            "portraitStripStatusContainer": "hud_strip_status_bay",
            "portraitStripMaxCharsPerLine": 16,
            "portraitStripSubtitleMaxChars": 18,
            "portraitStripBadgeMaxChars": 9,
            "stripSingleLinePerBayOnly": True,
            "minStripGlyphHeightPt": 10.0,
            "maxSingleStripTakeoverSec": 1.8,
            "maxContinuousScoreHiddenSec": 3.6,
            "scoreRevealBreatherSec": 1.2,
            "stripPhaseModeByBoardMode": {
                "strip_banner": "single_phase_only",
                "full_board_takeover": "even_50_50_two_phase_split",
            },
            "tier5to6SinglePhase": True,
            "tier7to11PhaseSplitRatio": 0.50,
            "phaseSplitSec": 0.90,
            "bonusDurationSec": 2.2,
            "bonusSkippableByFlipper": True,
            "noMessageShowRule": "Shows without a hud track leave the LED Status Board message bay untouched and never render internal show IDs.",
            "baselineStatusDisplay": {
                "widePanelDefault": "Line 1 = live Band Roster count & Groove Multiplier (e.g. 'BAND 2/4 4X'); Line 2 = highest-priority active goal or timer.",
                "widePanelTemplates": {
                    "wizardActive":       {"line1": "FINALE {seconds}S",       "line2": "{station}!"},
                    "encoreActive":       {"line1": "ENCORE 2X {seconds}S",    "line2": "BAND 4.5M!"},
                    "multiballActive":    {"line1": "FULL BAND {balls}B",      "line2": "{station}!"},
                    "hypeDuelActive":     {"line1": "DUEL {seconds}S {hype}%", "line2": "PUSH TO 100%!"},
                    "ampStrobeActive":    {"line1": "STROBE 2X {seconds}S",    "line2": "{mode_goal}"},
                    "bandProgressActive": {"line1": "BAND {band}/4 {mult}X",   "line2": "{mode_goal}"},
                    "risingPyroActive":   {"line1": "PYRO {points}",           "line2": "HIT RIG ONCE!"},
                    "idleTableTelemetry": {"line1": "BAND {band}/4 {mult}X",   "line2": "BUILD BAND!"},
                },
                "portraitStripDefault": "Left Bay = live rolling comma-grouped score; Right Bay = compact status tag (<= 9 chars) following baselineStatusPriority.",
                "portraitStripTemplates": {
                    "wizardActive":       "{seconds}S FIN",
                    "encoreActive":       "{seconds}S ENC",
                    "multiballActive":    "{station_short}",
                    "hypeDuelActive":     "{seconds}S {hype}%",
                    "ampStrobeActive":    "{seconds}S 2X",
                    "bandProgressActive": "B{band}/4 {mult}X",
                    "risingPyroActive":   "PYRO UP!",
                    "idleTableTelemetry": "B{ball} {mult}X",
                },
                "sharedPlaceholderBindings": {
                    "mode_goal": "Next bandmate goal (e.g. 'A-M-P -> BASS', 'GUITAR RAMP', 'KAIJU MOUTH')",
                    "multiball_name": "FULL BAND LIVE (or CROWD HYPE DUEL)",
                    "wizard_name": "HEADLINER FINALE",
                },
                "updatesLiveBetweenMessages": True,
                "baselineStatusPriority": [
                    "wizardActive",
                    "encoreActive",
                    "multiballActive",
                    "hypeDuelActive",
                    "ampStrobeActive",
                    "bandProgressActive",
                    "risingPyroActive",
                    "idleTableTelemetry",
                ],
            },
            "transitions": {
                "wipe_left":     {"enterSec": 0.20, "exitSec": 0.16, "easing": "easeOutCubic"},
                "zoom_slam":     {"enterSec": 0.22, "exitSec": 0.16, "scalePeak": 1.18, "easing": "easeOutBack"},
                "iris_burst":    {"enterSec": 0.24, "exitSec": 0.18, "easing": "easeOutQuart"},
                "vertical_flip": {"enterSec": 0.18, "exitSec": 0.16, "easing": "easeOutCubic"},
                "fade":          {"enterSec": 0.16, "exitSec": 0.14, "easing": "easeOutQuad"},
            },
            "boardAnimations": board_anims,
        },
        "boardAnimations": board_anims,
        "continuousToyMotion": {
            "toy_vinyl_turntable": {
                "rpmByBandCount": [14.0, 24.0, 36.0, 48.0],
                "hypeDuelRpm": 78.0,
                "attractRpm": 24.0,
                "spinAccelEasing": "easeOutCubic",
                "spinAccelDurationSec": 0.65,
                "tonearmRestDeg": 0.0,
                "tonearmActiveDeg": 22.0,
                "tonearmEasing": "easeInOutSine",
                "tonearmDurationSec": 0.45,
            },
            "toy_kaiju_singer": {
                "headBobUnits": 2.0,
                "headBobHz": 0.65,
                "headBobMode": "symmetric_plus_minus_units",
                "headBobStopsInReduceMotion": True,
                "jawMode": "vertical_2_frame_discrete_zero_sideways_rotation",
                "jawClosedDeg": 0.0,
                "jawOpenDeg": 0.0,
                "throatSpinDegPerSec": 84.0,
                "mouthRemainsVisiblyOpen": True,
            },
        },
        "reduceMotion": {
            "disableCameraShake": True,
            "shakeScale": 0.0,
            "replaceHardFlashWithSineFade": True,
            "maxFlashHz": 1.2,
            "minIntervalBetweenPulsesSec": 0.72,
            "attractChaseReplacedByBreathHz": 0.45,
            "hudTransition": "fade_0_16s",
            "boardAnimationScale": 0.25,
            "fxScaleMotion": "fade_in_place_fixed_scale_1_0",
            "turntableSpinScale": 0.35,
            "maxTurntableRpmReduceMotion": 16.0,
            "tonearmMotion": "smooth_fade_transition",
            "keepAllGameplayFeedbackClear": True,
        },
    }


def build_rules() -> dict:
    """
    100% original BUILD THE MONSTER BAND + LAST-BALL ENCORE CHANT ruleset.
    Every start, step, reward, cap, reset, tilt, drain, save-resume, and game-over rule is explicit.
    """
    return {
        "ballsPerGame": 3,
        "coreSignature": "BUILD THE MONSTER BAND — every game begins with Drums alone; each recruited bandmate unmutes their synchronized live music stem on the beat, Full Band Multiball is the first time all 4 instruments rock together, and a non-tilted final-ball drain triggers the Crowd Encore Chant!",
        "musicLayers": {
            "syncMode": "sample_locked_parallel_loops",
            "bpm": 148,
            "sampleRateHz": 48000,
            "channels": 2,
            "bitDepth": 16,
            "beatQuantizedFadeMs": 220,
            "stems": [
                {"id": "music_main",         "name": "drums",  "file": "music_stem_drums.wav",  "instrument": "Drums",                    "bandmate": "Sparks the Drummer",  "activeByDefault": True,  "recruitEvent": "ball"},
                {"id": "music_layer_bass",   "name": "bass",   "file": "music_stem_bass.wav",   "instrument": "Fuzz Bass",                "bandmate": "Fuzz the Bassist",    "activeByDefault": False, "recruitEvent": "mode_start:band_bass"},
                {"id": "music_layer_guitar", "name": "guitar", "file": "music_stem_guitar.wav", "instrument": "Electric Guitar",          "bandmate": "Riff the Guitarist",  "activeByDefault": False, "recruitEvent": "mode_start:band_guitar"},
                {"id": "music_layer_lead",   "name": "lead",   "file": "music_stem_lead.wav",   "instrument": "Kaiju Lead + Vocal Roars", "bandmate": "Rex Decibel",         "activeByDefault": False, "recruitEvent": "mode_start:band_vocals"},
            ],
            "fullBandMixTrack": "music_main",
            "fullBandActiveStems": ["drums", "bass", "guitar", "lead"],
            "fullBandMixNote": "FULL BAND MULTIBALL keeps `music_main` (148 BPM) playing continuously with ALL 4 SYNCED STEMS ON (`drums + bass + guitar + lead`) for the entire multiball — never switching away to `music_multiball`!",
            "hypeDuelTrack": "music_multiball",
            "encoreFinaleTrack": "music_wizard",
            "encoreChantTrack": "music_wizard",
            "postTiltRestartRule": "On tilt, all music stems mute immediately (`music: stop`); on next ball serve / launch, active band stems (`music_main` + any carried-over recruited bandmates) restart cleanly from bar 1.",
        },
        "ballSaveSeconds": {
            "ballStart": 11.0,
            "fullBandMultiball": 12.0,
            "hypeDuelMultiball": 9.0,
            "encoreFinale": 18.0,
            "pyroSingleBallDetonation": 10.0,
            "lastBallEncore": 8.0,
            "pauseWhileInPlunger": True,
        },
        "savePostSeconds": {
            "backstageShieldPerk": 16.0,
            "encoreFinale": 18.0,
            "retractOnTiltOrDrain": True,
        },
        "holeHoldMs": {"hole_kaiju_mouth": 640, "hole_stage_vuk": 320, "hole_soundboard_scoop": 780},
        "dropBankResets": {
            "rok": ["bank_complete", "new_ball"],
            "note": "ZERO guarded drop-target pocket! Rex Decibel's wide-open center-stage mouth accepts direct vocal-recruit and solo-jackpot shots at all times.",
        },
        "diverter": {
            "id": "diverter_stage_right",
            "restAngleDeg": 116.0,
            "activeAngleDeg": 146.0,
            "openWhen": "3X Live Instrument Spotlight is on Station 4 ('Kaiju & Vinyl') OR during Crowd Hype Duel Multiball (routes fast right-arch balls directly onto the spinning Vinyl Turntable & Vinyl Spinner).",
            "closeWhen": "When neither condition holds, on ball drain, or immediately on tilt.",
        },
        "tilt": {
            "warningsBeforeTilt": 2,
            "forgiveOneWarningEverySec": 5.0,
            "clearsBonus": True,
            "cancelsBallSave": True,
            "endsActiveMultiballOrEncore": True,
            "retractsPyroAndSavePost": True,
            "mutesMusicUntilNextBall": True,
            "skipsEncoreChantIfFinalBall": True,
        },
        "multiballOverlapPolicy": {
            "simultaneousMultiballsAllowed": False,
            "thirdBandmateDuringHypeDuel": "If the 3rd bandmate is recruited while Crowd Hype Duel is active, their music stem unmutes on the beat immediately (+1,000,000 + lamp_lock_1..3 steady red) and fullBandQueued is set true; the instant Crowd Hype Duel finishes (win or fade/loss), Full Band Multiball automatically erupts (launching up to 3 balls on music_main with all 4 stems live and 12.0 s ball save) so Full Band is NEVER lost!",
            "thirdBandmateDuringFinale": "Band recruitment is PAUSED during Headliner Encore Finale (all 4 instruments are already playing the 172 BPM Finale anthem and the 4-ball 45 s jumping spotlights are the sole active objective), so a 3rd recruit can never be earned and lost when Finale resets currentBandRoster to Drums.",
            "fullBandQueuedOnTilt": "If the player tilts while fullBandQueued is true (queued behind Crowd Hype Duel or post-Finale multi-ball play), fullBandQueued clears to false and currentBandRoster resets cleanly to Drums alone (['drums']), forfeiting the queued Full Band just like tilting out of an active multiball (everRecruitedMembers stays preserved for Last-Ball Encore).",
            "afterFinale45sMultiBall": "When Headliner Encore Finale's strict 45.0 s timer expires with multiple balls still live, normal play continues cleanly without forced drains, and NO new Multiball (Crowd Hype Duel or Full Band) can start until liveBalls returns to 1 (Crowd Hype holds at 99%; if a 3rd bandmate joins during post-Finale multi-ball play it sets fullBandQueued = true and erupts automatically once down to 1 ball). A newly qualified Headliner Encore Finale can start immediately at Soundboard Scoop or Kaiju Mouth even with multiple balls live.",
            "hype100DuringMultiball": "If Crowd Hype reaches 100% while Full Band Multiball, Headliner Encore Finale, or post-Finale multi-ball play is running, Crowd Hype holds at 99% until play returns to 1 ball and the 20.0 s post-Duel cooldown is clear.",
            "finaleDuringMultiball": "Headliner Encore Finale starts IMMEDIATELY upon entering Soundboard Scoop (hole_soundboard_scoop) or Kaiju Mouth (hole_kaiju_mouth) whenever finaleLit is true — even if Full Band Multiball, Crowd Hype Duel, or post-Finale multi-ball play is active or winding down — cleanly concluding the active multiball and topping active balls up to 4!",
        },
        "perBallResetsAndCarryover": {
            "resetsOnBallDrain": [
                "grooveMultiplier (returns to 1X)",
                "bonusMultiplier (returns to 1X)",
                "ampStrobe2xTimer (clears)",
                "riffComboChain (clears)",
                "risingPyroRiser (retracts flush and passive pyroBankPoints resets to 0)",
                "crowdHypePercent (drops to 15% floor if above 15% outside Duel; stays 0% during 20.0 s post-Duel cooldown)",
            ],
            "carriesOverAcrossBalls": [
                "everRecruitedMembers (persistent set across ENTIRE game — never reset by Full Band Multiball, checked for Last-Ball Encore!)",
                "currentBandRoster (Bass, Guitar, Vocals stay in the band across balls until Full Band Multiball finishes)",
                "rampCounts and A-M-P / R-O-K band-recruit progress (carry over across balls until Full Band Multiball starts)",
                "bandCycleCount (number of Full Band Multiballs started this game)",
                "milestonesCompleted (Full Band Live, Sold-Out Stadium, Pyro Showstopper — 0 to 3)",
                "extraBallsAwarded (max 1 per game)",
                "backstageShuffleBag (remaining uncollected perks)",
                "kickbackArmed (stays armed across balls until fired)",
                "litAwards (Extra Ball lit, Backstage Rider lit, Finale lit at Soundboard Scoop)",
                "encoreChantUsed (once per game)",
            ],
        },
        "saveAndResume": {
            "supported": True,
            "savedFields": [
                "score",
                "ball",
                "extraBallsAwarded",
                "bonusMultiplier",
                "grooveMultiplier",
                "drumHitsTowardGroove",
                "everRecruitedMembers",
                "currentBandRoster",
                "bandCycleCount",
                "fullBandQueued",
                "milestonesCompleted",
                "hypeMeterPct",
                "hypeCooldownRemainingSec",
                "spotlightStation",
                "spinnerHalfTurnsTowardSpotlight",
                "ampStrobeRemainingSec",
                "rampCounts",
                "ampHitCount",
                "kaijuMouthHitCount",
                "dropBankStates",
                "standupBankStates",
                "litAwards",
                "backstageShuffleBag",
                "kickbackArmed",
                "pyroRigUp",
                "pyroBankPoints",
                "pyroAddBallsThisMultiball",
                "pyroRaiseCooldownRemainingSec",
                "recruitsSinceLastPyroRise",
                "encoreChantUsed",
                "endOfBallBonusCounts",
            ],
            "endOfBallBonusCountKeys": ["ramps", "bandmatesRecruited", "dropTargets", "standupTargets", "rollovers", "drumBumpers", "pyroDetonations"],
            "checkpoint": "On pause or between balls, persists every field listed in savedFields (including partial progress counters, fullBandQueued, spotlightStation, ampStrobeRemainingSec, and endOfBallBonusCounts) so players resume exact shots, banks, timers, lit awards, band roster, bonus counts, and milestones with zero loss.",
        },
        "characterCheerBehavior": {
            "singleHitOrRampHoldMs": 1400,
            "multiballAndWizardToggleHz": 1.8,
            "appliesTo": ["char_blue_guitarist", "char_yellow_drummer"],
        },
        "grooveMultiplier": {
            "tiers": [1, 2, 4, 6, 8],
            "lamps": ["lamp_mult_2x", "lamp_mult_4x", "lamp_mult_6x", "lamp_mult_8x"],
            "drumHitsPerStep": 4,
            "drumHitThresholds": {"2X": 4, "4X": 8, "6X": 12, "8X": 16},
            "alsoAdvancedBy": ["backstage_shield_groove_perk"],
            "maxCombinedPlayfieldMultiplier": 16,
            "combinedMultiplierCapRule": "Stacked single-shot playfield multipliers (Groove 1X..8X x 3X Active-Station Spotlight x 2X Amp Strobe) are strictly capped at 16X (e.g. a fully stacked 200,000 ramp pays at most 3,200,000) so Band Solos (5M/6.5M/8M/10M) and Band Jam Super (20M+) ALWAYS dominate every single playfield shot under ALL stacks.",
            "resetsOnNewBall": True,
            "multiplies": [
                "individual_base_switches", "bumpers", "slingshot", "rollovers", "spinners",
                "individual_drop_targets", "individual_standup_targets", "captive_guitar_pick",
                "ramps_base",
            ],
            "doesNotMultiply": [
                "bank_completion_bonuses_amp_rok_solo_speakers_stage",
                "riff_combos", "band_solo_jackpots", "band_jam_super", "sold_out_stadium_bonus",
                "pyro_detonation_bank", "encore_spotlight_jackpots", "standing_ovation_bonus",
                "end_of_ball_bonus", "backstage_flat_points",
            ],
        },
        "ampStrobe2x": {
            "multiplier": 2,
            "durationFromOverdriveSkillSec": 15.0,
            "durationFromBackstageRiderSec": 18.0,
            "maxStackedDurationCapSec": 24.0,
            "doubles": [
                "individual_base_switches", "bumpers", "slingshot", "rollovers", "spinners",
                "ramps_base", "bank_completion_bonuses_amp_rok_solo_speakers_stage",
            ],
            "doesNotDouble": [
                "riff_combos", "band_solo_jackpots", "band_jam_super", "encore_spotlight_jackpots",
                "pyro_detonation_bank", "standing_ovation_bonus", "end_of_ball_bonus",
            ],
            "maxBankBonusWithStrobe": 1400000,
            "maxCombinedPlayfieldMultiplier": 16,
            "hudCountdown": "Displays live remaining seconds on baselineStatusDisplay ('AMP STROBE 2X {seconds}S' wide / '{seconds}S 2X' portrait strip) while pulsing lamp_mode_amp_overload at 2.0 Hz.",
            "resetsOnDrainOrTilt": True,
        },
        "buildTheBand": {
            "startingInstrument": "Drums (music_stem_drums.wav — Sparks the Drummer starts active automatically as Member #1 of 4)",
            "drumsCountTowardBand": {
                "drumsStartsAsMember1": True,
                "secondBandmateDefinition": "First recruited bandmate (Bass, Guitar, or Vocals -> 2/4 active bandmates).",
                "twoRecruitedBandmatesDefinition": "2 of the 3 recruitable members (Bass, Guitar, Vocals -> 3/4 active bandmates); tracked permanently in everRecruitedMembers for Last-Ball Encore.",
            },
            "openingGuideOrder": [
                "1. Spell A-M-P (3 letters, OR 4 total hits on A-M-P, OR 2 Crowd-Surf Ramps) -> Fuzz the Bassist joins!",
                "2. Shoot 2 Guitar Fretboard Ramps (or clear R-O-K drops) -> Riff the Guitarist joins!",
                "3. Shoot 2 open Kaiju Mouths -> Rex Decibel joins & ignites FULL BAND MULTIBALL!",
            ],
            "freeOrderAllowed": True,
            "rampCarryover": "Ramp counts, A-M-P / R-O-K progress, and recruited bandmates carry over across balls until Full Band Multiball finishes.",
            "bandmatesToRecruit": {
                "bass": {
                    "event": "mode_start:band_bass",
                    "stem": "stem_bass",
                    "bandmate": "Fuzz the Bassist",
                    "howFirstCycle": "Complete A-M-P standup bank (3 letters) OR 4 total hits across A-M-P targets OR 2 shots up ramp_crowd_surf",
                    "howNextCycles": "Complete A-M-P standup bank OR 5 total hits across A-M-P targets OR 3 shots up ramp_crowd_surf",
                    "recruitPoints": 1000000,
                    "lamp": "lamp_lock_1",
                },
                "guitar": {
                    "event": "mode_start:band_guitar",
                    "stem": "stem_guitar",
                    "bandmate": "Riff the Guitarist",
                    "howFirstCycle": "2 shots up ramp_guitar_fretboard OR complete R-O-K 3-drop bank",
                    "howNextCycles": "3 shots up ramp_guitar_fretboard OR complete R-O-K 3-drop bank",
                    "recruitPoints": 1000000,
                    "lamp": "lamp_lock_2",
                },
                "vocals": {
                    "event": "mode_start:band_vocals",
                    "stem": "stem_lead",
                    "bandmate": "Rex Decibel (Kaiju Lead + Vocal Roars)",
                    "howFirstCycle": "2 direct shots into open hole_kaiju_mouth",
                    "howNextCycles": "3 direct shots into open hole_kaiju_mouth",
                    "recruitPoints": 1000000,
                    "lamp": "lamp_lock_3",
                },
            },
            "fullBandMultiball": {
                "trigger": "Recruiting all 3 bandmates (so all 4 synced stems — Drums, Bass, Guitar, Kaiju Lead + Vocal Roars — rock together continuously on `music_main` at 148 BPM for the ENTIRE multiball! Queued automatically if 3rd member joins during Crowd Hype Duel).",
                "event": "multiball_start:full_band",
                "musicTrack": "music_main",
                "activeStems": ["drums", "bass", "guitar", "lead"],
                "balls": 3,
                "ballSaveSec": 12.0,
                "timed": False,
                "endsWhenBallsReach": 1,
                "milestoneAwarded": "milestone_1_full_band",
                "milestoneRequirement": "Awarded ONLY after completing at least 1 Band Solo (Step 1 Drum Solo or further) during Full Band Multiball — NEVER merely on draining down to 1 ball!",
                "soloRelayOrder": [
                    {
                        "step": 1, "event": "jackpot:solo_drums", "shot": "4 hits in 3-Drum Crescent", "points": 5000000,
                        "drumSoloVisualCue": {
                            "bumpers": ["bumper_drum_snare", "bumper_drum_tom_l", "bumper_drum_cymbal"],
                            "flashers": ["flasher_vuk_right", "flasher_scoop_r"],
                            "indicatorLamps": ["lamp_vinyl_boost", "lamp_roll_stage_3", "lamp_target_speaker_hi", "lamp_target_speaker_sub"],
                            "pattern": "All 3 drum bumper caps + 2 right-stage drum flashers + 4 surrounding drum-ring lamps pulse 2.0 Hz blazing gold.",
                        },
                    },
                    {"step": 2, "event": "jackpot:solo_bass",   "shot": "ramp_crowd_surf",       "points": 6500000, "indicatorLamp": "lamp_shot_crowd_ramp_arrow"},
                    {"step": 3, "event": "jackpot:solo_guitar", "shot": "ramp_guitar_fretboard", "points": 8000000, "indicatorLamp": "lamp_shot_guitar_ramp_arrow"},
                    {"step": 4, "event": "jackpot:solo_vocals", "shot": "hole_kaiju_mouth",      "points": 10000000, "indicatorLamp": "lamp_shot_kaiju_mouth_arrow"},
                ],
                "bandJamSuper": {
                    "event": "jackpot:band_super",
                    "litBy": "Completing all 4 Solo Relay steps",
                    "collectAt": "Any bandmate shot (Drums, Crowd Ramp, Guitar Ramp, or Kaiju Mouth)",
                    "basePoints": 20000000,
                    "incrementPerLoop": 5000000,
                    "soloRelayLoop": "Collecting Band Jam Super immediately resets the Solo Relay back to Step 1 (Drums) for another loop with +5,000,000 escalation on each subsequent Band Jam Super!",
                },
                "onEnd": "Returns to 1-ball play and resets currentBandRoster back to Drums alone (`music_stem_drums.wav`) for the next concert set while preserving persistent everRecruitedMembers for Last-Ball Encore. Fires mode_complete:full_band if >= 1 Band Solo was cleared (locking Milestone #1 permanently), else multiballEnd without awarding Milestone #1.",
            },
        },
        "crowdHypeDuel": {
            "meterRange": [0, 100],
            "idleGraceSec": 5.0,
            "idleDecayPerSec": 2.0,
            "postDuelCooldownSec": 20.0,
            "gains": {"spinnerFullRevolution": 2, "djSpeaker": 8, "captivePick": 9, "ramp": 6, "archSkillShot": 15, "soundboardBase": 6, "backstageCrowdSurfPerk": 20},
            "spotlight3x": {
                "startsWhen": "Active automatically from Ball 1 launch starting on Station 1 (Drums); resets to Drums on each new ball.",
                "endsWhen": "Pauses during Headliner Encore Finale (which runs its own 8.0 s jumping spotlights) and during Last-Ball Encore (which runs flat 2X + Standing Ovations), and turns off on ball drain, tilt, or game over.",
                "rotatesEveryFullSpinnerRevolutions": 8,
                "rotatesEveryHalfTurns": 16,
                "alsoRotatedBy": "Completing both DJ Speakers (target_speaker_hi + target_speaker_sub)",
                "speakerPairOrder": "score_before_rotate — completing both DJ Speakers scores its 700,000 pair bonus first (not tripled by Spotlight), then rotates the 3X Spotlight clockwise to the next station.",
                "triplesOnlyActiveStation": True,
                "maxCombinedPlayfieldMultiplier": 16,
                "doesNotTriple": ["bank_completion_bonuses", "band_solo_jackpots", "band_jam_super", "riff_combos", "pyro_detonation_bank", "end_of_ball_bonus"],
                "stations": [
                    {"id": "drums",       "label": "DRUMS",       "short": "3X DRUMS",  "triples": ["bumper_drum_snare", "bumper_drum_tom_l", "bumper_drum_cymbal", "target_speaker_hi", "target_speaker_sub"]},
                    {"id": "bass_ramp",   "label": "BASS RAMP",   "short": "3X BASS",   "triples": ["ramp_crowd_surf", "target_amp_a", "target_amp_m", "target_amp_p"]},
                    {"id": "guitar_ramp", "label": "GUITAR RAMP", "short": "3X GUITR",  "triples": ["ramp_guitar_fretboard", "drop_rok_r", "drop_rok_o", "drop_rok_k"]},
                    {"id": "kaiju_vinyl", "label": "KAIJU+VINYL", "short": "3X KAIJU",  "triples": ["hole_kaiju_mouth", "spinner_vinyl_record", "hole_stage_vuk"], "opensDiverter": "diverter_stage_right"},
                ],
            },
            "duelMultiball": {
                "trigger": "Crowd Hype reaches 100% during single-ball play after the 20.0 s post-Duel cooldown is clear (held at 99% if another multiball is active).",
                "event": "multiball_start:hype_duel",
                "musicTrack": "music_multiball",
                "balls": 2,
                "ballSaveSec": 9.0,
                "durationSec": 24.0,
                "postDuelCooldownSec": 20.0,
                "startHypePercent": 50,
                "drainPerSec": 6.0,
                "fightBackGains": {"hole_kaiju_mouth": 14, "ramps": 10, "otherSwitchesAndBumpers": 2},
                "winInstant100": {"event": "mode_complete:hype_duel", "condition": "Push Crowd Hype to 100% before 24.0 s ends", "points": 5000000, "title": "CROWD ROAR VICTORY!"},
                "winHold24s": {"event": "mode_complete:hype_duel", "condition": "Hold Crowd Hype >= 50% when the 24.0 s timer expires", "points": 3000000, "title": "DUEL SURVIVAL WIN!"},
                "postWinReset": "Winning IMMEDIATELY resets Crowd Hype Meter to 0% and starts a 20.0 s post-Duel cooldown (also held at 0% until returning to 1 ball) so a second Hype Duel NEVER chains back-to-back; any remaining second ball continues in normal play.",
                "loseEvent": "mode:hype_duel_fade",
                "loseCondition": "Crowd Hype hits 0% OR losing down to 1 ball before 24.0 s without hitting 100% ends the Duel as a loss (`mode:hype_duel_fade` + `multiballEnd`); keeps all points scored, resets Crowd Hype to 0%, and starts the 20.0 s post-Duel cooldown.",
                "milestoneAwardedOnWin": "milestone_2_sold_out_stadium",
            },
        },
        "pyroRiser": {
            "id": "rising_pyro_riser",
            "mechanic": "one_shot_pyro_detonator_stage_shield",
            "riseSeconds": 0.36,
            "holdSeconds": 0.0,
            "timed": False,
            "reboundImpulse": 710.0,
            "pyroRaiseCooldownSec": 12.0,
            "recruitsRequiredToReRaise": 2,
            "maxPyroAddBallsPerMultiball": 1,
            "trigger": "Rises automatically on your first Band Recruit (or after 2 recruits since last Pyro rise) OR completing the A-M-P standup bank, subject to a 12.0 s post-detonation cooldown (NO countdown timer; engine waits until no ball overlaps opening).",
            "stageShieldRole": "While UP, blocks the center-left drain lane AND charges passively (+300,000 per ANY other playfield shot — ramps, drums, spinners, standups, drops, captive pick, Soundboard Scoop, VUK).",
            "baseDetonationPoints": 1500000,
            "passiveChargePerShot": 300000,
            "maxPyroBank": 15000000,
            "chargeAlertThresholdShots": 5,
            "chargeAlertNote": "At 5 passive shots (3,000,000 total bank), all 3 gold stage pips pulse and tower_ending fires 'PYRO CHARGED UP!' as a smash reminder while passive charges continue climbing all the way to the 15,000,000 cap (45 shots).",
            "singleHitDetonation": "A SINGLE direct hit on rising_pyro_riser IMMEDIATELY detonates the entire charged Pyro Bank (1,500,000 base + all charges) + awards instant Add-A-Ball if in multiball (strictly capped at 1 Add-A-Ball per multiball; further detonations in the same multiball award full jackpot + 10.0 s Stage Encore Ball Save instead!) OR 10.0 s Stage Encore Ball Save in single-ball + earns Concert Milestone #3 (PYRO SHOWSTOPPER), then IMMEDIATELY drops flush and begins a 12.0 s re-raise cooldown!",
            "lowerTrigger": "Immediately on 1 direct hit (detonation -> starts 12.0 s cooldown), on ball drain, or on tilt (resets charged Pyro Bank to 0).",
            "climaxEvent": "bonus:tower_super",
            "milestoneAwarded": "milestone_3_pyro_showstopper",
            "chargeLamps": ["lamp_roll_stage_1", "lamp_roll_stage_2", "lamp_roll_stage_3"],
        },
        "skillShot": {
            "name": "Volume Knob Soundcheck",
            "windowSec": 6.0,
            "cancelsOnFirstFlipper": False,
            "allowsFlipperSkillShot": True,
            "archCycleHz": 1.15,
            "flipperSelectableArchBeforeLaunch": True,
            "soundcheckGold": {
                "event": "skill_shot:soundcheck",
                "validSpinners": ["spinner_vinyl_record", "spinner_left_lightning"],
                "spinsRequired": [2, 4],
                "halfTurnsRequired": [4, 9],
                "windowSec": 6.0,
                "points": 950000,
                "reward": "Rip 2-4 spins on EITHER spinner (spinner_left_lightning or spinner_vinyl_record) within 6.0 s of launch -> Auto-lights A and M on A-M-P (leaving wide-open P for a 1-shot Fuzz the Bassist recruit!)",
            },
            "overdriveBlowout": {
                "event": "skill_shot:super",
                "validSpinners": ["spinner_vinyl_record", "spinner_left_lightning"],
                "spinsRequired": 5,
                "halfTurnsRequired": 10,
                "fullPlungeMinHoldSec": 0.90,
                "fullPlungeTriggerSensor": "roll_amp_skill_2",
                "fullPlungeTriggerSensors": ["roll_amp_skill_3", "roll_amp_skill_2", "roll_amp_skill_1", "hole_stage_vuk"],
                "fullPlungeRampWindowSec": 5.0,
                "fullPlungeRampWindowStartsAt": "vuk_eject_or_arch_exit",
                "validRamps": ["ramp_guitar_fretboard", "ramp_crowd_surf"],
                "points": 1750000,
                "reward": "Rip 5+ spins on EITHER spinner within 6.0 s of launch OR make a full-power plunge (>= 0.90 s hold crossing the upper roof arch roll_amp_skill_3/2/1 or hole_stage_vuk) and shoot ramp_guitar_fretboard or ramp_crowd_surf within 5.0 s of VUK eject / arch exit -> Instant Bassist Recruit + 15.0 s 2X Amp Strobe (if Fuzz the Bassist is already recruited, immediately recruits the next unrecruited bandmate — Guitar, then Vocals — or awards +2,500,000 Overdrive Bonus if all 3 are already recruited!)",
            },
            "rooftopArchChord": {
                "event": "skill_shot:arch_chord",
                "target": "lit roll_amp_skill_1..3 (widened r=16..18 along roof track; flipper-selectable before launch or timed on 1.15 Hz cycle; locks on launch)",
                "keepsFlipperSoundcheckWindowOpen": True,
                "points": 550000,
                "reward": "+15% Crowd Hype",
            },
        },
        "backstageRider": {
            "litBy": "Completing 3-Stage Solo Bank (target_solo_1..3) OR R-O-K drop bank.",
            "selectionMode": "5-perk non-repeating shuffle bag (each perk awarded once in random order before reshuffling — never a fixed ladder!).",
            "scoopName": "Soundboard Scoop (hole_soundboard_scoop)",
            "scoopPriorityOrder": [
                "1_start_headliner_encore_finale_immediately_if_qualified_even_during_multiball",
                "2_collect_extra_ball_if_lit",
                "3_award_next_shuffled_backstage_rider_perk_if_lit",
                "4_base_soundboard_scoop_150000_and_6pct_hype",
            ],
            "perksBag": [
                {"id": "instant_bandmate", "name": "INSTANT BANDMATE", "points": 1000000, "effect": "Recruit next unrecruited bandmate immediately (or +2,000,000 if Full Band live)"},
                {"id": "amp_strobe_2x",    "name": "AMP STROBE 2X",    "points": 750000,  "effect": "18 s 2X Amp Strobe scoring"},
                {"id": "pyro_rig_charge",  "name": "PYRO BANK +1.5M",  "points": 600000,  "effect": "Raise One-Shot Pyro Rig immediately (or supercharge active Pyro Bank +1,500,000)"},
                {"id": "shield_groove",    "name": "SHIELD + GROOVE",  "points": 750000,  "effect": "Raise post_encore_save 16 s + advance Groove Multiplier +1 tier"},
                {"id": "crowd_surf_cash",  "name": "CROWD SURF 2.0M",  "points": 2000000, "effect": "+2,000,000 + +20% Crowd Hype"},
            ],
        },
        "savePostBounce": {
            "event": "hit:post_encore_save",
            "awardPoints": 25000,
            "hypePct": 2,
            "multipliedByPlayfieldMultiplier": True,
        },
        "rampRollback": {
            "event": "ramp_rollback",
            "condition": "Ball enters any elevated ramp (passes >= 20% along ramp_guitar_fretboard or ramp_crowd_surf), fails to crest the top, and rolls back down off the entry onto the playfield (min 0.8 s cooldown per ramp).",
            "awardPoints": 45000,
            "hypePct": 3,
            "multipliedByPlayfieldMultiplier": True,
        },
        "kickback": {
            "id": "kickback_amp_left",
            "startsLitOnBall1": True,
            "rearmedBy": ["full_band_multiball_start", "complete_target_solo_bank"],
            "oneShotTurnsOffOnFire": True,
            "impulse": 1160.0,
        },
        "extraBall": {
            "maxPerGame": 1,
            "litBy": "Completing any 2 of the 3 Concert Milestones (Full Band Live [>= 1 Solo], Sold-Out Stadium, Pyro Showstopper).",
            "collectAt": "hole_soundboard_scoop",
            "alreadyCollectedFallbackPoints": 3500000,
        },
        "grandFinale": {
            "name": "Headliner Encore Finale",
            "qualification": "Complete all 3 Concert Milestones (Full Band Live + Sold-Out Stadium + Pyro Showstopper) -> lights lamp_wizard_encore at Soundboard Scoop (hole_soundboard_scoop) or Kaiju Mouth (hole_kaiju_mouth).",
            "startsDuringMultiball": True,
            "preemptsActiveMultiball": True,
            "topUpBallsTo": 4,
            "eventStart": "mode_start:encore_finale",
            "eventEnd": "mode_complete:encore_finale",
            "musicTrack": "music_wizard",
            "balls": 4,
            "timed": True,
            "durationSec": 45.0,
            "ballSaveSec": 18.0,
            "savePostSec": 18.0,
            "spotlightJumpIntervalSec": 8.0,
            "spotlightStations": ["ramp_guitar_fretboard", "ramp_crowd_surf", "hole_kaiju_mouth", "bumper_drum_snare", "captive_guitar_pick"],
            "spotlightEscalationMode": "per_spotlight_hit — tier rises from 6M -> 10M -> 16M -> 25M (cap) ONLY when the player collects a lit Spotlight hit (never on missed 8.0 s jumps).",
            "spotlightEscalation": [6000000, 10000000, 16000000, 25000000],
            "spotlightCap": 25000000,
            "nonSpotlightSwitchFlatPoints": 150000,
            "bandRecruitmentPausedDuringFinale": True,
            "endsWhen": "Strict 45.0 s timer expires OR live balls drop to 1 (whichever comes first).",
            "finaleEndBalls": "When the strict 45.0 s timer expires, Finale spotlight scoring ends cleanly and all remaining active balls continue in normal play (NO forced drain!). No new Multiball starts until liveBalls returns to 1 (a newly qualified Finale can start immediately at Soundboard Scoop or Kaiju Mouth).",
            "onEnd": "Fires mode_complete:encore_finale summary, resets all 3 Concert Milestones and currentBandRoster back to Drums alone so another Finale can be earned (everRecruitedMembers stays preserved for Last-Ball Encore).",
        },
        "lastBallEncoreChant": {
            "oncePerGame": True,
            "encoreRosterMemory": "Engine tracks persistent everRecruitedMembers across the ENTIRE game (separate from resettable currentBandRoster) so Last-Ball Encore checks len(everRecruitedMembers) >= 2 even after Full Band Multiball resets currentBandRoster.",
            "trigger": "Non-tilted drain of final ball (Ball 3, or Extra Ball) when len(everRecruitedMembers) >= 2 — fires AFTER final End-of-Ball Bonus completes.",
            "chantEvent": "multiball_start:encore_chant",
            "chantSeconds": 3.24,
            "encoreStartEvent": "mode_start:encore_ball",
            "encoreBallSaveSec": 8.0,
            "encoreSeconds": 15.0,
            "balls": 1,
            "allShotsMultiplier": 2,
            "standingOvationEvent": "bonus:standing_ovation",
            "standingOvationPoints": 4500000,
            "standingOvationMaxAwards": 4,
            "featureInteractionsDuringEncore": {
                "bandRecruitment": "paused (no 3rd recruit or Full Band Multiball can start during Last-Ball Encore or after its 15 s expires)",
                "crowdHypeDuel": "paused (Crowd Hype meter frozen; no Hype Duel can start)",
                "headlinerEncoreFinale": "paused (cannot start Finale during Last-Ball Encore)",
                "spotlight3x": "paused (replaced by flat 2X Encore scoring + 4.5M Standing Ovations)",
                "pyroRigAndBackstageRider": "paused (no Pyro rise or Backstage Rider during Last-Ball Encore)",
                "litExtraBallAtScoop": "does NOT award another ball; shooting hole_soundboard_scoop while Extra Ball is lit awards +3,500,000 flat Encore Reserve points and clears lamp_extra_ball",
            },
            "onTimerExpire": "Fires mode:encore_expired; ball remains live at 1X until drain (no second bonus tally, and all multiballs/Finale/Extra Ball remain locked off); drain triggers game_over cleanly.",
            "onTiltDuringEncore": "Immediately forfeits Encore (cancelling 8.0 s Encore Ball Save) and triggers game_over.",
        },
        "points": {
            "bumperBase": 50000,
            "slingshot": 18000,
            "dropRokEach": 60000,
            "dropRokBank": 500000,
            "standupAmpEach": 35000,
            "standupAmpBank": 600000,
            "standupSoloEach": 35000,
            "standupSoloBank": 650000,
            "standupSpeakerEach": 40000,
            "standupSpeakerPair": 700000,
            "rolloverBase": 25000,
            "rolloverStageSet": 400000,
            "spinnerPerHalfTurn": 6000,
            "spinnerPerFullRevolution": 12000,
            "captivePickBase": 125000,
            "rampGuitarBase": 200000,
            "rampCrowdSurfBase": 200000,
            "holeKaijuBase": 180000,
            "holeStageVukDirect": 120000,
            "holeSoundboardBase": 150000,
            "savePostBounce": 25000,
            "savePostHypePct": 2,
            "rampRollbackBase": 45000,
            "rampRollbackHypePct": 3,
            "comboShots": ["ramp_crowd_surf", "ramp_guitar_fretboard", "hole_kaiju_mouth", "spinner_left_lightning", "spinner_vinyl_record", "hole_stage_vuk"],
            "subwayExcludedFromCombo": "Automatic hole_kaiju_mouth -> hole_stage_vuk eject AND any spinner_vinyl_record pass within 2.5 s of that eject NEVER increment the Riff Combo chain (a single Kaiju Mouth shot cannot self-trigger a 2-way or 3-way combo!).",
            "comboSteps": [400000, 900000, 1800000, 3000000],
            "comboMaxWay": 5,
            "comboWindowSec": 3.6,
            "comboMultipliedByGroove": False,
            "comboResetsAfterGrand": True,
        },
        "endOfBallBonus": {
            "perRamp": 40000,
            "perBandmateRecruited": 120000,
            "perDropTarget": 15000,
            "perStandupTarget": 12000,
            "perRollover": 8000,
            "perDrumBumper": 6000,
            "perPyroDetonation": 250000,
            "multipliers": [1, 2, 3, 4, 6, 8],
            "advancedBy": ["bank_rok_complete", "roll_stage_1_2_3_complete_when_pyro_down", "backstage_shield_groove_perk"],
            "resetsOnNewBall": True,
            "forfeitedOnTilt": True,
        },
        "milestoneLampMap": {
            "lamp_mode_stage_dive":    "Milestone #1 — FULL BAND LIVE (steady after >= 1 Band Solo cleared in Full Band Multiball; pulses 2.0 Hz during Full Band Multiball)",
            "lamp_mode_guitar_shred":  "Milestone #2 — SOLD-OUT STADIUM (steady after Crowd Hype Duel win; pulses 2.0 Hz during Crowd Hype Duel)",
            "lamp_mode_drum_solo":     "Milestone #3 — PYRO SHOWSTOPPER (steady after One-Shot Pyro Rig detonated; pulses 2.0 Hz while Pyro Rig UP)",
            "lamp_mode_vinyl_scratch": "Crowd Hype 50%+ Ready Meter (steady at >= 50% Hype; pulses 2.0 Hz at >= 75%)",
            "lamp_mode_amp_overload":  "2X Amp Strobe Timer Active (pulses 2.0 Hz while 2X Amp Strobe active)",
            "lamp_mode_kaiju_roar":    "Last-Ball Encore Armed (steady red once len(everRecruitedMembers) >= 2)",
        },
        "lampStates": {
            "group:amp_skill": "cycle_1.15Hz_yellow_while_ball_in_plunger_else_off",
            "group:plunger_chase": "bottom_up_0.11s_chase_while_ball_in_plunger_else_off",
            "group:shot_arrows": "pulse_2.0Hz_when_bandmate_recruit_solo_or_finale_spotlight_lit_steady_on_3x_spotlight_else_off",
            "group:shot_pips": "steady_when_shot_progress_reaches_pip_index_else_off",
            "group:eq_left": "mapped_1to1_by_milestoneLampMap_stage_dive_M1_guitar_shred_M2_drum_solo_M3_vinyl_scratch_hype50_amp_overload_strobe2x",
            "group:eq_right": "steady_blue_yellow_for_live_groove_multiplier_2x_4x_6x_8x_at_4_8_12_16_drum_hits_and_lamp_mode_kaiju_roar_for_last_ball_encore_armed",
            "group:wizard": "pulse_2.0Hz_gold_when_headliner_encore_finale_qualified_or_active_else_off",
            "group:locks": "steady_red_for_each_recruited_bandmate_bass_guitar_vocals_pulse_2.0Hz_during_full_band",
            "group:kaiju_charge": "steady_yellow_for_vocal_recruit_progress_and_encore_spotlight_beats_else_off",
            "group:bank_rok": "steady_red_for_each_standing_rok_drop_off_when_down",
            "group:bank_amp": "steady_yellow_for_each_hit_amp_target_pulse_2.0Hz_on_opening_guide_until_bass_joins",
            "group:bank_solo": "steady_blue_for_each_hit_solo_target_pulse_when_1_left",
            "group:bank_speaker": "steady_purple_for_each_hit_dj_speaker_pulse_2.0Hz_gold_during_drum_solo_step_1",
            "group:stage_lights": "dual_mode_explicit: when rising_pyro_riser is DOWN, steady blue tracks the 3 stage rollovers (clear all 3 for 400K + Bonus X); when rising_pyro_riser is UP, blue progress pauses cleanly and lamps switch to gold/amber Pyro Bank charge pips (1=1-2 shots, 2=3-4 shots, all 3 pulsing 2.0Hz red-gold=5+ supercharged), restoring exact blue rollover progress when Pyro drops",
            "group:lower_lanes": "steady_0.60_during_play_flash_1.0_for_0.35s_when_crossed",
            "group:kickback": "steady_yellow_when_kickback_amp_left_armed_else_off",
            "group:ball_save": "pulse_2.0Hz_red_during_ball_save_and_8s_encore_save_slow_fade_last_3s_else_off",
            "group:extra_ball": "DEDICATED_EXTRA_BALL_ONLY: lamp_extra_ball (yellow starburst) pulses 2.0Hz gold strictly when Extra Ball is lit at hole_soundboard_scoop; Backstage Rider uses lamp_shot_soundboard_arrow + lamp_shot_soundboard_pip_1..2 pulsing 2.0Hz magenta/purple so the two awards NEVER share an ambiguous lamp!",
            "group:jackpots": "pulse_2.0Hz_gold_when_band_jam_super_or_standing_ovation_lit_else_off",
            "group:vinyl": "steady_purple_at_50pct_hype_pulse_2.0Hz_gold_during_drum_solo_step_1_else_off",
            "group:captive": "steady_blue_when_hype_boost_or_spotlight_ready_else_off",
            "group:kaiju": "pulse_2.0Hz_red_whenever_vocal_recruit_vocal_solo_or_encore_spotlight_lit_else_off",
        },
    }


def build_moment_values() -> dict:
    return {
        "band": "number of active Monster Bandmates playing (1 to 4)",
        "hype": "live Crowd Hype Meter percentage (0 to 100)",
        "hype_gain": "Crowd Hype percentage points gained by this shot (e.g. 15 for ROOFTOP CHORD!)",
        "perk": "name of the shuffled Backstage Rider perk awarded",
        "station": "lit Spotlight or Bandmate Solo station name (DRUMS, BASS RAMP, GUITAR RAMP, KAIJU+VINYL, PICK)",
        "station_short": "compact <= 9 char portrait-strip tag for the active Spotlight station (DRUMS, BASS, GUITR, KAIJU)",
    }


def build_moments() -> list[dict]:
    """Every unique moment on Voltage Fang Festival (the 17 shared moments live in moments.json)."""
    return [
        {"event": "skill_shot:soundcheck",       "when": "2 to 4 spins on either spinner within 6 s of launch (Gold Soundcheck)",                           "values": ["points", "band"]},
        {"event": "skill_shot:super",            "when": "5+ spins on either spinner within 6 s OR full-power plunge (>= 0.90 s across roof arch / VUK) into either ramp within 5 s of eject (Overdrive Blowout)", "values": ["points", "seconds"]},
        {"event": "skill_shot:arch_chord",       "when": "plunge rolls through the lit upper roof arch rollover (roll_amp_skill_1..3)",                    "values": ["points", "hype_gain", "hype"]},
        {"event": "mode:band_progress",          "when": "shot advances Bass, Guitar, or Vocals recruit toward joining the band",        "values": ["station", "left"]},
        {"event": "mode_start:band_bass",        "when": "Fuzz the Bassist recruited — stem_bass unmutes on the beat",                   "values": ["points", "band"]},
        {"event": "mode_start:band_guitar",      "when": "Riff the Guitarist recruited — stem_guitar unmutes on the beat",               "values": ["points", "band"]},
        {"event": "mode_start:band_vocals",      "when": "Rex Decibel recruited at Kaiju Mouth — stem_lead (Kaiju vocal roars + lead guitar) unmutes on the beat", "values": ["points", "band"]},
        {"event": "multiball_start:full_band",   "when": "all 4 synced stems live on music_main (148 BPM) — 3-ball Full Band Multiball erupts", "values": ["balls", "band"]},
        {"event": "jackpot:solo_drums",          "when": "Step 1 Drum Solo cleared during Full Band Multiball",                          "values": ["points"]},
        {"event": "jackpot:solo_bass",           "when": "Step 2 Bass Solo cleared on Crowd Ramp during Full Band Multiball",            "values": ["points"]},
        {"event": "jackpot:solo_guitar",         "when": "Step 3 Guitar Solo cleared on Fretboard Ramp during Full Band Multiball",      "values": ["points"]},
        {"event": "jackpot:solo_vocals",         "when": "Step 4 Vocal Solo cleared at Kaiju Mouth during Full Band Multiball",          "values": ["points"]},
        {"event": "jackpot:band_super",          "when": "Band Jam Super collected after completing all 4 solos",                        "values": ["points"]},
        {"event": "mode_complete:full_band",     "when": "Full Band Multiball finishes down to 1 ball",                                  "values": ["total"]},
        {"event": "mode:groove_up",              "when": "Groove Multiplier advances (2X, 4X, 6X, or 8X)",                               "values": ["mult"]},
        {"event": "mode:hype_up",                "when": "Crowd Hype crosses 50% or 75% toward Crowd Hype Duel",                         "values": ["hype"]},
        {"event": "mode:spotlight_shift",        "when": "Vinyl Turntable rotates the 3X Live Instrument Spotlight",                     "values": ["station"]},
        {"event": "multiball_start:hype_duel",   "when": "100% Crowd Hype launches 2-ball 24 s Tug-of-War Crowd Hype Duel",              "values": ["balls", "seconds"]},
        {"event": "mode_complete:hype_duel",     "when": "player wins Crowd Hype Duel for Sold-Out Stadium Bonus",                       "values": ["points"]},
        {"event": "mode:hype_duel_fade",         "when": "Crowd Hype Duel ends early at 0% Hype or 1 ball",                              "values": ["total"]},
        {"event": "tower_rise",                  "when": "One-Shot Pyro Detonator rises on Band Recruit or A-M-P (untimed passive charge shield)", "values": ["points"]},
        {"event": "tower_ending",                "when": "One-Shot Pyro Detonator reaches full passive charge (5+ shots — smash once to blast!)",  "values": ["points"]},
        {"event": "bonus:tower_super",           "when": "single direct hit detonates full Pyro Bank + Add-A-Ball or 10 s Stage Encore Ball Save",  "values": ["points"]},
        {"event": "combo:step",                  "when": "2-Way, 3-Way, or 4-Way Riff Chain scored within 3.6 s (subway excluded)",                "values": ["count", "points"]},
        {"event": "combo:grand",                 "when": "5-Way Voltage Shred cap scored within 3.6 s (3,000,000 flat)",                           "values": ["count", "points"]},
        {"event": "bank:rok",                    "when": "R-O-K drop bank cleared (advances Bonus X, lights Backstage Rider)",           "values": ["points", "bonus_x"]},
        {"event": "bank:amp",                    "when": "A-M-P standup bank cleared (recruits Bass or awards bonus)",                   "values": ["points"]},
        {"event": "bank:solo",                   "when": "3-Stage Solo Bank cleared (arms Kickback + lights Backstage Rider)",           "values": ["points"]},
        {"event": "bank:speakers",               "when": "both DJ Speakers hit (rotates 3X Spotlight + boosts Crowd Hype)",              "values": ["points", "hype"]},
        {"event": "bank:stage_lights",           "when": "all 3 stage rollovers lit while Pyro Rig is down (advances Bonus X)",          "values": ["points", "bonus_x"]},
        {"event": "mode:backstage_lit",          "when": "Shuffled Backstage Rider perk is lit at hole_soundboard_scoop",                "values": []},
        {"event": "mode_start:backstage_rider",  "when": "shuffled Backstage Rider perk collected at hole_soundboard_scoop",             "values": ["perk", "points"]},
        {"event": "mode:amp_strobe",             "when": "2X Amp Strobe scoring timer activates",                                        "values": ["seconds"]},
        {"event": "mode:kickback_lit",           "when": "left outlane Amp Feedback Bounce kickback is armed",                           "values": []},
        {"event": "mode:post_up",                "when": "center Encore Save Post rises",                                                "values": ["seconds"]},
        {"event": "mode:post_down",              "when": "center Encore Save Post retracts",                                             "values": []},
        {"event": "mode:diverter_open",          "when": "upper-right truss diverter opens toward Vinyl Turntable",                      "values": []},
        {"event": "bonus:encore_reserve",        "when": "Extra Ball milestone reached after 1/1 cap (awards 3,500,000 reserve)",        "values": ["points"]},
        {"event": "mode_complete:finale_lit",    "when": "all 3 Concert Milestones cleared — Headliner Encore Finale lit at Soundboard Scoop or Kaiju Mouth", "values": []},
        {"event": "mode_start:encore_finale",    "when": "4-ball strict 45 s Jumping-Spotlight Headliner Encore Finale begins",          "values": ["balls", "seconds"]},
        {"event": "jackpot:encore_spotlight",    "when": "Jumping 8 s Spotlight Call-and-Response hit during Headliner Encore Finale (6M/10M/16M)", "values": ["points", "station"]},
        {"event": "jackpot:super",               "when": "Max-Tier 25M Spotlight Jackpot smashed in Headliner Encore Finale",            "values": ["points"]},
        {"event": "mode_complete:encore_finale", "when": "Headliner Encore Finale ends at 45 s or 1 ball",                               "values": ["total"]},
        {"event": "multiball_start:encore_chant","when": "non-tilted final-ball drain triggers once-per-game Crowd Encore Chant",        "values": ["band", "seconds"]},
        {"event": "mode_start:encore_ball",      "when": "1-ball 15 s 2X Last-Chance Encore launches onto rooftop",                      "values": ["seconds"]},
        {"event": "bonus:standing_ovation",      "when": "lit bandmate shot smashed during Last-Chance Encore",                          "values": ["points", "station"]},
        {"event": "mode:encore_expired",         "when": "15 s Encore multiplier expires (ball stays live at 1X until drain)",           "values": []},
        {"event": "hit:post_encore_save",        "when": "Ball bounces off the raised center post_encore_save (+25,000 base points + 2% Crowd Hype)", "values": []},
        {"event": "ramp_rollback",               "when": "Ball climbs >= 20% up any elevated ramp and rolls back down without cresting (+45,000 base points + 3% Crowd Hype)", "values": []},
    ]


def build_how_to_play() -> list[dict]:
    """6 crisp ALL-CAPS pages (Page 1 splits touch vs Mac/hardware keyboard cleanly; ALWAYS 'NUDGE', pure body_ice ASCII 32..95)."""
    p1_touch = (
        "FLIP BOTTOM SIDES: SOFT TAP OR SMACK HARD - HOLD LAUNCH TO PLUNGE - TAP NUDGE TO SHAKE (2 WARNINGS BEFORE TILT; CANCELS BALL SAVE).\n\n"
        "SKILL SHOTS: HIT LIT ROOF ARCH (+15% HYPE), RIP 2-4 SPINS ON EITHER SPINNER IN 6S FOR 950K + A & M LIT, "
        "OR RIP 5+ SPINS / FULL PLUNGE + RAMP IN 5S FOR OVERDRIVE RECRUIT + 15S 2X STROBE!"
    )
    p1_desktop = (
        "FLIP: Z, / OR LEFT/RIGHT SHIFT.\n"
        "LAUNCH: HOLD & RELEASE SPACE. NUDGE: X, . OR UP (2 WARNINGS BEFORE TILT; CANCELS BALL SAVE). PAUSE: ESC, P OR F3.\n\n"
        "SKILL SHOTS: HIT LIT ROOF ARCH (+15% HYPE), RIP 2-4 SPINS ON EITHER SPINNER IN 6S FOR 950K + A & M LIT, "
        "OR RIP 5+ SPINS / FULL PLUNGE + RAMP IN 5S FOR OVERDRIVE RECRUIT + 15S 2X STROBE!"
    )
    pages = [
        {
            "title": "1/6  CONTROLS & SKILL SHOTS",
            "text": p1_touch,
            "textTouch": p1_touch,
            "textDesktop": p1_desktop,
        },
        {
            "title": "2/6  BUILD THE MONSTER BAND",
            "text": "START WITH DRUMS ALONE. RECRUIT FUZZ THE BASSIST (A-M-P BANK, 4 A-M-P HITS, OR 2 CROWD RAMPS), RIFF THE GUITARIST (2 FRETBOARD RAMPS OR R-O-K DROPS), AND REX DECIBEL VOCALS (2 KAIJU MOUTHS).\n\nEACH RECRUIT ADDS THEIR LIVE INSTRUMENT ON THE BEAT! ALL 4 IGNITE 3-BALL FULL BAND MULTIBALL WITH 5M-10M SOLOS + 20M SUPER!",
        },
        {
            "title": "3/6  PYRO SHIELD & GROOVE X",
            "text": "COMPLETING A-M-P OR RECRUITING BANDMATES RAISES THE UNTIMED ONE-SHOT PYRO DETONATOR (12S COOLDOWN). IT GUARDS THE CENTER-LEFT LANE AND CHARGES +300K PER PLAYFIELD SHOT.\n\nONE HIT DETONATES IT FOR UP TO 1 ADD-A-BALL PER MULTIBALL OR 10S STAGE SAVE! EVERY 4 DRUMS (4/8/12/16) BOOSTS GROOVE 2X-8X!",
        },
        {
            "title": "4/6  HYPE DUEL & COMBOS",
            "text": "SPINNERS, SPEAKERS, AND CAPTIVE PICK PUMP CROWD HYPE TO 100% FOR 2-BALL 24S CROWD HYPE DUEL STARTING AT 50%. HIT 100% FOR 5M VICTORY OR HOLD 50%+ FOR 3M!\n\nEVERY 8 FULL SPINNER TURNS ROTATES THE 3X STATION SPOTLIGHT (DRUMS, BASS, GUITAR, KAIJU+VINYL). LINK SHOTS IN 3.6S FOR RIFF COMBOS UP TO 3M!",
        },
        {
            "title": "5/6  SCOOP, BANKS & KICKBACK",
            "text": "CLEAR 3-STAGE SOLO BANK OR R-O-K DROPS TO LIGHT A 5-PERK SHUFFLED BACKSTAGE RIDER AT SOUNDBOARD SCOOP (INSTANT BANDMATE, 18S 2X STROBE, +1.5M PYRO, 16S SHIELD + GROOVE X, OR 2M + 20% HYPE).\n\nSOLO BANK ALSO RE-ARMS LEFT OUTLANE KICKBACK. R-O-K DROPS AND STAGE ROLLOVERS ADVANCE END-OF-BALL BONUS X UP TO 8X!",
        },
        {
            "title": "6/6  FINALE & ENCORE",
            "text": "CLEAR A BAND SOLO, WIN HYPE DUEL, AND TRIGGER PYRO DETONATION TO LIGHT HEADLINER FINALE AT SOUNDBOARD SCOOP OR KAIJU MOUTH (4 BALLS, 45S, 6M-25M JUMPING SPOTLIGHTS)! ANY 2 LIGHT EXTRA BALL AT SCOOP.\n\nDRAINING YOUR FINAL BALL WITH 2+ RECRUITED BANDMATES TRIGGERS THE CROWD ENCORE CHANT FOR A 15S 2X LAST-CHANCE BALL WITH 8S SAVE AND 4.5M OVATIONS!",
        },
    ]
    for p in pages:
        assert p["title"] == p["title"].upper(), f"howToPlay title not ALL CAPS: {p['title']!r}"
        assert len(p["title"]) <= 28, f"howToPlay title > 28 chars: {p['title']!r} ({len(p['title'])})"
        for fld in ("text", "textTouch", "textDesktop"):
            if fld not in p:
                continue
            body = p[fld]
            assert body == body.upper(), f"howToPlay {fld} not ALL CAPS: {p['title']!r}"
            assert all(c == "\n" or 32 <= ord(c) <= 95 for c in p["title"] + body), f"Non-body_ice glyph in howToPlay {fld}: {p['title']!r}"
            assert "BUMP" not in body, f"Forbidden 'BUMP' in howToPlay {fld}: {p['title']!r}"
            assert "SLASH" not in body and "DOT" not in body, f"Forbidden SLASH/DOT spelling in howToPlay {fld}: {p['title']!r}"
            assert len(body) <= 369, f"howToPlay {fld} > 369 chars: {p['title']!r} ({len(body)})"
    return pages


def _show(
    sid: str,
    triggers,
    seconds: float,
    priority: int,
    tracks: list,
    loop: bool = False,
    music: str | None = None,
    cancel_on: list[str] | None = None,
    demo_rising: str | None = None,
    demo_balls: list | None = None,
    demo_score: tuple[int, int] | None = None,
    demo_values: dict | None = None,
) -> dict:
    d = {
        "id": sid,
        "seconds": seconds,
        "loop": loop,
        "priority": priority,
        "releaseToBaseline": True,
        "tracks": tracks,
    }
    if isinstance(triggers, list):
        d["triggers"] = triggers
    else:
        d["trigger"] = triggers
    if music:
        d["music"] = music
    if cancel_on:
        d["cancelOnEvents"] = cancel_on
    if demo_rising is not None:
        d["demoRisingState"] = demo_rising
    if demo_balls:
        d["demoBalls"] = demo_balls
    if demo_score:
        d["demoScoreStart"], d["demoScoreEnd"] = demo_score
    if demo_values:
        d["demoValues"] = demo_values
    return d


def _vis_len(s: str) -> int:
    out = s
    for k, v in (
        ("{points}", "6,000,000"), ("{total}", "38,400,000"), ("{best}", "64,280,500"),
        ("{base}", "480,000"), ("{perk}", "AMP STROBE 2X"), ("{seconds}", "45"),
        ("{bonus_x}", "8"), ("{mult}", "8"), ("{ball}", "3"), ("{balls}", "4"),
        ("{count}", "4"), ("{left}", "3"), ("{band}", "4"), ("{hype}", "100"), ("{hype_gain}", "15"),
        ("{station}", "GUITAR RAMP"), ("{canisters}", "3"), ("{extra_balls}", "1"),
    ):
        out = out.replace(k, v)
    return len(out)


def _hud(
    seconds: float,
    title: str,
    subtitle: str,
    ball_text: str,
    strip_badge: str,
    color: str = "blue",
    hz: float = 1.8,
    jewels: str = "chase",
    marquee: float = 1.8,
    board_mode: str = "message_bay",
    transition: str = "wipe_left",
    strip_title: str | None = None,
    strip_subtitle: str | None = None,
    replaces_score: bool = False,
    replaces_score_sec: float | None = None,
    board_fx: str | None = None,
    board_anim: str | None = None,
) -> dict:
    """
    120 Hz LED Status Board track (policy v2.4):
      - ZERO blind `[:9]` slicing! Every show provides an explicit crisp <= 9 char `strip_badge`.
      - EVERY wide-panel line strictly <= 20 visible chars (ZERO overflow!).
      - EVERY phone strip line strictly <= 16 (title), <= 18 (subtitle), <= 9 (badge), zero broken braces!
    """
    st = strip_title if strip_title is not None else title
    ss = strip_subtitle if strip_subtitle is not None else subtitle
    sb = strip_badge

    assert "{" not in sb or sb.count("{") == sb.count("}"), f"Broken brace in stripBadge: {sb!r}"
    assert "{" not in st or st.count("{") == st.count("}"), f"Broken brace in stripTitle: {st!r}"
    assert "{" not in ss or ss.count("{") == ss.count("}"), f"Broken brace in stripSubtitle: {ss!r}"
    assert _vis_len(title) <= 20, f"title > 20 visible chars: {title!r} ({_vis_len(title)})"
    assert _vis_len(subtitle) <= 20, f"subtitle > 20 visible chars: {subtitle!r} ({_vis_len(subtitle)})"
    assert _vis_len(st) <= 16, f"stripTitle > 16 visible chars: {st!r} ({_vis_len(st)})"
    assert _vis_len(ss) <= 18, f"stripSubtitle > 18 visible chars: {ss!r} ({_vis_len(ss)})"
    assert _vis_len(sb) <= 9, f"stripBadge > 9 visible chars: {sb!r} ({_vis_len(sb)})"

    h = {
        "t": 0.0,
        "seconds": seconds,
        "ballText": ball_text,
        "title": title,
        "subtitle": subtitle,
        "stripTitle": st,
        "stripSubtitle": ss,
        "stripBadge": sb,
        "boardMode": board_mode,
        "transition": transition,
        "replacesScoreOnWidePanel": bool(replaces_score and board_mode == "full_board_takeover"),
        "replacesScoreOnPortraitStrip": bool(replaces_score),
        "tubePulseColor": color,
        "tubePulseHz": hz,
        "jewelPattern": jewels,
        "marqueeHz": marquee,
    }
    if replaces_score:
        if board_mode == "full_board_takeover":
            hold = round(min(2.40, seconds), 2)
            h["widePanelTakeoverHoldSec"] = hold
            h["stripPhaseMode"] = "even_50_50_two_phase_split"
            h["stripHoldSec"] = round(min(1.80, seconds), 2)
        else:
            hold = replaces_score_sec if replaces_score_sec is not None else round(min(1.40, max(1.10, seconds)), 2)
            hold = min(hold, seconds)
            h["stripPhaseMode"] = "single_phase_only"
            h["stripHoldSec"] = round(min(1.40, hold), 2)
    else:
        hold = replaces_score_sec if replaces_score_sec is not None else round(min(1.20, seconds), 2)
        hold = min(hold, seconds)
        h["stripPhaseMode"] = "single_phase_only"
        h["stripHoldSec"] = round(min(1.20, hold), 2)
    if board_fx:
        h["boardFx"] = board_fx
    if board_anim:
        h["boardAnim"] = board_anim
    return {"hud": h}


def build_shows_and_messages() -> tuple[list[dict], dict]:
    """Build ALL Voltage Fang Festival 120 Hz shows (blazing stadium lighting, ZERO popups) + unified messages."""
    shows = []
    messages = {}

    def reg_msg(event: str, line1: str, line2: str, seconds: float, priority: int, color: str):
        assert _vis_len(line1) <= 20, f"msg line1 > 20: {event} -> {line1!r}"
        assert _vis_len(line2) <= 20, f"msg line2 > 20: {event} -> {line2!r}"
        messages[event] = {
            "trigger": event,
            "line1": line1,
            "line2": line2,
            "seconds": seconds,
            "priority": priority,
            "color": color,
        }

    # =========================================================================
    # A. 17 SHARED LIFECYCLE MOMENTS (148 BPM stadium concert light choreography!)
    # =========================================================================
    # 1. Attract (7.5 s exact loop, 24 RPM -> 3.000 vinyl revolutions)
    shows.append(_show(
        "attract", "attract", 7.5, 1, loop=True, cancel_on=["start"], demo_rising="down",
        demo_score=(64280500, 64280500), demo_values={"best": "64,280,500"},
        tracks=[
            {"gi": [[0.0, 0.28, "purple"], [1.875, 0.88, "cyan"], [3.75, 0.32, "purple"], [5.625, 0.92, "magenta"], [7.5, 0.28, "purple"]], "easing": "easeInOutSine"},
            {"lamps": "group:eq_left", "order": "bottom_up", "t": 0.0, "step": 0.14, "hold": 0.36, "fadeOut": 0.24, "repeats": 3, "repeatInterval": 2.2, "palette": ["purple", "blue", "red", "yellow", "blue"]},
            {"lamps": "group:eq_right", "order": "bottom_up", "t": 0.25, "step": 0.14, "hold": 0.36, "fadeOut": 0.24, "repeats": 3, "repeatInterval": 2.2, "palette": ["blue", "blue", "yellow", "yellow", "red"]},
            {"lamps": "group:shot_arrows", "order": "clockwise", "origin": [260, 480], "t": 0.3, "step": 0.22, "hold": 0.44, "fadeOut": 0.28, "repeats": 3, "repeatInterval": 2.3},
            {"lamps": "group:plunger_chase", "order": "bottom_up", "t": 0.0, "step": 0.16, "hold": 0.24, "fadeOut": 0.20, "repeats": 4, "repeatInterval": 1.8, "color": "yellow"},
            {"flashers": ALL_FLASHERS, "order": "clockwise", "origin": [288, 440], "t": 0.2, "step": 0.36, "hold": 0.16, "fadeOut": 0.22, "repeats": 2, "repeatInterval": 3.6, "intensity": 0.92, "bloomRadius": 124.0},
            {"toy": "toy_vinyl_turntable", "rpm": [[0.0, 24.0], [7.5, 24.0]], "easing": "linear"},
            {"sprite": "char_blue_guitarist", "frame": "encore_cheer", "t": 1.5, "seconds": 1.7},
            {"sprite": "char_yellow_drummer", "frame": "encore_cheer", "t": 4.5, "seconds": 1.7},
            _hud(
                7.5, "VOLTAGE FANG", "FESTIVAL - ROCK ON", "BEST {best}", "ROCK ON!",
                "purple", 1.2, "chase", 1.5,
                board_mode="message_bay", transition="fade",
                strip_title="VOLTAGE FANG", strip_subtitle="FESTIVAL",
                replaces_score=False, board_anim="eq_spectrum_wave",
            ),
        ],
    ))
    reg_msg("attract", "VOLTAGE FANG", "FESTIVAL - ROCK ON", 3.0, 1, "purple")

    # 2. New Game Start (2.03 s = 5 beats at 148 BPM, starts synced Drums stem + crisp 1st-goal guidance!)
    shows.append(_show(
        "table_start", "start", 2.03, 1, music="music_main", demo_score=(0, 0), demo_values={"ball": "1"},
        tracks=[
            {"gi": [[0.0, 0.22, "purple"], [0.40, 0.88, "cyan"], [1.35, 0.54], [2.03, 0.40]], "easing": "easeOutCubic"},
            {"lamps": STAGE_PERIMETER_LAMPS, "order": "bottom_up", "t": 0.04, "step": 0.020, "hold": 0.34, "fadeOut": 0.28, "palette": ["blue", "yellow", "red", "purple"]},
            {"flashers": ["flasher_roof_left", "flasher_kaiju_top", "flasher_vinyl_top"], "order": "simultaneous", "t": 0.36, "hold": 0.22, "fadeOut": 0.30, "color": "cyan", "intensity": 0.92, "bloomRadius": 122.0},
            {"music": "music_main", "t": 0.0},
            {"sound": "sfx_soundboard_scoop", "t": 0.04},
            _hud(
                2.03, "BUILD THE BAND!", "1ST: A-M-P -> BASS!", "BALL {ball}", "HIT AMP!",
                "blue", 1.8, "chase", 2.0,
                board_mode="message_bay", transition="wipe_left",
                strip_title="BUILD THE BAND!", strip_subtitle="1ST: SPELL A-M-P!",
                replaces_score=False, board_fx="fx_ripple", board_anim="eq_spectrum_wave",
            ),
        ],
    ))
    reg_msg("start", "BUILD THE BAND!", "1ST: A-M-P -> BASS!", 2.03, 1, "blue")

    # 3. Ball Waiting at Plunger (2.84 s = 7 beats @ 148 BPM; clear opening player cue + restarts music_main cleanly after tilt!)
    shows.append(_show(
        "ball_serve", "ball", 2.84, 1, loop=True, music="music_main", cancel_on=["launch", "tilt", "game_over"],
        demo_values={"ball": "2"},
        tracks=[
            {"gi": [[0.0, 0.36], [1.42, 0.50, "cyan"], [2.84, 0.36]], "easing": "easeInOutSine"},
            {"lamps": "group:plunger_chase", "order": "bottom_up", "t": 0.0, "step": 0.14, "hold": 0.24, "fadeOut": 0.18, "repeats": 3, "repeatInterval": 0.94, "color": "yellow"},
            {"lamps": "group:amp_skill", "order": "left_to_right", "t": 0.0, "step": 0.24, "hold": 0.26, "fadeOut": 0.18, "repeats": 3, "repeatInterval": 0.94, "color": "yellow"},
            {"lamps": "group:bank_amp", "order": "simultaneous", "t": 0.0, "hold": 0.40, "fadeOut": 0.20, "repeats": 3, "repeatInterval": 0.94, "color": "yellow"},
            {"music": "music_main", "t": 0.0},
            {"sound": "sfx_ball_serve", "t": 0.0},
            _hud(
                2.84, "BALL {ball} READY", "BUILD THE BAND!", "BALL {ball}", "B{ball} GO!",
                "yellow", 1.4, "chase", 1.6,
                board_mode="message_bay", transition="fade",
                strip_title="BALL {ball} READY", strip_subtitle="BUILD THE BAND!",
                replaces_score=False, board_anim="band_bass_groove",
            ),
        ],
    ))
    reg_msg("ball", "BALL {ball} READY", "BUILD THE BAND!", 2.84, 1, "yellow")

    # 4. Launch (Amp-Cannon plunge)
    shows.append(_show(
        "launch", "launch", 0.72, 3,
        tracks=[
            {"gi": [[0.0, 0.40], [0.16, 0.68, "yellow"], [0.72, 0.40]], "easing": "easeOutCubic"},
            {"lamps": "group:plunger_chase", "order": "bottom_up", "t": 0.0, "step": 0.05, "hold": 0.14, "fadeOut": 0.14, "color": "yellow"},
            {"flashers": ["flasher_vinyl_top"], "order": "simultaneous", "t": 0.08, "hold": 0.12, "fadeOut": 0.18, "color": "yellow", "intensity": 0.90, "bloomRadius": 94.0},
            {"fx": "fx_spark_2", "at": [473, 608], "t": 0.02, "seconds": 0.26, "color": "yellow", "scale": [0.7, 1.3]},
            {"shake": {"t": 0.0, "seconds": 0.14, "amp": 3.0, "freq": 2.0, "waveform": "single_recoil_kick"}},
            {"sound": "sfx_launch", "t": 0.0},
        ],
    ))

    # 5. Nudge
    shows.append(_show(
        "nudge", "nudge", 0.34, 3,
        tracks=[
            {"gi": [[0.0, 0.48], [0.06, 0.22], [0.34, 0.48]], "easing": "easeOutQuad"},
            {"shake": {"t": 0.0, "seconds": 0.16, "amp": 4.2, "freq": 2.0, "waveform": "single_recoil_kick"}},
            {"sound": "sfx_nudge", "t": 0.0},
        ],
    ))

    # 6. Tilt Warning 1 (DARK & OMINOUS dip — NEVER brighter than an award!)
    shows.append(_show(
        "tilt_warn_1", "tilt:warn_1", 1.22, 6,
        tracks=[
            {"gi": [[0.0, 0.40], [0.16, 0.14, "amber"], [0.75, 0.18, "amber"], [1.22, 0.40]], "easing": "easeOutCubic"},
            {"flashers": ["flasher_amp_left", "flasher_scoop_r"], "order": "simultaneous", "t": 0.0, "hold": 0.14, "fadeOut": 0.20, "color": "amber", "intensity": 0.72, "bloomRadius": 88.0},
            {"shake": {"t": 0.0, "seconds": 0.18, "amp": 4.6, "freq": 2.0, "waveform": "single_recoil_kick"}},
            {"sound": "sfx_nudge", "t": 0.0},
            _hud(
                1.22, "AMP OVERLOAD!", "CAREFUL!", "WARNING", "EASY!",
                "amber", 2.0, "strobe", 2.0,
                board_mode="strip_banner", transition="vertical_flip",
                strip_title="CAREFUL! WARN 1", strip_subtitle="CAREFUL!",
                replaces_score=True, replaces_score_sec=1.22, board_anim="amp_short_static",
            ),
        ],
    ))
    reg_msg("tilt:warn_1", "AMP OVERLOAD!", "CAREFUL!", 1.22, 6, "amber")

    # 7. Tilt Warning 2 (DARKER red warning — distinct 1.24 s cadence, phone strip shows "NEXT NUDGE TILTS"!)
    shows.append(_show(
        "tilt_warn_2", "tilt:warn_2", 1.24, 6,
        tracks=[
            {"gi": [[0.0, 0.40], [0.10, 0.08, "red"], [0.90, 0.12, "red"], [1.24, 0.40]], "easing": "easeOutCubic"},
            {"flashers": ["flasher_amp_left", "flasher_scoop_r"], "order": "simultaneous", "t": 0.0, "hold": 0.07, "fadeOut": 0.11, "color": "red", "intensity": 0.72, "bloomRadius": 52.0},
            {"shake": {"t": 0.0, "seconds": 0.18, "amp": 5.4, "freq": 2.0, "waveform": "single_recoil_kick"}},
            {"sound": "sfx_nudge", "t": 0.0},
            _hud(
                1.24, "FINAL WARNING!", "ONE MORE TILTS", "DANGER!", "DANGER!",
                "red", 2.0, "strobe", 2.2,
                board_mode="strip_banner", transition="zoom_slam",
                strip_title="NEXT NUDGE TILTS", strip_subtitle="ONE MORE TILTS",
                replaces_score=True, replaces_score_sec=1.24, board_anim="amp_short_static",
            ),
        ],
    ))
    reg_msg("tilt:warn_2", "FINAL WARNING!", "ONE MORE TILTS", 1.24, 6, "red")

    # 8. Tilt Lockout (Policy v2.4 canonical copy 2.2 s, stops music until next ball!)
    shows.append(_show(
        "tilt_short_circuit", "tilt", 2.2, 10,
        tracks=[
            {"gi": [[0.0, 0.85, "red"], [0.16, 0.04], [2.2, 0.08]], "easing": "easeOutQuad"},
            {"lamps": "all", "order": "simultaneous", "t": 0.0, "hold": 0.12, "fadeOut": 0.20, "color": "red"},
            {"flashers": ["flasher_eq_crown", "flasher_kaiju_top"], "order": "simultaneous", "t": 0.0, "hold": 0.14, "fadeOut": 0.18, "color": "red", "intensity": 0.95, "bloomRadius": 124.0},
            {"shake": {"t": 0.0, "seconds": 0.22, "amp": 5.8, "freq": 2.0, "waveform": "single_recoil_kick"}},
            {"music": "stop", "t": 0.0},
            {"sound": "sfx_tilt", "t": 0.0},
            _hud(
                2.2, "TILT!", "BONUS LOST", "TILT!", "LOCKED!",
                "red", 1.6, "strobe", 1.8,
                board_mode="full_board_takeover", transition="zoom_slam",
                strip_title="TILT!", strip_subtitle="BONUS LOST",
                replaces_score=True, board_anim="amp_short_static",
            ),
        ],
    ))
    reg_msg("tilt", "TILT!", "BONUS LOST", 2.2, 10, "red")

    # 9. Ball Save Ending
    shows.append(_show(
        "ball_save_ending", "ball_save:ending", 1.15, 5,
        tracks=[
            {"gi": [[0.0, 0.40], [0.25, 0.74, "amber"], [1.15, 0.40]], "easing": "easeOutCubic"},
            {"lamps": ["lamp_shoot_again"], "order": "simultaneous", "t": 0.0, "hold": 0.22, "fadeOut": 0.18, "repeats": 2, "repeatInterval": 0.46, "color": "red"},
            {"flashers": ["flasher_eq_crown", "flasher_sling_r"], "order": "simultaneous", "t": 0.08, "hold": 0.16, "fadeOut": 0.24, "color": "amber", "intensity": 0.90, "bloomRadius": 118.0},
            {"sound": "sfx_ball_save_ending", "t": 0.0},
            _hud(
                1.15, "SHIELD FADING", "KEEP BALL ALIVE", "SAVE LOW", "HURRY!",
                "amber", 2.0, "chase", 2.0,
                board_mode="strip_banner", transition="fade",
                strip_title="SHIELD FADING", strip_subtitle="SAVE ENDING",
                replaces_score=True, replaces_score_sec=1.15,
            ),
        ],
    ))
    reg_msg("ball_save:ending", "SHIELD FADING", "KEEP BALL ALIVE", 1.15, 5, "amber")

    # 10. Ball Save (Policy v2.4 canonical copy 1.8 s — distinct EQ wave + double pulse!)
    shows.append(_show(
        "ball_save_rescue", "ball_save", 1.8, 6,
        tracks=[
            {"gi": [[0.0, 0.20, "red"], [0.16, 0.94, "red"], [0.76, 0.38, "purple"], [1.32, 0.78, "cyan"], [1.8, 0.40]], "easing": "easeOutCubic"},
            {"lamps": ["lamp_shoot_again", "group:eq_left", "group:eq_right"], "order": "bottom_up", "t": 0.0, "step": 0.07, "hold": 0.24, "fadeOut": 0.18, "color": "red"},
            {"flashers": ["flasher_eq_crown", "flasher_sling_r", "flasher_amp_left", "flasher_scoop_r"], "order": "left_to_right", "t": 0.06, "step": 0.09, "hold": 0.08, "fadeOut": 0.11, "color": "red", "intensity": 0.78, "bloomRadius": 56.0},
            {"fx": "fx_jackpot_ring", "at": [250, 846], "t": 0.04, "seconds": 0.44, "color": "red", "scale": [0.5, 2.0]},
            {"sound": "sfx_ball_saved", "t": 0.0},
            _hud(
                1.8, "BALL SAVED!", "SHOOT AGAIN", "BALL SAVED", "BACK IN",
                "red", 2.0, "burst", 2.2,
                board_mode="strip_banner", transition="zoom_slam",
                strip_title="BALL SAVED!", strip_subtitle="SHOOT AGAIN",
                replaces_score=True, replaces_score_sec=1.4, board_fx="fx_ripple", board_anim="encore_chant_crowd",
            ),
        ],
    ))
    reg_msg("ball_save", "BALL SAVED!", "SHOOT AGAIN", 1.8, 6, "red")

    # 11. Shoot Again Serve
    shows.append(_show(
        "shoot_again_encore", "shoot_again", 1.62, 7, demo_values={"ball": "2"},
        tracks=[
            {"gi": [[0.0, 0.36, "yellow"], [0.32, 0.88, "yellow"], [1.10, 0.62], [1.62, 0.40]], "easing": "easeOutCubic"},
            {"lamps": ["lamp_shoot_again", "lamp_extra_ball", "group:plunger_chase", "group:eq_right"], "order": "bottom_up", "t": 0.0, "step": 0.04, "hold": 0.38, "fadeOut": 0.26, "color": "yellow"},
            {"flashers": ["flasher_roof_left", "flasher_kaiju_top", "flasher_vinyl_top"], "order": "simultaneous", "t": 0.10, "hold": 0.24, "fadeOut": 0.32, "color": "yellow", "intensity": 0.94, "bloomRadius": 124.0},
            {"sound": "sfx_extra_ball", "t": 0.0},
            _hud(
                1.62, "SHOOT AGAIN!", "EXTRA BALL!", "BALL {ball}", "FREE GO!",
                "yellow", 2.0, "burst", 2.2,
                board_mode="full_board_takeover", transition="zoom_slam",
                strip_title="SHOOT AGAIN!", strip_subtitle="EXTRA BALL!",
                replaces_score=True, board_fx="fx_jackpot_ring", board_anim="band_guitar_shred",
            ),
        ],
    ))
    reg_msg("shoot_again", "SHOOT AGAIN!", "EXTRA BALL!", 1.62, 7, "yellow")

    # 12. Extra Ball Lit (Compact local Scoop cue — dedicated lamp_extra_ball gold starburst, strictly smaller than Band Recruit!)
    shows.append(_show(
        "extra_ball_lit", "extra_ball:lit", 1.35, 5,
        tracks=[
            {"gi": [[0.0, 0.40], [0.24, 0.60, "amber"], [0.95, 0.48], [1.35, 0.40]], "easing": "easeOutCubic"},
            {"lamps": ["lamp_extra_ball"], "order": "simultaneous", "t": 0.0, "hold": 0.44, "fadeOut": 0.26, "color": "yellow"},
            {"flashers": ["flasher_scoop_r"], "order": "simultaneous", "t": 0.06, "hold": 0.14, "fadeOut": 0.18, "color": "amber", "intensity": 0.80, "bloomRadius": 78.0},
            {"sound": "sfx_soundboard_scoop", "t": 0.0},
            _hud(
                1.35, "EXTRA BALL LIT!", "SOUNDBOARD SCOOP!", "SOUNDBOARD", "EB LIT!",
                "yellow", 2.0, "chase", 2.0,
                board_mode="strip_banner", transition="wipe_left",
                strip_title="EB: SOUNDBOARD!", strip_subtitle="SOUNDBOARD SCOOP!",
                replaces_score=True, replaces_score_sec=1.35,
            ),
        ],
    ))
    reg_msg("extra_ball:lit", "EXTRA BALL LIT!", "SOUNDBOARD SCOOP!", 1.35, 5, "yellow")

    # 13. Extra Ball Awarded (Max 1 per game — Warm Stage Amber/Gold right-wing celebration!)
    shows.append(_show(
        "extra_ball_encore", "extra_ball", 2.43, 8, demo_values={"extra_balls": "1"},
        tracks=[
            {"gi": [[0.0, 0.24, "amber"], [0.30, 0.88, "amber"], [1.30, 0.80, "yellow"], [2.43, 0.40]], "easing": "easeOutCubic"},
            {"lamps": STAGE_PERIMETER_LAMPS, "order": "radial", "origin": [424, 628], "t": 0.04, "step": 0.016, "hold": 0.56, "fadeOut": 0.36, "palette": ["amber", "yellow", "cyan"]},
            {"flashers": ["flasher_scoop_r", "flasher_vuk_right", "flasher_vinyl_top", "flasher_kaiju_top", "flasher_sling_r"], "order": "clockwise", "origin": [424, 628], "t": 0.20, "step": 0.08, "hold": 0.30, "fadeOut": 0.36, "repeats": 2, "repeatInterval": 0.84, "color": "amber", "intensity": 0.96, "bloomRadius": 122.0},
            {"fx": "fx_jackpot_ring", "at": [424, 628], "t": 0.10, "seconds": 0.65, "color": "amber", "scale": [0.4, 1.8]},
            {"sprite": "char_blue_guitarist", "frame": "encore_cheer", "t": 0.0, "seconds": 1.8},
            {"sprite": "char_yellow_drummer", "frame": "encore_cheer", "t": 0.0, "seconds": 1.8},
            {"sound": "sfx_extra_ball", "t": 0.0},
            _hud(
                2.43, "EXTRA BALL!", "TOTAL EXTRA {extra_balls}", "EXTRA BALL", "+1 FREE!",
                "yellow", 2.0, "burst", 2.2,
                board_mode="full_board_takeover", transition="iris_burst",
                strip_title="EXTRA BALL!", strip_subtitle="TOTAL {extra_balls}",
                replaces_score=True, board_fx="fx_jackpot_ring", board_anim="band_guitar_shred",
            ),
        ],
    ))
    reg_msg("extra_ball", "EXTRA BALL!", "TOTAL EXTRA {extra_balls}", 2.43, 8, "yellow")

    # 14. Multiball End
    shows.append(_show(
        "multiball_end", "multiballEnd", 1.48, 6, music="music_main",
        tracks=[
            {"gi": [[0.0, 0.52, "purple"], [0.40, 0.30, "purple"], [1.48, 0.40]], "easing": "easeOutCubic"},
            {"lamps": STAGE_PERIMETER_LAMPS, "order": "top_down", "t": 0.0, "step": 0.012, "hold": 0.22, "fadeOut": 0.22, "color": "purple"},
            {"flashers": ["flasher_kaiju_top", "flasher_vinyl_top"], "order": "simultaneous", "t": 0.08, "hold": 0.18, "fadeOut": 0.26, "color": "purple", "intensity": 0.80, "bloomRadius": 106.0},
            {"music": "music_main", "t": 0.0},
            {"sound": "sfx_soundboard_scoop", "t": 0.04},
            _hud(
                1.48, "SET COMPLETE!", "BACK TO STAGE", "SET OVER", "SET DONE",
                "purple", 1.6, "chase", 1.8,
                board_mode="strip_banner", transition="wipe_left",
                strip_title="SET COMPLETE!", strip_subtitle="BACK TO STAGE",
                replaces_score=True, replaces_score_sec=1.4, board_anim="eq_spectrum_wave",
            ),
        ],
    ))
    reg_msg("multiballEnd", "SET COMPLETE!", "BACK TO STAGE", 1.48, 6, "purple")

    # 15. Drain (suppressed during multiball > 1 ball!)
    shows.append(_show(
        "drain", "drain", 1.22, 6,
        tracks=[
            {"gi": [[0.0, 0.48], [0.45, 0.14, "purple"], [1.22, 0.26]], "easing": "easeInOutSine"},
            {"lamps": ["group:eq_left", "group:eq_right", "lamp_shoot_again"], "order": "top_down", "t": 0.0, "step": 0.05, "hold": 0.14, "fadeOut": 0.18, "color": "purple"},
            {"sound": "sfx_drain", "t": 0.0},
            _hud(
                1.22, "BALL DRAINED", "TALLYING BONUS", "BALL END", "TALLY!",
                "purple", 1.0, "fade", 1.0,
                board_mode="strip_banner", transition="fade",
                strip_title="BALL DRAINED", strip_subtitle="TALLYING BONUS",
                replaces_score=True, replaces_score_sec=1.15,
            ),
        ],
    ))
    reg_msg("drain", "BALL DRAINED", "TALLYING BONUS", 1.22, 6, "purple")

    # 16. End-of-Ball Bonus Tally (Policy v2.4 canonical 2.2 s, dedicated sfx_bonus_tally!)
    shows.append(_show(
        "bonus_tally", "bonus", 2.2, 7, demo_values={"base": "480,000", "bonus_x": "6", "total": "2,880,000"},
        tracks=[
            {"gi": [[0.0, 0.24, "purple"], [0.42, 0.78, "cyan"], [1.05, 0.48, "blue"], [1.58, 0.96, "yellow"], [2.2, 0.40]], "easing": "easeOutCubic"},
            {"lamps": ["group:eq_left", "group:eq_right", "group:stage_lights"], "order": "bottom_up", "t": 0.0, "step": 0.09, "hold": 0.22, "fadeOut": 0.16, "palette": ["blue", "yellow", "red"]},
            {"flashers": ["flasher_kaiju_top", "flasher_roof_left", "flasher_vinyl_top"], "order": "left_to_right", "t": 1.38, "step": 0.08, "hold": 0.12, "fadeOut": 0.18, "color": "yellow", "intensity": 0.84, "bloomRadius": 88.0},
            {"sound": "sfx_bonus_tally", "t": 0.0},
            _hud(
                2.2, "BONUS {bonus_x}X", "{base} = {total}", "{bonus_x}X BONUS", "CASHED!",
                "yellow", 1.8, "chase", 2.0,
                board_mode="full_board_takeover", transition="wipe_left",
                strip_title="BONUS {bonus_x}X!", strip_subtitle="TOTAL {total}",
                replaces_score=True, board_anim="eq_spectrum_wave",
            ),
        ],
    ))
    reg_msg("bonus", "BONUS {bonus_x}X", "{base} = {total}", 2.2, 7, "yellow")

    # 17. Game Over Curtain (Priority 11 > Tilt 10! Displays BOTH {total} AND {best}!)
    shows.append(_show(
        "game_over_curtain", "game_over", 2.84, 11,
        demo_values={"total": "42,650,000", "best": "64,280,500"},
        tracks=[
            {"gi": [[0.0, 0.65, "purple"], [1.20, 0.20, "purple"], [2.84, 0.24]], "easing": "easeInOutSine"},
            {"lamps": "all", "order": "top_down", "t": 0.0, "step": 0.018, "hold": 0.30, "fadeOut": 0.42, "color": "purple"},
            {"flashers": ["flasher_kaiju_top", "flasher_eq_crown"], "order": "simultaneous", "t": 0.08, "hold": 0.24, "fadeOut": 0.40, "color": "purple", "intensity": 0.88, "bloomRadius": 130.0},
            {"music": "stop", "t": 0.0},
            {"sound": "sfx_game_over", "t": 0.0},
            _hud(
                2.84, "GAME OVER", "SCORE {total}", "BEST {best}", "FINAL!",
                "purple", 1.0, "fade", 1.2,
                board_mode="full_board_takeover", transition="fade",
                strip_title="GAME OVER", strip_subtitle="SCORE {total}",
                replaces_score=True, board_anim="eq_spectrum_wave",
            ),
        ],
    ))
    reg_msg("game_over", "GAME OVER", "SCORE {total}", 2.84, 11, "purple")

    # =========================================================================
    # B. VOLUME KNOB SOUNDCHECK SKILL SHOTS (6.0 s window, dedicated sfx_skill_shot!)
    # =========================================================================
    shows.append(_show(
        "skill_soundcheck", "skill_shot:soundcheck", 1.62, 6,
        demo_score=(0, 950000), demo_values={"points": "950,000", "band": "1"},
        demo_balls=[{"path": [[473, 760], [473, 180], [435, 92], [385, 220], [370, 326], [340, 480], [210, 840]], "t": 0.0, "seconds": 1.62, "trailColor": "yellow"}],
        tracks=[
            {"gi": [[0.0, 0.38, "yellow"], [0.22, 0.84, "yellow"], [1.05, 0.60, "amber"], [1.62, 0.40]], "easing": "easeOutCubic"},
            {"lamps": ["lamp_vinyl_boost", "group:bank_amp", "group:amp_skill"], "order": "radial", "origin": [370, 326], "t": 0.0, "step": 0.03, "hold": 0.44, "fadeOut": 0.28, "color": "yellow"},
            {"flashers": ["flasher_vinyl_top", "flasher_vuk_right", "flasher_kaiju_top"], "order": "simultaneous", "t": 0.12, "hold": 0.20, "fadeOut": 0.26, "color": "yellow", "intensity": 0.90, "bloomRadius": 110.0},
            {"toy": "toy_vinyl_turntable", "rpm": [[0.0, 48.0], [1.62, 24.0]], "easing": "easeOutCubic"},
            {"fx": "fx_jackpot_ring", "at": [370, 326], "t": 0.08, "seconds": 0.58, "color": "yellow", "scale": [0.4, 1.8]},
            {"sound": "sfx_turntable_whirl", "t": 0.0},
            {"sound": "sfx_skill_shot", "t": 0.18},
            _hud(
                1.62, "GOLD SOUNDCHECK!", "+{points} A+M LIT", "BAND {band}/4", "A+M LIT!",
                "yellow", 2.0, "burst", 2.2,
                board_mode="strip_banner", transition="zoom_slam",
                strip_title="GOLD SOUNDCHECK", strip_subtitle="+{points} A+M LIT",
                replaces_score=True, replaces_score_sec=1.4, board_fx="fx_jackpot_ring", board_anim="band_bass_groove",
            ),
        ],
    ))
    reg_msg("skill_shot:soundcheck", "GOLD SOUNDCHECK!", "+{points} A+M LIT", 1.62, 6, "yellow")

    shows.append(_show(
        "skill_overdrive_blowout", "skill_shot:super", 2.03, 7,
        demo_score=(0, 1750000), demo_values={"points": "1,750,000", "seconds": "15"},
        tracks=[
            {"gi": [[0.0, 0.24, "aqua"], [0.24, 0.94, "aqua"], [0.95, 0.86, "lime"], [1.45, 0.64, "aqua"], [2.03, 0.40]], "easing": "easeOutCubic"},
            {"lamps": STAGE_PERIMETER_LAMPS, "order": "radial", "origin": [370, 326], "t": 0.02, "step": 0.012, "hold": 0.50, "fadeOut": 0.32, "palette": ["aqua", "lime", "yellow"]},
            {"flashers": ["flasher_vinyl_top", "flasher_vuk_right", "flasher_kaiju_top", "flasher_roof_left", "flasher_amp_left"], "order": "simultaneous", "t": 0.14, "hold": 0.24, "fadeOut": 0.30, "repeats": 2, "repeatInterval": 0.72, "color": "aqua", "intensity": 0.96, "bloomRadius": 124.0},
            {"toy": "toy_vinyl_turntable", "rpm": [[0.0, 78.0], [2.03, 28.0]], "easing": "easeOutCubic"},
            {"fx": "fx_jackpot_ring", "at": [370, 326], "t": 0.08, "seconds": 0.62, "color": "aqua", "scale": [0.4, 2.0]},
            {"shake": {"t": 0.10, "seconds": 0.18, "amp": 4.8, "freq": 2.0, "waveform": "single_recoil_kick"}},
            {"music": "music_layer_bass", "t": 0.0},
            {"sound": "sfx_skill_shot", "t": 0.0},
            _hud(
                2.03, "OVERDRIVE SKILL!", "+{points} {seconds}S!", "DOUBLE!", "SUPER!",
                "cyan", 2.0, "burst", 2.2,
                board_mode="full_board_takeover", transition="iris_burst",
                strip_title="OVERDRIVE SKILL", strip_subtitle="+{points}!",
                replaces_score=True, board_fx="fx_jackpot_ring", board_anim="band_bass_groove",
            ),
        ],
    ))
    reg_msg("skill_shot:super", "OVERDRIVE SKILL!", "+{points} {seconds}S!", 2.03, 7, "cyan")

    shows.append(_show(
        "skill_arch_chord", "skill_shot:arch_chord", 1.35, 6,
        demo_values={"points": "550,000", "hype_gain": "15"},
        tracks=[
            {"gi": [[0.0, 0.40, "yellow"], [0.22, 0.74, "yellow"], [1.35, 0.40]], "easing": "easeOutCubic"},
            {"lamps": ["group:amp_skill", "group:eq_left"], "order": "left_to_right", "t": 0.0, "step": 0.06, "hold": 0.38, "fadeOut": 0.24, "color": "yellow"},
            {"flashers": ["flasher_vinyl_top", "flasher_kaiju_top"], "order": "simultaneous", "t": 0.08, "hold": 0.18, "fadeOut": 0.22, "color": "yellow", "intensity": 0.88, "bloomRadius": 98.0},
            {"sound": "sfx_skill_shot", "t": 0.0},
            _hud(
                1.35, "ROOFTOP CHORD!", "+{points} +{hype_gain}%", "HYPE +{hype_gain}%", "+{hype_gain}%!",
                "yellow", 1.8, "chase", 2.0,
                board_mode="strip_banner", transition="wipe_left",
                strip_title="ROOFTOP CHORD!", strip_subtitle="+{points}",
                replaces_score=True, replaces_score_sec=1.35, board_anim="riff_pick_shred",
            ),
        ],
    ))
    reg_msg("skill_shot:arch_chord", "ROOFTOP CHORD!", "+{points} +{hype_gain}%", 1.35, 6, "yellow")

    # =========================================================================
    # C. SIGNATURE FEATURE: BUILD THE MONSTER BAND -> FULL BAND MULTIBALL!
    # =========================================================================
    shows.append(_show(
        "band_progress_step", "mode:band_progress", 1.22, 5,
        demo_values={"station": "GUITAR RAMP", "left": "1"},
        tracks=[
            {"gi": [[0.0, 0.40], [0.22, 0.62, "cyan"], [1.22, 0.40]], "easing": "easeOutCubic"},
            {"lamps": ["group:locks", "group:stage_lights"], "order": "left_to_right", "t": 0.0, "step": 0.06, "hold": 0.32, "fadeOut": 0.24, "color": "cyan"},
            {"flashers": ["flasher_roof_left", "flasher_vinyl_top"], "order": "simultaneous", "t": 0.08, "hold": 0.14, "fadeOut": 0.18, "color": "cyan", "intensity": 0.82, "bloomRadius": 84.0},
            {"sound": "sfx_amp_standup", "t": 0.0},
            _hud(
                1.22, "{station} LIT!", "{left} LEFT TO JOIN", "{left} TO JOIN", "{left} LEFT",
                "cyan", 1.8, "chase", 2.0,
                board_mode="strip_banner", transition="wipe_left",
                strip_title="{station}!", strip_subtitle="{left} LEFT TO GO!",
                replaces_score=True, replaces_score_sec=1.22,
            ),
        ],
    ))
    reg_msg("mode:band_progress", "{station} LIT!", "{left} LEFT TO JOIN", 1.22, 5, "cyan")

    # Recruit Bassist (HEART OF THE TABLE — big blazing HOT-MAGENTA + Fuzz yellow-headphone accent wave, dedicated sfx_band_recruit!)
    shows.append(_show(
        "band_recruit_bass", "mode_start:band_bass", 1.89, 6,
        demo_score=(2100000, 3100000), demo_values={"points": "1,000,000", "band": "2"},
        tracks=[
            {"gi": [[0.0, 0.18, "purple"], [0.24, 1.00, "magenta"], [1.20, 0.98, "pink"], [1.89, 0.46]], "easing": "easeOutCubic"},
            {"lamps": STAGE_PERIMETER_LAMPS, "order": "left_to_right", "t": 0.02, "step": 0.015, "hold": 0.62, "fadeOut": 0.30, "palette": ["magenta", "pink", "yellow"]},
            {"flashers": ["flasher_amp_left", "flasher_roof_left", "flasher_solo_left", "flasher_kaiju_top", "flasher_vinyl_top", "flasher_vuk_right", "flasher_sling_r"], "order": "left_to_right", "t": 0.08, "step": 0.04, "hold": 0.34, "fadeOut": 0.34, "palette": ["magenta", "pink", "yellow", "magenta"], "intensity": 1.00, "bloomRadius": 152.0},
            {"fx": "fx_jackpot_ring", "at": [184, 366], "t": 0.10, "seconds": 0.72, "color": "magenta", "scale": [0.4, 2.3]},
            {"fx": "fx_jackpot_ring", "at": [115, 283], "t": 0.24, "seconds": 0.68, "color": "pink", "scale": [0.4, 2.1]},
            {"toy": "toy_vinyl_turntable", "rpm": [[0.0, 48.0], [1.89, 24.0]], "easing": "easeOutCubic"},
            {"music": "music_layer_bass", "t": 0.0},
            {"sound": "sfx_band_recruit", "t": 0.0},
            _hud(
                1.89, "BASS JOINS BAND!", "+{points} BAND {band}/4", "BAND {band}/4", "BAND {band}/4",
                "magenta", 2.0, "burst", 2.2,
                board_mode="strip_banner", transition="zoom_slam",
                strip_title="BASS +{points}", strip_subtitle="+{points} {band}/4",
                replaces_score=True, replaces_score_sec=1.4, board_fx="fx_jackpot_ring", board_anim="band_bass_groove",
            ),
        ],
    ))
    reg_msg("mode_start:band_bass", "BASS JOINS BAND!", "+{points} BAND {band}/4", 1.89, 6, "magenta")

    # Recruit Electric Guitarist (HEART OF THE TABLE — big blazing ELECTRIC COBALT-BLUE + cyan wave, dedicated sfx_band_recruit!)
    shows.append(_show(
        "band_recruit_guitar", "mode_start:band_guitar", 1.89, 6,
        demo_score=(4400000, 5400000), demo_values={"points": "1,000,000", "band": "3"},
        demo_balls=[{"path": [[330, 316], [348, 232], [356, 160], [328, 125], [264, 126], [186, 102], [122, 102], [84, 140], [64, 208]], "t": 0.0, "seconds": 1.55, "elevated": True, "trailColor": "blue"}],
        tracks=[
            {"gi": [[0.0, 0.18, "blue"], [0.24, 1.00, "blue"], [1.20, 0.96, "cyan"], [1.89, 0.46]], "easing": "easeOutCubic"},
            {"lamps": STAGE_PERIMETER_LAMPS, "order": "right_left", "t": 0.02, "step": 0.015, "hold": 0.62, "fadeOut": 0.30, "palette": ["blue", "cyan", "gold"]},
            {"flashers": ["flasher_vinyl_top", "flasher_vuk_right", "flasher_kaiju_top", "flasher_roof_left", "flasher_amp_left", "flasher_solo_left", "flasher_scoop_r"], "order": "right_left", "t": 0.08, "step": 0.04, "hold": 0.34, "fadeOut": 0.34, "palette": ["blue", "cyan", "blue", "gold"], "intensity": 1.00, "bloomRadius": 146.0},
            {"fx": "fx_jackpot_ring", "at": [322, 360], "t": 0.10, "seconds": 0.72, "color": "blue", "scale": [0.4, 2.3]},
            {"sprite": "char_blue_guitarist", "frame": "encore_cheer", "t": 0.0, "seconds": 1.75},
            {"music": "music_layer_guitar", "t": 0.0},
            {"sound": "sfx_band_recruit", "t": 0.0},
            _hud(
                1.89, "GUITAR JOINS!", "+{points} BAND {band}/4", "BAND {band}/4", "BAND {band}/4",
                "cyan", 2.0, "burst", 2.2,
                board_mode="strip_banner", transition="zoom_slam",
                strip_title="SHRED +{points}", strip_subtitle="+{points} {band}/4",
                replaces_score=True, replaces_score_sec=1.4, board_fx="fx_jackpot_ring", board_anim="band_guitar_shred",
            ),
        ],
    ))
    reg_msg("mode_start:band_guitar", "GUITAR JOINS!", "+{points} BAND {band}/4", 1.89, 6, "cyan")

    # Recruit Kaiju Vocalist (HEART OF THE TABLE — big blazing CRIMSON + FIERY ORANGE Kaiju roar, dedicated sfx_band_recruit!)
    shows.append(_show(
        "band_recruit_vocals", "mode_start:band_vocals", 1.89, 6,
        demo_score=(6800000, 7800000), demo_values={"points": "1,000,000", "band": "3"},
        tracks=[
            {"gi": [[0.0, 0.16, "red"], [0.24, 1.00, "red"], [1.20, 0.96, "orange"], [1.89, 0.46]], "easing": "easeOutCubic"},
            {"lamps": STAGE_PERIMETER_LAMPS, "order": "radial", "origin": [264, 224], "t": 0.02, "step": 0.015, "hold": 0.62, "fadeOut": 0.30, "palette": ["red", "orange", "gold"]},
            {"flashers": ["flasher_kaiju_top", "flasher_roof_left", "flasher_vinyl_top", "flasher_amp_left", "flasher_vuk_right", "flasher_scoop_r", "flasher_solo_left"], "order": "radial", "origin": [264, 224], "t": 0.08, "step": 0.04, "hold": 0.34, "fadeOut": 0.34, "palette": ["red", "orange", "gold", "crimson"], "intensity": 1.00, "bloomRadius": 152.0},
            {"fx": "fx_jackpot_ring", "at": [264, 224], "t": 0.10, "seconds": 0.72, "color": "red", "scale": [0.4, 2.3]},
            {"fx": "fx_jackpot_ring", "at": [264, 312], "t": 0.24, "seconds": 0.68, "color": "orange", "scale": [0.4, 2.1]},
            {"shake": {"t": 0.14, "seconds": 0.18, "amp": 4.6, "freq": 2.0, "waveform": "single_recoil_kick"}},
            {"music": "music_layer_lead", "t": 0.0},
            {"sound": "sfx_band_recruit", "t": 0.0},
            {"sound": "sfx_kaiju_jaw", "t": 0.14},
            _hud(
                1.89, "VOCALS JOIN!", "+{points} BAND {band}/4", "BAND {band}/4", "BAND {band}/4",
                "red", 2.0, "burst", 2.2,
                board_mode="strip_banner", transition="zoom_slam",
                strip_title="VOCAL +{points}", strip_subtitle="+{points} {band}/4",
                replaces_score=True, replaces_score_sec=1.4, board_fx="fx_jackpot_ring", board_anim="band_vocals_kaiju",
            ),
        ],
    ))
    reg_msg("mode_start:band_vocals", "VOCALS JOIN!", "+{points} BAND {band}/4", 1.89, 6, "red")

    # FULL BAND MULTIBALL (Signature Palette #1: BLAZING SOLAR GOLD / YELLOW! 8 outer perimeter flashers -> 65%+ bright, center ball safe!)
    shows.append(_show(
        "full_band_multiball", "multiball_start:full_band", 3.24, 8, music="music_main",
        demo_rising="pyro_up_idle", demo_score=(9500000, 11200000),
        demo_values={"balls": "3", "band": "4"},
        demo_balls=[
            {"path": [[264, 224], [380, 260], [422, 304], [260, 440], [180, 820]], "t": 0.0, "seconds": 2.4, "trailColor": "yellow"},
            {"path": [[473, 780], [473, 180], [420, 92], [310, 200], [340, 620], [350, 860]], "t": 0.45, "seconds": 2.5, "trailColor": "gold"},
            {"path": [[330, 316], [356, 160], [264, 126], [122, 102], [64, 208]], "t": 0.90, "seconds": 2.1, "elevated": True, "trailColor": "orange"},
        ],
        tracks=[
            {"gi": [[0.0, 0.14, "gold"], [0.55, 0.18, "gold"], [0.85, 1.00, "gold"], [1.55, 1.00, "yellow"], [2.35, 0.98, "gold"], [3.24, 0.52]], "easing": "easeOutQuart"},
            {"lamps": STAGE_PERIMETER_LAMPS, "order": "left_to_right", "t": 0.65, "step": 0.012, "hold": 0.68, "fadeOut": 0.34, "repeats": 2, "repeatInterval": 1.15, "palette": ["gold", "yellow", "orange", "lemon"]},
            {"flashers": ["flasher_roof_left", "flasher_kaiju_top", "flasher_vinyl_top", "flasher_amp_left", "flasher_vuk_right", "flasher_solo_left", "flasher_scoop_r", "flasher_sling_r"], "order": "left_to_right", "t": 0.82, "step": 0.04, "hold": 0.34, "fadeOut": 0.34, "repeats": 2, "repeatInterval": 0.92, "palette": ["gold", "yellow", "lemon", "orange"], "intensity": 1.00, "bloomRadius": 148.0},
            {"fx": "fx_jackpot_ring", "at": [264, 224], "t": 0.82, "seconds": 0.72, "color": "gold", "scale": [0.4, 2.3]},
            {"fx": "fx_jackpot_ring", "at": [422, 226], "t": 1.45, "seconds": 0.68, "color": "yellow", "scale": [0.4, 2.2]},
            {"toy": "toy_vinyl_turntable", "rpm": [[0.0, 36.0], [0.82, 78.0], [3.24, 48.0]], "easing": "easeOutCubic"},
            {"sprite": "char_blue_guitarist", "frame": "encore_cheer", "t": 0.60, "seconds": 2.60},
            {"sprite": "char_yellow_drummer", "frame": "encore_cheer", "t": 0.60, "seconds": 2.60},
            {"shake": {"t": 0.82, "seconds": 0.20, "amp": 5.6, "freq": 2.0, "waveform": "single_recoil_kick"}},
            {"music": "music_main", "t": 0.0},
            {"music": "music_layer_bass", "t": 0.0},
            {"music": "music_layer_guitar", "t": 0.0},
            {"music": "music_layer_lead", "t": 0.0},
            {"sound": "sfx_kaiju_jaw", "t": 0.0},
            {"sound": "sfx_band_recruit", "t": 0.82},
            _hud(
                3.24, "FULL BAND LIVE!", "{balls} BALLS SOLO RELAY", "BAND {band}/4!", "ALL 4 IN",
                "yellow", 2.0, "burst", 2.2,
                board_mode="full_board_takeover", transition="iris_burst",
                strip_title="FULL BAND LIVE!", strip_subtitle="{balls} BALLS SOLOS!",
                replaces_score=True, board_fx="fx_jackpot_ring", board_anim="band_vocals_kaiju",
            ),
        ],
    ))
    reg_msg("multiball_start:full_band", "FULL BAND LIVE!", "{balls} BALLS SOLO RELAY", 3.24, 8, "yellow")

    # 4 Sequential Band Solo Relay Jackpots (5M / 6.5M / 8M / 10M — true sfx_jackpot! Sustained 1.65-1.75 s concert blaze across upper/right/center stage, flasher_solo_left omitted so (80,560) stays ball-clear!)
    for sid, ev, title, sub, st_t, st_s, badge, col, fx_at, snd, banim, dval, zone_fls, fl_pal, gi_pk, bloom_r, extra_tracks in [
        (
            "jackpot_solo_drums", "jackpot:solo_drums", "DRUM SOLO!", "+{points} GO BASS", "DRUM SOLO!", "+{points} BASS", "SOLO 1/4", "gold", [416, 450], "sfx_drum_cymbal", "band_drums_thunder", "5,000,000",
            ["flasher_vuk_right", "flasher_scoop_r", "flasher_vinyl_top", "flasher_kaiju_top", "flasher_sling_r"],
            ["gold", "orange", "yellow", "gold"], 0.94, 148.0,
            [
                {"sprite": "bumper_drum_snare",  "frame": "red_hit",    "t": 0.0, "seconds": 0.65},
                {"sprite": "bumper_drum_tom_l",  "frame": "blue_hit",   "t": 0.25, "seconds": 0.65},
                {"sprite": "bumper_drum_cymbal", "frame": "yellow_hit", "t": 0.50, "seconds": 0.65},
                {"lamps": ["lamp_vinyl_boost", "lamp_roll_stage_3", "lamp_target_speaker_hi", "lamp_target_speaker_sub"], "order": "simultaneous", "t": 0.0, "hold": 0.72, "fadeOut": 0.34, "repeats": 2, "repeatInterval": 0.78, "color": "gold"},
            ],
        ),
        (
            "jackpot_solo_bass", "jackpot:solo_bass", "BASS SOLO!", "+{points} GO GUITAR", "BASS SOLO!", "+{points} GUITAR", "SOLO 2/4", "magenta", [184, 366], "sfx_ramp_crowd_surf", "band_bass_groove", "6,500,000",
            ["flasher_amp_left", "flasher_roof_left", "flasher_kaiju_top", "flasher_vinyl_top", "flasher_vuk_right", "flasher_scoop_r", "flasher_sling_r"],
            ["magenta", "pink", "yellow", "gold"], 0.96, 158.0,
            [
                {"fx": "fx_jackpot_ring", "at": [115, 283], "t": 0.12, "seconds": 0.58, "color": "pink", "scale": [0.4, 2.2]},
                {"fx": "fx_jackpot_ring", "at": [184, 366], "t": 0.82, "seconds": 0.56, "color": "magenta", "scale": [0.4, 2.1]},
            ],
        ),
        (
            "jackpot_solo_guitar", "jackpot:solo_guitar", "GUITAR SOLO!", "+{points} GO VOCAL", "GUITAR SOLO!", "+{points} VOCAL", "SOLO 3/4", "cyan", [322, 360], "sfx_ramp_guitar", "band_guitar_shred", "8,000,000",
            ["flasher_vinyl_top", "flasher_kaiju_top", "flasher_roof_left", "flasher_vuk_right", "flasher_amp_left", "flasher_scoop_r", "flasher_sling_r"],
            ["cyan", "blue", "gold", "cyan"], 0.98, 154.0,
            [{"fx": "fx_jackpot_ring", "at": [322, 360], "t": 0.82, "seconds": 0.56, "color": "cyan", "scale": [0.4, 2.2]}],
        ),
        (
            "jackpot_solo_vocals", "jackpot:solo_vocals", "VOCAL SOLO!", "+{points} SUPER ON", "VOCAL SOLO!", "+{points} SUPER!", "SOLO 4/4", "red", [264, 224], "sfx_kaiju_lock", "band_vocals_kaiju", "10,000,000",
            ["flasher_roof_left", "flasher_kaiju_top", "flasher_vinyl_top", "flasher_amp_left", "flasher_vuk_right", "flasher_scoop_r", "flasher_sling_r"],
            ["red", "gold", "orange", "yellow"], 1.00, 166.0,
            [
                {"fx": "fx_jackpot_ring", "at": [264, 312], "t": 0.10, "seconds": 0.62, "color": "gold", "scale": [0.4, 2.3]},
                {"fx": "fx_jackpot_ring", "at": [264, 224], "t": 0.82, "seconds": 0.60, "color": "red", "scale": [0.4, 2.3]},
            ],
        ),
    ]:
        shows.append(_show(
            sid, ev, 1.89, 7, demo_values={"points": dval},
            tracks=[
                {"gi": [[0.0, 0.24, col], [0.14, gi_pk, col], [0.78, round(gi_pk * 0.96, 2), col], [1.36, round(gi_pk * 0.90, 2), col], [1.89, 0.52]], "easing": "easeOutQuart"},
                {"lamps": STAGE_PERIMETER_LAMPS, "order": "radial", "origin": fx_at, "t": 0.0, "step": 0.014, "hold": 0.62, "fadeOut": 0.34, "repeats": 2, "repeatInterval": 0.80, "palette": fl_pal},
                {"flashers": zone_fls, "order": "simultaneous", "t": 0.06, "hold": 0.30, "fadeOut": 0.32, "repeats": 2, "repeatInterval": 0.72, "palette": fl_pal, "intensity": 1.00, "bloomRadius": bloom_r},
                {"fx": "fx_jackpot_ring", "at": fx_at, "t": 0.06, "seconds": 0.62, "color": col, "scale": [0.4, 2.2]},
                {"sprite": "char_blue_guitarist", "frame": "encore_cheer", "t": 0.0, "seconds": 1.7},
                {"sprite": "char_yellow_drummer", "frame": "encore_cheer", "t": 0.0, "seconds": 1.7},
                {"shake": {"t": 0.06, "seconds": 0.18, "amp": 5.0, "freq": 2.0, "waveform": "single_recoil_kick"}},
                {"sound": snd, "t": 0.0},
                {"sound": "sfx_jackpot", "t": 0.14},
                *extra_tracks,
                _hud(
                    1.89, title, sub, badge, badge,
                    col, 2.0, "burst", 2.2,
                    board_mode="full_board_takeover", transition="zoom_slam",
                    strip_title=st_t, strip_subtitle=st_s,
                    replaces_score=True, board_fx="fx_jackpot_ring", board_anim=banim,
                ),
            ],
        ))
        reg_msg(ev, title, sub, 1.89, 7, col)

    # BAND JAM SUPER JACKPOT (Tier 9 — Signature Palette #2: ELECTRIC NEON MAGENTA + HOT PINK Supernova! Blazing 62%+, ZERO cyan-white!)
    shows.append(_show(
        "jackpot_band_super", "jackpot:band_super", 2.43, 9,
        demo_score=(22000000, 42000000), demo_values={"points": "20,000,000"},
        tracks=[
            {"gi": [[0.0, 0.20, "magenta"], [0.20, 1.00, "magenta"], [0.85, 1.00, "pink"], [1.55, 1.00, "magenta"], [2.43, 0.52]], "easing": "easeOutQuart"},
            {"lamps": STAGE_PERIMETER_LAMPS, "order": "radial", "origin": [264, 224], "t": 0.0, "step": 0.010, "hold": 0.72, "fadeOut": 0.34, "repeats": 2, "repeatInterval": 0.95, "palette": ["magenta", "pink", "gold"]},
            {"flashers": ["flasher_roof_left", "flasher_kaiju_top", "flasher_vinyl_top", "flasher_amp_left", "flasher_vuk_right", "flasher_solo_left", "flasher_scoop_r", "flasher_sling_r"], "order": "simultaneous", "t": 0.08, "hold": 0.34, "fadeOut": 0.34, "repeats": 2, "repeatInterval": 0.86, "palette": ["magenta", "pink", "magenta", "yellow"], "intensity": 1.00, "bloomRadius": 164.0},
            {"fx": "fx_jackpot_ring", "at": [264, 224], "t": 0.08, "seconds": 0.76, "color": "magenta", "scale": [0.4, 2.3]},
            {"fx": "fx_jackpot_ring", "at": [182, 524], "t": 0.28, "seconds": 0.74, "color": "pink", "scale": [0.4, 2.2]},
            {"fx": "fx_jackpot_ring", "at": [422, 226], "t": 0.52, "seconds": 0.74, "color": "magenta", "scale": [0.4, 2.2]},
            {"sprite": "char_blue_guitarist", "frame": "encore_cheer", "t": 0.0, "seconds": 2.3},
            {"sprite": "char_yellow_drummer", "frame": "encore_cheer", "t": 0.0, "seconds": 2.3},
            {"shake": {"t": 0.08, "seconds": 0.22, "amp": 6.0, "freq": 2.0, "waveform": "single_recoil_kick"}},
            {"sound": "sfx_jackpot", "t": 0.0},
            _hud(
                2.43, "BAND JAM SUPER!", "+{points}!", "SUPER!", "MEGA JP",
                "magenta", 2.0, "burst", 2.2,
                board_mode="full_board_takeover", transition="iris_burst",
                strip_title="BAND JAM SUPER!", strip_subtitle="+{points}!",
                replaces_score=True, board_fx="fx_jackpot_ring", board_anim="encore_finale_show",
            ),
        ],
    ))
    reg_msg("jackpot:band_super", "BAND JAM SUPER!", "+{points}!", 2.43, 9, "magenta")

    shows.append(_show(
        "full_band_complete", "mode_complete:full_band", 1.89, 7, music="music_main",
        demo_values={"total": "24,800,000"},
        tracks=[
            {"gi": [[0.0, 0.84, "yellow"], [0.65, 0.78, "amber"], [1.89, 0.40]], "easing": "easeOutCubic"},
            {"lamps": ["group:eq_left", "group:locks", "group:eq_right"], "order": "bottom_up", "t": 0.0, "step": 0.03, "hold": 0.54, "fadeOut": 0.34, "palette": ["yellow", "amber", "magenta"]},
            {"flashers": ["flasher_roof_left", "flasher_kaiju_top", "flasher_vinyl_top"], "order": "simultaneous", "t": 0.08, "hold": 0.24, "fadeOut": 0.30, "color": "yellow", "intensity": 0.92, "bloomRadius": 116.0},
            {"music": "music_main", "t": 0.0},
            {"sound": "sfx_band_recruit", "t": 0.04},
            _hud(
                1.89, "FULL BAND SET!", "TOTAL {total}", "MILESTONE", "SET WON!",
                "yellow", 1.8, "burst", 2.0,
                board_mode="full_board_takeover", transition="wipe_left",
                strip_title="FULL BAND SET!", strip_subtitle="TOTAL {total}",
                replaces_score=True, board_anim="eq_spectrum_wave",
            ),
        ],
    ))
    reg_msg("mode_complete:full_band", "FULL BAND SET!", "TOTAL {total}", 1.89, 7, "yellow")

    # =========================================================================
    # D. GROOVE MULTIPLIER, 3X SPOTLIGHT & CROWD HYPE DUEL (24s TUG-OF-WAR!)
    # =========================================================================
    shows.append(_show(
        "groove_mult_up", "mode:groove_up", 1.35, 5, demo_values={"mult": "4"},
        tracks=[
            {"gi": [[0.0, 0.40], [0.22, 0.62, "cyan"], [0.90, 0.52, "yellow"], [1.35, 0.40]], "easing": "easeOutCubic"},
            {"lamps": ["group:eq_right"], "order": "bottom_up", "t": 0.0, "step": 0.05, "hold": 0.36, "fadeOut": 0.24, "palette": ["blue", "cyan", "yellow"]},
            {"flashers": ["flasher_scoop_r"], "order": "simultaneous", "t": 0.08, "hold": 0.14, "fadeOut": 0.20, "color": "cyan", "intensity": 0.82, "bloomRadius": 84.0},
            {"sprite": "char_yellow_drummer", "frame": "encore_cheer", "t": 0.0, "seconds": 1.2},
            {"sound": "sfx_drum_cymbal", "t": 0.0},
            _hud(
                1.35, "GROOVE {mult}X!", "DRUM BEAT LOCKED", "GROOVE {mult}X", "ALL UP!",
                "cyan", 2.0, "chase", 2.0,
                board_mode="strip_banner", transition="wipe_left",
                strip_title="GROOVE {mult}X!", strip_subtitle="PLAYFIELD {mult}X",
                replaces_score=True, replaces_score_sec=1.35, board_anim="band_drums_thunder",
            ),
        ],
    ))
    reg_msg("mode:groove_up", "GROOVE {mult}X!", "DRUM BEAT LOCKED", 1.35, 5, "cyan")

    shows.append(_show(
        "crowd_hype_up", "mode:hype_up", 1.22, 5, demo_values={"hype": "75"},
        tracks=[
            {"gi": [[0.0, 0.40], [0.20, 0.70, "purple"], [1.22, 0.40]], "easing": "easeOutCubic"},
            {"lamps": ["lamp_vinyl_boost", "group:eq_left"], "order": "bottom_up", "t": 0.0, "step": 0.06, "hold": 0.34, "fadeOut": 0.24, "color": "purple"},
            {"flashers": ["flasher_vinyl_top"], "order": "simultaneous", "t": 0.08, "hold": 0.18, "fadeOut": 0.24, "color": "purple", "intensity": 0.88, "bloomRadius": 112.0},
            {"toy": "toy_vinyl_turntable", "rpm": [[0.0, 56.0], [1.22, 32.0]], "easing": "easeOutCubic"},
            {"sound": "sfx_turntable_whirl", "t": 0.0},
            _hud(
                1.22, "CROWD HYPE {hype}%!", "PUMP TO DUEL!", "HYPE {hype}%", "LOUDER!",
                "purple", 1.8, "chase", 2.0,
                board_mode="strip_banner", transition="wipe_left",
                strip_title="HYPE {hype}% PUMP!", strip_subtitle="PUMP TO DUEL!",
                replaces_score=True, replaces_score_sec=1.22, board_anim="hype_duel_vinyl",
            ),
        ],
    ))
    reg_msg("mode:hype_up", "CROWD HYPE {hype}%!", "PUMP TO DUEL!", 1.22, 5, "purple")

    shows.append(_show(
        "spotlight_shift", "mode:spotlight_shift", 1.15, 5, demo_values={"station": "GUITAR RAMP"},
        tracks=[
            {"gi": [[0.0, 0.40], [0.22, 0.68, "cyan"], [1.15, 0.40]], "easing": "easeOutCubic"},
            {"lamps": ["lamp_vinyl_boost", "lamp_captive_boost", "group:stage_lights"], "order": "clockwise", "origin": [250, 480], "t": 0.0, "step": 0.08, "hold": 0.28, "fadeOut": 0.22, "color": "cyan"},
            {"flashers": ["flasher_kaiju_top"], "order": "simultaneous", "t": 0.06, "hold": 0.18, "fadeOut": 0.24, "color": "cyan", "intensity": 0.86, "bloomRadius": 110.0},
            {"sound": "sfx_turntable_whirl", "t": 0.0},
            _hud(
                1.15, "REMIX SPOTLIGHT!", "{station} BOOSTED", "SPOTLIGHT", "3X SPOT!",
                "cyan", 1.8, "chase", 2.0,
                board_mode="strip_banner", transition="vertical_flip",
                strip_title="3X {station}", strip_subtitle="{station}",
                replaces_score=True, replaces_score_sec=1.15, board_anim="hype_duel_vinyl",
            ),
        ],
    ))
    reg_msg("mode:spotlight_shift", "REMIX SPOTLIGHT!", "{station} BOOSTED", 1.15, 5, "cyan")

    # CROWD HYPE DUEL START (Signature Palette #6: NEON LIME + AQUA Turntable Laser Swirl!)
    shows.append(_show(
        "hype_duel_start", "multiball_start:hype_duel", 2.84, 8, music="music_multiball",
        demo_score=(6100000, 7400000), demo_values={"balls": "2", "seconds": "24"},
        demo_balls=[
            {"path": [[473, 760], [473, 180], [422, 100], [370, 326], [320, 620], [335, 865]], "t": 0.0, "seconds": 2.6, "trailColor": "lime"},
            {"path": [[176, 324], [140, 174], [260, 162], [434, 122], [506, 168]], "t": 0.55, "seconds": 2.1, "elevated": True, "trailColor": "aqua"},
        ],
        tracks=[
            {"gi": [[0.0, 0.16, "aqua"], [0.35, 0.98, "lime"], [1.10, 0.94, "aqua"], [1.90, 0.98, "lime"], [2.84, 0.52]], "easing": "easeOutQuart"},
            {"lamps": STAGE_PERIMETER_LAMPS, "order": "clockwise", "origin": [422, 226], "t": 0.05, "step": 0.012, "hold": 0.72, "fadeOut": 0.34, "repeats": 2, "repeatInterval": 1.10, "palette": ["lime", "aqua", "yellow"]},
            {"flashers": ["flasher_vinyl_top", "flasher_vuk_right", "flasher_kaiju_top", "flasher_roof_left", "flasher_amp_left", "flasher_scoop_r", "flasher_sling_r"], "order": "clockwise", "origin": [422, 226], "t": 0.25, "step": 0.06, "hold": 0.30, "fadeOut": 0.34, "repeats": 2, "repeatInterval": 0.86, "color": "lime", "intensity": 0.98, "bloomRadius": 136.0},
            {"fx": "fx_jackpot_ring", "at": [422, 226], "t": 0.30, "seconds": 0.72, "color": "lime", "scale": [0.4, 2.2]},
            {"toy": "toy_vinyl_turntable", "rpm": [[0.0, 24.0], [0.40, 78.0], [2.84, 78.0]], "easing": "easeOutCubic"},
            {"toy": "diverter_stage_right", "angle": [[0.0, 116.0], [0.22, 146.0], [2.84, 146.0]], "easing": "easeOutBack"},
            {"shake": {"t": 0.30, "seconds": 0.20, "amp": 5.4, "freq": 2.0, "waveform": "single_recoil_kick"}},
            {"music": "music_multiball", "t": 0.30},
            {"sound": "sfx_turntable_whirl", "t": 0.0},
            {"sound": "sfx_band_recruit", "t": 0.30},
            _hud(
                2.84, "CROWD HYPE DUEL!", "{balls} BALLS {seconds}S WAR", "TUG OF WAR", "{balls} BALLS!",
                "magenta", 2.0, "burst", 2.2,
                board_mode="full_board_takeover", transition="zoom_slam",
                strip_title="CROWD HYPE DUEL", strip_subtitle="{seconds}S HYPE WAR!",
                replaces_score=True, board_fx="fx_jackpot_ring", board_anim="hype_duel_vinyl",
            ),
        ],
    ))
    reg_msg("multiball_start:hype_duel", "CROWD HYPE DUEL!", "{balls} BALLS {seconds}S WAR", 2.84, 8, "magenta")

    shows.append(_show(
        "hype_duel_win", "mode_complete:hype_duel", 2.43, 7, music="music_main",
        demo_values={"points": "5,000,000"},
        tracks=[
            {"gi": [[0.0, 0.24, "aqua"], [0.22, 0.96, "lime"], [0.95, 0.92, "aqua"], [1.75, 0.86, "yellow"], [2.43, 0.40]], "easing": "easeOutQuart"},
            {"lamps": STAGE_PERIMETER_LAMPS, "order": "radial", "origin": [422, 226], "t": 0.0, "step": 0.012, "hold": 0.72, "fadeOut": 0.36, "palette": ["lime", "aqua", "yellow"]},
            {"flashers": ["flasher_vinyl_top", "flasher_vuk_right", "flasher_kaiju_top", "flasher_roof_left", "flasher_scoop_r", "flasher_sling_r"], "order": "simultaneous", "t": 0.12, "hold": 0.28, "fadeOut": 0.34, "repeats": 2, "repeatInterval": 0.85, "color": "lime", "intensity": 0.96, "bloomRadius": 130.0},
            {"fx": "fx_jackpot_ring", "at": [422, 226], "t": 0.12, "seconds": 0.68, "color": "lime", "scale": [0.4, 2.0]},
            {"sprite": "char_blue_guitarist", "frame": "encore_cheer", "t": 0.0, "seconds": 2.2},
            {"sprite": "char_yellow_drummer", "frame": "encore_cheer", "t": 0.0, "seconds": 2.2},
            {"music": "music_main", "t": 0.0},
            {"sound": "sfx_band_recruit", "t": 0.0},
            _hud(
                2.43, "SOLD-OUT STADIUM!", "+{points} WON!", "HYPE WON!", "VICTORY",
                "magenta", 2.0, "burst", 2.2,
                board_mode="full_board_takeover", transition="iris_burst",
                strip_title="SOLD-OUT STADIUM", strip_subtitle="+{points}!",
                replaces_score=True, board_fx="fx_jackpot_ring", board_anim="hype_duel_vinyl",
            ),
        ],
    ))
    reg_msg("mode_complete:hype_duel", "SOLD-OUT STADIUM!", "+{points} WON!", 2.43, 7, "magenta")

    shows.append(_show(
        "hype_duel_fade", "mode:hype_duel_fade", 1.35, 5, music="music_main",
        demo_values={"total": "1,850,000"},
        tracks=[
            {"gi": [[0.0, 0.72, "purple"], [0.55, 0.30, "purple"], [1.35, 0.48]], "easing": "easeOutCubic"},
            {"lamps": ["lamp_vinyl_boost", "group:eq_left"], "order": "top_down", "t": 0.0, "step": 0.05, "hold": 0.24, "fadeOut": 0.24, "color": "purple"},
            {"music": "music_main", "t": 0.0},
            {"sound": "sfx_turntable_whirl", "t": 0.0},
            _hud(
                1.35, "HYPE DUEL OVER", "SCORED {total}", "DUEL OVER", "DUEL END",
                "purple", 1.4, "fade", 1.4,
                board_mode="strip_banner", transition="fade",
                strip_title="HYPE DUEL OVER", strip_subtitle="TOTAL {total}",
                replaces_score=True, replaces_score_sec=1.35,
            ),
        ],
    ))
    reg_msg("mode:hype_duel_fade", "HYPE DUEL OVER", "SCORED {total}", 1.35, 5, "purple")

    # =========================================================================
    # E. ONE-SHOT PYRO DETONATOR / STAGE SHIELD (UNTIMED! Charges +300K/shot -> 1 HIT DETONATES!)
    # =========================================================================
    shows.append(_show(
        "pyro_riser_rise", "tower_rise", 2.03, 7,
        demo_rising="pyro_up_idle", demo_score=(8800000, 9100000),
        demo_values={"points": "1,500,000"},
        tracks=[
            {"gi": [[0.0, 0.22, "amber"], [0.22, 0.88, "amber"], [0.90, 0.84, "red"], [1.55, 0.68, "amber"], [2.03, 0.46]], "easing": "easeOutQuart"},
            {"lamps": ["group:stage_lights", "group:eq_left", "group:eq_right"], "order": "radial", "origin": [182, 524], "t": 0.0, "step": 0.025, "hold": 0.62, "fadeOut": 0.30, "palette": ["amber", "red", "yellow"]},
            {"flashers": ["flasher_solo_left", "flasher_amp_left", "flasher_roof_left", "flasher_kaiju_top"], "order": "simultaneous", "t": 0.20, "hold": 0.28, "fadeOut": 0.32, "repeats": 2, "repeatInterval": 0.74, "color": "amber", "intensity": 0.96, "bloomRadius": 124.0},
            {"rising": "rising_pyro_riser", "sequence": [
                {"t": 0.00, "state": "hatch_open_strobe"},
                {"t": 0.14, "state": "pyro_emerging"},
                {"t": 0.36, "state": "pyro_up_idle"},
            ]},
            {"fx": "fx_jackpot_ring", "at": [182, 524], "t": 0.26, "seconds": 0.65, "color": "amber", "scale": [0.4, 2.0]},
            {"shake": {"t": 0.18, "seconds": 0.18, "amp": 4.8, "freq": 2.0, "waveform": "single_recoil_kick"}},
            {"sound": "sfx_pyro_riser_rise", "t": 0.0},
            _hud(
                2.03, "PYRO DETONATOR!", "CHARGE & HIT ONCE!", "+{points}", "1-HIT UP!",
                "amber", 2.0, "burst", 2.2,
                board_mode="full_board_takeover", transition="zoom_slam",
                strip_title="PYRO RIG UP!", strip_subtitle="CHARGE & SMASH!",
                replaces_score=True, board_fx="fx_jackpot_ring", board_anim="pyro_curtain_blast",
            ),
        ],
    ))
    reg_msg("tower_rise", "PYRO DETONATOR!", "CHARGE & HIT ONCE!", 2.03, 7, "amber")

    shows.append(_show(
        "pyro_riser_ending", "tower_ending", 1.15, 5, demo_rising="pyro_up_idle", demo_values={"points": "3,000,000"},
        tracks=[
            {"gi": [[0.0, 0.46], [0.22, 0.72, "red"], [1.15, 0.46]], "easing": "easeOutCubic"},
            {"lamps": "group:stage_lights", "order": "simultaneous", "t": 0.0, "hold": 0.22, "fadeOut": 0.18, "repeats": 2, "repeatInterval": 0.45, "color": "red"},
            {"flashers": ["flasher_solo_left"], "order": "simultaneous", "t": 0.06, "hold": 0.16, "fadeOut": 0.20, "color": "red", "intensity": 0.86, "bloomRadius": 94.0},
            {"sound": "sfx_tower_ending", "t": 0.0},
            _hud(
                1.15, "PYRO CHARGED UP!", "SMASH FOR {points}!", "PYRO HOT", "BLAST!",
                "red", 2.0, "strobe", 2.0,
                board_mode="strip_banner", transition="fade",
                strip_title="SMASH PYRO NOW!", strip_subtitle="HIT FOR {points}!",
                replaces_score=True, replaces_score_sec=1.15, board_anim="pyro_curtain_blast",
            ),
        ],
    ))
    reg_msg("tower_ending", "PYRO CHARGED UP!", "SMASH FOR {points}!", 1.15, 5, "red")

    # Single-Hit Climax: ONE-SHOT PYRO DETONATION (Signature Palette #5: MOLTEN ORANGE-FLAME! sfx_pyro_riser_hit ONLY!)
    shows.append(_show(
        "pyro_curtain_blast", "bonus:tower_super", 2.43, 8,
        demo_rising="pyro_up_hit", demo_score=(11200000, 15700000),
        demo_values={"points": "4,500,000"},
        tracks=[
            {"gi": [[0.0, 0.16, "orange"], [0.20, 1.00, "orange"], [0.95, 1.00, "lava"], [1.65, 0.98, "orange"], [2.43, 0.40]], "easing": "easeOutQuart"},
            {"lamps": STAGE_PERIMETER_LAMPS, "order": "radial", "origin": [182, 524], "t": 0.0, "step": 0.010, "hold": 0.72, "fadeOut": 0.34, "repeats": 2, "repeatInterval": 0.96, "palette": ["orange", "lava", "gold"]},
            {"flashers": ["flasher_solo_left", "flasher_amp_left", "flasher_roof_left", "flasher_kaiju_top", "flasher_vinyl_top", "flasher_vuk_right", "flasher_scoop_r", "flasher_sling_r"], "order": "radial", "origin": [182, 524], "t": 0.08, "step": 0.04, "hold": 0.34, "fadeOut": 0.34, "repeats": 2, "repeatInterval": 0.88, "palette": ["orange", "lava", "gold", "orange"], "intensity": 1.00, "bloomRadius": 154.0},
            {"rising": "rising_pyro_riser", "sequence": [
                {"t": 0.0, "state": "pyro_up_hit"},
                {"t": 1.45, "state": "pyro_emerging"},
                {"t": 1.85, "state": "hatch_closed"},
            ]},
            {"fx": "fx_jackpot_ring", "at": [182, 524], "t": 0.08, "seconds": 0.78, "color": "orange", "scale": [0.4, 2.3]},
            {"fx": "fx_spark_3", "at": [182, 524], "t": 0.04, "seconds": 0.56, "color": "gold", "scale": [0.7, 2.0]},
            {"sprite": "char_blue_guitarist", "frame": "encore_cheer", "t": 0.0, "seconds": 2.2},
            {"sprite": "char_yellow_drummer", "frame": "encore_cheer", "t": 0.0, "seconds": 2.2},
            {"shake": {"t": 0.08, "seconds": 0.22, "amp": 5.6, "freq": 2.0, "waveform": "single_recoil_kick"}},
            {"sound": "sfx_pyro_riser_hit", "t": 0.0},
            {"sound": "sfx_pyro_riser_lower", "t": 1.45},
            _hud(
                2.43, "PYRO DETONATION!", "+{points} BLAST!", "SHIELD WON", "BOOM!",
                "red", 2.0, "burst", 2.2,
                board_mode="full_board_takeover", transition="iris_burst",
                strip_title="PYRO DETONATION", strip_subtitle="+{points}!",
                replaces_score=True, board_fx="fx_jackpot_ring", board_anim="pyro_curtain_blast",
            ),
        ],
    ))
    reg_msg("bonus:tower_super", "PYRO DETONATION!", "+{points} BLAST!", 2.43, 8, "red")

    # =========================================================================
    # F. RIFF COMBOS, BANKS, SHUFFLED BACKSTAGE RIDER & STAGE MECHS
    # =========================================================================
    shows.append(_show(
        "combo_riff_step", "combo:step", 1.22, 5, demo_values={"count": "3", "points": "900,000"},
        tracks=[
            {"gi": [[0.0, 0.40], [0.18, 0.78, "cyan"], [1.22, 0.40]], "easing": "easeOutCubic"},
            {"lamps": ["group:shot_pips", "group:eq_right"], "order": "left_to_right", "t": 0.0, "step": 0.03, "hold": 0.36, "fadeOut": 0.24, "color": "cyan"},
            {"flashers": ["flasher_roof_left", "flasher_vinyl_top"], "order": "simultaneous", "t": 0.06, "hold": 0.20, "fadeOut": 0.26, "color": "cyan", "intensity": 0.92, "bloomRadius": 116.0},
            {"sound": "sfx_ramp_guitar", "t": 0.0},
            _hud(
                1.22, "{count}-WAY RIFF!", "+{points}", "{count}-WAY!", "RIFF!",
                "cyan", 2.0, "chase", 2.0,
                board_mode="strip_banner", transition="wipe_left",
                strip_title="{count}X +{points}!", strip_subtitle="+{points}",
                replaces_score=True, replaces_score_sec=1.22, board_anim="riff_pick_shred",
            ),
        ],
    ))
    reg_msg("combo:step", "{count}-WAY RIFF!", "+{points}", 1.22, 5, "cyan")

    shows.append(_show(
        "combo_voltage_shred", "combo:grand", 2.03, 8, demo_values={"count": "5", "points": "3,000,000"},
        tracks=[
            {"gi": [[0.0, 0.22, "cyan"], [0.20, 0.90, "cyan"], [0.95, 0.86, "blue"], [2.03, 0.40]], "easing": "easeOutQuart"},
            {"lamps": STAGE_PERIMETER_LAMPS, "order": "left_to_right", "t": 0.0, "step": 0.012, "hold": 0.65, "fadeOut": 0.34, "palette": ["cyan", "blue", "yellow"]},
            {"flashers": ["flasher_amp_left", "flasher_roof_left", "flasher_kaiju_top", "flasher_vinyl_top", "flasher_vuk_right"], "order": "left_to_right", "t": 0.08, "step": 0.07, "hold": 0.30, "fadeOut": 0.32, "repeats": 2, "repeatInterval": 0.78, "color": "cyan", "intensity": 0.96, "bloomRadius": 122.0},
            {"fx": "fx_jackpot_ring", "at": [264, 224], "t": 0.08, "seconds": 0.68, "color": "cyan", "scale": [0.4, 2.0]},
            {"sprite": "char_blue_guitarist", "frame": "encore_cheer", "t": 0.0, "seconds": 1.8},
            {"shake": {"t": 0.08, "seconds": 0.18, "amp": 5.0, "freq": 2.0, "waveform": "single_recoil_kick"}},
            {"sound": "sfx_band_recruit", "t": 0.0},
            _hud(
                2.03, "VOLTAGE SHRED!", "{count}-WAY +{points}", "MAX COMBO", "{count}-WAY!",
                "cyan", 2.0, "burst", 2.2,
                board_mode="full_board_takeover", transition="zoom_slam",
                strip_title="VOLTAGE SHRED!", strip_subtitle="+{points}!",
                replaces_score=True, board_fx="fx_jackpot_ring", board_anim="riff_pick_shred",
            ),
        ],
    ))
    reg_msg("combo:grand", "VOLTAGE SHRED!", "{count}-WAY +{points}", 2.03, 8, "cyan")

    # Banks (Compact local Tier 5 cues — strictly smaller than Band Recruit!)
    for sid, ev, title, sub, st_t, st_s, badge, sbadge, col, order_k, lgrp, fls, snd, dvals in [
        ("bank_rok_clear",      "bank:rok",          "R-O-K CLEARED!",  "+{points} {bonus_x}X",  "R-O-K CLEARED!",  "+{points} {bonus_x}X", "{bonus_x}X BON", "{bonus_x}X BON", "red",     "bottom_up",     "group:bank_rok",     ["flasher_solo_left"],     "sfx_drop_jam_rok",     {"points": "500,000", "bonus_x": "4"}),
        ("bank_amp_clear",      "bank:amp",          "A-M-P BLASTED!",  "+{points} PYRO UP!",    "A-M-P BLASTED!",  "+{points} PYRO UP",    "PYRO UP!",       "PYRO UP!",       "yellow",  "top_down",      "group:bank_amp",     ["flasher_amp_left"],      "sfx_amp_standup",      {"points": "600,000"}),
        ("bank_solo_clear",     "bank:solo",         "SOLO BANK HIT!",  "+{points} ARMED",       "SOLO BANK HIT!",  "+{points} ARMED",      "KICK LIT",       "KICK LIT",       "cyan",    "bottom_up",     "group:bank_solo",    ["flasher_solo_left"],     "sfx_amp_standup",      {"points": "650,000"}),
        ("bank_speakers_clear", "bank:speakers",     "SPEAKER BLAST!",  "+{points} {hype}%!",    "BLAST +{points}", "+{points} {hype}%",    "{hype}% HYPE",   "{hype}% UP!",    "magenta", "right_left",    "group:bank_speaker", ["flasher_scoop_r"],       "sfx_turntable_whirl",  {"points": "700,000", "hype": "65"}),
        ("bank_stage_clear",    "bank:stage_lights", "STAGE LIT!",      "+{points} {bonus_x}X",  "STAGE LIT!",      "+{points} {bonus_x}X", "{bonus_x}X BON", "{bonus_x}X BON", "purple",  "left_to_right", "group:stage_lights", ["flasher_kaiju_top"],     "sfx_rollover_amp",     {"points": "400,000", "bonus_x": "3"}),
    ]:
        shows.append(_show(
            sid, ev, 1.35, 5, demo_values=dvals,
            tracks=[
                {"gi": [[0.0, 0.40], [0.22, 0.62, col], [0.95, 0.48], [1.35, 0.40]], "easing": "easeOutCubic"},
                {"lamps": [lgrp, "group:eq_right"], "order": order_k, "t": 0.0, "step": 0.05, "hold": 0.34, "fadeOut": 0.22, "color": col},
                {"flashers": fls, "order": "simultaneous", "t": 0.08, "hold": 0.14, "fadeOut": 0.18, "color": col, "intensity": 0.82, "bloomRadius": 80.0},
                {"sound": snd, "t": 0.0},
                _hud(
                    1.35, title, sub, badge, sbadge,
                    col, 2.0, "chase", 2.0,
                    board_mode="strip_banner", transition="wipe_left",
                    strip_title=st_t, strip_subtitle=st_s,
                    replaces_score=True, replaces_score_sec=1.35,
                ),
            ],
        ))
        reg_msg(ev, title, sub, 1.35, 5, col)

    # Shuffled Backstage Rider Lit (dedicated magenta Soundboard arrow + pips — NEVER shares lamp_extra_ball!)
    shows.append(_show(
        "backstage_rider_lit", "mode:backstage_lit", 1.15, 5,
        tracks=[
            {"gi": [[0.0, 0.40], [0.20, 0.58, "magenta"], [1.15, 0.40]], "easing": "easeOutCubic"},
            {"lamps": ["lamp_shot_soundboard_arrow", "lamp_shot_soundboard_pip_1", "lamp_shot_soundboard_pip_2"], "order": "simultaneous", "t": 0.0, "hold": 0.42, "fadeOut": 0.24, "color": "magenta"},
            {"flashers": ["flasher_scoop_r"], "order": "simultaneous", "t": 0.06, "hold": 0.14, "fadeOut": 0.18, "color": "magenta", "intensity": 0.80, "bloomRadius": 76.0},
            {"sound": "sfx_soundboard_scoop", "t": 0.0},
            _hud(
                1.15, "BACKSTAGE LIT!", "SOUNDBOARD SCOOP!", "SOUNDBOARD", "SCOOP!",
                "magenta", 1.8, "chase", 2.0,
                board_mode="strip_banner", transition="wipe_left",
                strip_title="RIDER:SOUNDBOARD", strip_subtitle="SOUNDBOARD SCOOP!",
                replaces_score=True, replaces_score_sec=1.15,
            ),
        ],
    ))
    reg_msg("mode:backstage_lit", "BACKSTAGE LIT!", "SOUNDBOARD SCOOP!", 1.15, 5, "magenta")

    shows.append(_show(
        "backstage_rider_award", "mode_start:backstage_rider", 1.89, 6,
        demo_values={"perk": "AMP STROBE 2X", "points": "750,000"},
        tracks=[
            {"gi": [[0.0, 0.26, "purple"], [0.26, 0.82, "purple"], [1.20, 0.68, "magenta"], [1.89, 0.46]], "easing": "easeOutCubic"},
            {"lamps": ["lamp_shot_soundboard_arrow", "group:eq_left", "group:locks"], "order": "radial", "origin": [424, 628], "t": 0.0, "step": 0.025, "hold": 0.50, "fadeOut": 0.28, "palette": ["purple", "magenta", "cyan"]},
            {"flashers": ["flasher_scoop_r", "flasher_sling_r", "flasher_vuk_right"], "order": "simultaneous", "t": 0.14, "hold": 0.20, "fadeOut": 0.26, "color": "purple", "intensity": 0.90, "bloomRadius": 108.0},
            {"fx": "fx_jackpot_ring", "at": [424, 628], "t": 0.10, "seconds": 0.60, "color": "purple", "scale": [0.4, 1.9]},
            {"sound": "sfx_soundboard_scoop", "t": 0.0},
            {"sound": "sfx_bonus_tally", "t": 0.20},
            _hud(
                1.89, "BACKSTAGE RIDER!", "{perk}", "+{points}", "PERK!",
                "purple", 2.0, "burst", 2.2,
                board_mode="strip_banner", transition="zoom_slam",
                strip_title="{perk}", strip_subtitle="+{points}",
                replaces_score=True, replaces_score_sec=1.4, board_fx="fx_jackpot_ring", board_anim="eq_spectrum_wave",
            ),
        ],
    ))
    reg_msg("mode_start:backstage_rider", "BACKSTAGE RIDER!", "{perk}", 1.89, 6, "purple")

    shows.append(_show(
        "amp_strobe_active", "mode:amp_strobe", 1.35, 5, demo_values={"seconds": "18"},
        tracks=[
            {"gi": [[0.0, 0.40], [0.20, 0.66, "amber"], [0.85, 0.56, "yellow"], [1.35, 0.46]], "easing": "easeOutCubic"},
            {"lamps": ["lamp_mode_amp_overload", "group:bank_amp"], "order": "bottom_up", "t": 0.0, "step": 0.04, "hold": 0.38, "fadeOut": 0.24, "color": "amber"},
            {"flashers": ["flasher_amp_left"], "order": "simultaneous", "t": 0.08, "hold": 0.14, "fadeOut": 0.18, "color": "amber", "intensity": 0.82, "bloomRadius": 84.0},
            {"sound": "sfx_amp_standup", "t": 0.0},
            _hud(
                1.35, "AMP STROBE LIVE!", "DOUBLE SCORE {seconds}S", "{seconds}S ON", "DOUBLE!",
                "amber", 2.0, "burst", 2.2,
                board_mode="strip_banner", transition="zoom_slam",
                strip_title="2X AMP {seconds}S!", strip_subtitle="DOUBLE {seconds}S",
                replaces_score=True, replaces_score_sec=1.35, board_anim="encore_chant_crowd",
            ),
        ],
    ))
    reg_msg("mode:amp_strobe", "AMP STROBE LIVE!", "DOUBLE SCORE {seconds}S", 1.35, 5, "amber")

    # Compact local utility cues — strictly dimmer than Band Member Recruits!
    shows.append(_show(
        "kickback_armed", "mode:kickback_lit", 1.15, 5,
        tracks=[
            {"gi": [[0.0, 0.40], [0.22, 0.58, "yellow"], [1.15, 0.40]], "easing": "easeOutCubic"},
            {"lamps": ["lamp_kickback_ready", "lamp_roll_left_outlane"], "order": "bottom_up", "t": 0.0, "step": 0.08, "hold": 0.36, "fadeOut": 0.20, "color": "yellow"},
            {"flashers": ["flasher_solo_left"], "order": "simultaneous", "t": 0.06, "hold": 0.12, "fadeOut": 0.18, "color": "yellow", "intensity": 0.78, "bloomRadius": 76.0},
            {"sound": "sfx_kickback_amp", "t": 0.0},
            _hud(
                1.15, "KICKBACK ARMED!", "LEFT LANE SHIELD", "ARMED", "L-SHIELD",
                "yellow", 1.8, "chase", 2.0,
                board_mode="strip_banner", transition="wipe_left",
                strip_title="KICKBACK ARMED!", strip_subtitle="LEFT SHIELD ON",
                replaces_score=True, replaces_score_sec=1.15,
            ),
        ],
    ))
    reg_msg("mode:kickback_lit", "KICKBACK ARMED!", "LEFT LANE SHIELD", 1.15, 5, "yellow")

    shows.append(_show(
        "post_encore_up", "mode:post_up", 1.15, 5, demo_values={"seconds": "16"},
        tracks=[
            {"gi": [[0.0, 0.40], [0.20, 0.58, "cyan"], [1.15, 0.40]], "easing": "easeOutCubic"},
            {"lamps": ["lamp_shoot_again", "group:lower_lanes"], "order": "simultaneous", "t": 0.0, "hold": 0.36, "fadeOut": 0.20, "color": "cyan"},
            {"flashers": ["flasher_sling_r"], "order": "simultaneous", "t": 0.06, "hold": 0.12, "fadeOut": 0.18, "color": "cyan", "intensity": 0.78, "bloomRadius": 76.0},
            {"sprite": "post_encore_save", "frame": "post_up", "t": 0.0, "seconds": 1.15},
            {"sound": "sfx_diverter_stage", "t": 0.0},
            _hud(
                1.15, "CENTER SHIELD UP!", "ACTIVE {seconds}S", "{seconds}S UP", "{seconds}S UP",
                "cyan", 1.8, "chase", 2.0,
                board_mode="strip_banner", transition="vertical_flip",
                strip_title="CENTER SHIELD!", strip_subtitle="UP FOR {seconds}S",
                replaces_score=True, replaces_score_sec=1.15,
            ),
        ],
    ))
    reg_msg("mode:post_up", "CENTER SHIELD UP!", "ACTIVE {seconds}S", 1.15, 5, "cyan")

    shows.append(_show(
        "post_encore_down", "mode:post_down", 0.72, 5,
        tracks=[
            {"sprite": "post_encore_save", "frame": "post_down", "t": 0.0, "seconds": 0.72},
            {"lamps": ["lamp_shoot_again"], "order": "simultaneous", "t": 0.0, "hold": 0.16, "fadeOut": 0.18, "color": "amber"},
            {"sound": "sfx_diverter_stage", "t": 0.0},
        ],
    ))

    shows.append(_show(
        "post_encore_bounce", "hit:post_encore_save", 0.62, 4,
        tracks=[
            {"gi": [[0.0, 0.40], [0.07, 0.62, "cyan"], [0.58, 0.40]], "easing": "easeOutQuad"},
            {"lamps": ["lamp_shoot_again", "group:lower_lanes"], "order": "simultaneous", "t": 0.0, "hold": 0.22, "fadeOut": 0.18, "color": "cyan"},
            {"flashers": ["flasher_sling_r", "flasher_solo_left"], "order": "simultaneous", "t": 0.0, "hold": 0.09, "fadeOut": 0.14, "color": "cyan", "intensity": 0.80, "bloomRadius": 80.0},
            {"fx": "fx_ripple", "at": [248.5, 886.0], "t": 0.0, "seconds": 0.42, "color": "cyan", "scale": [0.4, 1.6]},
            {"shake": {"t": 0.0, "seconds": 0.12, "amp": 2.0, "freq": 2.0, "waveform": "single_recoil_kick"}},
            {"sound": "sfx_kickback_amp", "t": 0.0},
            _hud(
                0.62, "STAGE SHIELD HIT!", "KEEP ROCKING!", "SHIELD!", "SAVED!",
                "cyan", 1.8, "chase", 2.0,
                board_mode="message_bay", transition="fade",
                strip_title="SHIELD HIT!", strip_subtitle="KEEP ROCKING!",
                replaces_score=False,
            ),
        ],
    ))

    shows.append(_show(
        "ramp_rollback_riff", "ramp_rollback", 0.56, 4,
        tracks=[
            {"gi": [[0.0, 0.40], [0.06, 0.64, "yellow"], [0.52, 0.40]], "easing": "easeOutQuad"},
            {"lamps": ["group:shot_arrows"], "order": "left_to_right", "t": 0.0, "step": 0.03, "hold": 0.18, "fadeOut": 0.14, "color": "yellow"},
            {"flashers": ["flasher_roof_left", "flasher_vinyl_top"], "order": "simultaneous", "t": 0.0, "hold": 0.08, "fadeOut": 0.12, "color": "yellow", "intensity": 0.80, "bloomRadius": 88.0},
            {"fx": "fx_spark_1", "at": [260, 480], "t": 0.0, "seconds": 0.34, "color": "yellow", "scale": [0.50, 1.65]},
            {"shake": {"t": 0.0, "seconds": 0.13, "amp": 2.2, "freq": 2.0, "waveform": "single_recoil_kick"}},
            {"sound": "sfx_ramp_crowd_surf", "t": 0.0},
            _hud(
                0.56, "RAMP SLIDE!", "CRANK IT UP!", "SLIDE!", "SLIDE!",
                "yellow", 1.8, "chase", 2.0,
                board_mode="message_bay", transition="fade",
                strip_title="RAMP SLIDE!", strip_subtitle="CRANK IT UP!",
                replaces_score=False,
            ),
        ],
    ))

    shows.append(_show(
        "diverter_stage_open", "mode:diverter_open", 0.90, 5,
        tracks=[
            {"toy": "diverter_stage_right", "angle": [[0.0, 116.0], [0.22, 146.0], [0.90, 146.0]], "easing": "easeOutBack"},
            {"lamps": ["lamp_vinyl_boost"], "order": "simultaneous", "t": 0.0, "hold": 0.34, "fadeOut": 0.24, "color": "purple"},
            {"flashers": ["flasher_vuk_right", "flasher_vinyl_top"], "order": "simultaneous", "t": 0.06, "hold": 0.18, "fadeOut": 0.24, "color": "purple", "intensity": 0.92, "bloomRadius": 122.0},
            {"sound": "sfx_diverter_stage", "t": 0.0},
        ],
    ))

    shows.append(_show(
        "extra_ball_reserve", "bonus:encore_reserve", 1.89, 7, demo_values={"points": "3,500,000"},
        tracks=[
            {"gi": [[0.0, 0.32, "amber"], [0.22, 0.88, "amber"], [1.25, 0.72, "cyan"], [1.89, 0.40]], "easing": "easeOutCubic"},
            {"lamps": ["lamp_extra_ball", "group:eq_right", "group:locks"], "order": "radial", "origin": [424, 628], "t": 0.0, "step": 0.025, "hold": 0.56, "fadeOut": 0.30, "color": "amber"},
            {"flashers": ["flasher_scoop_r", "flasher_vuk_right", "flasher_vinyl_top", "flasher_kaiju_top"], "order": "simultaneous", "t": 0.10, "hold": 0.26, "fadeOut": 0.34, "color": "amber", "intensity": 0.94, "bloomRadius": 122.0},
            {"sound": "sfx_extra_ball", "t": 0.0},
            _hud(
                1.89, "ENCORE RESERVE!", "+{points}", "EB RESERVE", "+3.5M!",
                "yellow", 2.0, "burst", 2.2,
                board_mode="full_board_takeover", transition="zoom_slam",
                strip_title="ENCORE RESERVE!", strip_subtitle="+{points}",
                replaces_score=True, board_fx="fx_jackpot_ring", board_anim="encore_finale_show",
            ),
        ],
    ))
    reg_msg("bonus:encore_reserve", "ENCORE RESERVE!", "+{points}", 1.89, 7, "yellow")

    # =========================================================================
    # G. GRAND FINALE: 4-BALL 45s JUMPING-SPOTLIGHT HEADLINER ENCORE FINALE!
    # =========================================================================
    shows.append(_show(
        "encore_finale_lit", "mode_complete:finale_lit", 2.03, 7,
        tracks=[
            {"gi": [[0.0, 0.24, "purple"], [0.26, 0.92, "purple"], [1.10, 0.86, "uv"], [2.03, 0.46]], "easing": "easeOutCubic"},
            {"lamps": STAGE_PERIMETER_LAMPS, "order": "bottom_up", "t": 0.0, "step": 0.012, "hold": 0.56, "fadeOut": 0.30, "palette": ["purple", "magenta", "gold"]},
            {"flashers": ["flasher_roof_left", "flasher_kaiju_top", "flasher_vinyl_top", "flasher_scoop_r"], "order": "simultaneous", "t": 0.14, "hold": 0.26, "fadeOut": 0.32, "repeats": 2, "repeatInterval": 0.76, "color": "purple", "intensity": 0.96, "bloomRadius": 128.0},
            {"sound": "sfx_band_recruit", "t": 0.0},
            _hud(
                2.03, "FINALE READY!", "SOUNDBOARD OR MOUTH", "ALL 3 DONE", "4-BALL!",
                "yellow", 2.0, "burst", 2.2,
                board_mode="full_board_takeover", transition="iris_burst",
                strip_title="FINALE READY!", strip_subtitle="SOUNDBOARD/MOUTH!",
                replaces_score=True, board_fx="fx_jackpot_ring", board_anim="encore_finale_show",
            ),
        ],
    ))
    reg_msg("mode_complete:finale_lit", "FINALE READY!", "SOUNDBOARD OR MOUTH", 2.03, 7, "yellow")

    # HEADLINER ENCORE FINALE START (Signature Palette #3: ROYAL ULTRAVIOLET PURPLE + VIOLET-ORCHID LASER! Blazing 60%+, ZERO cyan-white!)
    shows.append(_show(
        "encore_finale_start", "mode_start:encore_finale", 3.65, 9, music="music_wizard",
        demo_rising="pyro_up_idle", demo_score=(26000000, 31500000),
        demo_values={"balls": "4", "seconds": "45"},
        demo_balls=[
            {"path": [[473, 780], [473, 180], [420, 92], [264, 224], [180, 620], [180, 840]], "t": 0.0, "seconds": 3.0, "trailColor": "purple"},
            {"path": [[424, 628], [260, 560], [182, 524], [260, 380], [340, 860]], "t": 0.45, "seconds": 2.9, "trailColor": "uv"},
            {"path": [[330, 316], [356, 160], [264, 126], [122, 102], [64, 208]], "t": 0.90, "seconds": 2.4, "elevated": True, "trailColor": "magenta"},
            {"path": [[176, 324], [140, 174], [260, 162], [434, 122], [506, 168]], "t": 1.35, "seconds": 2.1, "elevated": True, "trailColor": "gold"},
        ],
        tracks=[
            {"gi": [[0.0, 0.12, "purple"], [0.65, 0.16, "purple"], [0.95, 1.00, "uv"], [1.75, 1.00, "purple"], [2.55, 1.00, "uv"], [3.65, 0.58]], "easing": "easeOutQuart"},
            {"lamps": STAGE_PERIMETER_LAMPS, "order": "top_down", "t": 0.72, "step": 0.012, "hold": 0.78, "fadeOut": 0.36, "repeats": 2, "repeatInterval": 1.25, "palette": ["uv", "purple", "magenta"]},
            {"flashers": ["flasher_roof_left", "flasher_kaiju_top", "flasher_vinyl_top", "flasher_amp_left", "flasher_vuk_right", "flasher_solo_left", "flasher_scoop_r", "flasher_sling_r"], "order": "top_down", "t": 0.92, "step": 0.04, "hold": 0.34, "fadeOut": 0.34, "repeats": 2, "repeatInterval": 0.95, "palette": ["uv", "purple", "magenta", "gold"], "intensity": 1.00, "bloomRadius": 168.0},
            {"fx": "fx_jackpot_ring", "at": [264, 224], "t": 0.92, "seconds": 0.78, "color": "uv", "scale": [0.4, 2.3]},
            {"fx": "fx_jackpot_ring", "at": [182, 524], "t": 1.28, "seconds": 0.74, "color": "purple", "scale": [0.4, 2.2]},
            {"fx": "fx_jackpot_ring", "at": [422, 226], "t": 1.65, "seconds": 0.76, "color": "uv", "scale": [0.4, 2.3]},
            {"toy": "toy_vinyl_turntable", "rpm": [[0.0, 24.0], [0.95, 78.0], [3.65, 64.0]], "easing": "easeOutCubic"},
            {"sprite": "char_blue_guitarist", "frame": "encore_cheer", "t": 0.80, "seconds": 2.80},
            {"sprite": "char_yellow_drummer", "frame": "encore_cheer", "t": 0.80, "seconds": 2.80},
            {"sprite": "post_encore_save", "frame": "post_up", "t": 0.92, "seconds": 2.70},
            {"shake": {"t": 0.92, "seconds": 0.22, "amp": 6.0, "freq": 2.0, "waveform": "single_recoil_kick"}},
            {"music": "music_wizard", "t": 0.90},
            {"sound": "sfx_kaiju_jaw", "t": 0.0},
            {"sound": "sfx_band_recruit", "t": 0.92},
            _hud(
                3.65, "HEADLINER FINALE!", "{balls} BALLS {seconds}S SHOW", "FINALE!", "ROOFTOP",
                "purple", 2.0, "burst", 2.2,
                board_mode="full_board_takeover", transition="iris_burst",
                strip_title="ENCORE FINALE!", strip_subtitle="{balls} BALLS {seconds}S!",
                replaces_score=True, board_fx="fx_jackpot_ring", board_anim="encore_finale_show",
            ),
        ],
    ))
    reg_msg("mode_start:encore_finale", "HEADLINER FINALE!", "{balls} BALLS {seconds}S SHOW", 3.65, 9, "purple")

    shows.append(_show(
        "jackpot_encore_spotlight", "jackpot:encore_spotlight", 1.89, 7,
        demo_values={"points": "10,000,000", "station": "GUITAR RAMP"},
        tracks=[
            {"gi": [[0.0, 0.44, "cyan"], [0.18, 0.92, "cyan"], [1.20, 0.80, "blue"], [1.89, 0.58]], "easing": "easeOutQuart"},
            {"lamps": ["group:eq_left", "group:eq_right", "group:stage_lights"], "order": "radial", "origin": [264, 224], "t": 0.0, "step": 0.018, "hold": 0.56, "fadeOut": 0.32, "palette": ["cyan", "blue", "yellow"]},
            {"flashers": ["flasher_roof_left", "flasher_kaiju_top", "flasher_vinyl_top", "flasher_vuk_right"], "order": "simultaneous", "t": 0.08, "hold": 0.26, "fadeOut": 0.32, "color": "cyan", "intensity": 0.96, "bloomRadius": 124.0},
            {"fx": "fx_jackpot_ring", "at": [264, 224], "t": 0.06, "seconds": 0.64, "color": "cyan", "scale": [0.4, 2.0]},
            {"shake": {"t": 0.06, "seconds": 0.18, "amp": 5.2, "freq": 2.0, "waveform": "single_recoil_kick"}},
            {"sound": "sfx_jackpot", "t": 0.0},
            _hud(
                1.89, "{station} SPOT!", "+{points}!", "SPOTLIGHT", "TIER UP!",
                "cyan", 2.0, "burst", 2.2,
                board_mode="full_board_takeover", transition="zoom_slam",
                strip_title="SPOTLIGHT HIT!", strip_subtitle="+{points}!",
                replaces_score=True, board_fx="fx_jackpot_ring", board_anim="encore_finale_show",
            ),
        ],
    ))
    reg_msg("jackpot:encore_spotlight", "{station} SPOT!", "+{points}!", 1.89, 7, "cyan")

    # FINALE LEGEND 25M SUPER (Signature Palette #4: BLAZING CRIMSON + GOLD FIREWORKS! 64%+ blazing!)
    shows.append(_show(
        "jackpot_finale_max", "jackpot:super", 2.43, 9,
        demo_values={"points": "25,000,000"},
        tracks=[
            {"gi": [[0.0, 0.22, "red"], [0.20, 1.00, "red"], [0.90, 1.00, "gold"], [1.65, 1.00, "crimson"], [2.43, 0.58]], "easing": "easeOutQuart"},
            {"lamps": STAGE_PERIMETER_LAMPS, "order": "bottom_up", "t": 0.0, "step": 0.010, "hold": 0.72, "fadeOut": 0.34, "repeats": 2, "repeatInterval": 0.96, "palette": ["red", "gold", "crimson"]},
            {"flashers": ["flasher_roof_left", "flasher_kaiju_top", "flasher_vinyl_top", "flasher_amp_left", "flasher_vuk_right", "flasher_solo_left", "flasher_scoop_r", "flasher_sling_r"], "order": "simultaneous", "t": 0.08, "hold": 0.34, "fadeOut": 0.34, "repeats": 2, "repeatInterval": 0.86, "palette": ["red", "gold", "crimson", "orange"], "intensity": 1.00, "bloomRadius": 158.0},
            {"fx": "fx_jackpot_ring", "at": [264, 224], "t": 0.08, "seconds": 0.74, "color": "red", "scale": [0.4, 2.3]},
            {"fx": "fx_jackpot_ring", "at": [182, 524], "t": 0.45, "seconds": 0.70, "color": "gold", "scale": [0.4, 2.2]},
            {"sprite": "char_blue_guitarist", "frame": "encore_cheer", "t": 0.0, "seconds": 2.3},
            {"sprite": "char_yellow_drummer", "frame": "encore_cheer", "t": 0.0, "seconds": 2.3},
            {"shake": {"t": 0.08, "seconds": 0.22, "amp": 6.0, "freq": 2.0, "waveform": "single_recoil_kick"}},
            {"sound": "sfx_jackpot", "t": 0.0},
            _hud(
                2.43, "FESTIVAL LEGEND!", "+{points} MAX!", "MAX HIT!", "MAX HIT!",
                "red", 2.0, "burst", 2.2,
                board_mode="full_board_takeover", transition="iris_burst",
                strip_title="FESTIVAL LEGEND", strip_subtitle="+{points}!",
                replaces_score=True, board_fx="fx_jackpot_ring", board_anim="encore_finale_show",
            ),
        ],
    ))
    reg_msg("jackpot:super", "FESTIVAL LEGEND!", "+{points} MAX!", 2.43, 9, "red")

    shows.append(_show(
        "encore_finale_complete", "mode_complete:encore_finale", 2.43, 7, music="music_main",
        demo_values={"total": "32,500,000"},
        tracks=[
            {"gi": [[0.0, 0.88, "purple"], [0.90, 0.78, "gold"], [2.43, 0.40]], "easing": "easeOutCubic"},
            {"lamps": STAGE_PERIMETER_LAMPS, "order": "top_down", "t": 0.0, "step": 0.015, "hold": 0.58, "fadeOut": 0.36, "palette": ["purple", "gold", "magenta"]},
            {"flashers": ["flasher_roof_left", "flasher_kaiju_top", "flasher_vinyl_top"], "order": "simultaneous", "t": 0.10, "hold": 0.26, "fadeOut": 0.32, "color": "gold", "intensity": 0.94, "bloomRadius": 120.0},
            {"music": "music_main", "t": 0.0},
            {"sound": "sfx_bonus_tally", "t": 0.0},
            _hud(
                2.43, "FINALE COMPLETE!", "TOTAL {total}", "SHOW WON!", "VICTORY!",
                "yellow", 1.8, "burst", 2.0,
                board_mode="full_board_takeover", transition="wipe_left",
                strip_title="FINALE COMPLETE", strip_subtitle="TOTAL {total}",
                replaces_score=True, board_anim="encore_finale_show",
            ),
        ],
    ))
    reg_msg("mode_complete:encore_finale", "FINALE COMPLETE!", "TOTAL {total}", 2.43, 7, "yellow")

    # =========================================================================
    # H. SIGNATURE ONCE-PER-GAME LAST-BALL ENCORE CHANT (MIDNIGHT INDIGO + CYAN STADIUM PULSE!)
    # =========================================================================
    shows.append(_show(
        "encore_chant", "multiball_start:encore_chant", 3.24, 8, music="music_wizard",
        demo_score=(38000000, 38000000), demo_values={"band": "3", "seconds": "15"},
        tracks=[
            {"gi": [[0.0, 0.12, "purple"], [0.81, 0.80, "cyan"], [1.22, 0.16, "purple"], [1.62, 0.84, "purple"], [2.03, 0.18, "purple"], [2.43, 0.90, "cyan"], [3.24, 0.72, "purple"]], "easing": "easeInOutSine"},
            {"lamps": "all", "order": "bottom_up", "t": 0.0, "step": 0.010, "hold": 0.40, "fadeOut": 0.24, "repeats": 3, "repeatInterval": 0.81, "palette": ["purple", "cyan", "blue"]},
            {"flashers": ["flasher_roof_left", "flasher_kaiju_top", "flasher_vinyl_top", "flasher_amp_left", "flasher_vuk_right"], "order": "simultaneous", "t": 0.81, "hold": 0.26, "fadeOut": 0.30, "repeats": 3, "repeatInterval": 0.81, "color": "cyan", "intensity": 0.94, "bloomRadius": 128.0},
            {"fx": "fx_jackpot_ring", "at": [264, 224], "t": 0.81, "seconds": 0.68, "color": "cyan", "scale": [0.4, 2.0]},
            {"fx": "fx_jackpot_ring", "at": [422, 226], "t": 2.43, "seconds": 0.70, "color": "purple", "scale": [0.4, 2.0]},
            {"sprite": "char_blue_guitarist", "frame": "encore_cheer", "t": 0.80, "seconds": 2.40},
            {"sprite": "char_yellow_drummer", "frame": "encore_cheer", "t": 0.80, "seconds": 2.40},
            {"music": "music_wizard", "t": 2.43},
            {"sound": "sfx_crowd_encore_chant", "t": 0.0},
            {"sound": "sfx_kaiju_jaw", "t": 2.40},
            _hud(
                3.24, "EN-CORE! EN-CORE!", "CROWD DEMANDS {seconds}S", "BAND {band}/4!", "1 MORE!",
                "cyan", 2.0, "burst", 2.2,
                board_mode="full_board_takeover", transition="iris_burst",
                strip_title="CROWD ENCORE!", strip_subtitle="{seconds}S LAST BALL!",
                replaces_score=True, board_fx="fx_jackpot_ring", board_anim="encore_chant_crowd",
            ),
        ],
    ))
    reg_msg("multiball_start:encore_chant", "EN-CORE! EN-CORE!", "CROWD DEMANDS {seconds}S", 3.24, 8, "cyan")

    shows.append(_show(
        "encore_ball_start", "mode_start:encore_ball", 1.89, 6, music="music_wizard",
        demo_values={"seconds": "15"},
        tracks=[
            {"gi": [[0.0, 0.36, "cyan"], [0.22, 0.86, "yellow"], [1.20, 0.76, "cyan"], [1.89, 0.52]], "easing": "easeOutCubic"},
            {"lamps": ["group:locks", "group:eq_right", "group:stage_lights"], "order": "bottom_up", "t": 0.0, "step": 0.03, "hold": 0.50, "fadeOut": 0.28, "color": "yellow"},
            {"flashers": ["flasher_roof_left", "flasher_kaiju_top", "flasher_vinyl_top"], "order": "simultaneous", "t": 0.10, "hold": 0.26, "fadeOut": 0.32, "color": "yellow", "intensity": 0.94, "bloomRadius": 124.0},
            {"music": "music_wizard", "t": 0.0},
            {"sound": "sfx_launch", "t": 0.0},
            _hud(
                1.89, "ENCORE LIVE!", "DOUBLE SHOTS {seconds}S!", "{seconds}S LIVE", "DOUBLE!",
                "yellow", 2.0, "burst", 2.2,
                board_mode="strip_banner", transition="zoom_slam",
                strip_title="2X ENCORE {seconds}S!", strip_subtitle="{seconds}S DOUBLE!",
                replaces_score=True, replaces_score_sec=1.4, board_anim="encore_chant_crowd",
            ),
        ],
    ))
    reg_msg("mode_start:encore_ball", "ENCORE LIVE!", "DOUBLE SHOTS {seconds}S!", 1.89, 6, "yellow")

    shows.append(_show(
        "standing_ovation", "bonus:standing_ovation", 2.03, 8,
        demo_values={"points": "4,500,000", "station": "GUITAR RAMP"},
        tracks=[
            {"gi": [[0.0, 0.26, "magenta"], [0.20, 0.90, "magenta"], [0.95, 0.86, "amber"], [2.03, 0.52]], "easing": "easeOutQuart"},
            {"lamps": STAGE_PERIMETER_LAMPS, "order": "radial", "origin": [264, 224], "t": 0.0, "step": 0.012, "hold": 0.72, "fadeOut": 0.34, "palette": ["magenta", "amber", "cyan"]},
            {"flashers": ["flasher_roof_left", "flasher_kaiju_top", "flasher_vinyl_top", "flasher_amp_left", "flasher_vuk_right"], "order": "simultaneous", "t": 0.08, "hold": 0.32, "fadeOut": 0.34, "repeats": 2, "repeatInterval": 0.78, "color": "magenta", "intensity": 0.96, "bloomRadius": 124.0},
            {"fx": "fx_jackpot_ring", "at": [264, 224], "t": 0.06, "seconds": 0.68, "color": "magenta", "scale": [0.4, 2.0]},
            {"sprite": "char_blue_guitarist", "frame": "encore_cheer", "t": 0.0, "seconds": 1.9},
            {"sprite": "char_yellow_drummer", "frame": "encore_cheer", "t": 0.0, "seconds": 1.9},
            {"shake": {"t": 0.08, "seconds": 0.20, "amp": 5.4, "freq": 2.0, "waveform": "single_recoil_kick"}},
            {"sound": "sfx_bonus_tally", "t": 0.0},
            _hud(
                2.03, "STANDING OVATION!", "+{points}!", "{station}", "ENCORE!",
                "magenta", 2.0, "burst", 2.2,
                board_mode="full_board_takeover", transition="iris_burst",
                strip_title="STANDING OVATION", strip_subtitle="+{points}!",
                replaces_score=True, board_fx="fx_jackpot_ring", board_anim="encore_chant_crowd",
            ),
        ],
    ))
    reg_msg("bonus:standing_ovation", "STANDING OVATION!", "+{points}!", 2.03, 8, "magenta")

    shows.append(_show(
        "encore_expired", "mode:encore_expired", 1.15, 5, music="music_main",
        tracks=[
            {"gi": [[0.0, 0.52, "purple"], [0.50, 0.28, "purple"], [1.15, 0.40]], "easing": "easeOutCubic"},
            {"lamps": "group:eq_right", "order": "top_down", "t": 0.0, "step": 0.05, "hold": 0.22, "fadeOut": 0.22, "color": "purple"},
            {"music": "music_main", "t": 0.0},
            {"sound": "sfx_soundboard_scoop", "t": 0.0},
            _hud(
                1.15, "ENCORE TIMER END", "PLAY OUT LAST BALL", "LAST BALL", "PLAY ON!",
                "purple", 1.2, "fade", 1.2,
                board_mode="strip_banner", transition="fade",
                strip_title="ENCORE TIMER END", strip_subtitle="PLAY OUT BALL",
                replaces_score=True, replaces_score_sec=1.15,
            ),
        ],
    ))
    reg_msg("mode:encore_expired", "ENCORE TIMER END", "PLAY OUT LAST BALL", 1.15, 5, "purple")

    # =========================================================================
    # I. EVERY INTERACTIVE PLAYFIELD HARDWARE SWITCH (LIVELY CONCERT FLASHES!)
    # =========================================================================
    # Flippers (Tier 2 — micro feedback, unique 0.13 s length)
    for side, fid, snd in [("left", "flip_left", "sfx_flip_left"), ("right", "flip_right", "sfx_flip_right")]:
        shows.append(_show(
            f"flip_{side}", f"flip:{side}", 0.13, 2,
            tracks=[
                {"sprite": fid, "frame": f"main_{side}_flash", "t": 0.0, "seconds": 0.09},
                {"sound": snd, "t": 0.0},
            ],
        ))

    # 3-Drum Crescent Pop Bumpers (Tier 3 — crisp local stage punch!)
    for bid, col, cx, cy, fl, snd in [
        ("bumper_drum_snare",  "red",    424, 404, "flasher_vuk_right", "sfx_drum_snare"),
        ("bumper_drum_tom_l",  "blue",   396, 452, "flasher_scoop_r",   "sfx_drum_tom"),
        ("bumper_drum_cymbal", "yellow", 426, 492, "flasher_scoop_r",   "sfx_drum_cymbal"),
    ]:
        shows.append(_show(
            f"hit_{bid}", f"hit:{bid}", 0.42, 3,
            tracks=[
                {"gi": [[0.0, 0.40], [0.06, 0.62, col], [0.42, 0.40]], "easing": "easeOutCubic"},
                {"sprite": bid, "frame": f"{col}_hit", "t": 0.0, "seconds": 0.14},
                {"sprite": "char_yellow_drummer", "frame": "encore_cheer", "t": 0.0, "seconds": 0.40},
                {"flashers": [fl], "order": "simultaneous", "t": 0.0, "hold": 0.08, "fadeOut": 0.16, "color": col, "intensity": 0.88, "bloomRadius": 90.0},
                {"fx": "fx_spark_1", "at": [cx, cy], "t": 0.0, "seconds": 0.24, "color": col, "scale": [0.7, 1.35]},
                {"shake": {"t": 0.0, "seconds": 0.12, "amp": 2.0, "freq": 2.0, "waveform": "single_recoil_kick"}},
                {"sound": snd, "t": 0.0},
            ],
        ))

    # Single Right Crimson Speaker Slingshot (Tier 3)
    shows.append(_show(
        "hit_sling_amp_right", "hit:sling_amp_right", 0.36, 3,
        tracks=[
            {"gi": [[0.0, 0.40], [0.05, 0.60, "red"], [0.36, 0.40]], "easing": "easeOutCubic"},
            {"sprite": "sling_amp_right", "frame": "right_kick", "t": 0.0, "seconds": 0.12},
            {"flashers": ["flasher_sling_r"], "order": "simultaneous", "t": 0.0, "hold": 0.08, "fadeOut": 0.16, "color": "red", "intensity": 0.86, "bloomRadius": 88.0},
            {"fx": "fx_spark_1", "at": [367, 771], "t": 0.0, "seconds": 0.20, "color": "red", "scale": [0.7, 1.25]},
            {"sound": "sfx_slingshot", "t": 0.0},
        ],
    ))

    # Exposed Lower-Left R-O-K Drop Targets (Tier 4)
    for did, x, y in [("drop_rok_r", 111.5, 576), ("drop_rok_o", 115.5, 602), ("drop_rok_k", 119.5, 628)]:
        shows.append(_show(
            f"hit_{did}", f"hit:{did}", 0.48, 4,
            tracks=[
                {"gi": [[0.0, 0.40], [0.06, 0.64, "red"], [0.48, 0.40]], "easing": "easeOutCubic"},
                {"sprite": did, "frame": "hit", "t": 0.0, "seconds": 0.10},
                {"sprite": did, "frame": "down", "t": 0.10, "seconds": 0.36},
                {"lamps": [f"lamp_{did}", "lamp_shot_rok_bank_arrow"], "order": "simultaneous", "t": 0.0, "hold": 0.20, "fadeOut": 0.18, "color": "red"},
                {"flashers": ["flasher_solo_left"], "order": "simultaneous", "t": 0.0, "hold": 0.10, "fadeOut": 0.16, "color": "red", "intensity": 0.88, "bloomRadius": 92.0},
                {"fx": "fx_spark_2", "at": [x, y], "t": 0.0, "seconds": 0.24, "color": "red", "scale": [0.6, 1.25]},
                {"sound": "sfx_drop_jam_rok", "t": 0.0},
            ],
        ))

    # 8 Standup Targets (A-M-P, 3-Stage Solo, DJ Speakers — Tier 4)
    for tid, col, x, y, fl in [
        ("target_amp_a",       "yellow", 122.0, 265.5, "flasher_amp_left"),
        ("target_amp_m",       "yellow", 112.5, 291.5, "flasher_amp_left"),
        ("target_amp_p",       "yellow", 101.0, 317.5, "flasher_amp_left"),
        ("target_solo_1",      "blue",   114, 418, "flasher_solo_left"),
        ("target_solo_2",      "blue",   119, 448, "flasher_solo_left"),
        ("target_solo_3",      "blue",   124, 478, "flasher_solo_left"),
        ("target_speaker_hi",  "purple", 394, 548, "flasher_scoop_r"),
        ("target_speaker_sub", "purple", 414, 576, "flasher_scoop_r"),
    ]:
        shows.append(_show(
            f"hit_{tid}", f"hit:{tid}", 0.44, 4,
            tracks=[
                {"gi": [[0.0, 0.40], [0.06, 0.62, col], [0.44, 0.40]], "easing": "easeOutCubic"},
                {"sprite": tid, "frame": "hit_flash", "t": 0.0, "seconds": 0.14},
                {"lamps": [f"lamp_{tid}"], "order": "simultaneous", "t": 0.0, "hold": 0.20, "fadeOut": 0.18, "color": col},
                {"flashers": [fl], "order": "simultaneous", "t": 0.0, "hold": 0.10, "fadeOut": 0.16, "color": col, "intensity": 0.88, "bloomRadius": 90.0},
                {"fx": "fx_spark_1", "at": [x, y], "t": 0.0, "seconds": 0.22, "color": col, "scale": [0.6, 1.2]},
                {"sound": "sfx_amp_standup", "t": 0.0},
            ],
        ))

    # 9 Rollovers (Tier 3)
    for rid, lid, col, x, y in [
        ("roll_amp_skill_1",  "lamp_roll_amp_skill_1",  "yellow", 326, 92),
        ("roll_amp_skill_2",  "lamp_roll_amp_skill_2",  "yellow", 368, 76),
        ("roll_amp_skill_3",  "lamp_roll_amp_skill_3",  "yellow", 424, 64),
        ("roll_stage_1",      "lamp_roll_stage_1",      "blue",   216, 424),
        ("roll_stage_2",      "lamp_roll_stage_2",      "blue",   286, 408),
        ("roll_stage_3",      "lamp_roll_stage_3",      "blue",   340, 514),
        ("roll_left_outlane", "lamp_roll_left_outlane", "red",     64, 790),
        ("roll_left_inlane",  "lamp_roll_left_inlane",  "blue",   108, 838),
        ("roll_right_inlane", "lamp_roll_right_inlane", "blue",   416, 846),
    ]:
        shows.append(_show(
            f"enter_{rid}", f"enter:{rid}", 0.34, 3,
            tracks=[
                {"sprite": rid, "frame": "pressed", "t": 0.0, "seconds": 0.14},
                {"lamps": [lid], "order": "simultaneous", "t": 0.0, "hold": 0.16, "fadeOut": 0.14, "color": col},
                {"fx": "fx_ripple", "at": [x, y], "t": 0.0, "seconds": 0.24, "color": col, "scale": [0.4, 1.0]},
                {"sound": "sfx_rollover_amp", "t": 0.0},
            ],
        ))

    # Gate Plunger Exit (Tier 3)
    shows.append(_show(
        "gate_plunger_exit_pass", "gate_plunger_exit", 0.28, 3,
        tracks=[
            {"lamps": ["lamp_plunger_pip_4"], "order": "simultaneous", "t": 0.0, "hold": 0.12, "fadeOut": 0.12, "color": "yellow"},
            {"sound": "sfx_rollover_amp", "t": 0.0},
        ],
    ))

    # 2 High-Speed Vinyl/Lightning Spinners (Tier 4 — BOTH enter & spin!)
    for spid, col, x, y, fl in [
        ("spinner_left_lightning", "cyan",   171, 386, "flasher_amp_left"),
        ("spinner_vinyl_record",   "purple", 370, 326, "flasher_vinyl_top"),
    ]:
        shows.append(_show(
            f"spin_{spid}", [f"enter:{spid}", f"spin:{spid}"], 0.50, 4,
            tracks=[
                {"gi": [[0.0, 0.48], [0.08, 0.78, col], [0.50, 0.48]], "easing": "easeOutCubic"},
                {"lamps": ["lamp_vinyl_boost"], "order": "simultaneous", "t": 0.0, "hold": 0.22, "fadeOut": 0.18, "color": col},
                {"flashers": [fl], "order": "simultaneous", "t": 0.0, "hold": 0.10, "fadeOut": 0.18, "color": col, "intensity": 0.90, "bloomRadius": 112.0},
                {"toy": "toy_vinyl_turntable", "rpm": [[0.0, 62.0], [0.50, 28.0]], "easing": "easeOutCubic"},
                {"fx": "fx_spark_1", "at": [x, y], "t": 0.0, "seconds": 0.22, "color": col, "scale": [0.6, 1.2]},
                {"sound": "sfx_spinner_vinyl", "t": 0.0},
            ],
        ))

    # Captive Crystal Guitar Pick (Tier 4)
    shows.append(_show(
        "hit_captive_guitar_pick", "hit:captive_guitar_pick", 0.56, 4,
        tracks=[
            {"gi": [[0.0, 0.40], [0.08, 0.72, "cyan"], [0.56, 0.40]], "easing": "easeOutCubic"},
            {"sprite": "captive_guitar_pick", "frame": "hit_flare", "t": 0.0, "seconds": 0.22},
            {"lamps": ["lamp_captive_boost"], "order": "simultaneous", "t": 0.0, "hold": 0.22, "fadeOut": 0.18, "color": "cyan"},
            {"flashers": ["flasher_kaiju_top", "flasher_amp_left"], "order": "simultaneous", "t": 0.0, "hold": 0.14, "fadeOut": 0.22, "color": "cyan", "intensity": 0.90, "bloomRadius": 112.0},
            {"fx": "fx_spark_3", "at": [212, 354], "t": 0.0, "seconds": 0.30, "color": "cyan", "scale": [0.7, 1.45]},
            {"shake": {"t": 0.0, "seconds": 0.14, "amp": 2.4, "freq": 2.0, "waveform": "single_recoil_kick"}},
            {"sound": "sfx_captive_pick", "t": 0.0},
        ],
    ))

    # Rising Pyro Stage Rig Hit & Sink (Tier 4 / Tier 5)
    shows.append(_show(
        "hit_rising_pyro_riser", "hit:rising_pyro_riser", 0.62, 4, demo_rising="pyro_up_hit",
        tracks=[
            {"gi": [[0.0, 0.46], [0.06, 0.84, "amber"], [0.62, 0.46]], "easing": "easeOutCubic"},
            {"rising": "rising_pyro_riser", "sequence": [{"t": 0.0, "state": "pyro_up_hit"}, {"t": 0.26, "state": "pyro_up_idle"}]},
            {"lamps": ["group:stage_lights"], "order": "radial", "origin": [182, 524], "t": 0.0, "step": 0.025, "hold": 0.26, "fadeOut": 0.20, "color": "amber"},
            {"flashers": ["flasher_solo_left", "flasher_amp_left"], "order": "simultaneous", "t": 0.0, "hold": 0.16, "fadeOut": 0.24, "color": "amber", "intensity": 0.94, "bloomRadius": 118.0},
            {"fx": "fx_spark_3", "at": [182, 524], "t": 0.0, "seconds": 0.34, "color": "amber", "scale": [0.7, 1.6]},
            {"shake": {"t": 0.0, "seconds": 0.16, "amp": 2.8, "freq": 2.0, "waveform": "single_recoil_kick"}},
            {"sound": "sfx_pyro_riser_hit", "t": 0.0},
        ],
    ))

    shows.append(_show(
        "sunk_rising_pyro_riser", "sunk:rising_pyro_riser", 0.58, 5, demo_rising="hatch_closed",
        tracks=[
            {"rising": "rising_pyro_riser", "sequence": [{"t": 0.0, "state": "pyro_emerging"}, {"t": 0.28, "state": "hatch_closed"}]},
            {"lamps": "group:stage_lights", "order": "simultaneous", "t": 0.0, "hold": 0.18, "fadeOut": 0.22, "color": "blue"},
            {"sound": "sfx_pyro_riser_lower", "t": 0.0},
        ],
    ))

    # Kickback Amp Feedback Bounce (Tier 6 — crisp left-lane rescue flash, strictly subordinate to Band Solos & Recruits!)
    shows.append(_show(
        "enter_kickback_amp_left", "enter:kickback_amp_left", 1.15, 6,
        tracks=[
            {"gi": [[0.0, 0.36, "yellow"], [0.10, 0.70, "yellow"], [1.15, 0.40]], "easing": "easeOutCubic"},
            {"sprite": "kickback_amp_left", "frame": "kickback_fire", "t": 0.0, "seconds": 0.24},
            {"lamps": ["lamp_kickback_ready", "lamp_roll_left_outlane", "group:bank_rok"], "order": "bottom_up", "t": 0.0, "step": 0.04, "hold": 0.24, "fadeOut": 0.20, "color": "yellow"},
            {"flashers": ["flasher_solo_left"], "order": "simultaneous", "t": 0.02, "hold": 0.16, "fadeOut": 0.22, "color": "yellow", "intensity": 0.86, "bloomRadius": 94.0},
            {"fx": "fx_spark_3", "at": [64, 840], "t": 0.0, "seconds": 0.34, "color": "yellow", "scale": [0.7, 1.4]},
            {"shake": {"t": 0.0, "seconds": 0.18, "amp": 4.6, "freq": 2.0, "waveform": "single_recoil_kick"}},
            {"sound": "sfx_kickback_amp", "t": 0.0},
            _hud(
                1.15, "AMP KICKBACK!", "FEEDBACK RESCUE!", "SAVED!", "RESCUED!",
                "yellow", 2.0, "burst", 2.2,
                board_mode="strip_banner", transition="zoom_slam",
                strip_title="AMP KICKBACK!", strip_subtitle="RESCUE!",
                replaces_score=True, replaces_score_sec=1.15, board_anim="riff_pick_shred",
            ),
        ],
    ))

    # 3 Holes (Kaiju Mouth, Stage VUK, Soundboard Scoop — Tier 4)
    shows.append(_show(
        "enter_hole_kaiju_mouth", "enter:hole_kaiju_mouth", 0.85, 4,
        tracks=[
            {"gi": [[0.0, 0.42, "red"], [0.14, 0.92, "red"], [0.85, 0.48]], "easing": "easeOutCubic"},
            {"lamps": ["lamp_kaiju_open", "lamp_shot_kaiju_mouth_arrow", "group:kaiju_charge"], "order": "bottom_up", "t": 0.0, "step": 0.05, "hold": 0.32, "fadeOut": 0.24, "color": "red"},
            {"flashers": ["flasher_kaiju_top", "flasher_roof_left", "flasher_vinyl_top"], "order": "simultaneous", "t": 0.06, "hold": 0.20, "fadeOut": 0.26, "color": "red", "intensity": 0.98, "bloomRadius": 132.0},
            {"fx": "fx_jackpot_ring", "at": [264, 224], "t": 0.04, "seconds": 0.50, "color": "red", "scale": [0.4, 1.9]},
            {"shake": {"t": 0.06, "seconds": 0.16, "amp": 2.6, "freq": 2.0, "waveform": "single_recoil_kick"}},
            {"sound": "sfx_kaiju_lock", "t": 0.0},
            {"sound": "sfx_hole_out", "t": 0.62},
        ],
    ))

    shows.append(_show(
        "enter_hole_stage_vuk", "enter:hole_stage_vuk", 0.62, 4,
        tracks=[
            {"gi": [[0.0, 0.48], [0.10, 0.86, "purple"], [0.62, 0.48]], "easing": "easeOutCubic"},
            {"lamps": ["lamp_vinyl_boost"], "order": "simultaneous", "t": 0.0, "hold": 0.24, "fadeOut": 0.20, "color": "purple"},
            {"flashers": ["flasher_vuk_right", "flasher_vinyl_top"], "order": "simultaneous", "t": 0.04, "hold": 0.16, "fadeOut": 0.22, "color": "purple", "intensity": 0.94, "bloomRadius": 122.0},
            {"fx": "fx_spark_2", "at": [422, 304], "t": 0.0, "seconds": 0.28, "color": "purple", "scale": [0.6, 1.3]},
            {"sound": "sfx_stage_vuk", "t": 0.0},
            {"sound": "sfx_hole_out", "t": 0.30},
        ],
    ))

    shows.append(_show(
        "enter_hole_soundboard_scoop", "enter:hole_soundboard_scoop", 0.88, 4,
        tracks=[
            {"gi": [[0.0, 0.44], [0.14, 0.88, "purple"], [0.88, 0.48]], "easing": "easeOutCubic"},
            {"lamps": ["lamp_shot_soundboard_arrow", "lamp_shot_soundboard_pip_1", "lamp_shot_soundboard_pip_2"], "order": "bottom_up", "t": 0.0, "step": 0.05, "hold": 0.30, "fadeOut": 0.22, "color": "purple"},
            {"flashers": ["flasher_scoop_r", "flasher_eq_crown"], "order": "simultaneous", "t": 0.06, "hold": 0.18, "fadeOut": 0.24, "color": "purple", "intensity": 0.94, "bloomRadius": 124.0},
            {"fx": "fx_ripple", "at": [424, 628], "t": 0.04, "seconds": 0.44, "color": "purple", "scale": [0.4, 1.6]},
            {"sound": "sfx_soundboard_scoop", "t": 0.0},
            {"sound": "sfx_hole_out", "t": 0.72},
        ],
    ))

    # 2 Overhead X-Crossover Ramps & 2 Return Wireform Rails (Tier 4 — crisp LOCAL ramp accents, strictly below Band Recruits!)
    shows.append(_show(
        "rail_ramp_guitar_fretboard", "rail:ramp_guitar_fretboard", 1.15, 4,
        tracks=[
            {"gi": [[0.0, 0.40], [0.16, 0.62, "blue"], [0.80, 0.52, "blue"], [1.15, 0.40]], "easing": "easeOutCubic"},
            {"lamps": ["lamp_shot_guitar_ramp_arrow", "lamp_shot_guitar_ramp_pip_1", "lamp_shot_guitar_ramp_pip_2"], "order": "right_left", "t": 0.0, "step": 0.05, "hold": 0.34, "fadeOut": 0.22, "color": "blue"},
            {"flashers": ["flasher_vinyl_top", "flasher_roof_left"], "order": "right_left", "t": 0.04, "step": 0.16, "hold": 0.12, "fadeOut": 0.18, "color": "blue", "intensity": 0.80, "bloomRadius": 80.0},
            {"sprite": "char_blue_guitarist", "frame": "encore_cheer", "t": 0.0, "seconds": 1.10},
            {"fx": "fx_comet_trail", "at": [264, 126], "t": 0.12, "seconds": 0.44, "color": "blue", "scale": [0.8, 1.4]},
            {"sound": "sfx_ramp_guitar", "t": 0.0},
        ],
    ))

    shows.append(_show(
        "rail_truss_left_feed", "rail:rail_truss_left", 0.56, 4,
        tracks=[
            {"lamps": ["lamp_roll_left_inlane"], "order": "simultaneous", "t": 0.0, "hold": 0.26, "fadeOut": 0.20, "color": "blue"},
            {"flashers": ["flasher_amp_left"], "order": "simultaneous", "t": 0.04, "hold": 0.10, "fadeOut": 0.14, "color": "blue", "intensity": 0.78, "bloomRadius": 66.0},
            {"sound": "sfx_truss_rail_left", "t": 0.0},
        ],
    ))

    shows.append(_show(
        "rail_ramp_crowd_surf", "rail:ramp_crowd_surf", 1.15, 4,
        tracks=[
            {"gi": [[0.0, 0.40], [0.16, 0.62, "magenta"], [0.80, 0.52, "red"], [1.15, 0.40]], "easing": "easeOutCubic"},
            {"lamps": ["lamp_shot_crowd_ramp_arrow", "lamp_shot_crowd_ramp_pip_1", "lamp_shot_crowd_ramp_pip_2"], "order": "left_to_right", "t": 0.0, "step": 0.05, "hold": 0.34, "fadeOut": 0.22, "color": "magenta"},
            {"flashers": ["flasher_roof_left", "flasher_vinyl_top"], "order": "left_to_right", "t": 0.04, "step": 0.16, "hold": 0.12, "fadeOut": 0.18, "color": "magenta", "intensity": 0.80, "bloomRadius": 80.0},
            {"toy": "toy_vinyl_turntable", "rpm": [[0.0, 52.0], [1.15, 24.0]], "easing": "easeOutCubic"},
            {"fx": "fx_comet_trail", "at": [260, 162], "t": 0.12, "seconds": 0.44, "color": "magenta", "scale": [0.8, 1.4]},
            {"sound": "sfx_ramp_crowd_surf", "t": 0.0},
        ],
    ))

    shows.append(_show(
        "rail_truss_right_feed", "rail:rail_truss_right", 0.56, 4,
        tracks=[
            {"lamps": ["lamp_roll_right_inlane"], "order": "simultaneous", "t": 0.0, "hold": 0.26, "fadeOut": 0.20, "color": "blue"},
            {"flashers": ["flasher_vuk_right"], "order": "simultaneous", "t": 0.04, "hold": 0.10, "fadeOut": 0.14, "color": "purple", "intensity": 0.78, "bloomRadius": 66.0},
            {"sound": "sfx_truss_rail_right", "t": 0.0},
        ],
    ))

    # Targeted center-ball-safe flasher guard + eliminate any unmapped "amber" -> "gold" in visual tracks so
    # render_shows.py never falls back to cyan on warm gold/amber cues!
    seen_ids = set()
    for s in shows:
        assert s["id"] not in seen_ids, f"Duplicate show id: {s['id']}"
        seen_ids.add(s["id"])
        for tr in s["tracks"]:
            assert "popup" not in tr, f"Forbidden playfield popup in show {s['id']}"
            if "fx" in tr:
                tr.setdefault("additive", True)
                tr.setdefault("alpha", [1.0, 0.0])
            if "gi" in tr:
                for kf in tr["gi"]:
                    if len(kf) >= 3 and kf[2] == "amber":
                        kf[2] = "gold"
            if tr.get("color") == "amber":
                tr["color"] = "gold"
            if "palette" in tr and isinstance(tr["palette"], list):
                tr["palette"] = ["gold" if c == "amber" else c for c in tr["palette"]]
            if "flashers" in tr:
                fl_list = tr["flashers"] if isinstance(tr["flashers"], list) else []
                if "flasher_eq_crown" in fl_list:
                    if "bloomRadius" in tr:
                        tr["bloomRadius"] = round(min(float(tr["bloomRadius"]), 72.0), 1)
                    if "intensity" in tr:
                        tr["intensity"] = round(min(float(tr["intensity"]), 0.86), 2)
            if "hud" in tr:
                if tr["hud"].get("tubePulseColor") == "amber":
                    tr["hud"]["tubePulseColor"] = "gold"
                for k in ("title", "subtitle", "stripTitle", "stripSubtitle", "stripBadge", "ballText"):
                    val = str(tr["hud"].get(k, ""))
                    assert all(32 <= ord(c) <= 126 for c in val), f"Non-ASCII HUD text in {s['id']}.{k}: {val!r}"
    return shows, messages
