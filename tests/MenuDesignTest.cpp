// The designed menus' files, as the game ships them.
#include <filesystem>
#include <fstream>
#include <iterator>
#include <string>

#include "Check.hpp"
#include "core/pack/LedBoard.hpp"
#include "core/pack/MenuDesign.hpp"

namespace {

using namespace pinball;

void testReferences() {
  const auto at = [](float w, float h, screen::Idiom idiom) {
    return std::string(pack::menuReference({w, h, 0, 0, 0, 0}, idiom).name);
  };
  CHECK(at(2560.0F, 1440.0F, screen::Idiom::Desktop) == "desktop_mac_linux");
  CHECK(at(393.0F, 852.0F, screen::Idiom::Touch) == "iphone_15");
  CHECK(at(1194.0F, 834.0F, screen::Idiom::Touch) == "ipad_11_landscape");
}

// Every screen of every reference reads, and every picture it names ships.
void testFiles() {
  const std::filesystem::path menu = std::filesystem::path(PINBALL_TABLES_DIR) / "menu";
  for (const std::string_view name : pack::kMenuReferences) {
    std::ifstream file(menu / (std::string(name) + ".json"), std::ios::binary);
    const std::string text{std::istreambuf_iterator<char>(file), std::istreambuf_iterator<char>()};
    const auto device = pack::parseMenuDevice(text);
    CHECK(device.has_value());
    if (!device) {
      continue;
    }
    for (const char* screen : {"table_select", "table_select_error", "pause_menu",
                               "pause_interrupted", "how_to_play", "high_scores", "settings",
                               "about_scores", "about_info", "about_licences", "game_over_pack",
                               "dialog_confirm"}) {
      CHECK(device->pages.contains(screen));
    }
    for (const auto& [id, page] : device->pages) {
      for (const pack::MenuElement& e : page.elements) {
        CHECK(!e.pressable() || (e.touch.w > 0.0F && e.touch.h > 0.0F));
        CHECK(e.picture.empty() || std::filesystem::exists(menu / e.picture));
        for (const auto& [state, picture] : e.states) {
          CHECK(std::filesystem::exists(menu / picture));
        }
      }
    }
  }
}

// A callout without a badge shows its second line in the narrow bay.
void testBadgeFallback() {
  pack::BoardItem item;
  item.priority = 5;
  item.stripTitle = {'D', 'R', 'A', 'I', 'N'};
  item.stripSubtitle = {'S', 'A', 'V', 'E'};
  CHECK(pack::stripWords(item, 0.0F).right == "SAVE");
  item.stripBadge = {'2', 'X'};
  CHECK(pack::stripWords(item, 0.0F).right == "2X");
  item.stripBadge = {};
  item.priority = 4;
  CHECK(pack::stripWords(item, 0.0F).right.empty());
}

}  // namespace

void testMenuDesign() {
  testReferences();
  testFiles();
  testBadgeFallback();
}
