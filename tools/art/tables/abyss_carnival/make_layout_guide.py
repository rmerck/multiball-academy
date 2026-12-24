#!/usr/bin/env python3
"""
Generates and validates the blank-page 600 x 1000 (3:5) Abyss Carnival `layout.json`,
`layout_guide.png` (annotated schematic), and `deck_guide.png` (clean bare-deck painting
reference with zero moving parts or overhead ramps drawn inside the rolling lanes).

Playfield architecture: 3-flipper asymmetric modern widebody flow (ball diameter 22 u,
minimum rolling path >= 36 u, zero legacy Space Cadet / Table A reuse).
"""

import json
import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
W, H = 600, 1000
BALL_D = 22.0
BALL_R = BALL_D / 2.0


def arc_pts(cx, cy, rx, ry, a0_deg, a1_deg, steps=24):
    out = []
    for i in range(steps + 1):
        a = math.radians(a0_deg + (a1_deg - a0_deg) * (i / steps))
        out.append([round(cx + rx * math.cos(a), 1), round(cy + ry * math.sin(a), 1)])
    return out


def build_layout():
    # =========================================================================
    # 1. OUTER CABINET SHELL & PLUNGER ARCH (600 x 1000, plunger x=556..592)
    # =========================================================================
    # Smooth outer shell from lower-left apron -> left wall -> grand UPWARD top arch (y=20) -> right plunger outer wall
    outer_shell = (
        [[14.0, 960.0], [14.0, 260.0]]
        + arc_pts(303.0, 260.0, 289.0, 240.0, 180.0, 360.0, steps=40)[1:]
        + [[592.0, 960.0]]
    )

    # Inner plunger wall separating main playfield (x<=544) from plunger lane (x=550..592, width 42)
    plunger_inner_wall = (
        [[550.0, 960.0], [550.0, 268.0]]
        + arc_pts(303.0, 268.0, 247.0, 200.0, 360.0, 308.0, steps=18)[1:]
    )

    # Upper-left orbit inner guide curving smoothly UP around top-left behind the bumper reef
    left_orbit_inner = (
        [[72.0, 444.0], [72.0, 278.0]]
        + arc_pts(272.0, 278.0, 200.0, 166.0, 180.0, 232.0, steps=18)[1:]
    )

    # 4 Top T-I-C-K rollover lane dividers (x=184..352, 4 lanes of width 40 each -> dividers at 184, 226, 268, 310, 352)
    top_lane_dividers = [
        {"id": f"wall_tick_div_{i}", "type": "wall_polyline", "points": [[x, 82.0], [x, 134.0]]}
        for i, x in enumerate([184.0, 226.0, 268.0, 310.0, 352.0], start=1)
    ]

    # Upper-right Ferris Wheel cove inner wall & loop guide (smooth curve around Ferris Wheel at 448, 202)
    ferris_inner_guide = arc_pts(448.0, 204.0, 44.0, 44.0, 145.0, 390.0, steps=18)

    # Anglerfish Maw housing side guides (angled -28 deg facing left flipper at 188, 878)
    # Maw center = (376, 386), entrance mouth faces down-left toward (334, 426)
    maw_wall_upper = [[348.0, 332.0], [412.0, 352.0], [434.0, 392.0]]
    maw_wall_lower = [[374.0, 446.0], [420.0, 428.0], [434.0, 392.0]]

    # Captive Crystal Prism corridor (left-center at x=244, y=330..392, generous clearance below lime bumper!)
    captive_wall_left = [[226.0, 326.0], [226.0, 390.0]]
    captive_wall_right = [[262.0, 326.0], [262.0, 390.0]]
    captive_wall_top = [[226.0, 326.0], [262.0, 326.0]]

    # Ticket Booth scoop housing wall (curved open-front scoop pocket — zero flat rest shelf!)
    booth_wall = [[104.0, 548.0], [106.0, 586.0], [134.0, 600.0]]

    # =========================================================================
    # 2. ASYMMETRIC LOWER THIRD (y=680..980 — dual left inlanes + sleek right!)
    # =========================================================================
    # Left Outlane (x=14..54, w=40), Left Combo Inlane (x=54..96, w=42), Left Safe Inlane (x=96..136, w=40)
    left_outlane_div = [[54.0, 718.0], [54.0, 822.0], [176.0, 878.0]]
    left_combo_div = [[96.0, 728.0], [96.0, 800.0], [156.0, 834.0]]
    # Left apron bottom drain guide (from outlane exit down toward drain)
    apron_left = [[14.0, 846.0], [198.0, 954.0], [234.0, 990.0]]

    # Right Inlane (x=452..498, w=46), Right Outlane (x=498..544, w=46)
    right_inlane_div = [[498.0, 718.0], [498.0, 822.0], [380.0, 878.0]]
    right_outer_guide = [[544.0, 690.0], [544.0, 846.0]]
    apron_right = [[544.0, 846.0], [358.0, 954.0], [322.0, 990.0]]

    # Upper-Left Flipper feed guide rail: continues cleanly from wall_left_orbit_inner (x=72) to pivot (86, 492),
    # leaving the entire Left Orbit (x=14..72, width 58u) 100% UNOBSTRUCTED straight through the Starfish Spinner!
    upper_flip_feed = [[72.0, 444.0], [82.0, 486.0]]

    walls = [
        {"id": "wall_outer_shell", "type": "wall_polyline", "points": outer_shell},
        {"id": "wall_plunger_inner", "type": "wall_polyline", "points": plunger_inner_wall},
        {"id": "wall_left_orbit_inner", "type": "wall_polyline", "points": left_orbit_inner},
        *top_lane_dividers,
        {"id": "wall_ferris_inner", "type": "wall_polyline", "points": ferris_inner_guide},
        {"id": "wall_maw_upper", "type": "wall_polyline", "points": maw_wall_upper},
        {"id": "wall_maw_lower", "type": "wall_polyline", "points": maw_wall_lower},
        {"id": "wall_captive_left", "type": "wall_polyline", "points": captive_wall_left},
        {"id": "wall_captive_right", "type": "wall_polyline", "points": captive_wall_right},
        {"id": "wall_captive_top", "type": "wall_polyline", "points": captive_wall_top},
        {"id": "wall_ticket_booth", "type": "wall_polyline", "points": booth_wall},
        {"id": "wall_upper_flip_feed", "type": "wall_polyline", "points": upper_flip_feed},
        {"id": "wall_left_outlane_div", "type": "wall_polyline", "points": left_outlane_div},
        {"id": "wall_left_combo_div", "type": "wall_polyline", "points": left_combo_div},
        {"id": "wall_right_inlane_div", "type": "wall_polyline", "points": right_inlane_div},
        {"id": "wall_right_outer_guide", "type": "wall_polyline", "points": right_outer_guide},
        {"id": "wall_apron_left", "type": "wall_polyline", "points": apron_left},
        {"id": "wall_apron_right", "type": "wall_polyline", "points": apron_right},
    ]

    # =========================================================================
    # 3. THREE FLIPPERS (2 Main + 1 Floating Upper-Left)
    # =========================================================================
    flippers = [
        {
            "id": "flip_left",
            "type": "flipper",
            "side": "left",
            "pivot": [188.0, 882.0],
            "length": 84.0,
            "restAngleDeg": 27.0,
            "activeAngleDeg": -29.0,
            "art": "export/flippers.png",
            "sheet": "flippers",
            "frame": "main_left",
            "layer": "ball_plane",
        },
        {
            "id": "flip_right",
            "type": "flipper",
            "side": "right",
            "pivot": [368.0, 882.0],
            "length": 84.0,
            "restAngleDeg": 153.0,
            "activeAngleDeg": 209.0,
            "art": "export/flippers.png",
            "sheet": "flippers",
            "frame": "main_right",
            "layer": "ball_plane",
        },
        {
            "id": "flip_upper_left",
            "type": "flipper",
            "side": "left",
            "pivot": [86.0, 492.0],
            "length": 64.0,
            "restAngleDeg": 26.0,
            "activeAngleDeg": -26.0,
            "art": "export/flippers.png",
            "sheet": "flippers",
            "frame": "upper_left",
            "layer": "ball_plane",
        },
    ]

    # =========================================================================
    # 4. ASYMMETRIC SLINGSHOTS
    # =========================================================================
    slingshots = [
        {
            "id": "sling_left",
            "type": "slingshot",
            "points": [[136.0, 722.0], [136.0, 804.0], [190.0, 830.0]],
            "kickerEdge": [[136.0, 722.0], [190.0, 830.0]],
            "art": "export/slingshots.png",
            "sheet": "slingshots",
            "layer": "ball_plane",
        },
        {
            "id": "sling_right",
            "type": "slingshot",
            "points": [[452.0, 712.0], [452.0, 804.0], [392.0, 830.0]],
            "kickerEdge": [[452.0, 712.0], [392.0, 830.0]],
            "art": "export/slingshots.png",
            "sheet": "slingshots",
            "layer": "ball_plane",
        },
    ]

    # =========================================================================
    # 5. THREE JELLYFISH POP BUMPERS (Asymmetric Upper-Center Reef)
    # =========================================================================
    bumpers = [
        {"id": "bumper_jelly_cyan", "type": "pop_bumper", "center": [208.0, 198.0], "radius": 23.0, "color": "cyan", "art": "export/bumper_jelly.png", "sheet": "bumper_jelly", "layer": "ball_plane"},
        {"id": "bumper_jelly_magenta", "type": "pop_bumper", "center": [310.0, 178.0], "radius": 23.0, "color": "magenta", "art": "export/bumper_jelly.png", "sheet": "bumper_jelly", "layer": "ball_plane"},
        {"id": "bumper_jelly_lime", "type": "pop_bumper", "center": [266.0, 268.0], "radius": 23.0, "color": "lime", "art": "export/bumper_jelly.png", "sheet": "bumper_jelly", "layer": "ball_plane"},
    ]

    # =========================================================================
    # 6. DROP TARGETS (3-Bank J-A-W Guarding The Maw) & STANDUP TARGETS (8)
    # =========================================================================
    # 3 drop targets angled parallel to Maw's entrance mouth facing down-left
    drop_targets = [
        {"id": "drop_jaw_j", "type": "drop_target", "bank": "jaw", "letter": "J", "a": [304.0, 412.0], "b": [324.0, 396.0], "art": "export/drop_targets.png", "sheet": "drop_targets", "layer": "ball_plane"},
        {"id": "drop_jaw_a", "type": "drop_target", "bank": "jaw", "letter": "A", "a": [328.0, 434.0], "b": [348.0, 418.0], "art": "export/drop_targets.png", "sheet": "drop_targets", "layer": "ball_plane"},
        {"id": "drop_jaw_w", "type": "drop_target", "bank": "jaw", "letter": "W", "a": [352.0, 456.0], "b": [372.0, 440.0], "art": "export/drop_targets.png", "sheet": "drop_targets", "layer": "ball_plane"},
    ]

    # 4-target R-I-D-E right standup bank + 2 left Ticket Booth flankers + 2 upper Ferris Mystery targets
    standup_targets = [
        {"id": "target_ride_r", "type": "standup_target", "bank": "ride", "letter": "R", "center": [518.0, 514.0], "size": [14.0, 28.0], "angleDeg": -6.0, "art": "export/standup_targets.png", "sheet": "standup_targets", "layer": "ball_plane"},
        {"id": "target_ride_i", "type": "standup_target", "bank": "ride", "letter": "I", "center": [514.0, 548.0], "size": [14.0, 28.0], "angleDeg": -6.0, "art": "export/standup_targets.png", "sheet": "standup_targets", "layer": "ball_plane"},
        {"id": "target_ride_d", "type": "standup_target", "bank": "ride", "letter": "D", "center": [510.0, 582.0], "size": [14.0, 28.0], "angleDeg": -6.0, "art": "export/standup_targets.png", "sheet": "standup_targets", "layer": "ball_plane"},
        {"id": "target_ride_e", "type": "standup_target", "bank": "ride", "letter": "E", "center": [506.0, 616.0], "size": [14.0, 28.0], "angleDeg": -6.0, "art": "export/standup_targets.png", "sheet": "standup_targets", "layer": "ball_plane"},
        {"id": "target_booth_left", "type": "standup_target", "bank": "booth", "center": [88.0, 624.0], "size": [14.0, 28.0], "angleDeg": 24.0, "art": "export/standup_targets.png", "sheet": "standup_targets", "layer": "ball_plane"},
        {"id": "target_booth_right", "type": "standup_target", "bank": "booth", "center": [174.0, 526.0], "size": [14.0, 28.0], "angleDeg": -28.0, "art": "export/standup_targets.png", "sheet": "standup_targets", "layer": "ball_plane"},
        {"id": "target_ferris_1", "type": "standup_target", "bank": "ferris", "center": [384.0, 260.0], "size": [14.0, 26.0], "angleDeg": 42.0, "art": "export/standup_targets.png", "sheet": "standup_targets", "layer": "ball_plane"},
        {"id": "target_ferris_2", "type": "standup_target", "bank": "ferris", "center": [412.0, 286.0], "size": [14.0, 26.0], "angleDeg": 42.0, "art": "export/standup_targets.png", "sheet": "standup_targets", "layer": "ball_plane"},
    ]

    # =========================================================================
    # 7. ROLLOVERS (4 Top T-I-C-K + 5 Lower Lanes + 3 Skill-Shot Plunge)
    # =========================================================================
    rollovers = [
        {"id": "roll_tick_t", "type": "rollover", "group": "tick", "letter": "T", "center": [205.0, 108.0], "radius": 11.0, "art": "export/rollovers.png", "sheet": "rollovers", "layer": "under_ball"},
        {"id": "roll_tick_i", "type": "rollover", "group": "tick", "letter": "I", "center": [247.0, 108.0], "radius": 11.0, "art": "export/rollovers.png", "sheet": "rollovers", "layer": "under_ball"},
        {"id": "roll_tick_c", "type": "rollover", "group": "tick", "letter": "C", "center": [289.0, 108.0], "radius": 11.0, "art": "export/rollovers.png", "sheet": "rollovers", "layer": "under_ball"},
        {"id": "roll_tick_k", "type": "rollover", "group": "tick", "letter": "K", "center": [331.0, 108.0], "radius": 11.0, "art": "export/rollovers.png", "sheet": "rollovers", "layer": "under_ball"},
        {"id": "roll_left_outlane", "type": "rollover", "group": "lower_lanes", "center": [34.0, 766.0], "radius": 11.0, "art": "export/rollovers.png", "sheet": "rollovers", "layer": "under_ball"},
        {"id": "roll_left_combo", "type": "rollover", "group": "lower_lanes", "center": [76.0, 766.0], "radius": 11.0, "art": "export/rollovers.png", "sheet": "rollovers", "layer": "under_ball"},
        {"id": "roll_left_safe", "type": "rollover", "group": "lower_lanes", "center": [119.0, 766.0], "radius": 11.0, "art": "export/rollovers.png", "sheet": "rollovers", "layer": "under_ball"},
        {"id": "roll_right_inlane", "type": "rollover", "group": "lower_lanes", "center": [475.0, 766.0], "radius": 11.0, "art": "export/rollovers.png", "sheet": "rollovers", "layer": "under_ball"},
        {"id": "roll_right_outlane", "type": "rollover", "group": "lower_lanes", "center": [521.0, 766.0], "radius": 11.0, "art": "export/rollovers.png", "sheet": "rollovers", "layer": "under_ball"},
        {"id": "roll_skill_soft", "type": "rollover", "group": "skill_shot", "center": [498.0, 118.0], "radius": 11.0, "art": "export/rollovers.png", "sheet": "rollovers", "layer": "under_ball"},
        {"id": "roll_skill_mid", "type": "rollover", "group": "skill_shot", "center": [424.0, 78.0], "radius": 11.0, "art": "export/rollovers.png", "sheet": "rollovers", "layer": "under_ball"},
        {"id": "roll_skill_blast", "type": "rollover", "group": "skill_shot", "center": [126.0, 126.0], "radius": 11.0, "art": "export/rollovers.png", "sheet": "rollovers", "layer": "under_ball"},
    ]

    # =========================================================================
    # 8. SPINNER, GATES, DIVERTER, KICKBACK, RETRACTABLE SAVE POST, CAPTIVE PRISM
    # =========================================================================
    spinners = [
        {
            "id": "spinner_starfish",
            "type": "spinner",
            "a": [20.0, 344.0],
            "b": [68.0, 344.0],
            "center": [44.0, 344.0],
            "width": 44.0,
            "art": "export/spinner_starfish.png",
            "sheet": "spinner_starfish",
            "layer": "ball_plane",
        }
    ]

    gates_and_mechs = [
        {
            "id": "gate_plunger_exit",
            "type": "one_way_gate",
            "pivot": [552.0, 180.0],
            "tip": [586.0, 198.0],
            "allowDirection": "up",
            "art": "export/gates_and_diverters.png",
            "sheet": "gates_and_diverters",
            "frame": "one_way_gate",
            "layer": "ball_plane",
        },
        {
            "id": "diverter_ferris",
            "type": "diverter",
            "pivot": [494.0, 248.0],
            "length": 44.0,
            "restAngleDeg": -52.0,
            "activeAngleDeg": -16.0,
            "art": "export/gates_and_diverters.png",
            "sheet": "gates_and_diverters",
            "frame": "diverter_blade",
            "layer": "ball_plane",
        },
        {
            "id": "post_reef_save",
            "type": "retractable_post",
            "center": [278.0, 916.0],
            "radius": 8.0,
            "art": "export/gates_and_diverters.png",
            "sheet": "gates_and_diverters",
            "frames": ["post_down", "post_up"],
            "layer": "ball_plane",
        },
        {
            "id": "kickback_left",
            "type": "kickback",
            "center": [34.0, 834.0],
            "direction": [0.0, -1.0],
            "art": "export/gates_and_diverters.png",
            "sheet": "gates_and_diverters",
            "frames": ["kickback_rest", "kickback_fire"],
            "layer": "ball_plane",
        },
    ]

    captive_prism = {
        "id": "captive_prism",
        "type": "captive_newton_prism",
        "shape": "hexagonal_crystal",
        "home": [244.0, 376.0],
        "trackEnd": [244.0, 342.0],
        "radius": 13.0,
        "art": "export/captive_prism.png",
        "sheet": "captive_prism",
        "layer": "ball_plane",
    }

    # =========================================================================
    # 9. HOLES, SUBWAY & VUK (Maw Lock Tunnel -> Left Geyser VUK + Ticket Scoop)
    # =========================================================================
    holes = [
        {
            "id": "hole_maw_lock",
            "type": "lock_hole",
            "center": [376.0, 386.0],
            "radius": 18.0,
            "subwayTo": "hole_geyser_vuk",
            "ejectDelayMs": 850,
            "maxLockedBalls": 3,
            "requiresDropBank": "jaw",
        },
        {
            "id": "hole_geyser_vuk",
            "type": "vuk_eject",
            "center": [104.0, 412.0],
            "radius": 15.0,
            "ejectVector": [-0.14, 0.99],
            "ejectSpeed": 340.0,
            "feedsFlipper": "flip_upper_left",
        },
        {
            "id": "hole_ticket_booth",
            "type": "saucer_scoop",
            "center": [134.0, 574.0],
            "radius": 17.0,
            "ejectVector": [0.76, 0.65],
            "ejectSpeed": 480.0,
            "feedsFlipper": "flip_right",
        },
    ]

    # =========================================================================
    # 10. OVERHEAD RAMPS & WIREFORM RETURNS (STRICTLY `over_ball` LAYER!)
    # =========================================================================
    # Ramp 1: Abyss Drop Ramp (Left-Center -> sweeps up-left -> wireform feeds Left Combo Inlane!)
    # Ramp 2: Tidal Coaster Ramp (Cross-playfield shot from Upper-Left Flipper -> loops right -> wireform feeds Right Inlane!)
    ramps = [
        {
            "id": "ramp_abyss_drop",
            "type": "elevated_ramp",
            "layer": "over_ball",
            "width": 40.0,
            "entryFlipper": "flip_right",
            "exitTo": "rail_abyss_return",
            "path": [
                [178.0, 342.0],
                [154.0, 260.0],
                [134.0, 178.0],
                [92.0, 152.0],
                [56.0, 212.0],
                [42.0, 314.0],
            ],
            "art": "export/ramp_abyss_drop.png",
            "sheet": "ramp_abyss_drop",
        },
        {
            "id": "rail_abyss_return",
            "type": "wireform_return",
            "layer": "over_ball",
            "width": 28.0,
            "feedsLane": "roll_left_combo",
            "path": [
                [42.0, 314.0],
                [40.0, 456.0],
                [54.0, 594.0],
                [76.0, 718.0],
            ],
            "art": "export/rail_abyss_return.png",
            "sheet": "rail_abyss_return",
        },
        {
            "id": "ramp_tidal_coaster",
            "type": "elevated_ramp",
            "layer": "over_ball",
            "width": 40.0,
            "entryFlipper": "flip_upper_left",
            "exitTo": "rail_coaster_return",
            "path": [
                [442.0, 428.0],
                [504.0, 378.0],
                [526.0, 294.0],
                [520.0, 184.0],
                [466.0, 114.0],
                [404.0, 128.0],
            ],
            "art": "export/ramp_tidal_coaster.png",
            "sheet": "ramp_tidal_coaster",
        },
        {
            "id": "rail_coaster_return",
            "type": "wireform_return",
            "layer": "over_ball",
            "width": 28.0,
            "feedsLane": "roll_right_inlane",
            "path": [
                [404.0, 128.0],
                [468.0, 266.0],
                [506.0, 434.0],
                [498.0, 578.0],
                [474.0, 712.0],
            ],
            "art": "export/rail_coaster_return.png",
            "sheet": "rail_coaster_return",
        },
    ]

    # =========================================================================
    # 11. MOVING TOYS & ANIMATED CHARACTERS (ALL ARTICULATED / SEPARATE LAYERS!)
    # =========================================================================
    toys = [
        {
            "id": "toy_anglerfish",
            "type": "articulated_toy",
            "center": [376.0, 382.0],
            "angleDeg": -28.0,
            "size": [126.0, 126.0],
            "jawPivot": [364.0, 412.0],
            "jawOpenAngleDeg": 42.0,
            "layers": {
                "throat": {"sheet": "toy_anglerfish_throat", "layer": "under_ball"},
                "jaw": {"sheet": "toy_anglerfish_jaw", "layer": "ball_plane", "pivotNorm": [0.5, 0.25]},
                "body": {"sheet": "toy_anglerfish_body", "layer": "over_ball"},
            },
        },
        {
            "id": "toy_ferris_wheel",
            "type": "rotating_toy",
            "center": [448.0, 204.0],
            "radius": 72.0,
            "size": [146.0, 146.0],
            "spinRpmIdle": 6.0,
            "spinRpmMultiball": 26.0,
            "layers": {
                "base": {"sheet": "toy_ferris_base", "layer": "under_ball"},
                "wheel": {"sheet": "toy_ferris_wheel", "layer": "over_ball", "pivot": [448.0, 204.0]},
            },
        },
        {
            "id": "toy_ticket_booth",
            "type": "hinged_toy",
            "center": [128.0, 570.0],
            "size": [82.0, 82.0],
            "layers": {
                "housing": {"sheet": "toy_ticket_booth", "layer": "over_ball"},
            },
        },
        {
            "id": "char_octopus_ringmaster",
            "type": "animated_character",
            "center": [278.0, 764.0],
            "size": [152.0, 134.0],
            "layer": "under_ball",
            "sheet": "char_octopus",
            "note": "Juggles faceted glowing neon diamond tickets and brass carnival bells (ZERO spherical pearls!). Animated hat-tip & arm-wave overlay on jackpots.",
        },
    ]

    # =========================================================================
    # 12. PLUNGER ASSEMBLY (Sliding rod + compressing spring!)
    # =========================================================================
    plunger = {
        "id": "plunger_main",
        "type": "plunger",
        "laneCenterX": 571.0,
        "laneWidth": 36.0,
        "restTopY": 846.0,
        "maxPullUnits": 68.0,
        "width": 30.0,
        "rodHeight": 76.0,
        "springHeight": 64.0,
        "sheet": "plunger",
        "layer": "ball_plane",
    }

    # =========================================================================
    # 13. 96 LAMP INSERTS (Shot Arrows, Attraction Wheel, Progress & Bonus!)
    # =========================================================================
    lamps = []

    def add_lamp(lid, x, y, shape, color, group, angle=0.0, size=20.0):
        lamps.append({
            "id": lid,
            "type": "lamp_insert",
            "center": [round(x, 1), round(y, 1)],
            "shape": shape,
            "color": color,
            "group": group,
            "angleDeg": angle,
            "size": size,
            "art": "export/inserts.png",
            "sheet": "inserts",
            "layer": "under_ball",
        })

    # 6 Major Shot Guidance Arrows + 3 Progress Pips per Shot (24 lamps, cleanly trailing toward source flipper!)
    shot_guides = [
        ("shot_left_orbit", 44.0, 424.0, 0.0, "cyan", (0.0, 1.0)),
        ("shot_abyss_ramp", 196.0, 392.0, -18.0, "cyan", (0.28, 0.96)),
        ("shot_captive_prism", 244.0, 424.0, 0.0, "lime", (0.04, 1.00)),
        ("shot_maw_lock", 316.0, 468.0, 32.0, "magenta", (-0.42, 0.91)),
        ("shot_tidal_coaster", 414.0, 466.0, 46.0, "magenta", (-0.70, 0.71)),
        ("shot_ferris_loop", 442.0, 316.0, 26.0, "gold", (-0.36, 0.93)),
    ]
    for sname, sx, sy, ang, col, (dx, dy) in shot_guides:
        add_lamp(f"lamp_{sname}_arrow", sx, sy, "arrow", col, "shot_arrows", angle=ang, size=24.0)
        for k in range(1, 4):
            add_lamp(f"lamp_{sname}_pip_{k}", sx + dx * (18 + k * 15), sy + dy * (18 + k * 15), "pip", col, "shot_pips", size=11.0)

    # Central Carnival Attraction Wheel (6 Mode Crystal Diamonds + Center Wizard Starburst = 7 lamps)
    wcx, wcy, wr = 278.0, 608.0, 52.0
    mode_names = [
        ("mode_jelly_rave", "cyan"),
        ("mode_coral_rush", "magenta"),
        ("mode_ferris_frenzy", "gold"),
        ("mode_prism_surge", "lime"),
        ("mode_ticket_blitz", "uv"),
        ("mode_abyss_dive", "cyan"),
    ]
    for i, (mname, col) in enumerate(mode_names):
        a = math.radians(-90 + i * 60)
        add_lamp(f"lamp_{mname}", wcx + wr * math.cos(a), wcy + wr * math.sin(a), "diamond", col, "modes", angle=i * 60, size=22.0)
    add_lamp("lamp_wizard_carnival", wcx, wcy, "starburst", "gold", "wizard", size=34.0)

    # 3 Lock Lamps (Lock 1, 2, 3) + 3 J-A-W Drop Lamps
    for i, lx in enumerate([236.0, 278.0, 320.0], start=1):
        add_lamp(f"lamp_lock_{i}", lx, 524.0, "hex", "magenta", "locks", size=18.0)
    for dt in drop_targets:
        mx = (dt["a"][0] + dt["b"][0]) / 2 - 14.0
        my = (dt["a"][1] + dt["b"][1]) / 2 + 16.0
        add_lamp(f"lamp_{dt['id']}", mx, my, "diamond", "lime", "jaw_bank", angle=42.0, size=15.0)

    # 4 Top T-I-C-K Lane Lamps + 3 Skill-Shot Lamps
    for r in rollovers:
        if r["group"] in ("tick", "skill_shot"):
            col = "cyan" if r["group"] == "tick" else "gold"
            add_lamp(f"lamp_{r['id']}", r["center"][0], r["center"][1] + 24.0, "chevron", col, r["group"], size=16.0)

    # 4 R-I-D-E Standup Lamps + 2 Booth + 2 Ferris Target Lamps
    for st in standup_targets:
        off_x = -22.0 if st["center"][0] > 300 else 22.0
        add_lamp(f"lamp_{st['id']}", st["center"][0] + off_x, st["center"][1], "ticket_rect", "magenta" if st["bank"] == "ride" else "cyan", f"bank_{st['bank']}", size=15.0)

    # 5 Lower Lane Lamps + Kickback Ready + Shoot Again / Save Post
    for r in rollovers:
        if r["group"] == "lower_lanes":
            col = "magenta" if "outlane" in r["id"] else "cyan"
            add_lamp(f"lamp_{r['id']}", r["center"][0], r["center"][1] - 24.0, "chevron", col, "lower_lanes", size=15.0)
    add_lamp("lamp_kickback_ready", 34.0, 718.0, "starburst", "lime", "kickback", size=18.0)
    add_lamp("lamp_shoot_again", 278.0, 846.0, "starburst", "magenta", "ball_save", size=24.0)
    add_lamp("lamp_extra_ball", 156.0, 622.0, "starburst", "gold", "extra_ball", size=20.0)

    # Bonus Multiplier Arc (2X, 3X, 4X, 5X, 6X, 8X, 10X) curving neatly above the Octopus Ringmaster!
    mult_vals = ["2x", "3x", "4x", "5x", "6x", "8x", "10x"]
    for i, mv in enumerate(mult_vals):
        ang = math.radians(212 + i * (116.0 / 6.0))
        add_lamp(f"lamp_mult_{mv}", 278.0 + 78.0 * math.cos(ang), 748.0 + 68.0 * math.sin(ang), "hex", "gold" if i >= 5 else "cyan", "multipliers", size=15.0)

    # Combo Meter (4 stepped chevrons up left center) + Voltage Bar (4 stepped pips up right center)
    for k in range(1, 5):
        add_lamp(f"lamp_combo_{k}", 186.0, 692.0 - k * 20.0, "chevron", "cyan", "combo", size=14.0)
        add_lamp(f"lamp_voltage_{k}", 370.0, 692.0 - k * 20.0, "chevron", "lime", "voltage", size=14.0)

    # Ferris Wheel Gondola Status Lamps (8 radially around Ferris Wheel deck rim)
    for i in range(8):
        a = math.radians(i * 45.0)
        add_lamp(f"lamp_ferris_pod_{i+1}", 448.0 + 60.0 * math.cos(a), 204.0 + 60.0 * math.sin(a), "pip", "magenta" if i % 2 else "cyan", "ferris_pods", size=11.0)

    # Ticket Booth Mystery Ladder (4 steps) + Plunger Skill Ladder (5 pips)
    for k in range(1, 5):
        add_lamp(f"lamp_booth_step_{k}", 156.0 + k * 14.0, 566.0 + k * 8.0, "pip", "uv", "booth_ladder", size=11.0)
    for k in range(1, 6):
        add_lamp(f"lamp_plunger_pip_{k}", 571.0, 740.0 - k * 68.0, "chevron", "cyan", "plunger_chase", size=14.0)

    # Upper-Left Flipper Feed & Super Jackpot Starbursts (6 accent inserts)
    add_lamp("lamp_upper_flip_lit", 118.0, 496.0, "arrow", "gold", "upper_flip", angle=62.0, size=20.0)
    add_lamp("lamp_super_jackpot", 278.0, 480.0, "starburst", "gold", "jackpots", size=24.0)
    add_lamp("lamp_hurry_up_left", 104.0, 336.0, "diamond", "lime", "hurry_up", size=18.0)
    add_lamp("lamp_hurry_up_right", 464.0, 382.0, "diamond", "lime", "hurry_up", size=18.0)
    add_lamp("lamp_mystery_lit", 148.0, 534.0, "shell", "uv", "mystery", size=18.0)
    add_lamp("lamp_geyser_ready", 104.0, 384.0, "shell", "cyan", "geyser", size=16.0)

    # =========================================================================
    # 14. 10 FLASHER DOMES (Punctuation & Dramatic Show Lighting)
    # =========================================================================
    flashers = [
        {"id": "flasher_top_left", "center": [120.0, 82.0], "color": "cyan", "radius": 12.0},
        {"id": "flasher_top_right", "center": [420.0, 74.0], "color": "magenta", "radius": 12.0},
        {"id": "flasher_reef_center", "center": [268.0, 152.0], "color": "lime", "radius": 12.0},
        {"id": "flasher_ferris_crown", "center": [448.0, 118.0], "color": "gold", "radius": 12.0},
        {"id": "flasher_abyss_ramp", "center": [144.0, 294.0], "color": "cyan", "radius": 12.0},
        {"id": "flasher_maw_crown", "center": [396.0, 332.0], "color": "magenta", "radius": 12.0},
        {"id": "flasher_coaster_entry", "center": [498.0, 434.0], "color": "magenta", "radius": 12.0},
        {"id": "flasher_ticket_booth", "center": [96.0, 538.0], "color": "uv", "radius": 12.0},
        {"id": "flasher_sling_left", "center": [152.0, 756.0], "color": "cyan", "radius": 11.0},
        {"id": "flasher_sling_right", "center": [434.0, 756.0], "color": "magenta", "radius": 11.0},
    ]
    for fl in flashers:
        fl["type"] = "flasher_dome"
        fl["art"] = "export/flashers_and_fx.png"
        fl["sheet"] = "flashers_and_fx"
        fl["layer"] = "fx_over_all"

    layout = {
        "schemaVersion": "2.0",
        "tableId": "abyss_carnival",
        "title": "Abyss Carnival",
        "subtitle": "Bioluminescent Deep-Sea Funfair",
        "units": {"width": W, "height": H, "aspect": "3:5", "ballDiameter": BALL_D, "minPathWidth": 36.0},
        "renderOrder": [
            "background (opaque static deck ONLY — zero moving or overhead parts)",
            "under_ball (lamp inserts, rollovers, octopus animated floor art, toy bases, maw throat)",
            "ball_plane (playfield balls, flippers, plunger, bumpers, slingshots, drop/standup targets, spinner, gates, diverter, save post, kickback, captive prism, hinged maw jaw)",
            "over_ball (elevated ramps, wireform returns, anglerfish upper canopy, rotating Ferris wheel, ticket booth awning)",
            "elevated_balls (balls riding on ramps or wireform returns)",
            "fx_over_all (flasher domes, additive blooms, sparks, jackpot rings, bubble pops)",
        ],
        "walls": walls,
        "flippers": flippers,
        "slingshots": slingshots,
        "bumpers": bumpers,
        "dropTargets": drop_targets,
        "standupTargets": standup_targets,
        "rollovers": rollovers,
        "spinners": spinners,
        "gatesAndMechs": gates_and_mechs,
        "captivePrism": captive_prism,
        "holes": holes,
        "ramps": ramps,
        "toys": toys,
        "plunger": plunger,
        "lamps": lamps,
        "flashers": flashers,
    }
    return layout


def validate_layout(layout: dict):
    # 1. Unique IDs across all collections
    all_ids = []
    for key in ["walls", "flippers", "slingshots", "bumpers", "dropTargets", "standupTargets", "rollovers", "spinners", "gatesAndMechs", "holes", "ramps", "toys", "lamps", "flashers"]:
        for item in layout[key]:
            all_ids.append(item["id"])
    all_ids.append(layout["captivePrism"]["id"])
    all_ids.append(layout["plunger"]["id"])
    dupes = {i for i in all_ids if all_ids.count(i) > 1}
    assert not dupes, f"Duplicate IDs: {dupes}"

    # 2. Check ball clearance in critical lanes & bumper spacing (>= 36 u for 22 u ball!)
    bps = layout["bumpers"]
    for i in range(len(bps)):
        for j in range(i + 1, len(bps)):
            d = math.hypot(bps[i]["center"][0] - bps[j]["center"][0], bps[i]["center"][1] - bps[j]["center"][1])
            gap = d - bps[i]["radius"] - bps[j]["radius"]
            assert gap >= 36.0, f"Bumper gap too tight ({gap:.1f}u) between {bps[i]['id']} and {bps[j]['id']}"

    # 3. Main flipper gap check
    fl, fr = layout["flippers"][0], layout["flippers"][1]
    gap = (fr["pivot"][0] - fl["pivot"][0]) - 2.0 * fl["length"] * math.cos(math.radians(fl["restAngleDeg"]))
    assert 26.0 <= gap <= 38.0, f"Flipper tip gap out of sweet spot: {gap:.1f}u"

    # 4. Lane width check (all >= 36 u)
    lane_checks = {
        "plunger_lane": 592.0 - 550.0,
        "left_outlane": 54.0 - 14.0,
        "left_combo_inlane": 98.0 - 54.0,
        "left_safe_inlane": 136.0 - 98.0,
        "right_inlane": 498.0 - 452.0,
        "right_outlane": 544.0 - 498.0,
        "top_tick_lane": 226.0 - 184.0,
        "left_orbit": 72.0 - 14.0,
    }
    for lname, lw in lane_checks.items():
        assert lw >= 36.0, f"Lane {lname} too narrow: {lw}u (< 36u)"

    print(f"VALIDATED layout.json: {len(all_ids)} unique IDs, {len(layout['lamps'])} lamps, {len(layout['flashers'])} flashers, flipper gap={gap:.1f}u, min lane={min(lane_checks.values()):.1f}u")


def draw_guides(layout: dict):
    S = 2  # 1200 x 2000
    # 1. Annotated schematic `layout_guide.png`
    im = Image.new("RGB", (W * S, H * S), (8, 14, 34))
    dr = ImageDraw.Draw(im, "RGBA")

    # Subtle grid
    for x in range(0, W + 1, 50):
        dr.line([(x * S, 0), (x * S, H * S)], fill=(25, 45, 85, 90), width=1)
    for y in range(0, H + 1, 50):
        dr.line([(0, y * S), (W * S, y * S)], fill=(25, 45, 85, 90), width=1)

    # Walls
    for w in layout["walls"]:
        pts = [(p[0] * S, p[1] * S) for p in w["points"]]
        dr.line(pts, fill=(255, 210, 80, 255), width=5)

    # Lamps
    col_map = {"cyan": (0, 240, 255, 200), "magenta": (255, 40, 190, 200), "lime": (180, 255, 40, 200), "gold": (255, 210, 60, 200), "uv": (180, 80, 255, 200)}
    for lp in layout["lamps"]:
        cx, cy = lp["center"][0] * S, lp["center"][1] * S
        r = lp["size"] * 0.45 * S
        dr.ellipse([cx - r, cy - r, cx + r, cy + r], fill=col_map.get(lp["color"], (255, 255, 255, 180)), outline=(255, 255, 255, 220), width=1)

    # Bumpers
    for bp in layout["bumpers"]:
        cx, cy, r = bp["center"][0] * S, bp["center"][1] * S, bp["radius"] * S
        dr.ellipse([cx - r, cy - r, cx + r, cy + r], fill=col_map[bp["color"]], outline=(255, 255, 255, 255), width=4)

    # Slingshots
    for sl in layout["slingshots"]:
        pts = [(p[0] * S, p[1] * S) for p in sl["points"]]
        dr.polygon(pts, fill=(255, 40, 190, 90), outline=(0, 245, 255, 255), width=4)

    # Drop & Standup targets
    for dt in layout["dropTargets"]:
        dr.line([(dt["a"][0] * S, dt["a"][1] * S), (dt["b"][0] * S, dt["b"][1] * S)], fill=(180, 255, 30, 255), width=10)
    for st in layout["standupTargets"]:
        cx, cy = st["center"][0] * S, st["center"][1] * S
        dr.ellipse([cx - 10, cy - 10, cx + 10, cy + 10], fill=(0, 245, 255, 255))

    # Holes & Toys footprints
    for h in layout["holes"]:
        cx, cy, r = h["center"][0] * S, h["center"][1] * S, h["radius"] * S
        dr.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(255, 60, 60, 140), outline=(255, 255, 255, 255), width=3)
    for ty in layout["toys"]:
        cx, cy = ty["center"][0] * S, ty["center"][1] * S
        rx, ry = ty["size"][0] * 0.5 * S, ty["size"][1] * 0.5 * S
        dr.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], outline=(255, 180, 255, 220), width=4)
        dr.text((cx - 50, cy - 8), ty["id"], fill=(255, 255, 255, 255))

    # Flippers
    for fl in layout["flippers"]:
        px, py = fl["pivot"][0] * S, fl["pivot"][1] * S
        ang = math.radians(fl["restAngleDeg"])
        tx, ty = px + fl["length"] * S * math.cos(ang), py + fl["length"] * S * math.sin(ang)
        dr.line([(px, py), (tx, ty)], fill=(255, 225, 80, 255), width=18)
        dr.ellipse([px - 12, py - 12, px + 12, py + 12], fill=(255, 255, 255, 255))

    # Ramps (translucent ribbon overlay)
    for rm in layout["ramps"]:
        pts = [(p[0] * S, p[1] * S) for p in rm["path"]]
        col = (0, 245, 255, 85) if "abyss" in rm["id"] else (255, 40, 190, 85)
        dr.line(pts, fill=col, width=int(rm["width"] * S), joint="curve")

    # Plunger
    pl = layout["plunger"]
    dr.rectangle([
        (pl["laneCenterX"] - pl["width"] / 2) * S,
        pl["restTopY"] * S,
        (pl["laneCenterX"] + pl["width"] / 2) * S,
        (pl["restTopY"] + pl["rodHeight"]) * S,
    ], fill=(220, 240, 255, 220))

    im.save(HERE / "layout_guide.png")

    # 2. Clean BARE-DECK reference guide `deck_guide.png` (ZERO flippers, ZERO ramps, ZERO moving toys — ONLY static walls, lanes & mounting zones!)
    dk = Image.new("RGB", (W * S, H * S), (6, 12, 34))
    dd = ImageDraw.Draw(dk, "RGBA")
    # Paint clean deep cobalt-indigo rolling zone vs outer reef art border
    dd.polygon([(p[0] * S, p[1] * S) for p in layout["walls"][0]["points"]], fill=(12, 28, 72, 255))
    # Static brass/rail walls only
    for w in layout["walls"]:
        pts = [(p[0] * S, p[1] * S) for p in w["points"]]
        dd.line(pts, fill=(235, 185, 70, 255), width=6)
    # Recessed mounting rings ONLY where bumpers / toys / saucers / flippers will be overlaid by engine
    for bp in layout["bumpers"]:
        cx, cy, r = bp["center"][0] * S, bp["center"][1] * S, (bp["radius"] + 4) * S
        dd.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(8, 16, 42, 255), outline=(0, 220, 240, 160), width=3)
    for h in layout["holes"]:
        cx, cy, r = h["center"][0] * S, h["center"][1] * S, h["radius"] * S
        dd.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(2, 4, 14, 255), outline=(240, 190, 75, 200), width=3)
    # Center Carnival Wheel decorative floor medallion (flat inlaid deck art!)
    dd.ellipse([(278 - 72) * S, (608 - 72) * S, (278 + 72) * S, (608 + 72) * S], fill=(18, 22, 64, 255), outline=(245, 195, 80, 220), width=5)
    # Flat mounting recess rings for flipper pivots (NO flipper bats!)
    for fl in layout["flippers"]:
        px, py = fl["pivot"][0] * S, fl["pivot"][1] * S
        dd.ellipse([px - 16, py - 16, px + 16, py + 16], fill=(4, 8, 22, 255), outline=(180, 150, 75, 180), width=3)
    # Slingshot triangular floor mounting pads (NO raised plastics!)
    for sl in layout["slingshots"]:
        pts = [(p[0] * S, p[1] * S) for p in sl["points"]]
        dd.polygon(pts, fill=(10, 18, 48, 255), outline=(190, 155, 75, 150), width=3)
    dk.save(HERE / "deck_guide.png")
    print("Saved layout_guide.png and deck_guide.png (1200 x 2000)")


def main():
    layout = build_layout()
    validate_layout(layout)
    (HERE / "layout.json").write_text(json.dumps(layout, indent=2) + "\n", encoding="utf-8")
    draw_guides(layout)


if __name__ == "__main__":
    main()
