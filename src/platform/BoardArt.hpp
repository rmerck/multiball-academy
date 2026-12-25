#pragma once

#include <SDL3/SDL.h>

#include <array>
#include <atomic>
#include <cstdint>
#include <map>
#include <string>

#include "core/pack/ShowSpec.hpp"
#include "core/ScreenLayout.hpp"
#include "platform/Assets.hpp"
#include "platform/Uploads.hpp"

// The moving scenes behind the LED board's messages (boardAnimations), drawn
// as the design composites them: the sprites gathered in the window, then
// glass * (1 - 0.72 * coverage) + colour inside the rounded glass, then the
// dark cushion under the words.
namespace pinball {

class BoardArt {
 public:
  // Every picture a scene shows, in its colour, premultiplied, at three
  // sizes, so that nothing is worked out pixel by pixel while the table
  // plays. Off the main thread; a picture that cannot be read counts as a
  // failed upload.
  void decode(const AssetLoader& assets, const std::string& folder, const pack::TableSpec& spec,
              Uploads& uploads, const std::atomic<bool>& cancelled);

  struct Window {
    screen::Rect glass{};
    float corner = 0.0F;
    float age = 0.0F;    // Seconds the scene has run,
    float left = 1.0F;   // and is still to.
    float alpha = 1.0F;  // The message's presence,
    float squash = 1.0F;  // and height, for a flip.
    bool reduceMotion = false;
  };
  // Within whatever clip is set. Leaves the target and clip as they were.
  void draw(SDL_Renderer* renderer, const pack::TableSpec& spec, int scene, const Window& in);

 private:
  struct Picture {
    std::array<TexturePtr, 3> level;
    int width = 0;  // Of the largest.
    int height = 0;
  };
  // Sheet, frame, tint (0: as it is, else 1 << 24 | rgb) and whether added.
  using Key = std::array<std::uint32_t, 4>;
  [[nodiscard]] static Key keyOf(const pack::SceneSprite& sprite, std::uint16_t frame) noexcept;

  std::map<Key, Picture> pictures_;
  TexturePtr scrim_;
  TexturePtr target_;  // As large as the largest window yet.
  int targetWidth_ = 0;
  int targetHeight_ = 0;
};

}  // namespace pinball
