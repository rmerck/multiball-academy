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
// What the design never drops from the queue (protectedQueueEvents).
bool isKept(const BoardItem& i) noexcept { return isBonus(i) || isShootAgain(i); }
// The tiers from here up are said even after the ball's end, unless the
// design's purge on a drain reaches higher.
constexpr int kEarned = 7;

std::uint64_t steps(float seconds) noexcept {
  return static_cast<std::uint64_t>(seconds / static_cast<float>(PackGame::kStepSeconds) + 0.5F);
}
float secondsOf(std::uint64_t steps) noexcept {
  return static_cast<float>(static_cast<double>(steps) * PackGame::kStepSeconds);
}

// The group of tiers a rule speaks of: up to 4, 5 and 6, and from 7.
std::size_t group(int tier) noexcept { return tier <= 4 ? 0 : tier <= 6 ? 1 : 2; }

// How long one has been up before an equal takes its place; below zero: never.
float equalHold(const BoardRules& rules, const BoardItem& item) noexcept {
  return rules.equalHold[static_cast<std::size_t>(std::clamp(item.priority, 0, 11))];
}

// '*' stands for any run of characters.
bool like(std::string_view pattern, std::string_view name) noexcept {
  const std::size_t star = pattern.find('*');
  return star == std::string_view::npos
             ? pattern == name
             : name.size() + 1 >= pattern.size() && name.starts_with(pattern.substr(0, star)) &&
                   name.ends_with(pattern.substr(star + 1));
}
bool any(const std::vector<std::string>& patterns, const BoardItem& item) noexcept {
  return std::ranges::any_of(patterns,
                             [&](const std::string& p) { return like(p, text(item.name)); });
}

// Two of a kind, of which only the newer is worth saying.
bool akin(const BoardRules& rules, const BoardItem& a, const BoardItem& b) noexcept {
  return std::ranges::any_of(rules.families, [&](const std::string& family) {
    return family == "exact_trigger_match" ? text(a.name) == text(b.name)
                                           : like(family, text(a.name)) &&
                                                 like(family, text(b.name));
  });
}

// Whether `arrived` makes the waiting one untrue.
bool ends(const BoardRules& rules, const BoardItem& arrived, const BoardItem& waiting) noexcept {
  return std::ranges::any_of(rules.purges, [&](const BoardRules::Purge& purge) {
    return any(purge.arrivals, arrived) &&
           ((purge.tier > 0 && waiting.priority <= purge.tier) || any(purge.gone, waiting));
  });
}

bool waitedOut(const BoardRules& rules, const BoardItem& item, std::uint64_t step) noexcept {
  const auto own = std::ranges::find_if(
      rules.waits, [&](const auto& w) { return w.first == text(item.name); });
  const float most = own != rules.waits.end()
                         ? own->second
                         : rules.mostWait[static_cast<std::size_t>(
                               std::clamp(item.priority, 0, 11))];
  return most >= 0.0F && step > item.asked && step - item.asked > steps(most);
}

bool stillTrue(const BoardRules& rules, const BoardItem& item, const BoardState& now) noexcept {
  const std::uint16_t is = static_cast<std::uint16_t>(
      (now.balls == 1 ? BoardRules::kOneBall : 0U) | (now.balls >= 1 ? BoardRules::kInPlay : 0U) |
      (now.multiball ? 0U : BoardRules::kNoMultiball) | (now.wizard ? 0U : BoardRules::kNoWizard) |
      (now.tilted ? 0U : BoardRules::kNoTilt) | (now.over ? 0U : BoardRules::kNotOver) |
      (now.saving ? BoardRules::kSaving : 0U) |
      (now.riserUp ? BoardRules::kRiserUp : BoardRules::kRiserDown));
  return std::ranges::all_of(rules.guards, [&](const BoardRules::Guard& guard) {
    const bool meant =
        any(guard.names, item) || (guard.tier > 0 && item.priority <= guard.tier);
    return !meant || (guard.needs & ~is) == 0;
  });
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
  hidden_ = ran_ = counting_ = false;
  last_ = 0;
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

float LedBoard::holdOf(const BoardItem& item) const noexcept {
  return strip_ ? item.stripHold : item.seconds;
}

// Whether `next`, begun now, would hide a phone's score for longer in one
// piece than the design allows. Tilt and game over always may, and so may the
// last ball's end: game over comes on its own clock and would cut it off.
bool LedBoard::overlong(const BoardItem& next, const BoardRules& rules,
                        std::uint64_t step) const noexcept {
  if (!strip_ || !next.replacesScore || next.priority >= 10 || !ran_ ||
      (counting_ && isBallEnd(next)) ||
      (!hidden_ && step - seenSince_ >= steps(rules.breath))) {
    return false;
  }
  return secondsOf(step - hiddenSince_) + holdOf(next) > rules.mostHidden + 0.01F;
}

// Tiers up to rules.passing are passing readouts, and never wait behind a
// greater one. The rest wait their turn (behind 9 and 10 only from 7 up), for
// as long as the design lets them. 10 ends everything.
void LedBoard::admit(BoardItem item, const BoardRules& rules, std::uint64_t step) noexcept {
  item.asked = step;
  if (rules.dedup) {
    BoardItem* last = waitingCount_ > 0 ? &waiting_[waitingCount_ - 1]
                      : up_             ? &current_
                                        : nullptr;
    if (last != nullptr && same(*last, item)) {
      // Said again while it is up (a looping show): it stays, unmoved, for as
      // long as a phone's score may be hidden.
      if (last == &current_ && !overlong(current_, rules, step)) {
        const auto in = static_cast<std::uint64_t>(
            rules.motion[static_cast<std::size_t>(current_.transition)].enter /
            static_cast<float>(PackGame::kStepSeconds)) + 1;
        began_ = std::max(began_, step > in ? step - in : 0);
      }
      last->asked = step;  // Its wait starts again.
      return;
    }
  }
  // What is newer of a kind, or makes another untrue, ends its wait.
  for (std::size_t i = waitingCount_; i-- > 0;) {
    if (!isBallEnd(waiting_[i]) &&
        (akin(rules, item, waiting_[i]) || ends(rules, item, waiting_[i]))) {
      remove(i);
    }
  }
  // The most important thing up or waiting.
  int top = up_ ? current_.priority : -1;
  for (std::size_t i = 0; i < waitingCount_; ++i) {
    top = std::max(top, waiting_[i].priority);
  }
  int earned = kEarned;
  for (const BoardRules::Purge& purge : rules.purges) {
    if (any(purge.arrivals, item)) {
      earned = std::max(earned, purge.tier + 1);
    }
  }
  // The ball's end is over whatever came before it (but a tilt or game over):
  // its bonus must not be kept waiting, or game over cuts it off. What had
  // been earned follows it; passing readouts are dropped.
  if (rules.bonusFirst && isDrain(item) && top < 10) {
    std::size_t kept = 0;
    for (std::size_t i = 0; i < waitingCount_; ++i) {
      if (isBonus(waiting_[i]) || isShootAgain(waiting_[i])) {
        waiting_[kept++] = waiting_[i];
      } else if (waiting_[i].priority >= earned) {
        waiting_[kept] = waiting_[i];
        waiting_[kept++].carried = true;
      }
    }
    waitingCount_ = kept;
    if (!up_ || !(isBonus(current_) || isShootAgain(current_))) {
      // Where the score is to be seen first, what is up has its whole time
      // and the drain's line waits.
      if (overlong(item, rules, step) && waitingCount_ < waiting_.size()) {
        waiting_[waitingCount_++] = item;
        return;
      }
      // One cut short came before all that waits.
      const float aged =
          static_cast<float>(static_cast<double>(step - began_) * PackGame::kStepSeconds);
      if (up_ && current_.priority >= earned && aged < hold() &&
          waitingCount_ < waiting_.size()) {
        std::copy_backward(waiting_.begin(),
                           waiting_.begin() + static_cast<std::ptrdiff_t>(waitingCount_),
                           waiting_.begin() + static_cast<std::ptrdiff_t>(waitingCount_) + 1);
        waiting_[0] = current_;
        waiting_[0].carried = true;
        waiting_[0].asked = step;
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
  // The ball's end is never turned away, nor taken out of the queue.
  if (!isBallEnd(item) &&
      ((item.priority <= rules.passing && top > item.priority) ||
       (top >= 9 && item.priority < 7))) {
    return;
  }
  // A passing readout takes over from all that matter no more than it; another
  // from any equal that waited to cut in on what is up, where the design lets
  // it do so.
  const bool passing = item.priority <= rules.passing;
  if (passing || (up_ && item.priority == current_.priority && equalHold(rules, item) >= 0.0F)) {
    for (std::size_t i = waitingCount_; i-- > 0;) {
      const int priority = waiting_[i].priority;
      if (!isBallEnd(waiting_[i]) &&
          (passing ? priority <= item.priority : priority == item.priority)) {
        remove(i);
      }
    }
  }
  const std::size_t room =
      std::min(static_cast<std::size_t>(std::max(0, rules.queue)), waiting_.size() - 1);
  if (waitingCount_ == waiting_.size()) {
    remove(0);  // Full of what is kept: not to be met in a game.
  }
  waiting_[waitingCount_++] = item;
  // What is about to go up does not count against the queue's depth. The
  // ball's end is never what is dropped (the design's protectedQueueEvents).
  if (waitingCount_ > room + (up_ ? 0U : 1U)) {
    // Of the lowest tier, the oldest where the design says so (the new one
    // then only if it is lower still), and else the newest.
    std::size_t least = waitingCount_;
    for (std::size_t i = 0; i < waitingCount_; ++i) {
      if (!(rules.bonusFirst && isBallEnd(waiting_[i])) &&
          (least == waitingCount_ || waiting_[i].priority < waiting_[least].priority ||
           (!rules.dropsOldest && waiting_[i].priority == waiting_[least].priority))) {
        least = i;
      }
    }
    if (least < waitingCount_) {
      remove(least);
    }
  }
}

void LedBoard::step(std::uint64_t step, const BoardRules& rules, bool reduceMotion,
                    const BoardState& now) noexcept {
  counting_ = now.balls == 0;
  // The most important of the step first; those of a kind as they came.
  while (incomingCount_ > 0) {
    std::size_t next = 0;
    for (std::size_t i = 1; i < incomingCount_; ++i) {
      if (incoming_[i].priority > incoming_[next].priority) {
        next = i;
      }
    }
    const BoardItem& item = incoming_[next];
    if (!(rules.quietMultiball && item.priority == 5 && !isBallEnd(item) &&
          (now.balls > 1 || now.wizard))) {
      admit(item, rules, step);
    }
    std::copy(incoming_.begin() + static_cast<std::ptrdiff_t>(next) + 1,
              incoming_.begin() + static_cast<std::ptrdiff_t>(incomingCount_),
              incoming_.begin() + static_cast<std::ptrdiff_t>(next));
    --incomingCount_;
  }

  // What has waited too long, or is true no more, is not said.
  for (std::size_t i = waitingCount_; i-- > 0;) {
    if (!isBallEnd(waiting_[i]) &&
        (waitedOut(rules, waiting_[i], step) || !stillTrue(rules, waiting_[i], now))) {
      remove(i);
    }
  }

  const auto spec = [&](const BoardItem& item) -> const BoardRules::Motion& {
    return rules.motion[static_cast<std::size_t>(reduceMotion ? BoardTransition::Fade
                                                              : item.transition)];
  };
  const auto aged = [&] {
    return static_cast<float>(static_cast<double>(step - began_) * PackGame::kStepSeconds);
  };
  std::size_t next = 0;
  if (waitingCount_ > 0) {
    // What was carried over the ball's end waits for all that was not.
    const auto before = [](const BoardItem& a, const BoardItem& b) {
      return a.carried != b.carried ? b.carried : a.priority > b.priority;
    };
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
    // The bonus is announced before it is counted.
    if (rules.bonusFirst && isKept(waiting_[next])) {
      for (std::size_t i = 0; i < waitingCount_; ++i) {
        if (isDrain(waiting_[i])) {
          next = i;
          break;
        }
      }
    }
  }
  // With another waiting, what has had its time goes straight to it, with no
  // way out to the score between; but where that would hide a phone's score
  // for too long, the score is seen first.
  const bool due = waitingCount_ > 0 && overlong(waiting_[next], rules, step);
  if (up_ && (waitingCount_ == 0 || due) && aged() >= hold() + spec(current_).exit) {
    up_ = false;
  }
  if (due && !up_ && rules.breathPauses) {
    for (std::size_t i = 0; i < waitingCount_; ++i) {
      waiting_[i].asked += step - last_;
    }
  }
  if (waitingCount_ > 0 && !due) {
    // A greater one takes over once what is up has had its least time, an
    // equal one too where the design lets it (but never from the bonus).
    // Nothing of the ball's end cuts the drain's own line short.
    const BoardItem& item = waiting_[next];
    const std::size_t tiers = group(current_.priority);
    const float over = rules.greaterHold[tiers == 2 && strip_ ? 3 : tiers];
    const float level = equalHold(rules, current_);
    const bool greater = item.priority > current_.priority && aged() >= over;
    const bool equal = item.priority == current_.priority && !isBonus(current_) &&
                       level >= 0.0F && aged() >= level;
    const bool interrupts = (greater || equal) &&
                            !(rules.bonusFirst && isKept(item) && isDrain(current_)) &&
                            !(item.carried && isBallEnd(current_));
    if (!up_ || interrupts || aged() >= hold()) {
      begin(item, step);
      remove(next);
    }
  }
  last_ = step;
  if (up_ && current_.replacesScore) {
    if (!hidden_ && !(ran_ && step - seenSince_ < steps(rules.breath))) {
      hiddenSince_ = step;
    }
    hidden_ = ran_ = true;
  } else {
    if (hidden_) {
      seenSince_ = step;
    }
    hidden_ = false;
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
