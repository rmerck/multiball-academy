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
| `plunger` | `ball` [x, y], `travel`, `maxSpeed` (units a second), `direction` [x, y] |
| `art` | `background`, `ball`, and optional `overlay` (drawn over balls of level 0) and `backgroundLit` (the background with its lights on, blended over it as far as a script's `setDeckLight` says, always eased) |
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
| `rail` | A ramp or wire. `points` (the path), `radius` of its mouth, `minSpeed`, `crest`, `climb`, `maxSpeed`, optional `altPoints` |
| `spinner` | `center`, `radius`. A passing ball turns it; each turn is `spin:<id>` |
| `oneway` | two `points`, `pass` [x, y]: a wall the ball goes through in that direction only |
| `captive` | two `points` (home and far end), `radius`: a target that slides when struck |

A rail takes a level 0 ball that enters its mouth moving along its first stretch, and carries it on level 1. The ball slows by `climb` (units a second, each second) for the first `crest` units and rolls back out of the mouth if it stops; past the crest it gathers speed up to `maxSpeed`. Reaching the far end is `rail:<id>`. Rules written in code may divert it to `altPoints`.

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

The rules raise and lower it with `{"raise": id}` and `{"lower": id}`. Events `up:<id>` and `sunk:<id>` follow. A ball striking it once it is fully up is `hit:<id>`; while it is still rising it is solid but is not struck. A ball that goes into a hole or onto a rail ending on the opening while the riser is rising makes it stop and give way until that ball has gone. One already up stays up, so no hole or rail should let out inside its solid outline. Raising one that is up starts its `hold` again. `score:<n>` is an event: the score has reached n.

It sounds `<id>:rise`, `<id>:lower` and `<id>:hit` where the table has files of those names; otherwise, as it rises and sinks, a sound named for the riser itself, or `riserUp` and `riserDown`, and when a riser with a `kick` is struck, as a bumper does.

A sprite that follows it shows its frames in order as it rises; it is hidden while down unless it has a `downFrame`. A `hitFrame` among those frames ends the run: the frames before it are the way up, and it shows only for a hit.

## Saved games

A game on any table can be left and resumed: `PackGame::save` and `load`. A script writes all it remembers in `archive`. A save is good only for the table it was made on (its parts, their places and names). The app keeps one per table, `savedgame-<id>.bin`, written when a game is paused, left for the tables, or the app closes; the picker then offers CONTINUE, the game comes back paused, and the file is gone once read.

## Sprites and lamps

A sprite is a sheet of `columns` by `rows` frames (`frames`, `fps`, `loop`) drawn at `x`, `y`, `w`, `h` on `layer` 0 (under the balls) or 1 (over the playfield balls). `follow` names an element, or `plunger`, and the sprite moves and turns with it; draw it as that part stands at rest. Otherwise it may have its own `motion`. `pivot` is what turning turns about. `hidden` sprites show only when a rule plays them.

Further sprite keys: `angle` (degrees, turned about the pivot), `frame` (shown when nothing else applies), and frames for what a followed element is doing: `hitFrame` (for `hitSeconds` after a hit), `downFrame` (while down, instead of hiding), `pressedFrame` (a flipper's button held). With `lamp` and `litFrame` the sprite changes while that lamp is lit. A sprite that follows a spinner takes its frame from how far the spinner has turned.

A lamp is a picture (`id`, `image`, `x`, `y`, `w`, `h`, `layer`) drawn while the lamp is lit. It may be one cell of a sheet (`columns`, `rows`, `frame`), turned (`angle`), coloured (`tint` [red, green, blue]) and faintly shown while unlit (`offAlpha`, 0 to 1). `offShade` (0 to 1) dims its colour while unlit, and `glow` (0 to 1) adds it again as light while lit.

Lamps are drawn within the light show's limits: a blinking lamp blinks twice a second, and a lamp named `flasher_...` flashes no more often than a hit does on the classic table. With reduce motion nothing switches: blinking lamps breathe, chases and toggling lamps hold steady, and flashes rise and fall softly. A script may lay a colour and level over a lamp (`runLamp`) or flash it (`flashLamp`).

## Sounds

`{"name", "file", "gain", "music", "loopStart", "loopEnd"}`, loop points in the file's frames. Files play in stereo at 48 kHz (other rates are resampled); a mono file plays in the middle. The output is limited to just under full scale.

An effect is named for an element's `id` or for a cue: `flipper`, `launch`, `bumper`, `kicker`, `target`, `sensor`, `holeIn`, `holeOut`, `drain`, `nudge`, `tilt`, `ballSaved`, `extraBall` or `gameOver`. The first entry of a name is the one used. A table with any effect of its own is silent where it has none; only a table with no effects gets the game's synthesised ones.

An effect may also say how it is played. All of these are optional, and the format is new and may change.

| Key | Meaning |
|-----|---------|
| `takes` | A list of files instead of `file`. One is chosen at random, never the one just played |
| `strength` | Bands by the ball's speed, table units a second: `[{"upTo": 500, "takes": [...], "gain": 0.8}, {"takes": [...]}]`. The first band reaching the speed; otherwise, or with no speed, the last |
| `gainByStrength` | `{"speed": [slow, fast], "gain": [at slow, at fast]}`, held at the ends, times `gain` |
| `pitchJitter` | Up to this much faster or slower each time, 0 to 0.5 (0.03: three per cent) |
| `pan` | -1 (left) to 1 (right), or `"element"`: where the part that sounded is across the table |
| `layers` | Up to four sounds that go with it: `[{"file", "delayMs", "gain"}]` |
| `duckMusic` | `{"db": -4.5, "attack": 0.04, "release": 0.35}`, seconds: the music comes down while it plays |
| `priority` | -100 to 100, default 0. With all 24 voices taken, a sound takes one of no higher priority, or is dropped |

Loops are entries with `"loop": true`: `ball_rolling` (the fastest ball loose on the table), `rail_rolling` (a ball on a rail or ramp) and `rail_rolling:<id>` (on that one). They take `file`, `gain`, `loopStart`, `loopEnd`, `pan`, `gainBySpeed` and `pitchBySpeed` (`{"speed": [slow, fast], "pitch": [at slow, at fast]}`, pitch 0.25 to 4).

Music has `"music": true`, and changes with an equal-power crossfade of `"mix": {"crossfade": seconds}` at the table's top level (default 0.5).

## Rules

`{"on": event, "if": [conditions], "do": [actions]}`

Events: `rail:<id>`, `spin:<id>`, `start`, `ball`, `drain`, `multiballEnd`, `hit:<id>`, `enter:<id>`, `down:<prefix>` (every drop whose id starts so is down), `lit:<prefix>` (every lamp whose id starts so is on).

Conditions: `{"lampOn": id}`, `{"lampOff": id}`, `{"count": name, "atLeast": n}`, `{"multiball": true or false}`.

Actions: `{"score": n}`, `{"lamp": id, "state": "on" | "off" | "blink"}`, `{"count": name, "by": n}`, `{"resetCount": name}`, `{"multiball": balls}`, `{"ballSave": seconds}`, `{"multiplier": n}`, `{"extraBall": 1}`, `{"resetDrops": prefix}`, `{"play": sprite}`, `{"sound": name}`, `{"music": name}`, `{"message": text}`.

## Rules in code

Modes, countdowns, combo windows and the like are beyond the list above. A table may name a script (`src/core/pack/TableScript.hpp`), which hears every event and acts through the game's public functions. It runs alongside `rules`.

## Not yet supported

Saving a game in progress and entering initials are the classic table's only. A table keeps its five best scores in `scores-<id>.txt`.
