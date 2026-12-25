// The ball's path as a table may describe it (docs/TABLES.md, "The ball's
// path"): draw order, heights, hand-overs and the plunger.
#include <algorithm>
#include <cmath>
#include <cstdio>
#include <string>
#include <string_view>
#include <vector>

#include "Check.hpp"
#include "PackFixture.hpp"
#include "Suites.hpp"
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

}  // namespace

void testBallPath() {
  orderCheck();
  heightCheck();
}
