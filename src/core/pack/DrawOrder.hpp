#pragma once

#include <optional>
#include <span>
#include <vector>

#include "core/pack/PackGame.hpp"
#include "core/pack/TableSpec.hpp"

// The order a table that numbers its pictures is drawn in, lowest zLayer
// first (docs/TABLES.md, "Draw order"). A table without the numbers is not
// drawn this way.
namespace pinball::pack {

// Where the design's bands put what gives no number of its own.
inline constexpr int kLayerUnderBall = 10;
inline constexpr int kLayerShadow = 18;
inline constexpr int kLayerFxUnder = 19;
inline constexpr int kLayerBall = 20;
inline constexpr int kLayerOverlay = 25;
inline constexpr int kLayerToyOver = 65;
inline constexpr int kLayerRailBall = 75;
inline constexpr int kLayerFxOver = 90;

struct DrawItem {
  // In the order they come within one zLayer.
  enum class Kind : std::uint8_t { Shadow, Sprite, Lamp, Overlay, FxUnder, Trail, Ball, Burst };
  Kind kind = Kind::Sprite;
  int zLayer = 0;
  int index = 0;  // Of the sprite, lamp, dot, or the ball's place.
  int part = -1;  // Sprite: which of its layers, or -1 for its one picture.
  int order = 0;  // Among pictures: as a table without numbers draws them.
  float z = 0.0F;  // Balls: the higher in front,
  float y = 0.0F;  // and then the nearer the player.
};

// The table's pictures, in no particular order.
void pictureItems(const TableSpec& spec, std::vector<DrawItem>& out);
void sortDrawItems(std::vector<DrawItem>& items);

}  // namespace pinball::pack
