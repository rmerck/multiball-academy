#include "platform/Uploads.hpp"

#include <algorithm>
#include <utility>

namespace pinball {

namespace {
// How much of a large picture goes up at a time.
constexpr int kStripPixels = 256 * 1024;
}  // namespace

void Uploads::add(TexturePtr& into, SurfacePtr pixels) {
  if (pixels && pixels->format != SDL_PIXELFORMAT_RGBA32) {
    pixels.reset(SDL_ConvertSurface(pixels.get(), SDL_PIXELFORMAT_RGBA32));
  }
  failed_ = failed_ || !pixels;
  waiting_.push_back({&into, std::move(pixels)});
}

void Uploads::addIndexed(TexturePtr& into, SurfacePtr pixels) {
  if (pixels && (pixels->format != SDL_PIXELFORMAT_INDEX8 ||
                 SDL_GetSurfacePalette(pixels.get()) == nullptr)) {
    pixels.reset();
  }
  failed_ = failed_ || !pixels;
  waiting_.push_back({&into, std::move(pixels)});
}

bool Uploads::upload(SDL_Renderer* renderer, Uint64 budgetNs) {
  const Uint64 started = SDL_GetTicksNS();
  // One that cannot be made is left empty; the rest are made all the same.
  const auto drop = [this](const char* what) {
    SDL_LogError(SDL_LOG_CATEGORY_APPLICATION, "%s: %s", what, SDL_GetError());
    failed_ = true;
    part_.reset();
    waiting_[next_++].pixels.reset();
  };
  while (!done()) {
    Waiting& next = waiting_[next_];
    if (!next.pixels) {
      ++next_;  // add() has counted it as failed.
      continue;
    }
    const SDL_Surface& s = *next.pixels;
    if (!part_) {
      part_.reset(SDL_CreateTexture(renderer, s.format, SDL_TEXTUREACCESS_STATIC, s.w, s.h));
      row_ = 0;
      if (!part_) {
        drop("SDL_CreateTexture");
        continue;
      }
      if (s.format == SDL_PIXELFORMAT_INDEX8 &&
          !SDL_SetTexturePalette(part_.get(), SDL_GetSurfacePalette(next.pixels.get()))) {
        drop("SDL_SetTexturePalette");
        continue;
      }
      SDL_SetTextureScaleMode(part_.get(), SDL_SCALEMODE_LINEAR);
      SDL_SetTextureBlendMode(part_.get(), SDL_BLENDMODE_BLEND);
    }
    const SDL_Rect strip{0, row_, s.w, std::min(s.h - row_, std::max(1, kStripPixels / s.w))};
    const auto* from = static_cast<const Uint8*>(s.pixels) +
                       static_cast<std::ptrdiff_t>(row_) * s.pitch;
    if (!SDL_UpdateTexture(part_.get(), &strip, from, s.pitch)) {
      drop("SDL_UpdateTexture");
      continue;
    }
    row_ += strip.h;
    if (row_ >= s.h) {
      *next.into = std::move(part_);
      next.pixels.reset();
      ++next_;
    }
    if (budgetNs != 0 && SDL_GetTicksNS() - started >= budgetNs) {
      break;
    }
  }
  return !failed_;
}

bool Uploads::finish(SDL_Renderer* renderer, Uint64 budgetNs) {
  (void)upload(renderer, budgetNs);
  return done();
}

void Uploads::truncate(std::size_t size) {
  waiting_.resize(size);
  failed_ = std::ranges::any_of(waiting_, [](const Waiting& w) { return !w.pixels; });
}

}  // namespace pinball
