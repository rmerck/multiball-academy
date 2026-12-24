# Molten Sugar Kingdom: Image Provenance

Every generated image for this table (used, reference-only, and rejected) is recorded here with its exact prompt, model, date, pixel size, and SHA-256 hash. Masters marked **used** are committed untouched in `masters/`.

## Generation tooling

- **Large paintings** (style bible, `background`, `background_lit`, `backglass`, `title`, device surrounds): Google Paid Gemini API (`gemini-nano-banana-3`), `thinkingLevel: HIGH`, `4K` for finals and `2K` for drafts.
- **Toys, hardware, and cutouts**: Antigravity built-in `image-generator` (backend `gemini-nano-banana-3`, native RGBA PNG).
- **Originality review**: Every generated image is visually inspected before acceptance for text, logos, brands, real landmarks, and resemblance to third-party characters or marks. All fonts used in exported overlays are SIL OFL fonts from `tools/art/sources/fonts`.

## Generated images

| # | Tag / File | Status | Role / Notes | Model | Size | Pixels | Date (Local) | SHA-256 |
|---|---|---|---|---|---|---|---|---|
| 1 | `sugar_sb_v1_2k` | **rejected** | style bible 2K draft v1 (gummy workers too generic; superseded by v2 -> 4K) | `gemini-nano-banana-3` | 2K (4:5) | 1817x2272 | 2026-12-24 10:42:10 | `5f8c3853d683fc16ce0f4807bf71ab65e0814c56678d60c13c2e7374fbd72860` |
| 2 | `sugar_sb_v2_2k` | **unused (ref)** | style bible 2K draft v2 (winning composition; used as refinement ref for 4K final) | `gemini-nano-banana-3` | 2K (4:5) | 1817x2272 | 2026-12-24 10:42:14 | `33b85c105d73a78d6cb293a0ce91d91385aa87c96ca62d44aeceda86a0a3ba59` |
| 3 | `masters/style_bible.jpg` | **used** | masters/style_bible.jpg — approved 4K style bible (reference for all table art) | `gemini-nano-banana-3` | 4K (4:5) | 3634x4544 | 2026-12-24 10:44:49 | `57a1fb7fc2c0963b9f65a761a2d9708790605dd1694a62616ea4578ca4b848e1` |

## Prompts (verbatim)

### 1. `sugar_sb_v1_2k` (rejected)

```text
An explosive, hyper-saturated, ultra-glossy 4:5 vertical art-direction style bible sheet for an original maximalist arcade pinball table themed "Molten Sugar Kingdom" — a roaring royal candy foundry built inside the blazing magma chamber of an erupting sugar volcano.

RENDERING FINISH (CRITICAL): Lineless, lush, painterly early-1990s airbrushed arcade cabinet and backglass illustration fused seamlessly with hyper-glossy photorealistic pre-rendered 3D toy sculpture — ZERO black ink outlines, ZERO comic-book lineart, ZERO flat cartooning! Every surface glistens with wet syrupy candy glaze, faceted crystalline rock-sugar refractions, spun mirror-copper and molten gold metal, glowing candy-colored translucent acrylic plastics, blazing neon heat tubes, sparkling edible-glitter dust, dramatic lens flares, intense fiery bloom, and deep cast shadows. Strict consistent key light from the upper left throughout every object, amplified by scorching volcanic orange-gold bounce light from below.

COMPOSITION ZONE BY ZONE (overstuffed edge to edge, zero empty space):
- UPPER 62% (Hero World & Centerpiece Showcase): A volcanic confectionery palace crammed wall-to-wall with gleaming machinery, roaring caramel magma, and glossy candy sculptures set against deep volcanic obsidian-plum (#1E0810) and roasted dark-cocoa (#3A0E18) caldera shadows for scorching light-and-dark contrast. Center-right towers the focal sculpted 3D centerpiece toy: KING CARAMEL, a colossal, mischievous-fierce crystallized-amber (#FF8800) and electric hot-pink (#FF1E8E) rock-candy golem built from glossy faceted translucent sugar boulders wearing an ornate jeweled molten-gold crown; blazing glacial-mint turquoise (#00E5CC) plasma light erupts from glowing fissures between its breakaway crystal armor plates and articulated fists. Upper-left boils THE ERUPTING CAULDRON: a massive riveted burnished-copper volcanic candy kettle overflowing with churning incandescent lava-orange (#FF4D00) and zesty lemon-yellow (#FFE600) molten taffy, sending up iridescent translucent sugar bubbles, golden spark showers, and cradling gleaming silver pinballs in glowing magma rings. Swooping across the cavern in deep 3D layers are glossy twisted black-cherry and hot-pink braided licorice wire-form ramps and a translucent glowing lemon-amber glass taffy chute pouring luminous syrup. Crowding the lower-left and lower-right midground in richly rendered lineless 1990s airbrush & glossy 3D detail: playful translucent ruby-and-lime Gummy-Imp foundry workers in shiny copper goggles hoisting glowing ladles of crystalline sprinkles; bold glazed Gingerbread Knights holding sparkling crimson-and-white peppermint-swirl shields; spinning copper confectionery gear-wheels; and towering jagged glacial-mint turquoise (#00E5CC) and hot-pink rock-candy crystal spires catching dazzling lens flares.
- LOWER 38% (Playfield Hardware, Material & Ball-Contrast Reference Bar beneath a mirror-copper and blazing molten-orange neon horizontal rail): Three richly framed obsidian-cocoa display bays rendered in photorealistic top-down 3D studio gloss with strict upper-left lighting:
  1. Left bay: Three circular pinball pop bumper caps seen straight top-down — ultra-glossy candy-swirled gumball jawbreaker domes (hot pink & cream swirl #FF1E8E, lava orange & zesty lemon swirl #FF4D00/#FFE600, and glacial-mint turquoise & pearl swirl #00E5CC), each mounted in a gleaming riveted copper-chrome bezel with glowing LED under-rings and deep shadows.
  2. Center bay: A curved braided hot-pink licorice wire-form rail and translucent lemon-gold taffy acrylic ramp hovering over a smooth, richly saturated roasted-cocoa obsidian (#2A0C16) painted playfield ball lane edged with warm caramel-orange rim glow (low fine noise, zero white glare on the lane) holding a hyper-reflective mirror-silver steel pinball that pops with unmistakable clarity, flanked by glowing faceted gumdrop and sugar-crystal lamp inserts (lemon yellow, hot pink, lava orange, glacial turquoise) and a blazing molten-orange crystal flasher dome with starburst bloom.
  3. Right bay: A sculpted glossy triangular pinball slingshot acrylic plastic featuring lineless airbrushed gingerbread knight and spinning peppermint gear artwork with gleaming chrome-copper corner posts and hot-pink glow trim, beside six glowing glossy candy-gem palette spheres in #FF4D00, #FF1E8E, #FFE600, #00E5CC, #FFAE38, and #2A0C16.

STRICT ORIGINALITY & CLEANLINESS: 100% original unbranded confectionery, foundry machinery, and characters. ABSOLUTELY NO text, NO words, NO letters, NO numbers, NO logos, NO real candy wrappers or brands, NO trademarked shapes, NO watermarks, NO comic outlines, NO recognizable characters from existing films or games.
```

### 2. `sugar_sb_v2_2k` (unused (ref))

```text
An ultra-maximalist, eye-popping, hyper-saturated 4:5 vertical visual style bible for an original arcade pinball table themed "Molten Sugar Kingdom" — a booming royal candy foundry carved inside an erupting caramel volcano.

RENDERING FINISH (CRITICAL): Lineless early-1990s airbrushed fantasy-arcade painting blended with ultra-glossy ray-traced 3D confectionery models — NO black cartoon outlines, NO cel-shading, NO flat vector illustration! Lush airbrushed specular gradations, syrupy translucent candy plastics, blazing neon magma tubes, riveted spun-copper chrome, sparkling sugar-crystal glitter, explosive lens flares, vivid bloom, and heavy layered 3D shadows. Consistent upper-left studio key lighting on every object, contrasted with incandescent molten under-glow.

COMPOSITION ZONE BY ZONE (packed wall to wall, zero dead areas):
- UPPER 62% (Dramatic Steep High-Angle Pinball World Showcase): Looking down into a roaring subterranean sugar forge illuminated by cascading rivers of glowing lava-orange (#FF4D00) caramel and dazzling mint-turquoise (#00E5CC) crystal caverns against deep roasted-plum (#1A060E) stone vaults. Centerpiece right-of-center stands KING CARAMEL, a towering sculpted crystalline rock-candy golem built from razor-faceted glowing tangerine (#FF6B00) and fuchsia-rose (#FF1E8E) sugar gems crowned with gleaming studded gold, rearing back as crackling turquoise energy blazes through its segmented crystal armor. Upper-left steams THE VOLCANO CAULDRON, an enormous burnished-copper candy vat bubbling with molten lemon-gold (#FFE600) and blazing orange taffy, rimmed by glowing magma rings holding glistening chrome pinballs and belching translucent rainbow-sheen caramel bubbles. Interweaving overhead are glossy hot-pink and deep-cherry braided licorice wire ramps, gleaming translucent amber candy chutes, and giant rotating copper peppermint gears. Filling the lower foreground flanks: mischievous glowing translucent Gummy-Imps in shiny brass foundry helmets pouring buckets of sparkling candy gems, fearless frosted Gingerbread Knights bearing glossy swirled shields, chocolate-bar foundry gates, and clusters of electric-turquoise sugar stalagmites drenched in glitter and bloom.
- LOWER 38% (Photoreal Top-Down Pinball Hardware & Material Bar beneath a gleaming braided copper-and-neon divider):
  - Four crisp straight top-down 3D hardware pieces: hot-pink swirled gumball bumper cap, zesty lemon-tangerine swirled gumball bumper cap, glacial-turquoise swirled gumball bumper cap (all in riveted mirror-copper bezels with glowing rings), and a glowing faceted amber-orange flasher dome.
  - Beside them: a gleaming red-and-white glossy peppermint-pinwheel spinner blade, a translucent glowing strawberry-pink candy ramp bend with copper track rails, a vibrant lineless airbrushed slingshot plastic with chrome bolts, and a smooth saturated obsidian-burgundy (#260A14) playfield lane swatch holding a sparkling mirror-silver steel pinball framed by glowing faceted jewel inserts — demonstrating vivid candy warmth alongside razor-sharp steel ball readability.

PALETTE: Lava orange (#FF4D00), hot taffy pink (#FF1E8E), zesty lemon (#FFE600), glacial-mint turquoise (#00E5CC), burnished copper-gold (#FFAE38), deep obsidian-plum (#1A060E).

STRICT ORIGINALITY & CLEANLINESS: 100% original unbranded art. ABSOLUTELY NO text, NO words, NO letters, NO numbers, NO logos, NO candy brand marks, NO watermarks, NO comic lineart, NO characters resembling any existing movies or video games.
```

### 3. `sugar_style_bible_4k` (used) (edited from ref `sugar_sb_v2_2k.jpg`)

```text
Upgrade and re-render the attached "Molten Sugar Kingdom" style bible image at ultra-crisp 4K final quality, keeping the EXACT same rich composition, zone layout, boiling copper cauldron with locked steel pinballs, King Caramel rock-candy golem, peppermint gear wheels, braided hot-pink licorice track, hard-hatted mischievous candy-imps pouring sprinkles at the chocolate gates, gingerbread knights, glowing playfield inserts, copper-and-neon braided divider bar, and bottom hardware showcase — while dramatically elevating the rendering finish to pure maximalist 1990s arcade pinball perfection:

CHANGE ONLY THE RENDERING FINISH, MATERIAL REALISM, AND LIGHTING DEPTH (keep the layout and elements intact):
1. REMOVE ALL BLACK INK OUTLINES AND COMIC-BOOK CONTOUR LINES completely. Replace every dark contour line with photorealistic lineless 3D form modeling, gleaming wet specular bevels, glowing edge-rim light, crystalline refraction, and lush seamless early-1990s airbrush paint gradients.
2. PUSH MATERIALS TO PHOTOREALISTIC GLOSSY 3D CONFECTIONERY + AIRBRUSHED EXCESS:
   - Transform KING CARAMEL into breathtaking real sculpted translucent faceted amber (#FF8800) and hot-pink (#FF1E8E) rock-candy crystals with sparkling internal refraction, radiant glacial-mint turquoise (#00E5CC) plasma energy blazing through the cracks between its breakaway crystal armor plates, and a heavy mirror-polished jewel-studded gold crown catching bright lens flares.
   - Render THE VOLCANO CAULDRON in gleaming hammered burnished mirror-copper and riveted dark iron overflowing with wet, syrupy, incandescent lava-orange (#FF4D00) and lemon-gold (#FFE600) molten caramel, iridescent glossy sugar bubbles, fiery spark showers, and mirror-chrome pinballs gleaming inside the molten rings.
   - Make the braided pink-and-cherry licorice rails look like wet, extruded glossy glazed candy-wire and real translucent glowing strawberry-amber acrylic ramps with sparkling sugar-crystal glitter dust in the air.
   - Render the candy-imps as adorable glossy translucent ruby-and-amber gummy sculptures wearing shiny spun-brass helmets, and the gingerbread knights as crisp glazed 3D sculpted spice-cookies with mirror-glossy peppermint-swirl candy shields, against deep roasted obsidian-plum (#1A060E) cavern shadows for scorching light-and-dark contrast.
   - Render the bottom hardware bar in razor-sharp photorealistic 3D studio gloss: the three top-down swirled gumball pop bumper caps (hot pink, zesty lemon-orange, glacial turquoise) must look like real hyper-glossy hard-enamel jawbreaker glass domes inside riveted mirror-copper bezels; the orange faceted flasher dome must blaze like real cut crystal with starburst bloom; the peppermint spinner, translucent pink ramp, glossy slingshot plastic, and mirror-silver steel pinball on the smooth dark roasted-cocoa lane must gleam like real physical arcade parts. Include six small glossy candy-gem palette spheres (#FF4D00, #FF1E8E, #FFE600, #00E5CC, #FFAE38, #1A060E) neatly tucked along the bottom-left edge of the hardware bay.
3. STRICT UPPER-LEFT KEY LIGHT across every single object, amplified by incandescent molten caramel underglow, dazzling starburst lens flares, crystal sparkle, and deep cast shadows.

STRICT CONSTRAINTS: Keep 100% original unbranded confectionery and characters with ABSOLUTELY NO text, NO words, NO letters, NO numbers, NO logos, NO candy brand marks, NO watermarks, NO comic outlines.
```
