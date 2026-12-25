#!/usr/bin/env python3
"""120 Hz Soup-to-Nuts Menu & HUD Motion Choreography + 30 FPS Reference Renderer.

Owns:
  1. `build_table_themes_motion_and_shows()` — produces exact, continuous-curve 120 Hz
     `tableThemes`, `motion`, and `shows` specifications for `ui.json` (v5.1), covering
     all 4 tables (Flight Academy, Abyss Carnival, Molten Sugar Kingdom, Voltage Fang Festival),
     every menu screen/transition/control/celebration, and all 4 gameplay HUD kinetic reactions.
  2. `render_motion_sequences()` — renders 5 crisp 30 fps numbered JPEG reference sequences
     strictly from `ui.json` + exported PNGs + `motion.json` audio sync manifest (kept outside git).

Zero private paths or hardcoded user directories appear in this file.
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image, ImageChops, ImageEnhance, ImageFilter

HERE = Path(__file__).resolve().parent
EXPORT = HERE / "export"
TABLES_DIR = HERE.parent / "tables"


# =============================================================================
# CONTINUOUS 120 HZ EASING CURVES (EVALUATED AT ANY t IN [0, 1])
# =============================================================================

def clamp01(t: float) -> float:
    return 0.0 if t <= 0.0 else (1.0 if t >= 1.0 else t)


def ease_linear(t: float) -> float:
    return clamp01(t)


def ease_out_cubic(t: float) -> float:
    t = clamp01(t)
    return 1.0 - (1.0 - t) ** 3


def ease_in_cubic(t: float) -> float:
    t = clamp01(t)
    return t ** 3


def ease_in_out_cubic(t: float) -> float:
    t = clamp01(t)
    return 4.0 * t * t * t if t < 0.5 else 1.0 - ((-2.0 * t + 2.0) ** 3) / 2.0


def ease_out_quart(t: float) -> float:
    t = clamp01(t)
    return 1.0 - (1.0 - t) ** 4


def ease_out_expo(t: float) -> float:
    t = clamp01(t)
    return 1.0 if t >= 1.0 else 1.0 - (2.0 ** (-10.0 * t))


def ease_in_out_sine(t: float) -> float:
    t = clamp01(t)
    return -(math.cos(math.pi * t) - 1.0) / 2.0


def ease_out_back(t: float, overshoot: float = 1.70158) -> float:
    t = clamp01(t)
    c3 = overshoot + 1.0
    return 1.0 + c3 * ((t - 1.0) ** 3) + overshoot * ((t - 1.0) ** 2)


def lerp(a: float, b: float, u: float) -> float:
    return a + (b - a) * u


def lerp_rgb(c1: tuple[int, int, int], c2: tuple[int, int, int], u: float) -> tuple[int, int, int]:
    u = clamp01(u)
    return (
        int(round(lerp(c1[0], c2[0], u))),
        int(round(lerp(c1[1], c2[1], u))),
        int(round(lerp(c1[2], c2[2], u))),
    )


def seg(t: float, t0: float, t1: float) -> float:
    if t1 <= t0:
        return 1.0 if t >= t0 else 0.0
    return clamp01((t - t0) / (t1 - t0))


# =============================================================================
# COMPLETE MACHINE-READABLE 120 HZ CHOREOGRAPHY SPECIFICATION FOR `ui.json`
# =============================================================================

def build_table_themes_motion_and_shows() -> tuple[dict[str, Any], dict[str, Any], list[dict[str, Any]]]:
    """Return `(tableThemes, motion, shows)` ready to merge into `ui.json` v5.1."""

    table_themes: dict[str, Any] = {
        "flight_academy": {
            "title": "FLIGHT ACADEMY",
            "primaryRgb": [46, 200, 255],
            "secondaryRgb": [255, 184, 48],
            "accentRgb": [160, 245, 255],
            "ambientWashRgb": [26, 120, 255],
            "bulbChaseRgbA": [255, 210, 110],
            "bulbChaseRgbB": [70, 225, 255],
            "hudRimPulseRgb": [46, 210, 255],
            "menuPreviewGlowAlpha": 0.44,
        },
        "abyss_carnival": {
            "title": "ABYSS CARNIVAL",
            "primaryRgb": [0, 240, 255],
            "secondaryRgb": [255, 58, 216],
            "accentRgb": [110, 255, 232],
            "ambientWashRgb": [0, 195, 255],
            "bulbChaseRgbA": [0, 245, 255],
            "bulbChaseRgbB": [255, 72, 220],
            "hudRimPulseRgb": [0, 238, 255],
            "menuPreviewGlowAlpha": 0.48,
        },
        "molten_sugar_kingdom": {
            "title": "MOLTEN SUGAR KINGDOM",
            "primaryRgb": [255, 106, 26],
            "secondaryRgb": [255, 210, 63],
            "accentRgb": [255, 155, 90],
            "ambientWashRgb": [255, 86, 12],
            "bulbChaseRgbA": [255, 125, 32],
            "bulbChaseRgbB": [255, 228, 92],
            "hudRimPulseRgb": [255, 118, 28],
            "menuPreviewGlowAlpha": 0.48,
        },
        "neon_monster_jam": {
            "title": "VOLTAGE FANG FESTIVAL",
            "primaryRgb": [168, 60, 255],
            "secondaryRgb": [24, 242, 255],
            "accentRgb": [255, 232, 56],
            "ambientWashRgb": [146, 44, 255],
            "bulbChaseRgbA": [182, 72, 255],
            "bulbChaseRgbB": [255, 235, 68],
            "hudRimPulseRgb": [172, 66, 255],
            "menuPreviewGlowAlpha": 0.50,
        },
    }

    motion: dict[str, Any] = {
        "schemaVersion": "2.0",
        "authoritativeMenuMotionSource": "motion_and_menuTransitions",
        "menuShowsAreMirroredSummaryOnly": True,
        "fxScaleReferenceRule": (
            "Every v5.20 effect defines an explicit relative base size (`sizeNormOfElementMinDim`, "
            "`sizeNormOfCanvasMinDim`, `baseSizeNormOfElementWidth`, `baseSizeNormOfElementHeight`, "
            "`widthNormOfElement`, or `sizePt`): `scale = 1.0` means `drawnSize = baseSize` "
            "(`drawnSize = baseSize * scale`). Any legacy effect omitting a relative base size uses "
            "`128 pt` as `scale = 1.0` (256 px cell / 2 px-per-pt)."
        ),
        "overlap": {"policyFile": "show_overlap_policy.json"},
        "targetRefreshHz": 120,
        "frameBudgetMs": 8.33,
        "maxFlashHz": 2.2,
        "seizureSafetyRule": (
            "No large-area light, rim pulse, bulb chase, or armed indicator ever exceeds 2.2 Hz "
            "(strictly below the 3.0 Hz safety ceiling). Every continuous property is evaluated "
            "per frame from parametric easing curves so motion stays silky at 120 Hz on all devices."
        ),
        "performanceGuidance120Hz": (
            "Keep full-screen translucent overlays to at most 1 midnight dim veil plus 1 localized "
            "additive radial glow (`fx_bloom_orb`) per frame; avoid stacking multiple full-screen blurs. "
            "Crossfade multi-frame bulb/glint sprites continuously between frames at 120 Hz."
        ),
        "easingCurves": {
            "linear": "t",
            "easeOutCubic": "1 - (1 - t)^3",
            "easeInCubic": "t^3",
            "easeInOutCubic": "t < 0.5 ? 4*t^3 : 1 - (-2*t + 2)^3 / 2",
            "easeOutQuart": "1 - (1 - t)^4",
            "easeOutExpo": "t == 1 ? 1 : 1 - 2^(-10*t)",
            "easeInOutSine": "-(cos(pi * t) - 1) / 2",
            "easeOutBack": "1 + (s + 1)*(t - 1)^3 + s*(t - 1)^2 (default s=1.70158; per-motion easingOvershoot overrides s)",
            "springCrisp": "critically_damped_spring(stiffness=340, damping=36.88)",
            "springPlayful": "underdamped_spring(stiffness=280, damping=18)",
        },
        "reduceMotionPolicy": {
            "replaceSlidesAndBacksWith": "clean alpha crossfade <= 0.20s",
            "disableCometTrailsAndConfetti": True,
            "disableScorePopOverScale": 1.04,
            "bulbChaseMode": "static warm frame 1 at alpha 0.65",
            "neonRimPulseMode": "slow 0.4 Hz sine breath between alpha 0.25 and 0.45",
            "curtainTransitionMode": "0.24s midnight veil crossfade",
        },
        "title_intro": {
            "bloomDurationSec": 0.45,
            "durationSec": 3.00,
            "skippable": True,
            "seamlessFromLaunchScreen": True,
            "handsOffTo": "title_ambient",
            "soundTriggers": [
                {"t": 0.00, "sound": "sfx_title_intro.wav", "gain": 0.92},
                {"t": 0.25, "music": "music_menu_theme.wav", "fadeInSec": 0.90},
            ],
            "voiceTriggers": [
                {"t": 0.30, "voice": "vo_multiball_academy"},
            ],
            "elements": {
                "backdrop": {
                    "t0": 0.00, "t1": 0.45, "easing": "easeOutCubic",
                    "alpha": [1.0, 1.0], "scale": [1.02, 1.00],
                    "launchScreenFadeOut": {
                        "t0": 0.00, "t1": 0.28, "easing": "easeOutCubic",
                        "alpha": [0.52, 0.0],
                        "reduceMotion": {"t0": 0.00, "t1": 0.20, "alpha": [1.0, 0.0]},
                    },
                    "handoffNote": "Conservatory backdrop stays locked 1:1 from iosLaunchScreen while the static launch screen fades out cleanly over 0.00..0.28 s with zero flash.",
                },
                "title_logo": {
                    "t0": 0.00, "t1": 0.40, "easing": "easeOutCubic",
                    "fromLaunchCrestCenterY": True, "launchCrestNormY": 0.44,
                    "scale": [1.08, 1.00], "alpha": [1.0, 1.0],
                },
                "title_logo_sheen": {
                    "t0": 0.30, "t1": 1.05, "easing": "easeInOutSine",
                    "anchorElement": "title_logo",
                    "asset": "export/anim_logo_sheen.png",
                    "widthNormOfElementHeight": 1.35, "heightNormOfElementHeight": 1.15,
                    "normX": [-0.35, 1.35], "normY": 0.50,
                    "alpha": [0.0, 0.88, 0.0], "additive": True,
                },
                "carousel_stage": {
                    "t0": 0.08, "t1": 0.45, "easing": "easeOutBack", "easingOvershoot": 1.20,
                    "targets": ["card_hero", "card_prev", "card_next", "btn_prev_table", "btn_next_table"],
                    "offsetYPt": [26.0, 0.0], "scale": [0.92, 1.00], "alpha": [0.0, 1.0],
                },
                "buttons_stagger": {
                    "order": ["btn_continue", "btn_new_game", "btn_play", "btn_scores", "btn_howto", "btn_settings", "btn_about"],
                    "startSec": 0.14, "staggerSec": 0.045, "itemDurSec": 0.28,
                    "easing": "easeOutBack", "easingOvershoot": 1.10,
                    "offsetYPt": [18.0, 0.0], "scale": [0.95, 1.00], "alpha": [0.0, 1.0],
                },
                "ambient_tail": {
                    "t0": 0.45, "t1": 3.00,
                    "activates": "title_ambient",
                },
            },
            "reduceMotion": {"durationSec": 0.20, "mode": "all_alpha_fade"},
        },
        "title_ambient": {
            "durationSec": 6.00,
            "loop": True,
            "maxFlashHz": 2.0,
            "tracks": {
                "marquee_perimeter_bulbs": {
                    "anchorElement": "card_hero",
                    "asset": "export/anim_bulb_glow.png",
                    "bulbCentersRef": "menuAnimations.items[id=marquee_bulb_chase].bulbCentersNormInTableCardFrame",
                    "bulbCount": 13,
                    "bulbSizeNormOfCardWidth": [0.066, 0.094],
                    "chaseStepHz": 2.0,
                    "phaseOffsetSec": 0.077,
                    "smoothFrameCrossfade120Hz": True,
                    "alphaRange": [0.35, 1.00],
                    "colorRefs": ["tableThemes.<activeTableId>.bulbChaseRgbA", "tableThemes.<activeTableId>.bulbChaseRgbB"],
                },
                "neon_tube_breath": {
                    "sprite": "fx_bloom_orb",
                    "zLayer": "behind_anchor_element",
                    "zOrderNote": "Render behind anchorElement (behind card_hero and title_logo, over backdrop) so the neon halo radiates outward around the frame without bleaching the backglass painting.",
                    "cycleSec": 3.0,
                    "hz": 0.333,
                    "easing": "easeInOutSine",
                    "alphaRange": [0.14, 0.30],
                    "additive": True,
                    "anchors": [
                        {
                            "id": "logo_neon_halo",
                            "anchorElement": "title_logo",
                            "zLayer": "behind_anchor_element",
                            "normCenterInElement": [0.50, 0.50],
                            "widthNormOfElement": 1.32,
                            "heightNormOfElement": 1.85,
                            "colorRgb": [46, 195, 255],
                            "alphaRange": [0.12, 0.26],
                            "phaseOffsetSec": 0.00,
                        },
                        {
                            "id": "hero_card_tube_halo",
                            "anchorElement": "card_hero",
                            "zLayer": "behind_anchor_element",
                            "normCenterInElement": [0.50, 0.48],
                            "widthNormOfElement": 1.55,
                            "heightNormOfElement": 1.55,
                            "colorRef": "tableThemes.<activeTableId>.ambientWashRgb",
                            "alphaRange": [0.18, 0.34],
                            "phaseOffsetSec": 0.75,
                        },
                    ],
                },
                "ambient_sparkle_motes": {
                    "sprite": "fx_spark_burst",
                    "anchorSpace": "usableRect",
                    "count": 8,
                    "cycleSec": 3.20,
                    "driftYNormPerCycle": -0.095,
                    "swayAmpXNorm": 0.012,
                    "swayCyclesPerCycle": 1.0,
                    "alphaCurve": "peakAlpha * sin(pi * phase)",
                    "additive": True,
                    "motes": [
                        {"id": 0, "startNorm": [0.10, 0.28], "phaseOffsetNorm": 0.000, "sizeNormOfUsableMinDim": 0.036, "peakAlpha": 0.46, "tintRef": "tableThemes.<activeTableId>.primaryRgb"},
                        {"id": 1, "startNorm": [0.90, 0.30], "phaseOffsetNorm": 0.125, "sizeNormOfUsableMinDim": 0.042, "peakAlpha": 0.50, "tintRef": "tableThemes.<activeTableId>.secondaryRgb"},
                        {"id": 2, "startNorm": [0.14, 0.52], "phaseOffsetNorm": 0.250, "sizeNormOfUsableMinDim": 0.034, "peakAlpha": 0.42, "tintRef": "tableThemes.<activeTableId>.accentRgb"},
                        {"id": 3, "startNorm": [0.86, 0.54], "phaseOffsetNorm": 0.375, "sizeNormOfUsableMinDim": 0.048, "peakAlpha": 0.52, "tintRef": "tableThemes.<activeTableId>.primaryRgb"},
                        {"id": 4, "startNorm": [0.09, 0.72], "phaseOffsetNorm": 0.500, "sizeNormOfUsableMinDim": 0.040, "peakAlpha": 0.44, "tintRef": "tableThemes.<activeTableId>.secondaryRgb"},
                        {"id": 5, "startNorm": [0.91, 0.70], "phaseOffsetNorm": 0.625, "sizeNormOfUsableMinDim": 0.035, "peakAlpha": 0.48, "tintRef": "tableThemes.<activeTableId>.accentRgb"},
                        {"id": 6, "startNorm": [0.22, 0.20], "phaseOffsetNorm": 0.750, "sizeNormOfUsableMinDim": 0.032, "peakAlpha": 0.40, "tintRef": "tableThemes.<activeTableId>.primaryRgb"},
                        {"id": 7, "startNorm": [0.78, 0.22], "phaseOffsetNorm": 0.875, "sizeNormOfUsableMinDim": 0.044, "peakAlpha": 0.54, "tintRef": "tableThemes.<activeTableId>.secondaryRgb"},
                    ],
                },
                "periodic_logo_sheen": {
                    "anchorElement": "title_logo",
                    "asset": "export/anim_logo_sheen.png",
                    "triggerSec": 4.60, "durSec": 0.85,
                    "widthNormOfElementHeight": 1.35, "heightNormOfElementHeight": 1.15,
                    "normX": [-0.35, 1.35], "normY": 0.50,
                    "alpha": [0.0, 0.82, 0.0], "easing": "easeInOutSine", "additive": True,
                },
                "crest_glint_twinkle": {
                    "anchorElement": "title_logo",
                    "sprite": "fx_glint_flare",
                    "triggerTimesSec": [1.80, 4.95],
                    "anchorsNormInElement": [[0.82, 0.24], [0.18, 0.72]],
                    "durSec": 0.55,
                    "baseSizeNormOfElementHeight": 0.62,
                    "scale": [0.15, 0.68, 0.0],
                    "alpha": [0.0, 0.92, 0.0],
                    "angleDeg": [0.0, 35.0],
                    "tintRgb": [255, 245, 190],
                    "additive": True,
                },
            },
            "reduceMotion": {
                "bulbFrame": 1, "bulbAlpha": 0.65,
                "motesCount": 0, "sheenEnabled": False, "crestGlintEnabled": False,
                "neonBreathHz": 0.0, "neonBreathAlpha": 0.20,
            },
        },
        "screen_transitions": {
            "title_to_table_select": {
                "deprecatedAlias": True, "durationSec": 0.0, "sound": None, "voice": None, "musicIncoming": None,
                "note": "Unified into Main Page carousel; zero-duration no-op alias.",
                "reduceMotion": {"durationSec": 0.0, "mode": "noop"},
            },
            "table_select_to_title": {
                "deprecatedAlias": True, "durationSec": 0.0, "sound": None, "voice": None, "musicIncoming": None,
                "note": "Unified into Main Page carousel; zero-duration no-op alias.",
                "reduceMotion": {"durationSec": 0.0, "mode": "noop"},
            },
            "push_subpage": {
                "durationSec": 0.26, "easing": "easeOutCubic",
                "outgoing": {"offsetXPt": [0.0, -36.0], "alpha": [1.0, 0.0]},
                "incoming": {"offsetXPt": [36.0, 0.0], "alpha": [0.0, 1.0]},
                "sound": "sfx_button_confirm.wav",
                "reduceMotion": {"durationSec": 0.15, "mode": "alpha_crossfade"},
            },
            "pop_to_caller": {
                "durationSec": 0.24, "easing": "easeOutCubic",
                "outgoing": {"offsetXPt": [0.0, 36.0], "alpha": [1.0, 0.0]},
                "incoming": {"offsetXPt": [-36.0, 0.0], "alpha": [0.0, 1.0]},
                "sound": "sfx_back_close.wav",
                "reduceMotion": {"durationSec": 0.15, "mode": "alpha_crossfade"},
            },
            "table_launch": {
                "nominalFastLoadDurationSec": 1.12,
                "showcaseReferenceDurationSec": 1.50,
                "skippable": False,
                "skipRule": (
                    "The table launch curtain close, async loading hold, and curtain open reveal are NOT skippable "
                    "by taps or key presses; menu inputs are ignored until the table finishes loading and opens "
                    "(or returns to the caller's error banner/dialog on load failure)."
                ),
                "asyncLoadingStateMachine": {
                    "skippable": False,
                    "startAsyncLoadAtSec": 0.00,
                    "buttonActuateSec": 0.14,
                    "wingCloseSec": 0.36,
                    "wingCloseEasing": "easeInOutCubic",
                    "minClosedHoldSec": 0.28,
                    "antiFlickerNote": (
                        "Even when a table finishes loading faster than wingCloseSec (0.36 s), the closed curtains "
                        "ALWAYS hold for at least minClosedHoldSec (0.28 s) so fast loads never flicker."
                    ),
                    "closedHoldVisual": {
                        "anchorSpace": "canvas",
                        "normPos": [0.50, 0.50],
                        "pinballAsset": "export/anim_pinball_spin.png",
                        "pinballSizePt": 72.0,
                        "continuousSpinDegPerSec": 360.0,
                        "seamAuraSprite": "fx_bloom_orb",
                        "seamAuraSizeNormOfCanvasMinDim": 0.90,
                        "seamAuraColorRef": "tableThemes.<launchingTableId>.primaryRgb",
                        "seamAuraPulseHz": 0.80,
                        "seamAuraAlphaRange": [0.22, 0.44],
                        "loopSound": "sfx_loading_spin.wav",
                    },
                    "showLoadingLabelAfterClosedSec": 0.35,
                    "loadingLabelFadeInSec": 0.18,
                    "loadingLabelUses": ["dialog_loading.loading_text"],
                    "loadingLabelMode": "overlay_centered_on_closed_curtains_without_extra_modal_frame",
                    "minLoadingLabelVisibleSec": 0.40,
                    "loadingLabelFadeOutSec": 0.12,
                    "wingOpenSec": 0.34,
                    "wingOpenEasing": "easeOutCubic",
                    "onLoadError": (
                        "Fade out spinner/label (0.12 s), open curtains back onto the Main Page (0.28 s), and "
                        "show the 4.5 s dismissible inline table_select_error banner above the card keeping the attempted table centered "
                        "with PLAY immediately re-enabled (per tableLoadErrorPolicy; blocking dialog_error is used only if PLAY AGAIN fails from Game Over or a saved slot is unavailable)."
                    ),
                },
                "phases": [
                    {"name": "button_actuate", "t0": 0.00, "t1": 0.14, "buttonState": "pressed",
                     "ringFx": {
                         "anchorElement": "<pressedLaunchButton>", "normCenterInElement": [0.50, 0.50],
                         "sprite": "fx_neon_ring", "t0": 0.00, "t1": 0.30, "durSec": 0.30,
                         "baseSizeNormOfElementHeight": 2.20,
                         "scale": [0.45, 1.85], "alpha": [0.95, 0.0],
                         "tintRef": "tableThemes.<launchingTableId>.primaryRgb",
                         "easing": "easeOutExpo", "additive": True,
                     },
                     "sound": "sfx_play_start.wav", "voice": "vo_play_ball"},
                    {"name": "card_punch_bloom", "t0": 0.08, "t1": 0.48, "easing": "easeOutBack", "easingOvershoot": 1.30,
                     "heroCardScale": [1.00, 1.15], "chromeFadeAlpha": [1.0, 0.0],
                     "themeBloomAlpha": [0.35, 0.80],
                     "bloomAnchorElement": "card_hero",
                     "bloomNormCenterInElement": [0.50, 0.50],
                     "bloomSprite": "fx_bloom_orb",
                     "bloomSizeNormOfElementMaxDim": [1.80, 2.35],
                     "bloomColorRef": "tableThemes.<launchingTableId>.ambientWashRgb",
                     "bloomAdditive": True,
                     "secondaryBloom": {
                         "anchorElement": "card_hero", "normCenterInElement": [0.50, 0.50],
                         "sprite": "fx_bloom_orb", "sizeNormOfElementMaxDim": 1.15,
                         "alphaRange": [0.16, 0.34],
                         "colorRef": "tableThemes.<launchingTableId>.secondaryRgb",
                         "additive": True,
                     }},
                    {"name": "curtain_close_and_seam_flare", "t0": 0.14, "t1": 0.50, "easing": "easeInOutCubic",
                     "leftWingNormX": [-0.55, 0.00], "rightWingNormX": [1.05, 0.50],
                     "sound": "sfx_transition_wings_close.wav",
                     "seamImpactAtSec": 0.48,
                     "seamFx": [
                         {"anchorSpace": "canvas", "normPos": [0.50, 0.50], "sprite": "fx_bloom_orb",
                          "durSec": 0.38, "sizeNormOfCanvasMinDim": 0.95, "scale": [0.75, 1.10],
                          "alpha": [0.0, 0.48, 0.0], "colorRef": "tableThemes.<launchingTableId>.primaryRgb", "additive": True},
                         {"anchorSpace": "canvas", "normPos": [0.50, 0.50], "sprite": "fx_glint_flare",
                          "durSec": 0.34, "sizeNormOfCanvasMinDim": 0.44, "scale": [0.40, 1.55, 0.0],
                          "alpha": [0.85, 0.0], "tintRgb": [255, 248, 210], "additive": True},
                         {"anchorSpace": "canvas", "normPos": [0.50, 0.50], "sprite": "fx_spark_burst",
                          "durSec": 0.36, "sizeNormOfCanvasMinDim": 0.36, "scale": [0.40, 1.25],
                          "alpha": [0.72, 0.0], "tintRef": "tableThemes.<launchingTableId>.secondaryRgb", "additive": True},
                     ]},
                    {"name": "async_load_hold_loop", "minHoldSec": 0.28, "showLabelAfterSec": 0.35, "minLabelVisibleSec": 0.40,
                     "anchorSpace": "canvas", "normPos": [0.50, 0.50],
                     "spinnerAsset": "export/anim_pinball_spin.png", "pinballSizePt": 72.0,
                     "continuousSpinDegPerSec": 360.0, "loopSound": "sfx_loading_spin.wav"},
                    {"name": "curtain_open_reveal", "durationSec": 0.34, "easing": "easeOutCubic",
                     "leftWingNormX": [0.00, -0.56], "rightWingNormX": [0.50, 1.06],
                     "playfieldRevealScale": [1.03, 1.00],
                     "sound": "sfx_transition_wings_open.wav"},
                ],
                "reduceMotion": {
                    "fadeToVeilSec": 0.22, "minHoldSec": 0.25, "showLabelAfterSec": 0.35,
                    "fadeToPlayfieldSec": 0.22, "mode": "midnight_veil_crossfade", "staticPinballFrame": 0,
                    "sound": "sfx_transition_curtain.wav",
                },
            },
            "dialog_open": {
                "durationSec": 0.20, "easing": "easeOutBack", "easingOvershoot": 1.35,
                "veilAlpha": [0.0, 0.72], "scale": [0.92, 1.00], "alpha": [0.0, 1.0],
                "edgeFlare": {
                    "anchorElement": "dialog_frame",
                    "fallbackAnchorElement": "console_cabinet",
                    "normPosInElement": [0.50, 0.14],
                    "sprite": "fx_glint_flare",
                    "t0": 0.08, "durSec": 0.24,
                    "sizeNormOfElementMinDim": 0.36,
                    "scale": [0.25, 1.15, 0.0],
                    "alpha": [0.0, 0.88, 0.0],
                    "angleDeg": [-18.0, 22.0],
                    "tintRgb": [255, 240, 170],
                    "additive": True,
                },
                "sound": "sfx_pause_open.wav",
                "reduceMotion": {"durationSec": 0.12, "mode": "alpha_fade", "edgeFlareEnabled": False},
            },
            "dialog_close": {
                "durationSec": 0.14, "easing": "easeInCubic",
                "veilAlpha": [0.72, 0.0], "scale": [1.00, 0.94], "alpha": [1.0, 0.0],
                "sound": "sfx_back_close.wav",
                "reduceMotion": {"durationSec": 0.10, "mode": "alpha_fade"},
            },
            "tab_switch": {
                "appliesTo": ["high_scores_table_tabs", "how_to_play_table_tabs", "about_section_tabs"],
                "actions": ["select_scores_table", "select_howto_table", "select_about_tab"],
                "countsPageTurnsAsTabSwitch": False,
                "durationSec": 0.18, "easing": "easeOutCubic",
                "directionRule": "Switching to a higher-index tab slides outgoing content 0 -> -18 pt while fading 1 -> 0 and incoming content +18 -> 0 pt while fading 0 -> 1 simultaneously; switching to a lower-index tab mirrors (outgoing 0 -> +18 pt, incoming -18 -> 0 pt).",
                "outgoing": {"offsetXPt": [0.0, -18.0], "offsetXPtByDir": {"next": [0.0, -18.0], "prev": [0.0, 18.0]}, "alpha": [1.0, 0.0]},
                "incoming": {"offsetXPt": [18.0, 0.0], "offsetXPtByDir": {"next": [18.0, 0.0], "prev": [-18.0, 0.0]}, "alpha": [0.0, 1.0]},
                "contentSlideXPt": [18.0, 0.0], "contentAlpha": [0.0, 1.0],
                "tabHighlightGlow": {
                    "anchorElement": "<newlySelectedTab>",
                    "normPosInElement": [0.50, 0.50],
                    "sprite": "fx_glint_flare",
                    "durSec": 0.22,
                    "sizeNormOfElementHeight": 2.10,
                    "scale": [0.25, 1.00, 0.0],
                    "alpha": [0.0, 0.90, 0.0],
                    "angleDeg": [-10.0, 20.0],
                    "tintRgb": [160, 248, 255],
                    "additive": True,
                },
                "sound": "sfx_page_turn.wav",
                "reduceMotion": {"durationSec": 0.10, "mode": "alpha_crossfade", "offsetXPt": [0.0, 0.0], "tabHighlightGlowEnabled": False},
            },
            "page_turn": {
                "appliesTo": ["how_to_play_pages", "about_licences_pages"],
                "actions": ["howto_page_step", "licence_page_step"],
                "countsAsTabSwitch": False,
                "durationSec": 0.16, "easing": "easeOutCubic",
                "directionRule": "next slides incoming content from +24 pt to 0 pt (outgoing 0 to -24 pt); prev mirrors (-24 pt to 0 pt, outgoing 0 to +24 pt).",
                "outgoing": {"offsetXPtByDir": {"next": [0.0, -24.0], "prev": [0.0, 24.0]}, "alpha": [1.0, 0.0]},
                "incoming": {"offsetXPtByDir": {"next": [24.0, 0.0], "prev": [-24.0, 0.0]}, "alpha": [0.0, 1.0]},
                "activePipGlint": {
                    "appliesTo": "how_to_play_pages",
                    "anchorElement": "howto_pip_<newPageIndex>",
                    "normPosInElement": [0.50, 0.50],
                    "sprite": "fx_glint_flare",
                    "sizeNormOfElementWidth": 2.60,
                    "durSec": 0.20,
                    "scale": [0.25, 0.95, 0.0],
                    "alpha": [0.0, 0.88, 0.0],
                    "tintRgb": [160, 248, 255],
                    "additive": True,
                },
                "sound": "sfx_page_turn.wav",
                "reduceMotion": {"durationSec": 0.10, "mode": "alpha_crossfade", "activePipGlintEnabled": False},
            },
            "pause_enter": {
                "durationSec": 0.20, "easing": "easeOutBack", "easingOvershoot": 1.25,
                "veilAlpha": [0.0, 0.69], "cabinetScale": [0.95, 1.00], "cabinetAlpha": [0.0, 1.0],
                "sound": "sfx_pause_open.wav",
                "reduceMotion": {"durationSec": 0.12, "mode": "alpha_fade"},
            },
            "pause_exit": {
                "durationSec": 0.16, "easing": "easeInCubic",
                "veilAlpha": [0.69, 0.0], "cabinetScale": [1.00, 0.95], "cabinetAlpha": [1.0, 0.0],
                "physicsFrozenDuringExit": True,
                "physicsResumesAt": "transition_complete",
                "sound": "sfx_pause_resume.wav",
                "reduceMotion": {"durationSec": 0.10, "mode": "alpha_fade", "physicsFrozenDuringExit": True},
            },
            "table_to_menu": {
                "appliesTo": ["pause_menu_main_menu", "pause_interrupted_main_menu", "game_over_main_menu", "game_over_pack_main_menu"],
                "skippable": False,
                "durationSec": 0.72,
                "closeDurationSec": 0.28, "holdSec": 0.12, "openDurationSec": 0.32,
                "easingClose": "easeInOutCubic", "easingOpen": "easeOutCubic",
                "leftWingNormX": [-0.55, 0.00, -0.56],
                "rightWingNormX": [1.05, 0.50, 1.06],
                "showLoadingSpinner": False,
                "soundClose": "sfx_transition_wings_close.wav",
                "soundOpen": "sfx_transition_wings_open.wav",
                "musicIncoming": "music_menu_theme.wav", "musicCrossfadeSec": 0.60,
                "reduceMotion": {"fadeToVeilSec": 0.12, "holdSec": 0.04, "fadeToMenuSec": 0.12, "mode": "midnight_veil_crossfade"},
            },
            "pause_new_game": {
                "appliesTo": ["pause_menu_new_game", "pause_interrupted_new_game"],
                "skippable": False,
                "durationSec": 0.68,
                "closeDurationSec": 0.26, "holdSec": 0.10, "openDurationSec": 0.32,
                "easingClose": "easeInOutCubic", "easingOpen": "easeOutCubic",
                "leftWingNormX": [-0.55, 0.00, -0.56],
                "rightWingNormX": [1.05, 0.50, 1.06],
                "pauseCabinetFadeOutSec": 0.16,
                "showLoadingSpinner": False,
                "soundClose": "sfx_transition_wings_close.wav",
                "soundOpen": "sfx_transition_wings_open.wav",
                "reduceMotion": {"fadeToVeilSec": 0.11, "holdSec": 0.04, "fadeToPlayfieldSec": 0.11, "mode": "midnight_veil_crossfade"},
            },
            "touch_guide_dismiss": {
                "appliesTo": ["touch_guide_to_gameplay", "touch_guide_to_caller"],
                "durationSec": 0.22, "easing": "easeOutCubic",
                "veilAlpha": [0.59, 0.0], "overlayAlpha": [1.0, 0.0], "overlayScale": [1.00, 1.03],
                "gameplayStartsAfterDismissComplete": True,
                "soundGameplay": "sfx_pause_resume.wav",
                "soundBack": "sfx_back_close.wav",
                "reduceMotion": {"durationSec": 0.14, "mode": "alpha_fade", "overlayScale": [1.00, 1.00]},
            },
            "initials_to_game_over": {
                "appliesTo": ["initials_ok_to_game_over", "initials_ok_to_game_over_pack"],
                "durationSec": 0.22, "easing": "easeOutCubic",
                "keepCabinetAndVeilContinuous": True, "veilAlpha": [0.72, 0.72],
                "outgoingInterior": {"durSec": 0.16, "offsetXPt": [0.0, -24.0], "alpha": [1.0, 0.0]},
                "incomingInterior": {"startSec": 0.04, "durSec": 0.18, "offsetXPt": [24.0, 0.0], "alpha": [0.0, 1.0]},
                "sound": "sfx_initials_lock.wav",
                "reduceMotion": {"durationSec": 0.14, "mode": "interior_alpha_crossfade", "keepCabinetAndVeilContinuous": True},
            },
            "dialog_error_open": {
                "durationSec": 0.20, "easing": "easeOutBack", "easingOvershoot": 1.35,
                "veilAlpha": [0.0, 0.72], "scale": [0.92, 1.00], "alpha": [0.0, 1.0],
                "sound": "sfx_error_alert.wav",
                "appliesTo": ["dialog_error", "table_select_error"],
                "reduceMotion": {"durationSec": 0.12, "mode": "alpha_fade"},
            },
            "toast_slide": {
                "inSec": 0.22, "holdSec": 2.80, "outSec": 0.18, "easing": "easeOutCubic",
                "offsetYPt": [-22.0, 0.0, -22.0], "alpha": [0.0, 1.0, 0.0],
                "reduceMotion": {"inSec": 0.14, "holdSec": 2.80, "outSec": 0.14, "mode": "alpha_fade"},
            },
        },
        "table_select_switch": {
            "gestureRef": "carouselGesture",
            "stepDurationSec": 0.28,
            "easingCard": "springCrisp",
            "springStiffness": 340.0,
            "springDamping": 36.88,
            "easingWash": "easeInOutSine",
            "cardDepthCurve": {
                "heroScale": 1.00, "heroPunchScale": 1.02, "heroBrightness": 1.00, "heroOpacity": 1.00,
                "flankScale": 0.80, "flankBrightness": 0.78, "flankOpacity": 1.00,
                "flankDepthShadeHex": "#0A0E22", "flankDepthShadeMix": 0.08, "flankDropShadow": True,
                "cardArtParallax": 0.18,
            },
            "themeHaloWash": {
                "anchorElement": "card_hero",
                "normCenterInElement": [0.50, 0.50],
                "sprite": "fx_bloom_orb",
                "crossfadeSec": 0.36,
                "sizeNormOfElementMaxDim": 1.85,
                "radiusFracOfCanvasW": 0.52,
                "baseAlpha": 0.48,
                "pulseRange": [0.42, 0.56],
                "pulseHz": 0.45,
                "additive": True,
                "perTablePaletteRef": "tableThemes.<tableId>.ambientWashRgb",
            },
            "pinballFlourish": {
                "anchorElement": "table_meta_bar",
                "fallbackAnchorElement": "card_hero",
                "pinballAsset": "export/anim_pinball_spin.png",
                "cometSprite": "fx_comet_trail",
                "durSec": 0.34, "easing": "easeOutCubic",
                "directionRule": "stepping NEXT (+1) arcs left-to-right (startNormInElement -> endNormInElement); stepping PREV (-1) mirrors right-to-left.",
                "startNormInElement": [0.06, 0.50],
                "endNormInElement": [0.94, 0.50],
                "arcPeakOffsetYNormOfElementHeight": -1.35,
                "arcFormula": "y(u) = baseY + (arcPeakOffsetYNormOfElementHeight * elementHeight) * sin(pi * u)",
                "pinballSizeNormOfElementHeight": 1.10,
                "pinballSizeClampPt": [22.0, 40.0],
                "pinballAlphaFormula": "min(1.0, 1.6 * sin(pi * u))",
                "continuousSpinDegPerSec": 540.0,
                "cometTrail": {
                    "sprite": "fx_comet_trail",
                    "sizeNormOfPinball": 2.40,
                    "tailLagNormOfPinball": 0.95,
                    "alphaFormula": "0.90 * sin(pi * u)",
                    "tintRef": "tableThemes.<incomingTableId>.secondaryRgb",
                    "additive": True,
                },
            },
            "pipGlint": {
                "anchorElement": "table_pip_<activeIndex>",
                "normPosInElement": [0.50, 0.50],
                "sprite": "fx_glint_flare",
                "durSec": 0.28,
                "baseSizeNormOfElementWidth": 2.80,
                "scale": [0.25, 0.90, 0.0],
                "alpha": [0.0, 0.95, 0.0],
                "tintRef": "tableThemes.<incomingTableId>.accentRgb",
                "additive": True,
            },
            "sound": "sfx_table_switch.wav",
            "voiceByTable": {
                "flight_academy": "vo_table_flight_academy",
                "abyss_carnival": "vo_table_abyss_carnival",
                "molten_sugar_kingdom": "vo_table_molten_sugar_kingdom",
                "neon_monster_jam": "vo_table_voltage_fang_festival",
            },
            "reduceMotion": {"stepDurationSec": 0.18, "mode": "crossfade_card_and_wash", "pinballFlourish": False, "pipGlint": False},
        },
        "control_feedback": {
            "focus_hover": {
                "cornersAsset": "export/anim_focus_corners.png",
                "cornerInsetExpandPt": 6.0,
                "cornerSizeNormOfControlHeight": [0.46, 22.0, 32.0],
                "minCornerSizePt": 22.0,
                "cornerTintRgb": [255, 245, 175],
                "cornerBoostGain": 1.35,
                "swapFocusedControlToFocusedState": True,
                "focusGlowPlate": {
                    "enabled": True,
                    "colorRgb": [255, 224, 96],
                    "outerHaloRgb": [80, 238, 255],
                    "borderPt": 2.5,
                    "expandPt": 4.0,
                    "cornerRadiusPt": 16.0,
                    "alphaRange": [0.58, 0.88],
                    "glowHaloAlphaRange": [0.18, 0.34],
                    "note": "Crisp high-contrast golden-white outline plate plus soft cyan-gold outer halo around the focused control so desktop keyboard focus reads unmistakably at a glance.",
                },
                "glideDurationSec": 0.14, "glideEasing": "easeOutCubic",
                "breathAlphaRange": [0.85, 1.00], "breathHz": 0.80,
                "desktopFocusMarker": {
                    "anchorElement": "<focusedControl>",
                    "anchorNormInElement": [0.0, 0.5],
                    "asset": "export/anim_pinball_spin.png",
                    "sizePt": [20.0, 20.0],
                    "offsetLeftPt": -26.0,
                    "glideDurationSec": 0.14,
                    "glideEasing": "easeOutCubic",
                    "horizontalRowPlacement": {
                        "horizontalNeighborThresholdPt": 36.0,
                        "anchorNormInElement": [0.50, 0.0],
                        "offsetLeftPt": 0.0,
                        "offsetYPt": -12.0,
                        "orbitalBobAxis": "y",
                        "orbitalBobAmpPt": 2.0,
                        "note": "When another control sits within 36 pt to the left of the focused control (e.g. horizontal utility dock rows HIGH SCORES / HOW TO PLAY / SETTINGS / ABOUT), dock the spinning chrome pinball centered 12 pt above the focused button's top edge instead of to its left so it never overlaps adjacent button text.",
                    },
                    "orbitalBobAmpPt": 2.2,
                    "orbitalBobHz": 1.20,
                    "continuousSpinDegPerSec": 180.0,
                    "glintSprite": "fx_glint_flare",
                    "glintIntervalSec": 2.40,
                    "periodicGlint": {
                        "sprite": "fx_glint_flare",
                        "intervalSec": 2.40,
                        "durSec": 0.38,
                        "offsetNormInMarker": [0.24, -0.24],
                        "sizePt": [28.0, 28.0],
                        "sizeNormOfMarker": 1.40,
                        "scale": [0.20, 1.00, 0.0],
                        "alpha": [0.0, 0.92, 0.0],
                        "angleDeg": [-15.0, 25.0],
                        "tintRgb": [220, 252, 255],
                        "additive": True,
                    },
                },
                "sound": "sfx_focus_move.wav",
                "reduceMotion": {
                    "glideDurationSec": 0.0, "orbitalBobAmpPt": 0.0, "breathHz": 0.0,
                    "continuousSpinDegPerSec": 0.0, "glintEnabled": False, "staticFrame": 0,
                },
            },
            "button_press": {
                "durationSec": 0.14, "easing": "easeOutCubic",
                "squashScale": [1.00, 0.955, 1.00],
                "ringFx": {
                    "anchorElement": "<pressedControl>", "normPosInElement": [0.50, 0.50],
                    "sprite": "fx_neon_ring", "durSec": 0.22,
                    "baseSizeNormOfElementHeight": 1.65,
                    "scale": [0.40, 1.30], "alpha": [0.80, 0.0],
                    "tintRgb": [110, 245, 255], "easing": "easeOutExpo", "additive": True,
                },
                "sound": "sfx_button_confirm.wav",
                "soundDisabled": "sfx_disabled_bump.wav",
                "reduceMotion": {"squashScale": [1.00, 0.985, 1.00], "ringFxEnabled": False},
            },
            "danger_armed_pulse": {
                "anchorElement": "<armedDangerButton>",
                "stateAsset": "export/btn_danger_confirm.png",
                "pulseHz": 1.50,
                "easing": "easeInOutSine",
                "glowSprite": "fx_bloom_orb",
                "glowWidthNormOfElement": 1.08,
                "glowHeightNormOfElement": 1.38,
                "nonUniformScaleToElement": True,
                "clipExpandPt": [14.0, 8.0],
                "glowColorRgb": [255, 140, 32],
                "glowAlphaRange": [0.22, 0.58],
                "additive": True,
                "spillGuardNote": "Non-uniformly scaled elliptical pill halo clipped within +14 pt horizontal / +8 pt vertical of the armed button rect so adjacent controls (TEST HAPTICS above, BACK below) are never illuminated.",
                "soundOnArm": "sfx_warning_arm.wav",
                "soundOnConfirmReset": "sfx_reset_confirmed.wav",
                "reduceMotion": {"pulseHz": 0.0, "steadyGlowAlpha": 0.48},
            },
            "toggle_switch": {
                "slideDurationSec": 0.14, "easing": "easeOutBack", "easingOvershoot": 1.05,
                "slidingPartsRef": "menuAssets.toggleSwitch.slidingParts",
                "trackOffAsset": "export/toggle_track_off.png",
                "trackOnAsset": "export/toggle_track_on.png",
                "knobOffAsset": "export/toggle_knob_off.png",
                "knobOnAsset": "export/toggle_knob_on.png",
                "disabledStaticAsset": "export/toggle_disabled.png",
                "knobSizeNormOfTrack": [0.3048, 0.6667],
                "knobOffCenterNorm": [0.2548, 0.5000],
                "knobOnCenterNorm": [0.7452, 0.5000],
                "tubeRevealFollowsKnob": True,
                "tubeRevealFeatherWidthNorm": 0.070,
                "knobCrossfadeWithProgress": True,
                "sparkFx": {
                    "anchorElement": "<toggledSwitch>",
                    "normPosInElement": "landingKnobCenterNorm",
                    "sprite": "fx_spark_burst",
                    "t0": 0.12,
                    "startDelaySec": 0.12,
                    "durSec": 0.20,
                    "baseSizeNormOfElementHeight": 1.35,
                    "scale": [0.22, 0.85],
                    "alpha": [0.90, 0.0],
                    "tintRgbOn": [90, 248, 255],
                    "tintRgbOff": [210, 225, 240],
                    "additive": True,
                    "timingNote": "Fires at t = 0.12 s right as the sliding octagonal knob snaps home on its destination detent (never before the knob arrives).",
                },
                "soundOn": "sfx_toggle_on.wav", "soundOff": "sfx_toggle_off.wav",
                "reduceMotion": {"slideDurationSec": 0.08, "easing": "linear", "sparkFxEnabled": False},
            },
            "volume_slider": {
                "anchorElement": "volume_vu_bar",
                "innerNormRef": "menuAssets.volumeMeter.innerNorm",
                "lampCount": 10,
                "lampFlareSec": 0.16, "easing": "easeOutCubic",
                "newlyChangedLampFlare": {
                    "lampPopScale": [1.00, 1.22, 1.00],
                    "sprite": "fx_glint_flare",
                    "anchorCell": "changedLampCenter",
                    "sizeNormOfLampHeight": 1.85,
                    "scale": [0.35, 1.00, 0.0],
                    "alpha": [0.90, 0.0],
                    "tintRgbCyan": [70, 238, 255],
                    "tintRgbGold": [255, 224, 110],
                    "tintRgbStepDown": [140, 200, 245],
                    "stepDownAlphaScale": 0.50,
                    "additive": True,
                },
                "trailGlow": {
                    "sprite": "fx_bloom_orb",
                    "startCenter": "prevActiveLampCenter",
                    "endCenter": "newActiveLampCenter",
                    "reachCells": "spanFromPrevToNewLamp",
                    "durSec": 0.18,
                    "easing": "easeOutCubic",
                    "widthNormOfLampHeight": 2.60,
                    "heightNormOfLampHeight": 2.20,
                    "alpha": [0.72, 0.0],
                    "tintRgbCyan": [70, 238, 255],
                    "tintRgbGold": [255, 210, 80],
                    "additive": True,
                },
                "trailGlowSprite": "fx_bloom_orb", "trailAlpha": [0.72, 0.0], "additive": True,
                "sound": "sfx_volume_step.wav",
                "pitchScaleRange": [0.88, 1.16],
                "reduceMotion": {"lampFlareSec": 0.06, "lampPopScale": [1.00, 1.00], "glintEnabled": False, "trailGlowEnabled": False},
            },
            "disabled_tap": {
                "durationSec": 0.14, "easing": "easeOutCubic",
                "shakeOffsetXPt": [-4.0, 4.0, -2.0, 0.0],
                "sound": "sfx_disabled_bump.wav",
                "triggers": ["button_disabled_tap", "range_limit_bump"],
                "reduceMotion": {"shakeOffsetXPt": [0.0, 0.0], "durationSec": 0.08},
            },
        },
        "celebrations": {
            "new_high_score": {
                "durationSec": 3.00,
                "inputGuardSec": 0.90,
                "cabinetEnter": {
                    "t0": 0.00, "t1": 0.30, "easing": "easeOutBack", "easingOvershoot": 1.15,
                    "veilAlpha": [0.0, 0.72], "offsetYPt": [24.0, 0.0], "scale": [0.94, 1.00], "alpha": [0.0, 1.0],
                },
                "headerFadeIn": {
                    "t0": 0.10, "t1": 0.30, "easing": "easeOutCubic", "alpha": [0.0, 1.0],
                    "targets": ["gameover_title", "gameover_table"],
                    "reduceMotion": {"t0": 0.00, "t1": 0.20, "alpha": [0.0, 1.0]},
                },
                "subtitleFadeIn": {
                    "t0": 0.34, "t1": 0.54, "easing": "easeOutCubic", "alpha": [0.0, 1.0],
                    "targets": ["gameover_subtitle"],
                    "reduceMotion": {"t0": 0.00, "t1": 0.20, "alpha": [0.0, 1.0]},
                },
                "soundTriggers": [
                    {"t": 0.00, "sound": "sfx_new_high_score.wav", "gain": 0.95},
                    {"t": 0.30, "sound": "sfx_initials_step.wav", "repeatEverySec": 0.085, "untilSec": 1.58, "gain": 0.30},
                    {"t": 1.65, "sound": "sfx_initials_lock.wav", "gain": 0.88},
                ],
                "voiceTriggers": [
                    {"t": 0.18, "voice": "vo_new_high_score"},
                ],
                "starburst": {
                    "anchorElement": "celebration_burst",
                    "omitWhenElementAbsent": True,
                    "asset": "export/anim_celebration_burst.png",
                    "t0": 0.12, "t1": 0.56, "easing": "easeOutBack", "easingOvershoot": 1.30,
                    "scale": [0.20, 1.00], "alpha": [0.0, 0.92], "continuousRotationDegPerSec": 14.0,
                },
                "starburstRing": {
                    "anchorElement": "celebration_burst",
                    "omitWhenElementAbsent": True,
                    "normPosInElement": [0.50, 0.50],
                    "sprite": "fx_neon_ring",
                    "t0": 0.18, "t1": 0.62, "easing": "easeOutExpo",
                    "baseSizeNormOfElementWidth": 1.35,
                    "scale": [0.28, 1.25], "alpha": [0.88, 0.0],
                    "tintRgb": [255, 224, 90], "additive": True,
                },
                "headerFadeIn": {
                    "t0": 0.14, "t1": 0.34, "easing": "easeOutCubic", "alpha": [0.0, 1.0],
                    "targets": ["initials_title"],
                    "reduceMotion": {"t0": 0.00, "t1": 0.20, "alpha": [0.0, 1.0]},
                },
                "hintFadeIn": {
                    "t0": 0.62, "t1": 0.84, "easing": "easeOutCubic", "alpha": [0.0, 1.0],
                    "targets": ["initials_hint"],
                    "reduceMotion": {"t0": 0.00, "t1": 0.20, "alpha": [0.0, 1.0]},
                },
                "activeSlotGlow": {
                    "anchorElement": "initials_slot_<activeIndex>",
                    "zLayer": "behind_anchor_element",
                    "zOrderNote": "Render behind initials_slot_<activeIndex> (keeping initials_slot_selected.png steady) so the breathing golden aura frames the active tile without washing out the letter glyph.",
                    "normPosInElement": [0.50, 0.50],
                    "sprite": "fx_bloom_orb",
                    "startAfterSec": 0.90,
                    "pulseHz": 1.25, "easing": "easeInOutSine",
                    "widthNormOfElement": 1.85, "heightNormOfElement": 1.65,
                    "alphaRange": [0.22, 0.46],
                    "tintRgb": [255, 215, 85], "additive": True,
                    "reduceMotion": {"pulseHz": 0.0, "steadyAlpha": 0.30},
                },
                "scoreCountUp": {
                    "t0": 0.22, "t1": 1.65, "easing": "easeOutQuart",
                    "milestonePopScale": [1.00, 1.09, 1.00],
                    "finalPunchAtSec": 1.65, "finalPunchScale": [1.00, 1.16, 1.00], "finalPunchDurSec": 0.26,
                    "finalGlint": {
                        "anchorElement": "initials_header",
                        "normPosInElement": [0.50, 0.72],
                        "sprite": "fx_glint_flare",
                        "t0": 1.63, "durSec": 0.46,
                        "baseSizeNormOfElementHeight": 1.95,
                        "scale": [0.28, 1.15, 0.0], "alpha": [0.0, 0.85, 0.0],
                        "angleDeg": [-15.0, 25.0], "tintRgb": [255, 240, 165], "additive": True,
                    },
                },
                "confettiClipRule": (
                    "Confine all confetti waves strictly to the upper celebration zone (y <= 0.44 of console_cabinet, "
                    "above the initials up-arrows and letter drums) with a soft fade near clipMaxYNormInElement so "
                    "confetti never crosses the controls once input unlocks at 0.90 s."
                ),
                "confettiWaves": [
                    {
                        "id": "wave_1_left", "t": 0.26, "durSec": 0.96, "sprite": "fx_confetti_spritz",
                        "anchorElement": "console_cabinet", "startNormInElement": [0.24, 0.20],
                        "driftNormInElement": [-0.04, 0.06], "gravityNormPerSec2": 0.04,
                        "clipMaxYNormInElement": 0.44,
                        "sizeNormOfElementMinDim": 0.24, "scale": [0.42, 1.18],
                        "alphaFormula": "sin(pi * u) * (1.0 - 0.35 * u)",
                        "angleDeg": [-18.0, 26.0], "tintRgb": [255, 220, 95], "additive": True,
                    },
                    {
                        "id": "wave_1_right", "t": 0.30, "durSec": 0.96, "sprite": "fx_confetti_spritz",
                        "anchorElement": "console_cabinet", "startNormInElement": [0.76, 0.20],
                        "driftNormInElement": [0.04, 0.06], "gravityNormPerSec2": 0.04,
                        "clipMaxYNormInElement": 0.44,
                        "sizeNormOfElementMinDim": 0.24, "scale": [0.42, 1.18],
                        "alphaFormula": "sin(pi * u) * (1.0 - 0.35 * u)",
                        "angleDeg": [18.0, -26.0], "tintRgb": [0, 240, 255], "additive": True,
                    },
                    {
                        "id": "wave_2_center", "t": 0.62, "durSec": 0.88, "sprite": "fx_spark_burst",
                        "anchorElement": "console_cabinet", "startNormInElement": [0.50, 0.17],
                        "driftNormInElement": [0.00, 0.04], "gravityNormPerSec2": 0.03,
                        "clipMaxYNormInElement": 0.44,
                        "sizeNormOfElementMinDim": 0.22, "scale": [0.38, 1.15],
                        "alphaFormula": "sin(pi * u) * (1.0 - 0.30 * u)",
                        "angleDeg": [0.0, 32.0], "tintRgb": [255, 115, 225], "additive": True,
                    },
                    {
                        "id": "wave_3_left", "t": 1.02, "durSec": 0.85, "sprite": "fx_confetti_spritz",
                        "anchorElement": "console_cabinet", "startNormInElement": [0.28, 0.21],
                        "driftNormInElement": [-0.04, 0.05], "gravityNormPerSec2": 0.04,
                        "clipMaxYNormInElement": 0.44,
                        "sizeNormOfElementMinDim": 0.24, "scale": [0.42, 1.18],
                        "alphaFormula": "sin(pi * u) * (1.0 - 0.35 * u)",
                        "angleDeg": [-22.0, 24.0], "tintRgb": [255, 235, 120], "additive": True,
                    },
                    {
                        "id": "wave_3_right", "t": 1.06, "durSec": 0.84, "sprite": "fx_confetti_spritz",
                        "anchorElement": "console_cabinet", "startNormInElement": [0.72, 0.21],
                        "driftNormInElement": [0.04, 0.05], "gravityNormPerSec2": 0.04,
                        "clipMaxYNormInElement": 0.44,
                        "sizeNormOfElementMinDim": 0.24, "scale": [0.42, 1.18],
                        "alphaFormula": "sin(pi * u) * (1.0 - 0.35 * u)",
                        "angleDeg": [22.0, -24.0], "tintRgb": [120, 255, 210], "additive": True,
                    },
                ],
                "initialsDrumsStagger": {"t0": 0.42, "staggerSec": 0.06, "durSec": 0.26, "okStartSec": 0.62, "okCompleteSec": 0.88, "easing": "easeOutBack", "easingOvershoot": 1.20, "offsetYPt": [26.0, 0.0]},
                "reduceMotion": {
                    "starburstAngleDeg": 0.0, "starburstAlpha": 0.65, "starburstRingEnabled": False,
                    "confettiEnabled": False, "scoreInstant": True, "finalGlintEnabled": False,
                    "fadeSec": 0.20, "inputGuardSec": 0.30,
                },
            },
            "game_over_pack": {
                "screenId": "game_over_pack",
                "durationSec": 2.20,
                "inputGuardSec": 0.90,
                "appliesTo": ["abyss_carnival", "molten_sugar_kingdom", "neon_monster_jam"],
                "supportsRanks": False,
                "soundTriggers": [
                    {"t": 0.00, "sound": "sfx_game_over_curtain.wav", "gain": 0.85},
                    {"t": 0.64, "sound": "sfx_initials_lock.wav", "gain": 0.72, "condition": "isNewBest"},
                    {"t": 0.72, "sound": "sfx_page_turn.wav", "gain": 0.45},
                ],
                "voiceTriggers": [
                    {"t": 0.05, "voice": "vo_game_over"},
                ],
                "cabinetEnter": {
                    "t0": 0.00, "t1": 0.30, "easing": "easeOutBack", "easingOvershoot": 1.15,
                    "veilAlpha": [0.0, 0.72], "offsetYPt": [24.0, 0.0], "scale": [0.94, 1.00], "alpha": [0.0, 1.0],
                },
                "headerFadeIn": {
                    "t0": 0.10, "t1": 0.30, "easing": "easeOutCubic", "alpha": [0.0, 1.0],
                    "targets": ["gameover_title", "gameover_table"],
                    "reduceMotion": {"t0": 0.00, "t1": 0.20, "alpha": [0.0, 1.0]},
                },
                "subtitleFadeIn": {
                    "t0": 0.34, "t1": 0.54, "easing": "easeOutCubic", "alpha": [0.0, 1.0],
                    "targets": ["gameover_subtitle"],
                    "reduceMotion": {"t0": 0.00, "t1": 0.20, "alpha": [0.0, 1.0]},
                },
                "scoreCountUp": {
                    "t0": 0.12, "t1": 0.72, "easing": "easeOutQuart",
                    "finalPunchScale": [1.00, 1.12, 1.00], "finalPunchDurSec": 0.22,
                    "conditionForPunch": "isNewBest",
                    "skipWhenEnteringFromInitials": True,
                    "lockInPulseFromInitials": {"durSec": 0.20, "scale": [1.00, 1.08, 1.00], "easing": "easeOutCubic"},
                    "fromInitialsNote": "When Game Over follows initials entry (which already rolled the score from 0 to final), show the final score immediately with a crisp 0.20 s 1.00 -> 1.08 -> 1.00 lock-in pulse instead of re-rolling from 0.",
                },
                "starburst": {
                    "visibleWhen": "isNewBest",
                    "anchorElement": "celebration_burst",
                    "asset": "export/anim_celebration_burst.png",
                    "t0": 0.24, "t1": 0.64, "easing": "easeOutBack", "easingOvershoot": 1.30,
                    "scale": [0.22, 1.00], "alpha": [0.0, 0.92],
                    "continuousRotationDegPerSec": 14.0,
                },
                "trophyDrop": {
                    "visibleWhen": "isNewBest",
                    "anchorElement": "rank_medal",
                    "asset": "export/rank_medals.png",
                    "frameIndex": 7,
                    "t0": 0.34, "t1": 0.68, "easing": "easeOutBack", "easingOvershoot": 1.45,
                    "offsetYPt": [-64.0, 0.0], "scale": [1.38, 1.00], "alpha": [0.0, 1.0],
                    "touchdownAtSec": 0.64,
                    "touchdownRing": {
                        "anchorElement": "rank_medal", "normPosInElement": [0.50, 0.50],
                        "sprite": "fx_neon_ring", "durSec": 0.40,
                        "baseSizeNormOfElementWidth": 1.65,
                        "scale": [0.42, 1.55], "alpha": [0.92, 0.0],
                        "tintRgb": [255, 224, 90], "additive": True,
                    },
                },
                "trophyGlintSweep": {
                    "visibleWhen": "isNewBest",
                    "anchorElement": "rank_medal",
                    "t0": 0.76, "t1": 1.30, "easing": "easeInOutSine",
                    "sprite": "fx_glint_flare",
                    "normPathInElement": [[0.18, 0.82], [0.82, 0.18]],
                    "baseSizeNormOfElementWidth": 0.95,
                    "scale": [0.25, 0.95, 0.0], "alpha": [0.0, 0.92, 0.0],
                    "angleDeg": [-18.0, 26.0], "tintRgb": [255, 246, 190], "additive": True,
                },
                "whenNotNewBest": {
                    "hideElements": ["celebration_burst", "rank_medal"],
                    "scoreGlowPulse": {
                        "anchorElement": "gameover_header", "normPosInElement": [0.50, 0.64],
                        "sprite": "fx_bloom_orb", "t0": 0.60, "durSec": 0.55,
                        "widthNormOfElement": 0.85, "heightNormOfElement": 0.90,
                        "alpha": [0.0, 0.32, 0.0],
                        "colorRef": "tableThemes.<activeTableId>.primaryRgb",
                        "additive": True,
                    },
                },
                "buttonsStagger": {
                    "order": ["btn_play_again", "btn_high_scores", "btn_main_menu"],
                    "startSec": 0.62, "staggerSec": 0.040, "durSec": 0.20, "allCompleteSec": 0.90,
                    "eachButtonInteractiveUponLand": True,
                    "easing": "easeOutBack", "easingOvershoot": 1.15, "offsetYPt": [22.0, 0.0], "alpha": [0.0, 1.0],
                },
                "reduceMotion": {
                    "starburstAngleDeg": 0.0, "starburstAlpha": 0.65,
                    "trophyDropOffsetYPt": 0.0, "glintEnabled": False, "touchdownRingEnabled": False,
                    "scoreInstant": True, "fadeSec": 0.20, "inputGuardSec": 0.30,
                },
            },
            "game_over_rank": {
                "durationSec": 2.50,
                "inputGuardSec": 0.90,
                "appliesTo": ["flight_academy"],
                "rankFreeVariantRef": "motion.celebrations.game_over_pack",
                "soundTriggers": [
                    {"t": 0.00, "sound": "sfx_game_over_curtain.wav", "gain": 0.85},
                    {"t": 0.72, "sound": "sfx_page_turn.wav", "gain": 0.45},
                    {"t": 1.55, "sound": "sfx_rank_up.wav", "gain": 0.90, "condition": "newRankAchieved"},
                ],
                "voiceTriggers": [
                    {"t": 0.05, "voice": "vo_game_over"},
                    {"t": 1.55, "voice": "vo_rank_up", "condition": "newRankAchieved", "queueAfterCurrentVoice": True},
                ],
                "headerFadeIn": {
                    "t0": 0.10, "t1": 0.30, "easing": "easeOutCubic", "alpha": [0.0, 1.0],
                    "targets": ["gameover_title", "gameover_table"],
                    "reduceMotion": {"t0": 0.00, "t1": 0.20, "alpha": [0.0, 1.0]},
                },
                "subtitleFadeIn": {
                    "t0": 0.34, "t1": 0.54, "easing": "easeOutCubic", "alpha": [0.0, 1.0],
                    "targets": ["gameover_subtitle"],
                    "reduceMotion": {"t0": 0.00, "t1": 0.20, "alpha": [0.0, 1.0]},
                },
                "scoreCountUp": {
                    "t0": 0.12, "t1": 0.72, "easing": "easeOutQuart",
                    "skipWhenEnteringFromInitials": True,
                    "lockInPulseFromInitials": {"durSec": 0.20, "scale": [1.00, 1.08, 1.00], "easing": "easeOutCubic"},
                    "fromInitialsNote": "When Game Over follows initials entry (which already rolled the score from 0 to final), show the final score immediately with a crisp 0.20 s 1.00 -> 1.08 -> 1.00 lock-in pulse instead of re-rolling from 0.",
                },
                "starburst": {
                    "visibleWhen": "isNewBest",
                    "anchorElement": "celebration_burst",
                    "asset": "export/anim_celebration_burst.png",
                    "t0": 0.38, "t1": 0.76, "easing": "easeOutBack", "easingOvershoot": 1.30,
                    "scale": [0.22, 1.00], "alpha": [0.0, 0.92], "continuousRotationDegPerSec": 14.0,
                },
                "medalDrop": {
                    "anchorElement": "rank_medal",
                    "asset": "export/rank_medals.png",
                    "t0": 0.36, "t1": 0.72, "easing": "easeOutBack", "easingOvershoot": 1.45,
                    "offsetYPt": [-72.0, 0.0], "scale": [1.42, 1.00], "alpha": [0.0, 1.0],
                    "touchdownAtSec": 0.66,
                    "touchdownRing": {
                        "anchorElement": "rank_medal", "normPosInElement": [0.50, 0.50],
                        "sprite": "fx_neon_ring", "durSec": 0.42,
                        "baseSizeNormOfElementWidth": 1.65,
                        "scale": [0.45, 1.65], "alpha": [0.95, 0.0], "additive": True,
                    },
                },
                "metallicGlintSweep": {
                    "anchorElement": "rank_medal",
                    "t0": 0.78, "t1": 1.34, "easing": "easeInOutSine",
                    "sprite": "fx_glint_flare", "normPathInMedal": [[0.18, 0.82], [0.82, 0.18]],
                    "baseSizeNormOfElementWidth": 0.95,
                    "scale": [0.25, 0.95, 0.0], "additive": True,
                },
                "buttonsStagger": {
                    "order": ["btn_play_again", "btn_high_scores", "btn_main_menu"],
                    "startSec": 0.62, "staggerSec": 0.040, "durSec": 0.20, "allCompleteSec": 0.90,
                    "eachButtonInteractiveUponLand": True,
                    "easing": "easeOutBack", "easingOvershoot": 1.15, "offsetYPt": [22.0, 0.0], "alpha": [0.0, 1.0],
                },
                "reduceMotion": {"starburstAngleDeg": 0.0, "medalDropOffsetY": 0.0, "glintEnabled": False, "fadeSec": 0.20, "inputGuardSec": 0.30},
            },
        },
        "hud_animations": {
            "authority": "table_layout_json_primary",
            "authorityRule": (
                "During live gameplay, the active table's layout.json (per-message marqueeHz, tubePulseHz, "
                "tubePulseColor, jewelPattern, boardAnim + presentation.hudMotion / hudChoreography + "
                "show_overlap_policy.json v2.12) is the authoritative specification for cabinet arch bulbs, "
                "neon tube rim pulse, jewel strip patterns, and callout banners; ui.json hudBehavior.scoreCountUp "
                "is the SINGLE authoritative score count-up and digit-pop specification across all tables."
            ),
            "fallbackScope": "tables_omitting_per_message_hud_fields",
            "scoreAwardPop": {
                "fallbackOnlyWhenOmittedByTableLayout": False,
                "canonicalSource": "ui.json hudBehavior.scoreCountUp",
                "standardHit": {"minPoints": 1, "scalePeak": 1.07, "durSec": 0.18, "easing": "easeOutQuart"},
                "bigAward": {"minPoints": 100000, "scalePeak": 1.17, "durSec": 0.34, "easing": "easeOutQuart",
                             "glowSprite": "fx_bloom_orb", "glowAlpha": [0.55, 0.0], "additive": True},
                "jackpotAward": {"minPoints": 1000000, "scalePeak": 1.26, "durSec": 0.52, "easing": "easeOutQuart",
                                 "rollDurationSec": 0.52, "sparkSprite": "fx_spark_burst", "additive": True},
            },
            "twoLineCalloutBanner": {
                "fallbackOnlyWhenOmittedByTableLayout": True,
                "canonicalSource": "show_overlap_policy.json v2.12 channels.hud.boardModes & hudBehavior.maxCharsPerLine",
                "description": (
                    "Fallback banner layout ONLY for legacy tables without explicit show message/hud tracks. "
                    "All new tables drive callouts strictly from layout.json shows + show_overlap_policy.json v2.12."
                ),
                "splitThresholdChars": 16,
                "maxCharsPerLine": 20,
                "line1": {"role": "eventTitle", "font": "arcade_cyan", "minCapPt": 8.5, "colorRef": "tableThemes.<tableId>.accentRgb"},
                "line2": {
                    "role": "valueOrGoal",
                    "font": "arcade_cyan",
                    "numericOnlyFont": "score_gold",
                    "numericOnlyRegex": "^[0-9,:+X ]+$",
                    "minCapPt": 8.5,
                    "colorRgb": [255, 232, 128],
                    "note": "Uses full ASCII 32..95 arcade_cyan tinted warm gold; switches to score_gold ONLY for pure numeric score strings.",
                },
                "enter": {"durSec": 0.22, "easing": "easeOutBack", "offsetXPt": [38.0, 0.0], "scale": [1.10, 1.00], "alpha": [0.0, 1.0]},
                "holdSec": 1.65,
                "exit": {"durSec": 0.16, "easing": "easeOutQuad", "offsetXPt": [0.0, -28.0], "alpha": [1.0, 0.0]},
                "marqueeScrollIfLineExceeds20Chars": {"speedPtPerSec": 48.0, "pauseStartSec": 0.35},
                "reduceMotion": {"enterMode": "alpha_fade_0.14s", "scale": 1.00, "offsetXPt": 0.0},
            },
            "marqueeTopArchBulbChase": {
                "fallbackOnlyWhenOmittedByTableLayout": True,
                "canonicalSource": "table show message.marqueeHz (default presentation.hudMotion.marqueeBulbsHz, 7 alternating warm-gold arch bulbs at 3 * marqueeHz steps/sec)",
                "asset": "export/anim_bulb_glow.png",
                "smoothCrossfade120Hz": True,
                "states": {
                    "idle": {"hz": 1.6, "pattern": "alternating_theater_chase"},
                    "mode_start": {"hz": 2.0, "pattern": "alternating_theater_chase"},
                    "multiball_start": {"hz": 2.3, "pattern": "alternating_theater_chase", "colorRef": "tableThemes.<tableId>"},
                    "jackpot": {"hz": 2.4, "pattern": "alternating_theater_chase", "durSec": 1.60},
                },
                "reduceMotion": {"hz": 0.0, "steadyFrame": 1, "alpha": 0.70},
            },
            "jewelStripWave": {
                "fallbackOnlyWhenOmittedByTableLayout": True,
                "canonicalSource": "show_overlap_policy.json v2.7 channels.hud.jewelPatterns + table show message.jewelPattern (off, steady_progress, chase, chase_fast, burst, strobe, fade)",
                "asset": "export/hud_jewels.png",
                "triggers": ["mode_complete", "extra_ball", "skill_shot", "combo", "bonus"],
                "stepSec": 0.065, "holdSec": 0.22, "scalePop": [1.00, 1.24, 1.00], "easing": "easeOutBack",
            },
            "neonTubeRimPulse": {
                "fallbackOnlyWhenOmittedByTableLayout": True,
                "canonicalSource": "table show message.tubePulseHz & message.tubePulseColor",
                "sprite": "fx_bloom_orb",
                "triggers": ["multiball_start", "jackpot", "tower_rise", "extra_ball", "ball_save"],
                "hz": 2.0,
                "alphaRange": [0.22, 0.82],
                "colorRef": "tableThemes.<tableId>.hudRimPulseRgb",
                "tiltDimAlpha": 0.08,
                "additive": True,
                "reduceMotion": {"hz": 0.40, "alphaRange": [0.20, 0.42]},
            },
            "centerControlLaunchBumpMorph": {
                "appliesTo": ["flight_academy"],
                "triggers": ["hud_launch_to_bump", "hud_bump_to_launch"],
                "durSec": 0.20, "easing": "easeOutCubic",
                "scaleX": [1.00, 0.05, 1.00], "swapAssetAtNormT": 0.50,
                "ringFx": {"sprite": "fx_neon_ring", "scale": [0.55, 1.35], "alpha": [0.75, 0.0], "additive": True},
                "reduceMotion": {"durSec": 0.14, "mode": "alpha_crossfade", "ringFxEnabled": False},
            },
        },
    }

    # Unified `shows` array in the same format as `show_format_example.json`.
    shows: list[dict[str, Any]] = [
        {
            "id": "menu_title_intro",
            "trigger": "title_intro",
            "seconds": 3.0,
            "loop": False,
            "priority": 10,
            "maxFlashHz": 2.0,
            "reduceMotion": {"seconds": 0.20, "mode": "all_alpha_fade"},
            "tracks": [
                {"target": "backdrop", "prop": "scale", "keys": [[0.0, 1.02], [0.45, 1.00]], "easing": "easeOutCubic"},
                {"target": "title_logo", "prop": "scale", "keys": [[0.0, 1.08], [0.40, 1.00]], "easing": "easeOutCubic"},
                {"target": "carousel_stage", "prop": "offsetYPt", "keys": [[0.08, 26.0], [0.45, 0.0]], "easing": "easeOutBack"},
                {"target": "title_logo_sheen", "prop": "normX", "keys": [[0.30, -0.35], [1.05, 1.35]], "easing": "easeInOutSine"},
                {"target": "buttons_stagger", "prop": "offsetYPt", "start": 0.14, "stagger": 0.045, "dur": 0.28, "from": 18.0, "to": 0.0, "easing": "easeOutBack"},
                {"sound": "sfx_title_intro.wav", "t": 0.00},
                {"voice": "vo_multiball_academy", "t": 0.30},
            ],
        },
        {
            "id": "menu_title_ambient",
            "trigger": "title_ambient",
            "seconds": 6.0,
            "loop": True,
            "priority": 1,
            "maxFlashHz": 2.0,
            "reduceMotion": {"mode": "steady_warm_bulbs_0.65"},
            "tracks": [
                {"lamps": "marquee_bulbs", "order": "clockwise", "step": 0.077, "hold": 0.38, "smooth120Hz": True},
                {"fx": "fx_bloom_orb", "sheet": "export/menu_fx.png", "t": 0.0, "seconds": 6.0, "alphaWave": [0.14, 0.30, 0.333], "additive": True},
                {"fx": "fx_glint_flare", "sheet": "export/menu_fx.png", "t": 1.80, "seconds": 0.55, "anchorElement": "title_logo", "normPosInElement": [0.82, 0.24], "additive": True},
                {"target": "title_logo_sheen", "prop": "normX", "keys": [[4.60, -0.35], [5.45, 1.35]], "easing": "easeInOutSine"},
                {"fx": "fx_glint_flare", "sheet": "export/menu_fx.png", "t": 4.95, "seconds": 0.55, "anchorElement": "title_logo", "normPosInElement": [0.18, 0.72], "additive": True},
            ],
        },
        {
            "id": "menu_table_select_switch",
            "trigger": "table_select_switch",
            "seconds": 0.34,
            "loop": False,
            "priority": 6,
            "maxFlashHz": 1.5,
            "reduceMotion": {"seconds": 0.18, "mode": "crossfade"},
            "tracks": [
                {"target": "carousel_cards", "prop": "slotPosition", "keys": [[0.0, 0.0], [0.28, 1.0]], "easing": "springCrisp"},
                {"target": "theme_ambient_wash", "prop": "colorRgb", "keys": [[0.0, "prevTableTheme"], [0.36, "nextTableTheme"]], "easing": "easeInOutSine"},
                {"fx": "fx_comet_trail", "sheet": "export/menu_fx.png", "t": 0.00, "seconds": 0.34, "anchorElement": "table_meta_bar", "additive": True, "pinballAsset": "export/anim_pinball_spin.png"},
                {"fx": "fx_glint_flare", "sheet": "export/menu_fx.png", "t": 0.16, "seconds": 0.28, "anchorElement": "table_pip_<activeIndex>", "scale": [0.25, 0.90], "alpha": [1.0, 0.0], "additive": True},
                {"sound": "sfx_table_switch.wav", "t": 0.00},
            ],
        },
        {
            "id": "menu_table_launch",
            "trigger": "table_launch",
            "seconds": 1.50,
            "loop": False,
            "priority": 20,
            "maxFlashHz": 1.0,
            "reduceMotion": {"seconds": 0.26, "mode": "midnight_veil_crossfade"},
            "tracks": [
                {"fx": "fx_neon_ring", "sheet": "export/menu_fx.png", "t": 0.00, "seconds": 0.30, "scale": [0.45, 1.85], "alpha": [0.95, 0.0], "additive": True},
                {"target": "card_hero", "prop": "scale", "keys": [[0.08, 1.00], [0.48, 1.15]], "easing": "easeOutBack"},
                {"target": "curtain_left", "prop": "normX", "keys": [[0.14, -0.55], [0.50, 0.00], [1.16, 0.00], [1.50, -0.56]], "easing": "easeInOutCubic"},
                {"target": "curtain_right", "prop": "normX", "keys": [[0.14, 1.05], [0.50, 0.50], [1.16, 0.50], [1.50, 1.06]], "easing": "easeInOutCubic"},
                {"fx": "fx_glint_flare", "sheet": "export/menu_fx.png", "t": 0.48, "seconds": 0.34, "scale": [0.40, 1.55], "alpha": [0.85, 0.0], "additive": True},
                {"fx": "fx_spark_burst", "sheet": "export/menu_fx.png", "t": 0.48, "seconds": 0.36, "scale": [0.40, 1.25], "alpha": [0.72, 0.0], "additive": True},
                {"sound": "sfx_play_start.wav", "t": 0.00},
                {"voice": "vo_play_ball", "t": 0.05},
                {"sound": "sfx_transition_wings_close.wav", "t": 0.14},
                {"loopSound": "sfx_loading_spin.wav", "t": 0.50, "stopAtSec": 1.16},
                {"sound": "sfx_transition_wings_open.wav", "t": 1.16},
            ],
        },
        {
            "id": "menu_new_high_score",
            "trigger": "new_high_score",
            "seconds": 3.00,
            "loop": False,
            "priority": 15,
            "maxFlashHz": 1.25,
            "reduceMotion": {"seconds": 0.20, "mode": "alpha_fade_static_starburst"},
            "tracks": [
                {"target": "celebration_burst", "prop": "scale", "keys": [[0.12, 0.20], [0.56, 1.00]], "easing": "easeOutBack"},
                {"target": "celebration_burst", "prop": "angleDeg", "keys": [[0.12, 0.0], [3.00, 40.32]], "easing": "linear"},
                {"fx": "fx_neon_ring", "sheet": "export/menu_fx.png", "t": 0.18, "seconds": 0.44, "anchorElement": "celebration_burst", "scale": [0.28, 1.25], "alpha": [0.88, 0.0], "additive": True},
                {"target": "score_value", "prop": "rollFraction", "keys": [[0.22, 0.0], [1.65, 1.0]], "easing": "easeOutQuart"},
                {"fx": "fx_confetti_spritz", "sheet": "export/menu_fx.png", "t": 0.26, "seconds": 0.96, "anchorElement": "console_cabinet", "startNormInElement": [0.24, 0.20], "clipMaxYNormInElement": 0.44, "additive": True},
                {"fx": "fx_confetti_spritz", "sheet": "export/menu_fx.png", "t": 0.30, "seconds": 0.96, "anchorElement": "console_cabinet", "startNormInElement": [0.76, 0.20], "clipMaxYNormInElement": 0.44, "additive": True},
                {"fx": "fx_spark_burst", "sheet": "export/menu_fx.png", "t": 0.62, "seconds": 0.88, "anchorElement": "console_cabinet", "startNormInElement": [0.50, 0.17], "clipMaxYNormInElement": 0.44, "additive": True},
                {"fx": "fx_confetti_spritz", "sheet": "export/menu_fx.png", "t": 1.02, "seconds": 0.85, "anchorElement": "console_cabinet", "startNormInElement": [0.28, 0.21], "clipMaxYNormInElement": 0.44, "additive": True},
                {"fx": "fx_confetti_spritz", "sheet": "export/menu_fx.png", "t": 1.06, "seconds": 0.84, "anchorElement": "console_cabinet", "startNormInElement": [0.72, 0.21], "clipMaxYNormInElement": 0.44, "additive": True},
                {"fx": "fx_glint_flare", "sheet": "export/menu_fx.png", "t": 1.63, "seconds": 0.46, "anchorElement": "initials_header", "scale": [0.28, 1.15], "alpha": [0.85, 0.0], "additive": True},
                {"sound": "sfx_new_high_score.wav", "t": 0.00},
                {"voice": "vo_new_high_score", "t": 0.18},
                {"sound": "sfx_initials_lock.wav", "t": 1.65},
            ],
        },
        {
            "id": "menu_game_over_pack",
            "trigger": "game_over_pack",
            "seconds": 2.20,
            "loop": False,
            "priority": 14,
            "maxFlashHz": 1.0,
            "reduceMotion": {"seconds": 0.20, "mode": "alpha_fade_static_trophy"},
            "tracks": [
                {"target": "score_value", "prop": "rollFraction", "keys": [[0.12, 0.0], [0.72, 1.0]], "easing": "easeOutQuart"},
                {"target": "celebration_burst", "prop": "scale", "keys": [[0.24, 0.22], [0.64, 1.00]], "easing": "easeOutBack", "condition": "isNewBest"},
                {"target": "celebration_burst", "prop": "angleDeg", "keys": [[0.24, 0.0], [2.20, 27.44]], "easing": "linear", "condition": "isNewBest"},
                {"target": "rank_medal", "prop": "offsetYPt", "keys": [[0.34, -64.0], [0.68, 0.0]], "easing": "easeOutBack", "condition": "isNewBest"},
                {"target": "rank_medal", "prop": "scale", "keys": [[0.34, 1.38], [0.68, 1.00]], "easing": "easeOutBack", "condition": "isNewBest"},
                {"fx": "fx_neon_ring", "sheet": "export/menu_fx.png", "t": 0.64, "seconds": 0.40, "anchorElement": "rank_medal", "scale": [0.42, 1.55], "alpha": [0.92, 0.0], "additive": True, "condition": "isNewBest"},
                {"fx": "fx_glint_flare", "sheet": "export/menu_fx.png", "t": 0.76, "seconds": 0.54, "anchorElement": "rank_medal", "scale": [0.25, 0.95], "alpha": [0.92, 0.0], "additive": True, "condition": "isNewBest"},
                {"target": "buttons_stagger", "prop": "offsetYPt", "start": 0.62, "stagger": 0.040, "dur": 0.20, "from": 22.0, "to": 0.0, "easing": "easeOutBack", "easingOvershoot": 1.15},
                {"sound": "sfx_game_over_curtain.wav", "t": 0.00},
                {"voice": "vo_game_over", "t": 0.05},
                {"sound": "sfx_initials_lock.wav", "t": 0.64, "condition": "isNewBest"},
                {"sound": "sfx_page_turn.wav", "t": 0.72},
            ],
        },
        {
            "id": "menu_game_over_rank",
            "trigger": "game_over_rank",
            "seconds": 2.50,
            "loop": False,
            "priority": 14,
            "maxFlashHz": 1.0,
            "reduceMotion": {"seconds": 0.20, "mode": "alpha_fade_static_medal"},
            "tracks": [
                {"target": "score_value", "prop": "rollFraction", "keys": [[0.12, 0.0], [0.72, 1.0]], "easing": "easeOutQuart"},
                {"target": "celebration_burst", "prop": "angleDeg", "keys": [[0.38, 0.0], [2.50, 29.68]], "easing": "linear", "condition": "isNewBest"},
                {"target": "rank_medal", "prop": "offsetYPt", "keys": [[0.36, -72.0], [0.72, 0.0]], "easing": "easeOutBack"},
                {"target": "rank_medal", "prop": "scale", "keys": [[0.36, 1.42], [0.72, 1.00]], "easing": "easeOutBack"},
                {"fx": "fx_neon_ring", "sheet": "export/menu_fx.png", "t": 0.66, "seconds": 0.42, "scale": [0.45, 1.65], "alpha": [0.95, 0.0], "additive": True},
                {"fx": "fx_glint_flare", "sheet": "export/menu_fx.png", "t": 0.78, "seconds": 0.56, "scale": [0.25, 0.95], "alpha": [1.0, 0.0], "additive": True},
                {"target": "buttons_stagger", "prop": "offsetYPt", "start": 0.62, "stagger": 0.040, "dur": 0.20, "from": 22.0, "to": 0.0, "easing": "easeOutBack", "easingOvershoot": 1.15},
                {"sound": "sfx_game_over_curtain.wav", "t": 0.00},
                {"voice": "vo_game_over", "t": 0.05},
                {"sound": "sfx_rank_up.wav", "t": 1.55, "condition": "newRankAchieved"},
                {"voice": "vo_rank_up", "t": 1.55, "condition": "newRankAchieved", "queueAfterCurrentVoice": True},
            ],
        },
        {
            "id": "hud_multiball_start",
            "trigger": "multiball_start",
            "seconds": 2.40,
            "loop": False,
            "priority": 12,
            "maxFlashHz": 2.2,
            "reduceMotion": {"mode": "calm_rim_breath_0.4hz"},
            "tracks": [
                {"lamps": "hud_arch_bulbs", "order": "alternating", "step": 0.227, "hold": 0.22, "smooth120Hz": True},
                {"target": "hud_neon_rim", "prop": "alphaWave", "hz": 2.0, "range": [0.25, 0.85], "colorRef": "tableThemes.<tableId>.hudRimPulseRgb"},
                {"target": "hud_callout_banner", "mode": "two_line_slam_slide", "enterSec": 0.22, "holdSec": 1.85, "exitSec": 0.18},
            ],
        },
        {
            "id": "hud_jackpot_award",
            "trigger": "jackpot",
            "seconds": 1.80,
            "loop": False,
            "priority": 14,
            "maxFlashHz": 2.2,
            "reduceMotion": {"mode": "calm_score_glow_no_bounce"},
            "tracks": [
                {"target": "hud_score_digits", "prop": "scale", "keys": [[0.0, 1.0], [0.10, 1.26], [0.36, 1.0]], "easing": "easeOutBack"},
                {"fx": "fx_spark_burst", "sheet": "export/menu_fx.png", "t": 0.04, "seconds": 0.55, "scale": [0.4, 1.3], "alpha": [0.95, 0.0], "additive": True},
                {"lamps": "hud_jewels", "order": "left_to_right", "step": 0.065, "hold": 0.22},
                {"target": "hud_callout_banner", "mode": "two_line_slam_slide", "enterSec": 0.22, "holdSec": 1.40, "exitSec": 0.18},
            ],
        },
        {
            "id": "hud_mode_complete_wave",
            "trigger": "mode_complete",
            "seconds": 1.60,
            "loop": False,
            "priority": 10,
            "maxFlashHz": 1.8,
            "reduceMotion": {"mode": "calm_jewel_fade"},
            "tracks": [
                {"lamps": "hud_jewels", "order": "left_to_right", "step": 0.065, "hold": 0.26},
                {"target": "hud_score_digits", "prop": "scale", "keys": [[0.0, 1.0], [0.12, 1.17], [0.28, 1.0]], "easing": "easeOutBack"},
                {"target": "hud_callout_banner", "mode": "two_line_slam_slide", "enterSec": 0.22, "holdSec": 1.20, "exitSec": 0.18},
            ],
        },
        {
            "id": "hud_ball_save_and_extra",
            "trigger": "extra_ball",
            "seconds": 1.60,
            "loop": False,
            "priority": 11,
            "maxFlashHz": 2.0,
            "reduceMotion": {"mode": "calm_rim_fade"},
            "tracks": [
                {"target": "hud_neon_rim", "prop": "alphaWave", "hz": 2.0, "range": [0.22, 0.78], "colorRef": "tableThemes.<tableId>.secondaryRgb"},
                {"lamps": "hud_jewels", "order": "left_to_right", "step": 0.065, "hold": 0.24},
                {"target": "hud_callout_banner", "mode": "two_line_slam_slide", "enterSec": 0.22, "holdSec": 1.20, "exitSec": 0.18},
            ],
        },
    ]

    return table_themes, motion, shows


def build_decided_in_code_specs() -> tuple[dict[str, Any], dict[str, Any], dict[str, Any], dict[str, Any]]:
    """Return `(hudBehavior, moments, haptics, audioMixPolicy)` closing EVERY menu/HUD/moment/haptic
    specification, loading `show_overlap_policy.json` verbatim so builds never drift or drop keys."""
    import copy as _copy

    policy_path = HERE / "show_overlap_policy.json"
    policy = json.loads(policy_path.read_text(encoding="utf-8"))
    pol_ver = str(policy.get("schemaVersion", "2.6"))
    ch = policy["channels"]
    ch_hud = ch["hud"]
    ch_gi = ch["gi"]
    ch_audio = ch["audio"]

    max_chars_line = _copy.deepcopy(ch_hud["maxCharsPerLine"])
    max_chars_line.setdefault("widePanelReadoutMaxChars", int(max_chars_line.get("widePanelTitle", 20)))
    max_chars_line.setdefault("duoInnerWidePanelReadoutMaxChars", int(max_chars_line.get("widePanelTitle", 20)))

    hud_behavior: dict[str, Any] = {
        "schemaVersion": pol_ver,
        "policyVersion": pol_ver,
        "overlapPolicyFile": "show_overlap_policy.json",
        "playfieldPopupsEnabled": bool(policy.get("playfieldPopupsEnabled", False)),
        "giDefaults": {
            "defaultBaseLevels": _copy.deepcopy(ch_gi["defaultBaseLevels"]),
            "compositeFormula": _copy.deepcopy(ch_gi["compositeFormula"]),
        },
        "pauseBehavior": _copy.deepcopy(policy["pauseBehavior"]),
        "priorityMatchingRule": _copy.deepcopy(policy["priorityMatchingRule"]),
        "ledStatusBoardRole": (
            f"Per show_overlap_policy.json v{pol_ver}, playfield scoring/banner popups are DISABLED. "
            "The LED Status Board (both 3-window Wide Panel and 2-bay Portrait Strip) is the sole home of ALL "
            "live scoring, awards, modes, jackpots, multiballs, warnings, and 120 Hz DMD-style graphics."
        ),
        "baselineStatusDisplay": _copy.deepcopy(ch_hud["baselineStatusDisplay"]),
        "baselineStatusPriority": _copy.deepcopy(ch["baselineStatusPriority"]),
        "phoneStripActionHintRule": _copy.deepcopy(ch_hud["phoneStripActionHintRule"]),
        "contrastRule": _copy.deepcopy(ch_hud["contrastRule"]),
        "scoreCountUp": {
            "enabled": True,
            "authority": "single_source_for_all_tables",
            "appliesTo": ["abyss_carnival", "molten_sugar_kingdom", "neon_monster_jam", "flight_academy"],
            "easing": "easeOutQuart",
            "numberFormat": "comma_grouped",
            "applyFormattingToPlainFallbackAndGameOver": True,
            "maxDisplayUpdateHz": 5.0,
            "minDisplayUpdateIntervalSec": 0.20,
            "snapImmediatelyWhenDeltaBelow": 50000,
            "appliesToGameplayHudOnly": True,
            "displayUpdateNote": (
                "During live gameplay, step the displayed integer score at most 5 times per second (every 0.20 s) "
                "and snap immediately on each tick for deltas below 50,000, keeping rolling digits razor-sharp and "
                "strictly <= 2.5 luminance cycles/s (< 3.0 Hz WCAG flash threshold) even on 2560x1440 Mac displays."
            ),
            "retargetRule": "retarget_from_current_displayed_value",
            "retargetDetail": (
                "When a new score award arrives while a count-up is already rolling, retarget smoothly "
                "from the currently displayed integer to the new true score using the tier matching "
                "(newTrueScore - displayedScore), so catch-up after the latest scoring hit never exceeds 0.52 s."
            ),
            "instantSnapOnEvents": ["drain", "bonus", "tilt", "game_over"],
            "tiers": [
                {"maxDelta": 99999,   "durationSec": 0.18, "scalePeak": 1.07},
                {"maxDelta": 999999,  "durationSec": 0.34, "scalePeak": 1.17},
                {"maxDelta": None,    "durationSec": 0.52, "scalePeak": 1.26},
            ],
            "reduceMotion": {"instant": True, "scalePeak": 1.00},
        },
        "maxCharsPerLine": max_chars_line,
        "textOverflowRule": _copy.deepcopy(ch_hud["textOverflowRule"]),
        "phoneStripScoreVisibilityRule": _copy.deepcopy(ch_hud["phoneStripScoreVisibilityRule"]),
        "transitions": _copy.deepcopy(ch_hud["transitions"]),
        "messageHandoffRule": _copy.deepcopy(ch_hud["messageHandoffRule"]),
        "jewelPatterns": _copy.deepcopy(ch_hud["jewelPatterns"]),
        "boardBackdropFxPolicy": _copy.deepcopy(ch_hud["boardBackdropFxPolicy"]),
        "boardModes": _copy.deepcopy(ch_hud["boardModes"]),
        "cabinetWindowsAtRest": _copy.deepcopy(ch_hud["cabinetWindowsAtRest"]),
        "phoneStripWindowsAtRest": _copy.deepcopy(ch_hud["phoneStripWindowsAtRest"]),
        "widePanelWindow3LineRule": _copy.deepcopy(ch_hud["widePanelWindow3LineRule"]),
        "cabinetWindowGeometryAuthority": _copy.deepcopy(ch_hud["cabinetWindowGeometryAuthority"]),
        "phoneStripMessageFrameSpec": _copy.deepcopy(ch_hud["phoneStripMessageFrameSpec"]),
        "ledTextStyling": _copy.deepcopy(ch_hud["ledTextStyling"]),
        "ledTextSizing": _copy.deepcopy(ch_hud["ledTextSizing"]),
        "cabinetWindow1TitleWrapRule": _copy.deepcopy(ch_hud["cabinetWindow1TitleWrapRule"]),
        "cameraShakePolicy": {
            **_copy.deepcopy(ch["fx"]["cameraShake"]),
            "fullSecondShakeRule": _copy.deepcopy(policy["globalPhotosensitivityGuard"].get("shakeInFullSecondPolicy", {})),
        },
        "globalPhotosensitivityGuard": _copy.deepcopy(policy["globalPhotosensitivityGuard"]),
        "stateGuards": _copy.deepcopy(policy["stateGuards"]),
        "toyRpmLayerRule": ch["toys"]["rpmLayerRule"],
        "messageQueue": {
            "policyFile": "show_overlap_policy.json",
            "arbitration": "priority_queue_aligned_with_show_overlap_policy",
            "priorityMatchingRule": "exact_event_beats_wildcard",
            "maxQueueDepth": ch_hud["maxQueueDepth"],
            "stripMaxQueueDepth": ch_hud["stripMaxQueueDepth"],
            "protectedQueueEvents": _copy.deepcopy(ch_hud["protectedQueueEvents"]),
            "queueOverflowRule": ch_hud["queueOverflowRule"],
            "sameTierArbitrationByTier": _copy.deepcopy(ch_hud["sameTierArbitrationByTier"]),
            "higherTierPreemptionRule": _copy.deepcopy(ch_hud["higherTierPreemptionRule"]),
            "tier5MultiballQuietRule": _copy.deepcopy(ch_hud["tier5MultiballQuietRule"]),
            "sameTierReplacementRule": ch_hud["sameTierReplacementRule"],
            "maxQueueWaitSecByTier": _copy.deepcopy(ch_hud["maxQueueWaitSecByTier"]),
            "queueInvalidationRules": _copy.deepcopy(ch_hud["queueInvalidationRules"]),
            "comboOnJackpotRule": "queue_combo_immediately_after_jackpot",
            "queuedShowChannelSplitRule": "playfield_immediate_hud_queued",
            "dedupConsecutiveIdentical": True,
            "sameFrameCoalescingWindowSec": 0.12,
            "minHoldBeforeInterruptSec": 0.45,
            "bonusDurationSec": 2.2,
            "bonusSkippableByFlipper": True,
            "bonusSkipInput": "either_flipper",
            "bonusBeforeShootAgainRule": True,
            "bonusBeforeGameOverRule": True,
            "canonicalSharedCopy": {
                "tilt": {"title": "TILT!", "subtitle": "BONUS LOST", "durationSec": 2.2},
                "ball_save": {"title": "BALL SAVED!", "subtitle": "SHOOT AGAIN", "durationSec": 1.8},
            },
            "noMessageShowRule": "Shows without a 'message'/'hud' track leave the LED Status Board message bay untouched and NEVER render internal show IDs.",
            "enter": {"durationSec": 0.22, "easing": "easeOutBack", "offsetXPt": [38.0, 0.0], "scale": [1.10, 1.00]},
            "exit":  {"durationSec": 0.18, "easing": "easeInCubic", "offsetXPt": [0.0, -28.0], "alpha": [1.0, 0.0]},
            "reduceMotion": {"enterSec": 0.16, "exitSec": 0.14, "mode": "fade"},
            "priorities": [
                {
                    "tier": 5, "showPriorityTiers": [11, 10, 9], "boardMode": "full_board_takeover",
                    "durationSec": 2.4, "interruptsUpToTier": 5,
                    "note": "Matches show_overlap_policy.json v2.12 game_over_curtain (11, strictly above tilt; waits for end-of-ball bonus unless tiltLocked), tilt_lockout (10), and grand_ceremony (9; waits behind equal Tier 9, preempts lower after readable min hold).",
                    "events": [
                        "game_over", "tilt",
                        "mode_start:wizard", "mode_start:encore_finale",
                        "wizard:end",
                        "jackpot:wizard_super", "jackpot:super", "jackpot:kaiju_super",
                        "jackpot:festival_immortal", "jackpot:crown_supernova", "jackpot:band_super",
                    ],
                },
                {
                    "tier": 4, "showPriorityTiers": [8, 7], "boardMode": "full_board_takeover",
                    "durationSec": 2.0, "interruptsUpToTier": 4,
                    "note": "Matches show_overlap_policy.json v2.12 major_event (8) and feature_event (7). Equal tier waits until active finishes; strictly higher preempts after readable min hold (0.75 s wide / 1.35 s phone); max queue wait 1.8 s (T7) / 2.2 s (T8); protected bonus ALWAYS finishes before shoot_again or game_over.",
                    "events": [
                        "multiball_start:*", "extra_ball", "combo:grand",
                        "bonus:tower_super", "bonus:skyline_detonation", "bonus:golden_temper", "bonus:standing_ovation",
                        "encore:chant", "band:full", "wizard:victory", "wizard:lit",
                        "jackpot", "jackpot:*", "mode_complete", "mode_complete:*",
                        "skill_shot:super", "tower_rise", "up:*", "super_lit:*", "add_ball", "shoot_again",
                        "bonus", "bonus:*", "batch:royal_blend", "band:solo_complete",
                    ],
                },
                {
                    "tier": 3, "showPriorityTiers": [6], "boardMode": "strip_banner",
                    "durationSec": 1.6, "interruptsUpToTier": 3,
                    "note": "Matches show_overlap_policy.json v2.12 mode_and_lock (6). Equal Tier 6 waits until active finishes; strictly higher preempts after 0.70 s; max queue wait 1.5 s (1.2 s for ball_save & multiballEnd); multiballEnd purged whenever multiball/wizard starts or ballsInPlay != 1.",
                    "events": [
                        "mode_start", "mode_start:*", "lock:*", "mystery:*", "skill_shot:*",
                        "ball_save", "tilt:warn_1", "tilt:warn_2", "enter:kickback_*",
                        "voltage:5", "lanes:trench_sweep", "multiballEnd", "drain",
                        "band:recruit", "band:recruit:*", "batch:ready", "batch:overboil",
                    ],
                },
                {
                    "tier": 2, "showPriorityTiers": [5], "boardMode": "strip_banner",
                    "durationSec": 1.3, "interruptsUpToTier": 2,
                    "note": "Matches show_overlap_policy.json v2.12 progression_step (5); equal Tier 5 waits until active finishes (zero sub-0.6 s cuts), suppressed on HUD during active multiball/wizard per tier5MultiballQuietRule, max queue wait 1.0 s with same-family collapse.",
                    "events": [
                        "mode_step:*", "mode_lit:*", "mode_ready", "mode_ending", "mode_timeout:*",
                        "mode:*", "band:*", "batch:*", "boiler:*", "heat:*", "hype:*", "crowd:*", "golem:*",
                        "tower_ending", "ball_save:ending", "voltage:*", "bank:*", "lanes:*", "combo:*",
                        "pod:lit", "extra_ball:lit", "mystery:lit", "kickback:*",
                        "post:up", "post:down", "diverter:*", "sunk:*",
                    ],
                },
                {
                    "tier": 1, "showPriorityTiers": [4, 3], "boardMode": "message_bay",
                    "durationSec": 1.1, "interruptsUpToTier": 1,
                    "note": "Matches show_overlap_policy.json v2.4 shot_and_switch (4) and tactile_hit (3); updates status slot without covering live score, suppressed when superseded within 0.12 s.",
                    "events": [
                        "rail:*", "enter:hole_*", "enter:loop_*", "enter:spinner_*",
                        "hit:rising_*", "hit:target_*", "hit:drop_*", "hit:captive_*", "hit:toy_*", "toy_*", "char_*", "spin:*",
                        "hit:bumper_*", "hit:sling_*", "hit:kicker_*", "enter:roll_*", "enter:gate_*", "launch", "nudge",
                    ],
                },
            ],
            "stateGuards": _copy.deepcopy(policy["stateGuards"]),
        },
        "widePanelPlacement": {
            "appliesTo": ["flight_academy", "abyss_carnival", "molten_sugar_kingdom", "neon_monster_jam"],
            "ornamentalDividerKeepoutYNorm": [0.604, 0.638],
            "line1YNorm": 0.566,
            "line2YNorm": 0.680,
            "hasStatusBulbs": True,
            "statusBulbsYNorm": 0.736,
            "line1Font": "arcade_cyan",
            "line2Font": "arcade_cyan",
            "line2TintDefault": "#FFE85A",
            "rule": (
                "Default fallback matches Abyss Carnival & Flight Academy. Game engine and preview renderer MUST read "
                "per-table coordinates from widePanelPlacementByTable[<tableId>] below (verbatim from "
                "show_overlap_policy.json v2.4) so every table's painted frame, neon tubes, dividers, and bulbs align 1:1."
            ),
        },
        "widePanelPlacementByTable": _copy.deepcopy(ch_hud["widePanelPlacementByTable"]),
        "phoneAndPortraitStripPlacement": {
            "container": "hud_strip_center_bay",
            "statusSlotContainer": "hud_strip_status_bay",
            "stripTakeoverMinTier": 5,
            "stripSingleLinePerBayOnly": True,
            "minStripGlyphHeightPt": 10.0,
            "maxContinuousScoreHiddenSec": 3.6,
            "scoreRevealBreatherSec": 1.2,
            "overflowBehavior": "defer_next_takeover_until_breather_complete",
            "tier5to6PhaseMode": "single_phase_only",
            "tier7to11PhaseMode": "even_50_50_two_phase_split",
            "tier7to11MinPhaseSec": 0.80,
            "tier1to4Behavior": ch_hud["phoneAndPortraitStripPlacement"]["tier1to4Behavior"],
            "tier3to4Behavior": ch_hud["phoneAndPortraitStripPlacement"]["tier3to4Behavior"],
            "tier5to6Behavior": "Vertical flip (0.18 s easeOutCubic) replaces both bays in SINGLE-PHASE mode (Left = stripTitle >= 10.0 pt, Right = stripBadge >= 10.0 pt) for 1.1-1.4 s, then flips back to rolling score (respecting maxContinuousScoreHiddenSec = 3.6 s).",
            "tier7to11Behavior": "Full-strip LED takeover (zoom_slam or wipe_left) displays single-line >= 10.0 pt EVEN 50/50 2-phase stripTitle -> stripSubtitle (>= 0.80 s per phase) in Left Bay and stripBadge in Right Bay for 1.6-1.8 s, then wipes back to rolling score (deferring the next queued takeover until after a 1.2 s breather whenever continuous hidden score would exceed 3.6 s).",
            "restoreTarget": "Live comma-grouped score and status telemetry.",
        },
        "statusTelemetryFormat": {
            "liveValueTokensSource": "game_code_today/moments.md",
            "ballBase": "BALL {ball}",
            "appendMultiplierWhenGt1": " {mult}X",
            "appendExtraBallsWhenGt0": " +{extra_balls}",
            "activeModeFormat": "{mode} {seconds}S",
            "locksFormat": "LOCK {locks}/3",
            "idleLowerBaySource": "baselineStatusDisplay",
            "showBestDuringActivePlay": False,
            "idleLowerBayRule": "Each table's baselineStatusDisplay always owns the wide panel lower bay during active play (live mode, progress, and table telemetry), except when a ball rests untouched at the plunger for >= 4.0 s and idleHints displays until the player touches/pulls the plunger or launches. BEST is NOT shown in the lower bay during play (shown on Main Carousel, High Scores, Game Over, and optionally in the brief 1.5 s ball-serve banner).",
            "jewelsSource": "first 6 mode or sortie lamps; lit when brightness > 0.5",
        },
        "idleHints": {
            "showAfterIdleAtPlungerSec": 4.0,
            "cancelsImmediatelyOnPlungerInput": True,
            "displayRule": (
                "Displays only when a ball rests untouched in the shooter lane for >= 4.0 s (unified with "
                "launchToFirstBallFlow.idleLaunchHintAfterSec = 4.0). Cancels immediately on plunger touch/pull, "
                "launch, pause, or tilt."
            ),
            "touch":   {"line1": "HOLD SIDES TO FLIP",   "line2": "HOLD TO LAUNCH"},
            "desktop": {"line1": "Z / FLIP  X . NUDGE",  "line2": "HOLD SPACE TO LAUNCH"},
            "phoneStrip": {
                "mode": "single_line_alternating_left_bay",
                "alternatingLeftBay": ["HOLD TO LAUNCH", "SIDES TO FLIP"],
                "alternateEverySec": 2.0,
                "rightBay": "LAUNCH!",
                "font": "arcade_cyan",
                "leftBayColorRgb": [155, 246, 255],
                "rightBayColorRgb": [255, 232, 128],
                "cancelsImmediatelyOnPlungerInput": True,
            },
        },
        "typeStyles": {
            "scoreGoldRgb":    [255, 232, 128],
            "headlineCyanRgb": [155, 246, 255],
            "alertMagentaRgb": [255, 165, 230],
            "positiveLimeRgb": [155, 255, 170],
            "warningAmberRgb": [255, 200, 105],
            "dropShadow": {"offsetPx": [2, 3], "alpha": 0.78},
            "additiveGlowAlpha": 0.24,
            "ledTextStylingRef": "hudBehavior.ledTextStyling (authoritative dark outline stroke + colored outer halo + soft drop shadow for all LED Status Board text)",
            "controlShadow": {"offsetPx": [3, 6], "blurPx": 8, "alpha": 0.62},
            "plungerPullBar": {
                "widthPt": 6.0,
                "gradientRgb": [[46, 228, 255], [255, 224, 96], [255, 118, 36]],
                "smooth120Hz": True,
            },
        },
    }

    moments: dict[str, Any] = {
        "schemaVersion": "1.1",
        "eventNamingSource": "game_code_today/moments.md",
        "start": {
            "readyBanner": {"line1": "BALL {ball}", "line2": "READY TO LAUNCH", "durationSec": 1.6},
            "giRampSec": 0.35, "giFrom": 0.22, "giTo": 0.36,
            "musicFadeInSec": 0.45,
        },
        "ball": {
            "serveDelaySec": 0.30,
            "cancelOnEvents": ["launch", "tilt", "game_over"],
            "banner": {"line1": "BALL {ball}", "line2": "BEST {best}", "durationSec": 1.5},
            "jewelStripWave": True,
        },
        "ball_save": {
            "banner": {"line1": "BALL SAVED!", "line2": "SHOOT AGAIN", "durationSec": 1.8, "uiMessageTier": 3},
            "hudRimPulseSec": 1.2,
            "autoLaunchDelaySec": 0.65,
        },
        "drain_and_bonus": {
            "events": ["drain", "bonus", "shoot_again"],
            "suppressDrainWhenBallsInPlayGt1": True,
            "keepTiltDarkWhenTiltLocked": True,
            "settleDelaySec": 0.35,
            "bonusCountDurationSec": 2.20,
            "bonusSkippableByFlipper": True,
            "bonusSkipInput": "either_flipper",
            "bonusSkipRule": "Either single flipper press (flip:left or flip:right, or both) immediately skips the end-of-ball bonus count.",
            "bonusBanner": {"line1": "BONUS {base} X {bonus_x}", "line2": "{total}", "uiMessageTier": 4},
            "shootAgainFollowsBonus": True,
            "bonusBeforeGameOverRule": True,
            "shootAgainBanner": {"line1": "SHOOT AGAIN", "line2": "BALL {ball}", "durationSec": 1.00, "uiMessageTier": 4},
            "nextBallBeatSec": 0.35,
        },
        "extra_ball": {
            "banner": {"line1": "EXTRA BALL", "line2": "SHOOT AGAIN LIT", "durationSec": 2.4, "uiMessageTier": 4},
            "jewelStripWave": True,
            "hudRimPulseSec": 1.6,
        },
        "tilt": {
            "banner": {"line1": "TILT!", "line2": "BONUS LOST", "durationSec": 2.2, "uiMessageTier": 5},
            "warn1Banner": {"line1": "DANGER", "line2": "CAREFUL NUDGE", "durationSec": 1.2, "uiMessageTier": 3},
            "warn2Banner": {"line1": "DANGER DANGER", "line2": "LAST WARNING", "durationSec": 1.4, "uiMessageTier": 3},
            "hudRimDimAlpha": 0.08,
            "cancelBallSaveAndBonus": True,
            "suppressBonusZeroText": True,
        },
        "pause": {
            "screen": "pause_menu",
            "enterSec": 0.20,
            "showAndQueueBehavior": "freeze_all_shows_and_queue",
            "autoPauseOnBackgroundOrResizePct": 20.0,
            "autoPauseScreen": "pause_interrupted",
            "musicDuckDb": -8.0,
            "musicDuckSec": 0.06,
        },
        "resume": {
            "exitSec": 0.16,
            "physicsFrozenDuringExit": True,
            "physicsResumesAt": "transition_complete",
            "fromInterruptedGraceSec": 0.60,
            "fromInterruptedGraceCue": "subtle READY ring glow on ball position so player tracks ball immediately",
            "musicRestoreSec": 0.18,
        },
        "game_over": {
            "drainBeatSec": 0.60,
            "topNPerTable": 5,
            "initialsEnabledOnAllTables": True,
            "initialsInputGuardSec": 0.90,
            "gameOverInputGuardSec": 0.90,
            "flightAcademyScreen": "game_over",
            "packTablesScreen": "game_over_pack",
            "menuMusicCrossfadeDelaySec": 1.20,
            "menuMusicCrossfadeSec": 0.80,
        },
        "attract": {
            "idleTimeoutFromTitleSec": 20.0,
            "idleTimeoutFromGameOverSec": 25.0,
            "enterCrossfadeSec": 0.80,
            "wakeCrossfadeSec": 0.18,
            "cancelOnEvents": ["start"],
            "wakeOnTouch": ["any_touch"],
            "wakeOnDesktop": ["any_click", "any_key"],
            "cycleSec": 24.0,
            "stages": [
                {"t0": 0.0,  "t1": 8.0,  "mode": "table_light_show_demo",
                 "giBreathRange": [0.30, 0.72], "giBreathHz": 0.35, "lampChaseMaxHz": 2.0,
                 "marqueeTextTouch": "TAP ANYWHERE TO PLAY",
                 "marqueeTextDesktop": "PRESS ANY KEY OR CLICK TO PLAY"},
                {"t0": 8.0,  "t1": 16.0, "mode": "high_scores_carousel",
                 "autoTabSec": 4.0, "dynamicFromBundledTables": True,
                 "singleTableBehavior": "stay_on_bundled_table_without_switching_tabs",
                 "tables": ["abyss_carnival", "molten_sugar_kingdom", "neon_monster_jam"]},
                {"t0": 16.0, "t1": 24.0, "mode": "featured_table_spotlight",
                 "usesAmbientShow": "title_ambient"},
            ],
            "reduceMotion": {"lampChaseMaxHz": 0.0, "giSteady": 0.38, "fadeOnly": True},
        },
    }

    _gf_path = HERE.parent / "tables" / "gameplay_feel.json"
    _gf = json.loads(_gf_path.read_text(encoding="utf-8")) if _gf_path.exists() else {}
    _flip_tiers = _gf.get("strengthSensoryResponse", {}).get("haptics", {}).get("iphoneCoreHaptics", {}).get("flipTiers", [])
    _ctrl_rumble = _gf.get("strengthSensoryResponse", {}).get("haptics", {}).get("controllerRumble", {})
    haptics: dict[str, Any] = {
        "schemaVersion": "2.0",
        "gameplayFeelFile": "../tables/gameplay_feel.json",
        "platforms": ["iphone_only"],
        "disabledOn": ["ipad", "macos", "linux"],
        "respectSettingsKey": "settings.hapticsEnabled",
        "engine": "CoreHaptics_CHHapticPattern_with_UIImpact_fallback",
        "events": {
            "flip:left":         {"style": "dynamic_by_press_strength", "strengthInput": "pressStrength01", "intensity": 0.55, "sharpness": 0.85, "durationSec": 0.026, "tiers": _copy.deepcopy(_flip_tiers), "cooldownMs": 20},
            "flip:right":        {"style": "dynamic_by_press_strength", "strengthInput": "pressStrength01", "intensity": 0.55, "sharpness": 0.85, "durationSec": 0.026, "tiers": _copy.deepcopy(_flip_tiers), "cooldownMs": 20},
            "ball_flipper_hit":  {"style": "dynamic_by_ball_exit_speed", "formula": "impactNorm = clamp(ballExitSpeedUnitsPerSec / 2400.0, 0.0, 1.0); intensity = 0.20 + 0.68 * impactNorm", "intensityRange": [0.20, 0.88], "sharpness": 0.90, "durationSec": 0.018, "cooldownMs": 25},
            "bumper":            {"style": "medium",    "intensity": 0.78, "sharpness": 0.80, "durationSec": 0.024, "cooldownMs": 32},
            "slingshot":         {"style": "medium",    "intensity": 0.74, "sharpness": 0.84, "durationSec": 0.022, "cooldownMs": 32},
            "riser_hit":         {"style": "heavy",     "intensity": 0.88, "sharpness": 0.72, "durationSec": 0.036, "cooldownMs": 60},
            "drop_target":       {"style": "rigid",     "intensity": 0.60, "sharpness": 0.90, "cooldownMs": 30},
            "standup_target":    {"style": "light",     "intensity": 0.45, "sharpness": 0.70, "cooldownMs": 30},
            "spinner_tick":      {"style": "selection", "intensity": 0.22, "sharpness": 0.95, "cooldownMs": 35},
            "ramp_complete":     {"style": "pattern",   "sharpness": 0.72, "burstMs": [[0, 0.45], [75, 0.72]], "cooldownMs": 120},
            "plunger_pull_tick": {"style": "light",     "intensity": 0.25, "sharpness": 0.80, "everyPullFrac": 0.15},
            "launch":            {"style": "heavy",     "intensity": 0.85, "sharpness": 0.60, "cooldownMs": 150},
            "nudge_bump":        {"style": "heavy",     "intensity": 0.90, "sharpness": 0.40, "cooldownMs": 120},
            "kickback":          {"style": "heavy",     "intensity": 0.88, "sharpness": 0.75, "cooldownMs": 150},
            "ball_lock":         {"style": "pattern",   "sharpness": 0.80, "burstMs": [[0, 0.65], [90, 0.85]], "cooldownMs": 200},
            "ball_save":         {"style": "pattern",   "sharpness": 0.65, "burstMs": [[0, 0.55], [110, 0.70]], "cooldownMs": 250},
            "tower_rise":        {"style": "pattern",   "sharpness": 0.45, "burstMs": [[0, 0.40], [80, 0.60], [160, 0.80]], "cooldownMs": 300},
            "jackpot":           {"style": "pattern",   "sharpness": 0.85, "burstMs": [[0, 0.75], [90, 0.88], [180, 1.00]], "cooldownMs": 250},
            "super_jackpot":     {"style": "pattern",   "sharpness": 0.90, "burstMs": [[0, 0.80], [80, 0.90], [160, 0.95], [250, 1.00]], "cooldownMs": 350},
            "multiball_start":   {"style": "pattern",   "sharpness": 0.75, "burstMs": [[0, 0.50], [70, 0.65], [140, 0.80], [210, 0.95], [300, 1.00]], "cooldownMs": 400},
            "extra_ball":        {"style": "success",   "sharpness": 0.80, "burstMs": [[0, 0.70], [120, 0.90]], "cooldownMs": 300},
            "drain":             {"style": "soft",      "intensity": 0.65, "sharpness": 0.20, "cooldownMs": 250},
            "tilt":              {"style": "error",     "sharpness": 0.30, "burstMs": [[0, 1.00], [110, 0.90]], "cooldownMs": 400},
            "ui_button_tap":     {"style": "light",     "intensity": 0.42, "sharpness": 0.80, "cooldownMs": 25},
            "ui_play_start":     {"style": "medium",    "intensity": 0.78, "sharpness": 0.75, "cooldownMs": 80},
            "ui_toggle":         {"style": "selection", "intensity": 0.50, "sharpness": 0.90, "cooldownMs": 30},
            "ui_confirm_arm":    {"style": "warning",   "intensity": 0.72, "sharpness": 0.75, "cooldownMs": 80},
            "ui_table_switch":   {"style": "selection", "intensity": 0.45, "sharpness": 0.85, "cooldownMs": 40},
            "ui_volume_step":    {"style": "light",     "intensity": 0.30, "sharpness": 0.85, "cooldownMs": 25},
            "ui_new_high_score": {"style": "success",   "sharpness": 0.85, "burstMs": [[0, 0.70], [100, 0.85], [200, 1.00]], "cooldownMs": 300},
            "ui_error":          {"style": "error",     "intensity": 0.80, "sharpness": 0.50, "cooldownMs": 120},
        },
        "controllerRumble": _copy.deepcopy(_ctrl_rumble),
    }

    audio_mix_policy: dict[str, Any] = {
        "schemaVersion": "1.0",
        "preserveStereo48kHz": True,
        "maxVoices": 24,
        "voiceStealingProtectPriorityAtLeast": 4,
        "priorityOrder": ["mechanical_0ms", "callout_and_fanfare", "ui_sfx", "music"],
        "musicTargetLufs": -15.0,
        "musicTableSelectTargetLufs": -14.5,
        "musicCrossfadeSec": 0.45,
        "pauseDuckDb": -8.0,
        "pauseDuckAttackSec": 0.06,
        "calloutDuckDb": -2.5,
        "calloutDuckAttackSec": 0.08,
        "calloutDuckReleaseSec": 0.35,
        "quickRepeatPolicy": {
            "defaultMinIntervalSec": 0.045,
            "defaultMaxConcurrent": 2,
            "defaultStealOldestFadeSec": 0.025,
            "initialsStepRule": {
                "sound": "sfx_initials_step.wav",
                "repeatCadenceSec": 0.085,
                "clipDurationSec": 0.12,
                "minIntervalSec": 0.055,
                "maxConcurrent": 2,
                "stealOldestFadeSec": 0.025,
            },
        },
        "mutePolicy": {
            "soundBusMuteRampSec": 0.03,
            "musicBusMuteRampSec": 0.03,
            "stopActiveSfxOnMute": True,
            "volumeZeroMutesImmediately": True,
            "musicUnmuteResumeBehavior": "fade_in_30ms_without_click",
        },
        "voicePriorityScale": _copy.deepcopy(ch_audio["voicePriorityScale"]),
        "lifecycleAudioSequencing": _copy.deepcopy(ch_audio["lifecycleAudioSequencing"]),
        "voicePolicy": {
            "singleVoiceChannelOnly": True,
            "priorityScaleRef": "audioMixPolicy.voicePriorityScale",
            "equalOrLowerPriorityDuringActive": "drop",
            "samePriorityInterrupts": False,
            "singleTableVoiceRule": (
                "When bundledTableCount == 1 (N == 1), skip vo_select_table ('Select table') completely — never prompt "
                "the player to choose among tables when only one table is bundled. Launch plays vo_multiball_academy; "
                "returning to the Main Page from Pause or Game Over stays silent on voice."
            ),
            "tableBrowseReplaceCategory": {
                "category": "table_browse",
                "priority": 72,
                "allowSamePriorityInterrupt": True,
                "replaceOwnCategory": True,
                "interruptFadeSec": 0.040,
                "note": "Allows rapid carousel swiping/stepping between tables (vo_table_*, priority 72) to immediately crossfade straight to the newly focused table name rather than dropping it.",
            },
            "higherPriorityInterrupts": True,
            "interruptFadeSec": 0.040,
            "tableOpeningVoiceRule": _copy.deepcopy(ch_audio["voicePriorityScale"]["voiceArbitrationRule"]["tableOpeningVoiceRule"]),
            "recentTableSelectDedupSec": None,
            "gameOverRankUpSequencing": (
                "vo_game_over (priority 94) plays to completion (0.05..1.45 s); if newRankAchieved is true, "
                "sfx_rank_up + vo_rank_up (priority 97) begin cleanly at 1.55 s (strictly above 94, never dropped); "
                "vo_new_high_score (priority 98) sits strictly above both."
            ),
            "nonInterruptingRule": (
                "Matches show_overlap_policy.json voiceArbitrationRule with explicit table_browse exception: only one "
                "announcer line speaks at a time; a new line interrupts when new.priority > current.priority (40 ms fade) "
                "OR within replaceCategory 'table_browse' (priority 72) during rapid carousel browsing; all other equal or lower lines drop."
            ),
        },
    }

    return hud_behavior, moments, haptics, audio_mix_policy


# =============================================================================
# 30 FPS MOTION REFERENCE RENDERER (STRICTLY FROM `ui.json` + `export/` PNGs!)
# =============================================================================

def _additive_paste(dst: Image.Image, src: Image.Image, cx: float, cy: float,
                    scale: float = 1.0, alpha: float = 1.0, angle_deg: float = 0.0,
                    tint_rgb: tuple[int, int, int] | None = None,
                    scale_x: float | None = None, scale_y: float | None = None,
                    clip_box: tuple[int, int, int, int] | None = None,
                    soft_bottom_clip_px: int = 0):
    """Paste an RGBA sprite additively onto an RGB/RGBA canvas centered at (cx, cy).
    Supports optional non-uniform `(scale_x, scale_y)`, rectangular `clip_box`, and soft bottom feathering."""
    sx = scale if scale_x is None else scale_x
    sy = scale if scale_y is None else scale_y
    if alpha <= 0.005 or sx <= 0.01 or sy <= 0.01:
        return
    im = src
    nw = max(2, int(round(im.width * sx)))
    nh = max(2, int(round(im.height * sy)))
    if nw != im.width or nh != im.height:
        im = im.resize((nw, nh), Image.Resampling.BILINEAR)
    if abs(angle_deg) > 0.05:
        im = im.rotate(-angle_deg, resample=Image.Resampling.BILINEAR, expand=True)
    arr = np.asarray(im, dtype=np.float32)
    a = (arr[..., 3:4] / 255.0) * clamp01(alpha)
    rgb = arr[..., :3] * a
    if tint_rgb is not None:
        tr, tg, tb = tint_rgb[0] / 255.0, tint_rgb[1] / 255.0, tint_rgb[2] / 255.0
        lum = 0.299 * rgb[..., 0] + 0.587 * rgb[..., 1] + 0.114 * rgb[..., 2]
        rgb[..., 0] = lum * tr * 1.15 + rgb[..., 0] * 0.25
        rgb[..., 1] = lum * tg * 1.15 + rgb[..., 1] * 0.25
        rgb[..., 2] = lum * tb * 1.15 + rgb[..., 2] * 0.25

    x0 = int(round(cx - im.width / 2.0))
    y0 = int(round(cy - im.height / 2.0))
    W, H = dst.size
    cx0, cy0, cx1, cy1 = (0, 0, W, H) if clip_box is None else (
        max(0, clip_box[0]), max(0, clip_box[1]), min(W, clip_box[2]), min(H, clip_box[3])
    )
    dx0, dy0 = max(cx0, x0), max(cy0, y0)
    dx1, dy1 = min(cx1, x0 + im.width), min(cy1, y0 + im.height)
    if dx1 <= dx0 or dy1 <= dy0:
        return
    sx0, sy0 = dx0 - x0, dy0 - y0
    sx1, sy1 = sx0 + (dx1 - dx0), sy0 + (dy1 - dy0)

    src_slice = rgb[sy0:sy1, sx0:sx1]
    if soft_bottom_clip_px > 0 and clip_box is not None:
        ys_abs = np.arange(dy0, dy1, dtype=np.float32)[:, None, None]
        fade = np.clip((float(cy1) - ys_abs) / float(soft_bottom_clip_px), 0.0, 1.0)
        src_slice = src_slice * fade

    patch = np.asarray(dst.crop((dx0, dy0, dx1, dy1)), dtype=np.float32)
    patch[..., :3] = np.clip(patch[..., :3] + src_slice, 0.0, 255.0)
    dst.paste(Image.fromarray(patch.astype(np.uint8), dst.mode), (dx0, dy0))


def _alpha_paste_xform(dst: Image.Image, src: Image.Image, cx: float, cy: float,
                       scale: float = 1.0, alpha: float = 1.0, angle_deg: float = 0.0,
                       brightness: float = 1.0):
    """Alpha-composite an RGBA sprite with scale, alpha, angle, and brightness."""
    if alpha <= 0.005 or scale <= 0.01:
        return
    im = src
    nw = max(2, int(round(im.width * scale)))
    nh = max(2, int(round(im.height * scale)))
    if nw != im.width or nh != im.height:
        im = im.resize((nw, nh), Image.Resampling.LANCZOS)
    if abs(angle_deg) > 0.05:
        im = im.rotate(-angle_deg, resample=Image.Resampling.BICUBIC, expand=True)
    if brightness < 0.99 or alpha < 0.99:
        arr = np.asarray(im, dtype=np.float32)
        if brightness < 0.99:
            arr[..., :3] = np.clip(arr[..., :3] * brightness, 0.0, 255.0)
        if alpha < 0.99:
            arr[..., 3] = np.clip(arr[..., 3] * clamp01(alpha), 0.0, 255.0)
        im = Image.fromarray(arr.astype(np.uint8), "RGBA")
    x0 = int(round(cx - im.width / 2.0))
    y0 = int(round(cy - im.height / 2.0))
    dst.alpha_composite(im, (x0, y0))


def _make_contact_sheet(frames_dir: Path, out_path: Path, n_frames: int, fps: int,
                        cols: int = 4, rows: int = 3):
    """Build a crisp labeled contact sheet from evenly spaced frames of a rendered motion clip."""
    from PIL import ImageDraw
    n_tiles = cols * rows
    idxs = [min(n_frames - 1, int(round(i * (n_frames - 1) / max(1, n_tiles - 1)))) for i in range(n_tiles)]
    sample = Image.open(frames_dir / f"{idxs[0] + 1:04d}.jpg")
    sw, sh = sample.size
    tile_w = 360 if sw >= sh else 220
    tile_h = int(round(tile_w * sh / float(sw)))
    pad = 6
    sheet = Image.new("RGB", (cols * tile_w + (cols + 1) * pad, rows * tile_h + (rows + 1) * pad), (6, 9, 22))
    dr = ImageDraw.Draw(sheet)
    for ti, fi in enumerate(idxs):
        r, c = divmod(ti, cols)
        im = Image.open(frames_dir / f"{fi + 1:04d}.jpg").resize((tile_w, tile_h), Image.Resampling.LANCZOS)
        x0 = pad + c * (tile_w + pad)
        y0 = pad + r * (tile_h + pad)
        sheet.paste(im, (x0, y0))
        lbl = f"{fi / float(fps):.2f}s"
        dr.rectangle([x0 + 4, y0 + 4, x0 + 54, y0 + 20], fill=(8, 12, 28))
        dr.text((x0 + 8, y0 + 6), lbl, fill=(255, 240, 165))
    sheet.save(out_path, format="JPEG", quality=90, optimize=True)


def _load_fonts_readonly() -> dict[str, Any]:
    """Load already-exported glyph atlases strictly read-only from `export/glyphs_metrics.json`
    so rendering motion clips NEVER rewrites or mutates `glyphs_metrics.json`."""
    metrics = json.loads((EXPORT / "glyphs_metrics.json").read_text(encoding="utf-8"))
    loaded: dict[str, Any] = {}
    for fkey, fmeta in metrics["fonts"].items():
        atlas = Image.open(EXPORT / fmeta["file"]).convert("RGBA")
        imgs = {}
        for ch, g in fmeta["glyphs"].items():
            crop = atlas.crop((g["x"], g["y"], g["x"] + g["w"], g["y"] + g["h"]))
            imgs[ch] = (crop, int(g["yOffset"]), int(g["advance"]))
        loaded[fkey] = (int(fmeta["lineHeight"]), int(fmeta["spaceAdvance"]), imgs)
    return loaded


def render_motion_sequences(ui_doc: dict[str, Any], out_dir: Path, loaded_fonts: dict, helpers: dict,
                            fps: int = 30, only_clip: str | None = None):
    """Render all 16 live `ui.json v5.20`-driven 30 fps reference motion sequences (Desktop 1280x960
    AND iPhone 16 Pro 603x1311) strictly using active bundled tables (Abyss Carnival, Molten Sugar
    Kingdom, Voltage Fang Festival), with zero legacy Title/Flight Academy/Choose-a-Table screens."""
    import shutil
    import menu_builder as mb_mod

    render_glyph_string = helpers["render_glyph_string"]
    center_crop_resize = helpers["center_crop_resize"]
    trim_alpha_fn = helpers["trim_alpha"]

    out_dir.mkdir(parents=True, exist_ok=True)
    # Remove retired legacy clip folders on full renders so `motion/menus/` stays 1:1 with `motion.json`
    if only_clip is None:
        for legacy in ("title_intro", "table_select_switch", "game_over_rank", "how_to_play_switch",
                       "app_launch_to_title", "table_select_swipe", "table_launch", "new_high_score"):
            lp = out_dir / legacy
            if lp.exists() and lp.is_dir():
                shutil.rmtree(lp)

    motion_spec = ui_doc["motion"]
    themes = ui_doc["tableThemes"]
    active_tables = ["abyss_carnival", "molten_sugar_kingdom", "neon_monster_jam"]
    tbl_titles = {
        "abyss_carnival": "ABYSS CARNIVAL",
        "molten_sugar_kingdom": "MOLTEN SUGAR KINGDOM",
        "neon_monster_jam": "VOLTAGE FANG FESTIVAL",
    }
    tbl_meta_dt = {
        "abyss_carnival":       "BIOLUMINESCENT DEEP-SEA FUNFAIR  -  BEST: 48,925,400",
        "molten_sugar_kingdom": "VOLCANIC ROYAL CANDY FOUNDRY  -  BEST: 24,810,000",
        "neon_monster_jam":     "ROOFTOP KAIJU ROCK FESTIVAL  -  BEST: 37,540,000",
    }
    tbl_meta_ph = {
        "abyss_carnival":       "BIOLUMINESCENT DEEP-SEA FUNFAIR",
        "molten_sugar_kingdom": "VOLCANIC ROYAL CANDY FOUNDRY",
        "neon_monster_jam":     "ROOFTOP KAIJU ROCK FESTIVAL",
    }
    tbl_best_ph = {
        "abyss_carnival":       "BEST: 48,925,400",
        "molten_sugar_kingdom": "BEST: 24,810,000",
        "neon_monster_jam":     "BEST: 37,540,000",
    }

    # Shared exported assets
    logo_raw = Image.open(EXPORT / "title_logo.png").convert("RGBA")
    sheen_raw = Image.open(EXPORT / "anim_logo_sheen.png").convert("RGBA")
    card_frame = Image.open(EXPORT / "table_card_frame.png").convert("RGBA")
    marquee_bar = Image.open(EXPORT / "marquee_bar.png").convert("RGBA")
    burst_raw = Image.open(EXPORT / "anim_celebration_burst.png").convert("RGBA")
    wing_l_trim = trim_alpha_fn(Image.open(EXPORT / "anim_transition_wing_left.png").convert("RGBA"), thresh=14, pad=0)
    wing_r_trim = trim_alpha_fn(Image.open(EXPORT / "anim_transition_wing_right.png").convert("RGBA"), thresh=14, pad=0)
    bulbs_sheet = Image.open(EXPORT / "anim_bulb_glow.png").convert("RGBA")
    bulb_frames = [bulbs_sheet.crop((i * 128, 0, (i + 1) * 128, 128)) for i in range(3)]
    pb_sheet = Image.open(EXPORT / "anim_pinball_spin.png").convert("RGBA")
    pb_frames = [pb_sheet.crop((i * 192, 0, (i + 1) * 192, 192)) for i in range(4)]
    jewels_sheet = Image.open(EXPORT / "hud_jewels.png").convert("RGBA")
    jewels = [jewels_sheet.crop((i * 128, 0, (i + 1) * 128, 128)) for i in range(5)]
    medals_sheet = Image.open(EXPORT / "rank_medals.png").convert("RGBA")
    medals = [medals_sheet.crop((i * 160, 0, (i + 1) * 160, 160)) for i in range(8)]
    focus_corners = Image.open(EXPORT / "anim_focus_corners.png").convert("RGBA")
    fx_sheet = Image.open(EXPORT / "menu_fx.png").convert("RGBA")
    fx = {
        "fx_comet_trail":     fx_sheet.crop((0,   0,   256, 256)),
        "fx_spark_burst":     fx_sheet.crop((256, 0,   512, 256)),
        "fx_confetti_spritz": fx_sheet.crop((512, 0,   768, 256)),
        "fx_glint_flare":     fx_sheet.crop((0,   256, 256, 512)),
        "fx_neon_ring":       fx_sheet.crop((256, 256, 512, 512)),
        "fx_bloom_orb":       fx_sheet.crop((512, 256, 768, 512)),
    }
    tog_track_off = Image.open(EXPORT / "toggle_track_off.png").convert("RGBA")
    tog_track_on = Image.open(EXPORT / "toggle_track_on.png").convert("RGBA")
    tog_knob_off = Image.open(EXPORT / "toggle_knob_off.png").convert("RGBA")
    tog_knob_on = Image.open(EXPORT / "toggle_knob_on.png").convert("RGBA")
    vu_frame = Image.open(EXPORT / "volume_bar_frame.png").convert("RGBA")
    vu_sheet = Image.open(EXPORT / "volume_lamps.png").convert("RGBA")
    vu_lamps = [vu_sheet.crop((i * 64, 0, (i + 1) * 64, 160)) for i in range(3)]
    bulb_anchors = ui_doc["menuAnimations"]["items"][2]["bulbCentersNormInTableCardFrame"]

    card_arts = {
        "abyss_carnival": Image.open(TABLES_DIR / "abyss_carnival" / "export" / "backglass.png").convert("RGB"),
        "molten_sugar_kingdom": Image.open(TABLES_DIR / "molten_sugar_kingdom" / "export" / "backglass.png").convert("RGB"),
        "neon_monster_jam": Image.open(EXPORT / "table_art_voltage_fang.png").convert("RGB"),
    }

    # Device profile table: Desktop 1280x960 (1.0x), iPhone 16 Pro 603x1311 (0.5x of 1206x2622)
    DEV_PROFILES = {
        "desktop_mac_linux": {"tag": "desktop", "ds": 1.0, "W": 1280, "H": 960,  "sc_eff": 1.0},
        "iphone_16_pro":     {"tag": "iphone",  "ds": 0.5, "W": 603,  "H": 1311, "sc_eff": 1.5},
    }

    # Exact 9-slice source-pixel insets matching `menu_builder.py` and `ui.json` `nineSlicePolicy` 1:1
    NS_INSETS_MM = (
        ("export/btn_play_", [456, 248, 456, 248]),
        ("export/btn_menu_", [390, 274, 390, 274]),
        ("export/btn_danger_", [348, 304, 348, 304]),
        ("export/btn_secondary_", [230, 160, 230, 160]),
        ("export/tab_", [96, 60, 96, 60]),
        ("export/volume_bar_frame.png", [80, 56, 80, 56]),
        ("export/panel_console_tall.png", [226, 440, 226, 240]),
        ("export/panel_console_wide.png", [385, 450, 385, 340]),
        ("export/dialog_frame.png", [290, 440, 290, 320]),
        ("export/marquee_bar.png", [110, 52, 110, 52]),
    )

    def _lookup_ns_mm(asset_path: str) -> list[int] | None:
        for pref, ins in NS_INSETS_MM:
            if asset_path.startswith(pref):
                return ins
        return None

    def _render_nine_slice_mm(src: Image.Image, tw: int, th: int, insets: list[int]) -> Image.Image:
        sw, sh = src.size
        l, t, r, b = insets
        bsc = min(tw / float(sw), th / float(sh))
        dl = max(1, min(int(round(l * bsc)), tw // 2))
        dr = max(1, min(int(round(r * bsc)), tw - dl))
        dt = max(1, min(int(round(t * bsc)), th // 2))
        db = max(1, min(int(round(b * bsc)), th - dt))
        out_ns = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
        xs_s = [0, l, sw - r, sw]
        ys_s = [0, t, sh - b, sh]
        xs_d = [0, dl, tw - dr, tw]
        ys_d = [0, dt, th - db, th]
        for ry_i in range(3):
            for rx_i in range(3):
                dw_p = xs_d[rx_i + 1] - xs_d[rx_i]
                dh_p = ys_d[ry_i + 1] - ys_d[ry_i]
                if dw_p > 0 and dh_p > 0:
                    patch = src.crop((xs_s[rx_i], ys_s[ry_i], xs_s[rx_i + 1], ys_s[ry_i + 1]))
                    out_ns.alpha_composite(patch.resize((dw_p, dh_p), Image.Resampling.LANCZOS), (xs_d[rx_i], ys_d[ry_i]))
        return out_ns

    def dev_els(dev_key: str, screen_key: str) -> dict[str, dict]:
        ds = DEV_PROFILES[dev_key]["ds"]
        out = {}
        for e in ui_doc["menuScreens"][dev_key][screen_key]["elements"]:
            x, y, w, h = e["drawRectPx"]
            ec = dict(e)
            ec["_devKey"] = dev_key
            ec["r"] = (x * ds, y * ds, w * ds, h * ds)
            ec["cx"] = (x + w * 0.5) * ds
            ec["cy"] = (y + h * 0.5) * ds
            ec["w"] = max(1, int(round(w * ds)))
            ec["h"] = max(1, int(round(h * ds)))
            out[e["id"]] = ec
        return out

    def dev_usable(dev_key: str) -> tuple[float, float, float, float]:
        ds = DEV_PROFILES[dev_key]["ds"]
        lay = ui_doc["layouts"][dev_key]
        sc = float(lay["scaleFactor"])
        sf = lay["safeInsetsPt"]
        W_px, H_px = lay["canvasPx"]
        ux0 = sf["left"] * sc * ds
        uy0 = sf["top"] * sc * ds
        uw = (W_px - (sf["left"] + sf["right"]) * sc) * ds
        uh = (H_px - (sf["top"] + sf["bottom"]) * sc) * ds
        return ux0, uy0, uw, uh

    def save_jpg(im: Image.Image, path: Path):
        im.convert("RGB").save(path, format="JPEG", quality=91, optimize=True)

    def make_card(tid: str, cw: int, ch: int) -> Image.Image:
        c = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
        wx, wy, ww, wh = int(round(cw * 0.160)), int(round(ch * 0.280)), int(round(cw * 0.680)), int(round(ch * 0.560))
        c.alpha_composite(center_crop_resize(card_arts[tid], ww, wh).convert("RGBA"), (wx, wy))
        c.alpha_composite(card_frame.resize((cw, ch), Image.Resampling.LANCZOS), (0, 0))
        return c

    def shade_card(im: Image.Image, dim: float) -> Image.Image:
        if dim >= 0.99:
            return im
        arr = np.asarray(im, dtype=np.float32).copy()
        w_sh = clamp01((1.0 - dim) / 0.42)
        arr[..., :3] *= dim
        arr[..., 0] = arr[..., 0] * (1.0 - 0.16 * w_sh) + 10.0 * (0.16 * w_sh)
        arr[..., 1] = arr[..., 1] * (1.0 - 0.16 * w_sh) + 14.0 * (0.16 * w_sh)
        arr[..., 2] = arr[..., 2] * (1.0 - 0.16 * w_sh) + 34.0 * (0.16 * w_sh)
        return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGBA")

    def draw_card_bulbs(dst: Image.Image, card_cx: float, card_cy: float, card_w: float, card_h: float, t: float, rgb_a, rgb_b):
        x0, y0 = card_cx - card_w / 2.0, card_cy - card_h / 2.0
        for bi, (bxn, byn) in enumerate(bulb_anchors):
            phase = (t * 2.0 - bi * 0.077) % 1.0
            bright = 0.35 + 0.65 * (0.5 + 0.5 * math.sin(phase * 2.0 * math.pi))
            col = rgb_a if (bi % 2 == 0) else rgb_b
            b_px = card_w * lerp(0.066, 0.094, bright)
            _additive_paste(dst, bulb_frames[2 if bright > 0.72 else 1], x0 + bxn * card_w, y0 + byn * card_h,
                            scale=b_px / 128.0, alpha=bright * 0.85, tint_rgb=col)

    def draw_focus_brackets(dst: Image.Image, rx: float, ry: float, rw: float, rh: float, sc_eff: float, alpha: float = 1.0,
                            draw_plate: bool = False):
        from PIL import ImageDraw
        fh = motion_spec["control_feedback"]["focus_hover"]
        exp = fh["cornerInsetExpandPt"] * sc_eff
        min_c = fh.get("minCornerSizePt", 22.0)
        csz = max(int(round(min_c * sc_eff)), int(round(min(max(min_c, rh / sc_eff * 0.46), 32.0) * sc_eff)))
        if draw_plate:
            gp = fh.get("focusGlowPlate", {})
            p_exp = gp.get("expandPt", 4.0) * sc_eff
            p_rad = max(6, int(round(gp.get("cornerRadiusPt", 16.0) * sc_eff)))
            p_w = max(2, int(round(gp.get("borderPt", 2.5) * sc_eff)))
            _additive_paste(dst, fx["fx_bloom_orb"], rx + rw * 0.5, ry + rh * 0.5,
                            scale_x=(rw * 1.18) / 256.0, scale_y=(rh * 1.85) / 256.0,
                            alpha=0.28 * alpha, tint_rgb=tuple(gp.get("outerHaloRgb", [80, 238, 255])))
            ov = Image.new("RGBA", dst.size, (0, 0, 0, 0))
            od = ImageDraw.Draw(ov)
            c_in = tuple(gp.get("colorRgb", [255, 224, 96]))
            c_out = tuple(gp.get("outerHaloRgb", [80, 238, 255]))
            od.rounded_rectangle([rx - p_exp - 2, ry - p_exp - 2, rx + rw + p_exp + 2, ry + rh + p_exp + 2],
                                 radius=p_rad + 2, outline=(*c_out, int(round(160 * alpha))), width=p_w + 2)
            od.rounded_rectangle([rx - p_exp, ry - p_exp, rx + rw + p_exp, ry + rh + p_exp],
                                 radius=p_rad, outline=(*c_in, int(round(235 * alpha))), width=p_w)
            dst.alpha_composite(ov, (0, 0))
        q = focus_corners.width // 2
        tint_c = tuple(fh.get("cornerTintRgb", [255, 245, 175]))
        boost = float(fh.get("cornerBoostGain", 1.35))
        coords = [
            (0, 0, rx - exp, ry - exp),
            (q, 0, rx + rw + exp - csz, ry - exp),
            (0, q, rx - exp, ry + rh + exp - csz),
            (q, q, rx + rw + exp - csz, ry + rh + exp - csz),
        ]
        for qx, qy, dx, dy in coords:
            cr = focus_corners.crop((qx, qy, qx + q, qy + q)).resize((csz, csz), Image.Resampling.LANCZOS)
            arr = np.asarray(cr, dtype=np.float32).copy()
            lum = 0.299 * arr[..., 0] + 0.587 * arr[..., 1] + 0.114 * arr[..., 2]
            arr[..., 0] = np.clip((arr[..., 0] * 0.45 + lum * (tint_c[0] / 255.0) * 0.85) * boost, 0, 255)
            arr[..., 1] = np.clip((arr[..., 1] * 0.45 + lum * (tint_c[1] / 255.0) * 0.85) * boost, 0, 255)
            arr[..., 2] = np.clip((arr[..., 2] * 0.45 + lum * (tint_c[2] / 255.0) * 0.85) * boost, 0, 255)
            arr[..., 3] = np.clip(arr[..., 3] * clamp01(alpha), 0, 255)
            cr_b = Image.fromarray(arr.astype(np.uint8), "RGBA")
            _alpha_paste_xform(dst, cr_b, dx + csz / 2.0, dy + csz / 2.0, alpha=1.0)
            _additive_paste(dst, cr_b, dx + csz / 2.0, dy + csz / 2.0, alpha=0.45 * alpha, tint_rgb=tint_c)

    def compose_sliding_toggle(u: float, tw: int, th: int) -> Image.Image:
        """Render the exact sliding toggle switch from `toggle_track_off`, feathered `toggle_track_on`,
        and octagonal `toggle_knob_off`/`toggle_knob_on` matching `ui.json` `slidingParts` 1:1."""
        sp = ui_doc["menuAssets"]["toggleSwitch"]["slidingParts"]
        u = clamp01(u)
        W_t, H_t = tog_track_off.size
        out = tog_track_off.copy()
        kx_norm = lerp(sp["knobOffCenterNorm"][0], sp["knobOnCenterNorm"][0], u)
        ky_norm = sp["knobOffCenterNorm"][1]
        kx = kx_norm * W_t
        if u > 0.001:
            xs = np.arange(W_t, dtype=np.float32)[None, :]
            fw = sp["tubeRevealFeatherWidthNorm"] * W_t
            t_r = np.clip((kx + fw * 0.5 - xs) / fw, 0.0, 1.0)
            a_r = t_r * t_r * (3.0 - 2.0 * t_r)
            ta = np.asarray(tog_track_on, dtype=np.float32).copy()
            ta[..., 3] *= a_r
            out.alpha_composite(Image.fromarray(np.clip(ta, 0, 255).astype(np.uint8), "RGBA"), (0, 0))
        k_mix = Image.fromarray(
            np.clip((1.0 - u) * np.asarray(tog_knob_off, np.float32) + u * np.asarray(tog_knob_on, np.float32), 0, 255).astype(np.uint8),
            "RGBA",
        )
        out.alpha_composite(k_mix, (int(round(kx - k_mix.width / 2.0)), int(round(ky_norm * H_t - k_mix.height / 2.0))))
        return out.resize((tw, th), Image.Resampling.LANCZOS)

    def render_vu_bar(level: int, bw: int, bh: int, pop_idx: int = -1, pop_scale: float = 1.0) -> Image.Image:
        out = vu_frame.resize((bw, bh), Image.Resampling.LANCZOS)
        ix_n, iy_n, iw_n, ih_n = ui_doc["menuAssets"]["volumeMeter"]["innerNorm"]
        ix0, iy0, iw0, ih0 = bw * ix_n, bh * iy_n, bw * iw_n, bh * ih_n
        cell_w = iw0 / 10.0
        for i in range(10):
            fi_l = 0 if i >= level else (2 if i >= 7 else 1)
            lw = max(4, int(round(cell_w * 0.80)))
            lh = max(6, int(round(ih0 * 0.94)))
            sc_l = pop_scale if i == pop_idx else 1.0
            cx_l = ix0 + (i + 0.5) * cell_w
            cy_l = iy0 + ih0 * 0.5
            _alpha_paste_xform(out, vu_lamps[fi_l].resize((lw, lh), Image.Resampling.LANCZOS), cx_l, cy_l, scale=sc_l)
        return out

    def load_gameplay_bg(dev_key: str, table_id: str) -> Image.Image:
        W, H = DEV_PROFILES[dev_key]["W"], DEV_PROFILES[dev_key]["H"]
        if dev_key == "desktop_mac_linux":
            p_map = {
                "abyss_carnival": HERE / "preview_gameplay_desktop.png",
                "neon_monster_jam": HERE / "preview_gameplay_neon_desktop.png",
            }
            cand = p_map.get(table_id)
            if cand and cand.exists():
                return center_crop_resize(Image.open(cand).convert("RGB"), W, H).convert("RGBA")
            sur = TABLES_DIR / table_id / "export" / "surround_mac.png"
            pf = TABLES_DIR / table_id / "preview_midgame_up.png"
            base = center_crop_resize(Image.open(sur).convert("RGB"), W, H).convert("RGBA")
            lay = ui_doc["tableSkins"][table_id]["layouts"][dev_key]
            px, py, pw, ph = lay["playfieldRectPx"]
            base.alpha_composite(Image.open(pf).convert("RGBA").resize((pw, ph), Image.Resampling.LANCZOS), (px, py))
            hp = HERE / ui_doc["tableSkins"][table_id]["hudPanel"]
            hx, hy, hw, hh = lay["hudPanel"]["rectPx"]
            base.alpha_composite(Image.open(hp).convert("RGBA").resize((hw, hh), Image.Resampling.LANCZOS), (hx, hy))
            return base
        # Portrait iPhone 16 Pro
        cand = HERE / ("preview_gameplay_iphone.png" if table_id == "abyss_carnival" else f"preview_gameplay_{table_id}_iphone.png")
        if cand.exists():
            return center_crop_resize(Image.open(cand).convert("RGB"), W, H).convert("RGBA")
        sur = TABLES_DIR / table_id / "export" / "surround_iphone.png"
        pf = TABLES_DIR / table_id / "preview_midgame_up.png"
        return center_crop_resize(Image.open(sur).convert("RGB"), W, H).convert("RGBA")

    def render_base_screen(dev_key: str, screen_key: str, bg_pf: Image.Image | None = None) -> Image.Image:
        im = mb_mod.render_menu_screen_from_ui_json(ui_doc, screen_key, dev_key, loaded_fonts, helpers, bg_pf).convert("RGBA")
        W, H = DEV_PROFILES[dev_key]["W"], DEV_PROFILES[dev_key]["H"]
        return im.resize((W, H), Image.Resampling.LANCZOS) if im.size != (W, H) else im

    def render_button_from_el(el: dict, asset_override: str | None = None,
                              text_override: str | None = None, sub_override: str | None = None,
                              text_color_override: tuple[int, int, int] | None = None) -> Image.Image:
        """Render a button strictly matching `menu_builder.py` & `ui.json` (exact 9-slice insets + exact textSlot rectPx)."""
        w, h = el["w"], el["h"]
        dev_key_el = el.get("_devKey", "desktop_mac_linux")
        ds = DEV_PROFILES[dev_key_el]["ds"]
        sc_dev = float(ui_doc["layouts"][dev_key_el]["scaleFactor"])
        st_asset = asset_override or el["states"][el["defaultState"]]
        src = Image.open(HERE / st_asset).convert("RGBA")
        ns_ins = _lookup_ns_mm(st_asset)
        im = _render_nine_slice_mm(src, w, h, ns_ins) if ns_ins else src.resize((w, h), Image.Resampling.LANCZOS)
        ex0, ey0 = float(el["drawRectPx"][0]), float(el["drawRectPx"][1])
        slots = el.get("textSlots") or []
        for si, s in enumerate(slots):
            txt = text_override if (si == 0 and text_override is not None) else (
                sub_override if (si == 1 and sub_override is not None) else s["sampleText"]
            )
            sx, sy, sw_s, sh_s = s["rectPx"]
            rel_x = (sx - ex0) * ds
            rel_y = (sy - ey0) * ds
            slot_w = max(8, int(round(sw_s * ds)))
            slot_h = max(8, int(round(sh_s * ds)))
            fs_px = max(9, int(round(float(s.get("fontSizePt", 14.0)) * sc_dev * ds)))
            col = text_color_override if (si == 0 and text_color_override is not None) else tuple(s["colorRgb"])
            glow = (*col, 75) if (s["font"] != "body_ice" and text_color_override is None) else None
            # Match `menu_builder.render_menu_screen_from_ui_json()` 1:1 — do NOT shrink `g` (which includes
            # glow/shadow padding) down to `slot_h`, or button lettering becomes half-size!
            g = render_glyph_string(loaded_fonts, s["font"], txt, fs_px,
                                    max_w=max(8, int(round(slot_w))), tracking_px=2, tint_rgb=col, glow_rgba=glow)
            gx = int(round(rel_x + (slot_w - g.width) * 0.5))
            gy = int(round(rel_y + (slot_h - g.height) * 0.5))
            im.alpha_composite(g, (max(0, gx), max(0, gy)))
        return im

    manifest_path = out_dir / "motion.json"
    existing_clips = {}
    if only_clip and manifest_path.exists():
        try:
            existing_clips = {c["name"]: c for c in json.loads(manifest_path.read_text(encoding="utf-8")).get("clips", [])}
        except Exception:
            existing_clips = {}

    manifest: dict[str, Any] = {
        "schemaVersion": "2.0",
        "uiSchemaVersion": ui_doc["schemaVersion"],
        "fps": fps,
        "resolutions": {"desktop": [1280, 960], "iphone_16_pro": [603, 1311]},
        "audioDir": "tools/art/interface/audio",
        "clips": [],
    }

    def want(clip_name: str) -> bool:
        return (only_clip is None) or (only_clip == clip_name)

    def finish_clip(name: str, dev_key: str, seconds: float, n_frames: int, desc: str, audio: list[dict]):
        W, H = DEV_PROFILES[dev_key]["W"], DEV_PROFILES[dev_key]["H"]
        cdir = out_dir / name
        _make_contact_sheet(cdir, cdir / "contact_sheet.jpg", n_frames, fps, cols=4, rows=3)
        manifest["clips"].append({
            "name": name,
            "device": dev_key,
            "resolution": [W, H],
            "dir": name,
            "contactSheet": f"{name}/contact_sheet.jpg",
            "frames": n_frames,
            "seconds": seconds,
            "description": desc,
            "audio": audio,
        })

    # =========================================================================
    # 1 & 2. `app_launch_to_title_{desktop,iphone}` (1.6 s = 48 frames)
    # =========================================================================
    for dev_key in ("desktop_mac_linux", "iphone_16_pro"):
        prof = DEV_PROFILES[dev_key]
        cname = f"app_launch_to_title_{prof['tag']}"
        if not want(cname):
            if cname in existing_clips:
                manifest["clips"].append(existing_clips[cname])
            continue
        W, H, sc_eff = prof["W"], prof["H"], prof["sc_eff"]
        cdir = out_dir / cname
        cdir.mkdir(parents=True, exist_ok=True)
        n_f = int(round(1.6 * fps))
        els = dev_els(dev_key, "title")
        bg_asset = "title_backdrop.png" if dev_key == "desktop_mac_linux" else "title_backdrop_portrait.png"
        ls_asset = "launch_screen_landscape.png" if dev_key == "desktop_mac_linux" else "launch_screen_portrait.png"
        bg_im = center_crop_resize(Image.open(EXPORT / bg_asset).convert("RGB"), W, H).convert("RGBA")
        ls_im = center_crop_resize(Image.open(EXPORT / ls_asset).convert("RGB"), W, H).convert("RGBA")
        logo_el = els["title_logo"]
        logo_sz = logo_raw.resize((logo_el["w"], logo_el["h"]), Image.Resampling.LANCZOS)
        hero_el, prev_el, next_el = els["card_hero"], els["card_prev"], els["card_next"]
        c_hero = make_card("abyss_carnival", hero_el["w"], hero_el["h"])
        c_prev = shade_card(make_card("neon_monster_jam", prev_el["w"], prev_el["h"]), 0.78)
        c_next = shade_card(make_card("molten_sugar_kingdom", next_el["w"], next_el["h"]), 0.78)
        ic_prev = Image.open(EXPORT / "btn_icon_prev_normal.png").convert("RGBA").resize((els["btn_prev_table"]["w"], els["btn_prev_table"]["h"]), Image.Resampling.LANCZOS)
        ic_next = Image.open(EXPORT / "btn_icon_next_normal.png").convert("RGBA").resize((els["btn_next_table"]["w"], els["btn_next_table"]["h"]), Image.Resampling.LANCZOS)
        mb_el = els["table_meta_bar"]
        mb_im = marquee_bar.resize((mb_el["w"], mb_el["h"]), Image.Resampling.LANCZOS).copy()
        mb_txt = tbl_meta_dt["abyss_carnival"] if dev_key == "desktop_mac_linux" else tbl_meta_ph["abyss_carnival"]
        mb_g = render_glyph_string(loaded_fonts, "body_ice", mb_txt, max(10, int(mb_el["h"] * 0.42)), max_w=int(mb_el["w"] * 0.88), tint_rgb=(235, 250, 255))
        mb_im.alpha_composite(mb_g, ((mb_el["w"] - mb_g.width) // 2, (mb_el["h"] - mb_g.height) // 2))
        best_g = None
        if "table_best_score" in els:
            best_g = render_glyph_string(loaded_fonts, "arcade_cyan", tbl_best_ph["abyss_carnival"], max(11, int(els["table_best_score"]["h"] * 0.65)), max_w=els["table_best_score"]["w"], tint_rgb=(255, 232, 130))
        btn_ids = ["btn_play", "btn_scores", "btn_howto", "btn_settings", "btn_about"]
        btns = [(bid, render_button_from_el(els[bid]), els[bid]) for bid in btn_ids if bid in els]
        pips = [els[f"table_pip_{i}"] for i in range(3) if f"table_pip_{i}" in els]
        th_ab = themes["abyss_carnival"]

        for fi in range(n_f):
            t = fi / float(fps)
            if t < 0.12:
                frame = ls_im.copy()
            else:
                tb = t - 0.12
                frame = bg_im.copy()
                if tb < 0.28:
                    u_f = 1.0 - ease_out_cubic(seg(tb, 0.0, 0.28))
                    _alpha_paste_xform(frame, ls_im, W / 2.0, H / 2.0, alpha=u_f * 0.52)
                # Breathing hero card halo + logo halo
                br = 0.5 + 0.5 * math.sin(tb * 2.0 * math.pi / 3.0)
                _additive_paste(frame, fx["fx_bloom_orb"], hero_el["cx"], hero_el["cy"],
                                scale=(max(hero_el["w"], hero_el["h"]) * 1.55) / 256.0,
                                alpha=lerp(0.18, 0.34, br), tint_rgb=tuple(th_ab["ambientWashRgb"]))
                # Carousel stage spring-in (0.08..0.45)
                if tb >= 0.08:
                    uc = ease_out_back(seg(tb, 0.08, 0.45), overshoot=1.20)
                    uca = ease_out_cubic(seg(tb, 0.08, 0.34))
                    dy_c = lerp(26.0 * sc_eff, 0.0, uc)
                    sc_c = lerp(0.92, 1.00, uc)
                    _alpha_paste_xform(frame, c_prev, prev_el["cx"], prev_el["cy"] + dy_c, scale=sc_c, alpha=uca)
                    _alpha_paste_xform(frame, c_next, next_el["cx"], next_el["cy"] + dy_c, scale=sc_c, alpha=uca)
                    _alpha_paste_xform(frame, c_hero, hero_el["cx"], hero_el["cy"] + dy_c, scale=sc_c, alpha=uca)
                    draw_card_bulbs(frame, hero_el["cx"], hero_el["cy"] + dy_c, hero_el["w"] * sc_c, hero_el["h"] * sc_c,
                                    tb, tuple(th_ab["bulbChaseRgbA"]), tuple(th_ab["bulbChaseRgbB"]))
                    _alpha_paste_xform(frame, ic_prev, els["btn_prev_table"]["cx"], els["btn_prev_table"]["cy"] + dy_c, alpha=uca)
                    _alpha_paste_xform(frame, ic_next, els["btn_next_table"]["cx"], els["btn_next_table"]["cy"] + dy_c, alpha=uca)
                    _alpha_paste_xform(frame, mb_im, mb_el["cx"], mb_el["cy"] + dy_c * 0.5, alpha=uca)
                    if best_g is not None:
                        _alpha_paste_xform(frame, best_g, els["table_best_score"]["cx"], els["table_best_score"]["cy"] + dy_c * 0.5, alpha=uca)
                    for pi, pel in enumerate(pips):
                        _alpha_paste_xform(frame, jewels[4 if pi == 0 else 0].resize((pel["w"], pel["h"]), Image.Resampling.LANCZOS),
                                           pel["cx"], pel["cy"] + dy_c * 0.5, alpha=uca)
                # Logo glide from launch crest center (0.00..0.40) + sheen (0.30..1.05)
                ul = ease_out_cubic(seg(tb, 0.00, 0.40))
                ly = lerp(H * 0.44, logo_el["cy"], ul)
                _alpha_paste_xform(frame, logo_sz, logo_el["cx"], ly, scale=lerp(1.08, 1.00, ul))
                if 0.30 <= tb <= 1.05:
                    us = ease_in_out_sine(seg(tb, 0.30, 1.05))
                    sx = logo_el["r"][0] + lerp(-0.35, 1.35, us) * logo_el["w"]
                    _additive_paste(frame, sheen_raw, sx, ly, scale=(logo_el["h"] * 1.15) / sheen_raw.height,
                                    alpha=math.sin(us * math.pi) * 0.85)
                # Buttons stagger (0.14 + bi*0.045)
                for bi, (bid, bim, bel) in enumerate(btns):
                    bs = 0.14 + bi * 0.045
                    if tb >= bs:
                        ub = ease_out_back(seg(tb, bs, bs + 0.28), overshoot=1.10)
                        uba = ease_out_cubic(seg(tb, bs, bs + 0.18))
                        _alpha_paste_xform(frame, bim, bel["cx"], bel["cy"] + lerp(18.0 * sc_eff, 0.0, ub),
                                           scale=lerp(0.95, 1.00, ub), alpha=uba)
                        if dev_key == "desktop_mac_linux" and bid == "btn_play" and tb >= bs + 0.24:
                            draw_focus_brackets(frame, bel["r"][0], bel["r"][1], bel["w"], bel["h"], sc_eff, alpha=uba)
            save_jpg(frame, cdir / f"{fi + 1:04d}.jpg")
        finish_clip(cname, dev_key, 1.6, n_f,
                    f"Seamless launch screen -> 0.45s bloom onto live v5.20 Main Page carousel ({prof['tag']}, Abyss Carnival centered with Molten & Voltage peeking).",
                    [{"file": "sfx_title_intro.wav", "t": 0.12, "gain": 0.92},
                     {"file": "music_menu_theme.wav", "t": 0.35, "gain": 0.55, "fadeIn": 0.90},
                     {"file": "vo_multiball_academy", "t": 0.42, "gain": 0.90}])

    # =========================================================================
    # 3. `title_ambient_desktop` (3.0 s = 90 frames) — Main Page at rest (B3 behind-anchor halos!)
    # =========================================================================
    if want("title_ambient_desktop"):
        dev_key = "desktop_mac_linux"
        W, H, sc_eff = 1280, 960, 1.0
        cdir = out_dir / "title_ambient_desktop"
        cdir.mkdir(parents=True, exist_ok=True)
        n_f = int(round(3.0 * fps))
        els = dev_els(dev_key, "title")
        ux0, uy0, uw, uh = dev_usable(dev_key)
        umin = min(uw, uh)
        amb = motion_spec["title_ambient"]["tracks"]
        th_ab = themes["abyss_carnival"]
        hero_el, prev_el, next_el, logo_el = els["card_hero"], els["card_prev"], els["card_next"], els["title_logo"]
        bg_im = center_crop_resize(Image.open(EXPORT / "title_backdrop.png").convert("RGB"), W, H).convert("RGBA")
        logo_sz = logo_raw.resize((logo_el["w"], logo_el["h"]), Image.Resampling.LANCZOS)
        c_hero = make_card("abyss_carnival", hero_el["w"], hero_el["h"])
        c_prev = shade_card(make_card("neon_monster_jam", prev_el["w"], prev_el["h"]), 0.78)
        c_next = shade_card(make_card("molten_sugar_kingdom", next_el["w"], next_el["h"]), 0.78)
        ic_prev = Image.open(EXPORT / "btn_icon_prev_normal.png").convert("RGBA").resize((els["btn_prev_table"]["w"], els["btn_prev_table"]["h"]), Image.Resampling.LANCZOS)
        ic_next = Image.open(EXPORT / "btn_icon_next_normal.png").convert("RGBA").resize((els["btn_next_table"]["w"], els["btn_next_table"]["h"]), Image.Resampling.LANCZOS)
        mb_el = els["table_meta_bar"]
        mb_im = _render_nine_slice_mm(marquee_bar, mb_el["w"], mb_el["h"], [110, 52, 110, 52])
        mb_g = render_glyph_string(loaded_fonts, "body_ice", tbl_meta_dt["abyss_carnival"], max(10, int(mb_el["h"] * 0.42)), max_w=int(mb_el["w"] * 0.88), tint_rgb=(235, 250, 255))
        mb_im.alpha_composite(mb_g, ((mb_el["w"] - mb_g.width) // 2, (mb_el["h"] - mb_g.height) // 2))
        btn_items = [(bid, render_button_from_el(els[bid]), els[bid]) for bid in ("btn_play", "btn_scores", "btn_howto", "btn_settings", "btn_about") if bid in els]
        pips = [els[f"table_pip_{i}"] for i in range(3) if f"table_pip_{i}" in els]
        ft_el = els.get("footer_text")
        ft_g = None
        if ft_el:
            ft_s = ft_el["textSlots"][0]
            ft_g = render_glyph_string(loaded_fonts, ft_s["font"], ft_s["sampleText"], max(9, int(round(ft_s["fontSizePt"]))), max_w=ft_el["w"], tint_rgb=tuple(ft_s["colorRgb"]))

        for fi in range(n_f):
            t = fi / float(fps)
            frame = bg_im.copy()
            # 1. Exact neon_tube_breath anchors rendered BEHIND card_hero & title_logo (`zLayer: behind_anchor_element`)
            for anc in amb["neon_tube_breath"]["anchors"]:
                ael = els[anc["anchorElement"]]
                ax = ael["r"][0] + anc["normCenterInElement"][0] * ael["w"]
                ay = ael["r"][1] + anc["normCenterInElement"][1] * ael["h"]
                ph = ((t + anc["phaseOffsetSec"]) / amb["neon_tube_breath"]["cycleSec"]) % 1.0
                wv = 0.5 - 0.5 * math.cos(2.0 * math.pi * ph)
                al = lerp(anc["alphaRange"][0], anc["alphaRange"][1], wv)
                col = tuple(anc.get("colorRgb") or th_ab["ambientWashRgb"])
                sz_w = ael["w"] * anc["widthNormOfElement"]
                sz_h = ael["h"] * anc["heightNormOfElement"]
                _additive_paste(frame, fx["fx_bloom_orb"], ax, ay, scale_x=sz_w / 256.0, scale_y=sz_h / 256.0, alpha=al, tint_rgb=col)
            # 2. Foreground cards, crest logo, marquee, pips, buttons, footer ON TOP of halos (zero bleaching!)
            _alpha_paste_xform(frame, c_prev, prev_el["cx"], prev_el["cy"])
            _alpha_paste_xform(frame, c_next, next_el["cx"], next_el["cy"])
            _alpha_paste_xform(frame, c_hero, hero_el["cx"], hero_el["cy"])
            _alpha_paste_xform(frame, logo_sz, logo_el["cx"], logo_el["cy"])
            _alpha_paste_xform(frame, ic_prev, els["btn_prev_table"]["cx"], els["btn_prev_table"]["cy"])
            _alpha_paste_xform(frame, ic_next, els["btn_next_table"]["cx"], els["btn_next_table"]["cy"])
            _alpha_paste_xform(frame, mb_im, mb_el["cx"], mb_el["cy"])
            for pi, pel in enumerate(pips):
                _alpha_paste_xform(frame, jewels[4 if pi == 0 else 0].resize((pel["w"], pel["h"]), Image.Resampling.LANCZOS), pel["cx"], pel["cy"])
            for bid, bim, bel in btn_items:
                _alpha_paste_xform(frame, bim, bel["cx"], bel["cy"])
            if ft_g is not None and ft_el is not None:
                _alpha_paste_xform(frame, ft_g, ft_el["cx"], ft_el["cy"])
            # 3. Marquee perimeter bulbs around hero card
            draw_card_bulbs(frame, hero_el["cx"], hero_el["cy"], hero_el["w"], hero_el["h"],
                            t, tuple(th_ab["bulbChaseRgbA"]), tuple(th_ab["bulbChaseRgbB"]))
            # 4. All 8 deterministic ambient_sparkle_motes in usableRect
            ms = amb["ambient_sparkle_motes"]
            for m in ms["motes"]:
                ph = (t / ms["cycleSec"] + m["phaseOffsetNorm"]) % 1.0
                mx = ux0 + (m["startNorm"][0] + ms["swayAmpXNorm"] * math.sin(2.0 * math.pi * ph)) * uw
                my = uy0 + (m["startNorm"][1] + ms["driftYNormPerCycle"] * ph) * uh
                al = m["peakAlpha"] * math.sin(math.pi * ph)
                ref_k = m["tintRef"].split(".")[-1]
                _additive_paste(frame, fx["fx_spark_burst"], mx, my,
                                scale=(m["sizeNormOfUsableMinDim"] * umin) / 256.0,
                                alpha=al, tint_rgb=tuple(th_ab[ref_k]))
            # 5. Exact crest_glint_twinkle on title_logo at t=1.80 s
            cg = amb["crest_glint_twinkle"]
            for gi, tg0 in enumerate(cg["triggerTimesSec"]):
                if tg0 <= t <= tg0 + cg["durSec"]:
                    ug = seg(t, tg0, tg0 + cg["durSec"])
                    gx = logo_el["r"][0] + cg["anchorsNormInElement"][gi][0] * logo_el["w"]
                    gy = logo_el["r"][1] + cg["anchorsNormInElement"][gi][1] * logo_el["h"]
                    sc_g = (cg["baseSizeNormOfElementHeight"] * logo_el["h"] / 256.0) * (0.15 + 0.53 * math.sin(ug * math.pi))
                    _additive_paste(frame, fx["fx_glint_flare"], gx, gy, scale=sc_g,
                                    alpha=math.sin(ug * math.pi) * 0.92,
                                    angle_deg=lerp(cg["angleDeg"][0], cg["angleDeg"][1], ug),
                                    tint_rgb=tuple(cg["tintRgb"]))
            save_jpg(frame, cdir / f"{fi + 1:04d}.jpg")
        finish_clip("title_ambient_desktop", dev_key, 3.0, n_f,
                    "Live v5.21 Main Page at rest: dual neon_tube_breath halos strictly behind card_hero & title_logo (zero backglass bleaching), clockwise marquee perimeter bulbs, 8 ambient_sparkle_motes, and crest_glint_twinkle at t=1.80s.",
                    [{"file": "music_menu_theme.wav", "t": 0.00, "gain": 0.50}])
    elif "title_ambient_desktop" in existing_clips:
        manifest["clips"].append(existing_clips["title_ambient_desktop"])

    # =========================================================================
    # 4 & 5. `table_select_swipe_{desktop,iphone}` (2.2 s = 66 frames)
    # Abyss Carnival -> Molten Sugar Kingdom -> Voltage Fang Festival + pinballFlourish!
    # =========================================================================
    for dev_key in ("desktop_mac_linux", "iphone_16_pro"):
        prof = DEV_PROFILES[dev_key]
        cname = f"table_select_swipe_{prof['tag']}"
        if not want(cname):
            if cname in existing_clips:
                manifest["clips"].append(existing_clips[cname])
            continue
        W, H, sc_eff = prof["W"], prof["H"], prof["sc_eff"]
        cdir = out_dir / cname
        cdir.mkdir(parents=True, exist_ok=True)
        n_f = int(round(2.2 * fps))
        els = dev_els(dev_key, "title")
        bg_asset = "title_backdrop.png" if dev_key == "desktop_mac_linux" else "title_backdrop_portrait.png"
        bg_im = center_crop_resize(Image.open(EXPORT / bg_asset).convert("RGB"), W, H).convert("RGBA")
        logo_el, hero_el, mb_el = els["title_logo"], els["card_hero"], els["table_meta_bar"]
        logo_sz = logo_raw.resize((logo_el["w"], logo_el["h"]), Image.Resampling.LANCZOS)
        cards_h = {tid: make_card(tid, hero_el["w"], hero_el["h"]) for tid in active_tables}
        ic_prev = Image.open(EXPORT / "btn_icon_prev_normal.png").convert("RGBA").resize((els["btn_prev_table"]["w"], els["btn_prev_table"]["h"]), Image.Resampling.LANCZOS)
        ic_next = Image.open(EXPORT / "btn_icon_next_normal.png").convert("RGBA").resize((els["btn_next_table"]["w"], els["btn_next_table"]["h"]), Image.Resampling.LANCZOS)
        util_btns = [(render_button_from_el(els[bid]), els[bid]) for bid in ("btn_scores", "btn_howto", "btn_settings", "btn_about") if bid in els]
        play_el = els["btn_play"]
        play_by_tid = {tid: render_button_from_el(play_el, sub_override=tbl_titles[tid]) for tid in active_tables}
        pips = [els[f"table_pip_{i}"] for i in range(3) if f"table_pip_{i}" in els]
        card_step_x = hero_el["w"] * (0.86 if dev_key == "desktop_mac_linux" else 0.90)
        pf_spec = motion_spec["table_select_switch"]["pinballFlourish"]
        pg_spec = motion_spec["table_select_switch"]["pipGlint"]

        for fi in range(n_f):
            t = fi / float(fps)
            # Step 1: 0.25..0.80 Abyss(0) -> Molten(1); Step 2: 1.25..1.80 Molten(1) -> Voltage(2)
            sw_t, incoming_idx = -1.0, 0
            if t < 0.25:
                pos = 0.0
            elif t < 0.52:
                pos = 0.36 * ease_in_out_sine(seg(t, 0.25, 0.52))
            elif t < 0.80:
                pos = lerp(0.36, 1.00, ease_out_cubic(seg(t, 0.52, 0.80)))
                sw_t, incoming_idx = seg(t, 0.52, 0.86), 1
            elif t < 1.25:
                pos = 1.0
                if t < 0.86:
                    sw_t, incoming_idx = seg(t, 0.52, 0.86), 1
            elif t < 1.52:
                pos = 1.0 + 0.36 * ease_in_out_sine(seg(t, 1.25, 1.52))
            elif t < 1.80:
                pos = lerp(1.36, 2.00, ease_out_cubic(seg(t, 1.52, 1.80)))
                sw_t, incoming_idx = seg(t, 1.52, 1.86), 2
            else:
                pos = 2.0
                if t < 1.86:
                    sw_t, incoming_idx = seg(t, 1.52, 1.86), 2

            frame = bg_im.copy()
            i0 = int(math.floor(pos)) % 3
            i1 = (i0 + 1) % 3
            frac = pos - math.floor(pos)
            wash_rgb = lerp_rgb(tuple(themes[active_tables[i0]]["ambientWashRgb"]),
                                tuple(themes[active_tables[i1]]["ambientWashRgb"]), ease_in_out_sine(frac))
            _additive_paste(frame, fx["fx_bloom_orb"], hero_el["cx"], hero_el["cy"],
                            scale=(max(hero_el["w"], hero_el["h"]) * 1.85) / 256.0, alpha=0.44, tint_rgb=wash_rgb)

            draw_list = []
            for idx, tid in enumerate(active_tables):
                rel = ((idx - pos + 1.5) % 3.0) - 1.5
                dist = abs(rel)
                sc_c = lerp(1.00, 0.80, clamp01(dist))
                dim_c = lerp(1.00, 0.78, clamp01(dist))
                cx_c = hero_el["cx"] + rel * card_step_x
                draw_list.append((dist, tid, cx_c, hero_el["cy"], sc_c, dim_c))
            draw_list.sort(key=lambda x: -x[0])
            for dist, tid, cx_c, cy_c, sc_c, dim_c in draw_list:
                _alpha_paste_xform(frame, shade_card(cards_h[tid], dim_c), cx_c, cy_c, scale=sc_c)
                if dist < 0.25:
                    tc = themes[tid]
                    draw_card_bulbs(frame, cx_c, cy_c, hero_el["w"] * sc_c, hero_el["h"] * sc_c,
                                    t, tuple(tc["bulbChaseRgbA"]), tuple(tc["bulbChaseRgbB"]))

            _alpha_paste_xform(frame, logo_sz, logo_el["cx"], logo_el["cy"])
            _alpha_paste_xform(frame, ic_prev, els["btn_prev_table"]["cx"], els["btn_prev_table"]["cy"])
            _alpha_paste_xform(frame, ic_next, els["btn_next_table"]["cx"], els["btn_next_table"]["cy"])
            active_idx = int(round(pos)) % 3
            active_tid = active_tables[active_idx]
            mbar = marquee_bar.resize((mb_el["w"], mb_el["h"]), Image.Resampling.LANCZOS).copy()
            mt = tbl_meta_dt[active_tid] if dev_key == "desktop_mac_linux" else tbl_meta_ph[active_tid]
            mg = render_glyph_string(loaded_fonts, "body_ice", mt, max(10, int(mb_el["h"] * 0.42)), max_w=int(mb_el["w"] * 0.88), tint_rgb=(235, 250, 255))
            mbar.alpha_composite(mg, ((mb_el["w"] - mg.width) // 2, (mb_el["h"] - mg.height) // 2))
            _alpha_paste_xform(frame, mbar, mb_el["cx"], mb_el["cy"])
            if "table_best_score" in els:
                bs_el = els["table_best_score"]
                bg_s = render_glyph_string(loaded_fonts, "arcade_cyan", tbl_best_ph[active_tid], max(11, int(bs_el["h"] * 0.65)), max_w=bs_el["w"], tint_rgb=(255, 232, 130))
                _alpha_paste_xform(frame, bg_s, bs_el["cx"], bs_el["cy"])

            # Exact `pinballFlourish` over `table_meta_bar`!
            if 0.0 <= sw_t <= 1.0:
                uf = ease_out_cubic(sw_t)
                fx_x = mb_el["r"][0] + lerp(pf_spec["startNormInElement"][0], pf_spec["endNormInElement"][0], uf) * mb_el["w"]
                fx_y = mb_el["cy"] + (pf_spec["arcPeakOffsetYNormOfElementHeight"] * mb_el["h"]) * math.sin(math.pi * uf)
                pb_px = max(pf_spec["pinballSizeClampPt"][0] * sc_eff, min(pf_spec["pinballSizeClampPt"][1] * sc_eff, mb_el["h"] * pf_spec["pinballSizeNormOfElementHeight"]))
                fa = math.sin(math.pi * uf)
                ct = pf_spec["cometTrail"]
                _additive_paste(frame, fx["fx_comet_trail"], fx_x - ct["tailLagNormOfPinball"] * pb_px, fx_y + pb_px * 0.12,
                                scale=(pb_px * ct["sizeNormOfPinball"]) / 256.0, alpha=0.90 * fa,
                                tint_rgb=tuple(themes[active_tables[incoming_idx]]["secondaryRgb"]))
                _alpha_paste_xform(frame, pb_frames[int(t * 16) % 4], fx_x, fx_y,
                                   scale=pb_px / 192.0, alpha=min(1.0, 1.6 * fa), angle_deg=t * pf_spec["continuousSpinDegPerSec"])

            for pi, pel in enumerate(pips):
                _alpha_paste_xform(frame, jewels[4 if pi == active_idx else 0].resize((pel["w"], pel["h"]), Image.Resampling.LANCZOS), pel["cx"], pel["cy"])
                if pi == incoming_idx and 0.35 <= sw_t <= 1.0:
                    up = seg(sw_t, 0.35, 1.0)
                    _additive_paste(frame, fx["fx_glint_flare"], pel["cx"], pel["cy"],
                                    scale=(pel["w"] * pg_spec["baseSizeNormOfElementWidth"] / 256.0) * (0.25 + 0.65 * math.sin(up * math.pi)),
                                    alpha=0.95 * math.sin(up * math.pi), tint_rgb=tuple(themes[active_tables[incoming_idx]]["accentRgb"]))

            _alpha_paste_xform(frame, play_by_tid[active_tid], play_el["cx"], play_el["cy"])
            for bim, bel in util_btns:
                _alpha_paste_xform(frame, bim, bel["cx"], bel["cy"])
            save_jpg(frame, cdir / f"{fi + 1:04d}.jpg")
        finish_clip(cname, dev_key, 2.2, n_f,
                    f"Live v5.24 Main Carousel swipe ({prof['tag']}): Abyss Carnival -> Molten Sugar Kingdom -> Voltage Fang Festival with 0.78-bright solid flanking cards, theme halo wash, pinballFlourish arc over table_meta_bar, and pipGlint.",
                    [{"file": "music_menu_theme.wav", "t": 0.00, "gain": 0.52},
                     {"file": "sfx_table_switch.wav", "t": 0.52, "gain": 0.90},
                     {"file": "vo_table_molten_sugar_kingdom", "t": 0.55, "gain": 0.90},
                     {"file": "sfx_table_switch.wav", "t": 1.52, "gain": 0.90},
                     {"file": "vo_table_voltage_fang_festival", "t": 1.55, "gain": 0.90}])

    # =========================================================================
    # 6 & 7. `table_launch_{desktop,iphone}` (1.5 s = 45 frames)
    # =========================================================================
    for dev_key, launch_tid in [("desktop_mac_linux", "neon_monster_jam"), ("iphone_16_pro", "abyss_carnival")]:
        prof = DEV_PROFILES[dev_key]
        cname = f"table_launch_{prof['tag']}"
        if not want(cname):
            if cname in existing_clips:
                manifest["clips"].append(existing_clips[cname])
            continue
        W, H, sc_eff = prof["W"], prof["H"], prof["sc_eff"]
        cdir = out_dir / cname
        cdir.mkdir(parents=True, exist_ok=True)
        n_f = int(round(1.5 * fps))
        els = dev_els(dev_key, "title")
        bg_asset = "title_backdrop.png" if dev_key == "desktop_mac_linux" else "title_backdrop_portrait.png"
        bg_im = center_crop_resize(Image.open(EXPORT / bg_asset).convert("RGB"), W, H).convert("RGBA")
        hero_el, prev_el, next_el, play_el = els["card_hero"], els["card_prev"], els["card_next"], els["btn_play"]
        other = [tid for tid in active_tables if tid != launch_tid]
        c_hero = make_card(launch_tid, hero_el["w"], hero_el["h"])
        c_prev = shade_card(make_card(other[0], prev_el["w"], prev_el["h"]), 0.78)
        c_next = shade_card(make_card(other[1], next_el["w"], next_el["h"]), 0.78)
        logo_sz = logo_raw.resize((els["title_logo"]["w"], els["title_logo"]["h"]), Image.Resampling.LANCZOS)
        play_nrm = render_button_from_el(play_el, sub_override=tbl_titles[launch_tid])
        play_prs = render_button_from_el(play_el, asset_override="export/btn_play_pressed.png", sub_override=tbl_titles[launch_tid])
        util_btns = [(render_button_from_el(els[bid]), els[bid]) for bid in ("btn_scores", "btn_howto", "btn_settings", "btn_about") if bid in els]
        pf_reveal = load_gameplay_bg(dev_key, launch_tid)
        wl_s = wing_l_trim.resize((int(W * 0.56), H), Image.Resampling.LANCZOS)
        wr_s = wing_r_trim.resize((int(W * 0.56), H), Image.Resampling.LANCZOS)
        th_l = themes[launch_tid]
        cmin = min(W, H)

        for fi in range(n_f):
            t = fi / float(fps)
            if t < 0.78:
                frame = bg_im.copy()
                u_p = ease_out_back(seg(t, 0.08, 0.48), overshoot=1.30)
                u_ch = 1.0 - ease_out_cubic(seg(t, 0.08, 0.42))
                b_sz = max(hero_el["w"], hero_el["h"]) * lerp(1.80, 2.35, clamp01(u_p))
                _additive_paste(frame, fx["fx_bloom_orb"], hero_el["cx"], hero_el["cy"],
                                scale=b_sz / 256.0, alpha=lerp(0.35, 0.80, clamp01(u_p)), tint_rgb=tuple(th_l["ambientWashRgb"]))
                _additive_paste(frame, fx["fx_bloom_orb"], hero_el["cx"], hero_el["cy"],
                                scale=(max(hero_el["w"], hero_el["h"]) * 1.15) / 256.0,
                                alpha=lerp(0.16, 0.34, clamp01(u_p)), tint_rgb=tuple(th_l["secondaryRgb"]))
                _alpha_paste_xform(frame, c_prev, prev_el["cx"] - 42 * sc_eff * (1 - u_ch), prev_el["cy"], alpha=u_ch)
                _alpha_paste_xform(frame, c_next, next_el["cx"] + 42 * sc_eff * (1 - u_ch), next_el["cy"], alpha=u_ch)
                hsc = lerp(1.00, 1.15, u_p)
                _alpha_paste_xform(frame, c_hero, hero_el["cx"], hero_el["cy"], scale=hsc)
                draw_card_bulbs(frame, hero_el["cx"], hero_el["cy"], hero_el["w"] * hsc, hero_el["h"] * hsc,
                                t * 1.3, tuple(th_l["bulbChaseRgbA"]), tuple(th_l["bulbChaseRgbB"]))
                _alpha_paste_xform(frame, logo_sz, els["title_logo"]["cx"], els["title_logo"]["cy"], alpha=u_ch)
                _alpha_paste_xform(frame, play_prs if t >= 0.02 else play_nrm, play_el["cx"], play_el["cy"],
                                   scale=0.96 if 0.02 <= t <= 0.14 else 1.0, alpha=u_ch)
                for bim, bel in util_btns:
                    _alpha_paste_xform(frame, bim, bel["cx"], bel["cy"], alpha=u_ch)
                if 0.00 <= t <= 0.30:
                    ur = ease_out_expo(seg(t, 0.00, 0.30))
                    _additive_paste(frame, fx["fx_neon_ring"], play_el["cx"], play_el["cy"],
                                    scale=(play_el["h"] * 2.20 / 256.0) * lerp(0.45, 1.85, ur),
                                    alpha=(1.0 - ur) * 0.95, tint_rgb=tuple(th_l["primaryRgb"]))
            else:
                frame = Image.new("RGBA", (W, H), (5, 7, 20, 255))
                u_rev = ease_out_cubic(seg(t, 1.16, 1.50))
                _alpha_paste_xform(frame, pf_reveal, W / 2.0, H / 2.0, scale=lerp(1.03, 1.00, u_rev))

            # Curtains close 0.14..0.50 -> hold 0.50..1.16 -> open 1.16..1.50
            if t >= 0.14:
                if t < 0.50:
                    uc = ease_in_out_cubic(seg(t, 0.14, 0.50))
                    lx_c = lerp(-W * 0.28, W * 0.255, uc)
                    rx_c = lerp(W * 1.28, W * 0.745, uc)
                elif t < 1.16:
                    lx_c, rx_c = W * 0.255, W * 0.745
                else:
                    uo = ease_out_cubic(seg(t, 1.16, 1.50))
                    lx_c = lerp(W * 0.255, -W * 0.30, uo)
                    rx_c = lerp(W * 0.745, W * 1.30, uo)
                _alpha_paste_xform(frame, wl_s, lx_c, H / 2.0)
                _alpha_paste_xform(frame, wr_s, rx_c, H / 2.0)
            if 0.44 <= t <= 0.86:
                fb = ease_out_cubic(seg(t, 0.44, 0.54)) if t <= 0.54 else (1.0 - ease_out_cubic(seg(t, 0.54, 0.86)))
                _additive_paste(frame, fx["fx_bloom_orb"], W / 2.0, H / 2.0, scale=(cmin * 0.95) / 256.0, alpha=fb * 0.48, tint_rgb=tuple(th_l["primaryRgb"]))
                _additive_paste(frame, fx["fx_glint_flare"], W / 2.0, H / 2.0, scale=(cmin * 0.44 / 256.0) * lerp(0.40, 1.55, fb), alpha=fb * 0.85, tint_rgb=(255, 248, 210))
                _additive_paste(frame, fx["fx_spark_burst"], W / 2.0, H / 2.0, scale=(cmin * 0.36 / 256.0) * lerp(0.40, 1.25, fb), alpha=fb * 0.72, tint_rgb=tuple(th_l["secondaryRgb"]))
            if 0.50 <= t <= 1.16:
                pb_sc = (72.0 * sc_eff) / 192.0
                _alpha_paste_xform(frame, pb_frames[int(t * 14) % 4], W / 2.0, H / 2.0, scale=pb_sc, angle_deg=t * 360.0)
            save_jpg(frame, cdir / f"{fi + 1:04d}.jpg")
        finish_clip(cname, dev_key, 1.5, n_f,
                    f"Live v5.20 Main Carousel PLAY -> card_punch_bloom -> interlocking curtains + seamFx + 72pt spinning pinball -> reveal live {tbl_titles[launch_tid]} playfield ({prof['tag']}).",
                    [{"file": "sfx_play_start.wav", "t": 0.00, "gain": 0.95},
                     {"file": "vo_play_ball", "t": 0.05, "gain": 0.92},
                     {"file": "sfx_transition_wings_close.wav", "t": 0.14, "gain": 0.88},
                     {"file": "sfx_loading_spin.wav", "t": 0.50, "gain": 0.65},
                     {"file": "sfx_transition_wings_open.wav", "t": 1.16, "gain": 0.88}])

    # =========================================================================
    # 8. `pause_open_close_desktop` (1.2 s = 36 frames)
    # =========================================================================
    if want("pause_open_close_desktop"):
        dev_key, W, H = "desktop_mac_linux", 1280, 960
        cdir = out_dir / "pause_open_close_desktop"
        cdir.mkdir(parents=True, exist_ok=True)
        n_f = int(round(1.2 * fps))
        pf_bg = load_gameplay_bg(dev_key, "abyss_carnival")
        # Render pause cabinet cleanly onto transparent layer (excluding dim_veil)
        pause_full = render_base_screen(dev_key, "pause_menu", Image.new("RGB", (W, H), (0, 0, 0)))
        els_p = dev_els(dev_key, "pause_menu")
        cx_p, cy_p, cw_p, ch_p = els_p["console_cabinet"]["cx"], els_p["console_cabinet"]["cy"], els_p["console_cabinet"]["w"], els_p["console_cabinet"]["h"]
        # Extract cabinet region from a transparent render by temporarily rendering without dim_veil:
        cab_layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        x0p, y0p = int(round(els_p["console_cabinet"]["r"][0])), int(round(els_p["console_cabinet"]["r"][1]))
        cab_crop = pause_full.crop((x0p, y0p, x0p + cw_p, y0p + ch_p))
        cab_mask = _render_nine_slice_mm(Image.open(EXPORT / "panel_console_wide.png").convert("RGBA"), cw_p, ch_p, [385, 450, 385, 340]).split()[3]
        cab_crop.putalpha(cab_mask)

        for fi in range(n_f):
            t = fi / float(fps)
            frame = pf_bg.copy()
            if t < 0.20:
                u = seg(t, 0.00, 0.20)
                va = lerp(0.0, 0.69, ease_out_cubic(u))
                sc_c = lerp(0.95, 1.00, ease_out_back(u, 1.25))
                al_c = ease_out_cubic(u)
            elif t < 0.90:
                va, sc_c, al_c = 0.69, 1.00, 1.00
            elif t < 1.06:
                u = seg(t, 0.90, 1.06)
                va = lerp(0.69, 0.0, ease_in_cubic(u))
                sc_c = lerp(1.00, 0.95, ease_in_cubic(u))
                al_c = 1.0 - ease_in_cubic(u)
            else:
                va, sc_c, al_c = 0.0, 0.95, 0.0
            if va > 0.005:
                frame.alpha_composite(Image.new("RGBA", (W, H), (5, 8, 24, int(round(va * 255)))), (0, 0))
            if al_c > 0.005:
                _alpha_paste_xform(frame, cab_crop, cx_p, cy_p, scale=sc_c, alpha=al_c)
            save_jpg(frame, cdir / f"{fi + 1:04d}.jpg")
        finish_clip("pause_open_close_desktop", dev_key, 1.2, n_f,
                    "Live Abyss Carnival gameplay -> pause_enter (0.20s easeOutBack + 0.69 veil) -> hold -> pause_exit (0.16s easeInCubic).",
                    [{"file": "sfx_pause_open.wav", "t": 0.00, "gain": 0.90},
                     {"file": "sfx_pause_resume.wav", "t": 0.90, "gain": 0.90}])
    elif "pause_open_close_desktop" in existing_clips:
        manifest["clips"].append(existing_clips["pause_open_close_desktop"])

    # =========================================================================
    # 9. `dialog_open_close_desktop` (1.2 s = 36 frames) — with B1 `edgeFlare`!
    # =========================================================================
    if want("dialog_open_close_desktop"):
        dev_key, W, H = "desktop_mac_linux", 1280, 960
        cdir = out_dir / "dialog_open_close_desktop"
        cdir.mkdir(parents=True, exist_ok=True)
        n_f = int(round(1.2 * fps))
        title_bg = render_base_screen(dev_key, "title")
        dlg_full = render_base_screen(dev_key, "dialog_confirm", Image.new("RGB", (W, H), (0, 0, 0)))
        els_d = dev_els(dev_key, "dialog_confirm")
        df_el = els_d["dialog_frame"]
        dx0, dy0 = int(round(df_el["r"][0])), int(round(df_el["r"][1]))
        dlg_crop = dlg_full.crop((dx0, dy0, dx0 + df_el["w"], dy0 + df_el["h"]))
        dlg_mask = _render_nine_slice_mm(Image.open(EXPORT / "dialog_frame.png").convert("RGBA"), df_el["w"], df_el["h"], [290, 440, 290, 320]).split()[3]
        dlg_crop.putalpha(dlg_mask)
        ef = motion_spec["screen_transitions"]["dialog_open"]["edgeFlare"]

        for fi in range(n_f):
            t = fi / float(fps)
            frame = title_bg.copy()
            if t < 0.20:
                u = seg(t, 0.00, 0.20)
                va = lerp(0.0, 0.72, ease_out_cubic(u))
                sc_d = lerp(0.92, 1.00, ease_out_back(u, 1.35))
                al_d = ease_out_cubic(u)
            elif t < 0.92:
                va, sc_d, al_d = 0.72, 1.00, 1.00
            elif t < 1.06:
                u = seg(t, 0.92, 1.06)
                va = lerp(0.72, 0.0, ease_in_cubic(u))
                sc_d = lerp(1.00, 0.94, ease_in_cubic(u))
                al_d = 1.0 - ease_in_cubic(u)
            else:
                va, sc_d, al_d = 0.0, 0.94, 0.0
            if va > 0.005:
                frame.alpha_composite(Image.new("RGBA", (W, H), (5, 8, 24, int(round(va * 255)))), (0, 0))
            if al_d > 0.005:
                _alpha_paste_xform(frame, dlg_crop, df_el["cx"], df_el["cy"], scale=sc_d, alpha=al_d)
            if ef["t0"] <= t <= ef["t0"] + ef["durSec"]:
                ue = seg(t, ef["t0"], ef["t0"] + ef["durSec"])
                ex = df_el["r"][0] + ef["normPosInElement"][0] * df_el["w"]
                ey = df_el["r"][1] + ef["normPosInElement"][1] * df_el["h"]
                e_base = min(df_el["w"], df_el["h"]) * ef["sizeNormOfElementMinDim"]
                _additive_paste(frame, fx["fx_glint_flare"], ex, ey,
                                scale=(e_base / 256.0) * (0.25 + 0.90 * math.sin(ue * math.pi)),
                                alpha=0.88 * math.sin(ue * math.pi),
                                angle_deg=lerp(ef["angleDeg"][0], ef["angleDeg"][1], ue),
                                tint_rgb=tuple(ef["tintRgb"]))
            save_jpg(frame, cdir / f"{fi + 1:04d}.jpg")
        finish_clip("dialog_open_close_desktop", dev_key, 1.2, n_f,
                    "Main Page -> dialog_open (0.20s easeOutBack + edgeFlare glint on top crown [0.50, 0.14]) -> hold -> dialog_close (0.14s easeInCubic).",
                    [{"file": "sfx_pause_open.wav", "t": 0.00, "gain": 0.90},
                     {"file": "sfx_back_close.wav", "t": 0.92, "gain": 0.85}])
    elif "dialog_open_close_desktop" in existing_clips:
        manifest["clips"].append(existing_clips["dialog_open_close_desktop"])

    # =========================================================================
    # 10. `settings_controls_iphone` (3.0 s = 90 frames) — B6 Tight Pill Halo +
    #     C2 Live SOUND/VOL Labels, Exact "TAP AGAIN TO RESET", & Disabled TEST HAPTICS Shake!
    # =========================================================================
    if want("settings_controls_iphone"):
        dev_key = "iphone_16_pro"
        prof = DEV_PROFILES[dev_key]
        W, H, sc_eff, ds = prof["W"], prof["H"], prof["sc_eff"], prof["ds"]
        sc_dev = float(ui_doc["layouts"][dev_key]["scaleFactor"])
        cdir = out_dir / "settings_controls_iphone"
        cdir.mkdir(parents=True, exist_ok=True)
        n_f = int(round(3.0 * fps))
        base_set = render_base_screen(dev_key, "settings")
        els = dev_els(dev_key, "settings")
        cab_el = els["console_cabinet"]
        tog_el = els["toggle_sound"]
        lbl_snd_el = els["lbl_toggle_sound"]
        lbl_vol_el = els["lbl_volume"]
        vu_el = els["volume_vu_bar"]
        rst_el = els["btn_reset_scores"]
        th_el = els["btn_test_haptics"]

        # True clean cabinet glass backdrop (exact 9-sliced panel over dimmed backdrop — ZERO flat patch boxes!)
        cab_bg_clean = center_crop_resize(Image.open(EXPORT / "title_backdrop_portrait.png").convert("RGB"), W, H).convert("RGBA")
        cab_bg_clean.alpha_composite(Image.new("RGBA", (W, H), (6, 9, 26, int(round(0.28 * 255)))), (0, 0))
        cab_panel_clean = _render_nine_slice_mm(Image.open(EXPORT / "panel_console_tall.png").convert("RGBA"), cab_el["w"], cab_el["h"], [226, 440, 226, 240])
        cab_bg_clean.alpha_composite(cab_panel_clean, (int(round(cab_el["r"][0])), int(round(cab_el["r"][1]))))

        def _restore_clean(dst: Image.Image, el: dict, pad_x: int = 4, pad_y: int = 4):
            rx0 = max(0, int(round(el["r"][0])) - pad_x)
            ry0 = max(0, int(round(el["r"][1])) - pad_y)
            rx1 = min(W, int(round(el["r"][0] + el["w"])) + pad_x)
            ry1 = min(H, int(round(el["r"][1] + el["h"])) + pad_y)
            dst.paste(cab_bg_clean.crop((rx0, ry0, rx1, ry1)), (rx0, ry0))

        def _draw_label_el(dst: Image.Image, el: dict, txt: str):
            _restore_clean(dst, el, pad_x=2, pad_y=2)
            s0 = el["textSlots"][0]
            sx, sy, sw_s, sh_s = s0["rectPx"]
            slot_w = max(8, int(round(sw_s * ds)))
            slot_h = max(8, int(round(sh_s * ds)))
            fs_px = max(10, int(round(float(s0.get("fontSizePt", 14.0)) * sc_dev * ds)))
            col = tuple(s0["colorRgb"])
            g = render_glyph_string(loaded_fonts, s0["font"], txt, fs_px, max_w=int(round(slot_w * 0.96)), tint_rgb=col)
            if g.height > slot_h and slot_h > 4:
                g = g.resize((max(4, int(round(g.width * slot_h / float(g.height)))), slot_h), Image.Resampling.LANCZOS)
            gx = int(round(sx * ds)) if s0.get("align") == "left" else int(round(sx * ds + (slot_w - g.width) * 0.5))
            gy = int(round(sy * ds + (slot_h - g.height) * 0.5))
            dst.alpha_composite(g, (gx, gy))

        rst_armed_im = render_button_from_el(rst_el, asset_override="export/btn_danger_confirm.png", text_override="TAP AGAIN TO RESET")
        th_dis_im = render_button_from_el(th_el, asset_override="export/btn_secondary_disabled.png", text_override="TEST HAPTICS", text_color_override=(150, 165, 185))
        tog_spec = motion_spec["control_feedback"]["toggle_switch"]
        vol_spec = motion_spec["control_feedback"]["volume_slider"]
        arm_spec = motion_spec["control_feedback"]["danger_armed_pulse"]
        dis_spec = motion_spec["control_feedback"]["disabled_tap"]
        ix_n, iy_n, iw_n, ih_n = ui_doc["menuAssets"]["volumeMeter"]["innerNorm"]
        arm_clip = (
            int(round(rst_el["r"][0] - arm_spec["clipExpandPt"][0] * sc_eff)),
            int(round(rst_el["r"][1] - arm_spec["clipExpandPt"][1] * sc_eff)),
            int(round(rst_el["r"][0] + rst_el["w"] + arm_spec["clipExpandPt"][0] * sc_eff)),
            int(round(rst_el["r"][1] + rst_el["h"] + arm_spec["clipExpandPt"][1] * sc_eff)),
        )

        for fi in range(n_f):
            t = fi / float(fps)
            frame = base_set.copy()
            # 1) Sliding toggle (`0.00..0.95 s`): starts OFF -> slides ON at 0.14..0.28 + spark -> slides OFF at 0.62..0.76 + spark -> ON at 0.95
            if t < 0.14:
                u_tog = 0.0
            elif t < 0.28:
                u_tog = clamp01(ease_out_back(seg(t, 0.14, 0.28), overshoot=tog_spec["easingOvershoot"]))
            elif t < 0.62:
                u_tog = 1.0
            elif t < 0.76:
                u_tog = clamp01(1.0 - ease_out_back(seg(t, 0.62, 0.76), overshoot=tog_spec["easingOvershoot"]))
            else:
                u_tog = 0.0 if t < 0.95 else 1.0
            _draw_label_el(frame, lbl_snd_el, "SOUND: ON" if u_tog >= 0.5 else "SOUND: OFF")
            _restore_clean(frame, tog_el, pad_x=2, pad_y=2)
            _alpha_paste_xform(frame, compose_sliding_toggle(u_tog, tog_el["w"], tog_el["h"]), tog_el["cx"], tog_el["cy"])
            for t_sp, is_on in [(0.26, True), (0.74, False)]:
                if t_sp <= t <= t_sp + tog_spec["sparkFx"]["durSec"]:
                    us = seg(t, t_sp, t_sp + tog_spec["sparkFx"]["durSec"])
                    kn_x = tog_el["r"][0] + (tog_spec["knobOnCenterNorm"][0] if is_on else tog_spec["knobOffCenterNorm"][0]) * tog_el["w"]
                    kn_y = tog_el["cy"]
                    sp_sz = tog_el["h"] * tog_spec["sparkFx"]["baseSizeNormOfElementHeight"]
                    _additive_paste(frame, fx["fx_spark_burst"], kn_x, kn_y,
                                    scale=(sp_sz / 256.0) * lerp(0.22, 0.85, ease_out_cubic(us)),
                                    alpha=(1.0 - us) * 0.90,
                                    tint_rgb=tuple(tog_spec["sparkFx"]["tintRgbOn" if is_on else "tintRgbOff"]))

            # 2) Volume slider step flare & trail glow (`1.00..1.72 s`: VOL 7 -> VOL 8 at 1.05s, VOL 8 -> VOL 9 at 1.38s)
            vol_lvl, pop_i, pop_s = 7, -1, 1.0
            if t >= 1.38:
                vol_lvl = 9
                if t <= 1.56:
                    uv = seg(t, 1.38, 1.56)
                    pop_i, pop_s = 8, 1.0 + 0.22 * math.sin(uv * math.pi)
            elif t >= 1.05:
                vol_lvl = 8
                if t <= 1.23:
                    uv = seg(t, 1.05, 1.23)
                    pop_i, pop_s = 7, 1.0 + 0.22 * math.sin(uv * math.pi)
            _draw_label_el(frame, lbl_vol_el, f"VOL {vol_lvl}")
            _restore_clean(frame, vu_el, pad_x=2, pad_y=2)
            _alpha_paste_xform(frame, render_vu_bar(vol_lvl, vu_el["w"], vu_el["h"], pop_i, pop_s), vu_el["cx"], vu_el["cy"])
            for t_st, prev_i, new_i in [(1.05, 6, 7), (1.38, 7, 8)]:
                if t_st <= t <= t_st + 0.18:
                    uv = ease_out_cubic(seg(t, t_st, t_st + 0.18))
                    cell_w = (vu_el["w"] * iw_n) / 10.0
                    lh = vu_el["h"] * ih_n
                    p_cx = vu_el["r"][0] + vu_el["w"] * ix_n + (prev_i + 0.5) * cell_w
                    n_cx = vu_el["r"][0] + vu_el["w"] * ix_n + (new_i + 0.5) * cell_w
                    cy_v = vu_el["r"][1] + vu_el["h"] * (iy_n + ih_n * 0.5)
                    col_v = tuple(vol_spec["trailGlow"]["tintRgbGold" if new_i >= 7 else "tintRgbCyan"])
                    _additive_paste(frame, fx["fx_bloom_orb"], lerp(p_cx, n_cx, uv), cy_v,
                                    scale=(lh * 2.40) / 256.0, alpha=(1.0 - uv) * 0.72, tint_rgb=col_v)
                    _additive_paste(frame, fx["fx_glint_flare"], n_cx, cy_v,
                                    scale=(lh * 1.85 / 256.0) * (0.35 + 0.65 * math.sin(uv * math.pi)),
                                    alpha=(1.0 - uv) * 0.90, tint_rgb=col_v)

            # 3) Armed RESET button ("TAP AGAIN TO RESET") with tight clipped non-uniform 1.50 Hz amber pill halo (`1.75..2.48 s`)
            if 1.75 <= t <= 2.48:
                _restore_clean(frame, rst_el, pad_x=2, pad_y=2)
                ph = 0.5 - 0.5 * math.cos(2.0 * math.pi * arm_spec["pulseHz"] * (t - 1.75))
                ga = lerp(arm_spec["glowAlphaRange"][0], arm_spec["glowAlphaRange"][1], ph)
                _additive_paste(frame, fx["fx_bloom_orb"], rst_el["cx"], rst_el["cy"],
                                scale_x=(rst_el["w"] * arm_spec["glowWidthNormOfElement"]) / 256.0,
                                scale_y=(rst_el["h"] * arm_spec["glowHeightNormOfElement"]) / 256.0,
                                alpha=ga, tint_rgb=tuple(arm_spec["glowColorRgb"]),
                                clip_box=arm_clip)
                _alpha_paste_xform(frame, rst_armed_im, rst_el["cx"], rst_el["cy"])

            # 4) Disabled tap horizontal shake on `btn_test_haptics` (actually disabled while HAPTICS: OFF!) (`2.58..2.72 s`)
            if 2.55 <= t <= 2.78:
                _restore_clean(frame, th_el, pad_x=10, pad_y=2)
                sh_dx = 0.0
                if 2.58 <= t <= 2.72:
                    u_sh = seg(t, 2.58, 2.72)
                    pts = dis_spec["shakeOffsetXPt"]
                    seg_f = u_sh * (len(pts) - 1)
                    i_s = min(len(pts) - 2, int(seg_f))
                    sh_dx = lerp(pts[i_s], pts[i_s + 1], seg_f - i_s) * sc_eff
                _alpha_paste_xform(frame, th_dis_im, th_el["cx"] + sh_dx, th_el["cy"])

            save_jpg(frame, cdir / f"{fi + 1:04d}.jpg")
        finish_clip("settings_controls_iphone", dev_key, 3.0, n_f,
                    "iPhone 16 Pro SETTINGS demonstrating all 4 control feedbacks: sliding toggle updating SOUND: OFF/ON live, volume step updating VOL 7/8/9 live with lamp flare + trailGlow, tight non-uniform amber pill pulse on armed TAP AGAIN TO RESET, and disabled horizontal shake on TEST HAPTICS.",
                    [{"file": "sfx_toggle_on.wav", "t": 0.14, "gain": 0.88},
                     {"file": "sfx_toggle_off.wav", "t": 0.62, "gain": 0.88},
                     {"file": "sfx_volume_step.wav", "t": 1.05, "gain": 0.82},
                     {"file": "sfx_volume_step.wav", "t": 1.38, "gain": 0.85},
                     {"file": "sfx_warning_arm.wav", "t": 1.75, "gain": 0.90},
                     {"file": "sfx_disabled_bump.wav", "t": 2.58, "gain": 0.85}])
    elif "settings_controls_iphone" in existing_clips:
        manifest["clips"].append(existing_clips["settings_controls_iphone"])

    # =========================================================================
    # 11. `about_and_page_turn_iphone` (2.2 s = 66 frames) — ABOUT Tabs + Page Turn (C3!)
    # =========================================================================
    if want("about_and_page_turn_iphone"):
        dev_key = "iphone_16_pro"
        prof = DEV_PROFILES[dev_key]
        W, H, sc_eff, ds = prof["W"], prof["H"], prof["sc_eff"], prof["ds"]
        sc_dev = float(ui_doc["layouts"][dev_key]["scaleFactor"])
        cdir = out_dir / "about_and_page_turn_iphone"
        cdir.mkdir(parents=True, exist_ok=True)
        n_f = int(round(2.2 * fps))
        sc_scores = render_base_screen(dev_key, "about_scores")
        sc_info = render_base_screen(dev_key, "about_info")
        sc_lic1 = render_base_screen(dev_key, "about_licences")
        els_lic = dev_els(dev_key, "about_licences")
        cab_el_l = els_lic["console_cabinet"]

        # True clean cabinet glass backdrop (exact 9-slice panel over dimmed backdrop — zero lighter box!)
        cab_bg_lic = center_crop_resize(Image.open(EXPORT / "title_backdrop_portrait.png").convert("RGB"), W, H).convert("RGBA")
        cab_bg_lic.alpha_composite(Image.new("RGBA", (W, H), (6, 9, 26, int(round(0.28 * 255)))), (0, 0))
        cab_bg_lic.alpha_composite(
            _render_nine_slice_mm(Image.open(EXPORT / "panel_console_tall.png").convert("RGBA"), cab_el_l["w"], cab_el_l["h"], [226, 440, 226, 240]),
            (int(round(cab_el_l["r"][0])), int(round(cab_el_l["r"][1]))),
        )

        # Build authentic Page 2 visual matching "PAGE 1 OF 5" + enabled `<` button + verbatim Notices.hpp Page 2!
        sc_lic2 = sc_lic1.copy()
        lb_el = els_lic["licence_body"]
        pn_el = els_lic["licence_page_num"]
        prev_btn_el = els_lic["btn_licence_prev"]
        for r_el in (lb_el, pn_el, prev_btn_el):
            rx0, ry0 = int(round(r_el["r"][0])), int(round(r_el["r"][1]))
            rx1, ry1 = int(round(r_el["r"][0] + r_el["w"])), int(round(r_el["r"][1] + r_el["h"]))
            sc_lic2.paste(cab_bg_lic.crop((rx0, ry0, rx1, ry1)), (rx0, ry0))
        prev_en_im = Image.open(EXPORT / "btn_icon_prev_normal.png").convert("RGBA").resize((prev_btn_el["w"], prev_btn_el["h"]), Image.Resampling.LANCZOS)
        _alpha_paste_xform(sc_lic2, prev_en_im, prev_btn_el["cx"], prev_btn_el["cy"])
        pn_s = pn_el["textSlots"][0]
        pg2_g = render_glyph_string(loaded_fonts, pn_s["font"], "PAGE 2 OF 5",
                                    max(12, int(round(float(pn_s.get("fontSizePt", 12.0)) * sc_dev * ds))),
                                    max_w=pn_el["w"], tint_rgb=tuple(pn_s["colorRgb"]))
        _alpha_paste_xform(sc_lic2, pg2_g, pn_el["cx"], pn_el["cy"])
        lb_s = lb_el["textSlots"][0]
        lb_fs = max(12, int(round(float(lb_s.get("fontSizePt", 11.0)) * sc_dev * ds)))
        lb_col = tuple(lb_s["colorRgb"])
        # Real verbatim Page 2 continuation from `src/platform/Notices.hpp` (Box2D MIT + SDL Zlib)!
        p2_lines = [
            "THE ABOVE COPYRIGHT NOTICE AND",
            "THIS PERMISSION NOTICE SHALL BE",
            "INCLUDED IN ALL COPIES OR",
            "SUBSTANTIAL PORTIONS OF THE",
            "SOFTWARE.",
            "",
            "SDL (SIMPLE DIRECTMEDIA LAYER):",
            "ZLIB LICENSE",
            "COPYRIGHT (C) 1997-2026",
            "SAM LANTINGA",
            "",
            "THIS SOFTWARE IS PROVIDED 'AS-IS',",
            "WITHOUT ANY EXPRESS OR IMPLIED",
            "WARRANTY. IN NO EVENT WILL THE",
            "AUTHORS BE HELD LIABLE FOR ANY",
            "DAMAGES ARISING FROM THE USE OF",
            "THIS SOFTWARE.",
        ]
        line_step = max(18, int(round(lb_fs * 1.48)))
        for li, ln in enumerate(p2_lines):
            ly_cur = int(round(lb_el["r"][1])) + 6 + li * line_step
            if ly_cur + lb_fs > int(round(lb_el["r"][1] + lb_el["h"])):
                break
            if ln:
                gl = render_glyph_string(loaded_fonts, lb_s["font"], ln, lb_fs, max_w=lb_el["w"] - 12, tint_rgb=lb_col)
                sc_lic2.alpha_composite(gl, (int(round(lb_el["r"][0])) + 6, ly_cur))

        # Define interior body crop below tabs so tabs stay stationary while content slides cleanly!
        tab_bot = int(els_lic["tab_about_scores"]["r"][1] + els_lic["tab_about_scores"]["h"] + 6)
        btn_top = int(els_lic["btn_close"]["r"][1] - 6)
        cab_l = int(els_lic["console_cabinet"]["r"][0] + els_lic["console_cabinet"]["w"] * 0.14)
        cab_r = int(els_lic["console_cabinet"]["r"][0] + els_lic["console_cabinet"]["w"] * 0.86)
        body_box = (cab_l, tab_bot, cab_r, btn_top)
        thg = motion_spec["screen_transitions"]["tab_switch"]["tabHighlightGlow"]

        def blend_body(base_dst: Image.Image, prev_im: Image.Image, next_im: Image.Image, u: float, slide_pt: float):
            out = base_dst.copy()
            out.paste(cab_bg_lic.crop(body_box), (body_box[0], body_box[1]))
            dx = slide_pt * sc_eff
            bw, bh = body_box[2] - body_box[0], body_box[3] - body_box[1]
            clip_layer = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
            _alpha_paste_xform(clip_layer, prev_im.crop(body_box), bw / 2.0 + lerp(0.0, -dx, u), bh / 2.0, alpha=1.0 - u)
            _alpha_paste_xform(clip_layer, next_im.crop(body_box), bw / 2.0 + lerp(dx, 0.0, u), bh / 2.0, alpha=u)
            out.alpha_composite(clip_layer, (body_box[0], body_box[1]))
            return out

        for fi in range(n_f):
            t = fi / float(fps)
            if t < 0.40:
                frame = sc_scores.copy()
            elif t < 0.58:
                u = ease_out_cubic(seg(t, 0.40, 0.58))
                frame = blend_body(sc_info, sc_scores, sc_info, u, 18.0)
            elif t < 1.00:
                frame = sc_info.copy()
            elif t < 1.18:
                u = ease_out_cubic(seg(t, 1.00, 1.18))
                frame = blend_body(sc_lic1, sc_info, sc_lic1, u, 18.0)
            elif t < 1.60:
                frame = sc_lic1.copy()
            elif t < 1.76:
                u = ease_out_cubic(seg(t, 1.60, 1.76))
                frame = blend_body(sc_lic2, sc_lic1, sc_lic2, u, 24.0)
            else:
                frame = sc_lic2.copy()

            for t_sw, tab_id in [(0.40, "tab_about_about"), (1.00, "tab_about_licences")]:
                if t_sw <= t <= t_sw + thg["durSec"]:
                    ug = seg(t, t_sw, t_sw + thg["durSec"])
                    tel = els_lic[tab_id]
                    _additive_paste(frame, fx["fx_glint_flare"], tel["cx"], tel["cy"],
                                    scale=(tel["h"] * thg["sizeNormOfElementHeight"] / 256.0) * (0.25 + 0.75 * math.sin(ug * math.pi)),
                                    alpha=0.90 * math.sin(ug * math.pi),
                                    angle_deg=lerp(thg["angleDeg"][0], thg["angleDeg"][1], ug),
                                    tint_rgb=tuple(thg["tintRgb"]))
            save_jpg(frame, cdir / f"{fi + 1:04d}.jpg")
        finish_clip("about_and_page_turn_iphone", dev_key, 2.2, n_f,
                    "iPhone 16 Pro ABOUT showing tab_switch (SCORES -> ABOUT -> LICENCES with 18pt slide + tabHighlightGlow) followed by page_turn (PAGE 1 OF 5 -> PAGE 2 OF 5 with enabled prev arrow and real verbatim Notices.hpp SDL Zlib notice).",
                    [{"file": "sfx_page_turn.wav", "t": 0.40, "gain": 0.85},
                     {"file": "sfx_page_turn.wav", "t": 1.00, "gain": 0.85},
                     {"file": "sfx_page_turn.wav", "t": 1.60, "gain": 0.82}])
    elif "about_and_page_turn_iphone" in existing_clips:
        manifest["clips"].append(existing_clips["about_and_page_turn_iphone"])

    # =========================================================================
    # 12. `desktop_keyboard_focus` (2.6 s = 78 frames) — B7 High-Contrast Glow Plate +
    #     Focused Button State Swap + Boosted Golden Brackets + Top-Docked Horizontal Pinball!
    # =========================================================================
    if want("desktop_keyboard_focus"):
        dev_key, W, H = "desktop_mac_linux", 1280, 960
        cdir = out_dir / "desktop_keyboard_focus"
        cdir.mkdir(parents=True, exist_ok=True)
        n_f = int(round(2.6 * fps))
        els = dev_els(dev_key, "title")
        base_title = render_base_screen(dev_key, "title")
        bg_clean = center_crop_resize(Image.open(EXPORT / "title_backdrop.png").convert("RGB"), W, H).convert("RGBA")

        focus_ids = ["btn_play", "btn_scores", "btn_howto", "btn_settings"]
        focus_seq = [els[bid] for bid in focus_ids]
        # Clear all 4 buttons back to clean backdrop (clamped strictly above `footer_text` so bottom hint is never clipped!)
        foot_top_y = int(els["footer_text"]["r"][1]) - 1 if "footer_text" in els else H
        for bel in focus_seq:
            bx0, by0 = max(0, int(bel["r"][0]) - 14), max(0, int(bel["r"][1]) - 14)
            bx1, by1 = min(W, int(bel["r"][0] + bel["w"]) + 14), min(foot_top_y, int(bel["r"][1] + bel["h"]) + 14)
            if by1 > by0:
                base_title.paste(bg_clean.crop((bx0, by0, bx1, by1)), (bx0, by0))
        btn_imgs_norm = {bid: render_button_from_el(els[bid], asset_override=els[bid]["states"]["normal"]) for bid in focus_ids}
        btn_imgs_foc = {bid: render_button_from_el(els[bid], asset_override=els[bid]["states"].get("focused", els[bid]["states"]["normal"])) for bid in focus_ids}

        move_times = [0.55, 1.15, 1.75]
        fh_spec = motion_spec["control_feedback"]["focus_hover"]
        mk_spec = fh_spec["desktopFocusMarker"]
        hr_spec = mk_spec["horizontalRowPlacement"]
        pg_spec = mk_spec["periodicGlint"]

        def _marker_target_xy(bel: dict) -> tuple[float, float]:
            # Horizontal dock row buttons (btn_scores / btn_howto / btn_settings / btn_about) dock pinball centered 12 pt ABOVE top edge!
            if bel["id"] != "btn_play":
                return (bel["r"][0] + bel["w"] * hr_spec["anchorNormInElement"][0],
                        bel["r"][1] + hr_spec["offsetYPt"])
            return (bel["r"][0] + mk_spec["offsetLeftPt"], bel["r"][1] + bel["h"] * 0.5)

        for fi in range(n_f):
            t = fi / float(fps)
            frame = base_title.copy()
            cur_i, prev_i, u_g = 0, 0, 1.0
            for mi, mt in enumerate(move_times):
                if t >= mt:
                    prev_i, cur_i = mi, mi + 1
                    u_g = ease_out_cubic(seg(t, mt, mt + fh_spec["glideDurationSec"]))
            e0, e1 = focus_seq[prev_i], focus_seq[cur_i]
            # Draw all 4 buttons, swapping the active control to its bright `focused` state asset!
            for idx_b, bid in enumerate(focus_ids):
                bel = els[bid]
                bim = btn_imgs_foc[bid] if idx_b == cur_i else btn_imgs_norm[bid]
                _alpha_paste_xform(frame, bim, bel["cx"], bel["cy"])

            rx = lerp(e0["r"][0], e1["r"][0], u_g)
            ry = lerp(e0["r"][1], e1["r"][1], u_g)
            rw = lerp(e0["w"], e1["w"], u_g)
            rh = lerp(e0["h"], e1["h"], u_g)
            br_a = lerp(fh_spec["breathAlphaRange"][0], fh_spec["breathAlphaRange"][1],
                        0.5 + 0.5 * math.sin(2.0 * math.pi * fh_spec["breathHz"] * t))
            draw_focus_brackets(frame, rx, ry, rw, rh, 1.0, alpha=br_a, draw_plate=True)
            # Orbiting spinning 20pt chrome pinball synchronized 1:1 with the 0.14s bracket glide (docked above horizontal row!)
            p0x, p0y = _marker_target_xy(e0)
            p1x, p1y = _marker_target_xy(e1)
            mx = lerp(p0x, p1x, u_g)
            my = lerp(p0y, p1y, u_g) + mk_spec["orbitalBobAmpPt"] * math.sin(2.0 * math.pi * mk_spec["orbitalBobHz"] * t)
            _alpha_paste_xform(frame, pb_frames[int(t * 10) % 4], mx, my,
                               scale=mk_spec["sizePt"][0] / 192.0, angle_deg=t * mk_spec["continuousSpinDegPerSec"])
            for gt0 in (0.12, 2.20):
                if gt0 <= t <= gt0 + pg_spec["durSec"]:
                    ug = seg(t, gt0, gt0 + pg_spec["durSec"])
                    gx = mx + pg_spec["offsetNormInMarker"][0] * mk_spec["sizePt"][0]
                    gy = my + pg_spec["offsetNormInMarker"][1] * mk_spec["sizePt"][1]
                    _additive_paste(frame, fx["fx_glint_flare"], gx, gy,
                                    scale=(pg_spec["sizePt"][0] / 256.0) * (0.20 + 0.80 * math.sin(ug * math.pi)),
                                    alpha=0.92 * math.sin(ug * math.pi),
                                    angle_deg=lerp(pg_spec["angleDeg"][0], pg_spec["angleDeg"][1], ug),
                                    tint_rgb=tuple(pg_spec["tintRgb"]))
            save_jpg(frame, cdir / f"{fi + 1:04d}.jpg")
        finish_clip("desktop_keyboard_focus", dev_key, 2.6, n_f,
                    "Desktop Main Page keyboard focus: focused button state swap + high-contrast gold-cyan focusGlowPlate + boosted golden brackets + synced 0.14s chrome pinball docking cleanly above the horizontal utility dock row with zero text overlap.",
                    [{"file": "sfx_focus_move.wav", "t": 0.55, "gain": 0.78},
                     {"file": "sfx_focus_move.wav", "t": 1.15, "gain": 0.78},
                     {"file": "sfx_focus_move.wav", "t": 1.75, "gain": 0.78}])
    elif "desktop_keyboard_focus" in existing_clips:
        manifest["clips"].append(existing_clips["desktop_keyboard_focus"])

    # =========================================================================
    # 13 & 14. `new_high_score_{desktop,iphone}` (3.0 s = 90 frames) —
    #     100% driven by `motion.celebrations.new_high_score` (exact 5 waves + 14 deg/s!)
    # =========================================================================
    nhs_spec = motion_spec["celebrations"]["new_high_score"]
    for dev_key in ("desktop_mac_linux", "iphone_16_pro"):
        prof = DEV_PROFILES[dev_key]
        cname = f"new_high_score_{prof['tag']}"
        if not want(cname):
            if cname in existing_clips:
                manifest["clips"].append(existing_clips[cname])
            continue
        W, H, sc_eff = prof["W"], prof["H"], prof["sc_eff"]
        cdir = out_dir / cname
        cdir.mkdir(parents=True, exist_ok=True)
        n_f = int(round(3.0 * fps))
        pf_bg = load_gameplay_bg(dev_key, "abyss_carnival")
        els = dev_els(dev_key, "initials")
        cab_el = els["console_cabinet"]
        cab_asset = "panel_console_wide.png" if dev_key == "desktop_mac_linux" else "panel_console_tall.png"
        cab_ins = [385, 450, 385, 340] if dev_key == "desktop_mac_linux" else [226, 440, 226, 240]
        cab_im = _render_nine_slice_mm(Image.open(EXPORT / cab_asset).convert("RGBA"), cab_el["w"], cab_el["h"], cab_ins)
        hdr_el = els["initials_header"]
        h_s0, h_s1 = hdr_el["textSlots"][0], hdr_el["textSlots"][1]
        ds = prof["ds"]
        hdr_t_im = render_glyph_string(loaded_fonts, h_s0["font"], "NEW HIGH SCORE!", max(12, int(round(h_s0["fontSizePt"] * ui_doc["layouts"][dev_key]["scaleFactor"] * ds))),
                                       max_w=int(hdr_el["w"] * 0.94), tint_rgb=tuple(h_s0["colorRgb"]), glow_rgba=(255, 215, 70, 95))
        sc_fs_px = max(14, int(round(h_s1["fontSizePt"] * ui_doc["layouts"][dev_key]["scaleFactor"] * ds)))
        sc_cy = (h_s1["rectPx"][1] + h_s1["rectPx"][3] * 0.5) * ds
        ht_cy = (h_s0["rectPx"][1] + h_s0["rectPx"][3] * 0.5) * ds
        slot_sel = Image.open(EXPORT / "initials_slot_selected.png").convert("RGBA").resize((els["initials_slot_0"]["w"], els["initials_slot_0"]["h"]), Image.Resampling.LANCZOS)
        slot_nrm = Image.open(EXPORT / "initials_slot_normal.png").convert("RGBA").resize((els["initials_slot_0"]["w"], els["initials_slot_0"]["h"]), Image.Resampling.LANCZOS)
        ic_up = Image.open(EXPORT / "btn_icon_up_normal.png").convert("RGBA").resize((els["btn_letter_up_0"]["w"], els["btn_letter_up_0"]["h"]), Image.Resampling.LANCZOS)
        ic_dn = Image.open(EXPORT / "btn_icon_down_normal.png").convert("RGBA").resize((els["btn_letter_down_0"]["w"], els["btn_letter_down_0"]["h"]), Image.Resampling.LANCZOS)
        ok_el = els["btn_ok"]
        ok_im = render_button_from_el(ok_el)
        hint_el = els["initials_hint"]
        hint_s = hint_el["textSlots"][0]
        hint_im = render_glyph_string(loaded_fonts, "body_ice", hint_s["sampleText"], max(9, int(round(hint_s["fontSizePt"] * ui_doc["layouts"][dev_key]["scaleFactor"] * ds))),
                                      max_w=int(hint_el["w"] * 0.96), tint_rgb=tuple(hint_s["colorRgb"]))
        sb_el = els.get("celebration_burst")
        tr_el = els.get("initials_trophy")

        for fi in range(n_f):
            t = fi / float(fps)
            frame = pf_bg.copy()
            ce = nhs_spec["cabinetEnter"]
            u_ce = seg(t, ce["t0"], ce["t1"])
            frame.alpha_composite(Image.new("RGBA", (W, H), (5, 8, 24, int(round(lerp(0.0, ce["veilAlpha"][1], ease_out_cubic(u_ce)) * 255)))), (0, 0))
            dy_c = lerp(ce["offsetYPt"][0] * sc_eff, 0.0, ease_out_back(u_ce, ce["easingOvershoot"]))
            _alpha_paste_xform(frame, cab_im, cab_el["cx"], cab_el["cy"] + dy_c,
                               scale=lerp(ce["scale"][0], 1.00, ease_out_back(u_ce, ce["easingOvershoot"])), alpha=ease_out_cubic(u_ce))

            if t >= 0.14:
                _alpha_paste_xform(frame, hdr_t_im, hdr_el["cx"], ht_cy, alpha=ease_out_cubic(seg(t, 0.14, 0.34)))
            if t >= 0.22:
                ur = ease_out_quart(seg(t, 0.22, 1.65))
                val = int(round(48925400 * ur))
                sc_pop = 1.0 + (0.16 * math.sin(seg(t, 1.65, 1.91) * math.pi) if 1.65 <= t <= 1.91 else (0.045 * abs(math.sin(t * 16.0)) if ur < 0.99 else 0.0))
                sc_im = render_glyph_string(loaded_fonts, "score_gold", f"{val:,}", sc_fs_px, max_w=int(hdr_el["w"] * 0.94), glow_rgba=(255, 205, 55, 115))
                _alpha_paste_xform(frame, sc_im, hdr_el["cx"], sc_cy, scale=sc_pop)

            if sb_el and tr_el and t >= 0.12:
                ub = ease_out_back(seg(t, 0.12, 0.56), overshoot=nhs_spec["starburst"]["easingOvershoot"])
                _additive_paste(frame, burst_raw, sb_el["cx"], sb_el["cy"],
                                scale=(sb_el["w"] / float(burst_raw.width)) * lerp(0.20, 1.00, ub),
                                alpha=0.92 * ease_out_cubic(seg(t, 0.12, 0.36)),
                                angle_deg=(t - 0.12) * nhs_spec["starburst"]["continuousRotationDegPerSec"])
                _alpha_paste_xform(frame, medals[7], tr_el["cx"], tr_el["cy"],
                                   scale=(tr_el["w"] / 160.0) * clamp01(ub), alpha=ease_out_cubic(seg(t, 0.16, 0.38)))
                sr = nhs_spec["starburstRing"]
                if sr["t0"] <= t <= sr["t1"]:
                    urn = ease_out_expo(seg(t, sr["t0"], sr["t1"]))
                    _additive_paste(frame, fx["fx_neon_ring"], sb_el["cx"], sb_el["cy"],
                                    scale=(sb_el["w"] * sr["baseSizeNormOfElementWidth"] / 256.0) * lerp(sr["scale"][0], sr["scale"][1], urn),
                                    alpha=(1.0 - urn) * sr["alpha"][0], tint_rgb=tuple(sr["tintRgb"]))

            fg = nhs_spec["scoreCountUp"]["finalGlint"]
            if fg["t0"] <= t <= fg["t0"] + fg["durSec"]:
                ug = seg(t, fg["t0"], fg["t0"] + fg["durSec"])
                gx = hdr_el["r"][0] + fg["normPosInElement"][0] * hdr_el["w"]
                gy = hdr_el["r"][1] + fg["normPosInElement"][1] * hdr_el["h"]
                _additive_paste(frame, fx["fx_glint_flare"], gx, gy,
                                scale=(hdr_el["h"] * fg["baseSizeNormOfElementHeight"] / 256.0) * (0.28 + 0.87 * math.sin(ug * math.pi)),
                                alpha=0.85 * math.sin(ug * math.pi), angle_deg=lerp(fg["angleDeg"][0], fg["angleDeg"][1], ug),
                                tint_rgb=tuple(fg["tintRgb"]))

            asg = nhs_spec["activeSlotGlow"]
            for si, ch in enumerate(["A", "C", "E"]):
                ts0 = 0.42 + si * 0.06
                if t >= ts0:
                    us = ease_out_back(seg(t, ts0, ts0 + 0.26), overshoot=nhs_spec["initialsDrumsStagger"]["easingOvershoot"])
                    usa = ease_out_cubic(seg(t, ts0, ts0 + 0.18))
                    s_el = els[f"initials_slot_{si}"]
                    u_el, d_el = els[f"btn_letter_up_{si}"], els[f"btn_letter_down_{si}"]
                    dy_s = lerp(26.0 * sc_eff, 0.0, us)
                    _alpha_paste_xform(frame, ic_up, u_el["cx"], u_el["cy"] + dy_s, alpha=usa)
                    # Render activeSlotGlow BEHIND `initials_slot_selected.png` (`zLayer: behind_anchor_element`)
                    if si == 0 and t >= asg["startAfterSec"]:
                        ps = 0.5 + 0.5 * math.sin(2.0 * math.pi * asg["pulseHz"] * t)
                        _additive_paste(frame, fx["fx_bloom_orb"], s_el["cx"], s_el["cy"] + dy_s,
                                        scale=(max(s_el["w"] * asg["widthNormOfElement"], s_el["h"] * asg["heightNormOfElement"])) / 256.0,
                                        alpha=lerp(asg["alphaRange"][0], asg["alphaRange"][1], ps), tint_rgb=tuple(asg["tintRgb"]))
                    _alpha_paste_xform(frame, slot_sel if si == 0 else slot_nrm, s_el["cx"], s_el["cy"] + dy_s, alpha=usa)
                    lg = render_glyph_string(loaded_fonts, "arcade_cyan", ch, max(16, int(s_el["h"] * 0.48)),
                                             tint_rgb=(255, 245, 165) if si == 0 else (200, 245, 255))
                    _alpha_paste_xform(frame, lg, s_el["cx"], s_el["cy"] + dy_s, alpha=usa)
                    _alpha_paste_xform(frame, ic_dn, d_el["cx"], d_el["cy"] + dy_s, alpha=usa)
            if t >= 0.62:
                uok = ease_out_back(seg(t, 0.62, 0.88), overshoot=nhs_spec["initialsDrumsStagger"]["easingOvershoot"])
                uoka = ease_out_cubic(seg(t, 0.62, 0.84))
                _alpha_paste_xform(frame, hint_im, hint_el["cx"], hint_el["cy"], alpha=uoka)
                _alpha_paste_xform(frame, ok_im, ok_el["cx"], ok_el["cy"] + lerp(18.0 * sc_eff, 0.0, uok), alpha=uoka)

            # Exact 5 upper-zone confettiWaves strictly clipped above y <= 0.44 of console_cabinet (zero overlap with initials!)
            c_min = min(cab_el["w"], cab_el["h"])
            for cw in nhs_spec["confettiWaves"]:
                if cw["t"] <= t <= cw["t"] + cw["durSec"]:
                    uw = seg(t, cw["t"], cw["t"] + cw["durSec"])
                    dt_w = t - cw["t"]
                    wx = cab_el["r"][0] + (cw["startNormInElement"][0] + cw["driftNormInElement"][0] * uw) * cab_el["w"]
                    wy = cab_el["r"][1] + (cw["startNormInElement"][1] + cw["driftNormInElement"][1] * uw + 0.5 * cw["gravityNormPerSec2"] * dt_w * dt_w) * cab_el["h"]
                    w_sz = c_min * cw["sizeNormOfElementMinDim"] * lerp(cw["scale"][0], cw["scale"][1], ease_out_cubic(uw))
                    wa = math.sin(uw * math.pi) * (1.0 - 0.35 * uw)
                    max_y_clip = int(round(cab_el["r"][1] + cw.get("clipMaxYNormInElement", 0.44) * cab_el["h"]))
                    _additive_paste(frame, fx[cw["sprite"]], wx, wy, scale=w_sz / 256.0, alpha=wa,
                                    angle_deg=lerp(cw["angleDeg"][0], cw["angleDeg"][1], uw), tint_rgb=tuple(cw["tintRgb"]),
                                    clip_box=(0, 0, W, max_y_clip), soft_bottom_clip_px=22)
            save_jpg(frame, cdir / f"{fi + 1:04d}.jpg")
        finish_clip(cname, dev_key, 3.0, n_f,
                    f"Abyss Carnival NEW HIGH SCORE ({prof['tag']}) driven 100% by ui.json: 14 deg/s starburst, gold starburstRing, rolling score, exact 5 element-relative confettiWaves, activeSlotGlow, and finalGlint.",
                    [{"file": "sfx_new_high_score.wav", "t": 0.00, "gain": 0.95},
                     {"file": "vo_new_high_score", "t": 0.18, "gain": 0.95},
                     {"file": "sfx_initials_step.wav", "t": 0.35, "gain": 0.32},
                     {"file": "sfx_initials_lock.wav", "t": 1.65, "gain": 0.88}])

    # =========================================================================
    # 15 & 16. `game_over_pack_{desktop,iphone}` (2.2 s = 66 frames) — B3!
    #     Rank-free Game Over on Abyss Carnival driven 100% by `game_over_pack`!
    # =========================================================================
    gop = motion_spec["celebrations"]["game_over_pack"]
    for dev_key in ("desktop_mac_linux", "iphone_16_pro"):
        prof = DEV_PROFILES[dev_key]
        cname = f"game_over_pack_{prof['tag']}"
        if not want(cname):
            if cname in existing_clips:
                manifest["clips"].append(existing_clips[cname])
            continue
        W, H, sc_eff, ds = prof["W"], prof["H"], prof["sc_eff"], prof["ds"]
        cdir = out_dir / cname
        cdir.mkdir(parents=True, exist_ok=True)
        n_f = int(round(2.2 * fps))
        pf_bg = load_gameplay_bg(dev_key, "abyss_carnival")
        els = dev_els(dev_key, "game_over_pack")
        cab_el = els["console_cabinet"]
        cab_asset = "panel_console_wide.png" if dev_key == "desktop_mac_linux" else "panel_console_tall.png"
        cab_ins = [385, 450, 385, 340] if dev_key == "desktop_mac_linux" else [226, 440, 226, 240]
        cab_im = _render_nine_slice_mm(Image.open(EXPORT / cab_asset).convert("RGBA"), cab_el["w"], cab_el["h"], cab_ins)
        hdr_el = els["gameover_header"]
        s_go, s_tbl, s_sc, s_sub = hdr_el["textSlots"]
        sc_dev = ui_doc["layouts"][dev_key]["scaleFactor"]
        t_go = render_glyph_string(loaded_fonts, s_go["font"], "GAME OVER", max(14, int(round(s_go["fontSizePt"] * sc_dev * ds))),
                                   max_w=hdr_el["w"], tint_rgb=tuple(s_go["colorRgb"]), glow_rgba=(255, 110, 210, 95))
        t_tbl = render_glyph_string(loaded_fonts, s_tbl["font"], "ABYSS CARNIVAL", max(10, int(round(s_tbl["fontSizePt"] * sc_dev * ds))),
                                    max_w=hdr_el["w"], tint_rgb=tuple(s_tbl["colorRgb"]))
        sc_fs = max(16, int(round(s_sc["fontSizePt"] * sc_dev * ds)))
        t_sub = render_glyph_string(loaded_fonts, s_sub["font"], "NEW BEST SCORE!", max(11, int(round(s_sub["fontSizePt"] * sc_dev * ds))),
                                    max_w=hdr_el["w"], tint_rgb=tuple(s_sub["colorRgb"]))
        cy_go = (s_go["rectPx"][1] + s_go["rectPx"][3] * 0.5) * ds
        cy_tbl = (s_tbl["rectPx"][1] + s_tbl["rectPx"][3] * 0.5) * ds
        cy_sc = (s_sc["rectPx"][1] + s_sc["rectPx"][3] * 0.5) * ds
        cy_sub = (s_sub["rectPx"][1] + s_sub["rectPx"][3] * 0.5) * ds
        sb_el, tr_el = els["celebration_burst"], els["rank_medal"]
        go_btns = [(bid, render_button_from_el(els[bid]), els[bid]) for bid in gop["buttonsStagger"]["order"]]

        for fi in range(n_f):
            t = fi / float(fps)
            frame = pf_bg.copy()
            ce = gop["cabinetEnter"]
            u_ce = seg(t, ce["t0"], ce["t1"])
            frame.alpha_composite(Image.new("RGBA", (W, H), (5, 8, 24, int(round(lerp(0.0, 0.72, ease_out_cubic(u_ce)) * 255)))), (0, 0))
            dy_c = lerp(ce["offsetYPt"][0] * sc_eff, 0.0, ease_out_back(u_ce, 1.15))
            _alpha_paste_xform(frame, cab_im, cab_el["cx"], cab_el["cy"] + dy_c,
                               scale=lerp(ce["scale"][0], 1.00, ease_out_back(u_ce, 1.15)), alpha=ease_out_cubic(u_ce))
            if t >= 0.10:
                uh = ease_out_cubic(seg(t, 0.10, 0.30))
                _alpha_paste_xform(frame, t_go, hdr_el["cx"], cy_go + dy_c, alpha=uh)
                _alpha_paste_xform(frame, t_tbl, hdr_el["cx"], cy_tbl + dy_c, alpha=uh)
            if t >= 0.12:
                ur = ease_out_quart(seg(t, 0.12, 0.72))
                val = int(round(48925400 * ur))
                sp_p = 1.0 + (0.12 * math.sin(seg(t, 0.72, 0.94) * math.pi) if 0.72 <= t <= 0.94 else 0.0)
                sc_im = render_glyph_string(loaded_fonts, "score_gold", f"{val:,}", sc_fs, max_w=int(hdr_el["w"] * 0.94), glow_rgba=(255, 205, 55, 115))
                _alpha_paste_xform(frame, sc_im, hdr_el["cx"], cy_sc + dy_c, scale=sp_p)
            if t >= 0.34:
                _alpha_paste_xform(frame, t_sub, hdr_el["cx"], cy_sub + dy_c, alpha=ease_out_cubic(seg(t, 0.34, 0.54)))

            sb_s = gop["starburst"]
            if t >= sb_s["t0"]:
                ub = ease_out_back(seg(t, sb_s["t0"], sb_s["t1"]), overshoot=sb_s["easingOvershoot"])
                _additive_paste(frame, burst_raw, sb_el["cx"], sb_el["cy"],
                                scale=(sb_el["w"] / float(burst_raw.width)) * lerp(sb_s["scale"][0], 1.0, ub),
                                alpha=sb_s["alpha"][1] * ease_out_cubic(seg(t, sb_s["t0"], sb_s["t0"] + 0.24)),
                                angle_deg=(t - sb_s["t0"]) * sb_s["continuousRotationDegPerSec"])
            td_s = gop["trophyDrop"]
            if t >= td_s["t0"]:
                um = ease_out_back(seg(t, td_s["t0"], td_s["t1"]), overshoot=1.45)
                uma = ease_out_cubic(seg(t, td_s["t0"], td_s["t0"] + 0.20))
                _alpha_paste_xform(frame, medals[td_s["frameIndex"]], tr_el["cx"],
                                   tr_el["cy"] + lerp(td_s["offsetYPt"][0] * sc_eff, 0.0, um),
                                   scale=(tr_el["w"] / 160.0) * lerp(td_s["scale"][0], 1.0, um), alpha=uma)
            rn_s = td_s["touchdownRing"]
            if td_s["touchdownAtSec"] <= t <= td_s["touchdownAtSec"] + rn_s["durSec"]:
                urn = ease_out_expo(seg(t, td_s["touchdownAtSec"], td_s["touchdownAtSec"] + rn_s["durSec"]))
                _additive_paste(frame, fx["fx_neon_ring"], tr_el["cx"], tr_el["cy"],
                                scale=(tr_el["w"] * rn_s["baseSizeNormOfElementWidth"] / 256.0) * lerp(rn_s["scale"][0], rn_s["scale"][1], urn),
                                alpha=(1.0 - urn) * rn_s["alpha"][0], tint_rgb=tuple(rn_s["tintRgb"]))
            gl_s = gop["trophyGlintSweep"]
            if gl_s["t0"] <= t <= gl_s["t1"]:
                ug = ease_in_out_sine(seg(t, gl_s["t0"], gl_s["t1"]))
                p0, p1 = gl_s["normPathInElement"]
                gx = tr_el["r"][0] + lerp(p0[0], p1[0], ug) * tr_el["w"]
                gy = tr_el["r"][1] + lerp(p0[1], p1[1], ug) * tr_el["h"]
                ga = math.sin(ug * math.pi)
                _additive_paste(frame, fx["fx_glint_flare"], gx, gy,
                                scale=(tr_el["w"] * gl_s["baseSizeNormOfElementWidth"] / 256.0) * (0.25 + 0.70 * ga),
                                alpha=ga * 0.92, angle_deg=lerp(gl_s["angleDeg"][0], gl_s["angleDeg"][1], ug),
                                tint_rgb=tuple(gl_s["tintRgb"]))

            bs_spec = gop["buttonsStagger"]
            for bi, (bid, bim, bel) in enumerate(go_btns):
                ts_b = bs_spec["startSec"] + bi * bs_spec["staggerSec"]
                if t >= ts_b:
                    ub = ease_out_back(seg(t, ts_b, ts_b + bs_spec["durSec"]), overshoot=bs_spec["easingOvershoot"])
                    uba = ease_out_cubic(seg(t, ts_b, ts_b + 0.14))
                    _alpha_paste_xform(frame, bim, bel["cx"], bel["cy"] + lerp(bs_spec["offsetYPt"][0] * sc_eff, 0.0, ub), alpha=uba)
            save_jpg(frame, cdir / f"{fi + 1:04d}.jpg")
        finish_clip(cname, dev_key, 2.2, n_f,
                    f"Rank-free Game Over on Abyss Carnival ({prof['tag']}) driven 100% by game_over_pack: rolling score, conditional 14 deg/s starburst + Champion Trophy drop + touchdown ring + glint sweep, and 3-button stagger (PLAY AGAIN / HIGH SCORES / MAIN MENU).",
                    [{"file": "sfx_game_over_curtain.wav", "t": 0.00, "gain": 0.85},
                     {"file": "vo_game_over", "t": 0.05, "gain": 0.95},
                     {"file": "sfx_initials_lock.wav", "t": 0.64, "gain": 0.72, "condition": "isNewBest"},
                     {"file": "sfx_page_turn.wav", "t": 0.72, "gain": 0.45}])

    (out_dir / "motion.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(f"Rendered {len(manifest['clips'])} live v5.22 motion reference clips (Desktop + iPhone 16 Pro) -> {out_dir / 'motion.json'}!")


if __name__ == "__main__":
    import argparse
    import build_interface as bi

    ap = argparse.ArgumentParser()
    ap.add_argument("--masters-dir", required=False, default="", help="Unused when loading exported fonts read-only; accepted for CLI compatibility.")
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--fps", type=int, default=30)
    ap.add_argument("--only-clip", default=None, help="Optional single clip name to render")
    args = ap.parse_args()

    ui_doc = json.loads((HERE / "ui.json").read_text(encoding="utf-8"))
    fonts = _load_fonts_readonly()
    helpers = {
        "trim_alpha": bi.trim_alpha,
        "clean_alpha": bi.clean_alpha,
        "slice_grid_bands": bi.slice_grid_bands,
        "save_stripped_png": bi.save_stripped_png,
        "center_crop_resize": bi.center_crop_resize,
        "render_glyph_string": bi.render_glyph_string,
        "paste_centered": bi.paste_centered,
    }
    render_motion_sequences(ui_doc, Path(args.out_dir), fonts, helpers, fps=args.fps, only_clip=args.only_clip)
