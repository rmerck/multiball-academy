# Molten Sugar Kingdom — Blank-Page Table, Hardware & Ruleset Design (v3.3)

## 1. World, Theme & Aesthetic
- **Full Name:** Always written **Molten Sugar Kingdom** across every visual, menu, HUD, and document.
- **Theme:** A blazing subterranean hammered-copper candy foundry built inside an erupting caramel volcano — an asymmetric stepped copper blast-furnace cabinet, a towering **King Caramel Golem** defended by three radial solid break-apart armor plates, a **Bubbling Copper Cauldron** where players pour and overboil royal candy batches, an **Upper-Caldera Rising Lava Anvil** that tempers permanent ball multipliers, a spinning **Peppermint Foundry Gear**, **Twisted Licorice Spiral** and **Molten Caramel Jump** crossing ramps, mischievous copper-helmeted **Candy Forge Imps** guarding a Chocolate Vault, and an armored **Gingerbread Guard**.
- **Palette:** Molten Lava Orange (`#FF6400`), Hot Berry Pink (`#FF1A8C`), Lemon Butterscotch Gold (`#FFD826`), Electric Mint Turquoise (`#00F0D8`), Hammered Burnished Copper (`#C87A3C`), Deep Obsidian Espresso Basalt (`#1D0E14` rolling lanes for razor-sharp bright mirror-chrome ball tracking).
- **Ball Clarity Rule:** Zero gumballs, pearls, or chrome-ball lookalikes anywhere on the playfield, toys, surrounds, backglass, title, or HUD frames; all 77 lamp sockets and open playfield holes are dead-matte dark obsidian recesses with burnished-copper lips, unlit flashers are dark matte smoked-bronze bezels, bumpers are jagged rock-candy jawbreakers bursting in molten caramel, and flippers are enameled cast-iron paddles topped with sculpted golden crowns.
- **Coordinate System:** **`720 x 960` table units (`3:4` stepped copper-boiler widebody)**, origin top-left, `+y` down, ball diameter **`22.0` units**, minimum path clearance **`34.0` units**.
- **100% Original Cabinet Silhouette & Lower Architecture:**
  - **Asymmetric Stepped & Chamfered Copper Boiler Frame (`wall_outer_shell`):** Inset left elevated boiler-piston plunger chamber (`x=30..76`, `laneCenterX=53.0`, `restTopY=656.0`, `maxPullUnits=52.0`, `width=34.0`, `rodHeight=62.0`, `springHeight=52.0`), convex right-skewed Volcanic Caldera Dome crowning at `(508, 22)`, stepped right copper flank hugging the mid-right molten caramel vat and riveted lower boiler wall, and deep double-chamfered copper boiler apron (`wall_apron_left` + lower-right `wall_outer_shell`).
  - **ZERO Mirrored Triangular Slingshots:** Replaced by the Lower-Left Wing Flipper (`flip_left_wing` at `[134, 720]`) and Lower-Right Giant Candy Kicker Bumper (`bumper_lower_kicker` at `[546, 718]`, `r=27 u`) + angled `F-U-D` 3-Drop Bank (`drop_fud_f/u/d`).
  - **Four Staggered Asymmetric Flippers:** `flip_left` (`[274, 868]`, `100 u`) paired with `flip_right` staggered **`24 u` higher** (`[508, 844]`, `102 u`), plus `flip_left_wing` (`[134, 720]`, `72 u`) and mid-right cross-fire `flip_mid_right` (`[628, 496]`, `72 u`).
  - **Zero Ramp Occlusion & Exact Track Alignment:** All 5 rock-candy pop bumpers, `toy_peppermint_gear`, `rising_lava_anvil` (`[323.5, 196.5]`), `toy_sugar_golem` + `flasher_golem_crown`, all drop/standup targets, and all 77 single-source lamp inserts sit cleanly in the open, and all three ramps/wireforms follow their painted centers within `<= 6 u`.

---

## 2. Numbered Shot Map (4-Flipper Cross-Fire Foundry)

| # | Shot / Feature | Verified Primary Flipper(s) | Layout IDs | Feed / Flow Behavior |
|---|---|---|---|---|
| **1** | **Left Lava Arch & Candy-Cane Diverter** | Right Main (`flip_right`) | `roll_lava_arch`, `diverter_lava_gate`, `bumper_lava_orange`, `bumper_berry_pink`, `bumper_mint_turq` | Sends balls up the left volcanic throat across `roll_lava_arch` (`[118, 244]`). When `diverter_lava_gate` (`pivot [100, 244]`, `34 u` blade) is CLOSED (`32°`), balls deflect into the open 3-bumper Lava Gorge (`MAGMA BRITTLE` batch); when OPEN (`-52°`), balls blast cleanly into the Upper Caldera Overflow express. |
| **2** | **Peppermint Gorge Spinner & Overboil Vent** | Left Main (`flip_left`) & Wing (`flip_left_wing` to spinner) | `spinner_peppermint_gorge`, `hole_overboil_vent` | Wide-open ballistic line from `flip_left` ripping straight through the 6-frame Peppermint Spinner (`CITRUS CANDY` batch) into `hole_overboil_vent` (`[556, 240]`, stokes Press-Your-Luck Overboil `1X -> 2X -> 4X -> 6X` & collects Extra Ball). Ejects cleanly along `[0.45, 0.89]` at `460 u/s` (`15+ u` clear of `bumper_lemon_rogue`, zero spinner crossing) directly onto **`flip_mid_right`** for an instant one-touch Cauldron Jump! |
| **3** | **Sweeping Licorice Spiral Ramp** | Right Main (`flip_right`), Wing (`flip_left_wing`), or Left Main (`flip_left`) | `ramp_licorice_spiral`, `rail_caramel_cross` | Center-mid funnel (`[333, 449]`) climbing behind King Caramel (`CARAMEL GLAZE` batch) with apex at `[505, 166]` and dropping cleanly down slim `rail_caramel_cross` (`[597, 281] -> [596, 718]`) dead-center through `roll_right_funnel` (`[590, 772]`) onto `flip_right`. |
| **4** | **King Caramel Golem Throne & Radial Bash-Armor** | All 4 Flippers | `target_golem_left_fist`, `target_golem_chest_core`, `target_golem_right_fist`, `toy_sugar_golem` | Solid circular-faceted volcanic throne (`wall_panel_golem_throne`) ringed by 3 outward-facing radial solid armor bash standups (ZERO angular drop-guarded pockets!). Cracking all 3 shatters King Caramel's armor and erupts 3-Ball **King Caramel Shatter Multiball** immediately. |
| **5** | **Cross-Table Molten Cauldron Jump Ramp** | Mid-Right Cross-Fire (`flip_mid_right`) | `ramp_cauldron_jump`, `hole_cauldron_pour`, `hole_chocolate_vuk` | Signature diagonal jump fired leftward from `flip_mid_right` (`restAngleDeg: 140°`) into the **Bubbling Copper Cauldron (`hole_cauldron_pour`, `[202, 222]`)** to **POUR & CASH** Ready Candy Batches (or launch The Great Sugar Eruption). Ball routes through the under-deck subway to `hole_chocolate_vuk` (`[214, 488]`), which ejects cleanly along `[0.76, 0.65]` (`430 u/s`) directly onto `flip_right`. |
| **6** | **Lower-Right `F-U-D` 3-Drop Bank & Giant Kicker** | Lower-Left Wing (`flip_left_wing`, all 3 drops `F-U-D`; `flip_left` also reaches `F`) | `drop_fud_f`, `drop_fud_u`, `drop_fud_d`, `bumper_lower_kicker`, `bumper_lemon_rogue` | Angled wing-flipper target wall flush along the right boiler flank. Completing `F-U-D` pours `+50%` into `ROYAL FUDGE`, boosts `bumper_lower_kicker` to `220K/hit`, and strictly triggers the **`8.0 s` Caramel Center Dam (`post_magma_save`)**. |
| **7** | **Mid-Right Captive Sugar Cube** | Left Main (`flip_left`), Wing (`flip_left_wing`), or Mid-Right (`flip_mid_right`) | `captive_sugar_cube` | Copper-framed fiery amber honey-lava sugar cube seated directly on the basalt deck at `[520, 524]`. Each bash adds **`+350,000`** to the **Forge Pot**, swings `diverter_lava_gate` open (`-52°`) for **`8.0 s`**, and every 3rd hit arms `kickback_caramel_left`. |
| **8** | **Left Chocolate Vault `B-A-K-E` & Caldera Crystals** | Right Main (`flip_right`, all 4 `B-A-K-E` targets + Caldera 1/2); Wing (`flip_left_wing`, `E` + Caldera 1/2) | `target_bake_b`, `target_bake_a`, `target_bake_k`, `target_bake_e`, `target_caldera_1`, `target_caldera_2`, `char_forge_imps` | 4 vertical Chocolate Vault standups (`+50%` `ROYAL FUDGE` + arms `kickback_caramel_left` on completion) plus 2 mid-left Caldera Crystal standups (`+8` Citrus Candy turns each). |
| **9** | **Asymmetric Lower Lanes, Boiler Kicker & Caramel Center Dam** | Automatic / Nudge | `roll_left_wing_feed`, `roll_left_escape`, `roll_right_funnel`, `roll_right_outlane`, `post_magma_save`, `kickback_caramel_left` | Left balls drop onto `flip_left_wing` (`roll_left_wing_feed`) or down `roll_left_escape` (`[104, 744]`) into `kickback_caramel_left` (`[104, 770]`, firing `[0.98, 0.17]` cleanly through the open 62 u corridor onto `flip_left`/`flip_right`). Right balls funnel past `bumper_lower_kicker` through `roll_right_funnel` onto `flip_right`. Hexagonal `post_magma_save` (`[392, 886]`) seals the gap right between the resting flipper tips. |

---

## 3. Original Volcanic Candy-Forging Ruleset (Complete Deterministic Specification)

### Unique Skill Shots — Thermometer Sweet-Spot Peak & Boiler Forge Snap
- **Thermometer Sweet-Spot Peak Plunge (`skill_shot:sweet_spot`):** While the ball rests in the inset Left Boiler-Piston Cannon (`plunger_main`), a bright turquoise Sweet-Spot indicator cycles across the 3 arch elevation zones (`roll_gauge_low` `[146, 160]`, `roll_gauge_mid` `[348, 78]`, `roll_gauge_high` `[686, 218]`, lit by `lamp_roll_gauge_*`). The lit target zone **locks at plunger release**, and the game evaluates the **HIGHEST gauge sensor reached before any lower playfield switch** (soft plunge peaking at Low -> Low Zone; medium plunge peaking at Mid -> Mid Zone; full-arch plunge crossing High -> High Zone). Matching the locked zone awards **`750,000` pts + instant `+50%` ingredients on the lowest-progress incomplete Candy Batch + `+1X` Playfield Sugar Heat** for the current ball!
- **Boiler Forge Snap (`skill_shot:forge_snap`):** Plunge full power around the right-skewed Caldera Dome straight onto `flip_mid_right` and one-touch snap up `ramp_cauldron_jump` before touching any lower flipper or bumper -> **`1,750,000` pts + fills the lowest-progress incomplete Candy Batch straight to `100%` Ready** (or `+1,000,000` to Forge Pot if all 4 batches are already Ready) **+ arms `kickback_caramel_left`**!

### Press-Your-Luck Royal Recipe Forge (4 Simultaneous Untimed Candy Batches)
Fill all **4 Candy Batches** (`lamp_batch_*` vertical spine) in **ANY order** with **ZERO timers while collecting ingredients**. Poured batches remain repeatable for unlimited scoring throughout the game:
1. **`CARAMEL GLAZE` (`lamp_batch_caramel_glaze`):** 3 shots up `ramp_licorice_spiral` (`250K / 400K / 600K`) = `100%` Ready.
2. **`MAGMA BRITTLE` (`lamp_batch_magma_brittle`):** 12 hits on the 5 Rock-Candy Pop Bumpers (`45K` each; `bumper_lower_kicker` = `110K`, `220K` after `F-U-D`) = `100%` Ready.
3. **`CITRUS CANDY` (`lamp_batch_citrus_crystals`):** 24 half-turns on `spinner_peppermint_gorge` (`28K`/half-turn) OR hits on `target_caldera_1/2` (`+8` turns each) = `100%` Ready.
4. **`ROYAL FUDGE` (`lamp_batch_royal_fudge`):** Complete BOTH `B-A-K-E` (`+50%`) and `F-U-D` (`+50%`) (`95K`/target; or complete either bank twice) = `100%` Ready.

**Press-Your-Luck Pour, Overboil & Royal Blend Rules:**
- **POUR & CASH (`batch_poured`):** As soon as any Batch hits `100%` (`batch_ready`), shoot `ramp_cauldron_jump -> hole_cauldron_pour` to pour and cash **`2,400,000` x Overboil Heat (`1X/2X/4X/6X`) x Ball Forge Temper (`1X..5X`)** — AND immediately trigger the **Rising Lava Anvil**!
- **PUSH YOUR LUCK AT THE OVERBOIL VENT (`batch_overboil`):** Before pouring, shoot `hole_overboil_vent` to stoke the boiler!
  - **With at least one Ready Batch (below 6X):** Escalates active Ready Batch Heat **`1X -> 2X -> 4X -> 6X`** (`lamp_overboil_2x/4x/6x`), pays **`+850,000`**, and starts/resets a volatile **`15.0 s` Boil-Over Timer** (`batch_boilover_warn` during final `4 s`), then ejects straight to `flip_mid_right` for an immediate Cauldron Jump!
  - **At max `6X` Heat:** Additional Overboil Vent visits pay a flat **`250,000`** overflow bonus without restarting the `15.0 s` timer or raising the Caramel Center Dam.
  - **With NO Ready Batch:** Pays **`150,000` pts + `+10%` Magma Thermometer** and ejects cleanly to `flip_mid_right`.
  - **Boil-Over (`batch_boilover`):** If the `15.0 s` timer expires before pouring, steam vents off and Batch Heat cools back to **`1X`** while every Ready Batch stays **`100%` Ready** (never lost).
- **ROYAL BLEND BONUS (`batch_royal_blend`):** Pouring 2, 3, or all 4 Ready Batches in a single Cauldron shot awards ALL of them simultaneously with **`+50%` Royal Blend Bonus per extra batch** (`1.5X / 2.0X / 2.5X` total pour!).

### Multiball #1 — KING CARAMEL SHATTER MULTIBALL (3-Ball Roaming Molten Gold Lanes!)
- Bash King Caramel Golem's **3 outward-facing radial solid armor plates** ringing his circular volcanic throne (`target_golem_left_fist`, `target_golem_chest_core`, `target_golem_right_fist`; `120K` each, `golem_armor_crack`).
- Cracking the 3rd radial armor plate shatters his rock-candy torso, pops his gold crown (`0° -> -28°`), exposes his blazing `magma_core`, and immediately erupts **3-Ball King Caramel Shatter Multiball** (`multiball_start:shatter`, `750,000` start, `16.0 s` Ball Save).
- **Roaming 2-Lane Molten Gold Jackpots & Crown Doubler:**
  - Exactly **2 roaming shot arrows** blaze Molten Gold at any time, paying **`2,200,000` x Ball Forge Temper** (`jackpot:shard`). Collecting either roaming lane immediately shifts the 2 Molten Gold Jackpots to **2 different lanes**!
  - Direct bashes on King Caramel's exposed core/gauntlets score a **MEGA-CRACK CORE JACKPOT (`3,600,000` x Wave Number, `jackpot:core`)** AND **DOUBLE the very next Roaming Molten Gold Jackpot (`4,400,000` base, lights `lamp_super_jackpot`)**!
  - Every **3 Core Jackpots** triggers an **Armor Regeneration Wave (`golem_wave_regen`, `+2,500,000`)**: all 3 radial armor plates re-energize and the crown snaps closed (`0°`); shattering them mid-multiball boosts Core Jackpots to `Wave 2 (7.2M)`, `Wave 3 (10.8M)`, and beyond!
- **End Condition:** Ends when active balls in play drop to **`1`** (`multiballEnd`), resetting King Caramel's 3 radial armor plates intact and closing his crown (`0°`).

### Multiball #2 — CALDERA OVERFLOW MULTIBALL (2-Ball Escalating up to 5 Simultaneous Balls!)
- **Exact Magma Thermometer Fill Rates (`lamp_thermo_1..4`):** Every Pop Bumper hit **`+4%`**, Peppermint Spinner half-turn **`+2%`**, Standup / Drop / Captive Cube hit **`+5%`**, Ramp / Hole / Left Lava Arch **`+8%`**, Sugar Chain step **`+10%`**. Crossing `25%`, `50%`, and `75%` awards **`150,000` / `300,000` / `450,000`** (`thermometer_step`). The Thermometer **does NOT fill during active Caldera Overflow**, **persists across ball drains**, and **resets to `0%` when Caldera Overflow ends**.
- At `100%` (`caldera_primed`), `diverter_lava_gate` swings open (`-52°`). Shooting `roll_lava_arch` or either ramp immediately erupts **Caldera Overflow Multiball** (`multiball_start:caldera`, `800,000` start, `14.0 s` Ball Save), beginning with **2 balls**!
- **Auto-Escalating Eruption (`caldera_escalate`):** Every **6 lit shots** automatically blasts **+1 MORE BALL** from the left boiler cannon up to **5 simultaneous balls** (`2 -> 3 -> 4 -> 5`) AND doubles every **Volcano Jackpot (`jackpot:volcano`: `1,100,000 -> 2,200,000 -> 4,400,000 -> 8,800,000`)**! Stacks with King Caramel Shatter Multiball (capped at 5 total balls on playfield).
- **End Condition:** Ends when active balls in play drop to **`1`** (`multiballEnd`), resetting Magma Thermometer to `0%` and closing `diverter_lava_gate` (`32°`).

### Rising Under-Table Obstacle — THE RISING LAVA ANVIL (`rising_lava_anvil`)
- **Location:** Wide-open Upper-Center Caldera (`opening: [323.5, 196.5]` `r=38.0 u`; active `solid: r=27.0 u`).
- **Distinct Physics & Timing:** Rises in **`0.62 s`**, holds for **`42.0 s`**, `reboundImpulse = 685.0 u/s`.
- **Raise Triggers:** Pouring ANY Candy Batch at `hole_cauldron_pour`, OR passing accelerating score milestones **`2,500,000`, `6,000,000`, `10,500,000`, `16,000,000`, ...** (`+3.5M, +4.5M, +5.5M, +6.5M...`; milestones crossed by Golden Temper Supernova do not re-trigger), OR starting **The Great Sugar Eruption**. Engine vents steam (`tower_rise`) and waits until no ball overlaps `opening` before raising (`up:rising_lava_anvil`).
- **4 Heavy Forge Strikes -> Permanent Ball Temper & Golden Temper Supernova:**
  - **Forge Pot Rules:** Starts at **`3,000,000`** on Ball 1. On each subsequent ball, starts at **`max(3,000,000, round(0.50 * previousBallPot))`**. After Golden Temper Supernova cashes the pot, the Forge Pot immediately resets to **`3,000,000`** for subsequent cycles on the same ball.
  - Each heavy strike (`hit:rising_lava_anvil`) pays **`750,000` pts**, pours **`+1,250,000`** into the **Forge Pot**, and permanently adds **`+1X` Ball Forge Temper** (up to `5X` for the rest of the current ball — multiplying all Batch Pours & Jackpots!).
  - The **4th Forge Strike** detonates **`GOLDEN TEMPER SUPERNOVA`** (`bonus:golden_temper`): cashes **`100%` of the Forge Pot** (minimum **`8,000,000`**, climbing far higher with Captive Sugar Cube hits!), injects a **Forge-Spark Add-A-Ball** (`multiball_start:forge_spark`, if `< 5` balls in play) with an **`18.0 s` ball-save window** (the added ball stays live until drained!), and lowers the Anvil flush!
  - **Timer Expiry & Wizard Override:** If the `42.0 s` timer expires before 4 strikes, the Anvil lowers flush (`sunk:rising_lava_anvil`) and the strike count resets to `0` (retaining earned Ball Forge Temper and Forge Pot). Re-triggering while UP adds **`+15.0 s`** (capped at `42.0 s`) and keeps strike count. During **The Great Sugar Eruption**, the Anvil is locked UP for the entire boss fight: every strike pays a flat **`1,500,000`** (replacing `750K`) and deals **`-10%` Volcano Core HP** without lowering on the 4th strike, adding temper, or injecting Forge-Spark balls.

### Direct `H-O-T` Sugar Heat, Sugar Chain, Captive Forge Cube, Saves & Extra Balls
- **Direct `H-O-T` Boiler-Pressure Gates (`roll_hot_h/o/t` — NO Flipper Lane-Change!):** Players aim plunges and arch returns directly into unlit `H-O-T` gates (`bank:hot`, `180,000` pts). Each completion directly stokes **Playfield Sugar Heat (`1X -> 2X -> 3X -> 4X`, multiplying all non-jackpot playfield switches, bumpers, spinner turns, targets, and ramps for the current ball)** AND steps **Foundry Yield Bonus (`2X -> 4X -> 6X -> 9X -> 12X`)**!
- **Sugar Chain (`4.2 s` window):** Alternating flipper shots climb **`2X -> 3X -> 5X -> 8X`** (`combo:chain_2x/3x/5x/8x`, awarding **`450K / 900K / 1.8M / 3.6M`** and multiplying the chaining shot).
- **Captive Sugar Cube (`captive_sugar_cube`):** Every bash (`forge_pot_feed`) scores `75,000` pts, feeds **`+350,000`** into the **Forge Pot**, opens `diverter_lava_gate` (`-52°`) for **`8.0 s`** (re-hitting resets `8.0 s`), and every 3rd bash arms `kickback_caramel_left`.
- **Initial Ball Save:** **`15.0 s`** at the start of every ball (`ball_save:ending` during final `3 s`; never raises `post_magma_save`).
- **Caramel Center Dam (`post_magma_save` at `[392, 886]`):** Raised strictly for **`8.0 s`** by completing the lower-right **`F-U-D`** 3-drop bank (re-completing resets to `8.0 s`; `post_up` / `post_down`).
- **Sticky Caramel Kicker (`kickback_caramel_left` at `[104, 770]`):** Starts **OFF** on Ball 1; armed by completing `B-A-K-E`, 3 hits on `captive_sugar_cube`, or `skill_shot:forge_snap` (`kickback_lit`). Firing saves the ball along `[0.98, 0.17]` and awards `150,000` pts (`enter:kickback_caramel_left`).
- **Extra Ball (`lamp_extra_ball`):** Lit at `hole_overboil_vent` (`extra_ball:lit`) on pouring your **3rd unique Candy Batch** OR reaching **Wave 2** of King Caramel Shatter Multiball (max **2** per game; excess awards **`4,500,000` Royal Reserve Bonus**, `extra_ball:reserve_points`).

### Grand Finale — `THE GREAT SUGAR ERUPTION` + `45.0 S` `SUGAR RUSH OVERFLOW`!
- **Qualification (`wizard_lit`):** Pour all **4 unique Candy Batches** + Shatter **King Caramel** at least once + detonate **1 Golden Temper Supernova** -> `lamp_wizard_eruption` blazes gold! Shoot `hole_cauldron_pour` or `hole_overboil_vent` during single-ball play to erupt (**cannot start during an active multiball**; the entry shot starts the finale directly without also pouring a batch or triggering Overboil!).
- **Volcano Boss Phase (`mode_start:wizard`):** Untimed **5-Ball Drain-Down Boss Battle** (`22.0 s` opening Ball Save, Rising Lava Anvil locked UP at `1,500,000`/strike).
  - The erupting **Volcano Core** starts at **`100%` HP (`20` pips)**. Every lit shot arrow/ramp damages **`-5%` HP** (`2,800,000` Eruption Jackpot, `jackpot:eruption`), and every direct bash on King Caramel's core (`target_golem_chest_core`) or `rising_lava_anvil` slam damages **`-10%` HP** (`5,600,000`!).
  - Reaching **`0%` HP** detonates **`ROYAL CROWN SUPERNOVA` (`25,000,000` pts, `jackpot:crown_supernova`)** and immediately launches **`SUGAR RUSH OVERFLOW`**!
- **Post-Boss Frenzy — `SUGAR RUSH OVERFLOW` (`mode_complete:eruption_victory`):** A **`45.0 s` timed high-speed frenzy** (ends at `0.0 s` OR earlier if active balls drop to `1`): every playfield switch pays **`250,000` x Frenzy Multiplier**, and every ramp shot (`ramp_licorice_spiral` or `ramp_cauldron_jump`) steps the frenzy multiplier **`1X -> 2X -> 3X -> 4X`** and awards a **`4,500,000` x Frenzy Multiplier** Sugar Rush Jackpot (`jackpot:victory_lap`)!
- **Completion & Re-Qualification (`wizard_end`):** When `SUGAR RUSH OVERFLOW` ends (or all balls drain to `1` during the Boss Phase), `wizard_end` tallies the total haul and **clears all 3 Wizard qualification flags** (`4 unique batches`, `1 Shatter`, `1 Golden Temper`) plus turns `lamp_wizard_eruption` off so the player can cleanly earn another finale cycle!

---

## 4. Tilt, End-of-Ball Carryover, Hardware Resets & Exact Point Table

### Tilt Rules (`tiltWarnings: 2`, `tiltWarningDecaySec: 5.5 s`)
- Exceeding 2 warnings triggers `tilt` (`TILT! / BONUS LOST`, `2.2 s`): flippers disable immediately, GI drops to `0.08`, all lamps turn off, music stops, End-of-Ball Foundry Yield Bonus is forfeited to `0`, active Overboil timer clears & Heat resets to `1X`, `post_magma_save` lowers immediately, `rising_lava_anvil` lowers immediately (preserving 50% Forge Pot carryover), and any active Multiball or Wizard mode ends once all remaining balls drain to `0`. Serving the next ball (`ball_serve`) automatically restarts `music_main`.

### End-of-Ball State Matrix (Normal Drain -> Next Ball)
- **Carries Over:** Candy Batch progress & Ready flags; poured-batch Wizard qualification flags; King Caramel radial armor cracks; Magma Thermometer `%`; Forge Pot (`max(3,000,000, round(0.50 * prevPot))`); Captive Cube kickback counter (`mod 3`); Wizard qualification flags & `wizard_lit` state; total Extra Balls earned.
- **Resets:** Overboil Heat -> `1X` & `15 s` timer cleared; `diverter_lava_gate` -> CLOSED (`32°`, unless Caldera Thermometer is `100%` primed); Playfield Sugar Heat -> `1X`; Foundry Yield Bonus Multiplier -> `1X`; `H-O-T` lanes -> OFF; Sugar Chain -> OFF; `F-U-D` drops -> UP; `B-A-K-E` standups -> OFF; Ball Forge Temper -> `1X`; `rising_lava_anvil` -> DOWN & strike count `0`; `post_magma_save` -> DOWN; `kickback_caramel_left` -> OFF; uncollected lit Extra Ball -> OFF.

### Hardware Reset Rules
- **King Caramel Radial Bash-Armor (`target_golem_left_fist`, `target_golem_chest_core`, `target_golem_right_fist`):** Reset intact when Shatter Multiball ends, upon every Armor Regeneration Wave (every 3 Core Jackpots), and on new game; cracks carry across single-ball drains.
- **`F-U-D` Drops (`drop_fud_f/u/d`):** Reset UP `1.2 s` after all 3 drops fall, and on each new ball.
- **`B-A-K-E` Standups (`target_bake_b/a/k/e`):** Reset OFF `1.2 s` after all 4 targets light, and on each new ball.
- **`diverter_lava_gate`:** Rest CLOSED (`32°`); swings OPEN (`-52°`) for `8.0 s` on `captive_sugar_cube` hit (re-hitting resets `8.0 s`) or stays OPEN while Caldera Overflow is primed (`100%` Thermometer), closing once a ball crosses `roll_lava_arch` to erupt Caldera Overflow.

### Base Switch Points & End-of-Ball Foundry Yield Bonus
| Switch / Feature | Base Points | Notes |
|---|---|---|
| Left Lava Arch (`roll_lava_arch`) | `40,000` | Feeds Lava Gorge (diverter closed) or Caldera Overflow (open) |
| Licorice Spiral Ramp (`rail:ramp_licorice_spiral`) | `250,000` | Advances `CARAMEL GLAZE` (`250K / 400K / 600K`) |
| Cauldron Jump Ramp (`rail:ramp_cauldron_jump`) | `220,000` | Feeds `hole_cauldron_pour` for Batch Pour / Royal Blend |
| Rock-Candy Pop Bumpers (`bumper_*`) | `45,000` | `bumper_lower_kicker` pays `110,000` (`220,000` after `F-U-D`) |
| Rollover Lanes (`roll_*`) | `8,000` | Direct `H-O-T` pays `180,000` + `+1X` Playfield Sugar Heat + Foundry Yield X |
| Standups (`target_golem_*`, `target_bake_*`, `target_caldera_*`) | `120,000` (`golem`), `95,000` (`bake`/`caldera`) | Cracking 3 Golem plates erupts Shatter Multiball; `B-A-K-E` pays `400,000` + arms kicker |
| Drops (`drop_fud_*`) | `95,000` | `F-U-D` completion pays `350,000` + `8.0 s` Caramel Center Dam |
| Captive Sugar Cube (`captive_sugar_cube`) | `75,000` | `+350,000` Forge Pot + opens `diverter_lava_gate` for `8.0 s` |
| Peppermint Spinner (`spinner_peppermint_gorge`) | `28,000` / half-turn | Advances `CITRUS CANDY`; pitch rises `+0.38 st`/rev |
| Holes (`hole_cauldron_pour`, `hole_chocolate_vuk`, `hole_overboil_vent`) | `60,000` | Plus Pour / Overboil (`+850K`) / Royal Blend |

**End-of-Ball Foundry Yield Bonus (`bonus`, `2.2 s`, skippable by flipper):**
`Base = (Batches Poured x 150,000) + (Major Shots [ramps + holes + left lava arch] x 35,000) + (Armor/F-U-D Hits x 18,000) + (B-A-K-E/Caldera Standups x 9,000) + (Pop Bumpers x 2,500) + (Anvil Strikes x 90,000) + (Rollovers x 3,000)`, multiplied by Foundry Yield Bonus Multiplier (`1X / 2X / 4X / 6X / 9X / 12X`).

---

## 5. 120 Hz Presentation, LED Status Board Choreography & Overlap Policy (v2.4)
- **Zero Playfield Text Popups:** `presentation.playfieldPopupsEnabled: false`. Zero floating score numbers or banner boxes cover the rolling chrome pinball. 100% of scoring, callouts, awards, timers, and feature readouts live on the sculpted copper **LED Status Board** (wide side panel and 2-bay portrait phone strip).
- **Tall Wide Panel Placement (`show_overlap_policy.json` v2.4 — Molten Sugar Kingdom):**
  - Window 3 message lines: `line1YNorm: 0.578`, `line2YNorm: 0.687`, `hasStatusBulbs: false`, `statusBulbsYNorm: null` (matching the sculpted copper panel's glass bays with zero divider overlap).
  - High-contrast obsidian LED glass (`#030610D9` backdrop + colored perimeter neon rim, `#FFFDF5` titles, `#FFF4A6` payoffs, `#D6FCFF` tickers, `>= 12:1` contrast).
  - True 3-window `full_board_takeover` (Tiers 7–11) with `widePanelTakeoverHoldSec = min(2.4, show.seconds)` so completed takeovers return directly to live gameplay telemetry with zero brief small-text flicker in Window 3.
- **Portrait Phone Strip Contract (v2.4):**
  - Single-line full-height caps `>= 10.0 pt` per bay (`stripTitle <= 16`, `stripSubtitle <= 18`, `stripBadge <= 9`, `wideTitle <= 20`, `wideSubtitle <= 20` at worst-case live values).
  - Tiers 5–6 (`strip_banner`, `1.1–1.4 s`): strictly `single_phase_only` (Left Bay = `stripTitle`, Right Bay = `stripBadge`).
  - Tiers 7–11 (`full_board_takeover`, `1.6–1.8 s`): `even_50_50_two_phase_split` (`>= 0.80 s` per phase), capped at `3.6 s` continuous hidden score before a mandatory `1.2 s` live-score breather.
- **Priority Hierarchy & State Guards:** Tier 11 `game_over` (shows BOTH `{total}` and `{best}`, fires strictly after end-of-ball bonus unless tilted) > Tier 10 `tilt` (`TILT! / BONUS LOST`, `2.2 s`) > Tier 9 Grand Ceremony > Tiers 8..1; `ball_save` (`BALL SAVED! / SHOOT AGAIN`, `1.8 s`); `ball_serve` restarts `music_main` and cancels immediately on `launch`/`tilt`/`game_over`; `drain` suppressed while `ballsInPlay > 1` or `tiltLocked`; `cooldownSec: 0.42` on rapid jackpots/anvil hits; `<= 2.4 Hz` safe + Reduce Motion compliant.
