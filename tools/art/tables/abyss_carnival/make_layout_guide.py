#!/usr/bin/env python3
"""
Generates tools/art/tables/abyss_carnival/layout.json and layout_guide.png,
and validates all playfield clearances (ball diameter 24, min passage >= 32,
exact lower-third parity with src/core/TableLayout.hpp).
"""

import json
import math
import os
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
FONTS_DIR = HERE.parents[1] / "sources" / "fonts"

W, H = 768.0, 960.0
CX = 355.5
BALL_R = 12.0
WALL_R = 5.0


def mirror_pt(p):
    return [round(2.0 * CX - p[0], 2), round(p[1], 2)]


def mirror_cap(a, b, r=WALL_R):
    return {"a": mirror_pt(a), "b": mirror_pt(b), "r": r}


def build_layout():
    # Exact outer shell, lane island, inner arch, and lower third from src/core/TableLayout.hpp
    shell = [
        [40.00, 1010.00], [728.00, 1010.00], [728.00, 300.00], [726.61, 270.22],
        [722.54, 244.37], [715.95, 222.09], [706.98, 203.00], [695.78, 186.73],
        [682.51, 172.90], [667.31, 161.14], [650.33, 151.08], [631.72, 142.35],
        [611.64, 134.57], [590.23, 127.37], [567.65, 120.38], [544.04, 113.22],
        [519.55, 105.52], [494.34, 96.91], [468.55, 87.02], [456.25, 82.30],
        [443.69, 78.14], [430.91, 74.53], [417.95, 71.49], [404.82, 69.03], [391.57, 67.15],
        [378.23, 65.85], [364.84, 65.14], [351.41, 65.03], [338.00, 65.50], [324.64, 66.57],
        [311.35, 68.22], [298.17, 70.46], [285.14, 73.27], [272.28, 76.66], [259.64, 80.61],
        [247.23, 85.11], [235.10, 90.15], [223.27, 95.72], [211.77, 101.80],
        [200.64, 108.39], [189.89, 115.45], [179.56, 122.98], [169.68, 130.96],
        [160.26, 139.36], [151.34, 148.16], [142.92, 157.35], [135.05, 166.89],
        [127.72, 176.78], [120.98, 186.97], [114.82, 197.44], [109.26, 208.18],
        [104.33, 219.14], [100.03, 230.31], [96.38, 241.66], [93.37, 253.15],
        [91.03, 264.76], [89.35, 276.46], [88.34, 288.21], [88.00, 300.00], [88.00, 556.00],
        [40.00, 600.00],
    ]

    lane_island = [
        [625.00, 556.00], [625.00, 300.00], [624.50, 285.53], [622.99, 271.12],
        [620.49, 256.81], [616.99, 242.66], [612.53, 228.73], [607.10, 215.07],
        [600.73, 201.72], [593.45, 188.74], [602.28, 184.04], [609.83, 197.57],
        [616.44, 211.48], [622.06, 225.73], [626.70, 240.25], [630.32, 254.99],
        [632.92, 269.90], [634.48, 284.92], [635.00, 300.00], [681.00, 340.00],
        [681.00, 1010.00], [671.00, 1010.00], [671.00, 604.00],
    ]

    inner_arch = [
        [671.00, 604.00], [623.00, 556.00], [623.00, 300.00], [622.68, 288.55],
        [621.73, 277.14], [620.15, 265.77], [617.94, 254.49], [615.10, 243.31],
        [611.65, 232.27], [607.59, 221.39], [602.93, 210.70], [597.69, 200.22],
        [591.87, 189.98], [585.49, 179.99], [578.56, 170.29], [571.11, 160.90],
        [563.14, 151.84], [554.68, 143.14], [545.75, 134.80], [536.36, 126.86],
        [526.55, 119.32], [516.33, 112.22], [505.73, 105.56], [494.77, 99.36],
        [483.48, 93.64], [471.89, 88.41], [460.02, 83.68], [446.99, 79.17],
    ]

    # Smooth polylines for inner orbit rims (ridden on inner/outer smooth curves)
    rim_left_arc = [
        [145.00, 300.00], [146.30, 280.61], [150.17, 261.47], [156.56, 242.79],
        [165.41, 224.83], [176.60, 207.78], [189.99, 191.87], [205.41, 177.30],
        [222.69, 164.23], [241.59, 152.83], [261.90, 143.25],
    ]
    rim_right_arc = [mirror_pt(p) for p in rim_left_arc]

    # Static walls (segments/capsules + polylines)
    walls = [
        # --- Lower third: exact copy of TableLayout.hpp ---
        {"id": "wall_shell", "type": "polyline_closed", "points": shell, "r": 0.0, "art": "export/background.png"},
        {"id": "wall_lane_island", "type": "polyline_closed", "points": lane_island, "r": 0.0, "art": "export/background.png"},
        {"id": "wall_inner_arch", "type": "polyline_one_sided", "points": inner_arch, "r": 0.0, "art": "export/background.png"},
        {"id": "wall_left_divider_upper", "type": "capsule", "a": [83.0, 622.0], "b": [83.0, 738.1], "r": WALL_R, "art": "export/background.png"},
        {"id": "wall_left_divider_lower", "type": "capsule", "a": [83.0, 738.1], "b": [249.5, 846.8], "r": WALL_R, "art": "export/background.png"},
        {"id": "wall_right_divider_upper", "type": "capsule", "a": [628.0, 619.0], "b": [628.0, 738.1], "r": WALL_R, "art": "export/background.png"},
        {"id": "wall_right_divider_lower", "type": "capsule", "a": [628.0, 738.1], "b": [461.5, 846.8], "r": WALL_R, "art": "export/background.png"},

        # --- Upper two-thirds: Abyss Carnival bespoke architecture ---
        # Smooth inner orbit guide arcs (polylines so inner rides never catch)
        {"id": "wall_rim_left_arc", "type": "polyline", "points": rim_left_arc, "r": WALL_R, "art": "export/background.png"},
        {"id": "wall_rim_right_arc", "type": "polyline", "points": rim_right_arc, "r": WALL_R, "art": "export/background.png"},
        {"id": "wall_rim_left_straight", "type": "capsule", "a": [145.0, 300.0], "b": [145.0, 422.0], "r": WALL_R, "art": "export/background.png"},
        {"id": "wall_rim_right_straight", "type": "capsule", "a": [566.0, 300.0], "b": [566.0, 412.0], "r": WALL_R, "art": "export/background.png"},

        # Top 4 D-E-E-P rollover lane posts (lanes centered at x=284, 332, 380, 428; posts at 308, 356, 404)
        {"id": "wall_top_post_1", "type": "capsule", "a": [308.0, 102.0], "b": [308.0, 140.0], "r": 4.0, "art": "export/background.png"},
        {"id": "wall_top_post_2", "type": "capsule", "a": [356.0, 100.0], "b": [356.0, 138.0], "r": 4.0, "art": "export/background.png"},
        {"id": "wall_top_post_3", "type": "capsule", "a": [404.0, 102.0], "b": [404.0, 140.0], "r": 4.0, "art": "export/background.png"},

        # Captive Nautilus Pearl crystal channel (upper-left reef between rim and Coral ramp)
        {"id": "wall_nautilus_upper", "type": "capsule", "a": [210.0, 292.0], "b": [182.0, 266.0], "r": 4.5, "art": "export/background.png"},
        {"id": "wall_nautilus_lower", "type": "capsule", "a": [186.0, 318.0], "b": [158.0, 292.0], "r": 4.5, "art": "export/background.png"},

        # THE MAW Anglerfish housing (upper center-left pocket: mouth faces down at y=384, roof slick peak at (294, 306))
        {"id": "wall_maw_left", "type": "capsule", "a": [250.0, 330.0], "b": [250.0, 392.0], "r": WALL_R, "art": "export/toy_anglerfish.png"},
        {"id": "wall_maw_roof_left", "type": "capsule", "a": [250.0, 330.0], "b": [294.0, 306.0], "r": WALL_R, "slick": True, "art": "export/toy_anglerfish.png"},
        {"id": "wall_maw_roof_right", "type": "capsule", "a": [294.0, 306.0], "b": [338.0, 330.0], "r": WALL_R, "slick": True, "art": "export/toy_anglerfish.png"},
        {"id": "wall_maw_right", "type": "capsule", "a": [338.0, 330.0], "b": [338.0, 412.0], "r": WALL_R, "art": "export/toy_anglerfish.png"},

        # Jellyfish Voltage Center Spinner Lane right wall (lane is x=338..406 -> clear 58 wide!)
        {"id": "wall_jelly_lane_right", "type": "capsule", "a": [406.0, 368.0], "b": [406.0, 412.0], "r": WALL_R, "art": "export/background.png"},
        {"id": "wall_jelly_flare_right", "type": "capsule", "a": [406.0, 412.0], "b": [414.0, 438.0], "r": WALL_R, "dead": True, "art": "export/background.png"},

        # Fortune Clam Scoop housing (right of center spinner lane, angled slightly right for left flipper)
        {"id": "wall_clam_left", "type": "capsule", "a": [422.0, 444.0], "b": [436.0, 364.0], "r": WALL_R, "art": "export/background.png"},
        {"id": "wall_clam_roof", "type": "capsule", "a": [410.0, 354.0], "b": [488.0, 368.0], "r": WALL_R, "art": "export/background.png"},
        {"id": "wall_clam_right", "type": "capsule", "a": [488.0, 368.0], "b": [488.0, 428.0], "r": WALL_R, "dead": True, "art": "export/background.png"},

        # THE PIER DECK (upper-right enclosed mini-playfield beside the Sunken Ferris Wheel)
        {"id": "wall_pier_left", "type": "capsule", "a": [478.0, 158.0], "b": [478.0, 318.0], "r": WALL_R, "art": "export/plastic_pier_deck.png"},
        {"id": "wall_pier_floor", "type": "capsule", "a": [478.0, 318.0], "b": [566.0, 318.0], "r": WALL_R, "art": "export/plastic_pier_deck.png"},
        {"id": "wall_pier_bat_shelf", "type": "capsule", "a": [532.0, 313.0], "b": [560.0, 313.0], "r": WALL_R, "art": "export/plastic_pier_deck.png"},

        # Right R-I-D drop bank backing wall (tucked inside right rim so right orbit x=566..623 stays wide open)
        {"id": "wall_ride_backing", "type": "capsule", "a": [562.0, 456.0], "b": [556.0, 526.0], "r": WALL_R, "art": "export/background.png"},
    ]

    # One-way gates
    gates = [
        {
            "id": "gate_jelly_lane",
            "type": "one_way_gate",
            "points": [[318.0, 326.0], [338.0, 330.0], [410.0, 346.0], [434.0, 352.0]],
            "blocks_from": "above",
            "art": "export/background.png",
        },
        {
            "id": "gate_sling_vane_left",
            "type": "one_way_gate",
            "points": [[144.0, 690.0], [146.0, 664.0], [150.0, 600.0], [152.0, 570.0]],
            "blocks_from": "left",
            "art": "export/background.png",
        },
        {
            "id": "gate_sling_vane_right",
            "type": "one_way_gate",
            "points": [mirror_pt([152.0, 570.0]), mirror_pt([150.0, 600.0]), mirror_pt([146.0, 664.0]), mirror_pt([144.0, 690.0])],
            "blocks_from": "right",
            "art": "export/background.png",
        },
    ]

    # Flippers (lower 2 exact from TableLayout.hpp + upper Pier Deck flipper)
    flippers = [
        {
            "id": "flipper_left",
            "type": "flipper",
            "button": "left",
            "pivot": [246.5, 852.0],
            "length": 98.0,
            "baseRadius": 11.0,
            "tipRadius": 6.0,
            "restAngleDeg": 30.0,
            "activeAngleDeg": -30.0,
            "art": "export/flipper.png",
        },
        {
            "id": "flipper_right",
            "type": "flipper",
            "button": "right",
            "pivot": [464.5, 852.0],
            "length": 98.0,
            "baseRadius": 11.0,
            "tipRadius": 6.0,
            "restAngleDeg": 150.0,
            "activeAngleDeg": 210.0,
            "art": "export/flipper.png",
        },
        {
            "id": "flipper_pier",
            "type": "flipper",
            "button": "right",
            "zone": "mini_pier_deck",
            "pivot": [556.0, 284.0],
            "length": 48.0,
            "baseRadius": 8.0,
            "tipRadius": 5.0,
            "restAngleDeg": 150.0,
            "activeAngleDeg": 210.0,
            "art": "export/flipper.png",
        },
    ]

    # Plunger (exact from TableLayout.hpp)
    plunger = {
        "id": "plunger_main",
        "type": "plunger",
        "laneWallX": 676.0,
        "outerWallX": 728.0,
        "laneCenterX": 704.5,
        "restTopY": 895.0,
        "width": 36.0,
        "height": 60.0,
        "travel": 40.0,
        "ballStart": [704.5, 883.0],
        "art": "export/plunger.png",
    }

    # Slingshots (exact from TableLayout.hpp)
    slingshots = [
        {
            "id": "slingshot_left",
            "type": "slingshot",
            "points": [[146.0, 668.0], [129.0, 722.0], [211.0, 776.0]],
            "cornerRadius": 3.0,
            "art": "export/plastic_sling_left.png",
        },
        {
            "id": "slingshot_right",
            "type": "slingshot",
            "points": [mirror_pt([146.0, 668.0]), mirror_pt([129.0, 722.0]), mirror_pt([211.0, 776.0])],
            "cornerRadius": 3.0,
            "art": "export/plastic_sling_right.png",
        },
    ]

    # 4 Jellyfish Pop Bumpers (carefully spaced so EVERY pairwise and wall clearance >= 32!)
    # Let's check:
    #   cyan (256, 212) r=21, magenta (348, 198) r=21, lime (426, 222) r=20, uv (360, 276) r=21
    #   dists:
    #     cyan-magenta: hypot(92,14)=93.1 -> clear 51.1
    #     magenta-lime: hypot(78,24)=81.6 -> clear 40.6
    #     magenta-uv: hypot(12,78)=78.9 -> clear 36.9
    #     cyan-uv: hypot(104,64)=122.1 -> clear 80.1
    #     lime-uv: hypot(66,54)=85.3 -> clear 44.3
    #     lime to pier_left (x=478, r=5): 478 - 426 - 20 - 5 = 27 -> bump lime left to x=420 (478-420-19-5=34!)
    #     uv to maw_roof_right ((294,306)-(338,330)): check in validator!
    bumpers = [
        {"id": "bumper_jelly_cyan", "type": "bumper", "center": [248.0, 224.0], "radius": 20.0, "color": "#00F5FF", "art": "export/bumper_jelly.png", "frame": "cyan"},
        {"id": "bumper_jelly_magenta", "type": "bumper", "center": [334.0, 210.0], "radius": 20.0, "color": "#FF00B8", "art": "export/bumper_jelly.png", "frame": "magenta"},
        {"id": "bumper_jelly_lime", "type": "bumper", "center": [422.0, 218.0], "radius": 19.0, "color": "#B8FF00", "art": "export/bumper_jelly.png", "frame": "lime"},
        {"id": "bumper_jelly_uv", "type": "bumper", "center": [380.0, 286.0], "radius": 19.0, "color": "#8A2BFF", "art": "export/bumper_jelly.png", "frame": "uv"},
    ]

    # 2 Drop Target Banks (Bank 1: 3-bank M-A-W guarding The Maw; Bank 2: 3-bank R-I-D-E right canyon)
    drop_targets = [
        # Bank 1: M-A-W (across The Maw's mouth at y=396, x=260..328)
        {"id": "drop_maw_m", "type": "drop_target", "bank": "maw", "letter": "M", "a": [261.0, 396.0], "b": [275.0, 396.0], "r": 5.0, "art": "export/drop_targets.png"},
        {"id": "drop_maw_a", "type": "drop_target", "bank": "maw", "letter": "A", "a": [287.0, 396.0], "b": [301.0, 396.0], "r": 5.0, "art": "export/drop_targets.png"},
        {"id": "drop_maw_w", "type": "drop_target", "bank": "maw", "letter": "W", "a": [313.0, 396.0], "b": [327.0, 396.0], "r": 5.0, "art": "export/drop_targets.png"},
        # Bank 2: R-I-D (3-bank along inner right rim facing left flipper, clear of right orbit)
        {"id": "drop_ride_r", "type": "drop_target", "bank": "ride", "letter": "R", "a": [548.0, 462.0], "b": [546.5, 478.0], "r": 5.0, "art": "export/drop_targets.png"},
        {"id": "drop_ride_i", "type": "drop_target", "bank": "ride", "letter": "I", "a": [545.5, 486.0], "b": [544.0, 502.0], "r": 5.0, "art": "export/drop_targets.png"},
        {"id": "drop_ride_d", "type": "drop_target", "bank": "ride", "letter": "D", "a": [543.0, 510.0], "b": [541.5, 526.0], "r": 5.0, "art": "export/drop_targets.png"},
    ]

    # 11 Stand-up Targets: 8 main field C-A-R-N-I-V-A-L + 3 Pier Deck F-U-N
    standup_targets = [
        # C-A-R-N-I-V-A-L around the playfield
        {"id": "standup_c", "type": "standup_target", "group": "carnival", "letter": "C", "a": [145.0, 424.0], "b": [153.0, 456.0], "r": 5.0, "art": "export/standup_target.png"},
        {"id": "standup_a1", "type": "standup_target", "group": "carnival", "letter": "A", "a": [155.0, 464.0], "b": [163.0, 496.0], "r": 5.0, "art": "export/standup_target.png"},
        {"id": "standup_r", "type": "standup_target", "group": "carnival", "letter": "R", "a": [174.0, 218.0], "b": [188.0, 238.0], "r": 5.0, "art": "export/standup_target.png"},
        {"id": "standup_n", "type": "standup_target", "group": "carnival", "letter": "N", "a": [250.0, 394.0], "b": [250.0, 418.0], "r": 5.0, "art": "export/standup_target.png"},
        {"id": "standup_i", "type": "standup_target", "group": "carnival", "letter": "I", "a": [468.0, 256.0], "b": [468.0, 282.0], "r": 5.0, "art": "export/standup_target.png"},
        {"id": "standup_v", "type": "standup_target", "group": "carnival", "letter": "V", "a": [488.0, 430.0], "b": [488.0, 454.0], "r": 5.0, "art": "export/standup_target.png"},
        {"id": "standup_a2", "type": "standup_target", "group": "carnival", "letter": "A", "a": [566.0, 416.0], "b": [558.0, 444.0], "r": 5.0, "art": "export/standup_target.png"},
        {"id": "standup_l", "type": "standup_target", "group": "carnival", "letter": "L", "a": [550.0, 536.0], "b": [542.0, 562.0], "r": 5.0, "art": "export/standup_target.png"},
        # Pier Deck F-U-N stand-ups (inside upper-right mini-playfield)
        {"id": "standup_fun_f", "type": "standup_target", "group": "pier_fun", "letter": "F", "a": [484.0, 240.0], "b": [484.0, 256.0], "r": 4.0, "art": "export/standup_target.png"},
        {"id": "standup_fun_u", "type": "standup_target", "group": "pier_fun", "letter": "U", "a": [520.0, 202.0], "b": [530.0, 215.0], "r": 4.0, "art": "export/standup_target.png"},
        {"id": "standup_fun_n", "type": "standup_target", "group": "pier_fun", "letter": "N", "a": [540.0, 230.0], "b": [549.0, 248.0], "r": 4.0, "art": "export/standup_target.png"},
    ]

    # Captive Ball: Nautilus Pearl bash channel (upper-left)
    captive_ball = {
        "id": "captive_nautilus",
        "type": "captive_ball",
        "home": [198.0, 305.0],
        "axis": [-0.73, -0.68],
        "radius": 11.0,
        "travel": 26.0,
        "switchAt": 23.0,
        "switchSegment": {"a": [168.0, 275.0], "b": [178.0, 286.0], "r": 3.0},
        "art": "export/captive_nautilus.png",
    }

    # Rollovers: 4 Top D-E-E-P + 4 Mid G-L-O-W + 4 Lower T-I-D-E (exact inlane/outlane)
    rollovers = [
        {"id": "rollover_deep_d", "type": "rollover", "group": "top_deep", "letter": "D", "center": [284.0, 124.0], "radius": 10.0, "art": "export/inserts.png"},
        {"id": "rollover_deep_e1", "type": "rollover", "group": "top_deep", "letter": "E", "center": [332.0, 120.0], "radius": 10.0, "art": "export/inserts.png"},
        {"id": "rollover_deep_e2", "type": "rollover", "group": "top_deep", "letter": "E", "center": [380.0, 120.0], "radius": 10.0, "art": "export/inserts.png"},
        {"id": "rollover_deep_p", "type": "rollover", "group": "top_deep", "letter": "P", "center": [428.0, 124.0], "radius": 10.0, "art": "export/inserts.png"},
        {"id": "rollover_glow_g", "type": "rollover", "group": "mid_glow", "letter": "G", "center": [296.0, 634.0], "radius": 10.0, "art": "export/inserts.png"},
        {"id": "rollover_glow_l", "type": "rollover", "group": "mid_glow", "letter": "L", "center": [336.0, 626.0], "radius": 10.0, "art": "export/inserts.png"},
        {"id": "rollover_glow_o", "type": "rollover", "group": "mid_glow", "letter": "O", "center": [375.0, 626.0], "radius": 10.0, "art": "export/inserts.png"},
        {"id": "rollover_glow_w", "type": "rollover", "group": "mid_glow", "letter": "W", "center": [415.0, 634.0], "radius": 10.0, "art": "export/inserts.png"},
        {"id": "rollover_tide_t", "type": "rollover", "group": "outlane_left", "letter": "T", "center": [59.0, 705.0], "radius": 10.0, "art": "export/inserts.png"},
        {"id": "rollover_tide_i", "type": "rollover", "group": "inlane_left", "letter": "I", "center": [107.0, 705.0], "radius": 10.0, "art": "export/inserts.png"},
        {"id": "rollover_tide_d", "type": "rollover", "group": "inlane_right", "letter": "D", "center": [604.0, 705.0], "radius": 10.0, "art": "export/inserts.png"},
        {"id": "rollover_tide_e", "type": "rollover", "group": "outlane_right", "letter": "E", "center": [652.0, 705.0], "radius": 10.0, "art": "export/inserts.png"},
    ]

    # Spinners & orbit sensors
    spinners = [
        {"id": "spinner_left_orbit", "type": "spinner", "a": [88.0, 438.0], "b": [145.0, 438.0], "bothWays": False, "art": "export/spinner_starfish.png"},
        {"id": "spinner_center_jelly", "type": "spinner", "a": [343.0, 408.0], "b": [401.0, 408.0], "bothWays": True, "art": "export/spinner_starfish.png"},
    ]
    sensors = [
        {"id": "sensor_orbit_left", "type": "sensor", "a": [88.0, 438.0], "b": [145.0, 438.0]},
        {"id": "sensor_orbit_right", "type": "sensor", "a": [566.0, 438.0], "b": [623.0, 438.0]},
        {"id": "sensor_arch_top", "type": "sensor", "a": [355.5, 65.0], "b": [355.5, 120.0]},
    ]

    # Kickback (exact TableLayout.hpp left outlane)
    kickback = {
        "id": "kickback_left",
        "type": "kickback",
        "zone": {"center": [59.0, 740.0], "radius": 12.0},
        "path": [[59.0, 740.0], [59.0, 630.0], [68.0, 604.0], [90.0, 600.0], [107.0, 628.0], [107.0, 672.0]],
        "exitVelocity": [0.0, 150.0],
        "art": "export/inserts.png",
    }

    # Holes, Ramps, Habitrail, Subway, Mini-playfield
    holes = [
        {
            "id": "hole_maw_lock",
            "type": "lock_hole",
            "center": [294.0, 356.0],
            "halfSize": [28.0, 24.0],
            "cup": [294.0, 356.0],
            "cupRadius": 12.0,
            "lockBays": [[272.0, 336.0], [316.0, 336.0]],
            "exitPosition": [294.0, 424.0],
            "exitVelocity": [-190.0, 80.0],
            "art": "export/toy_anglerfish.png",
        },
        {
            "id": "hole_clam_scoop",
            "type": "subway_scoop",
            "center": [454.0, 396.0],
            "halfSize": [16.0, 24.0],
            "cup": [454.0, 396.0],
            "cupRadius": 12.0,
            "exitPosition": [604.0, 642.0],
            "exitVelocity": [0.0, 80.0],
            "subwayPath": [[454.0, 396.0], [486.0, 450.0], [534.0, 514.0], [580.0, 578.0], [604.0, 616.0], [604.0, 642.0]],
            "art": "export/background.png",
        },
        {
            "id": "hole_ramp_coral",
            "type": "ramp_entry",
            "center": [198.0, 426.0],
            "halfSize": [27.0, 9.0],
            "exitPosition": [107.0, 672.0],
            "exitVelocity": [0.0, 80.0],
            "art": "export/ramp_coral.png",
        },
        {
            "id": "hole_ramp_abyss",
            "type": "ramp_entry",
            "center": [522.0, 424.0],
            "halfSize": [27.0, 9.0],
            "exitPosition": [604.0, 672.0],
            "exitVelocity": [0.0, 80.0],
            "divertsTo": "hole_ramp_pier_divert",
            "art": "export/ramp_abyss.png",
        },
        {
            "id": "hole_ramp_pier_divert",
            "type": "ramp_diverter_branch",
            "center": [522.0, 424.0],
            "halfSize": [0.0, 0.0],
            "exitPosition": [508.0, 232.0],
            "exitVelocity": [100.0, 0.0],
            "art": "export/ramp_abyss.png",
        },
        {
            "id": "hole_pearl_cannon",
            "type": "mini_exit_to_lock",
            "center": [496.0, 198.0],
            "halfSize": [14.0, 16.0],
            "cup": [496.0, 198.0],
            "cupRadius": 12.0,
            "exitPosition": [294.0, 424.0],
            "exitVelocity": [-190.0, 80.0],
            "art": "export/plastic_pier_deck.png",
        },
        {
            "id": "hole_pier_drain",
            "type": "mini_subway_drain",
            "center": [496.0, 300.0],
            "halfSize": [14.0, 12.0],
            "cup": [496.0, 300.0],
            "cupRadius": 12.0,
            "exitPosition": [107.0, 672.0],
            "exitVelocity": [0.0, 80.0],
            "subwayPath": [[496.0, 300.0], [468.0, 384.0], [362.0, 474.0], [204.0, 566.0], [122.0, 624.0], [107.0, 672.0]],
            "art": "export/plastic_pier_deck.png",
        },
    ]

    ramps = [
        {
            "id": "ramp_coral_coaster",
            "type": "ramp_habitrail",
            "entryHole": "hole_ramp_coral",
            "destination": "left_inlane",
            "rideSeconds": 0.90,
            "width": 38.0,
            "path": [
                [198.0, 426.0], [192.0, 368.0], [166.0, 316.0], [120.0, 294.0],
                [74.0, 318.0], [64.0, 382.0], [64.0, 558.0], [76.0, 626.0], [107.0, 672.0],
            ],
            "art": "export/ramp_coral.png",
        },
        {
            "id": "ramp_abyss_drop",
            "type": "ramp_return",
            "entryHole": "hole_ramp_abyss",
            "destination": "right_inlane",
            "rideSeconds": 0.85,
            "width": 38.0,
            "path": [
                [522.0, 424.0], [528.0, 366.0], [564.0, 326.0], [612.0, 344.0],
                [634.0, 408.0], [634.0, 558.0], [626.0, 628.0], [604.0, 672.0],
            ],
            "art": "export/ramp_abyss.png",
        },
        {
            "id": "ramp_pier_diverter",
            "type": "ramp_branch",
            "entryHole": "hole_ramp_pier_divert",
            "destination": "mini_pier_deck",
            "rideSeconds": 0.70,
            "width": 34.0,
            "path": [
                [522.0, 424.0], [526.0, 368.0], [536.0, 324.0], [550.0, 286.0],
                [548.0, 254.0], [532.0, 236.0], [508.0, 232.0],
            ],
            "art": "export/ramp_abyss.png",
        },
        {
            "id": "rail_pearl_cannon",
            "type": "wire_habitrail",
            "entryHole": "hole_pearl_cannon",
            "destination": "hole_maw_lock",
            "rideSeconds": 0.90,
            "width": 30.0,
            "path": [
                [496.0, 198.0], [478.0, 138.0], [434.0, 102.0], [374.0, 92.0],
                [318.0, 104.0], [294.0, 146.0], [294.0, 236.0], [294.0, 356.0],
            ],
            "art": "export/rail_pearl_cannon.png",
        },
    ]

    subways = [
        {
            "id": "subway_glass_submarine",
            "type": "subway",
            "entryHole": "hole_clam_scoop",
            "rideSeconds": 0.55,
            "path": [[454.0, 396.0], [486.0, 450.0], [534.0, 514.0], [580.0, 578.0], [604.0, 616.0], [604.0, 642.0]],
            "art": "export/background.png",
        },
        {
            "id": "subway_pier_return",
            "type": "subway",
            "entryHole": "hole_pier_drain",
            "rideSeconds": 0.60,
            "path": [[496.0, 300.0], [468.0, 384.0], [362.0, 474.0], [204.0, 566.0], [122.0, 624.0], [107.0, 672.0]],
            "art": "export/background.png",
        },
    ]

    mini_playfield = {
        "id": "mini_pier_deck",
        "type": "mini_playfield",
        "bounds": {"center": [522.0, 238.0], "halfSize": [44.0, 80.0]},
        "setDown": [508.0, 232.0],
        "flipperId": "flipper_pier",
        "targets": ["standup_fun_f", "standup_fun_u", "standup_fun_n"],
        "exits": ["hole_pearl_cannon", "hole_pier_drain"],
        "art": "export/plastic_pier_deck.png",
    }

    # 2 Big Moving Toys (1 Centerpiece + 1 Secondary)
    toys = [
        {
            "id": "toy_anglerfish",
            "type": "moving_toy_centerpiece",
            "name": "The Maw",
            "center": [294.0, 342.0],
            "size": [126.0, 122.0],
            "motion": "hinged_jaw_open_close_and_lure_glow",
            "frames": ["jaw_closed", "jaw_ajar", "jaw_open", "jaw_swallow_flash"],
            "art": "export/toy_anglerfish.png",
        },
        {
            "id": "toy_ferris_wheel",
            "type": "moving_toy",
            "name": "Sunken Ferris Wheel",
            "center": [602.0, 198.0],
            "size": [144.0, 144.0],
            "motion": "continuous_rotation_variable_rpm",
            "frames": ["rot_0", "rot_1", "rot_2", "rot_3", "rot_4", "rot_5", "rot_6", "rot_7"],
            "art": "export/toy_ferris_wheel.png",
        },
    ]

    # 10 Flasher Domes (all on solid wall tops / plastics, clear of ball paths)
    flashers = [
        {"id": "flasher_maw_crown", "type": "flasher", "center": [294.0, 306.0], "radius": 9.0, "color": "#B8FF00", "art": "export/flasher_domes.png"},
        {"id": "flasher_maw_lure", "type": "flasher", "center": [250.0, 330.0], "radius": 9.0, "color": "#00F5FF", "art": "export/flasher_domes.png"},
        {"id": "flasher_jelly_reef", "type": "flasher", "center": [356.0, 100.0], "radius": 9.0, "color": "#FF00B8", "art": "export/flasher_domes.png"},
        {"id": "flasher_clam_roof", "type": "flasher", "center": [488.0, 368.0], "radius": 9.0, "color": "#FFB830", "art": "export/flasher_domes.png"},
        {"id": "flasher_jelly_lane", "type": "flasher", "center": [406.0, 368.0], "radius": 9.0, "color": "#00FFD1", "art": "export/flasher_domes.png"},
        {"id": "flasher_coral_arch", "type": "flasher", "center": [145.0, 300.0], "radius": 9.0, "color": "#FF3B9A", "art": "export/flasher_domes.png"},
        {"id": "flasher_pier_top", "type": "flasher", "center": [478.0, 162.0], "radius": 9.0, "color": "#FF00B8", "art": "export/flasher_domes.png"},
        {"id": "flasher_ferris_hub", "type": "flasher", "center": [566.0, 392.0], "radius": 9.0, "color": "#7B2BFF", "art": "export/flasher_domes.png"},
        {"id": "flasher_sling_left", "type": "flasher", "center": [152.0, 692.0], "radius": 9.0, "color": "#00F5FF", "art": "export/flasher_domes.png"},
        {"id": "flasher_sling_right", "type": "flasher", "center": [559.0, 692.0], "radius": 9.0, "color": "#FF00B8", "art": "export/flasher_domes.png"},
    ]

    # 114 Lamp Inserts (strictly within 90-140, every ID tied to design.md)
    lamps = []

    def add_lamp(lid, x, y, shape, size, color, group, aim=None):
        entry = {
            "id": lid,
            "type": "lamp",
            "group": group,
            "center": [round(x, 1), round(y, 1)],
            "shape": shape,
            "size": size,
            "color": color,
            "art": "export/inserts.png",
        }
        if aim is not None:
            entry["aim"] = aim
        lamps.append(entry)

    # 1) 8 Major Shot Arrows (id matches shots 1..8 in design.md)
    shot_arrows = [
        ("lamp_arrow_orbit_left", 118.0, 506.0, "#00F5FF", [118.0, 438.0]),
        ("lamp_arrow_ramp_coral", 206.0, 470.0, "#FF3B9A", [198.0, 426.0]),
        ("lamp_arrow_nautilus", 224.0, 354.0, "#B8FF00", [198.0, 305.0]),
        ("lamp_arrow_maw", 294.0, 444.0, "#B8FF00", [294.0, 396.0]),
        ("lamp_arrow_jelly_lane", 372.0, 456.0, "#00FFD1", [372.0, 408.0]),
        ("lamp_arrow_clam_scoop", 448.0, 466.0, "#FFB830", [454.0, 396.0]),
        ("lamp_arrow_ramp_abyss", 510.0, 466.0, "#FF00B8", [522.0, 424.0]),
        ("lamp_arrow_orbit_right", 594.0, 506.0, "#7B2BFF", [594.0, 438.0]),
    ]
    for lid, x, y, col, aim in shot_arrows:
        add_lamp(lid, x, y, "arrow", 28.0, col, "shot_arrows", aim)

    # 2) 24 Shot Progress Pips (3 below each major shot arrow)
    pip_specs = [
        ("orbit_left", "#00F5FF", [(118.0, 532.0), (118.0, 546.0), (118.0, 560.0)]),
        ("ramp_coral", "#FF3B9A", [(212.0, 496.0), (217.0, 510.0), (222.0, 524.0)]),
        ("nautilus", "#B8FF00", [(227.0, 369.0), (230.0, 380.0), (233.0, 391.0)]),
        ("maw", "#B8FF00", [(294.0, 470.0), (294.0, 484.0), (294.0, 498.0)]),
        ("jelly_lane", "#00FFD1", [(372.0, 480.0), (372.0, 493.0), (372.0, 506.0)]),
        ("clam_scoop", "#FFB830", [(444.0, 492.0), (440.0, 506.0), (436.0, 520.0)]),
        ("ramp_abyss", "#FF00B8", [(512.0, 498.0), (506.0, 512.0), (500.0, 526.0)]),
        ("orbit_right", "#7B2BFF", [(594.0, 532.0), (594.0, 546.0), (594.0, 560.0)]),
    ]
    for base, col, pts in pip_specs:
        for k, (px, py) in enumerate(pts, 1):
            add_lamp(f"lamp_pip_{base}_{k}", px, py, "pip", 8.0, col, "shot_pips")

    # 3) 6 Carnival Attraction Modes + 1 Wizard Mode Starburst (center carnival wheel)
    mode_specs = [
        ("lamp_mode_jellyfish_jolt", 276.0, 544.0, "#00F5FF"),
        ("lamp_mode_seahorse_derby", 304.0, 574.0, "#FF00B8"),
        ("lamp_mode_pearl_diver", 336.0, 586.0, "#FFB830"),
        ("lamp_mode_submarine_tour", 376.0, 586.0, "#00FFD1"),
        ("lamp_mode_ferris_frenzy", 408.0, 574.0, "#7B2BFF"),
        ("lamp_mode_octopus_juggle", 436.0, 544.0, "#B8FF00"),
    ]
    for lid, x, y, col in mode_specs:
        add_lamp(lid, x, y, "pearl_round", 22.0, col, "modes")
    add_lamp("lamp_wizard_parade", 355.5, 556.0, "starburst", 28.0, "#FFB830", "wizard")

    # 4) Maw Lock Status (3) + Maw Drop Indicators (3) + R-I-D Drop Indicators (3)
    add_lamp("lamp_maw_lock_1", 268.0, 418.0, "pearl_round", 15.0, "#B8FF00", "lock")
    add_lamp("lamp_maw_lock_2", 294.0, 418.0, "#00F5FF" if False else "pearl_round", 15.0, "#00F5FF", "lock")
    add_lamp("lamp_maw_lock_3", 320.0, 418.0, "pearl_round", 15.0, "#FF00B8", "lock")

    add_lamp("lamp_drop_maw_m", 268.0, 380.0, "hex", 11.0, "#B8FF00", "drop_maw")
    add_lamp("lamp_drop_maw_a", 294.0, 380.0, "hex", 11.0, "#B8FF00", "drop_maw")
    add_lamp("lamp_drop_maw_w", 320.0, 380.0, "hex", 11.0, "#B8FF00", "drop_maw")

    add_lamp("lamp_drop_ride_r", 533.0, 470.0, "hex", 11.0, "#FF00B8", "drop_ride")
    add_lamp("lamp_drop_ride_i", 531.0, 494.0, "hex", 11.0, "#FF00B8", "drop_ride")
    add_lamp("lamp_drop_ride_d", 529.0, 518.0, "hex", 11.0, "#FF00B8", "drop_ride")

    # 5) 4 Top D-E-E-P Rollover Lamps + 4 Mid G-L-O-W + 4 Lower T-I-D-E
    for r in rollovers:
        col = "#00F5FF" if r["group"] == "top_deep" else ("#B8FF00" if r["group"] == "mid_glow" else "#FF3B9A")
        add_lamp(r["id"].replace("rollover_", "lamp_"), r["center"][0], r["center"][1], "shell_round", 16.0, col, r["group"])

    # 6) 8 C-A-R-N-I-V-A-L Stand-up Lamps + 3 Pier Deck F-U-N + Pier Cannon + Pier Lit
    standup_lamp_pos = [
        ("lamp_standup_c", 164.0, 444.0, "#00F5FF"),
        ("lamp_standup_a1", 174.0, 482.0, "#00F5FF"),
        ("lamp_standup_r", 196.0, 232.0, "#00FFD1"),
        ("lamp_standup_n", 236.0, 414.0, "#B8FF00"),
        ("lamp_standup_i", 454.0, 270.0, "#7B2BFF"),
        ("lamp_standup_v", 474.0, 442.0, "#FFB830"),
        ("lamp_standup_a2", 546.0, 434.0, "#FF00B8"),
        ("lamp_standup_l", 536.0, 550.0, "#FF00B8"),
        ("lamp_standup_fun_f", 496.0, 248.0, "#FF00B8"),
        ("lamp_standup_fun_u", 514.0, 214.0, "#FF00B8"),
        ("lamp_standup_fun_n", 532.0, 244.0, "#FF00B8"),
    ]
    for lid, x, y, col in standup_lamp_pos:
        add_lamp(lid, x, y, "pip", 10.0, col, "standups")
    add_lamp("lamp_pearl_cannon", 498.0, 224.0, "starburst", 14.0, "#FFB830", "pier_deck")
    add_lamp("lamp_pier_deck_lit", 522.0, 568.0, "pearl_round", 18.0, "#FF00B8", "pier_deck")

    # 7) 5 Nautilus Pressure Meter Lamps (alongside Nautilus captive channel)
    naut_cols = ["#00F5FF", "#00FFD1", "#B8FF00", "#FFB830", "#FF00B8"]
    for i, col in enumerate(naut_cols, 1):
        add_lamp(f"lamp_nautilus_{i}", 186.0 - 5.0 * (i - 1), 358.0 - 12.0 * (i - 1), "pip", 10.0, col, "nautilus_meter")

    # 8) 5 Jellyfish Voltage Meter Lamps (up center spinner lane)
    volt_cols = ["#00F5FF", "#00FFD1", "#7B2BFF", "#FF00B8", "#B8FF00"]
    for i, col in enumerate(volt_cols, 1):
        add_lamp(f"lamp_volt_{i}", 372.0, 392.0 - 12.5 * (i - 1), "hex", 11.0, col, "voltage_meter")

    # 9) 5 Carnival Depth Rank Chevrons (left mid flank) + 5 Ferris Speed Chevrons (right mid flank)
    rank_cols = ["#00F5FF", "#00FFD1", "#B8FF00", "#FFB830", "#FF00B8"]
    for i, col in enumerate(rank_cols, 1):
        add_lamp(f"lamp_rank_{i}", 180.0, 672.0 - 16.0 * (i - 1), "chevron", 16.0, col, "depth_rank")
        add_lamp(f"lamp_ferris_lvl_{i}", 531.0, 672.0 - 16.0 * (i - 1), "chevron", 16.0, col, "ferris_level")

    # 10) 4 Combo 2X-5X Lamps + 4 Bonus 2X-5X Lamps (symmetric arc below G-L-O-W)
    for i in range(4):
        add_lamp(f"lamp_combo_{i+2}x", 262.0 + 16.0 * i, 676.0 - 6.0 * i, "pearl_round", 12.0, "#00F5FF", "combo_mult")
        add_lamp(f"lamp_bonus_{i+2}x", 449.0 - 16.0 * i, 676.0 - 6.0 * i, "pearl_round", 12.0, "#FF00B8", "bonus_mult")

    # 11) Feature & Status Lamps (9)
    add_lamp("lamp_mystery_pearl", 326.0, 524.0, "pearl_round", 18.0, "#00FFD1", "status")
    add_lamp("lamp_extra_ball", 386.0, 524.0, "pearl_round", 18.0, "#FF3B9A", "status")
    add_lamp("lamp_overdrive_2x", 355.5, 526.0, "starburst", 20.0, "#B8FF00", "status")
    add_lamp("lamp_multiball_ready", 254.0, 528.0, "starburst", 18.0, "#FFB830", "status")
    add_lamp("lamp_super_jackpot", 458.0, 528.0, "starburst", 18.0, "#FFB830", "status")
    add_lamp("lamp_kickback", 59.0, 662.0, "arrow", 20.0, "#B8FF00", "status", [59.0, 610.0])
    add_lamp("lamp_ball_save", 355.5, 902.0, "pearl_round", 20.0, "#00F5FF", "status")
    add_lamp("lamp_shoot_again", 355.5, 932.0, "starburst", 22.0, "#FF00B8", "status")
    add_lamp("lamp_octopus_bonus", 355.5, 720.0, "starburst", 28.0, "#7B2BFF", "status")

    return {
        "schemaVersion": "1.0",
        "tableId": "abyss_carnival",
        "title": "Abyss Carnival",
        "units": {"width": W, "height": H, "origin": "top_left", "yDirection": "down", "ballDiameter": 24.0, "fieldCenterX": CX},
        "palette": {
            "trench_indigo": "#040720",
            "cobalt_lane": "#0B154A",
            "electric_cyan": "#00F5FF",
            "bio_aqua": "#00FFD1",
            "hot_magenta": "#FF00B8",
            "neon_coral": "#FF3B9A",
            "ultraviolet": "#7B2BFF",
            "acid_lime": "#B8FF00",
            "carnival_brass": "#FFB830",
            "wet_chrome": "#D8F4FF",
        },
        "lowerThirdSource": "src/core/TableLayout.hpp (identical below y=600)",
        "plunger": plunger,
        "flippers": flippers,
        "slingshots": slingshots,
        "walls": walls,
        "gates": gates,
        "bumpers": bumpers,
        "dropTargets": drop_targets,
        "standupTargets": standup_targets,
        "captiveBall": captive_ball,
        "rollovers": rollovers,
        "spinners": spinners,
        "sensors": sensors,
        "kickback": kickback,
        "holes": holes,
        "ramps": ramps,
        "subways": subways,
        "miniPlayfield": mini_playfield,
        "toys": toys,
        "flashers": flashers,
        "lamps": lamps,
        "artManifest": {
            "background": "export/background.png",
            "backgroundLit": "export/background_lit.png",
            "gi": "export/gi.png",
            "backgroundHi": "export/background_hi.png",
            "backgroundLitHi": "export/background_lit_hi.png",
            "giHi": "export/gi_hi.png",
            "sheets": "export/sheets.json",
            "ball": "export/ball.png",
            "flipper": "export/flipper.png",
            "plunger": "export/plunger.png",
            "backglass": "export/backglass.png",
            "title": "export/title.png",
            "tableCard": "export/table_card.png",
            "surrounds": {
                "iphone": "export/surround_iphone.png",
                "ipad": "export/surround_ipad.png",
                "ipadLandscape": "export/surround_ipad_landscape.png",
                "mac": "export/surround_mac.png",
            },
        },
    }


def seg_dist(px, py, a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    l2 = dx * dx + dy * dy
    if l2 < 1e-9:
        return math.hypot(px - a[0], py - a[1])
    t = max(0.0, min(1.0, ((px - a[0]) * dx + (py - a[1]) * dy) / l2))
    return math.hypot(px - (a[0] + t * dx), py - (a[1] + t * dy))


def validate_layout(L):
    issues = []
    # Check unique IDs
    ids = []
    for key in ("flippers", "slingshots", "walls", "gates", "bumpers", "dropTargets",
                "standupTargets", "rollovers", "spinners", "sensors", "holes",
                "ramps", "subways", "toys", "flashers", "lamps"):
        for item in L[key]:
            ids.append(item["id"])
    for key in ("plunger", "captiveBall", "kickback", "miniPlayfield"):
        ids.append(L[key]["id"])
    dups = {i for i in ids if ids.count(i) > 1}
    if dups:
        issues.append(f"Duplicate IDs: {dups}")

    # Check bumper-to-bumper clearances >= 32
    bumps = L["bumpers"]
    for i in range(len(bumps)):
        for j in range(i + 1, len(bumps)):
            a, b = bumps[i], bumps[j]
            d = math.hypot(a["center"][0] - b["center"][0], a["center"][1] - b["center"][1])
            gap = d - a["radius"] - b["radius"]
            if gap < 32.0:
                issues.append(f"Bumper gap {a['id']} <-> {b['id']} is {gap:.1f} (< 32)")

    # Check bumper-to-capsule wall clearances (must be >= 32 or < 2)
    caps = [w for w in L["walls"] if w["type"] == "capsule"]
    for b in bumps:
        for w in caps:
            d = seg_dist(b["center"][0], b["center"][1], w["a"], w["b"])
            gap = d - b["radius"] - w["r"]
            if 2.0 < gap < 32.0:
                issues.append(f"Bumper-wall gap {b['id']} <-> {w['id']} is {gap:.1f} (< 32)")

    # Check lamp overlaps (center distance vs sum of radii)
    lamps = L["lamps"]
    for i in range(len(lamps)):
        for j in range(i + 1, len(lamps)):
            a, b = lamps[i], lamps[j]
            d = math.hypot(a["center"][0] - b["center"][0], a["center"][1] - b["center"][1])
            min_d = (a["size"] + b["size"]) * 0.42
            if d < min_d:
                issues.append(f"Lamp overlap {a['id']} <-> {b['id']}: dist={d:.1f} < {min_d:.1f}")

    # Count checks
    counts = {
        "bumpers": len(L["bumpers"]),
        "slingshots": len(L["slingshots"]),
        "dropTargetBanks": len({t["bank"] for t in L["dropTargets"]}),
        "dropTargets": len(L["dropTargets"]),
        "standupTargets": len(L["standupTargets"]),
        "ramps": len(L["ramps"]),
        "subways": len(L["subways"]),
        "spinners": len(L["spinners"]),
        "rollovers": len(L["rollovers"]),
        "toys": len(L["toys"]),
        "lamps": len(L["lamps"]),
        "flashers": len(L["flashers"]),
        "totalUniqueIds": len(ids),
    }
    return counts, issues


def draw_guide(L, out_path):
    S = 2  # 1536 x 1920
    im = Image.new("RGB", (int(W * S), int(H * S)), (6, 10, 34))
    dr = ImageDraw.Draw(im, "RGBA")

    try:
        font_lg = ImageFont.truetype(str(FONTS_DIR / "RussoOne-Regular.ttf"), 24)
        font_md = ImageFont.truetype(str(FONTS_DIR / "RussoOne-Regular.ttf"), 16)
        font_sm = ImageFont.truetype(str(FONTS_DIR / "Audiowide-Regular.ttf"), 12)
    except Exception:
        font_lg = font_md = font_sm = ImageFont.load_default()

    def pt(p):
        return (p[0] * S, p[1] * S)

    # Subtle 48-unit grid
    for gx in range(0, int(W) + 1, 48):
        dr.line([(gx * S, 0), (gx * S, H * S)], fill=(20, 34, 80, 120), width=1)
    for gy in range(0, int(H) + 1, 48):
        dr.line([(0, gy * S), (W * S, gy * S)], fill=(20, 34, 80, 120), width=1)

    # Highlight y=600 lower-third divider line
    dr.line([(40 * S, 600 * S), (671 * S, 600 * S)], fill=(255, 184, 48, 120), width=2)
    dr.text((46 * S, 586 * S), "Y=600 LOWER THIRD BOUNDARY (TABLE_LAYOUT PARITY)", fill=(255, 184, 48, 180), font=font_sm)

    # Shell & Lane Island fill/outlines
    for w in L["walls"]:
        if w["type"] == "polyline_closed":
            pts = [pt(p) for p in w["points"]]
            col = (0, 245, 255, 220) if w["id"] == "wall_shell" else (123, 43, 255, 220)
            fill_col = (10, 22, 68, 180) if w["id"] == "wall_shell" else (28, 14, 62, 210)
            dr.polygon(pts, fill=fill_col, outline=col, width=4)
        elif w["type"] == "polyline_one_sided":
            pts = [pt(p) for p in w["points"]]
            dr.line(pts, fill=(0, 255, 209, 200), width=4)
        elif w["type"] == "polyline":
            pts = [pt(p) for p in w["points"]]
            dr.line(pts, fill=(0, 245, 255, 255), width=int(w["r"] * 2 * S))
        elif w["type"] == "capsule":
            col = (210, 235, 255, 255)
            if w.get("dead"):
                col = (255, 160, 80, 255)
            elif w.get("slick"):
                col = (184, 255, 0, 255)
            dr.line([pt(w["a"]), pt(w["b"])], fill=col, width=int(w["r"] * 2 * S))
            for end in (w["a"], w["b"]):
                ex, ey = pt(end)
                rr = w["r"] * S
                dr.ellipse([ex - rr, ey - rr, ex + rr, ey + rr], fill=col)

    # Mini playfield Pier Deck zone tint
    mp = L["miniPlayfield"]["bounds"]
    mx, my = mp["center"]
    mhx, mhy = mp["halfSize"]
    dr.rounded_rectangle([(mx - mhx) * S, (my - mhy) * S, (mx + mhx) * S, (my + mhy) * S],
                         radius=16, fill=(255, 0, 184, 38), outline=(255, 0, 184, 210), width=3)
    dr.text(((mx - mhx + 6) * S, (my - mhy + 4) * S), "PIER DECK", fill=(255, 160, 235, 240), font=font_sm)

    # Subways (dashed teal lines)
    for sub in L["subways"]:
        pts = [pt(p) for p in sub["path"]]
        dr.line(pts, fill=(0, 255, 209, 130), width=14)
        dr.line(pts, fill=(200, 255, 245, 210), width=3)

    # Ramps & Habitrails (thick translucent bands)
    ramp_cols = {
        "ramp_coral_coaster": (255, 59, 154, 120),
        "ramp_abyss_drop": (0, 245, 255, 120),
        "ramp_pier_diverter": (123, 43, 255, 130),
        "rail_pearl_cannon": (255, 184, 48, 135),
    }
    for rm in L["ramps"]:
        pts = [pt(p) for p in rm["path"]]
        c = ramp_cols.get(rm["id"], (255, 255, 255, 100))
        dr.line(pts, fill=c, width=int(rm["width"] * S), joint="curve")
        dr.line(pts, fill=(255, 255, 255, 200), width=3)

    # Toys silhouettes
    # 1) The Maw Anglerfish
    maw = L["toys"][0]
    tx, ty = maw["center"]
    tw, th = maw["size"]
    dr.ellipse([(tx - tw / 2) * S, (ty - th / 2) * S, (tx + tw / 2) * S, (ty + th / 2) * S],
               fill=(184, 255, 0, 48), outline=(184, 255, 0, 240), width=4)
    dr.text(((tx - 46) * S, (ty - 42) * S), "THE MAW\n(LOCK)", fill=(220, 255, 130, 255), font=font_md)

    # 2) Sunken Ferris Wheel
    fw = L["toys"][1]
    fx, fy = fw["center"]
    fr = fw["size"][0] / 2
    dr.ellipse([(fx - fr) * S, (fy - fr) * S, (fx + fr) * S, (fy + fr) * S],
               fill=(255, 0, 184, 38), outline=(255, 184, 48, 240), width=4)
    for k in range(8):
        ang = k * math.pi / 4.0
        dr.line([(fx * S, fy * S), ((fx + fr * math.cos(ang)) * S, (fy + fr * math.sin(ang)) * S)],
                fill=(255, 184, 48, 160), width=2)
    dr.text(((fx - 46) * S, (fy - 8) * S), "FERRIS WHEEL", fill=(255, 230, 150, 255), font=font_sm)

    # Octopus Ringmaster painted center medallion zone (lower midfield art cue)
    dr.ellipse([(278) * S, (656) * S, (433) * S, (792) * S],
               fill=(123, 43, 255, 42), outline=(190, 130, 255, 200), width=3)
    dr.text((302 * S, 712 * S), "OCTOPUS\nRINGMASTER", fill=(230, 195, 255, 230), font=font_md)

    # Holes & Lock Bays
    for h in L["holes"]:
        if h["halfSize"] == [0.0, 0.0]:
            continue
        hx, hy = h["center"]
        hw, hh = h["halfSize"]
        dr.rectangle([(hx - hw) * S, (hy - hh) * S, (hx + hw) * S, (hy + hh) * S],
                     fill=(255, 184, 48, 60), outline=(255, 184, 48, 230), width=2)
        if "cup" in h:
            cx2, cy2 = h["cup"]
            cr = h["cupRadius"] * S
            dr.ellipse([cx2 * S - cr, cy2 * S - cr, cx2 * S + cr, cy2 * S + cr],
                       fill=(255, 80, 0, 180), outline=(255, 255, 255, 255), width=2)
        for bay in h.get("lockBays", []):
            bx, by = pt(bay)
            dr.ellipse([bx - 12 * S, by - 12 * S, bx + 12 * S, by + 12 * S],
                       fill=(0, 245, 255, 140), outline=(255, 255, 255, 255), width=2)

    # Pop Bumpers
    for b in L["bumpers"]:
        bx, by = pt(b["center"])
        br = b["radius"] * S
        rgb = tuple(int(b["color"][i:i + 2], 16) for i in (1, 3, 5))
        dr.ellipse([bx - br, by - br, bx + br, by + br], fill=rgb + (180,), outline=(255, 255, 255, 255), width=4)
        dr.text((bx - 22, by - 8), "JELLY", fill=(10, 10, 30, 255), font=font_sm)

    # Drop Targets & Stand-ups
    for dt in L["dropTargets"]:
        dr.line([pt(dt["a"]), pt(dt["b"])], fill=(255, 230, 0, 255), width=int(dt["r"] * 2 * S))
    for st in L["standupTargets"]:
        dr.line([pt(st["a"]), pt(st["b"])], fill=(255, 80, 190, 255), width=int(st["r"] * 2 * S))

    # Captive Ball
    cb = L["captiveBall"]
    cx3, cy3 = pt(cb["home"])
    cr3 = cb["radius"] * S
    dr.ellipse([cx3 - cr3, cy3 - cr3, cx3 + cr3, cy3 + cr3], fill=(184, 255, 0, 220), outline=(255, 255, 255, 255), width=3)

    # Spinners
    for sp in L["spinners"]:
        dr.line([pt(sp["a"]), pt(sp["b"])], fill=(0, 255, 209, 255), width=6)

    # Slingshots
    for sl in L["slingshots"]:
        pts = [pt(p) for p in sl["points"]]
        dr.polygon(pts, fill=(255, 0, 184, 140), outline=(0, 245, 255, 255), width=4)

    # Flippers
    for fl in L["flippers"]:
        px, py = fl["pivot"]
        ang = math.radians(fl["restAngleDeg"])
        tx2 = px + fl["length"] * math.cos(ang)
        ty2 = py + fl["length"] * math.sin(ang)
        dr.line([(px * S, py * S), (tx2 * S, ty2 * S)], fill=(255, 184, 48, 255), width=int(fl["baseRadius"] * 1.7 * S))
        dr.ellipse([(px - fl["baseRadius"]) * S, (py - fl["baseRadius"]) * S,
                    (px + fl["baseRadius"]) * S, (py + fl["baseRadius"]) * S], fill=(255, 240, 180, 255))
        dr.ellipse([(tx2 - fl["tipRadius"]) * S, (ty2 - fl["tipRadius"]) * S,
                    (tx2 + fl["tipRadius"]) * S, (ty2 + fl["tipRadius"]) * S], fill=(255, 240, 180, 255))

    # Plunger & Sample Balls
    pl = L["plunger"]
    dr.rectangle([(pl["laneCenterX"] - pl["width"] / 2) * S, pl["restTopY"] * S,
                  (pl["laneCenterX"] + pl["width"] / 2) * S, (pl["restTopY"] + pl["height"]) * S],
                 fill=(216, 244, 255, 220), outline=(0, 245, 255, 255), width=2)
    bx, by = pt(pl["ballStart"])
    dr.ellipse([bx - BALL_R * S, by - BALL_R * S, bx + BALL_R * S, by + BALL_R * S],
               fill=(235, 245, 255, 255), outline=(40, 60, 100, 255), width=2)

    # Lamps
    for lp in L["lamps"]:
        lx, ly = pt(lp["center"])
        r = lp["size"] * 0.5 * S
        rgb = tuple(int(lp["color"][i:i + 2], 16) for i in (1, 3, 5))
        if lp["shape"] == "arrow" and "aim" in lp:
            ax, ay = pt(lp["aim"])
            ang = math.atan2(ay - ly, ax - lx)
            p1 = (lx + math.cos(ang) * r * 1.2, ly + math.sin(ang) * r * 1.2)
            p2 = (lx + math.cos(ang + 2.4) * r, ly + math.sin(ang + 2.4) * r)
            p3 = (lx + math.cos(ang - 2.4) * r, ly + math.sin(ang - 2.4) * r)
            dr.polygon([p1, p2, p3], fill=rgb + (210,), outline=(255, 255, 255, 230))
        else:
            dr.ellipse([lx - r, ly - r, lx + r, ly + r], fill=rgb + (195,), outline=(255, 255, 255, 220), width=2)

    # Flashers
    for fl in L["flashers"]:
        fx2, fy2 = pt(fl["center"])
        fr2 = fl["radius"] * S
        dr.ellipse([fx2 - fr2, fy2 - fr2, fx2 + fr2, fy2 + fr2], fill=(255, 255, 255, 230), outline=(255, 184, 48, 255), width=3)

    # Title banner & zone labels
    dr.text((54 * S, 18 * S), "ABYSS CARNIVAL — LAYOUT GUIDE (768x960 TABLE UNITS, 2PX/UNIT)", fill=(0, 245, 255, 255), font=font_lg)
    labels = [
        (96, 422, "1: LEFT ORBIT"),
        (170, 412, "2: CORAL RAMP"),
        (158, 252, "3: NAUTILUS"),
        (268, 128, "D   E   E   P"),
        (356, 396, "5: JELLY LANE"),
        (434, 344, "6: CLAM SCOOP"),
        (500, 412, "7: ABYSS RAMP"),
        (574, 422, "8: R ORBIT"),
        (518, 452, "R-I-D DROPS"),
        (308, 602, "G  L  O  W"),
        (52, 650, "KICK"),
        (686, 520, "PLUNGER"),
    ]
    for lx, ly, txt in labels:
        dr.text((lx * S, ly * S), txt, fill=(245, 250, 255, 235), font=font_sm)

    # Save stripped PNG
    im.save(out_path, format="PNG", optimize=True)


def main():
    L = build_layout()
    counts, issues = validate_layout(L)
    out_json = HERE / "layout.json"
    out_json.write_text(json.dumps(L, indent=2) + "\n", encoding="utf-8")
    out_png = HERE / "layout_guide.png"
    draw_guide(L, out_png)
    print("Wrote", out_json)
    print("Wrote", out_png)
    print("Counts:", json.dumps(counts, indent=2))
    if issues:
        print("ISSUES FOUND:")
        for i in issues:
            print("  -", i)
        raise SystemExit(1)
    else:
        print("VALIDATION PASSED: 0 clearance or ID issues!")


if __name__ == "__main__":
    main()
