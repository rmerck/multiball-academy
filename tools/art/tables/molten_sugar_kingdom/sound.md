# Molten Sugar Kingdom — Soundtrack, Audio & SFX Design (v2)

Original high-energy **volcanic industrial-candy foundry** audio palette — completely distinct from Abyss Carnival's aquatic calliope: driving hammered-copper anvil percussion, bubbling molten-caramel analog basslines, sparkling glass rock-candy marimba/celesta arpeggios, sizzling steam hiss, and heroic brass fanfares. All WAVs are 48 kHz 16-bit stereo with equal-power crossfaded loop seams (`< 0.3 dB` seam step).

## 1. Original Music Loops (`lyria-4`, 48 kHz 16-bit Stereo WAV, Seamless Crossfade)
1. **`audio/music_main_loop.wav` (132 BPM, A Phrygian Dominant / Harmonic Minor):** Swaggering industrial candy-foundry groove — crunchy hammered-copper anvil syncopation, warm distorted funky synth bass, mischievous crystalline glockenspiel/marimba melody, crisp steam-valve hi-hats, and exuberant brass hits.
2. **`audio/music_multiball.wav` (154 BPM, C Minor -> D Minor):** Explosive volcanic eruption frenzy — thunderous taiko/anvil double-time drums, blistering bubbling acid-caramel synth leads, swirling peppermint organ riffs, and triumphant horn stabs.
3. **`audio/music_wizard_mode.wav` (166 BPM, E Minor -> G Major):** Colossal heroic boss-finale — roaring brass & orchestral rock-foundry percussion, soaring crystal bell arpeggios, shimmering volcanic tremors, and euphoric victory cadence.

## 2. Synthesized Sound Effects (`make_audio.py`, 48 kHz 16-bit Stereo WAV)
All 34 SFX files map 1:1 to every Molten Sugar Kingdom v2 hardware & rule ID in `audio/audio.json`:
- `sfx_bumper_candy.wav`: Crisp crystalline rock-candy crunch + warm copper-kettle pop (`bumper_lava_orange`, `bumper_berry_pink`, `bumper_mint_turq`, `bumper_lemon_rogue`, `bumper_lower_kicker`).
- `sfx_spinner_peppermint.wav`: Bright glassy peppermint-disc whiz click (`spinner_peppermint_gorge`).
- `sfx_ramp_licorice.wav`: Rising spiral candy-whistle glissando + sweet crystalline shimmer (`ramp_licorice_spiral`, `rail_caramel_cross`).
- `sfx_ramp_cauldron_jump.wav`: Whooshing upward lava jet launch + heavy liquid caramel splash (`ramp_cauldron_jump`).
- `sfx_cauldron_lock.wav`: Deep bubbling lava boil + triumphant triple-bell foundry lock chime (`hole_cauldron_lock`).
- `sfx_golem_bash.wav`: Heavy crystalline boulder crack + electric turquoise sugar-arc zap (`toy_sugar_golem`).
- `sfx_golem_crown_pop.wav`: Metallic gold crown clatter + sparkling harmonic explosion (`toy_sugar_golem.crown`).
- `sfx_melt_drop.wav`: Crisp sizzling drop-plate clank + rising heat-step tone (`drop_melt_m/e/l/t`, `drop_fud_f/u/d`).
- `sfx_bake_standup.wav`: Crunchy chocolate-vault knock + mischievous imp chime (`target_bake_b/a/k/e`, `target_caldera_1/2`).
- `sfx_chocolate_vuk.wav`: Pressurized steam-piston thump + upward cocoa-chute pop (`hole_chocolate_vuk`).
- `sfx_foundry_scoop.wav`: Swirling peppermint gear wind-up + warm bell award (`hole_foundry_scoop`).
- `sfx_captive_cube.wav`: Solid faceted-crystal clack + rising boiler-pressure pitch (`captive_sugar_cube`).
- `sfx_peppermint_gear.wav`: Crisp clockwork copper ratchet spin (`toy_peppermint_gear`).
- `sfx_lava_diverter.wav`: Heavy iron-gate clang + brief steam hiss (`diverter_lava_gate`, `gate_plunger_left`).
- `sfx_upper_flipper.wav`: Tight snappy dual-solenoid foundry thwack (`flip_left_wing`, `flip_mid_right`).
- `sfx_kickback_magma.wav`: Explosive volcanic cannon blast + rising lava roar (`kickback_lava_left`, `post_magma_save`).
- `sfx_rollover_hot.wav`: Bright sizzling sugar-sparkle chime (`roll_hot_*`, `roll_skill_*`, `roll_left_wing_feed`, `roll_left_escape`, `roll_right_funnel`, `roll_right_outlane`).
- `sfx_skill_shot.wav`, `sfx_combo_chime.wav`, `sfx_mode_complete.wav`: Skill shot volcanic fanfare, wing/flow combo accent, mode completion & `H-O-T` multiplier advance chime.
- `sfx_lava_anvil_rise.wav`, `sfx_lava_anvil_hit.wav`, `sfx_lava_anvil_lower.wav`: Rising upper-caldera volcanic anvil rumble, heavy copper anvil clang, and hydraulic hatch cool-down lock.
- `sfx_flip_left.wav`, `sfx_flip_right.wav`, `sfx_launch.wav`, `sfx_hole_out.wav`, `sfx_nudge.wav`, `sfx_tilt.wav`, `sfx_ball_saved.wav`, `sfx_extra_ball.wav`: Full foundry-custom core pinball sound set.
- `sfx_jackpot.wav`, `sfx_drain.wav`, `sfx_game_over.wav`: Heroic foundry fanfare, cooling-lava hiss descend, and playful steam-vent shutdown cadence.
