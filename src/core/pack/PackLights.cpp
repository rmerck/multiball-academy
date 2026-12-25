#include "core/pack/PackLights.hpp"

#include <algorithm>
#include <cmath>

#include "core/LightShow.hpp"
#include "core/pack/PackGame.hpp"
#include "core/pack/PackShows.hpp"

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

// How bright a lamp looks, or how red: what a flash is a change of.
float signalOf(const LampLook& look) noexcept {
  const auto r = static_cast<float>(look.red);
  const auto g = static_cast<float>(look.green);
  const auto b = static_cast<float>(look.blue);
  const float luma = 0.2126F * r + 0.7152F * g + 0.0722F * b;
  const float red = r - std::max(g, b);
  return look.level * std::max(luma, red) / 255.0F;
}

std::uint8_t towards(std::uint8_t from, std::uint8_t to) noexcept {
  const int step = static_cast<int>(255.0F * kRise) + 1;
  return static_cast<std::uint8_t>(std::clamp(
      static_cast<int>(to), static_cast<int>(from) - step, static_cast<int>(from) + step));
}

constexpr float kStill = 1.0e-4F;

// Steps between flashes: the engine's limit, or the table's if gentler.
std::uint64_t apart(std::uint64_t engine, float hz) noexcept {
  return hz > 0.0F ? std::max(engine, static_cast<std::uint64_t>(std::ceil(120.0F / hz))) : engine;
}

}  // namespace

void PackLights::observe(const PackGame& game, const PackShows* shows) {
  const TableSpec& spec = game.spec();
  const std::uint64_t step = game.stepCount();
  const bool fresh = lamps_.size() != spec.lamps.size() || step < step_;
  if (fresh) {
    lamps_.assign(spec.lamps.size(), {});
    nextLarge_ = 0;
  }
  step_ = step;
  // Up in a fifth of a second, down in half of one, and held up long enough
  // that rises in quick succession cannot make the whole deck pulse. A show's
  // own curve is followed as it is written, but begins no rise sooner than a
  // large flash may.
  const Presentation& look_ = spec.presentation;
  const float gi = shows != nullptr ? shows->gi() : -1.0F;
  const float base = look_.gi[static_cast<std::size_t>(game.lightState())];
  float wanted = base >= 0.0F ? base : game.deckLight();
  // Back from a show to what the game has now, over the release time.
  const Policy& policy = look_.policy;
  const std::uint64_t giRelease = static_cast<std::uint64_t>(policy.giRelease * 120.0F + 0.5F);
  if (fresh) {
    showDeck_ = -1.0F;
    deckLet_ = 0;
  }
  if (gi >= 0.0F) {
    wanted = gi;
    showDeck_ = gi;
    deckLet_ = 0;
  } else if (showDeck_ >= 0.0F && giRelease > 0) {
    if (deckLet_ == 0) {
      deckLet_ = step + 1;
    }
    const std::uint64_t age = step + 1 - deckLet_;
    if (age >= giRelease) {
      showDeck_ = -1.0F;
    } else {
      wanted = showDeck_ + (wanted - showDeck_) *
                               eased(policy.giEase, static_cast<float>(age) /
                                                        static_cast<float>(giRelease));
    }
  }
  const float rise = reduceMotion_ && look_.fadeSeconds > 0.0F
                         ? std::min(kRise, 1.0F / (look_.fadeSeconds * 120.0F))
                         : kRise;
  if (fresh) {
    deck_ = wanted;
    deckHeld_ = 0;
    deckRising_ = false;
    deckNextRise_ = 0;
  } else if (wanted > deck_) {
    if (deckRising_ || step >= deckNextRise_) {
      if (!deckRising_) {
        deckRising_ = true;
        deckNextRise_ = step + apart(reduceMotion_ ? fx::kMinLargeFadeSteps
                                                   : fx::kMinLargeFlashSteps,
                                     look_.maxLargeFlashHz);
      }
      deck_ = gi >= 0.0F && !reduceMotion_ ? wanted : std::min(wanted, deck_ + rise);
      deckHeld_ = gi >= 0.0F ? 0 : step + fx::kMinLargeFadeSteps;
    }
  } else if (wanted < deck_ && (gi >= 0.0F || step >= deckHeld_)) {
    deckRising_ = false;
    deck_ = gi >= 0.0F && !reduceMotion_ ? wanted : std::max(wanted, deck_ - kFall);
  }
  const bool soft = reduceMotion_;
  const std::uint64_t gap = soft ? fx::kMinLargeFadeSteps : fx::kMinHitSteps;
  for (std::size_t i = 0; i < lamps_.size(); ++i) {
    Lamp& lamp = lamps_[i];
    const pack::Lamp& drawn = spec.lamps[i];
    const int state = game.lampState(i);
    const LampRun& run = game.lampRun(i);
    const bool flasher = drawn.id.starts_with("flasher_");

    const LampStyle& style = game.lampStyle(i);
    LampLook look{0.0F, drawn.red, drawn.green, drawn.blue};
    if (style.coloured) {
      look.red = style.colour.red;
      look.green = style.colour.green;
      look.blue = style.colour.blue;
    }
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
        // With reduce motion every blink breathes at the one slow pace.
        target = !soft && style.hz > 0.0 ? fx::blinkLevel(step, style.hz, style.smooth)
                                         : fx::lampLevel(LampState::Blink, step, soft);
      } else if (state == 1 || (soft && step < lamp.heldUntil)) {
        target = 1.0F;
      }
    }
    target *= style.level;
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
    if (policy.present && game.lightState() == LightState::Tilt) {
      look.level = 0.0F;
    }
    lamp.shown = look;
    const std::uint64_t release = static_cast<std::uint64_t>(policy.lampRelease * 120.0F + 0.5F);
    if (shows != nullptr && i < shows->lamps().size() && shows->lamps()[i].on) {
      const PackShows::LampOverride& over = shows->lamps()[i];
      lamp.shown = {over.level, over.colour.red, over.colour.green, over.colour.blue, over.bloom};
      lamp.heldToShow = step + fx::kMinLargeFadeSteps;
      lamp.show = lamp.shown;
      lamp.released = 0;
    } else if (lamp.show.level > 0.0F && release > 0) {
      if (lamp.released == 0) {
        lamp.released = step + 1;
      }
      const std::uint64_t age = step + 1 - lamp.released;
      if (age >= release) {
        lamp.show.level = 0.0F;
      } else {
        const float u = eased(policy.lampEase,
                              static_cast<float>(age) / static_cast<float>(release));
        const auto mix = [u](std::uint8_t from, std::uint8_t to) {
          return static_cast<std::uint8_t>(
              static_cast<float>(from) + (static_cast<float>(to) - static_cast<float>(from)) * u +
              0.5F);
        };
        // An unlit lamp keeps the show's colour as it goes out.
        const bool dark = look.level <= 0.0F;
        lamp.shown = {lamp.show.level + (look.level - lamp.show.level) * u,
                      dark ? lamp.show.red : mix(lamp.show.red, look.red),
                      dark ? lamp.show.green : mix(lamp.show.green, look.green),
                      dark ? lamp.show.blue : mix(lamp.show.blue, look.blue), lamp.show.bloom};
      }
    }
    if (fresh) {
      lamp.out = lamp.shown;
      lamp.signal = signalOf(lamp.out);
    }
  }
  limit(game);
}

// A lamp a show has had is let begin a rise no oftener than it may blink, and
// many together, covering enough of the table, no oftener than a large flash.
void PackLights::limit(const PackGame& game) {
  const TableSpec& spec = game.spec();
  const std::uint64_t step = step_;
  const bool soft = reduceMotion_;
  const Presentation& own = spec.presentation;
  starting_.clear();
  starting_.reserve(lamps_.size());
  float area = 0.0F;  // Of the small rises lately, and of those starting.
  for (std::size_t i = 0; i < lamps_.size(); ++i) {
    Lamp& lamp = lamps_[i];
    const pack::Lamp& drawn = spec.lamps[i];
    LampLook want = lamp.shown;
    // A glow round a flasher is part of its size.
    const float size = std::max(drawn.w * drawn.h, 3.14159265F * want.bloom * want.bloom);
    if (lamp.rose != 0 && !lamp.large && step + 1 - lamp.rose < fx::kMinLargeFlashSteps) {
      area += size;
    }
    const std::uint64_t gap =
        apart(soft ? fx::kMinLargeFadeSteps
              : drawn.id.starts_with("flasher_") ? fx::kMinHitSteps
                                                 : fx::kBlinkSteps,
              soft ? own.maxFlashHz : 0.0F);
    const bool held = step < lamp.heldToShow;
    if (held && soft) {
      want.level = lamp.out.level + std::clamp(want.level - lamp.out.level, -kFall, kRise);
      want.red = towards(lamp.out.red, want.red);
      want.green = towards(lamp.out.green, want.green);
      want.blue = towards(lamp.out.blue, want.blue);
    }
    const float signal = signalOf(want);
    if (signal > lamp.signal + kStill && !lamp.rising) {
      if (held && step < lamp.nextRise) {
        lamp.shown = lamp.out;  // Not yet: it stays as it was.
        continue;
      }
      lamp.rising = true;
      lamp.rose = step + 1;
      lamp.large = false;
      lamp.nextRise = step + gap;
      if (held) {
        starting_.push_back(i);  // Decided with the others, below.
        area += size;
        lamp.shown = want;
        continue;
      }
    } else if (signal < lamp.signal - kStill) {
      lamp.rising = false;
    }
    lamp.shown = want;
    lamp.out = want;
    lamp.signal = signal;
  }
  const bool large = area > fx::kSmallAreaShare * spec.width * spec.height;
  const bool refused = large && step < nextLarge_;
  if (large && !refused && !starting_.empty()) {
    nextLarge_ = step + apart(soft ? fx::kMinLargeFadeSteps : fx::kMinLargeFlashSteps,
                              own.maxLargeFlashHz);
  }
  for (const std::size_t i : starting_) {
    Lamp& lamp = lamps_[i];
    if (refused) {
      lamp.shown = lamp.out;
      lamp.rising = false;
      lamp.rose = 0;
      lamp.nextRise = step;
      continue;
    }
    lamp.large = large;
    lamp.out = lamp.shown;
    lamp.signal = signalOf(lamp.out);
  }
}

LampLook PackLights::look(std::size_t lamp) const noexcept {
  return lamp < lamps_.size() ? lamps_[lamp].shown : LampLook{};
}

}  // namespace pinball::pack
