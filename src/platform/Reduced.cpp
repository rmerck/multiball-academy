#include "platform/Reduced.hpp"

#include <algorithm>
#include <array>
#include <atomic>
#include <cmath>

namespace pinball {

namespace {

// Halved at most three times: an eighth of the size.
constexpr int kLevels = 3;
constexpr std::array<const char*, kLevels> kNames{"pinball.half", "pinball.quarter",
                                                  "pinball.eighth"};
// A size a hair under half, from rounding in a layout, counts as half.
constexpr float kNearly = 0.995F;

std::atomic<std::size_t> alive{0};

std::size_t bytesOf(const SDL_Texture& t) {
  return 4 * static_cast<std::size_t>(t.w) * static_cast<std::size_t>(t.h);
}

void SDLCALL drop(void*, void* value) {
  auto* const copy = static_cast<SDL_Texture*>(value);
  alive -= bytesOf(*copy);
  SDL_DestroyTexture(copy);
}

// `source` drawn whole into a new target of w by h. Null on failure.
SDL_Texture* drawnAt(SDL_Renderer* r, SDL_Texture* source, int w, int h, SDL_BlendMode mode) {
  SDL_Texture* const out =
      SDL_CreateTexture(r, SDL_PIXELFORMAT_RGBA32, SDL_TEXTUREACCESS_TARGET, w, h);
  SDL_Texture* const before = SDL_GetRenderTarget(r);
  if (out == nullptr || !SDL_SetRenderTarget(r, out)) {
    SDL_DestroyTexture(out);
    return nullptr;
  }
  SDL_FColor colour{1.0F, 1.0F, 1.0F, 1.0F};
  SDL_BlendMode was = SDL_BLENDMODE_BLEND;
  SDL_GetTextureColorModFloat(source, &colour.r, &colour.g, &colour.b);
  SDL_GetTextureAlphaModFloat(source, &colour.a);
  SDL_GetTextureBlendMode(source, &was);
  SDL_SetTextureColorModFloat(source, 1.0F, 1.0F, 1.0F);
  SDL_SetTextureAlphaModFloat(source, 1.0F);
  SDL_SetTextureBlendMode(source, mode);
  Uint8 red = 0;
  Uint8 green = 0;
  Uint8 blue = 0;
  Uint8 alpha = 0;
  SDL_GetRenderDrawColor(r, &red, &green, &blue, &alpha);
  SDL_SetRenderDrawColor(r, 0, 0, 0, 0);
  bool drawn = SDL_RenderClear(r);
  SDL_SetRenderDrawColor(r, red, green, blue, alpha);
  drawn = SDL_RenderTexture(r, source, nullptr, nullptr) && drawn;
  SDL_SetTextureColorModFloat(source, colour.r, colour.g, colour.b);
  SDL_SetTextureAlphaModFloat(source, colour.a);
  SDL_SetTextureBlendMode(source, was);
  drawn = SDL_SetRenderTarget(r, before) && drawn;
  if (!drawn) {
    SDL_DestroyTexture(out);
    return nullptr;
  }
  SDL_SetTextureScaleMode(out, SDL_SCALEMODE_LINEAR);
  return out;
}

// The picture halved `level` times, its colours multiplied by their alpha so
// that what is clear adds no colour to the average. Null if it cannot be made.
SDL_Texture* copyOf(SDL_Renderer* r, SDL_Texture* texture, int level) {
  const SDL_PropertiesID props = SDL_GetTextureProperties(texture);
  const char* const name = kNames[static_cast<std::size_t>(level - 1)];
  if (auto* const have = static_cast<SDL_Texture*>(SDL_GetPointerProperty(props, name, nullptr))) {
    return have;
  }
  const int w = std::max(1, texture->w >> level);
  const int h = std::max(1, texture->h >> level);
  SDL_Texture* copy = nullptr;
  if (level == 1) {
    // Multiplied first, at full size; halving the straight picture would
    // average in the colour of clear pixels.
    if (SDL_Texture* const whole =
            drawnAt(r, texture, texture->w, texture->h, SDL_BLENDMODE_BLEND)) {
      copy = drawnAt(r, whole, w, h, SDL_BLENDMODE_NONE);
      SDL_DestroyTexture(whole);
    }
  } else if (SDL_Texture* const larger = copyOf(r, texture, level - 1)) {
    copy = drawnAt(r, larger, w, h, SDL_BLENDMODE_NONE);
  }
  if (copy == nullptr) {
    return nullptr;
  }
  alive += bytesOf(*copy);
  // On failure SDL has already run the cleanup.
  return SDL_SetPointerPropertyWithCleanup(props, name, copy, drop, nullptr) ? copy : nullptr;
}

// The copy to draw `w` by `h` texels of the picture into `to`, with the
// picture's mods and blend mode on it; null for the picture itself.
SDL_Texture* chosen(SDL_Renderer* r, SDL_Texture* texture, float w, float h, float toW,
                    float toH) {
  float sx = 1.0F;
  float sy = 1.0F;
  SDL_GetRenderScale(r, &sx, &sy);
  const float wide = std::abs(toW * sx);
  const float tall = std::abs(toH * sy);
  if (wide <= 0.0F || tall <= 0.0F) {
    return nullptr;
  }
  // The less reduced side decides, so that neither is blurred.
  const float times = std::min(w / wide, h / tall);
  int level = 0;
  while (level < kLevels && times >= static_cast<float>(2 << level) * kNearly) {
    ++level;
  }
  SDL_BlendMode mode = SDL_BLENDMODE_NONE;
  SDL_GetTextureBlendMode(texture, &mode);
  if (level == 0 || (mode != SDL_BLENDMODE_BLEND && mode != SDL_BLENDMODE_ADD)) {
    return nullptr;
  }
  SDL_Texture* const copy = copyOf(r, texture, level);
  if (copy == nullptr) {
    return nullptr;
  }
  SDL_FColor c{1.0F, 1.0F, 1.0F, 1.0F};
  SDL_GetTextureColorModFloat(texture, &c.r, &c.g, &c.b);
  SDL_GetTextureAlphaModFloat(texture, &c.a);
  // The copy's colours are already multiplied by its alpha, so fading it
  // fades them too.
  SDL_SetTextureColorModFloat(copy, c.r * c.a, c.g * c.a, c.b * c.a);
  SDL_SetTextureAlphaModFloat(copy, c.a);
  SDL_SetTextureBlendMode(copy, mode == SDL_BLENDMODE_ADD ? SDL_BLENDMODE_ADD_PREMULTIPLIED
                                                          : SDL_BLENDMODE_BLEND_PREMULTIPLIED);
  return copy;
}

struct Picked {
  SDL_Texture* texture;
  SDL_FRect from;
  const SDL_FRect* fromOrNull;
};

Picked pick(SDL_Renderer* r, SDL_Texture* texture, const SDL_FRect* from, const SDL_FRect* to) {
  Picked out{texture, {}, from};
  if (r == nullptr || texture == nullptr || to == nullptr) {
    return out;  // SDL says what is wrong, or fills the target.
  }
  const float w = from != nullptr ? from->w : static_cast<float>(texture->w);
  const float h = from != nullptr ? from->h : static_cast<float>(texture->h);
  if (SDL_Texture* const copy = chosen(r, texture, w, h, to->w, to->h)) {
    out.texture = copy;
    if (from != nullptr) {
      const float fx = static_cast<float>(copy->w) / static_cast<float>(texture->w);
      const float fy = static_cast<float>(copy->h) / static_cast<float>(texture->h);
      out.from = {from->x * fx, from->y * fy, from->w * fx, from->h * fy};
    }
  }
  return out;
}

}  // namespace

bool renderPicture(SDL_Renderer* renderer, SDL_Texture* texture, const SDL_FRect* from,
                   const SDL_FRect* to) {
  const Picked p = pick(renderer, texture, from, to);
  return SDL_RenderTexture(renderer, p.texture,
                           p.texture != texture && from != nullptr ? &p.from : from, to);
}

bool renderPictureRotated(SDL_Renderer* renderer, SDL_Texture* texture, const SDL_FRect* from,
                          const SDL_FRect* to, double angle, const SDL_FPoint* center,
                          SDL_FlipMode flip) {
  const Picked p = pick(renderer, texture, from, to);
  return SDL_RenderTextureRotated(renderer, p.texture,
                                  p.texture != texture && from != nullptr ? &p.from : from, to,
                                  angle, center, flip);
}

bool renderPictureNine(SDL_Renderer* renderer, SDL_Texture* texture, float left, float right,
                       float top, float bottom, float scale, const SDL_FRect& to) {
  SDL_Texture* drawn = texture;
  float fx = 1.0F;
  float fy = 1.0F;
  // The corners and edges are drawn at `scale`, whatever the middle does.
  if (renderer != nullptr && texture != nullptr && scale > 0.0F) {
    const float w = static_cast<float>(texture->w);
    const float h = static_cast<float>(texture->h);
    if (SDL_Texture* const copy = chosen(renderer, texture, w, h, w * scale, h * scale)) {
      drawn = copy;
      fx = static_cast<float>(copy->w) / w;
      fy = static_cast<float>(copy->h) / h;
    }
  }
  return SDL_RenderTexture9Grid(renderer, drawn, nullptr, left * fx, right * fx, top * fy,
                                bottom * fy, scale / fx, &to);
}

std::size_t reducedBytes() noexcept { return alive; }

}  // namespace pinball
