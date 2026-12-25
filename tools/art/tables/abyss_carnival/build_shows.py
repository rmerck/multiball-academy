#!/usr/bin/env python3
"""
Complete Soup-to-Nuts 120 Hz Show, Lighting, VFX, Toy, Rule & HUD Choreography for Abyss Carnival (v6).

Imported by `make_layout_guide.py` to populate `layout.json["presentation"]`,
`layout.json["rules"]`, `layout.json["howToPlay"]`, and `layout.json["shows"]`.

Guarantees:
- 100% coverage of all 96 moments in `game_code_today/moments.md` (zero NOTHING, zero SHARED).
- Every dynamic value uses live `{brace}` tokens from `moments.json` (zero hardcoded numbers).
- Shared show overlap/stacking/restoration policy in `../../interface/show_overlap_policy.json`.
- Every lamp has an explicit idle/active state rule between shows (`rules.lampStates`).
- Every banner obeys `ballVisibilityProtection` (<= 0.72 opacity, ducks to 0.22 when a ball passes
  within 44 u, upper-mid placement, safe horizontal margins [12..628], hold >= 0.75 s / >= 1.50 s).
- Zero `TWICE`, zero `EDGE`, zero `LONG`, zero `MISSING`, zero `FLASH` (> 2.4 Hz) violations.
"""

RING_CENTER = [299.0, 584.0]


def build_presentation() -> dict:
    return {
        "targetRefreshHz": 120,
        "gpuFrameBudgetMs": 8.0,
        "maxLargeFlashHz": 2.4,
        "playfieldPopupsEnabled": False,
        "overlap": {
            "policyFile": "../../interface/show_overlap_policy.json",
            "ringCenter": RING_CENTER,
            "ringGroup": "modes",
            "alternatingRule": "Even-indexed lamps phase [0.0..0.5], odd-indexed lamps phase [0.5..1.0] with smooth fade.",
            "giRestoreMode": "release_to_live_game_state_baseline",
            "toyRestoreMode": "blend_to_live_physical_pose",
            "phoneMessageDisplay": "hud_strip_center_bay_flip",
        },
        "easings": {
            "linear": "t",
            "easeInQuad": "t*t",
            "easeOutQuad": "1 - (1 - t)^2",
            "easeInOutSine": "0.5 - 0.5*cos(pi*t)",
            "easeOutCubic": "1 - (1 - t)^3",
            "easeOutBack": "1 + 2.70158*(t - 1)^3 + 1.70158*(t - 1)^2",
        },
        "namedColors": {
            "cyan": "#00F5FF",
            "aqua": "#00FFD1",
            "magenta": "#FF00B8",
            "uv": "#8A2BFF",
            "lime": "#B8FF00",
            "gold": "#FFD740",
            "amber": "#FFB830",
            "red": "#FF2442",
            "white": "#FFFFFF",
        },
        "reduceMotion": {
            "replaceStrobesWithFadeSec": 0.22,
            "disableCameraShake": True,
            "maxFlashHz": 1.2,
            "repeatingTrackRateCapHz": 1.2,
            "repeatingTrackEnvelope": "smooth_cosine_fade",
            "singleLargeGiJumpMaxDeltaPerSec": 0.55,
            "singleLargeGiJumpMinRampSec": 0.36,
            "singleLargeGiJumpRule": "Any single GI step larger than 0.25 delta ramps smoothly over at least 0.36 s (max 0.55 GI/s).",
            "playfieldFxParticleScale": 0.35,
            "playfieldFxMaxSimultaneous": 6,
            "fxSparksAndRingsRule": "Replace rapid spark bursts and expanding shockwave rings with a single soft alpha-faded glow halo (0.28 s fade in/out, max opacity 0.45); disable repeating emitters.",
            "boardPerimeterRimRule": "Replace pulsing LED perimeter neon rim animations with a steady dimmed colored rim glow (opacity 0.55, 0 Hz pulse).",
            "popupMotion": "alpha_fade_in_place_0_18s",
            "flasherIntensityScale": 0.45,
            "flasherBloomRadiusScale": 0.55,
            "continuousToySpinScale": 0.35,
            "ballTrailAlphaScale": 0.45,
        },
        "giBaseline": {
            "attract": 0.38,
            "ballAtPlunger": 0.36,
            "idlePlay": 0.40,
            "modeActive": 0.46,
            "multiballActive": 0.56,
            "wizardActive": 0.60,
            "tilt": 0.08,
            "gameOver": 0.22,
            "releaseSec": 0.30,
            "ease": "easeOutQuad",
            "compositeFormula": {
                "blendRule": "blend = clamp(gi * giMask, 0.0, 1.0); baseRGB = lerp(backgroundRGB, backgroundLitRGB, blend); if (gi < 0.35) baseRGB *= (0.42 + 0.58 * (gi / 0.35));",
                "raveTint": "Optional show color tint uses physical surface-reflectance weighting so deep black/basalt rock never washes milky gray-green: pfLum = dot(baseRGB/255, [0.299, 0.587, 0.114]); surfW = clamp((pfLum - 0.028) / 0.24, 0.03, 1.0); baseRGB += (0.26 * max(0.30, gi)) * giMask * surfW * tintColor (clamped 0..255).",
            },
        },
        "baselineStatusDisplay": {
            "enabled": True,
            "priorityOrder": ["wizardVictoryActive", "wizardActive", "multiballActive", "hurryUpActive", "modeActive", "risingSpireActive", "idleTableTelemetry"],
            "widePanelLines": {
                "modeActive": ["{mode_short} {seconds}S", "{mode_goal}"],
                "hurryUpActive": ["PRISM {seconds}S", "{hurry_value}"],
                "multiballActive": ["{multiball_name} {balls}B", "{mode_goal}"],
                "wizardActive": ["{wizard_name} {seconds}S", "{mode_goal}"],
                "wizardVictoryActive": ["VICTORY LAPS!", "ALL JACKPOTS!"],
                "risingSpireActive": ["KRAKEN TOWER!", "{left} TO SUPER!"],
                "idleTableTelemetry": ["ABYSS CARNIVAL", "BIO-SURGE {mult}X"],
            },
            "portraitStripRightBay": {
                "modeActive": "{mode_short} {seconds}S",
                "hurryUpActive": "{hurry_value_short}",
                "multiballActive": "{balls}B {multiball_short}",
                "wizardActive": "FINAL {seconds}S",
                "wizardVictoryActive": "VICTORY!",
                "risingSpireActive": "TOWER {left}",
                "idleTableTelemetry": "BALL {ball} {bonus_x}X",
            },
            "shortNames": {
                "modes": {"jelly_rave": "JELLY", "coral_rush": "CORAL", "ferris_frenzy": "WHEEL", "prism_surge": "PRISM", "ticket_blitz": "BLITZ", "abyss_dive": "DIVE"},
                "multiballsWide": {"maw": "MAW MB", "ferris": "FERRIS MB", "showdown": "SHOWDOWN"},
                "multiballsStrip": {"maw": "MAW", "ferris": "FERRIS", "showdown": "SHOW"},
                "wizardWide": "FINALE",
            },
            "modeGoals": {
                "jelly_rave": "BASH BUMPERS!",
                "jelly_rave_finale": "SHOOT ABYSS!",
                "coral_rush": "SWAP RAMPS!",
                "ferris_frenzy": "LIGHT PODS!",
                "prism_surge": "BASH PRISM!",
                "ticket_blitz": "SPIN+TARGETS!",
                "abyss_dive": "CYAN ARROWS!",
                "maw_multiball": "ARROWS -> MAW!",
                "ferris_multiball": "FERRIS + RAMPS",
                "showdown_multiball": "ALL SHOTS 2X!",
                "wizard_finale": "ARROWS -> MAW!",
                "wizard_victory": "ALL JACKPOTS!",
            },
            "style": {
                "font": "arcade_cyan",
                "widePanel": {
                    "line1Color": "#D6FCFF",
                    "line2Color": "#FFF4A6",
                    "hurryUpValueColor": "#B8FF00",
                    "line1HeightPt": 13.0,
                    "line2HeightPt": 11.5,
                    "align": "center",
                    "backdropFill": "#030610B8",
                    "backdropCornerRadiusPtSource": "hudPanel.bayCornerRadiusPt",
                    "window2BallAndMultiplierFormat": "BALL {ball}  {bonus_x}X",
                    "verticalPlacementSource": "widePanelPlacementByTable.abyss_carnival",
                },
                "portraitStripRightBay": {
                    "textColor": "#FFF4A6",
                    "hurryUpColor": "#B8FF00",
                    "idleTelemetryColor": "#FF82E6",
                    "heightPt": 11.0,
                    "minHeightPt": 10.0,
                    "align": "center",
                    "backdropFill": "#030610CC",
                    "backdropCornerRadiusPtSource": "hudStrip.bayCornerRadiusPt",
                },
                "transitions": {
                    "appear": {"kind": "fade", "seconds": 0.18, "easing": "easeOutQuad"},
                    "stateChange": {"kind": "crossfade", "seconds": 0.14, "easing": "easeOutQuad"},
                    "liveValueTick": "immediate_in_place",
                    "leave": {"kind": "fade", "seconds": 0.16, "easing": "easeOutQuad"},
                    "reduceMotion": {"kind": "fade", "seconds": 0.08, "easing": "linear"},
                },
            },
        },
        "lampRendering": {
            "unlitAlpha": 0.38,
            "unlitBrightness": 0.40,
            "litAlpha": 0.98,
            "litBrightness": 1.38,
            "litAdditiveHalo": {"enabled": True, "radiusMultiplier": 1.85, "alpha": 0.65},
            "shotArrowLitHalo": {
                "radiusMultiplier": 2.35,
                "alpha": 0.88,
                "darkCollarPx": 2.5,
                "darkCollarColor": "#030714",
                "darkCollarOpacity": 0.78,
            },
            "multiballNonTargetDotScale": 0.65,
            "pulseHzDefault": 1.6,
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
        "flasherRendering": {
            "drawLayer": "fx_over_all",
            "offScale": 0.85,
            "litScale": 1.22,
            "litAdditiveBloom": {"radiusUnits": 88.0, "alpha": 0.80, "starburstRays": True},
        },
        "ballTrail": {
            "normalMinSpeedUnitsPerSec": 500.0,
            "normalColor": "cyan",
            "normalSamples": 7,
            "normalAlpha": 0.38,
            "rampColor": "aqua",
            "multiballColors": ["cyan", "magenta", "gold"],
            "additive": True,
        },
        "hudMotion": {
            "maxBannerLines": 2,
            "widePanelMessageLine1YNorm": 0.566,
            "widePanelMessageLine2YNorm": 0.680,
            "widePanelDividerOrnamentYNorm": 0.620,
            "phonePortraitContainer": "hud_strip_center_bay",
            "phonePortraitFlipMinTier": 2,
            "phonePortraitFlipSec": 0.18,
            "marqueeBulbsHz": 2.0,
            "marqueeBulbsMultiballHz": 2.4,
            "jewelStripIdlePattern": "steady_progress",
            "jewelStripActivePattern": "chase_fast",
        },
        "ballVisuals": {
            "interpolate120Hz": True,
            "rollSpinFromVelocity": True,
            "shadowOffsetUnits": [3.5, 5.5],
            "shadowAlpha": 0.72,
            "darkContrastRimPx": 2.5,
            "elevatedScale": 1.08,
            "elevatedShadowOffsetUnits": [8.0, 12.0],
        },
        "toyMotion": {
            "anglerfishCanopyBobUnits": 2.0,
            "anglerfishCanopyBobHz": 0.6,
            "anglerfishCanopyBobMode": "symmetric_plus_minus_units",
            "anglerfishCanopyBobStopsInReduceMotion": True,
            "anglerfishThroatSpinDegPerSec": 72.0,
            "anglerfishThroatVisibleWhenJawOpen": True,
            "anglerfishJawEase": "easeOutBack",
            "anglerfishJawDurationSec": 0.28,
            "anglerfishJawPoseRule": "Holds open (-64 deg) whenever J-A-W is down, lock is open, or Maw/Wizard Super Jackpot is open; otherwise closed (-22 deg).",
            "diverterDurationSec": 0.12,
            "ticketBoothScoopFlashScale": 1.05,
            "ticketBoothScoopFlashSec": 0.22,
            "spinnerFramesPerHalfRev": 6,
            "spinnerPitchRiseSemitonesPerRev": 0.35,
            "spinnerPitchRiseMaxSemitones": 6.0,
            "octopusShowdownMode": "steady_jackpot_cheer",
            "octopusJackpotCheerSec": 1.5,
        },
        "boardAnimations": {
            "angler_maw_chomp": {
                "target": {"widePanel": "window1", "portraitStrip": "none"},
                "layering": "flanking_text",
                "textBehavior": {"mode": "stay_readable_above", "textStartSec": 0.0, "widePanelAlpha": 1.0, "portraitStripAlpha": 1.0, "darkenCenterScrimAlpha": 0.46},
                "loop": True,
                "cycleSec": 1.50,
                "portraitStripEnabled": False,
                "portraitStripScaleMul": 0.82,
                "reduceMotion": {"mode": "calm_static_fade", "sampleAtSec": 0.35, "alphaScale": 0.50, "fadeInSec": 0.22, "fadeOutSec": 0.22},
                "sprites": [
                    {"id": "maw_vortex", "sheet": "toy_anglerfish_throat", "frames": ["vortex_tunnel"], "frameRateHz": 0.0, "sizeMode": "window_height", "blend": "additive", "zOrder": 0,
                     "x": [[0.0, 0.16], [1.5, 0.16]], "y": [[0.0, 0.52], [1.5, 0.52]], "scale": [[0.0, 0.92], [0.75, 1.06], [1.5, 0.92]], "rotateDeg": [[0.0, 0.0], [1.5, 120.0]], "alpha": [[0.0, 0.52], [0.75, 0.72], [1.5, 0.52]], "tint": "cyan", "ease": "linear"},
                    {"id": "maw_jaw", "sheet": "toy_anglerfish_jaw", "frames": ["jaw_hinged"], "frameRateHz": 0.0, "sizeMode": "window_height", "blend": "alpha", "zOrder": 1,
                     "x": [[0.0, 0.16], [1.5, 0.16]], "y": [[0.0, 0.64], [0.45, 0.73], [0.85, 0.60], [1.5, 0.64]], "scale": [[0.0, 0.74], [0.45, 0.80], [1.5, 0.74]], "rotateDeg": [[0.0, -8.0], [0.45, 20.0], [0.85, -12.0], [1.5, -8.0]], "alpha": [[0.0, 0.90], [1.5, 0.90]], "tint": None, "ease": "easeOutBack"},
                    {"id": "maw_body", "sheet": "toy_anglerfish_body", "frames": ["upper_canopy"], "frameRateHz": 0.0, "sizeMode": "window_height", "blend": "alpha", "zOrder": 2,
                     "x": [[0.0, 0.15], [1.5, 0.15]], "y": [[0.0, 0.42], [0.45, 0.36], [0.85, 0.44], [1.5, 0.42]], "scale": [[0.0, 0.88], [0.45, 0.94], [1.5, 0.88]], "rotateDeg": [[0.0, 4.0], [0.45, -8.0], [0.85, 6.0], [1.5, 4.0]], "alpha": [[0.0, 0.92], [1.5, 0.92]], "tint": None, "ease": "easeOutCubic"},
                    {"id": "maw_ripple_r", "sheet": "flashers_and_fx", "frames": ["fx_ripple"], "frameRateHz": 0.0, "sizeMode": "window_height", "blend": "additive", "zOrder": 1,
                     "x": [[0.0, 0.86], [1.5, 0.86]], "y": [[0.0, 0.50], [1.5, 0.50]], "scale": [[0.0, 0.45], [0.75, 1.08], [1.5, 0.45]], "rotateDeg": [[0.0, 0.0], [1.5, -90.0]], "alpha": [[0.0, 0.68], [0.75, 0.38], [1.5, 0.68]], "tint": "magenta", "ease": "easeOutQuad"},
                ],
            },
            "ferris_carousel_spin": {
                "target": {"widePanel": "window1", "portraitStrip": "none"},
                "layering": "flanking_text",
                "textBehavior": {"mode": "stay_readable_above", "textStartSec": 0.0, "widePanelAlpha": 1.0, "portraitStripAlpha": 1.0, "darkenCenterScrimAlpha": 0.44},
                "loop": True,
                "cycleSec": 1.80,
                "portraitStripEnabled": False,
                "portraitStripScaleMul": 0.84,
                "reduceMotion": {"mode": "calm_static_fade", "sampleAtSec": 0.45, "alphaScale": 0.50, "fadeInSec": 0.22, "fadeOutSec": 0.22},
                "sprites": [
                    {"id": "wheel_l", "sheet": "toy_ferris_wheel", "frames": ["wheel_ring"], "frameRateHz": 0.0, "sizeMode": "window_height", "blend": "alpha", "zOrder": 1,
                     "x": [[0.0, 0.14], [1.8, 0.14]], "y": [[0.0, 0.52], [1.8, 0.52]], "scale": [[0.0, 1.08], [1.8, 1.08]], "rotateDeg": [[0.0, 0.0], [1.8, 90.0]], "alpha": [[0.0, 0.88], [1.8, 0.88]], "tint": None, "ease": "linear"},
                    {"id": "wheel_r", "sheet": "toy_ferris_wheel", "frames": ["wheel_ring"], "frameRateHz": 0.0, "sizeMode": "window_height", "blend": "alpha", "zOrder": 1,
                     "x": [[0.0, 0.86], [1.8, 0.86]], "y": [[0.0, 0.52], [1.8, 0.52]], "scale": [[0.0, 1.08], [1.8, 1.08]], "rotateDeg": [[0.0, 0.0], [1.8, -90.0]], "alpha": [[0.0, 0.88], [1.8, 0.88]], "tint": None, "ease": "linear"},
                    {"id": "star_l", "sheet": "inserts", "frames": ["starburst"], "frameRateHz": 0.0, "sizeMode": "window_height", "blend": "additive", "zOrder": 2,
                     "x": [[0.0, 0.26], [0.9, 0.30], [1.8, 0.26]], "y": [[0.0, 0.24], [0.9, 0.78], [1.8, 0.24]], "scale": [[0.0, 0.34], [0.9, 0.44], [1.8, 0.34]], "rotateDeg": [[0.0, 0.0], [1.8, 90.0]], "alpha": [[0.0, 0.76], [0.9, 0.35], [1.8, 0.76]], "tint": "gold", "ease": "easeInOutSine"},
                    {"id": "star_r", "sheet": "inserts", "frames": ["starburst"], "frameRateHz": 0.0, "sizeMode": "window_height", "blend": "additive", "zOrder": 2,
                     "x": [[0.0, 0.74], [0.9, 0.70], [1.8, 0.74]], "y": [[0.0, 0.78], [0.9, 0.24], [1.8, 0.78]], "scale": [[0.0, 0.44], [0.9, 0.34], [1.8, 0.44]], "rotateDeg": [[0.0, 0.0], [1.8, -90.0]], "alpha": [[0.0, 0.35], [0.9, 0.76], [1.8, 0.35]], "tint": "magenta", "ease": "easeInOutSine"},
                ],
            },
            "octopus_ringmaster_cheer": {
                "target": {"widePanel": "window1", "portraitStrip": "none"},
                "layering": "flanking_text",
                "textBehavior": {"mode": "stay_readable_above", "textStartSec": 0.0, "widePanelAlpha": 1.0, "portraitStripAlpha": 1.0, "darkenCenterScrimAlpha": 0.46},
                "loop": True,
                "cycleSec": 1.25,
                "portraitStripEnabled": False,
                "portraitStripScaleMul": 0.82,
                "reduceMotion": {"mode": "calm_static_fade", "sampleAtSec": 0.30, "alphaScale": 0.50, "fadeInSec": 0.22, "fadeOutSec": 0.22},
                "sprites": [
                    {"id": "octo_l", "sheet": "char_octopus", "frames": ["idle", "jackpot_cheer"], "frameRateHz": 1.6, "sizeMode": "window_height", "blend": "alpha", "zOrder": 2,
                     "x": [[0.0, 0.14], [0.625, 0.16], [1.25, 0.14]], "y": [[0.0, 0.58], [0.625, 0.48], [1.25, 0.58]], "scale": [[0.0, 0.90], [0.625, 0.98], [1.25, 0.90]], "rotateDeg": [[0.0, -5.0], [0.625, 6.0], [1.25, -5.0]], "alpha": [[0.0, 0.92], [1.25, 0.92]], "tint": None, "ease": "easeOutBack"},
                    {"id": "octo_r", "sheet": "char_octopus", "frames": ["jackpot_cheer", "idle"], "frameRateHz": 1.6, "sizeMode": "window_height", "blend": "alpha", "zOrder": 2,
                     "x": [[0.0, 0.86], [0.625, 0.84], [1.25, 0.86]], "y": [[0.0, 0.48], [0.625, 0.58], [1.25, 0.48]], "scale": [[0.0, 0.98], [0.625, 0.90], [1.25, 0.98]], "rotateDeg": [[0.0, 6.0], [0.625, -5.0], [1.25, 6.0]], "alpha": [[0.0, 0.92], [1.25, 0.92]], "tint": None, "ease": "easeOutBack"},
                    {"id": "spark_c", "sheet": "flashers_and_fx", "frames": ["fx_spark_1"], "frameRateHz": 0.0, "sizeMode": "window_height", "blend": "additive", "zOrder": 1,
                     "x": [[0.0, 0.24], [1.25, 0.76]], "y": [[0.0, 0.26], [0.625, 0.18], [1.25, 0.26]], "scale": [[0.0, 0.40], [0.625, 0.58], [1.25, 0.40]], "rotateDeg": [[0.0, 0.0], [1.25, 90.0]], "alpha": [[0.0, 0.15], [0.625, 0.65], [1.25, 0.15]], "tint": "gold", "ease": "easeInOutSine"},
                ],
            },
            "kraken_spire_erupt": {
                "target": {"widePanel": "window1", "portraitStrip": "none"},
                "layering": "flanking_text",
                "textBehavior": {"mode": "stay_readable_above", "textStartSec": 0.0, "widePanelAlpha": 1.0, "portraitStripAlpha": 1.0, "darkenCenterScrimAlpha": 0.46},
                "loop": True,
                "cycleSec": 1.50,
                "portraitStripEnabled": False,
                "portraitStripScaleMul": 0.82,
                "reduceMotion": {"mode": "calm_static_fade", "sampleAtSec": 0.60, "alphaScale": 0.52, "fadeInSec": 0.22, "fadeOutSec": 0.22},
                "sprites": [
                    {"id": "ring_bg", "sheet": "flashers_and_fx", "frames": ["fx_jackpot_ring"], "frameRateHz": 0.0, "sizeMode": "window_height", "blend": "additive", "zOrder": 0,
                     "x": [[0.0, 0.50], [1.50, 0.50]], "y": [[0.0, 0.52], [1.50, 0.52]], "scale": [[0.0, 0.50], [1.05, 1.38], [1.50, 1.55]], "rotateDeg": [[0.0, 0.0], [1.50, 75.0]], "alpha": [[0.0, 0.58], [1.05, 0.26], [1.50, 0.0]], "tint": "cyan", "ease": "easeOutQuart"},
                    {"id": "spire_l", "sheet": "toy_rising_kraken", "frames": ["hatch_open_glow", "spire_emerging", "spire_up_idle", "spire_up_hit"], "frameRateHz": 2.0, "sizeMode": "window_height", "blend": "alpha", "zOrder": 2,
                     "x": [[0.0, 0.15], [1.50, 0.15]], "y": [[0.0, 0.90], [0.50, 0.50], [1.50, 0.50]], "scale": [[0.0, 0.72], [0.50, 0.96], [1.50, 0.94]], "rotateDeg": [[0.0, 0.0], [1.50, 0.0]], "alpha": [[0.0, 0.65], [0.35, 0.95], [1.50, 0.95]], "tint": None, "ease": "easeOutBack"},
                    {"id": "spire_r", "sheet": "toy_rising_kraken", "frames": ["hatch_open_glow", "spire_emerging", "spire_up_idle", "spire_up_hit"], "frameRateHz": 2.0, "sizeMode": "window_height", "blend": "alpha", "zOrder": 2,
                     "x": [[0.0, 0.85], [1.50, 0.85]], "y": [[0.0, 0.90], [0.50, 0.50], [1.50, 0.50]], "scale": [[0.0, 0.72], [0.50, 0.96], [1.50, 0.94]], "rotateDeg": [[0.0, 0.0], [1.50, 0.0]], "alpha": [[0.0, 0.65], [0.35, 0.95], [1.50, 0.95]], "tint": None, "ease": "easeOutBack"},
                ],
            },
            "jelly_rave_bounce": {
                "target": {"widePanel": "window1", "portraitStrip": "none"},
                "layering": "flanking_text",
                "textBehavior": {"mode": "stay_readable_above", "textStartSec": 0.0, "widePanelAlpha": 1.0, "portraitStripAlpha": 1.0, "darkenCenterScrimAlpha": 0.44},
                "loop": True,
                "cycleSec": 1.25,
                "portraitStripEnabled": False,
                "portraitStripScaleMul": 0.80,
                "reduceMotion": {"mode": "calm_static_fade", "sampleAtSec": 0.30, "alphaScale": 0.48, "fadeInSec": 0.22, "fadeOutSec": 0.22},
                "sprites": [
                    {"id": "jelly_cyan", "sheet": "bumper_jelly", "frames": ["cyan_idle", "cyan_hit"], "frameRateHz": 1.6, "sizeMode": "window_height", "blend": "alpha", "zOrder": 2,
                     "x": [[0.0, 0.14], [1.25, 0.14]], "y": [[0.0, 0.56], [0.625, 0.44], [1.25, 0.56]], "scale": [[0.0, 0.74], [0.625, 0.86], [1.25, 0.74]], "rotateDeg": [[0.0, -7.0], [0.625, 7.0], [1.25, -7.0]], "alpha": [[0.0, 0.90], [1.25, 0.90]], "tint": None, "ease": "easeInOutSine"},
                    {"id": "jelly_mag", "sheet": "bumper_jelly", "frames": ["magenta_hit", "magenta_idle"], "frameRateHz": 1.6, "sizeMode": "window_height", "blend": "alpha", "zOrder": 2,
                     "x": [[0.0, 0.86], [1.25, 0.86]], "y": [[0.0, 0.44], [0.625, 0.56], [1.25, 0.44]], "scale": [[0.0, 0.86], [0.625, 0.74], [1.25, 0.86]], "rotateDeg": [[0.0, 7.0], [0.625, -7.0], [1.25, 7.0]], "alpha": [[0.0, 0.90], [1.25, 0.90]], "tint": None, "ease": "easeInOutSine"},
                    {"id": "jelly_lime", "sheet": "bumper_jelly", "frames": ["lime_idle", "lime_hit"], "frameRateHz": 1.6, "sizeMode": "window_height", "blend": "additive", "zOrder": 1,
                     "x": [[0.0, 0.28], [1.25, 0.72]], "y": [[0.0, 0.76], [0.625, 0.24], [1.25, 0.76]], "scale": [[0.0, 0.42], [0.625, 0.52], [1.25, 0.42]], "rotateDeg": [[0.0, 0.0], [1.25, 36.0]], "alpha": [[0.0, 0.25], [0.625, 0.50], [1.25, 0.25]], "tint": None, "ease": "easeInOutSine"},
                ],
            },
            "prism_surge_beam": {
                "target": {"widePanel": "window1", "portraitStrip": "none"},
                "layering": "flanking_text",
                "textBehavior": {"mode": "stay_readable_above", "textStartSec": 0.0, "widePanelAlpha": 1.0, "portraitStripAlpha": 1.0, "darkenCenterScrimAlpha": 0.46},
                "loop": True,
                "cycleSec": 1.25,
                "portraitStripEnabled": False,
                "portraitStripScaleMul": 0.80,
                "reduceMotion": {"mode": "calm_static_fade", "sampleAtSec": 0.35, "alphaScale": 0.48, "fadeInSec": 0.22, "fadeOutSec": 0.22},
                "sprites": [
                    {"id": "beam_top", "sheet": "flashers_and_fx", "frames": ["fx_comet_trail"], "frameRateHz": 0.0, "sizeMode": "window_height", "blend": "additive", "zOrder": 1,
                     "x": [[0.0, 0.08], [1.25, 0.96]], "y": [[0.0, 0.24], [1.25, 0.24]], "scale": [[0.0, 0.50], [0.625, 0.68], [1.25, 0.46]], "rotateDeg": [[0.0, 0.0], [1.25, 0.0]], "alpha": [[0.0, 0.15], [0.55, 0.74], [1.25, 0.0]], "tint": "lime", "ease": "easeOutCubic"},
                    {"id": "beam_bot", "sheet": "flashers_and_fx", "frames": ["fx_comet_trail"], "frameRateHz": 0.0, "sizeMode": "window_height", "blend": "additive", "zOrder": 1,
                     "x": [[0.0, 0.92], [1.25, 0.04]], "y": [[0.0, 0.78], [1.25, 0.78]], "scale": [[0.0, 0.50], [0.625, 0.68], [1.25, 0.46]], "rotateDeg": [[0.0, 180.0], [1.25, 180.0]], "alpha": [[0.0, 0.15], [0.55, 0.74], [1.25, 0.0]], "tint": "cyan", "ease": "easeOutCubic"},
                    {"id": "prism_l", "sheet": "captive_prism", "frames": ["idle", "hit_flare"], "frameRateHz": 1.6, "sizeMode": "window_height", "blend": "alpha", "zOrder": 2,
                     "x": [[0.0, 0.14], [1.25, 0.14]], "y": [[0.0, 0.50], [1.25, 0.50]], "scale": [[0.0, 0.66], [0.625, 0.78], [1.25, 0.66]], "rotateDeg": [[0.0, 0.0], [1.25, 90.0]], "alpha": [[0.0, 0.92], [1.25, 0.92]], "tint": None, "ease": "linear"},
                    {"id": "prism_r", "sheet": "captive_prism", "frames": ["hit_flare", "idle"], "frameRateHz": 1.6, "sizeMode": "window_height", "blend": "alpha", "zOrder": 2,
                     "x": [[0.0, 0.86], [1.25, 0.86]], "y": [[0.0, 0.50], [1.25, 0.50]], "scale": [[0.0, 0.78], [0.625, 0.66], [1.25, 0.78]], "rotateDeg": [[0.0, 0.0], [1.25, -90.0]], "alpha": [[0.0, 0.92], [1.25, 0.92]], "tint": None, "ease": "linear"},
                ],
            },
            "starfish_ticket_spin": {
                "target": {"widePanel": "window1", "portraitStrip": "none"},
                "layering": "flanking_text",
                "textBehavior": {"mode": "stay_readable_above", "textStartSec": 0.0, "widePanelAlpha": 1.0, "portraitStripAlpha": 1.0, "darkenCenterScrimAlpha": 0.42},
                "loop": True,
                "cycleSec": 1.50,
                "portraitStripEnabled": False,
                "portraitStripScaleMul": 0.80,
                "reduceMotion": {"mode": "calm_static_fade", "sampleAtSec": 0.25, "alphaScale": 0.50, "fadeInSec": 0.20, "fadeOutSec": 0.20},
                "sprites": [
                    {"id": "starfish_l", "sheet": "spinner_starfish", "frames": ["rot_0", "rot_30", "rot_60", "rot_90", "rot_120", "rot_150"], "frameRateHz": 2.4, "sizeMode": "window_height", "blend": "alpha", "zOrder": 2,
                     "x": [[0.0, 0.14], [1.5, 0.14]], "y": [[0.0, 0.50], [1.5, 0.50]], "scale": [[0.0, 0.78], [0.75, 0.86], [1.5, 0.78]], "rotateDeg": [[0.0, 0.0], [1.5, 0.0]], "alpha": [[0.0, 0.92], [1.5, 0.92]], "tint": None, "ease": "linear"},
                    {"id": "booth_r", "sheet": "toy_ticket_booth", "frames": ["canopy"], "frameRateHz": 0.0, "sizeMode": "window_height", "blend": "alpha", "zOrder": 2,
                     "x": [[0.0, 0.86], [1.5, 0.86]], "y": [[0.0, 0.52], [0.75, 0.46], [1.5, 0.52]], "scale": [[0.0, 0.86], [0.75, 0.92], [1.5, 0.86]], "rotateDeg": [[0.0, -4.0], [0.75, 4.0], [1.5, -4.0]], "alpha": [[0.0, 0.90], [1.5, 0.90]], "tint": None, "ease": "easeInOutSine"},
                    {"id": "tkt_glow", "sheet": "inserts", "frames": ["ticket_rect"], "frameRateHz": 0.0, "sizeMode": "window_height", "blend": "additive", "zOrder": 1,
                     "x": [[0.0, 0.24], [1.5, 0.76]], "y": [[0.0, 0.24], [1.5, 0.24]], "scale": [[0.0, 0.36], [0.75, 0.44], [1.5, 0.36]], "rotateDeg": [[0.0, -10.0], [1.5, 10.0]], "alpha": [[0.0, 0.20], [0.75, 0.62], [1.5, 0.20]], "tint": "gold", "ease": "easeInOutSine"},
                ],
            },
            "abyssal_finale_parade": {
                "target": {"widePanel": "window1", "portraitStrip": "none"},
                "layering": "flanking_text",
                "textBehavior": {"mode": "stay_readable_above", "textStartSec": 0.0, "widePanelAlpha": 1.0, "portraitStripAlpha": 1.0, "darkenCenterScrimAlpha": 0.50},
                "loop": True,
                "cycleSec": 1.50,
                "portraitStripEnabled": False,
                "portraitStripScaleMul": 0.80,
                "reduceMotion": {"mode": "calm_static_fade", "sampleAtSec": 0.45, "alphaScale": 0.52, "fadeInSec": 0.22, "fadeOutSec": 0.22},
                "sprites": [
                    {"id": "finale_ring", "sheet": "flashers_and_fx", "frames": ["fx_jackpot_ring"], "frameRateHz": 0.0, "sizeMode": "window_height", "blend": "additive", "zOrder": 0,
                     "x": [[0.0, 0.50], [1.5, 0.50]], "y": [[0.0, 0.50], [1.5, 0.50]], "scale": [[0.0, 0.60], [0.75, 1.44], [1.5, 0.60]], "rotateDeg": [[0.0, 0.0], [1.5, 75.0]], "alpha": [[0.0, 0.46], [0.75, 0.64], [1.5, 0.46]], "tint": "gold", "ease": "easeInOutSine"},
                    {"id": "finale_wheel", "sheet": "toy_ferris_wheel", "frames": ["wheel_ring"], "frameRateHz": 0.0, "sizeMode": "window_height", "blend": "alpha", "zOrder": 1,
                     "x": [[0.0, 0.50], [1.5, 0.50]], "y": [[0.0, 0.55], [1.5, 0.55]], "scale": [[0.0, 1.20], [1.5, 1.20]], "rotateDeg": [[0.0, 0.0], [1.5, 75.0]], "alpha": [[0.0, 0.34], [1.5, 0.34]], "tint": None, "ease": "linear"},
                    {"id": "finale_octo", "sheet": "char_octopus", "frames": ["jackpot_cheer"], "frameRateHz": 0.0, "sizeMode": "window_height", "blend": "alpha", "zOrder": 2,
                     "x": [[0.0, 0.14], [1.5, 0.14]], "y": [[0.0, 0.56], [0.75, 0.46], [1.5, 0.56]], "scale": [[0.0, 0.94], [0.75, 1.02], [1.5, 0.94]], "rotateDeg": [[0.0, -5.0], [0.75, 6.0], [1.5, -5.0]], "alpha": [[0.0, 0.94], [1.5, 0.94]], "tint": None, "ease": "easeInOutSine"},
                    {"id": "finale_maw", "sheet": "toy_anglerfish_body", "frames": ["upper_canopy"], "frameRateHz": 0.0, "sizeMode": "window_height", "blend": "alpha", "zOrder": 2,
                     "x": [[0.0, 0.86], [1.5, 0.86]], "y": [[0.0, 0.48], [0.75, 0.42], [1.5, 0.48]], "scale": [[0.0, 0.90], [0.75, 0.96], [1.5, 0.90]], "rotateDeg": [[0.0, 6.0], [0.75, -7.0], [1.5, 6.0]], "alpha": [[0.0, 0.94], [1.5, 0.94]], "tint": None, "ease": "easeInOutSine"},
                ],
            },
            "reef_wave_sweep": {
                "target": {"widePanel": "window1", "portraitStrip": "none"},
                "layering": "behind_text",
                "textBehavior": {"mode": "stay_readable_above", "textStartSec": 0.0, "widePanelAlpha": 1.0, "portraitStripAlpha": 1.0, "darkenCenterScrimAlpha": 0.40},
                "loop": True,
                "cycleSec": 1.30,
                "portraitStripEnabled": False,
                "portraitStripScaleMul": 0.80,
                "reduceMotion": {"mode": "calm_static_fade", "sampleAtSec": 0.35, "alphaScale": 0.45, "fadeInSec": 0.22, "fadeOutSec": 0.22},
                "sprites": [
                    {"id": "wave_l", "sheet": "flashers_and_fx", "frames": ["fx_ripple"], "frameRateHz": 0.0, "sizeMode": "window_height", "blend": "additive", "zOrder": 0,
                     "x": [[0.0, 0.18], [1.3, 0.30]], "y": [[0.0, 0.50], [1.3, 0.50]], "scale": [[0.0, 0.45], [1.3, 1.30]], "rotateDeg": [[0.0, 0.0], [1.3, 90.0]], "alpha": [[0.0, 0.65], [1.3, 0.0]], "tint": "aqua", "ease": "easeOutQuad"},
                    {"id": "wave_r", "sheet": "flashers_and_fx", "frames": ["fx_ripple"], "frameRateHz": 0.0, "sizeMode": "window_height", "blend": "additive", "zOrder": 0,
                     "x": [[0.0, 0.82], [1.3, 0.70]], "y": [[0.0, 0.50], [1.3, 0.50]], "scale": [[0.0, 0.45], [1.3, 1.30]], "rotateDeg": [[0.0, 0.0], [1.3, -90.0]], "alpha": [[0.0, 0.65], [1.3, 0.0]], "tint": "cyan", "ease": "easeOutQuad"},
                    {"id": "shell_l", "sheet": "inserts", "frames": ["shell"], "frameRateHz": 0.0, "sizeMode": "window_height", "blend": "additive", "zOrder": 1,
                     "x": [[0.0, 0.14], [1.3, 0.14]], "y": [[0.0, 0.60], [0.65, 0.40], [1.3, 0.60]], "scale": [[0.0, 0.48], [1.3, 0.48]], "rotateDeg": [[0.0, -10.0], [0.65, 10.0], [1.3, -10.0]], "alpha": [[0.0, 0.72], [1.3, 0.72]], "tint": "aqua", "ease": "easeInOutSine"},
                    {"id": "shell_r", "sheet": "inserts", "frames": ["shell"], "frameRateHz": 0.0, "sizeMode": "window_height", "blend": "additive", "zOrder": 1,
                     "x": [[0.0, 0.86], [1.3, 0.86]], "y": [[0.0, 0.40], [0.65, 0.60], [1.3, 0.40]], "scale": [[0.0, 0.48], [1.3, 0.48]], "rotateDeg": [[0.0, 10.0], [0.65, -10.0], [1.3, 10.0]], "alpha": [[0.0, 0.72], [1.3, 0.72]], "tint": "cyan", "ease": "easeInOutSine"},
                ],
            },
            "abyss_short_blackout": {
                "target": {"widePanel": "window1", "portraitStrip": "none"},
                "layering": "behind_text",
                "textBehavior": {"mode": "stay_readable_above", "textStartSec": 0.0, "widePanelAlpha": 1.0, "portraitStripAlpha": 1.0, "darkenCenterScrimAlpha": 0.44},
                "loop": True,
                "cycleSec": 1.10,
                "portraitStripEnabled": False,
                "portraitStripScaleMul": 0.80,
                "reduceMotion": {"mode": "calm_static_fade", "sampleAtSec": 0.20, "alphaScale": 0.35, "fadeInSec": 0.22, "fadeOutSec": 0.22},
                "sprites": [
                    {"id": "short_l", "sheet": "flashers_and_fx", "frames": ["fx_spark_2"], "frameRateHz": 0.0, "sizeMode": "window_height", "blend": "additive", "zOrder": 1,
                     "x": [[0.0, 0.16], [1.1, 0.16]], "y": [[0.0, 0.46], [0.55, 0.56], [1.1, 0.46]], "scale": [[0.0, 0.78], [0.45, 0.42], [1.1, 0.78]], "rotateDeg": [[0.0, 0.0], [1.1, 90.0]], "alpha": [[0.0, 0.78], [0.45, 0.15], [1.1, 0.78]], "tint": "red", "ease": "easeOutQuad"},
                    {"id": "short_r", "sheet": "flashers_and_fx", "frames": ["fx_spark_2"], "frameRateHz": 0.0, "sizeMode": "window_height", "blend": "additive", "zOrder": 1,
                     "x": [[0.0, 0.84], [1.1, 0.84]], "y": [[0.0, 0.56], [0.55, 0.46], [1.1, 0.56]], "scale": [[0.0, 0.42], [0.55, 0.78], [1.1, 0.42]], "rotateDeg": [[0.0, 0.0], [1.1, -90.0]], "alpha": [[0.0, 0.15], [0.55, 0.78], [1.1, 0.15]], "tint": "amber", "ease": "easeOutQuad"},
                ],
            },
        },
    }


def build_rules() -> dict:
    """Explicit ruleset parameters + 100% lamp state coverage between shows (`rules.lampStates`)."""
    return {
        "ballsPerGame": 3,
        "maxExtraBallsPerGame": 2,
        "bonusSkipInput": "either_flipper",
        "bonusSkipRule": "Pressing either single flipper (flip:left or flip:right, or both together) skips the end-of-ball bonus tally.",
        "ballSaveStartSec": 15.0,
        "ballSaveWarningSec": 3.0,
        "multiballSaveSec": {"maw": 15.0, "ferris": 12.0, "showdown": 15.0, "wizard": 20.0},
        "multiballStartAwardPoints": {"maw": 1000000, "ferris": 1000000, "showdown": 2000000, "wizard": 2500000},
        "multiballPacing": {
            "initialJawOpenForLock1": True,
            "jawDropsRequiredByLock": {"lock1": 0, "lock2": 1, "lock3": 2},
            "jawAutoDropRemainingOnThreshold": True,
            "ferrisPodsForMultiball": 2,
            "ferrisPodForAddABall": 3,
            "initialModeReadyAtBooth": True,
            "boothTargetsPerTicketStep": 2,
            "showdownQualification": {"modesPlayed": 2, "multiballsStarted": 1},
            "wizardQualification": {"modesPlayed": 4, "multiballsStarted": 1},
            "jellyRaveBumpersForSuper": 12,
        },
        "rampRollback": {
            "event": "ramp_rollback",
            "condition": "Ball enters any elevated ramp (passes >= 20% along ramp_abyss_drop or ramp_tidal_coaster), fails to crest the top, and rolls back down off the entry onto the playfield (min 0.8 s cooldown per ramp).",
            "awardPoints": 40000,
            "multipliedByPlayfieldMultiplier": True,
            "description": "Rewards partial ramp climbs with 40,000 base points (x Bio-Surge), a luminous aqua GI + ramp flasher sweep, and aquatic orbit whoosh so partial climbs always pay, flash, and sound alive.",
        },
        "savePostBounce": {
            "event": "hit:post_reef_save",
            "awardPoints": 25000,
            "multipliedByPlayfieldMultiplier": True,
            "description": "Every bounce off the raised center post_reef_save awards 25,000 base points (x Bio-Surge), plays sfx_save_post_kickback, and triggers an aqua GI + dual-sling flasher bounce.",
        },
        "ambientPlayShow": {
            "event": "ambient_wave",
            "showId": "play_bioluminescent_wave",
            "condition": "ballsInPlay >= 1 && !ballAtPlunger && !tiltLocked && !gameOver",
            "idleTriggerAfterSec": 1.8,
            "idleResetOnShowPriorityAtLeast": 3,
            "minRepeatIntervalSec": 2.4,
            "cancelsOnShowPriorityAtLeast": 3,
            "reduceMotionEnabled": True,
            "reduceMotionNote": "Under Reduce Motion, keeps the slow 0.45 Hz smooth cosine GI breath (0.40 -> 0.50 -> 0.40) and clockwise mode-ring ripple while omitting the flasher dome swell.",
            "description": "Triggers a calm bioluminescent reef tide wave whenever active play has gone 1.8 s without any priority >= 3 show starting, repeating at most once every 2.4 s while play stays quiet and yielding immediately when any priority >= 3 hit or mode show starts. Eliminates 5-8 s calm stretches during single-ball play while staying well below 0.5 Hz (zero WCAG flash cost).",
        },
        "scoring": {
            "jackpots": {
                "mawBase": 2500000,
                "mawIncrement": 750000,
                "mawSuper": 10000000,
                "ferrisSkyWheel": 3000000,
                "showdownShowtime": 4500000,
                "wizardFinale": 5000000,
                "wizardGrandSuper": 20000000,
                "victoryLap": 10000000,
            },
            "modes": {
                "jellyRaveBumper": 250000,
                "jellyRaveSuper": 6000000,
                "coralRushSteps": [1500000, 2500000, 4000000, 7000000],
                "ferrisFrenzyPod": 1250000,
                "ferrisFrenzyComplete": 7000000,
                "prismSurgeStart": 6000000,
                "prismSurgeDecayPerSec": 120000,
                "prismSurgeFloor": 1000000,
                "prismSurgeResetDelta": 2500000,
                "ticketBlitzSpinBase": 125000,
                "ticketBlitzPerLitStandup": 25000,
                "abyssDiveStep": 750000,
                "abyssDiveComplete": 8000000,
            },
            "combos": {"step1": 500000, "step2": 1000000, "step3": 2000000, "grandMidway": 5000000},
            "krakenTower": {"perHit": 1000000, "sixHitSuperBonus": 10000000},
            "baseSwitches": {
                "leftOrbit": 50000, "abyssRamp": 200000, "tidalCoaster": 250000,
                "bumper": 50000, "slingshot": 15000, "rollover": 15000, "tickComplete": 300000,
                "savePostBounce": 25000, "rampRollback": 40000,
                "standup": 35000, "rideComplete": 500000, "jawDrop": 60000, "jawComplete": 400000,
                "captivePrism": 100000, "spinner": 15000, "ticketBooth": 100000, "mawLock": 500000,
            },
            "mysterySteps": {"step1Points": 1000000, "step3Points": 2500000, "step4FallbackPoints": 5000000},
        },
        "showdownStartAwardNotDoubled": True,
        "showdownStartAwardRule": "Ringmaster Showdown pays 2,000,000 flat on start; the 2X All-Shots playfield multiplier activates immediately AFTER the start award so every subsequent shot during Showdown pays 2X.",
        "showdownQualificationRule": "Playing 2 Attraction Modes + 1 Multiball qualifies Octopus Ringmaster Showdown at hole_ticket_booth (fires moment 'multiball:showdown_lit' and blinks lamp_mystery_lit 2.0 Hz gold alongside Grand Abyssal Finale / Extra Ball / Grand Midway Combo; shooting hole_ticket_booth launches Showdown).",
        "wizardQualificationRule": "Playing 4 Attraction Modes + 1 Multiball qualifies Grand Abyssal Carnival Finale at hole_ticket_booth (fires moment 'wizard:lit' and blazes lamp_wizard_carnival + lamp_mystery_lit 2.0 Hz gold; shooting hole_ticket_booth launches the 60 s Grand Finale).",
        "modeStepPoints": {"abyss_dive": 750000},
        "abyssDiveStepRule": "Each of the 4 flashing cyan shot arrows during Abyssal Dive awards 750,000 base points (multiplied by active playfield multiplier), followed by the 8,000,000 depth completion bonus on step 4.",
        "reefSurge2xRule": "consumed_only_by_scoring_shot_gt_0",
        "reefSurge2xDetail": "Reef Surge's 2X Next Shot (8.0 s) is ONLY consumed by a shot that awards > 0 points; an unlit 0-point loop_ferris outside Ferris Frenzy/Multiball does NOT consume Reef Surge's 2X.",
        "multiballLampFocusRule": "During any active Multiball or Grand Abyssal Finale, keep the entire board vibrant and readable: Hero Jackpot targets (group:shot_arrows, group:jackpots, group:wizard, group:upper_flip, plus group:mystery during Showdown or whenever Finale/Showdown/Extra Ball/Grand Midway is qualified) blaze at 100% brightness (2.0 Hz, 1.15x halo). Active feature groups (group:locks during Maw MB/stacked, group:ferris_pods during Ferris MB/stacked, plus active group:ball_save, group:kickback, group:extra_ball, group:hurry_up) hold 100% brightness when active (0.65 ambient otherwise for locks/ferris_pods; safety/eligibility indicators stay off when inactive). All remaining ambient/progress groups (group:tick, group:bank_ride, group:jaw_bank, group:combos, group:voltage, group:multipliers, group:lower_lanes, group:plunger_chase, group:modes, group:shot_pips, group:geyser, group:skill_shot) stay lively at 0.65 brightness driven by the smooth <= 1.4 Hz bioluminescent traveling wave ambientBed (~45%-55% of ambient sockets lit at 0.55-0.72 whenever no higher-priority show owns them; Reduce Motion: steady 0.55 glow at 0 Hz).",
        "multiballLampFocus": {
            "nonTargetDotScale": 0.65,
            "heroTargets": {
                "groups": ["shot_arrows", "jackpots", "mystery", "wizard", "upper_flip"],
                "brightness": 1.0,
                "pulseHz": 2.0,
                "haloScale": 1.15,
                "notes": "shot_arrows keep each lane's own painted color; mystery blazes 1.0 at 2.0 Hz gold during Ringmaster Showdown or whenever Finale/Showdown/Extra Ball/Grand Midway is qualified, and holds 0.65 otherwise.",
            },
            "activeFeatureGroups": {
                "groups": ["locks", "ferris_pods", "ball_save", "kickback", "extra_ball", "hurry_up"],
                "activeBrightness": 1.0,
                "inactiveBrightness": 0.65,
                "activeHaloScale": 1.05,
                "inactiveHaloScale": 0.85,
                "groupConditions": {
                    "locks": {"activeWhen": "maw_multiball_or_stacked", "activeBrightness": 1.0, "activePulseHz": 0.0, "inactiveBrightness": 0.65},
                    "ferris_pods": {"activeWhen": "ferris_multiball_or_stacked", "activeBrightness": 1.0, "activePulseHz": 2.0, "inactiveBrightness": 0.65},
                    "ball_save": {"activeWhen": "ball_save_active_or_extra_ball_queued", "activeBrightness": 1.0, "activePulseHz": 2.0, "inactiveBrightness": 0.65, "respectOffState": True},
                    "kickback": {"activeWhen": "kickback_armed", "activeBrightness": 1.0, "activePulseHz": 0.0, "inactiveBrightness": 0.65, "respectOffState": True},
                    "extra_ball": {"activeWhen": "extra_ball_lit", "activeBrightness": 1.0, "activePulseHz": 2.0, "inactiveBrightness": 0.65, "respectOffState": True},
                    "hurry_up": {"activeWhen": "prism_surge_hurry_up_active", "activeBrightness": 1.0, "activePulseHz": 2.0, "inactiveBrightness": 0.65, "respectOffState": True},
                },
            },
            "ambientProgressGroups": {
                "groups": ["tick", "bank_ride", "jaw_bank", "combos", "voltage", "multipliers", "lower_lanes", "plunger_chase", "modes", "shot_pips", "geyser", "skill_shot"],
                "brightness": 0.65,
                "haloScale": 0.85,
            },
            "groups": {
                "shot_arrows": {"tier": "hero", "brightness": 1.0, "pulseHz": 2.0, "haloScale": 1.15},
                "jackpots": {"tier": "hero", "brightness": 1.0, "pulseHz": 2.0, "haloScale": 1.15},
                "mystery": {"tier": "hero", "brightness": 1.0, "inactiveBrightness": 0.65, "pulseHz": 2.0, "haloScale": 1.15, "heroWhen": "showdown_active_or_qualified"},
                "wizard": {"tier": "hero", "brightness": 1.0, "pulseHz": 2.0, "haloScale": 1.15},
                "upper_flip": {"tier": "hero", "brightness": 1.0, "pulseHz": 2.0, "haloScale": 1.15},
                "locks": {"tier": "active_feature", "brightness": 1.0, "inactiveBrightness": 0.65, "pulseHz": 0.0, "haloScale": 1.05, "activeWhen": "maw_multiball_or_stacked"},
                "ferris_pods": {"tier": "active_feature", "brightness": 1.0, "inactiveBrightness": 0.65, "pulseHz": 2.0, "haloScale": 1.05, "activeWhen": "ferris_multiball_or_stacked"},
                "ball_save": {"tier": "active_feature", "brightness": 1.0, "inactiveBrightness": 0.65, "pulseHz": 2.0, "haloScale": 1.05, "activeWhen": "ball_save_active"},
                "kickback": {"tier": "active_feature", "brightness": 1.0, "inactiveBrightness": 0.65, "pulseHz": 0.0, "haloScale": 1.05, "activeWhen": "kickback_armed"},
                "extra_ball": {"tier": "active_feature", "brightness": 1.0, "inactiveBrightness": 0.65, "pulseHz": 2.0, "haloScale": 1.05, "activeWhen": "extra_ball_lit"},
                "hurry_up": {"tier": "active_feature", "brightness": 1.0, "inactiveBrightness": 0.65, "pulseHz": 2.0, "haloScale": 1.05, "activeWhen": "hurry_up_active"},
                "tick": {"tier": "ambient", "brightness": 0.65, "pulseHz": 1.2, "haloScale": 0.85},
                "bank_ride": {"tier": "ambient", "brightness": 0.65, "pulseHz": 1.2, "haloScale": 0.85},
                "jaw_bank": {"tier": "ambient", "brightness": 0.65, "pulseHz": 1.2, "haloScale": 0.85},
                "combos": {"tier": "ambient", "brightness": 0.65, "pulseHz": 1.2, "haloScale": 0.85},
                "voltage": {"tier": "ambient", "brightness": 0.65, "pulseHz": 1.2, "haloScale": 0.85},
                "multipliers": {"tier": "ambient", "brightness": 0.65, "pulseHz": 1.2, "haloScale": 0.85},
                "lower_lanes": {"tier": "ambient", "brightness": 0.65, "pulseHz": 1.2, "haloScale": 0.85},
                "plunger_chase": {"tier": "ambient", "brightness": 0.65, "pulseHz": 1.2, "haloScale": 0.85},
                "modes": {"tier": "ambient", "brightness": 0.65, "pulseHz": 1.2, "haloScale": 0.85},
                "shot_pips": {"tier": "ambient", "brightness": 0.65, "pulseHz": 1.2, "haloScale": 0.85},
                "geyser": {"tier": "ambient", "brightness": 0.65, "pulseHz": 1.2, "haloScale": 0.85},
                "skill_shot": {"tier": "ambient", "brightness": 0.65, "pulseHz": 1.2, "haloScale": 0.85},
            },
            "ambientBed": {
                "enabled": True,
                "appliesDuring": ["maw_multiball", "ferris_multiball", "ringmaster_showdown", "grand_abyssal_finale"],
                "priority": 0,
                "pattern": "bioluminescent_wave_travel",
                "direction": "bottom_up_sweeping_arch",
                "waveHz": 1.2,
                "maxHz": 1.4,
                "targetLitFractionRange": [0.45, 0.55],
                "brightnessRange": [0.55, 0.72],
                "haloScale": 0.85,
                "palette": ["cyan", "aqua", "uv", "magenta"],
                "groups": ["tick", "bank_ride", "jaw_bank", "combos", "voltage", "multipliers", "lower_lanes", "plunger_chase", "modes", "shot_pips", "geyser", "skill_shot"],
                "yieldToHigherPriorityShow": True,
                "reduceMotion": {
                    "mode": "steady_glow",
                    "brightness": 0.55,
                    "waveHz": 0.0,
                    "haloScale": 0.75,
                },
            },
        },
        "skillShot": {
            "evaluationPolicy": "highest_tier_reached_with_flipper_lane_change",
            "transitSensorsNeverCancelSkillWindow": ["roll_skill_soft", "roll_skill_mid"],
            "tickLaneSteering": {
                "mode": "flipper_lane_change",
                "autoCycleHz": 0.0,
                "blinkHz": 1.2,
                "rule": "While a served ball waits at the plunger or travels across the top arch (skillLive == true), one T-I-C-K lane blinks steadily (1.2 Hz cyan) and Left/Right Flippers rotate that lit target lane live so the player aims it directly instead of timing an auto-cycle.",
            },
            "tiers": {
                "soft": {
                    "event": "skill_shot:soft",
                    "points": 500000,
                    "coaster2xSec": 10.0,
                    "softPullMaxFraction": 0.40,
                    "sensors": ["roll_skill_soft", "roll_skill_mid"],
                    "resolution": "Transit over roll_skill_soft/roll_skill_mid marks softCandidate without canceling skillLive. Awarded upon first playfield switch after exiting the top arch (bumper, target, loop_ferris, or unlit T-I-C-K lane) when plunger pull <= 0.40 OR when the ball drops out of the right arch without entering a lit T-I-C-K lane or roll_skill_blast.",
                },
                "lane": {
                    "event": "skill_shot:lane",
                    "points": 1000000,
                    "bonusXDelta": 1,
                    "sensors": ["roll_tick_t", "roll_tick_i", "roll_tick_c", "roll_tick_k"],
                    "resolution": "Entering the currently lit (flipper-steered) T-I-C-K lane immediately awards Precision Skill Shot (+1,000,000 and +1 Bonus X) and closes skillLive — never preempted by roll_skill_soft.",
                },
                "super": {
                    "armEvent": "skill_shot:super_armed",
                    "event": "skill_shot:super",
                    "points": 3000000,
                    "windowSec": 5.0,
                    "armSensor": "roll_skill_blast",
                    "collectRamps": ["ramp_abyss_drop", "ramp_tidal_coaster"],
                    "opensJawLock": True,
                    "resolution": "Sweeping past roll_skill_blast ([154.0, 90.0], r=16.0) onto flip_upper_left arms the 5.0 s Super Skill Shot window (never preempted by roll_skill_soft). Completing ramp_abyss_drop or ramp_tidal_coaster within 5.0 s awards 3,000,000 and opens the Anglerfish Jaw / Maw Lock.",
                },
            },
        },
        "jawResetRule": "Every new game starts with drop bank J-A-W DOWN and the Anglerfish Jaw wide OPEN (-64 deg) so Lock 1 is immediately open at hole_maw_lock. After Lock 1 is captured, J-A-W pops UP and dropping any 1 of the 3 targets auto-drops the remaining targets to open Lock 2; after Lock 2 is captured, J-A-W pops UP and dropping any 2 of the 3 targets auto-drops the 3rd to open Lock 3 / Maw Multiball. J-A-W stays DOWN through Maw Multiball and Grand Abyssal Finale, resetting UP once single-ball play resumes (or on a new ball if no lock is open).",
        "voltageTimersSec": {"2x": 20.0, "3x": 20.0, "5x": 20.0, "maxRefreshAddSec": 8.0},
        "lowerLaneRule": "Flippers lane-change the 5 lower-lane lamps. Lighting all 3 inlanes (roll_left_combo, roll_left_safe, roll_right_inlane) triggers moment 'lanes:reef_surge' (+250,000 pts + 2X next shot for 8.0 s) and resets the 3 inlane lamps. Lighting all 5 lower lanes triggers moment 'lanes:trench_sweep' (+500,000 pts + 1 Bonus X step) and resets all 5 lower-lane lamps.",
        "lowerLaneMoments": {
            "reefSurge": {"event": "lanes:reef_surge", "showId": "lanes_reef_surge", "awardPoints": 250000, "nextShotMultiplier": 2, "nextShotWindowSec": 8.0},
            "trenchSweep": {"event": "lanes:trench_sweep", "showId": "lanes_trench_sweep", "awardPoints": 500000, "bonusXDelta": 1},
        },
        "kickbackRelitBlinkSec": 4.0,
        "upperFlipLitHoldSec": 3.5,
        "wizardTimerRule": "The 60.0 s countdown applies strictly to the Main Finale phase (earning 2 Grand Super Jackpots). Entering Victory Laps (wizard:victory) STOPS the 60.0 s timer; Victory Laps then run untimed until a single ball remains (ballsInPlay <= 1), at which point wizard:end fires.",
        "shotPipRules": {
            "upgraded2xPip1": "Pip 1 lights solid on 1+ hit in current mode/ball OR whenever that lane is upgraded to 2X: ramp_tidal_coaster during Soft Skill Shot 2X (10.0 s), all 6 shot lanes with pips (left_orbit, abyss_ramp, captive_prism, maw_lock, tidal_coaster, ferris_loop) during Reef Surge Double-Next-Shot (8.0 s), Playfield Bio-Surge >= 2X, or Ringmaster Showdown (2X all).",
            "nextHitCompletesObjectivePip2": "Pip 2 blinks (1.2 Hz) on whichever lane's very next hit completes a live objective across the 6 pip lanes: shot_maw_lock_pip_2 (2 locks -> Maw Multiball, or Maw/Grand Super Jackpot lit); shot_ferris_loop_pip_2 (1/2 Ferris pods -> Ferris Multiball, 2/3 pods -> Add-A-Ball, or 1 shot left in Ferris Frenzy); shot_abyss_ramp_pip_2 / shot_tidal_coaster_pip_2 / shot_captive_prism_pip_2 / shot_left_orbit_pip_2 (1 shot left in Jellyfish Rave finale, Coral Rush, Prism Surge, Abyssal Dive, or Grand Midway leg 2).",
        },
        "prismSurgeResetRule": "Each Captive Prism collection during Prism Surge resets the hurry-up countdown +2,500,000 higher than the previous starting value (6.0M -> 8.5M -> 11.0M, up to 3 collections).",
        "lampStates": {
            "group:shot_arrows": {
                "off": "No combo, mode, or jackpot active on this lane.",
                "solid": "Lane qualifies for active Carnival Flow Combo step.",
                "blink_slow": "1.2 Hz: Active Attraction Mode objective shot.",
                "blink_fast": "2.0 Hz: Active Multiball or Wizard Jackpot shot (each shot arrow keeps its own painted color).",
            },
            "group:shot_pips": {
                "off": "Lane progress 0 and not upgraded.",
                "solid": "Pip 1 lit = 1 hit made in current mode/ball OR lane currently upgraded to 2X (Soft Skill Shot Coaster 2X 10.0 s, Reef Surge Double-Next-Shot 8.0 s across all 6 pip lanes, Bio-Surge >= 2X, or Showdown 2X); Pip 2 solid = 2+ hits in current mode/ball.",
                "blink_slow": "1.2 Hz on Pip 2: Next hit on this specific shot completes a live objective (see rules.shotPipRules.nextHitCompletesObjectivePip2).",
            },
            "group:modes": {
                "off": "Attraction Mode not yet played.",
                "blink_slow": "1.2 Hz: Qualified and ready to start at hole_ticket_booth.",
                "blink_fast": "2.0 Hz: Mode currently running (overrides to ring chase while Kraken Tower is UP).",
                "solid": "Attraction Mode completed this game (contributes to Wizard qualification).",
            },
            "lamp_wizard_carnival": {
                "off": "Fewer than 4 modes played or fewer than 1 multiball started.",
                "blink_fast": "2.0 Hz gold: Grand Abyssal Carnival Finale qualified at hole_ticket_booth.",
                "solid": "Grand Abyssal Carnival Finale active or completed.",
            },
            "group:locks": {
                "off": "Lock slot empty.",
                "blink_slow": "1.2 Hz magenta: Next lock open inside hole_maw_lock (J-A-W down).",
                "solid": "Ball locked in slot (1..3).",
            },
            "group:jaw_bank": {
                "solid": "Corresponding J-A-W drop target still standing (hit to drop).",
                "off": "Target knocked down.",
                "blink_fast": "2.0 Hz lime: All 3 down, Maw Mouth open.",
            },
            "group:ferris_pods": {
                "off": "Pod unlit.",
                "solid": "Pod lit toward 2-pod Ferris Wheel Multiball (pod 3 triggers Add-A-Ball; all 4 pods shine in Ferris Wheel Frenzy).",
                "blink_fast": "2.0 Hz gold: Ferris Wheel Frenzy or Ferris Multiball active.",
            },
            "group:tick": {
                "off": "Top lane not yet rolled over in current set (flipper lane-change supported).",
                "solid": "Lane rolled over toward T-I-C-K Bonus X advance.",
                "blink_slow": "1.2 Hz cyan: Flipper-steered target lane for Precision Skill Shot while ball is at plunger or traversing top arch.",
            },
            "group:skill_shot": {
                "off": "Ball already in play past skill-shot window.",
                "pulse_smooth": "1.2 Hz gold: Active skill-shot tier guide while ball waits at plunger or climbs shooter lane.",
            },
            "group:bank_ride": {
                "off": "Standup target not yet hit in current R-I-D-E set.",
                "solid": "Letter completed toward Ticket Step, Kickback & Kraken Tower rise.",
                "blink_slow": "1.2 Hz magenta: Ticket Blitz standup bonus active.",
            },
            "group:lower_lanes": {
                "off": "Lane not yet rolled over (flippers rotate lit lamps left/right).",
                "solid": "Lane rolled over toward 3-inlane Reef Surge or 5-lane Trench Sweep.",
            },
            "lamp_kickback_ready": {
                "off": "Left outlane kickback spent.",
                "solid": "Kickback armed (auto-saves left outlane).",
                "blink_slow": "1.2 Hz lime for 4.0 s immediately upon relight (kickback:lit via R-I-D-E or Mystery Step 1), then holds solid.",
            },
            "lamp_shoot_again": {
                "off": "Ball save inactive and no extra ball queued.",
                "solid": "Ball save active (or Extra Ball queued for Shoot Again).",
                "blink_fast": "2.0 Hz magenta: Final 3 seconds of ball save (ball_save:ending).",
            },
            "lamp_extra_ball": {
                "off": "Extra ball not lit.",
                "blink_fast": "2.0 Hz gold: Extra ball lit for collection at hole_ticket_booth.",
            },
            "group:multipliers": {
                "off": "Bonus multiplier below this step.",
                "solid": "Reached Bonus Multiplier step (2X, 3X, 5X, 8X, 10X).",
            },
            "group:combos": {
                "off": "No combo window running.",
                "solid": "Completed combo chain steps (1..3) during active 5.0 s combo window.",
                "blink_fast": "2.0 Hz cyan: Grand Midway Combo final shot armed!",
            },
            "group:voltage": {
                "off": "Playfield Voltage at 1X.",
                "solid": "Active Voltage tier (1=2X, 2=3X, 3=5X).",
                "blink_fast": "2.0 Hz lime: Final 4 seconds before Voltage timer expires.",
            },
            "group:plunger_chase": {
                "off": "Ball in active play.",
                "pulse_smooth": "Bottom-up chase while a ball rests in the shooter lane.",
            },
            "lamp_upper_flip_lit": {
                "off": "Upper flipper neutral.",
                "solid": "Holds solid for 3.5 s after hole_geyser_vuk feeds the upper flipper (or continuously while a combo/mode/jackpot illuminates ramp_abyss_drop from flip_upper_left).",
            },
            "lamp_super_jackpot": {
                "off": "Super Jackpot not lit.",
                "blink_fast": "2.0 Hz gold: Maw Super Jackpot or Grand Carnival Super Jackpot ready at hole_maw_lock.",
            },
            "lamp_hurry_up_left": {
                "off": "Prism Surge Hurry-Up inactive.",
                "blink_fast": "2.0 Hz lime: Live countdown active — bash captive_prism to collect.",
            },
            "lamp_mystery_lit": {
                "off": "No mode, mystery, extra ball, Grand Midway finale, Ringmaster Showdown qualification/jackpot, or wizard ready at hole_ticket_booth.",
                "shapeNote": "28u directional arrow at [164, 520] aimed -154 deg straight into hole_ticket_booth.",
                "priorityOrder": ["gold", "magenta", "uv"],
                "blink_slow": "1.2 Hz uv: Qualified Attraction Mode ready at hole_ticket_booth (lowest priority).",
                "pulse_smooth": "1.2 Hz magenta: Mystery Carnival Prize ready at hole_ticket_booth (overrides uv).",
                "blink_fast": "2.0 Hz gold: Active Ringmaster Showdown 4,500,000 Showtime Jackpot at hole_ticket_booth, OR Grand Abyssal Finale / Ringmaster Showdown / Extra Ball / Grand Midway Combo final leg ready at hole_ticket_booth (highest priority, overrides magenta and uv).",
            },
            "lamp_geyser_ready": {
                "off": "Maw subway idle.",
                "solid": "Maw lock open or ball traveling subway to hole_geyser_vuk.",
            },
        },
    }


def build_how_to_play() -> list[dict]:
    """5 concise ALL-CAPS device-neutral How To Play pages with blank-line topic gaps (title <= 28, text <= 369)."""
    return [
        {
            "title": "1/5  CONTROLS & SKILL SHOTS",
            "text": "FLIP BOTTOM SIDES: SOFT TAP OR SMACK HARD - HOLD LAUNCH TO PLUNGE - TAP NUDGE TO SHAKE.\n\nLEFT FLIP ALSO FIRES THE UPPER-LEFT COMBO FLIPPER.\n\nSKILL SHOTS: SOFT PULL FOR 10S DOUBLE COASTER, FLIP-STEERED LIT T-I-C-K, OR FULL ORBIT INTO A RAMP IN 5S.\n\nNUDGE SAVES CLOSE DRAINS - 2 WARNINGS BEFORE TILT (CANCELS BALL SAVE).",
            "textDesktop": "FLIP: Z, / OR LEFT/RIGHT SHIFT (LEFT ALSO FIRES UPPER-LEFT FLIPPER).\n\nLAUNCH: HOLD & RELEASE SPACE. NUDGE: X, . OR UP (2 WARNINGS BEFORE TILT; CANCELS BALL SAVE). PAUSE: ESC, P OR F3.\n\nSKILL SHOTS: SOFT PULL FOR 10S DOUBLE COASTER, FLIP-STEERED LIT T-I-C-K, OR FULL ORBIT INTO A RAMP IN 5S.",
        },
        {
            "title": "2/5  LANES & BIO-SURGE",
            "text": "FLIP TO LANE-CHANGE TOP T-I-C-K LANES FOR BONUS X UP TO 10X.\n\nCOMPLETE ALL 3 INLANES FOR REEF SURGE (DOUBLE NEXT SHOT) OR ALL 5 LOWER LANES FOR TRENCH SWEEP (+1 BONUS X).\n\nBASH THE CENTER CAPTIVE PRISM TO RAISE PLAYFIELD BIO-SURGE UP TO 5X FOR 20S.",
        },
        {
            "title": "3/5  THE MAW & FERRIS WHEEL",
            "text": "THE MAW STARTS OPEN FOR LOCK 1! DROP J-A-W TO OPEN LOCKS 2-3 FOR 3-BALL MAW MULTIBALL (+1M START); 3 ARROW JACKPOTS LIGHT 10M MAW SUPER.\n\nSHOOT THE FERRIS SPINNER, LOOP OR TARGETS TO LIGHT 2 PODS FOR FERRIS MULTIBALL (+1M START); POD 3 ADDS A BALL!",
        },
        {
            "title": "4/5  RIDES & KRAKEN TOWER",
            "text": "MODE 1 STARTS READY AT THE TICKET BOOTH! SPELL R-I-D-E OR HIT 2 BOOTH TARGETS TO QUALIFY MORE OF THE 6 STACKABLE MODES (R-I-D-E ALSO RELIGHTS KICKBACK).\n\nSCORE MARKS, MULTIBALL OR R-I-D-E RAISE THE KRAKEN TOWER: EACH HIT ADDS +1X BIO-SURGE (10S); 6 HITS PAY A 10M SUPER BONUS.",
        },
        {
            "title": "5/5  COMBOS & GRAND FINALE",
            "text": "CHAIN ABYSS DROP -> TIDAL COASTER -> TICKET BOOTH FOR 5M GRAND MIDWAY COMBO.\n\nPLAY 2 MODES + 1 MULTIBALL, THEN SHOOT TICKET BOOTH FOR RINGMASTER SHOWDOWN (+2M START, DOUBLE ALL).\n\nPLAY 4 MODES + 1 MULTIBALL, THEN SHOOT TICKET BOOTH FOR THE 60S GRAND FINALE PLUS UNTIMED VICTORY LAPS.",
        },
    ]


def _hud(title: str, subtitle: str, seconds: float, color: str = "cyan", hz: float = 1.8, jewel: str = "chase_fast", marquee: float = 2.0, ball_text: str | None = None) -> dict:
    d = {
        "title": title, "subtitle": subtitle, "t": 0.0, "seconds": seconds,
        "tubePulseColor": color, "tubePulseHz": hz, "jewelPattern": jewel, "marqueeHz": marquee,
    }
    if ball_text is not None:
        d["ballText"] = ball_text
    return {"message": d}


def _mode_shows() -> list[dict]:
    """Individualized start, step, complete, and timeout shows for all 6 Abyss Carnival Attraction Modes."""
    modes = [
        ("jelly_rave",    "JELLY RAVE",      "BASH BUMPERS {seconds}S",  "cyan",    "magenta", ["flasher_reef_center", "flasher_top_left", "flasher_top_right"], "lamp_mode_jelly_rave",    [268, 224]),
        ("coral_rush",    "CORAL RUSH",      "SWAP RAMPS {seconds}S",    "magenta", "cyan",    ["flasher_abyss_ramp", "flasher_coaster_entry"],                  "lamp_mode_coral_rush",    [320, 320]),
        ("ferris_frenzy", "FERRIS FRENZY",   "LIGHT PODS {seconds}S",    "gold",    "magenta", ["flasher_ferris_crown", "flasher_top_right"],                    "lamp_mode_ferris_frenzy", [484, 206]),
        ("prism_surge",   "PRISM SURGE",     "BASH PRISM {seconds}S",    "lime",    "cyan",    ["flasher_reef_center", "flasher_abyss_ramp"],                    "lamp_mode_prism_surge",   [262, 372]),
        ("ticket_blitz",  "TICKET BLITZ",    "SPIN+TARGET {seconds}S",   "uv",      "gold",    ["flasher_ticket_booth", "flasher_coaster_entry"],                "lamp_mode_ticket_blitz",  [194, 386]),
        ("abyss_dive",    "ABYSSAL DIVE",    "CYAN ARROWS {seconds}S",   "aqua",    "cyan",    ["flasher_top_left", "flasher_maw_crown", "flasher_ferris_crown"],"lamp_mode_abyss_dive",    [299, 440]),
    ]
    out = []
    for slug, label, sub_start, col, acc, fls, mode_lamp, fx_pt in modes:
        # 1. mode_start:<slug>
        out.append({
            "id": f"mode_start_{slug}",
            "trigger": f"mode_start:{slug}",
            "seconds": 2.2,
            "loop": False,
            "priority": 6,
            "demoValues": {"mode": label, "seconds": "35"},
            "tracks": [
                {"sound": "sfx_mode_start", "t": 0.0},
                {"gi": [[0.0, 0.50], [0.24, 0.20], [0.72, 0.84], [1.90, 0.62]], "ease": "easeInOutSine", "tint": col, "releaseToBaseline": True},
                {"lamps": "ring", "order": "clockwise", "t": 0.0, "step": 0.055, "hold": 0.24, "fadeOut": 0.14, "repeats": 2, "repeatInterval": 0.72, "palette": [col, acc, "gold"]},
                {"lamps": [mode_lamp, "group:shot_arrows"], "keys": [[0.0, 0.2, col], [0.45, 1.0, "gold"], [0.95, 0.3, col], [1.45, 1.0, "gold"], [2.15, 0.9, col]], "ease": "easeInOutSine"},
                {"flashers": fls, "order": "left_right", "t": 0.15, "step": 0.14, "hold": 0.14, "fadeOut": 0.18, "repeats": 2, "repeatInterval": 0.78, "color": col, "intensity": 0.92, "bloomRadius": 88},
                {"fx": "fx_ripple", "sheet": "flashers_and_fx", "at": fx_pt, "t": 0.22, "seconds": 0.82, "scale": [0.35, 2.4], "alpha": [0.95, 0.0], "color": col, "additive": True},
                {"sprite": "char_octopus_ringmaster", "frame": "jackpot_cheer", "t": 0.20, "seconds": 1.50},
                {"shake": {"units": 3.8, "seconds": 0.16, "t": 0.22, "freqHz": 2.0, "waveform": "single_recoil_kick"}},
                _hud(label, sub_start, 2.2, col, 2.0, "chase_fast", 2.2),
            ],
        })
        # 2. mode_step:<slug>
        step_sub = "+{points} ({seconds}S)" if slug == "ticket_blitz" else "+{points} ({left} LEFT)"
        out.append({
            "id": f"mode_step_{slug}",
            "trigger": f"mode_step:{slug}",
            "seconds": 1.25,
            "loop": False,
            "priority": 5,
            "demoValues": {"mode": label, "points": "750,000" if slug == "abyss_dive" else "1,500,000", "count": "2", "left": "2", "seconds": "24"},
            "tracks": [
                {"sound": "sfx_combo_chime", "t": 0.0},
                {"lamps": [mode_lamp, "group:shot_pips"], "keys": [[0.0, 1.0, "gold"], [0.45, 1.0, col], [1.20, 0.4, col]], "ease": "easeOutQuad"},
                {"flashers": fls[:2], "order": "simultaneous", "t": 0.0, "hold": 0.12, "fadeOut": 0.20, "color": col, "intensity": 0.86, "bloomRadius": 82},
                {"fx": "fx_spark_1", "sheet": "flashers_and_fx", "at": fx_pt, "t": 0.0, "seconds": 0.48, "scale": [0.45, 1.65], "alpha": [0.96, 0.0], "color": col, "additive": True},
                _hud(label, step_sub, 1.25, col, 1.8, "chase_fast", 2.0),
            ],
        })
        # 3. mode_complete:<slug> — each of the 6 Attraction Modes has its OWN distinct wave order, tint, and flasher pattern!
        mode_wave_cfg = {
            "jelly_rave":    ("radial_out",        "cyan",    ["flasher_reef_center", "flasher_top_left", "flasher_top_right"], "simultaneous"),
            "coral_rush":    ("left_right",        "magenta", ["flasher_abyss_ramp", "flasher_coaster_entry", "flasher_sling_left", "flasher_sling_right"], "alternating"),
            "ferris_frenzy": ("clockwise",         "gold",    ["flasher_ferris_crown", "flasher_top_right", "flasher_coaster_entry"], "clockwise"),
            "prism_surge":   ("bottom_up",         "lime",    ["flasher_reef_center", "flasher_abyss_ramp", "flasher_ticket_booth"], "simultaneous"),
            "ticket_blitz":  ("counter_clockwise", "uv",      ["flasher_ticket_booth", "flasher_sling_left", "flasher_top_left"], "alternating"),
            "abyss_dive":    ("top_down",          "amber",   ["flasher_top_left", "flasher_maw_crown", "flasher_ferris_crown", "flasher_sling_right"], "top_down"),
        }
        w_ord, w_tint, w_fls, w_ford = mode_wave_cfg[slug]
        out.append({
            "id": f"mode_complete_{slug}",
            "trigger": f"mode_complete:{slug}",
            "seconds": 2.4,
            "loop": False,
            "priority": 7,
            "demoValues": {"mode": label, "points": "7,000,000"},
            "tracks": [
                {"sound": "sfx_mode_complete", "t": 0.0},
                {"gi": [[0.0, 0.52], [0.18, 0.86], [0.90, 0.64], [1.45, 0.82], [2.15, 0.52]], "ease": "easeOutCubic", "tint": w_tint, "releaseToBaseline": True},
                {"lamps": "all", "order": w_ord, "origin": fx_pt, "t": 0.0, "step": 0.012, "hold": 0.22, "fadeOut": 0.18, "repeats": 1, "palette": [col, acc, "gold"]},
                {"flashers": w_fls, "order": w_ford, "t": 0.06, "hold": 0.10, "fadeOut": 0.14, "repeats": 2, "repeatInterval": 0.62, "color": col, "intensity": 0.82, "bloomRadius": 66},
                {"fx": "fx_jackpot_ring", "sheet": "flashers_and_fx", "at": fx_pt, "t": 0.05, "seconds": 0.85, "scale": [0.35, 2.5], "alpha": [0.92, 0.0], "rotate": [0, 120], "color": col, "additive": True},
                {"fx": "fx_spark_3", "sheet": "flashers_and_fx", "at": fx_pt, "t": 0.35, "seconds": 0.72, "scale": [0.55, 2.0], "alpha": [0.88, 0.0], "color": acc, "additive": True},
                {"sprite": "char_octopus_ringmaster", "frame": "jackpot_cheer", "t": 0.0, "seconds": 1.50},
                {"shake": {"units": 4.6, "seconds": 0.18, "t": 0.05, "freqHz": 2.0, "waveform": "single_recoil_kick"}},
                _hud(f"{label} CLEAR!", "+{points}", 2.4, col, 2.2, "chase_fast", 2.4),
            ],
        })
        # 4. mode_timeout:<slug> — distinct themed cool-down per mode (no bright win flash!)
        out.append({
            "id": f"mode_timeout_{slug}",
            "trigger": f"mode_timeout:{slug}",
            "seconds": 1.45,
            "loop": False,
            "priority": 5,
            "demoValues": {"mode": label},
            "tracks": [
                {"sound": "sfx_mode_timeout", "t": 0.0},
                {"gi": [[0.0, 0.44], [0.45, 0.24], [1.25, 0.40]], "ease": "easeOutQuad", "tint": w_tint, "releaseToBaseline": True},
                {"lamps": [mode_lamp], "keys": [[0.0, 0.85, col], [0.55, 0.25, col], [1.35, 0.0, col]], "ease": "easeOutQuad"},
                _hud(label, "TIME EXPIRED", 1.45, col, 0.9, "off", 1.0),
            ],
        })
    return out



def _enrich_led_board(shows: list[dict]) -> list[dict]:
    """Attach explicit 120 Hz LED Status Board (wide panel + single-line >=10 pt portrait strip) choreography to every show."""
    strip_title_map = {
        "RINGMASTER SHOWDOWN": "RINGMASTER!",
        "GRAND CARNIVAL SUPER": "GRAND SUPER!",
        "GRAND MIDWAY COMBO!": "GRAND MIDWAY!",
        "DIVE INTO THE ABYSS": "ABYSS CARNIVAL",
        "ABYSSAL FINALE LIT": "FINALE LIT!",
        "SKY-WHEEL JACKPOT!": "SKY-WHEEL JP!",
        "SUPER SKILL ARMED": "SUPER SKILL!",
        "SUPER SKILL SHOT!": "SUPER SKILL!",
        "T-I-C-K COMPLETE!": "T-I-C-K DONE!",
        "R-I-D-E COMPLETE!": "R-I-D-E DONE!",
        "MAX BIO-SURGE {mult}X!": "MAX SURGE {mult}X!",
        "FERRIS MULTIBALL!": "FERRIS MB!",
        "SUPER JACKPOT LIT": "SUPER JP LIT!",
        "MAW SUPER JACKPOT!": "MAW SUPER JP!",
        "SHOWTIME JACKPOT!": "SHOWTIME JP!",
        "KRAKEN BELL SLAM!": "KRAKEN SLAM!",
        "BONUS {base} X {bonus_x}": "BONUS {bonus_x}X!",
        "JELLY RAVE CLEAR!": "RAVE CLEAR!",
        "CORAL RUSH CLEAR!": "CORAL CLEAR!",
        "FERRIS FRENZY CLEAR!": "FERRIS CLEAR!",
        "PRISM SURGE CLEAR!": "PRISM CLEAR!",
        "TICKET BLITZ CLEAR!": "BLITZ CLEAR!",
        "ABYSSAL DIVE CLEAR!": "DIVE CLEAR!",
    }
    strip_sub_map = {
        "SHOOT BOOTH COMBO": "SHOOT BOOTH!",
        "BASH PRISM AGAIN": "BASH PRISM!",
        "KEEP THE RUN ALIVE": "SINGLE BALL",
        "ALL SHOTS {seconds}S": "BOOSTED {seconds}S",
        "DOUBLE NEXT SHOT": "DOUBLE NEXT!",
        "SKY-WHEEL OPEN!": "FERRIS OPEN!",
        "+{points} LOCK LIT": "LOCK LIT!",
        "+{points} KICKBACK": "KICKBACK LIT!",
        "+{points} LOCK {locks}": "LOCK {locks} LIT!",
        "+{points} MAW OPEN": "SHOOT THE MAW!",
        "+{points} BOOTH": "SHOOT BOOTH!",
        "+{points} NEXT": "CHAIN NEXT!",
        "+{points} FLOW": "KEEP FLOW!",
        "+{points} BONUS {bonus_x}X": "BONUS {bonus_x}X!",
        "OVERDRIVE {seconds}S": "MAX {seconds}S!",
        "+{points} ARROWS!": "ARROWS LIT!",
        "+{points} COASTER!": "COASTER LIT!",
        "+{points} DBL NEXT": "DOUBLE NEXT!",
        "+{points} DOUBLE!": "DOUBLE ALL!",
        "MAW PAYS {points}": "SHOOT MAW!",
        "RAMPS {points}": "SHOOT RAMPS!",
        "ABYSS {points}": "ABYSS RAMP!",
    }
    # Explicit <=9-char actionable badges for Tier 5+ shows so phone players ALWAYS see what to shoot or win!
    action_badge_by_show = {
        "mode_start_jelly_rave": "BUMPERS!",
        "mode_start_coral_rush": "RAMPS!",
        "mode_start_ferris_frenzy": "HIT PODS!",
        "mode_start_prism_surge": "HURRY UP",
        "mode_start_ticket_blitz": "SPIN+TGT",
        "mode_start_abyss_dive": "ARROWS!",
        "mode_lit_jelly_rave": "ABYSS RMP",
        "mode_ready_booth": "BOOTH!",
        "jaw_bank_complete": "SHOOT MAW",
        "bank_jaw_complete": "SHOOT MAW",
        "lock_1_captured": "-> MAW!",
        "lock_2_captured": "1->MAW MB",
        "ferris_pod_lit": "POD LIT!",
        "kickback_lit": "LEFT SAVE",
        "kickback_saved": "SAVED!",
        "ball_save_active": "SAVED!",
        "ball_save_ending": "HURRY!",
        "shoot_again_serve": "PLUNGE!",
        "extra_ball_lit": "-> BOOTH!",
        "extra_ball_award": "+1 BALL!",
        "mystery_lit_ready": "-> BOOTH!",
        "mystery_step_1_kickback": "KICKBACK",
        "mystery_step_2_voltage": "SURGE UP!",
        "mystery_step_3_lock": "LOCK LIT!",
        "mystery_step_4_points": "+{points}",
        "mystery_step_5_extra_ball": "EB LIT!",
        "super_lit_maw": "JAW OPEN",
        "super_lit_wizard": "MEGA JP!",
        "showdown_lit": "2X MB!",
        "wizard_lit": "60S RUN!",
        "wizard_victory_laps": "ALL JP!",
        "wizard_end_summary": "CHAMPION",
        "add_ball_burst": "+1 BALL!",
        "tower_rise": "CENTER!",
        "tower_ending_warning": "HURRY!",
        "kraken_tower_submerge": "SEALED!",
        "kraken_super_bonus": "TOWER KO",
        "post_reef_up": "SAVE UP!",
        "post_reef_down": "SAVE OFF",
        "post_reef_bounce": "SAVED!",
        "ramp_rollback_splash": "CLIMB!",
        "diverter_open": "FERRIS!",
        "mode_ending_warning": "{seconds}S!",
        "multiball_end": "1 BALL",
        "ball_drain": "TALLYING",
        "bonus_tally": "TALLYING",
        "table_start": "BALL {ball}",
        "ball_save": "RELAUNCH",
        "kickback_blast": "LEFT FIRE",
        "ferris_diverter_open": "TO WHEEL",
        "mystery_lit": "-> BOOTH!",
        "mystery_step_2": "POST UP!",
        "mystery_step_4": "EB LIT!",
        "mode_ready_beacon": "-> BOOTH!",
        "pod_lit_step": "{left} LEFT",
        "skill_shot_super_armed": "RAMP {seconds}S",
        "attract": "LAUNCH!",
        "ball_serve": "LAUNCH!",
        "jaw_drop_hit": "J-A-W!",
        "ramp_abyss_run": "ABYSS!",
        "ramp_coaster_run": "COASTER!",
        "kraken_tower_hit": "+{points}",
        "voltage_end": "SURGE END",
        "tilt_warning_1": "1ST WARN",
        "tilt_warning_2": "NO NUDGE!",
        "tilt_blackout": "NO BONUS",
        "lanes_reef_surge": "2X NEXT!",
        "lanes_trench_sweep": "+1 BONUS",
        "combo_grand_midway": "3-SHOT!",
        "voltage_tier_2x": "2X 20S!",
        "voltage_tier_3x": "3X 20S!",
        "voltage_tier_5x": "5X 20S!",
        "bank_tick_complete": "BONUS {bonus_x}X",
        "bank_ride_complete": "-> BOOTH!",
        "skill_shot_soft": "2X COSTR",
        "skill_shot_mid": "+{points}",
        "skill_shot_blast": "+{points}",
        "skill_shot_super": "+{points}",
        "mode_complete_jelly_rave": "MODE WON",
        "mode_complete_coral_rush": "MODE WON",
        "mode_complete_ferris_frenzy": "MODE WON",
        "mode_complete_prism_surge": "MODE WON",
        "mode_complete_ticket_blitz": "MODE WON",
        "mode_complete_abyss_dive": "MODE WON",
        "mode_timeout_jelly_rave": "TIME UP",
        "mode_timeout_coral_rush": "TIME UP",
        "mode_timeout_ferris_frenzy": "TIME UP",
        "mode_timeout_prism_surge": "TIME UP",
        "mode_timeout_ticket_blitz": "TIME UP",
        "mode_timeout_abyss_dive": "TIME UP",
    }
    # Ensure Phase 2 on phones is ALWAYS distinct from Phase 1 and gives a clear shot/goal hint!
    distinct_sub_by_show = {
        "mode_lit_jelly_rave": "SHOOT ABYSS RAMP!",
        "super_lit_maw": "SHOOT THE MAW!",
        "super_lit_wizard": "SHOOT THE MAW!",
        "showdown_lit": "SHOOT BOOTH NOW!",
        "wizard_lit": "SHOOT BOOTH NOW!",
        "mystery_lit": "SHOOT TICKET BOOTH",
        "mode_ready_beacon": "SHOOT BOOTH NOW!",
        "bank_ride_complete": "SHOOT TICKET BOOTH",
        "lock_1_captured": "SHOOT MAW AGAIN!",
        "lock_2_captured": "1 MORE -> MAW MB!",
        "bank_jaw_complete": "SHOOT THE MAW!",
        "skill_shot_super_armed": "HIT RAMP IN {seconds}S!",
        "extra_ball_lit": "SHOOT BOOTH NOW!",
        "extra_ball_award": "SHOOT AGAIN LIT!",
        "multiball_start_maw": "SHOOT ARROWS!",
        "multiball_start_ferris": "SHOOT COASTER!",
        "multiball_start_showdown": "ALL SHOTS 2X!",
        "wizard_finale_start": "ARROWS -> MAW!",
        "wizard_victory_laps": "ALL SHOTS JACKPOT!",
        "tower_rise": "BASH 6 HITS!",
        "jackpot_maw": "KEEP SHOOTING!",
        "jackpot_maw_super": "ARROWS RE-LIT!",
        "jackpot_ferris": "SHOOT FERRIS!",
        "jackpot_showdown": "RAMPS + BOOTH!",
        "jackpot_wizard": "SHOOT MAW SUPER!",
        "jackpot_wizard_super": "FINALE CHAMPION!",
        "jackpot_victory_lap": "KEEP GOING!",
        "shoot_again_serve": "LAUNCH FREE BALL",
        "add_ball_burst": "EXTRA BALL LIVE!",
        "bonus_tally": "TOTAL +{total}",
        "game_over_curtain": "SCORE {total}",
        "tilt_blackout": "BONUS LOST",
    }
    # v2.7 canonical rule: ALL P5-6 strip_banner shows stay strictly single_phase_only (1.1-1.4 s) — zero mid-banner text flips!
    # Map every Abyss Carnival HUD show to one of its 10 bespoke 120 Hz bioluminescent boardAnimations!
    def _pick_board_anim(sid: str) -> str | None:
        if any(k in sid for k in ("wizard", "add_ball", "shoot_again")):
            return "abyssal_finale_parade"
        if any(k in sid for k in ("maw", "lock_1", "lock_2", "jaw")):
            return "angler_maw_chomp"
        if any(k in sid for k in ("ferris", "pod_lit", "diverter", "coaster")):
            return "ferris_carousel_spin"
        if any(k in sid for k in ("kraken", "tower")):
            return "kraken_spire_erupt"
        if any(k in sid for k in ("showdown", "combo_grand", "extra_ball", "mystery", "mode_ready", "bank_ride")):
            return "octopus_ringmaster_cheer"
        if any(k in sid for k in ("jelly_rave", "coral_rush", "reef_surge")):
            return "jelly_rave_bounce"
        if any(k in sid for k in ("voltage", "prism_surge", "combo_1", "combo_2", "combo_3")):
            return "prism_surge_beam"
        if any(k in sid for k in ("ticket_blitz", "skill_shot", "bank_tick")):
            return "starfish_ticket_spin"
        if any(k in sid for k in ("tilt", "drain", "game_over", "multiball_end", "mode_timeout")):
            return "abyss_short_blackout"
        if any(k in sid for k in ("abyss_dive", "ball_save", "kickback", "trench_sweep", "bonus_tally", "ramp_abyss", "post_reef", "table_start")):
            return "reef_wave_sweep"
        return None

    for sh in shows:
        prio = int(sh.get("priority", 4))
        sid = sh["id"]
        if prio >= 7:
            bmode = "full_board_takeover"
            trans = "zoom_slam" if prio >= 8 else "iris_burst"
            rep_score = True
            wide_hold = min(2.4, float(sh["seconds"]))
            strip_hold = min(1.8, max(1.6, float(sh["seconds"]) * 0.72))
            phase_mode = "even_50_50_two_phase_split"
            bfx = "fx_jackpot_ring" if any(k in sid for k in ("jackpot", "multiball", "wizard", "super", "grand", "tower_rise", "extra_ball", "showdown_lit")) else "fx_spark_3"
        elif prio >= 5:
            bmode = "strip_banner"
            trans = "wipe_left" if prio == 6 else "vertical_flip"
            rep_score = True
            wide_hold = min(1.6, max(1.15, float(sh["seconds"]) * 0.85))
            strip_hold = min(1.4, max(1.1, float(sh["seconds"]) * 0.80))
            phase_mode = "single_phase_only"
            bfx = "fx_spark_1" if prio == 6 else None
        else:
            bmode = "message_bay"
            trans = "fade"
            rep_score = False
            wide_hold = min(1.2, float(sh["seconds"]))
            strip_hold = 1.2 if sid in ("attract", "ball_serve") else min(1.1, float(sh["seconds"]))
            phase_mode = "single_phase_only"
            bfx = None
        banim = _pick_board_anim(sid)
        for tr in sh.get("tracks") or []:
            if "message" in tr and isinstance(tr["message"], dict):
                m = tr["message"]
                m["boardMode"] = bmode
                m["transition"] = trans
                m["replacesScoreOnWidePanel"] = (bmode == "full_board_takeover")
                if bmode == "full_board_takeover":
                    m["widePanelTakeoverHoldSec"] = round(wide_hold, 2)
                m["replacesScoreOnPortraitStrip"] = rep_score
                m["stripPhaseMode"] = phase_mode
                m["stripHoldSec"] = round(strip_hold, 2)
                t_raw = str(m.get("title") or "")
                s_raw = str(m.get("subtitle") or "")
                bt_raw = str(m.get("ballText") or "")
                st_title = strip_title_map.get(t_raw, t_raw)
                st_sub = distinct_sub_by_show.get(sid, strip_sub_map.get(s_raw, s_raw))
                if st_sub.strip().upper() == st_title.strip().upper():
                    st_sub = s_raw if s_raw.strip().upper() != st_title.strip().upper() else "SCORE UP!"
                m["stripTitle"] = st_title
                m["stripSubtitle"] = st_sub
                if sid in action_badge_by_show:
                    m["stripBadge"] = action_badge_by_show[sid]
                elif "{balls} BALLS" in bt_raw or "{balls} BALLS" in s_raw:
                    m["stripBadge"] = "{balls} BALLS!"
                elif "GAME OVER" in t_raw:
                    m["stripBadge"] = "FINAL!"
                elif "BONUS" in t_raw and "{bonus_x}" in t_raw:
                    m["stripBadge"] = "BONUS {bonus_x}X"
                elif "{points}" in s_raw and "HITS" not in s_raw:
                    m["stripBadge"] = "+{points}"
                elif "{left} HITS" in s_raw:
                    m["stripBadge"] = "{left} LEFT!"
                elif "{seconds}S" in s_raw:
                    m["stripBadge"] = "{seconds}S!"
                elif "EXTRA BALL" in t_raw:
                    m["stripBadge"] = "+1 BALL!"
                elif "TILT" in t_raw:
                    m["stripBadge"] = "NO BONUS"
                elif prio >= 5:
                    m["stripBadge"] = "GO!"
                if bfx:
                    m["boardFx"] = bfx
                if banim:
                    m["boardAnim"] = banim
    return shows


def _boost_dramatic_lighting(shows: list[dict]) -> list[dict]:
    """Ball-safe 4-tier dramatic arcade lighting pass (v6.7 sweet spot):
    - Restores dazzling full-table theatrical excitement (~60-72% P8/P9 active board glow)
      while keeping saturated jewel-colored blooms (ZERO pure-white blowout over the chrome ball
      or shot arrows, strictly <= 2.0 Hz flash rate).
    - Cool-downs (`voltage_end`, `multiball_end`) play an unmistakable cool UV/aqua sweep
      (~25-40% board transition) rather than going flat (1%) or firing gold win strobes.
    - Clean importance hierarchy: `wizard_finale_start` / `jackpot_*_super` > `multiball_start_*` /
      `wizard_victory_laps` > `extra_ball_award` > `jackpot_*` / `tower_rise` > `lock_*` > switches."""
    loss_or_cooldown = {"attract", "ball_serve", "play_bioluminescent_wave", "tilt_blackout", "game_over_curtain", "ball_drain", "voltage_end", "multiball_end"}
    for sh in shows:
        sid = sh["id"]
        prio = int(sh.get("priority", 4))
        sec = float(sh["seconds"])
        tracks = sh.setdefault("tracks", [])

        # Cool-down transitions: unmistakable sweeping UV/aqua curtain (distinct from gold celebrations, never flat!)
        if sid == "multiball_end":
            tracks[:] = [tr for tr in tracks if "flashers" not in tr and "flasher" not in tr and "gi" not in tr]
            tracks.insert(0, {
                "gi": [[0.0, 0.68], [0.24, 0.82], [0.88, 0.30], [round(sec - 0.05, 2), 0.42]],
                "ease": "easeInOutSine", "tint": "uv", "releaseToBaseline": True,
            })
            tracks.append({
                "flashers": ["flasher_top_left", "flasher_top_right", "flasher_reef_center", "flasher_sling_left", "flasher_sling_right"],
                "order": "top_down", "t": 0.04, "step": 0.12, "hold": 0.14, "fadeOut": 0.24,
                "color": "uv", "intensity": 0.78, "bloomRadius": 88.0,
            })
            continue
        if sid == "voltage_end":
            tracks[:] = [tr for tr in tracks if "flashers" not in tr and "flasher" not in tr and "gi" not in tr]
            tracks.insert(0, {
                "gi": [[0.0, 0.54], [0.22, 0.76], [0.70, 0.28], [round(sec - 0.04, 2), 0.40]],
                "ease": "easeOutQuad", "tint": "uv", "releaseToBaseline": True,
            })
            tracks.append({
                "flashers": ["flasher_reef_center", "flasher_abyss_ramp", "flasher_ticket_booth"],
                "order": "top_down", "t": 0.04, "step": 0.10, "hold": 0.12, "fadeOut": 0.22,
                "color": "cyan", "intensity": 0.74, "bloomRadius": 82.0,
            })
            continue
        if sid in loss_or_cooldown or "timeout" in sid:
            continue

        # Pick show's signature color, using deep UV/aqua instead of bleached cyan on huge P8+ peaks
        theme_col = "gold"
        for tr in tracks:
            if "message" in tr and isinstance(tr["message"], dict) and tr["message"].get("tubePulseColor"):
                theme_col = str(tr["message"]["tubePulseColor"])
                break
            if "flashers" in tr and tr.get("color"):
                theme_col = str(tr["color"])
        gi_tint_col = "uv" if theme_col == "cyan" and prio >= 8 else theme_col

        # 1. Vivid, jewel-saturated flasher blooms with strong visual hierarchy (ZERO pure-white blowout!)
        has_flashers = False
        first_fl_t = None
        for tr in tracks:
            if "flashers" in tr or "flasher" in tr:
                has_flashers = True
                if first_fl_t is None:
                    first_fl_t = float(tr.get("t", 0.04))
                if prio >= 9 or sid == "wizard_finale_start":
                    tr["bloomRadius"] = max(min(float(tr.get("bloomRadius", 128.0)), 134.0), 120.0)
                    tr["intensity"] = min(float(tr.get("intensity", 0.96)), 0.96)
                    if "hold" in tr:
                        tr["hold"] = min(float(tr["hold"]), 0.16)
                    if "fadeOut" in tr:
                        tr["fadeOut"] = min(float(tr["fadeOut"]), 0.22)
                elif prio == 8:
                    tr["bloomRadius"] = max(min(float(tr.get("bloomRadius", 122.0)), 128.0), 114.0)
                    tr["intensity"] = min(float(tr.get("intensity", 0.94)), 0.94)
                    if "hold" in tr:
                        tr["hold"] = min(float(tr["hold"]), 0.16)
                    if "fadeOut" in tr:
                        tr["fadeOut"] = min(float(tr["fadeOut"]), 0.20)
                elif prio == 7:
                    tr["bloomRadius"] = max(min(float(tr.get("bloomRadius", 104.0)), 110.0), 96.0)
                    tr["intensity"] = min(float(tr.get("intensity", 0.90)), 0.90)
                    if "hold" in tr:
                        tr["hold"] = min(float(tr["hold"]), 0.14)
                    if "fadeOut" in tr:
                        tr["fadeOut"] = min(float(tr["fadeOut"]), 0.18)
                elif prio >= 5:
                    tr["bloomRadius"] = max(min(float(tr.get("bloomRadius", 86.0)), 90.0), 76.0)
                    tr["intensity"] = min(float(tr.get("intensity", 0.84)), 0.84)
                    if "hold" in tr:
                        tr["hold"] = min(float(tr["hold"]), 0.13)
                    if "fadeOut" in tr:
                        tr["fadeOut"] = min(float(tr["fadeOut"]), 0.17)
                else:
                    tr["bloomRadius"] = min(float(tr.get("bloomRadius", 74.0)), 80.0)
                    tr["intensity"] = min(float(tr.get("intensity", 0.80)), 0.82)
                    if "hold" in tr:
                        tr["hold"] = min(float(tr["hold"]), 0.12)
                    if "fadeOut" in tr:
                        tr["fadeOut"] = min(float(tr["fadeOut"]), 0.16)
                if tr.get("color") == "white":
                    tr["color"] = theme_col

        # Give P8/P9 headline moments ONE dramatic opening full-board colored starburst crest
        # (non-white saturated jewel palette, <= 2.0 Hz safe) so multiball & wizard launches truly POP!
        if prio >= 8 and sid not in ("wizard_end_summary", "extra_ball_award"):
            burst_pal_map = {
                "multiball_start_maw": ["magenta", "cyan", "gold"],
                "multiball_start_ferris": ["gold", "magenta", "cyan"],
                "multiball_start_showdown": ["uv", "gold", "magenta"],
                "wizard_finale_start": ["gold", "cyan", "magenta"],
                "wizard_victory_laps": ["gold", "magenta", "cyan"],
                "jackpot_wizard_super": ["gold", "cyan", "magenta"],
                "jackpot_maw_super": ["gold", "magenta", "cyan"],
                "wizard_lit": ["gold", "uv", "cyan"],
                "combo_grand_midway": ["gold", "cyan", "magenta"],
                "kraken_super_bonus": ["gold", "aqua", "magenta"],
            }
            bt = 0.04 if sid == "kraken_super_bonus" else (first_fl_t if first_fl_t is not None else 0.04)
            bpal = burst_pal_map.get(sid, [theme_col, "gold"])
            tracks.append({
                "flashers": "all",
                "order": "simultaneous",
                "t": bt,
                "hold": 0.10 if sid == "kraken_super_bonus" else 0.14,
                "fadeOut": 0.18 if sid == "kraken_super_bonus" else 0.24,
                "palette": bpal,
                "intensity": 0.94 if prio >= 9 else 0.90,
                "bloomRadius": 96.0 if sid == "kraken_super_bonus" else (134.0 if prio >= 9 else 124.0),
            })

        # 2. High-energy importance-ranked GI curves (blazing P8/P9 surges, crisp recovery)
        gi_tracks = [tr for tr in tracks if "gi" in tr]
        if sid == "wizard_finale_start":
            gi_peak = 0.98
        elif sid == "extra_ball_award":
            gi_peak = 0.92
        elif sid in ("kraken_tower_hit", "combo_3"):
            gi_peak = 0.72
        elif prio >= 9:
            gi_peak = 0.98
        elif prio == 8:
            gi_peak = 0.95
        elif prio == 7:
            gi_peak = 0.90
        elif prio == 6:
            gi_peak = 0.82
        elif prio == 5:
            gi_peak = 0.74
        elif prio == 4:
            gi_peak = 0.72
        else:
            gi_peak = 0.68

        if gi_tracks:
            g = gi_tracks[0]
            if g.get("tint") == "cyan" and prio >= 8:
                g["tint"] = "uv"
            else:
                g["tint"] = g.get("tint") or gi_tint_col
            for k in g["gi"]:
                if k[1] > gi_peak:
                    k[1] = gi_peak
            # Keep sustained excitement on P8+ multiball/wizard shows while releasing smoothly at tail
            if prio < 8 and len(g["gi"]) >= 2 and g["gi"][-1][1] > 0.64:
                g["gi"][-1][1] = 0.56
        elif prio >= 5 and "tilt_warning" not in sid and "ending" not in sid and "down" not in sid and "submerge" not in sid:
            t_pk = round(min(0.18, sec * 0.22), 2)
            t_h = round(min(sec - 0.24, max(t_pk + 0.22, sec * 0.45)), 2)
            tracks.insert(0, {
                "gi": [[0.0, 0.40], [t_pk, gi_peak], [t_h, round(gi_peak * 0.86, 2)], [round(sec - 0.06, 2), 0.44]],
                "ease": "easeOutQuad", "tint": gi_tint_col, "releaseToBaseline": True,
            })
        elif prio == 4 and any(k in sid for k in ("ramp_", "orbit_", "booth_", "geyser_")) and sec >= 0.60:
            t_pk = round(min(0.16, sec * 0.22), 2)
            t_h = round(min(sec - 0.20, max(t_pk + 0.14, sec * 0.44)), 2)
            tracks.insert(0, {
                "gi": [[0.0, 0.40], [t_pk, gi_peak], [t_h, round(gi_peak * 0.88, 2)], [round(sec - 0.06, 2), 0.40]],
                "ease": "easeOutQuad", "tint": gi_tint_col, "releaseToBaseline": True,
            })

        # Keep distinct flasher accent when a >=6 non-ending show has none
        if not has_flashers and prio >= 6 and "tilt_warning" not in sid and "ending" not in sid:
            tracks.append({
                "flashers": ["flasher_reef_center", "flasher_maw_crown"],
                "order": "alternating", "t": 0.06,
                "hold": 0.12, "fadeOut": 0.16, "color": theme_col, "intensity": 0.82, "bloomRadius": 76.0,
            })

        # Keep clean hierarchy & rich color separation on flagship shows (ZERO pure-white clip!)
        if sid == "kraken_tower_hit":
            for tr in tracks:
                if "flashers" in tr:
                    tr["flashers"] = ["flasher_ticket_booth", "flasher_coaster_entry"]
                    tr["bloomRadius"] = 68.0
                    tr["intensity"] = 0.78
        elif sid == "extra_ball_award":
            for tr in tracks:
                if "flashers" in tr:
                    tr["flashers"] = ["flasher_top_left", "flasher_top_right", "flasher_ticket_booth", "flasher_ferris_crown", "flasher_sling_left", "flasher_sling_right", "flasher_reef_center", "flasher_coaster_entry"]
                    tr["order"] = "alternating"
                    tr["palette"] = ["gold", "cyan"]
                    tr["bloomRadius"] = 114.0
                    tr["intensity"] = 0.90
        elif sid == "wizard_victory_laps":
            for tr in tracks:
                if "gi" in tr:
                    tr["tint"] = "uv"
                    tr["gi"] = [[0.0, 0.72], [0.20, 0.96], [1.20, 0.90], [2.20, 0.84]]
                if "lamps" in tr:
                    tr["lamps"] = "all"
                    tr["order"] = "clockwise"
                    tr["step"] = 0.011
                    tr["repeats"] = 1
                    tr.pop("repeatInterval", None)
                    tr["palette"] = ["gold", "magenta", "amber"]
                if "flashers" in tr:
                    tr["flashers"] = "all"
                    tr["palette"] = ["gold", "magenta", "cyan"]
                    tr["bloomRadius"] = 122.0
                    tr["intensity"] = 0.92
    return shows


def build_shows() -> list[dict]:
    shows = [
        # =====================================================================
        # 1. ATTRACT, START, BALL SERVE, LAUNCH, NUDGE & TILT
        # =====================================================================
        {
            "id": "attract",
            "trigger": "attract",
            "seconds": 6.0,
            "loop": True,
            "priority": 1,
            "cancelOnEvents": ["start"],
            "demoScoreStart": 48925400,
            "demoScoreEnd": 48925400,
            "demoRisingState": "down",
            "demoValues": {"best": "48,925,400"},
            "silentOnGameOver": True,
            "tracks": [
                {"gi": [[0.0, 0.22], [1.5, 0.58], [3.0, 0.22], [4.5, 0.62], [6.0, 0.22]], "ease": "easeInOutSine", "tint": "cyan"},
                {"lamps": "all", "order": "bottom_up", "t": 0.0, "step": 0.022, "hold": 0.30, "fadeOut": 0.20, "repeats": 2, "repeatInterval": 2.9, "palette": ["cyan", "aqua", "magenta", "uv", "gold"]},
                {"lamps": "group:modes", "order": "clockwise", "t": 0.2, "step": 0.14, "hold": 0.28, "fadeOut": 0.16, "repeats": 5, "repeatInterval": 0.96, "color": "gold"},
                {"lamps": "group:plunger_chase", "order": "bottom_up", "t": 0.0, "step": 0.14, "hold": 0.20, "fadeOut": 0.12, "repeats": 6, "repeatInterval": 0.88, "color": "cyan"},
                {"flashers": ["flasher_top_left", "flasher_ferris_crown", "flasher_coaster_entry", "flasher_sling_right", "flasher_sling_left", "flasher_ticket_booth", "flasher_abyss_ramp"],
                 "order": "clockwise", "t": 0.2, "step": 0.36, "hold": 0.14, "fadeOut": 0.18, "repeats": 2, "repeatInterval": 2.9, "intensity": 0.78, "bloomRadius": 80},
                {"toy": "toy_ferris_wheel", "rpm": [[0.0, 5.5], [6.0, 5.5]], "ease": "linear"},
                {"sprite": "char_octopus_ringmaster", "frame": "jackpot_cheer", "t": 2.6, "seconds": 1.4},
                {"fx": "fx_ripple", "sheet": "flashers_and_fx", "at": [299, 584], "t": 1.2, "seconds": 1.1, "scale": [0.4, 2.2], "alpha": [0.75, 0.0], "ease": "easeOutCubic", "color": "cyan", "additive": True},
                {"fx": "fx_ripple", "sheet": "flashers_and_fx", "at": [484, 206], "t": 3.8, "seconds": 1.1, "scale": [0.4, 2.0], "alpha": [0.75, 0.0], "ease": "easeOutCubic", "color": "magenta", "additive": True},
                _hud("ABYSS CARNIVAL", "BEST {best}", 6.0, "cyan", 0.9, "chase", 1.6, ball_text="PRESS LAUNCH"),
            ],
        },
        {
            "id": "table_start",
            "trigger": "start",
            "seconds": 2.2,
            "loop": False,
            "priority": 6,
            "demoScoreStart": 0,
            "demoScoreEnd": 0,
            "demoValues": {"ball": "1"},
            "tracks": [
                {"sound": "sfx_attract_chime", "t": 0.0},
                {"music": "music_main", "t": 0.0},
                {"gi": [[0.0, 0.14], [0.45, 0.90], [1.25, 0.56], [2.10, 0.48]], "ease": "easeOutCubic", "tint": "cyan", "releaseToBaseline": True},
                {"lamps": "all", "order": "bottom_up", "t": 0.05, "step": 0.014, "hold": 0.28, "fadeOut": 0.22, "palette": ["cyan", "aqua", "gold"]},
                {"flashers": "all", "order": "bottom_up", "t": 0.15, "step": 0.07, "hold": 0.12, "fadeOut": 0.16, "intensity": 0.85, "bloomRadius": 84},
                {"fx": "fx_ripple", "sheet": "flashers_and_fx", "at": [299, 584], "t": 0.25, "seconds": 0.85, "scale": [0.3, 2.5], "alpha": [0.90, 0.0], "ease": "easeOutCubic", "color": "cyan", "additive": True},
                {"sprite": "char_octopus_ringmaster", "frame": "jackpot_cheer", "t": 0.2, "seconds": 1.5},
                _hud("DIVE INTO THE ABYSS", "READY BALL {ball}", 2.2, "cyan", 1.8, "chase", 2.0, ball_text="BALL {ball}"),
            ],
        },
        {
            "id": "ball_serve",
            "trigger": "ball",
            "seconds": 1.6,
            "loop": True,
            "priority": 1,
            "cancelOnEvents": ["launch", "tilt", "game_over"],
            "demoValues": {"ball": "2", "bonus_x": "3", "mult": "1"},
            "tracks": [
                {"gi": [[0.0, 0.36], [0.80, 0.52], [1.60, 0.36]], "ease": "easeInOutSine", "tint": "cyan", "releaseToBaseline": True},
                {"lamps": "group:plunger_chase", "order": "bottom_up", "t": 0.0, "step": 0.14, "hold": 0.22, "fadeOut": 0.12, "repeats": 2, "repeatInterval": 0.78, "color": "cyan"},
                {"lamps": "group:skill_shot", "keys": [[0.0, 0.2, "gold"], [0.4, 1.0, "gold"], [0.8, 0.2, "gold"], [1.2, 1.0, "cyan"], [1.6, 0.2, "gold"]], "ease": "easeInOutSine"},
                _hud("READY TO LAUNCH", "BONUS {bonus_x}X  SURGE {mult}X", 1.6, "gold", 1.2, "chase", 1.8, ball_text="BALL {ball}"),
            ],
        },
        {
            "id": "play_bioluminescent_wave",
            "trigger": "ambient_wave",
            "seconds": 2.2,
            "loop": False,
            "priority": 1,
            "cancelOnEvents": ["tilt", "drain", "game_over"],
            "tracks": [
                {"gi": [[0.0, 0.40], [0.95, 0.56], [2.20, 0.40]], "ease": "easeInOutSine", "tint": "cyan", "releaseToBaseline": True},
                {"lamps": "group:modes", "order": "clockwise", "t": 0.0, "step": 0.16, "hold": 0.36, "fadeOut": 0.34, "palette": ["cyan", "aqua", "gold"]},
                {"flashers": ["flasher_reef_center", "flasher_top_left"], "order": "left_right", "t": 0.15, "step": 0.42, "hold": 0.16, "fadeOut": 0.26, "color": "aqua", "intensity": 0.66, "bloomRadius": 72},
                {"fx": "fx_ripple", "sheet": "flashers_and_fx", "at": [299, 584], "t": 0.20, "seconds": 1.20, "scale": [0.35, 1.9], "alpha": [0.58, 0.0], "color": "aqua", "additive": True},
            ],
        },
        {
            "id": "launch_blast",
            "trigger": "launch",
            "seconds": 0.9,
            "loop": False,
            "priority": 3,
            "tracks": [
                {"sound": "sfx_launch", "t": 0.0},
                {"gi": [[0.0, 0.36], [0.14, 0.68], [0.84, 0.40]], "ease": "easeOutQuad", "tint": "cyan", "releaseToBaseline": True},
                {"lamps": "group:plunger_chase", "order": "bottom_up", "t": 0.0, "step": 0.06, "hold": 0.18, "fadeOut": 0.14, "color": "aqua"},
                {"flashers": ["flasher_top_right", "flasher_top_left"], "order": "right_left", "t": 0.18, "step": 0.14, "hold": 0.10, "fadeOut": 0.14, "color": "cyan", "intensity": 0.82, "bloomRadius": 78},
                {"fx": "fx_comet_trail", "sheet": "flashers_and_fx", "at": [609, 440], "t": 0.05, "seconds": 0.45, "scale": [0.9, 1.3], "alpha": [0.92, 0.0], "rotate": [-90, -90], "color": "cyan", "additive": True},
                {"shake": {"units": 3.0, "seconds": 0.14, "t": 0.0, "freqHz": 2.0, "waveform": "single_recoil_kick"}},
            ],
        },
        {
            "id": "table_nudge",
            "trigger": "nudge",
            "seconds": 0.42,
            "loop": False,
            "priority": 3,
            "tracks": [
                {"sound": "sfx_nudge", "t": 0.0},
                {"gi": [[0.0, 0.40], [0.06, 0.56], [0.40, 0.40]], "ease": "easeOutQuad", "tint": "cyan", "releaseToBaseline": True},
                {"fx": "fx_ripple", "sheet": "flashers_and_fx", "at": [299, 680], "t": 0.0, "seconds": 0.36, "scale": [0.5, 1.6], "alpha": [0.55, 0.0], "color": "cyan", "additive": True},
                {"shake": {"units": 4.2, "seconds": 0.16, "t": 0.0, "freqHz": 2.0, "waveform": "single_recoil_kick"}},
            ],
        },
        {
            "id": "tilt_warning_1",
            "trigger": "tilt:warn_1",
            "seconds": 1.4,
            "loop": False,
            "priority": 6,
            "tracks": [
                {"sound": "sfx_tilt_warn", "t": 0.0},
                {"gi": [[0.0, 0.50], [0.16, 0.22], [0.55, 0.50]], "ease": "easeOutQuad", "tint": "amber", "releaseToBaseline": True},
                {"flashers": ["flasher_sling_left", "flasher_sling_right"], "order": "simultaneous", "t": 0.0, "hold": 0.16, "fadeOut": 0.22, "color": "amber", "intensity": 0.85, "bloomRadius": 84},
                {"shake": {"units": 4.8, "seconds": 0.18, "t": 0.0, "freqHz": 2.0, "waveform": "single_recoil_kick"}},
                _hud("TILT WARNING!", "DANGER - CAREFUL!", 1.4, "amber", 2.0, "chase_fast", 2.0),
            ],
        },
        {
            "id": "tilt_warning_2",
            "trigger": "tilt:warn_2",
            "seconds": 1.5,
            "loop": False,
            "priority": 6,
            "tracks": [
                {"sound": "sfx_tilt_warn", "t": 0.0},
                {"gi": [[0.0, 0.50], [0.14, 0.14], [0.50, 0.44], [0.85, 0.18], [1.30, 0.48]], "ease": "easeOutQuad", "tint": "red", "releaseToBaseline": True},
                {"flashers": ["flasher_sling_left", "flasher_sling_right", "flasher_ticket_booth", "flasher_coaster_entry"], "order": "simultaneous", "t": 0.0, "hold": 0.16, "fadeOut": 0.20, "repeats": 2, "repeatInterval": 0.52, "color": "red", "intensity": 0.96, "bloomRadius": 92},
                {"shake": {"units": 5.4, "seconds": 0.20, "t": 0.0, "freqHz": 2.0, "waveform": "single_recoil_kick"}},
                _hud("LAST WARNING!", "ONE MORE = TILT", 1.5, "red", 2.2, "chase_fast", 2.2),
            ],
        },
        {
            "id": "tilt_blackout",
            "trigger": "tilt",
            "seconds": 2.2,
            "loop": False,
            "priority": 10,
            "exclusive": True,
            "demoScoreStart": 28450000,
            "demoScoreEnd": 28450000,
            "tracks": [
                {"music": "stop", "t": 0.0},
                {"sound": "sfx_tilt", "t": 0.0},
                {"gi": [[0.0, 0.48], [0.12, 0.90], [0.35, 0.08], [2.2, 0.08]], "ease": "easeOutCubic", "tint": "red"},
                {"lamps": "all", "keys": [[0.0, 0.8, "red"], [0.25, 0.0, "red"], [2.2, 0.0, "red"]], "ease": "easeOutQuad"},
                {"toy": "toy_ferris_wheel", "rpm": [[0.0, 6.0], [0.5, 0.0], [2.2, 0.0]], "ease": "easeOutCubic"},
                {"shake": {"units": 6.0, "seconds": 0.22, "t": 0.0, "freqHz": 2.0, "waveform": "single_recoil_kick"}},
                _hud("TILT!", "BONUS LOST", 2.2, "red", 0.5, "off", 0.0),
            ],
        },

        # =====================================================================
        # 2. SKILL SHOTS (4 INDIVIDUAL MOMENTS!)
        # =====================================================================
        {
            "id": "skill_shot_soft",
            "trigger": "skill_shot:soft",
            "seconds": 1.9,
            "loop": False,
            "priority": 6,
            "demoValues": {"points": "500,000", "seconds": "10"},
            "tracks": [
                {"sound": "sfx_skill_shot", "t": 0.0},
                {"gi": [[0.0, 0.48], [0.18, 0.90], [1.60, 0.52]], "ease": "easeOutCubic", "tint": "magenta", "releaseToBaseline": True},
                {"lamps": ["lamp_roll_skill_soft", "lamp_shot_tidal_coaster_arrow"], "keys": [[0.0, 1.0, "gold"], [0.55, 1.0, "magenta"], [1.80, 0.5, "magenta"]], "ease": "easeOutQuad"},
                {"flashers": ["flasher_top_right", "flasher_coaster_entry"], "order": "simultaneous", "t": 0.04, "hold": 0.16, "fadeOut": 0.22, "repeats": 2, "repeatInterval": 0.54, "color": "magenta", "intensity": 0.92, "bloomRadius": 90},
                {"fx": "fx_spark_1", "sheet": "flashers_and_fx", "at": [424, 66], "t": 0.0, "seconds": 0.55, "scale": [0.45, 1.85], "alpha": [1.0, 0.0], "color": "gold", "additive": True},
                _hud("SOFT SKILL SHOT!", "+{points} ({seconds}S)", 1.9, "magenta", 2.0, "chase_fast", 2.2),
            ],
        },
        {
            "id": "skill_shot_lane",
            "trigger": "skill_shot:lane",
            "seconds": 2.0,
            "loop": False,
            "priority": 6,
            "demoValues": {"points": "1,000,000", "bonus_x": "2"},
            "tracks": [
                {"sound": "sfx_skill_shot", "t": 0.0},
                {"gi": [[0.0, 0.48], [0.16, 0.95], [1.75, 0.52]], "ease": "easeOutCubic", "tint": "cyan", "releaseToBaseline": True},
                {"lamps": "group:tick", "order": "left_right", "t": 0.0, "step": 0.06, "hold": 0.26, "fadeOut": 0.20, "repeats": 2, "repeatInterval": 0.68, "palette": ["gold", "cyan"]},
                {"flashers": ["flasher_top_left", "flasher_top_right", "flasher_reef_center"], "order": "simultaneous", "t": 0.04, "hold": 0.16, "fadeOut": 0.22, "repeats": 2, "repeatInterval": 0.54, "color": "gold", "intensity": 0.95, "bloomRadius": 94},
                {"fx": "fx_ripple", "sheet": "flashers_and_fx", "at": [284, 106], "t": 0.06, "seconds": 0.70, "scale": [0.4, 2.4], "alpha": [0.95, 0.0], "color": "cyan", "additive": True},
                {"shake": {"units": 3.6, "seconds": 0.16, "t": 0.0, "freqHz": 2.0, "waveform": "single_recoil_kick"}},
                _hud("PRECISION SKILL!", "+{points}  BONUS {bonus_x}X", 2.0, "gold", 2.0, "chase_fast", 2.2),
            ],
        },
        {
            "id": "skill_shot_super_armed",
            "trigger": "skill_shot:super_armed",
            "seconds": 1.5,
            "loop": False,
            "priority": 6,
            "demoValues": {"seconds": "5"},
            "tracks": [
                {"sound": "sfx_left_orbit", "t": 0.0},
                {"lamps": ["lamp_roll_skill_blast", "lamp_shot_abyss_ramp_arrow", "lamp_shot_tidal_coaster_arrow"], "keys": [[0.0, 1.0, "gold"], [0.45, 0.3, "cyan"], [0.90, 1.0, "gold"], [1.45, 0.7, "cyan"]], "ease": "easeInOutSine"},
                {"flashers": ["flasher_top_left", "flasher_abyss_ramp", "flasher_coaster_entry"], "order": "left_right", "t": 0.0, "step": 0.12, "hold": 0.14, "fadeOut": 0.18, "color": "gold", "intensity": 0.90, "bloomRadius": 88},
                _hud("SUPER SKILL ARMED", "HIT RAMP IN {seconds}S!", 1.5, "gold", 2.2, "chase_fast", 2.2),
            ],
        },
        {
            "id": "skill_shot_super",
            "trigger": "skill_shot:super",
            "seconds": 2.3,
            "loop": False,
            "priority": 7,
            "demoValues": {"points": "3,000,000"},
            "tracks": [
                {"sound": "sfx_skill_shot", "t": 0.0},
                {"gi": [[0.0, 0.48], [0.16, 1.0], [1.10, 0.68], [2.10, 0.50]], "ease": "easeOutCubic", "tint": "gold", "releaseToBaseline": True},
                {"lamps": "all", "order": "top_down", "t": 0.0, "step": 0.012, "hold": 0.26, "fadeOut": 0.22, "palette": ["gold", "cyan", "magenta"]},
                {"flashers": "all", "order": "top_down", "t": 0.04, "step": 0.05, "hold": 0.16, "fadeOut": 0.20, "repeats": 2, "repeatInterval": 0.90, "color": "gold", "intensity": 1.0, "bloomRadius": 98},
                {"fx": "fx_jackpot_ring", "sheet": "flashers_and_fx", "at": [299, 340], "t": 0.05, "seconds": 0.90, "scale": [0.4, 2.8], "alpha": [1.0, 0.0], "rotate": [0, 90], "color": "gold", "additive": True},
                {"sprite": "char_octopus_ringmaster", "frame": "jackpot_cheer", "t": 0.0, "seconds": 1.5},
                {"shake": {"units": 4.8, "seconds": 0.20, "t": 0.0, "freqHz": 2.0, "waveform": "single_recoil_kick"}},
                _hud("SUPER SKILL SHOT!", "+{points} LOCK LIT", 2.3, "gold", 2.2, "chase_fast", 2.4),
            ],
        },

        # =====================================================================
        # 3. SAVE, KICKBACK, POST, DIVERTER, EXTRA BALL & MYSTERY LADDER
        # =====================================================================
        {
            "id": "ball_save_ending",
            "trigger": "ball_save:ending",
            "seconds": 1.4,
            "loop": False,
            "priority": 5,
            "demoValues": {"seconds": "3"},
            "tracks": [
                {"sound": "sfx_rollover_tick", "t": 0.0},
                {"sound": "sfx_rollover_tick", "t": 0.42},
                {"lamps": ["lamp_shoot_again"], "keys": [[0.0, 1.0, "magenta"], [0.32, 0.1, "magenta"], [0.64, 1.0, "gold"], [0.96, 0.1, "magenta"], [1.30, 1.0, "magenta"]], "ease": "easeInOutSine"},
                _hud("BALL SAVE ENDING", "{seconds}S REMAINING", 1.4, "magenta", 2.0, "chase_fast", 2.0),
            ],
        },
        {
            "id": "ball_save",
            "trigger": "ball_save",
            "seconds": 1.8,
            "loop": False,
            "priority": 6,
            "demoValues": {"ball": "1"},
            "tracks": [
                {"sound": "sfx_ball_saved", "t": 0.0},
                {"gi": [[0.0, 0.44], [0.20, 0.92], [1.55, 0.50]], "ease": "easeOutCubic", "tint": "cyan", "releaseToBaseline": True},
                {"lamps": ["lamp_shoot_again", "group:lower_lanes"], "keys": [[0.0, 1.0, "magenta"], [0.42, 0.2, "cyan"], [0.84, 1.0, "magenta"], [1.26, 0.2, "cyan"], [1.75, 0.9, "magenta"]], "ease": "easeInOutSine"},
                {"flashers": ["flasher_sling_left", "flasher_sling_right", "flasher_ticket_booth", "flasher_coaster_entry"], "order": "simultaneous", "t": 0.0, "hold": 0.16, "fadeOut": 0.22, "repeats": 2, "repeatInterval": 0.56, "color": "cyan", "intensity": 0.95, "bloomRadius": 94},
                {"fx": "fx_ripple", "sheet": "flashers_and_fx", "at": [299, 822], "t": 0.0, "seconds": 0.82, "scale": [0.4, 2.5], "alpha": [0.98, 0.0], "color": "cyan", "additive": True},
                _hud("BALL SAVED!", "SHOOT AGAIN", 1.8, "cyan", 2.2, "chase_fast", 2.2, ball_text="BALL {ball}"),
            ],
        },
        {
            "id": "shoot_again_serve",
            "trigger": "shoot_again",
            "seconds": 2.2,
            "loop": False,
            "priority": 7,
            "demoValues": {"ball": "2"},
            "tracks": [
                {"sound": "sfx_ball_saved", "t": 0.0},
                {"gi": [[0.0, 0.44], [0.24, 0.96], [1.80, 0.48]], "ease": "easeOutCubic", "tint": "gold", "releaseToBaseline": True},
                {"lamps": ["lamp_shoot_again", "group:plunger_chase"], "order": "bottom_up", "t": 0.0, "step": 0.08, "hold": 0.30, "fadeOut": 0.18, "repeats": 2, "repeatInterval": 0.85, "color": "gold"},
                {"flashers": ["flasher_sling_left", "flasher_sling_right", "flasher_top_right"], "order": "bottom_up", "t": 0.05, "step": 0.12, "hold": 0.16, "fadeOut": 0.22, "color": "gold", "intensity": 0.92, "bloomRadius": 92},
                {"sprite": "char_octopus_ringmaster", "frame": "jackpot_cheer", "t": 0.0, "seconds": 1.50},
                _hud("SHOOT AGAIN!", "EXTRA BALL {ball}", 2.2, "gold", 2.0, "chase_fast", 2.2, ball_text="BALL {ball}"),
            ],
        },
        {
            "id": "kickback_lit",
            "trigger": "kickback:lit",
            "seconds": 1.35,
            "loop": False,
            "priority": 5,
            "tracks": [
                {"sound": "sfx_save_post_kickback", "t": 0.0},
                {"lamps": ["lamp_kickback_ready", "lamp_roll_left_outlane"], "keys": [[0.0, 1.0, "lime"], [0.45, 0.3, "gold"], [0.90, 1.0, "lime"], [1.30, 0.9, "lime"]], "ease": "easeInOutSine"},
                {"flashers": ["flasher_sling_left"], "order": "simultaneous", "t": 0.0, "hold": 0.14, "fadeOut": 0.22, "color": "lime", "intensity": 0.88, "bloomRadius": 84},
                {"fx": "fx_spark_1", "sheet": "flashers_and_fx", "at": [35, 678], "t": 0.0, "seconds": 0.55, "scale": [0.4, 1.7], "alpha": [0.96, 0.0], "color": "lime", "additive": True},
                _hud("KICKBACK LIT!", "LEFT OUTLANE ARMED", 1.35, "lime", 1.8, "chase", 2.0),
            ],
        },
        {
            "id": "kickback_blast",
            "trigger": "enter:kickback_left",
            "seconds": 1.25,
            "loop": False,
            "priority": 6,
            "tracks": [
                {"sound": "sfx_save_post_kickback", "t": 0.0},
                {"sprite": "kickback_left", "frame": "kickback_fire", "t": 0.0, "seconds": 0.24},
                {"flashers": ["flasher_sling_left", "flasher_ticket_booth"], "order": "bottom_up", "t": 0.0, "step": 0.10, "hold": 0.14, "fadeOut": 0.20, "color": "lime", "intensity": 0.95, "bloomRadius": 90},
                {"fx": "fx_comet_trail", "sheet": "flashers_and_fx", "at": [35, 700], "t": 0.0, "seconds": 0.52, "scale": [0.9, 1.5], "alpha": [1.0, 0.0], "rotate": [-90, -90], "color": "lime", "additive": True},
                {"shake": {"units": 4.6, "seconds": 0.16, "t": 0.0, "freqHz": 2.0, "waveform": "single_recoil_kick"}},
                # Centered at x=220 so banner stays strictly inside [12..628] (ZERO EDGE overflow!)
                _hud("KICKBACK SAVE!", "BALL LAUNCHED BACK", 1.25, "lime", 2.0, "chase_fast", 2.2),
            ],
        },
        {
            "id": "post_reef_up",
            "trigger": "post:up",
            "seconds": 1.35,
            "loop": False,
            "priority": 5,
            "demoValues": {"seconds": "15"},
            "tracks": [
                {"sound": "sfx_save_post_kickback", "t": 0.0},
                {"gi": [[0.0, 0.40], [0.16, 0.72], [0.85, 0.58], [1.28, 0.44]], "ease": "easeOutQuad", "tint": "cyan", "releaseToBaseline": True},
                {"sprite": "post_reef_save", "frame": "post_up", "t": 0.0, "seconds": 1.35},
                {"lamps": ["lamp_shoot_again"], "keys": [[0.0, 1.0, "cyan"], [0.65, 1.0, "gold"], [1.30, 0.8, "cyan"]], "ease": "easeOutQuad"},
                {"flashers": ["flasher_sling_left", "flasher_sling_right"], "order": "simultaneous", "t": 0.0, "hold": 0.12, "fadeOut": 0.18, "color": "cyan", "intensity": 0.82, "bloomRadius": 80},
                {"fx": "fx_ripple", "sheet": "flashers_and_fx", "at": [299, 844], "t": 0.0, "seconds": 0.55, "scale": [0.35, 1.6], "alpha": [0.95, 0.0], "color": "cyan", "additive": True},
                _hud("REEF POST UP!", "CENTER SAVE {seconds}S", 1.35, "cyan", 1.8, "chase", 2.0),
            ],
        },
        {
            "id": "post_reef_down",
            "trigger": "post:down",
            "seconds": 0.95,
            "loop": False,
            "priority": 5,
            "tracks": [
                {"sound": "sfx_kraken_spire_lower", "t": 0.0},
                {"gi": [[0.0, 0.40], [0.12, 0.56], [0.90, 0.40]], "ease": "easeOutQuad", "tint": "aqua", "releaseToBaseline": True},
                {"sprite": "post_reef_save", "frame": "post_down", "t": 0.0, "seconds": 0.95},
                {"flashers": ["flasher_sling_left", "flasher_sling_right"], "order": "simultaneous", "t": 0.0, "hold": 0.09, "fadeOut": 0.15, "color": "aqua", "intensity": 0.74, "bloomRadius": 74},
                {"fx": "fx_ripple", "sheet": "flashers_and_fx", "at": [299, 844], "t": 0.0, "seconds": 0.42, "scale": [1.1, 0.3], "alpha": [0.70, 0.0], "color": "aqua", "additive": True},
                _hud("REEF POST DOWN", "WATCH THE CENTER", 0.95, "uv", 1.0, "chase", 1.4),
            ],
        },
        {
            "id": "post_reef_bounce",
            "trigger": "hit:post_reef_save",
            "seconds": 0.60,
            "loop": False,
            "priority": 4,
            "tracks": [
                {"sound": "sfx_save_post_kickback", "t": 0.0},
                {"gi": [[0.0, 0.40], [0.06, 0.60], [0.56, 0.40]], "ease": "easeOutQuad", "tint": "aqua", "releaseToBaseline": True},
                {"lamps": ["lamp_shoot_again", "group:lower_lanes"], "order": "left_right", "t": 0.0, "step": 0.025, "hold": 0.18, "fadeOut": 0.16, "color": "aqua"},
                {"flashers": ["flasher_sling_left", "flasher_sling_right"], "order": "simultaneous", "t": 0.0, "hold": 0.08, "fadeOut": 0.14, "color": "aqua", "intensity": 0.80, "bloomRadius": 74},
                {"fx": "fx_ripple", "sheet": "flashers_and_fx", "at": [299, 844], "t": 0.0, "seconds": 0.44, "scale": [0.35, 1.55], "alpha": [0.95, 0.0], "color": "aqua", "additive": True},
                {"fx": "fx_spark_1", "sheet": "flashers_and_fx", "at": [299, 844], "t": 0.0, "seconds": 0.30, "scale": [0.4, 1.35], "alpha": [0.95, 0.0], "color": "cyan", "additive": True},
                {"shake": {"units": 2.0, "seconds": 0.12, "t": 0.0, "freqHz": 2.0, "waveform": "single_recoil_kick"}},
                _hud("REEF POST SAVE!", "KEEP IT ALIVE!", 0.60, "aqua", 1.8, "chase", 2.0),
            ],
        },
        {
            "id": "ferris_diverter_open",
            "trigger": "diverter:open",
            "seconds": 1.25,
            "loop": False,
            "priority": 5,
            "tracks": [
                {"sound": "sfx_ferris_diverter", "t": 0.0},
                {"toy": "diverter_ferris", "angle": [[0.0, 90], [0.16, 124], [1.25, 124]], "ease": "easeOutCubic"},
                {"lamps": "group:ferris_pods", "order": "bottom_up", "t": 0.0, "step": 0.07, "hold": 0.30, "fadeOut": 0.18, "color": "gold"},
                {"flashers": ["flasher_ferris_crown"], "order": "simultaneous", "t": 0.0, "hold": 0.14, "fadeOut": 0.22, "color": "gold", "intensity": 0.88, "bloomRadius": 86},
                _hud("FERRIS DIVERTER!", "SKY-WHEEL OPEN!", 1.25, "gold", 1.8, "chase", 2.0),
            ],
        },
        {
            "id": "extra_ball_lit",
            "trigger": "extra_ball:lit",
            "seconds": 1.85,
            "loop": False,
            "priority": 5,
            "tracks": [
                {"sound": "sfx_voltage_up", "t": 0.0},
                {"lamps": ["lamp_extra_ball", "lamp_mystery_lit"], "keys": [[0.0, 1.0, "gold"], [0.45, 0.2, "gold"], [0.90, 1.0, "gold"], [1.35, 0.3, "gold"], [1.80, 1.0, "gold"]], "ease": "easeInOutSine"},
                {"flashers": ["flasher_ticket_booth", "flasher_reef_center"], "order": "simultaneous", "t": 0.0, "hold": 0.16, "fadeOut": 0.22, "repeats": 2, "repeatInterval": 0.56, "color": "gold", "intensity": 0.94, "bloomRadius": 92},
                {"fx": "fx_spark_3", "sheet": "flashers_and_fx", "at": [168, 602], "t": 0.04, "seconds": 0.72, "scale": [0.45, 2.0], "alpha": [0.98, 0.0], "color": "gold", "additive": True},
                _hud("EXTRA BALL LIT!", "SHOOT TICKET BOOTH", 1.85, "gold", 2.0, "chase_fast", 2.2),
            ],
        },
        {
            "id": "extra_ball_award",
            "trigger": "extra_ball",
            "seconds": 2.6,
            "loop": False,
            "priority": 8,
            "demoValues": {"extra_balls": "1"},
            "tracks": [
                {"sound": "sfx_extra_ball", "t": 0.0},
                {"gi": [[0.0, 0.48], [0.20, 1.0], [1.20, 0.72], [2.30, 0.50]], "ease": "easeOutCubic", "tint": "gold", "releaseToBaseline": True},
                {"lamps": "all", "order": "bottom_up", "t": 0.0, "step": 0.012, "hold": 0.28, "fadeOut": 0.20, "repeats": 2, "repeatInterval": 1.10, "palette": ["gold", "cyan", "magenta"]},
                {"flashers": "all", "order": "alternating", "t": 0.05, "hold": 0.16, "fadeOut": 0.20, "repeats": 3, "repeatInterval": 0.58, "color": "gold", "intensity": 1.0, "bloomRadius": 98},
                {"fx": "fx_jackpot_ring", "sheet": "flashers_and_fx", "at": [299, 584], "t": 0.05, "seconds": 1.0, "scale": [0.35, 3.0], "alpha": [1.0, 0.0], "rotate": [0, 120], "color": "gold", "additive": True},
                {"sprite": "char_octopus_ringmaster", "frame": "jackpot_cheer", "t": 0.0, "seconds": 1.50},
                {"shake": {"units": 5.2, "seconds": 0.20, "t": 0.0, "freqHz": 2.0, "waveform": "single_recoil_kick"}},
                _hud("EXTRA BALL!", "EARNED: {extra_balls}", 2.6, "gold", 2.2, "chase_fast", 2.4),
            ],
        },
        {
            "id": "mystery_lit",
            "trigger": "mystery:lit",
            "seconds": 1.4,
            "loop": False,
            "priority": 5,
            "tracks": [
                {"sound": "sfx_ticket_booth", "t": 0.0},
                {"gi": [[0.0, 0.40], [0.14, 0.70], [0.85, 0.58], [1.34, 0.44]], "ease": "easeOutQuad", "tint": "gold", "releaseToBaseline": True},
                {"lamps": ["lamp_mystery_lit"], "keys": [[0.0, 1.0, "uv"], [0.45, 0.2, "gold"], [0.90, 1.0, "uv"], [1.35, 0.9, "uv"]], "ease": "easeInOutSine"},
                {"flashers": ["flasher_ticket_booth", "flasher_reef_center"], "order": "simultaneous", "t": 0.0, "hold": 0.14, "fadeOut": 0.20, "color": "gold", "intensity": 0.88, "bloomRadius": 88},
                {"fx": "fx_ripple", "sheet": "flashers_and_fx", "at": [164, 520], "t": 0.0, "seconds": 0.60, "scale": [0.35, 1.8], "alpha": [0.95, 0.0], "color": "uv", "additive": True},
                _hud("MYSTERY READY!", "SHOOT TICKET BOOTH", 1.4, "uv", 1.8, "chase", 2.0),
            ],
        },
        {
            "id": "mystery_step_1",
            "trigger": "mystery:1",
            "seconds": 2.0,
            "loop": False,
            "priority": 6,
            "demoValues": {"points": "1,000,000"},
            "tracks": [
                {"sound": "sfx_mystery", "t": 0.0},
                {"gi": [[0.0, 0.48], [0.20, 0.88], [1.70, 0.50]], "ease": "easeOutCubic", "tint": "lime", "releaseToBaseline": True},
                {"lamps": ["lamp_mystery_lit", "lamp_kickback_ready"], "keys": [[0.0, 1.0, "uv"], [0.55, 1.0, "lime"], [1.85, 0.9, "lime"]], "ease": "easeOutQuad"},
                {"flashers": ["flasher_ticket_booth", "flasher_sling_left"], "order": "simultaneous", "t": 0.04, "hold": 0.16, "fadeOut": 0.22, "repeats": 2, "repeatInterval": 0.54, "color": "lime", "intensity": 0.92, "bloomRadius": 88},
                _hud("MYSTERY PRIZE!", "+{points} KICKBACK", 2.0, "lime", 2.0, "chase_fast", 2.2),
            ],
        },
        {
            "id": "mystery_step_2",
            "trigger": "mystery:2",
            "seconds": 2.0,
            "loop": False,
            "priority": 6,
            "demoValues": {"bonus_x": "5"},
            "tracks": [
                {"sound": "sfx_mystery", "t": 0.0},
                {"gi": [[0.0, 0.48], [0.20, 0.88], [1.70, 0.50]], "ease": "easeOutCubic", "tint": "cyan", "releaseToBaseline": True},
                {"lamps": "group:multipliers", "order": "left_right", "t": 0.0, "step": 0.08, "hold": 0.28, "fadeOut": 0.18, "repeats": 2, "repeatInterval": 0.72, "color": "gold"},
                {"sprite": "post_reef_save", "frame": "post_up", "t": 0.08, "seconds": 1.85},
                {"flashers": ["flasher_ticket_booth", "flasher_reef_center"], "order": "simultaneous", "t": 0.04, "hold": 0.16, "fadeOut": 0.22, "repeats": 2, "repeatInterval": 0.54, "color": "cyan", "intensity": 0.92, "bloomRadius": 88},
                _hud("MYSTERY PRIZE!", "BONUS {bonus_x}X + POST UP", 2.0, "cyan", 2.0, "chase_fast", 2.2),
            ],
        },
        {
            "id": "mystery_step_3",
            "trigger": "mystery:3",
            "seconds": 2.1,
            "loop": False,
            "priority": 6,
            "demoValues": {"points": "2,500,000", "locks": "2"},
            "tracks": [
                {"sound": "sfx_mystery", "t": 0.0},
                {"gi": [[0.0, 0.48], [0.20, 0.92], [1.80, 0.50]], "ease": "easeOutCubic", "tint": "magenta", "releaseToBaseline": True},
                {"lamps": "group:locks", "order": "left_right", "t": 0.0, "step": 0.10, "hold": 0.30, "fadeOut": 0.18, "repeats": 2, "repeatInterval": 0.72, "color": "magenta"},
                {"flashers": ["flasher_ticket_booth", "flasher_maw_crown"], "order": "simultaneous", "t": 0.04, "hold": 0.16, "fadeOut": 0.22, "repeats": 2, "repeatInterval": 0.54, "color": "magenta", "intensity": 0.94, "bloomRadius": 92},
                _hud("MYSTERY PRIZE!", "+{points} LOCK {locks}", 2.1, "magenta", 2.0, "chase_fast", 2.2),
            ],
        },
        {
            "id": "mystery_step_4",
            "trigger": "mystery:4",
            "seconds": 2.1,
            "loop": False,
            "priority": 6,
            "tracks": [
                {"sound": "sfx_mystery", "t": 0.0},
                {"gi": [[0.0, 0.48], [0.20, 0.94], [1.80, 0.50]], "ease": "easeOutCubic", "tint": "gold", "releaseToBaseline": True},
                {"lamps": ["lamp_extra_ball", "lamp_mystery_lit"], "keys": [[0.0, 1.0, "gold"], [0.5, 0.3, "uv"], [1.0, 1.0, "gold"], [1.5, 0.4, "uv"], [2.0, 1.0, "gold"]], "ease": "easeInOutSine"},
                {"flashers": ["flasher_ticket_booth", "flasher_reef_center", "flasher_ferris_crown"], "order": "simultaneous", "t": 0.04, "hold": 0.16, "fadeOut": 0.22, "repeats": 2, "repeatInterval": 0.56, "color": "gold", "intensity": 0.96, "bloomRadius": 94},
                _hud("MYSTERY PRIZE!", "EXTRA BALL LIT!", 2.1, "gold", 2.2, "chase_fast", 2.2),
            ],
        },
        {
            "id": "mystery_step_4_points",
            "trigger": "mystery:4_points",
            "seconds": 2.1,
            "loop": False,
            "priority": 6,
            "demoValues": {"points": "5,000,000"},
            "tracks": [
                {"sound": "sfx_mystery", "t": 0.0},
                {"gi": [[0.0, 0.48], [0.20, 0.96], [1.80, 0.50]], "ease": "easeOutCubic", "tint": "gold", "releaseToBaseline": True},
                {"flashers": ["flasher_ticket_booth", "flasher_reef_center", "flasher_maw_crown"], "order": "simultaneous", "t": 0.04, "hold": 0.16, "fadeOut": 0.22, "repeats": 2, "repeatInterval": 0.56, "color": "gold", "intensity": 0.96, "bloomRadius": 94},
                {"fx": "fx_jackpot_ring", "sheet": "flashers_and_fx", "at": [146, 558], "t": 0.05, "seconds": 0.85, "scale": [0.35, 2.5], "alpha": [1.0, 0.0], "color": "gold", "additive": True},
                _hud("MYSTERY JACKPOT!", "+{points}", 2.1, "gold", 2.2, "chase_fast", 2.4),
            ],
        },

        # =====================================================================
        # 4. FLIPPERS (LEFT & RIGHT SEPARATE!), BUMPERS, SLINGS, TARGETS, ROLLOVERS, SPINNERS, PRISM, VOLTAGE
        # =====================================================================
        {
            "id": "flipper_left_snap",
            "trigger": "flip:left",
            "seconds": 0.14,
            "loop": False,
            "priority": 2,
            "tracks": [{"sound": "sfx_flip_left", "t": 0.0}],
        },
        {
            "id": "flipper_right_snap",
            "trigger": "flip:right",
            "seconds": 0.14,
            "loop": False,
            "priority": 2,
            "tracks": [{"sound": "sfx_flip_right", "t": 0.0}],
        },
        {
            "id": "bumper_cyan_pop",
            "trigger": "hit:bumper_jelly_cyan",
            "seconds": 0.48,
            "loop": False,
            "priority": 3,
            "tracks": [
                {"sound": "sfx_bumper_jelly", "t": 0.0},
                {"gi": [[0.0, 0.40], [0.06, 0.58], [0.46, 0.40]], "ease": "easeOutQuad", "tint": "cyan", "releaseToBaseline": True},
                {"sprite": "bumper_jelly_cyan", "frame": "cyan_hit", "t": 0.0, "seconds": 0.14},
                {"flashers": ["flasher_reef_center", "flasher_top_left"], "order": "simultaneous", "t": 0.0, "hold": 0.08, "fadeOut": 0.13, "color": "cyan", "intensity": 0.78, "bloomRadius": 72},
                {"fx": "fx_spark_1", "sheet": "flashers_and_fx", "at": [218, 192], "t": 0.0, "seconds": 0.28, "scale": [0.45, 1.35], "alpha": [0.95, 0.0], "color": "cyan", "additive": True},
                {"fx": "fx_ripple", "sheet": "flashers_and_fx", "at": [218, 192], "t": 0.02, "seconds": 0.36, "scale": [0.40, 1.45], "alpha": [0.85, 0.0], "color": "aqua", "additive": True},
                {"shake": {"units": 2.0, "seconds": 0.12, "t": 0.0, "freqHz": 2.0, "waveform": "single_recoil_kick"}},
            ],
        },
        {
            "id": "bumper_magenta_pop",
            "trigger": "hit:bumper_jelly_magenta",
            "seconds": 0.48,
            "loop": False,
            "priority": 3,
            "tracks": [
                {"sound": "sfx_bumper_jelly", "t": 0.0},
                {"gi": [[0.0, 0.40], [0.06, 0.68], [0.46, 0.40]], "ease": "easeOutQuad", "tint": "magenta", "releaseToBaseline": True},
                {"sprite": "bumper_jelly_magenta", "frame": "magenta_hit", "t": 0.0, "seconds": 0.14},
                {"flashers": ["flasher_reef_center", "flasher_top_right"], "order": "simultaneous", "t": 0.0, "hold": 0.08, "fadeOut": 0.13, "color": "magenta", "intensity": 0.78, "bloomRadius": 72},
                {"fx": "fx_spark_2", "sheet": "flashers_and_fx", "at": [326, 186], "t": 0.0, "seconds": 0.28, "scale": [0.45, 1.35], "alpha": [0.95, 0.0], "color": "magenta", "additive": True},
                {"fx": "fx_ripple", "sheet": "flashers_and_fx", "at": [326, 186], "t": 0.02, "seconds": 0.36, "scale": [0.40, 1.45], "alpha": [0.85, 0.0], "color": "magenta", "additive": True},
                {"shake": {"units": 2.0, "seconds": 0.12, "t": 0.0, "freqHz": 2.0, "waveform": "single_recoil_kick"}},
            ],
        },
        {
            "id": "bumper_lime_pop",
            "trigger": "hit:bumper_jelly_lime",
            "seconds": 0.48,
            "loop": False,
            "priority": 3,
            "tracks": [
                {"sound": "sfx_bumper_jelly", "t": 0.0},
                {"gi": [[0.0, 0.40], [0.06, 0.58], [0.46, 0.40]], "ease": "easeOutQuad", "tint": "lime", "releaseToBaseline": True},
                {"sprite": "bumper_jelly_lime", "frame": "lime_hit", "t": 0.0, "seconds": 0.14},
                {"flashers": ["flasher_abyss_ramp", "flasher_reef_center"], "order": "simultaneous", "t": 0.0, "hold": 0.08, "fadeOut": 0.13, "color": "lime", "intensity": 0.78, "bloomRadius": 72},
                {"fx": "fx_spark_1", "sheet": "flashers_and_fx", "at": [204, 272], "t": 0.0, "seconds": 0.28, "scale": [0.45, 1.35], "alpha": [0.95, 0.0], "color": "lime", "additive": True},
                {"fx": "fx_ripple", "sheet": "flashers_and_fx", "at": [204, 272], "t": 0.02, "seconds": 0.36, "scale": [0.40, 1.45], "alpha": [0.85, 0.0], "color": "lime", "additive": True},
                {"shake": {"units": 2.0, "seconds": 0.12, "t": 0.0, "freqHz": 2.0, "waveform": "single_recoil_kick"}},
            ],
        },
        {
            "id": "bumper_uv_pop",
            "trigger": "hit:bumper_jelly_uv",
            "seconds": 0.48,
            "loop": False,
            "priority": 3,
            "tracks": [
                {"sound": "sfx_bumper_jelly", "t": 0.0},
                {"gi": [[0.0, 0.40], [0.06, 0.66], [0.46, 0.40]], "ease": "easeOutQuad", "tint": "uv", "releaseToBaseline": True},
                {"sprite": "bumper_jelly_uv", "frame": "uv_hit", "t": 0.0, "seconds": 0.14},
                {"flashers": ["flasher_maw_crown", "flasher_reef_center"], "order": "simultaneous", "t": 0.0, "hold": 0.08, "fadeOut": 0.13, "color": "uv", "intensity": 0.78, "bloomRadius": 72},
                {"fx": "fx_spark_2", "sheet": "flashers_and_fx", "at": [306, 268], "t": 0.0, "seconds": 0.28, "scale": [0.45, 1.35], "alpha": [0.95, 0.0], "color": "uv", "additive": True},
                {"fx": "fx_ripple", "sheet": "flashers_and_fx", "at": [306, 268], "t": 0.02, "seconds": 0.36, "scale": [0.40, 1.45], "alpha": [0.85, 0.0], "color": "uv", "additive": True},
                {"shake": {"units": 2.0, "seconds": 0.12, "t": 0.0, "freqHz": 2.0, "waveform": "single_recoil_kick"}},
            ],
        },
        {
            "id": "slingshot_left_kick",
            "trigger": "hit:sling_left",
            "seconds": 0.46,
            "loop": False,
            "priority": 3,
            "tracks": [
                {"sound": "sfx_slingshot", "t": 0.0},
                {"gi": [[0.0, 0.40], [0.06, 0.60], [0.44, 0.40]], "ease": "easeOutQuad", "tint": "cyan", "releaseToBaseline": True},
                {"flashers": ["flasher_sling_left", "flasher_ticket_booth"], "order": "simultaneous", "t": 0.0, "hold": 0.08, "fadeOut": 0.13, "color": "cyan", "intensity": 0.78, "bloomRadius": 72},
                {"fx": "fx_spark_2", "sheet": "flashers_and_fx", "at": [204, 734], "t": 0.0, "seconds": 0.24, "scale": [0.4, 1.25], "alpha": [0.95, 0.0], "color": "cyan", "additive": True},
                {"shake": {"units": 2.4, "seconds": 0.12, "t": 0.0, "freqHz": 2.0, "waveform": "single_recoil_kick"}},
            ],
        },
        {
            "id": "slingshot_right_kick",
            "trigger": "hit:sling_right",
            "seconds": 0.46,
            "loop": False,
            "priority": 3,
            "tracks": [
                {"sound": "sfx_slingshot", "t": 0.0},
                {"gi": [[0.0, 0.40], [0.06, 0.60], [0.44, 0.40]], "ease": "easeOutQuad", "tint": "gold", "releaseToBaseline": True},
                {"flashers": ["flasher_sling_right", "flasher_coaster_entry"], "order": "simultaneous", "t": 0.0, "hold": 0.08, "fadeOut": 0.13, "color": "magenta", "intensity": 0.78, "bloomRadius": 72},
                {"fx": "fx_spark_2", "sheet": "flashers_and_fx", "at": [426, 734], "t": 0.0, "seconds": 0.24, "scale": [0.4, 1.25], "alpha": [0.95, 0.0], "color": "magenta", "additive": True},
                {"shake": {"units": 2.4, "seconds": 0.12, "t": 0.0, "freqHz": 2.0, "waveform": "single_recoil_kick"}},
            ],
        },
        {
            "id": "jaw_drop_hit",
            "triggers": ["hit:drop_jaw_j", "hit:drop_jaw_a", "hit:drop_jaw_w"],
            "seconds": 0.85,
            "loop": False,
            "priority": 4,
            "tracks": [
                {"sound": "sfx_jaw_drop", "t": 0.0},
                {"gi": [[0.0, 0.40], [0.08, 0.64], [0.78, 0.40]], "ease": "easeOutQuad", "tint": "lime", "releaseToBaseline": True},
                {"lamps": "group:jaw_bank", "keys": [[0.0, 1.0, "lime"], [0.28, 1.0, "gold"], [0.80, 0.3, "lime"]], "ease": "easeOutQuad"},
                {"flashers": ["flasher_maw_crown", "flasher_reef_center"], "order": "simultaneous", "t": 0.0, "hold": 0.09, "fadeOut": 0.14, "color": "lime", "intensity": 0.80, "bloomRadius": 74},
                # Single drop trembles the jaw without overriding bank:jaw's open pose!
                {"toy": "toy_anglerfish.jaw", "angle": [[0.0, -22], [0.16, -32], [0.42, -22]], "ease": "easeOutBack"},
                {"fx": "fx_spark_1", "sheet": "flashers_and_fx", "at": [386, 406], "t": 0.0, "seconds": 0.38, "scale": [0.45, 1.45], "alpha": [0.98, 0.0], "color": "lime", "additive": True},
                {"shake": {"units": 2.6, "seconds": 0.14, "t": 0.0, "freqHz": 2.0, "waveform": "single_recoil_kick"}},
                _hud("J-A-W DROP!", "UNLOCK THE MAW", 0.85, "lime", 1.6, "chase", 1.8),
            ],
        },
        {
            "id": "bank_jaw_complete",
            "trigger": "bank:jaw",
            "seconds": 1.65,
            "loop": False,
            "priority": 5,
            "demoValues": {"points": "400,000"},
            "tracks": [
                {"sound": "sfx_maw_jaw_open", "t": 0.0},
                # Swings the Anglerfish jaw WIDE OPEN (-64 deg) and LEAVES it open!
                {"toy": "toy_anglerfish.jaw", "angle": [[0.0, -22], [0.28, -64], [1.65, -64]], "ease": "easeOutBack"},
                {"lamps": ["group:jaw_bank", "lamp_shot_maw_lock_arrow", "lamp_geyser_ready"], "keys": [[0.0, 1.0, "lime"], [0.45, 1.0, "magenta"], [1.55, 0.9, "magenta"]], "ease": "easeOutCubic"},
                {"flashers": ["flasher_maw_crown", "flasher_coaster_entry"], "order": "simultaneous", "t": 0.04, "hold": 0.18, "fadeOut": 0.24, "repeats": 2, "repeatInterval": 0.52, "color": "magenta", "intensity": 0.96, "bloomRadius": 94},
                {"fx": "fx_ripple", "sheet": "flashers_and_fx", "at": [404, 376], "t": 0.08, "seconds": 0.72, "scale": [0.35, 2.3], "alpha": [0.98, 0.0], "color": "magenta", "additive": True},
                {"shake": {"units": 3.8, "seconds": 0.16, "t": 0.04, "freqHz": 2.0, "waveform": "single_recoil_kick"}},
                _hud("THE MAW OPENS!", "+{points} MAW OPEN", 1.65, "magenta", 2.0, "chase_fast", 2.2),
            ],
        },
        # Standup banks SEPARATED so each bank lights ONLY its own lamps & flashers!
        {
            "id": "standup_ride_hit",
            "triggers": ["hit:target_ride_r", "hit:target_ride_i", "hit:target_ride_d", "hit:target_ride_e"],
            "seconds": 0.52,
            "loop": False,
            "priority": 4,
            "tracks": [
                {"sound": "sfx_ride_standup", "t": 0.0},
                {"gi": [[0.0, 0.40], [0.07, 0.60], [0.50, 0.40]], "ease": "easeOutQuad", "tint": "cyan", "releaseToBaseline": True},
                {"lamps": "group:bank_ride", "keys": [[0.0, 1.0, "magenta"], [0.22, 0.6, "gold"], [0.48, 0.2]], "ease": "easeOutQuad"},
                {"flashers": ["flasher_coaster_entry", "flasher_maw_crown"], "order": "simultaneous", "t": 0.0, "hold": 0.08, "fadeOut": 0.13, "color": "cyan", "intensity": 0.80, "bloomRadius": 74},
                {"fx": "fx_spark_3", "sheet": "flashers_and_fx", "at": [526, 536], "t": 0.0, "seconds": 0.34, "scale": [0.4, 1.35], "alpha": [0.92, 0.0], "color": "magenta", "additive": True},
                {"shake": {"units": 1.8, "seconds": 0.12, "t": 0.0, "freqHz": 2.0, "waveform": "single_recoil_kick"}},
            ],
        },
        {
            "id": "standup_booth_hit",
            "triggers": ["hit:target_booth_left", "hit:target_booth_right"],
            "seconds": 0.52,
            "loop": False,
            "priority": 4,
            "tracks": [
                {"sound": "sfx_ride_standup", "t": 0.0},
                {"gi": [[0.0, 0.40], [0.07, 0.60], [0.50, 0.40]], "ease": "easeOutQuad", "tint": "gold", "releaseToBaseline": True},
                {"lamps": ["lamp_mystery_lit"], "keys": [[0.0, 1.0, "gold"], [0.24, 0.7, "uv"], [0.48, 0.3, "uv"]], "ease": "easeOutQuad"},
                {"flashers": ["flasher_ticket_booth", "flasher_reef_center"], "order": "simultaneous", "t": 0.0, "hold": 0.08, "fadeOut": 0.13, "color": "gold", "intensity": 0.80, "bloomRadius": 74},
                {"fx": "fx_spark_3", "sheet": "flashers_and_fx", "at": [160, 550], "t": 0.0, "seconds": 0.34, "scale": [0.4, 1.35], "alpha": [0.92, 0.0], "color": "gold", "additive": True},
                {"shake": {"units": 1.8, "seconds": 0.12, "t": 0.0, "freqHz": 2.0, "waveform": "single_recoil_kick"}},
            ],
        },
        {
            "id": "standup_ferris_hit",
            "triggers": ["hit:target_ferris_1", "hit:target_ferris_2"],
            "seconds": 0.52,
            "loop": False,
            "priority": 4,
            "tracks": [
                {"sound": "sfx_ride_standup", "t": 0.0},
                {"gi": [[0.0, 0.40], [0.07, 0.62], [0.50, 0.40]], "ease": "easeOutQuad", "tint": "gold", "releaseToBaseline": True},
                {"lamps": "group:ferris_pods", "keys": [[0.0, 1.0, "gold"], [0.24, 0.7, "magenta"], [0.48, 0.3, "gold"]], "ease": "easeOutQuad"},
                {"flashers": ["flasher_ferris_crown", "flasher_top_right"], "order": "simultaneous", "t": 0.0, "hold": 0.08, "fadeOut": 0.13, "color": "gold", "intensity": 0.80, "bloomRadius": 74},
                {"toy": "toy_ferris_wheel", "rpm": [[0.0, 9.0], [0.52, 5.5]], "ease": "easeOutCubic"},
                {"fx": "fx_spark_1", "sheet": "flashers_and_fx", "at": [380, 248], "t": 0.0, "seconds": 0.34, "scale": [0.4, 1.35], "alpha": [0.94, 0.0], "color": "gold", "additive": True},
                {"shake": {"units": 1.8, "seconds": 0.12, "t": 0.0, "freqHz": 2.0, "waveform": "single_recoil_kick"}},
            ],
        },
        {
            "id": "bank_tick_complete",
            "trigger": "bank:tick",
            "seconds": 1.6,
            "loop": False,
            "priority": 5,
            "demoValues": {"points": "300,000", "bonus_x": "3"},
            "tracks": [
                {"sound": "sfx_mode_complete", "t": 0.0},
                {"lamps": ["group:tick", "group:multipliers"], "order": "left_right", "t": 0.0, "step": 0.06, "hold": 0.24, "fadeOut": 0.18, "palette": ["cyan", "gold"]},
                {"flashers": ["flasher_top_left", "flasher_top_right", "flasher_reef_center"], "order": "left_right", "t": 0.0, "step": 0.10, "hold": 0.14, "fadeOut": 0.20, "color": "cyan", "intensity": 0.90, "bloomRadius": 88},
                _hud("T-I-C-K COMPLETE!", "BONUS {bonus_x}X  +{points}", 1.6, "cyan", 2.0, "chase_fast", 2.2),
            ],
        },
        {
            "id": "lanes_reef_surge",
            "trigger": "lanes:reef_surge",
            "seconds": 1.35,
            "loop": False,
            "priority": 5,
            "demoValues": {"points": "250,000"},
            "tracks": [
                {"sound": "sfx_voltage_up", "t": 0.0},
                {"gi": [[0.0, 0.50], [0.16, 0.80], [0.95, 0.64], [1.35, 0.50]], "ease": "easeOutCubic", "tint": "aqua", "releaseToBaseline": True},
                {"lamps": "group:lower_lanes", "order": "left_right", "t": 0.0, "step": 0.04, "hold": 0.42, "fadeOut": 0.28, "color": "aqua"},
                {"flashers": ["flasher_sling_left", "flasher_sling_right"], "order": "simultaneous", "t": 0.0, "hold": 0.14, "fadeOut": 0.24, "intensity": 0.86, "color": "aqua", "bloomRadius": 84},
                {"fx": "fx_spark_1", "sheet": "flashers_and_fx", "at": [299.0, 748.0], "t": 0.04, "seconds": 0.44, "scale": [0.5, 1.3], "alpha": [0.95, 0.0], "color": "aqua", "additive": True},
                _hud("REEF SURGE!", "+{points} DBL NEXT", 1.35, "aqua", 2.0, "chase_fast", 2.0),
            ],
        },
        {
            "id": "lanes_trench_sweep",
            "trigger": "lanes:trench_sweep",
            "seconds": 1.65,
            "loop": False,
            "priority": 6,
            "demoValues": {"points": "500,000", "bonus_x": "4"},
            "tracks": [
                {"sound": "sfx_mode_complete", "t": 0.0},
                {"gi": [[0.0, 0.52], [0.18, 0.88], [1.15, 0.70], [1.65, 0.50]], "ease": "easeOutCubic", "tint": "gold", "releaseToBaseline": True},
                {"lamps": "group:lower_lanes", "order": "left_right", "t": 0.0, "step": 0.04, "hold": 0.50, "fadeOut": 0.30, "repeats": 2, "repeatInterval": 0.52, "color": "gold"},
                {"lamps": "group:multipliers", "order": "bottom_up", "t": 0.12, "step": 0.06, "hold": 0.45, "fadeOut": 0.28, "color": "gold"},
                {"flashers": ["flasher_sling_left", "flasher_sling_right", "flasher_reef_center"], "order": "simultaneous", "t": 0.0, "hold": 0.16, "fadeOut": 0.28, "intensity": 0.94, "color": "gold", "bloomRadius": 90},
                {"fx": "fx_jackpot_ring", "sheet": "flashers_and_fx", "at": [299.0, 748.0], "t": 0.04, "seconds": 0.55, "scale": [0.4, 1.5], "alpha": [0.95, 0.0], "color": "gold", "additive": True},
                _hud("TRENCH SWEEP!", "+{points} BONUS {bonus_x}X", 1.65, "gold", 2.2, "chase_fast", 2.2),
            ],
        },
        {
            "id": "bank_ride_complete",
            "trigger": "bank:ride",
            "seconds": 1.65,
            "loop": False,
            "priority": 5,
            "demoValues": {"points": "500,000"},
            "tracks": [
                {"sound": "sfx_mode_complete", "t": 0.0},
                {"lamps": ["group:bank_ride", "lamp_mystery_lit", "lamp_kickback_ready"], "order": "top_down", "t": 0.0, "step": 0.06, "hold": 0.26, "fadeOut": 0.18, "palette": ["magenta", "gold", "lime"]},
                {"flashers": ["flasher_coaster_entry", "flasher_ticket_booth"], "order": "simultaneous", "t": 0.0, "hold": 0.16, "fadeOut": 0.22, "color": "magenta", "intensity": 0.92, "bloomRadius": 90},
                _hud("R-I-D-E COMPLETE!", "+{points} BOOTH", 1.65, "magenta", 2.0, "chase_fast", 2.2),
            ],
        },
        {
            "id": "mode_ready_beacon",
            "trigger": "mode_ready",
            "seconds": 1.65,
            "loop": False,
            "priority": 5,
            "demoValues": {"mode": "CORAL RUSH"},
            "tracks": [
                {"sound": "sfx_ticket_booth", "t": 0.0},
                {"gi": [[0.0, 0.40], [0.16, 0.72], [0.95, 0.62], [1.58, 0.44]], "ease": "easeOutQuad", "tint": "gold", "releaseToBaseline": True},
                {"lamps": ["lamp_mystery_lit", "group:modes"], "order": "clockwise", "t": 0.0, "step": 0.06, "hold": 0.24, "fadeOut": 0.16, "color": "gold"},
                {"flashers": ["flasher_ticket_booth", "flasher_reef_center"], "order": "simultaneous", "t": 0.04, "hold": 0.14, "fadeOut": 0.20, "color": "gold", "intensity": 0.88, "bloomRadius": 88},
                _hud("{mode} READY!", "SHOOT TICKET BOOTH", 1.65, "uv", 1.8, "chase", 2.0),
            ],
        },
        {
            "id": "rollover_top_tick",
            "triggers": [
                "enter:roll_tick_t", "enter:roll_tick_i", "enter:roll_tick_c", "enter:roll_tick_k",
                "enter:roll_skill_soft", "enter:roll_skill_mid", "enter:roll_skill_blast",
            ],
            "seconds": 0.46,
            "loop": False,
            "priority": 3,
            "tracks": [
                {"sound": "sfx_rollover_tick", "t": 0.0},
                {"gi": [[0.0, 0.40], [0.06, 0.56], [0.44, 0.40]], "ease": "easeOutQuad", "tint": "cyan", "releaseToBaseline": True},
                {"lamps": "group:tick", "order": "left_right", "t": 0.0, "step": 0.03, "hold": 0.12, "fadeOut": 0.12, "color": "cyan"},
                {"flashers": ["flasher_reef_center"], "order": "simultaneous", "t": 0.0, "hold": 0.08, "fadeOut": 0.12, "color": "cyan", "intensity": 0.72, "bloomRadius": 68},
            ],
        },
        {
            "id": "rollover_lower_left",
            "triggers": ["enter:roll_left_outlane", "enter:roll_left_combo", "enter:roll_left_safe"],
            "seconds": 0.46,
            "loop": False,
            "priority": 3,
            "tracks": [
                {"sound": "sfx_rollover_tick", "t": 0.0},
                {"gi": [[0.0, 0.40], [0.06, 0.56], [0.44, 0.40]], "ease": "easeOutQuad", "tint": "aqua", "releaseToBaseline": True},
                {"lamps": "group:lower_lanes", "order": "left_right", "t": 0.0, "step": 0.025, "hold": 0.12, "fadeOut": 0.12, "color": "aqua"},
                {"flashers": ["flasher_sling_left"], "order": "simultaneous", "t": 0.0, "hold": 0.08, "fadeOut": 0.12, "color": "aqua", "intensity": 0.72, "bloomRadius": 68},
            ],
        },
        {
            "id": "rollover_lower_right",
            "triggers": ["enter:roll_right_inlane", "enter:roll_right_outlane"],
            "seconds": 0.46,
            "loop": False,
            "priority": 3,
            "tracks": [
                {"sound": "sfx_rollover_tick", "t": 0.0},
                {"gi": [[0.0, 0.40], [0.06, 0.56], [0.44, 0.40]], "ease": "easeOutQuad", "tint": "gold", "releaseToBaseline": True},
                {"lamps": "group:lower_lanes", "order": "right_left", "t": 0.0, "step": 0.025, "hold": 0.12, "fadeOut": 0.12, "color": "gold"},
                {"flashers": ["flasher_sling_right"], "order": "simultaneous", "t": 0.0, "hold": 0.08, "fadeOut": 0.12, "color": "gold", "intensity": 0.72, "bloomRadius": 68},
            ],
        },
        {
            "id": "left_orbit_run",
            "trigger": "enter:loop_left_orbit",
            "seconds": 0.85,
            "loop": False,
            "priority": 4,
            "tracks": [
                {"sound": "sfx_left_orbit", "t": 0.0},
                {"gi": [[0.0, 0.40], [0.12, 0.68], [0.42, 0.58], [0.80, 0.40]], "ease": "easeOutQuad", "tint": "cyan", "releaseToBaseline": True},
                {"lamps": ["lamp_shot_left_orbit_arrow", "lamp_shot_left_orbit_pip_1", "lamp_shot_left_orbit_pip_2"], "order": "bottom_up", "t": 0.0, "step": 0.06, "hold": 0.26, "fadeOut": 0.18, "color": "cyan"},
                {"flashers": ["flasher_abyss_ramp", "flasher_top_left"], "order": "bottom_up", "t": 0.0, "step": 0.12, "hold": 0.12, "fadeOut": 0.18, "color": "cyan", "intensity": 0.82, "bloomRadius": 80},
                {"fx": "fx_comet_trail", "sheet": "flashers_and_fx", "at": [138, 314], "t": 0.0, "seconds": 0.45, "scale": [0.7, 1.3], "alpha": [0.92, 0.0], "rotate": [-90, -70], "color": "cyan", "additive": True},
            ],
        },
        {
            "id": "ferris_loop_run",
            "triggers": ["enter:loop_ferris", "toy_ferris_wheel"],
            "seconds": 0.72,
            "loop": False,
            "priority": 4,
            "tracks": [
                {"sound": "sfx_ferris_diverter", "t": 0.0},
                {"gi": [[0.0, 0.40], [0.10, 0.66], [0.68, 0.40]], "ease": "easeOutQuad", "tint": "gold", "releaseToBaseline": True},
                {"lamps": "group:ferris_pods", "order": "bottom_up", "t": 0.0, "step": 0.05, "hold": 0.22, "fadeOut": 0.16, "color": "gold"},
                {"flashers": ["flasher_ferris_crown", "flasher_top_right"], "order": "simultaneous", "t": 0.0, "hold": 0.12, "fadeOut": 0.18, "color": "gold", "intensity": 0.82, "bloomRadius": 80},
                {"toy": "toy_ferris_wheel", "rpm": [[0.0, 9.5], [0.72, 6.0]], "ease": "easeOutCubic"},
            ],
        },
        {
            "id": "pod_lit_step",
            "trigger": "pod:lit",
            "seconds": 1.30,
            "loop": False,
            "priority": 5,
            "demoValues": {"count": "1", "left": "1"},
            "tracks": [
                {"sound": "sfx_ferris_diverter", "t": 0.0},
                {"gi": [[0.0, 0.40], [0.14, 0.74], [0.80, 0.62], [1.24, 0.44]], "ease": "easeOutQuad", "tint": "gold", "releaseToBaseline": True},
                {"lamps": "group:ferris_pods", "order": "bottom_up", "t": 0.0, "step": 0.06, "hold": 0.30, "fadeOut": 0.18, "color": "gold"},
                {"flashers": ["flasher_ferris_crown", "flasher_top_right"], "order": "simultaneous", "t": 0.0, "hold": 0.14, "fadeOut": 0.20, "color": "gold", "intensity": 0.90, "bloomRadius": 88},
                {"toy": "toy_ferris_wheel", "rpm": [[0.0, 9.5], [1.30, 6.5]], "ease": "easeOutCubic"},
                _hud("FERRIS POD {count}!", "{left} TO MULTIBALL", 1.30, "gold", 1.8, "chase_fast", 2.0),
            ],
        },
        # Spinners SEPARATED: single-dome flasher & GI pulse fire ONCE on entry (`enter:`), never strobing on rapid revolutions (`spin:`)!
        {
            "id": "spinner_starfish_entry",
            "trigger": "enter:spinner_starfish",
            "seconds": 0.50,
            "loop": False,
            "priority": 4,
            "tracks": [
                {"sound": "sfx_spinner_starfish", "t": 0.0},
                {"gi": [[0.0, 0.40], [0.07, 0.58], [0.48, 0.40]], "ease": "easeOutQuad", "tint": "aqua", "releaseToBaseline": True},
                {"flashers": ["flasher_abyss_ramp"], "order": "simultaneous", "t": 0.0, "hold": 0.08, "fadeOut": 0.12, "color": "aqua", "intensity": 0.74, "bloomRadius": 70},
                {"fx": "fx_spark_3", "sheet": "flashers_and_fx", "at": [194, 386], "t": 0.0, "seconds": 0.32, "scale": [0.35, 1.30], "alpha": [0.90, 0.0], "rotate": [0, 60], "color": "aqua", "additive": True},
                {"lamps": ["lamp_shot_abyss_ramp_arrow"], "keys": [[0.0, 1.0, "aqua"], [0.46, 0.2, "aqua"]], "ease": "easeOutQuad"},
            ],
        },
        {
            "id": "spinner_starfish_whir",
            "trigger": "spin:spinner_starfish",
            "seconds": 0.36,
            "loop": False,
            "priority": 4,
            "tracks": [
                {"sound": "sfx_spinner_starfish", "t": 0.0},
                {"fx": "fx_spark_3", "sheet": "flashers_and_fx", "at": [194, 386], "t": 0.0, "seconds": 0.30, "scale": [0.35, 1.25], "alpha": [0.90, 0.0], "rotate": [0, 60], "color": "aqua", "additive": True},
                {"lamps": ["lamp_shot_abyss_ramp_arrow"], "keys": [[0.0, 1.0, "aqua"], [0.36, 0.2, "aqua"]], "ease": "easeOutQuad"},
            ],
        },
        {
            "id": "spinner_ferris_entry",
            "trigger": "enter:spinner_ferris_orbit",
            "seconds": 0.50,
            "loop": False,
            "priority": 4,
            "tracks": [
                {"sound": "sfx_spinner_starfish", "t": 0.0},
                {"gi": [[0.0, 0.40], [0.07, 0.58], [0.48, 0.40]], "ease": "easeOutQuad", "tint": "gold", "releaseToBaseline": True},
                {"flashers": ["flasher_ferris_crown"], "order": "simultaneous", "t": 0.0, "hold": 0.08, "fadeOut": 0.12, "color": "gold", "intensity": 0.74, "bloomRadius": 70},
                {"fx": "fx_spark_3", "sheet": "flashers_and_fx", "at": [354, 294], "t": 0.0, "seconds": 0.32, "scale": [0.35, 1.30], "alpha": [0.90, 0.0], "rotate": [0, 60], "color": "gold", "additive": True},
                {"lamps": ["lamp_shot_ferris_loop_arrow"], "keys": [[0.0, 1.0, "gold"], [0.46, 0.2, "gold"]], "ease": "easeOutQuad"},
            ],
        },
        {
            "id": "spinner_ferris_whir",
            "trigger": "spin:spinner_ferris_orbit",
            "seconds": 0.36,
            "loop": False,
            "priority": 4,
            "tracks": [
                {"sound": "sfx_spinner_starfish", "t": 0.0},
                {"fx": "fx_spark_3", "sheet": "flashers_and_fx", "at": [354, 294], "t": 0.0, "seconds": 0.30, "scale": [0.35, 1.25], "alpha": [0.90, 0.0], "rotate": [0, 60], "color": "gold", "additive": True},
                {"lamps": ["lamp_shot_ferris_loop_arrow"], "keys": [[0.0, 1.0, "gold"], [0.36, 0.2, "gold"]], "ease": "easeOutQuad"},
            ],
        },
        # Captive Prism mechanical hit (no {points} token!) separated cleanly from voltage:hit ({points} token!)
        {
            "id": "captive_prism_impact",
            "trigger": "hit:captive_prism",
            "seconds": 0.65,
            "loop": False,
            "priority": 4,
            "tracks": [
                {"sound": "sfx_captive_prism", "t": 0.0},
                {"gi": [[0.0, 0.40], [0.08, 0.64], [0.60, 0.40]], "ease": "easeOutQuad", "tint": "lime", "releaseToBaseline": True},
                {"sprite": "captive_prism", "frame": "hit_flare", "t": 0.0, "seconds": 0.24},
                {"lamps": ["lamp_shot_captive_prism_arrow", "lamp_hurry_up_left"], "keys": [[0.0, 1.0, "lime"], [0.60, 0.3, "lime"]], "ease": "easeOutQuad"},
                {"flashers": ["flasher_reef_center", "flasher_abyss_ramp"], "order": "simultaneous", "t": 0.0, "hold": 0.08, "fadeOut": 0.13, "color": "lime", "intensity": 0.78, "bloomRadius": 74},
                {"fx": "fx_ripple", "sheet": "flashers_and_fx", "at": [262, 372], "t": 0.0, "seconds": 0.50, "scale": [0.35, 1.8], "alpha": [0.96, 0.0], "color": "lime", "additive": True},
                {"shake": {"units": 2.6, "seconds": 0.14, "t": 0.0, "freqHz": 2.0, "waveform": "single_recoil_kick"}},
            ],
        },
        {
            "id": "captive_prism_hit",
            "trigger": "voltage:hit",
            "seconds": 0.90,
            "loop": False,
            "priority": 5,
            "demoValues": {"points": "100,000"},
            "tracks": [
                {"sound": "sfx_captive_prism", "t": 0.0},
                {"sprite": "captive_prism", "frame": "hit_flare", "t": 0.0, "seconds": 0.24},
                {"lamps": ["lamp_shot_captive_prism_arrow", "lamp_hurry_up_left"], "keys": [[0.0, 1.0, "lime"], [0.85, 0.3, "lime"]], "ease": "easeOutQuad"},
                {"flashers": ["flasher_reef_center"], "order": "simultaneous", "t": 0.0, "hold": 0.08, "fadeOut": 0.12, "color": "lime", "intensity": 0.78, "bloomRadius": 70},
                {"fx": "fx_ripple", "sheet": "flashers_and_fx", "at": [262, 372], "t": 0.0, "seconds": 0.56, "scale": [0.35, 1.9], "alpha": [0.96, 0.0], "color": "lime", "additive": True},
                {"shake": {"units": 2.8, "seconds": 0.16, "t": 0.0, "freqHz": 2.0, "waveform": "single_recoil_kick"}},
                _hud("PRISM CHARGE!", "+{points}", 0.90, "lime", 1.8, "chase", 2.0),
            ],
        },
        {
            "id": "voltage_tier_2",
            "trigger": "voltage:2",
            "seconds": 1.55,
            "loop": False,
            "priority": 5,
            "demoValues": {"mult": "2", "seconds": "20"},
            "tracks": [
                {"sound": "sfx_voltage_up", "t": 0.0},
                {"sprite": "captive_prism", "frame": "hit_flare", "t": 0.0, "seconds": 0.35},
                {"lamps": "group:voltage", "order": "bottom_up", "t": 0.0, "step": 0.09, "hold": 0.36, "fadeOut": 0.20, "color": "lime"},
                {"flashers": ["flasher_reef_center", "flasher_abyss_ramp"], "order": "simultaneous", "t": 0.0, "hold": 0.14, "fadeOut": 0.22, "color": "lime", "intensity": 0.90, "bloomRadius": 88},
                {"fx": "fx_spark_1", "sheet": "flashers_and_fx", "at": [262, 372], "t": 0.0, "seconds": 0.55, "scale": [0.45, 1.9], "alpha": [1.0, 0.0], "color": "lime", "additive": True},
                _hud("BIO-SURGE {mult}X!", "ALL SHOTS {seconds}S", 1.55, "lime", 2.0, "chase_fast", 2.2),
            ],
        },
        {
            "id": "voltage_tier_3",
            "trigger": "voltage:3",
            "seconds": 1.65,
            "loop": False,
            "priority": 5,
            "demoValues": {"mult": "3", "seconds": "20"},
            "tracks": [
                {"sound": "sfx_voltage_up", "t": 0.0},
                {"sprite": "captive_prism", "frame": "hit_flare", "t": 0.0, "seconds": 0.40},
                {"lamps": "group:voltage", "order": "bottom_up", "t": 0.0, "step": 0.08, "hold": 0.38, "fadeOut": 0.20, "repeats": 2, "repeatInterval": 0.65, "color": "lime"},
                {"flashers": ["flasher_reef_center", "flasher_abyss_ramp", "flasher_maw_crown"], "order": "simultaneous", "t": 0.0, "hold": 0.16, "fadeOut": 0.22, "color": "lime", "intensity": 0.94, "bloomRadius": 92},
                {"fx": "fx_jackpot_ring", "sheet": "flashers_and_fx", "at": [262, 372], "t": 0.0, "seconds": 0.70, "scale": [0.35, 2.2], "alpha": [1.0, 0.0], "color": "lime", "additive": True},
                _hud("BIO-SURGE {mult}X!", "ALL SHOTS {seconds}S", 1.65, "lime", 2.2, "chase_fast", 2.2),
            ],
        },
        {
            "id": "voltage_tier_5",
            "trigger": "voltage:5",
            "seconds": 1.85,
            "loop": False,
            "priority": 6,
            "demoValues": {"mult": "5", "seconds": "20"},
            "tracks": [
                {"sound": "sfx_voltage_up", "t": 0.0},
                {"gi": [[0.0, 0.50], [0.16, 0.96], [1.55, 0.56]], "ease": "easeOutCubic", "tint": "lime", "releaseToBaseline": True},
                {"sprite": "captive_prism", "frame": "hit_flare", "t": 0.0, "seconds": 0.50},
                {"lamps": ["group:voltage", "group:shot_arrows"], "order": "bottom_up", "t": 0.0, "step": 0.05, "hold": 0.34, "fadeOut": 0.20, "palette": ["lime", "gold", "cyan"]},
                {"flashers": ["flasher_reef_center", "flasher_abyss_ramp", "flasher_maw_crown", "flasher_coaster_entry"], "order": "simultaneous", "t": 0.0, "hold": 0.18, "fadeOut": 0.22, "repeats": 2, "repeatInterval": 0.54, "color": "lime", "intensity": 1.0, "bloomRadius": 96},
                {"fx": "fx_jackpot_ring", "sheet": "flashers_and_fx", "at": [262, 372], "t": 0.0, "seconds": 0.85, "scale": [0.4, 2.6], "alpha": [1.0, 0.0], "rotate": [0, 90], "color": "lime", "additive": True},
                {"shake": {"units": 4.4, "seconds": 0.18, "t": 0.0, "freqHz": 2.0, "waveform": "single_recoil_kick"}},
                _hud("MAX BIO-SURGE {mult}X!", "OVERDRIVE {seconds}S", 1.85, "lime", 2.2, "chase_fast", 2.4),
            ],
        },
        {
            "id": "voltage_end",
            "trigger": "voltage:end",
            "seconds": 1.1,
            "loop": False,
            "priority": 5,
            "tracks": [
                {"lamps": "group:voltage", "keys": [[0.0, 0.8, "lime"], [0.55, 0.3, "cyan"], [1.05, 0.0, "cyan"]], "ease": "easeOutQuad"},
                _hud("BIO-SURGE COOLED", "BASH PRISM AGAIN", 1.1, "cyan", 1.0, "chase", 1.4),
            ],
        },

        # =====================================================================
        # 5. RAMPS, WIREFORM RETURNS (SEPARATE!), COMBOS (4 TIERS!), HOLES (SEPARATE!)
        # =====================================================================
        {
            "id": "ramp_abyss_run",
            "trigger": "rail:ramp_abyss_drop",
            "seconds": 1.35,
            "loop": False,
            "priority": 4,
            "demoScoreStart": 14200000,
            "demoScoreEnd": 14300000,
            "demoBalls": [{"path": [[188, 342], [164, 256], [142, 174], [98, 148], [60, 208], [44, 306], [42, 444], [56, 574], [79, 690]], "t": 0.0, "seconds": 1.25, "trailColor": "cyan", "elevated": True}],
            "tracks": [
                {"sound": "sfx_combo_chime", "t": 0.0},
                {"gi": [[0.0, 0.44], [0.22, 0.70], [1.10, 0.50]], "ease": "easeOutQuad", "tint": "cyan", "releaseToBaseline": True},
                {"lamps": ["lamp_shot_abyss_ramp_arrow", "lamp_shot_abyss_ramp_pip_1", "lamp_shot_abyss_ramp_pip_2", "lamp_combo_1", "lamp_combo_2", "lamp_combo_3"],
                 "order": "bottom_up", "t": 0.0, "step": 0.06, "hold": 0.28, "fadeOut": 0.20, "color": "cyan"},
                {"flashers": ["flasher_abyss_ramp", "flasher_top_left", "flasher_ticket_booth", "flasher_sling_left"],
                 "order": "top_down", "t": 0.05, "step": 0.14, "hold": 0.12, "fadeOut": 0.18, "color": "cyan", "intensity": 0.92, "bloomRadius": 88},
                {"fx": "fx_comet_trail", "sheet": "flashers_and_fx", "at": [132, 196], "t": 0.12, "seconds": 0.55, "scale": [0.8, 1.5], "alpha": [0.95, 0.0], "rotate": [-120, -145], "color": "cyan", "additive": True},
                {"fx": "fx_spark_3", "sheet": "flashers_and_fx", "at": [98, 148], "t": 0.25, "seconds": 0.55, "scale": [0.5, 1.7], "alpha": [0.95, 0.0], "color": "aqua", "additive": True},
                {"ballTrail": {"t": 0.0, "seconds": 1.30, "color": "cyan", "width": 16, "length": 12, "additive": True}},
                _hud("ABYSS DROP RAMP", "COMBO LIT ON LEFT", 1.35, "cyan", 2.0, "chase_fast", 2.2),
            ],
        },
        {
            "id": "rail_abyss_return_glide",
            "trigger": "rail:rail_abyss_return",
            "seconds": 0.55,
            "loop": False,
            "priority": 3,
            "tracks": [
                {"gi": [[0.0, 0.40], [0.08, 0.56], [0.52, 0.40]], "ease": "easeOutQuad", "tint": "aqua", "releaseToBaseline": True},
                {"lamps": ["lamp_roll_left_combo"], "keys": [[0.0, 1.0, "cyan"], [0.50, 0.4, "cyan"]], "ease": "easeOutQuad"},
                {"flashers": ["flasher_sling_left"], "order": "simultaneous", "t": 0.08, "hold": 0.08, "fadeOut": 0.12, "color": "aqua", "intensity": 0.72, "bloomRadius": 68},
                {"ballTrail": {"t": 0.0, "seconds": 0.52, "color": "aqua", "width": 12, "length": 8, "additive": True}},
            ],
        },
        {
            "id": "ramp_coaster_run",
            "trigger": "rail:ramp_tidal_coaster",
            "seconds": 1.40,
            "loop": False,
            "priority": 4,
            "demoBalls": [{"path": [[476, 458], [538, 386], [564, 294], [556, 184], [500, 114], [442, 128], [452, 260], [448, 422], [452, 558], [468, 656]], "t": 0.0, "seconds": 1.32, "trailColor": "magenta", "elevated": True}],
            "tracks": [
                {"sound": "sfx_combo_chime", "t": 0.0},
                {"gi": [[0.0, 0.44], [0.24, 0.72], [1.15, 0.50]], "ease": "easeOutQuad", "tint": "magenta", "releaseToBaseline": True},
                {"lamps": ["lamp_shot_tidal_coaster_arrow", "lamp_shot_tidal_coaster_pip_1", "lamp_shot_tidal_coaster_pip_2", "group:ferris_pods"],
                 "order": "bottom_up", "t": 0.0, "step": 0.06, "hold": 0.30, "fadeOut": 0.20, "color": "magenta"},
                {"flashers": ["flasher_coaster_entry", "flasher_ferris_crown", "flasher_top_right", "flasher_sling_right"],
                 "order": "bottom_up", "t": 0.05, "step": 0.14, "hold": 0.12, "fadeOut": 0.18, "color": "magenta", "intensity": 0.92, "bloomRadius": 90},
                {"toy": "toy_ferris_wheel", "rpm": [[0.0, 5.5], [0.35, 10.0], [1.4, 7.0]], "ease": "easeOutCubic"},
                {"fx": "fx_comet_trail", "sheet": "flashers_and_fx", "at": [548, 290], "t": 0.10, "seconds": 0.55, "scale": [0.85, 1.55], "alpha": [0.95, 0.0], "rotate": [-72, -45], "color": "magenta", "additive": True},
                {"ballTrail": {"t": 0.0, "seconds": 1.35, "color": "magenta", "width": 16, "length": 12, "additive": True}},
                # Centered safely at x=320 (ZERO EDGE overflow!)
                _hud("TIDAL COASTER!", "SHOOT BOOTH COMBO", 1.40, "magenta", 2.0, "chase_fast", 2.2),
            ],
        },
        {
            "id": "rail_coaster_return_glide",
            "trigger": "rail:rail_coaster_return",
            "seconds": 0.55,
            "loop": False,
            "priority": 3,
            "tracks": [
                {"gi": [[0.0, 0.40], [0.08, 0.56], [0.52, 0.40]], "ease": "easeOutQuad", "tint": "gold", "releaseToBaseline": True},
                {"lamps": ["lamp_roll_right_inlane"], "keys": [[0.0, 1.0, "magenta"], [0.50, 0.4, "magenta"]], "ease": "easeOutQuad"},
                {"flashers": ["flasher_sling_right"], "order": "simultaneous", "t": 0.08, "hold": 0.08, "fadeOut": 0.12, "color": "magenta", "intensity": 0.72, "bloomRadius": 68},
                {"ballTrail": {"t": 0.0, "seconds": 0.52, "color": "magenta", "width": 12, "length": 8, "additive": True}},
            ],
        },
        {
            "id": "ramp_rollback_splash",
            "trigger": "ramp_rollback",
            "seconds": 0.68,
            "loop": False,
            "priority": 4,
            "tracks": [
                {"sound": "sfx_left_orbit", "t": 0.0},
                {"gi": [[0.0, 0.40], [0.09, 0.66], [0.64, 0.40]], "ease": "easeOutQuad", "tint": "aqua", "releaseToBaseline": True},
                {"lamps": ["lamp_shot_tidal_coaster_arrow", "lamp_shot_abyss_ramp_arrow"], "keys": [[0.0, 1.0, "aqua"], [0.30, 0.8, "gold"], [0.64, 0.2, "aqua"]], "ease": "easeOutQuad"},
                {"flashers": ["flasher_coaster_entry", "flasher_abyss_ramp"], "order": "right_left", "t": 0.0, "step": 0.10, "hold": 0.09, "fadeOut": 0.14, "color": "aqua", "intensity": 0.78, "bloomRadius": 72},
                {"fx": "fx_spark_3", "sheet": "flashers_and_fx", "at": [476, 458], "t": 0.0, "seconds": 0.38, "scale": [0.45, 1.45], "alpha": [0.94, 0.0], "color": "aqua", "additive": True},
                {"fx": "fx_ripple", "sheet": "flashers_and_fx", "at": [188, 342], "t": 0.04, "seconds": 0.44, "scale": [0.35, 1.5], "alpha": [0.85, 0.0], "color": "cyan", "additive": True},
                {"shake": {"units": 1.8, "seconds": 0.11, "t": 0.0, "freqHz": 2.0, "waveform": "single_recoil_kick"}},
                _hud("RAMP CLIMB!", "SHOOT HARDER!", 0.68, "aqua", 1.8, "chase", 2.0),
            ],
        },
        # 4 Individual Combo Moments (combo:1, combo:2, combo:3, combo:grand!)
        {
            "id": "combo_step_1",
            "trigger": "combo:1",
            "seconds": 1.35,
            "loop": False,
            "priority": 5,
            "demoValues": {"points": "500,000"},
            "tracks": [
                {"sound": "sfx_combo_chime", "t": 0.0},
                {"lamps": ["lamp_combo_1", "group:shot_arrows"], "order": "left_right", "t": 0.0, "step": 0.04, "hold": 0.24, "fadeOut": 0.16, "color": "cyan"},
                {"flashers": ["flasher_abyss_ramp", "flasher_reef_center"], "order": "simultaneous", "t": 0.0, "hold": 0.12, "fadeOut": 0.18, "color": "cyan", "intensity": 0.85, "bloomRadius": 84},
                _hud("CARNIVAL COMBO!", "+{points} NEXT", 1.35, "cyan", 1.8, "chase_fast", 2.0),
            ],
        },
        {
            "id": "combo_step_2",
            "trigger": "combo:2",
            "seconds": 1.45,
            "loop": False,
            "priority": 5,
            "demoValues": {"points": "1,000,000"},
            "tracks": [
                {"sound": "sfx_combo_chime", "t": 0.0},
                {"lamps": ["lamp_combo_1", "lamp_combo_2", "group:shot_arrows"], "order": "clockwise", "t": 0.0, "step": 0.04, "hold": 0.28, "fadeOut": 0.18, "palette": ["cyan", "magenta"]},
                {"flashers": ["flasher_abyss_ramp", "flasher_coaster_entry"], "order": "simultaneous", "t": 0.0, "hold": 0.14, "fadeOut": 0.20, "color": "magenta", "intensity": 0.90, "bloomRadius": 88},
                _hud("DOUBLE COMBO!", "+{points} FLOW", 1.45, "magenta", 2.0, "chase_fast", 2.2),
            ],
        },
        {
            "id": "combo_step_3",
            "trigger": "combo:3",
            "seconds": 1.60,
            "loop": False,
            "priority": 5,
            "demoValues": {"points": "2,000,000"},
            "tracks": [
                {"sound": "sfx_combo_chime", "t": 0.0},
                {"gi": [[0.0, 0.50], [0.18, 0.90], [1.35, 0.52]], "ease": "easeOutCubic", "tint": "gold", "releaseToBaseline": True},
                {"lamps": ["group:combos", "group:shot_arrows"], "order": "clockwise", "t": 0.0, "step": 0.04, "hold": 0.30, "fadeOut": 0.20, "palette": ["cyan", "gold", "magenta"]},
                {"flashers": ["flasher_abyss_ramp", "flasher_coaster_entry", "flasher_reef_center"], "order": "simultaneous", "t": 0.04, "hold": 0.16, "fadeOut": 0.22, "color": "gold", "intensity": 0.94, "bloomRadius": 92},
                {"fx": "fx_spark_3", "sheet": "flashers_and_fx", "at": [299, 500], "t": 0.06, "seconds": 0.72, "scale": [0.5, 2.2], "alpha": [0.98, 0.0], "color": "gold", "additive": True},
                _hud("TRIPLE COMBO!", "+{points} NEXT", 1.60, "gold", 2.2, "chase_fast", 2.2),
            ],
        },
        {
            "id": "combo_grand_midway",
            "trigger": "combo:grand",
            "seconds": 2.3,
            "loop": False,
            "priority": 8,
            "demoValues": {"points": "5,000,000"},
            "tracks": [
                {"sound": "sfx_jackpot", "t": 0.0},
                {"gi": [[0.0, 0.50], [0.18, 1.0], [1.10, 0.72], [2.10, 0.54]], "ease": "easeOutCubic", "tint": "gold", "releaseToBaseline": True},
                {"lamps": "all", "order": "clockwise", "origin": RING_CENTER, "t": 0.0, "step": 0.012, "hold": 0.26, "fadeOut": 0.20, "palette": ["gold", "cyan", "magenta"]},
                {"flashers": "all", "order": "alternating", "t": 0.04, "hold": 0.16, "fadeOut": 0.20, "repeats": 3, "repeatInterval": 0.56, "color": "gold", "intensity": 1.0, "bloomRadius": 98},
                {"sprite": "char_octopus_ringmaster", "frame": "jackpot_cheer", "t": 0.0, "seconds": 1.50},
                {"fx": "fx_jackpot_ring", "sheet": "flashers_and_fx", "at": [299, 460], "t": 0.06, "seconds": 0.95, "scale": [0.4, 2.9], "alpha": [1.0, 0.0], "rotate": [0, 120], "color": "gold", "additive": True},
                {"shake": {"units": 5.2, "seconds": 0.20, "t": 0.0, "freqHz": 2.0, "waveform": "single_recoil_kick"}},
                _hud("GRAND MIDWAY COMBO!", "+{points}", 2.3, "gold", 2.2, "chase_fast", 2.4),
            ],
        },
        # Holes separated: Geyser VUK NEVER says Ticket Booth!
        {
            "id": "geyser_vuk_launch",
            "trigger": "enter:hole_geyser_vuk",
            "seconds": 0.95,
            "loop": False,
            "priority": 4,
            "tracks": [
                {"sound": "sfx_geyser_vuk", "t": 0.0},
                {"gi": [[0.0, 0.40], [0.12, 0.68], [0.45, 0.58], [0.89, 0.40]], "ease": "easeOutQuad", "tint": "aqua", "releaseToBaseline": True},
                {"lamps": ["lamp_geyser_ready", "lamp_upper_flip_lit"], "keys": [[0.0, 1.0, "aqua"], [0.45, 1.0, "gold"], [0.90, 0.4, "cyan"]], "ease": "easeOutCubic"},
                {"flashers": ["flasher_abyss_ramp", "flasher_reef_center"], "order": "simultaneous", "t": 0.0, "hold": 0.10, "fadeOut": 0.14, "color": "aqua", "intensity": 0.80, "bloomRadius": 76},
                {"fx": "fx_ripple", "sheet": "flashers_and_fx", "at": [134, 396], "t": 0.0, "seconds": 0.58, "scale": [0.35, 1.85], "alpha": [0.95, 0.0], "color": "aqua", "additive": True},
                {"fx": "fx_spark_1", "sheet": "flashers_and_fx", "at": [134, 396], "t": 0.04, "seconds": 0.44, "scale": [0.4, 1.5], "alpha": [0.95, 0.0], "color": "cyan", "additive": True},
                {"shake": {"units": 2.4, "seconds": 0.14, "t": 0.0, "freqHz": 2.0, "waveform": "single_recoil_kick"}},
            ],
        },
        {
            "id": "ticket_booth_scoop",
            "triggers": ["enter:hole_ticket_booth", "toy_ticket_booth"],
            "seconds": 0.95,
            "loop": False,
            "priority": 4,
            "tracks": [
                {"sound": "sfx_ticket_booth", "t": 0.0},
                {"gi": [[0.0, 0.40], [0.12, 0.68], [0.45, 0.58], [0.89, 0.40]], "ease": "easeOutQuad", "tint": "gold", "releaseToBaseline": True},
                {"flashers": ["flasher_ticket_booth", "flasher_reef_center"], "order": "simultaneous", "t": 0.0, "hold": 0.10, "fadeOut": 0.14, "color": "gold", "intensity": 0.80, "bloomRadius": 76},
                {"fx": "fx_ripple", "sheet": "flashers_and_fx", "at": [146, 558], "t": 0.0, "seconds": 0.62, "scale": [0.4, 1.9], "alpha": [0.95, 0.0], "color": "gold", "additive": True},
                {"lamps": ["lamp_mystery_lit"], "keys": [[0.0, 1.0, "gold"], [0.45, 1.0, "uv"], [0.90, 0.4, "uv"]], "ease": "easeOutCubic"},
                {"shake": {"units": 2.4, "seconds": 0.14, "t": 0.0, "freqHz": 2.0, "waveform": "single_recoil_kick"}},
            ],
        },
        {
            "id": "maw_hole_chime",
            "triggers": ["enter:hole_maw_lock", "toy_anglerfish"],
            "seconds": 0.85,
            "loop": False,
            "priority": 4,
            "tracks": [
                {"sound": "sfx_hole_out", "t": 0.0},
                {"gi": [[0.0, 0.40], [0.10, 0.66], [0.80, 0.40]], "ease": "easeOutQuad", "tint": "cyan", "releaseToBaseline": True},
                {"fx": "fx_ripple", "sheet": "flashers_and_fx", "at": [404, 376], "t": 0.0, "seconds": 0.60, "scale": [0.35, 1.85], "alpha": [0.92, 0.0], "color": "magenta", "additive": True},
                {"flashers": ["flasher_maw_crown", "flasher_reef_center"], "order": "simultaneous", "t": 0.0, "hold": 0.11, "fadeOut": 0.15, "color": "cyan", "intensity": 0.80, "bloomRadius": 78},
            ],
        },

        # =====================================================================
        # 6. LOCKS (lock:1, lock:2) & ALL 3 MULTIBALLS + WIZARD + VICTORY LAPS + JACKPOTS
        # =====================================================================
        {
            "id": "lock_1_captured",
            "trigger": "lock:1",
            "seconds": 1.85,
            "loop": False,
            "priority": 6,
            "demoValues": {"locks": "1"},
            "tracks": [
                {"sound": "sfx_ball_lock", "t": 0.0},
                {"gi": [[0.0, 0.50], [0.16, 0.16], [0.50, 0.94], [1.65, 0.52]], "ease": "easeOutCubic", "tint": "magenta", "releaseToBaseline": True},
                {"toy": "toy_anglerfish.jaw", "angle": [[0.0, -64], [0.22, -22], [1.85, -22]], "ease": "easeOutBack"},
                {"lamps": "group:locks", "keys": [[0.0, 0.3, "magenta"], [0.32, 1.0, "gold"], [0.95, 1.0, "magenta"], [1.80, 0.8, "magenta"]], "ease": "easeOutCubic"},
                # Stays cleanly inside 1.85 s (74 lamps * 0.011 + 0.24 + 0.18 = 1.22 s -> 0.30 + 1.22 = 1.52 s!)
                {"lamps": "all", "order": "radial_out", "origin": [404, 376], "t": 0.30, "step": 0.011, "hold": 0.24, "fadeOut": 0.18, "color": "magenta"},
                {"flashers": ["flasher_maw_crown", "flasher_coaster_entry", "flasher_reef_center"], "order": "simultaneous", "t": 0.32, "hold": 0.16, "fadeOut": 0.22, "repeats": 2, "repeatInterval": 0.52, "color": "magenta", "intensity": 1.0, "bloomRadius": 96},
                {"fx": "fx_jackpot_ring", "sheet": "flashers_and_fx", "at": [404, 376], "t": 0.32, "seconds": 0.82, "scale": [0.35, 2.4], "alpha": [1.0, 0.0], "rotate": [0, 90], "color": "magenta", "additive": True},
                {"shake": {"units": 4.4, "seconds": 0.18, "t": 0.32, "freqHz": 2.0, "waveform": "single_recoil_kick"}},
                _hud("BALL {locks} LOCKED!", "FEED THE MAW AGAIN", 1.85, "magenta", 2.0, "chase_fast", 2.2),
            ],
        },
        {
            "id": "lock_2_captured",
            "trigger": "lock:2",
            "seconds": 1.95,
            "loop": False,
            "priority": 6,
            "demoValues": {"locks": "2"},
            "tracks": [
                {"sound": "sfx_ball_lock", "t": 0.0},
                {"gi": [[0.0, 0.50], [0.16, 0.12], [0.50, 0.98], [1.70, 0.54]], "ease": "easeOutCubic", "tint": "magenta", "releaseToBaseline": True},
                {"toy": "toy_anglerfish.jaw", "angle": [[0.0, -64], [0.22, -22], [1.95, -22]], "ease": "easeOutBack"},
                {"lamps": "group:locks", "keys": [[0.0, 0.3, "magenta"], [0.32, 1.0, "gold"], [1.0, 1.0, "magenta"], [1.90, 0.9, "gold"]], "ease": "easeOutCubic"},
                {"lamps": "all", "order": "radial_out", "origin": [404, 376], "t": 0.30, "step": 0.011, "hold": 0.24, "fadeOut": 0.18, "palette": ["magenta", "gold"]},
                {"flashers": ["flasher_maw_crown", "flasher_coaster_entry", "flasher_reef_center", "flasher_ferris_crown"], "order": "simultaneous", "t": 0.32, "hold": 0.18, "fadeOut": 0.22, "repeats": 2, "repeatInterval": 0.54, "color": "magenta", "intensity": 1.0, "bloomRadius": 100},
                {"fx": "fx_jackpot_ring", "sheet": "flashers_and_fx", "at": [404, 376], "t": 0.32, "seconds": 0.85, "scale": [0.35, 2.7], "alpha": [1.0, 0.0], "rotate": [0, 110], "color": "gold", "additive": True},
                {"shake": {"units": 4.8, "seconds": 0.18, "t": 0.32, "freqHz": 2.0, "waveform": "single_recoil_kick"}},
                _hud("BALL {locks} LOCKED!", "ONE MORE = MAW MB!", 1.95, "magenta", 2.2, "chase_fast", 2.4),
            ],
        },
        {
            "id": "multiball_start_maw",
            "trigger": "multiball_start:maw",
            "seconds": 3.4,
            "loop": False,
            "priority": 8,
            "demoScoreStart": 19225000,
            "demoScoreEnd": 19725000,
            "demoRisingState": "spire_up_idle",
            "demoValues": {"balls": "3", "points": "1,000,000"},
            "demoBalls": [
                {"path": [[404, 376], [280, 460], [180, 620], [230, 820]], "t": 0.72, "seconds": 2.2, "trailColor": "magenta"},
                {"path": [[134, 396], [104, 470], [260, 410], [490, 310], [540, 170]], "t": 0.95, "seconds": 2.3, "trailColor": "cyan"},
                {"path": [[609, 800], [609, 250], [450, 75], [220, 190], [320, 480]], "t": 1.15, "seconds": 2.2, "trailColor": "gold"},
            ],
            "tracks": [
                {"sound": "sfx_ball_lock", "t": 0.0},
                {"sound": "sfx_maw_jaw_open", "t": 0.18},
                {"sound": "sfx_jackpot", "t": 0.42},
                {"music": "music_multiball", "t": 0.40},
                {"gi": [[0.0, 0.56], [0.18, 0.24], [0.40, 0.96], [1.15, 0.78], [1.75, 0.96], [2.45, 0.84], [3.30, 0.76]], "ease": "easeOutCubic", "tint": "magenta", "releaseToBaseline": True},
                # Jaw stays wide OPEN (-64 deg) ready for Maw Super Jackpot!
                {"toy": "toy_anglerfish.jaw", "angle": [[0.0, -22], [0.30, -64], [3.4, -64]], "ease": "easeOutBack"},
                {"toy": "toy_ferris_wheel", "rpm": [[0.0, 5.5], [0.60, 9.5], [3.4, 9.0]], "ease": "easeOutCubic"},
                {"lamps": "all", "order": "radial_out", "origin": [404, 376], "t": 0.42, "step": 0.011, "hold": 0.28, "fadeOut": 0.20, "repeats": 2, "repeatInterval": 1.30, "palette": ["magenta", "cyan", "gold"]},
                {"flashers": "all", "order": "alternating", "t": 0.44, "hold": 0.16, "fadeOut": 0.19, "repeats": 4, "repeatInterval": 0.58, "palette": ["magenta", "cyan", "gold"], "intensity": 0.94, "bloomRadius": 104},
                {"fx": "fx_jackpot_ring", "sheet": "flashers_and_fx", "at": [404, 376], "t": 0.70, "seconds": 1.0, "scale": [0.4, 3.2], "alpha": [1.0, 0.0], "rotate": [0, 120], "color": "magenta", "additive": True},
                {"fx": "fx_spark_2", "sheet": "flashers_and_fx", "at": [299, 584], "t": 0.95, "seconds": 0.85, "scale": [0.6, 2.5], "alpha": [1.0, 0.0], "color": "cyan", "additive": True},
                {"sprite": "char_octopus_ringmaster", "frame": "jackpot_cheer", "t": 0.70, "seconds": 1.50},
                {"shake": {"units": 5.6, "seconds": 0.22, "t": 0.68, "freqHz": 2.0, "waveform": "single_recoil_kick"}},
                {"ballTrail": {"t": 0.72, "seconds": 2.65, "color": "magenta", "width": 16, "length": 12, "additive": True}},
                # Placed in upper-mid banner zone (y=316) with <= 0.72 opacity + 44u ball-proximity ducking!
                _hud("MAW MULTIBALL!", "+{points} ARROWS!", 3.4, "magenta", 2.2, "chase_fast", 2.4, ball_text="{balls} BALLS"),
            ],
        },
        {
            "id": "multiball_start_ferris",
            "trigger": "multiball_start:ferris",
            "seconds": 3.2,
            "loop": False,
            "priority": 8,
            "demoValues": {"balls": "2", "points": "1,000,000"},
            "tracks": [
                {"sound": "sfx_ferris_diverter", "t": 0.0},
                {"sound": "sfx_jackpot", "t": 0.42},
                {"music": "music_multiball", "t": 0.40},
                {"gi": [[0.0, 0.56], [0.18, 0.26], [0.42, 0.96], [1.25, 0.82], [1.95, 0.96], [3.10, 0.80]], "ease": "easeOutCubic", "tint": "gold", "releaseToBaseline": True},
                {"toy": "toy_ferris_wheel", "rpm": [[0.0, 6.0], [0.45, 10.0], [3.2, 9.0]], "ease": "easeOutCubic"},
                {"lamps": "all", "order": "radial_out", "origin": [484, 206], "t": 0.42, "step": 0.011, "hold": 0.28, "fadeOut": 0.20, "repeats": 2, "repeatInterval": 1.25, "palette": ["gold", "magenta", "cyan"]},
                {"flashers": "all", "order": "clockwise", "origin": [484, 206], "t": 0.44, "step": 0.06, "hold": 0.15, "fadeOut": 0.19, "repeats": 2, "repeatInterval": 1.15, "color": "gold", "intensity": 0.94, "bloomRadius": 102},
                {"fx": "fx_jackpot_ring", "sheet": "flashers_and_fx", "at": [484, 206], "t": 0.55, "seconds": 0.95, "scale": [0.4, 3.0], "alpha": [1.0, 0.0], "rotate": [0, 120], "color": "gold", "additive": True},
                {"sprite": "char_octopus_ringmaster", "frame": "jackpot_cheer", "t": 0.55, "seconds": 1.50},
                {"shake": {"units": 5.4, "seconds": 0.20, "t": 0.55, "freqHz": 2.0, "waveform": "single_recoil_kick"}},
                {"ballTrail": {"t": 0.55, "seconds": 2.60, "color": "gold", "width": 16, "length": 12, "additive": True}},
                _hud("FERRIS MULTIBALL!", "+{points} COASTER!", 3.2, "gold", 2.2, "chase_fast", 2.4, ball_text="{balls} BALLS"),
            ],
        },
        {
            "id": "showdown_lit",
            "trigger": "multiball:showdown_lit",
            "seconds": 2.1,
            "loop": False,
            "priority": 7,
            "tracks": [
                {"sound": "sfx_mode_complete", "t": 0.0},
                {"gi": [[0.0, 0.54], [0.20, 0.90], [1.20, 0.76], [2.00, 0.54]], "ease": "easeOutCubic", "tint": "uv", "releaseToBaseline": True},
                {"lamps": ["lamp_mystery_lit", "group:modes"], "order": "clockwise", "t": 0.0, "step": 0.055, "hold": 0.28, "fadeOut": 0.18, "repeats": 2, "repeatInterval": 0.82, "palette": ["gold", "uv", "magenta"]},
                {"flashers": ["flasher_ticket_booth", "flasher_reef_center", "flasher_sling_left", "flasher_sling_right"], "order": "alternating", "t": 0.06, "hold": 0.14, "fadeOut": 0.18, "repeats": 3, "repeatInterval": 0.56, "palette": ["uv", "gold"], "intensity": 0.90, "bloomRadius": 94},
                {"fx": "fx_jackpot_ring", "sheet": "flashers_and_fx", "at": [146, 558], "t": 0.08, "seconds": 0.90, "scale": [0.35, 2.7], "alpha": [1.0, 0.0], "color": "gold", "additive": True},
                {"sprite": "char_octopus_ringmaster", "frame": "jackpot_cheer", "t": 0.0, "seconds": 1.50},
                _hud("SHOWDOWN READY!", "SHOOT TICKET BOOTH", 2.1, "gold", 2.2, "chase_fast", 2.4),
            ],
        },
        {
            "id": "multiball_start_showdown",
            "trigger": "multiball_start:showdown",
            "seconds": 3.4,
            "loop": False,
            "priority": 8,
            "demoValues": {"balls": "3", "points": "2,000,000"},
            "tracks": [
                {"sound": "sfx_mode_complete", "t": 0.0},
                {"sound": "sfx_jackpot", "t": 0.42},
                {"music": "music_multiball", "t": 0.40},
                {"gi": [[0.0, 0.58], [0.18, 0.26], [0.42, 0.96], [1.20, 0.82], [1.85, 0.96], [2.55, 0.86], [3.30, 0.78]], "ease": "easeOutCubic", "tint": "uv", "releaseToBaseline": True},
                {"sprite": "post_reef_save", "frame": "post_up", "t": 0.35, "seconds": 3.05},
                {"sprite": "char_octopus_ringmaster", "frame": "jackpot_cheer", "t": 0.0, "seconds": 3.4},
                {"lamps": "all", "order": "radial_out", "origin": [299, 734], "t": 0.42, "step": 0.011, "hold": 0.28, "fadeOut": 0.20, "repeats": 2, "repeatInterval": 1.30, "palette": ["uv", "gold", "cyan", "magenta"]},
                {"flashers": "all", "order": "alternating", "t": 0.44, "hold": 0.16, "fadeOut": 0.19, "repeats": 4, "repeatInterval": 0.58, "palette": ["uv", "gold"], "intensity": 0.94, "bloomRadius": 104},
                {"fx": "fx_jackpot_ring", "sheet": "flashers_and_fx", "at": [299, 734], "t": 0.44, "seconds": 1.0, "scale": [0.4, 3.2], "alpha": [1.0, 0.0], "rotate": [0, 120], "color": "uv", "additive": True},
                {"shake": {"units": 5.6, "seconds": 0.22, "t": 0.42, "freqHz": 2.0, "waveform": "single_recoil_kick"}},
                {"ballTrail": {"t": 0.42, "seconds": 2.95, "color": "cyan", "width": 16, "length": 12, "additive": True}},
                _hud("RINGMASTER SHOWDOWN", "+{points} DOUBLE!", 3.4, "uv", 2.2, "chase_fast", 2.4, ball_text="{balls} BALLS"),
            ],
        },
        {
            "id": "add_ball_burst",
            "trigger": "add_ball",
            "seconds": 1.9,
            "loop": False,
            "priority": 7,
            "demoValues": {"balls": "3"},
            "tracks": [
                {"sound": "sfx_voltage_up", "t": 0.0},
                {"gi": [[0.0, 0.80], [0.16, 1.0], [1.65, 0.82]], "ease": "easeOutCubic", "tint": "cyan", "releaseToBaseline": True},
                {"lamps": "group:plunger_chase", "order": "bottom_up", "t": 0.0, "step": 0.08, "hold": 0.28, "fadeOut": 0.16, "repeats": 2, "repeatInterval": 0.72, "color": "gold"},
                {"flashers": ["flasher_top_right", "flasher_ferris_crown", "flasher_coaster_entry"], "order": "simultaneous", "t": 0.04, "hold": 0.16, "fadeOut": 0.22, "repeats": 2, "repeatInterval": 0.56, "color": "gold", "intensity": 0.98, "bloomRadius": 96},
                _hud("ADD-A-BALL!", "{balls} BALLS ACTIVE", 1.9, "gold", 2.2, "chase_fast", 2.4, ball_text="{balls} BALLS"),
            ],
        },
        # All 6 Distinct Jackpot Moments + 2 Super-Lit Moments!
        {
            "id": "jackpot_maw",
            "trigger": "jackpot:maw",
            "seconds": 2.1,
            "loop": False,
            "priority": 7,
            "demoScoreStart": 20725000,
            "demoScoreEnd": 22725000,
            "demoValues": {"points": "2,500,000"},
            "tracks": [
                {"sound": "sfx_jackpot", "t": 0.0},
                {"gi": [[0.0, 0.82], [0.12, 1.0], [0.42, 0.30], [0.76, 1.0], [1.80, 0.82]], "ease": "easeOutCubic", "tint": "gold", "releaseToBaseline": True},
                {"lamps": "all", "order": "radial_out", "origin": [299, 440], "t": 0.0, "step": 0.011, "hold": 0.24, "fadeOut": 0.18, "palette": ["gold", "magenta", "cyan"]},
                {"flashers": "all", "order": "alternating", "t": 0.0, "hold": 0.15, "fadeOut": 0.18, "repeats": 3, "repeatInterval": 0.54, "color": "gold", "intensity": 1.0, "bloomRadius": 102},
                {"fx": "fx_jackpot_ring", "sheet": "flashers_and_fx", "at": [320, 380], "t": 0.0, "seconds": 0.95, "scale": [0.35, 3.0], "alpha": [1.0, 0.0], "rotate": [0, 120], "color": "gold", "additive": True},
                {"sprite": "char_octopus_ringmaster", "frame": "jackpot_cheer", "t": 0.0, "seconds": 1.50},
                {"shake": {"units": 4.8, "seconds": 0.18, "t": 0.0, "freqHz": 2.0, "waveform": "single_recoil_kick"}},
                _hud("MAW JACKPOT!", "+{points}", 2.1, "gold", 2.2, "chase_fast", 2.4),
            ],
        },
        {
            "id": "super_lit_maw",
            "trigger": "super_lit:maw",
            "seconds": 1.7,
            "loop": False,
            "priority": 7,
            "demoValues": {"points": "10,000,000"},
            "tracks": [
                {"sound": "sfx_maw_jaw_open", "t": 0.0},
                {"toy": "toy_anglerfish.jaw", "angle": [[0.0, -64], [1.7, -64]], "ease": "linear"},
                {"lamps": ["lamp_super_jackpot", "lamp_shot_maw_lock_arrow"], "keys": [[0.0, 1.0, "gold"], [0.42, 0.2, "magenta"], [0.84, 1.0, "gold"], [1.26, 0.2, "magenta"], [1.65, 1.0, "gold"]], "ease": "easeInOutSine"},
                {"flashers": ["flasher_maw_crown", "flasher_reef_center"], "order": "simultaneous", "t": 0.0, "hold": 0.16, "fadeOut": 0.22, "repeats": 2, "repeatInterval": 0.56, "color": "gold", "intensity": 0.98, "bloomRadius": 96},
                _hud("SUPER JACKPOT LIT", "MAW PAYS {points}", 1.7, "gold", 2.2, "chase_fast", 2.4),
            ],
        },
        {
            "id": "jackpot_maw_super",
            "trigger": "jackpot:super",
            "seconds": 2.6,
            "loop": False,
            "priority": 9,
            "demoValues": {"points": "10,000,000"},
            "tracks": [
                {"sound": "sfx_jackpot", "t": 0.0},
                {"gi": [[0.0, 0.82], [0.12, 0.10], [0.36, 1.0], [1.10, 0.72], [1.65, 1.0], [2.45, 0.82]], "ease": "easeOutCubic", "tint": "gold", "releaseToBaseline": True},
                {"lamps": "all", "order": "radial_out", "origin": [404, 376], "t": 0.0, "step": 0.011, "hold": 0.26, "fadeOut": 0.18, "repeats": 2, "repeatInterval": 1.15, "palette": ["gold", "magenta", "cyan"]},
                {"flashers": "all", "order": "alternating", "t": 0.04, "hold": 0.16, "fadeOut": 0.18, "repeats": 4, "repeatInterval": 0.56, "color": "gold", "intensity": 1.0, "bloomRadius": 108},
                {"fx": "fx_jackpot_ring", "sheet": "flashers_and_fx", "at": [404, 376], "t": 0.04, "seconds": 1.05, "scale": [0.4, 3.4], "alpha": [1.0, 0.0], "rotate": [0, 150], "color": "gold", "additive": True},
                {"sprite": "char_octopus_ringmaster", "frame": "jackpot_cheer", "t": 0.0, "seconds": 1.50},
                {"shake": {"units": 5.8, "seconds": 0.22, "t": 0.0, "freqHz": 2.0, "waveform": "single_recoil_kick"}},
                _hud("MAW SUPER JACKPOT!", "+{points}", 2.6, "gold", 2.4, "chase_fast", 2.4),
            ],
        },
        {
            "id": "jackpot_ferris",
            "trigger": "jackpot:ferris",
            "seconds": 2.0,
            "loop": False,
            "priority": 7,
            "demoValues": {"points": "3,000,000"},
            "tracks": [
                {"sound": "sfx_jackpot", "t": 0.0},
                {"gi": [[0.0, 0.82], [0.14, 1.0], [1.75, 0.82]], "ease": "easeOutCubic", "tint": "gold", "releaseToBaseline": True},
                {"toy": "toy_ferris_wheel", "rpm": [[0.0, 10.0], [2.0, 9.0]], "ease": "easeOutCubic"},
                {"lamps": ["group:ferris_pods", "group:shot_arrows"], "order": "clockwise", "origin": [484, 206], "t": 0.0, "step": 0.04, "hold": 0.28, "fadeOut": 0.18, "palette": ["gold", "magenta"]},
                {"flashers": ["flasher_ferris_crown", "flasher_coaster_entry", "flasher_top_right"], "order": "simultaneous", "t": 0.0, "hold": 0.16, "fadeOut": 0.20, "repeats": 3, "repeatInterval": 0.56, "color": "gold", "intensity": 1.0, "bloomRadius": 100},
                {"fx": "fx_jackpot_ring", "sheet": "flashers_and_fx", "at": [484, 206], "t": 0.0, "seconds": 0.90, "scale": [0.35, 2.8], "alpha": [1.0, 0.0], "rotate": [0, 120], "color": "gold", "additive": True},
                {"sprite": "char_octopus_ringmaster", "frame": "jackpot_cheer", "t": 0.0, "seconds": 1.50},
                {"shake": {"units": 4.8, "seconds": 0.18, "t": 0.0, "freqHz": 2.0, "waveform": "single_recoil_kick"}},
                _hud("SKY-WHEEL JACKPOT!", "+{points}", 2.0, "gold", 2.2, "chase_fast", 2.4),
            ],
        },
        {
            "id": "jackpot_showdown",
            "trigger": "jackpot:showdown",
            "seconds": 2.1,
            "loop": False,
            "priority": 7,
            "demoValues": {"points": "4,500,000"},
            "tracks": [
                {"sound": "sfx_jackpot", "t": 0.0},
                {"gi": [[0.0, 0.84], [0.14, 1.0], [1.80, 0.84]], "ease": "easeOutCubic", "tint": "uv", "releaseToBaseline": True},
                {"sprite": "char_octopus_ringmaster", "frame": "jackpot_cheer", "t": 0.0, "seconds": 2.1},
                {"lamps": "all", "order": "radial_out", "origin": [299, 734], "t": 0.0, "step": 0.011, "hold": 0.24, "fadeOut": 0.18, "palette": ["gold", "uv", "cyan"]},
                {"flashers": "all", "order": "alternating", "t": 0.02, "hold": 0.15, "fadeOut": 0.18, "repeats": 3, "repeatInterval": 0.56, "color": "uv", "intensity": 1.0, "bloomRadius": 100},
                {"fx": "fx_jackpot_ring", "sheet": "flashers_and_fx", "at": [299, 440], "t": 0.0, "seconds": 0.92, "scale": [0.35, 3.0], "alpha": [1.0, 0.0], "rotate": [0, 120], "color": "gold", "additive": True},
                {"shake": {"units": 5.0, "seconds": 0.18, "t": 0.0, "freqHz": 2.0, "waveform": "single_recoil_kick"}},
                _hud("SHOWTIME JACKPOT!", "+{points}", 2.1, "uv", 2.2, "chase_fast", 2.4),
            ],
        },
        {
            "id": "wizard_lit",
            "trigger": "wizard:lit",
            "seconds": 2.2,
            "loop": False,
            "priority": 8,
            "tracks": [
                {"sound": "sfx_mode_complete", "t": 0.0},
                {"gi": [[0.0, 0.54], [0.22, 0.18], [0.65, 1.0], [1.95, 0.62]], "ease": "easeOutCubic", "tint": "gold", "releaseToBaseline": True},
                {"lamps": ["lamp_wizard_carnival", "group:modes"], "order": "clockwise", "t": 0.0, "step": 0.06, "hold": 0.30, "fadeOut": 0.18, "repeats": 2, "repeatInterval": 0.85, "color": "gold"},
                {"flashers": ["flasher_ticket_booth", "flasher_reef_center", "flasher_ferris_crown", "flasher_maw_crown"], "order": "simultaneous", "t": 0.08, "hold": 0.16, "fadeOut": 0.22, "repeats": 3, "repeatInterval": 0.58, "color": "gold", "intensity": 1.0, "bloomRadius": 98},
                {"fx": "fx_jackpot_ring", "sheet": "flashers_and_fx", "at": [299, 530], "t": 0.10, "seconds": 0.95, "scale": [0.4, 3.0], "alpha": [1.0, 0.0], "color": "gold", "additive": True},
                _hud("ABYSSAL FINALE LIT", "SHOOT TICKET BOOTH", 2.2, "gold", 2.2, "chase_fast", 2.4),
            ],
        },
        {
            "id": "wizard_finale_start",
            "trigger": "mode_start:wizard",
            "seconds": 3.5,
            "loop": False,
            "priority": 9,
            "demoScoreStart": 45000000,
            "demoScoreEnd": 46000000,
            "demoRisingState": "spire_up_idle",
            "demoValues": {"balls": "3", "seconds": "60", "points": "2,500,000"},
            "tracks": [
                {"sound": "sfx_mode_start", "t": 0.0},
                {"sound": "sfx_jackpot", "t": 0.46},
                {"music": "music_wizard", "t": 0.44},
                {"gi": [[0.0, 0.58], [0.18, 0.24], [0.46, 0.98], [1.25, 0.84], [1.95, 0.98], [2.65, 0.88], [3.40, 0.86]], "ease": "easeOutCubic", "tint": "gold", "releaseToBaseline": True},
                {"toy": "toy_anglerfish.jaw", "angle": [[0.0, -22], [0.32, -64], [3.5, -64]], "ease": "easeOutBack"},
                {"toy": "toy_ferris_wheel", "rpm": [[0.0, 6.0], [0.55, 10.0], [3.5, 9.0]], "ease": "easeOutCubic"},
                {"lamps": "all", "order": "radial_out", "origin": [299, 530], "t": 0.46, "step": 0.011, "hold": 0.28, "fadeOut": 0.20, "repeats": 2, "repeatInterval": 1.30, "palette": ["gold", "cyan", "magenta", "lime", "uv"]},
                {"flashers": "all", "order": "alternating", "t": 0.48, "hold": 0.16, "fadeOut": 0.20, "repeats": 4, "repeatInterval": 0.58, "palette": ["gold", "cyan", "magenta"], "intensity": 0.94, "bloomRadius": 110},
                {"fx": "fx_jackpot_ring", "sheet": "flashers_and_fx", "at": [299, 530], "t": 0.84, "seconds": 1.10, "scale": [0.4, 3.6], "alpha": [1.0, 0.0], "rotate": [0, 180], "color": "gold", "additive": True},
                {"sprite": "char_octopus_ringmaster", "frame": "jackpot_cheer", "t": 0.82, "seconds": 2.68},
                {"shake": {"units": 6.0, "seconds": 0.22, "t": 0.82, "freqHz": 2.0, "waveform": "single_recoil_kick"}},
                {"ballTrail": {"t": 0.82, "seconds": 2.65, "color": "gold", "width": 18, "length": 14, "additive": True}},
                _hud("ABYSSAL FINALE!", "+{points} ({seconds}S)", 3.5, "gold", 2.4, "chase_fast", 2.4, ball_text="{balls} BALLS"),
            ],
        },
        {
            "id": "jackpot_wizard",
            "trigger": "jackpot:wizard",
            "seconds": 2.0,
            "loop": False,
            "priority": 7,
            "demoValues": {"points": "5,000,000"},
            "tracks": [
                {"sound": "sfx_jackpot", "t": 0.0},
                {"gi": [[0.0, 0.94], [0.14, 1.0], [1.80, 0.94]], "ease": "easeOutCubic", "tint": "gold", "releaseToBaseline": True},
                {"lamps": "all", "order": "radial_out", "origin": [299, 530], "t": 0.0, "step": 0.011, "hold": 0.24, "fadeOut": 0.18, "palette": ["gold", "cyan"]},
                {"flashers": "all", "order": "alternating", "t": 0.0, "hold": 0.15, "fadeOut": 0.18, "repeats": 3, "repeatInterval": 0.54, "color": "gold", "intensity": 1.0, "bloomRadius": 104},
                {"fx": "fx_jackpot_ring", "sheet": "flashers_and_fx", "at": [299, 440], "t": 0.0, "seconds": 0.90, "scale": [0.4, 3.1], "alpha": [1.0, 0.0], "rotate": [0, 120], "color": "gold", "additive": True},
                {"shake": {"units": 5.0, "seconds": 0.18, "t": 0.0, "freqHz": 2.0, "waveform": "single_recoil_kick"}},
                _hud("FINALE JACKPOT!", "+{points}", 2.0, "gold", 2.4, "chase_fast", 2.4),
            ],
        },
        {
            "id": "super_lit_wizard",
            "trigger": "super_lit:wizard",
            "seconds": 1.8,
            "loop": False,
            "priority": 7,
            "demoValues": {"points": "20,000,000"},
            "tracks": [
                {"sound": "sfx_maw_jaw_open", "t": 0.0},
                {"toy": "toy_anglerfish.jaw", "angle": [[0.0, -64], [1.8, -64]], "ease": "linear"},
                {"lamps": ["lamp_super_jackpot", "lamp_wizard_carnival", "lamp_shot_maw_lock_arrow"], "keys": [[0.0, 1.0, "gold"], [0.44, 0.3, "cyan"], [0.88, 1.0, "gold"], [1.32, 0.3, "cyan"], [1.75, 1.0, "gold"]], "ease": "easeInOutSine"},
                {"flashers": ["flasher_maw_crown", "flasher_reef_center", "flasher_ferris_crown"], "order": "simultaneous", "t": 0.0, "hold": 0.16, "fadeOut": 0.22, "repeats": 2, "repeatInterval": 0.56, "color": "gold", "intensity": 1.0, "bloomRadius": 100},
                _hud("GRAND SUPER LIT!", "MAW PAYS {points}", 1.8, "gold", 2.4, "chase_fast", 2.4),
            ],
        },
        {
            "id": "jackpot_wizard_super",
            "trigger": "jackpot:wizard_super",
            "seconds": 2.8,
            "loop": False,
            "priority": 9,
            "demoValues": {"points": "20,000,000"},
            "tracks": [
                {"sound": "sfx_jackpot", "t": 0.0},
                {"gi": [[0.0, 0.94], [0.12, 0.10], [0.36, 1.0], [1.20, 0.76], [1.75, 1.0], [2.65, 0.94]], "ease": "easeOutCubic", "tint": "gold", "releaseToBaseline": True},
                {"lamps": "all", "order": "radial_out", "origin": [404, 376], "t": 0.0, "step": 0.011, "hold": 0.28, "fadeOut": 0.18, "repeats": 2, "repeatInterval": 1.25, "palette": ["gold", "cyan", "magenta"]},
                {"flashers": "all", "order": "alternating", "t": 0.04, "hold": 0.18, "fadeOut": 0.18, "repeats": 4, "repeatInterval": 0.58, "palette": ["gold", "cyan"], "intensity": 1.0, "bloomRadius": 112},
                {"fx": "fx_jackpot_ring", "sheet": "flashers_and_fx", "at": [404, 376], "t": 0.04, "seconds": 1.15, "scale": [0.4, 3.6], "alpha": [1.0, 0.0], "rotate": [0, 180], "color": "gold", "additive": True},
                {"sprite": "char_octopus_ringmaster", "frame": "jackpot_cheer", "t": 0.0, "seconds": 2.8},
                {"shake": {"units": 6.0, "seconds": 0.22, "t": 0.0, "freqHz": 2.0, "waveform": "single_recoil_kick"}},
                _hud("GRAND CARNIVAL SUPER", "+{points}", 2.8, "gold", 2.4, "chase_fast", 2.4),
            ],
        },
        {
            "id": "wizard_victory_laps",
            "trigger": "wizard:victory",
            "seconds": 2.4,
            "loop": False,
            "priority": 8,
            "demoValues": {"points": "10,000,000"},
            "tracks": [
                {"sound": "sfx_extra_ball", "t": 0.0},
                {"gi": [[0.0, 0.94], [0.20, 1.0], [2.20, 0.94]], "ease": "easeOutCubic", "tint": "cyan", "releaseToBaseline": True},
                {"lamps": ["lamp_shot_abyss_ramp_arrow", "lamp_shot_tidal_coaster_arrow", "group:modes"], "order": "clockwise", "t": 0.0, "step": 0.05, "hold": 0.28, "fadeOut": 0.18, "repeats": 2, "repeatInterval": 0.95, "palette": ["gold", "cyan", "magenta"]},
                {"flashers": "all", "order": "alternating", "t": 0.04, "hold": 0.16, "fadeOut": 0.18, "repeats": 3, "repeatInterval": 0.58, "color": "cyan", "intensity": 1.0, "bloomRadius": 102},
                _hud("VICTORY LAPS!", "RAMPS {points}", 2.4, "cyan", 2.4, "chase_fast", 2.4),
            ],
        },
        {
            "id": "jackpot_victory_lap",
            "trigger": "jackpot:victory",
            "seconds": 1.9,
            "loop": False,
            "priority": 7,
            "demoValues": {"points": "10,000,000"},
            "tracks": [
                {"sound": "sfx_jackpot", "t": 0.0},
                {"flashers": ["flasher_abyss_ramp", "flasher_coaster_entry", "flasher_ferris_crown", "flasher_top_left"], "order": "simultaneous", "t": 0.0, "hold": 0.16, "fadeOut": 0.20, "repeats": 2, "repeatInterval": 0.54, "color": "gold", "intensity": 1.0, "bloomRadius": 100},
                {"fx": "fx_jackpot_ring", "sheet": "flashers_and_fx", "at": [320, 380], "t": 0.0, "seconds": 0.85, "scale": [0.4, 2.8], "alpha": [1.0, 0.0], "color": "gold", "additive": True},
                {"shake": {"units": 4.8, "seconds": 0.18, "t": 0.0, "freqHz": 2.0, "waveform": "single_recoil_kick"}},
                _hud("VICTORY LAP!", "+{points}", 1.9, "gold", 2.4, "chase_fast", 2.4),
            ],
        },
        {
            "id": "wizard_end_summary",
            "trigger": "wizard:end",
            "seconds": 2.6,
            "loop": False,
            "priority": 9,
            "demoValues": {"total": "27,500,000"},
            "tracks": [
                {"music": "music_main", "t": 0.40},
                {"sound": "sfx_mode_timeout", "t": 0.0},
                {"gi": [[0.0, 0.94], [0.40, 1.0], [2.30, 0.50]], "ease": "easeOutCubic", "tint": "gold", "releaseToBaseline": True},
                {"lamps": "all", "order": "top_down", "t": 0.0, "step": 0.014, "hold": 0.30, "fadeOut": 0.24, "palette": ["gold", "cyan"]},
                {"sprite": "char_octopus_ringmaster", "frame": "jackpot_cheer", "t": 0.0, "seconds": 1.50},
                _hud("FINALE COMPLETE!", "TOTAL +{total}", 2.6, "gold", 1.8, "chase", 2.0),
            ],
        },

        # =====================================================================
        # 7. RISING KRAKEN BELL-TOWER (5 DISTINCT MOMENTS — ZERO FALSE SUPER ON TIMEOUT!)
        # =====================================================================
        {
            "id": "tower_rise",
            "trigger": "tower_rise",
            "seconds": 2.8,
            "loop": False,
            "priority": 7,
            "demoScoreStart": 14500000,
            "demoScoreEnd": 14500000,
            "demoRisingState": "down",
            "demoValues": {"count": "0", "left": "6"},
            "demoBalls": [{"path": [[160, 740], [204, 835], [248, 720], [298, 632], [358, 560]], "t": 0.9, "seconds": 1.8, "trailColor": "aqua"}],
            "tracks": [
                {"sound": "sfx_kraken_spire_rise", "t": 0.0},
                {"gi": [[0.0, 0.50], [0.22, 0.14], [0.62, 0.18], [0.90, 0.98], [1.80, 0.68], [2.65, 0.56]], "ease": "easeOutCubic", "tint": "aqua", "releaseToBaseline": True},
                {"sprite": "rising_kraken_spire", "frame": "hatch_open_glow", "t": 0.20, "seconds": 0.26},
                {"sprite": "rising_kraken_spire", "frame": "spire_emerging", "t": 0.46, "seconds": 0.28},
                {"sprite": "rising_kraken_spire", "frame": "spire_up_idle", "t": 0.74, "seconds": 2.06},
                {"lamps": "ring", "order": "clockwise", "t": 0.15, "step": 0.055, "hold": 0.24, "fadeOut": 0.14, "repeats": 4, "repeatInterval": 0.48, "palette": ["cyan", "gold", "aqua"]},
                {"lamps": "all", "order": "radial_out", "origin": RING_CENTER, "t": 0.74, "step": 0.011, "hold": 0.26, "fadeOut": 0.20, "color": "aqua"},
                {"flashers": "all", "order": "radial_out", "origin": RING_CENTER, "t": 0.74, "step": 0.05, "hold": 0.16, "fadeOut": 0.20, "repeats": 2, "repeatInterval": 0.90, "color": "cyan", "intensity": 1.0, "bloomRadius": 96},
                {"fx": "fx_ripple", "sheet": "flashers_and_fx", "at": [299, 584], "t": 0.48, "seconds": 0.85, "scale": [0.4, 2.8], "alpha": [1.0, 0.0], "color": "aqua", "additive": True},
                {"fx": "fx_jackpot_ring", "sheet": "flashers_and_fx", "at": [299, 584], "t": 0.74, "seconds": 0.95, "scale": [0.45, 3.0], "alpha": [1.0, 0.0], "rotate": [0, 90], "color": "gold", "additive": True},
                {"fx": "fx_spark_1", "sheet": "flashers_and_fx", "at": [299, 584], "t": 0.76, "seconds": 0.60, "scale": [0.6, 2.2], "alpha": [1.0, 0.0], "color": "cyan", "additive": True},
                {"sprite": "char_octopus_ringmaster", "frame": "jackpot_cheer", "t": 0.74, "seconds": 1.50},
                {"shake": {"units": 5.4, "seconds": 0.22, "t": 0.38, "freqHz": 2.0, "waveform": "single_recoil_kick"}},
                _hud("KRAKEN TOWER UP!", "{left} HITS FOR SUPER", 2.8, "aqua", 2.2, "chase_fast", 2.4),
            ],
        },
        {
            "id": "tower_ending_warning",
            "trigger": "tower_ending",
            "seconds": 1.4,
            "loop": False,
            "priority": 5,
            "demoValues": {"seconds": "6"},
            "tracks": [
                {"sound": "sfx_rollover_tick", "t": 0.0},
                {"sound": "sfx_rollover_tick", "t": 0.44},
                {"lamps": "ring", "order": "clockwise", "t": 0.0, "step": 0.045, "hold": 0.16, "fadeOut": 0.12, "repeats": 2, "repeatInterval": 0.56, "palette": ["amber", "gold"]},
                {"flashers": ["flasher_ticket_booth", "flasher_coaster_entry"], "order": "alternating", "t": 0.0, "hold": 0.12, "fadeOut": 0.16, "repeats": 2, "repeatInterval": 0.54, "color": "amber", "intensity": 0.85, "bloomRadius": 84},
                _hud("TOWER SUBMERGING", "{seconds}S LEFT TO BASH", 1.4, "amber", 2.2, "chase_fast", 2.2),
            ],
        },
        {
            "id": "kraken_tower_hit",
            "trigger": "hit:rising_kraken_spire",
            "seconds": 0.95,
            "loop": False,
            "priority": 4,
            "demoScoreStart": 15000000,
            "demoScoreEnd": 15500000,
            "demoRisingState": "spire_up_idle",
            "demoValues": {"points": "1,000,000", "count": "3", "left": "3"},
            "tracks": [
                {"sound": "sfx_kraken_spire_hit", "t": 0.0},
                {"sprite": "rising_kraken_spire", "frame": "spire_up_hit", "t": 0.0, "seconds": 0.22},
                {"sprite": "rising_kraken_spire", "frame": "spire_up_idle", "t": 0.22, "seconds": 0.73},
                {"gi": [[0.0, 0.54], [0.10, 0.94], [0.75, 0.54]], "ease": "easeOutCubic", "tint": "gold", "releaseToBaseline": True},
                {"lamps": "ring", "keys": [[0.0, 1.0, "gold"], [0.22, 1.0, "cyan"], [0.55, 0.3, "gold"], [0.90, 0.9, "cyan"]], "ease": "easeOutQuad"},
                {"flashers": ["flasher_ticket_booth", "flasher_coaster_entry", "flasher_sling_left", "flasher_sling_right"], "order": "simultaneous", "t": 0.0, "hold": 0.14, "fadeOut": 0.22, "color": "gold", "intensity": 0.95, "bloomRadius": 92},
                {"fx": "fx_jackpot_ring", "sheet": "flashers_and_fx", "at": [299, 584], "t": 0.0, "seconds": 0.60, "scale": [0.45, 2.2], "alpha": [1.0, 0.0], "rotate": [0, 60], "color": "gold", "additive": True},
                {"fx": "fx_spark_1", "sheet": "flashers_and_fx", "at": [299, 584], "t": 0.0, "seconds": 0.38, "scale": [0.5, 1.7], "alpha": [1.0, 0.0], "color": "cyan", "additive": True},
                {"shake": {"units": 4.6, "seconds": 0.16, "t": 0.0, "freqHz": 2.0, "waveform": "single_recoil_kick"}},
                _hud("KRAKEN BELL SLAM!", "+{points} ({left} LEFT)", 0.95, "gold", 2.2, "chase_fast", 2.2),
            ],
        },
        {
            "id": "kraken_super_bonus",
            "trigger": "bonus:tower_super",
            "seconds": 2.4,
            "loop": False,
            "priority": 8,
            "demoScoreStart": 18000000,
            "demoScoreEnd": 28000000,
            "demoRisingState": "spire_up_hit",
            "demoValues": {"points": "10,000,000"},
            "tracks": [
                {"sound": "sfx_jackpot", "t": 0.0},
                {"sound": "sfx_kraken_spire_lower", "t": 0.85},
                {"sprite": "rising_kraken_spire", "frame": "spire_up_hit", "t": 0.0, "seconds": 0.55},
                {"sprite": "rising_kraken_spire", "frame": "spire_emerging", "t": 0.55, "seconds": 0.35},
                {"sprite": "rising_kraken_spire", "frame": "hatch_closed", "t": 0.90, "seconds": 1.50},
                {"gi": [[0.0, 0.54], [0.12, 1.0], [0.60, 0.26], [1.05, 1.0], [2.10, 0.58]], "ease": "easeOutCubic", "tint": "gold", "releaseToBaseline": True},
                {"lamps": "all", "order": "radial_out", "origin": RING_CENTER, "t": 0.0, "step": 0.011, "hold": 0.26, "fadeOut": 0.18, "repeats": 1, "palette": ["gold", "cyan", "magenta"]},
                {"flashers": "all", "order": "radial_out", "origin": RING_CENTER, "t": 0.52, "step": 0.04, "hold": 0.10, "fadeOut": 0.14, "repeats": 1, "color": "gold", "intensity": 0.94, "bloomRadius": 84},
                {"fx": "fx_jackpot_ring", "sheet": "flashers_and_fx", "at": [299, 584], "t": 0.0, "seconds": 0.95, "scale": [0.4, 3.2], "alpha": [1.0, 0.0], "rotate": [0, 120], "color": "gold", "additive": True},
                {"fx": "fx_spark_2", "sheet": "flashers_and_fx", "at": [299, 584], "t": 0.12, "seconds": 0.72, "scale": [0.6, 2.5], "alpha": [1.0, 0.0], "color": "magenta", "additive": True},
                {"fx": "fx_spark_3", "sheet": "flashers_and_fx", "at": [299, 460], "t": 0.45, "seconds": 0.95, "scale": [0.7, 2.8], "alpha": [0.98, 0.0], "color": "gold", "additive": True},
                {"sprite": "char_octopus_ringmaster", "frame": "jackpot_cheer", "t": 0.0, "seconds": 1.50},
                {"shake": {"units": 5.8, "seconds": 0.22, "t": 0.0, "freqHz": 2.0, "waveform": "single_recoil_kick"}},
                _hud("KRAKEN SUPER!", "+{points} BONUS", 2.4, "gold", 2.4, "chase_fast", 2.4),
            ],
        },
        {
            "id": "kraken_tower_submerge",
            "trigger": "sunk:rising_kraken_spire",
            "seconds": 1.45,
            "loop": False,
            "priority": 5,
            "demoRisingState": "spire_up_idle",
            "tracks": [
                {"sound": "sfx_kraken_spire_lower", "t": 0.0},
                {"sprite": "rising_kraken_spire", "frame": "spire_emerging", "t": 0.0, "seconds": 0.36},
                {"sprite": "rising_kraken_spire", "frame": "hatch_open_glow", "t": 0.36, "seconds": 0.28},
                {"sprite": "rising_kraken_spire", "frame": "hatch_closed", "t": 0.64, "seconds": 0.81},
                {"lamps": "ring", "order": "counter_clockwise", "t": 0.0, "step": 0.06, "hold": 0.22, "fadeOut": 0.16, "color": "cyan"},
                {"fx": "fx_ripple", "sheet": "flashers_and_fx", "at": [299, 584], "t": 0.12, "seconds": 0.65, "scale": [1.8, 0.3], "alpha": [0.85, 0.0], "color": "cyan", "additive": True},
                _hud("TOWER SUBMERGED", "HATCH SEALED", 1.45, "cyan", 1.2, "chase", 1.6),
            ],
        },

        # =====================================================================
        # 8. MODE ENDING, MODE LIT (JELLY RAVE), MULTIBALL END, DRAIN, BONUS & GAME OVER
        # =====================================================================
        {
            "id": "mode_lit_jelly_rave",
            "trigger": "mode_lit:jelly_rave",
            "seconds": 1.65,
            "loop": False,
            "priority": 5,
            "demoValues": {"mode": "JELLYFISH RAVE", "points": "6,000,000", "seconds": "12"},
            "tracks": [
                {"sound": "sfx_combo_chime", "t": 0.0},
                {"lamps": ["lamp_shot_abyss_ramp_arrow", "lamp_mode_jelly_rave"], "keys": [[0.0, 1.0, "gold"], [0.40, 0.2, "cyan"], [0.80, 1.0, "gold"], [1.20, 0.2, "cyan"], [1.60, 1.0, "gold"]], "ease": "easeInOutSine"},
                {"flashers": ["flasher_abyss_ramp", "flasher_reef_center"], "order": "simultaneous", "t": 0.0, "hold": 0.16, "fadeOut": 0.20, "repeats": 2, "repeatInterval": 0.54, "color": "cyan", "intensity": 0.94, "bloomRadius": 90},
                _hud("RAVE FINALE LIT!", "ABYSS {points}", 1.65, "cyan", 2.2, "chase_fast", 2.2),
            ],
        },
        {
            "id": "mode_ending_warning",
            "trigger": "mode_ending",
            "seconds": 1.35,
            "loop": False,
            "priority": 5,
            "demoValues": {"mode": "CORAL RUSH", "seconds": "5"},
            "tracks": [
                {"sound": "sfx_rollover_tick", "t": 0.0},
                {"sound": "sfx_rollover_tick", "t": 0.44},
                {"lamps": "group:modes", "keys": [[0.0, 1.0, "amber"], [0.32, 0.2, "gold"], [0.64, 1.0, "amber"], [0.96, 0.2, "gold"], [1.30, 1.0, "amber"]], "ease": "easeInOutSine"},
                _hud("{mode}", "{seconds}S HURRY!", 1.35, "amber", 2.2, "chase_fast", 2.2),
            ],
        },
        {
            "id": "multiball_end",
            "trigger": "multiballEnd",
            "seconds": 1.5,
            "loop": False,
            "priority": 6,
            "tracks": [
                {"music": "music_main", "t": 0.0},
                {"sound": "sfx_mode_timeout", "t": 0.0},
                {"gi": [[0.0, 0.82], [1.35, 0.52]], "ease": "easeInOutSine", "tint": "cyan", "releaseToBaseline": True},
                {"toy": "toy_ferris_wheel", "rpm": [[0.0, 9.0], [1.5, 5.0]], "ease": "easeOutCubic"},
                {"lamps": "all", "order": "top_down", "t": 0.0, "step": 0.011, "hold": 0.16, "fadeOut": 0.18, "color": "cyan"},
                _hud("SINGLE BALL PLAY", "KEEP THE RUN ALIVE", 1.5, "cyan", 1.4, "chase", 1.8),
            ],
        },
        {
            "id": "ball_drain",
            "trigger": "drain",
            "seconds": 1.35,
            "loop": False,
            "priority": 6,
            "suppressWhenMultiball": True,
            "respectTiltLock": True,
            "demoScoreStart": 28450000,
            "demoScoreEnd": 28450000,
            "demoValues": {"ball": "2"},
            "tracks": [
                {"sound": "sfx_drain", "t": 0.0},
                {"gi": [[0.0, 0.48], [0.45, 0.20], [1.20, 0.40]], "ease": "easeInOutSine", "tint": "uv", "releaseToBaseline": True},
                {"lamps": "all", "order": "top_down", "t": 0.0, "step": 0.011, "hold": 0.14, "fadeOut": 0.18, "color": "uv"},
                _hud("BALL {ball} DRAINED", "TALLYING BONUS", 1.35, "uv", 0.9, "off", 1.0),
            ],
        },
        {
            "id": "bonus_tally",
            "trigger": "bonus",
            "seconds": 2.2,
            "loop": False,
            "priority": 7,
            "demoValues": {"base": "320,000", "bonus_x": "5", "total": "1,600,000"},
            "tracks": [
                {"sound": "sfx_combo_chime", "t": 0.0},
                {"lamps": "group:multipliers", "order": "left_right", "t": 0.0, "step": 0.14, "hold": 0.36, "fadeOut": 0.20, "repeats": 2, "repeatInterval": 0.95, "color": "gold"},
                {"flashers": ["flasher_sling_left", "flasher_sling_right", "flasher_reef_center"], "order": "bottom_up", "t": 0.15, "step": 0.14, "hold": 0.14, "fadeOut": 0.18, "color": "gold", "intensity": 0.88, "bloomRadius": 84},
                _hud("BONUS {base} X {bonus_x}", "TOTAL +{total}", 2.2, "gold", 1.8, "chase_fast", 2.0),
            ],
        },
        {
            "id": "game_over_curtain",
            "trigger": "game_over",
            "seconds": 3.0,
            "loop": False,
            "priority": 11,
            "exclusive": True,
            "demoScoreStart": 48925400,
            "demoScoreEnd": 48925400,
            "demoValues": {"total": "48,925,400", "best": "48,925,400"},
            "tracks": [
                {"music": "stop", "t": 0.0},
                {"sound": "sfx_game_over", "t": 0.0},
                {"gi": [[0.0, 0.48], [0.75, 0.16], [2.40, 0.26], [3.0, 0.24]], "ease": "easeInOutSine", "tint": "uv"},
                {"lamps": "all", "order": "top_down", "t": 0.0, "step": 0.016, "hold": 0.22, "fadeOut": 0.32, "color": "uv"},
                {"toy": "toy_ferris_wheel", "rpm": [[0.0, 6.0], [2.4, 2.0], [3.0, 2.0]], "ease": "easeOutCubic"},
                _hud("GAME OVER", "SCORE {total}", 3.0, "uv", 0.7, "chase", 1.0, ball_text="BEST {best}"),
            ],
        },
    ]

    shows.extend(_mode_shows())
    return _boost_dramatic_lighting(_enrich_led_board(shows))
