#include "core/pack/RoomLight.hpp"

#include <cmath>
#include <cstddef>

namespace pinball::pack {

namespace {

// A colour's value as the screen has it, 0 to 1, to the light it gives.
float linear(float value) noexcept {
  static const std::array<float, 256> table = [] {
    std::array<float, 256> out{};
    for (std::size_t i = 0; i < out.size(); ++i) {
      const float v = static_cast<float>(i) / 255.0F;
      out[i] = v <= 0.04045F ? v / 12.92F : std::pow((v + 0.055F) / 1.055F, 2.4F);
    }
    return out;
  }();
  return table[static_cast<std::size_t>(std::clamp(value, 0.0F, 1.0F) * 255.0F + 0.5F)];
}

}  // namespace

Shine shineOf(const Spot& spot, const RoomLight& light) noexcept {
  const float dim = dimmed(light.level);
  const float blend = light.level * spot.falls;
  std::array<float, 3> now{};
  for (std::size_t c = 0; c < now.size(); ++c) {
    now[c] = dim * (spot.dark[c] + (spot.lit[c] - spot.dark[c]) * blend);
  }
  if (light.share > 0.0F) {
    const float strength = tintStrength(light.level, light.share) * spot.falls *
                           takesTint(0.299F * now[0] + 0.587F * now[1] + 0.114F * now[2]) / 255.0F;
    now[0] += strength * static_cast<float>(light.tint.red);
    now[1] += strength * static_cast<float>(light.tint.green);
    now[2] += strength * static_cast<float>(light.tint.blue);
  }
  const float r = linear(now[0]);
  const float g = linear(now[1]);
  const float b = linear(now[2]);
  return {.light = 0.2126F * r + 0.7152F * g + 0.0722F * b,
          .red = r >= 0.8F * (r + g + b) ? std::max(0.0F, r - g - b) : 0.0F};
}

}  // namespace pinball::pack
