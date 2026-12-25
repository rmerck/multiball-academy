#include "core/pack/LedBoard.hpp"

#include <algorithm>
#include <cstring>
#include <string_view>

#include "core/pack/PackGame.hpp"

namespace pinball::pack {

namespace {

std::string_view text(const std::array<char, 48>& words) noexcept { return words.data(); }

bool same(const BoardItem& a, const BoardItem& b) noexcept {
  return a.mode == b.mode && text(a.title) == text(b.title) &&
         text(a.subtitle) == text(b.subtitle) && text(a.stripTitle) == text(b.stripTitle) &&
         text(a.stripSubtitle) == text(b.stripSubtitle) &&
         text(a.stripBadge) == text(b.stripBadge);
}

// The end of a ball's bonus, and the ball it is shown before.
bool isBonus(const BoardItem& i) noexcept { return text(i.name) == "bonus"; }
bool isShootAgain(const BoardItem& i) noexcept { return text(i.name) == "shoot_again"; }
bool isDrain(const BoardItem& i) noexcept { return text(i.name) == "drain"; }
bool isBallEnd(const BoardItem& i) noexcept {
  return isDrain(i) || isBonus(i) || isShootAgain(i);
}
// The design's tiers from 7 up: what queues behind a greater one.
constexpr int kEarned = 7;
// The design's phoneStripScoreVisibilityRule: a message that would keep the
// score hidden past this waits until the score has shown for this long.
constexpr float kMostHidden = 3.6F;
constexpr float kBreath = 1.2F;

std::uint64_t steps(float seconds) noexcept {
  return static_cast<std::uint64_t>(seconds / static_cast<float>(PackGame::kStepSeconds) + 0.5F);
}

}  // namespace

StripWords stripWords(const BoardItem& item, float age) noexcept {
  const BoardWords& title = item.stripTitle[0] != '\0' ? item.stripTitle : item.title;
  const bool second =
      item.stripTwoPhase && item.stripSubtitle[0] != '\0' && age >= item.stripHold * 0.5F;
  return {text(second ? item.stripSubtitle : title), text(item.stripBadge)};
}

bool LedBoard::holds(std::string_view name) const noexcept {
  const auto is = [name](const BoardItem& item) { return text(item.name) == name; };
  return (up_ && is(current_)) ||
         std::any_of(waiting_.begin(),
                     waiting_.begin() + static_cast<std::ptrdiff_t>(waitingCount_), is);
}

void LedBoard::reset() noexcept {
  incomingCount_ = waitingCount_ = 0;
  up_ = false;
  handed_ = false;
  hidden_ = false;
  showing_ = false;
  view_ = {};
}

void LedBoard::post(const BoardItem& item) noexcept {
  if (incomingCount_ < incoming_.size()) {
    incoming_[incomingCount_++] = item;
  }
}

void LedBoard::remove(std::size_t at) noexcept {
  std::copy(waiting_.begin() + static_cast<std::ptrdiff_t>(at) + 1,
            waiting_.begin() + static_cast<std::ptrdiff_t>(waitingCount_),
            waiting_.begin() + static_cast<std::ptrdiff_t>(at));
  --waitingCount_;
}

void LedBoard::begin(const BoardItem& item, std::uint64_t step) noexcept {
  handed_ = up_;
  if (up_) {
    from_ = current_;
    fromAge_ = static_cast<float>(static_cast<double>(step - began_) * PackGame::kStepSeconds);
    fromShown_ =
        static_cast<float>(static_cast<double>(step - shownSince_) * PackGame::kStepSeconds);
  }
  shownSince_ = step;
  current_ = item;
  up_ = true;
  began_ = step;
}

float LedBoard::hold() const noexcept {
  return strip_ ? current_.stripHold : current_.seconds;
}

// Tiers of 5 and under are passing readouts: the newest of them that matters
// no less takes the place, and none waits behind a greater one. From 6 up they
// wait their turn (behind 9 and 10 only from 7 up). 10 ends everything.
void LedBoard::admit(const BoardItem& item, const BoardRules& rules, std::uint64_t step) noexcept {
  if (rules.dedup) {
    const BoardItem* last = waitingCount_ > 0 ? &waiting_[waitingCount_ - 1]
                            : up_             ? &current_
                                              : nullptr;
    if (last != nullptr && same(*last, item)) {
      // Said again while it is up (a looping show): it stays, unmoved.
      if (last == &current_) {
        const auto in = static_cast<std::uint64_t>(
            rules.motion[static_cast<std::size_t>(current_.transition)].enter /
            static_cast<float>(PackGame::kStepSeconds)) + 1;
        began_ = std::max(began_, step > in ? step - in : 0);
      }
      return;
    }
  }
  // The most important thing up or waiting.
  int top = up_ ? current_.priority : -1;
  for (std::size_t i = 0; i < waitingCount_; ++i) {
    top = std::max(top, waiting_[i].priority);
  }
  // The ball's end is over whatever came before it (but a tilt or game over):
  // its bonus must not be kept waiting, or game over cuts it off. What had
  // been earned follows it; passing readouts are dropped.
  if (rules.bonusFirst && isDrain(item) && top < 10) {
    std::size_t kept = 0;
    for (std::size_t i = 0; i < waitingCount_; ++i) {
      if (isBonus(waiting_[i]) || isShootAgain(waiting_[i])) {
        waiting_[kept++] = waiting_[i];
      } else if (waiting_[i].priority >= kEarned) {
        waiting_[kept] = waiting_[i];
        waiting_[kept++].carried = true;
      }
    }
    waitingCount_ = kept;
    if (!up_ || !(isBonus(current_) || isShootAgain(current_))) {
      // One cut short came before all that waits.
      const float aged =
          static_cast<float>(static_cast<double>(step - began_) * PackGame::kStepSeconds);
      if (up_ && current_.priority >= kEarned && aged < hold() &&
          waitingCount_ < waiting_.size()) {
        std::copy_backward(waiting_.begin(),
                           waiting_.begin() + static_cast<std::ptrdiff_t>(waitingCount_),
                           waiting_.begin() + static_cast<std::ptrdiff_t>(waitingCount_) + 1);
        waiting_[0] = current_;
        waiting_[0].carried = true;
        ++waitingCount_;
      }
      begin(item, step);
      return;
    }
  }
  if (item.priority >= 10) {
    // Two of these (game over after a tilt): the later one is what is true.
    waitingCount_ = 0;
    begin(item, step);
    return;
  }
  if (item.priority <= 5) {
    if (top > item.priority) {
      return;
    }
    for (std::size_t i = waitingCount_; i-- > 0;) {
      if (waiting_[i].priority <= item.priority) {
        remove(i);
      }
    }
  } else if (top >= 9 && item.priority < 7) {
    return;
  }
  const std::size_t room =
      std::min(static_cast<std::size_t>(std::max(0, rules.queue)), waiting_.size() - 1);
  waiting_[waitingCount_++] = item;
  // What is about to go up does not count against the queue's depth. The
  // ball's end is never what is dropped (the design's protectedQueueEvents).
  if (waitingCount_ > room + (up_ ? 0U : 1U)) {
    std::size_t least = waitingCount_;
    for (std::size_t i = 0; i < waitingCount_; ++i) {
      if (!(rules.bonusFirst && (isBonus(waiting_[i]) || isShootAgain(waiting_[i]))) &&
          (least == waitingCount_ || waiting_[i].priority <= waiting_[least].priority)) {
        least = i;
      }
    }
    if (least < waitingCount_) {
      remove(least);
    }
  }
}

void LedBoard::step(std::uint64_t step, const BoardRules& rules, bool reduceMotion) noexcept {
  // The most important of the step first; those of a kind as they came.
  while (incomingCount_ > 0) {
    std::size_t next = 0;
    for (std::size_t i = 1; i < incomingCount_; ++i) {
      if (incoming_[i].priority > incoming_[next].priority) {
        next = i;
      }
    }
    admit(incoming_[next], rules, step);
    std::copy(incoming_.begin() + static_cast<std::ptrdiff_t>(next) + 1,
              incoming_.begin() + static_cast<std::ptrdiff_t>(incomingCount_),
              incoming_.begin() + static_cast<std::ptrdiff_t>(next));
    --incomingCount_;
  }

  const auto spec = [&](const BoardItem& item) -> const BoardRules::Motion& {
    return rules.motion[static_cast<std::size_t>(reduceMotion ? BoardTransition::Fade
                                                              : item.transition)];
  };
  const auto aged = [&] {
    return static_cast<float>(static_cast<double>(step - began_) * PackGame::kStepSeconds);
  };
  // Which of those waiting is next.
  const auto foremost = [this, &rules] {
    // What was carried over the ball's end waits for all that was not.
    const auto before = [](const BoardItem& a, const BoardItem& b) {
      return a.carried != b.carried ? b.carried : a.priority > b.priority;
    };
    std::size_t next = 0;
    for (std::size_t i = 1; i < waitingCount_; ++i) {
      if (before(waiting_[i], waiting_[next])) {
        next = i;
      }
    }
    if (rules.bonusFirst && isShootAgain(waiting_[next])) {
      for (std::size_t i = 0; i < waitingCount_; ++i) {
        if (isBonus(waiting_[i])) {
          next = i;
          break;
        }
      }
    }
    return next;
  };
  // Whether beginning this would keep a phone's score hidden too long.
  const auto tooLong = [this, step](const BoardItem& item) {
    return strip_ && hidden_ && item.replacesScore &&
           (showing_ ? shownFrom_ : step) - hiddenSince_ + steps(item.stripHold) >
               steps(kMostHidden);
  };
  // With another waiting, what has had its time goes straight to it, with no
  // way out to the score between; but a phone's score must show now and then.
  const bool breathe = up_ && current_.replacesScore && waitingCount_ > 0 && aged() >= hold() &&
                       tooLong(waiting_[foremost()]);
  const bool done = up_ && aged() >= hold() && (waitingCount_ == 0 || breathe);
  if (done && aged() >= hold() + spec(current_).exit) {
    up_ = false;
  }

  if (waitingCount_ > 0) {
    std::size_t next = foremost();
    // Below 6 the newest takes over from an equal; from 6 up only a greater
    // one interrupts. Either way what is up has had its least time. Nothing
    // of the ball's end cuts the drain's own line short.
    const bool ends = rules.bonusFirst && (isBonus(waiting_[next]) || isShootAgain(waiting_[next]));
    const bool interrupts =
        up_ && aged() >= rules.minHold && !(ends && isDrain(current_)) &&
        !(waiting_[next].carried && isBallEnd(current_)) &&
        (waiting_[next].priority > current_.priority ||
         (waiting_[next].priority <= 5 && waiting_[next].priority == current_.priority));
    const bool advances = up_ && aged() >= hold() && !breathe;
    // While the score shows, what would hide it too long waits.
    const bool wait = !(up_ && current_.replacesScore) && tooLong(waiting_[next]);
    if (!wait && (!up_ || interrupts || advances)) {
      // The bonus is announced before it is counted.
      for (std::size_t i = 0; ends && i < waitingCount_; ++i) {
        if (isDrain(waiting_[i])) {
          next = i;
          break;
        }
      }
      begin(waiting_[next], step);
      remove(next);
    }
  }
  if (up_ && current_.replacesScore) {
    if (!hidden_) {
      hidden_ = true;
      hiddenSince_ = step;
    } else if (showing_) {
      // Too short a look to count: the hiding goes on where it left off.
      hiddenSince_ += step - shownFrom_;
    }
    showing_ = false;
  } else if (hidden_) {
    if (!showing_) {
      showing_ = true;
      shownFrom_ = step;
    }
    if (step - shownFrom_ >= steps(kBreath)) {
      hidden_ = showing_ = false;
    }
  }

  view_ = {};
  if (!up_) {
    return;
  }
  const BoardRules::Motion& motion = spec(current_);
  view_.item = &current_;
  view_.age = aged();
  view_.transition = reduceMotion ? BoardTransition::Fade : current_.transition;
  view_.ease = motion.ease;
  view_.scalePeak = motion.scalePeak;
  view_.shown =
      static_cast<float>(static_cast<double>(step - shownSince_) * PackGame::kStepSeconds);
  view_.left = std::max(0.0F, hold() + motion.exit - view_.age);
  if (view_.age < motion.enter) {
    view_.phase = Phase::Enter;
    view_.u = view_.age / motion.enter;
    if (handed_) {
      view_.from = &from_;
      view_.fromAge = fromAge_ + view_.age;
      view_.fromShown = fromShown_ + view_.age;
    }
  } else if (view_.age < hold()) {
    view_.phase = Phase::Hold;
  } else {
    view_.phase = Phase::Exit;
    view_.u = motion.exit > 0.0F ? std::min(1.0F, (view_.age - hold()) / motion.exit) : 1.0F;
  }
}

}  // namespace pinball::pack
