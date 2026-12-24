#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <fstream>
#include <iterator>
#include <string>
#include <string_view>
#include <utility>
#include <vector>

#include "Check.hpp"
#include "PackFixture.hpp"
#include "Suites.hpp"
#include "core/pack/Interface.hpp"
#include "core/pack/ClipMixer.hpp"
#include "core/pack/Json.hpp"
#include "core/pack/PackGame.hpp"
#include "core/pack/PackLayout.hpp"
#include "core/pack/Wav.hpp"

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

void packCheckTiltAndSprites() {
  pack::PackGame game(fixture());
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

// A mono 16 bit file at 24 kHz holding these samples.
std::vector<std::uint8_t> wav(std::span<const std::int16_t> samples) {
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
  put(1, 2);
  put(24000, 4);
  put(48000, 4);
  put(2, 2);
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
          CHECK(c.art.y >= -1.0F && c.art.y + c.art.h <= s.height + 1.0F);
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

void packCheckCuesWithoutFiles() {
  pack::PackGame game(fixture());
  InputState held;
  held.leftFlipper = true;
  game.step(held);
  // The test table has no flipper file; the cue is still reported.
  CHECK(std::ranges::find(game.sounds(), std::string("flipper")) != game.sounds().end());
}

void packCheckAudio() {
  const std::array<std::int16_t, 4> raw{16384, 16384, -16384, -16384};
  std::vector<std::uint8_t> file = wav(raw);
  const auto clip = pack::decodeWav(file);
  CHECK(clip.has_value());
  CHECK(clip->samples.size() == 8);
  CHECK(clip->samples[0] == 0.5F);
  CHECK(clip->samples[7] == -0.5F);
  file.resize(file.size() - 2);  // The data chunk now runs past the end.
  CHECK(!pack::decodeWav(file));
  CHECK(!pack::decodeWav({}));

  pack::ClipMixer mixer;
  mixer.play(*clip, 1.0F);
  std::array<float, 16> out{};
  mixer.render(out);
  CHECK(out[0] == 0.5F);
  CHECK(out[8] == 0.0F);
  CHECK(mixer.activeVoices() == 0);
  mixer.setMusic(&*clip, 1.0F);
  std::vector<float> half(static_cast<std::size_t>(pack::kClipRate), 0.0F);
  mixer.render(half);
  CHECK(std::ranges::any_of(half, [](float v) { return v > 0.4F; }));  // Looping.
  mixer.setPaused(true);
  mixer.render(half);
  CHECK(half.back() == 0.0F);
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

// The solver makes each of the design's own screens, so that a screen the
// design did not list is arranged as the design would have arranged it.
void packCheckSolver() {
  std::ifstream file(PINBALL_UI_JSON, std::ios::binary);
  const std::string json{std::istreambuf_iterator<char>(file), {}};
  const auto design = pack::parseInterface(json);
  CHECK(design.has_value());
  if (!design) {
    return;
  }
  CHECK(design->screens.size() == 12);
  const auto near = [](const screen::Rect& a, const screen::Rect& b) {
    return std::abs(a.x - b.x) <= 1.0F && std::abs(a.y - b.y) <= 1.0F &&
           std::abs(a.w - b.w) <= 1.0F && std::abs(a.h - b.h) <= 1.0F;
  };
  for (const pack::DesignScreen& want : design->screens) {
    const bool keys = want.mode == pack::ScreenMode::Desktop;
    const auto got =
        pack::solve(want.surface, keys ? screen::Idiom::Desktop : screen::Idiom::Touch, want.tablet,
                    640, 960);
    CHECK(got.mode == want.mode);
    CHECK(near(got.table, want.table));
    CHECK(near(got.strip, want.strip));
    CHECK(near(got.deck, want.deck));
    CHECK(near(got.panel, want.panel));
    CHECK(near(got.score, want.score));
    CHECK(near(got.status, want.status));
    CHECK(near(got.message, want.message));
    for (std::size_t i = 0; i < pack::kControls; ++i) {
      CHECK(near(got.controls[i].art, want.controls[i].art));
      CHECK(near(got.controls[i].touch, want.controls[i].touch));
      CHECK(got.controls[i].angle == want.controls[i].angle);
    }
  }
}

}  // namespace

void testPack() {
  packCheckAudio();
  packCheckLayout();
  packCheckJson();
  packCheckLoading();
  packCheckServeAndLaunch();
  packCheckElements();
  packCheckDrops();
  packCheckFlippersAndDrains();
  packCheckTiltAndSprites();
  packCheckSameGameTwice();
  packCheckRails();
  packCheckMechanisms();
  packCheckStuckBall();
  packCheckCuesWithoutFiles();
  packCheckInterface();
  packCheckSolver();
  packCheckRisers();
  packCheckSavedGames();
}
