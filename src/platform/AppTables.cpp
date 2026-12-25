#include <SDL3/SDL.h>

#include <algorithm>
#include <string>
#include <vector>

#include "core/FrontLayout.hpp"
#include "core/Version.hpp"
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
          savedGame_ ? savedGame_->rules.ball : 0, settings_.guideSeen()};
}

void App::followTables() {
  const MenuCommand asked = packs_->takeRequest();
  switch (asked) {
    case MenuCommand::Resume:
      resumePlay();
      break;
    case MenuCommand::NewGame:
      resumePlay();
      latched_.newGame = true;
      break;
    case MenuCommand::Tables:
      goToMainMenu();
      openTables();
      break;
    case MenuCommand::MainMenu:
      goToMainMenu();
      break;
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
    case MenuCommand::PrivacyPolicy: {
      const std::string_view url = kPrivacyUrl;
      if (url.starts_with("https://") && !options_.frameLimit && options_.openLink &&
          !options_.openLink(kPrivacyUrl)) {
        SDL_LogWarn(SDL_LOG_CATEGORY_APPLICATION, "Could not open the privacy policy: %s",
                    SDL_GetError());
      }
      break;
    }
    case MenuCommand::GuideSeen:
      if (guideOpen_) {
        dismissGuide();
      } else if (!settings_.guideSeen()) {
        settings_.touchGuideVersion = Settings::kTouchGuide;
        saveSettings();
      }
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
      if (keepFiles_ && options_.flightAcademy) {
        (void)scoreStore_.save(highScores_);
      }
      break;
    default:
      break;
  }
  packs_->setPreferences(tablePreferences());
}

bool App::designedPause() const noexcept {
  return designedFront_ && !frontOpen_ && (paused_ || autoPaused_) && !aboutOpen_ && !entry_ &&
         !guideOpen_;
}

// Puts the designed pause up over the classic table, or takes it down, and
// gives it its frame.
void App::followClassicPause(double seconds) {
  if (!designedFront_) {
    return;
  }
  const bool guide = guideOpen_ && !frontOpen_;
  const bool wanted = designedPause() || guide;
  if (wanted && !packs_->overClassic()) {
    const bool interrupted =
        layout_.idiom == screen::Idiom::Touch ? interrupted_ : !paused_;
    packs_->setPreferences(tablePreferences());
    if (guide) {
      packs_->guideClassic();
    } else {
      packs_->pauseClassic(!interrupted, game_.rules().ball());
    }
  } else if (!wanted && packs_->overClassic()) {
    packs_->endClassic();
  }
  if (packs_->overClassic()) {
    packs_->classicFrame(seconds, reduceMotion_);
    followTables();
    accessibilityKey_ = ~std::uint64_t{0};
  }
}

// True if the designed pause took the event.
bool App::pauseTook(const SDL_Event& event) {
  if (!packs_ || !packs_->overClassic()) {
    return false;
  }
  if (accessibilityEvent_ != 0 && event.type == accessibilityEvent_) {
    packs_->activate(event.user.code);
  } else {
    switch (event.type) {
      case SDL_EVENT_KEY_DOWN:
        if (event.key.scancode == SDL_SCANCODE_F4 || event.key.scancode == SDL_SCANCODE_F11) {
          return false;
        }
        packs_->handleEvent(event);
        break;
      case SDL_EVENT_KEY_UP:
        return false;
      case SDL_EVENT_FINGER_DOWN:
      case SDL_EVENT_FINGER_UP:
      case SDL_EVENT_FINGER_MOTION:
      case SDL_EVENT_FINGER_CANCELED:
      case SDL_EVENT_MOUSE_BUTTON_DOWN:
      case SDL_EVENT_MOUSE_BUTTON_UP:
      case SDL_EVENT_MOUSE_MOTION:
        packs_->handleEvent(event);
        break;
      default:
        return false;
    }
  }
  followTables();
  return true;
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
