#pragma once

#include <SDL3/SDL.h>

#include <algorithm>
#include <array>
#include <cstddef>
#include <cstdint>
#include <cstdio>

// Test builds only (PINBALL_FRAME_STATS): the frame rate and the slowest frames,
// written in the top left corner just before each frame is shown.
namespace pinball {

class FrameStats {
 public:
  void draw(SDL_Renderer* renderer) {
    const std::uint64_t now = SDL_GetTicksNS();
    const float ms = previous_ == 0 ? 0.0F : static_cast<float>(now - previous_) / 1.0e6F;
    previous_ = now;
    // A gap of half a second is the app having been away, not a slow frame.
    if (ms > 0.0F && ms < 500.0F) {
      frames_[next_ % frames_.size()] = ms;
      ++next_;
    }
    if (now - written_ > 500'000'000U && next_ > 0) {
      written_ = now;
      write(renderer);
    }
    SDL_Rect safe{};
    float sx = 1.0F;
    float sy = 1.0F;
    SDL_GetRenderScale(renderer, &sx, &sy);
    SDL_GetRenderSafeArea(renderer, &safe);
    SDL_SetRenderScale(renderer, sx * 2.0F, sy * 2.0F);
    const float x = static_cast<float>(safe.x) * 0.5F + 2.0F;
    const float y = static_cast<float>(safe.y) * 0.5F + 2.0F;
    const SDL_FRect behind{x - 2.0F, y - 2.0F,
                           static_cast<float>(SDL_strlen(line_.data())) * 8.0F + 4.0F, 12.0F};
    SDL_SetRenderDrawColor(renderer, 0, 0, 0, 255);
    SDL_RenderFillRect(renderer, &behind);
    SDL_SetRenderDrawColor(renderer, 255, 255, 255, 255);
    SDL_RenderDebugText(renderer, x, y, line_.data());
    SDL_SetRenderScale(renderer, sx, sy);
  }

 private:
  // Over the last 600 frames: the mean rate, the slowest, the slowest in a
  // hundred, and how many ran past the screen's own frame by a quarter.
  void write(SDL_Renderer* renderer) {
    const std::size_t count = std::min(next_, frames_.size());
    std::array<float, 600> sorted = frames_;
    std::sort(sorted.begin(), sorted.begin() + static_cast<std::ptrdiff_t>(count));
    float total = 0.0F;
    for (std::size_t i = 0; i < count; ++i) {
      total += sorted[i];
    }
    const SDL_DisplayMode* mode = SDL_GetCurrentDisplayMode(
        SDL_GetDisplayForWindow(SDL_GetRenderWindow(renderer)));
    const float hz = mode != nullptr && mode->refresh_rate > 0.0F ? mode->refresh_rate : 60.0F;
    std::size_t late = 0;
    for (std::size_t i = 0; i < count; ++i) {
      late += sorted[i] > 1250.0F / hz ? 1U : 0U;
    }
    std::snprintf(line_.data(), line_.size(), "%.0f/%.0f 99%%%.1f max%.1f late%zu",
                  static_cast<double>(1000.0F * static_cast<float>(count) / total),
                  static_cast<double>(hz),
                  static_cast<double>(sorted[(count - 1) * 99 / 100]),
                  static_cast<double>(sorted[count - 1]), late);
  }

  std::array<float, 600> frames_{};
  std::array<char, 64> line_{};
  std::size_t next_ = 0;
  std::uint64_t previous_ = 0;
  std::uint64_t written_ = 0;
};

}  // namespace pinball
