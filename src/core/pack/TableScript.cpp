#include "core/pack/TableScript.hpp"

#include "core/pack/scripts/AbyssCarnival.hpp"
#include "core/pack/scripts/MoltenSugar.hpp"
#include "core/pack/scripts/VoltageFang.hpp"

namespace pinball::pack {

std::unique_ptr<TableScript> makeScript(std::string_view name) {
  if (name == "abyss_carnival") {
    return makeAbyssCarnival();
  }
  if (name == "voltage_fang_festival") {
    return makeVoltageFang();
  }
  if (name == "molten_sugar_kingdom") {
    return makeMoltenSugar();
  }
  return nullptr;
}

}  // namespace pinball::pack
