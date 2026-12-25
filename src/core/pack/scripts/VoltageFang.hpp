#pragma once

#include <memory>

#include "core/pack/TableScript.hpp"

namespace pinball::pack {

// The rules of Voltage Fang Festival (table "neon_monster_jam").
[[nodiscard]] std::unique_ptr<TableScript> makeVoltageFang();

}  // namespace pinball::pack
