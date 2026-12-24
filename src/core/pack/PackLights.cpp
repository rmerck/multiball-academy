#include "core/pack/PackLights.hpp"

#include <algorithm>

#include "core/LightShow.hpp"
#include "core/pack/PackGame.hpp"

namespace pinball::pack {

namespace {

// Reduce motion: how fast a lamp comes up and goes down, a step.
constexpr float kRise = 1.0F / 24.0F;
constexpr float kFall = 1.0F / 60.0F;
constexpr std::uint64_t kSoftFlashSteps = 90;

std::uint8_t towardsWhite(std::uint8_t from, float by) noexcept {
  return static_cast<std::uint8_t>(static_cast<float>(from) +
                                   (255.0F - static_cast<float>(from)) * by + 0.5F);
}

}  // namespace

void PackLights::observe(const PackGame& game) {
  const TableSpec& spec = game.spec();
  const std::uint64_t step = game.stepCount();
  const bool fresh = lamps_.size() != spec.lamps.size() || step < step_;
  if (fresh) {
    lamps_.assign(spec.lamps.size(), {});
  }
  step_ = step;
  // Up in a fifth of a second, down in half of one, and held up long enough
  // that rises in quick succession cannot make the whole deck pulse.
  const float wanted = game.deckLight();
  if (fresh) {
    deck_ = wanted;
    deckHeld_ = 0;
  } else if (wanted > deck_) {
    deck_ = std::min(wanted, deck_ + kRise);
    deckHeld_ = step + fx::kMinLargeFadeSteps;
  } else if (step >= deckHeld_) {
    deck_ = std::max(wanted, deck_ - kFall);
  }
  const bool soft = reduceMotion_;
  const std::uint64_t gap = soft ? fx::kMinLargeFadeSteps : fx::kMinHitSteps;
  for (std::size_t i = 0; i < lamps_.size(); ++i) {
    Lamp& lamp = lamps_[i];
    const pack::Lamp& drawn = spec.lamps[i];
    const int state = game.lampState(i);
    const LampRun& run = game.lampRun(i);
    const bool flasher = drawn.id.starts_with("flasher_");

    LampLook look{0.0F, drawn.red, drawn.green, drawn.blue};
    float target = 0.0F;
    if (run.on) {
      const Rgb colour = soft ? run.rest : run.colour;
      look.red = colour.red;
      look.green = colour.green;
      look.blue = colour.blue;
      target = !soft        ? run.level
               : run.urgent ? fx::lampLevel(LampState::Blink, step, true)
                            : 1.0F;
    } else if (flasher) {
      // A flash of its own is let through no more often than a hit's.
      const bool on = state != 0 && (lamp.flashOn || step >= lamp.nextFlash);
      if (on && !lamp.flashOn) {
        lamp.nextFlash = step + gap;
      }
      lamp.flashOn = on;
      target = on ? 1.0F : 0.0F;
    } else {
      if (state != 0) {
        lamp.heldUntil = step + fx::kMinLargeFadeSteps;
      }
      if (state == 2) {
        target = fx::lampLevel(LampState::Blink, step, soft);
      } else if (state == 1 || (soft && step < lamp.heldUntil)) {
        target = 1.0F;
      }
    }
    lamp.level = soft && !fresh ? lamp.level + std::clamp(target - lamp.level, -kFall, kRise)
                                : target;
    look.level = lamp.level;

    const std::uint64_t asked = game.lampFlashed(i);
    if (asked != lamp.seen) {
      lamp.seen = asked;
      if (asked != 0 && step >= lamp.nextFlash) {
        lamp.began = step + 1;
        lamp.nextFlash = step + gap;
      }
    }
    if (lamp.began != 0) {
      const std::uint64_t age = step + 1 - lamp.began;
      const std::uint64_t length = soft ? kSoftFlashSteps : fx::kHitFlashSteps;
      if (age < length) {
        float white = 1.0F;
        if (soft) {
          white = std::min({1.0F, static_cast<float>(age + 1) * kRise,
                            static_cast<float>(length - age) * kRise});
        }
        look.level = std::max(look.level, white);
        look.red = towardsWhite(look.red, white);
        look.green = towardsWhite(look.green, white);
        look.blue = towardsWhite(look.blue, white);
      } else {
        lamp.began = 0;
      }
    }
    lamp.shown = look;
  }
}

LampLook PackLights::look(std::size_t lamp) const noexcept {
  return lamp < lamps_.size() ? lamps_[lamp].shown : LampLook{};
}

}  // namespace pinball::pack
