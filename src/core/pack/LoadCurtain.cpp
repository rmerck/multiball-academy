#include "core/pack/LoadCurtain.hpp"

#include <algorithm>
#include <cmath>

namespace pinball::pack {

namespace {

constexpr double kImpactAt = 0.48;
constexpr double kPunchFrom = 0.08;  // card_punch_bloom
constexpr double kPunchFor = 0.40;
constexpr double kGlint = 0.34;
constexpr double kSparks = 0.36;
constexpr double kBloom = 0.38;
// Steps of a whole number of frames land on the boundaries, not just short.
constexpr double kSlack = 1e-9;

float share(double since, double length) noexcept {
  return static_cast<float>(std::clamp(since / length, 0.0, 1.0));
}

float easeInOutCubic(float t) noexcept {
  const float u = -2.0F * t + 2.0F;
  return t < 0.5F ? 4.0F * t * t * t : 1.0F - u * u * u * 0.5F;
}

float easeOutCubic(float t) noexcept {
  const float u = 1.0F - t;
  return 1.0F - u * u * u;
}

}  // namespace

void LoadCurtain::start(bool reduceMotion) noexcept {
  *this = LoadCurtain{};
  reduce_ = reduceMotion;
  phase_ = Phase::Closing;
  look();
}

void LoadCurtain::wipe(bool reduceMotion, double close, double hold, double open) noexcept {
  *this = LoadCurtain{};
  reduce_ = reduceMotion;
  phase_ = Phase::Closing;
  wipeClose_ = close;
  wipeHold_ = hold;
  wipeOpen_ = open;
  look();
}

unsigned LoadCurtain::step(double dt, Load load) noexcept {
  if (phase_ == Phase::Idle) {
    return 0;
  }
  unsigned events = 0;
  if (!pressed_) {
    pressed_ = true;
    events |= kPressSound;
  }
  time_ += std::max(0.0, dt);
  if (wipeClose_ > 0.0) {
    events &= ~kPressSound;
    if (!closing_) {
      closing_ = true;
      events |= kCurtainSound;
    }
    if (phase_ == Phase::Closing && time_ + kSlack >= wipeClose_ + wipeHold_) {
      phase_ = Phase::Opening;
      since_ = time_;
      events |= kReveal | kOpenSound;
    } else if (phase_ == Phase::Opening && time_ - since_ + kSlack >= wipeOpen_) {
      stop();
      return events;
    }
    look();
    return events;
  }

  if (phase_ == Phase::Closing) {
    const double closing = reduce_ ? 0.0 : kActuate;
    if (!closing_ && time_ + kSlack >= closing) {
      closing_ = true;
      events |= kCurtainSound;
    }
    const double shut = reduce_ ? kFade : kActuate + kClose;
    if (time_ + kSlack >= shut) {
      phase_ = Phase::Closed;
      closedAt_ = shut;
    }
  }
  if (phase_ == Phase::Closed) {
    const double closed = time_ - closedAt_;
    if (labelAt_ < 0.0 && load == Load::Pending && closed + kSlack >= kLabelAfter) {
      labelAt_ = time_;
    }
    if (load != Load::Pending && closed + kSlack >= (reduce_ ? kFadeHold : kMinHold) &&
        (labelAt_ < 0.0 || time_ - labelAt_ + kSlack >= kLabelLeast)) {
      failed_ = load == Load::Failed;
      since_ = time_;
      if (labelAt_ >= 0.0 || failed_) {
        phase_ = Phase::Leaving;
      } else {
        phase_ = Phase::Opening;
        events |= kReveal;
      }
    }
  } else if (phase_ == Phase::Leaving) {
    if (time_ - since_ + kSlack >= kLabelOut) {
      phase_ = Phase::Opening;
      since_ = time_;
      events |= kReveal;
    }
  } else if (phase_ == Phase::Opening) {
    const double length = reduce_ ? kFade : failed_ ? kErrorOpen : kOpen;
    if (time_ - since_ + kSlack >= length) {
      stop();
      return events;
    }
  }
  look();
  return events;
}

void LoadCurtain::look() noexcept {
  View v;
  if (wipeClose_ > 0.0) {
    const bool closing = phase_ == Phase::Closing;
    const float u = closing ? share(time_, wipeClose_) : share(time_ - since_, wipeOpen_);
    v.covered = closing && u >= 1.0F;
    if (reduce_) {
      v.veil = closing ? u : 1.0F - u;
    } else {
      v.wings = true;
      const float way = closing ? easeInOutCubic(u) : 1.0F - easeOutCubic(u);
      v.leftX = (closing ? -0.55F : -0.56F) * (1.0F - way);
      v.rightX = 0.5F + (closing ? 0.55F : 0.56F) * (1.0F - way);
    }
    view_ = v;
    return;
  }
  const bool shut = phase_ == Phase::Closed || phase_ == Phase::Leaving;
  const float leaving =
      phase_ == Phase::Leaving ? 1.0F - share(time_ - since_, kLabelOut) : 1.0F;
  if (shut) {
    const double closed = time_ - closedAt_;
    // An error takes the pinball away with the label.
    v.ball = failed_ ? leaving : 1.0F;
    if (!reduce_) {
      v.degrees = static_cast<float>(std::fmod(closed * 360.0, 360.0));
      v.aura = (0.33F + 0.11F * static_cast<float>(std::sin(closed * 0.8 * 6.283185307179586))) *
               (failed_ ? leaving : 1.0F);
    }
    if (labelAt_ >= 0.0) {
      v.label = share(time_ - labelAt_, kLabelIn) * leaving;
    }
  }
  if (reduce_) {
    if (phase_ == Phase::Closing) {
      v.veil = share(time_, kFade);
    } else if (phase_ == Phase::Opening) {
      v.veil = 1.0F - share(time_ - since_, kFade);
    } else {
      v.veil = 1.0F;
    }
    v.covered = shut;
  } else {
    v.wings = true;
    if (phase_ == Phase::Closing || shut) {
      v.punch = share(time_ - kPunchFrom, kPunchFor);
    }
    if (phase_ == Phase::Closing) {
      const float u = easeInOutCubic(share(time_ - kActuate, kClose));
      v.leftX = -0.55F + 0.55F * u;
      v.rightX = 1.05F - 0.55F * u;
      v.wings = time_ > kActuate;
      if (time_ < kActuate) {
        v.ring = share(time_, kActuate);
      }
    } else if (shut) {
      v.leftX = 0.0F;
      v.rightX = 0.5F;
      v.covered = true;
    } else if (phase_ == Phase::Opening) {
      const float u = easeOutCubic(share(time_ - since_, failed_ ? kErrorOpen : kOpen));
      v.leftX = -0.56F * u;
      v.rightX = 0.5F + 0.56F * u;
      if (!failed_) {
        v.scale = 1.03F - 0.03F * u;
      }
    }
    const double impact = time_ - kImpactAt;
    if (impact >= 0.0 && impact < kGlint) {
      v.glint = share(impact, kGlint);
    }
    if (impact >= 0.0 && impact < kBloom) {
      v.bloom = share(impact, kBloom);
    }
    if (impact >= 0.0 && impact < kSparks) {
      v.sparks = share(impact, kSparks);
    }
  }
  view_ = v;
}

}  // namespace pinball::pack
