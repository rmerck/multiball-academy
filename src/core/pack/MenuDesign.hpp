#pragma once

#include <array>
#include <cstdint>
#include <map>
#include <optional>
#include <string>
#include <string_view>
#include <vector>

#include "core/ScreenLayout.hpp"

// The designed menus (assets/tables/menu/, made by
// tools/tables/import_menus.py from the designer's ui.json): every element of
// every screen on each reference screen, in points.
namespace pinball::pack {

// The screens ui.json lays out, one file of assets/tables/menu/ each.
inline constexpr std::array<std::string_view, 12> kMenuReferences{
    "desktop_mac_linux",  "iphone_se",         "iphone_15",         "iphone_16_pro",
    "iphone_16_pro_max",  "iphone_duo_outer",  "iphone_duo_inner",  "ipad_11_portrait",
    "ipad_11_landscape",  "ipad_13_portrait",  "ipad_13_landscape", "ipad_split_view"};

struct MenuText {
  screen::Rect rect{};
  std::string font;
  float size = 12.0F;
  int align = 1;  // 0 left, 1 centre, 2 right.
  bool wrap = false;
  std::array<std::uint8_t, 3> colour{255, 255, 255};
  std::string words;  // The design's own; screens replace what varies.
  float lineHeight = 0.0F;
};

// What a press does; `type` is empty for an element that is not pressed.
struct MenuAction {
  std::string type;
  std::string target;
  std::string table;
  std::string key;
  std::string command;
  std::string result;
  std::string url;
  int delta = 0;
};

// A lit rounded frame a guide's zone draws about a button.
struct MenuFrame {
  screen::Rect rect{};
  std::array<std::uint8_t, 3> colour{255, 255, 255};
  float opacity = 1.0F;
  float width = 1.0F;   // Of its line.
  float radius = 0.0F;  // Of its corners.
};

struct MenuElement {
  std::string id;
  std::string kind;
  std::string picture;
  std::map<std::string, std::string, std::less<>> states;  // State to picture.
  screen::Rect rect{};
  screen::Rect touch{};
  int order = -1;  // The keyboard's.
  std::string state;
  std::string visibleWhen;
  int frame = 0;
  std::string table;
  float dim = 1.0F;
  std::array<float, 4> slot{};  // Where a card's art goes, as parts of it.
  std::array<std::uint8_t, 4> rgba{5, 8, 24, 185};
  float veil = 0.0F;  // How dark a backdrop is made.
  std::string say;
  // A button that looks and speaks otherwise while it can be pressed: what is
  // said of it then, and the colour of its words.
  std::string sayOn;
  std::array<std::uint8_t, 3> colourOn{255, 255, 255};
  // The words and what is said where the build has one table, if they differ.
  std::string one;
  std::string sayOne;
  std::string saySaved;  // sayOne with a game saved.
  std::vector<std::string> two;    // A second line's other wordings.
  std::vector<screen::Rect> cut;   // Left out of a guide's zone.
  std::vector<MenuFrame> frames;   // Drawn over a guide's zone.
  screen::Rect alone{};            // Its place with one table (empty: the same).
  screen::Rect pill{};             // Where a side card's SAVED pill stands.
  screen::Rect clip{};             // Drawn only inside this (empty: anywhere).
  // A side card fades over this much at the stage's two edges; 0: it does not.
  float fade = 0.0F;
  std::vector<screen::Rect> aloneTexts;  // And its words' (empty: as it moves).
  std::array<float, 4> stem{};     // A pointer down: red, green, blue, to y.
  std::map<std::string, std::string, std::less<>> labels;  // By state.
  std::map<std::string, float, std::less<>> xByCount;
  float spin = 0.0F;  // Degrees a second.
  std::array<float, 4> inner{};
  bool baked = false;  // The card's art carries its own title.
  std::array<std::uint8_t, 3> shade{};  // A card at the side is tinted with this.
  MenuAction action;
  std::vector<MenuText> texts;

  [[nodiscard]] bool pressable() const noexcept { return !action.type.empty(); }
};

struct MenuPage {
  std::string music;
  screen::Rect stage{};  // Where the cards are swiped; empty: the hero card.
  // The dots under the cards (ui.json modularPageIndicator), and the counter
  // that stands for them from eight tables.
  struct Dots {
    float size = 0.0F;
    float gap = 0.0F;
    float centre = 0.0F;
    float y = 0.0F;
    screen::Rect counter{};
    float counterSize = 0.0F;
  } dots;
  // The row of table tabs (ui.json modularTabBarSpec): the bar, and from five
  // tables the arrows and the window the tabs scroll in.
  struct Tabs {
    screen::Rect bar{};
    screen::Rect previous{};
    screen::Rect next{};
    screen::Rect window{};
    float fade = 0.0F;
    float minWidth = 0.0F;
    float gap = 0.0F;
    std::array<std::string, 2> say;
  } tabs;
  std::vector<MenuElement> elements;
};

struct MenuDevice {
  float width = 0.0F;
  float height = 0.0F;
  std::map<std::string, MenuPage, std::less<>> pages;
};

[[nodiscard]] std::optional<MenuDevice> parseMenuDevice(std::string_view json);

// The reference screen whose shape is nearest this surface's.
struct MenuReference {
  std::string_view name;
  float width;
  float height;
};
[[nodiscard]] MenuReference menuReference(const screen::Surface& surface,
                                          screen::Idiom idiom) noexcept;

// Where a reference screen's points go on a surface: scaled evenly to fit and
// centred. A surface of the reference's own size is left as it is.
struct MenuFit {
  float scale = 1.0F;
  float x = 0.0F;
  float y = 0.0F;

  [[nodiscard]] screen::Rect map(const screen::Rect& r) const noexcept {
    return {x + r.x * scale, y + r.y * scale, r.w * scale, r.h * scale};
  }
};
[[nodiscard]] MenuFit menuFit(const screen::Surface& surface, const MenuReference& on) noexcept;

}  // namespace pinball::pack
