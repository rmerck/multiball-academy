#include "core/pack/SoundBoard.hpp"

#include <algorithm>

namespace pinball::pack {

namespace {

// Where an element stands across the table.
float across(const Element& e) noexcept {
  if (e.points.empty()) {
    return e.center.x;
  }
  float sum = 0.0F;
  for (const Vec2 p : e.points) {
    sum += p.x;
  }
  return sum / static_cast<float>(e.points.size());
}

}  // namespace

void SoundBoard::load(const TableSpec& spec, const std::map<std::string, Clip>& clips) noexcept {
  unload();
  spec_ = &spec;
  clips_ = &clips;
  mixer_.setCrossfade(spec.musicCrossfade);
}

void SoundBoard::unload() noexcept {
  mixer_.stop();
  spec_ = nullptr;
  clips_ = nullptr;
  last_.clear();
}

bool SoundBoard::hasEffects() const noexcept {
  return spec_ != nullptr &&
         std::ranges::any_of(spec_->sounds, [](const SoundFile& s) { return !s.music; });
}

const SoundFile* SoundBoard::find(std::string_view name, bool loop) const noexcept {
  if (spec_ == nullptr) {
    return nullptr;
  }
  const auto it = std::ranges::find_if(spec_->sounds, [name, loop](const SoundFile& s) {
    return !s.music && s.loop == loop && s.name == name;
  });
  return it == spec_->sounds.end() ? nullptr : &*it;
}

const Clip* SoundBoard::clip(const std::string& file) const noexcept {
  const auto it = clips_->find(file);
  return it == clips_->end() ? nullptr : &it->second;
}

float SoundBoard::chance() noexcept {
  seed_ ^= seed_ << 13U;
  seed_ ^= seed_ >> 17U;
  seed_ ^= seed_ << 5U;
  return static_cast<float>(seed_ >> 8U) / 16777216.0F;
}

const Clip* SoundBoard::take(const std::vector<std::string>& takes) {
  if (takes.empty()) {
    return nullptr;
  }
  std::size_t index = 0;
  if (takes.size() > 1) {
    const auto found = last_.find(takes.front());
    const bool before = found != last_.end() && found->second < takes.size();
    const std::size_t choices = takes.size() - (before ? 1 : 0);
    index = std::min(choices - 1,
                     static_cast<std::size_t>(chance() * static_cast<float>(choices)));
    if (before && index >= found->second) {
      ++index;
    }
    last_[takes.front()] = index;
  }
  return clip(takes[index]);
}

float SoundBoard::pan(const SoundFile& sound, float x) const noexcept {
  if (!sound.panByElement) {
    return sound.pan;
  }
  if (x < 0.0F) {
    // A sound the rules asked for, named for a part of the table.
    const std::string_view name = sound.name;
    const int found = spec_->findElement(name.substr(0, name.find(':')));
    if (found < 0) {
      return 0.0F;
    }
    x = across(spec_->elements[static_cast<std::size_t>(found)]);
  }
  return std::clamp(x / spec_->width * 2.0F - 1.0F, -1.0F, 1.0F);
}

bool SoundBoard::play(std::string_view name, float speed, float x) {
  const SoundFile* const sound = find(name, false);
  if (sound == nullptr) {
    return false;
  }
  Play how;
  how.gain = sound->gain;
  if (speed >= 0.0F && sound->gainByStrength.set()) {
    how.gain *= sound->gainByStrength.at(speed);
  }
  how.pan = pan(*sound, x);
  how.rate = 1.0F + sound->pitchJitter * (chance() * 2.0F - 1.0F);
  how.priority = sound->priority;
  how.duck = sound->duck;

  // The first band reaching the speed; with no speed, or none reaching it,
  // the last.
  const std::vector<std::string>* takes = &sound->takes;
  float band = 1.0F;
  if (!sound->bands.empty()) {
    const SoundBand* chosen = &sound->bands.back();
    for (const SoundBand& b : sound->bands) {
      if (speed >= 0.0F && b.upTo > 0.0F && speed <= b.upTo) {
        chosen = &b;
        break;
      }
    }
    takes = &chosen->takes;
    band = chosen->gain;
  }
  if (const Clip* const main = take(*takes); main != nullptr) {
    Play first = how;
    first.gain *= band;
    mixer_.play(*main, first);
  }
  for (const SoundLayer& layer : sound->layers) {
    if (const Clip* const extra = take(layer.takes); extra != nullptr) {
      Play second = how;
      second.gain *= layer.gain;
      second.delaySeconds = layer.delaySeconds;
      second.duck = {};
      mixer_.play(*extra, second);
    }
  }
  return true;
}

void SoundBoard::music(std::string_view name) {
  if (spec_ == nullptr) {
    return;
  }
  const auto file = std::ranges::find_if(
      spec_->sounds, [name](const SoundFile& s) { return s.music && s.name == name; });
  const Clip* const found = file == spec_->sounds.end() ? nullptr : clip(file->file);
  if (found == nullptr) {
    mixer_.setMusic(nullptr, 0.0F);
    return;
  }
  // Loop points are given in the file's own samples.
  const auto at = [found](std::uint32_t frames) {
    return static_cast<std::size_t>(std::uint64_t{frames} * kClipRate / found->sourceRate);
  };
  mixer_.setMusic(found, file->gain, at(file->loopStart), at(file->loopEnd));
}

void SoundBoard::loop(std::size_t slot, const SoundFile* sound, float speed, float x) {
  const Clip* const found =
      sound == nullptr || speed < 0.0F || sound->takes.empty() ? nullptr : clip(sound->takes[0]);
  if (found == nullptr) {
    mixer_.setLoop(slot, nullptr);
    return;
  }
  const float gain =
      sound->gain * (sound->gainBySpeed.set() ? sound->gainBySpeed.at(speed) : 1.0F);
  const float rate = sound->pitchBySpeed.set() ? sound->pitchBySpeed.at(speed) : 1.0F;
  const auto at = [found](std::uint32_t frames) {
    return static_cast<std::size_t>(std::uint64_t{frames} * kClipRate / found->sourceRate);
  };
  mixer_.setLoop(slot, found, gain, pan(*sound, x), rate, at(sound->loopStart),
                 at(sound->loopEnd));
}

void SoundBoard::roll(const Rolling& rolling) {
  if (spec_ == nullptr) {
    return;
  }
  loop(0, find("ball_rolling", true), rolling.speed, rolling.x);
  const SoundFile* rail = nullptr;
  if (rolling.rail >= 0) {
    rail = find("rail_rolling:" + spec_->elements[static_cast<std::size_t>(rolling.rail)].id, true);
    if (rail == nullptr) {
      rail = find("rail_rolling", true);
    }
  }
  loop(1, rail, rolling.railSpeed, rolling.railX);
}

}  // namespace pinball::pack
