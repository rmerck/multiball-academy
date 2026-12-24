# Molten Sugar Kingdom — Blank-Page Table & Ruleset Design (v2)

## 1. World, Theme & Aesthetic
- **Theme:** A blazing subterranean candy foundry built inside an erupting caramel volcano — hammered-copper lava cauldrons, a towering **Crowned Rock-Candy Sugar Golem** you literally bash apart layer-by-layer, a spinning **Peppermint Foundry Gear**, **Twisted Licorice Spiral** and **Molten Caramel Jump** crossing ramps, mischievous copper-helmeted **Candy Forge Imps** guarding a Chocolate Vault, and an armored **Gingerbread Guard**.
- **Palette:** Molten Lava Orange (`#FF6400`), Hot Berry Pink (`#FF1A8C`), Lemon Butterscotch Gold (`#FFD826`), Electric Mint Turquoise (`#00F0D8`), Hammered Burnished Copper (`#C87A3C`), Deep Obsidian Espresso Basalt (`#1D0E14` rolling lanes for razor-sharp mirror-chrome ball tracking).
- **Ball Clarity Rule:** Zero round gumball, pearl, or silver-ball-like unlit flasher props anywhere on the playfield, toys, surrounds, backglass, title, or HUD frames — unlit flashers are dark smoked amber-bronze bezels, and all decorative candies are angular faceted rock-candy crystals, peppermint gears, twisted licorice strands, chocolate bars, and gold crowns so the **bright mirror-chrome steel pinball** (`22 u`) stands out cleanly everywhere.
- **Coordinate System:** **`720 x 960` table units (`3:4` chunky widebody proportion)**, origin top-left, `+y` down, ball diameter **`22.0` units**, minimum path clearance **`34.0` units**.
- **100% Unique Blank-Page Architecture (Top to Bottom — Including a Radically Unique Lower Third!):**
  - **LEFT-SIDE Volcanic Plunger Chute (`x=14..58`)** firing upward left-to-right!
  - **ZERO Classic Mirrored Triangular Slingshots!**
  - **STAGGERED ASYMMETRIC LOWER FLIPPERS:** `flip_left` (`[268, 864]`, length `100 u`) paired with `flip_right` staggered **`22 u` HIGHER** (`[504, 842]`, length `102 u`)!
  - **LOWER-LEFT WING FLIPPER (`flip_left_wing` at `[112, 728]`)** replacing the left slingshot! Catches balls off the Chocolate Vault and fires dead-center cross-foundry power shots at `drop_fud_f/u/d`, `drop_melt_m/e/l/t`, `captive_sugar_cube`, and `ramp_licorice_spiral`!
  - **LOWER-RIGHT GIANT CANDY KICKER BUMPER (`bumper_lower_kicker` at `[556, 728]`, `r=27 u`) + `F-U-D` 3-Drop Bank** replacing the right slingshot!
  - **5 Rock-Candy Pop Bumpers** (3 Upper-Left Lava Gorge + 1 Mid-Right Rogue Lemon + 1 Giant Lower-Right Kicker), **1 High-Speed Peppermint Spinner** (`spinner_peppermint_gorge`), **UPPER-CENTER CALDERA Rising Volcanic Sugar Anvil** (`rising_lava_anvil` at `[324, 194]`), and a **Vertical Volcanic Eruption Thermometer Ladder** up the lower-center spine!

---

## 2. Numbered Shot Map (4-Flipper Staggered Cross-Fire Foundry)

| # | Shot / Feature | Primary Flipper | Layout IDs | Feed / Flow Behavior |
|---|---|---|---|---|
| **1** | **Left Lava Arch & Diverter** | Right Main (`flip_right`) | `diverter_lava_gate`, `bumper_lava_orange`, `bumper_berry_pink`, `bumper_mint_turq` | Sends balls up the left volcanic chute past `diverter_lava_gate` into the 3-bumper Lava Gorge and Upper Caldera. |
| **2** | **Center-Right Peppermint Gorge Spinner** | Left Main (`flip_left`) | `spinner_peppermint_gorge`, `hole_foundry_scoop` | Wide-open ballistic line from `flip_left` ripping straight through the 6-frame Peppermint Disc Spinner directly into `hole_foundry_scoop` (which starts Foundry Modes and ejects cleanly toward `flip_left`!). |
| **3** | **Sweeping Licorice Spiral Ramp** | Right Main (`flip_right`) or Lower-Left Wing (`flip_left_wing`) | `ramp_licorice_spiral`, `rail_caramel_cross` | Center-mid entrance (`[318, 444]`) climbing behind the Sugar Golem, sweeping around `toy_peppermint_gear`, and returning down `rail_caramel_cross` cleanly into `roll_right_funnel` onto the elevated `flip_right`! |
| **4** | **Crowned Sugar Golem & `M-E-L-T` Barricade** | Left Main (`flip_left`), Right Main (`flip_right`), or Lower-Left Wing (`flip_left_wing`) | `drop_melt_m`, `drop_melt_e`, `drop_melt_l`, `drop_melt_t`, `toy_sugar_golem` | Knocking down all 4 horizontal `M-E-L-T` drop targets cracks off the Sugar Golem's crystal `chest_armor` (exposing `magma_core`), raises **`rising_lava_anvil`**, and lights `lamp_golem_cracked`; bashing the exposed Golem pops his hinged gold `crown` (`0° -> -28°`) to launch **Sugar Golem Siege Multiball**! |
| **5** | **Cross-Table Molten Cauldron Jump Ramp** | Mid-Right Upper (`flip_mid_right`) | `ramp_cauldron_jump`, `hole_cauldron_lock`, `hole_chocolate_vuk` | Signature diagonal jump shot fired leftward from `flip_mid_right` (`restAngleDeg: 140°`, dead-center sweet spot!) launching balls straight into the **Bubbling Copper Cauldron Lock (`hole_cauldron_lock`)**! Locked balls ride the under-deck subway to `hole_chocolate_vuk` (`[182, 456]`), which ejects cleanly right across to **`flip_right`** for immediate `ramp_licorice_spiral` combos! |
| **6** | **Lower-Right `F-U-D` 3-Drop Bank & Giant Kicker Bumper** | Lower-Left Wing (`flip_left_wing`) or Left Main (`flip_left`) | `drop_fud_f`, `drop_fud_u`, `drop_fud_d`, `bumper_lower_kicker`, `bumper_lemon_rogue` | Cross-table wing-flipper target wall! Completing `F-U-D` advances the 3-step Wing Combo Ladder (`lamp_wing_combo_1..3`), boosts `bumper_lower_kicker` to `250K/hit`, and raises `post_magma_save` for 15 s! |
| **7** | **Mid-Right Captive Sugar Cube** | Mid-Right Upper (`flip_mid_right`), Lower-Left Wing (`flip_left_wing`), or Left Main (`flip_left`) | `captive_sugar_cube` | Angled faceted turquoise sugar cube sliding on a short brass track. Every 2 bash hits advances **Boiler Heat Multiplier** (`lamp_heat_1..3`: `2X -> 3X -> 5X`). |
| **8** | **Left Chocolate Vault `B-A-K-E` & Caldera Standups** | Right Main (`flip_right`) / Lower-Left Wing (`flip_left_wing`) | `target_bake_b`, `target_bake_a`, `target_bake_k`, `target_bake_e`, `target_caldera_1`, `target_caldera_2`, `char_forge_imps` | 4 vertical targets along the Chocolate Vault doors plus 2 mid-left Caldera Crystal targets. Completing `B-A-K-E` lights **`kickback_lava_left`**, cheers `char_forge_imps`, and qualifies the next Foundry Mode at `hole_foundry_scoop`. |
| **9** | **Asymmetric Lower Lanes, Wing Shelf & Magma Save Post** | Automatic / Nudge | `roll_left_wing_feed`, `roll_left_escape`, `roll_right_funnel`, `roll_right_outlane`, `post_magma_save`, `kickback_lava_left` | Left balls drop onto `flip_left_wing` (`roll_left_wing_feed`) or down the Lava Escape chute (`roll_left_escape` guarded by `kickback_lava_left`). Right balls funnel past `bumper_lower_kicker` through `roll_right_funnel` onto the staggered-high `flip_right`. `post_magma_save` (`[388, 844]`) pops cleanly above the flipper gap so saved balls deflect right onto a flipper and never wedge. |

---

## 3. Scoring, Modes, Multiballs & Rules

### Skill Shots (Left-Side Plunger Launch)
- **Vent Plunge (`roll_skill_vent`, `lamp_roll_skill_vent`):** Soft launch clipping the upper-left volcanic vent -> `300,000` pts + `kickback_lava_left` lit.
- **Caldera Peak (`roll_skill_peak`, `lamp_roll_skill_peak`):** Medium launch across the top arch into a flashing `H-O-T` chute (`roll_hot_h/o/t`) -> `650,000` pts + `+1` Bonus Multiplier step.
- **Peppermint Mill Super Skill Shot (`roll_skill_mill`, `lamp_roll_skill_mill` -> immediate `flip_mid_right -> ramp_cauldron_jump` within 5 s):** `2,000,000` pts + Instant Lock 1 (`lamp_lock_1`)!

### Combos & Boiler Heat Multiplier
- **Royal Confection Combo (`3,000,000` pts):** Chain **`flip_right -> ramp_licorice_spiral -> rail_caramel_cross -> flip_mid_right` (or `flip_right`) -> `ramp_cauldron_jump -> hole_cauldron_lock`** within 6.0 s! Triggers cheer animations on `char_forge_imps` and `char_gingerbread_guard`!
- **Wing-Shot Combo (`lamp_wing_combo_1..3`):** Back-to-back shots fired off `flip_left_wing` into `drop_fud_f/u/d`, `drop_melt_m/e/l/t`, `captive_sugar_cube`, or `ramp_licorice_spiral` climb `350K -> 750K -> 1,500,000`!
- **Boiler Heat (`captive_sugar_cube`, `lamp_heat_1..3`):** Every 2 bash hits raises active Playfield Scoring Multiplier (`2X` for 20 s -> `3X` -> `5X`), stacking over all Modes & Multiballs.

### Rising Under-Table Obstacle: **THE RISING VOLCANIC SUGAR ANVIL (`rising_lava_anvil`)**
- **Location:** **Upper-Center Caldera** (`opening`: `[324, 194]` radius `36 u`; active `solid`: radius `26 u`) — completely distinct in position and play role from Abyss Carnival's lower-center hatch!
- **Hidden State (DOWN):** Flush riveted hammered-copper volcanic vent hatch (`hatch_closed`) — balls roll cleanly through the upper caldera without collision. On the `ball_plane` anvil layer, frame 0 (`anvil_hidden`) is fully transparent so painted emergence growth (`anvil_hidden -> anvil_emerging -> anvil_up_idle -> anvil_up_hit`) runs purely frame-by-frame at constant scale (`0.74`) with zero runtime scale interpolation needed.
- **Raise Trigger & Score Thresholds:** Raises at **`2,000,000`, `5,500,000`, `9,000,000`, ...** (initial `2.0M`, repeating every `+3.5M` — thresholds crossed by the anvil's own bonus do not re-trigger), OR start of **Cauldron Boil / Sugar Golem Siege / Peppermint Overdrive / Grand Volcanic Sugar Eruption Multiball**, OR completing **`M-E-L-T`** drops. Waits until no ball overlaps `opening`, vents steam (`sfx_lava_anvil_rise.wav`), and plays the painted emergence frames in `0.48 s`.
- **Re-Trigger, Timer Pause, Non-Stacking Surge, Ball-Drain Persistence & Lamps:**
  - Re-triggering while UP resets the `35 s` hold timer to `35 s` and preserves the current bash hit count.
  - Ultra-bouncy upper-caldera ricochet anvil (`reboundImpulse = 640`) awarding **`600,000` pts per slam** (`sfx_lava_anvil_hit.wav`) and activating a non-stacking **`+1X` Boiler Heat surge for `12 s`** (each slam refreshes the `12 s` timer).
  - Six slams detonates a **`6,000,000` MOLTEN ANVIL ERUPTION** (`sfx_jackpot.wav`) and lowers flush (`sfx_lava_anvil_lower.wav`); otherwise stays raised for `35 s` (timer paused during the 4 primary/wizard multiballs, not add-a-ball).
  - Both raised state and hit count persist across ball drains (resetting on a new game).
  - **Anvil Lamps (`"lamps"` list: `lamp_wizard_eruption`, `lamp_lock_1..3`):** While the anvil is UP, these 4 lamps run a synchronized molten amber-lemon chase (fast-blinking during the final `6 s` warning) and strobe together on every anvil slam before returning to normal lock/wizard states when lowered.

### 6 Stackable Foundry Modes (Vertical Thermometer Ladder `lamp_mode_*`, started at `hole_foundry_scoop`)
1. **Taffy Flood (`lamp_mode_taffy_flood`, 35 s):** `spinner_peppermint_gorge` blazes turquoise at `95,000`/rev; every 18 spins lights a `3,000,000` Taffy Jackpot on `ramp_licorice_spiral`.
2. **Imp Chocolate Heist (`lamp_mode_imp_heist`, 35 s):** `target_bake_b/a/k/e` + `hole_chocolate_vuk` flash lava-orange; hit all 4 `B-A-K-E` targets (`350K` each) then shoot `ramp_cauldron_jump` for `3,500,000` Vault Heist bonus!
3. **Peppermint Whirl (`lamp_mode_mint_whirl`, 35 s):** `toy_peppermint_gear` spins at `34 RPM`; all **5** Rock-Candy Pop Bumpers (including `bumper_lower_kicker`!) surge to `140,000`/hit; 18 bumper hits pays `3,200,000`.
4. **Golem Crackdown (`lamp_mode_golem_crack`, 35 s):** `drop_melt_m/e/l/t` reset immediately on completion; every drop pays `300K`, and exposing the Golem's core pays `4,000,000`!
5. **Caramel Ramp Rush (`lamp_mode_caramel_rush`, 35 s):** Alternating `ramp_licorice_spiral` and `ramp_cauldron_jump` escalates `800K -> 1.6M -> 2.8M -> 4.5M`.
6. **Gingerbread Siege (`lamp_mode_ginger_siege`, 40 s):** `drop_fud_f/u/d`, `target_caldera_1`, `target_caldera_2`, and `captive_sugar_cube` flash hot-pink in a 4-stage hurry-up (`3,500,000 -> 5,000,000`) while `char_gingerbread_guard` cheers on every stage!

### 3 Tiered Multiballs
1. **CAULDRON BOIL MULTIBALL (3-Ball Primary):** Shoot `ramp_cauldron_jump` (via `flip_mid_right`) to lock 3 balls in `hole_cauldron_lock` (`lamp_lock_1..3`; each lock routes through `hole_chocolate_vuk` onto `flip_right`). Launches 3-ball frenzy where all 6 shot arrows pay **`1,600,000` Lava Jackpots** (`+400K` each); 3 Jackpots lights **CAULDRON SUPER JACKPOT (`5,500,000` x Boiler Heat)** via `ramp_cauldron_jump` (`lamp_super_jackpot`)!
2. **SUGAR GOLEM SIEGE MULTIBALL (2-Ball / 3-Ball Add-A-Ball):** Knock down `M-E-L-T` twice and bash the exposed Sugar Golem (`toy_sugar_golem`) 4 times to pop his hinged gold crown! Starts 2-ball siege where every Golem hit pays `1,250,000`, both ramps pay `2,200,000` Crown Jackpots, and completing `B-A-K-E` adds a 3rd ball!
3. **PEPPERMINT OVERDRIVE MULTIBALL (3-Ball Mini-Wizard):** Complete 3 Thermometer Modes + 1 Multiball. `toy_peppermint_gear` spins at `34 RPM`, `post_magma_save` rises for 20 s, `spinner_peppermint_gorge` pays `3X`, and `hole_foundry_scoop` + both ramps pay **`3,200,000` Overdrive Jackpots**.

### Wizard Mode: **GRAND VOLCANIC SUGAR ERUPTION** *(supports 4-ball if cap expands; 3-ball default)*
- **Qualification:** Play all 6 Thermometer Modes (`lamp_mode_*`) + start both Cauldron Boil and Sugar Golem Siege -> `lamp_wizard_eruption` blazes lemon-gold at top of the spine (`[384, 534]`). Shoot `hole_foundry_scoop` or `ramp_cauldron_jump` to erupt!
- **Rules (60 s, 20 s Ball Save):** Every major arrow + Sugar Golem blazes gold for `2,500,000` Eruption Jackpots; every 3 Jackpots lights a **`12,000,000` Crown Eruption Super Jackpot** inside `hole_cauldron_lock`; 2 Super Jackpots triggers **Victory Meltdown** (`5,000,000`/ramp).

### End-of-Ball Bonus, Kickback & Extra Balls
- **Bonus Multiplier (`lamp_mult_2x`, `lamp_mult_3x`, `lamp_mult_5x`, `lamp_mult_8x`, `lamp_mult_10x`):** Completing upper-right `H-O-T` chutes (`roll_hot_h/o/t`, flipper lane-change supported) steps `2X -> 3X -> 5X -> 8X -> 10X`.
- **Kickback (`kickback_lava_left`):** Lit on Ball 1 (`lamp_kickback_ready`), relit via `B-A-K-E` or Vent Skill Shot.
- **Extra Ball (`lamp_extra_ball`):** Lit at `hole_chocolate_vuk` / `hole_foundry_scoop` on 2nd Multiball or 4th Thermometer Mode (max 2 per game).

---

## 4. Engine Behavior Notes
- **Left-Side Plunger:** `plunger_main` sits at `laneCenterX = 36.0`, launching upward past `gate_plunger_left` left-to-right around the top volcanic arch.
- **4 Asymmetric Flippers:** Left button actuates `flip_left` + `flip_left_wing` simultaneously; Right button actuates staggered-high `flip_right` + `flip_mid_right` simultaneously (optional two-stage button hold supported).
- **Zero Triangular Slingshots:** `slingshots` is intentionally empty `[]`; lower-left kick/flow is driven by `flip_left_wing` and lower-right ricochet energy is driven by `bumper_lower_kicker` (`r=27 u`) + `drop_fud_f/u/d`.
- **3-Layer Destructible Toy (`toy_sugar_golem`):** `magma_core` (`under_ball`) pulses beneath `chest_armor` (`over_ball`) while `crown` (`over_ball`) tilts `0° -> -28°` on bash impacts.
- **Exact Placement Contract:** Every rendered part and toy layer includes `"placement"` and every flipper includes measured `"baseRadius"`/`"tipRadius"` in `layout.json`. All 72 single-source lamps match painted dark copper sockets 1:1 with 0% occlusion.

---

## 5. Complete Base Point Values, Timers, Bonus Formula & 120 Hz Show Architecture (Zero Code Guesswork)

### Base Switch & Feature Points (All Multiplied by Active Boiler Heat)
| Switch / Action | Base Points | Notes |
|---|---|---|
| Left Lava Arch (`diverter_lava_gate` / gorge loop) | `30,000` | Feeds 3-bumper Lava Gorge |
| Licorice Spiral Ramp (`rail:ramp_licorice_spiral`) | `125,000` | Returns via `rail_caramel_cross` to `roll_right_funnel` -> `flip_right` |
| Molten Cauldron Jump (`rail:ramp_cauldron_jump`) | `175,000` | Signature `flip_mid_right` shot feeding `hole_cauldron_lock` |
| Rock-Candy Pop Bumpers (`bumper_*`) | `30,000` | `bumper_lower_kicker` upgrades to `250,000` after `F-U-D`; all 5 surge to `140,000` in Peppermint Whirl |
| Rollover Lanes (`roll_hot_*`, lower lanes) | `5,000` | Completing `H-O-T` pays `150,000` + `+1` Bonus X |
| Standup Targets (`target_bake_*`, `target_caldera_*`) | `20,000` | Completing `B-A-K-E` pays `300,000` + lights `kickback_lava_left` + qualifies Foundry Mode |
| Drop Targets (`drop_melt_*`, `drop_fud_*`) | `35,000` | `M-E-L-T` completion pays `250,000` + cracks Golem armor + raises `rising_lava_anvil`; `F-U-D` pays `250,000` + raises `post_magma_save` 15 s |
| Captive Sugar Cube (`captive_sugar_cube`) | `60,000` | Advances Boiler Heat (`2X -> 3X -> 5X`) and counts toward Wing Combos |
| Peppermint Spinner (`spinner_peppermint_gorge`) | `6,000` / half-rev | Rising pitch `+0.35` semitones/rev (max `+6 st`); `95,000`/rev during Taffy Flood |
| Foundry Scoop / Chocolate VUK (`hole_*`) | `50,000` | Starts Foundry Mode / ejects locked balls to `flip_right` |
| Cauldron Lock (`hole_cauldron_lock`) | `250,000` | Virtual locks 1–2; Lock 3 launches Cauldron Boil Multiball |
| Multiball Start Award | `600,000` (Cauldron/Golem), `1,000,000` (Overdrive/Eruption) | Ball saves: `15 s` Cauldron, `12 s` Golem, `15 s` Overdrive, `20 s` Grand Eruption |
| Ball Save / Mode Start Save Post | `12 s` ball save at ball start (paused in left plunger lane); `10 s` `post_magma_save` on Mode Start | `3` balls per game; tilt warns on nudges 1–2 (`"BOILER WARNING!"`) and tilts on nudge 3 |

### End-of-Ball Bonus Formula (Rhythmic Animated Tally)
`Base Bonus = (Shots x 30,000) + (Rollovers x 2,500) + (Standups x 5,000) + (Drops x 12,000) + (Bumpers x 1,500) + (Locks x 60,000) + (Anvil Slams x 60,000)`, multiplied by active Bonus Multiplier (`1X / 2X / 3X / 5X / 8X / 10X`), tallied bottom-up along `lamp_mult_*` before serving the next ball.

### 120 Hz Show & Choreography Specification (`layout.json["presentation"]` & `layout.json["shows"]`)
- **Complete Volcanic Foundry Show Suite (`check_shows.py`: `0 points`, `0` unassigned parts, `0` unassigned events)** covering `attract`, `start`, `ball`, `launch`, `skill_shot`, `flip:left/right`, all 5 color-coded rock-candy bumpers (incl. giant lower-right pink kicker!), `M-E-L-T` & `F-U-D` drops + Sugar Golem crown pop, `B-A-K-E` & Caldera standups, `H-O-T` & lower rollovers, Peppermint spinner & gear, captive sugar cube, both ramps/wireform, Royal & Wing combos, all 3 holes, `mode_start`, `mode_complete`, `tower_rise` / `up:` / `hit:` / `sunk:rising_lava_anvil`, `multiball_start`, `jackpot`, `mode_start:wizard`, `extra_ball`, `ball_save`, `enter:kickback_lava_left`, `multiballEnd`, `bonus`, `tilt`, `drain`, and `game_over`.
- **Extended Track Types:** Uses identical 120 Hz `"toy"` (`angle`/`rpm` + `"ease"`), `"ballTrail"`, `"message"` (2-line HUD banner inside spotless smoked-glass bay), and `"mode_start:wizard"` conventions documented in Abyss Carnival, strictly obeying `<= 2.4 Hz` large-flash seizure safety and smooth Reduce Motion fade rules.
