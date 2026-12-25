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
// The square at each bottom corner of a tablet window that the system keeps.
constexpr float kCorner = 32.0F;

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
  if (name == "ipad_portrait_docked") {
    return ScreenMode::Flanked;
  }
  if (name == "portrait_docked") {
    return ScreenMode::Docked;
  }
  if (name == "portrait_compact_docked") {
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

// The largest rectangle of the table's shape inside area, centred.
Rect fit(Rect area, float width, float height) noexcept {
  const float scale = std::max(0.0F, std::min(area.w / width, area.h / height));
  const float w = width * scale;
  const float h = height * scale;
  return {area.x + (area.w - w) * 0.5F, area.y + (area.h - h) * 0.5F, w, h};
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

// A control drawn w x h about (cx, cy), with what a finger can hit: at least
// as large as the art and minW x minH, kept on the usable screen and, on a
// tablet, out of its bottom corners.
DesignControl place(const Surface& s, bool tablet, float cx, float cy, float w, float h,
                    float minW, float minH, float angle) noexcept {
  const Rect u = usable(s);
  const float tw = std::max({kTouchLeast, minW, w});
  const float th = std::max({kTouchLeast, minH, h});
  const auto held = [](float v, float low, float high) { return std::max(low, std::min(high, v)); };
  float x = held(cx - tw * 0.5F, u.x, u.x + u.w - tw);
  float y = held(cy - th * 0.5F, u.y, u.y + u.h - th);
  const float corner = s.height - kCorner;
  if (tablet && y + th > corner) {
    // Up and over the corner if that is the shorter way, else in from it.
    if (x < kCorner) {
      if (corner - th >= u.y && y + th - corner <= kCorner - x) {
        y = corner - th;
      } else {
        x = kCorner + 0.5F;
      }
    }
    if (x + tw > s.width - kCorner) {
      if (corner - th >= u.y && y + th - corner <= x + tw - (s.width - kCorner)) {
        y = corner - th;
      } else {
        x = s.width - kCorner - 0.5F - tw;
      }
    }
    x = held(x, u.x, u.x + u.w - tw);
    y = held(y, u.y, u.y + u.h - th);
  }
  return {{cx - w * 0.5F, cy - h * 0.5F, w, h}, {x, y, tw, th}, angle};
}

void set(DesignScreen& s, ControlId id, const DesignControl& c) noexcept {
  s.controls[static_cast<std::size_t>(id)] = c;
}

// The backbox at r: its windows and jewels at their shares of it.
void panelParts(DesignScreen& s, const Rect& r) noexcept {
  const auto part = [&r](float x, float y, float w, float h) {
    return Rect{r.x + r.w * x, r.y + r.h * y, r.w * w, r.h * h};
  };
  s.panel = r;
  s.score = part(0.245F, 0.172F, 0.510F, 0.124F);
  s.status = part(0.245F, 0.380F, 0.510F, 0.074F);
  s.message = part(0.245F, 0.529F, 0.510F, 0.077F);
  s.detail = part(0.245F, 0.638F, 0.510F, 0.089F);
  for (std::size_t i = 0; i < kJewels; ++i) {
    const float size = r.w * 0.06F;
    s.jewels[i] = {r.x + r.w * (0.325F + 0.07F * static_cast<float>(i)) - size * 0.5F,
                   r.y + r.h * 0.742F - size * 0.5F, size, size};
  }
}

// Desktop and wide screens: the table nearly the full height, a backbox beside it.
void solveWide(DesignScreen& out, bool keys, bool tablet, float aspect, const ArtShape& art) noexcept {
  const Surface& s = out.surface;
  const Rect u = usable(s);
  float th = u.h * 0.98F;
  float tw = th * aspect;
  const float right = u.x + u.w;
  const float bottom = u.y + u.h;
  if (keys) {
    out.mode = ScreenMode::Desktop;
    float ph = u.h * 0.88F;
    float pw = ph * art.panel;
    float gap = 32.0F;
    // A window too narrow for the pair holds both smaller.
    const float k = std::min(1.0F, u.w / (tw + gap + pw));
    th *= k;
    tw *= k;
    ph *= k;
    pw *= k;
    gap *= k;
    out.table = {u.x + (u.w - tw - gap - pw) * 0.5F, u.y + (u.h - th) * 0.5F, tw, th};
    panelParts(out, {out.table.x + tw + gap, u.y + (u.h - ph) * 0.5F, pw, ph});
    return;
  }
  out.mode = ScreenMode::Landscape;
  const float wing = std::min(176.0F, std::max(134.0F, (u.w - tw) * 0.34F));
  out.table = {u.x + wing, u.y + (u.h - th) * 0.5F, tw, th};
  const float beside = out.table.x + tw;
  const float room = right - beside - 10.0F;
  const float ph = std::max(0.0F, std::min(u.h * 0.80F, (room - 12.0F) / art.panel));
  const float pw = ph * art.panel;
  const Rect panel{beside + std::max(8.0F, (room - pw) * 0.5F), u.y + 6.0F, pw, ph};
  panelParts(out, panel);

  const float fw = std::min(148.0F, std::max(116.0F, wing * 0.84F));
  const float fh = fw * art.flipper;
  const float nudge = std::min(72.0F, std::max(52.0F, wing * 0.44F));
  const float launch = std::max(50.0F, pw * 0.275F);
  const float pause = std::max(44.0F, pw * 0.215F);
  const float fy = bottom - std::max(fh * 0.5F + (tablet ? 44.0F : 16.0F), u.h * 0.11F);
  const float lx = u.x + std::max(wing * 0.52F, fw * 0.52F + (tablet ? 36.0F : 8.0F));
  const float rx = right - std::max(fw * 0.54F + (tablet ? 36.0F : 12.0F), room * 0.30F);
  const float nrx = std::max(beside + nudge * 0.58F + 10.0F, rx - fw * 0.58F - nudge * 0.56F - 14.0F);
  set(out, ControlId::FlipLeft, place(s, tablet, lx, fy, fw, fh, 100.0F, 68.0F, 12.0F));
  set(out, ControlId::NudgeLeft,
      place(s, tablet, lx, fy - fh * 0.62F - nudge * 0.62F - 12.0F, nudge, nudge, 54.0F, 54.0F, 0.0F));
  set(out, ControlId::FlipRight, place(s, tablet, rx, fy, fw, fh, 100.0F, 68.0F, -12.0F));
  set(out, ControlId::NudgeRight, place(s, tablet, nrx, fy, nudge, nudge, 54.0F, 54.0F, 0.0F));
  const float low = panel.y + panel.h * 0.878F;
  set(out, ControlId::Launch,
      place(s, tablet, panel.x + pw * 0.375F, low, launch, launch, 56.0F, 56.0F, 0.0F));
  set(out, ControlId::Pause,
      place(s, tablet, panel.x + pw * 0.665F, low, pause, pause, 48.0F, 48.0F, 0.0F));
}

// Upright screens: the score bar across the top, then the table, then one row
// of the five controls along the bottom or in the space under the table. The
// numbers are the designer's own solver's (design 5.11).
void solveUpright(DesignScreen& out, bool tablet, float aspect, const ArtShape& art) noexcept {
  const Surface& s = out.surface;
  const Rect u = usable(s);
  const float bottom = u.y + u.h;
  const float middle = u.x + u.w * 0.5F;
  const bool square = u.w / u.h >= 0.62F;  // An upright iPad.
  const bool tight = !square && u.h - 46.0F - u.w / aspect < 104.0F;

  const float sw = std::min(u.w, u.w > 680.0F ? 580.0F : u.w);
  const bool slim = square || tight;
  const float sh = slim ? 46.0F : std::max(50.0F, std::min(60.0F, sw / 7.35F));
  const float gap = slim ? 0.0F : 4.0F;
  const Rect strip{u.x + (u.w - sw) * 0.5F, u.y, sw, sh};
  out.strip = strip;
  out.score = {strip.x + sw * 0.056F, strip.y + sh * 0.395F, sw * 0.526F, sh * 0.36F};
  out.status = {strip.x + sw * 0.616F, strip.y + sh * 0.395F, sw * 0.238F, sh * 0.36F};

  const float top = strip.y + sh + gap;
  float th = 0.0F;
  float tw = 0.0F;
  struct Row {
    float flipper, nudge, launch;            // As drawn.
    float flipperTouch, nudgeTouch, launchTouch;
    float between;
  } row{};
  Rect dock{};
  bool square44 = false;  // Nudge and launch touched in squares, not the row.
  if (square) {
    const bool big = u.w >= 960.0F;
    out.mode = ScreenMode::Flanked;
    const float dh = big ? 78.0F : 74.0F;
    dock = {u.x + 34.0F, bottom - dh, u.w - 68.0F, dh};
    row = big ? Row{164.0F, 54.0F, 78.0F, 172.0F, 56.0F, 82.0F, 58.0F}
              : Row{154.0F, 52.0F, 74.0F, 162.0F, 54.0F, 78.0F, 46.0F};
    th = dock.y - gap - top;
    tw = std::min(th * aspect, u.w * 0.96F);
    th = tw / aspect;
    out.table = {u.x + (u.w - tw) * 0.5F, top + (dock.y - gap - top - th) * 0.5F, tw, th};
  } else {
    tw = u.w;
    th = tw / aspect;
    const float spare = bottom - (top + th);
    if (spare >= 104.0F) {
      out.mode = ScreenMode::Docked;
      square44 = true;
      const float side = tablet ? 34.0F : 0.0F;
      const float dw = u.w - 2.0F * side;
      float high = 72.0F;
      if (dw >= 430.0F) {
        row = {118.0F, 50.0F, 66.0F, 125.0F, 52.0F, 68.0F, 4.0F};
        high = tablet ? 84.0F : 82.0F;
      } else if (dw >= 398.0F) {
        row = {106.0F, 46.0F, 60.0F, 113.0F, 48.0F, 62.0F, 3.0F};
        high = 74.0F;
      } else {
        row = {104.0F, 45.0F, 58.0F, 111.0F, 46.5F, 60.0F, 3.0F};
      }
      const float dh = std::min(spare - 4.0F, high);
      dock = {u.x + side, top + th + (spare - dh) * 0.5F, dw, dh};
      out.table = {u.x, top, tw, th};
    } else {
      out.mode = ScreenMode::Overlay;
      dock = {u.x, bottom - 54.0F, u.w, 54.0F};
      const bool wide = u.w >= 380.0F;
      row = {wide ? 108.0F : 104.0F, 44.0F, 54.0F, wide ? 111.0F : 107.0F, 44.0F, 56.0F, 2.5F};
      th = std::max(1.0F, dock.y - gap - top);
      tw = std::min(th * aspect, u.w);
      th = tw / aspect;
      out.table = {u.x + (u.w - tw) * 0.5F, top + (dock.y - gap - top - th) * 0.5F, tw, th};
    }
  }

  // A phone narrower than the row (375 x 812): the flippers give up the room.
  float whole = 2.0F * (row.flipperTouch + row.nudgeTouch) + row.launchTouch + 4.0F * row.between;
  if (whole > dock.w) {
    const float less = (whole - dock.w) * 0.5F;
    row.flipperTouch -= less;
    row.flipper -= less;
    whole = dock.w;
  }
  const float first = dock.x + (dock.w - whole) * 0.5F;
  const float flipper = first + row.flipperTouch * 0.5F;
  const float nudge = first + row.flipperTouch + row.between + row.nudgeTouch * 0.5F;
  const float centre = dock.x + dock.w * 0.5F;
  const float cy = dock.y + dock.h * 0.5F;
  const auto put = [&](ControlId id, float cx, float w, float h, float touchW, float touchH,
                       float angle) {
    DesignControl c = place(s, tablet, cx, cy, touchW, touchH, 0.0F, 0.0F, angle);
    c.art = {cx - w * 0.5F, cy - h * 0.5F, w, h};
    set(out, id, c);
  };
  const float fh = row.flipper * art.flipper;
  put(ControlId::FlipLeft, flipper, row.flipper, fh, row.flipperTouch, dock.h, 14.0F);
  put(ControlId::FlipRight, 2.0F * centre - flipper, row.flipper, fh, row.flipperTouch, dock.h,
      -14.0F);
  const float nudgeHigh = square44 ? row.nudgeTouch : dock.h;
  put(ControlId::NudgeLeft, nudge, row.nudge, row.nudge, row.nudgeTouch, nudgeHigh, 0.0F);
  put(ControlId::NudgeRight, 2.0F * centre - nudge, row.nudge, row.nudge, row.nudgeTouch,
      nudgeHigh, 0.0F);
  put(ControlId::Launch, middle, row.launch, row.launch, row.launchTouch,
      square44 ? row.launchTouch : dock.h, 0.0F);

  // The tray behind the row (design 5.12, hudDeckPlacementRule), never over
  // the table.
  const float end = out.table.y + out.table.h;
  const float inset = std::max(0.0F, s.height - bottom);
  // From the drawn edge of one flipper button to the other's.
  const float span = whole - (row.flipperTouch - row.flipper);
  if (square) {
    const float w = std::min(u.w - 32.0F, span + 60.0F);
    out.deck = {centre - w * 0.5F, end, w,
                std::min(s.height - end - 2.0F, dock.h + std::min(18.0F, inset))};
  } else if (out.mode == ScreenMode::Docked) {
    const float w = tablet ? std::min(u.w - 16.0F, span + 60.0F) : u.w;
    const float h = std::min(bottom - end - 6.0F, std::max(dock.h + 32.0F, row.launch + 44.0F));
    out.deck = {middle - w * 0.5F, std::min(std::max(cy - h * 0.5F, end + 2.0F), bottom - h), w, h};
  } else {
    out.deck = {u.x, end, u.w, std::min(s.height - end, dock.h + std::min(22.0F, inset))};
  }

  const float pause = std::min(42.0F, std::max(36.0F, sh * 0.78F));
  const float px = strip.x + sw * 0.905F;
  const float py = strip.y + sh * 0.585F;
  DesignControl stop = place(s, tablet, px, std::min(strip.y + sh - 22.0F, py), 46.0F, 44.0F, 0.0F,
                             0.0F, 0.0F);
  stop.art = {px - pause * 0.5F, py - pause * 0.5F, pause, pause};
  set(out, ControlId::Pause, stop);
}

}  // namespace

PanelBays panelBays(const DesignScreen& where, const BoardRules& rules) noexcept {
  const auto bay = [&where](screen::Rect r, float line, float room) {
    const float middle = where.panel.y + where.panel.h * line;
    const float half = std::max(0.0F, std::min(r.h * 0.5F, where.panel.h * room));
    r.y = middle - half;
    r.h = half * 2.0F;
    return r;
  };
  return {bay(where.message, rules.line1Y, rules.keepTop - rules.line1Y),
          bay(where.detail, rules.line2Y, rules.line2Y - rules.keepBottom)};
}

screen::Rect jewelAt(const DesignScreen& where, const BoardRules& rules,
                     std::size_t jewel) noexcept {
  screen::Rect r = where.jewels[jewel];
  if (where.panel.w <= 0.0F) {
    return r;
  }
  if (!rules.hasBulbs) {
    return {};
  }
  if (rules.bulbsY >= 0.0F) {
    r.y = where.panel.y + where.panel.h * rules.bulbsY - r.h * 0.5F;
  }
  return r;
}

std::optional<InterfaceDesign> parseInterface(std::string_view json) {
  const auto root = Json::parse(json);
  if (!root) {
    return std::nullopt;
  }
  InterfaceDesign design;
  for (const auto& [name, value] : (*root)["layouts"].members()) {
    if (const auto mode = modeOf(value["mode"].string())) {
      DesignScreen s = screenOf(value, *mode);
      s.tablet = name.starts_with("ipad");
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

DesignScreen solve(const Surface& surface, screen::Idiom idiom, bool tablet, float tableWidth,
                   float tableHeight, const ArtShape& art) noexcept {
  DesignScreen out;
  out.surface = surface;
  out.tablet = tablet;
  const float aspect = std::max(1.0F, tableWidth) / std::max(1.0F, tableHeight);
  const Rect u = usable(surface);
  const bool keys = idiom == screen::Idiom::Desktop;
  if (keys || u.w / u.h >= 1.05F) {
    solveWide(out, keys, tablet, aspect, art);
  } else {
    solveUpright(out, tablet, aspect, art);
  }
  return out;
}

DesignScreen arrange(const InterfaceDesign& design, const Surface& surface, screen::Idiom idiom,
                     float tableWidth, float tableHeight, bool tablet,
                     const ArtShape& art) noexcept {
  for (const DesignScreen& s : design.screens) {
    if (same(s.surface, surface) &&
        (s.mode == ScreenMode::Desktop) == (idiom == screen::Idiom::Desktop)) {
      DesignScreen out = s;
      out.table = fit(s.table, std::max(1.0F, tableWidth), std::max(1.0F, tableHeight));
      return out;
    }
  }
  return solve(surface, idiom, tablet, tableWidth, tableHeight, art);
}

}  // namespace pinball::pack
