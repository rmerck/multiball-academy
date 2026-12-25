#pragma once

#include <algorithm>
#include <cstddef>
#include <limits>
#include <span>
#include <string>
#include <string_view>
#include <vector>

// The design's balanced line breaking (wrap_balanced() in
// tools/art/interface/menu_builder.py): never more lines than filling each in
// turn would make, the lines as even as they can be, and against a word left
// alone at the end or a line ending on AND, FOR, THE, TO or OF.
namespace pinball::pack {

// Whether a word, in either case and without a comma after it, is one a line
// had better not end on.
[[nodiscard]] inline bool dangles(std::string_view word) noexcept {
  while (!word.empty() && (word.back() == ',' || word.back() == ';' || word.back() == ':')) {
    word.remove_suffix(1);
  }
  const auto is = [word](std::string_view other) {
    return std::ranges::equal(word, other, [](char a, char b) {
      return (a >= 'a' && a <= 'z' ? a - 'a' + 'A' : a) == b;
    });
  };
  return is("AND") || is("FOR") || is("THE") || is("TO") || is("OF");
}

// The lines of one paragraph. `measure(line)` is a line's width, and `width`
// the most it may have. A word wider than that stands alone, uncut.
template <class Measure>
[[nodiscard]] std::vector<std::string> balanceLines(std::span<const std::string_view> words,
                                                    float width, const Measure& measure) {
  const std::size_t n = words.size();
  const auto joined = [&words](std::size_t from, std::size_t to) {
    std::string line(words[from]);
    for (std::size_t i = from + 1; i < to; ++i) {
      line += ' ';
      line += words[i];
    }
    return line;
  };
  std::size_t lines = n == 0 ? 0 : 1;
  for (std::size_t i = 1, from = 0; i < n; ++i) {
    if (measure(joined(from, i + 1)) > width) {
      ++lines;
      from = i;
    }
  }
  if (lines <= 1) {
    return {n == 0 ? std::string() : joined(0, n)};
  }
  // cost[i][r]: the least for the words from i on in r lines.
  constexpr double kNever = std::numeric_limits<double>::infinity();
  std::vector<double> cost((n + 1) * (lines + 1), kNever);
  std::vector<std::size_t> next((n + 1) * (lines + 1), 0);
  const auto at = [lines](std::size_t i, std::size_t r) { return i * (lines + 1) + r; };
  cost[at(n, 0)] = 0.0;
  for (std::size_t i = n; i-- > 0;) {
    for (std::size_t j = i + 1; j <= n; ++j) {
      const float wide = measure(joined(i, j));
      if (wide > width && j > i + 1) {
        break;
      }
      const double slack = std::max(0.0, static_cast<double>(width - wide)) /
                           std::max(1.0, static_cast<double>(width));
      double here = 0.0;
      if (j == n) {
        here = slack * slack * (slack > 0.62 ? 2.6 : 0.45);
        here += j - i == 1 && slack > 0.45 ? 1.8 : 0.0;
      } else {
        here = slack * slack * 1.4 + (dangles(words[j - 1]) ? 0.55 : 0.0);
        const char last = words[j - 1].empty() ? ' ' : words[j - 1].back();
        here *= last == '.' || last == '!' || last == '?' ? 0.58 : 1.0;
      }
      for (std::size_t r = 1; r <= lines; ++r) {
        if (const double total = here + cost[at(j, r - 1)]; total < cost[at(i, r)]) {
          cost[at(i, r)] = total;
          next[at(i, r)] = j;
        }
      }
    }
  }
  std::size_t r = 1;
  for (std::size_t other = 2; other <= lines; ++other) {
    if (cost[at(0, other)] < cost[at(0, r)]) {
      r = other;
    }
  }
  std::vector<std::string> out;
  for (std::size_t i = 0; i < n && r > 0; --r) {
    const std::size_t j = std::max(next[at(i, r)], i + 1);
    out.push_back(joined(i, j));
    i = j;
  }
  return out;
}

}  // namespace pinball::pack
