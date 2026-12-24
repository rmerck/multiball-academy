#pragma once

#include <array>
#include <bit>
#include <cmath>
#include <cstddef>
#include <cstdint>
#include <map>
#include <span>
#include <string>
#include <type_traits>
#include <vector>

// Writes a game in progress to bytes, or reads it back: the same calls in the
// same order do both. A read that runs short, or meets a number no game can
// hold, fails and leaves zeros behind it.
namespace pinball::pack {

class Archive {
 public:
  Archive() = default;  // Writing.
  explicit Archive(std::span<const std::uint8_t> bytes) : in_(bytes), reading_(true) {}

  [[nodiscard]] bool reading() const noexcept { return reading_; }
  [[nodiscard]] bool ok() const noexcept { return ok_; }
  [[nodiscard]] bool finished() const noexcept { return ok_ && at_ == in_.size(); }
  [[nodiscard]] std::vector<std::uint8_t>& bytes() noexcept { return out_; }
  void fail() noexcept { ok_ = false; }

  template <typename T>
    requires std::is_integral_v<T> || std::is_enum_v<T>
  void operator()(T& value) {
    auto wide = static_cast<std::uint64_t>(value);
    number(wide);
    if constexpr (std::is_same_v<T, bool>) {
      if (wide > 1) {
        fail();
      }
      value = wide == 1;
    } else {
      value = static_cast<T>(wide);
    }
  }
  void operator()(double& value) {
    auto bits = std::bit_cast<std::uint64_t>(value);
    number(bits);
    value = std::bit_cast<double>(bits);
    if (!std::isfinite(value)) {
      fail();
      value = 0.0;
    }
  }
  void operator()(float& value) {
    double wide = static_cast<double>(value);
    (*this)(wide);
    value = static_cast<float>(wide);
  }
  void operator()(std::string& text) {
    text.resize(size(text.size(), 200));
    for (char& c : text) {
      (*this)(c);
    }
  }
  // The number of items in a list that may be `most` long.
  [[nodiscard]] std::size_t size(std::size_t now, std::size_t most) {
    auto n = static_cast<std::uint64_t>(now);
    number(n);
    if (n > most) {
      fail();
      return 0;
    }
    return static_cast<std::size_t>(n);
  }
  template <typename T, std::size_t N>
  void operator()(std::array<T, N>& items) {
    for (T& item : items) {
      (*this)(item);
    }
  }
  // A list the table fixes the length of.
  template <typename T>
  void fixed(std::vector<T>& items) {
    if (size(items.size(), items.size()) != items.size()) {
      fail();
      return;
    }
    for (std::size_t i = 0; i < items.size(); ++i) {
      T item = items[i];
      (*this)(item);
      items[i] = item;
    }
  }

 private:
  // Seven bits a byte, low ones first.
  void number(std::uint64_t& value) {
    if (!reading_) {
      std::uint64_t rest = value;
      do {
        const auto low = static_cast<std::uint8_t>(rest & 0x7FU);
        rest >>= 7U;
        out_.push_back(static_cast<std::uint8_t>(low | (rest != 0 ? 0x80U : 0U)));
      } while (rest != 0);
      return;
    }
    value = 0;
    for (unsigned shift = 0; ok_ && shift < 64; shift += 7) {
      if (at_ >= in_.size()) {
        break;
      }
      const std::uint8_t byte = in_[at_++];
      value |= static_cast<std::uint64_t>(byte & 0x7FU) << shift;
      if ((byte & 0x80U) == 0) {
        return;
      }
    }
    fail();
    value = 0;
  }

  std::span<const std::uint8_t> in_;
  std::vector<std::uint8_t> out_;
  std::size_t at_ = 0;
  bool reading_ = false;
  bool ok_ = true;
};

}  // namespace pinball::pack
