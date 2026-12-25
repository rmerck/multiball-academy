#pragma once

#include <SDL3/SDL.h>

#include <algorithm>
#include <array>
#include <cstddef>
#include <cstdint>

#include "platform/Assets.hpp"

namespace pinball {

// A cell of an RGBA picture, its brightness in `colour` with a quarter of the
// picture as it was: the design's tint for a light.
inline SurfacePtr tinted(const SDL_Surface* sheet, SDL_Rect cell,
                  const std::array<std::uint8_t, 3>& colour) {
  if (sheet == nullptr) {
    return {};
  }
  SurfacePtr out(SDL_CreateSurface(cell.w, cell.h, SDL_PIXELFORMAT_RGBA32));
  for (int y = 0; out && y < cell.h; ++y) {
    const auto* from = static_cast<const Uint8*>(sheet->pixels) +
                       static_cast<std::ptrdiff_t>(cell.y + y) * sheet->pitch +
                       static_cast<std::ptrdiff_t>(cell.x) * 4;
    auto* to = static_cast<Uint8*>(out->pixels) + static_cast<std::ptrdiff_t>(y) * out->pitch;
    for (int x = 0; x < cell.w; ++x, from += 4, to += 4) {
      const float lum = 0.299F * static_cast<float>(from[0]) +
                        0.587F * static_cast<float>(from[1]) +
                        0.114F * static_cast<float>(from[2]);
      for (std::size_t c = 0; c < 3; ++c) {
        to[c] = static_cast<Uint8>(
            std::min(255.0F, lum * static_cast<float>(colour[c]) / 255.0F * 1.15F +
                                 static_cast<float>(from[c]) * 0.25F));
      }
      to[3] = from[3];
    }
  }
  return out;
}

}  // namespace pinball
