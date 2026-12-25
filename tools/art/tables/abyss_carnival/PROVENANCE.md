# Abyss Carnival: Provenance & Licensing Record

Complete record of every generated image and audio asset for **Abyss Carnival** (used, reference-only, and rejected), including exact model, path, date, true pixel/sample dimensions, SHA-256 hash, source take/prompt record, and license terms.

## Tooling & License Terms

- **Paid Gemini API — Images (`gemini-nano-banana-3`, `thinkingLevel: HIGH`)**: Used for large 4K paintings (`style_bible`, `background`, `background_lit`, `backglass`, `title`, and all four device surrounds) plus two transparent cutouts (`plastic_sling_left`, `toy_anglerfish_open`) where the built-in tool hit capacity limits. Covered under Google's Paid Gemini API Additional Terms of Service (`https://ai.google.dev/terms`), under which Google claims no ownership over generated output.
- **Paid Gemini API — Audio (`lyria-4`, `gemini-omni-1.2-flash`, `gemini-3.8-flash-tts`)**: All **158 active audio files** in `audio/` (3 beat-locked music loops, 4 seamless continuous rolling loops, 131 SFX WAVs across 46 events, and 20 unified dual-host announcer voice WAVs across 15 events) are **AI-made with Google models, not recorded with a microphone** (plus three deterministic Python/NumPy physical-modeling brass plunger pawl ticks in v9.4), governed by Google's Paid Gemini API Additional Terms of Service (`https://ai.google.dev/terms`), under which Google claims no ownership over generated output. Generated music includes Google's SynthID watermark. Sliced, layered, and mastered deterministically from archived table takes and `../announcer_chain.py` (see `../ANNOUNCER.md`). Zero third-party stock audio clips are used.
- **Built-in Image Generator (`gemini-nano-banana-3` backend, native RGBA PNG)**: Used for isolated toys, bumper caps, spinner, captive ball, flasher dome, and ball/flipper/plunger skins.
- **Typography**: All exported titles and card lettering are rendered by `build_export.py` using SIL Open Font License fonts committed in `tools/art/sources/fonts/` (`RussoOne-Regular.ttf`, `Audiowide-Regular.ttf`).
- **Originality audit**: Every image and track was inspected before acceptance. Zero third-party brands, logos, real landmarks, trademarked icons, or copyrighted characters appear.

## 1. Paid Gemini API Outputs (Images & Lyria 4 Music)

| # | Tag | Status | Role / Target | Model | Spec | True Size | Date (Local) | SHA-256 |
|---|---|---|---|---|---|---|---|---|
| 1 | `abyss_sb_v1_2k` | **rejected** | style bible 2K draft v1 (too comic-outlined; superseded) | `gemini-nano-banana-3` | 2K (4:5) | 1817x2272 | 2026-12-24 10:39:52 | `04f1f5dedb152f7eb8f8148844c2a34cf850ef55686488b9862c4f6d870e3165` |
| 2 | `abyss_sb_v2_2k` | **unused (ref)** | style bible 2K draft v2 (refinement source for 4K final) | `gemini-nano-banana-3` | 2K (4:5) | 1817x2272 | 2026-12-24 10:42:06 | `1095d1fd48a01c6b8ae30836d1a608649803d1cb908cd40647e4b7c42a68a875` |
| 3 | `abyss_style_bible_4k` | **used** | `masters/style_bible.jpg` — approved 4K style bible | `gemini-nano-banana-3` | 4K (4:5) | 3634x4544 | 2026-12-24 10:44:41 | `ad077a99f1f8845d86f952309c8f7ef56a8fe49bb84431959b9b619dc8d984d9` |
| 4 | `abyss_title_4k` | **used** | `masters/title_master.jpg` -> `export/title.png` | `gemini-nano-banana-3` | 4K (16:9) | 5440x3060 | 2026-12-24 11:39:15 | `0668b1aa8b70e828969038a8a59fe9d7e2d66dd6ef2ee0261bde01024c62cc1a` |
| 5 | `abyss_bg_v2_2k` | **rejected** | playfield 2K draft v2 (arch/apron drifted vertically vs layout_guide) | `gemini-nano-banana-3` | 2K (4:5) | 1817x2272 | 2026-12-24 11:39:19 | `d5b596b0841fae3010a078dfbc95671ed7fc3976286c6baca3752f60792080b6` |
| 6 | `abyss_backglass_4k` | **used** | `masters/backglass_master.jpg` -> `export/backglass.png`, `export/table_card.png` | `gemini-nano-banana-3` | 4K (4:3) | 4672x3504 | 2026-12-24 11:39:25 | `fce79957f86eed9127cafa0c389943c75fc10b0c1dfa97e7e4675e3e1290b8ea` |
| 7 | `abyss_bg_v1_2k` | **unused (ref)** | playfield 2K draft v1 (pixel-accurate alignment; refinement source for 4K final) | `gemini-nano-banana-3` | 2K (4:5) | 1817x2272 | 2026-12-24 11:39:45 | `824a343d60f832906e53f123d2fa54fb2aaab89fa1baa75f9cf0a9a06d61efc3` |
| 8 | `abyss_surround_ipad_4k` | **used** | `masters/surround_ipad_master.jpg` -> `export/surround_ipad.png` | `gemini-nano-banana-3` | 4K (3:4) | 3504x4672 | 2026-12-24 11:41:09 | `6a5bcd03517970d56d0ade095565e492755101469243932109b1a50f83971a46` |
| 9 | `abyss_surround_ipad_land_4k` | **used** | `masters/surround_ipad_landscape_master.jpg` -> `export/surround_ipad_landscape.png` | `gemini-nano-banana-3` | 4K (4:3) | 4672x3504 | 2026-12-24 11:41:17 | `7d0b95e4b12dc5b152359aafb68fa781791230b1ac9f27f2b308cdf78d7ae07a` |
| 10 | `abyss_surround_mac_4k` | **used** | `masters/surround_mac_master.jpg` -> `export/surround_mac.png` | `gemini-nano-banana-3` | 4K (16:9) | 5440x3060 | 2026-12-24 11:43:03 | `6e171a30c765ba110fd707dfadda080805085c41415ec8a04e15df7ae1357942` |
| 11 | `abyss_surround_iphone_4k` | **used** | `masters/surround_iphone_master.jpg` -> `export/surround_iphone.png` | `gemini-nano-banana-3` | 4K (9:16) | 3060x5440 | 2026-12-24 11:43:04 | `1530038a5515268cd80cb1a84ac8b6cfc045a2e553b73e020c04105fb5d03af2` |
| 12 | `abyss_music_multiball` | **superseded (v1 -> `abyss_music_multiball_v2`)** | legacy v1 `audio/music_multiball.wav` (replaced by 150 BPM Victorian big-band brass `music_multiball_v2_raw.wav`) | `lyria-4` | 48 kHz stereo MP3 -> WAV | 3,501,248 bytes raw | 2026-12-24 11:43:47 | `20752dc4e5a048768dcf5f6302f5bf8be31ef7696ad8f320cee31c90d6d8292b` |
| 13 | `abyss_background_4k` | **used** | `masters/background_master.jpg` -> `export/background.png`, `background_hi.png` | `gemini-nano-banana-3` | 4K (4:5) | 3634x4544 | 2026-12-24 11:43:50 | `7baca28d8f437fbae63f9d57d40df785f78f6df65b67f7b2f7acbf5da08cf4af` |
| 14 | `abyss_music_main` | **used** | `audio/music_main_loop.wav` (48 kHz stereo seamless loop, 135 BPM D Dorian, 12 bars / 48 beats) | `lyria-4` | 48 kHz stereo MP3 -> WAV | 3,521,408 bytes raw | 2026-12-24 11:43:53 | `fb08fc7f0c76b74636a727620e3ee41daa52be2d83228baf9be6bc22fe1f7da6` |
| 15 | `abyss_music_wizard` | **used** | `audio/music_wizard_mode.wav` (48 kHz stereo seamless loop, 163 BPM F#m->A, 16 bars / 64 beats) | `lyria-4` | 48 kHz stereo MP3 -> WAV | 3,206,912 bytes raw | 2026-12-24 11:43:56 | `c71a7ff55417bc16e750b87b5df9db3ac2f4505f565fd1b816bb6f6b45bb9d85` |
| 16 | `abyss_toy_anglerfish_open` | **rejected** | blocked by safety filter on wording; replaced by v2 | `gemini-nano-banana-3` | 1K (1:1) | none | 2026-12-24 11:44:05 | `n/a` |
| 17 | `abyss_sling_plastic` | **superseded (v1)** | legacy v1 `masters/plastic_sling_left.png` (replaced by `export/slingshots.png` in v3–v5) | `gemini-nano-banana-3` | 1K (3:4) | 864x1152 | 2026-12-24 11:44:17 | `e0f65375c52f198d671d7b313433c6a9a04d49304ce370620ddf3716302d6ca9` |
| 18 | `abyss_background_lit_4k` | **used** | `masters/background_lit_master.jpg` -> `export/background_lit.png`, `background_lit_hi.png`, `gi.png`, `gi_hi.png` | `gemini-nano-banana-3` | 4K (4:5) | 3634x4544 | 2026-12-24 11:45:52 | `da377262e7633b67c35059c684d653e60e81c8acb5805425c32403fc9e95eb00` |
| 19 | `abyss_toy_anglerfish_open_v2` | **superseded (v1)** | legacy v1 `masters/toy_anglerfish_open.png` (replaced by 3-layer articulated `toy_anglerfish_{body,jaw,throat}.png`) | `gemini-nano-banana-3` | 1K (1:1) | 1024x1024 | 2026-12-24 11:46:07 | `f04022834eab2e381a7327db55365ab2694df22fa5c2c7a132d3da7689752b50` |

## 2. Built-in Image Tool Cutouts (Native RGBA PNG Masters)

| # | Master File | Status | Role | Model | True Size | Date | SHA-256 |
|---|---|---|---|---|---|---|---|
| 1 | `masters/toy_anglerfish_closed.png` | **used** | Centerpiece toy closed-jaw frame | `gemini-nano-banana-3 (built-in image-generator)` | 1024x1024 | 2026-12-24 | `33107c38cf6562e87bcc031d015bea9eced71c05b5dd5ce8fc25d05948a8f934` |
| 2 | `masters/toy_ferris_wheel.png` | **used** | Secondary moving toy Sunken Ferris Wheel rotor | `gemini-nano-banana-3 (built-in image-generator)` | 1024x1024 | 2026-12-24 | `9523627aea09db9f2ed1075af8ba193c8896e5513b27a9c62b51eb1321e520e3` |
| 3 | `masters/bumper_jelly_cyan.png` | **used** | Jellyfish pop bumper master (hue-shifted to cyan/magenta/lime/uv preserving chrome bezel) | `gemini-nano-banana-3 (built-in image-generator)` | 1024x1024 | 2026-12-24 | `2be1e2f7c7b9cd412c82be08d87861a8c3f70b9ad48cad65e8436cdcd5bbef33` |
| 4 | `masters/spinner_starfish.png` | **used** | Starfish brass spinner blade | `gemini-nano-banana-3 (built-in image-generator)` | 1024x1024 | 2026-12-24 | `8240ccc7eff6740b5f2f056ce0412dd9919e4bae658b5c12e8c174f94dc76b83` |
| 5 | `masters/captive_nautilus.png` | **used** | Captive Nautilus Pearl orb | `gemini-nano-banana-3 (built-in image-generator)` | 1024x1024 | 2026-12-24 | `8047a39235ba26c1ff56c4b681768c507d221b2d64557c3f0263a3558e25de10` |
| 6 | `masters/ball_skin.png` | **used** | Abyss Carnival mirror-silver steel pinball skin | `gemini-nano-banana-3 (built-in image-generator)` | 1024x1024 | 2026-12-24 | `1fa45bc438b6f84b5630830aef56a2750bbbb82d91292da241216fd6e88b3995` |
| 7 | `masters/flipper_skin.png` | **used** | Abyss Carnival flipper bat skin | `gemini-nano-banana-3 (built-in image-generator)` | 1344x756 | 2026-12-24 | `629dd29c912791f316e1db8a163e6baf0f623abba04e9baf5a0b6ce7974db9fc` |
| 8 | `masters/plunger_skin.png` | **used** | Abyss Carnival shooter plunger skin | `gemini-nano-banana-3 (built-in image-generator)` | 864x1152 | 2026-12-24 | `06a1e6cfa51e4b75e4ce7128588cf250784d74d1faba25e65ef819a43a90a54e` |
| 9 | `masters/flasher_dome.png` | **used** | Faceted crystal flasher dome master | `gemini-nano-banana-3 (built-in image-generator)` | 1024x1024 | 2026-12-24 | `83f3e7d057d0978704df2c5c16258468c4b780ea439b673ae0c3a7feb340eb78` |

## 3. Active Audio Assets (`audio/*.wav`, v9 — 134 Active Files)

All **134 active audio files** in `tools/art/tables/abyss_carnival/audio/` (`48 kHz 16-bit stereo WAV`, `35.3 MB` total) are **AI-made with Google models, not recorded with a microphone** (`lyria-4`, `gemini-omni-1.2-flash`, and `gemini-3.8-flash-tts`), sliced, layered, and mastered deterministically by `tools/art/tables/abyss_carnival/make_audio.py` and `tools/art/tables/announcer_chain.py` (see `tools/art/tables/ANNOUNCER.md`). Zero procedural sine-wave synthesis effects and zero third-party stock audio clips are used. Every row below corresponds 1:1 to an active WAV file on disk.

| Active File (`audio/`) | Kind | Google Model(s) | Date | Source Take(s) | Duration | SHA-256 |
| :--- | :--- | :--- | :---: | :--- | :---: | :--- |
| `music_main_loop.wav` | Music | `lyria-4` | 2026-12-24 | `music_main_loop.wav` | 21.33 s | `d0b127075b39bbda157d96e90b6c8ae21eda296e066a9da88cfa1e7053239f43` |
| `music_multiball.wav` | Music | `lyria-4` | 2026-12-24 | `music_multiball_v2_raw.wav` | 25.60 s | `0254038398ccec7c6969f7684913a8b5aa48482f9d6dabbdcf9b395ba5a99e11` |
| `music_wizard_mode.wav` | Music | `lyria-4` | 2026-12-24 | `music_wizard_mode.wav` | 23.56 s | `65382ce7f1ef27cbd1d5d65021edb752c4a9466b144cd855acfcc6c013a81440` |
| `loop_playfield_glide.wav` | Physics Loop | `gemini-omni-1.2-flash` | 2026-12-24 | `omni_smooth_roll_v3.wav`, `omni_mech_fix_v3.wav` | 2.00 s | `9cd2d3b638fe028e85ba474265ca5734a9d6fcbb66666437ed955f5d1742d334` |
| `loop_abyss_chute.wav` | Physics Loop | `gemini-omni-1.2-flash` | 2026-12-24 | `omni_smooth_roll_v3.wav`, `omni_mech_fix_v3.wav` | 2.00 s | `9e581095ea93065666fa7f9ef72a1b680ddc43b1a45288dc034f9503b53007ae` |
| `loop_coaster_chute.wav` | Physics Loop | `gemini-omni-1.2-flash` | 2026-12-24 | `omni_smooth_roll_v3.wav`, `omni_mech_fix_v3.wav` | 2.00 s | `503e9af6378bb9e7fd3e2437b6c13fb5d4401bf7925cbd63b5805fdcac7d8be1` |
| `loop_wireform_return.wav` | Physics Loop | `gemini-omni-1.2-flash` | 2026-12-24 | `omni_loop_wireform_v2.wav`, `omni_smooth_roll_v3.wav`, `omni_mech_fix_v3.wav` | 2.00 s | `533a0d5ec733393d33df6ce5d23d02442f48db2f23f3e3bf6f8527db4c677e0b` |
| `sfx_flip_left_01.wav` | SFX | `gemini-omni-1.2-flash` | 2026-12-24 | `omni_flippers_slings.wav`, `omni_kraken_tower.wav`, `omni_jelly_bumpers.wav` | 0.20 s | `e63d109ea3defc13523c46318ef2665e4be564f1249d0d7b472e1d7829378188` |
| `sfx_flip_left_02.wav` | SFX | `gemini-omni-1.2-flash` | 2026-12-24 | `omni_flippers_slings.wav`, `omni_kraken_tower.wav`, `omni_jelly_bumpers.wav` | 0.20 s | `c6bb54acd26f51f139875f65800ca9e1485dd28b8d8826a762cbe4d3fe86740e` |
| `sfx_flip_left_03.wav` | SFX | `gemini-omni-1.2-flash` | 2026-12-24 | `omni_flippers_slings.wav`, `omni_anglerfish_maw.wav`, `omni_jelly_bumpers.wav` | 0.20 s | `72ef3bb3b8ebaa31b5fb5a383300620bec325a3b5de1b1d5cf950cf39be667be` |
| `sfx_flip_right_01.wav` | SFX | `gemini-omni-1.2-flash` | 2026-12-24 | `omni_flippers_slings.wav`, `omni_targets_drops.wav`, `omni_jelly_bumpers.wav` | 0.20 s | `aa9fb52c9f98b06d94cecca188b567e1da5ce7cca80f522e8492f2f44171df69` |
| `sfx_flip_right_02.wav` | SFX | `gemini-omni-1.2-flash` | 2026-12-24 | `omni_flippers_slings.wav`, `omni_targets_drops.wav`, `omni_jelly_bumpers.wav` | 0.20 s | `67e3cbf6c4c4b0f82b8af4bb4c40f66c113781d0d97ff788fc0fac8c612942fa` |
| `sfx_flip_right_03.wav` | SFX | `gemini-omni-1.2-flash` | 2026-12-24 | `omni_flippers_slings.wav`, `omni_targets_drops.wav`, `omni_jelly_bumpers.wav` | 0.20 s | `422b6576db90309b9fdee56888e761e0286320ae30cb26ed9f56705d429abe9f` |
| `sfx_upper_flipper_01.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `omni_flippers_slings.wav`, `omni_captive_prism.wav`, `lyria_glass_crystals.wav` | 0.22 s | `aa1eba5fbfcfe0c1866b073d21c19723baa6c6aa04f1e9472959896bc58f775f` |
| `sfx_upper_flipper_02.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `omni_flippers_slings.wav`, `omni_captive_prism.wav`, `lyria_glass_crystals.wav` | 0.22 s | `24eb01961efeb6f63e74c5c6764c54f0e26e9d6d45f69582712bc8cd1f5d65e9` |
| `sfx_upper_flipper_03.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `omni_flippers_slings.wav`, `omni_captive_prism.wav`, `lyria_glass_crystals.wav` | 0.22 s | `c5f9a70de4663f039c13c4b0482c72074bb4e1f409236fdae298ab31986be406` |
| `sfx_slingshot_s01.wav` | SFX | `gemini-omni-1.2-flash` | 2026-12-24 | `omni_flippers_slings.wav` | 0.20 s | `5967d15a1f5de2aa4c86857b536704d8fce5ea4b9d3c8fa5523d7e34d9046976` |
| `sfx_slingshot_s02.wav` | SFX | `gemini-omni-1.2-flash` | 2026-12-24 | `omni_flippers_slings.wav` | 0.21 s | `595e59be11139aef55fa9d17c9edc7fa49882f534d611cadc9a588b753283698` |
| `sfx_slingshot_h01.wav` | SFX | `gemini-omni-1.2-flash` | 2026-12-24 | `omni_flippers_slings.wav` | 0.19 s | `4daabafa953108403116634ab208169805c42d159dae29e2a033c2d2d16f853b` |
| `sfx_slingshot_h02.wav` | SFX | `gemini-omni-1.2-flash` | 2026-12-24 | `omni_flippers_slings.wav` | 0.22 s | `dbfa1187326eee8054e24359a68418d95cbe6956ba931bfdf2b80e804066da66` |
| `sfx_slingshot_h03.wav` | SFX | `gemini-omni-1.2-flash` | 2026-12-24 | `omni_flippers_slings.wav` | 0.20 s | `d9f88a25b74eb8d258146fc40806bc5f065f23b0c0b158dd5dbb40268e23e7b6` |
| `sfx_bumper_jelly_s01.wav` | SFX | `gemini-omni-1.2-flash` | 2026-12-24 | `omni_jelly_bumpers.wav`, `omni_jelly_bumpers_v2.wav`, `omni_captive_prism.wav` | 0.24 s | `c0fdd86b001730e135895d54409bca946218a0ba998b4de98589abf46f49f0fa` |
| `sfx_bumper_jelly_s02.wav` | SFX | `gemini-omni-1.2-flash` | 2026-12-24 | `omni_jelly_bumpers.wav`, `omni_jelly_bumpers_v2.wav`, `omni_captive_prism.wav` | 0.23 s | `923293e1acb25484cae0296979506664b3b306808b5987d678597876ed65dfa0` |
| `sfx_bumper_jelly_s03.wav` | SFX | `gemini-omni-1.2-flash` | 2026-12-24 | `omni_jelly_bumpers.wav`, `omni_jelly_bumpers_v2.wav`, `omni_captive_prism.wav` | 0.23 s | `16849f1951ee1ef1c144751ba598e1a804d8e15fbf1b35a5a4f1f0dd5f03fb8c` |
| `sfx_bumper_jelly_h01.wav` | SFX | `gemini-omni-1.2-flash` | 2026-12-24 | `omni_jelly_bumpers_v2.wav`, `omni_jelly_bumpers.wav`, `omni_captive_prism.wav` | 0.22 s | `9c6c4893b0183c80884e17484b675a34ce8be27ae4f0585463f323a50cd7d481` |
| `sfx_bumper_jelly_h02.wav` | SFX | `gemini-omni-1.2-flash` | 2026-12-24 | `omni_jelly_bumpers_v2.wav`, `omni_jelly_bumpers.wav`, `omni_captive_prism.wav` | 0.22 s | `9d3bfdf2cdea03fa002434fa6f3ca52f218b2803bc5a9cf491ed24377a1fb791` |
| `sfx_bumper_jelly_h03.wav` | SFX | `gemini-omni-1.2-flash` | 2026-12-24 | `omni_jelly_bumpers_v2.wav`, `omni_jelly_bumpers.wav`, `omni_captive_prism.wav` | 0.22 s | `594d7c07eadcf698637637d307a596503fd1392d7a8aae077132d9f04e5b72f1` |
| `sfx_bumper_jelly_h04.wav` | SFX | `gemini-omni-1.2-flash` | 2026-12-24 | `omni_jelly_bumpers_v2.wav`, `omni_jelly_bumpers.wav`, `omni_captive_prism.wav` | 0.22 s | `95a0d3bcae2422cd3196a2616b15287c913317a4bd2b151735a1b844bc7afc75` |
| `sfx_jaw_drop_s01.wav` | SFX | `gemini-omni-1.2-flash` | 2026-12-24 | `omni_targets_drops.wav` | 0.24 s | `74419c0f461edca98bfeea47e3aae186b92e698303cb48642ff4c8b955731316` |
| `sfx_jaw_drop_s02.wav` | SFX | `gemini-omni-1.2-flash` | 2026-12-24 | `omni_targets_drops.wav` | 0.24 s | `e66f4272c46d9e636c9f2b9d2f5d13b3b15b1b1842ef1a70dc0b862ee61812bb` |
| `sfx_jaw_drop_h01.wav` | SFX | `gemini-omni-1.2-flash` | 2026-12-24 | `omni_targets_drops.wav` | 0.25 s | `a51d72298fb4f201f85c07a5e010a1b103969de9dcf728b7c0361e3b0c23a211` |
| `sfx_jaw_drop_h02.wav` | SFX | `gemini-omni-1.2-flash` | 2026-12-24 | `omni_targets_drops.wav` | 0.25 s | `51b3c1dc1e8f65db208d275cef7f60c7c2fa9280521734b6a1b9f1132a4748e1` |
| `sfx_jaw_drop_h03.wav` | SFX | `gemini-omni-1.2-flash` | 2026-12-24 | `omni_targets_drops.wav` | 0.25 s | `0b3a70c79d18b1969d928bf815273186fbb8791d4b56568500fd728a53417076` |
| `sfx_ride_standup_s01.wav` | SFX | `gemini-omni-1.2-flash` | 2026-12-24 | `omni_targets_drops.wav` | 0.23 s | `5fd03e9b9e2b081a1bc9017c3aaff9ed805cff493508a037216df17891ba0e31` |
| `sfx_ride_standup_s02.wav` | SFX | `gemini-omni-1.2-flash` | 2026-12-24 | `omni_targets_drops.wav` | 0.24 s | `158adae84fb3ff152b5c12a538804ea98342cf08523e60b48d0dd3b1e450b5f9` |
| `sfx_ride_standup_h01.wav` | SFX | `gemini-omni-1.2-flash` | 2026-12-24 | `omni_targets_drops.wav` | 0.26 s | `6902a32d173d3a14942af00109bc3a18ed6033617338cfe56e10cd00f2bd0700` |
| `sfx_ride_standup_h02.wav` | SFX | `gemini-omni-1.2-flash` | 2026-12-24 | `omni_targets_drops.wav` | 0.26 s | `351f431372e3368523c7b353ec655e6f3fe03d3c92830a4c4e8abb284a2807ce` |
| `sfx_ride_standup_h03.wav` | SFX | `gemini-omni-1.2-flash` | 2026-12-24 | `omni_targets_drops.wav` | 0.24 s | `d65d1aa6b8c66b0f2f7b3da977c43d121a9441d26251885eb5efdbc216ee92af` |
| `sfx_ride_standup_h04.wav` | SFX | `gemini-omni-1.2-flash` | 2026-12-24 | `omni_targets_drops.wav` | 0.26 s | `ceb48f8fcac2a5c4d95dd1c3e57061de8c4e825523f0b731bbd9b15ebe396d07` |
| `sfx_spinner_starfish_01.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `omni_spinners_rollovers.wav`, `omni_captive_prism.wav`, `lyria_glass_crystals.wav` | 0.11 s | `23b16ac6acbe504bfadf82f11e1b874f9cbbf09c7aa1ac5e42f43d9a3dddd16e` |
| `sfx_spinner_starfish_02.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `omni_spinners_rollovers.wav`, `omni_jelly_bumpers.wav`, `lyria_glass_crystals.wav` | 0.11 s | `6d11d4699bea19cd3250872234e5ce733dcfffda2a764f3d734896c61bc7b17d` |
| `sfx_spinner_starfish_03.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `omni_spinners_rollovers.wav`, `omni_jelly_bumpers.wav`, `lyria_glass_crystals.wav` | 0.11 s | `9bd2a54c0a59719a51513d693db1ac4f17f6d4b1155f547d33be4534db6993a6` |
| `sfx_spinner_starfish_04.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `omni_spinners_rollovers.wav`, `omni_captive_prism.wav`, `lyria_glass_crystals.wav` | 0.11 s | `ff90aa998374d6b1541597fb43d5553e6ffdfb1919b8797a50ef0095fe7702d9` |
| `sfx_rollover_tick_01.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `omni_spinners_rollovers.wav`, `omni_captive_prism.wav`, `lyria_glass_crystals.wav` | 0.16 s | `b5c8425aa5d7fe5d56259507557b4e3d30ece14d3bf8dc350ae395aa975fb276` |
| `sfx_rollover_tick_02.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `omni_spinners_rollovers.wav`, `omni_captive_prism.wav`, `lyria_glass_crystals.wav` | 0.16 s | `09c8ce31c0807231a880adaae3fa9eed37e4dc4435f02523d180ee2f55807ec5` |
| `sfx_rollover_tick_03.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `omni_spinners_rollovers.wav`, `omni_captive_prism.wav`, `lyria_glass_crystals.wav` | 0.15 s | `30f5d5eec03a6b599c63cbaee7e70a3cb4fefd46cfd1a0d71bc275686090f466` |
| `sfx_captive_prism_s01.wav` | SFX | `gemini-omni-1.2-flash` | 2026-12-24 | `omni_captive_prism.wav` | 0.41 s | `3f118ba9ce23e9da5fab440ebd47e7d63c0c94c66632d186210c5d1b2e3a1c11` |
| `sfx_captive_prism_s02.wav` | SFX | `gemini-omni-1.2-flash` | 2026-12-24 | `omni_captive_prism.wav` | 0.41 s | `5d4fe45815218072a5b3b16f2d9f0255a7fc2fa92b376125f288b866cc8d86b8` |
| `sfx_captive_prism_h01.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `omni_captive_prism.wav`, `lyria_glass_crystals.wav` | 0.47 s | `6dc535d234b9c74251aa02268958da9f51d0432e8e1e933f5f37546057348d2d` |
| `sfx_captive_prism_h02.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `omni_captive_prism.wav`, `lyria_glass_crystals.wav` | 0.45 s | `06811eefe9b9b604611c8b81e915df3f6da606ecffb57882c2ee2f09b4c1a023` |
| `sfx_captive_prism_h03.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `omni_captive_prism.wav`, `lyria_glass_crystals.wav` | 0.47 s | `46ab394163d9e16dbb850ebcd78a688e94935b16fa32f4a341aefdd152939847` |
| `sfx_nudge_01.wav` | SFX | `gemini-omni-1.2-flash` | 2026-12-24 | `omni_nudge_tilt_drain.wav`, `omni_anglerfish_maw.wav`, `omni_jelly_bumpers.wav` | 0.29 s | `50a6711d95ec5192731cc6d63abf608243f47601d158b5aa3d5be6c3c8c3dee7` |
| `sfx_nudge_02.wav` | SFX | `gemini-omni-1.2-flash` | 2026-12-24 | `omni_nudge_tilt_drain.wav`, `omni_kraken_tower.wav`, `omni_jelly_bumpers.wav` | 0.29 s | `fc442f4c2c110a328b8bf53a0dd91f1ec6995039fee555893768cca04767e0bb` |
| `sfx_nudge_03.wav` | SFX | `gemini-omni-1.2-flash` | 2026-12-24 | `omni_nudge_tilt_drain.wav`, `omni_anglerfish_maw.wav`, `omni_jelly_bumpers.wav` | 0.29 s | `4a92b8293850cf681ab4652da093789897665661f9c78df82a9818be225d1c7b` |
| `sfx_launch_01.wav` | SFX | `gemini-omni-1.2-flash` | 2026-12-24 | `omni_plunger_vuk_kickback.wav`, `omni_orbit_ramp_whoosh.wav`, `omni_jelly_bumpers.wav` | 0.97 s | `68066700569b940c286653c35639bcc43edf17439d87c5301393e1f4d49d0814` |
| `sfx_launch_02.wav` | SFX | `gemini-omni-1.2-flash` | 2026-12-24 | `omni_plunger_vuk_kickback.wav`, `omni_orbit_ramp_whoosh.wav`, `omni_jelly_bumpers.wav` | 0.92 s | `11ebc7dd0a848ce92ab7d999fcac0cc8ce6eea268ec4316a72f1d9651fdccaa7` |
| `sfx_geyser_vuk_01.wav` | SFX | `gemini-omni-1.2-flash` | 2026-12-24 | `omni_maw_vuk_v4.wav`, `omni_plunger_vuk_kickback.wav` | 0.96 s | `5876afe39eb636fa1dee51344a71433a2c458834855872cbe99f11e90074ce0d` |
| `sfx_geyser_vuk_02.wav` | SFX | `gemini-omni-1.2-flash` | 2026-12-24 | `omni_maw_vuk_v4.wav`, `omni_plunger_vuk_kickback.wav` | 1.02 s | `4acb69938b37532f667c3f6310839834a290263334064466cf3ecdb24bee902c` |
| `sfx_hole_out_01.wav` | SFX | `gemini-omni-1.2-flash` | 2026-12-24 | `omni_plunger_vuk_kickback.wav`, `omni_jelly_bumpers.wav` | 0.51 s | `396f3d4cecb117850f7eca87542d5ad52ec575e424e7eb556a1b851e8e2fb3d6` |
| `sfx_hole_out_02.wav` | SFX | `gemini-omni-1.2-flash` | 2026-12-24 | `omni_plunger_vuk_kickback.wav`, `omni_jelly_bumpers.wav`, `omni_ticket_ferris_orbit.wav` | 0.48 s | `a02d08d97d700579c7360a47a218e62e87ae1b1d6e6e18b0a187e48fb32b0015` |
| `sfx_save_post_kickback_01.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `omni_plunger_vuk_kickback.wav`, `lyria_glass_crystals.wav` | 0.51 s | `d1de7967642c3ff14162e32ec6cec71bd4535831824954180353699e55a89ed5` |
| `sfx_save_post_kickback_02.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `omni_plunger_vuk_kickback.wav`, `lyria_glass_crystals.wav` | 0.48 s | `61f3ecbfb1eccf008ec00f585d406915a1e1ff3cec52850405a97b06f61a4c82` |
| `sfx_left_orbit_01.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `omni_ticket_ferris_orbit.wav`, `lyria_ramps_combos.wav` | 0.64 s | `efa5a47a7a908bb3b4c25d5871e50fe862784ef8188c4e381cf2a8b67c0ab0cf` |
| `sfx_left_orbit_02.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `omni_orbit_ramp_whoosh.wav`, `lyria_ramps_combos.wav` | 0.65 s | `571dea4175e0123386b343b23c790e239d979346ced14d9f158c70c262e66e3f` |
| `sfx_left_orbit_03.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `omni_ticket_ferris_orbit.wav`, `lyria_glass_crystals.wav` | 0.65 s | `da149aed92580e8ff8afcc3663c1a7036b327e90e1d0b39eedeb88134473bf7e` |
| `sfx_ramp_abyss_01.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `omni_orbit_ramp_whoosh.wav`, `lyria_ramps_combos.wav` | 0.90 s | `03f454e514a427ccc7d3aa3b31c8462bb33e3d99aa7fc53249419c896d55d3fd` |
| `sfx_ramp_abyss_02.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `omni_orbit_ramp_whoosh.wav`, `lyria_ramps_combos.wav` | 0.90 s | `985b03680eb7292c9e81c6739f3cf5ba72acc02112eb5ead1a0a19a9a2d568a4` |
| `sfx_ramp_abyss_03.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `omni_orbit_ramp_whoosh.wav`, `lyria_ramps_combos.wav` | 0.91 s | `b3285dc9865815ecc7fb4b654be8cd3fcba2d067b8e9130b5a480a194a513843` |
| `sfx_ramp_coaster_01.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `omni_orbit_ramp_whoosh.wav`, `lyria_ramps_combos.wav`, `omni_ticket_ferris_orbit.wav` | 0.91 s | `5ea9e0aa9a8fb822e28c6498485ddfe85076f28cd313d411a4f2738229a8f709` |
| `sfx_ramp_coaster_02.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `omni_orbit_ramp_whoosh.wav`, `lyria_ramps_combos.wav`, `omni_ticket_ferris_orbit.wav` | 0.91 s | `f2769b7cfad9a3862c75d199bd448c7c334132a0e599ec13dc8cbd8e9e0f1e8e` |
| `sfx_ramp_coaster_03.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `omni_orbit_ramp_whoosh.wav`, `lyria_ramps_combos.wav`, `omni_ticket_ferris_orbit.wav` | 0.92 s | `f4b5adc7ee5c33b9c27f71117d3eafcaf9508b58a2fb42085c3cb398715eb15c` |
| `sfx_ticket_booth_01.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `omni_ticket_ferris_orbit.wav`, `lyria_modes_mystery.wav`, `omni_captive_prism.wav` | 0.88 s | `1a39e9341849b3a5daf0539d1a90716d7d256cd9ec9b4a20376a23477d173791` |
| `sfx_ticket_booth_02.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `omni_ticket_ferris_orbit.wav`, `lyria_modes_mystery.wav`, `omni_captive_prism.wav` | 0.87 s | `6cb5d84c9185b9889c3eccaa7fa9781356c0712d117d06bf7e31fc4fef13ceb3` |
| `sfx_ferris_diverter_01.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `omni_ticket_ferris_orbit.wav`, `lyria_modes_mystery.wav` | 0.70 s | `3f1045976d018f1bc4d53ef727582332d14cf562cd963def94366dad8e120eb7` |
| `sfx_ferris_diverter_02.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `omni_ticket_ferris_orbit.wav`, `lyria_modes_mystery.wav` | 0.70 s | `10213a1af52433ab1dae808f57d9a89e760e8b0029abadefdc803ffabcf31e79` |
| `sfx_ferris_diverter_03.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `omni_ticket_ferris_orbit.wav`, `lyria_glass_crystals.wav` | 0.67 s | `9596fa29d15281bf818e4f441d9cc3c315861e2591ab0c1318906bfc1e14f437` |
| `sfx_maw_jaw_open_01.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `omni_maw_vuk_v4.wav`, `lyria_saves_sad.wav` | 1.45 s | `dfd73d2e291adadac3dd899cc18c138f260e353c8954fee1db98302b08793054` |
| `sfx_ball_lock_01.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `omni_anglerfish_maw.wav`, `lyria_fanfares_big.wav` | 1.26 s | `2e9ba79ea357a65a3bc2276f12456b418e15ea9254ed319ca3b9221f5315d6ee` |
| `sfx_ball_lock_02.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `omni_anglerfish_maw.wav`, `lyria_fanfares_big.wav` | 1.26 s | `d78281727fdfe710961d9bf63671edc988aed396e8230e53e7cb2bccb6e71efa` |
| `sfx_kraken_spire_rise_01.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `omni_kraken_tower.wav`, `lyria_saves_sad.wav` | 1.59 s | `88d1234c944328efae26c7738fb542f2990f95123a0bc71cd9103d5e2730396d` |
| `sfx_kraken_spire_hit_s01.wav` | SFX | `gemini-omni-1.2-flash` | 2026-12-24 | `omni_kraken_tower.wav` | 0.48 s | `356e47638a1da518c9396d6cb93f94c55e40aadbc17cd9af3668fad897af8fb5` |
| `sfx_kraken_spire_hit_s02.wav` | SFX | `gemini-omni-1.2-flash` | 2026-12-24 | `omni_kraken_tower.wav` | 0.46 s | `61c4c36cc1ea3eea5070f5660fb8496f59786a6f3360845c03edbdcb885ab0ef` |
| `sfx_kraken_spire_hit_h01.wav` | SFX | `gemini-omni-1.2-flash` | 2026-12-24 | `omni_kraken_tower.wav`, `omni_captive_prism.wav` | 0.54 s | `94a6a1bc23671ca370d5ccd4687ab10154e055810176b1931b8316eea882eb14` |
| `sfx_kraken_spire_hit_h02.wav` | SFX | `gemini-omni-1.2-flash` | 2026-12-24 | `omni_kraken_tower.wav` | 0.56 s | `7221ebb6c3298354b4c2a2ba9a338b592c2470bed15e37f8da6189223229524e` |
| `sfx_kraken_spire_hit_h03.wav` | SFX | `gemini-omni-1.2-flash` | 2026-12-24 | `omni_kraken_tower.wav`, `omni_targets_drops.wav` | 0.53 s | `94845383805bd74202ca2ae1d6bff09f8507ad78c893871b9b8e6c1b1114c9ac` |
| `sfx_kraken_spire_hit_h04.wav` | SFX | `gemini-omni-1.2-flash` | 2026-12-24 | `omni_kraken_tower.wav`, `omni_targets_drops.wav` | 0.60 s | `c0333b92e2ffe1f19c5dae580f561d456fa21344cf03e6e946e1aec70b97fc34` |
| `sfx_kraken_spire_lower_01.wav` | SFX | `gemini-omni-1.2-flash` | 2026-12-24 | `omni_kraken_tower.wav`, `omni_mech_fix_v3.wav` | 0.98 s | `b9c0bb3a24af21f924eee2d0f10476da3ea6475838c58b1d86a7ddd6c300089a` |
| `sfx_combo_chime_01.wav` | SFX | `lyria-4 + gemini-omni-1.2-flash` | 2026-12-24 | `lyria_glass_crystals.wav`, `omni_captive_prism.wav` | 0.56 s | `5c49d5ec4461acc0da995021dfa1cdf7f0d7b14c28c1dd45cbe5a4b83b95faa1` |
| `sfx_combo_chime_02.wav` | SFX | `lyria-4 + gemini-omni-1.2-flash` | 2026-12-24 | `lyria_glass_crystals.wav`, `omni_captive_prism.wav` | 0.60 s | `561dfebe872161c1cf8014270c43e0dee8e56e1ad6ddb1cd01712b95ba7894a5` |
| `sfx_combo_chime_03.wav` | SFX | `lyria-4 + gemini-omni-1.2-flash` | 2026-12-24 | `lyria_ramps_combos.wav`, `omni_captive_prism.wav` | 0.58 s | `bc5178519dc3b77ad9378e6fd29176011b85e1d92739e86ed617e524e590a161` |
| `sfx_voltage_up_01.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `omni_captive_prism.wav`, `lyria_glass_crystals.wav` | 1.13 s | `d1e8f2311158ecd74d8b9e043a7615cacc31c6eff0cb8e62506298bc612f480d` |
| `sfx_voltage_up_02.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `omni_captive_prism.wav`, `lyria_ramps_combos.wav` | 0.98 s | `164a0d4485f625789a02b4be66ed00a6314572bfe53ad473d1becab073f44e26` |
| `sfx_skill_shot_01.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `omni_ticket_ferris_orbit.wav`, `lyria_fanfares_big.wav`, `omni_captive_prism.wav` | 1.09 s | `6976bf582a9d962236df851093b870bfec175a827e1c35ebf9cac01bb1786842` |
| `sfx_skill_shot_02.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `omni_ticket_ferris_orbit.wav`, `lyria_fanfares_big.wav`, `omni_captive_prism.wav` | 1.09 s | `7e554b1fefef96ee21f99108065606116a159e192eba9272a48565fd2b86ef12` |
| `sfx_mode_start_01.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `omni_ticket_ferris_orbit.wav`, `lyria_modes_mystery.wav` | 1.25 s | `99f6cd1eb33c27cebeac87f97d17bb13768edef1698950e15fc2bc00da175eb3` |
| `sfx_mode_start_02.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `omni_ticket_ferris_orbit.wav`, `lyria_modes_mystery.wav` | 1.25 s | `45ad1caa2ea0e80b6e7d4caeaddd88a436985e0de9fedaa28229f9748491c906` |
| `sfx_mode_complete_01.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `omni_captive_prism.wav`, `lyria_modes_mystery.wav` | 1.31 s | `c25d4f1b082195ff91ceb1f70dd7b672ad5ac9888ec1d0ca25f9b81cc6f8efb9` |
| `sfx_mode_complete_02.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `omni_captive_prism.wav`, `lyria_fanfares_big.wav` | 2.26 s | `12549f414cc68aa52cf86bf43d3389b96053df70c4c38f4137dd6569b607c0a9` |
| `sfx_mode_timeout_01.wav` | SFX | `lyria-4 + gemini-omni-1.2-flash` | 2026-12-24 | `lyria_saves_sad.wav`, `omni_mech_fix_v3.wav` | 1.10 s | `5813b29bf3a940dc0a9cfffcb9e96097eb13262ec0975ec643e8d9b4b5400b28` |
| `sfx_mystery_01.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `omni_ticket_ferris_orbit.wav`, `lyria_modes_mystery.wav`, `omni_captive_prism.wav` | 1.16 s | `7f242eaf519356d45ef0df045d2cb2d16d00a0a3778da15feacc4cf8b590ce85` |
| `sfx_mystery_02.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `omni_ticket_ferris_orbit.wav`, `lyria_modes_mystery.wav`, `omni_captive_prism.wav` | 1.17 s | `6583f81595c4ebee51bd2e903058c4be33e069175d0874f1cb7c38105d7d26a2` |
| `sfx_ball_saved_01.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `omni_captive_prism.wav`, `lyria_saves_sad.wav`, `omni_ticket_ferris_orbit.wav` | 1.19 s | `89d5da7a9b90d5ea3f8e7936ffe682a1ba01935896a403e40a33b5ac05f2a026` |
| `sfx_extra_ball_01.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `omni_captive_prism.wav`, `lyria_fanfares_big.wav` | 1.66 s | `76c2a62cbd043503b458f4cb06b88b9dcdc6ce7fbee78cc29d74c261746cf514` |
| `sfx_jackpot_01.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `omni_kraken_tower.wav`, `lyria_fanfares_big.wav` | 1.56 s | `79b4e4a3769bab13bf59fa689a77196dafcb2b694cad2c71ba404e70cbb79342` |
| `sfx_jackpot_02.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `omni_kraken_tower.wav`, `lyria_fanfares_big.wav` | 1.56 s | `df6ced5b93a4e64d424b1840ae811cc4ad6544a450e1c14e3eaa9d78076a1e57` |
| `sfx_jackpot_03.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `omni_kraken_tower.wav`, `lyria_fanfares_big.wav` | 1.56 s | `60deb455c617803c75c1f76dc787dabfaded06e9aae59f5811d87901856783e5` |
| `sfx_tilt_warn_01.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `omni_targets_drops.wav`, `omni_kraken_tower.wav`, `lyria_saves_sad.wav` | 0.65 s | `d09ec22db53506807a18562b9d0d7bc34ee2cdc145a29df48f8c6b4efd2c0e91` |
| `sfx_tilt_warn_02.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `omni_captive_prism.wav`, `omni_kraken_tower.wav`, `lyria_saves_sad.wav` | 0.75 s | `a9032d025a04da78d6a4d860af441e5cfe8a0e976657b61a0a641bd21d1d65d4` |
| `sfx_tilt_01.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `omni_nudge_tilt_drain.wav`, `omni_kraken_tower.wav`, `lyria_saves_sad.wav` | 1.21 s | `ba7a59263fff4b67ad200e39c3ce5bf9b68fe571296d6b06d3be04cd337e0d02` |
| `sfx_drain_01.wav` | SFX | `lyria-4 + gemini-omni-1.2-flash` | 2026-12-24 | `lyria_saves_sad.wav`, `omni_nudge_tilt_drain.wav`, `omni_mech_fix_v3.wav` | 1.48 s | `ac7c414a968a5e5fcbd4988b59db9a5862e3b505d14b61dd7560c1eb56f331be` |
| `sfx_game_over_01.wav` | SFX | `lyria-4 + gemini-omni-1.2-flash` | 2026-12-24 | `lyria_saves_sad.wav`, `omni_kraken_tower.wav`, `omni_captive_prism.wav` | 2.07 s | `cd83e2863f694562622e407bd0988148e91cf50d594595f02842f68887d8a50f` |
| `sfx_ball_serve_01.wav` | SFX | `gemini-omni-1.2-flash` | 2026-12-24 | `omni_plunger_vuk_kickback.wav`, `omni_captive_prism.wav` | 0.36 s | `a05081a92b732706e88e88b33961a7c75942e92b7acd896327085d330759b609` |
| `sfx_ball_serve_02.wav` | SFX | `gemini-omni-1.2-flash` | 2026-12-24 | `omni_plunger_vuk_kickback.wav`, `omni_captive_prism.wav` | 0.36 s | `49bafe476a46b814a4ecb23d78f9f438d8ee03a4614dc693b4e70b411cb79e5e` |
| `sfx_attract_chime_01.wav` | SFX | `lyria-4 + gemini-omni-1.2-flash` | 2026-12-24 | `lyria_glass_crystals.wav`, `omni_captive_prism.wav` | 1.16 s | `36b7f753eddaf8decbb9fe9b38d9f1968315d98f44d855e81d93e18c478dbf8d` |
| `vo_table_start.wav` | Voice (Conservatory Titan / Enceladus-MA) | `gemini-3.8-flash-tts` | 2026-12-24 | `sig_titan_raw.wav` | 2.27 s | `e34707b921032e25f0f836f5e2e5e0fcf85f52f9c3bfbe381c4044156b2ac1d8` |
| `vo_skill_shot.wav` | Voice (Arena Hype Master / Schedar-MA) | `gemini-3.8-flash-tts` | 2026-12-24 | `abyss_hype_1_raw.wav` | 1.22 s | `3af78bd0e2ab0bd9b6dcb735477cb7e84ceddf2c1db7cbdd7bd36306ca8f2751` |
| `vo_ball_locked.wav` | Voice (Conservatory Titan / Enceladus-MA) | `gemini-3.8-flash-tts` | 2026-12-24 | `tables_titan_retake_raw.wav` | 1.67 s | `db47d1e4eedae7b169e651bfcd0693fb8b9a5f349e71ccced177b831d517ecb2` |
| `vo_maw_multiball_titan.wav` | Voice (Conservatory Titan / Enceladus-MA) | `gemini-3.8-flash-tts` | 2026-12-24 | `abyss_maw_clear_raw.wav` (`17.55-20.22 s`) | 2.86 s | `1e01c814a703f6d001c4921ab27a6b6846d2ceff7d576d021715bcaa1d7dd8c0` |
| `vo_maw_multiball_hype.wav` | Voice (Arena Hype Master / Schedar-MA) | `gemini-3.8-flash-tts` | 2026-12-24 | `abyss_hype_1_raw.wav` | 1.48 s | `6ea5aca443643c4cf98c7d0d63fa733e8c25cfb4397af22de0c77468e64273a0` |
| `vo_ferris_multiball.wav` | Voice (Conservatory Titan / Enceladus-MA) | `gemini-3.8-flash-tts` | 2026-12-24 | `abyss_titan_1_raw.wav` | 1.82 s | `a308c69679b1eb181dbb1e52540199309ab605fecfd8353c22eaed6637d06d19` |
| `vo_showdown.wav` | Voice (Conservatory Titan / Enceladus-MA) | `gemini-3.8-flash-tts` | 2026-12-24 | `abyss_titan_1_raw.wav` | 2.00 s | `14bfd72fb186e36087697cd90d36a6406b778dc2df68e9d25dc9252d8e3a41f4` |
| `vo_wizard_finale.wav` | Voice (Conservatory Titan / Enceladus-MA) | `gemini-3.8-flash-tts` | 2026-12-24 | `sig_titan_raw.wav` | 2.64 s | `8adfa6450fe0b66b809cd3b63be137779c24e3289c6eb6ccc91e23e5f565bdf3` |
| `vo_jackpot_titan.wav` | Voice (Conservatory Titan / Enceladus-MA) | `gemini-3.8-flash-tts` | 2026-12-24 | `menus_titan_retake_raw.wav` | 1.07 s | `b87904c87227ee537adbe6f859bb4f1a9e76ade941bdacd08511bb252f450f72` |
| `vo_jackpot_hype.wav` | Voice (Arena Hype Master / Schedar-MA) | `gemini-3.8-flash-tts` | 2026-12-24 | `abyss_hype_1_raw.wav` | 0.99 s | `fd18a4c985cd4419455bd164a103c0154380d0e88233a5e3468af984a35c1e76` |
| `vo_super_jackpot_titan.wav` | Voice (Conservatory Titan / Enceladus-MA) | `gemini-3.8-flash-tts` | 2026-12-24 | `neon_titan_2_raw.wav` | 1.71 s | `f949c3eac6033ecd91f7b463e4309f058e974e8dba240c4753adc2bb0077c704` |
| `vo_super_jackpot_hype.wav` | Voice (Arena Hype Master / Schedar-MA) | `gemini-3.8-flash-tts` | 2026-12-24 | `abyss_hype_1_raw.wav` | 1.38 s | `8c29276c61c5359199da4d2725bc10d206e6a36d0a6017c75b27deaf99c241d2` |
| `vo_grand_combo_titan.wav` | Voice (Conservatory Titan / Enceladus-MA) | `gemini-3.8-flash-tts` | 2026-12-24 | `abyss_titan_2_raw.wav` | 3.37 s | `eafab1cf8e14f52247a15ebc81448bbbbc67195ffffa5a7c58444925839bc241` |
| `vo_grand_combo_hype.wav` | Voice (Arena Hype Master / Schedar-MA) | `gemini-3.8-flash-tts` | 2026-12-24 | `abyss_hype_1_raw.wav` | 2.54 s | `1ce0c9ac550d5933854439cd0d64aa5580ba0665da69cbc6b7358cb247e0f732` |
| `vo_kraken_rise.wav` | Voice (Conservatory Titan / Enceladus-MA) | `gemini-3.8-flash-tts` | 2026-12-24 | `tables_titan_retake_raw.wav` | 2.56 s | `9e602696a664a4ff39f100e921812995a24177608b8792f3bd19c6b6b34da6b3` |
| `vo_extra_ball_titan.wav` | Voice (Conservatory Titan / Enceladus-MA) | `gemini-3.8-flash-tts` | 2026-12-24 | `abyss_titan_2_raw.wav` | 1.58 s | `ef01eecddef1d90d2917026cc2b512718295474c228ced44dd3c3b95a84c35f8` |
| `vo_extra_ball_hype.wav` | Voice (Arena Hype Master / Schedar-MA) | `gemini-3.8-flash-tts` | 2026-12-24 | `abyss_hype_1_raw.wav` | 1.43 s | `f8c94b05775072987d78e6e5d550eea3517b08272bc7ce99e7828df902dc2c8a` |
| `vo_ball_saved.wav` | Voice (Arena Hype Master / Schedar-MA) | `gemini-3.8-flash-tts` | 2026-12-24 | `abyss_hype_1_raw.wav` | 1.58 s | `0850ff2d0991ed0bfe13a5df4c302d0a269f76e2c9da56ae50020fcf9cd4fa13` |
| `vo_tilt.wav` | Voice (Arena Hype Master / Schedar-MA) | `gemini-3.8-flash-tts` | 2026-12-24 | `abyss_tilt_clear_raw.wav` (`17.85-18.96 s`) | 0.81 s | `57acdf9acdb0e1b46e6c3d4e46204d2c33f4ec7468adf1941ae31c809eca2085` |
| `vo_game_over.wav` | Voice (Conservatory Titan / Enceladus-MA) | `gemini-3.8-flash-tts` | 2026-12-24 | `menus_titan_retake_raw.wav` | 1.26 s | `940e1531fc59e927d7ae312da60ac9930873a83fa5611748d276eca41e8ed9b5` |

### Active AI-Generated Source Takes Referenced Above
- **`lyria-4` (AI-made with Google models, 2026-12-24):** `lyria_fanfares_big.wav`, `lyria_glass_crystals.wav`, `lyria_modes_mystery.wav`, `lyria_ramps_combos.wav`, `lyria_saves_sad.wav`, `music_main_loop.wav`, `music_multiball_v2_raw.wav`, `music_wizard_mode.wav`
- **`gemini-omni-1.2-flash` (AI-made with Google models, 2026-12-24):** `omni_anglerfish_maw.wav`, `omni_captive_prism.wav`, `omni_flippers_slings.wav`, `omni_jelly_bumpers.wav`, `omni_jelly_bumpers_v2.wav`, `omni_kraken_tower.wav`, `omni_loop_wireform_v2.wav`, `omni_maw_vuk_v4.wav`, `omni_mech_fix_v3.wav`, `omni_nudge_tilt_drain.wav`, `omni_orbit_ramp_whoosh.wav`, `omni_plunger_vuk_kickback.wav`, `omni_smooth_roll_v3.wav`, `omni_spinners_rollovers.wav`, `omni_targets_drops.wav`, `omni_ticket_ferris_orbit.wav`
- **`gemini-3.8-flash-tts` (AI-made with Google models, 2026-12-24, unified dual-host announcer batches processed via `../announcer_chain.py`):** `abyss_hype_1_raw.wav`, `abyss_titan_1_raw.wav`, `abyss_titan_2_raw.wav`, `menus_titan_retake_raw.wav`, `neon_hype_1_raw.wav`, `neon_titan_2_raw.wav`, `sig_titan_raw.wav`, `tables_titan_retake_raw.wav`

*(All retired legacy DSP WAVs, superseded v1/Charon audio files, and unused candidate takes have been omitted — every row above corresponds 1:1 to an active WAV in `audio/`.)*

## 4. Verbatim Prompts (API Images & Music)

### 1. `abyss_sb_v1_2k` (rejected, `gemini-nano-banana-3`)

```text
A maximalist, ultra-rich, hyper-saturated 4:5 vertical art-direction style bible sheet for an original arcade pinball table themed "Abyss Carnival" — a glowing bioluminescent deep-sea funfair built at the bottom of an oceanic trench. Blend lush hand-airbrushed early-1990s arcade pinball illustration with glossy modern pre-rendered 3D plastics, wet mirror chrome, candy-colored translucent acrylic, glass neon tubes, sparkling glitter, volumetric bloom, crisp lens flares, and deep cast shadows. Consistent key light from the upper left throughout every element, plus glowing colored neon under-lighting.

COMPOSITION ZONE BY ZONE:
- UPPER 62% (Hero World & Centerpiece Showcase): A dense, crowded, breathtaking deep-sea carnival vista packed edge-to-edge with story and glowing hardware — zero empty space. Dead center looms THE MAW: a colossal, sculpted 3D bioluminescent anglerfish carnival ride-head trimmed with riveted brass bunting and chrome rivets, sporting huge glowing ultraviolet-cyan eyes, a swinging acid-lime neon bulb lure dripping sparks, and a hinged chrome-jawed mouth wide open revealing a luminous magenta-and-cyan spiral tunnel inside. To the upper right rises a spinning sunken translucent hot-magenta and brass Ferris wheel with glowing jellyfish-pod gondolas and twinkling fairground lights. Sweeping across both sides are sculpted translucent electric-cyan and neon-pink coral roller-coaster ramps with shiny chrome wire guide rails and brass ties. In the foreground left and right, supporting cast characters burst with personality: a grinning six-armed purple octopus ringmaster wearing a tiny brass-rimmed top hat juggling glowing pearls, and joyful glowing sea-horse carousel figures leaping past bubbling coral ticket booths and treasure chests. Swirling currents of deep trench indigo (#050924) and cobalt (#0B154A) provide strong dark contrast so the glowing cyan, magenta, ultraviolet, and acid-lime lights pop explosively.
- LOWER 38% (Playfield Hardware & Material Reference Bar, separated by a gleaming chrome-and-neon horizontal trim bar): Organized cleanly across the bottom strip in the exact same glossy 3D + airbrushed finish, all lit from the upper left:
  1. Left panel: Three circular pinball pop bumper caps seen straight top-down — glowing ribbed translucent jellyfish domes in electric cyan (#00F5FF), hot magenta (#FF00B8), and acid lime (#B8FF00), each ringed with riveted polished chrome and glowing internal LED coils.
  2. Center panel: A curved piece of translucent neon-pink coral acrylic ramp plastic over a painted playfield lane swatch (rich saturated deep indigo-blue #0B154A water floor with soft glowing aqua caustics, smooth and low-noise so a single mirror-bright silver steel pinball sitting right on the lane pops with unmistakable high contrast), surrounded by faceted jewel-cut glowing lamp inserts (cyan arrows, magenta pearls, lime stars) and a sparkling faceted flasher dome.
  3. Right panel: A sculpted triangular pinball slingshot plastic showing a miniature glowing bioluminescent seahorse carousel with chrome corner posts and glowing ultraviolet trim (#7B2BFF), plus color-palette glass orbs in #00F5FF, #FF00B8, #7B2BFF, #B8FF00, #FFB830, and #050924.

PALETTE & FINISH: Electric cyan (#00F5FF), bioluminescent aqua (#00FFD1), hot reef magenta (#FF00B8), ultraviolet (#7B2BFF), acid lime (#B8FF00), carnival brass (#FFB830), mirror chrome (#D8F4FF), anchored against deep trench indigo (#050924) and royal cobalt (#0B154A). Ultra-vivid full-spectrum saturation, crisp specular highlights from upper-left, juicy subsurface glow inside every translucent piece, shimmering underwater light glints.

STRICT CONSTRAINTS: 100% original creatures and architecture. ABSOLUTELY NO text, NO letters, NO words, NO numbers, NO logos, NO brand marks, NO signatures, NO watermarks, NO recognizable licensed characters or real amusement parks. Keep every surface spotless of lettering.
```

### 2. `abyss_sb_v2_2k` (unused (ref), `gemini-nano-banana-3`)

```text
An explosive, hyper-saturated, ultra-glossy 4:5 vertical art-direction style bible sheet for an original maximalist arcade pinball table themed "Abyss Carnival" — a neon-drenched bioluminescent deep-sea funfair raging at the bottom of an oceanic trench.

RENDERING FINISH (CRITICAL): Lineless, lush, painterly early-1990s airbrushed arcade cabinet and backglass illustration fused seamlessly with hyper-glossy photorealistic pre-rendered 3D toy sculpture — ZERO black ink outlines, ZERO comic-book lineart, ZERO flat vector cartooning! Every surface gleams with painted mirror-chrome reflections, jewel-like subsurface scattering inside candy-colored translucent acrylic plastics, blazing glass neon tubes, iridescent metallic glitter flake, dazzling star-burst lens flares, intense volumetric bloom, wet refractions, and deep velvety cast shadows. Strict consistent key light from the upper left throughout every object, plus fiery electric bioluminescent bounce lighting from within.

COMPOSITION ZONE BY ZONE (overstuffed edge to edge, zero empty space):
- UPPER 62% (Hero World & Centerpiece Showcase): A breathless, layered, glowing deep-sea arcade funfair bursting with depth and drama against pitch-deep abyssal trench indigo (#040720) and electric royal-cobalt (#0B154A) shadows so every neon burst explodes off the page. Dominating center-left looms THE MAW: an enormous, menacing-yet-thrilling sculpted 3D mechanical anglerfish carnival tunnel cast in wet chrome, pearlescent ultraviolet-indigo metallic armor, and tarnished fairground brass rivets; huge blazing electric-cyan (#00F5FF) glass-lens eyes, a dangling neon acid-lime (#B8FF00) glowing glass-filament bulb lure radiating shimmering bloom and sparks, and a huge hinged chrome-toothed mechanical jaw gaping wide into a hypnotic concentric hot-magenta (#FF00B8) and cyan neon light tunnel! Towering upper-right spins a dazzling sunken translucent hot-magenta and mirror-brass Ferris wheel loaded with glowing jellyfish-bell pods and starburst marquee lights. Sweeping across both flanks in dramatic 3D depth are candy-colored translucent electric-cyan and neon-coral-pink acrylic coral roller-coaster ramps with mirror-chrome wire-form guide rails catching crisp lens flares. Bursting out of the lower-left and lower-right midground in richly painted, lineless 1990s airbrush splendor: a flamboyant grinning six-armed ultraviolet octopus ringmaster in a sequined magenta velvet waistcoat and gleaming brass-trimmed top hat juggling radiant glowing pearls; luminous glass-sculpted seahorse carousel steeds leaping past glittering coral midway arches, glowing pearl-filled giant clam shells, and cascading iridescent bubbles and glitter trails.
- LOWER 38% (Playfield Hardware, Material & Ball-Contrast Reference Bar beneath a mirror-chrome and blazing cyan/magenta neon horizontal rail): Three richly framed dark-indigo display bays rendered in photorealistic top-down 3D studio gloss with strict upper-left lighting:
  1. Left bay: Three circular pinball pop bumper caps seen straight top-down — glowing ribbed candy-translucent jellyfish domes in electric cyan (#00F5FF), hot reef magenta (#FF00B8), and radioactive acid lime (#B8FF00), each encased in a gleaming riveted mirror-chrome ring with internal neon LED coils and deep cast shadows.
  2. Center bay: A curved translucent hot-pink coral acrylic pinball ramp segment and chrome wire rail passing over a smooth, richly saturated deep cobalt-indigo (#0B154A) painted playfield ball lane with soft turquoise underglow (low fine noise, no blinding white glare on the rolling surface) carrying a hyper-reflective mirror-silver steel pinball that pops with razor-sharp contrast, flanked by glowing jewel-cut faceted lamp inserts (cyan arrow, magenta pearl, ultraviolet hex, lime starburst) and a dazzling faceted crystal flasher dome emitting a soft starburst flare.
  3. Right bay: A sculpted glossy triangular pinball slingshot acrylic plastic featuring lineless airbrushed neon seahorse carousel artwork with gleaming chrome corner posts and glowing ultraviolet trim (#8A2BFF), beside six glossy illuminated palette spheres in #00F5FF, #00FFD1, #FF00B8, #7B2BFF, #B8FF00, and #FFB830.

STRICT ORIGINALITY & CLEANLINESS: 100% original deep-sea creatures and carnival machinery. ABSOLUTELY NO text, NO words, NO letters, NO numbers, NO signage writing, NO logos, NO brand marks, NO watermarks, NO comic outlines, NO recognizable franchise characters or real theme parks.
```

### 3. `abyss_style_bible_4k` (used, `gemini-nano-banana-3`)

```text
Upgrade and re-render the attached "Abyss Carnival" style bible image at ultra-crisp 4K final quality, keeping the EXACT same composition, zone layout, characters, roller-coaster anglerfish centerpiece, jellyfish Ferris wheel, octopus ringmaster, seahorse carousel, pearl clam, neon divider bar, and three-bay bottom hardware showcase — while dramatically elevating the rendering finish to pure maximalist 1990s arcade pinball perfection:

CHANGE ONLY THE RENDERING FINISH, LIGHTING DEPTH, AND MATERIAL REALISM (keep the layout and elements intact):
1. REMOVE ALL BLACK INK OUTLINES AND COMIC-BOOK CONTOUR LINES completely. Replace every drawn dark outline with photorealistic lineless 3D form shading, beveled metallic edge highlights, rim lighting, subsurface scattering, and lush seamless early-1990s airbrush paint gradients.
2. PUSH MATERIALS TO PHOTOREALISTIC GLOSSY 3D + AIRBRUSHED EXCESS:
   - Make THE MAW anglerfish look like a jaw-dropping sculpted glossy 3D mechanical carnival toy made of iridescent pearlescent indigo-chrome plates, gleaming wet tarnished brass rivets, blazing faceted cyan glass eyes, and a glowing blown-glass acid-lime filament lure casting dramatic volumetric lens flares and bloom.
   - Make the roller-coaster track and the bottom center pink coral ramp look like real molded candy-colored translucent acrylic plastic with wet specular highlights, sparkling internal refraction, and mirror-polished chrome wire rails.
   - Make the Ferris wheel shimmer with real jewel-cut neon magenta tubes, sparkling gold-brass spokes, and incandescent translucent jellyfish gondolas glowing intensely against pitch-deep abyssal trench indigo (#040720) shadows for maximum light-dark contrast.
   - Render the octopus ringmaster in velvety shimmering sequined magenta and airbrushed bioluminescent skin with glowing glass pearls and sparkling iridescent glitter bubbles drifting across the scene.
   - Render the three circular jellyfish pop bumper caps in the bottom-left bay as razor-sharp, straight top-down orthographic photoreal 3D domes of ribbed glowing translucent glass/acrylic (electric cyan #00F5FF, hot magenta #FF00B8, acid lime #B8FF00) set in mirror-chrome riveted bezels with real internal neon LED rings and deep cast shadows.
   - Make the silver steel pinball in the bottom-center bay gleam like genuine mirror-polished chrome steel reflecting the neon lights, popping with effortless contrast against the smooth deep cobalt-indigo painted water lane (keep the flat lane surface smooth with no distracting white glare).
   - Make the bottom-right neon seahorse slingshot plastic look like thick clear-beveled glossy acrylic lit from beneath with ultraviolet neon glow and real mirror-chrome bolts.
3. STRICT UPPER-LEFT KEY LIGHT across every single surface, reinforced by vibrant electric cyan, magenta, ultraviolet, and acid-lime bloom, sparkling caustic glints, glitter dust, and crisp star-burst lens flares.

STRICT CONSTRAINTS: Keep 100% original art with ABSOLUTELY NO text, NO words, NO letters, NO numbers, NO logos, NO watermarks, NO comic outlines.
```

### 4. `abyss_title_4k` (used, `gemini-nano-banana-3`)

```text
Create an ultra-glossy, hyper-saturated 16:9 widescreen decorative arcade marquee banner artwork for "Abyss Carnival" (bioluminescent deep-sea funfair), matching the EXACT lineless 1990s airbrush + photorealistic glossy 3D style and palette of the attached 4K Style Bible reference image.

COMPOSITION (16:9 widescreen, designed as an ornate glowing carnival marquee plaque — NO TEXT):
- Center 70% features a sleek, dramatic deep trench-indigo (#040720) to electric-cobalt (#0B154A) beveled glass-and-chrome carnival banner crest with smooth dark-jewel center contrast so bold neon title lettering composited by script in the center reads with instant punch!
- Framing the left, right, top, and bottom edges of the plaque in overflowing 3D depth: gleaming riveted tarnished-brass Victorian carnival scrollwork, blazing electric-cyan (#00F5FF) and hot-magenta (#FF00B8) glass neon tubes, miniature sculpted glowing jellyfish domes on the corners, coiled translucent coral tentacles, swinging acid-lime (#B8FF00) lantern bulbs, shimmering pearls, iridescent water bubbles, glitter sparkles, and crisp upper-left lens flares!
- Strict upper-left key light, wet mirror chrome reflections, glossy candy acrylic depth, zero black ink outlines.

STRICT CONSTRAINTS: 100% original art. ABSOLUTELY NO text, NO words, NO letters, NO numbers, NO logos, NO watermarks, NO comic outlines. Keep the central horizontal title zone richly dark-indigo and uncluttered for scripted typography.
```

### 5. `abyss_bg_v2_2k` (rejected, `gemini-nano-banana-3`)

```text
Create an extraordinary, overstuffed, glowing, hyper-saturated 4:5 top-down orthographic pinball playfield base painting for "Abyss Carnival" (bioluminescent deep-sea funfair), matching the exact art style of Reference Image 1 (4K Style Bible) and the exact geometry of Reference Image 2 (Layout Guide).

STYLE & FINISH (match Reference Image 1):
- Lush lineless early-1990s airbrushed arcade pinball deck illustration blended with hyper-glossy photorealistic 3D inlaid brass, chrome, coral relief, glowing neon trim, iridescent mother-of-pearl, and deep layered underwater depth. ZERO black ink outlines, ZERO flat vector cartooning.
- Strict upper-left lighting with rich cast shadows down-right.
- Palette: deep trench indigo (#040720), rich cobalt-sapphire ball lanes (#0B154A), blazing electric cyan (#00F5FF), bio-aqua (#00FFD1), hot reef magenta (#FF00B8), neon coral (#FF3B9A), ultraviolet (#7B2BFF), acid lime (#B8FF00), tarnished brass (#FFB830), mirror chrome (#D8F4FF).

EXACT GEOMETRIC ALIGNMENT TO REFERENCE IMAGE 2 (STRAIGHT TOP-DOWN ORTHOGRAPHIC, ZERO PERSPECTIVE):
- Follow EVERY wall boundary, curve, orbit lane, plunger channel on the right, bumper pocket, anglerfish lock cavity, clam scoop, Pier Deck upper-right enclosure, slingshot triangles, inlanes/outlanes, and bottom apron from Reference Image 2 — translating the schematic zones into breathtaking painted pinball playfield art (WITHOUT copying any schematic text, grid lines, or yellow/cyan wireframe lines!).
- UPPER ARCH & CORAL REEF: Ornate sunken carnival archway with brass filigree, neon cyan/magenta glass tubes, dense bioluminescent coral beds, glowing anemones, floating bubbles, and jeweled floor rings under the four upper-center pop bumper positions.
- CENTER-LEFT MAW CAVITY & NAUTILUS SHRINE: Glowing concentric magenta-and-cyan spiral energy vortex painted into the anglerfish lock bay, bordered by jeweled brass fairground arches and a glowing iridescent nautilus shell groove to the upper left.
- UPPER-RIGHT PIER & CLAM GROTTO: Painted sunken carnival boardwalk planks with neon bunting on the upper-right Pier Deck, radiant radial magenta/gold sunburst behind the upper-right Ferris Wheel zone, an opulent painted pearl-clam cove at the right-center scoop, and glowing cyan glass-submarine portholes trailing down to the right inlane.
- LOWER-CENTER OCTOPUS RINGMASTER & CARNIVAL WHEEL: Ornate brass-and-neon circular carnival wheel of recessed unlit jewel inserts in the center, and right below it a glorious lineless airbrushed painting of the grinning purple Octopus Ringmaster in a sequined magenta waistcoat and top hat juggling pearls — richly colored yet controlled in value so a mirror-silver steel pinball rolling over him stays effortlessly visible.
- BALL-PATH READABILITY & APRON: All active rolling lanes (left/right orbits, center spinner lane, inlanes, outlanes, flipper approach, plunger lane) use smooth, deeply saturated cobalt-indigo (#0B154A) water-current paint with soft cyan edge glow and low fine detail (no harsh white specular glare on flat rolling paths). Pack the outer side borders, slingshot recesses, and lower apron with dazzling Victorian-neon brass scrollwork, painted seahorse carousel silhouettes, treasure pearls, seashells, and neon piping — ZERO empty spaces anywhere!
- EXCLUDE MOVING/OVERLAY PARTS: Do NOT draw pinballs, do NOT draw flippers, do NOT draw overhead ramps, and keep recessed stained-glass jewel inserts in their unlit resting state (rich colored glass waiting for under-illumination).

STRICT CONSTRAINTS: 100% original art. ABSOLUTELY NO text, NO words, NO letters, NO numbers, NO logos, NO schematic labels or grid lines, NO steel balls, NO flippers.
```

### 6. `abyss_backglass_4k` (used, `gemini-nano-banana-3`)

```text
Create a show-stopping, ultra-maximalist 4:3 arcade pinball backglass painting for "Abyss Carnival" — a glowing bioluminescent deep-sea funfair — matching the EXACT lineless early-1990s airbrush + hyper-glossy 3D art style, characters, and palette of the attached 4K Style Bible reference image.

COMPOSITION (4:3 landscape backglass, overstuffed edge to edge, zero empty space):
- Leave a clean, dramatic dark-indigo glowing arch space in the top-center 22% of the frame (framed by glowing brass carnival filigree, electric-cyan neon rays, and shimmering water caustics) where the script will later composite the table's illuminated title logo — DO NOT draw any text or letters there!
- CENTER HERO: Bursting explosively forward out of the glowing abyssal carnival midway is THE MAW, the giant riveted brass-and-iridescent-chrome mechanical anglerfish ride with blazing cyan glass eyes, swinging acid-lime neon filament lure emitting sparkling lens flares, and wide-open mechanical jaws revealing a swirling magenta-and-cyan neon rollercoaster tunnel with gleaming chrome steel pinballs rocketing through it!
- LEFT SIDE: The flamboyant six-armed grinning purple Octopus Ringmaster in his sequined magenta velvet waistcoat and brass top hat gesturing grandly toward the viewer while juggling blazing pearls, flanked by leaping glowing seahorse carousel steeds, a Victorian coral ticket booth, and a bursting treasure chest.
- RIGHT SIDE: The towering illuminated translucent hot-magenta and brass Sunken Ferris Wheel spinning with glowing jellyfish-bell pods, encircled by twisting translucent neon-coral and electric-aqua rollercoaster tracks, shimmering jellyfish acrobats, and a giant open iridescent pearl clam.
- LIGHTING & FINISH: Lineless painterly 1990s airbrushed pinball backglass art fused with glossy photorealistic 3D chrome, candy translucent acrylic, glass neon tubes, iridescent glitter bubbles, dramatic volumetric bloom, crisp lens flares, and rich deep trench indigo (#040720) shadows for explosive contrast. Strict upper-left key light.

PALETTE: Electric cyan (#00F5FF), bio-aqua (#00FFD1), hot reef magenta (#FF00B8), ultraviolet (#7B2BFF), acid lime (#B8FF00), carnival brass (#FFB830), mirror chrome (#D8F4FF), trench indigo (#040720).

STRICT CONSTRAINTS: 100% original characters and scenery. ABSOLUTELY NO text, NO words, NO letters, NO numbers, NO logos, NO comic outlines, NO watermarks.
```

### 7. `abyss_bg_v1_2k` (unused (ref), `gemini-nano-banana-3`)

```text
Paint a breathtaking, ultra-rich, hyper-saturated, maximalist 1990s-arcade-meets-modern-3D pinball playfield painting for "Abyss Carnival" — a glowing bioluminescent deep-sea funfair.

REFERENCE IMAGES:
- Image 1 is the approved 4K Style Bible: match its EXACT lineless glossy 3D + lush early-1990s airbrush painting finish, deep trench indigo shadows (#040720), cobalt-aqua lanes (#0B154A), blazing electric cyan (#00F5FF), hot reef magenta (#FF00B8), ultraviolet (#7B2BFF), acid lime (#B8FF00), tarnished brass (#FFB830), wet mirror chrome (#D8F4FF), and whimsical original sea-carnival character design.
- Image 2 is the EXACT 768x960 orthographic Layout Guide schematic: align EVERY architectural zone, lane, outer shell curve, plunger lane on the far right, upper arch, bumper reef, Maw anglerfish pocket, Clam Scoop grotto, Pier Deck upper-right zone, Ferris wheel backdrop, Octopus Ringmaster medallion, slingshot footprints, inlanes, outlanes, and bottom apron PIXEL-FOR-PIXEL with Image 2!

CAMERA & PROJECTION (CRITICAL):
- 100% FLAT STRAIGHT TOP-DOWN ORTHOGRAPHIC VIEW looking straight down at the wooden/acrylic pinball playfield deck. ZERO perspective tilt, ZERO camera angle, ZERO cabinet frame or wooden outer box border — the entire 4:5 canvas IS the 768x960 playfield space matching Image 2 edge-to-edge.
- Strict upper-left key light casting crisp soft shadows down-right from all raised walls and trim.

ZONE-BY-ZONE COMPOSITION (match Image 2 exactly, zero empty space):
1. OUTER ARCH & TOP LANES (top curve, y=65..170): Richly painted deep-sea Victorian carnival arch framing the top curve in gleaming brass filigree, glowing cyan and magenta neon trim, coral spires, and iridescent bubbles around the four top rollover channels.
2. JELLYFISH REEF POCKET (upper-center, y=170..300): Lush painted glowing underwater coral garden, luminous sea anemones, swirling ultraviolet and cyan energy currents, and sparkling floor pads where the 4 jellyfish pop bumpers mount (paint the glowing coral floor rings and ambient neon under-glow, NOT tall protruding bumper caps).
3. THE MAW POCKET (upper-center-left, around x=294, y=306..396): Painted glowing concentric hot-magenta and electric-cyan hypnotic neon vortex cavity and brass rivet collar framing the recessed mouth lock bay (leave space clean for the separate anglerfish toy sprite to sit on top).
4. UPPER-LEFT REEF & CORAL COASTER ZONE (x=88..250, y=180..440): Richly painted bioluminescent coral cavern, glowing nautilus pearl shrine channel, miniature sunken carnival ticket booth art, and deep cobalt-indigo outer orbit lane.
5. UPPER-RIGHT PIER DECK & FERRIS BACKDROP (x=478..670, y=140..340): Ornate glowing sunken carnival pier boards trimmed in magenta neon and brass rivets, swirling ultraviolet ocean light behind the upper-right Ferris wheel corner, and glowing aqua-blue cavern currents.
6. FORTUNE CLAM GROTTO & RIGHT CANYON (x=420..623, y=350..570): Painted giant iridescent open pearl clam alcove framing the right-center scoop, glowing painted glass-submarine porthole trail curving down toward the right inlane, and rich glowing reef coral art along the right wall.
7. CENTER CARNIVAL WHEEL & LOWER-MIDFIELD OCTOPUS RINGMASTER (x=250..465, y=520..795):
   - Around y=530..600: An ornate brass-and-neon circular Carnival Attraction Medallion ring housing the recessed unlit jewel-cut mode inserts matching Image 2's circle.
   - Around x=278..433, y=656..792: A show-stopping lineless airbrushed illustration of the grinning six-armed purple **Octopus Ringmaster** in his sequined magenta velvet waistcoat and brass top hat juggling glowing pearls, painted seamlessly into the playfield clearcoat! Keep his tones rich and jewel-saturated without blinding white glare so a silver pinball rolling across him stays crystal clear!
8. LOWER THIRD & APRON (y=600..960, exact match to Image 2):
   - Deep saturated cobalt-indigo (#0B154A) smooth rolling channels for the left/right inlanes, outlanes, and flipper approach lanes (smooth, low fine noise, NO pure-white highlights on rolling paths so a silver steel ball pops effortlessly!).
   - Rich ornate brass-and-coral Victorian carnival apron art below the flippers and along the far-right plunger lane border, packed with painted glowing seahorses, treasure pearls, coiled neon tubes, and rivets — ZERO blank dark corners!
   - Do NOT paint the flippers, do NOT paint steel pinballs, do NOT paint elevated translucent ramps or moving toys over the lanes (those are separate sprites), and keep all lamp inserts in their **unlit/resting stained-glass bezel state** (vivid tinted translucent gems recessed in brass bezels, waiting to light up).

STRICT CONSTRAINTS: Lineless early-1990s airbrush + glossy 3D finish — NO black comic outlines. ABSOLUTELY NO text, NO words, NO letters, NO numbers, NO logos, NO pinballs, NO flippers, NO schematic lines or labels copied from Image 2!
```

### 8. `abyss_surround_ipad_4k` (used, `gemini-nano-banana-3`)

```text
Create a breathtaking, ultra-rich, hyper-saturated opaque 3:4 portrait background surround painting for iPad portrait (2064 x 2752) continuing the world of "Abyss Carnival" — a glowing bioluminescent deep-sea funfair — matching the EXACT lineless 1990s airbrush + glossy 3D finish and palette of the attached 4K Style Bible reference image.

COMPOSITION & SAFE MARGINS (CRITICAL):
- The center ~75% width will be covered by the stacked HUD strip, pinball table, and control deck — so POUR EXTRAORDINARY VISUAL LOVE INTO THE LEFT AND RIGHT SIDE MARGINS (roughly x=8%..24% and x=76%..92%) plus rich top/bottom ambience, while keeping the image seamlessly continuous across the entire canvas so no abrupt border shows wherever screens vary!
- Keep ALL focal props and faces strictly outside the outer 8% perimeter on all four sides (leave the outermost 8% frame rich atmospheric deep ocean indigo, glowing caustics, and soft neon bubbles for clean edge cropping).
- LEFT MARGIN STORY: Towering sculpted bioluminescent neon-coral midway arches, glowing carnival brass lamps strung with acid-lime bulbs, drifting iridescent jellyfish acrobats, miniature glowing seahorse carousel spires, and rising bubble trails against deep trench indigo (#040720).
- RIGHT MARGIN STORY: Glowing distant sunken Ferris wheel silhouette & Victorian carnival ticket pavilion spires, swirling translucent cyan and hot-magenta coral ribbons, luminous pearl clam beds, ornate riveted brass trench machinery, and volumetric ultraviolet ocean light shafts.
- CENTER CONTINUITY: Deep atmospheric glowing ocean trench floor and swirling cobalt-violet neon caustics connecting both flanks smoothly.
- Strict upper-left lighting, gleaming wet brass & chrome, candy-translucent neon bloom, glitter sparkles, ZERO comic outlines.

PALETTE: Deep trench indigo (#040720), cobalt (#0B154A), electric cyan (#00F5FF), bio-aqua (#00FFD1), hot reef magenta (#FF00B8), ultraviolet (#7B2BFF), acid lime (#B8FF00), carnival brass (#FFB830).

STRICT CONSTRAINTS: 100% original art. ABSOLUTELY NO text, NO words, NO letters, NO numbers, NO logos, NO pinball cabinet or UI panels, NO watermarks.
```

### 9. `abyss_surround_ipad_land_4k` (used, `gemini-nano-banana-3`)

```text
Create a breathtaking, ultra-rich, hyper-saturated opaque 4:3 landscape background surround painting for iPad landscape (2752 x 2064) continuing the world of "Abyss Carnival" — a glowing bioluminescent deep-sea funfair — matching the EXACT lineless 1990s airbrush + glossy 3D finish and palette of the attached 4K Style Bible reference image.

COMPOSITION & SAFE MARGINS (CRITICAL):
- Continuous panoramic sunken carnival expanse behind the side-by-side table and HUD panel. Pour lush maximalist storytelling along the left, right, top, and bottom borders while keeping the whole scene organically unified so any visible margin looks hand-crafted.
- Keep ALL faces, key motifs, and focal details strictly clear of the outer 8% perimeter on all four edges (outer 8% is lush deep trench indigo water, drifting bubbles, soft coral edges, and neon light shafts for safe cropping).
- Rich surrounding abyssal funfair world: ornate glowing coral roller-coaster arches sweeping across the deep water, distant illuminated magenta-and-brass carnival tents and twinkling Ferris wheel spokes, glowing jellyfish lantern clusters, shimmering seahorse silhouettes, riveted brass pipes venting iridescent bubbles, and dramatic cyan, magenta, ultraviolet, and acid-lime underwater god-rays against deep trench indigo (#040720).
- Strict upper-left lighting, photoreal wet brass & chrome highlights, translucent neon bloom, glitter, ZERO comic outlines.

PALETTE: Deep trench indigo (#040720), cobalt (#0B154A), electric cyan (#00F5FF), bio-aqua (#00FFD1), hot reef magenta (#FF00B8), ultraviolet (#7B2BFF), acid lime (#B8FF00), carnival brass (#FFB830).

STRICT CONSTRAINTS: 100% original art. ABSOLUTELY NO text, NO words, NO letters, NO numbers, NO logos, NO pinball table or UI frames, NO watermarks.
```

### 10. `abyss_surround_mac_4k` (used, `gemini-nano-banana-3`)

```text
Create a breathtaking, ultra-rich, hyper-saturated opaque 16:10 widescreen background surround painting for Mac (2880 x 1800) continuing the world of "Abyss Carnival" — a glowing bioluminescent deep-sea funfair — matching the EXACT lineless 1990s airbrush + glossy 3D finish and palette of the attached 4K Style Bible reference image.

COMPOSITION & SAFE MARGINS (CRITICAL):
- The center 4:3 band (x=17%..83%) will be covered by the 1280x960 Classic table + HUD canvas — so POUR SHOW-STOPPING MAXIMALIST DETAIL INTO THE WIDE LEFT AND RIGHT SIDE BARS (x=8%..22% and x=78%..92%), seamlessly unified across the center with atmospheric deep ocean trench depth!
- Keep ALL faces, key landmarks, and focal props strictly clear of the outer 8% perimeter on all four sides (outer 8% stays atmospheric deep trench indigo, caustic light beams, and soft drifting bubbles so varied monitor aspect ratios crop cleanly).
- LEFT SIDE BAR SHOWCASE: Grand Victorian-neon sunken carnival entrance archway framed in glowing cyan and magenta glass tubing, brass-rimmed coral columns, floating glowing jellyfish lanterns, glittering pearl clam clusters, and swirling seahorse carousel silhouettes rising out of deep indigo abyssal water.
- RIGHT SIDE BAR SHOWCASE: Shimmering distant sunken Ferris wheel gondolas and neon rollercoaster coils twisting through bioluminescent coral spires, riveted brass submarine pipes releasing glowing bubbles, sparkling acid-lime carnival string-lights, and dramatic ultraviolet underwater god-rays.
- Strict upper-left lighting, wet mirror chrome & tarnished brass reflections, candy-translucent neon bloom, iridescent glitter, ZERO comic outlines.

PALETTE: Deep trench indigo (#040720), cobalt (#0B154A), electric cyan (#00F5FF), bio-aqua (#00FFD1), hot reef magenta (#FF00B8), ultraviolet (#7B2BFF), acid lime (#B8FF00), carnival brass (#FFB830).

STRICT CONSTRAINTS: 100% original art. ABSOLUTELY NO text, NO words, NO letters, NO numbers, NO logos, NO pinball cabinet or UI panels, NO watermarks.
```

### 11. `abyss_surround_iphone_4k` (used, `gemini-nano-banana-3`)

```text
Create a breathtaking, ultra-rich, hyper-saturated opaque background surround painting for the iPhone portrait screen (1320 x 2868) continuing the world of "Abyss Carnival" — a glowing bioluminescent deep-sea funfair — matching the EXACT lineless 1990s airbrush + glossy 3D aesthetic and palette of the attached 4K Style Bible reference image.

COMPOSITION & SAFE MARGINS (CRITICAL):
- Tall vertical deep-sea carnival vista extending behind and around a centered pinball table and score strip. The middle band will be largely covered by the pinball table, while the top and bottom atmospheric edges and subtle side fringes peek around it.
- Keep ALL faces, key motifs, and focal props strictly INSIDE the inner 84% (keep the outer 8% on all four edges purely atmospheric deep trench indigo water, gentle caustic rays, drifting neon bubbles, and subtle distant glowing coral silhouettes so varying phone aspect ratios crop cleanly!).
- Rich continuous world: towering glowing translucent magenta-and-cyan bioluminescent coral arches framing the flanks, distant twinkling sunken carnival tents and neon fairground string-lights, rising iridescent bubble streams, shimmering jellyfish lanterns drifting through volumetric cyan and ultraviolet light shafts, ornate brass deep-sea pipes, and deep trench indigo (#040720) to royal cobalt (#0B154A) shadow depth for gorgeous contrast behind the UI.
- Strict upper-left lighting, wet chrome gleams, volumetric neon bloom, glitter dust, ZERO comic outlines.

PALETTE: Deep trench indigo (#040720), cobalt (#0B154A), electric cyan (#00F5FF), bio-aqua (#00FFD1), hot reef magenta (#FF00B8), ultraviolet (#7B2BFF), acid lime (#B8FF00), carnival brass (#FFB830).

STRICT CONSTRAINTS: 100% original art. ABSOLUTELY NO text, NO words, NO letters, NO numbers, NO logos, NO pinball table frame, NO UI boxes, NO watermarks.
```

### 12. `abyss_music_multiball` (used, `lyria-4`)

```text
Original purely instrumental high-adrenaline 1990s arcade pinball multiball track for an electric bioluminescent deep-sea carnival. Strict steady 152 BPM in 4/4 time, E Minor with exciting Phrygian brass hits, seamless looping rush with relentless drive and zero vocals. Instruments: pumping double-time octave synth bass, rapid sparkling neon synth arpeggios, urgent fairground brass stabs and electric calliope riffs, explosive arcade drum kit with crisp hi-hat cascades and deep sub-bass kicks. Thrilling, frantic, joyful arcade multiball chaos, completely original.
```

### 13. `abyss_background_4k` (used, `gemini-nano-banana-3`)

```text
Upgrade and refine the attached playfield painting (Image 1: abyss_bg_v1_2k) to ultra-crisp 4K final quality, keeping its EXACT pixel-for-pixel wall geometry, outer arch, plunger lane, lower-third slingshots/dividers/inlanes/outlanes/flipper-gap, 4 bumper pads, Maw circular brass collar, Clam Scoop grotto, Pier Deck rectangle, Ferris Wheel position, Octopus Ringmaster, and every lamp insert location aligned with Image 3 (layout_guide.png), while elevating the art finish to match Image 2 (the 4K Style Bible):

CHANGE ONLY THESE SPECIFIC ITEMS (keep every wall, lane, pocket, and insert in the exact same pixel coordinates as Image 1!):
1. FULL-BLEED CORNERS: Eliminate the thin plain dark navy outer margin strip along the left, right, top, and bottom edges of Image 1 — extend the ornate glowing Victorian-neon deep-sea carnival coral reef, tarnished brass filigree, floating glowing bubbles, and luminous ocean water seamlessly all the way to all four edges of the 4:5 canvas!
2. LINELESS PHOTOREAL 3D + 1990s AIRBRUSH FINISH: Remove any residual dark comic outlines; render every brass rail, coral branch, jewel bezel, seahorse apron ornament, giant iridescent pearl clam, sunken carnival booth, and the grinning sequined Octopus Ringmaster in lush lineless 1990s airbrush + wet mirror-chrome/brass 3D polish with strict upper-left key lighting and rich cast shadows.
3. UNLIT RESTING INSERT STATE (for background.png): Keep the overall playfield ULTRA-RICH, SATURATED, VIVID, AND COLORFUL with glowing ambient bioluminescence (NEVER dark or muted!), while rendering all 110 recessed lamp inserts (shot arrows, progress pips, Carnival Wheel gems, G-L-O-W, D-E-E-P, T-I-D-E, combo/bonus dots) in their **UNLIT resting stained-glass state** — richly tinted translucent jewel glass recessed inside crisp dark-brass bezels, waiting to light up (so our separate lit version will ignite dramatically!).
4. REMOVE MOVING PARTS FROM STATIC DECK: Remove the small brown upper flipper bat inside the upper-right Pier Deck wooden box (leave clean wooden deck boards), remove the silver steel ball sitting on the plunger at the bottom-right (leave an empty gleaming chrome/cobalt shooter channel), and keep the 4 jellyfish bumper locations as glowing recessed circular coral-and-brass floor sockets (no tall protruding caps) and the Ferris wheel/Maw center as recessed glowing floor backdrops so our moving sprite sheets composite cleanly over them!
5. BALL-PATH CONTRAST: Keep the main ball rolling lanes (left/right outer orbits, center spinner lane, flipper approach lanes, inlanes/outlanes, plunger track) smoothly painted in deeply saturated cobalt-indigo (#0B154A) with soft cyan edge sheen and NO bright pure-white glare patches on flat paths, so a mirror-silver steel ball pops effortlessly everywhere.

STRICT CONSTRAINTS: Keep 100% original art. ABSOLUTELY NO text, NO words, NO letters, NO numbers, NO logos, NO pinballs, NO flippers, NO schematic lines or labels.
```

### 14. `abyss_music_main` (used, `lyria-4`)

```text
Original purely instrumental 1990s arcade pinball soundtrack for a bioluminescent deep-sea carnival. Strict steady 136 BPM in 4/4 time, D Dorian mode, seamless upbeat looping groove with consistent energy throughout and zero vocals. Instruments: bubbly FM electric piano and marimba ostinato, bouncy octave synth bass, playful Victorian brass and neon calliope carnival lead melody, punchy crisp arcade gated-snare drums, shimmering aquatic chorus arpeggios and sonar bell accents. Joyful, dazzling, high-energy arcade funfair atmosphere, completely original composition.
```

### 15. `abyss_music_wizard` (used, `lyria-4`)

```text
Original purely instrumental grand finale wizard-mode 1990s arcade pinball anthem for a luminous deep-sea carnival parade. Strict steady 162 BPM in 4/4 time, dramatic F-sharp Minor lifting into triumphant A Major fanfare chords, seamless loopable peak energy and zero vocals. Instruments: heroic celebratory carnival brass fanfare, dazzling virtuoso synth-calliope lead melody, cascading diamond-bell arpeggio fireworks, thunderous orchestral-meets-arcade percussion and driving bassline. Maximalist, exhilarating, triumphant arcade finale, completely original.
```

### 16. `abyss_toy_anglerfish_open` (rejected, `gemini-nano-banana-3`)

```text
(blocked/empty)
```

### 17. `abyss_sling_plastic` (used, `gemini-nano-banana-3`)

```text
100% straight top-down orthographic glossy triangular pinball slingshot acrylic plastic cover (left slingshot shape: pointed top corner, long right diagonal edge, bottom-left corner, rounded clear-beveled acrylic edge with 3 mirror-chrome hex bolts at the corners). Beneath the glossy acrylic in lineless airbrushed 1990s arcade style matching the attached style bible: two glowing bioluminescent neon seahorse carousel steeds leaping amid luminous cyan coral, hot-magenta neon trim, and shimmering pearls on a deep trench-indigo (#040720) backing. Upper-left specular gloss, native transparent background, ZERO text, ZERO logos.
```

### 18. `abyss_background_lit_4k` (used, `gemini-nano-banana-3`)

```text
Edit the attached 4K unlit playfield painting (Image 1: abyss_background_4k.jpg) into its FULL-SHOW LIT version ("background_lit"), matching the vibrant neon bloom and glow intensity of Image 2 (the 4K Style Bible).

CRITICAL PIXEL-LOCKED RULE:
- Keep EVERY SINGLE wall, rail, arch, plunger track, brass post, coral, seahorse, Octopus Ringmaster, Pier Deck board, Ferris wheel spoke, Clam shell, Maw collar, slingshot, and lamp insert bezel in the **EXACT PIXEL-FOR-PIXEL SAME POSITION, SHAPE, AND COMPOSITION** as Image 1! Zero shifting, zero resizing, zero moving objects!

CHANGE ONLY THE LIGHTING, ILLUMINATION, AND NEON BLOOM (turn the entire pinball table ON at maximum dazzling attract-mode light show!):
1. IGNITE ALL 110 LAMP INSERTS: Every single recessed stained-glass arrow, progress pip, Carnival Wheel jewel medallion, central gold starburst, D-E-E-P lane gem, G-L-O-W dot, T-I-D-E lane gem, drop-target indicator, combo/bonus arc pearl, and lower-apron jewel blazes brightly from beneath with saturated neon-colored glass radiance (electric cyan #00F5FF, hot magenta #FF00B8, acid lime #B8FF00, ultraviolet #7B2BFF, carnival gold #FFB830) and soft colored halo bloom spilling onto adjacent brass rims and playfield clearcoat!
2. IGNITE NEON TUBES & TOY BACKDROPS:
   - The Maw's concentric magenta-and-cyan spiral throat blazes with intense hypnotic electric light and neon reflections across its chrome teeth and brass frame!
   - The 4 circular jellyfish bumper floor sockets pulse with intense cyan, magenta, acid-lime, and ultraviolet under-lighting radiating across the surrounding coral reef!
   - The Pier Deck's neon-magenta border tube and Ferris Wheel's string lights, spokes, and starburst hub blaze brightly with glittering carnival warmth!
   - The giant pearl inside the Fortune Clam radiates luminous iridescent gold-aqua glow; the Octopus Ringmaster's juggling pearls and sequined waistcoat sparkle vividly; the glowing neon seahorse slingshots and lower-apron neon strips shine with vivid electric color!
   - Warm-cyan and magenta general illumination (GI) pools spill organically from the top arch, bumper reef, carnival wheel, and slingshots across the brass rails and coral edges, with delicate glittering specular glints and soft volumetric bloom!
3. MAINTAIN BALL READABILITY: Keep the active cobalt-indigo rolling ball paths richly illuminated with colorful neon edge reflections and soft translucent glow — do NOT wash out the flat lanes into solid pure white, so a mirror-silver steel pinball remains razor-sharp and unmistakable everywhere!

STRICT CONSTRAINTS: Identical geometry to Image 1. ABSOLUTELY NO text, NO words, NO letters, NO numbers, NO steel pinballs, NO flippers added.
```

### 19. `abyss_toy_anglerfish_open_v2` (used, `gemini-nano-banana-3`)

```text
Edit the attached straight top-down mechanical deep-sea carnival fish pinball toy (Image 2), matching the glossy 3D brass and neon finish of Image 1. Keep the EXACT same overhead body position, riveted violet-chrome armor plates, side fins, glowing blue dome eyes, and scale — ONLY open the lower hinged brass arcade entrance gate downward into a wide circular carnival archway revealing concentric glowing hot-magenta (#FF00B8) and electric-cyan (#00F5FF) neon tunnel rings inside the entrance, with the acid-lime (#B8FF00) lightbulb shining extra bright! Native transparent PNG background, ZERO text, ZERO logos.
```

## 5. Cutout Prompts (Built-in Image Tool)

### 1. `masters/toy_anglerfish_closed.png` (used)

```text
Straight top-down orthographic view of THE MAW mechanical anglerfish pinball toy facing downward with riveted pearlescent violet-chrome body, tarnished brass trim, side fins, electric-cyan dome eyes, glowing acid-lime bulb lure, and closed chrome-toothed jaw. Transparent PNG, style_bible.jpg reference.
```

### 2. `masters/toy_ferris_wheel.png` (used)

```text
Straight-on circular orthographic sunken Ferris wheel rotor with riveted brass & hot-magenta neon rims, gold-cyan starburst hub, 8 aqua-LED spokes, and 8 glowing translucent jellyfish-bell gondolas. Transparent PNG, style_bible.jpg reference.
```

### 3. `masters/bumper_jelly_cyan.png` (used)

```text
Straight top-down circular glowing ribbed electric-cyan glass jellyfish pop bumper dome with frosted internal tendrils and LED ring inside riveted mirror-chrome bezel. Transparent PNG, style_bible.jpg reference.
```

### 4. `masters/spinner_starfish.png` (used)

```text
Straight top-down symmetrical 5-point brass-and-chrome sculpted starfish pinball spinner medallion with glowing electric-cyan enamel inlays and faceted magenta center jewel. Transparent PNG, style_bible.jpg reference.
```

### 5. `masters/captive_nautilus.png` (used)

```text
Straight top-down circular iridescent pearlescent chrome-and-mother-of-pearl nautilus orb with glowing acid-lime and electric-cyan spiral shell ridges. Transparent PNG, style_bible.jpg reference.
```

### 6. `masters/ball_skin.png` (used)

```text
Straight top-down hyper-reflective mirror-silver chrome steel pinball with upper-left specular reflection, subtle cyan/magenta neon rim glints, and crisp dark steel outer edge. Transparent PNG, style_bible.jpg reference.
```

### 7. `masters/flipper_skin.png` (used)

```text
Straight top-down horizontal flipper bat pointing right with translucent electric-cyan & chrome body, tarnished brass filigree, gear hub, and hot-magenta rubber perimeter ring. Transparent PNG, style_bible.jpg reference.
```

### 8. `masters/plunger_skin.png` (used)

```text
Straight top-down vertical chrome coil plunger shaft topped by riveted brass and glowing electric-cyan glass torpedo knob with magenta band. Transparent PNG, style_bible.jpg reference.
```

### 9. `masters/flasher_dome.png` (used)

```text
Straight top-down circular diamond-faceted clear-white crystal pinball flasher dome in riveted mirror-chrome base collar. Transparent PNG, style_bible.jpg reference.
```

---

## Rework Pass (2026-12-24 — Style Bible Bar Upgrade)

Following art direction review against `masters/style_bible.jpg`, the playfield paintings were upgraded to true full-bleed 4K masters with zero dark margin strips and zero Ferris-wheel scale drift, and every previously scripted hardware sprite (`ramp_coral`, `ramp_abyss`, `rail_pearl_cannon`, `plastic_pier_deck`, `drop_targets`, `standup_target`, `inserts`) was replaced with native 2K transparent RGBA `gemini-nano-banana-3` (`thinkingLevel=HIGH`) renders:

| File (`masters/`) | Model | Size | Mode | SHA-256 | Status & Notes |
|---|---|---|---|---|---|
| `background_master.jpg` | `gemini-nano-banana-3` | `3634x4544` | RGB | `2471cf8c7b384624f67de78da869eabdf8597e134b7127c1f94d2b075744a9fc` | **Used** (full-bleed 4K v1 winner; unlit faceted crystal inserts; pixel-verified against `layout_guide.png`). |
| `background_lit_master.jpg` | `gemini-nano-banana-3` | `3634x4544` | RGB | `e69fe1587159d787835d3c4911440630a573f52702ffa5fd44e86a3303491f9e` | **Used** (pixel-locked 4K show-mode lit pass edited directly from `background_master.jpg`; zero Ferris wheel drift). |
| `ramp_coral_master.png` | `gemini-nano-banana-3` | `1664x2496` | RGBA | `9ce08c7d137ede85bf9dea3812ec82eaec25d609ad402f1dc465baefee4e9e5f` | **Used** (sculpted translucent hot-pink coral acrylic hairpin ramp + mirror-chrome rails). |
| `ramp_abyss_master.png` | `gemini-nano-banana-3` | `1664x2496` | RGBA | `90434129067c168f0a8e5ba0a563972fecbf0222ec8eeaf9c88564ad35cfaac8` | **Used** (sculpted translucent electric-cyan crystal acrylic hairpin ramp + pearl brass brackets). |
| `rail_pearl_cannon_master.png` | `gemini-nano-banana-3` | `1664x2496` | RGBA | `b7082987f796faac7d0fbeec25dc645f0eb3ddb1f6ca39269c3aec9447fb9089` | **Used** (sculpted bent chrome & brass twin-wire S-curve habitrail with scalloped funnels & neon underside tracers). |
| `plastic_pier_deck_master.png` | `gemini-nano-banana-3` | `2336x1752` | RGBA | `64abaa2aa604192638c44d07ebef6bb23269a6788487a914b3dbbce85036393e` | **Used** (sculpted sunken boardwalk & smoky-violet acrylic Pier Deck plate with neon lane trim & warm marquee bulbs). |
| `targets_3d_master.png` | `gemini-nano-banana-3` | `2048x2048` | RGBA | `506a8ba247951092ea4d1f803f3a3639a182ccd4578e3704e65b04a30575a156` | **Used** (2x2 sculpted RGBA sheet: lime/magenta brass drop targets, chrome-bracketed cyan standup target, recessed drop slot). |
| `inserts_3d_master.png` | `gemini-nano-banana-3` | `2496x1664` | RGBA | `d377b3b65ce924317e5506815ad4aa9228e8478101ca1fed76fb5ba3f593b732` | **Used** (2x3 sculpted neutral faceted crystal-glass inserts in riveted antique-brass bezels: arrow, pearl, shell, hex, chevron, starburst). |
| `bg_rework_4k_v2.jpg` (scratch) | `gemini-nano-banana-3` | `3634x4544` | RGB | `fa2c749a99885d0bc16b43d8ca24f30a311a053ea07e7f6f1401357447c0903c` | **Rejected** (oversized anglerfish obscured pop bumper nest). |

---

## Blank-Page v2 Redesign (2026-12-24 — Original 3:5 Widebody Architecture, Strict Layer Separation & Complete Moving Assets)

Following design research (`tools/art/tables/RESEARCH.md`) and technical review, **Abyss Carnival** was redesigned from a blank page at **`600 x 1000` (`3:5`)** with zero legacy Space Cadet / Table A reuse, strict static-vs-moving layer separation, zero spherical pearl props, a blazing mirror-chrome steel pinball, and complete articulated/discrete sprites for every moving and animated part. Per public-repository hygiene policy, all v2 masters are archived externally outside git and consumed via `--masters-dir`.

| External Master (`tables/abyss_carnival/`) | Model | Size | Mode | SHA-256 | Status & Notes |
|---|---|---|---|---|---|
| `deck_unlit_v2.jpg` | `gemini-nano-banana-3` | `3060x5440` | RGB | `91dd8e974e6c21861eba38884eb6b1d18787bf885549ec4bb571878929251ef5` | **Used** — 4K bare static unlit playfield deck ONLY (zero flippers, plunger, balls, ramps, toys, bumper caps, or pearls; pixel-aligned to `layout_guide.png`). |
| `deck_lit.jpg` | `gemini-nano-banana-3` | `3060x5440` | RGB | `b0d08ba2f76b76dfcf0e61470ba723c005cd7772c4ba7e4aa37f772fdda34a09` | **Used** — Pixel-locked 4K bare static lit playfield deck edited directly from `deck_unlit_v2.jpg` (zero added moving parts). |
| `ball_bright_chrome.png` | `gemini-nano-banana-3` | `2048x2048` | RGBA | `a73ae0c687a42e32229dd01b2bde47ef99cd90822f183040cc1e02041fda4f2f` | **Used** — Bright mirror-polished chrome-silver steel pinball with dark metallic Fresnel rim for high contrast everywhere. |
| `flippers_3d.png` | `gemini-nano-banana-3` | `2496x1664` | RGBA | `0a658aa3a20d6bc2a6673010c2f36d8e1107668987cc0f824875d6023cb2cef4` | **Used** — 3x2 sheet (`main_left`, `main_right`, `upper_left` in discrete `rest` + `flash` frames, true upper-left lighting). |
| `plunger_parts.png` | `gemini-nano-banana-3` | `2336x1752` | RGBA | `82f39f56697a33868002011bfa23e3574edb4ff106f3ef27eaa50c4d37811771` | **Used** — 1x5 modular plunger assembly (sliding chrome rod + 4 discrete helical spring compression states). |
| `bumper_frames.png` | `gemini-nano-banana-3` | `2496x1664` | RGBA | `8f74c5bee2b729de304e12303ec8932ce9ab83fbed3074d3ef4661b2b1904d8b` | **Used** — 2x3 cyan/magenta/lime jellyfish pop bumpers (discrete `idle` + expanding shockwave `hit` frames, zero pearls). |
| `slingshot_frames.png` | `gemini-nano-banana-3` | `2496x1664` | RGBA | `eeda7f613bae2d3a90c3defd852dee7754fe35bbd540d4c91b0f73a76eff0695` | **Used** — 2x2 left/right translucent coral-seahorse slingshots (`rest` + flexing rubber & solenoid `kick` frames). |
| `spinner_frames.png` | `gemini-nano-banana-3` | `2720x1530` | RGBA | `061e5d1c0bc5e7cb265c3c35729dd4da0a0e3f1cd1c9f3145e165f02f270ea4c` | **Used** — 1x6 true 3D perspective rotation frames (`0, 30, 60, 90, 120, 150 deg`) of the Starfish Spinner. |
| `mechs_and_prism.png` | `gemini-nano-banana-3` | `2496x1664` | RGBA | `a0b07d2184f4edb57ba9611b54ec1d1118bbb24a9a62db2c522d1f3c6b5202eb` | **Used** — 2x3 hexagonal Captive Crystal Prism (`idle`, `hit_flare`), pivoted Diverter Blade, One-Way Wire Gate, Octagonal Retractable Save Post, and Kickback Solenoid Arm. |
| `rollovers_and_targets.png` | `gemini-nano-banana-3` | `2496x1664` | RGBA | `8a1bc7121f55908aedd04b3216ad2bd7e8bae5b07640d1f0930d8245f2a688a1` | **Used** — 2x3 star rollover switch (`up`, `pressed`), horizontal lime `J-A-W` drop target (`up`, `hit`, `down`), and magenta `R-I-D-E` standup target. |
| `toy_anglerfish_parts.png` | `gemini-nano-banana-3` | `2496x1664` | RGBA | `0c9ae9bf3f34a6550a7400b367723e334324622dfa8efbda6d6e210055683702` | **Used** — 1x3 articulated rig (`upper_canopy` over-ball, hinged `jaw_lower` with pivot, circular neon `throat_vortex` under-ball; zero blended frames). |
| `toy_ferris_parts.png` | `gemini-nano-banana-3` | `2720x1530` | RGBA | `dd8d5dae116140d57ff57b77c9b21767b2bd4fa94aac227a88884ed36119f704` | **Used** — 1x2 articulated rig (static turntable base + symmetrical 8-spoke rotating wheel ring with jellyfish-lantern gondolas). |
| `toy_ticket_booth.png` | `gemini-nano-banana-3` | `2048x2048` | RGBA | `11eca5d3a78e411a7cdfdc9ef1867bdc63b639e2b8df2fe0515d809c8211ad6e` | **Used** — Over-ball miniature Victorian-neon Ticket Booth scoop awning canopy. |
| `char_octopus_frames.png` | `gemini-nano-banana-3` | `2720x1530` | RGBA | `9dfd3b61a32abc15adc5d6465ed875d43b77e9698648632bb3c420ced576a20c` | **Used** — 1x2 animated Octopus Ringmaster (`idle` + `jackpot_cheer` tipping top hat & juggling diamond tickets/brass bells — zero pearls). |
| `inserts_v2.png` | `gemini-nano-banana-3` | `2720x1530` | RGBA | `ce337841316bdecb155d1499c62b9ed6a37d3bfc55d9bcb8115872e929a2e29f` | **Used** — 2x4 neutral faceted crystal inserts in brass bezels (`arrow`, `diamond`, `starburst`, `shell`, `chevron`, `hex`, `ticket_rect`, `pip` — zero round pearl shapes). |
| `fx_and_flashers.png` | `gemini-nano-banana-3` | `2720x1530` | RGBA | `0d8acf127e06c5b12b6007868d46645cc6054198bffa43da6bb0e58f3727a99c` | **Used** — 2x4 flasher dome (`off`/`lit`), 3-frame spark burst, jackpot shockwave ring, crystal underwater ripple, and ball comet trail. |
| `ramp_abyss_drop_clean.png` | `gemini-nano-banana-3` | `1664x2496` | RGBA | `04ede586d7c82bf4bea687d657cab8d7adde6d45fe7d3d4535750b12e8f3e0c4` | **Used** — Layout-locked over-ball translucent cyan acrylic ramp (edited from `ramp_abyss_drop.png` to remove stray ball). |
| `ramp_tidal_coaster.png` | `gemini-nano-banana-3` | `1530x2720` | RGBA | `e131c79eabd7b16dddd30ef1378d5c4d17d592ac4b1ed88cc4ed49a76b7b251d` | **Used** — Layout-locked over-ball translucent hot-magenta coral rollercoaster ramp. |
| `rail_abyss_return.png` | `gemini-nano-banana-3` | `1530x2720` | RGBA | `5f047a3cad6b900c677133a622b55d4dc11e12536c51f82f65d0b1e6d906e9ab` | **Used** — Layout-locked over-ball open-center twin-wire chrome/brass return habitrail feeding Left Combo Inlane. |
| `rail_coaster_return.png` | `gemini-nano-banana-3` | `1530x2720` | RGBA | `e44e52b0d93875f6333ee81f8e18ad5b74ce74af1ec6b8ccb67893665a81143e` | **Used** — Layout-locked over-ball open-center twin-wire chrome/brass return habitrail feeding Right Inlane. |
| `deck_unlit_v1.jpg` | `gemini-nano-banana-3` | `3060x5440` | RGB | `f66ae637fa48404678a564ff3c2bff3fa786a7c0f02817999d9e75777972c7d4` | **Rejected** — `deck_unlit_v2.jpg` achieved tighter socket alignment and richer underwater carnival detail. |
| `ramp_abyss_drop.png` | `gemini-nano-banana-3` | `1664x2496` | RGBA | `864e177db34bf3b29982324eafaeca22968a41fd5126eedff279d63853986510` | **Rejected** — Contained a painted silver pinball in upper U-turn; replaced by `ramp_abyss_drop_clean.png`. |

---

## 5. Abyss Carnival v3 (`640 x 960` Maximized 2:3, Calmer Deck, Pearl-Free, Synced Audio & Exact Placements)

Generated via Paid Gemini API (`gemini-nano-banana-3`, `thinkingLevel: HIGH`, Paid Gemini API Additional Terms of Service `https://ai.google.dev/terms`). All v3 2K/4K masters are stored externally outside git and consumed via `--masters-dir`.

| Asset | Role | Model | Spec | True Size | Status | SHA-256 |
|---|---|---|---|---|---|---|
| `deck_unlit_v3_23.jpg` | Initial 2:3 bare unlit deck (superseded after removing left-inlane mini-triangle & shooter rod tip) | `gemini-nano-banana-3` | 4K (2:3) | 3328x4992 | **unused (ref)** | `recorded in external archive` |
| `deck_unlit_v3_clean.jpg` | Final 2:3 bare static unlit deck -> `export/background.png` (`1280x1920`), `export/background_hi.png` (`1920x2880`) | `gemini-nano-banana-3` | 4K (2:3) | 3328x4992 | **used** | `abfd364d9c931894e28cf0b6cbe089f25f952f3257c0934eb1bb4228785c9be8` |
| `deck_lit_v3_clean.jpg` | Pixel-locked 2:3 GI lit deck -> `export/background_lit.png`, `export/background_lit_hi.png`, `gi*.png` | `gemini-nano-banana-3` | 4K (2:3) | 3328x4992 | **used** | `c0d5197199a701c713db7a6a2e3813c19daa23ba169bfabca8191f6ade3f260a` |
| `slingshot_frames_v2.png` | Tall 1:2 seahorse slingshots (rest + kick, locked scale) -> `export/slingshots.png` | `gemini-nano-banana-3` | 2K RGBA | 2496x1664 | **used** | `external archive (v3)` |
| `ramp_tidal_coaster_v2.png` | Curved chrome-and-brass lipped Tidal Coaster ramp -> `export/ramp_tidal_coaster.png` | `gemini-nano-banana-3` | 2K RGBA | 1530x2720 | **used** | `external archive (v3)` |
| `surround_iphone_v2.jpg`, `surround_ipad_v2.jpg`, `surround_ipad_land_v2.jpg`, `surround_mac_v2.jpg`, `backglass_master_v2.jpg`, `title_master_v2.jpg` | Pearl-free 4K surrounds, backglass & title (faceted crystals & stars replacing all pearl orbs) | `gemini-nano-banana-3` | 4K | 3060x5440 / 3504x4672 / 4672x3504 / 5440x3060 | **used** | `external archive (v3)` |

---

## 6. Abyss Carnival v4 (Lush Happy-Medium Playfield, 4 Jellyfish Bumpers, 2 Spinners, Rising Kraken Bell-Tower, 30 Custom SFX, 4-State Labeled Previews)

| Asset | Role | Model | Spec | True Size | Status | SHA-256 |
|---|---|---|---|---|---|---|
| `deck_unlit_v4.jpg` | Initial happy-medium reef draft (before solid-panel filigree fill) | `gemini-nano-banana-3` | 4K (2:3) | 3328x4992 | **unused (ref)** | `external archive (v4)` |
| `deck_unlit_v4_final.jpg` | Final lush happy-medium bare static deck -> `export/background.png` (`1280x1920`), `export/background_hi.png` (`1920x2880`) | `gemini-nano-banana-3` | 4K (2:3) | 3328x4992 | **used** | `7b2f7cd89f3c14e030fb016cc09180f3a19925d5bea0eafa76dd0b4133ff71d8` |
| `deck_lit_v4_final.jpg` | Pixel-locked GI lit show deck -> `export/background_lit.png`, `export/background_lit_hi.png`, `gi*.png` | `gemini-nano-banana-3` | 4K (2:3) | 3328x4992 | **used** | `11bbb3e20294757fc96d23ef318dfd8eae5ebad59268f8c8e962667bb88aca31` |
| `toy_rising_kraken.png` | 5-frame Rising Under-Table Kraken Bell-Tower (`hatch_closed`, `hatch_open_glow`, `spire_emerging`, `spire_up_idle`, `spire_up_hit`) -> `export/toy_rising_kraken.png` | `gemini-nano-banana-3` | 2K RGBA | 2720x1530 | **used** | `external archive (v4)` |
| `bumper_jelly_uv.png` | 4th Ultraviolet Jellyfish Pop Bumper (`uv_idle`, `uv_hit`) -> packed into 2x4 `export/bumper_jelly.png` | `gemini-nano-banana-3` | 1K RGBA | 1248x832 | **used** | `external archive (v4)` |

---

## 7. Abyss Carnival v5 (Critic Resolution Pass: Dark Unlit Flashers, Distinct Mech Rest States, Seamless Symmetrical Spinner, Guarded J-A-W Maw, 74/74 Dark Sockets, Seamless Audio Loops)

Generated via Paid Gemini API (`gemini-nano-banana-3`, `thinkingLevel: HIGH`, Paid Gemini API Additional Terms of Service `https://ai.google.dev/terms`). All v5 masters are stored externally outside git and consumed via `--masters-dir`.

| Tag | External File | Model | Spec | Pixels | Date (Local) | Status | SHA-256 |
|---|---|---|---|---|---|---|---|
| `abyss_deck_unlit_v5` | `deck_unlit_v5.jpg` | `gemini-nano-banana-3` | 4K (2:3) | 3328x4992 | 2026-12-24 15:36:50 | **superseded/ref** | `4bcc15d3e02338ee8840e8cf0f6e32beed2ab614d458c56982adb886760650a7` |
| `abyss_spinner_sym_v5` | `spinner_starfish_sym_v5.png` | `gemini-nano-banana-3` | 2K (16:9) | 2720x1530 | 2026-12-24 15:37:05 | **used** | `3154da51b57b4c57d42a5eaa4e7094a12983a4860a4277c5e0453cdeb78b01eb` |
| `abyss_anim_fixes_v5` | `anim_fixes_v5.png` | `gemini-nano-banana-3` | 2K (3:2) | 2496x1664 | 2026-12-24 15:37:23 | **used** | `c5f54cf3244ef1788cf552c9bc293f998abeef2830fa8378a46501f030b83b40` |
| `abyss_deck_unlit_v5b` | `deck_unlit_v5b.jpg` | `gemini-nano-banana-3` | 4K (2:3) | 3328x4992 | 2026-12-24 15:43:08 | **superseded/ref** | `f59a4d08ecf764342d46a0307f2febb8b148846f09e873b718582cef14983dbf` |
| `abyss_deck_unlit_v5c` | `deck_unlit_v5c.jpg` | `gemini-nano-banana-3` | 4K (2:3) | 3328x4992 | 2026-12-24 15:57:11 | **superseded/ref** | `766ea0d80788d3029bfc04aca5e7bab51c9886931c19445ad885ec1c7f2be7a6` |
| `abyss_deck_lit_v5c` | `deck_lit_v5c.jpg` | `gemini-nano-banana-3` | 4K (2:3) | 3328x4992 | 2026-12-24 16:00:15 | **superseded/ref** | `b012749b8444a81b749feb1748a9ab1af9c2b8ded4d339581bf7096d42bb03fd` |
| `abyss_deck_unlit_v5d` | `deck_unlit_v5d.jpg` | `gemini-nano-banana-3` | 4K (2:3) | 3328x4992 | 2026-12-24 16:08:15 | **used** | `4d6c076b9f7277e39d699f39af9c2d6ba8e3de9a4b246a69dad6b4469c1c1554` |
| `abyss_deck_lit_v5d` | `deck_lit_v5d.jpg` | `gemini-nano-banana-3` | 4K (2:3) | 3328x4992 | 2026-12-24 16:11:01 | **used** | `060923363588f0cda7c058366a4e5f6392b911dc3a2ec1068869644fe5a0c684` |


---

## 8. Abyss Carnival v6 (Surgical Painting Polish, Zero Chrome Balls on Backglass, Complete 96-Moment 120 Hz Choreography & Shot Tune)

Generated via Paid Gemini API (`gemini-nano-banana-3`, `thinkingLevel: HIGH`, Paid Gemini API Additional Terms of Service `https://ai.google.dev/terms`). All v6 masters are stored externally outside git and consumed via `--masters-dir`.

| Tag | External File | Model | Spec | Pixels | Date (Local) | Status | SHA-256 |
|---|---|---|---|---|---|---|---|
| `abyss_deck_unlit_v5e` | `deck_unlit_v5e.jpg` | `gemini-nano-banana-3` | 4K (2:3) | 3328x4992 | 2026-12-24 17:15 | **used** | `4a24d05820c86c038ef07da27c543abd7d304041b9cdb5a657d79fb7ae3f61ca` |
| `abyss_deck_lit_v5e` | `deck_lit_v5e.jpg` | `gemini-nano-banana-3` | 4K (2:3) | 3328x4992 | 2026-12-24 17:15 | **used** | `2516a499e1440fba6bb4a3f8c4342a0d2a62f87bb054f88b05518b20e6a17695` |
| `abyss_backglass_v3` | `backglass_master_v3.jpg` | `gemini-nano-banana-3` | 4K (4:3) | 4672x3504 | 2026-12-24 17:15 | **superseded/ref** | `e4d915815edc9cd5e9220fa3efa64db0c737fed9f293748720f5423b772c5974` |
| `abyss_backglass_v3b` | `backglass_master_v3b.jpg` | `gemini-nano-banana-3` | 4K (4:3) | 4672x3504 | 2026-12-24 18:41 | **used** | `35f662aae7492d4d04fc4ac74ac685a2c8944f269721bcddacf893cd3288131e` |

---

## 9. Abyss Carnival v6.15 (Round 27 — 120 Hz Ball Path, Pixel-Registered Split Ramp/Rail Layers, Downward Pink Coaster Rework, Uniform-Width Brass Plunger Spring & 12 Ball-Path Foley WAVs)

### 9.1 Artwork Assets (`export/*.png`)

| Asset / Candidate | Role | Model / Tooling | Spec | Pixels | Date (Local) | Status | SHA-256 |
|---|---|---|---|---|---|---|---|
| `abyss_coaster_mouth_rework_v1` | Initial downward translucent pink acrylic downspout rework (superseded — outer bulb touched left edge) | `gemini-nano-banana-3` | 1K (1:1) | 1024x1024 | 2026-12-25 | **rejected / unused** | `cd61662ac353b74646776e2ba9e5800b880a695bfcc08e252706981d9a1094a3` |
| `abyss_coaster_mouth_rework_v2` | Seamless downward translucent pink coral-ribbed acrylic downspout + arched weathered-brass exit collar replacing old left-facing silver horn | `gemini-nano-banana-3` | 1K (1:1) | 1024x1024 | 2026-12-25 | **used** | `a88aeab3de5d3eb175d0226a2dcd83d69cd12969b4dd6ad9abd6c85be47730df` |
| `export/ramp_tidal_coaster.png` | Reworked Tidal Coaster track bed (`zLayer: 70`, grafted seamlessly from `abyss_coaster_mouth_rework_v2` with all enclosed rail-to-wall background gaps matted to clean alpha, exact `840x1680`, anchor `[396, 71]`) | `gemini-nano-banana-3` + deterministic PIL graft & alpha cleanup | RGBA PNG | 840x1680 | 2026-12-25 | **used** | `216e709dd362f6a6ff76ad6a2d578054e9ae5fb497d56664d6616d14d1cb1eb5` |
| `export/ramp_tidal_coaster_over.png` | Split front layer (`zLayer: 80`): translucent pink glass canopy, outer chrome rails & bulbs, and arched weathered-brass exit collar (exact `840x1680`, anchor `[396, 71]`) | Derived from `ramp_tidal_coaster.png` + deterministic PIL glass canopy | RGBA PNG | 840x1680 | 2026-12-25 | **used** | `10320dcd4e9f4949ac545cf46067a97761016efad53553935063e4db5b532890` |
| `export/ramp_abyss_drop_over.png` | Split front layer (`zLayer: 60`): translucent icy-cyan acrylic canopy, chrome side rails, pixel-registered front brass funnel hoop, riveted collar & exit clamp (exact `896x1044`, anchor `[1, 114]`) | Derived from `ramp_abyss_drop.png` + `rail_abyss_return.png` + deterministic PIL glass canopy | RGBA PNG | 896x1044 | 2026-12-25 | **used** | `e8789dc2b12531812857029b0779cd8cce1b65046892f7fecce4e61d56a099e4` |
| `export/rail_coaster_return_over.png` | Split front wireform retainer hoops (`zLayer: 40`, upper-mid retaining straps only; exit tips 100% open; exact `536x2464`, anchor `[391, 97]`) | Deterministic PIL metallic shader matching Abyss Victorian brass | RGBA PNG | 536x2464 | 2026-12-25 | **used** | `83f32f0700ba2b46935c28dbb47b96fe995fe5df847566a7eb3c7ad26f78e177` |
| `export/rail_abyss_return_over.png` | Split front brass funnel hoop & riveted collar (`zLayer: 40`, lower wireform & exit tips 100% open; exact `432x1824`, anchor `[8, 265]`) | Extracted directly from `rail_abyss_return.png` | RGBA PNG | 432x1824 | 2026-12-25 | **used** | `2a150a9e34087f0af5f33cda815edc4ce21b15f53d317ecbe367ff30071b5498` |
| `export/plunger_spring.png` | Uniform-diameter `15.5 u` brushed antique-brass/steel 4-frame helical compression spring (`63.5 -> 49.0 -> 35.0 -> 22.75 u`, subtle cyan inner glow on frames 2–3; exact `512x272`, 4 cols of `128x272`) | Deterministic 3D cylindrical helix PIL shader matched to `plunger_rod.png` brass palette | RGBA PNG | 512x272 | 2026-12-25 | **used** | `e453ce4127572f603c6a667e04e96d01a8e8e66cf8b89ab8dba5ec44ffac2f9f` |
| `export/ball.png` | Re-centered and calibrated to exact `88x88 px` (`22.00 u`) at `(63.5, 63.5)` inside `128x128` cell (`0.00 u` plunger/wall offset) | Deterministic PIL affine centering from existing `ball.png` | RGBA PNG | 128x128 | 2026-12-25 | **used** | `d6d5c3b6eeaa98ad79f13f60527d9e3f59874cea746eb1d7123031823dd9b78c` |

### 9.2 Ball-Path Foley Audio Assets (`audio/*.wav`, v9.4 — 12 New Active Files, 146 Total / 34.1 MB)

Nine of the 12 new 48 kHz 16-bit stereo WAV files (`sfx_plunger_strike`, `sfx_funnel_catch`, `sfx_ball_land`, `sfx_subway_rumble`) are sliced, layered, and mastered deterministically from Abyss Carnival's genuine `gemini-omni-1.2-flash` multi-event raw takes, and the three brass diving-bell ratchet ticks (`sfx_plunger_pull_tick_01..03.wav`) are generated via deterministic Python/NumPy physical-modeling DSP (zero third-party stock audio):

| Active File (`audio/`) | Kind | Google Model(s) | Date | Source Take(s) | Duration | SHA-256 |
| :--- | :--- | :--- | :---: | :--- | :---: | :--- |
| `sfx_plunger_pull_tick_01.wav` | SFX | Python/NumPy physical-modeling DSP (filtered antique brass diving-bell ratchet pawl + underwater pressure-bubble chirp) | 2026-12-25 | deterministic brass/bubble synthesis | 0.13 s | `1f436d592c2f62f877e66fb28d8b1cf4546f73bd570bc017ac58d554db416de9` |
| `sfx_plunger_pull_tick_02.wav` | SFX | Python/NumPy physical-modeling DSP (filtered antique brass diving-bell ratchet pawl + underwater pressure-bubble chirp) | 2026-12-25 | deterministic brass/bubble synthesis | 0.13 s | `cda0016462e467901a384232973ed56426f9653f1760832c2989da3f7f42abd7` |
| `sfx_plunger_pull_tick_03.wav` | SFX | Python/NumPy physical-modeling DSP (filtered antique brass diving-bell ratchet pawl + underwater pressure-bubble chirp) | 2026-12-25 | deterministic brass/bubble synthesis | 0.13 s | `2e9cd888bc6143f994525ef2a0e6879b875745af8e7f22355628840b5152f94b` |
| `sfx_plunger_strike_01.wav` | SFX | `gemini-omni-1.2-flash` | 2026-12-25 | `omni_plunger_vuk_kickback.wav`, `omni_flippers_slings.wav`, `omni_jelly_bumpers_v2.wav`, `omni_mech_fix_v3.wav` | 0.23 s | `9fb4cede6d70ee4dbb131bb5a366d6d935ba945777eff3cc269378b820d825b7` |
| `sfx_plunger_strike_02.wav` | SFX | `gemini-omni-1.2-flash` | 2026-12-25 | `omni_plunger_vuk_kickback.wav`, `omni_flippers_slings.wav`, `omni_jelly_bumpers_v2.wav`, `omni_mech_fix_v3.wav` | 0.23 s | `c6c170108b350c88a87d55bf13ecafe9bde02dfa1eb7d3df04fb3b7484d80a29` |
| `sfx_funnel_catch_01.wav` | SFX | `gemini-omni-1.2-flash` | 2026-12-25 | `omni_targets_drops.wav`, `omni_ticket_ferris_orbit.wav`, `omni_captive_prism.wav`, `omni_jelly_bumpers.wav` | 0.20 s | `0a6f0c10c49b25eb7ab8e464ba9279828d18f04be4ca34db82e90216ce55a0ab` |
| `sfx_funnel_catch_02.wav` | SFX | `gemini-omni-1.2-flash` | 2026-12-25 | `omni_targets_drops.wav`, `omni_ticket_ferris_orbit.wav`, `omni_captive_prism.wav`, `omni_jelly_bumpers.wav` | 0.19 s | `951fa2ce0d53150b2a985965f8c7b159a2ccca20e6700e212d7b6d996ed981d5` |
| `sfx_funnel_catch_03.wav` | SFX | `gemini-omni-1.2-flash` | 2026-12-25 | `omni_targets_drops.wav`, `omni_ticket_ferris_orbit.wav`, `omni_captive_prism.wav`, `omni_jelly_bumpers.wav` | 0.20 s | `fe75796304203753907eecb1ae81ff8b0e1069df602d972a5ff01258c7ad36c3` |
| `sfx_ball_land_01.wav` | SFX | `gemini-omni-1.2-flash` | 2026-12-25 | `omni_nudge_tilt_drain.wav`, `omni_mech_fix_v3.wav`, `omni_jelly_bumpers.wav` | 0.20 s | `0ddab84e732a7ea94bb14360f394235a78d4a3f9a1b1e795e28c330f94c7a9d5` |
| `sfx_ball_land_02.wav` | SFX | `gemini-omni-1.2-flash` | 2026-12-25 | `omni_nudge_tilt_drain.wav`, `omni_mech_fix_v3.wav`, `omni_jelly_bumpers.wav` | 0.20 s | `0530a67debf6d81a9633b20bb4d11d7afa5ced5df513b5a4e27b7470bbf32995` |
| `sfx_ball_land_03.wav` | SFX | `gemini-omni-1.2-flash` | 2026-12-25 | `omni_nudge_tilt_drain.wav`, `omni_mech_fix_v3.wav`, `omni_jelly_bumpers.wav` | 0.20 s | `2b77519f288cb071937c0407c93df3ba6bb90573c44b13dd4d5f778e816f10fe` |
| `sfx_subway_rumble.wav` | SFX | `gemini-omni-1.2-flash` | 2026-12-25 | `omni_anglerfish_maw.wav`, `omni_maw_vuk_v4.wav`, `omni_smooth_roll_v3.wav`, `omni_mech_fix_v3.wav` | 0.44 s | `9cdf4d7ca5687c38b1315aa04e5f91e1d02615aa6d79af923044a0fdbc43d8a8` |

---

## 10. Abyss Carnival v6.16 (Round 28 — Recessed Brass Serve Elevator Well & Lossless Ticket Booth 3D Depth Split)

| Export Asset | Role & Derivation | Spec | Pixels | Date (Local) | Status | SHA-256 |
|---|---|---|---|---|---|---|
| `export/toy_serve_well.png` | Riveted antique-brass recessed submarine ball-elevator well (`zLayer: 10`, placed at `[609.0, 790.0]` cleanly clear of gold plunger plate for 100%-solid-steel `alpha = 1.0` serves); deterministic PIL/NumPy 3D metallic collar shader, `alpha < 8` scrubbed | RGBA PNG | 128x128 | 2026-12-25 | **used** | `1a53f16d8114b6b348e2b107b765007f1afde526f79c7b8667932c6069152623` |
| `export/toy_ticket_booth.png` | Lossless complementary back depth layer (`zLayer: 12`, far-right doorway jamb & floor-level brass mounting flange split from original `toy_ticket_booth.png`), `alpha < 8` scrubbed | RGBA PNG | 344x344 | 2026-12-25 | **used** | `e35326cd7935e0d6f2e3aee1c6a5d855b233472abd2d1aec9624ec82b15a980e` |
| `export/toy_ticket_booth_over.png` | Lossless complementary front depth layer (`zLayer: 65`, dome, awning, marquee, left wall & curved cyan archway lintel over emerging ball; pixel-registered `344x344`, `anchor: "centre"`), `alpha < 8` scrubbed | RGBA PNG | 344x344 | 2026-12-25 | **superseded (v6.16 -> v6.17)** | `92c347d0eef15630d4a991c3284ccaa23d7d6ea830c8cc8141a6e4cb266b5206` |

---

## 11. Abyss Carnival v6.17 (Closing 4-Frame Brass Serve Iris & Hollow Ticket Booth Doorway Cutout)

| Export Asset | Role & Derivation | Spec | Pixels | Date (Local) | Status | SHA-256 |
|---|---|---|---|---|---|---|
| `export/toy_serve_well.png` | 4-frame closing 6-blade spiral antique-brass submarine iris shutter (`columns: 4`, `frameOrder: ["closed", "opening_1", "opening_2", "open"]`, `zLayer: 10`, driven by `ballServe.wellAnimation` at `[609.0, 790.0]` so the hatch seals flush behind resting, pulled, and launching balls); deterministic 4x-supersampled PIL/NumPy 3D metallic shader, `alpha < 8` scrubbed | RGBA PNG | 512x128 | 2026-12-25 | **used** | `78b1eb78c8481905d06f99149ae6ff077fb98abfe0a3ad7090f4269c0ad19057` |
| `export/toy_ticket_booth.png` | Lossless complementary back depth layer (`zLayer: 12`, dark doorway interior cavity + far-right doorway jamb & floor-level brass mounting flange split from original `toy_ticket_booth.png`), `alpha < 8` scrubbed | RGBA PNG | 344x344 | 2026-12-25 | **used** | `b70612576a54b7f293bb10b621322d2ed18007e4d2e4cb10a81354e8e77494fa` |
| `export/toy_ticket_booth_over.png` | Lossless complementary front depth layer (`zLayer: 65`, dome, awning, marquee, left wall & clean hollow curved cyan archway cutout with dark doorway interior removed; pixel-registered `344x344`, `anchor: "centre"`), `alpha < 8` scrubbed | RGBA PNG | 344x344 | 2026-12-25 | **used** | `87a2babd7f5f801decce91844dff84454659174508da06a615d71b8196f5738f` |

---

## 12. Abyss Carnival v6.18 (Round 32 — 3-Tier Velocity-Layered Flipper Audio, 12 New Active Files, 158 Total / 36.2 MB)

All **12 new 48 kHz 16-bit stereo WAV files** (`soft` and `hard` velocity tiers for `sfx_flip_left`, `sfx_flip_right`, and `sfx_upper_flipper`, keeping all 9 existing `mid` takes unchanged) are **AI-made with Google models, not recorded with a microphone** — sliced, layered, and mastered deterministically strictly from Abyss Carnival's own archived `gemini-omni-1.2-flash` multi-event raw takes (zero third-party stock audio):

| Active File (`audio/`) | Kind | Google Model(s) | Date | Source Take(s) | Duration | SHA-256 |
| :--- | :--- | :--- | :---: | :--- | :---: | :--- |
| `sfx_flip_left_soft_01.wav` | SFX (Flipper Soft) | `gemini-omni-1.2-flash` | 2026-12-25 | `omni_flippers_slings.wav`, `omni_mech_fix_v3.wav`, `omni_kraken_tower.wav` | 0.25 s | `cfebd000db11698ed3f3692318a5ec85fb550b41f78182dec51247a24e78b098` |
| `sfx_flip_left_soft_02.wav` | SFX (Flipper Soft) | `gemini-omni-1.2-flash` | 2026-12-25 | `omni_flippers_slings.wav`, `omni_mech_fix_v3.wav`, `omni_jelly_bumpers.wav` | 0.25 s | `3092d5632b5cd92e1e41f106b5b3a5b4c553cf6b3d766b4c2471cc757892f063` |
| `sfx_flip_left_hard_01.wav` | SFX (Flipper Hard) | `gemini-omni-1.2-flash` | 2026-12-25 | `omni_flippers_slings.wav`, `omni_mech_fix_v3.wav`, `omni_kraken_tower.wav`, `omni_anglerfish_maw.wav` | 0.33 s | `4c2bdfb2da07fcaf0c81fca6286aa119c0169566c81ac7b43aea0162036dc405` |
| `sfx_flip_left_hard_02.wav` | SFX (Flipper Hard) | `gemini-omni-1.2-flash` | 2026-12-25 | `omni_flippers_slings.wav`, `omni_mech_fix_v3.wav`, `omni_kraken_tower.wav`, `omni_anglerfish_maw.wav` | 0.36 s | `c6f28ce1073eed54074940d42df374ac420018989f65700b6b1263ee6710e68a` |
| `sfx_flip_right_soft_01.wav` | SFX (Flipper Soft) | `gemini-omni-1.2-flash` | 2026-12-25 | `omni_flippers_slings.wav`, `omni_targets_drops.wav`, `omni_mech_fix_v3.wav` | 0.25 s | `dcaa1ee3e9dce474e9cebdf08b675978530f508383c38816ec961eacd1044e02` |
| `sfx_flip_right_soft_02.wav` | SFX (Flipper Soft) | `gemini-omni-1.2-flash` | 2026-12-25 | `omni_flippers_slings.wav`, `omni_targets_drops.wav`, `omni_mech_fix_v3.wav` | 0.25 s | `69801cae552b1a41313011e2b58d05b997a3c01b1216e08f85dad1edb11c12e3` |
| `sfx_flip_right_hard_01.wav` | SFX (Flipper Hard) | `gemini-omni-1.2-flash` | 2026-12-25 | `omni_flippers_slings.wav`, `omni_targets_drops.wav`, `omni_mech_fix_v3.wav` | 0.33 s | `715aa49e5701c5cb46ce5c9fd50edcf9cc6733fcc580ab01ecdf79028e46131f` |
| `sfx_flip_right_hard_02.wav` | SFX (Flipper Hard) | `gemini-omni-1.2-flash` | 2026-12-25 | `omni_flippers_slings.wav`, `omni_targets_drops.wav`, `omni_anglerfish_maw.wav`, `omni_jelly_bumpers.wav` | 0.33 s | `c0eb338481ec38844c367deda4572ef9ca56a72f41c6130d8167609027b1121b` |
| `sfx_upper_flipper_soft_01.wav` | SFX (Upper Flipper Soft) | `gemini-omni-1.2-flash` | 2026-12-25 | `omni_flippers_slings.wav`, `omni_spinners_rollovers.wav`, `omni_mech_fix_v3.wav` | 0.25 s | `5b8885836f1a28839a516fe45528249f1cb889046f8c83f4466705bd3f8ae5dd` |
| `sfx_upper_flipper_soft_02.wav` | SFX (Upper Flipper Soft) | `gemini-omni-1.2-flash` | 2026-12-25 | `omni_flippers_slings.wav`, `omni_jelly_bumpers.wav`, `omni_mech_fix_v3.wav` | 0.25 s | `66cb002f43e1469b5a2975ab7a0cd30d20a1eb43bd9acac08e06531cbf1cc809` |
| `sfx_upper_flipper_hard_01.wav` | SFX (Upper Flipper Hard) | `gemini-omni-1.2-flash` | 2026-12-25 | `omni_flippers_slings.wav`, `omni_spinners_rollovers.wav`, `omni_kraken_tower.wav`, `omni_captive_prism.wav` | 0.33 s | `59ace5fd780e09bed7f444f5c546f02a60de5ceb82be7bd2b0160166e3a02ca2` |
| `sfx_upper_flipper_hard_02.wav` | SFX (Upper Flipper Hard) | `gemini-omni-1.2-flash` | 2026-12-25 | `omni_flippers_slings.wav`, `omni_anglerfish_maw.wav`, `omni_targets_drops.wav`, `omni_jelly_bumpers.wav` | 0.33 s | `baca73d334dd2e4cdb0aa02ce6b2a9b70c0f1162353ca7aa42315b597f1e5040` |
