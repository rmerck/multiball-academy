#pragma once

#include <SDL3/SDL.h>

#include <array>
#include <atomic>
#include <map>
#include <string_view>

#include "core/pack/LoadCurtain.hpp"
#include "core/pack/Wav.hpp"
#include "platform/Assets.hpp"
#include "platform/Uploads.hpp"

// The pictures and sounds of the way from the menu to a table
// (tools/art/interface), and the drawing of one moment of it.
namespace pinball {

class Curtain {
 public:
  // Reads and decodes; may run off the main thread. draw() is not to be
  // called until the uploads it leaves are made.
  void decode(const AssetLoader& assets, const std::atomic<bool>& cancelled);
  [[nodiscard]] Uploads& uploads() noexcept { return uploads_; }

  // In the window's points. `press` is the middle of the button pressed.
  void draw(SDL_Renderer* renderer, const pack::LoadCurtain::View& now, float width, float height,
            SDL_FPoint press, std::string_view title) const;

  // Empty if the file was not usable.
  pack::Clip pressSound;
  pack::Clip curtainSound;
  pack::Clip errorSound;

 private:
  struct Glyph {
    SDL_FRect from{};
    float drop = 0.0F;
    float advance = 0.0F;
  };
  struct Font {
    std::array<TexturePtr, 3> atlas;  // The atlas, halved, halved again.
    std::map<char, Glyph> glyphs;
    float lineHeight = 1.0F;
    float space = 0.0F;
    float tracking = 0.0F;
  };

  static void write(SDL_Renderer* renderer, const Font& font, std::string_view words, float x,
                    float y, float height, float width, float alpha);
  // A cell of the effects sheet, added as light.
  void fx(SDL_Renderer* renderer, int column, int row, float x, float y, float scale,
          float alpha) const;

  Uploads uploads_;
  TexturePtr left_;
  TexturePtr right_;
  TexturePtr ball_;
  TexturePtr fx_;
  Font display_;  // arcade_cyan, tinted as the label is.
  Font body_;     // body_ice, likewise.
};

}  // namespace pinball
