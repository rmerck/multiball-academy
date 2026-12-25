#include "core/pack/TableSpec.hpp"

#include <algorithm>
#include <cmath>
#include <array>
#include <utility>

#include "core/pack/Json.hpp"
#include "core/pack/Reader.hpp"
#include "core/pack/TableScript.hpp"

namespace pinball::pack {

namespace {

constexpr std::array<std::pair<std::string_view, Element::Kind>, 15> kKinds{{
    {"wall", Element::Kind::Wall},
    {"post", Element::Kind::Post},
    {"bumper", Element::Kind::Bumper},
    {"kicker", Element::Kind::Kicker},
    {"target", Element::Kind::Target},
    {"drop", Element::Kind::Drop},
    {"sensor", Element::Kind::Sensor},
    {"hole", Element::Kind::Hole},
    {"flipper", Element::Kind::Flipper},
    {"drain", Element::Kind::Drain},
    {"rail", Element::Kind::Rail},
    {"spinner", Element::Kind::Spinner},
    {"oneway", Element::Kind::OneWay},
    {"captive", Element::Kind::Captive},
    {"riser", Element::Kind::Riser},
}};

// "takes": [files], or "file": one.
std::vector<std::string> readTakes(Reader& r, const Json& v) {
  std::vector<std::string> takes;
  for (const Json& t : v["takes"].items()) {
    takes.push_back(r.text(t, "sound.takes"));
  }
  if (takes.empty() && !v["file"].isNull()) {
    takes.push_back(r.text(v["file"], "sound.file"));
  }
  if (takes.size() > 16) {
    r.fail("too many takes of a sound");
  }
  return takes;
}

// [standing still, at full speed].
SpeedCurve readCurve(Reader& r, const Json& v, std::string_view what, double least, double most) {
  if (v.isNull()) {
    return {};
  }
  const Vec2 value = r.point(v, what);
  const auto outside = [least, most](float x) {
    return static_cast<double>(x) < least || static_cast<double>(x) > most;
  };
  if (outside(value.x) || outside(value.y)) {
    r.fail("sound: out of range: " + std::string(what));
  }
  return {value.x, value.y, true};
}

SoundMix readMix(Reader& r, const Json& v) {
  SoundMix mix;
  const auto number = [&r, &v](std::string_view key, float fallback, double least, double most) {
    return r.optional(v[key], key, static_cast<double>(fallback), least, most);
  };
  mix.sfxGain = number("sfxGain", 1.0F, 0.0, 4.0);
  mix.musicGain = number("musicGain", 1.0F, 0.0, 4.0);
  mix.voiceGain = number("voiceGain", 1.0F, 0.0, 4.0);
  mix.loopGain = number("loopGain", 1.0F, 0.0, 4.0);
  const float master = number("masterGain", 1.0F, 0.0, 4.0);
  for (float* gain : {&mix.sfxGain, &mix.musicGain, &mix.voiceGain, &mix.loopGain}) {
    *gain *= master;
  }
  mix.crossfadeSeconds =
      number(v["musicCrossfadeSec"].isNull() ? "crossfade" : "musicCrossfadeSec",
             ClipMixer::kCrossfadeSeconds, 0.001, 30.0);
  mix.pauseFadeSeconds = number("pauseFadeSec", ClipMixer::kPauseFadeSeconds, 0.001, 5.0);
  mix.maxVoices = r.integer(v["maxVoices"], "maxVoices", static_cast<int>(ClipMixer::kVoices), 1,
                            static_cast<int>(ClipMixer::kMostVoices));
  mix.maxCallouts = r.integer(v["maxConcurrentCallouts"], "maxConcurrentCallouts", 1, 0, 8);
  if (!v["duckMusicDbOnCallout"].isNull()) {
    mix.calloutDuck = {number("duckMusicDbOnCallout", 0.0F, -60.0, 0.0),
                       number("duckAttackSec", 0.0F, 0.0, 5.0),
                       number("duckReleaseSec", 0.0F, 0.0, 5.0)};
  }
  // First in the list gives way last.
  const std::vector<Json>& order = v["priorityOrder"].items();
  for (std::size_t i = 0; i < order.size() && i < 8; ++i) {
    const int rank = static_cast<int>(8 - i);
    if (order[i].string() == "callout") {
      mix.calloutRank = rank;
    } else if (order[i].string() == "mechanical") {
      mix.effectRank = rank;
    }
  }
  return mix;
}

SoundFile readSound(Reader& r, const Json& v) {
  SoundFile s;
  s.name = r.text(v["name"], "sound.name");
  s.takes = readTakes(r, v);
  s.gain = r.optional(v["gain"], "gain", 1.0, 0.0, 4.0);
  s.music = v["music"].boolean();
  s.loop = !s.music && v["loop"].boolean();
  s.callout = v["callout"].boolean();
  s.cooldownSeconds = r.optional(v["cooldownSec"], "cooldownSec", 0.0, 0.0, 600.0);
  s.loopStart = static_cast<std::uint32_t>(r.optional(v["loopStart"], "loopStart", 0, 0, 1.0e8));
  s.loopEnd = static_cast<std::uint32_t>(r.optional(v["loopEnd"], "loopEnd", 0, 0, 1.0e8));
  for (const Json& b : v["strength"].items()) {
    s.bands.push_back({r.optional(b["from"], "from", 0.0, 0.0, 100000.0),
                       r.optional(b["gain"], "gain", 1.0, 0.0, 4.0), readTakes(r, b)});
    s.bands.back().gainRange = readCurve(r, b["gainRange"], "gain", 0.0, 4.0);
    s.bands.back().pitchRange = readCurve(r, b["pitchRange"], "pitch", 0.25, 4.0);
    if (s.bands.back().takes.empty()) {
      r.fail("sound '" + s.name + "': a strength band has no file");
    }
    if (s.bands.size() > 1 && s.bands.back().atLeast <= s.bands[s.bands.size() - 2].atLeast) {
      r.fail("sound '" + s.name + "': strength bands are not slowest first");
    }
  }
  for (const Json& l : v["layers"].items()) {
    s.layers.push_back({r.optional(l["delayMs"], "delayMs", 0.0, 0.0, 5000.0) / 1000.0F,
                        r.optional(l["gain"], "gain", 1.0, 0.0, 4.0), readTakes(r, l)});
    if (s.layers.back().takes.empty()) {
      r.fail("sound '" + s.name + "': a layer has no file");
    }
  }
  if (s.bands.size() > 8 || s.layers.size() > 4) {
    r.fail("sound '" + s.name + "': too many bands or layers");
  }
  s.byPress = v["strengthInput"].string() == "pressStrength01";
  s.gainByStrength = readCurve(r, v["gainByStrength"], "gain", 0.0, 4.0);
  s.gainBySpeed = readCurve(r, v["gainBySpeed"], "gain", 0.0, 4.0);
  s.pitchBySpeed = readCurve(r, v["pitchBySpeed"], "pitch", 0.25, 4.0);
  s.pitchJitter = r.optional(v["pitchJitter"], "pitchJitter", 0.0, 0.0, 0.5);
  if (v["pan"].string() == "element") {
    s.panByElement = true;
  } else {
    s.pan = r.optional(v["pan"], "pan", 0.0, -1.0, 1.0);
  }
  s.priority = r.integer(v["priority"], "priority", 0, -100, 100);
  if (const Json& d = v["duckMusic"]; !d.isNull()) {
    s.duck = {r.number(d["db"], "duckMusic.db", -60.0, 0.0),
              r.number(d["attack"], "duckMusic.attack", 0.001, 5.0),
              r.number(d["release"], "duckMusic.release", 0.001, 5.0)};
  }
  if (const Json& stems = v["stems"]; !stems.isNull()) {
    for (const Json& t : stems.items()) {
      s.stems.push_back({r.text(t["name"], "stem.name"), r.text(t["file"], "stem.file"),
                         r.optional(t["gain"], "gain", 1.0, 0.0, 4.0),
                         t["on"].isNull() || t["on"].boolean()});
    }
    if (!s.music || !v["file"].isNull() || !s.takes.empty()) {
      r.fail("sound '" + s.name + "': stems are for music, in place of its file");
    }
    if (s.stems.empty() || s.stems.size() > ClipMixer::kTracks) {
      r.fail("sound '" + s.name + "': a song has one to eight stems");
    }
    for (auto it = s.stems.begin(); it != s.stems.end(); ++it) {
      if (std::ranges::find(s.stems.begin(), it, it->name, &Stem::name) != it) {
        r.fail("sound '" + s.name + "': two stems of one name");
      }
    }
    if (!v["bpm"].isNull()) {
      s.bpm = r.number(v["bpm"], "bpm", 20.0, 400.0);
    }
    s.beatsPerBar = r.integer(v["beatsPerBar"], "beatsPerBar", 4, 1, 16);
    if (!s.stems.empty()) {
      s.file = s.stems.front().file;  // Light shows know it by this.
    }
  } else if (!v["file"].isNull()) {
    s.file = r.text(v["file"], "sound.file");  // Light shows know it by this.
  } else if (!s.takes.empty()) {
    s.file = s.takes.front();
  } else if (!s.bands.empty()) {
    s.file = s.bands.front().takes.empty() ? std::string() : s.bands.front().takes.front();
  } else {
    r.fail("sound '" + s.name + "' has no file");
  }
  return s;
}

Element readElement(Reader& r, const Json& v) {
  Element e;
  const std::string_view type = v["type"].string();
  const auto kind =
      std::ranges::find(kKinds, type, &std::pair<std::string_view, Element::Kind>::first);
  if (kind == kKinds.end()) {
    r.fail("element type '" + std::string(type) + "' is not known");
    return e;
  }
  e.kind = kind->second;
  e.id = r.text(v["id"], "element.id",
                e.kind != Element::Kind::Wall && e.kind != Element::Kind::Drain);
  e.level = r.integer(v["level"], "element.level", 0, 0, 1);
  e.restitution = r.optional(v["restitution"], "restitution", 0.4, 0.0, 1.5);
  e.motion = r.motion(v["motion"]);
  e.startsDown = v["down"].boolean();
  if (!v["toLevel"].isNull()) {
    e.toLevel = r.integer(v["toLevel"], "toLevel", 0, 0, 1);
  }
  switch (e.kind) {
    case Element::Kind::Wall:
    case Element::Kind::Kicker:
    case Element::Kind::Target:
    case Element::Kind::Drop: {
      for (const Json& p : v["points"].items()) {
        e.points.push_back(r.point(p, "element.points"));
      }
      e.closed = v["closed"].boolean();
      const bool wall = e.kind == Element::Kind::Wall;
      if (e.points.size() < 2 || e.points.size() > 1024 || (!wall && e.points.size() != 2)) {
        r.fail("element '" + e.id + "': wrong number of points");
      }
      e.radius = r.optional(v["radius"], "radius", 2.0, 0.1, 1000.0);
      if (e.kind == Element::Kind::Kicker) {
        e.kick = r.optional(v["kick"], "kick", 450.0, 0.0, 10000.0);
      }
      break;
    }
    case Element::Kind::Post:
    case Element::Kind::Bumper:
    case Element::Kind::Sensor:
    case Element::Kind::Hole:
      e.center = r.point(v["center"], "element.center");
      e.radius = r.number(v["radius"], "element.radius", 0.5, 2000.0);
      if (e.kind == Element::Kind::Bumper) {
        e.kick = r.optional(v["kick"], "kick", 550.0, 0.0, 10000.0);
      }
      if (e.kind == Element::Kind::Sensor) {  // For a script that kicks from it.
        e.kick = r.optional(v["kick"], "kick", 0.0, 0.0, 10000.0);
      }
      if (e.kind == Element::Kind::Post) {
        e.minRebound = r.optional(v["minRebound"], "minRebound", 0.0, 0.0, 10000.0);
      }
      if (e.kind == Element::Kind::Hole) {
        e.holdSeconds = r.optional(v["hold"], "hold", 1.0, 0.0, 30.0);
        e.exit = v["exit"].isNull() ? e.center : r.point(v["exit"], "exit");
        e.exitVelocity = r.point(v["exitVelocity"], "exitVelocity");
      }
      break;
    case Element::Kind::Flipper: {
      e.upSpeedMin = r.optional(v["upSpeedMin"], "flipper.upSpeedMin", 0.0, 0.0, 60.0);
      e.upSpeedMax = r.optional(v["upSpeedMax"], "flipper.upSpeedMax", 0.0, 0.0, 60.0);
      e.upSpeedExponent =
          r.optional(v["upSpeedExponent"], "flipper.upSpeedExponent", 0.85, 0.1, 5.0);
      e.returnSpeed = r.optional(v["returnSpeed"], "flipper.returnSpeed", 0.0, 0.0, 60.0);
      e.center = r.point(v["pivot"], "flipper.pivot");
      e.length = r.number(v["length"], "flipper.length", 1.0, 2000.0);
      e.radius = r.number(v["baseRadius"], "flipper.baseRadius", 0.5, 200.0);
      e.tipRadius = r.number(v["tipRadius"], "flipper.tipRadius", 0.5, 200.0);
      e.restDeg = r.number(v["restDeg"], "flipper.restDeg", -360.0, 360.0);
      e.activeDeg = r.number(v["activeDeg"], "flipper.activeDeg", -360.0, 360.0);
      const std::string_view side = v["button"].string();
      if (side != "left" && side != "right") {
        r.fail("flipper.button: not left or right");
      }
      e.rightSide = side == "right";
      break;
    }
    case Element::Kind::Rail: {
      const auto path = [&r](const Json& list, std::vector<Vec2>& into) {
        for (const Json& p : list.items()) {
          into.push_back(r.point(p, "rail.points"));
        }
      };
      path(v["points"], e.points);
      path(v["altPoints"], e.altPoints);
      e.into = r.text(v["into"], "rail.into", false);
      e.join = r.text(v["join"], "rail.join", false);
      if (e.points.size() < 2 || e.points.size() > 1024 || e.altPoints.size() == 1 ||
          e.altPoints.size() > 1024) {
        r.fail("rail '" + e.id + "': wrong number of points");
        e.points.resize(2);
      }
      if (!e.join.empty()) {
        float length = 0.0F;
        for (std::size_t i = 1; i < e.points.size(); ++i) {
          length += std::hypot(e.points[i].x - e.points[i - 1].x, e.points[i].y - e.points[i - 1].y);
        }
        e.joinAt = r.number(v["joinAt"], "rail.joinAt", 1.0, static_cast<double>(length));
        if (!e.into.empty()) {
          r.fail("rail '" + e.id + "': ends in a hole or runs on, not both");
        }
      }
      e.center = e.points.front();
      e.radius = r.number(v["radius"], "rail.radius", 0.5, 2000.0);
      e.minSpeed = r.optional(v["minSpeed"], "rail.minSpeed", 0.0, 0.0, 10000.0);
      e.crest = r.optional(v["crest"], "rail.crest", 0.0, 0.0, kMaxCoordinate);
      e.climb = r.optional(v["climb"], "rail.climb", 0.0, 0.0, 20000.0);
      e.maxSpeed = r.optional(v["maxSpeed"], "rail.maxSpeed", 800.0, 50.0, 10000.0);
      e.zLayer = r.integer(v["zLayer"], "rail.zLayer", -1, -1, 100);
      e.ballZLayer = r.integer(v["ballZLayer"], "rail.ballZLayer", -1, -1, 100);
      e.joinZLayer = r.integer(v["joinZLayer"], "rail.joinZLayer", e.zLayer, -1, 100);
      e.joinBallZLayer =
          r.integer(v["joinBallZLayer"], "rail.joinBallZLayer", e.ballZLayer, -1, 100);
      break;
    }
    case Element::Kind::Spinner:
      e.center = r.point(v["center"], "spinner.center");
      e.radius = r.number(v["radius"], "spinner.radius", 0.5, 2000.0);
      break;
    case Element::Kind::OneWay:
    case Element::Kind::Captive:
      for (const Json& p : v["points"].items()) {
        e.points.push_back(r.point(p, "element.points"));
      }
      if (e.points.size() != 2) {
        r.fail("element '" + e.id + "': wrong number of points");
        e.points.resize(2);
      }
      if (e.kind == Element::Kind::OneWay) {
        e.pass = r.point(v["pass"], "oneway.pass");
        e.radius = r.optional(v["radius"], "radius", 2.0, 0.1, 1000.0);
      } else {
        e.center = e.points.front();
        e.radius = r.number(v["radius"], "captive.radius", 0.5, 200.0);
      }
      break;
    case Element::Kind::Riser:
      for (const Json& p : v["points"].items()) {
        e.points.push_back(r.point(p, "riser.points"));
      }
      for (const Json& p : v["opening"].items()) {
        e.opening.push_back(r.point(p, "riser.opening"));
      }
      if (e.points.empty()) {
        e.center = r.point(v["center"], "riser.center");
        e.radius = r.number(v["radius"], "riser.radius", 0.5, 2000.0);
      } else {
        e.radius = r.optional(v["radius"], "radius", 2.0, 0.1, 1000.0);
        if (e.points.size() < 3 || e.points.size() > 1024) {
          r.fail("riser '" + e.id + "': an outline needs three points or more");
        }
        // Its middle, for where it sounds from.
        for (const Vec2 p : e.points) {
          e.center.x += p.x / static_cast<float>(e.points.size());
          e.center.y += p.y / static_cast<float>(e.points.size());
        }
      }
      if (!e.opening.empty() && (e.opening.size() < 3 || e.opening.size() > 1024)) {
        r.fail("riser '" + e.id + "': an opening needs three points or more");
      }
      e.riseSeconds = r.optional(v["seconds"], "riser.seconds", 0.6, 0.05, 10.0);
      e.holdSeconds = r.optional(v["hold"], "riser.hold", 0.0, 0.0, 600.0);
      e.kick = r.optional(v["kick"], "riser.kick", 0.0, 0.0, 10000.0);
      e.solidUntil = r.optional(v["solidUntilLowerHeightFrac"], "solidUntilLowerHeightFrac",
                                1.0, 0.0, 1.0);
      if (!v["hatchCloseAtLowerHeightFrac"].isNull()) {
        e.hatchClose = r.number(v["hatchCloseAtLowerHeightFrac"], "hatchCloseAtLowerHeightFrac",
                                0.0, 1.0);
      }
      if (!v["rise"].isNull()) {
        e.rise = r.point(v["rise"], "riser.rise");
      }
      break;
    case Element::Kind::Drain:
      e.center = r.point(v["center"], "drain.center");
      e.size = r.point(v["size"], "drain.size");
      break;
  }
  return e;
}

Action readAction(Reader& r, const Json& v) {
  struct Form {
    std::string_view key;
    Action::Type type;
    bool named;  // The value is a name; otherwise a number.
  };
  static constexpr std::array<Form, 15> kForms{{
      {"score", Action::Type::Score, false},
      {"lamp", Action::Type::Lamp, true},
      {"count", Action::Type::Count, true},
      {"resetCount", Action::Type::ResetCount, true},
      {"multiball", Action::Type::Multiball, false},
      {"ballSave", Action::Type::BallSave, false},
      {"multiplier", Action::Type::Multiplier, false},
      {"extraBall", Action::Type::ExtraBall, false},
      {"resetDrops", Action::Type::ResetDrops, true},
      {"play", Action::Type::Play, true},
      {"sound", Action::Type::Sound, true},
      {"music", Action::Type::Music, true},
      {"message", Action::Type::Message, true},
      {"raise", Action::Type::Raise, true},
      {"lower", Action::Type::Lower, true},
  }};
  Action a;
  for (const Form& form : kForms) {
    const Json& field = v[form.key];
    if (field.isNull()) {
      continue;
    }
    a.type = form.type;
    if (form.named) {
      a.target = r.text(field, form.key);
    } else {
      a.value = static_cast<std::int64_t>(r.optional(field, form.key, 0, 0.0, 1.0e9));
    }
    if (a.type == Action::Type::Lamp) {
      const std::string_view state = v["state"].string("on");
      a.value = state == "off" ? 0 : state == "blink" ? 2 : 1;
      if (state != "off" && state != "on" && state != "blink") {
        r.fail("lamp state: not on, off or blink");
      }
    } else if (a.type == Action::Type::Count) {
      a.value = static_cast<std::int64_t>(r.optional(v["by"], "by", 1, -1.0e6, 1.0e6));
    }
    return a;
  }
  r.fail("an action names nothing the game can do");
  return a;
}

Condition readCondition(Reader& r, const Json& v) {
  Condition c;
  if (!v["lampOn"].isNull()) {
    c.type = Condition::Type::LampOn;
    c.target = r.text(v["lampOn"], "lampOn");
  } else if (!v["lampOff"].isNull()) {
    c.type = Condition::Type::LampOff;
    c.target = r.text(v["lampOff"], "lampOff");
  } else if (!v["count"].isNull()) {
    c.type = Condition::Type::CountAtLeast;
    c.target = r.text(v["count"], "count");
    c.value = static_cast<std::int64_t>(r.number(v["atLeast"], "atLeast", -1.0e9, 1.0e9));
  } else if (!v["multiball"].isNull()) {
    c.type = v["multiball"].boolean() ? Condition::Type::Multiball : Condition::Type::NoMultiball;
  } else {
    r.fail("a condition names nothing the game knows");
  }
  return c;
}

// A file beside the table: lower case names as AssetName allows them, with
// no folder of their own to climb out of.
bool safeFile(std::string_view name, std::string_view extension) {
  if (!name.ends_with(extension) || name.size() > 80 || name.starts_with('.') ||
      name.starts_with('/') || name.contains("..")) {
    return false;
  }
  return std::ranges::all_of(name, [](char c) {
    return (c >= 'a' && c <= 'z') || (c >= '0' && c <= '9') || c == '_' || c == '-' || c == '.' ||
           c == '/';
  });
}

template <typename T>
int indexOf(const std::vector<T>& items, std::string_view id) noexcept {
  for (std::size_t i = 0; i < items.size(); ++i) {
    if (items[i].id == id) {
      return static_cast<int>(i);
    }
  }
  return -1;
}

}  // namespace

int TableSpec::findElement(std::string_view elementId) const noexcept {
  return elementId.empty() ? -1 : indexOf(elements, elementId);
}
int TableSpec::findSource(std::string_view event, std::string_view prefix) const noexcept {
  const std::string_view name = event.substr(prefix.size());
  if (const int found = findElement(name); found >= 0 || prefix != "rail:" || name.empty()) {
    return found;
  }
  for (std::size_t i = 0; i < elements.size(); ++i) {
    if (elements[i].join == name) {
      return static_cast<int>(i);
    }
  }
  return -1;
}

const Tone* TableSpec::findColour(std::string_view name) const noexcept {
  for (const auto& [key, tone] : colours) {
    if (key == name) {
      return &tone;
    }
  }
  return nullptr;
}

int TableSpec::findLamp(std::string_view lampId) const noexcept { return indexOf(lamps, lampId); }
int TableSpec::findSprite(std::string_view spriteId) const noexcept {
  return indexOf(sprites, spriteId);
}

std::optional<TableSpec> loadTable(std::string_view json, std::string& error) {
  error.clear();
  const std::optional<Json> root = Json::parse(json);
  if (!root || !root->isObject()) {
    error = "not a JSON object";
    return std::nullopt;
  }
  const Json& doc = *root;
  Reader r{error};
  if (doc["format"].number() != 1.0) {
    error = "format is not 1";
    return std::nullopt;
  }
  TableSpec t;
  t.id = r.text(doc["id"], "id");
  if (!std::ranges::all_of(t.id, [](char c) {
        return (c >= 'a' && c <= 'z') || (c >= '0' && c <= '9') || c == '_' || c == '-';
      })) {
    r.fail("id: lower case letters, digits, _ and - only");
  }
  t.title = r.text(doc["title"], "title");
  t.width = r.number(doc["width"], "width", 100.0, 20000.0);
  t.height = r.number(doc["height"], "height", 100.0, 40000.0);
  t.ballRadius = r.number(doc["ballDiameter"], "ballDiameter", 2.0, 1000.0) * 0.5F;
  t.balls = r.integer(doc["balls"], "balls", 3, 1, 10);
  t.ballSaveSeconds = r.optional(doc["ballSaveSeconds"], "ballSaveSeconds", 0.0, 0.0, 120.0);
  t.tiltDecaySeconds = r.optional(doc["tiltDecaySeconds"], "tiltDecaySeconds", 5.0, 1.0, 120.0);

  const Json& plunger = doc["plunger"];
  t.ballStart = r.point(plunger["ball"], "plunger.ball");
  t.plungerTravel = r.optional(plunger["travel"], "plunger.travel", 40.0, 0.0, 2000.0);
  t.plungerMaxSpeed = r.optional(plunger["maxSpeed"], "plunger.maxSpeed", 1250.0, 100.0, 10000.0);
  // A table that does not say keeps three quarters of full.
  t.plungerMinSpeed = r.optional(plunger["minSpeed"], "plunger.minSpeed",
                                 0.75 * static_cast<double>(t.plungerMaxSpeed), 75.0,
                                 static_cast<double>(t.plungerMaxSpeed));
  if (!plunger["direction"].isNull()) {
    t.launchDirection = r.point(plunger["direction"], "plunger.direction");
  }

  const Json& art = doc["art"];
  t.background = r.text(art["background"], "art.background");
  t.overlay = r.text(art["overlay"], "art.overlay", false);
  t.backgroundLit = r.text(art["backgroundLit"], "art.backgroundLit", false);
  t.giMask = r.text(art["giMask"], "art.giMask", false);
  t.ballImage = r.text(art["ball"], "art.ball");
  t.ballImageSize = r.optional(art["ballSize"], "art.ballSize", static_cast<double>(t.ballRadius) * 2.0, 1.0, 2000.0);
  t.script = r.text(doc["script"], "script", false);
  if (const Json& design = doc["designRules"]; !design.isNull() && !design.isObject()) {
    r.fail("designRules: not an object");
  } else {
    t.designRules = design;
  }

  if (doc["elements"].items().size() > kMaxElements ||
      doc["sprites"].items().size() > kMaxElements || doc["lamps"].items().size() > kMaxElements ||
      doc["rules"].items().size() > 4096 || doc["sounds"].items().size() > 1024) {
    error = "too many parts";
    return std::nullopt;
  }
  for (const Json& v : doc["elements"].items()) {
    Element e = readElement(r, v);
    if (t.findElement(e.id) >= 0) {
      r.fail("element id used twice: " + e.id);
    }
    t.elements.push_back(std::move(e));
  }
  // Once all are read: a rail may be listed before the hole it ends in.
  for (const Element& e : t.elements) {
    if (!e.join.empty() &&
        (t.findElement(e.join) >= 0 ||
         std::ranges::count(t.elements, e.join, &Element::join) != 1)) {
      r.fail("rail '" + e.id + "': the part it runs on into has a name already used");
    }
    if (e.into.empty()) {
      continue;
    }
    const int hole = t.findElement(e.into);
    if (hole < 0 || t.elements[static_cast<std::size_t>(hole)].kind != Element::Kind::Hole ||
        !e.altPoints.empty()) {
      r.fail("rail '" + e.id + "': ends in a hole, and then cannot be diverted");
    }
  }
  for (const Json& v : doc["sprites"].items()) {
    Sprite s;
    s.id = r.text(v["id"], "sprite.id");
    s.image = r.text(v["image"], "sprite.image");
    s.columns = r.integer(v["columns"], "columns", 1, 1, 64);
    s.rows = r.integer(v["rows"], "rows", 1, 1, 64);
    s.frames = r.integer(v["frames"], "frames", s.columns * s.rows, 1, s.columns * s.rows);
    s.fps = r.optional(v["fps"], "fps", 12.0, 0.0, 120.0);
    s.loop = v["loop"].boolean(true);
    s.x = r.number(v["x"], "sprite.x", -kMaxCoordinate, kMaxCoordinate);
    s.y = r.number(v["y"], "sprite.y", -kMaxCoordinate, kMaxCoordinate);
    s.w = r.number(v["w"], "sprite.w", 0.0, kMaxCoordinate);
    s.h = r.number(v["h"], "sprite.h", 0.0, kMaxCoordinate);
    s.pivot = v["pivot"].isNull() ? Vec2{s.x + s.w * 0.5F, s.y + s.h * 0.5F}
                                  : r.point(v["pivot"], "sprite.pivot");
    s.layer = r.integer(v["layer"], "sprite.layer", 0, 0, 1);
    s.zLayer = r.integer(v["zLayer"], "sprite.zLayer", -1, -1, 100);
    for (const Json& part : v["layers"].items()) {
      SpriteLayer l;
      l.image = r.text(part["image"], "sprite.layers.image");
      l.zLayer = r.integer(part["zLayer"], "sprite.layers.zLayer", -1, 0, 100);
      if (part["zLayer"].isNull()) {
        r.fail("sprite layer without a zLayer: " + s.id);
      }
      l.opacity = r.optional(part["opacity"], "sprite.layers.opacity", 1.0, 0.0, 1.0);
      l.additive = part["blend"].string() == "additive";
      s.layers.push_back(std::move(l));
    }
    if (s.layers.size() > 8) {
      r.fail("sprite with too many layers: " + s.id);
    }
    s.order = r.integer(v["order"], "sprite.order", 0, -1000000, 1000000);
    s.angle = r.optional(v["angle"], "sprite.angle", 0.0, -360.0, 360.0);
    const int last = s.columns * s.rows - 1;
    s.frame = r.integer(v["frame"], "sprite.frame", 0, 0, last);
    s.hitFrame = r.integer(v["hitFrame"], "hitFrame", -1, -1, last);
    s.downFrame = r.integer(v["downFrame"], "downFrame", -1, -1, last);
    s.pressedFrame = r.integer(v["pressedFrame"], "pressedFrame", -1, -1, last);
    s.litFrame = r.integer(v["litFrame"], "litFrame", -1, -1, last);
    s.hitSeconds = r.optional(v["hitSeconds"], "hitSeconds", 0.12, 0.0, 10.0);
    s.motion = r.motion(v["motion"]);
    s.hiddenUntilPlayed = v["hidden"].boolean();
    if (const std::string_view follow = v["follow"].string(); follow == "plunger") {
      s.follow = Sprite::Follow::Plunger;
    } else if (!follow.empty()) {
      s.follow = Sprite::Follow::Element;
      s.element = t.findElement(follow);
      if (s.element < 0) {
        r.fail("sprite follows an element that is not there: " + std::string(follow));
      }
    }
    if (t.findSprite(s.id) >= 0) {
      r.fail("sprite id used twice: " + s.id);
    }
    t.sprites.push_back(std::move(s));
  }
  for (const Json& v : doc["lamps"].items()) {
    Lamp l;
    l.id = r.text(v["id"], "lamp.id");
    l.image = r.text(v["image"], "lamp.image");
    l.x = r.number(v["x"], "lamp.x", -kMaxCoordinate, kMaxCoordinate);
    l.y = r.number(v["y"], "lamp.y", -kMaxCoordinate, kMaxCoordinate);
    l.w = r.number(v["w"], "lamp.w", 0.0, kMaxCoordinate);
    l.h = r.number(v["h"], "lamp.h", 0.0, kMaxCoordinate);
    l.layer = r.integer(v["layer"], "lamp.layer", 0, 0, 1);
    l.columns = r.integer(v["columns"], "lamp.columns", 1, 1, 64);
    l.rows = r.integer(v["rows"], "lamp.rows", 1, 1, 64);
    l.frame = r.integer(v["frame"], "lamp.frame", 0, 0, l.columns * l.rows - 1);
    l.angle = r.optional(v["angle"], "lamp.angle", 0.0, -360.0, 360.0);
    l.offAlpha = r.optional(v["offAlpha"], "lamp.offAlpha", 0.0, 0.0, 1.0);
    l.offShade = r.optional(v["offShade"], "lamp.offShade", 1.0, 0.0, 1.0);
    l.glow = r.optional(v["glow"], "lamp.glow", 0.0, 0.0, 1.0);
    if (const Json& tint = v["tint"]; !tint.isNull()) {
      if (!tint.isArray() || tint.items().size() != 3) {
        r.fail("lamp.tint: not [red, green, blue]");
      } else {
        l.red = static_cast<std::uint8_t>(r.number(tint.items()[0], "lamp.tint", 0.0, 255.0));
        l.green = static_cast<std::uint8_t>(r.number(tint.items()[1], "lamp.tint", 0.0, 255.0));
        l.blue = static_cast<std::uint8_t>(r.number(tint.items()[2], "lamp.tint", 0.0, 255.0));
      }
    }
    if (t.findLamp(l.id) >= 0) {
      r.fail("lamp id used twice: " + l.id);
    }
    t.lamps.push_back(std::move(l));
  }
  for (std::size_t i = 0; i < t.sprites.size(); ++i) {
    if (const std::string_view lamp = doc["sprites"].items()[i]["lamp"].string(); !lamp.empty()) {
      t.sprites[i].lamp = t.findLamp(lamp);
      if (t.sprites[i].lamp < 0) {
        r.fail("sprite shows a lamp that is not there: " + std::string(lamp));
      }
    }
  }
  for (const Json& v : doc["sounds"].items()) {
    t.sounds.push_back(readSound(r, v));
    t.sounds.back().firstStem = t.stemCount;
    t.stemCount += t.sounds.back().stems.size();
  }
  t.mix = readMix(r, doc["mix"]);
  for (const Json& v : doc["rules"].items()) {
    Rule rule;
    rule.event = r.text(v["on"], "rule.on");
    for (const Json& c : v["if"].items()) {
      rule.when.push_back(readCondition(r, c));
    }
    for (const Json& a : v["do"].items()) {
      rule.actions.push_back(readAction(r, a));
    }
    t.rules.push_back(std::move(rule));
  }

  if (!t.script.empty() && !makeScript(t.script)) {
    r.fail("no rules of that name: " + t.script);
  }
  // Every name a rule uses must be there.
  for (const Rule& rule : t.rules) {
    for (const Condition& c : rule.when) {
      if ((c.type == Condition::Type::LampOn || c.type == Condition::Type::LampOff) &&
          t.findLamp(c.target) < 0) {
        r.fail("rule asks about a lamp that is not there: " + c.target);
      }
    }
    for (const Action& a : rule.actions) {
      if ((a.type == Action::Type::Lamp && t.findLamp(a.target) < 0) ||
          (a.type == Action::Type::Play && t.findSprite(a.target) < 0)) {
        r.fail("rule names a lamp or sprite that is not there: " + a.target);
      }
      if ((a.type == Action::Type::Raise || a.type == Action::Type::Lower) &&
          (t.findElement(a.target) < 0 ||
           t.elements[static_cast<std::size_t>(t.findElement(a.target))].kind !=
               Element::Kind::Riser)) {
        r.fail("rule raises something that is not a riser: " + a.target);
      }
      if ((a.type == Action::Type::Sound || a.type == Action::Type::Music) &&
          std::ranges::find(t.sounds, a.target, &SoundFile::name) == t.sounds.end()) {
        r.fail("rule names a sound that is not there: " + a.target);
      }
    }
    if (rule.event.starts_with("score:") &&
        (rule.event.size() < 7 || rule.event.size() > 18 ||
         !std::ranges::all_of(std::string_view(rule.event).substr(6),
                              [](char d) { return d >= '0' && d <= '9'; }))) {
      r.fail("rule waits for a score that is not a number: " + rule.event);
    }
    for (const std::string_view prefix : {"hit:", "enter:", "out:", "rail:", "back:", "spin:", "up:", "sunk:"}) {
      if (rule.event.starts_with(prefix) && t.findSource(rule.event, prefix) < 0) {
        r.fail("rule waits for an element that is not there: " + rule.event);
      }
    }
  }

  const auto count = [&t](Element::Kind kind) {
    return std::ranges::count(t.elements, kind, &Element::kind);
  };
  if (count(Element::Kind::Flipper) == 0 || count(Element::Kind::Drain) == 0) {
    r.fail("a table needs a flipper and a drain");
  }
  for (const std::string& file : tableFiles(t)) {
    if (!safeFile(file, ".png") && !safeFile(file, ".wav")) {
      r.fail("file name not allowed: " + file);
    }
  }
  // Last: shows name lamps, sprites, sounds and elements.
  if (error.empty()) {
    readShows(doc, t, error);
    if (error.empty()) {
      readBallPath(doc, t, error);
    }
    for (const std::string& file : tableFiles(t)) {
      if (!safeFile(file, ".png") && !safeFile(file, ".wav")) {
        r.fail("file name not allowed: " + file);
      }
    }
  }
  if (!error.empty()) {
    return std::nullopt;
  }
  t.layered = std::ranges::any_of(t.sprites,
                                  [](const Sprite& s) { return s.zLayer >= 0 || !s.layers.empty(); }) ||
              std::ranges::any_of(t.elements, [](const Element& e) { return e.ballZLayer >= 0; });
  return t;
}

std::vector<std::string> tableFiles(const TableSpec& spec) {
  std::vector<std::string> files{spec.background, spec.ballImage};
  if (!spec.overlay.empty()) {
    files.push_back(spec.overlay);
  }
  if (!spec.backgroundLit.empty()) {
    files.push_back(spec.backgroundLit);
  }
  if (!spec.giMask.empty()) {
    files.push_back(spec.giMask);
  }
  for (const Sprite& s : spec.sprites) {
    files.push_back(s.image);
    for (const SpriteLayer& l : s.layers) {
      files.push_back(l.image);
    }
  }
  for (const Lamp& l : spec.lamps) {
    files.push_back(l.image);
  }
  for (const SoundFile& s : spec.sounds) {
    files.push_back(s.file);
    files.insert(files.end(), s.takes.begin(), s.takes.end());
    for (const Stem& stem : s.stems) {
      files.push_back(stem.file);
    }
    for (const SoundBand& b : s.bands) {
      files.insert(files.end(), b.takes.begin(), b.takes.end());
    }
    for (const SoundLayer& l : s.layers) {
      files.insert(files.end(), l.takes.begin(), l.takes.end());
    }
  }
  for (const Sheet& s : spec.sheets) {
    files.push_back(s.image);
  }
  std::ranges::sort(files);
  const auto repeated = std::ranges::unique(files);
  files.erase(repeated.begin(), repeated.end());
  return files;
}

}  // namespace pinball::pack
