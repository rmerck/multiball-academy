#include <SDL3/SDL.h>

#include <algorithm>
#include <string>
#include <vector>

#include "core/FrontLayout.hpp"
#include "platform/App.hpp"
#include "platform/Text.hpp"

// The way between the classic table and the tables read from files. None of
// this does anything in a build that has no such table.
namespace pinball {

void App::openTables() {
  clearForTables();
  packs_->openPicker();
}

void App::openMainPage(bool launch) {
  clearForTables();
  packs_->openMain(launch);
}

void App::clearForTables() {
  latched_ = InputState{};
  input_ = InputState{};
  packs_->setPreferences(tablePreferences());
  accessibilityKey_ = ~std::uint64_t{0};
  accessibilityPage_ = ~std::uint64_t{0};
  tablesAccessibility_.clear();
}

// The player chose the classic table on the designed menus: its saved game,
// or a new one. `fresh`: a new one, confirmed, whatever was saved.
void App::playClassic(bool fresh) {
  if (fresh) {
    discardSavedGame();
  }
  if (savedGame_) {
    continueSavedGame();
  } else {
    startGame();
  }
}

PackShell::Preferences App::tablePreferences() const {
  return {settings_.sound, musicOn_, settings_.haptics, hapticsAvailable_,
          static_cast<int>(settings_.volume), savedGame_.has_value(),
          savedGame_ ? savedGame_->rules.ball : 0};
}

void App::followTables() {
  const MenuCommand asked = packs_->takeRequest();
  switch (asked) {
    case MenuCommand::PlayTable:
    case MenuCommand::NewTable:
      playClassic(asked == MenuCommand::NewTable);
      break;
    case MenuCommand::Sound:
      setSound(!settings_.sound);
      break;
    case MenuCommand::Music:
      setMusic(!musicOn_);
      break;
    case MenuCommand::VolumeDown:
    case MenuCommand::VolumeUp:
      settings_.volume = static_cast<std::uint8_t>(
          std::clamp(static_cast<int>(settings_.volume) +
                         (asked == MenuCommand::VolumeUp ? 1 : -1),
                     0, static_cast<int>(Settings::kMaxVolume)));
      applySettings();
      saveSettings();
      break;
    case MenuCommand::Haptics:
      settings_.haptics = !settings_.haptics;
      saveSettings();
      break;
    case MenuCommand::Tick:
      if (settings_.haptics) {
        playHaptic(Haptic::Flipper);
      }
      break;
    case MenuCommand::TestHaptics:
      if (settings_.haptics) {
        hapticTest_.start(nowMs());
      }
      break;
    case MenuCommand::ResetScores:
      highScores_ = HighScores{};
      newHighScore_ = false;
      if (keepFiles_) {
        (void)scoreStore_.save(highScores_);
      }
      break;
    default:
      break;
  }
  packs_->setPreferences(tablePreferences());
}

void App::leaveTables() {
  // Put back the presentation the classic table draws with.
  handleLayoutChange();  // The window may have changed while they had it.
  restorePresentation();
  latched_ = InputState{};
  input_ = InputState{};
  redrawsDue_ = kRedrawsAfterEvent;
  // VoiceOver's elements are the classic screens' again from the next frame.
  accessibilityKey_ = ~std::uint64_t{0};
  accessibilityPage_ = ~std::uint64_t{0};
}

void App::refreshTablesAccessibility() {
  if (layout_.idiom != screen::Idiom::Touch) {
    return;
  }
  const std::vector<PackShell::Control> controls = packs_->controls();
  std::string key;
  std::vector<ios::AccessibleElement> elements;
  for (std::size_t i = 0; i < controls.size(); ++i) {
    const screen::Rect& r = controls[i].frame;
    key += controls[i].label + ':' + std::to_string(r.x) + ':' + std::to_string(r.y) + ';';
    elements.push_back(
        {controls[i].label, r, static_cast<std::int32_t>(i), ios::AccessRole::Button, true, false});
  }
  if (key == tablesAccessibility_) {
    return;
  }
  ios::AccessibilityFocus focus;
  focus.kind = ios::AccessibilityFocus::Kind::Screen;
  if (ios::setAccessibilityElements(elements, accessibilityEvent_, focus)) {
    tablesAccessibility_ = std::move(key);
  }
}

}  // namespace pinball
