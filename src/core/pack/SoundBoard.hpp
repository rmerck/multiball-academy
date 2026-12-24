#pragma once

#include <cstdint>
#include <map>
#include <string>
#include <string_view>

#include "core/pack/ClipMixer.hpp"
#include "core/pack/TableSpec.hpp"

// Turns a table's cues into sound as its table file says: takes, strength
// bands, layers, pitch, position, ducking and held loops. Its chance is its
// own: nothing here reaches the game.
namespace pinball::pack {

// What the rolling loops follow. A speed below zero: no such ball.
struct Rolling {
  float speed = -1.0F;  // The fastest ball loose on the table.
  float x = -1.0F;
  float railSpeed = -1.0F;  // The fastest ball on a rail.
  float railX = -1.0F;
  int rail = -1;  // Its element.
};

class SoundBoard {
 public:
  // The clips are by file name; both must outlive the board or be let go by
  // unload().
  void load(const TableSpec& spec, const std::map<std::string, Clip>& clips) noexcept;
  void unload() noexcept;
  // The table has effects of its own, so no stand-in belongs on it.
  [[nodiscard]] bool hasEffects() const noexcept;
  // Plays the effect of that name. False if the table has none. `speed` is
  // the ball's, in table units a second, and `x` where it happened; either is
  // below zero when not known.
  bool play(std::string_view name, float speed = -1.0F, float x = -1.0F);
  // The music of that name; none of that name, silence.
  void music(std::string_view name);
  void roll(const Rolling& rolling);
  [[nodiscard]] ClipMixer& mixer() noexcept { return mixer_; }

 private:
  [[nodiscard]] const SoundFile* find(std::string_view name, bool loop) const noexcept;
  [[nodiscard]] const Clip* clip(const std::string& file) const noexcept;
  [[nodiscard]] float pan(const SoundFile& sound, float x) const noexcept;
  // One of the takes at random, never the one played last.
  [[nodiscard]] const Clip* take(const std::vector<std::string>& takes);
  [[nodiscard]] float chance() noexcept;  // 0 to just under 1.
  void loop(std::size_t slot, const SoundFile* sound, float speed, float x);

  const TableSpec* spec_ = nullptr;
  const std::map<std::string, Clip>* clips_ = nullptr;
  std::map<std::string, std::size_t> last_;  // By a list's first file.
  std::uint32_t seed_ = 0x2545F491U;
  ClipMixer mixer_;
};

}  // namespace pinball::pack
