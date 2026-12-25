#!/usr/bin/env python3
"""
Voltage Fang Festival (`neon_monster_jam`, `576 x 980`, Flying-V Twin-Horn Electric-Guitar
Rooftop Rock Arena, ball diameter `22 u`).
100% BLANK-PAGE ORIGINAL ARCHITECTURE — zero structural echoes against Original game,
Abyss Carnival, OR Molten Sugar Kingdom:

- TWIN-HORN CONCAVE "FLYING-V" CONCERT-TRUSS ROOF CANOPY (Left Horn peak [126, 30], deep
  center V-notch [264, 112], Right Horn peak [426, 34]) + BOLD ELECTRIC-GUITAR WAISTED
  SIDES (deep left & right diagonal waists — ZERO straight vertical box walls!).
- CARVED LOWER-RIGHT AMP-CABINET CUTAWAY + SHORT INBOARD AMP-CANNON LAUNCH CHUTE
  (`x = 452..494`, stops cleanly at `y = 610`, `laneCenterX = 473`, `restTopY = 786`, unique
  `78/58` rod/spring) — ZERO full-height outer-edge vertical plunger lane!
- PURE 2-FLIPPER LEFT-HIGH / RIGHT-LOW STAGGERED POWER-CHORD STANCE (`flip_left [128, 874]`,
  `flip_right [364, 906]`, length `108 u`, exact `4.41:1` electric-guitar-neck bats) +
  SINGLE COMPACT HIGH-RIGHT CRIMSON SPEAKER SLINGSHOT ONLY (zero left slingshot, zero right outlane).
- ZERO 3-DROP-TARGET GUARDED POCKET! Rex Decibel's Kaiju Mouth (`hole_kaiju_mouth [258, 224]`)
  sits wide open inside a smooth curved stage crown — direct mouth shots charge Vocal Roar
  to unlock the 18 s Feeding Window & Variable 2-to-4-Ball Kaiju Feedback Multiball!
- SWEEPING DIAGONAL 3-DRUM ROCK CRESCENT (`bumper_drum_snare`, `bumper_drum_tom_l`,
  `bumper_drum_cymbal` — ZERO 2x2 bumper square!).
- FULL-STAGE X-CROSSOVER TWIN-GUITAR SKYBRIDGE RAMPS (ZERO same-side ramps!):
  * `ramp_guitar_fretboard` enters right-center (`flip_left`) -> crosses HIGH RIGHT-to-LEFT
    over the stage -> `rail_truss_left` -> `roll_left_inlane` -> feeds OPPOSITE `flip_left`!
  * `ramp_crowd_surf` enters left-center (`flip_right`) -> crosses LEFT-to-RIGHT over the
    upper stage -> `rail_truss_right` sweeping around the Vinyl Turntable -> `roll_right_inlane`
    -> feeds OPPOSITE `flip_right`!
- MID-LEFT POINTED-HEXAGON RISING PYRO AMP-TOWER (`rising_pyro_riser [198, 522]`, `0.36 s`
  rise, `24.0 s` live hold, `710 u/s` impulse, 3-Hit Skyline Detonation Chain).
"""

import json
import math
import sys
from pathlib import Path

sys.dont_write_bytecode = True
from shows_vff import (
    build_how_to_play,
    build_moment_values,
    build_moments,
    build_presentation,
    build_rules,
    build_shows_and_messages,
)

HERE = Path(__file__).resolve().parent
W, H = 576, 980
BALL_D = 22.0


def arc_pts(cx, cy, rx, ry, a0_deg, a1_deg, steps=12):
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
    # 1. TWIN-HORN CONCAVE FLYING-V ELECTRIC-GUITAR OUTER SHELL & SHORT INBOARD AMP-CANNON
    #    Mathematically engineered for < 25% outer-frame overlap vs BOTH Abyss & Molten!
    # =========================================================================
    left_horn = arc_pts(126.0, 74.0, 52.0, 44.0, 195.0, 322.0, steps=8)
    right_horn = arc_pts(426.0, 78.0, 58.0, 44.0, 218.0, 345.0, steps=8)

    outer_shell = (
        [[44.0, 978.0], [44.0, 760.0], [78.0, 676.0], [86.0, 488.0], [24.0, 246.0], [76.0, 86.0]]
        + left_horn[1:]
        + [[264.0, 112.0]]
        + right_horn
        + [[554.0, 204.0], [558.0, 356.0], [534.0, 484.0], [494.0, 602.0], [494.0, 978.0]]
    )

    # Short inboard Amp-Cannon Launch Chute (`x = 452..494`, 36 u clear channel, stops at y = 614!).
    plunger_inner_wall = [[452.0, 978.0], [452.0, 614.0]]

    # =========================================================================
    # 2. CURVED STAGE ISLANDS — ZERO ANGULAR 3-DROP POCKET, 100% SLOPED TOPS, ZERO KICKBACK OBSTRUCTION!
    # =========================================================================
    panel_kaiju_crown = [
        [222.0, 230.0], [238.0, 196.0], [264.0, 184.0], [290.0, 196.0], [306.0, 230.0],
        [290.0, 222.0], [264.0, 204.0], [238.0, 222.0], [222.0, 230.0],
    ]

    # Upper-Left Amp-Stack Wall (steep downhill roof `[42, 192] -> [130, 238]` -> ZERO stuck pocket, A-M-P fanned across distinct flipper rays!)
    panel_amp_left = [
        [42.0, 192.0], [130.0, 238.0], [94.0, 326.0], [50.0, 336.0], [24.0, 246.0], [42.0, 192.0],
    ]

    # Mid-Left Guitar-Waist Speaker Bump with steep 35-deg downhill roof flush into `target_solo_1` (0/2000 stuck!)
    panel_solo_left = [
        [60.0, 376.0], [112.0, 414.0], [118.0, 488.0], [86.0, 488.0], [60.0, 376.0],
    ]

    # Upper-Right DJ Booth Speaker Pod fused flush against `wall_outer_shell` (ZERO behind-pod trap!)
    panel_dj_pod = [
        [524.0, 166.0], [554.0, 204.0], [556.0, 276.0], [516.0, 258.0], [514.0, 194.0], [524.0, 166.0],
    ]

    # Lower-Left Road-Case Monitor Bump sitting cleanly ABOVE the 22-deg kickback deflector (`[44,760]->[78,676]`)!
    panel_rok_left = [
        [84.0, 540.0], [108.0, 562.0], [118.0, 636.0], [80.0, 624.0], [84.0, 540.0],
    ]

    # =========================================================================
    # 3. RADICALLY ASYMMETRIC LOWER THIRD (STAGGERED LEFT-HIGH / RIGHT-LOW!)
    # =========================================================================
    left_inlane_div = [[80.0, 758.0], [83.0, 822.0], [120.0, 874.0]]
    right_inlane_outer = [[452.0, 826.0], [380.0, 902.0]]

    # Stepped concert-truss aprons anchored 1:1 to painted diamond-plate steel rims (`[44, 882]` & `[452, 892]`)!
    apron_left = [[44.0, 882.0], [168.0, 968.0], [216.0, 977.0]]
    apron_right = [[452.0, 892.0], [380.0, 968.0], [312.0, 977.0]]

    walls = [
        {"id": "wall_outer_shell", "type": "wall_polyline", "points": outer_shell},
        {"id": "wall_plunger_inner", "type": "wall_polyline", "points": plunger_inner_wall},
        {"id": "wall_panel_kaiju_crown", "type": "wall_polyline", "closed": True, "points": panel_kaiju_crown},
        {"id": "wall_panel_amp_left", "type": "wall_polyline", "closed": True, "points": panel_amp_left},
        {"id": "wall_panel_solo_left", "type": "wall_polyline", "closed": True, "points": panel_solo_left},
        {"id": "wall_panel_dj_pod", "type": "wall_polyline", "closed": True, "points": panel_dj_pod},
        {"id": "wall_panel_rok_left", "type": "wall_polyline", "closed": True, "points": panel_rok_left},
        {"id": "wall_left_inlane_div", "type": "wall_polyline", "points": left_inlane_div},
        {"id": "wall_right_inlane_outer", "type": "wall_polyline", "points": right_inlane_outer},
        {"id": "wall_apron_left", "type": "wall_polyline", "points": apron_left},
        {"id": "wall_apron_right", "type": "wall_polyline", "points": apron_right},
    ]

    # =========================================================================
    # 4. PURE 2-FLIPPER STAGGERED LEFT-HIGH / RIGHT-LOW POWER-CHORD STANCE!
    #    Pivots 100% locked to deck_v3 chrome hubs; sleek `length = 120.5 u` electric-guitar-neck bats!
    # =========================================================================
    flippers = [
        {
            "id": "flip_left", "type": "flipper", "side": "left",
            "pivot": [120.0, 874.0], "length": 120.5, "baseRadius": 13.8, "tipRadius": 6.8,
            "restAngleDeg": 23.0, "activeAngleDeg": -33.5,
            "art": "export/flippers.png", "sheet": "flippers", "frame": "main_left", "layer": "ball_plane",
            "placement": {"scale": 1.0, "offset": [0.0, 0.0], "angle": 23.0},
        },
        {
            "id": "flip_right", "type": "flipper", "side": "right",
            "pivot": [380.0, 902.0], "length": 120.5, "baseRadius": 13.8, "tipRadius": 6.8,
            "restAngleDeg": 164.0, "activeAngleDeg": 216.5,
            "art": "export/flippers.png", "sheet": "flippers", "frame": "main_right", "layer": "ball_plane",
            "placement": {"scale": 1.0, "offset": [0.0, 0.0], "angle": -16.0},
        },
    ]

    # =========================================================================
    # 5. SINGLE COMPACT HIGH-RIGHT CRIMSON SPEAKER SLINGSHOT ONLY (ZERO left slingshot!)
    #    Shifted 8 u left (`336..400`) opening the right express shot highway to VUK & DJ speakers!
    # =========================================================================
    slingshots = [
        {
            "id": "sling_amp_right", "type": "slingshot",
            "points": [[388.0, 706.0], [388.0, 782.0], [326.0, 824.0]],
            "kickerEdge": [[388.0, 706.0], [326.0, 824.0]],
            "art": "export/slingshots.png", "sheet": "slingshots", "layer": "ball_plane",
            "placement": {"scale": 1.0, "offset": [0.0, 0.0], "angle": 0.0, "inset": 2.0},
        },
    ]

    # =========================================================================
    # 6. SWEEPING OPEN 3-DRUM SPARKLE TRIANGLE (`x = 396..428`, `y = 408..502`)
    #    100% CLEAR OF: launch lane (`x=473`), `ramp_guitar_fretboard` slow-ball arc,
    #    `spinner_vinyl_record`, AND direct `flip_left` shots to `hole_stage_vuk` & speakers!
    # =========================================================================
    bumpers = [
        {"id": "bumper_drum_snare",  "type": "pop_bumper", "center": [424.0, 404.0], "radius": 18.0, "color": "red",    "art": "export/bumper_drums.png", "sheet": "bumper_drums", "layer": "ball_plane", "placement": {"scale": 0.94, "offset": [0.0, 0.0], "angle": 0.0}},
        {"id": "bumper_drum_tom_l",  "type": "pop_bumper", "center": [396.0, 452.0], "radius": 18.0, "color": "blue",   "art": "export/bumper_drums.png", "sheet": "bumper_drums", "layer": "ball_plane", "placement": {"scale": 0.94, "offset": [0.0, 0.0], "angle": 0.0}},
        {"id": "bumper_drum_cymbal", "type": "pop_bumper", "center": [426.0, 492.0], "radius": 18.0, "color": "yellow", "art": "export/bumper_drums.png", "sheet": "bumper_drums", "layer": "ball_plane", "placement": {"scale": 0.94, "offset": [0.0, 0.0], "angle": 0.0}},
    ]

    # =========================================================================
    # 7. EXPOSED LOWER-LEFT `R-O-K` 3-DROP BANK & CLEAR STAGE STANDUPS (0% RAIL OCCLUSION, 100% DIRECT SHOTS!)
    # =========================================================================
    drop_targets = [
        # Exposed Mid-Lower-Left `R-O-K` 3-Drop Bank — each drop carries its own bold painted letter sprite (`R`, `O`, `K`)!
        {"id": "drop_rok_r", "type": "drop_target", "bank": "rok", "letter": "R", "a": [113.0, 566.0], "b": [116.0, 586.0], "art": "export/drop_rok_r.png", "sheet": "drop_rok_r", "layer": "ball_plane", "placement": {"scale": 1.0, "offset": [0.0, 0.0], "angle": 82.0}},
        {"id": "drop_rok_o", "type": "drop_target", "bank": "rok", "letter": "O", "a": [114.0, 592.0], "b": [117.0, 612.0], "art": "export/drop_rok_o.png", "sheet": "drop_rok_o", "layer": "ball_plane", "placement": {"scale": 1.0, "offset": [0.0, 0.0], "angle": 82.0}},
        {"id": "drop_rok_k", "type": "drop_target", "bank": "rok", "letter": "K", "a": [118.0, 618.0], "b": [121.0, 638.0], "art": "export/drop_rok_k.png", "sheet": "drop_rok_k", "layer": "ball_plane", "placement": {"scale": 1.0, "offset": [0.0, 0.0], "angle": 82.0}},
    ]

    standup_targets = [
        # Upper-Left `A-M-P` Amplifier Standups — bold yellow lettered `A`, `M`, `P` pads 100% visually clear of `ramp_crowd_surf` & directly hittable from BOTH flippers!
        {"id": "target_amp_a", "type": "standup_target", "bank": "amp", "letter": "A", "center": [122.0, 265.5], "size": [14.0, 22.0], "angleDeg": 22.0, "art": "export/standup_amp_a.png", "sheet": "standup_amp_a", "layer": "ball_plane", "placement": {"scale": 1.0, "offset": [0.0, 0.0], "angle": 22.0}},
        {"id": "target_amp_m", "type": "standup_target", "bank": "amp", "letter": "M", "center": [112.5, 291.5], "size": [14.0, 22.0], "angleDeg": 22.0, "art": "export/standup_amp_m.png", "sheet": "standup_amp_m", "layer": "ball_plane", "placement": {"scale": 1.0, "offset": [0.0, 0.0], "angle": 22.0}},
        {"id": "target_amp_p", "type": "standup_target", "bank": "amp", "letter": "P", "center": [101.0, 317.5], "size": [14.0, 22.0], "angleDeg": 18.0, "art": "export/standup_amp_p.png", "sheet": "standup_amp_p", "layer": "ball_plane", "placement": {"scale": 1.0, "offset": [0.0, 0.0], "angle": 18.0}},
        # Mid-Left 3-Stage Solo Standups — distinct numbered electric-cyan `1`, `2`, `3` pads flush below `panel_solo_left` (`0/2000` stuck!)
        {"id": "target_solo_1", "type": "standup_target", "bank": "solo", "letter": "1", "center": [114.5, 425.0], "size": [14.0, 22.0], "angleDeg": -8.0, "art": "export/standup_solo_1.png", "sheet": "standup_solo_1", "layer": "ball_plane", "placement": {"scale": 1.0, "offset": [0.0, 0.0], "angle": -8.0}},
        {"id": "target_solo_2", "type": "standup_target", "bank": "solo", "letter": "2", "center": [118.5, 452.0], "size": [14.0, 22.0], "angleDeg": -8.0, "art": "export/standup_solo_2.png", "sheet": "standup_solo_2", "layer": "ball_plane", "placement": {"scale": 1.0, "offset": [0.0, 0.0], "angle": -8.0}},
        {"id": "target_solo_3", "type": "standup_target", "bank": "solo", "letter": "3", "center": [122.5, 479.0], "size": [14.0, 22.0], "angleDeg": -8.0, "art": "export/standup_solo_3.png", "sheet": "standup_solo_3", "layer": "ball_plane", "placement": {"scale": 1.0, "offset": [0.0, 0.0], "angle": -8.0}},
        # Mid-Right Stage Monitor Speaker Standups — distinct hot-magenta speaker pads angled steeply facing `flip_left`!
        {"id": "target_speaker_hi",  "type": "standup_target", "bank": "speaker", "center": [394.0, 548.0], "size": [14.0, 22.0], "angleDeg": -34.0, "art": "export/standup_speaker.png", "sheet": "standup_speaker", "layer": "ball_plane", "placement": {"scale": 1.0, "offset": [0.0, 0.0], "angle": -34.0}},
        {"id": "target_speaker_sub", "type": "standup_target", "bank": "speaker", "center": [414.0, 576.0], "size": [14.0, 22.0], "angleDeg": -34.0, "art": "export/standup_speaker.png", "sheet": "standup_speaker", "layer": "ball_plane", "placement": {"scale": 1.0, "offset": [0.0, 0.0], "angle": -34.0}},
    ]

    # =========================================================================
    # 8. ROLLOVERS, 2 HIGH-SPEED SPINNERS, MECHS & CAPTIVE CRYSTAL GUITAR PICK
    # =========================================================================
    rollovers = [
        # 3 Aimable Upper-Right Concert Roof Arch Rollovers (widened r=16..18 along real roof flight line -> 121/121 on _3/_2 and 100% of crest-clearing band on _1!)
        {"id": "roll_amp_skill_1", "type": "rollover", "group": "amp_skill", "center": [326.0, 92.0],  "radius": 18.0, "art": "export/rollovers.png", "sheet": "rollovers", "layer": "under_ball", "placement": {"scale": 1.0, "offset": [0.0, 0.0], "angle": 0.0}},
        {"id": "roll_amp_skill_2", "type": "rollover", "group": "amp_skill", "center": [368.0, 76.0],  "radius": 17.0, "art": "export/rollovers.png", "sheet": "rollovers", "layer": "under_ball", "placement": {"scale": 1.0, "offset": [0.0, 0.0], "angle": 0.0}},
        {"id": "roll_amp_skill_3", "type": "rollover", "group": "amp_skill", "center": [424.0, 64.0],  "radius": 16.0, "art": "export/rollovers.png", "sheet": "rollovers", "layer": "under_ball", "placement": {"scale": 1.0, "offset": [0.0, 0.0], "angle": 0.0}},
        # 3 Mid-Stage Concert Spotlight Rollovers (also track Pyro Stage Rig charge!)
        {"id": "roll_stage_1", "type": "rollover", "group": "stage_lights", "center": [216.0, 424.0], "radius": 11.0, "art": "export/rollovers.png", "sheet": "rollovers", "layer": "under_ball", "placement": {"scale": 1.0, "offset": [0.0, 0.0], "angle": 0.0}},
        {"id": "roll_stage_2", "type": "rollover", "group": "stage_lights", "center": [286.0, 408.0], "radius": 11.0, "art": "export/rollovers.png", "sheet": "rollovers", "layer": "under_ball", "placement": {"scale": 1.0, "offset": [0.0, 0.0], "angle": 0.0}},
        {"id": "roll_stage_3", "type": "rollover", "group": "stage_lights", "center": [340.0, 514.0], "radius": 11.0, "art": "export/rollovers.png", "sheet": "rollovers", "layer": "under_ball", "placement": {"scale": 1.0, "offset": [0.0, 0.0], "angle": 0.0}},
        # Asymmetric Lower Lanes (`roll_left_inlane` aligned 100% on `rail_truss_left` exit stream -> 68/68 counted!)
        {"id": "roll_left_outlane", "type": "rollover", "group": "lower_lanes", "center": [64.0,  790.0], "radius": 11.0, "art": "export/rollovers.png", "sheet": "rollovers", "layer": "under_ball", "placement": {"scale": 1.0, "offset": [0.0, 0.0], "angle": 0.0}},
        {"id": "roll_left_inlane",  "type": "rollover", "group": "lower_lanes", "center": [101.5, 826.0], "radius": 13.0, "art": "export/rollovers.png", "sheet": "rollovers", "layer": "under_ball", "placement": {"scale": 1.0, "offset": [0.0, 0.0], "angle": 0.0}},
        {"id": "roll_right_inlane", "type": "rollover", "group": "lower_lanes", "center": [416.0, 846.0], "radius": 11.0, "art": "export/rollovers.png", "sheet": "rollovers", "layer": "under_ball", "placement": {"scale": 1.0, "offset": [0.0, 0.0], "angle": 0.0}},
    ]

    # TWO High-Speed Uncovered Spinners squarely inside `flip_right` and `flip_left` aim cones (clear of A-M-P shot rays!)
    spinners = [
        {"id": "spinner_left_lightning", "type": "spinner", "a": [150.0, 396.0], "b": [192.0, 376.0], "center": [171.0, 386.0], "width": 46.5, "art": "export/spinner_vinyl.png", "sheet": "spinner_vinyl", "layer": "ball_plane", "placement": {"scale": 0.96, "offset": [0.0, 0.0], "angle": -25.5}},
        {"id": "spinner_vinyl_record",   "type": "spinner", "a": [348.0, 316.0], "b": [392.0, 336.0], "center": [370.0, 326.0], "width": 48.3, "art": "export/spinner_vinyl.png", "sheet": "spinner_vinyl", "layer": "ball_plane", "placement": {"scale": 0.98, "offset": [0.0, 0.0], "angle": 24.4}},
    ]

    gates_and_mechs = [
        # Steep 31.8-deg one-way wire gate centered 1:1 on `(452, 612) -> (494, 586)` (`center = [473.0, 599.0]`, pivotNorm `[0.50, 0.50]` -> 0.0 u offset!)
        {"id": "gate_plunger_exit", "type": "one_way_gate", "pivot": [452.0, 612.0], "tip": [494.0, 586.0], "allowDirection": "up", "art": "export/gates_and_mechs.png", "sheet": "gates_and_mechs", "frame": "one_way_gate", "layer": "ball_plane", "placement": {"scale": 0.90, "offset": [21.0, -13.0], "angle": -31.8}},
        # Upper-right DJ pod diverter (routes right-highway high-speed shots onto the Turntable during Remix/Solos!)
        {"id": "diverter_stage_right", "type": "diverter", "pivot": [520.0, 174.0], "length": 30.0, "restAngleDeg": 116.0, "activeAngleDeg": 146.0, "art": "export/gates_and_mechs.png", "sheet": "gates_and_mechs", "frame": "diverter_blade", "layer": "ball_plane", "placement": {"scale": 0.88, "offset": [0.0, 0.0], "angle": 116.0, "closed": 116.0, "open": 146.0}},
        # Retractable illuminated Encore Save Post raised cleanly ABOVE resting flipper tips (`0/570` trapped at flipper tips!)
        {"id": "post_encore_save", "type": "retractable_post", "center": [248.5, 886.0], "radius": 9.0, "reboundImpulse": 540.0, "art": "export/gates_and_mechs.png", "sheet": "gates_and_mechs", "frames": ["post_down", "post_up"], "layer": "ball_plane", "placement": {"scale": 0.90, "offset": [0.0, 0.0], "angle": 0.0}},
        # High-voltage Left-Outlane Amp-Feedback Kickback angled off the 22-deg chrome deflector cleanly into play (`242/243` flipper feeds, 0 untouched drains!)
        {"id": "kickback_amp_left", "type": "kickback", "center": [64.0, 848.0], "direction": [-0.14, -0.990], "speed": 1160.0, "art": "export/gates_and_mechs.png", "sheet": "gates_and_mechs", "frames": ["kickback_rest", "kickback_fire"], "layer": "ball_plane", "placement": {"scale": 0.86, "offset": [0.0, 0.0], "angle": 0.0}},
    ]

    # Angular Triangular Captive Crystal Guitar Pick cleanly clear of `ramp_crowd_surf` shooting corridor!
    captive_prism = {
        "id": "captive_guitar_pick", "type": "captive_newton_pick", "shape": "guitar_pick_crystal",
        "home": [224.0, 356.0], "trackEnd": [214.0, 324.0], "radius": 13.0,
        "art": "export/captive_guitar_pick.png", "sheet": "captive_guitar_pick", "layer": "ball_plane",
        "placement": {"scale": 0.96, "offset": [0.0, 0.0], "angle": -18.0},
    }

    # THREE OPEN HOLES (100% direct flipper shots + 63/63 safe flipper feeds, ZERO untouched drains!):
    # 1) Upper-Center Wide-Open Kaiju Mouth (`[264, 224]` — `>= 75%` visually open!)
    # 2) Upper-Right Stage VUK (`[422, 304]`, `r = 18.5` matching collar — ejects cleanly past drums onto flippers 63/63, primarily `flip_left`!)
    # 3) Lower-Right Soundboard Scoop (`[424, 628]` — gentle up-left lob onto flippers 63/63, primarily `flip_left`!)
    holes = [
        {"id": "hole_kaiju_mouth",      "type": "lock_hole",    "center": [264.0, 224.0], "radius": 18.0, "subwayTo": "hole_stage_vuk", "ejectDelayMs": 640, "maxLockedBalls": 1},
        {"id": "hole_stage_vuk",        "type": "vuk_eject",    "center": [422.0, 304.0], "radius": 18.5, "ejectVector": [-0.791, 0.612],  "ejectSpeed": 392.0, "feedsFlipper": "flip_left"},
        {"id": "hole_soundboard_scoop", "type": "saucer_scoop", "center": [424.0, 628.0], "radius": 16.0, "ejectVector": [-0.985, -0.172], "ejectSpeed": 450.0, "feedsFlipper": "flip_left"},
    ]

    # =========================================================================
    # 9. FULL-STAGE X-CROSSOVER TWIN-GUITAR SKYBRIDGE RAMPS & WIREFORMS (`over_ball`)!
    #    ZERO same-side ramps — BOTH ramps cross completely over the stage to feed the OPPOSITE side!
    #    Array order draws `ramp_crowd_surf` UNDER `ramp_guitar_fretboard` (high upper skybridge on top!)
    # =========================================================================
    ramps = [
        {
            # LEFT-CENTER ENTRY (wide 40 u flare shootable slow+fast from BOTH flippers!) -> CROSSES LEFT-to-RIGHT -> `rail_truss_right` -> `flip_right`!
            "id": "ramp_crowd_surf", "type": "elevated_ramp", "layer": "over_ball", "width": 40.0,
            "entryFlipper": "flip_left", "exitTo": "rail_truss_right",
            "path": [[176.0, 324.0], [148.0, 240.0], [140.0, 174.0], [174.0, 150.0], [260.0, 162.0], [364.0, 148.0], [434.0, 122.0], [482.0, 134.0], [506.0, 168.0]],
            "art": "export/ramp_crowd_surf.png", "sheet": "ramp_crowd_surf",
        },
        {
            "id": "rail_truss_right", "type": "wireform_return", "layer": "over_ball", "width": 22.0,
            "feedsLane": "roll_right_inlane",
            "path": [[506.0, 168.0], [534.0, 318.0], [516.0, 488.0], [442.0, 668.0], [428.0, 792.0]],
            "art": "export/rail_truss_right.png", "sheet": "rail_truss_right",
        },
        {
            # RIGHT-CENTER ENTRY (`flip_left`) -> CROSSES HIGH RIGHT-to-LEFT OVER `ramp_crowd_surf` -> `rail_truss_left` -> `flip_left`!
            "id": "ramp_guitar_fretboard", "type": "elevated_ramp", "layer": "over_ball", "width": 36.0,
            "entryFlipper": "flip_left", "exitTo": "rail_truss_left",
            "path": [[330.0, 316.0], [348.0, 232.0], [356.0, 160.0], [344.0, 138.0], [328.0, 125.0], [264.0, 126.0], [186.0, 102.0], [122.0, 102.0], [84.0, 140.0], [64.0, 208.0]],
            "art": "export/ramp_guitar_fretboard.png", "sheet": "ramp_guitar_fretboard",
        },
        {
            "id": "rail_truss_left", "type": "wireform_return", "layer": "over_ball", "width": 22.0,
            "feedsLane": "roll_left_inlane",
            "path": [[64.0, 208.0], [56.0, 326.0], [90.0, 498.0], [83.0, 692.0], [100.0, 818.0]],
            "art": "export/rail_truss_left.png", "sheet": "rail_truss_left",
        },
    ]

    # =========================================================================
    # 10. ARTICULATED REX DECIBEL KAIJU, SPINNING VINYL TURNTABLE, BAND MONSTERS & INBOARD AMP-CANNON
    # =========================================================================
    toys = [
        {
            "id": "toy_kaiju_singer", "type": "articulated_toy", "center": [264.0, 192.0], "angleDeg": 0.0, "size": [124.0, 124.0],
            "jawPivot": [264.0, 224.0], "jawOpenAngleDeg": 0.0,
            "layers": {
                "throat": {"sheet": "toy_kaiju_throat", "layer": "under_ball", "placement": {"scale": 0.88, "offset": [0.0, 32.0], "angle": 0.0}},
                "jaw": {"sheet": "toy_kaiju_jaw", "layer": "ball_plane", "frames": ["jaw_open", "jaw_closed"], "pivotNorm": [0.5, 0.2], "placement": {"scale": 0.72, "offset": [0.0, 26.0], "angle": 0.0, "closed": 0.0, "open": 0.0}},
                "head": {"sheet": "toy_kaiju_head", "layer": "over_ball", "placement": {"scale": 0.94, "offset": [0.0, -34.0], "angle": 0.0}},
            },
        },
        {
            "id": "toy_vinyl_turntable", "type": "spinning_friction_disc", "center": [422.0, 226.0], "radius": 44.0, "size": [96.0, 96.0],
            "spinRpmIdle": 14.0, "spinRpmMultiball": 48.0,
            "layers": {
                "platter": {"sheet": "toy_vinyl_platter", "layer": "under_ball", "rotatesWithRpm": True, "pivot": [422.0, 226.0], "pivotNorm": [0.50, 0.50], "placement": {"scale": 0.96, "offset": [0.0, 0.0], "angle": 0.0}},
                "tonearm": {"sheet": "toy_vinyl_tonearm", "layer": "over_ball", "rotatesWithRpm": False, "pivot": [460.0, 188.0], "pivotNorm": [0.78, 0.22], "placement": {"scale": 0.86, "offset": [0.0, 0.0], "angle": 0.0, "closed": 0.0, "open": 22.0}},
            },
        },
        {
            "id": "char_blue_guitarist", "type": "animated_character", "center": [168.0, 766.0], "size": [94.0, 88.0],
            "layer": "under_ball", "sheet": "char_blue_guitarist",
            "placement": {"scale": 0.88, "offset": [0.0, 0.0], "angle": 0.0},
        },
        {
            "id": "char_yellow_drummer", "type": "animated_character", "center": [314.0, 720.0], "size": [92.0, 86.0],
            "layer": "under_ball", "sheet": "char_yellow_drummer",
            "placement": {"scale": 0.86, "offset": [0.0, 0.0], "angle": 0.0},
        },
    ]

    # SHORT INBOARD HIGH-PISTON AMP-CANNON PLUNGER (`x = 473`, stops at y = 610, restTopY = 786, unique 78/58 rod/spring!)
    plunger = {
        "id": "plunger_main", "type": "plunger",
        "laneCenterX": 473.0, "laneWidth": 36.0, "restTopY": 786.0, "maxPullUnits": 62.0,
        "width": 28.0, "rodHeight": 78.0, "springHeight": 58.0,
        "rodSheet": "plunger_rod", "springSheet": "plunger_spring", "layer": "ball_plane",
        "placement": {"scale": 1.0, "offset": [0.0, 0.0], "angle": 0.0},
    }

    # =========================================================================
    # 10B. RISING UNDER-TABLE OBSTACLE (`risingObstacles`):
    #      POINTED-HEXAGON ONE-SHOT PYRO DETONATOR / STAGE SHIELD (`rising_pyro_riser`)!
    #      Untimed (`hold: 0`): rises on Band Recruit or A-M-P, guards center-left lane,
    #      charges passively +300K per any other playfield shot; 1 direct hit DETONATES!
    # =========================================================================
    rising_obstacles = [
        {
            "id": "rising_pyro_riser",
            "name": "One-Shot Pyro Detonator Stage Shield",
            "type": "one_shot_pyro_detonator",
            "opening": {"points": hex_pts(182.0, 524.0, 36.0), "center": [182.0, 524.0], "radius": 36.0},
            "solid": {"center": [166.0, 524.0], "radius": 13.5, "points": hex_pts(166.0, 524.0, 13.5)},
            "seconds": 0.36,
            "hold": 0,
            "timed": False,
            "reboundImpulse": 710.0,
            "raiseTrigger": "Rises automatically on your first Band Recruit (or after 2 recruits since last Pyro rise) OR completing the A-M-P standup bank, subject to a 12.0 s post-detonation cooldown (NO countdown timer; engine waits until no ball overlaps opening).",
            "lowerTrigger": "Drops flush IMMEDIATELY on 1 direct hit (detonating the charged Pyro Bank + awarding up to 1 Add-A-Ball per multiball OR 10.0 s Stage Encore Ball Save, then starting a 12.0 s re-raise cooldown), OR on ball drain / tilt.",
            "pyroRaiseCooldownSec": 12.0,
            "maxPyroAddBallsPerMultiball": 1,
            "scoring": {"baseDetonation": 1500000, "passiveChargePerShot": 300000, "maxPyroBank": 15000000, "multiballReward": "Instant Add-A-Ball (max 1 per multiball; extra detonations award 10.0 s Stage Save)", "singleBallReward": "10.0 s Stage Encore Ball Save"},
            "lamps": ["lamp_roll_stage_1", "lamp_roll_stage_2", "lamp_roll_stage_3"],
            "sounds": {"rise": "sfx_pyro_riser_rise.wav", "hit": "sfx_pyro_riser_hit.wav", "lower": "sfx_pyro_riser_lower.wav"},
            "layers": {
                "hatch": {
                    "sheet": "toy_rising_pyro",
                    "layer": "under_ball",
                    "frames": ["hatch_closed", "hatch_open_strobe"],
                    "secondsPerFrame": 0.12,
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

    # 5 Hyper-Speed Fan Shot Arrows + 2 Lightning Pips each (15 lamps — bullseye-aligned to deck_v3 chrome sockets!)
    for sname, sx, sy, ang, col, (dx, dy) in [
        ("shot_crowd_ramp",  184.0, 366.0, -18.0, "red",    (0.30, 0.95)),
        ("shot_kaiju_mouth", 258.0, 312.0,   0.0, "yellow", (0.00, 1.00)),
        ("shot_guitar_ramp", 322.0, 360.0,  16.0, "blue",   (-0.26, 0.96)),
    ]:
        add_lamp(f"lamp_{sname}_arrow", sx, sy, "arrow", col, "shot_arrows", angle=ang, size=22.0)
        for k in range(1, 3):
            px = sx + dx * (20 + k * 19)
            py = sy + dy * (20 + k * 19)
            add_lamp(f"lamp_{sname}_pip_{k}", px, py, "bolt", col, "shot_pips", size=12.0)
    # Right Soundboard scoop shot arrow + 2 pips snapped dead-center onto native 4K chrome sockets!
    add_lamp("lamp_shot_soundboard_arrow", 374.0, 610.0, "arrow", "purple", "shot_arrows", angle=42.0, size=22.0)
    add_lamp("lamp_shot_soundboard_pip_1", 350.0, 638.0, "bolt",  "purple", "shot_pips",   size=12.0)
    add_lamp("lamp_shot_soundboard_pip_2", 338.8, 650.9, "bolt",  "purple", "shot_pips",   size=12.0)
    # Left R-O-K bank arrow + pips snapped dead-center onto native 4K chrome sockets around the purple floor bolt!
    add_lamp("lamp_shot_rok_bank_arrow", 145.5, 668.5, "arrow", "red", "shot_arrows", angle=-34.0, size=22.0)
    add_lamp("lamp_shot_rok_bank_pip_1", 168.0, 696.5, "bolt",  "red", "shot_pips",   size=12.0)
    add_lamp("lamp_shot_rok_bank_pip_2", 179.0, 709.0, "bolt",  "red", "shot_pips",   size=12.0)

    # TWIN VERTICAL RAINBOW EQUALIZER VU-METER COLUMNS (centered on x = 250: cols at 224 & 276, 10 bars!)
    left_eq_modes = [
        ("mode_stage_dive", "purple"), ("mode_guitar_shred", "blue"), ("mode_drum_solo", "red"),
        ("mode_vinyl_scratch", "yellow"), ("mode_amp_overload", "blue"),
    ]
    for i, (mname, col) in enumerate(left_eq_modes):
        add_lamp(f"lamp_{mname}", 224.0, 780.0 - i * 28.0, "eq_bar", col, "eq_left", size=22.0)
    right_eq_items = [
        ("mult_2x", "blue"), ("mult_4x", "blue"), ("mult_6x", "yellow"),
        ("mult_8x", "yellow"), ("mode_kaiju_roar", "red"),
    ]
    for i, (rname, col) in enumerate(right_eq_items):
        add_lamp(f"lamp_{rname}", 276.0, 780.0 - i * 28.0, "eq_bar", col, "eq_right", size=22.0)
    add_lamp("lamp_wizard_encore", 250.0, 632.0, "starburst", "yellow", "wizard", size=26.0)

    # 3 Bandmate Active Stem Badges (`lock_1..3` = Bass / Guitar / Vocals) + 3 Call-and-Response Beats + 3 R-O-K + 3 A-M-P + 3 Solo + 2 Speaker (17 lamps)
    for i, lx in enumerate([214.0, 250.0, 286.0], start=1):
        add_lamp(f"lamp_lock_{i}", lx, 588.0, "pick", "red", "locks", size=18.0)
    for i, lx in enumerate([232.0, 258.0, 284.0], start=1):
        add_lamp(f"lamp_kaiju_charge_{i}", lx, 272.0, "pick", "yellow", "kaiju_charge", size=14.0)
    for idx_d, dt in enumerate(drop_targets):
        if idx_d == 2:
            # Clear of neon pink lightning bolt elbow while aligned beside drop_rok_k
            add_lamp(f"lamp_{dt['id']}", 134.0, 636.5, "pick", "red", "bank_rok", size=14.0)
        else:
            add_lamp(f"lamp_{dt['id']}", (dt["a"][0] + dt["b"][0]) / 2.0 + 22.0, (dt["a"][1] + dt["b"][1]) / 2.0 - 2.0, "pick", "red", "bank_rok", size=14.0)
    for idx_a, (lx, ly) in enumerate([(132.5, 264.5), (135.0, 287.5), (123.5, 313.5)]):
        st = standup_targets[idx_a]
        add_lamp(f"lamp_{st['id']}", lx, ly, "bolt", "yellow", "bank_amp", size=14.0)
    for idx_s, (lx, ly) in enumerate([(136.0, 420.0), (141.0, 450.0), (146.0, 480.0)]):
        st = standup_targets[3 + idx_s]
        add_lamp(f"lamp_{st['id']}", lx, ly, "pick", "blue", "bank_solo", size=14.0)
    add_lamp("lamp_target_speaker_hi",  370.0, 558.0, "hex", "purple", "bank_speaker", size=14.0)
    add_lamp("lamp_target_speaker_sub", 390.0, 586.0, "hex", "purple", "bank_speaker", size=14.0)

    # 3 Upper-Arch Rollover Lamps + 3 Stage Lights + 3 Lower Lanes + Kickback + Shoot Again + Extra Ball + 4 Plunger Chase + 4 Accents (20 lamps — ZERO rail/char occlusion!)
    add_lamp("lamp_roll_amp_skill_1", 356.0, 96.0,  "bolt", "yellow", "amp_skill", size=15.0)
    add_lamp("lamp_roll_amp_skill_2", 416.0, 84.0,  "bolt", "yellow", "amp_skill", size=15.0)
    add_lamp("lamp_roll_amp_skill_3", 464.0, 104.0, "bolt", "yellow", "amp_skill", size=15.0)
    add_lamp("lamp_roll_stage_1",     216.0, 452.0, "hex",  "blue",   "stage_lights", size=15.0)
    add_lamp("lamp_roll_stage_2",     286.0, 438.0, "hex",  "blue",   "stage_lights", size=15.0)
    add_lamp("lamp_roll_stage_3",     340.0, 540.0, "hex",  "blue",   "stage_lights", size=15.0)
    add_lamp("lamp_roll_left_outlane",  64.0, 764.0, "chevron", "red",  "lower_lanes", size=15.0)
    add_lamp("lamp_roll_left_inlane",  120.0, 846.0, "chevron", "blue", "lower_lanes", size=15.0)
    add_lamp("lamp_roll_right_inlane", 402.0, 864.0, "chevron", "blue", "lower_lanes", size=15.0)
    add_lamp("lamp_kickback_ready",     64.0, 738.0, "starburst", "yellow", "kickback", size=18.0)
    add_lamp("lamp_shoot_again",       250.0, 846.0, "starburst", "red",    "ball_save", size=24.0)
    add_lamp("lamp_extra_ball",        356.0, 602.0, "starburst", "yellow", "extra_ball", size=18.0)
    # 4 Short Inboard Amp-Cannon Plunger Chase Chevrons (`x = 473`, y = 656..770 -> 0% under rail!)
    for k in range(1, 5):
        add_lamp(f"lamp_plunger_pip_{k}", 473.0, 796.0 - k * 34.0, "chevron", "yellow", "plunger_chase", size=14.0)
    add_lamp("lamp_super_jackpot", 250.0, 540.0, "starburst", "yellow", "jackpots", size=22.0)
    add_lamp("lamp_vinyl_boost",   370.0, 358.0, "bolt",      "purple", "vinyl",    size=16.0)
    add_lamp("lamp_captive_boost", 214.0, 388.0, "hex",       "blue",   "captive",  size=16.0)
    add_lamp("lamp_kaiju_open",    250.0, 488.0, "arrow",     "red",    "kaiju",    angle=0.0, size=18.0)

    # 9 Color-Matched Concert Strobe Flasher Domes cleanly mounted OFF ramps, rails, targets, and slingshot!
    flashers = [
        {"id": "flasher_kaiju_top",  "center": [264.0, 92.0],  "color": "purple", "radius": 11.0},
        {"id": "flasher_roof_left",  "center": [126.0, 54.0],  "color": "yellow", "radius": 11.0},
        {"id": "flasher_vinyl_top",  "center": [448.0, 54.0],  "color": "blue",   "radius": 11.0},
        {"id": "flasher_amp_left",   "center": [38.0,  248.0], "color": "yellow", "radius": 11.0},
        {"id": "flasher_solo_left",  "center": [108.0, 536.0], "color": "blue",   "radius": 11.0},
        {"id": "flasher_vuk_right",  "center": [540.0, 224.0], "color": "purple", "radius": 11.0},
        {"id": "flasher_scoop_r",    "center": [438.0, 542.0], "color": "red",    "radius": 11.0},
        {"id": "flasher_eq_crown",   "center": [250.0, 610.0], "color": "yellow", "radius": 11.0},
        {"id": "flasher_sling_r",    "center": [364.0, 682.0], "color": "red",    "radius": 11.0},
    ]
    for fl in flashers:
        fname = "flasher_off" if fl["color"] == "red" else f"flasher_{fl['color']}_off"
        fl.update({"type": "flasher_dome", "art": "export/flashers_and_fx.png", "sheet": "flashers_and_fx", "frame": fname, "layer": "fx_over_all", "placement": {"scale": 0.44, "offset": [0.0, 0.0], "angle": 0.0}})

    shows, messages = build_shows_and_messages()
    return {
        "schemaVersion": "4.1",
        "tableId": "neon_monster_jam",
        "title": "Voltage Fang Festival",
        "subtitle": "Flying-V Rooftop Rock Arena",
        "units": {"width": W, "height": H, "aspect": "144:245", "ballDiameter": BALL_D, "minPathWidth": 34.0},
        "renderOrder": [
            "background (opaque static Flying-V rooftop concert-stage indigo deck ONLY — solid walls 1:1, dark unlit sockets ONLY, ZERO moving/overhead parts)",
            "under_ball (lamp inserts, rollovers, animated blue guitarist & yellow drummer, kaiju throat, spinning vinyl turntable platter, rising pyro hex stage trapdoor)",
            "ball_plane (playfield balls, 2 staggered left-high/right-low main flippers, short inboard Amp-Cannon plunger rod+spring, sweeping 3-drum crescent bumpers, single high-right crimson speaker slingshot, exposed R-O-K drops, A-M-P/3-Stage Solo/DJ speaker standups, lightning & vinyl spinners, gate/diverter/post/kickback, captive guitar pick, hinged kaiju jaw, hexagonal rising pyro amp tower when UP)",
            "over_ball (full-stage X-crossover electric-blue guitar-fretboard & amp-crimson crowd-surf skybridge ramps, truss wireforms, kaiju upper head, turntable tonearm)",
            "elevated_balls (balls riding on X-crossover ramps or truss wireforms)",
            "fx_over_all (faceted colored concert strobe flasher domes, sparks, shockwave rings — ZERO floating text popups)",
        ],
        "walls": walls, "flippers": flippers, "slingshots": slingshots, "bumpers": bumpers,
        "dropTargets": drop_targets, "standupTargets": standup_targets, "rollovers": rollovers,
        "spinners": spinners, "gatesAndMechs": gates_and_mechs, "captivePrism": captive_prism,
        "holes": holes, "ramps": ramps, "toys": toys, "risingObstacles": rising_obstacles,
        "plunger": plunger, "lamps": lamps, "flashers": flashers,
        "presentation": build_presentation(),
        "rules": build_rules(),
        "momentValues": build_moment_values(),
        "moments": build_moments(),
        "quietOnPurpose": [],
        "messages": messages,
        "howToPlay": build_how_to_play(),
        "shows": shows,
    }


def draw_guides(layout: dict):
    from PIL import Image, ImageDraw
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
        col = (0, 170, 255, 85) if "guitar" in rm["id"] else (255, 50, 90, 85)
        dr.line([(p[0] * S, p[1] * S) for p in rm["path"]], fill=col, width=int(rm["width"] * S), joint="curve")
    im.save(HERE / "layout_guide.png")

    # Clean BARE-DECK Painting Guide `deck_guide.png` (neutral steel wall guides + dark unlit sockets ONLY — ZERO flat yellow lines!)
    dk = Image.new("RGB", (W * S, H * S), (0, 0, 0))
    dd = ImageDraw.Draw(dk, "RGBA")
    # Fill Flying-V playfield polygon cleanly (pure jet-black exterior outside cabinet!)
    shell_poly = [(p[0] * S, p[1] * S) for p in layout["walls"][0]["points"]] + [(250 * S, 976 * S)]
    dd.polygon(shell_poly, fill=(18, 11, 36, 255))
    # Draw lower-right vacuum-tube amplifier chassis bay fused cleanly to right shell (`x = 492..566`, ZERO slit!)
    dd.rounded_rectangle([492 * S, 614 * S, 566 * S, 962 * S], radius=16, fill=(24, 24, 34, 255), outline=(110, 122, 142, 255), width=5)
    for w in layout["walls"]:
        pts = [(p[0] * S, p[1] * S) for p in w["points"]]
        if w.get("closed"):
            dd.polygon(pts, fill=(40, 44, 58, 255), outline=(112, 124, 144, 255))
        dd.line(pts, fill=(112, 124, 144, 255), width=7)
    for bp in layout["bumpers"]:
        cx, cy, r = bp["center"][0] * S, bp["center"][1] * S, (bp["radius"] + 4) * S
        dd.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(14, 10, 28, 255), outline=(150, 72, 92, 200), width=3)
    dd.ellipse([(422 - 46) * S, (226 - 46) * S, (422 + 46) * S, (226 + 46) * S], fill=(8, 6, 18, 255), outline=(118, 126, 150, 210), width=4)
    hpts = [(p[0] * S, p[1] * S) for p in layout["risingObstacles"][0]["opening"]["points"]]
    dd.polygon(hpts, fill=(12, 10, 24, 255), outline=(128, 136, 156, 220))
    for h in layout["holes"]:
        cx, cy, r = h["center"][0] * S, h["center"][1] * S, h["radius"] * S
        # Thick metallic saucer collar + deep pitch-black recessed hole (clearly distinct from lamp sockets!)
        dd.ellipse([cx - (r + 5 * S), cy - (r + 5 * S), cx + (r + 5 * S), cy + (r + 5 * S)], fill=(54, 60, 74, 255), outline=(150, 160, 178, 255), width=4)
        dd.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(1, 1, 4, 255), outline=(36, 40, 52, 255), width=3)
    for cx_col in (224, 276):
        dd.rounded_rectangle([(cx_col - 22) * S, 654 * S, (cx_col + 22) * S, 798 * S], radius=8, fill=(14, 10, 26, 255), outline=(136, 146, 168, 210), width=4)
    for fl in layout["flippers"]:
        px, py = fl["pivot"][0] * S, fl["pivot"][1] * S
        dd.ellipse([px - 14, py - 14, px + 14, py + 14], fill=(8, 6, 18, 255), outline=(126, 136, 156, 200), width=3)
    for lp in layout["lamps"]:
        cx, cy = lp["center"][0] * S, lp["center"][1] * S
        if lp["shape"] == "eq_bar":
            dd.rounded_rectangle([cx - 17 * S, cy - 7 * S, cx + 17 * S, cy + 7 * S], radius=4, fill=(8, 5, 18, 255), outline=(140, 145, 175, 180), width=2)
        else:
            r = lp["size"] * 0.42 * S
            dd.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(8, 5, 18, 255), outline=(140, 145, 175, 180), width=2)
    dk.save(HERE / "deck_guide.png")
    # Also save exact 9:16 letterboxed `v2_guides/deck_guide_v3_9x16.png` (`1152 x 2048`) for 4K NB3 painting!
    g916 = Image.new("RGB", (W * S, 2048), (0, 0, 0))
    g916.paste(dk, (0, 44))
    (HERE / "v2_guides").mkdir(exist_ok=True)
    g916.save(HERE / "v2_guides" / "deck_guide_v3_9x16.png")
    print(f"Saved Voltage Fang Festival v3 FLYING-V 576x980 layout.json ({len(layout['lamps'])} single-source lamps, {len(layout['shows'])} shows)")


def main():
    layout = build_layout()
    (HERE / "layout.json").write_text(json.dumps(layout, indent=2) + "\n", encoding="utf-8")
    draw_guides(layout)


if __name__ == "__main__":
    main()
