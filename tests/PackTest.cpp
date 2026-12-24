#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <string>
#include <string_view>
#include <utility>
#include <vector>

#include "Check.hpp"
#include "PackFixture.hpp"
#include "Suites.hpp"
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
  packCheckCuesWithoutFiles();
}
