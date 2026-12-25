#include <cstdint>
#include <fstream>
#include <iterator>
#include <map>
#include <string>

#include "Check.hpp"
#include "Suites.hpp"
#include "core/Feedback.hpp"
#include "core/Press.hpp"
#include "core/pack/PackGame.hpp"
#include "core/pack/SoundBoard.hpp"
#include "core/pack/TableSpec.hpp"

using namespace pinball;
using namespace pinball::press;

namespace {

constexpr std::uint64_t kMs = 1'000'000;

bool near(float a, float b, float by = 0.006F) { return a > b - by && a < b + by; }

// One tap, 100 ms in, on a device tilted this far, its jolt peaking at g.
float tap(float tiltDeg, float g) {
  PressSense sense;
  sense.setSensor(true);
  for (std::uint64_t ms = 0; ms < 100; ms += 10) {
    sense.add({ms * kMs, 0.0F, 0.0F, tiltDeg});
  }
  sense.touch(false, 100 * kMs);
  sense.add({102 * kMs, g, 0.0F, tiltDeg});
  sense.settle(114 * kMs);
  return sense.strength(false);
}

// How many voices a left press of this strength starts, when only the takes
// named for `tier` have any sound.
std::size_t voices(const std::string& id, const std::string& tier, float strength,
                   bool waits = false) {
  std::ifstream file(std::string(PINBALL_TABLES_DIR) + "/" + id + "/table.json");
  std::string error;
  auto spec = pack::loadTable(std::string{std::istreambuf_iterator<char>(file), {}}, error);
  CHECK(spec.has_value());
  if (!spec) {
    return 0;
  }
  std::map<std::string, pack::Clip> clips;
  for (const pack::SoundFile& sound : spec->sounds) {
    if (!sound.byPress) {
      continue;
    }
    CHECK(sound.bands.size() == 3 && sound.bands[1].atLeast == 0.35F &&
          sound.bands[2].atLeast == 0.75F);
    for (const pack::SoundBand& band : sound.bands) {
      CHECK(band.gainRange.set && band.pitchRange.set);
      for (const std::string& take : band.takes) {
        const bool soft = take.find("_soft") != std::string::npos;
        const bool hard = take.find("_hard") != std::string::npos;
        if (tier == (soft ? "soft" : hard ? "hard" : "mid")) {
          clips[take] = {std::vector<float>(4800, 0.25F), 1, 48000};
        }
      }
    }
  }
  pack::PackGame game(std::move(*spec));
  pack::SoundBoard board;
  board.load(game.spec(), clips);
  InputState input;
  input.leftFlipper = true;
  input.leftStrength = strength;
  board.setPresses({strength, waits}, {});
  game.step(input);
  board.step(game, nullptr);
  if (waits) {
    CHECK(board.mixer().activeVoices() == 0);
    board.playWaiting();
    CHECK(board.mixer().activeVoices() == 0);
    board.setPresses({strength, false}, {});
    board.playWaiting();
  }
  return board.mixer().activeVoices();
}

}  // namespace

void testPress() {
  // The design's reference points (gameplay_feel.json).
  CHECK(joltStrength(0.02F) == 0.0F);
  CHECK(near(joltStrength(0.05F), 0.077F, 0.01F));
  CHECK(near(joltStrength(0.19F), 0.47F, 0.01F));
  CHECK(joltStrength(0.44F) == 1.0F);
  CHECK(joltStrength(2.0F) == 1.0F);

  if (!kTouchStrengthFromMotion) {
    CHECK(tap(30.0F, 0.44F) == kFlatStrength);
  } else {
    // Held: the jolt says. Flat and gentle: brisk, whatever the tap.
    CHECK(near(tap(30.0F, 0.32F), joltStrength(0.32F)));
    CHECK(tap(2.0F, 0.05F) == kFlatStrength);
    // A firm jolt is a hand, flat or not.
    CHECK(tap(2.0F, 0.44F) == 1.0F);

    PressSense sense;
    sense.setSensor(true);
    sense.touch(true, 100 * kMs);
    CHECK(sense.pending(true) && sense.strength(true) == kStartStrength);
    sense.settle(113 * kMs);
    CHECK(sense.pending(true));
    sense.settle(114 * kMs);  // No reading came.
    CHECK(!sense.pending(true) && sense.strength(true) == kFlatStrength);
    CHECK(sense.strength(false) == kKeyStrength);
    // Past its peak after 10 ms: settled early.
    sense.touch(true, 200 * kMs);
    sense.add({201 * kMs, 0.3F, 0.0F, 30.0F});
    sense.add({211 * kMs, 0.1F, 0.0F, 30.0F});
    sense.settle(212 * kMs);
    CHECK(!sense.pending(true));
    sense.key(true);
    CHECK(sense.strength(true) == kKeyStrength);
  }

  // Without a sensor there is nothing to wait for.
  PressSense none;
  none.touch(false, 0);
  CHECK(!none.pending(false) && none.strength(false) == kFlatStrength);

  CHECK(near(flipPulse(0.0F).intensity, 0.16F));
  CHECK(near(flipPulse(0.0F).sharpness, 0.42F));
  CHECK(near(flipPulse(0.0F).durationSeconds, 0.014F, 0.0005F));
  CHECK(near(flipPulse(0.35F).intensity, 0.40F));
  CHECK(near(flipPulse(1.0F).intensity, 1.0F));
  CHECK(near(flipPulse(1.0F).sharpness, 0.98F));
  CHECK(near(flipPulse(1.0F).durationSeconds, 0.048F, 0.0005F));
  CHECK(near(ballHitPulse(0.0F).intensity, 0.20F));
  CHECK(near(ballHitPulse(9000.0F).intensity, 0.88F));

  // Each tier plays its own takes and no other's; a touch's sound waits.
  for (const char* const id : {"abyss_carnival", "molten_sugar_kingdom", "neon_monster_jam"}) {
    CHECK(voices(id, "soft", 0.2F) >= 1);
    CHECK(voices(id, "soft", 0.88F) == 0);
    CHECK(voices(id, "mid", 0.72F) >= 1);
    CHECK(voices(id, "mid", 0.2F) == 0);
    CHECK(voices(id, "hard", 0.88F) >= 1);
    CHECK(voices(id, "hard", 0.72F) == 0);
    CHECK(voices(id, "hard", 0.88F, true) >= 1);
  }
}
