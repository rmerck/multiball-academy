#pragma once

#include <memory>

#include "core/pack/TableScript.hpp"

namespace pinball::pack {

// The rules of Molten Sugar Kingdom (table "molten_sugar_kingdom").
[[nodiscard]] std::unique_ptr<TableScript> makeMoltenSugar();

}  // namespace pinball::pack
