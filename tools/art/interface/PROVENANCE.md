# Multiball Academy — Shared Menus & Interface Provenance (v5.2)

All shared menu artwork, display lettering, body lettering, animations, rank medallions, Flight Academy key-art card, and menu audio are 100% original — generated on **2026-12-24** via Google's `gemini-nano-banana-3` (`thinkingLevel=HIGH`, 2K/4K native 8-bit transparent RGBA for cutouts/controls/fonts/animations, 2K opaque for Flight Academy card art) and Google's `lyria-4` (original menu music loops), paired with 21 original deterministic 48 kHz 16-bit stereo PCM WAV conservatory SFX. Zero third-party assets, zero brands/IP, zero stock libraries, zero system fonts, and zero audio shared with any table or the classic game.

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

### Original Menu Audio (`tools/art/interface/audio/`)

| Master / Export | Model / Source | Format | SHA-256 (raw master prefix) | Notes |
|---|---|---|---|---|
| `music_menu_theme.wav` | `lyria-4` (`music_menu_theme_raw.mp3`) | 48 kHz 16-bit stereo PCM WAV (`34.286s`, 16 bars @ 112 BPM, `0.016 dB` seam) | `03eaed5d6b5e3331` | **Used** — Equal-power crossfaded seamless conservatory lounge theme. |
| `music_table_select.wav` | `lyria-4` (`music_table_select_raw.mp3`) | 48 kHz 16-bit stereo PCM WAV (`32.542s`, 16 bars @ 118 BPM, `0.042 dB` seam) | `976a17e18cc3026f` | **Used** — Equal-power crossfaded seamless upbeat arcade showcase loop. |
| 21 `sfx_*.wav` menu effects | Original conservatory Python DSP | 48 kHz 16-bit stereo PCM WAV | Deterministic | **Used** — Bespoke brass-detent & crystal-celesta menu SFX; zero overlap with any table or classic game. |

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
