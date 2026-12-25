#pragma once

#include <SDL3/SDL.h>

#include <cstddef>
#include <memory>
#include <vector>

#include "platform/Assets.hpp"

// Pictures decoded off the main thread, waiting to become textures on it.
// The list is filled by one thread and, once that thread is done with it,
// emptied by the main thread: never both at once.
namespace pinball {

class Uploads {
 public:
  // `into` receives the texture once all of it is there, and must stay where
  // it is until then. A null picture counts as a failure.
  void add(TexturePtr& into, SurfacePtr pixels);
  // The same for an INDEX8 picture that is to stay one byte a pixel, with its
  // palette. (add() makes every picture RGBA32.)
  void addIndexed(TexturePtr& into, SurfacePtr pixels);
  // Creates textures until about budgetNs have passed (at least one piece; 0:
  // all of them). False once any has failed; the others are still made.
  bool upload(SDL_Renderer* renderer, Uint64 budgetNs);
  // The same, for a caller that goes on without the failed ones: true once
  // there is nothing left to make.
  bool finish(SDL_Renderer* renderer, Uint64 budgetNs);
  [[nodiscard]] bool done() const noexcept { return next_ == waiting_.size(); }
  [[nodiscard]] bool failed() const noexcept { return failed_; }
  [[nodiscard]] std::size_t size() const noexcept { return waiting_.size(); }
  // Forgets those added after the first `size`.
  void truncate(std::size_t size);

 private:
  struct Waiting {
    TexturePtr* into;
    SurfacePtr pixels;
  };

  std::vector<Waiting> waiting_;
  std::size_t next_ = 0;
  TexturePtr part_;  // The one being filled, strip by strip.
  int row_ = 0;
  bool failed_ = false;
};

}  // namespace pinball
