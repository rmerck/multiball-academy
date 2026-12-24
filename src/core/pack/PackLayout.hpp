#pragma once

#include "core/ScreenLayout.hpp"

// Where a table of any shape goes on a screen of any shape, with its score
// bar and controls. Everything is in the surface's own points.
namespace pinball::pack {

struct PackLayout {
  screen::Rect table;  // The table, its own aspect ratio kept.
  screen::Rect hud;    // Score, ball, message.
  screen::Rect pause;
  // Touch only, else empty. Either half of the screen below the bar works
  // that side's flippers; the buttons take precedence.
  screen::Rect launch;
  screen::Rect nudge;
  screen::Rect nudgeRight;  // Designed controls only.
  bool side;  // The bar and buttons stand beside the table.
};

inline constexpr float kPadding = 8.0F;
inline constexpr float kButton = 64.0F;

// The bar goes above the table, or the bar and buttons go beside it,
// whichever shows the table larger.
[[nodiscard]] PackLayout computePackLayout(const screen::Surface& surface, screen::Idiom idiom,
                                           float tableWidth, float tableHeight) noexcept;

}  // namespace pinball::pack
