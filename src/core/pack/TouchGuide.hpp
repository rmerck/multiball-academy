#pragma once

#include "core/pack/Interface.hpp"
#include "core/pack/MenuDesign.hpp"

// The parts of the menus that go by the screen as it is, not by a reference
// screen of it: the touch guide over the controls, and the SAVED pill on a
// card at the side.
namespace pinball::pack {

// The design's build_touch_guide_for_layout (menu_builder.py), which made the
// guides of ui.json, for the controls of any screen and table (ui.json
// touchGuidePolicy.controlAnchoredLayoutRule). `look` is a designed touch_guide
// page, for the pictures, colours, actions and what is said; the places, sizes
// and words are made here, in the surface's points. Nothing is scaled.
[[nodiscard]] MenuPage touchGuide(const DesignScreen& where, const MenuPage& look);

// Where the SAVED pill of a side card stands on a screen the design does not
// list (ui.json sideCardCornerPillClampRule): in the strip of `card` that
// `hero` and the screen's `usable` part leave clear, above `navTop`. All in the
// same points; empty where there is no such strip.
[[nodiscard]] screen::Rect savedPill(const screen::Rect& card, const screen::Rect& hero,
                                     const screen::Rect& usable, float navTop) noexcept;

}  // namespace pinball::pack
