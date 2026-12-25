#include "platform/DeckLight.hpp"
#include "platform/Reduced.hpp"

#include <algorithm>
#include <cmath>
#include <cstdint>
#include <numeric>

#include "core/pack/FlashPlaces.hpp"

namespace pinball::deck {

namespace {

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
        const float lum = pack::dimmed(gi) * (from + (to - from) * gi * falls);
        const float surf = pack::takesTint(lum);
        out[i][x] = static_cast<Uint8>(falls * surf * 255.0F + 0.5F);
      }
      bright[3] = m[0];
    }
  }
  return true;
}

std::vector<pack::Spot> spotsOf(const SDL_Surface& background, const SDL_Surface& lit,
                                const pack::TableSpec& spec) {
  using Places = pack::FlashPlaces;
  // A block is what four points of the largest usual display show.
  constexpr float kBlock = 2.8F;
  const auto blocks = [](float length, int places) {
    return std::max(3, static_cast<int>(std::lround(length / static_cast<float>(places) / kBlock)));
  };
  const int across = blocks(spec.width, Places::kColumns);
  const int down = blocks(spec.height, Places::kRows);
  const int wide = across * Places::kColumns;
  const int high = down * Places::kRows;
  if (background.w < wide || background.h < high) {
    return {};
  }
  // The mean of each block's pixels.
  std::vector<pack::Spot> all(static_cast<std::size_t>(wide) * static_cast<std::size_t>(high));
  for (int y = 0; y < high; ++y) {
    const int top = y * background.h / high;
    const int bottom = (y + 1) * background.h / high;
    for (int x = 0; x < wide; ++x) {
      const int left = x * background.w / wide;
      const int right = (x + 1) * background.w / wide;
      std::array<std::uint32_t, 7> sum{};
      for (int py = top; py < bottom; ++py) {
        const Uint8* dark = row(background, py) + static_cast<std::ptrdiff_t>(left) * 4;
        const Uint8* bright = row(lit, py) + static_cast<std::ptrdiff_t>(left) * 4;
        for (int px = left; px < right; ++px, dark += 4, bright += 4) {
          for (std::size_t c = 0; c < 3; ++c) {
            sum[c] += dark[c];
            sum[c + 3] += bright[c];
          }
          sum[6] += bright[3];
        }
      }
      const float part = 1.0F / (255.0F * static_cast<float>((bottom - top) * (right - left)));
      pack::Spot& spot = all[static_cast<std::size_t>(y * wide + x)];
      for (std::size_t c = 0; c < 3; ++c) {
        spot.dark[c] = static_cast<float>(sum[c]) * part;
        spot.lit[c] = static_cast<float>(sum[c + 3]) * part;
      }
      spot.falls = static_cast<float>(sum[6]) * part;
    }
  }
  // How much brighter it gets, dark to dim, dim to bright and on, without a
  // colour and with one.
  const auto answers = [](const pack::Spot& spot) {
    constexpr std::array<std::array<float, 2>, 3> kSteps{{{0.1F, 0.3F}, {0.4F, 0.6F}, {0.6F, 0.9F}}};
    float out = 0.0F;
    for (const auto& [from, to] : kSteps) {
      for (const float share : {0.0F, 1.0F}) {
        out += std::abs(pack::shineOf(spot, {to, {}, share}).light -
                        pack::shineOf(spot, {from, {}, share}).light);
      }
    }
    return out;
  };
  std::vector<pack::Spot> out;
  out.reserve(Places::kCells * Places::kSpots);
  std::vector<std::pair<float, std::size_t>> order;
  for (int place = 0; place < static_cast<int>(Places::kCells); ++place) {
    order.clear();
    for (int y = 0; y < down; ++y) {
      for (int x = 0; x < across; ++x) {
        const auto i = static_cast<std::size_t>((place / Places::kColumns * down + y) * wide +
                                                place % Places::kColumns * across + x);
        order.emplace_back(answers(all[i]), i);
      }
    }
    std::ranges::sort(order);
    for (std::size_t k = 0; k < Places::kSpots; ++k) {
      out.push_back(all[order[(2 * k + 1) * order.size() / (2 * Places::kSpots)].second]);
    }
  }
  return out;
}

void drawBase(SDL_Renderer* renderer, SDL_Texture* background, SDL_Texture* lit,
              const SDL_FRect& area, float gi) {
  gi = std::clamp(gi, 0.0F, 1.0F);
  // Dimming both before the blend is dimming the blend.
  const float k = pack::dimmed(gi);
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
  const float strength = pack::tintStrength(gi, share);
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
