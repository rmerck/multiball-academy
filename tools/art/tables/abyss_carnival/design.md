# Abyss Carnival — Blank-Page Table & Ruleset Design (v5)

## 1. World, Theme & Aesthetic
- **Theme:** A sunken Victorian-neon deep-sea funfair glowing inside an abyssal ocean trench — bioluminescent jellyfish rides, a colossal brass-and-chrome Anglerfish archway ride (**The Maw**), a spinning **Sunken Ferris Wheel**, coral rollercoaster ramps, a neon **Carnival Ticket Booth**, and the grinning purple **Octopus Ringmaster** juggling glowing faceted diamond crystals and brass carnival bells.
- **Palette:** Electric Cyan (`#00F5FF`), Bio-Aqua (`#00FFD1`), Hot Reef Magenta (`#FF00B8`), Ultraviolet (`#8A2BFF`), Acid Lime (`#B8FF00`), Carnival Gold/Brass (`#FFB830`), Mirror Chrome (`#E8F7FF`), Deep Trench Cobalt (`#071A42` rolling lanes).
- **Ball Clarity Rule:** Zero spherical pearl props or silver ball-like unlit domes anywhere on the table, surrounds, title, backglass, or HUD frames — all unlit flasher domes are dark smoked obsidian-indigo brass bezels, and all decorative collectibles use angular faceted crystals, stars, brass tickets, scallop shells, and coral spires so the **blazing mirror-chrome silver steel pinball** (`22 u` diameter) is never confused with scenery.
- **Coordinate System:** **`640 x 960` table units (`2:3` maximized widebody proportion)**, origin top-left, `+y` down, ball diameter **`22.0` units**, minimum ball path clearance **`34.0` units**.
- **Exact Placement Contract:** Every movable or placed element (and every layer of an articulated toy) specifies `"placement": {"scale", "offset", "angle"}` (plus `"inset"` on slingshots and `"closed"`/`"open"` angles on jaws/diverters) and every flipper specifies measured `"baseRadius"` and `"tipRadius"` directly in `layout.json`. `build_export.py` reads the exact same values so previews and engine render identically. All **74 single-source lamps** sit directly over painted dark brass sockets in `background.png`/`background_lit.png` with **0% ramp or hatch occlusion**.

---

## 2. Playfield Architecture & Numbered Shot Map (3-Flipper Asymmetric Flow)

| # | Shot / Feature | Primary Flipper | Layout IDs | Feed / Flow Behavior |
|---|---|---|---|---|
| **1** | **Left Orbit** | Right Main (`flip_right`) or Floating Upper-Left (`flip_upper_left`) | `loop_left_orbit`, `roll_tick_t`, `roll_tick_i`, `roll_tick_c`, `roll_tick_k` | Open upper-left channel sweeping through `loop_left_orbit` along the inner curve of the coral arch into the top `T-I-C-K` rollover lanes and 4-bumper Bioluminescent Jellyfish Reef (while the outer `x=14..76` bypass channels full-blast skill shots smoothly onto `flip_upper_left`). |
| **2** | **Abyss Drop Ramp & Starfish Spinner** | Right Main (`flip_right`) or Floating Upper-Left (`flip_upper_left`) | `spinner_starfish`, `ramp_abyss_drop`, `rail_abyss_return` | Open mid-left approach ripping straight through the 6-frame spinning `spinner_starfish` into the translucent electric-cyan `ramp_abyss_drop`! Its twin-wire habitrail `rail_abyss_return` feeds directly into the **Left Combo Inlane (`roll_left_combo`)** onto `flip_left` for seamless flow combos! |
| **3** | **Captive Crystal Prism** | Right Main (`flip_right`) or Floating Upper-Left (`flip_upper_left`) | `captive_prism` | Hexagonal faceted neon diamond prism sliding inside its center-upper brass corridor. Bashing advances Playfield Bio-Surge Multipliers (`2X -> 3X -> 5X`, internal IDs `lamp_voltage_1..3`) and collects Hurry-Ups (`lamp_hurry_up_left`). |
| **4** | **The Maw (`J-A-W` Guard Bank & Lock Tunnel)** | Left Main (`flip_left`) or Floating Upper-Left (`flip_upper_left`) | `drop_jaw_j`, `drop_jaw_a`, `drop_jaw_w`, `toy_anglerfish`, `hole_maw_lock`, `hole_geyser_vuk` | Right-center centerpiece sealed cleanly in front by the 3 diagonal lime `J-A-W` drop targets — a ball **cannot** reach `hole_maw_lock` while all 3 `J-A-W` drops are up. Knocking down `J-A-W` swings `toy_anglerfish` jaw open **`0° -> 42°`** (`-22° -> -64°` world angle), opening `hole_maw_lock`. Every locked ball travels down the under-deck subway and ejects from **`hole_geyser_vuk`** directly onto `flip_upper_left` (virtual lock counter holds up to 3 locks and releases 3 balls at Maw Multiball start via `hole_geyser_vuk` + auto-plunge!). |
| **5** | **Tidal Coaster Ramp** | Left Main (`flip_left`) | `ramp_tidal_coaster`, `rail_coaster_return` | Signature hot-magenta rollercoaster ramp shot straight off `flip_left` (`+29°` sweet spot, fed immediately by `rail_abyss_return` -> `roll_left_combo`!). Loops high around the Sunken Ferris Wheel and returns via `rail_coaster_return` cleanly to `roll_right_inlane` onto `flip_right`! |
| **6** | **Sunken Ferris Wheel Loop, Diverter & Spinner** | Left Main (`flip_left`) / Orbit Feed | `toy_ferris_wheel`, `diverter_ferris`, `loop_ferris`, `spinner_ferris_orbit`, `target_ferris_1`, `target_ferris_2` | High-speed curved orbit passing `diverter_ferris`, `spinner_ferris_orbit`, and `loop_ferris` around the rotating Ferris Wheel. Shooting `loop_ferris` or bashing `target_ferris_1` / `target_ferris_2` lights the 4 Ferris Gondola Pod lamps (`lamp_ferris_pod_1..4`) and boosts wheel rotation (`6 -> 26 RPM`). |
| **7** | **Ticket Booth Scoop & Guard Standups** | Right Main (`flip_right`) | `hole_ticket_booth`, `toy_ticket_booth`, `target_booth_left`, `target_booth_right` | Mid-left saucer scoop flanked by two hittable standup targets. Launches qualified **Attraction Modes**, awards **Mystery Carnival Prizes**, and ejects cleanly back toward `flip_right`. |
| **8** | **Right `R-I-D-E` Standup Bank** | Left Main (`flip_left`) | `target_ride_r`, `target_ride_i`, `target_ride_d`, `target_ride_e` | 4-target standup bank along the open right side wall directly hittable from `flip_left`. Completing `R-I-D-E` awards **1 Ticket Step** (qualifying the next Attraction Mode at `hole_ticket_booth`), raises **`rising_kraken_spire`**, and lights **`kickback_left`**. |
| **9** | **Lower Asymmetric Lanes, Retractable Save Post & Kickback** | Automatic / Nudge | `roll_left_outlane`, `roll_left_combo`, `roll_left_safe`, `roll_right_inlane`, `roll_right_outlane`, `post_reef_save`, `kickback_left` | Dual left inlanes split fast combo returns (`roll_left_combo`) from controlled cradle feeds (`roll_left_safe`). `post_reef_save` (`[299, 844]`, above the flipper tips so balls deflect cleanly onto either flipper and never wedge) rises during Ball Saver & Mode Starts; `kickback_left` launches saved left-outlane balls upward back into play. |

---

## 3. Scoring, Modes, Multiballs & Rules (Stackable Modern Depth)

### Skill Shots (Right-Side Plunger Launch)
- **Soft Plunge (`roll_skill_soft` -> `lamp_roll_skill_soft`):** `250,000` pts + instant **Tidal Coaster 2X** lit for 10 s.
- **Precision Rollover (`roll_skill_mid` -> flashing `T-I-C-K` lane, `lamp_roll_skill_mid`):** `500,000` pts + `+1` Bonus Multiplier step.
- **Super Skill Shot (`roll_skill_blast` full-arch orbit into immediate `ramp_abyss_drop` or `ramp_tidal_coaster` within 5 s, `lamp_roll_skill_blast`):** `1,500,000` pts + instant 1st `J-A-W` Lock lit!

### Flow Combos & Playfield Bio-Surge (player-facing name: **BIO-SURGE**; internal code/event IDs retain `voltage:*` & `lamp_voltage_*`)
- **Carnival Flow Combos (`lamp_combo_1`, `lamp_combo_2`, `lamp_combo_3`):** Chaining distinct major shots (`ramp_abyss_drop`, `ramp_tidal_coaster`, `hole_maw_lock`, `loop_ferris`, `hole_ticket_booth`) within **5.0 seconds** climbs the 3-step Combo Meter (`200K -> 500K -> 1,000,000`, lighting `lamp_combo_1..3`).
- **GRAND MIDWAY COMBO (`2,500,000` pts):** Clean continuous 3-shot chain **`flip_right -> ramp_abyss_drop -> rail_abyss_return -> roll_left_combo -> flip_left -> ramp_tidal_coaster -> rail_coaster_return -> roll_right_inlane -> flip_right -> hole_ticket_booth` (or `hole_maw_lock`)**! Triggers `char_octopus_ringmaster` hat-tip cheer animation and `sfx_jackpot.wav`!
- **Playfield Bio-Surge (`captive_prism`, `lamp_voltage_1`, `lamp_voltage_2`, `lamp_voltage_3`):** Every 2 bash hits on the hexagonal Captive Prism climbs one Bio-Surge lamp (`lamp_voltage_1` = **2X** for 20 s -> `lamp_voltage_2` = **3X** for 20 s -> `lamp_voltage_3` = **5X** for 20 s; advancing resets the full 20 s timer, and bashing while at 5X adds +8 s up to 20 s max; expiring drops to 1X and fires `voltage:end`), stacking multiplicatively over Modes and Multiballs!
- **`J-A-W` Drop Bank Reset Rule:** `drop_jaw_j/a/w` stay DOWN while `hole_maw_lock` is open for a Lock or Super Jackpot. They pop back UP after Lock 1 and Lock 2 are captured so you drop `J-A-W` to open each lock; during Maw Multiball and Grand Abyssal Finale they stay DOWN so the Anglerfish Jaw stays open (`-64°`) for Super Jackpots, resetting UP once single-ball play resumes (or on a new ball if no lock is open).
- **Lower 5-Lane Rule (`roll_left_outlane`, `roll_left_combo`, `roll_left_safe`, `roll_right_inlane`, `roll_right_outlane`):** Flipper buttons rotate lit lower-lane lamps left/right (lane-change). Completing all 3 inlanes (`roll_left_combo`, `roll_left_safe`, `roll_right_inlane`) awards **Reef Surge (`+100,000` pts + 2X next shot for 8 s)** and resets the 3 inlanes; completing all 5 lower lanes awards **Trench Sweep (`+250,000` pts + `+1` Bonus X)** and resets all 5 lower-lane lamps.

### Rising Under-Table Obstacle: **THE RISING KRAKEN BELL-TOWER (`rising_kraken_spire`)**
- **Location:** Center boardwalk iris hatch (`opening`: `[299, 584]` radius `40 u`; active `solid`: radius `32 u`).
- **Hidden State (DOWN):** Circular riveted brass submarine iris hatch (`hatch_closed`) sits flush with the deck — balls roll right over it without collision. On the `ball_plane` spire layer, frame 0 (`spire_hidden`) is fully transparent so the spire is completely invisible when down; painted emergence growth is baked directly into the frames (`spire_hidden -> spire_emerging -> spire_up_idle -> spire_up_hit`) at constant scale (`0.80`) with zero runtime scale interpolation needed.
- **Raise Trigger & Score Thresholds:** Raises at **`1,500,000`, `4,500,000`, `7,500,000`, ...** (initial `1.5M`, repeating every `+3.0M` thereafter — any threshold crossed by the spire's own hit/super bonus does **not** re-trigger a new rise), OR at the start of Maw / Ferris / Showdown / Finale Multiball, OR upon completing **`R-I-D-E`**. Engine waits until no ball overlaps `opening`, opens the glowing iris hatch (`hatch_open_glow` + `sfx_kraken_spire_rise.wav`), and plays the painted emergence frames in `0.48 s`.
- **Re-Trigger While Already Up:** If another raise trigger fires while the spire is already UP, its `35 s` hold timer resets cleanly to `35 s` and the current bash hit count (toward the 6-hit Super Bonus) is **preserved**.
- **Active Scoring (UP), Timer Pause, Non-Stacking Bio-Surge & Ball-Drain Persistence:**
  - Live central high-rebound power bumper (`reboundImpulse = 620`) paying **`500,000` pts per slam** (`spire_up_hit` + `sfx_kraken_spire_hit.wav`).
  - Each direct spire hit activates a **`+1X` Bio-Surge for `10 s`** (non-stacking: repeated hits refresh the `10 s` timer rather than adding `+2X/+3X`).
  - Six direct slams detonate a **`5,000,000` KRAKEN BELL SUPER BONUS** (`sfx_jackpot.wav`) and submerge flush (`sfx_kraken_spire_lower.wav`); otherwise stays raised for `35 s`.
  - **Timer Pause:** The `35 s` hold timer pauses during **The Maw Multiball, Ferris Wheel Multiball, Octopus Ringmaster Showdown, and Grand Abyssal Carnival Finale** (add-a-ball extensions do not separately pause/re-trigger it).
  - **Ball-Drain Persistence:** If the ball drains while the spire is UP, both its raised state and current hit count carry over into the next ball (resetting only on a new game).
  - **Spire Ring Lamps (`"lamps"` list: `lamp_wizard_carnival` + the 6 `lamp_mode_*` outer compass diamonds):** While the spire is rising/UP, the 6 compass mode diamonds run a quick synchronized electric cyan-gold marquee chase (pulsing faster during the final `6 s` warning before retraction) and all 7 ring lamps strobe-flash together on every spire slam, returning seamlessly to their normal mode/wizard states once the spire lowers.

### 4-Bumper Bioluminescent Jellyfish Reef (`bumper_jelly_cyan`, `bumper_jelly_magenta`, `bumper_jelly_lime`, `bumper_jelly_uv`)
- Four high-rebound Jellyfish Pop Bumpers in an upper-center reef diamond (`25,000`/hit base; `125,000`/hit during Jellyfish Rave).

### Ticket Steps & Mystery Ladder (Explicit Definitions)
- **Ticket Steps:** Every completion of the 4-target **`R-I-D-E`** bank (`target_ride_r..e`) OR every 3 hits on `target_booth_left`/`target_booth_right` awards **1 Ticket Step** and immediately qualifies the next unplayed Attraction Mode at `hole_ticket_booth` (`lamp_mystery_lit` pulses when both Mode and Mystery are ready).
- **Mystery Carnival Prizes (awarded at `hole_ticket_booth` after completing `target_booth_left` + `target_booth_right`):** Deterministic 4-step escalating carnival prize ladder per game:
  - **Mystery Step 1:** `500,000` pts + Light `kickback_left` (`lamp_kickback_ready`).
  - **Mystery Step 2:** Instant `+2X` Bonus Multiplier + Raise `post_reef_save` for 15 s.
  - **Mystery Step 3:** `1,500,000` pts + Spot 1 `J-A-W` Lock (`lamp_lock_1..3`).
  - **Mystery Step 4:** Light **Extra Ball** (`lamp_extra_ball`) at `hole_ticket_booth` (or `2,500,000` pts if player already earned 2 Extra Balls).

### 6 Stackable Carnival Attraction Modes (Started at `hole_ticket_booth`, lit on outer ring `lamp_mode_*`)
All 6 modes can be **stacked** with any Multiball:
1. **Jellyfish Rave (`lamp_mode_jelly_rave`, 35 s):** All **4** Jellyfish Pop Bumpers (`bumper_jelly_cyan/magenta/lime/uv`) surge to `125,000`/hit; 18 bumper hits lights a `3,000,000` Super Rave finish on `ramp_abyss_drop`.
2. **Coral Coaster Rush (`lamp_mode_coral_rush`, 35 s):** Alternating `ramp_abyss_drop` and `ramp_tidal_coaster` escalates `750K -> 1.5M -> 2.5M -> 4.0M`; 4 ramps completes mode (`sfx_mode_complete.wav`).
3. **Ferris Wheel Frenzy (`lamp_mode_ferris_frenzy`, 40 s):** `diverter_ferris` locks active (`124°`); `toy_ferris_wheel` spins at `26 RPM`. Every pass through `loop_ferris` or hit on `target_ferris_1`/`target_ferris_2` lights a Ferris Pod (`lamp_ferris_pod_1..4`) for `600K` each; completing all 4 pods pays `3,500,000`.
4. **Prism Surge Hurry-Up (`lamp_mode_prism_surge`, 30 s):** Live countdown starts at `4,000,000` (`lamp_hurry_up_left` flashing, dropping `100K/s`, floor `500K`). Bashing `captive_prism` collects the current live value and resets the countdown **`+1.5M` above the PREVIOUS STARTING VALUE** (`4.0M -> 5.5M -> 7.0M`, up to 3 collections!).
5. **Ticket Blitz (`lamp_mode_ticket_blitz`, 35 s):** All 8 standups + `spinner_starfish` light ultraviolet; every spinner revolution pays `75,000` and each lit standup adds `+15,000` per spin for the rest of the mode!
6. **Abyssal Dive (`lamp_mode_abyss_dive`, 40 s):** GI dims 50% (`gi.png`). Shoot 4 flashing cyan shot arrows in sequence (`ramp_abyss_drop -> hole_maw_lock -> ramp_tidal_coaster -> loop_ferris`) for `5,000,000` depth completion bonus.

### 3 Tiered Multiballs
1. **THE MAW MULTIBALL (3-Ball Primary):** Knock down `drop_jaw_j/a/w` to swing `toy_anglerfish` jaw open **`0° -> 42°`** (`lamp_lock_1..3`). Shoot `hole_maw_lock` 3 times (each locked ball traverses the subway to `hole_geyser_vuk`, ejecting crisply onto `flip_upper_left`, while the virtual lock counter tracks locks 1–3; Lock 3 launches 3-ball Maw Multiball via `hole_geyser_vuk` + auto-plunger!). All 6 shot arrows pay **`1,500,000` Jackpots** (`+500K` each); 3 Jackpots lights **THE MAW SUPER JACKPOT (`5,000,000` x Voltage)** inside `hole_maw_lock` (`lamp_super_jackpot`)!
2. **FERRIS WHEEL CARNIVAL MULTIBALL (2-Ball / 3-Ball Add-A-Ball):** Light all **4** Ferris Gondola Pod lamps (`lamp_ferris_pod_1..4`) via `loop_ferris`, `spinner_ferris_orbit`, and `target_ferris_1`/`target_ferris_2`. Launches 2-ball multiball at `26 RPM`; shooting `ramp_tidal_coaster` awards **`2,000,000` Sky-Wheel Jackpots**, and completing `target_ferris_1` + `target_ferris_2` triggers a 1-time **Add-A-Ball** (3 balls active).
3. **OCTOPUS RINGMASTER SHOWDOWN (3-Ball Mini-Wizard):** Triggered after playing 3 Attraction Modes + 1 Multiball. `char_octopus_ringmaster` enters permanent cheer animation; all switches pay `2X`, `post_reef_save` rises for 20 s, and both ramps + `hole_ticket_booth` pay **`3,000,000` Showtime Jackpots**.

### Wizard Mode: **GRAND ABYSSAL CARNIVAL FINALE** *(supports 4-ball if engine cap expands; graceful 3-ball default)*
- **Qualification:** Play all 6 Attraction Modes (`lamp_mode_*`) + start both Maw Multiball and Ferris Multiball -> `lamp_wizard_carnival` blazes gold above the central hatch (`[299, 530]`). Shoot `hole_ticket_booth` to launch!
- **Rules (`60.0 s` Main Finale, `20.0 s` Unlimited Ball Save):** Every shot arrow blazes gold for `2,500,000` Jackpots; every 3 Jackpots opens The Maw for a **`10,000,000` Grand Carnival Super Jackpot**; 2 Super Jackpots triggers **Victory Laps** (`wizard:victory`), which **STOPS the `60.0 s` timer** and runs untimed (`5,000,000` per ramp) until a single ball remains (`ballsInPlay <= 1`, firing `wizard:end`).

### End-of-Ball Bonus, Lower Lanes, Kickback, Upper Flipper & Extra Balls
- **Bonus Multiplier (`lamp_mult_2x`, `lamp_mult_3x`, `lamp_mult_5x`, `lamp_mult_8x`, `lamp_mult_10x`):** Completing top `T-I-C-K` lanes (`roll_tick_t..k`, flipper lane-change supported) steps `2X -> 3X -> 5X -> 8X -> 10X` (`sfx_mode_complete.wav`).
- **Lower-Lane Combos (`lanes:reef_surge`, `lanes:trench_sweep`):** Flipper lane-change rotates the 5 lower-lane lamps. Lighting all 3 inlanes triggers **`lanes:reef_surge`** (`+100,000` pts + `2X` next shot for `8.0 s`, `sfx_voltage_up.wav`) and resets the 3 inlane lamps. Lighting all 5 lower lanes triggers **`lanes:trench_sweep`** (`+250,000` pts + `+1` Bonus X step, `sfx_mode_complete.wav`) and resets all 5 lower-lane lamps.
- **Kickback (`kickback_left`):** Starts lit on Ball 1 (`lamp_kickback_ready` solid); relit via `R-I-D-E` or Mystery Step 1, blinking `1.2 Hz` lime for **`4.0 s`** as the relit reminder before holding solid.
- **Upper Flipper Ready Lamp (`lamp_upper_flip_lit`):** Holds solid for **`3.5 s`** after `hole_geyser_vuk` feeds the upper flipper (or continuously while a live combo/mode/jackpot illuminates `ramp_abyss_drop`).
- **Shot Pips (`group:shot_pips`):** `pip_1` lights solid on `1+` hit in the current mode/ball OR whenever that lane is upgraded to `2X` (`ramp_tidal_coaster` during Soft Skill Shot `10.0 s` 2X, all 6 shot lanes with pips — `left_orbit`, `abyss_ramp`, `captive_prism`, `maw_lock`, `tidal_coaster`, `ferris_loop` — during Reef Surge `8.0 s` double-next-shot, Playfield Bio-Surge `>= 2X`, or Ringmaster Showdown `2X`). `pip_2` blinks (`1.2 Hz`) whenever the very next hit completes a live objective across the 6 pip lanes (`shot_maw_lock_pip_2` on Lock 3 / Super Jackpot; `shot_ferris_loop_pip_2` on Pod 4 / Ferris Frenzy final hit; `shot_abyss_ramp_pip_2` / `shot_tidal_coaster_pip_2` / `shot_captive_prism_pip_2` / `shot_left_orbit_pip_2` on 1 shot left in an active Attraction Mode or Grand Midway leg 2).
- **Ticket Booth Lamp (`lamp_mystery_lit`):** Priority order when several states are ready: **`gold` (`2.0 Hz`, Wizard Finale / Extra Ball) > `magenta` (`1.2 Hz` smooth pulse, Mystery Prize) > `uv` (`1.2 Hz` blink, Attraction Mode Ready)**. During Multiball/Wizard, each shot arrow keeps its own painted color at `2.0 Hz`.
- **Extra Ball (`lamp_extra_ball`):** Lit at `hole_ticket_booth` on 2nd Maw Multiball, 4th Attraction Mode, or Mystery Step 4 (max 2 per game).

---

## 4. Engine Behavior Notes
- **Strict Layer Separation:** `background.png` and `background_lit.png` contain ONLY static deck art — zero baked-in moving parts, zero overhead ramps, zero flippers, zero balls, zero lit lamps.
- **Articulated Pivots:** `toy_anglerfish` jaw (`42°` open sweep), `toy_ferris_wheel`, `diverter_ferris`, `gate_plunger_exit`, and all 3 `flippers` rotate around exact `layout.json` / `sheets.json` pivots.
- **Guarded Lock (`requiresDropBank: "jaw"`):** `drop_jaw_j/a/w` physically seal `hole_maw_lock` while UP; once knocked down, the jaw opens `42°` and the hole opens cleanly.
- **Retractable Center Post & Kickback:** `post_reef_save` (`[299, 844]`, `r=7.5`) sits cleanly above the main flipper tips so a ball hitting it bounces onto a flipper and never wedges; `kickback_left` fires upward along `[0, -1]`.
- **Single-Source Lamps:** All 74 lamps exist once — unlit circular dark brass sockets in `background.png`/`background_lit.png`, with matching `layout.json` crystal inserts overlaid in `under_ball`.

---

## 5. Complete Base Point Values, Timers, Bonus Formula & Show Architecture (Zero Code Guesswork)

### Base Switch & Feature Points (All Multiplied by Active Playfield Bio-Surge)
| Switch / Action | Base Points | Notes |
|---|---|---|
| Left Orbit (`enter:loop_left_orbit`) | `25,000` | Lights combo window and feeds top `T-I-C-K` arch |
| Abyss Drop Ramp (`rail:ramp_abyss_drop`) | `100,000` | Counts toward combos, modes & jackpots |
| Tidal Coaster Ramp (`rail:ramp_tidal_coaster`) | `125,000` | `250,000` during Soft-Plunge Coaster 2X |
| Jellyfish Pop Bumpers (`bumper_jelly_*`) | `25,000` | `125,000` during Jellyfish Rave |
| Slingshots (`sling_left`, `sling_right`) | `5,000` | Crisp tactile micro-shake + lightning spark |
| Rollover Lanes (`roll_tick_*`, lower lanes) | `5,000` | Lower-lane lamps light when rolled over; completing `T-I-C-K` pays `150,000` + `+1` Bonus X |
| Standup Targets (`target_ride_*`, `booth_*`, `ferris_*`) | `15,000` | Completing `R-I-D-E` pays `250,000` + Ticket Step + Kraken rise + Kickback |
| `J-A-W` Drop Targets (`drop_jaw_*`) | `30,000` | Bank completion pays `200,000` + opens Anglerfish Jaw `42°` |
| Captive Crystal Prism (`captive_prism`) | `50,000` | Counts as valid Jackpot & Combo shot when `lamp_shot_captive_prism_arrow` is lit! |
| Spinners (`spinner_starfish`, `spinner_ferris_orbit`) | `5,000` / half-rev | Rising pitch `+0.35` semitones/rev (max `+6 st`); `75,000`/rev during Ticket Blitz |
| Ticket Booth Scoop (`hole_ticket_booth`) | `50,000` | Launches qualified mode or awards Mystery Ladder step |
| Maw Lock (`hole_maw_lock`) | `250,000` | Virtual locks 1–2; Lock 3 starts Maw Multiball |
| Multiball Start Award | `500,000` (Maw/Ferris), `1,000,000` (Showdown/Finale) | Ball saves: `15 s` Maw, `12 s` Ferris, `15 s` Showdown, `20 s` Finale |
| Ball Save / Mode Start Save Post | `12 s` ball save at ball start (paused in shooter lane); `10 s` `post_reef_save` on Mode Start | `3` balls per game; tilt warns on nudges 1–2 (`"DANGER!"`) and tilts on nudge 3 |

### End-of-Ball Bonus Formula (Rhythmic Animated Tally)
`Base Bonus = (Shots x 25,000) + (Rollovers x 2,500) + (Standups x 5,000) + (J-A-W Drops x 10,000) + (Bumpers x 1,500) + (Locks x 50,000) + (Spire Hits x 50,000)`, multiplied by active Bonus Multiplier (`1X / 2X / 3X / 5X / 8X / 10X`), tallied with ascending `lamp_mult_*` cascade before serving the next ball.

### Octopus Ringmaster Settlement
- During `Ringmaster Showdown` and `Grand Abyssal Carnival Finale`, `char_octopus_ringmaster` holds steady in **`jackpot_cheer`** (zero distracting flicker); on individual Jackpots and Grand Midway Combos, it holds `jackpot_cheer` for **`1.5 s`** then returns to `idle`.

### 120 Hz Show, Overlap Policy & Complete 98-Moment Choreography (`layout.json`)
- **Complete Moment Coverage:** Dedicated shows with live `{brace}` dynamic text values cover all 98 moments (including all 4 skill-shot tiers, 4 combo tiers, 5 mystery outcomes, 4 Bio-Surge states, Reef Surge & Trench Sweep lower-lane combos, 6 individualized Attraction Modes' start/step/complete/timeout shows, 3 distinct multiball starts showing their `{points}` awards, 6 jackpot tiers, Kraken Tower rise/ending/hit/super/submerge, tilt warnings 1–2, ball-save warning, shoot-again, kickback/post/diverter/extra-ball states, game over showing both `{total}` and `{best}`, and all mechanical switches).
- **Shared Overlap, Restoration & Zero-Popup LED Status Board Policy (`presentation.overlap` -> `../../interface/show_overlap_policy.json` v2.4):** Playfield text popups and banners are **disabled** (`playfieldPopupsEnabled: false`) so the painted playfield, lights, toys, and chrome pinball stay 100% unobstructed. Every score, award, mode, multiball, jackpot, lock, timer, and warning renders on the **120 Hz LED Status Board** (`message` tracks with explicit wide-panel `title`/`subtitle` `<= 20` chars, single-line `>= 10.0 pt` portrait-strip `stripTitle` `<= 16` / `stripSubtitle` `<= 18` / `stripBadge`, `boardMode` = `message_bay` / `strip_banner` [strict `single_phase_only`] / `full_board_takeover` [strict `even_50_50_two_phase_split` `>= 0.80 s` per phase], kinetic `transition`, `widePanelTakeoverHoldSec = min(2.4, seconds)` with `postTakeoverBehavior: return_directly_to_baseline_never_repeat_small`, `stripHoldSec <= 1.8 s`, max `3.6 s` continuous hidden score on phone strips with `1.2 s` breather, and additive `boardFx` starbursts), obeying `exact_event_beats_wildcard` priority arbitration (Tier 11 `game_over` strictly above Tier 10 `tilt`, `protectedQueueEvents: ["bonus"]`, `bonusBeforeGameOverRule`, `freeze_all_shows_and_queue` pause behavior, `playfield_immediate_hud_queued` channel split, non-suppressed combos on jackpots), automatic smooth release back to live game-state GI/lamp/toy baselines (`attract 0.45`, `modeActive 0.66`), `ball_serve` cancellation on `launch`/`tilt`/`game_over`, `drain` suppression during multiball & tilt-lock, and comprehensive `<= 1.2 Hz` Reduce Motion rules (incl. GI ramp cap, soft glow FX, steady rim).
- **Extended Track Types:**
  - `"toy"`: Continuous 120 Hz keyframed angle (`"angle": [[t, deg], ...]`) or spin velocity (`"rpm": [[t, rpm], ...]`) with explicit `"ease"` (`easeOutCubic`, `easeOutBack`, `easeInOutSine`, `easeOutQuad`, `linear`) driving articulated toys (`toy_anglerfish.jaw`, `toy_ferris_wheel`, `diverter_ferris`).
  - `"ballTrail"`: Additive colored motion ribbon trailing active balls (`t`, `seconds`, `color`, `width`, `length`, `additive`).
  - `"message"`: Structured 2-line kinetic HUD banner (`title`, `subtitle`, `ballText`, `tubePulseColor`, `tubePulseHz`, `jewelPattern`, `marqueeHz`) obeying `widePanelPlacementByTable.abyss_carnival` (`line1YNorm = 0.566`, `line2YNorm = 0.680`, `statusBulbsYNorm = 0.736`) so Line 2 NEVER crosses the `0.604..0.638` horizontal gold ornament!
- **Idle Lamp Rules (`rules.lampStates`) & Multi-Table How-To-Play (`howToPlay`):** All 74 lamps specify exact between-show states (`off`, `solid`, `blink_slow 1.2 Hz`, `blink_fast 2.0 Hz`, `pulse_smooth 1.2 Hz`), and `howToPlay` supplies 5 ALL-CAPS guide pages (`1/5` .. `5/5`, `<= 28` char titles, `<= 369` char bodies) covering controls, plunger skill shots, nudging, pause, upper-left flipper, Bio-Surge, Maw, Ferris Wheel, Kraken Tower, and Grand Finale.
