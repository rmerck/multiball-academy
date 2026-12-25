#include "core/Press.hpp"

#include <algorithm>
#include <cmath>

namespace pinball::press {

float joltStrength(float peakG) noexcept {
  const float share = std::clamp((peakG - kMinJoltG) / (kMaxJoltG - kMinJoltG), 0.0F, 1.0F);
  return std::pow(share, kJoltExponent);
}

void PressSense::add(const MotionSample& sample) noexcept {
  samples_[next_] = sample;
  next_ = (next_ + 1) % kSamples;
  count_ = std::min(count_ + 1, kSamples);
}

void PressSense::touch(bool right, std::uint64_t ns) noexcept {
  Side& side = sides_[right];
  side.downNs = ns;
  side.pending = sensor_;
  side.strength = sensor_ ? kStartStrength : kFlatStrength;
}

void PressSense::key(bool right) noexcept { sides_[right] = {}; }

void PressSense::release() noexcept { sides_ = {}; }

// Held in the hands: tilted, or trembling as a hand does just before the
// touch, or jolted firmly by a recent one.
bool PressSense::handheld(std::uint64_t downNs) const noexcept {
  float squares = 0.0F;
  std::size_t before = 0;
  const MotionSample* last = nullptr;
  for (std::size_t i = 0; i < count_; ++i) {
    const MotionSample& s = samples_[i];
    if (s.ns + kBeforeTouchNs > downNs) {
      continue;
    }
    squares += s.gyro * s.gyro;
    ++before;
    if (last == nullptr || s.ns > last->ns) {
      last = &s;
    }
  }
  if (last != nullptr && (last->tiltDeg >= kHandheldTiltDeg ||
                          std::sqrt(squares / static_cast<float>(before)) >= kHandheldGyroRms)) {
    return true;
  }
  return std::ranges::max(jolts_) >= kHandheldJoltG;
}

void PressSense::settle(std::uint64_t nowNs) noexcept {
  for (Side& side : sides_) {
    if (!side.pending) {
      continue;
    }
    const std::uint64_t down = side.downNs;
    float peak = 0.0F;
    std::uint64_t peakNs = 0;
    std::uint64_t latestNs = 0;
    float latest = 0.0F;
    for (std::size_t i = 0; i < count_; ++i) {
      const MotionSample& s = samples_[i];
      if (s.ns + kBeforeTouchNs < down || s.ns > down + kSettleNs) {
        continue;
      }
      if (s.joltG > peak) {
        peak = s.joltG;
        peakNs = s.ns;
      }
      if (s.ns >= latestNs) {
        latestNs = s.ns;
        latest = s.joltG;
      }
    }
    const bool turned = latestNs >= down + kEarliestNs && latestNs > peakNs && latest < peak;
    if (!turned && nowNs < down + kSettleNs) {
      continue;
    }
    side.pending = false;
    if (latestNs == 0) {
      side.strength = kFlatStrength;  // The sensor gave nothing for this tap.
      continue;
    }
    jolts_[nextJolt_] = peak;
    nextJolt_ = (nextJolt_ + 1) % jolts_.size();
    side.strength = handheld(down) ? joltStrength(peak) : kFlatStrength;
  }
}

}  // namespace pinball::press
