#pragma once

#include <array>
#include <cstddef>
#include <cstdint>
#include <string_view>
#include <type_traits>

// Levers: the tunable values a tuning pass asks "what if" about.
//
// The game reads each value listed here through lever(), at the one place it
// uses it. In the game itself, the app and the unit tests (everything linked
// against pinball_core) lever() is a constexpr function that returns the
// shipped value it is handed: the constant is used as if lever() were not
// there, and nothing at all can change it.
//
// Only the two measuring programs, pinball_acceptance and table_stats, are
// linked against a second copy of the core compiled with PINBALL_LEVERS
// (pinball_core_levers, cmake/AcceptanceTests.cmake). There a lever file
// named on the command line (--levers FILE, read by tests/bots/LeverFile.cpp)
// may set any lever for that run, so that one binary answers many questions
// without a patch or a rebuild. With no lever file those programs play the
// shipped game to the step: the same rows, the same fingerprints.
//
// A lever file is plain text, one lever a line, "name = value"; '#' starts a
// comment. The names are kLevers' below, and also, for each field of
// progression::Knobs and each Altitude level, knobs.<field>.fl<100 to 500>
// (Progression.hpp). Adding a lever: an id, a row in kLevers, and lever() at
// the place the value is used.
namespace pinball::levers {

enum class Lever : std::uint8_t {
  PropWashGrip,
  PropWashRestSeconds,
  BallSaveSeconds,
  TurboGraceSeconds,
  AcademyGraceSeconds,
  TurboMeterFirst,
  TurboMeterStep,
  BanksPerLock,
  SortiesForExtraBall,
  KickbackLitAtStart,
  Count,
};
inline constexpr std::size_t kLeverCount = static_cast<std::size_t>(Lever::Count);

// What a lever file may write for a lever: any number in [low, high], a
// whole number in it, or a switch (0 or 1, also "off" and "on").
enum class Kind : std::uint8_t { Real, Whole, Switch };
struct Spec {
  Lever lever;
  std::string_view name;
  Kind kind;
  double low;
  double high;
};
// The ranges keep a run inside what the code can do (the bay-door messages
// count down from at most tuning::kBanksPerLock, for one), not inside what
// would be fair.
inline constexpr std::array<Spec, kLeverCount> kLevers{{
    {Lever::PropWashGrip, "prop_wash.grip", Kind::Real, 0.0, 10'000.0},
    {Lever::PropWashRestSeconds, "prop_wash.rest_seconds", Kind::Real, 0.0, 60.0},
    {Lever::BallSaveSeconds, "rules.ball_save_seconds", Kind::Real, 0.0, 60.0},
    {Lever::TurboGraceSeconds, "rules.turbo_grace_seconds", Kind::Real, 0.0, 60.0},
    {Lever::AcademyGraceSeconds, "rules.academy_grace_seconds", Kind::Real, 0.0, 60.0},
    {Lever::TurboMeterFirst, "rules.turbo_meter_first", Kind::Whole, 1.0, 10'000.0},
    {Lever::TurboMeterStep, "rules.turbo_meter_step", Kind::Whole, 0.0, 10'000.0},
    {Lever::BanksPerLock, "rules.banks_per_lock", Kind::Whole, 1.0, 6.0},
    {Lever::SortiesForExtraBall, "rules.sorties_for_extra_ball", Kind::Whole, 1.0, 50.0},
    {Lever::KickbackLitAtStart, "rules.kickback_lit_at_start", Kind::Switch, 0.0, 1.0},
}};
[[nodiscard]] constexpr bool specsInOrder() noexcept {
  for (std::size_t i = 0; i < kLevers.size(); ++i) {
    if (static_cast<std::size_t>(kLevers[i].lever) != i || kLevers[i].low > kLevers[i].high) {
      return false;
    }
  }
  return true;
}
static_assert(specsInOrder(), "kLevers lists every lever once, in Lever order");

#if defined(PINBALL_LEVERS)
// The measuring programs only. A lever set for this run, if any; the lever
// file's reader is the one writer, before the first game is made.
struct Setting {
  bool set = false;
  double value = 0.0;
};
inline std::array<Setting, kLeverCount> gSettings{};

inline void set(Lever lever, double value) noexcept {
  gSettings[static_cast<std::size_t>(lever)] = {true, value};
}

template <typename T>
[[nodiscard]] T lever(Lever id, T shipped) noexcept {
  const Setting& s = gSettings[static_cast<std::size_t>(id)];
  if (!s.set) {
    return shipped;
  }
  if constexpr (std::is_same_v<T, bool>) {
    return s.value != 0.0;
  } else {
    return static_cast<T>(s.value);
  }
}
#else
template <typename T>
[[nodiscard]] constexpr T lever(Lever /*id*/, T shipped) noexcept {
  return shipped;
}
#endif

}  // namespace pinball::levers
