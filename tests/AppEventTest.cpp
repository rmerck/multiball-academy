// The application's handling of events, driven as SDL would drive it: keys,
// fingers, window changes and the life cycle of a mobile application. Runs
// the real App on SDL's dummy video and audio drivers, with no window on
// any screen, no sound and no score file.
#include <iterator>
#include <fstream>
#include <SDL3/SDL.h>

#include <algorithm>
#include <cstddef>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <exception>
#include <filesystem>
#include <memory>
#include <random>
#include <string>
#include <string_view>
#include <system_error>
#include <vector>

#if defined(_WIN32)
#include <process.h>
#else
#include <unistd.h>
#endif

#include "Check.hpp"
#include "core/Args.hpp"
#include "core/Feedback.hpp"
#include "core/FrontLayout.hpp"
#include "core/FrontMenu.hpp"
#include "core/Game.hpp"
#include "core/LightShow.hpp"
#include "core/OverlayLayout.hpp"
#include "core/Scenes.hpp"
#include "core/ScreenLayout.hpp"
#include "core/TouchControls.hpp"
#include "core/Version.hpp"
#include "platform/About.hpp"
#include "platform/App.hpp"
#include "platform/AudioOutput.hpp"
#include "platform/Assets.hpp"
#include "platform/Menus.hpp"
#include "platform/SaveStore.hpp"
#include "platform/ios/IosSystem.hpp"

namespace {

using pinball::App;
using pinball::AppOptions;
using pinball::FrameResult;
using pinball::screen::Rect;

// Over the environment too, which the test runner may have set.
void setAudioDriver(const char* name) {
  SDL_SetHintWithPriority(SDL_HINT_AUDIO_DRIVER, name, SDL_HINT_OVERRIDE);
}

// Eight simulation steps for every frame: the most a frame may run.
constexpr double kFastFrame = 8.0 / 120.0;

// The clock the applications under test go by for their guards and repeats
// (AppOptions::clockMs). It moves only when a test waits, so a slow or busy
// machine changes nothing: the initials guard, a held arrow's repeat and
// the cursor's blink see exactly the time the test says has passed.
std::uint64_t gClockMs = 1'000'000;

// As if ms had passed, for those guards and repeats.
void advanceClock(std::uint64_t ms) { gClockMs += ms; }

// Stands in for the system's browser: nothing opens, the address is kept.
std::vector<std::string> gOpened;

AppOptions playerOptions(pinball::screen::Idiom idiom) {
  AppOptions options;
  options.openLink = [](const char* url) {
    gOpened.emplace_back(url);
    return true;
  };
  options.idiom = idiom;
  options.flightAcademy = true;  // Most of these tests are its own.
  options.clockMs = [] { return gClockMs; };
  options.keepScores = false;
  options.fixedFrameSeconds = kFastFrame;
  // Straight to the game: the title has tests of its own.
  options.showTitle = false;
  // Whatever the machine's own accessibility settings say.
  options.reduceMotion = false;
  return options;
}

// As a player opens the game: the title first.
AppOptions titleOptions(pinball::screen::Idiom idiom) {
  AppOptions options = playerOptions(idiom);
  options.showTitle = true;
  options.startOnTables = false;
  return options;
}

void key(App& app, SDL_Keycode code, SDL_Scancode scancode, SDL_Keymod mod = SDL_KMOD_NONE,
         bool repeat = false) {
  SDL_Event event{};
  event.key.type = SDL_EVENT_KEY_DOWN;
  event.key.key = code;
  event.key.scancode = scancode;
  event.key.mod = mod;
  event.key.down = true;
  event.key.repeat = repeat;
  app.handleEvent(event);
}

void system(App& app, SDL_EventType type) {
  SDL_Event event{};
  event.type = type;
  app.handleEvent(event);
}

struct Point {
  float x;
  float y;
};

Point centreOf(const Rect& r) { return {r.x + r.w * 0.5F, r.y + r.h * 0.5F}; }

// A finger event at a place on the canvas, as SDL reports it: a fraction of
// the window.
// The device is the mouse standing in for a finger, which SDL counts as a
// touch screen whenever the application runs its touch layout.
void finger(App& app, SDL_EventType type, SDL_FingerID id, Point canvas,
            SDL_TouchID device = SDL_MOUSE_TOUCHID) {
  const pinball::screen::Layout layout = app.status().layout;
  SDL_Event event{};
  event.tfinger.type = type;
  event.tfinger.touchID = device;
  event.tfinger.fingerID = id;
  event.tfinger.x = canvas.x / layout.canvasWidth;
  event.tfinger.y = canvas.y / layout.canvasHeight;
  app.handleEvent(event);
}

void tap(App& app, Point canvas, SDL_FingerID id = 50) {
  finger(app, SDL_EVENT_FINGER_DOWN, id, canvas);
  finger(app, SDL_EVENT_FINGER_UP, id, canvas);
}

bool frames(App& app, int count) {
  for (int i = 0; i < count; ++i) {
    if (app.frame() != FrameResult::Continue) {
      return false;
    }
  }
  return true;
}

Point flipperPoint(const pinball::screen::Layout& layout, bool left) {
  const Rect& zone = left ? layout.flipperLeftZone : layout.flipperRightZone;
  return {left ? zone.x + 4.0F : zone.x + zone.w - 4.0F, zone.y + zone.h - 4.0F};
}

// Plays balls without flipping until the game is over. hold and release
// work the plunger. False if the game would not end.
template <typename Hold, typename Release>
bool playToGameOver(App& app, Hold hold, Release release) {
  for (int round = 0; round < 400; ++round) {
    for (int i = 0; i < 12; ++i) {
      hold();
      if (!frames(app, 1)) {
        return false;
      }
    }
    release();
    for (int i = 0; i < 40; ++i) {
      if (!frames(app, 1)) {
        return false;
      }
      const App::Status status = app.status();
      if (status.gameOver || status.entryOpen) {
        return true;
      }
    }
  }
  return false;
}

void testDesktopKeys() {
  const std::unique_ptr<App> app = App::create(playerOptions(pinball::screen::Idiom::Desktop));
  CHECK(app != nullptr);
  if (!app) {
    return;
  }
  CHECK(frames(*app, 5));
  App::Status status = app->status();
  CHECK(status.layout.idiom == pinball::screen::Idiom::Desktop);
  CHECK(status.layout.canvasWidth == 1280.0F && status.layout.canvasHeight == 960.0F);
  CHECK(!status.paused && !status.aboutOpen && !status.entryOpen && !status.interrupted);
  CHECK(status.steps > 0);
  CHECK(status.drawnFrames == status.frames);

  // F3 pauses: no more steps. Key repeat does not toggle it back.
  key(*app, SDLK_F3, SDL_SCANCODE_F3);
  key(*app, SDLK_F3, SDL_SCANCODE_F3, SDL_KMOD_NONE, true);
  CHECK(app->status().paused);
  CHECK(frames(*app, 3));
  const std::uint64_t stepsAtPause = app->status().steps;
  CHECK(frames(*app, 3));
  const std::uint32_t drawnAtPause = app->status().drawnFrames;
  CHECK(frames(*app, 20));
  status = app->status();
  CHECK(status.steps == stepsAtPause);
  // A loop that cannot sleep does not redraw the standing picture.
  CHECK(status.drawnFrames == drawnAtPause);
  CHECK(status.frames >= 31);
  // An event may have changed it: drawn for a few frames more (the
  // drawable can change a frame after the event), then still again.
  key(*app, SDLK_M, SDL_SCANCODE_M);
  CHECK(app->status().muted);
  CHECK(frames(*app, 10));
  CHECK(app->status().drawnFrames == drawnAtPause + App::kRedrawsAfterEvent);
  key(*app, SDLK_M, SDL_SCANCODE_M);
  CHECK(!app->status().muted);
  key(*app, SDLK_N, SDL_SCANCODE_N);
  CHECK(!app->status().musicOn);
  key(*app, SDLK_N, SDL_SCANCODE_N);
  CHECK(app->status().musicOn);
  // A control pressed during the pause does not reach the game after it.
  key(*app, SDLK_F3, SDL_SCANCODE_F3);
  CHECK(!app->status().paused);
  // F2 over a game in progress only asks; F3 takes the question back.
  CHECK(frames(*app, 3));
  key(*app, SDLK_F2, SDL_SCANCODE_F2);
  CHECK(app->status().paused && app->status().confirmNewGame);
  key(*app, SDLK_F3, SDL_SCANCODE_F3);
  CHECK(!app->status().paused && !app->status().confirmNewGame);
  CHECK(frames(*app, 3));
  status = app->status();
  CHECK(status.steps > stepsAtPause);
  CHECK(!status.input.newGame);

  // P pauses too (a Mac laptop's F3 is Mission Control), and F3 resumes.
  key(*app, SDLK_P, SDL_SCANCODE_P);
  CHECK(app->status().paused);
  key(*app, SDLK_F3, SDL_SCANCODE_F3);
  CHECK(!app->status().paused);

  // F1 opens the About screen and closes it; Escape closes it too. F3 does
  // nothing behind it. The game stands still.
  key(*app, SDLK_F1, SDL_SCANCODE_F1);
  CHECK(app->status().aboutOpen);
  CHECK(app->status().about.page == pinball::AboutPage::Scores);
  key(*app, SDLK_F3, SDL_SCANCODE_F3);
  CHECK(!app->status().paused);
  CHECK(frames(*app, 2));
  const std::uint64_t stepsAtAbout = app->status().steps;
  CHECK(frames(*app, 5));
  CHECK(app->status().steps == stepsAtAbout);
  key(*app, SDLK_ESCAPE, SDL_SCANCODE_ESCAPE);
  CHECK(!app->status().aboutOpen);
  key(*app, SDLK_ESCAPE, SDL_SCANCODE_ESCAPE);
  CHECK(!app->status().aboutOpen);
  key(*app, SDLK_F1, SDL_SCANCODE_F1);
  key(*app, SDLK_F1, SDL_SCANCODE_F1);
  CHECK(!app->status().aboutOpen);

  // The desktop has no on-screen controls: fingers do nothing anywhere.
  for (float y = 0.0F; y < 960.0F; y += 120.0F) {
    for (float x = 0.0F; x < 1280.0F; x += 160.0F) {
      finger(*app, SDL_EVENT_FINGER_DOWN, 3, {x, y});
      CHECK(frames(*app, 1));
      status = app->status();
      CHECK(!status.paused && !status.aboutOpen);
      CHECK(!status.input.leftFlipper && !status.input.rightFlipper && !status.input.plunger);
      finger(*app, SDL_EVENT_FINGER_UP, 3, {x, y});
    }
  }

  // A pressed control reaches the next step, and only while it is pressed.
  key(*app, SDLK_Z, SDL_SCANCODE_Z);
  CHECK(frames(*app, 1));
  CHECK(app->status().input.leftFlipper);
  CHECK(frames(*app, 1));
  CHECK(!app->status().input.leftFlipper);

  // Play the game out with the plunger alone. The score makes the (empty)
  // table, so the initials prompt opens.
  const bool over = playToGameOver(
      *app, [&app] { key(*app, SDLK_SPACE, SDL_SCANCODE_SPACE); }, [] {});
  CHECK(over);
  status = app->status();
  CHECK(status.entryOpen);
  if (!status.entryOpen) {
    return;
  }
  CHECK(status.initials == (pinball::Initials{'A', 'A', 'A'}) && status.cursor == 0);
  // In its first moments the prompt takes no keys: they are still play.
  key(*app, SDLK_Q, SDL_SCANCODE_Q);
  key(*app, SDLK_RETURN, SDL_SCANCODE_RETURN);
  CHECK(app->status().entryOpen);
  CHECK(app->status().initials[0] == 'A');
  // F1 does not open the About screen over it.
  key(*app, SDLK_F1, SDL_SCANCODE_F1);
  CHECK(!app->status().aboutOpen);
  advanceClock(750);
  // A shortcut is not typing.
  key(*app, SDLK_Q, SDL_SCANCODE_Q, SDL_KMOD_GUI);
  CHECK(app->status().initials[0] == 'A');
  // Letters, the arrows, backspace.
  key(*app, SDLK_Q, SDL_SCANCODE_Q);
  status = app->status();
  CHECK(status.initials[0] == 'Q' && status.cursor == 1);
  key(*app, SDLK_UP, SDL_SCANCODE_UP);
  key(*app, SDLK_UP, SDL_SCANCODE_UP);
  key(*app, SDLK_DOWN, SDL_SCANCODE_DOWN);
  CHECK(app->status().initials[1] == 'B');
  key(*app, SDLK_RIGHT, SDL_SCANCODE_RIGHT);
  key(*app, SDLK_DOWN, SDL_SCANCODE_DOWN);
  status = app->status();
  CHECK(status.cursor == 2 && status.initials[2] == 'Z');
  key(*app, SDLK_BACKSPACE, SDL_SCANCODE_BACKSPACE);
  key(*app, SDLK_LEFT, SDL_SCANCODE_LEFT);
  key(*app, SDLK_LEFT, SDL_SCANCODE_LEFT);
  CHECK(app->status().cursor == 0);
  // Space is the plunger, not Enter.
  key(*app, SDLK_SPACE, SDL_SCANCODE_SPACE);
  CHECK(app->status().entryOpen && app->status().cursor == 0);
  // The cursor blinks: a standing prompt is drawn again when it does, and
  // not for every frame.
  CHECK(frames(*app, 2));
  const std::uint32_t drawnAtPrompt = app->status().drawnFrames;
  const std::uint32_t framesAtPrompt = app->status().frames;
  for (int i = 0; i < 12; ++i) {
    advanceClock(100);
    CHECK(frames(*app, 3));
  }
  status = app->status();
  CHECK(status.drawnFrames > drawnAtPrompt);
  CHECK(status.drawnFrames - drawnAtPrompt < status.frames - framesAtPrompt);
  // Enter confirms a letter at a time; the third closes the prompt.
  key(*app, SDLK_RETURN, SDL_SCANCODE_RETURN);
  key(*app, SDLK_KP_ENTER, SDL_SCANCODE_KP_ENTER);
  CHECK(app->status().entryOpen && app->status().cursor == 2);
  key(*app, SDLK_RETURN, SDL_SCANCODE_RETURN);
  status = app->status();
  CHECK(!status.entryOpen && status.gameOver);

  // F2 starts another game.
  CHECK(frames(*app, 2));
  key(*app, SDLK_F2, SDL_SCANCODE_F2);
  CHECK(frames(*app, 2));
  CHECK(!app->status().gameOver);

  // Quit ends the loop, and the exit code is success.
  system(*app, SDL_EVENT_QUIT);
  CHECK(app->frame() == FrameResult::Quit);
  CHECK(app->finish() == 0);
  CHECK(app->finish() == 0);
}

void testQuitAtThePromptKeepsTheScore() {
  const std::unique_ptr<App> app = App::create(playerOptions(pinball::screen::Idiom::Desktop));
  CHECK(app != nullptr);
  if (!app) {
    return;
  }
  CHECK(playToGameOver(
      *app, [&app] { key(*app, SDLK_SPACE, SDL_SCANCODE_SPACE); }, [] {}));
  CHECK(app->status().entryOpen);
  // Escape accepts the letters as they stand (after the guard).
  advanceClock(750);
  key(*app, SDLK_ESCAPE, SDL_SCANCODE_ESCAPE);
  CHECK(!app->status().entryOpen);
}

// This process's id, for names no other process makes.
std::uint64_t processId() {
#if defined(_WIN32)
  return static_cast<std::uint64_t>(_getpid());
#else
  return static_cast<std::uint64_t>(getpid());
#endif
}

// A scratch directory for the game's files (AppOptions::dataDirectory), so
// that no test reads or writes the player's own. Removed at the end.
class ScratchDir {
 public:
  explicit ScratchDir(const char* name) {
    namespace fs = std::filesystem;
    std::error_code error;
    const fs::path base = fs::temp_directory_path(error);
    if (error) {
      return;
    }
    // A name no other run has: the process, a random number and a count,
    // made only if it is not there already (and tried again if it is), so
    // runs side by side, or one left behind by a run that was killed, never
    // share a directory.
    static std::uint32_t made = 0;
    std::random_device entropy;
    for (int attempt = 0; attempt < 16; ++attempt) {
      const std::uint64_t random =
          (static_cast<std::uint64_t>(entropy()) << 32) ^ entropy() ^ SDL_GetTicksNS();
      const fs::path candidate =
          base / (std::string(name) + "-" + std::to_string(processId()) + "-" +
                  std::to_string(random) + "-" + std::to_string(made++));
      if (fs::create_directory(candidate, error) && !error) {
        path_ = candidate;
        return;
      }
    }
  }
  ~ScratchDir() {
    if (!path_.empty()) {
      std::error_code ignored;
      std::filesystem::remove_all(path_, ignored);
    }
  }
  ScratchDir(const ScratchDir&) = delete;
  ScratchDir& operator=(const ScratchDir&) = delete;
  [[nodiscard]] bool usable() const { return !path_.empty(); }
  // With a trailing separator, as AppOptions::dataDirectory wants it.
  [[nodiscard]] std::string directory() const { return (path_ / "").string(); }
  [[nodiscard]] std::string file(const char* name) const { return (path_ / name).string(); }

 private:
  std::filesystem::path path_;
};

// A run given a scene is not the player's game: when it ends with a score
// that makes the table, nothing is written to the score file, even with
// scores kept (in a build that stages scenes the game is the staged one; in
// any other the scene is ignored but the score is still not kept). The same
// game without a scene does write it, which shows the test sees the file.
void testStagedSceneKeepsNoScore() {
  const ScratchDir scratch("pinball-app-scores");
  CHECK(scratch.usable());
  if (!scratch.usable()) {
    return;
  }
  const std::string file = scratch.file("highscores.txt");
  const auto playOut = [&](bool staged) {
    std::remove(file.c_str());
    AppOptions options = playerOptions(pinball::screen::Idiom::Desktop);
    options.keepScores = true;
    options.dataDirectory = scratch.directory();
    if (staged) {
      options.scene = pinball::Scene::Course;
    }
    const std::unique_ptr<App> app = App::create(options);
    CHECK(app != nullptr);
    if (!app) {
      return;
    }
    CHECK(playToGameOver(
        *app, [&app] { key(*app, SDLK_SPACE, SDL_SCANCODE_SPACE); }, [] {}));
    CHECK(app->status().entryOpen);
    advanceClock(750);
    key(*app, SDLK_ESCAPE, SDL_SCANCODE_ESCAPE);
    CHECK(!app->status().entryOpen);
    CHECK(app->finish() == 0);
  };
  playOut(false);
  CHECK(SDL_GetPathInfo(file.c_str(), nullptr));
  playOut(true);
  CHECK(!SDL_GetPathInfo(file.c_str(), nullptr));
}

// The saved game (docs/RESUME.md), kept in a scratch directory.
bool exists(const std::string& file) { return SDL_GetPathInfo(file.c_str(), nullptr); }

// Launches the ball and plays a few seconds without flipping.
void launchAndPlay(App& app) {
  for (int i = 0; i < 12; ++i) {
    key(app, SDLK_SPACE, SDL_SCANCODE_SPACE);
    CHECK(frames(app, 1));
  }
  CHECK(frames(app, 30));
}

// A game saved during a multiball resumes into the multiball as it stands:
// the light show takes it as found and never plays the multiball's start
// show again (the blackout and sweep; in gold for Graduation Day), paused or
// played on. Graduation's show starts on the multiball itself appearing, not
// on a sound, so a show that saw the table before the restore would replay
// it: that is what the light show's reset on resume prevents.
void testResumedMultiballKeepsItsShow() {
  using pinball::Multiball;
  using pinball::fx::Show;
  for (const pinball::Scene scene : {pinball::Scene::Multiball, pinball::Scene::Graduation}) {
    const ScratchDir scratch("pinball-app-resume-multiball");
    CHECK(scratch.usable());
    if (!scratch.usable()) {
      return;
    }
    {
      pinball::Game staged;
      CHECK(pinball::stageScene(staged, scene));
      CHECK(staged.rules().multiball() != Multiball::None);
      pinball::SaveStore store(scratch.directory());
      CHECK(store.write(staged.snapshot()));
    }
    AppOptions options = playerOptions(pinball::screen::Idiom::Desktop);
    options.keepScores = true;
    options.dataDirectory = scratch.directory();
    const std::unique_ptr<App> app = App::create(options);
    CHECK(app != nullptr);
    if (!app) {
      return;
    }
    CHECK(app->hasSavedGame());
    // The table's show has seen a game with no multiball first, as a
    // player's has when CONTINUE is chosen: the restored multiball must not
    // look new.
    CHECK(frames(*app, 3));
    CHECK(app->status().multiball == Multiball::None);
    CHECK(app->resumeSavedGame());
    const auto noStartShow = [&app] {
      const Show show = app->status().lightShow;
      return show != Show::MultiballStart && show != Show::Graduation;
    };
    App::Status status = app->status();
    CHECK(status.paused && status.multiball != Multiball::None);
    CHECK(noStartShow());
    CHECK(frames(*app, 5));
    CHECK(noStartShow());
    // Played on: still no start show, step by step.
    key(*app, SDLK_F3, SDL_SCANCODE_F3);
    for (int i = 0; i < 40; ++i) {
      CHECK(frames(*app, 1));
      CHECK(!app->status().paused);
      CHECK(noStartShow());
    }
    CHECK(app->finish() == 0);
  }
}

void testSavedGame() {
  const ScratchDir scratch("pinball-app-save");
  CHECK(scratch.usable());
  if (!scratch.usable()) {
    return;
  }
  const std::string file = scratch.file("savedgame.bin");
  AppOptions options = playerOptions(pinball::screen::Idiom::Desktop);
  options.keepScores = true;
  options.dataDirectory = scratch.directory();

  std::uint64_t savedSteps = 0;
  {
    const std::unique_ptr<App> app = App::create(options);
    CHECK(app != nullptr);
    if (!app) {
      return;
    }
    CHECK(!app->hasSavedGame());
    // Not a game in progress until a ball is played: nothing to keep.
    system(*app, SDL_EVENT_WILL_ENTER_BACKGROUND);
    CHECK(!exists(file));
    system(*app, SDL_EVENT_DID_ENTER_FOREGROUND);
    launchAndPlay(*app);
    // On the way to the background the game is written, at once.
    const std::uint64_t before = SDL_GetTicksNS();
    system(*app, SDL_EVENT_WILL_ENTER_BACKGROUND);
    const double ms = static_cast<double>(SDL_GetTicksNS() - before) / 1e6;
    std::printf("app_tests: going to the background with a game took %.2f ms\n", ms);
    CHECK(exists(file));
    savedSteps = app->status().steps;
    // Back in front with the game in memory: the copy goes.
    system(*app, SDL_EVENT_DID_ENTER_FOREGROUND);
    CHECK(!exists(file));
    // Out again, and ended there by the system.
    system(*app, SDL_EVENT_WILL_ENTER_BACKGROUND);
    system(*app, SDL_EVENT_DID_ENTER_BACKGROUND);
    CHECK(exists(file));
    system(*app, SDL_EVENT_TERMINATING);
    CHECK(app->finish() == 0);
    CHECK(exists(file));
  }
  {
    // Next launch: offered; resumed paused, where it was; the file is gone
    // the moment it is resumed, and it resumes once.
    const std::unique_ptr<App> app = App::create(options);
    CHECK(app != nullptr);
    if (!app) {
      return;
    }
    CHECK(app->hasSavedGame());
    CHECK(exists(file));
    CHECK(app->status().lightShowResets == 0);
    CHECK(app->resumeSavedGame());
    CHECK(!exists(file));
    CHECK(!app->hasSavedGame());
    CHECK(!app->resumeSavedGame());
    App::Status status = app->status();
    // The lights start afresh on the restored table, once.
    CHECK(status.lightShowResets == 1);
    CHECK(status.paused);
    CHECK(status.steps == savedSteps);
    CHECK(!status.gameOver);
    CHECK(frames(*app, 10));
    CHECK(app->status().steps == savedSteps);
    // Played on, then the Mac's Quit: kept again.
    key(*app, SDLK_F3, SDL_SCANCODE_F3);
    CHECK(frames(*app, 10));
    CHECK(app->status().steps > savedSteps);
    CHECK(app->finish() == 0);
    CHECK(exists(file));
  }
  {
    // Two copies of the game started on the same save (two windows on a
    // Mac): the one that resumes it first has it; the other is refused.
    const std::unique_ptr<App> first = App::create(options);
    const std::unique_ptr<App> second = App::create(options);
    CHECK(first != nullptr && second != nullptr);
    if (!first || !second) {
      return;
    }
    CHECK(first->hasSavedGame() && second->hasSavedGame());
    CHECK(first->resumeSavedGame());
    CHECK(!second->resumeSavedGame());
    CHECK(!second->hasSavedGame());
    CHECK(second->status().steps != first->status().steps);
    // The first quits in the middle of its game: kept for next time.
    key(*first, SDLK_F3, SDL_SCANCODE_F3);
    CHECK(frames(*first, 5));
    CHECK(first->finish() == 0);
    CHECK(exists(file));
  }
  {
    // A new game asked for instead: the save goes at once.
    const std::unique_ptr<App> app = App::create(options);
    CHECK(app != nullptr && app->hasSavedGame());
    if (!app) {
      return;
    }
    CHECK(frames(*app, 2));
    CHECK(exists(file));
    // F2 over it only asks; a second press starts another.
    key(*app, SDLK_F2, SDL_SCANCODE_F2);
    CHECK(app->status().paused && app->status().confirmNewGame);
    CHECK(exists(file));
    key(*app, SDLK_F2, SDL_SCANCODE_F2);
    CHECK(frames(*app, 3));
    CHECK(!app->hasSavedGame());
    CHECK(!exists(file));
    // And nothing is kept for a game not yet played.
    CHECK(app->finish() == 0);
    CHECK(!exists(file));
    // Played, it is kept.
    launchAndPlay(*app);
    CHECK(app->finish() == 0);
    CHECK(exists(file));
  }
  {
    // The table's own game played instead: the save goes when the ball
    // goes into play.
    const std::unique_ptr<App> app = App::create(options);
    CHECK(app != nullptr && app->hasSavedGame());
    if (!app) {
      return;
    }
    CHECK(frames(*app, 5));
    CHECK(exists(file));
    launchAndPlay(*app);
    CHECK(!app->hasSavedGame());
    CHECK(!exists(file));
    CHECK(app->finish() == 0);
    CHECK(exists(file));
  }
  {
    // A menu's PLAY that starts nothing yet discards it by hand.
    const std::unique_ptr<App> app = App::create(options);
    CHECK(app != nullptr && app->hasSavedGame());
    if (!app) {
      return;
    }
    app->discardSavedGame();
    CHECK(!app->hasSavedGame());
    CHECK(!exists(file));
    launchAndPlay(*app);
    CHECK(app->finish() == 0);
    CHECK(exists(file));
  }
  {
    // Resumed and played to the end: over, so nothing is kept, now or at
    // quitting.
    const std::unique_ptr<App> app = App::create(options);
    CHECK(app != nullptr && app->hasSavedGame());
    if (!app) {
      return;
    }
    CHECK(app->resumeSavedGame());
    key(*app, SDLK_F3, SDL_SCANCODE_F3);
    CHECK(playToGameOver(
        *app, [&app] { key(*app, SDLK_SPACE, SDL_SCANCODE_SPACE); }, [] {}));
    system(*app, SDL_EVENT_WILL_ENTER_BACKGROUND);
    system(*app, SDL_EVENT_DID_ENTER_BACKGROUND);
    CHECK(!exists(file));
    system(*app, SDL_EVENT_DID_ENTER_FOREGROUND);
    CHECK(app->finish() == 0);
    CHECK(!exists(file));
  }
  {
    // A game that goes on after its save was written, with no word that the
    // application is in front again (here: the player ends the touch
    // screen's pause), and ends: the save goes with the game.
    AppOptions touch = options;
    touch.idiom = pinball::screen::Idiom::Touch;
    const std::unique_ptr<App> app = App::create(touch);
    CHECK(app != nullptr);
    if (!app) {
      return;
    }
    CHECK(!exists(file));
    launchAndPlay(*app);
    system(*app, SDL_EVENT_WILL_ENTER_BACKGROUND);
    CHECK(exists(file));
    CHECK(app->status().paused);
    key(*app, SDLK_F3, SDL_SCANCODE_F3);
    CHECK(!app->status().paused);
    CHECK(frames(*app, 5));
    CHECK(exists(file));
    CHECK(playToGameOver(
        *app, [&app] { key(*app, SDLK_SPACE, SDL_SCANCODE_SPACE); }, [] {}));
    CHECK(!exists(file));
    CHECK(app->finish() == 0);
    CHECK(!exists(file));
  }
  {
    // A file that is not a good save (here: one cut short) is not offered,
    // and is deleted.
    {
      const std::unique_ptr<App> app = App::create(options);
      CHECK(app != nullptr);
      if (!app) {
        return;
      }
      launchAndPlay(*app);
      CHECK(app->finish() == 0);
    }
    CHECK(exists(file));
    std::filesystem::resize_file(file, 100);
    const std::unique_ptr<App> app = App::create(options);
    CHECK(app != nullptr);
    if (!app) {
      return;
    }
    CHECK(!app->hasSavedGame());
    CHECK(!exists(file));
  }
  {
    // A run that is not the player's keeps nothing: a timed run, and one
    // with the player's files turned off.
    AppOptions timed = options;
    timed.frameLimit = 400;
    const std::unique_ptr<App> app = App::create(timed);
    CHECK(app != nullptr);
    if (!app) {
      return;
    }
    launchAndPlay(*app);
    system(*app, SDL_EVENT_WILL_ENTER_BACKGROUND);
    CHECK(!exists(file));
    system(*app, SDL_EVENT_DID_ENTER_FOREGROUND);
    AppOptions none = playerOptions(pinball::screen::Idiom::Desktop);
    const std::unique_ptr<App> other = App::create(none);
    CHECK(other != nullptr);
    if (!other) {
      return;
    }
    launchAndPlay(*other);
    system(*other, SDL_EVENT_WILL_ENTER_BACKGROUND);
    CHECK(other->finish() == 0);
    CHECK(!exists(file));
  }
  {
    // A staged scene is not the player's game either.
    AppOptions staged = options;
    staged.scene = pinball::Scene::Multiball;
    const std::unique_ptr<App> app = App::create(staged);
    CHECK(app != nullptr);
    if (!app) {
      return;
    }
    launchAndPlay(*app);
    system(*app, SDL_EVENT_WILL_ENTER_BACKGROUND);
    system(*app, SDL_EVENT_DID_ENTER_BACKGROUND);
    CHECK(app->finish() == 0);
    CHECK(!exists(file));
  }
}

void testLifecycle() {
  const std::unique_ptr<App> app = App::create(playerOptions(pinball::screen::Idiom::Touch));
  CHECK(app != nullptr);
  if (!app) {
    return;
  }
  CHECK(frames(*app, 5));
  const pinball::screen::Layout layout = app->status().layout;
  CHECK(layout.idiom == pinball::screen::Idiom::Touch);

  // A thumb is holding a flipper when the application is covered.
  finger(*app, SDL_EVENT_FINGER_DOWN, 1, flipperPoint(layout, true));
  CHECK(frames(*app, 2));
  CHECK(app->status().input.leftFlipper && app->status().touch.left);
  system(*app, SDL_EVENT_WILL_ENTER_BACKGROUND);
  App::Status status = app->status();
  CHECK(status.paused && status.interrupted);
  CHECK(!status.touch.left);
  CHECK(!status.input.leftFlipper);
  // Not yet in the background: the paused picture is still drawn, for a
  // few frames.
  const std::uint32_t drawnBefore = status.drawnFrames;
  CHECK(frames(*app, 8));
  CHECK(app->status().drawnFrames == drawnBefore + App::kRedrawsAfterEvent);
  const std::uint64_t stepsBefore = app->status().steps;

  // In the background nothing is drawn, whatever arrives.
  system(*app, SDL_EVENT_DID_ENTER_BACKGROUND);
  CHECK(app->status().backgrounded);
  system(*app, SDL_EVENT_LOW_MEMORY);
  CHECK(frames(*app, 5));
  status = app->status();
  CHECK(status.drawnFrames == drawnBefore + App::kRedrawsAfterEvent);
  CHECK(status.steps == stepsBefore);

  // Back: still paused, with the menu, until the player says so. The thumb
  // that never left the glass does not hold the flipper.
  system(*app, SDL_EVENT_WILL_ENTER_FOREGROUND);
  system(*app, SDL_EVENT_DID_ENTER_FOREGROUND);
  CHECK(frames(*app, 8));
  status = app->status();
  CHECK(!status.backgrounded && status.paused && status.interrupted);
  CHECK(status.steps == stepsBefore);
  // Drawn again on return, for a few frames: the drawable may be new.
  CHECK(status.drawnFrames == drawnBefore + 2 * App::kRedrawsAfterEvent);
  finger(*app, SDL_EVENT_FINGER_MOTION, 1, flipperPoint(layout, true));
  finger(*app, SDL_EVENT_FINGER_UP, 1, flipperPoint(layout, true));
  CHECK(app->status().paused);
  // After an interruption there is only TAP TO RESUME: a tap anywhere,
  // here where the NEW GAME button would be, resumes and does nothing else.
  tap(*app, centreOf(pinball::screen::menuLayout(layout).newGame));
  CHECK(!app->status().confirmNewGame && !app->status().gameOver);
  status = app->status();
  CHECK(!status.paused && !status.interrupted);
  CHECK(frames(*app, 4));
  status = app->status();
  CHECK(status.steps > stepsBefore);
  CHECK(!status.input.leftFlipper);

  // Covered for a moment only (the control panel, a call): "will enter
  // background" and straight back. Paused all the same.
  system(*app, SDL_EVENT_WILL_ENTER_BACKGROUND);
  system(*app, SDL_EVENT_DID_ENTER_FOREGROUND);
  status = app->status();
  CHECK(status.paused && status.interrupted && !status.backgrounded);
  // A tap outside the menu resumes too.
  const Rect box = pinball::screen::menuLayout(layout).box;
  tap(*app, {box.x + box.w * 0.5F, box.y - 20.0F});
  CHECK(!app->status().paused);

  // "Did enter background" with no "will" before it does all of it: the
  // game is paused, a held flipper let go, and nothing is drawn.
  finger(*app, SDL_EVENT_FINGER_DOWN, 2, flipperPoint(layout, false));
  CHECK(frames(*app, 2));
  CHECK(app->status().input.rightFlipper);
  system(*app, SDL_EVENT_DID_ENTER_BACKGROUND);
  status = app->status();
  CHECK(status.paused && status.interrupted && status.backgrounded);
  CHECK(!status.touch.right && !status.input.rightFlipper);
  system(*app, SDL_EVENT_DID_ENTER_FOREGROUND);
  finger(*app, SDL_EVENT_FINGER_UP, 2, flipperPoint(layout, false));
  tap(*app, flipperPoint(layout, false));
  CHECK(!app->status().paused);

  // The same events twice over change nothing more.
  system(*app, SDL_EVENT_WILL_ENTER_BACKGROUND);
  system(*app, SDL_EVENT_WILL_ENTER_BACKGROUND);
  system(*app, SDL_EVENT_DID_ENTER_BACKGROUND);
  system(*app, SDL_EVENT_DID_ENTER_BACKGROUND);
  system(*app, SDL_EVENT_DID_ENTER_FOREGROUND);
  system(*app, SDL_EVENT_DID_ENTER_FOREGROUND);
  CHECK(app->status().paused && !app->status().backgrounded);
  CHECK(frames(*app, 3));

  // The system ends the application: the loop ends, cleanly.
  system(*app, SDL_EVENT_TERMINATING);
  CHECK(app->frame() == FrameResult::Quit);
  CHECK(app->finish() == 0);
}

void testBackgroundKeepsAScoreAtThePrompt() {
  const std::unique_ptr<App> app = App::create(playerOptions(pinball::screen::Idiom::Touch));
  CHECK(app != nullptr);
  if (!app) {
    return;
  }
  CHECK(frames(*app, 3));
  const pinball::screen::Layout layout = app->status().layout;
  const Point centre = centreOf(layout.centreButton);
  CHECK(app->status().touch.centreRole == pinball::TouchControls::View::Centre::Launch);
  const bool over = playToGameOver(
      *app, [&] { finger(*app, SDL_EVENT_FINGER_DOWN, 9, centre); },
      [&] { finger(*app, SDL_EVENT_FINGER_UP, 9, centre); });
  CHECK(over);
  CHECK(app->status().entryOpen);
  // Going to the background at the prompt enters the score under the
  // letters shown: the application may never run again.
  system(*app, SDL_EVENT_WILL_ENTER_BACKGROUND);
  CHECK(app->status().entryOpen);
  system(*app, SDL_EVENT_DID_ENTER_BACKGROUND);
  App::Status status = app->status();
  CHECK(!status.entryOpen && status.paused && status.gameOver);
  system(*app, SDL_EVENT_DID_ENTER_FOREGROUND);
  CHECK(frames(*app, 2));
  // A tap resumes; the game is over, and the centre button starts another.
  tap(*app, centreOf(pinball::screen::menuLayout(layout).newGame));
  CHECK(!app->status().paused && app->status().gameOver);
  CHECK(frames(*app, 2));
  tap(*app, centre);
  CHECK(frames(*app, 3));
  CHECK(!app->status().gameOver);
  // From the player's own pause, NEW GAME with the game over needs no
  // second tap. (Play this one out first.)
  CHECK(playToGameOver(
      *app, [&] { finger(*app, SDL_EVENT_FINGER_DOWN, 9, centre); },
      [&] { finger(*app, SDL_EVENT_FINGER_UP, 9, centre); }));
  if (app->status().entryOpen) {
    advanceClock(750);
    tap(*app, centreOf(pinball::screen::initialsLayout(layout).ok));
  }
  CHECK(!app->status().entryOpen && app->status().gameOver);
  key(*app, SDLK_F3, SDL_SCANCODE_F3);
  CHECK(app->status().paused && !app->status().interrupted);
  tap(*app, centreOf(pinball::screen::menuLayout(layout).newGame));
  CHECK(!app->status().paused);
  CHECK(frames(*app, 3));
  CHECK(!app->status().gameOver);
}

// On a tablet a finger that starts in a bottom corner of the window is the
// system's (it resizes the window from there): it presses nothing, to the
// end, while one just outside the corner works its flipper as ever.
void testSystemCornerTouches() {
  for (const bool corners : {true, false}) {
    AppOptions options = playerOptions(pinball::screen::Idiom::Touch);
    options.systemCorners = corners;
    const std::unique_ptr<App> app = App::create(options);
    CHECK(app != nullptr);
    if (!app) {
      return;
    }
    CHECK(frames(*app, 3));
    const pinball::screen::Layout layout = app->status().layout;
    const float reach = pinball::kSystemCornerPoints / layout.pointsPerUnit;
    const Point corner{layout.canvasWidth - reach * 0.5F, layout.canvasHeight - reach * 0.5F};
    const Point beside{layout.canvasWidth - reach - 8.0F, layout.canvasHeight - reach * 0.5F};
    finger(*app, SDL_EVENT_FINGER_DOWN, 7, corner);
    CHECK(frames(*app, 2));
    CHECK(app->status().input.rightFlipper == !corners);
    finger(*app, SDL_EVENT_FINGER_MOTION, 7, beside);
    CHECK(frames(*app, 2));
    CHECK(app->status().input.rightFlipper == !corners);
    finger(*app, SDL_EVENT_FINGER_UP, 7, beside);
    CHECK(frames(*app, 2));
    CHECK(!app->status().input.rightFlipper);
    finger(*app, SDL_EVENT_FINGER_DOWN, 8, beside);
    CHECK(frames(*app, 2));
    CHECK(app->status().input.rightFlipper);
    finger(*app, SDL_EVENT_FINGER_UP, 8, beside);
    CHECK(frames(*app, 2));
  }
}

// A swipe up to leave the app begins in the band under the safe area: it
// works nothing. And a plunger whose finger the system takes, or the
// application leaves, is not fired: the ball still waits.
void testSystemSwipeAndAbandonedLaunch() {
  const std::unique_ptr<App> app = App::create(playerOptions(pinball::screen::Idiom::Touch));
  CHECK(app != nullptr);
  if (!app) {
    return;
  }
  CHECK(frames(*app, 3));
  const pinball::screen::Layout layout = app->status().layout;
  using Centre = pinball::TouchControls::View::Centre;
  // The hidden window has no safe area, so the band is only there when the
  // system reports one.
  if (layout.safe.y + layout.safe.h < layout.canvasHeight - 2.0F) {
    const Point low{layout.canvasWidth * 0.25F, layout.canvasHeight - 1.0F};
    finger(*app, SDL_EVENT_FINGER_DOWN, 1, low);
    finger(*app, SDL_EVENT_FINGER_MOTION, 1, {low.x, layout.canvasHeight * 0.5F});
    CHECK(frames(*app, 2));
    CHECK(!app->status().input.leftFlipper && !app->status().touch.left);
    finger(*app, SDL_EVENT_FINGER_CANCELED, 1, low);
  }
  CHECK(app->status().touch.centreRole == Centre::Launch);
  finger(*app, SDL_EVENT_FINGER_DOWN, 2, centreOf(layout.centreButton));
  CHECK(frames(*app, 60));
  finger(*app, SDL_EVENT_FINGER_CANCELED, 2, centreOf(layout.centreButton));
  CHECK(frames(*app, 120));
  CHECK(!app->status().input.plunger);
  CHECK(app->status().touch.centreRole == Centre::Launch);
}

// How to Play on an iPad with a keyboard attached (ui.json
// howToPlayPolicy.ipadExternalKeyboardRule): the pages written for the keys,
// the touch guide's button still on page 1, and the keys below the others. An
// iPhone keeps its touch pages.
void testHowToWithAKeyboard() {
  const pinball::AssetLoader assets = pinball::AssetLoader::fromExecutableLocation();
  const auto pages = [&assets](float width, float height, bool keyboard) {
    std::vector<std::vector<std::string>> out;
    const auto menus = pinball::Menus::create(assets, pinball::screen::Idiom::Touch,
                                              {width, height, 0, 0, 0, 0});
    CHECK(menus != nullptr);
    if (!menus) {
      return out;
    }
    menus->model().tables = {{.id = "abyss_carnival"}};
    menus->model().hardwareKeyboard = keyboard;
    menus->show("how_to_play");
    for (int page = 0; page < 5; ++page) {
      out.push_back(menus->written());
      const std::vector<pinball::Menus::Control> controls = menus->controls();
      for (std::size_t i = 0; i < controls.size(); ++i) {
        if (controls[i].label.starts_with("NEXT")) {
          (void)menus->activate(static_cast<int>(i));
          break;
        }
      }
    }
    return out;
  };
  const auto says = [](const std::vector<std::string>& page, std::string_view words) {
    return std::ranges::any_of(page, [words](const std::string& line) {
      return line.find(words) != std::string::npos;
    });
  };
  const auto touch = pages(834.0F, 1194.0F, false);
  const auto keys = pages(834.0F, 1194.0F, true);
  const auto phone = pages(393.0F, 852.0F, true);
  CHECK(touch.size() == 5 && keys.size() == 5 && phone.size() == 5);
  if (touch.size() != 5 || keys.size() != 5 || phone.size() != 5) {
    return;
  }
  CHECK(says(touch[0], "HOLD SIDES TO FLIP") && !says(touch[0], "[Z]"));
  CHECK(says(keys[0], "FLIP: Z, /") && !says(keys[0], "HOLD SIDES TO FLIP"));
  CHECK(says(phone[0], "HOLD SIDES TO FLIP") && !says(phone[0], "FLIP: Z, /"));
  CHECK(!says(touch[1], "SHIFT FLIP") && !says(keys[0], "SHIFT FLIP"));
  CHECK(says(keys[1], "[Z][/] SHIFT FLIP") && says(keys[4], "[Z][/] SHIFT FLIP"));
  CHECK(!says(phone[1], "SHIFT FLIP"));
}

void testTouchPlayAndMenus() {
  const std::unique_ptr<App> app = App::create(playerOptions(pinball::screen::Idiom::Touch));
  CHECK(app != nullptr);
  if (!app) {
    return;
  }
  CHECK(frames(*app, 3));
  const pinball::screen::Layout layout = app->status().layout;
  CHECK(layout.composition == pinball::screen::Composition::Stack);
  const Point left = flipperPoint(layout, true);
  const Point right = flipperPoint(layout, false);
  using Centre = pinball::TouchControls::View::Centre;

  // Both flippers, each finger its own; a slide across does not swap.
  finger(*app, SDL_EVENT_FINGER_DOWN, 1, left);
  finger(*app, SDL_EVENT_FINGER_DOWN, 2, right);
  finger(*app, SDL_EVENT_FINGER_MOTION, 1, right);
  CHECK(frames(*app, 2));
  App::Status status = app->status();
  CHECK(status.input.leftFlipper && status.input.rightFlipper);
  finger(*app, SDL_EVENT_FINGER_UP, 1, right);
  CHECK(frames(*app, 2));
  status = app->status();
  CHECK(!status.input.leftFlipper && status.input.rightFlipper);
  // A touch the system takes away lets go.
  finger(*app, SDL_EVENT_FINGER_CANCELED, 2, right);
  CHECK(frames(*app, 2));
  CHECK(!app->status().input.rightFlipper);
  // A tap shorter than a frame is still one press.
  tap(*app, left, 3);
  CHECK(frames(*app, 1));
  CHECK(app->status().input.leftFlipper);
  CHECK(frames(*app, 1));
  CHECK(!app->status().input.leftFlipper);

  // The centre button draws the plunger while a ball waits.
  CHECK(app->status().touch.centreRole == Centre::Launch);
  finger(*app, SDL_EVENT_FINGER_DOWN, 4, centreOf(layout.centreButton));
  CHECK(frames(*app, 12));
  status = app->status();
  CHECK(status.input.plunger && !status.input.leftFlipper && !status.input.rightFlipper);
  finger(*app, SDL_EVENT_FINGER_UP, 4, centreOf(layout.centreButton));
  CHECK(frames(*app, 2));
  CHECK(!app->status().input.plunger);
  // The nudge buttons.
  finger(*app, SDL_EVENT_FINGER_DOWN, 5, centreOf(layout.nudgeLeftButton));
  CHECK(frames(*app, 1));
  CHECK(app->status().input.nudgeLeft && !app->status().input.leftFlipper);
  finger(*app, SDL_EVENT_FINGER_UP, 5, centreOf(layout.nudgeLeftButton));

  // Only fingers on the screen count. A device SDL does not know as a
  // touch screen (a trackpad's raw fingers come this way) presses nothing.
  finger(*app, SDL_EVENT_FINGER_DOWN, 40, left, SDL_TouchID{77});
  finger(*app, SDL_EVENT_FINGER_DOWN, 41, centreOf(layout.pauseButton), SDL_TouchID{77});
  finger(*app, SDL_EVENT_FINGER_UP, 41, centreOf(layout.pauseButton), SDL_TouchID{77});
  CHECK(frames(*app, 1));
  status = app->status();
  CHECK(!status.paused && !status.input.leftFlipper && !status.touch.left);
  finger(*app, SDL_EVENT_FINGER_UP, 40, left, SDL_TouchID{77});

  // The pause button, with a thumb on a flipper at the time.
  finger(*app, SDL_EVENT_FINGER_DOWN, 6, right);
  CHECK(frames(*app, 1));
  finger(*app, SDL_EVENT_FINGER_DOWN, 7, centreOf(layout.pauseButton));
  CHECK(!app->status().paused);
  finger(*app, SDL_EVENT_FINGER_UP, 7, centreOf(layout.pauseButton));
  status = app->status();
  CHECK(status.paused && !status.interrupted);
  CHECK(!status.touch.right);
  CHECK(frames(*app, 2));
  CHECK(!app->status().input.rightFlipper);
  const std::uint64_t stepsAtPause = app->status().steps;

  const pinball::screen::MenuLayout menu = pinball::screen::menuLayout(layout);
  // The thumb still on the glass lifts over a button: it is not a tap.
  finger(*app, SDL_EVENT_FINGER_MOTION, 6, centreOf(menu.sound));
  finger(*app, SDL_EVENT_FINGER_UP, 6, centreOf(menu.sound));
  CHECK(!app->status().muted);
  tap(*app, centreOf(menu.sound));
  CHECK(app->status().muted);
  tap(*app, centreOf(menu.sound));
  CHECK(!app->status().muted);
  tap(*app, centreOf(menu.music));
  CHECK(!app->status().musicOn);
  tap(*app, centreOf(menu.music));
  CHECK(app->status().musicOn);
  // A finger that slides off a button has not pressed it.
  finger(*app, SDL_EVENT_FINGER_DOWN, 8, centreOf(menu.sound));
  finger(*app, SDL_EVENT_FINGER_MOTION, 8, centreOf(menu.music));
  finger(*app, SDL_EVENT_FINGER_UP, 8, centreOf(menu.music));
  CHECK(!app->status().muted && app->status().musicOn);
  // A tap on the menu's own background does nothing.
  tap(*app, {menu.box.x + 1.0F, menu.box.y + 1.0F});
  CHECK(app->status().paused);

  // NEW GAME asks first; another button takes the question back.
  tap(*app, centreOf(menu.newGame));
  status = app->status();
  CHECK(status.confirmNewGame && status.paused);
  tap(*app, centreOf(menu.music));
  CHECK(!app->status().confirmNewGame);
  tap(*app, centreOf(menu.music));

  // SCORES & ABOUT: the pages, and back to the menu.
  tap(*app, centreOf(menu.about));
  status = app->status();
  CHECK(status.aboutOpen && status.paused);
  CHECK(status.about.page == pinball::AboutPage::Scores);
  const pinball::screen::AboutLayout about = pinball::screen::aboutLayout(layout);
  tap(*app, centreOf(about.tabs[2]));
  CHECK(app->status().about.page == pinball::AboutPage::Licences);
  // Paging stays inside the pages there are.
  for (std::size_t i = 0; i < pinball::licencePageCount(layout) + 2; ++i) {
    tap(*app, centreOf(about.next));
  }
  CHECK(app->status().about.licencePage == pinball::licencePageCount(layout) - 1);
  for (std::size_t i = 0; i < pinball::licencePageCount(layout) + 2; ++i) {
    tap(*app, centreOf(about.previous));
  }
  CHECK(app->status().about.licencePage == 0);
  tap(*app, centreOf(about.tabs[1]));
  CHECK(app->status().about.page == pinball::AboutPage::About);
  // The privacy button hands the published address to the opener, once, and
  // the screen stays.
  gOpened.clear();
  tap(*app, centreOf(about.privacyLink));
  CHECK(app->status().aboutOpen);
  CHECK(gOpened.size() == 1);
  for (const std::string& url : gOpened) {
    CHECK(url.starts_with("https://"));
  }
  tap(*app, centreOf(about.tabs[0]));
  CHECK(app->status().about.page == pinball::AboutPage::Scores);
  tap(*app, centreOf(about.close));
  status = app->status();
  CHECK(!status.aboutOpen && status.paused);
  // Open again: the first page again. A tap outside the box closes it.
  tap(*app, centreOf(menu.about));
  tap(*app, centreOf(about.tabs[2]));
  tap(*app, {about.box.x + about.box.w * 0.5F, about.box.y - 10.0F});
  CHECK(!app->status().aboutOpen && app->status().paused);
  tap(*app, centreOf(menu.about));
  CHECK(app->status().about.page == pinball::AboutPage::Scores);
  tap(*app, centreOf(about.close));

  // Nothing ran meanwhile.
  CHECK(frames(*app, 3));
  CHECK(app->status().steps == stepsAtPause);

  // NEW GAME, twice: a new game, and play goes on.
  tap(*app, centreOf(menu.newGame));
  tap(*app, centreOf(menu.newGame));
  status = app->status();
  CHECK(!status.paused && !status.confirmNewGame);
  CHECK(frames(*app, 3));
  status = app->status();
  CHECK(status.steps > stepsAtPause && !status.gameOver);

  // The keyboard still works on a touch screen (a tablet's keyboard).
  key(*app, SDLK_Z, SDL_SCANCODE_Z);
  CHECK(frames(*app, 1));
  CHECK(app->status().input.leftFlipper);
  key(*app, SDLK_F3, SDL_SCANCODE_F3);
  CHECK(app->status().paused);
  key(*app, SDLK_F3, SDL_SCANCODE_F3);
  CHECK(!app->status().paused);
}

void testTouchInitials() {
  const std::unique_ptr<App> app = App::create(playerOptions(pinball::screen::Idiom::Touch));
  CHECK(app != nullptr);
  if (!app) {
    return;
  }
  CHECK(frames(*app, 3));
  const pinball::screen::Layout layout = app->status().layout;
  const Point centre = centreOf(layout.centreButton);
  const bool over = playToGameOver(
      *app, [&] { finger(*app, SDL_EVENT_FINGER_DOWN, 9, centre); },
      [&] { finger(*app, SDL_EVENT_FINGER_UP, 9, centre); });
  CHECK(over);
  App::Status status = app->status();
  CHECK(status.entryOpen);
  if (!status.entryOpen) {
    return;
  }
  const pinball::screen::InitialsLayout prompt = pinball::screen::initialsLayout(layout);
  // In its first moments the prompt takes no touches, and a finger that
  // came down then does nothing when it lifts later.
  finger(*app, SDL_EVENT_FINGER_DOWN, 20, centreOf(prompt.ok));
  tap(*app, centreOf(prompt.up[0]), 21);
  CHECK(app->status().entryOpen && app->status().initials[0] == 'A');
  advanceClock(750);
  finger(*app, SDL_EVENT_FINGER_UP, 20, centreOf(prompt.ok));
  CHECK(app->status().entryOpen);

  // An arrow steps its own letter, and moves the cursor there.
  tap(*app, centreOf(prompt.up[1]));
  status = app->status();
  CHECK(status.initials == (pinball::Initials{'A', 'B', 'A'}) && status.cursor == 1);
  tap(*app, centreOf(prompt.down[2]));
  status = app->status();
  CHECK(status.initials == (pinball::Initials{'A', 'B', 'Z'}) && status.cursor == 2);
  tap(*app, centreOf(prompt.down[0]));
  tap(*app, centreOf(prompt.down[0]));
  status = app->status();
  CHECK(status.initials == (pinball::Initials{'Y', 'B', 'Z'}) && status.cursor == 0);
  // A letter itself only takes the cursor.
  tap(*app, centreOf(prompt.slot[2]));
  status = app->status();
  CHECK(status.initials == (pinball::Initials{'Y', 'B', 'Z'}) && status.cursor == 2);
  // A tap beside the prompt does not dismiss it.
  tap(*app, {prompt.box.x + prompt.box.w * 0.5F, prompt.box.y - 10.0F});
  CHECK(app->status().entryOpen);

  // A held arrow repeats after a moment.
  finger(*app, SDL_EVENT_FINGER_DOWN, 30, centreOf(prompt.up[1]));
  CHECK(app->status().initials[1] == 'C');
  CHECK(frames(*app, 2));
  CHECK(app->status().initials[1] == 'C');
  advanceClock(pinball::OverlayTaps::kRepeatDelayMs + 30);
  CHECK(frames(*app, 1));
  CHECK(app->status().initials[1] == 'D');
  CHECK(frames(*app, 1));
  CHECK(app->status().initials[1] == 'D');
  advanceClock(pinball::OverlayTaps::kRepeatPeriodMs + 30);
  CHECK(frames(*app, 1));
  CHECK(app->status().initials[1] == 'E');
  finger(*app, SDL_EVENT_FINGER_UP, 30, centreOf(prompt.up[1]));
  advanceClock(pinball::OverlayTaps::kRepeatPeriodMs + 30);
  CHECK(frames(*app, 2));
  CHECK(app->status().initials == (pinball::Initials{'Y', 'E', 'Z'}));

  // OK enters the score; the game is over behind it.
  tap(*app, centreOf(prompt.ok));
  status = app->status();
  CHECK(!status.entryOpen && status.gameOver && !status.paused);
  using Centre = pinball::TouchControls::View::Centre;
  CHECK(status.touch.centreRole == Centre::Play);
  // The centre button now starts a new game.
  CHECK(frames(*app, 2));
  tap(*app, centre);
  CHECK(frames(*app, 3));
  status = app->status();
  CHECK(!status.gameOver);
  CHECK(status.touch.centreRole == Centre::Launch);
  // The initials are offered again next time.
  const bool again = playToGameOver(
      *app, [&] { finger(*app, SDL_EVENT_FINGER_DOWN, 9, centre); },
      [&] { finger(*app, SDL_EVENT_FINGER_UP, 9, centre); });
  CHECK(again);
  if (app->status().entryOpen) {
    CHECK(app->status().initials == (pinball::Initials{'Y', 'E', 'Z'}));
  }
}

void testWindowChanges() {
  const std::unique_ptr<App> app = App::create(playerOptions(pinball::screen::Idiom::Touch));
  CHECK(app != nullptr);
  if (!app) {
    return;
  }
  CHECK(frames(*app, 3));
  // The application's one window. The list is ours to free.
  SDL_Window** const windows = SDL_GetWindows(nullptr);
  SDL_Window* const window = windows != nullptr ? windows[0] : nullptr;
  SDL_free(windows);
  CHECK(window != nullptr);
  if (window == nullptr) {
    return;
  }
  pinball::screen::Layout layout = app->status().layout;
  CHECK(layout.composition == pinball::screen::Composition::Stack);
  const float canvasBefore = layout.canvasHeight;

  // The window changes size with a thumb down, the composition staying the
  // same: the thumb lets go, the layout follows, the game goes on.
  finger(*app, SDL_EVENT_FINGER_DOWN, 1, flipperPoint(layout, true));
  CHECK(frames(*app, 2));
  CHECK(app->status().input.leftFlipper);
  CHECK(SDL_SetWindowSize(window, 430, 932));
  SDL_Event resized{};
  resized.window.type = SDL_EVENT_WINDOW_RESIZED;
  resized.window.windowID = SDL_GetWindowID(window);
  app->handleEvent(resized);
  App::Status status = app->status();
  CHECK(status.layout.canvasHeight != canvasBefore);
  CHECK(status.layout.composition == pinball::screen::Composition::Stack);
  CHECK(!status.touch.left && !status.paused);
  CHECK(frames(*app, 2));
  CHECK(!app->status().input.leftFlipper);
  // The old thumb moving and lifting does nothing; a new one works, placed
  // by the new layout.
  layout = app->status().layout;
  finger(*app, SDL_EVENT_FINGER_MOTION, 1, flipperPoint(layout, false));
  finger(*app, SDL_EVENT_FINGER_UP, 1, centreOf(layout.pauseButton));
  CHECK(!app->status().paused);
  finger(*app, SDL_EVENT_FINGER_DOWN, 2, flipperPoint(layout, false));
  CHECK(frames(*app, 1));
  CHECK(app->status().input.rightFlipper && !app->status().input.leftFlipper);

  // Turned on its side: another composition. The table has moved from
  // under the hands, so the game pauses.
  CHECK(SDL_SetWindowSize(window, 1194, 834));
  app->handleEvent(resized);
  status = app->status();
  CHECK(status.layout.composition == pinball::screen::Composition::Classic);
  CHECK(status.paused && status.interrupted && !status.touch.right);
  CHECK(frames(*app, 2));
  // The menu is where the new layout puts it.
  layout = app->status().layout;
  tap(*app, centreOf(pinball::screen::menuLayout(layout).resume));
  CHECK(!app->status().paused);
  // Safe-area and pixel-size changes go the same way and are harmless
  // when nothing has changed.
  resized.window.type = SDL_EVENT_WINDOW_SAFE_AREA_CHANGED;
  app->handleEvent(resized);
  resized.window.type = SDL_EVENT_WINDOW_PIXEL_SIZE_CHANGED;
  app->handleEvent(resized);
  CHECK(!app->status().paused);
  CHECK(app->status().layout.composition == pinball::screen::Composition::Classic);
  CHECK(frames(*app, 3));

  // A foldable: the outer display, then unfolded to the inner one. Both are
  // Stack, but the table is a third smaller or larger: the game pauses.
  resized.window.type = SDL_EVENT_WINDOW_RESIZED;
  CHECK(SDL_SetWindowSize(window, 466, 678));
  app->handleEvent(resized);
  CHECK(app->status().paused);
  tap(*app, centreOf(pinball::screen::menuLayout(app->status().layout).resume));
  CHECK(!app->status().paused);
  CHECK(frames(*app, 2));
  const float outerScale = app->status().layout.pointsPerUnit;
  CHECK(SDL_SetWindowSize(window, 669, 951));
  app->handleEvent(resized);
  status = app->status();
  CHECK(status.layout.composition == pinball::screen::Composition::Stack);
  CHECK(status.layout.pointsPerUnit != outerScale);
  CHECK(status.paused && status.interrupted);
  tap(*app, centreOf(pinball::screen::menuLayout(status.layout).resume));
  CHECK(!app->status().paused);
  CHECK(frames(*app, 2));
  // Moved to another screen at the same size: paused too.
  resized.window.type = SDL_EVENT_WINDOW_DISPLAY_CHANGED;
  app->handleEvent(resized);
  CHECK(app->status().paused && app->status().interrupted);
  CHECK(frames(*app, 2));
}

void testTimedRun() {
  // A timed run draws every frame, is never paused by the system, and ends
  // by itself. In the touch idiom too, as on a device.
  AppOptions options;
  options.idiom = pinball::screen::Idiom::Touch;
  options.frameLimit = 40;
  options.backgroundAudioOpen = true;
  const std::unique_ptr<App> app = App::create(options);
  CHECK(app != nullptr);
  if (!app) {
    return;
  }
  CHECK(frames(*app, 10));
  system(*app, SDL_EVENT_WILL_ENTER_BACKGROUND);
  system(*app, SDL_EVENT_DID_ENTER_FOREGROUND);
  CHECK(!app->status().paused);
  int count = 10;
  while (app->frame() == FrameResult::Continue && count < 1000) {
    ++count;
    SDL_Delay(2);
  }
  CHECK(count == 39);
  const App::Status status = app->status();
  CHECK(status.frames == 40 && status.drawnFrames == 40);
  CHECK(status.steps > 0);
  CHECK(app->finish() == 0);
}

void testBackgroundAudioOpen() {
  // The opener by itself: the device arrives a little later, once.
  {
    pinball::AudioOpener opener;
    CHECK(!opener.busy());
    CHECK(opener.take() == nullptr);
    opener.start();
    opener.start();
    std::unique_ptr<pinball::AudioOutput> device;
    for (int i = 0; i < 400 && !device; ++i) {
      device = opener.take();
      if (!device) {
        SDL_Delay(5);
      }
    }
    CHECK(device != nullptr);
    CHECK(!opener.busy());
    CHECK(opener.take() == nullptr);
    if (device) {
      pinball::SoundMixer mixer;
      device->pump(mixer);
      device->suspend();
      device->pump(mixer);
      device->resume();
      device->pump(mixer);
    }
  }
  // Started and never taken: closed by the destructor, which waits for it.
  {
    pinball::AudioOpener opener;
    opener.start();
  }
  // With no audio at all the opener just has nothing to give.
  {
    setAudioDriver("no-such-driver");
    pinball::AudioOpener opener;
    opener.start();
    SDL_Delay(20);
    CHECK(opener.take() == nullptr);
    CHECK(!opener.busy());
    setAudioDriver("dummy");
  }

  // In the application: silent for the first frames, then the device.
  AppOptions options = playerOptions(pinball::screen::Idiom::Touch);
  options.backgroundAudioOpen = true;
  const std::unique_ptr<App> app = App::create(options);
  CHECK(app != nullptr);
  if (!app) {
    return;
  }
  CHECK(!app->status().audioOpen);
  CHECK(frames(*app, 2));
  CHECK(!app->status().audioOpen);
  for (int i = 0; i < 400 && !app->status().audioOpen; ++i) {
    CHECK(frames(*app, 1));
    SDL_Delay(5);
  }
  CHECK(app->status().audioOpen);
  CHECK(!app->status().audioSuspended);
  // Through the background and back it is still there: stopped while away.
  system(*app, SDL_EVENT_WILL_ENTER_BACKGROUND);
  CHECK(app->status().audioSuspended);
  system(*app, SDL_EVENT_DID_ENTER_BACKGROUND);
  CHECK(frames(*app, 2));
  CHECK(app->status().audioSuspended);
  system(*app, SDL_EVENT_DID_ENTER_FOREGROUND);
  CHECK(frames(*app, 2));
  CHECK(app->status().audioOpen && !app->status().audioSuspended);
  // "Did enter background" alone stops it too.
  system(*app, SDL_EVENT_DID_ENTER_BACKGROUND);
  CHECK(app->status().audioSuspended);
  system(*app, SDL_EVENT_DID_ENTER_FOREGROUND);
  CHECK(!app->status().audioSuspended);
}

void testAudioOpenedWhileLeavingStaysStopped() {
  // The device finishes opening after "will enter background" and before
  // the application is in the background: it must not start playing.
  AppOptions options = playerOptions(pinball::screen::Idiom::Touch);
  options.backgroundAudioOpen = true;
  const std::unique_ptr<App> app = App::create(options);
  CHECK(app != nullptr);
  if (!app) {
    return;
  }
  // Three frames shown: the open starts with the next one.
  CHECK(frames(*app, 3));
  CHECK(!app->status().audioOpen);
  system(*app, SDL_EVENT_WILL_ENTER_BACKGROUND);
  for (int i = 0; i < 400 && !app->status().audioOpen; ++i) {
    CHECK(frames(*app, 1));
    SDL_Delay(5);
  }
  App::Status status = app->status();
  CHECK(status.audioOpen && status.audioSuspended && !status.backgrounded);
  system(*app, SDL_EVENT_DID_ENTER_FOREGROUND);
  CHECK(frames(*app, 1));
  status = app->status();
  CHECK(status.audioOpen && !status.audioSuspended);
}

void testNoAudioRetriesOnReturn() {
  // No device at launch (as in a simulator with no audio): the game runs
  // silent, and tries again when it comes back to the foreground.
  setAudioDriver("no-such-driver");
  AppOptions options = playerOptions(pinball::screen::Idiom::Touch);
  options.backgroundAudioOpen = true;
  const std::unique_ptr<App> app = App::create(options);
  CHECK(app != nullptr);
  if (!app) {
    setAudioDriver("dummy");
    return;
  }
  CHECK(frames(*app, 30));
  CHECK(!app->status().audioOpen);
  CHECK(app->status().steps > 0);
  // Audio becomes possible. Nothing retries by itself...
  setAudioDriver("dummy");
  CHECK(frames(*app, 30));
  CHECK(!app->status().audioOpen);
  // ...until the application returns to the foreground; then, once the
  // waiting time between attempts has passed, it opens.
  system(*app, SDL_EVENT_WILL_ENTER_BACKGROUND);
  system(*app, SDL_EVENT_DID_ENTER_BACKGROUND);
  system(*app, SDL_EVENT_DID_ENTER_FOREGROUND);
  CHECK(frames(*app, 5));
  CHECK(!app->status().audioOpen);
  for (int i = 0; i < 700 && !app->status().audioOpen; ++i) {
    SDL_Delay(10);
    CHECK(frames(*app, 1));
  }
  CHECK(app->status().audioOpen);
}


// --- The title and the front screens ----------------------------------------

using pinball::FrontPage;
using pinball::SettingsRow;
using pinball::TitleItem;

// Runs frames until the title has built itself. False if it never does.
bool untilIntroDone(App& app) {
  for (int i = 0; i < 200 && !app.status().introDone; ++i) {
    if (!frames(app, 1)) {
      return false;
    }
  }
  return app.status().introDone;
}

void testTitleKeys() {
  const std::unique_ptr<App> app = App::create(titleOptions(pinball::screen::Idiom::Desktop));
  CHECK(app != nullptr);
  if (!app) {
    return;
  }
  CHECK(frames(*app, 3));
  App::Status status = app->status();
  // The title is up over attract mode: the attract game plays, the
  // player's does not.
  CHECK(status.frontOpen && status.front.page == FrontPage::Title);
  CHECK(!status.introDone);
  CHECK(status.front.titleFocus == TitleItem::Play);
  CHECK(status.steps == 0);
  CHECK(status.attractSteps > 0);
  // A key while it builds finishes it, and does nothing else.
  key(*app, SDLK_DOWN, SDL_SCANCODE_DOWN);
  status = app->status();
  CHECK(status.introDone && status.front.titleFocus == TitleItem::Play);
  // The menu by arrows and Enter; Escape goes back.
  key(*app, SDLK_DOWN, SDL_SCANCODE_DOWN);
  CHECK(app->status().front.titleFocus == TitleItem::Scores);
  key(*app, SDLK_RETURN, SDL_SCANCODE_RETURN);
  CHECK(app->status().front.page == FrontPage::Scores);
  CHECK(frames(*app, 2));
  key(*app, SDLK_ESCAPE, SDL_SCANCODE_ESCAPE);
  status = app->status();
  CHECK(status.front.page == FrontPage::Title && status.front.titleFocus == TitleItem::Scores);
  key(*app, SDLK_DOWN, SDL_SCANCODE_DOWN);
  key(*app, SDLK_RETURN, SDL_SCANCODE_RETURN);
  CHECK(app->status().front.page == FrontPage::HowTo);
  key(*app, SDLK_RIGHT, SDL_SCANCODE_RIGHT);
  CHECK(app->status().front.howToPage == 1);
  CHECK(frames(*app, 2));
  key(*app, SDLK_ESCAPE, SDL_SCANCODE_ESCAPE);
  // Settings: sound, volume, music, reset with its second press.
  key(*app, SDLK_DOWN, SDL_SCANCODE_DOWN);
  CHECK(app->status().front.titleFocus == TitleItem::Settings);
  key(*app, SDLK_RETURN, SDL_SCANCODE_RETURN);
  CHECK(app->status().front.page == FrontPage::Settings);
  key(*app, SDLK_RETURN, SDL_SCANCODE_RETURN);
  status = app->status();
  CHECK(!status.settings.sound && status.muted);
  key(*app, SDLK_RETURN, SDL_SCANCODE_RETURN);
  CHECK(app->status().settings.sound && !app->status().muted);
  key(*app, SDLK_DOWN, SDL_SCANCODE_DOWN);
  key(*app, SDLK_RIGHT, SDL_SCANCODE_RIGHT);
  key(*app, SDLK_RIGHT, SDL_SCANCODE_RIGHT);
  key(*app, SDLK_RIGHT, SDL_SCANCODE_RIGHT);
  CHECK(app->status().settings.volume == pinball::Settings::kMaxVolume);
  key(*app, SDLK_LEFT, SDL_SCANCODE_LEFT);
  CHECK(app->status().settings.volume == pinball::Settings::kMaxVolume - 1);
  key(*app, SDLK_DOWN, SDL_SCANCODE_DOWN);
  key(*app, SDLK_RETURN, SDL_SCANCODE_RETURN);
  CHECK(!app->status().settings.music && !app->status().musicOn);
  // No haptics on this machine: music, then reset.
  key(*app, SDLK_DOWN, SDL_SCANCODE_DOWN);
  CHECK(app->status().front.settingsFocus == SettingsRow::Reset);
  key(*app, SDLK_RETURN, SDL_SCANCODE_RETURN);
  CHECK(app->status().front.confirmReset);
  key(*app, SDLK_RETURN, SDL_SCANCODE_RETURN);
  CHECK(!app->status().front.confirmReset && app->status().scores.size() == 0);
  CHECK(frames(*app, 2));
  key(*app, SDLK_ESCAPE, SDL_SCANCODE_ESCAPE);
  // About opens over the title and closes back to it.
  key(*app, SDLK_DOWN, SDL_SCANCODE_DOWN);
  CHECK(app->status().front.titleFocus == TitleItem::About);
  key(*app, SDLK_RETURN, SDL_SCANCODE_RETURN);
  CHECK(app->status().aboutOpen && app->status().frontOpen);
  CHECK(frames(*app, 2));
  key(*app, SDLK_ESCAPE, SDL_SCANCODE_ESCAPE);
  CHECK(!app->status().aboutOpen && app->status().frontOpen);
  CHECK(app->status().steps == 0);

  // F2 plays at once, from anywhere on the title.
  key(*app, SDLK_F2, SDL_SCANCODE_F2);
  CHECK(!app->status().frontOpen && !app->status().guideOpen);
  CHECK(frames(*app, 5));
  status = app->status();
  CHECK(status.steps > 0 && !status.gameOver);
  // Escape in the pause asks, then leaves for the title.
  key(*app, SDLK_ESCAPE, SDL_SCANCODE_ESCAPE);
  CHECK(!app->status().confirmMainMenu && !app->status().frontOpen);
  key(*app, SDLK_F3, SDL_SCANCODE_F3);
  key(*app, SDLK_ESCAPE, SDL_SCANCODE_ESCAPE);
  CHECK(app->status().confirmMainMenu && app->status().paused);
  key(*app, SDLK_F3, SDL_SCANCODE_F3);
  CHECK(!app->status().confirmMainMenu && !app->status().paused);
  key(*app, SDLK_F3, SDL_SCANCODE_F3);
  key(*app, SDLK_ESCAPE, SDL_SCANCODE_ESCAPE);
  key(*app, SDLK_ESCAPE, SDL_SCANCODE_ESCAPE);
  status = app->status();
  CHECK(status.frontOpen && !status.paused && status.front.page == FrontPage::Title);
  CHECK(status.attractSteps == 0);
  const std::uint64_t stepsLeft = status.steps;
  CHECK(frames(*app, 10));
  CHECK(app->status().steps == stepsLeft);
  CHECK(app->status().attractSteps > 0);
  // Enter on PLAY: a new game.
  CHECK(untilIntroDone(*app));
  key(*app, SDLK_RETURN, SDL_SCANCODE_RETURN);
  CHECK(!app->status().frontOpen);
  CHECK(frames(*app, 3));
  CHECK(app->status().steps > stepsLeft);
  CHECK(app->finish() == 0);
}

void testTitleTouch() {
  const std::unique_ptr<App> app = App::create(titleOptions(pinball::screen::Idiom::Touch));
  CHECK(app != nullptr);
  if (!app) {
    return;
  }
  CHECK(frames(*app, 3));
  const pinball::screen::Layout layout = app->status().layout;
  const pinball::FrontConfig config{.guideShown = true};
  const pinball::screen::TitleLayout title = pinball::screen::titleLayout(layout, config);
  const auto item = [&title](TitleItem which) {
    return centreOf(title.items[static_cast<std::size_t>(which)]);
  };
  CHECK(app->status().frontOpen && !app->status().introDone);
  // A tap while it builds finishes it and presses nothing.
  tap(*app, item(TitleItem::Scores));
  App::Status status = app->status();
  CHECK(status.introDone && status.front.page == FrontPage::Title);
  // How to play, its pages, and the touch guide from its first page.
  tap(*app, item(TitleItem::HowTo));
  CHECK(app->status().front.page == FrontPage::HowTo);
  const pinball::screen::PageLayout first =
      pinball::screen::pageLayout(layout, FrontPage::HowTo, true);
  tap(*app, centreOf(first.next));
  CHECK(app->status().front.howToPage == 1);
  tap(*app, centreOf(first.previous));
  CHECK(app->status().front.howToPage == 0);
  // A finger that slides off a button before it lifts does nothing.
  finger(*app, SDL_EVENT_FINGER_DOWN, 7, centreOf(first.next));
  finger(*app, SDL_EVENT_FINGER_MOTION, 7, centreOf(first.back));
  finger(*app, SDL_EVENT_FINGER_UP, 7, centreOf(first.back));
  CHECK(app->status().front.howToPage == 0 && app->status().front.page == FrontPage::HowTo);
  tap(*app, centreOf(first.guide));
  CHECK(app->status().front.page == FrontPage::Guide);
  CHECK(frames(*app, 3));
  tap(*app, {10.0F, 10.0F});
  CHECK(app->status().front.page == FrontPage::HowTo);
  tap(*app, centreOf(first.back));
  CHECK(app->status().front.page == FrontPage::Title);
  // Settings by touch.
  tap(*app, item(TitleItem::Settings));
  const pinball::screen::SettingsLayout settings = pinball::screen::settingsLayout(layout, config);
  tap(*app, centreOf(settings.volumeDown));
  CHECK(app->status().settings.volume == 7);
  tap(*app, centreOf(settings.rows[static_cast<std::size_t>(SettingsRow::Music)]));
  CHECK(!app->status().settings.music);
  tap(*app, centreOf(settings.page.back));
  CHECK(app->status().front.page == FrontPage::Title);

  // PLAY: the first game opens on the touch guide, which holds the game
  // until a tap; then the game runs and the guide is not shown again.
  CHECK(!app->status().settings.guideSeen());
  tap(*app, item(TitleItem::Play));
  status = app->status();
  CHECK(!status.frontOpen && status.guideOpen);
  CHECK(frames(*app, 5));
  CHECK(app->status().steps == 0);
  // A flipper press on the guide only dismisses it.
  tap(*app, flipperPoint(layout, true));
  status = app->status();
  CHECK(!status.guideOpen && status.settings.guideSeen());
  CHECK(frames(*app, 5));
  CHECK(app->status().steps > 0);
  // MAIN MENU in the pause asks, then goes.
  tap(*app, centreOf(layout.pauseButton));
  CHECK(frames(*app, 2));
  CHECK(app->status().paused);
  const pinball::screen::MenuLayout menu = pinball::screen::menuLayout(layout);
  tap(*app, centreOf(menu.mainMenu));
  CHECK(app->status().confirmMainMenu && !app->status().frontOpen);
  tap(*app, centreOf(menu.sound));
  CHECK(!app->status().confirmMainMenu);
  tap(*app, centreOf(menu.mainMenu));
  tap(*app, centreOf(menu.mainMenu));
  status = app->status();
  CHECK(status.frontOpen && !status.paused);
  // Back to a game: no guide this time.
  CHECK(untilIntroDone(*app));
  tap(*app, item(TitleItem::Play));
  CHECK(!app->status().frontOpen && !app->status().guideOpen);
  // An interruption on the title leaves it as it is.
  CHECK(app->finish() == 0);
  const std::unique_ptr<App> again = App::create(titleOptions(pinball::screen::Idiom::Touch));
  CHECK(again != nullptr);
  if (again) {
    CHECK(frames(*again, 2));
    system(*again, SDL_EVENT_WILL_ENTER_BACKGROUND);
    system(*again, SDL_EVENT_DID_ENTER_FOREGROUND);
    status = again->status();
    CHECK(status.frontOpen && !status.paused && !status.interrupted);
  }
}

// The element of items whose label holds words, with that role; null if
// there is none.
const App::AccessItem* findItem(const std::vector<App::AccessItem>& items, std::string_view words,
                                pinball::ios::AccessRole role) {
  for (const App::AccessItem& item : items) {
    if (item.role == role && item.label.find(words) != std::string::npos) {
      return &item;
    }
  }
  return nullptr;
}

// Text with every run of spaces and line feeds made one space, and none at
// either end: the licences as they read, however they are wrapped.
std::string squeezed(std::string_view text) {
  std::string out;
  bool space = false;
  for (const char c : text) {
    if (c == ' ' || c == '\n') {
      space = !out.empty();
      continue;
    }
    if (space) {
      out += ' ';
      space = false;
    }
    out += c;
  }
  return out;
}

// VoiceOver on the About dialog: besides the tabs and CLOSE, every tab's
// text (the version, the credit, the privacy statement, the licences, page
// by page) and every button on it (PRIVACY POLICY, the licence arrows),
// each where it is drawn.
void testAboutAccessibility() {
  using Role = pinball::ios::AccessRole;
  using pinball::AboutPage;
  const std::unique_ptr<App> app = App::create(titleOptions(pinball::screen::Idiom::Touch));
  CHECK(app != nullptr);
  if (!app) {
    return;
  }
  CHECK(untilIntroDone(*app));
  const pinball::screen::Layout layout = app->status().layout;
  const pinball::FrontConfig config{.guideShown = true};
  const pinball::screen::TitleLayout title = pinball::screen::titleLayout(layout, config);
  tap(*app, centreOf(title.items[static_cast<std::size_t>(TitleItem::About)]));
  CHECK(frames(*app, 1));
  CHECK(app->status().aboutOpen && app->status().about.page == AboutPage::Scores);
  const pinball::screen::AboutLayout about = pinball::screen::aboutLayout(layout);
  // Where VoiceOver was sent: a new screen goes to its first element; a new
  // tab or licence page of the dialog to that page's first element after
  // the tabs, never back to the first tab. Each change moves it once.
  using Move = pinball::ios::AccessibilityFocus::Kind;
  unsigned moves = app->status().accessibilityMove.count;
  const auto movedTo = [&](Move kind, std::string_view words) {
    const App::AccessibilityMove move = app->status().accessibilityMove;
    CHECK(move.count == moves + 1);
    CHECK(move.kind == kind);
    CHECK(move.label.find(words) != std::string::npos);
    moves = move.count;
  };
  {
    const App::AccessibilityMove move = app->status().accessibilityMove;
    CHECK(move.kind == Move::Screen && move.label == "SCORES");
  }

  // What every tab has: its controls first, each a button with a code of
  // its own, and everything else read only, in the dialog and on no
  // control.
  const auto common = [&](const std::vector<App::AccessItem>& items) {
    CHECK(items.size() > 5);
    if (items.size() <= 5) {
      return;
    }
    const char* const tabs[] = {"SCORES", "ABOUT", "LICENCES"};
    const auto shown = static_cast<std::size_t>(app->status().about.page);
    for (std::size_t i = 0; i < 3; ++i) {
      CHECK(items[i].label == tabs[i] && items[i].role == Role::Button && items[i].code != 0);
      // The tab that is up, and it alone, is selected.
      CHECK(items[i].selected == (i == shown));
    }
    for (std::size_t i = 3; i < items.size(); ++i) {
      CHECK(!items[i].selected);
    }
    CHECK(items.back().label == "CLOSE" && items.back().role == Role::Button);
    const std::vector<Rect> controls{about.tabs[0], about.tabs[1], about.tabs[2], about.close};
    for (const App::AccessItem& item : items) {
      CHECK(!item.label.empty());
      const Rect& r = item.frame;
      CHECK(r.w > 0.0F && r.h > 0.0F);
      CHECK(r.x >= about.box.x - 0.01F && r.y >= about.box.y - 0.01F &&
            r.x + r.w <= about.box.x + about.box.w + 0.01F &&
            r.y + r.h <= about.box.y + about.box.h + 0.01F);
      if (item.role == Role::Button) {
        CHECK(item.code != 0);
        continue;
      }
      CHECK(item.code == 0);
      for (const Rect& c : controls) {
        CHECK(!(r.x < c.x + c.w && c.x < r.x + r.w && r.y < c.y + c.h && c.y < r.y + r.h));
      }
    }
  };

  // SCORES: the title and version, the table, the credit.
  std::vector<App::AccessItem> items = app->accessibilityItems();
  common(items);
  const std::string version = std::string("VERSION ") + pinball::kGameVersion;
  CHECK(findItem(items, version, Role::Header) != nullptr);
  CHECK(findItem(items, "HIGH SCORES", Role::Header) != nullptr);
  CHECK(findItem(items, "NO GAMES FINISHED YET", Role::Text) != nullptr);
  CHECK(findItem(items, "INTERNET SPACEJUNK\nRYAN MERCK", Role::Text) != nullptr);
  CHECK(findItem(items, "PRIVACY POLICY", Role::Button) == nullptr);
  CHECK(findItem(items, "LICENCE PAGE", Role::Button) == nullptr);

  // ABOUT: the version, the build, the privacy statement and the button to
  // the policy, where the button is drawn, and the address to write to.
  tap(*app, centreOf(about.tabs[1]));
  CHECK(frames(*app, 1));
  CHECK(app->status().about.page == AboutPage::About);
  movedTo(Move::Page, version);
  CHECK(frames(*app, 3));
  CHECK(app->status().accessibilityMove.count == moves);
  items = app->accessibilityItems();
  common(items);
  CHECK(findItem(items, version, Role::Header) != nullptr);
  CHECK(findItem(items, std::string("BUILD ") + pinball::kBuildNumber, Role::Text) != nullptr);
  CHECK(findItem(items, "HANGAR@INTERNETSPACEJUNK.COM", Role::Text) != nullptr);
  for (const App::AccessItem& item : items) {
    CHECK(item.label.find("SUPPORT") == std::string::npos);
  }
  CHECK(findItem(items, "YOUR PRIVACY", Role::Header) != nullptr);
  CHECK(findItem(items, "THIS GAME COLLECTS NOTHING AND SENDS NOTHING", Role::Text) != nullptr);
  const App::AccessItem* const policy = findItem(items, "PRIVACY POLICY", Role::Button);
  CHECK((policy != nullptr) ==
        pinball::privacyButtonShown(layout, {AboutPage::About, 0}));
  CHECK(std::string_view(pinball::kPrivacyUrl).empty() || policy != nullptr);
  if (policy != nullptr) {
    CHECK(policy->enabled);
    CHECK(policy->frame.x == about.privacyLink.x && policy->frame.y == about.privacyLink.y &&
          policy->frame.w == about.privacyLink.w && policy->frame.h == about.privacyLink.h);
  }

  // LICENCES: page by page, its number, its text and the two arrows, the
  // one that leads nowhere not enabled. Every word of the notices is read
  // once, in order.
  tap(*app, centreOf(about.tabs[2]));
  CHECK(frames(*app, 1));
  CHECK(app->status().about.page == AboutPage::Licences);
  movedTo(Move::Page, "LICENCES. PAGE 1 OF");
  const std::size_t pages = pinball::licencePageCount(layout);
  std::string read;
  for (std::size_t page = 0; page < pages; ++page) {
    CHECK(app->status().about.licencePage == page);
    items = app->accessibilityItems();
    common(items);
    const std::string count = "LICENCES. PAGE " + std::to_string(page + 1) + " OF " +
                              std::to_string(pages);
    CHECK(findItem(items, count, Role::Header) != nullptr);
    std::size_t texts = 0;
    for (const App::AccessItem& item : items) {
      if (item.role == Role::Text) {
        ++texts;
        read += item.label;
        read += ' ';
      }
    }
    CHECK(texts == 1);
    const App::AccessItem* const previous = findItem(items, "PREVIOUS LICENCE PAGE", Role::Button);
    const App::AccessItem* const next = findItem(items, "NEXT LICENCE PAGE", Role::Button);
    CHECK((previous != nullptr) == (pages > 1) && (next != nullptr) == (pages > 1));
    if (previous == nullptr || next == nullptr) {
      break;
    }
    CHECK(previous->enabled == (page > 0));
    CHECK(next->enabled == (page + 1 < pages));
    CHECK(previous->frame.x == about.previous.x && next->frame.x == about.next.x);
    CHECK(previous->code != next->code);
    tap(*app, centreOf(about.next));
    CHECK(frames(*app, 1));
    if (page + 1 < pages) {
      movedTo(Move::Page, "LICENCES. PAGE " + std::to_string(page + 2) + " OF");
    } else {
      // NEXT on the last page changes nothing, and moves nothing.
      CHECK(app->status().accessibilityMove.count == moves);
    }
  }
  CHECK(squeezed(read) == squeezed(pinball::licenceText()));
  // On the last page NEXT stays put, and PREVIOUS goes back.
  CHECK(app->status().about.licencePage == pages - 1);
  if (pages > 1) {
    tap(*app, centreOf(about.previous));
    CHECK(app->status().about.licencePage == pages - 2);
    CHECK(frames(*app, 1));
    movedTo(Move::Page, "LICENCES. PAGE " + std::to_string(pages - 1) + " OF");
  }
  // Back to SCORES by its tab: its own page, not the first tab.
  tap(*app, centreOf(about.tabs[0]));
  CHECK(frames(*app, 1));
  movedTo(Move::Page, version);
  // Closed: the title's own elements again.
  tap(*app, centreOf(about.close));
  CHECK(frames(*app, 1));
  CHECK(!app->status().aboutOpen);
  movedTo(Move::Screen, pinball::kGameTitle);
  items = app->accessibilityItems();
  CHECK(findItem(items, "CLOSE", Role::Button) == nullptr);
  CHECK(findItem(items, "PLAY", Role::Button) != nullptr);
  // A desktop has none.
  const std::unique_ptr<App> desk = App::create(titleOptions(pinball::screen::Idiom::Desktop));
  CHECK(desk != nullptr && desk->accessibilityItems().empty());
}

// HOW TO PLAY's touch guide shows the controls over a new game: not the
// game left by MAIN MENU, nor attract mode's.
void testGuideFromHowToShowsANewGame() {
  AppOptions options = titleOptions(pinball::screen::Idiom::Touch);
  options.attractStepsPerFrame = 200;
  const std::unique_ptr<App> app = App::create(options);
  CHECK(app != nullptr);
  if (!app) {
    return;
  }
  using Centre = pinball::TouchControls::View::Centre;
  CHECK(untilIntroDone(*app));
  const pinball::screen::Layout layout = app->status().layout;
  const pinball::FrontConfig config{.guideShown = true};
  const pinball::screen::TitleLayout title = pinball::screen::titleLayout(layout, config);
  const auto item = [&title](TitleItem which) {
    return centreOf(title.items[static_cast<std::size_t>(which)]);
  };
  // A game, its ball launched and played a while, then left by MAIN MENU.
  tap(*app, item(TitleItem::Play));
  tap(*app, flipperPoint(layout, true));
  CHECK(!app->status().guideOpen);
  CHECK(frames(*app, 5));
  CHECK(app->status().touch.centreRole == Centre::Launch);
  finger(*app, SDL_EVENT_FINGER_DOWN, 9, centreOf(layout.centreButton));
  CHECK(frames(*app, 30));
  finger(*app, SDL_EVENT_FINGER_UP, 9, centreOf(layout.centreButton));
  CHECK(frames(*app, 120));
  CHECK(app->status().steps > 0);
  tap(*app, centreOf(layout.pauseButton));
  CHECK(frames(*app, 2));
  const pinball::screen::MenuLayout menu = pinball::screen::menuLayout(layout);
  tap(*app, centreOf(menu.mainMenu));
  tap(*app, centreOf(menu.mainMenu));
  CHECK(app->status().frontOpen);
  CHECK(untilIntroDone(*app));
  // Attract mode plays behind the title and HOW TO PLAY.
  tap(*app, item(TitleItem::HowTo));
  CHECK(frames(*app, 20));
  CHECK(app->status().attractSteps > 0);
  const pinball::screen::PageLayout first =
      pinball::screen::pageLayout(layout, FrontPage::HowTo, true);
  tap(*app, centreOf(first.guide));
  CHECK(app->status().front.page == FrontPage::Guide);
  CHECK(frames(*app, 3));
  // What the frame drew: the guide's own game, new, with LAUNCH.
  using Source = App::TableSource;
  App::Status status = app->status();
  CHECK(status.guideTable.source == Source::Guide);
  CHECK(status.guideTable.score == 0 && status.guideTable.steps == 0);
  CHECK(status.guideTable.centre == Centre::Launch);
  // Again after going back: a new game each time, attract mode untouched.
  tap(*app, {10.0F, 10.0F});
  CHECK(app->status().front.page == FrontPage::HowTo);
  CHECK(frames(*app, 20));
  CHECK(app->status().guideTable.source == Source::None);
  tap(*app, centreOf(first.guide));
  CHECK(frames(*app, 2));
  status = app->status();
  CHECK(status.guideTable.source == Source::Guide);
  CHECK(status.guideTable.score == 0 && status.guideTable.steps == 0);
  // Off the guide, nothing is drawn behind it.
  tap(*app, {10.0F, 10.0F});
  CHECK(frames(*app, 2));
  CHECK(app->status().guideTable.source == Source::None);
  CHECK(app->finish() == 0);
}

// A finished game goes back to the title: not while the initials prompt is
// up, not for a key in the first moment, and by itself after a while.
void testGameOverReturnsToTitle() {
  const std::unique_ptr<App> app = App::create(titleOptions(pinball::screen::Idiom::Desktop));
  CHECK(app != nullptr);
  if (!app) {
    return;
  }
  CHECK(frames(*app, 2));
  key(*app, SDLK_F2, SDL_SCANCODE_F2);
  CHECK(!app->status().frontOpen);
  CHECK(playToGameOver(
      *app, [&app] { key(*app, SDLK_SPACE, SDL_SCANCODE_SPACE); }, [] {}));
  // An empty table: the score makes it, so the prompt is up and the game
  // stays until it is answered.
  CHECK(app->status().entryOpen);
  CHECK(frames(*app, 5));
  CHECK(!app->status().frontOpen);
  advanceClock(750);
  key(*app, SDLK_ESCAPE, SDL_SCANCODE_ESCAPE);
  CHECK(!app->status().entryOpen && app->status().gameOver);
  // A key at once (a finger still on a flipper) does nothing.
  CHECK(frames(*app, 1));
  key(*app, SDLK_Z, SDL_SCANCODE_Z);
  CHECK(!app->status().frontOpen);
  // Eight seconds later the title is back, with attract mode.
  const int frameLimit = static_cast<int>(App::kGameOverIdleSeconds / kFastFrame) + 4;
  for (int i = 0; i < frameLimit && !app->status().frontOpen; ++i) {
    CHECK(frames(*app, 1));
  }
  App::Status status = app->status();
  CHECK(status.frontOpen && status.front.page == FrontPage::Title);
  CHECK(status.scores.size() == 1);
  CHECK(frames(*app, 3));
  CHECK(app->status().attractSteps > 0);
}

// Attract mode plays games of its own to the end, and none of it is the
// player's: no initials prompt, no score in the table, no score file, no
// settings file written by watching. A setting changed is written and read
// back by the next run; a game left in progress is offered as CONTINUE and
// resumed paused; one left by MAIN MENU is not kept.
void testAttractKeepsNoScore() {
  const ScratchDir scratch("pinball-app-attract");
  CHECK(scratch.usable());
  if (!scratch.usable()) {
    return;
  }
  const std::string scores = scratch.file("highscores.txt");
  const std::string settings = scratch.file("settings.txt");
  const auto options = [&scratch](int attractSteps = 0) {
    AppOptions o = titleOptions(pinball::screen::Idiom::Desktop);
    o.keepScores = true;
    o.dataDirectory = scratch.directory();
    if (attractSteps > 0) {
      o.attractStepsPerFrame = attractSteps;
    }
    return o;
  };
  {
    const std::unique_ptr<App> app = App::create(options(App::kMaxAttractStepsPerFrame));
    CHECK(app != nullptr);
    if (!app) {
      return;
    }
    bool sawEntry = false;
    for (int i = 0; i < 400 && app->status().attractGames < 2; ++i) {
      CHECK(frames(*app, 1));
      sawEntry = sawEntry || app->status().entryOpen;
    }
    const App::Status status = app->status();
    // Two attract games have ended (and a third begun).
    CHECK(status.attractGames >= 2);
    CHECK(!sawEntry && status.frontOpen && status.steps == 0);
    CHECK(status.scores.size() == 0 && status.settings.gamesFinished == 0);
    CHECK(app->finish() == 0);
    CHECK(!SDL_GetPathInfo(scores.c_str(), nullptr));
    CHECK(!SDL_GetPathInfo(settings.c_str(), nullptr));
    // A setting changed is kept.
    key(*app, SDLK_N, SDL_SCANCODE_N);
    CHECK(SDL_GetPathInfo(settings.c_str(), nullptr));
  }
  {
    const std::unique_ptr<App> app = App::create(options());
    CHECK(app != nullptr);
    if (app) {
      CHECK(!app->status().settings.music && !app->status().musicOn);
    }
  }
  // A run that keeps no scores does not read the settings either.
  {
    AppOptions o = options();
    o.keepScores = false;
    const std::unique_ptr<App> app = App::create(o);
    CHECK(app != nullptr);
    if (app) {
      CHECK(app->status().settings.music);
    }
  }
  // CONTINUE.
  {
    const std::unique_ptr<App> app = App::create(options());
    CHECK(app != nullptr);
    if (app) {
      CHECK(frames(*app, 2));
      CHECK(app->status().front.titleFocus == TitleItem::Play);
      key(*app, SDLK_F2, SDL_SCANCODE_F2);
      // A ball into play: only then is it a game in progress, to be kept.
      for (int i = 0; i < 12; ++i) {
        key(*app, SDLK_SPACE, SDL_SCANCODE_SPACE);
        CHECK(frames(*app, 1));
      }
      CHECK(frames(*app, 30));
      CHECK(app->status().steps > 0 && !app->status().gameOver);
      CHECK(app->finish() == 0);
    }
  }
  std::uint64_t leftAt = 0;
  {
    const std::unique_ptr<App> app = App::create(options());
    CHECK(app != nullptr);
    if (app) {
      CHECK(frames(*app, 2));
      CHECK(app->status().front.titleFocus == TitleItem::Continue);
      CHECK(untilIntroDone(*app));
      key(*app, SDLK_RETURN, SDL_SCANCODE_RETURN);
      const App::Status status = app->status();
      CHECK(!status.frontOpen && status.paused && !status.gameOver);
      CHECK(status.steps > 0);
      leftAt = status.steps;
      // Leave it by the main menu: then it is not kept.
      key(*app, SDLK_ESCAPE, SDL_SCANCODE_ESCAPE);
      key(*app, SDLK_ESCAPE, SDL_SCANCODE_ESCAPE);
      CHECK(app->status().frontOpen);
      CHECK(app->finish() == 0);
    }
  }
  CHECK(leftAt > 0);
  {
    const std::unique_ptr<App> app = App::create(options());
    CHECK(app != nullptr);
    if (app) {
      CHECK(frames(*app, 2));
      CHECK(app->status().front.titleFocus == TitleItem::Play);
    }
  }
}

// Plays one game to its end from the title and answers the initials
// prompt, leaving the finished game standing. False if it would not end.
bool playOneGame(App& app) {
  key(app, SDLK_F2, SDL_SCANCODE_F2);
  const bool ended =
      playToGameOver(app, [&app] { key(app, SDLK_SPACE, SDL_SCANCODE_SPACE); }, [] {});
  CHECK(ended);
  if (!ended) {
    return false;
  }
  if (app.status().entryOpen) {
    advanceClock(750);
    key(app, SDLK_ESCAPE, SDL_SCANCODE_ESCAPE);
  }
  CHECK(!app.status().entryOpen);
  CHECK(app.status().gameOver);
  return !app.status().entryOpen && app.status().gameOver;
}

// Until the title is back after a finished game. False if it never is.
bool untilTitle(App& app) {
  const int limit = static_cast<int>(App::kGameOverIdleSeconds / kFastFrame) + 4;
  for (int i = 0; i < limit && !app.status().frontOpen; ++i) {
    if (!frames(app, 1)) {
      return false;
    }
  }
  return app.status().frontOpen;
}

// The store review is asked for from the title, after a game of this run
// has ended and the fifth game in all is finished, once for a version: a
// second return to the title does not ask again, and the next run knows.
void testReviewAsksOnce() {
  const ScratchDir scratch("pinball-app-review");
  CHECK(scratch.usable());
  if (!scratch.usable()) {
    return;
  }
  {
    SDL_IOStream* const file = SDL_IOFromFile(scratch.file("settings.txt").c_str(), "wb");
    CHECK(file != nullptr);
    if (file == nullptr) {
      return;
    }
    const std::string text = "PINBALL-SETTINGS 1\ngames 4\n";
    CHECK(SDL_WriteIO(file, text.data(), text.size()) == text.size());
    CHECK(SDL_CloseIO(file));
  }
  AppOptions options = titleOptions(pinball::screen::Idiom::Desktop);
  options.keepScores = true;
  options.dataDirectory = scratch.directory();
  {
    const std::unique_ptr<App> app = App::create(options);
    CHECK(app != nullptr);
    if (!app) {
      return;
    }
    CHECK(frames(*app, 2));
    // Four games before: not at launch, never mid-game.
    CHECK(app->status().settings.gamesFinished == 4);
    CHECK(app->status().reviewRequests == 0);
    CHECK(playOneGame(*app));
    CHECK(app->status().settings.gamesFinished == 5);
    CHECK(app->status().reviewRequests == 0);
    CHECK(untilTitle(*app));
    CHECK(app->status().reviewRequests == 1);
    CHECK(app->status().settings.reviewAskedVersion == pinball::kGameVersion);
    // Another game and back to the title: not again.
    CHECK(untilIntroDone(*app));
    CHECK(playOneGame(*app));
    CHECK(untilTitle(*app));
    CHECK(app->status().settings.gamesFinished == 6);
    CHECK(app->status().reviewRequests == 1);
    CHECK(app->finish() == 0);
  }
  {
    const std::unique_ptr<App> app = App::create(options);
    CHECK(app != nullptr);
    if (app) {
      CHECK(app->status().settings.reviewAskedVersion == pinball::kGameVersion);
      CHECK(app->status().settings.gamesFinished == 6);
    }
  }
}

// On a touch screen a finished game goes back to the title on a tap, but
// not on one in the first moment after the game ends.
void testTouchGameOverGuard() {
  const std::unique_ptr<App> app = App::create(titleOptions(pinball::screen::Idiom::Touch));
  CHECK(app != nullptr);
  if (!app) {
    return;
  }
  CHECK(frames(*app, 3));
  const pinball::screen::Layout layout = app->status().layout;
  CHECK(untilIntroDone(*app));
  const pinball::screen::TitleLayout title =
      pinball::screen::titleLayout(layout, pinball::FrontConfig{.guideShown = true});
  tap(*app, centreOf(title.items[static_cast<std::size_t>(TitleItem::Play)]));
  // The first game's guide.
  CHECK(app->status().guideOpen);
  tap(*app, flipperPoint(layout, true));
  CHECK(!app->status().guideOpen && !app->status().frontOpen);
  const Point centre = centreOf(layout.centreButton);
  CHECK(playToGameOver(
      *app, [&app, centre] { finger(*app, SDL_EVENT_FINGER_DOWN, 9, centre); },
      [&app, centre] { finger(*app, SDL_EVENT_FINGER_UP, 9, centre); }));
  if (app->status().entryOpen) {
    advanceClock(750);
    tap(*app, centreOf(pinball::screen::initialsLayout(layout).ok));
  }
  CHECK(!app->status().entryOpen && app->status().gameOver);
  // At once: a thumb still coming down is not a request.
  CHECK(frames(*app, 1));
  tap(*app, flipperPoint(layout, false));
  CHECK(!app->status().frontOpen);
  // After the guard, a tap anywhere.
  CHECK(frames(*app, static_cast<int>(App::kGameOverGuardSeconds / kFastFrame) + 2));
  CHECK(!app->status().frontOpen);
  tap(*app, flipperPoint(layout, false));
  CHECK(app->status().frontOpen);
}

// With Reduce Motion the title is built at once and attract mode stands
// still: the first key already chooses.
void testTitleReduceMotion() {
  AppOptions options = titleOptions(pinball::screen::Idiom::Desktop);
  options.reduceMotion = true;
  const std::unique_ptr<App> app = App::create(options);
  CHECK(app != nullptr);
  if (!app) {
    return;
  }
  CHECK(frames(*app, 5));
  App::Status status = app->status();
  CHECK(status.frontOpen && status.introDone);
  CHECK(status.attractSteps == 0);
  key(*app, SDLK_DOWN, SDL_SCANCODE_DOWN);
  CHECK(app->status().front.titleFocus == TitleItem::Scores);
  // And the same run without it: the intro plays and attract mode moves.
  options.reduceMotion = false;
  const std::unique_ptr<App> moving = App::create(options);
  CHECK(moving != nullptr);
  if (moving) {
    CHECK(frames(*moving, 3));
    CHECK(!moving->status().introDone && moving->status().attractSteps > 0);
  }
}

// The haptics through a stand-in for the device (AppOptions::hapticHook):
// a flipper, the table's hits and a drain each reach it, as the frame's
// sounds say; TEST HAPTICS plays every kind, in order; the HAPTICS
// setting stops both; and a device without haptics gets
// none and shows neither row.
void testHapticsReachTheDevice() {
  using pinball::Haptic;
  std::vector<Haptic> played;
  const auto count = [&played](Haptic kind) {
    return std::count(played.begin(), played.end(), kind);
  };
  {
    AppOptions options = playerOptions(pinball::screen::Idiom::Desktop);
    options.haptics = true;
    options.hapticHook = [&played](Haptic kind) { played.push_back(kind); };
    const std::unique_ptr<App> app = App::create(options);
    CHECK(app != nullptr);
    if (!app) {
      return;
    }
    CHECK(frames(*app, 5));
    // A flipper: one each press, the rate limit past between them (on the
    // test's clock, which frames alone do not move).
    for (int i = 0; i < 3; ++i) {
      advanceClock(pinball::HapticGate::kFlipperMs);
      key(*app, SDLK_Z, SDL_SCANCODE_Z);
      CHECK(frames(*app, 3));
    }
    // Held to the same instant, a press is limited.
    key(*app, SDLK_Z, SDL_SCANCODE_Z);
    CHECK(frames(*app, 3));
    CHECK(count(Haptic::Flipper) == 3);
    CHECK(app->status().hapticsPlayed == played.size());
    // Balls played out with the plunger, flippers idle: each drain is felt.
    // (Whether a plunged ball touches a bumper or a slingshot on the way
    // down is the table's business; which sounds make a hit is tested in
    // FrontTest, testHapticGate.)
    CHECK(playToGameOver(*app, [&app] { key(*app, SDLK_SPACE, SDL_SCANCODE_SPACE); },
                         [] { advanceClock(pinball::HapticGate::kDrainMs); }));
    CHECK(count(Haptic::Drain) > 0);
    CHECK(app->status().hapticsPlayed == played.size());
    CHECK(app->finish() == 0);
  }

  // From the title: the setting, and the test button.
  played.clear();
  {
    AppOptions options = titleOptions(pinball::screen::Idiom::Touch);
    options.haptics = true;
    options.hapticHook = [&played](Haptic kind) { played.push_back(kind); };
    const std::unique_ptr<App> app = App::create(options);
    CHECK(app != nullptr);
    if (!app) {
      return;
    }
    CHECK(untilIntroDone(*app));
    const pinball::screen::Layout layout = app->status().layout;
    const pinball::FrontConfig config{.hapticsShown = true, .guideShown = true};
    const pinball::screen::TitleLayout title = pinball::screen::titleLayout(layout, config);
    tap(*app, centreOf(title.items[static_cast<std::size_t>(TitleItem::Settings)]));
    CHECK(app->status().front.page == FrontPage::Settings);
    const pinball::screen::SettingsLayout settings = pinball::screen::settingsLayout(layout, config);
    const auto row = [&settings](SettingsRow which) {
      return centreOf(settings.rows[static_cast<std::size_t>(which)]);
    };
    // Attract mode's game behind the title plays no haptics.
    CHECK(frames(*app, 60));
    CHECK(played.empty());
    // The test with HAPTICS on: every kind, lightest first, each kGapMs
    // after the last.
    CHECK(app->status().settings.haptics);
    tap(*app, row(SettingsRow::TestHaptics));
    constexpr std::uint64_t kGap = pinball::HapticTest::kGapMs;
    CHECK(frames(*app, 1));
    CHECK(played.size() == 1 && played.front() == Haptic::Flipper);
    // Nothing more until the gap has passed, however many frames.
    CHECK(frames(*app, 30));
    CHECK(played.size() == 1);
    for (std::size_t i = 2; i <= 4; ++i) {
      advanceClock(kGap - 1);
      CHECK(frames(*app, 2));
      CHECK(played.size() == i - 1);
      advanceClock(1);
      CHECK(frames(*app, 1));
      CHECK(played.size() == i);
    }
    CHECK(played == std::vector<Haptic>(pinball::HapticTest::kOrder.begin(),
                                        pinball::HapticTest::kOrder.end()));
    advanceClock(2 * kGap);
    CHECK(frames(*app, 2));
    CHECK(played.size() == 4);
    // Switched off part way through a test: the rest is dropped.
    played.clear();
    tap(*app, row(SettingsRow::TestHaptics));
    CHECK(frames(*app, 1));
    CHECK(played.size() == 1);
    tap(*app, row(SettingsRow::Haptics));
    CHECK(!app->status().settings.haptics);
    advanceClock(6 * kGap);
    CHECK(frames(*app, 2));
    CHECK(played.size() == 1);
    // HAPTICS: OFF holds for the test too.
    played.clear();
    tap(*app, row(SettingsRow::TestHaptics));
    advanceClock(6 * kGap);
    CHECK(frames(*app, 2));
    CHECK(played.empty());
    // With the setting off, a game plays none.
    tap(*app, centreOf(settings.page.back));
    CHECK(app->status().front.page == FrontPage::Title);
    played.clear();
    tap(*app, centreOf(title.items[static_cast<std::size_t>(TitleItem::Play)]));
    // (The first touch may only put away the touch guide.)
    for (int i = 0; i < 4; ++i) {
      advanceClock(pinball::HapticGate::kFlipperMs);
      tap(*app, flipperPoint(layout, true));
      CHECK(frames(*app, 3));
    }
    CHECK(app->status().steps > 0);
    CHECK(played.empty());
    CHECK(app->finish() == 0);
  }

  // No haptics on the device: none played, neither row on the page.
  played.clear();
  {
    AppOptions options = titleOptions(pinball::screen::Idiom::Touch);
    options.haptics = false;
    options.hapticHook = [&played](Haptic kind) { played.push_back(kind); };
    const std::unique_ptr<App> app = App::create(options);
    CHECK(app != nullptr);
    if (!app) {
      return;
    }
    CHECK(untilIntroDone(*app));
    const pinball::screen::Layout layout = app->status().layout;
    const pinball::FrontConfig config{.guideShown = true};
    const pinball::screen::TitleLayout title = pinball::screen::titleLayout(layout, config);
    tap(*app, centreOf(title.items[static_cast<std::size_t>(TitleItem::Play)]));
    for (int i = 0; i < 4; ++i) {
      tap(*app, flipperPoint(layout, true));
      CHECK(frames(*app, 3));
    }
    CHECK(played.empty() && app->status().hapticsPlayed == 0);
    CHECK(app->finish() == 0);
  }
}

// Runs the desktop loop itself for ms of real time, then quits it as closing
// the window would, and says how many frames it drew.
std::uint32_t framesDrawnByRun(App& app, Uint32 ms) {
  const std::uint32_t before = app.status().drawnFrames;
  const SDL_TimerID timer = SDL_AddTimer(
      ms,
      [](void*, SDL_TimerID, Uint32) -> Uint32 {
        SDL_Event quit{};
        quit.type = SDL_EVENT_QUIT;
        SDL_PushEvent(&quit);
        return 0;
      },
      nullptr);
  CHECK(timer != 0);
  if (timer == 0) {
    return 0;
  }
  CHECK(app.run() == 0);
  return app.status().drawnFrames - before;
}

// Frames drawn in ms of real time when nothing naps: what this machine and
// build can draw of the screen the application is on.
std::uint32_t framesDrawnWithoutNaps(App& app, Uint32 ms) {
  const std::uint32_t before = app.status().drawnFrames;
  const Uint64 until = SDL_GetTicks() + ms;
  while (SDL_GetTicks() < until) {
    CHECK(app.frame() == FrameResult::Continue);
  }
  return app.status().drawnFrames - before;
}

// The desktop loop naps while nothing moves. The title is not such a time:
// attract mode and the dot display move on it. No audio device here, so no
// sound is what keeps the loop awake.
void testLoopRate() {
  // A nap is 100 ms, so a napping loop draws at most 10 frames a second.
  constexpr Uint32 kRunMs = 2000;
  constexpr std::uint32_t kBetween = 40;
  setAudioDriver("no-such-driver");
  {
    const std::unique_ptr<App> app = App::create(titleOptions(pinball::screen::Idiom::Desktop));
    CHECK(app != nullptr);
    if (app) {
      // A sanitizer build may not draw 20 frames a second at all, so the
      // bar comes down to most of what it can draw.
      const std::uint32_t able = framesDrawnWithoutNaps(*app, kRunMs);
      CHECK(framesDrawnByRun(*app, kRunMs) > std::min(kBetween, able * 3 / 4));
    }
  }
  {  // A paused game is a still picture, and the loop still rests on it.
    const std::unique_ptr<App> app = App::create(playerOptions(pinball::screen::Idiom::Desktop));
    CHECK(app != nullptr);
    if (app) {
      key(*app, SDLK_P, SDL_SCANCODE_P);
      CHECK(app->status().paused);
      CHECK(framesDrawnByRun(*app, kRunMs) < kBetween);
    }
  }
  setAudioDriver("dummy");
}

// Runs frames until the app says so, however long the loading threads take.
template <typename Ready>
bool framesUntil(App& app, Ready ready) {
  const Uint64 until = SDL_GetTicks() + 60'000;
  while (!ready(app.status())) {
    if (app.frame() != FrameResult::Continue || SDL_GetTicks() > until) {
      return false;
    }
    SDL_Delay(5);  // The loading threads' turn.
  }
  return true;
}
bool takingPresses(const App::Status& status) { return status.menusTakingPresses; }
bool tablePlaying(const App::Status& status) { return status.tablePlaying; }

// As the game is built: the designed main page, Flight Academy started from
// it, and the designed pause over that table.
void testDesignedFront() {
  AppOptions options = titleOptions(pinball::screen::Idiom::Desktop);
  options.startOnTables = true;
  const std::unique_ptr<App> app = App::create(options);
  CHECK(app != nullptr);
  if (!app) {
    return;
  }
  // The menus' pictures are read on a thread of their own, and keys wait for
  // them: this early press does nothing.
  key(*app, SDLK_RETURN, SDL_SCANCODE_RETURN);
  key(*app, SDLK_RETURN, SDL_SCANCODE_RETURN);
  CHECK(app->status().frontOpen);
  CHECK(framesUntil(*app, takingPresses));
  CHECK(app->status().steps == 0);
  // Return on the main page is PLAY: Flight Academy begins.
  key(*app, SDLK_RETURN, SDL_SCANCODE_RETURN);
  CHECK(frames(*app, 30));
  CHECK(!app->status().frontOpen && app->status().steps > 0);
  key(*app, SDLK_F3, SDL_SCANCODE_F3);
  CHECK(app->status().paused);
  CHECK(frames(*app, 30));
  // Escape on the designed pause goes back to the game. (The classic one
  // would have asked about the main menu and stayed.)
  key(*app, SDLK_ESCAPE, SDL_SCANCODE_ESCAPE);
  CHECK(frames(*app, 3));
  CHECK(!app->status().paused);
}

// The build without Flight Academy: the tables from files only, and the
// classic table's saved game and scores left on the disk as they were.
void testWithoutFlightAcademy() {
  const ScratchDir scratch("pinball-app-no-flight");
  CHECK(scratch.usable());
  if (!scratch.usable()) {
    return;
  }
  const auto read = [](const std::string& file) {
    std::ifstream in(file, std::ios::binary);
    return std::string{std::istreambuf_iterator<char>(in), std::istreambuf_iterator<char>()};
  };
  const std::string game = scratch.file("savedgame.bin");
  const std::string scores = scratch.file("highscores.txt");
  const std::string kept = "not a game this build could read";
  std::ofstream(game, std::ios::binary) << kept;
  std::ofstream(scores, std::ios::binary) << kept;
  AppOptions options = titleOptions(pinball::screen::Idiom::Desktop);
  options.flightAcademy = false;
  options.keepScores = true;
  options.dataDirectory = scratch.directory();
  {
    const std::unique_ptr<App> app = App::create(options);
    CHECK(app != nullptr);
    if (!app) {
      return;
    }
    CHECK(framesUntil(*app, takingPresses));
    // F2 and Return start the one table there is, never the classic one.
    key(*app, SDLK_F2, SDL_SCANCODE_F2);
    key(*app, SDLK_RETURN, SDL_SCANCODE_RETURN);
    CHECK(framesUntil(*app, tablePlaying));
    CHECK(app->status().steps == 0);
  }
  CHECK(read(game) == kept);
  CHECK(read(scores) == kept);
}

// Pausing a file table: its sound still has its fade to render, so the loop
// must not nap over it.
void testPausedTableFinishesItsSound() {
  AppOptions options = titleOptions(pinball::screen::Idiom::Desktop);
  options.startOnTables = true;
  const std::unique_ptr<App> app = App::create(options);
  CHECK(app != nullptr);
  if (!app) {
    return;
  }
  const auto run = [&app](int count) {
    for (int i = 0; i < count; ++i) {
      CHECK(app->frame() == FrameResult::Continue);
      SDL_Delay(5);  // The loading thread's turn.
    }
  };
  CHECK(framesUntil(*app, takingPresses));
  key(*app, SDLK_RIGHT, SDL_SCANCODE_RIGHT);  // To the table from a file.
  key(*app, SDLK_RETURN, SDL_SCANCODE_RETURN);
  CHECK(framesUntil(*app, tablePlaying));  // Read behind the curtain.
  run(100);
  CHECK(app->status().soundAudible);
  CHECK(app->status().steps == 0);  // The classic table's: never begun.
  key(*app, SDLK_ESCAPE, SDL_SCANCODE_ESCAPE);
  CHECK(app->status().soundAudible);
  // The designed pause plays a tune of its own, so it stays audible: the
  // loop does not nap over it.
  run(100);
  CHECK(app->status().soundAudible);
}

void runFront() {
  testWithoutFlightAcademy();
  testPausedTableFinishesItsSound();
  testDesignedFront();
  testLoopRate();
  testTitleReduceMotion();
  testTitleKeys();
  testTitleTouch();
  testAboutAccessibility();
  testGuideFromHowToShowsANewGame();
  testGameOverReturnsToTitle();
  testTouchGameOverGuard();
  testReviewAsksOnce();
  testAttractKeepsNoScore();
  testHapticsReachTheDevice();
}

void runAll() {
  testDesktopKeys();
  testQuitAtThePromptKeepsTheScore();
  testStagedSceneKeepsNoScore();
  testLifecycle();
  testBackgroundKeepsAScoreAtThePrompt();
  testSystemCornerTouches();
  testSystemSwipeAndAbandonedLaunch();
  testTouchPlayAndMenus();
  testHowToWithAKeyboard();
  testTouchInitials();
  testWindowChanges();
  testTimedRun();
  testBackgroundAudioOpen();
  testAudioOpenedWhileLeavingStaysStopped();
  testNoAudioRetriesOnReturn();
}

}  // namespace

// With the argument "saved-game", only the saved game's checks (registered
// as a test of their own, app_saved_game, so they run side by side with the
// rest); with "front", only those of the title and the screens in front of
// the game (app_front); without, everything else.
int main(int argc, char* argv[]) {
  // No window on a screen, no sound, whatever the environment says.
  SDL_SetHintWithPriority(SDL_HINT_VIDEO_DRIVER, "dummy", SDL_HINT_OVERRIDE);
  setAudioDriver("dummy");
  const bool savedGameOnly = argc > 1 && std::string(argv[1]) == "saved-game";
  const bool frontOnly = argc > 1 && std::string(argv[1]) == "front";
  try {
    if (savedGameOnly) {
      testSavedGame();
      testResumedMultiballKeepsItsShow();
    } else if (frontOnly) {
      runFront();
    } else {
      runAll();
    }
  } catch (const std::exception& e) {
    std::fprintf(stderr, "app_tests: uncaught exception: %s\n", e.what());
    return EXIT_FAILURE;
  } catch (...) {
    std::fputs("app_tests: uncaught exception\n", stderr);
    return EXIT_FAILURE;
  }
  SDL_Quit();
  if (pinball_test::failures() != 0) {
    std::fprintf(stderr, "app_tests: %d failure(s)\n", pinball_test::failures());
    return EXIT_FAILURE;
  }
  if (pinball_test::checks() == 0) {
    std::fputs("app_tests: no checks ran\n", stderr);
    return EXIT_FAILURE;
  }
  std::printf("app_tests: all %ld checks passed\n", pinball_test::checks());
  return EXIT_SUCCESS;
}
