#pragma once

#include "core/ScreenLayout.hpp"

// Where a table of any shape goes on a screen of any shape, with its score
// bar and controls. Everything is in the surface's own points.
namespace pinball::pack {

struct PackLayout {
  screen::Rect table;  // The table, its own aspect ratio kept.
  screen::Rect hud;    // Score, ball, message.
  screen::Rect pause;
  // Touch only, else empty. The buttons take precedence over the flippers.
  screen::Rect launch;
  screen::Rect nudge;
  screen::Rect nudgeRight;  // Designed controls only.
  // Where a touch works that side's flippers.
  screen::Rect flipperLeft;
  screen::Rect flipperRight;
  bool side;  // The bar and buttons stand beside the table.
};

inline constexpr float kPadding = 8.0F;
inline constexpr float kButton = 64.0F;

// The room a thumb has around a designed flipper button, in points.
inline constexpr float kFlipperSlack = 24.0F;

// The flipper area around a drawn flipper button: kFlipperSlack above it and
// towards the middle (never past it), out to the screen's edge, and down to
// the foot of the safe area. The band below is left to the system's swipes.
[[nodiscard]] screen::Rect flipperArea(const screen::Rect& button, const screen::Surface& surface,
                                       bool left) noexcept;

// The bar goes above the table, or the bar and buttons go beside it,
// whichever shows the table larger.
[[nodiscard]] PackLayout computePackLayout(const screen::Surface& surface, screen::Idiom idiom,
                                           float tableWidth, float tableHeight) noexcept;

}  // namespace pinball::pack
