#include "platform/BoardArt.hpp"

#include <algorithm>
#include <cmath>

#include "core/pack/BoardScene.hpp"
#include "platform/PackSkin.hpp"  // halveSurface.

namespace pinball {

namespace {

// How much of an added picture's own alpha darkens the glass behind it.
constexpr float kAddedCover = 0.85F;
constexpr float kDim = 0.72F;
constexpr float kInset = 2.0F;
constexpr int kScrimSide = 96;

// Premultiplies a straight RGBA32 picture in place; an added one covers less.
void premultiply(SDL_Surface& s, bool additive) noexcept {
  for (int y = 0; y < s.h; ++y) {
    auto* p = static_cast<Uint8*>(s.pixels) + static_cast<std::ptrdiff_t>(y) * s.pitch;
    for (int x = 0; x < s.w; ++x, p += 4) {
      const int a = p[3];
      for (int c = 0; c < 3; ++c) {
        p[c] = static_cast<Uint8>((p[c] * a + 127) / 255);
      }
      if (additive) {
        p[3] = static_cast<Uint8>(static_cast<float>(a) * kAddedCover + 0.5F);
      }
    }
  }
}

SurfacePtr scrimOf() {
  SurfacePtr out(SDL_CreateSurface(kScrimSide, kScrimSide, SDL_PIXELFORMAT_RGBA32));
  if (!out) {
    return nullptr;
  }
  for (int y = 0; y < kScrimSide; ++y) {
    auto* p = static_cast<Uint8*>(out->pixels) + static_cast<std::ptrdiff_t>(y) * out->pitch;
    for (int x = 0; x < kScrimSide; ++x, p += 4) {
      const float nx = (static_cast<float>(x) + 0.5F) / kScrimSide * 2.0F - 1.0F;
      const float ny = (static_cast<float>(y) + 0.5F) / kScrimSide * 2.0F - 1.0F;
      const float a = std::exp(-std::pow(nx / 0.68F, 4.0F) - std::pow(ny / 0.88F, 4.0F));
      p[0] = p[1] = p[2] = 255;
      p[3] = static_cast<Uint8>(a * 255.0F + 0.5F);
    }
  }
  return out;
}

// A rounded rectangle as a fan, textured by `uv` over `whole`.
void rounded(SDL_Renderer* renderer, SDL_Texture* art, const screen::Rect& r, float radius,
             const SDL_FColor& colour, const screen::Rect& whole, float u, float v,
             float squash) noexcept {
  constexpr int kArc = 8;
  std::array<SDL_Vertex, 1 + 4 * (kArc + 1)> points{};
  std::array<int, 3 * 4 * (kArc + 1)> order{};
  const float middle = whole.y + whole.h * 0.5F;
  const auto vertex = [&](float x, float y) {
    return SDL_Vertex{{x, middle + (y - middle) * squash},
                      colour,
                      {(x - whole.x) / whole.w * u, (y - whole.y) / whole.h * v}};
  };
  radius = std::max(0.0F, std::min({radius, r.w * 0.5F, r.h * 0.5F}));
  points[0] = vertex(r.x + r.w * 0.5F, r.y + r.h * 0.5F);
  std::size_t n = 1;
  for (int corner = 0; corner < 4; ++corner) {
    const float cx = corner == 0 || corner == 3 ? r.x + r.w - radius : r.x + radius;
    const float cy = corner < 2 ? r.y + r.h - radius : r.y + radius;
    for (int i = 0; i <= kArc; ++i) {
      const float a = (static_cast<float>(corner) + static_cast<float>(i) / kArc) * 1.5707963F;
      points[n++] = vertex(cx + radius * std::cos(a), cy + radius * std::sin(a));
    }
  }
  const int rim = static_cast<int>(n) - 1;
  for (int i = 0; i < rim; ++i) {
    order[static_cast<std::size_t>(3 * i)] = 0;
    order[static_cast<std::size_t>(3 * i + 1)] = 1 + i;
    order[static_cast<std::size_t>(3 * i + 2)] = 1 + (i + 1) % rim;
  }
  SDL_RenderGeometry(renderer, art, points.data(), static_cast<int>(n), order.data(), 3 * rim);
}

}  // namespace

BoardArt::Key BoardArt::keyOf(const pack::SceneSprite& sprite, std::uint16_t frame) noexcept {
  const std::uint32_t tint =
      sprite.tinted ? (1U << 24U) | (static_cast<std::uint32_t>(sprite.tint.red) << 16U) |
                          (static_cast<std::uint32_t>(sprite.tint.green) << 8U) | sprite.tint.blue
                    : 0U;
  return {static_cast<std::uint32_t>(sprite.sheet), frame, tint, sprite.additive ? 1U : 0U};
}

void BoardArt::decode(const AssetLoader& assets, const std::string& folder,
                      const pack::TableSpec& spec, Uploads& uploads,
                      const std::atomic<bool>& cancelled) {
  if (spec.presentation.scenes.empty()) {
    return;
  }
  uploads.add(scrim_, scrimOf());
  std::map<int, SurfacePtr> sheets;
  for (const pack::BoardScene& scene : spec.presentation.scenes) {
    for (const pack::SceneSprite& sprite : scene.sprites) {
      const pack::Sheet& sheet = spec.sheets[static_cast<std::size_t>(sprite.sheet)];
      for (const std::uint16_t frame : sprite.frames) {
        if (cancelled.load(std::memory_order_relaxed)) {
          return;
        }
        const Key key = keyOf(sprite, frame);
        if (pictures_.contains(key)) {
          continue;
        }
        Picture& picture = pictures_[key];
        SurfacePtr& whole = sheets[sprite.sheet];
        if (!whole) {
          SurfacePtr in = assets.loadSurface(folder + sheet.image);
          whole.reset(in ? SDL_ConvertSurface(in.get(), SDL_PIXELFORMAT_RGBA32) : nullptr);
        }
        SurfacePtr cell;
        if (whole) {
          const int w = whole->w / sheet.columns;
          const int h = whole->h / sheet.rows;
          cell.reset(SDL_CreateSurface(w, h, SDL_PIXELFORMAT_RGBA32));
          for (int y = 0; cell && y < h; ++y) {
            const auto* from =
                static_cast<const Uint8*>(whole->pixels) +
                static_cast<std::ptrdiff_t>(h * (frame / sheet.columns) + y) * whole->pitch +
                static_cast<std::ptrdiff_t>(w * (frame % sheet.columns)) * 4;
            auto* to =
                static_cast<Uint8*>(cell->pixels) + static_cast<std::ptrdiff_t>(y) * cell->pitch;
            for (int x = 0; x < w; ++x, from += 4, to += 4) {
              pack::Tone tone{from[0], from[1], from[2]};
              if (sprite.tinted) {
                tone = pack::tintedFx(sprite.tint, tone);
              }
              to[0] = tone.red;
              to[1] = tone.green;
              to[2] = tone.blue;
              to[3] = from[3];
            }
          }
        }
        if (!cell) {
          uploads.add(picture.level[0], nullptr);  // Counts as a failure.
          continue;
        }
        picture.width = cell->w;
        picture.height = cell->h;
        SurfacePtr half = halveSurface(*cell);
        SurfacePtr quarter = half ? halveSurface(*half) : nullptr;
        std::array<SurfacePtr*, 3> sizes{&cell, &half, &quarter};
        for (std::size_t i = 0; i < sizes.size(); ++i) {
          if (*sizes[i]) {
            premultiply(**sizes[i], sprite.additive);
          }
          uploads.add(picture.level[i], std::move(*sizes[i]));
        }
      }
    }
  }
}

void BoardArt::draw(SDL_Renderer* renderer, const pack::TableSpec& spec, int scene,
                    const Window& in) {
  const auto& scenes = spec.presentation.scenes;
  if (scene < 0 || static_cast<std::size_t>(scene) >= scenes.size() || in.alpha <= 0.0F ||
      in.squash <= 0.0F || in.glass.w < 4.0F || in.glass.h < 4.0F) {
    return;
  }
  const pack::BoardScene& what = scenes[static_cast<std::size_t>(scene)];
  std::array<pack::ScenePart, pack::kSceneSprites> parts{};
  const std::size_t count =
      pack::placeScene(what, in.age, in.left, in.reduceMotion, parts);
  float dx = 1.0F;
  float dy = 1.0F;
  SDL_GetRenderScale(renderer, &dx, &dy);
  const int w = std::max(1, static_cast<int>(std::ceil(in.glass.w * dx)));
  const int h = std::max(1, static_cast<int>(std::ceil(in.glass.h * dy)));
  if (w > targetWidth_ || h > targetHeight_) {
    targetWidth_ = std::max(w, targetWidth_);
    targetHeight_ = std::max(h, targetHeight_);
    target_.reset(SDL_CreateTexture(renderer, SDL_PIXELFORMAT_RGBA32, SDL_TEXTUREACCESS_TARGET,
                                    targetWidth_, targetHeight_));
  }
  if (!target_) {
    targetWidth_ = targetHeight_ = 0;
    return;
  }
  SDL_Texture* const before = SDL_GetRenderTarget(renderer);
  if (!SDL_SetRenderTarget(renderer, target_.get())) {
    return;
  }
  SDL_SetRenderDrawColor(renderer, 0, 0, 0, 0);
  SDL_RenderClear(renderer);
  const SDL_BlendMode add = SDL_ComposeCustomBlendMode(
      SDL_BLENDFACTOR_ONE, SDL_BLENDFACTOR_ONE, SDL_BLENDOPERATION_ADD, SDL_BLENDFACTOR_ONE,
      SDL_BLENDFACTOR_ONE, SDL_BLENDOPERATION_ADD);
  for (std::size_t i = 0; i < count; ++i) {
    const pack::ScenePart& part = parts[i];
    const auto it = pictures_.find(keyOf(*part.sprite, part.frame));
    if (it == pictures_.end() || it->second.height <= 0) {
      continue;
    }
    const Picture& picture = it->second;
    const float tall = static_cast<float>(h) * part.height;
    const float wide =
        tall * static_cast<float>(picture.width) / static_cast<float>(picture.height);
    std::size_t level = 0;
    while (level + 1 < picture.level.size() && picture.level[level + 1] &&
           static_cast<float>(picture.height >> (level + 1)) >= tall) {
      ++level;
    }
    SDL_Texture* const art = picture.level[level].get();
    if (art == nullptr) {
      continue;
    }
    // A renderer that cannot add the coverage keeps the colour.
    if (!part.sprite->additive) {
      SDL_SetTextureBlendMode(art, SDL_BLENDMODE_BLEND_PREMULTIPLIED);
    } else if (!SDL_SetTextureBlendMode(art, add)) {
      SDL_SetTextureBlendMode(art, SDL_BLENDMODE_ADD_PREMULTIPLIED);
    }
    SDL_SetTextureColorModFloat(art, part.alpha, part.alpha, part.alpha);
    SDL_SetTextureAlphaModFloat(art, part.alpha);
    const SDL_FRect to{part.x * static_cast<float>(w) - wide * 0.5F,
                       part.y * static_cast<float>(h) - tall * 0.5F, wide, tall};
    SDL_RenderTextureRotated(renderer, art, nullptr, &to, static_cast<double>(part.degrees),
                             nullptr, SDL_FLIP_NONE);
  }
  SDL_SetRenderTarget(renderer, before);

  const screen::Rect glass{in.glass.x + kInset, in.glass.y + kInset, in.glass.w - 2.0F * kInset,
                           in.glass.h - 2.0F * kInset};
  const float radius = in.corner - 1.0F;
  const float u = static_cast<float>(w) / static_cast<float>(targetWidth_);
  const float v = static_cast<float>(h) / static_cast<float>(targetHeight_);
  SDL_SetTextureBlendMode(target_.get(), SDL_BLENDMODE_BLEND);
  rounded(renderer, target_.get(), glass, radius, {0.0F, 0.0F, 0.0F, kDim * in.alpha}, in.glass, u,
          v, in.squash);
  SDL_SetTextureBlendMode(target_.get(), SDL_BLENDMODE_ADD_PREMULTIPLIED);
  rounded(renderer, target_.get(), glass, radius, {in.alpha, in.alpha, in.alpha, in.alpha},
          in.glass, u, v, in.squash);
  if (scrim_ && what.scrim > 0.0F) {
    SDL_SetTextureBlendMode(scrim_.get(), SDL_BLENDMODE_BLEND);
    const pack::Tone dark = spec.presentation.policy.board.glass;
    rounded(renderer, scrim_.get(), glass, radius,
            {static_cast<float>(dark.red) / 255.0F, static_cast<float>(dark.green) / 255.0F,
             static_cast<float>(dark.blue) / 255.0F, what.scrim * in.alpha},
            in.glass, 1.0F, 1.0F, in.squash);
  }
}

}  // namespace pinball
