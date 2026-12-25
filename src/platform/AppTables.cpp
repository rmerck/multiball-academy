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
  latched_ = InputState{};
  input_ = InputState{};
  packs_->setPreferences(tablePreferences());
  packs_->openPicker();
  accessibilityKey_ = ~std::uint64_t{0};
  accessibilityPage_ = ~std::uint64_t{0};
  tablesAccessibility_.clear();
}

PackShell::Preferences App::tablePreferences() const {
  return {settings_.sound, musicOn_, settings_.haptics, hapticsAvailable_,
          static_cast<int>(settings_.volume)};
}

void App::followTables() {
  const MenuCommand asked = packs_->takeRequest();
  switch (asked) {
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

// Only on the title, where nothing is in play to lose.
bool App::tablesButtonShown() const noexcept {
  return packs_ && frontOpen_ && !aboutOpen_ && front_.state().page == FrontPage::Title;
}

// Under the title's menu and its version line, clear of the logo.
SDL_FRect App::tablesButton() const noexcept {
  const screen::TitleLayout title = screen::titleLayout(layout_, frontConfig());
  const float width = screen::kMinHitUnits * 3.0F;
  const float height = screen::kMinHitUnits;
  const float centre = static_cast<float>(title.footer.x + title.footer.w * 0.5F);
  const float below = static_cast<float>(title.footer.y + title.footer.h) + 12.0F;
  const float lowest = static_cast<float>(layout_.safe.y + layout_.safe.h) - height - 8.0F;
  return {centre - width * 0.5F, std::min(below, lowest), width, height};
}

void App::drawTablesButton() {
  SDL_Renderer* const r = renderer_.get();
  const SDL_FRect area = tablesButton();
  SDL_SetRenderDrawBlendMode(r, SDL_BLENDMODE_BLEND);
  SDL_SetRenderDrawColor(r, 36, 36, 88, 230);
  SDL_RenderFillRect(r, &area);
  SDL_SetRenderDrawColor(r, 120, 130, 190, 255);
  SDL_RenderRect(r, &area);
  drawText(r, "TABLES", area.x + area.w * 0.5F, area.y + area.h * 0.5F - 10.5F, 3.0F,
           SDL_Color{255, 255, 255, 255}, TextAlign::Center);
}

bool App::openedFromTables(const SDL_Event& event) {
  if (!tablesButtonShown()) {
    return false;
  }
  bool chosen = false;
  if (event.type == SDL_EVENT_KEY_DOWN) {
    chosen = event.key.scancode == SDL_SCANCODE_T && !event.key.repeat;
  } else if (event.type == SDL_EVENT_FINGER_UP || event.type == SDL_EVENT_MOUSE_BUTTON_UP) {
    SDL_Event copy = event;
    if (SDL_ConvertEventToRenderCoordinates(renderer_.get(), &copy)) {
      SDL_FPoint at{};
      if (copy.type == SDL_EVENT_FINGER_UP) {
        at = {copy.tfinger.x, copy.tfinger.y};
      } else if (copy.button.which != SDL_TOUCH_MOUSEID) {
        at = {copy.button.x, copy.button.y};
      } else {
        return false;
      }
      const SDL_FRect area = tablesButton();
      chosen = SDL_PointInRectFloat(&at, &area);
    }
  }
  if (chosen) {
    openTables();
  }
  return chosen;
}

}  // namespace pinball
