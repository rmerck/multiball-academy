# Voltage Fang Festival (`neon_monster_jam`): Image & Music Provenance

Every generated image and music master for **Voltage Fang Festival** (internal ID `neon_monster_jam` — used, reference-only, and rejected) is recorded below with its exact tag, status, model, dimensions, timestamp, SHA-256 hash, and verbatim prompt. High-resolution external masters live outside this public repository and are read by build scripts via `--masters-dir` or `PINBALL_ART_MASTERS`. The approved 4K style bible lives in `masters/style_bible.jpg`.

## Generation tooling

- **Images (paintings, transparent RGBA sprite sheets, overhead ramps, and UI skin):** Google Paid Gemini API (`gemini-nano-banana-3`), `thinkingLevel: HIGH`, `4K` for table/backglass/title/surround paintings and `2K`/`1K` native RGBA (`background: transparent`) for hardware sprites and UI controls.
- **Music loops:** Google Paid Gemini API (`lyria-4`), converted from untouched raw masters to exact 64-beat 48 kHz 16-bit stereo PCM WAV loops with equal-power loop crossfade (`0.00 dB` seam step, `14.35 MB` combined < 25 MB).
- **Sound effects (32 WAVs):** Deterministic Python DSP (`make_audio.py`), 48 kHz 16-bit stereo PCM WAV with 2 ms fade-in and 18 ms cosine tail fade-out (zero abrupt tails, zero shared sounds).
- **Originality & cleanliness review:** Every generated image was visually inspected before export for zero text/letters/numbers/logos (empty plaques on title & backglass so the final display name can be dropped in cleanly later), zero pearls/silver-ball lookalikes, zero real-world franchises or real pinball table reuse, and 1:1 alignment against `layout.json`.
- **Total `neon_*` API spend:** `$4.8910` (within `$20.00` cap).

## Generated assets

| # | Tag | File | Status | Model | Size / Aspect | Pixels / Bytes | Date (Local) | SHA-256 |
|---|---|---|---|---|---|---|---|---|
| 1 | `monster_sb_v2_2k` | `monster_sb_v2_2k.img` | **unused (ref)** | `gemini-nano-banana-3` | 2K (4:5) | 1817x2272 | 2026-12-24 10:42:21 | `29cc9309a349cd7e49833b249c805e9a99cafab63a92dd3b3e2ab8b81dd86c08` |
| 2 | `monster_sb_v1_2k` | `monster_sb_v1_2k.img` | **rejected** | `gemini-nano-banana-3` | 2K (4:5) | 1817x2272 | 2026-12-24 10:42:28 | `0b67e7f428ca7828ec5dd683bf7d25ca04262d6fd3b60829a209e8fb807d278a` |
| 3 | `monster_style_bible_4k` | `masters/style_bible.jpg` | **used** | `gemini-nano-banana-3` | 4K (4:5) | 3634x4544 | 2026-12-24 10:45:32 | `8a476047074233f4258009ea45cc2a794b2ca117e03c15547ebb0ad36b4603ea` |
| 4 | `neon_ball` | `ball_bright_chrome.png` | **used** | `gemini-nano-banana-3` | 1K (1:1) | 1024x1024 | 2026-12-24 15:56:07 | `b6689c30d4c32270eab8b685b203aa9053a325701c12ca938c1a7dd4eddfd038` |
| 5 | `neon_backglass_4k` | `backglass_master.jpg` | **used** | `gemini-nano-banana-3` | 4K (4:3) | 4672x3504 | 2026-12-24 15:56:17 | `cacec2c81d363cf01b9e7cea281cda2437fc17b98cc9c33711baca16765bcc13` |
| 6 | `neon_title_4k` | `title_master.jpg` | **used** | `gemini-nano-banana-3` | 4K (16:9) | 5440x3060 | 2026-12-24 15:56:23 | `3d9a516887813d1b39f329a5515af00f8c1fd7c32b44033d86ab42efa5b21cdc` |
| 7 | `neon_plunger` | `plunger_parts.png` | **used** | `gemini-nano-banana-3` | 2K (16:9) | 2720x1530 | 2026-12-24 15:56:25 | `bf25fa7303da81a7d295b8ec9c1a9495e4781a4a87b1de3a215705e669bb59b9` |
| 8 | `neon_flippers` | `flippers_3d.png` | **unused (ref)** | `gemini-nano-banana-3` | 2K (3:2) | 2496x1664 | 2026-12-24 15:56:25 | `04b83d54c1295839fb874e9face65ac628e6ae247902935004c38a2bdded5e4c` |
| 9 | `neon_surround_ipad_land_4k` | `surround_ipad_land.jpg` | **used** | `gemini-nano-banana-3` | 4K (4:3) | 4672x3504 | 2026-12-24 15:56:27 | `c638e92854fb590b4527d421518cb902d1ebab0b15384feeb0d55f8b67476d8b` |
| 10 | `neon_spinner` | `spinner_vinyl.png` | **used** | `gemini-nano-banana-3` | 2K (16:9) | 2720x1530 | 2026-12-24 15:56:29 | `30592e7c0c27aea53f304b8f4bf381087fc158e49c1cb876f190d0f0494e4012` |
| 11 | `neon_surround_ipad_4k` | `surround_ipad.jpg` | **used** | `gemini-nano-banana-3` | 4K (3:4) | 3504x4672 | 2026-12-24 15:56:30 | `960821c35df2bd0253e6ceb16fc2cd05892d147e57be9eaedbe98d32cc44b825` |
| 12 | `neon_surround_iphone_4k` | `surround_iphone.jpg` | **used** | `gemini-nano-banana-3` | 4K (9:16) | 3060x5440 | 2026-12-24 15:56:33 | `61661a18b1cc6c2fc20173d0c00495b901f799b2a66efb48d7f6c1c638a361cb` |
| 13 | `neon_slingshot` | `slingshot_right.png` | **rejected** | `gemini-nano-banana-3` | 2K (3:2) | 2496x1664 | 2026-12-24 15:56:34 | `3ebaf0e20c8c258f157ec35c77575d57fed822b5d20e05dd4f1a1881e694d76a` |
| 14 | `neon_music_main` | `audio_raw/music_main_raw.mp3` | **used** | `lyria-4` | audio | 4,505,792 B | 2026-12-24 15:56:41 | `ffec3e8da838720d8678f189bf9581605586297afb9c64573c6c9eb65a8e1a9f` |
| 15 | `neon_bumpers` | `bumper_drums.png` | **used** | `gemini-nano-banana-3` | 2K (16:9) | 2720x1530 | 2026-12-24 15:56:43 | `b6ad02f097de3b54c22845569f67f5d4220fca6d4522e70a5f37a577675a983b` |
| 16 | `neon_rollovers_targets` | `rollovers_and_targets.png` | **used** | `gemini-nano-banana-3` | 2K (3:2) | 2496x1664 | 2026-12-24 15:56:47 | `a9f16b3b4e2e9a0c4e84bdaeaaf1e49574744d9218c763d56c23085dac564584` |
| 17 | `neon_music_multiball` | `audio_raw/music_multiball_raw.mp3` | **used** | `lyria-4` | audio | 4,521,344 B | 2026-12-24 15:56:51 | `8c150c19e7c3acece74626978011cd3028f6439b4c385461bc5d47ae4f8407e8` |
| 18 | `neon_surround_mac_4k` | `surround_mac.jpg` | **used** | `gemini-nano-banana-3` | 4K (16:9) | 5440x3060 | 2026-12-24 15:56:51 | `54de6c7566aa65e089bd91c43059ce5e55e08b17690b2affa646a1d4b411dfe8` |
| 19 | `neon_music_wizard` | `audio_raw/music_wizard_raw.mp3` | **used** | `lyria-4` | audio | 4,259,840 B | 2026-12-24 15:56:54 | `7e0b64956869676c875a2fd5cf2b9f5af650ade9d93cd86818234b6e188b085c` |
| 20 | `neon_toy_kaiju` | `toy_kaiju_parts.png` | **used** | `gemini-nano-banana-3` | 2K (16:9) | 2720x1530 | 2026-12-24 15:56:59 | `db7af9d00cca0d1358dc3c37bfc273fcbb51707048e5882ed1e5f7134f55c761` |
| 21 | `neon_toy_turntable` | `toy_turntable_parts.png` | **used** | `gemini-nano-banana-3` | 2K (16:9) | 2720x1530 | 2026-12-24 15:57:12 | `96047333708f47f6b71215479ef4221dbdb1ccfb4258c14d9dd0a9d11e0d15d4` |
| 22 | `neon_deck_unlit_4k` | `deck_unlit.jpg` | **unused (ref)** | `gemini-nano-banana-3` | 4K (9:16) | 3060x5440 | 2026-12-24 15:57:13 | `bc207b103b0961f3b3686f3543bd05b4840c805fb39f44b60e9c0155a1759af2` |
| 23 | `neon_chars` | `chars_band.png` | **used** | `gemini-nano-banana-3` | 2K (1:1) | 2048x2048 | 2026-12-24 15:57:14 | `2179d635105ee2fc78513b3790659738ed611126a8ccbdebbc6b759591554588` |
| 24 | `neon_mechs` | `mechs_and_pick.png` | **used** | `gemini-nano-banana-3` | 2K (3:2) | 2496x1664 | 2026-12-24 15:57:15 | `37a73cd1b7b18c8c9d9f69eb032f69181490339c6bb13411a698e747fde70a35` |
| 25 | `neon_inserts` | `inserts_neon.png` | **used** | `gemini-nano-banana-3` | 2K (16:9) | 2720x1530 | 2026-12-24 15:57:17 | `64cbbf218f9b7cfdb68bac43b00a3a5c7d9ed143fa7645bba1a8cbfb4bd11a72` |
| 26 | `neon_toy_rising_pyro` | `toy_rising_pyro.png` | **used** | `gemini-nano-banana-3` | 2K (16:9) | 2720x1530 | 2026-12-24 15:57:26 | `3f4ba96026aa8f5833ba901eebfbe2c53ef27444ee4446c9786d158c3808f523` |
| 27 | `neon_fx` | `fx_and_flashers.png` | **used** | `gemini-nano-banana-3` | 2K (16:9) | 2720x1530 | 2026-12-24 15:57:42 | `06652f4546915cc50d951b11660778b222e969df3923ed58e2492de1458fbeb2` |
| 28 | `neon_ui_hud_strip` | `interface/neon_monster_jam/hud_strip.png` | **used** | `gemini-nano-banana-3` | 2K (8:1) | 5632x704 | 2026-12-24 15:57:50 | `5e8fae6c63d75881fc0601d7ae20f08e6ada92e9ddc593ec0a1b5a56d2b192b5` |
| 29 | `neon_rail_truss_left` | `rail_truss_left.png` | **used** | `gemini-nano-banana-3` | 2K (9:16) | 1530x2720 | 2026-12-24 15:57:51 | `6980fb232a7b50fa96bafac9dc7bda0d9511d8a7dfbcf94821ddf3b73f51e21a` |
| 30 | `neon_ramp_guitar_fretboard` | `ramp_guitar_fretboard.png` | **used** | `gemini-nano-banana-3` | 2K (1:1) | 2048x2048 | 2026-12-24 15:57:53 | `0f1a266e450ed92da2a6fe27dbe3742038a1ea76436c8e1b31cbe1f3b7ca13c8` |
| 31 | `neon_ramp_crowd_surf` | `ramp_crowd_surf.png` | **used** | `gemini-nano-banana-3` | 2K (2:3) | 1664x2496 | 2026-12-24 15:57:58 | `a83b3f1c7254c2fbdf62d748883d18036097ba5ba234cbb57b914348615ce623` |
| 32 | `neon_rail_truss_right` | `rail_truss_right.png` | **used** | `gemini-nano-banana-3` | 2K (9:16) | 1530x2720 | 2026-12-24 15:57:58 | `14db472f1b78bfdd2edc5c85ea32fd3cf95a228bd3a59b6e9e003058e8b63716` |
| 33 | `neon_ui_hud_panel` | `interface/neon_monster_jam/hud_panel.png` | **used** | `gemini-nano-banana-3` | 2K (9:16) | 1530x2720 | 2026-12-24 15:58:04 | `f1129f3d2434bb44e7b5978f79a2fe1d472c78e0a2bf93b053b094d2e7350edb` |
| 34 | `neon_ui_hud_deck` | `interface/neon_monster_jam/hud_deck.png` | **used** | `gemini-nano-banana-3` | 2K (16:9) | 2720x1530 | 2026-12-24 15:58:20 | `03fe0e83af2d9983638620386476c416bb5349488685ff0014b65dd9b8f65b1b` |
| 35 | `neon_ui_nudge_left_n` | `interface/neon_monster_jam/ctrl_nudge_left_normal.png` | **used** | `gemini-nano-banana-3` | 2K (1:1) | 2048x2048 | 2026-12-24 15:58:27 | `a9252747c0db35c4858cd037657e718d37481653a433f74f86323e030dc175ca` |
| 36 | `neon_ui_nudge_right_n` | `interface/neon_monster_jam/ctrl_nudge_right_normal.png` | **used** | `gemini-nano-banana-3` | 2K (1:1) | 2048x2048 | 2026-12-24 15:58:27 | `bb9078114e230fa8fbd00de4be4753ef4f720b39a107e3425c7e24f0cfa0d4db` |
| 37 | `neon_ui_launch_n` | `interface/neon_monster_jam/ctrl_launch_normal.png` | **used** | `gemini-nano-banana-3` | 2K (1:1) | 2048x2048 | 2026-12-24 15:58:32 | `98a7c25aa6cad9ddbb760a248f20173bf26aa1c2b6b903a5a7159d82d93bb186` |
| 38 | `neon_ui_flip_right_n` | `interface/neon_monster_jam/ctrl_flip_right_normal.png` | **used** | `gemini-nano-banana-3` | 2K (3:2) | 2496x1664 | 2026-12-24 15:58:34 | `7a350b98e4a65c759d9e7f36e0419d07c9390448a061c7e1cfab960c815ce44b` |
| 39 | `neon_ui_flip_left_n` | `interface/neon_monster_jam/ctrl_flip_left_normal.png` | **rejected** | `gemini-nano-banana-3` | 2K (3:2) | 2496x1664 | 2026-12-24 15:58:43 | `0211ad3e944edf798e2a475aa5188741eec4637cf9f0235a45a6439f0fd48f9e` |
| 40 | `neon_ui_pause_n` | `interface/neon_monster_jam/ctrl_pause_normal.png` | **used** | `gemini-nano-banana-3` | 2K (1:1) | 2048x2048 | 2026-12-24 15:59:08 | `52b470180d161373bddd188e80027a8cd30ef0763150308e2ca1c136f074cc1f` |
| 41 | `neon_ui_flip_left_n_v2` | `interface/neon_monster_jam/ctrl_flip_left_normal.png` | **used** | `gemini-nano-banana-3` | 2K (3:2) | 2496x1664 | 2026-12-24 16:07:30 | `e222d9d0147ad31c7f149338697a934877882f38257745c9814b092264fba838` |
| 42 | `neon_ui_nudge_left_p` | `interface/neon_monster_jam/ctrl_nudge_left_pressed.png` | **used** | `gemini-nano-banana-3` | 2K (1:1) | 2048x2048 | 2026-12-24 16:07:38 | `eecfce0ab22304297c9b19e36345bd4e811cf5fe230685f8f31be057f9945c4b` |
| 43 | `neon_ui_launch_p` | `interface/neon_monster_jam/ctrl_launch_pressed.png` | **used** | `gemini-nano-banana-3` | 2K (1:1) | 2048x2048 | 2026-12-24 16:07:39 | `d77e078ce235e824c25b481ad6cf2969cab9c53e3684909829200b0f8a2c61ee` |
| 44 | `neon_ui_flip_right_p` | `interface/neon_monster_jam/ctrl_flip_right_pressed.png` | **used** | `gemini-nano-banana-3` | 2K (3:2) | 2496x1664 | 2026-12-24 16:07:50 | `b264668c37de09cbabbc6e20a5c2c36c7733649e090bf63ccb086c78cb2eb302` |
| 45 | `neon_ui_nudge_right_p` | `interface/neon_monster_jam/ctrl_nudge_right_pressed.png` | **used** | `gemini-nano-banana-3` | 2K (1:1) | 2048x2048 | 2026-12-24 16:08:03 | `05283ab7ee46a796ffc53e3dde0fced5d69fbdf11bdb745e678bf9dbf396ca75` |
| 46 | `neon_slingshot_v2` | `slingshot_right_v2.png` | **used** | `gemini-nano-banana-3` | 2K (3:2) | 2496x1664 | 2026-12-24 16:08:20 | `38c5cdb31f85d5ec28a79490d1f7b349f5901f33423ab58b444c5fdf21ba16be` |
| 47 | `neon_ui_pause_p` | `interface/neon_monster_jam/ctrl_pause_pressed.png` | **used** | `gemini-nano-banana-3` | 2K (1:1) | 2048x2048 | 2026-12-24 16:08:25 | `2cb3e14a0dd87f05853b98e56744ffe5a363f6d92d8908689cdeb638a0f6fdde` |
| 48 | `neon_deck_unlit_final_4k` | `deck_unlit_final.jpg` | **used** | `gemini-nano-banana-3` | 4K (9:16) | 3060x5440 | 2026-12-24 16:08:58 | `8b93d6296f5bd15add45f37457cc97574db3cafcb2df6a204a6e9f546d63c4bb` |
| 49 | `neon_ui_flip_left_p` | `interface/neon_monster_jam/ctrl_flip_left_pressed.png` | **used** | `gemini-nano-banana-3` | 2K (3:2) | 2496x1664 | 2026-12-24 16:09:46 | `aded76da1fbac140a47480cd324d9b9a5383d0443668cf6e3cf9e5cb5f033984` |
| 50 | `neon_deck_lit_final_4k` | `deck_lit_final.jpg` | **used** | `gemini-nano-banana-3` | 4K (9:16) | 3060x5440 | 2026-12-24 16:09:53 | `133d50c50cd8795c8425a4eb3e46079b37094aa028acaa1574537b4abaad5c45` |
| 51 | `neon_flippers_v2` | `flippers_3d_v2.png` | **used** | `gemini-nano-banana-3` | 2K (16:9) | 2720x1530 | 2026-12-24 16:27:29 | `ac7c8942a71f143cf212730be7bc5b21d8544e36b2f1315e9826cef10e41de8a` |

## Prompts (verbatim)

### 1. `monster_sb_v2_2k` (unused (ref) — 2K style bible draft v2 (used as refinement ref for 4K final))

```text
An ultra-maximalist, eye-popping, hyper-saturated 4:5 vertical visual style bible for an original arcade pinball table themed "Neon Monster Jam" — an explosive rooftop kaiju rock festival blasting electric neon light across a dark midnight metropolis.

RENDERING FINISH (CRITICAL): Lineless early-1990s airbrushed concert-poster and arcade-cabinet painting merged seamlessly with hyper-glossy ray-traced 3D sculptures — NO black cartoon ink outlines, NO flat cel-shading, NO vector comic art! Dripping wet chrome reflections, candy-translucent glowing stage plastics, buzzing glass neon tubes, metallic glitter fireworks, intense volumetric searchlight beams, razor-sharp lens flares, and rich shadowed 3D depth. Consistent key lighting from the upper left everywhere, turbo-charged with multicolored concert strobes.

COMPOSITION ZONE BY ZONE (packed edge to edge, zero empty space):
- UPPER 62% (Dramatic Steep High-Angle Rooftop Concert Key Visual): Looking down onto an overcrowded rooftop rock stage bursting with glowing gear and wild original creatures against a dark indigo-black (#0A0616) neon skyline. Towering center-back roars REX DECIBEL, an original four-eyed purple-scaled (#8A00FF) and scarlet-crested (#FF173B) reptilian kaiju lead singer decked in mirror-chrome studded stage armor clutching a blazing yellow lightning microphone stand, its articulated chrome-hinged mouth wide open with fiery red-and-yellow floodlights blasting from its throat to swallow shots. Left side stacks angled gleaming chrome-and-hazard-yellow (#FFE600) concert amplifier cabinets with vibrating electric-blue (#00A8FF) speakers shooting concentric light rings and spark fountains. Upper-right spins a massive iridescent glossy vinyl record disc turntable framed by chrome lighting trusses and vivid magenta-purple lasers. Swooping across the arena are a glowing translucent electric-blue guitar-fretboard ramp and a chrome-and-crimson truss rail loop. Lower-left and lower-right crowd with high-energy bandmates in lineless airbrushed paint: an original cheerful furry blue three-eyed monster bassist on the left, a spiked yellow-mohawk horned monster drummer pounding glittering crimson drums on the right, glowing equalizer towers, rooftop spotlights, and tiny cheering monster crowd silhouettes holding neon glowsticks.
- LOWER 38% (Photoreal Top-Down Pinball Hardware & Material Bar beneath a gleaming hazard-stripe chrome stage truss):
  - Four straight top-down 3D hardware pieces: crimson-glitter drum-head bumper cap with chrome lugs, hazard-yellow tom bumper cap with star bolts, electric-blue neon-ring drum bumper cap, and a blazing faceted crimson concert-strobe flasher dome.
  - Beside them: an iridescent grooved miniature vinyl-record spinner disc, a translucent electric-blue fretboard ramp curve with chrome rails, a glossy lineless-airbrushed drummer-monster slingshot plastic with chrome bolts, and a smooth dark velvet-purple (#160F29) rooftop ball-lane sample holding a dazzling mirror-silver steel pinball surrounded by glowing lightning-bolt and guitar-pick inserts — proving fierce concert color with crystal-clear steel ball visibility.

PALETTE: Stage purple (#8A00FF), electric blue (#0099FF), hazard yellow (#FFE600), pyrotechnic crimson (#FF173B), laser violet (#C800FF), mirror chrome (#E0E8FF), midnight black-violet (#0A0616).

STRICT ORIGINALITY & CLEANLINESS: 100% original monsters and unbranded instruments. ABSOLUTELY NO text, NO words, NO letters, NO numbers, NO logos on amps or drums or guitars, NO three-claw-mark symbols, NO watermarks, NO comic outlines, NO recognizable movie or cartoon characters.
```

### 2. `monster_sb_v1_2k` (rejected — 2K style bible draft v1 (superseded by v2 -> 4K))

```text
An explosive, hyper-saturated, ultra-glossy 4:5 vertical art-direction style bible sheet for an original maximalist arcade pinball table themed "Neon Monster Jam" — a thunderous midnight rooftop rock-and-roll festival performed by an original band of punk-glam kaiju-sized creatures towering above a blazing neon skyline.

RENDERING FINISH (CRITICAL): Lineless, lush, painterly early-1990s airbrushed heavy-metal/arcade backglass illustration fused seamlessly with hyper-glossy photorealistic pre-rendered 3D stage toys — ZERO black ink outlines, ZERO comic-book lineart, ZERO flat cartooning! Every surface screams high-voltage concert excess: mirror-polished stage-truss chrome, translucent electric-colored acrylic plastics, blazing glass neon tubes, iridescent metallic glitter confetti, dramatic concert spotlight lens flares, pyrotechnic spark trails, intense laser bloom, and deep dramatic shadows. Strict consistent key light from the upper left throughout every element, blasted with electric purple, blue, hazard-yellow, and crimson stage strobes.

COMPOSITION ZONE BY ZONE (overstuffed edge to edge, zero empty space):
- UPPER 62% (Hero World & Centerpiece Showcase): A chaotic, electrifying midnight rooftop concert arena packed wall-to-wall with neon rigs, monster musicians, and pyrotechnics against deep velvet midnight-indigo (#0B0618) and dark purple-charcoal (#190E30) skyscrapers so every laser and spotlight pops violently. Center stage erupts REX DECIBEL, an original kaiju-sized punk-glam rock-vocalist monster rendered in hyper-detailed glossy 3D and airbrushed chrome: metallic ultraviolet-purple (#8A00FF) armored scales, blazing crimson (#FF173B) crystalline crest spikes, four fierce glowing hazard-yellow (#FFE600) eyes, gleaming chrome spiked cuffs, gripping a towering mirror-chrome lightning-bolt microphone stand while its huge mechanical hinged lower jaw drops wide open revealing blazing crimson-and-gold stage floodlights inside its throat for balls to shoot straight in! Flanking the left towers a massive angled wall of chrome-cornered concert amplifier cabinets striped with bold diagonal hazard-yellow (#FFE600) and gunmetal caution bands, pulsing with glowing electric-blue (#00A8FF) woofer cones and fountains of golden pyrotechnic sparks. Upper-right gleams a giant spinning glossy obsidian-and-electric-blue grooved vinyl turntable mounted beside illuminated chrome concert trusses and sweeping purple laser beams. Sweeping overhead across the scene are a translucent electric-blue glowing acrylic guitar-fretboard ramp and a blazing crimson-and-chrome stage-dive truss ramp. Crowding the lower-left and lower-right foreground in richly painted lineless 1990s airbrush glamour: an original wild three-eyed furry electric-blue monster bassist slapping a glowing chrome-and-neon bass guitar on the left; a horned hazard-yellow-mohawk monster drummer smashing glittering crimson drum shells on the right; rooftop vents wrapped in glowing neon cables, bursting confetti, and silhouettes of cheering tiny rooftop monster fans waving glowing lightsticks.
- LOWER 38% (Playfield Hardware, Material & Ball-Contrast Reference Bar beneath a mirror-chrome and diagonal hazard-yellow/purple neon truss divider): Three richly framed midnight-violet display bays rendered in photorealistic top-down 3D studio gloss with strict upper-left lighting:
  1. Left bay: Three circular drum-kit pinball pop bumper caps seen straight top-down — a metallic crimson-glitter snare drum cap (#FF173B) ringed with gleaming chrome tension lugs, a glossy hazard-yellow studio tom cap (#FFE600) with purple star bolts, and a translucent electric-blue bass-drum cap (#0088FF) pulsing with concentric neon LED rings, all with crisp specular glints and deep cast shadows.
  2. Center bay: A curved translucent electric-blue acrylic guitar-fretboard ramp piece and chrome wire rail crossing over a smooth matte midnight-violet (#150D26) rooftop stage-decking ball-lane swatch with subtle glowing purple equalizer grids (low fine noise, no blinding white speculars on the flat rolling path) carrying a hyper-reflective mirror-silver steel pinball that stands out effortlessly, flanked by glowing lightning-bolt, guitar-pick, and star lamp inserts (purple, electric blue, hazard yellow, crimson) and a blazing crimson faceted strobe flasher dome with lens flare.
  3. Right bay: A sculpted glossy triangular pinball slingshot acrylic plastic featuring lineless airbrushed artwork of the three-eyed electric-blue monster bassist and glowing neon amplifier sparks with chrome corner bolts, beside six glowing glossy stage-gel palette spheres in #8A00FF, #0099FF, #FFE600, #FF173B, #C800FF, and #150D26.

STRICT ORIGINALITY & CLEANLINESS: 100% original monsters, instruments, and stage rigs. ABSOLUTELY NO text, NO words, NO letters, NO numbers, NO band names, NO amplifier script logos, NO guitar brand logos, NO three-claw-mark emblems, NO trademarked symbols, NO watermarks, NO comic outlines, NO recognizable movie or cartoon monsters.
```

### 3. `monster_style_bible_4k` (used — final master)

```text
Upgrade and re-render the attached "Neon Monster Jam" style bible image at ultra-crisp 4K final quality, keeping the EXACT same explosive composition, zone layout, four-eyed purple-and-crimson kaiju singer on the rooftop stage, stacked hazard-yellow and chrome amplifier wall with glowing electric-blue speakers, spinning iridescent vinyl turntable and chrome lighting truss, swooping glowing electric-blue guitar-fretboard ramp and crimson truss rail, three-eyed furry electric-blue monster bassist on the left rooftop, horned yellow-mohawk monster drummer on the right rooftop, cheering monster crowd with glowsticks, hazard-stripe truss divider bar, and bottom hardware showcase — while dramatically elevating the rendering finish and applying two targeted refinements:

REFINEMENTS TO APPLY (keep everything else in the same layout):
1. REMOVE ALL BLACK INK OUTLINES AND COMIC-BOOK CONTOUR LINES completely. Replace every drawn dark outline with photorealistic lineless 3D sculpted form, wet mirror-chrome reflections, glossy metallic paint gradients, volumetric stage bloom, and lush seamless early-1990s airbrush concert-poster finish.
2. BACKGROUND SKYLINE ORIGINALITY: Replace the tall stepped spire skyscraper behind the amp stack on the upper left with purely original retro-futuristic octagonal/domed neon skyline towers with glowing purple and electric-blue vertical light strips — no real-world landmark building silhouettes.
3. CENTERPIECE JAW TOY CLARITY: Keep Rex Decibel's four gleaming yellow eyes, scarlet mohawk crest, studded chrome shoulder armor, and glowing lightning-bolt microphone stand, and make its wide-open jaw unmistakably a sculpted glossy 3D pinball toy with gleaming chrome jaw hinges and blazing crimson-and-hazard-yellow circular floodlights glowing deep inside its open throat (replacing the flame breath with bright dramatic crimson/gold concert floodlight beams pouring from its roaring open mouth!).
4. PUSH MATERIALS TO PHOTOREALISTIC GLOSSY 3D + AIRBRUSHED CONCERT EXCESS:
   - Ultra-reflective brushed mirror-chrome stage trusses, gleaming metallic purple scales and candy-red spikes on the singer, realistic glossy textured fur on the three-eyed electric-blue bassist, glittering metallic crimson lacquer on the drum kit, iridescent micro-grooved glossy vinyl on the turntable, thick translucent glowing electric-blue acrylic on the fretboard ramp, blazing volumetric purple/blue laser beams, pyrotechnic spark fountains, floating metallic glitter confetti, and intense lens flares against a deep midnight velvet-indigo (#0A0616) sky.
   - Render the bottom hardware bar in razor-sharp photorealistic 3D studio gloss: the three drum-kit pop bumper caps (crimson glitter drumhead with mirror-chrome tension lugs, glossy hazard-yellow tom with purple star bolts, translucent electric-blue neon-ring snare) and the faceted crimson crystal strobe flasher dome must look like tangible physical pinball hardware; make the iridescent miniature vinyl spinner, translucent electric-blue fretboard ramp bend, sculpted glossy drummer slingshot plastic, glowing guitar-pick/lightning inserts, and hyper-reflective mirror-silver steel pinball on the smooth dark velvet-purple rooftop lane pop with razor-sharp contrast. Include six small glowing stage-gel palette spheres (#8A00FF, #0099FF, #FFE600, #FF173B, #C800FF, #0A0616) neatly tucked along the bottom-left edge of the hardware bay.
5. STRICT UPPER-LEFT KEY LIGHT across every object, supercharged by electric concert spotlights and deep layered shadows.

STRICT CONSTRAINTS: 100% original monsters, buildings, and unbranded stage gear. ABSOLUTELY NO text, NO words, NO letters, NO numbers, NO logos on amplifiers/drums/guitars, NO three-claw-mark symbols, NO watermarks, NO comic outlines.
```

### 4. `neon_ball` (used — final master)

```text
Single ULTRA-BRIGHT, HIGH-KEY mirror-polished chrome-silver steel pinball centered on pure transparent background, straight top-down orthographic studio macro render. CRITICAL BRIGHTNESS: Keep 85%+ of the sphere luminous gleaming bright platinum-silver and brilliant white specular sky reflections (average luminance very bright silver, NEVER dark/black chrome!), with a blinding crisp upper-left studio highlight and vivid bright reflections of electric cyan-blue (#00C8FF), bright violet (#B060FF), and warm gold-yellow (#FFE800), finished with a super-thin crisp steel Fresnel rim so it gleams like a radiant silver beacon on dark midnight indigo stage floors. Zero floor shadow, pure transparent background.
```

### 5. `neon_backglass_4k` (used — final master)

```text
Show-stopping maximalist 4:3 arcade pinball backglass painting for 'Neon Monster Jam' (rooftop monster rock concert), matching the exact lineless early-1990s airbrush + photoreal glossy 3D road-case chrome and neon concert style of the attached style bible! Leave a clean dark-indigo chrome-truss & hazard-stripe marquee plaque in the top-center 20% for scripted title lettering (NO text!). Center hero: the towering four-eyed crimson-mohawk purple Kaiju Singer in studded silver shoulder armor gripping a blazing lightning-bolt mic stand, jaws wide open roaring fiery amber concert floodlights! Left side: towering hazard-yellow & brushed-steel amplifier stack blasting electric-blue soundwaves, and the grinning three-eyed fuzzy electric-blue Guitar Monster shredding beside glowing vertical rainbow EQ bars. Right side: giant rooftop vinyl turntable under criss-crossing purple concert spotlights & steel trusses, the horned hazard-yellow Gremlin Drummer hammering a crimson sparkle drum kit, and an illuminated electric-blue guitar-fretboard rollercoaster sweeping over a cheering skyline crowd with fireworks! ZERO pearls, ZERO brands/logos, ZERO text/letters/numbers.
```

### 6. `neon_title_4k` (used — final master)

```text
Ultra-glossy 16:9 widescreen arcade marquee banner plaque for 'Neon Monster Jam' matching the attached style bible's rooftop monster rock-concert finish. Center 65% is a clean dark midnight-indigo beveled glass plaque framed by steel stage trusses, black-and-yellow hazard stripes, and blazing electric-blue & purple neon tubes (completely empty of text for scripted lettering!). Left flank: fuzzy three-eyed electric-blue Guitar Monster shredding beside glowing yellow amp speakers and rainbow EQ bars. Right flank: horned hazard-yellow Gremlin Drummer banging crimson sparkle drums beside a glowing neon vinyl turntable. Top crest: roaring purple mohawk Kaiju head flanked by stadium spotlights and fireworks. ZERO pearls, ZERO text, ZERO logos.
```

### 7. `neon_plunger` (used — final master)

```text
Clean 1-row by 5-column horizontal sprite sheet of vertical pinball plunger hardware for 'Neon Monster Jam' on pure transparent background with wide transparent gaps between all 5 isolated vertical parts (NO lines, NO text), straight top-down orthographic view:
Col 1: Brushed chrome & hazard-yellow steel vertical plunger rod with thick glowing blue-rubber shooter tip at top and sculpted guitar-amp volume knob handle at bottom.
Col 2: Full-length relaxed chrome & neon-purple coil spring (tallest).
Col 3: 75% compressed coil spring.
Col 4: 50% compressed tighter coil spring.
Col 5: 30% fully compressed blazing yellow coil spring (shortest).
Pure transparent background, zero text.
```

### 8. `neon_flippers` (unused (ref) — 2K chunky 2.5:1 flippers pass 1 (used as style ref for exact 4.41:1 neon_flippers_v2))

```text
Strict clean 2-row by 2-column sprite sheet of sculpted 3D pinball flippers for 'Neon Monster Jam' on pure transparent background with generous empty transparent gaps between all 4 items (NO boxes, NO text). Straight top-down orthographic view, brushed road-case chrome hubs with black-and-yellow hazard stripe inlay and glowing neon rubber bands:
- Row 1 (Main Left Flipper, horizontal, round pivot hub LEFT, tapered tip RIGHT): Col 1 = electric blue (#00A8FF) & chrome guitar-neck bat at rest; Col 2 = same flipper blazing incandescent electric-blue-white with lightning sparks on impact!
- Row 2 (Main Right Flipper, horizontal, round pivot hub RIGHT, tapered tip LEFT): Col 1 = glowing amp-crimson red (#FF1E3C) & chrome guitar-neck bat at rest; Col 2 = same flipper blazing white-hot crimson-yellow with sparks on impact!
Pure transparent background, zero text.
```

### 9. `neon_surround_ipad_land_4k` (used — final master)

```text
Widescreen 4:3 rooftop midnight monster rock concert panorama for 'Neon Monster Jam' (matching the attached style bible). Left side showcases towering hazard-yellow & steel guitar amp stacks pulsing electric-blue soundwaves and glowing EQ towers; right side showcases a giant illuminated rooftop vinyl turntable deck, steel spotlight trusses, crimson fireworks, and cheering monster silhouettes over neon city skyscrapers. Keep outer 8% edges clear of faces, ZERO pearls, ZERO text.
```

### 10. `neon_spinner` (used — final master)

```text
Clean 1-row by 6-column sprite sheet showing 6 unmistakably DISTINCT 3D rotation angles (0 flat face-on, 30 tilted, 60 steep tilt, 90 thin horizontal edge-on blade, 120 flipped steep tilt, 150 flipped tilted showing glowing purple underside!) of a glossy black-and-iridescent-neon vinyl record 45-RPM pinball spinner disc with a hazard-yellow center label mounted in a chrome wire bracket, straight top-down orthographic view on pure transparent background with wide empty transparent gaps between all 6 frames. Zero text.
```

### 11. `neon_surround_ipad_4k` (used — final master)

```text
Lush 3:4 portrait rooftop midnight monster rock concert panorama continuing the world of 'Neon Monster Jam' (matching the attached style bible). Left and right skyscrapers and rooftop rigs feature towering hazard-yellow speaker stacks, steel lighting trusses, neon purple/blue laser beams, glowing electric-blue guitar-fretboard tracks, and fireworks against a deep midnight indigo sky. Keep center calm dark indigo behind the table and outer 8% edges clear of faces. ZERO pearls, ZERO text.
```

### 12. `neon_surround_iphone_4k` (used — final master)

```text
Atmospheric 9:16 vertical midnight rooftop rock concert arena continuing the world of 'Neon Monster Jam' behind a pinball table (matching the attached style bible). Steel stadium concert trusses, criss-crossing electric-purple and blue spotlight beams, fireworks bursts in the night sky above, towering hazard-yellow amp stacks along the outer sides, and cheering monster crowd silhouettes holding glowsticks below. Keep outer 8% edges free of faces, keep center calm dark night sky/stage indigo so the pinball table pops cleanly over it. ZERO pearls, ZERO text, ZERO pinball machine.
```

### 13. `neon_slingshot` (rejected — 2K right slingshot pass 1 (flat bottom; superseded by silhouette-locked neon_slingshot_v2))

```text
Strict clean 1-row by 2-column sprite sheet of a SINGLE straight top-down sculpted 3D slender right-triangle pinball RIGHT SLINGSHOT assembly (`1:2` tall-to-wide proportions, straight vertical RIGHT edge, straight diagonal kicker edge facing UPPER-LEFT, sharp bottom-left corner pointing down-left) for 'Neon Monster Jam' on pure transparent background with wide empty gap between the 2 frames (NO boxes, NO text). Glossy clear beveled acrylic printed with hazard stripes, lightning bolts, and miniature yellow gremlin drummer artwork, chrome corner posts, wrapped in thick glowing crimson-red neon rubber:
- Col 1 (right_rest): Clean rest pose with taut crimson-red rubber band.
- Col 2 (right_kick): EXACT same slingshot housing size with the diagonal upper-left kicker rubber flexed dramatically inward and electric crimson-yellow lightning sparks bursting out upper-left!
Pure transparent background, zero text.
```

### 14. `neon_music_main` (used — Lyria-4 raw music master (looped into audio/))

```text
Original high-energy 1990s arcade pinball rock concert instrumental strictly locked to 138 BPM in E minor pentatonic, full energy from beat 1 with NO slow intro fade-in and NO fade-out: crunchy overdriven electric rhythm guitar riffs, funky slap bass, punchy live rock drum kit groove, bright retro keytar synth lead hooks, and playful DJ vinyl scratch accents. Continuous driving arcade loop, zero vocals, completely original composition.
```

### 15. `neon_bumpers` (used — final master)

```text
Strict clean 2-row by 4-column sprite sheet of straight top-down circular sculpted 3D rock drum-kit pinball pop bumper caps for 'Neon Monster Jam' matching the attached style bible on pure transparent background with wide empty transparent gaps between all 8 circles (NO boxes, NO text). Chrome drum lugs & tension rods around glowing neon sparkle drumheads:
- Row 1 (Idle lit state): Col 1 = crimson glitter snare drum (#FF1E3C); Col 2 = electric-blue neon tom drum (#00A8FF); Col 3 = gleaming hazard-yellow brass crash cymbal (#FFE800); Col 4 = electric-purple concert tom drum (#8E2BFF).
- Row 2 (Impact hit_flash state, exact same 4 drums in same columns): bright expanded electric neon strobe halo, flashing chrome lugs, and radial soundwave sparks!
Pure transparent background, zero text.
```

### 16. `neon_rollovers_targets` (used — final master)

```text
Clean 2-row by 3-column sprite sheet of straight top-down 3D pinball switches & targets for 'Neon Monster Jam' on pure transparent background with wide empty transparent gaps between all 6 isolated items (NO boxes, NO text):
- Row 1 Col 1: Chrome & hazard-yellow lightning-star rollover switch (up).
- Row 1 Col 2: Same rollover switch depressed & blazing electric-blue.
- Row 1 Col 3: Hazard-yellow & black striped stage-monitor drop target blade STANDING UP (viewed top-down).
- Row 2 Col 1: Same drop target flashing bright incandescent white-yellow on impact.
- Row 2 Col 2: Same drop target RECESSED DOWN flat inside a dark steel stage slot.
- Row 2 Col 3: Glowing translucent electric-blue & purple speaker-cone rectangular standup target pad in a chrome bracket.
Pure transparent background, zero text.
```

### 17. `neon_music_multiball` (used — Lyria-4 raw music master (looped into audio/))

```text
Blistering high-octane 1990s arcade pinball multiball rock anthem instrumental strictly locked to 158 BPM in F sharp minor, full intensity from beat 1 with NO fade-in and NO fade-out: roaring stadium hard-rock and synthwave fusion, shredding electric guitar arpeggios, driving double-kick rock drums, fierce snare fills, electric synth power stabs, and explosive rooftop concert energy. Continuous seamless loop, zero vocals, completely original.
```

### 18. `neon_surround_mac_4k` (used — final master)

```text
Epic 16:9 ultra-wide midnight rooftop monster rock concert skyline panorama for 'Neon Monster Jam' (matching the attached style bible). Towering hazard-yellow & brushed-chrome amplifier stacks, massive steel stadium trusses with purple/blue laser spotlights, glowing electric-blue fretboard sky-tracks, rooftop vinyl stage, neon skyscrapers, and crimson-gold fireworks. Keep outer 8% edges clear of faces, ZERO pearls, ZERO text.
```

### 19. `neon_music_wizard` (used — Lyria-4 raw music master (looped into audio/))

```text
Colossal triumphant rooftop rock concert grand finale instrumental strictly locked to 170 BPM in G minor resolving to B flat major, full bombastic energy from beat 1 with NO quiet intro and NO fade-out: soaring harmonized dual-lead electric guitars, thundering stadium rock drums and timpani, heroic bright synth brass chords, sparkling arcade arpeggios, and euphoric encore climax energy. Continuous seamless loop, zero vocals, completely original.
```

### 20. `neon_toy_kaiju` (used — final master)

```text
Clean 1-row by 3-column sprite sheet of 3 SEPARATE modular sculpted 3D layers of the four-eyed crimson-mohawk purple 'REX DECIBEL KAIJU SINGER' pinball centerpiece toy from the attached style bible, straight top-down view facing STRAIGHT DOWN on pure transparent background with wide transparent margins between all 3 pieces (NO text, NO boxes):
- Col 1 (`head`): Upper armored purple scaly kaiju head seen top-down, 4 glowing hazard-yellow eyes, spiky crimson mohawk fin down center crest, chrome concert mic clipped beside cheek, upper row of gleaming chrome fangs (OVER-BALL canopy!).
- Col 2 (`jaw`): Separate hinged purple armored lower jaw with gleaming chrome teeth & fiery orange tongue (pivots open cleanly to swallow balls!).
- Col 3 (`throat`): Swirling concentric glowing electric-purple, hot-crimson, and neon-blue backstage concert vortex tunnel floor (visible underneath inside mouth when jaw opens!).
Pure transparent background, zero text.
```

### 21. `neon_toy_turntable` (used — final master)

```text
Clean 1-row by 2-column sprite sheet of 2 SEPARATE straight top-down sculpted 3D parts of the rooftop 'NEON VINYL TURNTABLE' pinball toy from the attached style bible on pure transparent background with wide empty gap between them (NO text, NO boxes):
- Col 1 (`platter`): Symmetrical circular glossy black micro-grooved vinyl record platter inside a sleek brushed-chrome strobe-dot rim with an iridescent rainbow-neon purple/blue/yellow center label, designed to spin smoothly around its exact center!
- Col 2 (`tonearm`): Sleek curved polished-chrome DJ turntable S-tonearm assembly with circular gimbal pivot base at top-right and glowing neon-blue laser cartridge head at bottom-left.
Pure transparent background, zero text.
```

### 22. `neon_deck_unlit_4k` (unused (ref) — 4K bare deck pass 1 (enriched + turntable bay cleaned in neon_deck_unlit_final_4k))

```text
Straight top-down 100% orthographic BARE STATIC UNLIT pinball playfield deck painting for 'Neon Monster Jam' (rooftop midnight rock concert of original monsters), matching the lush lineless early-1990s airbrush + glossy 3D road-case steel, hazard-yellow, electric-purple, and electric-blue concert style of Reference Image 2 (style bible) while following EVERY SINGLE yellow wall line, EVERY closed dark-purple solid wall polygon, the circular upper-right purple turntable well, the mid-left hexagonal gold trapdoor outline, the twin vertical equalizer VU-meter bezel boxes, the 4 red drum-bumper mounting rings, and EVERY dark unlit circular/bar lamp socket of Reference Image 1 (deck_guide) PIXEL-FOR-PIXEL!
CRITICAL 1:1 GEOMETRY & LAYER SEPARATION (match Image 1 EXACTLY — ZERO drift!):
- Trace EVERY yellow wall outline and EVERY closed dark-purple solid wall island in Image 1 EXACTLY at its exact pixel edge:
  1) Asymmetric faceted rooftop concert-truss outer frame (peaking upper-left-center, sloping down to upper-right truss corner).
  2) Half-height lower-right Amp-Cannon launch chute wall on far-right (starting halfway down!) plus its small lower-right road-case cuff.
  3) Upper-center peaked Kaiju horseshoe stage podium.
  4) Upper-left Amp-Stack wall island, mid-left Solo-Speaker wall island, and lower-left Road-Case monitor island along the left edge.
  5) Upper-right narrow DJ Lighting-Truss pylon.
  6) Lower-left curved inlane rail, lower-right diagonal return rail, and stepped asymmetric bottom concert-truss apron.
- ABSOLUTELY DO NOT paint ANY extra walls, panels, rails, brackets, or stone ledges anywhere outside the yellow lines of Image 1! Every rolling ball corridor must stay flat, smooth, dark concert-stage floor!
- Fill ONLY the interior of the closed solid wall islands and outer cabinet corners with rich brushed road-case aluminum, black-and-yellow hazard stripes, miniature recessed speaker grilles, chrome rivets, and concert steel truss texture.
- LUSH HAPPY-MEDIUM FLOOR ART: Across the deep midnight velvet-indigo stage floor (#100824 to #1C1038), paint vibrant flat under-glass concert art: distant midnight neon skyline lights & subtle firework sparkles behind the top roof, subtle glowing electric-blue & purple painted stage floor spotlight beams radiating toward the twin vertical equalizer VU-meter housing at lower-center, sleek recessed chrome drum-riser rings under the 4 mid-right bumper circles, a recessed dark circular purple-trimmed vinyl turntable well at upper-right, a flush recessed hexagonal gold-trimmed stage-lift frame on the mid-left stage wing, and subtle crowd silhouettes tucked cleanly into the dark bottom apron corners — keeping ALL ball-rolling corridors deep smooth indigo so a mirror-chrome silver steel pinball pops with blinding contrast!
- UNLIT SOCKETS ONLY (1:1 MATCH!): Paint ALL 63 lamp circles and vertical EQ bars from Image 1 as DARK, UNLIT, RECESSED SMOKED-GLASS SOCKETS with thin brushed-chrome bezels right at their exact coordinates. DO NOT add any extra fake sockets, and DO NOT bake bright glowing lit arrows or glowing bars!
- EXCLUDE ALL MOVING & OVERHEAD PARTS COMPLETELY: ZERO flippers, ZERO right slingshot (keep lower-right slingshot area smooth floor!), ZERO plunger rod/spring (right shooter track clean & empty!), ZERO drum bumper caps, ZERO drop or standup targets, ZERO overhead guitar-fretboard or crowd-surf ramps or wireforms, ZERO Kaiju head/jaw, ZERO vinyl platter or tonearm, ZERO blue guitarist or yellow drummer characters, ZERO rising pyro tower, ZERO pinballs, ZERO pearls or silver balls, ZERO text/letters/numbers/logos!
```

### 23. `neon_chars` (used — final master)

```text
Clean 2-row by 2-column sprite sheet of playful early-1990s airbrush + glossy 3D concert band monsters from the attached 'Neon Monster Jam' style bible on pure transparent background with wide empty transparent gaps between all 4 poses (NO boxes, NO text). Make Col 1 and Col 2 DRAMATICALLY different poses:
- Row 1 Col 1: Fuzzy three-eyed grinning electric-blue Guitar Monster standing crouched shredding his white-and-blue electric guitar horizontally (idle play pose).
- Row 1 Col 2: Same blue Guitar Monster leaping wildly off his feet thrusting his lightning-charged guitar HIGH OVERHEAD with mouth open cheering (dramatic encore cheer pose!).
- Row 2 Col 1: Horned grinning hazard-yellow Gremlin Drummer leaning forward drumming on two miniature crimson sparkle drums (idle groove pose).
- Row 2 Col 2: Same yellow Gremlin Drummer throwing BOTH arms straight up with glowing flaming drumsticks raised high in wild drum-solo triumph!
ZERO pearls, pure transparent background, zero text.
```

### 24. `neon_mechs` (used — final master)

```text
Clean 2-row by 3-column sprite sheet of straight top-down 3D pinball mechanical parts for 'Neon Monster Jam' on pure transparent background with wide transparent gaps between all 6 isolated items (NO boxes, NO text):
- Row 1 Col 1: Angular triangular glowing purple-and-yellow crystalline CAPTIVE GUITAR PICK (unmistakably sharp triangular guitar pick shape, NOT round!) at rest.
- Row 1 Col 2: Same triangular crystalline guitar pick blazing electric white-blue with lightning arcs on hit.
- Row 1 Col 3: Brushed-chrome & hazard-yellow horizontal pinball stage diverter blade with circular pivot boss on LEFT end.
- Row 2 Col 1: Chrome-wire one-way shooter gate frame with steel road-case hinge brackets.
- Row 2 Col 2: Glowing crimson-red & steel cylindrical retractable encore center save post.
- Row 2 Col 3: Heavy chrome & hazard-yellow stage-dive cannon kickback plunger firing upward with bright blue-yellow pyro spark flash.
Pure transparent background, zero text.
```

### 25. `neon_inserts` (used — final master)

```text
Clean 2-row by 4-column sprite sheet of 8 isolated straight top-down photorealistic backlit faceted glass pinball playfield lamp inserts set inside sleek brushed-chrome bezels on pure transparent background with wide empty transparent gaps between all 8 shapes (NO text, NO boxes). Neutral bright crystal-white glass so the game engine RGB-tints cleanly (ZERO round silver balls!):
- Row 1: Col 1 = sharp pointed directional arrow UP; Col 2 = triangular guitar pick jewel (`pick`); Col 3 = 8-point concert starburst; Col 4 = wide horizontal rectangular LED equalizer VU-meter bar (`eq_bar`).
- Row 2: Col 1 = sharp upward V-chevron; Col 2 = faceted hexagonal speaker bolt (`hex`); Col 3 = jagged vertical lightning bolt jewel (`bolt`); Col 4 = small faceted diamond pip.
Pure transparent background, zero text.
```

### 26. `neon_toy_rising_pyro` (used — final master)

```text
Strict clean 1-row by 5-column sprite sheet of an original rising under-table pinball obstacle toy called 'THE RISING PYRO AMP-TOWER STAGE LIFT' for 'Neon Monster Jam', straight top-down orthographic view on pure transparent RGBA background with wide empty transparent margins between all 5 frames (NO grid lines, NO boxes, NO text). IMPORTANT: EVERY frame uses a POINTED-TOP HEXAGONAL footprint (vertex pointing straight UP) and visually GROWS larger from Col 3 -> Col 4 so growth is baked right into the artwork:
- Col 1 (`hatch_closed`): Flush pointed-top HEXAGONAL brushed-steel & black-and-yellow hazard-striped hydraulic stage-lift trapdoor lid closed flat (ball rolls smoothly over it!).
- Col 2 (`hatch_open_strobe`): Same pointed-top hexagonal trapdoor split wide open revealing a blazing electric-purple, crimson, and yellow pyrotechnic spotlight shaft beneath.
- Col 3 (`pyro_emerging`): Compact half-risen hexagonal steel truss & glowing yellow speaker tower emerging out of the center of the shaft (noticeably SMALLER inner tower silhouette than Col 4, surrounded by sparks!).
- Col 4 (`pyro_up_idle`): FULLY RISEN full-size sculpted 3D pointed-top HEXAGONAL brushed-steel & hazard-yellow Pyrotechnic Amp-Tower topped with a blazing electric-blue & crimson lightning crystal beacon surrounded by a thick glowing yellow rebound bumper ring!
- Col 5 (`pyro_up_hit`): Exact same fully risen hexagonal Pyro Amp-Tower exploding in blinding white-yellow-crimson concert pyrotechnics & radial electric lightning sparks on ball impact!
Pure transparent background, zero text.
```

### 27. `neon_fx` (used — final master)

```text
Clean 2-row by 4-column sprite sheet of straight top-down concert pinball flashers & VFX for 'Neon Monster Jam' on pure transparent background with wide empty gaps between all 8 items (NO boxes, NO text):
- Row 1 Col 1 (`flasher_off`): DARK-TINTED DEEP RUBY-CRIMSON faceted diamond-cut acrylic concert strobe dome inside a dark gunmetal octagonal housing — UNMISTAKABLY DEEP RUBY RED & FACETED (ABSOLUTELY NOT silver, NOT white, NOT chrome ball-like so it NEVER looks like a silver pinball!).
- Row 1 Col 2 (`flasher_lit`): Same octagonal ruby-crimson faceted strobe dome BLAZING incandescent crimson-orange-gold LIT with crisp star-burst lens flare!
- Row 1 Col 3 (`fx_spark_1`): Tight crisp electric-blue & hazard-yellow lightning impact spark burst (frame 1).
- Row 1 Col 4 (`fx_spark_2`): Medium expanding jagged electric concert spark starburst (frame 2).
- Row 2 Col 1 (`fx_spark_3`): Wide dissipating neon confetti & spark flecks (frame 3).
- Row 2 Col 2 (`fx_jackpot_ring`): Blazing concentric electric-purple, blue & hazard-yellow soundwave shockwave ring.
- Row 2 Col 3 (`fx_ripple`): Glowing translucent electric-blue neon ring.
- Row 2 Col 4 (`fx_comet_trail`): Blazing vertical electric-blue & yellow lightning speed comet streak.
Pure transparent background, zero text.
```

### 28. `neon_ui_hud_strip` (used — final master)

```text
Ultra-slim low-profile 8:1 horizontal arcade pinball top scoreboard bar for 'Neon Monster Jam' (styled like a sleek brushed-steel guitar amplifier head with tiny black-and-yellow hazard corner accents!), straight front view on pure transparent background (ZERO tall crest!). Houses: LEFT wide dark tinted glass score bay framed in glowing electric-blue (#00A8FF) neon tube (x=7%..58%), RIGHT dark status bay framed in glowing amp-crimson red (#FF1E3C) neon tube (x=62%..85%), and FAR RIGHT recessed circular brushed-chrome pause button socket (centered at x=90.5%). Calm uncluttered hardware, ZERO text, ZERO digits, ZERO pearls, pure transparent background.
```

### 29. `neon_rail_truss_left` (used — final master)

```text
Straight top-down 100% orthographic isolated 3D pinball open wireform habitrail track matching the EXACT path of Reference Image 2 in the style of Reference Image 1 ('Neon Monster Jam'), on pure transparent background! Twin gleaming mirror-chrome & amp-crimson steel concert-truss tubular rails with open see-through riveted X-braces and smooth curved flared open ends. ZERO pinballs, ZERO background floor, pure transparent RGBA!
```

### 30. `neon_ramp_guitar_fretboard` (used — final master)

```text
Straight top-down 100% orthographic isolated 3D pinball elevated ramp matching the EXACT sweeping arch path of Reference Image 2 in the style of Reference Image 1 ('Neon Monster Jam'), on pure transparent background! Translucent glowing electric-blue illuminated GUITAR-FRETBOARD acrylic chute with chrome fret bars, crisp pearl-free angular diamond fret inlays, twin mirror-chrome tubular side rails, and sleek curved flared polished-chrome trumpet entrance & exit mouths (ZERO flat square metal tabs!). CRITICAL: Trace ONLY the exact track path of Image 2. ABSOLUTELY ZERO pinballs, ZERO background floor, pure transparent RGBA background!
```

### 31. `neon_ramp_crowd_surf` (used — final master)

```text
Straight top-down 100% orthographic isolated 3D pinball elevated ramp matching the EXACT curve path of Reference Image 2 in the style of Reference Image 1 ('Neon Monster Jam'), on pure transparent background! Translucent glowing amp-crimson red & electric-purple stadium truss acrylic ramp trimmed with subtle hazard-yellow bolts, gleaming mirror-chrome tubular side rails, and sleek curved flared polished-chrome trumpet mouths at both ends (ZERO flat square metal tabs!). CRITICAL: Trace ONLY the exact track path of Image 2. ABSOLUTELY ZERO pinballs, ZERO background floor, pure transparent RGBA background!
```

### 32. `neon_rail_truss_right` (used — final master)

```text
Straight top-down 100% orthographic isolated 3D pinball open wireform habitrail track matching the EXACT path of Reference Image 2 in the style of Reference Image 1 ('Neon Monster Jam'), on pure transparent background! Twin gleaming mirror-chrome & electric-blue steel stage-truss tubular rails with open see-through riveted chrome X-ties and smooth curved flared open ends. ZERO pinballs, ZERO background floor, pure transparent RGBA!
```

### 33. `neon_ui_hud_panel` (used — final master)

```text
Sleek calm vertical 9:16 brushed-steel road-case & guitar-amp side scoreboard tower for 'Neon Monster Jam', straight front view on pure transparent background. Riveted road-case aluminum corners, subtle black-and-yellow hazard trim, tiny chrome concert truss crest, and 3 clean stacked dark tinted glass display bays framed by glowing electric-blue, crimson-red, and electric-purple neon tubes (top bay score y=17%..30%, middle slim bay ball/multiplier y=38%..45%, third tall bay mode & mission y=53%..73%), plus a calm riveted dark steel control dock at the bottom 20%. Uncluttered hardware, ZERO text, ZERO digits, ZERO pearls.
```

### 34. `neon_ui_hud_deck` (used — final master)

```text
Quiet, sleek, uncluttered wide horizontal road-case steel pinball lockdown control bar chassis for 'Neon Monster Jam' (straight front orthographic view on pure transparent background). Smooth dark anodized charcoal steel with subtle chrome rivets and tiny hazard-yellow corner strips, featuring 5 clean dark empty recessed sockets (left curved cradle for left flipper, right curved cradle for right flipper, center chrome ring for launch, and two small upper circular sockets at x=27% and x=73% for nudge buttons) — keeping the chassis calm and low-noise so controls read unmistakably as buttons. ZERO buttons inside, ZERO text, ZERO pearls.
```

### 35. `neon_ui_nudge_left_n` (used — final master)

```text
Single unmistakable sleek, uncluttered rounded-square 3D arcade LEFT NUDGE push-button for 'Neon Monster Jam' on pure transparent background, straight front view. Clean brushed steel & chrome bezel framing a smooth glowing electric-purple (#8E2BFF) backlit push lens with bold crisp white-chrome left-pointing double chevrons (`<<`) dead-center. Unmistakably a tactile button, ZERO text.
```

### 36. `neon_ui_nudge_right_n` (used — final master)

```text
Single unmistakable sleek, uncluttered rounded-square 3D arcade RIGHT NUDGE push-button for 'Neon Monster Jam' on pure transparent background, straight front view. Clean brushed steel & chrome bezel framing a smooth glowing electric-purple (#8E2BFF) backlit push lens with bold crisp white-chrome right-pointing double chevrons (`>>`) dead-center. Unmistakably a tactile button, ZERO text.
```

### 37. `neon_ui_launch_n` (used — final master)

```text
Single unmistakable sleek, uncluttered circular 3D arcade LAUNCH push-button for 'Neon Monster Jam' on pure transparent background, straight front view. Clean machined chrome & black-and-yellow hazard-trimmed ring framing a smooth luminous hazard-yellow (#FFE800) backlit push dome with a bold crisp white-chrome upward launch arrow icon dead-center. Unmistakably a tactile push button, ZERO text.
```

### 38. `neon_ui_flip_right_n` (used — final master)

```text
Single unmistakable sleek, uncluttered 3D pinball RIGHT FLIPPER push-button for 'Neon Monster Jam' on pure transparent background, straight front view (mirror twin, round pivot RIGHT, tapered left). Clean brushed chrome & dark road-case steel tapered bezel framing a smooth glowing crimson-red (#FF1E3C) backlit push-lens with a bold crisp white-chrome simplified pinball flipper bat icon centered inside. Unmistakably a tactile push button (NOT decorative!), ZERO text.
```

### 39. `neon_ui_flip_left_n` (rejected — 2K left flipper UI button pass 1 (circular lens; superseded by matched teardrop twin neon_ui_flip_left_n_v2))

```text
Single unmistakable sleek, uncluttered 3D pinball LEFT FLIPPER push-button for 'Neon Monster Jam' on pure transparent background, straight front view. Clean brushed chrome & dark road-case steel tapered teardrop bezel (round pivot left, tapered right) framing a smooth glowing electric-blue (#00A8FF) backlit push-lens with a bold crisp white-chrome simplified pinball flipper bat icon centered inside. Unmistakably a tactile push button (NOT decorative!), ZERO text.
```

### 40. `neon_ui_pause_n` (used — final master)

```text
Single unmistakable sleek, uncluttered circular 3D arcade PAUSE push-button for 'Neon Monster Jam' on pure transparent background, straight front view. Clean brushed chrome & dark steel rim framing a smooth glowing amp-crimson red (#FF1E3C) backlit push dome with bold crisp white-chrome vertical pause bars (`||`) dead-center. Unmistakably a tactile button, ZERO text.
```

### 41. `neon_ui_flip_left_n_v2` (used — final master)

```text
Re-render Reference Image 1 (exact same teardrop shape, exact same outer brushed-steel bolted bezel, exact same full-teardrop glossy translucent backlit push-lens, and exact same crisp centered mirror-chrome pinball flipper bat icon pointing RIGHT with round pivot LEFT!) switching ONLY the backlit lens glow color from crimson red to blazing ELECTRIC STAGE BLUE (#00A8FF) with crisp cyan-white specular highlights! Unmistakably a sleek uncluttered tactile arcade LEFT FLIPPER push-button matching the right flipper as an exact 1:1 twin. Pure transparent background, zero text.
```

### 42. `neon_ui_nudge_left_p` (used — final master)

```text
Exact 1:1 PRESSED state of the attached rounded-square LEFT NUDGE push-button (keep the outer brushed-steel bezel in the EXACT same pixel position and size!): depress the glowing purple push lens deeply inward with a crisp dark inner rim shadow and blaze the electric-purple & white-chrome `<<` chevrons incandescently bright as if pressed! Pure transparent background, zero text.
```

### 43. `neon_ui_launch_p` (used — final master)

```text
Exact 1:1 PRESSED state of the attached circular LAUNCH push-button (keep the outer chrome & hazard-stripe bezel ring in the EXACT same pixel position and size!): depress the glowing hazard-yellow dome deeply inward with an inner recess shadow around the rim and blaze the internal yellow-white arrow core intensely bright as if firmly pressed down! Pure transparent background, zero text.
```

### 44. `neon_ui_flip_right_p` (used — final master)

```text
Exact 1:1 PRESSED state of the attached RIGHT FLIPPER push-button (keep the outer brushed-steel bolted bezel in the EXACT same pixel position and silhouette!): push the crimson translucent lens deeply inward with a stronger dark inner shadow under the rim, shift the chrome flipper icon slightly down by 3px, and surge the internal crimson-red neon backlight to brilliant incandescent cherry-white-hot active press glow! Pure transparent background, zero text.
```

### 45. `neon_ui_nudge_right_p` (used — final master)

```text
Exact 1:1 PRESSED state of the attached rounded-square RIGHT NUDGE push-button (keep the outer brushed-steel bezel in the EXACT same pixel position and size!): depress the glowing purple push lens deeply inward with a crisp dark inner rim shadow and blaze the electric-purple & white-chrome `>>` chevrons incandescently bright as if pressed! Pure transparent background, zero text.
```

### 46. `neon_slingshot_v2` (used — final master)

```text
Strict clean 1-row by 2-column sprite sheet of a straight top-down sculpted 3D RIGHT SPEAKER SLINGSHOT assembly for 'Neon Monster Jam' matching the EXACT slanted-bottom acute triangle silhouette of the TWO triangles in Reference Image 1 (straight vertical RIGHT edge, long diagonal upper-left kicker edge, SLOPED bottom edge angling DOWN-LEFT to a sharp lower-left corner post!) in the glossy lineless airbrush + 3D hardware style of Reference Image 2, on pure transparent background with wide transparent gap between Col 1 and Col 2 (NO boxes, NO text):
- Col 1 (`right_rest`): Thick clear beveled acrylic triangle printed with diagonal hazard stripes, neon lightning bolts, and miniature crimson speaker grille, 3 mirror-chrome corner posts at the exact 3 vertices of Image 1, wrapped in taut glowing crimson-red neon rubber.
- Col 2 (`right_kick`): EXACT same triangle silhouette & size with the long upper-left diagonal crimson rubber flexed sharply inward and bright crimson-yellow electric lightning sparks bursting outward upper-left!
Pure transparent RGBA background, zero text.
```

### 47. `neon_ui_pause_p` (used — final master)

```text
Exact 1:1 PRESSED state of the attached circular PAUSE push-button (keep the outer chrome ring in the EXACT same pixel position and size!): depress the glowing crimson-red dome deeply inward with a crisp dark inner rim shadow and intensify the glowing white-crimson `||` pause bars as if actively pressed! Pure transparent background, zero text.
```

### 48. `neon_deck_unlit_final_4k` (used — final master)

```text
Refine and enrich the attached Reference Image 1 (`deck_unlit.jpg`) at ultra-crisp 4K keeping EVERY SINGLE wall, solid panel, ALL 63 dark recessed lamp sockets, twin vertical EQ housing, 4 bumper mounting rings, hexagonal trapdoor, and hole in the EXACT SAME PIXEL POSITIONS (100% PIXEL-FOR-PIXEL GEOMETRY LOCK — ZERO shift, ZERO added walls or rails!), applying these 4 targeted upgrades:
1. LUSH 1990s AIRBRUSHED CONCERT STAGE FLOOR ART (LOWER TWO THIRDS!): Fill the currently bare dark lower two-thirds of the rolling playfield floor with ultra-rich, colorful, lineless early-1990s airbrushed rock-concert playfield graphics under clearcoat — sweeping deep electric-purple (#5618B8), royal stage-blue (#0055CC), and moody crimson-magenta (#991042) concert spotlight beams, glowing painted acoustic soundwave equalizer ripples, crisp stylized painted lightning chevrons & road-case steel diamond-plate stage inlays, subtle concert stage cables, floating neon star-confetti flecks, and vibrant stylized cheering rooftop monster crowd silhouettes holding colorful neon lightsticks tucked into the bottom apron corners! CRITICAL BALL CONTRAST: Keep all painted floor artwork rich mid-dark jewel tones (NO blinding white glare patches on the rolling floor!) so a bright mirror-silver steel pinball pops with effortless high contrast everywhere!
2. UPPER-RIGHT CIRCULAR TURNTABLE WELL: Replace the painted grooved vinyl record inside the circular purple rim at upper-right with an EMPTY DARK RECESSED MECHANICAL TURNTABLE MOTOR BAY (smooth deep obsidian-indigo recessed dish with a small brushed-chrome center drive spindle & subtle dark strobe bezel — ZERO painted vinyl record grooves because the spinning record sprite renders dynamically on top!).
3. SOCKET AT UPPER-RIGHT RIM (`lamp_roll_amp_skill_2`): Ensure a crisp dark unlit circular smoked-glass lamp socket sits cleanly just above-right of the recessed turntable bay matching the exact socket circle in Reference Image 2 (`deck_guide`).
4. RIGHT SHOOTER CHANNEL BOTTOM: Replace the small brown wooden rod/wedge at the bottom of the right plunger lane with a sleek, clean, empty dark brushed-steel mechanical shooter channel (ZERO wooden rod or plunger parts!).
KEEP ALL 63 LAMP SOCKETS DARK & UNLIT, ZERO baked lit arrows, ZERO extra walls/rails outside Image 1, ZERO moving parts, ZERO ramps, ZERO flippers/slingshots/bumpers/targets, ZERO text, ZERO pearls!
```

### 49. `neon_ui_flip_left_p` (used — final master)

```text
Exact 1:1 PRESSED state of the attached electric-blue LEFT FLIPPER push-button (keep the outer brushed-steel bolted bezel in the EXACT same pixel position and silhouette!): push the electric-blue translucent teardrop lens deeply inward with a stronger dark inner rim shadow, shift the chrome flipper icon slightly down by 3px, and surge the electric-blue neon backlight to brilliant incandescent cyan-white-hot active press glow! Pure transparent background, zero text.
```

### 50. `neon_deck_lit_final_4k` (used — final master)

```text
Create the exact 1:1 GENERAL-ILLUMINATION (GI) LIT twin of Reference Image 1 (`deck_unlit_final.jpg`) at 4K! CRITICAL PIXEL-LOCK RULE: Keep EVERY SINGLE wall, solid panel, bumper ring, recessed turntable motor bay, hexagonal stage trapdoor, twin EQ meter bezel, and ALL 63 dark recessed lamp sockets in the EXACT SAME PIXEL POSITIONS (ZERO geometry shift, ZERO added moving parts, ZERO added ramps, ZERO flippers/slingshot/targets!). CHANGE ONLY THE STAGE GENERAL ILLUMINATION (GI) LIGHTING: Switch on the warm overhead concert stage GI floodlights and colored rail underglow — casting lush electric-purple, stage-blue, hazard-yellow, and crimson concert bounce highlights across the brushed-steel road-case walls, hazard stripes, steel trusses, and deep indigo floor, while keeping ALL 63 circular/bar lamp sockets dark/unlit (the game lights individual inserts dynamically on top!) and keeping the rolling ball corridors dark enough that a mirror-silver steel pinball pops with blinding contrast! ZERO text, ZERO pearls, ZERO moving parts!
```

### 51. `neon_flippers_v2` (used — final master)

```text
Strict straight top-down orthographic 2x2 sprite sheet of TWO SLENDER, LONG 4.4:1-aspect pinball flippers on a 100% pure transparent background (ZERO floor shadows, ZERO boxes, ZERO grid lines, ZERO text). CRITICAL PROPORTION LOCK: Match the EXACT long, sleek, narrow 4.4-to-1 silhouette length, thickness, taper, and round pivot hub positions of the first reference guide image pixel-for-pixel! Do NOT make them short or chunky; each flipper bat must be long and slender (4.4 times as long as its round pivot base diameter). VISUAL MATERIAL STYLE: Match the gorgeous brushed-chrome electric-guitar fretboard body, diagonal yellow-and-black hazard-stripe round pivot hub, polished steel frets, sculpted metal guitar headstock tip, and glowing neon silicone rubber edge bands from the second reference image — rendered in crisp photorealistic 3D studio gloss with upper-left key light.
- Top-left cell (Row 1 Col 1): LEFT flipper at rest — round hazard-chrome pivot hub on the LEFT tapering cleanly right along a sleek long chrome guitar-neck blade wrapped in glowing electric-blue (#00A8FF) neon rubber.
- Top-right cell (Row 1 Col 2): LEFT flipper impact flash — IDENTICAL solid metal body size and exact position as top-left (do NOT shrink the bat!), with crisp white-hot electric-blue lightning arcs sparking around the rubber rim.
- Bottom-left cell (Row 2 Col 1): RIGHT flipper at rest — exact horizontal mirror with round hazard-chrome pivot hub on the RIGHT tapering cleanly left along a sleek long chrome guitar-neck blade wrapped in glowing pyrotechnic-crimson (#FF173B) neon rubber.
- Bottom-right cell (Row 2 Col 2): RIGHT flipper impact flash — IDENTICAL solid metal body size and exact position as bottom-left (do NOT shrink the bat!), with crisp golden-crimson electric sparks flaring around the rubber rim.
ZERO text, ZERO letters, ZERO numbers, ZERO brand logos.
```
