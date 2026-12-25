#pragma once

#include <algorithm>
#include <cmath>
#include <numbers>

// ui.json motion.easingCurves, and the little the menus' motions share.
namespace pinball::ease {

inline float outCubic(float t) { return 1.0F - (1.0F - t) * (1.0F - t) * (1.0F - t); }
inline float inCubic(float t) { return t * t * t; }
inline float outQuart(float t) { return 1.0F - std::pow(1.0F - t, 4.0F); }
inline float outExpo(float t) { return t >= 1.0F ? 1.0F : 1.0F - std::pow(2.0F, -10.0F * t); }
inline float inOutSine(float t) { return 0.5F - 0.5F * std::cos(t * std::numbers::pi_v<float>); }
inline float outBack(float t, float overshoot = 1.70158F) {
  const float u = t - 1.0F;
  return 1.0F + (overshoot + 1.0F) * u * u * u + overshoot * u * u;
}
// How far through, 0 to 1.
inline float share(double since, double from, double length) {
  return static_cast<float>(std::clamp((since - from) / length, 0.0, 1.0));
}
// The design's [a, b, c]: from a to b by half way, then to c.
inline float peak(float u, float a, float b, float c) {
  return u < 0.5F ? std::lerp(a, b, 2.0F * u) : std::lerp(b, c, 2.0F * u - 1.0F);
}

}  // namespace pinball::ease
