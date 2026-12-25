// Choosing a table: the shell reads it in the background behind the curtain.
// Runs the real PackShell on SDL's dummy video driver, with a copy of the
// assets of its own beside it, one of which it takes away for a while.
#include <cstdint>
#include <vector>
#include <iterator>
#include <fstream>
#include <SDL3/SDL.h>

#include <cstdio>
#include <filesystem>
#include <memory>
#include <string>
#include <system_error>

#include "Check.hpp"
#include "platform/PackShell.hpp"
#include "platform/Uploads.hpp"

namespace {

using pinball::PackShell;
namespace fs = std::filesystem;

constexpr double kFrame = 1.0 / 120.0;

struct Screen {
  SDL_Window* window = SDL_CreateWindow("loading", 640, 480, 0);
  SDL_Renderer* renderer = window != nullptr ? SDL_CreateRenderer(window, "software") : nullptr;
  ~Screen() {
    SDL_DestroyRenderer(renderer);
    SDL_DestroyWindow(window);
  }
};

std::unique_ptr<PackShell> shell(const Screen& on, const std::string& data = {}) {
  auto out = PackShell::create(on.window, on.renderer, pinball::screen::Idiom::Desktop, data,
                               !data.empty(), true);
  CHECK(out != nullptr);
  return out;
}

void frame(PackShell& s, bool reduceMotion = false) {
  (void)s.frame(kFrame, reduceMotion);
  s.render();
  SDL_Delay(1);  // The loading thread's turn.
}

void key(PackShell& s, SDL_Keycode code, SDL_Scancode scancode) {
  SDL_Event event{};
  event.key.type = SDL_EVENT_KEY_DOWN;
  event.key.key = code;
  event.key.scancode = scancode;
  event.key.down = true;
  s.handleEvent(event);
}

std::string firstControl(const PackShell& s) {
  const auto controls = s.controls();
  return controls.empty() ? std::string() : controls.front().label;
}

// Frames until the curtain has gone and nothing more is moving, or the game
// is on.
int settle(PackShell& s, bool reduceMotion = false) {
  int frames = 0;
  while (s.loading() && frames < 20000) {
    frame(s, reduceMotion);
    ++frames;
  }
  for (int i = 0; i < 60; ++i) {
    frame(s, reduceMotion);  // The wings open.
  }
  return frames;
}

// The place of the control whose label starts so, or -1.
int control(const PackShell& s, const std::string& label) {
  const auto controls = s.controls();
  for (std::size_t i = 0; i < controls.size(); ++i) {
    if (controls[i].label.starts_with(label)) {
      return static_cast<int>(i);
    }
  }
  return -1;
}

void press(PackShell& s, const std::string& label) {
  const int at = control(s, label);
  CHECK(at >= 0);
  s.activate(at);
}

// Turns the list from the classic table to the one after it.
void turnToAbyss(PackShell& s) { key(s, SDLK_RIGHT, SDL_SCANCODE_RIGHT); }

void choose(PackShell& s) {
  s.openPicker();
  frame(s);
  // The list comes back turned to the table last played.
  if (s.selected() != "abyss_carnival") {
    turnToAbyss(s);
  }
  press(s, "PLAY ");
}

void testLoads(const Screen& on) {
  const auto s = shell(on);
  choose(*s);
  CHECK(s->loading() && !s->playing() && !s->still());
  CHECK(firstControl(*s) == "LOADING Abyss Carnival.");
  // Back, confirm and VoiceOver do nothing while it loads.
  frame(*s);
  key(*s, SDLK_ESCAPE, SDL_SCANCODE_ESCAPE);
  key(*s, SDLK_RETURN, SDL_SCANCODE_RETURN);
  s->activate(0);
  CHECK(s->loading() && s->open());
  // Never sooner than the curtain closes and holds: 0.78 s of frames.
  CHECK(settle(*s) >= 90);
  CHECK(s->playing());
  CHECK(firstControl(*s) == "Pause");
  // And again, from a game given up.
  choose(*s);
  CHECK(s->loading());
  (void)settle(*s);
  CHECK(s->playing());
}

void testReduceMotion(const Screen& on) {
  const auto s = shell(on);
  s->openPicker();
  frame(*s, true);
  turnToAbyss(*s);
  press(*s, "PLAY ");
  const int frames = settle(*s, true);
  CHECK(frames >= 55);
  CHECK(s->playing());
}

void testPausedOnTheWay(const Screen& on) {
  const auto s = shell(on);
  choose(*s);
  frame(*s);
  SDL_Event event{};
  event.type = SDL_EVENT_WINDOW_FOCUS_LOST;
  s->handleEvent(event);
  CHECK(s->loading());
  (void)settle(*s);
  CHECK(!s->playing());
  // Interrupted: the whole screen resumes.
  CHECK(s->controls().size() == 1);
  for (int i = 0; i < 2000 && !s->still(); ++i) {
    frame(*s);
  }
  CHECK(s->still());
  s->activate(0);
  frame(*s);
  CHECK(s->playing());
}

void testGoingAway(const Screen& on) {
  for (const int after : {0, 1, 5, 30, 90}) {
    const auto s = shell(on);
    choose(*s);
    for (int i = 0; i < after; ++i) {
      frame(*s);
    }
    s->suspend();  // Then the shell goes, its threads with it.
  }
  const auto s = shell(on);
  choose(*s);
  frame(*s);
  s->reloadTextures();  // The graphics device came back.
  (void)settle(*s);
  CHECK(s->playing());
  s->reloadTextures();
  frame(*s);
  CHECK(s->playing());
}

void testSavedGame(const Screen& on) {
  const fs::path data = fs::current_path() / "data";
  fs::remove_all(data);
  fs::create_directories(data);
  const auto s = shell(on, data.string() + "/");
  choose(*s);
  (void)settle(*s);
  CHECK(s->playing());
  key(*s, SDLK_ESCAPE, SDL_SCANCODE_ESCAPE);
  frame(*s);
  press(*s, "MAIN MENU.");  // Asks first.
  CHECK(!s->loading() && s->open());
  frame(*s);
  press(*s, "CONFIRM EXIT");
  frame(*s);
  CHECK(s->saved() && control(*s, "START NEW GAME") >= 0);
  press(*s, "CONTINUE SAVED GAME");
  s->suspend();  // Quit while it loads: the save is left alone.
  s->openPicker();
  CHECK(s->saved() && control(*s, "START NEW GAME") >= 0);
  frame(*s);

  // A game saved by another format of the file is not offered: the page
  // plays a new one.
  const fs::path file = data / "savedgame-abyss_carnival.bin";
  std::ifstream in(file, std::ios::binary);
  std::vector<char> good{std::istreambuf_iterator<char>(in), std::istreambuf_iterator<char>()};
  in.close();
  CHECK(good.size() > 16);
  std::vector<char> old = good;
  old[4] = static_cast<char>(old[4] - 1);  // The format, after the magic.
  std::uint64_t sum = 0xCBF29CE484222325ULL;  // The file's own checksum (FNV-1a).
  for (std::size_t n = 0; n + 8 < old.size(); ++n) {
    sum = (sum ^ static_cast<std::uint8_t>(old[n])) * 0x100000001B3ULL;
  }
  for (unsigned n = 0; n < 8; ++n) {
    old[old.size() - 8 + n] = static_cast<char>(sum >> (n * 8U));
  }
  const auto put = [&file](const std::vector<char>& bytes) {
    std::ofstream(file, std::ios::binary | std::ios::trunc)
        .write(bytes.data(), static_cast<std::streamsize>(bytes.size()));
  };
  put(old);
  s->openPicker();
  frame(*s);
  CHECK(!s->saved() && control(*s, "PLAY ") >= 0 && control(*s, "CONTINUE") < 0);
  put(good);
  s->openPicker();
  frame(*s);
  CHECK(s->saved() && control(*s, "CONTINUE SAVED GAME") >= 0);
  press(*s, "CONTINUE SAVED GAME");
  (void)settle(*s);
  CHECK(!s->playing() && s->controls().size() == 1);
  fs::remove_all(data);
}

void testLoadError(const Screen& on) {
  const fs::path ball = fs::path(SDL_GetBasePath()) / "assets/tables/abyss_carnival/ball.png";
  const fs::path away = fs::path(SDL_GetBasePath()) / "ball.png.away";
  const auto s = shell(on);
  fs::rename(ball, away);
  choose(*s);
  const int frames = settle(*s);
  fs::rename(away, ball);
  CHECK(frames >= 90);
  CHECK(s->open() && !s->loading() && !s->playing());
  CHECK(control(*s, "PLAY ") >= 0);
  // The next try is a fresh one.
  press(*s, "PLAY ");
  (void)settle(*s);
  CHECK(s->playing());
}

}  // namespace

// One unreadable picture leaves the rest to be made: the curtain keeps all
// but the damaged one.
void testOneBadPicture(const Screen& on) {
  pinball::Uploads uploads;
  pinball::TexturePtr first;
  pinball::TexturePtr bad;
  pinball::TexturePtr last;
  const auto picture = [] {
    return pinball::SurfacePtr(SDL_CreateSurface(8, 8, SDL_PIXELFORMAT_RGBA32));
  };
  uploads.add(first, picture());
  uploads.add(bad, pinball::SurfacePtr());
  uploads.add(last, picture());
  CHECK(!uploads.upload(on.renderer, 0));
  CHECK(uploads.done() && uploads.failed());
  CHECK(first != nullptr && bad == nullptr && last != nullptr);
}

int main() {
  SDL_SetHintWithPriority(SDL_HINT_VIDEO_DRIVER, "dummy", SDL_HINT_OVERRIDE);
  if (!SDL_Init(SDL_INIT_VIDEO)) {
    std::fprintf(stderr, "loading_tests: %s\n", SDL_GetError());
    return 1;
  }
  {
    const Screen on;
    CHECK(on.renderer != nullptr);
    testLoads(on);
    testReduceMotion(on);
    testPausedOnTheWay(on);
    testGoingAway(on);
    testSavedGame(on);
    testLoadError(on);
    testOneBadPicture(on);
  }
  SDL_Quit();
  if (pinball_test::failures() > 0) {
    std::fprintf(stderr, "loading_tests: %d failure(s)\n", pinball_test::failures());
    return 1;
  }
  std::printf("loading_tests: all %ld checks passed\n", pinball_test::checks());
  return 0;
}
