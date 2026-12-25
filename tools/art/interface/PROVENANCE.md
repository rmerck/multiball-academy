# Multiball Academy — Shared Menus & Interface Provenance (v5.21)

All shared menu artwork, display lettering, body lettering, animations, rank medallions, Flight Academy key-art card, flat matte control trays, and menu audio were made for this game — generated on **2026-12-24** and **2026-12-25** via Google's `gemini-nano-banana-3` (`thinkingLevel=HIGH`, 2K/4K native 8-bit transparent RGBA for cutouts/controls/fonts/animations/trays, 2K opaque for Flight Academy card art) and Google's `lyria-4` (menu music loops and musical accents), `gemini-omni-1.2-flash` (tactile menu effects), and `gemini-3.8-flash-tts` (unified dual-voice announcer callouts via `../tables/announcer_chain.py`), mastered by `make_menu_audio.py`. The sounds are AI-made, not recorded with a microphone. Zero third-party assets, zero brands/IP, zero stock libraries, zero system fonts, and zero audio shared with any table or the classic game.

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
| `toggle_on_normal.png` | `gemini-nano-banana-3` (re-composited in `menu_builder.py` v5.21 from `slidingParts`) | `420x192` | RGBA | `f62d41204b75556c` | **Used (v5.21)** — Illuminated continuous cyan plasma tube ON switch matching `toggle_track_on.png` + `toggle_knob_on.png` 1:1 (master `f482cffcc59da303`). |
| `toggle_on_focused.png` | `gemini-nano-banana-3` (re-composited in `menu_builder.py` v5.21 from `slidingParts`) | `420x192` | RGBA | `aeac31dd8d7cbd59` | **Used (v5.21)** — Continuous cyan plasma tube ON + golden keyboard-focus rim matching `slidingParts` 1:1 (master `8bd4a3f839d7f938`). |
| `toggle_on_pressed.png` | `gemini-nano-banana-3` (re-composited in `menu_builder.py` v5.21 from `slidingParts`) | `420x192` | RGBA | `a507005b41ac8041` | **Used (v5.21)** — Continuous cyan plasma tube ON + depressed state matching `slidingParts` 1:1 (master `d896902447fb894f`). |
| `toggle_off_normal.png` | `gemini-nano-banana-3` | `2720x1530` | RGBA | `ed47b47e5456f8bf` | **Used** — Unlit left-slid OFF switch state. |
| `toggle_off_focused.png` | `gemini-nano-banana-3` | `2720x1530` | RGBA | `7822445f6dfa8906` | **Used** — OFF + golden keyboard-focus halo. |
| `toggle_off_pressed.png` | `gemini-nano-banana-3` | `2720x1530` | RGBA | `1219a60b454313c8` | **Used** — OFF + depressed slider state. |
| `toggle_disabled.png` | `gemini-nano-banana-3` | `2720x1530` | RGBA | `8ef143122f07d4ad` | **Used** — Unlit matte pewter disabled toggle. |
| `export/toggle_track_off.png` | Deterministic from `toggle_off_normal.png` (`menu_builder.py`) | `420x192` | RGBA | `9a68b21cf7b0aeef` | **Used (v5.20)** — Separated knobless dark grooved brass toggle track (`0.00%` offset, `99.99%` IoU vs `toggle_track_on.png`). |
| `export/toggle_track_on.png` | Deterministic from `toggle_on_normal.png` (`menu_builder.py`) | `420x192` | RGBA | `807eca1c17c838ac` | **Used (v5.20)** — Separated knobless continuous glowing cyan plasma tube track revealed progressively behind sliding knob. |
| `export/toggle_knob_off.png` | Deterministic from `toggle_off_normal.png` (`menu_builder.py`) | `128x128` | RGBA | `a349996d7055ac68` | **Used (v5.20)** — Separated beveled octagonal silver+crystal OFF slider knob (`0.00%` offset, `100.00%` IoU vs `toggle_knob_on.png`). |
| `export/toggle_knob_on.png` | Deterministic from `toggle_on_normal.png` (`menu_builder.py`) | `128x128` | RGBA | `79742cbb213e3cb5` | **Used (v5.20)** — Separated beveled octagonal silver+cyan-gold ON slider knob crossfaded during the `0.14 s` slide. |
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

### Static iOS Launch Screen Art (v5.7 / v5.8)

| Exported Asset (`tools/art/interface/export/`) | Source Composition | Date | Size | Mode | SHA-256 | Status / Notes |
|---|---|---|---|---|---|---|
| `launch_screen_crest.png` | Composited from `title_logo.png` + `anim_pinball_spin.png` (frame 0) + `menu_fx.png` (`fx_bloom_orb`) | 2026-12-25 | `1800x720` | RGBA | `ee37ef8091ce893e368c52fb9f4438edc0b5d6daf48f3dc3bca562797dc8e840` | **Used** — Standalone transparent launch crest & chrome pinball emblem over `#070B1E`. |
| `launch_screen_portrait.png` | Composited from `title_backdrop_portrait.png` + `title_logo.png` + `anim_pinball_spin.png` (frame 0) + `menu_fx.png` | 2026-12-25 | `1290x2796` | RGB | `68172a7d1b012f50fe2f3e53a8627f55add8f68ab17265dc2a60f6abd60b7ca3` | **Used** — iPhone static full-bleed Conservatory launch screen (`iphoneAsset`, `#070B1E` edge framing). |
| `launch_screen_landscape.png` | Composited from `title_backdrop.png` + `title_logo.png` (`0.48x` width) + `anim_pinball_spin.png` (frame 0) + `menu_fx.png` | 2026-12-25 | `2732x2048` | RGB | `97ff6cc584721502a6823aa757c56bd06671feb831255f5f27762654707f9456` | **Used** — iPad static full-bleed Conservatory launch screen (`ipadAsset`, centered `[0.5, 0.5]`, star-safe on upright 11-inch iPad). |

### Well-Free Matte Single-Row Upright Control Trays (`interface/`, v5.12)

Generated on **2026-12-25** via `gemini-nano-banana-3` (`thinkingLevel=HIGH`, 2K native 8-bit transparent RGBA, `21:9` aspect, referenced from each skin's existing control hardware material palette with all 5 recessed button wells removed completely into one calm flat matte brushed charcoal faceplate framed strictly by a slim outer themed perimeter rail):

| Master (`interface/`) | Exported Target (`tools/art/interface/export/`) | Model | Date | Size | Mode | SHA-256 | Status / Notes |
|---|---|---|---|---|---|---|---|
| `hud_deck_flat_abyss.png` | `abyss_carnival/hud_deck.png` | `gemini-nano-banana-3` | 2026-12-25 | `3061x1312` | RGBA | `79ba561b045f23490afe514f2ec811062f531a969cc1ce965400b45671aefdb3` | **Used** — Sleek matte dark slate-charcoal single-row control tray with slim antique-brass & smoked-steel corner brackets (zero wells). |
| `hud_deck_flat_molten.png` | `molten_sugar_kingdom/hud_deck.png` | `gemini-nano-banana-3` | 2026-12-25 | `3061x1312` | RGBA | `3aebaa12a8be697c9f909da8631471cde37258bbda3f0a31cddf97cd376d7bed` | **Used** — Sleek matte volcanic charcoal-iron single-row control tray with slim hammered antique-copper perimeter molding (zero wells, zero magma cracks). |
| `hud_deck_flat_neon.png` | `neon_monster_jam/hud_deck.png` | `gemini-nano-banana-3` | 2026-12-25 | `3061x1312` | RGBA | `73ff8ff8d1b9f8895917ad9d4aa66197816e0882eda4a29588e0c5d3a412f344` | **Used** — Sleek matte black anodized road-case single-row control tray with slim riveted brushed-titanium rails & subtle far-edge caution ticks (zero wells). |
| `hud_deck_flat_flight.png` | `flight_academy/hud_deck.png` | `gemini-nano-banana-3` | 2026-12-25 | `3061x1312` | RGBA | `776f6f7c1d123f545e89421a3c142b912ead0298247244478dbf523880b8d79b` | **Used** — Sleek stealth-charcoal anodized single-row control tray with slim chamfered gunmetal-titanium perimeter rails (zero wells). |

### Sculpted Desktop Keyboard Help Plates (`interface/`, v5.13)

Generated on **2026-12-25** via `gemini-nano-banana-3` (`thinkingLevel=HIGH`, 2K native 8-bit transparent RGBA, `16:9` aspect, referenced from each table's `hud_panel.png` hardware materials, smooth pitch-dark smoked-glass interior with slim themed riveted outer frame, zero baked text):

| Master (`interface/`) | Exported Target (`tools/art/interface/export/`) | Model | Date | Size | Mode | SHA-256 | Status / Notes |
|---|---|---|---|---|---|---|---|
| `hud_key_plate_molten.png` | `molten_sugar_kingdom/hud_key_plate.png` | `gemini-nano-banana-3` | 2026-12-25 | `2720x1530` | RGBA | `bfeb207f0f30f7876867b2174a786a277229a211c176d7827e65955c645d4045` | **Used** — Hammered antique-copper riveted nameplate framing pitch-dark volcanic obsidian glass for Molten Sugar Kingdom's desktop key legend. |
| `hud_key_plate_neon.png` | `neon_monster_jam/hud_key_plate.png` | `gemini-nano-banana-3` | 2026-12-25 | `2720x1530` | RGBA | `8878509fb8eba1892ab3969267a35f7c92b231ea1752df05dfd4b939ae42a6fe` | **Used** — Riveted brushed-titanium road-case nameplate with electric-blue inner LED rim hairline framing pitch-dark obsidian glass for Voltage Fang Festival's desktop key legend. |

### Clean-Glass & Matte-Control-Bay Tall Cabinets (`interface/`, v5.15)

Generated on **2026-12-25** via `gemini-nano-banana-3` (`thinkingLevel=HIGH`, 2K native 8-bit transparent RGBA, `9:16` aspect, referenced from each table's tall scoreboard cabinet to unify Molten Sugar Kingdom's lower obsidian display window and replace decorative switches/gauges/knobs in the bottom plinth of both Molten and Voltage cabinets with calm, recessed matte dark control bays):

| Master (`interface/`) | Exported Target (`tools/art/interface/export/`) | Model | Date | Size | Mode | SHA-256 | Status / Notes |
|---|---|---|---|---|---|---|---|
| `hud_panel_molten_clean.png` | *(intermediate)* | `gemini-nano-banana-3` | 2026-12-25 | `1530x2720` | RGBA | `f83d19cc49892383979882d243a29183fc219d345639b38fb909681281f77602` | **Superseded (intermediate)** — Removed vertical copper mullion in Molten's 3rd lower window; used as reference for `hud_panel_molten_v2.png`. |
| `hud_panel_molten_v2.png` | `molten_sugar_kingdom/hud_panel.png` | `gemini-nano-banana-3` | 2026-12-25 | `1530x2720` | RGBA | `9a981ed506c0082067bbc305033e502c0c33776be42697cce15726734f0a3cd2` | **Used** — Molten Sugar Kingdom tall cabinet with unified full-height obsidian glass in the 3rd window and a clean recessed matte charcoal-iron bottom control bay (zero fake switches/dials/levers). |
| `hud_panel_neon_v2.png` | `neon_monster_jam/hud_panel.png` | `gemini-nano-banana-3` | 2026-12-25 | `1530x2720` | RGBA | `4ae8b9b297f8b768329c93dc69c9a261053d190adfc2c68e9199693df6a04500` | **Used** — Voltage Fang Festival tall cabinet with a clean recessed matte black road-case bottom control bay (zero fake amp knobs/switches/jacks). |

### Vertical Side Control Pods & Matched Molten Flippers (`interface/`, v5.16)

Generated on **2026-12-25** via `gemini-nano-banana-3` (`thinkingLevel=HIGH`, 2K native 8-bit transparent RGBA):

| Master (`interface/`) | Exported Target (`tools/art/interface/export/`) | Model | Date | Size | Mode | SHA-256 | Status / Notes |
|---|---|---|---|---|---|---|---|
| `hud_deck_side_abyss.png` | `abyss_carnival/hud_deck_side.png` | `gemini-nano-banana-3` | 2026-12-25 | `1752x2336` | RGBA | `396a0ce64a1b5048646aaefb2ab751bfbcb32b6453e988646235b13b350b1e6b` | **Used** — Vertical 3:4 matte dark slate-charcoal side control pod with slim antique-brass perimeter rails for landscape left-wing controls (zero wells). |
| `hud_deck_side_molten.png` | `molten_sugar_kingdom/hud_deck_side.png` | `gemini-nano-banana-3` | 2026-12-25 | `1752x2336` | RGBA | `fd7d145b76ce3f5a7c7b555baa31f978f62193834507b1b561d9b6c8ef213630` | **Used** — Vertical 3:4 matte volcanic charcoal-iron side control pod with slim hammered antique-copper perimeter rails for landscape left-wing controls (zero wells). |
| `hud_deck_side_neon.png` | `neon_monster_jam/hud_deck_side.png` | `gemini-nano-banana-3` | 2026-12-25 | `1752x2336` | RGBA | `a4a230101afab6e0d2901257112b78ab9028a53b2d957e867d360ed882500313` | **Used** — Vertical 3:4 matte black anodized road-case side control pod with slim riveted titanium rails & corner caution ticks for landscape left-wing controls (zero wells). |
| `molten_ctrl_flip_left_normal_v2.png` | `molten_sugar_kingdom/ctrl_flip_left_normal.png` | `gemini-nano-banana-3` | 2026-12-25 | `2496x1664` | RGBA | `219377210d1e4ec2ab624698de8750d2ed35e3b0f4efb1e6945e49054e9b3372` | **Used** — Ornate scrollwork hammered-copper lava-orange Left Flipper mirror-matched to `ctrl_flip_right_normal.png`. |
| `molten_ctrl_flip_left_pressed_v2.png` | `molten_sugar_kingdom/ctrl_flip_left_pressed.png` | `gemini-nano-banana-3` | 2026-12-25 | `2496x1664` | RGBA | `eab23f70a476df41a8beed6d7a07d1d8db82586e338085852b9941d7b2c74231` | **Used** — Pixel-locked (`1.0000` outline IoU) glowing lava-orange pressed state of Molten Left Flipper (zero vertical shift). |
| `molten_ctrl_flip_right_pressed_v2.png` | `molten_sugar_kingdom/ctrl_flip_right_pressed.png` | `gemini-nano-banana-3` | 2026-12-25 | `2496x1664` | RGBA | `6d466fb6e2c8213378bcbc6649014152fbc246a7bcfd42a1780dd4b626f0acac` | **Used** — Pixel-locked (`1.0000` outline IoU) blazing hot berry-pink pressed state of Molten Right Flipper (preserves berry-pink identity). |

### Flight Academy Sculpted Gameplay HUD & `BUMP` Control (`interface/menus/flight_academy/`)

| Master (`interface/menus/flight_academy/`) | Model | Size | Mode | SHA-256 (prefix) | Status / Notes |
|---|---|---|---|---|---|
| `hud_strip.png` | `gemini-nano-banana-3` | `3061x1312` | RGBA | `52b0495733c555ff` | **Used** — Ultra-slim anodized titanium & brass aviation scoreboard visor. |
| `hud_panel_v2.png` | `gemini-nano-banana-3` | `1530x2720` | RGBA | `b4689494c39a6093` | **Used** — 4-bay aviation telemetry panel with wing-free faceted sapphire crystal prism crest & 6 sortie lamp sockets. |
| `hud_deck.png` | `gemini-nano-banana-3` | `2720x1530` | RGBA | `0f695e37328289ca` | **Superseded (v5.12)** — Replaced by well-free flat matte single-row tray `hud_deck_flat_flight.png`. |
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

All shared menu audio assets were generated on **2026-12-24** via Google's `gemini-omni-1.2-flash` (48 kHz foley), `lyria-4` (48 kHz acoustic conservatory ensembles and beat-locked seamless music loops), and `gemini-3.8-flash-tts` (unified dual-voice announcer callouts: `Enceladus` -> Conservatory Titan `Enceladus-MA`, `Schedar` -> Arena Hype Master `Schedar-MA`, processed unmodified via `../tables/announcer_chain.py`). **The sounds are AI-made with Google models, not recorded with a microphone.** Mastered deterministically into 65 48 kHz 16-bit stereo PCM WAV files (2 calibrated music loops + 51 SFX takes across 24 menu events + 1 seamless loading loop + 11 announcer voice files across 10 menu events) via `tools/art/interface/make_menu_audio.py`. The script adds calculated overtones and short reflections to some effects. Zero third-party samples; zero audio files shared with any table or the classic game.

| Exported File (`audio/`) | Role | Model | Date | Raw Source Take(s) | Duration | SHA-256 (Exported WAV) |
|---|---|---|---|---|---|---|
| `music_menu_theme.wav` | Music Loop | `lyria-4` | 2026-12-24 | `music_menu_theme_raw.wav` | 34.909 s | `36cac276b60523fb79537e97d2c1302065d01ed99a7f199fb584a5c6317c30a4` |
| `music_table_select.wav` | Music Loop | `lyria-4` | 2026-12-24 | `music_table_select_raw.wav` | 32.000 s | `407799022132d54314c82dc135032bcdc72144d47ff5a87ebe85ebd8004210c4` |
| `sfx_title_intro.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `foley_crystal_chimes.wav`, `foley_velvet_page_glass.wav`, `lyria_title_intro.wav` | 1.65 s | `ba70e3d9bd4d99a355c164f8e307ad03ad16fe54c4cd1697538ea221f49031e5` |
| `sfx_focus_move.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `foley_crystal_chimes.wav`, `foley_micro_clicks.wav`, `lyria_ui_chimes.wav` | 0.12 s | `834e01d48c456835d176c196a6b04afef133bb204e4f99ec2caa6298dfda5ccf` |
| `sfx_focus_move_2.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `foley_crystal_chimes.wav`, `foley_micro_clicks.wav`, `lyria_ui_chimes.wav` | 0.12 s | `c4cc6f5f054fe5da6b40d91761f659e418d2826b1bc83de82d0162a06af8c791` |
| `sfx_focus_move_3.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `foley_crystal_chimes.wav`, `foley_micro_clicks.wav`, `lyria_ui_chimes.wav` | 0.12 s | `43b545d3fcc33f6b470aff62b5440b4c9f7fb8529114c6fd5bd143cdb0fd9a34` |
| `sfx_page_turn.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `foley_page_slides_v2.wav`, `foley_velvet_page_glass.wav`, `lyria_ui_chimes.wav` | 0.31 s | `171ce293511251743006c3100d520aa43a0c9d9903a3d600e25384a09d931d63` |
| `sfx_page_turn_2.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `foley_page_slides_v2.wav`, `foley_velvet_page_glass.wav`, `lyria_ui_chimes.wav` | 0.31 s | `25e4e21fe83f90fc101dd246177a080fa103a75e952bffcecf2f8fd7cbdace2d` |
| `sfx_page_turn_3.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `foley_page_slides_v2.wav`, `foley_velvet_page_glass.wav`, `lyria_ui_chimes.wav` | 0.31 s | `166e40e9830ae89de13a2b8bffc40b7f88b4e0d4ad98d0c8ce8a8e57c8563d32` |
| `sfx_table_switch.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `foley_crystal_chimes.wav`, `foley_glass_carousel.wav`, `lyria_ui_chimes.wav` | 0.36 s | `f3d2c288bea95ef586b38705a6009077ca7824edc7af5a212e603849e733b2d6` |
| `sfx_table_switch_2.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `foley_crystal_chimes.wav`, `foley_glass_carousel.wav`, `lyria_ui_chimes.wav` | 0.36 s | `cf966a9845c61ffc5fe05512e78f9e10b3aa0ab618ace25c469d243de7e340cd` |
| `sfx_table_switch_3.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `foley_crystal_chimes.wav`, `foley_glass_carousel.wav`, `lyria_ui_chimes.wav` | 0.36 s | `02e2af4a234030c5eb7de34aa28848c9fce23d3dc0f13c085325fe53f361a116` |
| `sfx_button_confirm.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `foley_arcade_buttons.wav`, `foley_crystal_chimes.wav`, `lyria_ui_chimes.wav` | 0.20 s | `42d80a0afb92997c99fad683e4663b66d1fc9367c7584ee1ed208fe5d2c7395f` |
| `sfx_button_confirm_2.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `foley_arcade_buttons.wav`, `foley_crystal_chimes.wav`, `lyria_ui_chimes.wav` | 0.20 s | `860de03da81cfef7d14b43720bab0a83354b321a84ba6099accb470bfa57101e` |
| `sfx_button_confirm_3.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `foley_arcade_buttons.wav`, `foley_crystal_chimes.wav`, `lyria_ui_chimes.wav` | 0.19 s | `3522fee9b7f56cb9d5249e2e0160abe54b37d7e43b898cfc438ddd600cf4f1a7` |
| `sfx_play_start.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `foley_carousel_wood.wav`, `foley_crystal_chimes.wav`, `lyria_high_score.wav` | 1.44 s | `e42fc21f58d1ee465acacba5b6ee45c7ccf28e1255a7c4c9a7681a958c250670` |
| `sfx_back_close.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `foley_crystal_chimes.wav`, `foley_micro_clicks.wav`, `lyria_ui_chimes.wav` | 0.22 s | `ea896012d1ddf7c3cdda6b260c26c4dd57db3c9c4dfb718bc443b70acdd9e607` |
| `sfx_back_close_2.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `foley_crystal_chimes.wav`, `foley_micro_clicks.wav`, `lyria_ui_chimes.wav` | 0.22 s | `919b4605dd4126079f27c514de32ad2917b672dbd5c4991185ef60b2cd119ef1` |
| `sfx_back_close_3.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `foley_crystal_chimes.wav`, `foley_micro_clicks.wav`, `lyria_ui_chimes.wav` | 0.22 s | `8ab6722ef070847453a0334e4220494da3fd2330bda4c45138b122d46bf15d50` |
| `sfx_toggle_on.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `foley_arcade_buttons.wav`, `foley_crystal_chimes.wav`, `foley_toggles_switches.wav`, `lyria_ui_chimes.wav` | 0.18 s | `f38df512b7ab4da97506214e770f1428445877c841bcc345e99cbf6540468287` |
| `sfx_toggle_on_2.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `foley_arcade_buttons.wav`, `foley_crystal_chimes.wav`, `foley_toggles_switches.wav`, `lyria_ui_chimes.wav` | 0.18 s | `1900b8dc9d42c275044e0700a9ee861f57ef9071f34893da77ba25332c11a3e4` |
| `sfx_toggle_on_3.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `foley_arcade_buttons.wav`, `foley_crystal_chimes.wav`, `foley_toggles_switches.wav`, `lyria_ui_chimes.wav` | 0.18 s | `d35fe40482906124d4f0b51a6eabb2e225df285335a2111200fefa4aa832ea96` |
| `sfx_toggle_off.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `foley_carousel_wood.wav`, `foley_crystal_chimes.wav`, `foley_toggles_switches.wav`, `lyria_ui_chimes.wav` | 0.20 s | `c7dffcec4dff5aa7e03243bb8842bddd8b1cdc52c0716a4c20bbafc1f652f9d5` |
| `sfx_toggle_off_2.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `foley_carousel_wood.wav`, `foley_crystal_chimes.wav`, `foley_toggles_switches.wav`, `lyria_ui_chimes.wav` | 0.20 s | `59dfc03629d6bccf527e20378703e92db737188d1596a40ce0597a9cd4c59047` |
| `sfx_toggle_off_3.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `foley_carousel_wood.wav`, `foley_crystal_chimes.wav`, `foley_toggles_switches.wav`, `lyria_ui_chimes.wav` | 0.20 s | `395ddcc17ca7b083f31219c1df49a287b5b646b5fd8cedc3368226c2825f71f9` |
| `sfx_volume_step.wav` | SFX | `gemini-omni-1.2-flash` | 2026-12-24 | `foley_crystal_chimes.wav`, `foley_detents_reels.wav` | 0.18 s | `39f5666125d7cf5574da3925cf673a7367a005acabaf5b559543e04b3f151970` |
| `sfx_volume_step_2.wav` | SFX | `gemini-omni-1.2-flash` | 2026-12-24 | `foley_crystal_chimes.wav`, `foley_detents_reels.wav` | 0.18 s | `6a1178e54831e35864d346b0a7e3a44617da169157cc376923c7d6b497d60d2e` |
| `sfx_volume_step_3.wav` | SFX | `gemini-omni-1.2-flash` | 2026-12-24 | `foley_crystal_chimes.wav`, `foley_detents_reels.wav` | 0.18 s | `cf195b11a53cfc23a3fa632ab9bd03119bac4f1578544415336fa02dcc629233` |
| `sfx_disabled_bump.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `foley_carousel_wood.wav`, `foley_micro_clicks.wav`, `lyria_game_over_clean.wav` | 0.20 s | `9f683729074351f136de10e2f12b809cadcc221170cd7a36efbfe502d391a898` |
| `sfx_disabled_bump_2.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `foley_carousel_wood.wav`, `foley_micro_clicks.wav`, `lyria_game_over_clean.wav` | 0.21 s | `07082e54dc758d6bbb0c99dc11a94573dd3ea6375c35455275d5b3f910a84eca` |
| `sfx_disabled_bump_3.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `foley_carousel_wood.wav`, `foley_micro_clicks.wav`, `lyria_game_over_clean.wav` | 0.20 s | `12aaf90ed3d5c80aa956dc7c6d0131b5d1d5d12b95b383736029305c4c600899` |
| `sfx_warning_arm.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `foley_crystal_chimes.wav`, `foley_detents_reels.wav`, `lyria_ui_chimes.wav` | 0.42 s | `0c13a55051a24365e6cc7571b8de9a0f5944e919ba9915da505f890464463d50` |
| `sfx_warning_arm_2.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `foley_crystal_chimes.wav`, `foley_detents_reels.wav`, `lyria_ui_chimes.wav` | 0.42 s | `65db50184b71db3f8976b09d0e32c30b95683cec6f9210fd86d3d00dd1ee209f` |
| `sfx_reset_confirmed.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `foley_carousel_wood.wav`, `foley_velvet_page_glass.wav`, `lyria_ui_chimes.wav` | 0.68 s | `753e28443981c65fd5825ddcea05161c6cd908994adaffe137a9bb49e8f4fb90` |
| `sfx_pause_open.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `foley_shutter_wings.wav`, `foley_velvet_page_glass.wav`, `lyria_ui_chimes.wav` | 0.44 s | `ce9d8558862c828314aa9093203521fbe66a61a5d53238fac7d6b66e450e5df0` |
| `sfx_pause_open_2.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `foley_shutter_wings.wav`, `foley_velvet_page_glass.wav`, `lyria_ui_chimes.wav` | 0.44 s | `c0d3fb6f226c50907c1560f6220569272cb06fde103943f0f3f0db4f6be5a172` |
| `sfx_pause_resume.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `foley_crystal_chimes.wav`, `foley_micro_clicks.wav`, `foley_velvet_page_glass.wav`, `lyria_ui_chimes.wav` | 0.40 s | `cf0c91457607b0210f2db3b37c4a83110d6992fd7824a0ad9507481000af4a59` |
| `sfx_pause_resume_2.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `foley_crystal_chimes.wav`, `foley_micro_clicks.wav`, `foley_velvet_page_glass.wav`, `lyria_ui_chimes.wav` | 0.40 s | `5674cab29f575e30c35944a235cd10e62cb7725a2a01c49a9690f3770f00b091` |
| `sfx_initials_step.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `foley_detents_reels.wav`, `lyria_ui_chimes.wav` | 0.12 s | `8acac0149b8e5c1bb1c96ef5be8c4660f27b798f613ec337b2253bd136925618` |
| `sfx_initials_step_2.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `foley_detents_reels.wav`, `lyria_ui_chimes.wav` | 0.12 s | `cfc304c7a293c5db7fa7270a67f51cb526dfb82c4dda1593cf3eb2525dd92aa9` |
| `sfx_initials_step_3.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `foley_detents_reels.wav`, `lyria_ui_chimes.wav` | 0.12 s | `a0068023d67a230a4ea8a2b6841f202f1c97f110b4c74e120628a126b599ac0c` |
| `sfx_initials_lock.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `foley_detents_reels.wav`, `foley_velvet_page_glass.wav`, `lyria_rank_up.wav` | 0.95 s | `c76841b7b5a7a222e0e5b061b592a1bc1227c2f84bb865de6a980b8783744fed` |
| `sfx_new_high_score.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `foley_crystal_chimes.wav`, `foley_velvet_page_glass.wav`, `lyria_high_score.wav` | 1.85 s | `c56cdb7a10cb2bbe9db290563ea02c76f2a28f1d4f6f59ada2e93fcaa9e9b587` |
| `sfx_rank_up.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `foley_crystal_chimes.wav`, `lyria_rank_up.wav` | 1.55 s | `3965f7739c084161dfdb2db5e5aad140d3f6feefcea76eed0ed717ce5119b707` |
| `sfx_game_over_curtain.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `foley_shutter_wings.wav`, `foley_velvet_page_glass.wav`, `lyria_game_over_clean.wav` | 1.65 s | `94e6b4837ac49dab92f987e84ca323071dfe8c6c2e70e2acd3c560ba92ef5ca0` |
| `sfx_error_alert.wav` | SFX | `gemini-omni-1.2-flash` | 2026-12-24 | `foley_carousel_wood.wav`, `foley_error_alert.wav`, `foley_micro_clicks.wav` | 0.46 s | `67988e0c46b30157bf7e9e083e943d58ee372ca31b77cb5f4c933197fd63390f` |
| `sfx_error_alert_2.wav` | SFX | `gemini-omni-1.2-flash` | 2026-12-24 | `foley_carousel_wood.wav`, `foley_error_alert.wav`, `foley_micro_clicks.wav` | 0.46 s | `5fbd237c6133931d752d1845d5c720d2c008eb86a4371c9e246611581b6cd5e9` |
| `sfx_transition_curtain.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `foley_page_slides_v2.wav`, `foley_velvet_page_glass.wav`, `lyria_ui_chimes.wav` | 0.58 s | `9b4f0220ddfd05646bb8c042108653913d0798fceb0bbf80ade141dccf010672` |
| `sfx_transition_curtain_2.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `foley_velvet_page_glass.wav`, `lyria_ui_chimes.wav` | 0.58 s | `c4c364925b8d503648479adebed25ef25456e72e736913c5a66d078cbce3ada9` |
| `sfx_transition_wings_close.wav` | SFX | `gemini-omni-1.2-flash` | 2026-12-24 | `foley_arcade_buttons.wav`, `foley_shutter_wings.wav` | 0.58 s | `190ff13ebc5462c9d7d0cee5b95ab09cc47352913c7caf61e80530473ec0666e` |
| `sfx_transition_wings_close_2.wav` | SFX | `gemini-omni-1.2-flash` | 2026-12-24 | `foley_arcade_buttons.wav`, `foley_shutter_wings.wav` | 0.58 s | `27cae35c4ed87c37bb0171d313e10919ee3e3c390efd90023602ce07fcbb31b5` |
| `sfx_transition_wings_open.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `foley_shutter_wings.wav`, `foley_velvet_page_glass.wav`, `lyria_ui_chimes.wav` | 0.56 s | `101240d877dccf46110e6d5c6088e650db4392d5f2b719794f31db4e6e94ad7b` |
| `sfx_transition_wings_open_2.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `foley_crystal_chimes.wav`, `foley_shutter_wings.wav`, `lyria_ui_chimes.wav` | 0.56 s | `11738d97930403d7661c077a2ffa9168399700801f2c9f0d2f702a49c98e69f1` |
| `sfx_loading_spin.wav` | Loop SFX | `gemini-omni-1.2-flash` | 2026-12-24 | `foley_chrome_pinball_spin.wav` | 2.00 s | `1fcfcbdad2d7d7205c59dd92648447f625428ebd357b06ca91c51a3c069144ac` |
| `vo_multiball_academy_titan.wav` | Announcer Voice (Conservatory Titan (Enceladus-MA)) | `gemini-3.8-flash-tts` | 2026-12-24 | `menus_titan_1_raw.wav` | 2.18 s | `5478b8d900049f6f6f7d43335abe4c6c9bf970cf9b288b21aa30ce5ed3f555ac` |
| `vo_multiball_academy_hype.wav` | Announcer Voice (Arena Hype Master (Schedar-MA)) | `gemini-3.8-flash-tts` | 2026-12-24 | `menus_hype_1_raw.wav` | 2.08 s | `f95707ffebfeb8ad959d658094acf855880f904f432a4a49d1a4844428cef1f5` |
| `vo_select_table.wav` | Announcer Voice (Conservatory Titan (Enceladus-MA)) | `gemini-3.8-flash-tts` | 2026-12-24 | `menus_titan_retake_raw.wav` | 1.70 s | `092f801efa630efee777c6d173e881383124b76524032b82a7b35849676e6972` |
| `vo_table_flight_academy.wav` | Announcer Voice (Conservatory Titan (Enceladus-MA)) | `gemini-3.8-flash-tts` | 2026-12-24 | `menus_titan_retake_raw.wav` | 1.57 s | `24944261d282fed00e1a4630ab6e0a2aa5eaf35ee1ca18179aac6ec95c8f8778` |
| `vo_table_abyss_carnival.wav` | Announcer Voice (Conservatory Titan (Enceladus-MA)) | `gemini-3.8-flash-tts` | 2026-12-24 | `sig_titan_raw.wav` | 2.27 s | `2fd7d0a758901c58ec2027ddb13e6ba2f22936443d52d9a7d7dd1bc9582e305c` |
| `vo_table_molten_sugar_kingdom.wav` | Announcer Voice (Conservatory Titan (Enceladus-MA)) | `gemini-3.8-flash-tts` | 2026-12-24 | `sig_titan_raw.wav` | 2.58 s | `d653b83aa9f014eb851471756f18027764917722acaab32bc3d36c6ef28de9c3` |
| `vo_table_voltage_fang_festival.wav` | Announcer Voice (Conservatory Titan (Enceladus-MA)) | `gemini-3.8-flash-tts` | 2026-12-24 | `sig_titan_raw.wav` | 2.62 s | `a3b6715a31ce8b885c7bc6b894a7d69ab3407b5259321decb3acf5388480aa32` |
| `vo_play_ball.wav` | Announcer Voice (Arena Hype Master (Schedar-MA)) | `gemini-3.8-flash-tts` | 2026-12-24 | `menus_hype_1_raw.wav` | 1.64 s | `1fe9a62d11461e3934ca7d834750376694702432d5a7abbea059976350991acd` |
| `vo_new_high_score.wav` | Announcer Voice (Arena Hype Master (Schedar-MA)) | `gemini-3.8-flash-tts` | 2026-12-24 | `menus_hype_1_raw.wav` | 2.02 s | `47cb30aae28883513f9b61f93c637e183a5ad172a6afb7b4083692ff755b09aa` |
| `vo_rank_up.wav` | Announcer Voice (Arena Hype Master (Schedar-MA)) | `gemini-3.8-flash-tts` | 2026-12-24 | `menus_hype_1_raw.wav` | 1.15 s | `92e926fa3eea1cfad2fdb04c39d6fb0ab9b10b9f8ab22ce80da81de3a4e7383c` |
| `vo_game_over.wav` | Announcer Voice (Conservatory Titan (Enceladus-MA)) | `gemini-3.8-flash-tts` | 2026-12-24 | `menus_titan_retake_raw.wav` | 1.26 s | `cceec90454142f020077656f60146aa78283df3c714125874b15edc657b45bdb` |

#### External Archived Raw AI Takes Referenced Above

| Raw Take (Archived Outside Git) | Model | Date | SHA-256 (prefix) | Exported Menu WAVs Built From This Take |
|---|---|---|---|---|
| `music_menu_theme_raw.wav` | `lyria-4` | 2026-12-24 | `a9674085c8bda185` | `music_menu_theme.wav` |
| `music_table_select_raw.wav` | `lyria-4` | 2026-12-24 | `99c08337480a34e0` | `music_table_select.wav` |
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
| `menus_titan_1_raw.wav` | `gemini-3.8-flash-tts` | 2026-12-24 | `9b9a2d4692001ee2` | `vo_multiball_academy_titan.wav` |
| `menus_titan_retake_raw.wav` | `gemini-3.8-flash-tts` | 2026-12-24 | `c7351a5bd7e70581` | `vo_select_table.wav`, `vo_table_flight_academy.wav`, `vo_game_over.wav` |
| `sig_titan_raw.wav` | `gemini-3.8-flash-tts` | 2026-12-24 | `9f6367bd97af8201` | `vo_table_abyss_carnival.wav`, `vo_table_molten_sugar_kingdom.wav`, `vo_table_voltage_fang_festival.wav` |
| `menus_hype_1_raw.wav` | `gemini-3.8-flash-tts` | 2026-12-24 | `e4c86b68b16781cd` | `vo_new_high_score.wav`, `vo_rank_up.wav`, `vo_play_ball.wav`, `vo_multiball_academy_hype.wav` |

Archived unused/superseded menu takes (kept outside git, not referenced by any active WAV): `foley_spin_loop_v2.wav` (`e86ce0639a27f02b`, `gemini-omni-1.2-flash`, 2026-12-24); `lyria_game_over.wav` (`7964217613b5dd6f`, `lyria-4`, 2026-12-24); `lyria_play_start.wav` (`40381cf710bdba12`, `lyria-4`, 2026-12-24).
