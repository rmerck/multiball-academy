#pragma once

#include <array>
#include <cstdint>
#include <optional>
#include <string>
#include <string_view>
#include <vector>

#include "core/Vec2.hpp"
#include "core/pack/ShowSpec.hpp"

// What a table may say of the ball's way about it (docs/TABLES.md, "The ball's
// path"): its height, how it is handed from one thing to the next, and the
// plunger. All of it is optional.
namespace pinball::pack {

// presentation.ballVisuals: how height shows.
struct BallVisuals {
  bool present = false;
  float contrastRim = 0.0F;  // A dark edge round the ball, table units.
  Vec2 shadowOffset{};
  float shadowAlpha = 0.0F;
  float shadowBlur = 0.0F;
  float elevatedScale = 1.0F;  // At height 1.
  Vec2 elevatedShadowOffset{};
  float elevatedShadowAlpha = 0.0F;
  float elevatedShadowBlur = 0.0F;
  float elevatedHighlightLift = 0.0F;
  float belowDeckMinScale = 1.0F;  // At height -0.45 and lower.
  float belowDeckShadowAlpha = 0.0F;
  // A shadow lies at least this many places behind its ball (negative); 0: it
  // keeps to the surface's place, and fades below the deck with the ball's size.
  int shadowZLayerOffset = 0;
};

inline constexpr float kBelowDeck = 0.45F;  // The design's deepest height.
// Plan 2.2 and 4: a shadow is at its below-deck strength this far down, and a
// ball no higher than this came to a hole over the deck.
inline constexpr float kShadowGone = 0.04F;
inline constexpr float kDeckHeight = 0.20F;

struct BallShadow {
  Vec2 offset{};
  float alpha = 0.0F;
  float blur = 0.0F;
};

// The ball's size at height z, as a share of its size on the deck.
[[nodiscard]] float sizeAt(const BallVisuals& v, float z) noexcept;
[[nodiscard]] BallShadow shadowAt(const BallVisuals& v, float z) noexcept;
[[nodiscard]] float highlightAt(const BallVisuals& v, float z) noexcept;

// A stretch of a rail under a cover that colours the ball.
struct Covered {
  int from = 0;  // Points of the path.
  int to = 0;
  Tone tint{};
  float mix = 0.0F;
  float brightness = 1.0F;
};

struct CurveKey {
  float t = 0.0F;
  float v = 0.0F;
};

struct TintKey {
  float t = 0.0F;
  Tone colour{};
  float mix = 0.0F;
};

// A burst from one of the table's sheets.
struct PathFx {
  int sheet = -1;
  std::vector<int> frames;
  Tone colour{};
  std::optional<Vec2> at;  // Else where the ball is.
  float scaleStart = 1.0F;
  float scaleEnd = 1.0F;
  float alphaStart = 1.0F;
  float alphaEnd = 0.0F;
  float seconds = 0.2F;
  bool additive = false;
  int zLayer = 90;
};

struct LampPulse {
  std::vector<int> lamps;
  Tone colour{};
  float peak = 1.0F;
  float seconds = 0.2F;
};

struct PathEvent {
  float t = 0.0F;  // Of the way through.
  std::string sound;
  float gain = 1.0F;
  std::optional<PathFx> fx;
  std::optional<LampPulse> lamps;
};

// One timed hand-over (the design's TransitionSpec). What it does not say
// stays as it was.
struct Handover {
  bool present = false;
  float seconds = 0.0F;
  bool preserveSpeed = false;  // The ball's own speed sets the time.
  float minSpeed = 0.0F;
  float maxSpeed = 100000.0F;
  float maxDrop = 0.0F;  // Furthest a ball goes on under its own speed; 0: any.
  Ease ease = Ease::Linear;
  bool continues = false;  // The ball keeps its own speed and direction,
  float drift = 1.0F;      // this much of it.
  bool blend = false;      // It comes to rest at `target` from the speed it had.
  std::optional<Vec2> start;  // A way out begins here, not in the hole's middle.
  std::vector<Vec2> way;
  std::optional<Vec2> target;  // Where a capture with no way ends.
  std::vector<CurveKey> z;
  std::vector<CurveKey> zLayer;  // Stepped.
  std::vector<CurveKey> scale;
  std::vector<CurveKey> alpha;
  std::vector<TintKey> tint;
  Vec2 clipCenter{};
  float clipRadius = 0.0F;  // 0: none.
  float clipUntil = 1.0F;
  float settleSeconds = 0.0F;  // A bounce after it.
  float settleScale = 1.0F;
  std::vector<PathEvent> events;
  // A way down the slope (the drain's): gravity bends the ball's own flight,
  // and it is over once the ball is past `finishY`, at the latest after
  // `maxSeconds`.
  float gravity = 0.0F;  // Table units a second each second; 0: none.
  float finishY = 0.0F;  // 0: it takes `seconds`.
  float maxSeconds = 0.0F;
};

// A ball that rolls back out of a ramp's mouth.
struct Rollback {
  bool present = false;
  float clear = 0.0F;      // Keeps the ramp's zLayer this far past the mouth.
  float dropStart = 0.0F;  // Its height begins to fall here.
  float startZ = 0.0F;
  float endZ = 0.0F;
  int deckZLayer = 20;
  std::string landingSound;
};

struct HoleHandling {
  bool present = false;
  Handover capture;
  Handover eject;
  // For a ball that rolled in over the deck, where that differs from one off a
  // ramp above.
  Handover deckCapture;
  float deckUnderSeconds = 0.0F;
  bool hidden = true;  // Out of sight while it is held.
  std::vector<PathEvent> undergroundEvents;
  std::string travelSound;
  float underSeconds = 0.0F;  // What the events' times are of; 0: the hold.
  std::optional<PathFx> underFx;  // A sign at the far end,
  float underFxAt = 0.0F;         // this far through.
  // For a ball that comes by the subway from another hole.
  bool arrival = false;
  Handover arrivalEject;
  std::vector<PathEvent> arrivalEvents;
  float arrivalSeconds = 0.0F;  // The wait before the lift.
  std::optional<PathFx> destinationFx;
  bool dedupeWithRamp = false;  // The ramp's hand-over was the capture.
};

// The hatch the served ball comes up through: a list of frames for each of
// three moments, each holding its last until the next moment.
struct ServeWell {
  enum Moment : std::uint8_t { None, ServeStart, OnRod, Launch };
  struct Key {
    float seconds = 0.0F;
    int frame = 0;
  };
  int sprite = -1;  // -1: the table has none.
  int rest = 0;     // Its frame when no list says otherwise.
  std::array<std::vector<Key>, 3> lists;
  [[nodiscard]] int frameAt(Moment moment, double since) const noexcept;
};

struct BallServe {
  bool present = false;
  ServeWell well;
  float delaySeconds = 0.0F;  // After a drain.
  Handover roll;
  bool autoLaunch = false;  // A ball the game launches by itself:
  float autoServeSeconds = 0.0F;
  float autoPullSeconds = 0.0F;
  float autoPullFrac = 0.0F;
  std::string autoSound;
  Ease autoPullEase = Ease::Linear;
};

// The design's plunger.ballHandling: the ball on the rod, the spring under
// it, and a strike before the ball leaves.
struct PlungerWays {
  bool present = false;
  Vec2 restCenter{};        // Where the ball is seen at rest.
  float maxFollow = 0.0F;   // Furthest it rides down with the rod; 0: all the way.
  float springBottom = 0.0F;
  float springTop = 0.0F;   // At rest.
  float springLeast = 0.0F;
  Tone glow{};
  float glowFrom = 0.0F;    // Of the draw.
  float glowAlpha = 0.0F;   // At full draw; 0: none.
  float glowCalm = 0.4F;    // Of that, with reduced motion.
  std::vector<float> ticks;
  std::string tickSound;
  float tickGain = 1.0F;
  float tickPitch = 1.0F;
  float tickStep = 0.0F;
  float tapFrac = 0.0F;     // A shorter pull than this is drawn out to it,
  float tapSeconds = 0.0F;  // in this long,
  Ease tapEase = Ease::Linear;
  bool matchSpeed = false;  // The strike reaches the ball's speed.
  float slope = 1.5707963F;
  float minSeconds = 0.0F;
  float maxSeconds = 1.0F;
  float seconds = 0.0F;     // Else, or with no speed, this long.
  Ease ease = Ease::Linear;
  std::string impactSound;
  std::optional<PathFx> impactFx;
  float reboundSeconds = 0.0F;
  float overshoot = 0.0F;
  float cycles = 0.0F;
  float calmOvershoot = 0.0F;
};

// A curve's value at t, between its keys; `otherwise` with no curve.
[[nodiscard]] float curveAt(const std::vector<CurveKey>& keys, float t, float otherwise) noexcept;
// The value of the last key passed, for numbers that step.
[[nodiscard]] float stepAt(const std::vector<CurveKey>& keys, float t, float otherwise) noexcept;
[[nodiscard]] float wayLength(const std::vector<Vec2>& way) noexcept;
[[nodiscard]] Vec2 wayPoint(const std::vector<Vec2>& way, float distance) noexcept;
// How long it takes a ball of this speed over a way of this length.
[[nodiscard]] float secondsFor(const Handover& h, float speed, float length) noexcept;

class Json;
struct Element;
struct TableSpec;
struct Reader;

// Reads what the table file says of the ball's path, once the rest is read.
void readBallPath(const Json& doc, TableSpec& spec, std::string& error);

}  // namespace pinball::pack
