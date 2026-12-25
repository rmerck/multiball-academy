# Multiball Academy App Icon — Build Handoff

## Deliverables
- **`AppIcon.icon/`**: Single shared Apple Icon Composer bundle covering iPhone, iPad, and Mac (`supported-platforms: { "squares": "shared" }`), compiled cleanly with `xcrun actool` for both `iphoneos 26.0` and `macosx 12.0`.
- **`icon_store_1024.png`**: Full-bleed `1024 x 1024` square opaque sRGB PNG (RGB, zero alpha channel, metadata stripped) matching the `Default` icon rendition for App Store Connect and legacy fallback slots.
- **`build_app_icon.py`**: Deterministic assembly script (`--masters-dir <dir>` to rebuild `AppIcon.icon/` and `icon_store_1024.png`, or `--store-only` to regenerate `icon_store_1024.png` from `AppIcon.icon/`).

## Design & Layer Structure (`AppIcon.icon/icon.json`)
- **Theme:** Pure pinball multiball emblem representing Multiball Academy and its tables — three gleaming mirror-polished chrome steel pinballs launching skyward in an energetic, generously separated arc off twin sculpted electric-cyan and hot-magenta arcade flippers with brushed-gold pivot caps, backed by three luminous curved cyan, molten amber-gold, and hot-magenta comet speed trails that dissolve softly above the flippers. Zero text, zero brands, zero jewelry or third-party likenesses, and clean separation of all three spheres down to `16 x 16` px.
- **Background (`fill-specializations`):**
  - Default: vertical Display-P3 deep midnight sapphire-to-cosmic-violet linear gradient (`display-p3:0.042,0.068,0.285` -> `display-p3:0.125,0.048,0.280`).
  - Dark: deeper midnight sapphire-to-indigo linear gradient (`display-p3:0.020,0.036,0.155` -> `display-p3:0.068,0.024,0.175`).
- **3 Layer Groups (Front to Back, `1024 x 1024` RGBA PNGs with smooth anti-aliased rims and `0` squircle corner clipping):**
  1. `multiballs` (`1_multiballs.png` / `1_multiballs_tinted.png`, `glass: true`): Front hero 3-ball chrome cascade (`center d=312`, `left d=214`, `right d=206`), individual specular lighting, `0.65` neutral shadow, `0.68` depth / `0.58` strength refraction, `0.08` tinted translucency.
  2. `flippers` (`2_flippers.png` / `2_flippers_tinted.png`, `glass: true`): Twin electric-cyan & hot-magenta sculpted flippers with gold pivots, individual specular lighting, `0.12` translucency (`0.14` tinted), `0.56` neutral shadow, `0.52` depth / `0.48` strength refraction.
  3. `comet_trails` (`3_comet_trails.png` / `3_comet_trails_tinted.png`, `glass: false`): Three smoothly dissolving neon speed trails behind the balls (`0.96` opacity in Default/Dark; `0.34` opacity & `0.48` translucency in Clear/Tinted monochrome so the 3 pinballs and 2 flippers read as five unmistakable separate glass pinball forms).

## Verification Summary
- All 6 Apple appearances (`Default`, `Dark`, `ClearLight`, `ClearDark`, `TintedLight`, `TintedDark`) verified across all iPhone (`180`, `120`, `87`, `60`), iPad (`167`, `152`, `80`, `40`), and Mac (`256`, `128`, `64`, `32`, `16`) pixel sizes on light and dark backdrops.
- Zero `FILE`, `KEY`, `LAYER`, `BACKGROUND`, `STEPS`, `CUT`, `BUILD` (`iphoneos 26.0` & `macosx 12.0`), or `STORE` issues (`SOFT` remark on `3_comet_trails*.png` reflects the intentional dissolving comet light trails).
- Contrast across sizes (`512 / 180 / 40 / 16 px`): Default `5.8 / 5.9 / 6.6 / 6.8`, Dark `6.4 / 6.5 / 7.2 / 7.4`, Clear Light `2.8 / 2.8 / 3.1 / 3.2`, Clear Dark `7.0 / 7.2 / 8.2 / 8.6`, Tinted Light `3.3 / 3.4 / 3.7 / 3.9`, Tinted Dark `1.8 / 1.8 / 1.8 / 1.9`.
- `icon_store_1024.png` is Display-P3-to-sRGB color-converted from the `Default` `ictool` output and seamlessly blended onto the matching full-bleed square gradient with no alpha channel and no baked rounded-corner rim.
