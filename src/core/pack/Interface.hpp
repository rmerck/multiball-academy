#pragma once

#include <array>
#include <cstddef>
#include <optional>
#include <string_view>
#include <vector>

#include "core/pack/ShowSpec.hpp"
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
  screen::Rect art{};    // Where the picture is drawn, before it is turned.
  screen::Rect touch{};  // What a finger can hit.
  float angle = 0.0F;  // Degrees, clockwise.
};

// One screen's arrangement. A part the screen does not have is empty.
struct DesignScreen {
  ScreenMode mode = ScreenMode::Docked;
  bool tablet = false;
  screen::Surface surface{};
  screen::Rect table{};
  screen::Rect strip{};  // The score bar of upright screens.
  screen::Rect deck{};   // The console behind the thumb buttons.
  screen::Rect panel{};  // The score backbox of wide screens.
  screen::Rect score{};
  screen::Rect status{};
  screen::Rect message{};  // Panel only.
  screen::Rect detail{};   // Panel only.
  std::array<screen::Rect, kJewels> jewels{};
  std::array<DesignControl, kControls> controls{};

  [[nodiscard]] const DesignControl& control(ControlId id) const noexcept {
    return controls[static_cast<std::size_t>(id)];
  }
};

// The wide panel's two bays, each centred on the table's line and clear of the
// ornament between them, and where its jewels go.
struct PanelBays {
  screen::Rect upper;
  screen::Rect lower;
};
[[nodiscard]] PanelBays panelBays(const DesignScreen& where, const BoardRules& rules) noexcept;
// Empty (no width) on a panel with no bulbs.
[[nodiscard]] screen::Rect jewelAt(const DesignScreen& where, const BoardRules& rules,
                                   std::size_t jewel) noexcept;

struct InterfaceDesign {
  std::vector<DesignScreen> screens;
};

[[nodiscard]] std::optional<InterfaceDesign> parseInterface(std::string_view json);

// The pictures' height for their width (flippers) and width for their height
// (the backbox), which the arrangement is sized around.
struct ArtShape {
  float flipper = 399.0F / 720.0F;
  float panel = 1040.0F / 2019.0F;
};

// The design's own solver (compute_maximized_layout in its build_interface.py),
// which made the reference screens of ui.json, for a surface of any size.
// A tablet's controls keep clear of its bottom corners.
[[nodiscard]] DesignScreen solve(const screen::Surface& surface, screen::Idiom idiom, bool tablet,
                                 float tableWidth, float tableHeight,
                                 const ArtShape& art = {}) noexcept;

// The arrangement for this surface and a table of this shape: a reference
// screen gets its own from ui.json, any other is solved.
[[nodiscard]] DesignScreen arrange(const InterfaceDesign& design, const screen::Surface& surface,
                                   screen::Idiom idiom, float tableWidth, float tableHeight,
                                   bool tablet = false, const ArtShape& art = {}) noexcept;

}  // namespace pinball::pack
