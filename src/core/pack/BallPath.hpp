#pragma once

#include <array>
#include <string>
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
};

inline constexpr float kBelowDeck = 0.45F;  // The design's deepest height.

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

class Json;
struct Element;
struct TableSpec;
struct Reader;

// Reads what the table file says of the ball's path, once the rest is read.
void readBallPath(const Json& doc, TableSpec& spec, std::string& error);

}  // namespace pinball::pack
