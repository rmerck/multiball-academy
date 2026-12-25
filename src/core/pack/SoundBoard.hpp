#pragma once

#include <array>
#include <cstdint>
#include <map>
#include <string>
#include <string_view>
#include <vector>

#include "core/pack/ClipMixer.hpp"
#include "core/pack/PackGame.hpp"
#include "core/pack/PackShows.hpp"
#include "core/pack/TableSpec.hpp"

// Turns what a table's game does into sound, as its table file says: takes,
// strength bands, layers, pitch, position, ducking, spoken lines and held
// loops. Its chance is its own: nothing here reaches the game.
namespace pinball::pack {

// What is wrong with a song in tracks, or nothing: its loops must all be
// there, at one rate and of one length.
[[nodiscard]] std::string stemProblem(const TableSpec& spec,
                                      const std::map<std::string, Clip>& clips);

// The press behind a flipper's sound.
struct FlipPress {
  float strength = 0.88F;
  bool pending = false;  // Not yet measured: its sound waits for it.
};

class SoundBoard {
 public:
  // The two sides' presses, before step() and before playWaiting().
  void setPresses(FlipPress left, FlipPress right) noexcept { presses_ = {left, right}; }
  // Plays the flipper sounds whose presses are no longer pending.
  void playWaiting();
  void dropWaiting() noexcept { waiting_.clear(); }
  // The clips are by file name; both must outlive the board or be let go by
  // unload(), which has to come between one table and the next.
  void load(const TableSpec& spec, const std::map<std::string, Clip>& clips) noexcept;
  void unload() noexcept;
  // The table has effects of its own, so no stand-in belongs on it.
  [[nodiscard]] bool hasEffects() const noexcept;
  // Everything the game's latest step asks to be heard: its cues, its named
  // moments (the full name, or else the short one) and one spoken line. What a
  // light show sounds for itself (may be null) is left to it.
  void step(const PackGame& game, const PackShows* shows);
  // Plays the effect of that name. False if the table has none. `speed` is
  // the ball's, in table units a second, and `x` where it happened; either is
  // below zero when not known.
  bool play(std::string_view name, float speed = -1.0F, float x = -1.0F);
  // Speaks the line of that name, if the table has one and it may be said now.
  bool speak(std::string_view name);
  // A light show's sound, by its place in the table's list, unless this
  // step has already played it. It takes the strength and place of the cue it
  // stands in for; with none, `x` (below zero: not known).
  void showSound(int sound, float x = -1.0F);
  // The music of that name, or at that place; none, silence.
  void music(std::string_view name);
  void music(int sound);
  // PackGame::tracks(): taken up by the song playing, and by any started
  // later.
  void tracks(std::span<const TrackSet> tracks);
  void roll(const Rolling& rolling);
  [[nodiscard]] ClipMixer& mixer() noexcept { return mixer_; }
  [[nodiscard]] const ClipMixer& mixer() const noexcept { return mixer_; }

 private:
  enum class Kind : std::uint8_t { Effect, Loop, Line };
  // The table and what has been said of it, not what is sounding.
  void forget() noexcept;
  [[nodiscard]] const SoundFile* find(std::string_view name, Kind kind) const noexcept;
  [[nodiscard]] const Clip* clip(const std::string& file) const noexcept;
  [[nodiscard]] float pan(const SoundFile& sound, float x) const noexcept;
  // One of the takes at random, never the one played last.
  [[nodiscard]] const Clip* take(const std::vector<std::string>& takes);
  [[nodiscard]] float chance() noexcept;  // 0 to just under 1.
  // A sound that several names share is heard once in a step.
  [[nodiscard]] bool heard(const SoundFile& sound) const noexcept;
  void effect(const SoundFile& sound, float speed, float x, float rate = 1.0F,
              float gain = 1.0F, float press = 0.88F);
  // A flipper sound waiting for its press to be measured.
  struct Waiting {
    const SoundFile* sound;
    bool right;
    float x;
  };
  // A cue of this step's that a light show sounds in its stead: the cue's own
  // entry (null: none), how hard it was and where.
  struct Replaced {
    const SoundFile* sound;
    PackGame::CueAt at;
  };
  void line(const SoundFile& sound);
  void loop(std::size_t slot, const SoundFile* sound, float part, float x);
  void applyTracks() noexcept;

  const TableSpec* spec_ = nullptr;
  const SoundFile* song_ = nullptr;  // The music last asked for.
  std::vector<TrackSet> tracks_;
  const std::map<std::string, Clip>* clips_ = nullptr;
  std::map<std::string, std::size_t> last_;      // By a list's first file.
  std::map<std::string, std::uint64_t> spoken_;  // When each line was last said.
  std::vector<const std::string*> played_;       // This step's, by file.
  std::vector<Replaced> replaced_;
  std::array<FlipPress, 2> presses_{};
  std::vector<Waiting> waiting_;
  std::uint32_t seed_ = 0x2545F491U;
  ClipMixer mixer_;
};

}  // namespace pinball::pack
