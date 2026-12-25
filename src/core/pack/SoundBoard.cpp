#include "core/pack/SoundBoard.hpp"

#include <algorithm>
#include <array>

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

std::string stemProblem(const TableSpec& spec, const std::map<std::string, Clip>& clips) {
  for (const SoundFile& sound : spec.sounds) {
    const Clip* first = nullptr;
    for (const Stem& stem : sound.stems) {
      const auto it = clips.find(stem.file);
      if (it == clips.end() || it->second.samples.empty()) {
        return "song '" + sound.name + "': no sound in " + stem.file;
      }
      const Clip& clip = it->second;
      if (first == nullptr) {
        first = &clip;
      } else if (clip.sourceRate != first->sourceRate || clip.frames() != first->frames()) {
        return "song '" + sound.name + "': " + stem.file +
               " differs in rate or length from the first stem";
      }
    }
  }
  return {};
}

void SoundBoard::load(const TableSpec& spec, const std::map<std::string, Clip>& clips) noexcept {
  // What the mixer is playing goes on: the clips of a table before this one
  // were let go by unload(), and the loading curtain's sounds are not cut off.
  forget();
  spec_ = &spec;
  clips_ = &clips;
  mixer_.setCrossfade(spec.mix.crossfadeSeconds);
  mixer_.setLimits(static_cast<std::size_t>(spec.mix.maxVoices),
                   static_cast<std::size_t>(spec.mix.maxCallouts), spec.mix.pauseFadeSeconds);
}

void SoundBoard::unload() noexcept {
  mixer_.stop();
  forget();
}

void SoundBoard::forget() noexcept {
  spec_ = nullptr;
  clips_ = nullptr;
  song_ = nullptr;
  tracks_.clear();
  last_.clear();
  spoken_.clear();
  played_.clear();
  waiting_.clear();
}

bool SoundBoard::hasEffects() const noexcept {
  return spec_ != nullptr && std::ranges::any_of(spec_->sounds, [](const SoundFile& s) {
           return !s.music && !s.loop && !s.callout;
         });
}

const SoundFile* SoundBoard::find(std::string_view name, Kind kind) const noexcept {
  if (spec_ == nullptr) {
    return nullptr;
  }
  const auto it = std::ranges::find_if(spec_->sounds, [name, kind](const SoundFile& s) {
    const Kind its = s.loop ? Kind::Loop : s.callout ? Kind::Line : Kind::Effect;
    return !s.music && its == kind && s.name == name;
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

bool SoundBoard::heard(const SoundFile& sound) const noexcept {
  return std::ranges::any_of(played_, [&sound](const std::string* file) {
    return *file == sound.file;
  });
}

void SoundBoard::effect(const SoundFile& sound, float speed, float x, float rate, float gain,
                        float press) {
  if (heard(sound)) {
    return;
  }
  played_.push_back(&sound.file);
  Play how;
  how.gain = sound.gain;
  if (!sound.byPress && speed >= 0.0F && sound.gainByStrength.set) {
    how.gain = sound.gainByStrength.at(speed / spec_->plungerMaxSpeed);
  }
  how.gain *= spec_->mix.sfxGain * gain;
  how.pan = pan(sound, x);
  how.rate = rate * (1.0F + sound.pitchJitter * (chance() * 2.0F - 1.0F));
  how.priority = sound.priority;
  how.rank = spec_->mix.effectRank;
  how.duck = sound.duck;

  // The last band the speed reaches; with no speed, the hardest.
  const std::vector<std::string>* takes = &sound.takes;
  float band = 1.0F;
  if (sound.byPress && !sound.bands.empty()) {
    // The band of the press, never another's takes; loudness and pitch climb
    // through it.
    std::size_t i = 0;
    while (i + 1 < sound.bands.size() && press >= sound.bands[i + 1].atLeast) {
      ++i;
    }
    const SoundBand& b = sound.bands[i];
    // A band ends a hundredth short of the next one's start.
    const float to = i + 1 < sound.bands.size() ? sound.bands[i + 1].atLeast - 0.01F : 1.0F;
    const float part = to > b.atLeast
                           ? std::clamp((press - b.atLeast) / (to - b.atLeast), 0.0F, 1.0F)
                           : 1.0F;
    takes = &b.takes;
    band = b.gain;
    if (b.gainRange.set) {
      how.gain = b.gainRange.at(part) * spec_->mix.sfxGain * gain;
    }
    if (b.pitchRange.set) {
      how.rate *= b.pitchRange.at(part);
    }
  } else if (!sound.bands.empty()) {
    const SoundBand* chosen = &sound.bands.back();
    if (speed >= 0.0F) {
      chosen = &sound.bands.front();
      for (const SoundBand& b : sound.bands) {
        if (speed >= b.atLeast) {
          chosen = &b;
        }
      }
    }
    takes = &chosen->takes;
    band = chosen->gain;
  }
  if (const Clip* const main = take(*takes); main != nullptr) {
    Play first = how;
    first.gain *= band;
    (void)mixer_.play(*main, first);
  }
  for (const SoundLayer& layer : sound.layers) {
    if (const Clip* const extra = take(layer.takes); extra != nullptr) {
      Play second = how;
      second.gain *= layer.gain;
      second.delaySeconds = layer.delaySeconds;
      second.duck = {};
      (void)mixer_.play(*extra, second);
    }
  }
}

void SoundBoard::line(const SoundFile& sound) {
  const auto before = spoken_.find(sound.file);
  if (before != spoken_.end() &&
      mixer_.framesRendered() - before->second <
          static_cast<std::uint64_t>(sound.cooldownSeconds * static_cast<float>(kClipRate))) {
    return;
  }
  const Clip* const main = take(sound.takes);
  if (main == nullptr) {
    return;
  }
  Play how;
  how.gain = sound.gain * spec_->mix.voiceGain;
  how.pan = pan(sound, -1.0F);
  how.priority = sound.priority;
  how.rank = spec_->mix.calloutRank;
  how.callout = true;
  how.duck = sound.duck.db < 0.0F ? sound.duck : spec_->mix.calloutDuck;
  if (mixer_.play(*main, how)) {
    spoken_[sound.file] = mixer_.framesRendered();
  }
}

bool SoundBoard::play(std::string_view name, float speed, float x) {
  played_.clear();
  const SoundFile* const sound = find(name, Kind::Effect);
  if (sound != nullptr) {
    effect(*sound, speed, x);
  }
  return sound != nullptr;
}

bool SoundBoard::speak(std::string_view name) {
  const SoundFile* const sound = find(name, Kind::Line);
  if (sound != nullptr) {
    line(*sound);
  }
  return sound != nullptr;
}

void SoundBoard::step(const PackGame& game, const PackShows* shows) {
  played_.clear();
  replaced_.clear();
  if (spec_ == nullptr) {
    return;
  }
  const std::span<const Moment> moments = game.moments();
  // The full name, or else the short one. Not for the two that warn of what
  // has not happened: a tilt warning is no tilt, and a save that is running
  // out has saved no ball.
  const auto called = [this](std::string_view name, Kind kind) {
    const SoundFile* const full = find(name, kind);
    if (full != nullptr || name.starts_with("tilt:warn") || name == "ball_save:ending") {
      return full;
    }
    return find(name.substr(0, name.find(':')), kind);
  };
  const SoundFile* spoken = nullptr;
  const auto offer = [&spoken](const SoundFile* said) {
    if (said != nullptr && (spoken == nullptr || said->priority > spoken->priority)) {
      spoken = said;
    }
  };
  // Moments whose sound a script has already made under another name.
  std::uint64_t made = 0;
  for (std::size_t k = 0; k < game.sounds().size(); ++k) {
    const std::string_view cue = game.sounds()[k];
    const std::size_t colon = cue.find(':');
    const std::string_view name = colon == std::string_view::npos ? cue : cue.substr(colon + 1);
    offer(find(name, Kind::Line));
    const int tied = game.soundMoment(k);
    // "jackpot" is what a script falls back on: a moment with a sound of its
    // own has it instead.
    if (tied >= 0 && name == "jackpot" &&
        called(moments[static_cast<std::size_t>(tied)].name, Kind::Effect) != nullptr) {
      continue;
    }
    const SoundFile* const sound = find(name, Kind::Effect);
    const PackGame::CueAt at = game.cuesAt()[k];
    if (shows != nullptr && shows->replaces(game, k)) {
      replaced_.push_back({sound, at});
      continue;
    }
    if (sound == nullptr) {
      continue;
    }
    float press = presses_[0].strength;
    if (sound->byPress) {
      const int element = spec_->findElement(game.soundElement(k));
      const bool right =
          element >= 0 && spec_->elements[static_cast<std::size_t>(element)].rightSide;
      press = presses_[right].strength;
      if (presses_[right].pending) {
        waiting_.push_back({sound, right, at.x});
        played_.push_back(&sound->file);  // No moment sounds it meanwhile.
        continue;
      }
    }
    effect(*sound, at.speed, at.x, at.rate, at.gain, press);
    if (tied >= 0 && tied < 64) {
      made |= std::uint64_t{1} << static_cast<unsigned>(tied);
    }
  }
  for (std::size_t i = 0; i < moments.size(); ++i) {
    const std::string_view name = moments[i].name;
    offer(called(name, Kind::Line));
    const SoundFile* sound = find(name, Kind::Effect);
    if (sound == nullptr && !(i < 64 && (made >> i & 1U) != 0)) {
      sound = called(name, Kind::Effect);
    }
    if (sound != nullptr && !(shows != nullptr && shows->voiced(i))) {
      effect(*sound, -1.0F, -1.0F);
    }
  }
  if (spoken != nullptr) {
    line(*spoken);
  }
}

void SoundBoard::playWaiting() {
  if (spec_ == nullptr) {
    return;
  }
  played_.clear();
  std::erase_if(waiting_, [this](const Waiting& w) {
    if (presses_[w.right].pending) {
      return false;
    }
    effect(*w.sound, -1.0F, w.x, 1.0F, 1.0F, presses_[w.right].strength);
    return true;
  });
}

void SoundBoard::showSound(int sound, float x) {
  if (spec_ == nullptr) {
    return;
  }
  const SoundFile& file = spec_->sounds[static_cast<std::size_t>(sound)];
  if (file.callout) {
    line(file);
    return;
  }
  // A file several parts share is listed once for each, and the show names
  // the first: the replaced cue's own entry is the part that was hit. Failing
  // one with the same file, the step's first replaced cue.
  const auto same = std::ranges::find_if(replaced_, [&file](const Replaced& r) {
    return r.sound != nullptr && r.sound->file == file.file;
  });
  const bool matched = same != replaced_.end();
  const PackGame::CueAt at = matched             ? same->at
                             : !replaced_.empty() ? replaced_.front().at
                                                  : PackGame::CueAt{-1.0F, -1.0F};
  effect(matched ? *same->sound : file, at.speed, at.x >= 0.0F ? at.x : x,
         at.rate);
}

void SoundBoard::music(std::string_view name) {
  if (spec_ == nullptr) {
    return;
  }
  const auto file = std::ranges::find_if(
      spec_->sounds, [name](const SoundFile& s) { return s.music && s.name == name; });
  music(file == spec_->sounds.end() ? -1 : static_cast<int>(file - spec_->sounds.begin()));
}

void SoundBoard::music(int sound) {
  const SoundFile* const file =
      spec_ == nullptr || sound < 0 ? nullptr : &spec_->sounds[static_cast<std::size_t>(sound)];
  song_ = file;
  const bool inTracks = file != nullptr && !file->stems.empty();
  const Clip* const found =
      file == nullptr ? nullptr : clip(inTracks ? file->stems.front().file : file->file);
  if (found == nullptr) {
    mixer_.setMusic(nullptr, 0.0F);
    return;
  }
  // Loop points are given in the file's own samples.
  const auto at = [found](std::uint32_t frames) {
    return static_cast<std::size_t>(std::uint64_t{frames} * kClipRate / found->sourceRate);
  };
  const float gain = file->gain * spec_->mix.musicGain;
  if (!inTracks) {
    mixer_.setMusic(found, gain, at(file->loopStart), at(file->loopEnd));
    return;
  }
  std::array<SongLayer, ClipMixer::kTracks> layers{};
  for (std::size_t i = 0; i < file->stems.size(); ++i) {
    const Stem& stem = file->stems[i];
    const std::size_t place = file->firstStem + i;
    layers[i] = {clip(stem.file), stem.gain,
                 place < tracks_.size() ? tracks_[place].on : stem.on};
  }
  mixer_.setSong(std::span(layers).first(file->stems.size()), gain, at(file->loopStart),
                 at(file->loopEnd), file->bpm, file->beatsPerBar);
  // For a song that was already going.
  applyTracks();
}

void SoundBoard::tracks(std::span<const TrackSet> tracks) {
  tracks_.assign(tracks.begin(), tracks.end());
  applyTracks();
}

void SoundBoard::applyTracks() noexcept {
  if (song_ == nullptr) {
    return;
  }
  for (std::size_t i = 0; i < song_->stems.size() && song_->firstStem + i < tracks_.size(); ++i) {
    mixer_.setTrack(i, tracks_[song_->firstStem + i]);
  }
}

void SoundBoard::loop(std::size_t slot, const SoundFile* sound, float part, float x) {
  const Clip* const found =
      sound == nullptr || sound->takes.empty() ? nullptr : clip(sound->takes[0]);
  if (found == nullptr) {
    mixer_.setLoop(slot, nullptr);
    return;
  }
  const float gain = (sound->gainBySpeed.set ? sound->gainBySpeed.at(part) : sound->gain) *
                     spec_->mix.loopGain;
  const float rate = sound->pitchBySpeed.set ? sound->pitchBySpeed.at(part) : 1.0F;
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
  loop(0, rolling.speed < 0.0F ? nullptr : find("ball_rolling", Kind::Loop),
       rolling.speed / spec_->plungerMaxSpeed, rolling.x);
  const SoundFile* rail = nullptr;
  float part = 0.0F;
  if (rolling.rail >= 0) {
    const Element& e = spec_->elements[static_cast<std::size_t>(rolling.rail)];
    rail = find("rail_rolling:" + (rolling.onJoin ? e.join : e.id), Kind::Loop);
    if (rail == nullptr) {
      rail = find("rail_rolling", Kind::Loop);
    }
    part = rolling.railSpeed / e.maxSpeed;
  }
  loop(1, rail, part, rolling.railX);
}

}  // namespace pinball::pack
