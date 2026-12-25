# Multiball Academy — Master Art, Layout, Audio, Menus, App Icon & 120 Hz Show Choreography Handoff (`art/new-tables`)

## Status Overview
- **Branch:** `art/new-tables` (all deliverables strictly inside `tools/art/tables/`, `tools/art/interface/`, and `tools/art/app_icon/`; high-resolution source masters and 30 fps motion render sequences live outside git).
- **Shared Policies & Announcer Identity:**
  - **120 Hz Show Arbitration & LED Status Board Policy (`tools/art/interface/show_overlap_policy.json` v2.6):** Playfield scoring popups disabled (`playfieldPopupsEnabled: false`); 100% of scoring, callouts, awards, timers, and modes live on the high-contrast obsidian-glass LED Status Board (`>= 12:1` title, `>= 10:1` subtitle), synced verbatim across all 3 tables & `tools/art/interface/ui.json` v5.8; `giBaseline` `0.38/0.36/0.40/0.46/0.52/0.58/0.08/0.22`; physical surface-reflectance `surfW` GI tint rule; complete persistent `baselineStatusDisplay` style/typography/transition spec (`arcade_cyan`, `#D6FCFF` / `#FFF4A6` / `#B8FF00`, `13.0/11.5 pt` wide, `11.0 pt` strip, `0.18 s` fade appear, `0.14 s` crossfade state change, immediate live tick, `0.16 s` leave, `0.08 s` Reduce Motion) + `shotArrowLitHaloDefaults` (`darkCollarPx: 2.5`, `#030714`, `0.78` opacity); actionable `stripBadge` (`<= 9` chars) + 50/50 2-phase portrait phone splits (`1.6–1.8 s`); `<= 2.0/s` large-area flash ceiling across every show and concurrent pair (`0 OVER 3/s`).
  - **Unified Global Voice Arbitration & Lifecycle Audio (`show_overlap_policy.json` v2.6 + `tools/art/tables/announcer_chain.py`):** Single `0..100` voice priority scale across all tables and menus using strict higher-priority interruption (`new.priority > current.priority`), `replaceCategory: "table_browse"` fast-swipe crossfade for table intros, staggered `onDrain` and `onNewGameStart` lifecycle audio sequencing, opt-in `preserve_tail_consonants` support in `announcer_chain.py`, and dual-host personas (**Conservatory Titan** + **Arena Hype Master**; `0` lines outside approved pitch band across all tables and menus).
  - **Cross-Table Uniqueness:** Outer wall overlap `12%–24%`, inner wall overlap `3%–13%`, **`0`** shared plunger/rising parameters, **`0 / 0 / 0`** show similarity collisions, and **`0`** short-sound collisions across all three tables and Shared Menus.

---

## 1. Apple Liquid Glass App Icon (`tools/art/app_icon/`) — v5 FINAL

- **Bundle & Store Asset:** Shared Apple Icon Composer bundle `AppIcon.icon/` (iOS 26 & macOS 12+, `supported-platforms: { "squares": "shared" }`) + full-bleed opaque `1024 x 1024` sRGB RGB `icon_store_1024.png` (Display-P3-to-sRGB color-converted from Apple's `Default` rendition, zero alpha channel, zero baked squircle rim).
- **Emblem:** Pure pinball multiball emblem — 3 mirror-polished liquid-chrome steel pinballs launching in a dynamic, generously spaced arc (staying cleanly separate down to `16 x 16` px) off twin sculpted electric-cyan & hot-magenta arcade flippers with brushed-gold pivots, backed by 3 luminous curved dissolving cyan/amber-gold/magenta comet trails (`glass: false`, `0.96` opacity Default/Dark, airy `0.34` opacity in Clear/Tinted monochrome so the 3 balls & 2 flippers stand out as 5 unmistakable glass pinball forms).
- **Verification:** Compiles cleanly for `iphoneos 26.0` and `macosx 12.0` (`0 FILE`, `0 KEY`, `0 LAYER`, `0 BACKGROUND`, `0 STEPS`, `0 CUT`, `0 BUILD`, `0 STORE`; intentional dissolving comet fade remark only); contrast `512/180/40/16 px`: Default `5.8/5.9/6.6/6.8`, Dark `6.4/6.5/7.2/7.4`, Clear Light `2.8/2.8/3.1/3.2`, Clear Dark `7.0/7.2/8.2/8.6`, Tinted Light `3.3/3.4/3.7/3.9`, Tinted Dark `1.8/1.8/1.8/1.9`. Full detail in `tools/art/app_icon/HANDOFF.md`.

---

## 2. Abyss Carnival (`tools/art/tables/abyss_carnival/`) — v6.7b Board/Shows & v9.3 Audio

### Summary & Verified Metrics
- **World & Structure:** `640 x 960` (`2:3`) Bioluminescent Deep-Sea Victorian Funfair (right-side plunger, `T-I-C-K` top lanes, `J-A-W` drop bank guarding the wide-open Anglerfish Maw ball lock, Sunken Ferris Wheel + diverter, Ticket Booth scoop, Hydro-Geyser VUK, Captive Prism Bio-Surge, center Rising Kraken Bell-Tower spire, upper-left combo flipper, raised translucent Abyss Drop & pink Tidal Coaster ramps + analytical C-infinity smooth twin-wire return rails, liquid-chrome steel pinball `export/ball.png`, pearl-free surrounds & backglass).
- **Layout, Real-Engine Physics & Path Verification (Saved 6.6 Lower Geometry Unchanged):**
  - `check_ball.py` (real engine): **`come to rest with the post up: 2 of 588 | caught on a held flipper: abyss 1018 of 1269 (141/141 through 1.2 s), coaster 1104 of 1269 (138/141 through 1.2 s)`** (`post_reef_save` at `[299, 844]`, main flippers `restAngleDeg: 27 / 153`, `activeAngleDeg: -30.0 / 210.0`, `kickback_left` speed `1350.0`).
  - `check_board.py` (2,000 real-engine balls + 121 plunges): **`median 9.7 s random, 22.2 s simple | plunges lost untouched 5 of 121 | resting at the raised post 6 of 570`** (`0` permanent traps).
  - `check_layout.py`: **`No problems found`** (`LAUNCH`, `KICKBACK -> flip_left`, `GUARDED` clean).
  - `check_rails.py`: **`ok`** — `29/29` to `flip_left` & `29/29` to `flip_right` (`0` rattles).
  - `check_paths.py`: **`rail_abyss_return: 2 u, rail_coaster_return: 2 u, ramp_tidal_coaster: 6 u, ramp_abyss_drop: 20 u; smooth or not: 0; 0 drawn beside path; walls: 0`**.
  - `check_painting.py`: **`74/74` sockets (`0` missing, `0` off-center)** on `background.png`; `check_pair.py`: **`0 of 74` sockets differ**; `check_holes.py`: **`0 off`**; `check_frames.py`: **`0 lines`**; `check_export.py`: **`0` `HIDDEN`, `0` `SIZE`** (only intentional transparent `spire_hidden`).
- **v6.7b Lighting, Shows, Rules & Moments:**
  - **Ringmaster Showdown Qualification & Jackpot Lighting:** Explicit `showdownQualificationRule` + moment `multiball:showdown_lit` (`showdown_lit` show, `howToPlay 5/5` instructs `SHOOT TICKET BOOTH`); `lamp_mystery_lit` explicitly flashes `2.0 Hz` gold both when Ringmaster Showdown is qualified AND throughout active Ringmaster Showdown for the `3,000,000` Ticket Booth Showtime Jackpot.
  - **Restored High-Energy Theatrical Peaks (Zero Whiteout):** Vivid full-table colored P8/P9 opening bursts (`wizard_finale_start 55.6%`, `combo_grand_midway 53.9%`, `jackpot_wizard_super 53.2%`, `jackpot_maw_super 52.8%`, `multiball_start_ferris 52.5%`, `kraken_super_bonus 50.5%` with separated `0.28 s` starburst + `0.24 s` radial wave so every flasher clears well under `0.40 s`, `multiball_start_maw 42.2%` & `multiball_start_showdown 42.0%` brightly positive above idle on average, `wizard_victory_laps 44.7%`), plus cool UV/aqua cool-down sweeps on `multiball_end` (`28.9%`) and `voltage_end` (`27.5%`).
  - **Phone Directional Clarity & Readable Status (`<= 14` Chars Wide / `<= 9` Chars Strip):** Two-phase phone splits + direct shot badges (`-> BOOTH!`, `-> MAW!`) on `mystery_lit`, `mode_ready_beacon`, `bank_ride_complete`, `lock_1_captured`, `lock_2_captured`, and all actionable directional cues; unambiguous hit-count wording (`"KRAKEN TOWER!" / "BASH {left} HITS"`, strip `"{left} HITS!"`, `tower_rise` `"6 HITS!"` / `"BASH 6 HITS!"`, reserving `"X"` strictly for multipliers); crystal-clear `"BALL{ball} {bonus_x}X"` phone idle readout and every wide `baselineStatusDisplay` line strictly `<= 14` chars (`widePanelReadoutMaxChars: 14`), plus full typography/color/transition style spec & `shotArrowLitHalo` dark collar `#030714 @ 0.78`; explicit `group:locks` & `group:ferris_pods` behavior in `multiballLampFocusRule`; `howToPlay` Page `1/5` includes touch controls (`text`) + keyboard-clean `textDesktop`; `attract` loops silently on Game Over while `sfx_attract_chime` plays on `table_start`.
  - `check_light_levels.py`: **`8.0:1` unlit -> `8.7:1` normal (`0.40`) -> `8.9:1` multiball (`0.52`) -> `9.6:1` full (`1.00`)**.
  - `check_flash.py`: **`123 shows and pairs, 0 OVER three flashes a second`** (max `2.0/s`, `0.0` red).
  - `check_shows.py`: **`123 shows, 0 points`** | `check_moments.py`: **`123 shows, 99 moments, 0 lines {}`**.
- **Audio Suite (`audio/`, v9.3):** **134 active 48 kHz 16-bit stereo WAVs (`35.3 MB < 40 MB`)** — beat-locked `135/150/163 BPM` Victorian brass & calliope loops, `4` seamless rolling loops, `107` multi-take SFX across `41` events (`sfx_attract_chime` triggered on `start`), `20` unified dual-host announcer WAVs; `check_voice.py` = **`0`**, `check_sounds.py` = **`0` defects**.

---

## 3. Molten Sugar Kingdom (`tools/art/tables/molten_sugar_kingdom/`) — v3.7c Board/Rules/Shows & v3.9 Audio

### Summary & Verified Metrics
- **World & Structure:** `720 x 960` (`3:4`) Stepped Hammered-Copper Volcanic Candy Foundry — **left-side plunger**, **zero slingshots**, **4 staggered asymmetric golden-crown flippers** (turquoise-mint `flip_left`, high-contrast royal-violet/obsidian-rimmed `flip_mid_right` across BOTH unlit & lit frames popping cleanly over the orange lava river, lemon-gold `flip_left_wing`, berry-pink `flip_right`), lower-right giant candy kicker + `F-U-D` Caramel Dam bank, octagonal King Caramel basalt island with 3 radial armor standups, upper-center **Octagonal Twin-Leaf Cast-Iron Blast Door & Hold-the-Anvil Temper Forge (`rising_lava_anvil`)**, vertical Boiler Heat thermometer spine, raised pink Licorice Spiral & amber Cauldron Jump ramps + slim caramel cross-wireform, molten-gold & ruby-orange title/backglass crest.
- **v3.7c Complete Ruleset & Scoring:** Complete `rules.points` for every hittable/crossable switch & `rules.endOfBallBonus` (`2.5M` base cap × `1X..12X` = `30M`, `0` on tilt), `extraBallReservePoints: 4,500,000`, unified **`half-turns`** spinner unit (`10` half-turns/H-O-T letter; Citrus Candy `20` half-turns at `5%` & `35,000`/half-turn), exact `2M–28M` single-batch pour math (`base [2M..3.5M] × [heat+temper-1 1X..8X]` + Pot, up to `60M` + Pot on Royal Blends with `blendBase = sumOfReadyBatchBases` counting as `blendCount` Royal Batches), new-ball Anvil auto re-raise when any Ready batch or `100%` Thermometer carries over (drain resets fire ONLY on final ball drain `ballsInPlay == 0`; Anvil lowers when Finale ends), complete `savedGameStatePolicy` & `savedGameStateFields` preserving ALL 7 end-of-ball bonus counters, all `B-A-K-E`/`F-U-D`/`H-O-T`/Caldera/corridor/Sugar Chain mid-ball states, and cumulative Extra Ball counters (`totalBatchesPouredThisGame`, `shatterMultiballsStartedThisGame`, `extraBallsEarnedThisGame`, `extraBallsQueued`, `extraBallLit`), 1:1 display-vs-payout sync (`{total_x}`, flat `40M` Cataclysm ramps + `1X..4X` switch frenzy, up to `40M` Volcano JP, `3.6M` flat Core JP), dedicated whistling copper pressure-kettle `sfx_boilover_warn` on `batch_boilover_warn` (completely distinct from `sfx_tilt_warn` & `sfx_foundry_scoop`), diversified Priority 7+ peak color palettes (Boss Hit vs Candy Cataclysm `MAE 36.1`, Cataclysm vs Ramp `MAE 28.0`), and lit shot arrows preserved via `DECO_NO_ARROWS`.
- **Layout, Real-Engine Physics & Verification (Saved 3.6 Board Unchanged):**
  - `check_board.py`: **`stuck 0 of 2000 | median 8.6 s random, 23.9 s simple | hopping under taps 0 of 160 | plunges lost untouched 1 of 121 | resting at the raised post 6 of 570`** | `check_layout.py`: **`No problems found`** | `check_rails.py`: **`ok`** | `check_paths.py`: **`0`** | `check_painting.py`: **`77/77` `0/0`** unlit & lit | `check_pair.py`: **`0/77` (`0.3%`)** | `check_holes.py`: **`0 off`** | `check_frames.py`: **`0`** | `check_export.py`: **`0` real problems**.
  - `check_light_levels.py`: **`7.6:1 -> 9.0:1 -> 9.5:1 -> 11.5:1`** | `check_flash.py`: **`0 OVER 3/s`** | `check_shows.py`: **`82/0`** | `check_moments.py`: **`82/64/0`**.
- **Audio Suite (`audio/`, v3.9):** **132 active 48 kHz 16-bit stereo WAVs (`36.8 MB < 40 MB`)** — beat-locked `132/152/160 BPM` loops, `3` rolling loops, `36` SFX families (incl. dedicated `sfx_boilover_warn_01..02.wav` kettle pressure-valve boil-over alert + synced cast-iron blast door descriptions), `18` unique unified dual-host announcer WAVs (existing 14-entry voice roster intentionally preserved without extra Anvil/Cataclysm voice clips); `check_voice.py` = **`0`**, `check_sounds.py` = **`0` across all 21 checks**.

---

## 4. Voltage Fang Festival (`tools/art/tables/neon_monster_jam/`) — v4.2 Board/Art/Shows & v4.2b Audio

### Summary & Verified Metrics
- **World & Structure:** `576 x 980` Floating 3D Brushed-Chrome & Gunmetal **Flying-V Electric-Guitar** Rooftop Kaiju Rock Concert (transparent RGBA exterior over canonical 4-bandmate rooftop surrounds across ALL 4 device formats — `export/surround_iphone.png`, `export/surround_ipad.png`, `export/surround_ipad_landscape.png`, and `export/surround_mac.png` all featuring Rex Decibel, Fuzz the magenta bassist with yellow headphones, Riff, and Sparks; zero-text glowing amber vacuum-tube amp cutaway; short inboard Amp-Cannon plunger chute; 3 pitch-black steel-collar saucer holes; upright wide-open Kaiju jaw vortex mouth; spinning vinyl turntable with unified `pivot [460,188], offset [0,0], pivotNorm [0.78,0.22]` tonearm; 10 dedicated color-coded target sheets — gold `A/M/P` with opened `target_amp_a [129.5,254.0] 20.0 deg`, distinct numbered electric-cyan `standup_solo_1..3` (`1/2/3`), magenta speakers, upright `R/O/K` drops + speaker-grille stencils clear of `rail_truss_left`; widened `40 u` Crowd-Surf ramp; mid-left **One-Shot Rising Pyro Detonator**; asymmetric `+10.9°` angled rock marquee `title.png`).
- **v4.2 Complete Ruleset & Blazing Multi-Palette Shows:** Accessible Fuzz Bassist recruitment (`A-M-P` OR 4 total `A-M-P` hits OR 2 Crowd-Surf Ramps), complete edge-case policies (`lastBallEncoreChant.featureInteractionsDuringEncore` standalone 1-ball closing sprint with lit Extra Ball paying `+3.5M` Encore Reserve; `thirdBandmateDuringFinale` pausing recruitment during Finale; `fullBandQueuedOnTilt` resetting cleanly without soft-lock; `afterFinale45sMultiBall` holding new multiballs/Finales until `liveBalls == 1`; `spotlightEscalationMode: per_spotlight_hit` `6M->10M->16M->25M`; `speakerPairOrder: score_before_rotate`), complete 27-field `rules.saveAndResume.savedFields` synced 1:1 with `design.md` (incl. `fullBandQueued`, `spotlightStation`, `ampStrobeRemainingSec`, partial bank/mouth/drum counts, and `endOfBallBonusCounts`), strict monotonic scoring (`1.4M` max bank < `3.0M` flat 5-way combo < `5M/6.5M/8M/10M` flat Band Solos < `20M+` Band Jam Super < `25M` Finale cap), active-station-only `3X` Spotlight lifecycle + Station 4 Kaiju/Vinyl diverter alignment, explicit `ampStrobe2x` + live countdowns, separate Extra Ball vs Backstage Rider lamps, dual-mode `group:stage_lights` spec, `PYRO DETONATION` synced to `vo_pyro_detonation`, 7 distinct flagship concert palettes (`63.5%` Solar Gold Full Band, `60.3%` Crimson+Gold Finale Max, `57.9%` Neon Lime Hype Duel, `55.9%` Orange Pyro Detonation, `52.9%` Hot Magenta Band Super, `51.4%` UV Encore Finale, `47.0%` Cyan Encore Chant; all 4 Band Solos blazing `49.1%–56.7%` [Vocal Solo `52.9%`] cleanly above Kickback `33.1%` & Groove `25.2%`), and dedicated stinger routing (`sfx_skill_shot`, `sfx_band_recruit`, `sfx_bonus_tally` incl. `standing_ovation`, `sfx_pyro_riser_hit`, reserving `sfx_jackpot` strictly for Jackpots/Supers).
- **Layout, Real-Engine Physics & Verification:**
  - `check_board.py`: **`stuck 0 of 2000 | median 7.3 s random, 20.6 s simple | hopping 0 of 80 | plunges lost untouched 1 of 121 | resting at the raised post 6 of 570`** (`63/63` safe feeds on all 3 holes, `242/243` safe kickback, `68/68` both ramps, `target_amp_a > 563` hits / 2,000 balls).
  - `check_shots.py`: **`22 shots | never reached directly: none`** (`target_amp_a` direct from both flippers + `50 ms` right later / `42 ms` left later; `target_amp_m 33/75 ms`, `target_amp_p 208 ms`).
  - `check_layout.py`: **`No problems found`** (`0 FAST`) | `check_rails.py`: **`ok`** (`29/29` both) | `check_paths.py`: **`0`** | `check_holes.py`: **`0 off; 0% lines`** | `check_painting.py`: **`63/63` `0/0`** unlit & lit | `check_frames.py`: **`0`** | `check_shows.py`: **`104/0`** | `check_moments.py`: **`104/64/0`** | `check_flash.py`: **`0 OVER 3/s`**.
- **Audio Suite (`audio/`, v4.2b Build-The-Monster-Band Synced Multi-Stem):** **157 active 48 kHz 16-bit WAVs (`34.01 MB < 40 MB`)** — exact engine bus gains (`musicGain 0.58 / sfxGain 0.80 / voiceGain 0.90`), **4 sample-locked MONO stems** (`music_stem_drums/bass/guitar/lead.wav`, `622,703` samples @ `148.0 BPM`, `0.0000` seam, reclaimed kick sub-body `61.0% < 100 Hz`, phase-vocoder harmony-locked lead), matched hard snares, single-hit targets, `3` single-file seamless rolling loops, `3` new stingers (`sfx_skill_shot`, `sfx_band_recruit` with `-6.4 dB` vocal pocket giving `+6.5 to +8.4 dB` deep voice clarity, `sfx_bonus_tally`), vocal-pocketed `sfx_game_over` (`+9.7 dB` lead) & `sfx_jackpot` (`+5.3–7.8 dB` lead), and `31` crisp-consonant dual-host announcer WAVs (`preserve_tail_consonants=True`, `vo_pyro_detonation`, fixed `vo_soundcheck 83 > vo_bass_drop 82` & `vo_amp_strobe 84`); `check_voice.py` = **`0`**, `check_sounds.py` = **`0` across all 21 checks**. Full detail in `tools/art/tables/neon_monster_jam/HANDOFF_NEON.md`.

---

## 5. Shared Menus & Interface (`tools/art/interface/`) — v5.8 UI & v3.5 Audio

- **Unified Main Carousel, Solo 1-Table Hero Mode & Launch Screens (`ui.json` v5.8, `menu_builder.py`, `menu_motion.py`):**
  - **Flight Academy Archived (Files Untouched):** Default build ships with **Abyss Carnival** first (1-table solo hero mode -> 2-table -> 3-table modular expansion); all Flight Academy files remain untouched in place (`enabledInDefaultBuild: false, archivedForSpecialEdition: true`).
  - **Solo `N = 1` & Modular `N = 1..12+` Main Page:** Solo hero card (`1.16x` portrait / `1.14x` landscape) with clean `"VERSION 2.1.0"` footer and Abyss Carnival previews across iPhone & iPad both orientations; seamless expansion to `N = 2..12+` with swipe drag (`carouselGesture`), interactive side cards, saved-game peek badges, and fast-swipe `replaceCategory: "table_browse"` voice crossfade.
  - **Plain About Credits, Deterministic Error Handling & Lower-Zone Touch Guide:** Plain About credit (`INTERNET SPACEJUNK\nRYAN MERCK`; Licences copyright unchanged), deterministic `tableLoadErrorPolicy.centeredTableAfterError: "keep_attempted_table_centered_with_play_reenabled"` (`4.5 s` inline banner for `N = 1` and `N >= 2`), consolidated single `MAIN MENU` button on Pause & Game Over, always-visible 2-line Mac `howto_desktop_keys_bar` covering `F1/F2/F4/M/N/T` (omitting `T` when `N = 1`), lower-zone `touch_guide` overlays matching real gameplay flipper touch zones 1:1 (`LEFT FLIPPER:\nHOLD BOTTOM LEFT` / `RIGHT FLIPPER:\nHOLD BOTTOM RIGHT`), and safe-scaled `launch_screen_landscape.png` clearing upright 11-inch iPad crop.
  - **Verification:** `check_main_page.py` = **`0`**, `check_menus.py --all` = **`0`** (12 devices, 20 screens), `check_menu_rules.py` = **`0`** for 1-, 2-, and 3-table builds. Full detail in `tools/art/interface/HANDOFF.md`.
- **Audio Suite (`audio/`, v3.5):** **65 active 48 kHz 16-bit stereo WAVs (`21.7 MB`)** — beat-locked `110/120 BPM` conservatory loops, `24` UI SFX families, `11` dual-host announcer WAVs; `check_voice.py` = **`0`**, `check_sounds.py` = **`0`**.

---

## 6. Rebuild Commands
```bash
# App Icon (pass external masters dir via --masters-dir)
python tools/art/app_icon/build_app_icon.py --masters-dir <app-icon-masters-dir>

# Tables (pass external masters dir via --masters-dir)
python tools/art/tables/abyss_carnival/make_layout_guide.py
python tools/art/tables/abyss_carnival/build_export.py --masters <masters-dir>
python tools/art/tables/abyss_carnival/build_gameplay_previews.py
python tools/art/tables/abyss_carnival/make_audio.py --raw-dir <raw-dir> --announcer-dir <announcer-dir>

python tools/art/tables/molten_sugar_kingdom/make_layout_guide.py
python tools/art/tables/molten_sugar_kingdom/build_export.py --masters-dir <masters-dir>
python tools/art/tables/molten_sugar_kingdom/build_gameplay_previews.py --masters-dir <masters-dir>
python tools/art/tables/molten_sugar_kingdom/make_audio.py --raw-dir <raw-dir> --announcer-dir <announcer-dir>

python tools/art/tables/neon_monster_jam/make_layout_guide.py
python tools/art/tables/neon_monster_jam/build_export.py --masters-dir <masters-dir>
python tools/art/tables/neon_monster_jam/build_ui_neon.py --masters-dir <masters-dir>
python tools/art/tables/neon_monster_jam/make_audio.py --raw-dir <raw-dir> --announcer-dir <announcer-dir>

# Shared Menus & Interface
python tools/art/interface/build_interface.py --masters-dir <masters-dir>
python tools/art/interface/menu_builder.py --masters-dir <masters-dir>
python tools/art/interface/make_menu_audio.py --raw-dir <raw-dir> --announcer-dir <announcer-dir>

# Shared 30 FPS Show Renderer (writes outside git to --out-root)
python tools/art/tables/render_shows.py --table tools/art/tables/abyss_carnival --out-root <motion-dir> --fps 30
python tools/art/tables/render_shows.py --table tools/art/tables/molten_sugar_kingdom --out-root <motion-dir> --fps 30
python tools/art/tables/render_shows.py --table tools/art/tables/neon_monster_jam --out-root <motion-dir> --fps 30
```
