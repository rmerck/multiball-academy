#include "core/pack/ClipMixer.hpp"

#include <algorithm>
#include <cmath>
#include <numbers>

namespace pinball::pack {

namespace {

constexpr float kRate = static_cast<float>(kClipRate);
constexpr float kLoopStep = 1.0F / (0.02F * kRate);
constexpr float kDeclick = 0.99F;
constexpr float kLimiterRelease = 1.0F / (0.1F * kRate);

// A four-point curve through the samples, for a sound played off its speed.
float read(const Clip& clip, double at, std::size_t channel) noexcept {
  const auto frames = clip.frames();
  const auto i = static_cast<std::size_t>(at);
  const auto part = static_cast<float>(at - static_cast<double>(i));
  const auto value = [&](std::size_t f) {
    return clip.samples[std::min(f, frames - 1) * clip.channels + channel];
  };
  const float b = value(i);
  if (part <= 0.0F) {
    return b;
  }
  const float a = value(i == 0 ? 0 : i - 1);
  const float c = value(i + 1);
  const float d = value(i + 2);
  return b + 0.5F * part *
                 (c - a +
                  part * (2.0F * a - 5.0F * b + 4.0F * c - d +
                          part * (3.0F * (b - c) + d - a)));
}

// Whether the frame is the one nearest a whole number of periods.
bool onGrid(std::size_t frame, double period) noexcept {
  const double periods = std::round(static_cast<double>(frame) / period);
  return std::llround(periods * period) == static_cast<long long>(frame);
}

}  // namespace

void ClipMixer::release(Stereo& last) noexcept {
  residual_.left += last.left;
  residual_.right += last.right;
  last = {};
}

void ClipMixer::setLimits(std::size_t voices, std::size_t callouts,
                          float pauseFadeSeconds) noexcept {
  voiceLimit_ = std::clamp<std::size_t>(voices, 1, kMostVoices);
  calloutLimit_ = callouts;
  pauseStep_ = 1.0F / std::max(1.0F, pauseFadeSeconds * kRate);
}

bool ClipMixer::play(const Clip& clip, const Play& how) noexcept {
  if (clip.samples.empty()) {
    return false;
  }
  const auto below = [](const Voice& v, int rank, int priority) {
    return v.rank != rank ? v.rank < rank : v.priority < priority;
  };
  // Of the least important, the one nearest its end.
  const auto less = [](const Voice& a, const Voice& b) {
    if (a.rank != b.rank || a.priority != b.priority) {
      return a.rank != b.rank ? a.rank < b.rank : a.priority < b.priority;
    }
    return static_cast<double>(a.clip->frames()) - a.at <
           static_cast<double>(b.clip->frames()) - b.at;
  };
  Voice* chosen = nullptr;
  if (how.callout) {
    // One spoken line gives way only to a more important one.
    std::size_t speaking = 0;
    for (Voice& v : voices_) {
      if (v.clip != nullptr && v.callout) {
        ++speaking;
        if (chosen == nullptr || less(v, *chosen)) {
          chosen = &v;
        }
      }
    }
    if (speaking < calloutLimit_) {
      chosen = nullptr;
    } else if (chosen == nullptr || !below(*chosen, how.rank, how.priority)) {
      return false;
    }
  }
  if (chosen == nullptr && activeVoices() < voiceLimit_) {
    chosen = &*std::ranges::find(voices_, nullptr, &Voice::clip);
  }
  if (chosen == nullptr) {
    for (Voice& v : voices_) {
      if (v.clip != nullptr && (chosen == nullptr || less(v, *chosen))) {
        chosen = &v;
      }
    }
    if (chosen->rank != how.rank ? chosen->rank > how.rank : chosen->priority > how.priority) {
      return false;
    }
  }
  release(chosen->last);
  // Centre is full on both sides; to one side, the other is turned down.
  const float pan = std::clamp(how.pan, -1.0F, 1.0F);
  *chosen = {&clip,
             0.0,
             how.rate,
             {how.gain * std::min(1.0F, 1.0F - pan), how.gain * std::min(1.0F, 1.0F + pan)},
             static_cast<std::size_t>(std::max(0.0F, how.delaySeconds) * kRate),
             how.priority,
             how.rank,
             how.callout,
             how.duck,
             {}};
  return true;
}

void ClipMixer::setLoop(std::size_t slot, const Clip* clip, float gain, float pan, float rate,
                        std::size_t loopStart, std::size_t loopEnd) noexcept {
  Loop& loop = loops_[slot];
  if (clip == nullptr || clip->samples.empty()) {
    loop.target = {};
    return;
  }
  if (loop.clip != clip) {
    release(loop.last);
    const std::size_t size = clip->frames();
    const std::size_t end = loopEnd == 0 || loopEnd > size ? size : loopEnd;
    loop = {clip, 0.0, 1.0F, {}, {}, loopStart < end ? loopStart : 0, end, {}};
  }
  pan = std::clamp(pan, -1.0F, 1.0F);
  loop.target = {gain * std::min(1.0F, 1.0F - pan), gain * std::min(1.0F, 1.0F + pan)};
  loop.rate = rate;
}

void ClipMixer::setCrossfade(float seconds) noexcept { crossfade_ = std::max(0.001F, seconds); }

void ClipMixer::setMusic(const Clip* clip, float gain, std::size_t loopStart,
                         std::size_t loopEnd) noexcept {
  const SongLayer one{clip};
  setSong(std::span(&one, clip == nullptr ? 0U : 1U), gain, loopStart, loopEnd);
}

void ClipMixer::setSong(std::span<const SongLayer> layers, float gain, std::size_t loopStart,
                        std::size_t loopEnd, float bpm, int beatsPerBar) noexcept {
  layers = layers.first(std::min(layers.size(), kTracks));
  if (layers.size() == current_.count &&
      std::ranges::equal(layers, std::span(current_.layers).first(current_.count), {},
                         &SongLayer::clip, &Layer::clip)) {
    return;
  }
  if (current_.count != 0) {
    // A free place to fade out in, or else the quietest one's.
    auto place = std::ranges::find(leaving_, std::size_t{0}, &Track::count);
    if (place == leaving_.end()) {
      place = std::ranges::min_element(leaving_, {}, &Track::fade);
      release(place->last);
    }
    *place = current_;
  }
  current_ = {};
  // The shortest loop sets the length; a table's songs are checked for one
  // length before they get here.
  std::size_t size = 0;
  for (const SongLayer& layer : layers) {
    if (layer.clip != nullptr && !layer.clip->samples.empty()) {
      size = size == 0 ? layer.clip->frames() : std::min(size, layer.clip->frames());
    }
  }
  if (size == 0) {
    return;
  }
  for (std::size_t i = 0; i < layers.size(); ++i) {
    const SongLayer& from = layers[i];
    Layer& to = current_.layers[i];
    to.clip = from.clip != nullptr && !from.clip->samples.empty() ? from.clip : nullptr;
    to.gain = from.gain;
    to.on = from.on;
    to.level = from.on ? 1.0F : 0.0F;
  }
  current_.count = layers.size();
  const std::size_t end = loopEnd == 0 || loopEnd > size ? size : loopEnd;
  current_.loopStart = loopStart < end ? loopStart : 0;
  current_.loopEnd = end;
  current_.gain = gain;
  if (bpm > 0.0F) {
    current_.beat = static_cast<double>(kClipRate) * 60.0 / static_cast<double>(bpm);
    current_.bar = current_.beat * std::max(1, beatsPerBar);
  }
}

void ClipMixer::setTrack(std::size_t track, const TrackSet& set) noexcept {
  if (track >= current_.count) {
    return;
  }
  Layer& layer = current_.layers[track];
  layer.step = 1.0F / (std::max(kLeastTrackFade, set.fadeSeconds) * kRate);
  layer.waiting = false;
  if (set.on == layer.on) {
    return;
  }
  const double period = set.at == At::Bar    ? current_.bar
                        : set.at == At::Beat ? current_.beat
                                             : 0.0;
  if (period > 0.0) {
    layer.waiting = true;
    layer.when = set.at;
  } else {
    layer.on = set.on;
  }
}

void ClipMixer::stop() noexcept {
  for (Voice& voice : voices_) {
    release(voice.last);
    voice = {};
  }
  for (Loop& loop : loops_) {
    release(loop.last);
    loop = {};
  }
  release(current_.last);
  current_ = {};
  for (Track& track : leaving_) {
    release(track.last);
    track = {};
  }
  duck_ = 1.0F;
}

// One frame of everything, before the pause and the limiter.
ClipMixer::Stereo ClipMixer::mix() noexcept {
  Stereo out;
  float duckTo = 1.0F;
  float attack = 0.0F;
  for (Voice& voice : voices_) {
    if (voice.clip == nullptr) {
      continue;
    }
    if (voice.wait > 0) {
      --voice.wait;
      continue;
    }
    const Clip& clip = *voice.clip;
    const float left = read(clip, voice.at, 0);
    const float right = clip.channels > 1 ? read(clip, voice.at, 1) : left;
    voice.last = {left * voice.gain.left * effects_, right * voice.gain.right * effects_};
    out.left += voice.last.left;
    out.right += voice.last.right;
    if (voice.duck.db < 0.0F && effects_ > 0.0F) {
      const float to = std::pow(10.0F, voice.duck.db / 20.0F);
      if (to < duckTo) {
        duckTo = to;
        attack = (1.0F - to) / std::max(1.0F, voice.duck.attackSeconds * kRate);
        duckRelease_ = (1.0F - to) / std::max(1.0F, voice.duck.releaseSeconds * kRate);
      }
    }
    voice.at += static_cast<double>(voice.rate);
    if (voice.at >= static_cast<double>(clip.frames())) {
      voice = {};
    }
  }
  duck_ = duckTo < duck_ ? std::max(duckTo, duck_ - attack)
                         : std::min(duckTo, duck_ + duckRelease_);

  for (Loop& loop : loops_) {
    if (loop.clip == nullptr) {
      continue;
    }
    const auto toward = [](float from, float to) {
      return std::clamp(to, from - kLoopStep, from + kLoopStep);
    };
    loop.gain = {toward(loop.gain.left, loop.target.left),
                 toward(loop.gain.right, loop.target.right)};
    const Clip& clip = *loop.clip;
    const float left = read(clip, loop.at, 0);
    const float right = clip.channels > 1 ? read(clip, loop.at, 1) : left;
    loop.last = {left * loop.gain.left * effects_, right * loop.gain.right * effects_};
    out.left += loop.last.left;
    out.right += loop.last.right;
    loop.at += static_cast<double>(loop.rate);
    if (loop.at >= static_cast<double>(loop.end)) {
      loop.at -= static_cast<double>(loop.end - loop.start);
    }
    if (loop.target.left == 0.0F && loop.target.right == 0.0F && loop.gain.left == 0.0F &&
        loop.gain.right == 0.0F) {
      loop = {};
    }
  }

  // Equal power across a change of music, so that it does not sag between.
  const auto play = [this, &out](Track& track) {
    const float shape =
        track.fade >= 1.0F ? 1.0F : std::sin(track.fade * std::numbers::pi_v<float> / 2.0F);
    const float level = track.gain * shape * musicVolume_ * duck_;
    Stereo sum;
    for (std::size_t i = 0; i < track.count; ++i) {
      Layer& layer = track.layers[i];
      if (layer.waiting &&
          onGrid(track.at, layer.when == At::Bar ? track.bar : track.beat)) {
        layer.on = !layer.on;
        layer.waiting = false;
      }
      if (layer.clip != nullptr && layer.level > 0.0F) {
        const Clip& clip = *layer.clip;
        const float left = clip.samples[track.at * clip.channels];
        const float right = clip.channels > 1 ? clip.samples[track.at * clip.channels + 1] : left;
        sum.left += left * layer.gain * layer.level;
        sum.right += right * layer.gain * layer.level;
      }
      layer.level = std::clamp(layer.level + (layer.on ? layer.step : -layer.step), 0.0F, 1.0F);
    }
    track.last = {sum.left * level, sum.right * level};
    out.left += track.last.left;
    out.right += track.last.right;
    if (++track.at >= track.loopEnd) {
      track.at = track.loopStart;
    }
  };
  const float step = 1.0F / (crossfade_ * kRate);
  if (current_.count != 0) {
    current_.fade = std::min(1.0F, current_.fade + step);
    play(current_);
  }
  for (Track& track : leaving_) {
    if (track.count == 0) {
      continue;
    }
    track.fade -= step;
    if (track.fade <= 0.0F) {
      track = {};
    } else {
      play(track);
    }
  }

  out.left += residual_.left;
  out.right += residual_.right;
  residual_ = {residual_.left * kDeclick, residual_.right * kDeclick};
  return out;
}

void ClipMixer::render(std::span<float> out) noexcept {
  for (std::size_t i = 0; i + 1 < out.size(); i += 2) {
    pauseGain_ =
        std::clamp(pauseGain_ + (paused_ ? -pauseStep_ : pauseStep_), 0.0F, 1.0F);
    const Stereo mine = pauseGain_ > 0.0F ? mix() : Stereo{};
    const float left = out[i] + mine.left * pauseGain_;
    const float right = out[i + 1] + mine.right * pauseGain_;
    // A peak limiter: down at once, back over a tenth of a second.
    const float peak = std::max(std::abs(left), std::abs(right));
    limit_ += (1.0F - limit_) * kLimiterRelease;
    if (peak * limit_ > kCeiling) {
      limit_ = kCeiling / peak;
    }
    ++frames_;
    out[i] = std::clamp(left * limit_, -1.0F, 1.0F);
    out[i + 1] = std::clamp(right * limit_, -1.0F, 1.0F);
  }
}

std::size_t ClipMixer::activeVoices() const noexcept {
  return static_cast<std::size_t>(
      std::ranges::count_if(voices_, [](const Voice& v) { return v.clip != nullptr; }));
}

bool ClipMixer::busy() const noexcept {
  if (paused_ && pauseGain_ <= 0.0F) {
    return false;
  }
  const auto going = [](const Track& t) { return t.count != 0; };
  return activeVoices() > 0 ||
         std::ranges::any_of(loops_, [](const Loop& l) { return l.clip != nullptr; }) ||
         going(current_) || std::ranges::any_of(leaving_, going);
}

}  // namespace pinball::pack
