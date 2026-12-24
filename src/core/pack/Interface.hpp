#pragma once

#include <array>
#include <cstddef>
#include <optional>
#include <string_view>
#include <vector>

#include "core/ScreenLayout.hpp"

// The designed interface (assets/interface/ui.json): where the table, the
// score display and the controls go on each reference screen, and how that
// carries to screens of other sizes. Everything is in points.
namespace pinball::pack {

enum class ScreenMode : unsigned char { Desktop, Landscape, Flanked, Docked, Overlay };

enum class ControlId : unsigned char { FlipLeft, FlipRight, Launch, NudgeLeft, NudgeRight, Pause };
inline constexpr std::size_t kControls = 6;
inline constexpr std::size_t kJewels = 6;

struct DesignControl {
  screen::Rect art;    // Where the picture is drawn, before it is turned.
  screen::Rect touch;  // What a finger can hit.
  float angle = 0.0F;  // Degrees, clockwise.
};

// One screen's arrangement. A part the screen does not have is empty.
struct DesignScreen {
  ScreenMode mode = ScreenMode::Docked;
  screen::Surface surface{};
  screen::Rect table;
  screen::Rect strip;  // The score bar of upright screens.
  screen::Rect deck;   // The console behind the thumb buttons.
  screen::Rect panel;  // The score backbox of wide screens.
  screen::Rect score;
  screen::Rect status;
  screen::Rect message;  // Panel only.
  screen::Rect detail;   // Panel only.
  std::array<screen::Rect, kJewels> jewels{};
  std::array<DesignControl, kControls> controls{};

  [[nodiscard]] const DesignControl& control(ControlId id) const noexcept {
    return controls[static_cast<std::size_t>(id)];
  }
};

struct InterfaceDesign {
  std::vector<DesignScreen> screens;
};

[[nodiscard]] std::optional<InterfaceDesign> parseInterface(std::string_view json);

// The arrangement for this surface and a table of this shape. A reference
// screen gets its own; any other gets the nearest of the same kind, with each
// control kept by the same edges.
[[nodiscard]] DesignScreen arrange(const InterfaceDesign& design, const screen::Surface& surface,
                                   screen::Idiom idiom, float tableWidth,
                                   float tableHeight) noexcept;

}  // namespace pinball::pack
