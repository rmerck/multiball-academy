// Choosing a table: the shell reads it in the background behind the curtain.
// Runs the real PackShell on SDL's dummy video driver, with a copy of the
// assets of its own beside it, one of which it takes away for a while.
#include <cstdint>
#include <vector>
#include <iterator>
#include <fstream>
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
  if (at < 0) {
    std::fprintf(stderr, "no control '%s'; have:", label.c_str());
    for (const auto& c : s.controls()) {
      std::fprintf(stderr, " [%s]", c.label.c_str());
    }
    std::fprintf(stderr, "\n");
  }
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
  // With a game saved the page continues it.
  press(s, control(s, "CONTINUE SAVED GAME") >= 0 ? "CONTINUE SAVED GAME" : "PLAY ");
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
  if (!s->playing()) {  // The guide to the touch controls, first.
    key(*s, SDLK_RETURN, SDL_SCANCODE_RETURN);
    for (int i = 0; i < 40; ++i) {
      frame(*s);  // touch_guide_dismiss.
    }
  }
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

  // The nudge buttons are drawn inside the flippers' areas: a finger on one
  // nudges and works no flipper.
  int w = 0;
  int h = 0;
  SDL_GetWindowSize(on.window, &w, &h);
  SDL_FingerID finger = 5;
  for (const char* const label : {"Nudge", "Nudge right"}) {
    const int at = control(*s, label);
    CHECK(at >= 0);
    if (at < 0) {
      continue;
    }
    // "Nudge" also starts "Nudge right": the left one is listed first.
    const auto rect = s->controls()[static_cast<std::size_t>(at)].frame;
    for (const float along : {0.1F, 0.5F, 0.9F}) {
      send(SDL_EVENT_FINGER_DOWN, ++finger, (rect.x + rect.w * along) / static_cast<float>(w),
           (rect.y + rect.h * 0.5F) / static_cast<float>(h));
      const auto in = s->input();
      CHECK(!in.leftFlipper && !in.rightFlipper);
      CHECK(at == control(*s, "Nudge") ? in.nudgeLeft || in.nudgeUp : in.nudgeRight);
      send(SDL_EVENT_FINGER_CANCELED, finger, 0.5F, 0.5F);
      frame(*s);
      frame(*s);
    }
  }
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
  for (int i = 0; i < 90; ++i) {
    frame(*s);  // The wings close and open.
  }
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
  // A game continued waits, paused, on the whole-screen prompt.
  CHECK(firstControl(*s).starts_with("PAUSED."));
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
  // The settings' reset, armed and then confirmed, clears the tables in the
  // build and leaves a hidden table's scores where they are.
  fs::copy_file(data / "scores-abyss_carnival.txt", data / "highscores.txt");
  s->openPicker();
  frame(*s);
  press(*s, "SETTINGS");
  frame(*s);
  press(*s, "RESET HIGH SCORES");
  frame(*s);
  press(*s, "PRESS AGAIN TO RESET");
  frame(*s);
  CHECK(scores.load().size() == 0);
  CHECK(pinball::ScoreStore(directory, "highscores.txt").load().size() == 1);
  fs::remove_all(data);
}

// A saved game that cannot be read is said to be so over the table, which
// waits for OK; the file is gone, so it is said once.
void testUnreadableSave(const Screen& on) {
  const fs::path data = fs::current_path() / "data";
  fs::remove_all(data);
  fs::create_directories(data);
  const std::string directory = data.string() + "/";
  pinball::SaveStore saved(directory, "savedgame-abyss_carnival.bin");
  CHECK(saved.writeBytes("not a saved game"));
  const auto s = shell(on, directory);
  choose(*s);
  (void)settle(*s);
  CHECK(!s->playing());
  CHECK(control(*s, "OK. DISMISS NOTICE.") >= 0);
  CHECK(!saved.present());
  press(*s, "OK. DISMISS NOTICE.");
  frame(*s);
  CHECK(s->playing());
  fs::remove_all(data);
}

// VoiceOver's double tap on Launch is one call with nothing held, and it has
// to put the ball into play.
void testActivatedLaunch(const Screen& on, const std::string& table) {
  // A touch screen: only there is Launch a button for VoiceOver to press.
  const auto s = PackShell::create(on.window, on.renderer, pinball::screen::Idiom::Touch, {}, false,
                                   true);
  CHECK(s != nullptr);
  if (!s) {
    return;
  }
  s->openPicker();
  frame(*s);
  for (int i = 0; i < 4 && s->selected() != table; ++i) {
    turnToAbyss(*s);  // One table on.
    for (int f = 0; f < 60; ++f) {
      frame(*s);
    }
  }
  CHECK(s->selected() == table);
  press(*s, "PLAY ");
  (void)settle(*s);
  if (!s->playing()) {  // The guide to the touch controls, first.
    key(*s, SDLK_RETURN, SDL_SCANCODE_RETURN);
  }
  for (int i = 0; i < 120; ++i) {
    frame(*s);
  }
  CHECK(s->playing() && s->game() != nullptr && s->game()->ballAwaitingLaunch());
  if (s->game() == nullptr) {
    return;
  }
  press(*s, "Launch");
  float highest = 1.0e9F;
  for (int i = 0; i < 180; ++i) {
    frame(*s);
    for (const auto& ball : s->game()->balls()) {
      highest = std::min(highest, ball.position.y);
    }
  }
  CHECK(!s->input().plunger);
  CHECK(!s->game()->ballAwaitingLaunch());
  CHECK(highest < 300.0F);
}

// A table game played to its end counts for the store review, and the main
// page afterwards is where it may be asked for.
// Every switch and button of the settings and of the pause menu leaves the
// right screen up: a switch stays where it is, a page is left the way it was
// come to, and only RESUME goes back to play.
void testEverySettingAndPauseButton(const Screen& on, pinball::screen::Idiom idiom,
                                    const std::string& table) {
  const fs::path data = fs::current_path() / "data";
  fs::remove_all(data);
  fs::create_directories(data);
  const auto s = PackShell::create(on.window, on.renderer, idiom, data.string() + "/", true, true);
  CHECK(s != nullptr);
  if (!s) {
    return;
  }
  const auto step = [&] {
    for (int i = 0; i < 60; ++i) {
      frame(*s);
    }
  };
  const auto back = [&] {
    key(*s, SDLK_ESCAPE, SDL_SCANCODE_ESCAPE);
    step();
  };
  const auto switches = [&] {  // Each one, then the settings again.
    int pressed = 0;
    const std::size_t count = s->controls().size();
    for (std::size_t i = 0; i < count && i < s->controls().size(); ++i) {
      const std::string label = s->controls()[i].label;
      if (label.starts_with("BACK") || label.starts_with("RESET") ||
          label.starts_with("PRIVACY")) {
        continue;
      }
      s->activate(static_cast<int>(i));
      step();
      ++pressed;
      CHECK(!s->playing());
      CHECK(control(*s, "RESET HIGH SCORES") >= 0);
    }
    CHECK(pressed >= 4);
  };

  // From the main page.
  s->openPicker();
  step();
  press(*s, "SETTINGS");
  step();
  switches();
  press(*s, "RESET HIGH SCORES");
  step();
  CHECK(!s->playing() && !s->controls().empty());
  press(*s, control(*s, "PRESS AGAIN TO RESET") >= 0 ? "PRESS AGAIN TO RESET"
                                                      : "TAP AGAIN TO RESET");
  step();
  CHECK(!s->playing() && control(*s, "BACK") >= 0);
  press(*s, "BACK");
  step();
  CHECK(!s->playing() && control(*s, "SETTINGS") >= 0);

  // From the pause.
  s->openPicker();
  step();
  for (int i = 0; i < 4 && s->selected() != table; ++i) {
    turnToAbyss(*s);  // One table on.
    step();
  }
  CHECK(s->selected() == table);
  press(*s, "PLAY ");
  (void)settle(*s);
  if (!s->playing()) {
    back();  // The first game by touch opens with the touch guide.
  }
  CHECK(s->playing());
  back();
  const auto paused = [&] { return !s->playing() && control(*s, "RESUME GAME") >= 0; };
  CHECK(paused());
  for (const char* label : {"SOUND EFFECTS", "MUSIC"}) {
    for (int twice = 0; twice < 2; ++twice) {
      press(*s, label);
      step();
      CHECK(paused());
    }
  }
  for (const char* label : {"HOW TO PLAY", "SCORES AND ABOUT"}) {
    press(*s, label);
    step();
    CHECK(!s->playing() && !s->controls().empty() && !paused());
    back();
    CHECK(paused());
  }
  press(*s, "SETTINGS");
  step();
  switches();
  press(*s, "BACK");
  step();
  CHECK(paused());
  press(*s, "RESUME GAME");
  step();
  CHECK(s->playing());

  // NEW GAME and MAIN MENU ask first, and do it at the second press.
  back();
  press(*s, "NEW GAME");
  step();
  CHECK(paused());
  press(*s, control(*s, "PRESS AGAIN TO CONFIRM") >= 0 ? "PRESS AGAIN TO CONFIRM"
                                                        : "TAP AGAIN TO CONFIRM");
  step();
  CHECK(s->playing());
  back();
  press(*s, "MAIN MENU");
  step();
  CHECK(paused());
  press(*s, "CONFIRM EXIT");
  step();
  CHECK(!s->playing() && control(*s, "SETTINGS") >= 0);
  fs::remove_all(data);
}

void testFinishedTableGame(const Screen& on) {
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
  CHECK(s->finishedGames() == 0 && !s->onMainPage());
  s->activate(0);
  for (int i = 0; i < 6000 && s->finishedGames() == 0; ++i) {
    frame(*s);
  }
  CHECK(s->finishedGames() == 1 && !s->onMainPage());
  for (int i = 0; i < 120; ++i) {
    frame(*s);
  }
  CHECK(s->finishedGames() == 1);
  s->openPicker();
  frame(*s);
  CHECK(s->onMainPage());
  fs::remove_all(data);
}

// Plays the last ball of a game continued from `data` to its end.
std::unique_ptr<PackShell> gameEnded(const Screen& on, const fs::path& data) {
  const std::string directory = data.string() + "/";
  const std::vector<std::uint8_t> bytes = lastBallAtTheDrain();
  CHECK(pinball::SaveStore(directory, "savedgame-abyss_carnival.bin")
            .writeBytes(std::string(reinterpret_cast<const char*>(bytes.data()), bytes.size())));
  auto s = shell(on, directory);
  choose(*s);
  (void)settle(*s);
  s->activate(0);
  for (int i = 0; i < 6000 && s->finishedGames() == 0; ++i) {
    frame(*s);
  }
  CHECK(s->finishedGames() == 1);
  return s;
}

// Three letters for each of a table's five best (ui.json moments.game_over),
// by keyboard or by the arrows, under the labels the design gives.
void testInitials(const Screen& on) {
  const fs::path data = fs::current_path() / "data";
  const std::string directory = data.string() + "/";
  pinball::ScoreStore scores(directory, "scores-abyss_carnival.txt");
  const auto named = [&scores](std::size_t at) {
    const pinball::Initials n = scores.load().at(at).initials;
    return std::string(n.begin(), n.end());
  };
  const auto old = [&data](const std::string& text) {
    fs::remove_all(data);
    fs::create_directories(data);
    std::ofstream(data / "scores-abyss_carnival.txt") << "PINBALL-SCORES 3\n" << text;
  };

  // A file from before there were names keeps its entry under its dashes.
  old("1000 0 ---\n");
  auto s = gameEnded(on, data);
  CHECK(control(*s, "INITIAL 1: A") >= 0 && control(*s, "INITIAL 3: A") >= 0);
  CHECK(control(*s, "LETTER 3 DOWN") >= 0);
  CHECK(control(*s, "SAVE INITIALS AND CONTINUE TO GAME OVER.") >= 0);
  CHECK(scores.load().size() == 2 && named(0) == "---");  // Kept already.
  // Keys and taps still coming from play do nothing.
  key(*s, SDLK_Q, SDL_SCANCODE_Q);
  key(*s, SDLK_RETURN, SDL_SCANCODE_RETURN);
  press(*s, "LETTER 2 UP");
  CHECK(control(*s, "INITIAL 1: A") >= 0 && control(*s, "INITIAL 2: A") >= 0);
  for (int i = 0; i < 120; ++i) {
    frame(*s);
  }
  // M and N are letters here, not the sound and the music.
  (void)s->takeRequest();  // Of turning the list to the table.
  key(*s, SDLK_M, SDL_SCANCODE_M);
  key(*s, SDLK_N, SDL_SCANCODE_N);
  CHECK(s->takeRequest() == pinball::MenuCommand::None);
  key(*s, SDLK_UP, SDL_SCANCODE_UP);  // The third: A to B.
  key(*s, SDLK_BACKSPACE, SDL_SCANCODE_BACKSPACE);
  key(*s, SDLK_DOWN, SDL_SCANCODE_DOWN);  // The second: N to M.
  CHECK(control(*s, "INITIAL 2: M") >= 0 && control(*s, "INITIAL 3: B") >= 0);
  // Every arrow leaves the initials up.
  for (int letter = 1; letter <= 3; ++letter) {
    for (const char* way : {" UP", " DOWN"}) {
      press(*s, "LETTER " + std::to_string(letter) + way);
      frame(*s);
      CHECK(!s->playing() && control(*s, "INITIAL 1") >= 0);
    }
  }
  press(*s, "LETTER 1 DOWN");  // M to L.
  press(*s, "LETTER 3 UP");    // B to C.
  CHECK(control(*s, "INITIAL 1: L") >= 0);
  key(*s, SDLK_RETURN, SDL_SCANCODE_RETURN);
  frame(*s);
  CHECK(control(*s, "INITIAL 1") < 0 && !s->controls().empty());
  CHECK(named(0) == "LMC" && named(1) == "---");

  // Left at the screen, the score keeps the letters shown; Escape takes them.
  s.reset();
  old("");
  s = gameEnded(on, data);
  for (int i = 0; i < 120; ++i) {
    frame(*s);
  }
  key(*s, SDLK_Z, SDL_SCANCODE_Z);
  s->suspend();
  CHECK(named(0) == "ZAA");
  key(*s, SDLK_Y, SDL_SCANCODE_Y);
  key(*s, SDLK_ESCAPE, SDL_SCANCODE_ESCAPE);
  CHECK(named(0) == "ZYA" && control(*s, "INITIAL 1") < 0);

  // Below the five best, the game is simply over.
  s.reset();
  old("900000000 0 AAA\n800000000 0 BBB\n700000000 0 CCC\n600000000 0 DDD\n"
      "500000000 0 EEE\n");
  s = gameEnded(on, data);
  CHECK(control(*s, "INITIAL 1") < 0 && scores.load().size() == 5);
  s.reset();
  fs::remove_all(data);
}

// The motions on the way out of a menu lose no press and take none twice.
void testPressesAcrossTransitions(const Screen& on) {
  const fs::path data = fs::current_path() / "data";
  fs::remove_all(data);
  fs::create_directories(data);
  auto s = gameEnded(on, data);
  for (int i = 0; i < 180; ++i) {
    frame(*s);  // Past the end screens' input guard.
  }
  if (control(*s, "INITIAL 1") >= 0) {
    key(*s, SDLK_ESCAPE, SDL_SCANCODE_ESCAPE);
    for (int i = 0; i < 180; ++i) {
      frame(*s);
    }
  }
  // PLAY AGAIN goes through the curtain, once however often it is pressed.
  press(*s, "PLAY AGAIN");
  CHECK(s->loading() && !s->playing());
  key(*s, SDLK_RETURN, SDL_SCANCODE_RETURN);
  key(*s, SDLK_ESCAPE, SDL_SCANCODE_ESCAPE);
  s->activate(0);
  CHECK(s->loading());
  CHECK(settle(*s) >= 90);
  CHECK(s->playing() && s->finishedGames() == 1);

  // RESUME: in play at once, so that a flipper pressed while the console is
  // still going is held for the ball's first step.
  key(*s, SDLK_ESCAPE, SDL_SCANCODE_ESCAPE);
  for (int i = 0; i < 60; ++i) {
    frame(*s);
  }
  press(*s, "RESUME GAME");
  CHECK(s->playing() && control(*s, "RESUME GAME") < 0);
  frame(*s);
  key(*s, SDLK_Z, SDL_SCANCODE_Z);
  CHECK(s->input().leftFlipper);
  // And a pause asked for then is not lost under it.
  key(*s, SDLK_ESCAPE, SDL_SCANCODE_ESCAPE);
  CHECK(!s->playing() && control(*s, "RESUME GAME") >= 0);
  for (int i = 0; i < 60; ++i) {
    frame(*s);
  }
  CHECK(!s->playing() && control(*s, "RESUME GAME") >= 0);

  // NEW GAME goes under the wings: the ball waits, and nothing pressed
  // meanwhile does anything a second time.
  press(*s, "NEW GAME");
  for (int i = 0; i < 20; ++i) {
    frame(*s);
  }
  press(*s, control(*s, "PRESS AGAIN TO CONFIRM") >= 0 ? "PRESS AGAIN TO CONFIRM"
                                                        : "TAP AGAIN TO CONFIRM");
  CHECK(!s->playing());
  frame(*s);
  key(*s, SDLK_RETURN, SDL_SCANCODE_RETURN);
  s->activate(0);
  CHECK(!s->playing());
  for (int i = 0; i < 90; ++i) {
    frame(*s);
  }
  CHECK(s->playing());
  key(*s, SDLK_ESCAPE, SDL_SCANCODE_ESCAPE);
  for (int i = 0; i < 60; ++i) {
    frame(*s);
  }

  // MAIN MENU, then the dialog that NEW GAME asks with: the page behind it
  // takes the next press while the dialog is still closing.
  press(*s, "MAIN MENU");
  frame(*s);
  press(*s, "CONFIRM EXIT");
  s->activate(0);  // Under the closing wings: not taken.
  for (int i = 0; i < 90; ++i) {
    frame(*s);
  }
  CHECK(s->saved() && control(*s, "START NEW GAME") >= 0);
  press(*s, "START NEW GAME");
  for (int i = 0; i < 30; ++i) {
    frame(*s);
  }
  press(*s, "CANCEL");
  frame(*s);
  press(*s, "SETTINGS");
  for (int i = 0; i < 60; ++i) {
    frame(*s);
  }
  CHECK(control(*s, "RESET HIGH SCORES") >= 0);
  press(*s, "BACK");
  for (int i = 0; i < 60; ++i) {
    frame(*s);
  }
  // ABOUT's tabs answer while the last change is still going.
  press(*s, "ABOUT");
  for (int i = 0; i < 60; ++i) {
    frame(*s);
  }
  press(*s, "LICENCES TAB");
  CHECK(control(*s, "NEXT LICENCE PAGE") >= 0);
  frame(*s);
  press(*s, "SCORES TAB");
  CHECK(control(*s, "NEXT LICENCE PAGE") < 0);
  frame(*s);
  press(*s, "LICENCES TAB");
  CHECK(control(*s, "NEXT LICENCE PAGE") >= 0);
  s.reset();

  // A pause while PLAY AGAIN is up: the new game waits, paused.
  fs::remove_all(data);
  fs::create_directories(data);
  s = gameEnded(on, data);
  for (int i = 0; i < 180; ++i) {
    frame(*s);
  }
  if (control(*s, "INITIAL 1") >= 0) {
    key(*s, SDLK_ESCAPE, SDL_SCANCODE_ESCAPE);
    // Just past GAME OVER's 1.12 s guard: the first press counts.
    for (int i = 0; i < 145; ++i) {
      frame(*s);
    }
  }
  press(*s, "PLAY AGAIN");
  frame(*s);
  s->pause();
  CHECK(s->loading());
  (void)settle(*s);
  CHECK(!s->playing() && s->controls().size() == 1);
  s->activate(0);
  CHECK(s->playing());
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
      const auto bay = [&](const char* subtitle, const char* badge, bool callout = true,
                           const char* small = nullptr) {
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
        if (small != nullptr) {
          item.mode = pack::BoardMode::MessageBay;
          item.replacesScore = false;
          copy(small, item.stripTitle);
        }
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
      // A small message's one line in that bay is its badge, whatever its
      // title says (boardModes.message_bay).
      const auto small = [&](const char* title, const char* badge) {
        return bay("", badge, true, title);
      };
      CHECK(small("READY TO LAUNCH", "LAUNCH!") == small("SOMETHING ELSE", "LAUNCH!"));
      CHECK(small("READY TO LAUNCH", "LAUNCH!") != small("READY TO LAUNCH", "J-A-W!"));
    }
  }
  SDL_DestroyRenderer(renderer);
  SDL_DestroySurface(canvas);
}

// A slam grows its words: the line that fits at rest must stay one line all
// the way in, never breaking in two and joining again.
void testSlamKeepsItsLines() {
  namespace pack = pinball::pack;
  const pinball::AssetLoader assets = pinball::AssetLoader::fromExecutableLocation();
  SDL_Surface* const canvas = SDL_CreateSurface(1280, 960, SDL_PIXELFORMAT_RGBA32);
  SDL_Renderer* const renderer = SDL_CreateSoftwareRenderer(canvas);
  CHECK(renderer != nullptr);
  std::ifstream file(fs::path(SDL_GetBasePath()) /
                     "assets/tables/molten_sugar_kingdom/table.json");
  const std::string json{std::istreambuf_iterator<char>(file), {}};
  std::string error;
  const auto spec = pack::loadTable(json, error);
  CHECK(spec.has_value());
  if (renderer != nullptr && spec) {
    pinball::PackSkin::Screen screen;
    screen.surface = {1280.0F, 960.0F, 0.0F, 0.0F, 0.0F, 0.0F};
    screen.idiom = pinball::screen::Idiom::Desktop;
    pinball::Uploads uploads;
    const auto skin =
        pinball::PackSkin::load(assets, "molten_sugar_kingdom", {}, screen, uploads);
    CHECK(skin != nullptr);
    if (skin) {
      CHECK(uploads.upload(renderer, 0));
      const auto where = skin->arrange(screen.surface, screen.idiom, screen.tableWidth,
                                       screen.tableHeight, false);
      pack::BoardItem item;
      item.priority = 7;
      item.mode = pack::BoardMode::StripBanner;
      item.serial = 1;
      (void)std::snprintf(item.subtitle.data(), item.subtitle.size(), "LEFT TO BREAK");
      // The lines of pale letters in the third window's lower bay.
      const auto lines = [&](float u) {
        pinball::PackSkin::Readout now;
        now.rules = &spec->presentation.policy.board;
        now.board.item = &item;
        now.board.age = 0.2F;
        now.board.phase = u < 1.0F ? pack::LedBoard::Phase::Enter : pack::LedBoard::Phase::Hold;
        now.board.u = u;
        now.board.transition = pack::BoardTransition::ZoomSlam;
        now.board.scalePeak = 1.5F;
        SDL_SetRenderDrawColor(renderer, 0, 0, 0, 255);
        SDL_RenderClear(renderer);
        skin->drawFront(renderer, where, now);
        SDL_FlushRenderer(renderer);
        const pinball::screen::Rect r =
            pack::panelBays(where, spec->presentation.policy.board).lower;
        int runs = 0;
        bool lit = false;
        for (int y = static_cast<int>(r.y) + 6; y < static_cast<int>(r.y + r.h) - 6; ++y) {
          const auto* row = static_cast<const std::uint8_t*>(canvas->pixels) +
                            static_cast<std::ptrdiff_t>(y) * canvas->pitch;
          int pale = 0;
          for (int x = static_cast<int>(r.x) + 8; x < static_cast<int>(r.x + r.w) - 8; ++x) {
            pale += row[4 * x] > 200 && row[4 * x + 1] > 200 ? 1 : 0;
          }
          runs += !lit && pale > 2 ? 1 : 0;
          lit = pale > 2;
        }
        return runs;
      };
      const int rest = lines(1.0F);
      CHECK(rest == 1);
      CHECK(lines(0.6F) == rest);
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
    testUnreadableSave(on);
  testFinishedTableGame(on);
  testInitials(on);
  testPressesAcrossTransitions(on);
    for (const char* table : {"abyss_carnival", "molten_sugar_kingdom", "neon_monster_jam"}) {
      testActivatedLaunch(on, table);
      testEverySettingAndPauseButton(on, pinball::screen::Idiom::Desktop, table);
      testEverySettingAndPauseButton(on, pinball::screen::Idiom::Touch, table);
    }
    testCurtainGoesOnPastDamage(on);
    testNarrowBay();
  testSlamKeepsItsLines();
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
