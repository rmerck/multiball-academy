#pragma once

#include <string>

// The lever file of the measuring programs (pinball_acceptance and
// table_stats): see src/core/Levers.hpp. Built into those two programs only,
// against the core compiled with PINBALL_LEVERS.
namespace pinball::bots {

// Takes "--levers FILE" out of the arguments, wherever it is, and sets every
// lever the file names for the rest of the run. Returns false, having said
// why on stderr, if the option has no file, the file cannot be read, or a
// line of it is not "name = value" with a known name (not set twice) and a
// value of the lever's kind inside its range. Must run before the first game
// is made. Without the option it does nothing and returns true.
bool takeLeverFile(int& argc, char** argv);

// The levers this run set, as "name=value, name=value" in the file's order;
// empty when none were set (the shipped game).
[[nodiscard]] std::string leverSummary();

// The file the levers came from; empty when none.
[[nodiscard]] std::string leverFileName();

}  // namespace pinball::bots
