# Molten Sugar Kingdom: Provenance & Licensing Record

Complete record of every generated image and audio asset for **Molten Sugar Kingdom** (used, reference-only, and superseded), including model, dimensions, date, SHA-256 hash, and license terms. All 2K/4K masters are stored externally outside git (passed via `--masters-dir`); only `masters/style_bible.jpg` is committed in git.

## Tooling & License Terms

- **Paid Gemini API — Images (`gemini-nano-banana-3`, `thinkingLevel: HIGH`)**: Used for ALL paintings, sprite sheets, ramps, toys, surrounds, backglass, title, and sculpted HUD/controls. Covered under Google's Paid Gemini API Additional Terms of Service (`https://ai.google.dev/terms`), under which Google claims no ownership over generated output.
- **Paid Gemini API — Music (`lyria-4`, v1beta)**: Used for all 3 original 48 kHz stereo looping tracks (`music_main_loop.wav`, `music_multiball.wav`, `music_wizard_mode.wav`), converted via macOS `afconvert` to 48 kHz 16-bit stereo PCM WAV with equal-power loop seam equalization (`<= 0.11 dB` seam step). Includes Google SynthID watermark under Google's Paid Gemini API Terms.
- **Deterministic Python DSP Synthesis (`make_audio.py`)**: All 34 original sound effects (`audio/sfx_*.wav`, 48 kHz 16-bit stereo WAV), zero external samples.
- **Originality Audit**: Visually inspected every output before acceptance. Zero third-party brands, logos, candy brands, franchises, gumballs, pearls, or silver ball-like unlit flashers.

## 1. Paid Gemini API Outputs (`gemini-nano-banana-3` & `lyria-4`)

| # | Tag | External File | Model | Spec | True Size | Date (Local) | Status | SHA-256 |
|---|---|---|---|---|---|---|---|---|
| 1 | `` | `title_master.jpg` | `gemini-nano-banana-3` | 4K (16:9) | 5440x3060 | 2026-12-24 14:37:43 | **used** | `9b8bcd3f83926cd22ee4fc5463bb4303bebbae575ed589ccff3edead39266239` |
| 2 | `` | `surround_iphone.jpg` | `gemini-nano-banana-3` | 4K (9:16) | 3060x5440 | 2026-12-24 14:37:43 | **used** | `6c5e7c2013391f7be7e8878bba19d4444adea09602e9797b90573b8cc5d9c8bb` |
| 3 | `` | `surround_ipad.jpg` | `gemini-nano-banana-3` | 4K (3:4) | 3504x4672 | 2026-12-24 14:37:45 | **superseded/ref** | `ed339a808571ea4985f5879b36d7312ce1e33a22e69fc7a8a700386db28469e2` |
| 4 | `` | `surround_ipad_land.jpg` | `gemini-nano-banana-3` | 4K (4:3) | 4672x3504 | 2026-12-24 14:37:47 | **used** | `313ac16ec0c034f9634b5e06d4494be4d76ff9ae6fca4f657b23b62e5f225613` |
| 5 | `` | `backglass_master.jpg` | `gemini-nano-banana-3` | 4K (4:3) | 4672x3504 | 2026-12-24 14:37:56 | **superseded/ref** | `d11060256442ea7c0bfe8514f95d559d47274a2d055e5051b0cb90aeefb77577` |
| 6 | `` | `music_main_loop.wav` | `lyria-4` | 48kHz stereo | 2894144 bytes raw | 2026-12-24 14:38:05 | **used** | `94ee31e40513251debc899360d4a145966618126797fc6d8448eaefd44f0dccb` |
| 7 | `` | `music_multiball.wav` | `lyria-4` | 48kHz stereo | 4976384 bytes raw | 2026-12-24 14:38:08 | **used** | `9a29a91b036187cfe4d49136aabcca9ef1563db204b49d83ffcfa0668d7df25b` |
| 8 | `` | `music_wizard_mode.wav` | `lyria-4` | 48kHz stereo | 4699904 bytes raw | 2026-12-24 14:38:10 | **used** | `2d6fcaebfe84abc4e84c6d051be3e0193b6096ebb95fb530ade6afd2864889a1` |
| 9 | `` | `surround_mac.jpg` | `gemini-nano-banana-3` | 4K (16:9) | 5440x3060 | 2026-12-24 14:38:40 | **used** | `5b9e0dcfa1179a41b9bcc999435b9b32ed8c6f366013002c22f668e9f7becad7` |
| 10 | `` | `deck_unlit.jpg` | `gemini-nano-banana-3` | 4K (3:4) | 3504x4672 | 2026-12-24 14:38:56 | **superseded/ref** | `c7919b006688a0e1693b7401086f3eaa3ad58b8c564fb129914cf4a1db25e8fc` |
| 11 | `` | `bumper_candy.png` | `gemini-nano-banana-3` | 2K (16:9) | 2720x1530 | 2026-12-24 15:02:09 | **used** | `3a4152aff8c43d7e53e5be2308b361e0c18bce291b7ecc3739b2768b0da45a7f` |
| 12 | `` | `slingshot_frames.png` | `gemini-nano-banana-3` | 2K (3:2) | 2496x1664 | 2026-12-24 15:02:09 | **superseded/ref** | `cc4cb6350411b8281a9767cd29618701cad161381709b8b23117628553ca0044` |
| 13 | `` | `plunger_parts.png` | `gemini-nano-banana-3` | 2K (16:9) | 2720x1530 | 2026-12-24 15:02:16 | **used** | `8257b1dfd0f8e580a0fc2b76384104dd36aaf2fc11992c7aef4dcdef7b0e9b38` |
| 14 | `` | `ball_bright_chrome.png` | `gemini-nano-banana-3` | 1K (1:1) | 1024x1024 | 2026-12-24 15:02:23 | **used** | `256b0fa9cd9d858187b912c1abacb198946c2709575aaaa990eead647fad89a1` |
| 15 | `` | `flippers_3d.png` | `gemini-nano-banana-3` | 2K (3:4) | 1752x2336 | 2026-12-24 15:02:42 | **used** | `94a3488c4b7bfd67fe0927aa17d1ef5a9b154e2f71b416777fa4425ab485fde0` |
| 16 | `` | `mechs_and_cube.png` | `gemini-nano-banana-3` | 2K (3:2) | 2496x1664 | 2026-12-24 15:02:45 | **used** | `012e39562cecab1581c09b481d1434fd896542c721942044b65fbd302904b7a4` |
| 17 | `` | `spinner_peppermint.png` | `gemini-nano-banana-3` | 2K (16:9) | 2720x1530 | 2026-12-24 15:03:01 | **used** | `600f77e5f5fb882e5f8c613dae220458097d563d91f4809eae78e8ebc24b9ee3` |
| 18 | `` | `toy_cauldron_and_gear.png` | `gemini-nano-banana-3` | 2K (16:9) | 2720x1530 | 2026-12-24 15:03:03 | **used** | `d4ffe5daf2e15070821ac8aaeb264f81b6a701a061df07a739fa4da69cfd4cb9` |
| 19 | `` | `rollovers_and_targets.png` | `gemini-nano-banana-3` | 2K (3:2) | 2496x1664 | 2026-12-24 15:03:07 | **used** | `8e1f8ee4e96e5da86556f5a560c8280c68bc815aaccf11f853e9fc586dd8b94e` |
| 20 | `` | `toy_sugar_golem_parts.png` | `gemini-nano-banana-3` | 2K (16:9) | 2720x1530 | 2026-12-24 15:03:15 | **used** | `dc5ba6d7febfa7d679dcd0579238ea142e309c5bf4b19b02d9e0033f9639306c` |
| 21 | `` | `toy_rising_anvil.png` | `gemini-nano-banana-3` | 2K (16:9) | 2720x1530 | 2026-12-24 15:03:21 | **used** | `24b637b8c9a8eac92c025d26e79e0f3e8416ee04d9a75c7c4a180ba6d4ed3831` |
| 22 | `` | `inserts_molten.png` | `gemini-nano-banana-3` | 2K (16:9) | 2720x1530 | 2026-12-24 15:03:37 | **used** | `a19d9a5d97558045c880abe17c2ce5bf5b85b739fb29ed07f7a3cb5958a4740a` |
| 23 | `` | `fx_and_flashers.png` | `gemini-nano-banana-3` | 2K (16:9) | 2720x1530 | 2026-12-24 15:03:43 | **used** | `972ce6acb8a6b388089fc7d81b09f69332650b81cd08fd5a37139a03a4c4bc8f` |
| 24 | `` | `deck_unlit_clean.jpg` | `gemini-nano-banana-3` | 4K (3:4) | 3504x4672 | 2026-12-24 15:03:49 | **superseded/ref** | `0293f1b3a8e1a377299a761f5ef87da5c925388b1171a8e6bf4aaefdf488511a` |
| 25 | `` | `chars_foundry.png` | `gemini-nano-banana-3` | 2K (1:1) | 2048x2048 | 2026-12-24 15:03:53 | **used** | `1a805637a2e76a39518b0dacc8233955b8f2ec6286949c88812a4ebbb410638d` |
| 26 | `` | `ramp_licorice_spiral.png` | `gemini-nano-banana-3` | 2K (1:1) | 2048x2048 | 2026-12-24 15:03:56 | **used** | `989a46707ae2280ae0729cfc0ee384bb76a2fe78af8d6fe1c9c721be17efa50d` |
| 27 | `` | `hud_strip.png` | `gemini-nano-banana-3` | 2K (8:1) | 5632x704 | 2026-12-24 15:04:08 | **used** | `08a6fcca87221c5d8cd4a523ba44e5528bfbdd02552c1eeefff4465c88578cac` |
| 28 | `` | `hud_panel.png` | `gemini-nano-banana-3` | 2K (9:16) | 1530x2720 | 2026-12-24 15:04:29 | **used** | `b38b760e18acc51d17b1e98086a41a86cf4304dbb274c5146f9a09d988f2bc5a` |
| 29 | `` | `ctrl_flip_left_normal.png` | `gemini-nano-banana-3` | 2K (3:2) | 2496x1664 | 2026-12-24 15:04:33 | **used** | `fd3c7059201dd6eca1b0e48333104b362bc7c698484d6e4f48b1e48c311ade61` |
| 30 | `` | `ramp_cauldron_jump.png` | `gemini-nano-banana-3` | 2K (1:1) | 2048x2048 | 2026-12-24 15:04:37 | **used** | `dd24e3e41e9949eca19f0109b1981e38dc312356109ddf64da1529f879030515` |
| 31 | `` | `hud_deck.png` | `gemini-nano-banana-3` | 2K (16:9) | 2720x1530 | 2026-12-24 15:04:39 | **used** | `2324cae7447d013609e1ade112ee9f39d4525ac46ad72603d3a9974b601c0a24` |
| 32 | `` | `ctrl_flip_right_normal.png` | `gemini-nano-banana-3` | 2K (3:2) | 2496x1664 | 2026-12-24 15:04:58 | **used** | `920838831a6c5c2a8ead2883197ad401abdd335c4f91dd468c3e7819e6f502bd` |
| 33 | `` | `ctrl_pause_normal.png` | `gemini-nano-banana-3` | 2K (1:1) | 2048x2048 | 2026-12-24 15:05:10 | **used** | `b2b451c291a8ed4753dcd47f5895cf511f381880bec671374bb8c2840bc6f5d7` |
| 34 | `` | `ctrl_nudge_right_normal.png` | `gemini-nano-banana-3` | 2K (1:1) | 2048x2048 | 2026-12-24 15:05:13 | **used** | `d897fbca9bfea40f2f06f8be512c99fd88ba8e4c231ab8c1cb1a699ae8a2adcc` |
| 35 | `` | `ctrl_nudge_left_normal.png` | `gemini-nano-banana-3` | 2K (1:1) | 2048x2048 | 2026-12-24 15:05:20 | **used** | `721a34948dab173fd67f00e1d5a00d80bccda2b3209874cedd12a9062ced6403` |
| 36 | `` | `ctrl_launch_normal.png` | `gemini-nano-banana-3` | 2K (1:1) | 2048x2048 | 2026-12-24 15:07:56 | **used** | `f6dfcdc607fafc5840200d4933e28d73dcb29f4549dfb08d6250671363e0e812` |
| 37 | `` | `rail_caramel_cross.png` | `gemini-nano-banana-3` | 2K (9:16) | 1530x2720 | 2026-12-24 15:09:11 | **used** | `4980487510f081801b63ff8d0a1a24465cb71505efaa577e467b93701b29e2c8` |
| 38 | `molten_mech_rest_v2` | `mech_rest_v2.png` | `gemini-nano-banana-3` | 2K (16:9) | 2720x1530 | 2026-12-24 15:36:21 | **used** | `ce1b2f3fc6a79d5632de67d51887b1a9bfbc61e62be4bcb0adcd8bbf5ccf2ae1` |
| 39 | `molten_ctrl_flip_left_pressed` | `ctrl_flip_left_pressed.png` | `gemini-nano-banana-3` | 2K (4:3) | 2336x1752 | 2026-12-24 15:36:38 | **used** | `7c87353a2e6e210f180757d6c80e85f862fb675f47987eebf62f99f803e98c79` |
| 40 | `molten_deck_unlit_v2` | `deck_unlit_v2.jpg` | `gemini-nano-banana-3` | 4K (3:4) | 3504x4672 | 2026-12-24 15:36:55 | **superseded/ref** | `8e8a84d77232b05cfdc8c4127360500476f67dbe397f47fbca62808f69333732` |
| 41 | `molten_ctrl_nudge_left_pressed` | `ctrl_nudge_left_pressed.png` | `gemini-nano-banana-3` | 2K (1:1) | 2048x2048 | 2026-12-24 15:37:30 | **used** | `95a92fdf4fb3c5b06c0ac353eefaf0c4c3c6f5868b75ae4ff4785309ad245e94` |
| 42 | `molten_ctrl_flip_right_pressed` | `ctrl_flip_right_pressed.png` | `gemini-nano-banana-3` | 2K (4:3) | 2336x1752 | 2026-12-24 15:37:32 | **used** | `0e56f553dda1005e07be1a8bec25125dd6a58b4cbd9a6297774bd04d46ed5e93` |
| 43 | `molten_ctrl_launch_pressed` | `ctrl_launch_pressed.png` | `gemini-nano-banana-3` | 2K (1:1) | 2048x2048 | 2026-12-24 15:37:33 | **used** | `f4d70cab96568b7961670feddb3fae01ee82ff8cb0696c9b0f511546f29ce28f` |
| 44 | `molten_ctrl_nudge_right_pressed` | `ctrl_nudge_right_pressed.png` | `gemini-nano-banana-3` | 2K (1:1) | 2048x2048 | 2026-12-24 15:37:37 | **used** | `d5d7602cec76b9be0090810f6e02e16efedc09c9aa7a45e4519c14fa61378977` |
| 45 | `molten_ctrl_pause_pressed` | `ctrl_pause_pressed.png` | `gemini-nano-banana-3` | 2K (1:1) | 2048x2048 | 2026-12-24 15:37:58 | **used** | `26ec930af35565a11ca042000b8aca00fec73550ad65c84683339f6b61a4e035` |
| 46 | `molten_deck_lit_v2` | `deck_lit_v2.jpg` | `gemini-nano-banana-3` | 4K (3:4) | 3504x4672 | 2026-12-24 15:41:30 | **superseded/ref** | `24cc13b5de5aef672fd7ae34d5ff101568532b28daa552813d4538af9e7ec9ed` |
| 47 | `molten_deck_unlit_v2b` | `deck_unlit_v2b.jpg` | `gemini-nano-banana-3` | 4K (3:4) | 3504x4672 | 2026-12-24 15:57:09 | **superseded/ref** | `7abe79d9de040d2292f986611747b6f5ca61a4fefc2b2014c459484c32677f8b` |
| 48 | `molten_deck_lit_v2b` | `deck_lit_v2b.jpg` | `gemini-nano-banana-3` | 4K (3:4) | 3504x4672 | 2026-12-24 15:59:58 | **superseded/ref** | `c2b9f9965b1b49b839693f3425a6f3eee42e6e5a8d703457225e0aff9cba5c7c` |
| 49 | `molten_deck_unlit_v2c` | `deck_unlit_v2c.jpg` | `gemini-nano-banana-3` | 4K (3:4) | 3504x4672 | 2026-12-24 16:08:07 | **superseded/ref** | `549caaab4b889bb352ee48d0179e6f2e2ec5097bf49ced79dff2f0e8eb38c7f1` |
| 50 | `molten_deck_lit_v2c` | `deck_lit_v2c.jpg` | `gemini-nano-banana-3` | 4K (3:4) | 3504x4672 | 2026-12-24 16:10:42 | **superseded/ref** | `ce7b9209fc911a37ce4f483588497814e7ad79ed4a3d202d00882b2ce75c2c21` |
| 51 | `molten_deck_unlit_v3` | `deck_unlit_v3.jpg` | `gemini-nano-banana-3` | 4K (3:4) | 3504x4672 | 2026-12-24 17:41:50 | **superseded/ref** | `50328fdf64af513c658385a3d7ea19592ef3302b54a8e5038972877918f4db5d` |
| 52 | `molten_backglass_v2` | `backglass_master_v2.jpg` | `gemini-nano-banana-3` | 4K (4:3) | 4672x3504 | 2026-12-24 17:44:08 | **used** | `649d285b550ece245d8453b3dea8869f260493ab8ac4896bd3add557e8fc8879` |
| 53 | `molten_deck_unlit_v3b` | `deck_unlit_v3b.jpg` | `gemini-nano-banana-3` | 4K (3:4) | 3504x4672 | 2026-12-24 17:44:12 | **used** | `7dc624a762055d9713fc04bce6bf21acfa83250396d7e641fdafcae8f39e18e5` |
| 54 | `molten_surround_ipad_v2` | `surround_ipad_v2.jpg` | `gemini-nano-banana-3` | 4K (3:4) | 3504x4672 | 2026-12-24 17:44:20 | **used** | `e0d9b49003d033821177f19e46adf21d76f16e2e421b647d1bc49c6957326282` |
| 55 | `molten_deck_lit_v3b` | `deck_lit_v3b.jpg` | `gemini-nano-banana-3` | 4K (3:4) | 3504x4672 | 2026-12-24 17:46:42 | **superseded/ref** | `d1b1f556e1222846d0f8ea7d6e58414ab5f4630fa4920fce6629261502a69209` |
| 56 | `molten_deck_lit_v3c` | `deck_lit_v3c.jpg` | `gemini-nano-banana-3` | 4K (3:4) | 3504x4672 | 2026-12-24 17:48:10 | **used** | `6365ef4f826b02df3a2ab74139b1b26dca1618f607b937094689521326633c1a` |

## 2. Exported Audio Files (`audio/` — 48 kHz 16-bit Stereo PCM WAV, Loop Seams <= 0.11 dB)

| File | Category | Source | Duration (s) | SHA-256 |
|---|---|---|---|---|
| `audio/music_main_loop.wav` | music | `lyria-4` (PCM + seam-equalized) | 29.0909 | `ac1b3b53eb6bf390c35ff8e165adf1868f018a6e862eb8c4633eee7b9c4b7d34` |
| `audio/music_multiball.wav` | music | `lyria-4` (PCM + seam-equalized) | 24.9351 | `796ba74bf4687c4806e47f606c66ce0f1db4b2af4a3f5efa93e9c92c1b1f6366` |
| `audio/music_wizard_mode.wav` | music | `lyria-4` (PCM + seam-equalized) | 23.1325 | `4c36eef743f99556fbb1d720e5c6891062c1003dd14037c4edec09ab21fc5a04` |
| `audio/sfx_bumper_candy.wav` | sfx | `make_audio.py` (deterministic DSP) | 0.24 | `dba2f35441ae3d121ba999c62ac61826da333b3ef1a6d013bc69df9a2b58e34a` |
| `audio/sfx_spinner_peppermint.wav` | sfx | `make_audio.py` (deterministic DSP) | 0.055 | `5df2a68a68d8792d185b55de546b223fd8cdf9339a7ae4608e00e1a9171d261f` |
| `audio/sfx_ramp_licorice.wav` | sfx | `make_audio.py` (deterministic DSP) | 0.82 | `38acc2b8919adad1c0ed3b9e83b4905d66d07b154711af75cc065aabb2eb2ff1` |
| `audio/sfx_ramp_cauldron_jump.wav` | sfx | `make_audio.py` (deterministic DSP) | 0.68 | `776824b3a6970c0ebf00e8238e963335033b23c3f222f667308d80458b8361bc` |
| `audio/sfx_cauldron_lock.wav` | sfx | `make_audio.py` (deterministic DSP) | 1.25 | `900a7918b5d3f54418716df410cd66d0b818776e43a35dd1306dff0aa86eb99d` |
| `audio/sfx_golem_bash.wav` | sfx | `make_audio.py` (deterministic DSP) | 0.42 | `7cc1fa7fbccd153b197284eb7f41343ae3c9d43fb3dbc9ef779cf6da7fc148c2` |
| `audio/sfx_golem_crown_pop.wav` | sfx | `make_audio.py` (deterministic DSP) | 0.65 | `2351798aa8aacb638081032e83fcf3b629104b8c20e1cbe05350c42e5c9d8fef` |
| `audio/sfx_melt_drop.wav` | sfx | `make_audio.py` (deterministic DSP) | 0.18 | `dc32a83d8e4cf2bd4239b1a90dc0dcc20343837991c968c69dc10590ba351708` |
| `audio/sfx_bake_standup.wav` | sfx | `make_audio.py` (deterministic DSP) | 0.16 | `0bb5c06bf8aeb5e355a3ccc4f346498dc759f7566408106873b8b305b3192ef4` |
| `audio/sfx_chocolate_vuk.wav` | sfx | `make_audio.py` (deterministic DSP) | 0.36 | `e9df99e45578ea26a7b1edbcde9f08fd573117fa6dcf9d6c337e4797be7f9c1b` |
| `audio/sfx_foundry_scoop.wav` | sfx | `make_audio.py` (deterministic DSP) | 0.52 | `7248ae1d9e6be99a9619e602784982de761e1f06e67c2d5415f14ecd19b05a94` |
| `audio/sfx_captive_cube.wav` | sfx | `make_audio.py` (deterministic DSP) | 0.32 | `ff70b307431a570b87c372bed080528dd5f968cb1b775d6dadc0759071969bfb` |
| `audio/sfx_peppermint_gear.wav` | sfx | `make_audio.py` (deterministic DSP) | 0.28 | `f584c75d48458698b2302a49eab7f43c96669f09b8b493f7e1276f3b8f028620` |
| `audio/sfx_lava_diverter.wav` | sfx | `make_audio.py` (deterministic DSP) | 0.25 | `b346616d834b7b462de55fd6854deed50d4f8a534293cfe82870e5d84bf9b800` |
| `audio/sfx_upper_flipper.wav` | sfx | `make_audio.py` (deterministic DSP) | 0.1 | `89e8f018182a70d150bd8ce85f1e12d5917adc5424b31a52e30d7233143ece79` |
| `audio/sfx_kickback_magma.wav` | sfx | `make_audio.py` (deterministic DSP) | 0.36 | `37782983144ce5f8c6c3403080975fb90368aa394cfab1ae6b07ae51da60cfe1` |
| `audio/sfx_rollover_hot.wav` | sfx | `make_audio.py` (deterministic DSP) | 0.13 | `96c01e84f3a263c83988c6918778f653fd01b1a6b0d4e4dccfc7e96eae53ba20` |
| `audio/sfx_skill_shot.wav` | sfx | `make_audio.py` (deterministic DSP) | 0.55 | `3cb94eeaec264375fd585b6954591f3d0426e52c44d4f5b85db377177969b4b4` |
| `audio/sfx_combo_chime.wav` | sfx | `make_audio.py` (deterministic DSP) | 0.28 | `e8f6d0dca4213820ef909eff00720e6cedd94083842215329f124cddef6dae09` |
| `audio/sfx_mode_complete.wav` | sfx | `make_audio.py` (deterministic DSP) | 0.72 | `ba168de1f6bffff045de0bc909ca996fb40d6245fcae91cd9976be793649893f` |
| `audio/sfx_lava_anvil_rise.wav` | sfx | `make_audio.py` (deterministic DSP) | 0.72 | `89239d8324726def69d239deb25d47b664061e29fde12839d8b4e2e503c192ef` |
| `audio/sfx_lava_anvil_hit.wav` | sfx | `make_audio.py` (deterministic DSP) | 0.28 | `16fec3c4508102e74332d96f9d026d031301765c7a2989db7a0b6bdecaf4e9c0` |
| `audio/sfx_lava_anvil_lower.wav` | sfx | `make_audio.py` (deterministic DSP) | 0.48 | `53f0829d74257c2cf81accd9a855b83d68e0d7e1f3e9aa4478e682e85c229271` |
| `audio/sfx_flip_left.wav` | sfx | `make_audio.py` (deterministic DSP) | 0.095 | `8327e80561f7624a45345803b931ece29fd8c4e4c58fc7e43cf22109fdc754e4` |
| `audio/sfx_flip_right.wav` | sfx | `make_audio.py` (deterministic DSP) | 0.095 | `6a860026ac150fbc5c4f1276262d557d6a9ebe0ed4d416ce84c2319dcba75578` |
| `audio/sfx_launch.wav` | sfx | `make_audio.py` (deterministic DSP) | 0.38 | `340d4c50dc46967202fb2593003893a0472aa43ba75669dd3eb95c7025e49d85` |
| `audio/sfx_hole_out.wav` | sfx | `make_audio.py` (deterministic DSP) | 0.24 | `d719bbd7e53ab9352ab4906098bae8cb11a1dc2735ee55aa469c2e87575f9f34` |
| `audio/sfx_nudge.wav` | sfx | `make_audio.py` (deterministic DSP) | 0.14 | `cbdc01feb424d45955cc81ea02414cfadf07859dd855f9ec56a7faad857713c1` |
| `audio/sfx_tilt.wav` | sfx | `make_audio.py` (deterministic DSP) | 0.82 | `f4106eff8faab084fece22a381f82d4f4308ec1e210be7917d641e8c3c7cac8b` |
| `audio/sfx_ball_saved.wav` | sfx | `make_audio.py` (deterministic DSP) | 0.52 | `eba23e71762cfcae069d0208293510219af246c7aa155285d7e6e814af6abf51` |
| `audio/sfx_extra_ball.wav` | sfx | `make_audio.py` (deterministic DSP) | 1.15 | `1e6620f0186b2ecfdb07ad1c955e4088c7b9b385558c8c7d52b5c5cec525cd3e` |
| `audio/sfx_jackpot.wav` | sfx | `make_audio.py` (deterministic DSP) | 1.45 | `6cdb5c7b818dbedecffe9001814a53592c24d0b08d5394cb5de13211ed9e636a` |
| `audio/sfx_drain.wav` | sfx | `make_audio.py` (deterministic DSP) | 1.05 | `e2c4c5fab3c3120555ba94355fa3be6ba6e738d359ef04942379473d30ce1f9b` |
| `audio/sfx_game_over.wav` | sfx | `make_audio.py` (deterministic DSP) | 2.2 | `5b920478443b7330a8dcec2dd4a4c82280af4a9dadf74301107de035c8861ab1` |
