#pragma once

#include <SDL3/SDL.h>

#include <algorithm>

namespace pinball {

// The largest rectangle of the picture's own shape in the middle of `in`.
inline SDL_FRect fitted(SDL_Texture* art, const SDL_FRect& in) {
  float w = 0.0F;
  float h = 0.0F;
  if (art == nullptr || !SDL_GetTextureSize(art, &w, &h) || w <= 0.0F || h <= 0.0F) {
    return in;
  }
  const float s = std::min(in.w / w, in.h / h);
  return {in.x + (in.w - w * s) * 0.5F, in.y + (in.h - h * s) * 0.5F, w * s, h * s};
}

}  // namespace pinball
