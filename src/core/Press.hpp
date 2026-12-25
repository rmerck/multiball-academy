#pragma once

#include <array>
#include <cstddef>
#include <cstdint>

// How hard a flipper press is (InputState::leftStrength, rightStrength), from
// what pressed it: a key or button, or a finger whose tap jolted the device.
// No SDL and no system calls. Times are nanoseconds on one clock.
namespace pinball::press {

// THE SWITCH for the motion sensor. false: a touch presses at kFlatStrength,
// whatever the sensor says, and the sensor is never started. A short press
// still cuts the flipper's drive: that is the release itself.
inline constexpr bool kTouchStrengthFromMotion = true;

inline constexpr float kKeyStrength = 0.88F;   // Keys and digital buttons.
inline constexpr float kStartStrength = 0.68F;  // A touch not yet measured.
inline constexpr float kFlatStrength = 0.72F;   // Flat, still, or no sensor.

inline constexpr std::uint64_t kBeforeTouchNs = 4'000'000;
inline constexpr std::uint64_t kEarliestNs = 10'000'000;  // Turnaround counts.
inline constexpr std::uint64_t kSettleNs = 14'000'000;

inline constexpr float kMinJoltG = 0.035F;
inline constexpr float kMaxJoltG = 0.44F;
inline constexpr float kJoltExponent = 0.78F;

inline constexpr float kHandheldTiltDeg = 10.0F;
inline constexpr float kHandheldGyroRms = 0.03F;  // Radians a second.
inline constexpr float kHandheldJoltG = 0.11F;    // Of the last five touches.

// The strength of a tap that jolted the device this hard.
[[nodiscard]] float joltStrength(float peakG) noexcept;

// One reading of the motion sensor.
struct MotionSample {
  std::uint64_t ns = 0;
  float joltG = 0.0F;    // The length of the acceleration less gravity.
  float gyro = 0.0F;     // The length of the rotation rate, radians a second.
  float tiltDeg = 0.0F;  // Of the screen from lying flat.
};

class PressSense {
 public:
  // Without a sensor every touch is kFlatStrength at once.
  void setSensor(bool present) noexcept { sensor_ = present && kTouchStrengthFromMotion; }
  void add(const MotionSample& sample) noexcept;
  // A finger went down on a flipper (right: which one).
  void touch(bool right, std::uint64_t ns) noexcept;
  void key(bool right) noexcept;
  // Settles the touches whose window has closed, or whose jolt has turned.
  void settle(std::uint64_t nowNs) noexcept;
  [[nodiscard]] float strength(bool right) const noexcept { return sides_[right].strength; }
  // Still waiting for the jolt: not yet the time for its sound or vibration.
  [[nodiscard]] bool pending(bool right) const noexcept { return sides_[right].pending; }
  // Forgets the presses, not what is known of how the device is held.
  void release() noexcept;

 private:
  struct Side {
    float strength = kKeyStrength;
    bool pending = false;
    std::uint64_t downNs = 0;
  };
  // Half a second of readings at 100 a second.
  static constexpr std::size_t kSamples = 50;
  [[nodiscard]] bool handheld(std::uint64_t downNs) const noexcept;

  std::array<Side, 2> sides_{};
  std::array<MotionSample, kSamples> samples_{};
  std::size_t next_ = 0;
  std::size_t count_ = 0;
  std::array<float, 5> jolts_{};  // The peaks of the last five touches.
  std::size_t nextJolt_ = 0;
  bool sensor_ = false;
};

}  // namespace pinball::press
