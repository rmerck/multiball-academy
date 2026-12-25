// The menus' lights and flourishes (ui.json motion, fxScaleReferenceRule: each
// effect's size is its own element's, and scale 1 is that size).
#include <algorithm>
#include <array>
#include <cmath>
#include <numbers>
#include <string>

#include "core/pack/Interface.hpp"

#include "platform/MenuEase.hpp"
#include "platform/MenuFit.hpp"
#include "platform/Menus.hpp"
#include "platform/PackSkin.hpp"
#include "platform/Reduced.hpp"

namespace pinball {

namespace {

constexpr float kTau = 2.0F * std::numbers::pi_v<float>;
constexpr std::string_view kSheet = "menu_fx.png";
constexpr std::string_view kLum = "fx_lum";
// title_ambient.periodic_logo_sheen, crest_glint_twinkle, neon_tube_breath.
constexpr double kAmbientFrom = 0.45;
constexpr double kAmbientLoop = 6.0;
constexpr std::array<std::uint8_t, 3> kLogoNeon{46, 195, 255};
constexpr std::array<std::uint8_t, 3> kCrest{255, 245, 190};
constexpr std::array<std::uint8_t, 3> kGold{255, 224, 90};
constexpr std::array<std::uint8_t, 3> kTabGlint{160, 248, 255};
constexpr std::array<std::uint8_t, 3> kFlare{255, 240, 170};

bool mainScreen(std::string_view name) {
  return name.starts_with("title") || name.starts_with("table_select");
}

}  // namespace

void Menus::fx(SDL_Renderer* renderer, Fx sprite, float cx, float cy, float w, float h,
               float alpha, const Rgb* tint, double angle, bool flip) const {
  if (alpha <= 0.0F || w <= 0.0F || h <= 0.0F) {
    return;
  }
  const int cell = static_cast<int>(sprite);
  const SDL_FRect to{cx - w * 0.5F, cy - h * 0.5F, w, h};
  const auto draw = [&](std::string_view sheet, Rgb colour) {
    SDL_Texture* const art = picture(sheet);
    float sw = 0.0F;
    float sh = 0.0F;
    if (art == nullptr || !SDL_GetTextureSize(art, &sw, &sh)) {
      return;
    }
    const float cw = sw / 3.0F;
    const float ch = sh / 2.0F;
    const SDL_FRect from{cw * static_cast<float>(cell % 3), ch * static_cast<float>(cell / 3), cw,
                         ch};
    SDL_SetTextureBlendMode(art, SDL_BLENDMODE_ADD);
    SDL_SetTextureColorMod(art, colour[0], colour[1], colour[2]);
    SDL_SetTextureAlphaModFloat(art, std::min(1.0F, alpha));
    renderPictureRotated(renderer, art, &from, &to, angle, nullptr,
                         flip ? SDL_FLIP_HORIZONTAL : SDL_FLIP_NONE);
    SDL_SetTextureColorMod(art, 255, 255, 255);
    SDL_SetTextureAlphaModFloat(art, 1.0F);
    SDL_SetTextureBlendMode(art, SDL_BLENDMODE_BLEND);
  };
  if (tint == nullptr) {
    draw(kSheet, {255, 255, 255});
    return;
  }
  // The design's tint: the light's brightness in the colour, and a quarter of
  // the light as it was.
  draw(kLum, *tint);
  draw(kSheet, {64, 64, 64});
}

std::array<Menus::Rgb, 3> Menus::theme(std::string_view id) const {
  const Info* const i = info(id);
  return i != nullptr ? i->theme
                      : std::array<Rgb, 3>{{{0, 240, 255}, {255, 58, 216}, {110, 255, 232}}};
}

// title_ambient.ambient_sparkle_motes: eight, rising slowly.
void Menus::drawMotes(SDL_Renderer* renderer, float alpha) const {
  if (reduceMotion_ || tableCount() == 0) {
    return;
  }
  struct Mote {
    float x, y, phase, size, peak;
  };
  static constexpr std::array<Mote, 8> kMotes{{{0.10F, 0.28F, 0.000F, 0.036F, 0.46F},
                                               {0.90F, 0.30F, 0.125F, 0.042F, 0.50F},
                                               {0.14F, 0.52F, 0.250F, 0.034F, 0.42F},
                                               {0.86F, 0.54F, 0.375F, 0.048F, 0.52F},
                                               {0.09F, 0.72F, 0.500F, 0.040F, 0.44F},
                                               {0.91F, 0.70F, 0.625F, 0.035F, 0.48F},
                                               {0.22F, 0.20F, 0.750F, 0.032F, 0.40F},
                                               {0.78F, 0.22F, 0.875F, 0.044F, 0.54F}}};
  const float left = surface_.safeLeft;
  const float top = surface_.safeTop;
  const float wide = surface_.width - left - surface_.safeRight;
  const float tall = surface_.height - top - surface_.safeBottom;
  const auto colours = theme(selected());
  for (std::size_t n = 0; n < kMotes.size(); ++n) {
    const Mote& m = kMotes[n];
    const auto u = static_cast<float>(std::fmod(time_ / 3.2 + static_cast<double>(m.phase), 1.0));
    const float side = m.size * std::min(wide, tall);
    fx(renderer, Fx::Spark, left + (m.x + 0.012F * std::sin(u * kTau)) * wide,
       top + (m.y - 0.095F * u) * tall, side, side,
       alpha * m.peak * std::sin(u * std::numbers::pi_v<float>), &colours[n % 3]);
  }
}

// neon_tube_breath, about the logo.
void Menus::drawLogoHalo(SDL_Renderer* renderer, const SDL_FRect& logo, float alpha) const {
  const float wave = ease::inOutSine(static_cast<float>(
      1.0 - std::abs(2.0 * std::fmod(time_ / 3.0, 1.0) - 1.0)));
  fx(renderer, Fx::Bloom, logo.x + logo.w * 0.5F, logo.y + logo.h * 0.5F, logo.w * 1.32F,
     logo.h * 1.85F, alpha * (reduceMotion_ ? 0.2F : std::lerp(0.12F, 0.26F, wave)), &kLogoNeon);
}

// The sheen as the logo lands and once in each loop, and the crest's two glints.
void Menus::drawLogoLights(SDL_Renderer* renderer, const SDL_FRect& logo, float alpha) const {
  if (reduceMotion_) {
    return;
  }
  const double since = introTime();
  const bool landing = since >= 0.30 && since < 1.05;
  const double loop = std::fmod(std::max(0.0, since - kAmbientFrom), kAmbientLoop);
  if (landing || (loop >= 4.6 && loop < 5.45)) {
    const float u = landing ? ease::share(since, 0.30, 0.75) : ease::share(loop, 4.6, 0.85);
    const float x = logo.x + logo.w * std::lerp(-0.35F, 1.35F, ease::inOutSine(u));
    const float w = logo.h * 1.35F;
    const float h = logo.h * 1.15F;
    const SDL_Rect clip{static_cast<int>(logo.x), static_cast<int>(logo.y),
                        static_cast<int>(logo.w), static_cast<int>(logo.h)};
    SDL_SetRenderClipRect(renderer, &clip);
    drawCell(renderer, "anim_logo_sheen.png", 0, 1, 0, 1,
             {x - w * 0.5F, logo.y + (logo.h - h) * 0.5F, w, h},
             (landing ? 0.88F : 0.82F) * std::sin(u * std::numbers::pi_v<float>) * alpha, true);
    SDL_SetRenderClipRect(renderer, nullptr);
  }
  static constexpr std::array<std::array<float, 3>, 2> kTwinkles{
      {{1.8F, 0.82F, 0.24F}, {4.95F, 0.18F, 0.72F}}};
  for (const auto& [at, x, y] : kTwinkles) {
    const float u = ease::share(loop, static_cast<double>(at), 0.55);
    if (since >= kAmbientFrom && u > 0.0F && u < 1.0F) {
      const float side = logo.h * 0.62F * ease::peak(u, 0.15F, 0.68F, 0.0F);
      fx(renderer, Fx::Glint, logo.x + x * logo.w, logo.y + y * logo.h, side, side,
         alpha * ease::peak(u, 0.0F, 0.92F, 0.0F), &kCrest, 35.0 * static_cast<double>(u));
    }
  }
}

// table_select_switch.pinballFlourish: a ball arcs over the table's name.
void Menus::drawFlourish(SDL_Renderer* renderer, const SDL_FRect& bar, float alpha) const {
  const float t = ease::share(time_, flourishAt_, 0.34);
  if (reduceMotion_ || t >= 1.0F || flourishWay_ == 0) {
    return;
  }
  const float u = ease::outCubic(t);
  const float arc = std::sin(u * std::numbers::pi_v<float>);
  const float way = flourishWay_ > 0 ? 1.0F : -1.0F;
  const float along = std::lerp(0.06F, 0.94F, flourishWay_ > 0 ? u : 1.0F - u);
  const float x = bar.x + along * bar.w;
  const float y = bar.y + bar.h * 0.5F - 1.35F * bar.h * arc;
  const float ball = std::clamp(1.1F * bar.h, 22.0F * fit_.scale, 40.0F * fit_.scale);
  const auto colours = theme(selected());
  fx(renderer, Fx::Comet, x - way * 0.95F * ball, y + 0.12F * ball, 2.4F * ball, 2.4F * ball,
     alpha * 0.9F * arc, &colours[1], 0.0, flourishWay_ < 0);
  if (SDL_Texture* const art = picture("anim_pinball_spin.png")) {
    float w = 0.0F;
    float h = 0.0F;
    SDL_GetTextureSize(art, &w, &h);
    const SDL_FRect from{0.0F, 0.0F, w / 4.0F, h};
    const SDL_FRect to{x - ball * 0.5F, y - ball * 0.5F, ball, ball};
    SDL_SetTextureAlphaModFloat(art, std::min(1.0F, 1.6F * arc) * alpha);
    renderPictureRotated(renderer, art, &from, &to, 540.0 * (time_ - flourishAt_) * static_cast<double>(way), nullptr,
                         SDL_FLIP_NONE);
    SDL_SetTextureAlphaModFloat(art, 1.0F);
  }
}

// control_feedback.toggle_switch: the knob and the tube's light as they stand.
void Menus::drawToggle(SDL_Renderer* renderer, int which, bool on, bool usable,
                       const SDL_FRect& rect, float alpha) const {
  SDL_Texture* const track = picture("toggle_track_off.png");
  if (!usable || track == nullptr) {
    SDL_Texture* const still = picture("toggle_disabled.png");
    drawPicture(renderer, "toggle_disabled.png", fitted(still, rect), alpha);
    return;
  }
  const SDL_FRect to = fitted(track, rect);
  const double since = time_ - toggledAt_[static_cast<std::size_t>(which)];
  const float t = ease::share(since, 0.0, reduceMotion_ ? 0.08 : 0.14);
  const float moved = std::clamp(reduceMotion_ ? t : ease::outBack(t, 1.05F), 0.0F, 1.0F);
  const float u = t >= 1.0F ? (on ? 1.0F : 0.0F) : on ? moved : 1.0F - moved;
  drawPicture(renderer, "toggle_track_off.png", to, alpha);
  const float knob = std::lerp(0.2548F, 0.7452F, u);
  SDL_Texture* const lit = picture("toggle_track_on.png");
  float w = 0.0F;
  float h = 0.0F;
  if (u > 0.001F && lit != nullptr && SDL_GetTextureSize(lit, &w, &h)) {
    constexpr float kFeather = 0.07F;
    constexpr int kSteps = 8;
    const auto strip = [&](float from, float until, float strength) {
      const SDL_FRect part{from * w, 0.0F, (until - from) * w, h};
      const SDL_FRect over{to.x + from * to.w, to.y, (until - from) * to.w, to.h};
      SDL_SetTextureAlphaModFloat(lit, std::min(1.0F, alpha * strength));
      renderPicture(renderer, lit, &part, &over);
    };
    const float solid = knob - kFeather * 0.5F;
    strip(0.0F, solid, 1.0F);
    for (int step = 0; step < kSteps; ++step) {
      const float s = 1.0F - (static_cast<float>(step) + 0.5F) / kSteps;
      strip(solid + kFeather * static_cast<float>(step) / kSteps,
            solid + kFeather * static_cast<float>(step + 1) / kSteps, s * s * (3.0F - 2.0F * s));
    }
    SDL_SetTextureAlphaModFloat(lit, 1.0F);
  }
  const SDL_FRect on_{to.x + (knob - 0.3048F * 0.5F) * to.w, to.y + (0.5F - 0.6667F * 0.5F) * to.h,
                      0.3048F * to.w, 0.6667F * to.h};
  drawPicture(renderer, "toggle_knob_off.png", on_, alpha);
  drawPicture(renderer, "toggle_knob_on.png", on_, alpha * u);
  // sparkFx: it starts as the knob comes home.
  const float spark = ease::share(since, 0.12, 0.2);
  if (!reduceMotion_ && since >= 0.12 && spark < 1.0F) {
    static constexpr Rgb kOn{90, 248, 255};
    static constexpr Rgb kOff{210, 225, 240};
    const float side = to.h * 1.35F * std::lerp(0.22F, 0.85F, ease::outCubic(spark));
    fx(renderer, Fx::Spark, to.x + (on ? 0.7452F : 0.2548F) * to.w, to.y + to.h * 0.5F, side, side,
       alpha * 0.9F * (1.0F - spark), on ? &kOn : &kOff);
  }
}

// control_feedback.volume_slider: the lamp that changed flares, and a trail
// runs to it from the one before.
void Menus::drawVolumeLights(SDL_Renderer* renderer, const SDL_FRect& first, float wide,
                             float alpha) const {
  const double since = time_ - volumeAt_;
  if (reduceMotion_ || since >= 0.18 || volumeFrom_ == model_.volume) {
    return;
  }
  const bool up = model_.volume > volumeFrom_;
  const int lamp = up ? model_.volume - 1 : model_.volume;
  const auto at = [&](int n) {
    return first.x + (static_cast<float>(std::clamp(n, 0, 9)) + 0.5F) * wide;
  };
  const float y = first.y + first.h * 0.5F;
  const bool gold = lamp >= 7;
  const float run = ease::outCubic(ease::share(since, 0.0, 0.18));
  const Rgb trail = gold ? Rgb{255, 210, 80} : Rgb{70, 238, 255};
  fx(renderer, Fx::Bloom, std::lerp(at(volumeFrom_ - 1), at(up ? lamp : lamp - 1), run), y,
     first.h * 2.6F, first.h * 2.2F, alpha * 0.72F * (1.0F - run), &trail);
  const float u = ease::share(since, 0.0, 0.16);
  if (u < 1.0F) {
    const Rgb glint = !up ? Rgb{140, 200, 245} : gold ? Rgb{255, 224, 110} : Rgb{70, 238, 255};
    const float side = first.h * 1.85F * ease::peak(u, 0.35F, 1.0F, 0.0F);
    fx(renderer, Fx::Glint, at(lamp), y, side, side, alpha * 0.9F * (1.0F - u) * (up ? 1.0F : 0.5F),
       &glint);
  }
}

// The spinning ball that marks the keyboard's place, and its glint.
void Menus::drawMarker(SDL_Renderer* renderer, const SDL_FRect& to, float alpha, bool row) const {
  SDL_Texture* const art = picture("anim_pinball_spin.png");
  float w = 0.0F;
  float h = 0.0F;
  if (art == nullptr || !SDL_GetTextureSize(art, &w, &h)) {
    return;
  }
  const float bob = reduceMotion_ ? 0.0F
                                  : (row ? 2.0F : 2.2F) *
                                        std::sin(static_cast<float>(time_) * kTau * 1.2F);
  const float side = 20.0F * fit_.scale;
  const SDL_FRect from{0.0F, 0.0F, w / 4.0F, h};
  // horizontalRowPlacement: centred 12 pt above, else 26 pt to the left.
  const SDL_FRect at =
      row ? SDL_FRect{to.x + (to.w - side) * 0.5F, to.y - 12.0F * fit_.scale - side * 0.5F + bob,
                      side, side}
          : SDL_FRect{to.x - 26.0F * fit_.scale, to.y + (to.h - side) * 0.5F + bob, side, side};
  SDL_SetTextureAlphaModFloat(art, std::min(1.0F, alpha));
  renderPictureRotated(renderer, art, &from, &at, reduceMotion_ ? 0.0 : 180.0 * time_, nullptr,
                       SDL_FLIP_NONE);
  SDL_SetTextureAlphaModFloat(art, 1.0F);
  const float u = ease::share(std::fmod(time_, 2.4), 0.0, 0.38);
  if (!reduceMotion_ && u < 1.0F) {
    static constexpr Rgb kGlint{220, 252, 255};
    const float big = side * 1.4F * ease::peak(u, 0.2F, 1.0F, 0.0F);
    fx(renderer, Fx::Glint, at.x + side * 0.74F, at.y + side * 0.26F, big, big,
       alpha * ease::peak(u, 0.0F, 0.92F, 0.0F), &kGlint, static_cast<double>(std::lerp(-15.0F, 25.0F, u)));
  }
}

// tab_switch.tabHighlightGlow, on the tab just chosen.
void Menus::drawTabGlow(SDL_Renderer* renderer, const SDL_FRect& tab, float alpha) const {
  const float u = ease::share(time_, tabAt_, 0.22);
  if (reduceMotion_ || u >= 1.0F) {
    return;
  }
  const float side = tab.h * 2.1F * ease::peak(u, 0.25F, 1.0F, 0.0F);
  fx(renderer, Fx::Glint, tab.x + tab.w * 0.5F, tab.y + tab.h * 0.5F, side, side,
     alpha * ease::peak(u, 0.0F, 0.9F, 0.0F), &kTabGlint, static_cast<double>(std::lerp(-10.0F, 20.0F, u)));
}

// dialog_open.edgeFlare.
void Menus::drawDialogFlare(SDL_Renderer* renderer) const {
  if (reduceMotion_ || change_ != Change::Dialog || stack_.empty()) {
    return;
  }
  const float u = ease::share(time_, changed_ + 0.08, 0.24);
  const pack::MenuElement* anchor = element("dialog_frame");
  if (anchor == nullptr) {
    anchor = element("console_cabinet");
  }
  if (anchor == nullptr || u <= 0.0F || u >= 1.0F) {
    return;
  }
  const screen::Rect m = fit_.map(anchor->rect);
  const float side = std::min(m.w, m.h) * 0.36F * ease::peak(u, 0.25F, 1.15F, 0.0F);
  fx(renderer, Fx::Glint, m.x + m.w * 0.5F, m.y + m.h * 0.14F, side, side,
     ease::peak(u, 0.0F, 0.88F, 0.0F), &kFlare, static_cast<double>(std::lerp(-18.0F, 22.0F, u)));
}

// celebrations.new_high_score.confettiWaves, over the whole console.
void Menus::drawConfetti(SDL_Renderer* renderer) const {
  if (reduceMotion_ || stack_.empty() || top().name != "initials") {
    return;
  }
  const pack::MenuElement* const cabinet = element("console_cabinet");
  if (cabinet == nullptr) {
    return;
  }
  struct Wave {
    double at, length;
    Fx sprite;
    float x, y, driftX, driftY, gravity, size, from, to, fade, angle0, angle1;
    Rgb tint;
  };
  static constexpr std::array<Wave, 5> kWaves{{
      {0.26, 0.96, Fx::Confetti, 0.24F, 0.20F, -0.04F, 0.06F, 0.04F, 0.24F, 0.42F, 1.18F, 0.35F,
       -18.0F, 26.0F, {255, 220, 95}},
      {0.30, 0.96, Fx::Confetti, 0.76F, 0.20F, 0.04F, 0.06F, 0.04F, 0.24F, 0.42F, 1.18F, 0.35F,
       18.0F, -26.0F, {0, 240, 255}},
      {0.62, 0.88, Fx::Spark, 0.50F, 0.17F, 0.0F, 0.04F, 0.03F, 0.22F, 0.38F, 1.15F, 0.30F, 0.0F,
       32.0F, {255, 115, 225}},
      {1.02, 0.85, Fx::Confetti, 0.28F, 0.21F, -0.04F, 0.05F, 0.04F, 0.24F, 0.42F, 1.18F, 0.35F,
       -22.0F, 24.0F, {255, 235, 120}},
      {1.06, 0.84, Fx::Confetti, 0.72F, 0.21F, 0.04F, 0.05F, 0.04F, 0.24F, 0.42F, 1.18F, 0.35F,
       22.0F, -24.0F, {120, 255, 210}},
  }};
  const screen::Rect m = fit_.map(cabinet->rect);
  // clipMaxYNormInElement: nothing falls past it, onto the letters; the last
  // of the way there fades, in steps.
  constexpr int kBands = 4;
  const float floor = m.y + 0.44F * m.h;
  const float soft = 14.0F * fit_.scale;
  for (int band = 0; band <= kBands; ++band) {
    const float top = band == 0 ? 0.0F : floor - soft + soft * static_cast<float>(band - 1) / kBands;
    const float bottom = band == 0 ? floor - soft : top + soft / kBands;
    const float solid = band == 0 ? 1.0F : 1.0F - (static_cast<float>(band) - 0.5F) / kBands;
    const int from = static_cast<int>(std::lround(top));
    const SDL_Rect clip{0, from, static_cast<int>(std::ceil(surface_.width)),
                        static_cast<int>(std::lround(bottom)) - from};
    SDL_SetRenderClipRect(renderer, &clip);
    for (const Wave& w : kWaves) {
      const float u = ease::share(shownFor(), w.at, w.length);
      if (u <= 0.0F || u >= 1.0F) {
        continue;
      }
      const auto dt = static_cast<float>(shownFor() - w.at);
      const float side = std::min(m.w, m.h) * w.size * std::lerp(w.from, w.to, ease::outCubic(u));
      fx(renderer, w.sprite, m.x + (w.x + w.driftX * u) * m.w,
         m.y + (w.y + w.driftY * u + 0.5F * w.gravity * dt * dt) * m.h, side, side,
         solid * std::sin(u * std::numbers::pi_v<float>) * (1.0F - w.fade * u), &w.tint,
         static_cast<double>(std::lerp(w.angle0, w.angle1, u)));
    }
  }
  SDL_SetRenderClipRect(renderer, nullptr);
}

// What the two celebrations add at an element: the rings, glows and glints
// that go behind it (`behind`) or over it.
void Menus::drawCheer(SDL_Renderer* renderer, const View& view, const pack::MenuElement& e,
                      const SDL_FRect& to, float alpha, bool behind) const {
  const double t = time_ - view.shownAt;
  const float cx = to.x + to.w * 0.5F;
  const float cy = to.y + to.h * 0.5F;
  if (view.name == "initials") {
    if (behind && e.kind == "initials_slot" &&
        static_cast<std::size_t>(e.id.back() - '0') == entry_.cursor() && t >= 0.9) {
      static constexpr Rgb kSlot{255, 215, 85};
      const float wave =
          0.5F + 0.5F * std::sin(static_cast<float>(t - 0.9) * kTau * 1.25F - kTau * 0.25F);
      fx(renderer, Fx::Bloom, cx, cy, to.w * 1.85F, to.h * 1.65F,
         alpha * (reduceMotion_ ? 0.3F : std::lerp(0.22F, 0.46F, wave)), &kSlot);
    }
    if (reduceMotion_ || behind) {
      return;
    }
    if (e.id == "celebration_burst") {
      const float u = ease::share(t, 0.18, 0.44);
      if (u > 0.0F && u < 1.0F) {
        const float out = ease::outExpo(u);
        const float side = to.w * 1.35F * std::lerp(0.28F, 1.25F, out);
        fx(renderer, Fx::Ring, cx, cy, side, side, alpha * 0.88F * (1.0F - out), &kGold);
      }
    }
    if (e.id == "initials_header") {
      static constexpr Rgb kFinal{255, 240, 165};
      const float u = ease::share(t, 1.63, 0.46);
      if (u > 0.0F && u < 1.0F) {
        const float side = to.h * 1.95F * ease::peak(u, 0.28F, 1.15F, 0.0F);
        fx(renderer, Fx::Glint, cx, to.y + to.h * 0.72F, side, side,
           alpha * ease::peak(u, 0.0F, 0.85F, 0.0F), &kFinal, static_cast<double>(std::lerp(-15.0F, 25.0F, u)));
      }
    }
    return;
  }
  if (view.name != "game_over_pack" || reduceMotion_) {
    return;
  }
  if (behind && e.id == "gameover_header" && !model_.newBest) {
    const float u = ease::share(t, 0.6, 0.55);
    if (u > 0.0F && u < 1.0F) {
      const auto colours = theme(model_.active);
      fx(renderer, Fx::Bloom, cx, to.y + to.h * 0.64F, to.w * 0.85F, to.h * 0.9F,
         alpha * ease::peak(u, 0.0F, 0.32F, 0.0F), colours.data());
    }
  }
  if (!behind && e.id == "rank_medal") {
    const float ring = ease::share(t, 0.64, 0.4);
    if (ring > 0.0F && ring < 1.0F) {
      const float side = to.w * 1.65F * std::lerp(0.42F, 1.55F, ring);
      fx(renderer, Fx::Ring, cx, cy, side, side, alpha * 0.92F * (1.0F - ring), &kGold);
    }
    const float sweep = ease::share(t, 0.76, 0.54);
    if (sweep > 0.0F && sweep < 1.0F) {
      static constexpr Rgb kSweep{255, 246, 190};
      const float along = ease::inOutSine(sweep);
      const float side = to.w * 0.95F * ease::peak(sweep, 0.25F, 0.95F, 0.0F);
      fx(renderer, Fx::Glint, to.x + to.w * std::lerp(0.18F, 0.82F, along),
         to.y + to.h * std::lerp(0.82F, 0.18F, along), side, side,
         alpha * ease::peak(sweep, 0.0F, 0.92F, 0.0F), &kSweep, static_cast<double>(std::lerp(-18.0F, 26.0F, sweep)));
    }
  }
}

// How an element of GAME OVER arrives: alpha, how far off (design points) and
// how large. celebrations.game_over_pack.
Menus::Arrival Menus::arrival(const View& view, const pack::MenuElement& e) const {
  Arrival out;
  if (view.name != "game_over_pack") {
    return out;
  }
  const double t = time_ - view.shownAt;
  if (e.id == "celebration_burst") {
    if (reduceMotion_) {
      out.alpha = 0.65F * ease::share(t, 0.0, 0.2);
      return out;
    }
    const float u = ease::share(t, 0.24, 0.4);
    out.alpha = 0.92F * u;
    out.size = std::lerp(0.22F, 1.0F, ease::outBack(u, 1.3F));
  } else if (e.id == "rank_medal") {
    if (reduceMotion_) {
      out.alpha = ease::share(t, 0.0, 0.2);
      return out;
    }
    const float u = ease::share(t, 0.34, 0.34);
    out.alpha = u;
    out.rise = -64.0F * (1.0F - ease::outBack(u, 1.45F));
    out.size = std::lerp(1.38F, 1.0F, ease::outBack(u, 1.45F));
  } else if (e.kind == "button") {
    if (reduceMotion_) {
      out.alpha = ease::share(t, 0.0, 0.2);
      return out;
    }
    const int at = e.id == "btn_play_again" ? 0 : e.id == "btn_high_scores" ? 1 : 2;
    // buttonsStagger: the last lands as the guard lifts.
    const float u = ease::share(t, 0.62 + 0.04 * at, 0.2);
    out.alpha = u;
    out.rise = 22.0F * (1.0F - ease::outBack(u, 1.15F));
  }
  return out;
}

// touchGuidePolicy.backdropWhenNoLiveTable: the chosen table standing still,
// as it would be played.
void Menus::loadSnapshot(const std::string& table, const pack::DesignScreen& where) {
  snapshot_.clear();
  const std::string skin = "tables/interface/" + table + "/";
  const auto add = [this](const std::string& file, const screen::Rect& r, float angle, bool whole) {
    if (r.w > 0.0F || whole) {
      if (SurfacePtr art = assets_->loadSurface(file)) {
        snapshot_.push_back({std::move(art), {}, r, angle, whole});
      }
    }
  };
  const bool wide = surface_.width > surface_.height;
  const char* const surround =
      idiom_ == screen::Idiom::Desktop ? "surround_mac.png"
      : wide                           ? "surround_ipad_landscape.png"
      : surface_.height > surface_.width * 1.6F ? "surround_iphone.png"
                                                : "surround_ipad.png";
  add(skin + surround, {}, 0.0F, true);
  add("tables/" + table + "/background.png", where.table, 0.0F, false);
  add(skin + "hud_strip.png", where.strip, 0.0F, false);
  add(skin + "hud_panel.png", where.panel, 0.0F, false);
  add(skin + (where.deckRight.w > 0.0F ? "hud_deck_side.png" : "hud_deck.png"), where.deck, 0.0F,
      false);
  add(skin + "hud_deck_side.png", where.deckRight, 0.0F, false);
  static constexpr std::array<const char*, pack::kControls> kNames{
      "flip_left", "flip_right", "launch", "nudge_left", "nudge_right", "pause"};
  for (std::size_t i = 0; i < kNames.size(); ++i) {
    add(skin + "ctrl_" + kNames[i] + "_normal.png", where.controls[i].art, where.controls[i].angle,
        false);
  }
}

void Menus::drawSnapshot(SDL_Renderer* renderer, float alpha) const {
  for (Still& s : snapshot_) {
    if (!s.texture && s.surface) {
      s.texture.reset(SDL_CreateTextureFromSurface(renderer, s.surface.get()));
    }
    if (!s.texture) {
      continue;
    }
    SDL_SetTextureAlphaModFloat(s.texture.get(), std::min(1.0F, alpha));
    if (s.whole) {
      float w = 0.0F;
      float h = 0.0F;
      SDL_GetTextureSize(s.texture.get(), &w, &h);
      const float k = std::max(surface_.width / w, surface_.height / h);
      const SDL_FRect to{(surface_.width - w * k) * 0.5F, (surface_.height - h * k) * 0.5F, w * k,
                         h * k};
      renderPicture(renderer, s.texture.get(), nullptr, &to);
    } else {
      const SDL_FRect to{s.at.x, s.at.y, s.at.w, s.at.h};
      renderPictureRotated(renderer, s.texture.get(), nullptr, &to, static_cast<double>(s.angle), nullptr, SDL_FLIP_NONE);
    }
  }
}

bool Menus::noLiveTable() const noexcept {
  return !stack_.empty() && mainScreen(stack_.front().name);
}

}  // namespace pinball
