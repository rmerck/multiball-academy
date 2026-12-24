#include "core/pack/Interface.hpp"

#include <algorithm>
#include <cmath>
#include <string>

#include "core/pack/Json.hpp"

namespace pinball::pack {

namespace {

using screen::Rect;
using screen::Surface;

constexpr std::array<std::string_view, kControls> kControlNames{
    "flip_left", "flip_right", "launch", "nudge_left", "nudge_right", "pause"};
constexpr float kTouchLeast = 44.0F;

float num(const Json& v) noexcept { return static_cast<float>(v.number()); }

Rect rect(const Json& v, float scale = 1.0F) noexcept {
  const auto& a = v.items();
  if (a.size() != 4) {
    return {};
  }
  return {num(a[0]) / scale, num(a[1]) / scale, num(a[2]) / scale, num(a[3]) / scale};
}

std::optional<ScreenMode> modeOf(std::string_view name) noexcept {
  if (name == "desktop_keyboard") {
    return ScreenMode::Desktop;
  }
  if (name == "landscape_side_panel") {
    return ScreenMode::Landscape;
  }
  if (name == "ipad_portrait_flanked") {
    return ScreenMode::Flanked;
  }
  if (name == "portrait_docked") {
    return ScreenMode::Docked;
  }
  if (name == "portrait_compact_overlay") {
    return ScreenMode::Overlay;
  }
  return std::nullopt;
}

DesignScreen screenOf(const Json& v, ScreenMode mode) {
  DesignScreen s;
  s.mode = mode;
  const float density = std::max(1.0F, num(v["scaleFactor"]));
  const auto& canvas = v["canvasPt"].items();
  if (canvas.size() == 2) {
    s.surface.width = num(canvas[0]);
    s.surface.height = num(canvas[1]);
  }
  const Json& safe = v["safeInsetsPt"];
  s.surface.safeTop = num(safe["top"]);
  s.surface.safeBottom = num(safe["bottom"]);
  s.surface.safeLeft = num(safe["left"]);
  s.surface.safeRight = num(safe["right"]);
  s.table = rect(v["playfieldRectPt"]);
  s.strip = rect(v["hudStrip"]["rectPx"], density);
  s.deck = rect(v["hudDeck"]["rectPx"], density);
  s.panel = rect(v["hudPanel"]["rectPx"], density);
  const Json& bays = v[s.panel.w > 0.0F ? "hudPanel" : "hudStrip"];
  s.score = rect(bays["scoreBayPt"]);
  s.status = rect(bays["statusBayPt"]);
  s.message = rect(bays["modeBayPt"]);
  s.detail = rect(bays["missionBayPt"]);
  const auto& jewels = bays["jewelCentersPx"].items();
  for (std::size_t i = 0; i < std::min(kJewels, jewels.size()); ++i) {
    const auto& at = jewels[i].items();
    if (at.size() == 2) {
      const float size = s.panel.w * 0.06F;
      s.jewels[i] = {num(at[0]) / density - size * 0.5F, num(at[1]) / density - size * 0.5F, size,
                     size};
    }
  }
  for (std::size_t i = 0; i < kControls; ++i) {
    const Json& c = v["controls"][kControlNames[i]];
    const auto& centre = c["artCenterPx"].items();
    const auto& size = c["artSizePt"].items();
    if (centre.size() != 2 || size.size() != 2) {
      continue;
    }
    DesignControl& out = s.controls[i];
    const float w = num(size[0]);
    const float h = num(size[1]);
    out.art = {num(centre[0]) / density - w * 0.5F, num(centre[1]) / density - h * 0.5F, w, h};
    out.touch = rect(c["touchRectPt"]);
    out.angle = num(c["angleDeg"]);
  }
  return s;
}

// The largest rectangle of the table's shape inside area: centred across,
// and down unless asked to stand at the top.
Rect fit(Rect area, float width, float height, bool top) noexcept {
  const float scale = std::max(0.0F, std::min(area.w / width, area.h / height));
  const float w = width * scale;
  const float h = height * scale;
  return {area.x + (area.w - w) * 0.5F, top ? area.y : area.y + (area.h - h) * 0.5F, w, h};
}

bool same(const Surface& a, const Surface& b) noexcept {
  const auto near = [](float x, float y) { return std::abs(x - y) <= 1.0F; };
  return near(a.width, b.width) && near(a.height, b.height) && near(a.safeTop, b.safeTop) &&
         near(a.safeBottom, b.safeBottom) && near(a.safeLeft, b.safeLeft) &&
         near(a.safeRight, b.safeRight);
}

Rect usable(const Surface& s) noexcept {
  return {s.safeLeft, s.safeTop, std::max(1.0F, s.width - s.safeLeft - s.safeRight),
          std::max(1.0F, s.height - s.safeTop - s.safeBottom)};
}

// r, placed against from, moved to stand the same way against to: each axis
// keeps its distance to the nearer edge, or to the middle.
Rect carry(const Rect& r, const Rect& from, const Rect& to, float k) noexcept {
  if (r.w <= 0.0F) {
    return {};
  }
  const float cx = r.x + r.w * 0.5F;
  const float cy = r.y + r.h * 0.5F;
  float x = to.x + to.w * 0.5F + (cx - (from.x + from.w * 0.5F)) * k;
  if (cx < from.x + from.w / 3.0F) {
    x = to.x + (cx - from.x) * k;
  } else if (cx > from.x + from.w * 2.0F / 3.0F) {
    x = to.x + to.w - (from.x + from.w - cx) * k;
  }
  const float y = cy < from.y + from.h * 0.5F ? to.y + (cy - from.y) * k
                                              : to.y + to.h - (from.y + from.h - cy) * k;
  return {x - r.w * k * 0.5F, y - r.h * k * 0.5F, r.w * k, r.h * k};
}

// r, a part of the box from, at the same share of the box to.
Rect within(const Rect& r, const Rect& from, const Rect& to) noexcept {
  if (r.w <= 0.0F || from.w <= 0.0F || from.h <= 0.0F) {
    return {};
  }
  const float sx = to.w / from.w;
  const float sy = to.h / from.h;
  return {to.x + (r.x - from.x) * sx, to.y + (r.y - from.y) * sy, r.w * sx, r.h * sy};
}

Rect atLeast(Rect r, float side) noexcept {
  if (r.w <= 0.0F) {
    return r;
  }
  const float w = std::max(r.w, side);
  const float h = std::max(r.h, side);
  return {r.x - (w - r.w) * 0.5F, r.y - (h - r.h) * 0.5F, w, h};
}

ScreenMode modeFor(const Surface& s, screen::Idiom idiom, float tw, float th) noexcept {
  if (idiom == screen::Idiom::Desktop) {
    return ScreenMode::Desktop;
  }
  const Rect area = usable(s);
  const float aspect = area.w / area.h;
  if (aspect >= 1.05F) {
    return ScreenMode::Landscape;
  }
  if (aspect >= 0.62F) {
    // A squat phone-sized screen has no flanks to speak of.
    return area.w >= 700.0F ? ScreenMode::Flanked : ScreenMode::Overlay;
  }
  constexpr float kStrip = 52.0F;
  return area.h - kStrip - area.w * th / tw >= 104.0F ? ScreenMode::Docked : ScreenMode::Overlay;
}

}  // namespace

std::optional<InterfaceDesign> parseInterface(std::string_view json) {
  const auto root = Json::parse(json);
  if (!root) {
    return std::nullopt;
  }
  InterfaceDesign design;
  for (const auto& [name, value] : (*root)["layouts"].members()) {
    if (const auto mode = modeOf(value["mode"].string())) {
      DesignScreen s = screenOf(value, *mode);
      if (s.surface.width > 0.0F && s.surface.height > 0.0F && s.table.w > 0.0F) {
        design.screens.push_back(s);
      }
    }
  }
  if (design.screens.empty()) {
    return std::nullopt;
  }
  return design;
}

DesignScreen arrange(const InterfaceDesign& design, const Surface& surface, screen::Idiom idiom,
                     float tableWidth, float tableHeight) noexcept {
  const float tw = std::max(1.0F, tableWidth);
  const float th = std::max(1.0F, tableHeight);
  for (const DesignScreen& s : design.screens) {
    if (same(s.surface, surface) && (s.mode == ScreenMode::Desktop) ==
                                        (idiom == screen::Idiom::Desktop)) {
      DesignScreen out = s;
      out.table = fit(s.table, tw, th, false);
      return out;
    }
  }

  const ScreenMode mode = modeFor(surface, idiom, tw, th);
  const DesignScreen* ref = nullptr;
  float best = 0.0F;
  for (const DesignScreen& s : design.screens) {
    const float distance = std::abs(s.surface.width - surface.width) +
                           std::abs(s.surface.height - surface.height) +
                           (s.mode == mode ? 0.0F : 100000.0F);
    if (ref == nullptr || distance < best) {
      ref = &s;
      best = distance;
    }
  }
  if (ref == nullptr) {
    return {};
  }

  DesignScreen out;
  out.mode = ref->mode;
  out.surface = surface;
  const Rect from = usable(ref->surface);
  const Rect to = usable(surface);
  // Controls grow a little on a larger screen and hardly shrink on a smaller.
  const float k = std::clamp(std::min(to.w / from.w, to.h / from.h), 0.9F, 1.2F);

  if (ref->panel.w > 0.0F) {
    float pk = std::min(to.h / from.h, to.w / from.w);
    const Rect panel = carry(ref->panel, from, to, pk);
    out.panel = panel;
    out.score = within(ref->score, ref->panel, panel);
    out.status = within(ref->status, ref->panel, panel);
    out.message = within(ref->message, ref->panel, panel);
    out.detail = within(ref->detail, ref->panel, panel);
    for (std::size_t i = 0; i < kJewels; ++i) {
      out.jewels[i] = within(ref->jewels[i], ref->panel, panel);
    }
    Rect area{to.x, to.y + to.h * 0.01F, std::max(1.0F, panel.x - 8.0F - to.x), to.h * 0.98F};
    out.table = fit(area, tw, th, false);
    // Keep the design's left wing for the thumb controls.
    const float wing = (ref->table.x - from.x) / from.w * to.w;
    if (out.table.x < to.x + wing && to.x + wing + out.table.w <= area.x + area.w) {
      out.table.x = to.x + wing;
    }
  } else {
    const float height = std::clamp(ref->strip.h * to.w / from.w, 40.0F, 80.0F);
    out.strip = {to.x, to.y, to.w, std::min(height, to.h * 0.12F)};
    out.score = within(ref->score, ref->strip, out.strip);
    out.status = within(ref->status, ref->strip, out.strip);
    const float top = out.strip.y + out.strip.h;
    const float room = std::max(1.0F, to.y + to.h - top);
    Rect area{to.x, top, to.w, room};
    if (ref->mode == ScreenMode::Docked) {
      const float dock = (from.y + from.h - (ref->table.y + ref->table.h)) * k;
      area.h = std::max(1.0F, room - dock);
    } else if (ref->mode == ScreenMode::Flanked) {
      area = {to.x + to.w * 0.06F, top, to.w * 0.88F, room * 0.955F};
    }
    out.table = fit(area, tw, th, true);
    if (ref->deck.w > 0.0F) {
      const float y = out.table.y + out.table.h;
      out.deck = {0.0F, y, surface.width, std::max(0.0F, surface.height - y)};
    }
  }

  for (std::size_t i = 0; i < kControls; ++i) {
    const DesignControl& c = ref->controls[i];
    DesignControl& placed = out.controls[i];
    placed.angle = c.angle;
    const bool onStrip = ref->strip.w > 0.0F && c.art.y < ref->strip.y + ref->strip.h &&
                         static_cast<ControlId>(i) == ControlId::Pause;
    placed.art = onStrip ? within(c.art, ref->strip, out.strip) : carry(c.art, from, to, k);
    if (onStrip && placed.art.w > 0.0F) {
      // Stays round whatever the bar's proportions.
      const float side = std::min(placed.art.w, placed.art.h);
      placed.art = {placed.art.x + (placed.art.w - side) * 0.5F,
                    placed.art.y + (placed.art.h - side) * 0.5F, side, side};
    }
    placed.touch = atLeast(placed.art, c.touch.w > 0.0F ? kTouchLeast : 0.0F);
  }
  return out;
}

}  // namespace pinball::pack
