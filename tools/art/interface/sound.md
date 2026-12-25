# Multiball Academy — Shared Menus & Interface Sound Specification (v2.2)

All audio assets in `tools/art/interface/audio/` are delivered as **48 kHz 16-bit stereo PCM WAV** files (`20.8 MB` total across **65 WAV files**: 2 beat-locked seamless music loops, 51 SFX takes covering 24 menu events, 1 seamless loading loop, and 11 unified dual-voice announcer files covering 10 menu events), wired in [`audio/audio.json`](audio/audio.json) and synchronized with [`ui.json`](ui.json).

**The sounds are AI-made with Google models, not recorded with a microphone.** Every button press, machined-brass toggle switch, split-flap letter drum, velvet theater shutter, mahogany cabinet thud, pinball cabinet solenoid, glass-and-chrome carousel detent, spinning chrome pinball, crystal bell, concert harp glissando, Rhodes chord, big-band conservatory brass fanfare, and arena announcer line is cut and mastered from generated audio (`gemini-omni-1.2-flash` for stereo foley, `lyria-4` for 48 kHz acoustic conservatory ensembles & music loops, and `gemini-3.8-flash-tts` transformed through [`../tables/announcer_chain.py`](../tables/announcer_chain.py) per [`../tables/ANNOUNCER.md`](../tables/ANNOUNCER.md)); the mastering script adds calculated overtones and short reflections to some cues. Zero audio files or raw takes are shared with any pinball table or the classic game.

---

## 1. Playback Engine Fields, Quick-Repeat, Voice & Mute Rules (`audio/audio.json`)

The manifest follows the engine's stereo multi-take playback schema (`schemaVersion: "2.0"`):

- **`mix`**: Global menu bus defaults (`crossfade: 0.45` s music transition, `musicGain: 0.72`, `sfxHeadroomDb: -1.5`, `maxVoices: 24`).
- **`takes`**: Array of 2–3 distinct takes on frequent UI events (`focus_move`, `page_turn`, `table_switch`, `button_confirm`, `back_close`, `toggle_on`, `toggle_off`, `volume_step`, `disabled_bump`, `initials_step`, plus 2 takes on `warning_arm`, `pause_open`, `pause_resume`, `error_alert`, `transition_curtain`, `transition_wings_close`, `transition_wings_open`, and dual-host rotation on `vo_multiball_academy`). Selected randomly without repeating the previous take; `"file"` matches `"takes"[0]`.
- **`pitchJitter`**: Subtle organic pitch micro-variation (`0.015–0.025`, i.e., `±1.5–2.5%`) on repeated tactile UI controls so rapid navigation never sounds mechanical.
- **`pan`**: Subtle stereo placement (`-0.08` to `+0.08`, e.g., `toggle_on` `+0.08`, `toggle_off` `-0.08`, `back_close` `-0.06`).
- **`gain` & Headroom**: Every WAV is mastered with clean peak headroom (`0.25–0.85`) and conservative manifest `gain` (`0.65–0.88`) so `peak * gain <= 0.75` across all 63 sound files — zero clipping, zero flat-topped peaks, and zero limiter pumping when rapid clicks overlap music.
- **`priority`**: `2` (hover/boundary) -> `3` (standard UI & loading loop) -> `4` (confirm & table switch) -> `5` (pause, alerts, transitions, lock) -> `6` (hero fanfares & cadences) -> `8–10` (standalone announcer voices).
- **`duckMusic`**: `{ "db", "attack", "release" }` smoothly steps menu music back (`-3.5 dB` to `-8.5 dB`) during alerts, pause, title reveal, launch fanfare, initials lock, rank up, new high score, game over, and announcer lines.
- **`loops`**: Contains `loading_spin` (`sfx_loading_spin.wav`), triggered via `"triggers": ["dialog_loading_loop", "table_loading_spin"]` during extended async table loads while the curtain wings are closed. Its equal-power stereo seam (`jump = 0.00000`, `0.176 dB` boundary variance) loops smoothly with zero impulse clicks.
- **`voices`** *(standalone top-level array — NEVER inside SFX `layers`)*: All 10 spoken menu announcer events live in their own `"voices"` entries so the engine's voice scheduler (`mix.voicePolicy`) enforces single-channel speech exclusivity (`singleChannelExclusive: true`, `interruptFadeSec: 0.035`), preventing two lines from ever talking over each other (for example, rapid Table Select browsing cleanly interrupts the previous table name over `35 ms`).

### Quick-Repeat & Voice-Limit Rules (`mix.quickRepeatDefault` & per-SFX guards)

- **Default UI repeat guard (`mix.quickRepeatDefault`):** `minIntervalSec: 0.045`, `maxConcurrent: 2`, `stealOldestFadeSec: 0.025`.
- **High-score entry rapid step (`initials_step`):** `ui.json` repeats `sfx_initials_step.wav` every `0.085 s` (~16 steps during score count-up). Each take is tightened to **`0.12 s`**, with **`minIntervalSec: 0.055`**, **`maxConcurrent: 2`**, and **`stealOldestFadeSec: 0.025`** — at most 2 tails briefly overlap (35 ms) with zero buildup.
- **Fast navigation & control guards:** `focus_move` (`0.045 s`, max `2`), `volume_step` (`0.055 s`, max `2`), `button_confirm` / `back_close` (`0.060 s`, max `2`), `toggle_on` / `toggle_off` (`0.060 s`, max `1`), `page_turn` (`0.080 s`, max `2`), `table_switch` (`0.100 s`, max `2`), `disabled_bump` (`0.100 s`, max `1`).

### Mute Behavior Rules (`mix.mutePolicy` & `ui.json["audioMixPolicy"]["mutePolicy"]`)

- **Independent buses:** `soundMuted` (SFX, `loading_spin` loop, and announcer voices via `muteWithSoundBus: true`) and `musicMuted` (menu music bus) match Settings & Pause toggles (`M` / `N` shortcuts).
- **Anti-click ramp (`0.03 s`):** Toggling either bus OFF or ON ramps gain smoothly over `30 ms` (`soundBusMuteRampSec: 0.03`, `musicBusMuteRampSec: 0.03`).
- **Immediate active-SFX & voice silencing (`stopActiveSfxOnMute: true`):** Muting sound immediately silences active SFX, fanfares, and announcer calls within `30 ms`; `volume == 0` obeys the same rule (`volumeZeroMutesImmediately: true`).

---

## 2. Beat-Locked Calibrated Conservatory Music Loops (`lyria-4`)

Both 16-bar (64-beat) seamless `lyria-4` loops are cut at their exact measured tempos (`110.0 BPM` and `120.0 BPM`), equal-power crossfaded with sample-accurate zero-click seams, and calibrated to ITU-R BS.1770-4 integrated loudness targets with transparent soft-knee peak protection (`<= -1.0 dBFS`, zero flat-topped peaks):

| File | ID | Tempo / Key | Duration (Samples) | Loudness / Gain | Seam Step (50 ms) | Active Screens |
|---|---|---|---|---|---|---|
| `music_menu_theme.wav` | `menu_theme_main` | 110 BPM (16 bars), F Major / D Minor7 | `34.909 s` (`1,675,636`) | `-15.0 LUFS` (`gain: 0.74`) | `0.21 dB` | Title, High Scores, How To Play, Settings, About, Quiet Pause |
| `music_table_select.wav` | `menu_theme_table_select` | 120 BPM (16 bars), G Major / E Minor9 | `32.000 s` (`1,536,000`) | `-14.5 LUFS` (`gain: 0.72`) | `0.03 dB` | Table Select (Flight Academy, Abyss Carnival, Molten Sugar Kingdom, Voltage Fang Festival), Initials Entry |

---

## 3. Unified Dual-Voice Menu Announcer Bank (10 Events, 11 WAV Files)

All shared menu voice callouts belong to Multiball Academy's unified dual-host arena identity defined in [`../tables/ANNOUNCER.md`](../tables/ANNOUNCER.md) and processed deterministically via [`../tables/announcer_chain.py`](../tables/announcer_chain.py) (`gemini-3.8-flash-tts`, **Conservatory Titan `Enceladus-MA`** for ceremonial titles/tables/game-over + **Arena Hype Master `Schedar-MA`** for high-energy launches/scores/rank-ups, with 2-take host rotation on `title_intro`). All entries live in the standalone `"voices"` array in `audio/audio.json`:

| ID | Files (`takes`) | Persona | Spoken Line | Triggers (`ui.json`) | Exact Duration & Mix Behavior |
|---|---|---|---|---|---|
| `vo_multiball_academy` | `vo_multiball_academy_titan.wav`, `vo_multiball_academy_hype.wav` | `Conservatory Titan (Enceladus-MA) / Arena Hype Master (Schedar-MA)` | "Multiball Academy!" | `title_intro` | `2.40 s` / `2.08 s`, `gain: 0.88`, `-6.5 dB` duck, `cooldown: 0.8 s` |
| `vo_select_table` | `vo_select_table.wav` | `Conservatory Titan (Enceladus-MA)` | "Select Your Table!" | `table_select_open` | `1.91 s`, `gain: 0.88`, `-5.5 dB` duck, `cooldown: 0.6 s` |
| `vo_table_flight_academy` | `vo_table_flight_academy.wav` | `Conservatory Titan (Enceladus-MA)` | "Flight Academy!" | `table_focus:flight_academy` | `1.70 s`, `gain: 0.86`, `-5.0 dB` duck, `cooldown: 0.35 s` |
| `vo_table_abyss_carnival` | `vo_table_abyss_carnival.wav` | `Conservatory Titan (Enceladus-MA)` | "Abyss Carnival!" | `table_focus:abyss_carnival` | `1.85 s`, `gain: 0.86`, `-5.0 dB` duck, `cooldown: 0.35 s` |
| `vo_table_molten_sugar_kingdom` | `vo_table_molten_sugar_kingdom.wav` | `Conservatory Titan (Enceladus-MA)` | "Molten Sugar Kingdom!" | `table_focus:molten_sugar_kingdom` | `2.46 s`, `gain: 0.86`, `-5.0 dB` duck, `cooldown: 0.35 s` |
| `vo_table_voltage_fang_festival` | `vo_table_voltage_fang_festival.wav` | `Conservatory Titan (Enceladus-MA)` | "Voltage Fang Festival!" | `table_focus:neon_monster_jam` | `2.60 s`, `gain: 0.86`, `-5.0 dB` duck, `cooldown: 0.35 s` |
| `vo_play_ball` | `vo_play_ball.wav` | `Arena Hype Master (Schedar-MA)` | "Play Ball!" | `play_start` | `1.64 s`, `gain: 0.88`, `-6.5 dB` duck, `cooldown: 0.8 s` |
| `vo_new_high_score` | `vo_new_high_score.wav` | `Arena Hype Master (Schedar-MA)` | "New High Score!" | `new_high_score` | `2.02 s`, `gain: 0.88`, `-7.0 dB` duck, `cooldown: 1.0 s` |
| `vo_rank_up` | `vo_rank_up.wav` | `Arena Hype Master (Schedar-MA)` | "Rank Up!" | `rank_up`, `game_over_rank` | `1.15 s`, `gain: 0.88`, `-6.5 dB` duck, `cooldown: 0.8 s` |
| `vo_game_over` | `vo_game_over.wav` | `Conservatory Titan (Enceladus-MA)` | "Game Over!" | `game_over` | `1.76 s`, `gain: 0.88`, `-6.5 dB` duck, `cooldown: 1.0 s` |

---

## 4. Complete Tactile Conservatory Menu SFX Catalog (24 SFX Events + 1 Loop)

Every duration below matches the actual built `.wav` file on disk and `audio/audio.json`:

| ID | Files (`takes`) | Triggers (`ui.json` / Engine) | Sonic Character, Exact Duration & Mix Behavior |
|---|---|---|---|
| `title_intro` | `sfx_title_intro.wav` | `title_intro_reveal`, `app_launch_fanfare` | Shimmering concert harp glissando blooming into a warm Fmaj9 conservatory celesta & muted brass chord (`1.65 s`, `-6.0 dB` duck). |
| `focus_move` | `sfx_focus_move.wav`, `_2`, `_3` (3 takes) | `menu_focus_move`, `list_navigate`, `tab_focus_move` | Feather-touch machined brass & sapphire crystal micro-switch press/rebound tick with airy celesta glint (`0.12 s`, `pitchJitter: 0.025`, `minInterval: 0.045 s`, `maxConcurrent: 2`). |
| `page_turn` | `sfx_page_turn.wav`, `_2`, `_3` (3 takes) | `how_to_page_turn`, `about_tab_switch`, `licence_page_turn`, `high_scores_table_tab` | Silky gilded-vellum slide across brushed brass with soft velvet swell-in and conservatory harp whisper (`0.31 s`, `pitchJitter: 0.02`, `minInterval: 0.080 s`, `maxConcurrent: 2`). |
| `table_switch` | `sfx_table_switch.wav`, `_2`, `_3` (3 takes) | `table_select_next`, `table_select_prev` | Tactile glass-and-chrome showcase carousel slide into brass indexing detent + celesta shimmer (`0.36 s`, `pitchJitter: 0.02`, `minInterval: 0.100 s`, `maxConcurrent: 2`). |
| `button_confirm` | `sfx_button_confirm.wav`, `_2`, `_3` (3 takes) | `menu_open_screen`, `button_activate`, `dialog_ok` | Walnut-and-brass arcade push-button press and spring return with restrained sapphire crystal sheen (`0.19–0.20 s`, `pitchJitter: 0.02`, `minInterval: 0.060 s`, `maxConcurrent: 2`). |
| `play_start` | `sfx_play_start.wav` | `menu_play_start`, `menu_continue_start`, `table_launch_enter`, `game_over_play_again` | Heavy pinball cabinet solenoid start kick straight into joyous conservatory harp & brass launch fanfare (`1.44 s`, `-7.5 dB` duck). |
| `back_close` | `sfx_back_close.wav`, `_2`, `_3` (3 takes) | `menu_back`, `dialog_close`, `about_close`, `touch_guide_dismiss` | Cushioned woody-brass mechanical release and settle click with gentle descending conservatory glass tail (`0.22 s`, `pitchJitter: 0.02`, `pan: -0.06`, `minInterval: 0.060 s`, `maxConcurrent: 2`). |
| `toggle_on` | `sfx_toggle_on.wav`, `_2`, `_3` (3 takes) | `setting_toggle_on`, `sfx_menu_toggle_on` | Heavy machined-brass cabinet rocker UP snap with spring-detent seat and subtle emerald crystal glint (`0.18 s`, `pitchJitter: 0.02`, `pan: +0.08`, `minInterval: 0.060 s`, `maxConcurrent: 1`). |
| `toggle_off` | `sfx_toggle_off.wav`, `_2`, `_3` (3 takes) | `setting_toggle_off`, `sfx_menu_toggle_off` | Cushioned brass-and-hardwood cabinet rocker DOWN clunk with cabinet stop and warm glass settle (`0.20 s`, `pitchJitter: 0.02`, `pan: -0.08`, `minInterval: 0.060 s`, `maxConcurrent: 1`). |
| `volume_step` | `sfx_volume_step.wav`, `_2`, `_3` (3 takes) | `setting_volume_step`, `sfx_menu_slider_tick` | Precision knurled brass rotary detent tick paired with clean calibrated crystal bell chime (`0.18 s`, `pitchJitter: 0.015`, `minInterval: 0.055 s`, `maxConcurrent: 2`). |
| `disabled_bump` | `sfx_disabled_bump.wav`, `_2`, `_3` (3 takes) | `button_disabled_tap`, `range_limit_bump` | Polite double-damped mahogany-and-felt cabinet bumper thud with muted console resonance (`0.20–0.21 s`, `pitchJitter: 0.025`, `minInterval: 0.100 s`, `maxConcurrent: 1`). |
| `warning_arm` | `sfx_warning_arm.wav`, `_2` (2 takes) | `confirm_reset_arm`, `confirm_new_game_arm`, `confirm_leave_arm` | Two-step brass safety-guard detent click & attentive two-tone amber conservatory caution chime (`0.42 s`, `-3.5 dB` duck, `pitchJitter: 0.015`). |
| `reset_confirmed` | `sfx_reset_confirmed.wav` | `high_scores_reset_done` | Heavy brass vault latch release & clean descending conservatory vibraphone resolution (`0.68 s`, `-5.0 dB` duck). |
| `pause_open` | `sfx_pause_open.wav`, `_2` (2 takes) | `pause_open`, `dialog_open`, `dialog_confirm_open` | Silky velvet glass-shutter hush & warm settling conservatory lounge chord for pause and standard modals (`0.44 s`, `-8.0 dB` duck, `pitchJitter: 0.015`). |
| `pause_resume` | `sfx_pause_resume.wav`, `_2` (2 takes) | `pause_resume` | Crisp brass unlatch snap, airy velvet lift & bright energizing ascending conservatory crystal chime (`0.40 s`, `pitchJitter: 0.015`). |
| `initials_step` | `sfx_initials_step.wav`, `_2`, `_3` (3 takes) | `initials_letter_step`, `initials_slot_select` | Vintage Art Deco brass split-flap mechanical letter-drum clicks tightened for crisp 0.085 s repeats (`0.12 s`, `pitchJitter: 0.025`, `minInterval: 0.055 s`, `maxConcurrent: 2`). |
| `initials_lock` | `sfx_initials_lock.wav` | `initials_confirm_ok`, `new_high_score_lock` | Authoritative brass letter-wheel lock stamp blooming into sparkling Hall-of-Fame chimes triad (`0.95 s`, `-5.5 dB` duck). |
| `new_high_score` | `sfx_new_high_score.wav` | `new_high_score_celebrate`, `initials_screen_enter` | Grand joyous conservatory big-band brass, concert harp & glockenspiel high-score celebration fanfare (`1.85 s`, `-8.5 dB` duck). |
| `rank_up` | `sfx_rank_up.wav` | `rank_up_celebrate`, `game_over_rank_reveal` | Pure sparkling concert harp glissando braided with regal conservatory French horn & brass prestige flourish (`1.55 s`, `-7.5 dB` duck). |
| `game_over_curtain` | `sfx_game_over_curtain.wav` | `game_over_screen_enter` | Warm dignified conservatory Rhodes, celesta & velvet-shutter closing cadence (`1.65 s`, `-7.0 dB` duck). |
| `error_alert` | `sfx_error_alert.wav`, `_2` (2 takes) | `table_load_error`, `save_corrupted_alert`, `dialog_error_open` | Refined polite warm wood-marimba & damped-brass two-tone conservatory alert for errors and load failures (`0.46 s`, `-4.0 dB` duck, `pitchJitter: 0.015`). |
| `transition_curtain` | `sfx_transition_curtain.wav`, `_2` (2 takes) | `transition_menu_to_table`, `transition_table_to_menu`, `reduce_motion_veil` | Plush velvet-drape sweep & airy conservatory harp bloom for soft veil and Menu <-> Playfield transitions (`0.58 s`, `pitchJitter: 0.015`). |
| `transition_wings_close` | `sfx_transition_wings_close.wav`, `_2` (2 takes) | `transition_wings_close`, `curtain_close` | Heavy twin brushed-brass theater wing shutters gliding smoothly shut into precision magnetic latch (`0.58 s`, `pitchJitter: 0.015`). |
| `transition_wings_open` | `sfx_transition_wings_open.wav`, `_2` (2 takes) | `transition_wings_open`, `curtain_open` | Silky warm brass latch release & airy twin velvet theater wings gliding open with subtle celesta bloom (`0.56 s`, `pitchJitter: 0.015`). |
| `loading_spin` *(loop)* | `sfx_loading_spin.wav` | `dialog_loading_loop`, `table_loading_spin` | Click-free seamless `2.00 s` stereo orbit loop of a mirror-polished chrome pinball gliding smoothly inside a brass & crystal bowl (`seam = 0.176 dB`). |

---

## 5. Verification, Critic Reviews & Audit Settlements

- **Automated Verification (upgraded `check_sounds.py` — ALL 16 checks):** 63 sound files (51 SFX takes + 1 loop + 11 announcer voice files) + 2 beat-locked music loops = **65 WAV files, `20.8 MB` total** — **0 MISSING, 0 NOT USED, 0 FORMAT, 0 CLIPPED, 0 CUT, 0 LATE, 0 KEY, 0 SEAM, 0 TEMPO, 0 TWICE, 0 VOICE LAYER, 0 NEVER HEARD, 0 TONE (0/63), 0 DULL (0/63), 0 FLAT PEAK (0/63), 0 MONO (0/63), 0 UNEVEN TAKES (0), 0 LOUD (0/63), 0 SAME SIDES (0/63), 0 ONE TAKE (0)**.
- **Cross-Table Uniqueness (`check_unique.py`):** Zero shared waveforms (`none`) and zero cross-table sound-alike hits (`none` >= `0.85`) across all 65 menu files against Abyss Carnival, Molten Sugar Kingdom, and Voltage Fang Festival.
- **Independent Audio Critic & Technical Audit Settlements:**
  - **v3.0 (Critic #1):** Replaced `sfx_pause_open` clang with velvet hush + lounge chord (`-22.0 LUFS`), tamed `wings_open` sizzle & extended `wings_close` tails (`<= -200 dB`, all 6 curtain/wing takes `-21.0 LUFS`), stripped front noise/cymbal wash from `sfx_rank_up`, `sfx_play_start`, and `sfx_title_intro`, switched to iterative ITU-R BS.1770-4 LUFS matching (`0.00–0.06 dB` take-to-take spread), and refined `sfx_warning_arm` and `sfx_page_turn`.
  - **v3.1 (8:00 PM Audit):** Eliminated `sfx_loading_spin.wav` click at `0.78 s` (`seam = 0.176 dB`, `jump = 0.00000`), diversified `transition_curtain` vs `transition_wings_close` (waveform correlation reduced from `0.92` to `0.04–0.08`), removed the shared page-slide snippet across all 18 tactile control files, synchronized `ui.json` / `audio.json` / `sound.md`, and documented explicit quick-repeat and `30 ms` mute rules.
  - **v3.2 (9:15–9:35 PM Unified Voices & Exact Tempo Pass):** Added all 11 unified `Enceladus-MA` (`titan`) + `Schedar-MA` (`hype`) menu announcer callouts in standalone `"voices"` entries hooked reproducibly to `../tables/announcer_chain.py`; recut `music_menu_theme.wav` (`110.0 BPM`, exact 16 bars = `34.909 s`, `0.21 dB` seam) and `music_table_select.wav` (`120.0 BPM`, exact 16 bars = `32.000 s`, `0.03 dB` seam) from the raw `lyria-4` takes so both loops join cleanly on the beat with zero tempo stumble; cleared all flat-topped peaks (`0/63`) and fricative-free vocal air (`0/63 DULL`); and updated `PROVENANCE.md` with exact live 64-char SHA-256 hashes for all 65/65 active WAV files.

---

## 6. Build Usage

Re-master all 65 menu WAVs and regenerate `audio/audio.json` from the archived AI-made raw takes kept outside git:

```bash
python tools/art/interface/make_menu_audio.py --raw-dir <raw-sfx-dir> --announcer-dir <raw-announcer-dir>
```
