#pragma once

#include <string>
#include <string_view>
#include <utility>

#include "core/pack/Json.hpp"
#include "core/pack/TableSpec.hpp"

// Reading a table file's fields: shared by TableSpec.cpp and ShowSpec.cpp.
namespace pinball::pack {

// Coordinates and sizes a table may use, in table units.
constexpr double kMaxCoordinate = 100000.0;

// Reads fields, remembering the first thing wrong. Everything after a fault
// reads as zero, and the table is refused at the end.
struct Reader {
  std::string& error;

  void fail(std::string what) {
    if (error.empty()) {
      error = std::move(what);
    }
  }
  float number(const Json& v, std::string_view what, double low, double high) {
    if (!v.isNumber() || !(v.number() >= low) || !(v.number() <= high)) {
      fail(std::string(what) + ": not a number in range");
      return static_cast<float>(low);
    }
    return static_cast<float>(v.number());
  }
  float optional(const Json& v, std::string_view what, double fallback, double low, double high) {
    return v.isNull() ? static_cast<float>(fallback) : number(v, what, low, high);
  }
  int integer(const Json& v, std::string_view what, int fallback, int low, int high) {
    return static_cast<int>(optional(v, what, fallback, low, high));
  }
  Vec2 point(const Json& v, std::string_view what) {
    if (!v.isArray() || v.items().size() != 2) {
      fail(std::string(what) + ": not an [x, y] pair");
      return {};
    }
    return {number(v.items()[0], what, -kMaxCoordinate, kMaxCoordinate),
            number(v.items()[1], what, -kMaxCoordinate, kMaxCoordinate)};
  }
  std::string text(const Json& v, std::string_view what, bool required = true) {
    if (v.isNull() && !required) {
      return {};
    }
    if (!v.isString() || v.string().empty() || v.string().size() > 128) {
      fail(std::string(what) + ": not a name");
      return {};
    }
    return std::string(v.string());
  }
  Motion motion(const Json& v) {
    Motion m;
    if (v.isNull()) {
      return m;
    }
    const std::string_view type = v["type"].string();
    if (type == "spin") {
      m.type = Motion::Type::Spin;
      m.pivot = point(v["pivot"], "motion.pivot");
      m.speed = number(v["speed"], "motion.speed", -3600.0, 3600.0);
    } else if (type == "swing") {
      m.type = Motion::Type::Swing;
      m.pivot = point(v["pivot"], "motion.pivot");
      m.from = number(v["from"], "motion.from", -360.0, 360.0);
      m.to = number(v["to"], "motion.to", -360.0, 360.0);
      m.period = number(v["period"], "motion.period", 0.1, 600.0);
    } else if (type == "slide") {
      m.type = Motion::Type::Slide;
      m.offset = point(v["offset"], "motion.offset");
      m.period = number(v["period"], "motion.period", 0.1, 600.0);
    } else {
      fail("motion.type: not spin, swing or slide");
    }
    return m;
  }
};

}  // namespace pinball::pack
