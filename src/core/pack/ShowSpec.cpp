#include "core/pack/ShowSpec.hpp"

#include "core/pack/BoardScene.hpp"

#include <algorithm>
#include <charconv>
#include <cmath>
#include <numeric>
#include <string_view>
#include <utility>

#include "core/LightShow.hpp"
#include "core/pack/Json.hpp"
#include "core/pack/Reader.hpp"

namespace pinball::pack {

Tone tintedFx(Tone colour, Tone pixel) noexcept {
  const float light = (0.299F * static_cast<float>(pixel.red) +
                       0.587F * static_cast<float>(pixel.green) +
                       0.114F * static_cast<float>(pixel.blue)) /
                      255.0F;
  const float hot = std::clamp((light - 0.72F) / 0.28F, 0.0F, 1.0F);
  const auto one = [&](std::uint8_t c) {
    const float v = light * static_cast<float>(c) * 1.35F * (1.0F - hot * 0.65F) +
                    255.0F * hot * 0.65F;
    return static_cast<std::uint8_t>(std::clamp(v, 0.0F, 255.0F));
  };
  return {one(colour.red), one(colour.green), one(colour.blue)};
}

float eased(Ease ease, float u) noexcept {
  u = std::clamp(u, 0.0F, 1.0F);
  const float left = 1.0F - u;
  switch (ease) {
    case Ease::Linear:
      return u;
    case Ease::Step:
      return u >= 1.0F ? 1.0F : 0.0F;
    case Ease::In:
      return u * u;
    case Ease::Out:
    case Ease::OutQuad:
      return 1.0F - left * left;
    case Ease::InOut:
      return u * u * (3.0F - 2.0F * u);
    case Ease::InOutSine:
      return 0.5F - 0.5F * std::cos(3.14159265F * u);
    case Ease::OutCubic:
      return 1.0F - left * left * left;
    case Ease::OutBack:
      return 1.0F - 2.70158F * left * left * left + 1.70158F * left * left;
    case Ease::InOutQuad:
      return u < 0.5F ? 2.0F * u * u : 1.0F - 2.0F * left * left;
    case Ease::InCubic:
      return u * u * u;
    case Ease::InOutCubic:
      return u < 0.5F ? 4.0F * u * u * u : 1.0F - 4.0F * left * left * left;
    case Ease::OutQuart:
      return 1.0F - left * left * left * left;
    case Ease::InQuart:
      return u * u * u * u;
    case Ease::InSine:
      return 1.0F - std::cos(1.57079633F * u);
    case Ease::OutSine:
      return std::sin(1.57079633F * u);
    case Ease::Elastic:
      return u <= 0.0F || u >= 1.0F
                 ? u
                 : std::pow(2.0F, -10.0F * u) * std::sin((u * 10.0F - 0.75F) * 2.09439510F) + 1.0F;
  }
  return u;
}

namespace {

// The board's transitions, in BoardTransition's order.
constexpr std::array<std::string_view, kBoardTransitions> kBoardMotions{
    "wipe_left", "zoom_slam", "iris_burst", "vertical_flip", "fade"};

constexpr double kLongest = 600.0;  // Seconds.
constexpr double kFar = 100000.0;

struct ShowReader {
  Reader r;
  TableSpec& spec;
  std::vector<std::pair<std::string, std::vector<std::uint16_t>>> groups;
  std::vector<std::pair<std::string, std::vector<std::uint16_t>>> aliases;

  void warn(std::string what) {
    if (spec.warnings.size() < 64) {
      spec.warnings.push_back(std::move(what));
    }
  }

  Tone rgb(const Json& v, const std::string& what) {
    if (!v.isArray() || v.items().size() != 3) {
      r.fail(what + ": not [red, green, blue]");
      return {};
    }
    const auto part = [&](std::size_t i) {
      return static_cast<std::uint8_t>(r.number(v.items()[i], what, 0.0, 255.0));
    };
    return {part(0), part(1), part(2)};
  }

  // A name from the table's "colors", or [red, green, blue].
  Tone colour(const Json& v, const std::string& what) {
    if (!v.isString()) {
      return rgb(v, what);
    }
    const auto it =
        std::ranges::find(spec.colours, v.string(), &std::pair<std::string, Tone>::first);
    if (it == spec.colours.end()) {
      r.fail(what + ": no colour called " + std::string(v.string()));
      return {};
    }
    return it->second;
  }

  Ease ease(const Json& v, Ease fallback) {
    if (v.isNull()) {
      return fallback;
    }
    // In enum Ease's own order.
    static constexpr std::array<std::string_view, 14> kNames{
        "linear",        "step",        "in",           "out",           "inout",
        "easeInOutSine", "easeOutQuad", "easeOutCubic", "easeInOutQuad", "easeInCubic",
        "easeInOutCubic", "easeOutQuart", "easeOutElastic", "easeOutBack"};
    if (v.string() == "easeInQuad") {
      return Ease::In;
    }
    const auto it = std::ranges::find(kNames, v.string());
    if (it == kNames.end()) {
      r.fail("no ease called " + std::string(v.string()));
      return fallback;
    }
    return static_cast<Ease>(it - kNames.begin());
  }

  // Times within the show, never running backwards.
  float time(const Json& v, const std::string& what, float length, float& last) {
    const float t = r.number(v, what + " time", 0.0, kLongest);
    if (t > length + 1.0e-4F || t < last) {
      r.fail(what + ": times must run forwards and end with the show");
    }
    last = t;
    return t;
  }

  // [[time, value], ...]
  std::vector<Key> curve(const Json& v, const std::string& what, float length, double low,
                         double high) {
    std::vector<Key> out;
    float last = 0.0F;
    if (!v.isArray() || v.items().empty() || v.items().size() > kMaxKeys) {
      r.fail(what + ": not a list of [time, value]");
      return out;
    }
    for (const Json& k : v.items()) {
      if (!k.isArray() || k.items().size() != 2) {
        r.fail(what + ": not a list of [time, value]");
        break;
      }
      const float t = time(k.items()[0], what, length, last);
      out.push_back({t, r.number(k.items()[1], what, low, high)});
    }
    return out;
  }

  // A number, or [from, to] over the track.
  Key range(const Json& v, const std::string& what, double fallback, double low, double high) {
    if (v.isArray() && v.items().size() == 2) {
      return {r.number(v.items()[0], what, low, high), r.number(v.items()[1], what, low, high)};
    }
    const float one = r.optional(v, what, fallback, low, high);
    return {one, one};
  }

  // ---------------------------------------------------------------- lamps
  static bool matches(std::string_view pattern, std::string_view id) noexcept {
    const std::size_t star = pattern.find('*');
    if (star == std::string_view::npos) {
      return pattern == id;
    }
    if (!id.starts_with(pattern.substr(0, star))) {
      return false;
    }
    const std::string_view rest = pattern.substr(star + 1);
    for (std::size_t at = star; at <= id.size(); ++at) {
      if (matches(rest, id.substr(at))) {
        return true;
      }
    }
    return false;
  }

  [[nodiscard]] bool flasher(std::size_t lamp) const noexcept {
    return spec.lamps[lamp].id.starts_with("flasher_");
  }

  // `flashers` says which of the two "all" means.
  void addLamps(std::string_view name, bool flashers, std::vector<std::uint16_t>& into) {
    const auto add = [&into](std::size_t lamp) {
      const auto value = static_cast<std::uint16_t>(lamp);
      if (std::ranges::find(into, value) == into.end()) {
        into.push_back(value);
      }
    };
    if (const int found = spec.findLamp(name); found >= 0) {
      add(static_cast<std::size_t>(found));
      return;
    }
    if (name == "all") {
      for (std::size_t i = 0; i < spec.lamps.size(); ++i) {
        if (flasher(i) == flashers) {
          add(i);
        }
      }
      return;
    }
    // "group:shot_arrows" or "shot_arrows".
    const std::size_t colon = name.find(':');
    const std::string_view bare = colon == std::string_view::npos ? name : name.substr(colon + 1);
    const auto group = std::ranges::find(
        groups, bare, &std::pair<std::string, std::vector<std::uint16_t>>::first);
    if (group != groups.end()) {
      for (const std::uint16_t lamp : group->second) {
        add(lamp);
      }
      return;
    }
    bool any = false;
    for (std::size_t i = 0; i < spec.lamps.size(); ++i) {
      if (matches(bare, spec.lamps[i].id)) {
        add(i);
        any = true;
      }
    }
    if (!any) {
      r.fail("no lamp or group called " + std::string(name));
    }
  }

  std::vector<std::uint16_t> lamps(const Json& v, bool flashers) {
    std::vector<std::uint16_t> out;
    if (v.isString()) {
      addLamps(v.string(), flashers, out);
    } else if (v.isArray() && !v.items().empty() && v.items().size() <= kMaxElements) {
      for (const Json& item : v.items()) {
        addLamps(r.text(item, "lamps"), flashers, out);
      }
    } else {
      r.fail("lamps: not a name or a list of names");
    }
    return out;
  }

  // `carries`: a lamp keeps a key's colour until another is named; the room's
  // light lets it go, as the design has it.
  std::vector<LampKey> lampKeys(const Json& v, float length, bool withColour, bool carries) {
    std::vector<LampKey> out;
    if (!v.isArray() || v.items().empty() || v.items().size() > kMaxKeys) {
      r.fail("keys: not a list of [time, level]");
      return out;
    }
    float last = 0.0F;
    for (const Json& k : v.items()) {
      const std::size_t n = k.items().size();
      if (!k.isArray() || n < 2 || n > (withColour ? 3U : 2U)) {
        r.fail("a key is [time, level] or [time, level, colour]");
        return out;
      }
      LampKey key;
      key.t = time(k.items()[0], "key", length, last);
      key.level = r.number(k.items()[1], "key level", 0.0, 1.0);
      if (n == 3) {
        key.coloured = true;
        key.colour = colour(k.items()[2], "key colour");
      } else if (carries && !out.empty()) {
        key.coloured = out.back().coloured;  // A colour carries on.
        key.colour = out.back().colour;
      }
      out.push_back(key);
    }
    return out;
  }

  // Lamps one after another, in an order across the table.
  void wave(const Json& v, Track& track, bool flashers) {
    track.kind = Track::Kind::Wave;
    const std::string_view order =
        v["order"].string(flashers ? "simultaneous" : "clockwise");
    const bool together = order == "simultaneous" || order == "alternating";
    track.alternating = order == "alternating";
    const float step = r.optional(v["step"], "step", flashers ? (together ? 0.0 : 0.08) : 0.05,
                                  0.0, kLongest);
    track.hold = r.optional(v["hold"], "hold", flashers ? 0.14 : 0.22, 0.0, kLongest);
    track.fadeOut = r.optional(v["fadeOut"], "fadeOut", flashers ? 0.16 : 0.14, 0.0, kLongest);
    track.repeats = r.integer(v["repeats"], "repeats", 1, 1, 1000);
    track.level = r.optional(v["intensity"].isNull() ? v["level"] : v["intensity"], "intensity",
                             1.0, 0.0, 1.0);
    if (flashers) {
      track.bloom = r.optional(v["bloomRadius"], "bloomRadius",
                               spec.presentation.bloomRadius > 0.0F
                                   ? static_cast<double>(spec.presentation.bloomRadius)
                                   : 88.0,
                               0.0, 1000.0);
    }
    if (!v["color"].isNull()) {
      track.palette.push_back(colour(v["color"], "color"));
    }
    if (!v["palette"].isNull()) {
      if (v["palette"].items().empty() || v["palette"].items().size() > 16) {
        r.fail("palette: 1 to 16 colours");
      } else {
        track.palette.clear();
        for (const Json& c : v["palette"].items()) {
          track.palette.push_back(colour(c, "palette"));
        }
      }
    }
    const Vec2 ring = spec.presentation.ringCenter;
    const Vec2 usual = ring.x >= 0.0F ? ring : Vec2{spec.width * 0.5F, spec.height * 0.52F};
    const Vec2 centre = v["origin"].isNull() ? usual
                                             : r.point(v["origin"], "origin");
    std::vector<float> place;
    for (std::size_t n = 0; n < track.lamps.size(); ++n) {
      const Lamp& l = spec.lamps[track.lamps[n]];
      const float x = l.x + l.w * 0.5F;
      const float y = l.y + l.h * 0.5F;
      const float dx = x - centre.x;
      const float dy = y - centre.y;
      float at = static_cast<float>(n);
      if (order == "clockwise") {  // On the screen, from nine o'clock.
        at = std::atan2(dy, dx);
      } else if (order == "counter_clockwise" || order == "counterclockwise") {
        at = -std::atan2(dy, dx);
      } else if (order == "bottom_up") {
        at = -y;
      } else if (order == "top_down") {
        at = y;
      } else if (order == "left_right" || order == "left_to_right") {
        at = x;
      } else if (order == "right_left") {
        at = -x;
      } else if (order == "radial_out" || order == "radial") {
        at = std::hypot(dx, dy);
      } else if (order == "radial_in") {
        at = -std::hypot(dx, dy);
      } else if (order != "listed" && order != "alternate_even" && order != "alternate_odd" &&
                 !together) {
        r.fail("no order called " + std::string(order));
        return;
      }
      place.push_back(at);
    }
    std::vector<std::size_t> sorted(place.size());
    std::iota(sorted.begin(), sorted.end(), std::size_t{0});
    if (order != "simultaneous") {
      std::ranges::stable_sort(sorted, {}, [&place](std::size_t n) { return place[n]; });
    }
    std::vector<std::uint16_t> inOrder;
    for (std::size_t rank = 0; rank < sorted.size(); ++rank) {
      if ((order == "alternate_even" && rank % 2 != 0) ||
          (order == "alternate_odd" && rank % 2 != 1)) {
        continue;
      }
      inOrder.push_back(track.lamps[sorted[rank]]);
      track.ranks.push_back(static_cast<std::uint16_t>(rank));
      track.offsets.push_back(together ? 0.0F : static_cast<float>(rank) * step);
    }
    track.lamps = std::move(inOrder);
    const auto n = static_cast<float>(sorted.size());
    const double whole = flashers
                             ? std::max(0.42, static_cast<double>(n * step + track.hold +
                                                                  track.fadeOut))
                             : static_cast<double>(n * step + track.hold * 0.5F);
    track.interval = r.optional(v["repeatInterval"], "repeatInterval", whole, 0.01, kLongest);
  }

  // ------------------------------------------------------ pictures and words
  [[nodiscard]] std::pair<int, int> frameNamed(std::string_view name, int sheet) const {
    for (std::size_t s = 0; s < spec.sheets.size(); ++s) {
      if (sheet >= 0 && static_cast<std::size_t>(sheet) != s) {
        continue;
      }
      const auto& frames = spec.sheets[s].frames;
      const auto it = std::ranges::find(frames, name);
      if (it != frames.end()) {
        return {static_cast<int>(s), static_cast<int>(it - frames.begin())};
      }
    }
    return {-1, -1};
  }

  // The names or numbers of a track's "frame" or "frames".
  static std::vector<const Json*> named(const Json& v) {
    std::vector<const Json*> out;
    for (const Json& f : v["frames"].items()) {
      out.push_back(&f);
    }
    if (out.empty() && !v["frame"].isNull()) {
      out.push_back(&v["frame"]);
    }
    return out;
  }

  // "at": [x, y], or "event" for where it happened.
  bool place(const Json& v, Track& track, const std::string& what) {
    if (v["at"].string() == "event") {
      track.atEvent = true;
      return true;
    }
    if (!v["at"].isArray()) {
      return false;
    }
    track.at = r.point(v["at"], what + " at");
    return true;
  }

  bool fx(const Json& v, Track& track) {
    track.kind = Track::Kind::Fx;
    if (!v["sheet"].isNull()) {
      const auto it = std::ranges::find(spec.sheets, v["sheet"].string(), &Sheet::id);
      if (it == spec.sheets.end()) {
        r.fail("no sheet called " + std::string(v["sheet"].string()));
        return false;
      }
      track.sheet = static_cast<int>(it - spec.sheets.begin());
    }
    std::vector<const Json*> names = named(v);
    if (names.empty()) {
      names.push_back(&v["fx"]);
    }
    if (names.size() > kMaxKeys) {
      r.fail("too many frames");
      return false;
    }
    for (const Json* f : names) {
      if (f->isNumber()) {
        track.frames.push_back(static_cast<std::uint16_t>(r.number(*f, "frame", 0.0, 4095.0)));
        continue;
      }
      const auto [sheet, frame] = frameNamed(f->string(), track.sheet);
      if (sheet < 0) {
        r.fail("no picture called " + std::string(f->string()));
        return false;
      }
      track.sheet = sheet;
      track.frames.push_back(static_cast<std::uint16_t>(frame));
    }
    if (track.sheet < 0) {
      r.fail("fx: no sheet");
      return false;
    }
    track.fps = r.optional(v["fps"], "fps", 0.0, 0.0, 120.0);
    if (!place(v, track, "fx")) {
      warn("an fx with no place \"at\" is not drawn");
      return false;
    }
    track.scale = range(v["scale"], "scale", 1.0, 0.0, 100.0);
    // Unless it says otherwise it fades out and adds its light, as the design's
    // renderer has it.
    track.alpha = v["alpha"].isNull() ? Key{1.0F, 0.0F}
                                      : range(v["alpha"], "alpha", 1.0, 0.0, 1.0);
    track.rotate = range(v["rotate"].isNull() ? v["angle"] : v["rotate"], "rotate", 0.0, -3600.0,
                         3600.0);
    track.additive = v["additive"].isNull() || v["additive"].boolean();
    track.underBalls = !v["layer"].isNull() && r.integer(v["layer"], "layer", 1, 0, 1) == 0;
    if (!v["color"].isNull()) {
      track.coloured = true;
      track.colour = colour(v["color"], "fx color");
    }
    const Sheet& s = spec.sheets[static_cast<std::size_t>(track.sheet)];
    const float widest = std::max(track.scale.t, track.scale.v);
    track.large = track.additive && s.cellWidth * widest * s.cellHeight * widest >
                                        fx::kSmallAreaShare * spec.width * spec.height;
    return true;
  }

  // The sprites a name in a show stands for: a part, a sheet or an alias.
  std::vector<std::uint16_t> spritesCalled(const std::string& name) {
    std::vector<std::uint16_t> out;
    const auto alias = std::ranges::find(
        aliases, name, &std::pair<std::string, std::vector<std::uint16_t>>::first);
    if (const int found = spec.findSprite(name); found >= 0) {
      out.push_back(static_cast<std::uint16_t>(found));
    } else if (alias != aliases.end()) {
      out = alias->second;
    } else if (const auto it = std::ranges::find(spec.sheets, name, &Sheet::id);
               it != spec.sheets.end()) {
      for (std::size_t i = 0; i < spec.sprites.size(); ++i) {
        if (spec.sprites[i].image == it->image) {
          out.push_back(static_cast<std::uint16_t>(i));
        }
      }
    }
    if (out.empty()) {
      r.fail("no sprite, sheet of sprites or alias called " + name);
    }
    return out;
  }

  bool sprite(const Json& v, Track& track) {
    track.kind = Track::Kind::Sprite;
    const std::string name = r.text(v["sprite"], "sprite");
    const std::vector<const Json*> frames = named(v);
    if (frames.size() > kMaxKeys) {
      r.fail("too many frames");
      return false;
    }
    track.fps = r.optional(v["fps"], "fps", 0.0, 0.0, 120.0);
    // Of the sprites so named, those whose own sheet has the frames.
    for (const std::uint16_t i : spritesCalled(name)) {
      const Sprite& s = spec.sprites[i];
      const auto own = std::ranges::find(spec.sheets, s.image, &Sheet::image);
      SpriteFrames use{i, {}};
      bool all = true;
      for (const Json* f : frames) {
        if (f->isNumber()) {
          use.frames.push_back(static_cast<std::uint16_t>(r.number(
              *f, "frame", 0.0, static_cast<double>(s.columns * s.rows - 1))));
          continue;
        }
        const int sheet = own == spec.sheets.end() ? -1 : static_cast<int>(own - spec.sheets.begin());
        const auto found = sheet < 0 ? std::pair{-1, -1} : frameNamed(f->string(), sheet);
        all = all && found.first >= 0;
        use.frames.push_back(static_cast<std::uint16_t>(std::max(0, found.second)));
      }
      if (all) {
        track.sprites.push_back(std::move(use));
      }
    }
    if (track.sprites.empty()) {
      r.fail("sprite " + name + ": none of its pictures has those frames");
      return false;
    }
    return true;
  }

  // {"rising": riser, "sequence": [{"t", "state"}]}: a state is a picture of
  // the riser's sheet. As the design draws them: the hatch stands open for
  // every state but the closed and hidden ones, and the body is not seen
  // while the state is the hatch's own.
  bool rising(const Json& v, Track& track, float length) {
    track.kind = Track::Kind::Rising;
    const std::string name = r.text(v["rising"], "rising");
    const std::vector<std::uint16_t> parts = spritesCalled(name);
    const Json& sequence = v["sequence"];
    if (!sequence.isArray() || sequence.items().empty() || sequence.items().size() > kMaxKeys) {
      r.fail("rising " + name + ": not a sequence of states");
      return false;
    }
    float last = 0.0F;
    for (const Json& step : sequence.items()) {
      const float at = time(step["t"], "rising " + name, length, last);
      const std::string state = r.text(step["state"], "state");
      const bool hatchState = state.starts_with("hatch_");
      const bool hidden = state == "down" || state.ends_with("_hidden");
      for (const std::uint16_t i : parts) {
        const Sprite& s = spec.sprites[i];
        const auto own = std::ranges::find(spec.sheets, s.image, &Sheet::image);
        if (own == spec.sheets.end() || s.frame >= static_cast<int>(own->frames.size())) {
          continue;
        }
        const std::vector<std::string>& names = own->frames;
        int frame = -1;
        if (names[static_cast<std::size_t>(s.frame)].starts_with("hatch_")) {
          frame = hidden || state == "hatch_closed" ? s.frame : s.frame + 1;
        } else {
          const auto it = hatchState || hidden
                              ? std::ranges::find_if(
                                    names, [](const std::string& n) { return n.ends_with("_hidden"); })
                              : std::ranges::find(names, state);
          if (it == names.end()) {
            if (!hatchState && !hidden) {
              r.fail("rising " + name + ": no picture called " + state);
              return false;
            }
            continue;
          }
          frame = static_cast<int>(it - names.begin());
        }
        track.sprites.push_back({i, {static_cast<std::uint16_t>(frame)}});
        track.offsets.push_back(at);
      }
    }
    if (track.sprites.empty()) {
      warn("rising " + name + " has no pictures, so it is not drawn");
      return false;
    }
    track.t = track.offsets.front();
    track.seconds = std::max(0.0F, length - track.t);
    return true;
  }

  bool toy(const Json& v, Track& track, float length) {
    track.kind = Track::Kind::Toy;
    const std::string name = r.text(v["toy"], "toy");
    for (const std::uint16_t i : spritesCalled(name)) {
      track.sprites.push_back({i, {}});
    }
    if (!v["angle"].isNull()) {
      track.angle = curve(v["angle"], "toy angle", length, -3600.0, 3600.0);
    }
    if (!v["rpm"].isNull()) {
      track.rpm = curve(v["rpm"], "toy rpm", length, -600.0, 600.0);
    }
    if (track.angle.empty() && track.rpm.empty()) {
      warn("a toy track with neither angle nor rpm does nothing");
      return false;
    }
    return !track.sprites.empty();
  }

  bool popup(const Json& v, const Json& value, Track& track, float length) {
    track.kind = Track::Kind::Popup;
    const std::string_view words = value.string();
    if (words.empty() || words.size() > kMaxPopupText) {
      r.fail("popup: not a short text, \"score\" or \"message\"");
      return false;
    }
    track.text = words == "score"     ? PopupText::Score
                 : words == "message" ? PopupText::Message
                                      : PopupText::Literal;
    track.words = words;
    track.subwords = r.text(v["subtext"], "subtext", false);
    if (track.subwords.size() > kMaxPopupText) {
      r.fail("popup subtext is too long");
    }
    if (!place(v, track, "popup")) {
      warn("a popup with no place \"at\" is not drawn");
      return false;
    }
    const std::string_view style = v["style"].string("score_pop");
    if (style != "score_pop" && style != "banner_slam") {
      r.fail("popup style: not score_pop or banner_slam");
    }
    track.banner = style == "banner_slam";
    const PopupStyle& look = track.banner ? spec.presentation.banner : spec.presentation.scorePop;
    track.size = r.optional(v["size"], "popup size", static_cast<double>(look.size), 1.0, 2000.0);
    track.rise = r.optional(v["riseUnits"], "riseUnits", 0.0, -2000.0, 2000.0);
    track.colour = v["color"].isNull() ? Tone{255, 216, 48} : colour(v["color"], "popup color");
    track.accent =
        v["accentColor"].isNull() ? Tone{0, 245, 255} : colour(v["accentColor"], "accentColor");
    const Json& keys = v["keys"];
    if (!keys.isNull()) {
      float last = 0.0F;
      if (keys.items().empty() || keys.items().size() > kMaxKeys) {
        r.fail("popup keys: [time, x, y, alpha, scale]");
      }
      for (const Json& k : keys.items()) {
        const auto& p = k.items();
        if (p.size() < 3 || p.size() > 5 || track.moves.size() >= kMaxKeys) {
          r.fail("popup keys: [time, x, y, alpha, scale]");
          break;
        }
        std::array<float, 5> key{};
        key[0] = time(p[0], "popup key", length, last);
        key[1] = r.number(p[1], "popup x", -kFar, kFar);
        key[2] = r.number(p[2], "popup y", -kFar, kFar);
        key[3] = p.size() > 3 ? r.number(p[3], "popup alpha", 0.0, 1.0) : 1.0F;
        key[4] = p.size() > 4 ? r.number(p[4], "popup scale", 0.0, 100.0) : 1.0F;
        if (!track.moves.empty()) {
          const auto& before = track.moves.back();
          track.moving = track.moving || before[1] != key[1] || before[2] != key[2] ||
                         before[4] != key[4];
        }
        track.moves.push_back(key);
      }
    }
    // A style that grows in moves, and so does a rise.
    track.moving = track.moving || track.rise != 0.0F ||
                   (keys.isNull() && (look.startScale != 1.0F || look.overshoot != 1.0F));
    return true;
  }

  bool message(const Json& m, Track& track) {
    track.kind = Track::Kind::Message;
    Message out;
    out.title = r.text(m["title"], "message title", false);
    out.subtitle = r.text(m["subtitle"], "message subtitle", false);
    out.ballText = r.text(m["ballText"], "ballText", false);
    board(m, out);
    // In enum JewelPattern's own order.
    static constexpr std::array<std::string_view, 7> kPatterns{
        "off", "chase", "chase_fast", "steady_progress", "burst", "strobe", "fade"};
    const auto pattern = std::ranges::find(kPatterns, m["jewelPattern"].string());
    if (pattern != kPatterns.end()) {
      out.jewels = static_cast<JewelPattern>(pattern - kPatterns.begin());
    }
    out.marqueeHz = r.optional(m["marqueeHz"], "marqueeHz", 0.0, 0.0, 30.0);
    if (const std::string_view anim = m["boardAnim"].string(); !anim.empty()) {
      const auto& scenes = spec.presentation.scenes;
      const auto it = std::ranges::find(scenes, anim, &BoardScene::name);
      if (it == scenes.end()) {
        r.fail("boardAnim: no animation called " + std::string(anim));
      } else {
        out.scene = static_cast<int>(it - scenes.begin());
      }
    }
    track.t = r.optional(m["t"], "message t", static_cast<double>(track.t), 0.0, kLongest);
    track.seconds =
        r.optional(m["seconds"], "message seconds", static_cast<double>(track.seconds), 0.0, kLongest);
    track.message = static_cast<int>(spec.messages.size());
    spec.messages.push_back(std::move(out));
    return true;
  }

  // What a display line says to the LED board.
  void board(const Json& m, Message& out) {
    if (m["boardMode"].isNull()) {
      return;
    }
    static constexpr std::array<std::string_view, 3> kModes{"message_bay", "strip_banner",
                                                            "full_board_takeover"};
    const auto mode = std::ranges::find(kModes, m["boardMode"].string());
    if (mode == kModes.end()) {
      r.fail("boardMode: not message_bay, strip_banner or full_board_takeover");
      return;
    }
    out.board = static_cast<BoardMode>(mode - kModes.begin() + 1);
    const auto motion = std::ranges::find(kBoardMotions, m["transition"].string("fade"));
    if (motion == kBoardMotions.end()) {
      r.fail("message transition: not one the board has");
      return;
    }
    out.transition = static_cast<BoardTransition>(motion - kBoardMotions.begin());
    out.replacesScore = m["replacesScoreOnPortraitStrip"].boolean();
    out.replacesWide = m["replacesScoreOnWidePanel"].boolean();
    out.wideHold =
        r.optional(m["widePanelTakeoverHoldSec"], "widePanelTakeoverHoldSec", 0.0, 0.0, kLongest);
    out.stripBadge = r.text(m["stripBadge"], "stripBadge", false);
    out.stripHold = r.optional(m["stripHoldSec"], "stripHoldSec", 1.2, 0.0, kLongest);
    out.stripTwoPhase = m["stripPhaseMode"].string() == "even_50_50_two_phase_split";
    out.stripTitle = r.text(m["stripTitle"], "stripTitle", false);
    out.stripSubtitle = r.text(m["stripSubtitle"], "stripSubtitle", false);
    if (!m["tubePulseColor"].isNull()) {
      out.tube = colour(m["tubePulseColor"], "tubePulseColor");
    }
    out.tubeHz = r.optional(m["tubePulseHz"], "tubePulseHz", 0.0, 0.0, 30.0);
    const std::string_view fx = m["boardFx"].string();
    if (fx.empty()) {
      return;
    }
    for (std::size_t i = 0; i < spec.sheets.size(); ++i) {
      const auto frame = std::ranges::find(spec.sheets[i].frames, fx);
      if (frame != spec.sheets[i].frames.end()) {
        out.fxSheet = static_cast<int>(i);
        out.fxFrame = static_cast<int>(frame - spec.sheets[i].frames.begin());
        return;
      }
    }
    warn("boardFx \"" + std::string(fx) + "\" is on no sheet, so it is not drawn");
  }

  // A sound by its trigger name, its file, or its file without "sfx_".
  [[nodiscard]] int soundCalled(std::string_view name, bool music) const {
    for (std::size_t i = 0; i < spec.sounds.size(); ++i) {
      const SoundFile& s = spec.sounds[i];
      std::string_view stem = s.file;
      stem = stem.substr(0, stem.rfind('.'));
      const std::string_view prefix = music ? "music_" : "sfx_";
      if (s.music == music &&
          (s.name == name || stem == name ||
           (stem.starts_with(prefix) && stem.substr(prefix.size()) == name))) {
        return static_cast<int>(i);
      }
    }
    return -1;
  }

  bool audio(const Json& v, Track& track, bool music) {
    track.kind = music ? Track::Kind::Music : Track::Kind::Sound;
    const std::string name = r.text(v[music ? "music" : "sound"], "sound");
    if (music && name == "stop") {
      return true;
    }
    if (music && (name == "resume" || name == "fade" || name == "duck")) {
      warn("music \"" + name + "\" is not played");
      return false;
    }
    track.sound = soundCalled(name, music);
    if (track.sound < 0) {
      r.fail("no sound called " + name);
      return false;
    }
    return true;
  }

  void track(const Json& v, Show& show) {
    Track t;
    t.t = r.optional(v["t"], "t", 0.0, 0.0, kLongest);
    t.seconds = r.optional(v["seconds"], "track seconds",
                           static_cast<double>(std::max(0.0F, show.seconds - t.t)), 0.0, kLongest);
    const Json& curveName = v["ease"].isNull() ? v["easing"] : v["ease"];
    t.eases = !curveName.isNull();
    t.ease = ease(curveName, Ease::Linear);
    const auto has = [&v](std::string_view key) { return !v[key].isNull(); };
    bool keep = true;
    if (has("lamps") || has("flashers") || has("flasher")) {
      const bool flashers = !has("lamps");
      const Json& who = !flashers ? v["lamps"] : has("flashers") ? v["flashers"] : v["flasher"];
      t.lamps = lamps(who, flashers);
      if (has("keys")) {
        t.kind = Track::Kind::Lamps;
        t.keys = lampKeys(v["keys"], show.seconds, true, true);
        t.bloom = flashers ? r.optional(v["bloomRadius"], "bloomRadius", 88.0, 0.0, 1000.0) : 0.0F;
      } else {
        wave(v, t, flashers);
      }
    } else if (has("gi")) {
      t.kind = Track::Kind::Gi;
      t.keys = lampKeys(v["gi"].isArray() ? v["gi"] : v["keys"], show.seconds, true, false);
      if (has("tint")) {
        t.tinted = true;
        t.colour = colour(v["tint"], "tint");
      }
    } else if (has("fx")) {
      keep = fx(v, t);
    } else if (has("sprite")) {
      keep = sprite(v, t);
    } else if (has("rising")) {
      keep = rising(v, t, show.seconds);
    } else if (has("toy")) {
      keep = toy(v, t, show.seconds);
    } else if (has("shake")) {
      const Json& s = v["shake"];
      t.kind = Track::Kind::Shake;
      t.units = r.number(s["units"], "shake units", 0.0, 200.0);
      t.seconds = r.number(s["seconds"], "shake seconds", 0.001, kLongest);
      t.t = r.optional(s["t"], "shake t", static_cast<double>(t.t), 0.0, kLongest);
      t.hz = r.optional(s["freqHz"], "freqHz", 26.0, 0.1, 60.0);
    } else if (has("popup")) {
      keep = popup(v, v["popup"], t, show.seconds);
    } else if (has("message")) {
      keep = message(v["message"], t);
    } else if (has("sound")) {
      keep = audio(v, t, false);
    } else if (has("music")) {
      keep = audio(v, t, true);
    } else if (has("ballTrail")) {
      const Json& b = v["ballTrail"];
      t.kind = Track::Kind::Trail;
      t.t = r.optional(b["t"], "ballTrail t", static_cast<double>(t.t), 0.0, kLongest);
      t.seconds = r.optional(b["seconds"], "ballTrail seconds", static_cast<double>(t.seconds),
                             0.0, kLongest);
      t.colour = colour(b["color"], "ballTrail color");
      t.width = r.number(b["width"], "ballTrail width", 1.0, 200.0);
      t.length = r.integer(b["length"], "ballTrail length", 1, 1, 32);
      t.additive = b["additive"].isNull() || b["additive"].boolean();
    } else {
      keep = false;
      const std::string kind = v.members().empty() ? std::string() : v.members().front().first;
      warn(show.id + ": tracks of the kind \"" + kind + "\" are not played");
    }
    if (keep && t.t > show.seconds + 1.0e-4F) {
      r.fail(show.id + ": a track starts after the show ends");
    }
    if (keep) {
      show.tracks.push_back(std::move(t));
    }
  }

  void ambient(const Json& v) {
    if (!v.isObject()) {
      return;
    }
    Presentation::Ambient& a = spec.presentation.ambient;
    const std::string_view id = v["showId"].string();
    const auto found = std::ranges::find(spec.shows, id, &Show::id);
    if (found == spec.shows.end()) {
      warn("ambientPlayShow: there is no show \"" + std::string(id) + "\"");
      return;
    }
    a.show = static_cast<int>(found - spec.shows.begin());
    a.after = field(v, "idleTriggerAfterSec", a.after, 0.0, 600.0);
    a.apart = field(v, "minRepeatIntervalSec", a.apart, 0.0, 600.0);
    a.stirs = static_cast<int>(field(v, "idleResetOnShowPriorityAtLeast", 3.0F, 0.0, 1000.0));
    a.ends = static_cast<int>(field(v, "cancelsOnShowPriorityAtLeast", 3.0F, 0.0, 1000.0));
    a.reduced = v["reduceMotionEnabled"].boolean(true);
    const Json& still = v["reduceMotion"];
    const float most = field(still, "giPeak", 0.5F, 0.0, 1.0);
    const bool flashers = still["flashers"].boolean(false);
    for (Track& t : found->tracks) {
      if (t.kind == Track::Kind::Gi && !t.keys.empty()) {
        const auto [low, high] = std::ranges::minmax(t.keys, {}, &LampKey::level);
        t.stillLowest = low.level;
        t.stillShare = high.level > most && high.level > low.level
                           ? std::max(0.0F, most - low.level) / (high.level - low.level)
                           : 1.0F;
      } else if ((t.kind == Track::Kind::Wave || t.kind == Track::Kind::Lamps) &&
                 !t.lamps.empty() && flasher(t.lamps.front())) {
        t.stillWithout = !flashers;
      }
    }
  }

  // --------------------------------------------------------------- shows
  std::vector<std::string> names(const Json& v, const std::string& what) {
    std::vector<std::string> out;
    if (v.isString()) {
      out.push_back(r.text(v, what));
    } else if (v.isArray() && v.items().size() <= 32) {
      for (const Json& item : v.items()) {
        out.push_back(r.text(item, what));
      }
    } else if (!v.isNull()) {
      r.fail(what + ": not a name or a list of names");
    }
    return out;
  }

  void show(const Json& v) {
    Show s;
    s.id = r.text(v["id"], "show.id");
    s.triggers = names(v["trigger"].isNull() ? v["triggers"] : v["trigger"], s.id + " trigger");
    if (s.triggers.empty()) {
      r.fail("show '" + s.id + "' has no trigger");
    }
    for (const std::string& trigger : s.triggers) {
      for (const std::string_view prefix : {"hit:", "enter:", "out:", "rail:", "back:", "spin:", "up:", "sunk:"}) {
        if (trigger.starts_with(prefix) && spec.findSource(trigger, prefix) < 0) {
          warn(s.id + ": " + trigger + " names no element, so it never happens");
        }
      }
    }
    s.until = names(v["until"], s.id + " until");
    s.notWhileTilted = v["respectTiltLock"].boolean();
    for (std::string& event : names(v["cancelOnEvents"], s.id + " cancelOnEvents")) {
      s.until.push_back(std::move(event));
    }
    s.seconds = r.number(v["seconds"], "show seconds", 0.01, kLongest);
    s.loop = v["loop"].boolean();
    s.priority = r.integer(v["priority"], "show priority", 0, -1000000, 1000000);
    const std::string_view again = v["retrigger"].string("restart");
    if (again != "restart" && again != "ignore") {
      r.fail("retrigger: not restart or ignore");
    }
    s.restart = again == "restart";
    if (std::ranges::find(spec.shows, s.id, &Show::id) != spec.shows.end()) {
      r.fail("show id used twice: " + s.id);
    }
    const Json& tracks = v["tracks"];
    if (!tracks.isArray() || tracks.items().size() > kMaxTracks) {
      r.fail("show '" + s.id + "': tracks is not a list of at most 24");
    } else {
      for (const Json& t : tracks.items()) {
        track(t, s);
      }
    }
    if (std::ranges::count(s.tracks, Track::Kind::Popup, &Track::kind) >
        static_cast<std::ptrdiff_t>(kMaxPopupTracks)) {
      r.fail("show '" + s.id + "' has more than 4 popups");
    }
    spec.shows.push_back(std::move(s));
  }

  // ----------------------------------------------------------- the names
  std::vector<std::uint16_t> members(const Json& v, const std::string& what, bool lampNames) {
    std::vector<std::uint16_t> out;
    for (const Json& item : v.items()) {
      const int found = lampNames ? spec.findLamp(item.string()) : spec.findSprite(item.string());
      if (found < 0) {
        r.fail(what + " names something that is not there");
      } else {
        out.push_back(static_cast<std::uint16_t>(found));
      }
    }
    return out;
  }

  void tables(const Json& doc) {
    for (const auto& [name, value] : doc["colors"].members()) {
      spec.colours.emplace_back(name, rgb(value, "color " + name));
    }
    for (const auto& [name, value] : doc["lampGroups"].members()) {
      groups.emplace_back(name, members(value, "group " + name, true));
    }
    for (const auto& [name, value] : doc["aliases"].members()) {
      aliases.emplace_back(name, members(value, "alias " + name, false));
    }
    if (doc["sheets"].members().size() > 64) {
      r.fail("too many sheets");
      return;
    }
    for (const auto& [name, value] : doc["sheets"].members()) {
      Sheet s;
      s.id = name;
      s.image = r.text(value["image"], "sheet image");
      s.columns = r.integer(value["columns"], "sheet columns", 1, 1, 64);
      s.rows = r.integer(value["rows"], "sheet rows", 1, 1, 64);
      const Vec2 cell = r.point(value["cell"], "sheet cell");
      s.cellWidth = cell.x;
      s.cellHeight = cell.y;
      if (static_cast<int>(value["frames"].items().size()) > s.columns * s.rows) {
        r.fail("sheet " + name + " has more names than frames");
      }
      for (const Json& f : value["frames"].items()) {
        s.frames.push_back(r.text(f, "sheet frame"));
      }
      spec.sheets.push_back(std::move(s));
    }
  }

  // ------------------------------------------------------ the presentation
  float field(const Json& v, const char* name, float fallback, double low, double high) {
    return r.optional(v[name], name, static_cast<double>(fallback), low, high);
  }

  void style(const Json& v, PopupStyle& s) {
    s.size = field(v, "size", s.size, 1.0, 2000.0);
    s.subSize = field(v, "subSize", s.subSize, 0.0, 4.0);
    s.pill = v["pill"].isNull() ? s.pill : v["pill"].boolean();
    s.startScale = field(v, "startScale", s.startScale, 0.0, 10.0);
    s.overshoot = field(v, "overshoot", s.overshoot, 0.0, 10.0);
    s.popIn = field(v, "popIn", s.popIn, 0.001, 1.0);
    s.settle = field(v, "settle", s.settle, static_cast<double>(s.popIn), 1.0);
    s.fadeFrom = field(v, "fadeFrom", s.fadeFrom, 0.0, 1.0);
  }

  void trail(const Json& v) {
    // A ribbon is read with the ball's path (BallPath.cpp).
    if (v.isNull() || v["shape"].string() == "continuous_ribbon") {
      return;
    }
    Trail& t = spec.presentation.trail;
    t.present = true;
    t.minSpeed = field(v, "normalMinSpeedUnitsPerSec", 0.0F, 0.0, kFar);
    t.colour = colour(v["normalColor"], "normalColor");
    t.rampColour = v["rampColor"].isNull() ? t.colour : colour(v["rampColor"], "rampColor");
    for (const Json& c : v["multiballColors"].items()) {
      if (t.multiball.size() < 16) {
        t.multiball.push_back(colour(c, "multiballColors"));
      }
    }
    t.samples = r.integer(v["normalSamples"], "normalSamples", 7, 1, 32);
    t.alpha = field(v, "normalAlpha", t.alpha, 0.0, 1.0);
    t.width = field(v, "width", t.width, 1.0, 200.0);
    t.sampleSeconds = field(v, "sampleSeconds", t.sampleSeconds, 0.008, 0.1);
    t.additive = v["additive"].isNull() || v["additive"].boolean();
    for (const Json& s : v["stages"].items()) {
      if (t.stages.size() < 16) {
        t.stages.push_back({colour(s["color"], "stages color"),
                            r.integer(s["lengthSamples"], "lengthSamples", t.samples, 1, 32),
                            field(s, "alpha", t.alpha, 0.0, 1.0)});
      }
    }
  }

  void policy(const Json& v) {
    if (!v.isObject()) {
      return;
    }
    Policy& p = spec.presentation.policy;
    p.present = true;
    const Json& channels = v["channels"];
    const Json& gi = channels["gi"];
    p.giRelease = field(gi, "releaseSec", 0.0F, 0.0, 10.0);
    p.giEase = ease(gi["releaseEasing"], Ease::OutQuad);
    p.composite = !gi["compositeFormula"].isNull();
    const Json& levels = gi["defaultBaseLevels"];
    static constexpr std::array<const char*, kLightStates> kNames{
        "attract",          "normal_play",   "mode_active", "multiball_active",
        "wizard_active",    "tilt_locked",   "game_over",   "ball_at_plunger"};
    for (std::size_t i = 0; i < kLightStates; ++i) {
      // What the presentation says for the table holds over the default.
      if (spec.presentation.gi[i] < 0.0F && !levels[kNames[i]].isNull()) {
        spec.presentation.gi[i] = field(levels, kNames[i], 0.0F, 0.0, 1.0);
      }
    }
    const Json& lamps = channels["lamps"];
    p.lampRelease = field(lamps, "releaseSec", 0.0F, 0.0, 10.0);
    p.lampEase = ease(lamps["releaseEasing"], Ease::OutQuad);
    const Json& toys = channels["toys"];
    p.toyRelease = field(toys, "releaseSec", 0.0F, 0.0, 10.0);
    p.toyEase = ease(toys["releaseEasing"], Ease::OutCubic);
    p.particles = static_cast<int>(
        field(channels["fx"], "maxSimultaneousParticles", 0.0F, 0.0, 1000.0));
    const Json& kick = channels["fx"]["cameraShake"];
    p.kick.present = kick["waveform"].string() == "single_recoil_kick";
    p.kick.most = field(kick, "maxAmplitudeUnits", p.kick.most, 0.0, 200.0);
    p.kick.longest = field(kick, "maxDurationSec", p.kick.longest, 0.01, 2.0);
    p.kick.out = field(kick, "attackSec", p.kick.out, 0.001, 1.0);
    p.kick.outShare = field(kick, "attackMaxFracOfDuration", p.kick.outShare, 0.01, 1.0);
    p.kick.back = field(kick, "returnExponent", p.kick.back, 0.1, 10.0);
    p.kick.across = field(kick, "yShare", p.kick.across, -10.0, 10.0);
    p.kick.mostPoints = field(kick, "maxDisplacementPt", 0.0F, 0.0, 200.0);
    p.kick.between = field(kick, "minIntervalBetweenShakesSec", p.kick.between, 0.0, 10.0);
    if (kick["majorPreemptsMinorCooldown"].boolean()) {
      p.kick.firm = field(kick, "majorThresholdUnits", 3.0F, 0.0, 200.0);
      p.kick.between = field(kick, "minorCooldownSec", p.kick.between, 0.0, 10.0);
      p.kick.firmApart = field(kick, "majorMinIntervalSec", p.kick.firmApart, 0.0, 10.0);
      p.kick.firmWhole = field(kick, "majorFullStrengthCooldownSec", p.kick.firmWhole, 0.0, 10.0);
      p.kick.againShare =
          field(kick, "secondMajorWithinOneSecAmplitudeScale", p.kick.againShare, 0.0, 1.0);
      p.kick.againMost =
          field(kick, "secondMajorWithinOneSecMaxUnits", p.kick.againMost, 0.0, 200.0);
    }
    const Json& guard = v["globalPhotosensitivityGuard"];
    if (guard["includesCameraShakeInFlashBudget"].boolean()) {
      p.kick.flash = field(guard, "cameraShakeFlashThresholdUnits", 3.0F, 0.0, 200.0);
    }
    const Json& popup = channels["popup"];
    if (popup.isObject()) {
      p.banners = field(popup, "maxBannerSlots", 0.0F, 0.0, 8.0) >= 1.0F;
      p.queue = static_cast<int>(field(popup, "maxQueueDepth", 2.0F, 0.0, 8.0));
      p.stale = field(popup, "staleDropAfterSec", 3.0F, 0.0, 60.0);
      p.gap = field(popup, "betweenQueuedGapSec", 0.0F, 0.0, 10.0);
      p.minHold = field(popup["minHoldSec"], "banner", 0.0F, 0.0, 10.0);
      p.margin = field(popup, "safeHorizontalMarginUnits", 0.0F, 0.0, 1000.0);
      const Json& seen = popup["ballVisibilityProtection"];
      p.opacity = field(seen, "maxBannerOpacity", 1.0F, 0.0, 1.0);
      p.near = field(seen, "ballProximityRadiusUnits", 0.0F, 0.0, 1000.0);
      p.duck = field(seen, "ballProximityDuckOpacity", 1.0F, 0.0, 1.0);
      p.duckIn = field(seen, "duckFadeInSec", 0.0F, 0.0, 10.0);
      p.duckOut = field(seen, "duckRecoverSec", 0.0F, 0.0, 10.0);
    }
    p.popupFade = !guard["reduceMotion"]["popupMotion"].isNull();
    p.popupsOff = (!v["playfieldPopupsEnabled"].isNull() && !v["playfieldPopupsEnabled"].boolean()) ||
                  (!popup["enabled"].isNull() && !popup["enabled"].boolean());
    hud(channels["hud"], p.board);
    const Json& jewels = channels["hud"]["jewelPatterns"]["patterns"];
    const auto rate = [&](const Json& pattern, double& moving, double& still) {
      moving = static_cast<double>(
          field(pattern, "stepHz", static_cast<float>(moving), 0.0, 30.0));
      still = static_cast<double>(
          field(pattern["reduceMotion"], "stepHz", static_cast<float>(still), 0.0, 30.0));
    };
    rate(jewels["chase"], p.jewels.chase, p.jewels.chaseStill);
    rate(jewels["chase_fast"], p.jewels.fast, p.jewels.fastStill);
    statusStyle(channels["hud"]["baselineStatusDisplay"], p);
    const Json& same = v["sameFrameCoalescing"];
    p.window = field(same, "windowSec", 0.0F, 0.0, 10.0);
    for (const Json& entry : same["rules"].items()) {
      if (p.rules.size() >= 64) {
        break;
      }
      Policy::Rule rule{std::string(entry["winner"].string()), {}};
      for (const Json& other : entry["suppresses"].items()) {
        rule.suppresses.emplace_back(other.string());
      }
      p.rules.push_back(std::move(rule));
    }
  }

  // What may wait for the board, how long, and what makes it untrue.
  void waiting(const Json& v, BoardRules& b) {
    const Json& equal = v["sameTierArbitrationByTier"];
    for (std::size_t tier = 0; tier < b.equalHold.size(); ++tier) {
      const Json& group = equal[tier <= 4 ? "tiers1to4" : tier <= 6 ? "tiers5to6" : "tiers7to9"];
      if (!group.isObject()) {
        b.equalHold[tier] = tier <= 5 ? b.minHold : -1.0F;
      } else if (group["action"].string() == "queue_after_active_finishes") {
        b.equalHold[tier] = -1.0F;
      } else {
        b.equalHold[tier] = field(group, "minHoldSec", b.minHold, 0.0, 10.0);
      }
    }
    b.passing = equal["tiers5to6"]["queueWhenBelowActive"].boolean() ? 4 : 5;
    b.dropsOldest =
        v["queueOverflowRule"].string() == "drop_lowest_tier_then_oldest_preserving_protected";
    const Json& greater = v["higherTierPreemptionRule"];
    constexpr std::array<const char*, 4> kOver{
        "preemptingTier1to4Sec", "preemptingTier5to6Sec", "preemptingTier7to8WidePanelSec",
        "preemptingTier7to8PortraitStripSec"};
    for (std::size_t i = 0; i < kOver.size(); ++i) {
      b.greaterHold[i] = field(greater, kOver[i], b.minHold, 0.0, 10.0);
    }
    const Json& quiet = v["tier5MultiballQuietRule"];
    b.quietMultiball =
        quiet["enabled"].boolean() && quiet["suppressTier5HudDuringMultiball"].boolean();
    const Json& phone = v["phoneStripScoreVisibilityRule"];
    b.mostHidden = field(phone, "maxContinuousScoreHiddenSec", b.mostHidden, 0.5, 60.0);
    b.breath = field(phone, "scoreRevealBreatherSec", b.breath, 0.0, 10.0);
    b.breathPauses = phone["pauseQueuedTtlDuringBreather"].boolean();
    const Json& most = v["maxQueueWaitSecByTier"];
    const auto limit = [&](const Json& of) {
      return of.isNull() ? -1.0F : static_cast<float>(r.number(of, "wait", 0.0, 60.0));
    };
    if (most.isObject()) {
      for (std::size_t tier = 0; tier < b.mostWait.size(); ++tier) {
        b.mostWait[tier] = limit(tier <= 4   ? most["tier1to4"]
                                 : tier >= 9 ? most["tier9to11"]
                                             : most["tier" + std::to_string(tier)]);
      }
      for (const auto& [name, value] : most["eventOverrides"].members()) {
        b.waits.emplace_back(name, limit(value));
      }
    }
    // A name may stand for all up to a tier.
    const auto names = [](const Json& from, std::vector<std::string>& into, int& tier) {
      for (const Json& entry : from.items()) {
        const std::string_view name = entry.string();
        std::size_t at = std::string_view::npos;
        for (const std::string_view lead : {"tier<=", "all_non_protected_tiers_1_to_"}) {
          at = name.starts_with(lead) ? lead.size() : at;
        }
        if (at != std::string_view::npos) {
          int up = 0;
          (void)std::from_chars(name.data() + at, name.data() + name.size(), up);
          tier = std::max(tier, up);
        } else {
          into.emplace_back(name);
        }
      }
    };
    const Json& stale = v["queueInvalidationRules"];
    int none = 0;
    names(stale["sameFamilyQueueCollapse"]["families"], b.families, none);
    for (const Json& entry : stale["purgeQueuedOnArrival"].items()) {
      BoardRules::Purge& purge = b.purges.emplace_back();
      names(entry["whenIncomingMatches"], purge.arrivals, none);
      names(entry["purgeQueuedMatching"], purge.gone, purge.tier);
    }
    constexpr std::array<std::pair<std::string_view, BoardRules::Truth>, 9> kTruths{
        {{"ballsInPlay == 1", BoardRules::kOneBall},
         {"ballsInPlay >= 1", BoardRules::kInPlay},
         {"!multiballActive", BoardRules::kNoMultiball},
         {"!wizardActive", BoardRules::kNoWizard},
         {"!tiltLocked", BoardRules::kNoTilt},
         {"!gameOver", BoardRules::kNotOver},
         {"ballSaveActive", BoardRules::kSaving},
         {"!risingObstacleUp", BoardRules::kRiserDown},
         {"risingObstacleUp", BoardRules::kRiserUp}}};
    for (const Json& entry : stale["dequeueTruthGuards"].items()) {
      BoardRules::Guard& guard = b.guards.emplace_back();
      names(entry["events"], guard.names, guard.tier);
      std::string_view left = entry["requireLiveCondition"].string();
      while (!left.empty()) {
        const std::size_t end = left.find(" && ");
        const std::string_view one = left.substr(0, end);
        left = end == std::string_view::npos ? std::string_view() : left.substr(end + 4);
        for (const auto& [words, bit] : kTruths) {
          guard.needs |= one == words ? bit : 0U;
        }
      }
    }
  }

  void hud(const Json& v, BoardRules& b) {
    if (!v.isObject()) {
      return;
    }
    b.queue = static_cast<int>(field(v, "maxQueueDepth", 3.0F, 0.0, 7.0));
    b.dedup = v["dedupConsecutiveIdentical"].isNull() || v["dedupConsecutiveIdentical"].boolean();
    b.minHold = field(v, "minHoldBeforeInterruptSec", b.minHold, 0.0, 10.0);
    waiting(v, b);
    b.bonusFirst =
        v["bonusBeforeShootAgainRule"].isNull() || v["bonusBeforeShootAgainRule"].boolean();
    if (v["bonusBeforeGameOverRule"].isNull() || v["bonusBeforeGameOverRule"].boolean()) {
      b.bonusSeconds = field(v, "bonusDurationSec", 0.0F, 0.0, 10.0);
    }
    for (std::size_t i = 0; i < kBoardTransitions; ++i) {
      const Json& t = v["transitions"][kBoardMotions[i]];
      BoardRules::Motion& m = b.motion[i];
      m.enter = field(t, "enterSec", m.enter, 0.0, 2.0);
      m.exit = field(t, "exitSec", m.exit, 0.0, 2.0);
      m.ease = ease(t["easing"], m.ease);
      m.scalePeak = field(t, "scalePeak", m.scalePeak, 1.0, 3.0);
    }
    // The table's own placement, where the design gives one.
    const Json& own = v["widePanelPlacementByTable"][spec.id];
    const Json& wide = own.isObject() ? own : v["widePanelPlacement"];
    b.bulbsY = field(wide, "statusBulbsYNorm", b.bulbsY, -1.0, 1.0);
    b.hasBulbs = wide["hasStatusBulbs"].isNull() || wide["hasStatusBulbs"].boolean();
    b.line1Y = field(wide, "line1YNorm", b.line1Y, 0.0, 1.0);
    b.line2Y = field(wide, "line2YNorm", b.line2Y, 0.0, 1.0);
    const Json& keep = wide["ornamentalDividerKeepoutYNorm"];
    if (keep.items().size() == 2) {
      b.keepTop = static_cast<float>(r.number(keep.items()[0], "keepout", 0.0, 1.0));
      b.keepBottom = static_cast<float>(r.number(keep.items()[1], "keepout", 0.0, 1.0));
    } else if (own.isObject()) {
      // No ornament: the two bays meet half way.
      b.keepTop = b.keepBottom = (b.line1Y + b.line2Y) * 0.5F;
    }
    const Json& contrast = v["contrastRule"];
    std::uint8_t unused = 255;
    hexColour(contrast["titleCoreColor"], b.title, unused);
    hexColour(contrast["subtitleCoreColor"], b.subtitle, unused);
    hexColour(contrast["tickerCoreColor"], b.ticker, unused);
    b.badge = b.ticker;
    hexColour(contrast["soloRightBayBadgeColorHex"], b.badge, unused);
    hexColour(contrast["backdropFill"], b.glass, b.glassAlpha);
    lettering(v, b.letters);
  }

  // [r, g, b]; anything else leaves what was there.
  static void rgbColour(const Json& v, Tone& tone) {
    if (v.items().size() == 3) {
      const auto part = [&v](std::size_t i) {
        return static_cast<std::uint8_t>(std::clamp(v.items()[i].number(), 0.0, 255.0));
      };
      tone = {part(0), part(1), part(2)};
    }
  }

  void lettering(const Json& v, LetterRules& t) {
    const auto take = [this](const Json& from, const char* key, float& into, double most) {
      into = field(from, key, into, 0.0, most);
    };
    const Json& style = v["ledTextStyling"];
    const Json& edge = style["darkOutlineStroke"];
    rgbColour(edge["colorRgb"], t.edge);
    take(edge, "radiusNormOfLineHeight", t.edgeShare, 0.5);
    take(edge, "minRadiusPt", t.edgeLeast, 10.0);
    take(edge, "maxRadiusPt", t.edgeMost, 10.0);
    const Json& halo = style["coloredOuterHalo"];
    take(halo, "alpha", t.halo, 1.0);
    take(halo, "takeoverAlpha", t.takeoverHalo, 1.0);
    take(halo, "blurRadiusNormOfLineHeight", t.haloBlur, 0.5);
    const Json& shadow = style["dropShadow"];
    rgbColour(shadow["colorRgb"], t.shadow);
    take(shadow, "alpha", t.shadowAlpha, 1.0);
    take(shadow, "offsetXNormOfLineHeight", t.shadowX, 0.5);
    take(shadow, "offsetYNormOfLineHeight", t.shadowY, 0.5);
    take(shadow, "blurRadiusNormOfLineHeight", t.shadowBlur, 0.5);
    const Json& cabinet = v["ledTextSizing"]["cabinet"];
    const Json& top = cabinet["window1"];
    take(top, "verticalInsetFrac", t.topInset, 0.45);
    take(top, "verticalInsetPxAt960H", t.topInsetMost, 100.0);
    take(top, "singleLineHeightFracOfInnerH", t.topOne, 1.0);
    take(top, "twoLineEachLineHeightFracOfInnerH", t.topTwo, 1.0);
    take(top, "twoLineCenterOffsetFracOfInnerH", t.topApart, 0.5);
    const Json& second = cabinet["window2"];
    take(second, "verticalInsetFrac", t.secondInset, 0.45);
    take(second, "verticalInsetPxAt960H", t.secondInsetMost, 100.0);
    take(second, "lineHeightFracOfInnerH", t.secondLine, 1.0);
    const Json& third = cabinet["window3"];
    take(third, "line1HeightNormOfCabinetH", t.thirdTitle, 0.2);
    take(third, "line2HeightNormOfCabinetH", t.thirdSub, 0.2);
    float letters = static_cast<float>(t.topOneLetters);
    take(v["cabinetWindow1TitleWrapRule"], "singleLineWhenCharsAtMost", letters, 64.0);
    t.topOneLetters = static_cast<std::size_t>(letters);
    const Json& rule = v["widePanelWindow3LineRule"];
    take(rule, "titleHorizCondenseMin", t.thirdTitleNarrowest, 1.0);
    take(rule, "subtitleHorizCondenseMin", t.thirdSubNarrowest, 1.0);
    take(rule, "subtitleWrapToTwoLinesWhenSingleLineCapPtBelow", t.thirdWrapBelow, 40.0);
    take(rule, "threeLineCapScale", t.thirdThreeScale, 1.0);
    take(rule, "verticalMarginInsetPt", t.thirdMargin, 40.0);
    const Json& strip = v["phoneStripMessageFrameSpec"];
    take(strip, "outerFrameStrokePt", t.stripFrame, 10.0);
    take(strip, "innerGlowStrokePt", t.stripGlow, 10.0);
    take(strip, "innerGlowAlpha", t.stripGlowAlpha, 1.0);
    take(strip, "frameInsetPt", t.stripFrameInset, 10.0);
    take(strip, "leftBayTextHorizontalPaddingPt", t.stripWidePadding, 40.0);
    take(strip, "rightBayTextHorizontalPaddingPt", t.stripSmallPadding, 40.0);
    take(strip, "verticalInsetPt", t.stripInset, 20.0);
    take(strip, "leftBayHeightFillRatio", t.stripWideFill, 1.0);
    take(strip, "rightBayHeightFillRatio", t.stripSmallFill, 1.0);
    take(strip, "minCapPt", t.stripLeastCap, 40.0);
    constexpr std::array<const char*, 3> kModes{"message_bay", "strip_banner",
                                                "full_board_takeover"};
    for (std::size_t i = 0; i < kModes.size(); ++i) {
      LetterRules::Weight& w = t.stripWeights[i];
      w = {t.stripWideFill, t.stripSmallFill, t.stripFrame, 1.0F,
           t.stripGlow,     t.stripGlowAlpha};
      const Json& own = strip["tierEmphasis"][kModes[i]];
      take(own, "leftBayHeightFillRatio", w.wideFill, 1.0);
      take(own, "rightBayHeightFillRatio", w.smallFill, 1.0);
      take(own, "outerFrameStrokePt", w.frame, 10.0);
      take(own, "outerFrameAlpha", w.frameAlpha, 1.0);
      take(own, "innerGlowStrokePt", w.glow, 10.0);
      take(own, "innerGlowAlpha", w.glowAlpha, 1.0);
      take(own, "haloAlpha", w.halo, 1.0);
      take(own, "enterScalePeak", w.peak, 4.0);
    }
    const Json& rest = v["cabinetWindowsAtRest"];
    t.rest = rest["enabled"].isNull() || rest["enabled"].boolean();
    hexColour(rest["fillHex"], t.restFill, t.restAlpha);
    const Json& lines = rest["scanlines"];
    take(lines, "stepPx", t.restStep, 64.0);
    take(lines, "darkeningAlpha", t.restDarkening, 1.0);
    if (!lines["enabled"].isNull() && !lines["enabled"].boolean()) {
      t.restStep = 0.0F;
    }
    const Json& phone = v["phoneStripWindowsAtRest"];
    t.stripRest = phone.isObject() && (phone["enabled"].isNull() || phone["enabled"].boolean());
    hexColour(phone["fillHex"], t.stripRestFill, t.stripRestAlpha);
    const Json& dark = phone["scanlines"];
    take(dark, "stepPx", t.stripRestStep, 64.0);
    take(dark, "darkeningAlpha", t.stripRestDarkening, 1.0);
    if (!dark["enabled"].isNull() && !dark["enabled"].boolean()) {
      t.stripRestStep = 0.0F;
    }
  }

  // "#RRGGBB" or "#RRGGBBAA"; anything else leaves what was there.
  static void hexColour(const Json& v, Tone& tone, std::uint8_t& alpha) {
    const std::string_view hex = v.string();
    if ((hex.size() != 7 && hex.size() != 9) || hex.front() != '#') {
      return;
    }
    std::uint32_t value = 0;
    const auto [end, failed] = std::from_chars(hex.data() + 1, hex.data() + hex.size(), value, 16);
    if (failed != std::errc() || end != hex.data() + hex.size()) {
      return;
    }
    if (hex.size() == 9) {
      alpha = static_cast<std::uint8_t>(value);
      value >>= 8U;
    }
    tone = {static_cast<std::uint8_t>(value >> 16U), static_cast<std::uint8_t>(value >> 8U),
            static_cast<std::uint8_t>(value)};
  }

  std::vector<Key> keys(const Json& v, const std::string& what, double low, double high) {
    std::vector<Key> out;
    float last = 0.0F;
    if (v.items().size() > 64) {
      r.fail(what + ": too many keys");
      return out;
    }
    for (const Json& k : v.items()) {
      const Vec2 pair = r.point(k, what);
      if (pair.x < last || static_cast<double>(pair.y) < low || static_cast<double>(pair.y) > high) {
        r.fail(what + ": keys out of order or range");
        break;
      }
      last = pair.x;
      out.push_back({pair.x, pair.y});
    }
    return out;
  }

  void sceneSprite(const Json& v, BoardScene& scene) {
    SceneSprite s;
    const std::string what = "boardAnimations " + scene.name;
    const std::string sheet = r.text(v["sheet"], what + " sheet");
    const auto it = std::ranges::find(spec.sheets, sheet, &Sheet::id);
    if (it == spec.sheets.end()) {
      r.fail(what + ": no sheet called " + sheet);
      return;
    }
    s.sheet = static_cast<int>(it - spec.sheets.begin());
    for (const Json& f : v["frames"].items()) {
      const auto frame = std::ranges::find(it->frames, f.string());
      if (frame == it->frames.end() || s.frames.size() >= 64) {
        r.fail(what + ": no frame called " + std::string(f.string()) + " on " + sheet);
        return;
      }
      s.frames.push_back(static_cast<std::uint16_t>(frame - it->frames.begin()));
    }
    if (v["sizeMode"].string("window_height") != "window_height") {
      r.fail(what + ": only window_height sizes are read");
    }
    s.rate = field(v, "frameRateHz", 0.0F, 0.0, 120.0);
    s.order = field(v, "zOrder", 0.0F, -1000.0, 1000.0);
    s.ease = ease(v["ease"], Ease::Linear);
    s.additive = v["blend"].string() == "additive";
    s.x = keys(v["x"], what + " x", -10.0, 10.0);
    s.y = keys(v["y"], what + " y", -10.0, 10.0);
    s.scale = keys(v["scale"], what + " scale", 0.0, 10.0);
    s.rotate = keys(v["rotateDeg"], what + " rotateDeg", -36000.0, 36000.0);
    s.alpha = keys(v["alpha"], what + " alpha", 0.0, 1.0);
    if (!v["tint"].isNull()) {
      s.tinted = true;
      s.tint = colour(v["tint"], what + " tint");
    }
    scene.sprites.push_back(std::move(s));
  }

  // The scenes behind messages. The design has them on the cabinet only.
  void scenes(const Json& v) {
    if (v.members().size() > 64) {
      r.fail("too many boardAnimations");
      return;
    }
    for (const auto& [name, value] : v.members()) {
      BoardScene scene;
      scene.name = name;
      const std::string what = "boardAnimations " + scene.name;
      const std::string_view target = value["target"]["widePanel"].string("window1");
      scene.windows = target == "window2"       ? kSceneSecond
                      : target == "window3"     ? kSceneBays
                      : target == "all_windows" ? std::uint8_t{kSceneTitle | kSceneSecond | kSceneBays}
                                                : kSceneTitle;
      const Json& words = value["textBehavior"];
      scene.scrim = field(words, "darkenCenterScrimAlpha", 0.0F, 0.0, 1.0);
      scene.alpha = field(words, "widePanelAlpha", 1.0F, 0.0, 1.0);
      if (field(words, "textStartSec", 0.0F, 0.0, kLongest) > 0.0F) {
        warn(what + ": textStartSec is not read");
      }
      if (value["portraitStripEnabled"].boolean(false)) {
        warn(what + ": scenes are not drawn on a portrait strip");
      }
      scene.loop = value["loop"].boolean(true);
      scene.cycle = field(value, "cycleSec", 1.0F, 0.05, kLongest);
      const Json& still = value["reduceMotion"];
      scene.stillAt = field(still, "sampleAtSec", 0.0F, 0.0, kLongest);
      scene.stillAlpha = field(still, "alphaScale", 0.5F, 0.0, 1.0);
      scene.fadeIn = field(still, "fadeInSec", 0.0F, 0.0, 10.0);
      scene.fadeOut = field(still, "fadeOutSec", 0.0F, 0.0, 10.0);
      if (value["sprites"].items().size() > kSceneSprites) {
        r.fail(what + ": too many sprites");
        return;
      }
      for (const Json& sprite : value["sprites"].items()) {
        sceneSprite(sprite, scene);
      }
      std::ranges::stable_sort(scene.sprites, {}, &SceneSprite::order);
      spec.presentation.scenes.push_back(std::move(scene));
    }
  }

  void presentation(const Json& v) {
    Presentation& p = spec.presentation;
    const Json& gi = v["giBaseline"];
    static constexpr std::array<const char*, kLightStates> kStates{
        "attract",      "idlePlay", "modeActive", "multiballActive",
        "wizardActive", "tilt",     "gameOver",   "ballAtPlunger"};
    for (std::size_t i = 0; i < kLightStates; ++i) {
      p.gi[i] = field(gi, kStates[i], -1.0F, -1.0, 1.0);
    }
    if (const Json& waiting = gi["plungerIdle"]; !waiting.isNull()) {
      p.gi[static_cast<std::size_t>(LightState::Waiting)] =
          field(gi, "plungerIdle", -1.0F, -1.0, 1.0);
    }
    p.spinnerClimb = field(v["toyMotion"], "spinnerPitchRiseSemitonesPerRev", 0.0F, 0.0, 12.0);
    p.spinnerHighest = field(v["toyMotion"], "spinnerPitchRiseMaxSemitones", 0.0F, 0.0, 24.0);
    if (v["ringCenter"].isArray()) {
      p.ringCenter = r.point(v["ringCenter"], "ringCenter");
    }
    p.tintWash = field(v, "tintWash", p.tintWash, 0.0, 0.25);
    p.washInShape = v["backgroundTransparency"]["enabled"].boolean(false);
    const Json& lamp = v["lampRendering"];
    if (!lamp.isNull()) {
      p.lamps = true;
      p.unlitAlpha = field(lamp, "unlitAlpha", p.unlitAlpha, 0.0, 1.0);
      p.unlitBrightness = field(lamp, "unlitBrightness", p.unlitBrightness, 0.0, 1.0);
      p.litAlpha = field(lamp, "litAlpha", p.litAlpha, 0.0, 1.0);
      p.litBrightness = field(lamp, "litBrightness", p.litBrightness, 0.0, 2.0);
      const Json& halo = lamp["litAdditiveHalo"];
      if (halo["enabled"].boolean()) {
        p.haloRadius = field(halo, "radiusMultiplier", 1.0F, 0.0, 8.0);
        p.haloAlpha = field(halo, "alpha", 0.5F, 0.0, 1.0);
      }
      const Json& arrow = lamp["shotArrowLitHalo"];
      p.arrowHaloRadius = field(arrow, "radiusMultiplier", 0.0F, 0.0, 8.0);
      p.arrowHaloAlpha = field(arrow, "alpha", 0.5F, 0.0, 1.0);
      p.arrowCollarPx = field(arrow, "darkCollarPx", 0.0F, 0.0, 32.0);
      p.arrowCollarAlpha = field(arrow, "darkCollarOpacity", 0.0F, 0.0, 1.0);
      std::uint8_t unused = 255;
      hexColour(arrow["darkCollarColor"], p.arrowCollar, unused);
    }
    const Json& bloom = v["flasherRendering"]["litAdditiveBloom"];
    p.bloomRadius = field(bloom, "radiusUnits", 0.0F, 0.0, 1000.0);
    p.bloomAlpha = field(bloom, "alpha", p.bloomAlpha, 0.0, 1.0);
    p.bloomRays = bloom["starburstRays"].isNull() || bloom["starburstRays"].boolean();
    const Json& still = v["reduceMotion"];
    p.fadeSeconds = field(still, "replaceStrobesWithFadeSec", 0.0F, 0.0, 10.0);
    p.maxFlashHz = field(still, "maxFlashHz", 0.0F, 0.0, 120.0);
    p.toySpinScale = field(still, "continuousToySpinScale", 1.0F, 0.0, 1.0);
    // Beside the lamps' own settings, or among them.
    p.maxLargeFlashHz = field(v["lampRendering"], "maxLargeFlashHz", 0.0F, 0.0, 120.0);
    p.maxLargeFlashHz = field(v, "maxLargeFlashHz", p.maxLargeFlashHz, 0.0, 120.0);
    const Json& shake = v["shake"];
    p.shakeDecay = field(shake, "decay", p.shakeDecay, 0.0, 100.0);
    p.shakeAcross = field(shake, "yShare", p.shakeAcross, 0.0, 10.0);
    p.shakeRate = field(shake, "yRate", p.shakeRate, 0.0, 10.0);
    style(v["popupStyles"]["score_pop"], p.scorePop);
    style(v["popupStyles"]["banner_slam"], p.banner);
    const Json& hud = v["hudMotion"];
    p.marqueeHz = field(hud, "marqueeBulbsHz", p.marqueeHz, 0.0, 30.0);
    scenes(v["boardAnimations"]);
    trail(v["ballTrail"]);
    const Json& readout = v["baselineStatusDisplay"];
    if (readout.isNull()) {
      statusTemplates(v["hudChoreography"]["baselineStatusDisplay"], p.status);
      return;
    }
    if (!readout["enabled"].boolean()) {
      return;
    }
    statusLines(readout, p.status);
    const auto words = [&](const Json& from, std::string_view group) {
      for (const auto& [name, word] : from.members()) {
        if (p.statusWords.size() < 128) {
          p.statusWords.emplace_back(std::string(group) + "." + std::string(name),
                                     r.text(word, "status word", false));
        }
      }
    };
    const Json& names = readout["shortNames"];
    words(names["modes"], "modes");
    words(names["multiballsWide"], "multiballsWide");
    words(names["multiballsStrip"], "multiballsStrip");
    words(readout["modeGoals"], "goals");
    if (!names["wizardWide"].isNull()) {
      p.statusWords.emplace_back("wizardWide", r.text(names["wizardWide"], "status word", false));
    }
  }

  void statusLines(const Json& readout, std::vector<StatusLines>& into) {
    for (const auto& [state, lines] : readout["widePanelLines"].members()) {
      if (into.size() >= 32 || lines.items().size() != 2) {
        continue;
      }
      into.push_back({std::string(state), r.text(lines.items()[0], "status line", false),
                      r.text(lines.items()[1], "status line", false),
                      r.text(readout["portraitStripRightBay"][state], "status strip", false)});
    }
  }

  // The same lines as a design's hudChoreography spells them: a template per
  // state for each of the two screens.
  void statusTemplates(const Json& readout, std::vector<StatusLines>& into) {
    for (const auto& [state, lines] : readout["widePanelTemplates"].members()) {
      if (into.size() >= 32) {
        break;
      }
      into.push_back({std::string(state), r.text(lines["line1"], "status line", false),
                      r.text(lines["line2"], "status line", false),
                      r.text(readout["portraitStripTemplates"][state], "status strip", false)});
    }
  }

  void statusStyle(const Json& readout, Policy& p) {
    if (!readout["enabled"].boolean()) {
      return;
    }
    statusLines(readout, p.status);
    StatusStyle& s = p.board.status;
    std::uint8_t unused = 255;
    const Json& style = readout["style"];
    const Json& wide = style["widePanel"];
    hexColour(wide["line1Color"], s.line1, unused);
    hexColour(wide["line2Color"], s.line2, unused);
    hexColour(wide["hurryUpValueColor"], s.hurry, unused);
    hexColour(wide["backdropFill"], s.glass, s.wideAlpha);
    const Json& bay = style["portraitStripRightBay"];
    hexColour(bay["textColor"], s.strip, unused);
    hexColour(bay["idleTelemetryColor"], s.idle, unused);
    hexColour(bay["backdropFill"], s.glass, s.stripAlpha);
    const Json& moves = style["transitions"];
    s.appear = field(moves["appear"], "seconds", s.appear, 0.0, 2.0);
    s.change = field(moves["stateChange"], "seconds", s.change, 0.0, 2.0);
    s.leave = field(moves["leave"], "seconds", s.leave, 0.0, 2.0);
    s.reduced = field(moves["reduceMotion"], "seconds", s.reduced, 0.0, 2.0);
    const Json& collar = readout["shotArrowLitHaloDefaults"];
    p.collarPx = field(collar, "darkCollarPx", 0.0F, 0.0, 32.0);
    hexColour(collar["darkCollarColor"], p.collar, unused);
    p.collarAlpha = field(collar, "darkCollarOpacity", 0.0F, 0.0, 1.0);
  }

  void transition(const Json& v, Transition& into) {
    const std::string_view type = v["type"].string();
    if (type != "fade" && type != "slide") {
      r.fail("transition type: not fade or slide");
      return;
    }
    into.type = type == "fade" ? Transition::Type::Fade : Transition::Type::Slide;
    into.seconds = r.number(v["seconds"], "transition seconds", 0.01, 10.0);
    into.ease = ease(v["ease"], Ease::Linear);
    static constexpr std::array<std::string_view, 4> kSides{"left", "right", "top", "bottom"};
    const auto side = std::ranges::find(kSides, v["from"].string("bottom"));
    if (side == kSides.end()) {
      r.fail("transition from: not left, right, top or bottom");
    } else {
      into.from = static_cast<Transition::From>(side - kSides.begin());
    }
    if (!v["color"].isNull()) {
      into.colour = colour(v["color"], "transition color");
    }
  }
};

}  // namespace

void readShows(const Json& doc, TableSpec& spec, std::string& error) {
  ShowReader in{Reader{error}, spec, {}, {}};
  in.tables(doc);
  in.presentation(doc["presentation"]);
  in.policy(doc["showPolicy"]);
  const Json& shows = doc["shows"];
  if (!shows.isNull() && (!shows.isArray() || shows.items().size() > kMaxShows)) {
    in.r.fail("shows is not a list of at most 256");
    return;
  }
  for (const Json& v : shows.items()) {
    in.show(v);
  }
  in.ambient(spec.designRules["ambientPlayShow"]);
  for (const auto& [name, value] : doc["transitions"].members()) {
    if (name == "picker->table") {
      in.transition(value, spec.transitions.toTable);
    } else if (name == "pause") {
      in.transition(value, spec.transitions.pause);
    } else if (name == "gameOver" || name == "game_over") {
      in.transition(value, spec.transitions.gameOver);
    } else {
      in.warn("transition \"" + name + "\" is not played");
    }
  }
}

}  // namespace pinball::pack
