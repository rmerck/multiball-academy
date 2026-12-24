#pragma once

#include <cstddef>
#include <optional>
#include <string>
#include <string_view>
#include <utility>
#include <vector>

// A small strict JSON reader for table files (docs/TABLES.md). No
// extensions: no comments, no trailing commas, no NaN. Depth and size are
// bounded, so a damaged file is refused rather than trusted.
namespace pinball::pack {

class Json {
 public:
  enum class Type : unsigned char { Null, Bool, Number, String, Array, Object };

  static constexpr std::size_t kMaxBytes = 1U << 20U;
  static constexpr int kMaxDepth = 32;

  [[nodiscard]] static std::optional<Json> parse(std::string_view text);

  [[nodiscard]] Type type() const noexcept { return type_; }
  [[nodiscard]] bool isNull() const noexcept { return type_ == Type::Null; }
  [[nodiscard]] bool isNumber() const noexcept { return type_ == Type::Number; }
  [[nodiscard]] bool isString() const noexcept { return type_ == Type::String; }
  [[nodiscard]] bool isArray() const noexcept { return type_ == Type::Array; }
  [[nodiscard]] bool isObject() const noexcept { return type_ == Type::Object; }

  // Each returns the fallback if the value is of another type.
  [[nodiscard]] double number(double fallback = 0.0) const noexcept {
    return type_ == Type::Number ? number_ : fallback;
  }
  [[nodiscard]] bool boolean(bool fallback = false) const noexcept {
    return type_ == Type::Bool ? bool_ : fallback;
  }
  [[nodiscard]] std::string_view string(std::string_view fallback = {}) const noexcept {
    return type_ == Type::String ? std::string_view(string_) : fallback;
  }
  // Elements of an array; empty otherwise.
  [[nodiscard]] const std::vector<Json>& items() const noexcept { return items_; }
  // Members of an object, in file order; empty otherwise.
  [[nodiscard]] const std::vector<std::pair<std::string, Json>>& members() const noexcept {
    return members_;
  }
  // The member of that name, or a null value.
  [[nodiscard]] const Json& operator[](std::string_view key) const noexcept;

 private:
  friend class JsonReader;
  Type type_ = Type::Null;
  bool bool_ = false;
  double number_ = 0.0;
  std::string string_;
  std::vector<Json> items_;
  std::vector<std::pair<std::string, Json>> members_;
};

}  // namespace pinball::pack
