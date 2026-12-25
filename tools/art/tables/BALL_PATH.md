# Ball Path, Elevation, Layering, Mechanical Handling & Ball Trail Specification

**Version:** 1.5  
**Applies to:** All bundled tables (`abyss_carnival`, `molten_sugar_kingdom`, `neon_monster_jam`) and every future Multiball Academy pinball table.  
**Target frame rate:** 120 Hz continuous interpolation (graceful degradation to 60 Hz; zero single-frame teleports, zero stop-start hand-over hitches, zero disappearing rollback frames, zero stepped spring jumps).

---

## 1. Design Goal

Every moment a steel ball is served, pulled, launched (manual or auto), rolling, climbing a ramp, rolling back down a missed ramp, passing through a funnel or tube mouth, crossing under another ramp or sculpture, dropping off a wireform, captured by a hole/scoop/cauldron, traveling underground by subway, lifted by a VUK, colliding with a rising tower, or draining must read as physically grounded, optically coherent, and deliberate:

- **Continuous elevation (`z`)** drives ball scale, cast shadow offset/softness/opacity, and subtle top-light lift at 120 Hz — never a 1-frame snap between flat and raised.
- **Explicit numeric `zLayer` bands + pixel-registered split artwork layers** let a ball travel *inside* translucent acrylic tubes, *through* brass/copper funnel collars and trumpet mouths, *behind* foreground monster heads/wheels/canopies/rising tower domes, and *underneath* higher crossing ramps — without ever drawing over structures that stand above it.
- **Speed-continuous `TransitionSpec` choreography** animates every tube mouth exit, funnel drop, cauldron whirlpool plunge, wireform drop-to-deck (timed to land cleanly before inlane rollovers), missed-ramp rollback exit, hole capture/hidden-hold/eject, 3-phase subway travel (zero cross-table teleports, zero added hold latency!), drain descent, ball serve, and multiball/ball-save auto-plunger sequence with explicit sprite-mapped FX, lighting, and distinct per-table Foley sound.
- **Grounded plunger choreography** keeps the ball visibly supported at rest and throughout pull (zero resting tip gap, zero floating ball), compresses the spring continuously without width or color jumps, and animates a visible multi-frame strike and damped rebound on both manual and auto launches.
- **Unbroken continuous comet-ribbon ball trails** replace discrete polka-dot stamps at high speeds and use high-contrast per-table and per-ramp colors so fast shots read cleanly on every surface.

---

## 2. Coordinate System, Continuous Elevation (`z`) & Ball Trails

All positions are in each table's native `units` coordinate space (`width x height`, origin top-left, `+x` right, `+y` down toward the flippers).

### 2.1 Normalized Elevation `z`

| `z` range | Physical meaning | Typical visual behavior |
|---|---|---|
| `-0.45 .. -0.05` | Below deck (inside a lock hole, scoop pocket, VUK well, cauldron vortex, drain pit, or serve trough) | Ball shrinks toward `0.52..0.75`, dims/tints into pocket, fades out behind rim/clipper |
| `0.00` | Rolling on the playfield deck | Base scale `1.00`, tight deck contact shadow |
| `0.05 .. 0.35` | Wireform exit slope, brief airborne drop, or scoop kick | Slight scale lift, shadow detaching/reconnecting smoothly |
| `0.35 .. 0.60` | Wireform return rails (`rail_*`) | Moderate scale (`~1.04..1.05`), medium drop shadow onto deck |
| `0.60 .. 0.80` | Mid-elevation ramp (lower bridge in an X-crossover, mid acrylic tube) | Elevated scale (`~1.06..1.07`), softer offset shadow |
| `0.80 .. 1.00` | High-elevation ramp (upper bridge, coaster crest, cauldron spout) | Peak scale (`~1.08..1.09`), widest soft cast shadow, bright overhead specular lift |

### 2.2 `presentation.ballVisuals` Schema

Every table's `layout.json` defines `presentation.ballVisuals`:

```json
"ballVisuals": {
  "interpolate120Hz": true,
  "rollSpinFromVelocity": true,
  "darkContrastRimPx": 2.5,
  "shadowOffsetUnits": [3.5, 5.5],
  "shadowAlpha": 0.72,
  "shadowBlurUnits": 2.0,
  "elevatedScale": 1.09,
  "elevatedShadowOffsetUnits": [8.5, 13.0],
  "elevatedShadowAlpha": 0.42,
  "elevatedShadowBlurUnits": 5.5,
  "elevatedHighlightLift": 0.14,
  "belowDeckMinScale": 0.56,
  "belowDeckShadowAlpha": 0.0,
  "shadowZLayerOffset": -1
}
```

**120 Hz evaluation for any ball at elevation `z`:**

- For `z >= 0.0` (`u = clamp(z, 0.0, 1.0)`):
  - `scale = lerp(1.0, elevatedScale, u) * transitionScaleMul`
  - `shadowOffset = lerp(shadowOffsetUnits, elevatedShadowOffsetUnits, u)`
  - `shadowAlpha = lerp(shadowAlpha, elevatedShadowAlpha, u) * ballAlpha`
  - `shadowBlur = lerp(shadowBlurUnits, elevatedShadowBlurUnits, u)`
  - `highlightLift = elevatedHighlightLift * u` (subtle overhead key-light lift; never washes out the ball's contrast rim)
- For `z < 0.0` (`d = clamp(-z / 0.45, 0.0, 1.0)`):
  - `scale = lerp(1.0, belowDeckMinScale, d) * transitionScaleMul`
  - `shadowAlpha = shadowAlpha * (1.0 - d)`
  - Ball renders behind the deck opening's rim/occluder (`zLayer = 15`).

> **Shadow drawing rule:** Draw deck-level and elevated cast shadows onto the surface underneath (`zLayer = 18` for playfield deck shadows, or `trackBedZLayer + 1` for shadows falling onto an acrylic ramp bed) so shadows never float on top of unrelated upper rails.

### 2.3 Continuous Comet-Ribbon Ball Trails (`presentation.ballTrail`)

Every table defines a unified `presentation.ballTrail` block replacing spaced circular stamps with an unbroken tapered luminous ribbon:

```json
"ballTrail": {
  "enabled": true,
  "shape": "continuous_ribbon",
  "sampleIntervalSec": 0.004,
  "maxSampleSpacingUnits": 4.0,
  "trailDurationSec": 0.14,
  "maxPoints": 36,
  "normalMinSpeedUnitsPerSec": 460.0,
  "fullOpacitySpeedUnitsPerSec": 920.0,
  "coreWidthUnits": 8.5,
  "outerWidthUnits": 17.5,
  "tipTaperExponent": 1.45,
  "blend": "additive",
  "zLayerOffsetFromBall": -1,
  "deckColor": { "core": "#FFF5CC", "outer": "#FF3EC8", "alpha": 0.78 },
  "rampColors": {
    "ramp_tidal_coaster": { "core": "#E8FFFF", "outer": "#38FFF2", "alpha": 0.80 },
    "ramp_abyss_drop": { "core": "#FFE8FA", "outer": "#FF44D8", "alpha": 0.80 },
    "default": { "core": "#FFF5CC", "outer": "#FFE14D", "alpha": 0.76 }
  },
  "multiballDistinctColors": true,
  "multiballPalette": [
    { "core": "#FFF5CC", "outer": "#FF3EC8" },
    { "core": "#FFFDE0", "outer": "#FFE14D" },
    { "core": "#E8FFFF", "outer": "#38FFF2" },
    { "core": "#F0FFE0", "outer": "#9DFF4D" },
    { "core": "#FFF0E0", "outer": "#FF7A38" }
  ],
  "bandStageScaling": null,
  "reduceMotion": {
    "alphaMul": 0.45,
    "durationMul": 0.65
  }
}
```

- **Why `continuous_ribbon` + `maxSampleSpacingUnits: 4.0`:** At `1,000..1,600 u/s`, subdividing any step larger than `4.0 u` into a continuous tapered polyline mesh (core + soft outer halo) produces a silky unbroken streak instead of separated dots.
- **Trail layering:** Always draws at `ballCurrentZLayer - 1` so a trail on a lower wireform or ramp stays cleanly *behind* upper ramps, wheels, and monster heads right alongside its ball.
- **Contrast:** Each table chooses a deck color contrasting strongly against its playfield painting (magenta-gold on Abyss's cyan water deck; white-hot molten gold on Molten's dark basalt; electric cyan-white on Voltage's dark indigo stage) and switches to a contrasting `rampColors[rampId]` inside colored acrylic chutes.

---

## 3. Numeric `zLayer` Render Stack

The engine renders every drawable element sorted ascending by integer `zLayer` (preserving legacy `layer` string names for backward compatibility). Higher `zLayer` draws in front of lower `zLayer`.

| `zLayer` | Band name | What renders here |
|---:|---|---|
| `0` | `background` | Static opaque playfield deck painting (walls, lanes, unlit sockets) |
| `10` | `under_ball` | Lamp inserts, rollovers, floor characters, toy bases/throats, closed rising-obstacle hatches, drain recess |
| `15` | `ball_below_deck` | Balls descending into or lifting out of holes, VUK wells, scoops, drain pits, or serve troughs (`z < 0`) |
| `18` | `ball_deck_shadow` | Soft cast shadows projected onto the playfield deck |
| `20` | `ball_plane` | Playfield balls (`z == 0`), flippers, bumpers, slingshots, drop/standup targets, spinners, plunger rod & spring, rising-obstacle collision base when UP |
| `25` | `low_overhang` | Low playfield overhang hardware (articulated jaws, kickback covers, bottom drain arch/apron lips, shooter-lane trough lip) |
| `26` | `rising_tower_dome_over` | Perspective upper-dome overhang of tall rising obstacles (e.g., Voltage `rising_pyro_riser` upper head) so balls passing behind the tower's base never draw over its elevated head |
| `30` | `wire_bed` | Wireform return rails (`rail_*` support tracks & twin guide rods) |
| `35` | `ball_wire` | Balls riding wireform returns (`z ~ 0.12..0.56`) and airborne balls during wire-to-deck drop |
| `40` | `wire_over` | Wireform front retaining crossbars & upper catcher collars (`rail_*_over`) |
| `50` | `mid_ramp_bed` | Mid-elevation ramp track floor & brackets (lower ramp in a crossover, mid-height acrylic tube bed) |
| `55` | `ball_mid_ramp` | Balls riding mid-elevation ramps (`z ~ 0.0..0.78`) and rolling back out of mid-ramp mouths until clear of the painted entrance |
| `60` | `mid_ramp_over` | Mid-elevation ramp translucent acrylic glass hood, front retaining rails, entry/exit funnel collars (`ramp_*_over`) |
| `65` | `mid_toy_canopy` | Foreground toy canopies overhanging deck & low wireforms (e.g., Anglerfish upper canopy, Ticket Booth roof, King Caramel armor/crown) |
| `68` | `receiver_bed` | Elevated receiver back-half & liquid interior (e.g., Molten Sugar Kingdom cauldron pot & boiling caramel vortex) |
| `70` | `high_ramp_bed` | High-elevation ramp track floor & brackets (upper ramp in a crossover, high coaster/spout track) |
| `72` | `high_toy_sculpt` | High freestanding sculptural toys standing over low wireforms (e.g., Abyss Ferris wheel) |
| `75` | `ball_high_ramp` | Balls riding high-elevation ramps (`z ~ 0.0..1.00`), rolling back out of high-ramp mouths, and plunging into elevated receivers |
| `80` | `high_ramp_over` | High-elevation ramp translucent acrylic glass hood, front trumpet lips, sculpted exit catcher elbows, side rails (`ramp_*_over`) |
| `82` | `receiver_front_rim` | Elevated receiver front lip/rim occluding plunging balls (e.g., front copper rim of Molten Sugar Kingdom cauldron) |
| `85` | `foreground_centerpiece` | Tallest foreground centerpiece sculptures standing in front of ALL ramps (e.g., Voltage Fang Festival Kaiju head, dorsal crest & horns) |
| `90` | `fx_over_all` | Flasher domes, additive blooms, sparks, splashes, landing ripples, launch glints |

### 3.1 Multi-Part Split Artwork Contract (`renderLayers`)

Any ramp, rail, toy, or rising obstacle that needs the ball to pass *between* its back/bed and its front/hood/rim defines `renderLayers` (or `overhangLayer` on `risingObstacles`) while keeping its existing top-level `sheet` field pointed to the base/bed layer:

```json
"renderLayers": [
  { "id": "bed", "sheet": "ramp_tidal_coaster", "zLayer": 70, "opacity": 1.0, "blend": "normal" },
  { "id": "hood_and_mouth_over", "sheet": "ramp_tidal_coaster_over", "zLayer": 80, "opacity": 1.0, "blend": "normal" }
]
```

**Strict Registration Invariant (mandatory for all split assets):**

1. Every split PNG (`*_over.png`, `*_rim_over.png`, `*_dome_over.png`) MUST have the **exact same `cellPixels`, `cellUnits`, and `anchor` (or `placement`)** in `export/sheets.json` as the parent sheet it was derived from.
2. When composited together (`bed` then `over`) with no ball present, the silhouette aligns pixel-for-pixel with the parent art (plus any deliberate new hand-over hardware such as a trumpet exit catcher elbow, strictly inside the same bounding box).
3. Translucent acrylic/glass tube covers use alpha `0.24 .. 0.40` over the ball lane with opaque specular ribs and opaque metal mouth rims/funnel hoops (`alpha = 1.0`), so the silver ball stays bright and unmistakable while visibly enclosed inside the tube.

---

## 4. Per-Ramp Elevation, Tube Optics & Rollback Handling

Each entry in `layout.json -> ramps[]` (both `elevated_ramp` and `wireform_return`) adds:

| Field | Type | Description |
|---|---|---|
| `zLayer` | `int` | Base track bed `zLayer` (`30`, `50`, or `70`). |
| `ballZLayer` | `int` | `zLayer` of the ball while riding this track (`35`, `55`, or `75`). |
| `renderLayers` | `array` | Ordered list of `{id, sheet, zLayer, opacity, blend}` split layers. |
| `pathZ` | `float[]` | Normalized height `z` at every waypoint in `path` (exact same length as `path`; smoothly interpolated at 120 Hz). For wireforms, the final 2–3 waypoints slope gently downward (`~0.42 -> 0.24 -> 0.12`) before the open wire tip so the final airborne drop onto the deck is crisp and completes before the inlane rollover! |
| `coveredSegments` | `array` | Optional optical tint/glare ranges `[{"fromIndex", "toIndex", "coverType", "ballTint", "ballTintMix", "brightnessMul"}]`. |
| `rollbackTransition` | `RollbackSpec?` | Required on every `elevated_ramp` whose painted entrance extends past `path[0]`. Prevents the ball from dropping to `zLayer = 20` underneath the ramp entrance lip when rolling back down a missed shot. |
| `exitTransition` | `TransitionSpec?` | Required hand-over at the end of every ramp and wireform. |

### 4.1 `RollbackSpec` (Eliminating Disappearing Rollback Frames)

```json
"rollbackTransition": {
  "keepBallZLayerUntilClear": true,
  "clearDistancePastEntryUnits": 34.0,
  "exitHeadingVector": [-0.80, 0.60],
  "zDropStartUnits": 24.0,
  "startZ": 0.12,
  "endZ": 0.0,
  "deckZLayer": 20,
  "landingSound": null
}
```

**How it runs at 120 Hz:** When a ball fails to crest an elevated ramp and reverses past `path[0]` onto the playfield, the engine keeps the ball at `ramp.ballZLayer` (above the ramp's `bed`, below the ramp's `_over` entrance collar!) until the ball's center has moved `clearDistancePastEntryUnits` past `path[0]` along the reverse entry tangent (outside the painted entrance flare), linearly lowering `z` from `startZ` to `0.0`, and then hands off to `deckZLayer = 20`. Zero vanished frames!

---

## 5. Unified Hand-Over & Mechanical Transition Schema (`TransitionSpec`)

Every hand-over — tube exit, funnel drop, cauldron whirlpool plunge, wireform drop-to-deck, hole capture, subway underground travel, VUK lift & eject, saucer scoop capture/eject, drain descent, and ball serve — uses ONE consistent `TransitionSpec` schema:

```json
{
  "type": "tube_exit_handoff | funnel_drop | wire_drop_to_deck | whirlpool_sink | hole_capture | subway_underground | vuk_lift_eject | scoop_capture | scoop_eject | drain_trough | ball_serve_roll",
  "speedMode": "preserveEntrySpeed | fixedDuration",
  "minSpeedUnitsPerSec": 320.0,
  "maxSpeedUnitsPerSec": 900.0,
  "durationSec": 0.125,
  "maxDropDistanceUnits": null,
  "easing": "linear | easeOutQuad | easeInQuad | gravityArc",
  "waypoints": [[x0, y0], [x1, y1]],
  "continueFromVelocity": false,
  "startFromBallPosition": false,
  "entryVelocityBlend": "preserveEntryVelocity",
  "applyPlayfieldGravity": false,
  "gravityUnitsPerSec2": 870.0,
  "finishPastY": null,
  "targetPoint": null,
  "ejectStartPoint": null,
  "velocityDriftScale": 1.0,
  "zCurve": [
    {"t": 0.0, "z": 0.94},
    {"t": 0.55, "z": 0.72},
    {"t": 1.0, "z": 0.54}
  ],
  "zLayerCurve": [
    {"t": 0.0, "zLayer": 75},
    {"t": 0.42, "zLayer": 35}
  ],
  "scaleCurve": [
    {"t": 0.0, "scale": 1.0},
    {"t": 1.0, "scale": 1.0}
  ],
  "alphaCurve": [
    {"t": 0.0, "alpha": 1.0},
    {"t": 1.0, "alpha": 1.0}
  ],
  "tintCurve": [
    {"t": 0.0, "color": "#FFFFFF", "mix": 0.0},
    {"t": 1.0, "color": "#FFFFFF", "mix": 0.0}
  ],
  "clipCircle": null,
  "settleBounce": null,
  "events": [
    {
      "t": 0.48,
      "sound": "sfx_funnel_catch",
      "gain": 0.72,
      "fx": {
        "kind": "glint_ring",
        "sheet": "flashers_and_fx",
        "frames": ["fx_spark_1", "fx_spark_2"],
        "color": "#FF66C4",
        "pos": [422.0, 152.0],
        "scaleStart": 0.55,
        "scaleEnd": 0.95,
        "alphaStart": 0.92,
        "alphaEnd": 0.0,
        "durationSec": 0.20,
        "blend": "additive",
        "zLayer": 90
      },
      "lampPulse": {
        "ids": ["lamp_optional"],
        "color": "#45F5FF",
        "peak": 0.85,
        "durationSec": 0.18
      }
    }
  ]
}
```

### 5.1 Speed Continuity & Exact Timing Rules

- **Uniform motion-source contract (applies to every transition across all tables):**
  - When `"continueFromVelocity": true` (wire drops, VUK ejects, scoop ejects), **omit `"waypoints"`** — the engine advances the ball strictly along its true physics velocity and direction with zero waypoint conflict.
  - When a transition starts from a variable playfield position (hole captures, scoop captures, drains), set `"startFromBallPosition": true` with `"targetPoint": [x, y]` and `"entryVelocityBlend": "preserveEntryVelocity"` (paired with `"easing": "easeOutCubic"` or `"easeOutQuad"`) so the ball enters seamlessly at its real arrival speed and smoothly decelerates into the pocket without braking dead at the rim.
  - On every hole/VUK/scoop `eject`, `alphaCurve` MUST reach `1.0` (100% solid steel) strictly while `z <= -0.04` (below deck inside the dark well) so a ball is never semi-transparent above the playfield. Where a scoop sits under a canopy doorway (e.g., Abyss Ticket Booth), optional `"ejectStartPoint"` starts the ball cleanly inside the dark archway before stepping out along `ejectVector`.

1. **Ramp-to-wire hand-overs (`tube_exit_handoff`, `funnel_drop`) — C1 speed continuity (NO stop-start!):**
   - Use **`speedMode: "preserveEntrySpeed"`** with **`easing: "linear"`**!
   - At runtime, `effectiveDuration = clamp(waypointArcLength / clamp(entrySpeed, minSpeedUnitsPerSec, maxSpeedUnitsPerSec), 0.03, 0.18)`, falling back to nominal `durationSec` (`arcLength / typicalSpeed`).
   - Typical entry speeds in live play: Abyss pink tube `~400 u/s` (`51 u -> 0.125 s`), Abyss blue tube `~700 u/s`, Molten licorice bell `~540 u/s`, Voltage crowd surf `~420 u/s`, Voltage guitar `~560 u/s`. Because `easing` is `"linear"` and speed matches `entrySpeed`, the ball glides seamlessly through the mouth/funnel onto the wire with zero deceleration hitch or sudden jump!
2. **Cauldron plunge (`whirlpool_sink`) — viscous deceleration (`~350 u/s -> 0`):**
   - Use `speedMode: "fixedDuration"`, `durationSec: 0.24`, **`easing: "easeOutQuad"`** (starts at full spout entry speed `~350 u/s` and decelerates naturally into the boiling caramel vortex eye `(202.0, 204.0)`). Fires `splash_burst` FX + `sfx_cauldron_plunge` at `t = 0.08` right as the ball breaches the golden caramel!
3. **Wireform drops to deck (`wire_drop_to_deck`) — land cleanly BEFORE the inlane rollover!**
   - Real wireform exit speeds are `780..900 u/s`, and inlane rollovers sit only `8..55 u` past the wire tip!
   - Therefore: (a) slope `pathZ` gently downward along the final 2–3 wireform waypoints (`~0.42 -> 0.24 -> 0.12`, or `0.08` on Voltage left where `roll_left_inlane` sits `8 u` ahead) so the visible descent begins *on the sloping wire itself*, and (b) keep the airborne `wire_drop_to_deck` crisp and distance-clamped (`maxDropDistanceUnits` strictly `<` distance to rollover, `durationSec: 0.042` on Abyss [`34 u` < `44 u`], `0.028` on Molten [`22 u` < `28 u`], `0.024` on Voltage left [`16 u`, landing right onto the inlane star], `0.050` on Voltage right [`42 u` < `55 u`]), followed by a `0.055 s` deck `settleBounce` (`scaleBounce: 1.025`), `landing_ripple` FX, and `sfx_ball_land`! The ball touches down on the playfield BEFORE (or exactly at) the rollover switch — never triggering a rollover while floating in mid-air!
4. **Holes, Scoops & 3-Phase Subway Routing (`holes[].ballHandling`) — ZERO added latency!**
   - All sub-phase durations are **carved strictly out of the existing hold budgets** (`0.85 s` lock + `0.35 s` VUK = `1.20 s` total on Abyss & Molten; `0.64 s` lock + `0.35 s` VUK = `0.99 s` total on Voltage; `0.90 s` on saucer scoops; `0.35 s` on direct VUK hits):
     - **Lock hole (`hole_maw_lock`, `hole_cauldron_pour`, `hole_kaiju_mouth`):**
       - `capture` (`0.18 s` Abyss/Voltage; `0.24 s` Molten `whirlpool_sink`): ball glides/spirals behind rim (`z: 0 -> -0.40`, `zLayer -> 15`, `scale -> 0.56`, `alpha -> 0.0`).
       - `undergroundHold` (`0.67 s` Abyss, `0.61 s` Molten, `0.46 s` Voltage — sum equals `0.85 s` / `0.85 s` / `0.64 s` exact!): **`ballHidden: true`**, traveling invisibly along `subwayPath` with subtle `sfx_subway_rumble`! Zero sitting at full size on the lock hole, zero 1-frame teleport across the playfield!
     - **Destination VUK hole (`hole_geyser_vuk`, `hole_chocolate_vuk`, `hole_stage_vuk` — total `0.35 s` exact!):**
       - `subwayArrival` (`0.15 s` hidden charge & glowing `destinationFx` telegraph on the VUK well -> `0.20 s` vertical `vuk_lift_eject` arcing `z: -0.40 -> +0.48 -> 0.0`, `alpha: 0.0 -> 1.0` in `0.05 s`, detaching shadow + VUK burst FX & sound!).
       - Standalone direct capture into VUK (`0.35 s` exact!): `capture (0.09 s)` -> `undergroundHold (0.08 s, ballHidden: true, well glows)` -> `eject (0.18 s, vuk_lift_eject)`.
     - **Saucer scoops (`hole_ticket_booth`, `hole_overboil_vent`, `hole_soundboard_scoop` — total `0.90 s` exact!):**
       - `capture (0.16 s)` -> `undergroundHold (0.58 s, ballHidden: true)` -> `eject (0.16 s, scoop_eject)`.
5. **Drain (`layout.drain`) & Ball Serve + Auto-Launch (`layout.ballServe`):**
   - `drain`: triggers at the real game drain line (`triggerY`: `935.0` Abyss, `936.0` Molten, `958.0` Voltage — never higher, so recoverable flipper saves stay untouched!) and runs with `"continueFromVelocity": true`, `"applyPlayfieldGravity": true`, `"gravityUnitsPerSec2": 870.0`, `"finishPastY": height + 14.0`, and `"alpha": 1.0` throughout. Every lost ball — including slow balls rolling off an apron wall — continues rolling smoothly down under playfield slope gravity until completely clear past the lower board edge (or descending deeper into Molten's open copper drain pit) with zero mid-playfield fading, zero upward reversal, and zero clip slicing.
   - `ballServe`: `postDrainDelaySec: 0.18` then `0.24 s` `ball_serve_roll` emerging from the shooter trough lip onto `plunger.ballHandling.ballRestCenter` (`sfx_ball_serve`).
   - `ballServe.autoLaunchSequence` (Ball Save & Multiball staggered feeds every `0.75 s`): `serveDurationSec: 0.14` (`sfx_ball_serve`) -> `autoPullDurationSec: 0.10` (`autoPullFrac: 0.78`, rod & ball visibly draw back together as spring compresses!) -> `releaseStrike` (`0.038 s` visible strike pushing ball + `launch_glint` + `sfx_plunger_strike` + `0.10 s` damped rebound). Total active cycle `0.28 s` — fits effortlessly inside the `0.75 s` multiball cadence and NEVER spawns a ball flying past a frozen plunger!

### 5.2 Explicit FX Sprite Mapping (`flashers_and_fx`)

Every transition `fx` object references real existing frames from each table's `export/flashers_and_fx.png` sheet (zero unmapped or procedural-only names!):

| `fx.kind` | `sheet` | `frames` (Abyss / Voltage) | `frames` (Molten) | Typical `scaleStart -> scaleEnd` |
|---|---|---|---|---|
| `glint_ring` | `flashers_and_fx` | `["fx_spark_1", "fx_spark_2"]` | `["fx_spark_1", "fx_spark_2"]` | `0.55 -> 0.95` |
| `launch_glint` | `flashers_and_fx` | `["fx_spark_2", "fx_spark_3"]` | `["fx_spark_2", "fx_spark_3"]` | `0.65 -> 1.15` |
| `landing_ripple` | `flashers_and_fx` | `["fx_ripple"]` | `["fx_ripple"]` | `0.45 -> 0.92` |
| `splash_burst` | `flashers_and_fx` | `["fx_jackpot_ring", "fx_spark_1", "fx_spark_2"]` | `["fx_eruption_ring", "fx_spark_1", "fx_spark_2"]` | `0.65 -> 1.35` |
| `subway_pulse` | `flashers_and_fx` | `["fx_ripple", "fx_jackpot_ring"]` | `["fx_ripple", "fx_eruption_ring"]` | `0.50 -> 1.05` |

### 5.3 Multi-Ball Concurrency & Reduce Motion Policies

**Two or more balls simultaneously (`concurrencyPolicy`):**
- **Same ramp, tube, or wire:** Each ball maintains independent `z`, `zLayer`, `exitTransition`, and `rollbackTransition` state. When two balls share the same `zLayer`, sort higher `z` in front (tie-break: higher `y` closer to viewer).
- **Second ball arriving at an occupied hole/scoop/VUK:** The arriving ball ALWAYS executes its own `capture` sink transition (`0.16..0.24 s`, `zLayer -> 15`, `alpha -> 0`) into the hole's underground FIFO queue — never freezing visibly on top of the hole. Queued balls eject sequentially from the destination VUK/scoop with a minimum `0.40 s` stagger, each playing its own full `eject` lift transition and FX.
- **Second ball queued for shooter lane:** Remains hidden inside the trough (`ballHidden: true`) until the active ball clears `restTopY - 60 u` and the plunger finishes `rebound`, then runs its own `ballServe` / `autoLaunchSequence`.

**Reduce Motion (`reduceMotionPolicy`):**
- **Kept active (spatial clarity, zero flash/vestibular hazard):** Continuous `z` height scale & shadows, numeric `zLayer` occlusion & split `_over` art, `ballFollowsPlungerTip` & continuous spring compression, `rollbackTransition`, 3-phase hole/subway/VUK flows, smooth drain & serve transitions, open wire drops, and rising-tower `overhangLayer` occlusion.
- **Calmed / simplified when Reduce Motion is enabled:**
  - `ballTrail`: `alphaMul: 0.45`, `durationMul: 0.65`.
  - `plunger.ballHandling.releaseStrike.rebound`: `overshootUnits: 0.0` (clean non-oscillating stop), `springTensionGlow.maxAlpha * 0.40`.
  - `wire_drop_to_deck.settleBounce`: omitted (`scaleBounce: 1.0`).
  - Transition `fx` bursts: `alphaMul: 0.50`, `durationMul: 0.75`.

---

## 6. Plunger Choreography Schema (`plunger.ballHandling`)

All three tables preserve the approved launch controls (**hold duration `0.0 .. 1.0 s` always determines real physics launch strength**, and a short tap launches cleanly; `shortTapPull` is purely visual choreography for tap feedback) while eliminating floating balls, resting tip gaps, teleporting releases, and stepped spring width/color jumps:

```json
"ballHandling": {
  "supportMode": "tip_gravity_follow",
  "ballRestCenter": [609.0, 806.2],
  "tipVisualTopOffsetUnits": 3.2,
  "ballFollowsPlungerTip": true,
  "maxFollowUnits": 64.0,
  "contactGapUnits": 0.0,
  "springCompressionMode": "continuous_y_scale",
  "springAnchorBottomY": 932.0,
  "springRestTopY": 846.0,
  "springMinHeightUnits": 22.0,
  "springTensionGlow": {
    "enabled": true,
    "color": "#45F5FF",
    "startPullFrac": 0.30,
    "maxAlpha": 0.44
  },
  "pullTicks": {
    "thresholds": [0.20, 0.40, 0.60, 0.80, 0.96],
    "sound": "sfx_plunger_pull_tick",
    "gain": 0.38,
    "pitchStart": 0.92,
    "pitchStep": 0.055
  },
  "shortTapPull": {
    "visualOnly": true,
    "pullFrac": 0.36,
    "drawDurationSec": 0.075,
    "easing": "easeOutQuad"
  },
  "releaseStrike": {
    "durationMode": "matchLaunchSpeed",
    "easing": "easeInSine",
    "terminalSlopeFactor": 1.5707963,
    "minDurationSec": 0.016,
    "maxDurationSec": 0.068,
    "fallbackDurationSec": 0.052,
    "ballDetachesAtFrac": 1.0,
    "impactSound": "sfx_plunger_strike",
    "impactFx": {
      "kind": "launch_glint",
      "sheet": "flashers_and_fx",
      "frames": ["fx_spark_2", "fx_spark_3"],
      "color": "#45F5FF",
      "scaleStart": 0.65,
      "scaleEnd": 1.15,
      "alphaStart": 0.92,
      "alphaEnd": 0.0,
      "durationSec": 0.16,
      "blend": "additive",
      "zLayer": 90
    },
    "rebound": {
      "durationSec": 0.11,
      "overshootUnits": 5.0,
      "dampingCycles": 1.5,
      "reduceMotionOvershootUnits": 0.0
    }
  }
}
```

### 6.1 Exact 120 Hz Plunger Math

Let `R = units.ballDiameter / 2.0` (`11.0 u`), `pad = tipVisualTopOffsetUnits`, and `draw = pullFrac * maxPullUnits`:

1. `rodAnchorY = restTopY + draw`
2. `tipSurfaceY = rodAnchorY + pad` (exact top painted pixel of the rubber tip inside `plunger_rod.png`)
3. `ballY = tipSurfaceY - R - contactGapUnits` — exact `0.0 u` gap at rest (`pullFrac == 0`) AND throughout the entire pull and release strike!
4. **Continuous spring (exact mechanical coupling invariant):** Every table MUST satisfy **`springAnchorBottomY - springRestTopY == maxPullUnits + springMinHeightUnits`** (Abyss: `932 - 846 = 86 == 64 + 22`; Molten: `788 - 718 = 70 == 52 + 18`; Voltage: `932 - 850 = 82 == 62 + 20`). Drawn from fixed `springAnchorBottomY` up to moving `springTopY(p) = springRestTopY + draw`, its height `springAnchorBottomY - springTopY(p)` smoothly compresses from `maxPullUnits + springMinHeightUnits` down to exactly `springMinHeightUnits` at `100%` pull — keeping the rod collar welded to the top of the spring across the ENTIRE pull stroke with zero gap or coil penetration! Frames 0..3 in `plunger_spring.png` ALSO keep identical coil width and metal color for full backward compatibility.
5. **Harmonic release strike (`durationMode: "matchLaunchSpeed"`, `easing: "easeInSine"`):** True Hooke's-law spring kinematics `draw(u) = releaseStartDraw * cos(u * pi / 2)`! Compute **`strikeDurationSec = clamp((pi / 2) * releaseStartDraw / launchSpeed, minDurationSec, maxDurationSec)`** (`~0.047..0.057 s` on full pulls at `1,750 u/s`, `~0.016 s` on light pulls). Because `d/dt [-D cos(pi/2 * t/T)]|_{t=T} == (pi/2) * D / T == launchSpeed`, the ball's velocity at the final strike frame matches its first free-flight launch frame **1.00x exactly** on every pull strength! Detaches at `u == 1.0` with `impactFx` + `impactSound`, followed by damped overshoot `-overshootUnits * exp(-4.5*u) * sin(2*pi*dampingCycles*u)` (`0.0` under Reduce Motion).

---

## 7. Complete Concrete Example (`abyss_carnival`: Pink Tidal Coaster -> Return Wire -> Deck Drop)

```json
{
  "id": "ramp_tidal_coaster",
  "type": "elevated_ramp",
  "layer": "over_ball",
  "zLayer": 70,
  "ballZLayer": 75,
  "art": "export/ramp_tidal_coaster.png",
  "sheet": "ramp_tidal_coaster",
  "renderLayers": [
    { "id": "bed", "sheet": "ramp_tidal_coaster", "zLayer": 70, "opacity": 1.0, "blend": "normal" },
    { "id": "hood_and_mouth_over", "sheet": "ramp_tidal_coaster_over", "zLayer": 80, "opacity": 1.0, "blend": "normal" }
  ],
  "width": 40.0,
  "entryFlipper": "flip_left",
  "exitTo": "rail_coaster_return",
  "path": [
    [484.0, 452.0], [524.2, 422.4], [550.0, 386.0], [564.0, 326.0],
    [567.0, 229.0], [553.5, 170.6], [524.6, 127.7], [496.0, 108.5],
    [479.0, 105.5], [456.0, 112.0], [424.0, 136.0]
  ],
  "pathZ": [0.04, 0.24, 0.44, 0.66, 0.84, 0.92, 0.96, 0.98, 0.98, 0.96, 0.94],
  "coveredSegments": [
    { "fromIndex": 0, "toIndex": 10, "coverType": "translucent_tube", "ballTint": "#FF66C4", "ballTintMix": 0.14, "brightnessMul": 0.96 }
  ],
  "rollbackTransition": {
    "keepBallZLayerUntilClear": true,
    "clearDistancePastEntryUnits": 49.0,
    "exitHeadingVector": [-0.80, 0.60],
    "zDropStartUnits": 34.0,
    "startZ": 0.12,
    "endZ": 0.0,
    "deckZLayer": 20,
    "landingSound": null
  },
  "exitTransition": {
    "type": "tube_exit_handoff",
    "speedMode": "preserveEntrySpeed",
    "minSpeedUnitsPerSec": 340.0,
    "maxSpeedUnitsPerSec": 900.0,
    "durationSec": 0.125,
    "easing": "linear",
    "waypoints": [[424.0, 136.0], [413.0, 141.0], [421.0, 153.0], [431.0, 165.0], [438.0, 174.0]],
    "continueFromVelocity": false,
    "zCurve": [{"t": 0.0, "z": 0.94}, {"t": 0.35, "z": 0.86}, {"t": 0.70, "z": 0.64}, {"t": 1.0, "z": 0.54}],
    "zLayerCurve": [{"t": 0.0, "zLayer": 75}, {"t": 0.40, "zLayer": 35}],
    "scaleCurve": [{"t": 0.0, "scale": 1.0}, {"t": 0.45, "scale": 0.96}, {"t": 1.0, "scale": 1.0}],
    "alphaCurve": [{"t": 0.0, "alpha": 1.0}, {"t": 1.0, "alpha": 1.0}],
    "tintCurve": [{"t": 0.0, "color": "#FF66C4", "mix": 0.14}, {"t": 0.50, "color": "#45F5FF", "mix": 0.06}, {"t": 1.0, "color": "#FFFFFF", "mix": 0.0}],
    "events": [
      {
        "t": 0.48,
        "sound": "sfx_funnel_catch",
        "gain": 0.72,
        "fx": {
          "kind": "glint_ring",
          "sheet": "flashers_and_fx",
          "frames": ["fx_spark_1", "fx_spark_2"],
          "color": "#FF66C4",
          "pos": [422.0, 152.0],
          "scaleStart": 0.55,
          "scaleEnd": 0.95,
          "alphaStart": 0.92,
          "alphaEnd": 0.0,
          "durationSec": 0.20,
          "blend": "additive",
          "zLayer": 90
        }
      }
    ]
  }
}
```

Followed by `rail_coaster_return` (`zLayer: 30`, `ballZLayer: 35`, `pathZ` sloping smoothly `0.56 -> ... -> 0.24 -> 0.12` down the final stretch before `(488, 694)`, passing cleanly behind `toy_ferris_wheel.wheel` `72`, `toy_anglerfish.body` `65`, and `ramp_tidal_coaster` `70..80`, ending in `wire_drop_to_deck` with `durationSec: 0.042`, `maxDropDistanceUnits: 34.0` — landing cleanly BEFORE `roll_right_inlane` at `(480, 738)` `44 u` away — with `settleBounce`, `sfx_ball_land`, and cyan `landing_ripple` from `flashers_and_fx:fx_ripple`).

---

## 8. Coverage Summary Across All 44 Audited Places (All 3 Tables)

### 8.1 Abyss Carnival (`abyss_carnival`)
- **Plunger (`L1`, `L2`, `S`):** `tip_gravity_follow` (`ballRestCenter: [609.0, 806.2]`, `0.0 u` gap), uniform-width brass/steel `plunger_spring.png` + cyan tension glow, 4-frame strike + rebound, `ballServe` + `autoLaunchSequence`, distinct spun-brass/aquatic `sfx_plunger_pull_tick` & `sfx_plunger_strike`.
- **Pink Tidal Coaster (`A1`, `A2`, `R`):** `ramp_tidal_coaster` (`70/75`) + `ramp_tidal_coaster_over.png` (`80`: translucent magenta canopy + opaque brass trumpet lips & sculpted curved brass exit catcher elbow) + `rollbackTransition` (`49 u` clear) + `preserveEntrySpeed` linear `tube_exit_handoff` (`0.125 s`).
- **Coaster Return Wire (`A2`, `A3`):** `rail_coaster_return` (`30/35`) + `rail_coaster_return_over.png` (`40`), gliding **under** `toy_ferris_wheel.wheel` (`72`), `toy_anglerfish.body` (`65`), and `ramp_tidal_coaster` (`70..80`), sloping to `z=0.12` then `0.042 s` (`maxDropDistanceUnits: 34.0`) `wire_drop_to_deck` (`sfx_ball_land`).
- **Blue Abyss Drop (`A4`, `R`) & Left Return Wire (`A3`):** `ramp_abyss_drop` (`50/55`) + `ramp_abyss_drop_over.png` (`60`: translucent icy-cyan hood + front brass funnel rings at `(40, 296)`) + `rollbackTransition` (`38 u` clear) -> `preserveEntrySpeed` linear `funnel_drop` (`0.055 s`, `sfx_funnel_catch`) -> `rail_abyss_return` (`30/35` + `rail_abyss_return_over.png` `40`) -> `0.042 s` (`maxDropDistanceUnits: 34.0`) `wire_drop_to_deck` (`sfx_ball_land`).
- **Holes, Subway & Drain (`J`, `H`, `D`):** Exact-latency 3-phase `hole_maw_lock` (`0.18 s` capture + `0.67 s` hidden subway = `0.85 s`) -> `hole_geyser_vuk` (`0.15 s` glow telegraph + `0.20 s` VUK vertical lift = `0.35 s`); standalone `hole_geyser_vuk` (`0.09 / 0.08 / 0.18 = 0.35 s`); `hole_ticket_booth` (`0.16 / 0.58 / 0.16 = 0.90 s`); `drain` (`0.18 s` descent beneath bottom brass arch).
- **Ball Trail:** Unbroken magenta-gold comet ribbon on cyan water deck (`#FF3EC8`), aqua ribbon inside pink tube, neon magenta inside cyan tube.

### 8.2 Molten Sugar Kingdom (`molten_sugar_kingdom`)
- **Plunger (`L1`, `L2`, `S`):** `tip_gravity_follow` (`ballRestCenter: [53.0, 647.8]`, `0.0 u` gap), uniform-width forged-copper/steel `plunger_spring.png` + amber boiler glow, 4-frame strike + rebound, `ballServe` + `autoLaunchSequence`, distinct hammered-copper/steam `sfx_plunger_pull_tick`, `sfx_plunger_strike`, `sfx_ball_serve`.
- **Licorice Spiral (`M1`, `R`, #11):** `ramp_licorice_spiral` (`50/55`) + `ramp_licorice_spiral_over.png` (`60`: front copper entry & exit bell collars + glossy rail highlights) + `rollbackTransition` (`40 u` clear), cleanly ducking **under** `ramp_cauldron_jump` (`70..80`) at `(350, 360)` and dropping through the exit copper bell (`preserveEntrySpeed` linear `funnel_drop`, `0.060 s`, `sfx_funnel_catch`) onto `rail_caramel_cross`.
- **Cauldron Jump (`M1`, `M2`, `R`) & Cauldron Receiver (`M2`):** `ramp_cauldron_jump` (`70/75`) + `ramp_cauldron_jump_over.png` (`80`: copper entry collar + crystal side rails) + `rollbackTransition` (`34 u` clear); `toy_cauldron` (`68`) + `toy_cauldron_over.png` (`82`: front copper pouring rim). `whirlpool_sink` (`easeOutQuad`, `0.24 s`) spirals off `(216.5, 245.5)` into `(202.0, 204.0)`, firing `splash_burst` (`fx_eruption_ring`) + `sfx_cauldron_plunge` at `t = 0.08` while visibly breaching the caramel!
- **Caramel Return Wire (#10):** `rail_caramel_cross` (`30/35`) + `rail_caramel_cross_over.png` (`40`), sloping to `z=0.10` then `0.028 s` (`maxDropDistanceUnits: 22.0` < `28 u` to `roll_right_funnel`) `wire_drop_to_deck` (`sfx_ball_land`).
- **Holes, Subway & Drain (`J`, `H`, `D`):** Exact-latency 3-phase `hole_cauldron_pour` (`0.24 s` whirlpool sink + `0.61 s` hidden subway = `0.85 s`) -> `hole_chocolate_vuk` (`0.15 s` telegraph + `0.20 s` VUK vertical lift = `0.35 s`); standalone `hole_chocolate_vuk` (`0.09 / 0.08 / 0.18 = 0.35 s`); `hole_overboil_vent` (`0.16 / 0.58 / 0.16 = 0.90 s`); `drain` (`0.22 s` descent into circular copper drain pit `[391.0, 916.0]` with `clipCircle`).
- **Ball Trail:** Unbroken white-hot molten-gold comet ribbon on dark basalt deck (`#FF7B00`), electric turquoise inside orange cauldron ramp, white-gold inside pink licorice ramp.

### 8.3 Voltage Fang Festival (`neon_monster_jam`)
- **Plunger (`L1`, `L2`, `S`):** `tip_gravity_follow` fixing the resting gap (`ballRestCenter: [473.0, 778.2]`, `0.0 u` gap), uniform-width electric-violet `plunger_spring.png` + electric-cyan/violet glow, 4-frame strike + rebound, `ballServe` + `autoLaunchSequence`, distinct chrome-truss/electric-arc `sfx_plunger_pull_tick` & `sfx_plunger_strike`.
- **Ball Visuals & Trail (`G1` + Trails):** Full `presentation.ballVisuals` block (previously absent) + unbroken electric-cyan comet ribbon (`#24F0FF`, scaling across Band Stages 1..4 via `bandStageScaling`, hot neon magenta inside blue guitar ramp, electric yellow inside pink crowd-surf ramp).
- **X-Crossover Behind Kaiju Singer (`V1`, `V2`, `R`):**
  - `ramp_crowd_surf`: `50/55` + `ramp_crowd_surf_over.png` (`60`) + `rollbackTransition` (`20 u`), passing **behind** `toy_kaiju_singer.head` (`85`) and **under** `ramp_guitar_fretboard` (`70..80`) -> `preserveEntrySpeed` linear `funnel_drop` (`0.060 s`, `sfx_funnel_catch`) -> `rail_truss_right`.
  - `ramp_guitar_fretboard`: `70/75` + `ramp_guitar_fretboard_over.png` (`80`) + `rollbackTransition` (`32 u` clear), passing **over** `ramp_crowd_surf` (`50..60`) and **behind** `toy_kaiju_singer.head` (`85`, including red dorsal crest & horns!) -> `preserveEntrySpeed` linear `funnel_drop` (`0.055 s`, `sfx_funnel_catch`) -> `rail_truss_left`.
- **Open Truss Wire Returns (#10):** Edited `rail_truss_left.png` & `rail_truss_right.png` to open both closed bottom U-loops into clean flared drop tips (plus `rail_truss_right_over.png` at `40`; `rail_truss_left` is an open 4-rod chrome cradle at `30` with the ball riding visibly on top at `35`). Left truss slopes to `z=0.08` then `0.024 s` (`maxDropDistanceUnits: 16.0`) `wire_drop_to_deck`; right truss slopes to `z=0.14` then `0.050 s` (`maxDropDistanceUnits: 42.0` < `55 u` to `roll_right_inlane`) `wire_drop_to_deck` (`sfx_ball_land`).
- **Raised Pyro Tower (#12):** Split `toy_rising_pyro_over.png` (`zLayer: 26`, exact 6-frame `344x344` canvas, referenced via `rising_pyro_riser.overhangLayer`) holding the upper glowing dome overhang so balls passing behind the tower base pass cleanly **behind** its elevated head before bouncing off the solid base!
- **Holes, Subway & Drain (`J`, `H`, `D`):** Exact-latency 3-phase `hole_kaiju_mouth` (`0.18 s` capture + `0.46 s` hidden subway = `0.64 s`) -> `hole_stage_vuk` (`0.15 s` telegraph + `0.20 s` VUK vertical lift = `0.35 s`); standalone `hole_stage_vuk` (`0.09 / 0.08 / 0.18 = 0.35 s`); `hole_soundboard_scoop` (`0.16 / 0.58 / 0.16 = 0.90 s`); `drain` (`0.18 s` descent beneath diamond-plate apron).

---

## 9. Permanent Rules for Every Future Pinball Table's Ball Path

Apply these rules from day one when designing, painting, rigging, and reviewing any new pinball table:

1. **Never let a ball float or look unsupported.** At rest, during manual pull, during auto-launch, and throughout release, the ball must visibly contact its plunger tip, piston cradle, or a painted lane retainer. Measure the opaque top pixel of the plunger rod sprite (`tipVisualTopOffsetUnits`) so the resting gap is strictly `0.0 u`.
2. **Animate every spring smoothly and strike visibly — including auto-launches.** Keep one consistent coil diameter and metal finish across the entire compression stroke (no stepped width or color jumps). Animate a visible multi-frame forward strike pushing the ball before launch, followed by a damped rebound (disabled under Reduce Motion). Never spawn a ball-save or multiball flying past a frozen plunger; auto-cock and fire the plunger visibly.
3. **Model elevation (`z`) continuously everywhere.** Every ramp and wireform waypoint carries `pathZ`, driving 120 Hz ball scale, offset cast shadow, shadow softness, and highlight lift. Never snap a ball between flat and elevated in one frame.
4. **Never flatten raised hardware into a single layer.** Assign explicit numeric `zLayer` bands to wireforms, mid ramps, high crossing ramps, toy canopies, receiver rims, rising-tower perspective domes, and foreground centerpiece sculptures. Every crossing structure must have a `zLayer` strictly above the lower track's `ballZLayer`.
5. **Split every tube, funnel, trumpet mouth, liquid receiver, and overhanging tower dome at identical canvas bounds.** Export pixel-registered `*_over.png` layers with the exact same `cellPixels`, `cellUnits`, and `anchor`/`placement` as the parent art so balls pass cleanly *through* collars/mouths, *under* translucent acrylic hoods, and *behind* perspective tower heads — never over rims or faces.
6. **Keep hand-overs speed-continuous and handle missed-ramp rollbacks explicitly.** Never use an `easeInOut` curve that brakes a moving ball to zero at a tube exit; preserve entry speed with linear arc interpolation (`speedMode: "preserveEntrySpeed"`), and use `easeOutQuad` only where a ball decelerates into a liquid/pocket receiver. Keep rolling-back balls at `ramp.ballZLayer` until they clear the painted entrance flare so zero frames vanish. Trigger splashes and glints on the exact contact frame, mapped to real `flashers_and_fx` frames.
7. **Always leave wireform drop ends physically open and land before the inlane switch.** Never paint a closed solid loop blocking a wire rail's exit. Slope `pathZ` down along the final stretch of the wire itself, then clamp the airborne drop (`maxDropDistanceUnits`) so touchdown occurs cleanly *before* the next rollover, with a table-specific deck landing sound and ripple.
8. **Never leave a held ball sitting at full size on top of a hole, and never teleport across a subway.** Carve every hole and subway hold cleanly inside the existing timing budget into (1) smooth sink/capture behind the rim (`zLayer = 15`, `alpha -> 0`), (2) hidden underground hold/travel with a destination glow telegraph, and (3) vertical lift/eject arcing back into play — queuing additional multiballs independently underground. Give drains a physical roll-out into the apron or pit, and serves a physical roll-in from the trough.
9. **Draw fast ball trails as unbroken, high-contrast ribbons with distinct per-table acoustics.** Use continuous subdivided tapered ribbons (`<= 4 u` spacing) layered immediately behind each ball (`ballZLayer - 1`) with colors chosen to contrast vividly against both the deck and every colored ramp, and give every table its own unmistakable Foley palette.
10. **Verify every path frame-by-frame before handoff.** Render and visually inspect frame-by-frame contact sheets of manual + auto launches, every ramp ride, every rollback, every crossover, every mouth/funnel/cauldron hand-over, every wire drop, every hole/subway/VUK, every rising tower hit, and every drain/serve. If a single frame looks accidental, fix the art or curve before shipping.
