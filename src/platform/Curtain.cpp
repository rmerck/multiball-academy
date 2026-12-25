#include "platform/Curtain.hpp"

#include <algorithm>
#include <cmath>
#include <string>
#include <utility>

#include "core/pack/Json.hpp"
#include "platform/PackSkin.hpp"
#include "platform/Reduced.hpp"

namespace pinball {

namespace {

constexpr std::string_view kShared = "tables/interface/";
// The label's colours (dialog_loading.loading_text).
constexpr SDL_Color kHeading{255, 238, 150, 255};
constexpr SDL_Color kName{175, 240, 255, 255};
constexpr float kBall = 72.0F;  // closedHoldVisual.pinballSizePt
// A cell of the effects sheet (256 px, at the design's two pixels a point).
constexpr float kFxCell = 256.0F;
constexpr float kFxPoints = 128.0F;
// The wings' canvas holds both: each is its own half, inside the bleed.
constexpr SDL_FRect kLeftWing{2.0F, 2.0F, 510.0F, 1360.0F};
constexpr SDL_FRect kRightWing{512.0F, 2.0F, 510.0F, 1360.0F};

}  // namespace

void Curtain::decode(const AssetLoader& assets, const std::atomic<bool>& cancelled) {
  display_.glyphs.clear();
  body_.glyphs.clear();
  const std::string shared(kShared);
  const auto picture = [&](TexturePtr& into, const char* name) {
    if (!cancelled.load(std::memory_order_relaxed)) {
      uploads_.add(into, assets.loadSurface(shared + name));
    }
  };
  const auto sound = [&](pack::Clip& into, const char* name) {
    // Once: a sound may be playing when the pictures are read again.
    if (into.samples.empty() && !cancelled.load(std::memory_order_relaxed)) {
      if (auto clip = pack::decodeWav(assets.loadBytes(shared + name))) {
        into = std::move(*clip);
      }
    }
  };
  picture(left_, "anim_transition_wing_left.png");
  picture(right_, "anim_transition_wing_right.png");
  picture(ball_, "anim_pinball_spin.png");
  picture(fx_, "menu_fx.png");
  const std::vector<std::uint8_t> bytes = assets.loadBytes(shared + "glyphs_metrics.json");
  const auto metrics = pack::Json::parse(std::string_view(
      reinterpret_cast<const char*>(bytes.data()), bytes.size()));
  const auto font = [&](Font& into, const char* name, SDL_Color colour) {
    if (!metrics || cancelled.load(std::memory_order_relaxed)) {
      return;
    }
    const pack::Json& f = (*metrics)["fonts"][name];
    into.lineHeight = std::max(1.0F, static_cast<float>(f["lineHeight"].number()));
    into.space = static_cast<float>(f["spaceAdvance"].number());
    into.tracking = static_cast<float>(f["tracking"].number());
    for (const auto& [key, g] : f["glyphs"].members()) {
      if (key.size() == 1) {
        const auto value = [&g](const char* k) { return static_cast<float>(g[k].number()); };
        into.glyphs[key.front()] = {{value("x"), value("y"), value("w"), value("h")},
                                    value("yOffset"), value("advance")};
      }
    }
    SurfacePtr s = assets.loadSurface(shared + std::string(f["file"].string()));
    if (s && s->format != SDL_PIXELFORMAT_RGBA32) {
      s.reset(SDL_ConvertSurface(s.get(), SDL_PIXELFORMAT_RGBA32));
    }
    if (s) {
      tintChrome(*s, colour);
    }
    for (TexturePtr& level : into.atlas) {
      SurfacePtr smaller = s ? halveSurface(*s) : nullptr;
      uploads_.add(level, std::move(s));
      s = std::move(smaller);
    }
  };
  font(display_, "arcade_cyan", kHeading);
  font(body_, "body_ice", kName);
  sound(pressSound, "sfx_play_start.wav");
  sound(curtainSound, "sfx_transition_curtain.wav");
  sound(errorSound, "sfx_error_alert.wav");
}

void Curtain::write(SDL_Renderer* renderer, const Font& font, std::string_view words, float x,
                    float y, float height, float width, float alpha) {
  const auto glyph = [&font](char c) -> const Glyph* {
    const char upper = c >= 'a' && c <= 'z' ? static_cast<char>(c - 'a' + 'A') : c;
    const auto it = font.glyphs.find(upper);
    return it == font.glyphs.end() ? nullptr : &it->second;
  };
  float natural = 0.0F;
  for (const char c : words) {
    if (c == ' ') {
      natural += font.space;
    } else if (const Glyph* g = glyph(c)) {
      natural += g->advance + font.tracking;
    }
  }
  if (natural <= 0.0F) {
    return;
  }
  const float scale = std::min(height / font.lineHeight, width / natural);
  float dx = 1.0F;
  float dy = 1.0F;
  SDL_GetRenderScale(renderer, &dx, &dy);
  const std::size_t level = scale * dx <= 0.25F ? 2 : scale * dx <= 0.5F ? 1 : 0;
  SDL_Texture* const atlas = font.atlas[level].get();
  if (atlas == nullptr) {
    return;
  }
  const float shrink = 1.0F / static_cast<float>(1 << level);
  const auto draw = [&](float down) {
    float at = x - natural * scale * 0.5F;
    const float top = y - font.lineHeight * scale * 0.5F + down;
    for (const char c : words) {
      if (c == ' ') {
        at += font.space * scale;
      } else if (const Glyph* g = glyph(c)) {
        const SDL_FRect from{g->from.x * shrink, g->from.y * shrink, g->from.w * shrink,
                             g->from.h * shrink};
        const SDL_FRect to{at, top + g->drop * scale, g->from.w * scale, g->from.h * scale};
        renderPicture(renderer, atlas, &from, &to);
        at += (g->advance + font.tracking) * scale;
      }
    }
  };
  // The design's drop shadow, then the letters.
  SDL_SetTextureColorMod(atlas, 3, 5, 18);
  SDL_SetTextureAlphaModFloat(atlas, 0.86F * alpha);
  draw(std::max(1.0F, height / 18.0F));
  SDL_SetTextureColorMod(atlas, 255, 255, 255);
  SDL_SetTextureAlphaModFloat(atlas, alpha);
  draw(0.0F);
  SDL_SetTextureAlphaModFloat(atlas, 1.0F);
}

void Curtain::fx(SDL_Renderer* renderer, int column, int row, float x, float y, float scale,
                 float alpha) const {
  if (!fx_ || scale <= 0.0F || alpha <= 0.0F) {
    return;
  }
  const SDL_FRect from{kFxCell * static_cast<float>(column), kFxCell * static_cast<float>(row),
                       kFxCell, kFxCell};
  const float side = kFxPoints * scale;
  const SDL_FRect to{x - side * 0.5F, y - side * 0.5F, side, side};
  SDL_SetTextureBlendMode(fx_.get(), SDL_BLENDMODE_ADD);
  SDL_SetTextureAlphaModFloat(fx_.get(), std::min(1.0F, alpha));
  renderPicture(renderer, fx_.get(), &from, &to);
}

void Curtain::draw(SDL_Renderer* renderer, const pack::LoadCurtain::View& now, float width,
                   float height, SDL_FPoint press, std::string_view title) const {
  const float middle = width * 0.5F;
  const float centre = height * 0.5F;
  if (now.veil > 0.0F) {
    const SDL_FRect all{0.0F, 0.0F, width, height};
    SDL_SetRenderDrawBlendMode(renderer, SDL_BLENDMODE_BLEND);
    SDL_SetRenderDrawColor(renderer, 5, 8, 24, static_cast<Uint8>(now.veil * 255.0F + 0.5F));
    SDL_RenderFillRect(renderer, &all);
  }
  if (now.ring >= 0.0F) {
    const float u = now.ring >= 1.0F ? 1.0F : 1.0F - std::pow(2.0F, -10.0F * now.ring);
    fx(renderer, 1, 1, press.x, press.y, std::lerp(0.45F, 1.85F, u), 0.95F * (1.0F - u));
  }
  if (now.wings && left_ && right_) {
    // A hair over half each, so that no line shows where they meet.
    const SDL_FRect left{now.leftX * width, 0.0F, width * 0.5F + 0.5F, height};
    const SDL_FRect right{now.rightX * width, 0.0F, width * 0.5F + 0.5F, height};
    renderPicture(renderer, left_.get(), &kLeftWing, &left);
    renderPicture(renderer, right_.get(), &kRightWing, &right);
  }
  if (now.glint >= 0.0F) {
    const float u = now.glint;
    const float scale = u < 0.5F ? std::lerp(0.4F, 1.55F, 2.0F * u)
                                 : std::lerp(1.55F, 0.0F, 2.0F * u - 1.0F);
    fx(renderer, 0, 1, middle, centre, scale, 0.85F * (1.0F - u));
  }
  if (now.sparks >= 0.0F) {
    fx(renderer, 1, 0, middle, centre, std::lerp(0.4F, 1.25F, now.sparks),
       0.72F * (1.0F - now.sparks));
  }
  fx(renderer, 2, 1, middle, centre, 1.0F, now.aura);
  if (now.ball > 0.0F && ball_) {
    constexpr SDL_FRect kFirst{0.0F, 0.0F, 192.0F, 192.0F};
    const SDL_FRect to{middle - kBall * 0.5F, centre - kBall * 0.5F, kBall, kBall};
    SDL_SetTextureAlphaModFloat(ball_.get(), now.ball);
    renderPictureRotated(renderer, ball_.get(), &kFirst, &to, static_cast<double>(now.degrees),
                             nullptr, SDL_FLIP_NONE);
    SDL_SetTextureAlphaModFloat(ball_.get(), 1.0F);
  }
  if (now.label > 0.0F) {
    // The design's smaller sizes are for the SE and the Duo's outer screen.
    const bool compact = std::min(width, height) < 390.0F;
    const float room = std::min(width - 32.0F, compact ? 224.0F : 299.0F);
    write(renderer, display_, "LOADING TABLE...", middle, centre + 62.0F, compact ? 14.5F : 18.0F,
          room, now.label);
    write(renderer, body_, title, middle, centre + 91.0F, compact ? 11.5F : 13.0F, room,
          now.label);
  }
}

}  // namespace pinball
