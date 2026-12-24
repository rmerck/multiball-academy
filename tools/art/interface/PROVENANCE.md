# Global Interface Redesign: Provenance & Licensing Record

Records every generated image for the two global interface directions (`direction_a_arcade_palace` and `direction_b_synthwave_prism`).

## Tooling & License Terms

- **Paid Gemini API (`gemini-nano-banana-3`, `4K`, `thinkingLevel: HIGH`)**: Used for both 4K UI style bibles and both 4K title frames under Google's Paid Gemini API Additional Terms of Service (`https://ai.google.dev/terms`).
- **Typography & Mockups (`make_direction_mockups.py`)**: All mockup text, LED dot-matrix marquees, buttons, meters, and HUD readouts are rendered cleanly by script using SIL Open Font License fonts committed in `tools/art/sources/fonts/` (`RussoOne-Regular.ttf`, `Audiowide-Regular.ttf`, `Silkscreen-Regular.ttf`).
- **Originality audit**: All four 4K masters were visually inspected. Zero text, logos, brands, or third-party marks appear.

## Generated Images

| # | Tag | Status | Role / Target | Model | Spec | True Size | Date (Local) | SHA-256 |
|---|---|---|---|---|---|---|---|---|
| 1 | `ui_dir_a_sb_4k` | **used** | `directions/direction_a_arcade_palace/masters/style_bible.jpg` — 4K Direction A UI style bible | `gemini-nano-banana-3` | 4K (4:5) | 3634x4544 | 2026-12-24 11:58:06 | `98baf6b2ef9b92fe18de078393c69439c90e6cec369316fc1060e5ff28f7d996` |
| 2 | `ui_dir_b_sb_4k` | **used** | `directions/direction_b_synthwave_prism/masters/style_bible.jpg` — 4K Direction B UI style bible | `gemini-nano-banana-3` | 4K (4:5) | 3634x4544 | 2026-12-24 11:58:34 | `5f38a1e9b1b0fc17cc30af8a6d4e8b4d9663e1c367368c01bdaf4e7234aaec28` |
| 3 | `ui_dir_a_title_4k` | **used** | `directions/direction_a_arcade_palace/masters/title_backdrop.jpg` — 4K Direction A title frame | `gemini-nano-banana-3` | 4K (4:3) | 4672x3504 | 2026-12-24 12:00:48 | `4c83cce7fce4a764fe462072d9b652c7ba4d7dc4ed7dccfe4272e23454acdb21` |
| 4 | `ui_dir_b_title_4k` | **used** | `directions/direction_b_synthwave_prism/masters/title_backdrop.jpg` — 4K Direction B title frame | `gemini-nano-banana-3` | 4K (4:3) | 4672x3504 | 2026-12-24 12:00:48 | `d82075d076b8f80eb31f4ae36117345b00b5276526b2c4691429a1f5142f8891` |

## Verbatim Prompts

### 1. `ui_dir_a_sb_4k` (used)

```text
Create a breathtaking, ultra-glossy, maximalist 4:5 vertical UI art-direction style bible sheet for "Direction A: Arcade Grand Palace" — a sumptuous early-1990s flagship pinball hall & jukebox-marquee game interface system designed to host multiple vivid arcade pinball worlds (deep-sea carnival, volcanic candy foundry, rooftop rock concert, night flight school).

RENDERING FINISH: Pure lineless photorealistic pre-rendered 3D chrome, gleaming gold-brass marquee hardware, glossy candy-colored translucent arcade pushbuttons, incandescent warm-gold marquee bulbs, blazing glass neon tubes, rich deep royal-sapphire smoked glass wells (#090D2B), sparkle lens flares, volumetric bloom, and crisp cast shadows. Strict consistent upper-left key light everywhere. ZERO black ink outlines, ZERO flat minimalism!

COMPOSITION ZONE BY ZONE (4:5 vertical UI kit showcase, zero empty space, ZERO TEXT OR LETTERS):
- TOP 34% (Grand Marquee Crest & Title Frame): An opulent sweeping chrome-and-gold arcade marquee header plaque ringed with glowing incandescent carnival-gold bulbs (#FFC828) and blazing double glass neon tubes in electric cyan (#00F0FF) and hot arcade magenta (#FF1E8E), framing a sleek beveled deep sapphire-black glass center display well (completely blank inside, ready for scripted logo lettering), flanked by sculptural chrome winged pinball bumpers and gleaming steel balls.
- MIDDLE 34% (HUD Score Well, Meters & Dialog Card Bezel):
  - Left: A luxurious recessed smoked-sapphire arcade score display housing framed in heavy mirror-chrome with corner hex rivets, glowing amber-gold LED dot-matrix glass sheen (blank of numbers/text), and an adjacent glossy multi-segment neon turbo boost bar (glowing emerald -> gold -> magenta) plus 7 round jewel mission-status lamps.
  - Right: An ornate nine-slice arcade dialog window bezel made of riveted royal-navy enamel, chamfered mirror-chrome rails, warm-gold corner medallions, and subtle cyan/magenta neon edge lighting.
- BOTTOM 32% (Tactile Arcade Pushbutton & Flipper Pad Kit):
  - A curated row of 5 mouthwatering glossy 3D illuminated candy-plastic arcade buttons (unlabeled, blank translucent faces ready for scripted text): radiant emerald-teal (normal), hot arcade magenta (pressed/sunk), gleaming golden-amber (giant LAUNCH button with glowing ring), deep orchid-violet (nudge arrows bezel), and neutral brushed-silver chrome (tintable template button), plus two sleek sculpted chrome-and-aqua tactile touch flipper pads and 6 glowing color-palette glass orbs (#090D2B, #FFC828, #FF1E8E, #00F0FF, #22E89B, #E8F4FF).

STRICT CONSTRAINTS: 100% original UI hardware design. ABSOLUTELY NO text, NO words, NO letters, NO numbers, NO digits, NO logos, NO recognizable arcade brands, NO comic outlines, NO watermarks. Keep every button face and glass well spotless of text.
```

### 2. `ui_dir_b_sb_4k` (used)

```text
Create a breathtaking, ultra-glossy, maximalist 4:5 vertical UI art-direction style bible sheet for "Direction B: Hyper-Chrome Synthwave Prism" — an explosive early-1990s liquid-chrome laser-arcade cockpit interface crafted from chamfered holographic prism-acrylic, wet mirror-chrome, and blazing neon laser-grid geometry designed to host multiple vivid pinball worlds.

RENDERING FINISH: Pure lineless photorealistic ray-traced 3D liquid-chrome sculpture, thick beveled candy-translucent smoked-violet and prism-glass acrylic plates (#12072B) with rainbow chromatic edge refraction, intense ultraviolet (#9D00FF), laser-turquoise (#00FFD1), plasma-coral (#FF2E7E), and high-voltage lemon (#FFE600) light pipes, dazzling anisotropic lens flares, holographic star-glitter dust, and deep layered cast shadows. Strict consistent upper-left key light. ZERO black ink outlines, ZERO plain flat panels!

COMPOSITION ZONE BY ZONE (4:5 vertical UI kit showcase, zero empty space, ZERO TEXT OR LETTERS):
- TOP 34% (Holographic Prism Marquee Header): An angled, ultra-sleek razor-chamfered liquid-chrome & translucent prism-acrylic arcade crest pulsing with internal laser-turquoise (#00FFD1) and plasma-coral (#FF2E7E) edge-lit neon tubing, framing a wide dramatic dark-obsidian holographic glass banner zone (completely blank inside for scripted title typography), accented with sparkling star-flares and mirror-chrome geometric pinball chevrons.
- MIDDLE 34% (Prism HUD Cockpit & Glass Dialog Frame):
  - Left: A futuristic 1990s-arcade recessed dark-crystal HUD module built from thick chamfered smoky-violet acrylic with glowing rainbow-prism beveled edges, sleek glowing segmented plasma power meter (turquoise -> electric lemon -> plasma pink), and 7 faceted diamond-cut mission jewel pips (blank glass well, zero digits/letters).
  - Right: A bold chamfered octagonal-corner holographic glass dialog card frame with wet mirror-chrome corner clamps, glowing neon-cyan inner light-piping, and shimmering translucent refractive depth.
- BOTTOM 32% (Sculpted Neon-Crystal Control Deck Kit):
  - A crisp showcase row of 5 beveled glossy translucent crystal arcade pads (blank unlabeled faces ready for scripted labels): glowing laser-turquoise pad, fiery plasma-coral pressed pad, high-voltage electric-lemon LAUNCH prism pad with double neon halo, electric-ultraviolet nudge pad, and clean silver-prism tintable template button, plus twin angled translucent neon flipper triggers and 6 glowing iridescent palette spheres (#12072B, #9D00FF, #00FFD1, #FF2E7E, #FFE600, #E6F4FF).

STRICT CONSTRAINTS: 100% original UI design. ABSOLUTELY NO text, NO words, NO letters, NO numbers, NO digits, NO logos, NO recognizable franchises or brands, NO comic outlines, NO watermarks. Keep every button face and display glass completely free of text.
```

### 3. `ui_dir_a_title_4k` (used)

```text
Create an opulent, dazzling 4:3 widescreen decorative arcade-hall title frame artwork for "Direction A: Arcade Grand Palace" — matching the EXACT gleaming chrome, incandescent gold marquee bulbs, hot-magenta (#FF1E8E) and electric-cyan (#00F0FF) glass neon tubes, and deep royal-sapphire (#090D2B) luxury pinball palace aesthetic of the attached Style Bible reference image.

COMPOSITION (4:3 widescreen frame — ZERO TEXT):
- Center 68% is a grand open dark-sapphire arched showcase window (so the live pinball table & crisp scripted menu overlay cleanly in the center).
- Framing the top arch and left/right cabinet columns in jaw-dropping glossy 3D depth: gleaming mirror-chrome art-deco-meets-1990s-arcade pillars wrapped in spiraling electric-cyan and hot-magenta neon tubes, rows of glowing warm incandescent gold marquee bulbs along the upper crown, sculptural chrome pinball bumper ornaments, floating mirror-steel pinballs catching dazzling starburst lens flares, shimmering metallic glitter confetti, and dramatic purple-blue arcade hall light shafts!
- Strict upper-left lighting, pure lineless photoreal 3D + early-1990s airbrush sheen, ZERO black comic outlines.

STRICT CONSTRAINTS: 100% original art. ABSOLUTELY NO text, NO words, NO letters, NO numbers, NO logos, NO watermarks. Keep the central arched window smooth deep indigo-sapphire so live game art and UI buttons read effortlessly.
```

### 4. `ui_dir_b_title_4k` (used)

```text
Create an explosive, hyper-saturated 4:3 widescreen decorative arcade-cockpit title frame artwork for "Direction B: Hyper-Chrome Synthwave Prism" — matching the EXACT chamfered wet liquid-chrome, beveled translucent holographic prism-acrylic, ultraviolet (#9D00FF), laser-turquoise (#00FFD1), plasma-coral (#FF2E7E), and electric-lemon (#FFE600) neon aesthetic of the attached Style Bible reference image.

COMPOSITION (4:3 widescreen frame — ZERO TEXT):
- Center 68% is a dramatic open deep midnight-violet (#12072B) chamfered holographic portal window (so the live pinball playfield & crisp scripted menu overlay effortlessly in the center).
- Framing the top crown and left/right borders in dazzling glossy 3D depth: sweeping angled liquid-chrome laser-arcade wings, thick glowing translucent prism-glass fins refracting rainbow neon edges, crisscrossing laser-turquoise and ultraviolet light beams, sparkling holographic stardust, subtle receding glowing synthwave perspective grid lines in the deep corners, and gleaming mirror-chrome pinball spheres catching sharp star-burst lens flares!
- Strict upper-left lighting, pure lineless ray-traced 3D + lush early-1990s chrome airbrush finish, ZERO black comic outlines.

STRICT CONSTRAINTS: 100% original art. ABSOLUTELY NO text, NO words, NO letters, NO numbers, NO logos, NO watermarks. Keep the central portal cleanly dark violet-indigo for live game & UI readability.
```
