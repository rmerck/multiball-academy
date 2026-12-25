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
// A side panel needs this much room (ui.json landscapeMinWidthPt and
// landscapeMinHeightPt); a wide screen with less has the score bar and pods.
constexpr float kLandscapeLeastWidth = 920.0F;
constexpr float kLandscapeLeastHeight = 640.0F;
constexpr float kStripLeastWidth = 600.0F;
constexpr float kPanelRadius = 0.028F;  // Of the backbox's width.
constexpr float kStripRadius = 0.11F;   // Of the bar's height.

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
  if (name == "compact_landscape_strip") {
    return ScreenMode::Strip;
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

Tone toneOf(const Json& v, Tone otherwise) noexcept {
  const auto& a = v.items();
  if (a.size() < 3) {
    return otherwise;
  }
  const auto part = [&a](std::size_t i) {
    return static_cast<std::uint8_t>(std::clamp(num(a[i]), 0.0F, 255.0F));
  };
  return {part(0), part(1), part(2)};
}

// A line as a listed screen places it (hudStrip.texts, hudPanel.texts).
DesignText textOf(const Json& v) noexcept {
  DesignText out;
  const auto& centre = v["centerPt"].items();
  if (centre.size() != 2) {
    return out;
  }
  out.x = num(centre[0]);
  out.y = num(centre[1]);
  out.height = num(v["fontSizePt"]);
  out.width = num(v["maxWidthPt"]);
  out.gold = v["font"].string() == "score_gold";
  out.colour = toneOf(v["colorRgb"], {255, 255, 255});
  out.glow = toneOf(v["glowRgba"], out.colour);
  return out;
}

void readText(const Json& v, SkinText& into) noexcept {
  const auto& centre = v["centerNorm"].items();
  if (centre.size() != 2) {
    return;
  }
  into.x = num(centre[0]);
  into.y = num(centre[1]);
  into.height = num(v["heightNorm"]);
  into.width = num(v["maxWidthNorm"]);
  into.least = num(v["minHeightPt"]);
  into.gold = v["font"].string() == "score_gold";
  into.colour = toneOf(v["colorRgb"], into.colour);
  into.glow = toneOf(v["glowRgba"], into.glow);
}

template <std::size_t N>
void readNumbers(const Json& v, std::array<float, N>& into) noexcept {
  const auto& a = v.items();
  if (a.size() != N) {
    return;
  }
  for (std::size_t i = 0; i < N; ++i) {
    into[i] = num(a[i]);
  }
}

// What tableSkins.<table> says; what it does not say stays.
SkinMetrics skinOf(const Json& v) {
  SkinMetrics s;
  if (!v.isObject()) {
    return s;
  }
  const Json& strip = v["stripBaysNorm"];
  readNumbers(strip["score"], s.stripScore);
  readNumbers(strip["status"], s.stripStatus);
  readNumbers(strip["pauseCenter"], s.stripPause);
  if (!strip["pauseDiamHNorm"].isNull()) {
    s.stripPauseSize = num(strip["pauseDiamHNorm"]);
  }
  readText(v["stripTextsNorm"]["scoreValue"], s.stripScoreText);
  readText(v["stripTextsNorm"]["ballStatus"], s.stripBallText);
  constexpr std::array<std::string_view, 4> kBays{"score", "status", "mode", "mission"};
  for (std::size_t i = 0; i < kBays.size(); ++i) {
    readNumbers(v["panelBaysNorm"][kBays[i]], s.panelBays[i]);
  }
  const Json& texts = v["panelTextsNorm"];
  readText(texts["scoreLabel"], s.label);
  readText(texts["scoreValue"], s.score);
  readText(texts["ballStatus"], s.ball);
  readText(texts["modeLine"], s.mode);
  readText(texts["missionLine"], s.mission);
  const Json& legend = v["keyLegendNorm"];
  if (legend.isObject()) {
    readNumbers(legend["plateRectNorm"], s.plate);
    s.plateAsset = std::string(legend["plateAsset"].string());
    const auto& lines = legend["lines"].items();
    const auto& ys = legend["ysNorm"].items();
    for (std::size_t i = 0; i < std::min({kKeyLines, lines.size(), ys.size()}); ++i) {
      SkinText& key = s.keys[i];
      key.y = num(ys[i]);
      key.height = num(legend["heightNorm"]);
      key.width = num(legend["maxWidthNorm"]);
      key.colour = toneOf(legend["colorRgb"], key.colour);
      key.glow = toneOf(legend["glowRgba"], key.glow);
      s.keyWords[i] = std::string(lines[i].string());
    }
  }
  const Json& jewels = v["panelJewelsNorm"];
  if (jewels.isObject()) {
    s.jewelY = num(jewels["yNorm"]);
    s.jewelSize = num(jewels["diamWidthNorm"]);
    readNumbers(jewels["xsNorm"], s.jewelX);
  }
  // Written by tools/tables/import_interface.py; null where the panel has none.
  const bool none = std::ranges::any_of(v.members(), [](const auto& m) {
    return m.first == "panelJewelsNorm" && m.second.isNull();
  });
  if (none) {
    s.jewelSize = 0.0F;
  }
  const Json& touch = v["panelTouchControlsNorm"];
  readNumbers(touch["launchCenterNorm"], s.launch);
  readNumbers(touch["pauseCenterNorm"], s.pause);
  return s;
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
  s.deckRight = rect(v["hudDeckRight"]["rectPx"], density);
  s.panel = rect(v["hudPanel"]["rectPx"], density);
  const Json& bays = v[s.panel.w > 0.0F ? "hudPanel" : "hudStrip"];
  s.score = rect(bays["scoreBayPt"]);
  s.status = rect(bays["statusBayPt"]);
  s.message = rect(bays["modeBayPt"]);
  s.detail = rect(bays["missionBayPt"]);
  s.corner = num(bays["bayCornerRadiusPt"]);
  const Json& texts = bays["texts"];
  s.scoreLabel = textOf(texts["scoreLabel"]);
  s.scoreText = textOf(texts["scoreValue"]);
  s.ballText = textOf(texts["ballStatus"]);
  s.modeText = textOf(texts["modeLine"]);
  s.missionText = textOf(texts["missionLine"]);
  const Json& legend = bays["keyLegend"];
  if (legend.isObject()) {
    if (!legend["plateAsset"].string().empty()) {
      s.plate = rect(legend["plateRectPt"]);
    }
    const auto& lines = legend["lines"].items();
    for (std::size_t i = 0; i < std::min(kKeyLines, lines.size()); ++i) {
      s.keyText[i] = textOf(lines[i]);
      s.keyWords[i] = std::string(lines[i]["text"].string());
    }
  }
  const auto& jewels = bays["jewelCentersPx"].items();
  const float size = num(bays["jewelDiameterPx"]) / density;
  for (std::size_t i = 0; i < std::min(kJewels, jewels.size()); ++i) {
    const auto& at = jewels[i].items();
    if (at.size() == 2) {
      const float d = size > 0.0F ? size : s.panel.w * 0.06F;
      s.jewels[i] = {num(at[0]) / density - d * 0.5F, num(at[1]) / density - d * 0.5F, d, d};
    }
  }
  for (std::size_t i = 0; i < kControls; ++i) {
    const Json& c = v["controls"][kControlNames[i]];
    const auto& centre = c["artCenterPx"].items();
    const auto& artSize = c["artSizePt"].items();
    if (centre.size() != 2 || artSize.size() != 2) {
      continue;
    }
    DesignControl& out = s.controls[i];
    const float w = num(artSize[0]);
    const float h = num(artSize[1]);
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

// What follows is the design's own solver (compute_maximized_layout in its
// build_interface.py), kept in step with it name for name; the test compares
// the two (tests/data/solver_reference.json).

Rect share(const Rect& r, const Share& s) noexcept {
  return {r.x + r.w * s[0], r.y + r.h * s[1], r.w * s[2], r.h * s[3]};
}

DesignText line(const Rect& r, const SkinText& t) noexcept {
  return {r.x + r.w * t.x, r.y + r.h * t.y, r.h * t.height, r.w * t.width, t.gold, t.colour, t.glow};
}

// The backbox at r: its windows, words and jewels at their shares of it.
void panelParts(DesignScreen& s, const Rect& r, bool keys, const SkinMetrics& skin) noexcept {
  s.panel = r;
  s.score = share(r, skin.panelBays[0]);
  s.status = share(r, skin.panelBays[1]);
  s.message = share(r, skin.panelBays[2]);
  s.detail = share(r, skin.panelBays[3]);
  s.corner = r.w * kPanelRadius;
  // No smaller than can be read, and no taller than its window allows.
  const auto words = [&r](const SkinText& t, const Rect& bay, float most) {
    DesignText out = line(r, t);
    out.height = std::min(std::max(out.height, t.least), bay.h * most);
    return out;
  };
  s.scoreLabel = words(skin.label, s.score, 0.42F);
  s.scoreText = words(skin.score, s.score, 0.68F);
  s.ballText = words(skin.ball, s.status, 0.78F);
  s.modeText = words(skin.mode, s.message, 0.78F);
  s.missionText = words(skin.mission, s.detail, 0.78F);
  if (keys) {
    if (!skin.plateAsset.empty()) {
      s.plate = share(r, skin.plate);
    }
    for (std::size_t i = 0; i < kKeyLines; ++i) {
      s.keyText[i] = line(r, skin.keys[i]);
      s.keyWords[i] = skin.keyWords[i];
    }
  }
  if (skin.jewelSize > 0.0F) {
    for (std::size_t i = 0; i < kJewels; ++i) {
      const float size = r.w * skin.jewelSize;
      s.jewels[i] = {r.x + r.w * skin.jewelX[i] - size * 0.5F, r.y + r.h * skin.jewelY - size * 0.5F,
                     size, size};
    }
  }
}

// A control drawn w x h about (cx, cy) that is touched in touchW x touchH
// about (tx, ty).
DesignControl control(const Surface& s, bool tablet, float cx, float cy, float w, float h, float tx,
                      float ty, float touchW, float touchH, float angle) noexcept {
  DesignControl c = place(s, tablet, tx, ty, touchW, touchH, 0.0F, 0.0F, angle);
  c.art = {cx - w * 0.5F, cy - h * 0.5F, w, h};
  return c;
}

// Desktop and wide screens: the table nearly the full height, a backbox beside it.
void solveWide(DesignScreen& out, bool keys, bool tablet, float aspect, const ArtShape& art,
               const SkinMetrics& skin) noexcept {
  const Surface& s = out.surface;
  const Rect u = usable(s);
  const float right = u.x + u.w;
  const float bottom = u.y + u.h;
  float th = u.h * 0.98F;
  float tw = th * aspect;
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
    panelParts(out, {out.table.x + tw + gap, u.y + (u.h - ph) * 0.5F, pw, ph}, true, skin);
    return;
  }
  out.mode = ScreenMode::Landscape;
  const float flipperPref = std::min(142.0F, std::max(106.0F, u.w * 0.145F));
  const float leastLeft = std::max(flipperPref + 16.0F, 128.0F);
  const float leastRight = std::max(flipperPref + 24.0F, 190.0F);
  const float widest = std::min(u.w * 0.56F, std::max(200.0F, u.w - leastLeft - leastRight - 8.0F));
  if (tw > widest) {
    tw = widest;
    th = tw / aspect;
  }
  float wing = std::min(180.0F, std::max(leastLeft, (u.w - tw) * 0.34F));
  if (u.w - wing - tw < leastRight) {
    wing = std::max(leastLeft, u.w - tw - leastRight);
  }
  out.table = {u.x + wing, u.y + (u.h - th) * 0.5F, tw, th};
  const float beside = out.table.x + tw + 8.0F;
  const float room = right - beside - 4.0F;

  // The flippers and nudges first: the backbox stands above the right ones.
  const float fw = std::min({flipperPref, wing - 16.0F, room - 16.0F});
  const float fh = fw * art.flipper;
  const float touchW = std::max(100.0F, fw + 2.0F);
  const float touchH = std::max(64.0F, fh + 2.0F);
  const float nudge = std::min({66.0F, std::max(44.0F, fw * 0.44F), wing - 16.0F, room - 16.0F});
  const float nudgeTouch = std::max(44.0F, nudge + 1.0F);
  const float clear = tablet ? std::max(36.0F, s.safeBottom + 8.0F) : 12.0F;
  const float fy = std::min(bottom - touchH * 0.5F - 6.0F, s.height - clear - touchH * 0.5F);
  const float lx = u.x + wing * 0.5F;
  const float stack = std::max(54.5F + nudgeTouch * 0.5F,
                               touchH * 0.5F + nudgeTouch * 0.5F + (u.h >= 700.0F ? 14.0F : 10.0F));
  const float nly = fy - stack;
  // The pods (hud_deck_side), and the right one's controls mirroring the left's.
  const float pod = std::min({wing - 8.0F, room - 8.0F, fw + 24.0F});
  const float leftPod = std::max(u.x + 4.0F, std::min(out.table.x - 4.0F - pod, lx - pod * 0.5F));
  float rightPod = std::min(right - 4.0F - pod, std::max(beside, right - (leftPod - u.x) - pod));
  float rx = std::min(rightPod + pod * 0.5F, right - 4.0F - touchW * 0.5F);
  rx = std::max(rx, beside + touchW * 0.5F);
  rightPod = std::max(beside, std::min(right - 4.0F - pod, rx - pod * 0.5F));
  const float podTop = std::max(u.y + 4.0F, nly - nudge * 0.5F - 12.0F);
  const float podHigh =
      std::max(80.0F, std::min(bottom - 4.0F, fy + fh * 0.5F + 14.0F) - podTop);
  out.deck = {leftPod, podTop, pod, podHigh};
  out.deckRight = {rightPod, podTop, pod, podHigh};
  // Of the right side's controls.
  const float top = std::min(podTop, nly - nudgeTouch * 0.5F);
  const float py = u.y + 6.0F;
  const float ph =
      std::max(120.0F, std::min({u.h * 0.76F, (room - 4.0F) / art.panel, top - 8.0F - py}));
  const float pw = ph * art.panel;
  const Rect panel{beside + std::max(0.0F, (room - pw) * 0.5F), py, pw, ph};
  panelParts(out, panel, false, skin);

  // Launch and pause inside the backbox's lower bay, never on each other.
  const float launch = std::min({std::max(42.0F, pw * 0.275F), ph * 0.112F, 76.0F});
  const float pause = std::min({std::max(38.0F, pw * 0.215F), ph * 0.100F, 62.0F});
  const float launchTouch = std::max(44.0F, launch + 1.0F);
  const float pauseTouch = std::max(44.0F, pause + 1.0F);
  const float lny = std::min(top - launchTouch * 0.5F - 4.0F, py + ph * skin.launch[1]);
  const float pay = std::min(top - pauseTouch * 0.5F - 4.0F, py + ph * skin.pause[1]);
  float lnx = panel.x + pw * skin.launch[0];
  float pax = panel.x + pw * skin.pause[0];
  const float apart = (launchTouch + pauseTouch) * 0.5F + 4.0F;
  if (pax - lnx < apart) {
    const float mid = std::max(beside + apart * 0.5F + launchTouch * 0.5F,
                               std::min(right - 4.0F - apart * 0.5F - pauseTouch * 0.5F,
                                        (lnx + pax) * 0.5F));
    lnx = mid - apart * 0.5F;
    pax = mid + apart * 0.5F;
  }
  const auto put = [&](ControlId id, float cx, float cy, float w, float h, float minW, float minH,
                       float angle) {
    set(out, id, place(s, tablet, cx, cy, w, h, minW, minH, angle));
  };
  put(ControlId::FlipLeft, lx, fy, fw, fh, touchW, touchH, 12.0F);
  put(ControlId::NudgeLeft, lx, nly, nudge, nudge, nudgeTouch, nudgeTouch, 0.0F);
  put(ControlId::FlipRight, rx, fy, fw, fh, touchW, touchH, -12.0F);
  put(ControlId::NudgeRight, rx, nly, nudge, nudge, nudgeTouch, nudgeTouch, 0.0F);
  put(ControlId::Launch, lnx, lny, launch, launch, launchTouch, launchTouch, 0.0F);
  put(ControlId::Pause, pax, pay, pause, pause, pauseTouch, pauseTouch, 0.0F);
}

// The one row of five along the bottom of an upright screen: what is drawn,
// what is touched, and the space between.
struct Row {
  float flipper, nudge, launch;
  float flipperTouch, nudgeTouch, launchTouch;
  float between;
};

// Gap, then launch, then nudge, then flippers give way until the row is no
// wider than the dock; no picture is taller than the dock less `pad`
// (ui.json fitSingleRowRule, flipperHeightCapFormula).
Row fitRow(Row r, float width, float height, float pad, float flipperShape) noexcept {
  const auto whole = [&r] {
    return 2.0F * (r.flipperTouch + r.nudgeTouch) + r.launchTouch + 4.0F * r.between;
  };
  if (whole() > width) {
    r.between -= std::min(std::max(0.0F, r.between - 1.5F), (whole() - width) / 4.0F);
  }
  if (whole() > width) {
    r.launchTouch -= std::min(std::max(0.0F, r.launchTouch - 48.0F), whole() - width);
    r.launch = std::min(r.launch, r.launchTouch - 2.0F);
  }
  if (whole() > width) {
    r.nudgeTouch -= std::min(std::max(0.0F, r.nudgeTouch - 44.0F), (whole() - width) / 2.0F);
    r.nudge = std::min(r.nudge, r.nudgeTouch);
  }
  if (whole() > width) {
    r.flipperTouch = std::max(
        44.0F, (width - 2.0F * r.nudgeTouch - r.launchTouch - 4.0F * r.between) / 2.0F);
  }
  r.flipper = std::min({r.flipper, r.flipperTouch - 2.0F, (height - pad) / flipperShape});
  r.nudge = std::min({r.nudge, r.nudgeTouch, height - pad});
  r.launch = std::min({r.launch, r.launchTouch, height - pad});
  return r;
}

// Places the row in the dock. nudgeHigh and launchHigh: 0 for the dock's
// height. Returns the width from one flipper picture's edge to the other's.
float placeRow(DesignScreen& out, bool tablet, const Rect& dock, Row row, float pad,
               float nudgeHigh, float launchHigh, const ArtShape& art) noexcept {
  const Surface& s = out.surface;
  row = fitRow(row, dock.w, dock.h, pad, art.flipper);
  const float whole =
      2.0F * (row.flipperTouch + row.nudgeTouch) + row.launchTouch + 4.0F * row.between;
  const float first = dock.x + (dock.w - whole) * 0.5F;
  const float flipper = first + row.flipperTouch * 0.5F;
  const float nudge = first + row.flipperTouch + row.between + row.nudgeTouch * 0.5F;
  const float centre = dock.x + dock.w * 0.5F;
  const float cy = dock.y + dock.h * 0.5F;
  const float high = std::max(44.0F, dock.h);
  const float nh = nudgeHigh > 0.0F ? std::max(44.0F, nudgeHigh) : high;
  const float lh = launchHigh > 0.0F ? std::max(44.0F, launchHigh) : high;
  const float fh = row.flipper * art.flipper;
  const auto put = [&](ControlId id, float cx, float w, float h, float touchW, float touchH,
                       float angle) {
    set(out, id, control(s, tablet, cx, cy, w, h, cx, cy, touchW, touchH, angle));
  };
  const float other = 2.0F * centre - flipper;
  put(ControlId::FlipLeft, flipper, row.flipper, fh, row.flipperTouch, high, 14.0F);
  put(ControlId::FlipRight, other, row.flipper, fh, row.flipperTouch, high, -14.0F);
  put(ControlId::NudgeLeft, nudge, row.nudge, row.nudge, row.nudgeTouch, nh, 0.0F);
  put(ControlId::NudgeRight, 2.0F * centre - nudge, row.nudge, row.nudge, row.nudgeTouch, nh, 0.0F);
  put(ControlId::Launch, centre, row.launch, row.launch, row.launchTouch, lh, 0.0F);
  return other - flipper + row.flipper;
}

// The score bar at `strip`: its windows and words at their shares of it.
void stripParts(DesignScreen& out, const Rect& strip, const SkinMetrics& skin) noexcept {
  out.strip = strip;
  out.score = share(strip, skin.stripScore);
  out.status = share(strip, skin.stripStatus);
  out.corner = strip.h * kStripRadius;
  out.scoreText = line(strip, skin.stripScoreText);
  out.ballText = line(strip, skin.stripBallText);
}

// Pause, in the bar.
void stripPause(DesignScreen& out, bool tablet, const SkinMetrics& skin) noexcept {
  const Rect strip = out.strip;
  const float pause = strip.h * skin.stripPauseSize;
  const float px = strip.x + strip.w * skin.stripPause[0];
  const float py = strip.y + strip.h * skin.stripPause[1];
  const float touch = std::ceil((pause + 2.0F) * 2.0F) / 2.0F;
  const float wideTouch = std::max(46.0F, touch);
  const float highTouch = std::max(44.0F, touch);
  const float ty = std::max(strip.y + highTouch * 0.5F,
                            std::min(strip.y + strip.h - highTouch * 0.5F, py));
  set(out, ControlId::Pause,
      control(out.surface, tablet, px, py, pause, pause, px, ty, wideTouch, highTouch, 0.0F));
}

// Upright screens: the score bar across the top, then the table, then one row
// of the five controls (ui.json uprightDockGeometryRule, hudDeckPlacementRule).
void solveUpright(DesignScreen& out, bool tablet, float aspect, const ArtShape& art,
                  const SkinMetrics& skin) noexcept {
  const Surface& s = out.surface;
  const Rect u = usable(s);
  const float bottom = u.y + u.h;
  const float middle = u.x + u.w * 0.5F;
  const bool square = u.w / u.h >= 0.62F;  // An upright iPad or a squarer window.
  const bool compact = !square && u.h < 720.0F;

  float sw = std::min(u.w, u.w > 680.0F ? 580.0F : u.w);
  float sh = 46.0F;
  float gap = 0.0F;
  if (square) {
    gap = 2.0F;
    if (u.w >= 960.0F) {
      sw = 760.0F;
      sh = 72.0F;
    } else if (u.w >= 700.0F) {
      sw = std::min(u.w - 32.0F, 680.0F);
      sh = 64.0F;
    } else {
      sw = u.w;
      sh = std::max(48.0F, std::min(60.0F, sw / 9.2F));
    }
  } else if (!compact) {
    sh = std::max(50.0F, std::min(60.0F, sw / 7.35F));
    gap = 4.0F;
  }
  const Rect strip{u.x + (u.w - sw) * 0.5F, u.y, sw, sh};
  stripParts(out, strip, skin);

  const float top = strip.y + sh + gap;
  const float side = tablet ? 34.0F : 0.0F;  // Clear of a tablet's corners.
  Rect dock{u.x + side, 0.0F, u.w - 2.0F * side, 0.0F};
  float tw = u.w;
  float th = 0.0F;
  if (square) {
    const bool big = u.w >= 960.0F && u.h >= 800.0F;
    out.mode = ScreenMode::Flanked;
    dock.h = big ? 94.0F : dock.w >= 580.0F && u.h >= 720.0F ? 88.0F : 72.0F;
    dock.y = bottom - dock.h;
    const float room = dock.y - 2.0F - top;
    th = room;
    tw = th * aspect;
    if (tw > u.w * 0.96F) {
      tw = u.w * 0.96F;
      th = tw / aspect;
    }
    out.table = {u.x + (u.w - tw) * 0.5F, top + (room - th) * 0.5F, tw, th};
    Row row{106.0F, 46.0F, 60.0F, 113.0F, 48.0F, 62.0F, 0.0F};
    if (dock.w >= 580.0F) {
      row = big ? Row{162.0F, 54.0F, 76.0F, 172.0F, 56.0F, 82.0F, 0.0F}
                : Row{150.0F, 52.0F, 72.0F, 162.0F, 54.0F, 78.0F, 0.0F};
    }
    const float spread =
        (dock.w - 2.0F * (row.flipperTouch + row.nudgeTouch) - row.launchTouch) / 4.0F;
    row.between = dock.w >= 580.0F
                      ? std::min(big ? 58.0F : 46.0F, std::max(12.0F, spread))
                      : std::min(14.0F, std::max(2.5F, spread));
    const float span = placeRow(out, tablet, dock, row, 6.0F, 0.0F, 0.0F, art);
    const float w = std::min(u.w - 32.0F, span + 60.0F);
    out.deck = {u.x + (u.w - w) * 0.5F, dock.y, w, dock.h};
  } else if (!compact) {
    out.mode = ScreenMode::Docked;
    Row row{104.0F, 44.0F, 54.0F, 107.0F, 44.0F, 56.0F, 2.5F};
    float high = 70.0F;
    if (dock.w >= 438.0F) {
      row = {118.0F, 50.0F, 66.0F, 125.0F, 52.0F, 68.0F, 4.0F};
      high = tablet ? 84.0F : 82.0F;
    } else if (dock.w >= 398.0F) {
      row = {106.0F, 46.0F, 60.0F, 113.0F, 48.0F, 62.0F, 3.0F};
      high = 74.0F;
    } else if (dock.w >= 388.0F) {
      row = {104.0F, 45.0F, 58.0F, 111.0F, 46.5F, 60.0F, 3.0F};
      high = 72.0F;
    }
    const float needed = std::max(high + 32.0F, row.launch + 44.0F) + 6.0F;
    const float most = std::max(200.0F, bottom - top - needed);
    th = tw / aspect;
    if (th > most) {
      th = most;
      tw = th * aspect;
    }
    out.table = {u.x + (u.w - tw) * 0.5F, top, tw, th};
    const float end = top + th;
    const float spare = bottom - end;
    dock.h = std::min(spare - 4.0F, high);
    dock.y = end + (spare - dock.h) * 0.5F;
    const float launch = row.launch;
    const float span =
        placeRow(out, tablet, dock, row, 4.0F, row.nudgeTouch, row.launchTouch, art);
    const float w = tablet ? std::min(u.w - 16.0F, span + 60.0F) : u.w;
    const float h = std::min(spare - 6.0F, std::max(dock.h + 32.0F, launch + 44.0F));
    out.deck = {middle - w * 0.5F,
                std::max(end + 2.0F, std::min(bottom - h, dock.y + dock.h * 0.5F - h * 0.5F)), w, h};
  } else {
    out.mode = ScreenMode::Overlay;
    th = bottom - 64.0F - 2.0F - top;
    tw = th * aspect;
    if (tw > u.w) {
      tw = u.w;
      th = tw / aspect;
    }
    out.table = {u.x + (u.w - tw) * 0.5F, top, tw, th};
    const float end = top + th;
    const float spare = bottom - end;
    float deckY = 0.0F;
    float deckH = 0.0F;
    if (spare >= 74.0F) {
      dock.h = 72.0F;
      dock.y = end + (spare - dock.h) * 0.5F;
      deckH = std::min(spare - 4.0F, dock.h + 18.0F);
      deckY = std::max(end + 2.0F, std::min(bottom - deckH, dock.y + dock.h * 0.5F - deckH * 0.5F));
    } else {
      dock.h = 64.0F;
      dock.y = bottom - dock.h;
      deckY = dock.y;
      deckH = dock.h;
    }
    const bool wide = dock.w >= 380.0F;
    const Row row{wide ? 108.0F : 104.0F, 44.0F, 54.0F, wide ? 111.0F : 107.0F, 44.0F, 56.0F, 2.5F};
    (void)placeRow(out, tablet, dock, row, 4.0F, 46.0F, 56.0F, art);
    out.deck = {u.x, deckY, u.w, deckH};
  }

  stripPause(out, tablet, skin);
}

// A wide screen too small for the backbox (compact_landscape_strip): the score
// bar across the top, the table the rest of the height, and a pod at each side:
// flip and nudge on the left; launch, nudge and flip on the right.
void solveStrip(DesignScreen& out, bool tablet, float aspect, const ArtShape& art,
                const SkinMetrics& skin) noexcept {
  const Surface& s = out.surface;
  const Rect u = usable(s);
  const float right = u.x + u.w;
  const float bottom = u.y + u.h;
  out.mode = ScreenMode::Strip;
  const float sw = std::min(u.w - 16.0F, 680.0F);
  const float sh = std::max(46.0F, std::min(56.0F, sw / 12.2F));
  const Rect strip{u.x + (u.w - sw) * 0.5F, u.y, sw, sh};
  stripParts(out, strip, skin);
  const float under = strip.y + sh;

  const float flipperPref = std::min(116.0F, std::max(92.0F, u.w * 0.145F));
  const float leastWing = std::max(flipperPref + 16.0F, 114.0F);
  const float high = std::max(200.0F, u.h - sh - 2.0F - 2.0F);
  float th = high;
  float tw = th * aspect;
  const float widest = std::max(200.0F, u.w - 2.0F * leastWing - 12.0F);
  if (tw > widest) {
    tw = widest;
    th = tw / aspect;
  }
  out.table = {u.x + (u.w - tw) * 0.5F, under + 2.0F + (high - th) * 0.5F, tw, th};
  const float wing = (u.w - tw) * 0.5F;

  const float fw = std::min(flipperPref, wing - 16.0F);
  const float fh = fw * art.flipper;
  const float touchW = std::max(92.0F, fw + 2.0F);
  const float touchH = std::max(56.0F, fh + 2.0F);
  const float nudge = std::min({52.0F, std::max(44.0F, fw * 0.44F), wing - 16.0F});
  const float nudgeTouch = std::max(44.0F, nudge + 1.0F);
  const float launch = std::min({60.0F, std::max(48.0F, fw * 0.52F), wing - 16.0F});
  const float launchTouch = std::max(48.0F, launch + 1.0F);

  // The pods stand near the screen's edges, where the thumbs are.
  const float pod = std::min(wing - 8.0F, fw + 24.0F);
  const float inset = std::min(wing * 0.5F, pod * 0.5F + 12.0F);
  float lx = std::max(u.x + std::max(touchW * 0.5F + 4.0F, pod * 0.5F + 4.0F), u.x + inset);
  if (lx + pod * 0.5F > out.table.x - 4.0F) {
    lx = u.x + wing * 0.5F;
  }
  const float rx = right - (lx - u.x);
  const float clear = tablet ? std::max(34.0F, s.safeBottom + 6.0F) : 12.0F;
  const float fy = std::min(bottom - touchH * 0.5F - 4.0F, s.height - clear - touchH * 0.5F);
  const float ny = fy - std::max(54.5F + nudgeTouch * 0.5F,
                                 touchH * 0.5F + nudgeTouch * 0.5F + 10.0F);
  float lny = ny - nudgeTouch * 0.5F - launchTouch * 0.5F - 14.0F;
  if (lny - launchTouch * 0.5F < under + 10.0F) {
    lny = std::max(under + 6.0F + launchTouch * 0.5F,
                   ny - nudgeTouch * 0.5F - launchTouch * 0.5F - 4.0F);
  }
  const float end = std::min(bottom - 4.0F, fy + fh * 0.5F + 12.0F);
  const float leftTop = std::max(under + 4.0F, ny - nudge * 0.5F - 10.0F);
  const float rightTop = std::max(under + 4.0F, lny - launch * 0.5F - 10.0F);
  out.deck = {std::max(u.x + 4.0F, std::min(out.table.x - 4.0F - pod, lx - pod * 0.5F)), leftTop,
              pod, std::max(80.0F, end - leftTop)};
  out.deckRight = {std::max(out.table.x + tw + 4.0F,
                            std::min(right - 4.0F - pod, rx - pod * 0.5F)),
                   rightTop, pod, std::max(120.0F, end - rightTop)};

  const auto put = [&](ControlId id, float cx, float cy, float w, float h, float minW, float minH,
                       float angle) {
    set(out, id, place(s, tablet, cx, cy, w, h, minW, minH, angle));
  };
  put(ControlId::FlipLeft, lx, fy, fw, fh, touchW, touchH, 12.0F);
  put(ControlId::NudgeLeft, lx, ny, nudge, nudge, nudgeTouch, nudgeTouch, 0.0F);
  put(ControlId::FlipRight, rx, fy, fw, fh, touchW, touchH, -12.0F);
  put(ControlId::NudgeRight, rx, ny, nudge, nudge, nudgeTouch, nudgeTouch, 0.0F);
  put(ControlId::Launch, rx, lny, launch, launch, launchTouch, launchTouch, 0.0F);
  stripPause(out, tablet, skin);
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

namespace {

void idleOf(const Json& v, IdleHints& hints) {
  const auto words = [](const Json& from, std::string& into) {
    if (!from.string().empty()) {
      into = from.string();
    }
  };
  const auto seconds = [](const Json& from, float& into) {
    into = std::clamp(static_cast<float>(from.number(static_cast<double>(into))), 0.5F, 60.0F);
  };
  const auto colour = [](const Json& from, Tone& into) {
    if (from.items().size() == 3) {
      const auto part = [&from](std::size_t i) {
        return static_cast<std::uint8_t>(std::clamp(from.items()[i].number(), 0.0, 255.0));
      };
      into = {part(0), part(1), part(2)};
    }
  };
  seconds(v["showAfterIdleAtPlungerSec"], hints.after);
  words(v["touch"]["line1"], hints.touch[0]);
  words(v["touch"]["line2"], hints.touch[1]);
  words(v["desktop"]["line1"], hints.desktop[0]);
  words(v["desktop"]["line2"], hints.desktop[1]);
  const Json& strip = v["phoneStrip"];
  if (strip["alternatingLeftBay"].items().size() == 2) {
    words(strip["alternatingLeftBay"].items()[0], hints.strip[0]);
    words(strip["alternatingLeftBay"].items()[1], hints.strip[1]);
  }
  seconds(strip["alternateEverySec"], hints.every);
  words(strip["rightBay"], hints.stripBadge);
  colour(strip["leftBayColorRgb"], hints.stripColour);
  colour(strip["rightBayColorRgb"], hints.stripBadgeColour);
}

void countUpOf(const Json& v, CountUp& into) {
  into.enabled = v["enabled"].isNull() || v["enabled"].boolean();
  into.every = std::clamp(
      static_cast<float>(v["minDisplayUpdateIntervalSec"].number(static_cast<double>(into.every))),
      0.0F, 1.0F);
  into.snap = v["snapImmediatelyWhenDeltaBelow"].number(into.snap);
  const auto& tiers = v["tiers"].items();
  for (std::size_t i = 0; i < into.tiers.size() && i < tiers.size(); ++i) {
    CountUp::Tier& tier = into.tiers[i];
    tier.most = tiers[i]["maxDelta"].number(1.0e18);  // null: any more.
    tier.seconds = std::clamp(
        static_cast<float>(tiers[i]["durationSec"].number(static_cast<double>(tier.seconds))), 0.0F,
        5.0F);
    tier.peak = std::clamp(
        static_cast<float>(tiers[i]["scalePeak"].number(static_cast<double>(tier.peak))), 1.0F,
        3.0F);
  }
}

}  // namespace

void ScoreRoll::reset(std::uint64_t score) noexcept {
  shown_ = from_ = to_ = static_cast<double>(score);
  age_ = lasts_ = 0.0;
  scale_ = 1.0F;
}

void ScoreRoll::advance(std::uint64_t score, double seconds, bool atOnce, bool still,
                        const CountUp& how) noexcept {
  const auto target = static_cast<double>(score);
  if (atOnce || still || !how.enabled || target < shown_) {
    reset(score);
    return;
  }
  // A new award is counted to from the number shown now.
  if (target != to_) {
    const CountUp::Tier* tier = &how.tiers.back();
    for (const CountUp::Tier& t : how.tiers) {
      if (target - shown_ <= t.most) {
        tier = &t;
        break;
      }
    }
    from_ = shown_;
    to_ = target;
    age_ = 0.0;
    lasts_ = static_cast<double>(tier->seconds);
    peak_ = tier->peak;
  }
  const double passed = std::clamp(seconds, 0.0, 0.1);
  age_ += passed;
  since_ += passed;
  const auto done = [this](double age) {
    return age >= lasts_ ? 1.0F : eased(Ease::OutQuart, static_cast<float>(age / lasts_));
  };
  scale_ = 1.0F + (peak_ - 1.0F) * (1.0F - done(age_));
  if (shown_ == target || since_ < static_cast<double>(how.every)) {
    return;
  }
  // A change goes as far as the count gets until the next one.
  const float u = target - shown_ < how.snap ? 1.0F : done(age_ + static_cast<double>(how.every));
  shown_ = u >= 1.0F ? target : std::floor(from_ + (target - from_) * static_cast<double>(u));
  since_ = 0.0;
}

std::optional<InterfaceDesign> parseInterface(std::string_view json, std::string_view table) {
  const auto root = Json::parse(json);
  if (!root) {
    return std::nullopt;
  }
  InterfaceDesign design;
  const Json& skin = (*root)["tableSkins"][table.empty() ? std::string_view("abyss_carnival") : table];
  design.skin = skinOf(skin);
  design.aspect = static_cast<float>(
      skin["playfieldAspectRatio"].number(static_cast<double>(design.aspect)));
  const Json& own = skin["layouts"];
  for (const auto& [name, value] : (own.isObject() && !table.empty() ? own : (*root)["layouts"])
                                       .members()) {
    if (const auto mode = modeOf(value["mode"].string())) {
      DesignScreen s = screenOf(value, *mode);
      s.tablet = name.starts_with("ipad");
      if (s.surface.width > 0.0F && s.surface.height > 0.0F && s.table.w > 0.0F) {
        design.screens.push_back(s);
      }
    }
  }
  idleOf((*root)["idleHints"], design.idle);
  countUpOf((*root)["scoreCountUp"], design.countUp);
  if (design.screens.empty()) {
    return std::nullopt;
  }
  return design;
}

DesignScreen solve(const Surface& surface, screen::Idiom idiom, bool tablet, float tableWidth,
                   float tableHeight, const ArtShape& art, const SkinMetrics& skin) noexcept {
  DesignScreen out;
  out.surface = surface;
  out.tablet = tablet;
  const float aspect = std::max(1.0F, tableWidth) / std::max(1.0F, tableHeight);
  const Rect u = usable(surface);
  const bool keys = idiom == screen::Idiom::Desktop;
  if (keys || (u.w / u.h >= 1.05F && u.w >= kLandscapeLeastWidth &&
               u.h >= kLandscapeLeastHeight)) {
    solveWide(out, keys, tablet, aspect, art, skin);
  } else if (u.w >= kStripLeastWidth && u.w / u.h >= 0.90F) {
    solveStrip(out, tablet, aspect, art, skin);
  } else {
    solveUpright(out, tablet, aspect, art, skin);
  }
  return out;
}

DesignScreen arrange(const InterfaceDesign& design, const Surface& given, screen::Idiom idiom,
                     float tableWidth, float tableHeight, bool tablet,
                     const ArtShape& art) noexcept {
  // A desktop window has no insets of its own, and the design keeps a margin
  // free on every side of it.
  Surface surface = given;
  if (idiom == screen::Idiom::Desktop) {
    for (const DesignScreen& s : design.screens) {
      if (s.mode == ScreenMode::Desktop) {
        surface.safeTop = std::max(surface.safeTop, s.surface.safeTop);
        surface.safeBottom = std::max(surface.safeBottom, s.surface.safeBottom);
        surface.safeLeft = std::max(surface.safeLeft, s.surface.safeLeft);
        surface.safeRight = std::max(surface.safeRight, s.surface.safeRight);
        break;
      }
    }
  }
  for (const DesignScreen& s : design.screens) {
    if (same(s.surface, surface) &&
        (s.mode == ScreenMode::Desktop) == (idiom == screen::Idiom::Desktop)) {
      DesignScreen out = s;
      out.table = fit(s.table, std::max(1.0F, tableWidth), std::max(1.0F, tableHeight));
      return out;
    }
  }
  return solve(surface, idiom, tablet, tableWidth, tableHeight, art, design.skin);
}

DesignScreen arrange(const InterfaceDesign& design, const Surface& surface, screen::Idiom idiom,
                     bool tablet, const ArtShape& art) noexcept {
  // The shape as a size: the solver takes nothing under 1 for a side.
  constexpr float kHigh = 1000.0F;
  return arrange(design, surface, idiom, design.aspect * kHigh, kHigh, tablet, art);
}

}  // namespace pinball::pack
