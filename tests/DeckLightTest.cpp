// The table's light made by the design's rule (platform/DeckLight.hpp): what
// the renderer puts out, pixel by pixel, against the formula worked out here
// from the painting, its lit twin and the mask. Loads them the way the game
// does, draws into memory with SDL's software renderer (or, named as a second
// argument, another driver behind a hidden window, and held closer).
//   deck_light_tests <assets/tables> [driver]
#include <SDL3/SDL.h>

#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <string>
#include <vector>

#include "Check.hpp"
#include "platform/DeckLight.hpp"
#include "platform/Uploads.hpp"

namespace {

namespace deck = pinball::deck;
using pinball::SurfacePtr;
using pinball::TexturePtr;

SurfacePtr rgba(const std::string& path) {
  SurfacePtr s(SDL_LoadPNG(path.c_str()));
  if (s && s->format != SDL_PIXELFORMAT_RGBA32) {
    s.reset(SDL_ConvertSurface(s.get(), SDL_PIXELFORMAT_RGBA32));
  }
  return s;
}

const Uint8* at(const SDL_Surface& s, int x, int y) {
  return static_cast<const Uint8*>(s.pixels) + static_cast<std::ptrdiff_t>(y) * s.pitch + x * 4;
}

struct Tint {
  const char* name;
  SDL_Color colour;
  float share;  // 0: none.
};

// The design's rule, as written, in levels of 0 to 255.
std::array<float, 3> formula(const Uint8* dark, const Uint8* lit, float mask, float gi,
                             const Tint& tint) {
  const float blend = std::clamp(gi * mask, 0.0F, 1.0F);
  std::array<float, 3> base{};
  for (std::size_t c = 0; c < 3; ++c) {
    base[c] = static_cast<float>(dark[c]) +
              (static_cast<float>(lit[c]) - static_cast<float>(dark[c])) * blend;
    if (gi < 0.35F) {
      base[c] *= 0.42F + 0.58F * (gi / 0.35F);
    }
  }
  if (tint.share > 0.0F) {
    const float lum = (0.299F * base[0] + 0.587F * base[1] + 0.114F * base[2]) / 255.0F;
    const float surf = std::clamp((lum - 0.028F) / 0.24F, 0.03F, 1.0F);
    const float add = 0.26F * std::max(0.30F, gi) * mask * surf * tint.share;
    const std::array<Uint8, 3> to{tint.colour.r, tint.colour.g, tint.colour.b};
    for (std::size_t c = 0; c < 3; ++c) {
      base[c] = std::min(255.0F, base[c] + add * static_cast<float>(to[c]));
    }
  }
  return base;
}

struct Error {
  float worst = 0.0F;
  double mean = 0.0;
  float p999 = 0.0F;
};

Error compare(const SDL_Surface& drawn, const SDL_Surface& dark, const SDL_Surface& lit,
              const SDL_Surface& mask, float gi, const Tint& tint) {
  Error out;
  std::array<std::uint64_t, 2560> tally{};  // Tenths of a level.
  std::uint64_t n = 0;
  for (int y = 0; y < drawn.h; ++y) {
    for (int x = 0; x < drawn.w; ++x) {
      const float m = static_cast<float>(at(mask, x, y)[0]) / 255.0F;
      const auto want = formula(at(dark, x, y), at(lit, x, y), m, gi, tint);
      const Uint8* got = at(drawn, x, y);
      float e = 0.0F;
      for (std::size_t c = 0; c < 3; ++c) {
        e = std::max(e, std::abs(static_cast<float>(got[c]) - want[c]));
      }
      out.worst = std::max(out.worst, e);
      out.mean += static_cast<double>(e);
      ++tally[std::min<std::size_t>(tally.size() - 1, static_cast<std::size_t>(e * 10.0F))];
      ++n;
    }
  }
  out.mean /= static_cast<double>(n);
  std::uint64_t under = 0;
  for (std::size_t i = 0; i < tally.size(); ++i) {
    under += tally[i];
    if (under * 1000 >= n * 999) {
      out.p999 = static_cast<float>(i) / 10.0F;
      break;
    }
  }
  return out;
}

}  // namespace

int main(int argc, char** argv) {
  if (argc < 2) {
    std::fprintf(stderr, "usage: deck_light_tests <assets/tables> [driver]\n");
    return 2;
  }
  const std::string folder = std::string(argv[1]) + "/abyss_carnival/";
  const SurfacePtr dark = rgba(folder + "background.png");
  const SurfacePtr lit = rgba(folder + "background_lit.png");
  const SurfacePtr mask = rgba(folder + "gi.png");
  CHECK(dark && lit && mask);
  if (!dark || !lit || !mask) {
    return 1;
  }
  const int w = dark->w;
  const int h = dark->h;

  SDL_Window* window = nullptr;
  SurfacePtr canvas;
  SDL_Renderer* renderer = nullptr;
  SDL_Texture* target = nullptr;
  if (argc > 2) {
    CHECK(SDL_Init(SDL_INIT_VIDEO));
    window = SDL_CreateWindow("deck", 64, 64, SDL_WINDOW_HIDDEN);
    renderer = SDL_CreateRenderer(window, argv[2]);
    CHECK(renderer != nullptr);
    target = SDL_CreateTexture(renderer, SDL_PIXELFORMAT_ARGB8888, SDL_TEXTUREACCESS_TARGET, w, h);
    CHECK(target != nullptr && SDL_SetRenderTarget(renderer, target));
  } else {
    canvas.reset(SDL_CreateSurface(w, h, SDL_PIXELFORMAT_ARGB8888));
    renderer = SDL_CreateSoftwareRenderer(canvas.get());
  }
  CHECK(renderer != nullptr);
  if (renderer == nullptr) {
    return 1;
  }

  // Bake a copy of the lit picture (the formula needs it as it was), and put
  // everything up as the game does.
  SurfacePtr baked(SDL_DuplicateSurface(lit.get()));
  std::array<SurfacePtr, deck::kTintMaps> maps;
  CHECK(baked && deck::bake(*dark, *baked, *mask, maps));
  pinball::Uploads uploads;
  TexturePtr background;
  TexturePtr bright;
  std::array<TexturePtr, deck::kTintMaps> tints;
  uploads.add(background, SurfacePtr(SDL_DuplicateSurface(dark.get())));
  uploads.add(bright, std::move(baked));
  for (std::size_t i = 0; i < tints.size(); ++i) {
    uploads.addIndexed(tints[i], std::move(maps[i]));
  }
  CHECK(uploads.upload(renderer, 0));
  std::array<SDL_Texture*, deck::kTintMaps> raw{};
  for (std::size_t i = 0; i < raw.size(); ++i) {
    raw[i] = tints[i].get();
    CHECK(raw[i] != nullptr && raw[i]->format == SDL_PIXELFORMAT_INDEX8);
  }
  std::printf("tint maps: %zu of %dx%d, %.1f MB in all\n", deck::kTintMaps, w, h,
              static_cast<double>(deck::kTintMaps) * w * h / 1.0e6);

  // Levels the maps are baked at, and between and outside them.
  constexpr std::array<float, 9> kGi{0.0F, 0.08F, 0.22F, 0.30F, 0.40F, 0.55F, 0.70F, 0.90F, 1.0F};
  constexpr std::array<Tint, 5> kTints{{{"none", {0, 0, 0, 255}, 0.0F},
                                        {"cyan", {0, 245, 255, 255}, 1.0F},
                                        {"magenta", {255, 30, 185, 255}, 1.0F},
                                        {"red", {255, 32, 60, 255}, 0.5F},
                                        {"white", {255, 255, 255, 255}, 1.0F}}};
  // SDL's software renderer cuts its products short where a GPU rounds them,
  // at every step, so it is allowed more.
  const float rounding = argc > 2 ? 1.5F : 4.0F;
  const SDL_FRect whole{0.0F, 0.0F, static_cast<float>(w), static_cast<float>(h)};
  for (const float gi : kGi) {
    for (const Tint& tint : kTints) {
      SDL_SetRenderDrawColor(renderer, 0, 0, 0, 255);
      SDL_RenderClear(renderer);
      deck::drawBase(renderer, background.get(), bright.get(), whole, gi);
      deck::drawTint(renderer, raw, whole, gi, tint.colour, tint.share);
      SurfacePtr read(SDL_RenderReadPixels(renderer, nullptr));
      SurfacePtr drawn(read ? SDL_ConvertSurface(read.get(), SDL_PIXELFORMAT_RGBA32) : nullptr);
      CHECK(drawn != nullptr);
      if (!drawn) {
        continue;
      }
      const Error e = compare(*drawn, *dark, *lit, *mask, gi, tint);
      std::printf("gi %.2f %-8s max %5.1f  p99.9 %4.1f  mean %.2f\n", static_cast<double>(gi),
                  tint.name, static_cast<double>(e.worst), static_cast<double>(e.p999), e.mean);
      const bool mapped = std::ranges::find(deck::kTintLevels, gi) != deck::kTintLevels.end();
      if (tint.share <= 0.0F) {
        // The blend: the renderer's rounding and no more.
        CHECK(e.worst <= rounding);
      } else if (mapped) {
        // The tint at a level it has a map for: rounding again.
        CHECK(e.worst <= rounding + 0.5F);
      } else if (gi >= deck::kTintLevels.front() && gi <= deck::kTintLevels.back()) {
        // Between two maps: the one approximation.
        CHECK(e.worst <= 10.0F);
        CHECK(e.p999 <= rounding + 4.0F);
        CHECK(e.mean <= static_cast<double>(rounding));
      } else {
        // Past the outer maps (tilt, or light no show asks for).
        CHECK(e.worst <= 17.0F);  // A few pixels of the brightest paint.
        CHECK(e.mean <= static_cast<double>(rounding) + 1.6);
      }
    }
  }

  background.reset();
  bright.reset();
  for (TexturePtr& t : tints) {
    t.reset();
  }
  SDL_DestroyTexture(target);
  SDL_DestroyRenderer(renderer);
  SDL_DestroyWindow(window);
  std::printf("%ld checks, %d failures\n", pinball_test::checks(), pinball_test::failures());
  SDL_Quit();
  return pinball_test::failures() == 0 ? 0 : 1;
}
