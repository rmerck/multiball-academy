#pragma once

#include <memory>

#include "core/pack/TableScript.hpp"

namespace pinball::pack {

// The rules of the Abyss Carnival table, as its design document sets them out.
[[nodiscard]] std::unique_ptr<TableScript> makeAbyssCarnival();

}  // namespace pinball::pack
