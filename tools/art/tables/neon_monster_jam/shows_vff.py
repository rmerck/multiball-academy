#!/usr/bin/env python3
"""
Voltage Fang Festival (`neon_monster_jam`) — 100% Original Rooftop Sound-Clash & Live Concert
Ruleset, 120 Hz Zero-Popup LED Status Board Presentation, Moments, Unified Messages,
How-To-Play & Show Choreography.

Imported by `make_layout_guide.py` to populate:
  - `layout.json["presentation"]` (120 Hz + `show_overlap_policy.json` v2.0 + zero playfield popups
    + Wide Panel & Portrait Strip LED Status Board choreography + Reduce Motion)
  - `layout.json["rules"]` (Live Crowd Decibel Meter 0..120 dB, 4 Playfield-Triggered Festival Acts,
    3-Hit Pyro Skyline Detonation, Variable 2-to-4-Ball Kaiju Feeding Frenzy, 5-Ball Rooftop Meltdown,
    Soundcheck Skill Shot, Stage Tech Backstage Perks, complete 63-lamp `lampStates`)
  - `layout.json["momentValues"]`, `layout.json["moments"]`, `layout.json["quietOnPurpose"]`
  - `layout.json["messages"]` (100% unified with LED Status Board shows, live `{values}` only, ZERO fixed numbers)
  - `layout.json["howToPlay"]` (5 crisp pages, title <= 28 chars, text <= 369 chars)
  - `layout.json["shows"]` (every moment & switch has its own accurate, unique-timed 120 Hz show, ZERO playfield popups)
"""

ALL_FLASHERS = [
    "flasher_roof_left", "flasher_kaiju_top", "flasher_vinyl_top",
    "flasher_amp_left", "flasher_vuk_right", "flasher_solo_left",
    "flasher_scoop_r", "flasher_eq_crown", "flasher_sling_r",
]


def build_presentation() -> dict:
    return {
        "schemaVersion": "2.2",
        "targetFps": 120,
        "frameBudgetMs": 8.0,
        "ringCenter": [250.0, 480.0],
        "ringGroup": "stage_lights",
        "playfieldPopupsEnabled": False,
        "backgroundTransparency": {
            "enabled": True,
            "mode": "alpha_over_surround",
            "assets": [
                "export/background.png",
                "export/background_hi.png",
                "export/background_lit.png",
                "export/background_lit_hi.png",
            ],
            "note": "Pixels outside the sculpted Flying-V electric-guitar cabinet frame and lower-right vacuum-tube amplifier cutaway are transparent (alpha=0) so the rooftop festival surround renders seamlessly around the table silhouette on every device.",
        },
        "gpuNotes": "Batch additive lamp and flasher blooms into a single half-res additive pass; route 100% of text, score awards, and animated callout graphics to the 120 Hz LED Status Board so the playfield stays completely unobstructed at locked 120 Hz.",
        "overlap": {
            "policyFile": "../../interface/show_overlap_policy.json",
            "popup": "disabled_all_callouts_on_led_hud",
            "giReleaseSec": 0.30,
            "giReleaseEasing": "easeOutQuad",
            "giRestoresTo": "liveGameState.baseGI",
            "lampReleaseSec": 0.18,
            "lampRestoresTo": "rules.lampStates",
            "toyReleaseSec": 0.22,
            "toyRestoresTo": "livePhysicalToyState",
            "sameFrameWindowSec": 0.12,
            "sameFrameCoalescing": [
                {"winner": "mode_start:meltdown", "suppresses": ["enter:hole_*", "mode_complete:*", "multiball_start:*"]},
                {"winner": "multiball_start:*", "suppresses": ["lock:kaiju_fed", "enter:hole_*", "rail:*"]},
                {"winner": "bonus:skyline_detonation", "suppresses": ["hit:rising_pyro_riser", "sunk:rising_pyro_riser"]},
                {"winner": "jackpot:festival_immortal", "suppresses": ["jackpot:fuse_blow", "rail:*", "enter:hole_*"]},
                {"winner": "jackpot:kaiju_super", "suppresses": ["jackpot:kaiju_feedback", "enter:hole_kaiju_mouth", "combo:*"]},
                {"winner": "jackpot:*", "suppresses": ["rail:*", "combo:step"]},
                {"winner": "combo:voltage_shred", "suppresses": ["rail:*", "combo:step"]},
                {"winner": "mode_complete:*", "suppresses": ["mode:blackout_step", "mode:drum_thunder_wave", "rail:*", "enter:hole_*"]},
                {"winner": "mode_start:*", "suppresses": ["bank:*", "enter:hole_*"]},
                {"winner": "bonus:backstage_perk", "suppresses": ["enter:hole_soundboard_scoop"]},
                {"winner": "skill_shot:*", "suppresses": ["enter:roll_*", "enter:hole_stage_vuk", "spin:*"]},
                {"winner": "tilt", "suppresses": ["tilt:warn_1", "tilt:warn_2", "nudge"]},
            ],
        },
        "giBaseline": {
            "attract": 0.45,
            "ballAtPlunger": 0.44,
            "decibel1x": 0.50,
            "decibel2x": 0.58,
            "modeActive": 0.66,
            "decibel4x": 0.68,
            "decibel6x": 0.78,
            "decibel10xOverdrive": 0.90,
            "blackoutAct": 0.16,
            "multiball": 0.82,
            "meltdownWizard": 0.94,
            "tiltLocked": 0.08,
            "gameOver": 0.24,
            "transitionEasing": "easeInOutSine",
        },
        "lampRendering": {
            "unlitAlpha": 0.0,
            "litAlpha": 0.98,
            "litBrightness": 1.38,
            "additiveBloom": True,
            "bloomRadiusMultiplier": 1.25,
            "bloomStrength": 0.72,
            "maxLargeFlashHz": 2.2,
            "ratesHz": {"blink_slow": 1.2, "blink_fast": 2.0, "pulse_smooth": 1.2},
            "namedColors": {"amber": "#FFB830"},
            "defaultEasing": "easeOutCubic",
        },
        "flasherRendering": {
            "unlitScale": 0.85,
            "litScale": 1.22,
            "additiveStarburst": True,
            "defaultBloomRadiusUnits": 92.0,
            "peakGain": 0.95,
            "attackMs": 26,
            "releaseMs": 185,
            "defaultEasing": "easeOutCubic",
        },
        "ballTrails": {
            "decibel1x": {"enabled": True, "lengthSamples": 8, "color": "blue", "alpha": 0.34},
            "decibel2x": {"enabled": True, "lengthSamples": 10, "color": "cyan", "alpha": 0.50},
            "decibel4x": {"enabled": True, "lengthSamples": 12, "color": "purple", "alpha": 0.66},
            "decibel6x": {"enabled": True, "lengthSamples": 14, "color": "yellow", "alpha": 0.78},
            "decibel10x": {"enabled": True, "lengthSamples": 16, "color": "red", "alpha": 0.86},
            "meltdown": {"enabled": True, "lengthSamples": 18, "color": "gold", "alpha": 0.92},
        },
        "cameraShake": {
            "maxAmplitudeUnits": 9.5,
            "dampingDecay": 3.4,
            "defaultFreqHz": 26.0,
            "disabledInReduceMotion": True,
        },
        "playfieldPopups": {
            "enabled": False,
            "policy": "DISABLED across Voltage Fang Festival. Zero floating score numbers or banners ever appear over the playfield. All live scores, awards, Decibel surges, Festival Acts, Pyro countdowns, Multiball intros, Jackpots, and Finale callouts render exclusively on the 120 Hz LED Status Board (wide hud_panel or compact portrait hud_strip), keeping the neon rooftop art, animated toys, and gleaming chrome pinballs 100% unobstructed.",
        },
        "hudChoreography": {
            "role": "120 Hz Concert LED Status Board (DMD-style) owning 100% of scores, awards, mode callouts, timers, color wipes, and animated concert sprite backdrops on both wide panels and compact portrait strips.",
            "scoreRollEasing": "easeOutCubic",
            "scorePopScale": 1.15,
            "scorePopMs": 260,
            "tubePulseMaxHz": 2.2,
            "jewelStepHz": 5.0,
            "twoLineTakeover": True,
            "contrastRule": {
                "minTitleContrastRatio": 12.0,
                "minSubtitleContrastRatio": 10.0,
                "backdropFill": "#030610D9",
                "titleCoreColor": "#FFFDF5",
                "subtitleCoreColor": "#FFF4A6",
                "tickerCoreColor": "#D6FCFF",
                "neverSameHueFillBehindText": True,
            },
            "widePanelMessageWindow": "open_unbroken_dark_glass_y_0.548_to_0.754",
            "widePanelLine1YNorm": 0.578,
            "widePanelLine2YNorm": 0.632,
            "widePanelMaxCharsPerLine": 20,
            "widePanelReplacesScoreOnTakeover": True,
            "widePanelTakeoverAllWindows": True,
            "portraitStripContainer": "hud_strip_center_bay",
            "portraitStripStatusContainer": "hud_strip_status_bay",
            "portraitStripMaxCharsPerLine": 16,
            "portraitStripSubtitleMaxChars": 18,
            "portraitStripBadgeMaxChars": 9,
            "stripSingleLinePerBayOnly": True,
            "minStripGlyphHeightPt": 10.0,
            "maxSingleStripTakeoverSec": 1.8,
            "maxContinuousScoreHiddenSec": 3.6,
            "scoreRevealBreatherSec": 1.2,
            "tier5to6SinglePhase": True,
            "tier7to11PhaseSplitRatio": 0.50,
            "phaseSplitSec": 0.90,
            "bonusDurationSec": 2.2,
            "bonusSkippableByFlipper": True,
            "noMessageShowRule": "Shows without a hud track leave the LED Status Board message bay untouched and never render internal show IDs.",
            "portraitStripScoreReplacePolicy": "Tiers 1-4 keep score live (replacesScore: false). Portrait strips ALWAYS render single-line >= 10.0 pt caps per bay (never stacked micro-lines): Left Bay shows stripTitle (<=16 chars) for 0.90 s then flips cleanly to stripSubtitle (<=18 chars) while Right Bay holds stripBadge (<=9 chars) for <=1.8 s, enforcing a mandatory 1.2 s score breather after at most 3.6 s continuous hidden score.",
            "transitions": {
                "wipe_left":     {"enterSec": 0.20, "exitSec": 0.16, "easing": "easeOutCubic"},
                "zoom_slam":     {"enterSec": 0.22, "exitSec": 0.16, "scalePeak": 1.18, "easing": "easeOutBack"},
                "iris_burst":    {"enterSec": 0.24, "exitSec": 0.18, "easing": "easeOutQuart"},
                "vertical_flip": {"enterSec": 0.18, "exitSec": 0.16, "easing": "easeOutCubic"},
                "fade":          {"enterSec": 0.16, "exitSec": 0.14, "easing": "easeOutQuad"},
            },
            "boardAnimations": {
                "eq_spectrum_wave":      {"sheet": "inserts", "frame": "eq_bar", "motion": "bouncing_120hz_equalizer_bars"},
                "needle_drop_wave":      {"sheet": "toy_vinyl_platter", "frame": "platter", "motion": "vinyl_groove_flash_spin"},
                "blackout_lightning":    {"sheet": "flashers_and_fx", "frame": "fx_spark_3", "motion": "cyan_gold_breaker_arc_wipe"},
                "vinyl_spin_78rpm":      {"sheet": "toy_vinyl_platter", "frame": "platter", "motion": "continuous_78rpm_reverse_spin_with_tonearm"},
                "drum_thunder_cheer":    {"sheet": "char_yellow_drummer", "frame": "encore_cheer", "motion": "drummer_cheer_shockwave_pulse"},
                "kaiju_roar_spotlight":  {"sheet": "toy_kaiju_head", "frame": "head_canopy", "motion": "kaiju_head_with_opening_jaw_crimson_flare"},
                "pyro_tower_blast":      {"sheet": "toy_rising_pyro", "frame": "pyro_up_hit", "motion": "hex_pyro_canister_firework_burst"},
                "meltdown_encore_finale":{"sheet": "char_blue_guitarist", "frame": "encore_cheer", "motion": "twin_band_monsters_fuse_countdown_fireworks"},
                "riff_pick_shred":       {"sheet": "captive_guitar_pick", "frame": "hit_flare", "motion": "crystal_pick_comet_streak"},
                "amp_short_static":      {"sheet": "flashers_and_fx", "frame": "fx_spark_2", "motion": "red_tube_overload_flicker"},
            },
        },
        "continuousToyMotion": {
            "toy_vinyl_turntable": {
                "rpmByDecibelTier": [14.0, 24.0, 36.0, 48.0, 78.0],
                "vinylDuelRpm": 78.0,
                "attractRpm": 24.0,
                "spinAccelEasing": "easeOutCubic",
                "tonearmRestDeg": 0.0,
                "tonearmActiveDeg": 22.0,
                "tonearmEasing": "easeInOutSine",
            },
            "toy_kaiju_singer": {
                "headBobUnits": 2.0,
                "headBobHz": 0.65,
                "jawClosedDeg": 0.0,
                "jawOpenDeg": 44.0,
                "jawOpenMs": 250,
                "jawOpenEasing": "easeOutBack",
                "jawCloseMs": 160,
                "jawCloseEasing": "easeInCubic",
                "throatSpinDegPerSec": 84.0,
                "staysOpenDuringKaijuFeedbackMultiball": True,
            },
        },
        "reduceMotion": {
            "disableCameraShake": True,
            "shakeScale": 0.0,
            "replaceHardFlashWithSineFade": True,
            "maxFlashHz": 1.2,
            "minIntervalBetweenPulsesSec": 0.72,
            "attractChaseReplacedByBreathHz": 0.45,
            "hudTransition": "fade_0_16s",
            "boardAnimationScale": 0.25,
            "fxScaleMotion": "fade_in_place_fixed_scale_1_0",
            "turntableSpinScale": 0.35,
            "maxTurntableRpmReduceMotion": 16.0,
            "tonearmMotion": "smooth_fade_transition",
            "keepAllGameplayFeedbackClear": True,
        },
    }


def build_rules() -> dict:
    """100% original Rooftop Sound-Clash & Live Festival rules — ZERO code-invented defaults."""
    return {
        "ballsPerGame": 3,
        "ballSaveSeconds": {
            "ballStart": 13.0,
            "vinylDuelMultiball": 12.0,
            "kaijuFeedbackMultiball": 14.0,
            "meltdownWizard": 18.0,
            "pyroSingleBallBonus": 10.0,
            "pauseWhileInPlunger": True,
        },
        "savePostSeconds": {
            "drumThunderStart": 14.0,
            "backstagePerk4": 15.0,
            "meltdownWizard": 18.0,
        },
        "holeHoldMs": {"hole_kaiju_mouth": 640, "hole_stage_vuk": 320, "hole_soundboard_scoop": 780},
        "dropBankResets": {
            "rok": ["bank_complete", "new_ball"],
            "note": "ZERO drop-target pocket on Voltage Fang Festival! Rex Decibel's Kaiju Mouth stays physically open on stage; direct mouth shots charge Vocal Roar (1..3) or completing A-M-P/Solo opens the 18 s Kaiju Feeding Window, and jaw stays OPEN (44 deg) throughout Kaiju Feedback Multiball!",
        },
        "tilt": {"warningsBeforeTilt": 2, "forgiveOneWarningEverySec": 5.0, "clearsBonus": True, "cancelsBallSave": True},
        "characterCheerBehavior": {
            "singleHitOrRampHoldMs": 1400,
            "multiballAndWizardToggleHz": 1.8,
            "appliesTo": ["char_blue_guitarist", "char_yellow_drummer"],
        },
        "decibelMeter": {
            "range": [0, 120],
            "idleGraceSec": 4.0,
            "decayPerSec": 1.5,
            "pauseWhileInPlungerOrScoop": True,
            "gains": {
                "drumBumper": 2, "slingshot": 1, "rollover": 2, "standup": 3,
                "dropTarget": 4, "spinnerHalfTurn": 1, "captivePick": 12,
                "ramp": 10, "needleDropSkill": 30, "vukSoundcheckSkill": 45,
                "backstageSurgePerk": 35, "pyroSingleBallBonus": 30,
            },
            "tiers": [
                {"minDb": 0,   "mult": 1,  "turntableRpm": 14.0, "label": "WARMUP"},
                {"minDb": 50,  "mult": 2,  "turntableRpm": 24.0, "label": "LOUD"},
                {"minDb": 85,  "mult": 4,  "turntableRpm": 36.0, "label": "ROARING"},
                {"minDb": 110, "mult": 6,  "turntableRpm": 48.0, "label": "SHREDDING"},
                {"minDb": 120, "mult": 10, "turntableRpm": 78.0, "label": "OVERDRIVE", "holdSec": 18.0, "coolToDb": 95},
            ],
            "pyroAutoRiseDb": 100,
            "kickbackAutoArmDb": 75,
        },
        "skillShot": {
            "name": "Turntable Needle Drop / Soundcheck",
            "cycleHz": 1.25,
            "needleDropPoints": 850000,
            "needleDropDb": 30,
            "vukBullseyePoints": 1600000,
            "vukBullseyeDb": 45,
            "vukBullseyeOpensKaijuJaw": True,
        },
        "festivalActs": {
            "act_1_blackout": {
                "name": "Blackout Circuit Breaker",
                "trigger": "Complete BOTH exposed R-O-K 3-drop circuit breakers and A-M-P standup bank (in any order, untimed).",
                "timed": False,
                "breakersRequired": 3,
                "breakerShots": ["ramp_crowd_surf", "captive_guitar_pick", "ramp_guitar_fretboard"],
                "breakerHitBasePoints": 600000,
                "playfieldSurgeMult": 3,
                "completionPoints": 3200000,
                "completionLamp": "lamp_mode_amp_overload",
            },
            "act_2_vinyl_duel": {
                "name": "Vinyl Scratch Duel",
                "trigger": "Spin spinner_vinyl_record + spinner_left_lightning across RPM tiers (33 -> 45 -> 78 RPM, 20 total spins; completing DJ speakers jumps +1 tier).",
                "rpmMilestones": [7, 14, 20],
                "startBalls": 2,
                "maxBallsWithSpeakerAdd": 3,
                "speakerPairInjectsThirdBall": True,
                "reverseJackpotPoints": 1400000,
                "alternatingDoubleWindowSec": 6.0,
                "doubleReverseJackpotPoints": 2800000,
                "jackpotsToCompleteAct": 2,
                "completionPoints": 2400000,
                "completionLamp": "lamp_mode_vinyl_scratch",
            },
            "act_3_drum_thunder": {
                "name": "Stomp-Pit Drum Thunder",
                "trigger": "12 cumulative hits in the 3-bumper Sweeping Drum Crescent (untimed, progress carries across balls).",
                "timed": False,
                "waves": [
                    {"wave": 1, "hits": 8,  "award": 900000},
                    {"wave": 2, "hits": 10, "award": 1800000},
                    {"wave": 3, "hits": 12, "award": 3600000},
                ],
                "drumHitPointsDuringAct": 145000,
                "completionLamp": "lamp_mode_drum_solo",
            },
            "act_4_kaiju_frenzy": {
                "name": "Kaiju Roar Feeding Frenzy",
                "trigger": "3 direct Vocal Roar shots into open hole_kaiju_mouth OR complete A-M-P / 3-Stage Solo Bank / VUK Soundcheck to open Rex's jaw for an 18 s Feeding Window.",
                "vocalChargesRequired": 3,
                "vocalChargePoints": 160000,
                "feedingWindowSec": 18.0,
                "maxBallsFed": 3,
                "feedPointsEach": 350000,
                "autoLaunchAfterEachFeed": True,
                "multiballBallCountFormula": "ballsFed + 1 (2-ball, 3-ball, or 4-ball Kaiju Feedback Multiball)",
                "jawStaysOpenDuringMultiball": True,
                "feedbackJackpotBase": 1600000,
                "feedbackJackpotStep": 400000,
                "jackpotsPerMouthSuper": 2,
                "mouthSuperJackpot": 5200000,
                "completionPoints": 2600000,
                "completionLamp": "lamp_mode_guitar_shred",
            },
        },
        "pyroRiser": {
            "id": "rising_pyro_riser",
            "riseSeconds": 0.36,
            "holdSeconds": 24.0,
            "reboundImpulse": 710.0,
            "trigger": "Crowd Decibel Meter crosses 100 dB OR start of any Multiball.",
            "pausesInMultiball": False,
            "retriggerWhileUpAddsSec": 8.0,
            "maxHoldSec": 24.0,
            "resetsOnBallDrain": True,
            "canistersToDetonate": 3,
            "hitPoints": [650000, 1100000, 5500000],
            "detonationExtraMultiball": "Instant Add-a-Ball (+1 live ball)",
            "detonationExtraSingleBall": "+30 dB Crowd Surge + 10 s Ball Save",
            "completionLamp": "lamp_mode_stage_dive",
            "canisterLamps": ["lamp_roll_stage_1", "lamp_roll_stage_2", "lamp_roll_stage_3"],
        },
        "grandFinale": {
            "name": "Headliner Rooftop Meltdown",
            "qualification": "Complete all 4 Festival Acts + at least 1 Skyline Detonation (lights lamp_wizard_encore at hole_soundboard_scoop or hole_kaiju_mouth).",
            "balls": 5,
            "timed": False,
            "endsWhenBallsReach": 1,
            "ballSaveSec": 18.0,
            "fusesToBlow": 8,
            "perFusePoints": 2200000,
            "festivalImmortalPoints": 18000000,
            "encoreOverloadLapPoints": 3500000,
        },
        "backstagePass": {
            "litBy": "Completing A-M-P OR 3-Stage Solo Bank (target_solo_1..3).",
            "scoopPriorityOrder": [
                "1_start_headliner_rooftop_meltdown_if_lit",
                "2_collect_extra_ball_if_lit",
                "3_award_cycling_stage_tech_perk_if_lit",
                "4_base_soundboard_award_50000",
            ],
            "perksCycle": [
                {"step": 1, "name": "+35 DB SURGE",      "points": 450000,  "effect": "add_35_db"},
                {"step": 2, "name": "TURBO VINYL 78",    "points": 600000,  "effect": "vinyl_78rpm_2x_spinners_20s"},
                {"step": 3, "name": "OPEN KAIJU JAW",    "points": 750000,  "effect": "open_kaiju_jaw_18s_window"},
                {"step": 4, "name": "SHIELD + BONUS X",  "points": 500000,  "effect": "post_15s_and_advance_bonus_x"},
                {"step": 5, "name": "EXTRA BALL LIT",    "points": 2200000, "effect": "light_extra_ball_else_2200000"},
            ],
            "sixthPlusWrapBonusStep": 500000,
        },
        "kickback": {
            "startsLitOnBall1": False,
            "armedBy": ["complete_target_solo_bank", "reach_75_db_crowd_meter"],
            "impulse": 1360.0,
        },
        "extraBall": {
            "maxPerGame": 2,
            "litBy": ["complete_2_festival_acts", "complete_2_skyline_detonations", "backstage_perk_5"],
            "collectAt": "hole_soundboard_scoop",
        },
        "points": {
            "bumperBase": 6000,
            "slingshot": 2500,
            "kaijuChargeHit": 18000,
            "kaijuChargeFull": 160000,
            "dropRokEach": 18000,
            "dropRokBank": 180000,
            "standupAmpEach": 12000,
            "standupAmpBank": 320000,
            "standupSoloEach": 12000,
            "standupSoloBank": 380000,
            "standupSpeakerEach": 14000,
            "standupSpeakerPair": 360000,
            "rolloverBase": 5000,
            "rolloverStageSet": 140000,
            "spinnerPerHalfTurn": 3000,
            "captivePickBase": 40000,
            "rampGuitarBase": 85000,
            "rampCrowdSurfBase": 85000,
            "holeStageVukDirect": 35000,
            "holeSoundboardBase": 50000,
            "comboSteps": [250000, 600000, 1200000, 2400000],
            "comboWindowSec": 4.5,
        },
        "endOfBallBonus": {
            "perRamp": 18000,
            "perActStep": 12000,
            "perDropTarget": 6000,
            "perStandupTarget": 4000,
            "perRollover": 2500,
            "perDrumBumper": 1200,
            "perPyroSlam": 40000,
            "perKaijuFeed": 30000,
            "multipliers": [1, 2, 3, 5, 7, 9],
            "advancedBy": ["roll_stage_1_2_3_complete_when_pyro_down", "bank_rok_complete", "backstage_perk_4"],
        },
        "lampStates": {
            "group:amp_skill": "cycle_1.25Hz_yellow_while_ball_in_plunger_else_off",
            "group:plunger_chase": "bottom_up_0.11s_chase_while_ball_in_plunger_else_off",
            "group:shot_arrows": "pulse_2.0Hz_when_breaker_jackpot_or_fuse_lit_steady_when_combo_ready_else_off",
            "group:shot_pips": "steady_when_shot_hit_count_reaches_pip_index_this_ball_else_off",
            "group:eq_left": "steady_when_corresponding_festival_act_or_skyline_detonation_complete_pulse_1.8Hz_while_active",
            "group:eq_right": "live_decibel_bar_lit_at_50_75_95_110_120_dB_pulse_2.0Hz_during_120dB_overdrive",
            "group:wizard": "pulse_2.0Hz_gold_when_headliner_rooftop_meltdown_qualified_or_active_else_off",
            "group:locks": "steady_red_per_ball_fed_in_kaiju_window_pulse_2.0Hz_while_feeding_window_open_else_off",
            "group:kaiju_charge": "steady_yellow_per_vocal_roar_charge_1_to_3_in_front_of_open_kaiju_mouth_pulse_when_window_ready",
            "group:bank_rok": "steady_red_for_each_standing_rok_drop_off_when_down",
            "group:bank_amp": "steady_yellow_for_each_hit_amp_target_pulse_when_1_left",
            "group:bank_solo": "steady_blue_for_each_hit_solo_target_pulse_when_1_left",
            "group:bank_speaker": "steady_purple_for_each_hit_dj_speaker_pulse_during_vinyl_duel",
            "group:stage_lights": "when_pyro_up_shows_3_armed_canisters_gold_when_pyro_down_shows_roll_stage_progress_blue",
            "group:lower_lanes": "steady_0.60_during_play_flash_1.0_for_0.35s_when_crossed",
            "group:kickback": "steady_yellow_when_kickback_amp_left_armed_else_off",
            "group:ball_save": "pulse_2.0Hz_red_during_ball_save_slow_fade_last_3s_else_off",
            "group:extra_ball": "pulse_2.0Hz_gold_when_extra_ball_or_backstage_pass_lit_at_soundboard_else_off",
            "group:jackpots": "pulse_2.0Hz_gold_when_kaiju_mouth_super_or_festival_immortal_lit_else_off",
            "group:vinyl": "steady_purple_at_45_or_78_rpm_pulse_2.0Hz_during_vinyl_scratch_duel_else_off",
            "group:captive": "steady_blue_when_breaker_or_decibel_boost_ready_else_off",
            "group:kaiju": "pulse_2.0Hz_red_whenever_kaiju_jaw_is_open_for_feeding_or_mouth_super_else_off",
        },
    }


def build_moment_values() -> dict:
    return {
        "db": "live Crowd Decibel Meter reading (0 to 120)",
        "rpm": "live Vinyl Turntable speed (14, 24, 33, 45, or 78)",
        "fuses": "Rooftop Amp Fuses remaining in Headliner Rooftop Meltdown (8 down to 0)",
        "fed": "number of balls fed into Kaiju Mouth during the 18 s Feeding Window (1 to 3)",
        "perk": "name of the Stage Tech Backstage Perk awarded at the Soundboard Scoop",
        "wave": "current Stomp-Pit Drum Thunder percussion wave (1, 2, or 3)",
        "canisters": "Pyro Canisters armed on the Rising Pyro Amp-Tower (0 to 3)",
    }


def build_moments() -> list[dict]:
    """Every unique moment on Voltage Fang Festival (the 17 shared moments live in moments.json)."""
    return [
        {"event": "skill_shot:needle_drop",         "when": "plunge hits the cycling needle-drop rollover or vinyl spinner",               "values": ["points", "db"]},
        {"event": "skill_shot:vuk_bullseye",        "when": "plunge rebounds straight into hole_stage_vuk before any flipper",             "values": ["points", "db"]},
        {"event": "mode:decibel_up",                "when": "live Crowd Decibel Meter crosses 50, 85, or 110 dB",                          "values": ["db", "mult"]},
        {"event": "mode:decibel_overdrive",         "when": "live Crowd Decibel Meter hits 120 dB (10X Overdrive for 18 s)",               "values": ["db", "mult", "seconds"]},
        {"event": "mode:decibel_cool",              "when": "120 dB Overdrive cools or idle decay drops a Decibel multiplier tier",        "values": ["db", "mult"]},
        {"event": "combo:step",                     "when": "2-way, 3-way, or 4-way Riff Combo within 4.5 s",                              "values": ["count", "points"]},
        {"event": "combo:voltage_shred",            "when": "5-way+ Voltage Shred Combo within 4.5 s",                                     "values": ["count", "points"]},
        {"event": "lock:kaiju_charge",              "when": "direct shot into open hole_kaiju_mouth builds Vocal Roar Charge (1 to 3)",        "values": ["points", "left"]},
        {"event": "bank:rok",                       "when": "R-O-K drop bank completed, bonus multiplier advances",                        "values": ["points", "bonus_x"]},
        {"event": "bank:amp",                       "when": "A-M-P standup bank completed, lights Backstage Pass and opens Kaiju jaw",     "values": ["points", "db"]},
        {"event": "bank:solo",                      "when": "3-Stage Solo Bank completed, arms Kickback and lights Backstage Pass",        "values": ["points"]},
        {"event": "bank:speakers",                  "when": "both DJ Booth Speakers hit, jumping Vinyl RPM tier (or 3rd ball in Duel)",    "values": ["points", "rpm"]},
        {"event": "bank:stage_lights",              "when": "all 3 mid-stage spotlight rollovers lit while Pyro Tower is down",            "values": ["points", "bonus_x"]},
        {"event": "kickback_lit",                   "when": "left outlane Amp Kickback is armed by Solo bank or 75 dB surge",              "values": []},
        {"event": "post_up",                        "when": "center Encore Save Post rises",                                               "values": ["seconds"]},
        {"event": "post_down",                      "when": "center Encore Save Post retracts",                                            "values": []},
        {"event": "diverter_open",                  "when": "upper-right truss diverter swings open toward the DJ deck",                   "values": []},
        {"event": "backstage_lit",                  "when": "Backstage Pass is lit at hole_soundboard_scoop",                              "values": []},
        {"event": "bonus:backstage_perk",           "when": "Stage Tech Backstage Perk collected at hole_soundboard_scoop",                "values": ["perk", "points"]},
        {"event": "mode_start:blackout",            "when": "Act 1 Blackout Circuit Breaker starts after J-A-M + R-O-K drops",             "values": ["left"]},
        {"event": "mode:blackout_step",             "when": "one circuit breaker shot flipped during Blackout",                            "values": ["points", "left"]},
        {"event": "mode_complete:blackout",         "when": "all 3 circuit breakers flipped and rooftop power restored",                   "values": ["points"]},
        {"event": "mode:vinyl_rpm_up",              "when": "spinner count crosses 33 or 45 RPM milestone toward Vinyl Scratch Duel",      "values": ["rpm", "left"]},
        {"event": "multiball_start:vinyl_duel",     "when": "78 RPM reached, launching 2-ball Vinyl Scratch Duel Multiball",               "values": ["balls", "rpm"]},
        {"event": "jackpot:vinyl_reverse",          "when": "Reverse-Spin Jackpot scored on a ramp during Vinyl Scratch Duel",             "values": ["points"]},
        {"event": "jackpot:vinyl_double",           "when": "alternating Double Reverse Jackpot scored within 6 s in Vinyl Scratch Duel",  "values": ["points"]},
        {"event": "add_ball",                       "when": "an extra live ball joins an active multiball (speakers or Pyro Detonation)",  "values": ["balls"]},
        {"event": "mode_complete:vinyl_duel",       "when": "2 Reverse Jackpots scored, completing Act 2 Vinyl Scratch Duel",              "values": ["points"]},
        {"event": "mode_start:drum_thunder",        "when": "Act 3 Stomp-Pit Drum Thunder starts after 12 drum bumper hits",               "values": ["wave", "left"]},
        {"event": "mode:drum_thunder_wave",         "when": "a Drum Thunder percussion wave clears and escalates",                         "values": ["wave", "points", "left"]},
        {"event": "mode_complete:drum_thunder",     "when": "Wave 3 Lightning Crescendo clears Act 3 Stomp-Pit Drum Thunder",              "values": ["points"]},
        {"event": "lock:kaiju_open",                "when": "Kaiju jaw opens wide for the 18 s Feeding Window",                            "values": ["seconds"]},
        {"event": "lock:kaiju_fed",                 "when": "a ball is swallowed during the open 18 s Kaiju Feeding Window",               "values": ["fed", "points", "seconds"]},
        {"event": "multiball_start:kaiju_feedback", "when": "Kaiju Feedback Multiball erupts with 2, 3, or 4 live balls (jaw stays open)", "values": ["balls", "fed"]},
        {"event": "jackpot:kaiju_feedback",         "when": "Feedback Jackpot scored on a lit fan arrow during Kaiju Feedback Multiball",  "values": ["points"]},
        {"event": "jackpot:kaiju_super_lit",        "when": "every 2 Feedback Jackpots lights Mouth Super Jackpot inside the open jaw",    "values": ["points"]},
        {"event": "jackpot:kaiju_super",            "when": "Mouth Super Jackpot blasted straight into the open Kaiju mouth",              "values": ["points"]},
        {"event": "mode_complete:kaiju_frenzy",     "when": "Mouth Super Jackpot completes Act 4 Kaiju Roar Feeding Frenzy",               "values": ["points"]},
        {"event": "tower_rise",                     "when": "Rising Pyro Amp-Tower erupts at 100 dB or multiball start (3-hit chain)",     "values": ["canisters", "left", "seconds"]},
        {"event": "tower_ending",                   "when": "Rising Pyro Amp-Tower enters its final 5 seconds",                            "values": ["seconds"]},
        {"event": "bonus:skyline_detonation",       "when": "3rd slam on Rising Pyro Amp-Tower triggers Skyline Detonation + Add-a-Ball",  "values": ["points", "db"]},
        {"event": "mode:meltdown_lit",              "when": "all 4 Acts + 1 Skyline Detonation complete, lighting Rooftop Meltdown",       "values": []},
        {"event": "mode_start:meltdown",            "when": "5-ball Headliner Rooftop Meltdown Grand Finale starts (8 Amp Fuses)",         "values": ["balls", "fuses"]},
        {"event": "jackpot:fuse_blow",              "when": "one of the 8 Rooftop Amp Fuses blows during Headliner Rooftop Meltdown",      "values": ["points", "fuses"]},
        {"event": "jackpot:festival_immortal",      "when": "all 8 Amp Fuses blown, awarding Festival Immortal + Encore Overload Laps",    "values": ["points"]},
        {"event": "jackpot:encore_lap",             "when": "Encore Overload Lap scored after all 8 fuses blow in Rooftop Meltdown",       "values": ["points"]},
        {"event": "mode_complete:meltdown",         "when": "Headliner Rooftop Meltdown finishes down to 1 ball",                          "values": ["total"]},
    ]


def build_how_to_play() -> list[dict]:
    """5 crisp ALL-CAPS pages for HOW TO PLAY (`title <= 28 chars` incl. number, `text <= 369 chars`)."""
    pages = [
        {
            "title": "1/5  LIVE CROWD DECIBELS",
            "text": "EVERY SWITCH PUMPS THE LIVE CROWD DECIBEL METER FROM 0 TO 120 DB. CROSS 50, 85, AND 110 DB TO BOOST ALL TABLE SCORING TO 2X, 4X, AND 6X WHILE SPEEDING UP THE ROOFTOP VINYL TURNTABLE. HIT 120 DB FOR 18 SECONDS OF BLAZING 10X OVERDRIVE! PLUNGE CLEANLY FOR A TURNTABLE NEEDLE DROP OR VUK SOUNDCHECK SKILL SHOT FOR AN INSTANT SURGE.",
        },
        {
            "title": "2/5  BLACKOUT & VINYL DUEL",
            "text": "FOUR FESTIVAL ACTS TRIGGER STRAIGHT FROM PLAYFIELD HARDWARE. CLEAR BOTH R-O-K DROPS AND A-M-P STANDUPS FOR BLACKOUT CIRCUIT BREAKER: FLIP 3 GLOWING BREAKERS ACROSS THE X-CROSSOVER GUITAR BRIDGES AT 3X SURGE. RIP SPINNERS PAST 33, 45, AND 78 RPM FOR VINYL SCRATCH DUEL MULTIBALL WHERE ALTERNATING CROSSOVER RAMPS PAYS DOUBLE REVERSE JACKPOTS!",
        },
        {
            "title": "3/5  DRUMS & KAIJU FRENZY",
            "text": "SMASH 12 HITS IN THE 3-BUMPER SWEEPING DRUM CRESCENT FOR UNTIMED STOMP-PIT DRUM THUNDER ACROSS 3 ESCALATING WAVES. CHARGE REX DECIBEL'S WIDE-OPEN MOUTH 3 TIMES (OR CLEAR A-M-P OR SOLO) TO OPEN HIS JAW FOR 18 SECONDS: FEED 1, 2, OR 3 BALLS TO UNLEASH 2-TO-4-BALL KAIJU FEEDBACK MULTIBALL WITH THE JAW WIDE OPEN FOR MOUTH SUPER JACKPOTS!",
        },
        {
            "title": "4/5  PYRO TOWER & BACKSTAGE",
            "text": "CROSS 100 DB OR START ANY MULTIBALL TO RAISE THE MID-LEFT RISING PYRO AMP-TOWER FOR 24 SECONDS. SLAM IT 3 TIMES BEFORE THE FUSE RUNS OUT TO IGNITE SKYLINE DETONATION FOR HUGE FIREWORKS POINTS PLUS AN INSTANT ADD-A-BALL! CLEAR A-M-P OR SOLO TARGETS TO LIGHT CYCLING STAGE TECH BACKSTAGE PERKS AT THE SOUNDBOARD SCOOP.",
        },
        {
            "title": "5/5  ROOFTOP MELTDOWN",
            "text": "COMPLETE ALL 4 FESTIVAL ACTS PLUS 1 SKYLINE DETONATION TO LIGHT HEADLINER ROOFTOP MELTDOWN AT THE SOUNDBOARD SCOOP OR KAIJU MOUTH. FIVE BALLS ERUPT ONTO THE ROOFTOP WITH AN 18-SECOND BALL SAVE AND CENTER SHIELD. BLOW ALL 8 GLOWING AMP FUSES TO EARN FESTIVAL IMMORTAL AND UNLOCK UNLIMITED ENCORE OVERLOAD LAPS!",
        },
    ]
    for p in pages:
        assert p["title"] == p["title"].upper(), f"howToPlay title not ALL CAPS: {p['title']!r}"
        assert p["text"] == p["text"].upper(), f"howToPlay text not ALL CAPS: {p['title']!r}"
        assert len(p["title"]) <= 28, f"howToPlay title > 28 chars: {p['title']!r} ({len(p['title'])})"
        assert len(p["text"]) <= 369, f"howToPlay text > 369 chars: {p['title']!r} ({len(p['text'])})"
    return pages


def _show(
    sid: str,
    triggers,
    seconds: float,
    priority: int,
    tracks: list,
    loop: bool = False,
    music: str | None = None,
    cancel_on: list[str] | None = None,
    demo_rising: str | None = None,
    demo_balls: list | None = None,
    demo_score: tuple[int, int] | None = None,
    demo_values: dict | None = None,
) -> dict:
    d = {
        "id": sid,
        "seconds": seconds,
        "loop": loop,
        "priority": priority,
        "releaseToBaseline": True,
        "tracks": tracks,
    }
    if isinstance(triggers, list):
        d["triggers"] = triggers
    else:
        d["trigger"] = triggers
    if music:
        d["music"] = music
    if cancel_on:
        d["cancelOnEvents"] = cancel_on
    if demo_rising is not None:
        d["demoRisingState"] = demo_rising
    if demo_balls:
        d["demoBalls"] = demo_balls
    if demo_score:
        d["demoScoreStart"], d["demoScoreEnd"] = demo_score
    if demo_values:
        d["demoValues"] = demo_values
    return d


def _hud(
    seconds: float,
    title: str,
    subtitle: str,
    ball_text: str,
    color: str = "blue",
    hz: float = 1.8,
    jewels: str = "chase",
    marquee: float = 1.8,
    board_mode: str = "message_bay",
    transition: str = "wipe_left",
    strip_title: str | None = None,
    strip_subtitle: str | None = None,
    strip_badge: str | None = None,
    replaces_score: bool = False,
    replaces_score_sec: float | None = None,
    board_fx: str | None = None,
    board_anim: str | None = None,
) -> dict:
    """120 Hz LED Status Board track (policy v2.2: wide panel + single-line >=10pt portrait strip, ZERO popups!)."""
    st = strip_title if strip_title is not None else title
    ss = strip_subtitle if strip_subtitle is not None else subtitle
    def _vis_len(s: str) -> int:
        out = s
        for k, v in (
            ("{points}", "5,200,000"), ("{total}", "38,400,000"), ("{best}", "64,280,500"),
            ("{base}", "480,000"), ("{perk}", "+35 DB SURGE"), ("{seconds}", "24"),
            ("{bonus_x}", "9"), ("{mult}", "10"), ("{ball}", "3"), ("{balls}", "5"),
            ("{count}", "5"), ("{left}", "8"), ("{db}", "120"), ("{rpm}", "78"),
            ("{fuses}", "8"), ("{fed}", "3"), ("{wave}", "3"), ("{canisters}", "3"),
            ("{extra_balls}", "2"),
        ):
            out = out.replace(k, v)
        return len(out)

    # Auto-derive crisp <= 9 char right-bay stripBadge for portrait phone strip takeovers
    if strip_badge is None:
        bt = ball_text.strip()
        if _vis_len(bt) <= 9:
            sb = bt
        elif "{balls}" in bt or "{balls}" in subtitle:
            sb = "{balls} BALLS!"
        elif "{db}" in bt or "{db}" in subtitle:
            sb = "{db} DB!"
        elif "{rpm}" in bt or "{rpm}" in subtitle:
            sb = "{rpm} RPM!"
        elif "{bonus_x}" in title or "{bonus_x}" in bt:
            sb = "{bonus_x}X BONUS"
        elif "{mult}" in bt or "{mult}" in subtitle:
            sb = "{mult}X LIVE"
        elif "{fuses}" in bt or "{fuses}" in subtitle:
            sb = "{fuses} FUSES"
        elif "{left}" in bt or "{left}" in subtitle:
            sb = "{left} LEFT"
        elif "{seconds}" in bt or "{seconds}" in subtitle:
            sb = "{seconds}S LIVE"
        elif "JACKPOT" in title or "IMMORTAL" in title or "REVERSE" in title:
            sb = "JACKPOT!"
        elif "COMBO" in title or "SHRED" in title:
            sb = "{count}-WAY!" if "{count}" in title or "{count}" in subtitle else "COMBO!"
        elif "ACT" in bt or "CLEARED" in bt:
            sb = "ACT WON!"
        elif "EXTRA" in title:
            sb = "+1 BALL!"
        elif "TILT" in title:
            sb = "TILT!"
        elif "SAVE" in title or "SAVED" in title:
            sb = "SAVED!"
        elif "PERK" in bt or "BACKSTAGE" in title:
            sb = "PERK!"
        else:
            sb = bt[:9].strip()
    else:
        sb = strip_badge

    # Auto-trim any long strip_title (>16) cleanly if not explicitly overridden
    if _vis_len(st) > 16 and strip_title is None:
        st = st[:16].strip()
    if _vis_len(ss) > 18 and strip_subtitle is None:
        ss = ss[:18].strip()

    assert _vis_len(st) <= 16, f"stripTitle > 16 visible chars: {st!r} ({_vis_len(st)})"
    assert _vis_len(ss) <= 18, f"stripSubtitle > 18 visible chars: {ss!r} ({_vis_len(ss)})"
    assert _vis_len(sb) <= 9,  f"stripBadge > 9 visible chars: {sb!r} ({_vis_len(sb)})"
    if title != "VOLTAGE FANG FESTIVAL":
        assert _vis_len(title) <= 20, f"title > 20 visible chars: {title!r} ({_vis_len(title)})"
    assert _vis_len(subtitle) <= 20, f"subtitle > 20 visible chars: {subtitle!r} ({_vis_len(subtitle)})"

    h = {
        "t": 0.0,
        "seconds": seconds,
        "ballText": ball_text,
        "title": title,
        "subtitle": subtitle,
        "stripTitle": st,
        "stripSubtitle": ss,
        "stripBadge": sb,
        "boardMode": board_mode,
        "transition": transition,
        "replacesScore": replaces_score,
        "tubePulseColor": color,
        "tubePulseHz": hz,
        "jewelPattern": jewels,
        "marqueeHz": marquee,
    }
    if replaces_score:
        hold = replaces_score_sec if replaces_score_sec is not None else round(min(2.35, max(0.75, seconds - 0.20)), 2)
        assert hold <= seconds + 1e-6, f"replacesScoreSec ({hold}) > seconds ({seconds}) on {title!r}"
        h["replacesScoreSec"] = hold
        h["stripHoldSec"] = round(min(1.80, hold), 2)
    if board_fx:
        h["boardFx"] = board_fx
    if board_anim:
        h["boardAnim"] = board_anim
    return {"hud": h}


def build_shows_and_messages() -> tuple[list[dict], dict]:
    """Build ALL 89 Voltage Fang Festival shows (ZERO playfield popups!) AND unified messages dict."""
    shows = []
    messages = {}

    def reg_msg(event: str, line1: str, line2: str, seconds: float, priority: int, color: str):
        messages[event] = {
            "trigger": event,
            "line1": line1,
            "line2": line2,
            "seconds": seconds,
            "priority": priority,
            "color": color,
        }

    # =========================================================================
    # A. 17 SHARED LIFECYCLE MOMENTS (distinct timings/priorities; 100% LED Status Board!)
    # =========================================================================
    # 1. Attract (7.5s, 24 RPM -> exact 3.000 full vinyl revolutions = 0.0 deg loop jump!)
    shows.append(_show(
        "attract", "attract", 7.5, 1, loop=True, cancel_on=["start"], demo_rising="down",
        demo_score=(64280500, 64280500), demo_values={"best": "64,280,500"},
        tracks=[
            {"gi": [[0.0, 0.30, "purple"], [1.875, 0.58, "blue"], [3.75, 0.34, "purple"], [5.625, 0.60, "red"], [7.5, 0.30, "purple"]], "easing": "easeInOutSine"},
            {"lamps": "group:eq_left", "order": "bottom_up", "t": 0.0, "step": 0.14, "hold": 0.34, "fadeOut": 0.24, "repeats": 3, "repeatInterval": 2.2, "palette": ["purple", "blue", "red", "yellow", "blue"]},
            {"lamps": "group:eq_right", "order": "bottom_up", "t": 0.25, "step": 0.14, "hold": 0.34, "fadeOut": 0.24, "repeats": 3, "repeatInterval": 2.2, "palette": ["blue", "blue", "yellow", "yellow", "red"]},
            {"lamps": "group:shot_arrows", "order": "clockwise", "origin": [260, 480], "t": 0.3, "step": 0.22, "hold": 0.40, "fadeOut": 0.28, "repeats": 3, "repeatInterval": 2.3},
            {"lamps": "group:plunger_chase", "order": "bottom_up", "t": 0.0, "step": 0.16, "hold": 0.24, "fadeOut": 0.20, "repeats": 4, "repeatInterval": 1.8, "color": "yellow"},
            {"flashers": ALL_FLASHERS, "order": "clockwise", "origin": [288, 440], "t": 0.2, "step": 0.38, "hold": 0.14, "fadeOut": 0.20, "repeats": 2, "repeatInterval": 3.7, "intensity": 0.78, "bloomRadius": 84.0},
            {"toy": "toy_kaiju_singer.jaw", "angle": [[0.0, 0.0], [2.2, 0.0], [2.6, 30.0], [3.4, 30.0], [3.8, 0.0], [7.5, 0.0]], "easing": "easeInOutSine"},
            {"toy": "toy_vinyl_turntable", "rpm": [[0.0, 24.0], [7.5, 24.0]], "easing": "linear"},
            {"sprite": "char_blue_guitarist", "frame": "encore_cheer", "t": 1.5, "seconds": 1.7},
            {"sprite": "char_yellow_drummer", "frame": "encore_cheer", "t": 4.5, "seconds": 1.7},
            _hud(
                7.5, "VOLTAGE FANG FESTIVAL", "LAUNCH TO ROCK", "BEST {best}",
                "purple", 1.2, "chase", 1.5,
                board_mode="message_bay", transition="fade",
                strip_title="VOLTAGE FANG", strip_subtitle="FESTIVAL",
                replaces_score=False, board_anim="eq_spectrum_wave",
            ),
        ],
    ))
    reg_msg("attract", "VOLTAGE FANG FESTIVAL", "BEST {best}", 3.0, 1, "purple")

    # 2. New Game Start
    shows.append(_show(
        "table_start", "start", 1.95, 1, music="music_main", demo_score=(0, 0), demo_values={"ball": "1"},
        tracks=[
            {"gi": [[0.0, 0.22, "purple"], [0.45, 0.88, "blue"], [1.4, 0.54], [1.95, 0.50]], "easing": "easeOutCubic"},
            {"lamps": ["group:eq_left", "group:eq_right"], "order": "bottom_up", "t": 0.04, "step": 0.07, "hold": 0.30, "fadeOut": 0.26, "palette": ["blue", "yellow", "red", "purple"]},
            {"flashers": ["flasher_eq_crown", "flasher_kaiju_top"], "order": "simultaneous", "t": 0.40, "hold": 0.14, "fadeOut": 0.22, "color": "blue", "intensity": 0.90, "bloomRadius": 94.0},
            {"music": "music_main", "t": 0.0},
            {"sound": "sfx_soundboard_scoop", "t": 0.04},
            _hud(
                1.95, "VOLTAGE FANG FESTIVAL", "SHOWTIME BALL {ball}", "BALL {ball}",
                "blue", 1.8, "chase", 2.0,
                board_mode="message_bay", transition="wipe_left",
                strip_title="VOLTAGE FANG", strip_subtitle="FESTIVAL - BALL {ball}",
                replaces_score=False, board_fx="fx_ripple", board_anim="eq_spectrum_wave",
            ),
        ],
    ))
    reg_msg("start", "VOLTAGE FANG FESTIVAL", "SHOWTIME BALL {ball}", 1.95, 1, "blue")

    # 3. Ball Waiting at Plunger (loops cleanly until launch / tilt / game_over!)
    shows.append(_show(
        "ball_serve", "ball", 1.45, 1, loop=True, cancel_on=["launch", "tilt", "game_over"],
        demo_values={"ball": "1", "mult": "1"},
        tracks=[
            {"lamps": "group:plunger_chase", "order": "bottom_up", "t": 0.0, "step": 0.14, "hold": 0.24, "fadeOut": 0.18, "color": "yellow"},
            {"lamps": "group:amp_skill", "order": "left_right", "t": 0.0, "step": 0.26, "hold": 0.32, "fadeOut": 0.20, "color": "yellow"},
            _hud(
                1.45, "SOUNDCHECK READY", "LAUNCH TO ROCK", "BALL {ball}  {mult}X",
                "yellow", 1.4, "chase", 1.6,
                board_mode="message_bay", transition="fade",
                strip_title="SOUNDCHECK READY", strip_subtitle="LAUNCH TO ROCK",
                replaces_score=False, board_anim="needle_drop_wave",
            ),
        ],
    ))
    reg_msg("ball", "SOUNDCHECK READY", "BALL {ball}  {mult}X", 1.45, 1, "yellow")

    # 4. Launch
    shows.append(_show(
        "launch_blast", "launch", 0.78, 3,
        tracks=[
            {"lamps": "group:plunger_chase", "order": "bottom_up", "t": 0.0, "step": 0.05, "hold": 0.18, "fadeOut": 0.14, "color": "yellow"},
            {"flashers": ["flasher_scoop_r", "flasher_vuk_right"], "order": "bottom_up", "t": 0.02, "step": 0.08, "hold": 0.10, "fadeOut": 0.14, "color": "yellow", "intensity": 0.85, "bloomRadius": 80.0},
            {"fx": "fx_comet_trail", "sheet": "flashers_and_fx", "at": [541, 560], "t": 0.0, "seconds": 0.40, "scale": [0.7, 1.4], "alpha": [0.92, 0.0], "color": "yellow", "additive": True},
            {"ballTrail": {"t": 0.0, "seconds": 0.74, "color": "yellow", "lengthSamples": 14}},
            {"sound": "sfx_launch", "t": 0.0},
        ],
    ))

    # 5. Nudge & Tilt Warnings & Tilt
    shows.append(_show(
        "nudge_bump", "nudge", 0.24, 3,
        tracks=[
            {"shake": {"t": 0.0, "units": 3.4, "seconds": 0.16, "freqHz": 30.0}},
            {"sound": "sfx_nudge", "t": 0.0},
        ],
    ))
    shows.append(_show(
        "tilt_warn_1", "tilt:warn_1", 1.15, 6,
        tracks=[
            {"gi": [[0.0, 0.50], [0.10, 0.24, "yellow"], [0.46, 0.50], [1.15, 0.50]], "easing": "easeOutCubic"},
            {"flashers": ["flasher_amp_left"], "t": 0.0, "hold": 0.10, "fadeOut": 0.18, "color": "yellow", "intensity": 0.82, "bloomRadius": 80.0},
            {"shake": {"t": 0.0, "units": 4.4, "seconds": 0.20, "freqHz": 26.0}},
            {"sound": "sfx_nudge", "t": 0.0},
            _hud(
                1.15, "AMP HUMMING!", "CAREFUL!", "WARNING",
                "yellow", 1.6, "chase", 1.4,
                board_mode="strip_banner", transition="vertical_flip",
                strip_title="AMP HUMMING!", strip_subtitle="CAREFUL!",
                replaces_score=True, replaces_score_sec=1.00,
                board_fx="fx_spark_1", board_anim="amp_short_static",
            ),
        ],
    ))
    reg_msg("tilt:warn_1", "AMP HUMMING!", "CAREFUL!", 1.15, 6, "yellow")

    shows.append(_show(
        "tilt_warn_2", "tilt:warn_2", 1.25, 6,
        tracks=[
            {"gi": [[0.0, 0.50], [0.10, 0.16, "red"], [0.54, 0.50], [1.25, 0.50]], "easing": "easeOutCubic"},
            {"flashers": ["flasher_amp_left", "flasher_scoop_r"], "order": "simultaneous", "t": 0.0, "hold": 0.12, "fadeOut": 0.20, "color": "red", "intensity": 0.90, "bloomRadius": 88.0},
            {"shake": {"t": 0.0, "units": 5.4, "seconds": 0.24, "freqHz": 26.0}},
            {"sound": "sfx_nudge", "t": 0.0},
            _hud(
                1.25, "FEEDBACK DANGER!", "LAST WARNING!", "DANGER",
                "red", 2.0, "fast_chase", 1.8,
                board_mode="strip_banner", transition="zoom_slam",
                strip_title="FEEDBACK DANGER!", strip_subtitle="LAST WARNING!",
                replaces_score=True, replaces_score_sec=1.10,
                board_fx="fx_spark_2", board_anim="amp_short_static",
            ),
        ],
    ))
    reg_msg("tilt:warn_2", "FEEDBACK DANGER!", "LAST WARNING!", 1.25, 6, "red")

    shows.append(_show(
        "tilt_short_circuit", "tilt", 2.20, 10,
        tracks=[
            {"gi": [[0.0, 0.50], [0.10, 0.08, "red"], [2.20, 0.08]], "easing": "easeOutCubic"},
            {"flashers": ["flasher_amp_left"], "t": 0.04, "hold": 0.10, "fadeOut": 0.24, "color": "red", "intensity": 0.90, "bloomRadius": 88.0},
            {"fx": "fx_spark_2", "sheet": "flashers_and_fx", "at": [288, 440], "t": 0.02, "seconds": 0.42, "scale": [0.6, 1.7], "alpha": [1.0, 0.0], "color": "red", "additive": True},
            {"shake": {"t": 0.0, "units": 7.0, "seconds": 0.34, "freqHz": 22.0}},
            {"music": "stop", "t": 0.0},
            {"sound": "sfx_tilt", "t": 0.0},
            _hud(
                2.20, "TILT!", "BONUS LOST", "TILT!",
                "red", 1.0, "off", 0.5,
                board_mode="full_board_takeover", transition="zoom_slam",
                strip_title="TILT!", strip_subtitle="BONUS LOST", strip_badge="TILT!",
                replaces_score=True, replaces_score_sec=1.80,
                board_fx="fx_spark_2", board_anim="amp_short_static",
            ),
        ],
    ))
    reg_msg("tilt", "TILT!", "BONUS LOST", 2.20, 10, "red")

    # 6. Ball Save Ending / Ball Save / Shoot Again / Extra Ball Lit / Extra Ball
    shows.append(_show(
        "ball_save_ending", "ball_save:ending", 0.90, 5, demo_values={"seconds": "3"},
        tracks=[
            {"lamps": ["lamp_shoot_again"], "keys": [[0.0, 1.0, "red"], [0.45, 0.2, "yellow"], [0.90, 1.0, "red"]], "easing": "easeInOutSine"},
            _hud(
                0.90, "ENCORE SAVE", "{seconds}S LEFT", "BALL SAVE",
                "red", 2.0, "fast_chase", 2.0,
                board_mode="strip_banner", transition="vertical_flip",
                strip_title="ENCORE SAVE", strip_subtitle="{seconds}S LEFT",
                replaces_score=True, replaces_score_sec=0.80,
                board_anim="eq_spectrum_wave",
            ),
        ],
    ))
    reg_msg("ball_save:ending", "ENCORE SAVE", "{seconds}S LEFT", 0.90, 5, "red")

    shows.append(_show(
        "ball_save_rescue", "ball_save", 1.80, 6, demo_values={"ball": "2"},
        tracks=[
            {"lamps": ["lamp_shoot_again", "group:lower_lanes"], "keys": [[0.0, 1.0, "red"], [0.55, 0.25, "yellow"], [1.15, 1.0, "red"], [1.80, 0.0]], "easing": "easeInOutSine"},
            {"sprite": "post_encore_save", "frame": "post_up", "t": 0.0, "seconds": 1.65},
            {"flashers": ["flasher_eq_crown", "flasher_sling_r"], "order": "simultaneous", "t": 0.04, "hold": 0.14, "fadeOut": 0.22, "color": "red", "intensity": 0.92, "bloomRadius": 90.0},
            {"fx": "fx_ripple", "sheet": "flashers_and_fx", "at": [262, 864], "t": 0.02, "seconds": 0.56, "scale": [0.5, 1.9], "alpha": [1.0, 0.0], "color": "red", "additive": True},
            {"sound": "sfx_ball_saved", "t": 0.0},
            _hud(
                1.80, "BALL SAVED!", "SHOOT AGAIN", "BALL {ball}",
                "red", 2.0, "fast_chase", 2.0,
                board_mode="strip_banner", transition="zoom_slam",
                strip_title="BALL SAVED!", strip_subtitle="SHOOT AGAIN", strip_badge="BALL {ball}",
                replaces_score=True, replaces_score_sec=1.40,
                board_fx="fx_ripple", board_anim="eq_spectrum_wave",
            ),
        ],
    ))
    reg_msg("ball_save", "BALL SAVED!", "SHOOT AGAIN", 1.80, 6, "red")

    shows.append(_show(
        "shoot_again_encore", "shoot_again", 1.70, 7, demo_values={"ball": "2"},
        tracks=[
            {"gi": [[0.0, 0.50], [0.22, 0.90, "yellow"], [1.70, 0.50]], "easing": "easeOutCubic"},
            {"lamps": ["lamp_shoot_again", "lamp_extra_ball"], "keys": [[0.0, 1.0, "yellow"], [0.55, 0.3, "red"], [1.10, 1.0, "yellow"], [1.70, 0.0]], "easing": "easeInOutSine"},
            {"flashers": ["flasher_eq_crown", "flasher_kaiju_top"], "order": "bottom_up", "t": 0.04, "step": 0.14, "hold": 0.16, "fadeOut": 0.22, "color": "yellow", "intensity": 0.94, "bloomRadius": 94.0},
            {"sound": "sfx_extra_ball", "t": 0.0},
            _hud(
                1.70, "SHOOT AGAIN!", "BALL {ball} ENCORE", "BALL {ball}",
                "yellow", 2.0, "fast_chase", 2.0,
                board_mode="full_board_takeover", transition="zoom_slam",
                strip_title="SHOOT AGAIN!", strip_subtitle="BALL {ball} ENCORE",
                replaces_score=True, replaces_score_sec=1.45,
                board_fx="fx_jackpot_ring", board_anim="eq_spectrum_wave",
            ),
        ],
    ))
    reg_msg("shoot_again", "SHOOT AGAIN!", "BALL {ball} ENCORE", 1.70, 7, "yellow")

    shows.append(_show(
        "extra_ball_lit", "extra_ball:lit", 1.40, 5,
        tracks=[
            {"lamps": ["lamp_extra_ball", "lamp_shot_soundboard_arrow"], "keys": [[0.0, 1.0, "yellow"], [0.5, 0.2, "gold"], [1.0, 1.0, "yellow"], [1.40, 0.5]], "easing": "easeInOutSine"},
            {"flashers": ["flasher_scoop_r"], "t": 0.04, "hold": 0.14, "fadeOut": 0.22, "color": "yellow", "intensity": 0.92, "bloomRadius": 90.0},
            {"sound": "sfx_soundboard_scoop", "t": 0.0},
            _hud(
                1.40, "EXTRA BALL LIT!", "SHOOT SOUNDBOARD", "EXTRA LIT",
                "yellow", 2.0, "chase", 2.0,
                board_mode="strip_banner", transition="wipe_left",
                strip_title="EXTRA BALL LIT!", strip_subtitle="SHOOT SOUNDBOARD",
                replaces_score=True, replaces_score_sec=1.22,
                board_fx="fx_spark_2", board_anim="eq_spectrum_wave",
            ),
        ],
    ))
    reg_msg("extra_ball:lit", "EXTRA BALL LIT!", "SHOOT SOUNDBOARD", 1.40, 5, "yellow")

    shows.append(_show(
        "extra_ball_encore", "extra_ball", 2.15, 8, demo_values={"extra_balls": "1"},
        tracks=[
            {"gi": [[0.0, 0.50], [0.22, 0.96, "yellow"], [1.5, 0.65], [2.15, 0.50]], "easing": "easeOutCubic"},
            {"lamps": ["lamp_extra_ball", "group:shot_arrows"], "order": "clockwise", "origin": [260, 480], "t": 0.0, "step": 0.08, "hold": 0.36, "fadeOut": 0.26, "color": "yellow"},
            {"flashers": ["flasher_scoop_r", "flasher_kaiju_top", "flasher_roof_left"], "order": "bottom_up", "t": 0.06, "step": 0.14, "hold": 0.14, "fadeOut": 0.22, "color": "yellow", "intensity": 0.96, "bloomRadius": 98.0},
            {"fx": "fx_jackpot_ring", "sheet": "flashers_and_fx", "at": [428, 578], "t": 0.06, "seconds": 0.72, "scale": [0.4, 2.2], "alpha": [1.0, 0.0], "color": "yellow", "additive": True},
            {"sprite": "char_blue_guitarist", "frame": "encore_cheer", "t": 0.0, "seconds": 1.9},
            {"sprite": "char_yellow_drummer", "frame": "encore_cheer", "t": 0.0, "seconds": 1.9},
            {"shake": {"t": 0.06, "units": 5.2, "seconds": 0.28, "freqHz": 26.0}},
            {"sound": "sfx_extra_ball", "t": 0.0},
            _hud(
                2.15, "EXTRA BALL!", "ENCORE {extra_balls}", "EXTRA BALL",
                "yellow", 2.0, "fast_chase", 2.2,
                board_mode="full_board_takeover", transition="iris_burst",
                strip_title="EXTRA BALL!", strip_subtitle="ENCORE {extra_balls}",
                replaces_score=True, replaces_score_sec=1.80,
                board_fx="fx_jackpot_ring", board_anim="meltdown_encore_finale",
            ),
        ],
    ))
    reg_msg("extra_ball", "EXTRA BALL!", "ENCORE {extra_balls}", 2.15, 8, "yellow")

    # 7. Multiball End / Drain / Bonus / Game Over
    shows.append(_show(
        "multiball_end_resume", "multiballEnd", 1.05, 6,
        tracks=[
            {"gi": [[0.0, 0.80], [1.05, 0.50]], "easing": "easeInOutSine"},
            {"music": "music_main", "t": 0.08},
            {"sound": "sfx_soundboard_scoop", "t": 0.0},
            _hud(
                1.05, "SINGLE BALL LIVE", "MAIN GROOVE BACK", "MAIN SET",
                "blue", 1.6, "chase", 1.8,
                board_mode="strip_banner", transition="wipe_left",
                strip_title="SINGLE BALL LIVE", strip_subtitle="MAIN GROOVE",
                replaces_score=True, replaces_score_sec=0.90,
                board_anim="eq_spectrum_wave",
            ),
        ],
    ))
    reg_msg("multiballEnd", "SINGLE BALL LIVE", "MAIN GROOVE BACK", 1.05, 6, "blue")

    shows.append(_show(
        "drain_dive", "drain", 1.15, 6, demo_values={"ball": "2"},
        tracks=[
            {"gi": [[0.0, 0.50], [0.55, 0.22, "purple"], [1.15, 0.24]], "easing": "easeInOutSine"},
            {"lamps": ["group:eq_left", "group:eq_right"], "order": "top_down", "t": 0.0, "step": 0.06, "hold": 0.16, "fadeOut": 0.20, "color": "purple"},
            {"toy": "toy_kaiju_singer.jaw", "angle": [[0.0, 20.0], [0.35, 0.0]], "easing": "easeInCubic"},
            {"sound": "sfx_drain", "t": 0.0},
            _hud(
                1.15, "BALL {ball} DONE", "TALLYING BONUS", "BALL {ball}",
                "purple", 1.0, "chase", 1.0,
                board_mode="strip_banner", transition="fade",
                strip_title="BALL {ball} DONE", strip_subtitle="TALLYING BONUS",
                replaces_score=True, replaces_score_sec=1.00,
                board_anim="eq_spectrum_wave",
            ),
        ],
    ))
    reg_msg("drain", "BALL {ball} DONE", "TALLYING BONUS", 1.15, 6, "purple")

    shows.append(_show(
        "bonus_tally", "bonus", 2.20, 7, demo_values={"bonus_x": "5", "base": "480,000", "total": "2,400,000"},
        tracks=[
            {"gi": [[0.0, 0.30], [0.40, 0.72, "yellow"], [2.20, 0.44]], "easing": "easeInOutSine"},
            {"lamps": "group:eq_right", "order": "bottom_up", "t": 0.0, "step": 0.12, "hold": 0.40, "fadeOut": 0.26, "color": "yellow"},
            {"flashers": ["flasher_eq_crown"], "t": 0.22, "hold": 0.14, "fadeOut": 0.22, "color": "yellow", "intensity": 0.86, "bloomRadius": 86.0},
            {"sound": "sfx_soundboard_scoop", "t": 0.04},
            _hud(
                2.20, "STAGE BONUS {bonus_x}X", "+{total}", "BASE {base}",
                "yellow", 1.8, "fast_chase", 1.8,
                board_mode="full_board_takeover", transition="wipe_left",
                strip_title="BONUS {bonus_x}X", strip_subtitle="+{total}", strip_badge="{bonus_x}X BONUS",
                replaces_score=True, replaces_score_sec=1.80,
                board_fx="fx_spark_2", board_anim="eq_spectrum_wave",
            ),
        ],
    ))
    reg_msg("bonus", "STAGE BONUS {bonus_x}X", "+{total}", 2.20, 7, "yellow")

    shows.append(_show(
        "game_over_curtain", "game_over", 2.45, 11,
        demo_score=(64280500, 64280500), demo_values={"total": "64,280,500", "best": "64,280,500"},
        tracks=[
            {"gi": [[0.0, 0.50], [1.4, 0.16, "purple"], [2.45, 0.24]], "easing": "easeInOutSine"},
            {"lamps": ["group:eq_left", "group:eq_right", "group:shot_arrows"], "order": "top_down", "t": 0.0, "step": 0.08, "hold": 0.20, "fadeOut": 0.35, "color": "purple"},
            {"flashers": ["flasher_kaiju_top"], "t": 0.35, "hold": 0.18, "fadeOut": 0.45, "color": "yellow", "intensity": 0.65, "bloomRadius": 86.0},
            {"music": "fade", "t": 0.0},
            {"sound": "sfx_game_over", "t": 0.0},
            _hud(
                2.45, "VOLTAGE FANG FESTIVAL", "FINAL {total}", "BEST {best}",
                "purple", 0.9, "chase", 1.0,
                board_mode="full_board_takeover", transition="fade",
                strip_title="GAME OVER", strip_subtitle="BEST {best}", strip_badge="FINAL!",
                replaces_score=True, replaces_score_sec=2.10,
                board_anim="eq_spectrum_wave",
            ),
        ],
    ))
    reg_msg("game_over", "VOLTAGE FANG FESTIVAL", "FINAL {total}", 2.45, 11, "purple")

    # =========================================================================
    # B. SOUNDCHECK SKILL SHOTS (TURNTABLE NEEDLE DROP + VUK BULLSEYE!)
    # =========================================================================
    shows.append(_show(
        "skill_needle_drop", "skill_shot:needle_drop", 1.75, 6,
        demo_score=(0, 850000), demo_values={"points": "850,000", "db": "65"},
        demo_balls=[{"path": [[473, 610], [482, 500], [484, 368], [426, 64], [388, 316]], "t": 0.0, "seconds": 1.25, "trailColor": "yellow"}],
        tracks=[
            {"gi": [[0.0, 0.50], [0.16, 0.92, "yellow"], [1.2, 0.60], [1.75, 0.50]], "easing": "easeOutCubic"},
            {"lamps": ["group:amp_skill", "lamp_vinyl_boost"], "order": "top_down", "t": 0.0, "step": 0.08, "hold": 0.36, "fadeOut": 0.24, "color": "yellow"},
            {"flashers": ["flasher_vinyl_top", "flasher_vuk_right"], "order": "left_right", "t": 0.04, "step": 0.12, "hold": 0.14, "fadeOut": 0.22, "color": "yellow", "intensity": 0.94, "bloomRadius": 96.0},
            {"toy": "toy_vinyl_turntable", "rpm": [[0.0, 14.0], [0.25, 48.0], [1.75, 24.0]], "easing": "easeOutCubic"},
            {"fx": "fx_jackpot_ring", "sheet": "flashers_and_fx", "at": [442, 232], "t": 0.06, "seconds": 0.68, "scale": [0.4, 2.1], "alpha": [1.0, 0.0], "color": "yellow", "additive": True},
            {"shake": {"t": 0.04, "units": 4.8, "seconds": 0.24, "freqHz": 26.0}},
            {"sound": "sfx_turntable_whirl", "t": 0.0},
            {"sound": "sfx_jackpot", "t": 0.12},
            _hud(
                1.75, "NEEDLE DROP!", "+{points}", "{db} DB SURGE",
                "yellow", 2.0, "fast_chase", 2.1,
                board_mode="strip_banner", transition="zoom_slam",
                strip_title="NEEDLE DROP!", strip_subtitle="+{points}",
                replaces_score=True, replaces_score_sec=1.45,
                board_fx="fx_jackpot_ring", board_anim="needle_drop_wave",
            ),
        ],
    ))
    reg_msg("skill_shot:needle_drop", "NEEDLE DROP!", "+{points}", 1.75, 6, "yellow")

    shows.append(_show(
        "skill_vuk_bullseye", "skill_shot:vuk_bullseye", 2.05, 6,
        demo_score=(0, 1600000), demo_values={"points": "1,600,000", "db": "85"},
        demo_balls=[{"path": [[473, 610], [484, 368], [508, 310]], "t": 0.0, "seconds": 0.9, "trailColor": "gold"}],
        tracks=[
            {"gi": [[0.0, 0.50], [0.16, 0.98, "gold"], [1.4, 0.65], [2.05, 0.50]], "easing": "easeOutCubic"},
            {"lamps": ["group:amp_skill", "group:shot_arrows", "lamp_kaiju_open"], "order": "top_down", "t": 0.0, "step": 0.06, "hold": 0.36, "fadeOut": 0.24, "color": "gold"},
            {"flashers": ["flasher_roof_left", "flasher_kaiju_top", "flasher_vinyl_top"], "order": "left_right", "t": 0.04, "step": 0.10, "hold": 0.16, "fadeOut": 0.22, "color": "gold", "intensity": 0.98, "bloomRadius": 102.0},
            {"toy": "toy_kaiju_singer.jaw", "angle": [[0.0, 0.0], [0.24, 44.0], [2.05, 44.0]], "easing": "easeOutBack"},
            {"fx": "fx_jackpot_ring", "sheet": "flashers_and_fx", "at": [508, 310], "t": 0.06, "seconds": 0.72, "scale": [0.4, 2.3], "alpha": [1.0, 0.0], "color": "gold", "additive": True},
            {"sprite": "char_blue_guitarist", "frame": "encore_cheer", "t": 0.05, "seconds": 1.7},
            {"shake": {"t": 0.04, "units": 6.0, "seconds": 0.30, "freqHz": 26.0}},
            {"sound": "sfx_jackpot", "t": 0.0},
            _hud(
                2.05, "VUK SOUNDCHECK!", "+{points}", "{db} DB  JAW OPEN",
                "gold", 2.1, "fast_chase", 2.2,
                board_mode="strip_banner", transition="zoom_slam",
                strip_title="VUK SOUNDCHECK!", strip_subtitle="+{points}",
                replaces_score=True, replaces_score_sec=1.60,
                board_fx="fx_jackpot_ring", board_anim="kaiju_roar_spotlight",
            ),
        ],
    ))
    reg_msg("skill_shot:vuk_bullseye", "VUK SOUNDCHECK!", "+{points}", 2.05, 6, "gold")

    # =========================================================================
    # C. LIVE CROWD DECIBEL METER (0 -> 120 dB) & RIFF COMBOS
    # =========================================================================
    shows.append(_show(
        "decibel_tier_up", "mode:decibel_up", 1.20, 5, demo_values={"db": "85", "mult": "4"},
        tracks=[
            {"lamps": "group:eq_right", "order": "bottom_up", "t": 0.0, "step": 0.07, "hold": 0.32, "fadeOut": 0.24, "color": "yellow"},
            {"flashers": ["flasher_eq_crown"], "t": 0.06, "hold": 0.12, "fadeOut": 0.20, "color": "blue", "intensity": 0.88, "bloomRadius": 88.0},
            {"fx": "fx_ripple", "sheet": "flashers_and_fx", "at": [262, 680], "t": 0.04, "seconds": 0.50, "scale": [0.5, 1.9], "alpha": [0.95, 0.0], "color": "blue", "additive": True},
            {"sound": "sfx_captive_pick", "t": 0.0},
            _hud(
                1.20, "{db} DB SURGE!", "PLAYFIELD {mult}X!", "{mult}X LIVE",
                "blue", 1.9, "fast_chase", 2.0,
                board_mode="strip_banner", transition="vertical_flip",
                strip_title="{db} DB SURGE!", strip_subtitle="STAGE {mult}X!",
                replaces_score=True, replaces_score_sec=1.05,
                board_fx="fx_ripple", board_anim="eq_spectrum_wave",
            ),
        ],
    ))
    reg_msg("mode:decibel_up", "{db} DB SURGE!", "PLAYFIELD {mult}X!", 1.20, 5, "blue")

    shows.append(_show(
        "decibel_overdrive", "mode:decibel_overdrive", 2.10, 7, demo_values={"db": "120", "mult": "10", "seconds": "18"},
        tracks=[
            {"gi": [[0.0, 0.78], [0.20, 1.0, "red"], [1.4, 0.92, "yellow"], [2.10, 0.90]], "easing": "easeOutCubic"},
            {"lamps": ["group:eq_right", "group:shot_arrows"], "order": "bottom_up", "t": 0.0, "step": 0.05, "hold": 0.42, "fadeOut": 0.26, "palette": ["red", "yellow", "gold"]},
            {"flashers": ["flasher_eq_crown", "flasher_amp_left", "flasher_scoop_r", "flasher_kaiju_top"], "order": "bottom_up", "t": 0.04, "step": 0.12, "hold": 0.14, "fadeOut": 0.22, "color": "red", "intensity": 1.0, "bloomRadius": 106.0},
            {"toy": "toy_vinyl_turntable", "rpm": [[0.0, 48.0], [0.30, 78.0], [2.10, 78.0]], "easing": "easeOutCubic"},
            {"fx": "fx_jackpot_ring", "sheet": "flashers_and_fx", "at": [262, 640], "t": 0.05, "seconds": 0.78, "scale": [0.4, 2.5], "alpha": [1.0, 0.0], "color": "red", "additive": True},
            {"sprite": "char_blue_guitarist", "frame": "encore_cheer", "t": 0.0, "seconds": 1.9},
            {"sprite": "char_yellow_drummer", "frame": "encore_cheer", "t": 0.0, "seconds": 1.9},
            {"shake": {"t": 0.04, "units": 7.0, "seconds": 0.34, "freqHz": 26.0}},
            {"sound": "sfx_jackpot", "t": 0.0},
            _hud(
                2.10, "{db} DB OVERDRIVE!", "{mult}X FOR {seconds}S!", "{mult}X MAX!",
                "red", 2.2, "fast_chase", 2.4,
                board_mode="full_board_takeover", transition="iris_burst",
                strip_title="{db} DB OVERDRIVE", strip_subtitle="{mult}X FOR {seconds}S",
                replaces_score=True, replaces_score_sec=1.75,
                board_fx="fx_jackpot_ring", board_anim="eq_spectrum_wave",
            ),
        ],
    ))
    reg_msg("mode:decibel_overdrive", "{db} DB OVERDRIVE!", "{mult}X FOR {seconds}S!", 2.10, 7, "red")

    shows.append(_show(
        "decibel_cool", "mode:decibel_cool", 0.95, 5, demo_values={"db": "95", "mult": "4"},
        tracks=[
            {"lamps": "group:eq_right", "order": "top_down", "t": 0.0, "step": 0.06, "hold": 0.16, "fadeOut": 0.18, "color": "purple"},
            _hud(
                0.95, "CROWD COOLING", "{db} DB  {mult}X", "{mult}X LIVE",
                "purple", 1.2, "chase", 1.2,
                board_mode="strip_banner", transition="fade",
                strip_title="CROWD COOLING", strip_subtitle="{db} DB  {mult}X",
                replaces_score=True, replaces_score_sec=0.82,
                board_anim="eq_spectrum_wave",
            ),
        ],
    ))
    reg_msg("mode:decibel_cool", "CROWD COOLING", "{db} DB  {mult}X", 0.95, 5, "purple")

    shows.append(_show(
        "combo_step", "combo:step", 1.05, 5, demo_values={"count": "3", "points": "600,000"},
        tracks=[
            {"lamps": "group:shot_arrows", "order": "left_right", "t": 0.0, "step": 0.07, "hold": 0.24, "fadeOut": 0.20, "color": "yellow"},
            {"flashers": ["flasher_eq_crown"], "t": 0.04, "hold": 0.10, "fadeOut": 0.18, "color": "yellow", "intensity": 0.84, "bloomRadius": 84.0},
            {"ballTrail": {"t": 0.0, "seconds": 0.98, "color": "yellow", "lengthSamples": 13}},
            {"sound": "sfx_captive_pick", "t": 0.0},
            _hud(
                1.05, "{count}-WAY RIFF!", "+{points}", "COMBO",
                "yellow", 2.0, "fast_chase", 2.0,
                board_mode="strip_banner", transition="vertical_flip",
                strip_title="{count}-WAY RIFF!", strip_subtitle="+{points}",
                replaces_score=True, replaces_score_sec=0.92,
                board_fx="fx_spark_2", board_anim="riff_pick_shred",
            ),
        ],
    ))
    reg_msg("combo:step", "{count}-WAY RIFF!", "+{points}", 1.05, 5, "yellow")

    shows.append(_show(
        "combo_voltage_shred", "combo:voltage_shred", 1.65, 8, demo_values={"count": "5", "points": "2,400,000"},
        tracks=[
            {"gi": [[0.0, 0.58], [0.16, 0.96, "yellow"], [1.1, 0.68], [1.65, 0.58]], "easing": "easeOutCubic"},
            {"lamps": ["group:shot_arrows", "group:shot_pips"], "order": "radial_out", "origin": [260, 460], "t": 0.0, "step": 0.03, "hold": 0.34, "fadeOut": 0.24, "palette": ["yellow", "blue", "purple"]},
            {"flashers": ["flasher_roof_left", "flasher_kaiju_top", "flasher_vinyl_top", "flasher_eq_crown"], "order": "left_right", "t": 0.04, "step": 0.10, "hold": 0.14, "fadeOut": 0.22, "color": "yellow", "intensity": 0.98, "bloomRadius": 100.0},
            {"fx": "fx_jackpot_ring", "sheet": "flashers_and_fx", "at": [288, 420], "t": 0.05, "seconds": 0.72, "scale": [0.4, 2.4], "alpha": [1.0, 0.0], "color": "yellow", "additive": True},
            {"sprite": "char_blue_guitarist", "frame": "encore_cheer", "t": 0.0, "seconds": 1.55},
            {"shake": {"t": 0.04, "units": 6.0, "seconds": 0.28, "freqHz": 26.0}},
            {"sound": "sfx_jackpot", "t": 0.0},
            _hud(
                1.65, "{count}-WAY SHRED!", "+{points}", "SHRED!",
                "yellow", 2.2, "fast_chase", 2.2,
                board_mode="full_board_takeover", transition="zoom_slam",
                strip_title="VOLTAGE SHRED!", strip_subtitle="+{points}",
                replaces_score=True, replaces_score_sec=1.40,
                board_fx="fx_jackpot_ring", board_anim="riff_pick_shred",
            ),
        ],
    ))
    reg_msg("combo:voltage_shred", "VOLTAGE SHRED!", "+{points}", 1.65, 8, "yellow")

    # =========================================================================
    # D. BANKS, UTILITY EVENTS & STAGE TECH BACKSTAGE PERKS
    # =========================================================================
    for sid, ev, lgroup, fls, col, title, sub, stitle, ssub, snd, banim in [
        ("kaiju_vocal_charge",  "lock:kaiju_charge", "group:kaiju_charge", ["flasher_kaiju_top"], "yellow", "VOCAL ROAR CHARGE", "{left} TO FEED!",  "ROAR CHARGE!",     "{left} TO FEED!",  "sfx_kaiju_jaw",      "kaiju_roar_spotlight"),
        ("bank_rok_clear",      "bank:rok",          "group:bank_rok",     ["flasher_solo_left"], "red",    "R-O-K BREAKERS!",   "BONUS {bonus_x}X", "R-O-K BREAKERS!",  "BONUS {bonus_x}X", "sfx_drop_jam_rok",   "blackout_lightning"),
        ("bank_amp_clear",      "bank:amp",          "group:bank_amp",     ["flasher_amp_left"],  "yellow", "A-M-P OVERDRIVE!",  "{db} DB SURGE",    "A-M-P CLEAR!",     "{db} DB SURGE",    "sfx_amp_standup",    "eq_spectrum_wave"),
        ("bank_solo_clear",     "bank:solo",         "group:bank_solo",    ["flasher_solo_left"], "blue",   "SOLO BANK CLEAR!",  "+{points}",        "SOLO BANK CLEAR!", "+{points}",        "sfx_amp_standup",    "riff_pick_shred"),
        ("bank_speakers_clear", "bank:speakers",     "group:bank_speaker", ["flasher_vuk_right"], "purple", "DJ BASS BOOST!",    "VINYL {rpm} RPM",  "DJ BASS BOOST!",   "VINYL {rpm} RPM",  "sfx_turntable_whirl","vinyl_spin_78rpm"),
        ("bank_stage_clear",    "bank:stage_lights", "group:stage_lights", ["flasher_eq_crown"],  "blue",   "STAGE SPOTLIGHTS!", "BONUS {bonus_x}X", "STAGE LIGHTS!",    "BONUS {bonus_x}X", "sfx_rollover_amp",   "eq_spectrum_wave"),
    ]:
        shows.append(_show(
            sid, ev, 1.15, 5,
            tracks=[
                {"lamps": lgroup, "keys": [[0.0, 1.0, col], [0.55, 0.85, "yellow"], [1.15, 0.0]], "easing": "easeOutCubic"},
                {"flashers": fls, "t": 0.02, "hold": 0.12, "fadeOut": 0.20, "color": col, "intensity": 0.90, "bloomRadius": 88.0},
                {"sound": snd, "t": 0.0},
                _hud(
                    1.15, title, sub, "BANK CLEAR",
                    col, 1.9, "fast_chase", 2.0,
                    board_mode="strip_banner", transition="vertical_flip",
                    strip_title=stitle, strip_subtitle=ssub,
                    replaces_score=True, replaces_score_sec=1.00,
                    board_fx="fx_spark_2", board_anim=banim,
                ),
            ],
        ))
        reg_msg(ev, title, sub, 1.15, 5, col)

    for sid, ev, lset, col, title, sub, snd in [
        ("kickback_armed",   "kickback_lit",  ["lamp_kickback_ready"],      "yellow", "KICKBACK ARMED!",  "LEFT LANE GUARD", "sfx_kickback_amp"),
        ("post_rise_show",   "post_up",       ["lamp_shoot_again"],         "blue",   "STAGE SHIELD UP",  "{seconds}S LIVE", "sfx_kickback_amp"),
        ("post_drop_show",   "post_down",     ["lamp_shoot_again"],         "purple", "STAGE SHIELD OFF", "WATCH CENTER",    "sfx_diverter_stage"),
        ("diverter_open_fx", "diverter_open", ["lamp_vinyl_boost"],         "purple", "DJ DECK OPEN!",    "UPPER RIGHT!",    "sfx_diverter_stage"),
        ("backstage_lit",    "backstage_lit", ["lamp_shot_soundboard_arrow","lamp_extra_ball"], "purple", "BACKSTAGE LIT!", "SHOOT SOUNDBOARD", "sfx_soundboard_scoop"),
    ]:
        trks = [
            {"lamps": lset, "keys": [[0.0, 1.0, col], [0.5, 0.35, col], [0.95, 1.0, col]], "easing": "easeInOutSine"},
            {"sound": snd, "t": 0.0},
            _hud(
                1.05, title, sub, "STAGE TECH",
                col, 1.8, "chase", 1.8,
                board_mode="strip_banner", transition="wipe_left",
                strip_title=title, strip_subtitle=sub,
                replaces_score=True, replaces_score_sec=0.92,
                board_anim="eq_spectrum_wave",
            ),
        ]
        if ev == "post_up":
            trks.insert(0, {"sprite": "post_encore_save", "frame": "post_up", "t": 0.0, "seconds": 1.0})
        elif ev == "post_down":
            trks.insert(0, {"sprite": "post_encore_save", "frame": "post_down", "t": 0.0, "seconds": 1.0})
        shows.append(_show(sid, ev, 1.05, 5, tracks=trks))
        reg_msg(ev, title, sub, 1.05, 5, col)

    shows.append(_show(
        "backstage_perk_award", "bonus:backstage_perk", 1.75, 6,
        demo_values={"perk": "+35 DB SURGE", "points": "450,000"},
        tracks=[
            {"gi": [[0.0, 0.50], [0.20, 0.88, "purple"], [1.75, 0.54]], "easing": "easeOutCubic"},
            {"lamps": ["lamp_shot_soundboard_arrow", "group:eq_left"], "order": "bottom_up", "t": 0.0, "step": 0.08, "hold": 0.36, "fadeOut": 0.24, "color": "purple"},
            {"flashers": ["flasher_scoop_r", "flasher_eq_crown"], "order": "right_left", "t": 0.04, "step": 0.12, "hold": 0.14, "fadeOut": 0.22, "color": "purple", "intensity": 0.94, "bloomRadius": 94.0},
            {"fx": "fx_ripple", "sheet": "flashers_and_fx", "at": [464, 606], "t": 0.04, "seconds": 0.60, "scale": [0.5, 2.0], "alpha": [1.0, 0.0], "color": "purple", "additive": True},
            {"sprite": "char_blue_guitarist", "frame": "encore_cheer", "t": 0.06, "seconds": 1.5},
            {"sound": "sfx_soundboard_scoop", "t": 0.0},
            _hud(
                1.75, "{perk}", "+{points}", "BACKSTAGE",
                "purple", 2.0, "fast_chase", 2.0,
                board_mode="strip_banner", transition="zoom_slam",
                strip_title="{perk}", strip_subtitle="+{points}",
                replaces_score=True, replaces_score_sec=1.48,
                board_fx="fx_ripple", board_anim="eq_spectrum_wave",
            ),
        ],
    ))
    reg_msg("bonus:backstage_perk", "{perk}", "+{points}", 1.75, 6, "purple")

    # =========================================================================
    # E. ACT 1 — BLACKOUT CIRCUIT BREAKER (Playfield-Triggered via J-A-M + R-O-K!)
    # =========================================================================
    shows.append(_show(
        "act_blackout_start", "mode_start:blackout", 1.95, 6,
        demo_score=(6200000, 6800000), demo_values={"left": "3"},
        demo_balls=[{"path": [[176, 324], [140, 228], [152, 152], [258, 162], [374, 148], [452, 118], [504, 164]], "t": 0.35, "seconds": 1.5, "trailColor": "cyan", "elevated": True}],
        tracks=[
            {"gi": [[0.0, 0.50], [0.16, 0.10, "blue"], [0.50, 0.22, "blue"], [1.95, 0.16]], "easing": "easeOutCubic"},
            {"lamps": ["lamp_shot_crowd_ramp_arrow", "lamp_captive_boost", "lamp_shot_guitar_ramp_arrow", "lamp_mode_amp_overload"], "keys": [[0.0, 0.0], [0.25, 1.0, "cyan"], [0.85, 0.35, "yellow"], [1.45, 1.0, "cyan"], [1.95, 0.9]], "easing": "easeInOutSine"},
            {"flashers": ["flasher_roof_left", "flasher_vinyl_top"], "order": "alternating", "t": 0.18, "hold": 0.14, "fadeOut": 0.22, "repeats": 2, "repeatInterval": 0.65, "color": "cyan", "intensity": 0.96, "bloomRadius": 98.0},
            {"fx": "fx_spark_3", "sheet": "flashers_and_fx", "at": [260, 232], "t": 0.08, "seconds": 0.56, "scale": [0.6, 2.0], "alpha": [1.0, 0.0], "color": "cyan", "additive": True},
            {"shake": {"t": 0.06, "units": 6.5, "seconds": 0.34, "freqHz": 24.0}},
            {"sound": "sfx_kickback_amp", "t": 0.0},
            _hud(
                1.95, "ROOFTOP BLACKOUT!", "FLIP {left} BREAKERS", "SURGE LIVE",
                "cyan", 1.8, "fast_chase", 2.0,
                board_mode="strip_banner", transition="iris_burst",
                strip_title="ROOFTOP BLACKOUT", strip_subtitle="FLIP {left} BREAKERS",
                replaces_score=True, replaces_score_sec=1.55,
                board_fx="fx_spark_3", board_anim="blackout_lightning",
            ),
        ],
    ))
    reg_msg("mode_start:blackout", "ROOFTOP BLACKOUT!", "FLIP {left} BREAKERS", 1.95, 6, "cyan")

    shows.append(_show(
        "act_blackout_step", "mode:blackout_step", 1.15, 5, demo_values={"points": "1,800,000", "left": "2"},
        tracks=[
            {"gi": [[0.0, 0.16], [0.14, 0.68, "yellow"], [1.15, 0.22]], "easing": "easeOutCubic"},
            {"flashers": ["flasher_eq_crown", "flasher_kaiju_top"], "order": "bottom_up", "t": 0.0, "step": 0.10, "hold": 0.12, "fadeOut": 0.18, "color": "yellow", "intensity": 0.92, "bloomRadius": 92.0},
            {"fx": "fx_spark_2", "sheet": "flashers_and_fx", "at": [288, 380], "t": 0.02, "seconds": 0.42, "scale": [0.5, 1.7], "alpha": [1.0, 0.0], "color": "yellow", "additive": True},
            {"sound": "sfx_captive_pick", "t": 0.0},
            _hud(
                1.15, "BREAKER FLIPPED!", "+{points}", "{left} LEFT",
                "yellow", 2.0, "fast_chase", 2.0,
                board_mode="strip_banner", transition="vertical_flip",
                strip_title="BREAKER FLIPPED!", strip_subtitle="+{points}",
                replaces_score=True, replaces_score_sec=1.00,
                board_fx="fx_spark_2", board_anim="blackout_lightning",
            ),
        ],
    ))
    reg_msg("mode:blackout_step", "BREAKER FLIPPED!", "+{points}", 1.15, 5, "yellow")

    shows.append(_show(
        "act_blackout_complete", "mode_complete:blackout", 2.05, 7, demo_values={"points": "3,200,000"},
        tracks=[
            {"gi": [[0.0, 0.16], [0.22, 1.0, "yellow"], [1.4, 0.72], [2.05, 0.58]], "easing": "easeOutCubic"},
            {"lamps": "all", "order": "bottom_up", "t": 0.0, "step": 0.015, "hold": 0.30, "fadeOut": 0.26, "palette": ["cyan", "yellow", "blue"]},
            {"flashers": ["flasher_roof_left", "flasher_kaiju_top", "flasher_vinyl_top"], "order": "left_right", "t": 0.08, "step": 0.14, "hold": 0.14, "fadeOut": 0.22, "color": "yellow", "intensity": 0.98, "bloomRadius": 100.0},
            {"fx": "fx_jackpot_ring", "sheet": "flashers_and_fx", "at": [288, 420], "t": 0.10, "seconds": 0.76, "scale": [0.4, 2.5], "alpha": [1.0, 0.0], "color": "yellow", "additive": True},
            {"sprite": "char_blue_guitarist", "frame": "encore_cheer", "t": 0.0, "seconds": 1.85},
            {"shake": {"t": 0.08, "units": 6.0, "seconds": 0.30, "freqHz": 26.0}},
            {"sound": "sfx_jackpot", "t": 0.0},
            _hud(
                2.05, "POWER RESTORED!", "+{points}", "ACT CLEARED!",
                "yellow", 2.1, "fast_chase", 2.2,
                board_mode="full_board_takeover", transition="iris_burst",
                strip_title="POWER RESTORED!", strip_subtitle="+{points}",
                replaces_score=True, replaces_score_sec=1.70,
                board_fx="fx_jackpot_ring", board_anim="blackout_lightning",
            ),
        ],
    ))
    reg_msg("mode_complete:blackout", "POWER RESTORED!", "+{points}", 2.05, 7, "yellow")

    # =========================================================================
    # F. ACT 2 — VINYL SCRATCH DUEL (2-Ball -> 3-Ball Reverse-Spin Multiball!)
    # =========================================================================
    shows.append(_show(
        "vinyl_rpm_up", "mode:vinyl_rpm_up", 1.10, 5, demo_values={"rpm": "45", "left": "6"},
        tracks=[
            {"lamps": ["lamp_vinyl_boost", "group:bank_speaker"], "keys": [[0.0, 1.0, "purple"], [0.55, 0.8, "blue"], [1.10, 0.0]], "easing": "easeOutCubic"},
            {"toy": "toy_vinyl_turntable", "rpm": [[0.0, 24.0], [0.25, 48.0], [1.10, 36.0]], "easing": "easeOutCubic"},
            {"flashers": ["flasher_vinyl_top"], "t": 0.02, "hold": 0.12, "fadeOut": 0.18, "color": "purple", "intensity": 0.90, "bloomRadius": 88.0},
            {"sound": "sfx_turntable_whirl", "t": 0.0},
            _hud(
                1.10, "VINYL {rpm} RPM!", "{left} SPINS LEFT", "{rpm} RPM",
                "purple", 1.8, "chase", 1.9,
                board_mode="strip_banner", transition="wipe_left",
                strip_title="VINYL {rpm} RPM!", strip_subtitle="{left} SPINS LEFT",
                replaces_score=True, replaces_score_sec=0.95,
                board_fx="fx_ripple", board_anim="vinyl_spin_78rpm",
            ),
        ],
    ))
    reg_msg("mode:vinyl_rpm_up", "VINYL {rpm} RPM!", "{left} SPINS LEFT", 1.10, 5, "purple")

    shows.append(_show(
        "vinyl_duel_multiball", "multiball_start:vinyl_duel", 2.95, 8, music="music_multiball",
        demo_rising="pyro_up_idle", demo_score=(9400000, 12200000), demo_values={"balls": "2", "rpm": "78"},
        demo_balls=[
            {"path": [[330, 316], [356, 212], [344, 120], [260, 134], [156, 96], [92, 132], [64, 208], [108, 816]], "t": 0.30, "seconds": 2.4, "trailColor": "purple", "elevated": True},
            {"path": [[176, 324], [140, 228], [152, 152], [258, 162], [374, 148], [452, 118], [504, 164], [428, 792]], "t": 0.70, "seconds": 2.1, "trailColor": "blue", "elevated": True},
        ],
        tracks=[
            {"gi": [[0.0, 0.58], [0.20, 0.14, "purple"], [0.46, 0.98, "purple"], [1.8, 0.86, "blue"], [2.95, 0.82]], "easing": "easeInOutSine"},
            {"toy": "toy_vinyl_turntable", "rpm": [[0.0, 36.0], [0.42, 78.0], [2.95, 78.0]], "easing": "easeOutCubic"},
            {"toy": "toy_vinyl_turntable.tonearm", "angle": [[0.0, 0.0], [0.40, 22.0], [2.95, 22.0]], "easing": "easeInOutSine"},
            {"lamps": "all", "order": "counter_clockwise", "origin": [418, 208], "t": 0.36, "step": 0.012, "hold": 0.34, "fadeOut": 0.24, "repeats": 2, "repeatInterval": 1.15, "palette": ["purple", "blue", "yellow"]},
            {"flashers": ["flasher_vinyl_top", "flasher_roof_left", "flasher_vuk_right", "flasher_amp_left", "flasher_scoop_r"], "order": "clockwise", "origin": [288, 320], "t": 0.38, "step": 0.16, "hold": 0.14, "fadeOut": 0.20, "repeats": 2, "repeatInterval": 1.25, "color": "purple", "intensity": 0.98, "bloomRadius": 102.0},
            {"fx": "fx_jackpot_ring", "sheet": "flashers_and_fx", "at": [418, 208], "t": 0.40, "seconds": 0.82, "scale": [0.4, 2.6], "alpha": [1.0, 0.0], "color": "purple", "additive": True},
            {"sprite": "char_blue_guitarist", "frame": "encore_cheer", "t": 0.35, "seconds": 2.50},
            {"sprite": "char_yellow_drummer", "frame": "encore_cheer", "t": 0.35, "seconds": 2.50},
            {"ballTrail": {"t": 0.36, "seconds": 2.50, "color": "purple", "lengthSamples": 16}},
            {"shake": {"t": 0.38, "units": 8.0, "seconds": 0.42, "freqHz": 26.0}},
            {"music": "music_multiball", "t": 0.38},
            {"sound": "sfx_turntable_whirl", "t": 0.0},
            {"sound": "sfx_jackpot", "t": 0.40},
            _hud(
                2.95, "VINYL SCRATCH DUEL", "{balls} BALLS  {rpm} RPM", "REVERSE RAMPS",
                "purple", 2.1, "fast_chase", 2.2,
                board_mode="full_board_takeover", transition="iris_burst",
                strip_title="VINYL DUEL!", strip_subtitle="{balls} BALLS {rpm} RPM",
                replaces_score=True, replaces_score_sec=2.25,
                board_fx="fx_jackpot_ring", board_anim="vinyl_spin_78rpm",
            ),
        ],
    ))
    reg_msg("multiball_start:vinyl_duel", "VINYL SCRATCH DUEL", "{balls} BALLS  {rpm} RPM", 2.95, 8, "purple")

    shows.append(_show(
        "jackpot_vinyl_reverse", "jackpot:vinyl_reverse", 1.85, 7, demo_values={"points": "1,400,000"},
        tracks=[
            {"gi": [[0.0, 0.82], [0.16, 1.0, "purple"], [1.85, 0.82]], "easing": "easeOutCubic"},
            {"lamps": ["group:shot_arrows", "lamp_vinyl_boost"], "order": "counter_clockwise", "origin": [418, 208], "t": 0.0, "step": 0.08, "hold": 0.36, "fadeOut": 0.24, "color": "purple"},
            {"flashers": ["flasher_vinyl_top", "flasher_roof_left", "flasher_eq_crown"], "order": "left_right", "t": 0.04, "step": 0.12, "hold": 0.14, "fadeOut": 0.22, "color": "purple", "intensity": 0.96, "bloomRadius": 98.0},
            {"fx": "fx_jackpot_ring", "sheet": "flashers_and_fx", "at": [418, 208], "t": 0.04, "seconds": 0.72, "scale": [0.4, 2.4], "alpha": [1.0, 0.0], "color": "purple", "additive": True},
            {"sprite": "char_blue_guitarist", "frame": "encore_cheer", "t": 0.0, "seconds": 1.65},
            {"shake": {"t": 0.04, "units": 6.5, "seconds": 0.30, "freqHz": 26.0}},
            {"sound": "sfx_jackpot", "t": 0.0},
            _hud(
                1.85, "REVERSE JACKPOT!", "+{points}", "VINYL DUEL",
                "purple", 2.1, "fast_chase", 2.2,
                board_mode="full_board_takeover", transition="zoom_slam",
                strip_title="REVERSE JACKPOT!", strip_subtitle="+{points}",
                replaces_score=True, replaces_score_sec=1.55,
                board_fx="fx_jackpot_ring", board_anim="vinyl_spin_78rpm",
            ),
        ],
    ))
    reg_msg("jackpot:vinyl_reverse", "REVERSE JACKPOT!", "+{points}", 1.85, 7, "purple")

    shows.append(_show(
        "jackpot_vinyl_double", "jackpot:vinyl_double", 2.05, 8, demo_values={"points": "2,800,000"},
        tracks=[
            {"gi": [[0.0, 0.82], [0.14, 1.0, "yellow"], [1.2, 0.92, "purple"], [2.05, 0.82]], "easing": "easeOutCubic"},
            {"lamps": "all", "order": "radial_out", "origin": [418, 208], "t": 0.0, "step": 0.015, "hold": 0.36, "fadeOut": 0.26, "palette": ["yellow", "purple", "blue"]},
            {"flashers": ALL_FLASHERS, "order": "alternating", "t": 0.04, "hold": 0.14, "fadeOut": 0.20, "repeats": 3, "repeatInterval": 0.52, "color": "yellow", "intensity": 1.0, "bloomRadius": 106.0},
            {"fx": "fx_jackpot_ring", "sheet": "flashers_and_fx", "at": [288, 380], "t": 0.04, "seconds": 0.80, "scale": [0.4, 2.7], "alpha": [1.0, 0.0], "color": "yellow", "additive": True},
            {"sprite": "char_blue_guitarist", "frame": "encore_cheer", "t": 0.0, "seconds": 1.85},
            {"sprite": "char_yellow_drummer", "frame": "encore_cheer", "t": 0.0, "seconds": 1.85},
            {"shake": {"t": 0.04, "units": 7.8, "seconds": 0.36, "freqHz": 26.0}},
            {"sound": "sfx_jackpot", "t": 0.0},
            _hud(
                2.05, "DOUBLE REVERSE!", "+{points}", "DOUBLE!",
                "yellow", 2.2, "fast_chase", 2.3,
                board_mode="full_board_takeover", transition="iris_burst",
                strip_title="DOUBLE REVERSE!", strip_subtitle="+{points}",
                replaces_score=True, replaces_score_sec=1.70,
                board_fx="fx_jackpot_ring", board_anim="vinyl_spin_78rpm",
            ),
        ],
    ))
    reg_msg("jackpot:vinyl_double", "DOUBLE REVERSE!", "+{points}", 2.05, 8, "yellow")

    shows.append(_show(
        "add_ball_encore", "add_ball", 1.75, 7, demo_values={"balls": "3"},
        tracks=[
            {"gi": [[0.0, 0.82], [0.18, 1.0, "blue"], [1.75, 0.82]], "easing": "easeOutCubic"},
            {"lamps": ["group:plunger_chase", "group:shot_arrows"], "order": "bottom_up", "t": 0.0, "step": 0.06, "hold": 0.34, "fadeOut": 0.24, "color": "blue"},
            {"flashers": ["flasher_scoop_r", "flasher_vuk_right", "flasher_vinyl_top"], "order": "bottom_up", "t": 0.04, "step": 0.12, "hold": 0.14, "fadeOut": 0.22, "color": "blue", "intensity": 0.96, "bloomRadius": 98.0},
            {"fx": "fx_comet_trail", "sheet": "flashers_and_fx", "at": [541, 560], "t": 0.04, "seconds": 0.56, "scale": [0.7, 1.8], "alpha": [0.95, 0.0], "color": "blue", "additive": True},
            {"shake": {"t": 0.04, "units": 5.8, "seconds": 0.28, "freqHz": 26.0}},
            {"sound": "sfx_launch", "t": 0.0},
            {"sound": "sfx_extra_ball", "t": 0.16},
            _hud(
                1.75, "ENCORE ADD-A-BALL!", "{balls} BALLS LIVE", "{balls} BALLS",
                "blue", 2.1, "fast_chase", 2.2,
                board_mode="full_board_takeover", transition="zoom_slam",
                strip_title="ADD-A-BALL!", strip_subtitle="{balls} BALLS LIVE",
                replaces_score=True, replaces_score_sec=1.45,
                board_fx="fx_spark_3", board_anim="eq_spectrum_wave",
            ),
        ],
    ))
    reg_msg("add_ball", "ENCORE ADD-A-BALL!", "{balls} BALLS LIVE", 1.75, 7, "blue")

    shows.append(_show(
        "act_vinyl_complete", "mode_complete:vinyl_duel", 2.05, 7, demo_values={"points": "2,400,000"},
        tracks=[
            {"gi": [[0.0, 0.82], [0.20, 1.0, "purple"], [2.05, 0.82]], "easing": "easeOutCubic"},
            {"lamps": ["lamp_mode_vinyl_scratch", "group:bank_speaker", "group:shot_arrows"], "order": "clockwise", "origin": [418, 208], "t": 0.0, "step": 0.08, "hold": 0.36, "fadeOut": 0.24, "color": "purple"},
            {"flashers": ["flasher_vinyl_top", "flasher_kaiju_top", "flasher_roof_left"], "order": "right_left", "t": 0.06, "step": 0.12, "hold": 0.14, "fadeOut": 0.22, "color": "purple", "intensity": 0.98, "bloomRadius": 100.0},
            {"fx": "fx_jackpot_ring", "sheet": "flashers_and_fx", "at": [418, 208], "t": 0.06, "seconds": 0.74, "scale": [0.4, 2.5], "alpha": [1.0, 0.0], "color": "purple", "additive": True},
            {"sprite": "char_blue_guitarist", "frame": "encore_cheer", "t": 0.0, "seconds": 1.85},
            {"shake": {"t": 0.06, "units": 6.0, "seconds": 0.30, "freqHz": 26.0}},
            {"sound": "sfx_jackpot", "t": 0.0},
            _hud(
                2.05, "VINYL DUEL WON!", "+{points}", "ACT CLEARED!",
                "purple", 2.1, "fast_chase", 2.2,
                board_mode="full_board_takeover", transition="iris_burst",
                strip_title="VINYL DUEL WON!", strip_subtitle="+{points}",
                replaces_score=True, replaces_score_sec=1.70,
                board_fx="fx_jackpot_ring", board_anim="vinyl_spin_78rpm",
            ),
        ],
    ))
    reg_msg("mode_complete:vinyl_duel", "VINYL DUEL WON!", "+{points}", 2.05, 7, "purple")

    # =========================================================================
    # G. ACT 3 — STOMP-PIT DRUM THUNDER (Untimed 3-Wave Percussion Escalation!)
    # =========================================================================
    shows.append(_show(
        "act_drum_start", "mode_start:drum_thunder", 1.85, 6, demo_values={"wave": "1", "left": "8"},
        tracks=[
            {"gi": [[0.0, 0.50], [0.22, 0.88, "red"], [1.85, 0.66]], "easing": "easeOutCubic"},
            {"sprite": "post_encore_save", "frame": "post_up", "t": 0.0, "seconds": 1.80},
            {"sprite": "char_yellow_drummer", "frame": "encore_cheer", "t": 0.0, "seconds": 1.80},
            {"lamps": ["lamp_mode_drum_solo", "group:stage_lights"], "order": "radial_out", "origin": [418, 468], "t": 0.0, "step": 0.10, "hold": 0.36, "fadeOut": 0.24, "color": "red"},
            {"flashers": ["flasher_vuk_right", "flasher_scoop_r", "flasher_eq_crown"], "order": "top_down", "t": 0.06, "step": 0.12, "hold": 0.14, "fadeOut": 0.22, "color": "red", "intensity": 0.96, "bloomRadius": 98.0},
            {"fx": "fx_ripple", "sheet": "flashers_and_fx", "at": [418, 468], "t": 0.06, "seconds": 0.68, "scale": [0.5, 2.3], "alpha": [1.0, 0.0], "color": "red", "additive": True},
            {"shake": {"t": 0.06, "units": 6.2, "seconds": 0.30, "freqHz": 28.0}},
            {"sound": "sfx_drum_cymbal", "t": 0.0},
            {"sound": "sfx_drum_snare", "t": 0.16},
            _hud(
                1.85, "DRUM THUNDER!", "WAVE {wave} - {left} HITS", "SHIELD UP",
                "red", 2.0, "fast_chase", 2.1,
                board_mode="strip_banner", transition="zoom_slam",
                strip_title="DRUM THUNDER!", strip_subtitle="WAVE {wave} {left} HITS",
                replaces_score=True, replaces_score_sec=1.50,
                board_fx="fx_ripple", board_anim="drum_thunder_cheer",
            ),
        ],
    ))
    reg_msg("mode_start:drum_thunder", "DRUM THUNDER!", "WAVE {wave} - {left} HITS", 1.85, 6, "red")

    shows.append(_show(
        "act_drum_wave", "mode:drum_thunder_wave", 1.25, 5, demo_values={"wave": "2", "points": "1,800,000", "left": "12"},
        tracks=[
            {"sprite": "char_yellow_drummer", "frame": "encore_cheer", "t": 0.0, "seconds": 1.15},
            {"flashers": ["flasher_vuk_right", "flasher_scoop_r"], "order": "simultaneous", "t": 0.02, "hold": 0.14, "fadeOut": 0.20, "color": "yellow", "intensity": 0.94, "bloomRadius": 94.0},
            {"fx": "fx_spark_3", "sheet": "flashers_and_fx", "at": [418, 468], "t": 0.02, "seconds": 0.50, "scale": [0.5, 2.0], "alpha": [1.0, 0.0], "color": "yellow", "additive": True},
            {"shake": {"t": 0.02, "units": 5.4, "seconds": 0.26, "freqHz": 28.0}},
            {"sound": "sfx_drum_cymbal", "t": 0.0},
            _hud(
                1.25, "THUNDER WAVE {wave}!", "+{points}", "{left} HITS NEXT",
                "yellow", 2.0, "fast_chase", 2.0,
                board_mode="strip_banner", transition="vertical_flip",
                strip_title="THUNDER WAVE {wave}!", strip_subtitle="+{points}",
                replaces_score=True, replaces_score_sec=1.08,
                board_fx="fx_spark_3", board_anim="drum_thunder_cheer",
            ),
        ],
    ))
    reg_msg("mode:drum_thunder_wave", "THUNDER WAVE {wave}!", "+{points}", 1.25, 5, "yellow")

    shows.append(_show(
        "act_drum_complete", "mode_complete:drum_thunder", 2.15, 7, demo_values={"points": "3,600,000"},
        tracks=[
            {"gi": [[0.0, 0.66], [0.18, 1.0, "yellow"], [1.4, 0.72], [2.15, 0.58]], "easing": "easeOutCubic"},
            {"lamps": "all", "order": "radial_out", "origin": [418, 468], "t": 0.0, "step": 0.015, "hold": 0.34, "fadeOut": 0.26, "palette": ["red", "yellow", "purple", "blue"]},
            {"flashers": ALL_FLASHERS, "order": "radial_out", "origin": [418, 468], "t": 0.04, "step": 0.10, "hold": 0.14, "fadeOut": 0.22, "color": "yellow", "intensity": 1.0, "bloomRadius": 106.0},
            {"fx": "fx_jackpot_ring", "sheet": "flashers_and_fx", "at": [418, 468], "t": 0.06, "seconds": 0.80, "scale": [0.4, 2.6], "alpha": [1.0, 0.0], "color": "yellow", "additive": True},
            {"sprite": "char_yellow_drummer", "frame": "encore_cheer", "t": 0.0, "seconds": 2.0},
            {"shake": {"t": 0.06, "units": 7.5, "seconds": 0.36, "freqHz": 26.0}},
            {"sound": "sfx_jackpot", "t": 0.0},
            _hud(
                2.15, "LIGHTNING CRESCENDO", "+{points}", "ACT CLEARED!",
                "yellow", 2.2, "fast_chase", 2.3,
                board_mode="full_board_takeover", transition="iris_burst",
                strip_title="DRUM THUNDER WON", strip_subtitle="+{points}",
                replaces_score=True, replaces_score_sec=1.80,
                board_fx="fx_jackpot_ring", board_anim="drum_thunder_cheer",
            ),
        ],
    ))
    reg_msg("mode_complete:drum_thunder", "LIGHTNING CRESCENDO", "+{points}", 2.15, 7, "yellow")

    # =========================================================================
    # H. ACT 4 — KAIJU ROAR FEEDING FRENZY (Variable 2-to-4-Ball Capture Multiball!)
    # =========================================================================
    shows.append(_show(
        "kaiju_window_open", "lock:kaiju_open", 1.85, 6, demo_values={"seconds": "18"},
        tracks=[
            {"gi": [[0.0, 0.50], [0.22, 0.18, "red"], [0.80, 0.62, "red"], [1.85, 0.58]], "easing": "easeInOutSine"},
            {"toy": "toy_kaiju_singer.jaw", "angle": [[0.0, 0.0], [0.24, 44.0], [1.85, 44.0]], "easing": "easeOutBack"},
            {"lamps": ["group:locks", "lamp_kaiju_open", "lamp_shot_kaiju_mouth_arrow"], "keys": [[0.0, 0.0], [0.25, 1.0, "red"], [0.90, 0.35, "yellow"], [1.55, 1.0, "red"], [1.85, 0.9]], "easing": "easeInOutSine"},
            {"flashers": ["flasher_kaiju_top"], "t": 0.06, "hold": 0.24, "fadeOut": 0.26, "color": "red", "intensity": 1.0, "bloomRadius": 112.0},
            {"fx": "fx_ripple", "sheet": "flashers_and_fx", "at": [260, 186], "t": 0.14, "seconds": 0.65, "scale": [0.4, 2.2], "alpha": [1.0, 0.0], "color": "red", "additive": True},
            {"shake": {"t": 0.12, "units": 5.5, "seconds": 0.28, "freqHz": 24.0}},
            {"sound": "sfx_kaiju_jaw", "t": 0.0},
            _hud(
                1.85, "FEED THE KAIJU!", "{seconds}S JAW OPEN!", "JAW OPEN",
                "red", 2.0, "fast_chase", 2.1,
                board_mode="strip_banner", transition="zoom_slam",
                strip_title="FEED THE KAIJU!", strip_subtitle="{seconds}S JAW OPEN!",
                replaces_score=True, replaces_score_sec=1.50,
                board_fx="fx_ripple", board_anim="kaiju_roar_spotlight",
            ),
        ],
    ))
    reg_msg("lock:kaiju_open", "FEED THE KAIJU!", "{seconds}S JAW OPEN!", 1.85, 6, "red")

    shows.append(_show(
        "kaiju_ball_fed", "lock:kaiju_fed", 1.65, 6, demo_values={"fed": "2", "points": "350,000", "seconds": "11"},
        tracks=[
            {"gi": [[0.0, 0.58], [0.16, 0.16, "red"], [0.70, 0.86, "yellow"], [1.65, 0.58]], "easing": "easeInOutSine"},
            {"toy": "toy_kaiju_singer.jaw", "angle": [[0.0, 44.0], [0.20, 8.0], [0.50, 44.0], [1.65, 44.0]], "easing": "easeOutBack"},
            {"lamps": ["group:locks", "lamp_kaiju_open"], "keys": [[0.0, 1.0, "red"], [0.6, 1.0, "yellow"], [1.65, 0.85]], "easing": "easeOutCubic"},
            {"flashers": ["flasher_kaiju_top"], "t": 0.08, "hold": 0.20, "fadeOut": 0.22, "color": "red", "intensity": 1.0, "bloomRadius": 110.0},
            {"fx": "fx_jackpot_ring", "sheet": "flashers_and_fx", "at": [260, 186], "t": 0.14, "seconds": 0.65, "scale": [0.4, 2.2], "alpha": [1.0, 0.0], "color": "red", "additive": True},
            {"shake": {"t": 0.16, "units": 6.2, "seconds": 0.30, "freqHz": 24.0}},
            {"sound": "sfx_kaiju_lock", "t": 0.0},
            _hud(
                1.65, "KAIJU FED ({fed})!", "+{points}", "{seconds}S LEFT",
                "red", 2.0, "fast_chase", 2.1,
                board_mode="strip_banner", transition="zoom_slam",
                strip_title="KAIJU FED {fed}!", strip_subtitle="+{points}", strip_badge="{seconds}S LEFT",
                replaces_score=True, replaces_score_sec=1.40,
                board_fx="fx_jackpot_ring", board_anim="kaiju_roar_spotlight",
            ),
        ],
    ))
    reg_msg("lock:kaiju_fed", "KAIJU FED ({fed})!", "+{points}", 1.65, 6, "red")

    # FLAGSHIP KAIJU FEEDBACK MULTIBALL (2-to-4 Balls, JAW STAYS WIDE OPEN!)
    shows.append(_show(
        "kaiju_feedback_multiball", "multiball_start:kaiju_feedback", 3.15, 8, music="music_multiball",
        demo_rising="pyro_up_idle", demo_score=(16400000, 22400000), demo_values={"balls": "4", "fed": "3"},
        demo_balls=[
            {"path": [[508, 310], [380, 270], [238, 460], [160, 868], [330, 316]], "t": 0.45, "seconds": 2.55, "trailColor": "red"},
            {"path": [[508, 310], [390, 290], [250, 510], [176, 868], [176, 324]], "t": 0.90, "seconds": 2.15, "trailColor": "yellow"},
            {"path": [[258, 224], [258, 360], [356, 502], [402, 740], [320, 898]], "t": 1.35, "seconds": 1.70, "trailColor": "blue"},
        ],
        tracks=[
            {"gi": [[0.0, 0.58], [0.18, 0.08, "red"], [0.42, 0.10, "red"], [0.60, 1.0, "purple"], [1.80, 0.88, "red"], [3.15, 0.82]], "easing": "easeInOutSine"},
            {"toy": "toy_kaiju_singer.jaw", "angle": [[0.0, 44.0], [3.15, 44.0]], "easing": "linear"},
            {"toy": "toy_vinyl_turntable", "rpm": [[0.0, 24.0], [0.50, 48.0], [3.15, 48.0]], "easing": "easeOutCubic"},
            {"sprite": "char_blue_guitarist", "frame": "encore_cheer", "t": 0.44, "seconds": 2.65},
            {"sprite": "char_yellow_drummer", "frame": "encore_cheer", "t": 0.44, "seconds": 2.65},
            {"lamps": "all", "order": "radial_out", "origin": [260, 186], "t": 0.44, "step": 0.012, "hold": 0.34, "fadeOut": 0.24, "repeats": 2, "repeatInterval": 1.25, "palette": ["red", "yellow", "blue", "purple"]},
            {"flashers": ["flasher_kaiju_top"], "t": 0.10, "hold": 0.26, "fadeOut": 0.18, "color": "red", "intensity": 1.0, "bloomRadius": 116.0},
            {"flashers": ALL_FLASHERS, "order": "top_down", "t": 0.48, "step": 0.11, "hold": 0.12, "fadeOut": 0.18, "repeats": 2, "repeatInterval": 1.25, "intensity": 1.0, "bloomRadius": 104.0},
            {"fx": "fx_jackpot_ring", "sheet": "flashers_and_fx", "at": [260, 186], "t": 0.44, "seconds": 0.82, "scale": [0.4, 2.7], "alpha": [1.0, 0.0], "color": "red", "additive": True},
            {"fx": "fx_spark_3", "sheet": "flashers_and_fx", "at": [260, 220], "t": 0.50, "seconds": 0.68, "scale": [0.6, 2.2], "alpha": [1.0, 0.0], "color": "yellow", "additive": True},
            {"ballTrail": {"t": 0.46, "seconds": 2.60, "color": "red", "lengthSamples": 16}},
            {"shake": {"t": 0.44, "units": 9.2, "seconds": 0.50, "freqHz": 24.0}},
            {"music": "music_multiball", "t": 0.44},
            {"sound": "sfx_kaiju_jaw", "t": 0.04},
            {"sound": "sfx_jackpot", "t": 0.48},
            {"sound": "sfx_stage_vuk", "t": 0.90},
            _hud(
                3.15, "KAIJU FEEDBACK!", "{balls} BALLS LIVE", "JAW STAYS OPEN",
                "red", 2.2, "fast_chase", 2.4,
                board_mode="full_board_takeover", transition="zoom_slam",
                strip_title="KAIJU FEEDBACK!", strip_subtitle="{balls} BALLS LIVE",
                replaces_score=True, replaces_score_sec=2.35,
                board_fx="fx_jackpot_ring", board_anim="kaiju_roar_spotlight",
            ),
        ],
    ))
    reg_msg("multiball_start:kaiju_feedback", "KAIJU FEEDBACK!", "{balls} BALLS LIVE", 3.15, 8, "red")

    shows.append(_show(
        "jackpot_kaiju_feedback", "jackpot:kaiju_feedback", 1.85, 7, demo_values={"points": "1,600,000"},
        tracks=[
            {"gi": [[0.0, 0.82], [0.16, 1.0, "yellow"], [1.85, 0.82]], "easing": "easeOutCubic"},
            {"lamps": "group:shot_arrows", "order": "radial_out", "origin": [260, 380], "t": 0.0, "step": 0.07, "hold": 0.36, "fadeOut": 0.24, "color": "yellow"},
            {"flashers": ["flasher_kaiju_top", "flasher_roof_left", "flasher_vinyl_top"], "order": "left_right", "t": 0.04, "step": 0.12, "hold": 0.14, "fadeOut": 0.20, "color": "yellow", "intensity": 0.96, "bloomRadius": 100.0},
            {"fx": "fx_jackpot_ring", "sheet": "flashers_and_fx", "at": [260, 360], "t": 0.04, "seconds": 0.72, "scale": [0.4, 2.4], "alpha": [1.0, 0.0], "color": "yellow", "additive": True},
            {"sprite": "char_blue_guitarist", "frame": "encore_cheer", "t": 0.0, "seconds": 1.65},
            {"shake": {"t": 0.04, "units": 6.6, "seconds": 0.30, "freqHz": 26.0}},
            {"sound": "sfx_jackpot", "t": 0.0},
            _hud(
                1.85, "FEEDBACK JACKPOT!", "+{points}", "JACKPOT!",
                "yellow", 2.1, "fast_chase", 2.2,
                board_mode="full_board_takeover", transition="zoom_slam",
                strip_title="FEEDBACK JACKPOT", strip_subtitle="+{points}",
                replaces_score=True, replaces_score_sec=1.55,
                board_fx="fx_jackpot_ring", board_anim="kaiju_roar_spotlight",
            ),
        ],
    ))
    reg_msg("jackpot:kaiju_feedback", "FEEDBACK JACKPOT!", "+{points}", 1.85, 7, "yellow")

    shows.append(_show(
        "super_lit_kaiju", "jackpot:kaiju_super_lit", 1.45, 7, demo_values={"points": "5,200,000"},
        tracks=[
            {"lamps": ["lamp_super_jackpot", "lamp_kaiju_open", "lamp_shot_kaiju_mouth_arrow"], "keys": [[0.0, 1.0, "gold"], [0.48, 0.3, "red"], [0.96, 1.0, "gold"], [1.45, 0.9]], "easing": "easeInOutSine"},
            {"flashers": ["flasher_kaiju_top"], "t": 0.04, "hold": 0.16, "fadeOut": 0.24, "color": "gold", "intensity": 0.98, "bloomRadius": 106.0},
            {"fx": "fx_ripple", "sheet": "flashers_and_fx", "at": [260, 186], "t": 0.04, "seconds": 0.56, "scale": [0.4, 2.1], "alpha": [1.0, 0.0], "color": "gold", "additive": True},
            {"sound": "sfx_kaiju_jaw", "t": 0.0},
            _hud(
                1.45, "MOUTH SUPER LIT!", "SHOOT KAIJU JAW!", "WORTH {points}",
                "gold", 2.1, "fast_chase", 2.2,
                board_mode="full_board_takeover", transition="wipe_left",
                strip_title="MOUTH SUPER LIT!", strip_subtitle="SHOOT KAIJU JAW!",
                replaces_score=True, replaces_score_sec=1.20,
                board_fx="fx_ripple", board_anim="kaiju_roar_spotlight",
            ),
        ],
    ))
    reg_msg("jackpot:kaiju_super_lit", "MOUTH SUPER LIT!", "SHOOT KAIJU JAW!", 1.45, 7, "gold")

    shows.append(_show(
        "jackpot_kaiju_super", "jackpot:kaiju_super", 2.35, 9,
        demo_score=(22400000, 27600000), demo_values={"points": "5,200,000"},
        demo_balls=[{"path": [[260, 560], [260, 260], [260, 186]], "t": 0.0, "seconds": 0.50, "trailColor": "gold"}],
        tracks=[
            {"gi": [[0.0, 0.82], [0.16, 1.0, "gold"], [1.3, 0.92, "red"], [2.35, 0.82]], "easing": "easeOutCubic"},
            {"lamps": "all", "order": "radial_out", "origin": [260, 186], "t": 0.0, "step": 0.014, "hold": 0.36, "fadeOut": 0.26, "palette": ["gold", "red", "blue", "purple"]},
            {"flashers": ALL_FLASHERS, "order": "alternating", "t": 0.04, "hold": 0.14, "fadeOut": 0.20, "repeats": 3, "repeatInterval": 0.54, "color": "gold", "intensity": 1.0, "bloomRadius": 108.0},
            {"fx": "fx_jackpot_ring", "sheet": "flashers_and_fx", "at": [260, 186], "t": 0.04, "seconds": 0.84, "scale": [0.4, 2.8], "alpha": [1.0, 0.0], "color": "gold", "additive": True},
            {"fx": "fx_spark_3", "sheet": "flashers_and_fx", "at": [260, 240], "t": 0.14, "seconds": 0.70, "scale": [0.6, 2.2], "alpha": [1.0, 0.0], "color": "red", "additive": True},
            {"sprite": "char_blue_guitarist", "frame": "encore_cheer", "t": 0.0, "seconds": 2.2},
            {"sprite": "char_yellow_drummer", "frame": "encore_cheer", "t": 0.0, "seconds": 2.2},
            {"shake": {"t": 0.04, "units": 8.4, "seconds": 0.40, "freqHz": 26.0}},
            {"sound": "sfx_jackpot", "t": 0.0},
            {"sound": "sfx_kaiju_jaw", "t": 0.22},
            _hud(
                2.35, "MOUTH SUPER!", "+{points}", "SUPER!",
                "gold", 2.2, "fast_chase", 2.4,
                board_mode="full_board_takeover", transition="iris_burst",
                strip_title="MOUTH SUPER!", strip_subtitle="+{points}",
                replaces_score=True, replaces_score_sec=1.95,
                board_fx="fx_jackpot_ring", board_anim="kaiju_roar_spotlight",
            ),
        ],
    ))
    reg_msg("jackpot:kaiju_super", "MOUTH SUPER!", "+{points}", 2.35, 9, "gold")

    shows.append(_show(
        "act_kaiju_complete", "mode_complete:kaiju_frenzy", 2.05, 7, demo_values={"points": "2,600,000"},
        tracks=[
            {"lamps": ["lamp_mode_guitar_shred", "group:locks"], "keys": [[0.0, 1.0, "red"], [1.0, 1.0, "gold"], [2.05, 0.8]], "easing": "easeOutCubic"},
            {"flashers": ["flasher_kaiju_top", "flasher_eq_crown"], "order": "top_down", "t": 0.04, "step": 0.14, "hold": 0.14, "fadeOut": 0.22, "color": "gold", "intensity": 0.96, "bloomRadius": 98.0},
            {"sound": "sfx_jackpot", "t": 0.0},
            _hud(
                2.05, "KAIJU TAMED!", "+{points}", "ACT CLEARED!",
                "gold", 2.1, "fast_chase", 2.2,
                board_mode="full_board_takeover", transition="iris_burst",
                strip_title="KAIJU TAMED!", strip_subtitle="+{points}",
                replaces_score=True, replaces_score_sec=1.70,
                board_fx="fx_jackpot_ring", board_anim="kaiju_roar_spotlight",
            ),
        ],
    ))
    reg_msg("mode_complete:kaiju_frenzy", "KAIJU TAMED!", "+{points}", 2.05, 7, "gold")

    # =========================================================================
    # I. RISING PYRO AMP-TOWER — 3-HIT SKYLINE DETONATION (0.36 s rise, 24 s hold!)
    # =========================================================================
    shows.append(_show(
        "pyro_riser_rise", "tower_rise", 2.10, 7,
        demo_rising="pyro_up_idle", demo_score=(12200000, 12850000),
        demo_values={"seconds": "24", "left": "3", "canisters": "0"},
        tracks=[
            {"gi": [[0.0, 0.68], [0.18, 0.16, "red"], [0.48, 0.96, "yellow"], [1.4, 0.72], [2.10, 0.68]], "easing": "easeInOutSine"},
            {"sprite": "rising_pyro_riser", "frame": "pyro_hidden", "t": 0.0, "seconds": 0.14},
            {"sprite": "rising_pyro_riser", "frame": "pyro_emerging", "t": 0.14, "seconds": 0.22},
            {"sprite": "rising_pyro_riser", "frame": "pyro_up_idle", "t": 0.36, "seconds": 1.74},
            {"lamps": "group:stage_lights", "keys": [[0.0, 0.0, "yellow"], [0.36, 1.0, "yellow"], [0.95, 0.30, "red"], [1.55, 1.0, "yellow"], [2.10, 0.9]], "easing": "easeInOutSine"},
            {"flashers": ["flasher_solo_left", "flasher_amp_left", "flasher_eq_crown"], "order": "radial_out", "origin": [182, 524], "t": 0.24, "step": 0.12, "hold": 0.14, "fadeOut": 0.22, "color": "yellow", "intensity": 1.0, "bloomRadius": 102.0},
            {"fx": "fx_jackpot_ring", "sheet": "flashers_and_fx", "at": [182, 524], "t": 0.34, "seconds": 0.72, "scale": [0.4, 2.2], "alpha": [1.0, 0.0], "color": "yellow", "additive": True},
            {"fx": "fx_spark_3", "sheet": "flashers_and_fx", "at": [182, 524], "t": 0.38, "seconds": 0.60, "scale": [0.5, 1.9], "alpha": [1.0, 0.0], "color": "red", "additive": True},
            {"shake": {"t": 0.22, "units": 8.0, "seconds": 0.40, "freqHz": 24.0}},
            {"sound": "sfx_pyro_riser_rise", "t": 0.0},
            _hud(
                2.10, "PYRO AMP TOWER!", "{seconds}S - {left} HITS", "ARMED {canisters}",
                "yellow", 2.0, "fast_chase", 2.2,
                board_mode="full_board_takeover", transition="zoom_slam",
                strip_title="PYRO AMP TOWER!", strip_subtitle="{seconds}S  {left} HITS",
                replaces_score=True, replaces_score_sec=1.75,
                board_fx="fx_spark_3", board_anim="pyro_tower_blast",
            ),
        ],
    ))
    reg_msg("tower_rise", "PYRO AMP TOWER!", "{seconds}S - {left} HITS", 2.10, 7, "yellow")

    shows.append(_show(
        "pyro_riser_ending", "tower_ending", 1.00, 5, demo_values={"seconds": "5"},
        tracks=[
            {"lamps": "group:stage_lights", "keys": [[0.0, 1.0, "red"], [0.48, 0.2, "yellow"], [1.00, 1.0, "red"]], "easing": "easeInOutSine"},
            _hud(
                1.00, "PYRO FUSE LOW!", "{seconds}S LEFT!", "HURRY!",
                "red", 2.0, "fast_chase", 2.0,
                board_mode="strip_banner", transition="vertical_flip",
                strip_title="PYRO FUSE LOW!", strip_subtitle="{seconds}S LEFT!",
                replaces_score=True, replaces_score_sec=0.88,
                board_fx="fx_spark_2", board_anim="pyro_tower_blast",
            ),
        ],
    ))
    reg_msg("tower_ending", "PYRO FUSE LOW!", "{seconds}S LEFT!", 1.00, 5, "red")

    shows.append(_show(
        "pyro_skyline_detonation", "bonus:skyline_detonation", 2.55, 8,
        demo_rising="pyro_up_hit", demo_score=(27600000, 33100000),
        demo_values={"points": "5,500,000", "db": "115"},
        tracks=[
            {"gi": [[0.0, 0.72], [0.16, 1.0, "yellow"], [1.2, 0.94, "red"], [2.55, 0.68]], "easing": "easeOutCubic"},
            {"sprite": "rising_pyro_riser", "frame": "pyro_up_hit", "t": 0.0, "seconds": 0.85},
            {"sprite": "rising_pyro_riser", "frame": "pyro_emerging", "t": 0.85, "seconds": 0.36},
            {"sprite": "rising_pyro_riser", "frame": "pyro_hidden", "t": 1.21, "seconds": 1.34},
            {"lamps": "all", "order": "radial_out", "origin": [182, 524], "t": 0.0, "step": 0.014, "hold": 0.38, "fadeOut": 0.26, "palette": ["yellow", "red", "purple", "blue"]},
            {"flashers": ALL_FLASHERS, "order": "radial_out", "origin": [182, 524], "t": 0.04, "step": 0.09, "hold": 0.14, "fadeOut": 0.22, "color": "yellow", "intensity": 1.0, "bloomRadius": 110.0},
            {"fx": "fx_jackpot_ring", "sheet": "flashers_and_fx", "at": [182, 524], "t": 0.02, "seconds": 0.84, "scale": [0.4, 2.8], "alpha": [1.0, 0.0], "color": "yellow", "additive": True},
            {"fx": "fx_jackpot_ring", "sheet": "flashers_and_fx", "at": [182, 524], "t": 0.36, "seconds": 0.80, "scale": [0.4, 2.5], "alpha": [1.0, 0.0], "color": "red", "additive": True},
            {"fx": "fx_spark_3", "sheet": "flashers_and_fx", "at": [182, 524], "t": 0.04, "seconds": 0.70, "scale": [0.6, 2.2], "alpha": [1.0, 0.0], "color": "yellow", "additive": True},
            {"sprite": "char_blue_guitarist", "frame": "encore_cheer", "t": 0.0, "seconds": 2.3},
            {"sprite": "char_yellow_drummer", "frame": "encore_cheer", "t": 0.0, "seconds": 2.3},
            {"shake": {"t": 0.0, "units": 9.0, "seconds": 0.48, "freqHz": 24.0}},
            {"sound": "sfx_jackpot", "t": 0.0},
            {"sound": "sfx_pyro_riser_lower", "t": 0.85},
            _hud(
                2.55, "SKYLINE DETONATION!", "+{points}", "{db} DB  BLAST!",
                "yellow", 2.2, "fast_chase", 2.4,
                board_mode="full_board_takeover", transition="iris_burst",
                strip_title="SKYLINE BLAST!", strip_subtitle="+{points}",
                replaces_score=True, replaces_score_sec=2.10,
                board_fx="fx_jackpot_ring", board_anim="pyro_tower_blast",
            ),
        ],
    ))
    reg_msg("bonus:skyline_detonation", "SKYLINE DETONATION!", "+{points}", 2.55, 8, "yellow")

    # =========================================================================
    # J. GRAND FINALE — HEADLINER ROOFTOP MELTDOWN (5-Ball Endurance, 8 Amp Fuses!)
    # =========================================================================
    shows.append(_show(
        "wizard_meltdown_lit", "mode:meltdown_lit", 1.65, 8,
        tracks=[
            {"lamps": ["lamp_wizard_encore", "lamp_shot_soundboard_arrow", "lamp_shot_kaiju_mouth_arrow"], "keys": [[0.0, 1.0, "gold"], [0.55, 0.25, "purple"], [1.10, 1.0, "gold"], [1.65, 0.9]], "easing": "easeInOutSine"},
            {"flashers": ["flasher_kaiju_top", "flasher_eq_crown", "flasher_scoop_r"], "order": "top_down", "t": 0.04, "step": 0.14, "hold": 0.16, "fadeOut": 0.22, "color": "gold", "intensity": 0.98, "bloomRadius": 102.0},
            {"sound": "sfx_jackpot", "t": 0.0},
            _hud(
                1.65, "MELTDOWN LIT!", "SHOOT SCOOP OR JAW", "FINALE READY",
                "gold", 2.1, "fast_chase", 2.2,
                board_mode="full_board_takeover", transition="wipe_left",
                strip_title="MELTDOWN LIT!", strip_subtitle="SCOOP OR KAIJU!",
                replaces_score=True, replaces_score_sec=1.35,
                board_fx="fx_spark_3", board_anim="meltdown_encore_finale",
            ),
        ],
    ))
    reg_msg("mode:meltdown_lit", "MELTDOWN LIT!", "SHOOT SCOOP OR JAW", 1.65, 8, "gold")

    shows.append(_show(
        "wizard_meltdown_start", "mode_start:meltdown", 3.35, 9, music="music_wizard",
        demo_rising="pyro_up_idle", demo_score=(44000000, 62000000),
        demo_values={"balls": "5", "fuses": "8"},
        demo_balls=[
            {"path": [[330, 316], [356, 212], [344, 120], [260, 134], [156, 96], [64, 208], [108, 816]], "t": 0.45, "seconds": 2.75, "trailColor": "gold", "elevated": True},
            {"path": [[176, 324], [140, 228], [152, 152], [258, 162], [452, 118], [504, 164], [428, 792]], "t": 0.85, "seconds": 2.35, "trailColor": "purple", "elevated": True},
            {"path": [[414, 594], [178, 868], [198, 522], [356, 396], [258, 224]], "t": 1.25, "seconds": 1.95, "trailColor": "blue"},
        ],
        tracks=[
            {"gi": [[0.0, 0.58], [0.16, 0.08, "purple"], [0.42, 0.12, "yellow"], [0.62, 1.0, "gold"], [2.0, 0.96, "purple"], [3.35, 0.94]], "easing": "easeInOutSine"},
            {"toy": "toy_kaiju_singer.jaw", "angle": [[0.0, 0.0], [0.22, 44.0], [3.35, 44.0]], "easing": "easeOutBack"},
            {"toy": "toy_vinyl_turntable", "rpm": [[0.0, 24.0], [0.45, 78.0], [3.35, 78.0]], "easing": "easeOutCubic"},
            {"toy": "toy_vinyl_turntable.tonearm", "angle": [[0.0, 0.0], [0.48, 22.0], [3.35, 22.0]], "easing": "easeInOutSine"},
            {"sprite": "post_encore_save", "frame": "post_up", "t": 0.44, "seconds": 2.90},
            {"sprite": "rising_pyro_riser", "frame": "pyro_emerging", "t": 0.42, "seconds": 0.36},
            {"sprite": "rising_pyro_riser", "frame": "pyro_up_idle", "t": 0.78, "seconds": 2.55},
            {"sprite": "char_blue_guitarist", "frame": "encore_cheer", "t": 0.42, "seconds": 2.90},
            {"sprite": "char_yellow_drummer", "frame": "encore_cheer", "t": 0.42, "seconds": 2.90},
            {"lamps": "all", "order": "bottom_up", "t": 0.44, "step": 0.012, "hold": 0.36, "fadeOut": 0.24, "repeats": 2, "repeatInterval": 1.35, "palette": ["gold", "purple", "blue", "red"]},
            {"flashers": ALL_FLASHERS, "order": "clockwise", "origin": [288, 440], "t": 0.46, "step": 0.12, "hold": 0.12, "fadeOut": 0.18, "repeats": 2, "repeatInterval": 1.35, "color": "gold", "intensity": 1.0, "bloomRadius": 112.0},
            {"fx": "fx_jackpot_ring", "sheet": "flashers_and_fx", "at": [288, 440], "t": 0.48, "seconds": 0.90, "scale": [0.4, 2.9], "alpha": [1.0, 0.0], "color": "gold", "additive": True},
            {"fx": "fx_jackpot_ring", "sheet": "flashers_and_fx", "at": [260, 186], "t": 1.30, "seconds": 0.85, "scale": [0.4, 2.5], "alpha": [1.0, 0.0], "color": "purple", "additive": True},
            {"fx": "fx_spark_3", "sheet": "flashers_and_fx", "at": [164, 526], "t": 0.78, "seconds": 0.72, "scale": [0.6, 2.2], "alpha": [1.0, 0.0], "color": "yellow", "additive": True},
            {"ballTrail": {"t": 0.44, "seconds": 2.85, "color": "gold", "lengthSamples": 18}},
            {"shake": {"t": 0.46, "units": 9.5, "seconds": 0.54, "freqHz": 24.0}},
            {"music": "music_wizard", "t": 0.44},
            {"sound": "sfx_kaiju_jaw", "t": 0.06},
            {"sound": "sfx_jackpot", "t": 0.50},
            {"sound": "sfx_pyro_riser_rise", "t": 0.62},
            _hud(
                3.35, "ROOFTOP MELTDOWN!", "BLOW {fuses} AMP FUSES!", "{balls} BALLS",
                "gold", 2.2, "fast_chase", 2.4,
                board_mode="full_board_takeover", transition="iris_burst",
                strip_title="ROOFTOP MELTDOWN", strip_subtitle="{balls} BALLS {fuses} FUSE",
                replaces_score=True, replaces_score_sec=2.40,
                board_fx="fx_jackpot_ring", board_anim="meltdown_encore_finale",
            ),
        ],
    ))
    reg_msg("mode_start:meltdown", "ROOFTOP MELTDOWN!", "BLOW {fuses} AMP FUSES!", 3.35, 9, "gold")

    shows.append(_show(
        "jackpot_fuse_blow", "jackpot:fuse_blow", 1.90, 7, demo_values={"points": "2,200,000", "fuses": "5"},
        tracks=[
            {"gi": [[0.0, 0.94], [0.14, 1.0, "yellow"], [1.90, 0.94]], "easing": "easeOutCubic"},
            {"lamps": "group:shot_arrows", "order": "radial_out", "origin": [288, 420], "t": 0.0, "step": 0.06, "hold": 0.34, "fadeOut": 0.24, "color": "gold"},
            {"flashers": ["flasher_roof_left", "flasher_kaiju_top", "flasher_vinyl_top"], "order": "left_right", "t": 0.04, "step": 0.10, "hold": 0.14, "fadeOut": 0.20, "color": "gold", "intensity": 1.0, "bloomRadius": 104.0},
            {"fx": "fx_spark_3", "sheet": "flashers_and_fx", "at": [288, 400], "t": 0.04, "seconds": 0.65, "scale": [0.6, 2.2], "alpha": [1.0, 0.0], "color": "gold", "additive": True},
            {"shake": {"t": 0.04, "units": 6.8, "seconds": 0.30, "freqHz": 26.0}},
            {"sound": "sfx_jackpot", "t": 0.0},
            _hud(
                1.90, "AMP FUSE BLOWN!", "+{points}", "{fuses} FUSES LEFT",
                "gold", 2.1, "fast_chase", 2.3,
                board_mode="full_board_takeover", transition="zoom_slam",
                strip_title="AMP FUSE BLOWN!", strip_subtitle="+{points}",
                replaces_score=True, replaces_score_sec=1.55,
                board_fx="fx_spark_3", board_anim="meltdown_encore_finale",
            ),
        ],
    ))
    reg_msg("jackpot:fuse_blow", "AMP FUSE BLOWN!", "+{points}", 1.90, 7, "gold")

    shows.append(_show(
        "jackpot_festival_immortal", "jackpot:festival_immortal", 2.75, 9, demo_values={"points": "18,000,000"},
        tracks=[
            {"gi": [[0.0, 0.94], [0.16, 1.0, "gold"], [1.4, 0.96, "purple"], [2.75, 0.94]], "easing": "easeOutCubic"},
            {"lamps": "all", "order": "radial_out", "origin": [288, 440], "t": 0.0, "step": 0.013, "hold": 0.36, "fadeOut": 0.24, "repeats": 2, "repeatInterval": 1.18, "palette": ["gold", "yellow", "purple", "blue"]},
            {"flashers": ALL_FLASHERS, "order": "alternating", "t": 0.04, "hold": 0.14, "fadeOut": 0.18, "repeats": 4, "repeatInterval": 0.56, "color": "gold", "intensity": 1.0, "bloomRadius": 114.0},
            {"fx": "fx_jackpot_ring", "sheet": "flashers_and_fx", "at": [288, 440], "t": 0.04, "seconds": 0.90, "scale": [0.4, 3.0], "alpha": [1.0, 0.0], "color": "gold", "additive": True},
            {"sprite": "char_blue_guitarist", "frame": "encore_cheer", "t": 0.0, "seconds": 2.60},
            {"sprite": "char_yellow_drummer", "frame": "encore_cheer", "t": 0.0, "seconds": 2.60},
            {"shake": {"t": 0.04, "units": 9.2, "seconds": 0.48, "freqHz": 24.0}},
            {"sound": "sfx_jackpot", "t": 0.0},
            {"sound": "sfx_extra_ball", "t": 0.55},
            _hud(
                2.75, "FESTIVAL IMMORTAL!", "+{points}", "ENCORE LAPS!",
                "gold", 2.2, "fast_chase", 2.4,
                board_mode="full_board_takeover", transition="iris_burst",
                strip_title="IMMORTAL WIN!", strip_subtitle="+{points}", strip_badge="IMMORTAL!",
                replaces_score=True, replaces_score_sec=2.30,
                board_fx="fx_jackpot_ring", board_anim="meltdown_encore_finale",
            ),
        ],
    ))
    reg_msg("jackpot:festival_immortal", "FESTIVAL IMMORTAL!", "+{points}", 2.75, 9, "gold")

    shows.append(_show(
        "jackpot_encore_lap", "jackpot:encore_lap", 1.75, 8, demo_values={"points": "3,500,000"},
        tracks=[
            {"lamps": "group:shot_arrows", "order": "clockwise", "origin": [260, 480], "t": 0.0, "step": 0.07, "hold": 0.34, "fadeOut": 0.24, "color": "gold"},
            {"flashers": ["flasher_roof_left", "flasher_vinyl_top"], "order": "left_right", "t": 0.04, "step": 0.12, "hold": 0.14, "fadeOut": 0.20, "color": "gold", "intensity": 0.96, "bloomRadius": 98.0},
            {"fx": "fx_jackpot_ring", "sheet": "flashers_and_fx", "at": [288, 380], "t": 0.04, "seconds": 0.68, "scale": [0.4, 2.3], "alpha": [1.0, 0.0], "color": "gold", "additive": True},
            {"shake": {"t": 0.04, "units": 6.0, "seconds": 0.26, "freqHz": 26.0}},
            {"sound": "sfx_jackpot", "t": 0.0},
            _hud(
                1.75, "ENCORE OVERLOAD!", "+{points}", "ENCORE LAP",
                "gold", 2.1, "fast_chase", 2.2,
                board_mode="full_board_takeover", transition="zoom_slam",
                strip_title="ENCORE OVERLOAD!", strip_subtitle="+{points}",
                replaces_score=True, replaces_score_sec=1.45,
                board_fx="fx_jackpot_ring", board_anim="meltdown_encore_finale",
            ),
        ],
    ))
    reg_msg("jackpot:encore_lap", "ENCORE OVERLOAD!", "+{points}", 1.75, 8, "gold")

    shows.append(_show(
        "wizard_meltdown_end", "mode_complete:meltdown", 2.45, 9, demo_values={"total": "38,400,000"},
        tracks=[
            {"gi": [[0.0, 0.94], [1.4, 0.62, "purple"], [2.45, 0.50]], "easing": "easeInOutSine"},
            {"lamps": "all", "order": "top_down", "t": 0.0, "step": 0.015, "hold": 0.28, "fadeOut": 0.32, "color": "gold"},
            {"music": "music_main", "t": 0.45},
            {"sound": "sfx_jackpot", "t": 0.0},
            _hud(
                2.45, "MELTDOWN COMPLETE!", "TOTAL +{total}", "LEGEND!",
                "gold", 1.8, "chase", 2.0,
                board_mode="full_board_takeover", transition="wipe_left",
                strip_title="MELTDOWN DONE!", strip_subtitle="+{total}",
                replaces_score=True, replaces_score_sec=2.05,
                board_fx="fx_jackpot_ring", board_anim="meltdown_encore_finale",
            ),
        ],
    ))
    reg_msg("mode_complete:meltdown", "MELTDOWN COMPLETE!", "TOTAL +{total}", 2.45, 9, "gold")

    # =========================================================================
    # K. TACTILE MICRO-FEEDBACK & HARDWARE SWITCH SHOWS (100% switch coverage, ZERO popups!)
    # =========================================================================
    shows.append(_show(
        "flip_feedback_left", "flip:left", 0.12, 2,
        tracks=[
            {"sprite": "flip_left", "frame": "main_left_flash", "t": 0.0, "seconds": 0.095},
            {"fx": "fx_spark_1", "sheet": "flashers_and_fx", "at": [192, 898], "t": 0.0, "seconds": 0.11, "scale": [0.35, 0.85], "alpha": [0.85, 0.0], "color": "blue", "additive": True},
            {"sound": "sfx_flip_left", "t": 0.0},
        ],
    ))
    shows.append(_show(
        "flip_feedback_right", "flip:right", 0.12, 2,
        tracks=[
            {"sprite": "flip_right", "frame": "main_right_flash", "t": 0.0, "seconds": 0.095},
            {"fx": "fx_spark_1", "sheet": "flashers_and_fx", "at": [332, 926], "t": 0.0, "seconds": 0.11, "scale": [0.35, 0.85], "alpha": [0.85, 0.0], "color": "red", "additive": True},
            {"sound": "sfx_flip_right", "t": 0.0},
        ],
    ))

    for sid, bpid, frame, fl, col, pos, snd, fx_f in [
        ("drum_snare_hit",  "bumper_drum_snare",  "red_hit",    "flasher_scoop_r",   "red",    [400, 426], "sfx_drum_snare",  "fx_spark_2"),
        ("drum_tom_l_hit",  "bumper_drum_tom_l",  "blue_hit",   "flasher_vuk_right", "blue",   [468, 474], "sfx_drum_tom",    "fx_spark_2"),
        ("drum_cymbal_hit", "bumper_drum_cymbal", "yellow_hit", "flasher_eq_crown",  "yellow", [378, 520], "sfx_drum_cymbal", "fx_spark_3"),
    ]:
        shows.append(_show(
            sid, f"hit:{bpid}", 0.34, 3,
            tracks=[
                {"sprite": bpid, "frame": frame, "t": 0.0, "seconds": 0.12},
                {"sprite": "char_yellow_drummer", "frame": "encore_cheer", "t": 0.0, "seconds": 0.30},
                {"flashers": [fl], "t": 0.0, "hold": 0.08, "fadeOut": 0.14, "color": col, "intensity": 0.78, "bloomRadius": 74.0},
                {"fx": fx_f, "sheet": "flashers_and_fx", "at": pos, "t": 0.0, "seconds": 0.24, "scale": [0.45, 1.35], "alpha": [1.0, 0.0], "color": col, "additive": True},
                {"fx": "fx_ripple", "sheet": "flashers_and_fx", "at": pos, "t": 0.02, "seconds": 0.26, "scale": [0.55, 1.45], "alpha": [0.85, 0.0], "color": col, "additive": True},
                {"shake": {"t": 0.0, "units": 2.4, "seconds": 0.14, "freqHz": 30.0}},
                {"sound": snd, "t": 0.0},
            ],
        ))

    shows.append(_show(
        "slingshot_kick", "hit:sling_amp_right", 0.28, 3,
        tracks=[
            {"sprite": "sling_amp_right", "frame": "right_kick", "t": 0.0, "seconds": 0.10},
            {"flashers": ["flasher_sling_r"], "t": 0.0, "hold": 0.09, "fadeOut": 0.14, "color": "red", "intensity": 0.88, "bloomRadius": 80.0},
            {"fx": "fx_spark_2", "sheet": "flashers_and_fx", "at": [392, 756], "t": 0.0, "seconds": 0.22, "scale": [0.5, 1.4], "alpha": [1.0, 0.0], "color": "yellow", "additive": True},
            {"shake": {"t": 0.0, "units": 2.8, "seconds": 0.14, "freqHz": 30.0}},
            {"sound": "sfx_slingshot", "t": 0.0},
        ],
    ))

    shows.append(_show(
        "drop_rok_hit", ["hit:drop_rok_r", "hit:drop_rok_o", "hit:drop_rok_k"], 0.48, 4,
        tracks=[
            {"lamps": ["group:bank_rok", "lamp_shot_rok_bank_arrow"], "keys": [[0.0, 1.0, "red"], [0.48, 0.0]], "easing": "easeOutCubic"},
            {"sprite": "char_blue_guitarist", "frame": "encore_cheer", "t": 0.0, "seconds": 0.44},
            {"fx": "fx_spark_2", "sheet": "flashers_and_fx", "at": [104, 680], "t": 0.0, "seconds": 0.28, "scale": [0.5, 1.4], "alpha": [1.0, 0.0], "color": "red", "additive": True},
            {"sound": "sfx_drop_jam_rok", "t": 0.0},
        ],
    ))

    shows.append(_show(
        "standup_amp_hit", ["hit:target_amp_a", "hit:target_amp_m", "hit:target_amp_p"], 0.40, 4,
        tracks=[
            {"lamps": "group:bank_amp", "keys": [[0.0, 1.0, "yellow"], [0.40, 0.0]], "easing": "easeOutCubic"},
            {"flashers": ["flasher_amp_left"], "t": 0.0, "hold": 0.09, "fadeOut": 0.16, "color": "yellow", "intensity": 0.84, "bloomRadius": 76.0},
            {"fx": "fx_spark_1", "sheet": "flashers_and_fx", "at": [74, 286], "t": 0.0, "seconds": 0.24, "scale": [0.45, 1.25], "alpha": [1.0, 0.0], "color": "yellow", "additive": True},
            {"sound": "sfx_amp_standup", "t": 0.0},
        ],
    ))

    shows.append(_show(
        "standup_solo_hit", ["hit:target_solo_1", "hit:target_solo_2", "hit:target_solo_3"], 0.40, 4,
        tracks=[
            {"lamps": "group:bank_solo", "keys": [[0.0, 1.0, "blue"], [0.40, 0.0]], "easing": "easeOutCubic"},
            {"flashers": ["flasher_solo_left"], "t": 0.0, "hold": 0.09, "fadeOut": 0.16, "color": "blue", "intensity": 0.84, "bloomRadius": 76.0},
            {"sprite": "char_blue_guitarist", "frame": "encore_cheer", "t": 0.0, "seconds": 0.38},
            {"fx": "fx_spark_1", "sheet": "flashers_and_fx", "at": [74, 436], "t": 0.0, "seconds": 0.24, "scale": [0.45, 1.25], "alpha": [1.0, 0.0], "color": "blue", "additive": True},
            {"sound": "sfx_amp_standup", "t": 0.0},
        ],
    ))

    shows.append(_show(
        "standup_speaker_hit", ["hit:target_speaker_hi", "hit:target_speaker_sub"], 0.44, 4,
        tracks=[
            {"lamps": "group:bank_speaker", "keys": [[0.0, 1.0, "purple"], [0.44, 0.0]], "easing": "easeOutCubic"},
            {"flashers": ["flasher_vuk_right"], "t": 0.0, "hold": 0.10, "fadeOut": 0.16, "color": "purple", "intensity": 0.84, "bloomRadius": 78.0},
            {"fx": "fx_ripple", "sheet": "flashers_and_fx", "at": [482, 240], "t": 0.0, "seconds": 0.30, "scale": [0.5, 1.5], "alpha": [0.95, 0.0], "color": "purple", "additive": True},
            {"sound": "sfx_amp_standup", "t": 0.0},
        ],
    ))

    shows.append(_show(
        "captive_pick_hit", "hit:captive_guitar_pick", 0.58, 4,
        tracks=[
            {"sprite": "captive_guitar_pick", "frame": "hit_flare", "t": 0.0, "seconds": 0.18},
            {"lamps": ["lamp_captive_boost", "group:eq_right"], "order": "bottom_up", "t": 0.0, "step": 0.05, "hold": 0.20, "fadeOut": 0.16, "color": "blue"},
            {"fx": "fx_spark_3", "sheet": "flashers_and_fx", "at": [212, 308], "t": 0.0, "seconds": 0.36, "scale": [0.5, 1.6], "alpha": [1.0, 0.0], "color": "blue", "additive": True},
            {"fx": "fx_ripple", "sheet": "flashers_and_fx", "at": [212, 308], "t": 0.04, "seconds": 0.40, "scale": [0.5, 1.7], "alpha": [0.90, 0.0], "color": "yellow", "additive": True},
            {"shake": {"t": 0.0, "units": 3.4, "seconds": 0.18, "freqHz": 28.0}},
            {"sound": "sfx_captive_pick", "t": 0.0},
        ],
    ))

    shows.append(_show(
        "spinner_rip", ["spin:spinner_left_lightning", "spin:spinner_vinyl_record", "enter:spinner_left_lightning", "enter:spinner_vinyl_record"], 0.46, 4,
        tracks=[
            {"lamps": ["lamp_vinyl_boost"], "keys": [[0.0, 1.0, "purple"], [0.46, 0.0]], "easing": "easeOutCubic"},
            {"flashers": ["flasher_vinyl_top"], "t": 0.0, "hold": 0.07, "fadeOut": 0.14, "color": "purple", "intensity": 0.78, "bloomRadius": 78.0},
            {"fx": "fx_spark_1", "sheet": "flashers_and_fx", "at": [362, 335], "t": 0.0, "seconds": 0.24, "scale": [0.45, 1.3], "alpha": [0.95, 0.0], "color": "purple", "additive": True},
            {"sound": "sfx_spinner_vinyl", "t": 0.0},
        ],
    ))

    shows.append(_show(
        "rollover_stage_ping",
        [
            "enter:roll_amp_skill_1", "enter:roll_amp_skill_2", "enter:roll_amp_skill_3",
            "enter:roll_stage_1", "enter:roll_stage_2", "enter:roll_stage_3",
            "enter:roll_left_outlane", "enter:roll_left_inlane", "enter:roll_right_inlane",
        ],
        0.32, 3,
        tracks=[
            {"lamps": ["group:stage_lights", "group:lower_lanes"], "keys": [[0.0, 0.90, "blue"], [0.32, 0.0]], "easing": "easeOutCubic"},
            {"sound": "sfx_rollover_amp", "t": 0.0},
        ],
    ))

    # Separate Ramp vs Return Rail shows -> ZERO `TWICE`! (Full-Stage X-Crossover Skybridges!)
    shows.append(_show(
        "ramp_guitar_run", "rail:ramp_guitar_fretboard", 1.35, 4,
        demo_balls=[{"path": [[330, 316], [356, 212], [344, 120], [260, 134], [156, 96], [92, 132], [64, 208]], "t": 0.0, "seconds": 1.2, "trailColor": "blue", "elevated": True}],
        tracks=[
            {"lamps": ["lamp_shot_guitar_ramp_arrow", "lamp_shot_guitar_ramp_pip_1", "lamp_shot_guitar_ramp_pip_2"], "order": "top_down", "t": 0.0, "step": 0.07, "hold": 0.30, "fadeOut": 0.22, "color": "blue"},
            {"flashers": ["flasher_vinyl_top", "flasher_roof_left"], "order": "right_left", "t": 0.08, "step": 0.18, "hold": 0.12, "fadeOut": 0.18, "color": "blue", "intensity": 0.92, "bloomRadius": 90.0},
            {"sprite": "char_blue_guitarist", "frame": "encore_cheer", "t": 0.0, "seconds": 1.25},
            {"fx": "fx_comet_trail", "sheet": "flashers_and_fx", "at": [260, 134], "t": 0.14, "seconds": 0.48, "scale": [0.8, 1.7], "alpha": [0.95, 0.0], "color": "blue", "additive": True},
            {"ballTrail": {"t": 0.0, "seconds": 1.30, "color": "blue", "lengthSamples": 14}},
            {"sound": "sfx_ramp_guitar", "t": 0.0},
        ],
    ))
    shows.append(_show(
        "rail_truss_left_spark", "rail:rail_truss_left", 0.55, 4,
        tracks=[
            {"flashers": ["flasher_amp_left", "flasher_solo_left"], "order": "top_down", "t": 0.0, "step": 0.14, "hold": 0.10, "fadeOut": 0.14, "color": "blue", "intensity": 0.72, "bloomRadius": 74.0},
            {"ballTrail": {"t": 0.0, "seconds": 0.50, "color": "blue", "lengthSamples": 10}},
        ],
    ))

    shows.append(_show(
        "ramp_crowd_surf_run", "rail:ramp_crowd_surf", 1.35, 4,
        demo_balls=[{"path": [[176, 324], [140, 228], [152, 152], [258, 162], [374, 148], [452, 118], [504, 164]], "t": 0.0, "seconds": 1.2, "trailColor": "red", "elevated": True}],
        tracks=[
            {"lamps": ["lamp_shot_crowd_ramp_arrow", "lamp_shot_crowd_ramp_pip_1", "lamp_shot_crowd_ramp_pip_2"], "order": "top_down", "t": 0.0, "step": 0.07, "hold": 0.30, "fadeOut": 0.22, "color": "red"},
            {"flashers": ["flasher_roof_left", "flasher_vinyl_top"], "order": "left_right", "t": 0.10, "step": 0.18, "hold": 0.12, "fadeOut": 0.18, "color": "red", "intensity": 0.92, "bloomRadius": 90.0},
            {"sprite": "char_yellow_drummer", "frame": "encore_cheer", "t": 0.0, "seconds": 1.25},
            {"fx": "fx_comet_trail", "sheet": "flashers_and_fx", "at": [258, 162], "t": 0.16, "seconds": 0.48, "scale": [0.8, 1.7], "alpha": [0.95, 0.0], "color": "red", "additive": True},
            {"ballTrail": {"t": 0.0, "seconds": 1.30, "color": "red", "lengthSamples": 14}},
            {"sound": "sfx_ramp_crowd_surf", "t": 0.0},
        ],
    ))
    shows.append(_show(
        "rail_truss_right_spark", "rail:rail_truss_right", 0.55, 4,
        tracks=[
            {"flashers": ["flasher_scoop_r", "flasher_sling_r"], "order": "top_down", "t": 0.0, "step": 0.14, "hold": 0.10, "fadeOut": 0.14, "color": "red", "intensity": 0.72, "bloomRadius": 74.0},
            {"ballTrail": {"t": 0.0, "seconds": 0.50, "color": "red", "lengthSamples": 10}},
        ],
    ))

    # Kickback Blast — pure LED Status Board callout (ZERO playfield popup!)
    shows.append(_show(
        "kickback_blast", "enter:kickback_amp_left", 0.92, 6,
        tracks=[
            {"sprite": "kickback_amp_left", "frame": "kickback_fire", "t": 0.0, "seconds": 0.22},
            {"lamps": ["lamp_kickback_ready", "lamp_roll_left_outlane"], "keys": [[0.0, 1.0, "yellow"], [0.42, 0.85, "red"], [0.92, 0.0]], "easing": "easeOutCubic"},
            {"flashers": ["flasher_solo_left", "flasher_amp_left"], "order": "bottom_up", "t": 0.0, "step": 0.10, "hold": 0.12, "fadeOut": 0.18, "color": "yellow", "intensity": 0.95, "bloomRadius": 90.0},
            {"fx": "fx_spark_3", "sheet": "flashers_and_fx", "at": [36, 848], "t": 0.0, "seconds": 0.42, "scale": [0.6, 1.7], "alpha": [1.0, 0.0], "color": "yellow", "additive": True},
            {"shake": {"t": 0.0, "units": 5.8, "seconds": 0.24, "freqHz": 28.0}},
            {"sound": "sfx_kickback_amp", "t": 0.0},
            _hud(
                0.92, "AMP KICKBACK!", "BALL SAVED!", "SAVED!",
                "yellow", 2.0, "fast_chase", 2.0,
                board_mode="strip_banner", transition="zoom_slam",
                strip_title="AMP KICKBACK!", strip_subtitle="BALL SAVED!",
                replaces_score=True, replaces_score_sec=0.80,
                board_fx="fx_spark_3", board_anim="blackout_lightning",
            ),
        ],
    ))

    # Separate physical hole feedback shows (suppressed when higher-tier event like kaiju:fed / backstage:perk fires!)
    shows.append(_show(
        "hole_kaiju_gulp", "enter:hole_kaiju_mouth", 0.65, 4,
        tracks=[
            {"flashers": ["flasher_kaiju_top"], "t": 0.0, "hold": 0.14, "fadeOut": 0.18, "color": "red", "intensity": 0.90, "bloomRadius": 94.0},
            {"fx": "fx_ripple", "sheet": "flashers_and_fx", "at": [260, 186], "t": 0.02, "seconds": 0.44, "scale": [0.4, 1.8], "alpha": [1.0, 0.0], "color": "red", "additive": True},
            {"sound": "sfx_kaiju_lock", "t": 0.0},
        ],
    ))
    shows.append(_show(
        "hole_stage_vuk_pop", "enter:hole_stage_vuk", 0.62, 4,
        tracks=[
            {"flashers": ["flasher_vuk_right"], "t": 0.0, "hold": 0.12, "fadeOut": 0.18, "color": "yellow", "intensity": 0.90, "bloomRadius": 88.0},
            {"fx": "fx_spark_3", "sheet": "flashers_and_fx", "at": [474, 326], "t": 0.02, "seconds": 0.44, "scale": [0.5, 1.7], "alpha": [1.0, 0.0], "color": "yellow", "additive": True},
            {"sound": "sfx_stage_vuk", "t": 0.0},
        ],
    ))
    shows.append(_show(
        "hole_soundboard_catch", "enter:hole_soundboard_scoop", 0.68, 4,
        tracks=[
            {"flashers": ["flasher_scoop_r"], "t": 0.0, "hold": 0.12, "fadeOut": 0.18, "color": "purple", "intensity": 0.88, "bloomRadius": 86.0},
            {"fx": "fx_ripple", "sheet": "flashers_and_fx", "at": [464, 606], "t": 0.02, "seconds": 0.46, "scale": [0.4, 1.8], "alpha": [1.0, 0.0], "color": "purple", "additive": True},
            {"sound": "sfx_soundboard_scoop", "t": 0.0},
        ],
    ))

    # Rising Pyro Riser physical hit & retract (normal timeout retract says STAGE CLEAR!)
    shows.append(_show(
        "pyro_riser_hit", "hit:rising_pyro_riser", 0.72, 4, demo_rising="pyro_up_hit",
        tracks=[
            {"sprite": "rising_pyro_riser", "frame": "pyro_up_hit", "t": 0.0, "seconds": 0.20},
            {"sprite": "rising_pyro_riser", "frame": "pyro_up_idle", "t": 0.20, "seconds": 0.52},
            {"lamps": "group:stage_lights", "keys": [[0.0, 1.0, "yellow"], [0.36, 0.9, "red"], [0.72, 0.5]], "easing": "easeOutCubic"},
            {"flashers": ["flasher_solo_left", "flasher_eq_crown"], "order": "simultaneous", "t": 0.0, "hold": 0.12, "fadeOut": 0.18, "color": "yellow", "intensity": 0.94, "bloomRadius": 94.0},
            {"fx": "fx_ripple", "sheet": "flashers_and_fx", "at": [164, 526], "t": 0.0, "seconds": 0.44, "scale": [0.5, 1.9], "alpha": [1.0, 0.0], "color": "yellow", "additive": True},
            {"fx": "fx_spark_3", "sheet": "flashers_and_fx", "at": [164, 526], "t": 0.0, "seconds": 0.38, "scale": [0.5, 1.7], "alpha": [1.0, 0.0], "color": "red", "additive": True},
            {"shake": {"t": 0.0, "units": 6.6, "seconds": 0.24, "freqHz": 28.0}},
            {"sound": "sfx_pyro_riser_hit", "t": 0.0},
        ],
    ))
    shows.append(_show(
        "pyro_riser_lower", "sunk:rising_pyro_riser", 0.95, 5, demo_rising="down",
        tracks=[
            {"sprite": "rising_pyro_riser", "frame": "pyro_emerging", "t": 0.0, "seconds": 0.32},
            {"sprite": "rising_pyro_riser", "frame": "pyro_hidden", "t": 0.32, "seconds": 0.63},
            {"sound": "sfx_pyro_riser_lower", "t": 0.0},
            _hud(
                0.95, "PYRO TOWER LOCKED", "STAGE CLEAR", "STAGE OPEN",
                "purple", 1.4, "chase", 1.4,
                board_mode="strip_banner", transition="fade",
                strip_title="PYRO LOCKED", strip_subtitle="STAGE CLEAR",
                replaces_score=True, replaces_score_sec=0.82,
                board_anim="pyro_tower_blast",
            ),
        ],
    ))

    return shows, messages
