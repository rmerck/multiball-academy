// The ball's path as a table may describe it (docs/TABLES.md, "The ball's
// path"): draw order, heights, hand-overs and the plunger.
#include <algorithm>
#include <cmath>
#include <string>
#include <string_view>
#include <vector>

#include "Check.hpp"
#include "PackFixture.hpp"
#include "Suites.hpp"
#include "core/pack/PackShows.hpp"
#include "core/pack/DrawOrder.hpp"
#include "core/pack/PackGame.hpp"

namespace {

using namespace pinball;

// The test table with each `from` turned into its `to`.
std::string changed(
    std::initializer_list<std::pair<std::string_view, std::string_view>> changes) {
  std::string text(pinball_test::kPackTable);
  for (const auto& [from, to] : changes) {
    const std::size_t at = text.find(from);
    CHECK(at != std::string::npos);
    if (at != std::string::npos) {
      text.replace(at, from.size(), to);
    }
  }
  return text;
}

pack::TableSpec load(const std::string& json) {
  std::string error;
  auto spec = pack::loadTable(json, error);
  if (!error.empty()) {
    std::fprintf(stderr, "ball path table: %s\n", error.c_str());
  }
  CHECK(spec.has_value());
  return spec ? std::move(*spec) : pack::TableSpec{};
}

// A ramp and its wire up the middle of the test table.
constexpr std::string_view kRailHead = R"({"type": "rail", "id": "ramp", "radius": 25,
  "points": [[200,900],[200,700],[200,500]], "join": "wire", "joinAt": 200,
  "minSpeed": 100, "crest": 100, "climb": 500, "maxSpeed": 900, )";

std::string withRail(std::string_view more) {
  return std::string(kRailHead) + std::string(more) + "},\n {\"type\": \"drain\"";
}

void orderCheck() {
  const pack::TableSpec plain = load(std::string(pinball_test::kPackTable));
  CHECK(!plain.layered);
  CHECK(pack::PackGame(load(std::string(pinball_test::kPackTable))).ballAt(0)->zLayer ==
        pack::kLayerBall);

  const std::string rail = withRail(R"("zLayer": 70, "ballZLayer": 75,
    "joinZLayer": 30, "joinBallZLayer": 35)");
  const std::string json = changed(
      {{R"({"type": "drain")", rail},
       {R"("speed": 90}})", R"("speed": 90}, "zLayer": 72})"},
       {R"("hidden": true,)", R"("hidden": true, "layers": [
           {"image": "bed.png", "zLayer": 70}, {"image": "over.png", "zLayer": 80,
            "opacity": 0.5, "blend": "additive"}],)"}});
  const pack::TableSpec spec = load(json);
  CHECK(spec.layered);
  const std::vector<std::string> files = pack::tableFiles(spec);
  CHECK(std::ranges::find(files, "over.png") != files.end());
  CHECK(spec.sprites[1].layers.size() == 2);
  CHECK(spec.sprites[1].layers[1].additive);
  CHECK(spec.sprites[1].layers[1].opacity == 0.5F);

  std::vector<pack::DrawItem> items;
  pack::pictureItems(spec, items);
  using Kind = pack::DrawItem::Kind;
  items.push_back({Kind::Ball, 75, 0, -1, 0, 0.5F, 100.0F});
  items.push_back({Kind::Ball, 75, 1, -1, 0, 0.9F, 50.0F});
  items.push_back({Kind::Ball, 75, 2, -1, 0, 0.9F, 60.0F});
  items.push_back({Kind::Ball, pack::kLayerBall, 3});
  pack::sortDrawItems(items);
  CHECK(std::ranges::is_sorted(items, {}, &pack::DrawItem::zLayer));
  std::vector<int> balls;
  std::size_t bed = 0;
  std::size_t over = 0;
  std::size_t high = 0;
  for (std::size_t i = 0; i < items.size(); ++i) {
    if (items[i].kind == Kind::Ball) {
      balls.push_back(items[i].index);
      high = items[i].index == 0 ? i : high;
    } else if (items[i].kind == Kind::Sprite && items[i].index == 1) {
      (items[i].part == 0 ? bed : over) = i;
    }
  }
  // Higher ones in front, then nearer the player.
  CHECK((balls == std::vector<int>{3, 0, 1, 2}));
  CHECK(bed < high && high < over);

  // Each ball has its own place: the ramp's number, then the wire's.
  pack::PackGame game(load(json));
  game.placeBall(0, {200, 910}, {0, -900});
  int ramp = 0;
  int wire = 0;
  for (int i = 0; i < 120; ++i) {
    game.step({});
    const auto ball = game.ballAt(0);
    ramp += ball && ball->zLayer == 75 ? 1 : 0;
    wire += ball && ball->zLayer == 35 ? 1 : 0;
  }
  CHECK(ramp > 0);
  CHECK(wire > 0);

  std::string error;
  CHECK(!pack::loadTable(changed({{R"("hidden": true,)",
                                   R"("hidden": true, "layers": [{"image": "bed.png"}],)"}}),
                         error));
}

constexpr std::string_view kVisuals = R"("presentation": {"ballVisuals": {
  "shadowOffsetUnits": [3, 5], "shadowAlpha": 0.7, "shadowBlurUnits": 2,
  "elevatedScale": 1.1, "elevatedShadowOffsetUnits": [9, 13], "elevatedShadowAlpha": 0.4,
  "elevatedShadowBlurUnits": 6, "elevatedHighlightLift": 0.2, "belowDeckMinScale": 0.5,
  "belowDeckShadowAlpha": 0, "shadowZLayerOffset": -1}},
"elements": [)";

bool near(float a, float b) { return std::abs(a - b) < 0.02F; }

void heightCheck() {
  const std::string rail = withRail(R"("zLayer": 70, "ballZLayer": 75,
    "pathZ": [0.0, 1.0, 0.5], "coveredSegments": [{"fromIndex": 0, "toIndex": 1,
      "ballTint": "#FF66C4", "ballTintMix": 0.2, "brightnessMul": 0.9}])");
  const std::string json =
      changed({{R"("elements": [)", kVisuals}, {R"({"type": "drain")", rail}});
  const pack::TableSpec spec = load(json);
  const pack::BallVisuals& v = spec.visuals;
  CHECK(v.present);
  CHECK(near(pack::sizeAt(v, 0.0F), 1.0F) && near(pack::sizeAt(v, 0.5F), 1.05F));
  CHECK(near(pack::sizeAt(v, 2.0F), 1.1F) && near(pack::sizeAt(v, -0.45F), 0.5F));
  const pack::BallShadow high = pack::shadowAt(v, 1.0F);
  CHECK(near(high.offset.x, 9.0F) && near(high.alpha, 0.4F) && near(high.blur, 6.0F));
  CHECK(near(pack::shadowAt(v, -0.45F).alpha, 0.0F));
  CHECK(near(pack::highlightAt(v, 0.5F), 0.1F));

  pack::PackGame game(load(json));
  CHECK(game.ballAt(0)->z == 0.0F && game.ballAt(0)->shadowLayer == pack::kLayerShadow);
  game.placeBall(0, {200, 900}, {0, -900});
  float highest = 0.0F;
  float largest = 0.0F;
  bool tinted = false;
  for (int i = 0; i < 120; ++i) {
    game.step({});
    const auto ball = game.ballAt(0);
    highest = std::max(highest, ball->z);
    largest = std::max(largest, ball->scale);
    if (ball->zLayer == 75 && ball->tintMix > 0.0F) {
      tinted = ball->shadowLayer == 71 && near(ball->light, 0.9F) && ball->tint.green == 0x66;
    }
  }
  CHECK(highest > 0.9F);
  CHECK(largest > 1.08F);
  CHECK(tinted);

  std::string error;
  CHECK(!pack::loadTable(
      changed({{R"({"type": "drain")", withRail(R"("pathZ": [0.0, 1.0])")}}), error));
}

constexpr std::string_view kWays = R"("ballPath": {
  "drain": {"durationSec": 0.2, "easing": "easeInQuad", "waypoints": [[280,1350],[280,1385]],
    "zCurve": [{"t": 0, "z": 0}, {"t": 1, "z": -0.42}],
    "zLayerCurve": [{"t": 0, "zLayer": 20}, {"t": 0.3, "zLayer": 15}],
    "alphaCurve": [{"t": 0.5, "alpha": 1}, {"t": 1, "alpha": 0}]},
  "ballServe": {"postDrainDelaySec": 0.18, "ball_serve_roll": {"durationSec": 0.24,
    "waypoints": [[590,1340],[570,1300]]}}},
"elements": [)";

constexpr std::string_view kHole = R"("exit": [450,260], "exitVelocity": [0,300],
  "ballHandling": {"capture": {"durationSec": 0.2, "speedMode": "preserveEntrySpeed",
      "minSpeedUnitsPerSec": 100, "maxSpeedUnitsPerSec": 2000},
    "undergroundHold": {"ballHidden": true}, "eject": {"durationSec": 0.1,
      "waypoints": [[450,205],[450,260]]}}})";

std::string handed() {
  return changed({{R"("elements": [)", kWays},
                  {R"("exit": [450,260], "exitVelocity": [0,300]})", kHole}});
}

void run(pack::PackGame& game, int count, bool plunger = false) {
  InputState input;
  input.plunger = plunger;
  for (int i = 0; i < count; ++i) {
    game.step(input);
  }
}

// A ball is served along its way, and a launch let go meanwhile is kept and
// is as fast.
void serveCheck() {
  pack::PackGame plain(load(changed({})));
  pack::PackGame ways(load(handed()));
  CHECK(ways.ballAwaitingLaunch());
  CHECK(ways.ballAt(0)->shown.x > 585.0F);
  run(ways, 15);
  CHECK(ways.ballAt(0)->shown.x > 570.0F && ways.ballAt(0)->shown.x < 585.0F);
  run(ways, 30);
  CHECK(near(ways.ballAt(0)->shown.x, 570.0F));
  // Let go of the plunger before the ball is in.
  pack::PackGame early(load(handed()));
  run(early, 6, true);
  run(early, 1);
  CHECK(near(early.ballAt(0)->position.y, 1300.0F));
  run(early, 40);
  CHECK(early.ballAt(0)->position.y < 1200.0F);
  run(plain, 6, true);
  run(plain, 1);
  CHECK(plain.ballAt(0)->position.y < 1300.0F);
}

// A catch takes the ball's own speed; the way out is no sooner and no other.
void holeCheck() {
  pack::PackGame plain(load(changed({})));
  pack::PackGame ways(load(handed()));
  run(ways, 60);
  run(plain, 60);
  plain.placeBall(0, {450, 260}, {0, -900});
  ways.placeBall(0, {450, 260}, {0, -900});
  int caught = -1;
  float before = 260.0F;
  int outPlain = -1;
  int outWays = -1;
  bool hid = false;
  for (int i = 0; i < 120; ++i) {
    plain.step({});
    ways.step({});
    const auto ball = ways.ballAt(0);
    if (caught < 0 && ball->position.y == 200.0F) {
      caught = i;
      // Still where it was caught, and going on from there.
      CHECK(ball->shown.y > 215.0F);
      before = ball->shown.y;
    } else if (caught >= 0 && i == caught + 1) {
      CHECK(before - ball->shown.y > 3.0F);  // Far from a dead stop.
    }
    hid = hid || ball->alpha == 0.0F;
    if (caught >= 0 && outWays < 0 && ball->position.y > 250.0F) {
      outWays = i;
      CHECK(near(ball->position.y, plain.ballAt(0)->position.y));
      CHECK(near(ball->position.x, plain.ballAt(0)->position.x));
    }
    if (caught >= 0 && outPlain < 0 && plain.ballAt(0)->position.y > 250.0F) {
      outPlain = i;
    }
  }
  CHECK(caught >= 0 && hid);
  CHECK(outWays > 0 && outWays == outPlain);
}

// A drain is seen, and the ball is not lost until it has been.
void drainCheck() {
  pack::PackGame ways(load(handed()));
  run(ways, 60);
  ways.placeBall(0, {280, 1345}, {0, 600});
  bool under = false;
  int steps = 0;
  while (ways.ballAt(0) && ways.ballAt(0)->position.y > 1300.0F && steps < 200) {
    ways.step({});
    ++steps;
    under = under || (ways.ballAt(0) && ways.ballAt(0)->z < -0.2F && ways.ballAt(0)->zLayer == 15);
  }
  CHECK(under);
  CHECK(steps > 20);
}

// A catch and a drain that rest at a named point, and one that keeps on: from
// where the ball is, at the speed it comes with, never stopping short.
void entryCheck() {
  pack::PackGame ways(load(changed(
      {{R"("elements": [)", R"("ballPath": {"drain": {"durationSec": 0.2,
          "entryVelocityBlend": "preserveEntryVelocity", "targetPoint": [280,1395]}},
          "elements": [)"},
       {R"("exit": [450,260], "exitVelocity": [0,300]})",
        R"("exit": [450,260], "exitVelocity": [0,300], "ballHandling": {
          "capture": {"durationSec": 0.08, "entryVelocityBlend": "preserveEntryVelocity",
            "targetPoint": [450,190]},
          "eject": {"durationSec": 0.16, "continueFromVelocity": true,
            "ejectStartPoint": [430,200]}}})"}})));
  run(ways, 60);
  ways.placeBall(0, {450, 260}, {0, -950});
  Vec2 last{};
  std::vector<float> went;
  for (int i = 0; i < 40; ++i) {
    ways.step({});
    const auto ball = ways.ballAt(0);
    if (ball->position.y == 200.0F && went.size() < 9) {
      went.push_back(ball->shown.y);
    }
    last = ball->shown;
  }
  CHECK(went.size() == 9 && went[0] - went[1] > 4.0F);
  CHECK(near(went[8], went[7]) || went[8] < went[7]);
  CHECK(went[8] > 189.0F && went[8] < 196.0F);
  (void)last;
  // Out again from the point named, giving over to its own flight.
  bool began = false;
  for (int i = 0; i < 90; ++i) {
    ways.step({});
    const auto ball = ways.ballAt(0);
    began = began || (ball->position.y > 201.0F && ball->shown.x < 440.0F);
  }
  CHECK(began);

  pack::PackGame down(load(changed({{R"("elements": [)",
      R"("ballPath": {"drain": {"durationSec": 0.2, "continueFromVelocity": true,
        "velocityDriftScale": 0.85}}, "elements": [)"}})));
  run(down, 60);
  down.placeBall(0, {280, 1345}, {0, 600});
  float before = 0.0F;
  float fall = 0.0F;
  for (int i = 0; i < 20; ++i) {
    down.step({});
    if (const auto ball = down.ballAt(0); ball && near(ball->position.y, before)) {
      fall = std::max(fall, ball->shown.y - ball->position.y);
    }
    if (const auto ball = down.ballAt(0)) {
      before = ball->position.y;
    }
  }
  CHECK(fall > 50.0F);
}

// The ball rides the rod, is struck before it leaves, and leaves as fast.
void plungerCheck() {
  const std::string json = changed({{R"("elements": [)",
      R"("ballPath": {"plunger": {"ballRestCenter": [570,1297], "maxFollowUnits": 50,
        "springAnchorBottomY": 1390, "springRestTopY": 1330, "springMinHeightUnits": 10,
        "springTensionGlow": {"color": "#45F5FF", "startPullFrac": 0.3, "maxAlpha": 0.4},
        "pullTicks": {"thresholds": [0.2, 0.6], "sound": "tick", "gain": 0.5, "pitchStart": 0.9,
          "pitchStep": 0.1},
        "shortTapPull": {"pullFrac": 0.36, "drawDurationSec": 0.075, "easing": "easeOutQuad"},
        "releaseStrike": {"durationMode": "matchLaunchSpeed", "easing": "easeInSine",
          "terminalSlopeFactor": 1.5707963, "minDurationSec": 0.016, "maxDurationSec": 0.068,
          "rebound": {"durationSec": 0.11, "overshootUnits": 5, "dampingCycles": 1.5}}}},
        "elements": [)"}});
  pack::PackGame plain(load(changed({})));
  pack::PackGame ways(load(json));
  run(plain, 120);
  run(ways, 120);
  int ticks = 0;
  InputState held;
  held.plunger = true;
  for (int i = 0; i < 120; ++i) {
    plain.step(held);
    ways.step(held);
    ticks += std::ranges::count(ways.sounds(), "tick") > 0 ? 1 : 0;
  }
  CHECK(ticks == 2);
  CHECK(near(ways.plungerDraw(), 50.0F));
  CHECK(near(ways.ballAt(0)->shown.y, 1347.0F) && ways.ballAt(0)->position.y < 1320.0F);
  int plainAt = -1;
  int waysAt = -1;
  float speedPlain = 0.0F;
  float speedWays = 0.0F;
  float lowest = 0.0F;
  for (int i = 0; i < 40; ++i) {
    const float a = plain.ballAt(0)->position.y;
    const float b = ways.ballAt(0)->position.y;
    plain.step({});
    ways.step({});
    lowest = std::min(lowest, ways.plungerDraw());
    if (plainAt < 0 && plain.ballAt(0)->position.y < a - 1.0F) {
      plainAt = i;
      speedPlain = a - plain.ballAt(0)->position.y;
    }
    if (waysAt < 0 && ways.ballAt(0)->position.y < b - 1.0F) {
      waysAt = i;
      speedWays = b - ways.ballAt(0)->position.y;
    }
  }
  CHECK(plainAt >= 0 && waysAt > plainAt);
  CHECK(near(speedPlain, speedWays));
  CHECK(lowest < -1.0F && ways.plungerDraw() == 0.0F);
  // A ball the game serves itself is struck too, and leaves.
  const std::string self = changed({{R"("elements": [)",
      R"("ballPath": {"plunger": {"ballRestCenter": [570,1297], "maxFollowUnits": 50,
        "releaseStrike": {"durationSec": 0.04}},
        "ballServe": {"autoLaunchSequence": {"serveDurationSec": 0.14,
          "autoPullDurationSec": 0.1, "autoPullFrac": 0.78}}}, "elements": [)"}});
  // The fixture has no ball save of its own.
  std::string keeps = self;
  keeps.insert(keeps.find(R"("balls": 2,)"), R"("ballSaveSeconds": 20, )");
  pack::PackGame saved(load(keeps));
  run(saved, 120);
  run(saved, 30, true);
  run(saved, 60);
  saved.placeBall(0, {280, 1345}, {0, 600});  // The first ball is lost.
  run(saved, 240);
  run(saved, 30, true);
  run(saved, 60);
  saved.placeBall(0, {280, 1345}, {0, 600});  // The second is saved.
  bool drew = false;
  bool left = false;
  for (int i = 0; i < 400; ++i) {
    saved.step({});
    drew = drew || saved.plungerDraw() > 30.0F;
    left = left || (drew && saved.ballAt(0) && saved.ballAt(0)->position.y < 1100.0F);
  }
  CHECK(drew && left);
  // A tap is drawn out before it is struck, and still launches.
  pack::PackGame tap(load(json));
  run(tap, 120);
  run(tap, 2, true);
  run(tap, 5);
  CHECK(tap.plungerDraw() > 10.0F);
  const std::vector<std::uint8_t> mid = tap.save();
  pack::PackGame again(load(json));
  CHECK(again.load(mid));
  CHECK(again.save() == mid);
  CHECK(near(again.plungerDraw(), tap.plungerDraw()));
  // Contacts are not kept, so only what the plunger does is compared.
  run(tap, 30);
  run(again, 30);
  CHECK(tap.ballAt(0)->position.y < 1250.0F);
  CHECK(std::abs(again.ballAt(0)->position.y - tap.ballAt(0)->position.y) < 1.0F);
}

// The same play gives the same game, and a game saved in the middle of a
// hand-over goes on as it would have.
void saveCheck() {
  for (const int at : {5, 68, 75, 90}) {
    pack::PackGame first(load(handed()));
    first.newGame();
    const auto play = [](pack::PackGame& game, int from, int to) {
      for (int i = from; i < to; ++i) {
        if (i == 60) {
          game.placeBall(0, {450, 260}, {0, -900});
        }
        game.step({});
      }
    };
    play(first, 0, at);
    const std::vector<std::uint8_t> saved = first.save();
    pack::PackGame second(load(handed()));
    CHECK(second.load(saved));
    CHECK(near(second.ballAt(0)->shown.y, first.ballAt(0)->shown.y));
    CHECK(second.ballAt(0)->alpha == first.ballAt(0)->alpha);
    play(first, at, 200);
    play(second, at, 200);
    CHECK(first.save() == second.save());
  }
  // Every hand-over on the way of a game loads again: here one that begins
  // after a serve that had waited for a drain.
  const std::string after = changed({{R"("elements": [)", kWays},
      {R"("exit": [450,260], "exitVelocity": [0,300]})",
       R"("exit": [450,260], "exitVelocity": [0,300], "ballHandling": {
         "eject": {"durationSec": 0.16, "continueFromVelocity": true}}})"}});
  pack::PackGame served(load(after));
  run(served, 1500);  // Past the ball save.
  served.placeBall(0, {280, 1345}, {0, 600});
  run(served, 120);
  served.placeBall(0, {450, 260}, {0, -900});
  int loaded = 0;
  for (int i = 0; i < 90; ++i) {
    served.step({});
    pack::PackGame other(load(after));
    loaded += other.load(served.save()) ? 1 : 0;
  }
  CHECK(loaded == 90);
  // A game saved before the table said any of this.
  pack::PackGame old(load(changed({})));
  run(old, 30);
  pack::PackGame now(load(handed()));
  CHECK(now.load(old.save()));
  CHECK(near(now.ballAt(0)->shown.x, 570.0F) && now.ballAt(0)->alpha == 1.0F);
}

// A hand-over into a hole is over when the hole lets the ball go.
void intoCheck() {
  const std::string rail = withRail(R"("into": "saucer",
    "endTransition": {"durationSec": 0.1, "zCurve": [{"t": 0, "z": 0}, {"t": 1, "z": -0.4}],
      "alphaCurve": [{"t": 0, "alpha": 1}, {"t": 1, "alpha": 0}]})");
  std::string json = changed({{R"({"type": "drain")", rail}});
  const std::string_view join = R"("join": "wire", "joinAt": 200,)";
  if (const auto at = json.find(join); at != std::string::npos) {
    json.erase(at, join.size());
  }
  pack::PackGame game(load(json));
  game.placeBall(0, {200, 900}, {0, -900});
  bool faded = false;
  for (int i = 0; i < 600 && !(faded && game.ballAt(0)->position.x > 400.0F); ++i) {
    game.step({});
    faded = faded || game.ballAt(0)->alpha == 0.0F;
  }
  CHECK(faded);
  game.step({});
  CHECK(game.ballAt(0)->alpha == 1.0F && game.ballAt(0)->z == 0.0F);
}

// The drain's way goes down the slope until the ball is past its line.
void slopeCheck() {
  const auto lost = [](std::string_view line) {
    const std::string way = std::string(R"("ballPath": {"drain": {"durationSec": 0.36,
      "maxDurationSec": 0.65, "continueFromVelocity": true, "applyPlayfieldGravity": true,
      "gravityUnitsPerSec2": 870, "finishPastY": )") +
                            std::string(line) + R"(}}, "elements": [)";
    pack::PackGame game(load(changed({{R"("elements": [)", way}})));
    game.placeBall(0, {280, 1345}, {0, 60});
    float lowest = 0.0F;
    int steps = 0;
    const float x = 280.0F;
    while (steps < 400 && game.ballAt(0) && game.ballAt(0)->shown.x == x) {
      CHECK(game.ballAt(0)->shown.y >= lowest);
      lowest = game.ballAt(0)->shown.y;
      game.step({});
      ++steps;
    }
    return std::pair{lowest, steps};
  };
  const auto [near, soon] = lost("1420");
  const auto [far, later] = lost("1500");
  CHECK(near > 1405.0F && near < 1425.0F && far > 1485.0F && far < 1505.0F && soon < later);
  // Never longer than the data allows: 0.65 s is 78 steps.
  CHECK(lost("9000").second <= 90);
}

// One ribbon behind a fast ball, none behind a slow one.
void ribbonCheck() {
  const std::string trail = R"("presentation": {"ballTrail": {"enabled": true,
    "shape": "continuous_ribbon", "sampleIntervalSec": 0.004, "maxSampleSpacingUnits": 4,
    "trailDurationSec": 0.14, "maxPoints": 36, "normalMinSpeedUnitsPerSec": 460,
    "fullOpacitySpeedUnitsPerSec": 920, "coreWidthUnits": 8, "outerWidthUnits": 16,
    "tipTaperExponent": 1.5, "blend": "additive", "zLayerOffsetFromBall": -1,
    "deckColor": {"core": "#FFFFFF", "outer": "#FF0000", "alpha": 0.8},
    "reduceMotion": {"alphaMul": 0.5, "durationMul": 0.5}}}, "elements": [)";
  pack::PackGame game(load(changed({{R"("elements": [)", trail}})));
  CHECK(game.spec().presentation.ribbon.present && !game.spec().presentation.trail.present);
  pack::PackTrail ribbons;
  pack::PackTrail calm;
  calm.setReduceMotion(true);
  game.placeBall(0, {300, 900}, {0, -1200});
  for (int i = 0; i < 5; ++i) {
    game.step({});
    ribbons.observe(game);
    calm.observe(game);
  }
  CHECK(ribbons.ribbons().size() == 1 && calm.ribbons().size() == 1);
  const auto& streak = ribbons.ribbons()[0];
  CHECK(streak.zLayer == pack::kLayerBall - 1 && streak.alpha > 0.6F);
  CHECK(streak.points.size() > 8 && streak.points.back().outer < streak.points.front().outer);
  for (std::size_t i = 1; i < streak.points.size(); ++i) {
    CHECK(std::hypot(streak.points[i].at.x - streak.points[i - 1].at.x,
                     streak.points[i].at.y - streak.points[i - 1].at.y) <= 4.01F);
  }
  CHECK(calm.ribbons()[0].alpha < 0.41F && calm.ribbons()[0].points.size() <= streak.points.size());
  // Drawn half a step back, the ball has nothing of its ribbon ahead of it.
  pack::PackTrail::Streak drawn = streak;
  const Vec2 front{streak.points[0].at.x, streak.points[0].at.y + 5.0F};
  drawn.startAt(front, 0.5F / 120.0F);
  CHECK(drawn.points[0].at.y == front.y && drawn.points.size() > 8);
  for (std::size_t i = 1; i < drawn.points.size(); ++i) {
    CHECK(drawn.points[i].at.y >= front.y - 0.01F);
  }
  game.placeBall(0, {300, 900}, {0, -100});
  for (int i = 0; i < 3; ++i) {
    game.step({});
    ribbons.observe(game);
  }
  CHECK(ribbons.ribbons().empty());

  // In the launcher the ribbon follows the data: none while the ball is served,
  // drawn back or struck, and in flight nothing is left from before.
  const auto launched = [&](std::string_view phases) {
    std::string slow = trail;
    slow.replace(slow.find("460"), 3, "60");
    slow.insert(slow.find("\"reduceMotion\""), phases);
    const std::string json = changed({{R"("elements": [)",
        R"("ballPath": {"ballServe": {"ball_serve_roll": {"durationSec": 0.24,
            "waypoints": [[590,1340],[570,1300]]}},
          "plunger": {"ballRestCenter": [570,1297], "maxFollowUnits": 50,
            "shortTapPull": {"pullFrac": 0.6, "drawDurationSec": 0.075},
            "releaseStrike": {"durationSec": 0.05}}}, "elements": [)"},
        {R"("elements": [)", slow}});
    pack::PackGame lane(load(json));
    pack::PackTrail behind;
    std::array<int, 3> seen{};  // In the launcher, from before the flight, in flight.
    float left = 0.0F;  // Where the ball left the rod.
    for (int i = 0; i < 200; ++i) {
      InputState input;
      input.plunger = i > 120 && i < 124;  // A tap: the rod draws back by itself.
      lane.step(input);
      behind.observe(lane);
      const auto ball = lane.ballAt(0);
      const bool flies = ball->launcher == pack::LauncherPhase::Flight;
      if (flies && left == 0.0F && i >= 120) {
        left = ball->shown.y;
      }
      if (i < 120 || behind.ribbons().empty()) {
        continue;  // It settles on the rod first.
      }
      seen[flies ? 2 : 0] += 1;
      for (const auto& point : behind.ribbons()[0].points) {
        seen[1] += flies && (point.at.y < ball->shown.y - 0.01F || point.at.y > left + 0.01F);
      }
    }
    return seen;
  };
  const auto open = launched("");
  CHECK(open[0] > 0 && open[1] > 0 && open[2] > 0);
  const auto gated = launched(R"("launcherPhases": {"serve": false, "pull": false,
      "strike": false, "flight": true, "resetAt": "flight"}, )");
  CHECK(gated[0] == 0 && gated[1] == 0 && gated[2] > 0);
}

// "out:" as a hole lets go; the deck's own way in; no shadow under the deck.
void outAndDeckCheck() {
  pack::BallVisuals v;
  v.shadowAlpha = 0.5F;
  v.shadowZLayerOffset = -1;
  CHECK(near(pack::shadowAt(v, -0.02F).alpha, 0.25F));
  CHECK(pack::shadowAt(v, -0.04F).alpha == 0.0F && pack::shadowAt(v, -0.4F).alpha == 0.0F);

  const std::string handled = changed(
      {{R"("exit": [450,260], "exitVelocity": [0,300]})",
        R"("exit": [450,260], "exitVelocity": [0,300], "ballHandling": {
          "capture": {"durationSec": 0.3, "scaleCurve": [{"t": 0, "scale": 2}]},
          "deckCapture": {"durationSec": 0.1, "clipCircle": null,
            "scaleCurve": [{"t": 0, "scale": 0.5}]},
          "deckUndergroundHoldDurationSec": 0.4}})"},
       {R"({"on": "enter:saucer", "do": [{"lamp": "word_b"}, {"score": 500}]},)",
        R"({"on": "enter:saucer", "do": [{"lamp": "word_b"}, {"score": 500}]},
           {"on": "out:saucer", "do": [{"score": 70}]},)"}});
  pack::PackGame game(load(handled));
  game.placeBall(0, {450, 200}, {0, 0});
  game.step({});
  CHECK(game.ballAt(0)->scale == 0.5F);
  const std::uint64_t caught = game.score();
  int steps = 0;
  while (steps < 200 && game.ballAt(0)->position.y == 200.0F) {
    CHECK(game.score() == caught);
    game.step({});
    ++steps;
  }
  CHECK(steps < 200 && game.score() == caught + 70);
}

// Rules still know the draw while the rod strikes; a ball not yet at rest on
// the rod goes at once.
void strikeCheck() {
  const std::string json = changed({{R"("elements": [)",
      R"("ballPath": {"plunger": {"ballRestCenter": [570,1297],
        "releaseStrike": {"durationSec": 0.05}}}, "elements": [)"}});
  pack::PackGame game(load(json));
  run(game, 120);
  run(game, 30, true);
  run(game, 1);
  CHECK(near(game.plungerPull(), 0.25F) && game.ballAt(0)->position.y > 1290.0F);
  run(game, 12);
  CHECK(game.plungerPull() == 0.0F && game.ballAt(0)->position.y < 1290.0F);
  pack::PackGame rolling(load(json));
  run(rolling, 120);
  rolling.placeBall(0, {570, 1290}, {0, -200});
  run(rolling, 30, true);
  rolling.placeBall(0, {570, 1290}, {0, -200});
  run(rolling, 2);
  CHECK(rolling.plungerPull() == 0.0F && rolling.ballAt(0)->position.y < 1288.0F);
}

// A ramp's height and its wire's are each their own at the join; no step is
// lost on the way into a hole; a hole does not put a ball into another.
void joinAndScoopCheck() {
  const std::string rail = withRail(R"("pathZ": [0, 0.5, 0.2], "joinZ": 1.0)");
  pack::PackGame riding(load(changed({{R"({"type": "drain")", rail}})));
  riding.placeBall(0, {200, 900}, {0, -900});
  float before = 0.0F;  // The last height short of the join,
  float from = -1.0F;   // and the first from it.
  for (int i = 0; i < 100 && from < 0.0F; ++i) {
    riding.step({});
    const pack::Ball ball = *riding.ballAt(0);
    if (ball.rail >= 0 && !ball.joined) {
      before = ball.z;
    } else if (ball.joined) {
      from = ball.z;
    }
  }
  CHECK(before > 0.9F && from > 0.45F && from < 0.55F);

  std::string into = changed({{R"({"type": "drain")", withRail(R"("into": "saucer",
    "endTransition": {"durationSec": 0.2, "easing": "easeOutQuad",
      "waypoints": [[200,700],[200,500],[450,200]]})")}});
  const std::string_view join = R"("join": "wire", "joinAt": 200,)";
  into.erase(into.find(join), join.size());
  pack::PackGame falling(load(into));
  falling.placeBall(0, {200, 900}, {0, -900});
  Vec2 was{200, 900};
  float least = 1000.0F;
  for (int i = 0; i < 100 && falling.ballAt(0)->shown.y > 650.0F; ++i) {
    falling.step({});
    const Vec2 at = falling.ballAt(0)->shown;
    if (i > 2) {
      least = std::min(least, std::hypot(at.x - was.x, at.y - was.y));
    }
    was = at;
  }
  CHECK(least > 3.0F);

  const std::string handled = changed({{R"("exit": [450,260], "exitVelocity": [0,300]})",
      R"("exit": [450,260], "exitVelocity": [0,300], "ballHandling": {}})"}});
  pack::PackGame scoop(load(handled));
  scoop.placeBall(0, {450, 200}, {0, 0});
  scoop.placeBall(1, {450, 260}, {0, 0});
  for (int i = 0; i < 100; ++i) {
    scoop.placeBall(1, {450, 262}, {0, 0});
    scoop.step({});
    CHECK(scoop.ballAt(0)->position.y == 200.0F);
  }
  scoop.placeBall(1, {300, 900}, {0, 0});
  scoop.step({});
  CHECK(near(scoop.ballAt(0)->position.x, 450.0F) && scoop.ballAt(0)->position.y > 250.0F);
}

// A sinking riser stays solid to its height, then shows its hatch shut.
void riserCheck() {
  const std::string json = changed(
      {{R"("elements": [)", R"("sheets": {"t": {"image": "t.png", "columns": 3,
          "rows": 1, "cell": [10, 10], "frames": ["hatch_closed", "hatch_open", "tower_up"]}},
        "elements": [{"type": "riser", "id": "tower", "center": [300, 600], "radius": 25,
          "seconds": 0.5, "solidUntilLowerHeightFrac": 0.2,
          "hatchCloseAtLowerHeightFrac": 0.18},)"},
       {R"("sprites": [)", R"("sprites": [{"id": "hatch", "image": "t.png", "columns": 3,
          "x": 0, "y": 0, "w": 10, "h": 10, "frame": 0, "frames": 2, "follow": "tower",
          "downFrame": 0},)"}});
  pack::PackGame game(load(json));
  const std::size_t tower = static_cast<std::size_t>(game.spec().findElement("tower"));
  game.raise("tower");
  run(game, 70);
  CHECK(game.riserHeight(tower) == 1.0F && !game.isDown("tower"));
  game.lower("tower");
  while (game.riserHeight(tower) > 0.22F) {
    game.step({});
  }
  CHECK(!game.isDown("tower") && game.sprite(0).frame == 1);
  while (game.riserHeight(tower) > 0.18F) {
    game.step({});
  }
  CHECK(game.isDown("tower") && game.sprite(0).frame == 0);
}

// The serve's hatch follows the serve, the ball on the rod and the launch.
void wellCheck() {
  const std::string json = changed(
      {{R"("elements": [)", R"("sheets": {"w": {"image": "w.png", "columns": 4,
          "rows": 1, "cell": [10, 10], "frames": ["closed", "opening_1", "opening_2", "open"]}},
        "ballPath": {"ballServe": {"postDrainDelaySec": 0.18, "ball_serve_roll": {
            "durationSec": 0.24, "waypoints": [[590,1340],[570,1300]]},
          "wellAnimation": {"toyId": "well", "sheet": "well", "defaultFrame": "closed",
            "onServeStart": [{"tSec": 0, "frame": "opening_1"}, {"tSec": 0.06, "frame": "open"}],
            "onBallOnRod": [{"tSec": 0, "frame": "opening_2"}, {"tSec": 0.1, "frame": "closed"}],
            "onLaunch": [{"tSec": 0, "frame": "closed"}]}}},
        "elements": [)"},
       {R"("sprites": [)", R"("sprites": [{"id": "well", "image": "w.png", "columns": 4,
          "x": 0, "y": 0, "w": 10, "h": 10, "frame": 0},)"}});
  pack::PackGame game(load(json));
  // A new game stands here until the first tap: shut, and no ball to be seen.
  CHECK(game.sprite(0).frame == 0);
  CHECK(game.ballAt(0)->alpha <= 0.0F);
  run(game, 1);
  CHECK(game.sprite(0).frame == 1);
  CHECK(game.ballAt(0)->alpha > 0.0F);
  run(game, 9);
  CHECK(game.sprite(0).frame == 3);
  run(game, 20);  // In by 29 steps.
  CHECK(game.sprite(0).frame == 2);
  run(game, 20);
  CHECK(game.sprite(0).frame == 0);
  // Let go while the next is still coming: its launch shuts the hatch.
  pack::PackGame early(load(json));
  run(early, 6, true);
  run(early, 40);
  CHECK(early.sprite(0).frame == 0);
  // The next ball: shut until the very step it is first to be seen.
  early.placeBall(0, {280, 1345}, {0, 600});
  int gone = 0;
  while (early.ball() < 2 && ++gone < 400) {
    early.step({});
  }
  int waited = 0;
  while (early.ballAt(0)->alpha <= 0.0F && ++waited < 100) {
    CHECK(early.sprite(0).frame == 0);
    early.step({});
  }
  CHECK(waited > 10 && waited < 100);
  CHECK(early.sprite(0).frame == 1);
}

// A flipper swings by the strength of the press, read as it goes.
void flipperCheck() {
  const std::string json = changed({{R"("activeDeg": -30},)",
      R"("activeDeg": -30, "upSpeedMin": 6, "upSpeedMax": 20, "returnSpeed": 4},)"}});
  const auto turned = [&](float strength, int count) {
    pack::PackGame game(load(json));
    InputState input;
    input.leftFlipper = true;
    input.leftStrength = strength;
    const float rest = game.elementPose(3).angle;
    for (int i = 0; i < count; ++i) {
      game.step(input);
    }
    return std::abs(game.elementPose(3).angle - rest);
  };
  CHECK(near(turned(0.0F, 4), 4.0F * 6.0F / 120.0F));
  CHECK(near(turned(1.0F, 4), 4.0F * 20.0F / 120.0F));
  CHECK(turned(0.5F, 4) > turned(0.0F, 4) && turned(0.5F, 4) < turned(1.0F, 4));
  // Stronger mid-swing, and back down at its own speed.
  pack::PackGame game(load(json));
  InputState input;
  input.leftFlipper = true;
  input.leftStrength = 0.0F;
  const float rest = game.elementPose(3).angle;
  game.step(input);
  input.leftStrength = 1.0F;
  game.step(input);
  const float up = std::abs(game.elementPose(3).angle - rest);
  CHECK(near(up, 26.0F / 120.0F));
  game.step({});
  CHECK(near(std::abs(game.elementPose(3).angle - rest), up - 4.0F / 120.0F));
}

// A post throws a ball off as fast as it says, nothing goes faster than the
// cap, and a script kicks as fast as the table says.
void kickCheck() {
  const std::string json = changed({{R"({"type": "drain")",
      R"({"type": "post", "id": "save", "center": [300,900], "radius": 10, "minRebound": 900},
 {"type": "sensor", "id": "kickback", "center": [80,900], "radius": 12, "kick": 1234},
 {"type": "drain")"}});
  pack::PackGame game(load(json));
  CHECK(game.kickSpeed("kickback", 5.0F) == 1234.0F && game.kickSpeed("absent", 5.0F) == 5.0F);
  game.placeBall(0, {300, 870}, {0, 120});
  float up = 0.0F;
  float was = 870.0F;
  for (int i = 0; i < 30; ++i) {
    game.step({});
    const float y = game.ballAt(0)->position.y;
    up = std::max(up, (was - y) * 120.0F);
    was = y;
  }
  CHECK(up > 750.0F);
  game.placeBall(0, {300, 500}, {0, 9000});
  game.step({});
  CHECK((game.ballAt(0)->position.y - 500.0F) * 120.0F <= 2755.0F);
}

void tiltNow(pack::PackGame& game) {
  for (int i = 0; i < 3; ++i) {
    game.step({.nudgeUp = true});
    game.step({});
  }
}

// Tilting ends the ball save and takes back what is not yet in play; a new
// ball in the launcher cannot be tilted.
void tiltCheck() {
  const std::string json =
      changed({{R"("balls": 2,)", R"("balls": 2, "ballSaveSeconds": 10,)"}});
  pack::PackGame fresh(load(json));
  run(fresh, 30);
  tiltNow(fresh);
  tiltNow(fresh);
  CHECK(!fresh.tilted() && fresh.ball() == 1);
  // A saved ball waiting to come back is lost, and the next is untilted.
  for (const bool wait : {false, true}) {
    pack::PackGame game(load(handed()));
    game.saveBall(10.0);
    run(game, 60);
    run(game, 60, true);
    run(game, 60);
    game.placeBall(0, {280, 1360}, {0, 100});
    run(game, 2);
    if (wait) {  // Until it waits to come back.
      for (int i = 0; i < 600 && game.ballsQueued() == 0; ++i) {
        game.step({});
      }
      CHECK(game.ballsQueued() == 1);
    }
    CHECK(game.ball() == 1);
    tiltNow(game);
    run(game, 60);
    CHECK(game.ball() == 2 && !game.tilted() && game.ballsQueued() == 0);
    CHECK(game.ballCount() == 1);
  }
  // Tilted in play: no save.
  pack::PackGame play(load(json));
  run(play, 30);
  run(play, 60, true);
  run(play, 60);
  play.placeBall(0, {300, 900}, {0, 0});
  play.step({});
  tiltNow(play);
  CHECK(play.tilted() && !play.ballSaveLit());
}

}  // namespace

void testBallPath() {
  flipperCheck();
  kickCheck();
  tiltCheck();
  riserCheck();
  wellCheck();
  joinAndScoopCheck();
  strikeCheck();
  outAndDeckCheck();
  slopeCheck();
  ribbonCheck();
  intoCheck();
  serveCheck();
  holeCheck();
  drainCheck();
  entryCheck();
  plungerCheck();
  saveCheck();
  orderCheck();
  heightCheck();
}
