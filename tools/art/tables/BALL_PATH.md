# Ball Path, Elevation, Layering, Mechanical Handling & Ball Trail Specification

**Version:** 1.8  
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
- For `z < 0.0` (`d = clamp(-z / 0.45, 0.0, 1.0)` and `d_shadow = clamp(-z / 0.04, 0.0, 1.0)`):
  - `scale = lerp(1.0, belowDeckMinScale, d) * transitionScaleMul`
  - `shadowAlpha = lerp(shadowAlpha, belowDeckShadowAlpha, d_shadow) * ballAlpha` (so `shadowAlpha == belowDeckShadowAlpha` = `0.0` for all `z <= -0.04` — a ball below the deck casts **no** shadow onto the deck above it and **no** floor shadow over an open drain pit!)
  - Ball renders behind the deck opening's rim/occluder (`zLayer = 15`).

> **Shadow drawing rule (`shadowZLayerOffset` & below-deck shadow):** Every ball's cast shadow MUST render **strictly behind its own ball**, at **`shadowZLayer = min(surfaceShadowZLayer, ballZLayer + shadowZLayerOffset)`** (where `shadowZLayerOffset = -1`, `surfaceShadowZLayer = 18` for playfield deck shadows, and `trackBedZLayer + 1` for shadows falling onto an elevated ramp bed). Thus a below-deck ball (`ballZLayer = 15`) NEVER lies under a deck shadow at `18`: its shadow layer is at most `14` (behind the ball), and its shadow opacity fades smoothly to `belowDeckShadowAlpha` (`0.0`) by `z = -0.04`, eliminating both the sudden brightness jump across `zLayer 15 <-> 20` and false floor shadows across open drain pits.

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
  "launcherPhases": {
    "serve": false,
    "pull": false,
    "strike": false,
    "flight": true,
    "resetAt": "flight"
  },
  "reduceMotion": {
    "alphaMul": 0.45,
    "durationMul": 0.65
  }
}
```

- **Why `continuous_ribbon` + `maxSampleSpacingUnits: 4.0`:** At `1,000..1,600 u/s`, subdividing any step larger than `4.0 u` into a continuous tapered polyline mesh (core + soft outer halo) produces a silky unbroken streak instead of separated dots.
- **Trail layering:** Always draws at `ballCurrentZLayer - 1` so a trail on a lower wireform or ramp stays cleanly *behind* upper ramps, wheels, and monster heads right alongside its ball.
- **Launcher phase gating & fresh reset (`launcherPhases`):** A ball being served onto the plunger, pulled backward (whether held manually, drawn quickly by `shortTapPull`, or cocked by `autoLaunchSequence`), or pushed forward along the rod during `releaseStrike` is still mechanically coupled to the launcher and MUST NOT emit a ribbon (`"serve": false`, `"pull": false`, `"strike": false`) — preventing upward spikes toward the serve hatch during fast pulls and preventing stale pull samples from projecting ahead of the rising ball at the turnaround. At `"resetAt": "flight"` (the exact moment the ball detaches from the plunger tip at `ballDetachesAtFrac: 1.0`), the engine clears all prior trail samples and enables ribbon sampling (`"flight": true`) so every manual, short-tap, and automatic launch ignites a fresh, unbroken comet streak trailing strictly behind the flying ball out of the launch burst.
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
4. **Holes, Scoops, Dual-Source Cauldron Capture, `ejectDelayMs`, & `"out:<hole_id>"` Events (`holes[].ballHandling`) — ZERO added latency!**
   - **Fixed `"out:<hole_id>"` engine event & `ejectDelayMs` contract:** Alongside `"enter:<hole_id>"` (emitted on capture — used for subtle well-charge cues), the engine emits **`"out:<hole_id>"`** at the exact step the hole releases the ball (both for standalone holes when their hold finishes AND when a `subwayTo` arrival launches out of its destination VUK — starting in the same step as the `eject` transition!), so big VUK launch bursts, flashers, camera shakes, and launch SFX (`geyser_vuk_launch`, `chocolate_vuk_launch`, `eject_hole_stage_vuk`) synchronize 1:1 with the rising ball instead of firing 0.35 s early. Every hole also declares `"ejectDelayMs"` matching `round(ballHandling.totalHoldSec * 1000)` for clarity.
   - **Optional `deckCapture` for elevated holes catchable from the deck (`holes[].ballHandling.deckCapture`):** When an elevated receiver hole (`hole_cauldron_pour`) can be entered both from an overhead ramp (`ball.z > 0.20` / `entryFromRamp == true`) and from the playfield deck (`ball.z <= 0.20`), `capture` handles the elevated ramp plunge (`whirlpool_sink` over the copper rim) while **`deckCapture`** handles deck-rolling entries (`z: 0.0 -> -0.38`, `zLayer: 20 -> 15`, `preserveEntryVelocity`, `clipCircle: null`, diving smoothly underneath the elevated cauldron pot at `zLayer 68` into the dark firebox intake instead of teleporting up onto the caramel!).
   - **Solid steel during entry & exit:** Capture transitions keep `alpha = 1.0` (solid steel darkened into the dark pocket/throat shadow via `tintCurve`, never looking like translucent glass at the rim!) until the ball is deep inside the dark throat (`t >= 0.78`), and eject transitions reach `alpha = 1.0` strictly while `z <= -0.04` (below deck inside the well/archway).
   - All sub-phase durations are **carved strictly out of the existing hold budgets** (`0.85 s` lock + `0.35 s` VUK = `1.20 s` total on Abyss & Molten; `0.64 s` lock + `0.35 s` VUK = `0.99 s` total on Voltage; `0.90 s` on saucer scoops; `0.35 s` on direct VUK hits):
     - **Lock hole (`hole_maw_lock`, `hole_cauldron_pour`, `hole_kaiju_mouth`):**
       - `capture` (`0.08 s` Abyss, `0.14 s` Voltage, `0.24 s` Molten ramp `whirlpool_sink` + `0.14 s` Molten `deckCapture`): ball glides/spirals behind rim (`z: 0 -> -0.44`, `zLayer -> 15`, `scale -> 0.44..0.56`, solid steel darkened into pocket before `alpha -> 0.0` deep inside).
       - `undergroundHold` (`0.77 s` Abyss, `0.61 s` Molten ramp / `0.71 s` deck, `0.50 s` Voltage — sum equals `0.85 s` / `0.85 s` / `0.64 s` exact!): **`ballHidden: true`**, traveling invisibly along `subwayPath` with subtle `sfx_subway_rumble`! Zero sitting at full size on the lock hole, zero 1-frame teleport across the playfield!
     - **Destination VUK hole (`hole_geyser_vuk`, `hole_chocolate_vuk`, `hole_stage_vuk` — `ejectDelayMs: 350` exact!):**
       - `subwayArrival` (`0.15 s` hidden charge & glowing `destinationFx` telegraph on the VUK well -> `0.20 s` vertical `vuk_lift_eject` arcing `z: -0.40 -> +0.48 -> 0.0`, solid `alpha = 1.0` strictly below deck, paired with the `"out:<hole_id>"` show firing the big launch burst, shake, and VUK SFX right as the ball launches!).
       - Standalone direct capture into VUK (`0.35 s` exact!): `capture (0.06 s)` -> `undergroundHold (0.11 s, ballHidden: true, enter:<hole_id> well-charge glow)` -> `eject (0.18 s, vuk_lift_eject synced with "out:<hole_id>" launch burst)`.
     - **Saucer scoops (`hole_ticket_booth`, `hole_overboil_vent`, `hole_soundboard_scoop` — `ejectDelayMs: 900` exact!):**
       - `capture (0.08 s)` -> `undergroundHold (0.66 s, ballHidden: true)` -> `eject (0.16 s, scoop_eject)`.
5. **Drain (`layout.drain`) & Solid-Steel Ball Serve + Closing Hatch + Auto-Launch (`layout.ballServe`):**
   - `drain`: triggers at the real game drain line (`triggerY`: `935.0` Abyss, `936.0` Molten, `958.0` Voltage — never higher, so recoverable flipper saves stay untouched!) and runs with `"continueFromVelocity": true`, `"applyPlayfieldGravity": true`, `"gravityUnitsPerSec2": 870.0`, `"finishPastY": height + 14.0`, and `"alpha": 1.0` throughout. Every lost ball — including slow balls rolling off an apron wall — continues rolling smoothly down under playfield slope gravity until completely clear past the lower board edge. On Molten Sugar Kingdom, `toy_drain_trough` (`zLayer: 10`) bridges the basalt deck floor cleanly down to `y = 935` so live balls above `triggerY = 936.0` roll on solid stone with a real contact shadow, while opening a beveled full-width copper drop-off lip (`x = 316..448`) right at `y = 936` into a pitch-black trough where `zCurve` plunges rapidly (`0.0 -> -0.10 -> -0.34 -> -0.45`) and `belowDeckShadowAlpha = 0.0` removes the deck shadow immediately at the rim.
   - `ballServe`: `postDrainDelaySec: 0.18` then `0.24 s` `ball_serve_roll` delivering a **100% solid steel (`alpha = 1.0` on every single frame, ZERO ghost transparency!)** ball cleanly ABOVE the resting plunger tip so it NEVER passes across or covers the plunger tip plate, settling flush onto `plunger.ballHandling.ballRestCenter` (`sfx_ball_serve`). Each table places a 4-frame theme-matched mechanical **closing ball-elevator hatch** (`toy_serve_well` at `zLayer = 10`: spiraling brass submarine iris on Abyss `[609.0, 790.0]`, twin-leaf hammered-copper blast doors on Molten `[53.0, 631.0]`, twin-leaf brushed-chrome stage hatch on Voltage `[473.0, 777.5]`, covering zero lamps or neighboring hardware). Driven directly by `ballServe.wellAnimation` (Section 6.3), the hatch opens smoothly on `onServeStart`, delivers the solid steel ball down onto the resting rod (`16.2 u` Abyss, `16.8 u` Molten, `6.0 u` Voltage), and seals flush to `"closed"` on `onBallOnRod` (and guarantees `"closed"` on `onLaunch`) so no open pit ever lingers above a resting, pulled, or launching ball.
   - `ballServe.autoLaunchSequence` (Ball Save & Multiball staggered feeds every `0.75 s`): `serveDurationSec: 0.14` (`sfx_ball_serve`, triggering `wellAnimation.onServeStart` -> `onBallOnRod`) -> `autoPullDurationSec: 0.10` (`autoPullFrac: 0.78`, rod & ball visibly draw back together as spring compresses!) -> `releaseStrike` (`0.038 s` visible strike pushing ball + `launch_glint` + `sfx_plunger_strike` + `0.10 s` damped rebound, `wellAnimation.onLaunch`). Total active cycle `0.28 s` — fits effortlessly inside the `0.75 s` multiball cadence and NEVER spawns a ball flying past a frozen plunger!
   - **Launch-lane FX placement (`launch` / `launch_blast` shows):** All launch-show FX rings and ignition sparks fire **at `ballRestCenter` (`t = 0.0 .. 0.03 s`)** rather than at fixed mid-lane positions ahead of the ball, so no stationary burst or duplicate comet ever waits in an empty shooter lane regardless of launch strength (`630 .. 1,750 u/s`); the ball's real 120 Hz comet ribbon (`ballTrail`) supplies the continuous streak up the lane.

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

### 6.2 Sinking Rising-Obstacle Solidity & Hatch Seal (`risingObstacles[]`)

Every entry in `layout.json -> risingObstacles[]` declares two dimensionless height-fraction thresholds (unit: normalized height fraction in `[0.0 .. 1.0]`, where `1.0` = fully raised above the playfield and `0.0` = fully recessed below the deck) so a ball can never pass through a visibly sinking tower or roll over an open shaft after retraction:

| Field | Unit | Value | Behavior while lowering (`heightFrac`: `1.0 -> 0.0` over `seconds`) |
|---|---|---|---|
| `solidUntilLowerHeightFrac` | dimensionless fraction `[0.0 .. 1.0]` | `0.20` | The tower's `solid` collider remains physically active during retraction until `heightFrac <= solidUntilLowerHeightFrac` (the first `80%` of the sink while the tower visibly stands above the deck), then deactivates cleanly as the cap sinks flush. |
| `hatchCloseAtLowerHeightFrac` | dimensionless fraction `[0.0 .. 1.0]` | `0.18` | The obstacle's mechanical hatch switches from open (`hatch_open_*`) to `"hatch_closed"` at `heightFrac <= hatchCloseAtLowerHeightFrac`, guaranteeing the shaft is 100% sealed flush the instant lowering completes. |

**Show invariant:** Shows triggered on `"sunk:<obstacle_id>"` or `"bonus:tower_super"` MUST NEVER override the obstacle sprite back to `"*_emerging"`, `"*_up_hit"`, or `"hatch_open_*"` after the physics collider has released; `"sunk:<obstacle_id>"` keeps only `"hatch_closed"`, and super-bonus shows leave the real physics-coupled sink uninterrupted while playing their explosion FX and sounds (`sfx_*_lower` aligned to the start of the sink).

**Concrete example (`abyss_carnival` -> `risingObstacles[0]`):**

```json
{
  "id": "rising_kraken_spire",
  "seconds": 0.48,
  "solidUntilLowerHeightFrac": 0.20,
  "hatchCloseAtLowerHeightFrac": 0.18
}
```

### 6.3 Animated Shooter-Lane Serve Hatch (`ballServe.wellAnimation`)

Every table's `layout.json -> ballServe.wellAnimation` animates the 4-frame `toy_serve_well` hatch (`frameOrder: ["closed", "opening_1", "opening_2", "open"]`, `zLayer: 10`) directly from three serve-cycle moments without needing a show:

| Field | Unit / Type | Description |
|---|---|---|
| `toyId` | `string` | Target toy ID in `layout.json -> toys[]` (`"toy_serve_well"`). |
| `layerId` | `string` | Layer key inside `toy.layers` (`"well"`). |
| `sheet` | `string` | Sheet key in `export/sheets.json` (`"toy_serve_well"`, `columns: 4`). |
| `defaultFrame` | `string` | Idle/resting frame (`"closed"` — flush sealed mechanical hatch). |
| `onServeStart` | `array<{tSec, frame}>` | Keyframes counted in **seconds (`tSec`)** from the start of every serve (first ball, next ball, ball save, multiball extra balls): opens the hatch cleanly as the solid steel ball emerges. |
| `onBallOnRod` | `array<{tSec, frame}>` | Keyframes counted in **seconds (`tSec`)** from the moment the served ball settles onto `ballRestCenter`: seals the hatch flush to `"closed"` behind the resting ball. |
| `onLaunch` | `array<{tSec, frame}>` | Keyframes counted in **seconds (`tSec`)** from launch release: guarantees `"closed"` immediately even on rapid auto-launch or early tap. |

**Concrete example (shared timing across all three tables):**

```json
"wellAnimation": {
  "toyId": "toy_serve_well",
  "layerId": "well",
  "sheet": "toy_serve_well",
  "defaultFrame": "closed",
  "onServeStart": [
    { "tSec": 0.00, "frame": "opening_1" },
    { "tSec": 0.03, "frame": "opening_2" },
    { "tSec": 0.06, "frame": "open" }
  ],
  "onBallOnRod": [
    { "tSec": 0.00, "frame": "opening_2" },
    { "tSec": 0.05, "frame": "opening_1" },
    { "tSec": 0.10, "frame": "closed" }
  ],
  "onLaunch": [
    { "tSec": 0.00, "frame": "closed" }
  ]
}
```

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
- **Plunger (`L1`, `L2`, `S`):** `tip_gravity_follow` (`ballRestCenter: [609.0, 806.2]`, `0.0 u` gap with centered `88x88 px` `ball.png`), uniform-width brass/steel `plunger_spring.png` + cyan tension glow, velocity-matched harmonic strike + rebound, solid-steel `ballServe` rising from 4-frame closing brass submarine iris hatch `toy_serve_well` (`[609.0, 790.0]`, driven by `ballServe.wellAnimation` so the shutter seals flush behind the resting ball), `autoLaunchSequence`, `launch_blast` cyan ripple anchored right at `[609, 806]` (zero ahead-of-ball ghost comet!), distinct spun-brass/aquatic `sfx_plunger_pull_tick` & `sfx_plunger_strike`.
- **Pink Tidal Coaster (`A1`, `A2`, `R`):** `ramp_tidal_coaster` (`70/75`) + `ramp_tidal_coaster_over.png` (`80`: seamless downward translucent pink coral-ribbed acrylic bend + arched weathered-brass exit collar) + `rollbackTransition` (`49 u` clear) + `preserveEntrySpeed` linear `tube_exit_handoff` (`0.107 s`).
- **Coaster Return Wire (`A2`, `A3`):** `rail_coaster_return` (`30/35`) + `rail_coaster_return_over.png` (`40`), gliding **under** `toy_ferris_wheel.wheel` (`72`), `toy_anglerfish.body` (`65`), and `ramp_tidal_coaster` (`70..80`), sloping to `z=0.12` then `0.042 s` (`maxDropDistanceUnits: 34.0`) `wire_drop_to_deck` (`sfx_ball_land`).
- **Blue Abyss Drop (`A4`, `R`) & Left Return Wire (`A3`):** `ramp_abyss_drop` (`50/55`) + `ramp_abyss_drop_over.png` (`60`: translucent icy-cyan hood + front brass funnel rings at `(40, 296)`) + `rollbackTransition` (`38 u` clear) -> `preserveEntrySpeed` linear `funnel_drop` (`0.057 s`, `sfx_funnel_catch`) -> `rail_abyss_return` (`30/35` + `rail_abyss_return_over.png` `40`) -> `0.042 s` (`maxDropDistanceUnits: 34.0`) `wire_drop_to_deck` (`sfx_ball_land`).
- **Rising Kraken Spire (`rising_kraken_spire`):** `solidUntilLowerHeightFrac: 0.20`, `hatchCloseAtLowerHeightFrac: 0.18`; `kraken_tower_submerge` & `kraken_super_bonus` stripped of post-sink ghost `emerging`/`up_hit`/`hatch_open` overrides so the tower stays solid through 80% of retraction and seals immediately.
- **Holes, Subway & Drain (`J`, `H`, `D`):** Exact-latency 3-phase `hole_maw_lock` (`ejectDelayMs: 850`, `0.08 s` solid-steel deep-indigo capture keeping `alpha = 1.0` through `t = 0.78` + `0.77 s` hidden subway = `0.85 s`) -> `hole_geyser_vuk` (`ejectDelayMs: 350`, `0.15 s` glow telegraph + `0.20 s` VUK vertical lift synced with `out:hole_geyser_vuk` launch show; standalone `0.06 / 0.11 / 0.18 = 0.35 s` with solid-steel capture and quiet `enter:hole_geyser_vuk` charge cue); `hole_ticket_booth` (`ejectDelayMs: 900`, `0.08 / 0.66 / 0.16 = 0.90 s`, `eject.alphaCurve` 100% solid `1.0` from frame 1 and dark doorway interior pixels moved cleanly out of `toy_ticket_booth_over.png` `zLayer 65` into `toy_ticket_booth.png` `zLayer 12` alongside the far-right jamb so the archway cutout is completely clear); gravity roll-out `drain` (`triggerY: 935.0`, `870 u/s^2`, `finishPastY: 974.0`, `alpha = 1.0`).
- **Ball Trail:** Unbroken magenta-gold comet ribbon on cyan water deck (`#FF3EC8`), aqua ribbon inside pink tube, neon magenta inside cyan tube.

### 8.2 Molten Sugar Kingdom (`molten_sugar_kingdom`)
- **Plunger (`L1`, `L2`, `S`):** `tip_gravity_follow` (`ballRestCenter: [53.0, 647.8]`, `0.0 u` gap; `launch_blast` ring AND spark anchored dead-on `[53, 648]` with zero mid-lane waiting spark!), uniform-width forged-copper/steel `plunger_spring.png` + amber boiler glow, velocity-matched harmonic strike + rebound, solid-steel `ballServe` (`alpha = 1.0` every frame) rising from 4-frame closing twin-leaf hammered-copper blast-door hatch `toy_serve_well` (`[53.0, 631.0]`, driven by `ballServe.wellAnimation`) and rolling smoothly onto `ballRestCenter`, `autoLaunchSequence`, distinct hammered-copper/steam `sfx_plunger_pull_tick`, `sfx_plunger_strike`, `sfx_ball_serve`.
- **Licorice Spiral (`M1`, `R`, #11):** `ramp_licorice_spiral` (`50/55`) + `ramp_licorice_spiral_over.png` (`60`: front copper entry & exit bell collars + glossy rail highlights) + `rollbackTransition` (`40 u` clear), cleanly ducking **under** `ramp_cauldron_jump` (`70..80`) at `(350, 360)` and dropping through the exit copper bell (`preserveEntrySpeed` linear `funnel_drop`, `0.121 s`, `sfx_funnel_catch`) onto `rail_caramel_cross`.
- **Cauldron Jump (`M1`, `M2`, `R`) & Cauldron Receiver (`M2`):** `ramp_cauldron_jump` (`70/75`) + `ramp_cauldron_jump_over.png` (`80`: copper entry collar + crystal side rails) + `rollbackTransition` (`34 u` clear); `toy_cauldron` (`68`) + `toy_cauldron_over.png` (`82`: front copper pouring rim). Ramp entry runs `whirlpool_sink` (`easeOutQuad`, `0.24 s`, solid steel `alpha = 1.0` strictly through `t = 0.84` darkening into dark eye `#280C02 -> #140402`, `splash_burst` + `sfx_cauldron_plunge` at `t = 0.333`); deck-rolling entry runs `deckCapture` (`0.14 s`, `z: 0.0 -> -0.38`, `zLayer: 20 -> 15`, `clipCircle: null`, diving smoothly under the copper cauldron into the dark firebox intake).
- **Caramel Return Wire (#10):** `rail_caramel_cross` (`30/35`) + `rail_caramel_cross_over.png` (`40`), sloping to `z=0.10` then `0.028 s` (`maxDropDistanceUnits: 22.0` < `28 u` to `roll_right_funnel`) `wire_drop_to_deck` (`sfx_ball_land`).
- **Rising Lava Anvil (`rising_lava_anvil`):** `solidUntilLowerHeightFrac: 0.20`, `hatchCloseAtLowerHeightFrac: 0.18`; `anvil_lower_calm` holds only `hatch_closed` with zero post-sink `anvil_emerging` pop-up.
- **Holes, Subway & Drain (`J`, `H`, `D`):** Exact-latency 3-phase `hole_cauldron_pour` (`ejectDelayMs: 850`, `0.24 s` ramp `whirlpool_sink` / `0.14 s` `deckCapture` + hidden subway = `0.85 s`) -> `hole_chocolate_vuk` (`ejectDelayMs: 350`, `0.15 s` telegraph + `0.20 s` VUK vertical lift synced with `out:hole_chocolate_vuk` launch show; standalone `0.06 / 0.11 / 0.18 = 0.35 s` with quiet `enter:hole_chocolate_vuk` charge cue); `hole_overboil_vent` (`ejectDelayMs: 900`, `0.08 / 0.66 / 0.16 = 0.90 s`); flush volcanic-basalt deck bridge & full-width beveled copper drain trough `toy_drain_trough` (`zLayer: 10`, solid deck through `y = 935` + full-width `x = 316..448` dark chasm opening right at `triggerY: 936.0`) paired with gravity pit plunge `drain` (`870 u/s^2`, `finishPastY: 974.0`, `alpha = 1.0`, rapid depth plunge `z: 0.0 -> -0.45` removing deck shadow right at the copper drop-off lip).
- **Ball Trail:** Unbroken white-hot molten-gold comet ribbon on dark basalt deck (`#FF7B00`), electric turquoise inside orange cauldron ramp, white-gold inside pink licorice ramp.

### 8.3 Voltage Fang Festival (`neon_monster_jam`)
- **Plunger (`L1`, `L2`, `S`):** `tip_gravity_follow` (`ballRestCenter: [473.0, 780.5]`, `tipVisualTopOffsetUnits: 5.5`, `0.0 u` gap), uniform-width electric-violet `plunger_spring.png` + electric-cyan/violet glow, velocity-matched harmonic strike + rebound, solid-steel `ballServe` (`alpha = 1.0` every frame) rising from 4-frame closing brushed-chrome stage hatch `toy_serve_well` (`[473.0, 777.5]`, `cellUnits: [24, 24]`, driven by `ballServe.wellAnimation`) with full `6.0 u` visible roll-out (`y: 774.5 -> 777.5 -> 780.5`) onto `ballRestCenter`, `autoLaunchSequence`, `launch` yellow arc spark anchored right at `[473, 780]` (zero mid-lane waiting spark!), distinct chrome-truss/electric-arc `sfx_plunger_pull_tick` & `sfx_plunger_strike`.
- **Ball Visuals & Trail (`G1` + Trails):** Full `presentation.ballVisuals` block + unbroken electric-cyan comet ribbon (`#24F0FF`, scaling across Band Stages 1..4 via `bandStageScaling`, hot neon magenta inside blue guitar ramp, electric yellow inside pink crowd-surf ramp).
- **X-Crossover Behind Kaiju Singer (`V1`, `V2`, `R`):**
  - `ramp_crowd_surf`: `50/55` + `ramp_crowd_surf_over.png` (`60`) + `rollbackTransition` (`20 u`), passing **behind** `toy_kaiju_singer.head` (`85`) and **under** `ramp_guitar_fretboard` (`70..80`) -> `preserveEntrySpeed` linear `funnel_drop` (`0.062 s`, `sfx_funnel_catch`) -> `rail_truss_right`.
  - `ramp_guitar_fretboard`: `70/75` + `ramp_guitar_fretboard_over.png` (`80`) + `rollbackTransition` (`32 u` clear), passing **over** `ramp_crowd_surf` (`50..60`) and **behind** `toy_kaiju_singer.head` (`85`, including red dorsal crest & horns!) -> `preserveEntrySpeed` linear `funnel_drop` (`0.055 s`, `sfx_funnel_catch`) -> `rail_truss_left`.
- **Open Truss Wire Returns (#10):** Edited `rail_truss_left.png` & `rail_truss_right.png` to open both closed bottom U-loops into clean chamfered drop tips (both rails run cleanly as open 4-rod chrome cradles at `zLayer 30` with the ball riding visibly atop both rails and every crossbar at `zLayer 35` for 100% of the wire; `rail_truss_left` tips end at `y = 807.0` cleanly clear of the deck hand-off at `(100, 818)`). Left truss slopes to `z=0.08` then `0.012 s` (`maxDropDistanceUnits: 7.5`) `wire_drop_to_deck`; right truss slopes to `z=0.14` then `0.050 s` (`maxDropDistanceUnits: 39.0` < `55 u` to `roll_right_inlane`) `wire_drop_to_deck` (`sfx_ball_land`).
- **Raised Pyro Tower (#12):** Centered `solid` (`[182.0, 520.0]`, `r = 21.5`) directly inside the silver hexagonal hatch matching the raised tower (`scale: 0.84, offset: [0.0, 0.0]`) 1:1 on all eight sides (preserving open `flip_right -> ramp_crowd_surf` shots!), with `toy_rising_pyro_over.png` (`zLayer: 26`, `rising_pyro_riser.overhangLayer`) holding only the elevated upper plasma ring so bouncing balls kiss all eight sides cleanly (`>= 75%` seen everywhere!). Sets `solidUntilLowerHeightFrac: 0.20`, `hatchCloseAtLowerHeightFrac: 0.18`; `pyro_curtain_blast` & `sunk_rising_pyro_riser` stripped of post-sink ghost tower overrides.
- **Holes, Subway & Drain (`J`, `H`, `D`):** Exact-latency 3-phase `hole_kaiju_mouth` (`ejectDelayMs: 640`, open `toy_kaiju_jaw` anchored directly under the upper fangs at `jawPivot [264.0, 212.0]`, `zLayer 14`, `toy_kaiju_throat` lifted to `[264.0, 211.0]` inside the transparent open gullet between the tongue `y = 221` and upper fangs `y = 204.5`, `0.14 s` solid-steel capture rolling gleaming across the orange tongue before plunging and darkening strictly inside the pitch-black open gullet at `[264.0, 215.0]` above the tongue — matching the pink burst at `[264, 215]` — + `0.50 s` hidden subway = `0.64 s`) -> `hole_stage_vuk` (`ejectDelayMs: 350`, `0.15 s` telegraph + `0.20 s` VUK vertical lift synced with `out:hole_stage_vuk` launch show; standalone `0.06 / 0.11 / 0.18 = 0.35 s` with quiet `enter:hole_stage_vuk` charge cue); `hole_soundboard_scoop` (`ejectDelayMs: 900`, `0.08 / 0.66 / 0.16 = 0.90 s`); gravity roll-out `drain` (`triggerY: 958.0`, `870 u/s^2`, `finishPastY: 994.0`, `alpha = 1.0`).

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
8. **Never leave a held ball sitting at full size on top of a hole, never fade a ball into glass at a rim or serve, seal serve hatches behind resting balls, and sync VUK bursts to `"out:<hole_id>"`.** Carve every hole and subway hold cleanly inside `ejectDelayMs` into (1) solid-steel sink/capture darkened into the dark throat/pocket (`zLayer = 15`, `shadowAlpha -> 0.0` behind the ball, `alpha` dropping only deep inside a dark opening — never over a bright surface or tongue!), (2) hidden underground hold/travel with a destination glow telegraph, and (3) solid-before-deck vertical lift/eject triggered in lockstep with `"out:<hole_id>"`. Provide `deckCapture` on any elevated receiver hole reachable from the deck. Give drains a physical gravity roll-out past the lower edge (aligning painted drop-off lips directly to `triggerY` and removing deck shadow immediately at the rim), drive animated shooter-lane serve hatches via `ballServe.wellAnimation` so they seal flush behind resting/launching balls, and anchor launch-show FX directly at `ballRestCenter` rather than ahead of the ball.
9. **Align every rising obstacle's visual pedestal 1:1 with its `solid` collider, keep sinking towers solid until `solidUntilLowerHeightFrac`, and draw fast ball trails as unbroken, flight-only ribbons with distinct per-table acoustics.** Never offset a rising tower's drawn base from its collision polygon; reserve `overhangLayer` (`zLayer = 26`) strictly for elevated upper-crown perspective depth so bouncing balls kiss the drawn wall cleanly on all eight sides. Set `solidUntilLowerHeightFrac` (`0.20`) and `hatchCloseAtLowerHeightFrac` (`0.18`), and never let `sunk:*` or `bonus:tower_super` shows pop a non-solid tower sprite back up. Use continuous subdivided tapered ribbons (`<= 4 u` spacing) layered immediately behind each ball (`ballZLayer - 1`) with `launcherPhases` keeping the ribbon off during `serve`, `pull`, and `strike` and resetting the trail buffer cleanly at `"resetAt": "flight"` (so fast automatic pulls never leave spikes above or ahead of the ball), choose trail colors that contrast vividly against both the deck and every colored ramp, and give every table its own unmistakable Foley palette.
10. **Verify every path frame-by-frame before handoff.** Render and visually inspect frame-by-frame contact sheets of manual + auto launches, every ramp ride, every rollback, every crossover, every mouth/funnel/cauldron hand-over, every wire drop, every hole/subway/VUK, every rising tower hit, and every drain/serve. If a single frame looks accidental, fix the art or curve before shipping.
