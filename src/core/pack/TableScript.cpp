#include "core/pack/TableScript.hpp"

#include "core/pack/scripts/AbyssCarnival.hpp"

namespace pinball::pack {

std::unique_ptr<TableScript> makeScript(std::string_view name) {
  if (name == "abyss_carnival") {
    return makeAbyssCarnival();
  }
  return nullptr;
}

}  // namespace pinball::pack
