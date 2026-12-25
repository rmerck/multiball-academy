#pragma once

#include <memory>
#include <string_view>

// Rules too involved for a table file (modes, countdowns, combos) are written
// in code. A table names its script; the engine tells it what happens, and it
// answers through PackGame's public actions. A script is deterministic: its
// only clock is PackGame::seconds().
namespace pinball::pack {

class Archive;
class PackGame;
struct LiveValues;

class TableScript {
 public:
  TableScript() = default;
  TableScript(const TableScript&) = delete;
  TableScript& operator=(const TableScript&) = delete;
  virtual ~TableScript() = default;

  // The events of docs/TABLES.md, plus rail:<id>, spin:<id> and tilt.
  virtual void event(PackGame& game, std::string_view name) = 0;
  // Once every step, after the events.
  virtual void step(PackGame& game) = 0;
  // Everything the script remembers, for a saved game.
  virtual void archive(Archive& a) = 0;
  // Whether "touch:<flipper id>" is heard as a ball meets a flipper.
  [[nodiscard]] virtual bool hearsTouches() const noexcept { return false; }
  // The state the table is in, by the name its design's status readout has for
  // it (empty: none), and the values that readout's words ask for.
  [[nodiscard]] virtual std::string_view status(const PackGame& /*game*/,
                                                LiveValues& /*values*/) const {
    return {};
  }
  // A saved game is about to be told again: set what moments' words ask for.
  virtual void resumed(PackGame& /*game*/) {}
};

// The script of that name, or nothing.
[[nodiscard]] std::unique_ptr<TableScript> makeScript(std::string_view name);

}  // namespace pinball::pack
