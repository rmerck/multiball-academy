# Multiball Academy — Shared Menus & Interface Provenance (v5.2)

All shared menu artwork, display lettering, body lettering, animations, rank medallions, Flight Academy key-art card, and menu audio were made for this game — generated on **2026-12-24** via Google's `gemini-nano-banana-3` (`thinkingLevel=HIGH`, 2K/4K native 8-bit transparent RGBA for cutouts/controls/fonts/animations, 2K opaque for Flight Academy card art) and Google's `lyria-4` (menu music loops and musical accents), `gemini-omni-1.2-flash` (tactile menu effects), and `gemini-3.8-flash-tts` (unified dual-voice announcer callouts via `../tables/announcer_chain.py`), mastered by `make_menu_audio.py`. The sounds are AI-made, not recorded with a microphone. Zero third-party assets, zero brands/IP, zero stock libraries, zero system fonts, and zero audio shared with any table or the classic game.

> **External Masters Policy:** To keep this public git repository lean, all 2K/4K image masters and raw audio masters are archived externally outside git and supplied to `build_interface.py` via `--masters-dir <dir>` or `PINBALL_ART_MASTERS`.

---

## v5.0 Shared Menus & Interface Masters (`interface/menus/`)

### Button Families (Sleek, Pearl-Free, Symmetrically Pixel-Locked States)

| Master (`interface/menus/`) | Model | Size | Mode | SHA-256 (prefix) | Status / Notes |
|---|---|---|---|---|---|
| `btn_play_normal.png` | `gemini-nano-banana-3` | `3061x1312` | RGBA | `8ec90501aff99a63` | **Used** — Sleek emerald-gold primary hero push-button. |
| `btn_play_focused.png` | `gemini-nano-banana-3` | `3061x1312` | RGBA | `98ba62a013228613` | **Used** — Pixel-locked golden keyboard-focus state. |
| `btn_play_pressed.png` | `gemini-nano-banana-3` | `3061x1312` | RGBA | `37e323a486b9a493` | **Used** — Pixel-locked depressed actuation state. |
| `btn_play_disabled.png` | `gemini-nano-banana-3` | `3061x1312` | RGBA | `9ab31ee47e215877` | **Used** — Pixel-locked powered-off slate disabled state. |
| `btn_menu_normal.png` | `gemini-nano-banana-3` | `3061x1312` | RGBA | `e9076bffe19c55ae` | **Used** — Sleek sapphire-cyan standard menu push-button. |
| `btn_menu_focused.png` | `gemini-nano-banana-3` | `3061x1312` | RGBA | `2e736e6984b1cf06` | **Used** — Pixel-locked golden keyboard-focus state. |
| `btn_menu_pressed.png` | `gemini-nano-banana-3` | `3061x1312` | RGBA | `be5287821879db27` | **Used** — Pixel-locked depressed state. |
| `btn_menu_disabled.png` | `gemini-nano-banana-3` | `3061x1312` | RGBA | `da8e4ee766dc67df` | **Used** — Pixel-locked disabled state. |
| `btn_danger_normal.png` | `gemini-nano-banana-3` | `3061x1312` | RGBA | `58a0e231c972438b` | **Used** — Deep ruby-crimson caution button (`RESET`, `NEW GAME`, `MAIN MENU`). |
| `btn_danger_confirm.png` | `gemini-nano-banana-3` | `3061x1312` | RGBA | `36a254c7214b21ce` | **Used** — Blazing safety-orange armed 2-step confirm state. |
| `btn_danger_confirm_focused.png` | `gemini-nano-banana-3` | `3061x1312` | RGBA | `34579d125c7507ed` | **Used** — Armed 2-step confirm + golden keyboard-focus state. |
| `btn_danger_focused.png` | `gemini-nano-banana-3` | `3061x1312` | RGBA | `56760d33c2a4ecf3` | **Used** — Pixel-locked golden keyboard-focus state. |
| `btn_danger_pressed.png` | `gemini-nano-banana-3` | `3061x1312` | RGBA | `cbaf212c63266b4b` | **Used** — Pixel-locked depressed state. |
| `btn_danger_disabled.png` | `gemini-nano-banana-3` | `3061x1312` | RGBA | `8eb8d0c899ad838f` | **Used** — Pixel-locked disabled state. |
| `btn_secondary_normal.png` | `gemini-nano-banana-3` | `3061x1312` | RGBA | `5b207c756c4065f0` | **Used** — Sleek gunmetal-orchid utility/back/close button. |
| `btn_secondary_focused.png` | `gemini-nano-banana-3` | `3061x1312` | RGBA | `8e201e39846ef352` | **Used** — Pixel-locked golden keyboard-focus state. |
| `btn_secondary_pressed.png` | `gemini-nano-banana-3` | `3061x1312` | RGBA | `c0f8fb3df21c94c5` | **Used** — Pixel-locked depressed state. |
| `btn_secondary_disabled.png` | `gemini-nano-banana-3` | `3061x1312` | RGBA | `1cd9aefa87e5de22` | **Used** — Pixel-locked disabled state. |

### Interactive Controls (Toggles, Tabs, Icon Keys, Volume VU Meter, Initials Slots)

| Master (`interface/menus/`) | Model | Size | Mode | SHA-256 (prefix) | Status / Notes |
|---|---|---|---|---|---|
| `toggle_on_normal.png` | `gemini-nano-banana-3` | `2720x1530` | RGBA | `f482cffcc59da303` | **Used** — Illuminated emerald-cyan arcade rocker switch (ON). |
| `toggle_on_focused.png` | `gemini-nano-banana-3` | `2720x1530` | RGBA | `8bd4a3f839d7f938` | **Used** — ON + golden keyboard-focus halo. |
| `toggle_on_pressed.png` | `gemini-nano-banana-3` | `2720x1530` | RGBA | `d896902447fb894f` | **Used** — ON + depressed slider state. |
| `toggle_off_normal.png` | `gemini-nano-banana-3` | `2720x1530` | RGBA | `ed47b47e5456f8bf` | **Used** — Unlit left-slid OFF switch state. |
| `toggle_off_focused.png` | `gemini-nano-banana-3` | `2720x1530` | RGBA | `7822445f6dfa8906` | **Used** — OFF + golden keyboard-focus halo. |
| `toggle_off_pressed.png` | `gemini-nano-banana-3` | `2720x1530` | RGBA | `1219a60b454313c8` | **Used** — OFF + depressed slider state. |
| `toggle_disabled.png` | `gemini-nano-banana-3` | `2720x1530` | RGBA | `8ef143122f07d4ad` | **Used** — Unlit matte pewter disabled toggle. |
| `tab_inactive_normal.png` | `gemini-nano-banana-3` | `2720x1530` | RGBA | `0bb81912fe810e87` | **Used** — Console tab (inactive). |
| `tab_active_normal.png` | `gemini-nano-banana-3` | `2720x1530` | RGBA | `6fb21a181da8836a` | **Used** — Console tab (lit cyan-gold active). |
| `tab_focused.png` | `gemini-nano-banana-3` | `2720x1530` | RGBA | `d9ec61d70d13e7c1` | **Used** — Console tab (golden keyboard-focus halo). |
| `tab_pressed.png` | `gemini-nano-banana-3` | `2720x1530` | RGBA | `1ced364bdfe73e39` | **Used** — Console tab (depressed). |
| `btn_icon_normal.png` | `gemini-nano-banana-3` | `2048x2048` | RGBA | `2e72de9cbde0d081` | **Used** — Square-chamfered icon key housing (normal). |
| `btn_icon_focused.png` | `gemini-nano-banana-3` | `2048x2048` | RGBA | `38c7f7e9b7eaf57a` | **Used** — Icon key housing (focused). |
| `btn_icon_pressed.png` | `gemini-nano-banana-3` | `2048x2048` | RGBA | `cace7f8bfcd9681f` | **Used** — Icon key housing (pressed). |
| `btn_icon_disabled.png` | `gemini-nano-banana-3` | `2048x2048` | RGBA | `ae2dbc73303ba9cd` | **Used** — Icon key housing (disabled). |
| `icons_ui_sheet.png` | `gemini-nano-banana-3` | `2720x1530` | RGBA | `d61543044ed05259` | **Used** — 2×5 sculpted chrome-cyan icon sheet (`< > - + ^ v X speaker music star`). |
| `volume_bar_frame.png` | `gemini-nano-banana-3` | `3061x1312` | RGBA | `dfe969b7573628a1` | **Used** — 10-segment riveted brass/glass VU bar housing. |
| `volume_lamps_sheet.png` | `gemini-nano-banana-3` | `2720x1530` | RGBA | `b5865eef762694dd` | **Used** — 1×3 faceted crystal volume lamp bars (`off`, `cyan`, `gold`). |
| `initials_slot_v2_normal.png` | `gemini-nano-banana-3` | `1752x2336` | RGBA | `30342f4a6a67a41f` | **Used** — Uncluttered vertical machined steel/brass letter-drum tile. |
| `initials_slot_v2_selected.png` | `gemini-nano-banana-3` | `1752x2336` | RGBA | `722cf5e339c84b67` | **Used** — Active gold-and-cyan energized letter slot. |
| `initials_slot_v2_focused.png` | `gemini-nano-banana-3` | `1752x2336` | RGBA | `80448739aac4c8ec` | **Used** — Keyboard focus halo around letter slot. |

### Cabinets, Banners, 4K Body Font, Flight Academy Card & Touch Guide

| Master (`interface/menus/`) | Model | Size | Mode | SHA-256 (prefix) | Status / Notes |
|---|---|---|---|---|---|
| `panel_console_tall.png` | `gemini-nano-banana-3` | `1752x2336` | RGBA | `5508d84e549ab3e8` | **Used** — Spacious portrait arcade console cabinet (pearl-free). |
| `panel_console_wide.png` | `gemini-nano-banana-3` | `2336x1752` | RGBA | `e2e0b814ecf369ac` | **Used** — Spacious landscape arcade console cabinet (pearl-free). |
| `marquee_bar.png` | `gemini-nano-banana-3` | `3061x1312` | RGBA | `c54c3502a2f8529e` | **Used** — Slim marquee ticker / metadata / hint bar. |
| `toast_banner.png` | `gemini-nano-banana-3` | `3061x1312` | RGBA | `e3497f227237041a` | **Used** — Floating notification / error toast banner. |
| `glyphs_body.png` | `gemini-nano-banana-3` | `4672x3504` | RGBA | `6b0547623d695de3` | **Used** — 4K 7×9 clean geometric body lettering (ASCII 33..95, 63/63 verified, iPhone SE legible). |
| `table_art_flight_academy.png` | `gemini-nano-banana-3` | `2336x1752` | RGB | `3a21ab444948a985` | **Used** — Original Flight Academy 4:3 key-art card (exported `1024x768`, zero text). |
| `guide_callout_plaque.png` | `gemini-nano-banana-3` | `2720x1530` | RGBA | `3eabac6201488f95` | **Used** — Touch Controls Guide sculpted label plaque. |
| `guide_zone_frame.png` | `gemini-nano-banana-3` | `1752x2336` | RGBA | `7ee10cc9ae495133` | **Used** — Touch Controls Guide translucent neon flipper zone frame (left cyan + right magenta). |

### Animated Assets & Rank Medallions

| Master (`interface/menus/`) | Model | Size | Mode | SHA-256 (prefix) | Status / Notes |
|---|---|---|---|---|---|
| `anim_pinball_spin_v2.png` | `gemini-nano-banana-3` | `3061x1312` | RGBA | `70f1573bf2a48172` | **Used** — 4-frame ultra-bright liquid-silver mirror-chrome steel pinball spin sheet (luminance `>150/255`). |
| `anim_logo_sheen.png` | `gemini-nano-banana-3` | `2720x1530` | RGBA | `635671e6066bc4b0` | **Used** — Diagonal golden-cyan light sheen sweep for `title_logo.png`. |
| `anim_bulb_glow.png` | `gemini-nano-banana-3` | `3061x1312` | RGBA | `c362bed0dbbcf972` | **Used** — 3-frame progressive incandescent marquee bulb glow sheet. |
| `anim_focus_corners.png` | `gemini-nano-banana-3` | `2048x2048` | RGBA | `8a755bebf597540a` | **Used** — 2×2 glowing golden Art Deco keyboard-focus L-brackets. |
| `anim_transition_wing_left.png` | `gemini-nano-banana-3` | `1752x2336` | RGBA | `af136555af32f9f6` | **Used** — Left Art Deco theater shutter curtain wing. |
| `anim_transition_wing_right_v2.png` | `gemini-nano-banana-3` | `1752x2336` | RGBA | `f2738e88d438749d` | **Used** — Exact interlocking right twin curtain wing with upper-left lighting. |
| `anim_celebration_burst.png` | `gemini-nano-banana-3` | `2048x2048` | RGBA | `dd08c957fe68648f` | **Used** — Rotating Art Deco prismatic celebration starburst halo. |
| `rank_medals_sheet_v2.png` | `gemini-nano-banana-3` | `2720x1530` | RGBA | `a961c4f2551dcfba` | **Used** — 2×4 original Art Deco crystal-prism & pinball-flipper rank crests (`ROOKIE`..`CHANCELLOR`) + Grand Champion Trophy (ZERO aviator wings or military badges). |
| `menu_fx_sheet.png` | `gemini-nano-banana-3` | `2496x1664` | RGBA | `f211bba1af051825` | **Used** — 2×3 additive VFX atlas (`fx_comet_trail`, `fx_spark_burst`, `fx_confetti_spritz`, `fx_glint_flare`, `fx_neon_ring`, `fx_bloom_orb`) exported as `export/menu_fx.png` (`768x512`). |

### Flight Academy Sculpted Gameplay HUD & `BUMP` Control (`interface/menus/flight_academy/`)

| Master (`interface/menus/flight_academy/`) | Model | Size | Mode | SHA-256 (prefix) | Status / Notes |
|---|---|---|---|---|---|
| `hud_strip.png` | `gemini-nano-banana-3` | `3061x1312` | RGBA | `52b0495733c555ff` | **Used** — Ultra-slim anodized titanium & brass aviation scoreboard visor. |
| `hud_panel_v2.png` | `gemini-nano-banana-3` | `1530x2720` | RGBA | `b4689494c39a6093` | **Used** — 4-bay aviation telemetry panel with wing-free faceted sapphire crystal prism crest & 6 sortie lamp sockets. |
| `hud_deck.png` | `gemini-nano-banana-3` | `2720x1530` | RGBA | `0f695e37328289ca` | **Used** — Quiet brushed-titanium lockdown control deck. |
| `surround_portrait.png` | `gemini-nano-banana-3` | `1530x2720` | RGB | `2c6813ec42bf0bcb` | **Used** — Calm midnight stratosphere portrait surround. |
| `surround_landscape.png` | `gemini-nano-banana-3` | `2336x1752` | RGB | `0f0a980980a2c2dd` | **Used** — Calm midnight stratosphere landscape surround. |
| `ctrl_flip_left_{normal,pressed}.png` | `gemini-nano-banana-3` | `2496x1664` | RGBA | `e5f7e90e / 9fd04e91` | **Used** — Pixel-locked radar-cyan aviation Left Flipper push-button. |
| `ctrl_flip_right_{normal,pressed}.png` | `gemini-nano-banana-3` | `2496x1664` | RGBA | `4be8e2a5 / 5a8c1f5a` | **Used** — Twin-matched afterburner-amber Right Flipper push-button. |
| `ctrl_launch_{normal,pressed}.png` | `gemini-nano-banana-3` | `2048x2048` | RGBA | `b1d04b21 / 0a628fff` | **Used** — Pixel-locked circular emerald-gold Launch dome. |
| `ctrl_bump_{normal,pressed}.png` | `gemini-nano-banana-3` | `2048x2048` | RGBA | `3a56f0e3 / 34277df7` | **Used** — Pixel-locked active-play center `BUMP` (nudge up `^^`) dome; also exported as shared fallback `export/ctrl_bump_*.png`. |
| `ctrl_nudge_left_{normal,pressed}.png` | `gemini-nano-banana-3` | `2048x2048` | RGBA | `724b1234 / 89c5de75` | **Used** — Pixel-locked `<<` Left Nudge key. |
| `ctrl_nudge_right_{normal,pressed}.png` | `gemini-nano-banana-3` | `2048x2048` | RGBA | `b61ceb09 / b975cd6d` | **Used** — Twin-matched `>>` Right Nudge key. |
| `ctrl_pause_{normal,pressed}.png` | `gemini-nano-banana-3` | `2048x2048` | RGBA | `47756c0c / 4af7f56e` | **Used** — Pixel-locked circular `||` Pause dial key. |

### AI-Made Menu Audio (`tools/art/interface/audio/` — All 65 Active WAV Files)

All shared menu audio assets were generated on **2026-12-24** via Google's `gemini-omni-1.2-flash` (48 kHz foley), `lyria-4` (48 kHz acoustic conservatory ensembles and beat-locked seamless music loops), and `gemini-3.8-flash-tts` (unified dual-voice announcer callouts: `Enceladus` -> Conservatory Titan `Enceladus-MA`, `Schedar` -> Arena Hype Master `Schedar-MA`, processed via `../tables/announcer_chain.py`). **The sounds are AI-made with Google models, not recorded with a microphone.** Mastered into 65 48 kHz 16-bit stereo PCM WAV files (2 calibrated music loops + 51 SFX takes across 24 menu events + 1 seamless loading loop + 11 announcer voice files across 10 menu events) via `tools/art/interface/make_menu_audio.py`. The script adds calculated overtones and short reflections to some effects. Zero third-party samples; zero audio files shared with any table or the classic game.

| Exported File (`audio/`) | Role | Model | Date | Raw Source Take(s) | Duration | SHA-256 (Exported WAV) |
|---|---|---|---|---|---|---|
| `music_menu_theme.wav` | Music Loop | `lyria-4` | 2026-12-24 | `music_menu_theme_raw.wav` | 34.909 s | `6784b725e4d980e0c71643ec0d4e92abfa97f0d25501eba49a7a9e36c0726a3b` |
| `music_table_select.wav` | Music Loop | `lyria-4` | 2026-12-24 | `music_table_select_raw.wav` | 32.000 s | `044125a4e91b0c497470e95fa6d4c4473118a1bd62d155fc108d2caf2c212a13` |
| `sfx_title_intro.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `foley_crystal_chimes.wav`, `foley_velvet_page_glass.wav`, `lyria_title_intro.wav` | 1.65 s | `20bcbb051a2bf5c9e4a3e1f797abb27bbeafbb55761c78a957a0293240a0e946` |
| `sfx_focus_move.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `foley_crystal_chimes.wav`, `foley_micro_clicks.wav`, `lyria_ui_chimes.wav` | 0.12 s | `410d036175c113740af5956807a34e5692bb226ac3d8836c5a9fd35bdab850fb` |
| `sfx_focus_move_2.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `foley_crystal_chimes.wav`, `foley_micro_clicks.wav`, `lyria_ui_chimes.wav` | 0.12 s | `7210586dd0d6208f60a2d6b2620962cd608dd2163cda751a48a05ad7fa681b61` |
| `sfx_focus_move_3.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `foley_crystal_chimes.wav`, `foley_micro_clicks.wav`, `lyria_ui_chimes.wav` | 0.12 s | `9df8e5778bbe3790bfd40d84a6d7dbf67fe4aa5e8c457dc9484f4f2907f798a8` |
| `sfx_page_turn.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `foley_page_slides_v2.wav`, `foley_velvet_page_glass.wav`, `lyria_ui_chimes.wav` | 0.31 s | `bc5f9f102c224aaf2f46d01a4c6490d1c21a415f269ab9c7266c180b761a27a5` |
| `sfx_page_turn_2.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `foley_page_slides_v2.wav`, `foley_velvet_page_glass.wav`, `lyria_ui_chimes.wav` | 0.31 s | `42a98812cb35c3c05c956967bd6880db80fa6a4947d4c970168562cbc5b555f8` |
| `sfx_page_turn_3.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `foley_page_slides_v2.wav`, `foley_velvet_page_glass.wav`, `lyria_ui_chimes.wav` | 0.31 s | `694c889d441a4344360d1971aa99cacb497b9fbfe4278adde81bd1a080c2f817` |
| `sfx_table_switch.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `foley_crystal_chimes.wav`, `foley_glass_carousel.wav`, `lyria_ui_chimes.wav` | 0.36 s | `d0cf7ed7b46eb5dc62076c5b21158874594c672856a55f0d8211e91f1825ed9b` |
| `sfx_table_switch_2.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `foley_crystal_chimes.wav`, `foley_glass_carousel.wav`, `lyria_ui_chimes.wav` | 0.36 s | `013dd4626cc4864dee406cad412eeeb12601cea24d36681f7d716f7ddfa8bec7` |
| `sfx_table_switch_3.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `foley_crystal_chimes.wav`, `foley_glass_carousel.wav`, `lyria_ui_chimes.wav` | 0.36 s | `7bf28aa6768a65ab3daec3511c85b29b4139e96c3e4038f9f64044a176a35cf8` |
| `sfx_button_confirm.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `foley_arcade_buttons.wav`, `foley_crystal_chimes.wav`, `lyria_ui_chimes.wav` | 0.20 s | `1b6db27744d37822b0995624df684092da3d6daae15759e2a5ee1d0dfac387f0` |
| `sfx_button_confirm_2.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `foley_arcade_buttons.wav`, `foley_crystal_chimes.wav`, `lyria_ui_chimes.wav` | 0.20 s | `e2fbf4743a8c6419692685325d12cd0ded6fd3026157cf135aa122820b8057f0` |
| `sfx_button_confirm_3.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `foley_arcade_buttons.wav`, `foley_crystal_chimes.wav`, `lyria_ui_chimes.wav` | 0.19 s | `64c85ba089b3b4bdb0069c862389f1fe9607fe01a398229bc05627017f0f574b` |
| `sfx_play_start.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `foley_carousel_wood.wav`, `foley_crystal_chimes.wav`, `lyria_high_score.wav` | 1.44 s | `bdcc0f417d492c6a9dda39f673dd5a6a11f5f96d8215197db6c5b8df485d44d2` |
| `sfx_back_close.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `foley_crystal_chimes.wav`, `foley_micro_clicks.wav`, `lyria_ui_chimes.wav` | 0.22 s | `98e01f506817a510333bcdd22b4bca621e1bf776750e840a3b9d5201d65a9c2c` |
| `sfx_back_close_2.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `foley_crystal_chimes.wav`, `foley_micro_clicks.wav`, `lyria_ui_chimes.wav` | 0.22 s | `967243f49fa347a5de3146a7154f0ab2a43a7e5a4f40dbcc57f201e1492b71ff` |
| `sfx_back_close_3.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `foley_crystal_chimes.wav`, `foley_micro_clicks.wav`, `lyria_ui_chimes.wav` | 0.22 s | `f8568f6c9f017d4486162c27e2be7b1afb004c06077a9c25f36eaefb73efcf31` |
| `sfx_toggle_on.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `foley_arcade_buttons.wav`, `foley_crystal_chimes.wav`, `foley_toggles_switches.wav`, `lyria_ui_chimes.wav` | 0.18 s | `7b7d523835f79a8b341b26cec75e2c9dca922a408e3409db28ea7e67d3e7686d` |
| `sfx_toggle_on_2.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `foley_arcade_buttons.wav`, `foley_crystal_chimes.wav`, `foley_toggles_switches.wav`, `lyria_ui_chimes.wav` | 0.18 s | `f86c58b7a9363697d40f255244c22c6de7b21112f9b8639213732b0bc714e240` |
| `sfx_toggle_on_3.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `foley_arcade_buttons.wav`, `foley_crystal_chimes.wav`, `foley_toggles_switches.wav`, `lyria_ui_chimes.wav` | 0.18 s | `ff7f87b35ffd4f482ca8e5db4ce7032295572bc9c739f42f24d7ff5f8fe53490` |
| `sfx_toggle_off.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `foley_carousel_wood.wav`, `foley_crystal_chimes.wav`, `foley_toggles_switches.wav`, `lyria_ui_chimes.wav` | 0.20 s | `15bea8c17f5b911c2153e6002b591f235cf190a729dc01d4dd60a9f4389db430` |
| `sfx_toggle_off_2.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `foley_carousel_wood.wav`, `foley_crystal_chimes.wav`, `foley_toggles_switches.wav`, `lyria_ui_chimes.wav` | 0.20 s | `5e1215af6441b3124841c3a90b9678d7729edff293c2fc30a0b16aec0217de79` |
| `sfx_toggle_off_3.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `foley_carousel_wood.wav`, `foley_crystal_chimes.wav`, `foley_toggles_switches.wav`, `lyria_ui_chimes.wav` | 0.20 s | `9667c1d4219e19e2336f6e34de50f2b4ec859facdd5731d2d72627ca3f1bc66a` |
| `sfx_volume_step.wav` | SFX | `gemini-omni-1.2-flash` | 2026-12-24 | `foley_crystal_chimes.wav`, `foley_detents_reels.wav` | 0.18 s | `70dcb7b96088dd1f8f86959f10bb17acd732c8ed3bc72bb948e9365db3868ede` |
| `sfx_volume_step_2.wav` | SFX | `gemini-omni-1.2-flash` | 2026-12-24 | `foley_crystal_chimes.wav`, `foley_detents_reels.wav` | 0.18 s | `50b608689a448ce559b8e2199a24da4c8b10e00baae7961ca70cfecd90455000` |
| `sfx_volume_step_3.wav` | SFX | `gemini-omni-1.2-flash` | 2026-12-24 | `foley_crystal_chimes.wav`, `foley_detents_reels.wav` | 0.18 s | `1a31d526a11d43f3494bd0ab1728b711756e463f370940d5c50a4f45a7bdf16e` |
| `sfx_disabled_bump.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `foley_carousel_wood.wav`, `foley_micro_clicks.wav`, `lyria_game_over_clean.wav` | 0.20 s | `45069edae23111a43f32a56e6d1665085ab9935770972d8c4d87323bca94add7` |
| `sfx_disabled_bump_2.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `foley_carousel_wood.wav`, `foley_micro_clicks.wav`, `lyria_game_over_clean.wav` | 0.21 s | `e7c347167dfcd467842c8824d58a5864c6cd924230761a78cd00a9d84c761bd8` |
| `sfx_disabled_bump_3.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `foley_carousel_wood.wav`, `foley_micro_clicks.wav`, `lyria_game_over_clean.wav` | 0.20 s | `ef60105d9d0065d70330e6b00fb2c1440dbf95800ffcced325d2e43d9c65e1a0` |
| `sfx_warning_arm.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `foley_crystal_chimes.wav`, `foley_detents_reels.wav`, `lyria_ui_chimes.wav` | 0.42 s | `49a58f088b623bd4cdc34c553a415a46a10f57f19c893c30322838112add9aea` |
| `sfx_warning_arm_2.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `foley_crystal_chimes.wav`, `foley_detents_reels.wav`, `lyria_ui_chimes.wav` | 0.42 s | `e583928c8e439ecc10bddd4873ddc3289e9cb51d6506b8e6164205143e1374e1` |
| `sfx_reset_confirmed.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `foley_carousel_wood.wav`, `foley_velvet_page_glass.wav`, `lyria_ui_chimes.wav` | 0.68 s | `e889468a21963b7419696dcd10363ed451250933a6d960ab9c748daad50f59e4` |
| `sfx_pause_open.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `foley_shutter_wings.wav`, `foley_velvet_page_glass.wav`, `lyria_ui_chimes.wav` | 0.44 s | `14030844ee4f3b41eedfe0eb07e67733b9eb36748fb9af642ac908bc07454bee` |
| `sfx_pause_open_2.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `foley_shutter_wings.wav`, `foley_velvet_page_glass.wav`, `lyria_ui_chimes.wav` | 0.44 s | `7b118e2a784214829703ef720c98d26667b4f54a5bf8584c1f05f98304bdf79b` |
| `sfx_pause_resume.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `foley_crystal_chimes.wav`, `foley_micro_clicks.wav`, `foley_velvet_page_glass.wav`, `lyria_ui_chimes.wav` | 0.40 s | `09a7c139f4f1efd047f993d302122c3c07407990e31b52394c6486a535d017e3` |
| `sfx_pause_resume_2.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `foley_crystal_chimes.wav`, `foley_micro_clicks.wav`, `foley_velvet_page_glass.wav`, `lyria_ui_chimes.wav` | 0.40 s | `cb2a8556875f7930bca51c4d3c698075aeb25d8da52e1766b499070f535e97a1` |
| `sfx_initials_step.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `foley_detents_reels.wav`, `lyria_ui_chimes.wav` | 0.12 s | `4cb451bb1ae894526a26f203cd06787be572d428f555318d6e77081e61a89376` |
| `sfx_initials_step_2.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `foley_detents_reels.wav`, `lyria_ui_chimes.wav` | 0.12 s | `fac40c88c992ede3ded53398253111b09e291d8fc2e0073881e2009f2a7986a6` |
| `sfx_initials_step_3.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `foley_detents_reels.wav`, `lyria_ui_chimes.wav` | 0.12 s | `31911d0b09a7b3fffe256a560d00a3acc27612c7e4f1e2cbe654be8a8fb8ef29` |
| `sfx_initials_lock.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `foley_detents_reels.wav`, `foley_velvet_page_glass.wav`, `lyria_rank_up.wav` | 0.95 s | `f455697bb822402756b831a7e6f4f6adf39ab1f806193573bf3c6a7f2a4907e8` |
| `sfx_new_high_score.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `foley_crystal_chimes.wav`, `foley_velvet_page_glass.wav`, `lyria_high_score.wav` | 1.85 s | `2b0be3b999c5e45722e07cf8fb60502bcea950c067d95ca846ca10ded3d1bb1a` |
| `sfx_rank_up.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `foley_crystal_chimes.wav`, `lyria_rank_up.wav` | 1.55 s | `4bb0dda7e35e3659557085be8a9e4d1f80133706d9dd5cb1f3bfdd7c54e8a22d` |
| `sfx_game_over_curtain.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `foley_shutter_wings.wav`, `foley_velvet_page_glass.wav`, `lyria_game_over_clean.wav` | 1.65 s | `155917e9f5afcd61883e7dd4e9d99c29ca9301a60230a0e68aba3e50bbf01c6a` |
| `sfx_error_alert.wav` | SFX | `gemini-omni-1.2-flash` | 2026-12-24 | `foley_carousel_wood.wav`, `foley_error_alert.wav`, `foley_micro_clicks.wav` | 0.46 s | `c1e4cd31a303e3e590d3548ceec7ed49a15effa24792ccf1c9feb8b8016c7e3b` |
| `sfx_error_alert_2.wav` | SFX | `gemini-omni-1.2-flash` | 2026-12-24 | `foley_carousel_wood.wav`, `foley_error_alert.wav`, `foley_micro_clicks.wav` | 0.46 s | `a4f6c26efdc778ff569b557184556b19945a4a384ae1a291cadd66c8f01840e2` |
| `sfx_transition_curtain.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `foley_page_slides_v2.wav`, `foley_velvet_page_glass.wav`, `lyria_ui_chimes.wav` | 0.58 s | `3b97d124f1782050ef8e239aad82c0156cf2a6a3abb8757063c377da2e33e1c6` |
| `sfx_transition_curtain_2.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `foley_velvet_page_glass.wav`, `lyria_ui_chimes.wav` | 0.58 s | `d7b8db0cd3b31a7c9663994eec2db041871771b5f1b7d45711091ae520219b82` |
| `sfx_transition_wings_close.wav` | SFX | `gemini-omni-1.2-flash` | 2026-12-24 | `foley_arcade_buttons.wav`, `foley_shutter_wings.wav` | 0.58 s | `83d2c99cb96767f58188d20c6e6aa7c4900a70b75e1b808a97afe2a77bfb5cc8` |
| `sfx_transition_wings_close_2.wav` | SFX | `gemini-omni-1.2-flash` | 2026-12-24 | `foley_arcade_buttons.wav`, `foley_shutter_wings.wav` | 0.58 s | `aa2259ef792bc4be4ab83129d8d7c6c2a883b6c157caeace9f96fdb9ba102cf9` |
| `sfx_transition_wings_open.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `foley_shutter_wings.wav`, `foley_velvet_page_glass.wav`, `lyria_ui_chimes.wav` | 0.56 s | `f49eaae524eae4514e6e7c0439c055629b3909e2bf4f89851470378e30c43be9` |
| `sfx_transition_wings_open_2.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `foley_crystal_chimes.wav`, `foley_shutter_wings.wav`, `lyria_ui_chimes.wav` | 0.56 s | `878e06f5949f3c30f04b95a536628de497cd6e43cf2531d8414b6fd36e1bf72b` |
| `sfx_loading_spin.wav` | Loop SFX | `gemini-omni-1.2-flash` | 2026-12-24 | `foley_chrome_pinball_spin.wav` | 2.00 s | `2c688a51c5e236563335f9e391aba94cb280e17b30dd4c0ea30cebc2b12e9552` |
| `vo_multiball_academy_titan.wav` | Announcer Voice (Conservatory Titan (Enceladus-MA)) | `gemini-3.8-flash-tts` | 2026-12-24 | `menus_titan_1_raw.wav` | 2.40 s | `2a4c93169c630364e4b865df921e2656edac09a7f134dd0c96c9df2d666eb452` |
| `vo_multiball_academy_hype.wav` | Announcer Voice (Arena Hype Master (Schedar-MA)) | `gemini-3.8-flash-tts` | 2026-12-24 | `menus_hype_1_raw.wav` | 2.08 s | `58604cf7fc9138c35980506cb716984518559f7e16f751e94fdfd03eba516aad` |
| `vo_select_table.wav` | Announcer Voice (Conservatory Titan (Enceladus-MA)) | `gemini-3.8-flash-tts` | 2026-12-24 | `menus_titan_1_raw.wav` | 1.91 s | `82a40706feb2a001d1c7de2951745530176a944a67e7039f50fad1f1281075ee` |
| `vo_table_flight_academy.wav` | Announcer Voice (Conservatory Titan (Enceladus-MA)) | `gemini-3.8-flash-tts` | 2026-12-24 | `menus_titan_1_raw.wav` | 1.70 s | `f58a7255f4f60aefaf06a46d90c8c2afc7916b96f46482ca313e90548f7a05d3` |
| `vo_table_abyss_carnival.wav` | Announcer Voice (Conservatory Titan (Enceladus-MA)) | `gemini-3.8-flash-tts` | 2026-12-24 | `menus_titan_1_raw.wav` | 1.85 s | `68d0474232898153142d256433dae883bd8172c29d7981c4ede8824ba716fb20` |
| `vo_table_molten_sugar_kingdom.wav` | Announcer Voice (Conservatory Titan (Enceladus-MA)) | `gemini-3.8-flash-tts` | 2026-12-24 | `menus_titan_1_raw.wav` | 2.46 s | `7638aedd8a0012804e1ff0bbd990997d7f33558892c72b359b69757527ebada5` |
| `vo_table_voltage_fang_festival.wav` | Announcer Voice (Conservatory Titan (Enceladus-MA)) | `gemini-3.8-flash-tts` | 2026-12-24 | `menus_titan_1_raw.wav` | 2.60 s | `b0a699e17ea131a10b89c6bffa5ba679f91cf54872f63318214858c3e888a9e8` |
| `vo_play_ball.wav` | Announcer Voice (Arena Hype Master (Schedar-MA)) | `gemini-3.8-flash-tts` | 2026-12-24 | `menus_hype_1_raw.wav` | 1.64 s | `a51278dc38880025546025457273a7ba9a62f23e519b848c589e2b98ef9df724` |
| `vo_new_high_score.wav` | Announcer Voice (Arena Hype Master (Schedar-MA)) | `gemini-3.8-flash-tts` | 2026-12-24 | `menus_hype_1_raw.wav` | 2.02 s | `9354c8838879c975979abcff3806b8517e877c082f0a956a7a71b116fe5fb253` |
| `vo_rank_up.wav` | Announcer Voice (Arena Hype Master (Schedar-MA)) | `gemini-3.8-flash-tts` | 2026-12-24 | `menus_hype_1_raw.wav` | 1.15 s | `8b73975b9686cd8cc18f71f3e2cf35a3b8bbb2fc1054c257e1285b4ec408418d` |
| `vo_game_over.wav` | Announcer Voice (Conservatory Titan (Enceladus-MA)) | `gemini-3.8-flash-tts` | 2026-12-24 | `menus_titan_1_raw.wav` | 1.76 s | `b4082d74dbf5c1f732bcc7841af5b0474139447c964de3f08921900db339a5bb` |

#### External Archived Raw AI Takes Referenced Above

| Raw Take (Archived Outside Git) | Model | Date | SHA-256 (prefix) | Exported Menu WAVs Built From This Take |
|---|---|---|---|---|
| `music_menu_theme_raw.wav` | `lyria-4` | 2026-12-24 | `a9674085c8bda185` | `music_menu_theme_raw.wav` |
| `music_table_select_raw.wav` | `lyria-4` | 2026-12-24 | `99c08337480a34e0` | `music_table_select_raw.wav` |
| `foley_arcade_buttons.wav` | `gemini-omni-1.2-flash` | 2026-12-24 | `8562611057f70ee8` | `sfx_button_confirm.wav`, `sfx_button_confirm_2.wav`, `sfx_button_confirm_3.wav`, `sfx_toggle_on.wav`, `sfx_toggle_on_2.wav`, `sfx_toggle_on_3.wav`, `sfx_transition_wings_close.wav`, `sfx_transition_wings_close_2.wav` |
| `foley_carousel_wood.wav` | `gemini-omni-1.2-flash` | 2026-12-24 | `a7149ea855bb4726` | `sfx_disabled_bump.wav`, `sfx_disabled_bump_2.wav`, `sfx_disabled_bump_3.wav`, `sfx_error_alert.wav`, `sfx_error_alert_2.wav`, `sfx_play_start.wav`, `sfx_reset_confirmed.wav`, `sfx_toggle_off.wav`, `sfx_toggle_off_2.wav`, `sfx_toggle_off_3.wav` |
| `foley_chrome_pinball_spin.wav` | `gemini-omni-1.2-flash` | 2026-12-24 | `816167c7f64718e9` | `sfx_loading_spin.wav` |
| `foley_crystal_chimes.wav` | `gemini-omni-1.2-flash` | 2026-12-24 | `8da8e77afc710736` | `sfx_back_close.wav`, `sfx_back_close_2.wav`, `sfx_back_close_3.wav`, `sfx_button_confirm.wav`, `sfx_button_confirm_2.wav`, `sfx_button_confirm_3.wav`, `sfx_focus_move.wav`, `sfx_focus_move_2.wav`, `sfx_focus_move_3.wav`, `sfx_new_high_score.wav`, `sfx_pause_resume.wav`, `sfx_pause_resume_2.wav`, `sfx_play_start.wav`, `sfx_rank_up.wav`, `sfx_table_switch.wav`, `sfx_table_switch_2.wav`, `sfx_table_switch_3.wav`, `sfx_title_intro.wav`, `sfx_toggle_off.wav`, `sfx_toggle_off_2.wav`, `sfx_toggle_off_3.wav`, `sfx_toggle_on.wav`, `sfx_toggle_on_2.wav`, `sfx_toggle_on_3.wav`, `sfx_transition_wings_open_2.wav`, `sfx_volume_step.wav`, `sfx_volume_step_2.wav`, `sfx_volume_step_3.wav`, `sfx_warning_arm.wav`, `sfx_warning_arm_2.wav` |
| `foley_detents_reels.wav` | `gemini-omni-1.2-flash` | 2026-12-24 | `6a3a3a44351acd61` | `sfx_initials_lock.wav`, `sfx_initials_step.wav`, `sfx_initials_step_2.wav`, `sfx_initials_step_3.wav`, `sfx_volume_step.wav`, `sfx_volume_step_2.wav`, `sfx_volume_step_3.wav`, `sfx_warning_arm.wav`, `sfx_warning_arm_2.wav` |
| `foley_error_alert.wav` | `gemini-omni-1.2-flash` | 2026-12-24 | `f96dc53aaa08cc77` | `sfx_error_alert.wav`, `sfx_error_alert_2.wav` |
| `foley_glass_carousel.wav` | `gemini-omni-1.2-flash` | 2026-12-24 | `a1ef1fa6cc3a089a` | `sfx_table_switch.wav`, `sfx_table_switch_2.wav`, `sfx_table_switch_3.wav` |
| `foley_micro_clicks.wav` | `gemini-omni-1.2-flash` | 2026-12-24 | `18c606514bee952b` | `sfx_back_close.wav`, `sfx_back_close_2.wav`, `sfx_back_close_3.wav`, `sfx_disabled_bump.wav`, `sfx_disabled_bump_2.wav`, `sfx_disabled_bump_3.wav`, `sfx_error_alert.wav`, `sfx_error_alert_2.wav`, `sfx_focus_move.wav`, `sfx_focus_move_2.wav`, `sfx_focus_move_3.wav`, `sfx_pause_resume.wav`, `sfx_pause_resume_2.wav` |
| `foley_page_slides_v2.wav` | `gemini-omni-1.2-flash` | 2026-12-24 | `55f2ae0e7cfc4965` | `sfx_page_turn.wav`, `sfx_page_turn_2.wav`, `sfx_page_turn_3.wav`, `sfx_transition_curtain.wav` |
| `foley_shutter_wings.wav` | `gemini-omni-1.2-flash` | 2026-12-24 | `e58f7a22fe3ba0b4` | `sfx_game_over_curtain.wav`, `sfx_pause_open.wav`, `sfx_pause_open_2.wav`, `sfx_transition_wings_close.wav`, `sfx_transition_wings_close_2.wav`, `sfx_transition_wings_open.wav`, `sfx_transition_wings_open_2.wav` |
| `foley_toggles_switches.wav` | `gemini-omni-1.2-flash` | 2026-12-24 | `1363e8a2375e378c` | `sfx_toggle_off.wav`, `sfx_toggle_off_2.wav`, `sfx_toggle_off_3.wav`, `sfx_toggle_on.wav`, `sfx_toggle_on_2.wav`, `sfx_toggle_on_3.wav` |
| `foley_velvet_page_glass.wav` | `gemini-omni-1.2-flash` | 2026-12-24 | `18477bdbba8e8650` | `sfx_game_over_curtain.wav`, `sfx_initials_lock.wav`, `sfx_new_high_score.wav`, `sfx_page_turn.wav`, `sfx_page_turn_2.wav`, `sfx_page_turn_3.wav`, `sfx_pause_open.wav`, `sfx_pause_open_2.wav`, `sfx_pause_resume.wav`, `sfx_pause_resume_2.wav`, `sfx_reset_confirmed.wav`, `sfx_title_intro.wav`, `sfx_transition_curtain.wav`, `sfx_transition_curtain_2.wav`, `sfx_transition_wings_open.wav` |
| `lyria_game_over_clean.wav` | `lyria-4` | 2026-12-24 | `4f92b9a11cef65f9` | `sfx_disabled_bump.wav`, `sfx_disabled_bump_2.wav`, `sfx_disabled_bump_3.wav`, `sfx_game_over_curtain.wav` |
| `lyria_high_score.wav` | `lyria-4` | 2026-12-24 | `9312bb485afcaff8` | `sfx_new_high_score.wav`, `sfx_play_start.wav` |
| `lyria_rank_up.wav` | `lyria-4` | 2026-12-24 | `e782780d001570cc` | `sfx_initials_lock.wav`, `sfx_rank_up.wav` |
| `lyria_title_intro.wav` | `lyria-4` | 2026-12-24 | `8d162147102a2c64` | `sfx_title_intro.wav` |
| `lyria_ui_chimes.wav` | `lyria-4` | 2026-12-24 | `899d590e31823b61` | `sfx_back_close.wav`, `sfx_back_close_2.wav`, `sfx_back_close_3.wav`, `sfx_button_confirm.wav`, `sfx_button_confirm_2.wav`, `sfx_button_confirm_3.wav`, `sfx_focus_move.wav`, `sfx_focus_move_2.wav`, `sfx_focus_move_3.wav`, `sfx_initials_step.wav`, `sfx_initials_step_2.wav`, `sfx_initials_step_3.wav`, `sfx_page_turn.wav`, `sfx_page_turn_2.wav`, `sfx_page_turn_3.wav`, `sfx_pause_open.wav`, `sfx_pause_open_2.wav`, `sfx_pause_resume.wav`, `sfx_pause_resume_2.wav`, `sfx_reset_confirmed.wav`, `sfx_table_switch.wav`, `sfx_table_switch_2.wav`, `sfx_table_switch_3.wav`, `sfx_toggle_off.wav`, `sfx_toggle_off_2.wav`, `sfx_toggle_off_3.wav`, `sfx_toggle_on.wav`, `sfx_toggle_on_2.wav`, `sfx_toggle_on_3.wav`, `sfx_transition_curtain.wav`, `sfx_transition_curtain_2.wav`, `sfx_transition_wings_open.wav`, `sfx_transition_wings_open_2.wav`, `sfx_warning_arm.wav`, `sfx_warning_arm_2.wav` |
| `menus_titan_1_raw.wav` | `gemini-3.8-flash-tts` | 2026-12-24 | `9b9a2d4692001ee2` | `vo_multiball_academy_titan.wav`, `vo_select_table.wav`, `vo_table_flight_academy.wav`, `vo_table_abyss_carnival.wav`, `vo_table_molten_sugar_kingdom.wav`, `vo_table_voltage_fang_festival.wav`, `vo_game_over.wav` |
| `menus_hype_1_raw.wav` | `gemini-3.8-flash-tts` | 2026-12-24 | `e4c86b68b16781cd` | `vo_new_high_score.wav`, `vo_rank_up.wav`, `vo_play_ball.wav`, `vo_multiball_academy_hype.wav` |

Archived unused/superseded menu takes (kept outside git, not referenced by any active WAV): `foley_spin_loop_v2.wav` (`e86ce0639a27f02b`, `gemini-omni-1.2-flash`, 2026-12-24); `lyria_game_over.wav` (`7964217613b5dd6f`, `lyria-4`, 2026-12-24); `lyria_play_start.wav` (`40381cf710bdba12`, `lyria-4`, 2026-12-24).
---

## Retained Approved Shared & Table-HUD Masters (v3/v4)

- Shared heroes retained from v3/v4: `title_logo.png` (`a0d5e428...`), `title_backdrop.jpg` (`4c660d4a...`, exported at `3200x2400` wide `export/title_backdrop.png` and `2160x3000` portrait `export/title_backdrop_portrait.png`), `table_card_frame_v2.png`, `dialog_frame_v2.png`, `hud_jewels.png` (`53896765...`), `glyphs_score.png` (`1787792c...`), `glyphs_ascii_full.png` (`c1eddeca...`).
- Abyss Carnival HUD skin masters preserved untouched under `export/abyss_carnival/`: `hud_strip_slim.png`, `hud_panel_calm.png`, `hud_deck_clean.png`, `ctrl_*_clean_{normal,pressed}.png`.

## Superseded / Rejected Candidates
- `flight_academy/hud_panel.png` & `rank_medals_sheet.png` (`54765704...`) — Replaced by `hud_panel_v2.png` and `rank_medals_sheet_v2.png` to eliminate every aviator-wings motif in favor of 100% original Art Deco faceted crystal & pinball-flipper crests.
- `anim_pinball_spin.png` (`3a7eccba...`) — Replaced by `anim_pinball_spin_v2.png` after visual luminance check showed v1 was too dark (`88/255`) at small menu sizes; v2 gleams bright mirror-chrome (`>148/255`, `1.7%` dark pixels).
- `anim_transition_wing_right.png` (`89c06159...`) — Replaced by `anim_transition_wing_right_v2.png` for exact interlocking symmetry with the left wing.
- `initials_slot_{normal,selected,focused}.png` (`d9287a11...`, `1465440e...`, `df2d33f1...`) — Replaced by sleeker, uncluttered `initials_slot_v2_*` matching the clean machined hardware language.
- Older v1/v2 ornate pearl-trimmed `btn_play_*` & `btn_menu_*` — Superseded by v5 sleek, pearl-free, wider-bay 4-state push-button families.

## Unified Shared Announcer Voice Audition Candidates (2026-12-24)
Generated via Google Gemini Paid API (`gemini-3.8-flash-tts`, paid commercial API output — AI-made with Google models, not recorded with a microphone, no third-party voice clones, no imitation of any existing game or brand) for unified cross-table announcer auditioning prior to full-set generation:

| Tag | Model / Voice | Date | SHA-256 (Raw 48 kHz WAV) | Role / Status |
|---|---|---|---|---|
| `menus_announcer_cand_3_enceladus` | `gemini-3.8-flash-tts` (`Enceladus`) | 2026-12-24 | `c4abf2422350ff96012007addbb6650fcefca754a130d6dad1d8bc9afb9cdc82` | Audition Voice 1 — Close-Mic Smoky Cinema Bass (audition clip) |
| `menus_announcer_cand_2_orus` | `gemini-3.8-flash-tts` (`Orus`) | 2026-12-24 | `64c859571910313dc43ddae1d09ccb29abda2dfe7b675e02d780ed112e15523a` | Audition Voice 2 — Velvety Monumental Theatrical Baritone (audition clip) |
| `menus_announcer_cand_4_gacrux` | `gemini-3.8-flash-tts` (`Gacrux`) | 2026-12-24 | `ec38d8f942e3aa55cb13170e9903384ce167ff5c167c660e1a66984f2b7e1246` | Audition Voice 3 — Stately Concert-Hall Titan (audition clip) |
| `menus_announcer_cand_5_schedar` | `gemini-3.8-flash-tts` (`Schedar`) | 2026-12-24 | `0c5a12a238757cc56fd2ad18b212e7d18cacc9b43c6ba37933e81b8338a6a155` | Audition Voice 4 — Punchy Broadcast Stadium Bass-Baritone (audition clip) |
| `menus_announcer_cand_1_alnilam` | `gemini-3.8-flash-tts` (`Alnilam`) | 2026-12-24 | `183ca51ede35b86cef9eccd1238a00f3e9a7cbf8588f2565dba32f2fc51411e1` | Evaluated candidate (held as backup; Schedar selected for slot 4) |
| `menus_announcer_slate` | `gemini-3.8-flash-tts` (`Kore`) | 2026-12-24 | `f86691d4b2c5494e34aa72c2a5f0dbd417121f6f8746ddd106c42648c9d19b84` | Neutral producer voice slating Voice 1–4 and in-play mix demo (audition only) |
