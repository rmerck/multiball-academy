#pragma once

#include <SDL3/SDL.h>

#include <array>
#include <cstdint>
#include <map>
#include <memory>
#include <span>
#include <string>
#include <string_view>
#include <utility>
#include <vector>

#include "core/pack/BoardScene.hpp"
#include "core/pack/PackShows.hpp"
#include "core/ScreenLayout.hpp"
#include "core/pack/Interface.hpp"
#include "core/pack/LedBoard.hpp"
#include "core/pack/ShowSpec.hpp"
#include "platform/Assets.hpp"
#include "platform/BoardArt.hpp"
#include "platform/Uploads.hpp"

// A table's designed score display and controls (assets/tables/interface/),
// drawn as tools/art/interface draws its previews. A table without them
// keeps the plain ones.
namespace pinball {

// The design's colouring of its chrome lettering, on RGBA32 pixels.
void tintChrome(SDL_Surface& s, SDL_Color to) noexcept;
// Half the size, each pixel the average of four, weighted by how solid.
[[nodiscard]] SurfacePtr halveSurface(const SDL_Surface& s);
// The outline of a rounded rectangle, `line` wide, inside r: one filled ring,
// so that its corners have no holes.
void drawRing(SDL_Renderer* renderer, const SDL_FRect& r, float line, float radius,
              const SDL_FColor& colour) noexcept;

class PackSkin {
 public:
  // What the display says this frame.
  struct Readout {
    std::uint64_t score = 0;
    std::uint64_t best = 0;
    std::string status;   // Ball, multiplier.
    std::string wideStatus;  // The same for the backbox; empty: status.
    std::string message;  // What the table is saying, if anything.
    // How to play, two lines for the cabinet's third window while the ball
    // waits at the plunger; empty: none.
    std::array<std::string_view, 2> hint{};
    // The same on a phone's bar: its wide bay and its small one.
    std::array<std::string_view, 2> stripHint{};
    std::string subtitle;  // A light show's second line.
    // The table's status readout between callouts, or null: two lines for the
    // panel's third window and a short one for the strip's narrow bay.
    const pack::StatusBoard* statusBoard = nullptr;
    float scoreScale = 1.0F;
    std::array<pack::Jewel, pack::kJewels> jewels{};
    std::array<bool, pack::kControls> held{};
    float pull = 0.0F;  // The plunger, 0 to 1.
    bool waiting = false;
    bool keys = false;  // A keyboard player: say which keys do what.
    // A table with an LED board (else rules is null and message says it all).
    const pack::BoardRules* rules = nullptr;
    pack::LedBoard::View board{};
    SDL_Texture* boardFx = nullptr;  // The callout's burst, in its colour,
    SDL_Texture* fromFx = nullptr;   // and that of the one it takes over from.
    // The scenes behind messages, and the table they are of; null: none.
    BoardArt* scenes = nullptr;
    const pack::TableSpec* spec = nullptr;
    bool reduceMotion = false;
  };

  // The screen the skin will first be drawn on.
  struct Screen {
    screen::Surface surface{};
    screen::Idiom idiom = screen::Idiom::Desktop;
    bool tablet = false;
    float tableWidth = 768.0F;
    float tableHeight = 960.0F;
  };

  // `tints`: the colours popups() will be asked for. Makes no textures, so
  // that it can run off the main thread: they are left in `uploads`, and the
  // skin is not to be drawn until all of those are made. Null, and nothing
  // left, if a picture is missing or unusable.
  [[nodiscard]] static std::unique_ptr<PackSkin> load(const AssetLoader& assets,
                                                      const std::string& table,
                                                      std::span<const pack::Tone> tints,
                                                      const Screen& on, Uploads& uploads,
                                                      const pack::LetterRules& letters = {});
  [[nodiscard]] const pack::IdleHints& idleHints() const noexcept { return design_.idle; }
  [[nodiscard]] const pack::CountUp& countUp() const noexcept { return design_.countUp; }

  [[nodiscard]] pack::DesignScreen arrange(const screen::Surface& surface, screen::Idiom idiom,
                                           float tableWidth, float tableHeight,
                                           bool tablet) const noexcept;
  // The surround, behind the table. Each screen shape has its own picture,
  // and only the one being shown is held: it is read when the shape changes.
  // The loader given to load() must outlive this.
  void drawBack(SDL_Renderer* renderer, const pack::DesignScreen& where);
  // Everything in front of it.
  void drawFront(SDL_Renderer* renderer, const pack::DesignScreen& where, const Readout& now);

  // A light show's popup: the words centred on (x, y), a smaller line under
  // them, sizes in the window's points. The layout of the words is kept for
  // as long as (slot, serial) stays the same.
  struct Popup {
    std::string_view words;
    std::string_view sub;
    float x = 0.0F;
    float y = 0.0F;
    float height = 0.0F;
    float subHeight = 0.0F;
    float width = 0.0F;  // No wider than this.
    float alpha = 1.0F;
    pack::Tone colour{};
    pack::Tone accent{};
    bool pill = false;
    std::size_t slot = 0;
    std::uint32_t serial = 0;
  };
  void popup(SDL_Renderer* renderer, const Popup& what);

 private:
  struct Glyph {
    SDL_FRect from{};
    float drop = 0.0F;  // Below the top of the line.
    float advance = 0.0F;
    // Its cell in the soft copies, padding and all, in their texels.
    SDL_FRect soft{};
  };
  // The blurred masks behind a board's letters, baked at a quarter of the
  // atlas's size: a wide halo, a wider one for small lines, and the shadow.
  struct Soft {
    std::array<TexturePtr, 3> mask;
    float pad = 0.0F;  // Round each cell, in their texels.
  };
  struct Font {
    // The atlas, then halved, and halved again: small text stays sharp.
    std::array<TexturePtr, 3> atlas;
    std::map<char, Glyph> glyphs;
    float lineHeight = 1.0F;
    float space = 0.0F;
    float tracking = 0.0F;
    const Soft* soft = nullptr;
  };
  struct Style {
    const Font* font;
    SDL_Color glow;
    bool halo = true;       // A board line's halo, and whether it is a
    bool takeover = false;  // takeover's, which is more solid.
    float haloAlpha = -1.0F;  // Its own strength; below 0: as above.
  };

  // A control's picture, halved and halved again so that it stays smooth
  // however small it is drawn, and the soft shadow it casts.
  struct Button {
    std::array<TexturePtr, 3> picture;
    int width = 0;  // Of the largest, in texels.
  };
  struct Shadow {
    TexturePtr texture;
    float grow = 1.0F;  // Its size for the picture's, both ways.
    float growTall = 1.0F;
  };

  PackSkin() = default;
  Soft softGold_;
  Soft softCyan_;
  // While a board is drawn its letters have the design's edge and halo; the
  // film's pixels to a point say how wide (0: no board).
  float film_ = 0.0F;
  pack::LetterRules letters_;
  [[nodiscard]] SDL_Texture* art(const std::string& name) const noexcept;
  void drawControl(SDL_Renderer* renderer, std::size_t which, bool held, const SDL_FRect& to,
                   float angle) const;
  static constexpr std::size_t kLineLength = 64;
  // Words laid out in a font, at its own size.
  struct Line {
    std::array<const Glyph*, kLineLength> glyphs{};
    std::size_t count = 0;
    float natural = 0.0F;
  };
  struct Laid {
    std::uint32_t serial = 0;
    const Font* font = nullptr;
    Line words;
    Line sub;
  };
  [[nodiscard]] static Line layOut(const Font& font, std::string_view words) noexcept;
  // squash: its height only, for a flip. squeeze: its width only.
  void write(SDL_Renderer* renderer, const Line& line, float x, float y, float height,
                    float width, const Style& style, float alpha, float squash = 1.0F,
                    float squeeze = 1.0F) const;
  // Centred on (x, y), this tall, narrowed to fit width.
  void text(SDL_Renderer* renderer, std::string_view words, float x, float y, float height,
            float width, const Style& style, float alpha = 1.0F, float squash = 1.0F) const;
  // One of the design's lines, where and as it places it.
  void slot(SDL_Renderer* renderer, std::string_view words, const pack::DesignText& at,
            float alpha = 1.0F, float squash = 1.0F, float grow = 1.0F) const;
  // For a table with an LED board: all that the upright bar, or the tall
  // panel's windows, say.
  void drawStripBoard(SDL_Renderer* renderer, const pack::DesignScreen& where, const Readout& now);
  void drawPanelBoard(SDL_Renderer* renderer, const pack::DesignScreen& where, const Readout& now);
  // A phrase, and the same broken in two for a window too narrow for it.
  struct Phrase {
    Line whole;
    Line upper;
    Line lower;
  };
  // A takeover's title in the cabinet's top window: the design's one large
  // line or two.
  void sayTitle(SDL_Renderer* renderer, const Phrase& words, const screen::Rect& window,
                float unit, const Style& style, float alpha, float squash, float grow) const;
  // The callout's words, laid out once for each callout.
  struct Callout {
    std::uint32_t serial = 0;
    bool strip = false;
    bool second = false;  // The strip's second phase.
    Phrase title;
    Phrase sub;
    Phrase hero;  // The title, broken as the top window breaks it.
  };
  const Callout& callout(std::size_t which, const pack::BoardItem& item, bool strip,
                         const pack::BoardRules& rules, float age) noexcept;
  [[nodiscard]] static Phrase phrase(const Font& font, std::string_view words) noexcept;
  [[nodiscard]] Phrase hero(const Font& font, std::string_view words) const noexcept;
  // One line centred on (x, y), this tall: narrowed to fit, to `narrowest` of
  // its shape before it is made smaller.
  void sayFitted(SDL_Renderer* renderer, const Line& words, float x, float y, float height,
                 float width, float narrowest, const Style& style, float alpha,
                 float squash) const;
  // Centred in the window, at this height if it fits, else in two lines if
  // that reads larger. `grow`: a transition's scale, which the choice between
  // one line and two ignores.
  void say(SDL_Renderer* renderer, const Phrase& words, const screen::Rect& window,
                  float height, const Style& style, float alpha, float squash,
                  float grow = 1.0F) const;
  // A phone's window holds one line (stripSingleLinePerBayOnly): narrowed to
  // 0.84 of its shape, then smaller down to 10 point letters, then scrolled
  // (textOverflowRule), and never taller than `most`. `age`: how long these
  // words have been up.
  void sayLine(SDL_Renderer* renderer, const Line& words, const screen::Rect& window,
                      float height, float most, const Style& style, float alpha,
                      float squash, float age, bool still) const;
  [[nodiscard]] const Font& fontOf(pack::Tone tone) const noexcept;

  pack::InterfaceDesign design_;
  const AssetLoader* assets_ = nullptr;
  std::string skin_;  // The table's folder of pictures.
  TexturePtr surround_;
  std::string_view surroundName_;
  Font gold_;
  Font cyan_;
  Font magenta_;
  Font amber_;
  std::vector<std::pair<pack::Tone, Font>> tinted_;
  std::array<Laid, 64> laid_{};
  std::array<Callout, 2> callouts_{};  // The message's, and one it takes over from.
  std::map<std::string, TexturePtr> art_;
  std::array<std::array<Button, 2>, pack::kControls> buttons_;  // Normal, pressed.
  std::array<Shadow, pack::kControls> shadows_;
};

}  // namespace pinball
