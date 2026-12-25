#include "core/pack/BoardScene.hpp"

#include <algorithm>
#include <cmath>

namespace pinball::pack {

namespace {

float at(const std::vector<Key>& keys, float t, Ease ease, float otherwise) noexcept {
  if (keys.empty()) {
    return otherwise;
  }
  if (t <= keys.front().t) {
    return keys.front().v;
  }
  for (std::size_t i = 1; i < keys.size(); ++i) {
    if (t <= keys[i].t) {
      const float span = keys[i].t - keys[i - 1].t;
      const float u = span > 0.0F ? (t - keys[i - 1].t) / span : 1.0F;
      return keys[i - 1].v + (keys[i].v - keys[i - 1].v) * eased(ease, u);
    }
  }
  return keys.back().v;
}

}  // namespace

std::size_t placeScene(const BoardScene& scene, float age, float left, bool reduceMotion,
                       std::span<ScenePart> out) noexcept {
  float t = scene.loop && scene.cycle > 0.0F ? std::fmod(std::max(0.0F, age), scene.cycle)
                                             : std::clamp(age, 0.0F, scene.cycle);
  float shown = scene.alpha;
  if (reduceMotion) {
    t = scene.stillAt;
    shown *= scene.stillAlpha;
    if (scene.fadeIn > 0.0F) {
      shown *= std::clamp(age / scene.fadeIn, 0.0F, 1.0F);
    }
    if (scene.fadeOut > 0.0F) {
      shown *= std::clamp(left / scene.fadeOut, 0.0F, 1.0F);
    }
  }
  std::size_t count = 0;
  for (const SceneSprite& s : scene.sprites) {
    if (count >= out.size() || s.frames.empty()) {
      break;
    }
    const float alpha = std::clamp(at(s.alpha, t, s.ease, 0.85F), 0.0F, 1.0F) * shown;
    const float height = at(s.scale, t, s.ease, 0.6F);
    if (alpha <= 0.01F || height <= 0.01F) {
      continue;
    }
    const std::size_t frame =
        s.rate > 0.0F ? static_cast<std::size_t>(t * s.rate) % s.frames.size() : 0;
    out[count++] = {&s,
                    s.frames[frame],
                    at(s.x, t, s.ease, 0.5F),
                    at(s.y, t, s.ease, 0.5F),
                    height,
                    at(s.rotate, t, s.ease, 0.0F),
                    alpha};
  }
  return count;
}

std::array<Jewel, kJewels> jewelsAt(JewelPattern pattern, double t, std::size_t lit,
                                    bool reduceMotion, const Policy::JewelRates& rates) noexcept {
  std::array<Jewel, kJewels> out{};
  t = std::max(0.0, t);
  const auto colour = [](std::size_t i) { return static_cast<std::uint8_t>(i % 5 + 1); };
  const auto whole = [t](double hz) { return static_cast<std::size_t>(t * hz); };
  const auto wave = [t](double hz) {
    return static_cast<float>(0.5 - 0.5 * std::cos(6.283185307179586 * hz * t));
  };
  static_assert(kJewels == 6);
  for (std::size_t i = 0; i < kJewels; ++i) {
    // How many rings out from the middle pair.
    const std::size_t dist = i < 3 ? 2 - i : i - 3;
    Jewel& j = out[i];
    switch (pattern) {
      case JewelPattern::Off:
        break;
      case JewelPattern::Progress:
        j.frame = i < lit ? colour(i) : std::uint8_t{0};
        break;
      case JewelPattern::Chase:
        j.frame = colour(i + whole(reduceMotion ? rates.chaseStill : rates.chase));
        break;
      case JewelPattern::ChaseFast:
        j.frame = colour(i + whole(reduceMotion ? rates.fastStill : rates.fast));
        break;
      case JewelPattern::Burst:
        if (reduceMotion) {
          // The same from the middle out, once a second, smoothly.
          j.frame = colour(whole(1.0) + dist);
          j.alpha = static_cast<float>(
              0.5 - 0.5 * std::cos(6.283185307179586 * (t - 0.16 * static_cast<double>(dist))));
        } else {
          static constexpr std::array<double, 3> kFrom{0.0, 0.16, 0.32};
          static constexpr std::array<double, 3> kTo{0.55, 0.72, 0.88};
          const double u = std::fmod(t * 2.0, 1.0);
          if (u >= kFrom[dist] && u <= kTo[dist]) {
            j.frame = colour(whole(2.0) + dist);
          }
        }
        break;
      case JewelPattern::Strobe:
        if (reduceMotion) {
          // Even and odd crossfade, once a second.
          j = {colour(i), i % 2 == 0 ? 1.0F - wave(0.5) : wave(0.5)};
        } else if ((i + whole(2.2)) % 2 == 0) {
          j.frame = colour(whole(2.2));
        }
        break;
      case JewelPattern::Fade:
        j = {colour(i), 0.15F + 0.85F * wave(reduceMotion ? 0.6 : 1.0)};
        break;
    }
  }
  return out;
}

bool archBulbLit(std::size_t bulb, double t, float hz) noexcept {
  const float most = std::min(hz, kMostMarqueeHz);
  return (bulb + static_cast<std::size_t>(std::max(0.0, t) * static_cast<double>(most) * 3.0)) %
             2 ==
         0;
}

}  // namespace pinball::pack
