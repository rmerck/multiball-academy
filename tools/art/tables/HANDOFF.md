# Multiball Academy — Art, Layout & Interface Handoff (`art/new-tables`)

## Status Overview
- **Branch:** `art/new-tables` (strictly inside `tools/art/tables/` and `tools/art/interface/`; history intact, zero force-pushes, zero new/changed masters committed to git — all 2K/4K masters live externally and are passed via `--masters-dir`).
- **Paid Gemini API Spend (Cumulative Across All 4 Workstreams):** **`$31.25 / $95.00`** (`Parent share [Abyss + Molten + early shared]: $22.44 / $55.00`; `Neon Monster Jam: $3.72 / $20.00`; `Shared Menus: $5.08 / $20.00`).
- **Table & Interface Delivery Pipeline:**
  1. **Abyss Carnival (v5 — COMPLETE & PUSHED):** Full critic resolution pass (`H1–H7`, `M1–M4`, `L1–L5`, plus all `3:41 PM` / `3:44 PM` / `3:49 PM` engine checks) complete, audited, and committed on its own.
  2. **Molten Sugar Kingdom (v2 — READY FOR COMMIT NEXT):** Radically original 3:4 (`720 x 960`) volcanic candy foundry with left plunger, zero slingshots, 4 staggered asymmetric flippers, lower-right giant kicker bumper, upper-center rising anvil, and `0` checker problems — committing on its own immediately after Abyss Carnival.
  3. **Neon Monster Jam (`576 x 980` faceted rock arena):** Settled blank-page board (`1/30` overlap vs original, `2/33` vs Abyss, `2/34` vs Molten), Batch 1 & Batch 2 complete, finalizing Batch 3 & exports.
  4. **Shared Menus (`tools/art/interface/`):** All 19 screens × 12 devices, bright mirror-chrome spinner, full ASCII 32–95 lettering, and menu audio completing final `check_menus.py` polish pass.

---

## 1. Abyss Carnival v5 (`tools/art/tables/abyss_carnival/`)

### Key Highlights
- **`640 x 960` (`2:3`) widebody deep-sea funfair**, ball diameter `22 u`, minimum path clearance `34 u`.
- **Single-source 74 lamps:** 74/74 verified dark recessed antique-brass sockets (`<= 80/255` interior, `0` overlapping lamp pairs, `0` ramp/hatch occlusion, `0` legacy orphan painted sockets).
- **Zero baked moving/overhead parts:** `background.png` (`1280 x 1920`), `background_hi.png` (`1920 x 2880`), `background_lit*.png`, and `gi*.png` contain strictly static deck art matching `layout.json` walls 1:1.
- **Audio (`audio/`, 36 WAVs):** 3 exact 64-beat `lyria-4` loops (`14.82 MB` combined `< 25 MB`, `<= 0.06 dB` seam step, zero stumble on repeat) + 33 DSP SFX with 15 ms cosine tail fade-outs (`0` abrupt tails, `0` orphan WAVs).
- **Marquee Lettering:** Sculpted arcade glyph titles composited cleanly inside the ornate plaques on `export/backglass.png` and `export/title.png`.

### Settlement of Every Reviewer & Engine Finding (`abyss_carnival_69d597b` + Notes)

| ID | Finding | Resolution | Verification |
|---|---|---|---|
| **Claude #1** | Unlit flasher domes looked silver/glittery like 19 u pinballs | **Fixed** | Repainted `flasher_off` as dark smoked obsidian-indigo brass bezel (`mean lum = 68.4/255` vs gleaming `150.6/255` chrome pinball). |
| **H1 / H7** | Upper-left flipper couldn't make Tidal Coaster (`74°`); Grand Midway Combo route broken | **Fixed** | Re-routed Tidal Coaster primary shot cleanly to `flip_left` (`3+3` real engine straight shots!) and updated Grand Midway Combo to `flip_right -> ramp_abyss_drop -> rail_abyss_return -> roll_left_combo -> flip_left -> ramp_tidal_coaster -> rail_coaster_return -> roll_right_inlane -> flip_right -> hole_ticket_booth / hole_maw_lock` (`0 NO SHOT`). |
| **H2** | `J-A-W` drop bank did not guard `hole_maw_lock`; `A`/`W` only hittable from above | **Fixed** | Moved `drop_jaw_j/a/w` diagonally across the front approach (`[359,386]..[413,426]`), all 3 directly hittable from `flip_left` (`11+6`, `8+3`, `9+3`), sealing `hole_maw_lock` 100% when up (`check_layout.py`: `GUARDED`). |
| **H3** | 17 of 64 lamps had no painted socket | **Fixed** | Repainted bare deck (`deck_unlit_v5c.jpg`) + `reinforce_dark_sockets()` so **74/74** lamps sit on dark recessed antique-brass sockets (`<= 80/255` verified in socket audit contact sheet). |
| **H4** | Wizard lamp, skill rollovers/lamps, hurry-up, and spinners hidden under ramps/hatch | **Fixed** | Moved `lamp_wizard_carnival` above hatch (`[299, 530]`), moved all 6 mode lamps onto outer compass ring (`r=54 > 40`), relocated skill shots, `lamp_hurry_up_left`, and both spinners cleanly out from under ramps (`0 COVERED`). |
| **H5 / 3:41 PM** | Slingshot sprites extended 18 u below collision; stray painted sling posts; geyser rail reached `x=145`; top-left fin; left booth edge `10–18 u` low; 8 legacy painted sockets | **Fixed** | Repainted `deck_unlit_v5c.jpg` removing all 6 stray sling posts, trimming geyser rail to `x=112`, removing top-left fin, erasing all 8 legacy sockets, shortening lower-left combo rail to `(134, 766)`, and aligning `wall_panel_left_side` top edge to `[14, 506] -> [112, 534]` 1:1. Slingshot sprites scaled/offset via `layout.json` `placement` to match collision corners cleanly. |
| **H6** | `design.md` named undefined IDs (`lamp_combo_1..4`, `lamp_voltage_1..4`, `lamp_ferris_pod_1..8`, `lamp_mult_4x/6x`, `loop_ferris`) | **Fixed** | Added `loop_ferris`, `lamp_ferris_pod_1..4`, `lamp_combo_1..3`, `lamp_voltage_1..3` to `layout.json` and synced every name in `design.md` (`0 NAME` in `check_layout.py`). |
| **M1** | Drawn vs collision size mismatches on targets, bumpers, spire, hatch, spinner, prism, left combo rail | **Fixed** | Tuned `placement.scale` directly in `layout.json` (read identically by `build_export.py` and engine) so drawn diameters/lengths match physics collision bounds within ~1–2 u. |
| **M2** | `post_down` still looked raised; `kickback_rest` sparked identically to fire; spinner jumped at `rot_150 -> rot_0` | **Fixed** | Generated fresh `anim_fixes_v5.png` (flush closed brass `post_down`, calm spark-free `kickback_rest`) and 100% double-sided symmetrical 6-frame `spinner_starfish_sym_v5.png` (seamless 360° loop). |
| **M3** | 4 internal design contradictions (3 vs 4 bumpers; 36° vs 42° jaw; virtual vs physical lock; undefined Ticket/Mystery Steps) | **Fixed** | Unified to 4 bumpers, `42°` jaw angle across all docs/JSON, explicit subway virtual lock eject to `hole_geyser_vuk`, and explicit Ticket Steps + 4-step Mystery ladder in `design.md`. |
| **M4** | Too similar to earlier drafts of Molten & Neon | **Fixed (on sibling tables)** | Abyss Carnival board kept as approved; Molten Sugar Kingdom and Neon Monster Jam were both redesigned from a blank page (`2/33` overlap Neon vs Abyss; left plunger, 0 slingshots, 4 staggered flippers on Molten). |
| **L1** | 6 orphan v1 WAVs + missing-file refs in `PROVENANCE.md` | **Fixed** | Deleted all 6 orphan WAVs (`0` orphans verified) and updated `PROVENANCE.md` marking legacy v1 paths clearly as superseded while recording all v5 SHA-256 hashes. |
| **L2** | Missing sound triggers (`skill_shot`, `combo`, `mode_complete`, `multiplier_advance`, `gate_plunger_exit`, `loop_ferris`) | **Fixed** | Added `sfx_skill_shot.wav`, `sfx_combo_chime.wav`, `sfx_mode_complete.wav` and wired every missing event in `audio.json` and `sound.md`. |
| **L3 / 3:44 PM** | Music loop seam steps & repeated `make_audio.py` cropping | **Fixed** | Restored exact 64-beat loops from `69d597b` (`28.2353 s`, `25.2632 s`, `23.7037 s`, `14.82 MB` total), equalized seam RMS in-place to `<= 0.06 dB`, and removed destructive re-cutting from `make_audio.py`. |
| **L4** | Historical masters committed earlier on branch | **Documented** | Zero new/changed masters committed since the external-masters policy took effect (per no-history-rewrite rule, earlier commits remain intact; all new masters live outside git via `--masters-dir`). |
| **L5** | Ball could rest against `post_reef_save` at `(285, 868)` when up | **Fixed** | Raised `post_reef_save` cleanly above the flipper rest line to `[299, 844]`; verified `0` stuck spots even with the post treated as solid. |
| **3:49 PM (`FLAT` & Shots)** | Level top edge on `wall_captive_corridor` `(244,322)-(280,322)`; no straight shot to `target_ferris_2` / `spinner_ferris_orbit`; 7 Kraken Spire engine questions | **Fixed / Settled** | Sloped `wall_captive_corridor` top into a pitched peak `[244,328]->[262,314]->[280,328]` in both `layout.json` and `deck_unlit_v5c.jpg` (`0 FLAT`); shifted `target_ferris_1/2` so both have direct engine shots (`5+2`, `2+0`); kept `spinner_ferris_orbit` cleanly inside the open upper Ferris orbit loop (`0%` ramp occlusion, fed by orbit & bumper rebounds); documented all 7 Kraken Spire engine behaviors in `design.md` and added transparent `spire_hidden` frame (`toy_rising_kraken.png`, 6 frames) so emergence growth plays purely frame-by-frame at constant `0.80` scale! |

### Abyss Carnival v5 Quality Checklist & Self-Critique
- [x] `check_layout.py`: **`No problems found`**, **`GUARDED hole_maw_lock`**, `0 FLAT`, `0 STUCK`, `0 OPEN`, `0 COVERED`, `0 NO SHOT`, `0 NAME`.
- [x] Visual & overlay audit: Verified `preview.png`, `preview_gameplay_iphone_16_pro_max.png`, `preview_gameplay_ipad_13_portrait.png`, `backglass.png`, `title.png`, `/tmp/abyss_final_overlay.jpg`, and `/tmp/abyss_sockets_audit.png` (`74/74` dark sockets).
- [x] Release audit: `56/56` PNGs 8-bit `<=4096 px` `<16 MB` stripped with `0` corner alpha; `36/36` WAVs 48 kHz 16-bit stereo PCM (`14.82 MB` music, `0.06 dB` max seam, `0` abrupt SFX tails); ball brightness `150.6/255`; unlit flasher `68.4/255`; zero private paths or secrets.
- **Honest Self-Critique:**
  - `spinner_ferris_orbit` sits in the upper-right Ferris orbit channel (`[426, 212]`) behind the Anglerfish Maw and Tidal Coaster entrance, so it is fed by orbit loops and bumper rebounds rather than a first-flight flipper straight shot; that matches classic pinball orbit-spinner design and keeps it 100% unoccluded.
  - `hole_ticket_booth` has `0+2` first-flight straight hits from `flip_right` (fast-ball skill shot, intentionally flanked by `target_booth_left`/`right` guards), plus easy rebound/cradle access off `flip_upper_left` and left bank shots.
  - Five minor `NARROW` informational notices (`25–33 u` vs `22 u` ball) remain in tight trim zones (e.g. `25 u` between `sling_right` and `wall_right_inlane_div`, `32 u` center drain gap between main flippers) — all strictly wider than the `22 u` ball with zero stuck spots.

---

## 2. Rebuild Commands
```bash
python tools/art/tables/abyss_carnival/build_export.py --masters-dir <masters-dir>
python tools/art/tables/abyss_carnival/build_gameplay_previews.py
```
