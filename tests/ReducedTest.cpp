// Pictures drawn much smaller than they are (platform/Reduced.hpp), on a
// software renderer in memory: a line one pixel wide is kept, its colour is
// not mixed with that of clear pixels, and the copies go with the picture.

#include <SDL3/SDL.h>

#include <algorithm>
#include <cstdio>
#include <cstdlib>

#include "platform/Reduced.hpp"

namespace {

int failures = 0;

void check(bool ok, const char* what) {
  if (!ok) {
    std::fprintf(stderr, "FAIL: %s\n", what);
    ++failures;
  }
}

constexpr int kEdge = 256;
constexpr int kSmall = kEdge / 4;

// White vertical lines, one pixel wide and eight apart, on clear black.
SDL_Texture* lines(SDL_Renderer* r) {
  SDL_Surface* const s = SDL_CreateSurface(kEdge, kEdge, SDL_PIXELFORMAT_RGBA32);
  if (s == nullptr) {
    return nullptr;
  }
  SDL_ClearSurface(s, 0.0F, 0.0F, 0.0F, 0.0F);
  for (int x = 0; x < kEdge; x += 8) {
    const SDL_Rect line{x, 0, 1, kEdge};
    SDL_FillSurfaceRect(s, &line, SDL_MapSurfaceRGBA(s, 255, 255, 255, 255));
  }
  SDL_Texture* const t = SDL_CreateTextureFromSurface(r, s);
  SDL_DestroySurface(s);
  SDL_SetTextureScaleMode(t, SDL_SCALEMODE_LINEAR);
  SDL_SetTextureBlendMode(t, SDL_BLENDMODE_BLEND);
  return t;
}

struct Lit {
  int least;  // Of the red of the pixels in a row.
  int most;
  int mean;
};

// The middle row of the first `width` pixels.
Lit row(SDL_Renderer* r, int width) {
  Lit out{255, 0, 0};
  const SDL_Rect area{0, kSmall / 2, width, 1};
  SDL_Surface* const read = SDL_RenderReadPixels(r, &area);
  int sum = 0;
  for (int x = 0; read != nullptr && x < width; ++x) {
    Uint8 red = 0;
    SDL_ReadSurfacePixel(read, x, 0, &red, nullptr, nullptr, nullptr);
    out.least = std::min<int>(out.least, red);
    out.most = std::max<int>(out.most, red);
    sum += red;
  }
  SDL_DestroySurface(read);
  out.mean = sum / width;
  return out;
}

void clear(SDL_Renderer* r, Uint8 grey) {
  SDL_SetRenderDrawColor(r, grey, grey, grey, 255);
  SDL_RenderClear(r);
}

bool near(int value, int wanted) { return std::abs(value - wanted) <= 4; }

}  // namespace

int main() {
  SDL_Surface* const screen = SDL_CreateSurface(kEdge, kEdge, SDL_PIXELFORMAT_RGBA32);
  SDL_Renderer* const r = screen != nullptr ? SDL_CreateSoftwareRenderer(screen) : nullptr;
  SDL_Texture* const t = r != nullptr ? lines(r) : nullptr;
  if (t == nullptr) {
    std::fprintf(stderr, "no software renderer: %s\n", SDL_GetError());
    return EXIT_FAILURE;
  }
  // An eighth of a row is line: 32 of 255 on average, over black.
  const SDL_FRect small{0, 0, kSmall, kSmall};
  clear(r, 0);
  check(pinball::renderPicture(r, t, nullptr, &small), "drawn");
  Lit got = row(r, kSmall);
  check(near(got.mean, 32), "a line a pixel wide is kept at a quarter of the size");
  check(pinball::reducedBytes() == 4U * (128U * 128U + 64U * 64U), "two copies made");

  // Over white the clear black between the lines darkens nothing.
  clear(r, 255);
  pinball::renderPicture(r, t, nullptr, &small);
  got = row(r, kSmall);
  check(got.least >= 250, "clear pixels add no colour");

  clear(r, 0);
  SDL_SetTextureAlphaModFloat(t, 0.5F);
  pinball::renderPicture(r, t, nullptr, &small);
  check(near(row(r, kSmall).mean, 16), "the alpha mod fades the copy");
  SDL_SetTextureAlphaModFloat(t, 1.0F);

  clear(r, 0);
  SDL_SetTextureBlendMode(t, SDL_BLENDMODE_ADD);
  SDL_SetTextureColorMod(t, 128, 128, 128);
  pinball::renderPicture(r, t, nullptr, &small);
  check(near(row(r, kSmall).mean, 16), "added light and the colour mod apply");
  SDL_SetTextureColorMod(t, 255, 255, 255);
  SDL_SetTextureBlendMode(t, SDL_BLENDMODE_BLEND);

  // Part of the picture: the source is in the picture's own pixels.
  clear(r, 0);
  const SDL_FRect part{128, 0, 128, 256};
  const SDL_FRect half{0, 0, kSmall / 2.0F, kSmall};
  pinball::renderPicture(r, t, &part, &half);
  check(near(row(r, kSmall / 2).mean, 32), "a part of the picture");
  got = row(r, kSmall);
  check(got.mean <= 20, "and no wider than asked");

  // The render scale counts: 64 units at twice is half the size.
  const std::size_t before = pinball::reducedBytes();
  SDL_Texture* const other = lines(r);
  SDL_SetRenderScale(r, 3.0F, 3.0F);
  pinball::renderPicture(r, other, nullptr, &small);
  check(pinball::reducedBytes() == before, "no copy under half the size");
  SDL_SetRenderScale(r, 1.0F, 1.0F);
  const SDL_FRect box{0, 0, kSmall, kSmall};
  check(pinball::renderPictureNine(r, other, 32, 32, 32, 32, 0.25F, box), "nine slices drawn");
  check(pinball::reducedBytes() > before, "nine slices use a copy");

  SDL_DestroyTexture(other);
  SDL_DestroyTexture(t);
  check(pinball::reducedBytes() == 0, "the copies go with their picture");
  SDL_DestroyRenderer(r);
  SDL_DestroySurface(screen);
  return failures == 0 ? EXIT_SUCCESS : EXIT_FAILURE;
}
