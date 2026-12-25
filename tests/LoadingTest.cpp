// Choosing a table: the shell reads it in the background behind the curtain.
// Runs the real PackShell on SDL's dummy video driver, with a copy of the
// assets of its own beside it, one of which it takes away for a while.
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
                               !data.empty());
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

void choose(PackShell& s) {
  s.openPicker();
  frame(s);
  s.activate(1);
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
  s->activate(1);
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
  CHECK(firstControl(*s) == "RESUME");
  CHECK(s->still());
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

// Fingers on a designed table: the flippers are round their buttons, not the
// table, and a touch the system takes away lets go.
void testTouchAreas(const Screen& on) {
  const auto s = PackShell::create(on.window, on.renderer, pinball::screen::Idiom::Touch, {}, false);
  CHECK(s != nullptr);
  if (!s) {
    return;
  }
  choose(*s);
  (void)settle(*s);
  CHECK(s->playing());
  const auto send = [&s](SDL_EventType type, SDL_FingerID id, float x, float y) {
    SDL_Event event{};
    event.tfinger.type = type;
    event.tfinger.fingerID = id;
    event.tfinger.x = x;
    event.tfinger.y = y;
    s->handleEvent(event);
  };
  send(SDL_EVENT_FINGER_DOWN, 1, 0.5F, 0.4F);  // On the table.
  send(SDL_EVENT_FINGER_DOWN, 2, 0.05F, 0.4F);
  CHECK(!s->input().leftFlipper && !s->input().rightFlipper);
  send(SDL_EVENT_FINGER_DOWN, 3, 0.03F, 0.97F);
  send(SDL_EVENT_FINGER_DOWN, 4, 0.97F, 0.97F);
  CHECK(s->input().leftFlipper && s->input().rightFlipper);
  for (SDL_FingerID id = 1; id <= 4; ++id) {
    send(SDL_EVENT_FINGER_CANCELED, id, 0.5F, 0.5F);
  }
  frame(*s);  // The step takes what was pressed.
  frame(*s);
  CHECK(!s->input().leftFlipper && !s->input().rightFlipper);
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
  s->activate(2);  // QUIT TO TABLES
  frame(*s);
  CHECK(s->controls().size() > 1 && s->controls()[1].label == "CONTINUE Abyss Carnival");
  s->activate(1);
  s->suspend();  // Quit while it loads: the save is left alone.
  s->openPicker();
  CHECK(s->controls()[1].label == "CONTINUE Abyss Carnival");
  frame(*s);
  s->activate(1);
  (void)settle(*s);
  CHECK(firstControl(*s) == "RESUME");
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
  CHECK(s->controls().size() > 1 && s->controls()[1].label == "Abyss Carnival");
  CHECK(s->still());
  // The next try is a fresh one.
  s->activate(1);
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
    testTouchAreas(on);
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
