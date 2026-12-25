#pragma once

#include <array>
#include <bitset>
#include <cstddef>
#include <cstdint>

#include "core/Vec2.hpp"

// How often each place of a table has brightened lately. WCAG 2.3.1 allows
// three flashes a second anywhere, and no place gets more, whatever makes
// them: the room's light (every place), a flasher (the places its glow
// covers), a large effect (the places its picture covers). Without reduce
// motion only; that keeps its own, slower limits.
namespace pinball::pack {

class FlashPlaces {
 public:
  static constexpr int kColumns = 12;
  static constexpr int kRows = 16;
  static constexpr std::size_t kCells = static_cast<std::size_t>(kColumns) * kRows;
  static constexpr std::size_t kPerSecond = 3;
  static constexpr std::uint64_t kSecond = 120;  // Steps.
  using Mask = std::bitset<kCells>;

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

  void reset() noexcept { at_ = {}; }

  // Whether all these places may brighten at this step. `apart`: the steps a
  // large flash also waits for the last large one there (0: it is not large,
  // or the table asks for nothing).
  [[nodiscard]] bool allows(const Mask& places, std::uint64_t step,
                            std::uint64_t apart) const noexcept {
    const std::uint64_t now = step + 1;
    for (std::size_t i = 0; i < kCells; ++i) {
      if (!places[i]) {
        continue;
      }
      const Cell& cell = at_[i];
      // What brightens in the same step is one flash.
      if (cell.rose[0] != now && cell.rose[kPerSecond - 1] != 0 &&
          now - cell.rose[kPerSecond - 1] < kSecond) {
        return false;
      }
      if (apart > 0 && cell.large != 0 && cell.large != now && now - cell.large < apart) {
        return false;
      }
    }
    return true;
  }

  void note(const Mask& places, std::uint64_t step, bool large) noexcept {
    const std::uint64_t now = step + 1;
    for (std::size_t i = 0; i < kCells; ++i) {
      if (!places[i]) {
        continue;
      }
      Cell& cell = at_[i];
      if (large) {
        cell.large = now;
      }
      if (cell.rose[0] == now) {
        continue;
      }
      for (std::size_t k = kPerSecond - 1; k > 0; --k) {
        cell.rose[k] = cell.rose[k - 1];
      }
      cell.rose[0] = now;
    }
  }

 private:
  struct Cell {
    // One more than the step of each of the latest rises, latest first.
    std::array<std::uint64_t, kPerSecond> rose{};
    std::uint64_t large = 0;  // And of the latest large one.
  };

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

  std::array<Cell, kCells> at_{};
};

// What counts as a flash of one light: it brightens by `by` or more from the
// darkest it has been since it last dimmed by as much. Smaller wavering is
// none, and a slow rise is one.
struct Swing {
  float low = 0.0F;
  float high = 0.0F;
  bool up = false;

  void start(float level) noexcept { *this = {level, level, false}; }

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
