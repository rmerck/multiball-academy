// Choosing a table: the shell reads it in the background behind the curtain.
// Runs the real PackShell on SDL's dummy video driver, with a copy of the
// assets of its own beside it, one of which it takes away for a while.
#include <SDL3/SDL.h>

#include <algorithm>
#include <cstdio>
#include <filesystem>
#include <fstream>
#include <iterator>
#include <memory>
#include <string>
#include <system_error>
#include <vector>

#include "Check.hpp"
#include "core/pack/PackGame.hpp"
#include "platform/PackShell.hpp"
#include "platform/PackSkin.hpp"
#include "platform/SaveStore.hpp"
#include "platform/ScoreStore.hpp"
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

// The shipped table's game, a step before its last ball drains.
std::vector<std::uint8_t> lastBallAtTheDrain() {
  namespace pack = pinball::pack;
  std::ifstream file(fs::path(SDL_GetBasePath()) / "assets/tables/abyss_carnival/table.json");
  const std::string json{std::istreambuf_iterator<char>(file), {}};
  std::string error;
  auto spec = pack::loadTable(json, error);
  CHECK(spec.has_value());
  if (!spec) {
    return {};
  }
  const auto drain = std::ranges::find(spec->elements, pack::Element::Kind::Drain,
                                       &pack::Element::kind)->center;
  pack::PackGame game(std::move(*spec));
  for (int ball = 1; ball <= game.spec().balls; ++ball) {
    for (int i = 0; i < 3000; ++i) {  // Past the ball save.
      game.placeBall(0, {610, 900}, {});
      game.step({});
    }
    game.addScore(10'000);
    game.placeBall(0, drain, {0, 100});
    for (int i = 0; ball < game.spec().balls && i < 600 && game.ball() == ball; ++i) {
      game.step({});
    }
    CHECK(game.ball() == ball || ball < game.spec().balls);
  }
  CHECK(game.ball() == game.spec().balls && !game.gameOver());
  return game.save();
}

// Leaving during the last ball's bonus count: the score was recorded as the
// ball drained, and no unfinished game is left behind.
void testQuitDuringTheLastCount(const Screen& on) {
  const fs::path data = fs::current_path() / "data";
  fs::remove_all(data);
  fs::create_directories(data);
  const std::string directory = data.string() + "/";
  const std::vector<std::uint8_t> bytes = lastBallAtTheDrain();
  pinball::SaveStore saved(directory, "savedgame-abyss_carnival.bin");
  CHECK(saved.writeBytes(std::string(reinterpret_cast<const char*>(bytes.data()), bytes.size())));
  const auto s = shell(on, directory);
  choose(*s);
  (void)settle(*s);
  CHECK(firstControl(*s) == "RESUME");
  s->activate(0);
  for (int i = 0; i < 120; ++i) {
    frame(*s);  // The drain, and a second of the count.
  }
  CHECK(s->playing());
  pinball::ScoreStore scores(directory, "scores-abyss_carnival.txt");
  CHECK(scores.load().best() >= 10'000);
  key(*s, SDLK_ESCAPE, SDL_SCANCODE_ESCAPE);
  frame(*s);
  s->suspend();
  CHECK(!saved.present());
  CHECK(scores.load().size() == 1);
  fs::remove_all(data);
}

// A phone's narrow bay during a takeover: the badge alone, and with no badge
// what it had before.
void testNarrowBay() {
  namespace pack = pinball::pack;
  const pinball::AssetLoader assets = pinball::AssetLoader::fromExecutableLocation();
  SDL_Surface* const canvas = SDL_CreateSurface(390, 844, SDL_PIXELFORMAT_RGBA32);
  SDL_Renderer* const renderer = SDL_CreateSoftwareRenderer(canvas);
  CHECK(renderer != nullptr);
  std::ifstream file(fs::path(SDL_GetBasePath()) / "assets/tables/abyss_carnival/table.json");
  const std::string json{std::istreambuf_iterator<char>(file), {}};
  std::string error;
  const auto spec = pack::loadTable(json, error);
  CHECK(spec.has_value());
  if (renderer != nullptr && spec) {
    pinball::PackSkin::Screen screen;
    screen.surface = {390.0F, 844.0F, 47.0F, 34.0F, 0.0F, 0.0F};
    screen.idiom = pinball::screen::Idiom::Touch;
    pinball::Uploads uploads;
    const auto skin =
        pinball::PackSkin::load(assets, "abyss_carnival", {}, screen, uploads);
    CHECK(skin != nullptr);
    if (skin) {
      CHECK(uploads.upload(renderer, 0));
      const auto where = skin->arrange(screen.surface, screen.idiom, screen.tableWidth,
                                       screen.tableHeight, false);
      CHECK(where.strip.w > 0.0F);
      std::uint32_t serial = 0;
      // The narrow bay's pixels with a takeover saying this, or with none.
      const auto bay = [&](const char* subtitle, const char* badge, bool callout = true) {
        pack::BoardItem item;
        item.priority = 7;
        item.mode = pack::BoardMode::Takeover;
        item.replacesScore = true;
        item.serial = ++serial;
        const auto copy = [](const char* from, pack::BoardWords& into) {
          (void)std::snprintf(into.data(), into.size(), "%s", from);
        };
        copy("MAW JACKPOT!", item.stripTitle);
        copy(subtitle, item.stripSubtitle);
        copy(badge, item.stripBadge);
        pinball::PackSkin::Readout now;
        now.score = 1'234'567;
        now.status = "BALL 1";
        now.rules = &spec->presentation.policy.board;
        if (callout) {
          now.board.item = &item;
          now.board.age = 0.2F;
        }
        SDL_SetRenderDrawColor(renderer, 0, 0, 0, 255);
        SDL_RenderClear(renderer);
        skin->drawFront(renderer, where, now);
        SDL_FlushRenderer(renderer);
        std::vector<std::uint8_t> pixels;
        const auto& r = where.status;
        for (int y = static_cast<int>(r.y); y < static_cast<int>(r.y + r.h); ++y) {
          const auto* row = static_cast<const std::uint8_t*>(canvas->pixels) +
                            static_cast<std::ptrdiff_t>(y) * canvas->pitch;
          pixels.insert(pixels.end(), row + static_cast<int>(r.x) * 4,
                        row + static_cast<int>(r.x + r.w) * 4);
        }
        return pixels;
      };
      const auto before = bay("", "", false);
      CHECK(bay("KEEP SHOOTING!", "") == before);
      const auto badged = bay("", "+1.5M");
      CHECK(badged != before);
      CHECK(bay("KEEP SHOOTING!", "+1.5M") == badged);
    }
  }
  SDL_DestroyRenderer(renderer);
  SDL_DestroySurface(canvas);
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

// What the curtain does with its pictures, a little each frame: a damaged one
// is left out, and the rest are still made however many frames that takes.
void testCurtainGoesOnPastDamage(const Screen& on) {
  pinball::Uploads uploads;
  pinball::TexturePtr bad;
  pinball::TexturePtr first;
  pinball::TexturePtr last;
  const auto picture = [] {
    return pinball::SurfacePtr(SDL_CreateSurface(8, 8, SDL_PIXELFORMAT_RGBA32));
  };
  uploads.add(bad, pinball::SurfacePtr());
  uploads.add(first, picture());
  uploads.add(last, picture());
  int frames = 1;
  while (!uploads.finish(on.renderer, 1) && frames < 100) {  // A nanosecond each.
    ++frames;
  }
  CHECK(frames > 1);
  CHECK(bad == nullptr && first != nullptr && last != nullptr);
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
    testQuitDuringTheLastCount(on);
    testCurtainGoesOnPastDamage(on);
    testNarrowBay();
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
