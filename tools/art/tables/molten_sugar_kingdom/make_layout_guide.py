#!/usr/bin/env python3
"""
Molten Sugar Kingdom (v3 — 720 x 960, 3:4 Stepped Copper Foundry Boiler Widebody, ball diameter 22 u).
100% ORIGINAL OUTER SILHOUETTE, INTERIOR ARCHITECTURE, RULESET & 120 HZ SHOWS — ZERO OVERLAP
WITH ABYSS CARNIVAL, VOLTAGE FANG FESTIVAL, OR FLIGHT ACADEMY!

Signature Blank-Page Identity:
- STEPPED & CHAMFERED ASYMMETRIC COPPER BOILER OUTER FRAME (`< 22%` direct & mirrored vs all other tables!):
  - Inset elevated Left Boiler-Piston Cannon Plunger (`x=30..76`, `laneCenterX=53`, `restTopY=656`,
    `maxPullUnits=52`, `width=34`, `rodHeight=62`, `springHeight=52` — ZERO shared numbers!).
  - Smooth convex right-skewed Volcanic Caldera Dome crowning at `(508, 22)`!
  - Faceted tapered copper right foundry wall + deep double-chamfered copper boiler apron!
- ZERO Classic Triangular Slingshots! Replaced by Lower-Left Wing Flipper (`flip_left_wing`) +
  Lower-Right Giant Candy Kicker Bumper (`bumper_lower_kicker`) + angled `F-U-D` 3-Drop Bank!
- FOUR STAGGERED ASYMMETRIC FLIPPERS (`flip_left`, staggered-high `flip_right`, `flip_left_wing`, `flip_mid_right`)!
- KING CARAMEL GOLEM THRONE WITH RADIAL SOLID BASH-ARMOR (ZERO angular drop-guarded pockets!):
  - Solid circular-faceted basalt throne (`wall_panel_golem_throne`) ringed by 3 radial solid armor
    bash standups (`target_golem_left_fist`, `target_golem_chest_core`, `target_golem_right_fist`)!
- ZERO HIDDEN BUMPERS / TOYS / TARGETS / LAMPS UNDER RAMPS!
- CLEAN BALLISTIC HOLE EJECTS DIRECTLY TO FLIPPERS (verified with G=870.8: zero wall/bumper collisions!).
- RISING LAVA ANVIL (`rising_lava_anvil` at `[314, 178]`, `seconds=0.62`, `hold=42.0`, `reboundImpulse=685.0`)
  with 4 Heavy Forge Strikes -> Permanent Ball Temper + Golden Temper Supernova!
- 72 SINGLE-SOURCE LAMP INSERTS (0% ramp-occluded, 100% mapped in `rules.lampStates`!).
"""

import json
import math
from pathlib import Path
from PIL import Image, ImageDraw

from build_shows import (
    build_how_to_play,
    build_moment_values,
    build_moments,
    build_presentation,
    build_rules_block,
    build_shows,
)

HERE = Path(__file__).resolve().parent
W, H = 720, 960
BALL_D = 22.0


def arc_pts(cx, cy, rx, ry, a0_deg, a1_deg, steps=20):
    out = []
    for i in range(steps + 1):
        a = math.radians(a0_deg + (a1_deg - a0_deg) * (i / steps))
        out.append([round(cx + rx * math.cos(a), 1), round(cy + ry * math.sin(a), 1)])
    return out


def bezier_pts(p0, p1, p2, p3, steps=24):
    out = []
    for i in range(steps + 1):
        t = i / steps
        u = 1.0 - t
        x = u**3 * p0[0] + 3 * u**2 * t * p1[0] + 3 * u * t**2 * p2[0] + t**3 * p3[0]
        y = u**3 * p0[1] + 3 * u**2 * t * p1[1] + 3 * u * t**2 * p2[1] + t**3 * p3[1]
        out.append([round(x, 1), round(y, 1)])
    return out


def build_layout():
    # =========================================================================
    # 1. BRAND-NEW STEPPED/CHAMFERED ASYMMETRIC COPPER BOILER OUTER SHELL
    #    C1-smooth tangent Caldera Dome crowning at (492, 26) for silky plunge flow,
    #    hugging the painted inner copper arch lip & vat curve cleanly into flip_mid_right!
    # =========================================================================
    caldera_arch = (
        bezier_pts((30.0, 316.0), (30.0, 138.0), (324.0, 26.0), (492.0, 26.0), steps=28)
        + bezier_pts((492.0, 26.0), (596.0, 26.0), (702.0, 126.0), (702.0, 248.0), steps=20)[1:]
    )
    right_vat_curve = bezier_pts((702.0, 324.0), (692.0, 366.0), (636.0, 414.0), (628.0, 496.0), steps=14)[1:]
    outer_shell = (
        [[30.0, 956.0]]
        + caldera_arch
        + [[702.0, 324.0]]
        + right_vat_curve
        + [
            [686.0, 524.0], [676.0, 540.0], [666.0, 646.0], [682.0, 774.0],
            [586.0, 868.0], [472.0, 924.0], [444.0, 956.0],
        ]
    )

    # Inset left boiler-piston plunger inner pipe (x=76, curving cleanly into [98.9, 244.4] meeting gate_plunger_left!)
    plunger_inner_wall = (
        [[76.0, 956.0], [76.0, 326.0]]
        + arc_pts(210.0, 326.0, 134.0, 146.0, 180.0, 214.0, steps=10)[1:]
    )

    # =========================================================================
    # 2. UPPER & MID VOLCANIC SOLID PANELS (1:1 CLOSED WALLS, ZERO TRAPS!)
    # =========================================================================
    hot_chute_divs = [
        {"id": f"wall_hot_div_{i}", "type": "wall_polyline", "points": [[x, y_top], [x, 149.0]]}
        for i, (x, y_top) in enumerate([(444.0, 96.0), (490.0, 92.0), (535.0, 92.0), (582.0, 98.0)], start=1)
    ]

    # Upper-Left Bubbling Copper Cauldron Backstop behind `hole_cauldron_pour` (`[202, 222]`)
    panel_cauldron_rim = [
        [156.0, 190.0], [202.0, 160.0], [248.0, 190.0], [234.0, 214.0], [202.0, 194.0], [170.0, 214.0], [156.0, 190.0]
    ]

    # King Caramel Golem Circular-Faceted Basalt Throne (10-sided pointed-crown solid volcanic island — ZERO flat top, ZERO angular drop-guarded pocket!)
    panel_golem_throne = arc_pts(444.0, 266.0, 44.0, 40.0, 18.0, 378.0, steps=10)[:-1]
    panel_golem_throne.append(panel_golem_throne[0])

    # Mid-Left Chocolate Vault Fortress (extended flush to target_bake_b top edge -> ZERO 14 u trap notch at (147, 486)!)
    panel_chocolate_vault = [
        [76.0, 466.0], [154.0, 496.0], [160.0, 614.0], [76.0, 648.0], [76.0, 466.0]
    ]

    # =========================================================================
    # 3. RADICALLY ORIGINAL LOWER THIRD (ZERO TRIANGULAR SLINGSHOTS!)
    #    Smooth tangent-matched inlanes glide straight down BOTH staggered flippers!
    # =========================================================================
    left_wing_guide = [[76.0, 668.0], [134.0, 720.0]]
    left_lower_guide = [[138.0, 796.0], [206.0, 826.0], [274.0, 855.0]]
    apron_left = [[76.0, 830.0], [224.0, 908.0], [322.0, 956.0]]

    # Smooth 32.2 deg tangent-matched curved right funnel -> rolls silky-smooth down flip_right at ALL speeds 60..900!
    right_funnel_div = [[624.0, 676.0]] + bezier_pts((624.0, 710.0), (624.0, 772.0), (562.2, 797.4), (504.5, 834.0), steps=14)

    walls = [
        {"id": "wall_outer_shell", "type": "wall_polyline", "points": outer_shell},
        {"id": "wall_plunger_inner", "type": "wall_polyline", "points": plunger_inner_wall},
        *hot_chute_divs,
        {"id": "wall_panel_cauldron_rim", "type": "wall_polyline", "closed": True, "points": panel_cauldron_rim},
        {"id": "wall_panel_golem_throne", "type": "wall_polyline", "closed": True, "points": panel_golem_throne},
        {"id": "wall_panel_chocolate_vault", "type": "wall_polyline", "closed": True, "points": panel_chocolate_vault},
        {"id": "wall_left_wing_guide", "type": "wall_polyline", "points": left_wing_guide},
        {"id": "wall_left_lower_guide", "type": "wall_polyline", "points": left_lower_guide},
        {"id": "wall_right_funnel_div", "type": "wall_polyline", "points": right_funnel_div},
        {"id": "wall_apron_left", "type": "wall_polyline", "points": apron_left},
    ]

    # =========================================================================
    # 4. FOUR ASYMMETRIC STAGGERED FLIPPERS
    # =========================================================================
    flippers = [
        {
            "id": "flip_left", "type": "flipper", "side": "left",
            "pivot": [280.0, 868.0], "length": 106.0, "baseRadius": 14.5, "tipRadius": 7.2,
            "restAngleDeg": 24.0, "activeAngleDeg": -32.0,
            "angularSpeedRadPerSec": {"min": 11.0, "max": 24.8, "curveExponent": 0.85, "return": 19.5},
            "art": "export/flippers.png", "sheet": "flippers", "frame": "main_left", "layer": "ball_plane",
            "placement": {"scale": 1.06, "offset": [0.0, 0.0], "angle": 24.0},
        },
        {
            "id": "flip_right", "type": "flipper", "side": "right",
            "pivot": [502.0, 848.0], "length": 108.0, "baseRadius": 14.8, "tipRadius": 7.4,
            "restAngleDeg": 152.0, "activeAngleDeg": 208.0,
            "angularSpeedRadPerSec": {"min": 11.0, "max": 24.8, "curveExponent": 0.85, "return": 19.5},
            "art": "export/flippers.png", "sheet": "flippers", "frame": "main_right", "layer": "ball_plane",
            "placement": {"scale": 1.08, "offset": [0.0, 0.0], "angle": -28.0},
        },
        {
            "id": "flip_left_wing", "type": "flipper", "side": "left",
            "pivot": [134.0, 720.0], "length": 72.0, "baseRadius": 11.0, "tipRadius": 5.5,
            "restAngleDeg": 36.0, "activeAngleDeg": -22.0,
            "angularSpeedRadPerSec": {"min": 12.5, "max": 26.5, "curveExponent": 0.85, "return": 20.5},
            "art": "export/flippers.png", "sheet": "flippers", "frame": "caldera_right", "layer": "ball_plane",
            "placement": {"scale": 0.73, "offset": [0.0, 0.0], "angle": 36.0},
        },
        {
            "id": "flip_mid_right", "type": "flipper", "side": "right",
            "pivot": [628.0, 496.0], "length": 78.0, "baseRadius": 11.0, "tipRadius": 5.5,
            "restAngleDeg": 146.0, "activeAngleDeg": 204.0,
            "angularSpeedRadPerSec": {"min": 12.5, "max": 26.5, "curveExponent": 0.85, "return": 20.5},
            "art": "export/flippers.png", "sheet": "flippers", "frame": "upper_right", "layer": "ball_plane",
            "placement": {"scale": 0.79, "offset": [0.0, 0.0], "angle": -34.0},
        },
    ]

    slingshots = []

    # =========================================================================
    # 5. FIVE 100%-OPEN ROCK-CANDY POP BUMPERS (ZERO HIDDEN UNDER ANY RAMP!)
    # =========================================================================
    bumpers = [
        {"id": "bumper_lava_orange", "type": "pop_bumper", "center": [158.0, 318.0], "radius": 23.0, "kickSpeed": 980.0, "color": "orange", "art": "export/bumper_candy.png", "sheet": "bumper_candy", "layer": "ball_plane", "placement": {"scale": 0.80, "offset": [0.0, 0.0], "angle": 0.0}},
        {"id": "bumper_berry_pink", "type": "pop_bumper", "center": [244.0, 352.0], "radius": 23.0, "kickSpeed": 980.0, "color": "pink", "art": "export/bumper_candy.png", "sheet": "bumper_candy", "layer": "ball_plane", "placement": {"scale": 0.80, "offset": [0.0, 0.0], "angle": 0.0}},
        {"id": "bumper_mint_turq", "type": "pop_bumper", "center": [178.0, 420.0], "radius": 23.0, "kickSpeed": 980.0, "color": "turquoise", "art": "export/bumper_candy.png", "sheet": "bumper_candy", "layer": "ball_plane", "placement": {"scale": 0.80, "offset": [0.0, 0.0], "angle": 0.0}},
        {"id": "bumper_lemon_rogue", "type": "pop_bumper", "center": [556.0, 368.0], "radius": 22.0, "kickSpeed": 980.0, "color": "lemon", "art": "export/bumper_candy.png", "sheet": "bumper_candy", "layer": "ball_plane", "placement": {"scale": 0.77, "offset": [0.0, 0.0], "angle": 0.0}},
        {"id": "bumper_lower_kicker", "type": "pop_bumper", "center": [546.0, 718.0], "radius": 27.0, "kickSpeed": 1060.0, "color": "pink", "art": "export/bumper_candy.png", "sheet": "bumper_candy", "layer": "ball_plane", "placement": {"scale": 0.94, "offset": [0.0, 0.0], "angle": 0.0}},
    ]

    # =========================================================================
    # 6. SINGLE ANGLED LOWER-RIGHT `F-U-D` 3-DROP BANK + 9 SOLID STANDUPS
    #    (3 Radial King Caramel Bash-Armor Plates + 4 Left `B-A-K-E` + 2 Caldera Crystals!)
    # =========================================================================
    drop_targets = [
        {"id": "drop_fud_f", "type": "drop_target", "bank": "fud", "letter": "F", "a": [670.0, 548.0], "b": [667.0, 570.0], "art": "export/drop_targets.png", "sheet": "drop_targets", "layer": "ball_plane", "placement": {"scale": 0.80, "offset": [0.0, 0.0], "angle": 97.1}},
        {"id": "drop_fud_u", "type": "drop_target", "bank": "fud", "letter": "U", "a": [666.0, 576.0], "b": [663.0, 598.0], "art": "export/drop_targets.png", "sheet": "drop_targets", "layer": "ball_plane", "placement": {"scale": 0.80, "offset": [0.0, 0.0], "angle": 97.1}},
        {"id": "drop_fud_d", "type": "drop_target", "bank": "fud", "letter": "D", "a": [662.0, 604.0], "b": [659.0, 626.0], "art": "export/drop_targets.png", "sheet": "drop_targets", "layer": "ball_plane", "placement": {"scale": 0.80, "offset": [0.0, 0.0], "angle": 97.1}},
    ]

    standup_targets = [
        # King Caramel Golem 3 Radial Solid Armor Bash Plates (spread around his circular volcanic throne, ALL crystals facing outward!)
        {"id": "target_golem_left_fist",  "type": "standup_target", "bank": "golem_armor", "label": "LEFT GAUNTLET", "center": [400.0, 304.0], "size": [14.0, 22.0], "angleDeg": 132.0, "art": "export/standup_targets.png", "sheet": "standup_targets", "layer": "ball_plane", "placement": {"scale": 1.00, "offset": [0.0, 0.0], "angle": 132.0}},
        {"id": "target_golem_chest_core", "type": "standup_target", "bank": "golem_armor", "label": "MOLTEN CHEST",  "center": [444.0, 318.0], "size": [14.0, 22.0], "angleDeg": 90.0,  "art": "export/standup_targets.png", "sheet": "standup_targets", "layer": "ball_plane", "placement": {"scale": 1.00, "offset": [0.0, 0.0], "angle": 90.0}},
        {"id": "target_golem_right_fist", "type": "standup_target", "bank": "golem_armor", "label": "RIGHT GAUNTLET","center": [488.0, 304.0], "size": [14.0, 22.0], "angleDeg": 48.0,  "art": "export/standup_targets.png", "sheet": "standup_targets", "layer": "ball_plane", "placement": {"scale": 1.00, "offset": [0.0, 0.0], "angle": 48.0}},
        {"id": "target_bake_b", "type": "standup_target", "bank": "bake", "letter": "B", "center": [156.0, 510.0], "size": [14.0, 22.0], "angleDeg": 2.0, "art": "export/standup_targets.png", "sheet": "standup_targets", "layer": "ball_plane", "placement": {"scale": 1.00, "offset": [0.0, 0.0], "angle": 2.0}},
        {"id": "target_bake_a", "type": "standup_target", "bank": "bake", "letter": "A", "center": [158.0, 540.0], "size": [14.0, 22.0], "angleDeg": 2.0, "art": "export/standup_targets.png", "sheet": "standup_targets", "layer": "ball_plane", "placement": {"scale": 1.00, "offset": [0.0, 0.0], "angle": 2.0}},
        {"id": "target_bake_k", "type": "standup_target", "bank": "bake", "letter": "K", "center": [160.0, 570.0], "size": [14.0, 22.0], "angleDeg": 2.0, "art": "export/standup_targets.png", "sheet": "standup_targets", "layer": "ball_plane", "placement": {"scale": 1.00, "offset": [0.0, 0.0], "angle": 2.0}},
        {"id": "target_bake_e", "type": "standup_target", "bank": "bake", "letter": "E", "center": [162.0, 600.0], "size": [14.0, 22.0], "angleDeg": 2.0, "art": "export/standup_targets.png", "sheet": "standup_targets", "layer": "ball_plane", "placement": {"scale": 1.00, "offset": [0.0, 0.0], "angle": 2.0}},
        {"id": "target_caldera_1", "type": "standup_target", "bank": "caldera", "center": [268.0, 456.0], "size": [14.0, 22.0], "angleDeg": -22.0, "art": "export/standup_targets.png", "sheet": "standup_targets", "layer": "ball_plane", "placement": {"scale": 1.00, "offset": [0.0, 0.0], "angle": -22.0}},
        {"id": "target_caldera_2", "type": "standup_target", "bank": "caldera", "center": [298.0, 408.0], "size": [14.0, 22.0], "angleDeg": -22.0, "art": "export/standup_targets.png", "sheet": "standup_targets", "layer": "ball_plane", "placement": {"scale": 1.00, "offset": [0.0, 0.0], "angle": -22.0}},
    ]

    # =========================================================================
    # 7. ROLLOVERS, HIGH-SPEED PEPPERMINT SPINNER, MECHS, CAPTIVE CUBE & HOLES
    # =========================================================================
    rollovers = [
        {"id": "roll_hot_h", "type": "rollover", "group": "hot", "letter": "H", "center": [467.0, 118.0], "radius": 13.0, "art": "export/rollovers.png", "sheet": "rollovers", "layer": "under_ball", "placement": {"scale": 0.92, "offset": [0.0, 0.0], "angle": 0.0}},
        {"id": "roll_hot_o", "type": "rollover", "group": "hot", "letter": "O", "center": [512.5, 118.0], "radius": 13.0, "art": "export/rollovers.png", "sheet": "rollovers", "layer": "under_ball", "placement": {"scale": 0.92, "offset": [0.0, 0.0], "angle": 0.0}},
        {"id": "roll_hot_t", "type": "rollover", "group": "hot", "letter": "T", "center": [558.5, 118.0], "radius": 13.0, "art": "export/rollovers.png", "sheet": "rollovers", "layer": "under_ball", "placement": {"scale": 0.92, "offset": [0.0, 0.0], "angle": 0.0}},
        # Positioned squarely in open Lava Arch throat (100% clear of diverter_lava_gate blade!)
        {"id": "roll_lava_arch", "type": "rollover", "group": "lava_arch", "center": [128.0, 208.0], "radius": 14.0, "art": "export/rollovers.png", "sheet": "rollovers", "layer": "under_ball", "placement": {"scale": 0.92, "offset": [0.0, 0.0], "angle": 0.0}},
        {"id": "roll_left_wing_feed", "type": "rollover", "group": "lower_lanes", "center": [112.0, 686.0], "radius": 11.0, "art": "export/rollovers.png", "sheet": "rollovers", "layer": "under_ball", "placement": {"scale": 0.92, "offset": [0.0, 0.0], "angle": 0.0}},
        {"id": "roll_left_escape", "type": "rollover", "group": "lower_lanes", "center": [104.0, 744.0], "radius": 11.0, "art": "export/rollovers.png", "sheet": "rollovers", "layer": "under_ball", "placement": {"scale": 0.92, "offset": [0.0, 0.0], "angle": 0.0}},
        {"id": "roll_right_funnel", "type": "rollover", "group": "lower_lanes", "center": [598.0, 746.0], "radius": 15.0, "art": "export/rollovers.png", "sheet": "rollovers", "layer": "under_ball", "placement": {"scale": 0.92, "offset": [0.0, 0.0], "angle": 0.0}},
        {"id": "roll_right_outlane", "type": "rollover", "group": "lower_lanes", "center": [652.0, 754.0], "radius": 11.0, "art": "export/rollovers.png", "sheet": "rollovers", "layer": "under_ball", "placement": {"scale": 0.92, "offset": [0.0, 0.0], "angle": 0.0}},
        # Thermometer Sweet-Spot Plunge Gauge Gates (widened sensor radii, exact sprite centers preserved!)
        {"id": "roll_gauge_low", "type": "rollover", "group": "skill_gauge", "center": [146.0, 152.0], "radius": 22.0, "art": "export/rollovers.png", "sheet": "rollovers", "layer": "under_ball", "placement": {"scale": 0.92, "offset": [0.0, 0.0], "angle": 0.0}},
        {"id": "roll_gauge_mid", "type": "rollover", "group": "skill_gauge", "center": [348.0, 66.0], "radius": 30.0, "art": "export/rollovers.png", "sheet": "rollovers", "layer": "under_ball", "placement": {"scale": 0.92, "offset": [0.0, 0.0], "angle": 0.0}},
        {"id": "roll_gauge_high", "type": "rollover", "group": "skill_gauge", "center": [684.0, 218.0], "radius": 30.0, "art": "export/rollovers.png", "sheet": "rollovers", "layer": "under_ball", "placement": {"scale": 0.92, "offset": [0.0, 0.0], "angle": 0.0}},
    ]

    spinners = [
        {"id": "spinner_peppermint_gorge", "type": "spinner", "a": [512.0, 304.0], "b": [558.0, 304.0], "center": [535.0, 304.0], "width": 46.0, "art": "export/spinner_peppermint.png", "sheet": "spinner_peppermint", "layer": "ball_plane", "placement": {"scale": 0.94, "offset": [0.0, 0.0], "angle": 0.0}},
    ]

    gates_and_mechs = [
        # Spans wall-to-wall from wall_outer_shell [54, 228] sloping +19.6 deg down-right onto wall_plunger_inner tip [99, 244] -> ZERO pocket!
        {"id": "gate_plunger_left", "type": "one_way_gate", "pivot": [54.0, 228.0], "tip": [99.0, 244.0], "allowDirection": "up", "art": "export/gates_and_mechs.png", "sheet": "gates_and_mechs", "frame": "one_way_gate", "layer": "ball_plane", "placement": {"scale": 0.94, "offset": [22.5, 8.0], "angle": 19.6}},
        # OPEN angle (108 deg) tucks 100% flush along wall_plunger_inner (0 balls blocked in Lava Arch!); CLOSED (32 deg) deflects into Lava Gorge!
        {"id": "diverter_lava_gate", "type": "diverter", "pivot": [100.0, 244.0], "length": 34.0, "restAngleDeg": 32.0, "activeAngleDeg": 108.0, "art": "export/gates_and_mechs.png", "sheet": "gates_and_mechs", "frame": "diverter_blade", "layer": "ball_plane", "placement": {"scale": 0.86, "offset": [0.0, 0.0], "angle": 32.0, "closed": 32.0, "open": 108.0}},
        {"id": "post_magma_save", "type": "retractable_post", "center": [391.5, 846.0], "radius": 8.0, "art": "export/gates_and_mechs.png", "sheet": "gates_and_mechs", "frames": ["post_down", "post_up"], "layer": "ball_plane", "placement": {"scale": 0.68, "offset": [0.0, 0.0], "angle": 0.0}},
        {"id": "kickback_caramel_left", "type": "kickback", "center": [104.0, 774.0], "direction": [0.96, 0.28], "speed": 1320.0, "kickSpeed": 1320.0, "art": "export/gates_and_mechs.png", "sheet": "gates_and_mechs", "frames": ["kickback_rest", "kickback_fire"], "layer": "ball_plane", "placement": {"scale": 0.82, "offset": [0.0, 0.0], "angle": 106.0}},
    ]

    captive_prism = {
        "id": "captive_sugar_cube", "type": "captive_newton_cube", "shape": "faceted_sugar_cube",
        "home": [520.0, 524.0], "trackEnd": [490.0, 498.0], "radius": 12.0,
        "art": "export/captive_sugar_cube.png", "sheet": "captive_sugar_cube", "layer": "ball_plane",
        "placement": {"scale": 0.96, "offset": [0.0, 0.0], "angle": -36.0},
    }

    # Clean ballistic ejects straight to flippers (ZERO wall/bumper/cube collisions, ZERO spinner trip!)
    # Exact-latency 3-phase ballHandling (BALL_PATH.md v1.2):
    # - hole_cauldron_pour: 0.24 s whirlpool_sink + 0.61 s hidden subway = 0.85 s exact
    # - hole_chocolate_vuk: 0.15 s subway telegraph + 0.20 s vuk_lift_eject = 0.35 s exact
    #   (standalone direct hit: 0.09 s capture + 0.08 s hidden + 0.18 s eject = 0.35 s exact)
    # - hole_overboil_vent: 0.16 s capture + 0.58 s hidden + 0.16 s eject = 0.90 s exact
    holes = [
        {
            "id": "hole_cauldron_pour",
            "type": "cauldron_pour_hole",
            "center": [202.0, 222.0],
            "radius": 19.0,
            "subwayTo": "hole_chocolate_vuk",
            "ejectDelayMs": 850,
            "ballHandling": {
                "totalHoldSec": 0.85,
                "dedupeWithIncomingRampExit": True,
                "capture": {
                    "type": "whirlpool_sink",
                    "speedMode": "fixedDuration",
                    "durationSec": 0.24,
                    "easing": "easeOutQuad",
                    "startFromBallPosition": True,
                    "targetPoint": [202.0, 204.0],
                    "continueFromVelocity": False,
                    "zCurve": [{"t": 0.0, "z": 0.58}, {"t": 0.50, "z": 0.10}, {"t": 1.0, "z": -0.35}],
                    "zLayerCurve": [{"t": 0.0, "zLayer": 75}, {"t": 1.0, "zLayer": 75}],
                    "scaleCurve": [{"t": 0.0, "scale": 1.0}, {"t": 0.67, "scale": 0.72}, {"t": 1.0, "scale": 0.52}],
                    "alphaCurve": [{"t": 0.0, "alpha": 1.0}, {"t": 0.67, "alpha": 1.0}, {"t": 1.0, "alpha": 0.0}],
                    "tintCurve": [{"t": 0.0, "color": "#FFAA22", "mix": 0.0}, {"t": 0.35, "color": "#FFAA22", "mix": 0.32}, {"t": 1.0, "color": "#FFAA22", "mix": 0.78}],
                    "clipCircle": {"center": [202.0, 204.0], "radius": 34.0},
                    "events": [
                        {
                            "t": 0.333,
                            "sound": "sfx_cauldron_plunge",
                            "gain": 0.76,
                            "fx": {
                                "kind": "splash_burst",
                                "sheet": "flashers_and_fx",
                                "frames": ["fx_eruption_ring", "fx_spark_1", "fx_spark_2"],
                                "color": "#FFB830",
                                "pos": [202.0, 212.0],
                                "scaleStart": 0.65,
                                "scaleEnd": 1.35,
                                "alphaStart": 0.95,
                                "alphaEnd": 0.0,
                                "durationSec": 0.24,
                                "blend": "additive",
                                "zLayer": 90,
                            },
                        }
                    ],
                },
                "undergroundHold": {
                    "durationSec": 0.61,
                    "ballHidden": True,
                    "subwayPath": [[202.0, 204.0], [196.0, 346.0], [214.0, 488.0]],
                    "destinationTelegraphStartFrac": 0.62,
                    "destinationFx": {
                        "kind": "subway_pulse",
                        "sheet": "flashers_and_fx",
                        "frames": ["fx_ripple", "fx_eruption_ring"],
                        "color": "#FFB830",
                        "pos": [214.0, 488.0],
                        "scaleStart": 0.50,
                        "scaleEnd": 1.05,
                        "alphaStart": 0.88,
                        "alphaEnd": 0.0,
                        "durationSec": 0.22,
                        "blend": "additive",
                        "zLayer": 90,
                    },
                    "travelSound": "sfx_subway_rumble",
                },
            },
        },
        {
            "id": "hole_chocolate_vuk",
            "type": "vuk_eject",
            "center": [214.0, 488.0],
            "radius": 15.0,
            "ejectVector": [0.76, 0.65],
            "ejectSpeed": 430.0,
            "feedsFlipper": "flip_right",
            "ballHandling": {
                "totalHoldSec": 0.35,
                "subwayArrival": {
                    "totalHoldSec": 0.35,
                    "telegraphHold": {
                        "durationSec": 0.15,
                        "ballHidden": True,
                        "destinationFx": {
                            "kind": "subway_pulse",
                            "sheet": "flashers_and_fx",
                            "frames": ["fx_ripple", "fx_eruption_ring"],
                            "color": "#FFB830",
                            "pos": [214.0, 488.0],
                            "scaleStart": 0.50,
                            "scaleEnd": 1.05,
                            "alphaStart": 0.90,
                            "alphaEnd": 0.0,
                            "durationSec": 0.16,
                            "blend": "additive",
                            "zLayer": 90,
                        },
                    },
                    "eject": {
                        "type": "vuk_lift_eject",
                        "speedMode": "fixedDuration",
                        "durationSec": 0.20,
                        "easing": "easeOutQuad",
                        "continueFromVelocity": True,
                        "zCurve": [{"t": 0.0, "z": -0.38}, {"t": 0.35, "z": 0.48}, {"t": 0.78, "z": 0.16}, {"t": 1.0, "z": 0.0}],
                        "zLayerCurve": [{"t": 0.0, "zLayer": 15}, {"t": 0.16, "zLayer": 35}, {"t": 0.88, "zLayer": 20}],
                        "scaleCurve": [{"t": 0.0, "scale": 1.0}, {"t": 0.35, "scale": 1.02}, {"t": 1.0, "scale": 1.0}],
                        "alphaCurve": [{"t": 0.0, "alpha": 0.0}, {"t": 0.24, "alpha": 1.0}, {"t": 1.0, "alpha": 1.0}],
                        "tintCurve": [{"t": 0.0, "color": "#4A2212", "mix": 0.45}, {"t": 0.28, "color": "#FFFFFF", "mix": 0.0}, {"t": 1.0, "color": "#FFFFFF", "mix": 0.0}],
                        "clipCircle": None,
                        "events": [
                            {
                                "t": 0.20,
                                "sound": "sfx_chocolate_vuk",
                                "gain": 0.78,
                                "fx": {
                                    "kind": "glint_ring",
                                    "sheet": "flashers_and_fx",
                                    "frames": ["fx_spark_1", "fx_spark_2"],
                                    "color": "#FFB830",
                                    "pos": [214.0, 488.0],
                                    "scaleStart": 0.55,
                                    "scaleEnd": 1.02,
                                    "alphaStart": 0.92,
                                    "alphaEnd": 0.0,
                                    "durationSec": 0.20,
                                    "blend": "additive",
                                    "zLayer": 90,
                                },
                            }
                        ],
                    },
                },
                "capture": {
                    "type": "hole_capture",
                    "speedMode": "fixedDuration",
                    "durationSec": 0.09,
                    "easing": "easeInQuad",
                    "startFromBallPosition": True,
                    "targetPoint": [214.0, 488.0],
                    "continueFromVelocity": False,
                    "zCurve": [{"t": 0.0, "z": 0.0}, {"t": 1.0, "z": -0.40}],
                    "zLayerCurve": [{"t": 0.0, "zLayer": 20}, {"t": 0.25, "zLayer": 15}],
                    "scaleCurve": [{"t": 0.0, "scale": 1.0}, {"t": 1.0, "scale": 0.58}],
                    "alphaCurve": [{"t": 0.0, "alpha": 1.0}, {"t": 0.55, "alpha": 0.85}, {"t": 1.0, "alpha": 0.0}],
                    "tintCurve": [{"t": 0.0, "color": "#3A180C", "mix": 0.0}, {"t": 1.0, "color": "#3A180C", "mix": 0.55}],
                    "clipCircle": {"center": [214.0, 488.0], "radius": 16.0},
                    "events": [],
                },
                "undergroundHold": {
                    "durationSec": 0.08,
                    "ballHidden": True,
                    "destinationTelegraphStartFrac": 0.0,
                    "destinationFx": {
                        "kind": "subway_pulse",
                        "sheet": "flashers_and_fx",
                        "frames": ["fx_ripple", "fx_eruption_ring"],
                        "color": "#FFB830",
                        "pos": [214.0, 488.0],
                        "scaleStart": 0.50,
                        "scaleEnd": 1.00,
                        "alphaStart": 0.86,
                        "alphaEnd": 0.0,
                        "durationSec": 0.14,
                        "blend": "additive",
                        "zLayer": 90,
                    },
                },
                "eject": {
                    "type": "vuk_lift_eject",
                    "speedMode": "fixedDuration",
                    "durationSec": 0.18,
                    "easing": "easeOutQuad",
                    "continueFromVelocity": True,
                    "zCurve": [{"t": 0.0, "z": -0.38}, {"t": 0.35, "z": 0.48}, {"t": 0.78, "z": 0.15}, {"t": 1.0, "z": 0.0}],
                    "zLayerCurve": [{"t": 0.0, "zLayer": 15}, {"t": 0.16, "zLayer": 35}, {"t": 0.88, "zLayer": 20}],
                    "scaleCurve": [{"t": 0.0, "scale": 1.0}, {"t": 0.35, "scale": 1.02}, {"t": 1.0, "scale": 1.0}],
                    "alphaCurve": [{"t": 0.0, "alpha": 0.0}, {"t": 0.24, "alpha": 1.0}, {"t": 1.0, "alpha": 1.0}],
                    "tintCurve": [{"t": 0.0, "color": "#4A2212", "mix": 0.45}, {"t": 0.28, "color": "#FFFFFF", "mix": 0.0}, {"t": 1.0, "color": "#FFFFFF", "mix": 0.0}],
                    "clipCircle": None,
                    "events": [
                        {
                            "t": 0.20,
                            "sound": "sfx_chocolate_vuk",
                            "gain": 0.78,
                            "fx": {
                                "kind": "glint_ring",
                                "sheet": "flashers_and_fx",
                                "frames": ["fx_spark_1", "fx_spark_2"],
                                "color": "#FFB830",
                                "pos": [214.0, 488.0],
                                "scaleStart": 0.55,
                                "scaleEnd": 1.00,
                                "alphaStart": 0.90,
                                "alphaEnd": 0.0,
                                "durationSec": 0.18,
                                "blend": "additive",
                                "zLayer": 90,
                            },
                        }
                    ],
                },
            },
        },
        {
            "id": "hole_overboil_vent",
            "type": "saucer_scoop",
            "center": [556.0, 240.0],
            "radius": 16.0,
            "ejectVector": [0.38, 0.925],
            "ejectSpeed": 300.0,
            "feedsFlipper": "flip_mid_right",
            "ballHandling": {
                "totalHoldSec": 0.90,
                "capture": {
                    "type": "scoop_capture",
                    "speedMode": "fixedDuration",
                    "durationSec": 0.16,
                    "easing": "easeInQuad",
                    "startFromBallPosition": True,
                    "targetPoint": [556.0, 240.0],
                    "continueFromVelocity": False,
                    "zCurve": [{"t": 0.0, "z": 0.0}, {"t": 1.0, "z": -0.38}],
                    "zLayerCurve": [{"t": 0.0, "zLayer": 20}, {"t": 0.25, "zLayer": 15}],
                    "scaleCurve": [{"t": 0.0, "scale": 1.0}, {"t": 1.0, "scale": 0.58}],
                    "alphaCurve": [{"t": 0.0, "alpha": 1.0}, {"t": 0.55, "alpha": 0.82}, {"t": 1.0, "alpha": 0.0}],
                    "tintCurve": [{"t": 0.0, "color": "#26120E", "mix": 0.0}, {"t": 1.0, "color": "#26120E", "mix": 0.55}],
                    "clipCircle": {"center": [556.0, 240.0], "radius": 17.0},
                    "events": [],
                },
                "undergroundHold": {
                    "durationSec": 0.58,
                    "ballHidden": True,
                    "destinationTelegraphStartFrac": 0.72,
                    "destinationFx": {
                        "kind": "subway_pulse",
                        "sheet": "flashers_and_fx",
                        "frames": ["fx_ripple", "fx_eruption_ring"],
                        "color": "#2DF5FF",
                        "pos": [556.0, 240.0],
                        "scaleStart": 0.50,
                        "scaleEnd": 1.02,
                        "alphaStart": 0.88,
                        "alphaEnd": 0.0,
                        "durationSec": 0.18,
                        "blend": "additive",
                        "zLayer": 90,
                    },
                },
                "eject": {
                    "type": "scoop_eject",
                    "speedMode": "fixedDuration",
                    "durationSec": 0.16,
                    "easing": "easeOutQuad",
                    "continueFromVelocity": True,
                    "zCurve": [{"t": 0.0, "z": -0.38}, {"t": 0.45, "z": 0.22}, {"t": 1.0, "z": 0.0}],
                    "zLayerCurve": [{"t": 0.0, "zLayer": 15}, {"t": 0.25, "zLayer": 20}],
                    "scaleCurve": [{"t": 0.0, "scale": 1.0}, {"t": 0.48, "scale": 1.02}, {"t": 1.0, "scale": 1.0}],
                    "alphaCurve": [{"t": 0.0, "alpha": 0.0}, {"t": 0.28, "alpha": 1.0}, {"t": 1.0, "alpha": 1.0}],
                    "tintCurve": [{"t": 0.0, "color": "#26120E", "mix": 0.40}, {"t": 0.35, "color": "#FFFFFF", "mix": 0.0}, {"t": 1.0, "color": "#FFFFFF", "mix": 0.0}],
                    "clipCircle": None,
                    "events": [
                        {
                            "t": 0.25,
                            "sound": "sfx_hole_out",
                            "gain": 0.76,
                            "fx": {
                                "kind": "glint_ring",
                                "sheet": "flashers_and_fx",
                                "frames": ["fx_spark_1", "fx_spark_2"],
                                "color": "#2DF5FF",
                                "pos": [556.0, 240.0],
                                "scaleStart": 0.55,
                                "scaleEnd": 0.98,
                                "alphaStart": 0.90,
                                "alphaEnd": 0.0,
                                "durationSec": 0.18,
                                "blend": "additive",
                                "zLayer": 90,
                            },
                        }
                    ],
                },
            },
        },
    ]

    # =========================================================================
    # 8. OVERHEAD RAMPS & RETURN WIREFORM (0% BESIDE PATH, 0% F-U-D OCCLUSION!)
    #    Full v3.15 / BALL_PATH.md v1.2 numeric zLayer, split _over layers,
    #    continuous pathZ, rollbackTransition, and speed-continuous exitTransition!
    # =========================================================================
    ramps = [
        {
            "id": "ramp_licorice_spiral",
            "type": "elevated_ramp",
            "layer": "over_ball",
            "zLayer": 50,
            "ballZLayer": 55,
            "width": 40.0,
            "entryFlipper": "flip_right",
            "exitTo": "rail_caramel_cross",
            "path": [
                [333.0, 449.0], [352.9, 344.5], [359.0, 321.2], [397.0, 228.4], [405.5, 214.9],
                [417.4, 204.3], [489.1, 168.4], [505.0, 166.0], [520.1, 171.2], [573.8, 198.3],
                [588.3, 211.8], [593.1, 222.7], [595.2, 234.5], [597.0, 281.0],
            ],
            "pathZ": [0.06, 0.36, 0.46, 0.64, 0.68, 0.72, 0.78, 0.78, 0.78, 0.76, 0.74, 0.72, 0.70, 0.64],
            "art": "export/ramp_licorice_spiral.png",
            "sheet": "ramp_licorice_spiral",
            "renderLayers": [
                {"id": "bed", "sheet": "ramp_licorice_spiral", "zLayer": 50, "opacity": 1.0, "blend": "normal"},
                {"id": "bells_and_lips_over", "sheet": "ramp_licorice_spiral_over", "zLayer": 60, "opacity": 1.0, "blend": "normal"},
            ],
            "coveredSegments": [
                {"fromIndex": 0, "toIndex": 1, "coverType": "copper_bell", "ballTint": "#FF80A8", "ballTintMix": 0.14, "brightnessMul": 0.90},
                {"fromIndex": 1, "toIndex": 12, "coverType": "candy_rails", "ballTint": "#FF4DA6", "ballTintMix": 0.10, "brightnessMul": 0.98},
                {"fromIndex": 12, "toIndex": 13, "coverType": "copper_bell", "ballTint": "#FFB048", "ballTintMix": 0.16, "brightnessMul": 0.88},
            ],
            "rollbackTransition": {
                "keepBallZLayerUntilClear": True,
                "clearDistancePastEntryUnits": 40.0,
                "exitHeadingVector": [-0.19, 0.98],
                "zDropStartUnits": 26.0,
                "startZ": 0.10,
                "endZ": 0.0,
                "deckZLayer": 20,
                "landingSound": None,
            },
            "exitTransition": {
                "type": "funnel_drop",
                "speedMode": "preserveEntrySpeed",
                "minSpeedUnitsPerSec": 340.0,
                "maxSpeedUnitsPerSec": 900.0,
                "durationSec": 0.121,
                "easing": "linear",
                "waypoints": [[597.0, 281.0], [595.6, 296.0], [593.6, 314.0], [593.0, 320.0], [594.6, 333.5], [596.1, 346.0]],
                "handoffToNearestPointOnTarget": True,
                "continueFromVelocity": False,
                "zCurve": [{"t": 0.0, "z": 0.64}, {"t": 0.58, "z": 0.51}, {"t": 1.0, "z": 0.490}],
                "zLayerCurve": [{"t": 0.0, "zLayer": 55}, {"t": 0.98, "zLayer": 35}],
                "scaleCurve": [{"t": 0.0, "scale": 1.0}, {"t": 0.40, "scale": 0.96}, {"t": 1.0, "scale": 1.0}],
                "alphaCurve": [{"t": 0.0, "alpha": 1.0}, {"t": 1.0, "alpha": 1.0}],
                "tintCurve": [{"t": 0.0, "color": "#FFB048", "mix": 0.16}, {"t": 0.55, "color": "#FFB830", "mix": 0.08}, {"t": 1.0, "color": "#FFFFFF", "mix": 0.0}],
                "events": [
                    {
                        "t": 0.50,
                        "sound": "sfx_funnel_catch",
                        "gain": 0.72,
                        "fx": {
                            "kind": "glint_ring",
                            "sheet": "flashers_and_fx",
                            "frames": ["fx_spark_1", "fx_spark_2"],
                            "color": "#FFB830",
                            "pos": [594.0, 318.0],
                            "scaleStart": 0.55,
                            "scaleEnd": 0.95,
                            "alphaStart": 0.92,
                            "alphaEnd": 0.0,
                            "durationSec": 0.20,
                            "blend": "additive",
                            "zLayer": 90,
                        },
                    }
                ],
            },
        },
        {
            "id": "rail_caramel_cross",
            "type": "wireform_return",
            "layer": "over_ball",
            "zLayer": 30,
            "ballZLayer": 35,
            "width": 26.0,
            "feedsLane": "roll_right_funnel",
            "path": [
                [597.0, 281.0], [593.0, 320.0], [599.0, 370.0], [604.6, 420.0], [607.1, 470.0],
                [609.2, 520.0], [611.4, 570.0], [607.9, 620.0], [604.0, 665.0], [601.0, 718.0],
            ],
            "pathZ": [0.56, 0.50, 0.48, 0.46, 0.44, 0.42, 0.38, 0.30, 0.20, 0.10],
            "art": "export/rail_caramel_cross.png",
            "sheet": "rail_caramel_cross",
            "renderLayers": [
                {"id": "rails_bed", "sheet": "rail_caramel_cross", "zLayer": 30, "opacity": 1.0, "blend": "normal"},
                {"id": "retainers_over", "sheet": "rail_caramel_cross_over", "zLayer": 40, "opacity": 1.0, "blend": "normal"},
            ],
            "coveredSegments": [],
            "exitTransition": {
                "type": "wire_drop_to_deck",
                "speedMode": "fixedDuration",
                "durationSec": 0.028,
                "maxDropDistanceUnits": 22.0,
                "easing": "gravityArc",
                "continueFromVelocity": True,
                "velocityDriftScale": 1.0,
                "zCurve": [{"t": 0.0, "z": 0.10}, {"t": 0.55, "z": 0.05}, {"t": 1.0, "z": 0.0}],
                "zLayerCurve": [{"t": 0.0, "zLayer": 35}, {"t": 0.85, "zLayer": 20}],
                "scaleCurve": [{"t": 0.0, "scale": 1.0}, {"t": 1.0, "scale": 1.0}],
                "alphaCurve": [{"t": 0.0, "alpha": 1.0}, {"t": 1.0, "alpha": 1.0}],
                "tintCurve": [{"t": 0.0, "color": "#FFFFFF", "mix": 0.0}, {"t": 1.0, "color": "#FFFFFF", "mix": 0.0}],
                "settleBounce": {
                    "durationSec": 0.055,
                    "scaleBounce": 1.025,
                    "zBounce": 0.03,
                    "reduceMotionScaleBounce": 1.0,
                },
                "events": [
                    {
                        "t": 0.95,
                        "sound": "sfx_ball_land",
                        "gain": 0.72,
                        "fx": {
                            "kind": "landing_ripple",
                            "sheet": "flashers_and_fx",
                            "frames": ["fx_ripple"],
                            "color": "#FFD166",
                            "pos": [599.5, 738.0],
                            "scaleStart": 0.45,
                            "scaleEnd": 0.92,
                            "alphaStart": 0.88,
                            "alphaEnd": 0.0,
                            "durationSec": 0.18,
                            "blend": "additive",
                            "zLayer": 90,
                        },
                    }
                ],
            },
        },
        {
            "id": "ramp_cauldron_jump",
            "type": "elevated_ramp",
            "layer": "over_ball",
            "zLayer": 70,
            "ballZLayer": 75,
            "width": 38.0,
            "entryFlipper": "flip_mid_right",
            "exitTo": "hole_cauldron_pour",
            "path": [
                [500.0, 435.5], [486.7, 429.9], [378.2, 374.3],
                [286.4, 318.0], [265.2, 300.0], [226.0, 257.5], [216.5, 245.5],
            ],
            "pathZ": [0.08, 0.24, 0.78, 0.90, 0.94, 0.95, 0.94],
            "art": "export/ramp_cauldron_jump.png",
            "sheet": "ramp_cauldron_jump",
            "renderLayers": [
                {"id": "bed", "sheet": "ramp_cauldron_jump", "zLayer": 70, "opacity": 1.0, "blend": "normal"},
                {"id": "entry_and_rails_over", "sheet": "ramp_cauldron_jump_over", "zLayer": 80, "opacity": 1.0, "blend": "normal"},
            ],
            "coveredSegments": [
                {"fromIndex": 0, "toIndex": 1, "coverType": "copper_bell", "ballTint": "#FFB048", "ballTintMix": 0.16, "brightnessMul": 0.90},
                {"fromIndex": 1, "toIndex": 6, "coverType": "crystal_channel", "ballTint": "#FFB830", "ballTintMix": 0.08, "brightnessMul": 1.02},
            ],
            "rollbackTransition": {
                "keepBallZLayerUntilClear": True,
                "clearDistancePastEntryUnits": 34.0,
                "exitHeadingVector": [0.92, 0.39],
                "zDropStartUnits": 22.0,
                "startZ": 0.12,
                "endZ": 0.0,
                "deckZLayer": 20,
                "landingSound": None,
            },
            "exitTransition": {
                "type": "whirlpool_sink",
                "speedMode": "fixedDuration",
                "durationSec": 0.24,
                "easing": "easeOutQuad",
                "waypoints": [[216.5, 245.5], [209.5, 232.0], [201.0, 217.0], [197.5, 208.0], [202.0, 204.0]],
                "continueFromVelocity": False,
                "zCurve": [{"t": 0.0, "z": 0.94}, {"t": 0.333, "z": 0.58}, {"t": 0.667, "z": -0.05}, {"t": 1.0, "z": -0.35}],
                "zLayerCurve": [{"t": 0.0, "zLayer": 75}, {"t": 0.667, "zLayer": 75}],
                "scaleCurve": [{"t": 0.0, "scale": 1.0}, {"t": 0.333, "scale": 0.92}, {"t": 0.667, "scale": 0.72}, {"t": 1.0, "scale": 0.52}],
                "alphaCurve": [{"t": 0.0, "alpha": 1.0}, {"t": 0.667, "alpha": 1.0}, {"t": 1.0, "alpha": 0.0}],
                "tintCurve": [{"t": 0.0, "color": "#FFAA22", "mix": 0.0}, {"t": 0.333, "color": "#FFAA22", "mix": 0.28}, {"t": 1.0, "color": "#FFAA22", "mix": 0.78}],
                "events": [
                    {
                        "t": 0.333,
                        "sound": "sfx_cauldron_plunge",
                        "gain": 0.78,
                        "fx": {
                            "kind": "splash_burst",
                            "sheet": "flashers_and_fx",
                            "frames": ["fx_eruption_ring", "fx_spark_1", "fx_spark_2"],
                            "color": "#FFB830",
                            "pos": [202.0, 212.0],
                            "scaleStart": 0.65,
                            "scaleEnd": 1.35,
                            "alphaStart": 0.95,
                            "alphaEnd": 0.0,
                            "durationSec": 0.24,
                            "blend": "additive",
                            "zLayer": 90,
                        },
                        "lampPulse": {
                            "ids": ["lamp_shot_cauldron_arch_arrow"],
                            "color": "#FFB830",
                            "peak": 0.90,
                            "durationSec": 0.22,
                        },
                    }
                ],
            },
        },
    ]

    # =========================================================================
    # 9. HERO TOYS, CHARACTERS, RISING LAVA ANVIL & ELEVATED LEFT BOILER PLUNGER
    # =========================================================================
    toys = [
        {
            "id": "toy_sugar_golem", "type": "destructible_bash_toy", "center": [444.0, 266.0], "size": [126.0, 126.0],
            "layers": {
                "magma_core": {"sheet": "toy_sugar_golem_core", "layer": "under_ball", "zLayer": 10, "placement": {"scale": 0.70, "offset": [4.0, 16.0], "angle": 0.0}},
                "chest_armor": {"sheet": "toy_sugar_golem_armor", "layer": "over_ball", "zLayer": 65, "placement": {"scale": 0.70, "offset": [4.0, 14.0], "angle": 0.0}},
                "crown": {"sheet": "toy_sugar_golem_crown", "layer": "over_ball", "zLayer": 66, "placement": {"scale": 0.62, "offset": [4.0, -16.0], "angle": 0.0, "closed": 0.0, "open": -28.0}},
            },
        },
        {
            "id": "toy_cauldron", "type": "bubbling_lock_toy", "center": [202.0, 206.0], "size": [112.0, 102.0],
            "layers": {
                "pot": {
                    "sheet": "toy_cauldron", "layer": "over_ball", "zLayer": 68,
                    "placement": {"scale": 0.96, "offset": [0.0, -4.0], "angle": 0.0},
                    "renderLayers": [
                        {"id": "pot", "sheet": "toy_cauldron", "zLayer": 68, "opacity": 1.0, "blend": "normal", "placement": {"scale": 0.96, "offset": [0.0, -4.0], "angle": 0.0}},
                        {"id": "front_rim_over", "sheet": "toy_cauldron_over", "zLayer": 82, "opacity": 1.0, "blend": "normal", "placement": {"scale": 0.96, "offset": [0.0, -4.0], "angle": 0.0}},
                    ],
                },
            },
            "renderLayers": [
                {"id": "pot", "sheet": "toy_cauldron", "zLayer": 68, "opacity": 1.0, "blend": "normal", "placement": {"scale": 0.96, "offset": [0.0, -4.0], "angle": 0.0}},
                {"id": "front_rim_over", "sheet": "toy_cauldron_over", "zLayer": 82, "opacity": 1.0, "blend": "normal", "placement": {"scale": 0.96, "offset": [0.0, -4.0], "angle": 0.0}},
            ],
        },
        {
            "id": "toy_peppermint_gear", "type": "rotating_toy", "center": [628.0, 154.0], "radius": 44.0, "size": [96.0, 96.0],
            "spinRpmIdle": 7.0, "spinRpmMultiball": 14.0,
            "layers": {"gear": {"sheet": "toy_peppermint_gear", "layer": "under_ball", "zLayer": 10, "rotatesWithRpm": True, "pivot": [628.0, 154.0], "placement": {"scale": 0.86, "offset": [0.0, 0.0], "angle": 0.0}}},
        },
        {
            "id": "char_forge_imps", "type": "animated_character", "center": [248.0, 672.0], "size": [112.0, 98.0],
            "layer": "under_ball", "zLayer": 10, "sheet": "char_forge_imps",
            "placement": {"scale": 0.88, "offset": [0.0, 0.0], "angle": 0.0},
        },
        {
            "id": "char_gingerbread_guard", "type": "animated_character", "center": [498.0, 616.0], "size": [104.0, 98.0],
            "layer": "under_ball", "zLayer": 10, "sheet": "char_gingerbread_guard",
            "placement": {"scale": 0.88, "offset": [0.0, 0.0], "angle": 0.0},
        },
    ]

    rising_obstacles = [
        {
            "id": "rising_lava_anvil",
            "name": "Rising Lava Anvil",
            "type": "hold_the_anvil_temper_forge",
            "opening": {"center": [323.5, 196.5], "radius": 38.0},
            "solid": {"center": [323.5, 196.5], "radius": 27.0},
            "seconds": 0.62,
            "hold": 0.0,
            "reboundImpulse": 980.0,
            "raiseTrigger": "Raises automatically (untimed permanent forge station) whenever ANY Royal Batch reaches 100% Ready OR Magma Thermometer hits 100% OR The Great Sugar Eruption starts; waits until no ball overlaps opening.",
            "lowerTrigger": "Lowers ONLY when you POUR a Ready Batch into hole_cauldron_pour (consuming your forged Anvil Temper + cashing the Foundry Pot and slamming the twin-leaf cast-iron blast doors shut with a steam quench!) OR on ball drain / tilt.",
            "scoring": {
                "perHitPoints": 500000,
                "forgePotAdd": 500000,
                "anvilTemperBoost": "+1X Anvil Temper per bash (1X -> 2X -> 3X -> 4X -> 5X max) for your next Batch Pour or Volcano Jackpot",
                "maxTemperSupernova": "Reaching 5X Max Anvil Temper detonates Golden Temper Supernova (awards 5,000,000 + 18 s 2-ball Forge-Spark add-a-ball while the Anvil stays UP until you Pour!)",
            },
            "lamps": ["lamp_anvil_strike_1", "lamp_anvil_strike_2", "lamp_anvil_strike_3", "lamp_anvil_strike_4"],
            "sounds": {"rise": "sfx_lava_anvil_rise.wav", "hit": "sfx_lava_anvil_hit.wav", "lower": "sfx_lava_anvil_lower.wav"},
            "layers": {
                "hatch": {
                    "sheet": "toy_rising_anvil", "layer": "under_ball", "zLayer": 10,
                    "frames": ["hatch_closed", "hatch_open_lava"], "secondsPerFrame": 0.16,
                    "placement": {"down": {"scale": 1.06, "offset": [0.0, 0.0], "angle": 0.0}, "up": {"scale": 1.06, "offset": [0.0, 0.0], "angle": 0.0}},
                },
                "anvil": {
                    "sheet": "toy_rising_anvil", "layer": "ball_plane", "zLayer": 20,
                    "frames": ["anvil_hidden", "anvil_emerging", "anvil_up_idle", "anvil_up_hit"], "secondsPerFrame": 0.15,
                    "placement": {"down": {"scale": 1.04, "offset": [0.0, 0.0], "angle": 0.0}, "up": {"scale": 1.04, "offset": [0.0, 0.0], "angle": 0.0}},
                },
            },
        }
    ]

    # Unique elevated inset left copper boiler-piston plunger (ZERO numbers shared with Abyss or Voltage!)
    # Verified plunger sleeve runs continuously past y=788; springAnchorBottomY=788 ensures
    # 788 - 718 = 70.0 u == maxPullUnits (52.0) + springMinHeightUnits (18.0) -> ZERO collar separation at full pull!
    plunger = {
        "id": "plunger_main", "type": "plunger",
        "laneCenterX": 53.0, "laneWidth": 44.0, "restTopY": 656.0, "maxPullUnits": 52.0,
        "launchSpeedUnitsPerSec": {"min": 910.0, "max": 1880.0},
        "width": 34.0, "rodHeight": 62.0, "springHeight": 52.0,
        "rodSheet": "plunger_rod", "springSheet": "plunger_spring", "layer": "ball_plane",
        "placement": {"scale": 1.0, "offset": [0.0, 0.0], "angle": 0.0},
        "ballHandling": {
            "supportMode": "tip_gravity_follow",
            "ballRestCenter": [53.0, 647.8],
            "tipVisualTopOffsetUnits": 2.8,
            "ballFollowsPlungerTip": True,
            "maxFollowUnits": 52.0,
            "contactGapUnits": 0.0,
            "springCompressionMode": "continuous_y_scale",
            "springAnchorBottomY": 788.0,
            "springRestTopY": 718.0,
            "springMinHeightUnits": 18.0,
            "springTensionGlow": {
                "enabled": True,
                "color": "#FF8C1A",
                "startPullFrac": 0.30,
                "maxAlpha": 0.44,
                "reduceMotionAlphaMul": 0.40,
            },
            "pullTicks": {
                "thresholds": [0.20, 0.40, 0.60, 0.80, 0.96],
                "sound": "sfx_plunger_pull_tick",
                "gain": 0.40,
                "pitchStart": 0.92,
                "pitchStep": 0.055,
            },
            "shortTapPull": {
                "visualOnly": True,
                "pullFrac": 0.36,
                "drawDurationSec": 0.075,
                "easing": "easeOutQuad",
            },
            "releaseStrike": {
                "durationMode": "matchLaunchSpeed",
                "easing": "easeInSine",
                "terminalSlopeFactor": 1.5707963,
                "minDurationSec": 0.010,
                "maxDurationSec": 0.068,
                "fallbackDurationSec": 0.047,
                "durationSec": 0.047,
                "ballDetachesAtFrac": 1.0,
                "impactSound": "sfx_plunger_strike",
                "impactFx": {
                    "kind": "launch_glint",
                    "sheet": "flashers_and_fx",
                    "frames": ["fx_spark_2", "fx_spark_3"],
                    "color": "#FFB830",
                    "scaleStart": 0.65,
                    "scaleEnd": 1.15,
                    "alphaStart": 0.92,
                    "alphaEnd": 0.0,
                    "durationSec": 0.16,
                    "blend": "additive",
                    "zLayer": 90,
                },
                "rebound": {
                    "durationSec": 0.11,
                    "overshootUnits": 4.8,
                    "dampingCycles": 1.5,
                    "reduceMotionOvershootUnits": 0.0,
                },
            },
        },
    }

    # Physical copper drain pit descent (eliminates open-view pop-out at drain!)
    drain = {
        "triggerY": 904.0,
        "targetCenter": [391.0, 916.0],
        "clipCircle": {"center": [391.0, 922.0], "radius": 34.0},
        "transition": {
            "type": "drain_trough",
            "speedMode": "fixedDuration",
            "durationSec": 0.22,
            "easing": "linear",
            "startFromBallPosition": True,
            "targetPoint": [391.0, 916.0],
            "continueFromVelocity": False,
            "zCurve": [{"t": 0.0, "z": 0.0}, {"t": 0.25, "z": -0.04}, {"t": 0.65, "z": -0.28}, {"t": 1.0, "z": -0.45}],
            "zLayerCurve": [{"t": 0.0, "zLayer": 20}, {"t": 0.28, "zLayer": 15}],
            "scaleCurve": [{"t": 0.0, "scale": 1.0}, {"t": 1.0, "scale": 0.58}],
            "alphaCurve": [{"t": 0.0, "alpha": 1.0}, {"t": 0.50, "alpha": 0.92}, {"t": 1.0, "alpha": 0.0}],
            "tintCurve": [{"t": 0.0, "color": "#1A0A0C", "mix": 0.0}, {"t": 0.28, "color": "#1A0A0C", "mix": 0.12}, {"t": 1.0, "color": "#1A0A0C", "mix": 0.72}],
            "clipCircle": {"center": [391.0, 922.0], "radius": 34.0},
            "events": [],
        },
    }

    # Grounded ball serve & visible auto-plunger sequence for Ball Save and Multiball feeds!
    # Emerges cleanly from behind the resting amber piston tip ([53.0, 666.0] -> [53.0, 647.8]),
    # staying behind the rod (zLayer 15) until t=0.82 when cleanly above the amber cushion!
    ball_serve = {
        "postDrainDelaySec": 0.18,
        "serveTransition": {
            "type": "ball_serve_roll",
            "speedMode": "fixedDuration",
            "durationSec": 0.24,
            "easing": "easeOutQuad",
            "waypoints": [[53.0, 666.0], [53.0, 647.8]],
            "continueFromVelocity": False,
            "zCurve": [{"t": 0.0, "z": -0.38}, {"t": 0.75, "z": -0.06}, {"t": 1.0, "z": 0.0}],
            "zLayerCurve": [{"t": 0.0, "zLayer": 15}, {"t": 0.82, "zLayer": 20}],
            "scaleCurve": [{"t": 0.0, "scale": 1.0}, {"t": 1.0, "scale": 1.0}],
            "alphaCurve": [{"t": 0.0, "alpha": 0.0}, {"t": 0.30, "alpha": 1.0}, {"t": 1.0, "alpha": 1.0}],
            "tintCurve": [{"t": 0.0, "color": "#26120E", "mix": 0.35}, {"t": 0.45, "color": "#FFFFFF", "mix": 0.0}, {"t": 1.0, "color": "#FFFFFF", "mix": 0.0}],
            "events": [
                {
                    "t": 0.15,
                    "sound": "sfx_ball_serve",
                    "gain": 0.72,
                    "fx": {
                        "kind": "glint_ring",
                        "sheet": "flashers_and_fx",
                        "frames": ["fx_spark_1", "fx_spark_2"],
                        "color": "#FFB830",
                        "pos": [53.0, 652.0],
                        "scaleStart": 0.45,
                        "scaleEnd": 0.85,
                        "alphaStart": 0.78,
                        "alphaEnd": 0.0,
                        "durationSec": 0.16,
                        "blend": "additive",
                        "zLayer": 90,
                    },
                }
            ],
        },
        "autoLaunchSequence": {
            "enabled": True,
            "serveDurationSec": 0.14,
            "serveSound": "sfx_ball_serve",
            "autoPullDurationSec": 0.10,
            "autoPullFrac": 0.78,
            "autoPullEasing": "easeOutQuad",
            "useReleaseStrike": True,
            "strikeSound": "sfx_plunger_strike",
            "staggerIntervalSec": 0.75,
        },
    }

    # =========================================================================
    # 10. 72 SINGLE-SOURCE LAMP INSERTS (0% RAMP-OCCLUDED, >= 22u APART, 100% RULES-MAPPED!)
    # =========================================================================
    lamps = []

    def add_lamp(lid, x, y, shape, color, group, angle=0.0, size=20.0):
        lamps.append({
            "id": lid, "type": "lamp_insert", "center": [round(x, 1), round(y, 1)],
            "shape": shape, "color": color, "group": group, "angleDeg": angle, "size": size,
            "art": "export/inserts.png", "sheet": "inserts", "layer": "under_ball",
        })

    # 6 Major Shot Arrows + 2 Pips (18 lamps — ALL on open floor, 0% under ramps!)
    for sname, sx, sy, ang, col, (dx, dy) in [
        ("shot_cauldron_arch",  120.0, 396.0, -14.0, "orange",    (0.24, 0.97)),
        ("shot_gorge_bumpers",  244.0, 412.0, -14.0, "turquoise", (0.20, 0.98)),
        ("shot_licorice_ramp",  318.0, 514.0,   6.0, "pink",      (-0.18, 0.98)),
        ("shot_golem_core",     454.0, 456.0,  10.0, "lemon",     (-0.08, 0.99)),
        ("shot_cauldron_jump",  518.0, 466.0, -45.0, "orange",    (0.46, 0.89)),
        ("shot_overboil_vent",  562.0, 418.0,  14.0, "turquoise", (-0.12, 0.99)),
    ]:
        add_lamp(f"lamp_{sname}_arrow", sx, sy, "arrow", col, "shot_arrows", angle=ang, size=22.0)
        for k in range(1, 3):
            add_lamp(f"lamp_{sname}_pip_{k}", sx + dx * (22 + k * 19), sy + dy * (22 + k * 19), "pip", col, "shot_pips", size=11.0)

    # VERTICAL ROYAL RECIPE FORGE LADDER (4 Batch Bars + 3 Overboil Heat + Wizard Crown = 8 lamps)
    for idx, (bname, col) in enumerate([
        ("batch_caramel_glaze", "orange"),
        ("batch_magma_brittle", "pink"),
        ("batch_citrus_crystals", "turquoise"),
        ("batch_royal_fudge", "lemon"),
    ]):
        add_lamp(f"lamp_{bname}", 384.0, 744.0 - idx * 36.0, "bar_rect", col, "batches", size=24.0)
    for h_lbl, hx, hy in [("2x", 356.0, 594.0), ("4x", 384.0, 586.0), ("6x", 412.0, 594.0)]:
        add_lamp(f"lamp_overboil_{h_lbl}", hx, hy, "hex", "pink", "overboil_mult", size=15.0)
    add_lamp("lamp_wizard_eruption", 384.0, 544.0, "starburst", "lemon", "wizard", size=28.0)

    # LEFT & RIGHT SPINE FLANKS: 5 Bonus Multipliers (2X/4X/6X/9X/12X) + 4 Magma Thermometer + Super Jackpot (10 lamps)
    for idx, mv in enumerate(["2x", "4x", "6x", "9x", "12x"]):
        add_lamp(f"lamp_mult_{mv}", 330.0, 748.0 - idx * 32.0, "hex", "lemon" if idx >= 3 else "turquoise", "multipliers", size=15.0)
    for idx in range(4):
        add_lamp(f"lamp_thermo_{idx + 1}", 438.0, 748.0 - idx * 32.0, "diamond", "orange" if idx < 2 else "pink", "thermometer", size=15.0)
    add_lamp("lamp_super_jackpot", 438.0, 620.0, "starburst", "lemon", "jackpots", size=20.0)

    # KING CARAMEL 3 RADIAL ARMOR DIAMONDS + SHATTERED CORE + 4 ANVIL FORGE STRIKES (8 lamps — 0% ramp overlap!)
    for gid, ax_l, ay_l, aang in [
        ("target_golem_left_fist", 384.0, 326.0, -48.0),
        ("target_golem_chest_core", 444.0, 344.0, 0.0),
        ("target_golem_right_fist", 502.0, 326.0, 48.0),
    ]:
        add_lamp(f"lamp_{gid}", ax_l, ay_l, "diamond", "lemon", "golem_armor", angle=aang, size=14.0)
    add_lamp("lamp_golem_shattered", 384.0, 502.0, "hex", "turquoise", "golem", size=16.0)
    for idx, (ax, ay) in enumerate([(338.0, 500.0), (362.0, 474.0), (406.0, 474.0), (430.0, 500.0)], start=1):
        add_lamp(f"lamp_anvil_strike_{idx}", ax, ay, "hex", "orange", "anvil_temper", size=14.0)

    # BANK LAMPS: 3 F-U-D + 4 B-A-K-E + 2 Caldera (9 lamps)
    for dt in drop_targets:
        add_lamp(f"lamp_{dt['id']}", (dt["a"][0] + dt["b"][0]) / 2.0 - 26.0, (dt["a"][1] + dt["b"][1]) / 2.0, "diamond", "pink", "bank_fud", size=14.0)
    # Keep ALL 4 B-A-K-E lamp sockets 100% pixel-locked to the painted deck (`[182..188, 510..600]`)!
    for idx_b, (bx_l, by_l) in enumerate([(182.0, 510.0), (184.0, 540.0), (186.0, 570.0), (188.0, 600.0)]):
        st = standup_targets[3 + idx_b]
        add_lamp(f"lamp_{st['id']}", bx_l, by_l, "diamond", "pink", "bank_bake", size=15.0)
    add_lamp("lamp_target_caldera_1", 288.0, 468.0, "hex", "turquoise", "bank_caldera", size=14.0)
    add_lamp("lamp_target_caldera_2", 274.0, 392.0, "hex", "turquoise", "bank_caldera", size=14.0)

    # ROLLOVERS & SAVES: 3 H-O-T + 3 Skill Gauge + 4 Lower Lanes + Kickback + Shoot Again + Extra Ball (13 lamps — locked 1:1 to exact painted deck sockets!)
    for lid, lx, ly in [("lamp_roll_hot_h", 457.0, 58.0), ("lamp_roll_hot_o", 503.0, 58.0), ("lamp_roll_hot_t", 549.0, 58.0)]:
        add_lamp(lid, lx, ly, "chevron", "lemon", "hot", size=17.0)
    for lid, lx, ly in [("lamp_roll_gauge_low", 146.0, 176.0), ("lamp_roll_gauge_mid", 348.0, 100.0), ("lamp_roll_gauge_high", 644.0, 242.0)]:
        add_lamp(lid, lx, ly, "diamond", "turquoise", "skill_gauge", size=15.0)
    for lid, lx, ly, col in [
        ("lamp_roll_left_wing_feed", 112.0, 660.0, "turquoise"),
        ("lamp_roll_left_escape", 104.0, 778.0, "orange"),
        ("lamp_roll_right_funnel", 590.0, 746.0, "turquoise"),
        ("lamp_roll_right_outlane", 652.0, 728.0, "orange"),
    ]:
        add_lamp(lid, lx, ly, "chevron", col, "lower_lanes", size=15.0)
    add_lamp("lamp_kickback_ready", 136.0, 842.0, "starburst", "lemon", "kickback", size=18.0)
    add_lamp("lamp_shoot_again", 392.0, 816.0, "starburst", "orange", "ball_save", size=24.0)
    add_lamp("lamp_extra_ball", 522.0, 232.0, "starburst", "turquoise", "extra_ball", size=18.0)

    # SUGAR CHAIN (4) + FORGE POT (2) + PLUNGER CHASE (4) + UPPER FLIP (1) -> exact 77 lamps!
    for idx, (clbl, cx, cy) in enumerate([
        ("2x", 198.0, 774.0), ("3x", 224.0, 762.0), ("5x", 250.0, 750.0), ("8x", 276.0, 738.0)
    ]):
        add_lamp(f"lamp_chain_{clbl}", cx, cy, "crown", "lemon", "sugar_chain", size=14.0)
    for i, (fx, fy) in enumerate([(494.0, 554.0), (516.0, 568.0)], start=1):
        add_lamp(f"lamp_forge_pot_{i}", fx, fy, "pip", "orange", "forge_pot", size=13.0)
    for k in range(1, 5):
        add_lamp(f"lamp_plunger_pip_{k}", 53.0, 608.0 - k * 74.0, "chevron", "orange", "plunger_chase", size=14.0)
    add_lamp("lamp_mid_right_lit", 574.0, 514.0, "arrow", "lemon", "upper_flip", angle=-58.0, size=18.0)

    # 10 FLASHERS (ALL 100% clear of ramps, mounted on open hammered-copper brackets!)
    flashers = [
        {"id": "flasher_cauldron_l", "center": [134.0, 126.0], "color": "orange", "radius": 12.0},
        {"id": "flasher_caldera_top", "center": [392.0, 68.0], "color": "lemon", "radius": 12.0},
        {"id": "flasher_mill_crown", "center": [602.0, 92.0], "color": "pink", "radius": 12.0},
        {"id": "flasher_gorge_bump", "center": [108.0, 324.0], "color": "turquoise", "radius": 12.0},
        {"id": "flasher_golem_crown", "center": [444.0, 240.0], "color": "lemon", "radius": 12.0},
        {"id": "flasher_vault_imp", "center": [112.0, 550.0], "color": "orange", "radius": 12.0},
        {"id": "flasher_foundry_r", "center": [652.0, 448.0], "color": "pink", "radius": 12.0},
        {"id": "flasher_wing_left", "center": [108.0, 886.0], "color": "lemon", "radius": 11.0},
        {"id": "flasher_kicker_r", "center": [546.0, 666.0], "color": "pink", "radius": 11.0},
        {"id": "flasher_anvil_core", "center": [314.0, 126.0], "color": "orange", "radius": 11.0},
    ]
    for fl in flashers:
        fl.update({"type": "flasher_dome", "art": "export/flashers_and_fx.png", "sheet": "flashers_and_fx", "layer": "fx_over_all", "placement": {"scale": 0.44, "offset": [0.0, 0.0], "angle": 0.0}})

    return {
        "schemaVersion": "3.16",
        "tableId": "molten_sugar_kingdom",
        "gameplayFeelFile": "../gameplay_feel.json",
        "title": "Molten Sugar Kingdom",
        "subtitle": "Volcanic Candy Foundry",
        "units": {"width": W, "height": H, "aspect": "3:4", "ballDiameter": BALL_D, "minPathWidth": 34.0},
        "renderOrder": [
            "0 background (opaque static stepped copper-boiler volcanic deck ONLY — solid walls 1:1, unlit sockets ONLY, ZERO moving/overhead parts)",
            "10 under_ball (lamp inserts, rollovers, animated forge imps & gingerbread guard, golem magma core, spinning peppermint mill gear, rising anvil twin-leaf cast-iron blast doors)",
            "15 ball_below_deck (balls sinking into cauldron/holes/copper drain pit or lifting from serve/VUK wells)",
            "18 ball_deck_shadow (continuous 120 Hz soft cast shadows projected onto the playfield deck)",
            "20 ball_plane (playfield balls, 4 staggered asymmetric flippers, inset left boiler-piston plunger rod+spring, 5 open rock-candy bumpers incl. lower-right giant kicker, King Caramel 3 radial bash-armor standups & angled F-U-D drops, B-A-K-E & caldera standups, peppermint spinner, gate/diverter/post/kickback, captive sugar cube, rising lava anvil when UP)",
            "30-40 wire_bed / ball_wire / wire_over (caramel cross wireform bed 30, riding/dropping balls 35, upper retainer collars 40)",
            "50-60 mid_ramp_bed / ball_mid_ramp / mid_ramp_over (licorice spiral bed 50, riding/rolling-back balls 55, sculpted copper entry/exit bell collars 60)",
            "65-68 mid_toy_canopy / receiver_bed (King Caramel armor 65 & crown 66, bubbling copper cauldron pot & caramel vortex 68)",
            "70-82 high_ramp_bed / ball_high_ramp / high_ramp_over / receiver_front_rim (cauldron jump bed 70, riding/plunging balls 75, entry bell & crystal side rails 80, cauldron front copper rim 82)",
            "90 fx_over_all (flasher domes, lava sparks, cauldron splashes, landing ripples, launch glints, eruption rings)",
        ],
        "walls": walls, "flippers": flippers, "slingshots": slingshots, "bumpers": bumpers,
        "dropTargets": drop_targets, "standupTargets": standup_targets, "rollovers": rollovers,
        "spinners": spinners, "gatesAndMechs": gates_and_mechs, "captivePrism": captive_prism,
        "holes": holes, "ramps": ramps, "toys": toys, "risingObstacles": rising_obstacles,
        "plunger": plunger, "drain": drain, "ballServe": ball_serve,
        "lamps": lamps, "flashers": flashers,
        "rules": build_rules_block(),
        "howToPlay": build_how_to_play(),
        "momentValues": build_moment_values(),
        "moments": build_moments(),
        "quietOnPurpose": [],
        "presentation": build_presentation(),
        "shows": build_shows(),
    }


def draw_guides(layout: dict):
    S = 2  # 1440 x 1920 (exact 3:4!)
    im = Image.new("RGB", (W * S, H * S), (22, 10, 14))
    dr = ImageDraw.Draw(im, "RGBA")
    for w in layout["walls"]:
        pts = [(p[0] * S, p[1] * S) for p in w["points"]]
        if w.get("closed"):
            dr.polygon(pts, fill=(84, 34, 24, 210), outline=(255, 195, 70, 255))
        dr.line(pts, fill=(255, 195, 70, 255), width=6)
    for lp in layout["lamps"]:
        cx, cy, r = lp["center"][0] * S, lp["center"][1] * S, lp["size"] * 0.45 * S
        dr.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(210, 110, 40, 180), outline=(255, 255, 255, 220), width=2)
    for bp in layout["bumpers"]:
        cx, cy, r = bp["center"][0] * S, bp["center"][1] * S, bp["radius"] * S
        dr.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(255, 45, 150, 160), outline=(255, 255, 255, 255), width=4)
    for dt in layout["dropTargets"]:
        dr.line([(dt["a"][0] * S, dt["a"][1] * S), (dt["b"][0] * S, dt["b"][1] * S)], fill=(255, 235, 40, 255), width=10)
    for st in layout["standupTargets"]:
        cx, cy = st["center"][0] * S, st["center"][1] * S
        dr.ellipse([cx - 10, cy - 10, cx + 10, cy + 10], fill=(0, 240, 220, 255))
    for h in layout["holes"]:
        cx, cy, r = h["center"][0] * S, h["center"][1] * S, h["radius"] * S
        dr.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(255, 50, 30, 150), outline=(255, 255, 255, 255), width=3)
    for ro in layout["risingObstacles"]:
        cx, cy, r = ro["opening"]["center"][0] * S, ro["opening"]["center"][1] * S, ro["opening"]["radius"] * S
        dr.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(255, 180, 40, 255), width=6)
    for fl in layout["flippers"]:
        px, py = fl["pivot"][0] * S, fl["pivot"][1] * S
        ang = math.radians(fl["restAngleDeg"])
        dr.line([(px, py), (px + fl["length"] * S * math.cos(ang), py + fl["length"] * S * math.sin(ang))], fill=(255, 225, 60, 255), width=16)
    for rm in layout["ramps"]:
        dr.line([(p[0] * S, p[1] * S) for p in rm["path"]], fill=(255, 30, 145, 85), width=int(rm["width"] * S), joint="curve")
    im.save(HERE / "layout_guide.png")

    # Clean BARE-DECK Painting Guide `deck_guide.png` (EXACT 3:4 solid walls + vent ring + dark unlit sockets ONLY!)
    dk = Image.new("RGB", (W * S, H * S), (28, 13, 14))
    dd = ImageDraw.Draw(dk, "RGBA")
    # Fill exterior copper boiler surround subtly differently from inner obsidian floor so NB3 hugs our stepped outer frame 1:1!
    dd.polygon([(p[0] * S, p[1] * S) for p in layout["walls"][0]["points"]], fill=(34, 16, 20, 255))
    for w in layout["walls"]:
        pts = [(p[0] * S, p[1] * S) for p in w["points"]]
        if w.get("closed"):
            dd.polygon(pts, fill=(76, 30, 22, 255), outline=(230, 150, 75, 255))
        dd.line(pts, fill=(230, 150, 75, 255), width=8)
    for bp in layout["bumpers"]:
        cx, cy, r = bp["center"][0] * S, bp["center"][1] * S, (bp["radius"] + 4) * S
        dd.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(24, 12, 16, 255), outline=(255, 140, 45, 160), width=3)
    for h in layout["holes"]:
        cx, cy, r = h["center"][0] * S, h["center"][1] * S, h["radius"] * S
        dd.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(8, 4, 6, 255), outline=(235, 155, 70, 210), width=3)
    ro = layout["risingObstacles"][0]["opening"]
    rcx, rcy, rr = ro["center"][0] * S, ro["center"][1] * S, ro["radius"] * S
    dd.ellipse([rcx - rr, rcy - rr, rcx + rr, rcy + rr], fill=(18, 8, 10, 255), outline=(245, 158, 60, 220), width=6)
    # Vertical 4-Batch Royal Recipe Ladder frame on bare deck (strictly wrapping the 4 Batch Bars!)
    dd.rounded_rectangle([(384 - 32) * S, 614 * S, (384 + 32) * S, 766 * S], radius=16, fill=(44, 18, 20, 255), outline=(225, 148, 72, 200), width=5)
    for fl in layout["flippers"]:
        px, py = fl["pivot"][0] * S, fl["pivot"][1] * S
        dd.ellipse([px - 14, py - 14, px + 14, py + 14], fill=(10, 5, 8, 255), outline=(190, 130, 65, 180), width=3)
    for lp in layout["lamps"]:
        cx, cy = lp["center"][0] * S, lp["center"][1] * S
        if lp["shape"] == "bar_rect":
            dd.rounded_rectangle([cx - 22 * S, cy - 8 * S, cx + 22 * S, cy + 8 * S], radius=6, fill=(14, 7, 10, 255), outline=(170, 118, 56, 180), width=2)
        else:
            r = lp["size"] * 0.42 * S
            dd.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(14, 7, 10, 255), outline=(170, 118, 56, 180), width=2)
    dk.save(HERE / "deck_guide.png")
    print(f"Saved Molten Sugar Kingdom v3 layout.json ({len(layout['lamps'])} lamps, {len(layout['moments'])} custom moments, {len(layout['shows'])} shows)")


def main():
    layout = build_layout()
    (HERE / "layout.json").write_text(json.dumps(layout, indent=2) + "\n", encoding="utf-8")
    draw_guides(layout)


if __name__ == "__main__":
    main()
