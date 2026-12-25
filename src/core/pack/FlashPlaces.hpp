#pragma once

#include <algorithm>
#include <array>
#include <bitset>
#include <cstddef>
#include <cstdint>
#include <tuple>

#include "core/Vec2.hpp"

// How often each place of a table has brightened lately. WCAG 2.3.1 allows
// three flashes a second anywhere, and no place gets more, whatever makes
// them: the room's light (the spots it brightens enough to be seen), a flasher
// (the places its glow covers), a large effect (the places its picture
// covers), a push of the table (every place, as all its bright edges move).
// Without reduce motion only; that keeps its own, slower limits.
namespace pinball::pack {

// The steps from now at which the whole table is sure to flash within a second,
// soonest first: the light of a show under way coming up, its push. Whatever
// else asks leaves them room, or a jackpot's own burst of light would find its
// place taken by a lamp's.
struct FlashesToCome {
  std::array<std::uint64_t, 3> after{};
  std::size_t count = 0;

  void add(std::uint64_t steps) noexcept {
    if (count < after.size()) {
      after[count++] = steps;
    }
  }
};

class FlashPlaces {
 public:
  using Coming = FlashesToCome;
  static constexpr int kColumns = 12;
  static constexpr int kRows = 16;
  static constexpr std::size_t kCells = static_cast<std::size_t>(kColumns) * kRows;
  // Of each place, for what brightens only some of it.
  static constexpr std::size_t kSpots = 8;
  static constexpr std::size_t kPerSecond = std::tuple_size_v<decltype(Coming::after)>;
  // Steps. A tenth more than a second: a slow rise is seen a little later than
  // it begins, so a first one can still be seen in the same second as a fourth
  // that began just after that second was over.
  static constexpr std::uint64_t kSecond = 132;
  // From the end of a first flash to the beginning of a fourth, which ends later.
  static constexpr std::uint64_t kSecondOfFalls = 120;
  using Mask = std::bitset<kCells>;
  using Spots = std::bitset<kCells * kSpots>;  // Of the first place, then of the next.

  [[nodiscard]] static Mask all() noexcept { return Mask().set(); }
  // The places whose middle is within `reach` of `at`, and the one `at` is in.
  [[nodiscard]] static Mask round(Vec2 at, float reach, float width, float height) noexcept {
    return where(at, width, height, [&](float x, float y) {
      return (x - at.x) * (x - at.x) + (y - at.y) * (y - at.y) <= reach * reach;
    });
  }
  // The same for a box, `half` its half sides.
  [[nodiscard]] static Mask box(Vec2 at, Vec2 half, float width, float height) noexcept {
    return where(at, width, height, [&](float x, float y) {
      return x >= at.x - half.x && x <= at.x + half.x && y >= at.y - half.y &&
             y <= at.y + half.y;
    });
  }

  void reset() noexcept {
    at_ = {};
    roomUp_ = false;
  }

  // Whether all these places may brighten at this step. `apart`: the steps a
  // large flash also waits for the last large one there (0: it is not large,
  // or the table asks for nothing).
  [[nodiscard]] bool allows(const Mask& places, std::uint64_t step, std::uint64_t apart,
                            const Coming& coming = {}) const noexcept {
    const std::uint64_t now = step + 1;
    for (std::size_t i = 0; i < at_.size(); ++i) {
      if (!places[i / kSpots]) {
        continue;
      }
      const Spot& spot = at_[i];
      if (together(spot, now)) {
        continue;
      }
      if (fourth(spot, now, coming)) {
        return false;
      }
      if (apart > 0 && spot.large != 0 && spot.large != now && now - spot.large < apart) {
        return false;
      }
    }
    return true;
  }

  void note(const Mask& places, std::uint64_t step, bool large) noexcept {
    const std::uint64_t now = step + 1;
    for (std::size_t i = 0; i < at_.size(); ++i) {
      if (!places[i / kSpots]) {
        continue;
      }
      Spot& spot = at_[i];
      if (together(spot, now)) {
        continue;
      }
      if (large) {
        spot.large = now;
      }
      spot.add(now);
    }
  }

  // How much of a field of `wide` by `high` places, at its worst, would have
  // flashed a fourth time within a second if the room's light brightened these
  // spots now, those it did so in just before included: 0 to 1. 0 where this
  // adds none.
  [[nodiscard]] float fourths(const Spots& spots, std::uint64_t step, int wide,
                              int high) const noexcept {
    const std::uint64_t now = step + 1;
    // Sums from the first row and column on, each before its place: of the
    // spots this adds, and of all.
    std::array<std::array<int, 2>, (static_cast<std::size_t>(kColumns) + 1) * (kRows + 1)> sums{};
    const auto at = [](int row, int column) {
      return static_cast<std::size_t>(row * (kColumns + 1) + column);
    };
    for (int row = 0; row < kRows; ++row) {
      std::array<int, 2> along{};
      for (int column = 0; column < kColumns; ++column) {
        const auto first = static_cast<std::size_t>(row * kColumns + column) * kSpots;
        for (std::size_t i = first; i < first + kSpots; ++i) {
          const Spot& spot = at_[i];
          const bool added = spots[i] && spot.rose[0] != now && fourthOfRoom(spot, now);
          along[0] += added ? 1 : 0;
          along[1] += added || (spot.over != 0 && now - spot.over < kSecond) ? 1 : 0;
        }
        for (std::size_t k = 0; k < along.size(); ++k) {
          sums[at(row + 1, column + 1)][k] = sums[at(row, column + 1)][k] + along[k];
        }
      }
    }
    wide = std::clamp(wide, 1, kColumns);
    high = std::clamp(high, 1, kRows);
    int most = 0;
    for (int row = 0; row + high <= kRows; ++row) {
      for (int column = 0; column + wide <= kColumns; ++column) {
        const auto within = [&](std::size_t k) {
          return sums[at(row + high, column + wide)][k] - sums[at(row, column + wide)][k] -
                 sums[at(row + high, column)][k] + sums[at(row, column)][k];
        };
        if (within(0) > 0) {
          most = std::max(most, within(1));
        }
      }
    }
    return static_cast<float>(most) /
           static_cast<float>(static_cast<std::size_t>(wide * high) * kSpots);
  }
  // The room's light brightens these spots: a large flash of each.
  void noteRoom(const Spots& spots, std::uint64_t step) noexcept {
    const std::uint64_t now = step + 1;
    for (std::size_t i = 0; i < at_.size(); ++i) {
      if (spots[i] && at_[i].rose[0] != now) {
        if (fourthOfRoom(at_[i], now)) {
          at_[i].over = now;
        }
        at_[i].add(now);
        at_[i].large = now;
        at_[i].room = now;
      }
    }
  }
  // And it darkens these again: their flash is over.
  void noteFall(const Spots& spots, std::uint64_t step) noexcept {
    for (std::size_t i = 0; i < at_.size(); ++i) {
      if (spots[i] && at_[i].room != 0) {
        at_[i].end(step + 1);
      }
    }
  }
  // Whether it is still coming up at this step.
  void roomRises(bool on) noexcept { roomUp_ = on; }

  // The table is pushed. That is a flash of its own, also beside a light that
  // brightens in the same step: the edges move while it does. To be called
  // before the step's lights.
  void notePush(std::uint64_t step) noexcept {
    for (Spot& spot : at_) {
      spot.add(step);  // One less than a light's of this step.
    }
  }

 private:
  struct Spot {
    // One more than the step of each of the latest rises, latest first.
    std::array<std::uint64_t, kPerSecond> rose{};
    // The same of the falls after them, of the room's light only (0: none yet).
    std::array<std::uint64_t, kPerSecond> fell{};
    std::uint64_t large = 0;  // And of the latest large one,
    std::uint64_t room = 0;   // and of the latest by the room's light,
    std::uint64_t over = 0;   // and of the latest by it that was a fourth within a second.

    void add(std::uint64_t at) noexcept {
      for (std::size_t k = kPerSecond - 1; k > 0; --k) {
        rose[k] = rose[k - 1];
        fell[k] = fell[k - 1];
      }
      rose[0] = at;
      fell[0] = 0;
    }
    void end(std::uint64_t at) noexcept {
      for (std::size_t k = 0; k < kPerSecond; ++k) {
        if (rose[k] == room) {
          fell[k] = at;
        }
      }
    }
  };

  // What brightens in the same step is one flash, and so is what joins the
  // room's light a tenth of a second into its coming up at the latest.
  static constexpr std::uint64_t kJoins = 12;
  [[nodiscard]] bool together(const Spot& spot, std::uint64_t now) const noexcept {
    return spot.rose[0] == now ||
           (roomUp_ && spot.room != 0 && spot.rose[0] == spot.room && now - spot.room <= kJoins);
  }
  // Whether one more now would be among four within a second, counted with
  // those before it and those to come.
  [[nodiscard]] static bool fourth(const Spot& spot, std::uint64_t now,
                                   const Coming& coming) noexcept {
    for (std::size_t k = 0; k <= coming.count; ++k) {  // How many of the four come after it.
      const std::uint64_t last = k == 0 ? now : now + coming.after[k - 1];
      const std::uint64_t first = k == kPerSecond ? now : spot.rose[kPerSecond - 1 - k];
      if (first != 0 && last - first < kSecond) {
        return true;
      }
    }
    return false;
  }

  // The same of the room's light, whose flashes can be long: each is a rise and
  // a fall, and seven changes within a second are too many also when the first
  // of them is a fall.
  [[nodiscard]] static bool fourthOfRoom(const Spot& spot, std::uint64_t now) noexcept {
    const std::uint64_t ended = spot.fell[kPerSecond - 1];
    return fourth(spot, now, {}) || (ended != 0 && now - ended < kSecondOfFalls);
  }

  template <class Inside>
  [[nodiscard]] static Mask where(Vec2 at, float width, float height, const Inside& inside) noexcept {
    Mask out;
    const float w = width / static_cast<float>(kColumns);
    const float h = height / static_cast<float>(kRows);
    for (int row = 0; row < kRows; ++row) {
      for (int column = 0; column < kColumns; ++column) {
        const float left = static_cast<float>(column) * w;
        const float top = static_cast<float>(row) * h;
        const bool own = at.x >= left && at.x < left + w && at.y >= top && at.y < top + h;
        if (own || inside(left + w * 0.5F, top + h * 0.5F)) {
          out.set(static_cast<std::size_t>(row * kColumns + column));
        }
      }
    }
    return out;
  }

  std::array<Spot, kCells * kSpots> at_{};
  bool roomUp_ = false;
};

// What counts as a flash of one light: it brightens by `by` or more from the
// darkest it has been since it last dimmed by as much. Smaller wavering is
// none, and a slow rise is one.
struct Swing {
  float low = 0.0F;
  float high = 0.0F;
  bool up = false;

  void start(float level) noexcept { *this = {level, level, false}; }

  // Whether a flash would begin with this level.
  [[nodiscard]] bool begins(float level, float by) const noexcept {
    return !up && level >= low + by;
  }

  // Whether `level` may be shown. `let` is asked as a flash begins; refused,
  // the light stays as it was.
  template <class Let>
  [[nodiscard]] bool gate(float level, float by, const Let& let) noexcept {
    if (up) {
      if (level > high) {
        high = level;
      } else if (level <= high - by) {
        up = false;
        low = level;
      }
      return true;
    }
    if (level < low) {
      low = level;
    } else if (level >= low + by) {
      if (!let()) {
        return false;
      }
      up = true;
      high = level;
    }
    return true;
  }
};

}  // namespace pinball::pack
