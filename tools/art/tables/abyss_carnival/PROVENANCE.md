# Abyss Carnival: Provenance & Licensing Record

Complete record of every generated image and audio asset for **Abyss Carnival** (used, reference-only, and rejected), including exact model, path, date, true pixel/sample dimensions, SHA-256 hash, verbatim prompt, and license terms.

## Tooling & License Terms

- **Paid Gemini API — Images (`gemini-nano-banana-3`, `thinkingLevel: HIGH`)**: Used for large 4K paintings (`style_bible`, `background`, `background_lit`, `backglass`, `title`, and all four device surrounds) plus two transparent cutouts (`plastic_sling_left`, `toy_anglerfish_open`) where the built-in tool hit capacity limits. Covered under Google's Paid Gemini API Additional Terms of Service (`https://ai.google.dev/terms`), under which Google claims no ownership over generated output.
- **Paid Gemini API — Music (`lyria-4`, v1beta)**: Used for the three original instrumental 48 kHz stereo soundtrack loops (`music_main_loop.wav`, `music_multiball.wav`, `music_wizard_mode.wav`). Generated audio includes Google's SynthID watermark and is governed by the Paid Gemini API Additional Terms of Service (`https://ai.google.dev/terms`). Zero imitation of any real song, artist, or game.
- **Built-in Image Generator (`gemini-nano-banana-3` backend, native RGBA PNG)**: Used for isolated toys, bumper caps, spinner, captive ball, flasher dome, and ball/flipper/plunger skins.
- **Deterministic Python DSP Synthesis (`make_audio.py`)**: Used for all 13 sound effects (`audio/sfx_*.wav`, 48 kHz 16-bit stereo WAV), original repository code with zero external samples.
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
| 12 | `abyss_music_multiball` | **used** | `audio/music_multiball.wav` (48 kHz stereo seamless loop, 152 BPM E Minor) | `lyria-4` | 48 kHz stereo MP3 -> WAV | 3,501,248 bytes raw | 2026-12-24 11:43:47 | `20752dc4e5a048768dcf5f6302f5bf8be31ef7696ad8f320cee31c90d6d8292b` |
| 13 | `abyss_background_4k` | **used** | `masters/background_master.jpg` -> `export/background.png`, `background_hi.png` | `gemini-nano-banana-3` | 4K (4:5) | 3634x4544 | 2026-12-24 11:43:50 | `7baca28d8f437fbae63f9d57d40df785f78f6df65b67f7b2f7acbf5da08cf4af` |
| 14 | `abyss_music_main` | **used** | `audio/music_main_loop.wav` (48 kHz stereo seamless loop, 136 BPM D Dorian) | `lyria-4` | 48 kHz stereo MP3 -> WAV | 3,521,408 bytes raw | 2026-12-24 11:43:53 | `fb08fc7f0c76b74636a727620e3ee41daa52be2d83228baf9be6bc22fe1f7da6` |
| 15 | `abyss_music_wizard` | **used** | `audio/music_wizard_mode.wav` (48 kHz stereo seamless loop, 162 BPM F#m->A) | `lyria-4` | 48 kHz stereo MP3 -> WAV | 3,206,912 bytes raw | 2026-12-24 11:43:56 | `c71a7ff55417bc16e750b87b5df9db3ac2f4505f565fd1b816bb6f6b45bb9d85` |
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

## 3. Exported Audio Files (`audio/` — 48 kHz 16-bit Stereo WAV)

| File | Category | Source | Duration (s) | Approx LUFS | SHA-256 |
|---|---|---|---|---|---|
| `audio/music_main_loop.wav` | music | `lyria-4` | 28.2353 | -14.67 | `47e9ce678f52f0b61e00ca2268708aae7c17eec6cd49403597f6f92f265e3b43` |
| `audio/music_multiball.wav` | music | `lyria-4` | 25.2632 | -13.59 | `f6477fa4880dea601660b22efdf60e57a6aa580dda4568d5cf6e26052c68c8f1` |
| `audio/music_wizard_mode.wav` | music | `lyria-4` | 23.7037 | -13.48 | `e5983b271de93f616822487ec578955cc1794021a2eee3b7ccb8a39fdecb6c68` |
| `audio/sfx_bumper_jelly.wav` | sfx | `python_dsp_synth (make_audio.py)` | 0.24 | -14.64 | `88aafcd86af4677c5025d5de926a62db88d1225938982ed72aac16c86b63d69b` |
| `audio/sfx_slingshot.wav` | sfx | `python_dsp_synth (make_audio.py)` | 0.18 | -15.54 | `515dccdb96d1e30cd914cca603fa70e1fd322010f82cae032a698e275bf32dcd` |
| `audio/sfx_ramp_whoosh.wav` *(superseded v1)* | sfx | `python_dsp_synth (make_audio.py)` | 0.78 | -14.85 | `f18de84e18701f83386c8a7e24881eb3580fcc4274f206083b16d1646dd85b3d` |
| `audio/sfx_anglerfish_jaw.wav` *(superseded v1)* | sfx | `python_dsp_synth (make_audio.py)` | 0.72 | -13.46 | `d2bfa90963663e1f36b4a56c9e6c559d4626f71064904bce549051a2873fefae` |
| `audio/sfx_ball_lock.wav` | sfx | `python_dsp_synth (make_audio.py)` | 1.2 | -16.16 | `a7037d27af391be18e69ea00dd0ffac5be2ebf470e9c6d9545ba0311a009acdd` |
| `audio/sfx_jackpot.wav` | sfx | `python_dsp_synth (make_audio.py)` | 1.48 | -15.29 | `41ad316c14acd0141690b245686bcbed9243f75211c769325607d9e9fa9f41de` |
| `audio/sfx_spinner_tick.wav` *(superseded v1)* | sfx | `python_dsp_synth (make_audio.py)` | 0.055 | -15.22 | `b5759af57a22b53dd7f7c66a88231496e37f2b935e75fe8f50cd4db043bc0314` |
| `audio/sfx_drop_target.wav` *(superseded v1)* | sfx | `python_dsp_synth (make_audio.py)` | 0.16 | -13.12 | `e25e5f51068448a891c97e24228d331d374f5b8146bce062b7ee86e42ffcdec7` |
| `audio/sfx_standup_target.wav` *(superseded v1)* | sfx | `python_dsp_synth (make_audio.py)` | 0.15 | -11.97 | `c8df741a041aca5147a021b989f8234d031e32d54438790f05b188ea15d368c2` |
| `audio/sfx_captive_nautilus.wav` *(superseded v1)* | sfx | `python_dsp_synth (make_audio.py)` | 0.38 | -13.25 | `18ec17d6c45a0b025e16bbf66e91fb6899cb3c10a9dc4e889c613498f2aa4c32` |
| `audio/sfx_kickback.wav` *(superseded v1 -> `audio/sfx_save_post_kickback.wav`)* | sfx | `python_dsp_synth (make_audio.py)` | 0.34 | -14.01 | `81cd1b120062efdcd9c7aa6884b0bd43cdc8fbc349d39255961957826030b6ee` |
| `audio/sfx_drain.wav` | sfx | `python_dsp_synth (make_audio.py)` | 1.12 | -13.79 | `5ca59be9f197ab026dd1bfb121405079e3df489b65cc2fe4796bd3a1fe31b257` |
| `audio/sfx_game_over.wav` | sfx | `python_dsp_synth (make_audio.py)` | 2.35 | -15.35 | `6f11567680f702a672d9079964b375a48c0429a6b9125736be7cc134f2d0e4ca` |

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
| `audio/sfx_*.wav` (19 files) | Rebuilt 48 kHz 16-bit stereo WAV SFX matching EVERY v3 hardware ID (`sfx_ticket_booth`, `sfx_ferris_diverter`, `sfx_geyser_vuk`, `sfx_upper_flipper`, `sfx_captive_prism`, `sfx_save_post_kickback`, etc.) | `python_dsp_synth (make_audio.py)` | 48 kHz WAV | 19 files | **used** | `see audio/audio.json` |

---

## 6. Abyss Carnival v4 (Lush Happy-Medium Playfield, 4 Jellyfish Bumpers, 2 Spinners, Rising Kraken Bell-Tower, 30 Custom SFX, 4-State Labeled Previews)

| Asset | Role | Model | Spec | True Size | Status | SHA-256 |
|---|---|---|---|---|---|---|
| `deck_unlit_v4.jpg` | Initial happy-medium reef draft (before solid-panel filigree fill) | `gemini-nano-banana-3` | 4K (2:3) | 3328x4992 | **unused (ref)** | `external archive (v4)` |
| `deck_unlit_v4_final.jpg` | Final lush happy-medium bare static deck -> `export/background.png` (`1280x1920`), `export/background_hi.png` (`1920x2880`) | `gemini-nano-banana-3` | 4K (2:3) | 3328x4992 | **used** | `7b2f7cd89f3c14e030fb016cc09180f3a19925d5bea0eafa76dd0b4133ff71d8` |
| `deck_lit_v4_final.jpg` | Pixel-locked GI lit show deck -> `export/background_lit.png`, `export/background_lit_hi.png`, `gi*.png` | `gemini-nano-banana-3` | 4K (2:3) | 3328x4992 | **used** | `11bbb3e20294757fc96d23ef318dfd8eae5ebad59268f8c8e962667bb88aca31` |
| `toy_rising_kraken.png` | 5-frame Rising Under-Table Kraken Bell-Tower (`hatch_closed`, `hatch_open_glow`, `spire_emerging`, `spire_up_idle`, `spire_up_hit`) -> `export/toy_rising_kraken.png` | `gemini-nano-banana-3` | 2K RGBA | 2720x1530 | **used** | `external archive (v4)` |
| `bumper_jelly_uv.png` | 4th Ultraviolet Jellyfish Pop Bumper (`uv_idle`, `uv_hit`) -> packed into 2x4 `export/bumper_jelly.png` | `gemini-nano-banana-3` | 1K RGBA | 1248x832 | **used** | `external archive (v4)` |
| `audio/sfx_*.wav` (30 files) | Complete 48 kHz stereo WAV SFX covering all hardware + `rising_kraken_spire` + all 8 core table events (`flip_left`, `flip_right`, `launch`, `holeOut`, `nudge`, `tilt`, `ballSaved`, `extraBall`) | `python_dsp_synth (make_audio.py)` | 48 kHz WAV | 30 files | **used** | `see audio/audio.json` |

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

### Active v8 AI-made Audio Suite (`audio/` — 124 SFX/Loops/Voices + 3 Seamless 64-Beat Music Loops, 48 kHz 16-bit True Stereo WAV)

All legacy Python DSP/sine-wave SFX were retired and replaced on **2026-12-24** with AI-made audio (no microphone recordings) generated via Google's Generative Language API (`lyria-4`, `gemini-omni-1.2-flash`, `gemini-3.8-flash-tts`, Paid Gemini API Additional Terms of Service `https://ai.google.dev/terms`), sliced and mastered by `make_audio.py --raw-dir <dir>` (the raw generated takes are archived outside git). Zero third-party samples or borrowed sounds.

| AI Master Take Tag | Model | Date | Prompt / Material Summary | Exported `audio/` WAVs Using This Master |
|---|---|---|---|---|
| `abyss_music_main`, `abyss_music_multiball`, `abyss_music_wizard` | `lyria-4` | 2026-12-24 | 64-beat seamless Victorian deep-sea funfair themes (136 / 152 / 162 BPM), calibrated to `-14.0 / -13.0 / -12.5 LUFS` | `music_main_loop.wav`, `music_multiball.wav`, `music_wizard_mode.wav` |
| `abyss_omni_flippers_slings_v2` | `gemini-omni-1.2-flash` | 2026-12-24 | Close-up studio pinball electromechanical flipper solenoid clacks, upper mini-flipper snaps, and rubber slingshot coil thumps | `sfx_flip_left_01..03`, `sfx_flip_right_01..03`, `sfx_upper_flipper_01..03`, `sfx_slingshot_s01..s02`, `sfx_slingshot_h01..h03` |
| `abyss_omni_jelly_bumpers`, `abyss_omni_jelly_bumpers_v2` | `gemini-omni-1.2-flash` | 2026-12-24 | Close-up steel ball popping off glowing underwater glass-dome jellyfish pop bumpers, soft taps to hard solenoid kicks with rubber snap and bubble burst | `sfx_bumper_jelly_s01..s03`, `sfx_bumper_jelly_h01..h04`, aquatic accents on flippers/nudge/launch/VUK/hole_out/spinner |
| `abyss_omni_targets_drops` | `gemini-omni-1.2-flash` | 2026-12-24 | Steel pinball hitting brass-rimmed plastic drop targets and metallic carnival standup targets, soft to hard | `sfx_jaw_drop_s01..s02`, `sfx_jaw_drop_h01..h03`, `sfx_ride_standup_s01..s02`, `sfx_ride_standup_h01..h04`, right-flipper brass resonance |
| `abyss_omni_spinners_rollovers` | `gemini-omni-1.2-flash` | 2026-12-24 | Rapid metal pinball spinner blade whirring and delicate spring-wire lane rollover micro-switch ticks | `sfx_spinner_starfish_01..04`, `sfx_rollover_tick_01..03` |
| `abyss_omni_captive_prism` | `gemini-omni-1.2-flash` | 2026-12-24 | Heavy steel pinball slamming faceted crystal glass prism inside brass corridor | `sfx_captive_prism_s01..s02`, `sfx_captive_prism_h01..h03`, crystal glint layers on upper flipper/spinner/rollover/combo/voltage/skill_shot/mode_complete/mystery/ball_saved/extra_ball/kraken_hit/game_over |
| `abyss_omni_plunger_vuk_kickback` | `gemini-omni-1.2-flash` | 2026-12-24 | Brass spring plunger + hydro-jet launch, underwater hydro-geyser VUK cannon blast, saucer eject pop, solenoid kickback slam | `sfx_launch_01..02`, `sfx_geyser_vuk_01..02`, `sfx_hole_out_01..02`, `sfx_save_post_kickback_01..02` |
| `abyss_omni_anglerfish_maw` | `gemini-omni-1.2-flash` | 2026-12-24 | Victorian submarine brass-and-iron hinged anglerfish jaw hydraulic creak, iron-jaw chomp, pneumatic ball-lock capture clunk | `sfx_maw_jaw_open_01`, `sfx_ball_lock_01..02`, brass hull resonance on left flipper/nudge |
| `abyss_omni_kraken_tower` | `gemini-omni-1.2-flash` | 2026-12-24 | Riveted brass submarine iris hatch hydraulic rise, steel ball striking resonant bronze submarine bell soft-to-hard, pneumatic hatch seal | `sfx_kraken_spire_rise_01`, `sfx_kraken_spire_hit_s01..s02`, `sfx_kraken_spire_hit_h01..h04`, `sfx_kraken_spire_lower_01`, brass accents |
| `abyss_omni_ticket_ferris_orbit` | `gemini-omni-1.2-flash` | 2026-12-24 | Antique brass carnival ticket punch + service bell ding, pneumatic Ferris diverter latch + ratchet, high-speed orbit rail zip | `sfx_ticket_booth_01..02`, `sfx_ferris_diverter_01..03`, `sfx_left_orbit_01/03`, bell accents |
| `abyss_omni_nudge_tilt_drain` | `gemini-omni-1.2-flash` | 2026-12-24 | Wooden pinball cabinet nudge thuds, tilt-bob warning clink + buzzer, electromechanical relay power-down, underwater drain vortex + metal outhole clunk | `sfx_nudge_01..03`, `sfx_tilt_warn_01..02`, `sfx_tilt_01`, `sfx_drain_01`, bubble accents |
| `abyss_omni_orbit_ramp_whoosh`, `abyss_omni_loop_ramp`, `abyss_omni_loop_wireform`, `abyss_omni_loop_wireform_v2` | `gemini-omni-1.2-flash` | 2026-12-24 | Continuous close-mic steel pinball gliding on glossy wood, translucent acrylic ramps, and twin chrome wireform rails | `loop_playfield_glide.wav`, `loop_abyss_chute.wav`, `loop_coaster_chute.wav`, `loop_wireform_return.wav`, ramp/orbit/launch/VUK rush layers |
| `abyss_lyria_ramps_combos` | `lyria-4` | 2026-12-24 | Isolated D Dorian / D Major ascending marimba, celesta, glass harp, and fairground steam-calliope flourishes | `sfx_left_orbit_01..02`, `sfx_ramp_abyss_01..03`, `sfx_ramp_coaster_01..03`, `sfx_combo_chime_03`, `sfx_voltage_up_02` |
| `abyss_lyria_fanfares_big` | `lyria-4` | 2026-12-24 | Bold Victorian seaside big-band brass, glockenspiel, and carnival arcade fanfare stingers | `sfx_ball_lock_01..02`, `sfx_skill_shot_01..02`, `sfx_mode_complete_02`, `sfx_extra_ball_01`, `sfx_jackpot_01..03` |
| `abyss_lyria_modes_mystery` | `lyria-4` | 2026-12-24 | Whimsical deep-sea Victorian fairground calliope, brass, harp, and carousel jingles | `sfx_ticket_booth_01..02`, `sfx_ferris_diverter_01..02`, `sfx_mode_start_01..02`, `sfx_mode_complete_01`, `sfx_mystery_01..02` |
| `abyss_lyria_saves_sad` | `lyria-4` | 2026-12-24 | Heroic rescue brass swell, descending muted trombone sigh, ominous submarine tuba, Victorian minor curtain cadence | `sfx_kraken_spire_rise_01`, `sfx_mode_timeout_01`, `sfx_ball_saved_01`, `sfx_tilt_warn_01`, `sfx_tilt_01`, `sfx_drain_01`, `sfx_game_over_01` |
| `abyss_lyria_glass_crystals` | `lyria-4` | 2026-12-24 | Solo close-mic glockenspiel, celesta, glass harmonica, vibraphone, and handbell strikes | `sfx_upper_flipper_01..03`, `sfx_spinner_starfish_01..04`, `sfx_rollover_tick_01..03`, `sfx_captive_prism_h01..h03`, `sfx_save_post_kickback_01..02`, `sfx_left_orbit_03`, `sfx_ferris_diverter_03`, `sfx_combo_chime_01..02`, `sfx_voltage_up_01` |
| `abyss_lyria_brass_hits` | `lyria-4` | 2026-12-24 | Isolated punchy big-band brass stabs and deep nautical brass swells | `sfx_maw_jaw_open_01` |
| `abyss_vo_*` (15 active callouts; 4 superseded test/v1 takes archived outside git) | `gemini-3.8-flash-tts` (`Charon` voice) | 2026-12-24 | Charismatic Octopus Ringmaster deep-sea fairground announcer callouts | `vo_table_start`, `vo_skill_shot`, `vo_ball_locked`, `vo_maw_multiball`, `vo_ferris_multiball`, `vo_showdown`, `vo_wizard_finale`, `vo_jackpot`, `vo_super_jackpot`, `vo_grand_combo`, `vo_kraken_rise`, `vo_extra_ball`, `vo_ball_saved`, `vo_tilt`, `vo_game_over` |

---

## 8. Abyss Carnival v6 (Surgical Painting Polish, Zero Chrome Balls on Backglass, Complete 96-Moment 120 Hz Choreography & Shot Tune)

Generated via Paid Gemini API (`gemini-nano-banana-3`, `thinkingLevel: HIGH`, Paid Gemini API Additional Terms of Service `https://ai.google.dev/terms`). All v6 masters are stored externally outside git and consumed via `--masters-dir`.

| Tag | External File | Model | Spec | Pixels | Date (Local) | Status | SHA-256 |
|---|---|---|---|---|---|---|---|
| `abyss_deck_unlit_v5e` | `deck_unlit_v5e.jpg` | `gemini-nano-banana-3` | 4K (2:3) | 3328x4992 | 2026-12-24 17:15 | **used** | `4a24d05820c86c038ef07da27c543abd7d304041b9cdb5a657d79fb7ae3f61ca` |
| `abyss_deck_lit_v5e` | `deck_lit_v5e.jpg` | `gemini-nano-banana-3` | 4K (2:3) | 3328x4992 | 2026-12-24 17:15 | **used** | `2516a499e1440fba6bb4a3f8c4342a0d2a62f87bb054f88b05518b20e6a17695` |
| `abyss_backglass_v3` | `backglass_master_v3.jpg` | `gemini-nano-banana-3` | 4K (4:3) | 4672x3504 | 2026-12-24 17:15 | **superseded/ref** | `e4d915815edc9cd5e9220fa3efa64db0c737fed9f293748720f5423b772c5974` |
| `abyss_backglass_v3b` | `backglass_master_v3b.jpg` | `gemini-nano-banana-3` | 4K (4:3) | 4672x3504 | 2026-12-24 18:41 | **used** | `35f662aae7492d4d04fc4ac74ac685a2c8944f269721bcddacf893cd3288131e` |

### v8 / v8.2 Second-Pair-of-Ears Audio Critic Settlement Retakes (`audio/`, 2026-12-24)

| AI Master Take Tag | Model | Date | SHA-256 (48 kHz WAV) | Prompt / Material Summary | Exported `audio/` WAVs |
|---|---|---|---|---|---|
| `abyss_music_multiball_v2` | `lyria-4` | 2026-12-24 | `138794a9da0ebd9172450d5f304ed94a3dc71a15f752b3757847d402fdb01f3d` | 150 BPM E Minor 64-beat Victorian deep-sea big-band brass, steam calliope, circus timpani, marimba, upright bass (`-13.0 LUFS`, `jump=0.0000`) | `music_multiball.wav` |
| `abyss_omni_smooth_roll_v3` | `gemini-omni-1.2-flash` | 2026-12-24 | `120755a13f77a44f27dc8a4a6fd13d20e0bfb9fa6788f0d966599fa39b070486` | Silky glassy-smooth continuous pinball rolling on polished clearcoat wood & clear acrylic tube | `loop_playfield_glide.wav`, `loop_abyss_chute.wav`, `loop_coaster_chute.wav`, `loop_wireform_return.wav` |
| `abyss_omni_mech_fix_v3` | `gemini-omni-1.2-flash` | 2026-12-24 | `b2958c6a0ec7d939c30ef9cc82cd8119f835be65b114a168f8c8adbe67a8e08c` | Pressurized submarine pneumatic air-valve release + brass hatch seal thud, smooth chute airflow sheen, clean trough clunk | `sfx_kraken_spire_lower_01.wav`, `sfx_drain_01.wav`, `sfx_mode_timeout_01.wav`, smooth air sheen on loops |
| `abyss_vo_wizard_v2` | `gemini-3.8-flash-tts` (`Charon`) | 2026-12-24 | `0dfae14d3a34abd9e5c45b5316644dda4f4c3820c05c755281b606da23d2e23b` | Smooth flowing ringmaster callout (*"It's the Grand Abyssal Finale!"*) | `vo_wizard_finale.wav` |
| `abyss_omni_maw_vuk_v4` | `gemini-omni-1.2-flash` | 2026-12-24 | `3281deb940a5b159e475f333f12a38034bcb16b1ad5e768af0f7276a0b6fd2ec` | Heavy brass submarine vault door latch unlocking with smooth hydraulic groan; two isolated pressurized underwater geyser cannon VUK blasts with punchy solenoid thump and rushing water-jet whoosh | `sfx_maw_jaw_open_01.wav`, `sfx_geyser_vuk_01.wav`, `sfx_geyser_vuk_02.wav` |
