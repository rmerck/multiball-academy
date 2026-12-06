# tools/art: how the art is made

All game art is drawn by these Python scripts (skia-python, numpy, Pillow), from the same geometry the
physics uses. No image editor, no generated painting, no pixels from outside the scripts. The full account
(what each file is, how to regenerate, reproducibility, verification) is in `docs/ASSETS.md`.

    python3 -m venv build/art-venv
    build/art-venv/bin/python -m pip install --require-hashes -r tools/art/requirements.txt
    build/pinball_layout > build/layout.json
    build/art-venv/bin/python tools/art/make_all.py      # assets/sprites, assets/ui, both icons, ArtPalette.hpp
    python3 tools/check_assets.py assets
    python3 tools/art/check_sums.py                      # the files are what SHA256SUMS records

`requirements.txt` pins every package (skia-python, its pybind11, numpy, Pillow) by version and by the
SHA-256 of each wheel for Linux x86_64 and macOS arm64, CPython 3.13 and 3.14; `--require-hashes` makes
pip refuse anything else, including a package the list does not name.

- `palette.py`: every colour and art constant. `gen_header.py` writes the part the renderer needs to
  `src/generated/ArtPalette.hpp`; `gen_header.py --check` (ctest `art_palette`) fails if the two disagree.
  It needs only Python.
- `common.py`: canvas, gradients, deck plates, ordered dither, luminance, metadata-free PNG writer.
- `make_sprites.py`, `make_ui.py`, `make_icons.py`: the generators. Each can be run alone with an output path.
- `table_a/`: Table A's art (`assets/table_a`), made from its own masters by `table_a/ship.py`, not by
  `make_all.py` (`table_a/README.md`).
- The display windows are not defined here: `make_ui.py` draws them where the game has them (`strip` and
  `panel` in `layout.json`, from `strip::` and `panel::` in the C++ headers).
- `render_sim.py`: draws the ball as `TableRenderer` does, from the shipped sprites, for `visibility_full.py`.
- `check_sums.py`, `SHA256SUMS`: the hashes of everything `make_all.py` and `table_a/ship.py` write. ctest
  `art_sums` checks the committed files against them; `check_sums.py --make-all <scratch_root>` checks a
  regeneration by `make_all.py <scratch_root>`.
- `visibility_full.py`: the ball-visibility test over Table A's whole playfield at five device scales
  (writes `build/art-review/visibility_full.md` and `.png`).
- `sources/fonts`: Russo One, Audiowide, Saira Stencil One and Silkscreen, each with its SIL Open Font
  Licence text (`OFL-*.txt`). Only outlines drawn from them end up in images; no font file ships in the
  game.

Geometry and sizes (ball radius, flipper, plunger, every wall, lamp and window, the app name on the title)
are read from `layout.json`, so art and physics cannot disagree. Set `PINBALL_LAYOUT` to use another file.
Lamp inserts are baked into Table A's floor: a lamp that moves in `src/core/TableLayout.hpp` needs the floor
made again (`table_a/README.md`).

Reproducible: fixed seeds, no timestamps, PNGs hold IHDR, IDAT and IEND only, and the packages in
`requirements.txt` are pinned by hash. The committed files are the reference; regeneration is a check, not a build
step (`docs/ASSETS.md`, "Reproducibility").
