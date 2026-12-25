#pragma once

#include <algorithm>
#include <array>

#include "core/pack/ShowSpec.hpp"

// The room's light on a table's picture: the design's rule, which
// platform/DeckLight.hpp draws, and how bright it makes one spot of it. A
// flash is a change of that, not of the light's level: on a blue table the
// same step of the level is hardly seen without a colour, and lights half the
// table with a cyan one.
namespace pinball::pack {

struct RoomLight {
  float level = 0.0F;
  Tone tint{};
  float share = 0.0F;  // How far the colour has come in, 0 to 1.
  friend bool operator==(const RoomLight&, const RoomLight&) = default;
};

// What the whole picture is dimmed to at this level.
[[nodiscard]] constexpr float dimmed(float level) noexcept {
  return level < 0.35F ? 0.42F + 0.58F * (level / 0.35F) : 1.0F;
}
// How strongly the colour is laid over it.
[[nodiscard]] constexpr float tintStrength(float level, float share) noexcept {
  return 0.26F * std::max(0.30F, level) * std::clamp(share, 0.0F, 1.0F);
}
// How much of the colour a surface this light takes, both 0 to 1.
[[nodiscard]] constexpr float takesTint(float light) noexcept {
  return std::clamp((light - 0.028F) / 0.24F, 0.03F, 1.0F);
}

// A spot of the picture: without the light and in all of it, and how much of
// the light falls there. All 0 to 1.
struct Spot {
  std::array<float, 3> dark{};
  std::array<float, 3> lit{};
  float falls = 0.0F;
};

// What WCAG 2.3.1 counts the changes of: the relative luminance, and how much
// a saturated red is redder than green and blue together (else 0).
struct Shine {
  float light = 0.0F;
  float red = 0.0F;
};

[[nodiscard]] Shine shineOf(const Spot& spot, const RoomLight& light) noexcept;

}  // namespace pinball::pack
