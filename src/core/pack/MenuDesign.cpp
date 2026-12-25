#include "core/pack/MenuDesign.hpp"

#include <algorithm>
#include <cmath>
#include <cstddef>

#include "core/pack/Json.hpp"

namespace pinball::pack {

namespace {

float number(const Json& j, float fallback = 0.0F) {
  return static_cast<float>(j.number(static_cast<double>(fallback)));
}

screen::Rect rect(const Json& j) {
  const auto& v = j.items();
  if (v.size() < 4) {
    return {};
  }
  return {number(v[0]), number(v[1]), number(v[2]), number(v[3])};
}

std::uint8_t byte(const Json& j) {
  return static_cast<std::uint8_t>(std::clamp(j.number(), 0.0, 255.0));
}

template <std::size_t N>
void parts(const Json& j, std::array<float, N>& out) {
  for (std::size_t i = 0; i < N && i < j.items().size(); ++i) {
    out[i] = number(j.items()[i]);
  }
}

MenuText text(const Json& j) {
  MenuText out;
  const auto& v = j.items();
  if (v.size() < 12) {
    return out;
  }
  out.rect = rect(j);
  out.font = v[4].string();
  out.size = number(v[5], 12.0F);
  out.align = v[6].string() == "left" ? 0 : v[6].string() == "right" ? 2 : 1;
  out.wrap = v[7].number() != 0.0;
  out.colour = {byte(v[8]), byte(v[9]), byte(v[10])};
  out.words = v[11].string();
  out.lineHeight = v.size() > 12 ? number(v[12]) : out.size * 1.25F;
  return out;
}

MenuElement element(const Json& j) {
  MenuElement out;
  out.id = j["i"].string();
  out.kind = j["k"].string();
  out.picture = j["a"].string();
  for (const auto& [state, file] : j["s"].members()) {
    out.states.emplace(state, file.string());
  }
  out.rect = rect(j["r"]);
  out.touch = j["h"].isNull() ? out.rect : rect(j["h"]);
  out.order = static_cast<int>(j["o"].number(-1.0));
  out.state = j["d"].string();
  out.visibleWhen = j["v"].string();
  out.frame = static_cast<int>(j["f"].number());
  out.table = j["table"].string();
  out.dim = number(j["dim"], 1.0F);
  parts(j["slot"], out.slot);
  parts(j["inner"], out.inner);
  const Json& rgba = j["rgba"];
  for (std::size_t i = 0; i < 4 && i < rgba.items().size(); ++i) {
    out.rgba[i] = byte(rgba.items()[i]);
  }
  out.veil = number(j["veil"]);
  out.say = j["say"].string();
  out.sayOn = j["sayon"].string();
  for (std::size_t i = 0; i < 3 && i < j["on"].items().size(); ++i) {
    out.colourOn[i] = byte(j["on"].items()[i]);
  }
  out.one = j["one"].string();
  out.sayOne = j["say1"].string();
  out.saySaved = j["saysaved"].string();
  out.alone = rect(j["w"]);
  out.pill = rect(j["pill"]);
  out.clip = rect(j["clip"]);
  out.fade = number(j["fade"], 0.0F);
  for (const Json& r : j["wt"].items()) {
    out.aloneTexts.push_back(rect(r));
  }
  for (std::size_t i = 0; i < out.stem.size() && i < j["stem"].items().size(); ++i) {
    out.stem[i] = static_cast<float>(j["stem"].items()[i].number());
  }
  for (const Json& words : j["two"].items()) {
    out.two.emplace_back(words.string());
  }
  for (const Json& f : j["frames"].items()) {
    const auto& v = f.items();
    if (v.size() != 10) {
      continue;
    }
    MenuFrame frame;
    frame.rect = {number(v[0]), number(v[1]), number(v[2]), number(v[3])};
    frame.colour = {byte(v[4]), byte(v[5]), byte(v[6])};
    frame.opacity = number(v[7]);
    frame.width = number(v[8]);
    frame.radius = number(v[9]);
    out.frames.push_back(frame);
  }
  for (const Json& r : j["cut"].items()) {
    out.cut.push_back(rect(r));
  }
  for (const auto& [state, words] : j["labels"].members()) {
    out.labels.emplace(state, words.string());
  }
  for (const auto& [count, x] : j["xs"].members()) {
    out.xByCount.emplace(count, number(x));
  }
  out.spin = number(j["spin"]);
  for (std::size_t i = 0; i < 3 && i < j["shade"].items().size(); ++i) {
    out.shade[i] = byte(j["shade"].items()[i]);
  }
  out.baked = j["baked"].boolean();
  const Json& x = j["x"];
  out.action = {std::string(x["type"].string()),    std::string(x["target"].string()),
                std::string(x["tableId"].string()), std::string(x["key"].string()),
                std::string(x["command"].string()), std::string(x["result"].string()),
                std::string(x["url"].string()),     static_cast<int>(x["delta"].number())};
  for (const Json& t : j["t"].items()) {
    out.texts.push_back(text(t));
  }
  return out;
}

// The design's reference screens.
constexpr std::array<MenuReference, 11> kTouch{{
    {"iphone_se", 375.0F, 667.0F},
    {"iphone_15", 393.0F, 852.0F},
    {"iphone_16_pro", 402.0F, 874.0F},
    {"iphone_16_pro_max", 440.0F, 956.0F},
    {"iphone_duo_outer", 466.0F, 678.0F},
    {"iphone_duo_inner", 951.0F, 669.0F},
    {"ipad_11_portrait", 834.0F, 1194.0F},
    {"ipad_11_landscape", 1194.0F, 834.0F},
    {"ipad_13_portrait", 1024.0F, 1366.0F},
    {"ipad_13_landscape", 1366.0F, 1024.0F},
    {"ipad_split_view", 507.0F, 1024.0F},
}};
constexpr MenuReference kDesktop{"desktop_mac_linux", 1280.0F, 960.0F};

}  // namespace

std::optional<MenuDevice> parseMenuDevice(std::string_view json) {
  const auto parsed = Json::parse(json);
  if (!parsed || !parsed->isObject()) {
    return std::nullopt;
  }
  MenuDevice out;
  for (const auto& [name, page] : parsed->members()) {
    MenuPage& into = out.pages[name];
    into.music = page["music"].string();
    into.stage = rect(page["stage"]);
    if (const auto& d = page["dots"].items(); d.size() >= 9) {
      into.dots = {number(d[0]),
                   number(d[1]),
                   number(d[2]),
                   number(d[3]),
                   {number(d[4]), number(d[5]), number(d[6]), number(d[7])},
                   number(d[8])};
    }
    if (const auto& t = page["tabs"].items(); t.size() >= 19) {
      const auto at = [&t](std::size_t i) {
        return screen::Rect{number(t[i]), number(t[i + 1]), number(t[i + 2]), number(t[i + 3])};
      };
      into.tabs = {at(0), at(4), at(8), at(12), number(t[16]), number(t[17]), number(t[18]), {}};
      for (std::size_t i = 0; i < 2 && i < page["say"].items().size(); ++i) {
        into.tabs.say[i] = page["say"].items()[i].string();
      }
    }
    for (const Json& e : page["elements"].items()) {
      into.elements.push_back(element(e));
    }
  }
  const auto title = out.pages.find(std::string_view("title"));
  if (title == out.pages.end() || title->second.elements.empty()) {
    return std::nullopt;
  }
  // The first is the backdrop, which is the whole screen.
  out.width = title->second.elements.front().rect.w;
  out.height = title->second.elements.front().rect.h;
  if (out.width <= 0.0F || out.height <= 0.0F) {
    return std::nullopt;
  }
  return out;
}

MenuReference menuReference(const screen::Surface& surface, screen::Idiom idiom) noexcept {
  if (idiom == screen::Idiom::Desktop) {
    return kDesktop;
  }
  MenuReference best = kTouch.front();
  float closest = 1.0e9F;
  for (const MenuReference& r : kTouch) {
    // Shape counts for most; size tells a phone from a tablet.
    const float shape = std::abs(std::log((surface.width / std::max(1.0F, surface.height)) /
                                          (r.width / r.height)));
    const float size = std::abs(std::log(std::max(1.0F, surface.width) / r.width));
    const float off = 3.0F * shape + size;
    if (off < closest) {
      closest = off;
      best = r;
    }
  }
  return best;
}

MenuFit menuFit(const screen::Surface& surface, const MenuReference& on) noexcept {
  MenuFit out;
  out.scale = std::max(0.01F, std::min(surface.width / on.width, surface.height / on.height));
  out.x = (surface.width - on.width * out.scale) * 0.5F;
  out.y = (surface.height - on.height * out.scale) * 0.5F;
  return out;
}

}  // namespace pinball::pack
