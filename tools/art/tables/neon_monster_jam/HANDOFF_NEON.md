# Voltage Fang Festival (`neon_monster_jam`) — Handoff & Final Self-Check

**Display Title:** **Voltage Fang Festival** (official name picked by Ryan; stamped cleanly onto `export/title.png` & `export/backglass.png`; internal directory & table ID remain `neon_monster_jam`)
**Layout status:** **SETTLED** — 2026-12-24 15:52 EST (20:52 UTC)
**Art, Sprites, Audio, UI Skin, 12-Screen Previews & 120 Hz Shows:** **COMPLETE** — 2026-12-24 16:45 EST (21:45 UTC)
**Total `neon_*` API spend:** **`$4.8910`** (well inside the `$20.00` cap)

---

## 1. Self-Check Against Every Brief & Reviewer Gate

- **Measurements match the final painting (`check_painting.py`, `check_layout.py --overlay`, `check_frames.py`, `check_export.py`):**
  - `background.png` (`1152x1960`) and `background_hi.png` (`1728x2940`) match `layout.json` (`576 x 980`, ball diameter `22.0 u`) wall-for-wall and socket-for-socket with **0 off-center lamps** across all 63 sockets.
  - Zero baked moving parts or overhead ramps in `background.png` / `background_lit.png` (upper-right turntable well is an empty dark recessed motor bay; lower-right shooter channel is empty dark brushed steel; zero flippers, slingshots, bumper caps, targets, toys, characters, or pinballs painted onto the deck).
  - Drawn sprite dimensions match collision shapes 1:1 with zero hit-frame shrinkage (`check_frames.py` + `check_export.py`): sleek 4.41:1 main flippers (`length 108 u`, `baseRadius 13.8 u`, `tipRadius 6.8 u`, locked 1:1 `122 x 28 u` solid bodies and exact pivot hubs), slanted-bottom right speaker slingshot (`sling_amp_right` matches `[[466, 686], [466, 766], [402, 812]]`), 4 drum-kit bumpers (`40 u` solid diameter), 6 drop targets, 8 upright `14 x 22 u` speaker standup targets, both `49 u` vinyl/lightning spinners, captive triangular crystal guitar pick, and hexagonal `rising_pyro_riser` (`opening` `r=36 u`, `solid` `r=23 u`).
- **No stuck balls with the rising obstacle DOWN and UP (`check_layout.py`):**
  - `check_layout.py` reports **`No problems found`** (0 `STUCK`, 0 `FLAT`, 0 `BLOCKED`, 0 `OPEN`, 0 `COVERED`, 0 `NAME`, 0 `MISSING`, 0 close lamp pairs).
  - Guarded lock verified: **`GUARDED  hole_kaiju_mouth is closed while the drop targets that guard it (jam) are up, as it should be`**.
  - Ballistic eject trajectories verified obstacle-free under game gravity (`G = 950 u/s^2`) both with `rising_pyro_riser` DOWN and UP: `hole_stage_vuk` (`[-0.914, -0.407]`, speed `260`) arches cleanly above the drum kit to land on `flip_left` (`x=188.4`), and `hole_soundboard_scoop` (`[-0.940, 0.342]`, speed `465`) delivers straight onto `flip_left` (`x=193.5`).
  - Real game-engine `SHOTS` verified from both flippers to both wing-sweep ramps, both spinners, both drop banks (`J-A-M` and `R-O-K`), guarded `hole_kaiju_mouth` (drops down), `hole_soundboard_scoop`, `captive_guitar_pick`, `target_amp_a/p`, and `target_solo_1..3`.
- **Every moving & animated part has discrete image assets (`export/sheets.json`):**
  - 26 sprite sheets exported at 4 px/unit with size, frame order, timing, anchor/pivotsNorm, and triggers: bright reflective chrome `ball.png` (mean luminance lifted to `~155/255`), `flippers.png` (2x2 rest/flash), `plunger_rod.png` + `plunger_spring.png` (4 discrete compression frames), `bumper_drums.png` (4 voices x idle/hit), `slingshots.png` (rest/kick), `spinner_vinyl.png` (6 genuinely distinct 3D angles), `rollovers.png`, `drop_targets.png`, `standup_targets.png`, `captive_guitar_pick.png`, `gates_and_mechs.png`, modular 3-layer `toy_kaiju_head/jaw/throat.png`, 2-layer `toy_vinyl_platter/tonearm.png`, 2-frame dramatically distinct idle/cheer `char_blue_guitarist.png` and `char_yellow_drummer.png`, 6-frame constant-scale growth-baked `toy_rising_pyro.png` (`hatch_closed`, `hatch_open_strobe`, transparent `pyro_hidden`, `pyro_emerging`, `pyro_up_idle`, `pyro_up_hit`), 4 overhead ramps/wireforms, 8 pearl-free crystal `inserts.png`, and dark-ruby `flashers_and_fx.png` (`flasher_off` luminance `65.1/255` — zero silver-ball confusion!).
- **Every event has an original theme-matched sound (`audio/audio.json`, 35/35 WAVs PASS):**
  - 3 original `lyria-4` rock-concert music loops (`138 / 158 / 170 BPM`, exact 64 beats each, `14.35 MB` combined < 25 MB, **`0.00 dB` seam step**, zero intro/outro silence, generated from untouched raw masters so re-runs never shorten loops).
  - 32 original 48 kHz 16-bit stereo PCM SFX covering every hardware ID and all 8 core triggers (`flip_left`, `flip_right`, `launch`, `holeOut`, `nudge`, `tilt`, `ballSaved`, `extraBall`), every SFX with 2 ms fade-in and 18 ms cosine tail fade-out (0 abrupt clicks, 0 orphans, 0 missing).
- **Originality, Naming & Technical Export Audit:**
  - Official title **VOLTAGE FANG FESTIVAL** stamped cleanly inside the empty concert-truss plaques of `export/title.png` and `export/backglass.png` via sculpted glyphs; zero legacy `"Neon Monster Jam"` text anywhere players see.
  - Zero `"Mosh"` / `"Mosh Pit"` names anywhere (renamed to 100% original **Kaiju Roar Multiball**, **Stage-Dive Frenzy** `lamp_mode_stage_dive`, **Backstage Vault Lock**).
  - All 6 reviewer ruleset clarifications resolved in `design.md` AND every base point value, timer, bonus formula, lamp state, 49 two-line messages, and audio mix/gain/priority/ducking rule codified directly in `layout.json` (`rules`, `messages`, `presentation`, `shows`) and `audio/audio.json` (`mix`, `gain`, `priority`, `duckMusicDb`) — zero code-invented defaults left open.
  - 34 bespoke 120 Hz stadium-concert shows in `layout.json["shows"]` answering 100% of table hardware IDs and game events (`check_shows.py` 0 points, 0 quiet parts, 0 quiet events), with seizure-safe `<= 2.2 Hz` large-area flashes, full Reduce Motion rules, and 30 FPS motion preview clips + storyboards rendered into external `motion/neon_monster_jam/`.
  - All exported PNGs (`export/`, `interface/export/neon_monster_jam/`, `preview*.png`, `previews/*.png`) pass 8-bit, IHDR/IDAT/IEND-only, `<= 4096 px`, `< 16 MB`, and `0` transparent corner alpha. Zero home-directory or private machine paths anywhere in the repo.
  - All 12 device screens from the brief validated in `ui_neon.json` and rendered as normal mid-game gameplay previews in `previews/` (`>= 44x44 pt` touch areas, simultaneous flippers, zero iPad `32x32 pt` bottom-corner violations, slim amp-head top bar, calm uncluttered tactile controls, open dark glass message bay on wide panels with zero bar obstruction, dark smoked-glass key-help bezel on desktop).

---

## 2. How Voltage Fang Festival Differs From Every Other Board (`compare_boards.py`)

- **Positional uniqueness:** Only **1/30** vs Original game, **2/33** vs Abyss Carnival, and **2/34** vs Molten Sugar Kingdom!
- **vs. Original game (`768x960` 4:5):** Original uses a symmetric rounded arch, full-height right shooter lane, symmetric level bottom flippers, twin triangular slingshots, top-center 3 rollover lanes, and an upper-right mini-flipper. Neon uses a tall sleek `576x980` faceted asymmetric stadium-truss canopy, a half-height mid-right high-piston launch chute, staggered left-high/right-low long main flippers (zero upper flippers), zero left slingshot, and a mid-left hexagonal rising tower.
- **vs. Abyss Carnival (`640x960` 2:3):** Abyss uses a symmetric dome arch, full-height right shooter lane, symmetric level bottom flippers + twin triangular slingshots + mid-left upper flipper, two holes on the left, four targets on the right, top-center 4-bumper reef, and a lower-center circular rising Kraken spire. Neon flips holes to center & right (`hole_kaiju_mouth`, `hole_stage_vuk`, `hole_soundboard_scoop`), moves targets to left & upper-left (`A-M-P`, `target_solo_1..3`, `R-O-K`), drops to pure 2 staggered long flippers with zero left slingshot and no right outlane, puts its 4-bumper Drum Kit mid-right beneath an upper-right spinning Vinyl Turntable, and places a **hexagonal** rising Pyro Amp-Tower on the **mid-left stage wing**.
- **vs. Molten Sugar Kingdom (`720x960` 3:4 widebody):** Molten uses a widebody symmetric arch, full-height far-left shooter lane, 4 flippers (left-low/right-high staggered bottom + lower-left wing flipper + mid-right flipper), zero slingshots, lower-right giant kicker bumper, and an upper-center circular rising anvil. Neon uses a sleek narrow faceted truss roof, a half-height right Amp-Cannon chute, pure 2 flippers with the opposite left-high/right-low stagger, one high-right crimson speaker slingshot, twin wing-sweep perimeter ramps framing the turntable, and a mid-left hexagonal rising Pyro Amp-Tower.

---

## 3. Remaining Minor Notes / Tradeoffs (Transparent Disclosure)
- Four secondary targets (`hole_stage_vuk` which serves primarily as the backstage subway eject cannon, `target_amp_m` flanked by `a`/`p`, and the two top-right DJ speakers `target_speaker_hi`/`sub` beside the Vinyl Turntable) are reached via turntable/orbit/bumper rebounds rather than direct first-flight flipper beams; `design.md` reflects this accurately (e.g., Amp Overload allows repeated hits on any standup target).
- Three minor informational `NARROW` clearances (`23–26 u`, still wider than the `22 u` ball diameter, zero `STUCK` or `BLOCKED`) exist beside `diverter_stage_right`, `flip_right` lower apron, and `drop_rok_k` backing wall.
- Two rectangular LED bars (`lamp_mode_stage_dive` and `lamp_mult_2x`) sit cleanly inside their recessed dark rectangular VU-meter bezels rather than circular sockets, so `check_painting.py`'s circular-socket detector flags those 2 rectangular bays as expected.
