# Abyss Carnival — Sound & Music Specification (v5)

All audio assets in `tools/art/tables/abyss_carnival/audio/` are delivered as **48 kHz 16-bit stereo WAV** files with loop-seam equal-power crossfading (`< 0.3 dB` seam step) and exact trigger bindings in [`audio/audio.json`](audio/audio.json). Priority order: **0 ms mechanical/switch SFX > callout/fanfare cues > layered music**.

---

## 1. Original Dynamic Music Loops (`lyria-4`, 48 kHz Stereo WAV, Seamless Crossfade)
1. **`music_main_loop.wav` (136 BPM, D Dorian, 4/4):** Bouncy underwater calliope, shimmering marimba/celesta arpeggios, crisp arcade bassline, and punchy drums driving base midway flow.
2. **`music_multiball.wav` (152 BPM, E Minor, 4/4):** Urgent double-time synth bass, fairground brass stabs, sparkling neon arpeggios, and driving snares for **Maw Multiball**, **Ferris Multiball**, and **Ringmaster Showdown**.
3. **`music_wizard_mode.wav` (162 BPM, F# Minor -> A Major, 4/4):** Explosive grand finale brass fanfares, relentless arcade percussion, and cascading crystal lead lines for **Grand Abyssal Carnival Finale**.

---

## 2. Synchronized Sound Effects (`audio/sfx_*.wav` — Every Layout & Rule Event Covered!)

| File | Trigger Element / Event (`layout.json` / `design.md`) | Sonic Character |
|---|---|---|
| `sfx_bumper_jelly.wav` | `bumper_jelly_cyan`, `bumper_jelly_magenta`, `bumper_jelly_lime`, `bumper_jelly_uv` | Punchy resonant sub-thump + watery electric harmonic chirp (`150 ms`). |
| `sfx_slingshot.wav` | `sling_left`, `sling_right` | Crisp mechanical solenoid snap + elastic neon whip (`130 ms`). |
| `sfx_upper_flipper.wav` | `flip_upper_left` actuation / cross-shot hit | High-tension brass-coil snick + bright cyan shimmer (`110 ms`). |
| `sfx_spinner_starfish.wav` | `spinner_starfish`, `spinner_ferris_orbit` per half-revolution | Crisp pitch-rising crystalline tick (`60 ms`). |
| `sfx_kraken_spire_rise.wav` | `rising_kraken_spire:rise` | Submarine hydraulic iris unlatch + rising brass klaxon & bioluminescent chord (`720 ms`). |
| `sfx_kraken_spire_hit.wav` | `rising_kraken_spire:hit` | Deep resonant brass submarine bell clang + electric cyan voltage burst (`220 ms`). |
| `sfx_kraken_spire_lower.wav` | `rising_kraken_spire:lower` | Pneumatic hatch depressurization slide + sealed brass lock (`440 ms`). |
| `sfx_ramp_abyss.wav` | `ramp_abyss_drop`, `rail_abyss_return` | Rising aqua-crystal arpeggio whoosh + wireform clatter (`640 ms`). |
| `sfx_ramp_coaster.wav` | `ramp_tidal_coaster`, `rail_coaster_return` | Exhilarating carnival rollercoaster chord glissando + neon bell ping (`720 ms`). |
| `sfx_jaw_drop.wav` | `drop_jaw_j`, `drop_jaw_a`, `drop_jaw_w` | Sharp heavy drop-target clack + rising acid-lime synth stab (`190 ms`). |
| `sfx_ride_standup.wav` | `target_ride_r/i/d/e`, `target_booth_left/right`, `target_ferris_1/2` | Bright metallic carnival chime hit (`160 ms`). |
| `sfx_captive_prism.wav` | `captive_prism` impact | Sparkling crystalline diamond shatter chord + voltage hum (`320 ms`). |
| `sfx_ticket_booth.wav` | `hole_ticket_booth`, `toy_ticket_booth` | Vintage mechanical carnival ticket punch + festive calliope triad (`520 ms`). |
| `sfx_ferris_diverter.wav` | `diverter_ferris`, `toy_ferris_wheel`, `loop_ferris` | Pneumatic brass latch clunk + ascending carousel bell (`330 ms`). |
| `sfx_geyser_vuk.wav` | `hole_geyser_vuk` upward launch onto `flip_upper_left` | Pressurized hydro-cannon thoomp + sparkling rising rush (`380 ms`). |
| `sfx_maw_jaw_open.wav` | `toy_anglerfish` jaw swinging open (`0° -> 42°`) | Deep brass hydraulic groan + dramatic neon power-up swell (`650 ms`). |
| `sfx_ball_lock.wav` | `hole_maw_lock` ball capture | Dramatic chomp-clack + resonant abyssal fanfare chord (`820 ms`). |
| `sfx_save_post_kickback.wav` | `post_reef_save`, `kickback_left` | Heavy solenoid clunk + urgent protective lime laser zap (`280 ms`). |
| `sfx_rollover_tick.wav` | `roll_tick_t..k`, `roll_skill_*`, lower lane rollovers, `gate_plunger_exit` | Clean tactile micro-switch ping (`90 ms`). |
| `sfx_skill_shot.wav` | `skill_shot` (Soft / Precision / Super Skill Shot award) | Sparkling ascending nautical harp flourish + bright carnival bell (`520 ms`). |
| `sfx_combo_chime.wav` | `combo` (Carnival Flow Combo steps 1–3) | Crisp rising harmonic brass-crystal dyad (`260 ms`). |
| `sfx_mode_complete.wav` | `mode_complete`, `multiplier_advance` | Triumphant calliope chord fanfare celebrating mode completion or `T-I-C-K` multiplier step (`680 ms`). |
| `sfx_flip_left.wav` / `sfx_flip_right.wav` | `flip_left`, `flip_right` | Crisp underwater brass-solenoid thwack + bright aqua ping (`90 ms`). |
| `sfx_launch.wav` | `launch` | Pressurized bathysphere torpedo spring-whirl launch (`360 ms`). |
| `sfx_hole_out.wav` | `holeOut` | Bubbling brass saucer eject pop + bright chime (`260 ms`). |
| `sfx_nudge.wav` / `sfx_tilt.wav` | `nudge`, `tilt` | Deep hollow submarine-hull thud / descending diving-bell warning horn (`140 / 800 ms`). |
| `sfx_ball_saved.wav` / `sfx_extra_ball.wav` | `ballSaved`, `extraBall` | Shimmering reef-rescue bell / radiant carnival calliope extra-ball fanfare (`500 / 1060 ms`). |
| `sfx_jackpot.wav` | `jackpot`, `super_jackpot`, `grand_midway_combo`, `char_octopus_ringmaster`, `rising_kraken_spire:super_bonus` | Full layered brass-and-crystal carnival explosion fanfare (`1100 ms`). |
| `sfx_drain.wav` | `ball_drain` | Descending chromatic calliope slide + hollow abyssal splash (`620 ms`). |
| `sfx_game_over.wav` | `game_over` | Theatrical minor carnival organ cadence fading into gentle ocean echo (`1400 ms`). |
