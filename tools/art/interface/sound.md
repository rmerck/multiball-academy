# Multiball Academy — Shared Menus & Interface Sound Specification (v2.0)

All audio assets in `tools/art/interface/audio/` are delivered as **48 kHz 16-bit stereo PCM WAV** files (`17.7 MB` total across both seamless music loops, 51 SFX takes covering 24 menu events, and 1 seamless loading loop), wired in [`audio/audio.json`](audio/audio.json) with 100% backward compatibility with `ui.json`.

**The sounds are AI-made with Google models, not recorded with a microphone.** Every button click, machined-brass toggle switch, split-flap letter drum, velvet theater shutter, mahogany cabinet thud, pinball cabinet solenoid, glass-and-chrome carousel detent, spinning chrome pinball, crystal bell, concert harp glissando, Rhodes chord, and big-band conservatory brass fanfare is cut and mastered from generated audio (`gemini-omni-1.2-flash` for stereo foley + `lyria-4` for 48 kHz acoustic conservatory ensembles); the script adds calculated overtones and short reflections to some of them. Zero audio files or raw takes are shared with any pinball table or the classic game.

---

## 1. Playback Engine Fields (`audio/audio.json`)

The manifest follows the engine's stereo multi-take playback schema (`schemaVersion: "2.0"`):

- **`mix`**: Global menu bus defaults (`crossfade: 0.45` s music transition, `musicGain: 0.72`, `sfxHeadroomDb: -1.5`, `maxVoices: 24`).
- **`takes`**: Array of 2–3 distinct takes on frequent UI events (`focus_move`, `page_turn`, `table_switch`, `button_confirm`, `back_close`, `toggle_on`, `toggle_off`, `volume_step`, `disabled_bump`, `initials_step`, plus 2 takes on `warning_arm`, `pause_open`, `pause_resume`, `error_alert`, `transition_curtain`, `transition_wings_close`, `transition_wings_open`). Selected randomly without repeating the previous take; the primary filename in `"file"` matches `"takes"[0]` so all legacy `ui.json` filename bindings remain 100% compatible.
- **`pitchJitter`**: Subtle organic pitch micro-variation (`0.015–0.025`, i.e., `±1.5–2.5%`) on repeated tactile UI controls so rapid navigation never sounds robotic.
- **`pan`**: Subtle stereo placement (`-0.08` to `+0.08`, e.g., `toggle_on` slightly right `+0.08`, `toggle_off` slightly left `-0.08`, `back_close` slightly left `-0.06`).
- **`gain` & Headroom**: Every WAV is mastered with clean peak headroom (`0.36–0.84`) and conservative manifest `gain` (`0.62–0.88`) so `peak * gain <= 0.74` across all 52 sound files — zero clipping and zero constant limiter pumping when rapid clicks overlap music.
- **`priority`**: `2` (hover/boundary) -> `3` (standard UI & loop) -> `4` (confirm & table switch) -> `5` (pause, alerts, transitions, lock) -> `6` (hero fanfares & cadences).
- **`duckMusic`**: `{ "db", "attack", "release" }` smoothly steps menu music back (`-3.5 dB` to `-8.5 dB`) during alerts, pause, title reveal, launch fanfare, initials lock, rank up, new high score, and game over.
- **`loops`**: Contains `loading_spin` (`sfx_loading_spin.wav`), triggered via `"triggers": ["dialog_loading_loop", "table_loading_spin"]` during extended asynchronous table loads while the curtain wings are closed. Its equal-power stereo seam (`jump = 0.00000`, `0.086 dB` boundary variance) loops smoothly without engine-side seam smoothing.

---

## 2. Calibrated Seamless Conservatory Music Loops (`lyria-4`)

Both untouched 16-bar (64-beat) seamless `lyria-4` master loops are calibrated cleanly to ITU-R BS.1770-4 integrated loudness targets with transparent soft-knee peak protection (`<= -1.1 dBFS`) and exact sample-locked beat grids:

| File | ID | Tempo / Key | Duration (Samples) | Loudness / Gain | Seam Step (50 ms) | Active Screens |
|---|---|---|---|---|---|---|
| `music_menu_theme.wav` | `menu_theme_main` | 112 BPM, F Major / D Minor7 | `34.286 s` (`1,645,714`) | `-15.0 LUFS` (`gain: 0.74`) | `0.14 dB` | Title, High Scores, How To Play, Settings, About, Quiet Pause |
| `music_table_select.wav` | `menu_theme_table_select` | 118 BPM, G Major / E Minor9 | `32.542 s` (`1,562,034`) | `-14.5 LUFS` (`gain: 0.72`) | `0.04 dB` | Table Select (Flight Academy, Abyss Carnival, Molten Sugar Kingdom, Voltage Fang Festival), Initials Entry |

---

## 3. Complete Tactile Conservatory Menu SFX Catalog (24 SFX Events + 1 Loop)

| ID | Files (`takes`) | Triggers (`ui.json` / Engine) | Sonic Character & Mix Behavior |
|---|---|---|---|
| `title_intro` | `sfx_title_intro.wav` | `title_intro_reveal`, `app_launch_fanfare` | Shimmering concert harp glissando blooming into a warm Fmaj9 conservatory celesta & muted brass chord (`1.62 s`, `-6.0 dB` duck). |
| `focus_move` | `sfx_focus_move.wav`, `_2`, `_3` (3 takes) | `menu_focus_move`, `list_navigate`, `tab_focus_move` | Feather-touch machined brass & sapphire crystal micro-switch tick with airy celesta glint (`0.135 s`, `pitchJitter: 0.025`). |
| `page_turn` | `sfx_page_turn.wav`, `_2`, `_3` (3 takes) | `how_to_page_turn`, `about_tab_switch`, `licence_page_turn`, `high_scores_table_tab` | Silky heavy gilded-vellum slide across brushed brass with subtle glass settle (`0.30 s`, `pitchJitter: 0.02`). |
| `table_switch` | `sfx_table_switch.wav`, `_2`, `_3` (3 takes) | `table_select_next`, `table_select_prev` | Tactile glass-and-chrome showcase carousel slide into brass indexing detent + celesta shimmer (`0.35 s`, `pitchJitter: 0.02`). |
| `button_confirm` | `sfx_button_confirm.wav`, `_2`, `_3` (3 takes) | `menu_open_screen`, `button_activate`, `dialog_ok` | Authentic walnut-and-brass arcade push-button snap with restrained sapphire crystal sheen (`0.21 s`, `pitchJitter: 0.02`). |
| `play_start` | `sfx_play_start.wav` | `menu_play_start`, `menu_continue_start`, `table_launch_enter`, `game_over_play_again` | Heavy pinball cabinet solenoid start kick straight into joyous conservatory brass & crystal launch fanfare (`1.18 s`, `-7.5 dB` duck). |
| `back_close` | `sfx_back_close.wav`, `_2`, `_3` (3 takes) | `menu_back`, `dialog_close`, `about_close`, `touch_guide_dismiss` | Cushioned woody-brass mechanical release click with gentle descending conservatory glass tail (`0.24 s`, `pan: -0.06`). |
| `toggle_on` | `sfx_toggle_on.wav`, `_2`, `_3` (3 takes) | `setting_toggle_on`, `sfx_menu_toggle_on` | Heavy machined-brass cabinet rocker UP snap with subtle emerald crystal glint (`0.19 s`, `pan: +0.08`). |
| `toggle_off` | `sfx_toggle_off.wav`, `_2`, `_3` (3 takes) | `setting_toggle_off`, `sfx_menu_toggle_off` | Cushioned hardwood-and-brass cabinet rocker DOWN clunk with warm glass settle (`0.22 s`, `pan: -0.08`). |
| `volume_step` | `sfx_volume_step.wav`, `_2`, `_3` (3 takes) | `setting_volume_step`, `sfx_menu_slider_tick` | Precision knurled brass rotary detent tick paired with clean calibrated crystal bell chime (`0.18 s`, `pitchJitter: 0.015`). |
| `disabled_bump` | `sfx_disabled_bump.wav`, `_2`, `_3` (3 takes) | `button_disabled_tap`, `range_limit_bump` | Polite muted mahogany-and-felt cabinet bumper thud with damped console warmth (`0.22 s`, `pitchJitter: 0.025`). |
| `warning_arm` | `sfx_warning_arm.wav`, `_2` (2 takes) | `confirm_reset_arm`, `confirm_new_game_arm`, `confirm_leave_arm` | Crisp safety-arm latch click & attentive two-tone amber brass conservatory chime (`0.40 s`, `-3.5 dB` duck). |
| `reset_confirmed` | `sfx_reset_confirmed.wav` | `high_scores_reset_done` | Heavy brass vault latch release & clean descending conservatory vibraphone resolution (`0.66 s`, `-5.0 dB` duck). |
| `pause_open` | `sfx_pause_open.wav`, `_2` (2 takes) | `pause_open` | Silky velvet glass-shutter hush & warm settling conservatory lounge chord (`0.42 s`, `-8.0 dB` duck). |
| `pause_resume` | `sfx_pause_resume.wav`, `_2` (2 takes) | `pause_resume` | Crisp brass unlatch snap & bright energizing ascending three-note crystal chime (`0.38 s`). |
| `initials_step` | `sfx_initials_step.wav`, `_2`, `_3` (3 takes) | `initials_letter_step`, `initials_slot_select` | Vintage Art Deco brass split-flap mechanical letter-drum clicks with subtle wheel glint (`0.16 s`, `pitchJitter: 0.025`). |
| `initials_lock` | `sfx_initials_lock.wav` | `initials_confirm_ok` | Authoritative brass letter-wheel lock stamp blooming into sparkling Hall-of-Fame chimes triad (`0.92 s`, `-5.5 dB` duck). |
| `new_high_score` | `sfx_new_high_score.wav` | `new_high_score_celebrate`, `initials_screen_enter` | Grand joyous conservatory big-band brass, concert harp & glockenspiel high-score celebration fanfare (`1.82 s`, `-8.5 dB` duck). |
| `rank_up` | `sfx_rank_up.wav` | `rank_up_celebrate`, `game_over_rank_reveal` | Noble luminous ascending concert harp sweep into prestige brass & celesta Rank Up flourish (`1.48 s`, `-7.5 dB` duck). |
| `game_over_curtain` | `sfx_game_over_curtain.wav` | `game_over_screen_enter` | Warm dignified conservatory Rhodes, celesta & velvet-shutter closing cadence (`1.62 s`, `-7.0 dB` duck). |
| `error_alert` | `sfx_error_alert.wav`, `_2` (2 takes) | `table_load_error`, `save_corrupted_alert`, `dialog_error_open` | Refined polite warm wood-marimba & damped-brass two-tone conservatory alert (`0.45 s`, `-4.0 dB` duck). |
| `transition_curtain` | `sfx_transition_curtain.wav`, `_2` (2 takes) | `transition_menu_to_table`, `transition_table_to_menu` | Silky velvet & Art Deco brass theater shutter glide for Menu <-> Playfield curtain (`0.48 s`). |
| `transition_wings_close` | `sfx_transition_wings_close.wav`, `_2` (2 takes) | `transition_wings_close`, `curtain_close` | Twin velvet & brushed-brass theater wing shutters gliding smoothly shut into precision magnetic latch (`0.45 s`). |
| `transition_wings_open` | `sfx_transition_wings_open.wav`, `_2` (2 takes) | `transition_wings_open`, `curtain_open` | Crisp brass latch release & airy twin velvet theater wings gliding open with warm glass bloom (`0.46 s`). |
| `loading_spin` *(loop)* | `sfx_loading_spin.wav` | `dialog_loading_loop`, `table_loading_spin` | Seamless `2.10 s` stereo orbit loop of a mirror-polished chrome pinball gliding smoothly inside a brass & crystal bowl. |

---

## 4. Verification & Independent Audio Critic Review & Settlement

- **Automated Verification (`check_sounds.py`):** 52 sound files (51 takes across 24 SFX + 1 loop), **`17.7 MB`** total with both calibrated music loops — **0 MISSING, 0 NOT USED, 0 FORMAT, 0 CLIPPED, 0 CUT, 0 LATE, 0 KEY, 0 SEAM, 0 TONE (0/52), 0 DULL (0/52), 0 LOUD (0/52), 0 SAME SIDES (0/52), 0 ONE TAKE**.
- **Cross-Table Uniqueness (`check_unique.py`):** Zero shared waveforms (`none`) and zero cross-table sound-alike hits (`>= 0.85`) against Abyss Carnival, Molten Sugar Kingdom, or Voltage Fang Festival.
- **Independent Second-Pair-of-Ears Audio Critic Review & Settlement:**
  An independent audio critic who did not create the menu sounds audited all 52 sound files solo and in the mix over both music tracks (`menus_showcase_mix.wav`, `reel_in_mix_menu_journey.wav`, `reel_solo_all_sfx.wav`). All 6 findings were settled in `make_menu_audio.py` (v3.0) and re-verified:
  1. **`sfx_pause_open` harsh metallic clang & loudness spike (`-12.74 LUFS`):** Replaced the latch-clipped shutter slice with pure pre-latch velvet air glide (`lp = 7.5 kHz`) + warm settling conservatory chords, loudness-matching both `pause_open` takes (`-22.00 LUFS`) and both `pause_resume` takes (`-21.50 LUFS`).
  2. **`sfx_transition_wings_open` too hot/sizzly & `wings_close` early tail cutoff:** Rolled off upper-mid sizzle (`lp = 8.2 kHz`, `-3 dB` @ `4.2 kHz`), extended `wings_close` takes to `0.58 s` with natural decay below `-200 dB`, and loudness-matched all 6 curtain/wing takes (`curtain`, `wings_close`, `wings_open`) to exact `-21.00 LUFS`.
  3. **Front noise/whoosh on hero fanfares (`sfx_rank_up`, `sfx_play_start`, `sfx_title_intro`):** Re-sliced `sfx_rank_up` cleanly onto the pure concert harp glissando braided with regal French horns (removing the pre-harp cymbal swell), re-cut `sfx_play_start` onto the clean harp-arpeggio + brass launch hit (`1.44 s` natural ring-out, zero cymbal wash), and removed all front shutter wind from `sfx_title_intro`.
  4. **Take-to-take loudness swings & buried micro-UI cues:** Replaced peak-only normalization with iterative ITU-R BS.1770-4 LUFS normalization + soft-knee transient protection, locking every multi-take event within `0.00–0.03 dB` across takes (`<= 1.5 dB` spec), lifting `focus_move` (`-22.50 LUFS` with `+5.5 dB` @ `2.4 kHz` tactile presence), `toggle_off`, `back_close`, and `pause_resume` (`-21.50 LUFS`) clearly above the Rhodes/hi-hat bed.
  5. **`sfx_loading_spin` tinkly chatter & `2.27 dB` seam lurch:** Warm low-pass shaping (`3.2 kHz` primary rolling body + smooth satin harmonic gloss) with `160 ms` dynamic leveling and fine edge-RMS matching reduced loop seam variance to **`0.086 dB`** (`jump = 0.00000`, `-25.00 LUFS`).
  6. **Timbre polish on `sfx_warning_arm` & `sfx_page_turn`:** Removed the wood/anvil clank on `warning_arm` in favor of a delicate brass safety click + warm notched amber chime (`-20.00 LUFS`), and softened the front attack of all 3 `page_turn` takes (`12 ms` velvety swell-in, `-21.50 LUFS`).

---

## 5. Build Usage

Re-master all menu WAVs and regenerate `audio/audio.json` from the raw generated takes archived outside git:

```bash
python tools/art/interface/make_menu_audio.py --raw-dir <raw-studio-takes-dir>
```
