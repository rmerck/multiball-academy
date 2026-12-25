// Songs made of several loops (core/pack/ClipMixer.hpp, setSong): rendered
// offline from generated signals, and compared sample for sample.
#include <algorithm>
#include <array>
#include <cmath>
#include <cstddef>
#include <cstdint>
#include <map>
#include <numbers>
#include <span>
#include <string>
#include <vector>

#include "Check.hpp"
#include "PackFixture.hpp"
#include "Suites.hpp"
#include "core/pack/PackGame.hpp"
#include "core/pack/SoundBoard.hpp"
#include "core/pack/TableSpec.hpp"

namespace {

using namespace pinball;
using pack::At;
using pack::Clip;
using pack::ClipMixer;
using pack::SongLayer;
using pack::TrackSet;

constexpr std::size_t kStems = 6;
// Long enough for the song's own fade-in, the shortest there is, to be over.
constexpr std::size_t kSettled = 100;

Clip silence(std::size_t frames, std::uint32_t channels = 1) {
  Clip clip;
  clip.channels = channels;
  clip.sourceRate = pack::kClipRate;
  clip.samples.assign(frames * channels, 0.0F);
  return clip;
}

Clip flat(float value, std::size_t frames) {
  Clip clip = silence(frames);
  std::ranges::fill(clip.samples, value);
  return clip;
}

// Noise, so that a stem one sample out of place cannot pass for itself.
Clip noise(std::uint32_t seed, std::size_t frames, std::uint32_t channels) {
  Clip clip = silence(frames, channels);
  for (float& sample : clip.samples) {
    seed ^= seed << 13U;
    seed ^= seed >> 17U;
    seed ^= seed << 5U;
    sample = (static_cast<float>(seed >> 8U) / 16777216.0F - 0.5F) * 0.2F;
  }
  return clip;
}

void start(ClipMixer& mixer, std::span<const Clip> stems, std::size_t loopStart = 0,
           float bpm = 0.0F, int beatsPerBar = 4, bool on = true) {
  std::array<SongLayer, ClipMixer::kTracks> layers{};
  for (std::size_t i = 0; i < stems.size(); ++i) {
    layers[i] = {&stems[i], 1.0F, on};
  }
  mixer.setCrossfade(0.001F);
  mixer.setSong(std::span(layers).first(stems.size()), 1.0F, loopStart, 0, bpm, beatsPerBar);
}

// The left channel of the next `frames`, rendered in uneven pieces.
std::vector<float> left(ClipMixer& mixer, std::size_t frames) {
  std::vector<float> stereo(frames * 2, 0.0F);
  constexpr std::array<std::size_t, 5> kPieces{1, 735, 2048, 13, 4096};
  for (std::size_t done = 0, n = 0; done < frames; ++n) {
    const std::size_t take = std::min(frames - done, kPieces[n % kPieces.size()]);
    mixer.render(std::span(stereo).subspan(done * 2, take * 2));
    done += take;
  }
  std::vector<float> out(frames);
  for (std::size_t i = 0; i < frames; ++i) {
    out[i] = stereo[i * 2];
  }
  return out;
}

float biggestStep(const std::vector<float>& out) {
  float most = 0.0F;
  for (std::size_t i = 1; i < out.size(); ++i) {
    most = std::max(most, std::abs(out[i] - out[i - 1]));
  }
  return most;
}

// Six stems sound, sample for sample, as the one file that is their sum:
// through many turns of the loop, pauses, muted music, and after each stem
// has been out and come back.
void stemsStayLocked() {
  constexpr std::size_t kFrames = 9001;
  constexpr std::size_t kLoopStart = 1234;
  std::vector<Clip> stems;
  Clip sum = silence(kFrames, 2);
  for (std::uint32_t i = 0; i < kStems; ++i) {
    stems.push_back(noise(i * 7919U + 1U, kFrames, i % 2U + 1U));
    for (std::size_t f = 0; f < kFrames; ++f) {
      for (std::size_t c = 0; c < 2; ++c) {
        sum.samples[f * 2 + c] +=
            stems[i].samples[f * stems[i].channels + std::min<std::size_t>(c, stems[i].channels - 1)];
      }
    }
  }
  ClipMixer many;
  ClipMixer one;
  start(many, stems, kLoopStart);
  start(one, std::span(&sum, 1), kLoopStart);
  const auto same = [&many, &one](std::size_t frames, std::size_t skip = 0) {
    const std::vector<float> a = left(many, frames);
    const std::vector<float> b = left(one, frames);
    float worst = 0.0F;
    for (std::size_t i = skip; i < frames; ++i) {
      worst = std::max(worst, std::abs(a[i] - b[i]));
    }
    CHECK(worst < 1.0e-5F);
  };
  same(5 * kFrames);
  for (ClipMixer* m : {&many, &one}) {
    m->setPaused(true);
  }
  same(20000);
  CHECK(std::ranges::all_of(left(many, 500), [](float v) { return v == 0.0F; }));
  (void)left(one, 500);
  for (ClipMixer* m : {&many, &one}) {
    m->setPaused(false);
  }
  same(2 * kFrames);
  for (ClipMixer* m : {&many, &one}) {
    m->setVolumes(1.0F, 0.0F);
  }
  same(7777);
  for (ClipMixer* m : {&many, &one}) {
    m->setVolumes(1.0F, 1.0F);
  }
  same(3333);
  // Each stem out in turn, and all of them back.
  for (std::size_t i = 0; i < kStems; ++i) {
    many.setTrack(i, {false, At::Now, 0.02F});
    (void)left(many, 2500);
    (void)left(one, 2500);
  }
  CHECK(std::ranges::all_of(left(many, 4000), [](float v) { return v == 0.0F; }));
  (void)left(one, 4000);
  for (std::size_t i = 0; i < kStems; ++i) {
    many.setTrack(i, {true, At::Now, 0.02F});
  }
  same(3 * kFrames, 2000);  // Once the fade is over, as if never gone.
  CHECK(many.activeVoices() == 0);

  // Where the loop is, not only that the two agree: the frame after the last
  // is loopStart, in every stem.
  ClipMixer again;
  start(again, stems, kLoopStart);
  const std::vector<float> out = left(again, kFrames + 2000);
  for (std::size_t n : {kSettled, kFrames - 1, kFrames, kFrames + 1, kFrames + 1999}) {
    const std::size_t at = n < kFrames ? n : kLoopStart + (n - kFrames);
    CHECK(std::abs(out[n] - sum.samples[at * 2]) < 1.0e-5F);
  }
}

void stemsFadeWithoutClicks() {
  constexpr std::size_t kFrames = 48000;
  std::vector<Clip> stems;
  for (std::size_t i = 0; i < kStems; ++i) {
    stems.push_back(flat(0.1F, kFrames));
  }
  ClipMixer mixer;
  start(mixer, stems);
  (void)left(mixer, kSettled);
  // 10 ms is 480 frames: a straight line down, from this frame.
  mixer.setTrack(2, {false, At::Now, 0.01F});
  std::vector<float> out = left(mixer, 600);
  CHECK(std::abs(out[0] - 0.6F) < 1.0e-6F);
  CHECK(std::abs(out[240] - 0.55F) < 1.0e-4F);
  CHECK(std::abs(out[481] - 0.5F) < 1.0e-6F);
  CHECK(biggestStep(out) < 0.1F / 480.0F + 1.0e-6F);
  // Asking again changes nothing; turned round half-way, it carries on from
  // where it had got to.
  mixer.setTrack(2, {false, At::Now, 0.01F});
  mixer.setTrack(2, {true, At::Now, 0.01F});
  out = left(mixer, 240);
  mixer.setTrack(2, {false, At::Now, 0.01F});
  const std::vector<float> back = left(mixer, 400);
  out.insert(out.end(), back.begin(), back.end());
  CHECK(biggestStep(out) < 0.1F / 480.0F + 1.0e-6F);
  CHECK(std::abs(out.back() - 0.5F) < 1.0e-6F);
  // No fade asked for is still not a step: 5 ms.
  mixer.setTrack(2, {true, At::Now, 0.0F});
  out = left(mixer, 300);
  CHECK(biggestStep(out) < 0.1F / 240.0F + 1.0e-6F);
  CHECK(std::abs(out.back() - 0.6F) < 1.0e-6F);
  // Each on its own: five out, one left.
  for (std::size_t i = 1; i < kStems; ++i) {
    mixer.setTrack(i, {false, At::Now, 0.005F});
  }
  CHECK(std::abs(left(mixer, 300).back() - 0.1F) < 1.0e-6F);
}

// The frame at which a change asked for at `from` is first heard.
std::size_t firstChange(ClipMixer& mixer, std::size_t from, std::size_t frames, float level) {
  const std::vector<float> out = left(mixer, frames);
  for (std::size_t i = 0; i < out.size(); ++i) {
    if (std::abs(out[i] - level) > 1.0e-6F) {
      return from + i;
    }
  }
  return 0;
}

void stemsWaitForTheBeat() {
  // 120 a minute: a beat is 24000 frames, a bar of four 96000.
  std::vector<Clip> two{flat(0.1F, 192000), flat(0.1F, 192000)};
  {
    ClipMixer mixer;
    start(mixer, two, 0, 120.0F);
    (void)left(mixer, 1000);
    mixer.setTrack(1, {false, At::Beat, 0.01F});
    // The fade begins at the beat: that frame is as before, the next is not.
    CHECK(firstChange(mixer, 1000, 30000, 0.2F) == 24001);
    mixer.setTrack(1, {true, At::Bar, 0.01F});
    CHECK(firstChange(mixer, 31000, 80000, 0.1F) == 96001);
    // Asked for in every frame of the game, it still comes at the bar.
    for (std::size_t n = 111000; n < 191000; n += 800) {
      mixer.setTrack(0, {false, At::Bar, 0.01F});
      CHECK(std::ranges::all_of(left(mixer, 800), [](float v) { return std::abs(v - 0.2F) < 1e-6F; }));
    }
    mixer.setTrack(0, {false, At::Bar, 0.01F});
    // The bar at the loop's end is the first frame of the next turn.
    CHECK(firstChange(mixer, 191000, 3000, 0.2F) == 192001);
  }
  {  // Taken back before the beat: nothing happens. Now overrides a wait.
    ClipMixer mixer;
    start(mixer, two, 0, 120.0F);
    (void)left(mixer, 1000);
    mixer.setTrack(1, {false, At::Beat, 0.01F});
    mixer.setTrack(1, {true, At::Beat, 0.01F});
    CHECK(firstChange(mixer, 1000, 50000, 0.2F) == 0);
    mixer.setTrack(1, {false, At::Bar, 0.01F});
    mixer.setTrack(1, {false, At::Now, 0.01F});
    CHECK(firstChange(mixer, 51000, 100, 0.2F) == 51001);
  }
  {  // A beat that is not a whole number of frames: the nearest frame to each,
     // with no error adding up. 136 a minute: beat 7 is 148235.3.
    std::vector<Clip> long_{flat(0.1F, 400000), flat(0.1F, 400000)};
    ClipMixer mixer;
    start(mixer, long_, 0, 136.0F, 4);
    (void)left(mixer, 130000);
    mixer.setTrack(1, {false, At::Beat, 0.01F});
    CHECK(firstChange(mixer, 130000, 30000, 0.2F) == 148236);
    mixer.setTrack(1, {true, At::Bar, 0.01F});
    CHECK(firstChange(mixer, 160000, 20000, 0.1F) == 169413);  // Bar 2: 169411.8.
  }
  {  // No tempo: at once.
    ClipMixer mixer;
    start(mixer, two);
    (void)left(mixer, 1000);
    mixer.setTrack(1, {false, At::Bar, 0.01F});
    CHECK(firstChange(mixer, 1000, 100, 0.2F) == 1001);
  }
}

// Sine loops that fit their length: nothing at the seam, a fade or a change
// of song is bigger than the waves themselves make.
void songsChangeWithoutClicks() {
  constexpr std::size_t kFrames = 4800;
  std::vector<Clip> stems;
  for (std::size_t i = 0; i < kStems; ++i) {
    Clip clip = silence(kFrames);
    for (std::size_t f = 0; f < kFrames; ++f) {
      clip.samples[f] = 0.1F * static_cast<float>(std::sin(
                                   2.0 * std::numbers::pi * static_cast<double>((i + 1) * f) /
                                   480.0));
    }
    stems.push_back(std::move(clip));
  }
  Clip other = silence(kFrames);
  ClipMixer mixer;
  start(mixer, stems, 0, 600.0F, 2);
  mixer.setCrossfade(0.01F);
  std::vector<float> out = left(mixer, 6000);
  const auto more = [&out, &mixer](std::size_t frames) {
    const std::vector<float> next = left(mixer, frames);
    out.insert(out.end(), next.begin(), next.end());
  };
  for (std::size_t i = 0; i < kStems; ++i) {
    mixer.setTrack(i, {false, i % 2 == 0 ? At::Now : At::Beat, 0.01F});
    more(3000);
    mixer.setTrack(i, {true, At::Bar, 0.01F});
    more(3000);
  }
  mixer.setMusic(&other, 1.0F);
  more(2000);
  // The steepest six such waves go together is under 0.028 a sample.
  CHECK(biggestStep(out) < 0.03F);
}

std::string table(std::string_view music) {
  std::string text(pinball_test::kPackTable);
  const std::string from = R"("sounds": [)";
  const std::size_t at = text.find(from);
  CHECK(at != std::string::npos);
  if (at != std::string::npos) {
    text.insert(at + from.size(), std::string(music) + ",");
  }
  return text;
}

constexpr std::string_view kSong =
    R"({"name": "ride", "music": true, "bpm": 120, "beatsPerBar": 3, "stems": [
        {"name": "a", "file": "a.wav"}, {"name": "b", "file": "b.wav", "on": false},
        {"name": "c", "file": "c.wav", "gain": 0.5}]})";

void tableAndScript() {
  std::string error;
  const auto spec = pack::loadTable(table(kSong), error);
  CHECK(error.empty());
  CHECK(spec.has_value());
  if (!spec) {
    return;
  }
  CHECK(spec->stemCount == 3);
  const std::vector<std::string> files = pack::tableFiles(*spec);
  for (const char* file : {"a.wav", "b.wav", "c.wav"}) {
    CHECK(std::ranges::find(files, std::string(file)) != files.end());
  }
  for (const std::string_view bad :
       {R"({"name": "x", "music": true, "stems": []})",
        R"({"name": "x", "stems": [{"name": "a", "file": "a.wav"}]})",
        R"({"name": "x", "music": true, "file": "a.wav", "stems": [{"name": "a", "file": "a.wav"}]})",
        R"({"name": "x", "music": true, "stems": [{"name": "a", "file": "a.wav"},
            {"name": "a", "file": "b.wav"}]})",
        R"({"name": "x", "music": true, "bpm": 0, "stems": [{"name": "a", "file": "a.wav"}]})"}) {
    std::string refused;
    (void)pack::loadTable(table(bad), refused);
    CHECK(!refused.empty());
  }

  std::map<std::string, Clip> clips;
  clips["a.wav"] = flat(0.1F, 1000);
  clips["b.wav"] = flat(0.2F, 1000);
  clips["c.wav"] = flat(0.4F, 1000);
  CHECK(pack::stemProblem(*spec, clips).empty());
  clips["c.wav"] = flat(0.4F, 999);
  CHECK(!pack::stemProblem(*spec, clips).empty());
  clips.erase("c.wav");
  CHECK(!pack::stemProblem(*spec, clips).empty());
  clips["c.wav"] = flat(0.4F, 1000);

  pack::PackGame game(*spec);
  CHECK(game.trackOn("ride", "a"));
  CHECK(!game.trackOn("ride", "b"));
  CHECK(!game.trackOn("ride", "none"));
  game.setTrack("nothing", "a", false);
  game.setTrack("ride", "a", false);
  game.setTrack("ride", "b", true, At::Bar, 0.5F);
  CHECK(game.tracks().size() == 3);
  CHECK(game.tracks()[1].at == At::Bar);
  CHECK(game.tracks()[1].fadeSeconds == 0.5F);

  // Saved and resumed: the same tracks, in force from the song's first frame.
  const std::vector<std::uint8_t> saved = game.save();
  pack::PackGame resumed(*spec);
  CHECK(resumed.load(saved));
  CHECK(!resumed.trackOn("ride", "a"));
  CHECK(resumed.trackOn("ride", "b"));
  CHECK(resumed.trackOn("ride", "c"));
  CHECK(resumed.tracks()[1].at == At::Now);
  CHECK(resumed.save() == saved);
  resumed.newGame();
  CHECK(resumed.trackOn("ride", "a"));
  CHECK(!resumed.trackOn("ride", "b"));

  // Through the board: c is at half, b on and a off as saved.
  CHECK(resumed.load(saved));
  pack::SoundBoard board;
  board.load(*spec, clips);
  board.mixer().setCrossfade(0.001F);
  board.tracks(resumed.tracks());
  board.music("ride");
  CHECK(std::abs(left(board.mixer(), 500).back() - 0.4F) < 1.0e-6F);
  resumed.setTrack("ride", "a", true);
  board.tracks(resumed.tracks());
  board.music("ride");  // The same song goes on.
  CHECK(std::abs(left(board.mixer(), 3000).back() - 0.5F) < 1.0e-6F);
}

}  // namespace

void testStems() {
  stemsStayLocked();
  stemsFadeWithoutClicks();
  stemsWaitForTheBeat();
  songsChangeWithoutClicks();
  tableAndScript();
}
