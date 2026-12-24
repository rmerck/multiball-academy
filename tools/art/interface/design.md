# Multiball Academy — Unified Sculpted Menus, Flight Academy HUD & 120 Hz Motion Choreography Design (v5.1)

## 1. Visual Direction: Grand Neon Arcade Conservatory

Every visual and interactive screen outside the pack playfields — plus the full sculpted HUD for **Flight Academy** — shares one cohesive **Art Deco Brass, Brushed Gunmetal/Titanium, Faceted Sapphire, and Luminous Neon** hardware identity, authored via `gemini-nano-banana-3` (`thinkingLevel=HIGH`, native 8-bit transparent RGBA) with matching bespoke audio (`lyria-4` music + 48 kHz stereo conservatory SFX):

- **Unmistakably Interactive Controls (`normal`, `focused`, `pressed`, `disabled`, plus `confirm` / `confirm_focused` & `on`/`off`):** Every button, toggle switch, tab, icon key, and initials slot is a clean, uncluttered physical arcade control with **zero pearls or bead ornaments**, a wide dark backlit glass cap (`66%` flat label bay) so dynamic labels stay bold and centered, and an unmistakable **warm-gold outer focus halo + sculpted corner focus brackets** for Mac/Linux keyboard navigation.
- **Bright Reflective Mirror-Chrome Pinballs:** Every menu pinball sprite (`export/anim_pinball_spin.png` — 4-frame specular rotation sheet, mean luminance `148.6/255`, `1.7%` dark pixels) gleams like mirror-polished stainless steel reflecting the conservatory hall.
- **100% Original Wing-Free Crests & Medallions:** Every panel crest and rank medallion (`export/rank_medals.png` — 8 crests from `ROOKIE`..`CHANCELLOR` + Grand Champion Trophy; `export/flight_academy/hud_panel.png` sapphire prism crest) uses original faceted crystals, geometric Art Deco chevrons, and arcade pinball flippers — zero aviator wings badges, zero military insignias, zero trefoils, zero bullseyes.
- **Pearl-Free Spacious Console Cabinets:** Dedicated portrait (`export/panel_console_tall.png`), landscape (`export/panel_console_wide.png`), and compact modal (`export/dialog_frame.png`) cabinets provide calm midnight-indigo matte-glass interiors (`#070B1E`) clear of neon bezel glare so long rules and legal notices stay razor-readable even on iPhone SE (`375 x 667 pt`).
- **Dual Complete ASCII 32–95 Lettering (`export/glyphs_metrics.json`):**
  - `score_gold` (`export/glyphs_score.png`): Riveted steel & warm-gold neon numerals `0–9 , : + X`.
  - `arcade_cyan` (`export/glyphs_arcade.png`): Complete sculpted chrome-and-cyan display font (ASCII 32–95) for headings, buttons, table titles, and initials.
  - `body_ice` (`export/glyphs_body.png`): 4K-mastered high-legibility geometric console body font (ASCII 32–95) keeping capitals `>= 7.7 pt` across all 12 devices (including iPhone SE `375 x 667`) for tabs, ranks, How To Play paragraphs, Privacy Policy, and Legal Licences. Zero third-party font files required.

---

## 2. Complete Screen & Flow Architecture (`ui.json` → `menuScreens` — 20 Screens × 12 Devices)

All 20 menu screens and states unify Classic (**Flight Academy**) and Pack Tables (**Abyss Carnival**, **Molten Sugar Kingdom**, **Voltage Fang Festival**) into one seamless experience with full **Touch, Mouse, Keyboard, and VoiceOver** parity (`0 place(s) found` in `check_menus.py`):

| Screen Key in `ui.json` | Purpose & States Covered | Key Controls & Behavior |
|---|---|---|
| `title` / `title_continue` | Launch & main hub (fresh state vs saved-game `CONTINUE` with saved table & ball readout) | Logo + sheen + intro pinball trail, rotating marquee ticker, featured table card (`FLIGHT ACADEMY` default / last played), `CONTINUE` (when save exists), `PLAY` (with explicit active table sub-label matching the card!), `TABLES`, `HIGH SCORES`, `HOW TO PLAY`, `SETTINGS`, `ABOUT`, footer (`VERSION 2.0.0` / desktop shortcuts). |
| `table_select` / `table_select_error` | First-class 4-table showcase + `<TITLE> COULD NOT BE LOADED` inline error toast | 3-card wide stage on landscape/desktop (`>= 880 pt`) and focused hero card on portrait, flanked by `<` / `>` icon keys, 4 jewel pagination pips, tagline + best score bar (or `"{tagline}  -  NO HIGH SCORE YET"` when unplayed), `PLAY TABLE`, `HIGH SCORES`, `BACK`. Abyss Carnival aligns its title inside its upper nameplate arch. Full keyboard/mouse/touch/VoiceOver support. |
| `high_scores` | Unified Top-5 High Scores per table | 4 table selector tabs (`FLIGHT`, `ABYSS`, `MOLTEN`, `FANG`), wing-free Art Deco Crystal & Flipper Rank Medallions, `#1`–`#5`, 3 initials (`---` if empty), comma-formatted gold score, rank title (2-line stacked on narrow phones so capitals stay `>= 8.5 pt`), empty state (`NO GAMES FINISHED YET`), `BACK`. |
| `how_to_play` | 6-page interactive guide (`CONTROLS`, `THE SHOTS`, `SORTIES AND RANK`, `MULTIBALL`, `BONUS AND SAVES`, `WINGS AND AIR SHOW`) | Separate touch & keyboard copy on page 1 (unified keys: `UP` = Bump, `ESC/P/F3` = Pause/Resume), `n / 6` subtitle + 6 jewel pips, spacious `body_ice` paragraph bay (`>= 11.5 pt` on iPhone SE), `<` / `>` with `disabled` end states, `SHOW TOUCH GUIDE` on touch page 1, `BACK`. |
| `touch_guide` | Touch-only interactive playfield overlay (first game & replayable from How To Play) | Sculpted cyan left-flipper & magenta right-flipper translucent neon zone frames, brass callout plaques (`TOUCH CONTROLS`, `LEFT FLIPPER: HOLD LEFT HALF`, `RIGHT FLIPPER: HOLD RIGHT HALF`, `LAUNCH: HOLD TO PULL, RELEASE TO SHOOT`, `NUDGE` x2, `PAUSE AND MENU`), `TAP ANYWHERE TO PLAY` / `TAP ANYWHERE TO GO BACK`. |
| `settings` | Unified audio, iPhone-only haptics, and score-reset console | Tactile ON/OFF rocker switches (`SOUND`, `MUSIC`; `HAPTICS` & `TEST HAPTICS` strictly on **iPhone only**, omitted on all iPads & Desktop!), `VOLUME` (`-` disabled at 0, 10-lamp cyan/gold VU bar, `VOL n`, `+` disabled at 10; plays `sfx_volume_step.wav`; VoiceOver announces live volume), `RESET ALL SCORES` (`resetScope: "all_tables_on_device"`) → blazing orange 2-step confirmation (`TAP AGAIN TO RESET` / `PRESS AGAIN TO RESET`), `BACK`. |
| `pause_menu` | Unified Pause Console for Touch & Desktop across all 4 tables | `PAUSED` + active table & ball readout, `RESUME`, quick `SOUND` & `MUSIC` toggles, `NEW GAME` (2-step armed confirm), `HOW TO PLAY`, `SETTINGS`, `SCORES & ABOUT`, `TABLES` (`LEAVE TABLE?` 2-step confirm), `MAIN MENU` (`CONFIRM EXIT` 2-step confirm). Tap outside or press `ESC`, `P`, or `F3` to resume consistently. |
| `pause_interrupted` | Calm interruption pause (background, focus loss, Duo fold/unfold, resumed save) | Centered modal plaque: `PAUSED` + `TAP ANYWHERE TO RESUME` (touch, VoiceOver `"PAUSED. TAP ANYWHERE TO RESUME."`) / `CLICK WINDOW OR PRESS ESC, P OR F3 TO RESUME` (desktop, auto-resumes on focus return). Zero accidental quit buttons. |
| `about_scores` / `about_info` / `about_licences` | 3-tab About & Legal overlay (opens on `SCORES`) | `SCORES` (displays active table name header + inline Top 5 + `"NO GAMES FINISHED YET"` empty state); `ABOUT` (`VERSION`, `BUILD`, credit, `YOUR PRIVACY` pledge, clickable `PRIVACY POLICY` button on all platforms with VoiceOver `"PRIVACY POLICY. OPENS IN THE BROWSER."` PLUS canonical privacy URL `https://github.com/rmerck/multiball-academy/blob/main/docs/PRIVACY.md` printed on Mac/Linux); `LICENCES` (game automatically paginates full verbatim `src/platform/Notices.hpp` across `N` pages in `body_ice`, wrapping long URLs cleanly at `/` boundaries, with `PAGE n OF m` and `<`/`>` disabled end states); `CLOSE`. |
| `initials` | New High Score Initials Entry (top 5 on any table) | `NEW HIGH SCORE!` + gold score + trophy-in-starburst cleanly below score (zero text overlap!), 3 sleek mechanical letter slots (`A`–`Z`), `^` UP & `v` DOWN icon keys per slot + full keyboard typing (`A–Z`, Arrows, Backspace, Enter, Esc), `OK` confirm, 0.7s input guard, full VoiceOver labels. |
| `game_over` / `game_over_pack` | Honest dedicated Game Over console (Flight Academy WITH rank + rank-free variant for the 3 new tables!) | `GAME OVER`, table name, gold final score; `game_over` (Flight Academy) shows rank title + sculpted Rank Medallion, while `game_over_pack` (Abyss Carnival, Molten Sugar Kingdom, Voltage Fang Festival) shows `NEW BEST SCORE!` / `BEST n` with Grand Champion Trophy on new best and **no pilot rank**. Starburst & medal center cleanly with `>= 10 pt` clear gap above `PLAY AGAIN`. Unambiguous `PLAY AGAIN`, `HIGH SCORES`, `TABLES`, `MAIN MENU`, 0.8s–1.0s input guard. |
| `dialog_confirm` / `dialog_error` / `dialog_loading` / `toast_banner` | Reusable modals, loading spinner, and top safe-area toasts | `dialog_confirm` (`CANCEL` + armed `CONFIRM`), `dialog_error` (`COULD NOT LOAD TABLE` / `SAVED GAME UNAVAILABLE` + `OK`), `dialog_loading` (bright rotating chrome pinball spinner + table title), `toast_banner` (2.8s top safe-area pill). |

---

## 3. Flight Academy Sculpted Gameplay HUD & Active-Play `BUMP` Control (`tableSkins.flight_academy`)

Flight Academy ships its own complete sculpted aerospace-cockpit HUD skin (`export/flight_academy/`) matching all 12 maximized-playfield layouts in `ui.json`, covering 100% of Section 11 of `today_screens.md`:

- **Assets (`export/flight_academy/`):** `hud_strip.png` (`1920x244`, slim radar-cyan & afterburner-amber scoreboard visor), `hud_panel.png` (`1040x1953`, wing-free sapphire crystal prism crest + 4 clean matte instrument bays + 6 built-in sortie lamp sockets + lower steel legend/control plate), `hud_deck.png`, `surround_portrait.png`, `surround_landscape.png`, and pixel-locked `normal`/`pressed` pairs for `flip_left`, `flip_right`, `launch`, **`bump`**, `nudge_left`, `nudge_right`, and `pause`.
- **Full Telemetry Bays (`panelBaysNorm`, `sortieLampCentersNorm`, & `stripBaysNorm`):** Score (`999,999,999,999`), `BALL n OF 3`, `EXTRA BALL` / `+n`, `2X`/`3X`, `SAVE`, `WING`, `KICKBACK`, combo `>`..`>>>>>`, `RANK` (10 chars) + 7 rank pips, Sortie Name (23 chars / `NO SORTIE`) + Clock (`0–99`), Goal Line (26 chars) + `made/total`, 6 Sortie Lamps centered dead-on inside the 6 painted brass sockets (`x = [339, 411, 484, 556, 628, 700] / 1040`, `y = 1402 / 1898` in `hud_panel.png`), 3 `LOCK` icons, `BOOST` meter, `JACKPOT`/`SUPER JACKPOT`, 29-char message window, `HIGH SCORE n` / `NEW HIGH SCORE`, and unified desktop key legend.
- **Active-Play `BUMP` (Nudge Up from Below):** During active ball play (once the ball exits the plunger lane), the center button transitions smoothly from `ctrl_launch_{normal,pressed}.png` (jet icon) to `ctrl_bump_{normal,pressed}.png` (pixel-locked circular dome with upward double chevrons `^^`; also exported at `export/ctrl_bump_{normal,pressed}.png` as a shared fallback for all tables!). On keyboard, `Up` triggers `BUMP`.

---

## 4. Unified Keyboard Map (`menuKeyboardMap`)

- **Menus:** Arrow keys / `Tab` navigate; `Enter` / `Space` activate; **`ESC` and `BACKSPACE` both go back / close** on every menu subpage and dialog; shortcuts `F1` About, `F2` Play, `F4` Fullscreen, `M` Sound, `N` Music, `T` Tables.
- **Gameplay & Pause:** `Z`/`LeftShift` Left Flip, `/`/`RightShift` Right Flip, `Space` Launch, `X` Nudge Left, `.` Nudge Right, **`Up` Bump (Nudge Up)**, **`ESC`, `P`, or `F3` pause AND resume** consistently (leaving from Pause uses Arrow keys + Enter with 2-step confirmation — never conflicting with `ESC` resume!).

---

## 5. Four-Table Swappable Card Art Specification (`tableCatalog` & `tableThemes`)

Table Select supports **Flight Academy**, **Abyss Carnival**, **Molten Sugar Kingdom**, and **Voltage Fang Festival** (internal folder/ID `neon_monster_jam`; always writing the full name `Molten Sugar Kingdom` and `Voltage Fang Festival` in every player-facing menu and picture!):

- **Required Swappable Art Size:** **`1024 x 768 px` (4:3 landscape)**, 8-bit stripped PNG (RGB or RGBA), max edge `<= 4096 px`, `< 16 MB`, `aspect_fill_center_crop` inside `export/table_card_frame.png` window `[0.160, 0.280, 0.680, 0.560]`.
- **Shipped Cards:** `flight_academy` (`export/table_art_flight_academy.png`, `1024x768`, `hasBakedBackglassTitle: false`), `abyss_carnival` (`../tables/abyss_carnival/export/backglass.png`), `molten_sugar_kingdom` (`../tables/molten_sugar_kingdom/export/backglass.png`), and `neon_monster_jam` (**Voltage Fang Festival**, `export/table_art_voltage_fang.png`, `1024x768` with `"VOLTAGE FANG FESTIVAL"` stamped cleanly inside the steel concert-truss marquee plaque via `arcade_cyan`).
- **Per-Table Theme Palettes (`tableThemes`):** Defines exact primary, secondary, accent, ambient conservatory glow wash, marquee bulb chase pair, and HUD rim pulse RGB values for every table.

---

## 6. 120 Hz Soup-to-Nuts Motion, Lighting, VFX & HUD Choreography (`motion`, `shows`, `menuAnimations`, `menuTransitions`)

**120 Hz Smoothness & Seizure Safety:** Every animated property (`x`, `y`, `scale`, `angle`, `alpha`, `brightness`, `color`) is evaluated continuously per frame at **120 Hz (`8.33 ms` budget)** using explicit parametric easing curves (`linear`, `easeOutCubic`, `easeInCubic`, `easeInOutCubic`, `easeOutQuart`, `easeOutExpo`, `easeInOutSine`, `easeOutBack`, `springCrisp`, `springPlayful`) documented in `ui.json["motion"]["easingCurves"]`. Nothing flashes or steps faster than **2.2 Hz** (strictly below `3.0 Hz`), multi-frame bulb lights crossfade smoothly between frames at 120 Hz, and full-screen overlays stay lean (max 1 midnight veil + 1 localized radial additive `fx_bloom_orb`). Every sequence defines a calm **Reduce Motion** mode.

- **Additive VFX Sprite Sheet (`export/menu_fx.png`, 2×3 × `256 x 256 px`):** `fx_comet_trail`, `fx_spark_burst`, `fx_confetti_spritz`, `fx_glint_flare`, `fx_neon_ring`, and `fx_bloom_orb`.
- **1. Title Intro (`title_intro`, 3.0 s) & Ambient Loop (`title_ambient`, 6.0 s loop):** Backdrop settle (`0.00–0.40s`), logo drop & spring (`0.14–0.72s`), `title_intro_trail` mirror-chrome pinball + gold-cyan comet Bezier arc (`0.30–0.92s`) with impact sparks & glint (`0.62s`), diagonal logo sheen sweep (`0.56–1.36s`), marquee + featured card spring (`0.68–1.24s`), staggered 6-button spring-in (`65 ms` cadence), rolling seamlessly into `2.0 Hz` perimeter marquee bulb chase, `0.33 Hz` neon breath aura, and gentle drifting sparkle motes.
- **2. Screen-to-Screen Transitions (`screen_transitions`):** Title <-> Table Select cross-slide + additive neon wipe (`0.32s`/`0.28s`, `0.45s` music crossfade); **`table_launch` (`1.50s`)** — `PLAY TABLE` press + `fx_neon_ring` shockwave -> hero card punch-scale (`1.15x`) + intensifying table-theme glow bloom -> interlocking Art Deco theater curtain wings slam (`0.44–0.80s`, `sfx_transition_curtain.wav`) with electric center-seam glint/spark/bloom -> curtain part revealing the live illuminated playfield; Dialog spring-in (`0.22s`) + crest glint; Tab cross-glide (`0.18s`); Pause dim + crisp slam (`0.20s`/`0.16s`).
- **3. Table Select Carousel & Theme Wash (`table_select_switch`, `0.38s/step`):** Continuous depth glide (`0.72x/65%` flank <-> `1.00x/100%` hero), `0.36s` smooth conservatory ambient halo wash crossfade between `tableThemes` palettes, spinning mirror-chrome pinball + comet flourish across the marquee rail, jewel pip glint, and `sfx_table_switch.wav`.
- **4. Control Feedback & Focus Juice (`control_feedback`):** `anim_focus_corners.png` glide (`0.14s`) + `0.8 Hz` breath; `desktop_focus_marker` (`20 x 20 pt` spinning chrome pinball `-26 pt` left of focused control with `±2.2 pt` `1.2 Hz` orbital bob); button press micro-squash (`0.955x`) + `fx_neon_ring`; armed danger button `1.5 Hz` safety-amber glow (`sfx_warning_arm.wav`); toggle rocker slide + emerald spark; volume VU lamp flare + pitch-scaled `sfx_volume_step.wav` (`0.88x–1.16x`).
- **5. Celebrations (`new_high_score` `3.0s`, `game_over_rank` `2.5s`):** Rotating prismatic starburst (`640 x 602 px`, `14–18°/s`), Grand Champion Trophy or Flight Academy Chancellor Rank Medallion drop (`-72 -> 0 pt`, `1.42x -> 1.00x`, touchdown `fx_neon_ring`, diagonal metallic `fx_glint_flare` sweep), `easeOutQuart` score count-up with milestone punch-scale, 3 cascading additive Art Deco foil confetti/spark waves, and staggered initials/action-button spring-in.
- **6. Gameplay HUD Kinetic Reactions (`hud_animations` — All 4 Tables):** 3-tier score award pop (`1.07x` hit, `1.17x` >= 100K + glow, `1.26x` >= 1M + spark & counter roll); **2-line animated callout banner slam/slide** (`splitThresholdChars: 16`, Line 1 `arcade_cyan` event title + Line 2 `score_gold` value/goal, `>= 8.5 pt` cap height so long callouts like `KRAKEN BELL SUPER BONUS / 5,000,000` never crush into unreadable tiny text!); continuous 120 Hz crossfaded marquee arch bulb chase (`1.0–2.2 Hz`); `hud_jewels.png` left-to-right wave on `mode_complete`/`extra_ball`/`combo`/`bonus`; `2.0 Hz` table-themed neon rim pulse on `multiball_start`/`jackpot`/`tower_rise`/`ball_save`; and `0.20s` `LAUNCH <-> BUMP` center-button morph.
- **Unified `shows` Array (`ui.json["shows"]`):** Mirrors the engine show timeline schema (`id`, `trigger`, `seconds`, `loop`, `priority`, `maxFlashHz`, `reduceMotion`, `tracks`, including `target`, `prop`, `keys`, `easing`, `lamps`, `fx`, and `sound` tracks) for all 10 core menu & HUD shows.
- **HUD Message Queue, 5:02 PM Wide-Panel Divider Rule & Score Count-Up (`ui.json["hudBehavior"]`):**
  - 3-tier `easeOutQuart` score count-up (`0.18s / 0.34s / 0.52s`, comma-formatted everywhere including plain fallback & Game Over).
  - 5-tier priority message queue (`maxQueueDepth: 3`, durations `1.3s–2.6s`, `BONUS n` strictly finishes before `SHOOT AGAIN` so it never overwrites `SHOOT AGAIN`).
  - **Wide-Panel Ornamental Divider Keep-Out (`[0.604 .. 0.638]`):** On ALL 4 wide score panels (`hud_panel.png`), two-line messages NEVER cross the ornamental gold/brass bar at ~63% height — Line 1 renders strictly inside the upper free glass window (`yCenter = 0.564`, `[0.25, 0.528, 0.50, 0.072]`) and Line 2 renders strictly inside the lower free glass window (`yCenter = 0.678`, `[0.25, 0.640, 0.50, 0.072]`).
  - Complete status telemetry format (`BALL n`, `nX`, `+extra`, active mode + timer, locks, idle `BEST`, touch/desktop idle hints, 5 canonical RGB type styles, shadow/glow values, 120 Hz plunger pull bar).
- **Game Moments, Pause/Resume & Attract Loop (`ui.json["moments"]`):** Exact choreography for `gameStart`, `newBall`, `ballSaved`, `drainAndBonusCountdown` (skippable `1.4s` count-up before `SHOOT AGAIN`), `extraBall`, `tilt` (`"BONUS LOST"` + rim dim to `0.08`), `pause`/`resume` (`0.60s` ball-tracking grace cue from background), `gameOverAndHighScore` (Top 5 + Initials on ALL 4 tables), and **`attract`** (enters after `20s` idle on Title or `25s` idle on Game Over, cycling 8s table light-show demo -> 8s 4-table High Scores carousel -> 8s Featured Table spotlight, instant `0.18s` wake on any input).
- **iPhone Core Haptics Choreography (`ui.json["haptics"]`):** Strictly **iPhone only** (disabled on iPad/Mac/Linux), mapping 29 distinct gameplay & menu events (including triple/quad celebration patterns for `jackpot`, `super_jackpot`, `multiball_start`, `extra_ball`, `ball_lock`, `tower_rise`, `tilt`, plus every flipper, bumper, slingshot, spinner, ramp, and UI tap).
- **Stereo Audio Mix & Ducking Policy (`ui.json["audioMixPolicy"]`):** Preserves 48 kHz 16-bit stereo, 24 voices with priority `>= 4` protection, `0 ms` mechanical > callout/fanfare (`-2.5 dB` duck) > UI SFX > music (`-16 LUFS`, `0.45s` crossfade, `-8 dB` pause duck).

---

## 7. Original Menu Audio Suite (`audio/audio.json`)

100% original 48 kHz 16-bit stereo PCM WAVs (`13.75 MB` total) — zero files shared with any table or the classic game:
- **2 Seamless 16-Bar (64-Beat) `lyria-4` Music Loops (`< 0.05 dB` 50 ms boundary RMS seam step):**
  - `audio/music_menu_theme.wav` (`34.286s`, 112 BPM, `6.28 MB`, **`0.016 dB`** seam step) — Neon Arcade Conservatory lounge theme.
  - `audio/music_table_select.wav` (`32.542s`, 118 BPM, `5.96 MB`, **`0.042 dB`** seam step) — Upbeat arcade showcase groove.
- **21 Bespoke Conservatory Menu SFX WAVs:** Covering every menu, settings, pause, initials, game over, dialog, error, and curtain transition event (`peak <= 0.900`, clean tail fade-outs `end_2ms <= 0.0031`).

---

## 8. Build Usage (External Masters Archive)

Rebuild shared menus, Flight Academy HUD skin, `ui.json` menu sections (preserving sibling `tableSkins` & gameplay `layouts`), and all previews with:

```bash
python tools/art/interface/build_interface.py --masters-dir <masters-dir> --mode menus
```
