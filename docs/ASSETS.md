# Art and assets

All art is original. The sprites, the UI art and the icons are drawn by Python scripts in `tools/art` (skia-python, numpy, Pillow) from the same geometry the physics uses, with no image editor and no pixels from outside the scripts. Table A's art (`assets/table_a`) is made from masters rendered in Blender, finished in GIMP or taken from other sources, each logged with its source, and then cut and composed by scripts from the same layout (`tools/art/table_a/README.md`, `PROVENANCE.md` there). The look is "rendered 3D" in the manner of early-1990s pre-rendered graphics: spot-lit deck plates, chrome, glossy plastic, cast shadows, an ordered dither, with pixel lettering in the display windows.

## What draws what

`pinball_layout` prints `src/core/TableLayout.hpp`, `src/core/PanelLayout.hpp` and `src/core/ScreenLayout.hpp` as JSON; every script reads that file (`build/layout.json`, or the path in `PINBALL_LAYOUT`), so a wall, lamp, window or button in the art is where the code has it.

| Files | Script | Notes |
|---|---|---|
| `table_a/*.png` | `tools/art/table_a/ship.py` | Table A, the table the game draws. `background.png`: 1536 x 1920, 2 pixels per unit, opaque: the floor, walls, plastics and the unlit inserts, where the layout has them. `gi.png`: the general illumination as a greyscale light map, tinted by the game. The rest are sprite sheets at 2 pixels per unit (the drone, the Prop Wash and its blur, the Pylon, the bay doors, the Flight Deck, both ramps, the jet caps, the flasher domes, the arrow, F-L-A-P-S and Altitude inserts, the Altitude plate); their cells and anchors are `art::sheet` in `ArtPalette.hpp`. Masters, how they are made and regenerated: `tools/art/table_a/README.md` |
| `sprites/*.png` | `make_sprites.py` | 4 pixels per unit, straight alpha, light from the upper left. `ball.png` is 32 units for a 24-unit ball (drawn at radius x 4/3, last, with its own rim and no halo); `bumper.png` is tinted under the untinted `bumper_cap.png`; `insert_arrow.png` and `insert_round.png` are tinted for lit lamps; `door.png`, `spinner_0.png` (edge-on) and `spinner_1.png` (flat), `kickback.png`, `bar.png` (turbo targets), `flipper.png`, `plunger.png`, `glow.png` (additive light, also the balls' shadow); `captive_ball.png` (the steel captive ball, 22 across in 30 units); `insert_hex.png` and `insert_chevron.png` (lit insert lenses of those shapes, tinted); `button.png` (tinted) and `button_gloss.png` (its lights, untinted), both nine-part with 32-unit corners; `flare.png` (additive flasher burst), `ring.png` (additive shock ring) and `pool.png` (the dark pool round a ball under the light show), numpy only; `dot.png` (tinted: one lamp of the title screen's dot display, 8 units) |
| `ui/title.png`, `panel.png`, `strip.png`, `deck.png`, `backdrop.png`, `dialog.png` | `make_ui.py` | 2 pixels per unit. The title is the only art that holds the game's name (from `layout.json`). The panel's and the strip's display windows are drawn where `strip::` and `panel::` (the single source) have them. The backdrop is a seamless 256-unit tile; the dialog card is nine-part with 48-unit corners |
| `packaging/AppIcon.icon` | the designer's Icon Composer file | The application icon, outside `assets` and the manifest. The iOS build compiles it; `tools/make_icns.sh` (macOS, Xcode 26) compiles it into `packaging/macos/Assets.car` and `AppIcon.icns` |
| `src/generated/ArtPalette.hpp` | `gen_header.py` | The colours and constants the renderer shares with the art: lamp colours and lit levels, arrow aims, insert sizes, tints, glow ceiling, ball sprite size and shadow, the backdrop colour (`screen::kBackdropRgb`, and the iOS launch colour) |

The positions of the inserts with no lamp of their own in revision 3 (`PLANNED_LAMPS`) and of the flasher domes (`FLASHER_DOMES`) are written once, in `palette.py`, and exported to `ArtPalette.hpp` (`art::kPlannedLamps`, `art::kFlasherDomes`); the renderer checks at compile time that `TableLayout.hpp`'s ladder lamps and `FlasherId`s sit exactly there. The captive ball is `captive_ball.png`, drawn by the game where the physics has it.

`tools/art/palette.py` is the one source of colours. The renderer asserts at compile time that `ArtPalette.hpp` describes this table (one colour per lamp, seven arrow aims) and that its backdrop equals `screen::kBackdropRgb`.

The renderer (`src/platform/TableRenderer.cpp`) draws over the background, in order: the lit lamps and their glows, the spinner (sprite by phase) and the kickback, the turbo targets and the standing bay doors, the bumpers, slingshot flashes, the plunger, the flippers, and last the balls with their shadows. Which lamps are lit and which doors are marked comes from one adapter, `src/platform/TableLights.hpp`. Every glow is held to `art::kMaxGlowStrength` so that nothing outshines the ball. With the light show (`src/core/LightShow.*`, drawn by `src/platform/TableEffects.*`) the order gains the general illumination under the lamps, lamps at their own level in neon (`art::kLampNeon`), hit flashes and chases over the elements, and flasher domes, washes, sweeps, the flipper highlight and the balls' trails under the balls, with a glint on each ball after it; the balls stay last but for that glint, each with its dark rim, and flashers are held to `art::kFlasherStrengthMax`.

When the build has no `table_a/background.png` the game draws the table from its layout in plain colours instead (walls, guides, lamps, switches, holes, rails), into a texture made once, with the lit lamps, dropped doors and the spinner's blade drawn over it; the sprites are the same, and there is no general illumination light map and no lit dome sprite (the domes' light is still drawn). Pause, About and the initials prompt use the dialog card, the title and the button art where the build has them, and plain frames, lettering and buttons where it has not.

## How to regenerate

```sh
python3 -m venv build/art-venv
build/art-venv/bin/python -m pip install --require-hashes -r tools/art/requirements.txt
cmake --build build --target pinball_layout && build/pinball_layout > build/layout.json
build/art-venv/bin/python tools/art/make_all.py      # into the tree; or make_all.py <scratch_root>
python3 tools/check_assets.py assets
python3 tools/art/check_sums.py                      # or check_sums.py --make-all <scratch_root>
```

`make_all.py` writes the sprites, the UI art and `ArtPalette.hpp`. Each generator can be run alone with an output path. Table A's art is not made by `make_all.py`: `tools/art/table_a/ship.py` writes `assets/table_a` from its masters (`tools/art/table_a/README.md`), and `SHA256SUMS` lists those files too. A lamp that moves in `TableLayout.hpp` needs Table A's floor made again; a change to a window of the strip or the panel needs `make_ui.py` again.

Ball visibility is checked by `tools/art/visibility_full.py` (it writes `build/art-review/visibility_full.md` and `.png`): Table A as the game draws it in its worst case (`tools/art/table_a/composite.py`: every insert lit, jets and domes on, the deck open; FL500, or FL100 with `--fl100`; `--fx` for the light show), the ball at every reachable place on a 9-unit grid, in both lock bays, at both rail landings and along the rails, under the ramps' plastic where it passes under them, at five device scales from a small iPhone to a 13-inch iPad. Rule: the ball's weakest edge at least 3:1 against what is round it everywhere.

## Reproducibility

The scripts use fixed seeds and write PNGs with IHDR, IDAT and IEND chunks only (no timestamps, text or profiles). `tools/art/requirements.txt` pins skia-python, pybind11, numpy and Pillow by version and by the SHA-256 of each wheel (Linux x86_64 and macOS arm64, CPython 3.13 and 3.14); `--require-hashes` makes pip refuse anything else.

The committed files are the single source of the art; regenerating is a check, not a build step, and nothing in a build runs Python to draw. `tools/art/SHA256SUMS` records their hashes, and ctest `art_sums` holds the committed files to it.

- Linux x86_64: regeneration is byte-identical to the committed files, with CPython 3.13 and 3.14, from fresh virtual environments installed with `--require-hashes`.
- macOS arm64 (macOS 27.2, CPython 3.14, same pinned wheels): regeneration is deterministic (two runs give the same bytes) but not byte-identical to Linux. Every file skia rasterises differs in anti-aliased edges and dither thresholds (in sprites mostly in the colour of nearly transparent edge pixels); `glow.png` (numpy only) and `ArtPalette.hpp` are identical. So the Linux x86_64 output is the reference: on a Mac, check a regeneration for stability and by eye, not against `SHA256SUMS`. The revision 3 sprites still shipped were regenerated and checked on Linux only; expect the same kind of difference on a Mac. Table A's committed files are the reference for its own pipeline (`tools/art/table_a/README.md`).

ctest `art_palette` checks `src/generated/ArtPalette.hpp` and the iOS launch colour against `palette.py`; it needs only Python.

To look at the result without opening a window: `cd build && ./pinball_snapshot 1200 frame.png [state] [--layout preset]` plays 1200 steps and writes the frame to the current directory. States include `pause`, `about`, `initials`, `locked` and `bankdown`; presets include `phone`, `phone-pro`, `pad-portrait` and `pad-landscape`. `pinball_snapshot 1200 x.png check --layout <preset>` (ctest `layout_check_*`) fails unless every control, window and dialog is really drawn: lettering in the display windows and the initials is looked for in the colours it is drawn in, captions in either caption colour (`kCaptionPlain`, `kCaptionOnArt`).

## Integrity

Assets are external files, so the game checks them before it runs:

- At build time CMake records the size and SHA-256 of every PNG under `assets/`, applying the same name and size rules the game enforces, and compiles that manifest into the executable (`cmake/GenerateAssetManifest.cmake`).
- At startup every listed asset is read into memory and compared with the manifest. Any missing, resized or altered file, or anything that is not a regular file, stops the game with exit code 1 before a window opens.
- Each image is then decoded from the same bytes that were hashed, so a file cannot be swapped between the check and the use.
- The manifest is also the allowlist. A file that is not in it is never opened.
- `ctest` runs `tools/test_asset_integrity.py`, over every shipped asset (pictures, sounds and JSON). It flips a bit, appends, truncates, empties and deletes, and replaces with a FIFO, a symbolic link to a genuine copy and a directory: each file alone, the kinds in turn, is refused, and each kind done to every file at once is reported for every file by name.

What this does not cover: the hashes live in the executable, so someone able to replace the executable can replace them too. That is the job of code signing at release time (`codesign` and notarisation on macOS), which protects the executable and with it the manifest. A signed macOS bundle also seals the asset files themselves, but the system checks that seal only when Gatekeeper assesses the app, not at every start; the game's own check runs every time.

The game only opens files inside the `assets` directory next to the executable (`Contents/Resources/assets` in the macOS bundle: the fixed directory under SDL's base path). Files over 16 MB or images over 4096 pixels on an edge are refused before decoding.

Assets are exported with all metadata off. `tools/check_assets.py` (run by `ctest`) fails if a PNG carries EXIF, text, timestamp, profile or thumbnail chunks, is malformed, or if anything but a regular `.png` file is in `assets`. A table's folder under `assets/tables/` (see [TABLES.md](TABLES.md)) may also hold `.json`, and `.wav` without metadata.
