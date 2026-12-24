#pragma once

#include <array>
#include <cstddef>
#include <memory>
#include <span>

#include "core/pack/Wav.hpp"

// Plays a table's sound files: effects on a fixed set of voices over one
// looping piece of music, which crosses over to the next when asked. No
// device access.
namespace pinball::pack {

class ClipMixer {
 public:
  static constexpr std::size_t kVoices = 24;
  // Half a second from one piece of music to the next.
  static constexpr float kFadeStep = 2.0F / kClipRate;

  // The clips must outlive the mixer.
  void play(const Clip& clip, float gain) noexcept;
  // Loops from loopStart to loopEnd (in the mixer's samples; 0: the end).
  // Null: fade to silence. The same clip again changes nothing.
  void setMusic(const Clip* clip, float gain, std::size_t loopStart = 0,
                std::size_t loopEnd = 0) noexcept;
  // The music rests where it is, and the effects stop.
  void setPaused(bool paused) noexcept { paused_ = paused; }
  void setVolumes(float effects, float music) noexcept {
    effects_ = effects;
    musicVolume_ = music;
  }
  void render(std::span<float> out) noexcept;
  [[nodiscard]] std::size_t activeVoices() const noexcept;

 private:
  struct Voice {
    const Clip* clip = nullptr;
    std::size_t at = 0;
    float gain = 0.0F;
  };
  struct Track {
    const Clip* clip = nullptr;
    std::size_t at = 0;
    std::size_t loopStart = 0;
    std::size_t loopEnd = 0;
    float gain = 0.0F;
    float fade = 0.0F;
  };
  static float next(Track& track) noexcept;

  std::array<Voice, kVoices> voices_{};
  Track current_;
  Track leaving_;
  float effects_ = 1.0F;
  float musicVolume_ = 1.0F;
  float pauseGain_ = 1.0F;
  bool paused_ = false;
};

}  // namespace pinball::pack
