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
        "schemaVersion": "1.1",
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
            "easeOutBack": "1 + 2.70158*(t - 1)^3 + 1.70158*(t - 1)^2",
            "springCrisp": "critically_damped_spring(stiffness=340, damping=24)",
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
                    "handoffNote": "Conservatory backdrop stays locked 1:1 from iosLaunchScreen with zero flash.",
                },
                "title_logo": {
                    "t0": 0.00, "t1": 0.40, "easing": "easeOutCubic",
                    "fromLaunchCrestCenterY": True, "scale": [1.08, 1.00], "alpha": [1.0, 1.0],
                },
                "title_logo_sheen": {
                    "t0": 0.30, "t1": 1.05, "easing": "easeInOutSine",
                    "asset": "export/anim_logo_sheen.png",
                    "normX": [-0.35, 1.35], "alpha": [0.0, 0.88, 0.0], "additive": True,
                },
                "carousel_stage": {
                    "t0": 0.08, "t1": 0.45, "easing": "easeOutBack",
                    "targets": ["card_hero", "card_prev", "card_next", "btn_prev_table", "btn_next_table"],
                    "offsetYPt": [26.0, 0.0], "scale": [0.92, 1.00], "alpha": [0.0, 1.0],
                },
                "buttons_stagger": {
                    "order": ["btn_continue", "btn_new_game", "btn_play", "btn_scores", "btn_howto", "btn_settings", "btn_about"],
                    "startSec": 0.14, "staggerSec": 0.045, "itemDurSec": 0.28,
                    "easing": "easeOutBack",
                    "offsetYPt": [18.0, 0.0], "scale": [0.95, 1.00], "alpha": [0.0, 1.0],
                },
                "ambient_tail": {
                    "t0": 0.45, "t1": 3.00,
                    "activates": "title_ambient",
                },
            },
            "reduceMotion": {"durationSec": 0.20, "mode": "all_alpha_fade", "skipIntroTrail": True},
        },
        "title_ambient": {
            "durationSec": 6.00,
            "loop": True,
            "maxFlashHz": 2.0,
            "tracks": {
                "marquee_perimeter_bulbs": {
                    "asset": "export/anim_bulb_glow.png",
                    "bulbCount": 13,
                    "chaseStepHz": 2.0,
                    "phaseOffsetSec": 0.077,
                    "smoothFrameCrossfade120Hz": True,
                    "alphaRange": [0.35, 1.00],
                },
                "neon_tube_breath": {
                    "sprite": "fx_bloom_orb",
                    "cycleSec": 3.0,
                    "hz": 0.33,
                    "easing": "easeInOutSine",
                    "alphaRange": [0.14, 0.30],
                    "additive": True,
                },
                "ambient_sparkle_motes": {
                    "sprite": "fx_spark_burst",
                    "count": 8,
                    "driftSpeedPtPerSec": 18.0,
                    "scaleRange": [0.09, 0.20],
                    "alphaRange": [0.0, 0.55],
                    "cycleSec": 3.0,
                    "additive": True,
                },
                "periodic_logo_sheen": {
                    "asset": "export/anim_logo_sheen.png",
                    "triggerSec": 4.60, "durSec": 0.85,
                    "normX": [-0.35, 1.35], "easing": "easeInOutSine", "additive": True,
                },
                "crest_glint_twinkle": {
                    "sprite": "fx_glint_flare",
                    "triggerTimesSec": [1.80, 4.95], "durSec": 0.55,
                    "scale": [0.15, 0.65, 0.0], "angleDeg": [0.0, 35.0], "additive": True,
                },
            },
            "reduceMotion": {"bulbFrame": 1, "bulbAlpha": 0.65, "motesCount": 0, "sheenEnabled": False, "neonBreathAlpha": 0.20},
        },
        "screen_transitions": {
            "title_to_table_select": {
                "durationSec": 0.30, "easing": "easeOutCubic",
                "outgoing": {"offsetXPt": [0.0, -52.0], "alpha": [1.0, 0.0]},
                "incoming": {"offsetXPt": [52.0, 0.0], "alpha": [0.0, 1.0]},
                "neonWipe": {"sprite": "fx_comet_trail", "t0": 0.02, "t1": 0.26, "normX": [1.05, -0.05], "alpha": 0.55, "additive": True},
                "sound": "sfx_button_confirm.wav",
                "voice": "vo_select_table",
                "musicCrossfadeSec": 0.45,
                "musicIncoming": "music_table_select.wav",
                "reduceMotion": {"durationSec": 0.16, "mode": "alpha_crossfade"},
            },
            "table_select_to_title": {
                "durationSec": 0.26, "easing": "easeOutCubic",
                "outgoing": {"offsetXPt": [0.0, 52.0], "alpha": [1.0, 0.0]},
                "incoming": {"offsetXPt": [-52.0, 0.0], "alpha": [0.0, 1.0]},
                "neonWipe": {"sprite": "fx_comet_trail", "t0": 0.02, "t1": 0.24, "normX": [-0.05, 1.05], "alpha": 0.48, "additive": True},
                "sound": "sfx_back_close.wav",
                "musicCrossfadeSec": 0.45,
                "musicIncoming": "music_menu_theme.wav",
                "reduceMotion": {"durationSec": 0.16, "mode": "alpha_crossfade"},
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
                        "pinballAsset": "export/anim_pinball_spin.png",
                        "pinballSizePt": 72.0,
                        "continuousSpinDegPerSec": 360.0,
                        "seamAuraSprite": "fx_bloom_orb",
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
                        "Fade out spinner/label (0.12 s), open curtains back onto caller screen (0.28 s), and "
                        "show table_select_error (when launched from Table Select) or dialog_error (when launched from Title/Game Over)."
                    ),
                },
                "phases": [
                    {"name": "button_actuate", "t0": 0.00, "t1": 0.14, "buttonState": "pressed",
                     "ringFx": {"sprite": "fx_neon_ring", "scale": [0.45, 1.85], "alpha": [0.95, 0.0], "easing": "easeOutExpo", "additive": True},
                     "sound": "sfx_play_start.wav", "voice": "vo_play_ball"},
                    {"name": "card_punch_bloom", "t0": 0.08, "t1": 0.48, "easing": "easeOutBack",
                     "heroCardScale": [1.00, 1.15], "themeBloomAlpha": [0.35, 0.80], "chromeFadeAlpha": [1.0, 0.0]},
                    {"name": "curtain_close_and_seam_flare", "t0": 0.14, "t1": 0.50, "easing": "easeInOutCubic",
                     "leftWingNormX": [-0.55, 0.00], "rightWingNormX": [1.05, 0.50],
                     "sound": "sfx_transition_wings_close.wav",
                     "seamImpactAtSec": 0.48,
                     "seamFx": [
                         {"sprite": "fx_glint_flare", "durSec": 0.34, "scale": [0.4, 1.55, 0.0], "alpha": [0.85, 0.0], "additive": True},
                         {"sprite": "fx_spark_burst", "durSec": 0.36, "scale": [0.4, 1.25], "alpha": [0.72, 0.0], "additive": True},
                     ]},
                    {"name": "async_load_hold_loop", "minHoldSec": 0.28, "showLabelAfterSec": 0.35, "minLabelVisibleSec": 0.40,
                     "spinnerAsset": "export/anim_pinball_spin.png", "continuousSpinDegPerSec": 360.0,
                     "loopSound": "sfx_loading_spin.wav"},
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
                "durationSec": 0.20, "easing": "easeOutBack",
                "veilAlpha": [0.0, 0.72], "scale": [0.92, 1.00], "alpha": [0.0, 1.0],
                "edgeFlare": {"sprite": "fx_glint_flare", "t0": 0.08, "durSec": 0.24, "normPos": [0.50, 0.14], "additive": True},
                "sound": "sfx_pause_open.wav",
                "reduceMotion": {"durationSec": 0.12, "mode": "alpha_fade"},
            },
            "dialog_close": {
                "durationSec": 0.14, "easing": "easeInCubic",
                "veilAlpha": [0.72, 0.0], "scale": [1.00, 0.94], "alpha": [1.0, 0.0],
                "sound": "sfx_back_close.wav",
                "reduceMotion": {"durationSec": 0.10, "mode": "alpha_fade"},
            },
            "tab_switch": {
                "durationSec": 0.18, "easing": "easeOutCubic",
                "contentSlideXPt": [18.0, 0.0], "contentAlpha": [0.0, 1.0],
                "tabHighlightGlow": {"sprite": "fx_glint_flare", "durSec": 0.20, "scale": [0.2, 0.7, 0.0], "additive": True},
                "sound": "sfx_page_turn.wav",
                "reduceMotion": {"durationSec": 0.10, "mode": "alpha_crossfade"},
            },
            "pause_enter": {
                "durationSec": 0.20, "easing": "easeOutBack",
                "veilAlpha": [0.0, 0.69], "cabinetScale": [0.95, 1.00], "cabinetAlpha": [0.0, 1.0],
                "sound": "sfx_pause_open.wav",
                "reduceMotion": {"durationSec": 0.12, "mode": "alpha_fade"},
            },
            "pause_exit": {
                "durationSec": 0.16, "easing": "easeInCubic",
                "veilAlpha": [0.69, 0.0], "cabinetScale": [1.00, 0.95], "cabinetAlpha": [1.0, 0.0],
                "sound": "sfx_pause_resume.wav",
                "reduceMotion": {"durationSec": 0.10, "mode": "alpha_fade"},
            },
            "dialog_error_open": {
                "durationSec": 0.20, "easing": "easeOutBack",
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
            "springDamping": 32.0,
            "easingWash": "easeInOutSine",
            "cardDepthCurve": {
                "heroScale": 1.00, "heroPunchScale": 1.02, "heroBrightness": 1.00, "heroOpacity": 1.00,
                "flankScale": 0.80, "flankBrightness": 0.58, "flankOpacity": 1.00,
                "flankDepthShadeHex": "#0A0E22", "flankDropShadow": True,
                "cardArtParallax": 0.18,
            },
            "themeHaloWash": {
                "sprite": "fx_bloom_orb",
                "crossfadeSec": 0.36,
                "radiusFracOfCanvasW": 0.52,
                "baseAlpha": 0.48,
                "pulseRange": [0.42, 0.56],
                "pulseHz": 0.45,
                "additive": True,
                "perTablePaletteRef": "tableThemes.<tableId>.ambientWashRgb",
            },
            "pinballFlourish": {
                "pinballAsset": "export/anim_pinball_spin.png",
                "cometSprite": "fx_comet_trail",
                "durSec": 0.34, "easing": "easeOutCubic",
                "arcOverMetaBar": True,
                "continuousSpinDegPerSec": 540.0,
            },
            "pipGlint": {"sprite": "fx_glint_flare", "durSec": 0.28, "scale": [0.25, 0.85, 0.0], "additive": True},
            "sound": "sfx_table_switch.wav",
            "voiceByTable": {
                "flight_academy": "vo_table_flight_academy",
                "abyss_carnival": "vo_table_abyss_carnival",
                "molten_sugar_kingdom": "vo_table_molten_sugar_kingdom",
                "neon_monster_jam": "vo_table_voltage_fang_festival",
            },
            "reduceMotion": {"stepDurationSec": 0.16, "mode": "crossfade_card_and_wash", "pinballFlourish": False},
        },
        "control_feedback": {
            "focus_hover": {
                "cornersAsset": "export/anim_focus_corners.png",
                "glideDurationSec": 0.14, "glideEasing": "easeOutCubic",
                "breathAlphaRange": [0.85, 1.00], "breathHz": 0.80,
                "desktopFocusMarker": {
                    "asset": "export/anim_pinball_spin.png",
                    "sizePt": [20.0, 20.0],
                    "offsetLeftPt": -26.0,
                    "orbitalBobAmpPt": 2.2,
                    "orbitalBobHz": 1.20,
                    "continuousSpinDegPerSec": 180.0,
                    "glintSprite": "fx_glint_flare",
                    "glintIntervalSec": 2.4,
                },
                "sound": "sfx_focus_move.wav",
                "reduceMotion": {"glideDurationSec": 0.0, "orbitalBobAmpPt": 0.0, "breathHz": 0.0},
            },
            "button_press": {
                "durationSec": 0.14, "easing": "easeOutCubic",
                "squashScale": [1.00, 0.955, 1.00],
                "ringFx": {"sprite": "fx_neon_ring", "durSec": 0.22, "scale": [0.40, 1.30], "alpha": [0.80, 0.0], "easing": "easeOutExpo", "additive": True},
                "sound": "sfx_button_confirm.wav",
                "soundDisabled": "sfx_disabled_bump.wav",
                "reduceMotion": {"squashScale": [1.00, 0.985, 1.00], "ringFxEnabled": False},
            },
            "danger_armed_pulse": {
                "stateAsset": "export/btn_danger_confirm.png",
                "pulseHz": 1.50,
                "easing": "easeInOutSine",
                "glowColorRgb": [255, 140, 32],
                "glowAlphaRange": [0.30, 0.85],
                "soundOnArm": "sfx_warning_arm.wav",
                "soundOnConfirmReset": "sfx_reset_confirmed.wav",
                "reduceMotion": {"pulseHz": 0.0, "steadyGlowAlpha": 0.65},
            },
            "toggle_switch": {
                "slideDurationSec": 0.14, "easing": "easeOutBack",
                "sparkFx": {"sprite": "fx_spark_burst", "durSec": 0.20, "scale": [0.18, 0.55], "alpha": [0.90, 0.0], "additive": True},
                "soundOn": "sfx_toggle_on.wav", "soundOff": "sfx_toggle_off.wav",
                "reduceMotion": {"slideDurationSec": 0.08, "sparkFxEnabled": False},
            },
            "volume_slider": {
                "lampFlareSec": 0.16, "easing": "easeOutCubic",
                "trailGlowSprite": "fx_bloom_orb", "trailAlpha": [0.75, 0.0], "additive": True,
                "sound": "sfx_volume_step.wav",
                "pitchScaleRange": [0.88, 1.16],
                "reduceMotion": {"lampFlareSec": 0.06, "trailGlowEnabled": False},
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
                "soundTriggers": [
                    {"t": 0.00, "sound": "sfx_new_high_score.wav", "gain": 0.95},
                    {"t": 0.30, "sound": "sfx_initials_step.wav", "repeatEverySec": 0.085, "untilSec": 1.58, "gain": 0.30},
                    {"t": 1.65, "sound": "sfx_initials_lock.wav", "gain": 0.88},
                ],
                "voiceTriggers": [
                    {"t": 0.18, "voice": "vo_new_high_score"},
                ],
                "starburst": {
                    "asset": "export/anim_celebration_burst.png",
                    "t0": 0.12, "t1": 0.56, "easing": "easeOutBack",
                    "scale": [0.20, 1.00], "alpha": [0.0, 0.95], "continuousRotationDegPerSec": 18.0,
                },
                "scoreCountUp": {
                    "t0": 0.22, "t1": 1.65, "easing": "easeOutQuart",
                    "milestonePopScale": [1.00, 1.09, 1.00],
                    "finalPunchAtSec": 1.65, "finalPunchScale": [1.00, 1.18, 1.00], "finalPunchDurSec": 0.24,
                    "finalGlint": {"sprite": "fx_glint_flare", "scale": [0.3, 1.4, 0.0], "durSec": 0.40, "additive": True},
                },
                "confettiWaves": [
                    {"t": 0.34, "sprite": "fx_confetti_spritz", "durSec": 1.45, "gravityPtPerSec2": 110.0, "additive": True},
                    {"t": 0.96, "sprite": "fx_spark_burst",     "durSec": 1.25, "gravityPtPerSec2": 65.0,  "additive": True},
                    {"t": 1.65, "sprite": "fx_confetti_spritz", "durSec": 1.30, "gravityPtPerSec2": 120.0, "additive": True},
                ],
                "initialsDrumsStagger": {"t0": 0.42, "staggerSec": 0.06, "durSec": 0.26, "okStartSec": 0.62, "okCompleteSec": 0.88, "easing": "easeOutBack", "offsetYPt": [26.0, 0.0]},
                "reduceMotion": {"starburstAngleDeg": 0.0, "confettiEnabled": False, "scoreInstant": True, "fadeSec": 0.20, "inputGuardSec": 0.30},
            },
            "game_over_rank": {
                "durationSec": 2.50,
                "inputGuardSec": 1.12,
                "appliesTo": ["flight_academy"],
                "rankFreeVariantAppliesTo": ["abyss_carnival", "molten_sugar_kingdom", "neon_monster_jam"],
                "soundTriggers": [
                    {"t": 0.00, "sound": "sfx_game_over_curtain.wav", "gain": 0.85},
                    {"t": 0.72, "sound": "sfx_page_turn.wav", "gain": 0.45},
                    {"t": 1.55, "sound": "sfx_rank_up.wav", "gain": 0.90, "condition": "newRankAchieved"},
                ],
                "voiceTriggers": [
                    {"t": 0.05, "voice": "vo_game_over"},
                    {"t": 1.55, "voice": "vo_rank_up", "condition": "newRankAchieved", "queueAfterCurrentVoice": True},
                ],
                "scoreCountUp": {"t0": 0.12, "t1": 0.72, "easing": "easeOutQuart"},
                "medalDrop": {
                    "asset": "export/rank_medals.png",
                    "t0": 0.36, "t1": 0.72, "easing": "easeOutBack",
                    "offsetYPt": [-72.0, 0.0], "scale": [1.42, 1.00], "alpha": [0.0, 1.0],
                    "touchdownAtSec": 0.66,
                    "touchdownRing": {"sprite": "fx_neon_ring", "durSec": 0.42, "scale": [0.45, 1.65], "alpha": [0.95, 0.0], "additive": True},
                },
                "metallicGlintSweep": {
                    "t0": 0.78, "t1": 1.34, "easing": "easeInOutSine",
                    "sprite": "fx_glint_flare", "normPathInMedal": [[0.18, 0.82], [0.82, 0.18]],
                    "scale": [0.25, 0.95, 0.0], "additive": True,
                },
                "buttonsStagger": {
                    "order": ["btn_play_again", "btn_high_scores", "btn_tables", "btn_main_menu"],
                    "startSec": 0.70, "staggerSec": 0.055, "durSec": 0.24, "allCompleteSec": 1.105,
                    "easing": "easeOutBack", "offsetYPt": [22.0, 0.0], "alpha": [0.0, 1.0],
                },
                "reduceMotion": {"medalDropOffsetY": 0.0, "glintEnabled": False, "fadeSec": 0.20, "inputGuardSec": 0.30},
            },
        },
        "hud_animations": {
            "appliesToAllTables": ["flight_academy", "abyss_carnival", "molten_sugar_kingdom", "neon_monster_jam"],
            "scoreAwardPop": {
                "standardHit": {"minPoints": 1, "scalePeak": 1.07, "durSec": 0.12, "easing": "easeOutCubic"},
                "bigAward": {"minPoints": 100000, "scalePeak": 1.17, "durSec": 0.24, "easing": "easeOutBack",
                             "glowSprite": "fx_bloom_orb", "glowAlpha": [0.55, 0.0], "additive": True},
                "jackpotAward": {"minPoints": 1000000, "scalePeak": 1.26, "durSec": 0.36, "easing": "easeOutBack",
                                 "rollDurationSec": 0.45, "sparkSprite": "fx_spark_burst", "additive": True},
            },
            "twoLineCalloutBanner": {
                "description": (
                    "Prevents long callouts (e.g. 'KRAKEN BELL SUPER BONUS / 5,000,000' or 'ABYSS CARNIVAL / PRESS LAUNCH TO DIVE') "
                    "from ever crushing into tiny unreadable single-line text or crossing the ~63% wide-panel ornamental divider."
                ),
                "splitThresholdChars": 16,
                "maxCharsPerLine": 24,
                "line1": {"role": "eventTitle", "font": "arcade_cyan", "minCapPt": 8.5, "colorRef": "tableThemes.<tableId>.accentRgb"},
                "line2": {
                    "role": "valueOrGoal",
                    "font": "arcade_cyan",
                    "numericOnlyFont": "score_gold",
                    "numericOnlyRegex": "^[0-9,:+X ]+$",
                    "minCapPt": 8.5,
                    "colorRgb": [255, 232, 128],
                    "note": "Always uses full ASCII 32..95 arcade_cyan tinted warm gold so text prompts (PRESS LAUNCH TO DIVE, SHOOT AGAIN, BONUS LOST, READY TO LAUNCH) render every letter cleanly; switches to score_gold ONLY when the entire line contains pure numeric score characters.",
                },
                "enter": {"durSec": 0.22, "easing": "easeOutBack", "offsetXPt": [38.0, 0.0], "scale": [1.10, 1.00], "alpha": [0.0, 1.0]},
                "holdSec": 1.65,
                "exit": {"durSec": 0.18, "easing": "easeInCubic", "offsetXPt": [0.0, -28.0], "alpha": [1.0, 0.0]},
                "marqueeScrollIfLineExceeds24Chars": {"speedPtPerSec": 48.0, "pauseStartSec": 0.40},
                "reduceMotion": {"enterMode": "alpha_fade_0.14s", "scale": 1.00, "offsetXPt": 0.0},
            },
            "marqueeTopArchBulbChase": {
                "asset": "export/anim_bulb_glow.png",
                "smoothCrossfade120Hz": True,
                "states": {
                    "idle": {"hz": 1.0, "pattern": "warm_wave"},
                    "mode_start": {"hz": 1.8, "pattern": "chase_clockwise"},
                    "multiball_start": {"hz": 2.2, "pattern": "alternating_theater_chase", "colorRef": "tableThemes.<tableId>"},
                    "jackpot": {"hz": 2.2, "pattern": "outward_burst_chase", "durSec": 1.60},
                },
                "reduceMotion": {"hz": 0.0, "steadyFrame": 1, "alpha": 0.70},
            },
            "jewelStripWave": {
                "asset": "export/hud_jewels.png",
                "triggers": ["mode_complete", "extra_ball", "skill_shot", "combo", "bonus"],
                "stepSec": 0.065, "holdSec": 0.22, "scalePop": [1.00, 1.24, 1.00], "easing": "easeOutBack",
            },
            "neonTubeRimPulse": {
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
            "reduceMotion": {"seconds": 0.22, "mode": "alpha_fade"},
            "tracks": [
                {"target": "backdrop", "prop": "alpha", "keys": [[0.0, 0.0], [0.40, 1.0]], "easing": "easeOutCubic"},
                {"target": "title_logo", "prop": "offsetYPt", "keys": [[0.14, -52.0], [0.72, 0.0]], "easing": "easeOutBack"},
                {"target": "title_logo", "prop": "scale", "keys": [[0.14, 0.84], [0.72, 1.00]], "easing": "easeOutBack"},
                {"fx": "fx_comet_trail", "sheet": "export/menu_fx.png", "t": 0.30, "seconds": 0.62, "additive": True,
                 "pathNormInLogo": [[0.02, 0.80], [0.50, 0.30], [0.98, 0.16]], "pinballAsset": "export/anim_pinball_spin.png"},
                {"fx": "fx_spark_burst", "sheet": "export/menu_fx.png", "t": 0.62, "seconds": 0.48, "scale": [0.35, 1.35], "alpha": [0.95, 0.0], "additive": True},
                {"fx": "fx_glint_flare", "sheet": "export/menu_fx.png", "t": 0.62, "seconds": 0.42, "scale": [0.25, 1.15], "alpha": [1.0, 0.0], "additive": True},
                {"target": "title_logo_sheen", "prop": "normX", "keys": [[0.56, -0.35], [1.36, 1.35]], "easing": "easeInOutSine"},
                {"target": "buttons_stagger", "prop": "offsetYPt", "start": 0.86, "stagger": 0.065, "dur": 0.34, "from": 24.0, "to": 0.0, "easing": "easeOutBack"},
                {"sound": "sfx_title_intro.wav", "t": 0.00},
                {"voice": "vo_multiball_academy", "t": 0.45},
                {"sound": "sfx_page_turn.wav", "t": 0.62},
                {"sound": "sfx_focus_move.wav", "t": 0.92},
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
                {"fx": "fx_bloom_orb", "sheet": "export/menu_fx.png", "t": 0.0, "seconds": 6.0, "alphaWave": [0.14, 0.30, 0.33], "additive": True},
                {"target": "title_logo_sheen", "prop": "normX", "keys": [[4.60, -0.35], [5.45, 1.35]], "easing": "easeInOutSine"},
            ],
        },
        {
            "id": "menu_table_select_switch",
            "trigger": "table_select_switch",
            "seconds": 0.38,
            "loop": False,
            "priority": 6,
            "maxFlashHz": 1.5,
            "reduceMotion": {"seconds": 0.16, "mode": "crossfade"},
            "tracks": [
                {"target": "carousel_cards", "prop": "slotPosition", "keys": [[0.0, 0.0], [0.38, 1.0]], "easing": "easeOutBack"},
                {"target": "theme_ambient_wash", "prop": "colorRgb", "keys": [[0.0, "prevTableTheme"], [0.36, "nextTableTheme"]], "easing": "easeInOutSine"},
                {"fx": "fx_comet_trail", "sheet": "export/menu_fx.png", "t": 0.02, "seconds": 0.32, "additive": True, "pinballAsset": "export/anim_pinball_spin.png"},
                {"fx": "fx_glint_flare", "sheet": "export/menu_fx.png", "t": 0.18, "seconds": 0.22, "scale": [0.25, 0.85], "alpha": [1.0, 0.0], "additive": True},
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
                {"fx": "fx_neon_ring", "sheet": "export/menu_fx.png", "t": 0.00, "seconds": 0.28, "scale": [0.45, 1.85], "alpha": [0.95, 0.0], "additive": True},
                {"target": "card_hero", "prop": "scale", "keys": [[0.10, 1.00], [0.56, 1.15]], "easing": "easeOutBack"},
                {"target": "curtain_left", "prop": "normX", "keys": [[0.44, -0.55], [0.80, 0.00], [1.06, 0.00], [1.50, -0.56]], "easing": "easeInOutCubic"},
                {"target": "curtain_right", "prop": "normX", "keys": [[0.44, 1.05], [0.80, 0.50], [1.06, 0.50], [1.50, 1.06]], "easing": "easeInOutCubic"},
                {"fx": "fx_glint_flare", "sheet": "export/menu_fx.png", "t": 0.74, "seconds": 0.34, "scale": [0.40, 2.20], "alpha": [1.0, 0.0], "additive": True},
                {"fx": "fx_spark_burst", "sheet": "export/menu_fx.png", "t": 0.74, "seconds": 0.36, "scale": [0.50, 1.60], "alpha": [0.95, 0.0], "additive": True},
                {"sound": "sfx_play_start.wav", "t": 0.00},
                {"voice": "vo_play_ball", "t": 0.05},
                {"sound": "sfx_transition_wings_close.wav", "t": 0.44},
                {"loopSound": "sfx_loading_spin.wav", "t": 0.80, "stopAtSec": 1.06},
                {"sound": "sfx_transition_wings_open.wav", "t": 1.06},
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
                {"target": "celebration_burst", "prop": "angleDeg", "keys": [[0.12, 0.0], [3.00, 51.8]], "easing": "linear"},
                {"target": "score_value", "prop": "rollFraction", "keys": [[0.22, 0.0], [1.65, 1.0]], "easing": "easeOutQuart"},
                {"fx": "fx_confetti_spritz", "sheet": "export/menu_fx.png", "t": 0.34, "seconds": 1.45, "additive": True},
                {"fx": "fx_spark_burst", "sheet": "export/menu_fx.png", "t": 0.96, "seconds": 1.25, "additive": True},
                {"fx": "fx_confetti_spritz", "sheet": "export/menu_fx.png", "t": 1.65, "seconds": 1.30, "additive": True},
                {"fx": "fx_glint_flare", "sheet": "export/menu_fx.png", "t": 1.65, "seconds": 0.40, "scale": [0.3, 1.4], "alpha": [1.0, 0.0], "additive": True},
                {"sound": "sfx_new_high_score.wav", "t": 0.00},
                {"voice": "vo_new_high_score", "t": 0.18},
                {"sound": "sfx_initials_lock.wav", "t": 1.65},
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
                {"target": "rank_medal", "prop": "offsetYPt", "keys": [[0.36, -72.0], [0.72, 0.0]], "easing": "easeOutBack"},
                {"target": "rank_medal", "prop": "scale", "keys": [[0.36, 1.42], [0.72, 1.00]], "easing": "easeOutBack"},
                {"fx": "fx_neon_ring", "sheet": "export/menu_fx.png", "t": 0.66, "seconds": 0.42, "scale": [0.45, 1.65], "alpha": [0.95, 0.0], "additive": True},
                {"fx": "fx_glint_flare", "sheet": "export/menu_fx.png", "t": 0.78, "seconds": 0.56, "scale": [0.25, 0.95], "alpha": [1.0, 0.0], "additive": True},
                {"target": "buttons_stagger", "prop": "offsetYPt", "start": 0.70, "stagger": 0.055, "dur": 0.24, "from": 22.0, "to": 0.0, "easing": "easeOutBack"},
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
    item previously decided in C++ (`decided_in_code.md`) plus the 5:02 PM wide-panel divider rule."""

    hud_behavior: dict[str, Any] = {
        "schemaVersion": "2.6",
        "policyVersion": "2.6",
        "overlapPolicyFile": "show_overlap_policy.json",
        "playfieldPopupsEnabled": False,
        "giDefaults": {
            "defaultBaseLevels": {
                "attract": 0.38,
                "ball_at_plunger": 0.36,
                "normal_play": 0.40,
                "mode_active": 0.46,
                "multiball_active": 0.52,
                "wizard_active": 0.58,
                "tilt_locked": 0.08,
                "game_over": 0.22,
            },
            "compositeFormula": {
                "blendRule": "blend = clamp(gi * giMask, 0.0, 1.0); baseRGB = lerp(backgroundRGB, backgroundLitRGB, blend); if (gi < 0.35) baseRGB *= (0.42 + 0.58 * (gi / 0.35));",
                "raveTint": "Optional show color tint uses physical surface-reflectance weighting so deep black/basalt rock never washes milky gray-green: pfLum = dot(baseRGB/255, [0.299, 0.587, 0.114]); surfW = clamp((pfLum - 0.028) / 0.24, 0.03, 1.0); baseRGB += (0.26 * max(0.30, gi)) * giMask * surfW * tintColor (clamped 0..255).",
            },
        },
        "pauseBehavior": {
            "policy": "freeze_all_shows_and_queue",
            "description": (
                "When the player pauses mid-game, every running show clock, lamp/GI/flasher envelope, "
                "playfield FX timer, and HUD queue/takeover timer freezes in place without dropping messages; "
                "resuming restores exact timestamps. Leaving to Table Select, Main Menu, or Restart clears all "
                "active shows, lamp overrides, and HUD queues immediately."
            ),
        },
        "priorityMatchingRule": {
            "policy": "exact_event_beats_wildcard",
            "description": (
                "An exact event match (e.g. 'mystery:lit' in Tier 5, 'combo:grand' in Tier 8, 'jackpot:super' / "
                "'mode_start:wizard' in Tier 9) ALWAYS takes precedence over a prefix wildcard match."
            ),
        },
        "ledStatusBoardRole": (
            "Per show_overlap_policy.json v2.6, playfield scoring/banner popups are DISABLED. "
            "The LED Status Board (both 3-window Wide Panel and 2-bay Portrait Strip) is the sole home of ALL "
            "live scoring, awards, modes, jackpots, multiballs, warnings, and 120 Hz DMD-style graphics."
        ),
        "baselineStatusDisplay": {
            "enabled": True,
            "description": (
                "Between timed HUD messages (whenever an attraction mode, timed hurry-up, or multiball is running), "
                "Wide Panel Window 3 and Portrait Strip Right Bay render a live persistent status readout so the player "
                "always sees active mode, time left, live falling hurry-up value (e.g. Prism Surge {hurry_value}), "
                "and what to shoot."
            ),
            "widePanelLines": {
                "modeActive": ["{mode} {seconds}S", "{mode_goal}"],
                "hurryUpActive": ["{mode} {seconds}S", "VALUE {hurry_value}"],
                "multiballActive": ["{multiball_name} {balls}B", "{mode_goal}"],
                "wizardActive": ["{wizard_name} {seconds}S", "{mode_goal}"],
            },
            "portraitStripRightBay": {
                "modeActive": "{mode_short} {seconds}S",
                "hurryUpActive": "{hurry_value_short}",
                "multiballActive": "{balls}B {multiball_short}",
                "wizardActive": "FINL {seconds}S",
            },
        },
        "baselineStatusPriority": {
            "note": "Canonical priority order when multiple persistent table states are active simultaneously between timed callout shows (highest wins on wide panel Window 3 and portrait strip Right Bay).",
            "order": [
                "wizardActive",
                "multiballActive",
                "timedFeatureOrHurryUpActive",
                "modeOrBatchOrBandProgressActive",
                "risingObstacleActive",
                "idleTableTelemetry",
            ],
            "tableSpecificResolution": {
                "abyss_carnival": ["wizardActive", "multiballActive", "hurryUpActive", "modeActive", "risingSpireActive", "idleTableTelemetry"],
                "molten_sugar_kingdom": ["wizardActive", "multiballActive", "overboilActive", "batchActive", "risingAnvilActive", "idleTableTelemetry"],
                "neon_monster_jam": ["wizardActive", "multiballActive", "hypeDuelActive", "bandProgressActive", "risingPyroActive", "idleTableTelemetry"],
                "flight_academy": ["multiballActive", "missionActive", "hurryUpActive", "idleTableTelemetry"],
            },
        },
        "phoneStripActionHintRule": {
            "description": (
                "On portrait phones, every Tier 7-11 takeover uses an even 50/50 2-phase split where Phase 2 (>= 0.80 s) "
                "displays the actionable shot or goal instruction (stripSubtitle, distinct from stripTitle), and every "
                "Tier 5-6 single-phase banner puts the concise target or award in stripBadge (<= 9 chars) so phone "
                "players are never left guessing what to shoot."
            ),
            "portraitStripBadgeFallbackRule": (
                "Every Tier 5+ banner/takeover supplies a non-empty stripBadge (<= 9 chars) that ALWAYS replaces the "
                "ball/multiplier readout in the narrow Right Bay during the callout; if a callout omits stripBadge, "
                "fall back to its condensed stripSubtitle instead of leaving stale ball status during warnings or drains."
            ),
        },
        "contrastRule": {
            "minTitleContrastRatio": 12.0,
            "minSubtitleContrastRatio": 10.0,
            "backdropFill": "#030610D9",
            "titleCoreColor": "#FFFDF5",
            "subtitleCoreColor": "#FFF4A6",
            "tickerCoreColor": "#D6FCFF",
            "neverSameHueFillBehindText": True,
            "note": (
                "NEVER tint a text bay with a bright fill of the same hue as the title text. Every active LED glass "
                "bay renders a deep obsidian LED-matrix backdrop (#030610 at 85% alpha) with faint scanlines and a vivid "
                "colored PERIMETER NEON RIM; crisp #FFFDF5 / #FFF4A6 / #D6FCFF letter cores sit over the obsidian glass "
                "with a dark drop-stroke and colored outer neon halo, guaranteeing >= 12:1 contrast on both wide panels and phone strips."
            ),
        },
        "scoreCountUp": {
            "enabled": True,
            "easing": "easeOutQuart",
            "numberFormat": "comma_grouped",
            "applyFormattingToPlainFallbackAndGameOver": True,
            "tiers": [
                {"maxDelta": 99999,   "durationSec": 0.18, "scalePeak": 1.07},
                {"maxDelta": 999999,  "durationSec": 0.34, "scalePeak": 1.17},
                {"maxDelta": None,    "durationSec": 0.52, "scalePeak": 1.26},
            ],
            "reduceMotion": {"instant": True, "scalePeak": 1.00},
        },
        "maxCharsPerLine": {
            "widePanelTitle": 20,
            "widePanelSubtitle": 20,
            "widePanelReadoutMaxChars": 14,
            "duoInnerWidePanelReadoutMaxChars": 14,
            "portraitStripTitle": 16,
            "portraitStripSubtitle": 18,
            "portraitStripBadge": 9,
        },
        "textOverflowRule": {
            "policy": "horizontal_scale_then_marquee",
            "minHorizontalScale": 0.84,
            "marqueeSpeedPtPerSec": 48.0,
            "marqueeHoldStartSec": 0.35,
        },
        "phoneStripScoreVisibilityRule": {
            "minStripGlyphHeightPt": 10.0,
            "stripSingleLinePerBayOnly": True,
            "maxSingleStripTakeoverSec": 1.8,
            "maxContinuousScoreHiddenSec": 3.6,
            "scoreRevealBreatherSec": 1.2,
            "overflowBehavior": "defer_next_takeover_until_breather_complete",
            "tier5to6PhaseMode": "single_phase_only",
            "tier7to11PhaseMode": "even_50_50_two_phase_split",
            "tier7to11MinPhaseSec": 0.80,
            "description": (
                "Portrait phone strips NEVER stack two tiny lines inside one bay. Both Left Bay and Right Bay render "
                "single-line >= 10.0 pt caps at all times. Tiers 5-6 (strip_banner, 1.1-1.4 s) are strictly single-phase "
                "(Left Bay = stripTitle, Right Bay = stripBadge — zero brief second phrases). Tiers 7-11 "
                "(full_board_takeover, 1.6-1.8 s) use an even 50/50 2-phase split (>= 0.80 s per phase). An active "
                "takeover always finishes uninterrupted; any queued takeover that would exceed 3.6 s continuous hidden "
                "score defers until after a mandatory 1.2 s live score breather."
            ),
        },
        "transitions": {
            "wipe_left":     {"enterSec": 0.20, "exitSec": 0.16, "easing": "easeOutCubic"},
            "zoom_slam":     {"enterSec": 0.22, "exitSec": 0.16, "scalePeak": 1.18, "easing": "easeOutBack"},
            "iris_burst":    {"enterSec": 0.24, "exitSec": 0.18, "easing": "easeOutQuart"},
            "vertical_flip": {"enterSec": 0.18, "exitSec": 0.16, "easing": "easeOutCubic"},
            "fade":          {"enterSec": 0.16, "exitSec": 0.14, "easing": "easeOutQuad"},
        },
        "boardModes": {
            "message_bay": {
                "showTiers": [1, 2, 3, 4],
                "replacesScoreOnWidePanel": False,
                "replacesScoreOnPortraitStrip": False,
                "description": "Default mode for tiers 1-4: score stays in Window 1 and Ball/Mult in Window 2 while Window 3 renders crisp high-contrast (#FFFDF5 / #FFF4A6 over #030610 obsidian glass) 2-line callout clear of any divider ornament.",
            },
            "strip_banner": {
                "showTiers": [5, 6],
                "replacesScoreOnWidePanel": False,
                "replacesScoreOnPortraitStrip": True,
                "stripPhaseMode": "single_phase_only",
                "stripHoldSec": [1.1, 1.4],
                "transition": "vertical_flip",
                "description": "Mid-tier callouts (tiers 5-6): wide panel keeps score in Window 1 and lights Window 3 with glowing neon perimeter rim + #030610 obsidian glass + high-contrast 2-line banner. Portrait strip flips Left Bay to single-line >= 10 pt stripTitle and Right Bay to >= 10 pt stripBadge in SINGLE-PHASE mode (no rapid second phrase!) for 1.1-1.4 s, then flips cleanly back to score.",
            },
            "full_board_takeover": {
                "showTiers": [7, 8, 9, 10, 11],
                "replacesScoreOnWidePanel": True,
                "widePanelTakeoverAllWindows": True,
                "widePanelTakeoverHoldSec": [1.6, 2.4],
                "postTakeoverBehavior": {
                    "policy": "return_directly_to_baseline_never_repeat_small",
                    "shortTakeoverExtendRule": (
                        "Whenever a Tier 7-11 show's total duration is <= 2.4 s, widePanelTakeoverHoldSec equals the "
                        "full show duration so the takeover never drops early into a brief sub-second tail."
                    ),
                    "longShowTailRule": (
                        "When a Tier 7-11 show's total duration exceeds the 2.4 s takeover cap (e.g. 2.6-3.5 s "
                        "multiball or wizard start), at t = 2.4 s Window 1 smoothly restores the live score and "
                        "Window 3 returns directly to calm steady baseline live status (active mode/multiball/"
                        "ball-save readout or clean idle glass) — NEVER re-drawing the ended takeover's title and "
                        "subtitle in small letters in Window 3."
                    ),
                },
                "widePanelTakeoverMapping": {
                    "window1TopBay": "GIANT HERO CALLOUT TITLE (~2.2x normal size, 52-62 px on a 960 px canvas, #FFFDF5 core + colored outer neon halo over #030610 obsidian LED matrix + pulsing colored perimeter rim, >= 14:1 contrast).",
                    "window2MiddleBay": "BOLD PAYOFF / ACTION LINE (e.g. '+500,000 ARROWS!', '+3,000,000!', '6 HITS FOR SUPER', 34-42 px tall, #FFF4A6 core over #030610 obsidian glass + glowing rim).",
                    "window3LowerBayUpper": "LIVE ROLLING SCORE in score_gold at each table's canonical widePanelPlacementByTable.<tableId>.line1YNorm so the player watches points count up live during the celebration.",
                    "window3LowerBayLower": "TELEMETRY / GOAL TICKER (e.g. 'BALL 2  3X' or 'BEST 48,925,400') at each table's canonical widePanelPlacementByTable.<tableId>.line2YNorm in crisp #D6FCFF.",
                },
                "replacesScoreOnPortraitStrip": True,
                "stripPhaseMode": "even_50_50_two_phase_split",
                "stripHoldSec": [1.6, 1.8],
                "portraitStripTakeoverMapping": {
                    "leftWideBay": "Deep obsidian LED matrix #030610 + pulsing colored perimeter rim + SINGLE-LINE >= 10.0 pt #FFFDF5 stripTitle (first 50%, >= 0.80 s) flipping cleanly to SINGLE-LINE >= 10.0 pt #FFF4A6 stripSubtitle (second 50%, >= 0.80 s) whenever stripSubtitle adds distinct info.",
                    "rightAccentBay": "Deep obsidian LED matrix #030610 + pulsing rim + SINGLE-LINE >= 10.0 pt #FFF4A6 stripBadge (e.g. '3 BALLS!', '+3.0M!', '6 HITS!', 'COMBO!').",
                },
                "transitions": ["zoom_slam", "wipe_left", "iris_burst"],
                "supportsBoardFxOverlay": True,
                "ledPerimeterRimPulse": True,
                "minStripCapPt": 10.0,
                "description": "Showstopper LED Status Board takeover (tiers 7-11: multiball start, jackpots, super jackpots, rising obstacle climax, grand combos, extra ball, mode complete, wizard mode, tilt, game over). ALL THREE windows of the tall wide panel transform for 1.6-2.4 s and BOTH bays of the portrait phone strip transform in single-line >= 10 pt EVEN 50/50 2-phase mode (0.80-0.90 s per phase) for 1.6-1.8 s, then wipe cleanly back to normal score layout.",
            },
        },
        "messageQueue": {
            "policyFile": "show_overlap_policy.json",
            "arbitration": "priority_queue_aligned_with_show_overlap_policy",
            "priorityMatchingRule": "exact_event_beats_wildcard",
            "maxQueueDepth": 3,
            "stripMaxQueueDepth": 2,
            "protectedQueueEvents": ["bonus"],
            "queueOverflowRule": "drop_lowest_tier_then_oldest_preserving_protected",
            "sameTierReplacementRule": (
                "When an incoming event has the same tier >= 7 as the currently displaying HUD takeover "
                "(for example, two jackpots in a row): if the active takeover has already displayed for at least "
                "minHoldBeforeInterruptSec (0.45 s), the fresh equal-tier event immediately replaces it with a fresh "
                "enter transition; if displayed for < 0.45 s, it enters the front of the queue and starts cleanly at 0.45 s."
            ),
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
                    "note": "Matches show_overlap_policy.json v2.4 game_over_curtain (11, strictly above tilt; waits for end-of-ball bonus unless tiltLocked), tilt_lockout (10), and grand_ceremony (9).",
                    "events": [
                        "game_over", "tilt",
                        "mode_start:wizard", "mode_start:meltdown", "mode_start:encore_finale",
                        "wizard:end", "wizard:start", "encore:finale",
                        "jackpot:wizard_super", "jackpot:super", "jackpot:kaiju_super",
                        "jackpot:festival_immortal", "jackpot:crown_supernova", "jackpot:band_super",
                    ],
                },
                {
                    "tier": 4, "showPriorityTiers": [8, 7], "boardMode": "full_board_takeover",
                    "durationSec": 2.0, "interruptsUpToTier": 4,
                    "note": "Matches show_overlap_policy.json v2.4 major_event (8) and feature_event (7). End-of-ball bonus (2.2 s, protectedQueueEvents) ALWAYS finishes before shoot_again or game_over begins.",
                    "events": [
                        "multiball_start", "multiball_start:*", "extra_ball", "combo:grand",
                        "bonus:tower_super", "bonus:skyline_detonation", "bonus:golden_temper", "bonus:standing_ovation",
                        "encore:chant", "encore:start", "band:full", "wizard:victory", "wizard:lit",
                        "jackpot", "jackpot:*", "mode_complete", "mode_complete:*",
                        "skill_shot:super", "tower_rise", "up:*", "super_lit:*", "add_ball", "shoot_again",
                        "bonus", "bonus:*", "batch:royal_blend", "band:solo_complete",
                    ],
                },
                {
                    "tier": 3, "showPriorityTiers": [6], "boardMode": "strip_banner",
                    "durationSec": 1.6, "interruptsUpToTier": 3,
                    "note": "Matches show_overlap_policy.json v2.4 mode_and_lock (6). drain is suppressed whenever ballsInPlay > 1 or tiltLocked.",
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
                    "note": "Matches show_overlap_policy.json v2.4 progression_step (5); never interrupts >= tier 3 banners.",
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
            "stateGuards": {
                "multiballDrainSuppression": "When ballsInPlay > 1, draining one ball does NOT trigger the single-ball drain show, message, or dim lights; only losing the final active ball triggers drain.",
                "tiltLockDrainGuard": "While tiltLocked is true, drain keeps GI at tilt_locked (0.08) and all lamps off until the next ball starts or game_over fires.",
                "ballServeCancellation": "The waiting-at-plunger ball show has cancelOnEvents: ['launch', 'tilt', 'game_over'] and never loops after launch.",
            },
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
        "widePanelPlacementByTable": {
            "abyss_carnival": {
                "line1YNorm": 0.566,
                "line2YNorm": 0.680,
                "ornamentalDividerKeepoutYNorm": [0.604, 0.638],
                "hasStatusBulbs": True,
                "statusBulbsYNorm": 0.736,
            },
            "molten_sugar_kingdom": {
                "line1YNorm": 0.578,
                "line2YNorm": 0.687,
                "ornamentalDividerKeepoutYNorm": None,
                "hasStatusBulbs": False,
                "statusBulbsYNorm": None,
            },
            "neon_monster_jam": {
                "line1YNorm": 0.597,
                "line2YNorm": 0.670,
                "ornamentalDividerKeepoutYNorm": None,
                "hasStatusBulbs": True,
                "statusBulbsYNorm": 0.720,
            },
            "flight_academy": {
                "line1YNorm": 0.566,
                "line2YNorm": 0.680,
                "ornamentalDividerKeepoutYNorm": [0.604, 0.638],
                "hasStatusBulbs": True,
                "statusBulbsYNorm": 0.736,
            },
        },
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
            "tier3to4Behavior": "Updates the dedicated status/ticker bay in single-line >= 10.0 pt text for 1.0-1.2 s without covering the live score.",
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
            "idleLowerBayFormat": "BEST {best}",
            "jewelsSource": "first 6 mode or sortie lamps; lit when brightness > 0.5",
        },
        "idleHints": {
            "showAfterIdleAtPlungerSec": 2.0,
            "touch":   {"line1": "HOLD SIDES TO FLIP",   "line2": "HOLD TO LAUNCH"},
            "desktop": {"line1": "Z / FLIP  X . NUDGE",  "line2": "HOLD SPACE TO LAUNCH"},
        },
        "typeStyles": {
            "scoreGoldRgb":    [255, 232, 128],
            "headlineCyanRgb": [155, 246, 255],
            "alertMagentaRgb": [255, 165, 230],
            "positiveLimeRgb": [155, 255, 170],
            "warningAmberRgb": [255, 200, 105],
            "dropShadow": {"offsetPx": [2, 3], "alpha": 0.78},
            "additiveGlowAlpha": 0.24,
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
            "fromInterruptedGraceSec": 0.60,
            "fromInterruptedGraceCue": "subtle READY ring glow on ball position so player tracks ball immediately",
            "musicRestoreSec": 0.18,
        },
        "game_over": {
            "drainBeatSec": 0.60,
            "topNPerTable": 5,
            "initialsEnabledOnAllTables": True,
            "initialsInputGuardSec": 0.90,
            "gameOverInputGuardSec": 1.12,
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
                 "autoTabSec": 4.0, "tables": ["flight_academy", "abyss_carnival", "molten_sugar_kingdom", "neon_monster_jam"]},
                {"t0": 16.0, "t1": 24.0, "mode": "featured_table_spotlight",
                 "usesAmbientShow": "title_ambient"},
            ],
            "reduceMotion": {"lampChaseMaxHz": 0.0, "giSteady": 0.38, "fadeOnly": True},
        },
    }

    haptics: dict[str, Any] = {
        "schemaVersion": "1.0",
        "platforms": ["iphone_only"],
        "disabledOn": ["ipad", "macos", "linux"],
        "respectSettingsKey": "settings.hapticsEnabled",
        "engine": "CoreHaptics_CHHapticPattern_with_UIImpact_fallback",
        "events": {
            "flip:left":         {"style": "rigid",     "intensity": 0.55, "sharpness": 0.85, "cooldownMs": 20},
            "flip:right":        {"style": "rigid",     "intensity": 0.55, "sharpness": 0.85, "cooldownMs": 20},
            "bumper":            {"style": "medium",    "intensity": 0.70, "sharpness": 0.75, "cooldownMs": 35},
            "slingshot":         {"style": "medium",    "intensity": 0.65, "sharpness": 0.80, "cooldownMs": 35},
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
        "voicePriorityScale": {
            "scaleRange": [0, 100],
            "note": (
                "ONE unified global priority scale shared across ALL FOUR audio.json files (interface, abyss_carnival, "
                "molten_sugar_kingdom, neon_monster_jam) and ui.json so cross-layer announcer calls never collide or drop wrongly."
            ),
            "tiers": {
                "100_tilt_system": 100,
                "98_new_high_score": 98,
                "97_rank_up": 97,
                "94_game_over": 94,
                "92_wizard_and_finale": 92,
                "90_super_jackpot": 90,
                "88_extra_ball": 88,
                "86_multiball_start": 86,
                "85_jackpot": 85,
                "82_rising_obstacle_and_special_feature": 82,
                "78_play_ball_skill_shot_mode_save": 78,
                "76_table_intro_callout": 76,
                "72_menu_table_browse_name": 72,
                "70_menu_select_table_prompt": 70,
                "68_menu_title_welcome": 68,
            },
            "voiceArbitrationRule": {
                "engineComparison": (
                    "One global rule across all four audio.json files (interface + all three tables): only one announcer "
                    "line speaks at a time; a new line interrupts the current line ONLY when new.priority > current.priority "
                    "(strictly higher). Equal or lower priority lines are dropped (never interrupt)."
                ),
                "menuToGameContinuity": (
                    "Because vo_play_ball (78) > vo_table_intro (76) > vo_table_browse (72) > vo_select_table (70) > "
                    "vo_multiball_academy (68), opening Table Select interrupts the Title welcome cleanly, and Play Ball "
                    "is never cut by a table name."
                ),
                "endOfGameContinuity": (
                    "Because vo_new_high_score (98) > vo_rank_up (97) > vo_game_over (94), New High Score and Rank Up "
                    "cleanly follow/interrupt Game Over at t=1.55 s and are never dropped."
                ),
                "gameOverDedupeRule": (
                    "When a table provides its own vo_game_over (94), the menu layer does not play a second generic vo_game_over."
                ),
                "recentTableSelectDedupSec": 6.0,
                "recentTableSelectDedupNote": (
                    "If the player launched directly from Table Select where vo_table_<slug> spoke within the last 6.0 s, "
                    "skip repeating the identical table-name intro line on Ball 1 start (still speak it on NEW GAME / replay)."
                ),
            },
        },
        "lifecycleAudioSequencing": {
            "note": "Explicit stagger rule so drain and new-game never pile 3-4 SFX onto the exact same frame (t=0.0).",
            "onDrain": "Play sfx_drain alone at t=0.0; suppress post_down mechanical clank on drain; begin bonus tally chime ONLY after drain clears (t >= 0.85 s); trigger ball_serve ONLY after bonus tally completes.",
            "onNewGameStart": "Play sfx_ball_serve alone at t=0.0; raise save post cleanly at t=0.25 s; do not layer an extra chime on t=0.0.",
        },
        "voicePolicy": {
            "singleVoiceChannelOnly": True,
            "priorityScaleRef": "audioMixPolicy.voicePriorityScale",
            "equalOrLowerPriorityDuringActive": "drop",
            "samePriorityInterrupts": False,
            "higherPriorityInterrupts": True,
            "interruptFadeSec": 0.040,
            "recentTableSelectDedupSec": 6.0,
            "gameOverRankUpSequencing": (
                "vo_game_over (priority 94) plays to completion (0.05..1.45 s); if newRankAchieved is true, "
                "sfx_rank_up + vo_rank_up (priority 97) begin cleanly at 1.55 s (strictly above 94, never dropped); "
                "vo_new_high_score (priority 98) sits strictly above both."
            ),
            "nonInterruptingRule": (
                "Matches show_overlap_policy.json voiceArbitrationRule verbatim: only one announcer line speaks at a time; "
                "a new line interrupts ONLY when new.priority > current.priority (strictly higher, 40 ms fade-out); "
                "equal or lower priority lines are dropped."
            ),
        },
    }

    return hud_behavior, moments, haptics, audio_mix_policy


# =============================================================================
# 30 FPS MOTION REFERENCE RENDERER (STRICTLY FROM `ui.json` + `export/` PNGs!)
# =============================================================================

def _additive_paste(dst: Image.Image, src: Image.Image, cx: float, cy: float,
                    scale: float = 1.0, alpha: float = 1.0, angle_deg: float = 0.0,
                    tint_rgb: tuple[int, int, int] | None = None):
    """Paste an RGBA sprite additively onto an RGB/RGBA canvas centered at (cx, cy)."""
    if alpha <= 0.005 or scale <= 0.01:
        return
    im = src
    nw = max(2, int(round(im.width * scale)))
    nh = max(2, int(round(im.height * scale)))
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
    dx0, dy0 = max(0, x0), max(0, y0)
    dx1, dy1 = min(W, x0 + im.width), min(H, y0 + im.height)
    if dx1 <= dx0 or dy1 <= dy0:
        return
    sx0, sy0 = dx0 - x0, dy0 - y0
    sx1, sy1 = sx0 + (dx1 - dx0), sy0 + (dy1 - dy0)

    patch = np.asarray(dst.crop((dx0, dy0, dx1, dy1)), dtype=np.float32)
    patch[..., :3] = np.clip(patch[..., :3] + rgb[sy0:sy1, sx0:sx1], 0.0, 255.0)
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


def render_motion_sequences(ui_doc: dict[str, Any], out_dir: Path, loaded_fonts: dict, helpers: dict,
                            fps: int = 30, only_clip: str | None = None):
    """Render signature 30 fps motion reference sequences + `motion.json` audio manifest.
    When `only_clip` is given (e.g. 'how_to_play_switch'), renders strictly that clip and merges
    its entry cleanly into existing `motion.json` while leaving all other clips untouched."""
    render_glyph_string = helpers["render_glyph_string"]
    center_crop_resize = helpers["center_crop_resize"]

    out_dir.mkdir(parents=True, exist_ok=True)
    W, H = 1280, 960  # Clean 4:3 desktop showcase frame size for ultra-crisp inspection

    # Load shared exported assets
    backdrop = center_crop_resize(Image.open(EXPORT / "title_backdrop.png").convert("RGB"), W, H).convert("RGBA")
    logo_raw = Image.open(EXPORT / "title_logo.png").convert("RGBA")
    sheen_raw = Image.open(EXPORT / "anim_logo_sheen.png").convert("RGBA")
    card_frame = Image.open(EXPORT / "table_card_frame.png").convert("RGBA")
    marquee_bar = Image.open(EXPORT / "marquee_bar.png").convert("RGBA")
    cab_wide = Image.open(EXPORT / "panel_console_wide.png").convert("RGBA")
    burst_raw = Image.open(EXPORT / "anim_celebration_burst.png").convert("RGBA")
    wing_l = Image.open(EXPORT / "anim_transition_wing_left.png").convert("RGBA")
    wing_r = Image.open(EXPORT / "anim_transition_wing_right.png").convert("RGBA")
    bulbs_sheet = Image.open(EXPORT / "anim_bulb_glow.png").convert("RGBA")
    bulb_frames = [bulbs_sheet.crop((i * 128, 0, (i + 1) * 128, 128)) for i in range(3)]
    pb_sheet = Image.open(EXPORT / "anim_pinball_spin.png").convert("RGBA")
    pb_frames = [pb_sheet.crop((i * 192, 0, (i + 1) * 192, 192)) for i in range(4)]
    jewels_sheet = Image.open(EXPORT / "hud_jewels.png").convert("RGBA")
    jewels = [jewels_sheet.crop((i * 128, 0, (i + 1) * 128, 128)) for i in range(5)]
    medals_sheet = Image.open(EXPORT / "rank_medals.png").convert("RGBA")
    medals = [medals_sheet.crop((i * 160, 0, (i + 1) * 160, 160)) for i in range(8)]
    fx_sheet = Image.open(EXPORT / "menu_fx.png").convert("RGBA")
    fx = {
        "comet":    fx_sheet.crop((0,   0,   256, 256)),
        "sparks":   fx_sheet.crop((256, 0,   512, 256)),
        "confetti": fx_sheet.crop((512, 0,   768, 256)),
        "glint":    fx_sheet.crop((0,   256, 256, 512)),
        "ring":     fx_sheet.crop((256, 256, 512, 512)),
        "bloom":    fx_sheet.crop((512, 256, 768, 512)),
    }
    focus_corners = Image.open(EXPORT / "anim_focus_corners.png").convert("RGBA")

    # Helper to render a crisp labeled button from exported button art
    btn_cache: dict[str, Image.Image] = {}
    def get_btn(asset_rel: str, w: int, h: int, label: str, tint=(210, 250, 255), sub: str | None = None, focused: bool = False) -> Image.Image:
        key = f"{asset_rel}|{w}x{h}|{label}|{sub}|{focused}"
        if key in btn_cache:
            return btn_cache[key]
        im = Image.open(HERE / asset_rel).convert("RGBA").resize((w, h), Image.Resampling.LANCZOS)
        if sub:
            g1 = render_glyph_string(loaded_fonts, "arcade_cyan", label, max(12, int(h * 0.25)), max_w=int(w * 0.62), tint_rgb=tint, glow_rgba=(*tint, 80))
            g2 = render_glyph_string(loaded_fonts, "body_ice", sub, max(9, int(h * 0.17)), max_w=int(w * 0.60), tint_rgb=(255, 232, 145))
            im.alpha_composite(g1, ((w - g1.width) // 2, int(h * 0.28)))
            im.alpha_composite(g2, ((w - g2.width) // 2, int(h * 0.56)))
        else:
            g1 = render_glyph_string(loaded_fonts, "arcade_cyan", label, max(12, int(h * 0.38)), max_w=int(w * 0.64), tint_rgb=tint, glow_rgba=(*tint, 80))
            im.alpha_composite(g1, ((w - g1.width) // 2, (h - g1.height) // 2))
        if focused:
            out = Image.new("RGBA", (w + 16, h + 16), (0, 0, 0, 0))
            out.alpha_composite(im, (8, 8))
            q = focus_corners.width // 2
            csz = max(16, min(int(h * 0.38), 28))
            for qx, qy, dx, dy in [(0, 0, 2, 2), (q, 0, w + 14 - csz, 2), (0, q, 2, h + 14 - csz), (q, q, w + 14 - csz, h + 14 - csz)]:
                out.alpha_composite(focus_corners.crop((qx, qy, qx + q, qy + q)).resize((csz, csz), Image.Resampling.LANCZOS), (dx, dy))
            btn_cache[key] = out
            return out
        btn_cache[key] = im
        return im

    # Pre-compose all 4 framed table cards at TRUE 1280/1057 (1.211:1) aspect ratio!
    card_arts = {
        "flight_academy": Image.open(EXPORT / "table_art_flight_academy.png").convert("RGB"),
        "abyss_carnival": Image.open(TABLES_DIR / "abyss_carnival" / "export" / "backglass.png").convert("RGB"),
        "molten_sugar_kingdom": Image.open(TABLES_DIR / "molten_sugar_kingdom" / "export" / "backglass.png").convert("RGB"),
        "neon_monster_jam": Image.open(EXPORT / "table_art_voltage_fang.png").convert("RGB"),
    }
    def _ui_el_map(screen_key: str) -> dict[str, dict]:
        return {e["id"]: e for e in ui_doc["menuScreens"]["desktop_mac_linux"][screen_key]["elements"]}

    def _rect_center_size(el: dict) -> tuple[float, float, int, int]:
        x, y, w, h = el["drawRectPx"]
        return x + w / 2.0, y + h / 2.0, w, h

    dt_title_els = _ui_el_map("title")
    dt_ts_els = _ui_el_map("table_select")
    dt_go_els = _ui_el_map("game_over")
    dt_in_els = _ui_el_map("initials")
    dt_htp_els = _ui_el_map("how_to_play")

    _, _, cw_h, ch_h = _rect_center_size(dt_ts_els["card_hero"])
    card_composed: dict[str, Image.Image] = {}
    for tid, raw_art in card_arts.items():
        c = Image.new("RGBA", (cw_h, ch_h), (0, 0, 0, 0))
        wx, wy, ww, wh = int(round(cw_h * 0.160)), int(round(ch_h * 0.280)), int(round(cw_h * 0.680)), int(round(ch_h * 0.560))
        c.alpha_composite(center_crop_resize(raw_art, ww, wh).convert("RGBA"), (wx, wy))
        c.alpha_composite(card_frame.resize((cw_h, ch_h), Image.Resampling.LANCZOS), (0, 0))
        if tid == "flight_academy":
            g = render_glyph_string(loaded_fonts, "arcade_cyan", "FLIGHT ACADEMY", 22, max_w=int(cw_h * 0.60), tint_rgb=(255, 238, 155), glow_rgba=(255, 210, 60, 100))
            c.alpha_composite(g, ((cw_h - g.width) // 2, int(ch_h * 0.72)))
        card_composed[tid] = c

    bulb_anchors = ui_doc["menuAnimations"]["items"][2]["bulbCentersNormInTableCardFrame"]
    themes = ui_doc["tableThemes"]

    def draw_card_bulbs(dst: Image.Image, card_cx: float, card_cy: float, card_w: float, card_h: float, t: float, rgb_a, rgb_b):
        x0, y0 = card_cx - card_w / 2.0, card_cy - card_h / 2.0
        for bi, (bxn, byn) in enumerate(bulb_anchors):
            phase = (t * 2.0 - bi * 0.085) % 1.0
            bright = 0.35 + 0.65 * (0.5 + 0.5 * math.sin(phase * 2.0 * math.pi))
            col = rgb_a if (bi % 2 == 0) else rgb_b
            _additive_paste(dst, bulb_frames[2 if bright > 0.72 else 1], x0 + bxn * card_w, y0 + byn * card_h,
                            scale=(card_w / 460.0) * (0.24 + 0.10 * bright), alpha=bright * 0.85, tint_rgb=col)

    def save_jpg(im: Image.Image, path: Path):
        im.convert("RGB").save(path, format="JPEG", quality=92, optimize=True)

    manifest_path = out_dir / "motion.json"
    existing_clips = {}
    if only_clip and manifest_path.exists():
        try:
            old_m = json.loads(manifest_path.read_text(encoding="utf-8"))
            existing_clips = {c["name"]: c for c in old_m.get("clips", [])}
        except Exception:
            existing_clips = {}

    manifest: dict[str, Any] = {
        "schemaVersion": "1.1",
        "fps": fps,
        "resolution": [W, H],
        "audioDir": "tools/art/interface/audio",
        "clips": [],
    }

    def want(clip_name: str) -> bool:
        if only_clip == "v57_main":
            return clip_name in ("app_launch_to_title", "table_select_swipe")
        return (only_clip is None) or (only_clip == clip_name)

    # Helper to tint & darken solid opaque peeking cards (`opacity: 1.0, dim: 0.58, depthShade: #0A0E22`)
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

    # =========================================================================
    # CLIP 1 & 1B: `app_launch_to_title` (2.0 s = 60 frames) — Static iOS Launch Screen
    # seamless 0.45 s bloom straight onto the Unified Main Carousel + ambient tail!
    # =========================================================================
    if want("app_launch_to_title") or want("title_intro"):
        d_lt = out_dir / "app_launch_to_title"
        d_lt.mkdir(parents=True, exist_ok=True)
        n_lt = int(round(2.0 * fps))
        logo_cx, logo_cy, logo_w, logo_h = _rect_center_size(dt_title_els["title_logo"])
        logo_sz = logo_raw.resize((logo_w, logo_h), Image.Resampling.LANCZOS)
        hero_cx, hero_cy, hero_w, hero_h = _rect_center_size(dt_title_els["card_hero"])
        prev_cx, prev_cy, prev_w, prev_h = _rect_center_size(dt_title_els["card_prev"])
        next_cx, next_cy, next_w, next_h = _rect_center_size(dt_title_els["card_next"])
        pl_cx, pl_cy, pl_w, pl_h = _rect_center_size(dt_title_els["btn_prev_table"])
        nr_cx, nr_cy, nr_w, nr_h = _rect_center_size(dt_title_els["btn_next_table"])
        mb_cx, mb_cy, mb_w, mb_h = _rect_center_size(dt_title_els["table_meta_bar"])
        ft_cx, ft_cy, _, _ = _rect_center_size(dt_title_els["footer_text"])
        ic_prev_m = Image.open(EXPORT / "btn_icon_prev_normal.png").convert("RGBA").resize((pl_w, pl_h), Image.Resampling.LANCZOS)
        ic_next_m = Image.open(EXPORT / "btn_icon_next_normal.png").convert("RGBA").resize((nr_w, nr_h), Image.Resampling.LANCZOS)
        mb_im = marquee_bar.resize((mb_w, mb_h), Image.Resampling.LANCZOS).copy()
        mb_g = render_glyph_string(loaded_fonts, "body_ice", "CARRIER DECK PINBALL  -  BEST: 12,450,000", 12, max_w=int(mb_w * 0.86), tint_rgb=(235, 250, 255))
        mb_im.alpha_composite(mb_g, ((mb_w - mb_g.width) // 2, (mb_h - mb_g.height) // 2))
        ft_g = render_glyph_string(loaded_fonts, "body_ice", "ARROWS TABLE  -  ENTER PLAY  -  F1 ABOUT  -  M SOUND  -  N MUSIC  -  F4 FULL", 11, max_w=920, tint_rgb=(175, 220, 248))

        card_hero_im = card_composed["flight_academy"].resize((hero_w, hero_h), Image.Resampling.LANCZOS)
        card_prev_im = shade_card(card_composed["neon_monster_jam"].resize((prev_w, prev_h), Image.Resampling.LANCZOS), 0.58)
        card_next_im = shade_card(card_composed["abyss_carnival"].resize((next_w, next_h), Image.Resampling.LANCZOS), 0.58)

        ls_land_p = EXPORT / "launch_screen_landscape.png"
        ls_still = center_crop_resize(Image.open(ls_land_p).convert("RGB"), W, H).convert("RGBA") if ls_land_p.exists() else backdrop.copy()

        u_btn_specs = [
            ("btn_play",     "export/btn_play_focused.png",     "PLAY",        (255, 245, 175), "FLIGHT ACADEMY", True),
            ("btn_scores",   "export/btn_menu_normal.png",      "HIGH SCORES", (210, 250, 255), None, False),
            ("btn_howto",    "export/btn_menu_normal.png",      "HOW TO PLAY", (210, 250, 255), None, False),
            ("btn_settings", "export/btn_secondary_normal.png", "SETTINGS",    (225, 232, 255), None, False),
            ("btn_about",    "export/btn_secondary_normal.png", "ABOUT",       (255, 200, 240), None, False),
        ]
        u_btns = []
        for bid, arel, lbl, tint, sub, foc in u_btn_specs:
            bcx, bcy, bw, bh = _rect_center_size(dt_title_els[bid])
            u_btns.append((get_btn(arel, bw, bh, lbl, tint, sub, focused=foc), bcx, bcy))

        pip_coords = [_rect_center_size(dt_title_els[f"table_pip_{pi}"])[:2] for pi in range(4)]

        for fi in range(n_lt):
            t = fi / fps
            if t < 0.12:
                # Hold exact static iOS launch screen for first 120 ms before seamless 0.45 s bloom!
                frame = ls_still.copy()
            else:
                tb = t - 0.12
                frame = backdrop.copy()
                # Subtle Conservatory glow bloom + seamless vignette fade out from launch screen
                if tb < 0.30:
                    u_fade = 1.0 - ease_out_cubic(seg(tb, 0.0, 0.28))
                    _alpha_paste_xform(frame, ls_still, W / 2, H / 2, alpha=u_fade * 0.55)
                breath = 0.5 + 0.5 * math.sin(tb * 2.0 * math.pi / 3.0)
                _additive_paste(frame, fx["bloom"], hero_cx, hero_cy, scale=4.2, alpha=lerp(0.20, 0.34, breath), tint_rgb=(26, 120, 255))

                # Carousel stage (solid opaque depth-shaded peeking cards + hero card + < / > arrows) bloom in 0.06..0.45 s!
                if tb >= 0.06:
                    u_c = ease_out_back(seg(tb, 0.06, 0.45), overshoot=1.15)
                    u_ca = ease_out_cubic(seg(tb, 0.06, 0.30))
                    dy_c = lerp(26.0, 0.0, u_c)
                    sc_c = lerp(0.92, 1.00, u_c)
                    _alpha_paste_xform(frame, card_prev_im, prev_cx - lerp(28.0, 0.0, u_ca), prev_cy + dy_c, scale=sc_c, alpha=u_ca)
                    _alpha_paste_xform(frame, card_next_im, next_cx + lerp(28.0, 0.0, u_ca), next_cy + dy_c, scale=sc_c, alpha=u_ca)
                    _alpha_paste_xform(frame, card_hero_im, hero_cx, hero_cy + dy_c, scale=sc_c, alpha=u_ca)
                    if tb >= 0.38:
                        draw_card_bulbs(frame, hero_cx, hero_cy + dy_c, hero_w * sc_c, hero_h * sc_c, tb, (255, 210, 110), (70, 225, 255))
                    _alpha_paste_xform(frame, ic_prev_m, pl_cx, pl_cy, alpha=u_ca)
                    _alpha_paste_xform(frame, ic_next_m, nr_cx, nr_cy, alpha=u_ca)

                # Crest glides smoothly from launch-screen center (H*0.42) up to top title_logo!
                u_l = ease_out_cubic(seg(tb, 0.00, 0.40))
                ly = lerp(H * 0.42, logo_cy, u_l)
                lsc = lerp(1.12, 1.00, u_l)
                _alpha_paste_xform(frame, logo_sz, logo_cx, ly, scale=lsc, alpha=1.0)
                if 0.28 <= tb <= 1.05:
                    us = ease_in_out_sine(seg(tb, 0.28, 1.05))
                    _additive_paste(frame, sheen_raw, logo_cx + lerp(-logo_w * 0.42, logo_w * 0.42, us), ly, scale=0.38, alpha=math.sin(us * math.pi) * 0.78)

                # Meta bar + 4 jewels + Primary PLAY & 4 utility buttons stagger in cleanly by 0.45 s!
                if tb >= 0.12:
                    um = ease_out_cubic(seg(tb, 0.12, 0.42))
                    _alpha_paste_xform(frame, mb_im, mb_cx, mb_cy + lerp(14.0, 0.0, um), alpha=um)
                    for pi, (px_p, py_p) in enumerate(pip_coords):
                        _alpha_paste_xform(frame, jewels[4 if pi == 0 else 0], px_p, py_p, scale=0.145, alpha=um)
                for bi, (bim, bx_c, by_c) in enumerate(u_btns):
                    bs = 0.14 + bi * 0.045
                    if tb >= bs:
                        ub = ease_out_back(seg(tb, bs, bs + 0.28), overshoot=1.10)
                        uba = ease_out_cubic(seg(tb, bs, bs + 0.18))
                        _alpha_paste_xform(frame, bim, bx_c, by_c + lerp(18.0, 0.0, ub), scale=lerp(0.95, 1.00, ub), alpha=uba)
                if tb >= 0.28:
                    _alpha_paste_xform(frame, ft_g, ft_cx, ft_cy, alpha=ease_out_cubic(seg(tb, 0.28, 0.48)))

            save_jpg(frame, d_lt / f"{fi + 1:04d}.jpg")
        manifest["clips"].append({
            "name": "app_launch_to_title",
            "dir": "app_launch_to_title",
            "frames": n_lt,
            "seconds": 2.0,
            "description": "Seamless static iOS Launch Screen handoff (0.45 s rapid bloom) directly onto the Unified Main Carousel with solid opaque peeking cards, crest glide, and ambient marquee bulbs.",
            "audio": [
                {"file": "sfx_title_intro.wav", "t": 0.12, "gain": 0.92},
                {"file": "music_menu_theme.wav", "t": 0.35, "gain": 0.55, "fadeIn": 0.90},
                {"file": "vo_multiball_academy", "t": 0.42, "gain": 0.90},
            ],
        })
    elif "app_launch_to_title" in existing_clips:
        manifest["clips"].append(existing_clips["app_launch_to_title"])

    # =========================================================================
    # CLIP 2B: `table_select_swipe` (2.5 s = 75 frames) — Direct-manipulation finger swipe
    # across the Unified Main Carousel with solid opaque depth-shaded peeking cards!
    # =========================================================================
    if want("table_select_swipe") or want("table_select_switch"):
        d_sw = out_dir / "table_select_swipe"
        d_sw.mkdir(parents=True, exist_ok=True)
        n_sw = int(round(2.5 * fps))
        logo_cx, logo_cy, logo_w, logo_h = _rect_center_size(dt_title_els["title_logo"])
        logo_sz = logo_raw.resize((logo_w, logo_h), Image.Resampling.LANCZOS)
        hero_cx, hero_cy, hero_w, hero_h = _rect_center_size(dt_title_els["card_hero"])
        pl_cx, pl_cy, pl_w, pl_h = _rect_center_size(dt_title_els["btn_prev_table"])
        nr_cx, nr_cy, nr_w, nr_h = _rect_center_size(dt_title_els["btn_next_table"])
        mb_cx, mb_cy, mb_w, mb_h = _rect_center_size(dt_title_els["table_meta_bar"])
        ft_cx, ft_cy, _, _ = _rect_center_size(dt_title_els["footer_text"])
        ic_prev_m = Image.open(EXPORT / "btn_icon_prev_normal.png").convert("RGBA").resize((pl_w, pl_h), Image.Resampling.LANCZOS)
        ic_next_m = Image.open(EXPORT / "btn_icon_next_normal.png").convert("RGBA").resize((nr_w, nr_h), Image.Resampling.LANCZOS)
        ft_g = render_glyph_string(loaded_fonts, "body_ice", "ARROWS TABLE  -  ENTER PLAY  -  F1 ABOUT  -  M SOUND  -  N MUSIC  -  F4 FULL", 11, max_w=920, tint_rgb=(175, 220, 248))
        pip_coords = [_rect_center_size(dt_title_els[f"table_pip_{pi}"])[:2] for pi in range(4)]

        sw_order = ["flight_academy", "abyss_carnival", "molten_sugar_kingdom", "neon_monster_jam"]
        sw_titles = {
            "flight_academy": "FLIGHT ACADEMY",
            "abyss_carnival": "ABYSS CARNIVAL",
            "molten_sugar_kingdom": "MOLTEN SUGAR KINGDOM",
            "neon_monster_jam": "VOLTAGE FANG FESTIVAL",
        }
        sw_meta = {
            "flight_academy":       "CARRIER DECK PINBALL  -  BEST: 12,450,000",
            "abyss_carnival":       "DEEP-SEA FUNFAIR  -  BEST: 48,925,400",
            "molten_sugar_kingdom": "ROYAL CANDY FOUNDRY  -  BEST: 24,810,000",
            "neon_monster_jam":     "KAIJU ROCK FESTIVAL  -  BEST: 37,540,000",
        }
        cards_h = {tid: card_composed[tid].resize((hero_w, hero_h), Image.Resampling.LANCZOS) for tid in sw_order}
        util_static = []
        for bid, arel, lbl, tint in [
            ("btn_scores",   "export/btn_menu_normal.png",      "HIGH SCORES", (210, 250, 255)),
            ("btn_howto",    "export/btn_menu_normal.png",      "HOW TO PLAY", (210, 250, 255)),
            ("btn_settings", "export/btn_secondary_normal.png", "SETTINGS",    (225, 232, 255)),
            ("btn_about",    "export/btn_secondary_normal.png", "ABOUT",       (255, 200, 240)),
        ]:
            bcx, bcy, bw, bh = _rect_center_size(dt_title_els[bid])
            util_static.append((get_btn(arel, bw, bh, lbl, tint), bcx, bcy))
        play_cx, play_cy, play_w, play_h = _rect_center_size(dt_title_els["btn_play"])
        play_btns_by_tid = {
            tid: get_btn("export/btn_play_focused.png", play_w, play_h, "PLAY", (255, 245, 175), sw_titles[tid], focused=True)
            for tid in sw_order
        }
        card_step_x = hero_w * 0.86

        # Swipe 1: Flight Academy (0) -> Abyss Carnival (1) at 0.30..0.85 (drag + 0.28s critically-damped spring settle)
        # Swipe 2: Abyss Carnival (1) -> Molten Sugar Kingdom (2) at 1.35..1.90
        for fi in range(n_sw):
            t = fi / fps
            if t < 0.30:
                pos = 0.0
            elif t < 0.57:
                # 1:1 finger drag phase
                pos = 0.38 * ease_in_out_sine(seg(t, 0.30, 0.57))
            elif t < 0.85:
                # 0.28 s critically-damped spring settle to idx 1
                pos = lerp(0.38, 1.00, ease_out_cubic(seg(t, 0.57, 0.85)))
            elif t < 1.35:
                pos = 1.0
            elif t < 1.62:
                pos = 1.0 + 0.38 * ease_in_out_sine(seg(t, 1.35, 1.62))
            elif t < 1.90:
                pos = lerp(1.38, 2.00, ease_out_cubic(seg(t, 1.62, 1.90)))
            else:
                pos = 2.0

            frame = backdrop.copy()
            i0 = int(math.floor(pos)) % 4
            i1 = (i0 + 1) % 4
            frac = pos - math.floor(pos)
            th_a, th_b = themes[sw_order[i0]], themes[sw_order[i1]]
            wash_rgb = lerp_rgb(tuple(th_a["ambientWashRgb"]), tuple(th_b["ambientWashRgb"]), ease_in_out_sine(frac))
            _additive_paste(frame, fx["bloom"], hero_cx, hero_cy, scale=4.6, alpha=0.42, tint_rgb=wash_rgb)

            # Cyclic carousel cards sorted back-to-front (100% solid opaque peeking cards dimmed to 0.58 + midnight depth shade!)
            draw_list = []
            for idx, tid in enumerate(sw_order):
                rel = ((idx - pos + 2.0) % 4.0) - 2.0
                dist = abs(rel)
                if dist > 1.55:
                    continue
                sc_c = lerp(1.00, 0.80, clamp01(dist))
                dim_c = lerp(1.00, 0.58, clamp01(dist))
                al_c = 1.0 if dist <= 1.05 else clamp01(1.0 - (dist - 1.05) / 0.45)
                cx_c = hero_cx + rel * card_step_x
                draw_list.append((dist, tid, cx_c, hero_cy, sc_c, dim_c, al_c))
            draw_list.sort(key=lambda item: -item[0])
            for dist, tid, cx_c, cy_c, sc_c, dim_c, al_c in draw_list:
                c_im = shade_card(cards_h[tid], dim_c)
                _alpha_paste_xform(frame, c_im, cx_c, cy_c, scale=sc_c, alpha=al_c)
                if dist < 0.25:
                    tc = themes[tid]
                    draw_card_bulbs(frame, cx_c, cy_c, hero_w * sc_c, hero_h * sc_c, t, tuple(tc["bulbChaseRgbA"]), tuple(tc["bulbChaseRgbB"]))

            # Persistent Main Page chrome: Logo, chevrons right beside hero card, meta bar, jewels, PLAY CTA, utility dock, footer!
            _alpha_paste_xform(frame, logo_sz, logo_cx, logo_cy)
            _alpha_paste_xform(frame, ic_prev_m, pl_cx, pl_cy)
            _alpha_paste_xform(frame, ic_next_m, nr_cx, nr_cy)
            active_idx = int(round(pos)) % 4
            active_tid = sw_order[active_idx]
            mbar = marquee_bar.resize((mb_w, mb_h), Image.Resampling.LANCZOS).copy()
            mg = render_glyph_string(loaded_fonts, "body_ice", sw_meta[active_tid], 12, max_w=int(mb_w * 0.86), tint_rgb=(235, 250, 255))
            mbar.alpha_composite(mg, ((mb_w - mg.width) // 2, (mb_h - mg.height) // 2))
            _alpha_paste_xform(frame, mbar, mb_cx, mb_cy)
            for pi, (px_p, py_p) in enumerate(pip_coords):
                _alpha_paste_xform(frame, jewels[4 if pi == active_idx else 0], px_p, py_p, scale=0.145)
            _alpha_paste_xform(frame, play_btns_by_tid[active_tid], play_cx, play_cy)
            for bim, bx_c, by_c in util_static:
                _alpha_paste_xform(frame, bim, bx_c, by_c)
            _alpha_paste_xform(frame, ft_g, ft_cx, ft_cy)
            save_jpg(frame, d_sw / f"{fi + 1:04d}.jpg")
        manifest["clips"].append({
            "name": "table_select_swipe",
            "dir": "table_select_swipe",
            "frames": n_sw,
            "seconds": 2.5,
            "description": "Direct-manipulation finger swipe across the Unified Main Carousel (Flight Academy -> Abyss Carnival -> Molten Sugar Kingdom) with 100% opaque 0.58-dimmed peeking cards, 1.00<->0.80 scale, theme halo wash, and 0.28s spring settle.",
            "audio": [
                {"file": "music_menu_theme.wav", "t": 0.00, "gain": 0.52},
                {"file": "sfx_table_switch.wav", "t": 0.57, "gain": 0.90},
                {"file": "vo_table_abyss_carnival", "t": 0.60, "gain": 0.90},
                {"file": "sfx_table_switch.wav", "t": 1.62, "gain": 0.90},
                {"file": "vo_table_molten_sugar_kingdom", "t": 1.65, "gain": 0.90},
            ],
        })
    elif "table_select_swipe" in existing_clips:
        manifest["clips"].append(existing_clips["table_select_swipe"])

    # Fast-path return when rendering ONLY the 2 new v5.7 clips (preserves all other clips in motion.json!)
    if only_clip in ("app_launch_to_title", "table_select_swipe", "v57_main"):
        for cname in ("title_intro", "table_select_switch", "table_launch", "new_high_score", "game_over_rank", "how_to_play_switch"):
            if cname in existing_clips:
                manifest["clips"].append(existing_clips[cname])
        (out_dir / "motion.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
        print(f"Rendered v5.7 clip ({only_clip}) -> {len(manifest['clips'])} clips listed in motion.json!")
        return

    # =========================================================================
    # CLIP 1: `title_intro` (3.0 s = 90 frames) — Legacy full intro alias
    # =========================================================================
    if want("title_intro_legacy"):
        d1 = out_dir / "title_intro"
        d1.mkdir(parents=True, exist_ok=True)
        n1 = int(round(3.0 * fps))
        logo_cx, logo_cy, logo_w, logo_h = _rect_center_size(dt_title_els["title_logo"])
        logo_sz = logo_raw.resize((logo_w, logo_h), Image.Resampling.LANCZOS)
        mq_cx, mq_cy, mq_w, mq_h = _rect_center_size(dt_title_els["marquee_ticker"])
        mq_im = marquee_bar.resize((mq_w, mq_h), Image.Resampling.LANCZOS).copy()
        mq_g = render_glyph_string(loaded_fonts, "body_ice", "ARROWS & ENTER TO CHOOSE  -  F2 PLAY NOW  -  T TABLES", 12, max_w=int(mq_w * 0.88), tint_rgb=(255, 226, 130))
        mq_im.alpha_composite(mq_g, ((mq_w - mq_g.width) // 2, (mq_h - mq_g.height) // 2))
        foot_cx, foot_cy, _, _ = _rect_center_size(dt_title_els["footer_text"])
        foot_g = render_glyph_string(loaded_fonts, "body_ice", "F1 ABOUT   F2 PLAY   T TABLES   M SOUND   N MUSIC   F4 FULL", 12, max_w=780, tint_rgb=(170, 215, 245))
        fc_cx, fc_cy, fc_w, fc_h = _rect_center_size(dt_title_els["featured_table_card"])
        fc_im = card_composed["flight_academy"].resize((fc_w, fc_h), Image.Resampling.LANCZOS)

        title_btn_specs = [
            ("btn_play",     "export/btn_play_focused.png",     "PLAY",        (255, 245, 175), "FLIGHT ACADEMY", True),
            ("btn_tables",   "export/btn_menu_normal.png",      "TABLES",      (210, 250, 255), None, False),
            ("btn_scores",   "export/btn_menu_normal.png",      "HIGH SCORES", (210, 250, 255), None, False),
            ("btn_howto",    "export/btn_menu_normal.png",      "HOW TO PLAY", (210, 250, 255), None, False),
            ("btn_settings", "export/btn_secondary_normal.png", "SETTINGS",    (225, 232, 255), None, False),
            ("btn_about",    "export/btn_secondary_normal.png", "ABOUT",       (255, 200, 240), None, False),
        ]
        title_btns = []
        for bid, asset_rel, lbl, tint, sub, foc in title_btn_specs:
            bcx, bcy, bw, bh = _rect_center_size(dt_title_els[bid])
            title_btns.append((get_btn(asset_rel, bw, bh, lbl, tint, sub, focused=foc), bcx, bcy))
        play_cx, play_cy, play_w, _ = _rect_center_size(dt_title_els["btn_play"])
        marker_x = play_cx - play_w / 2.0 - 26.0
        motes = [(140 + (i * 157) % 1000, 220 + (i * 211) % 620, 0.4 + (i % 4) * 0.22, (i * 0.41) % 1.0) for i in range(10)]

        for fi in range(n1):
            t = fi / fps
            frame = Image.new("RGBA", (W, H), (5, 7, 20, 255))
            u_bg = ease_out_cubic(seg(t, 0.00, 0.40))
            _alpha_paste_xform(frame, backdrop, W / 2, H / 2, scale=lerp(1.04, 1.00, u_bg), alpha=u_bg)

            if t > 0.35:
                breath = 0.5 + 0.5 * math.sin((t - 0.35) * 2.0 * math.pi / 3.0)
                a_aura = seg(t, 0.35, 1.10) * lerp(0.16, 0.32, breath)
                _additive_paste(frame, fx["bloom"], W * 0.50, H * 0.42, scale=4.2, alpha=a_aura, tint_rgb=(46, 180, 255))

            if t >= 0.72:
                u_c = ease_out_back(seg(t, 0.72, 1.22))
                u_ca = ease_out_cubic(seg(t, 0.72, 1.02))
                ccx, ccy = fc_cx, fc_cy + lerp(32.0, 0.0, u_c)
                csc = lerp(0.88, 1.00, u_c)
                _alpha_paste_xform(frame, fc_im, ccx, ccy, scale=csc, alpha=u_ca)
                if t >= 1.15:
                    draw_card_bulbs(frame, ccx, ccy, fc_w * csc, fc_h * csc, t, (255, 210, 110), (70, 225, 255))

            if t >= 0.14:
                u_l = ease_out_back(seg(t, 0.14, 0.72))
                u_la = ease_out_cubic(seg(t, 0.14, 0.44))
                ly = logo_cy + lerp(-52.0, 0.0, u_l)
                lsc = lerp(0.84, 1.00, u_l)
                _alpha_paste_xform(frame, logo_sz, logo_cx, ly, scale=lsc, alpha=u_la)
                for s0, s1 in [(0.56, 1.36), (2.30, 2.96)]:
                    if s0 <= t <= s1:
                        us = ease_in_out_sine(seg(t, s0, s1))
                        sx = logo_cx + lerp(-logo_w * 0.42, logo_w * 0.42, us)
                        sa = math.sin(us * math.pi) * 0.80
                        _additive_paste(frame, sheen_raw, sx, ly, scale=0.38, alpha=sa)

            if 0.30 <= t <= 0.96:
                ut = ease_out_cubic(seg(t, 0.30, 0.92))
                p0x, p0y = logo_cx - logo_w * 0.48, logo_cy + logo_h * 0.32
                p1x, p1y = logo_cx, logo_cy - logo_h * 0.24
                p2x, p2y = logo_cx + logo_w * 0.48, logo_cy - logo_h * 0.34
                bx = (1 - ut) ** 2 * p0x + 2 * (1 - ut) * ut * p1x + ut ** 2 * p2x
                by = (1 - ut) ** 2 * p0y + 2 * (1 - ut) * ut * p1y + ut ** 2 * p2y
                a_tr = math.sin(clamp01(ut) * math.pi)
                _additive_paste(frame, fx["comet"], bx - 44, by + 12, scale=1.08, alpha=min(1.0, a_tr * 1.15), angle_deg=-18.0)
                pbf = pb_frames[int(t * 14) % 4]
                _alpha_paste_xform(frame, pbf, bx, by, scale=0.24, alpha=min(1.0, a_tr * 1.7), angle_deg=t * 420.0)
            if 0.60 <= t <= 1.12:
                ui_s = seg(t, 0.60, 1.08)
                _additive_paste(frame, fx["sparks"], logo_cx + 28, logo_cy - 8, scale=lerp(0.35, 1.15, ease_out_cubic(ui_s)), alpha=(1.0 - ui_s) * 0.95)
                _additive_paste(frame, fx["glint"], logo_cx + 28, logo_cy - 8, scale=lerp(0.25, 1.05, ease_out_cubic(ui_s)), alpha=math.sin(ui_s * math.pi), angle_deg=lerp(-12, 24, ui_s))

            if t >= 0.68:
                um = ease_out_cubic(seg(t, 0.68, 1.08))
                _alpha_paste_xform(frame, mq_im, mq_cx, mq_cy + lerp(16.0, 0.0, um), alpha=um)

            for bi, (bim, bx_c, by_c) in enumerate(title_btns):
                bs = 0.86 + bi * 0.065
                if t >= bs:
                    ub = ease_out_back(seg(t, bs, bs + 0.34))
                    uba = ease_out_cubic(seg(t, bs, bs + 0.22))
                    _alpha_paste_xform(frame, bim, bx_c, by_c + lerp(24.0, 0.0, ub), scale=lerp(0.93, 1.00, ub), alpha=uba)
            if t >= 1.20:
                umk = ease_out_cubic(seg(t, 1.20, 1.44))
                bob = 2.2 * math.sin(t * 2.0 * math.pi * 1.2)
                _alpha_paste_xform(frame, pb_frames[int(t * 10) % 4], marker_x, play_cy + bob, scale=0.145, alpha=umk, angle_deg=t * 180.0)

            if t >= 1.10:
                _alpha_paste_xform(frame, foot_g, foot_cx, foot_cy, alpha=ease_out_cubic(seg(t, 1.10, 1.45)))
            if t >= 1.35:
                am_in = ease_out_cubic(seg(t, 1.35, 1.85))
                for mx0, my0, msc, mph in motes:
                    mt = ((t - 1.35) * 0.33 + mph) % 1.0
                    _additive_paste(frame, fx["sparks"], mx0 + 10 * math.sin(mt * 6.28), my0 - mt * 60.0,
                                    scale=msc * 0.22, alpha=am_in * math.sin(mt * math.pi) * 0.42)

            save_jpg(frame, d1 / f"{fi + 1:04d}.jpg")
        manifest["clips"].append({
            "name": "title_intro",
            "dir": "title_intro",
            "frames": n1,
            "seconds": 3.0,
            "description": "Title screen drop-in, chrome pinball comet trail, logo sheen, staggered button spring-in, and ambient marquee bulb loop.",
            "audio": [
                {"file": "sfx_title_intro.wav", "t": 0.00, "gain": 0.92},
                {"file": "music_menu_theme.wav", "t": 0.35, "gain": 0.55, "fadeIn": 1.0},
                {"file": "sfx_page_turn.wav", "t": 0.62, "gain": 0.50},
                {"file": "sfx_focus_move.wav", "t": 0.92, "gain": 0.40},
            ],
        })
    elif "title_intro" in existing_clips:
        manifest["clips"].append(existing_clips["title_intro"])

    # Helper for Clip 6: `how_to_play_switch` (live layout.json howToPlay + balanced wrapping + exact dynamic pips!)
    def render_htp_switch_clip() -> dict[str, Any]:
        d6 = out_dir / "how_to_play_switch"
        d6.mkdir(parents=True, exist_ok=True)
        n6 = int(round(2.5 * fps))
        cab_local = cab_wide.resize((1020, 840), Image.Resampling.LANCZOS)
        htp_bg = backdrop.copy()
        htp_bg.alpha_composite(Image.new("RGBA", (W, H), (6, 9, 26, 148)), (0, 0))
        tab_act = Image.open(EXPORT / "tab_active_normal.png").convert("RGBA").resize((164, 44), Image.Resampling.LANCZOS)
        tab_ina = Image.open(EXPORT / "tab_inactive_normal.png").convert("RGBA").resize((164, 44), Image.Resampling.LANCZOS)
        ic_prev = Image.open(EXPORT / "btn_icon_prev_normal.png").convert("RGBA").resize((50, 50), Image.Resampling.LANCZOS)
        ic_next = Image.open(EXPORT / "btn_icon_next_normal.png").convert("RGBA").resize((50, 50), Image.Resampling.LANCZOS)
        btn_bk = get_btn("export/btn_secondary_focused.png", 210, 50, "BACK", (255, 205, 242), focused=True)
        htp_hdr = render_glyph_string(loaded_fonts, "arcade_cyan", "HOW TO PLAY", 24, max_w=380, tint_rgb=(255, 238, 150), glow_rgba=(255, 210, 70, 80))

        def load_live_page(tid: str, short_lbl: str, full_nm: str, page_idx: int) -> tuple:
            if tid == "flight_academy":
                pg_list = ui_doc["howToPlayData"]["flight_academy"]["pages"]
                idx = min(page_idx, len(pg_list) - 1)
                pg = pg_list[idx]
                title_s = str(pg["title"]).upper()
                body_s = str(pg.get("textDesktop") or pg.get("textTouch", "")).upper()
                return (tid, short_lbl, full_nm, title_s, body_s, idx, len(pg_list))
            lp = TABLES_DIR / tid / "layout.json"
            ld = json.loads(lp.read_text(encoding="utf-8"))
            pg_list = ld.get("howToPlay", [])
            idx = min(page_idx, len(pg_list) - 1)
            pg = pg_list[idx]
            title_s = str(pg.get("title", "")).upper()
            body_s = str(pg.get("text", "")).upper()
            return (tid, short_lbl, full_nm, title_s, body_s, idx, len(pg_list))

        pages = [
            load_live_page("flight_academy",       "FLIGHT", "FLIGHT ACADEMY",       0),  # 1/6 (6 pips)
            load_live_page("abyss_carnival",       "ABYSS",  "ABYSS CARNIVAL",       1),  # 2/5 (5 pips)
            load_live_page("molten_sugar_kingdom", "MOLTEN", "MOLTEN SUGAR KINGDOM", 2),  # 3/5 (5 pips)
            load_live_page("neon_monster_jam",     "FANG",   "VOLTAGE FANG FESTIVAL", 3), # 4/5 (5 pips)
        ]

        import menu_builder as mb_mod
        def render_page_panel(pg_idx: int) -> Image.Image:
            tid, _, full_nm, sub_t, body_t, pip_i, total_pips = pages[pg_idx]
            th = themes[tid]
            pl = Image.new("RGBA", (680, 290), (0, 0, 0, 0))
            g_nm = render_glyph_string(loaded_fonts, "body_ice", full_nm, 15, max_w=640, tint_rgb=tuple(th["accentRgb"]))
            g_sb = render_glyph_string(loaded_fonts, "arcade_cyan", sub_t, 20, max_w=640, tint_rgb=(255, 240, 150), glow_rgba=(*th["primaryRgb"], 95))
            pl.alpha_composite(g_nm, ((680 - g_nm.width) // 2, 4))
            pl.alpha_composite(g_sb, ((680 - g_sb.width) // 2, 26))
            pip_gap = 26
            pip_span = (total_pips - 1) * pip_gap + 16
            px0_p = (680 - pip_span) // 2
            for pi in range(total_pips):
                pl.alpha_composite(jewels[1 if pi == pip_i else 0].resize((16, 16), Image.Resampling.LANCZOS), (px0_p + pi * pip_gap, 56))
            lines = mb_mod.wrap_balanced(body_t, loaded_fonts, "body_ice", 16, 624)
            cy_l = 86
            step_y = 22 if len(lines) <= 8 else 19
            for line in lines:
                if cy_l + 16 > 286:
                    break
                if not line:
                    cy_l += int(step_y * 0.65)
                    continue
                gl = render_glyph_string(loaded_fonts, "body_ice", line, 16, max_w=624, tint_rgb=(236, 248, 255))
                pl.alpha_composite(gl, (28, cy_l))
                cy_l += step_y
            return pl

        kb_strip_im = marquee_bar.resize((680, 32), Image.Resampling.LANCZOS).copy()
        kb_strip_g = render_glyph_string(loaded_fonts, "body_ice", "[Z][SLASH] FLIP  -  [X][DOT][UP] NUDGE  -  [SPACE] LAUNCH  -  [ESC] PAUSE", 11, max_w=624, tint_rgb=(255, 232, 135))
        kb_strip_im.alpha_composite(kb_strip_g, ((680 - kb_strip_g.width) // 2, (32 - kb_strip_g.height) // 2))

        pg_imgs = [render_page_panel(i) for i in range(4)]
        switch_times = [0.55, 1.20, 1.85]

        for fi in range(n6):
            t = fi / fps
            cur, prev, u_sw = 0, 0, 1.0
            for idx_s, st in enumerate(switch_times):
                if t >= st:
                    prev = idx_s
                    cur = idx_s + 1
                    u_sw = seg(t, st, st + 0.24)
            frame = htp_bg.copy()
            th_p, th_c = themes[pages[prev][0]], themes[pages[cur][0]]
            wash_c = lerp_rgb(tuple(th_p["ambientWashRgb"]), tuple(th_c["ambientWashRgb"]), ease_in_out_sine(u_sw))
            _additive_paste(frame, fx["bloom"], W / 2, H / 2, scale=4.8, alpha=0.38, tint_rgb=wash_c)
            _alpha_paste_xform(frame, cab_local, W / 2, H / 2)
            _alpha_paste_xform(frame, htp_hdr, W / 2, 286)

            tx0 = W / 2 - (164 * 4 + 12 * 3) / 2.0 + 82.0
            for ti, (_, short_lbl, _, _, _, _, _) in enumerate(pages):
                tx_c = tx0 + ti * 176.0
                active = (ti == cur)
                _alpha_paste_xform(frame, tab_act if active else tab_ina, tx_c, 336)
                gt = render_glyph_string(loaded_fonts, "body_ice", short_lbl, 14, max_w=120,
                                         tint_rgb=(255, 242, 165) if active else (185, 225, 248))
                _alpha_paste_xform(frame, gt, tx_c, 336)
                if active and u_sw < 0.99:
                    _additive_paste(frame, fx["glint"], tx_c, 336, scale=0.22 + 0.55 * math.sin(u_sw * math.pi), alpha=0.85)

            if u_sw < 0.999 and prev != cur:
                ue = ease_out_cubic(u_sw)
                _alpha_paste_xform(frame, pg_imgs[prev], W / 2 + lerp(0.0, -34.0, ue), 506, alpha=1.0 - ue)
                _alpha_paste_xform(frame, pg_imgs[cur],  W / 2 + lerp(34.0, 0.0, ue),  506, alpha=ue)
            else:
                _alpha_paste_xform(frame, pg_imgs[cur], W / 2, 506)

            _alpha_paste_xform(frame, kb_strip_im, W / 2, 650)
            _alpha_paste_xform(frame, ic_prev, W / 2 - 310, 696)
            _alpha_paste_xform(frame, btn_bk, W / 2, 696)
            _alpha_paste_xform(frame, ic_next, W / 2 + 310, 696)
            save_jpg(frame, d6 / f"{fi + 1:04d}.jpg")

        return {
            "name": "how_to_play_switch",
            "dir": "how_to_play_switch",
            "frames": n6,
            "seconds": 2.5,
            "description": "Multi-table HOW TO PLAY switching smoothly across live layout.json pages for Flight Academy (6p) -> Abyss Carnival (5p) -> Molten Sugar Kingdom (5p) -> Voltage Fang Festival (5p) with paragraph gaps, desktop keys bar, balanced wrapping, exact dynamic page pips, tab glint, and theme wash.",
            "audio": [
                {"file": "music_menu_theme.wav", "t": 0.00, "gain": 0.48},
                {"file": "sfx_page_turn.wav", "t": 0.55, "gain": 0.85},
                {"file": "sfx_page_turn.wav", "t": 1.20, "gain": 0.85},
                {"file": "sfx_page_turn.wav", "t": 1.85, "gain": 0.85},
            ],
        }

    # Fast-path return when rendering ONLY `how_to_play_switch` (preserves clips 1-5 verbatim!)
    if only_clip == "how_to_play_switch":
        for cname in ("table_select_switch", "table_launch", "new_high_score", "game_over_rank"):
            if cname in existing_clips:
                manifest["clips"].append(existing_clips[cname])
        manifest["clips"].append(render_htp_switch_clip())
        (out_dir / "motion.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
        print(f"Re-rendered ONLY how_to_play_switch -> {len(manifest['clips'])} clips preserved in motion.json!")
        return

    # =========================================================================
    # CLIP 2: `table_select_switch` (2.5 s = 75 frames) — Molten -> Voltage Fang -> Abyss!
    # =========================================================================
    d2 = out_dir / "table_select_switch"
    d2.mkdir(parents=True, exist_ok=True)
    n2 = int(round(2.5 * fps))
    order_ids = ["flight_academy", "molten_sugar_kingdom", "neon_monster_jam", "abyss_carnival"]
    order_meta = {
        "flight_academy":       "CLASSIC CARRIER DECK PINBALL  -  BEST: 12,450,000",
        "molten_sugar_kingdom": "VOLCANIC ROYAL CANDY FOUNDRY  -  BEST: 24,810,000",
        "neon_monster_jam":     "ROOFTOP KAIJU ROCK FESTIVAL  -  BEST: 37,540,000",
        "abyss_carnival":       "BIOLUMINESCENT DEEP-SEA FUNFAIR  -  BEST: 48,925,400",
    }
    ts_bg = backdrop.copy()
    ts_bg.alpha_composite(Image.new("RGBA", (W, H), (6, 9, 26, 108)), (0, 0))
    ts_hdr = render_glyph_string(loaded_fonts, "arcade_cyan", "CHOOSE A TABLE", 30, max_w=540, tint_rgb=(255, 238, 150), glow_rgba=(255, 215, 70, 85))
    btn_back_sm = get_btn("export/btn_secondary_normal.png", 104, 44, "BACK", (255, 205, 242))
    btn_play_tbl = get_btn("export/btn_play_focused.png", 260, 54, "PLAY TABLE", (255, 245, 175), focused=True)
    btn_hi_tbl = get_btn("export/btn_menu_normal.png", 210, 54, "HIGH SCORES", (210, 250, 255))
    btn_prev_i = Image.open(EXPORT / "btn_icon_prev_normal.png").convert("RGBA").resize((56, 56), Image.Resampling.LANCZOS)
    btn_next_i = Image.open(EXPORT / "btn_icon_next_normal.png").convert("RGBA").resize((56, 56), Image.Resampling.LANCZOS)

    # Timeline: 0.00..0.35 hold Molten (idx 1) -> 0.35..0.85 switch to Voltage Fang (idx 2)
    # -> 0.85..1.45 showcase Voltage Fang -> 1.45..1.95 switch to Abyss (idx 3) -> 1.95..2.50 showcase Abyss!
    for fi in range(n2):
        t = fi / fps
        if t < 0.35:
            pos = 1.0
            sw_u = 0.0
            sw_t = -1.0
        elif t < 0.85:
            sw_u = ease_out_back(seg(t, 0.35, 0.85), overshoot=1.15)
            pos = 1.0 + sw_u
            sw_t = seg(t, 0.35, 0.72)
        elif t < 1.45:
            pos = 2.0
            sw_u = 1.0
            sw_t = -1.0
        elif t < 1.95:
            sw_u = ease_out_back(seg(t, 1.45, 1.95), overshoot=1.15)
            pos = 2.0 + sw_u
            sw_t = seg(t, 1.45, 1.82)
        else:
            pos = 3.0
            sw_u = 1.0
            sw_t = -1.0

        frame = ts_bg.copy()
        # Smooth table-theme ambient conservatory glow wash!
        i0 = int(math.floor(clamp01(pos / 3.0) * 3.0))
        i0 = min(2, max(0, int(math.floor(pos))))
        frac = clamp01(pos - i0)
        th_a = themes[order_ids[i0]]
        th_b = themes[order_ids[min(3, i0 + 1)]]
        wash_rgb = lerp_rgb(tuple(th_a["ambientWashRgb"]), tuple(th_b["ambientWashRgb"]), ease_in_out_sine(frac))
        sec_rgb = lerp_rgb(tuple(th_a["secondaryRgb"]), tuple(th_b["secondaryRgb"]), ease_in_out_sine(frac))
        pulse = 0.5 + 0.5 * math.sin(t * 2.0 * math.pi * 0.6)
        _additive_paste(frame, fx["bloom"], W * 0.50, H * 0.48, scale=5.0, alpha=lerp(0.42, 0.58, pulse), tint_rgb=wash_rgb)
        _additive_paste(frame, fx["bloom"], W * 0.50, H * 0.44, scale=2.7, alpha=0.28, tint_rgb=sec_rgb)

        # Draw carousel cards sorted back-to-front by distance from `pos`
        cards_draw = []
        for idx, tid in enumerate(order_ids):
            rel = idx - pos
            dist = abs(rel)
            if dist > 1.85:
                continue
            sc_c = lerp(1.00, 0.72, clamp01(dist))
            br_c = lerp(1.00, 0.65, clamp01(dist))
            al_c = lerp(1.00, 0.0, clamp01((dist - 1.15) / 0.65))
            cx_c = W / 2.0 + rel * 365.0
            cy_c = 446.0 + min(dist, 1.0) * 14.0
            cards_draw.append((dist, tid, cx_c, cy_c, sc_c, br_c, al_c))
        cards_draw.sort(key=lambda item: -item[0])
        for dist, tid, cx_c, cy_c, sc_c, br_c, al_c in cards_draw:
            _alpha_paste_xform(frame, card_composed[tid], cx_c, cy_c, scale=sc_c, alpha=al_c, brightness=br_c)
            if dist < 0.25:
                th_cur = themes[tid]
                draw_card_bulbs(frame, cx_c, cy_c, cw_h * sc_c, ch_h * sc_c, t, tuple(th_cur["bulbChaseRgbA"]), tuple(th_cur["bulbChaseRgbB"]))

        # Spinning chrome pinball + comet flourish across marquee rail during switches!
        if 0.0 <= sw_t <= 1.0:
            uf = ease_out_cubic(sw_t)
            fx_x = lerp(W * 0.28, W * 0.72, uf)
            fx_y = 758.0 - 42.0 * math.sin(uf * math.pi)
            fa = math.sin(uf * math.pi)
            _additive_paste(frame, fx["comet"], fx_x - 32, fx_y + 4, scale=0.72, alpha=fa * 0.90, tint_rgb=sec_rgb)
            _alpha_paste_xform(frame, pb_frames[int(t * 16) % 4], fx_x, fx_y, scale=0.22, alpha=min(1.0, fa * 1.5), angle_deg=t * 540.0)

        # Chrome: header, nav arrows, metadata marquee bar, 4 jewels, action buttons
        _alpha_paste_xform(frame, btn_back_sm, 80, 44)
        _alpha_paste_xform(frame, ts_hdr, W / 2, 46)
        _alpha_paste_xform(frame, btn_prev_i, 62, 446)
        _alpha_paste_xform(frame, btn_next_i, W - 62, 446)
        active_idx = int(round(pos))
        active_tid = order_ids[max(0, min(3, active_idx))]
        mbar = marquee_bar.resize((580, 36), Image.Resampling.LANCZOS).copy()
        mg = render_glyph_string(loaded_fonts, "body_ice", order_meta[active_tid], 13, max_w=510, tint_rgb=(235, 250, 255))
        mbar.alpha_composite(mg, ((580 - mg.width) // 2, (36 - mg.height) // 2))
        _alpha_paste_xform(frame, mbar, W / 2, 774)
        for pi in range(4):
            px_p = W / 2 - 54 + pi * 36
            _alpha_paste_xform(frame, jewels[4 if pi == active_idx else 0], px_p, 810, scale=0.20)
            if pi == active_idx and 0.4 <= sw_t <= 0.95:
                _additive_paste(frame, fx["glint"], px_p, 810, scale=0.45 * math.sin(seg(sw_t, 0.4, 0.95) * math.pi), alpha=0.9)
        _alpha_paste_xform(frame, btn_play_tbl, W / 2 - 116, 886)
        _alpha_paste_xform(frame, btn_hi_tbl, W / 2 + 132, 886)
        save_jpg(frame, d2 / f"{fi + 1:04d}.jpg")
    manifest["clips"].append({
        "name": "table_select_switch",
        "dir": "table_select_switch",
        "frames": n2,
        "seconds": 2.5,
        "description": "Table Select switching Molten Sugar Kingdom -> Voltage Fang Festival -> Abyss Carnival with theme halo wash, card spring, and chrome pinball flourish.",
        "audio": [
            {"file": "music_table_select.wav", "t": 0.00, "gain": 0.55},
            {"file": "sfx_table_switch.wav", "t": 0.35, "gain": 0.90},
            {"file": "sfx_table_switch.wav", "t": 1.45, "gain": 0.90},
        ],
    })

    # =========================================================================
    # CLIP 3: `table_launch` (1.5 s = 45 frames) — PLAY Voltage Fang -> Curtain Bloom -> Playfield!
    # =========================================================================
    d3 = out_dir / "table_launch"
    d3.mkdir(parents=True, exist_ok=True)
    n3 = int(round(1.5 * fps))
    # Compose authentic widescreen desktop gameplay frame for Voltage Fang Festival curtain reveal!
    vf_pf_src = TABLES_DIR / "neon_monster_jam" / "preview_midgame_up.png"
    vf_sur_src = TABLES_DIR / "neon_monster_jam" / "export" / "surround_mac.png"
    if vf_pf_src.exists() and vf_sur_src.exists():
        vf_playfield = center_crop_resize(Image.open(vf_sur_src).convert("RGB"), W, H).convert("RGBA")
        spec_dt = ui_doc["layouts"]["desktop_mac_linux"]
        px_d, py_d, pw_d, ph_d = spec_dt["playfieldRectPx"]
        vf_playfield.alpha_composite(Image.open(vf_pf_src).convert("RGBA").resize((pw_d, ph_d), Image.Resampling.LANCZOS), (px_d, py_d))
        vf_panel_p = HERE / "export" / "neon_monster_jam" / "hud_panel.png"
        if vf_panel_p.exists():
            kx_d, ky_d, kw_d, kh_d = spec_dt["hudPanel"]["rectPx"]
            vf_playfield.alpha_composite(Image.open(vf_panel_p).convert("RGBA").resize((kw_d, kh_d), Image.Resampling.LANCZOS), (kx_d, ky_d))
    else:
        vf_playfield = center_crop_resize(Image.open(HERE / "preview_gameplay_desktop.png").convert("RGB"), W, H).convert("RGBA")

    btn_play_pressed = get_btn("export/btn_play_pressed.png", 260, 54, "PLAY TABLE", (255, 245, 175))
    # Trim outer transparent margins on curtain wings so interlocking diamond prows meet flush at x = W/2!
    trim_alpha_fn = helpers["trim_alpha"]
    wl_s = trim_alpha_fn(wing_l, thresh=14, pad=0).resize((int(W * 0.56), H), Image.Resampling.LANCZOS)
    wr_s = trim_alpha_fn(wing_r, thresh=14, pad=0).resize((int(W * 0.56), H), Image.Resampling.LANCZOS)
    vf_theme = themes["neon_monster_jam"]

    for fi in range(n3):
        t = fi / fps
        if t < 0.82:
            # Table Select stage with Voltage Fang Festival punching forward!
            frame = ts_bg.copy()
            u_punch = ease_out_back(seg(t, 0.10, 0.58), overshoot=1.35)
            u_chrome = 1.0 - ease_out_cubic(seg(t, 0.16, 0.48))
            bloom_a = lerp(0.45, 0.78, ease_out_cubic(seg(t, 0.10, 0.58)))
            _additive_paste(frame, fx["bloom"], W / 2, 446, scale=lerp(4.6, 5.8, u_punch), alpha=bloom_a, tint_rgb=tuple(vf_theme["ambientWashRgb"]))
            _additive_paste(frame, fx["bloom"], W / 2, 446, scale=2.8, alpha=bloom_a * 0.42, tint_rgb=tuple(vf_theme["secondaryRgb"]))
            # Flanking cards recede outward
            _alpha_paste_xform(frame, card_composed["molten_sugar_kingdom"], W / 2 - 365 - 60 * (1 - u_chrome), 460, scale=0.72, alpha=u_chrome, brightness=0.65)
            _alpha_paste_xform(frame, card_composed["abyss_carnival"], W / 2 + 365 + 60 * (1 - u_chrome), 460, scale=0.72, alpha=u_chrome, brightness=0.65)
            # Hero card punches forward!
            hsc = lerp(1.00, 1.16, u_punch)
            _alpha_paste_xform(frame, card_composed["neon_monster_jam"], W / 2, 446, scale=hsc)
            draw_card_bulbs(frame, W / 2, 446, cw_h * hsc, ch_h * hsc, t * 1.4, tuple(vf_theme["bulbChaseRgbA"]), tuple(vf_theme["bulbChaseRgbB"]))
            _alpha_paste_xform(frame, ts_hdr, W / 2, 46, alpha=u_chrome)
            _alpha_paste_xform(frame, btn_play_pressed if t >= 0.02 else btn_play_tbl, W / 2 - 116, 886, scale=0.96 if 0.02 <= t <= 0.14 else 1.0, alpha=u_chrome)
            _alpha_paste_xform(frame, btn_hi_tbl, W / 2 + 132, 886, alpha=u_chrome)
            # Expanding shockwave ring on PLAY press!
            if 0.00 <= t <= 0.34:
                ur = ease_out_expo(seg(t, 0.00, 0.34))
                _additive_paste(frame, fx["ring"], W / 2 - 116, 886, scale=lerp(0.45, 2.1, ur), alpha=(1.0 - ur) * 0.95, tint_rgb=(24, 242, 255))
        else:
            # Illuminated Voltage Fang Festival desktop playfield revealed behind parting curtains!
            frame = Image.new("RGBA", (W, H), (5, 7, 20, 255))
            u_rev = ease_out_cubic(seg(t, 1.04, 1.50))
            _alpha_paste_xform(frame, vf_playfield, W / 2, H / 2, scale=lerp(1.03, 1.00, u_rev))

        # Interlocking Art Deco theater curtain wings closing flush (0.44..0.78) & opening (1.04..1.50)!
        if 0.42 <= t <= 1.50:
            if t < 0.78:
                uc = ease_in_out_cubic(seg(t, 0.44, 0.78))
                lx_c = lerp(-W * 0.28, W * 0.255, uc)
                rx_c = lerp(W * 1.28, W * 0.745, uc)
            elif t < 1.04:
                lx_c, rx_c = W * 0.255, W * 0.745
            else:
                uo = ease_out_cubic(seg(t, 1.04, 1.50))
                lx_c = lerp(W * 0.255, -W * 0.30, uo)
                rx_c = lerp(W * 0.745, W * 1.30, uo)
            _alpha_paste_xform(frame, wl_s, lx_c, H / 2)
            _alpha_paste_xform(frame, wr_s, rx_c, H / 2)

        # Center seam electric glint + sparks + tasteful theme aura on curtain lock (zero white clipping)!
        if 0.68 <= t <= 1.08:
            if t <= 0.80:
                fb = ease_out_cubic(seg(t, 0.68, 0.80))
            else:
                fb = 1.0 - ease_out_cubic(seg(t, 0.80, 1.06))
            _additive_paste(frame, fx["bloom"], W / 2, H / 2, scale=4.2, alpha=fb * 0.48, tint_rgb=tuple(vf_theme["primaryRgb"]))
            _additive_paste(frame, fx["glint"], W / 2, H / 2, scale=lerp(0.4, 1.55, fb), alpha=fb * 0.82)
            _additive_paste(frame, fx["sparks"], W / 2, H / 2, scale=lerp(0.4, 1.25, fb), alpha=fb * 0.68)
        if 0.78 <= t <= 1.08:
            _alpha_paste_xform(frame, pb_frames[int(t * 14) % 4], W / 2, H / 2, scale=0.52, angle_deg=t * 360.0)

        save_jpg(frame, d3 / f"{fi + 1:04d}.jpg")
    manifest["clips"].append({
        "name": "table_launch",
        "dir": "table_launch",
        "frames": n3,
        "seconds": 1.5,
        "description": "Pressing PLAY TABLE on Voltage Fang Festival -> shockwave ring -> card punch -> interlocking curtains slam with electric seam bloom -> reveal live playfield.",
        "audio": [
            {"file": "sfx_play_start.wav", "t": 0.00, "gain": 0.95},
            {"file": "sfx_transition_curtain.wav", "t": 0.44, "gain": 0.92},
        ],
    })

    # =========================================================================
    # CLIP 4: `new_high_score` (3.0 s = 90 frames) — Starburst + Score Roll + Confetti + Initials!
    # =========================================================================
    d4 = out_dir / "new_high_score"
    d4.mkdir(parents=True, exist_ok=True)
    n4 = int(round(3.0 * fps))
    abyss_bg_pf = center_crop_resize(Image.open(TABLES_DIR / "abyss_carnival" / "preview_midgame_up.png").convert("RGB"), W, H).convert("RGBA")
    cab_im = cab_wide.resize((1020, 840), Image.Resampling.LANCZOS)
    slot_sel = Image.open(EXPORT / "initials_slot_selected.png").convert("RGBA").resize((84, 104), Image.Resampling.LANCZOS)
    slot_nrm = Image.open(EXPORT / "initials_slot_normal.png").convert("RGBA").resize((84, 104), Image.Resampling.LANCZOS)
    ic_up = Image.open(EXPORT / "btn_icon_up_normal.png").convert("RGBA").resize((46, 46), Image.Resampling.LANCZOS)
    ic_dn = Image.open(EXPORT / "btn_icon_down_normal.png").convert("RGBA").resize((46, 46), Image.Resampling.LANCZOS)
    btn_ok_in = get_btn("export/btn_play_focused.png", 250, 50, "OK", (255, 246, 180), focused=True)
    hdr_nhs = render_glyph_string(loaded_fonts, "arcade_cyan", "NEW HIGH SCORE!", 24, max_w=460, tint_rgb=(255, 242, 155), glow_rgba=(255, 215, 70, 95))
    hint_nhs = render_glyph_string(loaded_fonts, "body_ice", "TYPE A-Z OR ARROWS  -  ENTER TO CONFIRM", 13, max_w=540, tint_rgb=(180, 228, 250))

    for fi in range(n4):
        t = fi / fps
        frame = abyss_bg_pf.copy()
        u_veil = ease_out_cubic(seg(t, 0.00, 0.26))
        frame.alpha_composite(Image.new("RGBA", (W, H), (5, 8, 24, int(round(190 * u_veil)))), (0, 0))
        u_cab = ease_out_back(seg(t, 0.04, 0.34))
        _alpha_paste_xform(frame, cab_im, W / 2, H / 2, scale=lerp(0.92, 1.00, u_cab), alpha=ease_out_cubic(seg(t, 0.04, 0.24)))

        # Header + rolling score counter (clear vertical daylight above starburst & arrows!)
        if t >= 0.14:
            _alpha_paste_xform(frame, hdr_nhs, W / 2, 282, alpha=ease_out_cubic(seg(t, 0.14, 0.34)))
        if t >= 0.22:
            ur = ease_out_quart(seg(t, 0.22, 1.65))
            val = int(round(48925400 * ur))
            sc_pop = 1.0
            if 1.65 <= t <= 1.92:
                up = seg(t, 1.65, 1.92)
                sc_pop = 1.0 + 0.16 * math.sin(up * math.pi)
            elif ur < 0.99:
                sc_pop = 1.0 + 0.045 * abs(math.sin(t * 16.0))
            sc_im = render_glyph_string(loaded_fonts, "score_gold", f"{val:,}", 33, max_w=460, glow_rgba=(255, 205, 55, 115))
            _alpha_paste_xform(frame, sc_im, W / 2, 326, scale=sc_pop)

        # Starburst + Grand Champion Trophy cleanly below score and above middle UP arrow (zero overlap!)
        if t >= 0.12:
            ub = ease_out_back(seg(t, 0.12, 0.56))
            _additive_paste(frame, burst_raw, W / 2, 404, scale=0.185 * ub, alpha=0.90 * ease_out_cubic(seg(t, 0.12, 0.36)), angle_deg=(t - 0.12) * 18.0)
            _alpha_paste_xform(frame, medals[7], W / 2, 404, scale=0.35 * ub, alpha=ease_out_cubic(seg(t, 0.16, 0.38)))
        if 0.18 <= t <= 0.62:
            urn = ease_out_expo(seg(t, 0.18, 0.62))
            _additive_paste(frame, fx["ring"], W / 2, 404, scale=lerp(0.28, 1.25, urn), alpha=(1.0 - urn) * 0.88, tint_rgb=(255, 224, 90))
        if 1.63 <= t <= 2.10:
            ug = seg(t, 1.63, 2.10)
            _additive_paste(frame, fx["glint"], W / 2, 326, scale=lerp(0.28, 1.10, ease_out_cubic(ug)), alpha=math.sin(ug * math.pi) * 0.85, angle_deg=lerp(-15, 25, ug))

        # 3 Initials letter drums (`A`, `C`, `E`) + arrows + OK stagger spring-in (settled by 0.88s < 0.90s inputGuardSec!)
        for si, ch in enumerate(["A", "C", "E"]):
            ts0 = 0.42 + si * 0.06
            if t >= ts0:
                us = ease_out_back(seg(t, ts0, ts0 + 0.26))
                usa = ease_out_cubic(seg(t, ts0, ts0 + 0.18))
                sx, sy, _, _ = _rect_center_size(dt_in_els[f"initials_slot_{si}"])
                sy_anim = sy + lerp(24.0, 0.0, us)
                _, uy, _, _ = _rect_center_size(dt_in_els[f"btn_letter_up_{si}"])
                _, dy, _, _ = _rect_center_size(dt_in_els[f"btn_letter_down_{si}"])
                _alpha_paste_xform(frame, ic_up, sx, uy + lerp(24.0, 0.0, us), alpha=usa)
                s_base = slot_sel if si == 0 else slot_nrm
                _alpha_paste_xform(frame, s_base, sx, sy_anim, alpha=usa)
                if si == 0 and t > 0.90:
                    pulse_s = 0.5 + 0.5 * math.sin(t * 2.0 * math.pi * 1.25)
                    _additive_paste(frame, fx["bloom"], sx, sy_anim, scale=0.72, alpha=0.22 + 0.24 * pulse_s, tint_rgb=(255, 215, 85))
                lg = render_glyph_string(loaded_fonts, "arcade_cyan", ch, 48, tint_rgb=(255, 245, 165) if si == 0 else (200, 245, 255))
                _alpha_paste_xform(frame, lg, sx, sy_anim, alpha=usa)
                _alpha_paste_xform(frame, ic_dn, sx, dy + lerp(24.0, 0.0, us), alpha=usa)
        if t >= 0.62:
            uok = ease_out_back(seg(t, 0.62, 0.88))
            hcx, hcy, _, _ = _rect_center_size(dt_in_els["initials_hint"])
            okcx, okcy, _, _ = _rect_center_size(dt_in_els["btn_ok"])
            _alpha_paste_xform(frame, hint_nhs, hcx, hcy, alpha=ease_out_cubic(seg(t, 0.62, 0.84)))
            _alpha_paste_xform(frame, btn_ok_in, okcx, okcy + lerp(18.0, 0.0, uok), alpha=ease_out_cubic(seg(t, 0.62, 0.84)))

        # 3 cascading additive Art Deco foil confetti & sparkle bursts!
        for wt, wkind, wx_off in [(0.34, "confetti", -210), (0.38, "confetti", 210), (0.96, "sparks", -165), (1.02, "sparks", 165), (1.65, "confetti", 0)]:
            if wt <= t <= wt + 1.35:
                uw = seg(t, wt, wt + 1.35)
                wy = 340 + 135 * (uw ** 1.6)
                wa = math.sin(min(1.0, uw * 3.0) * math.pi * 0.5) * (1.0 - uw)
                _additive_paste(frame, fx[wkind], W / 2 + wx_off, wy, scale=lerp(0.65, 1.25, ease_out_cubic(uw)), alpha=wa * 0.92, angle_deg=uw * 28.0 * (1 if wx_off >= 0 else -1))

        save_jpg(frame, d4 / f"{fi + 1:04d}.jpg")
    manifest["clips"].append({
        "name": "new_high_score",
        "dir": "new_high_score",
        "frames": n4,
        "seconds": 3.0,
        "description": "New High Score celebration with rotating starburst, Grand Champion Trophy, rolling score count-up, cascading foil confetti/sparks, and Initials drums.",
        "audio": [
            {"file": "sfx_new_high_score.wav", "t": 0.00, "gain": 0.95},
            {"file": "sfx_initials_lock.wav", "t": 1.65, "gain": 0.85},
        ],
    })

    # =========================================================================
    # CLIP 5: `game_over_rank` (2.5 s = 75 frames) — Flight Academy Medal Drop + Glint Sweep!
    # =========================================================================
    d5 = out_dir / "game_over_rank"
    d5.mkdir(parents=True, exist_ok=True)
    n5 = int(round(2.5 * fps))
    fa_bg_pf = center_crop_resize(Image.open(HERE / "preview_flight_academy_desktop.png").convert("RGB"), W, H).convert("RGBA")
    go_t1 = render_glyph_string(loaded_fonts, "arcade_cyan", "GAME OVER", 28, max_w=420, tint_rgb=(255, 165, 220), glow_rgba=(255, 100, 190, 90))
    go_t2 = render_glyph_string(loaded_fonts, "body_ice", "FLIGHT ACADEMY", 14, max_w=360, tint_rgb=(150, 240, 255))
    go_t4 = render_glyph_string(loaded_fonts, "arcade_cyan", "NEW HIGH SCORE!  -  CHANCELLOR", 17, max_w=540, tint_rgb=(155, 255, 175), glow_rgba=(100, 255, 140, 80))
    go_btns = []
    for bid, asset_rel, lbl, tint, foc in [
        ("btn_play_again",  "export/btn_play_focused.png",     "PLAY AGAIN",  (255, 246, 180), True),
        ("btn_high_scores", "export/btn_menu_normal.png",      "HIGH SCORES", (210, 250, 255), False),
        ("btn_tables",      "export/btn_menu_normal.png",      "TABLES",      (210, 250, 255), False),
        ("btn_main_menu",   "export/btn_secondary_normal.png", "MAIN MENU",   (255, 208, 244), False),
    ]:
        bcx, bcy, bw, bh = _rect_center_size(dt_go_els[bid])
        go_btns.append((get_btn(asset_rel, bw, bh, lbl, tint, focused=foc), bcx, bcy))
    med_cx, med_cy, _, _ = _rect_center_size(dt_go_els["rank_medal"])

    for fi in range(n5):
        t = fi / fps
        frame = fa_bg_pf.copy()
        u_veil = ease_out_cubic(seg(t, 0.00, 0.24))
        frame.alpha_composite(Image.new("RGBA", (W, H), (5, 8, 24, int(round(190 * u_veil)))), (0, 0))
        u_cab = ease_out_back(seg(t, 0.04, 0.32))
        _alpha_paste_xform(frame, cab_im, W / 2, H / 2, scale=lerp(0.92, 1.00, u_cab), alpha=ease_out_cubic(seg(t, 0.04, 0.22)))

        if t >= 0.10:
            uh = ease_out_cubic(seg(t, 0.10, 0.30))
            _alpha_paste_xform(frame, go_t1, W / 2, 286, alpha=uh)
            _alpha_paste_xform(frame, go_t2, W / 2, 314, alpha=uh)
        if t >= 0.12:
            ur = ease_out_quart(seg(t, 0.12, 0.72))
            val = int(round(48925400 * ur))
            sc_im = render_glyph_string(loaded_fonts, "score_gold", f"{val:,}", 36, max_w=460, glow_rgba=(255, 205, 55, 115))
            _alpha_paste_xform(frame, sc_im, W / 2, 348)
        if t >= 0.34:
            _alpha_paste_xform(frame, go_t4, W / 2, 382, alpha=ease_out_cubic(seg(t, 0.34, 0.56)))

        if t >= 0.38:
            ub = ease_out_back(seg(t, 0.38, 0.76))
            _additive_paste(frame, burst_raw, med_cx, med_cy, scale=0.23 * ub, alpha=0.92 * ease_out_cubic(seg(t, 0.38, 0.60)), angle_deg=(t - 0.38) * 14.0)
        if t >= 0.36:
            um = ease_out_back(seg(t, 0.36, 0.72), overshoot=1.55)
            uma = ease_out_cubic(seg(t, 0.36, 0.56))
            my = med_cy + lerp(-72.0, 0.0, um)
            msc = lerp(1.42, 1.00, um) * 0.44
            _alpha_paste_xform(frame, medals[6], med_cx, my, scale=msc, alpha=uma)
        if 0.66 <= t <= 1.08:
            urn = ease_out_expo(seg(t, 0.66, 1.08))
            _additive_paste(frame, fx["ring"], med_cx, med_cy, scale=lerp(0.35, 1.55, urn), alpha=(1.0 - urn) * 0.95, tint_rgb=(255, 215, 75))
        if 0.78 <= t <= 1.34:
            ug = ease_in_out_sine(seg(t, 0.78, 1.34))
            gx = med_cx + lerp(-34.0, 34.0, ug)
            gy = med_cy + lerp(28.0, -28.0, ug)
            ga = math.sin(ug * math.pi)
            _additive_paste(frame, fx["glint"], gx, gy, scale=0.26 + 0.36 * ga, alpha=ga * 0.72, angle_deg=lerp(-18, 26, ug))
            _additive_paste(frame, fx["sparks"], med_cx, med_cy, scale=lerp(0.55, 1.15, ug), alpha=ga * 0.42)

        # Action buttons stagger spring-in strictly complete at 1.105s < 1.12s gameOverInputGuardSec!
        for bi, (bim, bx_c, by_c) in enumerate(go_btns):
            bs = 0.70 + bi * 0.055
            if t >= bs:
                ub = ease_out_back(seg(t, bs, bs + 0.24))
                uba = ease_out_cubic(seg(t, bs, bs + 0.16))
                _alpha_paste_xform(frame, bim, bx_c, by_c + lerp(22.0, 0.0, ub), alpha=uba)

        save_jpg(frame, d5 / f"{fi + 1:04d}.jpg")
    manifest["clips"].append({
        "name": "game_over_rank",
        "dir": "game_over_rank",
        "frames": n5,
        "seconds": 2.5,
        "description": "Flight Academy Game Over with score count-up, Art Deco Chancellor Rank Medallion drop + shockwave ring + metallic glint sweep, and staggered button spring-in synchronized with inputGuardSec.",
        "audio": [
            {"file": "sfx_game_over_curtain.wav", "t": 0.00, "gain": 0.85},
            {"file": "vo_game_over", "t": 0.05, "gain": 0.95},
            {"file": "sfx_page_turn.wav", "t": 0.72, "gain": 0.45},
            {"file": "sfx_rank_up.wav", "t": 1.55, "gain": 0.90, "condition": "newRankAchieved"},
            {"file": "vo_rank_up", "t": 1.55, "gain": 0.95, "condition": "newRankAchieved", "queueAfterCurrentVoice": True},
        ],
    })

    manifest["clips"].append(render_htp_switch_clip())

    (out_dir / "motion.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(f"Rendered motion reference clip(s) -> {len(manifest['clips'])} clips listed in motion.json!")


if __name__ == "__main__":
    import argparse
    import build_interface as bi

    ap = argparse.ArgumentParser()
    ap.add_argument("--masters-dir", required=True)
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--fps", type=int, default=30)
    ap.add_argument("--only-clip", default=None, help="Optional single clip name to re-render (e.g. how_to_play_switch)")
    args = ap.parse_args()

    masters_root = Path(args.masters_dir)
    ui_doc = json.loads((HERE / "ui.json").read_text(encoding="utf-8"))
    fonts = bi.build_glyph_sheets(masters_root / "interface")
    import menu_builder as mb
    helpers = {
        "trim_alpha": bi.trim_alpha,
        "clean_alpha": bi.clean_alpha,
        "slice_grid_bands": bi.slice_grid_bands,
        "save_stripped_png": bi.save_stripped_png,
        "center_crop_resize": bi.center_crop_resize,
        "render_glyph_string": bi.render_glyph_string,
        "paste_centered": bi.paste_centered,
    }
    fonts["body_ice"] = mb.build_body_glyph_font(masters_root / "interface" / "menus", EXPORT / "glyphs_metrics.json", helpers)
    render_motion_sequences(ui_doc, Path(args.out_dir), fonts, helpers, fps=args.fps, only_clip=args.only_clip)
