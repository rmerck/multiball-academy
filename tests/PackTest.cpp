#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <filesystem>
#include <fstream>
#include <iterator>
#include <map>
#include <numbers>
#include <set>
#include <string>
#include <string_view>
#include <utility>
#include <vector>

#include "Check.hpp"
#include "PackFixture.hpp"
#include "Suites.hpp"
#include "core/pack/Balance.hpp"
#include "core/pack/BoardScene.hpp"
#include "core/pack/Archive.hpp"
#include "core/pack/Interface.hpp"
#include "core/pack/MenuDesign.hpp"
#include "core/pack/TouchGuide.hpp"
#include "core/pack/ClipMixer.hpp"
#include "core/pack/Json.hpp"
#include "core/pack/PackGame.hpp"
#include "core/pack/PackLayout.hpp"
#include "core/pack/PackLights.hpp"
#include "core/pack/PackShows.hpp"
#include "core/pack/SoundBoard.hpp"
#include "core/pack/TableScript.hpp"
#include "core/pack/Wav.hpp"
#include "core/PngHeader.hpp"

namespace {

using namespace pinball;
using pack::Json;

void run(pack::PackGame& game, double seconds, const InputState& input = {}) {
  const int count = static_cast<int>(seconds / pack::PackGame::kStepSeconds);
  for (int i = 0; i < count; ++i) {
    game.step(input);
  }
}

pack::TableSpec fixture() {
  std::string error;
  auto spec = pack::loadTable(pinball_test::kPackTable, error);
  if (!error.empty()) {
    std::fprintf(stderr, "test table: %s\n", error.c_str());
  }
  CHECK(spec.has_value());
  CHECK(error.empty());
  return spec ? std::move(*spec) : pack::TableSpec{};
}

pack::TableSpec load(const std::string& json) {
  std::string error;
  auto spec = pack::loadTable(json, error);
  CHECK(spec.has_value());
  CHECK(error.empty());
  return spec ? std::move(*spec) : pack::TableSpec{};
}

std::string changed(std::string_view from, std::string_view to) {
  std::string text(pinball_test::kPackTable);
  const std::size_t at = text.find(from);
  CHECK(at != std::string::npos);
  if (at != std::string::npos) {
    text.replace(at, from.size(), to);
  }
  return text;
}

void packCheckJson() {
  const auto doc = Json::parse(R"({"a": [1, -2.5, 3e2, true, null], "b": "x\n\u00e9"})");
  CHECK(doc.has_value());
  CHECK((*doc)["a"].items().size() == 5);
  CHECK((*doc)["a"].items()[1].number() == -2.5);
  CHECK((*doc)["a"].items()[2].number() == 300.0);
  CHECK((*doc)["b"].string() == "x\n\xc3\xa9");
  CHECK((*doc)["missing"].isNull());
  for (const char* bad : {"", "{", "[1,]", "{\"a\":1,}", "01", "1 2", "{\"a\":1,\"a\":2}", "NaN",
                          "\"\\q\"", "[1e999]"}) {
    CHECK(!Json::parse(bad));
  }
  CHECK(!Json::parse(std::string(100, '[') + std::string(100, ']')));
}

void packCheckLoading() {
  const pack::TableSpec spec = fixture();
  CHECK(spec.width == 600.0F);
  CHECK(spec.height == 1400.0F);
  CHECK(spec.ballRadius == 15.0F);
  CHECK(pack::tableFiles(spec).size() == 8);
  std::string error;
  for (const std::string& bad :
       {changed("\"format\": 1", "\"format\": 2"), changed("\"bg.png\"", "\"../bg.png\""),
        changed("\"enter:lane\"", "\"enter:nowhere\""), changed("\"word_b\"}", "\"gone\"}"),
        changed("\"type\": \"post\"", "\"type\": \"magnet\""),
        changed("\"width\": 600", "\"width\": 6"),
        changed("\"id\": \"bank_b\"", "\"id\": \"bank_a\"")}) {
    CHECK(!pack::loadTable(bad, error));
    CHECK(!error.empty());
  }
}

void packCheckFlipperArea() {
  // Around the drawn button, out to the edge, and never into the band under
  // the safe area.
  const pinball::screen::Surface s{393.0F, 852.0F, 59.0F, 34.0F, 0.0F, 0.0F};
  const pinball::screen::Rect button{20.0F, 730.0F, 120.0F, 70.0F};
  const auto left = pack::flipperArea(button, s, true);
  CHECK(left.x == 0.0F && left.y == 706.0F && left.w == 164.0F && left.y + left.h == 818.0F);
  const auto right = pack::flipperArea({253.0F, 730.0F, 120.0F, 70.0F}, s, false);
  CHECK(right.x == 229.0F && right.x + right.w == 393.0F && right.y + right.h == 818.0F);
  CHECK(pack::flipperArea({}, s, true).w == 0.0F);
}

void packCheckAbandonedLaunch() {
  pack::PackGame game(fixture());
  run(game, 1.0);
  run(game, 1.2, {.plunger = true});
  game.abandonPlunger();
  CHECK(game.plungerPull() == 0.0F);
  run(game, 0.5);
  CHECK(game.ballAwaitingLaunch());
}

void packCheckServeAndLaunch() {
  pack::PackGame game(fixture());
  run(game, 1.0);
  CHECK(game.ballCount() == 1);
  CHECK(game.ballAwaitingLaunch());
  CHECK(game.music() == "main");
  run(game, 1.2, {.plunger = true});
  CHECK(game.plungerPull() == 1.0F);
  run(game, 0.3);
  CHECK(!game.ballAwaitingLaunch());
  CHECK(!game.balls().empty() && game.balls()[0].position.y < 1100.0F);
}

void packCheckElements() {
  pack::PackGame game(fixture());
  game.placeBall(0, {300, 320}, {0, 200});
  run(game, 0.15);
  CHECK(game.score() == 100);
  CHECK(game.sprite(1).visible);
  run(game, 0.5);
  CHECK(!game.sprite(1).visible);  // Played once.

  game.placeBall(0, {80, 200}, {});
  run(game, 0.05);
  CHECK(game.lampLit(0));
  game.placeBall(0, {450, 200}, {});
  run(game, 0.1);
  CHECK(game.lampLit(1));
  CHECK(game.score() >= 600);
  CHECK(game.message() == "MULTIBALL");
  run(game, 4.0);
  CHECK(game.ballCount() >= 2);
}

void packCheckDrops() {
  pack::PackGame game(fixture());
  game.placeBall(0, {120, 560}, {0, 300});
  run(game, 0.15);
  CHECK(game.dropDown(7));
  game.placeBall(0, {170, 560}, {0, 300});
  run(game, 0.15);
  CHECK(game.score() == 1000);
  CHECK(game.multiplier() == 2);
  CHECK(!game.dropDown(7));
}

void packCheckFlippersAndDrains() {
  pack::PackGame game(fixture());
  run(game, 0.2, {.leftFlipper = true});
  CHECK(game.elementPose(3).angle < -0.9F);
  CHECK(game.elementPose(4).angle == 0.0F);
  game.placeBall(0, {280, 1320}, {0, 100});
  run(game, 0.5);
  CHECK(game.ball() == 2);
  game.placeBall(0, {280, 1320}, {0, 100});
  run(game, 0.5);
  CHECK(game.gameOver());
  game.step({.newGame = true});
  CHECK(!game.gameOver());
  CHECK(game.score() == 0);
  CHECK(game.ball() == 1);
}

// Puts the ball out in the table, where a nudge counts.
void play(pack::PackGame& game) {
  game.placeBall(0, {280, 700}, {});
  game.step({});
}

void packCheckTiltAndSprites() {
  pack::PackGame game(fixture());
  play(game);
  for (int i = 0; i < 3; ++i) {
    game.step({.nudgeUp = true});
    game.step({});
  }
  CHECK(game.tilted());
  run(game, 1.0);
  CHECK(game.sprite(0).pose.angle > 1.4F);
  CHECK(!game.sprite(1).visible);
  CHECK(game.elementPose(11).offset.x > 0.0F);
}

// A tilt with the ball still on the plunger: it can be launched, so that it
// drains and the game goes on.
void packCheckTiltAtThePlunger() {
  pack::PackGame game(fixture());
  run(game, 0.5);
  CHECK(game.ballAwaitingLaunch());
  // Played, and come back to the plunger.
  play(game);
  game.placeBall(0, game.spec().ballStart, {});
  run(game, 0.5);
  CHECK(game.ballAwaitingLaunch());
  for (int i = 0; i < 3; ++i) {
    game.step({.nudgeUp = true});
    game.step({});
  }
  CHECK(game.tilted());
  run(game, 0.5);
  run(game, 1.0, {.plunger = true});
  run(game, 0.2);
  CHECK(!game.ballAwaitingLaunch());
  game.placeBall(0, {280, 1320}, {0, 100});
  run(game, 0.5);
  CHECK(game.ball() == 2);
  CHECK(!game.tilted());
}

// Every shipped table's plunger: the hold sets the launch, a full draw is the
// table's top speed, and no hold leaves the ball anywhere but in play or back
// on the plunger.
pack::TableSpec shippedTable(const std::filesystem::path& file) {
  std::ifstream in(file);
  return load({std::istreambuf_iterator<char>(in), std::istreambuf_iterator<char>()});
}

// Draws the waiting ball back for this many steps and lets go.
void plunge(pack::PackGame& game, int held) {
  for (int i = 0; i < held; ++i) {
    game.step({.plunger = true});
  }
  game.step({});
}

bool raised(const pack::PackGame& game, std::string_view name) {
  return std::ranges::any_of(game.moments(), [&](const pack::Moment& m) { return m.name == name; });
}

// Whether the launched ball came back to the plunger before it touched a thing.
bool rollsBack(pack::PackGame& game) {
  for (int i = 0; i < 3600 && game.score() == 0; ++i) {
    game.step({});
    if (i > 30 && game.ballAwaitingLaunch()) {
      return true;
    }
  }
  return false;
}

void packCheckShippedPlungers() {
  int tables = 0;
  for (const auto& entry : std::filesystem::directory_iterator(PINBALL_TABLES_DIR)) {
    const std::filesystem::path file = entry.path() / "table.json";
    if (!std::filesystem::exists(file)) {
      continue;
    }
    ++tables;
    const pack::TableSpec spec = shippedTable(file);
    // Softer than a table that does not say.
    CHECK(spec.plungerMinSpeed < 0.75F * spec.plungerMaxSpeed);
    std::array<float, 3> early{};
    std::array<Vec2, 3> later{};
    const std::array<int, 3> holds{1, 60, 120};
    for (std::size_t i = 0; i < holds.size(); ++i) {
      pack::PackGame game{pack::TableSpec(spec)};
      run(game, 1.5);
      const float rest = game.balls()[0].position.y;
      plunge(game, holds[i]);
      // The rod strikes first (ball path): the climb counts from when it goes.
      for (int s = 0; s < 60 && rest - game.balls()[0].position.y < 1.0F; ++s) {
        game.step({});
      }
      run(game, 0.1);
      early[i] = rest - game.balls()[0].position.y;
      run(game, 1.4);
      later[i] = game.balls()[0].position;
    }
    CHECK(early[0] + 10.0F < early[1]);
    CHECK(early[1] + 10.0F < early[2]);
    for (std::size_t i = 0; i < holds.size(); ++i) {
      const Vec2 a = later[i];
      const Vec2 b = later[(i + 1) % holds.size()];
      CHECK(std::hypot(a.x - b.x, a.y - b.y) > spec.ballRadius);
    }
    for (int held = 1; held <= 120; ++held) {
      pack::PackGame game{pack::TableSpec(spec)};
      run(game, 1.5);
      plunge(game, held);
      const bool back = rollsBack(game);
      // In play, or waiting again with nothing used up: never caught between.
      CHECK(back || game.score() > 0);
      if (back) {
        CHECK(game.ball() == 1 && game.ballCount() == 1);
        CHECK(held < 120);
        run(game, 2.0);  // Down from its bounce, to the foot of the lane.
        plunge(game, 120);
        CHECK(!rollsBack(game));
        CHECK(game.score() > 0);
      }
    }
  }
  CHECK(tables > 0);
}

// A very quick tap on Abyss Carnival falls short and the ball rolls back, as on
// a real machine: nothing is used up or scored, and it can be launched again,
// any number of times, with its skill shots still to be had.
void packCheckWeakLaunchReturns() {
  const pack::TableSpec spec =
      shippedTable(std::filesystem::path(PINBALL_TABLES_DIR) / "abyss_carnival/table.json");
  const double save = static_cast<double>(spec.ballSaveSeconds);
  const int skillLamp = spec.findLamp("lamp_roll_skill_soft");
  CHECK(skillLamp >= 0);
  const auto lit = static_cast<std::size_t>(std::max(skillLamp, 0));
  pack::PackGame game{pack::TableSpec(spec)};
  run(game, 1.5);
  const auto waitsUntouched = [&] {
    CHECK(game.ballAwaitingLaunch());
    CHECK(game.score() == 0);
    CHECK(game.ball() == 1);
    CHECK(game.ballCount() == 1);
    CHECK(game.ballsInPlay() == 1);
    CHECK(game.ballSaveLit());
    CHECK(game.lampState(lit) != 0);
  };
  for (const int held : {1, 2, 4, 5, 1, 1, 1}) {
    plunge(game, held);
    CHECK(game.ballSaveSecondsLeft() >= save - 0.02);
    run(game, 0.3);
    CHECK(!game.ballAwaitingLaunch());
    CHECK(rollsBack(game));
    // Left alone for half a minute, nothing takes it over.
    run(game, 2.0);
    const Vec2 at = game.balls()[0].position;
    const double left = game.ballSaveSecondsLeft();
    run(game, 30.0);
    waitsUntouched();
    // It may still creep along the lane's flat foot, never up it.
    CHECK(std::abs(game.balls()[0].position.y - at.y) < 2.0F);
    CHECK(game.ballSaveSecondsLeft() == left);
  }
  // Tapping while it is still in the lane does no harm.
  for (int i = 0; i < 80; ++i) {
    plunge(game, 1);
    run(game, 0.15);
    CHECK(game.score() == 0);
  }
  run(game, 30.0);
  waitsUntouched();
  // And the soft skill shot is still paid on a later launch.
  bool paid = false;
  for (int held = 45; held <= 120 && !paid; ++held) {
    pack::PackGame again{pack::TableSpec(spec)};
    run(again, 1.5);
    plunge(again, 1);
    CHECK(rollsBack(again));
    run(again, 2.0);
    plunge(again, held);
    CHECK(again.ballSaveSecondsLeft() >= save - 0.02);
    for (int i = 0; i < 480 && !paid; ++i) {
      again.step({});
      paid = raised(again, "skill_shot:soft");
    }
  }
  CHECK(paid);
}

// The balls the game launches by itself are not the player's soft ones: a
// saved ball always leaves the lane.
void packCheckSavedBallLeaves() {
  pack::PackGame game(
      shippedTable(std::filesystem::path(PINBALL_TABLES_DIR) / "abyss_carnival/table.json"));
  run(game, 1.5);
  plunge(game, 120);
  run(game, 1.0);
  const auto& spec = game.spec();
  const auto drain = std::ranges::find_if(spec.elements, [](const pack::Element& e) {
    return e.kind == pack::Element::Kind::Drain;
  });
  CHECK(drain != spec.elements.end());
  game.placeBall(0, drain->center, {});
  bool saved = false;
  // It is saved as it goes out of sight, up to 0.65 s after it is lost.
  for (int i = 0; i < 90; ++i) {
    game.step({});
    saved = saved || raised(game, "ball_save");
  }
  CHECK(saved);
  for (int i = 0; i < 600; ++i) {
    game.step({});
    CHECK(i < 240 || !game.ballAwaitingLaunch());
  }
  CHECK(game.ball() == 1);
  CHECK(game.ballsInPlay() == 1);
}

void packCheckSameGameTwice() {
  pack::PackGame a(fixture());
  pack::PackGame b(fixture());
  for (int i = 0; i < 2400; ++i) {
    const InputState input{
        .leftFlipper = i % 90 < 30, .rightFlipper = i % 70 < 20, .plunger = i % 300 < 120};
    a.step(input);
    b.step(input);
  }
  CHECK(a.score() == b.score());
  CHECK(a.ballCount() == b.ballCount());
  const auto one = a.balls();
  const auto two = b.balls();
  CHECK(one.size() == two.size());
  for (std::size_t i = 0; i < std::min(one.size(), two.size()); ++i) {
    CHECK(one[i].position.x == two[i].position.x);
    CHECK(one[i].position.y == two[i].position.y);
  }
}

void packCheckDrainLevels() {
  // A ball overhead crosses a playfield drain.
  pack::PackGame game(fixture());
  game.placeBall(0, {280, 1355}, {}, 1);
  game.step({});
  CHECK(game.ballCount() == 1);
  CHECK(game.ball() == 1);
  // And the other way about.
  pack::PackGame raised(load(changed(R"("type": "drain",)", R"("type": "drain", "level": 1,)")));
  raised.placeBall(0, {280, 1355}, {});
  raised.step({});
  CHECK(raised.ball() == 1);
  raised.placeBall(0, {280, 1355}, {}, 1);
  raised.step({});
  CHECK(raised.ball() == 2);
}

void packCheckBallsOnDifferentLevels() {
  pack::PackGame game(fixture());
  game.placeBall(0, {300, 700}, {});
  game.placeBall(1, {310, 700}, {}, 1);
  run(game, 0.05);
  auto balls = game.balls();
  CHECK(balls.size() == 2);
  CHECK(balls[1].position.x - balls[0].position.x == 10.0F);
  // On one level they push each other apart.
  game.placeBall(1, {310, 700}, {});
  game.placeBall(0, {300, 700}, {});
  run(game, 0.05);
  balls = game.balls();
  CHECK(balls[1].position.x - balls[0].position.x > 15.0F);
}

void packCheckPlungerLevel() {
  // A ball overhead, over the plunger, is not waiting to be launched.
  pack::PackGame over(fixture());
  over.placeBall(0, {570, 1300}, {}, 1);
  over.step({});
  CHECK(!over.ballAwaitingLaunch());
  // Nor is it launched along with the one that is.
  pack::PackGame game(fixture());
  run(game, 1.0);
  run(game, 0.5, {.plunger = true});
  game.placeBall(1, {570, 1300}, {}, 1);
  run(game, 0.05);
  const auto balls = game.balls();
  CHECK(balls.size() == 2);
  CHECK(balls[0].position.y < 1280.0F);
  CHECK(balls[1].position.y >= 1300.0F);
}

// A swing from 90 degrees to 90 degrees holds a part turned about its pivot.
// A table the game ships must load: a show naming a lamp that is not there
// would otherwise leave the picker's table unplayable.
void packCheckShippedTables() {
  for (const char* id : {"abyss_carnival"}) {
    std::ifstream file(std::string(PINBALL_TABLES_DIR) + "/" + id + "/table.json");
    const std::string json{std::istreambuf_iterator<char>(file), {}};
    std::string error;
    const auto spec = pack::loadTable(json, error);
    CHECK(spec.has_value());
    CHECK(error.empty());
    // Every file it names is there.
    for (const std::string& name : spec ? pack::tableFiles(*spec) : std::vector<std::string>{}) {
      CHECK(std::ifstream(std::string(PINBALL_TABLES_DIR) + "/" + id + "/" + name).good());
    }
  }
}

// The shipped Abyss Carnival table with its board, for how a ball ends.
struct EndOfBall {
  EndOfBall() : game(shipped()) { step(); }

  static pack::TableSpec shipped() {
    std::ifstream file(std::string(PINBALL_TABLES_DIR) + "/abyss_carnival/table.json");
    const std::string json{std::istreambuf_iterator<char>(file), {}};
    std::string error;
    auto spec = pack::loadTable(json, error);
    CHECK(spec.has_value());
    return spec ? std::move(*spec) : pack::TableSpec{};
  }
  void step(const pinball::InputState& input = {}) {
    game.step(input);
    shows.observe(game);
    const pack::BoardItem* item = shows.board().item;
    if (item != nullptr && item->serial != serial) {
      serial = item->serial;
      // The serve's looping line is of no interest here.
      if (std::string_view(item->name.data()) != "ball") {
        said.emplace_back(item->title.data());
      }
    }
  }
  [[nodiscard]] bool drained() const {
    return std::ranges::any_of(game.moments(),
                               [](const pack::Moment& m) { return m.name == "drain"; });
  }
  // Waits out the ball save and loses the ball; stops at the drain's own step.
  void lose(const pinball::InputState& before = {}, const char* raised = nullptr) {
    const auto& elements = game.spec().elements;
    const auto drain = std::ranges::find(elements, pack::Element::Kind::Drain,
                                         &pack::Element::kind);
    for (int i = 0; i < static_cast<int>(25.0 / pack::PackGame::kStepSeconds); ++i) {
      game.placeBall(0, {610, 900}, {});
      step();
    }
    step(before);
    if (raised != nullptr) {
      game.step(before);
      game.raiseMoment(raised, 1'000'000);
      shows.observe(game);
    }
    said.clear();
    for (int i = 0; i < 600; ++i) {
      // Put there once: it takes a moment to roll out of sight.
      if (game.balls().empty() || game.balls()[0].position.y < drain->center.y - 30.0F) {
        game.placeBall(0, drain->center, {0, 100});
      }
      step(before);
      if (drained()) {
        return;
      }
    }
    CHECK(false);
  }
  void wait(double seconds) {
    for (int i = 0; i < static_cast<int>(seconds / pack::PackGame::kStepSeconds); ++i) {
      step();
    }
  }
  pack::PackGame game;
  pack::PackShows shows;
  std::vector<std::string> said;  // The callouts' titles since the drain began.
  std::uint32_t serial = 0;
};

void packCheckAbyssEndOfBall() {
  EndOfBall t;
  for (const int ball : {1, 2}) {
    t.lose();
    t.wait(5.0);
    // The ball that drained, and its bonus after the line that announces it.
    CHECK(t.said.size() >= 2);
    CHECK(t.said.size() >= 2 && t.said[0] == "BALL " + std::to_string(ball) + " DRAINED");
    CHECK(t.said.size() >= 2 && t.said[1].starts_with("BONUS"));
  }
  // The last ball: its bonus runs to the end, and only then is the game over.
  t.lose();
  CHECK(!t.game.gameOver());
  t.wait(3.3);
  CHECK(!t.game.gameOver());
  CHECK(t.said.size() == 2 && t.said[1].starts_with("BONUS"));
  t.wait(0.4);
  CHECK(t.game.gameOver());
  CHECK(t.said.size() == 3 && t.said[2] == "GAME OVER");

  // A super jackpot still up as the last ball drains: the bonus is shown all
  // the same, before the game is over.
  EndOfBall grand;
  for (int ball = 1; ball < 3; ++ball) {
    grand.lose();
    grand.wait(5.0);
  }
  grand.lose({}, "jackpot:super");
  grand.wait(3.7);
  CHECK(grand.game.gameOver());
  CHECK(std::ranges::any_of(grand.said,
                            [](const std::string& s) { return s.starts_with("BONUS"); }));

  // A flipper pressed during it skips the rest; one already held does not.
  EndOfBall skip;
  skip.lose();
  skip.wait(5.0);
  skip.lose();
  skip.wait(5.0);
  skip.lose({.leftFlipper = true});
  skip.step({.leftFlipper = true});
  CHECK(!skip.game.gameOver());
  skip.step({});
  skip.step({.rightFlipper = true});
  CHECK(skip.game.gameOver());

  // Saved in the middle of the count, it is finished after loading.
  EndOfBall saved;
  saved.lose();
  saved.wait(5.0);
  saved.lose();
  saved.wait(5.0);
  saved.lose();
  saved.wait(1.0);
  pack::PackGame loaded(EndOfBall::shipped());
  CHECK(loaded.load(saved.game.save()));
  run(loaded, 2.4);
  CHECK(!loaded.gameOver());
  run(loaded, 0.4);
  CHECK(loaded.gameOver());

  // A tilted last ball forfeits its bonus: the game is over at once.
  EndOfBall tilt;
  tilt.lose();
  tilt.wait(5.0);
  tilt.lose();
  tilt.wait(5.0);
  play(tilt.game);
  for (int i = 0; i < 3; ++i) {
    tilt.step({.nudgeUp = true});
    tilt.step({});
  }
  CHECK(tilt.game.tilted());
  for (int i = 0; i < 600 && !tilt.game.gameOver(); ++i) {
    const auto& elements = tilt.game.spec().elements;
    const Vec2 at = std::ranges::find(elements, pack::Element::Kind::Drain,
                                      &pack::Element::kind)->center;
    if (tilt.game.balls().empty() || tilt.game.balls()[0].position.y < at.y - 30.0F) {
      tilt.game.placeBall(0, at, {0, 100});
    }
    tilt.said.clear();
    tilt.step();
  }
  CHECK(tilt.game.gameOver());
  CHECK(std::ranges::none_of(tilt.said,
                             [](const std::string& s) { return s.starts_with("BONUS"); }));
}

// Reduce motion turns the Ferris wheel at the design's continuousToySpinScale.
void packCheckReducedToySpin() {
  for (const bool reduce : {false, true}) {
    EndOfBall t;
    t.shows.setReduceMotion(reduce);
    const int wheel = t.game.spec().findSprite("ferris_wheel");
    CHECK(wheel >= 0);
    if (wheel < 0) {
      return;
    }
    const auto at = static_cast<std::size_t>(wheel);
    // Degrees turned, as drawn.
    const auto drawn = [&] {
      return t.game.sprite(at).pose.angle * 180.0F / 3.14159265F + t.shows.spriteSpin(at);
    };
    t.wait(0.1);
    const float from = drawn();
    t.wait(5.0);  // At 5 rpm, 150 degrees.
    const float turned = std::fmod(drawn() - from + 720.0F, 360.0F);
    CHECK(std::abs(turned - (reduce ? 52.5F : 150.0F)) < 1.0F);
  }
}

void packCheckMovedBumperKick() {
  pack::PackGame game(load(changed(R"("center": [300,400], "radius": 40)",
                                   R"("center": [300,400], "radius": 40,
  "motion": {"type": "swing", "pivot": [300,500], "from": 90, "to": 90, "period": 4})")));
  run(game, 1.0);
  // It now stands at [400,500]. A ball dropped on top goes back up.
  game.placeBall(0, {400, 440}, {0, 200});
  run(game, 0.1);
  CHECK(game.score() == 100);
  const auto balls = game.balls();
  CHECK(!balls.empty() && std::abs(balls[0].position.x - 400.0F) < 1.0F);
  CHECK(!balls.empty() && balls[0].position.y < 430.0F);
}

void packCheckMovedKickerKick() {
  pack::PackGame game(load(changed(R"("points": [[60,1000],[120,1100]])",
                                   R"("points": [[60,1000],[120,1100]],
  "motion": {"type": "swing", "pivot": [90,1050], "from": 90, "to": 90, "period": 4})")));
  run(game, 1.0);
  // Turned a quarter about its middle; its upper face looks up and left.
  game.placeBall(0, {78.7F, 1031.1F}, {103, 171});
  run(game, 0.1);
  const auto balls = game.balls();
  CHECK(!balls.empty() && balls[0].position.x < 70.0F);
  CHECK(!balls.empty() && balls[0].position.y < 1020.0F);
}

// A 16 bit file holding these samples; mono at 24 kHz unless said.
std::vector<std::uint8_t> wav(std::span<const std::int16_t> samples, std::uint32_t channels = 1,
                              std::uint32_t rate = 24000) {
  std::vector<std::uint8_t> out;
  const auto put = [&out](std::uint32_t v, int bytes) {
    for (int i = 0; i < bytes; ++i) {
      out.push_back(static_cast<std::uint8_t>(v >> (8 * i)));
    }
  };
  // Byte by byte: GCC 13 wrongly warns about inserting a range here.
  const auto name = [&out](std::string_view t) {
    for (const char c : t) {
      out.push_back(static_cast<std::uint8_t>(c));
    }
  };
  const auto data = static_cast<std::uint32_t>(samples.size() * 2);
  name("RIFF");
  put(36 + data, 4);
  name("WAVE");
  name("fmt ");
  put(16, 4);
  put(1, 2);
  put(channels, 2);
  put(rate, 4);
  put(rate * channels * 2, 4);
  put(channels * 2, 2);
  put(16, 2);
  name("data");
  put(data, 4);
  for (const std::int16_t s : samples) {
    put(static_cast<std::uint16_t>(s), 2);
  }
  return out;
}

constexpr std::string_view kMechTable = R"json({
"format": 1, "id": "mech", "title": "Mechanisms",
"width": 600, "height": 1000, "ballDiameter": 22,
"plunger": {"ball": [570, 940]},
"art": {"background": "bg.png", "ball": "ball.png"},
"elements": [
 {"type": "wall", "closed": true, "points": [[5,5],[595,5],[595,995],[5,995]]},
 {"type": "flipper", "id": "left", "button": "left", "pivot": [180,900], "length": 80,
  "baseRadius": 10, "tipRadius": 6, "restDeg": 30, "activeDeg": -30},
 {"type": "drain", "center": [300,980], "size": [560,20]},
 {"type": "rail", "id": "ramp", "radius": 20, "crest": 200, "climb": 900, "maxSpeed": 1200,
  "points": [[100,600],[100,400],[100,200],[300,200]], "altPoints": [[100,600],[100,400],[400,400]]},
 {"type": "spinner", "id": "spin", "center": [500,500], "radius": 20},
 {"type": "oneway", "id": "gate", "points": [[360,700],[440,700]], "pass": [0,-1]},
 {"type": "post", "id": "post", "center": [300,850], "radius": 10, "down": true},
 {"type": "captive", "id": "prism", "radius": 12, "points": [[250,400],[250,340]]},
 {"type": "riser", "id": "wreck", "seconds": 0.5, "points": [[150,650],[250,650],[200,700]]}
],
"sprites": [
 {"id": "bat", "image": "bat.png", "columns": 2, "follow": "left", "pressedFrame": 1,
  "x": 180, "y": 890, "w": 80, "h": 20, "pivot": [180,900], "angle": 30}
],
"rules": [
 {"on": "rail:ramp", "do": [{"score": 100}]},
 {"on": "spin:spin", "do": [{"score": 1}]},
 {"on": "hit:prism", "do": [{"score": 5000}]},
 {"on": "score:6000", "do": [{"raise": "wreck"}]},
 {"on": "up:wreck", "do": [{"score": 7}]}
]
})json";

pack::TableSpec mechanisms() {
  std::string error;
  auto spec = pack::loadTable(kMechTable, error);
  CHECK(error.empty());
  return spec ? std::move(*spec) : pack::TableSpec{};
}

void packCheckRails() {
  pack::PackGame game(mechanisms());
  // A strong shot climbs the ramp and comes off the far end.
  game.placeBall(0, {100, 625}, {0, -900});
  run(game, 0.1);
  CHECK(game.balls().at(0).level == 1);
  run(game, 0.75);
  CHECK(game.balls().at(0).level == 0);
  CHECK(game.balls().at(0).position.x > 250.0F);
  CHECK(game.score() == 100);
  // A weak one rolls back out of the mouth and scores nothing.
  game.placeBall(0, {100, 625}, {0, -350});
  run(game, 0.1);
  CHECK(game.balls().at(0).level == 1);
  run(game, 0.9);
  CHECK(game.balls().at(0).level == 0);
  CHECK(game.balls().at(0).position.y > 580.0F);
  CHECK(game.score() == 100);
  // Diverted, the same shot goes the other way.
  game.setDiverted("ramp", true);
  game.placeBall(0, {100, 625}, {0, -900});
  run(game, 0.55);
  CHECK(game.balls().at(0).position.x > 300.0F);
  CHECK(game.balls().at(0).position.y > 380.0F);

  // One coming up a ramp knocks one rolling back down it; they never overlap.
  pack::PackGame two(mechanisms());
  two.placeBall(0, {100, 625}, {0, -350});
  run(two, 0.45);
  two.placeBall(1, {100, 625}, {0, -900});
  float nearest = 1000.0F;
  for (int i = 0; i < 90; ++i) {
    two.step({});
    const auto first = two.ballAt(0);
    const auto second = two.ballAt(1);
    if (first && second && first->rail >= 0 && second->rail >= 0) {
      nearest = std::min(nearest, std::hypot(first->position.x - second->position.x,
                                             first->position.y - second->position.y));
    }
  }
  CHECK(nearest < 1000.0F);  // They did meet on it.
  CHECK(nearest >= two.spec().ballRadius * 2.0F - 1.0F);
}

void packCheckMechanisms() {
  pack::PackGame game(mechanisms());
  game.placeBall(0, {500, 540}, {0, -700});
  run(game, 1.5);
  const std::uint64_t spun = game.score();
  CHECK(spun >= 2);
  CHECK(game.spinnerAngle(4) > 6.0F);
  // Up through the gate, but not back down through it.
  game.placeBall(0, {400, 760}, {0, -600});
  run(game, 0.12);
  CHECK(game.balls().at(0).position.y < 700.0F);
  run(game, 1.5);
  CHECK(game.balls().at(0).position.y < 700.0F);
  // The post is out of the way until it is raised.
  CHECK(game.isDown("post"));
  game.setDown("post", false);
  game.placeBall(0, {300, 800}, {0, 100});
  run(game, 0.8);
  CHECK(game.balls().at(0).position.y < 850.0F);
  // The prism jumps when struck, scores once, and falls home.
  run(game, 2.0);
  const std::uint64_t before = game.score();
  game.placeBall(0, {250, 440}, {0, -700});
  run(game, 0.12);
  CHECK(game.elementPose(7).offset.y < -5.0F);
  CHECK(game.score() == before + 5000);
  run(game, 1.0);
  CHECK(game.elementPose(7).offset.y > -3.0F);
  // A flipper's picture changes while its button is held.
  CHECK(game.sprite(0).frame == 0);
  InputState held;
  held.leftFlipper = true;
  run(game, 0.2, held);
  CHECK(game.sprite(0).frame == 1);
  CHECK(game.sprite(0).pose.angle < -0.4F);
}

void packCheckStuckBall() {
  pack::PackGame game(mechanisms());
  game.setDown("post", false);
  // Balanced on top of the post: it cannot leave by itself.
  game.placeBall(0, {300, 828.5F}, {});
  run(game, 3.0);
  CHECK(game.balls().at(0).position.y > 820.0F);
  run(game, 4.0);
  CHECK(std::abs(game.balls().at(0).position.x - 300.0F) > 15.0F);
}

void packCheckInterface() {
  // One reference phone, as tools/art/interface/ui.json lays it out.
  const auto design = pack::parseInterface(R"json({"layouts": {"phone": {
    "mode": "portrait_docked", "canvasPt": [402, 874], "scaleFactor": 3,
    "safeInsetsPt": {"top": 62, "bottom": 34, "left": 0, "right": 0},
    "playfieldRectPt": [0, 117, 402, 603],
    "hudStrip": {"rectPx": [0, 186, 1206, 154]},
    "controls": {
      "pause": {"artCenterPx": [1091, 276], "artSizePt": [42, 42], "touchRectPt": [341, 69, 46, 46]},
      "flip_left": {"artCenterPx": [234, 2362], "artSizePt": [118, 66], "angleDeg": 34,
                    "touchRectPt": [19, 754, 118, 66]},
      "launch": {"artCenterPx": [603, 2354], "artSizePt": [66, 66], "touchRectPt": [168, 752, 66, 66]}
    }}}})json");
  CHECK(design.has_value());
  if (!design) {
    return;
  }
  const screen::Surface reference{402, 874, 62, 34, 0, 0};
  const auto same = pack::arrange(*design, reference, screen::Idiom::Touch, 640, 960);
  CHECK(std::abs(same.table.w - 402.0F) < 1.0F && std::abs(same.table.h - 603.0F) < 1.0F);
  CHECK(std::abs(same.control(pack::ControlId::FlipLeft).art.x - 19.0F) < 1.0F);
  // Every other size keeps the table and the controls on the screen.
  for (const screen::Surface s : {screen::Surface{375, 667, 20, 0, 0, 0},
                                  screen::Surface{440, 956, 62, 34, 0, 0},
                                  screen::Surface{507, 1024, 24, 20, 0, 0},
                                  screen::Surface{375, 812, 50, 34, 0, 0},
                                  screen::Surface{390, 844, 47, 34, 0, 0},
                                  screen::Surface{420, 912, 62, 34, 0, 0},
                                  screen::Surface{900, 700, 0, 0, 0, 0}}) {
    for (const float height : {960.0F, 1000.0F, 700.0F}) {
      const auto out = pack::arrange(*design, s, screen::Idiom::Touch, 640, height);
      CHECK(out.table.w > 0.0F && out.table.x >= -0.5F && out.table.y >= -0.5F);
      CHECK(out.table.x + out.table.w <= s.width + 0.5F);
      CHECK(out.table.y + out.table.h <= s.height + 0.5F);
      CHECK(std::abs(out.table.h / out.table.w - height / 640.0F) < 0.01F);
      for (const auto& c : out.controls) {
        if (c.art.w > 0.0F) {
          CHECK(c.touch.w >= 44.0F && c.touch.h >= 44.0F);
          CHECK(c.art.x >= -1.0F && c.art.x + c.art.w <= s.width + 1.0F);
          // The design's flipper picture stands 2 points below an SE's screen.
          CHECK(c.art.y >= -1.0F && c.art.y + c.art.h <= s.height + 2.0F);
        }
      }
    }
  }
  CHECK(!pack::parseInterface("{}").has_value());
}

void packCheckRisers() {
  pack::PackGame game(mechanisms());
  const std::size_t wreck = 8;
  CHECK(game.spec().elements.at(wreck).id == "wreck");
  CHECK(!game.isRaised("wreck"));
  // It waits for a ball resting on its opening, then comes up.
  game.placeBall(0, {200, 665}, {});
  game.raise("wreck");
  game.step({});
  CHECK(game.isRaised("wreck"));
  CHECK(game.riserHeight(wreck) == 0.0F);
  game.placeBall(0, {450, 300}, {});
  run(game, 0.3);
  CHECK(game.riserHeight(wreck) > 0.3F);
  run(game, 0.3);
  CHECK(game.riserHeight(wreck) == 1.0F);
  CHECK(game.score() == 7);
  // Up, it turns a ball away.
  game.placeBall(0, {200, 600}, {0, 600});
  run(game, 0.15);
  CHECK(game.balls().at(0).position.y < 645.0F);
  // Down, the ball rolls over it.
  game.lower("wreck");
  game.placeBall(0, {200, 600}, {0, 600});
  run(game, 0.15);
  CHECK(game.balls().at(0).position.y > 665.0F);
  run(game, 0.6);
  CHECK(game.riserHeight(wreck) == 0.0F);
  // A score reached raises it.
  game.addScore(6000);
  game.placeBall(0, {450, 300}, {});
  run(game, 0.1);
  CHECK(game.isRaised("wreck"));
  game.newGame();
  CHECK(!game.isRaised("wreck"));
}

// A hole that lets out, and a rail that ends, where a riser comes up.
constexpr std::string_view kExitTable = R"json({
"format": 1, "id": "exits", "title": "Exits",
"width": 600, "height": 1000, "ballDiameter": 22,
"plunger": {"ball": [570, 940]},
"art": {"background": "bg.png", "ball": "ball.png"},
"elements": [
 {"type": "wall", "closed": true, "points": [[5,5],[595,5],[595,995],[5,995]]},
 {"type": "flipper", "id": "left", "button": "left", "pivot": [180,900], "length": 80,
  "baseRadius": 10, "tipRadius": 6, "restDeg": 30, "activeDeg": -30},
 {"type": "drain", "center": [300,980], "size": [560,20]},
 {"type": "hole", "id": "cup", "center": [100,200], "radius": 20, "hold": 0.3,
  "exit": [300,500], "exitVelocity": [0,400]},
 {"type": "rail", "id": "ramp", "radius": 20, "crest": 100, "climb": 100, "maxSpeed": 600,
  "points": [[500,700],[500,500],[300,500]]},
 {"type": "riser", "id": "wreck", "center": [300,500], "radius": 25, "seconds": 0.5},
 {"type": "rail", "id": "jump", "radius": 20, "crest": 100, "climb": 100, "maxSpeed": 600,
  "points": [[60,700],[60,300],[100,200]], "into": "cup"}
],
"rules": [
 {"on": "rail:jump", "do": [{"score": 100}]},
 {"on": "enter:cup", "do": [{"score": 10}]}
]
})json";

// A rail may end in a hole, which takes the ball and lets it out as its own.
void packCheckRailIntoHole() {
  std::string error;
  const auto spec = pack::loadTable(kExitTable, error);
  CHECK(error.empty());
  if (!spec) {
    return;
  }
  pack::PackGame game(*spec);
  game.placeBall(0, {60, 710}, {0, -600});
  game.step({});
  CHECK(game.balls().at(0).level == 1);
  game.raise("wreck");
  bool taken = false;
  for (int i = 0; i < 400 && !taken; ++i) {
    game.step({});
    taken = std::ranges::any_of(game.sounds(), [](const std::string& cue) {
      return cue.find("holeIn") != std::string::npos;
    });
  }
  CHECK(taken);
  game.step({});
  // Held in the cup, on its level, and both the rail and the hole have scored.
  CHECK(game.score() == 110);
  CHECK(game.balls().at(0).level == 0);
  CHECK(game.balls().at(0).position.x == 100.0F && game.balls().at(0).position.y == 200.0F);
  // What comes up where the cup lets out waits for the ball, on the rail too.
  CHECK(game.riserHeight(5) == 0.0F);
  run(game, 0.35);
  CHECK(game.balls().at(0).position.x > 290.0F && game.balls().at(0).position.y > 500.0F);
  CHECK(game.score() == 110);
  // Only a hole will do, named once, and not for a rail that can be diverted.
  const auto refused = [](std::string_view from, std::string_view to) {
    std::string text(kExitTable);
    text.replace(text.find(from), from.size(), to);
    std::string why;
    return !pack::loadTable(text, why) && !why.empty();
  };
  CHECK(refused(R"("into": "cup")", R"("into": "nowhere")"));
  CHECK(refused(R"("into": "cup")", R"("into": "wreck")"));
  CHECK(refused(R"("into": "cup")", R"("into": "cup", "altPoints": [[60,700],[60,300]])"));
}

// A ramp that runs on into a wire says each at its own end.
void packCheckRailJoin() {
  std::string text(kExitTable);
  const std::string_view ramp = R"("points": [[500,700],[500,500],[300,500]]})";
  const std::string_view rule = R"({"on": "rail:jump", "do": [{"score": 100}]},)";
  text.replace(text.find(ramp), ramp.size(),
               R"("points": [[500,700],[500,500],[300,500]], "join": "wire", "joinAt": 200})");
  text.replace(text.find(rule), rule.size(),
               R"({"on": "rail:ramp", "do": [{"score": 100}]},
 {"on": "rail:wire", "do": [{"score": 1}]},)");
  std::string error;
  const auto spec = pack::loadTable(text, error);
  CHECK(error.empty());
  if (!spec) {
    return;
  }
  pack::PackGame game(*spec);
  game.placeBall(0, {500, 710}, {0, -600});
  std::vector<std::pair<std::string, float>> said;  // Each, and where the ball was.
  for (int i = 0; i < 400; ++i) {
    game.step({});
    for (const pack::Moment& m : game.moments()) {
      if (m.name.starts_with("rail:")) {
        said.emplace_back(m.name, game.balls().at(0).position.x);
      }
    }
  }
  CHECK(said.size() == 2);
  if (said.size() == 2) {
    CHECK(said[0].first == "rail:ramp" && said[0].second > 480.0F);
    CHECK(said[1].first == "rail:wire" && said[1].second < 320.0F);
  }
  CHECK(game.score() == 101);
}

void packCheckRiserExits() {
  std::string error;
  const auto spec = pack::loadTable(kExitTable, error);
  CHECK(error.empty());
  if (!spec) {
    return;
  }
  constexpr std::size_t kWreck = 5;
  // Held in the cup or carried on the rail, the ball is waited for.
  for (const auto& [from, velocity] : {std::pair{Vec2{100, 200}, Vec2{0, 0}},
                                       std::pair{Vec2{500, 710}, Vec2{0, -500}}}) {
    pack::PackGame game(*spec);
    game.placeBall(0, from, velocity);
    run(game, 0.05);
    game.raise("wreck");
    run(game, 0.2);
    CHECK(game.isRaised("wreck"));
    CHECK(game.riserHeight(kWreck) == 0.0F);
    run(game, 1.6);
    CHECK(game.riserHeight(kWreck) == 1.0F);
  }
  // Already on its way up when the ball drops in: it gives way, and is not
  // there when the ball comes out.
  pack::PackGame game(*spec);
  game.placeBall(0, {450, 300}, {});
  game.raise("wreck");
  run(game, 0.1);
  const float partly = game.riserHeight(kWreck);
  CHECK(partly > 0.0F && partly < 1.0F);
  game.placeBall(0, {100, 200}, {});
  run(game, 0.3);
  CHECK(game.riserHeight(kWreck) < partly + 0.05F);
  run(game, 0.05);
  // Out at the exit speed, straight through where the riser would be.
  CHECK(game.balls().at(0).position.y > 505.0F);
  CHECK(std::abs(game.balls().at(0).position.x - 300.0F) < 1.0F);
  run(game, 0.8);
  CHECK(game.riserHeight(kWreck) == 1.0F);
}

void packCheckSavedGames() {
  // Saved in the middle of things and read into another game, it goes on
  // the same way.
  pack::PackGame first(mechanisms());
  first.addScore(6000);
  run(first, 0.6);
  first.placeBall(0, {450, 300}, {-40, -200});
  run(first, 0.1);
  CHECK(first.ballCount() == 1);
  const std::vector<std::uint8_t> saved = first.save();
  pack::PackGame second(mechanisms());
  CHECK(second.load(saved));
  CHECK(second.score() == first.score());
  CHECK(second.ball() == first.ball());
  CHECK(second.isRaised("wreck") == first.isRaised("wreck"));
  CHECK(second.riserHeight(8) == first.riserHeight(8));
  CHECK(second.save() == saved);
  run(first, 0.5);
  run(second, 0.5);
  CHECK(first.ballCount() == second.ballCount());
  CHECK(std::abs(first.balls().at(0).position.x - second.balls().at(0).position.x) < 2.0F);
  CHECK(std::abs(first.balls().at(0).position.y - second.balls().at(0).position.y) < 2.0F);
  // Anything cut short or altered is refused, and leaves a new game.
  for (std::size_t n = 0; n < saved.size(); n += 7) {
    CHECK(!second.load(std::span(saved).first(n)));
  }
  for (std::size_t n = 0; n < saved.size(); n += 11) {
    std::vector<std::uint8_t> altered = saved;
    altered[n] ^= 0x41U;
    CHECK(!second.load(altered));
  }
  CHECK(second.load(saved));
}

constexpr std::string_view kSpireTable = R"json({
"format": 1, "id": "spire", "title": "Spire", "script": "abyss_carnival",
"width": 640, "height": 960, "ballDiameter": 22,
"plunger": {"ball": [610, 900]},
"art": {"background": "bg.png", "ball": "ball.png"},
"elements": [
 {"type": "wall", "closed": true, "points": [[5,5],[635,5],[635,955],[5,955]]},
 {"type": "flipper", "id": "left", "button": "left", "pivot": [180,860], "length": 80,
  "baseRadius": 10, "tipRadius": 6, "restDeg": 30, "activeDeg": -30},
 {"type": "drain", "center": [300,940], "size": [560,20]},
 {"type": "hole", "id": "hole_maw_lock", "center": [100,200], "radius": 20, "hold": 0.2,
  "exit": [100,300], "exitVelocity": [0,100]},
 {"type": "riser", "id": "rising_kraken_spire", "center": [299,584], "radius": 28,
  "opening": [[341,584],[320,620],[278,620],[257,584],[278,548],[320,548]],
  "seconds": 0.48, "hold": 35, "kick": 620}
],
"sprites": [
 {"id": "spire", "image": "s.png", "columns": 5, "frames": 5, "follow": "rising_kraken_spire",
  "downFrame": 0, "hitFrame": 4, "x": 257, "y": 542, "w": 84, "h": 84}
],
"sounds": [
 {"name": "rising_kraken_spire:rise", "file": "r.wav"},
 {"name": "rising_kraken_spire:hit", "file": "h.wav"},
 {"name": "rising_kraken_spire:lower", "file": "l.wav"},
 {"name": "rising_kraken_spire:super_bonus", "file": "b.wav"}
]
})json";

constexpr std::size_t kSpire = 4;

pack::TableSpec spireTable() {
  std::string error;
  auto spec = pack::loadTable(kSpireTable, error);
  CHECK(error.empty());
  return spec ? std::move(*spec) : pack::TableSpec{};
}

bool heard(const pack::PackGame& game, std::string_view cue) {
  return std::ranges::find(game.sounds(), cue) != game.sounds().end();
}

// Runs until the cue is heard, for no longer than `most` seconds.
bool hears(pack::PackGame& game, std::string_view cue, double most) {
  for (int i = 0; i < static_cast<int>(most / pack::PackGame::kStepSeconds); ++i) {
    game.step({});
    if (heard(game, cue)) {
      return true;
    }
  }
  return false;
}

// One strike on the spire from above; the points it gave.
std::uint64_t slam(pack::PackGame& game) {
  run(game, 0.2);
  const std::uint64_t before = game.score();
  game.placeBall(0, {299, 535}, {0, 500});
  CHECK(hears(game, "bumper:rising_kraken_spire:hit", 0.2));
  return game.score() - before;
}

// The ball is left resting clear of the spire, where nothing scores.
void park(pack::PackGame& game) { game.placeBall(0, {500, 300}, {}); }

void packCheckSpireScore() {
  pack::PackGame game(spireTable());
  run(game, 0.1);
  game.addScore(1'499'999);
  run(game, 0.1);
  CHECK(!game.isRaised("rising_kraken_spire"));
  CHECK(game.sprite(0).visible && game.sprite(0).frame == 0);  // The shut hatch.
  game.addScore(1);
  CHECK(hears(game, "riserUp:rising_kraken_spire:rise", 0.1));
  park(game);
  run(game, 0.6);
  CHECK(game.riserHeight(kSpire) == 1.0F);
  CHECK(game.sprite(0).frame == 3);  // Up and idle, not the hit picture.

  // Thrown back up at the kick's speed, for 1,000,000 and then +1X.
  CHECK(slam(game) == 1'000'000);
  CHECK(game.sprite(0).frame == 4);
  const float y = game.balls().at(0).position.y;
  run(game, 0.05);
  CHECK(game.balls().at(0).position.y < y - 20.0F);
  park(game);
  CHECK(slam(game) == 2'000'000);
  park(game);
  run(game, 10.0);  // The +1X runs out.
  CHECK(slam(game) == 1'000'000);
  for (int i = 0; i < 2; ++i) {
    park(game);
    CHECK(slam(game) == 2'000'000);
  }
  // The sixth: the bonus, and down it goes.
  park(game);
  run(game, 0.2);
  const std::uint64_t before = game.score();
  game.placeBall(0, {299, 535}, {0, 500});
  CHECK(hears(game, "sound:rising_kraken_spire:super_bonus", 0.2));
  CHECK(heard(game, "riserDown:rising_kraken_spire:lower"));
  CHECK(!heard(game, "jackpot"));
  CHECK(game.score() - before == 2'000'000 + 20'000'000);
  CHECK(!game.isRaised("rising_kraken_spire"));
  // Its own points passed 4,500,000 and more without bringing it back.
  park(game);
  run(game, 1.0);
  CHECK(game.riserHeight(kSpire) == 0.0F);
  CHECK(!game.isRaised("rising_kraken_spire"));
  // The next mark does: 1,500,000 and then every 3,000,000.
  const std::uint64_t mark = 1'500'000 + ((game.score() - 1'500'000) / 3'000'000 + 1) * 3'000'000;
  game.addScore(mark - game.score() - 1);
  run(game, 0.1);
  CHECK(!game.isRaised("rising_kraken_spire"));
  game.addScore(1);
  run(game, 0.1);
  CHECK(game.isRaised("rising_kraken_spire"));
}

void packCheckSpireTimeAndMultiball() {
  pack::PackGame game(spireTable());
  run(game, 0.1);
  // A ball just clear of the opening does not hold it down.
  game.placeBall(0, {243, 584}, {});
  game.addScore(1'500'000);
  CHECK(hears(game, "riserUp:rising_kraken_spire:rise", 0.02));
  park(game);
  run(game, 0.6);
  CHECK(game.riserHeight(kSpire) == 1.0F);
  run(game, 34.0);
  CHECK(game.isRaised("rising_kraken_spire"));
  run(game, 1.1);
  CHECK(!game.isRaised("rising_kraken_spire"));
  run(game, 1.0);

  // The third lock starts the Maw multiball, which raises it.
  for (int i = 0; i < 3; ++i) {
    CHECK(!game.isRaised("rising_kraken_spire"));
    game.placeBall(0, {100, 200}, {});
    run(game, 0.1);
    if (i < 2) {
      run(game, 0.3);
      park(game);
    }
  }
  CHECK(game.multiball());
  CHECK(game.isRaised("rising_kraken_spire"));
  // Its time stands still while the multiball lasts.
  game.startMultiball(2);
  for (int i = 0; i < 80 && game.multiball(); ++i) {
    game.saveBall(10.0);
    run(game, 0.5);
  }
  CHECK(game.multiball());
  CHECK(game.isRaised("rising_kraken_spire"));
}

void packCheckSpireSaved() {
  pack::PackGame first(spireTable());
  run(first, 0.1);
  first.addScore(1'500'000);
  park(first);
  run(first, 0.6);
  for (int i = 0; i < 5; ++i) {
    CHECK(slam(first) > 0);
    park(first);
  }
  const std::vector<std::uint8_t> saved = first.save();
  pack::PackGame second(spireTable());
  CHECK(second.load(saved));
  CHECK(second.save() == saved);
  // The sixth hit is still the sixth.
  CHECK(slam(second) > 10'000'000);
  CHECK(!second.isRaised("rising_kraken_spire"));
}

// The script's rules, told of events directly, on a table with its lamps.
pack::TableSpec rulesTable(bool lamps) {
  std::string text = R"json({"format": 1, "id": "rules", "title": "Rules",
"width": 640, "height": 960, "ballDiameter": 22,
"plunger": {"ball": [610, 900]},
"art": {"background": "bg.png", "ball": "ball.png"},
"colors": {"gold": [255,212,50], "cyan": [0,245,255], "lime": [184,255,10],
 "magenta": [255,30,185], "uv": [168,60,255]},
"elements": [
 {"type": "flipper", "id": "left", "button": "left", "pivot": [180,860], "length": 80,
  "baseRadius": 10, "tipRadius": 6, "restDeg": 30, "activeDeg": -30},
 {"type": "drain", "center": [300,940], "size": [560,20]},
 {"type": "sensor", "id": "loop_ferris", "center": [500,200], "radius": 10},
 {"type": "riser", "id": "rising_kraken_spire", "center": [299,584], "radius": 32,
  "seconds": 0.48, "hold": 35, "kick": 620},
 {"type": "spinner", "id": "spinner_starfish", "center": [194,386], "radius": 22}
],
"sprites": [
 {"id": "octopus", "image": "o.png", "columns": 2, "frames": 2, "fps": 0, "x": 0, "y": 0, "w": 20, "h": 20}
],
"lamps": [)json";
  if (lamps) {
    for (const char* id :
         {"lamp_wizard_carnival", "lamp_mode_jelly_rave", "lamp_mode_coral_rush",
          "lamp_mode_ferris_frenzy", "lamp_mode_prism_surge", "lamp_mode_ticket_blitz",
          "lamp_mode_abyss_dive", "lamp_combo_1", "lamp_combo_2", "lamp_combo_3",
          "lamp_voltage_1", "lamp_voltage_2", "lamp_voltage_3", "lamp_ferris_pod_1",
          "lamp_ferris_pod_4", "lamp_mystery_lit", "flasher_top_left", "lamp_roll_left_safe",
          "lamp_shot_maw_lock_arrow", "lamp_drop_jaw_j", "lamp_lock_1", "lamp_shoot_again",
          "lamp_target_ride_r", "lamp_roll_left_combo", "lamp_roll_right_inlane",
          "lamp_roll_left_outlane", "lamp_roll_right_outlane", "lamp_roll_skill_soft",
          "lamp_shot_abyss_ramp_arrow", "lamp_shot_abyss_ramp_pip_1",
          "lamp_shot_abyss_ramp_pip_2", "lamp_shot_ferris_loop_pip_1",
          "lamp_shot_maw_lock_pip_2", "lamp_kickback_ready", "lamp_upper_flip_lit"}) {
      text += std::string(R"({"id": ")") + id +
              R"(", "image": "a.png", "x": 0, "y": 0, "w": 20, "h": 20, "tint": [1,2,3]},)";
    }
    text.pop_back();
  }
  text += "]}";
  std::string error;
  auto spec = pack::loadTable(text, error);
  CHECK(error.empty());
  return spec ? std::move(*spec) : pack::TableSpec{};
}

struct Scripted {
  explicit Scripted(bool lamps = true)
      : game(rulesTable(lamps)), script(pack::makeScript("abyss_carnival")) {
    tell("start");
    tell("ball");
  }
  // What the event scored.
  // How often a moment has been named for the shows since the last step.
  [[nodiscard]] int told(std::string_view moment) const {
    int count = 0;
    for (const auto& m : game.moments()) {
      count += m.name == moment ? 1 : 0;
    }
    return count;
  }
  std::uint64_t tell(std::string_view event) {
    const std::uint64_t before = game.score();
    script->event(game, event);
    script->step(game);
    return game.score() - before;
  }
  void wait(double seconds) {
    for (int i = 0; i < static_cast<int>(seconds / pack::PackGame::kStepSeconds); ++i) {
      game.placeBall(0, {610, 900}, {});
      game.step({});
      script->step(game);
    }
  }
  [[nodiscard]] bool on(std::string_view lamp) const { return game.lampOn(lamp); }
  pack::PackGame game;
  std::unique_ptr<pack::TableScript> script;
};

// A ramp rolled back down and the reef post pay a little.
void packCheckAbyssSmallAwards() {
  std::ifstream file(std::string(PINBALL_TABLES_DIR) + "/abyss_carnival/table.json");
  std::string error;
  auto spec = pack::loadTable(std::string{std::istreambuf_iterator<char>(file), {}}, error);
  CHECK(spec.has_value());
  if (!spec) {
    return;
  }
  spec->script.clear();
  pack::PackGame game(std::move(*spec));
  const auto script = pack::makeScript("abyss_carnival");
  const auto tell = [&](std::string_view event) {
    const std::uint64_t before = game.score();
    script->event(game, event);
    script->step(game);
    return game.score() - before;
  };
  tell("start");
  tell("ball");
  CHECK(tell("back:ramp_tidal_coaster") == 40'000);
  CHECK(std::ranges::any_of(game.moments(), [](const pack::Moment& m) {
    return m.name == "ramp_rollback" && m.points == 40'000;
  }));
  CHECK(tell("hit:post_reef_save") == 25'000);
}

// What the board reads between callouts: the script's state and the values its
// words ask for.
void packCheckAbyssStatus() {
  std::ifstream file(std::string(PINBALL_TABLES_DIR) + "/abyss_carnival/table.json");
  std::string error;
  auto spec = pack::loadTable(std::string{std::istreambuf_iterator<char>(file), {}}, error);
  CHECK(spec.has_value());
  if (!spec) {
    return;
  }
  spec->script.clear();  // The test tells the script itself.
  struct {
    pack::PackGame game;
    std::unique_ptr<pack::TableScript> script;
    void tell(std::string_view event) {
      script->event(game, event);
      script->step(game);
    }
  } t{pack::PackGame(std::move(*spec)), pack::makeScript("abyss_carnival")};
  t.tell("start");
  t.tell("ball");
  pack::LiveValues values;
  const auto said = [&values](std::string_view key) {
    const pack::LiveValue* v = values.find(key);
    return v != nullptr ? v->text : std::string_view();
  };
  CHECK(t.script->status(t.game, values) == "idleTableTelemetry");
  for (int i = 0; i < 3; ++i) {
    t.tell("enter:loop_ferris");
    t.tell("enter:spinner_ferris_orbit");
  }
  values = {};
  CHECK(t.script->status(t.game, values) == "multiballActive");
  CHECK(said("multiball_name") == "FERRIS MB");
  CHECK(said("multiball_short") == "FERRIS");
  CHECK(said("mode_goal") == "FERRIS + RAMPS");
  // The table's words, else the policy's.
  const auto& pres = t.game.spec().presentation;
  CHECK(!pres.status.empty());
  CHECK(std::ranges::any_of(pres.policy.status, [](const pack::StatusLines& l) {
    return l.state == "idleTableTelemetry";
  }));
}

void packCheckAbyssCombos() {
  Scripted t;
  CHECK(t.tell("rail:ramp_abyss_drop") == 200'000);
  CHECK(!t.on("lamp_combo_1"));
  CHECK(t.tell("rail:ramp_tidal_coaster") == 250'000 + 500'000);
  // With the Grand Midway Combo's last shot armed, all three blink.
  CHECK(t.on("lamp_combo_1") && t.on("lamp_combo_2") && t.on("lamp_combo_3"));
  // The third shot of the Grand Midway Combo, into the booth.
  CHECK(t.tell("enter:hole_ticket_booth") == 100'000 + 5'000'000);
  CHECK(t.on("lamp_combo_3"));
  t.wait(6.0);
  CHECK(!t.on("lamp_combo_1"));
  // The starfish spinner is no longer the orbit; the orbit's own loop is, and
  // it opens the combo window.
  CHECK(t.tell("enter:spinner_starfish") == 0);
  CHECK(t.tell("enter:loop_left_orbit") == 50'000);
  CHECK(!t.on("lamp_combo_1"));
  CHECK(t.tell("rail:ramp_abyss_drop") == 200'000 + 500'000);
  t.wait(6.0);
  CHECK(t.tell("enter:loop_ferris") >= 0);
  CHECK(!t.on("lamp_combo_1"));
  CHECK(t.on("lamp_ferris_pod_1") && !t.on("lamp_ferris_pod_4"));
  for (int i = 0; i < 3; ++i) {
    t.tell("enter:spinner_ferris_orbit");
  }
  CHECK(t.told("multiball_start:ferris") > 0);
}

void packCheckAbyssVoltageAndSkill() {
  Scripted t;
  for (int i = 0; i < 6; ++i) {
    t.tell("hit:captive_prism");
  }
  CHECK(t.on("lamp_voltage_3"));
  CHECK(t.tell("rail:ramp_abyss_drop") == 1'000'000);  // At 5X.
  Scripted skill;
  skill.tell("launch");
  skill.tell("enter:roll_skill_blast");
  skill.wait(4.5);
  CHECK(skill.tell("rail:ramp_abyss_drop") == 200'000 + 3'000'000);
}

void packCheckAbyssTicketsAndMystery() {
  Scripted t;
  CHECK(t.on("lamp_mystery_lit"));  // Mode 1 is ready from the start.
  t.tell("enter:hole_ticket_booth");
  CHECK(t.on("lamp_mode_jelly_rave") && !t.on("lamp_mystery_lit"));
  t.tell("hit:target_booth_left");
  CHECK(!t.on("lamp_mystery_lit"));
  t.tell("hit:target_booth_right");
  CHECK(t.on("lamp_mystery_lit"));  // A prize,
  CHECK(t.told("mode_ready") > 0);  // and two hits are a ticket step.
  CHECK(t.game.message().empty());  // The shows say it.
  // One visit collects both.
  CHECK(t.tell("enter:hole_ticket_booth") == 100'000 + 1'000'000);
  CHECK(t.on("lamp_mode_coral_rush") && !t.on("lamp_mystery_lit"));
}

// A ball resting anywhere on the kickback's sensor is thrown back up.
void packCheckAbyssKickback() {
  for (const float y : {788.0F, 800.0F, 812.0F}) {
    Scripted t;
    for (const char* target : {"hit:target_ride_r", "hit:target_ride_i", "hit:target_ride_d",
                               "hit:target_ride_e"}) {
      t.tell(target);
    }
    t.game.placeBall(0, {35, y}, {0, 300});
    t.tell("enter:kickback_left");
    CHECK(t.game.message().empty());
    t.game.step({});
    CHECK(t.game.balls().front().position.y < y - 5.0F);
  }
}

// The bonus multiplier climbs to 10X and stays there.
void packCheckAbyssBonusCap() {
  Scripted t;
  for (int round = 0; round < 8; ++round) {
    for (const char* lane : {"enter:roll_tick_t", "enter:roll_tick_i", "enter:roll_tick_c",
                             "enter:roll_tick_k"}) {
      t.tell(lane);
    }
  }
  pack::LiveValues values;
  (void)t.script->status(t.game, values);
  const pack::LiveValue* const times = values.find("bonus_x");
  CHECK(times != nullptr && times->number == 10);
}

// The design's base points and its end-of-ball bonus.
void packCheckAbyssPoints() {
  Scripted t;
  CHECK(t.tell("hit:sling_left") == 15'000);
  CHECK(t.tell("hit:bumper_jelly_uv") == 50'000);
  CHECK(t.tell("hit:drop_jaw_j") == 60'000);
  CHECK(t.tell("hit:target_ride_r") == 35'000);
  CHECK(t.tell("hit:target_ride_i") == 35'000);
  CHECK(t.tell("hit:target_ride_d") == 35'000);
  CHECK(t.tell("hit:target_ride_e") == 35'000 + 500'000);
  CHECK(t.tell("hit:captive_prism") == 100'000);
  CHECK(!t.on("lamp_roll_left_safe"));
  CHECK(t.tell("enter:roll_left_safe") == 15'000);
  CHECK(t.on("lamp_roll_left_safe"));
  for (const char* lane : {"enter:roll_tick_t", "enter:roll_tick_i", "enter:roll_tick_c"}) {
    CHECK(t.tell(lane) == 15'000);
  }
  CHECK(t.tell("enter:roll_tick_k") == 15'000 + 300'000);
  CHECK(heard(t.game, "multiplier_advance"));
  t.tell("ball");
  CHECK(!t.on("lamp_roll_left_safe"));

  Scripted b;
  b.tell("rail:ramp_abyss_drop");   // A shot: 25,000.
  b.tell("enter:roll_left_safe");   // A rollover: 2,500.
  b.tell("hit:target_booth_left");  // A standup: 5,000.
  b.tell("hit:drop_jaw_j");         // 10,000.
  b.tell("hit:bumper_jelly_uv");    // 1,500.
  b.tell("enter:hole_maw_lock");    // A shot and a lock: 75,000.
  b.tell("hit:rising_kraken_spire");  // 50,000.
  CHECK(b.tell("drain") == 169'000);
}

// Ticket steps and visits to the booth, to start so many modes.
void startModes(Scripted& t, int count) {
  for (int i = 0; i < count; ++i) {
    for (const char* target : {"hit:target_ride_r", "hit:target_ride_i", "hit:target_ride_d",
                               "hit:target_ride_e"}) {
      t.tell(target);
    }
    t.tell("enter:hole_ticket_booth");
  }
}

void packCheckAbyssPrismSurge() {
  Scripted t;
  startModes(t, 4);  // Prism Surge is the fourth.
  CHECK(t.told("mode_start:prism_surge") > 0);
  t.wait(10.0);
  // 120,000 a second off 6,000,000; the step of the start counts too.
  CHECK(t.tell("hit:captive_prism") == 100'000 + 4'799'000);
  t.wait(5.0);  // Again from 8,500,000, not from what was collected.
  CHECK(t.tell("hit:captive_prism") == 100'000 + 7'899'000);
  t.wait(5.0);  // From 11,000,000, at the 2X of two bashes.
  CHECK(t.tell("hit:captive_prism") == 2U * (100'000 + 10'399'000));

  // With its arrow lit the prism is a combo shot, and not otherwise.
  Scripted unlit;
  unlit.tell("rail:ramp_abyss_drop");
  unlit.tell("hit:captive_prism");
  CHECK(!unlit.on("lamp_combo_1"));
  Scripted lit;
  startModes(lit, 4);
  lit.wait(6.0);
  lit.tell("rail:ramp_abyss_drop");
  lit.tell("hit:captive_prism");
  CHECK(lit.on("lamp_combo_1"));
}

void packCheckAbyssMawJackpots() {
  Scripted t;
  CHECK(t.tell("enter:hole_maw_lock") == 500'000);
  t.tell("enter:hole_maw_lock");
  CHECK(t.tell("enter:hole_maw_lock") == 500'000 + 1'000'000);
  // The Maw's own arrow pays, climbs and counts towards the super.
  CHECK(t.tell("enter:hole_maw_lock") == 500'000 + 2'500'000);
  CHECK(t.tell("enter:hole_maw_lock") == 500'000 + 3'250'000);
  CHECK(t.tell("enter:hole_maw_lock") == 500'000 + 4'000'000);
  CHECK(t.tell("enter:hole_maw_lock") == 500'000 + 10'000'000);
}

// Plays on, draining every ball but one, until the multiball is over.
void endMultiball(Scripted& t) {
  for (int i = 0; i < static_cast<int>(30.0 / pack::PackGame::kStepSeconds); ++i) {
    t.game.placeBall(0, {500, 300}, {});
    for (std::size_t slot = 1; slot < pack::kMaxBalls; ++slot) {
      if (t.game.ballAt(slot)) {
        t.game.placeBall(slot, {300, 940}, {});
      }
    }
    t.game.step({});
    t.script->step(t.game);
  }
  CHECK(!t.game.multiball());
  t.tell("multiballEnd");
}

// What the moment of that name told for `event` says it paid; -1 if it was not
// told.
std::int64_t told(Scripted& t, std::string_view event, std::string_view moment) {
  t.game.placeBall(0, {610, 900}, {});
  t.game.step({});  // Forgets the moments before.
  t.tell(event);
  for (const pack::Moment& m : t.game.moments()) {
    if (m.name == moment) {
      return static_cast<std::int64_t>(m.points);
    }
  }
  return -1;
}

// Two modes and a multiball qualify the Showdown, which the booth starts.
void packCheckAbyssShowdownLit() {
  for (const bool multiballFirst : {false, true}) {
    Scripted t;
    int lit = 0;
    const auto run = [&t, &lit](double seconds) {
      for (int i = 0; i < static_cast<int>(seconds / pack::PackGame::kStepSeconds); ++i) {
        t.game.placeBall(0, {500, 300}, {});
        for (std::size_t slot = 1; slot < pack::kMaxBalls; ++slot) {
          if (t.game.ballAt(slot)) {
            t.game.placeBall(slot, {300, 940}, {});
          }
        }
        t.game.step({});
        t.script->step(t.game);
        lit += static_cast<int>(std::ranges::count_if(t.game.moments(), [](const pack::Moment& m) {
          return m.name == "multiball:showdown_lit";
        }));
      }
    };
    const auto lamp = static_cast<std::size_t>(t.game.spec().findLamp("lamp_mystery_lit"));
    const auto gold = [&t, lamp] {
      const pack::LampStyle s = t.game.lampStyle(lamp);
      return t.game.lampState(lamp) == 2 && s.hz == 2.0 && s.coloured && s.colour.red == 255 &&
             s.colour.green == 212 && s.colour.blue == 50;
    };
    const auto multiball = [&t, &run] {
      for (int i = 0; i < 3; ++i) {
        t.tell("enter:hole_maw_lock");
      }
      CHECK(t.game.multiball());
      run(30.0);
      CHECK(!t.game.multiball());
      t.tell("multiballEnd");
      run(0.1);
    };
    if (multiballFirst) {
      multiball();
      startModes(t, 1);
      run(0.1);
      CHECK(lit == 0);
      startModes(t, 1);
      // Told between the game's own steps: still among its moments.
      lit += static_cast<int>(std::ranges::count_if(t.game.moments(), [](const pack::Moment& m) {
        return m.name == "multiball:showdown_lit";
      }));
    } else {
      startModes(t, 2);
      run(0.1);
      CHECK(lit == 0);
      multiball();
    }
    run(60.0);  // The modes run out; nothing starts by itself.
    CHECK(lit == 1);
    CHECK(!t.game.multiball());
    CHECK(gold());

    // A game saved now still has it lit, and does not say so again.
    pack::Archive written;
    t.script->archive(written);
    t.script = pack::makeScript("abyss_carnival");
    pack::Archive read(written.bytes());
    t.script->archive(read);
    CHECK(read.finished());
    run(1.0);
    CHECK(lit == 1);
    CHECK(gold());

    t.tell("enter:hole_ticket_booth");
    CHECK(t.game.multiball());
    run(1.0);
    CHECK(gold());  // All through it.
    CHECK(t.game.lampStyle(lamp).level == 1.0F);
    run(30.0);
    t.tell("multiballEnd");
    run(5.0);
    CHECK(!gold());
    CHECK(lit == 1);
  }
}

// A multiball keeps its own lock and pod lamps bright and holds the other's low.
void packCheckAbyssLockAndPodFocus() {
  const auto level = [](Scripted& t, std::string_view id) {
    return t.game.lampStyle(static_cast<std::size_t>(t.game.spec().findLamp(id))).level;
  };
  Scripted maw;
  for (int i = 0; i < 3; ++i) {
    maw.tell("enter:hole_maw_lock");
  }
  CHECK(maw.game.multiball());
  CHECK(maw.on("lamp_lock_1") && level(maw, "lamp_lock_1") == 1.0F);
  CHECK(level(maw, "lamp_ferris_pod_1") == 0.65F);

  Scripted ferris;
  for (int i = 0; i < 3; ++i) {
    ferris.tell("enter:loop_ferris");
  }
  CHECK(ferris.game.multiball());
  CHECK(level(ferris, "lamp_lock_1") == 0.65F);
  CHECK(level(ferris, "lamp_ferris_pod_1") == 1.0F);

  Scripted show;
  startModes(show, 3);
  for (int i = 0; i < 3; ++i) {
    show.tell("enter:hole_maw_lock");
  }
  endMultiball(show);
  show.tell("enter:hole_ticket_booth");
  CHECK(show.game.multiball());
  CHECK(level(show, "lamp_lock_1") == 0.65F);
  CHECK(level(show, "lamp_ferris_pod_1") == 0.65F);
}

// The dark collar round a lit shot arrow (presentation.lampRendering).
void packCheckAbyssArrowCollar() {
  const pack::TableSpec spec = EndOfBall::shipped();
  const pack::Presentation& p = spec.presentation;
  CHECK(p.arrowCollarPx == 2.5F);
  CHECK(p.arrowCollar.red == 3 && p.arrowCollar.green == 7 && p.arrowCollar.blue == 20);
  CHECK(p.arrowCollarAlpha == 0.78F);
}

// A ball falling anywhere across the opening under the flippers is noticed at
// once, on every table (the sensor spans the whole opening).
// ui.json hudBehavior.scoreCountUp: the time and the swell by how far behind
// the number shown is, from that number, which changes five times a second at
// the most and goes all the way when little is left; and at once when the
// ball's count ends.
void packCheckScoreCountUp() {
  std::ifstream file(std::string(PINBALL_TABLES_DIR) + "/interface/ui.json");
  const std::string ui{std::istreambuf_iterator<char>(file), {}};
  const auto design = pack::parseInterface(ui, "");
  CHECK(design.has_value());
  if (!design) {
    return;
  }
  const pack::CountUp& how = design->countUp;
  CHECK(how.every == 0.2F && how.snap == 50'000.0);
  constexpr double kFrame = 1.0 / 60.0;
  const std::array<std::pair<std::uint64_t, int>, 3> sizes{
      {{99'999, 11}, {999'999, 21}, {5'000'000, 32}}};
  const std::array<float, 3> peaks{1.07F, 1.17F, 1.26F};
  for (std::size_t i = 0; i < sizes.size(); ++i) {
    const auto [points, frames] = sizes[i];
    pack::ScoreRoll roll;
    roll.advance(points, kFrame, false, false, how);
    CHECK(roll.shown() > 0 && roll.shown() <= points);
    CHECK(roll.scale() > 1.0F && roll.scale() <= peaks[i]);
    CHECK(roll.scale() > peaks[i] - (peaks[i] - 1.0F) * 0.4F);
    int taken = 1;
    int changes = 1;
    int still = 0;  // Frames since the last change.
    while ((roll.shown() != points || roll.scale() > 1.0F) && taken < 100) {
      const std::uint64_t was = roll.shown();
      roll.advance(points, kFrame, false, false, how);
      ++taken;
      ++still;
      if (roll.shown() != was) {
        CHECK(roll.shown() > was && still >= 12);
        still = 0;
        ++changes;
      }
    }
    CHECK(taken <= frames && taken >= frames - 4);
    CHECK(changes == static_cast<int>(i) + 1);
    CHECK(roll.shown() == points && roll.scale() == 1.0F);
  }
  // A second award counts on from the number shown.
  pack::ScoreRoll roll;
  roll.advance(2'000'000, kFrame, false, false, how);
  const std::uint64_t seen = roll.shown();
  roll.advance(2'000'100, kFrame, false, false, how);
  CHECK(roll.shown() >= seen && roll.shown() < 2'000'100);
  roll.advance(2'000'100, kFrame, true, false, how);
  CHECK(roll.shown() == 2'000'100 && roll.scale() == 1.0F);
  roll.advance(3'000'000, kFrame, false, true, how);
  CHECK(roll.shown() == 3'000'000 && roll.scale() == 1.0F);
  roll.advance(0, kFrame, false, false, how);
  CHECK(roll.shown() == 0);
}

void packCheckDrainSpansTheOpening() {
  struct Opening {
    const char* table;
    float left;  // The walls that end each side of it (layout.json).
    float right;
    float floor;
  };
  for (const Opening& o : {Opening{"abyss_carnival", 254, 344, 954},
                           Opening{"molten_sugar_kingdom", 322, 444, 956},
                           Opening{"neon_monster_jam", 216, 312, 977}}) {
    std::ifstream file(std::string(PINBALL_TABLES_DIR) + "/" + o.table + "/table.json");
    const std::string json{std::istreambuf_iterator<char>(file), {}};
    std::string error;
    const auto spec = pack::loadTable(json, error);
    CHECK(spec.has_value());
    if (!spec) {
      continue;
    }
    const float edge = spec->ballRadius + 1.0F;
    const float span = o.right - o.left - 2.0F * edge;
    constexpr int kDrops = 17;
    for (int i = 0; i < kDrops; ++i) {
      const float x = o.left + edge + span * static_cast<float>(i) / (kDrops - 1);
      pack::PackGame game(*spec);
      game.step({});
      game.placeBall(0, {x, o.floor - 40.0F}, {0, 100});
      int steps = 0;
      const auto lost = [&game] {
        return std::ranges::any_of(game.moments(), [](const pack::Moment& m) {
          return m.name == "drain" || m.name == "ball_save";
        });
      };
      for (; steps < static_cast<int>(0.4 / pack::PackGame::kStepSeconds) && !lost(); ++steps) {
        game.step({});
      }
      if (!lost()) {
        std::fprintf(stderr, "%s: ball dropped at x %.1f not noticed\n", o.table,
                     static_cast<double>(x));
      }
      CHECK(lost());
    }
  }
}

// The chime greets a new table, once; the attract show on Game Over is silent.
void packCheckAbyssChimeAndAttract() {
  pack::PackGame game(EndOfBall::shipped());
  pack::PackShows shows;
  game.step({});
  shows.observe(game);
  const auto chimes = [&game, &shows] {
    return std::ranges::count_if(shows.sounds(), [&game](int sound) {
      return game.spec().sounds[static_cast<std::size_t>(sound)].file.starts_with(
          "sfx_attract_chime");
    });
  };
  CHECK(chimes() == 1);
  for (const pack::Show& show : game.spec().shows) {
    if (std::ranges::find(show.triggers, "attract") != show.triggers.end()) {
      CHECK(std::ranges::none_of(show.tracks, [](const pack::Track& t) {
        return t.kind == pack::Track::Kind::Sound;
      }));
    }
  }
}

// Every moment whose text shows {points} is told an amount.
void packCheckAbyssToldAmounts() {
  Scripted maw;
  maw.tell("enter:hole_maw_lock");
  maw.tell("enter:hole_maw_lock");
  CHECK(told(maw, "enter:hole_maw_lock", "multiball_start:maw") == 1'000'000);
  maw.tell("enter:hole_maw_lock");
  maw.tell("enter:hole_maw_lock");
  CHECK(told(maw, "enter:hole_maw_lock", "super_lit:maw") == 10'000'000);

  Scripted ferris;
  ferris.tell("enter:loop_ferris");
  ferris.tell("enter:loop_ferris");
  CHECK(told(ferris, "enter:loop_ferris", "multiball_start:ferris") == 1'000'000);

  Scripted rave;
  startModes(rave, 1);
  CHECK(told(rave, "hit:bumper_jelly_uv", "mode_step:jelly_rave") == 250'000);
  for (int i = 0; i < 10; ++i) {
    rave.tell("hit:bumper_jelly_uv");
  }
  CHECK(told(rave, "hit:bumper_jelly_uv", "mode_lit:jelly_rave") == 6'000'000);

  Scripted blitz;
  startModes(blitz, 6);  // One visit goes on the extra ball of the fourth mode.
  CHECK(told(blitz, "hit:target_ride_r", "mode_step:ticket_blitz") == 35'000);
  CHECK(blitz.tell("spin:spinner_starfish") == 125'000 + 25'000);  // One standup lit.

  Scripted dive;
  startModes(dive, 7);
  CHECK(told(dive, "rail:ramp_abyss_drop", "mode_step:abyss_dive") == 750'000);
  CHECK(told(dive, "enter:hole_maw_lock", "mode_step:abyss_dive") == 750'000);
  CHECK(told(dive, "rail:ramp_tidal_coaster", "mode_step:abyss_dive") == 750'000);

  Scripted show;
  startModes(show, 3);
  for (int i = 0; i < 3; ++i) {
    show.tell("enter:hole_maw_lock");
  }
  endMultiball(show);
  // The Showdown's start is paid flat; it doubles what follows.
  const std::uint64_t before = show.game.score();
  CHECK(told(show, "enter:hole_ticket_booth", "multiball_start:showdown") == 2'000'000);
  CHECK(show.game.score() - before == 100'000 + 2'000'000);
  CHECK(show.tell("rail:ramp_tidal_coaster") >= 2U * (250'000 + 4'500'000));

  Scripted wizard;
  startModes(wizard, 7);
  for (int i = 0; i < 3; ++i) {
    wizard.tell("enter:hole_maw_lock");
  }
  endMultiball(wizard);
  wizard.wait(45.0);
  for (int i = 0; i < 4; ++i) {
    wizard.tell("enter:loop_ferris");
  }
  endMultiball(wizard);
  CHECK(told(wizard, "enter:hole_ticket_booth", "mode_start:wizard") == 2'500'000);
  wizard.tell("enter:hole_maw_lock");
  wizard.tell("enter:hole_maw_lock");
  CHECK(told(wizard, "enter:hole_maw_lock", "super_lit:wizard") == 20'000'000);
  wizard.tell("enter:hole_maw_lock");  // The first super.
  for (int i = 0; i < 3; ++i) {
    wizard.tell("rail:ramp_tidal_coaster");
  }
  // A lap pays 10,000,000, not the super just collected.
  CHECK(told(wizard, "enter:hole_maw_lock", "wizard:victory") == 10'000'000);
  // The board's readout has a state of its own for the untimed laps.
  pack::LiveValues values;
  CHECK(wizard.script->status(wizard.game, values) == "wizardVictoryActive");
  CHECK(values.find("seconds") == nullptr);
}

void packCheckAbyssWizardAndCheer() {
  Scripted t;
  t.tell("enter:roll_tick_t");
  startModes(t, 7);  // One visit goes on the extra ball of the fourth mode.
  for (int i = 0; i < 3; ++i) {
    t.tell("enter:hole_maw_lock");
  }
  // A multiball's start award is no jackpot: the Ringmaster stays idle.
  CHECK(t.game.sprite(0).frame == 0);
  endMultiball(t);
  t.wait(45.0);  // Ferris Frenzy ends, so the loop lights pods again.
  for (int i = 0; i < 4; ++i) {
    t.tell("enter:loop_ferris");
  }
  CHECK(t.told("multiball_start:ferris") > 0);
  t.tell("rail:ramp_tidal_coaster");
  CHECK(t.game.sprite(0).frame == 1);  // A Sky-Wheel Jackpot.
  t.wait(1.6);
  CHECK(t.game.sprite(0).frame == 0);
  endMultiball(t);
  t.tell("enter:hole_ticket_booth");
  CHECK(t.told("mode_start:wizard") > 0);
  t.wait(3.0);
  CHECK(t.game.sprite(0).frame == 1);  // Held for the whole Finale.
  CHECK(t.on("lamp_shot_maw_lock_arrow"));
  CHECK(t.tell("enter:hole_maw_lock") >= 500'000 + 5'000'000);
  CHECK(t.told("jackpot:wizard") > 0);
  // Two Grand Super Jackpots stop the clock: the laps outlast the minute and
  // end with the last ball.
  for (const int ramps : {2, 3}) {
    for (int i = 0; i < ramps; ++i) {
      t.tell("rail:ramp_tidal_coaster");
    }
    t.tell("enter:hole_maw_lock");
    CHECK(t.told("jackpot:wizard_super") > 0);
  }
  t.wait(70.0);
  CHECK(t.game.sprite(0).frame == 1);
  endMultiball(t);
  t.wait(2.0);
  CHECK(t.game.sprite(0).frame == 0);
}

void packCheckAbyssLowerLanes() {
  Scripted t;
  t.tell("enter:roll_left_combo");
  t.tell("enter:roll_left_safe");
  CHECK(t.tell("enter:roll_right_inlane") == 15'000 + 250'000);  // Reef Surge.
  CHECK(!t.on("lamp_roll_left_combo") && !t.on("lamp_roll_right_inlane"));
  CHECK(t.tell("rail:ramp_abyss_drop") == 400'000);  // The next shot, doubled,
  t.wait(6.0);
  CHECK(t.tell("rail:ramp_abyss_drop") == 200'000);  // and only that one.

  // The Ferris loop is one of the six: its Frenzy pod is doubled, and the
  // surge does not carry to the shot after.
  Scripted ferris;
  startModes(ferris, 3);  // Ferris Frenzy.
  ferris.wait(6.0);
  const auto surge = [&ferris] {
    for (const char* lane : {"enter:roll_left_combo", "enter:roll_left_safe",
                             "enter:roll_right_inlane"}) {
      ferris.tell(lane);
    }
  };
  surge();
  CHECK(ferris.tell("enter:loop_ferris") == 2'500'000);
  ferris.wait(6.0);
  // As much as with no surge at all (Coral Rush, still running, pays too).
  Scripted even;
  startModes(even, 3);
  even.wait(6.0);
  even.tell("enter:loop_ferris");
  even.wait(6.0);
  CHECK(ferris.tell("rail:ramp_abyss_drop") == even.tell("rail:ramp_abyss_drop"));
  // With no pod to pay, the Ferris shot is still the next shot.
  Scripted plain;
  for (const char* lane : {"enter:roll_left_combo", "enter:roll_left_safe",
                           "enter:roll_right_inlane"}) {
    plain.tell(lane);
  }
  plain.tell("enter:loop_ferris");
  plain.wait(6.0);
  // A loop that pays nothing leaves the Surge for a shot that does.
  CHECK(plain.tell("rail:ramp_abyss_drop") == 400'000);

  // A lit lane moves with the flippers.
  t.tell("enter:roll_left_outlane");
  t.tell("flip:right");
  CHECK(!t.on("lamp_roll_left_outlane") && t.on("lamp_roll_left_combo"));
  t.tell("flip:left");
  CHECK(t.on("lamp_roll_left_outlane"));

  // All five: the outlanes, then the inlanes.
  t.tell("enter:roll_right_outlane");
  t.tell("enter:roll_left_combo");
  t.tell("enter:roll_left_safe");
  CHECK(t.tell("enter:roll_right_inlane") == 15'000 + 250'000 + 500'000);
  CHECK(!t.on("lamp_roll_left_outlane") && !t.on("lamp_roll_right_outlane"));
}

void packCheckAbyssVoltageTimeAndJaw() {
  Scripted t;
  for (int i = 0; i < 6; ++i) {
    t.tell("hit:captive_prism");
  }
  t.wait(15.0);
  t.tell("hit:captive_prism");  // 5 s left, and 8 more.
  t.wait(12.0);
  CHECK(t.on("lamp_voltage_3"));
  t.wait(2.0);
  CHECK(!t.on("lamp_voltage_1"));
  for (int i = 0; i < 6; ++i) {
    t.tell("hit:captive_prism");
  }
  t.tell("hit:captive_prism");  // Never past 20 s.
  t.wait(20.5);
  CHECK(!t.on("lamp_voltage_1"));

  // The bank's lamps: open from the start, up after a lock, and down through
  // the Maw multiball.
  Scripted jaw;
  CHECK(jaw.on("lamp_drop_jaw_j") && jaw.on("lamp_lock_1"));
  jaw.tell("enter:hole_maw_lock");
  const auto drop = static_cast<std::size_t>(jaw.game.spec().findLamp("lamp_drop_jaw_j"));
  CHECK(jaw.game.lampState(drop) == 1);  // Standing again.
  jaw.tell("enter:hole_maw_lock");
  jaw.tell("enter:hole_maw_lock");
  CHECK(jaw.game.multiball());
  // In the multiball it is steady, at the dots' brightness.
  CHECK(jaw.game.lampState(drop) == 1 && jaw.game.lampStyle(drop).level == 0.65F);
  jaw.tell("enter:hole_maw_lock");
  CHECK(jaw.game.lampState(drop) == 1);
}

// A half turn of a spinner is 15,000.
void packCheckAbyssSpinner() {
  Scripted t;
  t.game.placeBall(0, {194, 430}, {0, -1500});
  const std::uint64_t before = t.game.score();
  for (int i = 0; i < 600; ++i) {
    t.game.step({});
    int turns = 0;
    for (const pack::Moment& moment : t.game.moments()) {
      turns += moment.name == "spin:spinner_starfish" ? 1 : 0;
    }
    for (; turns > 0; --turns) {
      t.script->event(t.game, "spin:spinner_starfish");
    }
    t.script->step(t.game);
  }
  const float angle = t.game.spinnerAngle(4);
  CHECK(angle > 3.2F);  // At least one half turn.
  CHECK(t.game.score() - before == 15'000U * static_cast<std::uint64_t>(angle / 3.14159265F));
}

void packCheckAbyssTiltWarning() {
  Scripted t;
  InputState nudge;
  nudge.nudgeUp = true;
  t.game.step(nudge);
  t.script->step(t.game);
  CHECK(t.game.message().empty());  // The warning is the shows' to say.
}

void packCheckSpireLamps() {
  Scripted t;
  pack::PackLights lights;
  lights.observe(t.game);
  const auto wait = [&](double seconds) {
    for (int i = 0; i < static_cast<int>(seconds / pack::PackGame::kStepSeconds); ++i) {
      t.wait(pack::PackGame::kStepSeconds * 1.5);
      lights.observe(t.game);
    }
  };
  constexpr std::size_t kWizard = 0;
  constexpr std::size_t kFirstMode = 1;
  t.game.addScore(1'500'000);
  t.wait(0.6);
  lights.observe(t.game);
  CHECK(t.game.lampRun(kFirstMode).on && !t.game.lampRun(kWizard).on);
  CHECK(!t.game.lampRun(kFirstMode).urgent);
  // No lamp of the chase comes on more than the chase limit allows.
  const auto onsets = [&](std::size_t lamp, double seconds) {
    int count = 0;
    bool was = lights.look(lamp).level > 0.5F;
    for (int i = 0; i < static_cast<int>(seconds / pack::PackGame::kStepSeconds); ++i) {
      wait(pack::PackGame::kStepSeconds);
      const bool now = lights.look(lamp).level > 0.5F;
      count += now && !was ? 1 : 0;
      was = now;
    }
    return count;
  };
  CHECK(onsets(kFirstMode, 4.0) <= 10);
  // A hit flashes all seven white, and a second one soon after does not.
  t.tell("hit:rising_kraken_spire");
  t.game.step({});
  t.script->step(t.game);
  lights.observe(t.game);
  for (std::size_t i = kWizard; i <= 6; ++i) {
    CHECK(lights.look(i).level == 1.0F && lights.look(i).blue == 255 && lights.look(i).red == 255);
  }
  wait(0.3);
  t.tell("hit:rising_kraken_spire");
  wait(pack::PackGame::kStepSeconds);
  CHECK(lights.look(kWizard).red != 255);
  // Its time running out.
  wait(29.0);
  CHECK(t.game.lampRun(kFirstMode).urgent);
  CHECK(onsets(kFirstMode, 2.0) <= 5);
  // Down again: the lamps' own states.
  wait(8.0);
  CHECK(!t.game.lampRun(kFirstMode).on);
  CHECK(lights.look(kFirstMode).level == 0.0F && lights.look(kFirstMode).red == 1);
}

void packCheckReducedMotionLamps() {
  Scripted t;
  pack::PackLights lights;
  lights.setReduceMotion(true);
  lights.observe(t.game);
  t.game.addScore(1'500'000);
  t.wait(0.6);  // The script starts the chase; after this the test has the lamps.
  t.game.setLamp("lamp_combo_1", 2);
  constexpr std::size_t kFirstMode = 1;
  constexpr std::size_t kCombo = 7;
  constexpr std::size_t kFlasher = 16;
  float most = 0.0F;  // The largest change of any lamp in a step.
  std::array<float, 17> last{};  // The lamps up to the flasher.
  int flashes = 0;  // Times the flasher starts to light.
  bool rising = false;
  for (int i = 0; i < 600; ++i) {
    // A flasher and a lamp switched on and off five times a second.
    if (i % 12 == 0) {
      const int on = (i / 12) % 2;
      t.game.setLamp("flasher_top_left", on);
      t.game.setLamp("lamp_mystery_lit", on);
    }
    if (i == 300) {
      t.game.flashLamp("lamp_mode_jelly_rave");
    }
    t.game.step({});
    lights.observe(t.game);
    for (std::size_t lamp = 0; lamp < last.size(); ++lamp) {
      const float level = lights.look(lamp).level;
      most = i > 0 ? std::max(most, std::abs(level - last[lamp])) : 0.0F;
      last[lamp] = level;
    }
    const bool up = lights.look(kFlasher).level > 0.05F;
    flashes += up && !rising ? 1 : 0;
    rising = up;
    // The toggled lamp holds steady once it is up.
    CHECK(i < 60 || lights.look(15).level == 1.0F);
  }
  CHECK(most <= 1.0F / 20.0F);
  CHECK(lights.look(kCombo).level > 0.4F);
  CHECK(flashes >= 1 && flashes <= 5);  // Once in 150 steps at the most.
  CHECK(lights.look(kFirstMode).level == 1.0F);  // The chase, held.
}

// Blinks at the design's rates and in its colours.
void packCheckAbyssLampStyles() {
  Scripted t;
  const auto style = [&t](std::string_view id) {
    return t.game.lampStyle(static_cast<std::size_t>(t.game.spec().findLamp(id)));
  };
  const auto gold = [](const pack::LampStyle& s) {
    return s.coloured && s.colour.red == 255 && s.colour.green == 212 && s.colour.blue == 50;
  };
  const pack::LampStyle guide = style("lamp_roll_skill_soft");
  CHECK(guide.hz == 1.2 && guide.smooth && gold(guide));
  // A mode ready is slow and uv; running, its lamp is fast.
  for (const char* letter : {"r", "i", "d", "e"}) {
    t.tell(std::string("hit:target_ride_") + letter);
  }
  CHECK(style("lamp_mystery_lit").hz == 1.2 && style("lamp_mystery_lit").colour.red == 168);
  CHECK(style("lamp_mode_jelly_rave").hz == 1.2);
  // A prize as well: a magenta pulse.
  t.tell("hit:target_booth_left");
  t.tell("hit:target_booth_right");
  const pack::LampStyle prize = style("lamp_mystery_lit");
  CHECK(prize.hz == 1.2 && prize.smooth && prize.colour.green == 30);
  t.tell("enter:hole_ticket_booth");
  CHECK(style("lamp_mode_jelly_rave").hz == 2.0);
  // Solid lamps are left as they are.
  CHECK(style("lamp_mystery_lit").hz == 0.0 && !style("lamp_mystery_lit").coloured);
}

// The relit kickback's blink, the upper flipper's hold, the pips and the
// lower lanes' moments.
void packCheckAbyssDesignerAnswers() {
  Scripted t;
  const auto lamp = [&t](std::string_view id) {
    return static_cast<std::size_t>(t.game.spec().findLamp(id));
  };
  const auto state = [&](std::string_view id) { return t.game.lampState(lamp(id)); };
  CHECK(state("lamp_kickback_ready") == 1);
  t.tell("enter:kickback_left");
  for (const char* letter : {"r", "i", "d", "e"}) {
    t.tell(std::string("hit:target_ride_") + letter);
  }
  CHECK(state("lamp_kickback_ready") == 2);
  CHECK(t.game.lampStyle(lamp("lamp_kickback_ready")).hz == 1.2);
  t.wait(4.1);
  CHECK(state("lamp_kickback_ready") == 1);

  CHECK(state("lamp_upper_flip_lit") == 0);
  t.tell("enter:hole_geyser_vuk");
  t.wait(3.4);
  CHECK(state("lamp_upper_flip_lit") == 1);
  t.wait(0.2);
  CHECK(state("lamp_upper_flip_lit") == 0);

  // Two locks: the next one starts the multiball.
  CHECK(state("lamp_shot_maw_lock_pip_2") == 0);
  t.tell("enter:hole_maw_lock");
  t.tell("enter:hole_maw_lock");
  CHECK(state("lamp_shot_maw_lock_pip_2") == 2);

  Scripted lanes;
  CHECK(lanes.game.lampState(static_cast<std::size_t>(
            lanes.game.spec().findLamp("lamp_shot_abyss_ramp_pip_1"))) == 0);
  const auto pip = [&lanes](std::string_view id) {
    return lanes.game.lampState(static_cast<std::size_t>(lanes.game.spec().findLamp(id)));
  };
  const auto moment = [&lanes](std::string_view name) {
    return std::ranges::any_of(lanes.game.moments(),
                               [name](const pack::Moment& m) { return m.name == name; });
  };
  lanes.game.step({});
  lanes.tell("enter:roll_left_combo");
  lanes.tell("enter:roll_left_safe");
  lanes.tell("enter:roll_right_inlane");
  CHECK(moment("lanes:reef_surge"));
  // Reef Surge doubles the next shot on all six pip lanes.
  CHECK(pip("lamp_shot_abyss_ramp_pip_1") == 1 && pip("lamp_shot_ferris_loop_pip_1") == 1);
  for (const char* id : {"left_outlane", "right_outlane", "left_combo", "left_safe",
                         "right_inlane"}) {
    lanes.tell(std::string("enter:roll_") + id);
  }
  CHECK(moment("lanes:trench_sweep"));
}

// A styled lamp is drawn so: the rate, the swell, the colour, and no faster
// than the blink limit.
void packCheckStyledLampLooks() {
  Scripted t;
  pack::PackGame game(rulesTable(true));
  constexpr std::size_t kCombo = 7;
  const auto rises = [&game](const pack::LampStyle& style, bool soft) {
    game.setLamp("lamp_combo_1", 2);
    game.styleLamp("lamp_combo_1", style);
    pack::PackLights lights;
    lights.setReduceMotion(soft);
    int count = 0;
    bool was = false;
    float most = 0.0F;
    float last = 0.0F;
    for (int i = 0; i < 1200; ++i) {  // Ten seconds.
      game.step({});
      lights.observe(game);
      const float level = lights.look(kCombo).level;
      const bool now = level > 0.7F;
      count += now && !was ? 1 : 0;
      was = now;
      most = i > 0 ? std::max(most, std::abs(level - last)) : 0.0F;
      last = level;
    }
    CHECK(lights.look(kCombo).red == (style.coloured ? style.colour.red : 1));
    CHECK(!(soft || style.smooth) || most < 0.05F);
    return count;
  };
  const auto near = [](int count, int want) { return count >= want - 1 && count <= want + 1; };
  CHECK(near(rises({1.2, false, false, {}}, false), 12));
  CHECK(near(rises({1.4, true, false, {}}, false), 14));
  CHECK(near(rises({2.0, false, true, {200, 1, 1}}, false), 20));
  CHECK(near(rises({9.0, false, false, {}}, false), 20));  // Held to the limit.
  CHECK(rises({2.0, false, false, {}}, true) <= 9);        // Breathes.
}

// The design's answers: what Abyssal Dive and Reef Surge pay, the booth's
// gold, the short names, and nothing said of nothing left.
void packCheckAbyssRuleAnswers() {
  // Each of the four Dive arrows pays 750,000 besides the shot itself.
  Scripted dive;
  startModes(dive, 7);
  dive.wait(36.0);  // The others run out.
  for (const auto& [event, shot] :
       {std::pair<const char*, std::uint64_t>{"rail:ramp_abyss_drop", 200'000},
        {"enter:hole_maw_lock", 500'000},
        {"rail:ramp_tidal_coaster", 250'000}}) {
    dive.wait(0.1);
    const std::uint64_t paid = dive.tell(event);
    CHECK(paid >= shot + 750'000);
  }
  CHECK(dive.tell("enter:loop_ferris") >= 750'000 + 8'000'000);

  // A Ferris loop that pays nothing leaves Reef Surge for the next shot.
  Scripted reef;
  reef.tell("enter:roll_left_combo");
  reef.tell("enter:roll_left_safe");
  reef.tell("enter:roll_right_inlane");
  CHECK(reef.tell("enter:loop_ferris") == 0);
  CHECK(reef.tell("rail:ramp_abyss_drop") == 400'000 + 500'000);  // Doubled, and a combo.

  // The booth's arrow is gold while it would finish the Grand Midway Combo.
  Scripted grand;
  const auto booth = [&grand] {
    return grand.game.lampStyle(
        static_cast<std::size_t>(grand.game.spec().findLamp("lamp_mystery_lit")));
  };
  grand.tell("enter:hole_ticket_booth");  // Takes the mode ready from the start.
  grand.wait(6.0);
  grand.tell("rail:ramp_abyss_drop");
  CHECK(!grand.on("lamp_mystery_lit"));
  grand.tell("rail:ramp_tidal_coaster");
  CHECK(grand.on("lamp_mystery_lit"));
  CHECK(booth().colour.red == 255 && booth().colour.green == 212 && booth().hz == 2.0);
  grand.wait(6.0);
  CHECK(!grand.on("lamp_mystery_lit"));

  // The shows' names.
  Scripted names;
  startModes(names, 1);
  CHECK(names.told("mode_start:jelly_rave") > 0);
  startModes(names, 1);
  CHECK(names.told("mode_start:coral_rush") > 0);

  // The sixth slam of the tower is the super bonus's to announce.
  Scripted tower;
  tower.game.addScore(1'500'000);
  tower.wait(1.0);
  for (int i = 1; i <= 6; ++i) {
    tower.tell("hit:rising_kraken_spire");
    CHECK(tower.game.eventMuted() == (i == 6));
    tower.game.step({});
    tower.wait(0.1);
  }
  // And the third pod the multiball's.
  Scripted pods;
  for (int i = 0; i < 2; ++i) {
    CHECK(told(pods, "enter:loop_ferris", "pod:lit") >= 0);
  }
  CHECK(told(pods, "enter:loop_ferris", "pod:lit") == -1);
}

// In a multiball the board stays lit (rules.multiballLampFocus): the other
// dots hold 65%, the jackpot arrows blink at full.
void packCheckAbyssLampFocus() {
  for (const bool soft : {false, true}) {
    Scripted t;
    for (int i = 0; i < 3; ++i) {
      t.tell("enter:hole_maw_lock");
    }
    CHECK(t.game.multiball());
    t.tell("hit:target_ride_r");
    pack::PackLights lights;
    lights.setReduceMotion(soft);
    const auto lamp = [&t](std::string_view id) {
      return static_cast<std::size_t>(t.game.spec().findLamp(id));
    };
    float least = 1.0F;
    float most = 0.0F;
    for (int i = 0; i < 360; ++i) {
      t.wait(pack::PackGame::kStepSeconds * 1.5);
      lights.observe(t.game);
      if (i >= 120) {
        const float level = lights.look(lamp("lamp_drop_jaw_j")).level;
        least = std::min(least, level);
        most = std::max(most, level);
      }
    }
    CHECK(std::abs(least - 0.65F) < 0.001F && std::abs(most - 0.65F) < 0.001F);
    CHECK(std::abs(lights.look(lamp("lamp_target_ride_r")).level - 0.65F) < 0.001F);
    // The jackpot arrow keeps its blink.
    CHECK(t.game.lampState(lamp("lamp_shot_maw_lock_arrow")) == 2);
    CHECK(t.game.lampStyle(lamp("lamp_shot_maw_lock_arrow")).level == 1.0F);
  }
  // An arrow lit only for a combo blazes with the rest.
  Scripted ferris;
  for (int i = 0; i < 3; ++i) {
    ferris.tell("enter:loop_ferris");
  }
  CHECK(ferris.game.multiball());
  const auto arrow = static_cast<std::size_t>(
      ferris.game.spec().findLamp("lamp_shot_abyss_ramp_arrow"));
  CHECK(ferris.game.lampState(arrow) == 2 && ferris.game.lampStyle(arrow).level == 1.0F);
}

// The shipped table in each multiball, as it is drawn: the board is never dark.
// The dots with nothing to say ride the wave, half of them lit at a time.
void packCheckAbyssMultiballStaysLit() {
  for (const bool soft : {false, true}) {
    pack::PackGame game(EndOfBall::shipped());
    const auto script = pack::makeScript("abyss_carnival");
    script->event(game, "start");
    script->event(game, "ball");
    for (int i = 0; i < 3; ++i) {
      script->event(game, "enter:hole_maw_lock");
    }
    CHECK(game.multiball());
    pack::PackLights lights;
    lights.setReduceMotion(soft);
    const auto& lamps = game.spec().lamps;
    float fewest = 1.0F;
    for (int i = 0; i < 480; ++i) {
      game.placeBall(0, {500, 300}, {});
      game.step({});
      script->step(game);
      lights.observe(game);
      int lit = 0;
      int of = 0;
      for (std::size_t n = 0; n < lamps.size(); ++n) {
        if (!lamps[n].id.starts_with("flasher_")) {
          ++of;
          lit += lights.look(n).level > 0.2F ? 1 : 0;  // A blink's low is 0.33.
        }
      }
      if (i >= 120) {
        fewest = std::min(fewest, static_cast<float>(lit) / static_cast<float>(of));
      }
    }
    CHECK(game.multiball());
    // With reduce motion the wave is a steady glow on every dot of it.
    CHECK(fewest > (soft ? 0.8F : 0.45F));
  }
}

// The skill shots: a lit lane steered by the flippers, a soft plunge paid at
// the first switch below the arch, and the orbit's super.
void packCheckAbyssSkillShots() {
  Scripted lane;
  lane.tell("flip:right");
  CHECK(lane.on("lamp_roll_tick_t") == false);
  lane.tell("launch");
  lane.tell("enter:roll_skill_soft");  // Crossing the arch ends nothing.
  CHECK(lane.tell("enter:roll_tick_i") == 15'000 + 1'000'000);
  CHECK(lane.told("skill_shot:lane") > 0 && lane.told("skill_shot:soft") == 0);

  Scripted soft;
  soft.tell("launch");
  soft.tell("enter:roll_skill_soft");
  CHECK(soft.tell("hit:bumper_jelly_uv") == 50'000 + 500'000);
  CHECK(soft.told("skill_shot:soft") > 0);
  CHECK(soft.tell("rail:ramp_tidal_coaster") == 500'000);  // Doubled.

  Scripted full;  // A full plunge that crossed no soft sensor.
  full.tell("launch");
  CHECK(full.tell("hit:bumper_jelly_uv") == 50'000);

  Scripted blast;
  blast.tell("launch");
  blast.tell("enter:roll_skill_blast");
  CHECK(blast.tell("hit:bumper_jelly_uv") == 50'000);
}

// A game saved by an earlier script (build 8) has another layout: it is
// declined and leaves a new game, on the shipped table that fingerprints alike.
void packCheckAbyssOldSaveDeclined() {
  pack::PackGame first(EndOfBall::shipped());
  first.addScore(6000);
  run(first, 0.6);
  std::vector<std::uint8_t> saved = first.save();
  pack::PackGame second(EndOfBall::shipped());
  CHECK(second.load(saved));
  CHECK(second.score() == first.score());
  // The same file without the layout's mark, its checksum made good.
  const std::array<std::uint8_t, 5> mark{0x82, 0x80, 0xD4, 0xDA, 0x0A};
  const auto at = std::search(saved.begin(), saved.end(), mark.begin(), mark.end());
  CHECK(at != saved.end());
  if (at == saved.end()) {
    return;
  }
  saved.erase(at, at + static_cast<std::ptrdiff_t>(mark.size()));
  saved.resize(saved.size() - 8);
  std::uint64_t sum = 0xCBF29CE484222325ULL;  // FNV-1a.
  for (const std::uint8_t byte : saved) {
    sum = (sum ^ byte) * 0x100000001B3ULL;
  }
  for (unsigned i = 0; i < 8; ++i) {
    saved.push_back(static_cast<std::uint8_t>(sum >> (i * 8U)));
  }
  CHECK(!second.load(saved));
  CHECK(second.score() == 0 && second.ball() == 1 && !second.multiball());
  run(second, 0.5);
}

// The Maw starts open; one target opens lock 2 and two the multiball.
void packCheckAbyssJawPacing() {
  // In a real game too, from the first step.
  pack::PackGame live(EndOfBall::shipped());
  live.step({});
  CHECK(live.isDown("drop_jaw_j") && live.isDown("drop_jaw_a") && live.isDown("drop_jaw_w"));
  pack::PackGame game(EndOfBall::shipped());
  const auto script = pack::makeScript("abyss_carnival");
  const auto tell = [&](const char* event) { script->event(game, event); };
  tell("start");
  tell("ball");
  const auto down = [&game] {
    return static_cast<int>(game.isDown("drop_jaw_j")) +
           static_cast<int>(game.isDown("drop_jaw_a")) +
           static_cast<int>(game.isDown("drop_jaw_w"));
  };
  CHECK(down() == 3);
  tell("enter:hole_maw_lock");
  CHECK(down() == 0);
  game.setDown("drop_jaw_j", true);
  tell("hit:drop_jaw_j");
  CHECK(down() == 3);
  tell("enter:hole_maw_lock");
  game.setDown("drop_jaw_j", true);
  tell("hit:drop_jaw_j");
  CHECK(down() == 1);
  game.setDown("drop_jaw_a", true);
  tell("hit:drop_jaw_a");
  CHECK(down() == 3);
  tell("enter:hole_maw_lock");
  CHECK(game.multiball());
}

// Four modes and one multiball light the Finale.
void packCheckAbyssFinaleQualifies() {
  Scripted t;
  startModes(t, 4);
  t.wait(0.1);
  CHECK(!t.game.lampOn("lamp_wizard_carnival"));
  for (int i = 0; i < 3; ++i) {
    t.tell("enter:hole_maw_lock");
  }
  CHECK(t.on("lamp_wizard_carnival"));
}

// Either flipper dismisses a ball's bonus count; the post speaks only of time
// it has, and not on a tilted ball.
void packCheckAbyssBonusSkipAndPost() {
  for (const bool left : {true, false}) {
    EndOfBall t;
    t.lose();
    t.wait(0.3);
    pinball::InputState press;
    (left ? press.leftFlipper : press.rightFlipper) = true;
    t.said.clear();
    t.step(press);
    for (int i = 0; i < 600; ++i) {
      t.step();
      const pack::BoardItem* item = t.shows.board().item;
      CHECK(item == nullptr || (std::string_view(item->name.data()) != "bonus" &&
                                std::string_view(item->name.data()) != "drain"));
    }
    CHECK(std::ranges::none_of(t.said, [](const std::string& s) { return s.starts_with("BONUS"); }));
  }
  for (const bool tilted : {false, true}) {
    EndOfBall t;
    const auto& elements = t.game.spec().elements;
    const auto drain = std::ranges::find(elements, pack::Element::Kind::Drain,
                                         &pack::Element::kind);
    bool none = false;
    bool posted = false;
    const auto step = [&](const pinball::InputState& input) {
      t.step(input);
      if (const pack::BoardItem* item = t.shows.board().item) {
        const std::string_view said = item->subtitle.data();
        none = none || said == "CENTER SAVE 0S";
        posted = posted || said.starts_with("CENTER SAVE");
      }
    };
    for (int i = 0; i < 3000; ++i) {  // Past the ball save.
      t.game.placeBall(0, {610, 900}, {});
      step({});
    }
    posted = false;
    if (tilted) {
      t.game.placeBall(0, {300, 900}, {});
      step({});
      for (int i = 0; i < 6; ++i) {
        pinball::InputState nudge;
        nudge.nudgeUp = i % 2 == 0;
        t.game.placeBall(0, {610, 900}, {});
        step(nudge);
      }
      CHECK(t.game.tilted());
      for (int i = 0; i < 960; ++i) {  // The tilt's own line runs out.
        t.game.placeBall(0, {610, 900}, {});
        step({});
      }
    }
    for (int i = 0; i < 200 && !t.drained(); ++i) {
      t.game.placeBall(0, drain->center, {0, 100});
      step({});
    }
    for (int i = 0; i < 1200; ++i) {
      step({});
    }
    CHECK(!none);
    // After a tilt nothing else is on the board, so the next ball's post shows.
    CHECK(!tilted || posted);
  }
}

void packCheckAbyssWithoutLamps() {
  Scripted t(false);
  t.tell("rail:ramp_abyss_drop");
  t.tell("rail:ramp_tidal_coaster");
  t.tell("hit:captive_prism");
  t.tell("hit:rising_kraken_spire");
  CHECK(t.game.score() > 0);
}

void packCheckCuesWithoutFiles() {
  pack::PackGame game(fixture());
  InputState held;
  held.leftFlipper = true;
  game.step(held);
  // The test table has no flipper file; the cue is still reported.
  CHECK(std::ranges::find(game.sounds(), std::string("flipper")) != game.sounds().end());
}

// A clip of one value throughout, mono.
pack::Clip level(float value, std::size_t frames) {
  pack::Clip clip;
  clip.samples.assign(frames, value);
  clip.sourceRate = pack::kClipRate;
  return clip;
}

std::vector<float> render(pack::ClipMixer& mixer, std::size_t frames) {
  std::vector<float> out(frames * 2, 0.0F);
  mixer.render(out);
  return out;
}

// The largest change from one frame to the next on the left.
float biggestStep(const std::vector<float>& out) {
  float most = 0.0F;
  for (std::size_t i = 2; i < out.size(); i += 2) {
    most = std::max(most, std::abs(out[i] - out[i - 2]));
  }
  return most;
}

void packCheckAudio() {
  const std::array<std::int16_t, 4> raw{16384, 16384, -16384, -16384};
  std::vector<std::uint8_t> file = wav(raw);
  const auto clip = pack::decodeWav(file);
  CHECK(clip.has_value());
  CHECK(clip->channels == 1);
  CHECK(clip->frames() == 8);
  CHECK(clip->samples[0] == 0.5F);
  CHECK(std::abs(clip->samples[7] + 0.5F) < 0.12F);
  file.resize(file.size() - 2);  // The data chunk now runs past the end.
  CHECK(!pack::decodeWav(file));
  CHECK(!pack::decodeWav({}));

  // Stereo stays stereo, sample for sample at the game's rate.
  const std::array<std::int16_t, 4> sides{16384, -8192, 8192, 0};
  const auto wide = pack::decodeWav(wav(sides, 2, 48000));
  CHECK(wide && wide->channels == 2 && wide->frames() == 2);
  CHECK(wide->samples[0] == 0.5F && wide->samples[1] == -0.25F && wide->samples[2] == 0.25F);

  // A tone at another rate comes out close to the same tone.
  const double turn = 2.0 * std::numbers::pi * 10000.0;
  std::vector<std::int16_t> tone(4410);
  for (std::size_t i = 0; i < tone.size(); ++i) {
    tone[i] = static_cast<std::int16_t>(16000.0 * std::sin(static_cast<double>(i) * turn / 44100.0));
  }  // 10 kHz at 44.1 kHz.
  const auto moved = pack::decodeWav(wav(tone, 1, 44100));
  CHECK(moved.has_value());
  float worst = 0.0F;
  for (std::size_t i = 100; i + 100 < moved->frames(); ++i) {
    const double wanted = 16000.0 / 32768.0 * std::sin(static_cast<double>(i) * turn / 48000.0);
    worst = std::max(worst, std::abs(moved->samples[i] - static_cast<float>(wanted)));
  }
  CHECK(worst < 0.01F);

  pack::ClipMixer mixer;
  mixer.play(*wide, 1.0F);
  auto out = render(mixer, 4);
  CHECK(out[0] == 0.5F && out[1] == -0.25F && out[2] == 0.25F && out[4] == 0.0F);
  CHECK(mixer.activeVoices() == 0);
  // To one side, the other is turned down.
  mixer.play(*wide, pack::Play{.pan = 1.0F});
  out = render(mixer, 4);
  CHECK(out[0] == 0.0F && out[1] == -0.25F);

  // It adds to what is there, and nothing leaves above the ceiling, nor flat.
  const pack::Clip loud = level(0.9F, 4800);
  mixer.play(loud, 1.0F);
  mixer.play(loud, 1.0F);
  std::vector<float> sum(9600, 0.3F);
  mixer.render(sum);
  CHECK(std::ranges::all_of(
      sum, [](float v) { return std::abs(v) <= pack::ClipMixer::kCeiling + 1.0e-5F; }));
  CHECK(render(mixer, 48000).back() == 0.0F);
  mixer.play(level(0.5F, 1), 1.0F);

  pack::ClipMixer paused;
  const pack::Clip music = level(0.4F, 100);
  paused.setMusic(&music, 1.0F);
  out = render(paused, 48000);
  CHECK(std::abs(out.back() - 0.4F) < 1.0e-4F);  // Looping.
  paused.setPaused(true);
  CHECK(render(paused, 48000).back() == 0.0F);
}

void packCheckMixerJoins() {
  // A voice taken from a sound does not leave a step.
  const pack::Clip soft = level(0.03F, 48000);
  const pack::Clip nothing = level(0.0F, 48000);
  pack::ClipMixer full;
  for (std::size_t i = 0; i < pack::ClipMixer::kVoices; ++i) {
    full.play(soft, pack::Play{.priority = 1});
  }
  auto before = render(full, 100);
  full.play(nothing, pack::Play{});  // Less important than all of them: dropped.
  CHECK(std::abs(render(full, 1)[0] - before.back()) < 1.0e-5F);
  full.play(nothing, pack::Play{.priority = 1});
  CHECK(std::abs(render(full, 1)[0] - before.back()) < 0.001F);

  // Nor does letting everything go.
  full.stop();
  before = render(full, 2000);
  CHECK(full.activeVoices() == 0);
  CHECK(biggestStep(before) < 0.01F);
  CHECK(std::abs(before.back()) < 1.0e-5F);

  // Music changed again in the middle of a crossfade.
  const pack::Clip high = level(0.5F, 480000);
  const pack::Clip low = level(0.0F, 480000);
  const pack::Clip other = level(0.2F, 480000);
  pack::ClipMixer music;
  music.setMusic(&high, 1.0F);
  auto last = render(music, 48000).back();
  for (const pack::Clip* next : {&low, &other, &high, &low, &other}) {
    music.setMusic(next, 1.0F);
    const auto out = render(music, 2400);
    CHECK(std::abs(out.front() - last) < 0.006F);
    CHECK(biggestStep(out) < 0.006F);
    last = out.back();
  }

  // The music dips for a sound that asks, and comes back.
  pack::ClipMixer ducked;
  ducked.setMusic(&high, 1.0F);
  (void)render(ducked, 48000);
  const pack::Clip call = level(0.0F, 24000);
  ducked.play(call, pack::Play{.duck = {-6.0206F, 0.04F, 0.35F}});
  CHECK(std::abs(render(ducked, 4800).back() - 0.25F) < 0.001F);
  CHECK(std::abs(render(ducked, 48000).back() - 0.5F) < 0.001F);

  // A delayed sound waits; a faster one ends sooner.
  pack::ClipMixer late;
  const pack::Clip blip = level(0.5F, 100);
  late.play(blip, pack::Play{.delaySeconds = 0.01F});
  auto out = render(late, 600);
  CHECK(out[2 * 479] == 0.0F && out[2 * 481] == 0.5F);
  late.play(blip, pack::Play{.rate = 2.0F});
  out = render(late, 100);
  CHECK(out[2 * 49] == 0.5F && out[2 * 50] == 0.0F);

  // A loop holds until it is let go, then fades.
  late.setLoop(0, &blip, 1.0F);
  CHECK(std::abs(render(late, 4800).back() - 0.5F) < 1.0e-4F);
  late.setLoop(0, nullptr);
  out = render(late, 4800);
  CHECK(out.back() == 0.0F);
  CHECK(biggestStep(out) < 0.002F);
}

// "masterGain" is over everything the table plays.
void packCheckMasterGain() {
  const pack::SoundMix mix =
      load(changed(R"("sounds": [)", R"("mix": {"masterGain": 0.5, "sfxGain": 0.8,
                                            "voiceGain": 1.5}, "sounds": [)"))
          .mix;
  CHECK(mix.sfxGain == 0.4F);
  CHECK(mix.voiceGain == 0.75F);
  CHECK(mix.musicGain == 0.5F);
  CHECK(mix.loopGain == 0.5F);
}

void packCheckSoundBoard() {
  const pack::TableSpec spec = load(changed(
      R"("sounds": [{"name": "bumper", "file": "bumper.wav"},)",
      R"("mix": {"musicCrossfadeSec": 0.45, "sfxGain": 0.5, "loopGain": 0.5, "voiceGain": 1.0,
                 "maxVoices": 8, "maxConcurrentCallouts": 1, "pauseFadeSec": 0.06,
                 "priorityOrder": ["callout", "mechanical", "loops", "music"]},
         "sounds": [
          {"name": "bumper", "takes": ["a.wav", "b.wav", "c.wav"], "pan": "element",
           "gain": 2.0, "gainByStrength": [0.0, 2.0]},
          {"name": "sling", "file": "a.wav", "gain": 2.0, "takes": ["b.wav", "c.wav"],
           "strength": [{"from": 0, "takes": ["b.wav"]}, {"from": 500, "takes": ["c.wav"]}],
           "layers": [{"file": "a.wav", "delayMs": 10, "gain": 0.5}]},
          {"name": "ball_rolling", "file": "a.wav", "loop": true,
           "gainBySpeed": [0.0, 2.0], "pitchBySpeed": [0.5, 1.5]},
          {"name": "tilt", "file": "a.wav", "callout": true, "priority": 9, "cooldownSec": 1.0},
          {"name": "nudge", "file": "b.wav", "callout": true, "priority": 5},
          {"name": "start", "file": "c.wav", "callout": true, "priority": 7},)"));
  CHECK(spec.mix.crossfadeSeconds == 0.45F);
  CHECK(spec.mix.calloutRank > spec.mix.effectRank);
  const std::vector<std::string> files = pack::tableFiles(spec);
  for (const char* file : {"a.wav", "b.wav", "c.wav"}) {
    CHECK(std::ranges::find(files, std::string(file)) != files.end());
  }
  std::map<std::string, pack::Clip> clips;
  clips["a.wav"] = level(0.1F, 10);
  clips["b.wav"] = level(0.2F, 10);
  clips["c.wav"] = level(0.3F, 10);
  clips["main.wav"] = level(0.0F, 10);
  pack::SoundBoard board;
  board.load(spec, clips);
  CHECK(board.hasEffects());
  CHECK(!board.play("kicker"));
  const float full = spec.plungerMaxSpeed;
  const float middle = spec.width / 2.0F;

  // Takes: never the same one twice running, and all of them in time.
  float last = 0.0F;
  std::set<float> heard;
  for (int i = 0; i < 200; ++i) {
    CHECK(board.play("bumper", full / 2.0F, middle));
    const float now = render(board.mixer(), 20).front();
    CHECK(now != last);
    heard.insert(now);
    last = now;
  }
  CHECK(heard.size() == 3);
  // Far left, nothing on the right.
  CHECK(board.play("bumper", full / 2.0F, 0.0F));
  auto out = render(board.mixer(), 20);
  CHECK(out[0] > 0.0F && out[1] == 0.0F);

  // Bands by speed, and a layer after its delay. The table's effects gain.
  CHECK(board.play("sling", 400.0F, middle));
  out = render(board.mixer(), 1000);
  CHECK(out[0] == 0.2F && out[2 * 481] == 0.05F);
  CHECK(board.play("sling", 900.0F, middle));
  CHECK(render(board.mixer(), 1000)[0] == 0.3F);

  board.roll({.speed = full});
  CHECK(std::abs(render(board.mixer(), 4800).back() - 0.1F) < 1.0e-4F);
  board.roll({});
  CHECK(render(board.mixer(), 4800).back() == 0.0F);

  // One line at a time: a lesser one is dropped, a greater one takes over,
  // and one just said waits.
  clips["a.wav"] = level(0.1F, 48000);
  clips["b.wav"] = level(0.2F, 48000);
  clips["c.wav"] = level(0.3F, 48000);
  CHECK(board.speak("start"));
  CHECK(std::abs(render(board.mixer(), 100).back() - 0.3F) < 1.0e-4F);
  CHECK(board.speak("nudge"));
  CHECK(std::abs(render(board.mixer(), 2000).back() - 0.3F) < 1.0e-4F);
  CHECK(board.speak("tilt"));
  CHECK(std::abs(render(board.mixer(), 4800).back() - 0.1F) < 1.0e-4F);
  CHECK(board.mixer().activeVoices() == 1);
  (void)render(board.mixer(), 48000);
  CHECK(board.speak("tilt"));  // Cooled: 1 s has gone by.
  (void)render(board.mixer(), 100);
  CHECK(board.mixer().activeVoices() == 1);
  board.mixer().stop();
  CHECK(board.speak("tilt"));  // Still cooling.
  CHECK(board.mixer().activeVoices() == 0);

  for (const char* bad :
       {R"("pan": 2)", R"("takes": [])", R"("gainByStrength": [1])",
        R"("duckMusic": {"db": -4.5})", R"("strength": [{"from": 5}])",
        R"("file": "a.wav", "strength": [{"from": 5, "file": "a.wav"}, {"from": 0, "file": "a.wav"}])"}) {
    std::string error;
    CHECK(!pack::loadTable(
        changed(R"({"name": "bumper", "file": "bumper.wav"})",
                std::string(R"({"name": "bumper", )") + bad + "}"),
        error));
  }
}

// A moment sounds under its full name, or else its short one, once, and in
// place of the sound a script falls back on.
void packCheckSoundMoments() {
  const pack::TableSpec spec = load(changed(
      R"("sounds": [{"name": "bumper", "file": "bumper.wav"},)",
      R"("sounds": [
          {"name": "tilt:warn_1", "file": "a.wav"},
          {"name": "tilt", "file": "b.wav"},
          {"name": "nudge", "file": "c.wav"},)"));
  std::map<std::string, pack::Clip> clips;
  clips["a.wav"] = level(0.1F, 100);
  clips["b.wav"] = level(0.2F, 100);
  clips["c.wav"] = level(0.4F, 100);
  clips["main.wav"] = level(0.0F, 10);
  pack::SoundBoard board;
  // A sound already going (the loading curtain's) is not cut off as the
  // table arrives.
  board.mixer().play(clips["a.wav"], 1.0F);
  board.load(spec, clips);
  CHECK(board.mixer().activeVoices() == 1);
  board.mixer().stop();
  (void)render(board.mixer(), 48000);
  pack::PackGame game(spec);
  play(game);
  std::vector<float> levels;
  for (int i = 0; i < 4; ++i) {
    InputState nudge;
    nudge.nudgeUp = true;
    game.step(nudge);
    board.step(game, nullptr);
    levels.push_back(render(board.mixer(), 200).front());
    game.step({});
  }
  // The nudge (once, though both a cue and a moment) with the first warning's
  // own sound; the second warning has none and is not a tilt.
  CHECK(std::abs(levels[0] - 0.5F) < 1.0e-4F);
  CHECK(std::abs(levels[1] - 0.4F) < 1.0e-4F);
  CHECK(std::abs(levels[2] - 0.6F) < 1.0e-4F);  // Tilt: cue and moment, once.
}

// A strike reports how fast the ball was and where.
void packCheckCueStrength() {
  pack::PackGame game(fixture());
  game.placeBall(0, {300, 300}, {0, 600});
  bool struck = false;
  for (int i = 0; i < 240 && !struck; ++i) {
    game.step({});
    for (std::size_t c = 0; c < game.sounds().size(); ++c) {
      if (game.sounds()[c].starts_with("bumper")) {
        struck = true;
        CHECK(game.cuesAt()[c].speed > 400.0F);
        CHECK(game.cuesAt()[c].x == 300.0F);
      }
    }
  }
  CHECK(struck);
  CHECK(game.rolling().speed > 0.0F);
}

// The table stays whole and clear of the bar and buttons on every screen.
void packCheckLayout() {
  const auto apart = [](const screen::Rect& a, const screen::Rect& b) {
    return a.w <= 0 || b.w <= 0 || a.x + a.w <= b.x + 0.5F || b.x + b.w <= a.x + 0.5F ||
           a.y + a.h <= b.y + 0.5F || b.y + b.h <= a.y + 0.5F;
  };
  for (const screen::Preset& preset : screen::presets()) {
    for (const auto& [w, h] :
         {std::pair{768.0F, 960.0F}, std::pair{600.0F, 1400.0F}, std::pair{1200.0F, 900.0F}}) {
      const screen::Surface& s = preset.surface;
      const pack::PackLayout l = pack::computePackLayout(s, preset.idiom, w, h);
      CHECK(l.table.x >= s.safeLeft - 0.5F && l.table.y >= s.safeTop - 0.5F);
      CHECK(l.table.x + l.table.w <= s.width - s.safeRight + 0.5F);
      CHECK(l.table.y + l.table.h <= s.height - s.safeBottom + 0.5F);
      CHECK(l.table.w > 100.0F);
      CHECK(std::abs(l.table.w / l.table.h - w / h) < 0.01F);
      for (const screen::Rect& part : {l.hud, l.pause, l.launch, l.nudge}) {
        CHECK(apart(l.table, part));
      }
      CHECK(apart(l.hud, l.pause));
      CHECK(l.pause.w >= 44.0F);
    }
  }
}

std::string fileText(const std::string& path) {
  std::ifstream file(path, std::ios::binary);
  return {std::istreambuf_iterator<char>(file), {}};
}

// A picture's width and height, from its first bytes.
PngSize pictureSize(const std::string& path) {
  const std::string bytes = fileText(path);
  const auto size = parsePngHeader(reinterpret_cast<const unsigned char*>(bytes.data()),
                                   bytes.size());
  CHECK(size.has_value());
  return size.value_or(PngSize{1, 1});
}

// A table's folder of control and score pictures, offered yet or not.
std::string skinFolder(const std::string& table) {
  const std::string offered = std::string(PINBALL_TABLES_DIR) + "/interface/" + table;
  return std::ifstream(offered + "/hud_panel.png").good()
             ? offered
             : std::string(PINBALL_TABLES_OFF_DIR) + "/interface/" + table;
}

struct SolvedTable {
  const char* id;
  float width;
  float height;
};
constexpr std::array<SolvedTable, 3> kSolvedTables{{{"abyss_carnival", 640, 960},
                                                    {"molten_sugar_kingdom", 720, 960},
                                                    {"neon_monster_jam", 576, 980}}};

pack::ArtShape shapeOf(const std::string& table) {
  const PngSize flipper = pictureSize(skinFolder(table) + "/ctrl_flip_left_normal.png");
  const PngSize panel = pictureSize(skinFolder(table) + "/hud_panel.png");
  return {static_cast<float>(flipper.height) / static_cast<float>(flipper.width),
          static_cast<float>(panel.width) / static_cast<float>(panel.height)};
}

// The computed layouts are the design's own solver's, on every surface of its
// reference (menus 5.18) and for each table's skin.
void packCheckSolverReference() {
  const auto reference = Json::parse(fileText(PINBALL_SOLVER_REFERENCE));
  CHECK(reference.has_value());
  if (!reference) {
    return;
  }
  const std::string ui = fileText(PINBALL_UI_JSON);
  // A desktop window has no insets; it keeps those of the design's desktop
  // screen, listed or solved.
  if (const auto desk = pack::parseInterface(ui, ""); desk) {
    const screen::Surface window{1280, 960, 0, 0, 0, 0};
    const auto listed = pack::arrange(*desk, window, screen::Idiom::Desktop, 640, 960);
    CHECK(listed.surface.safeTop == 12.0F && listed.surface.safeLeft == 12.0F);
    const auto it = std::ranges::find(desk->screens, pack::ScreenMode::Desktop,
                                      &pack::DesignScreen::mode);
    CHECK(it != desk->screens.end() && listed.panel.x == it->panel.x &&
          listed.panel.w == it->panel.w);
    const screen::Surface other{1100, 700, 0, 0, 0, 0};
    const auto solved = pack::arrange(*desk, other, screen::Idiom::Desktop, 640, 960);
    CHECK(solved.table.y >= 12.0F && solved.table.y + solved.table.h <= 688.0F);
  } else {
    CHECK(false);
  }
  int screens = 0;
  for (const SolvedTable& table : kSolvedTables) {
    const auto design = pack::parseInterface(ui, table.id);
    CHECK(design.has_value());
    if (!design) {
      continue;
    }
    const pack::ArtShape art = shapeOf(table.id);
    for (const auto& [name, want] : (*reference)[table.id].members()) {
      const auto at = [](const Json& v, std::size_t i) {
        return static_cast<float>(v.items().at(i).number());
      };
      const Json& safe = want["safeInsetsPt"];
      const auto inset = [&safe](const char* side) {
        return static_cast<float>(safe[side].number());
      };
      const screen::Surface surface{at(want["canvasPt"], 0), at(want["canvasPt"], 1), inset("top"),
                                    inset("bottom"), inset("left"), inset("right")};
      // The first six surfaces are phones; every window and iPad is a tablet.
      const bool tablet = surface.width > 440.0F;
      const auto got = pack::solve(surface, screen::Idiom::Touch, tablet, table.width, table.height,
                                   art, design->skin);
      ++screens;
      int wrong = 0;
      const auto close = [&](const char* what, float a, float b) {
        if (std::abs(a - b) > 0.8F) {
          ++wrong;
          std::printf("solver %s %.*s %s: %.2f, design %.2f\n", table.id,
                      static_cast<int>(name.size()), name.data(), what, static_cast<double>(a),
                      static_cast<double>(b));
        }
      };
      const auto rectIs = [&](const char* what, const screen::Rect& a, const Json& b) {
        if (b.items().size() == 4) {
          close(what, a.x, at(b, 0));
          close(what, a.y, at(b, 1));
          close(what, a.w, at(b, 2));
          close(what, a.h, at(b, 3));
        } else {
          close(what, a.w, 0.0F);
        }
      };
      const auto textIs = [&](const char* what, const pack::DesignText& a, const Json& b) {
        if (!b.isNull()) {
          close(what, a.x, at(b["centerPt"], 0));
          close(what, a.y, at(b["centerPt"], 1));
          close(what, a.height, static_cast<float>(b["fontSizePt"].number()));
          close(what, a.width, static_cast<float>(b["maxWidthPt"].number()));
        }
      };
      const std::string_view mode = want["mode"].string();
      const pack::ScreenMode expected =
          mode == "landscape_side_panel"   ? pack::ScreenMode::Landscape
          : mode == "compact_landscape_strip" ? pack::ScreenMode::Strip
          : mode == "ipad_portrait_docked" ? pack::ScreenMode::Flanked
          : mode == "portrait_docked"      ? pack::ScreenMode::Docked
                                           : pack::ScreenMode::Overlay;
      CHECK(got.mode == expected);
      rectIs("table", got.table, want["playfieldRectPt"]);
      rectIs("strip", got.strip, want["hudStrip"]["rectPt"]);
      rectIs("panel", got.panel, want["hudPanel"]["rectPt"]);
      rectIs("deck", got.deck, want["hudDeck"]["rectPt"]);
      rectIs("right pod", got.deckRight, want["hudDeckRight"]["rectPt"]);
      const Json& bays = want[got.panel.w > 0.0F ? "hudPanel" : "hudStrip"];
      rectIs("score bay", got.score, bays["scoreBayPt"]);
      rectIs("status bay", got.status, bays["statusBayPt"]);
      rectIs("mode bay", got.message, bays["modeBayPt"]);
      rectIs("mission bay", got.detail, bays["missionBayPt"]);
      close("corner", got.corner, static_cast<float>(bays["bayCornerRadiusPt"].number()));
      const Json& texts = bays["texts"];
      textIs("score label", got.scoreLabel, texts["scoreLabel"]);
      textIs("score", got.scoreText, texts["scoreValue"]);
      textIs("ball", got.ballText, texts["ballStatus"]);
      textIs("mode line", got.modeText, texts["modeLine"]);
      textIs("mission line", got.missionText, texts["missionLine"]);
      const auto& jewels = bays["jewelCentersPx"].items();
      const float density = static_cast<float>(want["scaleFactor"].number());
      for (std::size_t i = 0; got.panel.w > 0.0F && i < pack::kJewels; ++i) {
        if (i < jewels.size()) {
          close("jewel x", got.jewels[i].x + got.jewels[i].w * 0.5F, at(jewels[i], 0) / density);
          close("jewel y", got.jewels[i].y + got.jewels[i].h * 0.5F, at(jewels[i], 1) / density);
        } else {
          close("no jewel", got.jewels[i].w, 0.0F);
        }
      }
      for (std::size_t i = 0; i < pack::kControls; ++i) {
        constexpr std::array<const char*, pack::kControls> kNames{
            "flip_left", "flip_right", "launch", "nudge_left", "nudge_right", "pause"};
        const Json& c = want["controls"][kNames[i]];
        const pack::DesignControl& have = got.controls[i];
        const float w = at(c["artSizePt"], 0);
        const float h = at(c["artSizePt"], 1);
        close(kNames[i], have.art.x + have.art.w * 0.5F, at(c["artCenterPx"], 0) / density);
        close(kNames[i], have.art.y + have.art.h * 0.5F, at(c["artCenterPx"], 1) / density);
        close(kNames[i], have.art.w, w);
        close(kNames[i], have.art.h, h);
        rectIs(kNames[i], have.touch, c["touchRectPt"]);
        close(kNames[i], have.angle, static_cast<float>(c["angleDeg"].number()));
      }
      CHECK(wrong == 0);
    }
  }
  CHECK(screens == 81);
}

// The solver makes each table's listed screens too, so that a screen the design
// did not list is arranged as the design would have arranged it.
void packCheckSolver() {
  const std::string json = fileText(PINBALL_UI_JSON);
  const auto near = [](const screen::Rect& a, const screen::Rect& b) {
    return std::abs(a.x - b.x) <= 1.0F && std::abs(a.y - b.y) <= 1.0F &&
           std::abs(a.w - b.w) <= 1.0F && std::abs(a.h - b.h) <= 1.0F;
  };
  const auto sameText = [](const pack::DesignText& a, const pack::DesignText& b) {
    return std::abs(a.x - b.x) <= 1.0F && std::abs(a.y - b.y) <= 1.0F &&
           std::abs(a.height - b.height) <= 1.0F && std::abs(a.width - b.width) <= 1.0F &&
           a.gold == b.gold && a.colour == b.colour;
  };
  for (const SolvedTable& table : kSolvedTables) {
    const auto design = pack::parseInterface(json, table.id);
    CHECK(design.has_value());
    if (!design) {
      continue;
    }
    CHECK(design->screens.size() == 12);
    CHECK(std::abs(design->aspect - table.width / table.height) < 0.001F);
    const pack::ArtShape art = shapeOf(table.id);
    for (const pack::DesignScreen& want : design->screens) {
      const bool keys = want.mode == pack::ScreenMode::Desktop;
      const auto idiom = keys ? screen::Idiom::Desktop : screen::Idiom::Touch;
      // In play, every listed device has its controls exactly where the
      // design puts them.
      const auto listed =
          pack::arrange(*design, want.surface, idiom, table.width, table.height, want.tablet);
      CHECK(near(listed.table, want.table));
      CHECK(near(listed.strip, want.strip));
      for (std::size_t i = 0; i < pack::kControls; ++i) {
        CHECK(near(listed.controls[i].art, want.controls[i].art));
        CHECK(near(listed.controls[i].touch, want.controls[i].touch));
      }
      const auto got = pack::solve(want.surface, idiom, want.tablet, table.width, table.height, art,
                                   design->skin);
      CHECK(got.mode == want.mode);
      CHECK(near(got.table, want.table));
      CHECK(near(got.strip, want.strip));
      CHECK(near(got.deck, want.deck));
      CHECK(near(got.deckRight, want.deckRight));
      CHECK(near(got.panel, want.panel));
      CHECK(near(got.score, want.score));
      CHECK(near(got.status, want.status));
      CHECK(near(got.message, want.message));
      CHECK(near(got.detail, want.detail));
      CHECK(near(got.plate, want.plate));
      CHECK(sameText(got.scoreText, want.scoreText));
      CHECK(sameText(got.ballText, want.ballText));
      CHECK(sameText(got.modeText, want.modeText));
      CHECK(sameText(got.missionText, want.missionText));
      for (std::size_t i = 0; i < pack::kKeyLines; ++i) {
        CHECK(sameText(got.keyText[i], want.keyText[i]));
        CHECK(got.keyWords[i] == want.keyWords[i]);
      }
      for (std::size_t i = 0; i < pack::kControls; ++i) {
        CHECK(near(got.controls[i].art, want.controls[i].art));
        CHECK(near(got.controls[i].touch, want.controls[i].touch));
        CHECK(got.controls[i].angle == want.controls[i].angle);
      }
    }
  }
}

// A touch guide against the design's own for the same controls (element for
// element: places, words and lit frames).
void sameGuide(const std::string& where, const pack::MenuPage& got, const Json& want) {
  int wrong = 0;
  const auto close = [&](const std::string& what, float a, float b) {
    if (std::abs(a - b) > 1.2F) {
      ++wrong;
      std::printf("guide %s %s: %.2f, design %.2f\n", where.c_str(), what.c_str(),
                  static_cast<double>(a), static_cast<double>(b));
    }
  };
  const auto at = [](const Json& v, std::size_t i) {
    return static_cast<float>(v.items().at(i).number());
  };
  const auto rectIs = [&](const std::string& what, const screen::Rect& a, const Json& b) {
    close(what + " x", a.x, at(b, 0));
    close(what + " y", a.y, at(b, 1));
    close(what + " w", a.w, at(b, 2));
    close(what + " h", a.h, at(b, 3));
  };
  CHECK(got.elements.size() == want.items().size());
  for (std::size_t i = 0; i < std::min(got.elements.size(), want.items().size()); ++i) {
    const pack::MenuElement& e = got.elements[i];
    const Json& w = want.items()[i];
    CHECK(e.id == w["id"].string());
    rectIs(e.id, e.rect, w["r"]);
    CHECK(e.texts.size() == w["t"].items().size());
    for (std::size_t t = 0; t < std::min(e.texts.size(), w["t"].items().size()); ++t) {
      const Json& text = w["t"].items()[t];
      rectIs(e.id + " words", e.texts[t].rect, text);
      close(e.id + " size", e.texts[t].size, at(text, 4));
      CHECK(e.texts[t].words == text.items().at(5).string());
    }
    CHECK(e.frames.size() == w["f"].items().size());
    for (std::size_t f = 0; f < std::min(e.frames.size(), w["f"].items().size()); ++f) {
      rectIs(e.id + " frame", e.frames[f].rect, w["f"].items()[f]);
    }
    CHECK((e.stem[3] > 0.0F) == w["stem"].boolean());
  }
  CHECK(wrong == 0);
}

// The guide is made from the controls as play has them: on the listed screens
// it is the design's listed guide (tableSkins.<table>.touchGuide), and on the
// others what the design's rule makes of the same screens.
void packCheckTouchGuide() {
  const std::string ui = fileText(PINBALL_UI_JSON);
  const auto root = Json::parse(ui);
  const auto reference = Json::parse(fileText(PINBALL_GUIDE_REFERENCE));
  const auto surfaces = Json::parse(fileText(PINBALL_SOLVER_REFERENCE));
  std::string menu = PINBALL_UI_JSON;
  menu = menu.substr(0, menu.rfind("/interface/")) + "/menu/iphone_15.json";
  const auto device = pack::parseMenuDevice(fileText(menu));
  CHECK(root && reference && surfaces && device);
  if (!root || !reference || !surfaces || !device) {
    return;
  }
  const pack::MenuPage& look = device->pages.at("touch_guide");
  const auto surfaceOf = [](const Json& v) {
    const auto inset = [&v](const char* side) {
      return static_cast<float>(v["safeInsetsPt"][side].number());
    };
    return screen::Surface{static_cast<float>(v["canvasPt"].items().at(0).number()),
                           static_cast<float>(v["canvasPt"].items().at(1).number()),
                           inset("top"), inset("bottom"), inset("left"), inset("right")};
  };
  int guides = 0;
  for (const SolvedTable& table : kSolvedTables) {
    const auto design = pack::parseInterface(ui, table.id);
    if (!design) {
      CHECK(false);
      continue;
    }
    const pack::ArtShape art = shapeOf(table.id);
    const Json& own = (*root)["tableSkins"][table.id]["layouts"];
    const Json& layouts = own.isObject() ? own : (*root)["layouts"];
    for (const auto& [name, want] : (*reference)[table.id]["listed"].members()) {
      const Json& layout = layouts[name];
      const auto where = pack::arrange(*design, surfaceOf(layout), screen::Idiom::Touch,
                                       std::string_view(name).starts_with("ipad"), art);
      sameGuide(std::string(table.id) + " " + std::string(name), pack::touchGuide(where, look),
                want);
      ++guides;
    }
    // Without the table loaded, its controls still stand where play has them.
    const screen::Surface unlisted{393, 852, 0, 0, 0, 0};
    const auto played = pack::arrange(*design, unlisted, screen::Idiom::Touch, table.width,
                                      table.height, false, art);
    const auto guided = pack::arrange(*design, unlisted, screen::Idiom::Touch, false, art);
    for (std::size_t i = 0; i < pack::kControls; ++i) {
      CHECK(std::abs(played.controls[i].touch.x - guided.controls[i].touch.x) < 0.1F);
      CHECK(std::abs(played.controls[i].touch.y - guided.controls[i].touch.y) < 0.1F);
    }
    for (const auto& [name, want] : (*reference)[table.id]["computed"].members()) {
      const screen::Surface surface = surfaceOf((*surfaces)[table.id][name]);
      const auto where = pack::solve(surface, screen::Idiom::Touch, surface.width > 440.0F,
                                     table.width, table.height, art, design->skin);
      sameGuide(std::string(table.id) + " " + std::string(name), pack::touchGuide(where, look),
                want);
      ++guides;
    }
  }
  CHECK(guides == 33 + 81);
}

// A side card's SAVED pill: listed on the listed screens, and by the design's
// clamp rule in the clear strip of the card otherwise.
void packCheckSavedPill() {
  std::string folder = PINBALL_UI_JSON;
  folder = folder.substr(0, folder.rfind("/interface/")) + "/menu/";
  for (const std::string_view reference : pack::kMenuReferences) {
    const auto device =
        pack::parseMenuDevice(fileText(folder + std::string(reference) + ".json"));
    CHECK(device.has_value());
    if (!device) {
      continue;
    }
    const auto& elements = device->pages.at("title").elements;
    const auto named = [&elements](std::string_view id) -> const pack::MenuElement& {
      const auto it = std::ranges::find(elements, id, &pack::MenuElement::id);
      CHECK(it != elements.end());
      return it != elements.end() ? *it : elements.front();
    };
    const screen::Rect usable{0.0F, 0.0F, device->width, device->height};
    for (const char* side : {"card_prev", "card_next"}) {
      const screen::Rect card = named(side).rect;
      const screen::Rect hero = named("card_hero").rect;
      const screen::Rect listed = named(side).pill;
      CHECK(listed.w >= 54.0F && listed.h >= 20.0F);
      const float nav = card.y + card.h;
      const screen::Rect pill = pack::savedPill(card, hero, usable, nav);
      CHECK(pill.w > 0.0F);
      CHECK(pill.x >= std::max(card.x, 0.0F) + 3.9F);
      CHECK(pill.x + pill.w <= std::min(card.x + card.w, device->width) - 3.9F);
      CHECK(pill.x + pill.w <= hero.x + 0.1F || pill.x >= hero.x + hero.w - 0.1F);
      CHECK(pill.y + pill.h <= nav - 7.9F);
      CHECK(pill.h >= 20.0F && pill.h <= 26.0F && pill.w <= 92.0F);
    }
  }
}

// The test table with light shows in it.
std::string showTable(std::string_view shows, std::string_view more = {}) {
  std::string extra = R"("colors": {"gold": [255,212,50], "cyan": [0,245,255]},
"lampGroups": {"words": ["word_a", "word_b"]},
"shows": [)";
  extra += shows;
  extra += "],\n";
  extra += more;
  extra += "\"rules\": [";
  return changed("\"rules\": [", extra);
}

pack::TableSpec showSpec(std::string_view shows, std::string_view more = {}) {
  std::string error;
  auto spec = pack::loadTable(showTable(shows, more), error);
  if (!error.empty()) {
    std::fprintf(stderr, "show table: %s\n", error.c_str());
  }
  CHECK(spec.has_value());
  return spec ? std::move(*spec) : pack::TableSpec{};
}

constexpr std::string_view kShows = R"(
{"id": "any", "trigger": "jackpot", "seconds": 1, "priority": 1,
 "tracks": [{"lamps": "group:words", "keys": [[0, 1, "gold"], [1, 0]]}]},
{"id": "maw", "triggers": ["jackpot:maw"], "seconds": 1, "priority": 1,
 "tracks": [{"gi": [[0, 0.2], [0.5, 1.0]], "ease": "easeInOutSine", "tint": "cyan"},
            {"shake": {"units": 6, "seconds": 0.25, "freqHz": 24}},
            {"popup": "score", "at": [300, 400], "riseUnits": 30, "color": "gold"},
            {"popup": "STILL", "at": [300, 500], "keys": [[0, 0, 0, 1, 1], [1, 0, 0, 0, 1]]},
            {"sound": "bumper", "t": 0.1},
            {"music": "stop", "t": 0.2},
            {"ballTrail": {"color": "gold", "width": 16, "length": 5, "seconds": 1}},
            {"message": {"title": "MAW", "jewelPattern": "chase"}},
            {"hologram": true}]},
{"id": "strobe", "trigger": "strobe", "seconds": 4, "loop": true, "priority": 5,
 "tracks": [{"lamps": "all", "order": "simultaneous", "t": 0, "hold": 0.02, "fadeOut": 0,
             "repeats": 100, "repeatInterval": 0.05}]})";

void packCheckShowLoading() {
  const pack::TableSpec spec = showSpec(kShows);
  CHECK(spec.shows.size() == 3);
  CHECK(spec.shows[1].tracks.size() == 8);  // The unknown kind is left out,
  CHECK(!spec.warnings.empty());            // and said so.
  std::string error;
  for (const char* bad : {
           R"({"id": "a", "seconds": 1, "tracks": []})",
           R"({"id": "a", "trigger": "x", "tracks": []})",
           R"({"id": "a", "trigger": "x", "seconds": 0, "tracks": []})",
           R"({"id": "a", "trigger": "x", "seconds": 1, "tracks": [{"lamps": "gone", "keys": [[0,1]]}]})",
           R"({"id": "a", "trigger": "x", "seconds": 1, "tracks": [{"lamps": "all", "keys": [[2,1]]}]})",
           R"({"id": "a", "trigger": "x", "seconds": 1, "tracks": [{"lamps": "all", "keys": [[0,2]]}]})",
           R"({"id": "a", "trigger": "x", "seconds": 1, "tracks": [{"lamps": "all", "keys": [[0,1,"mauve"]]}]})",
           R"({"id": "a", "trigger": "x", "seconds": 1, "tracks": [{"gi": [[0,1]], "ease": "bounce"}]})",
           R"({"id": "a", "trigger": "x", "seconds": 1, "tracks": [{"lamps": "all", "order": "spiral"}]})",
           R"({"id": "a", "trigger": "x", "seconds": 1, "tracks": [{"sound": "gone"}]})",
           R"({"id": "a", "trigger": "x", "seconds": 1, "tracks": [{"sprite": "gone", "frame": 0}]})",
           R"({"id": "a", "trigger": "x", "seconds": 1, "tracks": []},
              {"id": "a", "trigger": "y", "seconds": 1, "tracks": []})"}) {
    error.clear();
    CHECK(!pack::loadTable(showTable(bad), error));
    CHECK(!error.empty());
  }
}

// A step, with a moment of the test's own naming put into it.
void stepShows(pack::PackGame& game, pack::PackShows& shows, const char* moment = nullptr) {
  game.step({});
  if (moment != nullptr) {
    game.raiseMoment(moment, 1'234'000);
  }
  shows.observe(game);
}

// Every name of an ease is the curve of that name.
void packCheckShowEaseNames() {
  constexpr std::array<std::pair<std::string_view, pack::Ease>, 15> kEases{{
      {"linear", pack::Ease::Linear},
      {"step", pack::Ease::Step},
      {"in", pack::Ease::In},
      {"easeInQuad", pack::Ease::In},
      {"out", pack::Ease::Out},
      {"inout", pack::Ease::InOut},
      {"easeInOutSine", pack::Ease::InOutSine},
      {"easeOutQuad", pack::Ease::OutQuad},
      {"easeOutCubic", pack::Ease::OutCubic},
      {"easeInOutQuad", pack::Ease::InOutQuad},
      {"easeInCubic", pack::Ease::InCubic},
      {"easeInOutCubic", pack::Ease::InOutCubic},
      {"easeOutQuart", pack::Ease::OutQuart},
      {"easeOutElastic", pack::Ease::Elastic},
      {"easeOutBack", pack::Ease::OutBack},
  }};
  for (const auto& [name, want] : kEases) {
    std::string show = R"({"id": "e", "trigger": "x", "seconds": 1,
                           "tracks": [{"gi": [[0, 0], [1, 1]], "ease": ")";
    show += name;
    show += R"("}]})";
    const pack::TableSpec spec = showSpec(show);
    CHECK(!spec.shows.empty() && !spec.shows[0].tracks.empty() &&
          spec.shows[0].tracks[0].ease == want);
  }
}

// An effect that says neither adds its light and fades out.
void packCheckShowEffectDefaults() {
  constexpr std::string_view kBare = R"(
{"id": "bare", "trigger": "x", "seconds": 1, "tracks": [{"fx": "boom", "at": [1, 1]}]},
{"id": "said", "trigger": "y", "seconds": 1,
 "tracks": [{"fx": "boom", "at": [1, 1], "additive": false, "alpha": 0.5}]})";
  const pack::TableSpec spec = showSpec(kBare, R"("sheets": {"boom": {"image": "boom.png",
    "columns": 1, "rows": 1, "cell": [10, 10], "frames": ["boom"]}},)");
  CHECK(spec.shows.size() == 2);
  if (spec.shows.size() != 2) {
    return;
  }
  const pack::Track& bare = spec.shows[0].tracks.at(0);
  CHECK(bare.additive && bare.alpha.t == 1.0F && bare.alpha.v == 0.0F);
  const pack::Track& said = spec.shows[1].tracks.at(0);
  CHECK(!said.additive && said.alpha.t == 0.5F && said.alpha.v == 0.5F);
}

// The room light's colour goes from key to key and is let go by a key without
// one; "easing" is "ease"; a rising track puts the riser's pictures up.
void packCheckShowRoomAndRising() {
  constexpr std::string_view kRoom = R"(
{"id": "room", "trigger": "x", "seconds": 1,
 "tracks": [{"gi": [[0, 0, [200, 0, 0]], [0.5, 1, [0, 200, 0]], [0.75, 1]], "easing": "linear"}]})";
  pack::PackGame game(showSpec(kRoom));
  pack::PackShows shows;
  stepShows(game, shows);
  stepShows(game, shows, "x");
  for (int i = 0; i < 30; ++i) {
    stepShows(game, shows);
  }
  CHECK(shows.tint().has_value() && shows.tint()->red == 100 && shows.tint()->green == 100);
  CHECK(std::abs(shows.gi() - 0.5F) < 0.001F);
  for (int i = 0; i < 70; ++i) {
    stepShows(game, shows);
  }
  CHECK(shows.playing("room") && !shows.tint().has_value());
}

// The design's tint_fx_rgba: by brightness, whites kept.
void packCheckFxTint() {
  const pack::Tone cyan{0, 200, 255};
  CHECK(pack::tintedFx(cyan, {0, 0, 0}) == (pack::Tone{0, 0, 0}));
  CHECK(pack::tintedFx(cyan, {128, 128, 128}) == (pack::Tone{0, 135, 172}));
  CHECK(pack::tintedFx(cyan, {255, 255, 255}) == (pack::Tone{165, 255, 255}));
}

void packCheckShowNamesAndTime() {
  pack::PackGame game(showSpec(kShows));
  pack::PackShows shows;
  stepShows(game, shows);
  stepShows(game, shows, "jackpot:other");  // No show of its own: the name's.
  CHECK(shows.playing("any"));
  CHECK(!shows.playing("maw"));
  CHECK(shows.lamps()[0].on && shows.lamps()[1].on);
  CHECK(shows.lamps()[0].colour.blue == 50);
  shows.reset();
  stepShows(game, shows, "jackpot:maw");
  CHECK(shows.playing("maw"));
  CHECK(!shows.playing("any"));
  CHECK(shows.gi() > 0.19F && shows.gi() < 0.21F);
  CHECK(shows.tint().has_value());
  CHECK(shows.popups().size() == 2);
  CHECK(shows.popups()[0].text == "1,234,000");
  CHECK(shows.message() != nullptr && shows.message()->title == "MAW");
  CHECK(shows.trail() != nullptr);
  bool shaken = false;
  int sounds = 0;
  bool stopped = false;
  for (int i = 0; i < 130; ++i) {
    stepShows(game, shows);
    shaken = shaken || shows.shake().x != 0.0F;
    sounds += static_cast<int>(shows.sounds().size());
    stopped = stopped || (shows.music() && *shows.music() == -1);
  }
  CHECK(shaken);
  CHECK(sounds == 1);
  CHECK(stopped);
  CHECK(!shows.playing("maw"));  // Over after its second.
  CHECK(shows.gi() < 0.0F);
  CHECK(shows.popups().empty());
}

void packCheckShowsTwice() {
  pack::PackGame a(showSpec(kShows));
  pack::PackGame b(showSpec(kShows));
  pack::PackShows showsA;
  pack::PackShows showsB;
  pack::PackLights lightsA;
  pack::PackLights lightsB;
  bool same = true;
  for (int i = 0; i < 600; ++i) {
    const char* moment = i == 5 ? "jackpot:maw" : i == 40 ? "strobe" : nullptr;
    stepShows(a, showsA, moment);
    stepShows(b, showsB, moment);
    lightsA.observe(a, &showsA);
    lightsB.observe(b, &showsB);
    same = same && showsA.gi() == showsB.gi() && showsA.shake().x == showsB.shake().x &&
           lightsA.deck() == lightsB.deck() &&
           lightsA.look(0).level == lightsB.look(0).level &&
           showsA.popups().size() == showsB.popups().size();
  }
  CHECK(same);
}

// A show that asks for twenty flashes a second gets no more than the limit.
void packCheckShowFlashLimit() {
  for (const bool soft : {false, true}) {
    pack::PackGame game(showSpec(kShows));
    pack::PackShows shows;
    pack::PackLights lights;
    lights.setReduceMotion(soft);
    shows.setReduceMotion(soft);
    std::vector<int> rises;
    float before = 0.0F;
    bool rising = false;
    float steepest = 0.0F;
    for (int i = 0; i < 480; ++i) {
      stepShows(game, shows, i == 1 ? "strobe" : nullptr);
      lights.observe(game, &shows);
      const float level = lights.look(0).level;
      if (level > before && !rising) {
        rises.push_back(i);
      }
      rising = level > before || (rising && level == before);
      steepest = std::max(steepest, level - before);
      before = level;
    }
    CHECK(!rises.empty());
    bool within = true;
    for (std::size_t k = 1; k < rises.size(); ++k) {
      within = within && rises[k] - rises[k - 1] >= (soft ? 90 : 60);
    }
    CHECK(within);
    CHECK(!soft || steepest <= 1.0F / 24.0F + 0.001F);
  }
}

void packCheckShowReducedMotion() {
  pack::PackGame game(showSpec(kShows));
  pack::PackShows shows;
  shows.setReduceMotion(true);
  pack::PackTrail trail;
  trail.setReduceMotion(true);
  stepShows(game, shows);
  stepShows(game, shows, "jackpot:maw");
  bool still = true;
  bool onlyStill = false;
  for (int i = 0; i < 60; ++i) {
    stepShows(game, shows);
    trail.observe(game, shows.trail());
    still = still && shows.shake().x == 0.0F && shows.shake().y == 0.0F && trail.dots().empty();
    onlyStill = shows.popups().size() == 1 && shows.popups()[0].text == "STILL";
  }
  CHECK(still);
  CHECK(onlyStill);  // The rising one is left out.
}

void packCheckShowLightAndTrail() {
  const pack::TableSpec spec = showSpec("", R"("presentation": {
    "giBaseline": {"idlePlay": 0.5, "multiballActive": 0.8},
    "ballTrail": {"normalMinSpeedUnitsPerSec": 500, "normalColor": "cyan", "normalSamples": 4,
                  "normalAlpha": 0.4}},
  )");
  pack::PackGame game(spec);
  pack::PackLights lights;
  pack::PackTrail trail;
  game.step({});
  lights.observe(game);
  CHECK(lights.deck() == 0.5F);
  CHECK(game.lightState() == pack::LightState::Waiting);  // For the launch; lit as play is.
  game.startMultiball(2, "x");
  CHECK(!game.moments().empty() && game.moments().back().name == "multiball_start:x");
  CHECK(game.lightState() == pack::LightState::Multiball);
  game.placeBall(0, {300.0F, 700.0F}, {0.0F, -900.0F});
  for (int i = 0; i < 20; ++i) {
    game.step({});
    trail.observe(game);
  }
  CHECK(!trail.dots().empty());
}

void packCheckShowValuesAndCues() {
  constexpr std::string_view kSaid = R"(
{"id": "said", "trigger": "mode_start", "seconds": 1,
 "tracks": [{"popup": "{mode} {seconds}", "subtext": "{points} AT {ball}{nothing}", "at": [300, 400]},
            {"message": {"title": "{left} LEFT"}},
            {"sound": "bumper"}]},
{"id": "pop", "trigger": "hit:bumper", "seconds": 1, "tracks": [{"sound": "bumper"}]})";
  pack::PackGame game(showSpec(kSaid));
  pack::PackShows shows;
  stepShows(game, shows);
  game.step({});
  game.setWords("mode", "RAVE");
  game.setValue("seconds", std::int64_t{35});
  game.setValue("left", std::int64_t{4});
  game.raiseMoment("mode_start:rave", 12'000);
  shows.observe(game);
  CHECK(shows.popups().size() == 1);
  CHECK(!shows.popups().empty() && shows.popups()[0].text == "RAVE 35");
  CHECK(!shows.popups().empty() && shows.popups()[0].subtext == "12,000 AT 1");
  CHECK(shows.message() != nullptr && shows.message()->title == "4 LEFT");
  // The values went with that step.
  game.step({});
  CHECK(game.moments().empty());
  game.raiseMoment("x");
  CHECK(game.moments()[0].values.count == 0);
  // The game's own sound gives way to the show's, for that event only.
  shows.observe(game);
  bool replaced = false;
  game.placeBall(0, {300.0F, 320.0F}, {0.0F, 900.0F});
  for (int i = 0; i < 60 && !replaced; ++i) {
    game.step({});
    shows.observe(game);
    for (std::size_t k = 0; k < game.sounds().size(); ++k) {
      replaced = replaced || (game.sounds()[k].starts_with("bumper") && shows.replaces(game, k));
    }
  }
  CHECK(replaced);
}

void packCheckShowPolicy() {
  constexpr std::string_view kBanners = R"(
{"id": "low", "trigger": "jackpot", "seconds": 2, "priority": 7,
 "tracks": [{"popup": "LOW", "style": "banner_slam", "at": [300, 400]},
            {"gi": [[0, 1]]}]},
{"id": "high", "trigger": "multiball_start", "seconds": 1, "priority": 8,
 "tracks": [{"popup": "HIGH", "style": "banner_slam", "at": [300, 400]},
            {"shake": {"units": 4, "seconds": 0.5}}]},
{"id": "over", "trigger": "tilt", "seconds": 1, "priority": 10, "tracks": [{"gi": [[0, 0.1]]}]})";
  const pack::TableSpec spec = showSpec(kBanners, R"("showPolicy": {
    "channels": {"gi": {"releaseSec": 0.3},
      "popup": {"maxBannerSlots": 1, "maxQueueDepth": 2, "staleDropAfterSec": 3,
                "betweenQueuedGapSec": 0.1,
                "ballVisibilityProtection": {"maxBannerOpacity": 0.7,
                  "ballProximityRadiusUnits": 44, "ballProximityDuckOpacity": 0.2,
                  "duckFadeInSec": 0.05, "duckRecoverSec": 0.1}}},
    "sameFrameCoalescing": {"windowSec": 0.12,
      "rules": [{"winner": "multiball_start:*", "suppresses": ["lock:*", "jackpot:*"]}]}},
  )");
  CHECK(spec.presentation.policy.present);
  pack::PackGame game(spec);
  pack::PackShows shows;
  pack::PackLights lights;
  const auto run = [&](int steps, const char* moment = nullptr) {
    for (int i = 0; i < steps; ++i) {
      stepShows(game, shows, i == 0 ? moment : nullptr);
      lights.observe(game, &shows);
    }
  };
  run(1);
  run(60, "jackpot");
  CHECK(shows.popups().size() == 1 && shows.popups()[0].text == "LOW");
  CHECK(shows.popups().size() == 1 && shows.popups()[0].alpha <= 0.7F);
  CHECK(lights.deck() == 1.0F);
  // The greater takes the one place; the lesser does not come back over it.
  run(1, "multiball_start:maw");
  CHECK(shows.popups().size() == 1 && shows.popups()[0].text == "HIGH");
  // A ball by the words fades them.
  game.placeBall(0, {300.0F, 400.0F}, {});
  run(10);
  CHECK(shows.popups().size() == 1 && shows.popups()[0].alpha <= 0.21F);
  // Silenced by what has just happened: no light or words of its own.
  run(1, "jackpot:maw");
  CHECK(shows.popups().size() == 1 && shows.popups()[0].text == "HIGH");
  // The most important ends the others, and the light eases back after.
  run(1, "tilt");
  CHECK(!shows.playing("high") && !shows.playing("low") && shows.playing("over"));
  CHECK(shows.popups().empty());
  run(122);
  const float base = 0.0F;
  CHECK(lights.deck() > base && lights.deck() <= 0.1F);
  run(60);
  CHECK(lights.deck() < 0.05F);
}

// The LED board's queue, as the design's channels.hud gives it.
void packCheckLedBoard() {
  constexpr std::string_view kCallouts = R"(
{"id": "low", "trigger": "low", "seconds": 1, "priority": 5, "tracks": [
  {"message": {"title": "LOW {points}", "boardMode": "strip_banner", "transition": "vertical_flip",
               "seconds": 1, "stripHoldSec": 0.5, "stripBadge": "+{points}",
               "replacesScoreOnPortraitStrip": true}},
  {"popup": "NO", "style": "banner_slam", "at": [300, 400]}]},
{"id": "mid", "trigger": "mid", "seconds": 1, "priority": 6, "tracks": [
  {"message": {"title": "MID", "boardMode": "strip_banner", "seconds": 1}}]},
{"id": "big", "trigger": "big", "seconds": 1, "priority": 8, "tracks": [
  {"message": {"title": "BIG", "boardMode": "full_board_takeover", "transition": "zoom_slam",
               "seconds": 2, "widePanelTakeoverHoldSec": 1.5,
               "replacesScoreOnWidePanel": true}}]},
{"id": "bonus", "trigger": "bonus", "seconds": 1, "priority": 7, "tracks": [
  {"message": {"title": "BONUS", "boardMode": "full_board_takeover", "seconds": 1}}]},
{"id": "again", "trigger": "shoot_again", "seconds": 1, "priority": 7, "tracks": [
  {"message": {"title": "AGAIN", "boardMode": "full_board_takeover", "seconds": 1}}]},
{"id": "tilt", "trigger": "tilt", "seconds": 1, "priority": 10, "tracks": [
  {"message": {"title": "TILT", "boardMode": "full_board_takeover", "seconds": 1}}]},
{"id": "wait", "trigger": "wait", "seconds": 1.6, "loop": true, "priority": 1,
 "cancelOnEvents": ["launch"], "tracks": [
  {"message": {"title": "READY", "boardMode": "message_bay", "seconds": 1.6,
               "stripHoldSec": 1.2}}]})";
  const pack::TableSpec spec = showSpec(kCallouts, R"("showPolicy": {
    "playfieldPopupsEnabled": false,
    "channels": {"popup": {"enabled": false}, "hud": {"maxQueueDepth": 3,
      "minHoldBeforeInterruptSec": 0.45,
      "contrastRule": {"backdropFill": "#030610D9", "titleCoreColor": "#FFFDF5"},
      "transitions": {"zoom_slam": {"enterSec": 0.22, "exitSec": 0.16, "scalePeak": 1.18,
                                    "easing": "easeOutBack"},
                      "fade": {"enterSec": 0.16, "exitSec": 0.14}}}}},
  )");
  const pack::BoardRules& rules = spec.presentation.policy.board;
  CHECK(spec.presentation.policy.popupsOff);
  CHECK(rules.glassAlpha == 0xD9 && rules.glass.blue == 16 && rules.title.blue == 245);
  pack::PackGame game(spec);
  pack::PackShows shows;
  const auto run = [&](double seconds, const char* moment = nullptr) {
    const int steps = std::max(1, static_cast<int>(seconds / pack::PackGame::kStepSeconds));
    for (int i = 0; i < steps; ++i) {
      stepShows(game, shows, i == 0 ? moment : nullptr);
    }
  };
  const auto up = [&shows]() -> std::string_view {
    const pack::BoardItem* item = shows.board().item;
    return item != nullptr ? std::string_view(item->title.data()) : std::string_view();
  };
  run(0.1);
  CHECK(shows.boarded() && up().empty());
  run(0.01, "low");
  CHECK(up() == "LOW 1,234,000");
  CHECK(std::string_view(shows.board().item->stripBadge.data()) == "+1,234,000");
  CHECK(shows.popups().empty());  // Nothing over the playfield.
  // A greater one waits for the least hold, then takes over.
  run(0.2, "mid");
  CHECK(up() == "LOW 1,234,000");
  run(0.3);
  CHECK(up() == "MID");
  // A lesser one is not heard of again.
  run(0.01, "low");
  run(1.5);
  CHECK(up().empty());
  // Ten ends everything, at once.
  run(0.01, "big");
  run(0.1, "mid");
  run(0.01, "tilt");
  CHECK(up() == "TILT");
  run(1.5);
  CHECK(up().empty());
  // The bonus is told before the next ball.
  run(0.01, "shoot_again");
  run(0.01, "bonus");
  run(1.3);
  CHECK(up() == "AGAIN" || up() == "BONUS");
  shows.reset();
  run(0.1);
  game.step({});
  game.raiseMoment("shoot_again");
  game.raiseMoment("bonus");
  shows.observe(game);
  CHECK(up() == "BONUS");
  run(1.3);
  CHECK(up() == "AGAIN");
  // A wide takeover holds for its own time, the strip for the strip's.
  run(2.0);
  run(1.6, "big");
  CHECK(up() == "BIG" && shows.board().phase == pack::LedBoard::Phase::Exit);
  run(1.0);
  shows.setStrip(true);
  run(0.7, "low");
  CHECK(up().empty());  // 0.5 s and the way out.
  shows.setStrip(false);
  run(0.7, "low");
  CHECK(!up().empty());
  run(1.0);
  // A looping line stays through its rounds, and goes when it is told.
  shows.setStrip(true);
  run(0.01, "wait");
  const std::uint32_t first = shows.board().item->serial;
  for (int i = 0; i < 4; ++i) {
    run(1.6);
    CHECK(up() == "READY");
    run(0.01, "wait");
    CHECK(up() == "READY" && shows.board().item->serial == first);
  }
  run(0.01, "launch");
  CHECK(up().empty());
  // Reduce motion: every way in is a fade.
  shows.setReduceMotion(true);
  run(0.05, "big");
  CHECK(shows.board().transition == pack::BoardTransition::Fade);
}

// The ball's end on the board: the lost-ball line takes over, then the bonus,
// and what had been earned follows them (show_overlap_policy.json: the bonus
// is protected, and lower awards queue behind).
void packCheckLedBallEnd() {
  constexpr std::string_view kCallouts = R"(
{"id": "readout", "trigger": "readout", "seconds": 1, "priority": 5, "tracks": [
  {"message": {"boardMode": "full_board_takeover", "title": "READOUT", "seconds": 1}}]},
{"id": "drain", "trigger": "drain", "seconds": 1, "priority": 6, "tracks": [
  {"message": {"boardMode": "full_board_takeover", "title": "DRAINED", "seconds": 1}}]},
{"id": "bonus", "trigger": "bonus", "seconds": 1, "priority": 7, "tracks": [
  {"message": {"boardMode": "full_board_takeover", "title": "BONUS", "seconds": 1}}]},
{"id": "again", "trigger": "shoot_again", "seconds": 1, "priority": 7, "tracks": [
  {"message": {"boardMode": "full_board_takeover", "title": "AGAIN", "seconds": 1}}]},
{"id": "tower", "trigger": "tower", "seconds": 1, "priority": 7, "tracks": [
  {"message": {"boardMode": "full_board_takeover", "title": "TOWER", "seconds": 1}}]},
{"id": "jackpot", "trigger": "jackpot", "seconds": 1, "priority": 7, "tracks": [
  {"message": {"boardMode": "full_board_takeover", "title": "JACKPOT", "seconds": 1}}]},
{"id": "extra", "trigger": "extra", "seconds": 1, "priority": 8, "tracks": [
  {"message": {"boardMode": "full_board_takeover", "title": "EXTRA", "seconds": 1}}]},
{"id": "super", "trigger": "super", "seconds": 2, "priority": 9, "tracks": [
  {"message": {"boardMode": "full_board_takeover", "title": "SUPER", "seconds": 2}}]},
{"id": "over", "trigger": "game_over", "seconds": 1, "priority": 11, "tracks": [
  {"message": {"boardMode": "full_board_takeover", "title": "OVER", "seconds": 1}}]})";
  const pack::TableSpec spec = showSpec(kCallouts, R"("showPolicy": {
    "channels": {"hud": {"maxQueueDepth": 3, "minHoldBeforeInterruptSec": 0.45}}},
  )");
  // The titles shown, in order, when `before` is up or waiting and then the
  // moments of one step `at` the drain arrive.
  const auto shown = [&spec](std::initializer_list<const char*> before,
                             std::initializer_list<const char*> at, double played = 0.1) {
    pack::PackGame game(spec);
    pack::PackShows shows;
    std::vector<std::string> said;
    std::uint32_t serial = 0;
    const auto step = [&](std::initializer_list<const char*> moments) {
      game.step({});
      for (const char* m : moments) {
        game.raiseMoment(m);
      }
      shows.observe(game);
    };
    const auto steps = [](double s) { return static_cast<int>(s / pack::PackGame::kStepSeconds); };
    step(before);
    for (int i = 0; i < steps(played); ++i) {
      step({});
    }
    step(at);
    for (int i = 0; i < steps(12.0); ++i) {
      const pack::BoardItem* item = shows.board().item;
      if (item != nullptr && item->serial != serial) {
        serial = item->serial;
        said.emplace_back(item->title.data());
      }
      step({});
    }
    return said;
  };
  using Said = std::vector<std::string>;
  // A passing readout goes; the lost-ball line does not wait for it.
  CHECK(shown({"readout"}, {"drain", "bonus"}) == Said({"DRAINED", "BONUS"}));
  // Earned on the step the ball drained: the bonus raising the tower.
  CHECK(shown({}, {"drain", "bonus", "tower"}) == Said({"DRAINED", "BONUS", "TOWER"}));
  // A jackpot still up, and an extra ball still waiting.
  CHECK(shown({"jackpot"}, {"drain", "bonus"}) == Said({"DRAINED", "BONUS", "JACKPOT"}));
  CHECK(shown({"extra", "jackpot"}, {"drain", "bonus", "shoot_again"}) ==
        Said({"DRAINED", "BONUS", "AGAIN", "EXTRA", "JACKPOT"}));
  // One that has had all its time is not said twice.
  CHECK(shown({"jackpot"}, {"drain", "bonus"}, 1.05) == Said({"DRAINED", "BONUS"}));
  // A priority 9 line up: the ball's end does not wait for it.
  CHECK(shown({"super"}, {"drain", "bonus"}) == Said({"DRAINED", "BONUS", "SUPER"}));
  // A full queue never loses the bonus.
  const Said full = shown({}, {"drain", "bonus", "super", "extra", "extra", "jackpot", "tower"});
  CHECK(full.size() >= 2 && full[0] == "DRAINED" && full[1] == "BONUS");
  // Game over ends what was still to come.
  pack::PackGame game(spec);
  pack::PackShows shows;
  stepShows(game, shows, "jackpot");
  game.step({});
  game.raiseMoment("drain");
  game.raiseMoment("bonus");
  shows.observe(game);
  stepShows(game, shows, "game_over");
  for (int i = 0; i < 600; ++i) {
    stepShows(game, shows);
    const pack::BoardItem* item = shows.board().item;
    CHECK(item == nullptr || std::string_view(item->title.data()) == "OVER");
  }
}

// A light show sounds a part's noise at the hit's own strength and from the
// part that was hit, not from the first part that shares the sound.
void packCheckShowSoundsWhereHit() {
  const pack::TableSpec spec = EndOfBall::shipped();
  std::map<std::string, pack::Clip> clips;
  for (const pack::SoundFile& s : spec.sounds) {
    for (const std::string& file : s.takes) {
      clips[file] = level(file.starts_with("sfx_slingshot_s")   ? 0.1F
                          : file.starts_with("sfx_slingshot_h") ? 0.9F
                          : file.starts_with("sfx_spinner")     ? 0.5F
                                                                : 0.0F,
                          4000);
    }
  }
  // What is first heard after the ball is set down so: left, right.
  const auto strike = [&](Vec2 at, Vec2 velocity) {
    pack::PackGame game(spec);
    pack::PackShows shows;
    pack::SoundBoard board;
    board.load(spec, clips);
    game.step({});
    shows.observe(game);
    game.placeBall(0, at, velocity);
    for (int i = 0; i < 240; ++i) {
      game.step({});
      shows.observe(game);
      board.step(game, &shows);
      for (std::size_t k = 0; k < shows.sounds().size(); ++k) {
        board.showSound(shows.sounds()[k], shows.soundX(k));
      }
      const auto out = render(board.mixer(), 200);
      if (out[0] != 0.0F || out[1] != 0.0F) {
        return std::pair{out[0], out[1]};
      }
    }
    CHECK(false);
    return std::pair{0.0F, 0.0F};
  };

  // A soft touch on the right slingshot's face, from up and to its left.
  const pack::Element& sling = spec.elements[static_cast<std::size_t>(spec.findElement("sling_right"))];
  const Vec2 a = sling.points.front();
  const Vec2 b = sling.points.back();
  const float length = std::hypot(b.x - a.x, b.y - a.y);
  Vec2 out{-(b.y - a.y) / length, (b.x - a.x) / length};
  if (out.x > 0.0F) {
    out = {-out.x, -out.y};
  }
  const float away = spec.ballRadius + sling.radius + 3.0F;
  const auto soft = strike({(a.x + b.x) * 0.5F + out.x * away,
                                           (a.y + b.y) * 0.5F + out.y * away},
                           {-out.x * 150.0F, -out.y * 150.0F});
  CHECK(soft.second > 0.0F && soft.second < 0.1F);  // The soft take,
  CHECK(soft.second > soft.first);                  // from the right.

  const pack::Element& spinner =
      spec.elements[static_cast<std::size_t>(spec.findElement("spinner_ferris_orbit"))];
  // Going into a spinner there is no cue, only the show's sound.
  const auto spun = strike({spinner.center.x, spinner.center.y + spinner.radius + 15.0F},
                           {0.0F, -700.0F});
  CHECK(spinner.center.x > spec.width * 0.5F && spun.second > spun.first);
}

// What a saved game brings back: nothing said twice, and the serve's show.
void packCheckAbyssAfterLoading() {
  pack::PackGame game(EndOfBall::shipped());
  const auto told = [](const pack::PackGame& g, std::string_view name) {
    return std::ranges::any_of(g.moments(),
                               [name](const pack::Moment& m) { return m.name == name; });
  };
  run(game, 0.1);
  game.addScore(1'500'000);  // Raises the tower.
  bool warned = false;
  for (int i = 0; i < static_cast<int>(40.0 / pack::PackGame::kStepSeconds) && !warned; ++i) {
    game.step({});
    warned = told(game, "tower_ending");
  }
  CHECK(warned);
  CHECK(game.ballAwaitingLaunch());

  pack::PackGame loaded(EndOfBall::shipped());
  CHECK(loaded.load(game.save()));
  pack::PackShows shows;
  shows.observe(loaded);  // As the shell does on loading.
  CHECK(shows.playing("ball_serve"));
  CHECK(shows.board().item != nullptr &&
        std::string_view(shows.board().item->subtitle.data()) == "BONUS 1X  SURGE 1X");
  bool again = false;
  for (int i = 0; i < 240; ++i) {
    loaded.step({});
    again = again || told(loaded, "tower_ending");
  }
  CHECK(!again);
}

// The phone strip's two phases, and the tall board's lines per table.
void packCheckStripPhasesAndPlacement() {
  EndOfBall t;
  // What the strip's two bays say for `moment`, at `share` of its hold.
  const auto says = [&t](const char* moment, float share) {
    t.game.step({});  // Forgets the moment asked about before,
    t.shows.reset();   // and what the board still had of it.
    t.game.raiseMoment(moment, 1'500'000);
    t.shows.observe(t.game);
    const pack::BoardItem* item = t.shows.board().item;
    CHECK(item != nullptr);
    if (item == nullptr) {
      return std::pair<std::string, std::string>();
    }
    const pack::StripWords words = pack::stripWords(*item, item->stripHold * share);
    return std::pair{std::string(words.left), std::string(words.right)};
  };
  using Bays = std::pair<std::string, std::string>;
  // Tiers 7 to 11: the title, then the second phrase, half the time each.
  CHECK(says("jackpot:maw", 0.2F) == Bays("MAW JACKPOT!", "+1,500,000"));
  CHECK(says("jackpot:maw", 0.7F) == Bays("KEEP SHOOTING!", "+1,500,000"));
  CHECK(says("super_lit:maw", 0.7F) == Bays("SHOOT THE MAW!", "JAW OPEN"));
  // Tiers 5 and 6: one phrase and its badge, throughout.
  CHECK(says("drain", 0.2F) == Bays("BALL 1 DRAINED", "TALLYING"));
  CHECK(says("drain", 0.9F) == Bays("BALL 1 DRAINED", "TALLYING"));

  const pack::BoardRules& abyss = t.game.spec().presentation.policy.board;
  CHECK(abyss.line1Y == 0.566F && abyss.line2Y == 0.680F && abyss.bulbsY == 0.736F);
  // A table of its own placement, without ornament; and one without bulbs.
  const auto placed = [](const char* bulbs) {
    const std::string policy =
        std::string(R"("showPolicy": {"channels": {"hud": {
          "widePanelPlacement": {"line1YNorm": 0.566, "line2YNorm": 0.680,
                                 "ornamentalDividerKeepoutYNorm": [0.604, 0.638]},
          "widePanelPlacementByTable": {"test": {"line1YNorm": 0.597, "line2YNorm": 0.670,
            "ornamentalDividerKeepoutYNorm": null, )") +
        bulbs + "}}}}},";
    return showSpec(R"({"id": "a", "trigger": "a", "seconds": 1, "tracks": []})", policy)
        .presentation.policy.board;
  };
  const pack::BoardRules neon = placed(R"("hasStatusBulbs": true, "statusBulbsYNorm": 0.720)");
  CHECK(neon.line1Y == 0.597F && neon.line2Y == 0.670F && neon.bulbsY == 0.720F);
  CHECK(neon.hasBulbs);
  CHECK(!placed(R"("hasStatusBulbs": false, "statusBulbsYNorm": null)").hasBulbs);

  pack::DesignScreen where;
  where.panel = {100.0F, 0.0F, 500.0F, 1000.0F};
  where.message = {200.0F, 529.0F, 255.0F, 77.0F};
  where.detail = {200.0F, 638.0F, 255.0F, 89.0F};
  where.jewels[0] = {250.0F, 727.0F, 30.0F, 30.0F};
  const auto middle = [](const screen::Rect& r) { return r.y + r.h * 0.5F; };
  for (const pack::BoardRules& rules : {abyss, neon}) {
    const pack::PanelBays bays = pack::panelBays(where, rules);
    CHECK(std::abs(middle(bays.upper) - rules.line1Y * 1000.0F) < 0.01F);
    CHECK(std::abs(middle(bays.lower) - rules.line2Y * 1000.0F) < 0.01F);
    CHECK(bays.upper.y + bays.upper.h <= bays.lower.y + 0.01F);
    CHECK(std::abs(middle(pack::jewelAt(where, rules, 0)) - rules.bulbsY * 1000.0F) < 0.01F);
  }
  CHECK(pack::jewelAt(where, placed(R"("hasStatusBulbs": false)"), 0).w == 0.0F);
  where.panel = {};  // The phone's strip keeps its own jewels.
  CHECK(pack::jewelAt(where, neon, 0).y == 727.0F);
}

// Whether the frame loop must go on feeding the device: the fade into a pause
// has to be rendered, and after it nothing of a paused table sounds.
void packCheckMixerBusy() {
  const pack::Clip tone = level(0.5F, 48000);
  pack::ClipMixer mixer;
  CHECK(!mixer.busy());
  mixer.play(tone, 1.0F);
  CHECK(mixer.busy());
  (void)render(mixer, 100);
  mixer.setPaused(true);
  CHECK(mixer.busy());
  (void)render(mixer, 4800);  // Twice the fade.
  CHECK(!mixer.busy());
  mixer.setPaused(false);
  CHECK(mixer.busy());
  (void)render(mixer, 96000);
  CHECK(!mixer.busy());
  mixer.setMusic(&tone, 1.0F);
  CHECK(mixer.busy());
}

// What a table with four flippers, a plunger on the left, no slingshots and a
// rising obstacle its rules time needs of the engine.
constexpr std::string_view kLeftTable = R"json({
"format": 1, "id": "left", "title": "Left",
"width": 720, "height": 960, "ballDiameter": 22,
"plunger": {"ball": [53, 645]},
"art": {"background": "bg.png", "ball": "ball.png"},
"elements": [
 {"type": "wall", "closed": true, "points": [[30,20],[690,20],[690,955],[30,955]]},
 {"type": "wall", "points": [[76,955],[76,326]]},
 {"type": "wall", "points": [[31,657],[75,657]]},
 {"type": "flipper", "id": "low_left", "button": "left", "pivot": [274,868], "length": 93,
  "baseRadius": 14, "tipRadius": 7, "restDeg": 24, "activeDeg": -32},
 {"type": "flipper", "id": "low_right", "button": "right", "pivot": [508,844], "length": 95,
  "baseRadius": 14, "tipRadius": 7, "restDeg": 152, "activeDeg": 208},
 {"type": "flipper", "id": "wing", "button": "left", "pivot": [134,720], "length": 66,
  "baseRadius": 11, "tipRadius": 6, "restDeg": 36, "activeDeg": -22},
 {"type": "flipper", "id": "mid", "button": "right", "pivot": [628,496], "length": 66,
  "baseRadius": 11, "tipRadius": 6, "restDeg": 140, "activeDeg": 198},
 {"type": "drain", "center": [387,944], "size": [150,20]},
 {"type": "riser", "id": "anvil", "center": [323,196], "radius": 27, "seconds": 0.62, "hold": 0}
],
"sprites": [
 {"id": "gear", "image": "g.png", "x": 580, "y": 100, "w": 96, "h": 96, "pivot": [628,148]},
 {"id": "crown", "image": "c.png", "x": 400, "y": 200, "w": 80, "h": 60, "pivot": [440,230]}
],
"shows": [
 {"id": "turn", "trigger": "turn", "seconds": 1, "priority": 1, "tracks": [
  {"toy": "crown", "angle": [[0, 0], [0.5, -28], [1, -28]]},
  {"toy": "gear", "rpm": [[0, 36], [1, 36]]}]}
],
"rules": []
})json";

void packCheckLeftTable() {
  pack::PackGame game(load(std::string(kLeftTable)));
  const auto part = [&game](std::string_view id) {
    return static_cast<std::size_t>(game.spec().findElement(id));
  };
  run(game, 0.5);
  // Each button moves both of its flippers and neither of the other's.
  run(game, 0.2, {.leftFlipper = true});
  CHECK(game.elementPose(part("low_left")).angle != 0.0F);
  CHECK(game.elementPose(part("wing")).angle != 0.0F);
  CHECK(game.elementPose(part("low_right")).angle == 0.0F);
  CHECK(game.elementPose(part("mid")).angle == 0.0F);
  run(game, 0.2);
  run(game, 0.2, {.rightFlipper = true});
  CHECK(game.elementPose(part("low_right")).angle != 0.0F);
  CHECK(game.elementPose(part("mid")).angle != 0.0F);
  CHECK(game.elementPose(part("wing")).angle == 0.0F);
  // The plunger on the left sends the ball up its own lane.
  CHECK(game.ballAwaitingLaunch());
  run(game, 1.2, {.plunger = true});
  run(game, 0.3);
  CHECK(!game.ballAwaitingLaunch());
  CHECK(game.balls().at(0).position.x < 76.0F);
  CHECK(game.balls().at(0).position.y < 400.0F);

  // With no hold of its own it stays up, through a multiball and after,
  // until it is told to go down.
  game.raise("anvil");
  run(game, 1.0);
  CHECK(game.riserHeight(part("anvil")) == 1.0F);
  CHECK(game.riserSecondsLeft("anvil") == 0.0);
  game.startMultiball(2);
  run(game, 1.0);
  CHECK(game.isRaised("anvil"));
  game.lower("anvil");
  CHECK(!game.isRaised("anvil"));
  run(game, 1.0);
  CHECK(game.riserHeight(part("anvil")) == 0.0F);
}

void packCheckToyTracks() {
  pack::PackGame game(load(std::string(kLeftTable)));
  pack::PackShows shows;
  const auto gear = static_cast<std::size_t>(game.spec().findSprite("gear"));
  const auto crown = static_cast<std::size_t>(game.spec().findSprite("crown"));
  stepShows(game, shows);
  CHECK(!shows.spriteAngle(crown));
  stepShows(game, shows, "turn");
  for (int i = 0; i < 90; ++i) {
    stepShows(game, shows);
  }
  CHECK(shows.spriteAngle(crown) && *shows.spriteAngle(crown) < -27.9F);
  CHECK(shows.spriteSpin(gear) != 0.0F);
  CHECK(shows.spriteSpin(crown) == 0.0F);
}

}  // namespace

namespace {

// Flashes of one light as WCAG has them: it brightens by `by` from the darkest
// it has been since it last dimmed by as much. Counted here on what is shown.
struct Flashes {
  float by = 0.1F;
  float low = 0.0F;
  float high = 0.0F;
  bool up = false;
  std::vector<int> at;
  void see(int step, float level) {
    if (up) {
      high = std::max(high, level);
      if (level <= high - by) {
        up = false;
        low = level;
      }
      return;
    }
    low = std::min(low, level);
    if (level >= low + by - 1.0e-4F) {
      up = true;
      high = level;
      at.push_back(step);
    }
  }
};

// The most steps in one second at which any of these began a flash.
int inASecond(std::initializer_list<const Flashes*> lights) {
  std::vector<int> at;
  for (const Flashes* light : lights) {
    at.insert(at.end(), light->at.begin(), light->at.end());
  }
  std::ranges::sort(at);
  at.erase(std::unique(at.begin(), at.end()), at.end());
  int most = 0;
  for (std::size_t i = 0, first = 0; i < at.size(); ++i) {
    while (at[i] - at[first] >= 120) {
      ++first;
    }
    most = std::max(most, static_cast<int>(i - first + 1));
  }
  return most;
}

}  // namespace

// Without reduce motion each place of the table brightens at most three times
// in any second, whatever makes it, and places apart do not wait for each other.
void packCheckFlashPlaces() {
  using pack::FlashPlaces;
  FlashPlaces places;
  const auto top = FlashPlaces::round({50, 50}, 40, 600, 1000);
  const auto bottom = FlashPlaces::round({550, 950}, 40, 600, 1000);
  CHECK(places.allows(top, 0, 0));
  places.note(top, 0, false);
  places.note(top, 0, false);  // The same step is one flash.
  places.note(top, 10, false);
  CHECK(places.allows(top, 20, 0));
  places.note(top, 20, false);
  CHECK(!places.allows(top, 119, 0));
  CHECK(!places.allows(FlashPlaces::all(), 119, 0));
  CHECK(places.allows(bottom, 119, 0));
  CHECK(!places.allows(top, FlashPlaces::kSecond - 1, 0));
  CHECK(places.allows(top, FlashPlaces::kSecond, 0));
  places.note(bottom, 200, true);
  CHECK(!places.allows(bottom, 249, 50) || places.allows(bottom, 250, 50));
  CHECK(!places.allows(bottom, 249, 50));
  // A push is a flash of every place, also beside a light of the same step.
  places.reset();
  places.notePush(300);
  places.note(top, 300, false);
  places.note(top, 320, false);
  CHECK(!places.allows(top, 340, 0));
  CHECK(places.allows(bottom, 340, 0));

  // Whatever is asked, no place passes three in any second.
  {
    FlashPlaces busy;
    std::array<std::vector<std::uint64_t>, FlashPlaces::kCells> rose;
    std::uint32_t noise = 54321;
    const auto draw = [&noise](std::uint32_t below) {
      noise = noise * 1103515245U + 12345U;
      return (noise >> 16) % below;
    };
    for (std::uint64_t step = 0; step < 6000; ++step) {
      for (int source = 0; source < 3; ++source) {
        const Vec2 at{static_cast<float>(draw(600)), static_cast<float>(draw(1000))};
        const auto lit = draw(8) == 0 ? FlashPlaces::all()
                                         : FlashPlaces::round(at, 90.0F, 600, 1000);
        const bool large = draw(2) == 0;
        if (!busy.allows(lit, step, large ? 50 : 0)) {
          continue;
        }
        busy.note(lit, step, large);
        for (std::size_t i = 0; i < FlashPlaces::kCells; ++i) {
          if (lit[i] && (rose[i].empty() || rose[i].back() != step)) {
            rose[i].push_back(step);
          }
        }
      }
    }
    for (const auto& steps : rose) {
      CHECK(steps.size() >= 50);
      for (std::size_t i = 3; i < steps.size(); ++i) {
        CHECK(steps[i] - steps[i - 3] >= FlashPlaces::kSecond);
      }
    }
  }

  // A slow rise is one flash however small its steps; a wavering none.
  pack::Swing swing;
  int asked = 0;
  for (int i = 0; i <= 100; ++i) {
    CHECK(swing.gate(static_cast<float>(i) * 0.01F, 0.1F, [&] { return ++asked > 0; }));
  }
  CHECK(asked == 1);
  swing.start(0.5F);
  CHECK(swing.gate(0.56F, 0.1F, [] { return false; }));
  CHECK(!swing.gate(0.61F, 0.1F, [] { return false; }));

  // The room light and two flashers far apart, switched at random.
  std::string json = showTable("");
  const std::size_t at = json.find(R"({"id": "word_a")");
  json.insert(at, R"({"id": "flasher_a", "image": "a.png", "x": 0, "y": 40, "w": 20, "h": 20},
 {"id": "flasher_b", "image": "a.png", "x": 580, "y": 940, "w": 20, "h": 20},
 )");
  std::string error;
  const auto spec = pack::loadTable(json, error);
  CHECK(error.empty() && spec);
  if (!spec) {
    return;
  }
  const auto a = static_cast<std::size_t>(spec->findLamp("flasher_a"));
  const auto b = static_cast<std::size_t>(spec->findLamp("flasher_b"));
  for (const bool room : {false, true}) {
    pack::PackGame game(*spec);
    pack::PackLights lights;
    Flashes deck;
    Flashes one{.by = 0.05F};
    Flashes two{.by = 0.05F};
    std::uint32_t noise = 12345;
    for (int i = 0; i < 6000; ++i) {
      noise = noise * 1103515245U + 12345U;
      if (room) {
        game.setDeckLight(static_cast<float>((noise >> 16) % 11) / 10.0F);
      }
      // Both on and off together, often.
      game.setLamp("flasher_a", i % 12 < 6 ? 1 : 0);
      game.setLamp("flasher_b", i % 12 < 6 ? 1 : 0);
      game.step({});
      lights.observe(game);
      deck.see(i, lights.deck());
      one.see(i, lights.look(a).level);
      two.see(i, lights.look(b).level);
    }
    CHECK(inASecond({&deck, &one}) <= 3);
    CHECK(inASecond({&deck, &two}) <= 3);
    // Neither waits for the other: each has its own flashes.
    CHECK(room || (inASecond({&one}) >= 1 && inASecond({&one}) <= 3));
    CHECK(room || (one.at.size() >= 40 && two.at.size() >= 40));
  }
}

// The Maw's super jackpot darkens the room and brings it up again within a
// third of a second: the room's light follows, after the flashers beside it.
// The scenes behind messages, the jewels' words, and one message handing the
// board to the next with no score between.
void packCheckBoardScenes() {
  for (const char* table : {"abyss_carnival", "molten_sugar_kingdom", "neon_monster_jam"}) {
    std::ifstream file(std::string(PINBALL_TABLES_DIR) + "/" + table + "/table.json");
    std::string error;
    const auto spec = pack::loadTable(std::string{std::istreambuf_iterator<char>(file), {}}, error);
    CHECK(spec.has_value());
    if (!spec) {
      continue;
    }
    const auto& scenes = spec->presentation.scenes;
    CHECK(scenes.size() >= 9);
    std::vector<bool> used(scenes.size(), false);
    for (const auto& message : spec->messages) {
      if (message.scene >= 0) {
        used[static_cast<std::size_t>(message.scene)] = true;
      }
    }
    CHECK(std::ranges::count(used, false) == 0);
    std::array<pack::ScenePart, pack::kSceneSprites> parts{};
    std::array<pack::ScenePart, pack::kSceneSprites> later{};
    for (const auto& scene : scenes) {
      // A looping scene comes round, and with less motion it stands still.
      const std::size_t n = pack::placeScene(scene, 0.3F, 1.0F, false, parts);
      CHECK(n > 0);
      CHECK(pack::placeScene(scene, 0.3F + scene.cycle, 1.0F, false, later) == n);
      CHECK(std::abs(parts[0].x - later[0].x) < 0.001F);
      CHECK(std::abs(parts[0].alpha - later[0].alpha) < 0.001F);
      const std::size_t still = pack::placeScene(scene, 1.0F, 1.0F, true, parts);
      CHECK(pack::placeScene(scene, 1.4F, 1.0F, true, later) == still);
      for (std::size_t i = 0; i < still; ++i) {
        CHECK(parts[i].x == later[i].x && parts[i].degrees == later[i].degrees);
      }
      CHECK(pack::placeScene(scene, 0.0F, 1.0F, true, parts) == 0);
    }
  }

  using pack::JewelPattern;
  const auto lit = [](const std::array<pack::Jewel, pack::kJewels>& j) {
    return std::ranges::count_if(j, [](const pack::Jewel& b) { return b.frame > 0; });
  };
  CHECK(lit(pack::jewelsAt(JewelPattern::Off, 3.0, 6, false)) == 0);
  CHECK(lit(pack::jewelsAt(JewelPattern::Progress, 3.0, 2, false)) == 2);
  CHECK(pack::jewelsAt(JewelPattern::Chase, 0.0, 0, false)[0].frame == 1);
  CHECK(pack::jewelsAt(JewelPattern::Chase, 0.25, 0, false)[0].frame == 2);
  CHECK(pack::jewelsAt(JewelPattern::Chase, 0.25, 0, true)[0].frame == 1);
  // At the pace the table asks for.
  constexpr pack::Policy::JewelRates kSlow{2.4, 1.2, 2.8, 1.4};
  CHECK(pack::jewelsAt(JewelPattern::Chase, 0.25, 0, false, kSlow)[0].frame == 1);
  CHECK(pack::jewelsAt(JewelPattern::Chase, 0.45, 0, false, kSlow)[0].frame == 2);
  CHECK(pack::jewelsAt(JewelPattern::Burst, 0.01, 0, false)[2].frame > 0);
  CHECK(pack::jewelsAt(JewelPattern::Burst, 0.01, 0, false)[0].frame == 0);
  CHECK(lit(pack::jewelsAt(JewelPattern::Strobe, 0.0, 0, false)) == 3);
  CHECK(std::abs(pack::jewelsAt(JewelPattern::Fade, 0.0, 0, false)[0].alpha - 0.15F) < 0.001F);
  // No bulb comes on more than three times in a second, however fast the
  // design asks the arch to chase, nor in a strobe or a burst.
  const auto most = [](auto on) {
    std::vector<int> rises;
    bool was = on(0);
    for (int i = 1; i < 1200; ++i) {
      const bool is = on(i);
      if (is && !was) {
        rises.push_back(i);
      }
      was = is;
    }
    std::size_t worst = 0;
    for (std::size_t i = 0, j = 0; i < rises.size(); ++i) {
      while (rises[i] - rises[j] >= 120) {
        ++j;
      }
      worst = std::max(worst, i - j + 1);
    }
    return worst;
  };
  CHECK(most([](int i) { return pack::archBulbLit(0, i / 120.0, 2.4F); }) <= 3);
  for (const auto pattern : {JewelPattern::Strobe, JewelPattern::Burst}) {
    for (std::size_t bulb = 0; bulb < pack::kJewels; ++bulb) {
      CHECK(most([&](int i) {
              return pack::jewelsAt(pattern, i / 120.0, 0, false)[bulb].frame > 0;
            }) <= 3);
    }
  }

  // One message straight after another, and on a phone the score shown again
  // after 3.6 seconds hidden.
  pack::BoardRules rules;
  for (const bool strip : {false, true}) {
    pack::LedBoard board;
    board.setStrip(strip);
    const auto item = [&](int priority, const char* title) {
      pack::BoardItem i;
      i.priority = priority;
      i.seconds = i.stripHold = 1.5F;
      i.replacesScore = true;
      (void)std::snprintf(i.title.data(), i.title.size(), "%s", title);
      return i;
    };
    board.post(item(7, "one"));
    board.post(item(7, "two"));
    board.post(item(7, "three"));
    board.post(item(7, "four"));
    int bare = 0;
    int handed = 0;
    bool began = false;
    for (std::uint64_t step = 0; step < 720; ++step) {
      board.step(step, rules, false);
      const auto view = board.view();
      began = began || view.item != nullptr;
      bare += began && view.item == nullptr ? 1 : 0;
      handed += view.from != nullptr ? 1 : 0;
      if (view.item != nullptr && std::string_view(view.item->title.data()) == "four") {
        break;
      }
    }
    CHECK(handed > 0);
    CHECK(strip ? bare >= 144 : bare == 0);
  }

  // The breather comes before the message that would pass 3.6 s, and a gap
  // of a few steps between messages does not start the count again.
  for (const int gap : {0, 2, 60}) {
    pack::LedBoard board;
    board.setStrip(true);
    const auto item = [](const char* title) {
      pack::BoardItem i;
      i.priority = 7;
      i.seconds = i.stripHold = 1.5F;
      i.replacesScore = true;
      (void)std::snprintf(i.title.data(), i.title.size(), "%s", title);
      return i;
    };
    const std::array<const char*, 4> titles{"one", "two", "three", "four"};
    std::size_t posted = 0;
    int hidden = 0;
    int longest = 0;
    int shown = 0;
    int idle = gap;
    std::string last;
    for (std::uint64_t step = 0; step < 1800; ++step) {
      // Each is posted once the one before has left, `gap` steps later.
      if (posted < titles.size() && board.view().item == nullptr && idle++ >= gap) {
        board.post(item(titles[posted++]));
        idle = 0;
      }
      board.step(step, rules, false);
      if (const auto* up = board.view().item) {
        ++hidden;
        shown = 0;
        last = up->title.data();
      } else if (++shown >= 144) {
        hidden = 0;
      }
      longest = std::max(longest, hidden);
    }
    CHECK(last == "four");
    // 3.6 s, and the last one's way out.
    CHECK(longest <= 432 + 24);
  }
}

// A callout for the board alone.
pack::BoardItem callout(int priority, const char* title, const char* name = "",
                        float seconds = 1.5F) {
  pack::BoardItem i;
  i.priority = priority;
  i.seconds = i.stripHold = seconds;
  i.replacesScore = true;
  (void)std::snprintf(i.title.data(), i.title.size(), "%s", title);
  (void)std::snprintf(i.name.data(), i.name.size(), "%s", name[0] != '\0' ? name : title);
  return i;
}

std::string titleUp(const pack::LedBoard& board) {
  const pack::BoardItem* item = board.view().item;
  return item != nullptr ? std::string(item->title.data()) : std::string();
}

// What a table without the newer showPolicy fields gets, and what one with
// them gets.
void packCheckLedRuleFields() {
  constexpr std::string_view kShow = R"({"id": "a", "trigger": "a", "seconds": 1, "tracks": []})";
  const pack::TableSpec bare = showSpec(kShow, R"("showPolicy": {"channels": {
    "hud": {"minHoldBeforeInterruptSec": 0.6}, "fx": {}}},)");
  const pack::BoardRules& old = bare.presentation.policy.board;
  for (std::size_t tier = 0; tier < old.equalHold.size(); ++tier) {
    CHECK(old.equalHold[tier] == (tier <= 5 ? 0.6F : -1.0F));
    CHECK(old.mostWait[tier] < 0.0F);
  }
  for (const float over : old.greaterHold) {
    CHECK(over == 0.6F);
  }
  CHECK(old.passing == 5 && !old.dropsOldest && !old.quietMultiball && !old.breathPauses);
  CHECK(old.families.empty() && old.purges.empty() && old.guards.empty() && old.waits.empty());
  CHECK(old.mostHidden == 3.6F && old.breath == 1.2F);
  CHECK(!bare.presentation.policy.kick.present);

  const pack::TableSpec full = showSpec(kShow, R"("showPolicy": {"channels": {"hud": {
    "queueOverflowRule": "drop_lowest_tier_then_oldest_preserving_protected",
    "sameTierArbitrationByTier": {"tiers1to4": {"minHoldSec": 0},
      "tiers5to6": {"minHoldSec": 0.35, "queueWhenBelowActive": true},
      "tiers7to9": {"action": "queue_after_active_finishes"}},
    "higherTierPreemptionRule": {"preemptingTier1to4Sec": 0.1, "preemptingTier5to6Sec": 0.3,
      "preemptingTier7to8WidePanelSec": 0.5, "preemptingTier7to8PortraitStripSec": 0.8},
    "tier5MultiballQuietRule": {"enabled": true, "suppressTier5HudDuringMultiball": true},
    "maxQueueWaitSecByTier": {"tier1to4": 0, "tier5": 1, "tier9to11": null,
      "eventOverrides": {"ball_save": 1.2, "drain": null}},
    "queueInvalidationRules": {
      "sameFamilyQueueCollapse": {"families": ["jackpot:*"]},
      "purgeQueuedOnArrival": [{"whenIncomingMatches": ["drain"],
        "purgeQueuedMatching": ["all_non_protected_tiers_1_to_8"]}],
      "dequeueTruthGuards": [{"events": ["tier<=8_except_drain_bonus_shoot_again", "tier<="],
        "requireLiveCondition": "!tiltLocked && !gameOver"}]}},
    "fx": {"cameraShake": {"waveform": "single_recoil_kick", "maxAmplitudeUnits": 5,
      "coalesceDuringCooldown": "higher_amplitude_wins"}}}},)");
  const pack::BoardRules& now = full.presentation.policy.board;
  CHECK(now.equalHold[4] == 0.0F && now.equalHold[6] == 0.35F && now.equalHold[7] < 0.0F);
  CHECK(now.greaterHold[0] == 0.1F && now.greaterHold[3] == 0.8F);
  CHECK(now.passing == 4 && now.dropsOldest && now.quietMultiball);
  CHECK(now.mostWait[5] == 1.0F && now.mostWait[6] < 0.0F && now.mostWait[9] < 0.0F);
  CHECK(now.waits.size() == 2 && now.families.size() == 1);
  CHECK(now.purges.size() == 1 && now.purges[0].tier == 8);
  CHECK(now.guards.size() == 1 && now.guards[0].tier == 8);
  CHECK(now.guards[0].needs == (pack::BoardRules::kNoTilt | pack::BoardRules::kNotOver));
  const auto& kick = full.presentation.policy.kick;
  CHECK(kick.present && kick.most == 5.0F && kick.between == 0.5F && kick.firm == 0.0F);
}

// How long what is up stands before a greater one takes its place.
void packCheckLedPreemption() {
  pack::BoardRules rules;
  rules.greaterHold = {0.1F, 0.3F, 0.5F, 0.8F};
  const auto taken = [&rules](int tier, bool strip) {
    pack::LedBoard board;
    board.setStrip(strip);
    board.post(callout(tier, "under", "under", 3.0F));
    for (std::uint64_t step = 0; step < 240; ++step) {
      if (step == 1) {
        board.post(callout(tier + 1, "over", "over", 1.0F));
      }
      board.step(step, rules, false);
      if (titleUp(board) == "over") {
        return step;
      }
    }
    return std::uint64_t{0};
  };
  CHECK(taken(3, false) == 12);
  CHECK(taken(6, false) == 36);
  CHECK(taken(8, false) == 60);
  CHECK(taken(8, true) == 96);
}

void packCheckLedQuietMultiball() {
  pack::BoardRules rules;
  rules.quietMultiball = true;
  for (const bool wizard : {false, true}) {
    pack::BoardState now;
    now.balls = wizard ? 1 : 2;
    now.wizard = wizard;
    const auto heard = [&](int tier, const char* name) {
      pack::LedBoard board;
      board.post(callout(tier, name));
      board.step(0, rules, false, now);
      return titleUp(board) == name;
    };
    CHECK(!heard(5, "readout"));
    CHECK(heard(4, "readout"));
    CHECK(heard(6, "readout"));
    CHECK(heard(5, "drain"));
  }
}

// Whatever else the rules say, the ball's end is told.
void packCheckLedBallEndKept() {
  pack::BoardRules rules;
  rules.queue = 1;
  rules.quietMultiball = true;
  rules.mostWait.fill(0.0F);
  rules.waits = {{"drain", 0.0F}, {"bonus", 0.0F}};
  rules.families = {"exact_trigger_match"};
  rules.purges = {{{"tilt:warn_1"}, {"drain", "bonus", "shoot_again"}, 8}};
  rules.guards = {{{"drain", "bonus", "shoot_again"}, 8, pack::BoardRules::kNoTilt}};
  pack::BoardState now;
  now.balls = 2;
  now.tilted = true;
  pack::LedBoard board;
  board.post(callout(9, "big", "big", 2.0F));
  board.step(0, rules, false, now);
  board.post(callout(5, "drain"));
  board.post(callout(7, "bonus"));
  board.post(callout(7, "shoot_again"));
  board.post(callout(7, "tilt:warn_1"));
  board.post(callout(7, "other"));
  std::set<std::string> seen;
  for (std::uint64_t step = 1; step < 1200; ++step) {
    board.step(step, rules, false, now);
    seen.insert(titleUp(board));
  }
  CHECK(seen.contains("drain") && seen.contains("bonus") && seen.contains("shoot_again"));
}

// The drain's line on a phone: it waits for the score to be seen, without
// bringing back afterwards what stayed up meanwhile; on the last ball it does
// not wait, for game over would cut the bonus off.
void packCheckLedDrainAndBreather() {
  const pack::BoardRules rules;
  for (const int balls : {1, 0}) {
    pack::LedBoard board;
    board.setStrip(true);
    pack::BoardState now;
    std::vector<std::string> order;
    std::uint64_t drained = 0;
    for (std::uint64_t step = 0; step < 1500; ++step) {
      if (step == 0) {
        board.post(callout(9, "big", "big", 3.0F));
      }
      if (step == 300) {
        now.balls = balls;
        board.post(callout(6, "drain"));
      }
      board.step(step, rules, false, now);
      const std::string up = titleUp(board);
      if (!up.empty() && (order.empty() || order.back() != up)) {
        order.push_back(up);
        drained = up == "drain" ? step : drained;
      }
    }
    // The carried award follows only where the drain cut it short.
    CHECK(order.size() >= 2 && order[0] == "big" && order[1] == "drain");
    CHECK(balls == 1 ? order.size() == 2 && drained > 360 : drained == 300);
  }
}

// A toy that several shows turn at once goes as fast as the one that matters
// most says, never their sum (the design's per_toy_parallel_priority), and
// nothing jumps when they end.
void packCheckShowToyTurns() {
  constexpr std::string_view kTurns = R"(
{"id": "slow", "trigger": "slow", "seconds": 1, "priority": 2,
 "tracks": [{"toy": "toy", "rpm": [[0, 20], [1, 20]]}]},
{"id": "fast", "trigger": "fast", "seconds": 1, "priority": 6,
 "tracks": [{"toy": "toy", "rpm": [[0, 40], [1, 40]]}]})";
  pack::TableSpec spec = showSpec(kTurns, R"("aliases": {"toy": ["wheel"]},)");
  CHECK(spec.shows.size() == 2);
  if (spec.shows.size() != 2) {
    return;
  }
  const auto sprite = static_cast<std::size_t>(spec.findSprite("wheel"));
  pack::PackGame game(std::move(spec));
  pack::PackShows shows;
  // Degrees in one step, once the moments named have set their shows going.
  const auto turned = [&](std::initializer_list<const char*> at) {
    for (const char* moment : at) {
      stepShows(game, shows, moment);
    }
    const float was = shows.spriteSpin(sprite);
    stepShows(game, shows);
    return std::remainder(shows.spriteSpin(sprite) - was, 360.0F);
  };
  const float degrees = 6.0F * static_cast<float>(pack::PackGame::kStepSeconds);
  CHECK(std::fabs(turned({"slow"}) - 20.0F * degrees) < 0.001F);
  // Both running: the one that matters more, whichever began last.
  CHECK(std::fabs(turned({"fast"}) - 40.0F * degrees) < 0.001F);
  CHECK(std::fabs(turned({"slow"}) - 40.0F * degrees) < 0.001F);
  for (int i = 0; i < 300; ++i) {
    stepShows(game, shows);
  }
  const float rest = shows.spriteSpin(sprite);
  stepShows(game, shows);
  CHECK(shows.spriteSpin(sprite) == rest);
}

// What a table says of its design's rules is there for its script, by name.
void packCheckDesignRules() {
  const pack::TableSpec spec = showSpec("", R"("designRules": {"skill": {"tiers": [{"points": 5,
    "lit": true, "word": "SOFT"}, {"points": 9}]}, "group:a": 2},)");
  const pack::PackGame game(spec);
  CHECK(game.rule("skill.tiers.0.points").number() == 5.0);
  CHECK(game.rule("skill.tiers.1.points").number() == 9.0);
  CHECK(game.rule("skill.tiers.0.lit").boolean());
  CHECK(game.rule("skill.tiers.0.word").string() == "SOFT");
  CHECK(game.rule("skill.tiers").items().size() == 2);
  CHECK(game.rule("group:a").number() == 2.0);
  for (const char* gone : {"skill.tiers.2.points", "skill.tiers.x", "skill.tiers.0.gone",
                           "gone.gone", "group:a.gone"}) {
    CHECK(game.rule(gone).isNull());
    CHECK(game.rule(gone).number(7.0) == 7.0);
  }
  // As shipped, and a phone bar's weights with them.
  std::ifstream file(std::string(PINBALL_TABLES_DIR) + "/abyss_carnival/table.json");
  std::string error;
  auto shipped = pack::loadTable(std::string{std::istreambuf_iterator<char>(file), {}}, error);
  CHECK(shipped.has_value());
  if (!shipped) {
    return;
  }
  const auto& weights = shipped->presentation.policy.board.letters.stripWeights;
  CHECK(weights[0].smallFill == 0.68F && weights[0].peak == 1.0F);
  CHECK(weights[1].wideFill == 0.72F && weights[1].halo == 0.6F);
  CHECK(weights[2].wideFill == 0.86F && weights[2].smallFill == 0.80F);
  CHECK(weights[2].frame == 2.6F && weights[2].peak == 1.2F);
  const pack::PackGame abyss(std::move(*shipped));
  CHECK(abyss.rule("multiballPacing.ferrisPodsForMultiball").number() == 2.0);
  CHECK(abyss.rule("multiballLampFocus.nonTargetDotScale").number() == 0.65);
  CHECK(abyss.rule("skillShot.tiers.soft.points").number() == 500000.0);
}

// The table's push: one at a time. A light one keeps half a second from the one
// before it; a firm one waits for no light one, and of two within a second the
// second is smaller, so that it is no flash.
void packCheckShowKick() {
  constexpr std::string_view kShakes = R"(
{"id": "soft", "trigger": "soft", "seconds": 1, "priority": 5,
 "tracks": [{"shake": {"units": 2, "seconds": 0.2}}]},
{"id": "hard", "trigger": "hard", "seconds": 1, "priority": 5,
 "tracks": [{"shake": {"units": 9, "seconds": 0.2}}]})";
  const pack::TableSpec spec = showSpec(kShakes, R"("showPolicy": {"channels": {"fx": {
    "cameraShake": {"waveform": "single_recoil_kick", "maxAmplitudeUnits": 6,
      "majorPreemptsMinorCooldown": true, "majorThresholdUnits": 3, "minorCooldownSec": 0.5,
      "majorMinIntervalSec": 0.5, "majorFullStrengthCooldownSec": 1,
      "secondMajorWithinOneSecAmplitudeScale": 0.48,
      "secondMajorWithinOneSecMaxUnits": 2.8}}}},)");
  // The furthest of each push, and the step it began.
  const auto pushes = [&spec](std::map<int, const char*> at) {
    pack::PackGame game(spec);
    pack::PackShows shows;
    std::vector<std::pair<int, float>> found;
    bool out = false;
    for (int i = 0; i < 240; ++i) {
      stepShows(game, shows, at.contains(i) ? at[i] : nullptr);
      const float x = shows.shake().x;
      CHECK(x >= 0.0F && x <= 6.001F);
      if (x > 0.0F) {
        if (!out) {
          found.emplace_back(i, 0.0F);
        }
        found.back().second = std::max(found.back().second, x);
      }
      out = x > 0.0F;
    }
    return found;
  };
  const auto apart = pushes({{1, "soft"}, {31, "soft"}, {59, "soft"}, {62, "soft"}});
  CHECK(apart.size() == 2 && apart[1].first - apart[0].first >= 60);
  // It goes on from where the light one has the table.
  const auto over = pushes({{1, "soft"}, {4, "hard"}});
  CHECK(over.size() == 1 && over[0].second > 5.0F);
  const auto waiting = pushes({{1, "soft"}, {31, "hard"}});
  CHECK(waiting.size() == 2 && waiting[1].first <= 33 && waiting[1].second > 5.0F);
  const auto weaker = pushes({{1, "hard"}, {4, "soft"}});
  CHECK(weaker.size() == 1 && weaker[0].second > 5.0F);
  const auto tooSoon = pushes({{1, "hard"}, {40, "hard"}});
  CHECK(tooSoon.size() == 1);
  const auto second = pushes({{1, "hard"}, {90, "hard"}});
  CHECK(second.size() == 2 && second[1].second > 2.0F && second[1].second <= 2.801F);
  const auto later = pushes({{1, "hard"}, {130, "hard"}});
  CHECK(later.size() == 2 && later[1].second > 5.0F);

  // On a large screen every push goes that much less far, a small one too.
  pack::Policy::Kick limited = spec.presentation.policy.kick;
  CHECK(limited.drawn(1.5F) == 1.0F);  // No limit.
  limited.mostPoints = 4.5F;
  CHECK(limited.drawn(0.6F) == 1.0F);  // 3.6 points at the most.
  CHECK(std::abs(limited.drawn(1.5F) - 0.5F) < 0.001F);
}

// Balanced lines: no more of them than filling each would make, and none
// ending on a small word or holding one word at the end.
void packCheckBalancedLines() {
  const auto measure = [](std::string_view line) { return static_cast<float>(line.size()); };
  const std::vector<std::string_view> words{"HIT", "THE", "RAMPS", "TO", "LIGHT", "THE", "MAW",
                                            "AND", "SCORE"};
  const auto lines = pack::balanceLines(std::span<const std::string_view>(words), 16.0F, measure);
  CHECK(lines.size() <= 3);
  for (std::size_t i = 0; i + 1 < lines.size(); ++i) {
    CHECK(!pack::dangles(std::string_view(lines[i]).substr(lines[i].rfind(' ') + 1)));
    CHECK(measure(lines[i]) <= 16.0F);
  }
  CHECK(lines.back().find(' ') != std::string::npos);
  CHECK(pack::balanceLines(std::span<const std::string_view>(words), 100.0F, measure).size() == 1);
}

void packCheckShippedRoomCurve() {
  std::ifstream file(std::string(PINBALL_TABLES_DIR) + "/abyss_carnival/table.json");
  std::string error;
  auto spec = pack::loadTable(std::string{std::istreambuf_iterator<char>(file), {}}, error);
  CHECK(spec.has_value());
  if (!spec) {
    return;
  }
  spec->script.clear();
  pack::PackGame game(std::move(*spec));
  pack::PackShows shows;
  pack::PackLights lights;
  const auto step = [&](const char* moment) {
    stepShows(game, shows, moment);
    lights.observe(game, &shows);
  };
  for (int i = 0; i < 240; ++i) {
    step(nullptr);
  }
  step("jackpot:super");
  CHECK(shows.playing("jackpot_maw_super"));
  for (int i = 0; i < 42; ++i) {  // To 0.35 s.
    step(nullptr);
  }
  CHECK(shows.gi() > 0.9F);
  CHECK(std::abs(lights.deck() - shows.gi()) < 0.001F);
}

// A riser drawn by points sounds from their middle, a gi key may carry its own
// colour, and a clear background keeps a wash to what is painted.
void packCheckPointsRiserAndWash() {
  std::string error;
  const auto spec = pack::loadTable(R"json({"format": 1, "id": "r", "title": "R",
"width": 640, "height": 960, "ballDiameter": 22, "plunger": {"ball": [610, 900]},
"art": {"background": "bg.png", "ball": "ball.png"},
"elements": [
 {"type": "flipper", "id": "left", "button": "left", "pivot": [180,860], "length": 80,
  "baseRadius": 10, "tipRadius": 6, "restDeg": 30, "activeDeg": -30},
 {"type": "drain", "center": [300,940], "size": [560,20]},
 {"type": "riser", "id": "lift", "points": [[100,100],[140,100],[140,140],[100,140]],
  "seconds": 0.5}]})json",
                                    error);
  CHECK(error.empty() && spec);
  if (spec) {
    const auto& lift = spec->elements.at(2);
    CHECK(lift.center.x == 120.0F && lift.center.y == 120.0F);
  }
  const pack::TableSpec lit = showSpec(
      R"({"id": "g", "trigger": "x", "seconds": 1,
          "tracks": [{"gi": [[0, 1, "cyan"], [1, 0]]}]})",
      R"("presentation": {"backgroundTransparency": {"enabled": true}},)");
  CHECK(lit.presentation.washInShape);
  CHECK(!lit.shows.empty() && !lit.shows[0].tracks.empty() &&
        lit.shows[0].tracks[0].keys.at(0).coloured);
}

// The show table with a flasher, a lamp big enough that its lighting is a
// flash of the table, and whatever `more` adds.
pack::TableSpec limiterSpec(std::string_view shows, std::string_view more = {}) {
  std::string json = showTable(shows, more);
  const std::size_t at = json.find(R"({"id": "word_a")");
  CHECK(at != std::string::npos);
  json.insert(at, R"({"id": "flasher_a", "image": "a.png", "x": 0, "y": 40, "w": 20, "h": 20},
 {"id": "great", "image": "a.png", "x": 0, "y": 100, "w": 600, "h": 600},
 )");
  std::string error;
  auto spec = pack::loadTable(json, error);
  if (!error.empty()) {
    std::fprintf(stderr, "limiter table: %s\n", error.c_str());
  }
  CHECK(spec.has_value());
  return spec ? std::move(*spec) : pack::TableSpec{};
}

// The steps between one rise and the next, at its least, and the largest
// change in one step either way.
struct Rises {
  int count = 0;
  int apart = 1'000'000;
  float up = 0.0F;
  float down = 0.0F;
  float before = 0.0F;
  bool rising = false;
  int last = -1;
  std::vector<int> at;  // The steps the rises began.
  // The most rises in any second.
  [[nodiscard]] int inASecond() const {
    int most = 0;
    for (std::size_t i = 0, first = 0; i < at.size(); ++i) {
      while (at[i] - at[first] >= 120) {
        ++first;
      }
      most = std::max(most, static_cast<int>(i - first + 1));
    }
    return most;
  }
  void see(int step, float level) {
    if (level > before + 1.0e-4F && !rising) {
      if (last >= 0) {
        apart = std::min(apart, step - last);
      }
      last = step;
      ++count;
      at.push_back(step);
    }
    rising = level > before + 1.0e-4F || (rising && level >= before - 1.0e-4F);
    up = std::max(up, level - before);
    down = std::max(down, before - level);
    before = level;
  }
};

// Each of the flash limits, and each of Reduce Motion's, on its own: the deck,
// a flasher, a great lamp, and a great burst.
void packCheckFlashLimits() {
  constexpr std::string_view kFlashing = R"(
{"id": "deck", "trigger": "deck", "seconds": 0.1, "loop": true, "priority": 5,
 "tracks": [{"gi": [[0, 0], [0.02, 1], [0.05, 1], [0.07, 0]]}]},
{"id": "lamps", "trigger": "lamps", "seconds": 4, "loop": true, "priority": 5,
 "tracks": [{"lamps": "all", "order": "simultaneous", "t": 0, "hold": 0.02, "fadeOut": 0,
             "repeats": 100, "repeatInterval": 0.05}]},
{"id": "burst", "trigger": "burst", "seconds": 0.1, "loop": true, "priority": 5,
 "tracks": [{"fx": "boom", "at": [300, 700], "additive": true, "scale": [1, 2]}]})";
  constexpr std::string_view kBoom = R"("sheets": {"boom": {"image": "boom.png",
    "columns": 1, "rows": 1, "cell": [600, 600], "frames": ["boom"]}},)";
  const std::string slow =
      std::string(kBoom) + R"("presentation": {"reduceMotion": {"replaceStrobesWithFadeSec": 0.5}},)";
  constexpr int kSteps = 960;
  for (const bool soft : {false, true}) {
    const int large = soft ? 150 : 120;
    const auto play = [soft](const pack::TableSpec& spec, const char* moment, auto&& each) {
      pack::PackGame game(spec);
      pack::PackShows shows;
      pack::PackLights lights;
      shows.setReduceMotion(soft);
      lights.setReduceMotion(soft);
      for (int i = 0; i < kSteps; ++i) {
        game.step({});
        if (i == 1 && moment != nullptr) {
          game.raiseMoment(moment);
        }
        shows.observe(game);
        lights.observe(game, &shows);
        each(i, game, shows, lights);
      }
    };

    // The deck, under a show that strobes it.
    Rises deck;
    play(limiterSpec(kFlashing, kBoom), "deck",
         [&](int i, auto&, auto&, pack::PackLights& lights) { deck.see(i, lights.deck()); });
    CHECK(deck.count > 1 && (soft ? deck.apart >= large : deck.inASecond() == 3));
    CHECK(!soft || (deck.up <= 1.0F / 24.0F + 0.001F && deck.down <= 1.0F / 60.0F + 0.001F));
    // A table that asks for a slower fade with less motion gets it.
    Rises faded;
    play(limiterSpec(kFlashing, slow), "deck",
         [&](int i, auto&, auto&, pack::PackLights& lights) { faded.see(i, lights.deck()); });
    CHECK(faded.count > 0);
    CHECK(!soft || faded.up <= 1.0F / 60.0F + 0.001F);

    // A lamp that covers much of the table, under a show's strobe.
    Rises great;
    const pack::TableSpec lamps = limiterSpec(kFlashing, kBoom);
    const auto big = static_cast<std::size_t>(lamps.findLamp("great"));
    play(lamps, "lamps", [&](int i, auto&, auto&, pack::PackLights& lights) {
      great.see(i, lights.look(big).level);
    });
    CHECK(great.count > 1 && (soft ? great.apart >= large : great.inASecond() == 3));

    // A flasher the rules switch far too often.
    Rises flasher;
    const auto dome = static_cast<std::size_t>(lamps.findLamp("flasher_a"));
    pack::PackGame game(lamps);
    pack::PackLights lights;
    lights.setReduceMotion(soft);
    for (int i = 0; i < kSteps; ++i) {
      // On for a tenth of a step's hundred, so that a soft one goes right out.
      const int period = soft ? 100 : 24;
      game.setLamp("flasher_a", i % period < 12 ? 1 : 0);
      game.step({});
      lights.observe(game);
      flasher.see(i, lights.look(dome).level);
    }
    CHECK(flasher.count > 1 && flasher.apart >= (soft ? 150 : 90));

    // A burst that covers much of the table, asked for twelve times a second.
    Rises burst;
    float firstAlpha = -1.0F;
    float narrowest = 1.0e9F;
    float widest = 0.0F;
    play(limiterSpec(kFlashing, kBoom), "burst",
         [&](int i, auto&, pack::PackShows& shows, auto&) {
           float alpha = 0.0F;
           for (const auto& fx : shows.fx()) {
             alpha = std::max(alpha, fx.alpha);
             narrowest = std::min(narrowest, fx.width);
             widest = std::max(widest, fx.width);
           }
           if (firstAlpha < 0.0F && alpha > 0.0F) {
             firstAlpha = alpha;
           }
           // A burst that was not let stays as faint as it had become.
           burst.see(i, alpha > (soft ? 0.0F : 0.5F) ? 1.0F : 0.0F);
         });
    CHECK(burst.count > 1 && (soft ? burst.apart >= large : burst.inASecond() == 3));
    // With less motion it fades in, and neither grows nor shrinks.
    CHECK(soft ? firstAlpha <= 1.0F / 24.0F + 0.001F : firstAlpha == 1.0F);
    CHECK(soft ? widest == narrowest : widest > narrowest);
  }

  // Small bursts are left alone, unless together they are no longer small.
  constexpr std::string_view kSmall = R"({"id": "one", "trigger": "one", "seconds": 0.1, "loop": true,
 "priority": 5, "tracks": [{"fx": "bang", "at": [300, 700], "additive": true}]},
{"id": "three", "trigger": "three", "seconds": 0.1, "loop": true, "priority": 5,
 "tracks": [{"fx": "bang", "at": [300, 700], "additive": true},
            {"fx": "bang", "at": [310, 700], "additive": true},
            {"fx": "bang", "at": [290, 700], "additive": true}]})";
  constexpr std::string_view kBang = R"("sheets": {"bang": {"image": "bang.png",
    "columns": 1, "rows": 1, "cell": [200, 200], "frames": ["bang"]}},)";
  for (const bool many : {false, true}) {
    pack::PackGame small(limiterSpec(kSmall, kBang));
    pack::PackShows shows;
    pack::PackLights limiter;
    Rises bang;
    for (int i = 0; i < 960; ++i) {
      small.step({});
      if (i == 1) {
        small.raiseMoment(many ? "three" : "one");
      }
      shows.observe(small);
      limiter.observe(small, &shows);
      float alpha = 0.0F;
      for (const auto& fx : shows.fx()) {
        alpha = std::max(alpha, fx.alpha);
      }
      bang.see(i, alpha > 0.5F ? 1.0F : 0.0F);
    }
    CHECK(many ? bang.inASecond() == 3 : bang.inASecond() > 3);
  }

  // The base game's deck, once up, is held up before it may fall.
  pack::PackGame game(limiterSpec(kFlashing, kBoom));
  pack::PackLights lights;
  const auto observe = [&](float level, int steps) {
    for (int i = 0; i < steps; ++i) {
      game.setDeckLight(level);
      game.step({});
      lights.observe(game);
    }
  };
  observe(0.0F, 2);
  observe(1.0F, 40);
  CHECK(lights.deck() == 1.0F);
  observe(0.0F, 60);
  CHECK(lights.deck() == 1.0F);
}

// What is to come of a show's own keeps its place: a flasher that blinks five
// times a second leaves the room's light its burst, and a push.
void packCheckFlashesToCome() {
  constexpr std::string_view kBeside = R"(
{"id": "blink", "trigger": "x", "seconds": 4, "priority": 5,
 "tracks": [{"lamps": ["flasher_a"], "order": "simultaneous", "t": 0, "hold": 0.1, "fadeOut": 0,
             "repeats": 20, "repeatInterval": 0.2}]},
{"id": "burst", "trigger": "y", "seconds": 2, "priority": 6,
 "tracks": [{"gi": [[0, 0.8], [0.3, 0.2], [0.6, 0.2], [0.61, 1], [2, 1]]},
            {"shake": {"units": 2, "seconds": 0.2}, "t": 0.2},
            {"shake": {"units": 6, "seconds": 0.2}, "t": 0.9}]})";
  const pack::TableSpec spec = limiterSpec(kBeside, R"("showPolicy": {
    "globalPhotosensitivityGuard": {"includesCameraShakeInFlashBudget": true,
                                    "cameraShakeFlashThresholdUnits": 3},
    "channels": {"fx": {"cameraShake": {"waveform": "single_recoil_kick",
                                        "maxAmplitudeUnits": 6}}}},)");
  const auto dome = static_cast<std::size_t>(spec.findLamp("flasher_a"));
  for (const bool burst : {false, true}) {
    pack::PackGame game(spec);
    pack::PackShows shows;
    pack::PackLights lights;
    Rises flasher;
    for (int i = 0; i < 240; ++i) {
      game.step({});
      if (i == 1) {
        game.raiseMoment("x");
        if (burst) {
          game.raiseMoment("y");
        }
      }
      shows.observe(game);
      lights.observe(game, &shows);
      flasher.see(i, lights.look(dome).level);
      if (burst && i == 1) {
        CHECK(std::abs(shows.giAhead(0) - 0.8F) < 0.001F);
        CHECK(std::abs(shows.giAhead(48) - 0.2F) < 0.001F);
        CHECK(shows.giAhead(74) == 1.0F);
        CHECK(shows.giAhead(240) < 0.0F);  // Over by then.
        CHECK(shows.nextPush(0) == 108);   // The small one is no flash.
        CHECK(shows.nextPush(108) == 0);
      }
      if (burst && i >= 1 + 74 && i < 1 + 108) {
        CHECK(lights.deck() == 1.0F);  // On time, and in full.
      }
    }
    // It blinks on as often as the rest leaves it.
    CHECK(burst ? flasher.count >= 3 : flasher.inASecond() == 3);
    CHECK(shows.nextPush(0) == 0);
  }
}

// A firm push moves the whole table, a flash like any other. In a second in
// which the room's light has flashed three times it comes smaller instead, as a
// second firm one does; in any other it comes whole.
void packCheckPushInAFullSecond() {
  constexpr std::string_view kPushShows = R"(
{"id": "level", "trigger": "level", "seconds": 0.1, "loop": true, "priority": 5,
 "tracks": [{"gi": [[0, 0.2], [0.02, 1], [0.05, 1], [0.07, 0.2]]}]},
{"id": "hard", "trigger": "hard", "seconds": 1, "priority": 5,
 "tracks": [{"shake": {"units": 9, "seconds": 0.2}}]})";
  constexpr std::string_view kPolicy = R"("showPolicy": {
    "globalPhotosensitivityGuard": {"includesCameraShakeInFlashBudget": true,
                                    "cameraShakeFlashThresholdUnits": 3},
    "channels": {"fx": {"cameraShake": {"waveform": "single_recoil_kick",
      "maxAmplitudeUnits": 6, "majorPreemptsMinorCooldown": true, "majorThresholdUnits": 3,
      "minorCooldownSec": 0.5, "majorMinIntervalSec": 0.5, "majorFullStrengthCooldownSec": 1,
      "secondMajorWithinOneSecAmplitudeScale": 0.48, "secondMajorWithinOneSecMaxUnits": 2.8}}}},)";
  const pack::TableSpec spec = limiterSpec(kPushShows, kPolicy);
  const pack::Spot wood{{0.2F, 0.2F, 0.2F}, {0.5F, 0.5F, 0.5F}, 1.0F};
  for (const bool full : {true, false}) {
    pack::PackGame game(spec);
    pack::PackShows shows;
    pack::PackLights lights;
    lights.setSpots(std::vector<pack::Spot>(
        pack::FlashPlaces::kCells * pack::FlashPlaces::kSpots, wood));
    float furthest = 0.0F;
    int flashes = 0;
    for (int i = 0; i < 180; ++i) {
      game.step({});
      if (i == 1 && full) {
        game.raiseMoment("level");
      }
      if (i == 90) {
        game.raiseMoment("hard");
      }
      shows.observe(game);
      flashes += shows.pushFlashes() ? 1 : 0;
      lights.observe(game, &shows);
      furthest = std::max(furthest, shows.shake().x);
    }
    CHECK(flashes == 1);
    CHECK(full ? furthest > 2.0F && furthest <= 2.801F : furthest > 5.0F);
  }
}

// The room's light flashes where its change is seen: on a picture it hardly
// changes it goes as the show says, on one it does three times a second at
// most, and a colour alone is a change.
void packCheckRoomSpots() {
  using pack::FlashPlaces;
  constexpr std::string_view kRoom = R"(
{"id": "level", "trigger": "level", "seconds": 0.1, "loop": true, "priority": 5,
 "tracks": [{"gi": [[0, 0.2], [0.02, 1], [0.05, 1], [0.07, 0.2]]}]},
{"id": "hue", "trigger": "hue", "seconds": 0.1, "loop": true, "priority": 5,
 "tracks": [{"gi": [[0, 1, [0, 0, 60]], [0.045, 1, [0, 0, 60]], [0.05, 1, [0, 245, 255]],
                    [0.095, 1, [0, 245, 255]]]}]})";
  const pack::Spot wood{{0.2F, 0.2F, 0.2F}, {0.5F, 0.5F, 0.5F}, 1.0F};
  const pack::Spot night{{0.02F, 0.02F, 0.04F}, {0.04F, 0.04F, 0.08F}, 0.1F};
  constexpr std::size_t kSpots = FlashPlaces::kCells * FlashPlaces::kSpots;
  const pack::TableSpec spec = limiterSpec(kRoom);
  for (const char* moment : {"level", "hue"}) {
    for (const bool seen : {true, false}) {
      const pack::Spot spot = seen ? wood : night;
      pack::PackGame game(spec);
      pack::PackShows shows;
      pack::PackLights lights;
      lights.setSpots(std::vector<pack::Spot>(kSpots, spot));
      Flashes light{.by = 0.1F};
      bool asSaid = true;
      for (int i = 0; i < 960; ++i) {
        game.step({});
        if (i == 1) {
          game.raiseMoment(moment);
        }
        shows.observe(game);
        lights.observe(game, &shows);
        light.see(i, pack::shineOf(spot, lights.room()).light);
        asSaid = asSaid && (i < 1 || std::abs(lights.deck() - shows.gi()) < 0.001F);
      }
      CHECK(inASecond({&light}) == (seen ? 3 : 0));
      CHECK(asSaid == (std::string_view(moment) == "hue" || !seen));
    }
  }
  // Seen in an eighth of every field it goes as the show says on a phone, and
  // three times a second at most on a large screen, where the other lights and
  // the pushes add more to it.
  std::vector<pack::Spot> eighth(kSpots, night);
  for (std::size_t i = 0; i < kSpots; i += FlashPlaces::kSpots) {
    eighth[i] = wood;
  }
  for (const float points : {0.6F, 1.4F}) {
    pack::PackGame game(spec);
    pack::PackShows shows;
    pack::PackLights lights;
    lights.setSpots(eighth);
    lights.setScale(points);
    Flashes light{.by = 0.1F};
    for (int i = 0; i < 960; ++i) {
      game.step({});
      if (i == 1) {
        game.raiseMoment("level");
      }
      shows.observe(game);
      lights.observe(game, &shows);
      light.see(i, pack::shineOf(wood, lights.room()).light);
    }
    CHECK(inASecond({&light}) == (points < 1.0F ? 10 : 3));
  }
  // The red of a saturated one counts by itself, white's does not.
  CHECK(pack::shineOf({{}, {1.0F, 0.0F, 0.0F}, 1.0F}, {.level = 1.0F}).red > 0.99F);
  CHECK(pack::shineOf({{}, {1.0F, 1.0F, 1.0F}, 1.0F}, {.level = 1.0F}).red == 0.0F);
  CHECK(pack::shineOf({{}, {1.0F, 1.0F, 1.0F}, 1.0F}, {.level = 1.0F}).light > 0.99F);

  // How much of the worst field would flash a fourth time.
  FlashPlaces places;
  FlashPlaces::Spots corner;  // Half the spots of the first two places.
  for (std::size_t i = 0; i < 2 * FlashPlaces::kSpots; i += 2) {
    corner.set(i);
  }
  FlashPlaces::Spots all;
  all.set();
  for (const std::uint64_t step : {0U, 10U, 20U}) {
    CHECK(places.fourths(corner, step, 4, 4) == 0.0F);
    places.noteRoom(corner, step);
    places.noteRoom(corner, step);  // The same step is one flash.
  }
  CHECK(places.fourths(all, 30, 2, 1) == 0.5F);
  CHECK(places.fourths(all, 30, 4, 4) == 8.0F / 128.0F);
  CHECK(places.fourths(corner, 30, 4, 4) == 8.0F / 128.0F);
  CHECK(places.fourths(~corner, 30, 4, 4) == 0.0F);
  CHECK(places.fourths(all, FlashPlaces::kSecond, 4, 4) == 0.0F);

  // What went over just before counts with it: a colour that wanders over the
  // table lights a few more spots at each step, and none of these may be let
  // through as if it were the only one.
  FlashPlaces wandering;
  for (const std::uint64_t step : {0U, 10U, 20U}) {
    wandering.noteRoom(all, step);
  }
  const FlashPlaces::Spots next = corner << 1;  // The other half of the same two places.
  CHECK(wandering.fourths(corner, 30, 4, 4) == 8.0F / 128.0F);
  wandering.noteRoom(corner, 30);
  CHECK(wandering.fourths(next, 40, 4, 4) == 16.0F / 128.0F);
  CHECK(wandering.fourths(corner, 30, 4, 4) == 0.0F);  // It adds none.

  // A light that was on for long and goes out just before three quick flashes:
  // its rise is more than a second ago, its fall is not, and seven changes
  // within a second are more than three flashes.
  FlashPlaces lasting;
  lasting.noteRoom(all, 0);
  lasting.noteFall(all, 100);
  for (const std::uint64_t step : {106U, 118U}) {
    lasting.noteRoom(all, step);
    lasting.noteFall(all, step + 6);
  }
  CHECK(lasting.fourths(all, FlashPlaces::kSecond + 1, 4, 4) == 1.0F);
  CHECK(lasting.fourths(all, 100 + FlashPlaces::kSecondOfFalls - 1, 4, 4) == 1.0F);
  CHECK(lasting.fourths(all, 100 + FlashPlaces::kSecondOfFalls, 4, 4) == 0.0F);
}

// What a table's rules make of its toys and of the balls' trails.
void packCheckToysAndTrails() {
  const pack::TableSpec spec = showSpec("", R"("presentation": {
    "ballTrail": {"normalColor": "cyan", "normalSamples": 4, "normalAlpha": 0.4,
                  "stages": [{"color": "gold", "lengthSamples": 2, "alpha": 0.9},
                             {"color": "cyan", "lengthSamples": 6}]}},
  )");
  CHECK(spec.presentation.trail.stages.size() == 2);
  CHECK(spec.presentation.trail.stages.at(1).alpha == 0.4F);  // As the table's own.
  const auto toy = static_cast<std::size_t>(spec.findSprite("flash"));
  pack::PackGame game(spec);
  const auto steps = [&game](int count) {
    for (int i = 0; i < count; ++i) {
      game.step({});
    }
  };
  steps(1);

  // Turned along a curve, it arrives when it should and stays.
  const auto degrees = [&] {
    return game.sprite(toy).pose.angle * 180.0F / std::numbers::pi_v<float>;
  };
  game.turnSprite("flash", 40.0F, {.seconds = 0.25F, .ease = pack::Ease::OutQuad});
  steps(15);
  CHECK(degrees() > 25.0F && degrees() < 35.0F);  // Three quarters of the way by half time.
  steps(15);
  CHECK(std::abs(degrees() - 40.0F) < 0.01F);
  steps(30);
  CHECK(std::abs(degrees() - 40.0F) < 0.01F);

  // Bobbing goes both ways and no farther; swelling comes back.
  game.bobSprite("flash", 2.0F, 0.5F);
  float least = 0.0F;
  float most = 0.0F;
  for (int i = 0; i < 240; ++i) {
    steps(1);
    least = std::min(least, game.spriteBob(toy));
    most = std::max(most, game.spriteBob(toy));
  }
  CHECK(std::abs(most - 2.0F) < 0.01F && std::abs(least + 2.0F) < 0.01F);
  CHECK(game.spriteSize(toy) == 1.0F);
  game.swellSprite("flash", 1.05F, 0.2F);
  float largest = 0.0F;
  for (int i = 0; i < 24; ++i) {
    steps(1);
    largest = std::max(largest, game.spriteSize(toy));
  }
  CHECK(std::abs(largest - 1.05F) < 0.001F && game.spriteSize(toy) == 1.0F);
  // Pulsing goes both ways too, and by its share.
  game.pulseSprite("flash", 0.05F, 1.0F);
  float smallest = 1.0F;
  largest = 1.0F;
  for (int i = 0; i < 120; ++i) {
    steps(1);
    smallest = std::min(smallest, game.spritePulse(toy));
    largest = std::max(largest, game.spritePulse(toy));
  }
  CHECK(std::abs(largest - 1.05F) < 0.001F && std::abs(smallest - 0.95F) < 0.001F);

  // Spinning takes up its pace over the time given, from the one it has.
  game.spinSprite("flash", 20.0F);
  steps(1);
  CHECK(game.spriteRpm(toy) == 20.0F);
  game.spinSprite("flash", 60.0F, {.seconds = 0.5F, .ease = pack::Ease::Linear});
  steps(30);
  CHECK(std::abs(game.spriteRpm(toy) - 40.0F) < 0.01F);
  game.spinSprite("flash", 60.0F, {.seconds = 0.5F, .ease = pack::Ease::Linear});
  steps(30);  // Asked for again it goes on, and does not start anew.
  CHECK(std::abs(game.spriteRpm(toy) - 60.0F) < 0.01F);

  // The trail is the stage's, or the table's own without one.
  const auto dots = [&game](int stage) {
    pack::PackTrail trail;
    game.setTrailStage(stage);
    game.placeBall(0, {300.0F, 700.0F}, {0.0F, -900.0F});
    for (int i = 0; i < 20; ++i) {
      game.step({});
      trail.observe(game);
    }
    return trail.dots().size();
  };
  CHECK(dots(0) == 2);
  CHECK(dots(1) == 6);
  CHECK(dots(-1) == 4);
  CHECK(dots(7) == 4);  // No such stage.
}

// A ball that came part of the way up a ramp and went back down is told to the
// rules where the design asks for it: from how far on, and how often.
void packCheckRollBacks() {
  const auto table = [](std::string_view design) {
    constexpr std::string_view kRules = "\"rules\": [";
    std::string text(kMechTable);
    text.replace(text.find(kRules), kRules.size(),
                 std::string(design) + R"("rules": [{"on": "back:ramp", "do": [{"score": 1000}]},)");
    std::string error;
    auto spec = pack::loadTable(text, error);
    CHECK(error.empty());
    return spec ? std::move(*spec) : pack::TableSpec{};
  };
  // What a ball sent up the ramp so fast scores before it is back.
  const auto ride = [](pack::PackGame& game, float speed) {
    const std::uint64_t before = game.score();
    game.placeBall(0, {100, 625}, {0, -speed});
    run(game, 1.5);
    return game.score() - before;
  };
  pack::PackGame game(
      table(R"("designRules": {"rampRollback": {"minAlongFrac": 0.2, "cooldownSec": 2}},)"));
  CHECK(ride(game, 350) == 0);  // A tenth of the way.
  CHECK(ride(game, 550) == 1000);
  CHECK(ride(game, 550) == 0);  // Too soon after the last.
  CHECK(ride(game, 550) == 1000);
  CHECK(ride(game, 900) == 100);  // Over the top.
  pack::PackGame silent(table(""));
  CHECK(ride(silent, 550) == 0);
}

// The show for quiet play comes with a ball in play once nothing that matters
// has begun for a while, and again and again; what matters ends it. With reduce
// motion its light goes less far and the flashers stay out of it.
void packCheckQuietShow() {
  std::string text = showTable(R"(
{"id": "calm", "trigger": "calm", "seconds": 1, "priority": 1,
 "tracks": [{"gi": [[0, 0.4], [0.5, 0.8], [1, 0.4]]},
            {"flashers": ["flasher_top"], "t": 0.4, "hold": 0.3}]},
{"id": "small", "trigger": "small", "seconds": 0.2, "priority": 2,
 "tracks": [{"lamps": "all", "keys": [[0, 1]]}]},
{"id": "big", "trigger": "big", "seconds": 0.2, "priority": 3,
 "tracks": [{"lamps": "all", "keys": [[0, 1]]}]})",
                               R"("designRules": {"ambientPlayShow": {"showId": "calm",
    "idleTriggerAfterSec": 1, "idleResetOnShowPriorityAtLeast": 3, "minRepeatIntervalSec": 2,
    "cancelsOnShowPriorityAtLeast": 3, "reduceMotionEnabled": true,
    "reduceMotion": {"giPeak": 0.6, "flashers": false}}},)");
  constexpr std::string_view kLamps = "\"lamps\": [\n";
  text.replace(text.find(kLamps), kLamps.size(),
               R"("lamps": [{"id": "flasher_top", "image": "a.png", "x": 60, "y": 0, "w": 20, "h": 20},)");
  std::string error;
  const auto spec = pack::loadTable(text, error);
  CHECK(spec.has_value() && error.empty());
  if (!spec) {
    return;
  }
  struct Seen {
    std::vector<int> begins;
    float most = 0.0F;
    bool flashed = false;
    int withBig = 0;
  };
  // Seven seconds of a ball in play, or waiting; `at`: what is told, and when.
  const auto play = [&spec](std::map<int, const char*> at, bool inPlay = true, bool still = false) {
    pack::PackGame game(*spec);
    pack::PackShows shows;
    shows.setReduceMotion(still);
    Seen seen;
    bool was = false;
    for (int i = 1; i <= 840; ++i) {
      if (inPlay) {
        game.placeBall(0, {300, 900}, {});
      }
      game.step({});
      if (const auto it = at.find(i); it != at.end()) {
        game.raiseMoment(it->second, 0);
      }
      shows.observe(game);
      const bool is = shows.playing("calm");
      if (is && !was) {
        seen.begins.push_back(i);
      }
      was = is;
      seen.withBig += is && shows.playing("big") ? 1 : 0;
      seen.most = std::max(seen.most, shows.gi());
      seen.flashed = seen.flashed || (!shows.lamps().empty() && shows.lamps()[0].on &&
                                      shows.playing("calm") && at.empty());
    }
    return seen;
  };
  const auto near = [](int step, double seconds) {
    return std::abs(step - static_cast<int>(seconds * 120.0)) <= 2;
  };
  const Seen calm = play({});
  CHECK(calm.begins.size() == 4 && near(calm.begins[0], 1.0) && near(calm.begins[1], 3.0) &&
        near(calm.begins[2], 5.0));
  CHECK(std::abs(calm.most - 0.8F) < 0.01F && calm.flashed);
  CHECK(play({}, false).begins.empty());  // Not for a ball on the plunger.
  const Seen small = play({{60, "small"}});
  CHECK(!small.begins.empty() && near(small.begins[0], 1.0));
  const Seen big = play({{60, "big"}, {240, "big"}});
  // Waited for, then ended by the second and back a second after it at the
  // soonest, two after its own last.
  CHECK(big.begins.size() >= 2 && near(big.begins[0], 1.5) && near(big.begins[1], 3.5));
  CHECK(big.withBig == 0);
  const Seen still = play({}, true, true);
  CHECK(still.begins.size() == 4 && std::abs(still.most - 0.6F) < 0.01F && !still.flashed);
}

// A tilt forfeits the ball's bonus: nothing is added and nothing is said.
void packCheckTiltForfeitsBonus() {
  for (const bool tilted : {false, true}) {
    Scripted t;
    t.tell("rail:ramp_abyss_drop");
    if (tilted) {
      t.tell("tilt");
    }
    const std::uint64_t bonus = t.tell("drain");
    CHECK(tilted ? bonus == 0 : bonus > 0);
    CHECK(std::ranges::any_of(t.game.moments(), [](const pack::Moment& m) {
            return m.name == "bonus";
          }) != tilted);
  }
}

void packCheckArrowHalo() {
  const pack::TableSpec spec = showSpec("", R"("presentation": {"lampRendering": {
    "litAdditiveHalo": {"enabled": true, "radiusMultiplier": 1.85, "alpha": 0.65},
    "shotArrowLitHalo": {"radiusMultiplier": 2.35, "alpha": 0.88}}},)");
  CHECK(spec.presentation.haloRadius == 1.85F);
  CHECK(spec.presentation.arrowHaloRadius == 2.35F && spec.presentation.arrowHaloAlpha == 0.88F);
}

void testPack() {
  packCheckAudio();
  packCheckMixerJoins();
  packCheckMixerBusy();
  packCheckMasterGain();
  packCheckSoundBoard();
  packCheckSoundMoments();
  packCheckCueStrength();
  packCheckLayout();
  packCheckJson();
  packCheckLoading();
  packCheckServeAndLaunch();
  packCheckFlipperArea();
  packCheckAbandonedLaunch();
  packCheckElements();
  packCheckDrops();
  packCheckFlippersAndDrains();
  packCheckTiltAndSprites();
  packCheckTiltAtThePlunger();
  packCheckShippedPlungers();
  packCheckWeakLaunchReturns();
  packCheckSavedBallLeaves();
  packCheckSameGameTwice();
  packCheckRails();
  packCheckRailIntoHole();
  packCheckMechanisms();
  packCheckStuckBall();
  packCheckCuesWithoutFiles();
  packCheckInterface();
  packCheckSolver();
  packCheckSolverReference();
  packCheckTouchGuide();
  packCheckSavedPill();
  packCheckRisers();
  packCheckRailJoin();
  packCheckRiserExits();
  packCheckSpireScore();
  packCheckSpireTimeAndMultiball();
  packCheckSpireSaved();
  packCheckAbyssStatus();
  packCheckAbyssSmallAwards();
  packCheckAbyssCombos();
  packCheckAbyssVoltageAndSkill();
  packCheckAbyssTicketsAndMystery();
  packCheckSpireLamps();
  packCheckAbyssKickback();
  packCheckAbyssBonusCap();
  packCheckAbyssPoints();
  packCheckAbyssPrismSurge();
  packCheckAbyssMawJackpots();
  packCheckAbyssWizardAndCheer();
  packCheckAbyssToldAmounts();
  packCheckAbyssSpinner();
  packCheckAbyssLowerLanes();
  packCheckAbyssVoltageTimeAndJaw();
  packCheckAbyssTiltWarning();
  packCheckReducedMotionLamps();
  packCheckAbyssWithoutLamps();
  packCheckAbyssRuleAnswers();
  packCheckAbyssLampFocus();
  packCheckAbyssMultiballStaysLit();
  packCheckAbyssSkillShots();
  packCheckAbyssJawPacing();
  packCheckAbyssOldSaveDeclined();
  packCheckAbyssFinaleQualifies();
  packCheckAbyssShowdownLit();
  packCheckAbyssLockAndPodFocus();
  packCheckAbyssArrowCollar();
  packCheckAbyssChimeAndAttract();
  packCheckDrainSpansTheOpening();
  packCheckScoreCountUp();
  packCheckAbyssLampStyles();
  packCheckStyledLampLooks();
  packCheckAbyssDesignerAnswers();
  packCheckSavedGames();
  packCheckShowLoading();
  packCheckShowEaseNames();
  packCheckFxTint();
  packCheckShowEffectDefaults();
  packCheckShowRoomAndRising();
  packCheckShowNamesAndTime();
  packCheckShowsTwice();
  packCheckShowFlashLimit();
  packCheckShowReducedMotion();
  packCheckShowLightAndTrail();
  packCheckShowValuesAndCues();
  packCheckShowPolicy();
  packCheckLedBoard();
  packCheckLedRuleFields();
  packCheckLedPreemption();
  packCheckLedQuietMultiball();
  packCheckLedBallEndKept();
  packCheckLedDrainAndBreather();
  packCheckShowKick();
  packCheckDesignRules();
  packCheckShowToyTurns();
  packCheckLedBallEnd();
  packCheckFlashLimits();
  packCheckFlashesToCome();
  packCheckRoomSpots();
  packCheckPushInAFullSecond();
  packCheckToysAndTrails();
  packCheckRollBacks();
  packCheckQuietShow();
  packCheckArrowHalo();
  packCheckTiltForfeitsBonus();
  packCheckShippedTables();
  packCheckPointsRiserAndWash();
  packCheckFlashPlaces();
  packCheckShippedRoomCurve();
  packCheckBoardScenes();
  packCheckBalancedLines();
  packCheckAbyssEndOfBall();
  packCheckAbyssBonusSkipAndPost();
  packCheckReducedToySpin();
  packCheckShowSoundsWhereHit();
  packCheckAbyssAfterLoading();
  packCheckStripPhasesAndPlacement();
  packCheckLeftTable();
  packCheckToyTracks();
  packCheckDrainLevels();
  packCheckBallsOnDifferentLevels();
  packCheckPlungerLevel();
  packCheckMovedBumperKick();
  packCheckMovedKickerKick();
}
