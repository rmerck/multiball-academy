#pragma once

#include <array>
#include <cstddef>
#include <cstdint>
#include <span>

#include "core/pack/Wav.hpp"

// Plays a table's sound files in stereo: effects on a fixed set of voices,
// held loops (a rolling ball) and one looping piece of music, which crosses
// over to the next when asked. No device access.
namespace pinball::pack {

// The music comes down by `db` while a sound that asks for it plays.
struct Duck {
  float db = 0.0F;  // Below zero; zero: the music is left alone.
  float attackSeconds = 0.0F;
  float releaseSeconds = 0.0F;
};

// When a change to one of a song's tracks begins: at once, or at the song's
// next beat or bar.
enum class At : std::uint8_t { Now, Beat, Bar };

// Whether a track is to be heard, and how it gets there.
struct TrackSet {
  bool on = true;
  At at = At::Now;
  float fadeSeconds = 0.05F;
};

// One of the loops a song is made of.
struct SongLayer {
  const Clip* clip = nullptr;
  float gain = 1.0F;
  bool on = true;  // Heard from the start of the song.
};

// How one effect is played.
struct Play {
  float gain = 1.0F;
  float pan = 0.0F;   // -1 left, 1 right.
  float rate = 1.0F;  // Playback speed, and with it pitch.
  float delaySeconds = 0.0F;
  // With every voice taken, a sound takes one of no higher priority.
  int priority = 0;
  // Which kind gives way first, before priority is looked at.
  int rank = 0;
  bool callout = false;  // A spoken line: only so many at once.
  Duck duck{};
};

class ClipMixer {
 public:
  ClipMixer() noexcept { setLimits(kVoices, 1, kPauseFadeSeconds); }
  static constexpr std::size_t kVoices = 24;  // Unless a table says.
  static constexpr std::size_t kMostVoices = 32;
  static constexpr float kPauseFadeSeconds = 0.05F;
  static constexpr std::size_t kLoops = 2;
  // The most loops one song is made of. They take none of the voices.
  static constexpr std::size_t kTracks = 8;
  // A track's fade is never shorter than this.
  static constexpr float kLeastTrackFade = 0.005F;
  // What the limiter holds the output to.
  static constexpr float kCeiling = 0.98F;
  static constexpr float kCrossfadeSeconds = 0.5F;

  // The clips must outlive the mixer, or be let go by stop().
  // False if it was dropped.
  bool play(const Clip& clip, const Play& how) noexcept;
  void play(const Clip& clip, float gain) noexcept { (void)play(clip, Play{.gain = gain}); }
  // Holds `clip` going round in one of the loop slots, to be called again as
  // its gain, pan and speed change. Null: fade it out.
  void setLoop(std::size_t slot, const Clip* clip, float gain = 0.0F, float pan = 0.0F,
               float rate = 1.0F, std::size_t loopStart = 0, std::size_t loopEnd = 0) noexcept;
  // Loops from loopStart to loopEnd (in the mixer's frames; 0: the end).
  // Null: fade to silence. The same clip again changes nothing.
  void setMusic(const Clip* clip, float gain, std::size_t loopStart = 0,
                std::size_t loopEnd = 0) noexcept;
  // Music made of several loops of one length, all read at one place, so
  // that they cannot drift. Otherwise as setMusic, of which it is the
  // general form: a song with the same clips carries on. bpm 0: no beat,
  // and every change is at once. Beats are counted from the first frame.
  void setSong(std::span<const SongLayer> layers, float gain, std::size_t loopStart = 0,
               std::size_t loopEnd = 0, float bpm = 0.0F, int beatsPerBar = 4) noexcept;
  // Fades one track of the song in or out; the others and the place in the
  // song are untouched. May be called every frame with the same values.
  void setTrack(std::size_t track, const TrackSet& set) noexcept;
  void setCrossfade(float seconds) noexcept;
  void setLimits(std::size_t voices, std::size_t callouts, float pauseFadeSeconds) noexcept;
  // Frames of sound made since the mixer began.
  [[nodiscard]] std::uint64_t framesRendered() const noexcept { return frames_; }
  // The music rests where it is, and the effects stop.
  void setPaused(bool paused) noexcept { paused_ = paused; }
  void setVolumes(float effects, float music) noexcept {
    effects_ = effects;
    musicVolume_ = music;
  }
  // Lets every clip go, without a click.
  void stop() noexcept;
  // Adds to what is in out (interleaved stereo) and limits the sum.
  void render(std::span<float> out) noexcept;
  [[nodiscard]] std::size_t activeVoices() const noexcept;
  // Render would still make sound: something plays, and any fade into a pause
  // is not over.
  [[nodiscard]] bool busy() const noexcept;

 private:
  struct Stereo {
    float left = 0.0F;
    float right = 0.0F;
  };
  struct Voice {
    const Clip* clip = nullptr;
    double at = 0.0;
    float rate = 1.0F;
    Stereo gain;
    std::size_t wait = 0;
    int priority = 0;
    int rank = 0;
    bool callout = false;
    Duck duck{};
    Stereo last;
  };
  struct Loop {
    const Clip* clip = nullptr;
    double at = 0.0;
    float rate = 1.0F;
    Stereo gain;
    Stereo target;
    std::size_t start = 0;
    std::size_t end = 0;
    Stereo last;
  };
  struct Layer {
    const Clip* clip = nullptr;
    float gain = 1.0F;
    float level = 1.0F;  // The fade, 0 to 1.
    float step = 0.0F;   // Of the fade, a frame.
    bool on = true;
    bool waiting = false;  // `on` turns over at the next beat or bar.
    At when = At::Now;
  };
  struct Track {
    std::array<Layer, kTracks> layers{};
    std::size_t count = 0;  // Zero: no music.
    double beat = 0.0;      // Frames; zero: none.
    double bar = 0.0;
    std::size_t at = 0;
    std::size_t loopStart = 0;
    std::size_t loopEnd = 0;
    float gain = 0.0F;
    float fade = 0.0F;
    Stereo last;
  };
  // A sound cut off leaves its last value here, which dies away in a few
  // milliseconds, so that nothing ends with a step.
  void release(Stereo& last) noexcept;
  Stereo mix() noexcept;

  std::array<Voice, kMostVoices> voices_{};
  std::size_t voiceLimit_ = kVoices;
  std::size_t calloutLimit_ = 1;
  float pauseStep_ = 0.0F;  // Per frame; set in setLimits.
  std::uint64_t frames_ = 0;
  std::array<Loop, kLoops> loops_{};
  Track current_;
  std::array<Track, 3> leaving_{};
  Stereo residual_;
  float crossfade_ = kCrossfadeSeconds;
  float effects_ = 1.0F;
  float musicVolume_ = 1.0F;
  float pauseGain_ = 1.0F;
  float duck_ = 1.0F;
  float duckRelease_ = 0.0F;  // Per frame.
  float limit_ = 1.0F;
  bool paused_ = false;
};

}  // namespace pinball::pack
