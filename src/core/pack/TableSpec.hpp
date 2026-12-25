#pragma once

#include <cstddef>
#include <cstdint>
#include <optional>
#include <string>
#include <string_view>
#include <utility>
#include <vector>

#include "core/Vec2.hpp"
#include "core/pack/BallPath.hpp"
#include "core/pack/ClipMixer.hpp"
#include "core/pack/Json.hpp"
#include "core/pack/ShowSpec.hpp"

// A table read from a file: its own size, ball, geometry, art, lamps,
// moving pieces, sounds and rules. docs/TABLES.md is the file format. The
// classic table (core/TableLayout.hpp) is not one of these and is untouched
// by them.
namespace pinball::pack {

inline constexpr std::size_t kMaxElements = 512;
inline constexpr std::size_t kMaxBalls = 8;

struct Motion {
  // Spin: turns about pivot at speed degrees a second. Swing: from..to
  // degrees about pivot, out and back once a period. Slide: from its place
  // to its place plus offset and back once a period.
  enum class Type : std::uint8_t { None, Spin, Swing, Slide };
  Type type = Type::None;
  Vec2 pivot{};
  float speed = 0.0F;
  float from = 0.0F;
  float to = 0.0F;
  Vec2 offset{};
  float period = 1.0F;
};

struct Element {
  enum class Kind : std::uint8_t {
    Wall,    // Points joined by segments.
    Post,    // A solid circle.
    Bumper,  // A circle that throws the ball off.
    Kicker,  // A segment that throws the ball off (slingshot).
    Target,  // A segment that scores when hit.
    Drop,    // A target that goes down when hit, until it is reset.
    Sensor,  // A circle the ball rolls over.
    Hole,    // A circle that takes the ball, holds it, and lets it out.
    Flipper,
    Drain,  // A rectangle that ends the ball.
    Rail,     // A ramp or wire: takes a ball at its start and carries it along.
    Spinner,  // A plate on an axle that a passing ball sets turning.
    OneWay,   // A wall the ball passes through in one direction.
    Captive,  // A target that slides between two points when struck.
    Riser,    // An obstacle stored under the table that rises into play.
  };
  Kind kind = Kind::Wall;
  std::string id;
  std::vector<Vec2> points;  // Wall, Kicker, Target, Drop.
  bool closed = false;       // Wall.
  Vec2 center{};             // Post, Bumper, Sensor, Hole; Flipper: pivot.
  float radius = 0.0F;       // Circles; half the thickness of walls and segments.
  Vec2 size{};               // Drain (center, size).
  float restitution = 0.4F;
  float kick = 0.0F;           // Bumper, Kicker, Riser: speed given, table units a second.
  int level = 0;               // 0 the playfield, 1 overhead.
  std::optional<int> toLevel;  // Sensor, Hole: moves the ball to this level.
  float holdSeconds = 1.0F;    // Hole.
  Vec2 exit{};                 // Hole: where the ball comes out,
  Vec2 exitVelocity{};         // and how fast.
  bool rightSide = false;      // Flipper: which button.
  float length = 0.0F;         // Flipper.
  float tipRadius = 0.0F;      // Flipper.
  float restDeg = 0.0F;        // Flipper, degrees, y down.
  float activeDeg = 0.0F;
  Motion motion;  // Wall, Post, Bumper, Target: a moving part.
  bool startsDown = false;  // Out of play until the rules raise it.
  Vec2 pass{};              // OneWay: the direction a ball may pass in.
  // Rail. The path is `points`; `altPoints`, if given, is taken instead while
  // the rules have the rail diverted. A ball slows by `climb` (units a second
  // squared) for the first `crest` units of the path and rolls back out if it
  // stops; past the crest it gathers speed again up to `maxSpeed`.
  std::vector<Vec2> altPoints;
  std::string into;  // The hole that takes the ball at the far end, if any.
  // Rail. A second part the path runs on into, a ramp's wire: its name, and
  // how far along `points` it begins. Passing there is "rail:<id>", the far
  // end "rail:<join>".
  std::string join;
  float joinAt = 0.0F;
  float minSpeed = 0.0F;  // Slower balls are not taken.
  float crest = 0.0F;
  float climb = 0.0F;
  float maxSpeed = 0.0F;
  // Flipper. Radians a second up, from the weakest press to the strongest,
  // along strength^exponent, and back down; 0: the engine's own.
  float upSpeedMin = 0.0F;
  float upSpeedMax = 0.0F;
  float upSpeedExponent = 0.85F;
  float returnSpeed = 0.0F;
  // Post: it throws the ball off no slower than this.
  float minRebound = 0.0F;
  // Riser, on its way down: solid while higher than this (1: not at all) and,
  // if not negative, showing its closed hatch from this height on.
  float solidUntil = 1.0F;
  float hatchClose = -1.0F;
  // Riser. Solid is the closed outline `points`, or the circle of `radius` at
  // `center`. It waits to rise until no ball is over `opening` (the same
  // outline if none is given), takes `riseSeconds`, and sinks again after
  // `holdSeconds` (0: when the rules say), not counting time in multiball. Up,
  // it throws the ball off like a bumper if it has a `kick`.
  std::vector<Vec2> opening;
  float riseSeconds = 0.6F;
  Vec2 rise{};  // Where its picture travels from down to up.
  // Rail. The zLayer of its bed and of a ball riding it, and the same for the
  // part it runs on into; below 0: not said (docs/TABLES.md, "Draw order").
  int zLayer = -1;
  int ballZLayer = -1;
  int joinZLayer = -1;
  int joinBallZLayer = -1;
  // Rail. The height at each of `points`, 1 the highest, or none.
  std::vector<float> pathZ;
  // Rail. The ramp's own height at the point it shares with its wire; pathZ
  // has the wire's there.
  std::optional<float> joinZ;
  std::vector<Covered> covered;
  // Rail. The hand-over where it runs on (over the way from joinAt to joinTo),
  // the one at its far end, and how a ball comes back out of its mouth.
  Handover joinOver;
  float joinTo = 0.0F;
  Handover endOver;
  Rollback rollback;
  HoleHandling handling;  // Hole.
};

// One picture of a sprite made of several, drawn at its own zLayer: a ramp's
// bed and its hood, a tower and the dome that hangs over.
struct SpriteLayer {
  std::string image;  // Laid out as the sprite's own picture is.
  int zLayer = 0;
  float opacity = 1.0F;
  bool additive = false;
};

struct Sprite {
  enum class Follow : std::uint8_t { None, Element, Plunger };
  std::string id;
  std::string image;  // A sheet of columns x rows frames.
  int columns = 1;
  int rows = 1;
  int frames = 1;
  float fps = 12.0F;
  bool loop = true;  // Without a trigger, or once started if true.
  float x = 0.0F;    // Where the sprite's top left is drawn, table units.
  float y = 0.0F;
  float w = 0.0F;
  float h = 0.0F;
  Vec2 pivot{};   // Table units: what turning turns about.
  int layer = 0;  // 0 under the balls, 1 over the playfield balls.
  Motion motion;  // Its own motion, if it follows nothing.
  Follow follow = Follow::None;
  int element = -1;  // Follow::Element.
  bool hiddenUntilPlayed = false;
  float angle = 0.0F;  // Degrees, turned about the pivot, before any motion.
  int frame = 0;       // The frame shown when nothing else says otherwise.
  // Frames for what the followed element is doing; -1: no change.
  int hitFrame = -1;      // For hitSeconds after the element is hit.
  int downFrame = -1;     // While the element is down (otherwise it is hidden).
  int pressedFrame = -1;  // While a flipper's button is held.
  float hitSeconds = 0.12F;
  int lamp = -1;      // While this lamp is lit,
  int litFrame = -1;  // show this frame.
  int order = 0;      // Index among the lamps and sprites of a layer.
  int zLayer = -1;    // Where it is drawn among all; below 0: not said.
  std::vector<SpriteLayer> layers;  // In place of `image`, if any.
};

struct Lamp {
  std::string id;
  std::string image;
  float x = 0.0F;
  float y = 0.0F;
  float w = 0.0F;
  float h = 0.0F;
  int layer = 0;
  int columns = 1;  // The picture may be a sheet of cells; this lamp is one,
  int rows = 1;     // numbered along the rows.
  int frame = 0;
  float angle = 0.0F;  // Degrees about the lamp's middle.
  std::uint8_t red = 255;
  std::uint8_t green = 255;
  std::uint8_t blue = 255;
  float offAlpha = 0.0F;  // How much of it shows while unlit.
  float offShade = 1.0F;  // How bright its colour is while unlit.
  float glow = 0.0F;      // How much of it is added again, as light, when lit.
};

struct Action {
  enum class Type : std::uint8_t {
    Score,       // value points.
    Lamp,        // target: lamp; value 0 off, 1 on, 2 blink.
    Count,       // target: counter; adds value.
    ResetCount,  // target: counter.
    Multiball,   // value balls in play.
    BallSave,    // value seconds.
    Multiplier,  // value added to the scoring multiplier.
    ExtraBall,
    ResetDrops,  // target: element id prefix.
    Play,        // target: sprite.
    Sound,       // target: sound name.
    Music,       // target: music name.
    Message,     // target: the text.
    Raise,       // target: riser.
    Lower,       // target: riser.
  };
  Type type = Type::Score;
  std::string target;
  std::int64_t value = 0;
};

struct Condition {
  enum class Type : std::uint8_t { LampOn, LampOff, CountAtLeast, Multiball, NoMultiball };
  Type type = Type::LampOn;
  std::string target;
  std::int64_t value = 0;
};

// When `event` happens and every condition holds, do the actions in order.
// Events: start, ball, drain, multiballEnd, hit:<element id> (bumpers,
// kickers, targets, drops, posts, walls with an id), enter:<id> (sensors and
// holes), down:<prefix> (every drop whose id starts so is down),
// lit:<prefix> (every lamp whose id starts so is on), up:<riser> and
// sunk:<riser> (it has finished moving), score:<n> (the score has reached n).
struct Rule {
  std::string event;
  std::vector<Condition> when;
  std::vector<Action> actions;
};

// A value that follows the ball's speed: `from` standing still, `to` at full
// speed (the plunger's, or on a rail that rail's limit), in proportion between.
struct SpeedCurve {
  float from = 1.0F;
  float to = 1.0F;
  bool set = false;

  [[nodiscard]] float at(float part) const noexcept {
    return from + (to - from) * (part < 0.0F ? 0.0F : part > 1.0F ? 1.0F : part);
  }
};

// The takes for a strike of this speed or faster, table units a second.
struct SoundBand {
  float atLeast = 0.0F;
  float gain = 1.0F;
  std::vector<std::string> takes;
  // Of a sound banded by press strength: from the band's start to its end.
  // Unset: the sound's own gain, at its own rate.
  SpeedCurve gainRange{};
  SpeedCurve pitchRange{};
};

// A second sound that goes with an effect.
struct SoundLayer {
  float delaySeconds = 0.0F;
  float gain = 1.0F;
  std::vector<std::string> takes;
};

// What the table says of its sound as a whole (table.json "mix").
struct SoundMix {
  float sfxGain = 1.0F;
  float musicGain = 1.0F;
  float voiceGain = 1.0F;
  float loopGain = 1.0F;
  float crossfadeSeconds = ClipMixer::kCrossfadeSeconds;
  float pauseFadeSeconds = ClipMixer::kPauseFadeSeconds;
  int maxVoices = static_cast<int>(ClipMixer::kVoices);
  int maxCallouts = 1;
  Duck calloutDuck{};  // For a spoken line that names none of its own.
  // Which gives way when every voice is taken: the lower of these first.
  int calloutRank = 0;
  int effectRank = 0;
};

// One loop of a song made of several (docs/TABLES.md, "Songs in tracks").
struct Stem {
  std::string name;
  std::string file;
  float gain = 1.0F;
  bool on = true;  // Heard until a script says otherwise.
};

struct SoundFile {
  std::string name;  // What Action::Sound and the built-in events call it.
  std::string file;
  float gain = 1.0F;
  bool music = false;
  std::uint32_t loopStart = 0;  // Frames, music only.
  std::uint32_t loopEnd = 0;    // 0: the end of the file.
  // Music in tracks, in place of one file: none, or up to ClipMixer::kTracks.
  std::vector<Stem> stems{};
  std::size_t firstStem = 0;  // Where they stand among all the table's.
  float bpm = 0.0F;           // Of music in tracks; 0: no beat.
  int beatsPerBar = 4;
  // All optional; see docs/TABLES.md. `takes` holds `file` if none is named.
  std::vector<std::string> takes{};
  std::vector<SoundBand> bands{};
  std::vector<SoundLayer> layers{};
  SpeedCurve gainByStrength{};
  SpeedCurve gainBySpeed{};  // Loops.
  SpeedCurve pitchBySpeed{};
  // "strengthInput": "pressStrength01": the bands' "from" is how hard the
  // flipper was pressed, 0 to 1, and not the ball's speed.
  bool byPress = false;
  float pitchJitter = 0.0F;
  float pan = 0.0F;
  bool panByElement = false;
  bool loop = false;     // Held while a ball rolls, not played once.
  bool callout = false;  // A spoken line.
  float cooldownSeconds = 0.0F;
  int priority = 0;
  Duck duck{};
};

struct TableSpec {
  std::string id;
  std::string title;
  std::size_t stemCount = 0;  // Of all the songs in tracks together.
  float width = 0.0F;
  float height = 0.0F;
  float ballRadius = 0.0F;
  int balls = 3;
  float ballSaveSeconds = 0.0F;
  float tiltDecaySeconds = 5.0F;  // A nudge's warning is forgotten after this.

  Vec2 ballStart{};
  float plungerTravel = 40.0F;
  float plungerMaxSpeed = 1250.0F;  // Table units a second at full draw.
  // At the lightest tap, the speed growing with the draw from there.
  float plungerMinSpeed = 937.5F;
  Vec2 launchDirection{0.0F, -1.0F};

  std::string background;  // Image files, relative to the table's folder.
  std::string overlay;     // Drawn over the balls of level 0; may be empty.
  // The background with its lights on, blended over it as far as
  // PackGame::deckLight says; may be empty.
  std::string backgroundLit;
  // Where that light falls, as grey; may be empty. See platform/DeckLight.hpp.
  std::string giMask;
  std::string ballImage;
  float ballImageSize = 0.0F;  // Drawn this wide: the picture may have a margin.
  // The name of rules written in code (core/pack/TableScript.hpp), used with
  // or instead of `rules`.
  std::string script;

  // The table numbers its pictures or its balls, and is drawn in that order.
  bool layered = false;
  BallVisuals visuals;
  Handover drainOver;
  BallServe serve;
  PlungerWays plunger;
  // A hand-over under way is part of a saved game.
  bool pathState = false;

  std::vector<Element> elements;
  std::vector<Sprite> sprites;
  std::vector<Lamp> lamps;
  std::vector<Rule> rules;
  // The design's "rules", as its layout has them, for the script to ask
  // (PackGame::rule). The engine reads nothing of it.
  Json designRules;
  std::vector<SoundFile> sounds;
  SoundMix mix{};

  // What the light shows are made of (core/pack/ShowSpec.hpp). The picture
  // only: no part of the game, and no part of a saved game.
  std::vector<std::pair<std::string, Tone>> colours;  // The table's "colors".
  std::vector<Sheet> sheets;
  std::vector<Show> shows;
  std::vector<Message> messages;
  Presentation presentation;
  Transitions transitions;
  // What was read but cannot be played, for the log.
  std::vector<std::string> warnings;

  [[nodiscard]] int findElement(std::string_view elementId) const noexcept;
  // The element an event "<prefix><name>" is of: its id, or for "rail:" also
  // the part a rail runs on into.
  [[nodiscard]] int findSource(std::string_view event, std::string_view prefix) const noexcept;
  [[nodiscard]] int findLamp(std::string_view lampId) const noexcept;
  [[nodiscard]] int findSprite(std::string_view spriteId) const noexcept;
  // A colour by its name in the table's "colors", or null.
  [[nodiscard]] const Tone* findColour(std::string_view name) const noexcept;
};

// Reads a table file. On failure returns nothing and says why in error.
[[nodiscard]] std::optional<TableSpec> loadTable(std::string_view json, std::string& error);

// The folder-relative names of every file the table draws or plays.
[[nodiscard]] std::vector<std::string> tableFiles(const TableSpec& spec);

}  // namespace pinball::pack
