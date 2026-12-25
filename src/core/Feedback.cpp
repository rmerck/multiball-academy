#include "core/Feedback.hpp"

#include <algorithm>
#include <cstddef>
#include <utility>

namespace pinball {

namespace {

constexpr std::uint64_t kIntervals[4] = {HapticGate::kFlipperMs, HapticGate::kHitMs,
                                         HapticGate::kDrainMs, HapticGate::kJackpotMs};

constexpr bool has(SoundSet sounds, Sound sound) noexcept {
  return (sounds & soundBit(sound)) != 0;
}

}  // namespace

std::span<const HapticPulse> hapticPattern(Haptic kind) noexcept {
  static constexpr HapticPulse kFlipper[] = {{0.0F, 0.6F, 0.5F, 0.0F}};
  static constexpr HapticPulse kHit[] = {{0.0F, 0.8F, 0.7F, 0.0F}};
  static constexpr HapticPulse kDrain[] = {{0.0F, 1.0F, 0.4F, 0.0F},
                                           {0.0F, 0.9F, 0.2F, 0.25F}};
  static constexpr HapticPulse kJackpot[] = {{0.0F, 0.7F, 0.8F, 0.0F},
                                             {0.1F, 0.85F, 0.8F, 0.0F},
                                             {0.2F, 1.0F, 0.9F, 0.0F},
                                             {0.2F, 0.6F, 0.3F, 0.3F}};
  switch (kind) {
    case Haptic::Flipper:
      return kFlipper;
    case Haptic::Hit:
      return kHit;
    case Haptic::Drain:
      return kDrain;
    case Haptic::Jackpot:
      return kJackpot;
  }
  return {};
}

HapticPulse flipPulse(float strength) noexcept {
  struct Tier {
    float from, to, intensity0, intensity1, sharpness0, sharpness1, seconds0, seconds1;
  };
  static constexpr Tier kTiers[] = {
      {0.0F, 0.34F, 0.16F, 0.34F, 0.42F, 0.58F, 0.014F, 0.020F},
      {0.35F, 0.74F, 0.40F, 0.70F, 0.68F, 0.84F, 0.022F, 0.030F},
      {0.75F, 1.0F, 0.78F, 1.0F, 0.88F, 0.98F, 0.034F, 0.048F},
  };
  const float s = std::clamp(strength, 0.0F, 1.0F);
  const Tier& t = kTiers[s >= kTiers[2].from ? 2 : s >= kTiers[1].from ? 1 : 0];
  const float part = std::clamp((s - t.from) / (t.to - t.from), 0.0F, 1.0F);
  const auto mix = [part](float a, float b) { return a + (b - a) * part; };
  return {0.0F, mix(t.intensity0, t.intensity1), mix(t.sharpness0, t.sharpness1),
          mix(t.seconds0, t.seconds1)};
}

HapticPulse ballHitPulse(float speed) noexcept {
  const float share = std::clamp(speed / 2400.0F, 0.0F, 1.0F);
  return {0.0F, 0.20F + 0.68F * share, 0.9F, 0.018F};
}

void HapticTest::start(std::uint64_t nowMs) noexcept {
  startMs_ = nowMs;
  next_ = 0;
}

std::optional<Haptic> HapticTest::take(std::uint64_t nowMs) noexcept {
  if (!running() || nowMs < startMs_ + next_ * kGapMs) {
    return std::nullopt;
  }
  return kOrder[next_++];
}

std::optional<Haptic> hapticFor(SoundSet sounds) noexcept {
  if (has(sounds, Sound::Jackpot) || has(sounds, Sound::SuperJackpot) ||
      has(sounds, Sound::MultiballStart)) {
    return Haptic::Jackpot;
  }
  if (has(sounds, Sound::Drain)) {
    return Haptic::Drain;
  }
  if (has(sounds, Sound::Bumper) || has(sounds, Sound::Slingshot)) {
    return Haptic::Hit;
  }
  if (has(sounds, Sound::Flipper)) {
    return Haptic::Flipper;
  }
  return std::nullopt;
}

bool HapticGate::due(Haptic kind, std::uint64_t nowMs) const noexcept {
  const auto index = static_cast<std::size_t>(std::to_underlying(kind));
  if (playedAny_ && nowMs - lastAny_ < kAnyMs) {
    return false;
  }
  if (played_[index] && nowMs - last_[index] < kIntervals[index]) {
    return false;
  }
  if (kind == Haptic::Hit && burstHits_ >= kBurstHits && nowMs - burstStart_ < kBurstWindowMs) {
    return false;
  }
  return true;
}

std::optional<Haptic> HapticGate::take(SoundSet sounds, std::uint64_t nowMs) noexcept {
  // A clock that went back is held where it was.
  if (playedAny_ && nowMs < lastAny_) {
    nowMs = lastAny_;
  }
  // Heaviest first: the first that is called for and due is played.
  for (const Haptic kind : {Haptic::Jackpot, Haptic::Drain, Haptic::Hit, Haptic::Flipper}) {
    const std::optional<Haptic> wanted = hapticFor(sounds & [kind] {
      switch (kind) {
        case Haptic::Jackpot:
          return soundBit(Sound::Jackpot) | soundBit(Sound::SuperJackpot) |
                 soundBit(Sound::MultiballStart);
        case Haptic::Drain:
          return soundBit(Sound::Drain);
        case Haptic::Hit:
          return soundBit(Sound::Bumper) | soundBit(Sound::Slingshot);
        case Haptic::Flipper:
          return soundBit(Sound::Flipper);
      }
      return SoundSet{0};
    }());
    if (!wanted || !due(kind, nowMs)) {
      continue;
    }
    const auto index = static_cast<std::size_t>(std::to_underlying(kind));
    last_[index] = nowMs;
    played_[index] = true;
    lastAny_ = nowMs;
    playedAny_ = true;
    if (kind == Haptic::Hit) {
      if (burstHits_ == 0 || nowMs - burstStart_ >= kBurstWindowMs) {
        burstStart_ = nowMs;
        burstHits_ = 0;
      }
      ++burstHits_;
    }
    return kind;
  }
  return std::nullopt;
}

}  // namespace pinball
