# Molten Sugar Kingdom — Blank-Page Table, Hardware & Ruleset Design (v3)

## 1. World, Theme & Aesthetic
- **Full Name:** Always written **Molten Sugar Kingdom** across every visual, menu, HUD, and document.
- **Theme:** A blazing subterranean hammered-copper candy foundry built inside an erupting caramel volcano — an asymmetric stepped copper blast-furnace cabinet, a towering **King Caramel Golem** defended by three real solid break-apart armor plates, a **Bubbling Copper Cauldron** where players pour and overboil royal candy batches, an **Upper-Caldera Rising Lava Anvil** that tempers permanent ball multipliers, a spinning **Peppermint Foundry Gear**, **Twisted Licorice Spiral** and **Molten Caramel Jump** crossing ramps, mischievous copper-helmeted **Candy Forge Imps** guarding a Chocolate Vault, and an armored **Gingerbread Guard**.
- **Palette:** Molten Lava Orange (`#FF6400`), Hot Berry Pink (`#FF1A8C`), Lemon Butterscotch Gold (`#FFD826`), Electric Mint Turquoise (`#00F0D8`), Hammered Burnished Copper (`#C87A3C`), Deep Obsidian Espresso Basalt (`#1D0E14` rolling lanes for razor-sharp bright mirror-chrome ball tracking).
- **Ball Clarity Rule:** Zero gumballs, pearls, or chrome-ball lookalikes anywhere on the playfield, toys, surrounds, backglass, title, or HUD frames; unlit flashers are dark matte smoked-bronze bezels, and decorative candies are angular faceted rock-candy crystals, peppermint gears, twisted licorice strands, chocolate bars, and gold crowns.
- **Coordinate System:** **`720 x 960` table units (`3:4` stepped copper-boiler widebody)**, origin top-left, `+y` down, ball diameter **`22.0` units**, minimum path clearance **`34.0` units**.
- **100% Original Cabinet Silhouette & Lower Architecture:**
  - **Asymmetric Stepped & Chamfered Copper Boiler Frame:** Inset left elevated boiler-piston plunger chamber (`x=30..76`, `laneCenterX=53.0`, `restTopY=656.0`, `maxPullUnits=52.0`, `width=34.0`, `rodHeight=62.0`, `springHeight=52.0`), convex right-skewed Volcanic Caldera Dome crowning at `(508, 22)`, faceted tapered right copper boiler flank (`x=658..686`), and deep double-chamfered copper boiler apron (`wall_apron_left`, `wall_apron_right`).
  - **ZERO Mirrored Triangular Slingshots!** Replaced by the Lower-Left Wing Flipper (`flip_left_wing` at `[134, 720]`) and Lower-Right Giant Candy Kicker Bumper (`bumper_lower_kicker` at `[546, 718]`, `r=27 u`) + angled `F-U-D` 3-Drop Bank (`drop_fud_f/u/d`).
  - **Four Staggered Asymmetric Flippers:** `flip_left` (`[274, 868]`, `100 u`) paired with `flip_right` staggered **`24 u` higher** (`[508, 844]`, `102 u`), plus `flip_left_wing` (`[134, 720]`, `72 u`) and mid-right cross-fire `flip_mid_right` (`[628, 496]`, `72 u`).
  - **Zero Ramp Occlusion:** All 5 pop bumpers (`bumper_lava_orange`, `bumper_berry_pink`, `bumper_mint_turq`, `bumper_lemon_rogue`, `bumper_lower_kicker`), `toy_peppermint_gear`, `rising_lava_anvil`, all drop/standup targets, and all 77 single-source lamp inserts sit cleanly in the open.

---

## 2. Numbered Shot Map (4-Flipper Cross-Fire Foundry)

| # | Shot / Feature | Primary Flipper | Layout IDs | Feed / Flow Behavior |
|---|---|---|---|---|
| **1** | **Left Lava Arch & Diverter** | Right Main (`flip_right`) | `diverter_lava_gate`, `bumper_lava_orange`, `bumper_berry_pink`, `bumper_mint_turq` | Sends balls up the left volcanic chute past `diverter_lava_gate` into the open 3-bumper Lava Gorge (`MAGMA BRITTLE` batch) or, when open, straight into the Upper Caldera Overflow express. |
| **2** | **Peppermint Gorge Spinner & Overboil Vent** | Left Main (`flip_left`) | `spinner_peppermint_gorge`, `hole_overboil_vent` | Wide-open ballistic line from `flip_left` ripping straight through the 6-frame Peppermint Spinner (`CITRUS CRYSTALS` batch) into `hole_overboil_vent` (stokes Press-Your-Luck Overboil `1X -> 2X -> 4X -> 6X` & collects Extra Ball; ejects cleanly with zero collisions onto `flip_right`!). |
| **3** | **Sweeping Licorice Spiral Ramp** | Right Main (`flip_right`), Left Main (`flip_left`), or Wing (`flip_left_wing`) | `ramp_licorice_spiral`, `rail_caramel_cross` | Center-mid entrance (`[328, 462]`) climbing behind King Caramel (`CARAMEL GLAZE` batch) and returning down `rail_caramel_cross` cleanly through `roll_right_funnel` onto the staggered-high `flip_right`. |
| **4** | **King Caramel Golem Throne & Radial Bash-Armor** | All 4 Flippers | `target_golem_left_fist`, `target_golem_chest_core`, `target_golem_right_fist`, `toy_sugar_golem` | Solid circular-faceted volcanic throne (`wall_panel_golem_throne`) ringed by 3 exposed radial solid armor bash standups (ZERO angular drop-guarded pockets!). Cracking all 3 shatters King Caramel's armor and erupts 3-Ball **King Caramel Shatter Multiball** immediately! |
| **5** | **Cross-Table Molten Cauldron Jump Ramp** | Mid-Right Cross-Fire (`flip_mid_right`) | `ramp_cauldron_jump`, `hole_cauldron_pour`, `hole_chocolate_vuk` | Signature diagonal jump fired leftward from `flip_mid_right` (`restAngleDeg: 140°`) into the **Bubbling Copper Cauldron (`hole_cauldron_pour`)** to **POUR & CASH** Ready Candy Batches (or launch The Great Sugar Eruption). Ball routes through the under-deck subway to `hole_chocolate_vuk` (`[214, 488]`), which ejects cleanly with zero collisions directly onto `flip_right`! |
| **6** | **Lower-Right `F-U-D` 3-Drop Bank & Giant Kicker** | Lower-Left Wing (`flip_left_wing`) or Left Main (`flip_left`) | `drop_fud_f`, `drop_fud_u`, `drop_fud_d`, `bumper_lower_kicker`, `bumper_lemon_rogue` | Angled wing-flipper target wall flush along the right boiler flank. Completing `F-U-D` pours `+50%` into `ROYAL FUDGE`, boosts `bumper_lower_kicker` to `220K/hit`, and raises `post_magma_save` for `14 s`. |
| **7** | **Mid-Right Captive Sugar Cube** | Mid-Right (`flip_mid_right`), Wing (`flip_left_wing`), or Left Main (`flip_left`) | `captive_sugar_cube` | Faceted turquoise sugar cube on a short brass track. Each bash adds **`+350,000`** directly to the **Forge Pot** (cashed on Golden Temper Supernova!), toggles `diverter_lava_gate`, and every 3rd hit arms `kickback_caramel_left`. |
| **8** | **Left Chocolate Vault `B-A-K-E` & Caldera Crystals** | Right Main (`flip_right`) / Wing (`flip_left_wing`) | `target_bake_b`, `target_bake_a`, `target_bake_k`, `target_bake_e`, `target_caldera_1`, `target_caldera_2`, `char_forge_imps` | 4 vertical Chocolate Vault standups (`+50%` `ROYAL FUDGE` + arms `kickback_caramel_left` on completion) plus 2 mid-left Caldera Crystal standups (`+8` Citrus Crystals progress each). |
| **9** | **Asymmetric Lower Lanes, Sticky Caramel Kicker & Magma Save Post** | Automatic / Nudge | `roll_left_wing_feed`, `roll_left_escape`, `roll_right_funnel`, `roll_right_outlane`, `post_magma_save`, `kickback_caramel_left` | Left balls drop onto `flip_left_wing` (`roll_left_wing_feed`) or down `roll_left_escape` (guarded by `kickback_caramel_left`). Right balls funnel past `bumper_lower_kicker` through `roll_right_funnel` onto `flip_right`. `post_magma_save` (`[392, 846]`) rises cleanly above the staggered flipper gap. |

---

## 3. Original Volcanic Candy-Forging Ruleset (Zero Overlap With Any Other Table)

### Unique Skill Shots — Thermometer Sweet-Spot & Forge Snap
- **Thermometer Sweet-Spot Plunge (`skill_shot:sweet_spot`):** While the ball rests in the inset Left Boiler-Piston Cannon (`plunger_main`), a bright turquoise Sweet-Spot sweeps back and forth across the 3 upper-arch pressure gauge sensors (`roll_gauge_low`, `roll_gauge_mid`, `roll_gauge_high`, `lamp_roll_gauge_*`). Plunging through the currently lit gauge gate awards **`750,000` pts + instant `+50%` Ingredients on the next incomplete Candy Batch + `10 s` `+1X` Magma Heat Boost**!
- **Boiler Forge Snap (`skill_shot:forge_snap`):** Plunge full power all the way around the right-skewed Caldera Dome straight down to `flip_mid_right` and one-touch snap up `ramp_cauldron_jump` before touching any lower flipper or bumper -> **`1,750,000` pts + instant `100%` Batch Ready + arms `kickback_caramel_left`!**

### Press-Your-Luck Royal Recipe Forge (4 Simultaneous Untimed Candy Batches — NO 6 Timed Scoop Modes!)
Fill all **4 Candy Batches** (`lamp_batch_*` vertical spine) in **ANY order** with **ZERO timers while collecting ingredients**:
1. **`CARAMEL GLAZE` (`lamp_batch_caramel_glaze`):** 3 shots up `ramp_licorice_spiral` (`250K / 400K / 600K`) = `100%` Ready.
2. **`MAGMA BRITTLE` (`lamp_batch_magma_brittle`):** 12 hits on the 5 Rock-Candy Pop Bumpers (`45K` each; `bumper_lower_kicker` = `110K`) = `100%` Ready.
3. **`CITRUS CRYSTALS` (`lamp_batch_citrus_crystals`):** 24 half-turns on `spinner_peppermint_gorge` (`28K`/half-turn) OR hits on `target_caldera_1/2` (`+8` turns each) = `100%` Ready.
4. **`ROYAL FUDGE` (`lamp_batch_royal_fudge`):** Complete `B-A-K-E` (`+50%`) and/or `F-U-D` (`+50%`) (`95K`/target) = `100%` Ready.

**Press-Your-Luck Pour, Overboil & Royal Blend Rules:**
- **POUR & CASH (`batch_poured`):** As soon as any Batch hits `100%` (`batch_ready`), shoot `ramp_cauldron_jump -> hole_cauldron_pour` to pour and cash **`2,400,000` x Batch Overboil Heat (`1X/2X/4X/6X`) x Ball Forge Temper (`1X..5X`)** — AND immediately trigger the **Rising Lava Anvil**!
- **PUSH YOUR LUCK AT THE OVERBOIL VENT (`batch_overboil`):** Before pouring, shoot `hole_overboil_vent` to stoke the boiler! Each stoke escalates active Ready Batch Heat **`1X -> 2X -> 4X -> 6X`** (`lamp_overboil_2x/4x/6x`), pays **`+850,000`**, raises `post_magma_save` for `14 s`, and starts/resets a volatile **`15 s` Boil-Over Timer** (`batch_boilover_warn` during final `4 s`).
  - Pour into the Cauldron BEFORE the `15 s` timer expires to cash up to **`14,400,000` x Forge Temper**!!
  - If the `15 s` timer runs out (`batch_boilover`), steam vents off and Batch Heat drops back to **`1X`**, while your Batch stays **`100%` Ready** (never lost!) so you can pour safely or stoke again.
- **ROYAL BLEND BONUS (`batch_royal_blend`):** Pouring 2, 3, or all 4 Ready Batches in a single Cauldron shot awards ALL of them simultaneously with **`+50%` Royal Blend Bonus per extra batch** (`1.5X / 2.0X / 2.5X` total pour!).

### Multiball #1 — KING CARAMEL SHATTER MULTIBALL (3-Ball Instant Radial Bash-to-Shatter!)
- Bash King Caramel Golem's **3 radial solid armor plates** ringing his circular volcanic throne (`target_golem_left_fist`, `target_golem_chest_core`, `target_golem_right_fist`; `120K` each, `golem_armor_crack`) — zero angular drop-guarded pockets!
- Cracking the 3rd radial armor plate **SHATTERS** his rock-candy torso, pops his gold crown (`0° -> -28°`), exposes his blazing `magma_core`, and **IMMEDIATELY erupts 3-Ball King Caramel Shatter Multiball** (`multiball_start:shatter`, `750,000` start, `16 s` Ball Save)!
- **Molten Shard & Mega-Crack Wave Escalation:**
  - All 6 lit shot arrows pay **`1,400,000` Molten Shard Jackpots** (`+350K` each, uncapped, multiplied by Ball Forge Temper, `jackpot:shard`).
  - Direct bashes on King Caramel's exposed **`target_golem_chest_core`** or gauntlets (`target_golem_left_fist` / `target_golem_right_fist`) score a **MEGA-CRACK CORE JACKPOT (`3,600,000` x Wave Number, `jackpot:core`)**!
  - Every **3 Core Jackpots** triggers an **Armor Regeneration Wave (`golem_wave_regen`, `+2,500,000`)**: all 3 radial armor plates re-energize; shattering them mid-multiball boosts Core Jackpots to `Wave 2 (7.2M)`, `Wave 3 (10.8M)`, and beyond!

### Multiball #2 — CALDERA OVERFLOW MULTIBALL (2-Ball Escalating up to 5 Simultaneous Balls!)
- Every switch, spinner spin, bumper hit, and Sugar Chain fills the **Magma Thermometer (`lamp_thermo_1..4`: `25% / 50% / 75% / 100%`, `thermometer_step`)**.
- At `100%` (`caldera_primed`), `diverter_lava_gate` swings open (`58°`). Shooting the Left Lava Arch or either ramp immediately erupts **Caldera Overflow Multiball** (`multiball_start:caldera`, `800,000` start, `14 s` Ball Save), beginning with **2 balls**!
- **Auto-Escalating Eruption (`caldera_escalate`):** Every **6 lit shots** automatically blasts **+1 MORE BALL** from the left boiler cannon up to **5 simultaneous balls** (`2 -> 3 -> 4 -> 5`) AND doubles every **Volcano Jackpot (`jackpot:volcano`: `1,100,000 -> 2,200,000 -> 4,400,000 -> 8,800,000`)**! Stacks fully with King Caramel Shatter Multiball!

### Rising Under-Table Obstacle — THE RISING LAVA ANVIL (`rising_lava_anvil`)
- **Location:** Wide-open Upper-Center Caldera (`opening: [323.5, 196.5]` `r=38 u`; active `solid: r=27 u`).
- **Distinct Physics & Timing:** Rises in **`0.62 s`**, holds for **`42.0 s`**, `reboundImpulse = 685.0 u/s`.
- **Raise Triggers:** Pouring ANY Candy Batch at `hole_cauldron_pour`, OR passing accelerating score milestones **`2,500,000`, `6,000,000`, `10,500,000`, `16,000,000`, ...** (`+3.5M, +4.5M, +5.5M, +6.5M...`; milestones crossed by Golden Temper Supernova do not re-trigger), OR starting **The Great Sugar Eruption**. Engine vents steam (`tower_rise`) and waits until no ball overlaps `opening` before raising (`up:rising_lava_anvil`).
- **4 Heavy Forge Strikes -> Permanent Ball Temper & Golden Temper Supernova:**
  - Each heavy strike (`hit:rising_lava_anvil`) pays **`750,000` pts**, pours **`+1,250,000`** into the **Forge Pot** (starts at `3,000,000` per ball), and **PERMANENTLY adds `+1X` Ball Forge Temper** (up to `5X` for the rest of the current ball — multiplying all Batch Pours & Jackpots!).
  - The **4th Forge Strike** detonates **`GOLDEN TEMPER SUPERNOVA`** (`bonus:golden_temper`): cashes **`100%` of the Forge Pot** (minimum **`8,000,000`**, climbing far higher with Captive Sugar Cube hits!), injects an **`18 s` 2-Ball Forge-Spark Add-A-Ball** (`multiball_start:forge_spark`, if `< 5` balls in play), and lowers the Anvil flush!
  - **Timer & Drain Rules:** `42 s` timer runs live during standard play and regular multiballs, pausing only during **The Great Sugar Eruption**. Re-triggering while UP adds **`+15 s`** (capped at `42 s`) and keeps strike count. On ball drain, the Anvil retracts flush while **50% of the Forge Pot carries over** to the next ball (and permanent Ball Forge Temper resets to `1X`).

### Sugar Chain Combos, Captive Forge Cube, Saves, Bonus & Extra Balls
- **Sugar Chain (`4.2 s` window):** Alternating flipper shots (`flip_right -> ramp_licorice_spiral -> flip_mid_right -> ramp_cauldron_jump`, or `flip_left_wing -> F-U-D -> flip_left -> spinner_peppermint_gorge`) climb **`2X -> 3X -> 5X -> 8X`** (`combo:chain_2x/3x/5x/8x`, awarding **`450K / 900K / 1.8M / 3.6M`** and multiplying the chaining shot!).
- **Captive Sugar Cube (`captive_sugar_cube`):** Every bash (`forge_pot_feed`) scores `75,000` pts, feeds **`+350,000`** into the **Forge Pot**, toggles `diverter_lava_gate`, and every 3rd bash arms `kickback_caramel_left`.
- **Sticky Caramel Kicker (`kickback_caramel_left`):** Starts **UNLIT** on Ball 1; armed by completing `B-A-K-E`, 3 hits on `captive_sugar_cube`, or `skill_shot:forge_snap` (`kickback_lit`). Firing awards `150,000` pts (`enter:kickback_caramel_left`).
- **Magma Save Post (`post_magma_save`):** Rises for **`14 s`** on `F-U-D` completion or Overboil stoke (`post_up` / `post_down`).
- **Bonus Multiplier (`lamp_mult_2x/4x/6x/9x/12x`):** Completing `H-O-T` (`roll_hot_h/o/t`, flipper lane-change supported) awards `180,000` pts and steps **`2X -> 4X -> 6X -> 9X -> 12X`** (`bank:hot`).
- **Extra Ball (`lamp_extra_ball`):** Lit at `hole_overboil_vent` (`extra_ball:lit`) on pouring your **3rd unique Candy Batch** OR reaching **Wave 2** of King Caramel Shatter Multiball (max **2** per game; excess awards **`4,500,000` Royal Reserve Bonus**, `extra_ball:reserve_points`).

### Grand Finale — `THE GREAT SUGAR ERUPTION` (Untimed 5-Ball Volcano Boss Battle!)
- **Qualification (`wizard_lit`):** Pour all **4 Candy Batches** + Shatter **King Caramel** at least once + detonate **1 Golden Temper Supernova** -> `lamp_wizard_eruption` blazes gold! Shoot `hole_cauldron_pour` or `hole_overboil_vent` to erupt!
- **Rules (`mode_start:wizard`):** **Untimed 5-Ball Drain-Down Boss Battle** (`22 s` opening Ball Save, Rising Lava Anvil locked UP at `1,500,000`/strike!).
  - The erupting **Volcano Core** starts at **`100%` HP (`20` pips)**. Every lit shot arrow/ramp damages **`-5%` HP** (`2,800,000` Eruption Jackpot, `jackpot:eruption`), and every direct bash on King Caramel's core (`target_golem_chest_core`) or `rising_lava_anvil` slam damages **`-10%` HP** (`5,600,000`!).
  - Reaching **`0%` HP** detonates **`ROYAL CROWN SUPERNOVA` (`25,000,000` pts, `jackpot:crown_supernova`)** and starts endless **Victory Eruption Laps** (`mode_complete:eruption_victory`, **`4,500,000`** per ramp/core hit, `jackpot:victory_lap`) until only 1 ball remains (`wizard_end`).

---

## 4. Hardware Reset, Mechanics & Exact Base Point Table (Zero Engine Guesswork)

### Exact Reset & Mechanism Rules
- **King Caramel Radial Bash-Armor (`target_golem_left_fist`, `target_golem_chest_core`, `target_golem_right_fist`):** Reset intact when Shatter Multiball ends, upon every Armor Regeneration Wave (every 3 Core Jackpots), and on new game; armor cracks carry across single-ball drains.
- **King Caramel Hit Geometry:** Hits register strictly via the 3 radial solid armor bash standups mounted directly around King Caramel's circular-faceted volcanic basalt throne (`wall_panel_golem_throne`) — zero angular pockets and zero drop-guarded holes.
- **`F-U-D` Drops (`drop_fud_f/u/d`):** Reset UP `1.2 s` after all 3 drop targets fall, and at the start of every ball.
- **`B-A-K-E` Standups (`target_bake_b/a/k/e`):** Reset OFF `1.2 s` after all 4 targets light, and at the start of every ball.
- **`diverter_lava_gate`:** Rest CLOSED (`92°`, routing left-arch shots into the 3-bumper Lava Gorge); swings OPEN (`58°`) for `8.0 s` when `captive_sugar_cube` is hit or stays OPEN while Caldera Overflow is primed (`100%` Thermometer), returning CLOSED once a ball triggers Caldera Overflow.

### Base Switch Points & End-of-Ball Bonus Formula
| Switch / Feature | Base Points | Notes |
|---|---|---|
| Left Lava Arch (`diverter_lava_gate`) | `40,000` | Feeds Lava Gorge or Caldera Overflow |
| Licorice Spiral Ramp (`rail:ramp_licorice_spiral`) | `250,000` | Advances `CARAMEL GLAZE` (`250K / 400K / 600K`) |
| Cauldron Jump Ramp (`rail:ramp_cauldron_jump`) | `220,000` | Feeds `hole_cauldron_pour` for Batch Pour / Royal Blend |
| Rock-Candy Pop Bumpers (`bumper_*`) | `45,000` | `bumper_lower_kicker` pays `110,000` (`220,000` after `F-U-D`) |
| Rollover Lanes (`roll_*`) | `8,000` | Completing `H-O-T` pays `180,000` + steps Bonus X (`2/4/6/9/12X`) |
| Standups (`target_golem_*`, `target_bake_*`, `target_caldera_*`) | `120,000` (`golem`), `95,000` (`bake`/`caldera`) | Cracking all 3 radial Golem plates erupts Shatter Multiball; `B-A-K-E` pays `400,000` + arms `kickback_caramel_left` |
| Drops (`drop_fud_*`) | `95,000` | `F-U-D` completion pays `350,000` + `14 s` `post_magma_save` |
| Captive Sugar Cube (`captive_sugar_cube`) | `75,000` | `+350,000` Forge Pot + toggles `diverter_lava_gate` |
| Peppermint Spinner (`spinner_peppermint_gorge`) | `28,000` / half-turn | Advances `CITRUS CRYSTALS`; pitch rises `+0.38 st`/rev |
| Holes (`hole_cauldron_pour`, `hole_chocolate_vuk`, `hole_overboil_vent`) | `60,000` | Plus Pour / Overboil (`+850K`) / Royal Blend |

**End-of-Ball Bonus:** `Base Bonus = (Batches Poured x 150,000) + (Major Shots x 35,000) + (Armor/F-U-D Drops x 18,000) + (Standups x 9,000) + (Bumpers x 2,500) + (Anvil Strikes x 90,000) + (Rollovers x 3,000)`, multiplied by Bonus Multiplier (`1X / 2X / 4X / 6X / 9X / 12X`).

---

## 5. 120 Hz Presentation, LED Status Board Choreography & Overlap Contract
- **Zero Playfield Text Popups (Pure Physical Pinball Sightlines):** `presentation.playfieldPopupsEnabled: false`. Zero floating score numbers or banner boxes cover the rolling steel pinball. Every score award, recipe readout, Overboil timer, Anvil Forge Strike, Multiball reveal, and Volcano Boss HP readout is delivered on the sculpted copper **LED Status Board** (wide side panel on desktop/landscape iPad/Duo inner, and 2-bay `hud_strip` on phones/portrait iPad!).
- **Wide Panel & Portrait Strip Contract (`show_overlap_policy.json` v2.1):**
  - **High-Contrast Obsidian LED Glass (`>= 12:1` contrast):** Every active LED glass bay uses a deep `#030610` obsidian LED-matrix backdrop with a vivid colored perimeter neon rim, bright `#FFFDF5` hero titles, `#FFF4A6` payoff lines, and `#D6FCFF` telemetry tickers — NEVER same-hue fill behind same-hue text!
  - **True 3-Window Full-Board Takeover (tiers 7–10, `1.6–2.4 s`):** Major moments (`GOLEM SHATTER!`, `CALDERA OVERFLOW!`, `CORE MEGA-CRACK!`, `LAVA ANVIL UP!`, `GOLDEN TEMPER!`, `ROYAL BLEND!`, `GREAT SUGAR ERUPTION`, `CROWN SUPERNOVA!`, `BOILER TILT!`, `GAME OVER`) transform ALL THREE wide-panel windows simultaneously (giant 52–62 px hero title in Window 1, bold payoff in Window 2, live rolling `score_gold` + telemetry ticker in Window 3) AND transform BOTH bays of the portrait phone strip (`stripTitle` in Left Bay, `stripSubtitle` badge in Right Bay) before cleanly wiping back to live score!
  - **Mid-Tier Strip Banners (tiers 5–6, `1.2–1.5 s`) & Message Bay (tiers 1–4):** Wide panel keeps Score in Window 1 and Ball/Mult in Window 2 while Window 3 renders high-contrast 2-line messages (`line1YNorm: 0.562`, `line2YNorm: 0.678`, clearing `[0.604, 0.638]`). Portrait strip flips cleanly only for tiers 5–6+.
- **Shared Overlap Policy:** `layout.json["presentation"]["overlap"]` references `../../interface/show_overlap_policy.json` (`version: "2.1"`, dynamic GI baseline restoration, per-lamp priority release to `rules.lampStates`, `ball_serve` cancelled immediately on `launch`/`tilt`/`game_over`, `drain` suppressed when `ballsInPlay > 1` or `tiltLocked`, `cooldownSec: 0.42` on rapid anvil/jackpot flashes, `<= 2.4 Hz` safe + Reduce Motion smooth cosine fade).
- **100% Live `{value}` Text & Complete Lamp Rules:** Every single base and custom moment in `layout.json["moments"]` has a dedicated 120 Hz show with live `{brace}` values documented in `momentValues`, zero fixed numbers, and 100% lamp coverage in `rules.lampStates`.
- **Extended Track Primitives:** Uses smooth 120 Hz `"toy"` (`angle`/`rpm` + `"ease"`) and `"ballTrail"` (rendered on `elevated_balls` above ramps when riding ramps!).
