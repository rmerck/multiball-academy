#!/usr/bin/env python3
"""
Voltage Fang Festival (`neon_monster_jam`) — 100% Original "BUILD THE MONSTER BAND"
Concert Ruleset, Synchronized 4-Stem Music Progression, Last-Ball Encore Chant,
120 Hz Zero-Popup LED Status Board Presentation, High-Contrast Concert Lighting,
and Complete Show Choreography (148 BPM beat grid: 0.405 s / 0.811 s / 1.622 s).

Imported by `make_layout_guide.py` to populate:
  - `layout.json["presentation"]` (`show_overlap_policy.json` v2.4, zero playfield popups)
  - `layout.json["rules"]` (Build The Monster Band 4-stem live progression, Full Band
    Multiball Sequential Band Solo Relay, Crowd Hype Duel 24 s Tug-of-War Multiball,
    Pyro Stage Rig 0.36 s / 18 s 3-Hit Curtain Blast, Volume Knob Soundcheck Spinner
    Skill Shot, Shuffled 5-Perk Backstage Rider Bag, 4-Ball 45 s Jumping-Spotlight
    Headliner Encore Finale, Once-Per-Game Last-Ball Encore Chant, all per-ball/tilt/
    drain/save-resume endings, and 63-lamp `lampStates`)
  - `layout.json["momentValues"]`, `layout.json["moments"]`, `layout.json["quietOnPurpose"]`
  - `layout.json["messages"]` (100% unified with LED Status Board shows, ZERO hardcoded numbers)
  - `layout.json["howToPlay"]` (5 ALL-CAPS pages, unified `"N/5  TITLE"` format)
  - `layout.json["shows"]` (ZERO playfield popups, ZERO truncated stripBadges, ZERO >20 char lines)
"""

ALL_FLASHERS = [
    "flasher_roof_left", "flasher_kaiju_top", "flasher_vinyl_top",
    "flasher_amp_left", "flasher_vuk_right", "flasher_solo_left",
    "flasher_scoop_r", "flasher_eq_crown", "flasher_sling_r",
]


def build_presentation() -> dict:
    return {
        "schemaVersion": "2.5",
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
            "note": "Pixels outside the sculpted 3D brushed-chrome Flying-V electric-guitar frame and fused lower-right vacuum-tube amplifier chassis are transparent (alpha=0) so the rooftop festival surround frames the cabinet seamlessly on every device.",
        },
        "gpuNotes": "Batch additive lamp and flasher blooms into a single half-res additive pass; route 100% of text, score awards, and animated callout graphics to the 120 Hz LED Status Board so the playfield stays unobstructed at locked 120 Hz.",
        "overlap": {
            "policyFile": "../../interface/show_overlap_policy.json",
            "policyVersion": "2.5",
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
                {"winner": "mode_start:encore_finale", "suppresses": ["enter:hole_*", "mode_complete:*", "multiball_start:*"]},
                {"winner": "multiball_start:*", "suppresses": ["mode_start:band_*", "enter:hole_*", "rail:*"]},
                {"winner": "bonus:tower_super", "suppresses": ["hit:rising_pyro_riser", "sunk:rising_pyro_riser"]},
                {"winner": "bonus:standing_ovation", "suppresses": ["rail:*", "enter:hole_*", "hit:bumper_*"]},
                {"winner": "jackpot:band_super", "suppresses": ["jackpot:*", "rail:*", "enter:hole_*"]},
                {"winner": "jackpot:super", "suppresses": ["jackpot:encore_spotlight", "rail:*", "enter:hole_*"]},
                {"winner": "jackpot:*", "suppresses": ["rail:*", "enter:hole_*"]},
                {"winner": "combo:grand", "suppresses": ["rail:*", "combo:step"]},
                {"winner": "mode_complete:*", "suppresses": ["rail:*", "enter:hole_*"]},
                {"winner": "mode_start:band_*", "suppresses": ["rail:*", "enter:hole_*", "bank:*"]},
                {"winner": "mode_start:backstage_rider", "suppresses": ["enter:hole_soundboard_scoop"]},
                {"winner": "skill_shot:*", "suppresses": ["enter:roll_*", "spin:*", "enter:spinner_*"]},
                {"winner": "tilt", "suppresses": ["tilt:warn_1", "tilt:warn_2", "nudge"]},
            ],
        },
        "giBaseline": {
            "attract": 0.38,
            "ballAtPlunger": 0.36,
            "idlePlay": 0.40,
            "modeActive": 0.46,
            "multiballActive": 0.52,
            "wizardActive": 0.58,
            "encoreChant": 0.14,
            "tiltLocked": 0.08,
            "gameOver": 0.22,
            "transitionEasing": "easeInOutSine",
        },
        "lampRendering": {
            "unlitAlpha": 0.0,
            "litAlpha": 1.0,
            "litBrightness": 1.48,
            "additiveBloom": True,
            "bloomRadiusMultiplier": 1.38,
            "bloomStrength": 0.84,
            "maxLargeFlashHz": 2.2,
            "ratesHz": {"blink_slow": 1.2, "blink_fast": 2.0, "pulse_smooth": 1.2},
            "namedColors": {"amber": "#FFB830"},
            "defaultEasing": "easeOutCubic",
        },
        "flasherRendering": {
            "unlitScale": 0.86,
            "litScale": 1.28,
            "additiveStarburst": True,
            "defaultBloomRadiusUnits": 124.0,
            "peakGain": 1.0,
            "attackMs": 22,
            "releaseMs": 210,
            "defaultEasing": "easeOutCubic",
        },
        "ballTrails": {
            "drumsOnly": {"enabled": True, "lengthSamples": 8, "color": "blue", "alpha": 0.36},
            "twoBandmates": {"enabled": True, "lengthSamples": 10, "color": "cyan", "alpha": 0.52},
            "threeBandmates": {"enabled": True, "lengthSamples": 13, "color": "purple", "alpha": 0.68},
            "fullBand": {"enabled": True, "lengthSamples": 16, "color": "yellow", "alpha": 0.84},
            "encoreFinale": {"enabled": True, "lengthSamples": 18, "color": "gold", "alpha": 0.94},
        },
        "cameraShake": {
            "maxAmplitudeUnits": 9.5,
            "dampingDecay": 3.4,
            "defaultFreqHz": 26.0,
            "disabledInReduceMotion": True,
        },
        "playfieldPopups": {
            "enabled": False,
            "policy": "DISABLED across Voltage Fang Festival. Zero floating score numbers or banners ever appear over the playfield. All live scores, band recruits, solo jackpots, hype duels, pyro countdowns, encore chants, and finale callouts render exclusively on the 120 Hz LED Status Board.",
        },
        "hudChoreography": {
            "role": "120 Hz Concert LED Status Board owning 100% of scores, band-roster status, solo jackpots, hype meter callouts, and animated concert backdrops on wide panels and compact portrait strips.",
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
            "widePanelLine1YNorm": 0.597,
            "widePanelLine2YNorm": 0.670,
            "hasStatusBulbs": True,
            "statusBulbsYNorm": 0.720,
            "widePanelMaxCharsPerLine": 20,
            "widePanelReplacesScoreOnTakeover": True,
            "widePanelTakeoverAllWindows": True,
            "widePanelTakeoverHoldRule": "min(2.4, show.seconds)",
            "postTakeoverBehavior": "return_directly_to_baseline_never_repeat_small",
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
            "stripPhaseModeByBoardMode": {
                "strip_banner": "single_phase_only",
                "full_board_takeover": "even_50_50_two_phase_split",
            },
            "tier5to6SinglePhase": True,
            "tier7to11PhaseSplitRatio": 0.50,
            "phaseSplitSec": 0.90,
            "bonusDurationSec": 2.2,
            "bonusSkippableByFlipper": True,
            "noMessageShowRule": "Shows without a hud track leave the LED Status Board message bay untouched and never render internal show IDs.",
            "baselineStatusDisplay": {
                "widePanelDefault": "Line 1 = live Band Roster count & Groove Multiplier (e.g. 'BAND 2/4  GROOVE 4X'); Line 2 = highest-priority active goal or timer (e.g. 'SHOOT GUITAR RAMP', 'SOLO 2/4: BASS RAMP', 'HYPE DUEL 18S  72%', 'PYRO RIG 14S  2 LEFT', 'FINALE 32S: MOUTH').",
                "portraitStripDefault": "Left Bay = live rolling comma-grouped score; Right Bay = compact status tag ('B2 4X', 'BAND 3/4', '18S HYPE', 'SOLO 2/4') cycling cleanly with ball number when idle.",
                "updatesLiveBetweenMessages": True,
            },
            "transitions": {
                "wipe_left":     {"enterSec": 0.20, "exitSec": 0.16, "easing": "easeOutCubic"},
                "zoom_slam":     {"enterSec": 0.22, "exitSec": 0.16, "scalePeak": 1.18, "easing": "easeOutBack"},
                "iris_burst":    {"enterSec": 0.24, "exitSec": 0.18, "easing": "easeOutQuart"},
                "vertical_flip": {"enterSec": 0.18, "exitSec": 0.16, "easing": "easeOutCubic"},
                "fade":          {"enterSec": 0.16, "exitSec": 0.14, "easing": "easeOutQuad"},
            },
            "boardAnimations": {
                "eq_spectrum_wave":      {"sheet": "inserts", "frame": "eq_bar", "motion": "bouncing_120hz_equalizer_bars"},
                "band_bass_groove":      {"sheet": "toy_vinyl_platter", "frame": "platter", "motion": "crimson_bass_wave_spin"},
                "band_guitar_shred":     {"sheet": "char_blue_guitarist", "frame": "encore_cheer", "motion": "blue_guitarist_power_chord_cheer"},
                "band_drums_thunder":    {"sheet": "char_yellow_drummer", "frame": "encore_cheer", "motion": "yellow_drummer_cymbal_crash"},
                "band_vocals_kaiju":     {"sheet": "toy_kaiju_head", "frame": "head_canopy", "motion": "kaiju_singer_vocal_roar_beam"},
                "hype_duel_vinyl":       {"sheet": "toy_vinyl_platter", "frame": "platter", "motion": "continuous_78rpm_tug_of_war_spin"},
                "pyro_curtain_blast":    {"sheet": "toy_rising_pyro", "frame": "pyro_up_hit", "motion": "hex_pyro_canister_firework_burst"},
                "encore_chant_crowd":    {"sheet": "flashers_and_fx", "frame": "fx_jackpot_ring", "motion": "stadium_encore_indigo_pulse"},
                "encore_finale_show":    {"sheet": "char_blue_guitarist", "frame": "encore_cheer", "motion": "full_band_headliner_spotlight_sweep"},
                "riff_pick_shred":       {"sheet": "captive_guitar_pick", "frame": "hit_flare", "motion": "crystal_pick_comet_streak"},
                "amp_short_static":      {"sheet": "flashers_and_fx", "frame": "fx_spark_2", "motion": "red_tube_overload_flicker"},
            },
        },
        "continuousToyMotion": {
            "toy_vinyl_turntable": {
                "rpmByBandCount": [14.0, 24.0, 36.0, 48.0],
                "hypeDuelRpm": 78.0,
                "attractRpm": 24.0,
                "spinAccelEasing": "easeOutCubic",
                "tonearmRestDeg": 0.0,
                "tonearmActiveDeg": 22.0,
                "tonearmEasing": "easeInOutSine",
            },
            "toy_kaiju_singer": {
                "headBobUnits": 2.0,
                "headBobHz": 0.65,
                "jawMode": "vertical_2_frame_discrete_zero_sideways_rotation",
                "jawClosedDeg": 0.0,
                "jawOpenDeg": 0.0,
                "throatSpinDegPerSec": 84.0,
                "mouthRemainsVisiblyOpen": True,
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
    """
    100% original BUILD THE MONSTER BAND + LAST-BALL ENCORE CHANT ruleset.
    Every start, step, reward, cap, reset, tilt, drain, save-resume, and game-over rule is explicit.
    """
    return {
        "ballsPerGame": 3,
        "coreSignature": "BUILD THE MONSTER BAND — every game begins with Drums alone; each recruited bandmate unmutes their synchronized live music stem on the beat, Full Band Multiball is the first time all 4 instruments rock together, and a non-tilted final-ball drain triggers the Crowd Encore Chant!",
        "musicLayers": {
            "syncMode": "sample_locked_parallel_loops",
            "bpm": 148,
            "sampleRateHz": 48000,
            "channels": 2,
            "bitDepth": 16,
            "beatQuantizedFadeMs": 220,
            "stems": [
                {"id": "music_main",         "name": "drums",  "file": "music_stem_drums.wav",  "instrument": "Drums",                    "bandmate": "Sparks the Drummer",  "activeByDefault": True,  "recruitEvent": "ball"},
                {"id": "music_layer_bass",   "name": "bass",   "file": "music_stem_bass.wav",   "instrument": "Fuzz Bass",                "bandmate": "Fuzz the Bassist",    "activeByDefault": False, "recruitEvent": "mode_start:band_bass"},
                {"id": "music_layer_guitar", "name": "guitar", "file": "music_stem_guitar.wav", "instrument": "Electric Guitar",          "bandmate": "Riff the Guitarist",  "activeByDefault": False, "recruitEvent": "mode_start:band_guitar"},
                {"id": "music_layer_lead",   "name": "lead",   "file": "music_stem_lead.wav",   "instrument": "Kaiju Lead + Vocal Roars", "bandmate": "Rex Decibel",         "activeByDefault": False, "recruitEvent": "mode_start:band_vocals"},
            ],
            "fullBandMixTrack": "music_main",
            "fullBandActiveStems": ["drums", "bass", "guitar", "lead"],
            "fullBandMixNote": "FULL BAND MULTIBALL keeps `music_main` (148 BPM) playing continuously with ALL 4 SYNCED STEMS ON (`drums + bass + guitar + lead`) for the entire multiball — never switching away to `music_multiball`!",
            "hypeDuelTrack": "music_multiball",
            "encoreFinaleTrack": "music_wizard",
            "encoreChantTrack": "music_wizard",
            "postTiltRestartRule": "On tilt, all music stems mute immediately (`music: stop`); on next ball serve / launch, active band stems (`music_main` + any carried-over recruited bandmates) restart cleanly from bar 1.",
        },
        "ballSaveSeconds": {
            "ballStart": 13.0,
            "fullBandMultiball": 14.0,
            "hypeDuelMultiball": 10.0,
            "encoreFinale": 18.0,
            "lastBallEncore": 0.0,
            "pauseWhileInPlunger": True,
        },
        "savePostSeconds": {
            "backstageShieldPerk": 16.0,
            "encoreFinale": 18.0,
            "retractOnTiltOrDrain": True,
        },
        "holeHoldMs": {"hole_kaiju_mouth": 640, "hole_stage_vuk": 320, "hole_soundboard_scoop": 780},
        "dropBankResets": {
            "rok": ["bank_complete", "new_ball"],
            "note": "ZERO guarded drop-target pocket! Rex Decibel's wide-open center-stage mouth accepts direct vocal-recruit and solo-jackpot shots at all times.",
        },
        "diverter": {
            "id": "diverter_stage_right",
            "restAngleDeg": 116.0,
            "activeAngleDeg": 146.0,
            "openWhen": "3X Live Instrument Spotlight is on the Vinyl Turntable OR during Crowd Hype Duel Multiball (routes fast right-arch balls onto the spinning Vinyl Platter).",
            "closeWhen": "When neither condition holds, on ball drain, or immediately on tilt.",
        },
        "tilt": {
            "warningsBeforeTilt": 2,
            "forgiveOneWarningEverySec": 5.0,
            "clearsBonus": True,
            "cancelsBallSave": True,
            "endsActiveMultiballOrEncore": True,
            "retractsPyroAndSavePost": True,
            "mutesMusicUntilNextBall": True,
            "skipsEncoreChantIfFinalBall": True,
        },
        "multiballOverlapPolicy": {
            "simultaneousMultiballsAllowed": False,
            "detail": "Only one multiball (`Full Band Multiball`, `Crowd Hype Duel`, or `Headliner Encore Finale`) runs at a time. Qualifying another while one is running holds Crowd Hype at 99% or keeps Encore Finale lit at the Scoop until play returns to 1 ball.",
        },
        "perBallResetsAndCarryover": {
            "resetsOnBallDrain": [
                "grooveMultiplier (returns to 1X)",
                "bonusMultiplier (returns to 1X)",
                "ampStrobe2xTimer (clears)",
                "riffComboChain (clears)",
                "risingPyroRiser (retracts and canister count resets to 0/3)",
                "crowdHypePercent (drops to 25% floor if above 25%, never below current if <= 25%)",
            ],
            "carriesOverAcrossBalls": [
                "recruitedBandmates (Bass, Guitar, Vocals stay in the band until Full Band Multiball finishes)",
                "bandCycleCount (number of Full Band Multiballs started this game)",
                "concertMilestones (Full Band Live, Sold-Out Stadium, Pyro Showstopper — 0 to 3)",
                "extraBallsAwardedCount (max 1 per game)",
                "backstageShuffleBagRemainingPerks",
                "kickbackArmedState (stays armed across balls until fired)",
                "encoreChantUsedFlag (once per game)",
            ],
        },
        "saveAndResume": {
            "supported": True,
            "checkpoint": "On pause or between balls, saves score, ball number, extraBallsAwarded, recruitedBandmates bitmask, bandCycleCount, concertMilestones, crowdHypePercent, grooveMultiplier, bonusMultiplier, kickbackArmed, backstageShuffleBag, and encoreChantUsed.",
        },
        "characterCheerBehavior": {
            "singleHitOrRampHoldMs": 1400,
            "multiballAndWizardToggleHz": 1.8,
            "appliesTo": ["char_blue_guitarist", "char_yellow_drummer"],
        },
        "grooveMultiplier": {
            "tiers": [1, 2, 4, 6, 8],
            "lamps": ["lamp_mult_2x", "lamp_mult_4x", "lamp_mult_6x", "lamp_mult_8x"],
            "drumHitsPerStep": 10,
            "alsoAdvancedBy": ["pyro_curtain_blast", "backstage_shield_groove_perk"],
            "resetsOnNewBall": True,
            "multiplies": [
                "all_base_switches", "bumpers", "slingshot", "rollovers", "spinners",
                "drop_targets_and_rok_bank", "standups_and_banks", "captive_guitar_pick",
                "ramps_base", "riff_combos",
            ],
            "doesNotMultiply": [
                "band_solo_jackpots", "band_jam_super", "sold_out_stadium_bonus",
                "pyro_curtain_blast", "encore_spotlight_jackpots", "standing_ovation_bonus",
                "end_of_ball_bonus", "backstage_flat_points",
            ],
        },
        "buildTheBand": {
            "startingInstrument": "Drums (stem_drums — active immediately on plunge)",
            "bandmatesToRecruit": {
                "bass": {
                    "event": "mode_start:band_bass",
                    "stem": "stem_bass",
                    "howFirstCycle": "2 shots up ramp_crowd_surf OR complete A-M-P standup bank",
                    "howNextCycles": "3 shots up ramp_crowd_surf OR complete A-M-P standup bank",
                    "recruitPoints": 750000,
                    "lamp": "lamp_lock_1",
                },
                "guitar": {
                    "event": "mode_start:band_guitar",
                    "stem": "stem_guitar",
                    "howFirstCycle": "2 shots up ramp_guitar_fretboard OR complete R-O-K drop bank",
                    "howNextCycles": "3 shots up ramp_guitar_fretboard OR complete R-O-K drop bank",
                    "recruitPoints": 750000,
                    "lamp": "lamp_lock_2",
                },
                "vocals": {
                    "event": "mode_start:band_vocals",
                    "stem": "stem_lead",
                    "howFirstCycle": "1 direct shot into open hole_kaiju_mouth",
                    "howNextCycles": "2 direct shots into open hole_kaiju_mouth",
                    "recruitPoints": 750000,
                    "lamp": "lamp_lock_3",
                },
            },
            "fullBandMultiball": {
                "trigger": "Recruiting all 3 bandmates (so all 4 synced stems — Drums, Bass, Guitar, Kaiju Lead + Vocal Roars — rock together continuously on `music_main` at 148 BPM for the ENTIRE multiball!).",
                "event": "multiball_start:full_band",
                "musicTrack": "music_main",
                "activeStems": ["drums", "bass", "guitar", "lead"],
                "balls": 3,
                "ballSaveSec": 14.0,
                "timed": False,
                "endsWhenBallsReach": 1,
                "soloRelayOrder": [
                    {"step": 1, "event": "jackpot:solo_drums",  "shot": "4 hits in 3-Drum Crescent", "points": 1400000},
                    {"step": 2, "event": "jackpot:solo_bass",   "shot": "ramp_crowd_surf",           "points": 1800000},
                    {"step": 3, "event": "jackpot:solo_guitar", "shot": "ramp_guitar_fretboard",     "points": 2200000},
                    {"step": 4, "event": "jackpot:solo_vocals", "shot": "hole_kaiju_mouth",          "points": 2600000},
                ],
                "bandJamSuper": {
                    "event": "jackpot:band_super",
                    "litBy": "Completing all 4 Solo Relay steps",
                    "collectAt": "Any bandmate shot (Drums, Crowd Ramp, Guitar Ramp, or Kaiju Mouth)",
                    "basePoints": 6000000,
                    "incrementPerCycle": 1500000,
                },
                "milestoneAwarded": "milestone_1_full_band",
                "onEnd": "Returns to 1-ball play, resets recruited bandmates back to Drums alone (`stem_drums`) for the next set, and keeps Milestone #1 permanently lit.",
            },
        },
        "crowdHypeDuel": {
            "meterRange": [0, 100],
            "idleGraceSec": 5.0,
            "idleDecayPerSec": 2.0,
            "gains": {"spinnerHalfTurn": 3, "djSpeaker": 14, "captivePick": 16, "ramp": 10, "archSkillShot": 25, "soundboardBase": 10},
            "turntableSpotlight": "Every 8 spinner turns OR hitting both DJ speakers rotates a 3X Live Instrument Spotlight across active bandmate stations (Drums -> Bass -> Guitar -> Vocals).",
            "duelMultiball": {
                "trigger": "Crowd Hype reaches 100% during single-ball play (held at 99% if another multiball is active).",
                "event": "multiball_start:hype_duel",
                "balls": 2,
                "ballSaveSec": 10.0,
                "durationSec": 24.0,
                "startHypePercent": 75,
                "drainPerSec": 8.0,
                "fightBackGains": {"switchOrBumper": 4, "spinnerHalfTurn": 3, "ramp": 18, "kaijuMouth": 22},
                "winCondition": "Keep Crowd Hype > 0% for the full 24.0 s OR push Hype back to 100% for early victory.",
                "winEvent": "mode_complete:hype_duel",
                "winBonusPoints": 4200000,
                "loseEvent": "mode:hype_duel_fade",
                "loseCondition": "Crowd Hype hits 0% OR live balls drop to 1 (keeps all points scored so far; resets Hype to 25%).",
                "milestoneAwardedOnWin": "milestone_2_sold_out_stadium",
            },
        },
        "pyroRiser": {
            "id": "rising_pyro_riser",
            "riseSeconds": 0.36,
            "holdSeconds": 18.0,
            "strictTimerNoTopUp": True,
            "reboundImpulse": 710.0,
            "trigger": "Recruiting your 2nd Bandmate OR starting Full Band Multiball OR Backstage Pyro Rig perk (waits until no ball overlaps opening).",
            "lowerTrigger": "After Hit 3 (`PYRO CURTAIN BLAST`), when strict 18.0 s fuse hits 0, on tilt, or on single-ball drain (resets canister progress to 0/3).",
            "canistersToDetonate": 3,
            "hitPoints": [550000, 1100000, 3400000],
            "climaxEvent": "bonus:tower_super",
            "climaxReward": "3,400,000 + Instant Target Sweep (auto-credits 1 unhit letter in R-O-K and A-M-P) + +1X Groove Multiplier (NO extra ball or add-a-ball).",
            "milestoneAwarded": "milestone_3_pyro_showstopper",
            "canisterLamps": ["lamp_roll_stage_1", "lamp_roll_stage_2", "lamp_roll_stage_3"],
        },
        "skillShot": {
            "name": "Volume Knob Soundcheck",
            "windowSec": 6.0,
            "cancelsOnFirstFlipper": True,
            "archCycleHz": 1.15,
            "soundcheckGold": {"event": "skill_shot:soundcheck", "spinsRequired": [4, 9], "points": 950000, "reward": "Instant Bassist Recruit (`stem_bass` drops in on beat!)"},
            "overdriveBlowout": {"event": "skill_shot:super", "spinsRequired": 10, "points": 1750000, "reward": "Instant Bassist Recruit + 15 s 2X Amp Strobe"},
            "rooftopArchChord": {"event": "skill_shot:arch_chord", "target": "lit roll_amp_skill_1..3", "points": 550000, "reward": "+25% Crowd Hype"},
        },
        "backstageRider": {
            "litBy": "Completing 3-Stage Solo Bank (target_solo_1..3) OR R-O-K drop bank.",
            "selectionMode": "5-perk non-repeating shuffle bag (each perk awarded once in random order before reshuffling — never a fixed ladder!).",
            "scoopPriorityOrder": [
                "1_start_headliner_encore_finale_if_qualified_and_single_ball",
                "2_collect_extra_ball_if_lit",
                "3_award_next_shuffled_backstage_rider_perk_if_lit",
                "4_base_soundboard_mix_60000_and_10pct_hype",
            ],
            "perksBag": [
                {"id": "instant_bandmate", "name": "INSTANT BANDMATE", "points": 750000,  "effect": "Recruit next unrecruited bandmate immediately (or +1,200,000 if Full Band live)"},
                {"id": "amp_strobe_2x",    "name": "AMP STROBE 2X",    "points": 500000,  "effect": "18 s 2X Amp Strobe scoring"},
                {"id": "pyro_rig_rise",    "name": "PYRO RIG LIVE",    "points": 450000,  "effect": "Raise rising_pyro_riser immediately (or +900,000 if already up)"},
                {"id": "shield_groove",    "name": "SHIELD + GROOVE",  "points": 550000,  "effect": "Raise post_encore_save 16 s + advance Groove Multiplier +1 tier"},
                {"id": "crowd_surf_cash",  "name": "CROWD SURF 1.5M",  "points": 1500000, "effect": "+1,500,000 + +35% Crowd Hype"},
            ],
        },
        "kickback": {
            "id": "kickback_amp_left",
            "startsLitOnBall1": True,
            "rearmedBy": ["full_band_multiball_start", "complete_target_solo_bank"],
            "oneShotTurnsOffOnFire": True,
            "impulse": 1380.0,
        },
        "extraBall": {
            "maxPerGame": 1,
            "litBy": "Completing any 2 of the 3 Concert Milestones (Full Band Live, Sold-Out Stadium, Pyro Showstopper).",
            "collectAt": "hole_soundboard_scoop",
            "alreadyCollectedFallbackPoints": 2500000,
        },
        "grandFinale": {
            "name": "Headliner Encore Finale",
            "qualification": "Complete all 3 Concert Milestones (Full Band Live + Sold-Out Stadium + Pyro Showstopper) -> lights lamp_wizard_encore at hole_soundboard_scoop or hole_kaiju_mouth.",
            "eventStart": "mode_start:encore_finale",
            "eventEnd": "mode_complete:encore_finale",
            "balls": 4,
            "timed": True,
            "durationSec": 45.0,
            "ballSaveSec": 18.0,
            "savePostSec": 18.0,
            "spotlightJumpIntervalSec": 8.0,
            "spotlightStations": ["ramp_guitar_fretboard", "ramp_crowd_surf", "hole_kaiju_mouth", "bumper_drum_snare", "captive_guitar_pick"],
            "spotlightEscalation": [2000000, 3500000, 5000000, 7500000],
            "spotlightCap": 7500000,
            "nonSpotlightSwitchFlatPoints": 50000,
            "endsWhen": "Strict 45.0 s timer expires OR live balls drop to 1 (whichever comes first).",
            "onEnd": "Fires mode_complete:encore_finale summary, resets all 3 Concert Milestones and band roster back to stem_drums so another Finale can be earned.",
        },
        "lastBallEncoreChant": {
            "oncePerGame": True,
            "trigger": "Non-tilted drain of final ball (Ball 3, or Extra Ball) after recruiting >= 2 Bandmates during the game — fires AFTER final End-of-Ball Bonus completes.",
            "chantEvent": "multiball_start:encore_chant",
            "chantSeconds": 3.24,
            "encoreStartEvent": "mode_start:encore_ball",
            "encoreSeconds": 15.0,
            "balls": 1,
            "allShotsMultiplier": 2,
            "standingOvationEvent": "bonus:standing_ovation",
            "standingOvationPoints": 3000000,
            "standingOvationMaxAwards": 4,
            "onTimerExpire": "Fires mode:encore_expired; ball remains live at 1X until drain (no second bonus tally); drain triggers game_over cleanly.",
            "onTiltDuringEncore": "Immediately forfeits Encore and triggers game_over.",
        },
        "points": {
            "bumperBase": 6500,
            "slingshot": 3000,
            "dropRokEach": 20000,
            "dropRokBank": 220000,
            "standupAmpEach": 14000,
            "standupAmpBank": 300000,
            "standupSoloEach": 14000,
            "standupSoloBank": 340000,
            "standupSpeakerEach": 16000,
            "standupSpeakerPair": 360000,
            "rolloverBase": 6000,
            "rolloverStageSet": 160000,
            "spinnerPerHalfTurn": 3500,
            "captivePickBase": 45000,
            "rampGuitarBase": 90000,
            "rampCrowdSurfBase": 90000,
            "holeKaijuBase": 80000,
            "holeStageVukDirect": 45000,
            "holeSoundboardBase": 60000,
            "comboShots": ["ramp_crowd_surf", "ramp_guitar_fretboard", "hole_kaiju_mouth", "spinner_left_lightning", "spinner_vinyl_record", "hole_stage_vuk"],
            "comboSteps": [300000, 750000, 1800000],
            "comboMaxWay": 4,
            "comboWindowSec": 3.6,
            "comboResetsAfterGrand": True,
        },
        "endOfBallBonus": {
            "perRamp": 20000,
            "perBandmateRecruited": 45000,
            "perDropTarget": 6500,
            "perStandupTarget": 4500,
            "perRollover": 3000,
            "perDrumBumper": 1500,
            "perPyroSlam": 45000,
            "multipliers": [1, 2, 3, 4, 6, 8],
            "advancedBy": ["bank_rok_complete", "roll_stage_1_2_3_complete_when_pyro_down", "backstage_shield_groove_perk"],
            "resetsOnNewBall": True,
            "forfeitedOnTilt": True,
        },
        "lampStates": {
            "group:amp_skill": "cycle_1.15Hz_yellow_while_ball_in_plunger_else_off",
            "group:plunger_chase": "bottom_up_0.11s_chase_while_ball_in_plunger_else_off",
            "group:shot_arrows": "pulse_2.0Hz_when_bandmate_recruit_solo_or_finale_spotlight_lit_steady_on_3x_spotlight_else_off",
            "group:shot_pips": "steady_when_shot_progress_reaches_pip_index_else_off",
            "group:eq_left": "steady_for_completed_concert_milestones_and_hype_tiers_pulse_1.8Hz_while_active",
            "group:eq_right": "steady_blue_yellow_for_live_groove_multiplier_2x_4x_6x_8x_and_top_red_for_encore_chant_armed",
            "group:wizard": "pulse_2.0Hz_gold_when_headliner_encore_finale_qualified_or_active_else_off",
            "group:locks": "steady_red_for_each_recruited_bandmate_bass_guitar_vocals_pulse_2.0Hz_during_full_band",
            "group:kaiju_charge": "steady_yellow_for_vocal_recruit_progress_and_encore_spotlight_beats_else_off",
            "group:bank_rok": "steady_red_for_each_standing_rok_drop_off_when_down",
            "group:bank_amp": "steady_yellow_for_each_hit_amp_target_pulse_when_1_left",
            "group:bank_solo": "steady_blue_for_each_hit_solo_target_pulse_when_1_left",
            "group:bank_speaker": "steady_purple_for_each_hit_dj_speaker_pulse_during_hype_duel",
            "group:stage_lights": "when_pyro_up_shows_3_armed_canisters_gold_when_pyro_down_shows_roll_stage_progress_blue",
            "group:lower_lanes": "steady_0.60_during_play_flash_1.0_for_0.35s_when_crossed",
            "group:kickback": "steady_yellow_when_kickback_amp_left_armed_else_off",
            "group:ball_save": "pulse_2.0Hz_red_during_ball_save_slow_fade_last_3s_else_off",
            "group:extra_ball": "pulse_2.0Hz_gold_when_extra_ball_or_backstage_rider_lit_at_soundboard_else_off",
            "group:jackpots": "pulse_2.0Hz_gold_when_band_jam_super_or_standing_ovation_lit_else_off",
            "group:vinyl": "steady_purple_at_50pct_hype_pulse_2.0Hz_during_crowd_hype_duel_else_off",
            "group:captive": "steady_blue_when_hype_boost_or_spotlight_ready_else_off",
            "group:kaiju": "pulse_2.0Hz_red_whenever_vocal_recruit_vocal_solo_or_encore_spotlight_lit_else_off",
        },
    }


def build_moment_values() -> dict:
    return {
        "band": "number of active Monster Bandmates playing (1 to 4)",
        "hype": "live Crowd Hype Meter percentage (0 to 100)",
        "perk": "name of the shuffled Backstage Rider perk awarded",
        "station": "lit Spotlight or Bandmate Solo station name",
        "canisters": "Pyro Canisters armed on the Rising Pyro Stage Rig (0 to 3)",
    }


def build_moments() -> list[dict]:
    """Every unique moment on Voltage Fang Festival (the 17 shared moments live in moments.json)."""
    return [
        {"event": "skill_shot:soundcheck",       "when": "plunge hits 4 to 9 turns on vinyl spinner within 6 s",                         "values": ["points", "band"]},
        {"event": "skill_shot:super",            "when": "plunge rips 10+ turns on vinyl spinner within 6 s (Overdrive Blowout)",        "values": ["points", "seconds"]},
        {"event": "skill_shot:arch_chord",       "when": "plunge rolls through the lit upper roof arch rollover",                        "values": ["points", "hype"]},
        {"event": "mode:band_progress",          "when": "shot advances Bass, Guitar, or Vocals recruit toward joining the band",        "values": ["station", "left"]},
        {"event": "mode_start:band_bass",        "when": "Fuzz the Bassist recruited — stem_bass unmutes on the beat",                   "values": ["points", "band"]},
        {"event": "mode_start:band_guitar",      "when": "Riff the Guitarist recruited — stem_guitar unmutes on the beat",               "values": ["points", "band"]},
        {"event": "mode_start:band_vocals",      "when": "Rex Decibel recruited at Kaiju Mouth — stem_lead (Kaiju vocal roars + lead guitar) unmutes on the beat", "values": ["points", "band"]},
        {"event": "multiball_start:full_band",   "when": "all 4 synced stems live on music_main (148 BPM) — 3-ball Full Band Multiball erupts", "values": ["balls", "band"]},
        {"event": "jackpot:solo_drums",          "when": "Step 1 Drum Solo cleared during Full Band Multiball",                          "values": ["points"]},
        {"event": "jackpot:solo_bass",           "when": "Step 2 Bass Solo cleared on Crowd Ramp during Full Band Multiball",            "values": ["points"]},
        {"event": "jackpot:solo_guitar",         "when": "Step 3 Guitar Solo cleared on Fretboard Ramp during Full Band Multiball",      "values": ["points"]},
        {"event": "jackpot:solo_vocals",         "when": "Step 4 Vocal Solo cleared at Kaiju Mouth during Full Band Multiball",          "values": ["points"]},
        {"event": "jackpot:band_super",          "when": "Band Jam Super collected after completing all 4 solos",                        "values": ["points"]},
        {"event": "mode_complete:full_band",     "when": "Full Band Multiball finishes down to 1 ball",                                  "values": ["total"]},
        {"event": "mode:groove_up",              "when": "Groove Multiplier advances (2X, 4X, 6X, or 8X)",                               "values": ["mult"]},
        {"event": "mode:hype_up",                "when": "Crowd Hype crosses 50% or 75% toward Crowd Hype Duel",                         "values": ["hype"]},
        {"event": "mode:spotlight_shift",        "when": "Vinyl Turntable rotates the 3X Live Instrument Spotlight",                     "values": ["station"]},
        {"event": "multiball_start:hype_duel",   "when": "100% Crowd Hype launches 2-ball 24 s Tug-of-War Crowd Hype Duel",              "values": ["balls", "seconds"]},
        {"event": "mode_complete:hype_duel",     "when": "player wins Crowd Hype Duel for Sold-Out Stadium Bonus",                       "values": ["points"]},
        {"event": "mode:hype_duel_fade",         "when": "Crowd Hype Duel ends early at 0% Hype or 1 ball",                              "values": ["total"]},
        {"event": "tower_rise",                  "when": "Rising Pyro Stage Rig erupts for strict 18 s (3-hit chain)",                   "values": ["left", "seconds"]},
        {"event": "tower_ending",                "when": "Rising Pyro Stage Rig enters its final 5 seconds",                             "values": ["seconds"]},
        {"event": "bonus:tower_super",           "when": "3rd hit triggers Pyro Curtain Blast + target sweep + +1X Groove",              "values": ["points", "mult"]},
        {"event": "combo:step",                  "when": "2-Way or 3-Way Riff Chain scored within 3.6 s",                                "values": ["count", "points"]},
        {"event": "combo:grand",                 "when": "4-Way Voltage Shred cap scored within 3.6 s",                                  "values": ["count", "points"]},
        {"event": "bank:rok",                    "when": "R-O-K drop bank cleared (advances Bonus X, lights Backstage Rider)",           "values": ["points", "bonus_x"]},
        {"event": "bank:amp",                    "when": "A-M-P standup bank cleared (recruits Bass or awards bonus)",                   "values": ["points"]},
        {"event": "bank:solo",                   "when": "3-Stage Solo Bank cleared (arms Kickback + lights Backstage Rider)",           "values": ["points"]},
        {"event": "bank:speakers",               "when": "both DJ Speakers hit (rotates 3X Spotlight + boosts Crowd Hype)",              "values": ["points", "hype"]},
        {"event": "bank:stage_lights",           "when": "all 3 stage rollovers lit while Pyro Rig is down (advances Bonus X)",          "values": ["points", "bonus_x"]},
        {"event": "mode:backstage_lit",          "when": "Shuffled Backstage Rider perk is lit at hole_soundboard_scoop",                "values": []},
        {"event": "mode_start:backstage_rider",  "when": "shuffled Backstage Rider perk collected at hole_soundboard_scoop",             "values": ["perk", "points"]},
        {"event": "mode:amp_strobe",             "when": "2X Amp Strobe scoring timer activates",                                        "values": ["seconds"]},
        {"event": "mode:kickback_lit",           "when": "left outlane Amp Feedback Bounce kickback is armed",                           "values": []},
        {"event": "mode:post_up",                "when": "center Encore Save Post rises",                                                "values": ["seconds"]},
        {"event": "mode:post_down",              "when": "center Encore Save Post retracts",                                             "values": []},
        {"event": "mode:diverter_open",          "when": "upper-right truss diverter opens toward Vinyl Turntable",                      "values": []},
        {"event": "bonus:encore_reserve",        "when": "Extra Ball milestone reached after 1/1 cap (awards 2,500,000 reserve)",        "values": ["points"]},
        {"event": "mode_complete:finale_lit",    "when": "all 3 Concert Milestones cleared — Headliner Encore Finale lit",               "values": []},
        {"event": "mode_start:encore_finale",    "when": "4-ball strict 45 s Jumping-Spotlight Headliner Encore Finale begins",          "values": ["balls", "seconds"]},
        {"event": "jackpot:encore_spotlight",    "when": "Jumping 8 s Spotlight Call-and-Response hit during Headliner Encore Finale",   "values": ["points", "station"]},
        {"event": "jackpot:super",               "when": "Max-Tier 7.5M Spotlight Jackpot smashed in Headliner Encore Finale",           "values": ["points"]},
        {"event": "mode_complete:encore_finale", "when": "Headliner Encore Finale ends at 45 s or 1 ball",                               "values": ["total"]},
        {"event": "multiball_start:encore_chant","when": "non-tilted final-ball drain triggers once-per-game Crowd Encore Chant",        "values": ["band", "seconds"]},
        {"event": "mode_start:encore_ball",      "when": "1-ball 15 s 2X Last-Chance Encore launches onto rooftop",                      "values": ["seconds"]},
        {"event": "bonus:standing_ovation",      "when": "lit bandmate shot smashed during Last-Chance Encore",                          "values": ["points", "station"]},
        {"event": "mode:encore_expired",         "when": "15 s Encore multiplier expires (ball stays live at 1X until drain)",           "values": []},
    ]


def build_how_to_play() -> list[dict]:
    """5 crisp ALL-CAPS pages matching actual hardware & Build The Monster Band rules."""
    pages = [
        {
            "title": "1/5  BUILD THE MONSTER BAND",
            "text": "EVERY GAME STARTS WITH DRUMS ALONE. RECRUIT BASS (2 CROWD RAMPS OR A-M-P), GUITAR (2 FRETBOARD RAMPS OR 3 R-O-K DROPS), AND KAIJU VOCALS (OPEN MOUTH). EACH RECRUIT DROPS THEIR LIVE INSTRUMENT INTO THE SONG ON THE BEAT. ASSEMBLE ALL 4 TO IGNITE 3-BALL FULL BAND MULTIBALL!",
        },
        {
            "title": "2/5  SOLO RELAY & GROOVE X",
            "text": "IN FULL BAND MULTIBALL, FOLLOW THE BAND SOLO RELAY: DRUMS, BASS RAMP, GUITAR RAMP, THEN KAIJU MOUTH TO LIGHT BAND JAM SUPER! EVERY 10 HITS IN THE 3-DRUM CRESCENT BOOSTS YOUR GROOVE MULTIPLIER (2X, 4X, 6X, 8X) ON ALL BASE SHOTS, RAMPS, BANKS, AND RIFF COMBOS.",
        },
        {
            "title": "3/5  HYPE DUEL & SOUNDCHECK",
            "text": "PLUNGE FOR THE VOLUME KNOB SOUNDCHECK: RIP 4+ SPINS ON THE VINYL SPINNER WITHIN 6 SECONDS FOR AN INSTANT FREE BASSIST! SPINNERS, SPEAKERS, AND CAPTIVE PICK PUMP CROWD HYPE TO 100% FOR 2-BALL 24-SECOND CROWD HYPE DUEL: OUTRUN THE DRAINING METER FOR SOLD-OUT STADIUM BONUS!",
        },
        {
            "title": "4/5  PYRO RIG & BACKSTAGE",
            "text": "RECRUITING YOUR 2ND BANDMATE OR STARTING FULL BAND MULTIBALL RAISES THE HEX PYRO STAGE RIG FOR 18 SECONDS. SLAM IT 3 TIMES FOR PYRO CURTAIN BLAST, AN INSTANT TARGET SWEEP, AND +1X GROOVE! CLEAR SOLO OR R-O-K BANKS FOR A RANDOM 5-PERK BACKSTAGE RIDER AT THE SOUNDBOARD SCOOP.",
        },
        {
            "title": "5/5  FINALE & ENCORE CHANT",
            "text": "WIN FULL BAND MULTIBALL, SOLD-OUT STADIUM, AND PYRO CURTAIN BLAST TO LIGHT 4-BALL 45-SECOND HEADLINER ENCORE FINALE: CHASE THE JUMPING 8-SECOND SPOTLIGHT FOR HUGE CALL-AND-RESPONSE JACKPOTS! ON YOUR FINAL BALL WITH 2+ BANDMATES, THE CROWD CHANTS FOR A 15-SECOND 2X ENCORE!",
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


def _vis_len(s: str) -> int:
    out = s
    for k, v in (
        ("{points}", "6,000,000"), ("{total}", "38,400,000"), ("{best}", "64,280,500"),
        ("{base}", "480,000"), ("{perk}", "AMP STROBE 2X"), ("{seconds}", "45"),
        ("{bonus_x}", "8"), ("{mult}", "8"), ("{ball}", "3"), ("{balls}", "4"),
        ("{count}", "4"), ("{left}", "3"), ("{band}", "4"), ("{hype}", "100"),
        ("{station}", "GUITAR RAMP"), ("{canisters}", "3"), ("{extra_balls}", "1"),
    ):
        out = out.replace(k, v)
    return len(out)


def _hud(
    seconds: float,
    title: str,
    subtitle: str,
    ball_text: str,
    strip_badge: str,
    color: str = "blue",
    hz: float = 1.8,
    jewels: str = "chase",
    marquee: float = 1.8,
    board_mode: str = "message_bay",
    transition: str = "wipe_left",
    strip_title: str | None = None,
    strip_subtitle: str | None = None,
    replaces_score: bool = False,
    replaces_score_sec: float | None = None,
    board_fx: str | None = None,
    board_anim: str | None = None,
) -> dict:
    """
    120 Hz LED Status Board track (policy v2.4):
      - ZERO blind `[:9]` slicing! Every show provides an explicit crisp <= 9 char `strip_badge`.
      - EVERY wide-panel line strictly <= 20 visible chars (ZERO overflow!).
      - EVERY phone strip line strictly <= 16 (title), <= 18 (subtitle), <= 9 (badge), zero broken braces!
    """
    st = strip_title if strip_title is not None else title
    ss = strip_subtitle if strip_subtitle is not None else subtitle
    sb = strip_badge

    assert "{" not in sb or sb.count("{") == sb.count("}"), f"Broken brace in stripBadge: {sb!r}"
    assert "{" not in st or st.count("{") == st.count("}"), f"Broken brace in stripTitle: {st!r}"
    assert "{" not in ss or ss.count("{") == ss.count("}"), f"Broken brace in stripSubtitle: {ss!r}"
    assert _vis_len(title) <= 20, f"title > 20 visible chars: {title!r} ({_vis_len(title)})"
    assert _vis_len(subtitle) <= 20, f"subtitle > 20 visible chars: {subtitle!r} ({_vis_len(subtitle)})"
    assert _vis_len(st) <= 16, f"stripTitle > 16 visible chars: {st!r} ({_vis_len(st)})"
    assert _vis_len(ss) <= 18, f"stripSubtitle > 18 visible chars: {ss!r} ({_vis_len(ss)})"
    assert _vis_len(sb) <= 9,  f"stripBadge > 9 visible chars: {sb!r} ({_vis_len(sb)})"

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
        if board_mode == "full_board_takeover":
            hold = round(min(2.40, seconds), 2)
            h["replacesScoreSec"] = hold
            h["stripPhaseMode"] = "even_50_50_two_phase_split"
            h["stripHoldSec"] = round(min(1.80, seconds), 2)
        else:
            hold = replaces_score_sec if replaces_score_sec is not None else round(min(1.40, max(0.75, seconds)), 2)
            hold = min(hold, seconds)
            h["replacesScoreSec"] = round(hold, 2)
            h["stripPhaseMode"] = "single_phase_only"
            h["stripHoldSec"] = round(min(1.40, hold), 2)
    if board_fx:
        h["boardFx"] = board_fx
    if board_anim:
        h["boardAnim"] = board_anim
    return {"hud": h}


def build_shows_and_messages() -> tuple[list[dict], dict]:
    """Build ALL Voltage Fang Festival 120 Hz shows (blazing stadium lighting, ZERO popups) + unified messages."""
    shows = []
    messages = {}

    def reg_msg(event: str, line1: str, line2: str, seconds: float, priority: int, color: str):
        assert _vis_len(line1) <= 20, f"msg line1 > 20: {event} -> {line1!r}"
        assert _vis_len(line2) <= 20, f"msg line2 > 20: {event} -> {line2!r}"
        messages[event] = {
            "trigger": event,
            "line1": line1,
            "line2": line2,
            "seconds": seconds,
            "priority": priority,
            "color": color,
        }

    # =========================================================================
    # A. 17 SHARED LIFECYCLE MOMENTS (148 BPM stadium concert light choreography!)
    # =========================================================================
    # 1. Attract (7.5 s exact loop, 24 RPM -> 3.000 vinyl revolutions)
    shows.append(_show(
        "attract", "attract", 7.5, 1, loop=True, cancel_on=["start"], demo_rising="down",
        demo_score=(64280500, 64280500), demo_values={"best": "64,280,500"},
        tracks=[
            {"gi": [[0.0, 0.28, "purple"], [1.875, 0.88, "cyan"], [3.75, 0.32, "purple"], [5.625, 0.92, "magenta"], [7.5, 0.28, "purple"]], "easing": "easeInOutSine"},
            {"lamps": "group:eq_left", "order": "bottom_up", "t": 0.0, "step": 0.14, "hold": 0.36, "fadeOut": 0.24, "repeats": 3, "repeatInterval": 2.2, "palette": ["purple", "blue", "red", "yellow", "blue"]},
            {"lamps": "group:eq_right", "order": "bottom_up", "t": 0.25, "step": 0.14, "hold": 0.36, "fadeOut": 0.24, "repeats": 3, "repeatInterval": 2.2, "palette": ["blue", "blue", "yellow", "yellow", "red"]},
            {"lamps": "group:shot_arrows", "order": "clockwise", "origin": [260, 480], "t": 0.3, "step": 0.22, "hold": 0.44, "fadeOut": 0.28, "repeats": 3, "repeatInterval": 2.3},
            {"lamps": "group:plunger_chase", "order": "bottom_up", "t": 0.0, "step": 0.16, "hold": 0.24, "fadeOut": 0.20, "repeats": 4, "repeatInterval": 1.8, "color": "yellow"},
            {"flashers": ALL_FLASHERS, "order": "clockwise", "origin": [288, 440], "t": 0.2, "step": 0.36, "hold": 0.16, "fadeOut": 0.22, "repeats": 2, "repeatInterval": 3.6, "intensity": 0.92, "bloomRadius": 124.0},
            {"toy": "toy_vinyl_turntable", "rpm": [[0.0, 24.0], [7.5, 24.0]], "easing": "linear"},
            {"sprite": "char_blue_guitarist", "frame": "encore_cheer", "t": 1.5, "seconds": 1.7},
            {"sprite": "char_yellow_drummer", "frame": "encore_cheer", "t": 4.5, "seconds": 1.7},
            _hud(
                7.5, "VOLTAGE FANG", "FESTIVAL - ROCK ON", "BEST {best}", "ROCK ON!",
                "purple", 1.2, "chase", 1.5,
                board_mode="message_bay", transition="fade",
                strip_title="VOLTAGE FANG", strip_subtitle="FESTIVAL",
                replaces_score=False, board_anim="eq_spectrum_wave",
            ),
        ],
    ))
    reg_msg("attract", "VOLTAGE FANG", "FESTIVAL - ROCK ON", 3.0, 1, "purple")

    # 2. New Game Start (2.03 s = 5 beats at 148 BPM, starts synced Drums stem!)
    shows.append(_show(
        "table_start", "start", 2.03, 1, music="music_main", demo_score=(0, 0), demo_values={"ball": "1"},
        tracks=[
            {"gi": [[0.0, 0.22, "purple"], [0.40, 0.98, "cyan"], [1.35, 0.62], [2.03, 0.48]], "easing": "easeOutCubic"},
            {"lamps": "all", "order": "bottom_up", "t": 0.04, "step": 0.015, "hold": 0.34, "fadeOut": 0.28, "palette": ["blue", "yellow", "red", "purple"]},
            {"flashers": ["flasher_roof_left", "flasher_kaiju_top", "flasher_vinyl_top", "flasher_eq_crown"], "order": "simultaneous", "t": 0.36, "hold": 0.22, "fadeOut": 0.30, "color": "cyan", "intensity": 1.0, "bloomRadius": 138.0},
            {"music": "music_main", "t": 0.0},
            {"sound": "sfx_soundboard_scoop", "t": 0.04},
            _hud(
                2.03, "VOLTAGE FANG", "FESTIVAL  BALL {ball}", "BALL {ball}", "BALL {ball}",
                "blue", 1.8, "chase", 2.0,
                board_mode="message_bay", transition="wipe_left",
                strip_title="VOLTAGE FANG", strip_subtitle="FESTIVAL BALL {ball}",
                replaces_score=False, board_fx="fx_ripple", board_anim="eq_spectrum_wave",
            ),
        ],
    ))
    reg_msg("start", "VOLTAGE FANG", "FESTIVAL  BALL {ball}", 2.03, 1, "blue")

    # 3. Ball Waiting at Plunger (2.84 s = 7 beats @ 148 BPM, distinct from Abyss 1.6 s & Molten 1.95 s; restarts music_main cleanly after tilt!)
    shows.append(_show(
        "ball_serve", "ball", 2.84, 1, loop=True, music="music_main", cancel_on=["launch", "tilt", "game_over"],
        demo_values={"ball": "2"},
        tracks=[
            {"gi": [[0.0, 0.36], [1.42, 0.50, "cyan"], [2.84, 0.36]], "easing": "easeInOutSine"},
            {"lamps": "group:plunger_chase", "order": "bottom_up", "t": 0.0, "step": 0.14, "hold": 0.24, "fadeOut": 0.18, "repeats": 3, "repeatInterval": 0.94, "color": "yellow"},
            {"lamps": "group:amp_skill", "order": "left_to_right", "t": 0.0, "step": 0.24, "hold": 0.26, "fadeOut": 0.18, "repeats": 3, "repeatInterval": 0.94, "color": "yellow"},
            {"music": "music_main", "t": 0.0},
            {"sound": "sfx_ball_serve", "t": 0.0},
            _hud(
                2.84, "BALL {ball} READY", "RIP VINYL SPINNER", "BALL {ball}", "BALL {ball}",
                "yellow", 1.4, "chase", 1.6,
                board_mode="message_bay", transition="fade",
                strip_title="BALL {ball} READY", strip_subtitle="RIP SPINNER",
                replaces_score=False, board_anim="band_bass_groove",
            ),
        ],
    ))
    reg_msg("ball", "BALL {ball} READY", "RIP VINYL SPINNER", 2.84, 1, "yellow")

    # 4. Launch (Amp-Cannon plunge)
    shows.append(_show(
        "launch", "launch", 0.72, 3,
        tracks=[
            {"gi": [[0.0, 0.40], [0.16, 0.68, "yellow"], [0.72, 0.40]], "easing": "easeOutCubic"},
            {"lamps": "group:plunger_chase", "order": "bottom_up", "t": 0.0, "step": 0.05, "hold": 0.14, "fadeOut": 0.14, "color": "yellow"},
            {"flashers": ["flasher_vinyl_top"], "order": "simultaneous", "t": 0.08, "hold": 0.12, "fadeOut": 0.18, "color": "yellow", "intensity": 0.90, "bloomRadius": 94.0},
            {"fx": "fx_spark_2", "at": [473, 608], "t": 0.02, "seconds": 0.26, "color": "yellow", "scale": [0.7, 1.3]},
            {"sound": "sfx_launch", "t": 0.0},
        ],
    ))

    # 5. Nudge
    shows.append(_show(
        "nudge", "nudge", 0.34, 3,
        tracks=[
            {"gi": [[0.0, 0.48], [0.06, 0.22], [0.34, 0.48]], "easing": "easeOutQuad"},
            {"shake": {"t": 0.0, "seconds": 0.20, "amp": 3.4, "freq": 28.0}},
            {"sound": "sfx_nudge", "t": 0.0},
        ],
    ))

    # 6. Tilt Warning 1
    shows.append(_show(
        "tilt_warn_1", "tilt:warn_1", 1.22, 6,
        tracks=[
            {"gi": [[0.0, 0.20, "amber"], [0.22, 0.92, "amber"], [0.65, 0.28], [1.22, 0.48]], "easing": "easeOutCubic"},
            {"flashers": ["flasher_amp_left", "flasher_scoop_r", "flasher_eq_crown"], "order": "simultaneous", "t": 0.0, "hold": 0.20, "fadeOut": 0.24, "color": "amber", "intensity": 1.0, "bloomRadius": 130.0},
            {"shake": {"t": 0.0, "seconds": 0.26, "amp": 5.0, "freq": 24.0}},
            {"sound": "sfx_nudge", "t": 0.0},
            _hud(
                1.22, "AMP OVERLOAD!", "CAREFUL - WARN", "WARNING", "WARN 1",
                "amber", 2.0, "strobe", 2.0,
                board_mode="strip_banner", transition="vertical_flip",
                strip_title="AMP OVERLOAD!", strip_subtitle="EASY ON CABINET",
                replaces_score=True, replaces_score_sec=1.22, board_anim="amp_short_static",
            ),
        ],
    ))
    reg_msg("tilt:warn_1", "AMP OVERLOAD!", "CAREFUL - WARN", 1.22, 6, "amber")

    # 7. Tilt Warning 2
    shows.append(_show(
        "tilt_warn_2", "tilt:warn_2", 1.35, 6,
        tracks=[
            {"gi": [[0.0, 0.14, "red"], [0.24, 0.96, "red"], [0.75, 0.20, "red"], [1.35, 0.48]], "easing": "easeOutCubic"},
            {"flashers": ["flasher_amp_left", "flasher_scoop_r", "flasher_eq_crown", "flasher_sling_r"], "order": "simultaneous", "t": 0.0, "hold": 0.24, "fadeOut": 0.28, "color": "red", "intensity": 1.0, "bloomRadius": 138.0},
            {"shake": {"t": 0.0, "seconds": 0.32, "amp": 6.6, "freq": 26.0}},
            {"sound": "sfx_nudge", "t": 0.0},
            _hud(
                1.35, "FINAL WARNING!", "ONE MORE TILTS", "DANGER!", "DANGER!",
                "red", 2.0, "strobe", 2.2,
                board_mode="strip_banner", transition="zoom_slam",
                strip_title="FINAL WARNING!", strip_subtitle="ONE MORE TILTS",
                replaces_score=True, replaces_score_sec=1.35, board_anim="amp_short_static",
            ),
        ],
    ))
    reg_msg("tilt:warn_2", "FINAL WARNING!", "ONE MORE TILTS", 1.35, 6, "red")

    # 8. Tilt Lockout (Policy v2.4 canonical copy 2.2 s, stops music until next ball!)
    shows.append(_show(
        "tilt_short_circuit", "tilt", 2.2, 10,
        tracks=[
            {"gi": [[0.0, 0.85, "red"], [0.16, 0.04], [2.2, 0.08]], "easing": "easeOutQuad"},
            {"lamps": "all", "order": "simultaneous", "t": 0.0, "hold": 0.12, "fadeOut": 0.20, "color": "red"},
            {"flashers": ["flasher_eq_crown", "flasher_kaiju_top"], "order": "simultaneous", "t": 0.0, "hold": 0.14, "fadeOut": 0.18, "color": "red", "intensity": 0.95, "bloomRadius": 124.0},
            {"shake": {"t": 0.0, "seconds": 0.40, "amp": 7.4, "freq": 22.0}},
            {"music": "stop", "t": 0.0},
            {"sound": "sfx_tilt", "t": 0.0},
            _hud(
                2.2, "TILT!", "BONUS LOST", "TILT!", "TILT!",
                "red", 1.6, "strobe", 1.8,
                board_mode="full_board_takeover", transition="zoom_slam",
                strip_title="TILT!", strip_subtitle="BONUS LOST",
                replaces_score=True, board_anim="amp_short_static",
            ),
        ],
    ))
    reg_msg("tilt", "TILT!", "BONUS LOST", 2.2, 10, "red")

    # 9. Ball Save Ending
    shows.append(_show(
        "ball_save_ending", "ball_save:ending", 1.15, 5,
        tracks=[
            {"gi": [[0.0, 0.40], [0.25, 0.74, "amber"], [1.15, 0.40]], "easing": "easeOutCubic"},
            {"lamps": ["lamp_shoot_again"], "order": "simultaneous", "t": 0.0, "hold": 0.22, "fadeOut": 0.18, "repeats": 2, "repeatInterval": 0.46, "color": "red"},
            {"flashers": ["flasher_eq_crown", "flasher_sling_r"], "order": "simultaneous", "t": 0.08, "hold": 0.16, "fadeOut": 0.24, "color": "amber", "intensity": 0.90, "bloomRadius": 118.0},
            {"sound": "sfx_ball_save_ending", "t": 0.0},
            _hud(
                1.15, "SHIELD FADING", "KEEP BALL ALIVE", "SAVE LOW", "SAVE LOW",
                "amber", 2.0, "chase", 2.0,
                board_mode="strip_banner", transition="fade",
                strip_title="SHIELD FADING", strip_subtitle="SAVE ENDING",
                replaces_score=True, replaces_score_sec=1.15,
            ),
        ],
    ))
    reg_msg("ball_save:ending", "SHIELD FADING", "KEEP BALL ALIVE", 1.15, 5, "amber")

    # 10. Ball Save (Policy v2.4 canonical copy 1.8 s)
    shows.append(_show(
        "ball_save_rescue", "ball_save", 1.8, 6,
        tracks=[
            {"gi": [[0.0, 0.28, "red"], [0.24, 1.0, "red"], [1.10, 0.68, "cyan"], [1.8, 0.48]], "easing": "easeOutCubic"},
            {"lamps": ["lamp_shoot_again", "group:eq_left", "group:eq_right"], "order": "bottom_up", "t": 0.0, "step": 0.04, "hold": 0.40, "fadeOut": 0.28, "color": "red"},
            {"flashers": ["flasher_eq_crown", "flasher_sling_r", "flasher_amp_left", "flasher_scoop_r"], "order": "simultaneous", "t": 0.08, "hold": 0.26, "fadeOut": 0.34, "color": "red", "intensity": 1.0, "bloomRadius": 138.0},
            {"fx": "fx_jackpot_ring", "at": [250, 846], "t": 0.04, "seconds": 0.56, "color": "red", "scale": [0.5, 2.2]},
            {"sound": "sfx_ball_saved", "t": 0.0},
            _hud(
                1.8, "BALL SAVED!", "SHOOT AGAIN", "BALL SAVED", "SAVED!",
                "red", 2.0, "burst", 2.2,
                board_mode="strip_banner", transition="zoom_slam",
                strip_title="BALL SAVED!", strip_subtitle="SHOOT AGAIN",
                replaces_score=True, replaces_score_sec=1.4, board_fx="fx_ripple",
            ),
        ],
    ))
    reg_msg("ball_save", "BALL SAVED!", "SHOOT AGAIN", 1.8, 6, "red")

    # 11. Shoot Again Serve
    shows.append(_show(
        "shoot_again_encore", "shoot_again", 1.62, 7, demo_values={"ball": "2"},
        tracks=[
            {"gi": [[0.0, 0.36, "yellow"], [0.32, 1.0, "yellow"], [1.10, 0.68], [1.62, 0.40]], "easing": "easeOutCubic"},
            {"lamps": ["lamp_shoot_again", "lamp_extra_ball", "group:plunger_chase", "group:shot_arrows"], "order": "bottom_up", "t": 0.0, "step": 0.04, "hold": 0.38, "fadeOut": 0.26, "color": "yellow"},
            {"flashers": ["flasher_eq_crown", "flasher_kaiju_top", "flasher_roof_left", "flasher_vinyl_top"], "order": "simultaneous", "t": 0.10, "hold": 0.26, "fadeOut": 0.34, "color": "yellow", "intensity": 1.0, "bloomRadius": 140.0},
            {"sound": "sfx_extra_ball", "t": 0.0},
            _hud(
                1.62, "SHOOT AGAIN!", "BALL {ball} EXTRA", "BALL {ball}", "AGAIN!",
                "yellow", 2.0, "burst", 2.2,
                board_mode="full_board_takeover", transition="zoom_slam",
                strip_title="SHOOT AGAIN!", strip_subtitle="EXTRA BALL {ball}",
                replaces_score=True, board_fx="fx_jackpot_ring",
            ),
        ],
    ))
    reg_msg("shoot_again", "SHOOT AGAIN!", "BALL {ball} EXTRA", 1.62, 7, "yellow")

    # 12. Extra Ball Lit
    shows.append(_show(
        "extra_ball_lit", "extra_ball:lit", 1.35, 5,
        tracks=[
            {"gi": [[0.0, 0.48], [0.26, 0.96, "yellow"], [0.95, 0.62], [1.35, 0.48]], "easing": "easeOutCubic"},
            {"lamps": ["lamp_extra_ball", "group:shot_arrows"], "order": "simultaneous", "t": 0.0, "hold": 0.44, "fadeOut": 0.26, "color": "yellow"},
            {"flashers": ["flasher_scoop_r", "flasher_eq_crown", "flasher_kaiju_top"], "order": "simultaneous", "t": 0.06, "hold": 0.22, "fadeOut": 0.28, "color": "yellow", "intensity": 1.0, "bloomRadius": 134.0},
            {"sound": "sfx_soundboard_scoop", "t": 0.0},
            _hud(
                1.35, "EXTRA BALL LIT!", "SHOOT SOUNDBOARD", "SCOOP LIT", "EB LIT!",
                "yellow", 2.0, "chase", 2.0,
                board_mode="strip_banner", transition="wipe_left",
                strip_title="EXTRA BALL LIT!", strip_subtitle="SHOOT SOUNDBOARD",
                replaces_score=True, replaces_score_sec=1.35,
            ),
        ],
    ))
    reg_msg("extra_ball:lit", "EXTRA BALL LIT!", "SHOOT SOUNDBOARD", 1.35, 5, "yellow")

    # 13. Extra Ball Awarded (Max 1 per game!)
    shows.append(_show(
        "extra_ball_encore", "extra_ball", 2.43, 8, demo_values={"extra_balls": "1"},
        tracks=[
            {"gi": [[0.0, 0.22, "yellow"], [0.30, 1.0, "yellow"], [0.85, 0.96, "white"], [1.60, 0.88, "yellow"], [2.43, 0.48]], "easing": "easeOutCubic"},
            {"lamps": "all", "order": "radial", "origin": [374, 660], "t": 0.04, "step": 0.012, "hold": 0.56, "fadeOut": 0.36, "palette": ["yellow", "white", "cyan"]},
            {"flashers": ALL_FLASHERS, "order": "simultaneous", "t": 0.24, "hold": 0.34, "fadeOut": 0.40, "repeats": 2, "repeatInterval": 0.81, "color": "yellow", "intensity": 1.0, "bloomRadius": 152.0},
            {"fx": "fx_jackpot_ring", "at": [424, 628], "t": 0.10, "seconds": 0.72, "color": "yellow", "scale": [0.4, 2.6]},
            {"sprite": "char_blue_guitarist", "frame": "encore_cheer", "t": 0.0, "seconds": 1.8},
            {"sprite": "char_yellow_drummer", "frame": "encore_cheer", "t": 0.0, "seconds": 1.8},
            {"sound": "sfx_extra_ball", "t": 0.0},
            _hud(
                2.43, "EXTRA BALL!", "TOTAL EXTRA {extra_balls}", "EXTRA BALL", "EXTRA!",
                "yellow", 2.0, "burst", 2.2,
                board_mode="full_board_takeover", transition="iris_burst",
                strip_title="EXTRA BALL!", strip_subtitle="TOTAL {extra_balls}",
                replaces_score=True, board_fx="fx_jackpot_ring", board_anim="band_guitar_shred",
            ),
        ],
    ))
    reg_msg("extra_ball", "EXTRA BALL!", "TOTAL EXTRA {extra_balls}", 2.43, 8, "yellow")

    # 14. Multiball End
    shows.append(_show(
        "multiball_end", "multiballEnd", 1.48, 6, music="music_main",
        tracks=[
            {"gi": [[0.0, 0.72, "purple"], [0.40, 0.84, "cyan"], [1.48, 0.40]], "easing": "easeOutCubic"},
            {"lamps": "all", "order": "top_down", "t": 0.0, "step": 0.008, "hold": 0.22, "fadeOut": 0.22, "color": "purple"},
            {"flashers": ["flasher_kaiju_top", "flasher_eq_crown"], "order": "simultaneous", "t": 0.08, "hold": 0.22, "fadeOut": 0.28, "color": "purple", "intensity": 0.94, "bloomRadius": 124.0},
            {"music": "music_main", "t": 0.0},
            {"sound": "sfx_soundboard_scoop", "t": 0.04},
            _hud(
                1.48, "SET COMPLETE!", "BACK TO STAGE", "SET OVER", "SET DONE",
                "purple", 1.6, "chase", 1.8,
                board_mode="strip_banner", transition="wipe_left",
                strip_title="SET COMPLETE!", strip_subtitle="BACK TO STAGE",
                replaces_score=True, replaces_score_sec=1.4,
            ),
        ],
    ))
    reg_msg("multiballEnd", "SET COMPLETE!", "BACK TO STAGE", 1.48, 6, "purple")

    # 15. Drain (suppressed during multiball > 1 ball!)
    shows.append(_show(
        "drain", "drain", 1.22, 6,
        tracks=[
            {"gi": [[0.0, 0.48], [0.45, 0.14, "purple"], [1.22, 0.26]], "easing": "easeInOutSine"},
            {"lamps": ["group:eq_left", "group:eq_right", "lamp_shoot_again"], "order": "top_down", "t": 0.0, "step": 0.05, "hold": 0.14, "fadeOut": 0.18, "color": "purple"},
            {"sound": "sfx_drain", "t": 0.0},
            _hud(
                1.22, "BALL DRAINED", "TALLYING BONUS", "BALL END", "DRAINED",
                "purple", 1.0, "fade", 1.0,
                board_mode="strip_banner", transition="fade",
                strip_title="BALL DRAINED", strip_subtitle="TALLYING BONUS",
                replaces_score=True, replaces_score_sec=1.15,
            ),
        ],
    ))
    reg_msg("drain", "BALL DRAINED", "TALLYING BONUS", 1.22, 6, "purple")

    # 16. End-of-Ball Bonus Tally (Policy v2.4 canonical 2.2 s, skippable by flipper!)
    shows.append(_show(
        "bonus_tally", "bonus", 2.2, 7, demo_values={"base": "480,000", "bonus_x": "6", "total": "2,880,000"},
        tracks=[
            {"gi": [[0.0, 0.30, "blue"], [0.55, 0.92, "cyan"], [1.45, 1.0, "yellow"], [2.2, 0.48]], "easing": "easeOutCubic"},
            {"lamps": ["group:eq_left", "group:eq_right", "group:shot_arrows"], "order": "bottom_up", "t": 0.0, "step": 0.06, "hold": 0.36, "fadeOut": 0.28, "palette": ["blue", "yellow", "red"]},
            {"flashers": ["flasher_eq_crown", "flasher_kaiju_top", "flasher_roof_left", "flasher_vinyl_top"], "order": "simultaneous", "t": 1.20, "hold": 0.28, "fadeOut": 0.36, "color": "yellow", "intensity": 1.0, "bloomRadius": 144.0},
            {"sound": "sfx_soundboard_scoop", "t": 0.0},
            {"sound": "sfx_jackpot", "t": 1.20},
            _hud(
                2.2, "BONUS {bonus_x}X", "{base} = {total}", "{bonus_x}X BONUS", "{bonus_x}X BONUS",
                "yellow", 1.8, "chase", 2.0,
                board_mode="full_board_takeover", transition="wipe_left",
                strip_title="BONUS {bonus_x}X!", strip_subtitle="TOTAL {total}",
                replaces_score=True, board_anim="eq_spectrum_wave",
            ),
        ],
    ))
    reg_msg("bonus", "BONUS {bonus_x}X", "{base} = {total}", 2.2, 7, "yellow")

    # 17. Game Over Curtain (Priority 11 > Tilt 10! Displays BOTH {total} AND {best}!)
    shows.append(_show(
        "game_over_curtain", "game_over", 2.84, 11,
        demo_values={"total": "42,650,000", "best": "64,280,500"},
        tracks=[
            {"gi": [[0.0, 0.65, "purple"], [1.20, 0.20, "purple"], [2.84, 0.24]], "easing": "easeInOutSine"},
            {"lamps": "all", "order": "top_down", "t": 0.0, "step": 0.018, "hold": 0.30, "fadeOut": 0.42, "color": "purple"},
            {"flashers": ["flasher_kaiju_top", "flasher_eq_crown"], "order": "simultaneous", "t": 0.08, "hold": 0.24, "fadeOut": 0.40, "color": "purple", "intensity": 0.88, "bloomRadius": 130.0},
            {"music": "stop", "t": 0.0},
            {"sound": "sfx_game_over", "t": 0.0},
            _hud(
                2.84, "GAME OVER", "TOTAL {total}", "BEST {best}", "GAME OVER",
                "purple", 1.0, "fade", 1.2,
                board_mode="full_board_takeover", transition="fade",
                strip_title="GAME OVER", strip_subtitle="BEST {best}",
                replaces_score=True, board_anim="eq_spectrum_wave",
            ),
        ],
    ))
    reg_msg("game_over", "GAME OVER", "TOTAL {total}", 2.84, 11, "purple")

    # =========================================================================
    # B. VOLUME KNOB SOUNDCHECK SKILL SHOTS (6.0 s window, spinner-velocity!)
    # =========================================================================
    shows.append(_show(
        "skill_soundcheck", "skill_shot:soundcheck", 1.62, 6,
        demo_score=(0, 950000), demo_values={"points": "950,000", "band": "2"},
        demo_balls=[{"path": [[473, 760], [473, 180], [435, 92], [385, 220], [370, 326], [340, 480], [210, 840]], "t": 0.0, "seconds": 1.62, "trailColor": "yellow"}],
        tracks=[
            {"gi": [[0.0, 0.38, "yellow"], [0.22, 1.0, "yellow"], [1.05, 0.72, "cyan"], [1.62, 0.48]], "easing": "easeOutCubic"},
            {"lamps": ["lamp_vinyl_boost", "lamp_lock_1", "group:amp_skill", "group:shot_arrows"], "order": "radial", "origin": [370, 326], "t": 0.0, "step": 0.03, "hold": 0.44, "fadeOut": 0.28, "color": "yellow"},
            {"flashers": ["flasher_vinyl_top", "flasher_vuk_right", "flasher_kaiju_top", "flasher_eq_crown"], "order": "simultaneous", "t": 0.12, "hold": 0.26, "fadeOut": 0.36, "color": "yellow", "intensity": 1.0, "bloomRadius": 140.0},
            {"toy": "toy_vinyl_turntable", "rpm": [[0.0, 48.0], [1.62, 24.0]], "easing": "easeOutCubic"},
            {"fx": "fx_jackpot_ring", "at": [370, 326], "t": 0.08, "seconds": 0.62, "color": "yellow", "scale": [0.4, 2.2]},
            {"sound": "sfx_turntable_whirl", "t": 0.0},
            {"sound": "sfx_jackpot", "t": 0.18},
            _hud(
                1.62, "GOLD SOUNDCHECK!", "+{points} BASS IN", "BAND {band}/4", "BASS IN!",
                "yellow", 2.0, "burst", 2.2,
                board_mode="strip_banner", transition="zoom_slam",
                strip_title="GOLD SOUNDCHECK", strip_subtitle="+{points} BASS IN",
                replaces_score=True, replaces_score_sec=1.4, board_fx="fx_jackpot_ring", board_anim="band_bass_groove",
            ),
        ],
    ))
    reg_msg("skill_shot:soundcheck", "GOLD SOUNDCHECK!", "+{points} BASS IN", 1.62, 6, "yellow")

    shows.append(_show(
        "skill_overdrive_blowout", "skill_shot:super", 2.03, 7,
        demo_score=(0, 1750000), demo_values={"points": "1,750,000", "seconds": "15"},
        tracks=[
            {"gi": [[0.0, 0.24, "cyan"], [0.24, 1.0, "white"], [0.85, 0.96, "yellow"], [1.45, 0.72, "cyan"], [2.03, 0.40]], "easing": "easeOutCubic"},
            {"lamps": "all", "order": "radial", "origin": [370, 326], "t": 0.02, "step": 0.008, "hold": 0.50, "fadeOut": 0.32, "palette": ["yellow", "cyan", "magenta"]},
            {"flashers": ALL_FLASHERS, "order": "simultaneous", "t": 0.14, "hold": 0.30, "fadeOut": 0.38, "repeats": 2, "repeatInterval": 0.72, "color": "cyan", "intensity": 1.0, "bloomRadius": 150.0},
            {"toy": "toy_vinyl_turntable", "rpm": [[0.0, 78.0], [2.03, 28.0]], "easing": "easeOutCubic"},
            {"fx": "fx_jackpot_ring", "at": [370, 326], "t": 0.08, "seconds": 0.68, "color": "cyan", "scale": [0.4, 2.5]},
            {"shake": {"t": 0.10, "seconds": 0.38, "amp": 6.4, "freq": 28.0}},
            {"music": "music_layer_bass", "t": 0.0},
            {"sound": "sfx_jackpot", "t": 0.0},
            _hud(
                2.03, "OVERDRIVE SKILL!", "+{points} {seconds}S!", "DOUBLE!", "SUPER!",
                "cyan", 2.0, "burst", 2.2,
                board_mode="full_board_takeover", transition="iris_burst",
                strip_title="OVERDRIVE SKILL", strip_subtitle="+{points}!",
                replaces_score=True, board_fx="fx_jackpot_ring", board_anim="band_bass_groove",
            ),
        ],
    ))
    reg_msg("skill_shot:super", "OVERDRIVE SKILL!", "+{points} {seconds}S!", 2.03, 7, "cyan")

    shows.append(_show(
        "skill_arch_chord", "skill_shot:arch_chord", 1.35, 6,
        demo_values={"points": "550,000", "hype": "25"},
        tracks=[
            {"gi": [[0.0, 0.42, "yellow"], [0.22, 0.94, "yellow"], [1.35, 0.48]], "easing": "easeOutCubic"},
            {"lamps": ["group:amp_skill", "group:shot_arrows"], "order": "left_to_right", "t": 0.0, "step": 0.06, "hold": 0.38, "fadeOut": 0.24, "color": "yellow"},
            {"flashers": ["flasher_vinyl_top", "flasher_kaiju_top", "flasher_roof_left"], "order": "simultaneous", "t": 0.08, "hold": 0.24, "fadeOut": 0.30, "color": "yellow", "intensity": 1.0, "bloomRadius": 134.0},
            {"sound": "sfx_rollover_amp", "t": 0.0},
            _hud(
                1.35, "ROOFTOP CHORD!", "+{points} {hype}% HYPE", "HYPE {hype}%", "+{hype}%!",
                "yellow", 1.8, "chase", 2.0,
                board_mode="strip_banner", transition="wipe_left",
                strip_title="ROOFTOP CHORD!", strip_subtitle="+{points}",
                replaces_score=True, replaces_score_sec=1.35,
            ),
        ],
    ))
    reg_msg("skill_shot:arch_chord", "ROOFTOP CHORD!", "+{points} {hype}% HYPE", 1.35, 6, "yellow")

    # =========================================================================
    # C. SIGNATURE FEATURE: BUILD THE MONSTER BAND -> FULL BAND MULTIBALL!
    # =========================================================================
    shows.append(_show(
        "band_progress_step", "mode:band_progress", 1.22, 5,
        demo_values={"station": "GUITAR RAMP", "left": "1"},
        tracks=[
            {"gi": [[0.0, 0.48], [0.22, 0.88, "cyan"], [1.22, 0.48]], "easing": "easeOutCubic"},
            {"lamps": ["group:locks", "group:shot_arrows"], "order": "left_to_right", "t": 0.0, "step": 0.06, "hold": 0.32, "fadeOut": 0.24, "color": "cyan"},
            {"flashers": ["flasher_roof_left", "flasher_vinyl_top", "flasher_eq_crown"], "order": "simultaneous", "t": 0.08, "hold": 0.20, "fadeOut": 0.26, "color": "cyan", "intensity": 0.96, "bloomRadius": 128.0},
            {"sound": "sfx_amp_standup", "t": 0.0},
            _hud(
                1.22, "{station} LIT!", "{left} MORE TO JOIN", "{left} TO JOIN", "{left} LEFT",
                "cyan", 1.8, "chase", 2.0,
                board_mode="strip_banner", transition="wipe_left",
                strip_title="BAND RECRUIT!", strip_subtitle="{left} MORE SHOT",
                replaces_score=True, replaces_score_sec=1.22,
            ),
        ],
    ))
    reg_msg("mode:band_progress", "{station} LIT!", "{left} MORE TO JOIN", 1.22, 5, "cyan")

    # Recruit Bassist (`stem_bass` drops in ON THE BEAT!)
    shows.append(_show(
        "band_recruit_bass", "mode_start:band_bass", 1.89, 6,
        demo_score=(2100000, 2850000), demo_values={"points": "750,000", "band": "2"},
        tracks=[
            {"gi": [[0.0, 0.24, "red"], [0.28, 1.0, "magenta"], [1.10, 0.88, "red"], [1.89, 0.62]], "easing": "easeOutCubic"},
            {"lamps": "all", "order": "left_to_right", "t": 0.02, "step": 0.012, "hold": 0.44, "fadeOut": 0.28, "palette": ["red", "magenta", "purple"]},
            {"flashers": ["flasher_roof_left", "flasher_amp_left", "flasher_eq_crown", "flasher_vinyl_top", "flasher_vuk_right"], "order": "simultaneous", "t": 0.16, "hold": 0.30, "fadeOut": 0.38, "color": "magenta", "intensity": 1.0, "bloomRadius": 146.0},
            {"fx": "fx_jackpot_ring", "at": [184, 366], "t": 0.10, "seconds": 0.68, "color": "magenta", "scale": [0.4, 2.4]},
            {"toy": "toy_vinyl_turntable", "rpm": [[0.0, 48.0], [1.89, 24.0]], "easing": "easeOutCubic"},
            {"music": "music_layer_bass", "t": 0.0},
            {"sound": "sfx_ramp_crowd_surf", "t": 0.0},
            {"sound": "sfx_jackpot", "t": 0.18},
            _hud(
                1.89, "BASS JOINS BAND!", "+{points} BAND {band}/4", "BAND {band}/4", "BASS IN!",
                "magenta", 2.0, "burst", 2.2,
                board_mode="strip_banner", transition="zoom_slam",
                strip_title="BASS JOINS BAND", strip_subtitle="+{points} {band}/4",
                replaces_score=True, replaces_score_sec=1.4, board_fx="fx_jackpot_ring", board_anim="band_bass_groove",
            ),
        ],
    ))
    reg_msg("mode_start:band_bass", "BASS JOINS BAND!", "+{points} BAND {band}/4", 1.89, 6, "magenta")

    # Recruit Electric Guitarist (`stem_guitar` drops in ON THE BEAT!)
    shows.append(_show(
        "band_recruit_guitar", "mode_start:band_guitar", 1.89, 6,
        demo_score=(4400000, 5150000), demo_values={"points": "750,000", "band": "3"},
        demo_balls=[{"path": [[330, 316], [348, 232], [356, 160], [328, 125], [264, 126], [186, 102], [122, 102], [84, 140], [64, 208]], "t": 0.0, "seconds": 1.55, "elevated": True, "trailColor": "cyan"}],
        tracks=[
            {"gi": [[0.0, 0.22, "blue"], [0.28, 1.0, "cyan"], [1.15, 0.90, "blue"], [1.89, 0.62]], "easing": "easeOutCubic"},
            {"lamps": "all", "order": "right_left", "t": 0.02, "step": 0.012, "hold": 0.44, "fadeOut": 0.28, "palette": ["cyan", "blue", "yellow"]},
            {"flashers": ["flasher_vinyl_top", "flasher_kaiju_top", "flasher_roof_left", "flasher_solo_left", "flasher_eq_crown"], "order": "simultaneous", "t": 0.16, "hold": 0.30, "fadeOut": 0.38, "color": "cyan", "intensity": 1.0, "bloomRadius": 146.0},
            {"fx": "fx_jackpot_ring", "at": [322, 360], "t": 0.10, "seconds": 0.68, "color": "cyan", "scale": [0.4, 2.4]},
            {"sprite": "char_blue_guitarist", "frame": "encore_cheer", "t": 0.0, "seconds": 1.75},
            {"music": "music_layer_guitar", "t": 0.0},
            {"sound": "sfx_ramp_guitar", "t": 0.0},
            {"sound": "sfx_jackpot", "t": 0.18},
            _hud(
                1.89, "GUITAR JOINS!", "+{points} BAND {band}/4", "BAND {band}/4", "GUITAR!",
                "cyan", 2.0, "burst", 2.2,
                board_mode="strip_banner", transition="zoom_slam",
                strip_title="GUITAR JOINS!", strip_subtitle="+{points} {band}/4",
                replaces_score=True, replaces_score_sec=1.4, board_fx="fx_jackpot_ring", board_anim="band_guitar_shred",
            ),
        ],
    ))
    reg_msg("mode_start:band_guitar", "GUITAR JOINS!", "+{points} BAND {band}/4", 1.89, 6, "cyan")

    # Recruit Kaiju Vocalist (`stem_vocals` drops in ON THE BEAT!)
    shows.append(_show(
        "band_recruit_vocals", "mode_start:band_vocals", 1.89, 6,
        demo_score=(6800000, 7550000), demo_values={"points": "750,000", "band": "3"},
        tracks=[
            {"gi": [[0.0, 0.18, "red"], [0.28, 1.0, "yellow"], [1.15, 0.90, "red"], [1.89, 0.62]], "easing": "easeOutCubic"},
            {"lamps": "all", "order": "radial", "origin": [264, 224], "t": 0.02, "step": 0.012, "hold": 0.44, "fadeOut": 0.28, "palette": ["yellow", "red", "purple"]},
            {"flashers": ["flasher_kaiju_top", "flasher_roof_left", "flasher_vinyl_top", "flasher_eq_crown", "flasher_amp_left"], "order": "simultaneous", "t": 0.16, "hold": 0.30, "fadeOut": 0.38, "color": "yellow", "intensity": 1.0, "bloomRadius": 146.0},
            {"fx": "fx_jackpot_ring", "at": [264, 224], "t": 0.10, "seconds": 0.68, "color": "red", "scale": [0.4, 2.5]},
            {"shake": {"t": 0.14, "seconds": 0.36, "amp": 5.8, "freq": 24.0}},
            {"music": "music_layer_lead", "t": 0.0},
            {"sound": "sfx_kaiju_lock", "t": 0.0},
            {"sound": "sfx_kaiju_jaw", "t": 0.14},
            _hud(
                1.89, "VOCALS JOIN!", "+{points} BAND {band}/4", "BAND {band}/4", "VOCALS!",
                "red", 2.0, "burst", 2.2,
                board_mode="strip_banner", transition="zoom_slam",
                strip_title="VOCALS JOIN!", strip_subtitle="+{points} {band}/4",
                replaces_score=True, replaces_score_sec=1.4, board_fx="fx_jackpot_ring", board_anim="band_vocals_kaiju",
            ),
        ],
    ))
    reg_msg("mode_start:band_vocals", "VOCALS JOIN!", "+{points} BAND {band}/4", 1.89, 6, "red")

    # FULL BAND MULTIBALL (`multiball_start:full_band` — STAYS ON `music_main` WITH ALL 4 SYNCED STEMS ON FOR THE ENTIRE MULTIBALL!)
    shows.append(_show(
        "full_band_multiball", "multiball_start:full_band", 3.24, 8, music="music_main",
        demo_rising="pyro_up_idle", demo_score=(9500000, 11200000),
        demo_values={"balls": "3", "band": "4"},
        demo_balls=[
            {"path": [[264, 224], [380, 260], [422, 304], [260, 440], [180, 820]], "t": 0.0, "seconds": 2.4, "trailColor": "yellow"},
            {"path": [[473, 780], [473, 180], [420, 92], [310, 200], [340, 620], [350, 860]], "t": 0.45, "seconds": 2.5, "trailColor": "cyan"},
            {"path": [[330, 316], [356, 160], [264, 126], [122, 102], [64, 208]], "t": 0.90, "seconds": 2.1, "elevated": True, "trailColor": "magenta"},
        ],
        tracks=[
            # Dramatic stadium concert blackout -> FULL BLAZING FLOODLIGHT EXPLOSION
            {"gi": [[0.0, 0.14, "purple"], [0.55, 0.18, "red"], [0.85, 1.0, "white"], [1.45, 1.0, "yellow"], [2.25, 1.0, "cyan"], [2.95, 0.85, "magenta"], [3.24, 0.52]], "easing": "easeOutQuart"},
            {"lamps": "all", "order": "radial", "origin": [264, 260], "t": 0.65, "step": 0.005, "hold": 0.72, "fadeOut": 0.34, "repeats": 2, "repeatInterval": 1.15, "palette": ["yellow", "cyan", "magenta", "red"]},
            {"flashers": ALL_FLASHERS, "order": "simultaneous", "t": 0.82, "hold": 0.40, "fadeOut": 0.36, "repeats": 3, "repeatInterval": 0.78, "color": "yellow", "intensity": 1.0, "bloomRadius": 160.0},
            {"fx": "fx_jackpot_ring", "at": [264, 260], "t": 0.82, "seconds": 0.90, "color": "yellow", "scale": [0.3, 3.0]},
            {"fx": "fx_jackpot_ring", "at": [250, 620], "t": 1.45, "seconds": 0.85, "color": "cyan", "scale": [0.3, 2.8]},
            {"toy": "toy_vinyl_turntable", "rpm": [[0.0, 36.0], [0.82, 78.0], [3.24, 48.0]], "easing": "easeOutCubic"},
            {"sprite": "char_blue_guitarist", "frame": "encore_cheer", "t": 0.60, "seconds": 2.60},
            {"sprite": "char_yellow_drummer", "frame": "encore_cheer", "t": 0.60, "seconds": 2.60},
            {"shake": {"t": 0.82, "seconds": 0.56, "amp": 8.6, "freq": 28.0}},
            {"music": "music_main", "t": 0.0},
            {"music": "music_layer_bass", "t": 0.0},
            {"music": "music_layer_guitar", "t": 0.0},
            {"music": "music_layer_lead", "t": 0.0},
            {"sound": "sfx_kaiju_jaw", "t": 0.0},
            {"sound": "sfx_jackpot", "t": 0.82},
            _hud(
                3.24, "FULL BAND LIVE!", "{balls} BALLS SOLO RELAY", "BAND {band}/4!", "{balls} BALLS!",
                "yellow", 2.0, "burst", 2.2,
                board_mode="full_board_takeover", transition="iris_burst",
                strip_title="FULL BAND LIVE!", strip_subtitle="{balls} BALLS SOLOS!",
                replaces_score=True, board_fx="fx_jackpot_ring", board_anim="band_vocals_kaiju",
            ),
        ],
    ))
    reg_msg("multiball_start:full_band", "FULL BAND LIVE!", "{balls} BALLS SOLO RELAY", 3.24, 8, "yellow")

    # 4 Sequential Band Solo Relay Jackpots (Drums -> Bass -> Guitar -> Vocals)
    for sid, ev, title, sub, st_t, st_s, badge, col, fx_at, snd, banim in [
        ("jackpot_solo_drums",  "jackpot:solo_drums",  "DRUM SOLO!",   "+{points} GO BASS",   "DRUM SOLO!",   "+{points} BASS",   "SOLO 1/4", "yellow", [416, 450], "sfx_drum_cymbal",     "band_drums_thunder"),
        ("jackpot_solo_bass",   "jackpot:solo_bass",   "BASS SOLO!",   "+{points} GO GUITAR", "BASS SOLO!",   "+{points} GUITAR", "SOLO 2/4", "magenta",[184, 366], "sfx_ramp_crowd_surf", "band_bass_groove"),
        ("jackpot_solo_guitar", "jackpot:solo_guitar", "GUITAR SOLO!", "+{points} GO VOCAL",  "GUITAR SOLO!", "+{points} VOCAL",  "SOLO 3/4", "cyan",   [322, 360], "sfx_ramp_guitar",     "band_guitar_shred"),
        ("jackpot_solo_vocals", "jackpot:solo_vocals", "VOCAL SOLO!",  "+{points} SUPER ON",  "VOCAL SOLO!",  "+{points} SUPER!", "SOLO 4/4", "red",    [264, 224], "sfx_kaiju_lock",      "band_vocals_kaiju"),
    ]:
        shows.append(_show(
            sid, ev, 1.89, 7, demo_values={"points": "2,200,000"},
            tracks=[
                {"gi": [[0.0, 0.42, col], [0.18, 1.0, "white"], [0.75, 1.0, col], [1.45, 0.84, col], [1.89, 0.64]], "easing": "easeOutQuart"},
                {"lamps": "all", "order": "radial", "origin": fx_at, "t": 0.0, "step": 0.010, "hold": 0.65, "fadeOut": 0.32, "color": col},
                {"flashers": ALL_FLASHERS, "order": "simultaneous", "t": 0.08, "hold": 0.34, "fadeOut": 0.34, "repeats": 2, "repeatInterval": 0.78, "color": col, "intensity": 1.0, "bloomRadius": 152.0},
                {"fx": "fx_jackpot_ring", "at": fx_at, "t": 0.06, "seconds": 0.72, "color": col, "scale": [0.4, 2.7]},
                {"sprite": "char_blue_guitarist", "frame": "encore_cheer", "t": 0.0, "seconds": 1.6},
                {"sprite": "char_yellow_drummer", "frame": "encore_cheer", "t": 0.0, "seconds": 1.6},
                {"shake": {"t": 0.06, "seconds": 0.34, "amp": 6.4, "freq": 28.0}},
                {"sound": snd, "t": 0.0},
                {"sound": "sfx_jackpot", "t": 0.14},
                _hud(
                    1.89, title, sub, badge, badge,
                    col, 2.0, "burst", 2.2,
                    board_mode="full_board_takeover", transition="zoom_slam",
                    strip_title=st_t, strip_subtitle=st_s,
                    replaces_score=True, board_fx="fx_jackpot_ring", board_anim=banim,
                ),
            ],
        ))
        reg_msg(ev, title, sub, 1.89, 7, col)

    # BAND JAM SUPER JACKPOT (Tier 9 — Blazing Full-Stadium Concert Supernova!)
    shows.append(_show(
        "jackpot_band_super", "jackpot:band_super", 2.43, 9,
        demo_score=(18000000, 24000000), demo_values={"points": "6,000,000"},
        tracks=[
            {"gi": [[0.0, 0.20, "purple"], [0.20, 1.0, "white"], [0.75, 1.0, "yellow"], [1.40, 1.0, "cyan"], [2.05, 0.92, "magenta"], [2.43, 0.52]], "easing": "easeOutQuart"},
            {"lamps": "all", "order": "radial", "origin": [250, 480], "t": 0.0, "step": 0.005, "hold": 0.78, "fadeOut": 0.34, "repeats": 2, "repeatInterval": 0.95, "palette": ["yellow", "white", "cyan", "magenta"]},
            {"flashers": ALL_FLASHERS, "order": "simultaneous", "t": 0.08, "hold": 0.42, "fadeOut": 0.36, "repeats": 3, "repeatInterval": 0.72, "color": "yellow", "intensity": 1.0, "bloomRadius": 162.0},
            {"fx": "fx_jackpot_ring", "at": [264, 224], "t": 0.08, "seconds": 0.85, "color": "yellow", "scale": [0.3, 3.2]},
            {"fx": "fx_jackpot_ring", "at": [250, 560], "t": 0.50, "seconds": 0.85, "color": "cyan", "scale": [0.3, 3.0]},
            {"sprite": "char_blue_guitarist", "frame": "encore_cheer", "t": 0.0, "seconds": 2.3},
            {"sprite": "char_yellow_drummer", "frame": "encore_cheer", "t": 0.0, "seconds": 2.3},
            {"shake": {"t": 0.08, "seconds": 0.56, "amp": 9.2, "freq": 30.0}},
            {"sound": "sfx_jackpot", "t": 0.0},
            _hud(
                2.43, "BAND JAM SUPER!", "+{points}!", "SUPER!", "SUPER!",
                "yellow", 2.0, "burst", 2.2,
                board_mode="full_board_takeover", transition="iris_burst",
                strip_title="BAND JAM SUPER!", strip_subtitle="+{points}!",
                replaces_score=True, board_fx="fx_jackpot_ring", board_anim="encore_finale_show",
            ),
        ],
    ))
    reg_msg("jackpot:band_super", "BAND JAM SUPER!", "+{points}!", 2.43, 9, "yellow")

    shows.append(_show(
        "full_band_complete", "mode_complete:full_band", 1.89, 7, music="music_main",
        demo_values={"total": "14,800,000"},
        tracks=[
            {"gi": [[0.0, 0.96, "yellow"], [0.65, 0.92, "cyan"], [1.89, 0.48]], "easing": "easeOutCubic"},
            {"lamps": ["group:eq_left", "group:locks", "group:shot_arrows"], "order": "bottom_up", "t": 0.0, "step": 0.03, "hold": 0.54, "fadeOut": 0.34, "palette": ["yellow", "cyan", "magenta"]},
            {"flashers": ["flasher_roof_left", "flasher_kaiju_top", "flasher_vinyl_top", "flasher_eq_crown"], "order": "simultaneous", "t": 0.08, "hold": 0.30, "fadeOut": 0.38, "color": "yellow", "intensity": 1.0, "bloomRadius": 144.0},
            {"music": "music_main", "t": 0.0},
            {"sound": "sfx_jackpot", "t": 0.04},
            _hud(
                1.89, "FULL BAND SET!", "TOTAL {total}", "MILESTONE", "SET WON!",
                "yellow", 1.8, "burst", 2.0,
                board_mode="full_board_takeover", transition="wipe_left",
                strip_title="FULL BAND SET!", strip_subtitle="TOTAL {total}",
                replaces_score=True, board_anim="eq_spectrum_wave",
            ),
        ],
    ))
    reg_msg("mode_complete:full_band", "FULL BAND SET!", "TOTAL {total}", 1.89, 7, "yellow")

    # =========================================================================
    # D. GROOVE MULTIPLIER, 3X SPOTLIGHT & CROWD HYPE DUEL (24s TUG-OF-WAR!)
    # =========================================================================
    shows.append(_show(
        "groove_mult_up", "mode:groove_up", 1.35, 5, demo_values={"mult": "4"},
        tracks=[
            {"gi": [[0.0, 0.48], [0.22, 0.96, "cyan"], [0.90, 0.72, "yellow"], [1.35, 0.48]], "easing": "easeOutCubic"},
            {"lamps": ["group:eq_right", "group:shot_arrows"], "order": "bottom_up", "t": 0.0, "step": 0.04, "hold": 0.40, "fadeOut": 0.26, "palette": ["blue", "cyan", "yellow"]},
            {"flashers": ["flasher_eq_crown", "flasher_scoop_r", "flasher_vuk_right"], "order": "simultaneous", "t": 0.08, "hold": 0.24, "fadeOut": 0.30, "color": "cyan", "intensity": 1.0, "bloomRadius": 134.0},
            {"sprite": "char_yellow_drummer", "frame": "encore_cheer", "t": 0.0, "seconds": 1.2},
            {"sound": "sfx_drum_cymbal", "t": 0.0},
            _hud(
                1.35, "GROOVE {mult}X!", "DRUM BEAT LOCKED", "GROOVE {mult}X", "{mult}X GROOVE",
                "cyan", 2.0, "chase", 2.0,
                board_mode="strip_banner", transition="wipe_left",
                strip_title="GROOVE {mult}X!", strip_subtitle="PLAYFIELD {mult}X",
                replaces_score=True, replaces_score_sec=1.35, board_anim="band_drums_thunder",
            ),
        ],
    ))
    reg_msg("mode:groove_up", "GROOVE {mult}X!", "DRUM BEAT LOCKED", 1.35, 5, "cyan")

    shows.append(_show(
        "crowd_hype_up", "mode:hype_up", 1.22, 5, demo_values={"hype": "75"},
        tracks=[
            {"gi": [[0.0, 0.48], [0.20, 0.92, "purple"], [1.22, 0.48]], "easing": "easeOutCubic"},
            {"lamps": ["lamp_vinyl_boost", "group:eq_left"], "order": "bottom_up", "t": 0.0, "step": 0.05, "hold": 0.34, "fadeOut": 0.24, "color": "purple"},
            {"flashers": ["flasher_vinyl_top", "flasher_vuk_right", "flasher_eq_crown"], "order": "simultaneous", "t": 0.08, "hold": 0.22, "fadeOut": 0.26, "color": "purple", "intensity": 0.98, "bloomRadius": 130.0},
            {"toy": "toy_vinyl_turntable", "rpm": [[0.0, 56.0], [1.22, 32.0]], "easing": "easeOutCubic"},
            {"sound": "sfx_turntable_whirl", "t": 0.0},
            _hud(
                1.22, "CROWD HYPE {hype}%!", "PUMP TO DUEL!", "HYPE {hype}%", "HYPE {hype}%",
                "purple", 1.8, "chase", 2.0,
                board_mode="strip_banner", transition="wipe_left",
                strip_title="HYPE {hype}%!", strip_subtitle="PUMP TO DUEL!",
                replaces_score=True, replaces_score_sec=1.22, board_anim="hype_duel_vinyl",
            ),
        ],
    ))
    reg_msg("mode:hype_up", "CROWD HYPE {hype}%!", "PUMP TO DUEL!", 1.22, 5, "purple")

    shows.append(_show(
        "spotlight_shift", "mode:spotlight_shift", 1.15, 5, demo_values={"station": "GUITAR RAMP"},
        tracks=[
            {"gi": [[0.0, 0.48], [0.22, 0.88, "purple"], [1.15, 0.48]], "easing": "easeOutCubic"},
            {"lamps": "group:shot_arrows", "order": "clockwise", "origin": [250, 480], "t": 0.0, "step": 0.08, "hold": 0.28, "fadeOut": 0.22, "color": "purple"},
            {"flashers": ["flasher_vinyl_top", "flasher_kaiju_top"], "order": "simultaneous", "t": 0.06, "hold": 0.20, "fadeOut": 0.26, "color": "purple", "intensity": 0.96, "bloomRadius": 128.0},
            {"sound": "sfx_turntable_whirl", "t": 0.0},
            _hud(
                1.15, "REMIX SPOTLIGHT!", "{station} BOOSTED", "SPOTLIGHT", "3X SPOT!",
                "purple", 1.8, "chase", 2.0,
                board_mode="strip_banner", transition="vertical_flip",
                strip_title="REMIX SPOTLIGHT", strip_subtitle="{station}",
                replaces_score=True, replaces_score_sec=1.15, board_anim="hype_duel_vinyl",
            ),
        ],
    ))
    reg_msg("mode:spotlight_shift", "REMIX SPOTLIGHT!", "{station} BOOSTED", 1.15, 5, "purple")

    # CROWD HYPE DUEL START (2-ball strict 24 s Tug-of-War Multiball!)
    shows.append(_show(
        "hype_duel_start", "multiball_start:hype_duel", 2.84, 8, music="music_multiball",
        demo_score=(6100000, 7400000), demo_values={"balls": "2", "seconds": "24"},
        demo_balls=[
            {"path": [[473, 760], [473, 180], [422, 100], [370, 326], [320, 620], [335, 865]], "t": 0.0, "seconds": 2.6, "trailColor": "purple"},
            {"path": [[176, 324], [140, 174], [260, 162], [434, 122], [506, 168]], "t": 0.55, "seconds": 2.1, "elevated": True, "trailColor": "magenta"},
        ],
        tracks=[
            {"gi": [[0.0, 0.16, "purple"], [0.35, 1.0, "magenta"], [1.10, 1.0, "cyan"], [1.90, 1.0, "purple"], [2.84, 0.64]], "easing": "easeOutQuart"},
            {"lamps": "all", "order": "clockwise", "origin": [422, 226], "t": 0.05, "step": 0.008, "hold": 0.85, "fadeOut": 0.36, "repeats": 2, "repeatInterval": 1.10, "palette": ["purple", "magenta", "cyan"]},
            {"flashers": ALL_FLASHERS, "order": "simultaneous", "t": 0.30, "hold": 0.38, "fadeOut": 0.36, "repeats": 3, "repeatInterval": 0.72, "color": "magenta", "intensity": 1.0, "bloomRadius": 156.0},
            {"fx": "fx_jackpot_ring", "at": [422, 226], "t": 0.30, "seconds": 0.85, "color": "magenta", "scale": [0.4, 3.0]},
            {"toy": "toy_vinyl_turntable", "rpm": [[0.0, 24.0], [0.40, 78.0], [2.84, 78.0]], "easing": "easeOutCubic"},
            {"toy": "diverter_stage_right", "angle": [[0.0, 116.0], [0.22, 146.0], [2.84, 146.0]], "easing": "easeOutBack"},
            {"shake": {"t": 0.30, "seconds": 0.44, "amp": 7.6, "freq": 26.0}},
            {"music": "music_multiball", "t": 0.30},
            {"sound": "sfx_turntable_whirl", "t": 0.0},
            {"sound": "sfx_jackpot", "t": 0.30},
            _hud(
                2.84, "CROWD HYPE DUEL!", "{balls} BALLS {seconds}S WAR", "TUG OF WAR", "{balls} BALLS!",
                "magenta", 2.0, "burst", 2.2,
                board_mode="full_board_takeover", transition="zoom_slam",
                strip_title="CROWD HYPE DUEL", strip_subtitle="{seconds}S HYPE WAR!",
                replaces_score=True, board_fx="fx_jackpot_ring", board_anim="hype_duel_vinyl",
            ),
        ],
    ))
    reg_msg("multiball_start:hype_duel", "CROWD HYPE DUEL!", "{balls} BALLS {seconds}S WAR", 2.84, 8, "magenta")

    shows.append(_show(
        "hype_duel_win", "mode_complete:hype_duel", 2.43, 7, music="music_main",
        demo_values={"points": "4,200,000"},
        tracks=[
            {"gi": [[0.0, 0.24, "purple"], [0.22, 1.0, "white"], [0.85, 1.0, "magenta"], [1.75, 0.92, "yellow"], [2.43, 0.48]], "easing": "easeOutQuart"},
            {"lamps": "all", "order": "radial", "origin": [422, 226], "t": 0.0, "step": 0.008, "hold": 0.80, "fadeOut": 0.38, "palette": ["yellow", "magenta", "cyan"]},
            {"flashers": ALL_FLASHERS, "order": "simultaneous", "t": 0.12, "hold": 0.36, "fadeOut": 0.36, "repeats": 2, "repeatInterval": 0.85, "color": "yellow", "intensity": 1.0, "bloomRadius": 156.0},
            {"fx": "fx_jackpot_ring", "at": [422, 226], "t": 0.12, "seconds": 0.82, "color": "yellow", "scale": [0.4, 2.9]},
            {"sprite": "char_blue_guitarist", "frame": "encore_cheer", "t": 0.0, "seconds": 2.2},
            {"sprite": "char_yellow_drummer", "frame": "encore_cheer", "t": 0.0, "seconds": 2.2},
            {"music": "music_main", "t": 0.0},
            {"sound": "sfx_jackpot", "t": 0.0},
            _hud(
                2.43, "SOLD-OUT STADIUM!", "+{points} WON!", "HYPE WON!", "SOLD OUT!",
                "yellow", 2.0, "burst", 2.2,
                board_mode="full_board_takeover", transition="iris_burst",
                strip_title="SOLD-OUT STADIUM", strip_subtitle="+{points}!",
                replaces_score=True, board_fx="fx_jackpot_ring", board_anim="hype_duel_vinyl",
            ),
        ],
    ))
    reg_msg("mode_complete:hype_duel", "SOLD-OUT STADIUM!", "+{points} WON!", 2.43, 7, "yellow")

    shows.append(_show(
        "hype_duel_fade", "mode:hype_duel_fade", 1.35, 5, music="music_main",
        demo_values={"total": "1,850,000"},
        tracks=[
            {"gi": [[0.0, 0.72, "purple"], [0.55, 0.30, "purple"], [1.35, 0.48]], "easing": "easeOutCubic"},
            {"lamps": ["lamp_vinyl_boost", "group:eq_left"], "order": "top_down", "t": 0.0, "step": 0.05, "hold": 0.24, "fadeOut": 0.24, "color": "purple"},
            {"music": "music_main", "t": 0.0},
            {"sound": "sfx_turntable_whirl", "t": 0.0},
            _hud(
                1.35, "HYPE DUEL OVER", "SCORED {total}", "DUEL OVER", "DUEL END",
                "purple", 1.4, "fade", 1.4,
                board_mode="strip_banner", transition="fade",
                strip_title="HYPE DUEL OVER", strip_subtitle="TOTAL {total}",
                replaces_score=True, replaces_score_sec=1.35,
            ),
        ],
    ))
    reg_msg("mode:hype_duel_fade", "HYPE DUEL OVER", "SCORED {total}", 1.35, 5, "purple")

    # =========================================================================
    # E. RISING PYRO STAGE RIG (0.36 s rise, strict 18 s, 3-hit PYRO CURTAIN BLAST!)
    # =========================================================================
    shows.append(_show(
        "pyro_riser_rise", "tower_rise", 2.03, 7,
        demo_rising="pyro_up_idle", demo_score=(8800000, 9100000),
        demo_values={"left": "3", "seconds": "18"},
        tracks=[
            {"gi": [[0.0, 0.22, "amber"], [0.22, 1.0, "yellow"], [0.90, 0.96, "red"], [1.55, 0.78, "amber"], [2.03, 0.62]], "easing": "easeOutQuart"},
            {"lamps": ["group:stage_lights", "group:eq_left", "group:eq_right", "group:shot_arrows"], "order": "radial", "origin": [182, 524], "t": 0.0, "step": 0.025, "hold": 0.62, "fadeOut": 0.30, "palette": ["yellow", "red", "amber"]},
            {"flashers": ["flasher_solo_left", "flasher_amp_left", "flasher_eq_crown", "flasher_roof_left", "flasher_kaiju_top", "flasher_sling_r"], "order": "simultaneous", "t": 0.20, "hold": 0.34, "fadeOut": 0.34, "repeats": 2, "repeatInterval": 0.74, "color": "yellow", "intensity": 1.0, "bloomRadius": 148.0},
            {"rising": "rising_pyro_riser", "sequence": [
                {"t": 0.00, "state": "hatch_open_strobe"},
                {"t": 0.14, "state": "pyro_emerging"},
                {"t": 0.36, "state": "pyro_up_idle"},
            ]},
            {"fx": "fx_jackpot_ring", "at": [182, 524], "t": 0.26, "seconds": 0.72, "color": "yellow", "scale": [0.4, 2.5]},
            {"shake": {"t": 0.18, "seconds": 0.42, "amp": 6.4, "freq": 26.0}},
            {"sound": "sfx_pyro_riser_rise", "t": 0.0},
            _hud(
                2.03, "PYRO RIG RISING!", "{left} HITS IN {seconds}S", "{seconds}S FUSE", "{seconds}S LIVE",
                "amber", 2.0, "burst", 2.2,
                board_mode="full_board_takeover", transition="zoom_slam",
                strip_title="PYRO RIG LIVE!", strip_subtitle="{left} HITS TO BLAST",
                replaces_score=True, board_fx="fx_jackpot_ring", board_anim="pyro_curtain_blast",
            ),
        ],
    ))
    reg_msg("tower_rise", "PYRO RIG RISING!", "{left} HITS IN {seconds}S", 2.03, 7, "amber")

    shows.append(_show(
        "pyro_riser_ending", "tower_ending", 1.15, 5, demo_rising="pyro_up_idle", demo_values={"seconds": "5"},
        tracks=[
            {"gi": [[0.0, 0.56], [0.22, 0.94, "red"], [1.15, 0.56]], "easing": "easeOutCubic"},
            {"lamps": "group:stage_lights", "order": "simultaneous", "t": 0.0, "hold": 0.22, "fadeOut": 0.18, "repeats": 2, "repeatInterval": 0.45, "color": "red"},
            {"flashers": ["flasher_solo_left", "flasher_eq_crown"], "order": "simultaneous", "t": 0.06, "hold": 0.20, "fadeOut": 0.24, "color": "red", "intensity": 0.98, "bloomRadius": 130.0},
            {"sound": "sfx_tower_ending", "t": 0.0},
            _hud(
                1.15, "PYRO FUSE LOW!", "{seconds}S TO DETONATE", "{seconds}S LEFT", "{seconds}S LEFT",
                "red", 2.0, "strobe", 2.0,
                board_mode="strip_banner", transition="fade",
                strip_title="PYRO FUSE LOW!", strip_subtitle="{seconds}S LEFT!",
                replaces_score=True, replaces_score_sec=1.15,
            ),
        ],
    ))
    reg_msg("tower_ending", "PYRO FUSE LOW!", "{seconds}S TO DETONATE", 1.15, 5, "red")

    # 3rd Hit Climax: PYRO CURTAIN BLAST (`bonus:tower_super`, Tier 8, NO Extra Ball!)
    shows.append(_show(
        "pyro_curtain_blast", "bonus:tower_super", 2.43, 8,
        demo_rising="pyro_up_hit", demo_score=(11200000, 14600000),
        demo_values={"points": "3,400,000", "mult": "6"},
        tracks=[
            {"gi": [[0.0, 0.16, "red"], [0.18, 1.0, "white"], [0.70, 1.0, "yellow"], [1.35, 1.0, "red"], [2.05, 0.88, "amber"], [2.43, 0.40]], "easing": "easeOutQuart"},
            {"lamps": "all", "order": "radial", "origin": [182, 524], "t": 0.0, "step": 0.005, "hold": 0.78, "fadeOut": 0.34, "repeats": 2, "repeatInterval": 0.96, "palette": ["yellow", "white", "red", "amber"]},
            {"flashers": ALL_FLASHERS, "order": "simultaneous", "t": 0.10, "hold": 0.42, "fadeOut": 0.34, "repeats": 3, "repeatInterval": 0.72, "color": "yellow", "intensity": 1.0, "bloomRadius": 160.0},
            {"rising": "rising_pyro_riser", "sequence": [
                {"t": 0.0, "state": "pyro_up_hit"},
                {"t": 1.45, "state": "pyro_emerging"},
                {"t": 1.85, "state": "hatch_closed"},
            ]},
            {"fx": "fx_jackpot_ring", "at": [182, 524], "t": 0.08, "seconds": 0.90, "color": "yellow", "scale": [0.3, 3.2]},
            {"fx": "fx_spark_3", "at": [182, 524], "t": 0.04, "seconds": 0.56, "color": "red", "scale": [0.7, 2.2]},
            {"sprite": "char_blue_guitarist", "frame": "encore_cheer", "t": 0.0, "seconds": 2.2},
            {"sprite": "char_yellow_drummer", "frame": "encore_cheer", "t": 0.0, "seconds": 2.2},
            {"shake": {"t": 0.08, "seconds": 0.62, "amp": 9.4, "freq": 30.0}},
            {"sound": "sfx_pyro_riser_hit", "t": 0.0},
            {"sound": "sfx_jackpot", "t": 0.16},
            {"sound": "sfx_pyro_riser_lower", "t": 1.45},
            _hud(
                2.43, "PYRO CURTAIN!", "+{points} {mult}X!", "GROOVE {mult}X", "PYRO WON!",
                "yellow", 2.0, "burst", 2.2,
                board_mode="full_board_takeover", transition="iris_burst",
                strip_title="PYRO CURTAIN!", strip_subtitle="+{points} {mult}X!",
                replaces_score=True, board_fx="fx_jackpot_ring", board_anim="pyro_curtain_blast",
            ),
        ],
    ))
    reg_msg("bonus:tower_super", "PYRO CURTAIN!", "+{points} {mult}X!", 2.43, 8, "yellow")

    # =========================================================================
    # F. RIFF COMBOS, BANKS, SHUFFLED BACKSTAGE RIDER & STAGE MECHS
    # =========================================================================
    shows.append(_show(
        "combo_riff_step", "combo:step", 1.22, 5, demo_values={"count": "3", "points": "750,000"},
        tracks=[
            {"gi": [[0.0, 0.48], [0.18, 0.94, "cyan"], [1.22, 0.48]], "easing": "easeOutCubic"},
            {"lamps": ["group:shot_arrows", "group:shot_pips"], "order": "left_to_right", "t": 0.0, "step": 0.03, "hold": 0.36, "fadeOut": 0.24, "color": "cyan"},
            {"flashers": ["flasher_roof_left", "flasher_vinyl_top", "flasher_eq_crown"], "order": "simultaneous", "t": 0.06, "hold": 0.22, "fadeOut": 0.28, "color": "cyan", "intensity": 1.0, "bloomRadius": 134.0},
            {"sound": "sfx_ramp_guitar", "t": 0.0},
            _hud(
                1.22, "{count}-WAY RIFF!", "+{points}", "{count}-WAY!", "{count}-WAY!",
                "cyan", 2.0, "chase", 2.0,
                board_mode="strip_banner", transition="wipe_left",
                strip_title="{count}-WAY RIFF!", strip_subtitle="+{points}",
                replaces_score=True, replaces_score_sec=1.22, board_anim="riff_pick_shred",
            ),
        ],
    ))
    reg_msg("combo:step", "{count}-WAY RIFF!", "+{points}", 1.22, 5, "cyan")

    shows.append(_show(
        "combo_voltage_shred", "combo:grand", 2.03, 8, demo_values={"count": "4", "points": "1,800,000"},
        tracks=[
            {"gi": [[0.0, 0.22, "cyan"], [0.20, 1.0, "white"], [0.80, 1.0, "yellow"], [1.50, 0.85, "cyan"], [2.03, 0.48]], "easing": "easeOutQuart"},
            {"lamps": "all", "order": "left_to_right", "t": 0.0, "step": 0.008, "hold": 0.72, "fadeOut": 0.34, "palette": ["cyan", "yellow", "magenta"]},
            {"flashers": ALL_FLASHERS, "order": "simultaneous", "t": 0.10, "hold": 0.36, "fadeOut": 0.36, "repeats": 2, "repeatInterval": 0.76, "color": "cyan", "intensity": 1.0, "bloomRadius": 154.0},
            {"fx": "fx_jackpot_ring", "at": [250, 480], "t": 0.08, "seconds": 0.78, "color": "cyan", "scale": [0.4, 2.8]},
            {"sprite": "char_blue_guitarist", "frame": "encore_cheer", "t": 0.0, "seconds": 1.8},
            {"shake": {"t": 0.08, "seconds": 0.36, "amp": 6.4, "freq": 28.0}},
            {"sound": "sfx_jackpot", "t": 0.0},
            _hud(
                2.03, "VOLTAGE SHRED!", "{count}-WAY +{points}", "MAX COMBO", "{count}-WAY!",
                "cyan", 2.0, "burst", 2.2,
                board_mode="full_board_takeover", transition="zoom_slam",
                strip_title="VOLTAGE SHRED!", strip_subtitle="+{points}!",
                replaces_score=True, board_fx="fx_jackpot_ring", board_anim="riff_pick_shred",
            ),
        ],
    ))
    reg_msg("combo:grand", "VOLTAGE SHRED!", "{count}-WAY +{points}", 2.03, 8, "cyan")

    # Banks (R-O-K, A-M-P, Solo, Speakers, Stage Lights)
    for sid, ev, title, sub, st_t, st_s, badge, col, lgrp, fls, snd, dvals in [
        ("bank_rok_clear",      "bank:rok",          "R-O-K CLEARED!",  "+{points} {bonus_x}X",  "R-O-K CLEARED!",  "+{points} {bonus_x}X", "{bonus_x}X BON", "red",    "group:bank_rok",     ["flasher_solo_left", "flasher_eq_crown", "flasher_amp_left"],     "sfx_drop_jam_rok",     {"points": "220,000", "bonus_x": "4"}),
        ("bank_amp_clear",      "bank:amp",          "A-M-P BLASTED!",  "+{points} BASS UP",     "A-M-P BLASTED!",  "+{points}",            "AMP FULL",       "yellow", "group:bank_amp",     ["flasher_amp_left", "flasher_roof_left", "flasher_kaiju_top"],    "sfx_amp_standup",      {"points": "300,000"}),
        ("bank_solo_clear",     "bank:solo",         "SOLO BANK HIT!",  "+{points} ARMED",       "SOLO BANK HIT!",  "+{points} ARMED",      "KICK LIT",       "blue",   "group:bank_solo",    ["flasher_solo_left", "flasher_amp_left", "flasher_eq_crown"],     "sfx_amp_standup",      {"points": "340,000"}),
        ("bank_speakers_clear", "bank:speakers",     "SPEAKER BLAST!",  "+{points} {hype}%!",    "SPEAKER BLAST!",  "+{points} {hype}%",    "{hype}% HYPE",   "purple", "group:bank_speaker", ["flasher_scoop_r", "flasher_vuk_right", "flasher_vinyl_top"],     "sfx_turntable_whirl",  {"points": "360,000", "hype": "65"}),
        ("bank_stage_clear",    "bank:stage_lights", "STAGE LIT!",      "+{points} {bonus_x}X",  "STAGE LIT!",      "+{points} {bonus_x}X", "{bonus_x}X BON", "blue",   "group:stage_lights", ["flasher_eq_crown", "flasher_kaiju_top", "flasher_solo_left"],    "sfx_rollover_amp",     {"points": "160,000", "bonus_x": "3"}),
    ]:
        shows.append(_show(
            sid, ev, 1.35, 5, demo_values=dvals,
            tracks=[
                {"gi": [[0.0, 0.48], [0.22, 0.94, col], [0.95, 0.68], [1.35, 0.48]], "easing": "easeOutCubic"},
                {"lamps": [lgrp, "group:shot_arrows"], "order": "bottom_up", "t": 0.0, "step": 0.04, "hold": 0.40, "fadeOut": 0.24, "color": col},
                {"flashers": fls, "order": "simultaneous", "t": 0.08, "hold": 0.24, "fadeOut": 0.30, "color": col, "intensity": 1.0, "bloomRadius": 134.0},
                {"sound": snd, "t": 0.0},
                _hud(
                    1.35, title, sub, badge, badge,
                    col, 2.0, "chase", 2.0,
                    board_mode="strip_banner", transition="wipe_left",
                    strip_title=st_t, strip_subtitle=st_s,
                    replaces_score=True, replaces_score_sec=1.35,
                ),
            ],
        ))
        reg_msg(ev, title, sub, 1.35, 5, col)

    # Shuffled Backstage Rider Lit & Award + Amp Strobe 2X + Kickback + Post + Diverter + Extra Ball Reserve
    shows.append(_show(
        "backstage_rider_lit", "mode:backstage_lit", 1.15, 5,
        tracks=[
            {"gi": [[0.0, 0.48], [0.20, 0.90, "purple"], [1.15, 0.48]], "easing": "easeOutCubic"},
            {"lamps": ["lamp_extra_ball", "lamp_shot_soundboard_arrow"], "order": "simultaneous", "t": 0.0, "hold": 0.42, "fadeOut": 0.24, "color": "purple"},
            {"flashers": ["flasher_scoop_r", "flasher_eq_crown"], "order": "simultaneous", "t": 0.06, "hold": 0.22, "fadeOut": 0.26, "color": "purple", "intensity": 0.96, "bloomRadius": 130.0},
            {"sound": "sfx_soundboard_scoop", "t": 0.0},
            _hud(
                1.15, "BACKSTAGE LIT!", "SHOOT SOUNDBOARD", "SCOOP LIT", "RIDER!",
                "purple", 1.8, "chase", 2.0,
                board_mode="strip_banner", transition="wipe_left",
                strip_title="BACKSTAGE LIT!", strip_subtitle="SHOOT SOUNDBOARD",
                replaces_score=True, replaces_score_sec=1.15,
            ),
        ],
    ))
    reg_msg("mode:backstage_lit", "BACKSTAGE LIT!", "SHOOT SOUNDBOARD", 1.15, 5, "purple")

    shows.append(_show(
        "backstage_rider_award", "mode_start:backstage_rider", 1.89, 6,
        demo_values={"perk": "AMP STROBE 2X", "points": "500,000"},
        tracks=[
            {"gi": [[0.0, 0.26, "purple"], [0.26, 1.0, "magenta"], [1.20, 0.85, "yellow"], [1.89, 0.62]], "easing": "easeOutCubic"},
            {"lamps": ["lamp_extra_ball", "group:shot_arrows", "group:eq_left"], "order": "radial", "origin": [424, 628], "t": 0.0, "step": 0.025, "hold": 0.50, "fadeOut": 0.28, "palette": ["purple", "yellow", "cyan"]},
            {"flashers": ["flasher_scoop_r", "flasher_eq_crown", "flasher_sling_r", "flasher_kaiju_top"], "order": "simultaneous", "t": 0.14, "hold": 0.28, "fadeOut": 0.34, "color": "purple", "intensity": 1.0, "bloomRadius": 142.0},
            {"fx": "fx_jackpot_ring", "at": [424, 628], "t": 0.10, "seconds": 0.64, "color": "purple", "scale": [0.4, 2.3]},
            {"sound": "sfx_soundboard_scoop", "t": 0.0},
            {"sound": "sfx_jackpot", "t": 0.20},
            _hud(
                1.89, "BACKSTAGE RIDER!", "{perk}", "+{points}", "PERK!",
                "purple", 2.0, "burst", 2.2,
                board_mode="strip_banner", transition="zoom_slam",
                strip_title="BACKSTAGE PERK!", strip_subtitle="{perk}",
                replaces_score=True, replaces_score_sec=1.4, board_fx="fx_jackpot_ring",
            ),
        ],
    ))
    reg_msg("mode_start:backstage_rider", "BACKSTAGE RIDER!", "{perk}", 1.89, 6, "purple")

    shows.append(_show(
        "amp_strobe_active", "mode:amp_strobe", 1.35, 5, demo_values={"seconds": "18"},
        tracks=[
            {"gi": [[0.0, 0.40], [0.20, 1.0, "yellow"], [0.85, 0.86, "cyan"], [1.35, 0.46]], "easing": "easeOutCubic"},
            {"lamps": ["group:eq_right", "group:bank_amp"], "order": "bottom_up", "t": 0.0, "step": 0.04, "hold": 0.38, "fadeOut": 0.24, "color": "yellow"},
            {"flashers": ["flasher_amp_left", "flasher_roof_left", "flasher_eq_crown"], "order": "simultaneous", "t": 0.08, "hold": 0.24, "fadeOut": 0.28, "color": "yellow", "intensity": 1.0, "bloomRadius": 136.0},
            {"sound": "sfx_amp_standup", "t": 0.0},
            _hud(
                1.35, "AMP STROBE LIVE!", "DOUBLE SCORE {seconds}S", "{seconds}S ON", "{seconds}S ON",
                "yellow", 2.0, "burst", 2.2,
                board_mode="strip_banner", transition="zoom_slam",
                strip_title="AMP STROBE!", strip_subtitle="DOUBLE {seconds}S",
                replaces_score=True, replaces_score_sec=1.35,
            ),
        ],
    ))
    reg_msg("mode:amp_strobe", "AMP STROBE LIVE!", "DOUBLE SCORE {seconds}S", 1.35, 5, "yellow")

    shows.append(_show(
        "kickback_armed", "mode:kickback_lit", 1.15, 5,
        tracks=[
            {"gi": [[0.0, 0.48], [0.22, 0.90, "yellow"], [1.15, 0.48]], "easing": "easeOutCubic"},
            {"lamps": ["lamp_kickback_ready", "lamp_roll_left_outlane"], "order": "bottom_up", "t": 0.0, "step": 0.08, "hold": 0.42, "fadeOut": 0.24, "color": "yellow"},
            {"flashers": ["flasher_solo_left", "flasher_eq_crown"], "order": "simultaneous", "t": 0.06, "hold": 0.22, "fadeOut": 0.26, "color": "yellow", "intensity": 0.96, "bloomRadius": 130.0},
            {"sound": "sfx_kickback_amp", "t": 0.0},
            _hud(
                1.15, "KICKBACK ARMED!", "LEFT LANE SHIELD", "ARMED", "ARMED!",
                "yellow", 1.8, "chase", 2.0,
                board_mode="strip_banner", transition="wipe_left",
                strip_title="KICKBACK ARMED!", strip_subtitle="LEFT SHIELD ON",
                replaces_score=True, replaces_score_sec=1.15,
            ),
        ],
    ))
    reg_msg("mode:kickback_lit", "KICKBACK ARMED!", "LEFT LANE SHIELD", 1.15, 5, "yellow")

    shows.append(_show(
        "post_encore_up", "mode:post_up", 1.15, 5, demo_values={"seconds": "16"},
        tracks=[
            {"gi": [[0.0, 0.48], [0.20, 0.90, "cyan"], [1.15, 0.48]], "easing": "easeOutCubic"},
            {"lamps": ["lamp_shoot_again", "group:lower_lanes"], "order": "simultaneous", "t": 0.0, "hold": 0.40, "fadeOut": 0.24, "color": "cyan"},
            {"flashers": ["flasher_eq_crown", "flasher_sling_r"], "order": "simultaneous", "t": 0.06, "hold": 0.20, "fadeOut": 0.26, "color": "cyan", "intensity": 0.96, "bloomRadius": 128.0},
            {"sprite": "post_encore_save", "frame": "post_up", "t": 0.0, "seconds": 1.15},
            {"sound": "sfx_diverter_stage", "t": 0.0},
            _hud(
                1.15, "CENTER SHIELD UP!", "ACTIVE {seconds}S", "{seconds}S UP", "{seconds}S UP",
                "cyan", 1.8, "chase", 2.0,
                board_mode="strip_banner", transition="vertical_flip",
                strip_title="CENTER SHIELD!", strip_subtitle="UP FOR {seconds}S",
                replaces_score=True, replaces_score_sec=1.15,
            ),
        ],
    ))
    reg_msg("mode:post_up", "CENTER SHIELD UP!", "ACTIVE {seconds}S", 1.15, 5, "cyan")

    shows.append(_show(
        "post_encore_down", "mode:post_down", 0.72, 5,
        tracks=[
            {"sprite": "post_encore_save", "frame": "post_down", "t": 0.0, "seconds": 0.72},
            {"lamps": ["lamp_shoot_again"], "order": "simultaneous", "t": 0.0, "hold": 0.16, "fadeOut": 0.18, "color": "amber"},
            {"sound": "sfx_diverter_stage", "t": 0.0},
        ],
    ))

    shows.append(_show(
        "diverter_stage_open", "mode:diverter_open", 0.90, 5,
        tracks=[
            {"toy": "diverter_stage_right", "angle": [[0.0, 116.0], [0.22, 146.0], [0.90, 146.0]], "easing": "easeOutBack"},
            {"lamps": ["lamp_vinyl_boost"], "order": "simultaneous", "t": 0.0, "hold": 0.34, "fadeOut": 0.24, "color": "purple"},
            {"flashers": ["flasher_vuk_right", "flasher_vinyl_top"], "order": "simultaneous", "t": 0.06, "hold": 0.18, "fadeOut": 0.24, "color": "purple", "intensity": 0.92, "bloomRadius": 122.0},
            {"sound": "sfx_diverter_stage", "t": 0.0},
        ],
    ))

    shows.append(_show(
        "extra_ball_reserve", "bonus:encore_reserve", 1.89, 7, demo_values={"points": "2,500,000"},
        tracks=[
            {"gi": [[0.0, 0.32, "yellow"], [0.22, 1.0, "yellow"], [1.25, 0.84, "cyan"], [1.89, 0.48]], "easing": "easeOutCubic"},
            {"lamps": ["lamp_extra_ball", "group:shot_arrows", "group:eq_right"], "order": "radial", "origin": [374, 660], "t": 0.0, "step": 0.02, "hold": 0.56, "fadeOut": 0.30, "color": "yellow"},
            {"flashers": ALL_FLASHERS, "order": "simultaneous", "t": 0.10, "hold": 0.30, "fadeOut": 0.36, "color": "yellow", "intensity": 1.0, "bloomRadius": 146.0},
            {"sound": "sfx_extra_ball", "t": 0.0},
            _hud(
                1.89, "ENCORE RESERVE!", "+{points}", "EB RESERVE", "+2.5M!",
                "yellow", 2.0, "burst", 2.2,
                board_mode="full_board_takeover", transition="zoom_slam",
                strip_title="ENCORE RESERVE!", strip_subtitle="+{points}",
                replaces_score=True, board_fx="fx_jackpot_ring",
            ),
        ],
    ))
    reg_msg("bonus:encore_reserve", "ENCORE RESERVE!", "+{points}", 1.89, 7, "yellow")

    # =========================================================================
    # G. GRAND FINALE: 4-BALL 45s JUMPING-SPOTLIGHT HEADLINER ENCORE FINALE!
    # =========================================================================
    shows.append(_show(
        "encore_finale_lit", "mode_complete:finale_lit", 2.03, 7,
        tracks=[
            {"gi": [[0.0, 0.24, "yellow"], [0.26, 1.0, "yellow"], [1.10, 0.94, "magenta"], [2.03, 0.46]], "easing": "easeOutCubic"},
            {"lamps": "all", "order": "bottom_up", "t": 0.0, "step": 0.008, "hold": 0.56, "fadeOut": 0.30, "palette": ["yellow", "magenta", "cyan"]},
            {"flashers": ALL_FLASHERS, "order": "simultaneous", "t": 0.14, "hold": 0.34, "fadeOut": 0.36, "repeats": 2, "repeatInterval": 0.76, "color": "yellow", "intensity": 1.0, "bloomRadius": 152.0},
            {"sound": "sfx_jackpot", "t": 0.0},
            _hud(
                2.03, "FINALE READY!", "SHOOT SCOOP OR MOUTH", "ALL 3 DONE", "FINALE!",
                "yellow", 2.0, "burst", 2.2,
                board_mode="full_board_takeover", transition="iris_burst",
                strip_title="FINALE READY!", strip_subtitle="SCOOP OR MOUTH!",
                replaces_score=True, board_fx="fx_jackpot_ring", board_anim="encore_finale_show",
            ),
        ],
    ))
    reg_msg("mode_complete:finale_lit", "FINALE READY!", "SHOOT SCOOP OR MOUTH", 2.03, 7, "yellow")

    shows.append(_show(
        "encore_finale_start", "mode_start:encore_finale", 3.65, 9, music="music_wizard",
        demo_rising="pyro_up_idle", demo_score=(26000000, 31500000),
        demo_values={"balls": "4", "seconds": "45"},
        demo_balls=[
            {"path": [[473, 780], [473, 180], [420, 92], [264, 224], [180, 620], [180, 840]], "t": 0.0, "seconds": 3.0, "trailColor": "yellow"},
            {"path": [[424, 628], [260, 560], [182, 524], [260, 380], [340, 860]], "t": 0.45, "seconds": 2.9, "trailColor": "cyan"},
            {"path": [[330, 316], [356, 160], [264, 126], [122, 102], [64, 208]], "t": 0.90, "seconds": 2.4, "elevated": True, "trailColor": "magenta"},
            {"path": [[176, 324], [140, 174], [260, 162], [434, 122], [506, 168]], "t": 1.35, "seconds": 2.1, "elevated": True, "trailColor": "red"},
        ],
        tracks=[
            # Colossal stadium blackout -> blinding 3-wave concert supernova
            {"gi": [[0.0, 0.10, "purple"], [0.65, 0.14, "red"], [0.95, 1.0, "white"], [1.65, 1.0, "yellow"], [2.35, 1.0, "cyan"], [3.05, 1.0, "magenta"], [3.65, 0.58]], "easing": "easeOutQuart"},
            {"lamps": "all", "order": "radial", "origin": [250, 480], "t": 0.72, "step": 0.005, "hold": 0.85, "fadeOut": 0.36, "repeats": 2, "repeatInterval": 1.25, "palette": ["yellow", "white", "cyan", "magenta"]},
            {"flashers": ALL_FLASHERS, "order": "simultaneous", "t": 0.92, "hold": 0.42, "fadeOut": 0.36, "repeats": 3, "repeatInterval": 0.80, "color": "yellow", "intensity": 1.0, "bloomRadius": 165.0},
            {"fx": "fx_jackpot_ring", "at": [250, 480], "t": 0.92, "seconds": 0.95, "color": "yellow", "scale": [0.3, 3.4]},
            {"fx": "fx_jackpot_ring", "at": [264, 224], "t": 1.65, "seconds": 0.90, "color": "cyan", "scale": [0.3, 3.0]},
            {"toy": "toy_vinyl_turntable", "rpm": [[0.0, 24.0], [0.95, 78.0], [3.65, 64.0]], "easing": "easeOutCubic"},
            {"sprite": "char_blue_guitarist", "frame": "encore_cheer", "t": 0.80, "seconds": 2.80},
            {"sprite": "char_yellow_drummer", "frame": "encore_cheer", "t": 0.80, "seconds": 2.80},
            {"sprite": "post_encore_save", "frame": "post_up", "t": 0.92, "seconds": 2.70},
            {"shake": {"t": 0.92, "seconds": 0.70, "amp": 9.5, "freq": 30.0}},
            {"music": "music_wizard", "t": 0.90},
            {"sound": "sfx_kaiju_jaw", "t": 0.0},
            {"sound": "sfx_jackpot", "t": 0.92},
            _hud(
                3.65, "HEADLINER FINALE!", "{balls} BALLS {seconds}S SHOW", "FINALE!", "{balls} BALLS!",
                "yellow", 2.0, "burst", 2.2,
                board_mode="full_board_takeover", transition="iris_burst",
                strip_title="ENCORE FINALE!", strip_subtitle="{balls} BALLS {seconds}S!",
                replaces_score=True, board_fx="fx_jackpot_ring", board_anim="encore_finale_show",
            ),
        ],
    ))
    reg_msg("mode_start:encore_finale", "HEADLINER FINALE!", "{balls} BALLS {seconds}S SHOW", 3.65, 9, "yellow")

    shows.append(_show(
        "jackpot_encore_spotlight", "jackpot:encore_spotlight", 1.89, 7,
        demo_values={"points": "3,500,000", "station": "GUITAR RAMP"},
        tracks=[
            {"gi": [[0.0, 0.44, "cyan"], [0.18, 1.0, "white"], [0.75, 1.0, "cyan"], [1.45, 0.86, "yellow"], [1.89, 0.68]], "easing": "easeOutQuart"},
            {"lamps": "all", "order": "radial", "origin": [250, 480], "t": 0.0, "step": 0.010, "hold": 0.68, "fadeOut": 0.34, "palette": ["cyan", "yellow", "white"]},
            {"flashers": ALL_FLASHERS, "order": "simultaneous", "t": 0.08, "hold": 0.36, "fadeOut": 0.34, "repeats": 2, "repeatInterval": 0.76, "color": "cyan", "intensity": 1.0, "bloomRadius": 154.0},
            {"fx": "fx_jackpot_ring", "at": [250, 480], "t": 0.06, "seconds": 0.78, "color": "cyan", "scale": [0.4, 2.9]},
            {"shake": {"t": 0.06, "seconds": 0.34, "amp": 6.8, "freq": 28.0}},
            {"sound": "sfx_jackpot", "t": 0.0},
            _hud(
                1.89, "{station} SPOT!", "+{points}!", "SPOTLIGHT", "SPOT HIT!",
                "cyan", 2.0, "burst", 2.2,
                board_mode="full_board_takeover", transition="zoom_slam",
                strip_title="SPOTLIGHT HIT!", strip_subtitle="+{points}!",
                replaces_score=True, board_fx="fx_jackpot_ring", board_anim="encore_finale_show",
            ),
        ],
    ))
    reg_msg("jackpot:encore_spotlight", "{station} SPOT!", "+{points}!", 1.89, 7, "cyan")

    shows.append(_show(
        "jackpot_finale_max", "jackpot:super", 2.43, 9,
        demo_values={"points": "7,500,000"},
        tracks=[
            {"gi": [[0.0, 0.24, "yellow"], [0.18, 1.0, "white"], [0.80, 1.0, "yellow"], [1.50, 1.0, "magenta"], [2.10, 0.90, "cyan"], [2.43, 0.58]], "easing": "easeOutQuart"},
            {"lamps": "all", "order": "radial", "origin": [250, 480], "t": 0.0, "step": 0.005, "hold": 0.78, "fadeOut": 0.34, "repeats": 2, "repeatInterval": 0.96, "palette": ["white", "yellow", "magenta", "cyan"]},
            {"flashers": ALL_FLASHERS, "order": "simultaneous", "t": 0.08, "hold": 0.42, "fadeOut": 0.36, "repeats": 3, "repeatInterval": 0.72, "color": "yellow", "intensity": 1.0, "bloomRadius": 164.0},
            {"fx": "fx_jackpot_ring", "at": [250, 480], "t": 0.08, "seconds": 0.92, "color": "yellow", "scale": [0.3, 3.3]},
            {"sprite": "char_blue_guitarist", "frame": "encore_cheer", "t": 0.0, "seconds": 2.3},
            {"sprite": "char_yellow_drummer", "frame": "encore_cheer", "t": 0.0, "seconds": 2.3},
            {"shake": {"t": 0.08, "seconds": 0.56, "amp": 9.2, "freq": 30.0}},
            {"sound": "sfx_jackpot", "t": 0.0},
            _hud(
                2.43, "FESTIVAL LEGEND!", "+{points} MAX!", "MAX HIT!", "MAX HIT!",
                "yellow", 2.0, "burst", 2.2,
                board_mode="full_board_takeover", transition="iris_burst",
                strip_title="FESTIVAL LEGEND", strip_subtitle="+{points}!",
                replaces_score=True, board_fx="fx_jackpot_ring", board_anim="encore_finale_show",
            ),
        ],
    ))
    reg_msg("jackpot:super", "FESTIVAL LEGEND!", "+{points} MAX!", 2.43, 9, "yellow")

    shows.append(_show(
        "encore_finale_complete", "mode_complete:encore_finale", 2.43, 7, music="music_main",
        demo_values={"total": "32,500,000"},
        tracks=[
            {"gi": [[0.0, 1.0, "yellow"], [0.90, 0.92, "purple"], [2.43, 0.40]], "easing": "easeOutCubic"},
            {"lamps": "all", "order": "top_down", "t": 0.0, "step": 0.012, "hold": 0.60, "fadeOut": 0.38, "palette": ["yellow", "cyan", "purple"]},
            {"flashers": ["flasher_roof_left", "flasher_kaiju_top", "flasher_vinyl_top", "flasher_eq_crown"], "order": "simultaneous", "t": 0.10, "hold": 0.34, "fadeOut": 0.40, "color": "yellow", "intensity": 1.0, "bloomRadius": 148.0},
            {"music": "music_main", "t": 0.0},
            {"sound": "sfx_jackpot", "t": 0.0},
            _hud(
                2.43, "FINALE COMPLETE!", "TOTAL {total}", "SHOW WON!", "FINALE!",
                "yellow", 1.8, "burst", 2.0,
                board_mode="full_board_takeover", transition="wipe_left",
                strip_title="FINALE COMPLETE", strip_subtitle="TOTAL {total}",
                replaces_score=True, board_anim="encore_finale_show",
            ),
        ],
    ))
    reg_msg("mode_complete:encore_finale", "FINALE COMPLETE!", "TOTAL {total}", 2.43, 7, "yellow")

    # =========================================================================
    # H. SIGNATURE ONCE-PER-GAME LAST-BALL ENCORE CHANT!
    # =========================================================================
    shows.append(_show(
        "encore_chant", "multiball_start:encore_chant", 3.24, 8, music="music_wizard",
        demo_score=(38000000, 38000000), demo_values={"band": "3", "seconds": "15"},
        tracks=[
            # Electric-indigo blackout -> 3 rhythmic stadium "EN-CORE!" light swells -> blinding gold flash!
            {"gi": [[0.0, 0.14, "purple"], [0.81, 0.88, "cyan"], [1.22, 0.18, "purple"], [1.62, 0.94, "magenta"], [2.03, 0.22, "purple"], [2.43, 1.0, "yellow"], [3.24, 0.85, "yellow"]], "easing": "easeInOutSine"},
            {"lamps": "all", "order": "bottom_up", "t": 0.0, "step": 0.010, "hold": 0.40, "fadeOut": 0.24, "repeats": 3, "repeatInterval": 0.81, "palette": ["cyan", "magenta", "yellow"]},
            {"flashers": ALL_FLASHERS, "order": "simultaneous", "t": 0.81, "hold": 0.30, "fadeOut": 0.32, "repeats": 3, "repeatInterval": 0.81, "color": "yellow", "intensity": 1.0, "bloomRadius": 158.0},
            {"fx": "fx_jackpot_ring", "at": [250, 480], "t": 0.81, "seconds": 0.72, "color": "cyan", "scale": [0.4, 2.8]},
            {"fx": "fx_jackpot_ring", "at": [250, 480], "t": 2.43, "seconds": 0.78, "color": "yellow", "scale": [0.4, 3.2]},
            {"sprite": "char_blue_guitarist", "frame": "encore_cheer", "t": 0.80, "seconds": 2.40},
            {"sprite": "char_yellow_drummer", "frame": "encore_cheer", "t": 0.80, "seconds": 2.40},
            {"music": "music_wizard", "t": 2.43},
            {"sound": "sfx_crowd_encore_chant", "t": 0.0},
            {"sound": "sfx_kaiju_jaw", "t": 2.40},
            _hud(
                3.24, "EN-CORE! EN-CORE!", "CROWD DEMANDS {seconds}S", "BAND {band}/4!", "ENCORE!",
                "yellow", 2.0, "burst", 2.2,
                board_mode="full_board_takeover", transition="iris_burst",
                strip_title="CROWD ENCORE!", strip_subtitle="{seconds}S LAST BALL!",
                replaces_score=True, board_fx="fx_jackpot_ring", board_anim="encore_chant_crowd",
            ),
        ],
    ))
    reg_msg("multiball_start:encore_chant", "EN-CORE! EN-CORE!", "CROWD DEMANDS {seconds}S", 3.24, 8, "yellow")

    shows.append(_show(
        "encore_ball_start", "mode_start:encore_ball", 1.89, 6, music="music_wizard",
        demo_values={"seconds": "15"},
        tracks=[
            {"gi": [[0.0, 0.36, "yellow"], [0.22, 1.0, "yellow"], [1.20, 0.90, "cyan"], [1.89, 0.62]], "easing": "easeOutCubic"},
            {"lamps": ["group:shot_arrows", "group:locks", "group:eq_right"], "order": "bottom_up", "t": 0.0, "step": 0.03, "hold": 0.50, "fadeOut": 0.28, "color": "yellow"},
            {"flashers": ["flasher_roof_left", "flasher_kaiju_top", "flasher_vinyl_top", "flasher_eq_crown"], "order": "simultaneous", "t": 0.10, "hold": 0.30, "fadeOut": 0.34, "color": "yellow", "intensity": 1.0, "bloomRadius": 146.0},
            {"music": "music_wizard", "t": 0.0},
            {"sound": "sfx_launch", "t": 0.0},
            _hud(
                1.89, "ENCORE LIVE!", "DOUBLE SHOTS {seconds}S!", "{seconds}S LIVE", "{seconds}S 2X",
                "yellow", 2.0, "burst", 2.2,
                board_mode="strip_banner", transition="zoom_slam",
                strip_title="ENCORE LIVE!", strip_subtitle="{seconds}S DOUBLE!",
                replaces_score=True, replaces_score_sec=1.4, board_anim="encore_chant_crowd",
            ),
        ],
    ))
    reg_msg("mode_start:encore_ball", "ENCORE LIVE!", "DOUBLE SHOTS {seconds}S!", 1.89, 6, "yellow")

    shows.append(_show(
        "standing_ovation", "bonus:standing_ovation", 2.03, 8,
        demo_values={"points": "3,000,000", "station": "GUITAR RAMP"},
        tracks=[
            {"gi": [[0.0, 0.26, "yellow"], [0.18, 1.0, "white"], [0.75, 1.0, "yellow"], [1.45, 0.92, "magenta"], [2.03, 0.62]], "easing": "easeOutQuart"},
            {"lamps": "all", "order": "radial", "origin": [250, 480], "t": 0.0, "step": 0.008, "hold": 0.80, "fadeOut": 0.36, "palette": ["yellow", "white", "magenta", "cyan"]},
            {"flashers": ALL_FLASHERS, "order": "simultaneous", "t": 0.08, "hold": 0.38, "fadeOut": 0.36, "repeats": 2, "repeatInterval": 0.78, "color": "yellow", "intensity": 1.0, "bloomRadius": 158.0},
            {"fx": "fx_jackpot_ring", "at": [250, 480], "t": 0.06, "seconds": 0.82, "color": "yellow", "scale": [0.3, 3.0]},
            {"sprite": "char_blue_guitarist", "frame": "encore_cheer", "t": 0.0, "seconds": 1.9},
            {"sprite": "char_yellow_drummer", "frame": "encore_cheer", "t": 0.0, "seconds": 1.9},
            {"shake": {"t": 0.08, "seconds": 0.42, "amp": 7.6, "freq": 28.0}},
            {"sound": "sfx_jackpot", "t": 0.0},
            _hud(
                2.03, "STANDING OVATION!", "+{points}!", "{station}", "OVATION!",
                "yellow", 2.0, "burst", 2.2,
                board_mode="full_board_takeover", transition="iris_burst",
                strip_title="STANDING OVATION", strip_subtitle="+{points}!",
                replaces_score=True, board_fx="fx_jackpot_ring", board_anim="encore_chant_crowd",
            ),
        ],
    ))
    reg_msg("bonus:standing_ovation", "STANDING OVATION!", "+{points}!", 2.03, 8, "yellow")

    shows.append(_show(
        "encore_expired", "mode:encore_expired", 1.15, 5, music="music_main",
        tracks=[
            {"gi": [[0.0, 0.72, "purple"], [0.50, 0.36, "purple"], [1.15, 0.48]], "easing": "easeOutCubic"},
            {"lamps": "group:shot_arrows", "order": "top_down", "t": 0.0, "step": 0.05, "hold": 0.22, "fadeOut": 0.22, "color": "purple"},
            {"music": "music_main", "t": 0.0},
            {"sound": "sfx_soundboard_scoop", "t": 0.0},
            _hud(
                1.15, "ENCORE TIMER END", "PLAY OUT LAST BALL", "LAST BALL", "PLAY ON!",
                "purple", 1.2, "fade", 1.2,
                board_mode="strip_banner", transition="fade",
                strip_title="ENCORE TIMER END", strip_subtitle="PLAY OUT BALL",
                replaces_score=True, replaces_score_sec=1.15,
            ),
        ],
    ))
    reg_msg("mode:encore_expired", "ENCORE TIMER END", "PLAY OUT LAST BALL", 1.15, 5, "purple")

    # =========================================================================
    # I. EVERY INTERACTIVE PLAYFIELD HARDWARE SWITCH (LIVELY CONCERT FLASHES!)
    # =========================================================================
    # Flippers (Tier 2 — micro feedback, unique 0.13 s length)
    for side, fid, snd in [("left", "flip_left", "sfx_flip_left"), ("right", "flip_right", "sfx_flip_right")]:
        shows.append(_show(
            f"flip_{side}", f"flip:{side}", 0.13, 2,
            tracks=[
                {"sprite": fid, "frame": f"main_{side}_flash", "t": 0.0, "seconds": 0.09},
                {"sound": snd, "t": 0.0},
            ],
        ))

    # 3-Drum Crescent Pop Bumpers (Tier 3 — crisp local stage punch!)
    for bid, col, cx, cy, fl, snd in [
        ("bumper_drum_snare",  "red",    424, 404, "flasher_vuk_right", "sfx_drum_snare"),
        ("bumper_drum_tom_l",  "blue",   396, 452, "flasher_scoop_r",   "sfx_drum_tom"),
        ("bumper_drum_cymbal", "yellow", 426, 492, "flasher_scoop_r",   "sfx_drum_cymbal"),
    ]:
        shows.append(_show(
            f"hit_{bid}", f"hit:{bid}", 0.42, 3,
            tracks=[
                {"gi": [[0.0, 0.40], [0.06, 0.62, col], [0.42, 0.40]], "easing": "easeOutCubic"},
                {"sprite": bid, "frame": f"{col}_hit", "t": 0.0, "seconds": 0.14},
                {"sprite": "char_yellow_drummer", "frame": "encore_cheer", "t": 0.0, "seconds": 0.40},
                {"flashers": [fl], "order": "simultaneous", "t": 0.0, "hold": 0.08, "fadeOut": 0.16, "color": col, "intensity": 0.88, "bloomRadius": 90.0},
                {"fx": "fx_spark_1", "at": [cx, cy], "t": 0.0, "seconds": 0.24, "color": col, "scale": [0.7, 1.35]},
                {"shake": {"t": 0.0, "seconds": 0.12, "amp": 2.4, "freq": 30.0}},
                {"sound": snd, "t": 0.0},
            ],
        ))

    # Single Right Crimson Speaker Slingshot (Tier 3)
    shows.append(_show(
        "hit_sling_amp_right", "hit:sling_amp_right", 0.36, 3,
        tracks=[
            {"gi": [[0.0, 0.40], [0.05, 0.60, "red"], [0.36, 0.40]], "easing": "easeOutCubic"},
            {"sprite": "sling_amp_right", "frame": "right_kick", "t": 0.0, "seconds": 0.12},
            {"flashers": ["flasher_sling_r"], "order": "simultaneous", "t": 0.0, "hold": 0.08, "fadeOut": 0.16, "color": "red", "intensity": 0.86, "bloomRadius": 88.0},
            {"fx": "fx_spark_1", "at": [367, 771], "t": 0.0, "seconds": 0.20, "color": "red", "scale": [0.7, 1.25]},
            {"sound": "sfx_slingshot", "t": 0.0},
        ],
    ))

    # Exposed Lower-Left R-O-K Drop Targets (Tier 4)
    for did, x, y in [("drop_rok_r", 111.5, 576), ("drop_rok_o", 115.5, 602), ("drop_rok_k", 119.5, 628)]:
        shows.append(_show(
            f"hit_{did}", f"hit:{did}", 0.48, 4,
            tracks=[
                {"gi": [[0.0, 0.40], [0.06, 0.64, "red"], [0.48, 0.40]], "easing": "easeOutCubic"},
                {"sprite": did, "frame": "hit", "t": 0.0, "seconds": 0.10},
                {"sprite": did, "frame": "down", "t": 0.10, "seconds": 0.36},
                {"lamps": [f"lamp_{did}", "lamp_shot_rok_bank_arrow"], "order": "simultaneous", "t": 0.0, "hold": 0.20, "fadeOut": 0.18, "color": "red"},
                {"flashers": ["flasher_solo_left"], "order": "simultaneous", "t": 0.0, "hold": 0.10, "fadeOut": 0.16, "color": "red", "intensity": 0.88, "bloomRadius": 92.0},
                {"fx": "fx_spark_2", "at": [x, y], "t": 0.0, "seconds": 0.24, "color": "red", "scale": [0.6, 1.25]},
                {"sound": "sfx_drop_jam_rok", "t": 0.0},
            ],
        ))

    # 8 Standup Targets (A-M-P, 3-Stage Solo, DJ Speakers — Tier 4)
    for tid, col, x, y, fl in [
        ("target_amp_a",       "yellow", 126, 252, "flasher_amp_left"),
        ("target_amp_m",       "yellow", 114, 282, "flasher_amp_left"),
        ("target_amp_p",       "yellow", 102, 312, "flasher_amp_left"),
        ("target_solo_1",      "blue",   114, 418, "flasher_solo_left"),
        ("target_solo_2",      "blue",   119, 448, "flasher_solo_left"),
        ("target_solo_3",      "blue",   124, 478, "flasher_solo_left"),
        ("target_speaker_hi",  "purple", 394, 548, "flasher_scoop_r"),
        ("target_speaker_sub", "purple", 414, 576, "flasher_scoop_r"),
    ]:
        shows.append(_show(
            f"hit_{tid}", f"hit:{tid}", 0.44, 4,
            tracks=[
                {"gi": [[0.0, 0.40], [0.06, 0.62, col], [0.44, 0.40]], "easing": "easeOutCubic"},
                {"sprite": tid, "frame": "hit_flash", "t": 0.0, "seconds": 0.14},
                {"lamps": [f"lamp_{tid}"], "order": "simultaneous", "t": 0.0, "hold": 0.20, "fadeOut": 0.18, "color": col},
                {"flashers": [fl], "order": "simultaneous", "t": 0.0, "hold": 0.10, "fadeOut": 0.16, "color": col, "intensity": 0.88, "bloomRadius": 90.0},
                {"fx": "fx_spark_1", "at": [x, y], "t": 0.0, "seconds": 0.22, "color": col, "scale": [0.6, 1.2]},
                {"sound": "sfx_amp_standup", "t": 0.0},
            ],
        ))

    # 9 Rollovers (Tier 3)
    for rid, lid, col, x, y in [
        ("roll_amp_skill_1",  "lamp_roll_amp_skill_1",  "yellow", 356, 74),
        ("roll_amp_skill_2",  "lamp_roll_amp_skill_2",  "yellow", 416, 62),
        ("roll_amp_skill_3",  "lamp_roll_amp_skill_3",  "yellow", 472, 82),
        ("roll_stage_1",      "lamp_roll_stage_1",      "blue",   216, 424),
        ("roll_stage_2",      "lamp_roll_stage_2",      "blue",   286, 408),
        ("roll_stage_3",      "lamp_roll_stage_3",      "blue",   340, 514),
        ("roll_left_outlane", "lamp_roll_left_outlane", "red",     64, 790),
        ("roll_left_inlane",  "lamp_roll_left_inlane",  "blue",   108, 838),
        ("roll_right_inlane", "lamp_roll_right_inlane", "blue",   416, 846),
    ]:
        shows.append(_show(
            f"enter_{rid}", f"enter:{rid}", 0.34, 3,
            tracks=[
                {"sprite": rid, "frame": "pressed", "t": 0.0, "seconds": 0.14},
                {"lamps": [lid], "order": "simultaneous", "t": 0.0, "hold": 0.16, "fadeOut": 0.14, "color": col},
                {"fx": "fx_ripple", "at": [x, y], "t": 0.0, "seconds": 0.24, "color": col, "scale": [0.4, 1.0]},
                {"sound": "sfx_rollover_amp", "t": 0.0},
            ],
        ))

    # Gate Plunger Exit (Tier 3)
    shows.append(_show(
        "gate_plunger_exit_pass", "gate_plunger_exit", 0.28, 3,
        tracks=[
            {"lamps": ["lamp_plunger_pip_4"], "order": "simultaneous", "t": 0.0, "hold": 0.12, "fadeOut": 0.12, "color": "yellow"},
            {"sound": "sfx_rollover_amp", "t": 0.0},
        ],
    ))

    # 2 High-Speed Vinyl/Lightning Spinners (Tier 4 — BOTH enter & spin!)
    for spid, col, x, y, fl in [
        ("spinner_left_lightning", "cyan",   171, 386, "flasher_amp_left"),
        ("spinner_vinyl_record",   "purple", 370, 326, "flasher_vinyl_top"),
    ]:
        shows.append(_show(
            f"spin_{spid}", [f"enter:{spid}", f"spin:{spid}"], 0.50, 4,
            tracks=[
                {"gi": [[0.0, 0.48], [0.08, 0.78, col], [0.50, 0.48]], "easing": "easeOutCubic"},
                {"lamps": ["lamp_vinyl_boost"], "order": "simultaneous", "t": 0.0, "hold": 0.22, "fadeOut": 0.18, "color": col},
                {"flashers": [fl], "order": "simultaneous", "t": 0.0, "hold": 0.10, "fadeOut": 0.18, "color": col, "intensity": 0.90, "bloomRadius": 112.0},
                {"toy": "toy_vinyl_turntable", "rpm": [[0.0, 62.0], [0.50, 28.0]], "easing": "easeOutCubic"},
                {"fx": "fx_spark_1", "at": [x, y], "t": 0.0, "seconds": 0.22, "color": col, "scale": [0.6, 1.2]},
                {"sound": "sfx_spinner_vinyl", "t": 0.0},
            ],
        ))

    # Captive Crystal Guitar Pick (Tier 4)
    shows.append(_show(
        "hit_captive_guitar_pick", "hit:captive_guitar_pick", 0.56, 4,
        tracks=[
            {"gi": [[0.0, 0.48], [0.08, 0.88, "cyan"], [0.56, 0.48]], "easing": "easeOutCubic"},
            {"sprite": "captive_guitar_pick", "frame": "hit_flare", "t": 0.0, "seconds": 0.22},
            {"lamps": ["lamp_captive_boost", "group:shot_arrows"], "order": "radial", "origin": [212, 354], "t": 0.0, "step": 0.03, "hold": 0.22, "fadeOut": 0.18, "color": "cyan"},
            {"flashers": ["flasher_kaiju_top", "flasher_amp_left"], "order": "simultaneous", "t": 0.0, "hold": 0.14, "fadeOut": 0.22, "color": "cyan", "intensity": 0.96, "bloomRadius": 122.0},
            {"fx": "fx_spark_3", "at": [212, 354], "t": 0.0, "seconds": 0.30, "color": "cyan", "scale": [0.7, 1.45]},
            {"shake": {"t": 0.0, "seconds": 0.16, "amp": 3.4, "freq": 28.0}},
            {"sound": "sfx_captive_pick", "t": 0.0},
        ],
    ))

    # Rising Pyro Stage Rig Hit & Sink (Tier 4 / Tier 5)
    shows.append(_show(
        "hit_rising_pyro_riser", "hit:rising_pyro_riser", 0.62, 4, demo_rising="pyro_up_hit",
        tracks=[
            {"gi": [[0.0, 0.52], [0.06, 0.96, "yellow"], [0.62, 0.52]], "easing": "easeOutCubic"},
            {"rising": "rising_pyro_riser", "sequence": [{"t": 0.0, "state": "pyro_up_hit"}, {"t": 0.26, "state": "pyro_up_idle"}]},
            {"lamps": ["group:stage_lights", "group:shot_arrows"], "order": "radial", "origin": [182, 524], "t": 0.0, "step": 0.025, "hold": 0.26, "fadeOut": 0.20, "color": "yellow"},
            {"flashers": ["flasher_solo_left", "flasher_amp_left", "flasher_eq_crown"], "order": "simultaneous", "t": 0.0, "hold": 0.16, "fadeOut": 0.26, "color": "yellow", "intensity": 1.0, "bloomRadius": 134.0},
            {"fx": "fx_spark_3", "at": [182, 524], "t": 0.0, "seconds": 0.34, "color": "yellow", "scale": [0.7, 1.6]},
            {"shake": {"t": 0.0, "seconds": 0.22, "amp": 5.2, "freq": 28.0}},
            {"sound": "sfx_pyro_riser_hit", "t": 0.0},
        ],
    ))

    shows.append(_show(
        "sunk_rising_pyro_riser", "sunk:rising_pyro_riser", 0.58, 5, demo_rising="hatch_closed",
        tracks=[
            {"rising": "rising_pyro_riser", "sequence": [{"t": 0.0, "state": "pyro_emerging"}, {"t": 0.28, "state": "hatch_closed"}]},
            {"lamps": "group:stage_lights", "order": "simultaneous", "t": 0.0, "hold": 0.18, "fadeOut": 0.22, "color": "blue"},
            {"sound": "sfx_pyro_riser_lower", "t": 0.0},
        ],
    ))

    # Kickback Amp Feedback Bounce (Tier 6!)
    shows.append(_show(
        "enter_kickback_amp_left", "enter:kickback_amp_left", 0.90, 6,
        tracks=[
            {"gi": [[0.0, 0.36, "yellow"], [0.10, 0.96, "yellow"], [0.90, 0.48]], "easing": "easeOutCubic"},
            {"sprite": "kickback_amp_left", "frame": "kickback_fire", "t": 0.0, "seconds": 0.24},
            {"lamps": ["lamp_kickback_ready", "lamp_roll_left_outlane", "group:bank_rok"], "order": "bottom_up", "t": 0.0, "step": 0.04, "hold": 0.26, "fadeOut": 0.22, "color": "yellow"},
            {"flashers": ["flasher_solo_left", "flasher_amp_left", "flasher_eq_crown"], "order": "simultaneous", "t": 0.02, "hold": 0.20, "fadeOut": 0.26, "color": "yellow", "intensity": 1.0, "bloomRadius": 134.0},
            {"fx": "fx_spark_3", "at": [64, 840], "t": 0.0, "seconds": 0.34, "color": "yellow", "scale": [0.7, 1.5]},
            {"shake": {"t": 0.0, "seconds": 0.22, "amp": 4.8, "freq": 28.0}},
            {"sound": "sfx_kickback_amp", "t": 0.0},
            _hud(
                0.90, "AMP KICKBACK!", "FEEDBACK RESCUE!", "SAVED!", "KICKBACK!",
                "yellow", 2.0, "burst", 2.2,
                board_mode="strip_banner", transition="zoom_slam",
                strip_title="AMP KICKBACK!", strip_subtitle="RESCUE!",
                replaces_score=True, replaces_score_sec=0.90,
            ),
        ],
    ))

    # 3 Holes (Kaiju Mouth, Stage VUK, Soundboard Scoop — Tier 4)
    shows.append(_show(
        "enter_hole_kaiju_mouth", "enter:hole_kaiju_mouth", 0.85, 4,
        tracks=[
            {"gi": [[0.0, 0.42, "red"], [0.14, 0.92, "red"], [0.85, 0.48]], "easing": "easeOutCubic"},
            {"lamps": ["lamp_kaiju_open", "lamp_shot_kaiju_mouth_arrow", "group:kaiju_charge"], "order": "bottom_up", "t": 0.0, "step": 0.05, "hold": 0.32, "fadeOut": 0.24, "color": "red"},
            {"flashers": ["flasher_kaiju_top", "flasher_roof_left", "flasher_vinyl_top"], "order": "simultaneous", "t": 0.06, "hold": 0.20, "fadeOut": 0.26, "color": "red", "intensity": 0.98, "bloomRadius": 132.0},
            {"fx": "fx_jackpot_ring", "at": [264, 224], "t": 0.04, "seconds": 0.50, "color": "red", "scale": [0.4, 1.9]},
            {"shake": {"t": 0.06, "seconds": 0.20, "amp": 4.2, "freq": 26.0}},
            {"sound": "sfx_kaiju_lock", "t": 0.0},
            {"sound": "sfx_hole_out", "t": 0.62},
        ],
    ))

    shows.append(_show(
        "enter_hole_stage_vuk", "enter:hole_stage_vuk", 0.62, 4,
        tracks=[
            {"gi": [[0.0, 0.48], [0.10, 0.86, "purple"], [0.62, 0.48]], "easing": "easeOutCubic"},
            {"lamps": ["lamp_vinyl_boost"], "order": "simultaneous", "t": 0.0, "hold": 0.24, "fadeOut": 0.20, "color": "purple"},
            {"flashers": ["flasher_vuk_right", "flasher_vinyl_top"], "order": "simultaneous", "t": 0.04, "hold": 0.16, "fadeOut": 0.22, "color": "purple", "intensity": 0.94, "bloomRadius": 122.0},
            {"fx": "fx_spark_2", "at": [422, 304], "t": 0.0, "seconds": 0.28, "color": "purple", "scale": [0.6, 1.3]},
            {"sound": "sfx_stage_vuk", "t": 0.0},
            {"sound": "sfx_hole_out", "t": 0.30},
        ],
    ))

    shows.append(_show(
        "enter_hole_soundboard_scoop", "enter:hole_soundboard_scoop", 0.88, 4,
        tracks=[
            {"gi": [[0.0, 0.44], [0.14, 0.88, "purple"], [0.88, 0.48]], "easing": "easeOutCubic"},
            {"lamps": ["lamp_shot_soundboard_arrow", "lamp_shot_soundboard_pip_1", "lamp_shot_soundboard_pip_2"], "order": "bottom_up", "t": 0.0, "step": 0.05, "hold": 0.30, "fadeOut": 0.22, "color": "purple"},
            {"flashers": ["flasher_scoop_r", "flasher_eq_crown"], "order": "simultaneous", "t": 0.06, "hold": 0.18, "fadeOut": 0.24, "color": "purple", "intensity": 0.94, "bloomRadius": 124.0},
            {"fx": "fx_ripple", "at": [424, 628], "t": 0.04, "seconds": 0.44, "color": "purple", "scale": [0.4, 1.6]},
            {"sound": "sfx_soundboard_scoop", "t": 0.0},
            {"sound": "sfx_hole_out", "t": 0.72},
        ],
    ))

    # 2 Overhead X-Crossover Ramps & 2 Return Wireform Rails (Tier 4 — separate shows, zero TWICE!)
    shows.append(_show(
        "rail_ramp_guitar_fretboard", "rail:ramp_guitar_fretboard", 1.15, 4,
        tracks=[
            {"gi": [[0.0, 0.48], [0.16, 0.92, "cyan"], [0.80, 0.76, "blue"], [1.15, 0.48]], "easing": "easeOutCubic"},
            {"lamps": ["lamp_shot_guitar_ramp_arrow", "lamp_shot_guitar_ramp_pip_1", "lamp_shot_guitar_ramp_pip_2", "group:shot_arrows"], "order": "right_left", "t": 0.0, "step": 0.05, "hold": 0.38, "fadeOut": 0.24, "color": "cyan"},
            {"flashers": ["flasher_vinyl_top", "flasher_kaiju_top", "flasher_roof_left"], "order": "right_left", "t": 0.04, "step": 0.16, "hold": 0.18, "fadeOut": 0.24, "color": "cyan", "intensity": 0.98, "bloomRadius": 134.0},
            {"sprite": "char_blue_guitarist", "frame": "encore_cheer", "t": 0.0, "seconds": 1.10},
            {"fx": "fx_comet_trail", "at": [264, 126], "t": 0.12, "seconds": 0.44, "color": "cyan", "scale": [0.8, 1.5]},
            {"sound": "sfx_ramp_guitar", "t": 0.0},
        ],
    ))

    shows.append(_show(
        "rail_truss_left_feed", "rail:rail_truss_left", 0.56, 4,
        tracks=[
            {"lamps": ["lamp_roll_left_inlane"], "order": "simultaneous", "t": 0.0, "hold": 0.26, "fadeOut": 0.20, "color": "blue"},
            {"flashers": ["flasher_amp_left"], "order": "simultaneous", "t": 0.04, "hold": 0.14, "fadeOut": 0.20, "color": "blue", "intensity": 0.88, "bloomRadius": 112.0},
            {"sound": "sfx_truss_rail_left", "t": 0.0},
        ],
    ))

    shows.append(_show(
        "rail_ramp_crowd_surf", "rail:ramp_crowd_surf", 1.15, 4,
        tracks=[
            {"gi": [[0.0, 0.48], [0.16, 0.92, "magenta"], [0.80, 0.76, "red"], [1.15, 0.48]], "easing": "easeOutCubic"},
            {"lamps": ["lamp_shot_crowd_ramp_arrow", "lamp_shot_crowd_ramp_pip_1", "lamp_shot_crowd_ramp_pip_2", "group:shot_arrows"], "order": "left_to_right", "t": 0.0, "step": 0.05, "hold": 0.38, "fadeOut": 0.24, "color": "magenta"},
            {"flashers": ["flasher_roof_left", "flasher_kaiju_top", "flasher_vinyl_top"], "order": "left_to_right", "t": 0.04, "step": 0.16, "hold": 0.18, "fadeOut": 0.24, "color": "magenta", "intensity": 0.98, "bloomRadius": 134.0},
            {"toy": "toy_vinyl_turntable", "rpm": [[0.0, 52.0], [1.15, 24.0]], "easing": "easeOutCubic"},
            {"fx": "fx_comet_trail", "at": [260, 162], "t": 0.12, "seconds": 0.44, "color": "magenta", "scale": [0.8, 1.5]},
            {"sound": "sfx_ramp_crowd_surf", "t": 0.0},
        ],
    ))

    shows.append(_show(
        "rail_truss_right_feed", "rail:rail_truss_right", 0.56, 4,
        tracks=[
            {"lamps": ["lamp_roll_right_inlane"], "order": "simultaneous", "t": 0.0, "hold": 0.26, "fadeOut": 0.20, "color": "blue"},
            {"flashers": ["flasher_vuk_right"], "order": "simultaneous", "t": 0.04, "hold": 0.14, "fadeOut": 0.20, "color": "purple", "intensity": 0.88, "bloomRadius": 112.0},
            {"sound": "sfx_truss_rail_right", "t": 0.0},
        ],
    ))

    # Validate zero duplicate show IDs and zero playfield popups!
    seen_ids = set()
    for s in shows:
        assert s["id"] not in seen_ids, f"Duplicate show id: {s['id']}"
        seen_ids.add(s["id"])
        for tr in s["tracks"]:
            assert "popup" not in tr, f"Forbidden playfield popup in show {s['id']}"
    return shows, messages
