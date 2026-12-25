# Molten Sugar Kingdom — Blank-Page Table Design (v3.6)

- **Table ID:** `molten_sugar_kingdom`
- **Full Name:** **Molten Sugar Kingdom** (*Volcanic Candy Foundry*)
- **Geometry:** `720 x 960` (`3:4` widebody, ball diameter `22 u`, minimum path `34 u`)
- **Target Framerate:** `120 Hz` on all devices (interpolated physics, dynamic GI baseline, GPU-budgeted `< 8.0 ms` shows, photo-safe `<= 2.4 Hz` large-area flash cap + Reduce Motion profile)
- **LED Status Board Policy:** ZERO floating playfield score/banner popups (`playfieldPopupsEnabled: false`). 100% of scoring, timers, batch progress, jackpots, warnings, and feature callouts live on the copper LED Status Board (wide panel & single-line portrait strip) via `replacesScoreOnWidePanel`, `replacesScoreOnPortraitStrip`, `stripHoldSec`, and `show_overlap_policy.json` v2.5.

---

## 1. Original Stepped Copper Boiler Architecture & Layout

- **Stepped & Chamfered Asymmetric Copper Boiler Outer Shell:** C1-smooth convex Volcanic Caldera Dome peaking at `(492, 26)` into a smooth right-side lava vat curve feeding `flip_mid_right` cleanly on full-power plunges, plus a double-chamfered copper boiler apron.
- **Inset Elevated Left Boiler-Piston Plunger:** `laneCenterX = 53.0`, `laneWidth = 44.0`, `restTopY = 656.0`, `maxPullUnits = 52.0`, `width = 34.0`, `rodHeight = 62.0`, `springHeight = 52.0`, guarded by a down-right wall-to-wall one-way wire gate (`gate_plunger_left`: `[54, 228] -> [99, 244]`, zero return pocket).
- **Four Staggered Asymmetric Flippers (ZERO Triangular Slingshots):**
  - `flip_left` (`[280, 868]`, len `106`, rest `24°`, icy turquoise-mint enameled blade for high contrast over the orange lava river)
  - `flip_right` (`[502, 848]`, len `108`, rest `152°`, hot berry-magenta enameled blade, staggered `20 u` higher, fed by a `32.2°` tangent-matched curved right funnel)
  - `flip_left_wing` (`[134, 720]`, len `72`, rest `36°`, lemon-gold blade) replacing the left slingshot
  - `flip_mid_right` (`[628, 496]`, len `78`, rest `146°`, blazing amber-orange blade) for one-touch cross-shots up `ramp_cauldron_jump`
- **Five 100%-Open Rock-Candy Pop Bumpers:** 3 Lava Gorge bumpers (`bumper_lava_orange`, `bumper_berry_pink`, `bumper_mint_turq`), 1 upper-right rogue bumper (`bumper_lemon_rogue`), and 1 giant lower-right candy kicker (`bumper_lower_kicker`, radius `27 u`) replacing the right slingshot.
- **King Caramel Golem Throne (`[444, 266]`):** Circular-faceted solid volcanic island ringed by 3 radial solid armor standups (`target_golem_left_fist`, `target_golem_chest_core`, `target_golem_right_fist`) — zero angular drop-guarded pockets.
- **Two Crossing Overhead Ramps + Return Wireform:**
  - `ramp_licorice_spiral` (hot berry-pink mouth collar, entered from `flip_right` / `flip_left` / `flip_left_wing`) -> `rail_caramel_cross` -> `roll_right_funnel` (`[597, 770]`) -> smoothly down `flip_right`.
  - `ramp_cauldron_jump` (blazing molten-amber mouth collar, entered from `flip_mid_right`) -> `hole_cauldron_pour` (`[202, 222]`) -> subway -> `hole_chocolate_vuk` (`[214, 488]`, eject `[0.76, 0.65]` @ `430 u/s` to `flip_right`).
- **Overboil Vent Saucer (`hole_overboil_vent`, `[556, 240]`):** Ejects `[0.38, 0.925]` @ `300 u/s`, clearing `bumper_lemon_rogue` cleanly onto `flip_mid_right` for instant one-touch Cauldron Jump combos.
- **Left Lava Diverter (`diverter_lava_gate`, pivot `[100, 244]`, len `34 u`):** Rest CLOSED at `32°` (deflecting into the 3-bumper Lava Gorge); swings OPEN to `108°` (tucked 100% flush along `wall_plunger_inner`, completely clear of `roll_lava_arch` at `[128, 208]`) for `8.0 s` on `captive_sugar_cube` bash or while Caldera Overflow is primed (`100%` Thermometer).
- **Sticky Caramel Kicker & Caramel Center Dam:**
  - `kickback_caramel_left` (`[104, 774]`, direction `[0.96, 0.28]`, speed `1350 u/s`) arms in the lower-left escape chute on `B-A-K-E` completion, every 3 `captive_sugar_cube` hits, or Boiler Forge Snap.
  - `post_magma_save` (`[391.5, 846.0]`, radius `8.0 u`, cleanly positioned above the resting flipper tips with zero trap pockets) rises for `8.0 s` strictly on clearing the lower-right `F-U-D` 3-drop bank.

---

## 2. Two Crystal-Clear Multiplier Systems (Zero Overlap)

Only **two** scoring multipliers exist during active play:
1. **Overboil Heat (`1X -> 2X -> 3X -> 4X`):** Built at `hole_overboil_vent` during the `15.0 s` volatile Overboil window. Applies strictly to **Batch Pours** (`batch_poured` / `batch_royal_blend`). Resets immediately to `1X` and ends the `15.0 s` timer upon Pour, Boil-Over, drain, or tilt.
2. **Anvil Temper (`1X -> 2X -> 3X -> 4X -> 5X`):** Forged (`+1X` per strike, untimed until Pour) by bashing the raised `rising_lava_anvil`. Applies strictly to **Batch Pours** and **Volcano Jackpots** (`jackpot:volcano`). Consumed back to `1X` when a Batch is poured (quenching the Anvil) or on drain/tilt.

*(End-of-ball Foundry Yield Bonus `2X / 4X / 6X / 9X / 12X` applies strictly to end-of-ball bonus tally, and Sugar Chain pays flat escalating bonuses — never multiplying pours or jackpots.)*

---

## 3. Complete Ruleset & Scoring Specification

### 3.1 Skill Shots & Initial Ball Save (`15.0 s`)
- **Thermometer Sweet-Spot Plunge (`skill_shot:sweet_spot`):** While the ball waits at the left boiler plunger, a single turquoise gauge lamp sweeps across Low (`roll_gauge_low`), Mid (`roll_gauge_mid`), and High (`roll_gauge_high`). Releasing the plunger locks the target zone; award evaluates by the **highest gauge sensor crossed before any lower playfield switch**. Matching it pays **`750,000`**, adds **`+50%` ingredients** to the lowest-progress incomplete Candy Batch, and adds **`+500,000`** to the Foundry Pot.
- **Boiler Forge Snap (`skill_shot:forge_snap`):** Plunge full power around the C1 Caldera Dome straight onto `flip_mid_right`, and one-touch snap up `ramp_cauldron_jump` within `4.0 s` -> **`1,750,000`**, fills the lowest incomplete Candy Batch straight to **`100%` Ready** (or `+1,000,000` Foundry Pot if all 4 are already Ready), and arms `kickback_caramel_left`.

### 3.2 Press-Your-Luck Royal Recipe Forge (4 Untimed Candy Batches)
Fill all 4 iconic Candy Batches in ANY order — no shot clocks while gathering ingredients:
1. **Caramel Glaze:** 3 shots up `ramp_licorice_spiral` (`34%` each; `200,000` per ramp).
2. **Magma Brittle:** 8 bumper hits (`13%` each; `45,000` per bumper).
3. **Citrus Candy:** 20 spins of `spinner_peppermint_gorge` (`5%` per half-turn) OR 4 hits on `target_caldera_1/2` (`25%` each).
4. **Royal Fudge:** Complete `B-A-K-E` standups (`50%`, `650,000` + arms `kickback_caramel_left`) AND clear `F-U-D` drops (`50%`, `600,000` + raises `8.0 s` `post_magma_save`).

- **Reaching `100%` Ready (`batch_ready`):** Automatically opens the twin-leaf cast-iron blast doors and raises `rising_lava_anvil` (untimed!). No instant points are paid until poured.
- **Press-Your-Luck Overboil (`batch_overboil`):** With >= 1 Ready Batch, shoot `hole_overboil_vent` to stoke **Overboil Heat (`1X -> 2X -> 3X -> 4X`)** and start a **`15.0 s`** volatile timer (no batch ready pays `150,000` + `+10%` Thermometer; visiting again at `4X` pays `250,000` without resetting the timer). Final `4 s` fires `batch_boilover_warn`; expiry fires `batch_boilover` cooling Overboil Heat back to `1X` while keeping Ready Batches ready.
- **Pouring at Cauldron (`batch_poured` / `batch_royal_blend`):**
  - Cycle sequential Base Pour values: **`2,000,000` / `2,500,000` / `3,000,000` / `3,500,000`** (Batches 1..4 in cycle).
  - Formula: **`Base * (Overboil Heat + Anvil Temper - 1)`** (additive `1X..8X`, yielding exciting **`8M -> 14M -> 22M -> 35M`** pours!), plus **`+50%`** per extra simultaneous Ready Batch in a **Royal Blend**, **HARD-CAPPED at `60,000,000` max per pour** + **100% of the accumulated Foundry Pot**!
  - **Explicit Post-Pour Reset (Point 1):** Immediately upon Pour, Overboil Heat resets to **`1X`**, its `15.0 s` timer ends, every poured batch is marked poured and emptied (refillable on the next cycle once all 4 are poured), Foundry Pot cashes out and resets to `3,000,000`, Anvil Temper resets to **`1X`**, and `rising_lava_anvil` **quenches and lowers flush** (`sunk:rising_lava_anvil`).

### 3.3 Hold-the-Anvil Temper Forge (`rising_lava_anvil` — Untimed Permanent Forge Station!)
- **Twin-Leaf Split Cast-Iron Blast Doors:** Opens in `0.62 s` (`reboundImpulse = 685.0`) whenever **ANY Candy Batch reaches `100%` Ready**, **Magma Thermometer hits `100%`**, or **The Great Sugar Eruption starts** (waits until no ball overlaps opening `[323.5, 196.5]`, `r = 38 u`).
- **NO Countdown Timer (`hold = 0.0`):** Stays UP indefinitely as an active risk-reward forge station!
- **Forging Strikes (`hit:rising_lava_anvil`):** Every direct bash pays **`500,000`**, adds **`+500,000`** to the **Foundry Pot** (starts at `3,000,000` on Ball 1; carries `max(3M, 50% of previous pot)` across drains), and forges **`+1X` Anvil Temper (`1X -> 2X -> 3X -> 4X -> 5X` max)** for your next Batch Pour or Volcano Jackpot. Never auto-sinks on hit count!
- **Golden Temper Supernova (`bonus:golden_temper`):** Reaching **`5X` Max Anvil Temper** detonates a **`5,000,000`** Supernova + injects an **`18.0 s` 2-ball Forge-Spark add-a-ball** (`multiball_start:forge_spark`) while the Anvil **remains UP** until you cash out with a Batch Pour!
- **Quench & Lower (`sunk:rising_lava_anvil`):** Lowers ONLY when you **POUR a Ready Batch** into `hole_cauldron_pour` (cashing out Anvil Temper & Foundry Pot and slamming the twin cast-iron blast doors shut) OR on **ball drain / tilt**.

### 3.4 King Caramel Shatter Multiball (3-Ball Bash-to-Shatter)
- Crack King Caramel's 3 radial solid armor plates (`target_golem_left_fist`, `target_golem_chest_core`, `target_golem_right_fist` — **`120,000`** each; cracks carry across single-ball drains).
- Cracking the 3rd plate immediately erupts **3-Ball Shatter Multiball** (`750,000` start, `16.0 s` ball save).
- **2 Roaming Molten Gold Jackpot Lanes (`jackpot:shard`):** Two lit shot arrows pay **`2,200,000`** each and shift to 2 new lanes after every hit.
- **Crown Core Double-Up (`jackpot:core`):** Bashing King Caramel's exposed core pays **`3,600,000`** AND doubles the very next Roaming Molten Gold Jackpot to **`4,400,000`**!
- **Armor Regeneration (`golem_wave_regen`):** Every 3 Core Jackpots pays **`2,500,000`** and regenerates Armor Wave `N+1` (`+1,000,000` per wave on Core Jackpots). Armor Waves reset to Wave `1` on new game; armor resets intact when balls drop to `1`.

### 3.5 Magma Thermometer & Caldera Overflow Multiball (2 -> 5 Balls!)
- **Thermometer Fill:** Bumpers `+4%`, spinner half-turns `+2%`, standups/drops/captive cube `+5%`, ramps/holes `+8%`, Sugar Chain steps `+10%`. Pays `150K / 300K / 450K` at `25% / 50% / 75%` (`thermometer_step`). Persists across drains; holds at **`99%`** while Great Sugar Eruption Finale is lit or active (Finale always takes priority!).
- **Primed (`100%`, `caldera_primed`):** Raises `rising_lava_anvil` and swings `diverter_lava_gate` OPEN (`108°` flush) so shooting `roll_lava_arch` or either ramp erupts **Caldera Overflow Multiball** (`800,000` start, `2` balls, `14.0 s` ball save).
- **Lit Shot Arrows:** `ramp_licorice_spiral`, `ramp_cauldron_jump`, `roll_lava_arch`, and `hole_cauldron_pour`.
- **Escalation & Volcano Jackpots (`jackpot:volcano`):** Every 6 lit shots escalates (`caldera_escalate`: `+1` ball up to `5` standalone, no flat escalation points) and steps **Volcano Jackpot** by escalation level: **`2,000,000` (Lvl 1) -> `4,000,000` (Lvl 2) -> `6,000,000` (Lvl 3) -> `8,000,000` (Lvl 4)**, multiplied by active **Anvil Temper (`1X..5X`)**!
- **Shatter + Caldera Overlap Cap:** If Shatter and Caldera run simultaneously, active balls cap at **`4`** (add `+1` ball only if `ballsInPlay < 4`). Resets Thermometer to `0%` when Caldera ends (`ballsInPlay == 1`).

### 3.6 Sugar Chain (`5.0 s`), `H-O-T` Bonus X, Extra Ball & Tilt
- **Sugar Chain (`5.0 s` window, Point 2):** Strictly alternating shots between left-side flippers (`flip_left` / `flip_left_wing`) and right-side flippers (`flip_right` / `flip_mid_right`) hitting distinct major shots within `5.0 s`. Pays a flat escalating chain bonus: **`250,000 -> 500,000 -> 1,000,000 -> 2,000,000 -> 3,000,000`** (capped at `3,000,000` on every subsequent step; **NEVER multiplies Batch Pours or Jackpots**).
- **`H-O-T` Foundry Yield Bonus (`2X / 4X / 6X / 9X / 12X`):** No flipper lane-change. Light each letter by rolling directly through `H-O-T` top lanes, **every 10 half-turns of `spinner_peppermint_gorge`**, OR **every `roll_lava_arch` orbit pass**! Completing `H-O-T` pays `500,000` and steps end-of-ball Foundry Yield Bonus (`2X -> 4X -> 6X -> 9X -> 12X`).
- **Extra Ball (`max 2` per game):** Lit at `hole_overboil_vent` on pouring 3 total Batches OR starting 2 Shatter Multiballs. Reaching a threshold at max Extra Balls pays `4,500,000` Royal Reserve (`extra_ball:reserve_points`).
- **Tilt (`2` warnings, `5.5 s` decay):** 3rd nudge fires `tilt` — immediately kills flippers, dims GI to `0.08`, cuts music, **cancels any active Ball Save**, forfeits end-of-ball bonus to `0`, resets Overboil Heat & Anvil Temper to `1X`, lowers `post_magma_save` and `rising_lava_anvil` (retaining 50% Foundry Pot floor `3M`), and restarts `music_main` on the next ball.

### 3.7 Grand Finale: The Great Sugar Eruption + `45.0 s` Candy Cataclysm!
- **Attainable Qualification:** Pour **2 Royal Batches** + start **1 King Caramel Shatter Multiball** + strike **1 Anvil Temper Forge** (`wizard_lit`).
- **Priority Entry (Point 6):** Shooting either ramp (`ramp_licorice_spiral` / `ramp_cauldron_jump`), `hole_cauldron_pour`, or `hole_overboil_vent` starts **The Great Sugar Eruption** directly (taking strict priority over Caldera Overflow; Thermometer holds at `99%`). Cannot start during an active multiball.
- **Phase 1 — 5-Ball Volcano Boss Battle (`22.0 s` ball save):** Regular Batch Pours, Overboil, Magma Thermometer, and Shatter armor-start are **paused**; `rising_lava_anvil` locks UP and Golem target hits damage the Boss directly. Lit Boss shots (`target_golem_chest_core`, `ramp_licorice_spiral`, `ramp_cauldron_jump`, `rising_lava_anvil`) deal **`-10%` Boss HP** and pay **`15,000,000`** each (`jackpot:eruption`).
- **Phase 2 — Boss Defeated (`0%` HP) -> Crown Supernova (`75,000,000`) & `45.0 s` Candy Cataclysm (`120M–250M+` total haul!):**
  - Dropping Boss HP to `0%` detonates **`75,000,000` Royal Crown Supernova** (`jackpot:crown_supernova`) and launches **`45.0 s` `CANDY CATACLYSM`** (`mode_complete:eruption_victory`), where every playfield switch pays **`250,000` x frenzy mult** and every ramp/major shot pays **`40,000,000`** (`jackpot:victory_lap`) while stepping the switch frenzy multiplier (`1X -> 2X -> 3X -> 4X`)!
  - When the `45.0 s` timer expires, remaining active balls stay in play with Finale scoring disabled until single-ball play, firing **`wizard_end`** (`KING SHATTERED!`) and clearing all 3 qualification flags.
- **Boss Defeat Check (Point 5):** If balls drain to `1` while Boss HP is still `> 0%`, the game fires **`wizard:failed`** (`ERUPTION ENDED` / `BOSS SURVIVED!`) — reserving `KING SHATTERED!` strictly for defeating the Boss.

---

## 4. End-of-Ball Carryover, Saved-Game State & Baseline Readout Priority

- **Carries Over Across Balls:** Batch progress & Ready flags, cycle poured flags & Wizard qualification flags, King Caramel armor cracks & Shatter Wave count, Magma Thermometer `%`, Foundry Pot (`max(3M, 50% previous)`), Captive Cube kickback counter (`mod 3`), and Extra Balls earned.
- **Resets on Drain:** Overboil Heat (`1X`) & `15 s` timer, Anvil Temper (`1X`) & Anvil lowered flush, `H-O-T` lanes & Foundry Yield Bonus (`1X`), Sugar Chain, `F-U-D` drops up, `B-A-K-E` standups off, `post_magma_save` down, `kickback_caramel_left` off, uncollected lit Extra Ball off, `diverter_lava_gate` closed unless Thermometer `== 100%`.
- **Saved-Game State Fields:** `score`, `ballNumber`, `extraBallsEarned`, `extraBallsQueued`, `batchProgressPct[4]`, `batchReadyFlags[4]`, `batchPouredCycleFlags[4]`, `batchesPouredForWizard`, `golemArmorIntact[3]`, `shatterWave`, `shatterCompletedForWizard`, `anvilTemperForgedForWizard`, `forgePot`, `magmaThermometerPct`, `captiveCubeKickbackCounter`, `wizardLit`, `hotLettersLit[3]`.
- **Baseline Status Priority:** `wizardActive > multiballActive > overboilActive > batchActive > risingAnvilActive > idleTableTelemetry` (synced with `show_overlap_policy.json`).
