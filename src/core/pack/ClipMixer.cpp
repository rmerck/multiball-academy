#include "core/pack/ClipMixer.hpp"

#include <algorithm>

namespace pinball::pack {

void ClipMixer::play(const Clip& clip, float gain) noexcept {
  if (clip.samples.empty()) {
    return;
  }
  // A free voice, or else the one nearest its end.
  auto chosen = std::ranges::find(voices_, nullptr, &Voice::clip);
  if (chosen == voices_.end()) {
    chosen = std::ranges::min_element(voices_, {},
                                      [](const Voice& v) { return v.clip->samples.size() - v.at; });
  }
  *chosen = {&clip, 0, gain};
}

void ClipMixer::setMusic(const Clip* clip, float gain, std::size_t loopStart,
                         std::size_t loopEnd) noexcept {
  if (clip == current_.clip) {
    return;
  }
  leaving_ = current_;
  current_ = {};
  if (clip == nullptr || clip->samples.empty()) {
    return;
  }
  const std::size_t size = clip->samples.size();
  const std::size_t end = loopEnd == 0 || loopEnd > size ? size : loopEnd;
  current_ = {clip, 0, loopStart < end ? loopStart : 0, end, gain, 0.0F};
}

float ClipMixer::next(Track& track) noexcept {
  const float value = track.clip->samples[track.at] * track.gain * track.fade;
  if (++track.at >= track.loopEnd) {
    track.at = track.loopStart;
  }
  return value;
}

void ClipMixer::render(std::span<float> out) noexcept {
  for (float& sample : out) {
    pauseGain_ = std::clamp(pauseGain_ + (paused_ ? -kFadeStep : kFadeStep) * 10.0F, 0.0F, 1.0F);
    float mix = 0.0F;
    if (pauseGain_ > 0.0F) {
      float music = 0.0F;
      if (current_.clip != nullptr) {
        current_.fade = std::min(1.0F, current_.fade + kFadeStep);
        music += next(current_);
      }
      if (leaving_.clip != nullptr) {
        leaving_.fade -= kFadeStep;
        if (leaving_.fade <= 0.0F) {
          leaving_ = {};
        } else {
          music += next(leaving_);
        }
      }
      mix = music * musicVolume_;
      for (Voice& voice : voices_) {
        if (voice.clip == nullptr) {
          continue;
        }
        mix += voice.clip->samples[voice.at] * voice.gain * effects_;
        if (++voice.at >= voice.clip->samples.size()) {
          voice = {};
        }
      }
    }
    sample = std::clamp(mix * pauseGain_, -1.0F, 1.0F);
  }
}

std::size_t ClipMixer::activeVoices() const noexcept {
  return static_cast<std::size_t>(
      std::ranges::count_if(voices_, [](const Voice& v) { return v.clip != nullptr; }));
}

}  // namespace pinball::pack
