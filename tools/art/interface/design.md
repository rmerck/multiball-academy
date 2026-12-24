# Multiball Academy — Sculpted Arcade Interface Design

## 1. Creative Direction: Tactile Physical Hardware, Zero Flat UI

Every control, marquee, button, jewel lamp, frame, and letterform in **Multiball Academy** is authored as **photorealistic sculpted 3D arcade hardware** matching the richness, saturation, cast shadows, and glossy material fidelity of the table style bibles. There are **no flat rectangles, no scripted UI gradients, and no system-font labels** anywhere in the player-facing interface.

### Material Grammar
- **Structural Chassis:** Mirror-polished riveted chrome, tarnished antique brass filigree, carved scallop-shell & coral scrollwork, and knurled mechanical bezels lit consistently from the **upper-left**.
- **Luminous Elements:** Bent electric-cyan (`#00F6FF`), hot-magenta (`#FF1EA8`), acid-lime (`#B8FF1A`), ultraviolet (`#B42AFF`), and amber-gold (`#FFD040`) glass neon tubes paired with warm incandescent carnival marquee bulbs.
- **Display Optics:** Deep recessed dark smoked-sapphire glass bays (`#050B1C`) that frame glowing artwork glyph strings at crisp high contrast without visual clutter.
- **Color-Coded Ergonomics:**
  - **Left Flipper:** Bioluminescent electric-cyan jellyfish glass paddle with chrome pinball bat inlay.
  - **Right Flipper:** Hot-magenta jellyfish glass paddle with chrome pinball bat inlay.
  - **Launch Medallion:** Faceted emerald-gold torpedo dome ringed by cyan neon and incandescent carnival bulbs.
  - **Left / Right Nudge:** Beveled chrome-and-brass chevron actuators housing faceted ultraviolet amethyst crystals.
  - **Pause Medallion:** Circular riveted chrome-and-brass medallion with hot-magenta crystal pause bars.

---

## 2. Dynamic Typography: Sculpted Artwork Glyph Sheets

All changing numbers and labels (scores, ball counts, multipliers, active modes, button labels, and table titles) render on their own transparent layer from two pre-rendered 3D RGBA glyph atlases with exact pixel metrics in [`export/glyphs_metrics.json`](export/glyphs_metrics.json):

1. **`score_gold` (`export/glyphs_score.png`):** Riveted brushed-steel housings with incandescent warm-gold neon tube numerals `0-9`, `,`, `:`, `+`, `X` for scores, jackpots, and multipliers.
2. **`arcade_cyan` (`export/glyphs_arcade.png`):** Beveled mirror-chrome and electric-cyan backlit display alphabet `A-Z`, `0-9`, `!`, `-`, `/`, `:`, `+`, `.` (supports additive jewel tinting for magenta/gold/lime callouts).

---

## 3. Adaptive Device Layouts & Touch Ergonomics

All exact coordinates, recessed text bays, and touch hitboxes live in [`ui.json`](ui.json). Every interactive touch area is validated programmatically to be **`>= 44 x 44 pt`** and strictly outside the notch / Dynamic Island and home-indicator safe areas:

### iPhone Portrait (`1320 x 2868` px / `440 x 956` pt @3x)
- **Top Safe Margin (`0..62 pt`):** Clear of Dynamic Island; bioluminescent surround fills full bleed behind the notch.
- **Top Scoreboard Marquee (`hud_strip.png`):** Seated directly below safe area (`62..182 pt`), containing the cyan Score Bay, magenta Ball/Multiplier Bay, 7 live sculpted jewel indicator lamps, and the seated Pause medallion (`56 x 56 pt` hitbox).
- **Playfield (`4:5`, `1320 x 1650` px):** Full edge-to-edge width (`y = 186..736 pt`) with zero HUD overlap.
- **Bottom Lockdown Control Deck (`hud_deck.png`):** Seated flush below the playfield (`734..922 pt`), ending `34 pt` above the bottom edge (clear of home indicator). Houses the angled Left/Right Flipper paddles (`153 x 125 pt` hitboxes extending to screen edges), center Launch medallion (`110 x 110 pt`), and upper-pocket Left/Right Nudge chevrons (`64 x 52 pt`).

### iPad Portrait (`2064 x 2752` px / `1032 x 1376` pt @2x)
- Framed by full-bleed Abyss Carnival surround art on both flanks.
- Top `hud_strip.png` centered over the `1440 x 1800` px playfield, with the sculpted `hud_deck.png` lockdown bridge flush underneath and `26 pt` clear above the `20 pt` home indicator.

### iPad Landscape (`2752 x 2064` px / `1376 x 1032` pt @2x)
- **Playfield (`1544 x 1930` px):** Anchored left-of-center with full vertical height.
- **Side Backbox Scoreboard Tower (`hud_panel.png`):** Full-height sculpted vertical backbox on the right containing four stacked smoked-glass bays (Score, Ball/Mult, Mode Banner, Mission Progress), 6 live jewel indicator lamps, and a brushed-steel lower hardware dock housing the Launch (`110 x 110 pt`) and Pause (`92 x 92 pt`) medallions.
- **Flanking Thumb Controls:** Sculpted Left Flipper + Left Nudge anchored in the lower-left surround (`>= 120 x 85 pt`), and Right Flipper + Right Nudge anchored below the scoreboard tower in the lower-right thumb zone.

### Title & Table Select (`title_ipad` / `title_iphone`)
- Full-bleed 4K **Grand Arcade Cathedral** (`title_backdrop.png`) crowned by the sculpted 3D **`MULTIBALL ACADEMY`** pinball-bumper crest (`title_logo.png`).
- **Carousel Stage:** Selected table backglass art sits physically *behind* the genuine alpha-cutout window of **`table_card_frame.png`**, flanked on iPad by dimmed adjacent tables (`Molten Sugar Kingdom`, `Neon Monster Jam`).
- **Action Push-Bars:** Golden-emerald hero **`btn_play`** (`PLAY`) paired with sapphire-cyan **`btn_menu`** push-bars (`TABLES`, `SCORES`, `OPTIONS`) in `normal`, `focused`, and `pressed` states.

---

## 4. Motion, Tactile Feedback & Transitions

- **Button & Paddle Actuation:** Swap `normal -> pressed` sprites immediately on touch-down (0 ms latency, pixel-locked registration) with subtle `-1.5%` physical press scale on medallions and `+2 px` downward travel on marquee push-bars; spring back over `90 ms` (`easeOutBack`) on release.
- **Launch Medallion Charge:** While held/pulled, pulse the emerald-gold dome bloom smoothly (`<= 2.5 Hz` max — strictly under the 3 Hz photosensitivity cap) as spring tension rises, flashing `ctrl_launch_pressed` on fire.
- **Nudge Impulse:** Brief `60 ms` horizontal chassis recoil (`±4 pt`) synced with `ctrl_nudge_*_pressed` amethyst crystal flare.
- **Score Roll-Up & Jewel Lamps:** Numerals roll smoothly using `score_gold` glyphs; jewel lamps step cleanly across `hud_jewels.png` frames (`unlit`, `cyan`, `magenta`, `lime`, `gold`, `ultraviolet`) with `<= 2 Hz` slow carnival chase during Multiball.
- **Screen Transitions:** Title -> Table launches with an iris/spotlight zoom into the selected `table_card_frame` (`320 ms` cubic ease) as the `hud_strip` drops gently from above and `hud_deck` slides smoothly up into cabinet lock. Pause opens `dialog_frame.png` at `92% -> 100%` scale over a `55%` darkened playfield vignette.

---

## 5. Multi-Table Skinning Contract

When adding **Molten Sugar Kingdom** and **Neon Monster Jam**, the layout engine reuses `ui.json`, `glyphs_score.png`, `glyphs_arcade.png`, `title_logo.png`, `table_card_frame.png`, and `dialog_frame.png` unchanged, swapping only `tableSkins.<slug>` (`hud_strip`, `hud_deck`, `hud_panel`, and the 6 normal/pressed control layers).
