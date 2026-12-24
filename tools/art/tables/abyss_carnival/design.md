# Abyss Carnival — Table Design & Rules Specification

**Table ID:** `abyss_carnival`  
**Theme:** Bioluminescent Deep-Sea Funfair  
**Playfield Geometry:** `768 x 960` table units (4:5, origin top-left, y down; ball diameter `24`, minimum passage `32`; lower third `y > 600` identical to `src/core/TableLayout.hpp`).  
**Visual Palette:** Trench Indigo (`#040720`), Cobalt Lane (`#0B154A`), Electric Cyan (`#00F5FF`), Bio-Aqua (`#00FFD1`), Hot Magenta (`#FF00B8`), Neon Coral (`#FF3B9A`), Ultraviolet (`#7B2BFF`), Acid Lime (`#B8FF00`), Carnival Brass (`#FFB830`), Wet Chrome (`#D8F4FF`).

---

## 1. Story & World

At the crushing bottom of the Marianas Trench, an eccentric six-armed **Octopus Ringmaster** in a sequined magenta waistcoat and brass top hat runs **Abyss Carnival** — a roaring Victorian-neon underwater funfair powered by bioluminescent jellyfish generators and sunken clockwork.

From flippers to top arch, every square inch tells the story:
- **Centerpiece (`toy_anglerfish` — The Maw):** A colossal riveted brass-and-pearlescent-chrome mechanical anglerfish tunnel with blazing cyan eyes, a swinging acid-lime bulb lure, and a motorized hinged lower jaw that drops wide open to swallow pinballs into its glowing magenta-cyan spiral throat.
- **Secondary Moving Toy (`toy_ferris_wheel` — Sunken Ferris Wheel):** A continuously rotating magenta-and-brass carnival Ferris wheel hung with glowing translucent jellyfish gondolas towering behind **The Pier Deck** mini-playfield; its RPM accelerates as players complete rides and erupts into high-speed strobing during Multiball.
- **Supporting Cast:** Bioluminescent **Seahorse Carousel** riders leaping across the slingshot plastics, a glowing **Fortune Clam** scoop hiding pearl treasures, **Starfish Brass Spinners**, a **Captive Nautilus Pearl** crusher tube, and **4 Glowing Jellyfish Pop Bumpers** pulsing in the upper reef.

---

## 2. Numbered Shot Map

All element and lamp IDs below match `layout.json` verbatim.

| # | Shot Name | Primary Flipper | Hardware ID(s) | Arrow & Progress Lamps | Destination / Return | Primary Gameplay Role |
|---|---|---|---|---|---|---|
| **1** | **Left Tidal Orbit** | Right flipper (early/mid) | `sensor_orbit_left`, `spinner_left_orbit`, `sensor_arch_top` | `lamp_arrow_orbit_left`, `lamp_pip_orbit_left_1..3` | Loops top arch to `rollover_deep_d..p` or right orbit down to right flipper | Spinner rips, loops, combos, Jackpots, **Seahorse Derby** |
| **2** | **Coral Coaster Ramp** | Right flipper (mid) | `hole_ramp_coral`, `ramp_coral_coaster` | `lamp_arrow_ramp_coral`, `lamp_pip_ramp_coral_1..3` | Elevated translucent neon-coral ramp -> Chrome Sea-Serpent Habitrail -> Left Inlane | Flow combos, lights Pier Deck, Jackpots, **Octopus Juggle** |
| **3** | **Captive Nautilus Pearl** | Right flipper (mid-late) | `captive_nautilus` | `lamp_arrow_nautilus`, `lamp_pip_nautilus_1..3`, `lamp_nautilus_1..5` | Captive ball strikes switch at channel top; rebounds safely to flippers | Builds Nautilus Pressure (`1..5`), lights **Pearl Diver**, awards 250,000 at 5 |
| **4** | **The Maw (Anglerfish Lock)** | Left flipper (mid-late) or Right flipper (late) | `toy_anglerfish`, `drop_maw_m`, `drop_maw_a`, `drop_maw_w`, `hole_maw_lock` | `lamp_arrow_maw`, `lamp_pip_maw_1..3`, `lamp_drop_maw_m/a/w`, `lamp_maw_lock_1..3` | Closed jaw: bashes toy & drops `M-A-W`. Open jaw: locks ball in visible throat bays or ejects cleanly to left flipper | Ball lock for **Feeding Frenzy Multiball**, **Super Jackpot**, **Wizard Finale** |
| **5** | **Jellyfish Voltage Lane** | Left flipper (early) or Right flipper (early) | `spinner_center_jelly`, `gate_jelly_lane`, `bumper_jelly_cyan/magenta/lime/uv` | `lamp_arrow_jelly_lane`, `lamp_pip_jelly_lane_1..3`, `lamp_volt_1..5` | Passes through center starfish spinner & one-way gate into the 4 Jellyfish Pop Bumpers | Builds Voltage Meter (`Tidal Surge Multiball`), starts **Bioluminescent Overdrive 2X/3X** |
| **6** | **Fortune Clam Scoop** | Left flipper (mid) | `hole_clam_scoop`, `subway_glass_submarine` | `lamp_arrow_clam_scoop`, `lamp_pip_clam_scoop_1..3`, `lamp_mystery_pearl`, `lamp_extra_ball` | Sinks into pearl clam cup -> travels glowing **Glass Submarine Subway** -> sets down above Right Inlane | Starts Carnival Attraction Modes, awards Mystery Pearl, Extra Ball, starts **Grand Abyss Parade** |
| **7** | **Abyss Drop Ramp** | Left flipper (mid) | `hole_ramp_abyss`, `ramp_abyss_drop`, `hole_ramp_pier_divert`, `ramp_pier_diverter` | `lamp_arrow_ramp_abyss`, `lamp_pip_ramp_abyss_1..3`, `lamp_pier_deck_lit` | Normal: returns via right aqua ramp to Right Inlane. Diverter lit: feeds **The Pier Deck** mini-playfield | Flow combos, Pier Deck entry, Jackpots, **Ferris Frenzy** |
| **8** | **Right Tidal Orbit** | Left flipper (early) | `sensor_orbit_right`, `sensor_arch_top` | `lamp_arrow_orbit_right`, `lamp_pip_orbit_right_1..3` | Loops top arch behind the Sunken Ferris Wheel to `rollover_deep_d..p` or left flipper | Full-orbit combos, Jackpots, **Ferris Frenzy** |
| **9** | **Pier Deck — F-U-N Targets** | Upper Pier Flipper (`flipper_pier`, right button) | `mini_pier_deck`, `standup_fun_f`, `standup_fun_u`, `standup_fun_n` | `lamp_standup_fun_f/u/n` | Contained inside Pier Deck; misses exit via `hole_pier_drain` -> `subway_pier_return` -> Left Inlane | Spelling `F-U-N` scores 250,000 (+100,000 each repeat), boosts Ferris Wheel level, qualifies Wizard Mode |
| **10** | **Pier Deck — Pearl Cannon** | Upper Pier Flipper (`flipper_pier`, right button) | `hole_pearl_cannon`, `rail_pearl_cannon` | `lamp_pearl_cannon` | Launches ball over top arch along brass habitrail straight into **The Maw** (`hole_maw_lock`) | Counts as a complete `M-A-W` drop bank; if Lock is lit, immediately locks ball in The Maw! |

### Supporting Target & Lane Groups
- **`M-A-W` Drop Target Bank (`drop_maw_m`, `drop_maw_a`, `drop_maw_w`):** Guards The Maw's jaw (`y = 396`). Completing a bank drops the jaw open; see Feeding Frenzy Multiball.
- **`R-I-D` Drop Target Bank (`drop_ride_r`, `drop_ride_i`, `drop_ride_d`):** Right mid-field bank. Each completion lights `lamp_pier_deck_lit`, steps `lamp_ferris_lvl_1..5` up one notch (accelerating `toy_ferris_wheel`), and advances **Carousel Chaos Multiball**.
- **`C-A-R-N-I-V-A-L` Stand-Up Targets (`standup_c`, `standup_a1`, `standup_r`, `standup_n`, `standup_i`, `standup_v`, `standup_a2`, `standup_l`):** 8 perimeter stand-ups (`lamp_standup_c..l`). Completing all 8 pays **200,000**, adds +1X Bonus Multiplier, lights **Mystery Pearl** (`lamp_mystery_pearl`), and qualifies **Octopus Juggle**.
- **Top `D-E-E-P` Rollovers (`rollover_deep_d/e1/e2/p`):** Flipper buttons rotate lit letters (`lamp_deep_d/e1/e2/p`). All 4 light **Bioluminescent Overdrive 2X** (`lamp_overdrive_2x`) at Shot 5 and add +1X Bonus Multiplier.
- **Midfield `G-L-O-W` Rollovers (`rollover_glow_g/l/o/w`):** Flush arc above Octopus Ringmaster (`lamp_glow_g/l/o/w`). All 4 relight the Fortune Clam Scoop (`lamp_arrow_clam_scoop`) and add +1X Bonus Multiplier.
- **Lower `T-I-D-E` Inlanes / Outlanes (`rollover_tide_t/i/d/e`):** Flipper buttons cycle lit letters (`lamp_tide_t/i/d/e`). Completing all 4 relights **Left Kickback** (`kickback_left`, `lamp_kickback`) or pays 100,000 + +1X Bonus if already lit.

---

## 3. Core Scoring Table

Big, thrilling early-90s arcade pinball numbers (score cap `999,999,999,999`).

| Feature / Switch | Base Award | Notes / Lamps |
|---|---|---|
| Slingshot (`slingshot_left/right`) | 2,500 | Fires `flasher_sling_left/right` |
| Spinner turn (`spinner_left_orbit`, `spinner_center_jelly`) | 5,000 per turn | +10,000/turn when lit in modes; charges Jellyfish Voltage |
| Jellyfish Pop Bumper (`bumper_jelly_*`) | 10,000 | +2,500 per Depth Rank; fires `flasher_jelly_reef` |
| `T-I-D-E` / `G-L-O-W` / `D-E-E-P` unlit rollover | 15,000 | 5,000 if already lit; set completion awards 100,000 / 125,000 / 150,000 |
| Stand-up target (`C-A-R-N-I-V-A-L` or `F-U-N`) | 20,000 | 35,000 on Pier Deck `F-U-N`; completing `C-A-R-N-I-V-A-L` = 200,000; `F-U-N` = 250,000 (+100,000 per repeat) |
| Drop target (`M-A-W` or `R-I-D`) | 25,000 | Completing bank = 100,000 + bank feature |
| Captive Nautilus hit (`captive_nautilus`) | 30,000 (+50,000 switch close) | 5th switch close = **250,000 Pearl Burst** (`lamp_nautilus_1..5`) |
| Major Orbit (`orbit_left`, `orbit_right`) | 50,000 | Advances combos & `lamp_pip_*` |
| Ramp (`ramp_coral_coaster`, `ramp_abyss_drop`) | 60,000 | Every 2nd ramp lights `lamp_pier_deck_lit` |
| Pearl Cannon (`hole_pearl_cannon`) | 100,000 | Counts as full `M-A-W` bank or locks ball directly |
| Fortune Clam Scoop (`hole_clam_scoop`) | 50,000 (first) / 15,000 (repeat) | Starts qualified mode or awards Mystery Pearl / Extra Ball |
| Kickback Fire (`kickback_left`) | 50,000 | Returns ball cleanly to left inlane (`lamp_kickback` turns off) |

---

## 4. Skill Shots

Triggered on every manual plunge from `plunger_main`:
1. **Glowing Abyss Skill Shot:** One of the 4 top `D-E-E-P` lamps blinks fast (`2.5 Hz`, strictly `< 3 Hz`); flippers move it left/right. Dropping through the blinking lane pays **`150,000 x Ball Number`** (`150k / 300k / 450k`) and lights all 4 `D-E-E-P` lanes immediately. Any other `D-E-E-P` lane pays `30,000 x Ball Number`.
2. **Super Skill Shot — Coral Coaster Express:** Full-power plunge that laps the top arch to the left flipper (`sensor_arch_top` -> `sensor_orbit_left` without touching a bumper), then shoot **Abyss Drop Ramp (Shot 7)** within **5.0 seconds**: pays **`400,000 x Ball Number`**, immediately opens **The Pier Deck** diverter, and spots 1 `M-A-W` drop bank!
3. **Secret Plunge — Angler Bait:** Soft plunge that drops cleanly into the upper reef and scores 5+ Jellyfish Bumper hits within 4 seconds of launch: pays **`200,000`** and advances Jellyfish Voltage by +2 bars.

---

## 5. Flow Combos & Bioluminescent Overdrive

- **Flow Combos:** Flow shots are **Left Orbit (1)**, **Coral Ramp (2)**, **Jellyfish Lane (5)**, **Abyss Ramp (7)**, and **Right Orbit (8)**. Hitting a different flow shot within **4.5 seconds** of the previous one builds a combo chain:
  - 2-Way Combo (`lamp_combo_2x`): **100,000**
  - 3-Way Combo (`lamp_combo_3x`): **250,000**
  - 4-Way Combo (`lamp_combo_4x`): **500,000**
  - 5-Way **TIDAL WAVE COMBO** (`lamp_combo_5x`): **1,000,000** + lights **Extra Ball** (`lamp_extra_ball`) on the first 5-way chain of the game!
- **Bioluminescent Overdrive (2X / 3X Playfield Multiplier):** Complete top `D-E-E-P` lanes (`lamp_overdrive_2x` blinks), then shoot **Jellyfish Voltage Lane (Shot 5)** to start **2X Playfield Scoring for 25 seconds** (`lamp_overdrive_2x` solid, `flasher_jelly_lane` pulses at 2 Hz). Complete `D-E-E-P` again while active to upgrade to **3X Playfield Scoring** and reset the timer to **25 seconds**! Applies to all switch, ramp, orbit, mode-step, and regular jackpot awards (not end-of-ball bonus, skill shots, or Wizard Super Jackpot).

---

## 6. Six Carnival Attraction Modes

Qualified modes blink their medallion on the Center Carnival Wheel (`lamp_mode_*`) and are started by shooting the **Fortune Clam Scoop (Shot 6)**. At ball 1 start, the Scoop is pre-lit offering **Jellyfish Jolt**; Jellyfish bumper hits cycle the unstarted offer. After a mode finishes, any 2 ramps or completing `G-L-O-W` relights the Scoop.

Timers pause while any ball is held in a scoop/lock or during a non-mode Multiball. Completing a mode turns its wheel medallion solid, advances **Carnival Depth Rank (`lamp_rank_1..5`)**, and raises the playfield pace & base bumper value.

| # | Mode Name | Lamp ID | Qualifier | Timer | Rule & Lit Shot Arrows | Step Award | Completion Award |
|---|---|---|---|---|---|---|---|
| **1** | **Jellyfish Jolt** | `lamp_mode_jellyfish_jolt` | Pre-lit at game start (or 15 Jellyfish bumper hits) | **35 s** | Shoot **Jellyfish Lane (5)** or hit any **Jellyfish Pop Bumper** to collect 12 charges (`lamp_arrow_jelly_lane` blinks; `lamp_volt_1..5` act as bar). Every lane shot counts as 3 charges! | 40,000 / charge | **600,000** + +1 Voltage Bar |
| **2** | **Seahorse Derby** | `lamp_mode_seahorse_derby` | 3 Orbit loops (`orbit_left/right`) | **40 s** | Shoot alternating **Left Orbit (1)** and **Right Orbit (8)** 4 times (`lamp_arrow_orbit_left/right` alternate fast-blink). Crossing a spinner adds +2s! | 125,000 (alternating side = 200,000) | **750,000** + Kickback relit |
| **3** | **Pearl Diver Hurry-Up** | `lamp_mode_pearl_diver` | Reach 3 on **Captive Nautilus** (`lamp_nautilus_1..3`) | **30 s** | **Hurry-Up** starts at **1,200,000** counting down `30,000/sec` (floor `300,000`). Hit **Captive Nautilus (3)** to crack the shell, then shoot **Coral Ramp (2)** or **Pearl Cannon (10)** to claim the pearl! | 150,000 on crack | Current Hurry-Up value (up to **1,200,000**) |
| **4** | **Submarine Tour** | `lamp_mode_submarine_tour` | Complete `G-L-O-W` rollovers or 2 Clam Scoop visits | **45 s** | A roaming glowing cyan target arrow (`lamp_arrow_*`) shifts every **6 seconds** across Shots 1, 2, 5, 7, 8. Hit the lit arrow 4 times to finish the trench tour! | 175,000 | **800,000** + lights Mystery Pearl |
| **5** | **Ferris Frenzy** | `lamp_mode_ferris_frenzy` | Complete `R-I-D` drop bank once | **40 s** | `toy_ferris_wheel` spins rapidly and **Pier Deck Diverter** locks OPEN (`lamp_pier_deck_lit` solid). Shoot **Abyss Ramp (7)** -> **Pier Deck** to hit any 3 `F-U-N` targets or 1 **Pearl Cannon (10)**! | 150,000 per `F-U-N` / 350,000 Pearl Cannon | **900,000** + spots 1 Maw Lock |
| **6** | **Octopus Juggle** | `lamp_mode_octopus_juggle` | Spell `C-A-R-N-I-V-A-L` (8 stand-ups) | **45 s** | **2-Ball Mode!** Launches a 2nd ball (3s save grace). Both **Coral Ramp (2)** and **Abyss Ramp (7)** blink (`lamp_arrow_ramp_coral/abyss`). Make 5 combined ramp shots before time expires or 1 ball remains! | 150,000 / ramp | **1,000,000** + lights `lamp_octopus_bonus` |

---

## 7. Three Multiballs (with Jackpots & Super Jackpots)

> **Engine Ball-Count Note:** `src/core/TableLayout.hpp` defines `kMaxBalls = 3`. All three multiballs below play cleanly within **3 balls**. Where a mode ideally expands to **4 balls** in a future engine revision, it is explicitly marked `[4-BALL OPTIONAL]`.

### Multiball 1: **FEEDING FRENZY MULTIBALL** (3-Ball — Centerpiece Lock Multiball)
- **Trigger & Lock Sequence:**
  - Knock down the **3-bank `M-A-W` drop targets** (`drop_maw_m/a/w`) **twice** (1st multiball; 3 banks on subsequent multiballs) — OR make **Pearl Cannon (Shot 10)** from the Pier Deck (counts as 1 full bank).
  - When qualified, `toy_anglerfish` **opens its motorized hinged jaw wide** (`jaw_open`), `lamp_arrow_maw` and `lamp_maw_lock_1..3` strobe at 2.5 Hz, and `flasher_maw_lure` + `flasher_maw_crown` pulse acid-lime.
  - Shoot **The Maw (`hole_maw_lock`)** to lock Ball 1 (`lamp_maw_lock_1` solid; visible inside left throat bay), then drop `M-A-W` once and lock Ball 2 (`lamp_maw_lock_2` solid; right throat bay). Shooting **The Maw** (or **Pearl Cannon**) with 2 balls locked opens the throat floodgates: **ALL 3 BALLS EJECT** from The Maw with **8 seconds of Ball Save** (`lamp_ball_save` blinking)!
- **Jackpots:** All 4 primary flow shots (`orbit_left`, `ramp_coral`, `ramp_abyss`, `orbit_right`) light for **JACKPOT**: **300,000 -> 450,000 -> 600,000 -> 750,000** (every **Captive Nautilus** hit adds +100,000 to the next Jackpot!).
- **Super Jackpot:** After 3 Jackpots, The Maw's jaw drops wide open (`lamp_super_jackpot` + `lamp_arrow_maw` fast-blink, `toy_anglerfish` frame `jaw_swallow_flash`). Shoot **The Maw** for **1,500,000 FEEDING FRENZY SUPER JACKPOT**!

### Multiball 2: **TIDAL SURGE MULTIBALL** (2-Ball — Voltage Meter Multiball)
- **Trigger:** Jellyfish Pop Bumpers (+4 pts), Center & Left Starfish Spinners (+3/spin), and Jellyfish Lane passes (+15) fill the **Jellyfish Voltage Meter** (`lamp_volt_1..5`, threshold `150` first time, `+100` each subsequent time).
- **Start:** At full voltage, a 2nd ball auto-launches (`kAutoLaunchSpeed`), **5 seconds Ball Save**.
- **Rules:** All 4 Jellyfish Bumpers pay **30,000/hit** and every **10 bumper hits** lights **BOTH Ramps** for a **250,000 Surge Jackpot**. Collecting 3 Surge Jackpots lights **Jellyfish Lane (5)** for a **1,000,000 High-Voltage Super Jackpot**! If 3 balls are already in play, a full meter instead pays **250,000 SURGE OVERFLOW BONUS**.

### Multiball 3: **CAROUSEL CHAOS MULTIBALL** (3-Ball `[4-BALL OPTIONAL]` — Ferris Wheel Multiball)
- **Trigger:** Complete the right **`R-I-D` drop bank 3 times** (`lamp_ferris_lvl_1..5` reaches Level 5) so `toy_ferris_wheel` enters **Hyper-Spin** and `lamp_multiball_ready` lights solid! Shoot **Abyss Drop Ramp (7)** into the **Pier Deck** and hit **Pearl Cannon (10)** (or hit `hole_clam_scoop`) to trigger **Carousel Chaos Multiball**!
- **Start:** Launches up to 3 balls (or 4 balls if engine supports `[4-BALL OPTIONAL]`), **10 seconds Ball Save**.
- **Rules:** The `toy_ferris_wheel` rotates at maximum speed (`2.4 Hz` strobe, `< 3 Hz`). Every **Orbit (1, 8)** and **Ramp (2, 7)** pays a **400,000 Carousel Jackpot**, while **Pier Deck `F-U-N` targets** multiply all active Jackpots by **2X** for the rest of the multiball! Completing all 4 major shots lights **The Maw (4)** for a **2,000,000 CAROUSEL SUPER JACKPOT**!

---

## 8. Wizard Mode: GRAND ABYSS PARADE

- **Qualification:** Play all **6 Carnival Attraction Modes** (at least 4 won), play **Feeding Frenzy Multiball**, and spell **`F-U-N`** on the Pier Deck. `lamp_wizard_parade` (center starburst) and `lamp_arrow_clam_scoop` strobe gold/magenta.
- **Trigger:** Shoot **Fortune Clam Scoop (Shot 6)**.
- **Phase 1 — Parade March (3-Ball `[4-BALL OPTIONAL]`, 25 s Ball Save):**
  - All **8 Major Shots** light simultaneously (`lamp_arrow_*` solid-blinking). Each lit shot pays **500,000** and turns off once collected; collecting all 8 adds **+1,500,000 Parade Sweep Bonus**.
- **Phase 2 — Feeding The Leviathan:**
  - `toy_anglerfish` locks its jaw wide open, `toy_ferris_wheel` blazes neon gold/cyan, and every flasher chases in a slow 2 Hz wave.
  - Hit **Captive Nautilus (3)** OR **Jellyfish Lane (5)** to supercharge the lure (`lamp_super_jackpot` solid), then blast **The Maw (Shot 4)** to claim the **5,000,000 GRAND ABYSS SUPER JACKPOT**!
- **Phase 3 — Victory Encore:**
  - Until only 1 ball remains, every major shot pays **250,000 Victory Laps** and every Jellyfish Bumper pays **50,000**.
- After completing **Grand Abyss Parade**, all 6 Carnival Modes reopen at **2X completion values** for a second tour!

---

## 9. Mystery Pearl, Extra Balls, Saves & End-of-Ball Bonus

- **Mystery Pearl (`lamp_mystery_pearl`):** Lit by completing `C-A-R-N-I-V-A-L` or `Submarine Tour`; collected at **Fortune Clam Scoop (6)**. Awards one of: `250,000`, `500,000`, `Relight Kickback`, `+2X Bonus Multiplier`, `12s Ball Saver`, `Spot Maw Lock`, `Instant Bioluminescent Overdrive 2X`.
- **Extra Ball (`lamp_extra_ball`):** Lit at **Fortune Clam Scoop (6)** by: (a) completing 4 Carnival Modes, OR (b) first 5-Way Tidal Wave Combo, OR (c) collecting 2 Super Jackpots. Cap 2 Extra Balls per game; excess awards **500,000**.
- **Saves:** Ball Saver (`lamp_ball_save`) = **10 s** at ball start (shortening by 1 s per Depth Rank, min 5 s); **2.5 s** eject save after Clam Scoop or Maw return; **Left Kickback** (`kickback_left`, `lamp_kickback`) armed at start of game and relit via `T-I-D-E`.
- **End-of-Ball Bonus:**
  - `100,000` per Carnival Mode won this game
  - `50,000` per Ball Locked in The Maw this ball
  - `25,000` per Flow Combo made this ball
  - `25,000` per completed set (`D-E-E-P`, `G-L-O-W`, `T-I-D-E`, `C-A-R-N-I-V-A-L`, `F-U-N`)
  - `2,000` per switch hit (up to 400 switches)
  - Multiplied by **Bonus Multiplier** (`1X` to `5X`, `lamp_bonus_2x..5x`, raised by `G-L-O-W`, `D-E-E-P`, `C-A-R-N-I-V-A-L`, and `T-I-D-E` when Kickback is lit). Lost on Tilt.

---

## 10. Safety & Ergonomics

- **Flash Rate Compliance:** Every strobing lamp, flasher chase, and toy animation stays strictly **<= 2.5 Hz** (never exceeding WCAG 2.3.1's 3 flashes/second ceiling).
- **Ball Readability:** Playfield rolling lanes use deep saturated cobalt-indigo gradients (`#0B154A`) with soft cyan under-glow and zero pure-white flat highlights, ensuring the mirror-silver 24-unit steel ball maintains >= 3:1 edge contrast across every zone and device scale.
