#include "core/pack/TouchGuide.hpp"

#include <algorithm>
#include <cmath>
#include <initializer_list>
#include <numbers>
#include <string>
#include <string_view>

namespace pinball::pack {

namespace {

using screen::Rect;
using Colour = std::array<std::uint8_t, 3>;

constexpr Colour kTitle{255, 240, 155};
constexpr Colour kLeft{150, 248, 255};
constexpr Colour kRight{255, 175, 240};
constexpr Colour kNudge{225, 245, 255};
constexpr Colour kPause{255, 210, 245};
constexpr Colour kLaunch{255, 238, 150};
constexpr Colour kPrompt{255, 245, 170};
constexpr Colour kFrame{255, 224, 120};

float right(const Rect& r) noexcept { return r.x + r.w; }
float bottom(const Rect& r) noexcept { return r.y + r.h; }
float middleX(const Rect& r) noexcept { return r.x + r.w * 0.5F; }

// Builds the page, element by element, from the designed one's.
class Guide {
 public:
  explicit Guide(const MenuPage& look) : look_(look) { page_.music = look.music; }

  // The designed element so named, at `r`, with no words yet.
  MenuElement& add(std::string_view id, const Rect& r) {
    MenuElement e;
    for (const MenuElement& from : look_.elements) {
      if (from.id == id) {
        e = from;
        break;
      }
    }
    e.id = std::string(id);
    e.rect = r;
    e.touch = r;
    e.texts.clear();
    e.cut.clear();
    e.frames.clear();
    e.stem = {};
    page_.elements.push_back(std::move(e));
    return page_.elements.back();
  }

  static void words(MenuElement& e, const Rect& r, const char* font, float size,
                    std::string_view text, Colour colour) {
    MenuText t;
    t.rect = r;
    t.font = font;
    t.size = size;
    t.colour = colour;
    t.words = std::string(text);
    t.lineHeight = size * 1.32F;
    e.texts.push_back(std::move(t));
  }

  // A plaque with one line, or with two.
  MenuElement& plaque(std::string_view id, const Rect& r, const char* font, float size,
                      std::string_view text, Colour colour, float inset) {
    MenuElement& e = add(id, r);
    words(e, {r.x + r.w * inset, r.y + r.h * 0.37F, r.w * (1.0F - 2.0F * inset), r.h * 0.40F}, font,
          size, text, colour);
    return e;
  }
  MenuElement& plaque(std::string_view id, const Rect& r, float size, std::string_view first,
                      std::string_view second, Colour colour, float inset) {
    MenuElement& e = add(id, r);
    const float x = r.x + r.w * inset;
    const float w = r.w * (1.0F - 2.0F * inset);
    words(e, {x, r.y + r.h * 0.365F, w, r.h * 0.195F}, "body_ice", size, first, colour);
    words(e, {x, r.y + r.h * 0.575F, w, r.h * 0.195F}, "body_ice", size, second, colour);
    return e;
  }

  MenuPage take() { return std::move(page_); }

 private:
  const MenuPage& look_;
  MenuPage page_;
};

// The lit frame about a NUDGE button, which wins a touch in a flipper's zone.
MenuFrame frameOf(const Rect& button) noexcept {
  return {{button.x - 1.0F, button.y - 1.0F, button.w + 2.0F, button.h + 2.0F},
          kFrame,
          0.92F,
          2.0F,
          7.0F};
}

}  // namespace

MenuPage touchGuide(const DesignScreen& where, const MenuPage& look) {
  const screen::Surface& s = where.surface;
  const float ux0 = s.safeLeft;
  const float uy0 = s.safeTop;
  const float ux1 = s.width - s.safeRight;
  const float uy1 = s.height - s.safeBottom;
  const float uw = ux1 - ux0;
  const bool ipad = where.tablet;
  const bool sideways = where.mode == ScreenMode::Landscape || where.mode == ScreenMode::Strip;
  const bool strip = where.mode == ScreenMode::Strip;

  const DesignControl& flipL = where.control(ControlId::FlipLeft);
  const DesignControl& flipR = where.control(ControlId::FlipRight);
  const Rect pa = where.control(ControlId::Pause).touch;
  const Rect nl = where.control(ControlId::NudgeLeft).touch;
  const Rect nr = where.control(ControlId::NudgeRight).touch;
  const Rect ln = where.control(ControlId::Launch).touch;
  const Rect fl = flipL.touch;
  const Rect fr = flipR.touch;
  const float splitL = std::min(ux0 + uw * 0.5F, s.width * 0.5F);
  const float splitR = std::max(ux0 + uw * 0.5F, s.width * 0.5F);

  // A flipper's zone: its drawn button, 24 points above it and toward the
  // middle, to the bottom of the screen.
  const auto zone = [&](const DesignControl& c, bool left) {
    const float angle = std::abs(c.angle) * std::numbers::pi_v<float> / 180.0F;
    const float bw = c.art.w * std::cos(angle) + c.art.h * std::sin(angle);
    const float bh = c.art.w * std::sin(angle) + c.art.h * std::cos(angle);
    const float cx = c.art.x + c.art.w * 0.5F;
    const float cy = c.art.y + c.art.h * 0.5F;
    const float top = std::max(uy0 + 160.0F, cy - bh * 0.5F - 24.0F);
    const float x0 = left ? ux0 : std::max(splitR + 2.0F, cx - bw * 0.5F - 24.0F);
    const float x1 = left ? std::min(splitL - 2.0F, cx + bw * 0.5F + 24.0F) : ux1;
    return Rect{x0, top, std::max(80.0F, x1 - x0), std::max(56.0F, uy1 - top)};
  };
  Rect zl = zone(flipL, true);
  Rect zr = zone(flipR, false);
  // Each stops clear of the NUDGE button on its side.
  const auto under = [&](Rect& z, const Rect& button) {
    if (bottom(button) + 4.0F > z.y) {
      z.y = bottom(button) + 4.0F;
      z.h = std::max(56.0F, uy1 - z.y);
    }
  };
  if (sideways) {
    under(zl, nl);
    if (right(nr) <= fr.x + 4.0F) {
      if (right(nr) + 4.0F > zr.x) {
        zr.x = right(nr) + 4.0F;
        zr.w = std::max(80.0F, ux1 - zr.x);
      }
    } else {
      under(zr, nr);
    }
  } else {
    if (right(zl) > nl.x - 3.0F) {
      zl.w = std::max(80.0F, nl.x - 3.0F - zl.x);
    }
    if (zr.x < right(nr) + 3.0F) {
      zr.x = right(nr) + 3.0F;
      zr.w = std::max(80.0F, ux1 - zr.x);
    }
  }

  Guide g(look);
  const auto veilAndZones = [&] {
    g.add("dim_veil", {0.0F, 0.0F, s.width, s.height});
    g.add("zone_left", zl).frames = {frameOf(nl)};
    g.add("zone_right", zr).frames = {frameOf(nr)};
  };
  const auto header = [&](const Rect& r) {
    g.plaque("guide_header", r, "arcade_cyan", 14.0F, "TOUCH CONTROLS", kTitle, 0.15F);
  };
  const auto flippers = [&](const Rect& l, const Rect& r, float size) {
    g.plaque("callout_left_flip", l, size, "LEFT FLIPPER:", "HOLD BOTTOM LEFT", kLeft, 0.13F);
    g.plaque("callout_right_flip", r, size, "RIGHT FLIPPER:", "HOLD BOTTOM RIGHT", kRight, 0.13F);
  };

  float promptWide = 0.0F;
  float headerY = 0.0F;
  if (sideways) {
    const float headerWide = std::min(uw * 0.42F, 340.0F);
    Rect pause{};
    headerY = uy0 + 8.0F;
    if (strip) {
      pause.w = std::min(uw * 0.34F, 196.0F);
      pause.h = 46.0F;
      pause.x = std::max(ux0 + 8.0F, std::min(ux1 - pause.w - 8.0F, middleX(pa) - pause.w * 0.5F));
      pause.y = bottom(pa) + 6.0F;
      headerY = bottom(pause) + 6.0F;
    }
    promptWide = std::min(uw * 0.40F, 320.0F);
    veilAndZones();
    header({ux0 + (uw - headerWide) * 0.5F, headerY, headerWide, 50.0F});

    const float most = std::max(144.0F, ((zr.x - right(zl)) - 24.0F) * 0.5F);
    const float fw = std::min(most, s.width >= 1100.0F ? 216.0F : 206.0F);
    const float fh = s.width >= 1100.0F ? 84.0F : 76.0F;
    const float fy = std::min(uy1 - fh - (ipad ? 16.0F : 6.0F), zl.y + (zl.h - fh) * 0.5F);
    flippers({right(zl) + 8.0F, fy, fw, fh}, {zr.x - fw - 8.0F, fy, fw, fh},
             fw >= 210.0F   ? 12.2F
             : fw >= 180.0F ? 11.4F
                            : 10.6F);

    constexpr float ncW = 136.0F;
    constexpr float ncH = 48.0F;
    g.plaque("callout_nudge_l",
             {std::max(ux0 + 6.0F, middleX(nl) - ncW * 0.5F), nl.y - ncH - 8.0F, ncW, ncH},
             "body_ice", 12.5F, "NUDGE", kNudge, 0.14F);
    if (!strip) {
      pause.w = 196.0F;
      pause.h = 48.0F;
      pause.x = std::min(ux1 - pause.w - 6.0F, middleX(pa) - pause.w * 0.5F);
      pause.y = pa.y - pause.h - 8.0F;
    }
    g.plaque("callout_pause", pause, "body_ice", 12.0F, "PAUSE & MENU", kPause, 0.14F);

    const float nrX = std::max(splitR + 12.0F, nr.x - ncW - 8.0F);
    const float lowest = std::min(fy - ncH - 6.0F, nr.y + (nr.h - ncH) * 0.5F);
    float nrY = lowest;
    Rect launch{0.0F, 0.0F, std::min(182.0F, std::max(142.0F, ln.x - splitR - 20.0F)), 50.0F};
    launch.x = std::max(splitR + 12.0F, ln.x - launch.w - 8.0F);
    launch.y = ln.y + (ln.h - launch.h) * 0.5F;
    if (strip) {
      launch.y = std::min(nrY - launch.h - 6.0F, launch.y);
    } else if (nrY < bottom(launch) + 6.0F && nrX < right(launch) + 6.0F) {
      nrY = std::max(bottom(launch) + 6.0F, lowest);
    }
    g.plaque("callout_launch", launch, "body_ice", 12.0F, "HOLD LAUNCH", kLaunch, 0.13F);
    g.plaque("callout_nudge_r", {nrX, nrY, ncW, ncH}, "body_ice", 12.5F, "NUDGE", kNudge, 0.14F);
  } else {
    const bool wideTablet = ipad && uw >= 680.0F;
    const float pad = wideTablet ? 24.0F : 14.0F;
    Rect pause{0.0F, bottom(pa) + 6.0F, std::min(uw * 0.60F, 240.0F), 48.0F};
    pause.x = std::max(ux0 + 8.0F, std::min(ux1 - pause.w - 8.0F, middleX(pa) - pause.w * 0.5F));
    const float headerWide = std::min(uw - pad * 2.0F, 340.0F);
    headerY = bottom(pause) + 6.0F;
    promptWide = std::min(uw - pad * 2.0F, 320.0F);
    veilAndZones();
    g.plaque("callout_pause", pause, "body_ice", wideTablet ? 13.0F : 12.0F, "PAUSE & MENU", kPause,
             0.14F);
    header({ux0 + (uw - headerWide) * 0.5F, headerY, headerWide, 50.0F});

    const auto centre = [](const DesignControl& c) { return c.art.x + c.art.w * 0.5F; };
    const float nlX = centre(where.control(ControlId::NudgeLeft));
    const float nrX = centre(where.control(ControlId::NudgeRight));
    const DesignControl& launcher = where.control(ControlId::Launch);
    const float lnX = centre(launcher);
    Rect left{};
    Rect rite{};
    Rect launch{};
    float nudgeW = 0.0F;
    float nudgeH = 0.0F;
    float nudgeY = 0.0F;
    float nudgeSize = 0.0F;
    float launchSize = 0.0F;
    float flipSize = 0.0F;
    bool stem = false;
    if (wideTablet) {
      const float dockTop = std::min({nl.y, nr.y, ln.y, fl.y, fr.y});
      const float apart = std::max(60.0F, lnX - nlX);
      const bool big = uw >= 960.0F;
      nudgeW = big ? std::min(104.0F, apart - 6.0F) : std::min(92.0F, apart - 4.0F);
      nudgeH = big ? 52.0F : 48.0F;
      nudgeSize = big ? 13.0F : 12.0F;
      launch.w = big ? std::min(136.0F, 2.0F * (apart - nudgeW * 0.5F - 6.0F))
                     : std::min(118.0F, std::max(84.0F, 2.0F * (apart - nudgeW * 0.5F - 4.0F)));
      launch.h = big ? 58.0F : 56.0F;
      launchSize = big ? 12.8F : 11.8F;
      flipSize = big ? 14.2F : 12.0F;
      const float fh = big ? 96.0F : 86.0F;
      const float fw =
          std::min(big ? 266.0F : 216.0F, std::max(168.0F, nlX - nudgeW * 0.5F - ux0 - 14.0F));
      const float fy = std::min(zl.y, dockTop) - fh - 6.0F;
      left = {std::max(ux0 + 6.0F, nlX - nudgeW * 0.5F - fw - 6.0F), fy, fw, fh};
      rite = {std::min(ux1 - fw - 6.0F, nrX + nudgeW * 0.5F + 6.0F), fy, fw, fh};
      nudgeY = dockTop - nudgeH - 6.0F;
      launch.y = dockTop - launch.h - 6.0F;
    } else {
      // One row of controls: the plates stack above it.
      const bool tall = where.mode == ScreenMode::Docked;
      const bool widest = tall && uw >= 430.0F;
      const float artTop = std::min({nl.y, nr.y, launcher.art.y});
      nudgeW = widest ? 94.0F : tall ? 90.0F : 88.0F;
      nudgeH = tall ? 34.0F : 33.0F;
      nudgeSize = widest ? 11.8F : tall ? 11.4F : 11.2F;
      nudgeY = artTop - nudgeH - 2.0F;
      launch.w = widest ? 188.0F : tall ? 174.0F : 166.0F;
      launch.h = tall ? 34.0F : 33.0F;
      launchSize = nudgeSize;
      launch.y = nudgeY - launch.h - 2.0F;
      stem = true;
      const float fw = std::min((uw - 14.0F) * 0.5F, ipad ? 224.0F : 208.0F);
      const float fh = ipad ? 88.0F : tall && uw >= 400.0F ? 84.0F : tall ? 80.0F : 74.0F;
      flipSize = ipad ? 12.2F : fw >= 190.0F ? 11.4F : 10.6F;
      left = {ux0 + 4.0F, launch.y - fh - 2.0F, fw, fh};
      rite = {ux1 - fw - 4.0F, launch.y - fh - 2.0F, fw, fh};
    }
    launch.x = lnX - launch.w * 0.5F;
    MenuElement& plate =
        wideTablet
            ? g.plaque("callout_launch", launch, launchSize, "HOLD", "LAUNCH", kLaunch, 0.12F)
            : g.plaque("callout_launch", launch, "body_ice", launchSize,
                       launch.w >= 184.0F ? "HOLD TO LAUNCH" : "HOLD LAUNCH", kLaunch, 0.12F);
    if (stem) {
      plate.stem = {static_cast<float>(kLaunch[0]), 226.0F, 120.0F, ln.y};
    }
    g.plaque("callout_nudge_l", {nlX - nudgeW * 0.5F, nudgeY, nudgeW, nudgeH}, "body_ice",
             nudgeSize, "NUDGE", kNudge, 0.13F);
    g.plaque("callout_nudge_r", {nrX - nudgeW * 0.5F, nudgeY, nudgeW, nudgeH}, "body_ice",
             nudgeSize, "NUDGE", kNudge, 0.13F);
    flippers(left, rite, flipSize);
  }

  const Rect prompt{ux0 + (uw - promptWide) * 0.5F, headerY + 54.0F, promptWide, 38.0F};
  MenuElement& dismiss = g.add("dismiss_prompt", prompt);
  Guide::words(dismiss, {prompt.x + 16.0F, prompt.y + 9.0F, prompt.w - 32.0F, 20.0F}, "arcade_cyan",
               12.0F, "TAP ANYWHERE TO PLAY", kPrompt);
  // What is said names where Pause is.
  constexpr std::string_view kBar = "IN THE TOP RIGHT BAR";
  constexpr std::string_view kPanel = "ON THE LOWER RIGHT PANEL";
  const std::string_view here = where.mode == ScreenMode::Landscape ? kPanel : kBar;
  for (const std::string_view other : {kBar, kPanel}) {
    if (const auto at = dismiss.say.find(other); at != std::string::npos) {
      dismiss.say.replace(at, other.size(), here);
      break;
    }
  }
  return g.take();
}

screen::Rect savedPill(const screen::Rect& card, const screen::Rect& hero,
                       const screen::Rect& usable, float navTop) noexcept {
  // The side of the card the hero does not cover, on the usable screen.
  const bool left = middleX(card) < middleX(hero);
  const float x0 = std::max({card.x, usable.x, left ? card.x : right(hero)});
  const float x1 = std::min({right(card), right(usable), left ? hero.x : right(card)});
  const float clear = x1 - x0;
  const float wide = std::min(clear - 8.0F, std::clamp(card.w * 0.30F, 54.0F, 92.0F));
  if (wide <= 0.0F) {
    return {};
  }
  const float high = std::clamp(wide * 0.36F, 20.0F, 26.0F);
  const float y =
      std::min(card.y + (clear >= 120.0F ? 0.145F : 0.175F) * card.h, navTop - 8.0F - high);
  return {x0 + (clear - wide) * 0.5F, y, wide, high};
}

}  // namespace pinball::pack
