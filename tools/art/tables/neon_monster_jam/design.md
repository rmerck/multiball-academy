# Voltage Fang Festival — Blank-Page Table, Ruleset & 120 Hz Show Design

## 1. World, Theme & Aesthetic
- **Theme:** A wild midnight rooftop rock concert staged by original monster musicians above a glowing neon metropolis — towering hazard-yellow **Amplifier Stacks**, the four-eyed crimson-mohawk purple **Rex Decibel Kaiju Singer** whose giant hinged chrome jaw guards the Backstage Vault Lock, a spinning upper-right rooftop **Neon Vinyl Turntable** with articulated chrome tonearm, a mid-right **4-Bumper Sparkle Drum-Kit Nest** hammered by a horned yellow gremlin drummer, a fuzzy three-eyed electric-blue **Guitarist Monster**, and sweeping **Wing-Sweep Electric-Blue Guitar-Fretboard & Amp-Crimson Crowd-Surf Ramps** framing the stage without hiding a single lamp or toy!
- **Display Title:** Official player-facing title is **Voltage Fang Festival** (stamped cleanly into the marquee plaques of `export/title.png` and `export/backglass.png` via sculpted glyphs; internal table ID & directory stay `neon_monster_jam`).
- **Palette:** Electric Concert Purple (`#8E2BFF`), Blazing Stage Blue (`#00A8FF`), Hazard Yellow (`#FFE800`), Amp-Glow Crimson Red (`#FF1E3C`), Brushed Road-Case Chrome (`#E8F4FF`), Deep Midnight Concert Stage Indigo (`#120826` high-contrast rolling stage floor).
- **Ball Clarity Rule:** Zero spherical pearl or ball-shaped decorative props — all lamp inserts use crisp guitar picks, jagged lightning bolts, rectangular equalizer VU-meter bars, hexagonal amp bolts, directional arrows, chevrons, and concert starbursts, while flasher domes are dark-tinted faceted ruby-crimson concert strobes (never silver balls!), so the **blazing mirror-chrome silver steel pinball** (`22 u`) gleams like a stage spotlight everywhere.
- **Coordinate System:** **`576 x 980` table units (sleek tall rooftop concert-arena proportion)**, origin top-left, `+y` down, ball diameter **`22.0` units**, minimum path clearance **`34.0` units**.
- **Zero Structural Reuse (100% Distinct from Original, Abyss Carnival, AND Molten Sugar Kingdom):**
  1. **Faceted Asymmetric Concert-Truss Roof Canopy** peaking upper-left-center and sloping cleanly down across the rooftop lighting truss (zero symmetric round dome arch!).
  2. **Half-Height High-Piston Amp-Cannon Launch Chute (`plunger_main`, `x = 520..562`, `restTopY = 710`, stopping at `y = 474`)** exiting mid-right via `gate_plunger_exit` into the Drum-Kit & Vinyl Turntable arena, leaving the entire upper-right quadrant free of any shooter divider.
  3. **Pure 2-Flipper Staggered Left-High / Right-Low Power-Chord Stance (`flip_left` `[140, 886]`, `flip_right` `[382, 918]`, length `108 u`)** — the exact opposite stagger of Molten (left-low/right-high), distinct from Abyss/Original's symmetric level flippers, and the ONLY pure 2-flipper high-flow fan arena among all four tables!
  4. **Radically Asymmetric Lower Third:** Left side has **ZERO triangular slingshot** (open lower-left `R-O-K` 3-drop bank + high-voltage `kickback_amp_left` outlane + curved left inlane); right side has **ONE compact high-right speaker slingshot (`sling_amp_right`)** beside a single right inlane with **ZERO right outlane**!
  5. **Holes on Center & Right (flipped opposite Abyss's 2 left holes!):** Guarded upper-center `hole_kaiju_mouth`, upper-right backstage `hole_stage_vuk` (ejecting cleanly over the drum kit onto `flip_left`), and lower-right `hole_soundboard_scoop` (ejecting cleanly onto `flip_left`)!
  6. **Mid-Left Stage-Wing Pointed-Hexagon Rising Obstacle (`rising_pyro_riser` at `[164, 526]`):** Angular pointed-top hexagon rising out of the mid-left concert stage wing (distinct in both shape and position from Abyss's lower-center circle and Molten's upper-center circle!).

---

## 2. Numbered Shot Map (Pure 2-Flipper High-Flow Radial Arena)

| # | Shot / Feature | Primary Flipper | Layout IDs | Feed / Flow Behavior |
|---|---|---|---|---|
| **1** | **Lower-Left `R-O-K` Stage-Dive Drop Bank** | Right Flipper (`flip_right`) | `drop_rok_r`, `drop_rok_o`, `drop_rok_k` | Sweeping `drop_rok_r..k` relights `kickback_amp_left`, advances Extra Ball qualification, and triggers Dueling Encore Add-A-Ball! |
| **2** | **Mid-Left 3-Stage Solo Bank, Upper-Left `A-M-P` Stack & Lightning Spinner** | Right Flipper (`flip_right`) | `target_solo_1`, `target_solo_2`, `target_solo_3`, `spinner_left_lightning`, `target_amp_a`, `target_amp_m`, `target_amp_p` | Completing the **3-Stage Solo Bank (`target_solo_1..3`)** awards `500,000` Solo Bonus and spots **+1 Jackpot step** toward Super Jackpot during Multiball (or advances next Setlist Mode qualification in single-ball play). Completing **`A-M-P`** awards `350,000` Amp-Stack Bonus, advances **EQ Multiplier (+2X)**, and spots 1 `J-A-M` drop target. Ripping `spinner_left_lightning` drives Stage-Dive Frenzy combos! |
| **3** | **Wing-Sweep Amp-Crimson Crowd-Surf Ramp** | Right Flipper (`flip_right`) | `ramp_crowd_surf` -> `rail_truss_left` -> `roll_left_inlane` | Clean upper-left entry (`[144, 332]`) soaring around the rooftop truss and delivering straight down `rail_truss_left` onto `flip_left` for endless alternating ramp combos! |
| **4** | **Captive Crystal Guitar Pick** | Left or Right Flipper (`flip_left`, `flip_right`) | `captive_guitar_pick` | Angular triangular glowing crystal guitar pick in upper-center-left fan. Bashing escalates **Stage Decibel Multiplier** (`2X -> 4X -> 6X -> 8X`) on the right EQ column! |
| **5** | **Upper-Center Rex Decibel Kaiju Maw Lock (Guarded!)** | Left or Right Flipper (`flip_left`, `flip_right`) | `drop_jam_j`, `drop_jam_a`, `drop_jam_m`, `toy_kaiju_singer`, `hole_kaiju_mouth` -> `hole_stage_vuk` | `hole_kaiju_mouth` is physically sealed behind the `J-A-M` 3-drop monitor barrier (`requiresDropBank: "jam"`). Clearing all 3 `J-A-M` drops blows open the mouth and swings Rex's chrome jaw wide (`0° -> 44°`) to swallow balls for Backstage Vault Locks; locked balls eject from `hole_stage_vuk` (`[-0.914, -0.407]`, speed `260`) arching cleanly above the drum kit straight onto `flip_left`! |
| **6** | **Wing-Sweep Electric-Blue Guitar-Fretboard Ramp** | Left Flipper (`flip_left`) | `ramp_guitar_fretboard` -> `rail_truss_right` -> `roll_right_inlane` | Center-right entry (`[306, 326]`) haloing cleanly around the upper-right Vinyl Turntable and diving down `rail_truss_right` straight to `flip_right` for relentless dueling combos! |
| **7** | **Upper-Right Spinning Neon Vinyl Turntable, Record Spinner & DJ Speakers** | Left Flipper (`flip_left`) | `spinner_vinyl_record`, `toy_vinyl_turntable`, `diverter_stage_right`, `target_speaker_hi`, `target_speaker_sub`, `hole_stage_vuk` | Ripping `spinner_vinyl_record` whips balls onto the live friction Vinyl Turntable platter (`14 -> 48 RPM`) and bounces into the two DJ Booth Speakers (`target_speaker_hi`, `target_speaker_sub`); hitting both speakers awards `400,000` Bass-Boost Bonus and spins the turntable at `48 RPM` Turbo Scratch for 15 s (doubling spinner values)! |
| **8** | **Mid-Right 4-Bumper Drum-Kit Nest & Lower-Right Soundboard Scoop** | Left Flipper (`flip_left`) | `bumper_drum_snare`, `bumper_drum_tom_l`, `bumper_drum_cymbal`, `bumper_drum_tom_r`, `hole_soundboard_scoop` | Firing into the mid-right sparkle drum cluster erupts non-stop percussive points; shooting `hole_soundboard_scoop` (`[464, 606]`) starts Setlist Modes, awards Mystery Backstage Passes, and ejects (`[-0.940, 0.342]`, speed `465`) cleanly onto `flip_left`! |

---

## 3. Scoring, Rising Obstacle, Modes, Multiballs & Rules

### Half-Height Amp-Cannon 3-Tier Skill Shot (`plunger_main` -> `gate_plunger_exit`)
- **Tier 1 (`roll_amp_skill_1`, soft climb past launch gate):** `500,000` pts + `+2X` EQ Multiplier!
- **Tier 2 (`roll_amp_skill_2`, medium climb onto upper-right DJ deck):** `900,000` pts + `kickback_amp_left` supercharged!
- **Tier 3 (`roll_amp_skill_3`, full-power blast over roof peak -> immediate `ramp_guitar_fretboard` or `ramp_crowd_surf` within 4 s):** **`2,500,000` SUPER AMP SKILL SHOT** + instant Kaiju Lock 1!

### Rising Under-Table Obstacle: **THE RISING PYRO AMP-TOWER STAGE LIFT (`rising_pyro_riser`)**
- **Location:** Mid-Left Stage Wing hexagonal hydraulic trapdoor (`opening`: pointed-top hexagon at `[164, 526]`, radius `36 u`; active `solid`: pointed-top hexagon radius `23 u`).
- **Hidden State (DOWN):** Flush hazard-striped steel hexagonal stage hatch (`hatch_closed`, tower shows transparent `pyro_hidden` at constant `scale: 1.0`) — balls roll effortlessly across the left stage floor.
- **Raise Trigger & Score Marks:** Rises at `2,000,000`, `5,500,000`, `9,000,000` (+`3,500,000` thereafter; a mark crossed by the tower's own bonus does not immediately re-trigger), OR on starting **Kaiju Roar / Dueling Encore / Rooftop Headliner Jam / Monster Stadium Grand Finale**, OR on clearing **`J-A-M`** drops. Engine waits until no ball overlaps `opening`, blasts strobe pyrotechnics (`sfx_pyro_riser_rise.wav`), and steps sequentially through the painted growth frames (`pyro_hidden` -> `pyro_emerging` -> `pyro_up_idle` at constant `scale: 1.0`) over `0.48 s`!
- **Re-trigger While Up:** Resets the `35 s` hold timer back to `35.0 s` and preserves the current slam count.
- **Multiball Timer Pause:** Hold timer pauses during **Kaiju Roar**, **Dueling Encore**, **Rooftop Headliner Jam**, and **Monster Stadium Grand Finale** (not on single Add-A-Ball grants).
- **Active Scoring (UP) & Combo Stacking:** Ultra-hot stage-rebound power bumper (`reboundImpulse = 680`, squarely in `flip_right`'s aim cone!) paying **`800,000` pts per slam** (`sfx_pyro_riser_hit.wav`, flashing `pyro_up_hit`) + lighting instant `2X` Guitar & Crowd-Surf Ramp Combos for `12 s` (subsequent hits refresh the `12 s` timer rather than stacking multiplicatively). **6 slams** detonates an **`8,000,000` PYRO ROOFTOP EXPLOSION** and lowers flush (`sfx_pyro_riser_lower.wav`).
- **Ball Loss & Lamps:** If a ball drains while the tower is UP, the tower and its slam count carry over to the next ball. While UP, the tower's listed `lamps` (`lamp_wizard_encore`, `lamp_super_jackpot`, `lamp_lock_1..3`) pulse hazard-gold at `2.0 Hz` (< 3 Hz limit).

### 6 Stackable Concert Setlist Modes (Twin Vertical EQ Columns `lamp_mode_*`, started at `hole_soundboard_scoop`)
1. **Stage-Dive Frenzy (`lamp_mode_stage_dive`, 35 s):** `spinner_left_lightning`, `spinner_vinyl_record`, and `toy_vinyl_turntable` pay `95,000`/spin; 25 spins lights a `3,500,000` Stage-Dive Jackpot at `hole_soundboard_scoop`!
2. **Guitar Shred Solo (`lamp_mode_guitar_shred`, 35 s):** Alternating `ramp_guitar_fretboard` and `ramp_crowd_surf` escalates `900K -> 1.8M -> 3.0M -> 5.0M` (`char_blue_guitarist` leaps into encore shred!).
3. **Drum Solo Blitz (`lamp_mode_drum_solo`, 35 s):** All 4 Drum-Kit bumpers (`bumper_drum_snare`, `bumper_drum_tom_l`, `bumper_drum_cymbal`, `bumper_drum_tom_r`) surge to `175,000`/hit (`char_yellow_drummer` goes ballistic!); 16 hits awards `4,000,000` Drum Solo Finale!
4. **Vinyl Scratch Frenzy (`lamp_mode_vinyl_scratch`, 35 s):** `toy_vinyl_turntable` runs at `48 RPM`, tonearm swings out; every vinyl spin + `drop_rok_r..k` hit adds `+250K` to a live Scratch Hurry-Up collected at `hole_soundboard_scoop`!
5. **Amp Overload (`lamp_mode_amp_overload`, 35 s):** All 8 standup targets (`target_amp_a/m/p`, `target_solo_1..3`, `target_speaker_hi/sub`) blaze hazard-yellow; **any 6 total standup hits (repeated hits on the same target count!)** blows the stadium roof for `4,500,000`!
6. **Kaiju Roar Hurry-Up (`lamp_mode_kaiju_roar`, 30 s):** `J-A-M` drops pull down and Rex's jaw opens wide; countdown starts at `5,000,000` — shoot `hole_kaiju_mouth` to collect and boost `+2M` up to 3 times!

### 3 Tiered Multiballs
1. **KAIJU ROAR MULTIBALL (3-Ball Primary):** Clear `J-A-M` drops to open `toy_kaiju_singer` jaw and lock 3 balls inside `hole_kaiju_mouth` (`lamp_lock_1..3`). Launches 3-ball arena frenzy: all 5 radial fan shots blaze for **`1,800,000` Rock Jackpots** (`+500K` each); collecting **3 Rock Jackpots** (or spotting steps by completing the 3-Stage Solo Bank `target_solo_1..3`) lights **KAIJU SUPER JACKPOT (`6,000,000` x EQ Multiplier, `lamp_super_jackpot`)** right inside Rex Decibel's roaring mouth!
2. **DUELING ENCORE MULTIBALL (2-Ball / 3-Ball Add-A-Ball):** Complete 6 total wing-sweep ramps (`ramp_guitar_fretboard` + `ramp_crowd_surf`). Both ramps pay **`2,500,000` Encore Jackpots**, and sweeping `drop_rok_r..k` triggers a 1-time **Add-A-Ball**!
3. **ROOFTOP HEADLINER JAM (3-Ball Mini-Wizard):** Triggered after 3 Setlist Modes + 1 Multiball. `post_encore_save` rises for 20 s, `rising_pyro_riser` erupts automatically, both band monsters enter encore cheer animation, and every major shot awards **`3,500,000` Headliner Jackpots**!

### Wizard Mode: **MONSTER STADIUM GRAND FINALE** *(3-ball default; scales to 4-ball if cap expands)*
- **Qualification:** Play all 6 Setlist Modes + start both Kaiju Roar & Dueling Encore Multiball -> `lamp_wizard_encore` blazes hazard-gold above the twin vertical EQ meters. Shoot `hole_soundboard_scoop` or `hole_kaiju_mouth`!
- **Rules (60 s, 20 s Unlimited Ball Save):** Every fan arrow + the mid-left Rising Pyro Amp-Tower blazes gold for `3,000,000` Stadium Jackpots; every 3 Jackpots opens `hole_kaiju_mouth` for a **`15,000,000` MEGA ENCORE SUPER JACKPOT**!

### End-of-Ball Bonus, Kickback & Extra Balls
- **EQ Multiplier (`lamp_mult_2x`, `lamp_mult_4x`, `lamp_mult_6x`, `lamp_mult_8x`):** Completing `roll_stage_1..3`, completing `A-M-P`, or bashing `captive_guitar_pick` advances `2X -> 4X -> 6X -> 8X`.
- **Kickback (`kickback_amp_left`):** Lit on Ball 1 (`lamp_kickback_ready`) guarding `roll_left_outlane`, relit by completing `drop_rok_r..k`.
- **Ball Save & Save Post (`lamp_shoot_again`, `post_encore_save`):** 14 s ball save at ball start plus retractable center save post during Headliner Jam & Wizard Mode.
- **Extra Ball (`lamp_extra_ball`):** Lit at `hole_soundboard_scoop` on 2nd Multiball or 4th Setlist Mode (max 2 per game).

---

## 4. 120 Hz Presentation, Light Shows, Motion & Choreography (`layout.json`)

Every light, flasher wave, GI lighting cue, additive bloom, ball trail, camera shake, toy motion, floating score popup, HUD takeover, and sound cue is defined deterministically in `layout.json["presentation"]` and `layout.json["shows"]` (31 shows answering 100% of table hardware IDs and game events, targeting locked **120 Hz** within `< 8 ms/frame` GPU budget and enforcing seizure-safe **`<= 2.2 Hz`** large-area flashes plus a full **Reduce Motion** mode).

### Custom Track Extensions & Continuous 120 Hz Fields
- `easing`: Per-track continuous 120 Hz interpolation curve (`easeOutCubic`, `easeOutBack`, `easeInOutSine`, `easeInCubic`, `linear`) evaluated every frame for GI, lamp brightness/color, toy angles/RPM, popup scale/rise, and FX scale/alpha.
- `toy`: Continuous mechanical animation track targeting a toy ID or sub-layer (`toy_kaiju_singer.jaw`, `toy_vinyl_turntable`, `toy_vinyl_turntable.tonearm`) with keyframed `angle` (degrees) or `rpm` (continuous spin rate).
- `hud`: Live 2-line score-panel takeover track specifying `t`, `seconds`, `ballText`, `title`, `subtitle`, `tubePulseColor`, `tubePulseHz` (`<= 2.2 Hz`), `jewelPattern` (`chase`, `fast_chase`, `off`), and `marqueeHz`.
- `ballTrail`: Additive luminous ribbon behind active playfield balls specifying `t`, `seconds`, `color`, and `lengthSamples` (8–18 frames at 120 Hz).

### Finer Event Trigger Names Added for Voltage Fang Festival
- `lock:kaiju`: Fires whenever a ball locks inside `hole_kaiju_mouth` (triggers `ball_lock_kaiju`: stage blackout, crimson throat spotlight, jaw chomp, VUK cannon release).
- `multiball_start:kaiju_roar` / `multiball_start:encore`: Fires on Kaiju Roar or Dueling Encore Multiball launch (triggers `kaiju_roar_multiball_start`: blackout -> jaw slam -> full stadium detonation -> `music_multiball`).
- `multiball_start:wizard_encore` / `multiball_start:headliner_jam`: Fires on Rooftop Headliner Jam or Monster Stadium Grand Finale (triggers `wizard_encore_start`: `music_wizard`, center save post up, pyro tower eruption, dual radial starbursts).
- `jackpot:super`: Fires on Kaiju Super Jackpot (`6,000,000+`) or Mega Encore Super Jackpot (`15,000,000`) (triggers `jackpot_encore`: radial gold-blue burst, dual monster cheer, alternating stadium flashers).
- `bonus:pyro_super`: Fires on the 6th slam of `rising_pyro_riser` (triggers `pyro_riser_super_bonus`: `8,000,000` PYRO EXPLOSION radial detonation and retract).
- `tilt:warn_1` / `tilt:warn_2` / `nudge`: Fires on tactile nudges and tilt warnings (triggers `nudge_bump` and `tilt_warning` so warnings are visible and audible before Tilt).

### Base Points, Timers, Bonus Math, Lamp States, Messages & Audio Mix (Zero Code Defaults)
- All base point values (`layout.json["rules"]["points"]`), ball/multiball/post timers, drop-bank reset rules, tilt warning rules (2 warnings forgiven every 5 s, 3rd nudge tilts), character cheer rules (`1400 ms` hold on single hits/ramps; `1.8 Hz` `idle <-> encore_cheer` toggle during Multiball & Grand Finale — 100% consistent with `sheets.json`), end-of-ball bonus formula (`15K/ramp + 10K/mode shot + 5K/drop + 3K/standup + 2K/rollover + 1K/drum + 25K/lock + 50K/pyro slam` × EQ Multiplier `1X..8X`), lamp state machine (`layout.json["rules"]["lampStates"]`), and all 49 crisp 2-line messages (`layout.json["messages"]`) are authoritatively specified in `layout.json`.
- Relative audio loudness, stereo preservation, 24-voice priority (`4_system_tilt > 3_callout_fanfare > 2_mechanical_0ms > 1_spinner_rollover > 0_music`), crossfades (`0.50 s` music, `0.08 s` pause), and fanfare music ducking (`-3.0` to `-5.0 dB`) are authoritatively specified in `audio/audio.json["mix"]` and per-cue `gain`/`priority`/`duckMusicDb` fields.

### Show Priority Hierarchy & Reduce Motion Behavior
- **Priority Tiers:** `1` (`attract`, flipper micro-flashes) < `2` (drums, slingshot, standups, spinners, rollovers) < `3` (drop targets, captive pick, launch, nudge) < `4` (`combo_chain`) < `5` (`table_start`, `ramp_guitar_shred`, `ramp_crowd_surf`, `bonus_tally`) < `6` (`kickback_blast`, `soundboard_mode_start`, `pyro_riser_hit`, `pyro_riser_lower`, `drain_dive`) < `7` (`skill_shot`, `ball_lock_kaiju`, `mode_complete_encore`, `ball_save_rescue`) < `8` (`pyro_riser_rise`, `extra_ball_encore`, `tilt_warning`) < `9` (`jackpot_encore`, `pyro_riser_super_bonus`, `game_over_curtain`) < `10` (`kaiju_roar_multiball_start`, `wizard_encore_start`, `tilt_short_circuit`).
- **Reduce Motion:** Disables `shake` completely, converts rapid lamp/flasher toggles into smooth sine fades capped at `<= 1.5 Hz`, and replaces attract chases with a calm `0.45 Hz` concert-stage spotlight breath while preserving full gameplay feedback clarity.
