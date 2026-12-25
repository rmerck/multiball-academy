#pragma once

#include <array>
#include <cstddef>
#include <cstdint>
#include <span>

#include "core/pack/Interface.hpp"  // kJewels.
#include "core/pack/ShowSpec.hpp"

// What the LED board's art does at a time: the scenes behind a message
// (boardAnimations), and the panel's jewels and arch bulbs (the design's
// channels.hud and tables/render_shows.py). Nothing here allocates.
namespace pinball::pack {

inline constexpr std::size_t kSceneSprites = 24;
inline constexpr std::size_t kArchBulbs = 7;
// No light here changes oftener than three times a second (WCAG 2.3.1): the
// arch's bulbs light 1.5 times for each of their hertz.
inline constexpr float kMostMarqueeHz = 2.0F;

// A sprite of a scene, in the window: x and y as shares of its width and
// height, `height` as a share of its height.
struct ScenePart {
  const SceneSprite* sprite = nullptr;
  std::uint16_t frame = 0;  // Of the sheet.
  float x = 0.5F;
  float y = 0.5F;
  float height = 0.0F;
  float degrees = 0.0F;  // Clockwise.
  float alpha = 0.0F;
};

// The sprites to draw, back to front, `age` seconds into the message with
// `left` seconds of it to go. With reduce motion the scene stands still and
// fades in and out.
std::size_t placeScene(const BoardScene& scene, float age, float left, bool reduceMotion,
                       std::span<ScenePart> out) noexcept;

// A bulb of the jewel strip: the sheet's frame (0: dark), and how much of it
// shows over the dark one.
struct Jewel {
  std::uint8_t frame = 0;
  float alpha = 1.0F;
};

// `t`: the table's seconds. `lit`: bulbs of table progress (steady_progress).
[[nodiscard]] std::array<Jewel, kJewels> jewelsAt(JewelPattern pattern, double t, std::size_t lit,
                                                  bool reduceMotion,
                                                  const Policy::JewelRates& rates = {}) noexcept;

// Whether an arch bulb is lit at `t`, chasing at `hz` (marqueeHz).
[[nodiscard]] bool archBulbLit(std::size_t bulb, double t, float hz) noexcept;

}  // namespace pinball::pack
