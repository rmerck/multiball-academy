#include "bots/LeverFile.hpp"

#if !defined(PINBALL_LEVERS)
#error "LeverFile.cpp belongs to the measuring programs, built against pinball_core_levers"
#endif

#include <array>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <fstream>
#include <string>
#include <string_view>
#include <vector>

#include "core/Levers.hpp"
#include "core/Progression.hpp"

namespace pinball::bots {

namespace {

using levers::Kind;

std::string gFile;
std::vector<std::string> gSet;  // "name=value", in the file's order.

// The fields of progression::Knobs a lever file may set, per level
// (knobs.<field>.fl<100 to 500>).
struct KnobField {
  std::string_view name;
  Kind kind;
  double low;
  double high;
  void (*apply)(progression::Knobs&, double);
};
// The drone's clock gains at most one tick a step (Game's droneTicks), so a
// device speed stays under 2; an Air Pocket period is 0 (off) or a second at
// least (read below), so that its pulse fits in it.
constexpr std::array<KnobField, 9> kKnobFields{{
    {"device_speed", Kind::Real, 1.0, 1.999,
     [](progression::Knobs& k, double v) { k.deviceSpeed = static_cast<float>(v); }},
    {"timer_scale", Kind::Real, 0.05, 10.0,
     [](progression::Knobs& k, double v) { k.timerScale = v; }},
    {"ball_save_scale", Kind::Real, 0.0, 10.0,
     [](progression::Knobs& k, double v) { k.ballSaveScale = v; }},
    {"extra_hits", Kind::Whole, 0.0, 20.0,
     [](progression::Knobs& k, double v) { k.extraHits = static_cast<int>(v); }},
    {"guards_up", Kind::Switch, 0.0, 1.0,
     [](progression::Knobs& k, double v) { k.guardsUp = v != 0.0; }},
    {"auto_reset", Kind::Switch, 0.0, 1.0,
     [](progression::Knobs& k, double v) { k.autoReset = v != 0.0; }},
    {"light_energy", Kind::Real, 0.0, 1.0,
     [](progression::Knobs& k, double v) { k.lightEnergy = static_cast<float>(v); }},
    {"air_pocket_period", Kind::Real, 0.0, 600.0,
     [](progression::Knobs& k, double v) { k.airPocketPeriod = v; }},
    {"prop_wash_spin", Kind::Real, -50.0, 50.0,
     [](progression::Knobs& k, double v) { k.propWashSpin = static_cast<float>(v); }},
}};

std::string_view trim(std::string_view s) {
  while (!s.empty() && (s.front() == ' ' || s.front() == '\t')) {
    s.remove_prefix(1);
  }
  while (!s.empty() && (s.back() == ' ' || s.back() == '\t' || s.back() == '\r')) {
    s.remove_suffix(1);
  }
  return s;
}

// A value of the given kind inside [low, high], or false.
bool readValue(std::string_view text, Kind kind, double low, double high, double& out) {
  if (kind == Kind::Switch) {
    if (text == "on" || text == "true") {
      out = 1.0;
      return true;
    }
    if (text == "off" || text == "false") {
      out = 0.0;
      return true;
    }
  }
  const std::string copy(text);
  char* end = nullptr;
  const double value = std::strtod(copy.c_str(), &end);
  if (copy.empty() || end != copy.c_str() + copy.size() || !std::isfinite(value)) {
    return false;
  }
  if ((kind == Kind::Whole || kind == Kind::Switch) && value != std::floor(value)) {
    return false;
  }
  if (value < low || value > high) {
    return false;
  }
  out = value;
  return true;
}

bool fail(const std::string& where, const std::string& why) {
  std::fprintf(stderr, "lever file %s: %s\n", where.c_str(), why.c_str());
  return false;
}

// One "name = value" line. Every name may be set once.
bool readLine(std::string_view line, const std::string& where, std::vector<std::string>& seen) {
  const std::size_t equals = line.find('=');
  if (equals == std::string_view::npos) {
    return fail(where, "expected 'name = value'");
  }
  const std::string_view name = trim(line.substr(0, equals));
  const std::string_view valueText = trim(line.substr(equals + 1));
  for (const std::string& s : seen) {
    if (s == name) {
      return fail(where, std::string(name) + " is set twice");
    }
  }
  seen.emplace_back(name);
  double value = 0.0;
  for (const levers::Spec& spec : levers::kLevers) {
    if (spec.name != name) {
      continue;
    }
    if (!readValue(valueText, spec.kind, spec.low, spec.high, value)) {
      return fail(where, std::string(name) + ": '" + std::string(valueText) +
                             "' is not a value it can take");
    }
    levers::set(spec.lever, value);
    gSet.push_back(std::string(name) + "=" + std::string(valueText));
    return true;
  }
  // knobs.<field>.fl<level>
  constexpr std::string_view kKnobs = "knobs.";
  if (name.substr(0, kKnobs.size()) == kKnobs) {
    const std::string_view rest = name.substr(kKnobs.size());
    const std::size_t dot = rest.rfind(".fl");
    if (dot != std::string_view::npos) {
      const std::string_view field = rest.substr(0, dot);
      const std::string_view flight = rest.substr(dot + 3);
      int level = -1;
      for (int l = 0; l < progression::kLevels; ++l) {
        if (flight == std::to_string(progression::flightLevel(l))) {
          level = l;
        }
      }
      for (const KnobField& knob : kKnobFields) {
        if (knob.name != field || level < 0) {
          continue;
        }
        const bool period = field == "air_pocket_period";
        if (!readValue(valueText, knob.kind, knob.low, knob.high, value) ||
            (period && value > 0.0 && value < 1.0)) {
          return fail(where, std::string(name) + ": '" + std::string(valueText) +
                                 "' is not a value it can take");
        }
        knob.apply(progression::gLeverKnobs[static_cast<std::size_t>(level)], value);
        gSet.push_back(std::string(name) + "=" + std::string(valueText));
        return true;
      }
    }
  }
  std::string known;
  for (const levers::Spec& spec : levers::kLevers) {
    known += std::string(known.empty() ? "" : ", ") + std::string(spec.name);
  }
  for (const KnobField& knob : kKnobFields) {
    known += ", knobs." + std::string(knob.name) + ".fl100..fl500";
  }
  return fail(where, "unknown lever '" + std::string(name) + "' (known: " + known + ")");
}

bool readFile(const std::string& path) {
  std::ifstream in(path);
  if (!in) {
    return fail(path, "cannot be read");
  }
  std::vector<std::string> seen;
  std::string line;
  int number = 0;
  while (std::getline(in, line)) {
    ++number;
    std::string_view text = line;
    const std::size_t hash = text.find('#');
    if (hash != std::string_view::npos) {
      text = text.substr(0, hash);
    }
    text = trim(text);
    if (text.empty()) {
      continue;
    }
    if (!readLine(text, path + ":" + std::to_string(number), seen)) {
      return false;
    }
  }
  return true;
}

}  // namespace

bool takeLeverFile(int& argc, char** argv) {
  for (int i = 1; i < argc; ++i) {
    if (std::strcmp(argv[i], "--levers") != 0) {
      continue;
    }
    if (i + 1 >= argc) {
      return fail("--levers", "needs a file");
    }
    if (!gFile.empty()) {
      return fail("--levers", "given twice");
    }
    gFile = argv[i + 1];
    for (int j = i; j + 2 <= argc; ++j) {
      argv[j] = argv[j + 2];
    }
    argc -= 2;
    if (!readFile(gFile)) {
      return false;
    }
    --i;
  }
  return true;
}

std::string leverSummary() {
  std::string out;
  for (const std::string& s : gSet) {
    out += (out.empty() ? "" : ", ") + s;
  }
  return out;
}

std::string leverFileName() { return gFile; }

}  // namespace pinball::bots
