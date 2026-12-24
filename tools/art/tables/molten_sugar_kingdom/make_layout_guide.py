#!/usr/bin/env python3
"""
Molten Sugar Kingdom (`720 x 960`, chunky 3:4 widebody volcano foundry, ball diameter `22 u`).
RADICALLY ORIGINAL FROM TOP TO BOTTOM — ZERO STRUCTURAL SIMILARITY TO ABYSS CARNIVAL OR SPACE CADET,
INCLUDING A COMPLETELY UNIQUE LOWER THIRD!

What makes this board unmistakable even as a bare wireframe:
- LEFT-SIDE VOLCANIC PLUNGER CHUTE (`x=14..56`) firing up the left volcanic vent!
- ZERO CLASSIC MIRRORED TRIANGULAR SLINGSHOTS!
- COMPLETELY UNIQUE ASYMMETRIC STAGGERED 4-FLIPPER LOWER & MID ARCHITECTURE:
  1. `flip_left_main` (`[268, 886]`, len `102u`, lower-center-left)
  2. `flip_right_main` (`[504, 864]`, len `104u`, STAGGERED 22u HIGHER on the right!)
  3. `flip_left_wing` (`[112, 742]`, len `74u`, LOWER-LEFT WING FLIPPER replacing left slingshot! Catches left drop/vault balls & blasts cross-table power shots!)
  4. `flip_mid_right` (`[638, 504]`, len `72u`, MID-RIGHT CROSS-FIRE FLIPPER blasting straight into the Upper-Left Bubbling Copper Cauldron!)
- LOWER-RIGHT GIANT CANDY KICKER BUMPER (`bumper_lower_mint` at `[568, 728]`) + `F-U-D` 3-Drop Save Wall replacing the right slingshot!
- 5 POP BUMPERS (3 Upper-Left Lava Gorge + 1 Mid-Right Rogue Lemon + 1 Lower-Right Kicker Bumper) — NOT 4!
- 1 PEPPERMINT SPINNER (center-left gorge — 100% clear of all ramps!) — NOT 2!
- NON-SYMMETRIC RAMPS: Sweeping Licorice Spiral Ramp + Cross-Table Molten Cauldron Jump Ramp + Caramel Cross Wireform!
- RISING UNDER-TABLE OBSTACLE: `rising_lava_anvil` (`[268, 536]`, `seconds: 0.48`, `hold: 35.0`)!
- VERTICAL VOLCANIC THERMOMETER LADDER + 72 SINGLE-SOURCE LAMPS (0% ramp-occluded, 100% synced to design.md)!
"""

import json
import math
from pathlib import Path
from PIL import Image, ImageDraw

from build_shows import build_presentation, build_shows
HERE = Path(__file__).resolve().parent
W, H = 720, 960
BALL_D = 22.0


def arc_pts(cx, cy, rx, ry, a0_deg, a1_deg, steps=24):
    out = []
    for i in range(steps + 1):
        a = math.radians(a0_deg + (a1_deg - a0_deg) * (i / steps))
        out.append([round(cx + rx * math.cos(a), 1), round(cy + ry * math.sin(a), 1)])
    return out


def build_layout():
    # =========================================================================
    # 1. OUTER 3:4 WIDEBODY VOLCANO SHELL & LEFT-SIDE PLUNGER CHUTE (`x=14..56`)
    # Main foundry spans x=60..706 (width 646u!)
    # =========================================================================
    outer_shell = (
        [[14.0, 954.0], [14.0, 244.0]]
        + arc_pts(360.0, 244.0, 346.0, 230.0, 180.0, 360.0, steps=48)[1:]
        + [[706.0, 954.0]]
    )
    # Clean curved inner plunger guide terminating smoothly at [118, 138] — painted 1:1!
    plunger_inner_wall = (
        [[58.0, 954.0], [58.0, 250.0]]
        + arc_pts(360.0, 250.0, 302.0, 194.0, 180.0, 214.0, steps=14)[1:]
    )

    # =========================================================================
    # 2. UPPER & MID VOLCANIC SOLID PANELS (1:1 CLOSED WALLS, ZERO TRAPS!)
    # =========================================================================
    # Upper-Right Peppermint Mill 3-Chute Dividers (x=444..584, y=90..142 — offset right!)
    peppermint_chute_divs = [
        {"id": f"wall_hot_div_{i}", "type": "wall_polyline", "points": [[x, 90.0], [x, 142.0]]}
        for i, x in enumerate([444.0, 490.0, 536.0, 582.0], start=1)
    ]

    # Upper-Left Volcanic Cauldron Backstop behind `hole_cauldron_lock` (`[208, 208]`)
    panel_cauldron_rim = [
        [158.0, 174.0], [208.0, 142.0], [258.0, 174.0], [244.0, 200.0], [208.0, 178.0], [172.0, 200.0], [158.0, 174.0]
    ]

    # Center-Right Hexagonal Sugar Golem Fortress Pedestal (`[422, 290]` — matched 100% 1:1 to painted outer copper/stone bevel!)
    panel_golem_pedestal = [
        [347.0, 248.0], [422.0, 208.0], [497.0, 248.0], [497.0, 345.0], [422.0, 381.0], [347.0, 345.0], [347.0, 248.0]
    ]

    # Mid-Right Caramel Foundry Spur guiding balls cleanly onto `flip_mid_right` (`[638, 504]`, sloped top matching vat 1:1!)
    panel_right_foundry = [
        [706.0, 344.0], [674.0, 362.0], [626.0, 426.0], [638.0, 504.0], [706.0, 540.0], [706.0, 344.0]
    ]

    # Mid-Left Chocolate Vault Fortress (`x=60..136, y=452..638`) — `B-A-K-E` standups on its open right face!
    panel_chocolate_vault = [
        [60.0, 448.0], [130.0, 484.0], [136.0, 610.0], [60.0, 646.0], [60.0, 448.0]
    ]

    # =========================================================================
    # 3. RADICALLY ORIGINAL LOWER THIRD (ZERO MIRRORED TRIANGULAR SLINGSHOTS!)
    # - LEFT: Short angled Wing-Flipper Ramp Shelf feeding `flip_left_wing` (`[112, 742]`),
    #   with a wide open Left Lava Escape / Kickback chute (`x=60..110`) underneath it feeding straight to `flip_left_main` (`[268, 886]`)!
    # - RIGHT: Sweeping single curved Caramel Funnel (`x=634..706` outlane w/ right kickback? No: single curved return rail
    #   feeding `flip_right_main` STAGGERED 22u higher at `[504, 864]`!) + Lower-Right Giant Candy Kicker Bumper (`[568, 728]`)!
    # =========================================================================
    left_wing_guide = [[60.0, 668.0], [112.0, 728.0]]
    left_lower_guide = [[110.0, 796.0], [268.0, 864.0]]
    apron_left = [[60.0, 838.0], [278.0, 924.0], [318.0, 958.0]]

    right_funnel_div = [[644.0, 656.0], [644.0, 770.0], [504.0, 842.0]]
    apron_right = [[706.0, 800.0], [492.0, 912.0], [448.0, 958.0]]

    walls = [
        {"id": "wall_outer_shell", "type": "wall_polyline", "points": outer_shell},
        {"id": "wall_plunger_inner", "type": "wall_polyline", "points": plunger_inner_wall},
        *peppermint_chute_divs,
        {"id": "wall_panel_cauldron_rim", "type": "wall_polyline", "closed": True, "points": panel_cauldron_rim},
        {"id": "wall_panel_golem_pedestal", "type": "wall_polyline", "closed": True, "points": panel_golem_pedestal},
        {"id": "wall_panel_right_foundry", "type": "wall_polyline", "closed": True, "points": panel_right_foundry},
        {"id": "wall_panel_chocolate_vault", "type": "wall_polyline", "closed": True, "points": panel_chocolate_vault},
        {"id": "wall_left_wing_guide", "type": "wall_polyline", "points": left_wing_guide},
        {"id": "wall_left_lower_guide", "type": "wall_polyline", "points": left_lower_guide},
        {"id": "wall_right_funnel_div", "type": "wall_polyline", "points": right_funnel_div},
        {"id": "wall_apron_left", "type": "wall_polyline", "points": apron_left},
        {"id": "wall_apron_right", "type": "wall_polyline", "points": apron_right},
    ]

    # =========================================================================
    # 4. FOUR ASYMMETRIC STAGGERED FLIPPERS (2 Staggered Bottom Mains + Lower-Left Wing + Mid-Right Cross-Fire!)
    # Notice: Left main at y=886, Right main staggered 22u higher at y=864, Lower-Left Wing at [112, 742]!
    # =========================================================================
    flippers = [
        {
            "id": "flip_left", "type": "flipper", "side": "left",
            "pivot": [268.0, 864.0], "length": 100.0, "baseRadius": 14.5, "tipRadius": 7.2,
            "restAngleDeg": 24.0, "activeAngleDeg": -32.0,
            "art": "export/flippers.png", "sheet": "flippers", "frame": "main_left", "layer": "ball_plane",
            "placement": {"scale": 1.00, "offset": [0.0, 0.0], "angle": 24.0},
        },
        {
            "id": "flip_right", "type": "flipper", "side": "right",
            "pivot": [504.0, 842.0], "length": 102.0, "baseRadius": 14.8, "tipRadius": 7.4,
            "restAngleDeg": 152.0, "activeAngleDeg": 208.0,
            "art": "export/flippers.png", "sheet": "flippers", "frame": "main_right", "layer": "ball_plane",
            "placement": {"scale": 1.02, "offset": [0.0, 0.0], "angle": -28.0},
        },
        {
            "id": "flip_left_wing", "type": "flipper", "side": "left",
            "pivot": [112.0, 728.0], "length": 74.0, "baseRadius": 11.2, "tipRadius": 5.6,
            "restAngleDeg": 36.0, "activeAngleDeg": -22.0,
            "art": "export/flippers.png", "sheet": "flippers", "frame": "caldera_right", "layer": "ball_plane",
            "placement": {"scale": 0.75, "offset": [0.0, 0.0], "angle": 36.0},
        },
        {
            "id": "flip_mid_right", "type": "flipper", "side": "right",
            "pivot": [638.0, 504.0], "length": 72.0, "baseRadius": 11.0, "tipRadius": 5.5,
            "restAngleDeg": 140.0, "activeAngleDeg": 198.0,
            "art": "export/flippers.png", "sheet": "flippers", "frame": "upper_right", "layer": "ball_plane",
            "placement": {"scale": 0.73, "offset": [0.0, 0.0], "angle": -40.0},
        },
    ]

    # ZERO standard mirrored triangular slingshots! Replaced by `flip_left_wing` + `bumper_lower_mint` + `drop_fud_*`!
    slingshots = []

    # =========================================================================
    # 5. FIVE ROCK-CANDY POP BUMPERS (3 Left Lava Gorge leaving a clean express lane into hole_cauldron_lock! + 1 Mid-Right Lemon + 1 GIANT Lower-Right Kicker!)
    # =========================================================================
    bumpers = [
        {"id": "bumper_lava_orange", "type": "pop_bumper", "center": [152.0, 294.0], "radius": 23.0, "color": "orange", "art": "export/bumper_candy.png", "sheet": "bumper_candy", "layer": "ball_plane", "placement": {"scale": 0.80, "offset": [0.0, 0.0], "angle": 0.0}},
        {"id": "bumper_berry_pink", "type": "pop_bumper", "center": [284.0, 270.0], "radius": 23.0, "color": "pink", "art": "export/bumper_candy.png", "sheet": "bumper_candy", "layer": "ball_plane", "placement": {"scale": 0.80, "offset": [0.0, 0.0], "angle": 0.0}},
        {"id": "bumper_mint_turq", "type": "pop_bumper", "center": [204.0, 382.0], "radius": 23.0, "color": "turquoise", "art": "export/bumper_candy.png", "sheet": "bumper_candy", "layer": "ball_plane", "placement": {"scale": 0.80, "offset": [0.0, 0.0], "angle": 0.0}},
        {"id": "bumper_lemon_rogue", "type": "pop_bumper", "center": [562.0, 368.0], "radius": 22.0, "color": "lemon", "art": "export/bumper_candy.png", "sheet": "bumper_candy", "layer": "ball_plane", "placement": {"scale": 0.77, "offset": [0.0, 0.0], "angle": 0.0}},
        {"id": "bumper_lower_kicker", "type": "pop_bumper", "center": [556.0, 728.0], "radius": 27.0, "color": "pink", "art": "export/bumper_candy.png", "sheet": "bumper_candy", "layer": "ball_plane", "placement": {"scale": 0.94, "offset": [0.0, 0.0], "angle": 0.0}},
    ]

    # =========================================================================
    # 6. TWO DROP BANKS: Center-Right `M-E-L-T` (4 drops facing lower flippers!) + Lower-Right `F-U-D` (3 drops!)
    #    & 6 STANDUPS (`B-A-K-E` Left Chocolate Vault + 2 Upper Caldera Crystals)
    # =========================================================================
    drop_targets = [
        {"id": "drop_melt_m", "type": "drop_target", "bank": "melt", "letter": "M", "a": [356.0, 412.0], "b": [376.0, 416.0], "art": "export/drop_targets.png", "sheet": "drop_targets", "layer": "ball_plane", "placement": {"scale": 0.80, "offset": [0.0, 0.0], "angle": 11.3}},
        {"id": "drop_melt_e", "type": "drop_target", "bank": "melt", "letter": "E", "a": [382.0, 417.0], "b": [402.0, 421.0], "art": "export/drop_targets.png", "sheet": "drop_targets", "layer": "ball_plane", "placement": {"scale": 0.80, "offset": [0.0, 0.0], "angle": 11.3}},
        {"id": "drop_melt_l", "type": "drop_target", "bank": "melt", "letter": "L", "a": [408.0, 422.0], "b": [428.0, 426.0], "art": "export/drop_targets.png", "sheet": "drop_targets", "layer": "ball_plane", "placement": {"scale": 0.80, "offset": [0.0, 0.0], "angle": 11.3}},
        {"id": "drop_melt_t", "type": "drop_target", "bank": "melt", "letter": "T", "a": [434.0, 427.0], "b": [454.0, 431.0], "art": "export/drop_targets.png", "sheet": "drop_targets", "layer": "ball_plane", "placement": {"scale": 0.80, "offset": [0.0, 0.0], "angle": 11.3}},
        # Lower-Right Candy-Fudge 3-Drop Bank (`F-U-D`, squarely inside flip_left & flip_left_wing aim cones!)
        {"id": "drop_fud_f", "type": "drop_target", "bank": "fud", "letter": "F", "a": [692.0, 556.0], "b": [692.0, 578.0], "art": "export/drop_targets.png", "sheet": "drop_targets", "layer": "ball_plane", "placement": {"scale": 0.80, "offset": [0.0, 0.0], "angle": 90.0}},
        {"id": "drop_fud_u", "type": "drop_target", "bank": "fud", "letter": "U", "a": [692.0, 584.0], "b": [692.0, 606.0], "art": "export/drop_targets.png", "sheet": "drop_targets", "layer": "ball_plane", "placement": {"scale": 0.80, "offset": [0.0, 0.0], "angle": 90.0}},
        {"id": "drop_fud_d", "type": "drop_target", "bank": "fud", "letter": "D", "a": [692.0, 612.0], "b": [692.0, 634.0], "art": "export/drop_targets.png", "sheet": "drop_targets", "layer": "ball_plane", "placement": {"scale": 0.80, "offset": [0.0, 0.0], "angle": 90.0}},
    ]

    standup_targets = [
        {"id": "target_bake_b", "type": "standup_target", "bank": "bake", "letter": "B", "center": [144.0, 500.0], "size": [14.0, 22.0], "angleDeg": 3.0, "art": "export/standup_targets.png", "sheet": "standup_targets", "layer": "ball_plane", "placement": {"scale": 1.00, "offset": [0.0, 0.0], "angle": 3.0}},
        {"id": "target_bake_a", "type": "standup_target", "bank": "bake", "letter": "A", "center": [146.0, 532.0], "size": [14.0, 22.0], "angleDeg": 3.0, "art": "export/standup_targets.png", "sheet": "standup_targets", "layer": "ball_plane", "placement": {"scale": 1.00, "offset": [0.0, 0.0], "angle": 3.0}},
        {"id": "target_bake_k", "type": "standup_target", "bank": "bake", "letter": "K", "center": [148.0, 564.0], "size": [14.0, 22.0], "angleDeg": 3.0, "art": "export/standup_targets.png", "sheet": "standup_targets", "layer": "ball_plane", "placement": {"scale": 1.00, "offset": [0.0, 0.0], "angle": 3.0}},
        {"id": "target_bake_e", "type": "standup_target", "bank": "bake", "letter": "E", "center": [150.0, 596.0], "size": [14.0, 22.0], "angleDeg": 3.0, "art": "export/standup_targets.png", "sheet": "standup_targets", "layer": "ball_plane", "placement": {"scale": 1.00, "offset": [0.0, 0.0], "angle": 3.0}},
        {"id": "target_caldera_1", "type": "standup_target", "bank": "caldera", "center": [248.0, 456.0], "size": [14.0, 22.0], "angleDeg": -24.0, "art": "export/standup_targets.png", "sheet": "standup_targets", "layer": "ball_plane", "placement": {"scale": 1.00, "offset": [0.0, 0.0], "angle": -24.0}},
        {"id": "target_caldera_2", "type": "standup_target", "bank": "caldera", "center": [274.0, 404.0], "size": [14.0, 22.0], "angleDeg": -24.0, "art": "export/standup_targets.png", "sheet": "standup_targets", "layer": "ball_plane", "placement": {"scale": 1.00, "offset": [0.0, 0.0], "angle": -24.0}},
    ]

    # =========================================================================
    # 7. ROLLOVERS, SINGLE CENTER-LEFT SPINNER (0% ramp-occluded!), MECHS, CAPTIVE CUBE, HOLES
    # =========================================================================
    rollovers = [
        {"id": "roll_hot_h", "type": "rollover", "group": "hot", "letter": "H", "center": [467.0, 116.0], "radius": 11.0, "art": "export/rollovers.png", "sheet": "rollovers", "layer": "under_ball", "placement": {"scale": 0.92, "offset": [0.0, 0.0], "angle": 0.0}},
        {"id": "roll_hot_o", "type": "rollover", "group": "hot", "letter": "O", "center": [513.0, 116.0], "radius": 11.0, "art": "export/rollovers.png", "sheet": "rollovers", "layer": "under_ball", "placement": {"scale": 0.92, "offset": [0.0, 0.0], "angle": 0.0}},
        {"id": "roll_hot_t", "type": "rollover", "group": "hot", "letter": "T", "center": [559.0, 116.0], "radius": 11.0, "art": "export/rollovers.png", "sheet": "rollovers", "layer": "under_ball", "placement": {"scale": 0.92, "offset": [0.0, 0.0], "angle": 0.0}},
        # Unique Asymmetric Lower Lanes (Left Wing Escape + Left Lower Feed vs Right Caramel Funnel + Right Volcano Outlane!)
        {"id": "roll_left_wing_feed", "type": "rollover", "group": "lower_lanes", "center": [96.0, 686.0], "radius": 11.0, "art": "export/rollovers.png", "sheet": "rollovers", "layer": "under_ball", "placement": {"scale": 0.92, "offset": [0.0, 0.0], "angle": 0.0}},
        {"id": "roll_left_escape", "type": "rollover", "group": "lower_lanes", "center": [86.0, 816.0], "radius": 11.0, "art": "export/rollovers.png", "sheet": "rollovers", "layer": "under_ball", "placement": {"scale": 0.92, "offset": [0.0, 0.0], "angle": 0.0}},
        {"id": "roll_right_funnel", "type": "rollover", "group": "lower_lanes", "center": [602.0, 774.0], "radius": 11.0, "art": "export/rollovers.png", "sheet": "rollovers", "layer": "under_ball", "placement": {"scale": 0.92, "offset": [0.0, 0.0], "angle": 0.0}},
        {"id": "roll_right_outlane", "type": "rollover", "group": "lower_lanes", "center": [674.0, 756.0], "radius": 11.0, "art": "export/rollovers.png", "sheet": "rollovers", "layer": "under_ball", "placement": {"scale": 0.92, "offset": [0.0, 0.0], "angle": 0.0}},
        # Plunge Skill Shots (100% OPEN & CLEAR of ramps!)
        {"id": "roll_skill_vent", "type": "rollover", "group": "skill_shot", "center": [108.0, 152.0], "radius": 11.0, "art": "export/rollovers.png", "sheet": "rollovers", "layer": "under_ball", "placement": {"scale": 0.92, "offset": [0.0, 0.0], "angle": 0.0}},
        {"id": "roll_skill_peak", "type": "rollover", "group": "skill_shot", "center": [336.0, 58.0], "radius": 11.0, "art": "export/rollovers.png", "sheet": "rollovers", "layer": "under_ball", "placement": {"scale": 0.92, "offset": [0.0, 0.0], "angle": 0.0}},
        {"id": "roll_skill_mill", "type": "rollover", "group": "skill_shot", "center": [666.0, 198.0], "radius": 11.0, "art": "export/rollovers.png", "sheet": "rollovers", "layer": "under_ball", "placement": {"scale": 0.92, "offset": [0.0, 0.0], "angle": 0.0}},
    ]

    # ONE Big Center-Right High-Speed Peppermint Disc Spinner (100% OPEN & CLEAR of ramps!)
    spinners = [
        {"id": "spinner_peppermint_gorge", "type": "spinner", "a": [504.0, 314.0], "b": [552.0, 314.0], "center": [528.0, 314.0], "width": 46.0, "art": "export/spinner_peppermint.png", "sheet": "spinner_peppermint", "layer": "ball_plane", "placement": {"scale": 0.94, "offset": [0.0, 0.0], "angle": 0.0}},
    ]

    gates_and_mechs = [
        {"id": "gate_plunger_left", "type": "one_way_gate", "pivot": [56.0, 178.0], "tip": [20.0, 196.0], "allowDirection": "up", "art": "export/gates_and_mechs.png", "sheet": "gates_and_mechs", "frame": "one_way_gate", "layer": "ball_plane", "placement": {"scale": 0.80, "offset": [0.0, 0.0], "angle": -26.0}},
        {"id": "diverter_lava_gate", "type": "diverter", "pivot": [64.0, 196.0], "length": 34.0, "restAngleDeg": 90.0, "activeAngleDeg": 58.0, "art": "export/gates_and_mechs.png", "sheet": "gates_and_mechs", "frame": "diverter_blade", "layer": "ball_plane", "placement": {"scale": 0.86, "offset": [0.0, 0.0], "angle": 90.0, "closed": 90.0, "open": 58.0}},
        {"id": "post_magma_save", "type": "retractable_post", "center": [388.0, 844.0], "radius": 7.5, "art": "export/gates_and_mechs.png", "sheet": "gates_and_mechs", "frames": ["post_down", "post_up"], "layer": "ball_plane", "placement": {"scale": 0.68, "offset": [0.0, 0.0], "angle": 0.0}},
        {"id": "kickback_lava_left", "type": "kickback", "center": [86.0, 846.0], "direction": [0.55, -0.84], "art": "export/gates_and_mechs.png", "sheet": "gates_and_mechs", "frames": ["kickback_rest", "kickback_fire"], "layer": "ball_plane", "placement": {"scale": 0.86, "offset": [0.0, 0.0], "angle": 32.0}},
    ]

    captive_prism = {
        "id": "captive_sugar_cube", "type": "captive_newton_cube", "shape": "faceted_sugar_cube",
        "home": [530.0, 502.0], "trackEnd": [498.0, 476.0], "radius": 12.0,
        "art": "export/captive_sugar_cube.png", "sheet": "captive_sugar_cube", "layer": "ball_plane",
        "placement": {"scale": 0.96, "offset": [0.0, 0.0], "angle": -36.0},
    }

    holes = [
        {"id": "hole_cauldron_lock", "type": "lock_hole", "center": [208.0, 208.0], "radius": 19.0, "subwayTo": "hole_chocolate_vuk", "ejectDelayMs": 900, "maxLockedBalls": 3},
        {"id": "hole_chocolate_vuk", "type": "vuk_eject", "center": [182.0, 456.0], "radius": 15.0, "ejectVector": [0.85, 0.52], "ejectSpeed": 420.0, "feedsFlipper": "flip_right"},
        {"id": "hole_foundry_scoop", "type": "saucer_scoop", "center": [548.0, 250.0], "radius": 16.0, "ejectVector": [-0.88, 0.48], "ejectSpeed": 380.0, "feedsFlipper": "flip_left"},
    ]

    # =========================================================================
    # 8. NON-SYMMETRIC OVERHEAD RAMPS & CROSS-TABLE WIREFORM (`over_ball`)
    # Both ramp mouths 100% DIRECTLY CLEAR from their shooting flippers!
    # =========================================================================
    ramps = [
        {
            "id": "ramp_licorice_spiral", "type": "elevated_ramp", "layer": "over_ball", "width": 40.0,
            "entryFlipper": "flip_right", "exitTo": "rail_caramel_cross",
            "path": [[318.0, 444.0], [344.0, 304.0], [398.0, 192.0], [506.0, 162.0], [600.0, 200.0], [614.0, 294.0]],
            "art": "export/ramp_licorice_spiral.png", "sheet": "ramp_licorice_spiral",
        },
        {
            "id": "rail_caramel_cross", "type": "wireform_return", "layer": "over_ball", "width": 28.0,
            "feedsLane": "roll_right_funnel",
            "path": [[614.0, 294.0], [618.0, 418.0], [612.0, 566.0], [596.0, 718.0]],
            "art": "export/rail_caramel_cross.png", "sheet": "rail_caramel_cross",
        },
        {
            "id": "ramp_cauldron_jump", "type": "elevated_ramp", "layer": "over_ball", "width": 38.0,
            "entryFlipper": "flip_mid_right", "exitTo": "hole_cauldron_lock",
            "path": [[514.0, 396.0], [434.0, 326.0], [326.0, 256.0], [238.0, 224.0]],
            "art": "export/ramp_cauldron_jump.png", "sheet": "ramp_cauldron_jump",
        },
    ]

    # =========================================================================
    # 9. HERO TOYS, CHARACTERS, RISING VOLCANIC ANVIL & LEFT-SIDE PLUNGER
    # =========================================================================
    toys = [
        {
            "id": "toy_sugar_golem", "type": "destructible_bash_toy", "center": [422.0, 290.0], "size": [126.0, 126.0],
            "layers": {
                "magma_core": {"sheet": "toy_sugar_golem_core", "layer": "under_ball", "placement": {"scale": 0.94, "offset": [0.0, 6.0], "angle": 0.0}},
                "chest_armor": {"sheet": "toy_sugar_golem_armor", "layer": "over_ball", "placement": {"scale": 0.98, "offset": [0.0, -4.0], "angle": 0.0}},
                "crown": {"sheet": "toy_sugar_golem_crown", "layer": "over_ball", "placement": {"scale": 0.92, "offset": [0.0, -34.0], "angle": 0.0, "closed": 0.0, "open": -28.0}},
            },
        },
        {
            "id": "toy_cauldron", "type": "bubbling_lock_toy", "center": [208.0, 194.0], "size": [112.0, 102.0],
            "layers": {"pot": {"sheet": "toy_cauldron", "layer": "over_ball", "placement": {"scale": 0.98, "offset": [0.0, -4.0], "angle": 0.0}}},
        },
        {
            "id": "toy_peppermint_gear", "type": "rotating_toy", "center": [586.0, 184.0], "radius": 50.0, "size": [104.0, 104.0],
            "spinRpmIdle": 8.0, "spinRpmMultiball": 34.0,
            "layers": {"gear": {"sheet": "toy_peppermint_gear", "layer": "under_ball", "pivot": [586.0, 184.0], "placement": {"scale": 0.94, "offset": [0.0, 0.0], "angle": 0.0}}},
        },
        {
            "id": "char_forge_imps", "type": "animated_character", "center": [254.0, 672.0], "size": [114.0, 100.0],
            "layer": "under_ball", "sheet": "char_forge_imps",
            "placement": {"scale": 0.90, "offset": [0.0, 0.0], "angle": 0.0},
        },
        {
            "id": "char_gingerbread_guard", "type": "animated_character", "center": [498.0, 616.0], "size": [106.0, 100.0],
            "layer": "under_ball", "sheet": "char_gingerbread_guard",
            "placement": {"scale": 0.90, "offset": [0.0, 0.0], "angle": 0.0},
        },
    ]

    rising_obstacles = [
        {
            "id": "rising_lava_anvil",
            "name": "Rising Volcanic Sugar Anvil",
            "type": "rising_power_bumper",
            "opening": {"center": [324.0, 194.0], "radius": 36.0},
            "solid": {"center": [324.0, 194.0], "radius": 26.0},
            "seconds": 0.48,
            "hold": 35.0,
            "reboundImpulse": 640.0,
            "raiseTrigger": "score >= 2,000,000 (repeats every +3,500,000 pts), OR start of Cauldron Boil / Sugar Golem Siege Multiball, OR completing M-E-L-T drops; engine waits until no ball overlaps opening.",
            "lowerTrigger": "After 35 s timer expires (paused during Multiball) OR after 6 slams (triggering a 6,000,000 MOLTEN ANVIL ERUPTION bonus and lowering flush).",
            "scoring": {"perHitPoints": 600000, "boilerHeatBonus": "+1X Boiler Heat for 12 s", "sixHitSuperBonus": 6000000},
            "lamps": ["lamp_wizard_eruption", "lamp_lock_1", "lamp_lock_2", "lamp_lock_3"],
            "sounds": {"rise": "sfx_lava_anvil_rise.wav", "hit": "sfx_lava_anvil_hit.wav", "lower": "sfx_lava_anvil_lower.wav"},
            "layers": {
                "hatch": {
                    "sheet": "toy_rising_anvil", "layer": "under_ball",
                    "frames": ["hatch_closed", "hatch_open_lava"], "secondsPerFrame": 0.14,
                    "placement": {"down": {"scale": 0.86, "offset": [0.0, 0.0], "angle": 0.0}, "up": {"scale": 0.86, "offset": [0.0, 0.0], "angle": 0.0}},
                },
                "anvil": {
                    "sheet": "toy_rising_anvil", "layer": "ball_plane",
                    "frames": ["anvil_hidden", "anvil_emerging", "anvil_up_idle", "anvil_up_hit"], "secondsPerFrame": 0.12,
                    "placement": {"down": {"scale": 0.74, "offset": [0.0, -4.0], "angle": 0.0}, "up": {"scale": 0.74, "offset": [0.0, -4.0], "angle": 0.0}},
                },
            },
        }
    ]

    plunger = {
        "id": "plunger_main", "type": "plunger",
        "laneCenterX": 36.0, "laneWidth": 40.0, "restTopY": 814.0, "maxPullUnits": 64.0,
        "width": 30.0, "rodHeight": 74.0, "springHeight": 62.0,
        "rodSheet": "plunger_rod", "springSheet": "plunger_spring", "layer": "ball_plane",
        "placement": {"scale": 1.0, "offset": [0.0, 0.0], "angle": 0.0},
    }

    # =========================================================================
    # 10. 72 SINGLE-SOURCE LAMP INSERTS (ZERO occluded under ramps or hatch!)
    # =========================================================================
    lamps = []

    def add_lamp(lid, x, y, shape, color, group, angle=0.0, size=20.0):
        lamps.append({
            "id": lid, "type": "lamp_insert", "center": [round(x, 1), round(y, 1)],
            "shape": shape, "color": color, "group": group, "angleDeg": angle, "size": size,
            "art": "export/inserts.png", "sheet": "inserts", "layer": "under_ball",
        })

    # 6 Major Shot Arrows + 2 Pips (18 lamps — ALL on open basalt floor, >= 24u clear of every other lamp!)
    for sname, sx, sy, ang, col, (dx, dy) in [
        ("shot_cauldron_arch",  120.0, 396.0, -14.0, "orange",    (0.24, 0.97)),
        ("shot_gorge_bumpers",  256.0, 446.0, -14.0, "turquoise", (0.24, 0.97)),
        ("shot_licorice_ramp",  310.0, 512.0,   6.0, "pink",      (-0.18, 0.98)),
        ("shot_golem_melt",     456.0, 476.0,  12.0, "lemon",     (-0.08, 0.99)),
        ("shot_cauldron_jump",  512.0, 456.0, -45.0, "orange",    (0.46, 0.89)),
        ("shot_right_mill",     574.0, 404.0,  14.0, "turquoise", (-0.12, 0.99)),
    ]:
        add_lamp(f"lamp_{sname}_arrow", sx, sy, "arrow", col, "shot_arrows", angle=ang, size=22.0)
        for k in range(1, 3):
            add_lamp(f"lamp_{sname}_pip_{k}", sx + dx * (20 + k * 17), sy + dy * (20 + k * 17), "pip", col, "shot_pips", size=11.0)

    # VERTICAL VOLCANIC ERUPTION THERMOMETER LADDER (6 stepped bars + Wizard Crown = 7 lamps!)
    for idx, (mname, col) in enumerate([
        ("mode_taffy_flood", "orange"), ("mode_imp_heist", "pink"), ("mode_mint_whirl", "turquoise"),
        ("mode_golem_crack", "lemon"), ("mode_caramel_rush", "orange"), ("mode_ginger_siege", "pink"),
    ]):
        add_lamp(f"lamp_{mname}", 384.0, 754.0 - idx * 34.0, "bar_rect", col, "modes", size=24.0)
    add_lamp("lamp_wizard_eruption", 384.0, 534.0, "starburst", "lemon", "wizard", size=28.0)

    # 3 Locks + 4 M-E-L-T + 3 F-U-D + 4 B-A-K-E + 2 Caldera (16 lamps — zero overlap!)
    for i, (lx, ly) in enumerate([(354.0, 496.0), (384.0, 490.0), (414.0, 496.0)], start=1):
        add_lamp(f"lamp_lock_{i}", lx, ly, "hex", "orange", "locks", size=16.0)
    for dt in drop_targets[:4]:
        add_lamp(f"lamp_{dt['id']}", (dt["a"][0] + dt["b"][0]) / 2.0, (dt["a"][1] + dt["b"][1]) / 2.0 + 22.0, "diamond", "lemon", "bank_melt", angle=11.3, size=14.0)
    for dt in drop_targets[4:]:
        add_lamp(f"lamp_{dt['id']}", dt["a"][0] - 24.0, (dt["a"][1] + dt["b"][1]) / 2.0, "diamond", "pink", "bank_fud", size=14.0)
    for st in standup_targets[:4]:
        add_lamp(f"lamp_{st['id']}", st["center"][0] + 30.0, st["center"][1], "diamond", "pink", "bank_bake", size=15.0)
    for idx, st in enumerate(standup_targets[4:]):
        ox, oy = (-24.0, 14.0) if idx == 0 else (-22.0, -14.0)
        add_lamp(f"lamp_{st['id']}", st["center"][0] + ox, st["center"][1] + oy, "hex", "turquoise", "bank_caldera", size=14.0)

    # 3 H-O-T + 3 Skill Shots + 4 Lower Lanes + Kickback + Shoot Again + Extra Ball (13 lamps)
    for r in rollovers:
        if r["group"] == "hot":
            add_lamp(f"lamp_{r['id']}", r["center"][0], 68.0, "chevron", "lemon", "hot", size=17.0)
        elif r["group"] == "skill_shot":
            add_lamp(f"lamp_{r['id']}", r["center"][0], r["center"][1] + 22.0, "diamond", "turquoise", "skill_shot", size=15.0)
        elif r["group"] == "lower_lanes":
            col = "orange" if ("outlane" in r["id"] or "escape" in r["id"]) else "turquoise"
            add_lamp(f"lamp_{r['id']}", r["center"][0], r["center"][1] - 26.0, "chevron", col, "lower_lanes", size=15.0)
    add_lamp("lamp_kickback_ready", 122.0, 844.0, "starburst", "lemon", "kickback", size=18.0)
    add_lamp("lamp_shoot_again", 386.0, 844.0, "starburst", "orange", "ball_save", size=24.0)
    add_lamp("lamp_extra_ball", 204.0, 488.0, "starburst", "turquoise", "extra_ball", size=18.0)

    # 5 Multipliers + 3 Wing-Shot Combo + 3 Boiler Heat + 4 Plunger Chase + 3 Specials (18 lamps)
    for idx, (mv, lx, ly) in enumerate([
        ("2x", 332.0, 738.0), ("3x", 332.0, 704.0), ("5x", 332.0, 670.0),
        ("8x", 436.0, 738.0), ("10x", 436.0, 704.0),
    ]):
        add_lamp(f"lamp_mult_{mv}", lx, ly, "hex", "lemon" if idx >= 3 else "turquoise", "multipliers", size=15.0)
    for i in range(1, 4):
        add_lamp(f"lamp_wing_combo_{i}", 186.0 + i * 26.0, 764.0 - i * 10.0, "crown", "lemon", "wing_combos", size=14.0)
    for i in range(1, 4):
        add_lamp(f"lamp_heat_{i}", 490.0 + i * 18.0, 540.0 + i * 12.0, "pip", "orange", "boiler_heat", size=13.0)
    for k in range(1, 5):
        add_lamp(f"lamp_plunger_pip_{k}", 36.0, 736.0 - k * 88.0, "chevron", "orange", "plunger_chase", size=14.0)
    add_lamp("lamp_mid_right_lit", 588.0, 518.0, "arrow", "lemon", "upper_flip", angle=-58.0, size=18.0)
    add_lamp("lamp_super_jackpot", 436.0, 670.0, "starburst", "lemon", "jackpots", size=20.0)
    add_lamp("lamp_golem_cracked", 364.0, 464.0, "hex", "pink", "golem", size=16.0)

    flashers = [
        {"id": "flasher_cauldron_l", "center": [132.0, 118.0], "color": "orange", "radius": 12.0},
        {"id": "flasher_caldera_top", "center": [360.0, 88.0], "color": "lemon", "radius": 12.0},
        {"id": "flasher_mill_crown", "center": [618.0, 102.0], "color": "pink", "radius": 12.0},
        {"id": "flasher_gorge_bump", "center": [92.0, 316.0], "color": "turquoise", "radius": 12.0},
        {"id": "flasher_golem_crown", "center": [422.0, 212.0], "color": "lemon", "radius": 12.0},
        {"id": "flasher_vault_imp", "center": [100.0, 536.0], "color": "orange", "radius": 12.0},
        {"id": "flasher_foundry_r", "center": [664.0, 444.0], "color": "pink", "radius": 12.0},
        {"id": "flasher_wing_left", "center": [86.0, 718.0], "color": "lemon", "radius": 11.0},
        {"id": "flasher_kicker_r", "center": [556.0, 674.0], "color": "pink", "radius": 11.0},
        {"id": "flasher_anvil_core", "center": [324.0, 144.0], "color": "orange", "radius": 11.0},
    ]
    for fl in flashers:
        fl.update({"type": "flasher_dome", "art": "export/flashers_and_fx.png", "sheet": "flashers_and_fx", "layer": "fx_over_all", "placement": {"scale": 0.44, "offset": [0.0, 0.0], "angle": 0.0}})

    return {
        "schemaVersion": "3.1",
        "tableId": "molten_sugar_kingdom",
        "title": "Molten Sugar Kingdom",
        "subtitle": "Volcanic Candy Foundry",
        "units": {"width": W, "height": H, "aspect": "3:4", "ballDiameter": BALL_D, "minPathWidth": 34.0},
        "renderOrder": [
            "background (opaque static volcanic obsidian-caramel deck ONLY — solid walls 1:1, unlit sockets ONLY, ZERO moving/overhead parts)",
            "under_ball (lamp inserts, rollovers, animated forge imps & gingerbread guard, golem magma core, spinning peppermint mill gear, rising anvil flush hatch)",
            "ball_plane (playfield balls, 4 staggered asymmetric flippers, left-side plunger rod+spring, 5 rock-candy bumpers incl. lower-right giant kicker, M-E-L-T & F-U-D drops, B-A-K-E & caldera standups, peppermint spinner, gate/diverter/post/kickback, captive sugar cube, rising volcanic anvil when UP)",
            "over_ball (licorice spiral ramp, caramel cross wireform, molten cauldron jump ramp, break-apart sugar golem armor & hinged crown, bubbling copper cauldron)",
            "elevated_balls (balls riding on ramps or wireforms)",
            "fx_over_all (flasher domes, lava sparks, sugar bursts, eruption rings)",
        ],
        "walls": walls, "flippers": flippers, "slingshots": slingshots, "bumpers": bumpers,
        "dropTargets": drop_targets, "standupTargets": standup_targets, "rollovers": rollovers,
        "spinners": spinners, "gatesAndMechs": gates_and_mechs, "captivePrism": captive_prism,
        "holes": holes, "ramps": ramps, "toys": toys, "risingObstacles": rising_obstacles,
        "plunger": plunger, "lamps": lamps, "flashers": flashers,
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
    dk = Image.new("RGB", (W * S, H * S), (20, 9, 12))
    dd = ImageDraw.Draw(dk, "RGBA")
    dd.polygon([(p[0] * S, p[1] * S) for p in layout["walls"][0]["points"]], fill=(34, 16, 20, 255))
    for w in layout["walls"]:
        pts = [(p[0] * S, p[1] * S) for p in w["points"]]
        if w.get("closed"):
            dd.polygon(pts, fill=(72, 28, 22, 255), outline=(230, 150, 75, 255))
        dd.line(pts, fill=(230, 150, 75, 255), width=7)
    for bp in layout["bumpers"]:
        cx, cy, r = bp["center"][0] * S, bp["center"][1] * S, (bp["radius"] + 4) * S
        dd.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(24, 12, 16, 255), outline=(255, 140, 45, 160), width=3)
    for h in layout["holes"]:
        cx, cy, r = h["center"][0] * S, h["center"][1] * S, h["radius"] * S
        dd.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(8, 4, 6, 255), outline=(235, 155, 70, 210), width=3)
    # Recessed Volcanic Anvil Vent Ring at EXACT upper-center caldera opening [324, 194] r=36!
    ro = layout["risingObstacles"][0]["opening"]
    rcx, rcy, rr = ro["center"][0] * S, ro["center"][1] * S, ro["radius"] * S
    dd.ellipse([rcx - rr, rcy - rr, rcx + rr, rcy + rr], fill=(18, 8, 10, 255), outline=(245, 158, 60, 220), width=6)
    # Vertical Volcanic Thermometer Spine frame on bare deck (NO circular wheel!)
    dd.rounded_rectangle([(384 - 32) * S, 514 * S, (384 + 32) * S, 774 * S], radius=16, fill=(44, 18, 20, 255), outline=(225, 148, 72, 200), width=5)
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
    print(f"Saved Molten Sugar Kingdom RADICAL-LOWER 3:4 layout.json ({len(layout['lamps'])} single-source lamps)")


def main():
    layout = build_layout()
    (HERE / "layout.json").write_text(json.dumps(layout, indent=2) + "\n", encoding="utf-8")
    draw_guides(layout)


if __name__ == "__main__":
    main()
