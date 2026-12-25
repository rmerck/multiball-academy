#include "platform/DeckLight.hpp"
#include "platform/Reduced.hpp"

#include <algorithm>
#include <cstdint>

namespace pinball::deck {

namespace {

float dimmed(float gi) noexcept { return gi < 0.35F ? 0.42F + 0.58F * (gi / 0.35F) : 1.0F; }

float luminance(const Uint8* p) noexcept {
  return (0.299F * static_cast<float>(p[0]) + 0.587F * static_cast<float>(p[1]) +
          0.114F * static_cast<float>(p[2])) /
         255.0F;
}

Uint8* row(const SDL_Surface& s, int y) noexcept {
  return static_cast<Uint8*>(s.pixels) + static_cast<std::ptrdiff_t>(y) * s.pitch;
}

// One byte a pixel, each value its own grey.
SurfacePtr greyMap(int w, int h) {
  SurfacePtr out(SDL_CreateSurface(w, h, SDL_PIXELFORMAT_INDEX8));
  SDL_Palette* const palette = out ? SDL_CreateSurfacePalette(out.get()) : nullptr;
  if (palette == nullptr) {
    return nullptr;
  }
  std::array<SDL_Color, 256> greys{};
  for (std::size_t i = 0; i < greys.size(); ++i) {
    const auto v = static_cast<Uint8>(i);
    greys[i] = {v, v, v, 255};
  }
  if (!SDL_SetPaletteColors(palette, greys.data(), 0, static_cast<int>(greys.size()))) {
    return nullptr;
  }
  return out;
}

}  // namespace

bool masked(const pack::TableSpec& spec) noexcept {
  return spec.presentation.policy.composite && !spec.backgroundLit.empty() && !spec.giMask.empty();
}

bool bake(const SDL_Surface& background, SDL_Surface& lit, const SDL_Surface& mask,
          std::array<SurfacePtr, kTintMaps>& maps) {
  const int w = background.w;
  const int h = background.h;
  if (background.format != SDL_PIXELFORMAT_RGBA32 || lit.format != SDL_PIXELFORMAT_RGBA32 ||
      lit.w != w || lit.h != h || mask.w != w || mask.h != h) {
    return false;
  }
  // Whatever the mask was saved as (grey, as a rule).
  const SurfacePtr where(
      SDL_ConvertSurface(const_cast<SDL_Surface*>(&mask), SDL_PIXELFORMAT_RGBA32));
  if (!where) {
    return false;
  }
  for (SurfacePtr& map : maps) {
    map = greyMap(w, h);
    if (!map) {
      return false;
    }
  }
  for (int y = 0; y < h; ++y) {
    const Uint8* dark = row(background, y);
    Uint8* bright = row(lit, y);
    const Uint8* m = row(*where, y);
    std::array<Uint8*, kTintMaps> out{};
    for (std::size_t i = 0; i < kTintMaps; ++i) {
      out[i] = row(*maps[i], y);
    }
    for (int x = 0; x < w; ++x, dark += 4, bright += 4, m += 4) {
      const float falls = static_cast<float>(m[0]) / 255.0F;
      const float from = luminance(dark);
      const float to = luminance(bright);
      for (std::size_t i = 0; i < kTintMaps; ++i) {
        const float gi = kTintLevels[i];
        const float lum = dimmed(gi) * (from + (to - from) * gi * falls);
        const float surf = std::clamp((lum - 0.028F) / 0.24F, 0.03F, 1.0F);
        out[i][x] = static_cast<Uint8>(falls * surf * 255.0F + 0.5F);
      }
      bright[3] = m[0];
    }
  }
  return true;
}

void drawBase(SDL_Renderer* renderer, SDL_Texture* background, SDL_Texture* lit,
              const SDL_FRect& area, float gi) {
  gi = std::clamp(gi, 0.0F, 1.0F);
  // Dimming both before the blend is dimming the blend.
  const float k = dimmed(gi);
  SDL_SetTextureColorModFloat(background, k, k, k);
  renderPicture(renderer, background, nullptr, &area);
  SDL_SetTextureColorModFloat(background, 1.0F, 1.0F, 1.0F);
  // The lit picture's alpha is the mask: together with this, gi * mask.
  SDL_SetTextureColorModFloat(lit, k, k, k);
  SDL_SetTextureAlphaModFloat(lit, gi);
  renderPicture(renderer, lit, nullptr, &area);
  SDL_SetTextureColorModFloat(lit, 1.0F, 1.0F, 1.0F);
  SDL_SetTextureAlphaModFloat(lit, 1.0F);
}

void drawTint(SDL_Renderer* renderer, const std::array<SDL_Texture*, kTintMaps>& maps,
              const SDL_FRect& area, float gi, SDL_Color tint, float share) {
  gi = std::clamp(gi, 0.0F, 1.0F);
  const float strength = 0.26F * std::max(0.30F, gi) * std::clamp(share, 0.0F, 1.0F);
  if (strength <= 0.0F) {
    return;
  }
  std::size_t i = 0;
  while (i + 2 < kTintMaps && gi >= kTintLevels[i + 1]) {
    ++i;
  }
  const float t = std::clamp((gi - kTintLevels[i]) / (kTintLevels[i + 1] - kTintLevels[i]), 0.0F,
                             1.0F);
  const auto add = [&](SDL_Texture* map, float weight) {
    if (weight <= 0.0F) {
      return;
    }
    SDL_SetTextureBlendMode(map, SDL_BLENDMODE_ADD);
    SDL_SetTextureColorMod(map, tint.r, tint.g, tint.b);
    SDL_SetTextureAlphaModFloat(map, weight);
    renderPicture(renderer, map, nullptr, &area);
  };
  add(maps[i], strength * (1.0F - t));
  add(maps[i + 1], strength * t);
}

}  // namespace pinball::deck
