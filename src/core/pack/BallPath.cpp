#include "core/pack/BallPath.hpp"

#include <algorithm>
#include <charconv>
#include <cmath>

#include "core/pack/Reader.hpp"

namespace pinball::pack {

namespace {

float between(float a, float b, float u) noexcept { return a + (b - a) * u; }

// "#RRGGBB".
Tone tone(Reader& r, const Json& v, std::string_view what) {
  const std::string_view hex = v.string();
  std::uint32_t value = 0;
  if (hex.size() == 7 && hex.front() == '#') {
    const auto [end, failed] = std::from_chars(hex.data() + 1, hex.data() + hex.size(), value, 16);
    if (failed == std::errc() && end == hex.data() + hex.size()) {
      return {static_cast<std::uint8_t>(value >> 16U), static_cast<std::uint8_t>(value >> 8U),
              static_cast<std::uint8_t>(value)};
    }
  }
  r.fail(std::string(what) + ": not a colour");
  return {};
}

BallVisuals readVisuals(Reader& r, const Json& v) {
  BallVisuals out;
  if (v.isNull()) {
    return out;
  }
  out.present = true;
  const auto number = [&](std::string_view key, double fallback, double most) {
    return r.optional(v[key], key, fallback, 0.0, most);
  };
  const auto point = [&](std::string_view key) {
    return v[key].isNull() ? Vec2{} : r.point(v[key], key);
  };
  out.contrastRim = number("darkContrastRimPx", 0.0, 20.0);
  out.shadowOffset = point("shadowOffsetUnits");
  out.shadowAlpha = number("shadowAlpha", 0.0, 1.0);
  out.shadowBlur = number("shadowBlurUnits", 0.0, 100.0);
  out.elevatedScale = number("elevatedScale", 1.0, 4.0);
  out.elevatedShadowOffset = v["elevatedShadowOffsetUnits"].isNull()
                                 ? out.shadowOffset
                                 : point("elevatedShadowOffsetUnits");
  out.elevatedShadowAlpha = number("elevatedShadowAlpha", static_cast<double>(out.shadowAlpha), 1.0);
  out.elevatedShadowBlur = number("elevatedShadowBlurUnits", static_cast<double>(out.shadowBlur), 100.0);
  out.elevatedHighlightLift = number("elevatedHighlightLift", 0.0, 1.0);
  out.belowDeckMinScale = number("belowDeckMinScale", 1.0, 4.0);
  out.belowDeckShadowAlpha = number("belowDeckShadowAlpha", 0.0, 1.0);
  return out;
}

void readRail(Reader& r, const Json& v, Element& e) {
  if (const Json& z = v["pathZ"]; !z.isNull()) {
    for (const Json& each : z.items()) {
      e.pathZ.push_back(r.number(each, "rail.pathZ", -0.45, 1.0));
    }
    if (e.pathZ.size() != e.points.size()) {
      r.fail("rail '" + e.id + "': pathZ and points differ in length");
      e.pathZ.clear();
    }
  }
  for (const Json& c : v["coveredSegments"].items()) {
    Covered out;
    const int last = static_cast<int>(e.points.size()) - 1;
    out.from = r.integer(c["fromIndex"], "covered.fromIndex", 0, 0, last);
    out.to = r.integer(c["toIndex"], "covered.toIndex", last, out.from, last);
    if (!c["ballTint"].isNull()) {
      out.tint = tone(r, c["ballTint"], "covered.ballTint");
      out.mix = r.optional(c["ballTintMix"], "covered.ballTintMix", 0.0, 0.0, 1.0);
    }
    out.brightness = r.optional(c["brightnessMul"], "covered.brightnessMul", 1.0, 0.0, 4.0);
    e.covered.push_back(out);
  }
}

}  // namespace

float sizeAt(const BallVisuals& v, float z) noexcept {
  return z >= 0.0F ? between(1.0F, v.elevatedScale, std::min(z, 1.0F))
                   : between(1.0F, v.belowDeckMinScale, std::min(-z / kBelowDeck, 1.0F));
}

BallShadow shadowAt(const BallVisuals& v, float z) noexcept {
  if (z < 0.0F) {
    const float d = std::min(-z / kBelowDeck, 1.0F);
    return {v.shadowOffset, between(v.shadowAlpha, v.belowDeckShadowAlpha, d), v.shadowBlur};
  }
  const float u = std::min(z, 1.0F);
  return {{between(v.shadowOffset.x, v.elevatedShadowOffset.x, u),
           between(v.shadowOffset.y, v.elevatedShadowOffset.y, u)},
          between(v.shadowAlpha, v.elevatedShadowAlpha, u),
          between(v.shadowBlur, v.elevatedShadowBlur, u)};
}

float highlightAt(const BallVisuals& v, float z) noexcept {
  return v.elevatedHighlightLift * std::clamp(z, 0.0F, 1.0F);
}

void readBallPath(const Json& doc, TableSpec& spec, std::string& error) {
  Reader r{error};
  spec.visuals = readVisuals(r, doc["presentation"]["ballVisuals"]);
  const auto& list = doc["elements"].items();
  for (std::size_t i = 0; i < spec.elements.size() && i < list.size(); ++i) {
    if (spec.elements[i].kind == Element::Kind::Rail) {
      readRail(r, list[i], spec.elements[i]);
    }
  }
}

}  // namespace pinball::pack
