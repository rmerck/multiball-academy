# Tables read from files

A folder `assets/tables/<id>/` with a `table.json` adds a table to the game. With at least one, the game opens on a list of tables, and the classic title has a TABLES button (T on a keyboard). With none, nothing changes. The classic table is not read from a file.

Every file of a table is in the build's asset manifest and is checked like any other asset: lower case names, at most 32 MB each, PNG at most 4096 pixels a side, WAV 16 or 24 bit PCM or 32 bit float, 8 to 192 kHz. Pictures and sounds carry no metadata (`tools/check_assets.py`).

Coordinates are the table's own units, x right and y down. Angles are degrees, positive clockwise. `tests/PackFixture.hpp` holds a small complete table.

## Top level

| Key | Meaning |
|---|---|
| `format` | 1 |
| `id`, `title` | `id` is the folder's name |
| `width`, `height`, `ballDiameter` | Any shape and size |
| `balls`, `ballSaveSeconds` | Balls in a game (3), ball save after each serve (0) |
| `tiltDecaySeconds` | A nudge warning is forgotten after this long (5) |
| `plunger` | `ball` [x, y], `travel`, `maxSpeed` (units a second at full draw), `minSpeed` (at a tap; three quarters of `maxSpeed` if not said), `direction` [x, y] |
| `art` | `background`, `ball`, and optional `overlay` (drawn over balls of level 0) and `backgroundLit` (the background with its lights on, blended over it as far as a script's `setDeckLight` says, always eased). With `giMask` (a grey picture of where that light falls, the three of one size) and a `showPolicy` that has a `compositeFormula`, the light and a show's tint follow the design's rule instead: `src/platform/DeckLight.hpp` |
| `script` | Optional: the name of rules written in code (below) |
| `elements`, `sprites`, `lamps`, `rules`, `sounds` | Below |

## Elements

Each has a `type`, and an `id` unless it is a wall or a drain. `level` is 0 (playfield) or 1 (overhead). A ball meets only the parts and balls of its own level; the plunger is on level 0.

| Type | Fields |
|---|---|
| `wall` | `points`, `closed`, `radius`, `restitution` |
| `post` | `center`, `radius` |
| `bumper` | `center`, `radius`, `kick` (speed given) |
| `kicker` | two `points`, `kick` |
| `target`, `drop` | two `points`. A drop goes down when hit |
| `sensor` | `center`, `radius`, `toLevel` (moves the ball between levels) |
| `hole` | `center`, `radius`, `hold` (seconds), `exit`, `exitVelocity`, `toLevel` |
| `flipper` | `button` (left or right), `pivot`, `length`, `baseRadius`, `tipRadius`, `restDeg`, `activeDeg` |
| `drain` | `center`, `size` of a rectangle that ends the ball |
| `rail` | A ramp or wire. `points` (the path), `radius` of its mouth, `minSpeed`, `crest`, `climb`, `maxSpeed`, optional `altPoints` or `into`, optional `join` with `joinAt` |
| `spinner` | `center`, `radius`. A passing ball turns it; each turn is `spin:<id>` |
| `oneway` | two `points`, `pass` [x, y]: a wall the ball goes through in that direction only |
| `captive` | two `points` (home and far end), `radius`: a target that slides when struck |

A rail takes a level 0 ball that enters its mouth moving along its first stretch, and carries it on level 1. The ball slows by `climb` (units a second, each second) for the first `crest` units and rolls back out of the mouth if it stops; past the crest it gathers speed up to `maxSpeed`. Reaching the far end is `rail:<id>`. A rail with `join` (a second part's name, a ramp's wire) and `joinAt` (how far along `points` it begins) says `rail:<id>` as the ball passes `joinAt` and `rail:<join>` at the far end, and `rail_rolling:<join>` is that part's loop; the converter writes them for a ramp whose `exitTo` is a ramp. Rules written in code may divert it to `altPoints`. A rail with `into` (the id of a `hole`; not with `altPoints`) ends in that hole: after `rail:<id>` the hole takes the ball as if it had rolled in (`enter:<hole>`) and lets it out by its own `hold`, `exit` and `exitVelocity`. The converter writes it for a ramp whose `exitTo` is a hole, and runs the path on to the hole's middle.

Any element but a drain may start out of play with `"down": true`, for rules to raise (a save post, a kickback).

A table needs at least one flipper and one drain. Walls, posts, bumpers and targets may have a `motion`:

- `{"type": "spin", "pivot": [x, y], "speed": degreesPerSecond}`
- `{"type": "swing", "pivot": [x, y], "from": degrees, "to": degrees, "period": seconds}`
- `{"type": "slide", "offset": [x, y], "period": seconds}`

### Risers

A `riser` is stored under the table and rises into play. The ball rolls over it while it is down.

| Key | Meaning |
|-----|---------|
| `points` or `center` + `radius` | the solid outline once it is up (a closed run of 3 or more points, or a circle) |
| `opening` | outline it comes through; default the solid outline. It waits until no ball is on it, or due out on it from a hole or a rail |
| `seconds` | time to rise or sink (0.6) |
| `hold` | seconds it stays up, not counting time in multiball; 0 (the default) until a rule lowers it |
| `kick` | speed it throws the ball off at, as a bumper does, once fully up (0: it is only solid) |
| `rise` | how far its picture moves from down to up |

A riser drawn by `points` sounds from their middle.

The rules raise and lower it with `{"raise": id}` and `{"lower": id}`. Events `up:<id>` and `sunk:<id>` follow. A ball striking it once it is fully up is `hit:<id>`; while it is still rising it is solid but is not struck. A ball that goes into a hole or onto a rail ending on the opening while the riser is rising makes it stop and give way until that ball has gone. One already up stays up, so no hole or rail should let out inside its solid outline. Raising one that is up starts its `hold` again. `score:<n>` is an event: the score has reached n.

It sounds `<id>:rise`, `<id>:lower` and `<id>:hit` where the table has files of those names; otherwise, as it rises and sinks, a sound named for the riser itself, or `riserUp` and `riserDown`, and when a riser with a `kick` is struck, as a bumper does.

A sprite that follows it shows its frames in order as it rises; it is hidden while down unless it has a `downFrame`. A `hitFrame` among those frames ends the run: the frames before it are the way up, and it shows only for a hit.

## Saved games

A game on any table can be left and resumed: `PackGame::save` and `load`. A script writes all it remembers in `archive`. A save is good only for the table it was made on (its parts, their places and names); the menus offer CONTINUE only for a file that `load` takes. The app keeps one per table, `savedgame-<id>.bin`, written when a game is paused, left for the tables, or the app closes; the picker then offers CONTINUE, the game comes back paused, and the file is gone once read.

## Sprites and lamps

A sprite is a sheet of `columns` by `rows` frames (`frames`, `fps`, `loop`) drawn at `x`, `y`, `w`, `h` on `layer` 0 (under the balls) or 1 (over the playfield balls). `follow` names an element, or `plunger`, and the sprite moves and turns with it; draw it as that part stands at rest. Otherwise it may have its own `motion`. `pivot` is what turning turns about. `hidden` sprites show only when a rule plays them.

Further sprite keys: `angle` (degrees, turned about the pivot), `frame` (shown when nothing else applies), and frames for what a followed element is doing: `hitFrame` (for `hitSeconds` after a hit), `downFrame` (while down, instead of hiding), `pressedFrame` (a flipper's button held). With `lamp` and `litFrame` the sprite changes while that lamp is lit. A sprite that follows a spinner takes its frame from how far the spinner has turned.

A lamp is a picture (`id`, `image`, `x`, `y`, `w`, `h`, `layer`) drawn while the lamp is lit. It may be one cell of a sheet (`columns`, `rows`, `frame`), turned (`angle`), coloured (`tint` [red, green, blue]) and faintly shown while unlit (`offAlpha`, 0 to 1). `offShade` (0 to 1) dims its colour while unlit, and `glow` (0 to 1) adds it again as light while lit.

Lamps are drawn within the light show's limits: a blinking lamp blinks twice a second, and a lamp named `flasher_...` flashes no more often than a hit does on the classic table. With reduce motion nothing switches: blinking lamps breathe, chases and toggling lamps hold steady, and flashes rise and fall softly. A script may lay a colour and level over a lamp (`runLamp`) or flash it (`flashLamp`).

## The ball's path

Everything here is optional. A table that gives none of it plays and draws as
it did. It comes from the design's ball path plan, and the importer copies it.

### Draw order

A table that numbers anything is drawn lowest number first, 0 to 100. A sprite
takes `"zLayer"`, or `"layers"`: up to eight pictures drawn in its place, each
`{"image", "zLayer", "opacity", "blend": "additive"}`, laid out and moved as
the sprite's own. A rail takes `"zLayer"` (its bed), `"ballZLayer"` (a ball on
it) and, for the part it runs on into, `"joinZLayer"` and `"joinBallZLayer"`.

What gives no number keeps its place in the usual order, in these bands: under
the lamps 10, lamps 10, sprites and balls on the table 20, the overlay 25,
sprites over the balls 65, a ball on a rail 75, flashers and bursts 90. Each
ball has its own number. Balls sharing one are drawn the higher in front, then
the nearer the player.

### Height

A rail may give `"pathZ"`, a height from -0.45 (under the table) to 1 for each
of its `points`, and `"coveredSegments"`: `{"fromIndex", "toIndex", "ballTint",
"ballTintMix", "brightnessMul"}`, indices into `points`. How height shows is
`presentation.ballVisuals` as the design writes it: the ball's size, its cast
shadow and the light on top of it, and the dark edge `darkContrastRimPx` (table
units, like the other `Px` values). A ball's shadow falls at zLayer 18, or one
above the bed of the rail it rides. `rollSpinFromVelocity` and
`shadowZLayerOffset` are not read.

### Hand-overs

A hand-over is one timed stretch of the ball's way, written as the design's
`TransitionSpec`: `durationSec`, `speedMode` `"preserveEntrySpeed"` with
`minSpeedUnitsPerSec` and `maxSpeedUnitsPerSec` (the time is the way's length
at the ball's speed, 0.03 to 0.18 s), `maxDropDistanceUnits`, `easing`,
`waypoints`, `targetPoint`, `continueFromVelocity`, `velocityDriftScale`,
`entryVelocityBlend`, `ejectStartPoint`, the curves (`zCurve`, `zLayerCurve`,
`scaleCurve`, `alphaCurve`, `tintCurve`), `clipCircle`, `settleBounce` and
`events` (`sound`, `gain`, `fx`, `lampPulse`).

It changes how the ball is seen and heard. Where a ball comes out of anything
and how fast is as without it: a hand-over may only make it later.

- A rail takes `"joinTransition"` (where it runs on, shown from `joinAt` to
  `"joinTo"`, units along the rail), `"endTransition"` (at its far end, to the
  table or into a hole) and `"rollbackTransition"`.
- A hole takes `"ballHandling"`: `capture`, `undergroundHold`, `eject`,
  `subwayArrival` and `dedupeWithIncomingRampExit`. Its phases lie within the
  hold. A way out with `continueFromVelocity`, or one that does not end at the
  exit, is shown over the ball once it is out.
- `"ballPath"` at the top holds what belongs to no part: `"drain"` (a
  hand-over; the drain element still decides when a ball is lost), `"ballServe"`
  (`postDrainDelaySec`, the roll in from the trough, `autoLaunchSequence`) and
  `"plunger"`, the design's `plunger.ballHandling`: the ball rides the rod, the
  spring is stretched between its ends, and a strike is made before the ball
  leaves, at the speed the pull had already set.

The drain's hand-over may add `applyPlayfieldGravity` with
`gravityUnitsPerSec2`, which bends the ball's own flight down the slope, and
`finishPastY` with `maxDurationSec`: the way is over once the ball is past that
line, at the latest after that time.

`presentation.ballTrail` with `shape` `"continuous_ribbon"` draws one tapered
streak behind each ball in place of the row of glows: `deckColor`, `rampColors`
(by rail, else `default`), `multiballPalette` and `bandStageScaling` choose its
colours.

A hole tells rules and shows `"out:<hole id>"` in the step it lets the ball
go (or as its lift begins, where the lift is made during the hold).
`"deckCapture"` in `ballHandling`, with `deckUndergroundHoldDurationSec`, is the
way in for a ball that rolled in over the deck (height up to 0.20) where that
differs from one a ramp brings. With `shadowZLayerOffset` in `ballVisuals`, a
shadow lies behind its ball and is gone by height -0.04.

A rail with a wire may give `joinZ`, the ramp's own height at the point the two
share (`pathZ` holds the wire's there). A hole with `ballHandling` does not let
a ball out while another lies where it would come out.

A riser may give `solidUntilLowerHeightFrac` (solid on the way down while higher
than this) and `hatchCloseAtLowerHeightFrac` (from there down it shows its closed
hatch). `ballServe.wellAnimation` turns the pictures of one toy at each serve,
when the ball lies on the rod, and at the launch.

A flipper may give `upSpeedMin`, `upSpeedMax`, `upSpeedExponent` and
`returnSpeed` (radians a second), a sensor a `kick` for a script to throw with,
and a post a `minRebound`. No ball goes faster than 2750 units a second. A tilt
ends the ball save at once and takes back any ball not yet in play; a new ball
still in the launcher cannot be tilted.

A saved game keeps a hand-over that is under way. Bursts and lamp pulses are
not kept.

## Sounds

`sounds` is a list of `{"name", "file", "gain", "music", "loopStart", "loopEnd"}`, loop points in the file's frames. Files play in stereo at 48 kHz (other rates are resampled); a mono file plays in the middle. The output is limited to just under full scale. Keys the game does not know are ignored.

A sound's name is an element's `id`, a cue (`flipper`, `launch`, `bumper`, `kicker`, `target`, `sensor`, `holeIn`, `holeOut`, `drain`, `nudge`, `tilt`, `ballSaved`, `extraBall`, `gameOver`, or one a rule asks for) or a moment (see Light shows). A moment plays the sound of its full name (`lock:1`), or else of its short one (`lock`), except that `tilt:warn_1`, `tilt:warn_2` and `ball_save:ending` are only warnings and take no short name's sound. A sound that several names share is heard once in a step. A script's own `jackpot` sound gives way to a moment that has one; any other sound a script names stands, and the short name stays quiet. A table with any effect of its own is silent where it has none; only a table with no effects gets the game's synthesised ones.

All of these are optional. The format is new and may change.

| Key | Meaning |
|-----|---------|
| `takes` | Files instead of `file`; one is chosen at random, never the one just played. (`file`, if also given, is the name light shows know it by) |
| `strength` | Bands by the ball's speed, table units a second, slowest first: `[{"from": 0, "takes": [...]}, {"from": 500, "takes": [...]}]`. These decide the take; `takes` beside them only lists the files. With no speed known, the last |
| `gainByStrength` | `[at a standstill, at full speed]`, in place of `gain`, when the speed is known. Full speed is the plunger's `maxSpeed` |
| `strengthInput` | `"pressStrength01"`, for a flipper's sound: each band's `from` is then how hard the flipper was pressed, 0 to 1, not the ball's speed, and a band's `gainRange` and `pitchRange` (`[at its start, at its end]`) set the loudness and pitch. Only that band's takes are played |
| `pitchJitter` | Up to this much faster or slower each time, 0 to 0.5 |
| `pan` | -1 (left) to 1 (right), or `"element"`: where the part that sounded is across the table |
| `layers` | Up to four sounds that go with it: `[{"file", "delayMs", "gain"}]` |
| `duckMusic` | `{"db": -4.5, "attack": 0.04, "release": 0.35}`, seconds: the music comes down while it plays |
| `priority` | -100 to 100, default 0. With every voice taken, a sound takes one of no higher rank and priority, or is dropped |

A spoken line has `"callout": true`, a moment or cue as its name, `gain`, `pan`, `priority`, `duckMusic` and `cooldownSec` (not said again sooner). In a step the line of highest priority is said; while as many as `maxConcurrentCallouts` are speaking, one of higher priority takes over and any other is dropped.

A loop has `"loop": true` and the name `ball_rolling` (the fastest ball loose on the table), `rail_rolling:<id>` (a ball on that rail or ramp) or `rail_rolling` (on any). It takes `file`, `gain`, `loopStart`, `loopEnd`, `pan`, and `gainBySpeed` and `pitchBySpeed`: `[at a standstill, at full speed]`, the first in place of `gain`. Full speed on a rail is its `maxSpeed`.

Music has `"music": true`.

### Songs in tracks

A music entry may be several loops of one song in place of one `file`:

```json
{"name": "main", "music": true, "bpm": 136, "beatsPerBar": 4, "loopStart": 0, "loopEnd": 0,
 "stems": [{"name": "drums", "file": "main_drums.wav", "gain": 1.0, "on": true},
           {"name": "bass", "file": "main_bass.wav", "on": false}]}
```

One to eight stems. They are read at one place in the song, so they start on the same sample and stay together through pause, the background, a change of audio output and a change of which are heard. `on` (default true) says whether a stem is heard until a script says otherwise. A script calls `PackGame::setTrack(song, stem, on, at, fadeSeconds)`: `at` is `At::Now` (default), `At::Beat` or `At::Bar`, and the fade (default 0.05 s, never under 0.005) is linear and begins there. Asking for the old state again before the beat or bar arrives takes the request back. Stems use none of `maxVoices`. A saved game keeps which stems are on; the song starts again from its beginning.

What the files must be:

- All stems of a song at one sample rate and of exactly the same number of frames, or the table does not load. Use 48000 Hz; 16 or 24 bit PCM or 32 bit float; mono or stereo (they may differ).
- Exported from one session from the same start, so that frame 0 is the same moment in each.
- `loopStart` and `loopEnd` are in the files' frames and hold for every stem. Each stem must loop without a click by itself.
- Beats are counted from frame 0 at exactly `bpm`: a beat is 2880000 / `bpm` frames at 48 kHz. Make the loop (and any lead-in before `loopStart`) a whole number of bars, to the nearest frame.
- The stems are summed: leave headroom, or the limiter turns the whole output down.
- Files are held in memory unpacked: 23 MB a minute for a stereo stem, 11.5 MB for a mono one.

`mix`, at the table's top level: `sfxGain`, `musicGain`, `voiceGain`, `loopGain` (each times the sound's own), `musicCrossfadeSec` or `crossfade` (equal power, default 0.5), `pauseFadeSec` (0.05), `maxVoices` (24, up to 32), `maxConcurrentCallouts` (1), `masterGain` (over all four gains), `duckMusicDbOnCallout`, `duckAttackSec` and `duckReleaseSec` (for a line with no `duckMusic`), and `priorityOrder`: of `callout` and `mechanical`, the one named first gives way last.

## Rules

`{"on": event, "if": [conditions], "do": [actions]}`

Events: `rail:<id>`, `spin:<id>`, `start`, `ball`, `drain`, `multiballEnd`, `hit:<id>`, `enter:<id>`, `down:<prefix>` (every drop whose id starts so is down), `lit:<prefix>` (every lamp whose id starts so is on).

Conditions: `{"lampOn": id}`, `{"lampOff": id}`, `{"count": name, "atLeast": n}`, `{"multiball": true or false}`.

Actions: `{"score": n}`, `{"lamp": id, "state": "on" | "off" | "blink"}`, `{"count": name, "by": n}`, `{"resetCount": name}`, `{"multiball": balls}`, `{"ballSave": seconds}`, `{"multiplier": n}`, `{"extraBall": 1}`, `{"resetDrops": prefix}`, `{"play": sprite}`, `{"sound": name}`, `{"music": name}`, `{"message": text}`.

## Rules in code

Modes, countdowns, combo windows and the like are beyond the list above. A table may name a script (`src/core/pack/TableScript.hpp`), which hears every event and acts through the game's public functions. It runs alongside `rules`.

A script may hold back the end of the last ball (`lastBallDrained`, `bonusCountSeconds`, `deferEnd`), serve one more (`serveLastBall`) and end the game itself (`finishGame`), as Voltage Fang Festival's last-ball encore does. Voltage's rules are tested on a table of the test's own, and a whole game is played on the built one (tests/VoltageTest.cpp). It saves only the fields its design lists, and works out the rest from the balls in play when a game is loaded.

The converter also copies the design's `layout.json["rules"]` into `table.json` as `designRules`, as written. The engine reads nothing of it; a script asks by name, the names joined with dots and a list's entries by number: `game.rule("multiballPacing.ferrisPodsForMultiball").number(3)`. `PackGame::rule` gives a null value where the table says nothing, so `number(fallback)`, `boolean()` and `string()` give their fallback and `items()` and `members()` are empty.

Abyss Carnival's script takes its points, timers, lamp states and bonus from the design's `design.md` and `layout.json["rules"]`. It needs a sensor `loop_left_orbit` for the left orbit.

A script that needs to know which flipper made a shot says so (`hearsTouches`), and then hears `touch:<flipper id>` as a ball meets one. No other table gets the event.

The converter keeps diverters that bar the way at rest (`REST_BLOCKS`) standing at their rest angle until the script opens them, and adds a design's `presentation.overlap.tableOverrides` for the tables in `OVERLAP_OVERRIDES`.

Abyss Carnival, Molten Sugar Kingdom (`molten_sugar_kingdom`) and Voltage Fang Festival (`neon_monster_jam`) are offered. A table that is built but not offered yet lives in `assets_off/` (the same layout as `assets/`), so none of its files are copied into the game. To switch one on:

1. `git mv assets_off/tables/<id> assets/tables/ && git mv assets_off/tables/interface/<id> assets/tables/interface/`
2. In `tools/art/SHA256SUMS`, replace `assets_off/` with `assets/` on its lines.
3. Point its test, if it names `assets_off/`, at `assets/`.
4. Run `import_menus.py` naming every table of the build (below) and update the menu pictures' sums, or the table has no card, how-to pages or tab art.

`import_table.py` rebuilds a table where it lies. `import_interface.py` writes `assets/tables/interface/`, after clearing it, and the skin of a table under `assets_off/` back there.

## High scores and initials

A table keeps its five best scores in `scores-<id>.txt`. A game that makes them asks for three initials on the design's initials screen before the end of the game: type letters, or use the arrows or Up and Down to change one, Left, Right or Backspace to move, Enter or Escape to finish. The score is saved as soon as it is made; quitting at the screen keeps it under the letters shown. The letters are offered again for the next new score until the application closes.

## Light shows

Authored effects, played by `PackShows` from what happens in the game. The engine plays what the file says and nothing where no file says it. Shows are the picture only: they change nothing in the game and are not saved, so a restored game starts with none playing. A bad value rejects the table; an unknown kind of track is left out and logged.

A show track written `hud` is a `message`; a message key the game does not read stops the converter, except those it lists as waiting on a designer (`REFUSED_MESSAGE_KEYS`), which it leaves out and names. A `music` entry that is only one track of a song in tracks is dropped.

Six sound names the design's shows use before they are recorded (`NOT_YET` in the converter) are left out until `audio.json` lists them.

A toy layer with a `pivot` in the design is placed at `pivot` plus its `placement.offset`, by the `pivotNorm` of the layer or else of its sheet, and turns about that point; a layer with only a `pivotNorm` hangs from the toy's `jawPivot`; any other sits on the toy's `center`.

`tools/tables/import_table.py` copies `shows` (or `shows.json`), `presentation` and `transitions` from the design, and writes what names things: `colors` {name: [r,g,b]}, `lampGroups` {name: [lamp ids]} (from the lamps' `group` and `bank`; `ring` is the riser's `lamps`), `sheets` {name: {image, columns, rows, cell [w,h], frames [names]}} and `aliases` {name: [sprite ids]} (toys, `toy.layer`, risers). It rewrites design sound and music ids to file names.

### A show

`{"id", "trigger" or "triggers", "seconds", "loop", "priority", "retrigger", "until", "tracks"}`

| Key | Meaning |
|---|---|
| `id` | Unique |
| `trigger` | A name or a list (below) |
| `seconds` | How long it lasts, above 0 |
| `loop` | Plays over until ended |
| `priority` | Higher wins where shows meet (0) |
| `retrigger` | `restart` (default) or `ignore` while already playing |
| `until` | Names that end it |

At most 16 play at once; past that the least important, oldest first, makes way. `cancelOnEvents` adds to `until`; `respectTiltLock` keeps a show from starting for the drain that ends a tilted ball. Other keys, `demo...` among them, are ignored.

### Triggers

Every event of the game (`hit:<id>`, `enter:<id>`, `rail:<id>`, `spin:<id>`, `up:<id>`, `sunk:<id>`, `down:...`, `lit:...`, `flip:left`, `flip:right`, `launch`, `start`, `ball`, `drain`, `multiballEnd`), `attract` (loops on the game over screen), and these moments: `tilt`, `ball_save`, `game_over`, `extra_ball`, `multiball_start`, and from a script `jackpot`, `mode_start`, `mode_complete`, `tower_rise`, `skill_shot`, `combo`, `bonus`.

A moment may be raised as `name:detail`. Shows made for exactly that play; if there are none, the shows for `name` play. Every table also has `nudge`, `tilt:warn_1`, `tilt:warn_2`, `ball_save:ending` (3 s before the ball save ends) and `shoot_again`. A script raises its own; Abyss Carnival raises the names listed in the design's `game_code_today/moments.md`:

- `jackpot:maw`, `super`, `ferris`, `showdown`, `victory`, `wizard`, `wizard_super`; `super_lit:maw`, `wizard`
- `mode_ready`, `mode_start:<mode>`, `mode_step:<mode>`, `mode_lit:jelly_rave`, `mode_complete:<mode>`, `mode_ending`, `mode_timeout:<mode>`, where `<mode>` is `jelly_rave`, `coral_rush`, `ferris_frenzy`, `prism_surge`, `ticket_blitz` or `abyss_dive`
- `multiball_start:maw`, `ferris`, `showdown`, `wizard`; `add_ball`; `pod:lit`; `lock:1`, `2`
- `combo:1`, `2`, `3`, `grand`; `skill_shot:soft`, `lane`, `super_armed`, `super`
- `voltage:hit`, `2`, `3`, `5`, `end`; `bank:jaw`, `tick`, `ride`
- `mystery:lit`, `1`, `2`, `3`, `4`, `4_points`; `extra_ball:lit`; `kickback:lit`; `post:up`, `down`; `diverter:open`
- `tower_rise`, `tower_ending`, `bonus`, `bonus:tower_super`, `wizard:lit`, `mode_start:wizard`, `wizard:victory`, `wizard:end`

`enter:kickback_left` is a moment only when the kickback saves the ball.

### Values in texts

A popup's or display line's text may hold `{points}`, `{base}`, `{total}`, `{best}` (with commas), `{bonus_x}`, `{mult}`, `{ball}`, `{balls}`, `{locks}`, `{count}`, `{left}`, `{seconds}`, `{mode}`, `{extra_balls}`. They are taken when the show begins. A script gives its own with `setValue` and `setWords` before raising a moment; a value nobody gives is left out. A popup of `"score"` shows what the event or moment paid. `"at": "event"` is the middle of the part whose event started the show.

A show with a `sound` track replaces the game's own sound for what started it.

### Tracks

Times are seconds from the show's start. `t` is when a track begins and `seconds` how long (to the show's end). `ease` is `linear`, `step`, `in`, `out`, `inout`, `easeInOutSine`, `easeInQuad`, `easeOutQuad`, `easeInOutQuad`, `easeInCubic`, `easeOutCubic`, `easeInOutCubic`, `easeOutQuart`, `easeOutBack` or `easeOutElastic`. A colour is a name in `colors` or [r,g,b].

| Track | Fields, with what is taken when one is left out |
|---|---|
| Any | `easing` is read as `ease` |
| Lamp keys | `lamps` (or `flashers`), `keys` [[t, level 0-1, colour?]], `ease`. Nothing before the first key; the last holds. No colour: the one before, else the lamp's tint. `bloomRadius` (88) for flashers |
| Lamp wave | `lamps`, `order` (`clockwise`), `t`, `step` (0.05), `hold` (0.22), `fadeOut` (0.14), `repeats` (1), `repeatInterval` (lamps x step + hold/2), `color` or `palette` (tint), `level` (1), `origin` [x,y] (half the width, 0.52 of the height) |
| Flasher wave | `flashers`, the same with `order` `simultaneous`, `step` 0.08 (0 if together), `hold` 0.14, `fadeOut` 0.16, `repeatInterval` max(0.42, n x step + hold + fadeOut), `intensity` (1), `bloomRadius` (the presentation's, else 88) |
| Light | `gi` [[t, level, colour?]], `ease`, `tint` colour. The track's `tint` before a key's own colour. A key's colour runs into the next key's; a key without one lets the colour go |
| Effect | `fx` frame name (or `frames` + `fps`), `sheet`, `at`, `t`, `seconds`, `scale` and `alpha` and `rotate` (a number or [from, to]; 1, [1, 0], 0), `ease` for scale (`easeOutQuad`), `color` (the picture's brightness in that colour, its near-white kept white: the design's `tint_fx_rgba`), `additive` (true: its light is added; false: it is laid over), `layer` 0 for under the balls |
| Sprite | `sprite` (a sprite, sheet or alias), `frame` or `frames` + `fps`, `t`, `seconds` |
| Rising | `rising` (a riser), `sequence` [{`t`, `state`}]: from each `t` (from the show's start) the riser's pictures show that state, a frame of its sheet. The hatch is open for every state but `hatch_closed`, `down` and `..._hidden`; the body is hidden while the state is the hatch's |
| Toy | `toy` (the same names), `angle` [[t, degrees]] held in place of the sprite's own, `rpm` [[t, rpm]] in place of its spin, `ease` |
| Shake | `shake` {`units`, `seconds`, `t`, `freqHz` 26} |
| Popup | `popup` (text, `score` or `message`), `subtext`, `at`, `t`, `seconds`, `style` (`score_pop` or `banner_slam`), `size` (the style's), `color` (gold), `accentColor` (cyan), `riseUnits` (0), `ease` (the pop in), or `keys` [[t, dx, dy, alpha, scale]] in place of the style's movement. Text beginning with a digit or + is in the gold lettering. At most 4 a show, 47 characters |
| Display | `message` {`title`, `subtitle`, `ballText`, `jewelPattern` `off`/`steady_progress`/`chase`/`chase_fast`/`burst`/`strobe`/`fade`, `t`, `seconds`}; for an LED board also the keys under "LED status board" |
| Sound | `sound` (trigger name, file name, or file name without `sfx_`), `t`. Not played twice when the game plays the same file in that step |
| Music | `music` (the same, or `stop`), `t`. Lasts until the table's own music changes or the next ball |
| Ball trail | `ballTrail` {`t`, `seconds`, `color`, `width`, `length`, `additive`} |

`lamps` takes a lamp id, a group (`group:x` or `x`), a pattern with `*`, `all` (every lamp; in `flashers`, every flasher), or a list. Orders: `listed`, `clockwise` (by angle round `origin`, from nine o'clock), `counter_clockwise`, `bottom_up`, `top_down`, `left_right`, `right_left`, `radial_out`, `radial_in`, `alternate_even`, `alternate_odd`, `simultaneous`, `alternating` (every other one, changing each repeat).

### Presentation

Every key is optional.

| Key | Meaning (value when left out) |
|---|---|
| `giBaseline` | `attract` (the game over screen), `idlePlay`, `modeActive`, `multiballActive`, `wizardActive`, `tilt`: the table's light in each state, in place of the script's. Without it the script's `setDeckLight` holds |
| `lampRendering` | `unlitAlpha`, `unlitBrightness`, `litAlpha`, `litBrightness` (over 1 is added as light), `litAdditiveHalo` {`enabled`, `radiusMultiplier` of the lamp's half width, `alpha`}, `shotArrowLitHalo` {`radiusMultiplier`, `alpha`} for the `lamp_shot_*_arrow` lamps instead |
| `flasherRendering` | `offScale`, `litScale` (read by the converter), `litAdditiveBloom` {`radiusUnits`, `alpha` 0.88, `starburstRays` true} |
| `ballTrail` | `normalMinSpeedUnitsPerSec`, `normalColor`, `normalSamples` (7), `normalAlpha` (0.38), `rampColor`, `multiballColors`, `additive` (true), `width` (16), `sampleSeconds` (0.016) |
| `hudMotion` | `scoreRollSpeedPerSec` (at once), `scorePopMinAward`, `scorePopPeakScale` (1), `scorePopSeconds` (0), `scorePopEase` (`easeOutBack`), `marqueeBulbsHz` (2; the cabinet's arch bulbs) |
| `popupStyles` | `score_pop`, `banner_slam`: `size` (28, 38), `subSize` (0.48 of size), `pill` (false, true), `startScale` (0.4), `overshoot` (1.18), `popIn` (0.16), `settle` (0.30), `fadeFrom` (0.78), the last three as shares of the popup's time |
| `shake` | `decay` (3.2), `yShare` (0.72), `yRate` (1.17) |
| `tintWash` | A light tint's strength (0.14), at most 0.25 |
| `backgroundTransparency` {`enabled`} | The background is clear outside the table, so a tint washes only what is painted, less where the paint is dark |
| `maxLargeFlashHz`, `reduceMotion` {`maxFlashHz`, `replaceStrobesWithFadeSec`, `continuousToySpinScale`} | Can only make the engine's own limits gentler. A toy that goes round of itself (a script's `spinSprite`) is drawn at `continuousToySpinScale` of its speed (1 unless given) |

Other keys are ignored.

Flashers (lamps named `flasher_...`) are drawn over both levels.

`baselineStatusDisplay` (when `enabled`) is what the board says between callouts: `widePanelLines` {state: [line, line]} and `portraitStripRightBay` {state: words}, with `{values}`. A table with no `baselineStatusDisplay` may give it as `hudChoreography.baselineStatusDisplay`: `widePanelTemplates` {state: {`line1`, `line2`}} and `portraitStripTemplates` {state: words}. The states are the script's (`TableScript::status`). On the wide panel the two lines take the place of the best score; on the portrait strip the short one takes the place of the ball number. States the table does not word take the show policy's lines (`channels.hud.baselineStatusDisplay`), which also gives the readout's `style` (colours, backdrop, fades; its point sizes are kept as proportions of the two lines, not converted) and `shotArrowLitHaloDefaults`, the dark edge round lit `lamp_shot_*_arrow` lamps (a table's `lampRendering.shotArrowLitHalo.darkCollarPx` overrides the width).

### Show policy

`showPolicy` is the design's `tools/art/interface/show_overlap_policy.json`, copied by the converter. Without it, none of the following is done. Read from it:

- `channels.gi`, `lamps`, `toys`: `releaseSec` and `releaseEasing`, the way back to the live game after a show. `gi.defaultBaseLevels` fills states `presentation.giBaseline` leaves out. `gi.compositeFormula`, if present, draws the table's light by that formula (without the mask, which no table has).
- `channels.fx.maxSimultaneousParticles`. Shakes do not add: the strongest wins.
- `channels.popup`: with `maxBannerSlots`, one `banner_slam` at a time, `maxQueueDepth` waiting, `staleDropAfterSec`, `betweenQueuedGapSec`, `minHoldSec.banner`, `safeHorizontalMarginUnits`, and `ballVisibilityProtection`. A banner of higher priority takes the place; others wait. Popups of priority 4 or less are left out under a banner of 7 or more.
- `sameFrameCoalescing`: within `windowSec`, a winner silences the light, popups and display lines of what it suppresses.
- `globalPhotosensitivityGuard.reduceMotion.popupMotion`: moving popups fade where they are instead of being left out.

`playfieldPopupsEnabled` false (or `channels.popup.enabled` false): no popup or banner is drawn over the playfield.

A show of priority 10 ends all others. With a policy, lamps the game lights stay dark while tilted.

### LED status board

A table is boarded once a display line has a `boardMode`. Its callouts are then queued (`core/pack/LedBoard.hpp`) and drawn in the designed score display (`platform/PackSkin`), and the display's plain message no longer takes the score's place on the upright bar.

A display line's board keys: `boardMode` (`message_bay`, `strip_banner`, `full_board_takeover`), `transition` (`wipe_left`, `zoom_slam`, `iris_burst`, `vertical_flip`, `fade`), `replacesScoreOnWidePanel`, `widePanelTakeoverHoldSec`, `replacesScoreOnPortraitStrip`, `stripHoldSec`, `stripTitle`, `stripSubtitle`, `stripBadge`, `tubePulseColor` and `tubePulseHz` (the lit window's rim and halo, and the cabinet's tube glow), `marqueeHz` (the arch bulbs), `boardFx` (a sheet frame), `boardAnim` (a scene, below).

Scenes (`presentation.boardAnimations`, {name: scene}) play behind a message on the cabinet only, clipped to the window's glass: a full takeover in `target.widePanel` (`window1`, `window2`, `window3`, `all_windows`), any other message in `window3`. A scene has `loop`, `cycleSec`, `textBehavior` (`widePanelAlpha`, `darkenCenterScrimAlpha`), `reduceMotion` (`sampleAtSec`, `alphaScale`, `fadeInSec`, `fadeOutSec`) and `sprites` (at most 24): `sheet`, `frames`, `frameRateHz`, `blend` (`alpha`, `additive`), `zOrder`, `tint`, `ease`, and keys `[t, v]` for `x`, `y` (shares of the window), `scale` (of its height; `sizeMode` is `window_height` alone), `rotateDeg`, `alpha`. A scene supersedes `boardFx`. `platform/BoardArt` bakes the pictures at loading.

A message that takes over from another, or follows it in the queue, does so over unbroken glass, so the score never shows between them; on a phone, after 3.6 s of hidden score the message leaves first and the score stands for 1.2 s. The arch bulbs are held to `marqueeHz` 2 (three lightings a second).

From `showPolicy.channels.hud`: `maxQueueDepth`, `dedupConsecutiveIdentical`, `minHoldBeforeInterruptSec`, `bonusBeforeShootAgainRule`, `bonusBeforeGameOverRule` and `bonusDurationSec`, `transitions`, `widePanelPlacement` and, over it, `widePanelPlacementByTable.<table id>` (`line1YNorm` and `line2YNorm`, the middles of the third window's two bays, the ornament between them, and `statusBulbsYNorm` / `hasStatusBulbs` for the jewels) and `contrastRule` (glass and letter colours). The show's `priority` is the callout's tier: up to 5 the newest replaces and none waits behind a greater one; from 6 they wait; 9 and 10 turn away anything under 7; 10 is up at once and empties the queue. On a phone's strip a callout that replaces the score shows one line and its `stripBadge`; a message whose `stripPhaseMode` is `even_50_50_two_phase_split` changes that line to `stripSubtitle` half way through `stripHoldSec`. With no badge the narrow bay keeps the ball number. A ball's end comes in order: the `drain` line takes the board and is not cut short, then the `bonus`, then `shoot_again`, and after those what was earned and still up or waiting (priority 7 or more; lesser lines are dropped, and `game_over` clears the rest). After the last ball, `game_over` waits for the `drain` line's `seconds` and the `bonusDurationSec`, or for a flipper pressed afresh; a tilted ball has no bonus and nothing to wait for. After any other ball a flipper pressed afresh dismisses the `drain` and `bonus` lines and their shows. In the `drain` moment `{ball}` is the ball that drained.

| Where | Takes the score (`replacesScoreOn...`) | Otherwise |
|---|---|---|
| Tall panel | Title in the first window, subtitle in the second, the score over the ball line in the third | The third window's two bays |
| Upright bar | Title in the wide window, `stripBadge` (else the subtitle) in the narrow one | The narrow window |

A looping show's line stays up while the show goes round. With reduce motion every transition is the fade, the rim pulses at most 1.2 times a second and the burst does not grow.

### Transitions

`"transitions": {"picker->table": T, "pause": T, "gameOver": T}`, `T` = `{"type": "fade" or "slide", "seconds", "ease" (linear), "from": "left", "right", "top" or "bottom" (bottom), "color" (the shell's backdrop)}`. Only the arriving screen is animated.

### Limits that hold whatever the file says

- No place of the table brightens more than three times in any second (`core/pack/FlashPlaces.hpp`; WCAG 2.3.1's limit). The table is 12 x 16 places; the room's light counts for all of them, a flasher for those under its glow, and a large lamp or additive effect for those under its picture (small effects too, once those shown together cover more than a large one does). A table's `maxLargeFlashHz` also keeps large flashers and effects that far apart where they overlap; the room's light has no such gap. Any other lamp a show drives begins a rise no oftener than a blink (60 steps).
- With reduce motion large lights rise no oftener than once in 150 steps, for the whole table.
- With reduce motion lamps and lights fade instead of switching; there is no shake, no ball trail, and no popup that moves (with a show policy they fade in place); effects neither grow nor turn and fade in and out; toys do not spin faster; the score does not roll or swell; a slide is a fade.

## The menus

The table list, pause console, how to play, high scores, settings, about, end of game and dialogs are drawn from `assets/tables/menu/`, which `tools/tables/import_menus.py` makes from the designer's `tools/art/interface`:

    python3 -I tools/tables/import_menus.py <interface-folder> <tables-art-folder> <table-id>...

Name every table of the build: a table not named has no card, how-to pages or tab art in the menus. After a run, update `tools/art/SHA256SUMS` for the pictures that changed. `Menus` (`src/platform/Menus.cpp`) draws them; `PackShell` acts on what the player asks for.

The interface the tables are played through (`assets/tables/interface/`, `import_interface.py`) has the design's screens; `src/core/pack/Interface.cpp` arranges any other as the design's solver does: a backbox beside the table from 920 by 640 usable points, the score bar and a pod at each side from 600 points wide, else the upright layouts. The touch guide is made from the controls as play has them, for the table chosen (`src/core/pack/TouchGuide.cpp`, the design's `touchGuidePolicy.controlAnchoredLayoutRule`), and is never scaled from another screen's. `tests/data/solver_reference.json` and `touch_guide_reference.json` are the design's own answers, which `core_tests` holds both to.

Flight Academy, the table written in code, is left out of the game. `-DPINBALL_FLIGHT_ACADEMY=ON` offers it again (`AppOptions::flightAcademy`; the tests of it turn it on themselves). Off, its saved game and score files are neither read nor written. The menus follow the number of tables in the build.
