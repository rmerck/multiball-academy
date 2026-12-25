#pragma once

#include <box2d/id.h>

#include <array>
#include <cstddef>
#include <cstdint>
#include <map>
#include <memory>
#include <optional>
#include <span>
#include <string>
#include <string_view>
#include <vector>

#include "core/Input.hpp"
#include "core/pack/TableSpec.hpp"

// A game on a table read from a file. Advanced in fixed steps; the same
// input always gives the same game. No SDL, so it is tested headless.
namespace pinball::pack {

class Archive;
class TableScript;

struct Ball {
  Vec2 position{};  // Table units.
  float angle = 0.0F;
  int level = 0;
  int slot = 0;  // The same ball from one step to the next.
  // Where it is drawn. `position` is where the game has it; during a hand-over
  // the picture may show it elsewhere.
  Vec2 shown{};
  int zLayer = 20;  // Among the table's pictures.
  float z = 0.0F;     // Height: 0 on the deck, 1 the highest, below 0 under it.
  float scale = 1.0F;  // Of its size, its height included.
  float alpha = 1.0F;
  float light = 1.0F;  // Of its own brightness,
  Tone tint{};         // and the colour it takes this far.
  float tintMix = 0.0F;
  int shadowLayer = 18;  // Where its shadow falls.
  float bounce = 1.0F;   // Of its size, as it settles after a drop.
  Vec2 clipAt{};         // Only what lies in this circle shows;
  float clipRadius = 0.0F;  // 0: all of it.
  int rail = -1;       // The element it rides, if it is on a rail,
  bool joined = false;  // past where that runs on into another.
  LauncherPhase launcher = LauncherPhase::Flight;
};

// A burst or a pulse of lamps a hand-over set off. The picture only: not saved.
struct Burst {
  const PathFx* fx = nullptr;
  Vec2 at{};
  std::uint64_t born = 0;  // The step it began.
};
struct Pulse {
  const LampPulse* pulse = nullptr;
  std::uint64_t born = 0;
};

// Where a part is now: how far it has moved and turned (radians) from where
// the table file puts it, about `pivot`.
struct Pose {
  Vec2 offset{};
  Vec2 pivot{};
  float angle = 0.0F;
};

struct Rgb {
  std::uint8_t red = 255;
  std::uint8_t green = 255;
  std::uint8_t blue = 255;
};

// A colour and level a script lays over a lamp's own state, for a chase.
// Only the picture: it is no part of the game and is not saved.
struct LampRun {
  bool on = false;
  bool urgent = false;  // Time is running out.
  float level = 0.0F;
  Rgb colour{};
  Rgb rest{};  // Held instead of the chase with reduce motion.
};

// How a script has a lamp look while it is lit: the rate and shape of its
// blink, and its colour. Only the picture, like LampRun; a script says it
// again each step.
struct LampStyle {
  double hz = 0.0;      // Blinks a second while state 2; 0 is the usual pace.
  bool smooth = false;  // A pulse that swells and fades, not on and off.
  bool coloured = false;
  Rgb colour{};  // Instead of the lamp's own, if coloured.
  float level = 1.0F;  // Of its full light.
};

struct SpriteState {
  bool visible = true;
  int frame = 0;
  Pose pose{};
  // A spring stretched from `top` to `bottom`, table units (both 0: as it
  // is), and the light on it as it tightens.
  float top = 0.0F;
  float bottom = 0.0F;
  float glow = 0.0F;
};

// A number or word a moment can put into a show's text, as {key}. Both views
// must outlive the game: they are names written in the code.
struct LiveValue {
  std::string_view key;
  std::int64_t number = 0;
  std::string_view text;  // Said instead of the number, if not empty.
};
struct LiveValues {
  static constexpr std::size_t kMax = 24;
  std::array<LiveValue, kMax> all{};
  std::size_t count = 0;
  // Adds or replaces; past kMax it is left out.
  void set(const LiveValue& value) noexcept {
    for (std::size_t i = 0; i < count; ++i) {
      if (all[i].key == value.key) {
        all[i] = value;
        return;
      }
    }
    if (count < kMax) {
      all[count++] = value;
    }
  }
  [[nodiscard]] const LiveValue* find(std::string_view key) const noexcept {
    for (std::size_t i = 0; i < count; ++i) {
      if (all[i].key == key) {
        return &all[i];
      }
    }
    return nullptr;
  }
};

// What the rolling ball sounds follow. A speed below zero: no such ball.
struct Rolling {
  float speed = -1.0F;  // The fastest ball loose on the table.
  float x = -1.0F;
  float railSpeed = -1.0F;  // The fastest ball on a rail.
  float railX = -1.0F;
  int rail = -1;  // Its element,
  bool onJoin = false;  // and on the part it runs on into.
};

// Something that happened, for the light shows: an event of the game, or a
// named moment (docs/TABLES.md). The picture only: not saved.
struct Moment {
  std::string name;
  std::uint64_t points = 0;  // What it paid, for a score popup.
  LiveValues values;         // As they were when it was raised.
};

// What a script says the table is up to, for its light (TableSpec's
// presentation). The picture only.
enum class Stage : std::uint8_t { Play, Mode, Wizard };

class PackGame {
 public:
  static constexpr double kStepSeconds = 1.0 / 120.0;

  explicit PackGame(TableSpec spec);
  ~PackGame();
  PackGame(const PackGame&) = delete;
  PackGame& operator=(const PackGame&) = delete;

  [[nodiscard]] const TableSpec& spec() const noexcept { return spec_; }

  void newGame();
  void step(const InputState& input);
  // The system took the finger off the plunger: it goes home and fires nothing.
  void abandonPlunger() noexcept {
    pull_ = 0.0F;
    previous_.plunger = false;
  }

  [[nodiscard]] std::uint64_t score() const noexcept { return score_; }
  [[nodiscard]] int ball() const noexcept { return ball_; }  // 1 based.
  [[nodiscard]] int extraBalls() const noexcept { return extraBalls_; }
  [[nodiscard]] int multiplier() const noexcept { return multiplier_; }
  [[nodiscard]] bool gameOver() const noexcept { return over_; }
  // The last ball is down and its bonus is being counted: the score is final.
  [[nodiscard]] bool countingOut() const noexcept { return overSteps_ > 0; }
  [[nodiscard]] bool tilted() const noexcept { return tilted_; }
  [[nodiscard]] bool ballSaveLit() const noexcept { return saveSteps_ > 0; }
  [[nodiscard]] double ballSaveSecondsLeft() const noexcept {
    return static_cast<double>(saveSteps_) * kStepSeconds;
  }
  // With those still to be served or saved.
  [[nodiscard]] int ballsInPlay() const noexcept {
    return static_cast<int>(ballCount()) + queued_;
  }
  // The script's status readout: see TableScript::status.
  [[nodiscard]] std::string_view status(LiveValues& values) const;
  [[nodiscard]] const std::string& message() const noexcept { return message_; }
  [[nodiscard]] bool ballAwaitingLaunch() const noexcept;
  // 0 to 1. A draw let go of stands until the ball it was for has left, so
  // that a table's rules still know it when they hear of the launch.
  [[nodiscard]] float plungerPull() const noexcept {
    if (pending_speed_ > 0.0F) {
      return pendingPull_;
    }
    return strike_.speed > 0.0F && !strike_.autoBall && striking() ? strike_.from : pull_;
  }
  [[nodiscard]] std::size_t ballCount() const noexcept;
  [[nodiscard]] int ballsQueued() const noexcept { return queued_; }  // Still to serve.
  [[nodiscard]] std::vector<Ball> balls() const;

  [[nodiscard]] bool lampLit(std::size_t lamp) const noexcept;
  [[nodiscard]] int lampState(std::size_t lamp) const noexcept;  // 0 off, 1 on, 2 blink.
  [[nodiscard]] const LampRun& lampRun(std::size_t lamp) const noexcept;
  [[nodiscard]] const LampStyle& lampStyle(std::size_t lamp) const noexcept;
  // One more than the step the lamp was last asked to flash, or 0.
  [[nodiscard]] std::uint64_t lampFlashed(std::size_t lamp) const noexcept;
  [[nodiscard]] std::uint64_t stepCount() const noexcept { return steps_; }
  [[nodiscard]] bool dropDown(std::size_t element) const noexcept;
  [[nodiscard]] Pose elementPose(std::size_t element) const noexcept;
  [[nodiscard]] SpriteState sprite(std::size_t index) const noexcept;

  // Sound names asked for by the latest step, and the music last asked for.
  [[nodiscard]] std::span<const std::string> sounds() const noexcept { return sounds_; }
  [[nodiscard]] const std::string& music() const noexcept { return music_; }
  // Every song's tracks, in the order of the table's sounds and their stems.
  [[nodiscard]] std::span<const TrackSet> tracks() const noexcept { return tracks_; }
  // For each of sounds(): the ball's speed (table units a second) and where
  // across the table; below zero when not known.
  struct CueAt {
    float speed = -1.0F;
    float x = -1.0F;
    float rate = 1.0F;  // Of its own speed, and with it pitch.
    float gain = 1.0F;  // Of the sound's own.
  };
  [[nodiscard]] std::span<const CueAt> cuesAt() const noexcept { return cuesAt_; }
  // What the hand-overs have set off and is still showing.
  [[nodiscard]] std::span<const Burst> bursts() const noexcept { return bursts_; }
  [[nodiscard]] std::span<const Pulse> pulses() const noexcept { return pulses_; }
  // How far down the rod is drawn, table units; below 0 past its rest.
  [[nodiscard]] float plungerDraw() const noexcept;
  // And as a share of its whole travel.
  [[nodiscard]] float plungerShare() const noexcept;
  // How long ago a burst or a pulse began.
  [[nodiscard]] float secondsSince(std::uint64_t born) const noexcept {
    return static_cast<float>(static_cast<double>(steps_ - born) * kStepSeconds);
  }
  // What the rolling ball sounds follow.
  [[nodiscard]] Rolling rolling() const noexcept;

  // A ball met a flipper in the latest step: its speed as it left, table
  // units a second; below zero when none did. For the hand to feel.
  [[nodiscard]] float flipperHit() const noexcept { return flipperHit_; }

  // How far a spinner has turned, radians.
  [[nodiscard]] float spinnerAngle(std::size_t element) const noexcept;
  [[nodiscard]] double seconds() const noexcept {
    return static_cast<double>(steps_) * kStepSeconds;
  }

  // What the design's rules say, by the names of its layout.json "rules" joined
  // with dots, a list's entries by number:
  //   rule("multiballPacing.ferrisPodsForMultiball").number(3)
  //   rule("modeStepPoints.abyss_dive").number()
  // A null value where the table says nothing, so that number(), boolean() and
  // string() give their fallback and items() and members() are empty.
  [[nodiscard]] const Json& rule(std::string_view path) const noexcept;

  // What rules written in code may do. Names that are not on the table do
  // nothing.
  void addScore(std::uint64_t points) { award(points); }
  void setLamp(std::string_view id, int state);  // 0 off, 1 on, 2 blink.
  [[nodiscard]] bool lampOn(std::string_view id) const noexcept;  // On or blinking.
  void runLamp(std::string_view id, const LampRun& run);  // {} ends it.
  void styleLamp(std::string_view id, const LampStyle& style);  // {} ends it.
  void flashLamp(std::string_view id);
  // How far the deck's lights are up, 0 to 1: see TableSpec::backgroundLit.
  void setDeckLight(float level) noexcept { deckLight_ = level; }
  [[nodiscard]] float deckLight() const noexcept { return deckLight_; }
  void setStage(Stage stage) noexcept { stage_ = stage; }
  [[nodiscard]] bool wizard() const noexcept { return stage_ == Stage::Wizard; }
  // The state the table's light answers to.
  [[nodiscard]] LightState lightState() const noexcept;
  // The ball in a place, if there is one: for drawing without allocating.
  [[nodiscard]] std::optional<Ball> ballAt(std::size_t slot) const;
  // How far down it is from its place by bobbing, table units, and its size for
  // its own while it swells.
  [[nodiscard]] float spriteBob(std::size_t sprite) const noexcept;
  [[nodiscard]] float spriteSize(std::size_t sprite) const noexcept;
  [[nodiscard]] float spritePulse(std::size_t sprite) const noexcept;  // And by pulsing.
  // Which of the design's trails the balls draw (Trail::stages); -1: its first.
  void setTrailStage(int stage) noexcept { trailStage_ = stage; }
  [[nodiscard]] int trailStage() const noexcept { return trailStage_; }
  [[nodiscard]] float spriteRpm(std::size_t sprite) const noexcept {  // Now.
    return sprite < looks_.size() ? looks_[sprite].pace : 0.0F;
  }
  // Degrees it has gone round by spinning, from 0 to 360 either way.
  [[nodiscard]] float spriteTurned(std::size_t sprite) const noexcept {
    return sprite < looks_.size() ? looks_[sprite].spin : 0.0F;
  }
  // What the latest step did, in order.
  [[nodiscard]] std::span<const Moment> moments() const noexcept {
    return std::span(moments_).first(momentCount_);
  }
  // A script names a moment for the shows ("jackpot:maw"). No rule hears it.
  void raiseMoment(std::string_view name, std::uint64_t points = 0);
  // For the moments raised from here to the end of this step.
  void setValue(std::string_view key, std::int64_t number) noexcept { values_.set({key, number, {}}); }
  void setWords(std::string_view key, std::string_view text) noexcept { values_.set({key, 0, text}); }
  // The event a script is hearing makes no moment: what it stands for did
  // not happen.
  void muteEvent() noexcept { muted_ = true; }
  [[nodiscard]] bool eventMuted() const noexcept { return muted_; }
  // What the cue at this place in sounds() was made by: the element, and for a
  // script's own sound the moment (an index into moments()) raised just
  // before it, or -1.
  [[nodiscard]] std::string_view soundElement(std::size_t cue) const noexcept {
    return cue < cueElement_.size() ? cueElement_[cue] : std::string_view();
  }
  [[nodiscard]] int soundMoment(std::size_t cue) const noexcept {
    return cue < cueMoment_.size() ? cueMoment_[cue] : -1;
  }
  // Seconds a riser has left before it sinks by itself; 0 if it will not.
  [[nodiscard]] double riserSecondsLeft(std::string_view id) const noexcept;
  void say(std::string text);
  void playSound(std::string_view name);
  void playMusic(std::string_view name) { music_ = name; }
  // Which tracks of a song in tracks are to be heard, by the song's name and
  // the stem's; see docs/TABLES.md, "Songs in tracks". The song need not be
  // the one playing. A new game starts as the table file says.
  void setTrack(std::string_view song, std::string_view stem, bool on, At at = At::Now,
                float fadeSeconds = TrackSet{}.fadeSeconds);
  [[nodiscard]] bool trackOn(std::string_view song, std::string_view stem) const noexcept;
  void saveBall(double seconds);
  // Names the moment "multiball_start:<detail>", or with no detail
  // "multiball_start" when this is what begins a multiball.
  void startMultiball(int ballsInPlay, std::string_view detail = {}, std::uint64_t points = 0);
  [[nodiscard]] bool multiball() const noexcept { return multiball_; }
  [[nodiscard]] int multiplierValue() const noexcept { return multiplier_; }
  void addMultiplier(int by);
  void awardExtraBall();
  void setDown(std::string_view id, bool down);  // Takes a part out of play.
  [[nodiscard]] bool isDown(std::string_view id) const noexcept;
  void setDiverted(std::string_view railId, bool diverted);
  // Throws every ball within `radius` of `at`.
  void kickBalls(Vec2 at, float radius, Vec2 velocity);
  // The speed the table gives the element `id` to kick at, or else `otherwise`.
  [[nodiscard]] float kickSpeed(std::string_view id, float otherwise) const noexcept;
  // Turns a sprite (degrees) or changes how fast it spins (rpm). A turn goes at
  // the game's own even pace or, given its seconds, along a curve.
  struct Turn {
    float seconds = 0.0F;
    Ease ease = Ease::Linear;
  };
  void turnSprite(std::string_view id, float degrees) { turnSprite(id, degrees, Turn{}); }
  void turnSprite(std::string_view id, float degrees, Turn how);
  void spinSprite(std::string_view id, float rpm) { spinSprite(id, rpm, Turn{}); }
  void spinSprite(std::string_view id, float rpm, Turn how);  // Speeding up so.
  // A sprite goes so many table units up and down from its place, so many
  // times a second, for as long as the rules say so.
  void bobSprite(std::string_view id, float units, float hertz);
  // Or larger and smaller, by a share of its size.
  void pulseSprite(std::string_view id, float share, float hertz);
  // Shows it larger for a moment, back to its own size after so many seconds.
  void swellSprite(std::string_view id, float size, float seconds);
  void showFrame(std::string_view id, int frame);  // -1: back to normal.
  void playSprite(std::string_view id);
  // Risers. Raising waits for any ball on the opening to leave.
  void raise(std::string_view id);
  void lower(std::string_view id);
  [[nodiscard]] bool isRaised(std::string_view id) const noexcept;  // Up or on its way.
  [[nodiscard]] float riserHeight(std::size_t element) const noexcept;  // 0 down, 1 up.

  // The game in progress as bytes, and back. load() answers false, leaving a
  // new game, for anything but a whole saved game of this very table.
  [[nodiscard]] std::vector<std::uint8_t> save();
  [[nodiscard]] bool load(std::span<const std::uint8_t> bytes);

  // For a script that owes one more ball after the last has drained (heard
  // as "drain"). deferEnd() keeps the game open with no ball in play;
  // serveLastBall() then launches one, with no ball save, and its drain ends
  // the game as the last did; finishGame() gives up on it instead.
  [[nodiscard]] bool lastBallDrained() const noexcept { return lastBall_; }
  // How long the end of ball bonus takes to count out on the board, or 0 if
  // none was told this step.
  [[nodiscard]] double bonusCountSeconds() const noexcept;
  void deferEnd() noexcept { lastBall_ = false; }
  void serveLastBall();
  void finishGame();

  // For tests: puts a ball somewhere, moving.
  void placeBall(std::size_t slot, Vec2 position, Vec2 velocity, int level = 0);

 private:
  // A hand-over under way that the ride and the hold do not tell by
  // themselves (PackPath.cpp).
  enum class Over : std::uint8_t { None, Deck, Into, Eject, Arrival, Drain, Serve, Auto };
  struct Slot {
    b2BodyId body{};
    b2ShapeId shape{};
    bool active = false;
    int level = 0;
    int hole = -1;             // The hole holding it.
    std::uint32_t held = 0;    // Steps left.
    std::vector<bool> inside;  // Per element: already in this sensor or hole.
    Vec2 was{};                // Speed before the physics step, units a second.
    Vec2 rested{};             // Where the ball was last seen to have moved,
    std::uint32_t still = 0;   // for how many steps it has stayed there,
    int searches = 0;          // and how often it has been shaken loose
    Vec2 trap{};               // from around here.
    int rail = -1;             // The rail carrying it,
    bool diverted = false;     // by which path,
    float along = 0.0F;        // how far along it is,
    float speed = 0.0F;        // and how fast, in table units (negative: back).
    float reached = 0.0F;      // The furthest along it has been on this ride.
    Over over = Over::None;
    int element = -1;          // The one `over` is of.
    std::uint32_t age = 0;     // Steps since it began,
    std::uint32_t total = 0;   // of so many,
    std::uint32_t delay = 0;   // the first of them waiting in the trough.
    Vec2 from{};               // Where a drain or a capture began,
    Vec2 flight{};             // and the ball's speed then, units a second.
    bool ramped = false;       // It came into this hole by a ramp's hand-over.
    bool deck = false;         // It came into this hole over the deck.
    float lead = 0.0F;         // How far along a way into a hole it began.
    float pace = 0.0F;         // And how fast it came to it.
    bool subway = false;       // Let out of a hole, on its way to another.
    bool saved = false;        // A draining ball the ball save has.
    int back = -1;             // The rail it is rolling back out of.
  };
  enum class Lift : std::uint8_t { Down, Waiting, Rising, Up, Lowering };
  struct Part {
    Lift lift = Lift::Down;
    float height = 0.0F;         // Riser: 0 down, 1 up,
    std::uint32_t stays = 0;     // and steps left up.
    b2BodyId body{};
    bool down = false;           // Drop.
    float angle = 0.0F;          // Flipper.
    std::uint32_t cooldown = 0;  // Bumper, kicker, target.
    std::uint64_t struck = 0;    // One more than the step it was last hit.
    std::uint64_t lastOut = 0;   // Hole: the step it last let a ball out.
    bool diverted = false;       // Rail.
    float spin = 0.0F;           // Spinner: radians turned,
    float spinSpeed = 0.0F;      // and radians a second.
    int turns = 0;               // Whole turns already reported,
    int climb = 0;               // and those since it last stood still.
    b2ShapeId shape{};           // Captive.
  };
  struct Look {  // What the rules have told a sprite to do.
    float angle = 0.0F;
    float target = 0.0F;
    float spin = 0.0F;  // Degrees turned by spinning.
    float rpm = 0.0F;
    int frame = -1;
    // What follows is not saved: a game taken up again finds every sprite where
    // it was going. A turn along a curve: from where, its steps, and the last
    // of them.
    float from = 0.0F;
    std::uint32_t turnSteps = 0;
    std::uint32_t turned = 0;
    Ease ease = Ease::Linear;
    // The same for how fast it spins: now, and from what.
    float pace = 0.0F;
    float paceFrom = 0.0F;
    std::uint32_t paceSteps = 0;
    std::uint32_t paced = 0;
    Ease paceEase = Ease::Linear;
    float bob = 0.0F;
    float bobHertz = 0.0F;
    float pulse = 0.0F;
    float pulseHertz = 0.0F;
    float size = 1.0F;
    std::uint64_t swellAt = 0;  // One more than the step it began.
    std::uint32_t swellSteps = 0;
  };

  [[nodiscard]] float metres(float units) const noexcept { return units / unitsPerMetre_; }
  void build();
  void archive(Archive& a);
  void serve(std::size_t slot);
  void drain(std::size_t slot, bool saved);
  void launch(float speed);
  void release(float speed, float pull, bool automatic);
  void driveStrike();
  [[nodiscard]] bool onPlunger(const Slot& ball) const noexcept;
  [[nodiscard]] bool striking() const noexcept;  // And not yet struck.
  void fireAuto(std::size_t slot);
  // The last ball's end: its count first, if it has one, then "game_over".
  void endGame();
  void countOut(const InputState& input);
  void turnLooks();
  [[nodiscard]] float swing(float hertz) const noexcept;
  void driveParts(const InputState& input);
  void driveBalls();
  void readContacts();
  void fire(const std::string& event);
  void run(const Action& action);
  void cue(std::string_view name, float speed = -1.0F, float x = -1.0F);
  // "kind:element" when the table has a sound named for that element.
  void cue(std::string_view kind, std::string_view element, float speed = -1.0F,
           float rate = 1.0F);
  // A riser's sound "<id>:<what>" if the table has it, felt as `kind`.
  void cueRiser(std::string_view kind, const std::string& id, std::string_view what,
                float speed = -1.0F);
  [[nodiscard]] bool hasSound(std::string_view name) const noexcept;
  void setBallDown(std::size_t element, bool down);
  void driveRails();
  // Two balls on one rail knock each other on, as they do on the deck.
  void partRailBalls();
  // PackPath.cpp.
  struct HoldPlan {
    std::uint32_t total = 0;
    std::uint32_t capture = 0;
    std::uint32_t eject = 0;  // Made while the ball is held.
    bool after = false;       // Else it lies over the ball once out.
    bool arrival = false;     // It came by the subway.
  };
  [[nodiscard]] static bool blocked(const Slot& ball) noexcept;
  [[nodiscard]] static float pastMouth(const Element& rail, Vec2 at) noexcept;
  [[nodiscard]] const Handover* overOf(const Slot& ball) const noexcept;
  [[nodiscard]] HoldPlan holdPlan(const Slot& ball) const noexcept;
  [[nodiscard]] bool mustWait(std::size_t hole) const noexcept;
  [[nodiscard]] bool laneClear() const noexcept;
  [[nodiscard]] std::uint32_t drainSteps(Vec2 from, Vec2 flight) const noexcept;
  void pathCue(std::string_view name, float gain, float x);
  void burst(const PathFx& fx, Vec2 at);
  void pathEvents(const std::vector<PathEvent>& events, float from, float to, Vec2 at);
  void startOver(Slot& ball, Over over, int element, std::uint32_t total);
  void overDeck(Slot& ball, std::size_t rail, float speed);
  void overInto(Slot& ball, std::size_t rail);
  void holdEvents(Slot& ball, std::uint32_t done);
  void released(Slot& ball, std::size_t hole, bool arrival, bool seen);
  [[nodiscard]] const Handover& captureOf(const Slot& ball) const noexcept;
  void serveInto(std::size_t slot, bool drained, bool automatic);
  void arrived(std::size_t slot);
  void driveOvers();
  void rollingBack(Slot& ball);
  void view(const Slot& ball, Ball& out) const;
  void viewOnRail(const Slot& ball, Ball& out) const noexcept;
  void viewInHole(const Slot& ball, Ball& out) const;
  void viewOnPlunger(const Slot& ball, Ball& out) const noexcept;
  [[nodiscard]] LauncherPhase launcherPhase(const Slot& ball) const noexcept;
  void viewOver(const Slot& ball, Ball& out) const;
  void rolledBack(std::size_t rail, float part);
  void holdBall(std::size_t slot, std::size_t hole, float arrived, bool fromRamp = false);
  void wellPlay(ServeWell::Moment moment) noexcept;
  void endBall(std::size_t slot);
  void takeBack();
  [[nodiscard]] bool inLane(const Slot& ball) const noexcept;
  void driveRisers();
  [[nodiscard]] bool ballOver(const Element& riser) const noexcept;
  // Whether a ball in a hole or on a rail is going to come out on it.
  [[nodiscard]] bool ballDueOn(const Element& riser) const noexcept;
  [[nodiscard]] bool covers(const Element& riser, Vec2 at) const noexcept;
  void driveCaptives();
  void searchForStuckBalls(const InputState& input);
  void runScript(const std::string& event);
  void award(std::uint64_t points);

  TableSpec spec_;
  float unitsPerMetre_ = 100.0F;
  b2WorldId world_{};
  std::array<Slot, kMaxBalls> slots_{};
  std::vector<Part> parts_;            // One per element.
  std::vector<Look> looks_;            // One per sprite.
  int trailStage_ = -1;                // The script's, every step.
  std::unique_ptr<TableScript> script_;
  b2BodyId anchor_{};  // What captive targets slide against.
  std::vector<std::int8_t> lamps_;     // 0 off, 1 on, 2 blink.
  std::vector<LampRun> runs_;          // Per lamp,
  std::vector<LampStyle> styles_;      // per lamp,
  float deckLight_ = 0.0F;
  Stage stage_ = Stage::Play;
  std::vector<Moment> moments_;  // The first momentCount_ are this step's.
  std::size_t momentCount_ = 0;
  LiveValues values_;
  bool muted_ = false;
  std::size_t scriptFrom_ = 0;  // The first moment of what the script hears now.
  std::vector<std::string_view> cueElement_;  // Both beside sounds_.
  std::vector<int> cueMoment_;
  std::vector<std::uint64_t> flashed_;  // and when it was last to flash.
  std::vector<std::uint64_t> played_;  // Per sprite: one more than the step Play started it.
  std::map<std::string, std::int64_t> counts_;
  std::vector<std::string> sounds_;
  float flipperHit_ = -1.0F;
  std::vector<CueAt> cuesAt_;
  std::vector<Burst> bursts_;
  std::vector<Pulse> pulses_;
  float pending_speed_ = 0.0F;  // A launch waiting for the ball to arrive,
  float pendingPull_ = 0.0F;    // and how far the rod was drawn for it.
  // No ball of this turn has left the shooter lane yet. Not saved: taken as
  // so on taking a game up, and put right at the first step.
  bool unplayed_ = true;
  std::uint8_t wellList_ = 0;  // ServeWell::Moment, and the step it came.
  std::uint64_t wellSince_ = 0;
  // The rod let go, on a table with PlungerWays.
  struct Strike {
    bool on = false;
    bool autoBall = false;   // The game's own.
    std::uint32_t age = 0;
    std::uint32_t tap = 0;   // Steps drawing a tap out,
    std::uint32_t blow = 0;  // then striking,
    std::uint32_t back = 0;  // then settling.
    float from = 0.0F;       // The draw let go at,
    float pulled = 0.0F;     // and struck from.
    float speed = 0.0F;      // The launch's, metres a second.
  };
  Strike strike_;
  std::vector<std::string> pending_;  // Events waiting to be run.
  std::string music_;
  std::vector<TrackSet> tracks_;
  // Where that stem is in tracks_, or its size.
  [[nodiscard]] std::size_t track(std::string_view song, std::string_view stem) const noexcept;
  std::string message_;
  InputState previous_;
  std::uint64_t steps_ = 0;
  std::uint64_t score_ = 0;
  std::uint32_t saveSteps_ = 0;
  std::uint32_t overSteps_ = 0;  // Left of the last ball's count.
  int drainedBall_ = 0;          // The ball this step drained, or 0.
  bool lastBall_ = false;        // And it was the last.
  std::uint32_t messageSteps_ = 0;
  float pull_ = 0.0F;
  int ball_ = 1;
  int extraBalls_ = 0;
  int multiplier_ = 1;
  int queued_ = 0;  // Multiball balls still to serve.
  std::uint32_t serveWait_ = 0;
  int warnings_ = 0;
  bool multiball_ = false;
  bool tilted_ = false;
  bool over_ = false;
};

}  // namespace pinball::pack
