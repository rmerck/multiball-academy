# Molten Sugar Kingdom — Blank-Page Table Design (v3.7d)

- **Table ID:** `molten_sugar_kingdom`
- **Full Name:** **Molten Sugar Kingdom** (*Volcanic Candy Foundry*)
- **Geometry:** `720 x 960` (`3:4` widebody, ball diameter `22 u`, minimum path `34 u`)
- **Target Framerate & WCAG-Safe Motion:** `120 Hz` on all devices (interpolated physics, dynamic GI baseline, GPU-budgeted `< 8.0 ms` shows, photo-safe `<= 2.4 Hz` large-area flash cap + Reduce Motion profile). Camera shake (`presentation.cameraShake`) uses a single-pulse recoil kick (`waveform: "single_recoil_kick"`, `maxAmplitudeUnits = 6.0 u`, `defaultFreqHz = 2.0 Hz`, `maxFreqHz = 2.2 Hz`, `attackSec = 0.035 s`, `dampingDecay = 6.5`, `minIntervalBetweenShakesSec = 0.50 s`, `maxShakesPerSec = 2.0`, disabled in Reduce Motion) across all 40 tactile hit (`1.8..2.8 u`, `0.12..0.16 s`) and major physical/feature impact (`3.2..6.0 u`, `0.15..0.22 s`) tracks.
- **How To Play (`howToPlay`, 6 pages `1/6..6/6`):** Dedicated `1/6 CONTROLS & SKILL SHOTS` page with touch controls (`text` / `textTouch`) and Mac/hardware-keyboard controls (`textDesktop` using unified `/` and `.` notation), followed by device-neutral pages `2/6`–`6/6`.
- **LED Status Board Policy:** ZERO floating playfield score/banner popups (`playfieldPopupsEnabled: false`). 100% of scoring, timers, batch progress, jackpots, warnings, and feature callouts live on the copper LED Status Board (wide panel & single-line portrait strip) via `replacesScoreOnWidePanel`, `replacesScoreOnPortraitStrip`, `stripHoldSec`, and `show_overlap_policy.json` v2.6.

---

## 1. Original Stepped Copper Boiler Architecture & Layout

- **Stepped & Chamfered Asymmetric Copper Boiler Outer Shell:** C1-smooth convex Volcanic Caldera Dome peaking at `(492, 26)` into a smooth right-side lava vat curve feeding `flip_mid_right` cleanly on full-power plunges, plus a double-chamfered copper boiler apron.
- **Inset Elevated Left Boiler-Piston Plunger:** `laneCenterX = 53.0`, `laneWidth = 44.0`, `restTopY = 656.0`, `maxPullUnits = 52.0`, `width = 34.0`, `rodHeight = 62.0`, `springHeight = 52.0`, guarded by a down-right wall-to-wall one-way wire gate (`gate_plunger_left`: `[54, 228] -> [99, 244]`, zero return pocket).
- **Four Staggered Asymmetric Flippers (ZERO Triangular Slingshots):**
  - `flip_left` (`[280, 868]`, len `106`, rest `24°`, icy turquoise-mint enameled blade for high contrast over the orange lava river)
  - `flip_right` (`[502, 848]`, len `108`, rest `152°`, hot berry-magenta enameled blade, staggered `20 u` higher, fed by a `32.2°` tangent-matched curved right funnel)
  - `flip_left_wing` (`[134, 720]`, len `72`, rest `36°`, lemon-gold blade) replacing the left slingshot
  - `flip_mid_right` (`[628, 496]`, len `78`, rest `146°`, vivid royal-violet / electric-indigo enameled blade with obsidian-iron rim for high contrast beside the orange lava) for one-touch cross-shots up `ramp_cauldron_jump`
- **Five 100%-Open Rock-Candy Pop Bumpers:** 3 Lava Gorge bumpers (`bumper_lava_orange`, `bumper_berry_pink`, `bumper_mint_turq`), 1 upper-right rogue bumper (`bumper_lemon_rogue`), and 1 giant lower-right candy kicker (`bumper_lower_kicker`, radius `27 u`) replacing the right slingshot.
- **King Caramel Golem Throne (`[444, 266]`):** Circular-faceted solid volcanic island ringed by 3 radial solid armor standups (`target_golem_left_fist`, `target_golem_chest_core`, `target_golem_right_fist`) — zero angular drop-guarded pockets.
- **Two Crossing Overhead Ramps + Return Wireform:**
  - `ramp_licorice_spiral` (hot berry-pink mouth collar, entered from `flip_right` / `flip_left` / `flip_left_wing`) -> `rail_caramel_cross` -> `roll_right_funnel` (`[598, 746]`) -> smoothly down `flip_right`.
  - `ramp_cauldron_jump` (blazing molten-amber mouth collar, entered from `flip_mid_right`) -> `hole_cauldron_pour` (`[202, 222]`) -> subway -> `hole_chocolate_vuk` (`[214, 488]`, eject `[0.76, 0.65]` @ `430 u/s` to `flip_right`).
- **Overboil Vent Saucer (`hole_overboil_vent`, `[556, 240]`):** Ejects `[0.38, 0.925]` @ `300 u/s`, clearing `bumper_lemon_rogue` cleanly onto `flip_mid_right` for instant one-touch Cauldron Jump combos.
- **Left Lava Diverter (`diverter_lava_gate`, pivot `[100, 244]`, len `34 u`):** Rest CLOSED at `32°` (deflecting into the 3-bumper Lava Gorge); swings OPEN to `108°` (tucked 100% flush along `wall_plunger_inner`, completely clear of `roll_lava_arch` at `[128, 208]`) for `8.0 s` on `captive_sugar_cube` bash or while Caldera Overflow is primed (`100%` Thermometer).
- **Sticky Caramel Kicker & Caramel Center Dam:**
  - `kickback_caramel_left` (`[104, 774]`, direction `[0.96, 0.28]`, speed `1350 u/s`) arms in the lower-left escape chute on `B-A-K-E` completion, every 3 `captive_sugar_cube` hits, or Boiler Forge Snap.
  - `post_magma_save` (`[391.5, 846.0]`, radius `8.0 u`, cleanly positioned above the resting flipper tips with zero trap pockets) rises for `8.0 s` strictly on clearing the lower-right `F-U-D` 3-drop bank.

---

## 2. Base Switch Points & End-of-Ball Foundry Yield Bonus

Every hittable or crossable part pays generous everyday points (synced 1:1 with `layout.json["rules"]["points"]` and `layout.json["rules"]["endOfBallBonus"]`):

| Playfield Part(s) | Everyday Base Award | Active-Feature Escalation / Notes |
|---|---:|---|
| `bumper_lava_orange`, `bumper_berry_pink`, `bumper_mint_turq`, `bumper_lemon_rogue` | `45,000` | `90,000` during Overboil or Multiball; `+13%` Magma Brittle, `+4%` Thermometer |
| `bumper_lower_kicker` | `55,000` | `110,000` after `F-U-D` cleared this ball; `+13%` Magma Brittle, `+4%` Thermometer |
| `spinner_peppermint_gorge` (per half-turn) | `35,000` | `70,000` during Overboil or Multiball; `+5%` Citrus Candy, `+2%` Thermometer, every 10 half-turns lights 1 `H-O-T` letter |
| `ramp_licorice_spiral` | `250,000` | `+34%` Caramel Glaze, `+8%` Thermometer |
| `ramp_cauldron_jump` | `300,000` | `+8%` Thermometer, feeds `hole_cauldron_pour` |
| `rail_caramel_cross` | `75,000` | Return wireform glide into `roll_right_funnel` |
| `roll_hot_h`, `roll_hot_o`, `roll_hot_t` | `60,000` unlit / `25,000` lit | Completing `H-O-T` pays `500,000` + steps Foundry Yield Bonus `2X..12X` |
| `roll_gauge_low`, `roll_gauge_mid`, `roll_gauge_high` | `40,000` | Evaluates `750,000` Sweet-Spot Skill Shot on plunge |
| `roll_lava_arch` | `120,000` | Lights 1 unlit `H-O-T` letter; erupts Caldera Overflow when Thermometer `== 100%` |
| `roll_left_wing_feed` | `50,000` | Feeds `flip_left_wing` |
| `roll_left_escape` | `75,000` | Feeds `kickback_caramel_left` chute |
| `roll_right_funnel` | `65,000` | Feeds `flip_right` |
| `roll_right_outlane` | `100,000` | Right outlane consolation switch |
| `hole_cauldron_pour` | `200,000` | When no Batch is Ready; otherwise pours & cashes Ready Batch(es) |
| `hole_chocolate_vuk` | `125,000` | Subway VUK launch to `flip_right` |
| `hole_overboil_vent` | `150,000` | `+10%` Thermometer when no Batch Ready; `250,000` when stoking `2X..4X` or revisiting at `4X` |
| `target_golem_left_fist`, `target_golem_chest_core`, `target_golem_right_fist` | `120,000` | Cracks radial armor; `3,600,000` Core Mega-Crack in Shatter; `15,000,000` Boss hit in Finale |
| `target_bake_b`, `target_bake_a`, `target_bake_k`, `target_bake_e` | `75,000` unlit / `30,000` lit | Completing `B-A-K-E` pays `650,000` + `+50%` Royal Fudge + arms `kickback_caramel_left` |
| `target_caldera_1`, `target_caldera_2` | `95,000` | `+25%` Citrus Candy, `+5%` Thermometer |
| `drop_fud_f`, `drop_fud_u`, `drop_fud_d` | `90,000` | Clearing `F-U-D` pays `600,000` + `+50%` Royal Fudge + raises `8.0 s` `post_magma_save` |
| `captive_sugar_cube` | `150,000` | Instant `+150,000` + `+350,000` Foundry Pot (`forge_pot_feed`) + `8.0 s` open diverter; every 3rd hit arms kickback |
| `kickback_caramel_left` | `250,000` | Paid when Sticky Caramel Kicker fires to save a left-escape ball |
| `rising_lava_anvil` | `500,000` | Instant `+500,000` + `+500,000` Foundry Pot + `+1X` Anvil Temper (`1X..5X`); `15,000,000` Boss hit in Finale |

- **End-of-Ball Foundry Yield Bonus Formula (`rules.endOfBallBonus`):**
  - `baseBonus = min(2,500,000, 100,000 + rampsMadeThisBall * 75,000 + batchesPouredThisBall * 250,000 + targetsAndDropsThisBall * 30,000 + bumperHitsThisBall * 15,000 + spinnerHalfTurnsThisBall * 10,000 + anvilStrikesThisBall * 100,000)`
  - `finalBonus = baseBonus * foundryYieldBonusMultiplier` (`1X` default; stepped by `H-O-T` completions to `2X / 4X / 6X / 9X / 12X`, up to `30,000,000` max per ball).
  - Forfeited to `0` on `tilt`.

---

## 3. Core Playfield Multipliers & Finale Frenzy Scaling

- **Two Core Playfield Multipliers during normal play (zero duplicate Heat naming):**
  1. **Overboil Heat (`1X -> 2X -> 3X -> 4X`):** Built at `hole_overboil_vent` during the `15.0 s` volatile Overboil window. Applies strictly to **Batch Pours** (`batch_poured` / `batch_royal_blend`). Resets immediately to `1X` and ends the `15.0 s` timer upon Pour, Boil-Over, final ball drain (`ballsInPlay == 0`), or tilt.
  2. **Anvil Temper (`1X -> 2X -> 3X -> 4X -> 5X`):** Forged (`+1X` per strike, untimed until Pour) by bashing the raised `rising_lava_anvil`. Applies strictly to **Batch Pours** and **Volcano Jackpots** (`jackpot:volcano`). Consumed back to `1X` when a Batch is poured (quenching the Anvil) or on final ball drain (`ballsInPlay == 0`) / tilt.
- **Candy Cataclysm Victory Frenzy Switch Scaling (`1X -> 2X -> 3X -> 4X`):** Active strictly during the `45.0 s` post-Boss Finale frenzy (`mode_complete:eruption_victory`), where every **ramp** shot (`ramp_licorice_spiral` or `ramp_cauldron_jump`) pays a flat `40,000,000` (`CATACLYSM RAMP!`) and steps the switch frenzy multiplier (`1X..4X`) on everyday switches (`250,000 * frenzy_x`, including the anvil and golem targets).

*(End-of-ball Foundry Yield Bonus `2X / 4X / 6X / 9X / 12X` applies strictly to end-of-ball bonus tally, and Sugar Chain pays flat escalating bonuses — never multiplying pours or jackpots.)*

---

## 4. Complete Ruleset & Scoring Specification

### 4.1 Skill Shots & Initial Ball Save (`15.0 s`)
- **Thermometer Sweet-Spot Plunge (`skill_shot:sweet_spot`):** While the ball waits at the left boiler plunger, a single turquoise gauge lamp cycles slowly (`1.2 s` per zone, or flipper-selectable) across Low (`lamp_roll_gauge_low` / `roll_gauge_low`, widened `r = 22 u`), Mid (`lamp_roll_gauge_mid` / `roll_gauge_mid`, widened `r = 30 u`), and High (`lamp_roll_gauge_high` / `roll_gauge_high`, widened `r = 30 u`). The target zone **locks immediately when plunger pull begins** so holding never shifts the target mid-pull, while `lamp_plunger_pip_1..4` fill bottom-up to telegraph the live Boiler Pressure band (`1–2` pips Low, `3` pips Mid, `4` pips High). Once the ball clears `gate_plunger_left` / `roll_gauge_low` (rejecting weak `< 0.30 s` roll-backs), Sweet-Spot evaluates across three wide, contiguous, aimable hold bands — **Low `0.30–0.56 s` (`260 ms`)**, **Mid `0.56–0.78 s` (`220 ms`)**, **High `0.78–1.00 s` (`220 ms`)**. Because every launch crosses `roll_gauge_low`, Low evaluates strictly by the held Boiler Pressure band (`lowEvaluatesByHoldBandOnly: true`, zero spatial sensor fallback); Mid and High may also award if the ball physically crosses their upper-arch sensor (`roll_gauge_mid`, or `roll_gauge_high` / `roll_hot_h/o/t` for High) before any lower playfield switch. Matching pays **`750,000`**, adds **`+50%` ingredients** to the lowest-progress incomplete Candy Batch, and adds **`+500,000`** to the Foundry Pot.
- **Boiler Forge Snap (`skill_shot:forge_snap`):** Plunge in the High boiler band (`>= 0.78 s`) and shoot either **`ramp_cauldron_jump`** or **`ramp_licorice_spiral`** within **`5.0 s`** of launch (`allowAnyFlipperWithinWindow: true`, any flipper touches allowed inside the 5.0 s window — no single-touch restriction) -> **`1,750,000`**, fills the lowest incomplete Candy Batch straight to **`100%` Ready** (or `+1,000,000` Foundry Pot if all 4 are already Ready), and arms `kickback_caramel_left`.

### 4.2 Press-Your-Luck Royal Recipe Forge (4 Untimed Candy Batches)
Fill all 4 iconic Candy Batches in ANY order — no shot clocks while gathering ingredients:
1. **Caramel Glaze:** 3 shots up `ramp_licorice_spiral` (`34%` each; `250,000` per ramp; slow-blinks `lamp_shot_licorice_ramp_arrow`).
2. **Magma Brittle:** 8 bumper hits (`13%` each; `45,000`–`55,000` per bumper; slow-blinks `lamp_shot_gorge_bumpers_arrow`).
3. **Citrus Candy:** 20 half-turns of `spinner_peppermint_gorge` (`5%` and `35,000` per half-turn) OR 4 hits on `target_caldera_1/2` (`25%` each; `95,000` per hit). While Citrus Candy is incomplete, `lamp_shot_overboil_vent_arrow` slow-blinks (`1.2 Hz`, because the peppermint spinner sits on that lane, whenever not already fast-blinking for Overboil/Extra Ball/Shatter/Wizard) alongside pulsing turquoise `group:bank_caldera`.
4. **Royal Fudge:** Complete `B-A-K-E` standups (`50%`, `650,000` + arms `kickback_caramel_left`) AND clear `F-U-D` drops (`50%`, `600,000` + raises `8.0 s` `post_magma_save`), indicated by `group:bank_bake` and `group:bank_fud`.

- **Batch Progress Readout (`batch_progress` tokens `{count}` and `{left}`):** `{count}` is the number of Candy Batches currently **Ready OR Poured** in the active 4-batch cycle (`0..4`, shown in `({count}/4)` and `BAT {count}/4`). `{left}` is the remaining count of the triggering shot needed to fill THIS batch (`ceil((100 - batchProgressPct) / shotIncrementPct)` — e.g., `2..1` ramps, `7..1` bumpers, `1` bank, or `19..1` spinner half-turns / `3..1` caldera hits). Every spinner half-turn awards `+5%` and `35,000` immediately while throttling the `batch_progress` HUD callout to at most once every `0.75 s` (firing `batch_ready` immediately on completion).

- **Reaching `100%` Ready (`batch_ready`):** Automatically opens the twin-leaf cast-iron blast doors and raises `rising_lava_anvil` (untimed!). No instant points are paid until poured.
- **Press-Your-Luck Overboil (`batch_overboil`):** With >= 1 Ready Batch, shoot `hole_overboil_vent` to stoke **Overboil Heat (`1X -> 2X -> 3X -> 4X`)** and start a **`15.0 s`** volatile timer (no batch ready pays `150,000` + `+10%` Thermometer; visiting again at `4X` pays `250,000` without resetting the timer). Final `4 s` fires `batch_boilover_warn` with the dedicated whistling copper pressure-kettle boil-over alarm (`sfx_boilover_warn`, distinct from both `sfx_tilt_warn` and `sfx_foundry_scoop`); expiry fires `batch_boilover` cooling Overboil Heat back to `1X` while keeping Ready Batches ready.
- **Pouring at Cauldron (`batch_poured` / `batch_royal_blend`):**
  - Cycle sequential Base Pour values: **`2,000,000` / `2,500,000` / `3,000,000` / `3,500,000`** (Batches 1..4 in cycle).
  - **Combined Multiplier (`total_x`):** `total_x = overboilHeat [1..4] + anvilTemper [1..5] - 1` (range **`1X` to `8X`**).
  - **Single-Batch Pour (`batch_poured`):** `base * total_x` = **`2,000,000` to `28,000,000`** (`2M..16M`, `2.5M..20M`, `3M..24M`, `3.5M..28M`) **+ `100%` of the accumulated Foundry Pot (`3M+`)**!
  - **Multi-Batch Royal Blend (`batch_royal_blend`, 2–4 Ready Batches poured together):**
    - **Base Used:** **`sumOfReadyBatchBases`** — the exact sum of the sequential cycle base values of all Ready batches poured together (e.g., pouring Batches 1 & 2 together uses `2,000,000 + 2,500,000 = 4,500,000` base).
    - **Formula:** `min(60,000,000, sumOfReadyBatchBases * total_x * (1.0 + 0.50 * (blendCount - 1)))` (`1.5X` for 2-batch, `2.0X` for 3-batch, `2.5X` for 4-batch synergy) **+ `100%` of the accumulated Foundry Pot**!
    - **Wizard Qualification Count:** A Royal Blend counts as **`blendCount` Royal Batches** toward Great Sugar Eruption qualification (so pouring a 2-batch Royal Blend immediately satisfies the `2 Royal Batches` requirement!).
  - **Explicit Post-Pour Reset:** Immediately upon Pour, Overboil Heat resets to **`1X`**, its `15.0 s` timer ends, every poured batch is marked poured and emptied (refillable on the next cycle once all 4 are poured), Foundry Pot cashes out and resets to `3,000,000`, Anvil Temper resets to **`1X`**, and `rising_lava_anvil` **quenches and lowers flush** (`sunk:rising_lava_anvil`).

### 4.3 Hold-the-Anvil Temper Forge (`rising_lava_anvil` — Untimed Permanent Forge Station!)
- **Twin-Leaf Split Cast-Iron Blast Doors:** Opens in `0.62 s` (`reboundImpulse = 685.0`) whenever:
  1. **ANY Candy Batch reaches `100%` Ready**,
  2. **A new ball enters active play while ANY Candy Batch is ALREADY Ready** (including when all 4 batches carried over Ready from the previous ball — auto-raises on the first playfield switch or `0.8 s` after launch once opening `[323.5, 196.5]` is clear!),
  3. **Magma Thermometer hits `100%` (or starts a new ball already at `100%`)**, or
  4. **The Great Sugar Eruption Finale starts** (waits until no ball overlaps opening `[323.5, 196.5]`, `r = 38 u`).
- **NO Countdown Timer (`hold = 0.0`):** Stays UP indefinitely as an active risk-reward forge station!
- **Forging Strikes (`hit:rising_lava_anvil`):** Every direct bash pays **`500,000`**, adds **`+500,000`** to the **Foundry Pot** (starts at `3,000,000` on Ball 1; carries `max(3M, 50% of previous pot)` across drains), and forges **`+1X` Anvil Temper (`1X -> 2X -> 3X -> 4X -> 5X` max)** for your next Batch Pour or Volcano Jackpot. Never auto-sinks on hit count!
- **Golden Temper Supernova (`bonus:golden_temper`):** Reaching **`5X` Max Anvil Temper** detonates a **`5,000,000`** Supernova + injects an **`18.0 s` 2-ball Forge-Spark add-a-ball** (`multiball_start:forge_spark`) while the Anvil **remains UP** until you cash out with a Batch Pour!
- **Quench & Lower (`sunk:rising_lava_anvil`):** Lowers ONLY on:
  1. **Batch Pour / Royal Blend quench** at `hole_cauldron_pour` (cashing out Anvil Temper & Foundry Pot and slamming the twin cast-iron blast doors shut),
  2. **Great Sugar Eruption Finale end (`wizard_end` or `wizard:failed`)** — lowers immediately as the Finale concludes and normal play resumes,
  3. **Final ball drain (`ballsInPlay == 0`, end of ball)** — losing a single ball during multiball while `>= 1` ball remains in play does **NOT** lower the Anvil!, or
  4. **Tilt**.

### 4.4 King Caramel Shatter Multiball (3-Ball Bash-to-Shatter)
- Crack King Caramel's 3 radial solid armor plates (`target_golem_left_fist`, `target_golem_chest_core`, `target_golem_right_fist` — **`120,000`** each; cracks carry across single-ball drains).
- Cracking the 3rd plate immediately erupts **3-Ball Shatter Multiball** (`750,000` start, `16.0 s` ball save).
- **2 Roaming Molten Gold Jackpot Lanes (`jackpot:shard`):** Roams over the exact 5-lane pool `["ramp_licorice_spiral", "ramp_cauldron_jump", "roll_lava_arch", "hole_overboil_vent", "bumper_gorge"]` (where `bumper_gorge` triggers on any hit to `bumper_lava_orange`, `bumper_berry_pink`, or `bumper_mint_turq`; King Caramel's golem core arrow is excluded so it stays dedicated to the `3,600,000` Core Mega-Crack). Starts on `[0, 1]` (`ramp_licorice_spiral` + `ramp_cauldron_jump`) and advances both indices by **`+2 mod 5`** on every `jackpot:shard` collection (`[0,1] -> [2,3] -> [4,0] -> [1,2] -> [3,4] -> [0,1]`), always presenting 2 fresh lanes (`2,200,000` each) with zero immediate repeat.
- **Crown Core Double-Up (`jackpot:core`):** Bashing King Caramel's exposed core pays **`3,600,000`** (displayed live as `+{points}`) AND doubles the very next Roaming Molten Gold Jackpot to **`4,400,000`**!
- **Armor Regeneration (`golem_wave_regen`):** Every 3 Core Jackpots pays **`2,500,000`** and regenerates Armor Wave `N+1` (Core Jackpot stays a crisp flat `3,600,000`). Armor Waves reset to Wave `1` on new game; armor resets intact when balls drop to `1`.

### 4.5 Magma Thermometer & Caldera Overflow Multiball (2 -> 5 Balls!)
- **Thermometer Fill:** Bumpers `+4%`, spinner half-turns `+2%`, standups/drops/captive cube `+5%`, ramps/holes `+8%`, Sugar Chain steps `+10%`. Pays `150K / 300K / 450K` at `25% / 50% / 75%` (`thermometer_step`). Persists across drains; holds at **`99%`** while Great Sugar Eruption Finale is lit or active (Finale always takes priority!).
- **Primed (`100%`, `caldera_primed`):** Raises `rising_lava_anvil` and swings `diverter_lava_gate` OPEN (`108°` flush) so shooting `roll_lava_arch` or either ramp erupts **Caldera Overflow Multiball** (`800,000` start, `2` balls, `14.0 s` ball save).
- **Lit Shot Arrows:** `ramp_licorice_spiral`, `ramp_cauldron_jump`, `roll_lava_arch`, and `hole_cauldron_pour`.
- **Escalation & Volcano Jackpots (`jackpot:volcano`):** **Every hit to any of the 4 `litShotArrows` (`ramp_licorice_spiral`, `ramp_cauldron_jump`, `roll_lava_arch`, `hole_cauldron_pour`) pays `jackpot:volcano` immediately from Shot #1 onward** (`2,000,000` at Lvl 1 -> `4,000,000` at Lvl 2 -> `6,000,000` at Lvl 3 -> `8,000,000` at Lvl 4, multiplied by active **Anvil Temper `1X..5X`** up to **`40,000,000`** per shot!) AND increments the escalation shot counter — every 6 lit shots escalates (`caldera_escalate`: `+1` level and `+1` ball up to `5` standalone, no flat escalation points).
- **Shatter + Caldera Overlap Cap:** If Shatter and Caldera run simultaneously, active balls cap at **`4`** (add `+1` ball only if `ballsInPlay < 4`). Resets Thermometer to `0%` when Caldera ends (`ballsInPlay == 1`).

### 4.6 Sugar Chain (`5.0 s`), `H-O-T` Bonus X, Extra Ball & Tilt
- **Sugar Chain (`5.0 s` window):** Strictly alternating shots between left-side flippers (`flip_left` / `flip_left_wing`) and right-side flippers (`flip_right` / `flip_mid_right`) — determined by the **flipper the ball touched last before the shot** (`last_flipper_touched_before_shot`) — hitting distinct major shots within `5.0 s`. Pays a flat escalating chain bonus: **`250,000 -> 500,000 -> 1,000,000 -> 2,000,000 -> 3,000,000`** (capped at `3,000,000` on every subsequent step; **NEVER multiplies Batch Pours or Jackpots**).
- **`H-O-T` Foundry Yield Bonus (`2X / 4X / 6X / 9X / 12X`):** No flipper lane-change. Light **1 unlit `H-O-T` letter** by rolling directly through `H-O-T` top lanes, **every 10 half-turns of `spinner_peppermint_gorge`**, OR **every `roll_lava_arch` orbit pass**! Completing all 3 letters pays `500,000` and steps end-of-ball Foundry Yield Bonus (`2X -> 4X -> 6X -> 9X -> 12X`).
- **Extra Ball (`max 2` per game, repeating thresholds):** Triggered on **every 3rd Batch poured (`3, 6, 9, ...`) AND every 2nd Shatter Multiball started (`2, 4, 6, ...`)**. While `extraBallsEarnedThisGame < 2` and Extra Ball is not already lit, lights Extra Ball at `hole_overboil_vent` (`extra_ball:lit`). Once `extraBallsEarnedThisGame >= 2` (or if Extra Ball is already lit when another repeating threshold hits), immediately awards **`4,500,000` Royal Reserve** (`extra_ball:reserve_points`).
- **Tilt (`2` warnings, `5.5 s` decay):** 3rd nudge fires `tilt` — immediately kills flippers, dims GI to `0.08`, cuts music, **cancels any active Ball Save**, forfeits end-of-ball bonus to `0`, resets Overboil Heat & Anvil Temper to `1X`, lowers `post_magma_save` and `rising_lava_anvil` (retaining 50% Foundry Pot floor `3M`), and restarts `music_main` on the next ball.

### 4.7 Grand Finale: The Great Sugar Eruption + `45.0 s` Candy Cataclysm!
- **Attainable Qualification:** Pour **2 Royal Batches** (a 2-batch Royal Blend counts as 2!) + start **1 King Caramel Shatter Multiball** + strike **1 Anvil Temper Forge** (`wizard_lit`).
- **Priority Entry:** Shooting either ramp (`ramp_licorice_spiral` / `ramp_cauldron_jump`), `hole_cauldron_pour`, or `hole_overboil_vent` starts **The Great Sugar Eruption** directly (taking strict priority over Caldera Overflow; Thermometer holds at `99%`). Cannot start during an active multiball.
- **Phase 1 — 5-Ball Volcano Boss Battle (`22.0 s` ball save):** Regular Batch Pours, Overboil, Magma Thermometer, and Shatter armor-start are **paused**; `rising_lava_anvil` locks UP and all three Golem targets damage the Boss directly. Lit Boss shots (**all 3 Golem targets `target_golem_left_fist`, `target_golem_chest_core`, `target_golem_right_fist`**, **`ramp_licorice_spiral`**, **`ramp_cauldron_jump`**, and **`rising_lava_anvil`**) deal **`-10%` Boss HP** and pay **`15,000,000`** each (`jackpot:eruption`).
- **Phase 2 — Boss Defeated (`0%` HP) -> Crown Supernova (`75,000,000`) & `45.0 s` Candy Cataclysm (`120M–250M+` total haul!):**
  - Dropping Boss HP to `0%` detonates **`75,000,000` Royal Crown Supernova** (`jackpot:crown_supernova`) and launches **`45.0 s` `CANDY CATACLYSM`** (`mode_complete:eruption_victory`), where every everyday playfield switch (including `rising_lava_anvil` and Golem targets) pays **`250,000 * frenzy_x`** (`1X -> 2X -> 3X -> 4X`) and **strictly the two ramps (`ramp_licorice_spiral` and `ramp_cauldron_jump`)** pay a flat **`40,000,000`** (`jackpot:victory_lap`, `"CATACLYSM RAMP!"`) while stepping the switch frenzy multiplier (`1X -> 2X -> 3X -> 4X`)!
  - When the `45.0 s` timer expires, remaining active balls stay in play with Finale scoring disabled until single-ball play, firing **`wizard_end`** (`KING SHATTERED!`), **lowering `rising_lava_anvil` immediately**, and clearing all 3 qualification flags.
- **Boss Defeat Check:** If balls drain to `1` while Boss HP is still `> 0%`, the game fires **`wizard:failed`** (`ERUPTION ENDED` / `BOSS SURVIVED!`), **lowers `rising_lava_anvil` immediately**, and clears all 3 qualification flags — reserving `KING SHATTERED!` strictly for defeating the Boss.

---

## 5. End-of-Ball Carryover, Saved-Game State & Baseline Readout Priority

- **End-of-Ball Drain Definition:** `"drain"` resets below fire **ONLY on final ball drain (`ballsInPlay == 0`)** — losing a ball during multiball while `>= 1` ball remains in play does **NOT** trigger drain resets or lower `rising_lava_anvil`!
- **Carries Over Across Balls:** Batch progress & Ready flags (if any Batch or 100% Thermometer carries over Ready, `rising_lava_anvil` auto-raises on new-ball play entry!), cycle poured flags & Wizard qualification flags, King Caramel armor cracks & Shatter Wave count, Magma Thermometer `%`, Foundry Pot (`max(3M, 50% previous)`), Captive Cube kickback counter (`mod 3`), and Extra Balls earned.
- **Resets on Final Ball Drain (`ballsInPlay == 0`):** Overboil Heat (`1X`) & `15 s` timer, Anvil Temper (`1X`) & Anvil lowered flush (until auto-raised if a Ready batch carries over), `H-O-T` lanes & Foundry Yield Bonus (`1X`), Sugar Chain, `F-U-D` drops up, `B-A-K-E` standups off, `post_magma_save` down, `kickback_caramel_left` off, uncollected lit Extra Ball off, `diverter_lava_gate` closed unless Thermometer `== 100%`.
- **Saved-Game State Policy & Fields:** A mid-game saved session preserves **ALL** active in-ball and cross-ball state cleanly — including **every end-of-ball bonus counter** (`rampsMadeThisBall`, `batchesPouredThisBall`, `targetsAndDropsThisBall`, `bumperHitsThisBall`, `spinnerHalfTurnsThisBall`, `spinnerHalfTurnsMod10ForHot`, `anvilStrikesThisBall`), **all lit letters and dropped targets in `B-A-K-E`, `F-U-D`, `H-O-T`, and `Caldera`** (`bakeLettersLit[4]`, `fudDropsDown[3]`, `fudBankClearedThisBall`, `calderaTargetsHitThisBall[2]`, `hotLettersLit[3]`), **cumulative Extra Ball progress counters** (`totalBatchesPouredThisGame`, `shatterMultiballsStartedThisGame`, `extraBallsEarnedThisGame`, `extraBallsQueued`, `extraBallLit`), Sugar Chain & corridor shot pips (`corridorShotPipsThisBall[6]`, `sugarChainStep`, `sugarChainTimerRemainingSec`, `sugarChainLastFlipperSide`), Foundry Yield Bonus Multiplier, Overboil Heat & remaining timer, Anvil Temper, raised Anvil state, kickback/dam/diverter timers, Batches, Foundry Pot, Golem Wave, and Wizard qualification — so continuing mid-ball pays the exact full bonus and loses zero bank or Extra Ball progress. End-of-ball resets fire strictly on final ball drain (`ballsInPlay == 0`). Full field list (1:1 with `layout.json["rules"]["savedGameStateFields"]`): `score`, `ballNumber`, `totalBatchesPouredThisGame`, `shatterMultiballsStartedThisGame`, `extraBallsEarnedThisGame`, `extraBallsQueued`, `extraBallLit`, `rampsMadeThisBall`, `batchesPouredThisBall`, `targetsAndDropsThisBall`, `bumperHitsThisBall`, `spinnerHalfTurnsThisBall`, `spinnerHalfTurnsMod10ForHot`, `anvilStrikesThisBall`, `bakeLettersLit[4]`, `fudDropsDown[3]`, `fudBankClearedThisBall`, `calderaTargetsHitThisBall[2]`, `hotLettersLit[3]`, `corridorShotPipsThisBall[6]`, `sugarChainStep`, `sugarChainTimerRemainingSec`, `sugarChainLastFlipperSide`, `batchProgressPct[4]`, `batchReadyFlags[4]`, `batchPouredCycleFlags[4]`, `batchesPouredForWizard`, `golemArmorIntact[3]`, `shatterWave`, `shatterCompletedForWizard`, `anvilTemperForgedForWizard`, `forgePot`, `magmaThermometerPct`, `captiveCubeKickbackCounter`, `wizardLit`, `foundryYieldBonusMultiplier`, `overboilHeat`, `overboilTimerRemainingSec`, `anvilTemper`, `risingAnvilUp`, `kickbackArmed`, `caramelDamRemainingSec`, `diverterOpenRemainingSec`.
- **Announcer Callout Scope:** Keeping the finalized 14-entry dual-voice announcer roster (`vo_golden_temper`, `vo_great_sugar_eruption`, `vo_caldera_overflow`, `vo_shatter_multiball`, `vo_jackpot`, `vo_super_jackpot`, etc.) without extra dedicated Anvil-raise or Candy Cataclysm voice clips is intentional — the twin-leaf blast-door mechanical roar and Cataclysm musical/light shift provide immediate non-verbal feedback without crowding the voice channel.
- **Baseline Status Priority:** `wizardActive > multiballActive > overboilActive > batchActive > risingAnvilActive > idleTableTelemetry` (synced with `show_overlap_policy.json` v2.6).
