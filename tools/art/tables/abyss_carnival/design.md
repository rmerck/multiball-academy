# Abyss Carnival — Blank-Page Table & Ruleset Design (v3)

## 1. World, Theme & Aesthetic
- **Theme:** A sunken Victorian-neon deep-sea funfair glowing inside an abyssal ocean trench — bioluminescent jellyfish rides, a colossal brass-and-chrome Anglerfish archway ride (**The Maw**), a spinning **Sunken Ferris Wheel**, coral rollercoaster ramps, a neon **Carnival Ticket Booth**, and the grinning purple **Octopus Ringmaster** juggling glowing faceted diamond crystals and brass carnival stars.
- **Palette:** Electric Cyan (`#00F5FF`), Bio-Aqua (`#00FFD1`), Hot Reef Magenta (`#FF00B8`), Ultraviolet (`#8A2BFF`), Acid Lime (`#B8FF00`), Carnival Gold/Brass (`#FFB830`), Mirror Chrome (`#E8F7FF`), Calmer Deep Trench Cobalt (`#071A42` rolling lanes).
- **Ball Clarity & Calm Deck Rule:** Zero spherical pearl props anywhere on the table, surrounds, title, backglass, or HUD frames — all decorative collectibles use unmistakably angular faceted crystals, stars, brass tickets, scallop shells, and coral spires so the **blazing mirror-chrome silver steel pinball** (`22 u` diameter) is never confused with scenery. Playfield busyness is dialed down ~15% from v2 via cleaner rolling corridors and 64 curated single-source lamp inserts (`layout.json` 1:1 with unlit deck sockets).
- **Coordinate System:** **`640 x 960` table units (`2:3` maximized widebody proportion)**, origin top-left, `+y` down, ball diameter **`22.0` units**, minimum ball path clearance **`34.0` units**.
- **Exact Placement Contract:** Every movable or placed element (and every layer of an articulated toy) specifies `"placement": {"scale", "offset", "angle"}` (plus `"inset"` on slingshots and `"closed"`/`"open"` angles on jaws/diverters) and every flipper specifies measured `"baseRadius"` and `"tipRadius"` directly in `layout.json`. `build_export.py` reads the exact same values so previews and engine render identically.

---

## 2. Playfield Architecture & Numbered Shot Map (3-Flipper Asymmetric Flow)

| # | Shot / Feature | Primary Flipper | Layout IDs | Feed / Flow Behavior |
|---|---|---|---|---|
| **1** | **Left Orbit & Starfish Spinner** | Right Main (`flip_right`) | `spinner_starfish`, `roll_tick_t..k` | Full-speed open left orbit (`x=14..72`) ripping through the 6-frame spinning Starfish Spinner around the grand arch into the 4 top `T-I-C-K` rollover lanes and the 3-bumper Jellyfish Reef. |
| **2** | **Abyss Drop Ramp** | Right Main (`flip_right`) | `ramp_abyss_drop` -> `rail_abyss_return` | Translucent electric-cyan elevated ramp sweeping over the left orbit; twin-wire habitrail feeds cleanly to the **Left Combo Inlane (`roll_left_combo`)** for back-to-back flow combos. |
| **3** | **Captive Crystal Prism** | Left or Right Main | `captive_prism` | Hexagonal faceted neon diamond prism sliding on a short center brass track. Bashing advances Playfield Voltage Multipliers (`2X -> 3X -> 5X`) and lights Hurry-Ups. |
| **4** | **The Maw (`J-A-W` Drop Bank & Lock Tunnel)** | Left Main (`flip_left`) | `drop_jaw_j/a/w`, `toy_anglerfish`, `hole_maw_lock` -> `hole_geyser_vuk` | Angled `-28°` right-center centerpiece. Knocking down all 3 lime `J-A-W` drop targets swings the articulated brass lower jaw wide open (`0° -> 42°`), exposing the glowing lock tunnel. Locked balls route via under-playfield subway to eject from **`hole_geyser_vuk`** directly onto `flip_upper_left`! |
| **5** | **Cross-Table Tidal Coaster Ramp** | Floating Upper-Left (`flip_upper_left`) | `ramp_tidal_coaster` -> `rail_coaster_return` | Signature cross-playfield elevated hot-magenta rollercoaster ramp shot from the floating upper-left flipper. Loops behind the Ferris Wheel and feeds the **Right Inlane (`roll_right_inlane`)** for endless Left->Right->Upper-Left combos! |
| **6** | **Sunken Ferris Wheel Loop, Diverter & Spinner** | Floating Upper-Left (`flip_upper_left`) or Left Main | `toy_ferris_wheel`, `diverter_ferris`, `spinner_ferris_orbit`, `target_ferris_1..2` | High-speed curved orbit ripping through the 2nd spinning **`spinner_ferris_orbit`** around the rotating Ferris Wheel. When `diverter_ferris` opens, shots advance Ferris Gondola Locks (`lamp_ferris_pod_1..8`) and accelerate wheel spin (`6 -> 26 RPM`). |
| **7** | **Ticket Booth Scoop** | Right Main (`flip_right`) | `hole_ticket_booth`, `toy_ticket_booth`, `target_booth_left/right` | Mid-left stop-and-go saucer scoop. Starts selected **Attraction Modes**, awards **Mystery Carnival Prizes**, and ejects crisply back to `flip_right`. |
| **8** | **Right `R-I-D-E` Standup Bank** | Left Main (`flip_left`) | `target_ride_r/i/d/e` | Tight risk/reward 4-target standup bank along the right wall. Completing `R-I-D-E` qualifies the next Attraction Mode at the Ticket Booth and lights **`kickback_left`**. |
| **9** | **Lower Asymmetric Lanes & Retractable Save Post** | Automatic / Nudge | `roll_left_outlane`, `roll_left_combo`, `roll_left_safe`, `roll_right_inlane`, `roll_right_outlane`, `post_reef_save`, `kickback_left` | Dual left inlanes split fast combo returns (`roll_left_combo`) from controlled catches (`roll_left_safe`). `post_reef_save` physically rises between the main flippers during Ball Saver & Mode Starts; `kickback_left` physically launches saved outlane balls back into play. |

---

## 3. Scoring, Modes, Multiballs & Rules (Sheats-Inspired Stackable Depth)

### Skill Shots (Plunger Launch)
- **Soft Plunge (`roll_skill_soft` -> `flip_upper_left`):** `250,000` pts + instant **Cross-Table Coaster 2X** lit for 10 s (`lamp_roll_skill_soft`).
- **Precision Rollover (`roll_skill_mid` into flashing `T-I-C-K` lane):** `500,000` pts + `+2X` Bonus Multiplier (`lamp_roll_skill_mid`).
- **Super Skill Shot (`roll_skill_blast` full-arch orbit into immediate `ramp_tidal_coaster` within 4 s):** `1,500,000` pts + instant 1st `J-A-W` Lock lit!

### Flow Combos & Playfield Voltage
- **Carnival Flow Combos (`lamp_combo_1..4`):** Chaining any two distinct major shots (`1, 2, 4, 5, 6`) within **5.0 seconds** increments the Combo Meter (`150K -> 350K -> 750K -> 1.5M`). Hitting `ramp_abyss_drop -> flip_upper_left -> ramp_tidal_coaster` awards the **GRAND MIDWAY COMBO (`2,500,000` pts)** and animates `char_octopus_ringmaster` hat-tip cheer!
- **Playfield Voltage (`captive_prism`, `lamp_voltage_1..4`):** Every 2 bash hits on the hexagonal Captive Prism raises active Playfield Scoring Multiplier (`2X` for 20 s -> `3X` -> `5X`), stacking cleanly over Modes and Multiballs!

### Rising Under-Table Obstacle: **THE RISING KRAKEN BELL-TOWER (`rising_kraken_spire`)**
- **Location:** Center boardwalk iris hatch (`opening`: `[299, 584]` radius `42 u`; active `solid`: radius `28 u`).
- **Hidden State (DOWN):** Circular riveted brass submarine iris hatch sits completely flush with the deck — balls roll cleanly over the central compass rose without collision.
- **Raise Trigger:** Cross **`1,500,000` points** (re-triggers every `+3,000,000` pts), OR start **The Maw Multiball / Ferris Multiball**, OR complete **`R-I-D-E`** (`target_ride_r..e`). The engine waits until no ball overlaps `opening`, cracks open the brass iris hatch (`hatch_open_glow` + `sfx_kraken_spire_rise.wav`), and raises the glowing 3-tentacled brass & crystal Kraken Bell-Tower (`spire_emerging -> spire_up_idle`) straight out of the deck!
- **Active Scoring & Obstacles (UP):** Acts as a live **high-rebound central power bumper (`reboundImpulse = 620`)** paying **`500,000` pts per slam** (`spire_up_hit` + `sfx_kraken_spire_hit.wav`) and boosting active playfield scoring **`+1X` Voltage** for 10 seconds! Slamming it **6 times** detonates a **`5,000,000` KRAKEN BELL SUPER BONUS** and smoothly submerges it (`sfx_kraken_spire_lower.wav`); otherwise it stays risen for `35 s` (timer paused during active Multiball so players rack up colossal points!).

### 4-Bumper Bioluminescent Jellyfish Reef (`bumper_jelly_cyan/magenta/lime/uv`)
- Upgraded from 3 to **4 high-rebound Jellyfish Pop Bumpers** arranged in an active pinball diamond (`125K/hit` during Jellyfish Rave, `25K/hit` base) so every top `T-I-C-K` plunge or orbit rip erupts into chaotic point-racking ricochets!

### 6 Stackable Carnival Attraction Modes (Started at `hole_ticket_booth` after completing `R-I-D-E` or lighting Ticket Steps)
All 6 modes illuminate their corresponding diamond insert on the central Carnival Wheel (`lamp_mode_*`) and CAN be **stacked** with any Multiball:
1. **Jellyfish Rave (`lamp_mode_jelly_rave`, 35 s):** All 3 Jellyfish Pop Bumpers surge to `125,000`/hit (flashing cyan/magenta/lime); 18 bumper hits lights a `3,000,000` Super Rave shot at `ramp_abyss_drop`.
2. **Coral Coaster Rush (`lamp_mode_coral_rush`, 35 s):** Alternating `ramp_abyss_drop` and `ramp_tidal_coaster` shots escalate `750K -> 1.5M -> 2.5M -> 4.0M`; 4 ramps completes the mode.
3. **Ferris Wheel Frenzy (`lamp_mode_ferris_frenzy`, 40 s):** `diverter_ferris` locks open; Ferris wheel spins at `26 RPM`. Every orbit around the wheel (`loop_ferris`) and hit on `target_ferris_1..2` lights a gondola pod (`lamp_ferris_pod_1..8`) for `500K` each; completing 6 pods pays `3,500,000`.
4. **Prism Surge Hurry-Up (`lamp_mode_prism_surge`, 30 s):** A live countdown starts at `4,000,000` (dropping `100K/s`). Bash `captive_prism` to collect and reset the countdown `+1.5M` higher (up to 3 collections!).
5. **Ticket Blitz (`lamp_mode_ticket_blitz`, 35 s):** All 8 standups + `spinner_starfish` light neon ultraviolet; every spinner revolution pays `75,000` and every lit standup adds `+15,000` per spin for the rest of the mode!
6. **Abyssal Dive (`lamp_mode_abyss_dive`, 40 s):** GI dims 50% to dramatic underwater spotlights (`gi.png`). Shoot the 4 flashing cyan shot arrows in sequence (`Left Orbit -> Abyss Ramp -> Maw -> Tidal Coaster`) to descend `1,000m -> 4,000m` for `5,000,000` completion bonus.

### 3 Tiered Multiballs
1. **THE MAW MULTIBALL (3-Ball Primary):** Knock down `J-A-W` drops to swing `toy_anglerfish_jaw` open (`lamp_lock_1..3`). Lock 3 balls in `hole_maw_lock` (each lock ejects via `hole_geyser_vuk` onto `flip_upper_left`, or holds physically up to 3 balls!). During Multiball: all 6 major shot arrows light for **`1,500,000` Jackpots** (`+500K` per collection); collecting 3 Jackpots lights **THE MAW SUPER JACKPOT (`5,000,000` x Voltage)** inside the open Anglerfish throat (`lamp_super_jackpot`)!
2. **FERRIS WHEEL CARNIVAL MULTIBALL (2-Ball / 3-Ball Add-A-Ball):** Light all 8 Ferris Gondola lamps (`lamp_ferris_pod_1..8`) via upper-left flipper loops. Launches 2-ball multiball with high-speed wheel rotation; shooting `ramp_tidal_coaster` awards **`2,000,000` Sky-Wheel Jackpots**, and hitting `target_ferris_1..2` triggers a 1-time **Add-A-Ball** (up to 3 balls active).
3. **OCTOPUS RINGMASTER SHOWDOWN (3-Ball Mini-Wizard):** Triggered after playing 3 Attraction Modes + 1 Multiball. `char_octopus_ringmaster` enters permanent cheer animation; all switches score `2X`, `post_reef_save` rises for 20 s, and both ramps + Ticket Booth pay **`3,000,000` Showtime Jackpots**.

### Wizard Mode: **GRAND ABYSSAL CARNIVAL FINALE** *(supports 4-ball if engine cap expands; graceful 3-ball default)*
- **Qualification:** Play all 6 Attraction Modes (`lamp_mode_*` lit) + start both Maw Multiball and Ferris Multiball -> `lamp_wizard_carnival` blazes gold at center wheel. Shoot `hole_ticket_booth` to launch!
- **Rules (60 s Unlimited Ball Save first 20 s):** Every shot arrow blazes gold for `2,500,000` Jackpots; every 3 Jackpots opens The Maw for a **`10,000,000` Grand Carnival Super Jackpot**; completing 2 Super Jackpots triggers **Victory Laps** (`5,000,000` per ramp until single ball remains).

### End-of-Ball Bonus, Kickback & Extra Balls
- **Bonus Multiplier (`lamp_mult_2x..10x`):** Completing top `T-I-C-K` lanes advances `2X -> 3X -> 4X -> 5X -> 6X -> 8X -> 10X` (flipper lane-change supported!).
- **Kickback (`kickback_left`):** Starts lit on Ball 1 (`lamp_kickback_ready`); relit by completing `R-I-D-E`.
- **Extra Ball (`lamp_extra_ball`):** Lit at `hole_ticket_booth` on 2nd Maw Multiball, 4th Attraction Mode, or Mystery Step 4 (max 2 per game).

---

## 4. Engine Behavior Notes (New Mechanics Supported by Art & `layout.json`)
- **Strict Layer Separation:** `background.png` and `background_lit.png` contain ONLY static deck artwork — zero baked-in moving parts, zero overhead ramps, zero flippers, zero balls.
- **Articulated Pivots:** `toy_anglerfish_jaw`, `toy_ferris_wheel`, `diverter_ferris`, `gate_plunger_exit`, and all 3 `flippers` rotate cleanly around exact `layout.json` / `sheets.json` pivot coordinates.
- **Retractable Center Post & Physical Kickback:** `post_reef_save` toggles collision radius (`8 u`) synced to its `post_up`/`post_down` frames; `kickback_left` fires an upward impulse along `[0, -1]` synced to `kickback_fire`.
- **Ferris Wheel Carnival Multiball:** `diverter_ferris` pivots at `[582, 232]` (`90°` flush open -> `124°` deflecting balls inward around the Ferris Wheel without ever trapping the ball in either position; no extra ramp path needed because it deflects on the playfield).
- **Strict Lamp Singularity:** All 64 lamps exist once — unlit circular sockets in `background.png`/`background_lit.png` with matching `layout.json` crystal inserts overlaid in `under_ball`.
