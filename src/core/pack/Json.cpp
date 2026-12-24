#include "core/pack/Json.hpp"

#include <charconv>
#include <cstdint>
#include <system_error>

namespace pinball::pack {

const Json& Json::operator[](std::string_view key) const noexcept {
  static const Json kNull;
  for (const auto& [name, value] : members_) {
    if (name == key) {
      return value;
    }
  }
  return kNull;
}

class JsonReader {
 public:
  explicit JsonReader(std::string_view text) : text_(text) {}

  bool document(Json& out) {
    if (!value(out, 0)) {
      return false;
    }
    space();
    return at_ == text_.size();
  }

 private:
  void space() {
    while (at_ < text_.size() && (text_[at_] == ' ' || text_[at_] == '\t' || text_[at_] == '\n' ||
                                  text_[at_] == '\r')) {
      ++at_;
    }
  }
  bool eat(char c) {
    space();
    if (at_ < text_.size() && text_[at_] == c) {
      ++at_;
      return true;
    }
    return false;
  }
  bool word(std::string_view w) {
    if (text_.substr(at_, w.size()) != w) {
      return false;
    }
    at_ += w.size();
    return true;
  }
  bool hex4(std::uint32_t& code) {
    if (at_ + 4 > text_.size()) {
      return false;
    }
    const char* first = text_.data() + at_;
    const auto result = std::from_chars(first, first + 4, code, 16);
    if (result.ec != std::errc{} || result.ptr != first + 4) {
      return false;
    }
    at_ += 4;
    return true;
  }
  static void utf8(std::string& out, std::uint32_t c) {
    if (c < 0x80U) {
      out += static_cast<char>(c);
    } else if (c < 0x800U) {
      out += static_cast<char>(0xC0U | (c >> 6U));
      out += static_cast<char>(0x80U | (c & 0x3FU));
    } else {
      out += static_cast<char>(0xE0U | (c >> 12U));
      out += static_cast<char>(0x80U | ((c >> 6U) & 0x3FU));
      out += static_cast<char>(0x80U | (c & 0x3FU));
    }
  }
  bool string(std::string& out) {
    if (!eat('"')) {
      return false;
    }
    while (at_ < text_.size()) {
      const char c = text_[at_++];
      if (c == '"') {
        return true;
      }
      if (static_cast<unsigned char>(c) < 0x20U) {
        return false;
      }
      if (c != '\\') {
        out += c;
        continue;
      }
      if (at_ >= text_.size()) {
        return false;
      }
      const char e = text_[at_++];
      switch (e) {
        case '"':
        case '\\':
        case '/':
          out += e;
          break;
        case 'b':
          out += '\b';
          break;
        case 'f':
          out += '\f';
          break;
        case 'n':
          out += '\n';
          break;
        case 'r':
          out += '\r';
          break;
        case 't':
          out += '\t';
          break;
        case 'u': {
          std::uint32_t code = 0;
          // Surrogate pairs are not needed by any table file: refused.
          if (!hex4(code) || (code >= 0xD800U && code <= 0xDFFFU)) {
            return false;
          }
          utf8(out, code);
          break;
        }
        default:
          return false;
      }
    }
    return false;
  }
  bool digits() {
    const std::size_t start = at_;
    while (at_ < text_.size() && text_[at_] >= '0' && text_[at_] <= '9') {
      ++at_;
    }
    return at_ > start;
  }
  bool number(double& out) {
    const std::size_t start = at_;
    if (at_ < text_.size() && text_[at_] == '-') {
      ++at_;
    }
    if (at_ < text_.size() && text_[at_] == '0') {
      ++at_;
    } else if (!digits()) {
      return false;
    }
    if (at_ < text_.size() && text_[at_] == '.') {
      ++at_;
      if (!digits()) {
        return false;
      }
    }
    if (at_ < text_.size() && (text_[at_] == 'e' || text_[at_] == 'E')) {
      ++at_;
      if (at_ < text_.size() && (text_[at_] == '+' || text_[at_] == '-')) {
        ++at_;
      }
      if (!digits()) {
        return false;
      }
    }
    // from_chars for doubles is missing from some standard libraries the
    // game is built with, and the locale must not matter: work it out here.
    double sign = 1.0;
    double value = 0.0;
    std::size_t i = start;
    if (text_[i] == '-') {
      sign = -1.0;
      ++i;
    }
    for (; i < at_ && text_[i] >= '0' && text_[i] <= '9'; ++i) {
      value = value * 10.0 + (text_[i] - '0');
    }
    if (i < at_ && text_[i] == '.') {
      double scale = 1.0;
      for (++i; i < at_ && text_[i] >= '0' && text_[i] <= '9'; ++i) {
        value = value * 10.0 + (text_[i] - '0');
        scale *= 10.0;
      }
      value /= scale;
    }
    if (i < at_) {
      ++i;
      const bool down = text_[i] == '-';
      if (text_[i] == '+' || text_[i] == '-') {
        ++i;
      }
      int exponent = 0;
      for (; i < at_; ++i) {
        exponent = exponent * 10 + (text_[i] - '0');
        if (exponent > 300) {
          return false;
        }
      }
      for (int k = 0; k < exponent; ++k) {
        value = down ? value / 10.0 : value * 10.0;
      }
    }
    out = sign * value;
    return out >= -1.0e300 && out <= 1.0e300;
  }
  bool value(Json& out, int depth) {
    if (depth > Json::kMaxDepth) {
      return false;
    }
    space();
    if (at_ >= text_.size()) {
      return false;
    }
    const char c = text_[at_];
    if (c == '{') {
      ++at_;
      out.type_ = Json::Type::Object;
      if (eat('}')) {
        return true;
      }
      do {
        std::string key;
        Json member;
        space();
        if (!string(key) || !eat(':') || !value(member, depth + 1) || !out[key].isNull()) {
          return false;  // Also a key given twice.
        }
        out.members_.emplace_back(std::move(key), std::move(member));
      } while (eat(','));
      return eat('}');
    }
    if (c == '[') {
      ++at_;
      out.type_ = Json::Type::Array;
      if (eat(']')) {
        return true;
      }
      do {
        Json item;
        if (!value(item, depth + 1)) {
          return false;
        }
        out.items_.push_back(std::move(item));
      } while (eat(','));
      return eat(']');
    }
    if (c == '"') {
      out.type_ = Json::Type::String;
      return string(out.string_);
    }
    if (word("true")) {
      out.type_ = Json::Type::Bool;
      out.bool_ = true;
      return true;
    }
    if (word("false")) {
      out.type_ = Json::Type::Bool;
      return true;
    }
    if (word("null")) {
      return true;
    }
    out.type_ = Json::Type::Number;
    return number(out.number_);
  }

  std::string_view text_;
  std::size_t at_ = 0;
};

std::optional<Json> Json::parse(std::string_view text) {
  if (text.size() > kMaxBytes) {
    return std::nullopt;
  }
  Json root;
  if (!JsonReader(text).document(root)) {
    return std::nullopt;
  }
  return root;
}

}  // namespace pinball::pack
