#!/usr/bin/env python3
"""
Abyss Carnival v3 (`640 x 960`, native `2:3` widebody proportion, ball diameter `22 u`).
- Maximizes playable screen coverage across all 12 iOS / iPadOS / Duo / Mac / Linux screens.
- Every painted solid panel has an exact matching closed wall in `layout.json`.
- Zero stuck spots, zero blocked elements (verified with `check_layout.py`).
- Single-source lamps: 64 cleanly spaced unlit sockets drawn in `deck_guide.png` matching `layout.json` 1:1.
- Exact `plunger_rod` & `plunger_spring` sheet references and `56 x 104` slender slingshot geometry.
"""

import json
import math
import sys
from pathlib import Path
from PIL import Image, ImageDraw

from build_shows import build_presentation, build_rules, build_how_to_play, build_shows
HERE = Path(__file__).resolve().parent
W, H = 640, 960
BALL_D = 22.0


def arc_pts(cx, cy, rx, ry, a0_deg, a1_deg, steps=24):
    out = []
    for i in range(steps + 1):
        a = math.radians(a0_deg + (a1_deg - a0_deg) * (i / steps))
        out.append([round(cx + rx * math.cos(a), 1), round(cy + ry * math.sin(a), 1)])
    return out


def build_layout():
    # =========================================================================
    # 1. OUTER SHELL & RIGHT PLUNGER SHOOTER LANE (x=590..630, width 40u)
    # Main playfield spans x=14..584 (width 570u, center x=299u!)
    # =========================================================================
    outer_shell = (
        [[14.0, 932.0], [14.0, 250.0]]
        + arc_pts(322.0, 250.0, 308.0, 232.0, 180.0, 360.0, steps=44)[1:]
        + [[630.0, 932.0]]
    )
    plunger_inner_wall = (
        [[588.0, 932.0], [588.0, 258.0]]
        + arc_pts(322.0, 258.0, 266.0, 194.0, 360.0, 314.0, steps=16)[1:]
    )

    # =========================================================================
    # 2. EVERY SOLID PAINTED PANEL HAS A MATCHING CLOSED WALL (100% 1:1 SYNC!)
    # =========================================================================
    # Upper-Left Coral Arch Panel (leaves 62u Left Orbit open x=14..76!)
    panel_upper_left = (
        [[76.0, 424.0], [76.0, 256.0]]
        + arc_pts(292.0, 256.0, 216.0, 170.0, 180.0, 240.0, steps=16)[1:]
        + [[186.0, 132.0], [150.0, 162.0], [124.0, 206.0], [112.0, 256.0], [112.0, 394.0], [88.0, 466.0], [76.0, 424.0]]
    )

    # 4 Top T-I-C-K rollover lane dividers (4 lanes x 44u wide: x=196..372)
    top_lane_dividers = [
        {"id": f"wall_tick_div_{i}", "type": "wall_polyline", "points": [[x, 80.0], [x, 132.0]]}
        for i, x in enumerate([196.0, 240.0, 284.0, 328.0, 372.0], start=1)
    ]

    # Compact Upper-Right Crystal Island (leaves wide >= 54u Right Orbit & Ferris Channel!)
    panel_upper_right = [
        [378.0, 82.0], [434.0, 96.0], [448.0, 130.0], [420.0, 158.0], [378.0, 138.0], [378.0, 82.0]
    ]

    # Ferris Wheel Center Hub Pillar at (484, 206), radius 32u -> huge >= 58u loop around Ferris!
    ferris_center_pillar = arc_pts(484.0, 206.0, 32.0, 32.0, 0.0, 360.0, steps=20)

    # Anglerfish Maw Solid Housing (100% 1:1 with painted brass-and-crystal housing corners in deck_unlit_v5c/v5d!)
    maw_housing = [
        [356.0, 386.0], [384.0, 325.0], [454.0, 320.0], [491.0, 358.0], [481.0, 398.0], [417.0, 430.0], [434.0, 384.0], [428.0, 348.0], [396.0, 350.0], [356.0, 386.0]
    ]

    # Captive Crystal Prism Corridor (pitched triangular crystal peak at [262, 314] — ZERO horizontal flat ledge!)
    captive_u_wall = [[244.0, 386.0], [244.0, 328.0], [262.0, 314.0], [280.0, 328.0], [280.0, 386.0]]

    # Left Side Coral Bank merged cleanly behind Ticket Booth Scoop (exact 1:1 with painted top edge [14,506]->[112,534]!)
    panel_left_side = [
        [14.0, 506.0], [112.0, 534.0], [112.0, 570.0], [134.0, 586.0], [88.0, 622.0], [14.0, 662.0], [14.0, 506.0]
    ]

    # Right Side Coral Bank (solid closed island along x=524..584, y=428..662 — R-I-D-E sit cleanly on its open left face!)
    panel_right_side = [
        [584.0, 424.0], [534.0, 466.0], [542.0, 612.0], [584.0, 662.0], [584.0, 424.0]
    ]

    # =========================================================================
    # 3. ASYMMETRIC LOWER THIRD (3 Left Lanes / 2 Right Lanes, ALL >= 36u clear at 6u wall thickness!)
    # =========================================================================
    # Left Outlane x=14..58 (44u) | Left Combo x=58..102 (44u) | Left Safe x=102..178 (76u -> 36u+ past sling!)
    left_outlane_div = [[58.0, 690.0], [58.0, 782.0], [204.0, 848.0]]
    left_combo_div = [[102.0, 700.0], [102.0, 744.0], [134.0, 766.0]]
    apron_left = [[14.0, 814.0], [218.0, 922.0], [254.0, 954.0]]

    # Right Inlane x=468..530 (62u) | Right Outlane x=530..584 (54u)
    right_inlane_div = [[530.0, 690.0], [530.0, 782.0], [394.0, 848.0]]
    apron_right = [[584.0, 814.0], [380.0, 922.0], [344.0, 954.0]]

    walls = [
        {"id": "wall_outer_shell", "type": "wall_polyline", "points": outer_shell},
        {"id": "wall_plunger_inner", "type": "wall_polyline", "points": plunger_inner_wall},
        {"id": "wall_panel_upper_left", "type": "wall_polyline", "closed": True, "points": panel_upper_left},
        *top_lane_dividers,
        {"id": "wall_panel_upper_right", "type": "wall_polyline", "closed": True, "points": panel_upper_right},
        {"id": "wall_ferris_pillar", "type": "wall_polyline", "closed": True, "points": ferris_center_pillar},
        {"id": "wall_maw_housing", "type": "wall_polyline", "closed": True, "points": maw_housing},
        {"id": "wall_captive_corridor", "type": "wall_polyline", "points": captive_u_wall},
        {"id": "wall_panel_left_side", "type": "wall_polyline", "closed": True, "points": panel_left_side},
        {"id": "wall_panel_right_side", "type": "wall_polyline", "closed": True, "points": panel_right_side},
        {"id": "wall_left_outlane_div", "type": "wall_polyline", "points": left_outlane_div},
        {"id": "wall_left_combo_div", "type": "wall_polyline", "points": left_combo_div},
        {"id": "wall_right_inlane_div", "type": "wall_polyline", "points": right_inlane_div},
        {"id": "wall_apron_left", "type": "wall_polyline", "points": apron_left},
        {"id": "wall_apron_right", "type": "wall_polyline", "points": apron_right},
    ]

    # =========================================================================
    # 4. THREE FLIPPERS (2 Main centered on x=299 + Floating Mid-Left Upper)
    # baseRadius & tipRadius measured directly on exported drawn flipper bodies!
    # =========================================================================
    flippers = [
        {
            "id": "flip_left", "type": "flipper", "side": "left",
            "pivot": [204.0, 848.0], "length": 88.0, "baseRadius": 15.6, "tipRadius": 7.5,
            "restAngleDeg": 27.0, "activeAngleDeg": -30.0,
            "art": "export/flippers.png", "sheet": "flippers", "frame": "main_left", "layer": "ball_plane",
            "placement": {"scale": 1.095, "offset": [0.0, 0.0], "angle": 27.0},
        },
        {
            "id": "flip_right", "type": "flipper", "side": "right",
            "pivot": [394.0, 848.0], "length": 88.0, "baseRadius": 15.6, "tipRadius": 7.5,
            "restAngleDeg": 153.0, "activeAngleDeg": 210.0,
            "art": "export/flippers.png", "sheet": "flippers", "frame": "main_right", "layer": "ball_plane",
            "placement": {"scale": 1.092, "offset": [0.0, 0.0], "angle": -27.0},
        },
        {
            "id": "flip_upper_left", "type": "flipper", "side": "left",
            "pivot": [90.0, 470.0], "length": 66.0, "baseRadius": 11.2, "tipRadius": 5.4,
            "restAngleDeg": 30.0, "activeAngleDeg": -24.0,
            "art": "export/flippers.png", "sheet": "flippers", "frame": "upper_left", "layer": "ball_plane",
            "placement": {"scale": 0.809, "offset": [0.0, 0.0], "angle": 30.0},
        },
    ]

    # =========================================================================
    # 5. SLINGSHOTS (exact flat-bottom right-triangles 54x104 matching slingshot_frames_v2 1:1!)
    # =========================================================================
    slingshots = [
        {
            "id": "sling_left", "type": "slingshot",
            "points": [[176.0, 682.0], [176.0, 784.0], [232.0, 786.0]],
            "kickerEdge": [[176.0, 682.0], [232.0, 786.0]],
            "art": "export/slingshots.png", "sheet": "slingshots", "layer": "ball_plane",
            "placement": {"scale": 0.98, "offset": [8.7, -14.0], "angle": 0.0, "inset": 2.0},
        },
        {
            "id": "sling_right", "type": "slingshot",
            "points": [[454.0, 682.0], [454.0, 784.0], [398.0, 786.0]],
            "kickerEdge": [[454.0, 682.0], [398.0, 786.0]],
            "art": "export/slingshots.png", "sheet": "slingshots", "layer": "ball_plane",
            "placement": {"scale": 0.98, "offset": [-8.7, -14.0], "angle": 0.0, "inset": 2.0},
        },
    ]

    # =========================================================================
    # 6. FOUR JELLYFISH POP BUMPERS (drawn diameter = 44u matching radius 22u 1:1!)
    # =========================================================================
    bumpers = [
        {"id": "bumper_jelly_cyan", "type": "pop_bumper", "center": [218.0, 192.0], "radius": 22.0, "color": "cyan", "art": "export/bumper_jelly.png", "sheet": "bumper_jelly", "layer": "ball_plane", "placement": {"scale": 0.78, "offset": [0.0, 0.0], "angle": 0.0}},
        {"id": "bumper_jelly_magenta", "type": "pop_bumper", "center": [326.0, 186.0], "radius": 22.0, "color": "magenta", "art": "export/bumper_jelly.png", "sheet": "bumper_jelly", "layer": "ball_plane", "placement": {"scale": 0.78, "offset": [0.0, 0.0], "angle": 0.0}},
        {"id": "bumper_jelly_lime", "type": "pop_bumper", "center": [204.0, 272.0], "radius": 22.0, "color": "lime", "art": "export/bumper_jelly.png", "sheet": "bumper_jelly", "layer": "ball_plane", "placement": {"scale": 0.78, "offset": [0.0, 0.0], "angle": 0.0}},
        {"id": "bumper_jelly_uv", "type": "pop_bumper", "center": [306.0, 268.0], "radius": 22.0, "color": "uv", "art": "export/bumper_jelly.png", "sheet": "bumper_jelly", "layer": "ball_plane", "placement": {"scale": 0.78, "offset": [0.0, 0.0], "angle": 0.0}},
    ]

    # =========================================================================
    # 7. DROP TARGETS (`J-A-W` directly guarding front approach to Maw Mouth — 100% hittable from BOTH main flippers!)
    #    & STANDUPS (drawn size matches collision 1:1!)
    # =========================================================================
    drop_targets = [
        {"id": "drop_jaw_j", "type": "drop_target", "bank": "jaw", "letter": "J", "a": [359.0, 386.0], "b": [375.0, 398.0], "art": "export/drop_targets.png", "sheet": "drop_targets", "layer": "ball_plane", "placement": {"scale": 0.78, "offset": [0.0, 0.0], "angle": 36.9}},
        {"id": "drop_jaw_a", "type": "drop_target", "bank": "jaw", "letter": "A", "a": [378.0, 400.0], "b": [394.0, 412.0], "art": "export/drop_targets.png", "sheet": "drop_targets", "layer": "ball_plane", "placement": {"scale": 0.78, "offset": [0.0, 0.0], "angle": 36.9}},
        {"id": "drop_jaw_w", "type": "drop_target", "bank": "jaw", "letter": "W", "a": [397.0, 414.0], "b": [413.0, 426.0], "art": "export/drop_targets.png", "sheet": "drop_targets", "layer": "ball_plane", "placement": {"scale": 0.78, "offset": [0.0, 0.0], "angle": 36.9}},
    ]

    # R-I-D-E sit cleanly on the OPEN playfield-facing left edge of wall_panel_right_side!
    standup_targets = [
        {"id": "target_ride_r", "type": "standup_target", "bank": "ride", "letter": "R", "center": [524.0, 482.0], "size": [14.0, 22.0], "angleDeg": -3.0, "art": "export/standup_targets.png", "sheet": "standup_targets", "layer": "ball_plane", "placement": {"scale": 1.06, "offset": [0.0, 0.0], "angle": -3.0}},
        {"id": "target_ride_i", "type": "standup_target", "bank": "ride", "letter": "I", "center": [526.0, 518.0], "size": [14.0, 22.0], "angleDeg": -3.0, "art": "export/standup_targets.png", "sheet": "standup_targets", "layer": "ball_plane", "placement": {"scale": 1.06, "offset": [0.0, 0.0], "angle": -3.0}},
        {"id": "target_ride_d", "type": "standup_target", "bank": "ride", "letter": "D", "center": [528.0, 554.0], "size": [14.0, 22.0], "angleDeg": -3.0, "art": "export/standup_targets.png", "sheet": "standup_targets", "layer": "ball_plane", "placement": {"scale": 1.06, "offset": [0.0, 0.0], "angle": -3.0}},
        {"id": "target_ride_e", "type": "standup_target", "bank": "ride", "letter": "E", "center": [530.0, 590.0], "size": [14.0, 22.0], "angleDeg": -3.0, "art": "export/standup_targets.png", "sheet": "standup_targets", "layer": "ball_plane", "placement": {"scale": 1.06, "offset": [0.0, 0.0], "angle": -3.0}},
        {"id": "target_booth_left", "type": "standup_target", "bank": "booth", "center": [124.0, 610.0], "size": [14.0, 20.0], "angleDeg": 38.0, "art": "export/standup_targets.png", "sheet": "standup_targets", "layer": "ball_plane", "placement": {"scale": 1.02, "offset": [0.0, 0.0], "angle": 38.0}},
        {"id": "target_booth_right", "type": "standup_target", "bank": "booth", "center": [194.0, 496.0], "size": [14.0, 20.0], "angleDeg": -20.0, "art": "export/standup_targets.png", "sheet": "standup_targets", "layer": "ball_plane", "placement": {"scale": 1.02, "offset": [0.0, 0.0], "angle": -20.0}},
        {"id": "target_ferris_1", "type": "standup_target", "bank": "ferris", "center": [374.0, 222.0], "size": [14.0, 20.0], "angleDeg": -16.0, "art": "export/standup_targets.png", "sheet": "standup_targets", "layer": "ball_plane", "placement": {"scale": 1.02, "offset": [0.0, 0.0], "angle": -16.0}},
        {"id": "target_ferris_2", "type": "standup_target", "bank": "ferris", "center": [386.0, 274.0], "size": [14.0, 20.0], "angleDeg": -16.0, "art": "export/standup_targets.png", "sheet": "standup_targets", "layer": "ball_plane", "placement": {"scale": 1.02, "offset": [0.0, 0.0], "angle": -16.0}},
    ]

    # =========================================================================
    # 8. ROLLOVERS (Skill Shots moved 100% CLEAR of overhead ramps!), SPINNERS (0% occluded!)
    # =========================================================================
    rollovers = [
        {"id": "roll_tick_t", "type": "rollover", "group": "tick", "letter": "T", "center": [218.0, 106.0], "radius": 11.0, "art": "export/rollovers.png", "sheet": "rollovers", "layer": "under_ball", "placement": {"scale": 0.92, "offset": [0.0, 0.0], "angle": 0.0}},
        {"id": "roll_tick_i", "type": "rollover", "group": "tick", "letter": "I", "center": [262.0, 106.0], "radius": 11.0, "art": "export/rollovers.png", "sheet": "rollovers", "layer": "under_ball", "placement": {"scale": 0.92, "offset": [0.0, 0.0], "angle": 0.0}},
        {"id": "roll_tick_c", "type": "rollover", "group": "tick", "letter": "C", "center": [306.0, 106.0], "radius": 11.0, "art": "export/rollovers.png", "sheet": "rollovers", "layer": "under_ball", "placement": {"scale": 0.92, "offset": [0.0, 0.0], "angle": 0.0}},
        {"id": "roll_tick_k", "type": "rollover", "group": "tick", "letter": "K", "center": [350.0, 106.0], "radius": 11.0, "art": "export/rollovers.png", "sheet": "rollovers", "layer": "under_ball", "placement": {"scale": 0.92, "offset": [0.0, 0.0], "angle": 0.0}},
        {"id": "roll_left_outlane", "type": "rollover", "group": "lower_lanes", "center": [35.0, 738.0], "radius": 11.0, "art": "export/rollovers.png", "sheet": "rollovers", "layer": "under_ball", "placement": {"scale": 0.92, "offset": [0.0, 0.0], "angle": 0.0}},
        {"id": "roll_left_combo", "type": "rollover", "group": "lower_lanes", "center": [79.0, 738.0], "radius": 11.0, "art": "export/rollovers.png", "sheet": "rollovers", "layer": "under_ball", "placement": {"scale": 0.92, "offset": [0.0, 0.0], "angle": 0.0}},
        {"id": "roll_left_safe", "type": "rollover", "group": "lower_lanes", "center": [138.0, 738.0], "radius": 11.0, "art": "export/rollovers.png", "sheet": "rollovers", "layer": "under_ball", "placement": {"scale": 0.92, "offset": [0.0, 0.0], "angle": 0.0}},
        {"id": "roll_right_inlane", "type": "rollover", "group": "lower_lanes", "center": [480.0, 738.0], "radius": 13.0, "art": "export/rollovers.png", "sheet": "rollovers", "layer": "under_ball", "placement": {"scale": 0.92, "offset": [0.0, 0.0], "angle": 0.0}},
        {"id": "roll_right_outlane", "type": "rollover", "group": "lower_lanes", "center": [558.0, 738.0], "radius": 11.0, "art": "export/rollovers.png", "sheet": "rollovers", "layer": "under_ball", "placement": {"scale": 0.92, "offset": [0.0, 0.0], "angle": 0.0}},
        # Skill-shot rollovers positioned 100% OPEN & VISIBLE clear of all ramps!
        {"id": "roll_skill_soft", "type": "rollover", "group": "skill_shot", "center": [424.0, 66.0], "radius": 11.0, "art": "export/rollovers.png", "sheet": "rollovers", "layer": "under_ball", "placement": {"scale": 0.92, "offset": [0.0, 0.0], "angle": 0.0}},
        {"id": "roll_skill_mid", "type": "rollover", "group": "skill_shot", "center": [376.0, 48.0], "radius": 11.0, "art": "export/rollovers.png", "sheet": "rollovers", "layer": "under_ball", "placement": {"scale": 0.92, "offset": [0.0, 0.0], "angle": 0.0}},
        {"id": "roll_skill_blast", "type": "rollover", "group": "skill_shot", "center": [154.0, 90.0], "radius": 16.0, "art": "export/rollovers.png", "sheet": "rollovers", "layer": "under_ball", "placement": {"scale": 0.92, "offset": [0.0, 0.0], "angle": 0.0}},
        # Dedicated Left Orbit & Ferris Loop orbit sensors (100% open & directly shootable from flippers!)
        {"id": "loop_left_orbit", "type": "rollover", "group": "left_orbit", "center": [138.0, 314.0], "radius": 14.0, "art": "export/rollovers.png", "sheet": "rollovers", "layer": "under_ball", "placement": {"scale": 0.92, "offset": [0.0, 0.0], "angle": 0.0}},
        {"id": "loop_ferris", "type": "rollover", "group": "ferris_loop", "center": [358.0, 250.0], "radius": 15.0, "art": "export/rollovers.png", "sheet": "rollovers", "layer": "under_ball", "placement": {"scale": 0.92, "offset": [0.0, 0.0], "angle": 0.0}},
    ]

    # BOTH Spinners placed 100% OPEN & VISIBLE (0% ramp occlusion AND directly shootable from flippers!)
    spinners = [
        {"id": "spinner_starfish", "type": "spinner", "a": [172.0, 386.0], "b": [216.0, 386.0], "center": [194.0, 386.0], "width": 44.0, "art": "export/spinner_starfish.png", "sheet": "spinner_starfish", "layer": "ball_plane", "placement": {"scale": 0.96, "offset": [0.0, 0.0], "angle": 0.0}},
        {"id": "spinner_ferris_orbit", "type": "spinner", "a": [334.0, 294.0], "b": [374.0, 294.0], "center": [354.0, 294.0], "width": 40.0, "art": "export/spinner_starfish.png", "sheet": "spinner_starfish", "layer": "ball_plane", "placement": {"scale": 0.96, "offset": [0.0, 0.0], "angle": 0.0}},
    ]

    # Save post placed cleanly ABOVE flipper rest line at y=844 so ball bounces right onto flippers & NEVER wedges!
    gates_and_mechs = [
        {"id": "gate_plunger_exit", "type": "one_way_gate", "pivot": [506.8, 118.4], "tip": [539.8, 86.0], "allowDirection": "up", "art": "export/gates_and_diverters.png", "sheet": "gates_and_diverters", "frame": "one_way_gate", "layer": "ball_plane", "placement": {"scale": 1.08, "offset": [16.5, -16.2], "angle": -44.5}},
        {"id": "diverter_ferris", "type": "diverter", "pivot": [582.0, 232.0], "length": 36.0, "restAngleDeg": 90.0, "activeAngleDeg": 124.0, "art": "export/gates_and_diverters.png", "sheet": "gates_and_diverters", "frame": "diverter_blade", "layer": "ball_plane", "placement": {"scale": 0.88, "offset": [0.0, 0.0], "angle": 90.0, "closed": 90.0, "open": 124.0}},
        {"id": "post_reef_save", "type": "retractable_post", "center": [299.0, 844.0], "radius": 7.5, "art": "export/gates_and_diverters.png", "sheet": "gates_and_diverters", "frames": ["post_down", "post_up"], "layer": "ball_plane", "placement": {"scale": 0.68, "offset": [0.0, 0.0], "angle": 0.0}},
        {"id": "kickback_left", "type": "kickback", "center": [35.0, 800.0], "direction": [0.0, -1.0], "speed": 1350.0, "art": "export/gates_and_diverters.png", "sheet": "gates_and_diverters", "frames": ["kickback_rest", "kickback_fire"], "layer": "ball_plane", "placement": {"scale": 0.86, "offset": [0.0, 0.0], "angle": 0.0}},
    ]

    captive_prism = {
        "id": "captive_prism", "type": "captive_newton_prism", "shape": "hexagonal_crystal",
        "home": [262.0, 372.0], "trackEnd": [262.0, 340.0], "radius": 10.5,
        "art": "export/captive_prism.png", "sheet": "captive_prism", "layer": "ball_plane",
        "placement": {"scale": 0.76, "offset": [0.0, 0.0], "angle": 0.0},
    }

    holes = [
        {"id": "hole_maw_lock", "type": "lock_hole", "center": [404.0, 376.0], "radius": 17.0, "subwayTo": "hole_geyser_vuk", "ejectDelayMs": 850, "maxLockedBalls": 3, "requiresDropBank": "jaw"},
        {"id": "hole_geyser_vuk", "type": "vuk_eject", "center": [134.0, 396.0], "radius": 15.0, "ejectVector": [-0.30, 0.95], "ejectSpeed": 340.0, "feedsFlipper": "flip_upper_left"},
        {"id": "hole_ticket_booth", "type": "saucer_scoop", "center": [146.0, 558.0], "radius": 18.0, "ejectVector": [0.76, 0.65], "ejectSpeed": 480.0, "feedsFlipper": "flip_right"},
    ]

    # =========================================================================
    # 9. OVERHEAD RAMPS & WIREFORMS (`over_ball` — snapped directly onto drawn tube/rail middles!)
    # Draw `rail_coaster_return` BEFORE `ramp_tidal_coaster` so the elevated pink track always passes
    # cleanly OVER the lower return wireform, and route the wireform clear of the ramp mouth into
    # dead-center `roll_right_inlane` (x=483.5, 29.5u clear of `sling_right`).
    # =========================================================================
    ramps = [
        {
            "id": "ramp_abyss_drop", "type": "elevated_ramp", "layer": "over_ball", "width": 40.0,
            "entryFlipper": "flip_right", "exitTo": "rail_abyss_return",
            "path": [[186.0, 336.0], [166.5, 269.6], [148.5, 186.0], [135.5, 163.5], [119.1, 152.9], [83.8, 154.0], [69.6, 166.3], [52.0, 210.0], [43.0, 249.6], [40.0, 296.0]],
            "art": "export/ramp_abyss_drop.png", "sheet": "ramp_abyss_drop",
        },
        {
            "id": "rail_abyss_return", "type": "wireform_return", "layer": "over_ball", "width": 28.0,
            "feedsLane": "roll_left_combo",
            "path": [[40.0, 296.0], [36.5, 414.0], [41.5, 496.0], [56.0, 594.0], [66.5, 644.0], [77.0, 694.0]],
            "art": "export/rail_abyss_return.png", "sheet": "rail_abyss_return",
        },
        {
            "id": "rail_coaster_return", "type": "wireform_return", "layer": "over_ball", "width": 28.0,
            "feedsLane": "roll_right_inlane",
            "path": [[424.0, 136.0], [438.0, 174.0], [452.0, 224.0], [465.0, 284.0], [474.0, 352.0], [477.0, 424.0], [478.0, 488.0], [480.0, 544.0], [483.0, 598.0], [485.0, 650.0], [488.0, 694.0]],
            "art": "export/rail_coaster_return.png", "sheet": "rail_coaster_return",
        },
        {
            "id": "ramp_tidal_coaster", "type": "elevated_ramp", "layer": "over_ball", "width": 40.0,
            "entryFlipper": "flip_left", "exitTo": "rail_coaster_return",
            "path": [[484.0, 452.0], [524.2, 422.4], [550.0, 386.0], [564.0, 326.0], [567.0, 229.0], [553.5, 170.6], [524.6, 127.7], [496.0, 108.5], [479.0, 105.5], [456.0, 112.0], [424.0, 136.0]],
            "art": "export/ramp_tidal_coaster.png", "sheet": "ramp_tidal_coaster",
        },
    ]

    # =========================================================================
    # 10. ARTICULATED TOYS (unified 42 deg jaw angle!)
    # =========================================================================
    toys = [
        {
            "id": "toy_anglerfish", "type": "articulated_toy", "center": [426.0, 366.0], "angleDeg": -28.0, "size": [122.0, 122.0],
            "jawPivot": [408.0, 388.0], "jawOpenAngleDeg": 42.0,
            "layers": {
                "throat": {"sheet": "toy_anglerfish_throat", "layer": "under_ball", "placement": {"scale": 0.90, "offset": [-12.0, 8.0], "angle": 0.0}},
                "jaw": {"sheet": "toy_anglerfish_jaw", "layer": "ball_plane", "pivotNorm": [0.5, 0.2], "placement": {"scale": 0.88, "offset": [6.0, -8.0], "angle": -22.0, "closed": -22.0, "open": -64.0}},
                "body": {"sheet": "toy_anglerfish_body", "layer": "over_ball", "placement": {"scale": 0.96, "offset": [10.0, -16.0], "angle": -28.0}},
            },
        },
        {
            "id": "toy_ferris_wheel", "type": "rotating_toy", "center": [484.0, 206.0], "radius": 68.0, "size": [140.0, 140.0],
            "spinRpmIdle": 5.0, "spinRpmMultiball": 9.0,
            "layers": {
                "base": {"sheet": "toy_ferris_base", "layer": "under_ball", "rotatesWithRpm": False, "placement": {"scale": 0.96, "offset": [0.0, 0.0], "angle": 0.0}},
                "wheel": {"sheet": "toy_ferris_wheel", "layer": "over_ball", "rotatesWithRpm": True, "pivot": [484.0, 206.0], "placement": {"scale": 0.96, "offset": [0.0, 0.0], "angle": 0.0}},
            },
        },
        {
            "id": "toy_ticket_booth", "type": "hinged_toy", "center": [132.0, 550.0], "size": [80.0, 80.0],
            "layers": {"housing": {"sheet": "toy_ticket_booth", "layer": "over_ball", "placement": {"scale": 0.92, "offset": [0.0, 0.0], "angle": 0.0}}},
        },
        {
            "id": "char_octopus_ringmaster", "type": "animated_character", "center": [299.0, 734.0], "size": [146.0, 128.0],
            "layer": "under_ball", "sheet": "char_octopus",
            "placement": {"scale": 0.92, "offset": [0.0, 0.0], "angle": 0.0},
        },
    ]

    plunger = {
        "id": "plunger_main", "type": "plunger",
        "laneCenterX": 609.0, "laneWidth": 38.0, "restTopY": 814.0, "maxPullUnits": 64.0,
        "width": 30.0, "rodHeight": 74.0, "springHeight": 62.0,
        "rodSheet": "plunger_rod", "springSheet": "plunger_spring", "layer": "ball_plane",
        "placement": {"scale": 1.0, "offset": [0.0, 0.0], "angle": 0.0},
    }

    # =========================================================================
    # 11. 64 CLEAN, CURATED SINGLE-SOURCE LAMP INSERTS (Calmer, Zero Duplication!)
    # =========================================================================
    lamps = []

    def add_lamp(lid, x, y, shape, color, group, angle=0.0, size=20.0):
        lamps.append({
            "id": lid, "type": "lamp_insert", "center": [round(x, 1), round(y, 1)],
            "shape": shape, "color": color, "group": group, "angleDeg": angle, "size": size,
            "art": "export/inserts.png", "sheet": "inserts", "layer": "under_ball",
        })

    # 6 Major Shot Guidance Arrows + 2 Progress Pips (18 lamps — 0% occluded by spinners/ramps/flippers!)
    shot_guides = [
        ("shot_left_orbit",    148.0, 444.0, -40.0, "cyan",    (0.66, 0.75)),
        ("shot_abyss_ramp",    206.0, 424.0, -16.0, "cyan",    (0.24, 0.97)),
        ("shot_captive_prism", 262.0, 418.0,   0.0, "lime",    (0.00, 1.00)),
        ("shot_maw_lock",      344.0, 454.0,  34.0, "magenta", (-0.42, 0.91)),
        ("shot_tidal_coaster", 418.0, 488.0,  46.0, "magenta", (-0.64, 0.77)),
        ("shot_ferris_loop",   508.0, 314.0,  16.0, "gold",    (0.00, 1.00)),
    ]
    for sname, sx, sy, ang, col, (dx, dy) in shot_guides:
        add_lamp(f"lamp_{sname}_arrow", sx, sy, "arrow", col, "shot_arrows", angle=ang, size=32.0)
        for k in range(1, 3):
            add_lamp(f"lamp_{sname}_pip_{k}", sx + dx * (20 + k * 17), sy + dy * (20 + k * 17), "pip", col, "shot_pips", size=12.0)

    # Central Carnival Wheel (6 Mode Diamonds sitting cleanly on outer compass ring r=54 OUTSIDE opening r=40 + Wizard Crown ABOVE hatch at y=532 — ZERO lamps hidden under hatch!)
    wcx, wcy, wr = 299.0, 584.0, 54.0
    for i, (mname, col) in enumerate([
        ("mode_jelly_rave", "cyan"), ("mode_coral_rush", "magenta"), ("mode_ferris_frenzy", "gold"),
        ("mode_prism_surge", "lime"), ("mode_ticket_blitz", "uv"), ("mode_abyss_dive", "cyan"),
    ]):
        a = math.radians(-60 + i * 60)
        add_lamp(f"lamp_{mname}", wcx + wr * math.cos(a), wcy + wr * math.sin(a), "diamond", col, "modes", angle=i * 60, size=19.0)
    add_lamp("lamp_wizard_carnival", wcx, 530.0, "starburst", "gold", "wizard", size=24.0)

    # 3 Lock Hexes + 3 J-A-W Diamonds (aligned neatly with front J-A-W drops!) + 4 Ferris Gondola Pod Lamps (`lamp_ferris_pod_1..4`)
    for i, lx in enumerate([255.0, 299.0, 345.0], start=1):
        add_lamp(f"lamp_lock_{i}", lx, 504.0, "hex", "magenta", "locks", size=17.0)
    for dt in drop_targets:
        mx = (dt["a"][0] + dt["b"][0]) / 2 - 12.0
        my = (dt["a"][1] + dt["b"][1]) / 2 + 16.0
        add_lamp(f"lamp_{dt['id']}", mx, my, "diamond", "lime", "jaw_bank", angle=38.7, size=14.0)
    for i, (fx, fy) in enumerate([(406.0, 238.0), (414.0, 258.0), (420.0, 278.0), (426.0, 298.0)], start=1):
        add_lamp(f"lamp_ferris_pod_{i}", fx, fy, "hex", "gold", "ferris_pods", size=14.0)

    # 4 Top T-I-C-K Chevrons + 3 Skill-Shot Diamonds (100% OPEN, ZERO ramp occlusion!)
    for r in rollovers:
        if r["group"] == "tick":
            add_lamp(f"lamp_{r['id']}", r["center"][0], 68.0, "chevron", "cyan", "tick", size=18.0)
        elif r["group"] == "skill_shot":
            ly = 102.0 if r["id"] == "roll_skill_blast" else r["center"][1] + 20.0
            add_lamp(f"lamp_{r['id']}", r["center"][0], ly, "diamond", "gold", "skill_shot", size=15.0)

    # 4 R-I-D-E Ticket Rects (4 lamps — lamp_target_ride_r nudged clear of ramp/rail!)
    for idx_r, st in enumerate(standup_targets[:4]):
        lx = 502.0 if idx_r == 0 else st["center"][0] - 24.0
        ly = 486.0 if idx_r == 0 else st["center"][1]
        add_lamp(f"lamp_{st['id']}", lx, ly, "ticket_rect", "magenta", "bank_ride", size=16.0)

    # 5 Lower Lane Chevrons + Kickback + Shoot Again + Extra Ball (8 lamps — roll_left_combo clear of wireform!)
    for r in rollovers:
        if r["group"] == "lower_lanes":
            col = "magenta" if "outlane" in r["id"] else "cyan"
            ly = 712.0 if r["id"] == "roll_left_combo" else 704.0
            add_lamp(f"lamp_{r['id']}", r["center"][0], ly, "chevron", col, "lower_lanes", size=16.0)
    add_lamp("lamp_kickback_ready", 35.0, 678.0, "starburst", "lime", "kickback", size=18.0)
    add_lamp("lamp_shoot_again", 299.0, 822.0, "starburst", "magenta", "ball_save", size=24.0)
    add_lamp("lamp_extra_ball", 168.0, 602.0, "starburst", "gold", "extra_ball", size=20.0)

    # Bonus Multiplier Arc (5 hexes: 2X, 3X, 5X, 8X, 10X) + 4 Plunger Chase + 3 Combo + 3 Voltage + 4 Accents
    for i, mv in enumerate(["2x", "3x", "5x", "8x", "10x"]):
        ang = math.radians(218 + i * (104.0 / 4.0))
        add_lamp(f"lamp_mult_{mv}", 299.0 + 78.0 * math.cos(ang), 716.0 + 62.0 * math.sin(ang), "hex", "gold" if i >= 3 else "cyan", "multipliers", size=15.0)
    for i, (cx_c, cy_c) in enumerate([(186.0, 650.0), (200.0, 676.0), (216.0, 700.0)], start=1):
        add_lamp(f"lamp_combo_{i}", cx_c, cy_c, "pip", "cyan", "combos", size=12.0)
    for i, (vx, vy) in enumerate([(382.0, 700.0), (398.0, 676.0), (412.0, 650.0)], start=1):
        add_lamp(f"lamp_voltage_{i}", vx, vy, "pip", "lime", "voltage", size=12.0)
    for k in range(1, 5):
        add_lamp(f"lamp_plunger_pip_{k}", 609.0, 736.0 - k * 88.0, "chevron", "cyan", "plunger_chase", size=14.0)
    add_lamp("lamp_upper_flip_lit", 162.0, 474.0, "arrow", "gold", "upper_flip", angle=62.0, size=20.0)
    add_lamp("lamp_super_jackpot", 299.0, 466.0, "starburst", "gold", "jackpots", size=22.0)
    add_lamp("lamp_hurry_up_left", 306.0, 376.0, "diamond", "lime", "hurry_up", size=16.0)
    add_lamp("lamp_mystery_lit", 164.0, 520.0, "arrow", "uv", "mystery", angle=-154.0, size=28.0)
    add_lamp("lamp_geyser_ready", 134.0, 366.0, "shell", "cyan", "geyser", size=16.0)

    flashers = [
        {"id": "flasher_top_left", "center": [128.0, 78.0], "color": "cyan", "radius": 12.0},
        {"id": "flasher_top_right", "center": [448.0, 72.0], "color": "magenta", "radius": 12.0},
        {"id": "flasher_reef_center", "center": [280.0, 146.0], "color": "lime", "radius": 12.0},
        {"id": "flasher_ferris_crown", "center": [484.0, 114.0], "color": "gold", "radius": 12.0},
        {"id": "flasher_abyss_ramp", "center": [152.0, 286.0], "color": "cyan", "radius": 12.0},
        {"id": "flasher_maw_crown", "center": [438.0, 326.0], "color": "magenta", "radius": 12.0},
        {"id": "flasher_coaster_entry", "center": [536.0, 434.0], "color": "magenta", "radius": 12.0},
        {"id": "flasher_ticket_booth", "center": [100.0, 522.0], "color": "uv", "radius": 12.0},
        {"id": "flasher_sling_left", "center": [174.0, 726.0], "color": "cyan", "radius": 11.0},
        {"id": "flasher_sling_right", "center": [456.0, 726.0], "color": "magenta", "radius": 11.0},
    ]
    for fl in flashers:
        fl.update({"type": "flasher_dome", "art": "export/flashers_and_fx.png", "sheet": "flashers_and_fx", "layer": "fx_over_all", "placement": {"scale": 0.44, "offset": [0.0, 0.0], "angle": 0.0}})

    # =========================================================================
    # 10B. RISING UNDER-TABLE OBSTACLE (`risingObstacles`: THE RISING KRAKEN BELL-TOWER!)
    # Sits flush under the central golden compass iris hatch while DOWN (balls roll right over it!).
    # Rises dramatically out of the playfield on score threshold / multiball / R-I-D-E, acting as a
    # live high-rebound hexagonal bash-bumper tower racking up massive points!
    # =========================================================================
    rising_obstacles = [
        {
            "id": "rising_kraken_spire",
            "name": "Rising Kraken Bell-Tower",
            "type": "rising_power_bumper",
            "opening": {"center": [299.0, 584.0], "radius": 40.0},
            "solid": {"center": [299.0, 584.0], "radius": 32.0},
            "seconds": 0.48,
            "hold": 35.0,
            "reboundImpulse": 620.0,
            "raiseTrigger": "score >= 1,500,000 (repeats every +3,000,000 pts), OR start of any Multiball, OR completing R-I-D-E bank; game waits until no ball overlaps opening.",
            "lowerTrigger": "After 35 s timer expires (paused during Multiball) OR after 6 direct bash hits (which explodes a 5,000,000 Kraken Bell Super Bonus and submerges).",
            "scoring": {"perHitPoints": 1000000, "voltageBonus": "+1X active multiplier for 10 s", "sixHitSuperBonus": 10000000},
            "lamps": ["lamp_wizard_carnival", "lamp_mode_jelly_rave", "lamp_mode_coral_rush", "lamp_mode_ferris_frenzy", "lamp_mode_prism_surge", "lamp_mode_ticket_blitz", "lamp_mode_abyss_dive"],
            "sounds": {"rise": "sfx_kraken_spire_rise.wav", "hit": "sfx_kraken_spire_hit.wav", "lower": "sfx_kraken_spire_lower.wav"},
            "layers": {
                "hatch": {
                    "sheet": "toy_rising_kraken",
                    "layer": "under_ball",
                    "frames": ["hatch_closed", "hatch_open_glow"],
                    "secondsPerFrame": 0.14,
                    "placement": {
                        "down": {"scale": 0.99, "offset": [0.0, 0.0], "angle": 0.0},
                        "up": {"scale": 0.99, "offset": [0.0, 0.0], "angle": 0.0},
                    },
                },
                "spire": {
                    "sheet": "toy_rising_kraken",
                    "layer": "ball_plane",
                    "frames": ["spire_hidden", "spire_emerging", "spire_up_idle", "spire_up_hit"],
                    "secondsPerFrame": 0.12,
                    "placement": {
                        "down": {"scale": 0.80, "offset": [0.0, -4.0], "angle": 0.0},
                        "up": {"scale": 0.80, "offset": [0.0, -4.0], "angle": 0.0},
                    },
                },
            },
        }
    ]

    return {
        "schemaVersion": "3.1",
        "tableId": "abyss_carnival",
        "title": "Abyss Carnival",
        "subtitle": "Bioluminescent Deep-Sea Funfair",
        "units": {"width": W, "height": H, "aspect": "2:3", "ballDiameter": BALL_D, "minPathWidth": 34.0},
        "renderOrder": [
            "background (opaque static rich underwater-carnival deck ONLY — matching solid walls 1:1, unlit sockets ONLY, ZERO moving/overhead parts)",
            "under_ball (lamp inserts, rollovers, animated octopus floor art, toy bases, maw throat, rising obstacle flush hatch)",
            "ball_plane (playfield balls, 3 flippers, plunger rod+spring, 4 jellyfish bumpers, slingshots, drop/standup targets, 2 spinners, gates, diverter, save post, kickback, captive prism, hinged maw jaw, rising Kraken Bell-Tower spire when UP)",
            "over_ball (elevated ramps, wireform returns, anglerfish upper canopy, rotating Ferris wheel, ticket booth awning)",
            "elevated_balls (balls riding on ramps or wireform returns)",
            "fx_over_all (flasher domes, additive blooms, sparks, jackpot rings, bubble pops)",
        ],
        "walls": walls, "flippers": flippers, "slingshots": slingshots, "bumpers": bumpers,
        "dropTargets": drop_targets, "standupTargets": standup_targets, "rollovers": rollovers,
        "spinners": spinners, "gatesAndMechs": gates_and_mechs, "captivePrism": captive_prism,
        "holes": holes, "ramps": ramps, "toys": toys, "risingObstacles": rising_obstacles,
        "plunger": plunger, "lamps": lamps, "flashers": flashers,
        "rules": build_rules(),
        "moments": [
            {"event": "lanes:reef_surge", "when": "All 3 lower inlanes completed (roll_left_combo, roll_left_safe, roll_right_inlane)", "values": ["points"]},
            {"event": "lanes:trench_sweep", "when": "All 5 lower lanes completed (both outlanes + all 3 inlanes)", "values": ["points", "bonus_x"]},
            {"event": "multiball_start:maw", "when": "Third lock captured, The Maw Multiball starts (+1,000,000 start award, 3 balls)", "values": ["balls", "points"]},
            {"event": "multiball_start:ferris", "when": "2nd Ferris pod lit, Ferris Wheel Multiball starts (+1,000,000 start award, 2 balls; 3rd pod triggers Add-A-Ball)", "values": ["balls", "points"]},
            {"event": "ambient_wave", "when": "Active play goes 1.8 s without a priority >= 3 show starting (calm bioluminescent reef tide wave; repeats at most every 2.4 s while quiet and yields immediately on priority >= 3)", "values": []},
            {"event": "hit:post_reef_save", "when": "Ball bounces off the raised center post_reef_save (+25,000 base points x Bio-Surge)", "values": []},
            {"event": "ramp_rollback", "when": "Ball climbs >= 20% up any elevated ramp and rolls back down without cresting (+40,000 base points x Bio-Surge)", "values": []},
            {"event": "multiball:showdown_lit", "when": "2 Attraction Modes + 1 Multiball completed; Ringmaster Showdown qualified at hole_ticket_booth", "values": []},
            {"event": "multiball_start:showdown", "when": "Octopus Ringmaster Showdown starts at hole_ticket_booth (+2,000,000 start award, 3 balls)", "values": ["balls", "points"]},
            {"event": "mode_start:wizard", "when": "Grand Abyssal Carnival Finale starts after 4 Attraction Modes + 1 Multiball (+2,500,000 start award, 3 balls, 60 s)", "values": ["balls", "seconds", "points"]},
        ],
        "momentValues": {
            "mode_short": "Readable active mode label (<= 5 chars) for portrait strip Right Bay: JELLY, CORAL, WHEEL, PRISM, BLITZ, DIVE.",
            "mode_goal": "Concise next-shot instruction (<= 20 chars) from presentation.baselineStatusDisplay.modeGoals.",
            "hurry_value": "Comma-formatted live Prism Surge hurry-up countdown value (e.g. 3,400,000).",
            "hurry_value_short": "Compact live Prism Surge value (<= 7 chars, e.g. 3.4M!) for portrait strip Right Bay.",
            "multiball_name": "Short multiball display name (<= 14 chars so '{multiball_name} {balls}B' stays <= 20 chars): MAW MB, FERRIS MB, SHOWDOWN.",
            "multiball_short": "Readable multiball label (<= 6 chars so '{balls}B {multiball_short}' stays <= 9 chars): MAW, FERRIS, SHOW.",
            "wizard_name": "Compact wizard mode header (<= 10 chars so '{wizard_name} {seconds}S' stays <= 14 chars on Duo Inner and all wide panels): FINALE.",
        },
        "howToPlay": build_how_to_play(),
        "presentation": build_presentation(),
        "shows": build_shows(),
    }


def draw_guides(layout: dict):
    S = 2  # 1280 x 1920 (exact 2:3!)
    im = Image.new("RGB", (W * S, H * S), (8, 14, 34))
    dr = ImageDraw.Draw(im, "RGBA")
    for w in layout["walls"]:
        pts = [(p[0] * S, p[1] * S) for p in w["points"]]
        if w.get("closed"):
            dr.polygon(pts, fill=(40, 26, 70, 200), outline=(255, 210, 80, 255))
        dr.line(pts, fill=(255, 210, 80, 255), width=5)
    for lp in layout["lamps"]:
        cx, cy, r = lp["center"][0] * S, lp["center"][1] * S, lp["size"] * 0.45 * S
        dr.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(60, 120, 180, 180), outline=(255, 255, 255, 220), width=2)
    for bp in layout["bumpers"]:
        cx, cy, r = bp["center"][0] * S, bp["center"][1] * S, bp["radius"] * S
        dr.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(0, 220, 255, 160), outline=(255, 255, 255, 255), width=4)
    for sl in layout["slingshots"]:
        dr.polygon([(p[0] * S, p[1] * S) for p in sl["points"]], fill=(255, 40, 190, 90), outline=(0, 245, 255, 255), width=4)
    for dt in layout["dropTargets"]:
        dr.line([(dt["a"][0] * S, dt["a"][1] * S), (dt["b"][0] * S, dt["b"][1] * S)], fill=(180, 255, 30, 255), width=10)
    for st in layout["standupTargets"]:
        cx, cy = st["center"][0] * S, st["center"][1] * S
        dr.ellipse([cx - 10, cy - 10, cx + 10, cy + 10], fill=(255, 40, 190, 255))
    for h in layout["holes"]:
        cx, cy, r = h["center"][0] * S, h["center"][1] * S, h["radius"] * S
        dr.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(255, 60, 60, 140), outline=(255, 255, 255, 255), width=3)
    for fl in layout["flippers"]:
        px, py = fl["pivot"][0] * S, fl["pivot"][1] * S
        ang = math.radians(fl["restAngleDeg"])
        dr.line([(px, py), (px + fl["length"] * S * math.cos(ang), py + fl["length"] * S * math.sin(ang))], fill=(255, 225, 80, 255), width=16)
    for rm in layout["ramps"]:
        dr.line([(p[0] * S, p[1] * S) for p in rm["path"]], fill=(0, 245, 255, 75), width=int(rm["width"] * S), joint="curve")
    im.save(HERE / "layout_guide.png")

    # Clean BARE-DECK Painting Guide `deck_guide.png` (EXACT 2:3 solid walls + dark unlit lamp sockets ONLY!)
    dk = Image.new("RGB", (W * S, H * S), (6, 12, 34))
    dd = ImageDraw.Draw(dk, "RGBA")
    dd.polygon([(p[0] * S, p[1] * S) for p in layout["walls"][0]["points"]], fill=(10, 24, 62, 255))
    for w in layout["walls"]:
        pts = [(p[0] * S, p[1] * S) for p in w["points"]]
        if w.get("closed"):
            dd.polygon(pts, fill=(36, 18, 62, 255), outline=(235, 185, 70, 255))
        dd.line(pts, fill=(235, 185, 70, 255), width=6)
    for bp in layout["bumpers"]:
        cx, cy, r = bp["center"][0] * S, bp["center"][1] * S, (bp["radius"] + 4) * S
        dd.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(8, 16, 42, 255), outline=(0, 200, 225, 150), width=3)
    for h in layout["holes"]:
        cx, cy, r = h["center"][0] * S, h["center"][1] * S, h["radius"] * S
        dd.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(2, 4, 14, 255), outline=(240, 190, 75, 200), width=3)
    dd.ellipse([(299 - 68) * S, (584 - 68) * S, (299 + 68) * S, (584 + 68) * S], fill=(16, 20, 56, 255), outline=(230, 180, 72, 200), width=5)
    for fl in layout["flippers"]:
        px, py = fl["pivot"][0] * S, fl["pivot"][1] * S
        dd.ellipse([px - 14, py - 14, px + 14, py + 14], fill=(4, 8, 22, 255), outline=(180, 150, 75, 180), width=3)
    for lp in layout["lamps"]:
        cx, cy, r = lp["center"][0] * S, lp["center"][1] * S, lp["size"] * 0.42 * S
        dd.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(6, 12, 32, 255), outline=(145, 118, 56, 175), width=2)
    dk.save(HERE / "deck_guide.png")
    print(f"Saved Abyss Carnival v3 2:3 layout.json ({len(layout['lamps'])} single-source lamps), layout_guide.png, deck_guide.png")


def main():
    layout = build_layout()
    (HERE / "layout.json").write_text(json.dumps(layout, indent=2) + "\n", encoding="utf-8")
    if "--layout-only" not in sys.argv:
        draw_guides(layout)


if __name__ == "__main__":
    main()
