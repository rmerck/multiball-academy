# Table A: Gemini masters (builds 4 and 5), provenance

Build 5 is recorded at the end ("Build 5"). Every image the generator made for build 4, in the order it made them, with the request sent, what the tool
reported about the model, the date and the SHA-256 of the file it wrote. Masters marked **used** are committed,
byte for byte as the tool wrote them, in `tools/art/table_a/gemini/masters/` (their hashes are also in
`tools/art/table_a/SHA256SUMS`). Rejected and unused outputs are not in the repository; they are listed here so
the record is complete.

## How they were made

- Tool: the owner's gemini-cli MCP connector, `ask-gemini`, which runs the Antigravity CLI (`agy`) backend; the
  images come from its built-in `generate_image` tool, which wrote each PNG to `~/GitHub/gemini-scratch/b4/` on the
  owner's Mac. One request per image, in the form below; no reference image was given to it.
- Model, as the tool reports it: for every image, "exact image model name not exposed by the `generate_image`
  tool; C2PA metadata reports 'Google Generative AI'". The `ask-gemini` session itself reported its model as
  "Gemini 4 Neon" (2026-12-05 20:20 EST); the owner's first test on 2026-11-15 reported "Gemini 4 Carbon".
- Date: 2026-12-05, 20:22-21:49 EST (the files' modification times on the Mac).
- Files: PNG, 8-bit RGB, with `sRGB`, `eXIf` (resolution and pixel size only) and `pHYs` chunks; no C2PA chunk
  in the PNG. They are sources, like the `.blend` and `.xcf` files: nothing ships as generated. The scripts
  (`gemini/compose.py`, `make_floor.py`) cut each one to an exact shape from `layout_a.json`, grade it to the
  table's brightness limits and draw everything that must sit at an exact place (cups, lights, inserts,
  letters) themselves; the shipped PNGs hold IHDR, IDAT and IEND only.

## Licence and originality

- Google's Gemini API Additional Terms of Service (effective 2026-03-23, https://ai.google.dev/terms): "Google
  won't claim ownership over that content"; Google may generate the same or similar content for others; the user
  is responsible for its use. The connector's Antigravity backend may be covered by Google's consumer terms
  instead; they were not checked separately (owner to confirm).
- Every output was looked at before use. Rejected: three drones (two read as the radiation-hazard trefoil,
  one as a well-known retail bullseye mark). None of the used masters shows text, a logo, an insignia, a
  livery, a character, an aircraft or a real table. Every requested image asked for none of those.
- A second opinion on the finished table (the same connector, asked to review a contact sheet and two
  composites for resemblance, readability and quality; no image made) flagged two pieces carried over from
  phase 1: the sling plastics' wings emblem (read as an aviator's wings badge) and the Pylon's chequered
  cap (read as a well-known eight-segment mark). Both are gone: the plastics carry no emblem, and the Pylon
  is rebuilt from `pylon_v1.png`.
- The only words in the art (HANGAR, MISSION, AFTERBURNER, FLIGHT DECK, RUNWAY, SKYWAY, 36, N) are ours,
  drawn by the scripts with the SIL OFL fonts in `tools/art/sources/fonts`.

## The images

| # | File | Status | Used for | Pixels | Made (EST) | SHA-256 |
|---|---|---|---|---|---|---|
| 1 | `floor_paint_v1.png` | unused | playfield floor painting, first try (tarmac grid and coloured edge glows baked in; v2 used instead) | 896x1120 | 20:22:09 | `909619238b07a0d8f44a1418dcf9325a508bfac5b552e3d8877295272e1eadc6` |
| 2 | `tarmac_v1.png` | used | runway strip surface (make_floor.py) | 1024x1024 | 20:25:42 | `6b1099bd83a863e3b6dadefee0d4a65581038e0ff9693c0db5b5ede57166602a` |
| 3 | `radar_v1.png` | used | radar scope under the jet bumpers (make_floor.py) | 1024x1024 | 20:26:52 | `8aae80b3c3097e1ac784813153d1adb75e12538c08559ad77587bf7c9c77d2b0` |
| 4 | `compass_v1.png` | used | compass medallion at the Air Pocket (make_floor.py) | 1024x1024 | 20:28:38 | `ef09e0c7d2bf15929bbef016e9eacecf1bd841187bc8e7476294fac91caeb0f4` |
| 5 | `drone_v1.png` | rejected | BANDIT drone | 1024x1024 | 20:31:38 | `f3801f4c5505aa68f548a33c652b7b3239c4e5e022279a5d25da5321b8b4c74a` |
| 6 | `jetcaps_v1.png` | used | jet bumper caps, pink / aqua / yellow (compose.py) | 1376x768 | 20:33:21 | `81bfabeefc8ca43c424b982f2dfbb07486d0a302713b60cc78a8ab75619bdf6c` |
| 7 | `prop_v1.png` | used in build 4; retired in build 5 (replaced by `prop_v2.png`, removed from the repository) | Prop Wash turntable (compose.py) | 1024x1024 | 20:34:51 | `6d27feacbcfff6a0d8108df331575d2c72b45d1c921f7e10d9f2e5d97344928c` |
| 8 | `drone_v2.png` | rejected | BANDIT drone | 1024x1024 | 20:37:00 | `59797ad8502953043985128829bde03c91d98e990d250fa6c3bee55eed4cc59e` |
| 9 | `deckplate_v1.png` | used | Flight Deck plate surface (compose.py) | 768x1376 | 20:38:18 | `39b473f325d84b51fef5b1cca58420152c0d1ec5a5fbd3cd8d4756aac69818dc` |
| 10 | `armour_v1.png` | used | BANDIT armour plates (compose.py) | 1024x1024 | 20:39:25 | `d6c3940237fe71647fd1a37d51540e4637cf6361831335438b2cdb9f4d2980d0` |
| 11 | `drone_v3.png` | rejected | BANDIT drone | 1024x1024 | 20:42:56 | `292d809de6faf657a7058527b6725415b160c2317a6b2b9133c3ea70f23b2c6b` |
| 12 | `floor_paint_v2.png` | used | playfield floor painting (make_floor.py) | 896x1120 | 20:44:18 | `eb270a0e1065da3955167b9fe77d6de75737b6a35699ec978a4d4f3e797736b4` |
| 13 | `sling_art_v1.png` | used | slingshot plastics (compose.py) | 896x1200 | 20:46:02 | `d7f7a0b543c7298e93e2ed9696f65a253167d5c2cb3be8e490decaeea0fa53f3` |
| 14 | `drone_v4.png` | used | BANDIT drone hull (compose.py) | 1024x1024 | 20:48:08 | `65fb2475d74606f10aea9cba3b135d0120e566f0da30d701269d0ee676dbd0e0` |
| 15 | `ramp_decal_v1.png` | used | Runway and Skyway ramp decal print (compose.py) | 768x1376 | 20:49:28 | `18a5b40eb0a63d678f39c97e567166abca1568ffd463f62a010ebfff5e069175` |
| 16 | `nameplate_v1.png` | used | nameplates HANGAR, MISSION, AFTERBURNER, FLIGHT DECK (compose.py; lettering is ours) | 1376x768 | 20:52:06 | `ff51642517a2f08c982937b5af74f2c6ad91300b622938d682551373575dc52f` |
| 17 | `acrylic_v1.png` | used | clear-plastic reflections and scratches on the ramps (compose.py) | 768x1376 | 20:53:23 | `b445ce91a843f0b77559ef351653a70e02bbd899e3ca96e5baffd00303367add` |
| 18 | `pylon_v1.png` | used | Pylon pop-up (compose.py); replaces phase 1's chequered cap, which read like a well-known eight-segment mark | 1024x1024 | 21:48:53 | `cdbebd39ac2d2bb656e56533f7fff72914088e302cbca83d4aabd376e304d1f4` |

## The requests, verbatim

(The save path in each request is shown with the home directory as `~`.)

### 1. floor_paint_v1.png (unused)

```text
Use your image generator to create ONE image and save it as a PNG file at ~/GitHub/gemini-scratch/b4/floor_paint_v1.png . Do not ask questions and do not create any other file. When done, reply with one line: the saved path, the image size in pixels, and the exact name of the image model that made it.

Image: portrait, 4:5 aspect ratio, as many pixels as you can. Artwork for the printed floor of an original 1990s-style pinball table themed as a flight school at night, seen straight down from above. Hand-airbrushed 1990s pinball playfield painting with a pre-rendered 3D finish: in the upper half, soft banks of clouds seen from above, lit by moonlight with violet and teal rim light, a few faint stars between them; through the middle the clouds thin out; the lower half is a dark night airfield ground: smooth dark tarmac panels with subtle painted seams and very faint grid lines, soft airbrushed glows in deep magenta and teal near the left and right edges. Palette: midnight navy, indigo, violet, teal, a touch of magenta. Very dark overall: most of the picture near-black navy, highlights sparse and soft, smooth gradients, low detail, no hard edges. Absolutely no text, letters, numbers, logos, insignia, flags, aircraft, vehicles, buildings, people, characters, lamps, light bulbs, round lights, arrows, runways or pinball parts. No border, no frame, no vignette frame.
```

### 2. tarmac_v1.png (used)

```text
Use your image generator to create ONE image and save it as a PNG file at ~/GitHub/gemini-scratch/b4/tarmac_v1.png . Do not ask questions and do not create any other file. When done, reply with one line: the saved path, the image size in pixels, and the exact name of the image model that made it.

Image: square, as many pixels as you can. A seamless, tileable texture seen straight down: dark asphalt runway tarmac at night, fine grey aggregate, a few faint hairline cracks and tar-sealed repair seams, very subtle worn patches, a slight cool blue tint. Even, flat lighting, no shadows, no perspective, no vignette, edges that wrap seamlessly. Very dark: charcoal navy overall. Absolutely no painted lines, markings, text, letters, numbers, logos, lights or objects.
```

### 3. radar_v1.png (used)

```text
Use your image generator to create ONE image and save it as a PNG file at ~/GitHub/gemini-scratch/b4/radar_v1.png . Do not ask questions and do not create any other file. When done, reply with one line: the saved path, the image size in pixels, and the exact name of the image model that made it.

Image: square, as many pixels as you can. Seen straight down: a round 1990s pre-rendered 3D cockpit radar scope set flush into a dark floor. A perfectly circular dark glass screen, centred and filling most of the square, deep teal-green phosphor glow, four faint concentric range rings, a soft radar sweep wedge with a fading trail, a few tiny dim blips, a thin dark gunmetal bezel round the edge. Pure flat black outside the circle. Dark overall with a soft glow and no harsh highlights. Absolutely no text, letters, numbers, logos, insignia or symbols.
```

### 4. compass_v1.png (used)

```text
Use your image generator to create ONE image and save it as a PNG file at ~/GitHub/gemini-scratch/b4/compass_v1.png . Do not ask questions and do not create any other file. When done, reply with one line: the saved path, the image size in pixels, and the exact name of the image model that made it.

Image: square, as many pixels as you can. Seen straight down: a round compass-rose medallion inlaid flush into a dark pinball playfield floor, in a 1990s pre-rendered 3D style. An eight-point star in dark brushed steel and deep teal enamel, a dark ring with fine tick marks round it, a thin worn brass outer ring, a small domed centre. Perfectly circular, centred, filling most of the square; pure flat black outside the circle. Dark, muted and low in contrast (it must stay dim), soft light from the upper left. Absolutely no letters, numbers, text, logos or insignia.
```

### 5. drone_v1.png (rejected)

Rejected: three orange wedges round a central disc read as the radiation-hazard trefoil; flat side down instead of a corner.

```text
Use your image generator to create ONE image and save it as a PNG file at ~/GitHub/gemini-scratch/b4/drone_v1.png . Do not ask questions and do not create any other file. When done, reply with one line: the saved path, the image size in pixels, and the exact name of the image model that made it.

Image: square, as many pixels as you can. One toy seen from directly above (top-down orthographic view), centred: an original hexagonal flying target drone for a 1990s pinball table, rendered in glossy 1990s pre-rendered 3D (ray-traced plastic and chrome). The body is a regular hexagon with one corner pointing straight down, filling about 75% of the square. Cream-white glossy plastic hull with a thick dark navy rubber bumper edge all round; a bold target pattern of three hot-orange triangular wedges alternating with three cream wedges, meeting at the centre; a large glowing hot-pink round sensor eye in the centre inside a polished chrome ring; three small chrome rotor vents near alternate corners; tiny chrome bolts. Soft studio light from the upper left with crisp specular highlights. Background: one flat, even, pure chroma green (#00FF00) with no shadow, no gradient and no floor. Absolutely no text, letters, numbers, logos, insignia, faces or characters.
```

### 6. jetcaps_v1.png (used)

```text
Use your image generator to create ONE image and save it as a PNG file at ~/GitHub/gemini-scratch/b4/jetcaps_v1.png . Do not ask questions and do not create any other file. When done, reply with one line: the saved path, the image size in pixels, and the exact name of the image model that made it.

Image: wide landscape 16:9, as many pixels as you can. Three identical pinball jet bumper caps in one row, evenly spaced, the same size, each seen from directly above (top-down orthographic) and perfectly circular, differing ONLY in the colour of one ring: the left one hot pink, the middle one aqua, the right one sunny yellow. Original design in glossy 1990s pre-rendered 3D, styled like a jet-engine air intake: a polished chrome outer rim; inside it a wide ring of translucent glossy candy plastic in that cap's colour; inside that a dark intake with a turbine fan of fourteen curved chrome blades; a pointed chrome spinner cone at the centre. Soft studio light from the upper left with crisp specular highlights. Background: one flat, even, pure black, no shadows. Absolutely no text, letters, numbers, logos, insignia or brand marks.
```

### 7. prop_v1.png (used)

```text
Use your image generator to create ONE image and save it as a PNG file at ~/GitHub/gemini-scratch/b4/prop_v1.png . Do not ask questions and do not create any other file. When done, reply with one line: the saved path, the image size in pixels, and the exact name of the image model that made it.

Image: square, as many pixels as you can. Seen straight down (top-down orthographic): a round turntable disc set flush into a dark pinball playfield floor, original design, 1990s pre-rendered 3D. On the dark navy disc lies a three-blade propeller: three identical broad paddle blades exactly 120 degrees apart, dark slate-navy with a muted coral-red band near each tip and dull amber tips, a small polished chrome spinner hub at the centre; faint printed concentric airflow rings and soft swirl lines on the disc; a thin dull chrome rim round the disc. Perfectly circular, centred, filling about 90% of the square; pure flat black outside the circle; soft even light from above, no cast shadows. Dark and muted overall. Absolutely no text, letters, numbers, logos or insignia.
```

### 8. drone_v2.png (rejected)

Rejected: red-orange concentric rings on white come too close to a well-known retail bullseye mark.

```text
Use your image generator to create ONE image and save it as a PNG file at ~/GitHub/gemini-scratch/b4/drone_v2.png . Do not ask questions and do not create any other file. When done, reply with one line: the saved path, the image size in pixels, and the exact name of the image model that made it.

Image: square, as many pixels as you can. One toy seen from directly above (top-down orthographic view), centred: an original hexagonal flying target drone for a 1990s pinball table, rendered in glossy 1990s pre-rendered 3D (ray-traced plastic and chrome). The body is a regular hexagon standing on a point: one corner points straight down and one straight up, so the left and right sides are vertical edges; it fills about 75% of the square. Cream-white glossy plastic hull with a thick dark navy rubber bumper edge all round; on the hull a bold bullseye of concentric rings, hot orange, cream, hot orange; a large glowing hot-pink round sensor eye at the centre inside a polished chrome ring; three small round chrome turbine vents near the upper-left, upper-right and bottom corners; tiny chrome bolts. Soft studio light from the upper left with crisp specular highlights. Background: one flat, even, pure chroma green (#00FF00) with no shadow, no gradient and no floor. Absolutely no text, letters, numbers, logos, insignia, hazard symbols, faces or characters.
```

### 9. deckplate_v1.png (used)

```text
Use your image generator to create ONE image and save it as a PNG file at ~/GitHub/gemini-scratch/b4/deckplate_v1.png . Do not ask questions and do not create any other file. When done, reply with one line: the saved path, the image size in pixels, and the exact name of the image model that made it.

Image: portrait 9:16 (tall), as many pixels as you can. A top-down texture, seen straight down with no perspective: the steel deck of an aircraft carrier at night, in a 1990s pre-rendered 3D look. Dark gunmetal blue-grey non-skid coating with a fine grainy surface, welded panel seams in a regular grid of large rectangular plates, rows of small rivets along the seams, scuffs, faint tyre marks and oil stains, worn and weathered. Flat, even lighting, no shadows, no vignette. Dark overall. Absolutely no painted lines, markings, letters, numbers, text, logos, insignia, aircraft, people or objects.
```

### 10. armour_v1.png (used)

```text
Use your image generator to create ONE image and save it as a PNG file at ~/GitHub/gemini-scratch/b4/armour_v1.png . Do not ask questions and do not create any other file. When done, reply with one line: the saved path, the image size in pixels, and the exact name of the image model that made it.

Image: square, as many pixels as you can. A top-down material texture filling the whole square, seen straight down: glossy anodised teal metal armour plating for a toy, in a 1990s pre-rendered 3D look, brushed fine grain, a few small polished chrome hex bolts, subtle scratches and soft studio reflections from the upper left. Even overall brightness so it can be cut into small plates. No perspective, no frame, no border. Absolutely no text, letters, numbers, logos or insignia.
```

### 11. drone_v3.png (rejected)

Rejected: three orange wedges alternating with cream round a central disc still read as the radiation-hazard trefoil.

```text
Use your image generator to create ONE image and save it as a PNG file at ~/GitHub/gemini-scratch/b4/drone_v3.png . Do not ask questions and do not create any other file. When done, reply with one line: the saved path, the image size in pixels, and the exact name of the image model that made it.

Image: square, as many pixels as you can. One toy seen from directly above (top-down orthographic view), centred: an original hexagonal flying target drone for a 1990s pinball table, rendered in glossy 1990s pre-rendered 3D (ray-traced plastic and chrome). The body is a regular hexagon standing on a point: one corner points straight down and one straight up, so the left and right sides are vertical edges; it fills about 75% of the square. A thick dark navy rubber bumper edge all round; the hull top is divided into six equal triangular wedges meeting at the centre, alternating glossy hot orange and glossy cream-white (six wedges, like a pinwheel); a large glowing hot-pink round sensor eye at the centre inside a polished chrome ring; three small round chrome turbine vents near the upper-left, upper-right and bottom corners; tiny chrome bolts. Soft studio light from the upper left with crisp specular highlights. Background: one flat, even, pure chroma green (#00FF00) with no shadow, no gradient and no floor. Absolutely no text, letters, numbers, logos, insignia, hazard symbols, faces or characters.
```

### 12. floor_paint_v2.png (used)

```text
Use your image generator to create ONE image and save it as a PNG file at ~/GitHub/gemini-scratch/b4/floor_paint_v2.png . Do not ask questions and do not create any other file. When done, reply with one line: the saved path, the image size in pixels, and the exact name of the image model that made it.

Image: portrait, 4:5 aspect ratio, as many pixels as you can. Artwork for the printed floor of an original 1990s-style pinball table themed as a flight school at night, seen straight down from above. Hand-airbrushed 1990s pinball playfield painting with a glossy pre-rendered 3D finish. Upper 45%: soft banks of clouds seen from above, lit by moonlight with cool violet and teal rim light, a few faint stars in the gaps. Middle: the clouds thin into soft haze. Lower half: calm dark night ground in smooth deep navy and indigo, with very faint large airbrushed swirls of air current and a few faint diagonal speed streaks in dark violet; nothing else. Neutral, cool, even lighting; no coloured glow at the edges. Very dark overall: most of the picture near-black navy, highlights sparse and soft, smooth gradients, no hard detail, no grid, no lines. Absolutely no text, letters, numbers, logos, insignia, flags, aircraft, vehicles, buildings, people, characters, lamps, light bulbs, round lights, arrows, runways or pinball parts. No border or frame.
```

### 13. sling_art_v1.png (used)

```text
Use your image generator to create ONE image and save it as a PNG file at ~/GitHub/gemini-scratch/b4/sling_art_v1.png . Do not ask questions and do not create any other file. When done, reply with one line: the saved path, the image size in pixels, and the exact name of the image model that made it.

Image: portrait 3:4, as many pixels as you can. A flat piece of original 1990s pinball plastic artwork that fills the whole frame edge to edge (it will be cut into a triangle later): glossy candy plastic printed with a bold airbrushed gradient from deep violet at the top to hot pink at the bottom, three white-edged speed stripes running diagonally, a field of halftone dots that grow larger toward the bottom right, a few small sparkle stars and a teal zigzag pinstripe. Rich saturated colours, crisp print, a soft glossy sheen from the upper left. Absolutely no text, letters, numbers, logos, emblems, insignia, wings badges, aircraft, characters or faces. No border or frame.
```

### 14. drone_v4.png (used)

```text
Use your image generator to create ONE image and save it as a PNG file at ~/GitHub/gemini-scratch/b4/drone_v4.png . Do not ask questions and do not create any other file. When done, reply with one line: the saved path, the image size in pixels, and the exact name of the image model that made it.

Image: square, as many pixels as you can. One toy seen from directly above (top-down orthographic view), centred: an original hexagonal flying target drone for a 1990s pinball table, rendered in glossy 1990s pre-rendered 3D (ray-traced plastic and chrome). The body is a regular hexagon standing on a point: one corner points straight down and one straight up, so the left and right sides are vertical edges; it fills about 75% of the square. A thick dark navy rubber bumper edge all round; the hull top is glossy cream-white plastic covered with a bold checkerboard of hot-orange and cream squares, about seven squares across, following the hexagon outline; a large glowing hot-pink round sensor eye at the centre inside a wide polished chrome ring; three small round chrome turbine vents near the upper-left, upper-right and bottom corners; tiny chrome bolts. Soft studio light from the upper left with crisp specular highlights. Background: one flat, even, pure chroma green (#00FF00) with no shadow, no gradient and no floor. Absolutely no text, letters, numbers, logos, insignia, symbols, faces or characters.
```

### 15. ramp_decal_v1.png (used)

```text
Use your image generator to create ONE image and save it as a PNG file at ~/GitHub/gemini-scratch/b4/ramp_decal_v1.png . Do not ask questions and do not create any other file. When done, reply with one line: the saved path, the image size in pixels, and the exact name of the image model that made it.

Image: portrait 9:16 (tall), as many pixels as you can. Original 1990s pinball ramp decal artwork, shown flat and straight on, printed in white ink only on a pure flat black background (it will be screen-printed onto clear coloured plastic): a column of three bold chevrons pointing straight up in the middle, airbrushed speed streaks running up both sides, a halftone dot gradient that fades out toward the top, and a thin zigzag pinstripe along each long edge. Crisp, symmetric left to right, white and grey tones only. Absolutely no text, letters, numbers, logos, emblems, insignia or characters. No border or frame.
```

### 16. nameplate_v1.png (used)

```text
Use your image generator to create ONE image and save it as a PNG file at ~/GitHub/gemini-scratch/b4/nameplate_v1.png . Do not ask questions and do not create any other file. When done, reply with one line: the saved path, the image size in pixels, and the exact name of the image model that made it.

Image: wide landscape 16:9, as many pixels as you can. One blank sign plate for an original 1990s pinball table, seen straight on and flat (no perspective), centred and filling about 90% of the width: a wide rounded rectangle about four times as wide as it is tall, with a thick polished chrome bevelled border; its face is glossy candy plastic with an airbrushed gradient from bright sky blue at the top to deep violet at the bottom, a soft diagonal gloss streak, and a thin hot-pink pinstripe just inside the chrome border. Pre-rendered 3D look, soft studio light from the upper left. Background: one flat, even, pure black. The face is completely blank: absolutely no text, letters, numbers, logos, symbols or insignia.
```

### 17. acrylic_v1.png (used)

```text
Use your image generator to create ONE image and save it as a PNG file at ~/GitHub/gemini-scratch/b4/acrylic_v1.png . Do not ask questions and do not create any other file. When done, reply with one line: the saved path, the image size in pixels, and the exact name of the image model that made it.

Image: portrait 9:16 (tall), as many pixels as you can. A texture seen straight on: a sheet of perfectly clear glossy acrylic plastic photographed against pure black, showing only what light does on it: soft long studio reflection streaks running lengthwise, faint fine scratches and polishing swirls, a few tiny specks of dust. Greyscale white-on-black only, mostly black. No perspective, no edges of the sheet visible, no frame. Absolutely no text, letters, numbers, logos or objects.
```

### 18. pylon_v1.png (used)

```text
Use your image generator to create ONE image and save it as a PNG file at ~/GitHub/gemini-scratch/b4/pylon_v1.png . Do not ask questions and do not create any other file. When done, reply with one line: the saved path, the image size in pixels, and the exact name of the image model that made it.

Image: square, as many pixels as you can. One small pinball toy seen from directly above (top-down orthographic view), centred: an original pop-up post shaped like a smooth rounded dome of glossy coral-orange candy plastic, with a thin polished chrome ring round its base and a small glowing amber beacon lens at the very top. Rendered in 1990s pre-rendered 3D (ray-traced plastic and chrome), soft studio light from the upper left with a crisp specular highlight. Perfectly circular, filling about 80% of the square. Background: one flat, even, pure black, no shadow. One colour of plastic only: no stripes, no bands, no rings of other colours, no wedges, no checks, no segments. Absolutely no text, letters, numbers, logos, symbols or insignia.
```

## Other requests to the connector (no image made)

- 2026-12-05 20:20 EST:

```text
Reply in two short lines only, no other text. Line 1: the exact model name and version you are running as. Line 2: the exact name of the tool or extension you use to generate images and save them as PNG files, and the largest image size in pixels it can produce.
```

- 2026-12-05 21:46 (refused by the tool: @file outside its project directory; nothing ran) EST:

```text
@~/GitHub/gemini-scratch/b4/review/review_contact.jpg @~/GitHub/gemini-scratch/b4/review/review_after_fl100.jpg @~/GitHub/gemini-scratch/b4/review/review_after_fl500.jpg You are an independent art reviewer ... (as below)
```

- 2026-12-05 21:47 EST:

```text
Do not create or edit any file. Look at these three images on disk: ~/GitHub/gemini-scratch/b4/review/review_contact.jpg (a before/after contact sheet: left old art, right new art), ~/GitHub/gemini-scratch/b4/review/review_after_fl100.jpg and ~/GitHub/gemini-scratch/b4/review/review_after_fl500.jpg (the new full table at two lighting levels, iPhone width). You are an independent art reviewer for an original mobile pinball game with a 1990s pre-rendered look. Reply with plain text only, at most 12 short bullet points, in three groups:
1. Resemblance: does any new element look like an existing pinball table, brand, logo, trademark, character, military or airline insignia, aircraft livery, hazard symbol or other well-known mark? Name the element and what it resembles, or say none.
2. Readability at phone size: anything that hides the ball, competes with the lit lamps, or is hard to read (name where).
3. Quality: the two weakest new pieces and one concrete fix for each.
```

## Build 5

The owner found the Prop Wash disc, and the floor round it above the flippers, dark and hard to read. One new
master; the rest of the build 5 art (the disc's three-armed swirl, the blur sheet, the ground ring and its arrows,
the runway paint, the 36, the wash of light) is drawn by the scripts.

- Tool, as for build 4: the gemini-cli MCP connector's `ask-gemini` (Antigravity CLI backend). The image was
  written to `~/GitHub/gemini-scratch/b5/`. One request, no reference image.
- Model, as the tool reported it: "image model name not exposed by the built-in `generate_image` tool (C2PA
  metadata: 'Created by Google Generative AI')". The session reported itself as "Gemini 4 Neon", its image tool as
  the "`image-generator` subagent (via `invoke_subagent`)", size limit not stated (2026-12-06 08:53 EST).
- File: PNG, 8-bit RGB with `sRGB`, `eXIf` and `pHYs` chunks, no C2PA chunk; a source, never shipped as made.
- Looked at before use: a cream three-blade propeller with yellow tips and an orange band, a chrome spinner, a teal
  and violet swirl disc and a chrome rim. No text, logo, insignia, livery, character or aircraft. Its blades are
  broad rounded paddles, not pointed spokes, so it does not read as a three-pointed star in a ring, nor (narrow,
  cream on teal) as the radiation-hazard trefoil.
- Licence: as for build 4 (above).

| # | File | Status | Used for | Pixels | Made (EST) | SHA-256 |
|---|---|---|---|---|---|---|
| 19 | `prop_v2.png` | used | Prop Wash turntable, sharp and blur sheets (compose.py): its downward blade (all three blades), spinner and rim; the disc's colours | 1024x1024 | 2026-12-06 08:23:31 | `938ccd5ca7ecda36927a73faf551c689f2b05c72e00b39670dcdc8cb97b428d3` |

### 19. prop_v2.png (used)

(Save path shown with the home directory as `~`.)

```text
Use your image generator to create ONE image and save it as a PNG file at ~/GitHub/gemini-scratch/b5/prop_v2.png . Do not ask questions and do not create any other file. When done, reply with one line: the saved path, the image size in pixels, and the exact name of the image model that made it.

Image: square, as many pixels as you can. Seen straight down (top-down orthographic view), centred: a round turntable disc set flush into a dark pinball playfield floor, original design, rendered in glossy 1990s pre-rendered 3D (ray-traced plastic and chrome). On the disc lies a bright three-blade aircraft propeller: three identical blades exactly 120 degrees apart, each a broad flat paddle with a visible twist, slightly curved, widest about two thirds of the way out and ending in a rounded tip well inside the disc's edge; glossy cream-white enamel blades with sunny yellow tips and a thin hot-orange band just inside each tip, crisp specular highlights along each blade; a large polished chrome pointed spinner cone at the centre. The disc under the propeller is glossy deep teal blending to indigo at its edge, printed with soft airbrushed spiral airflow swirls in aqua and violet and a few faint concentric rings; a thin polished chrome rim round the disc. The blades are much brighter than the disc and stand out clearly; they are propeller paddles, not thin spokes. Perfectly circular, centred, filling about 90% of the square; pure flat black outside the circle; soft studio light from the upper left, no cast shadow outside the disc. Absolutely no text, letters, numbers, logos, emblems, insignia, stars or symbols.
```

### Other build 5 requests (no image made)

- 2026-12-06 08:53 EST:

```text
Reply in two short lines only, no other text. Line 1: the exact model name and version you are running as. Line 2: the exact name of the tool or extension you use to generate images and save them as PNG files, and the largest image size in pixels it can produce.
```


- 2026-12-06 ~09:16 EST, the build 5 review (a second opinion; no image made). Images: a before/after of the lower
  centre and two full-table composites, saved under `~/GitHub/gemini-scratch/b5/review/`:

```text
Do not create or edit any file. Look at these three images on disk: ~/GitHub/gemini-scratch/b5/review/review_before_after.jpg (a before/after of the lower centre of a pinball table: left column the old art, right column the new, top row with the turntable still, bottom row spinning fast), ~/GitHub/gemini-scratch/b5/review/review_after_fl100.jpg and ~/GitHub/gemini-scratch/b5/review/review_after_fl500.jpg (the new full table at two lighting levels, iPhone width). The new pieces are: a turntable with a three-blade propeller (and its motion-blurred version), a ground ring with three curved arrows round it, a teal glow round the ring, and the runway markings below it (the number 36, white bars, edge lines). You are an independent art reviewer for an original mobile pinball game with a 1990s pre-rendered look. Reply with plain text only, at most 12 short bullet points, in three groups:
1. Resemblance: does any new element look like an existing pinball table, brand, logo, trademark, character, military or airline insignia, aircraft livery, hazard symbol or other well-known mark? Name the element and what it resembles, or say none.
2. Readability at phone size: does the propeller read instantly as a propeller, does the ring say which way it spins, does anything hide the ball or compete with the lit lamps (name where)?
3. Quality: the two weakest new pieces and one concrete fix for each.
```

  Answer, in short: resemblance none (the 36 and bars are standard runway markings; the arrows a generic rotation
  sign); the still propeller reads at once and the ring says clockwise; the spinning disc read as a ring, not a
  propeller; the runway paint and the 36 competed a little with the lamps. Acted on: three bright tip arcs over a
  dimmer tip ring in the blur, the runway paint about 15 percent darker, the 36 less bright, the edge glow halved.
  Not acted on: replacing the violet swirl with dark metal (the owner asked for a bright disc). The ball measure
  (`visibility_full.py`) is the gate for the ball; it holds.
