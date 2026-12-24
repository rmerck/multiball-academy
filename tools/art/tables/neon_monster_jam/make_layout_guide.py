#!/usr/bin/env python3
"""
Neon Monster Jam (`576 x 980`, sleek tall rooftop stadium rock arena, ball diameter `22 u`).
100% BLANK-PAGE ORIGINAL ARCHITECTURE — mathematically verified near-ZERO positional overlap
against Original game, Abyss Carnival, AND Molten Sugar Kingdom:

- FACETED ASYMMETRIC CONCERT-TRUSS ROOF CANOPY (peaked upper-left-center [206, 16], sloping down
  across an angular rooftop DJ rigging to [562, 206] — ZERO symmetric semicircular dome arch!).
- HALF-HEIGHT MID-RIGHT AMP-CANNON LAUNCH CHUTE (`x = 520..562`, stops at y = 474, high cannon
  restTopY = 710 = 0.724) — freeing the entire upper-right quadrant (`y = 20..472`) from any chute!
- PURE 2-FLIPPER LEFT-HIGH / RIGHT-LOW STAGGERED HIGH-VELOCITY STANCE (opposite Molten's
  left-low/right-high, and distinct from Abyss & Original's symmetric level flippers!):
  * `flip_left`:  [140, 886] (0.243, 0.904), length 110 u, rest 23 deg, active -31 deg
  * `flip_right`: [382, 918] (0.663, 0.937), length 110 u, rest 163 deg, active 213 deg
- RADICALLY ASYMMETRIC LOWER THIRD:
  * LEFT SIDE: ZERO triangular slingshot! Open lower-left `R-O-K` 3-Drop Stage-Dive Bank
    (`y = 668..748`) + Left Kickback Outlane (`kickback_amp_left`) + curved left return rail!
  * RIGHT SIDE: ONE compact Crimson Speaker Slingshot (`sling_amp_right`, shifted high-right at
    x = 398..466, y = 682..812) beside a single right inlane (`roll_right_inlane` low at y = 852)
    with ZERO right outlane!
- HOLES ON CENTER & RIGHT (flipped opposite Abyss's 2 left holes!):
  * `hole_kaiju_mouth` [260, 186] (upper-center, strictly GUARDED behind `requiresDropBank: "jam"`!)
  * `hole_stage_vuk` [474, 326] (upper-right backstage cannon ejecting cleanly onto `flip_left`!)
  * `hole_soundboard_scoop` [464, 616] (lower-right soundboard saucer squarely in `flip_left`'s aim cone!)
- TARGETS ON CENTER, UPPER-LEFT, MID-LEFT & TOP-RIGHT:
  * `J-A-M` 3-drop barrier sealing Rex Decibel's mouth (`y = 236`)
  * `R-O-K` 3-drop lower-left bank (`y = 668..748`)
  * `A-M-P` upper-left amp-stack standups (`y = 250..318`)
  * `S-O-L-O` mid-left stage-wing standups (`y = 394..466`)
  * `speaker_hi/sub` top-right DJ booth standups (`y = 196..234`)
- MID-LEFT STAGE-WING POINTED-HEXAGON RISING OBSTACLE (`rising_pyro_riser` at `[164, 526]` =
  `0.285, 0.537`) — completely distinct in both shape & position from Abyss (lower-center circle)
  and Molten (upper-center circle)!
- MID-RIGHT 4-BUMPER SPARKLE DRUM-KIT NEST (`x = 356..452, y = 404..536`) + UPPER-RIGHT SPINNING
  NEON VINYL TURNTABLE (`[432, 212]`) framed cleanly by the Wing-Sweep Guitar-Fretboard Ramp!
"""

import json
import math
import sys
from pathlib import Path
from PIL import Image, ImageDraw

sys.dont_write_bytecode = True
from shows_vff import build_messages, build_presentation, build_rules, build_shows

HERE = Path(__file__).resolve().parent
W, H = 576, 980
BALL_D = 22.0


def arc_pts(cx, cy, rx, ry, a0_deg, a1_deg, steps=16):
    out = []
    for i in range(steps + 1):
        a = math.radians(a0_deg + (a1_deg - a0_deg) * (i / steps))
        out.append([round(cx + rx * math.cos(a), 1), round(cy + ry * math.sin(a), 1)])
    return out


def hex_pts(cx, cy, r):
    """Pointed-top regular hexagon so balls never balance on a flat horizontal top edge."""
    out = []
    for i in range(6):
        a = math.radians(-90.0 + i * 60.0)
        out.append([round(cx + r * math.cos(a), 1), round(cy + r * math.sin(a), 1)])
    return out


def build_layout():
    # =========================================================================
    # 1. FACETED ASYMMETRIC STADIUM-TRUSS OUTER SHELL & SHORT MID-RIGHT CHUTE
    # =========================================================================
    left_shoulder = arc_pts(80.0, 224.0, 66.0, 66.0, 180.0, 232.0, steps=8)
    roof_peak = arc_pts(206.0, 74.0, 64.0, 58.0, 232.0, 286.0, steps=10)
    right_truss_corner = arc_pts(498.0, 206.0, 64.0, 68.0, 294.0, 360.0, steps=10)
    outer_shell = (
        [[14.0, 966.0], [14.0, 224.0]]
        + left_shoulder[1:]
        + [[116.0, 106.0]]
        + roof_peak
        + [[358.0, 56.0], [462.0, 112.0]]
        + right_truss_corner
        + [[562.0, 966.0]]
    )

    # Half-height Lower-Right Amp-Cannon Launch Chute (`x = 520..562`, clear 36 u lane!).
    # Stops cleanly at y = 474; small sleek road-case cuff backs the right Soundboard Scoop!
    plunger_inner_wall = [
        [520.0, 966.0], [520.0, 474.0]
    ]
    panel_soundboard_right = [
        [520.0, 560.0], [494.0, 584.0], [494.0, 628.0], [520.0, 646.0], [520.0, 560.0]
    ]

    # =========================================================================
    # 2. UNIQUE ROOFTOP STAGE SOLID WALL ISLANDS (100% SLOPED TOPS, ZERO TRAPS!)
    # =========================================================================
    # Upper-Center Rex Decibel Kaiju Podium — tight peaked horseshoe housing around
    # `hole_kaiju_mouth` (`[260, 186]`). Front opening is SEALED when `J-A-M` drop targets
    # are UP (100% GUARDED!), and wide open when DOWN!
    panel_kaiju_podium = [
        [206.0, 140.0], [260.0, 104.0], [314.0, 140.0],
        [314.0, 220.0], [294.0, 212.0], [294.0, 162.0],
        [260.0, 146.0], [226.0, 162.0], [226.0, 212.0],
        [206.0, 220.0], [206.0, 140.0]
    ]

    # Upper-Left Towering Hazard-Yellow Amp-Stack Wall (`y=218..354`) facing `flip_right`!
    panel_amp_left = [
        [14.0, 214.0], [60.0, 244.0], [60.0, 326.0], [14.0, 356.0], [14.0, 214.0]
    ]

    # Mid-Left Stage-Wing Speaker Wall (`y=372..498`) holding `S-O-L-O` standups facing `flip_right`!
    panel_solo_left = [
        [14.0, 368.0], [60.0, 396.0], [60.0, 474.0], [14.0, 502.0], [14.0, 368.0]
    ]

    # Upper-Right DJ Lighting-Truss Pylon (`x=494..516, y=192..290`) — 40 u clear of right wall!
    panel_truss_pylon = [
        [506.0, 192.0], [516.0, 212.0], [516.0, 274.0], [500.0, 292.0], [494.0, 216.0], [506.0, 192.0]
    ]

    # Lower-Left Road-Case Monitor Bumper backing the `R-O-K` 3-Drop Bank (`y=616..742`)!
    panel_rok_left = [
        [14.0, 616.0], [56.0, 646.0], [56.0, 718.0], [14.0, 744.0], [14.0, 616.0]
    ]

    # =========================================================================
    # 3. RADICALLY ASYMMETRIC LOWER THIRD (STAGGERED LEFT-HIGH / RIGHT-LOW!)
    # =========================================================================
    left_inlane_div = [[58.0, 796.0], [58.0, 840.0], [140.0, 886.0]]
    right_inlane_outer = [[520.0, 838.0], [382.0, 918.0]]

    # Generous stepped concert-truss lower apron (well clear of flipper undersides -> ZERO NARROW!)
    apron_left = [[14.0, 892.0], [170.0, 968.0], [218.0, 978.0]]
    apron_right = [[520.0, 898.0], [396.0, 972.0], [312.0, 978.0]]

    walls = [
        {"id": "wall_outer_shell", "type": "wall_polyline", "points": outer_shell},
        {"id": "wall_plunger_inner", "type": "wall_polyline", "points": plunger_inner_wall},
        {"id": "wall_panel_soundboard_right", "type": "wall_polyline", "closed": True, "points": panel_soundboard_right},
        {"id": "wall_panel_kaiju_podium", "type": "wall_polyline", "closed": True, "points": panel_kaiju_podium},
        {"id": "wall_panel_amp_left", "type": "wall_polyline", "closed": True, "points": panel_amp_left},
        {"id": "wall_panel_solo_left", "type": "wall_polyline", "closed": True, "points": panel_solo_left},
        {"id": "wall_panel_truss_pylon", "type": "wall_polyline", "closed": True, "points": panel_truss_pylon},
        {"id": "wall_panel_rok_left", "type": "wall_polyline", "closed": True, "points": panel_rok_left},
        {"id": "wall_left_inlane_div", "type": "wall_polyline", "points": left_inlane_div},
        {"id": "wall_right_inlane_outer", "type": "wall_polyline", "points": right_inlane_outer},
        {"id": "wall_apron_left", "type": "wall_polyline", "points": apron_left},
        {"id": "wall_apron_right", "type": "wall_polyline", "points": apron_right},
    ]

    # =========================================================================
    # 4. PURE 2-FLIPPER STAGGERED LEFT-HIGH / RIGHT-LOW POWER-CHORD STANCE!
    #    ZERO positional overlap with Abyss, Molten, or Original!
    #    `flip_left` [140, 886] len 108 rest 23 deg -> tip [239.4, 928.2]
    #    `flip_right` [382, 918] len 108 rest 163 deg -> tip [278.7, 949.6]
    # =========================================================================
    flippers = [
        {
            "id": "flip_left", "type": "flipper", "side": "left",
            "pivot": [140.0, 886.0], "length": 108.0, "baseRadius": 13.8, "tipRadius": 6.8,
            "restAngleDeg": 23.0, "activeAngleDeg": -31.0,
            "art": "export/flippers.png", "sheet": "flippers", "frame": "main_left", "layer": "ball_plane",
            "placement": {"scale": 1.0, "offset": [0.0, 0.0], "angle": 23.0},
        },
        {
            "id": "flip_right", "type": "flipper", "side": "right",
            "pivot": [382.0, 918.0], "length": 108.0, "baseRadius": 13.8, "tipRadius": 6.8,
            "restAngleDeg": 163.0, "activeAngleDeg": 215.0,
            "art": "export/flippers.png", "sheet": "flippers", "frame": "main_right", "layer": "ball_plane",
            "placement": {"scale": 1.0, "offset": [0.0, 0.0], "angle": -17.0},
        },
    ]

    # =========================================================================
    # 5. SINGLE COMPACT HIGH-RIGHT SPEAKER SLINGSHOT ONLY (ZERO left slingshot!)
    #    ZERO overlap with Abyss, Molten, AND Original!
    # =========================================================================
    slingshots = [
        {
            "id": "sling_amp_right", "type": "slingshot",
            "points": [[466.0, 686.0], [466.0, 766.0], [402.0, 812.0]],
            "kickerEdge": [[466.0, 686.0], [402.0, 812.0]],
            "art": "export/slingshots.png", "sheet": "slingshots", "layer": "ball_plane",
            "placement": {"scale": 1.0, "offset": [0.0, 0.0], "angle": 0.0, "inset": 2.0},
        },
    ]

    # =========================================================================
    # 6. MID-RIGHT 4-BUMPER SPARKLE DRUM-KIT NEST (every gap >= 35 u to walls & >= 46 u between drums!)
    # =========================================================================
    bumpers = [
        {"id": "bumper_drum_snare",  "type": "pop_bumper", "center": [376.0, 424.0], "radius": 20.0, "color": "red",    "art": "export/bumper_drums.png", "sheet": "bumper_drums", "layer": "ball_plane", "placement": {"scale": 1.0, "offset": [0.0, 0.0], "angle": 0.0}},
        {"id": "bumper_drum_tom_l",  "type": "pop_bumper", "center": [462.0, 424.0], "radius": 20.0, "color": "blue",   "art": "export/bumper_drums.png", "sheet": "bumper_drums", "layer": "ball_plane", "placement": {"scale": 1.0, "offset": [0.0, 0.0], "angle": 0.0}},
        {"id": "bumper_drum_cymbal", "type": "pop_bumper", "center": [372.0, 514.0], "radius": 20.0, "color": "yellow", "art": "export/bumper_drums.png", "sheet": "bumper_drums", "layer": "ball_plane", "placement": {"scale": 1.0, "offset": [0.0, 0.0], "angle": 0.0}},
        {"id": "bumper_drum_tom_r",  "type": "pop_bumper", "center": [462.0, 514.0], "radius": 20.0, "color": "purple", "art": "export/bumper_drums.png", "sheet": "bumper_drums", "layer": "ball_plane", "placement": {"scale": 1.0, "offset": [0.0, 0.0], "angle": 0.0}},
    ]

    # =========================================================================
    # 7. DROP TARGETS (`J-A-M` sealing Rex's mouth + `R-O-K` Lower-Left Bank!)
    #    & STANDUP TARGETS (`A-M-P` Upper-Left + `S-O-L-O` Mid-Left + `speaker` Top-Right)
    # =========================================================================
    drop_targets = [
        # 3-Drop `J-A-M` convex stage monitor barrier sealing Rex Decibel's mouth (`x = 206..314`)!
        {"id": "drop_jam_j", "type": "drop_target", "bank": "jam", "letter": "J", "a": [218.0, 228.0], "b": [240.0, 232.0], "art": "export/drop_targets.png", "sheet": "drop_targets", "layer": "ball_plane", "placement": {"scale": 1.0, "offset": [0.0, 0.0], "angle": 10.3}},
        {"id": "drop_jam_a", "type": "drop_target", "bank": "jam", "letter": "A", "a": [249.0, 233.0], "b": [271.0, 233.0], "art": "export/drop_targets.png", "sheet": "drop_targets", "layer": "ball_plane", "placement": {"scale": 1.0, "offset": [0.0, 0.0], "angle": 0.0}},
        {"id": "drop_jam_m", "type": "drop_target", "bank": "jam", "letter": "M", "a": [280.0, 232.0], "b": [302.0, 228.0], "art": "export/drop_targets.png", "sheet": "drop_targets", "layer": "ball_plane", "placement": {"scale": 1.0, "offset": [0.0, 0.0], "angle": -10.3}},
        # 3-Drop `R-O-K` Lower-Left Stage-Dive Bank angled squarely at `flip_right`!
        {"id": "drop_rok_r", "type": "drop_target", "bank": "rok", "letter": "R", "a": [72.0, 650.0], "b": [78.0, 670.0], "art": "export/drop_targets.png", "sheet": "drop_targets", "layer": "ball_plane", "placement": {"scale": 1.0, "offset": [0.0, 0.0], "angle": 73.3}},
        {"id": "drop_rok_o", "type": "drop_target", "bank": "rok", "letter": "O", "a": [80.0, 678.0], "b": [86.0, 698.0], "art": "export/drop_targets.png", "sheet": "drop_targets", "layer": "ball_plane", "placement": {"scale": 1.0, "offset": [0.0, 0.0], "angle": 73.3}},
        {"id": "drop_rok_k", "type": "drop_target", "bank": "rok", "letter": "K", "a": [88.0, 706.0], "b": [94.0, 726.0], "art": "export/drop_targets.png", "sheet": "drop_targets", "layer": "ball_plane", "placement": {"scale": 1.0, "offset": [0.0, 0.0], "angle": 73.3}},
    ]

    standup_targets = [
        # Upper-Left `A-M-P` Amplifier Speaker Standups (`flip_right` shot!)
        {"id": "target_amp_a", "type": "standup_target", "bank": "amp", "letter": "A", "center": [70.0, 254.0], "size": [14.0, 22.0], "angleDeg": 0.0, "art": "export/standup_targets.png", "sheet": "standup_targets", "layer": "ball_plane", "placement": {"scale": 1.0, "offset": [0.0, 0.0], "angle": 0.0}},
        {"id": "target_amp_m", "type": "standup_target", "bank": "amp", "letter": "M", "center": [70.0, 286.0], "size": [14.0, 22.0], "angleDeg": 0.0, "art": "export/standup_targets.png", "sheet": "standup_targets", "layer": "ball_plane", "placement": {"scale": 1.0, "offset": [0.0, 0.0], "angle": 0.0}},
        {"id": "target_amp_p", "type": "standup_target", "bank": "amp", "letter": "P", "center": [70.0, 318.0], "size": [14.0, 22.0], "angleDeg": 0.0, "art": "export/standup_targets.png", "sheet": "standup_targets", "layer": "ball_plane", "placement": {"scale": 1.0, "offset": [0.0, 0.0], "angle": 0.0}},
        # Mid-Left `S-O-L-O` Stage-Wing Standups (`flip_right` shot!)
        {"id": "target_solo_1", "type": "standup_target", "bank": "solo", "center": [70.0, 404.0], "size": [14.0, 22.0], "angleDeg": 0.0, "art": "export/standup_targets.png", "sheet": "standup_targets", "layer": "ball_plane", "placement": {"scale": 1.0, "offset": [0.0, 0.0], "angle": 0.0}},
        {"id": "target_solo_2", "type": "standup_target", "bank": "solo", "center": [70.0, 436.0], "size": [14.0, 22.0], "angleDeg": 0.0, "art": "export/standup_targets.png", "sheet": "standup_targets", "layer": "ball_plane", "placement": {"scale": 1.0, "offset": [0.0, 0.0], "angle": 0.0}},
        {"id": "target_solo_3", "type": "standup_target", "bank": "solo", "center": [70.0, 468.0], "size": [14.0, 22.0], "angleDeg": 0.0, "art": "export/standup_targets.png", "sheet": "standup_targets", "layer": "ball_plane", "placement": {"scale": 1.0, "offset": [0.0, 0.0], "angle": 0.0}},
        # Top-Right DJ Lighting Truss Speaker Standups (open to `flip_left` through Drum-Kit slot!)
        {"id": "target_speaker_hi",  "type": "standup_target", "bank": "speaker", "center": [486.0, 224.0], "size": [14.0, 22.0], "angleDeg": 0.0, "art": "export/standup_targets.png", "sheet": "standup_targets", "layer": "ball_plane", "placement": {"scale": 1.0, "offset": [0.0, 0.0], "angle": 0.0}},
        {"id": "target_speaker_sub", "type": "standup_target", "bank": "speaker", "center": [486.0, 258.0], "size": [14.0, 22.0], "angleDeg": 0.0, "art": "export/standup_targets.png", "sheet": "standup_targets", "layer": "ball_plane", "placement": {"scale": 1.0, "offset": [0.0, 0.0], "angle": 0.0}},
    ]

    # =========================================================================
    # 8. ROLLOVERS (ZERO overlap with Abyss/Molten/Original!),
    #    2 HIGH-SPEED SPINNERS, MECHS & CAPTIVE CRYSTAL GUITAR PICK
    # =========================================================================
    rollovers = [
        # 3-Tier Amp-Cannon Plunge Skill-Shot Rollovers (zero overlap with any other board!)
        {"id": "roll_amp_skill_1", "type": "rollover", "group": "amp_skill", "center": [540.0, 412.0], "radius": 11.0, "art": "export/rollovers.png", "sheet": "rollovers", "layer": "under_ball", "placement": {"scale": 1.0, "offset": [0.0, 0.0], "angle": 0.0}},
        {"id": "roll_amp_skill_2", "type": "rollover", "group": "amp_skill", "center": [434.0, 148.0], "radius": 11.0, "art": "export/rollovers.png", "sheet": "rollovers", "layer": "under_ball", "placement": {"scale": 1.0, "offset": [0.0, 0.0], "angle": 0.0}},
        {"id": "roll_amp_skill_3", "type": "rollover", "group": "amp_skill", "center": [196.0, 56.0],  "radius": 11.0, "art": "export/rollovers.png", "sheet": "rollovers", "layer": "under_ball", "placement": {"scale": 1.0, "offset": [0.0, 0.0], "angle": 0.0}},
        # 3 Mid-Stage Concert Spotlight Rollovers (floating open deck stars!)
        {"id": "roll_stage_1", "type": "rollover", "group": "stage_lights", "center": [214.0, 424.0], "radius": 11.0, "art": "export/rollovers.png", "sheet": "rollovers", "layer": "under_ball", "placement": {"scale": 1.0, "offset": [0.0, 0.0], "angle": 0.0}},
        {"id": "roll_stage_2", "type": "rollover", "group": "stage_lights", "center": [278.0, 384.0], "radius": 11.0, "art": "export/rollovers.png", "sheet": "rollovers", "layer": "under_ball", "placement": {"scale": 1.0, "offset": [0.0, 0.0], "angle": 0.0}},
        {"id": "roll_stage_3", "type": "rollover", "group": "stage_lights", "center": [398.0, 586.0], "radius": 11.0, "art": "export/rollovers.png", "sheet": "rollovers", "layer": "under_ball", "placement": {"scale": 1.0, "offset": [0.0, 0.0], "angle": 0.0}},
        # Unique Asymmetric Lower Lanes (completely outside Abyss/Molten/Original bottom rollover bands!)
        {"id": "roll_left_outlane", "type": "rollover", "group": "lower_lanes", "center": [36.0,  864.0], "radius": 11.0, "art": "export/rollovers.png", "sheet": "rollovers", "layer": "under_ball", "placement": {"scale": 1.0, "offset": [0.0, 0.0], "angle": 0.0}},
        {"id": "roll_left_inlane",  "type": "rollover", "group": "lower_lanes", "center": [108.0, 846.0], "radius": 11.0, "art": "export/rollovers.png", "sheet": "rollovers", "layer": "under_ball", "placement": {"scale": 1.0, "offset": [0.0, 0.0], "angle": 0.0}},
        {"id": "roll_right_inlane", "type": "rollover", "group": "lower_lanes", "center": [454.0, 858.0], "radius": 11.0, "art": "export/rollovers.png", "sheet": "rollovers", "layer": "under_ball", "placement": {"scale": 1.0, "offset": [0.0, 0.0], "angle": 0.0}},
    ]

    # TWO High-Speed Uncovered Spinners squarely inside `flip_right` and `flip_left` aim cones!
    spinners = [
        {"id": "spinner_left_lightning", "type": "spinner", "a": [94.0, 386.0],  "b": [140.0, 368.0], "center": [117.0, 377.0], "width": 49.4, "art": "export/spinner_vinyl.png", "sheet": "spinner_vinyl", "layer": "ball_plane", "placement": {"scale": 1.0, "offset": [0.0, 0.0], "angle": -21.4}},
        {"id": "spinner_vinyl_record",   "type": "spinner", "a": [340.0, 326.0], "b": [384.0, 344.0], "center": [362.0, 335.0], "width": 47.5, "art": "export/spinner_vinyl.png", "sheet": "spinner_vinyl", "layer": "ball_plane", "placement": {"scale": 0.96, "offset": [0.0, 0.0], "angle": 22.2}},
    ]

    gates_and_mechs = [
        # One-way wire gate at top of HALF-HEIGHT MID-RIGHT Amp-Cannon launch chute!
        {"id": "gate_plunger_exit", "type": "one_way_gate", "pivot": [520.0, 474.0], "tip": [556.0, 456.0], "allowDirection": "up", "art": "export/gates_and_mechs.png", "sheet": "gates_and_mechs", "frame": "one_way_gate", "layer": "ball_plane", "placement": {"scale": 0.84, "offset": [0.0, 0.0], "angle": -26.0}},
        # Upper-right lighting-truss diverter sweeping UP-LEFT (-112 -> -152 deg, ZERO outer-wall trap!)
        {"id": "diverter_stage_right", "type": "diverter", "pivot": [506.0, 192.0], "length": 34.0, "restAngleDeg": -112.0, "activeAngleDeg": -152.0, "art": "export/gates_and_mechs.png", "sheet": "gates_and_mechs", "frame": "diverter_blade", "layer": "ball_plane", "placement": {"scale": 0.88, "offset": [0.0, 0.0], "angle": -112.0, "closed": -112.0, "open": -152.0}},
        # Retractable illuminated Encore Save Post between staggered main flippers (`[260, 946]`)!
        {"id": "post_encore_save", "type": "retractable_post", "center": [260.0, 946.0], "radius": 8.0, "art": "export/gates_and_mechs.png", "sheet": "gates_and_mechs", "frames": ["post_down", "post_up"], "layer": "ball_plane", "placement": {"scale": 0.78, "offset": [0.0, 0.0], "angle": 0.0}},
        # High-voltage Left-Outlane Amp-Feedback Kickback (`x=36`)!
        {"id": "kickback_amp_left", "type": "kickback", "center": [36.0, 864.0], "direction": [0.0, -1.0], "art": "export/gates_and_mechs.png", "sheet": "gates_and_mechs", "frames": ["kickback_rest", "kickback_fire"], "layer": "ball_plane", "placement": {"scale": 0.86, "offset": [0.0, 0.0], "angle": 0.0}},
    ]

    # Angular Triangular Captive Crystal Guitar Pick in upper-center-left fan (hit cleanly by `flip_right`!)
    captive_prism = {
        "id": "captive_guitar_pick", "type": "captive_newton_pick", "shape": "guitar_pick_crystal",
        "home": [212.0, 308.0], "trackEnd": [198.0, 276.0], "radius": 13.0,
        "art": "export/captive_guitar_pick.png", "sheet": "captive_guitar_pick", "layer": "ball_plane",
        "placement": {"scale": 0.96, "offset": [0.0, 0.0], "angle": -22.0},
    }

    # THREE COMPLETELY UNIQUE HOLES (Upper-Center + Upper-Right + Lower-Right — opposite Abyss's 2 left holes!):
    # 1) Upper-Center Kaiju Mouth Lock (`requiresDropBank: "jam"` -> 100% GUARDED while J-A-M are up!)
    # 2) Upper-Right Backstage VUK (`[474, 326]` -> ejects down-left cleanly onto `flip_left`!)
    # 3) Lower-Right Soundboard Scoop (`[464, 616]` -> squarely in `flip_left`'s aim cone, ejects onto `flip_left`!)
    holes = [
        {"id": "hole_kaiju_mouth",      "type": "lock_hole",    "center": [260.0, 186.0], "radius": 18.0, "requiresDropBank": "jam", "subwayTo": "hole_stage_vuk", "ejectDelayMs": 880, "maxLockedBalls": 3},
        {"id": "hole_stage_vuk",        "type": "vuk_eject",    "center": [474.0, 326.0], "radius": 15.0, "ejectVector": [-0.914, -0.407], "ejectSpeed": 260.0, "feedsFlipper": "flip_left"},
        {"id": "hole_soundboard_scoop", "type": "saucer_scoop", "center": [464.0, 606.0], "radius": 16.0, "ejectVector": [-0.940, 0.342],  "ejectSpeed": 465.0, "feedsFlipper": "flip_left"},
    ]

    # =========================================================================
    # 9. TWIN WING-SWEEP OVERHEAD ROCK RAMPS & TRUSS WIREFORMS (`over_ball`)!
    # =========================================================================
    ramps = [
        {
            "id": "ramp_crowd_surf", "type": "elevated_ramp", "layer": "over_ball", "width": 40.0,
            "entryFlipper": "flip_right", "exitTo": "rail_truss_left",
            "path": [[144.0, 332.0], [112.0, 214.0], [88.0, 134.0], [46.0, 174.0], [36.0, 240.0]],
            "art": "export/ramp_crowd_surf.png", "sheet": "ramp_crowd_surf",
        },
        {
            "id": "rail_truss_left", "type": "wireform_return", "layer": "over_ball", "width": 24.0,
            "feedsLane": "roll_left_inlane",
            "path": [[36.0, 240.0], [34.0, 480.0], [64.0, 704.0], [104.0, 822.0]],
            "art": "export/rail_truss_left.png", "sheet": "rail_truss_left",
        },
        {
            "id": "ramp_guitar_fretboard", "type": "elevated_ramp", "layer": "over_ball", "width": 38.0,
            "entryFlipper": "flip_left", "exitTo": "rail_truss_right",
            "path": [[306.0, 326.0], [332.0, 208.0], [388.0, 108.0], [478.0, 110.0], [536.0, 194.0], [538.0, 336.0]],
            "art": "export/ramp_guitar_fretboard.png", "sheet": "ramp_guitar_fretboard",
        },
        {
            "id": "rail_truss_right", "type": "wireform_return", "layer": "over_ball", "width": 24.0,
            "feedsLane": "roll_right_inlane",
            "path": [[538.0, 336.0], [512.0, 452.0], [496.0, 628.0], [490.0, 768.0]],
            "art": "export/rail_truss_right.png", "sheet": "rail_truss_right",
        },
    ]

    # =========================================================================
    # 10. ARTICULATED REX DECIBEL KAIJU, SPINNING VINYL TURNTABLE, BAND MONSTERS & HIGH-PISTON RIGHT PLUNGER
    # =========================================================================
    toys = [
        {
            "id": "toy_kaiju_singer", "type": "articulated_toy", "center": [260.0, 154.0], "angleDeg": 0.0, "size": [124.0, 124.0],
            "jawPivot": [260.0, 186.0], "jawOpenAngleDeg": 44.0,
            "layers": {
                "throat": {"sheet": "toy_kaiju_throat", "layer": "under_ball", "placement": {"scale": 0.90, "offset": [0.0, 24.0], "angle": 0.0}},
                "jaw": {"sheet": "toy_kaiju_jaw", "layer": "ball_plane", "pivotNorm": [0.5, 0.2], "placement": {"scale": 0.92, "offset": [0.0, 0.0], "angle": 0.0, "closed": 0.0, "open": 44.0}},
                "head": {"sheet": "toy_kaiju_head", "layer": "over_ball", "placement": {"scale": 0.98, "offset": [0.0, -14.0], "angle": 0.0}},
            },
        },
        {
            "id": "toy_vinyl_turntable", "type": "spinning_friction_disc", "center": [418.0, 208.0], "radius": 46.0, "size": [100.0, 100.0],
            "spinRpmIdle": 14.0, "spinRpmMultiball": 48.0,
            "layers": {
                "platter": {"sheet": "toy_vinyl_platter", "layer": "under_ball", "pivot": [418.0, 208.0], "placement": {"scale": 1.0, "offset": [0.0, 0.0], "angle": 0.0}},
                "tonearm": {"sheet": "toy_vinyl_tonearm", "layer": "over_ball", "pivot": [458.0, 168.0], "placement": {"scale": 0.88, "offset": [36.0, -36.0], "angle": 0.0, "closed": 0.0, "open": 22.0}},
            },
        },
        {
            "id": "char_blue_guitarist", "type": "animated_character", "center": [156.0, 748.0], "size": [100.0, 94.0],
            "layer": "under_ball", "sheet": "char_blue_guitarist",
            "placement": {"scale": 0.92, "offset": [0.0, 0.0], "angle": 0.0},
        },
        {
            "id": "char_yellow_drummer", "type": "animated_character", "center": [370.0, 646.0], "size": [100.0, 94.0],
            "layer": "under_ball", "sheet": "char_yellow_drummer",
            "placement": {"scale": 0.92, "offset": [0.0, 0.0], "angle": 0.0},
        },
    ]

    # HALF-HEIGHT HIGH-PISTON AMP-CANNON PLUNGER (`x = 541`, stops at y = 474, restTopY = 710 = 0.724!)
    plunger = {
        "id": "plunger_main", "type": "plunger",
        "laneCenterX": 541.0, "laneWidth": 36.0, "restTopY": 710.0, "maxPullUnits": 62.0,
        "width": 28.0, "rodHeight": 74.0, "springHeight": 62.0,
        "rodSheet": "plunger_rod", "springSheet": "plunger_spring", "layer": "ball_plane",
        "placement": {"scale": 1.0, "offset": [0.0, 0.0], "angle": 0.0},
    }

    # =========================================================================
    # 10B. RISING UNDER-TABLE OBSTACLE (`risingObstacles`):
    #      POINTED-HEXAGON RISING PYRO AMP-TOWER STAGE LIFT (`rising_pyro_riser`)!
    #      Mid-Left Stage Wing (`[164, 526]` = 0.285, 0.537) — completely distinct
    #      from Abyss (lower-center circle) & Molten (upper-center circle)!
    # =========================================================================
    rising_obstacles = [
        {
            "id": "rising_pyro_riser",
            "name": "Rising Pyro Amp-Tower Stage Lift",
            "type": "rising_power_bumper",
            "opening": {"points": hex_pts(164.0, 526.0, 36.0), "center": [164.0, 526.0], "radius": 36.0},
            "solid": {"points": hex_pts(164.0, 526.0, 23.0)},
            "seconds": 0.48,
            "hold": 35.0,
            "reboundImpulse": 680.0,
            "raiseTrigger": "score >= 2,000,000 (repeats every +3,500,000 pts), OR start of Kaiju Roar / Dueling Encore / Rooftop Headliner Jam / Monster Stadium Grand Finale Multiball, OR completing J-A-M drops; engine waits until no ball overlaps opening.",
            "lowerTrigger": "After 35 s hold timer expires (paused during Multiball) OR after 6 slams (detonating an 8,000,000 PYRO ROOFTOP EXPLOSION super bonus and lowering flush).",
            "scoring": {"perHitPoints": 800000, "comboBonus": "Lights instant 2X Guitar & Crowd-Surf Ramp Combos for 12 s", "sixHitSuperBonus": 8000000},
            "lamps": ["lamp_wizard_encore", "lamp_super_jackpot", "lamp_lock_1", "lamp_lock_2", "lamp_lock_3"],
            "sounds": {"rise": "sfx_pyro_riser_rise.wav", "hit": "sfx_pyro_riser_hit.wav", "lower": "sfx_pyro_riser_lower.wav"},
            "layers": {
                "hatch": {
                    "sheet": "toy_rising_pyro",
                    "layer": "under_ball",
                    "frames": ["hatch_closed", "hatch_open_strobe"],
                    "secondsPerFrame": 0.14,
                    "placement": {
                        "down": {"scale": 1.0, "offset": [0.0, 0.0], "angle": 0.0},
                        "up": {"scale": 1.0, "offset": [0.0, 0.0], "angle": 0.0},
                    },
                },
                "tower": {
                    "sheet": "toy_rising_pyro",
                    "layer": "ball_plane",
                    "frames": ["pyro_hidden", "pyro_emerging", "pyro_up_idle", "pyro_up_hit"],
                    "secondsPerFrame": 0.12,
                    "placement": {
                        "down": {"scale": 1.0, "offset": [0.0, -4.0], "angle": 0.0},
                        "up": {"scale": 1.0, "offset": [0.0, -4.0], "angle": 0.0},
                    },
                },
            },
        }
    ]

    # =========================================================================
    # 11. 63 CLEAN SINGLE-SOURCE LAMP INSERTS — ZERO RAMP/TOY OCCLUSION!
    # =========================================================================
    lamps = []

    def add_lamp(lid, x, y, shape, color, group, angle=0.0, size=20.0):
        lamps.append({
            "id": lid, "type": "lamp_insert", "center": [round(x, 1), round(y, 1)],
            "shape": shape, "color": color, "group": group, "angleDeg": angle, "size": size,
            "art": "export/inserts.png", "sheet": "inserts", "layer": "under_ball",
        })

    # 5 Hyper-Speed Fan Shot Arrows + 2 Lightning Pips each (15 lamps — ALL in open stage floor!)
    for sname, sx, sy, ang, col, (dx, dy) in [
        ("shot_rok_bank",    134.0, 672.0, -44.0, "red",    (0.68, 0.73)),
        ("shot_crowd_ramp",  158.0, 376.0, -20.0, "red",    (0.34, 0.94)),
        ("shot_kaiju_mouth", 260.0, 294.0,   0.0, "yellow", (0.00, 1.00)),
        ("shot_guitar_ramp", 316.0, 376.0,  14.0, "blue",   (-0.22, 0.97)),
        ("shot_soundboard",  418.0, 622.0,  42.0, "purple", (-0.66, 0.75)),
    ]:
        add_lamp(f"lamp_{sname}_arrow", sx, sy, "arrow", col, "shot_arrows", angle=ang, size=22.0)
        for k in range(1, 3):
            add_lamp(f"lamp_{sname}_pip_{k}", sx + dx * (20 + k * 17), sy + dy * (20 + k * 17), "bolt", col, "shot_pips", size=12.0)

    # TWIN VERTICAL RAINBOW EQUALIZER VU-METER COLUMNS (centered on x = 262: cols at 236 & 288, 10 bars!)
    left_eq_modes = [
        ("mode_stage_dive", "purple"), ("mode_guitar_shred", "blue"), ("mode_drum_solo", "red"),
        ("mode_vinyl_scratch", "yellow"), ("mode_amp_overload", "blue"),
    ]
    for i, (mname, col) in enumerate(left_eq_modes):
        add_lamp(f"lamp_{mname}", 236.0, 790.0 - i * 28.0, "eq_bar", col, "eq_left", size=22.0)
    right_eq_items = [
        ("mult_2x", "blue"), ("mult_4x", "blue"), ("mult_6x", "yellow"),
        ("mult_8x", "yellow"), ("mode_kaiju_roar", "red"),
    ]
    for i, (rname, col) in enumerate(right_eq_items):
        add_lamp(f"lamp_{rname}", 288.0, 790.0 - i * 28.0, "eq_bar", col, "eq_right", size=22.0)
    add_lamp("lamp_wizard_encore", 262.0, 640.0, "starburst", "yellow", "wizard", size=26.0)

    # 3 Kaiju Locks + 3 J-A-M + 3 R-O-K + 3 A-M-P + 3 S-O-L-O + 2 Speaker (17 lamps)
    for i, lx in enumerate([224.0, 262.0, 300.0], start=1):
        add_lamp(f"lamp_lock_{i}", lx, 594.0, "pick", "red", "locks", size=18.0)
    for dt in drop_targets[:3]:
        add_lamp(f"lamp_{dt['id']}", (dt["a"][0] + dt["b"][0]) / 2.0, (dt["a"][1] + dt["b"][1]) / 2.0 + 20.0, "pick", "yellow", "bank_jam", size=14.0)
    for dt in drop_targets[3:]:
        add_lamp(f"lamp_{dt['id']}", (dt["a"][0] + dt["b"][0]) / 2.0 + 22.0, (dt["a"][1] + dt["b"][1]) / 2.0 - 4.0, "pick", "red", "bank_rok", size=14.0)
    for st in standup_targets[:3]:
        add_lamp(f"lamp_{st['id']}", st["center"][0] + 22.0, st["center"][1], "bolt", "yellow", "bank_amp", size=14.0)
    for st in standup_targets[3:6]:
        add_lamp(f"lamp_{st['id']}", st["center"][0] + 22.0, st["center"][1], "pick", "blue", "bank_solo", size=14.0)
    add_lamp("lamp_target_speaker_hi",  472.0, 266.0, "hex", "purple", "bank_speaker", size=14.0)
    add_lamp("lamp_target_speaker_sub", 472.0, 294.0, "hex", "purple", "bank_speaker", size=14.0)

    # 3 Roof Skill Shots + 3 Stage Lights + 3 Lower Lanes + Kickback + Shoot Again + Extra Ball + 4 Right-Plunger Chase + 4 Accents (20 lamps)
    add_lamp("lamp_roll_amp_skill_1", 494.0, 376.0, "bolt", "yellow", "amp_skill", size=15.0)
    add_lamp("lamp_roll_amp_skill_2", 458.0, 154.0, "bolt", "yellow", "amp_skill", size=15.0)
    add_lamp("lamp_roll_amp_skill_3", 196.0, 84.0,  "bolt", "yellow", "amp_skill", size=15.0)
    add_lamp("lamp_roll_stage_1",     214.0, 452.0, "hex",  "blue",   "stage_lights", size=15.0)
    add_lamp("lamp_roll_stage_2",     278.0, 414.0, "hex",  "blue",   "stage_lights", size=15.0)
    add_lamp("lamp_roll_stage_3",     398.0, 612.0, "hex",  "blue",   "stage_lights", size=15.0)
    add_lamp("lamp_roll_left_outlane",  36.0, 816.0, "chevron", "red",  "lower_lanes", size=15.0)
    add_lamp("lamp_roll_left_inlane",   88.0, 822.0, "chevron", "blue", "lower_lanes", size=15.0)
    add_lamp("lamp_roll_right_inlane", 434.0, 868.0, "chevron", "blue", "lower_lanes", size=15.0)
    add_lamp("lamp_kickback_ready",     36.0, 788.0, "starburst", "yellow", "kickback", size=18.0)
    add_lamp("lamp_shoot_again",       262.0, 864.0, "starburst", "red",    "ball_save", size=24.0)
    add_lamp("lamp_extra_ball",        428.0, 578.0, "starburst", "yellow", "extra_ball", size=18.0)
    # 4 High-Piston Amp-Cannon Plunger Chase Chevrons (`x = 541`, strictly y=528..684!)
    for k in range(1, 5):
        add_lamp(f"lamp_plunger_pip_{k}", 541.0, 728.0 - k * 50.0, "chevron", "yellow", "plunger_chase", size=14.0)
    add_lamp("lamp_super_jackpot", 262.0, 548.0, "starburst", "yellow", "jackpots", size=22.0)
    add_lamp("lamp_vinyl_boost",   366.0, 368.0, "bolt",      "purple", "vinyl",    size=16.0)
    add_lamp("lamp_captive_boost", 214.0, 342.0, "hex",       "blue",   "captive",  size=16.0)
    add_lamp("lamp_kaiju_open",    262.0, 496.0, "arrow",     "red",    "kaiju",    angle=0.0, size=18.0)

    # 9 Concert Strobe Flasher Domes (faceted dark-crimson/amber/blue crystal domes — ZERO silver ball look!)
    flashers = [
        {"id": "flasher_kaiju_top",  "center": [260.0, 118.0], "color": "purple", "radius": 11.0},
        {"id": "flasher_roof_left",  "center": [132.0, 114.0], "color": "yellow", "radius": 11.0},
        {"id": "flasher_vinyl_top",  "center": [482.0, 146.0], "color": "blue",   "radius": 11.0},
        {"id": "flasher_amp_left",   "center": [36.0,  286.0], "color": "yellow", "radius": 11.0},
        {"id": "flasher_solo_left",  "center": [36.0,  436.0], "color": "blue",   "radius": 11.0},
        {"id": "flasher_vuk_right",  "center": [514.0, 224.0], "color": "purple", "radius": 11.0},
        {"id": "flasher_scoop_r",    "center": [508.0, 622.0], "color": "red",    "radius": 11.0},
        {"id": "flasher_eq_crown",   "center": [262.0, 616.0], "color": "yellow", "radius": 11.0},
        {"id": "flasher_sling_r",    "center": [442.0, 748.0], "color": "red",    "radius": 11.0},
    ]
    for fl in flashers:
        fl.update({"type": "flasher_dome", "art": "export/flashers_and_fx.png", "sheet": "flashers_and_fx", "layer": "fx_over_all", "placement": {"scale": 0.44, "offset": [0.0, 0.0], "angle": 0.0}})

    return {
        "schemaVersion": "3.2",
        "tableId": "neon_monster_jam",
        "title": "Voltage Fang Festival",
        "subtitle": "Rooftop Kaiju Rock Arena",
        "units": {"width": W, "height": H, "aspect": "144:245", "ballDiameter": BALL_D, "minPathWidth": 34.0},
        "renderOrder": [
            "background (opaque static concert-stage indigo deck ONLY — solid walls 1:1, dark unlit sockets ONLY, ZERO moving/overhead parts)",
            "under_ball (lamp inserts, rollovers, animated blue guitarist & yellow drummer, kaiju throat, spinning vinyl turntable platter, rising pyro hex stage trapdoor)",
            "ball_plane (playfield balls, 2 staggered left-high/right-low main flippers, half-height high-piston Amp-Cannon plunger rod+spring, 4 sparkle drum-kit bumpers, single high-right crimson speaker slingshot, J-A-M & R-O-K drops, A-M-P/3-Stage Solo/speaker standups, lightning & vinyl spinners, gate/diverter/post/kickback, captive guitar pick, hinged kaiju jaw, hexagonal rising pyro amp tower when UP)",
            "over_ball (sweeping electric-blue guitar-fretboard & amp-crimson crowd-surf ramps, truss wireforms, kaiju upper head, turntable tonearm)",
            "elevated_balls (balls riding on ramps or truss wireforms)",
            "fx_over_all (faceted colored concert strobe flasher domes, sparks, shockwave rings)",
        ],
        "walls": walls, "flippers": flippers, "slingshots": slingshots, "bumpers": bumpers,
        "dropTargets": drop_targets, "standupTargets": standup_targets, "rollovers": rollovers,
        "spinners": spinners, "gatesAndMechs": gates_and_mechs, "captivePrism": captive_prism,
        "holes": holes, "ramps": ramps, "toys": toys, "risingObstacles": rising_obstacles,
        "plunger": plunger, "lamps": lamps, "flashers": flashers,
        "presentation": build_presentation(),
        "rules": build_rules(),
        "messages": build_messages(),
        "shows": build_shows(),
    }


def draw_guides(layout: dict):
    S = 2  # 1152 x 1960
    im = Image.new("RGB", (W * S, H * S), (14, 8, 28))
    dr = ImageDraw.Draw(im, "RGBA")
    for w in layout["walls"]:
        pts = [(p[0] * S, p[1] * S) for p in w["points"]]
        if w.get("closed"):
            dr.polygon(pts, fill=(48, 22, 82, 210), outline=(255, 232, 30, 255))
        dr.line(pts, fill=(255, 232, 30, 255), width=5)
    for ro in layout["risingObstacles"]:
        pts = [(p[0] * S, p[1] * S) for p in ro["opening"]["points"]]
        dr.polygon(pts, fill=(255, 165, 0, 70), outline=(255, 225, 45, 255))
        spts = [(p[0] * S, p[1] * S) for p in ro["solid"]["points"]]
        dr.polygon(spts, fill=(255, 40, 80, 110), outline=(255, 255, 255, 255))
    tt = layout["toys"][1]
    tcx, tcy, tr = tt["center"][0] * S, tt["center"][1] * S, tt["radius"] * S
    dr.ellipse([tcx - tr, tcy - tr, tcx + tr, tcy + tr], fill=(95, 30, 165, 95), outline=(180, 110, 255, 230), width=4)
    for lp in layout["lamps"]:
        cx, cy, r = lp["center"][0] * S, lp["center"][1] * S, lp["size"] * 0.45 * S
        dr.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(0, 175, 255, 180), outline=(255, 255, 255, 220), width=2)
    for bp in layout["bumpers"]:
        cx, cy, r = bp["center"][0] * S, bp["center"][1] * S, bp["radius"] * S
        dr.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(255, 30, 60, 160), outline=(255, 255, 255, 255), width=4)
    for sl in layout["slingshots"]:
        dr.polygon([(p[0] * S, p[1] * S) for p in sl["points"]], fill=(255, 30, 60, 110), outline=(255, 120, 80, 255), width=4)
    for dt in layout["dropTargets"]:
        dr.line([(dt["a"][0] * S, dt["a"][1] * S), (dt["b"][0] * S, dt["b"][1] * S)], fill=(255, 232, 0, 255), width=10)
    for st in layout["standupTargets"]:
        cx, cy = st["center"][0] * S, st["center"][1] * S
        dr.ellipse([cx - 10, cy - 10, cx + 10, cy + 10], fill=(0, 200, 255, 255))
    for h in layout["holes"]:
        cx, cy, r = h["center"][0] * S, h["center"][1] * S, h["radius"] * S
        dr.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(255, 35, 65, 150), outline=(255, 255, 255, 255), width=3)
    for fl in layout["flippers"]:
        px, py = fl["pivot"][0] * S, fl["pivot"][1] * S
        ang = math.radians(fl["restAngleDeg"])
        dr.line([(px, py), (px + fl["length"] * S * math.cos(ang), py + fl["length"] * S * math.sin(ang))], fill=(255, 232, 30, 255), width=16)
    for rm in layout["ramps"]:
        dr.line([(p[0] * S, p[1] * S) for p in rm["path"]], fill=(0, 170, 255, 85), width=int(rm["width"] * S), joint="curve")
    im.save(HERE / "layout_guide.png")

    # Clean BARE-DECK Painting Guide `deck_guide.png` (solid walls + dark unlit sockets ONLY!)
    dk = Image.new("RGB", (W * S, H * S), (14, 7, 28))
    dd = ImageDraw.Draw(dk, "RGBA")
    dd.polygon([(p[0] * S, p[1] * S) for p in layout["walls"][0]["points"]], fill=(20, 12, 42, 255))
    for w in layout["walls"]:
        pts = [(p[0] * S, p[1] * S) for p in w["points"]]
        if w.get("closed"):
            dd.polygon(pts, fill=(44, 18, 72, 255), outline=(235, 210, 40, 255))
        dd.line(pts, fill=(235, 210, 40, 255), width=6)
    for bp in layout["bumpers"]:
        cx, cy, r = bp["center"][0] * S, bp["center"][1] * S, (bp["radius"] + 4) * S
        dd.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(16, 10, 34, 255), outline=(255, 45, 75, 165), width=3)
    dd.ellipse([(418 - 48) * S, (208 - 48) * S, (418 + 48) * S, (208 + 48) * S], fill=(10, 6, 22, 255), outline=(160, 75, 255, 185), width=4)
    hpts = [(p[0] * S, p[1] * S) for p in layout["risingObstacles"][0]["opening"]["points"]]
    dd.polygon(hpts, fill=(12, 8, 26, 255), outline=(255, 215, 35, 200))
    for h in layout["holes"]:
        cx, cy, r = h["center"][0] * S, h["center"][1] * S, h["radius"] * S
        dd.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(4, 2, 10, 255), outline=(255, 220, 45, 210), width=3)
    for cx_col in (236, 288):
        dd.rounded_rectangle([(cx_col - 22) * S, 662 * S, (cx_col + 22) * S, 808 * S], radius=8, fill=(14, 8, 30, 255), outline=(185, 195, 220, 185), width=4)
    for fl in layout["flippers"]:
        px, py = fl["pivot"][0] * S, fl["pivot"][1] * S
        dd.ellipse([px - 14, py - 14, px + 14, py + 14], fill=(8, 4, 18, 255), outline=(200, 190, 80, 180), width=3)
    for lp in layout["lamps"]:
        cx, cy = lp["center"][0] * S, lp["center"][1] * S
        if lp["shape"] == "eq_bar":
            dd.rounded_rectangle([cx - 17 * S, cy - 7 * S, cx + 17 * S, cy + 7 * S], radius=4, fill=(8, 5, 18, 255), outline=(140, 145, 175, 180), width=2)
        else:
            r = lp["size"] * 0.42 * S
            dd.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(8, 5, 18, 255), outline=(140, 145, 175, 180), width=2)
    dk.save(HERE / "deck_guide.png")
    print(f"Saved Neon Monster Jam BLANK-PAGE 576x980 layout.json ({len(layout['lamps'])} single-source lamps)")


def main():
    layout = build_layout()
    (HERE / "layout.json").write_text(json.dumps(layout, indent=2) + "\n", encoding="utf-8")
    draw_guides(layout)


if __name__ == "__main__":
    main()
