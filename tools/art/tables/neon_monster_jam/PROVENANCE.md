# Voltage Fang Festival (`neon_monster_jam`): Image & Music Provenance

Every generated image and music master for **Voltage Fang Festival** (internal ID `neon_monster_jam` — used, reference-only, and rejected) is recorded below with its exact tag, status, model, dimensions, timestamp, SHA-256 hash, and source take/prompt record (verbatim prompts for API paintings & music below; 1:1 model/source-take/SHA-256 record for all 154 active audio WAVs in Section 2). High-resolution external masters live outside this public repository and are read by build scripts via `--masters-dir` or `PINBALL_ART_MASTERS`. The approved 4K style bible lives in `masters/style_bible.jpg`.

## Generation tooling

- **Images (paintings, transparent RGBA sprite sheets, overhead ramps, and UI skin):** Google Paid Gemini API (`gemini-nano-banana-3`), `thinkingLevel: HIGH`, `4K` for table/backglass/title/surround paintings and `2K`/`1K` native RGBA (`background: transparent`) for hardware sprites and UI controls.
- **Music loops:** Google Paid Gemini API (`lyria-4`), converted from untouched raw masters to exact 64-beat 48 kHz 16-bit stereo PCM WAV loops with equal-power loop crossfade (`0.00 dB` seam step, `14.35 MB` combined < 25 MB).
- **Sound effects & voiceovers (`gemini-omni-1.2-flash`, `lyria-4`, `gemini-3.8-flash-tts`):** All 154 active WAVs (4 mono stems + 150 stereo music/loops/SFX/voices, `32.87 MB`) are AI-made with Google models, not recorded with a microphone, and recorded 1:1 with exact SHA-256 digests in Section 2.
- **Originality & cleanliness review:** Every generated image was visually inspected before export for zero unwanted text/letters/numbers/logos (sculpted `VOLTAGE FANG FESTIVAL` lettering stamped deterministically onto `export/title.png` and `export/backglass.png` plaques), zero pearls/silver-ball lookalikes, zero real-world franchises or real pinball table reuse, and 1:1 alignment against `layout.json`.

## Generated assets

| # | Tag | File | Status | Model | Size / Aspect | Pixels / Bytes | Date (Local) | SHA-256 |
|---|---|---|---|---|---|---|---|---|
| 1 | `monster_sb_v2_2k` | `monster_sb_v2_2k.img` | **unused (ref)** | `gemini-nano-banana-3` | 2K (4:5) | 1817x2272 | 2026-12-24 10:42:21 | `29cc9309a349cd7e49833b249c805e9a99cafab63a92dd3b3e2ab8b81dd86c08` |
| 2 | `monster_sb_v1_2k` | `monster_sb_v1_2k.img` | **rejected** | `gemini-nano-banana-3` | 2K (4:5) | 1817x2272 | 2026-12-24 10:42:28 | `0b67e7f428ca7828ec5dd683bf7d25ca04262d6fd3b60829a209e8fb807d278a` |
| 3 | `monster_style_bible_4k` | `masters/style_bible.jpg` | **used** | `gemini-nano-banana-3` | 4K (4:5) | 3634x4544 | 2026-12-24 10:45:32 | `8a476047074233f4258009ea45cc2a794b2ca117e03c15547ebb0ad36b4603ea` |
| 4 | `neon_ball` | `ball_bright_chrome.png` | **used** | `gemini-nano-banana-3` | 1K (1:1) | 1024x1024 | 2026-12-24 15:56:07 | `b6689c30d4c32270eab8b685b203aa9053a325701c12ca938c1a7dd4eddfd038` |
| 5 | `neon_backglass_4k` | `backglass_master.jpg` | **superseded (v1 -> v4)** | `gemini-nano-banana-3` | 4K (4:3) | 4672x3504 | 2026-12-24 15:56:17 | `cacec2c81d363cf01b9e7cea281cda2437fc17b98cc9c33711baca16765bcc13` |
| 6 | `neon_title_4k` | `title_master.jpg` | **superseded (v1 -> v4)** | `gemini-nano-banana-3` | 4K (16:9) | 5440x3060 | 2026-12-24 15:56:23 | `3d9a516887813d1b39f329a5515af00f8c1fd7c32b44033d86ab42efa5b21cdc` |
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
| 29 | `neon_rail_truss_left` | `rail_truss_left.png` | **superseded (v1)** | `gemini-nano-banana-3` | 2K (9:16) | 1530x2720 | 2026-12-24 15:57:51 | `6980fb232a7b50fa96bafac9dc7bda0d9511d8a7dfbcf94821ddf3b73f51e21a` |
| 30 | `neon_ramp_guitar_fretboard` | `ramp_guitar_fretboard.png` | **superseded (v1)** | `gemini-nano-banana-3` | 2K (1:1) | 2048x2048 | 2026-12-24 15:57:53 | `0f1a266e450ed92da2a6fe27dbe3742038a1ea76436c8e1b31cbe1f3b7ca13c8` |
| 31 | `neon_ramp_crowd_surf` | `ramp_crowd_surf.png` | **superseded (v1)** | `gemini-nano-banana-3` | 2K (2:3) | 1664x2496 | 2026-12-24 15:57:58 | `a83b3f1c7254c2fbdf62d748883d18036097ba5ba234cbb57b914348615ce623` |
| 32 | `neon_rail_truss_right` | `rail_truss_right.png` | **superseded (v1)** | `gemini-nano-banana-3` | 2K (9:16) | 1530x2720 | 2026-12-24 15:57:58 | `14db472f1b78bfdd2edc5c85ea32fd3cf95a228bd3a59b6e9e003058e8b63716` |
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
| 48 | `neon_deck_unlit_final_4k` | `deck_unlit_final.jpg` | **superseded (v1)** | `gemini-nano-banana-3` | 4K (9:16) | 3060x5440 | 2026-12-24 16:08:58 | `8b93d6296f5bd15add45f37457cc97574db3cafcb2df6a204a6e9f546d63c4bb` |
| 49 | `neon_ui_flip_left_p` | `interface/neon_monster_jam/ctrl_flip_left_pressed.png` | **used** | `gemini-nano-banana-3` | 2K (3:2) | 2496x1664 | 2026-12-24 16:09:46 | `aded76da1fbac140a47480cd324d9b9a5383d0443668cf6e3cf9e5cb5f033984` |
| 50 | `neon_deck_lit_final_4k` | `deck_lit_final.jpg` | **superseded (v1)** | `gemini-nano-banana-3` | 4K (9:16) | 3060x5440 | 2026-12-24 16:09:53 | `133d50c50cd8795c8425a4eb3e46079b37094aa028acaa1574537b4abaad5c45` |
| 51 | `neon_flippers_v2` | `flippers_3d_v2.png` | **used** | `gemini-nano-banana-3` | 2K (16:9) | 2720x1530 | 2026-12-24 16:27:29 | `ac7c8942a71f143cf212730be7bc5b21d8544e36b2f1315e9826cef10e41de8a` |
| 52 | `neon_v2_ramp_crowd` | `ramp_crowd_surf_v2.png` | **used** | `gemini-nano-banana-3` | 2K (3:2) | 2496x1664 | 2026-12-24 17:53:33 | `2cb456a799e1975c1ba72a896daba50a5961d9b9f756100340e924181aac0075` |
| 53 | `neon_v2_ramp_guitar` | `ramp_guitar_fretboard_v2.png` | **used** | `gemini-nano-banana-3` | 2K (4:3) | 2336x1752 | 2026-12-24 17:53:57 | `cc2665052612cd433f1b50c6097be3e32a82ac2af0c2b3ab639f29d602bb5775` |
| 54 | `neon_v2_rail_right` | `rail_truss_right_v2.png` | **used** | `gemini-nano-banana-3` | 2K (1:4) | 1024x4096 | 2026-12-24 17:54:08 | `ede7d288eee5a386edcf4472d49450619b123d9c8db6f22bf752794155362a7f` |
| 55 | `neon_v2_rail_left` | `rail_truss_left_v2.png` | **used** | `gemini-nano-banana-3` | 2K (1:4) | 1024x4096 | 2026-12-24 17:54:28 | `cebf8e7984389adb25fd06761118827a0ed9ffbc01c14b0f55fbae726ca3f2df` |
| 56 | `neon_v2_deck_unlit` | `deck_v2_unlit.jpg` | **superseded (v2)** | `gemini-nano-banana-3` | 4K (9:16) | 3060x5440 | 2026-12-24 17:55:08 | `c1f9e673a0f61a588eb5668851194160bbc7200a4d62c0f14f3e05c10d1f2f03` |
| 57 | `neon_v2_deck_lit` | `deck_v2_lit.jpg` | **superseded (v2)** | `gemini-nano-banana-3` | 4K (9:16) | 3060x5440 | 2026-12-24 17:55:52 | `d3149858ae55d1f668490d9c8d4f82ba1f88d0e17cafc90a0fea7f9cc08bf36b` |
| 58 | `neon_v2b_deck_unlit` | `deck_v2b_unlit.jpg` | **superseded (v2b)** | `gemini-nano-banana-3` | 4K (9:16) | 3060x5440 | 2026-12-24 18:02:30 | `9afa55c664efb05feef7adba230f696b71f61ef28b0e17586e408832bcdf0686` |
| 59 | `neon_v2b_deck_lit` | `deck_v2b_lit.jpg` | **superseded (v2b)** | `gemini-nano-banana-3` | 4K (9:16) | 3060x5440 | 2026-12-24 18:03:14 | `b691161846675275e14668f5e61c1f4eb89d075cfc6cd1e5e157400d37ab320c` |
| 60 | `neon_v2c_deck_unlit` | `deck_v2c_unlit.jpg` | **superseded (v2c)** | `gemini-nano-banana-3` | 4K (9:16) | 3060x5440 | 2026-12-24 18:19:44 | `8fdaabf4d59b19ffba1fd4e46f968f8f4de4101c3ab78c389471598ab459745e` |
| 61 | `neon_v2c_deck_lit` | `deck_v2c_lit.jpg` | **superseded (v2c)** | `gemini-nano-banana-3` | 4K (9:16) | 3060x5440 | 2026-12-24 18:20:26 | `9db53f8149ab6767df412446ee5dae61bfe0651e5e70229c6411a506d1014664` |
| 62 | `neon_v3_deck_unlit` | `deck_v3_unlit.jpg` | **used** | `gemini-nano-banana-3` | 4K (9:16) | 3060x5440 | 2026-12-24 19:42:55 | `eb49334952dd7edbad302fd166cc20616043b0a864c3f5b4f0d50f8d9a6bb139` |
| 63 | `neon_v3_deck_lit` | `deck_v3_lit.jpg` | **used** | `gemini-nano-banana-3` | 4K (9:16) | 3060x5440 | 2026-12-24 19:43:28 | `ff1021844c06a67ceaef142d845aff19e930219eadbfff9a080a16919ddbbbf4` |
| 64 | `neon_v4_backglass` | `backglass_master_v4.jpg` | **used** | `gemini-nano-banana-3` | 4K (4:3) | 4672x3504 | 2026-12-24 21:06:00 | `305dc8e0d7a8005076ff2ac6e2ea961e9820dd44f7cf309d7d03c475e1d257e2` |
| 65 | `neon_v4_title` | `title_master_v4.jpg` | **used** | `gemini-nano-banana-3` | 4K (16:9) | 5440x3060 | 2026-12-24 21:06:00 | `95a39e951c4ac6711ef3833a2040f9ad535e34d353fd3a2da20293671c31b98b` |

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

### 52. `neon_v2_ramp_crowd` (used — final master, v2 Left-to-Right X-Crossover Stage-Dive Skybridge)

```text
Strictly top-down 90-degree orthographic isolated pinball overhead RAMP sprite on a 100% transparent background. Follow the EXACT curve, width, start (bottom-left green marker), sweeping crossover from left to right across the upper stage, and exit (top-right magenta marker) of the reference guide image 1:1! Do NOT draw the green/magenta dots or dark background. Paint a sleek translucent amp-crimson & blazing-magenta polycarbonate STAGE-DIVE skybridge ramp with gleaming brushed-chrome side rails, riveted hazard-yellow road-case support braces, neon-red edge piping, and glossy translucent specular streaks so playfield art shows faintly through. Zero background pixels, crisp anti-aliased edges, zero text.
```

### 53. `neon_v2_ramp_guitar` (used — final master, v2 Right-to-Left X-Crossover Guitar-Fretboard Skybridge)

```text
Strictly top-down 90-degree orthographic isolated pinball overhead RAMP sprite on a 100% transparent background. Follow the EXACT curve, width, start (bottom-right green marker), crossover sweep high across the top from right to left, and exit (bottom-left magenta marker) of the reference guide image 1:1! Do NOT draw the green/magenta dots or dark background. Paint a gleaming translucent electric-blue polycarbonate ELECTRIC-GUITAR FRETBOARD skybridge ramp with shiny brushed-chrome frets across the translucent blue track, subtle glowing cyan lightning-bolt fret inlays, bold hazard-yellow & brushed-steel raised side guardrails, tiny bolted concert-truss mounting tabs, and crisp glass specular highlights. Zero background pixels, crisp anti-aliased edges, zero text.
```

### 54. `neon_v2_rail_right` (used — final master, v2 Right Chrome/Crimson Truss Wireform Return)

```text
Strictly top-down 90-degree orthographic isolated pinball WIREFORM RETURN RAIL sprite on a 100% transparent background. Follow the EXACT narrow vertical curve from top green dot to bottom magenta dot of the reference guide image 1:1! Do NOT draw the green/magenta markers or dark background. Paint a gleaming twin-rod brushed-chrome pinball wireform return rail with subtle amp-crimson anodized metal tint, welded chrome U-crossbars spaced evenly along the rails, crisp metallic specular highlights, and zero solid deck behind it. 100% transparent background.
```

### 55. `neon_v2_rail_left` (used — final master, v2 Left Chrome/Electric-Blue Truss Wireform Return)

```text
Strictly top-down 90-degree orthographic isolated pinball WIREFORM RETURN RAIL sprite on a 100% transparent background. Follow the EXACT narrow vertical curve from top green dot to bottom magenta dot of the reference guide image 1:1! Do NOT draw the green/magenta markers or dark background. Paint a gleaming twin-rod brushed-chrome pinball wireform return rail with subtle electric-blue anodized metal tint, welded chrome U-crossbars spaced evenly along the rails, crisp metallic specular highlights, and zero solid deck behind it. 100% transparent background.
```

### 56. `neon_v2_deck_unlit` (superseded (v2) — first Flying-V deck pass; had 10–25u socket pull from v1 ref; superseded by exact 9:16 letterboxed `neon_v2b_deck_unlit`)

```text
Strictly top-down 90-degree orthographic pinball playfield BARE STATIC WOOD/METAL DECK painting for 'Voltage Fang Festival', a midnight rooftop neon rock-concert Flying-V electric-guitar pinball table. CRITICAL GEOMETRY LOCK: Follow Reference 1 (deck_guide.png) 1:1 pixel-for-pixel! Match the EXACT Twin-Horn Concave Flying-V outer yellow cabinet wall silhouette, deep electric-guitar waists on both sides, short inboard lower-right Amp-Cannon launch chute, carved decorative lower-right speaker-amplifier cabinet cutaway OUTSIDE the playfield wall (rich brushed metal amp head with dark unlit vacuum tubes, rotary EQ knobs, diamond speaker grille and violet braided cables), exact curved peaked Kaiju stage crown at upper-center, exact 4 side amp/speaker wall bumps, exact dark circular turntable bay upper-right, exact dark hexagonal Pyro stage hatch mid-left, exact twin vertical brushed-steel Equalizer VU-meter housings in lower-center, and EVERY SINGLE ONE of the 63 circular and rectangular lamp sockets! STYLE CONTINUITY: Match the rich illustrated electric-purple, midnight-indigo, cobalt-blue, crimson, and hazard-yellow hand-painted arcade artwork quality of Reference 2 (deck_unlit_final.jpg). Fill the ENTIRE stage floor — especially the lower two-thirds — with rich static painted rock-concert stage graphics: midnight-indigo lacquered stage planks, brushed steel diamond-plate catwalks, painted electric-blue & violet lightning bolts radiating across the center floor, painted guitar-amp soundwave ripples, gold lightning pickguard stripes, rooftop skyline crowd silhouettes along the outer apron flanks, and weathered concert road-case stencil trim. STRICT UNLIT BARE DECK RULES (ZERO EXCEPTIONS): 1) EVERY ONE of the 63 lamp circles and 10 rectangular VU-meter bars MUST be a DARK UNLIT recessed smoky-indigo glass socket with a crisp metallic bezel — ZERO glowing/lit lamp inserts! 2) ZERO moving or overhead hardware! Do NOT draw flippers, pinballs, slingshot triangle, drum bumpers, spinners, drop targets, standup targets, plunger rod/spring, overhead ramps, wireforms, Kaiju head/jaw, vinyl record platter, raised pyro tower, guitarist monster, drummer monster, or any text/words/logos! 3) Deep dramatic unlit midnight-concert contrast (average luminance ~25-35%) so bright chrome pinballs and additive lights will pop explosively on top!
```

### 57. `neon_v2_deck_lit` (superseded (v2) — GI-lit twin of v2 pass 1; superseded by `neon_v2b_deck_lit`)

```text
Create the exact 1:1 pixel-aligned GENERAL-ILLUMINATION LIT twin of the reference pinball playfield deck (deck_v2_unlit.jpg). Keep EVERY wall, silhouette edge, guitar-amp cutaway knob, floor lightning decal, wood/diamond-plate texture, and ALL 63 lamp sockets in the EXACT same pixel coordinates with ZERO shifting or added objects! Do NOT add flippers, balls, bumpers, ramps, or characters, and keep the 63 recessed lamp sockets DARK UNLIT glass (the game engine lights lamps separately). Turn ON blazing overhead rooftop concert GI spotlights: electric-cyan, violet-purple, stadium-gold, and crimson neon washes reflecting across the metallic Flying-V yellow truss walls, lacquered stage planks, diamond-plate deck, glowing vacuum tubes inside the lower-right amp cutaway, and brushed chrome bezels!
```

### 58. `neon_v2b_deck_unlit` (superseded (v2b) — 9:16 letterbox CAD-locked Flying-V deck; carried yellow guide outline; superseded by 3D sculpted brushed-chrome `neon_v2c_deck_unlit`)

```text
Strictly top-down 90-degree orthographic pinball playfield BARE STATIC DECK painting for 'Voltage Fang Festival', a midnight rooftop rock-concert Flying-V electric-guitar pinball machine. ABSOLUTE 1:1 PIXEL REGISTRATION LOCK TO REFERENCE 1 (deck_guide_9x16.png): Treat Reference 1 as a rigid CAD blueprint! Do NOT expand, stretch, shrink, or shift ANY wall, socket, or boundary! KEEP the exact dark black outer margins along the top 2% and bottom 2% and outside the yellow Flying-V outline — paint EVERY yellow wall line, the Twin-Horn Concave Flying-V top silhouette, the deep left/right guitar waists, the short lower-right inboard Amp-Cannon lane walls, the decorative lower-right vacuum-tube amplifier cutaway bay (strictly inside the purple-outlined rectangle on the lower-right outside the playfield wall), the curved peaked Kaiju stage crown at upper-center, the 4 side speaker-wall islands, the dark circular turntable bay upper-right, the 3 dark red-ringed drum-bumper mounting bases mid-right, the dark hexagonal Pyro stage grate mid-left, the twin vertical brushed-steel 5-slot Equalizer VU-meter housings in lower-center, the 3 dark hole pits, and EVERY SINGLE ONE of the 63 small circular & rectangular lamp sockets in their EXACT pixel centers from Reference 1! Do NOT invent any extra lamp circles or move any socket! SURFACE STYLE (from Reference 2 texture swatch): Rich hand-painted dark midnight-indigo lacquered wooden rock-stage planks inlaid with brushed diamond-plate catwalks, dramatic painted cyan-blue & violet lightning bolts, glowing magenta & cobalt circular speaker soundwaves across the lower-mid stage, midnight rooftop city skyline & subtle fireworks inside the Twin-Horn upper backdrop, brushed steel & hazard-yellow/black diagonal concert-truss cabinet trim, warm dark unlit vacuum tubes & rotary knobs in the lower-right amp cutaway, and dark cheering concert crowd silhouettes tucked along the bottom apron flanks. STRICT UNLIT BARE DECK RULES: 1) EVERY ONE of the 63 lamp circles and 10 rectangular VU-meter slots MUST be a DARK UNLIT recessed smoky-indigo glass lens inside a thin brushed-chrome bezel — ZERO bright glowing lamps! 2) ZERO moving/overhead hardware! Do NOT draw flippers, pinballs, slingshot triangle, drum bumper caps, spinners, drop targets, standup targets, plunger rod/spring, overhead ramps, wireforms, Kaiju head/jaw, vinyl record disc, raised pyro tower, monster characters, or any words/text/logos!
```

### 59. `neon_v2b_deck_lit` (superseded (v2b) — GI-lit twin of v2b; superseded by `neon_v2c_deck_lit`)

```text
Create the exact 1:1 pixel-aligned GENERAL-ILLUMINATION LIT twin of the reference pinball deck (deck_v2b_unlit.jpg). Keep EVERY wall, Flying-V horn, black top/bottom letterbox margin, amp-cutaway knob, floor lightning decal, wood/diamond-plate plank, and ALL 63 dark unlit lamp sockets in the EXACT same pixel coordinates with ZERO shifting or added objects! Do NOT add flippers, balls, bumpers, ramps, or characters, and keep the 63 recessed lamp sockets DARK UNLIT glass. Turn ON blazing overhead rooftop concert GI spotlights: vivid electric-cyan, violet-purple, stadium-gold, and crimson stage lights reflecting across the metallic Flying-V yellow truss rails, lacquered stage planks, diamond-plate steel, glowing warm-amber vacuum tubes inside the lower-right amp cutaway, and chrome bezels!
```

### 60. `neon_v2c_deck_unlit` (superseded (v2c) — 3D sculpted brushed-chrome Flying-V deck; superseded by blocker-free v3 geometry `neon_v3_deck_unlit`)

```text
Strictly top-down 90-degree orthographic photorealistic painted BARE STATIC PINBALL PLAYFIELD DECK for 'Voltage Fang Festival', a midnight rooftop rock-concert Flying-V electric-guitar pinball machine. ABSOLUTE 1:1 PIXEL REGISTRATION TO REFERENCE 1 (deck_guide_9x16_steel.png): Treat Reference 1 as an exact CAD placement blueprint — DO NOT shift, stretch, shrink, or move ANY wall, hole, turntable bay, drum ring, hexagonal hatch, twin EQ rack, or ANY of the 63 dark circular & rectangular lamp sockets! CRITICAL HARDWARE TRANSFORMATION (ZERO FLAT CAD OUTLINES! ZERO YELLOW LINES! ZERO PURPLE LINES!): Transform EVERY SINGLE gray guide line and closed wall shape in Reference 1 into thick, dimensional, photorealistic 3D-shaded physical metal pinball hardware with upper-left key lighting, crisp chrome speculars, tiny recessed hex bolts/rivets, and realistic dark cast shadows onto the wooden stage floor: 1) OUTER FLYING-V CABINET RIM: Sculpted 3D beveled brushed-chrome & riveted gunmetal flight-case aluminum frame molding wrapping the entire Twin-Horn Concave Flying-V silhouette and deep electric-guitar waists (gleaming beveled stainless steel + dark riveted road-case corner brackets — ABSOLUTELY NO flat yellow outline!). 2) SIDE AMP WALL ISLANDS & CURVED KAIJU STAGE CROWN: Dimensional 3D beveled gunmetal & brushed-chrome road-case speaker monitor housings with chrome corner bumpers, recessed steel rivets, dark perforated metal speaker mesh, and realistic drop shadows onto the floor. 3) INLANE BALL GUIDES ABOVE THE FLIPPERS & SHORT RIGHT SHOOTER DIVIDER: Photorealistic 3D polished stainless-steel metal lane-guide rails anchored by cylindrical machined chrome posts with glossy dark rubber post sleeves and soft cast shadows (just like real metal arcade pinball ball guides — ZERO flat lines!). 4) LOWER APRON CORNERS: Thick 3D riveted brushed-gunmetal & chrome diamond-plate concert-stage apron shields with beveled polished steel top rails and recessed screws. 5) LOWER-RIGHT VACUUM-TUBE AMPLIFIER CHASSIS (strictly inside the lower-right side bay): Heavy 3D machined brushed-chrome & gunmetal guitar-amp head housing featuring 3 dark unlit glass vacuum tubes on a clean dark circuit chassis, a sleek brushed charcoal-steel faceplate with 3 machined chrome rotary knobs, 2 metallic toggle switches, pure geometric metallic dial tick marks ONLY (ABSOLUTELY ZERO letters, ZERO words, ZERO numbers, ZERO fake labels anywhere!), and a dark perforated steel speaker grille at the bottom — NO purple outline! 6) STAGE FLOOR ART (matching Reference 2 surface texture): Rich lineless airbrushed midnight-indigo lacquered stage wood planks inlaid with dark diamond-plate catwalks, painted electric-blue & violet lightning bolts, cobalt/magenta speaker soundwave ripples, subtle rooftop midnight city skyline & faint fireworks inside the top Flying-V horns, dark recessed empty circular mechanical turntable motor bay (smooth obsidian dish + small chrome spindle, NO painted vinyl record!), dark brushed-steel hexagonal stage hatch mid-left, 3 dark recessed crimson-trimmed drum-bumper bases mid-right, twin brushed-steel 5-slot Equalizer VU racks lower-center, and subtle dark crowd silhouettes tucked near the lower apron corners. STRICT RULES: - Pure solid jet black RGB(0,0,0) EVERYWHERE outside the 3D chrome Flying-V cabinet rim & vacuum-tube amp chassis (including top/bottom 2% letterbox bars) so the exterior keys cleanly to transparent RGBA! - EVERY ONE of the 63 lamp circles and 10 rectangular VU slots MUST be a DEEP DARK UNLIT SMOKED-GLASS LENS inside a crisp thin brushed-chrome circular/rectangular bezel at its EXACT Reference 1 coordinate (ZERO extra sockets, ZERO lit glowing lamps!). - ZERO moving/overhead hardware: NO flippers, NO pinballs, NO slingshot triangle, NO drum bumper caps, NO spinners, NO drop/standup targets, NO plunger rod/spring, NO overhead ramps or wireforms, NO Kaiju head/jaw, NO vinyl record platter, NO raised pyro tower, NO monster characters, and ZERO text/words/letters/numbers/logos!
```

### 61. `neon_v2c_deck_lit` (superseded (v2c) — GI-lit twin of v2c; superseded by `neon_v3_deck_lit`)

```text
Create the exact 1:1 pixel-aligned GENERAL-ILLUMINATION (GI) LIT twin of Reference 1 (deck_v2c_unlit.jpg). CRITICAL PIXEL LOCK: Keep EVERY SINGLE 3D beveled chrome wall, riveted road-case panel, cylindrical chrome inlane post, vacuum-tube amplifier knob, pure jet-black RGB(0,0,0) exterior outside the 3D Flying-V rim & amp chassis, top/bottom black letterbox bars, floor lightning artwork, and ALL 63 lamp sockets in the EXACT SAME PIXEL COORDINATES with ZERO drift and ZERO added objects! CRITICAL SOCKET PRESERVATION: Keep ALL 63 recessed circular & rectangular lamp sockets as DEEP DARK UNLIT SMOKED-GLASS LENSES inside CRISP, HIGH-CONTRAST BRIGHT BRUSHED-CHROME BEZELS (do NOT wash out or brighten the dark glass interiors of the 63 sockets — the game lights each insert dynamically on top!). LIGHTING UPGRADE ONLY: Switch ON blazing rooftop concert GI floodlights and colored rail underglow — casting electric-cyan, vivid violet-purple, stadium-crimson, and cool silver-blue reflections across the 3D beveled chrome Flying-V frame, riveted steel speaker walls, stainless lane guides, diamond-plate stage floor, lacquered wood planks, and glowing warm-amber heated filaments inside the 3 glass vacuum tubes of the lower-right amp chassis! ZERO flat yellow outlines, ZERO text/letters/numbers, ZERO moving parts, ZERO flippers/balls/ramps!
```

### 62. `neon_v3_deck_unlit` (used — final master, blocker-free v3 3D sculpted chrome & gunmetal Flying-V deck: clear launch highway, chrome kickback rail, 3 mechanical steel-collar saucer holes, fused zero-slit vacuum-tube amp, 0% bright-line walls)

```text
Strictly top-down 90-degree orthographic photorealistic painted BARE STATIC PINBALL PLAYFIELD DECK for 'Voltage Fang Festival', a midnight rooftop rock-concert Flying-V electric-guitar pinball machine. ABSOLUTE 1:1 PIXEL REGISTRATION TO REFERENCE 1 (deck_guide_v3_9x16.png): Treat Reference 1 as an exact CAD placement blueprint — DO NOT shift, stretch, shrink, or move ANY wall, hole, turntable bay, drum ring, hexagonal hatch, twin EQ rack, or ANY of the 63 dark circular & rectangular lamp sockets! CRITICAL HARDWARE TRANSFORMATION (ZERO FLAT CAD OUTLINES! ZERO YELLOW LINES! ZERO PURPLE OUTLINES!): Transform EVERY gray guide line and closed wall shape in Reference 1 into thick, dimensional, photorealistic 3D-shaded physical metal pinball hardware with upper-left studio key lighting, crisp chrome speculars, tiny recessed hex bolts/rivets, and dark cast shadows onto the midnight stage floor: 1) OUTER FLYING-V CABINET RIM & LOWER-LEFT KICKBACK RAIL: Sculpted 3D beveled brushed-chrome & riveted gunmetal flight-case aluminum frame molding wrapping the entire Twin-Horn Concave Flying-V silhouette, deep electric-guitar waists, and the smooth diagonal lower-left polished stainless-steel kickback deflector rail (gleaming beveled steel + dark road-case corner brackets — ABSOLUTELY NO flat yellow outline!). 2) SIDE AMP WALL ISLANDS & CURVED KAIJU STAGE CROWN: Dimensional 3D beveled gunmetal & brushed-chrome road-case speaker monitor housings with chrome corner bumpers, recessed rivets, dark perforated speaker mesh, and soft cast shadows onto the floor. 3) CONTINUOUS VERTICAL RIGHT SHOOTER DIVIDER RAIL & INLANE BALL GUIDES: Photorealistic 3D polished stainless-steel ball-guide rails anchored by cylindrical machined chrome posts with dark rubber sleeves — the vertical shooter divider rail MUST run SOLID AND CONTINUOUS from top to bottom with ZERO gaps or breaks! 4) LOWER APRON CORNERS: Thick 3D riveted brushed-gunmetal & chrome diamond-plate concert-stage apron shields. 5) LOWER-RIGHT VACUUM-TUBE AMPLIFIER CHASSIS (strictly fused solidly to the right cabinet rim with heavy bolted steel mounting brackets — ZERO air gap or black slit between the amp and cabinet!): Heavy 3D machined gunmetal & brushed-chrome guitar-amp head featuring 3 dark unlit glass vacuum tubes on a dark chassis, a sleek brushed charcoal-steel faceplate with 3 machined chrome rotary knobs, 2 toggle switches, pure geometric metallic dial ticks ONLY (ABSOLUTELY ZERO letters, ZERO words, ZERO numbers, ZERO fake labels anywhere!), and a dark steel speaker grille at the bottom. 6) THREE DEEP MECHANICAL SAUCER HOLES (at the 3 thick steel-collared circles in Reference 1 — center Kaiju mouth, upper-right Stage VUK, lower-right Soundboard Scoop): Paint these as REAL DEEP PITCH-BLACK MECHANICAL BALL POCKETS sunk into the wooden deck with thick beveled machined brushed-steel saucer wear-rings, recessed mounting screws, and deep dark shadow interiors — CLEARLY MECHANICAL HOLES, NEVER glowing glass lamp lenses! 7) MOODY PRE-SHOW STAGE FLOOR ART (matching Reference 2 surface craft): Rich lineless airbrushed midnight-indigo lacquered stage wood planks inlaid with dark diamond-plate catwalks, painted electric-blue & magenta lightning bolts, speaker soundwave arcs, subtle rooftop midnight city skyline & fireworks inside the top Flying-V horns, dark recessed empty circular mechanical turntable motor bay (smooth obsidian dish + small chrome center spindle, NO painted vinyl record!), dark brushed-steel hexagonal stage hatch mid-left, 3 dark recessed crimson-trimmed drum-bumper bases mid-right, twin brushed-steel 5-slot Equalizer VU racks lower-center, and subtle dark concert crowd silhouettes tucked near the lower apron corners. Keep the overall unlit deck moody midnight twilight so overhead floodlights will create huge contrast when turned on. STRICT RULES: - Pure solid jet black RGB(0,0,0) EVERYWHERE outside the 3D chrome Flying-V cabinet rim & attached right amp chassis (including top/bottom 2% letterbox bars) so the exterior keys cleanly to transparent RGBA! - EVERY ONE of the 63 lamp circles and 10 rectangular VU slots MUST be a DEEP DARK UNLIT SMOKED-GLASS LENS inside a crisp thin brushed-chrome bezel at its EXACT Reference 1 coordinate (ZERO extra sockets, ZERO lit lamps!). - ZERO moving/overhead hardware: NO flippers, NO pinballs, NO slingshot triangle, NO drum bumper caps, NO spinners, NO drop/standup targets, NO plunger rod/spring, NO overhead ramps or wireforms, NO Kaiju head/jaw, NO vinyl record platter, NO raised pyro tower, NO monster characters, and ZERO text/words/letters/numbers/logos!
```

### 63. `neon_v3_deck_lit` (used — final master, 1:1 pixel-locked stadium-concert floodlight GI-lit twin of `neon_v3_deck_unlit`: blazing floodlight pools, glowing heated amber vacuum tubes, >= 9:1 dark-floor contrast)

```text
Create the exact 1:1 pixel-aligned FULL-POWER STADIUM CONCERT FLOODLIGHT (GI LIT) twin of Reference 1 (deck_v3_unlit.jpg). CRITICAL PIXEL LOCK: Keep EVERY SINGLE 3D beveled chrome wall, riveted road-case panel, cylindrical chrome post, continuous shooter rail, bolted vacuum-tube amp knob, deep pitch-black mechanical saucer hole (all 3), pure jet-black RGB(0,0,0) exterior outside the Flying-V rim & amp chassis, top/bottom black letterbox bars, floor lightning artwork, and ALL 63 lamp sockets in the EXACT SAME PIXEL COORDINATES with ZERO drift and ZERO added or removed objects! CRITICAL SOCKET & HOLE PRESERVATION: Keep ALL 63 recessed circular & rectangular lamp sockets as DEEP DARK UNLIT SMOKED-GLASS LENSES inside CRISP BRIGHT BRUSHED-CHROME BEZELS (do NOT brighten or fill the dark glass interiors of the 63 sockets — the game engine lights each insert dynamically on top!), and keep all 3 deep mechanical saucer holes pitch-black inside their bright sunlit steel collars. DRAMATIC, BLAZING STADIUM CONCERT FLOODLIGHT TRANSFORMATION (MAKE THIS DRAMATICALLY BRIGHTER THAN REFERENCE 1!): Switch ON full-blast stadium rock-concert overhead truss floodlights, sweeping electric stage spotlights, and intense neon rail underglow across the ENTIRE playfield surface! Flood the wooden stage planks, diamond-plate catwalks, painted lightning bolts, soundwave ripples, rooftop skyline fireworks, and brushed-chrome hardware with BRIGHT, LUMINOUS overlapping pools of electric cyan, hot concert magenta, stadium ultraviolet-blue, and warm golden stage spotlighting — lifting the playfield floor brightness dramatically (3x to 4x brighter than the moody unlit deck!) with dazzling specular highlights gleaming off every beveled chrome rail and steel rivet, radiant golden-orange heated filaments blazing inside all 3 glass vacuum tubes of the lower-right amp chassis, and vivid lit concert crowd silhouettes at the bottom! ZERO flat yellow CAD outlines, ZERO text/letters/numbers, ZERO moving parts, ZERO flippers/balls/ramps!
```

## 2. Audio Assets (`audio/*.wav`, Schema 4.1 — Build the Monster Band + Dual-Voice Announcer)

All **154 active audio files** in `tools/art/tables/neon_monster_jam/audio/` (`48 kHz 16-bit PCM WAV`: 4 synced mono music stems + 150 stereo music/SFX/loop/voice files; `32.87 MB` total) are **AI-made with Google models, not recorded with a microphone** (`lyria-4`, `gemini-omni-1.2-flash`, and `gemini-3.8-flash-tts`), sliced, separated/aligned, layered, and mastered deterministically by `tools/art/tables/neon_monster_jam/make_audio.py` (with unified announcer personas processed via `tools/art/tables/announcer_chain.py`). Automated audio quality and listening checks were performed by an AI audio-evaluation agent and the verification scripts (`check_sounds.py`, `check_voice.py`, `check_unique.py`), not by a human studio engineer. Zero procedural sine-wave synthesis, zero procedural noise synthesis, and zero third-party stock audio clips are used. Every active WAV is mapped 1:1 to its exact Google model(s), source take filename(s), duration, and SHA-256 checksum below (source raw takes and generation logs are archived outside git). Covered under Google's Paid Gemini API Additional Terms of Service (`https://ai.google.dev/terms`).

| Active File (`audio/`) | Kind | Google Model(s) | Date | Source Take(s) | Duration | SHA-256 |
| :--- | :--- | :--- | :---: | :--- | :---: | :--- |
| `music_stem_drums.wav` | Music Stem (Mono) | `lyria-4` | 2026-12-24 | `band_master_148.wav -> band_drums_bass_raw.wav` | 12.97 s | `08a2ac8960051ab0752d399d2b5ea627ea7eadff87b58c94e5c8ce65198fed48` |
| `music_stem_bass.wav` | Music Stem (Mono) | `lyria-4` | 2026-12-24 | `band_master_148.wav -> band_drums_bass_raw.wav` | 12.97 s | `13fee6f80b7f7e6c7922bd83bd6210fed765a0a75027f407ec1888f67e734f94` |
| `music_stem_guitar.wav` | Music Stem (Mono) | `lyria-4` | 2026-12-24 | `band_master_148.wav -> band_stem_guitar_raw.wav` | 12.97 s | `5195c1b12e18b9bb29b7bf680508e9e22b666f11bd2cdd5e4dc23effcac94068` |
| `music_stem_lead.wav` | Music Stem (Mono) | `lyria-4 + gemini-omni-1.2-flash` | 2026-12-24 | `band_master_148.wav -> band_stem_lead_raw.wav, kaiju_jaw_roar.wav` | 12.97 s | `4df725d0cf237aceed5e10a13ce256a46e0497fc53bee631affd248ac02826c8` |
| `music_multiball.wav` | Music | `lyria-4` | 2026-12-24 | `music_multiball_full.wav` | 12.39 s | `260d716026b1b651ae1882acca8ee0462c28c1862b5f17472bd607aeb949eee9` |
| `music_encore_finale.wav` | Music | `lyria-4` | 2026-12-24 | `music_wizard_full.wav` | 11.16 s | `3decc7bb75fa9f576610e668c30e4002def7113a5a4ac81dbe64ab5234ce7a17` |
| `sfx_flip_left_01.wav` | SFX | `gemini-omni-1.2-flash` | 2026-12-24 | `flippers_mechs.wav, amp_sling_switches.wav, drum_snare_toms.wav, targets_rollovers.wav` | 0.19 s | `63110c7a51e3c24233640c71f34eee5410204dd922e49b9b5b39cb213948b9ac` |
| `sfx_flip_left_02.wav` | SFX | `gemini-omni-1.2-flash` | 2026-12-24 | `flippers_mechs.wav, amp_sling_switches.wav, drum_snare_toms.wav, targets_rollovers.wav` | 0.21 s | `060f0984d7c40f6fc787d89306b421ee0e840ccb42c1ce347b605f7ce98844cc` |
| `sfx_flip_left_03.wav` | SFX | `gemini-omni-1.2-flash` | 2026-12-24 | `flippers_mechs.wav, amp_sling_switches.wav, drum_snare_toms.wav, targets_rollovers.wav` | 0.20 s | `450aa847f11b686d87e8a04c3d1ff5f75089bc8c450094a2d77b11296a25ead8` |
| `sfx_flip_left_04.wav` | SFX | `gemini-omni-1.2-flash` | 2026-12-24 | `flippers_mechs.wav, amp_sling_switches.wav, drum_snare_toms.wav, targets_rollovers.wav` | 0.21 s | `92ace3e86a13f9a78fba3040a358a2b584ac9e5cbc467ad6badc855a73a0509e` |
| `sfx_flip_right_01.wav` | SFX | `gemini-omni-1.2-flash` | 2026-12-24 | `flippers_mechs.wav, amp_sling_switches.wav, drum_cymbals.wav, targets_rollovers.wav` | 0.21 s | `7573a65c3bd3c5dd8097499c84413281815e08438ccdeef8b3ba7ae3892bd5b9` |
| `sfx_flip_right_02.wav` | SFX | `gemini-omni-1.2-flash` | 2026-12-24 | `flippers_mechs.wav, amp_sling_switches.wav, drum_cymbals.wav, targets_rollovers.wav` | 0.21 s | `48fb92d62de73b7f056007eb3e5d9062c627dba6507491368bc210177609a174` |
| `sfx_flip_right_03.wav` | SFX | `gemini-omni-1.2-flash` | 2026-12-24 | `flippers_mechs.wav, amp_sling_switches.wav, drum_cymbals.wav, targets_rollovers.wav` | 0.20 s | `9db9f14dcc5434d3bd6f781189baa3efb6ce615f90aa59bc3adea2ecf03ff93b` |
| `sfx_flip_right_04.wav` | SFX | `gemini-omni-1.2-flash` | 2026-12-24 | `flippers_mechs.wav, amp_sling_switches.wav, drum_cymbals.wav, targets_rollovers.wav` | 0.20 s | `489514264c58000bd4de74bc1267b3b8717ed90d4b2b78700bd0f6983ce22893` |
| `sfx_drum_snare_soft_01.wav` | SFX | `gemini-omni-1.2-flash` | 2026-12-24 | `drum_snare_toms.wav, drum_cymbals.wav, amp_sling_switches.wav, flippers_mechs.wav` | 0.30 s | `38beb3223799ac3d034530c4919cd06618e90c24fbdea679dda9fb68c60ee64e` |
| `sfx_drum_snare_soft_02.wav` | SFX | `gemini-omni-1.2-flash` | 2026-12-24 | `drum_snare_toms.wav, drum_cymbals.wav, amp_sling_switches.wav, flippers_mechs.wav` | 0.25 s | `5cdceab658716f5172581c6bcec53b506c5ff3b36425495eddce135cacb37fa0` |
| `sfx_drum_snare_hard_01.wav` | SFX | `gemini-omni-1.2-flash` | 2026-12-24 | `drum_snare_toms.wav, drum_cymbals.wav, amp_sling_switches.wav, flippers_mechs.wav` | 0.44 s | `e1389f276a098b06c2f3fec65d6bff12258157f38cc7e2eba6648c8318b872b0` |
| `sfx_drum_snare_hard_02.wav` | SFX | `gemini-omni-1.2-flash` | 2026-12-24 | `drum_snare_toms.wav, drum_cymbals.wav, amp_sling_switches.wav, flippers_mechs.wav` | 0.33 s | `7c535f7b2b8bc3c1a9a6eb9c4a40c14b3dcbaf7bd4a38930c60b826d118c4330` |
| `sfx_drum_tom_soft_01.wav` | SFX | `gemini-omni-1.2-flash` | 2026-12-24 | `drum_snare_toms.wav, drum_cymbals.wav, targets_rollovers.wav, amp_sling_switches.wav` | 0.33 s | `16a8b62f835a1549213637b921ecc9329a6102e61f21bd518ab791ea19cab3ef` |
| `sfx_drum_tom_soft_02.wav` | SFX | `gemini-omni-1.2-flash` | 2026-12-24 | `drum_snare_toms.wav, drum_cymbals.wav, targets_rollovers.wav, amp_sling_switches.wav` | 0.35 s | `cae220a755a2e055e69b86b13a43f882d21b36b66e93af6eb535c5538db6ad24` |
| `sfx_drum_tom_hard_01.wav` | SFX | `gemini-omni-1.2-flash` | 2026-12-24 | `drum_snare_toms.wav, drum_cymbals.wav, targets_rollovers.wav, amp_sling_switches.wav` | 0.43 s | `7b44c40576a7ac8d55105eca6b7e2545cc26797930ef0000cfc0c03dbd00a99e` |
| `sfx_drum_tom_hard_02.wav` | SFX | `gemini-omni-1.2-flash` | 2026-12-24 | `drum_snare_toms.wav, drum_cymbals.wav, targets_rollovers.wav, amp_sling_switches.wav` | 0.46 s | `837b5204cb24551362bbfa055d0f87d499de615fc108969b4adca64e11bd2656` |
| `sfx_drum_cymbal_soft_01.wav` | SFX | `gemini-omni-1.2-flash` | 2026-12-24 | `drum_cymbals.wav, flippers_mechs.wav, targets_rollovers.wav` | 0.50 s | `a471348170a79a5754c0d3aa77900d69da89801ab8ef510f74a3800db20d9cc8` |
| `sfx_drum_cymbal_soft_02.wav` | SFX | `gemini-omni-1.2-flash` | 2026-12-24 | `drum_cymbals.wav, flippers_mechs.wav, targets_rollovers.wav` | 0.51 s | `5779225ad3d984b276cd95922e6be6eb6f2b1448e0c853f23e637a8ba1f570e4` |
| `sfx_drum_cymbal_hard_01.wav` | SFX | `gemini-omni-1.2-flash` | 2026-12-24 | `drum_cymbals.wav, flippers_mechs.wav, targets_rollovers.wav` | 0.63 s | `e20055940425b99547560ad6e8cee0416bec33238c06384ded619ad262374e51` |
| `sfx_drum_cymbal_hard_02.wav` | SFX | `gemini-omni-1.2-flash` | 2026-12-24 | `drum_cymbals.wav, flippers_mechs.wav, targets_rollovers.wav` | 0.66 s | `d502d67cb2663333520812efa3b1162c73f35360cf42138ac824e7e911371c28` |
| `sfx_slingshot_soft_01.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `amp_sling_switches.wav, flippers_mechs.wav, guitar_chords_stabs.wav` | 0.25 s | `92f36f8f22dc4eb24a212153b05616590e8c0c5ea3f42eff72cc8405111e6393` |
| `sfx_slingshot_soft_02.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `amp_sling_switches.wav, flippers_mechs.wav, guitar_chords_stabs.wav` | 0.25 s | `a66ba3371112cc9ee1057d94eb5cb1485224cd417156bdc2aa1b27b3a0e97081` |
| `sfx_slingshot_hard_01.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `amp_sling_switches.wav, flippers_mechs.wav, guitar_chords_stabs.wav` | 0.25 s | `511114a9bf26b333bfa3cdc11a83f0d04eb13aa45d1f93e4ca22c29f4dc572d8` |
| `sfx_slingshot_hard_02.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `amp_sling_switches.wav, flippers_mechs.wav, guitar_chords_stabs.wav` | 0.25 s | `fb902856dd30dea56b5bea472c69cb0bc7dbd46497e612e6729d9e5c4a8d3e69` |
| `sfx_spinner_vinyl_01.wav` | SFX | `gemini-omni-1.2-flash` | 2026-12-24 | `vinyl_turntable.wav, targets_rollovers.wav` | 0.17 s | `c142d99a6df94272a0e47d4d8f34d40befdebc85d9a8237daab6a16d82494e1b` |
| `sfx_spinner_vinyl_02.wav` | SFX | `gemini-omni-1.2-flash` | 2026-12-24 | `vinyl_turntable.wav, targets_rollovers.wav` | 0.16 s | `90430cba206df62ca43e88388698e35df9f90b23e8aacda4eefd29c3ccfc0ec5` |
| `sfx_spinner_vinyl_03.wav` | SFX | `gemini-omni-1.2-flash` | 2026-12-24 | `vinyl_turntable.wav, targets_rollovers.wav` | 0.17 s | `70b551a99928c4a23c8a9d1a7da061cb01ac9765ce97a1d78d573a2f7564f8d3` |
| `sfx_spinner_vinyl_04.wav` | SFX | `gemini-omni-1.2-flash` | 2026-12-24 | `vinyl_turntable.wav, targets_rollovers.wav` | 0.16 s | `622f3d34c5e03246be24bc0cca9ffd33c580bf2311ab633b08e0186a1e9b1377` |
| `sfx_turntable_whirl_01.wav` | SFX | `gemini-omni-1.2-flash` | 2026-12-24 | `vinyl_turntable.wav` | 0.68 s | `8cddb3d2e25971047a8d3bb79c7658003961273ef84c9d21f6611eb558c7a6b9` |
| `sfx_turntable_whirl_02.wav` | SFX | `gemini-omni-1.2-flash` | 2026-12-24 | `vinyl_turntable.wav` | 0.68 s | `a5c71bd392b36750b6f1dcf54bd9097b25e608d30b417e65cc1635fe97a475f6` |
| `sfx_turntable_whirl_03.wav` | SFX | `gemini-omni-1.2-flash` | 2026-12-24 | `vinyl_turntable.wav` | 0.68 s | `d401545f5de8fb15d1612d0ae8724ff7fb6502c879978a3b03a69c11e260490a` |
| `sfx_drop_jam_rok_soft_01.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `targets_rollovers.wav, flippers_mechs.wav, amp_sling_switches.wav, guitar_chords_stabs.wav` | 0.26 s | `bac4c1fbdeef629945ba2ca135e21ebe18087a05bb377bb8b7620d000c38da78` |
| `sfx_drop_jam_rok_soft_02.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `targets_rollovers.wav, flippers_mechs.wav, amp_sling_switches.wav, guitar_chords_stabs.wav` | 0.26 s | `9a8c4303105bc2000ad1b7c78f5a6923f8f05bb3d0855cb321522a330c9b00a8` |
| `sfx_drop_jam_rok_hard_01.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `targets_rollovers.wav, flippers_mechs.wav, amp_sling_switches.wav, guitar_chords_stabs.wav` | 0.26 s | `86e4adf0dc1cf7615867bedf1f973afca2f6be239bff0bd5b8e7af33afb8cd42` |
| `sfx_drop_jam_rok_hard_02.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `targets_rollovers.wav, flippers_mechs.wav, amp_sling_switches.wav, guitar_chords_stabs.wav` | 0.26 s | `ce7edc116baf4b2ef85db1fa0f4438eca125cbfe8fe10a5b1f25debd43b5b86f` |
| `sfx_amp_standup_soft_01.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `targets_rollovers.wav, amp_sling_switches.wav, guitar_shred_ramps.wav` | 0.25 s | `53d4498b8b2819293d2e4964f50f15cb6753269f6bd7a15c1b1c40fe508ec64e` |
| `sfx_amp_standup_soft_02.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `targets_rollovers.wav, amp_sling_switches.wav, guitar_shred_ramps.wav` | 0.25 s | `53227a190984ac4f5ed54eba9087f5517cd7cbd1fcba592fb963133065dbdbcb` |
| `sfx_amp_standup_hard_01.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `targets_rollovers.wav, amp_sling_switches.wav, guitar_shred_ramps.wav` | 0.25 s | `889eba5fa5577acde7bdaceafac6328002054a088230be7054706ef5db64ba64` |
| `sfx_amp_standup_hard_02.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `targets_rollovers.wav, amp_sling_switches.wav, guitar_shred_ramps.wav` | 0.26 s | `7d00c7e51d3d556d9ce955065ea7a05b280bdfe4bb76197b781e4fd3f2af826a` |
| `sfx_captive_pick_01.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `crowd_trough.wav, targets_rollovers.wav, guitar_shred_ramps.wav` | 0.45 s | `191d53b5f107ce055af1f55ada1ccea97ef66ef45e2a78b2995eb5c319f6268d` |
| `sfx_captive_pick_02.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `crowd_trough.wav, targets_rollovers.wav, guitar_shred_ramps.wav` | 0.43 s | `21f96f1bb55582198ed0eeaf04798a4e44f40089c3ea80dc6bf1092e6f2c79e0` |
| `sfx_captive_pick_03.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `crowd_trough.wav, targets_rollovers.wav, guitar_shred_ramps.wav` | 0.46 s | `7ac800e44ebdbe63442722194a93cd2cfc0f7e783556faf03df05bea59278a4f` |
| `sfx_captive_pick_04.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `crowd_trough.wav, targets_rollovers.wav, guitar_shred_ramps.wav` | 0.42 s | `ff73ceb7390e6ba7308a761b42eea543929f357c82b89c92597730cebb5a29f4` |
| `sfx_rollover_amp_01.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `targets_rollovers.wav, crowd_trough.wav, guitar_shred_ramps.wav, drum_cymbals.wav` | 0.21 s | `f7c38ccadd825bffa955d5dee6159cdfd8d8dadae16317f9ad09a8711237e904` |
| `sfx_rollover_amp_02.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `targets_rollovers.wav, crowd_trough.wav, guitar_shred_ramps.wav, drum_cymbals.wav` | 0.20 s | `25d53f9aaaf910d8f83cef3a98787f000d7fa7556e7dd06902ec3a372e05779f` |
| `sfx_rollover_amp_03.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `targets_rollovers.wav, crowd_trough.wav, guitar_shred_ramps.wav, drum_cymbals.wav` | 0.21 s | `5f73b3b24c63b2ce9b638a886660e073ce69f23a610c0c4185871d1f6907a901` |
| `sfx_rollover_amp_04.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `targets_rollovers.wav, crowd_trough.wav, guitar_shred_ramps.wav, drum_cymbals.wav` | 0.20 s | `50fb2add6446669a334dab5d6bfdb317d6f67e399721011c0a09be5a8274e503` |
| `sfx_ramp_guitar_01.wav` | SFX | `lyria-4 + gemini-omni-1.2-flash` | 2026-12-24 | `guitar_shred_ramps.wav, silky_rolls.wav, drum_cymbals.wav, targets_rollovers.wav` | 1.12 s | `fe3a1a3a60a54f92dc2de4947bdc7bbdaa0f429a1e658c85a7b6b453a9d4835f` |
| `sfx_ramp_guitar_02.wav` | SFX | `lyria-4 + gemini-omni-1.2-flash` | 2026-12-24 | `guitar_shred_ramps.wav, silky_rolls.wav, drum_cymbals.wav, targets_rollovers.wav` | 1.12 s | `79f097988aae45251cb42a0a0d08f1130d64ddced9e11e1407f4cf4cd1597c36` |
| `sfx_ramp_guitar_03.wav` | SFX | `lyria-4 + gemini-omni-1.2-flash` | 2026-12-24 | `guitar_shred_ramps.wav, silky_rolls.wav, drum_cymbals.wav, targets_rollovers.wav` | 1.12 s | `8906822827ba182baa245471778f21e94de1ed104818bc67aaf4c21b45e77462` |
| `sfx_ramp_crowd_surf_01.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `crowd_trough.wav, crowd_surf_riffs.wav, targets_rollovers.wav` | 1.11 s | `6af4bb475757af41c38f346393a86debf48b1c9ab2e11874a37e5de2de0e0270` |
| `sfx_ramp_crowd_surf_02.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `crowd_trough.wav, crowd_surf_riffs.wav, targets_rollovers.wav` | 1.12 s | `0290f2f2a7bed4f9aa3e6866ef5379363947ca78802f35d2dd1d402274c7714c` |
| `sfx_ramp_crowd_surf_03.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `crowd_trough.wav, crowd_surf_riffs.wav, targets_rollovers.wav` | 1.12 s | `699c01a08e6b8ae8d141299bc8903b22e4843c0fd91627db2bd54ec8ad288250` |
| `sfx_kaiju_jaw_01.wav` | SFX | `gemini-omni-1.2-flash` | 2026-12-24 | `kaiju_jaw_roar.wav, flippers_mechs.wav, targets_rollovers.wav` | 1.13 s | `a3333a438a935a68c78fe330d25006264e5acf1a365241c02bd6a8a2546cc7fd` |
| `sfx_kaiju_jaw_02.wav` | SFX | `gemini-omni-1.2-flash` | 2026-12-24 | `kaiju_jaw_roar.wav, flippers_mechs.wav, targets_rollovers.wav` | 1.18 s | `f049a3c32ed7e4b36d40c383bad7d224eb74122726771c712dcd1c430b2ba76e` |
| `sfx_kaiju_jaw_03.wav` | SFX | `gemini-omni-1.2-flash` | 2026-12-24 | `kaiju_jaw_roar.wav, flippers_mechs.wav, targets_rollovers.wav` | 1.06 s | `737c866e04e94fd3980eacdab24137f83d481ec5d65b2c15e1f56097347c1724` |
| `sfx_kaiju_lock_01.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `kaiju_jaw_roar.wav, kaiju_lock_stingers.wav` | 1.46 s | `589aafeba0aed9975c5f399bb09d356be27c157e1fdced685c009387e1a0d483` |
| `sfx_kaiju_lock_02.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `kaiju_jaw_roar.wav, kaiju_lock_stingers.wav` | 1.46 s | `5b092c13b69dc852f6bf9f2f2aebeb55a390741e6f859002dd335eeab65f5e3a` |
| `sfx_stage_vuk_01.wav` | SFX | `gemini-omni-1.2-flash` | 2026-12-24 | `pyro_fireworks.wav, pyro_hydraulic.wav` | 0.50 s | `6e26c7ad7cb9e071ee217dad8eac33e8477a93cab19d7666d21d36bda26f0b7a` |
| `sfx_stage_vuk_02.wav` | SFX | `gemini-omni-1.2-flash` | 2026-12-24 | `pyro_fireworks.wav, pyro_hydraulic.wav` | 0.49 s | `0aa971b8e81d44e5426dacfa1f28521858244769f40e9124b63e93823397c815` |
| `sfx_stage_vuk_03.wav` | SFX | `gemini-omni-1.2-flash` | 2026-12-24 | `pyro_fireworks.wav, pyro_hydraulic.wav` | 0.50 s | `bd191472d5107560e296741f2d62db23643680199dc36e90dec250368a66bb4e` |
| `sfx_soundboard_scoop_01.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `crowd_trough.wav, flippers_mechs.wav, kaiju_lock_stingers.wav` | 0.57 s | `380f69afddb7ad5dcf1ff3d6899169f705f3ea736d28bff55b140fab8ec717b4` |
| `sfx_soundboard_scoop_02.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `crowd_trough.wav, flippers_mechs.wav, guitar_chords_stabs.wav` | 0.57 s | `6517272eb5479b53865c6c02d30da8ccaa4da3b15a2fb84c586f7a0bd8be446f` |
| `sfx_soundboard_scoop_03.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `crowd_trough.wav, flippers_mechs.wav, crowd_surf_riffs.wav` | 0.56 s | `7f60ea0a944a46668544acd4d4981f1f63490a7e223d5520f2f8176ea0078a3a` |
| `sfx_diverter_stage_01.wav` | SFX | `gemini-omni-1.2-flash` | 2026-12-24 | `flippers_mechs.wav, amp_sling_switches.wav, targets_rollovers.wav` | 0.31 s | `42666d129798f953db7edc080e0ef238805b1231f92095516d32816eabf0d456` |
| `sfx_diverter_stage_02.wav` | SFX | `gemini-omni-1.2-flash` | 2026-12-24 | `flippers_mechs.wav, amp_sling_switches.wav, targets_rollovers.wav` | 0.30 s | `1e0e693fc720c5092bc3666ca7a6297ac6e1c952c43595f7c9eca902fe4a0dd9` |
| `sfx_diverter_stage_03.wav` | SFX | `gemini-omni-1.2-flash` | 2026-12-24 | `flippers_mechs.wav, amp_sling_switches.wav, targets_rollovers.wav` | 0.34 s | `699d9cb3b3a99c6efd0056a51509b5d54d42fab7d4b6ca5e30b492c6f2c8201e` |
| `sfx_kickback_amp_01.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `breaker_tilt_kickback.wav, blackout_meltdown.wav` | 0.65 s | `54909a1913ede5d48a941b09d26df21ee633b5eb26eadf9a20bc52b806b63dd1` |
| `sfx_kickback_amp_02.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `breaker_tilt_kickback.wav, guitar_shred_ramps.wav` | 0.65 s | `a8fc0fba62533ef8c6438ca1fa5274475c09c8d232413271f3a1bf8abfaaaf1b` |
| `sfx_kickback_amp_03.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `breaker_tilt_kickback.wav, blackout_meltdown.wav` | 0.65 s | `e02ffb15aa07244ad863a0739862ae47370f978a2d31a7da0f88fe242cd3eb37` |
| `sfx_pyro_riser_rise.wav` | SFX | `gemini-omni-1.2-flash` | 2026-12-24 | `pyro_hydraulic.wav, pyro_fireworks.wav` | 0.98 s | `4a63c264203b4a7e38f531565ebc5c0301e9dcbdc297cc5b944489de6ed06c73` |
| `sfx_pyro_riser_rise_02.wav` | SFX | `gemini-omni-1.2-flash` | 2026-12-24 | `pyro_hydraulic.wav, pyro_fireworks.wav` | 0.98 s | `d3520e30c7b92866087ab18a47c365d2b4266cf1ad5312f45c1d8faf3c88080e` |
| `sfx_pyro_riser_hit_soft_01.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `pyro_fireworks.wav, kaiju_lock_stingers.wav` | 0.52 s | `53013e25eb63cecd1f1195d3ea9b7b25f0fd9409d746920e8c0ee941b4a38bba` |
| `sfx_pyro_riser_hit_soft_02.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `pyro_fireworks.wav, crowd_surf_riffs.wav` | 0.51 s | `bbf6db19e8626877d310d4911f7ec770d970b22cd74ba1b10adaf7e2e89638f4` |
| `sfx_pyro_riser_hit.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `pyro_fireworks.wav, kaiju_lock_stingers.wav` | 0.60 s | `f77d38e7dd08668617bf0f1fb54f479be3dad68bfdd24e11fc8c480dc4fb643f` |
| `sfx_pyro_riser_hit_hard_02.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `pyro_fireworks.wav, blackout_meltdown.wav` | 0.59 s | `ed4af996febdd6f67ea06ccab43ca730535cd9395756f5d0d3f6dd9c9c3689d2` |
| `sfx_pyro_riser_lower.wav` | SFX | `gemini-omni-1.2-flash` | 2026-12-24 | `pyro_hydraulic.wav` | 0.75 s | `f7ebed8081325e6fdff3a2187a3caafc1d62354f31025fcccac1aec4388e1249` |
| `sfx_pyro_riser_lower_02.wav` | SFX | `gemini-omni-1.2-flash` | 2026-12-24 | `pyro_hydraulic.wav` | 0.75 s | `96d8557548d9dc7a28ceb723ced65057f0802d3295331c66df6c269a233ee049` |
| `sfx_launch_01.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `flippers_mechs.wav, silky_rolls.wav, blackout_meltdown.wav` | 0.52 s | `8d3d51a74e20aa7ad4c5f99340a52be2b796276af4ed9f3c82be36ca28f232e3` |
| `sfx_launch_02.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `flippers_mechs.wav, silky_rolls.wav, guitar_shred_ramps.wav` | 0.52 s | `8f9b2cd923aab93d86e8db6e4167f853aa725bb98a6bb623c9cc392515119c22` |
| `sfx_launch_03.wav` | SFX | `gemini-omni-1.2-flash` | 2026-12-24 | `flippers_mechs.wav, silky_rolls.wav, amp_sling_switches.wav` | 0.52 s | `ee2d15deb081b5ffe90f6053e0b54ab511f0adb38b9a075f32fa936e42ea6c4c` |
| `sfx_hole_out_01.wav` | SFX | `gemini-omni-1.2-flash` | 2026-12-24 | `flippers_mechs.wav, breaker_tilt_kickback.wav, crowd_trough.wav` | 0.27 s | `cdd0bca8956687613746aba7d82653086e92f7d0adeefee2efbb1bbb9fe66b9f` |
| `sfx_hole_out_02.wav` | SFX | `gemini-omni-1.2-flash` | 2026-12-24 | `flippers_mechs.wav, breaker_tilt_kickback.wav, crowd_trough.wav` | 0.26 s | `243b9b4450282eb1cfae413d60f42985b80470d49d4598e3adbd864aa41c1d8b` |
| `sfx_hole_out_03.wav` | SFX | `gemini-omni-1.2-flash` | 2026-12-24 | `flippers_mechs.wav, breaker_tilt_kickback.wav, crowd_trough.wav` | 0.26 s | `83f389d89b0db78a06aad5c20892ccc6f942164deb8213bc47e23d002f1c2322` |
| `sfx_nudge_01.wav` | SFX | `gemini-omni-1.2-flash` | 2026-12-24 | `amp_sling_switches.wav, drum_snare_toms.wav` | 0.53 s | `8834f188f87dd80dd21ac903a5397d54ec591fcfae14589864178be0a32df000` |
| `sfx_nudge_02.wav` | SFX | `gemini-omni-1.2-flash` | 2026-12-24 | `amp_sling_switches.wav, drum_snare_toms.wav` | 0.55 s | `07b572f4656de83250e6d2bee3c9ca6e89d7ac6f2ba57108e12b172e7f051e39` |
| `sfx_nudge_03.wav` | SFX | `gemini-omni-1.2-flash` | 2026-12-24 | `amp_sling_switches.wav, drum_snare_toms.wav` | 0.53 s | `7a410ec13216fb9587466a288631c45c3f84e9e675350ff684e29ed9eade657a` |
| `sfx_tilt.wav` | SFX | `gemini-omni-1.2-flash` | 2026-12-24 | `breaker_tilt_kickback.wav, amp_sling_switches.wav` | 1.25 s | `2fd5c4e3cf4b138160d7581c68f50e9765badd4e33a553070b75686cbf03f7c6` |
| `sfx_ball_saved_01.wav` | SFX | `lyria-4` | 2026-12-24 | `guitar_shred_ramps.wav, extra_ball_fanfare.wav` | 0.94 s | `17017f41fbb8dfad179e8d95cabbef4e0092cd2fceb4204b8855ba7de5f89a6f` |
| `sfx_ball_saved_02.wav` | SFX | `lyria-4` | 2026-12-24 | `guitar_shred_ramps.wav, kaiju_lock_stingers.wav` | 0.94 s | `185b2db18559122aa05f1ca266a86e189d274912d4a706e34b16937652ceb3a3` |
| `sfx_extra_ball.wav` | SFX | `lyria-4 + gemini-omni-1.2-flash` | 2026-12-24 | `extra_ball_fanfare.wav, pyro_fireworks.wav` | 1.56 s | `cf4a9b163ea3f6cb727675a8a1ad747e08f9576c4798e77b5b51e179e5a241ef` |
| `sfx_jackpot_01.wav` | SFX | `lyria-4 + gemini-omni-1.2-flash` | 2026-12-24 | `extra_ball_fanfare.wav, pyro_fireworks.wav` | 1.50 s | `01196d65834a2754c4b6a6ca54bcc719333c9d4502dd55a51535d9efe9e33930` |
| `sfx_jackpot_02.wav` | SFX | `lyria-4 + gemini-omni-1.2-flash` | 2026-12-24 | `extra_ball_fanfare.wav, pyro_fireworks.wav` | 1.50 s | `dab926a6d42f7ad257e22ce6a5f9613e8bbe387d25bbea75e2bebeea3793d089` |
| `sfx_jackpot_03.wav` | SFX | `lyria-4 + gemini-omni-1.2-flash` | 2026-12-24 | `jackpot_fanfares_b.wav, pyro_fireworks.wav` | 1.50 s | `6a521a84abc4d3ac02f606fb52daa1aac1a8b7197b84cd525fdf7548705da8a3` |
| `sfx_jackpot_04.wav` | SFX | `lyria-4 + gemini-omni-1.2-flash` | 2026-12-24 | `kaiju_lock_stingers.wav, pyro_fireworks.wav` | 1.50 s | `e90bed33ce42a4d82250812548d99474c0a29bcfe1cee60294974f1348e6aa2d` |
| `sfx_drain_01.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `crowd_trough.wav, drain_divebomb.wav` | 1.16 s | `7585fdac65e3d8831d7883cd91fbbc710a34ef91f1564d36e7a148c56080a83f` |
| `sfx_drain_02.wav` | SFX | `gemini-omni-1.2-flash + lyria-4` | 2026-12-24 | `crowd_trough.wav, drain_divebomb.wav` | 0.93 s | `21cf064341a6c31cc4249463952a0c0baef8e4bd60efff780bedc7e71d3457ca` |
| `sfx_game_over.wav` | SFX | `lyria-4 + gemini-omni-1.2-flash` | 2026-12-24 | `gameover_cadence.wav, drum_cymbals.wav, breaker_tilt_kickback.wav` | 2.30 s | `0e7da389d629acff155a45b130dacf580de33dcbe59630b13f7b154806c5caee` |
| `sfx_attract.wav` | SFX | `lyria-4 + gemini-omni-1.2-flash` | 2026-12-24 | `blackout_meltdown.wav, crowd_trough.wav` | 1.04 s | `e4adf6665feb9f56befe5a9a0de499a0d5bd1dde54d65436227b71ca20e7df34` |
| `sfx_ball_serve_01.wav` | SFX | `gemini-omni-1.2-flash` | 2026-12-24 | `crowd_trough.wav, flippers_mechs.wav` | 0.32 s | `327ea78c05ce685c5107df670809aa6ea0c65e339085d613bdfad546110698c9` |
| `sfx_ball_serve_02.wav` | SFX | `gemini-omni-1.2-flash` | 2026-12-24 | `crowd_trough.wav, flippers_mechs.wav` | 0.31 s | `a81895a1501ed3468fe0583e88ca2eecac967c87b16eb0798a50b79cd12ee22e` |
| `sfx_ball_save_ending_01.wav` | SFX | `gemini-omni-1.2-flash` | 2026-12-24 | `amp_sling_switches.wav, drum_cymbals.wav` | 0.34 s | `7d4d5097a9bd8706e751d5cf8c6767d27de120611d9fc46823b5222cf0983314` |
| `sfx_ball_save_ending_02.wav` | SFX | `gemini-omni-1.2-flash` | 2026-12-24 | `amp_sling_switches.wav, drum_cymbals.wav` | 0.34 s | `824eadfc95a79005f13353a584e0cf5c53d5febf492dddb0a30dda7ffaa9c69d` |
| `sfx_tower_ending_01.wav` | SFX | `gemini-omni-1.2-flash` | 2026-12-24 | `pyro_hydraulic.wav` | 0.54 s | `5faa68a044fa7165476230981badee4e4756efaef695600077fe668df86602c2` |
| `sfx_tower_ending_02.wav` | SFX | `gemini-omni-1.2-flash` | 2026-12-24 | `pyro_hydraulic.wav` | 0.54 s | `c4c3adf89bee5122b8e4b4ea0d7fe18ebad44c2ac07970ef0a94443aff70b8a4` |
| `sfx_truss_rail_left_01.wav` | SFX | `gemini-omni-1.2-flash` | 2026-12-24 | `loop_wireform_truss.wav, drum_cymbals.wav, targets_rollovers.wav` | 0.43 s | `070ed774c3acbdf3b9bbaa619b77bb8c2bba9789d45572a9d2702354f9c9ca68` |
| `sfx_truss_rail_left_02.wav` | SFX | `gemini-omni-1.2-flash` | 2026-12-24 | `loop_wireform_truss.wav, drum_cymbals.wav, targets_rollovers.wav` | 0.43 s | `7a666ce52db3e88ab093653ae2eca08ae93998e9b92c3bee0aa2fd1f188f7496` |
| `sfx_truss_rail_right_01.wav` | SFX | `gemini-omni-1.2-flash` | 2026-12-24 | `loop_wireform_truss.wav, drum_cymbals.wav, targets_rollovers.wav` | 0.43 s | `965c820be175cd435c3738e37ae527bd25fa68079ec25f54a65503801b4f7b72` |
| `sfx_truss_rail_right_02.wav` | SFX | `gemini-omni-1.2-flash` | 2026-12-24 | `loop_wireform_truss.wav, drum_cymbals.wav, targets_rollovers.wav` | 0.43 s | `ec08433e1ab605c006ceb73241449b969e0bfff8800e4d34936aecfba52ff6be` |
| `sfx_crowd_encore_chant_01.wav` | SFX | `gemini-omni-1.2-flash` | 2026-12-24 | `crowd_encore_chant.wav, pyro_fireworks.wav` | 2.28 s | `4d489a42597bb3c922b178620657b57ff64738bdcade28b08c446e1effb10b0d` |
| `sfx_crowd_encore_chant_02.wav` | SFX | `gemini-omni-1.2-flash` | 2026-12-24 | `crowd_encore_chant.wav, pyro_fireworks.wav` | 2.28 s | `99794ce9d298f46c5a8414a18ae889658d11d41a256768fdb127825406e0df42` |
| `loop_ball_rolling_01.wav` | Physics Loop | `gemini-omni-1.2-flash` | 2026-12-24 | `silky_rolls.wav, crowd_trough.wav` | 1.55 s | `623f7a894c125e09c86a9672db3bc17df4e5be1c174a619f09e3a9c3d0d5253e` |
| `loop_ball_rolling_02.wav` | Physics Loop | `gemini-omni-1.2-flash` | 2026-12-24 | `silky_rolls.wav, crowd_trough.wav` | 1.55 s | `2434a6939af0d62549a8fca1410c4035041be2bc6108485bdb8c8b8420d82c3e` |
| `loop_ramp_ride_01.wav` | Physics Loop | `gemini-omni-1.2-flash` | 2026-12-24 | `silky_rolls.wav, crowd_trough.wav` | 1.45 s | `9a2117bae9805d0e4b6839ebb4e7b5fdeaf6589ee51af030b0c30a90e2fea868` |
| `loop_ramp_ride_02.wav` | Physics Loop | `gemini-omni-1.2-flash` | 2026-12-24 | `silky_rolls.wav, crowd_trough.wav` | 1.45 s | `1fb029d6e4ae6be8a9c9e03622bbd98a692d08152d51259cf500c773a37f8417` |
| `loop_wireform_roll_01.wav` | Physics Loop | `gemini-omni-1.2-flash` | 2026-12-24 | `silky_rolls.wav, crowd_trough.wav` | 1.45 s | `13062931e547556fe8604bff10435fa2706e105e9afb9a0a0208e85107da39c9` |
| `loop_wireform_roll_02.wav` | Physics Loop | `gemini-omni-1.2-flash` | 2026-12-24 | `silky_rolls.wav, crowd_trough.wav` | 1.45 s | `b477cdca16f4b7a73096620e54bb5afc9cc1c1df503069156900c6b17e9c1ebf` |
| `vo_voltage_fang_titan.wav` | Voice | `gemini-3.8-flash-tts (Enceladus-MA Titan)` | 2026-12-24 | `sig_titan_raw.wav` | 2.53 s | `2d4f27ae29d8421a0006ff4c9da978dbe70b30f483dda19e45e269b82b17463f` |
| `vo_amp_strobe_titan.wav` | Voice | `gemini-3.8-flash-tts (Enceladus-MA Titan)` | 2026-12-24 | `neon_vff_sync_titan_raw.wav` | 1.57 s | `2ff33de3b9379cffc2fb92710927032fb0472cd5431b024dd540f85a0689cc30` |
| `vo_crowd_hype_duel_titan.wav` | Voice | `gemini-3.8-flash-tts (Enceladus-MA Titan)` | 2026-12-24 | `neon_vff_sync_titan_deep_raw.wav` | 1.86 s | `c4ddb93f5dd81197bcd0beef14298feaff42e649c5642872aa62cd88d12e917f` |
| `vo_crowd_hype_duel_hype.wav` | Voice | `gemini-3.8-flash-tts (Schedar-MA Hype)` | 2026-12-24 | `neon_vff_sync_hype_raw.wav` | 1.96 s | `a15e70f5cf018148321fc04d4a8c9ad17e1bb5ebb1f73796b9eaf5db8cd0a5fd` |
| `vo_drum_solo_hype.wav` | Voice | `gemini-3.8-flash-tts (Schedar-MA Hype)` | 2026-12-24 | `neon_vff_sync_hype_raw.wav` | 1.08 s | `d40f03d4cc21962f9dea038b099c6cfa35bab814cf7625c6b22395ea93401340` |
| `vo_vocals_join_titan.wav` | Voice | `gemini-3.8-flash-tts (Enceladus-MA Titan)` | 2026-12-24 | `neon_vff_sync_titan_raw.wav` | 1.47 s | `fc3718aa99dbe5578f7b953fa7405961de99e5533bc8c7ecc9549dcb05c04786` |
| `vo_vocals_join_hype.wav` | Voice | `gemini-3.8-flash-tts (Schedar-MA Hype)` | 2026-12-24 | `neon_vff_sync_hype_raw.wav` | 1.52 s | `bb8132988d7f338f274a66be6be0652516f179a082f8005a34f9ddd7631ed9fa` |
| `vo_vocal_solo_hype.wav` | Voice | `gemini-3.8-flash-tts (Schedar-MA Hype)` | 2026-12-24 | `neon_vff_sync_hype_raw.wav` | 1.44 s | `a2566fb3b7dbf61ee329bacb3b01a34b931625e27cae95d383253329c381919c` |
| `vo_pyro_curtain_titan.wav` | Voice | `gemini-3.8-flash-tts (Enceladus-MA Titan)` | 2026-12-24 | `neon_vff_sync_titan_raw.wav` | 1.28 s | `1d58ef4ad2ee311fbb980b6de4fa2efc4da4534bc39671f7fe348c0efc89bc4a` |
| `vo_pyro_curtain_hype.wav` | Voice | `gemini-3.8-flash-tts (Schedar-MA Hype)` | 2026-12-24 | `neon_vff_sync_hype_raw.wav` | 1.25 s | `ca08843a450eefc2ab9615149fdbea00bfd7107a49d3e85e8479d4b466df9559` |
| `vo_headliner_finale_titan.wav` | Voice | `gemini-3.8-flash-tts (Enceladus-MA Titan)` | 2026-12-24 | `neon_vff_sync_titan_deep_raw.wav` | 1.88 s | `a937f7e68c8c07b1a2c12f7d1b319dc7a639f9a1470d2202a7b43a76f7e42bf6` |
| `vo_encore_reserve_titan.wav` | Voice | `gemini-3.8-flash-tts (Enceladus-MA Titan)` | 2026-12-24 | `neon_vff_sync_titan_raw.wav` | 1.52 s | `018ca17695da8e8fa5db0d5eb93f619634e6e8572a9288b8af2e582e8ef4e29d` |
| `vo_game_over_titan.wav` | Voice | `gemini-3.8-flash-tts (Enceladus-MA Titan)` | 2026-12-24 | `neon_titan_uniq_raw.wav` | 1.81 s | `75bdb3d602ef7090b47acbe71ea8813a3a8413322c7daf39c5c461678a3dc3fd` |
| `vo_jackpot_titan.wav` | Voice | `gemini-3.8-flash-tts (Enceladus-MA Titan)` | 2026-12-24 | `neon_titan_uniq_raw.wav` | 1.47 s | `b351706a67a805ab6548a092a99f2c972c64f3f3ff5f9c4b1e13e542e0cf6f38` |
| `vo_jackpot_hype.wav` | Voice | `gemini-3.8-flash-tts (Schedar-MA Hype)` | 2026-12-24 | `neon_hype_1_raw.wav` | 0.95 s | `1f86666eae2ba3271a3bbe4fc8804ebc0081f26ff5e306e933f45abd336838d1` |
| `vo_super_jackpot_titan.wav` | Voice | `gemini-3.8-flash-tts (Enceladus-MA Titan)` | 2026-12-24 | `neon_titan_uniq_raw.wav` | 1.81 s | `481736ede698149bed05aa1838c5382800ecf78af153afbfae740148f212ad6d` |
| `vo_super_jackpot_hype.wav` | Voice | `gemini-3.8-flash-tts (Schedar-MA Hype)` | 2026-12-24 | `neon_hype_1_raw.wav` | 1.55 s | `e604d96ea82a9913a0c934a8097f0deae48f413e4a53b2b45c92209bdec09f1f` |
| `vo_extra_ball_titan.wav` | Voice | `gemini-3.8-flash-tts (Enceladus-MA Titan)` | 2026-12-24 | `menus_titan_retake_raw.wav` | 1.27 s | `1d5e710be78fa0c6e72f6915b8701e7564ab954d7f97ecf3fa813ab13c8f7548` |
| `vo_extra_ball_hype.wav` | Voice | `gemini-3.8-flash-tts (Schedar-MA Hype)` | 2026-12-24 | `neon_hype_1_raw.wav` | 1.61 s | `b9da4529d638e094aa3dce82b9144cb35023ec4700684cde987a5abb41bafb33` |
| `vo_ball_saved_hype.wav` | Voice | `gemini-3.8-flash-tts (Schedar-MA Hype)` | 2026-12-24 | `neon_hype_1_raw.wav` | 1.88 s | `d0d042106bdd9e6388a098f15200da692eab0f484e8fbda267942ad3b7f3c1bb` |
| `vo_tilt_hype.wav` | Voice | `gemini-3.8-flash-tts (Schedar-MA Hype)` | 2026-12-24 | `abyss_hype_1_raw.wav` | 0.59 s | `fc8ac9c9f43ebebf7eb91cefa1c030656c26985b1347baa812e5ba1db6f2aff4` |
| `vo_soundcheck_titan.wav` | Voice | `gemini-3.8-flash-tts (Enceladus-MA Titan)` | 2026-12-24 | `neon_titan_pitchfix_raw.wav` | 1.43 s | `be418c2b77b71dd7dddd20021acf651def3fd2f5b4a8a623401afab015318f85` |
| `vo_soundcheck_hype.wav` | Voice | `gemini-3.8-flash-tts (Schedar-MA Hype)` | 2026-12-24 | `neon_band_hype_raw.wav` | 0.96 s | `7c06241fa26fbc3e65dbdd7b94fb6512e3405b0cbd0bfe33a762ed862c6a3761` |
| `vo_bass_drop_titan.wav` | Voice | `gemini-3.8-flash-tts (Enceladus-MA Titan)` | 2026-12-24 | `neon_titan_retake_raw.wav` | 1.22 s | `046cf8b11191641b0530dda70c4ac7568b5d0d02cd57d0d6a4963f1c5975ef01` |
| `vo_bass_drop_hype.wav` | Voice | `gemini-3.8-flash-tts (Schedar-MA Hype)` | 2026-12-24 | `neon_band_hype_raw.wav` | 0.76 s | `a5415ce75cdccf965ec83dd81fa4dcf2c986df0ad27806919e722c21c209cfd5` |
| `vo_guitar_shred_titan.wav` | Voice | `gemini-3.8-flash-tts (Enceladus-MA Titan)` | 2026-12-24 | `neon_band_titan_raw.wav` | 1.32 s | `0cfd1ea5f0a0584b87dd9f59f20c26e35361205886c41308358a724568c24303` |
| `vo_guitar_shred_hype.wav` | Voice | `gemini-3.8-flash-tts (Schedar-MA Hype)` | 2026-12-24 | `neon_band_hype_raw.wav` | 0.98 s | `b3a8f9ca6c52705f0e48b468f6e659dbe9307079041f62ffdbd1cc90ba105643` |
| `vo_full_band_live_titan.wav` | Voice | `gemini-3.8-flash-tts (Enceladus-MA Titan)` | 2026-12-24 | `neon_titan_retake_raw.wav` | 1.92 s | `5b8565dec4958d7fc4ac5339abaee62fc2ad5037fc55dc2627f8b577339571d3` |
| `vo_full_band_live_hype.wav` | Voice | `gemini-3.8-flash-tts (Schedar-MA Hype)` | 2026-12-24 | `neon_band_hype_raw.wav` | 1.54 s | `30053bb2393d4b99ff490bf9d89ed507befc9f49e858147b4f1f280341bf9230` |
| `vo_encore_titan.wav` | Voice | `gemini-3.8-flash-tts (Enceladus-MA Titan)` | 2026-12-24 | `neon_band_titan_raw.wav` | 0.83 s | `1f636e1bea8c857b16176d6deff94d447bdcb89a383402a4e0979e63f75b569e` |
| `vo_encore_hype.wav` | Voice | `gemini-3.8-flash-tts (Schedar-MA Hype)` | 2026-12-24 | `neon_band_hype_raw.wav` | 0.92 s | `f8ad4f2230a423fd0a31c7ab50de9824ee3fcf79c3460d072026e0f0314631d3` |
