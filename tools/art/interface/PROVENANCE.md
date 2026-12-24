# Multiball Academy — Sculpted Interface Provenance (v3)

All interface artwork is 100% original, generated via Google's `gemini-nano-banana-3` (`thinkingLevel=HIGH`, native 8-bit RGBA transparency for cutouts/frames/glyphs, 4K opaque for `title_backdrop.jpg`) on **2026-12-24**. Zero third-party assets, zero brands/IP, zero scripted flat UI shapes, and zero system fonts are used.

> **External Masters Policy:** To keep this public git repository lean, all new and revised 2K/4K masters are archived externally (outside git) and supplied to `build_interface.py` via `--masters-dir <dir>` or `PINBALL_ART_MASTERS`.

## v3 Refined Controls, Quiet Deck & Full ASCII 33–95 Glyphs (External Masters)

| Master (`interface/`) | Model | Size | Mode | SHA-256 | Notes |
|---|---|---|---|---|---|
| `glyphs_ascii_full.png` | `gemini-nano-banana-3` | `2336x1752` | RGBA | `c1eddeca6c600417ddfd4834bad46d5af70e1a6937b468ecb210120a593ab0e9` | **Used** — 7x9 complete ASCII 33..95 (`!` through `_`, 63/63 glyphs verified) chrome-and-cyan display alphabet. |
| `hud_deck_clean.png` | `gemini-nano-banana-3` | `2720x1530` | RGBA | `6418f9a8bcf7c2d8801d49bde870627e3e0c10ffe8965e806e4503b53577e926` | **Used** — Quieter dark satin-gunmetal & riveted brass lockdown bar console so controls stand out unmistakably. |
| `ctrl_flip_left_clean_normal.png` | `gemini-nano-banana-3` | `2496x1664` | RGBA | `2ad5e9102ad8c8dc4a05264e36abe33fcddddc82e7cd00c9413e0da0fb07130d` | **Used** — Sleeker, uncluttered brushed-chrome/brass/cyan Left Flipper push-button. |
| `ctrl_flip_left_clean_pressed.png` | `gemini-nano-banana-3` | `2496x1664` | RGBA | `404763cdb216bb86514b14d4f85eb7303d88fe0f2a4df58d39189bfdb7bf4e08` | **Used** — Pixel-locked pressed state edited from normal. |
| `ctrl_flip_right_clean_normal.png` | `gemini-nano-banana-3` | `2496x1664` | RGBA | `5237b7be4b2726109877fe24cd8e53c99635ab763faf1398e6375c8a1ca662d4` | **Used** — Exact twin-matched hot-magenta Right Flipper button with consistent upper-left lighting. |
| `ctrl_flip_right_clean_pressed.png` | `gemini-nano-banana-3` | `2496x1664` | RGBA | `a1d4938f9e54e1de5700bb00cef3b4952fe251ac49ef45608e3fba2155851cf2` | **Used** — Pixel-locked pressed state edited from normal. |
| `ctrl_launch_clean_normal.png` | `gemini-nano-banana-3` | `2048x2048` | RGBA | `7726aecd680ff2b8c92d673ca5f90829c7c01db81caf2d0fef2d498ec618931c` | **Used** — Tight dark brushed-chrome bezel + faceted emerald-gold dome + chrome launch rocket. |
| `ctrl_launch_clean_pressed.png` | `gemini-nano-banana-3` | `2048x2048` | RGBA | `84574b2001b53c343eeb011cf0811c4e458be8bd791bdbc2f0a343f3ec1c66ba` | **Used** — Pixel-locked pressed state. |
| `ctrl_nudge_left_clean_normal.png` | `gemini-nano-banana-3` | `2048x2048` | RGBA | `dea0de33bb890a8c7e3e81eed92a99a92609f27bcd464615a0309064d940acfa` | **Used** — Sleek gunmetal/brass shield + amethyst crystal + bold chrome `<<` double chevron. |
| `ctrl_nudge_left_clean_pressed.png` | `gemini-nano-banana-3` | `2048x2048` | RGBA | `b4e30c0160965389d93ebdd6f2f1fe2d02561112d80a8e105ca9164fdb6d0409` | **Used** — Pixel-locked pressed state. |
| `ctrl_nudge_right_clean_normal.png` | `gemini-nano-banana-3` | `2048x2048` | RGBA | `702b5a2489e9f23ca2eea13950de27bfde5c0ac7132caa2af1137bc1cc4057e8` | **Used** — Twin-matched right `>>` double-chevron nudge button with upper-left lighting. |
| `ctrl_nudge_right_clean_pressed.png` | `gemini-nano-banana-3` | `2048x2048` | RGBA | `da7d83a7106327fff4e5d9c6d3ee7296794c0b63698b62c581d1270c38ab9e4d` | **Used** — Pixel-locked pressed state. |
| `ctrl_pause_clean_normal.png` | `gemini-nano-banana-3` | `2048x2048` | RGBA | `de03f53fe55d350fc31383ec01c19571c8bf99ec1b1c7f8c2628773818c4dd38` | **Used** — Clean brushed-steel/brass circular button + magenta dome + bold chrome `||` bars. |
| `ctrl_pause_clean_pressed.png` | `gemini-nano-banana-3` | `2048x2048` | RGBA | `920ad34d67c68acc8414111a35fafe23c2adcb01e6b25f2cd159892ca5bd2f13` | **Used** — Pixel-locked pressed state. |

## Retained Approved Shared Masters (From Previous Round)

`title_logo.png` (`a0d5e428...`), `title_backdrop.jpg` (`4c660d4a...`), `table_card_frame.png` (`68ec0985...`), `dialog_frame.png` (`e9fa77c3...`), `btn_play_normal.png` (`d1fef559...`), `btn_play_pressed.png` (`2cc3f8fe...`), `btn_menu_normal.png` (`a240585a...`), `btn_menu_focused.png` (`783906b9...`), `btn_menu_pressed.png` (`da6d7f2a...`), `hud_strip_abyss.png` (`39360f9d...`), `hud_panel_abyss.png` (`f91c1534...`), `hud_jewels.png` (`53896765...`), `glyphs_score.png` (`1787792c...`).

## Superseded / Rejected Candidates
- Earlier overly ornate v2 control buttons & deck (`ctrl_*_normal.png`, `hud_deck_abyss.png`) — superseded after user feedback requesting sleeker, less busy controls that clearly read as functional buttons.
- First-pass `ctrl_flip_right_clean_normal.png` (`a6cdeb93...`) and `ctrl_nudge_right_clean_normal.png` (`e912c26e...`) — superseded by exact twin-matched mirrors matching the left button hardware detail 1:1.
