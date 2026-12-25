#pragma once

#include <atomic>
#include <map>
#include <memory>
#include <optional>
#include <string>
#include <vector>

#include "core/pack/RoomLight.hpp"
#include "core/pack/TableSpec.hpp"
#include "core/pack/Wav.hpp"
#include "platform/Assets.hpp"
#include "platform/PackSkin.hpp"
#include "platform/BoardArt.hpp"
#include "platform/Uploads.hpp"

// Reading and decoding a table's files. Nothing here touches the renderer or
// the shell, so all of it may run off the main thread.
namespace pinball {

// One frame of a sheet in one colour, baked for effects that name a colour.
struct FxTint {
  int sheet = 0;
  int frame = 0;
  std::uint32_t colour = 0;
  friend auto operator<=>(const FxTint&, const FxTint&) = default;
};
[[nodiscard]] inline std::uint32_t packedTone(pack::Tone tone) noexcept {
  return (static_cast<std::uint32_t>(tone.red) << 16) |
         (static_cast<std::uint32_t>(tone.green) << 8) | tone.blue;
}

// What a table is made of. The textures are null until `uploads` has been
// emptied, on the main thread.
struct TableParts {
  std::optional<pack::TableSpec> spec;
  std::map<std::string, pack::Clip> clips;    // By file.
  std::map<std::string, TexturePtr> textures;  // By file.
  std::unique_ptr<PackSkin> skin;              // Null: the plain display and buttons.
  TexturePtr softGlow;
  TexturePtr starGlow;
  TexturePtr flashCore;  // The white-hot middle of a lit flasher.
  std::map<FxTint, TexturePtr> fxTints;
  std::vector<pack::Spot> spots;  // Of the table's picture: PackLights::setSpots.
  BoardArt boardArt;  // The scenes behind the board's messages.
  Uploads uploads;
  bool ok = false;
};

// The key in `textures` of the background's shape in greys (how much of a
// wash each place takes), made for a table whose wash keeps to it.
inline constexpr const char* kShapeKey = "#shape";

[[nodiscard]] std::optional<pack::TableSpec> readSpec(const AssetLoader& assets,
                                                      const std::string& id, std::string& error);

// The pictures of a table already read, the glows and the designed skin.
void decodeArt(const AssetLoader& assets, const std::string& id, const pack::TableSpec& spec,
               const PackSkin::Screen& on, TableParts& out,
               const std::atomic<bool>& cancelled);

// Everything: the table, its sounds and its art.
void decodeTable(const AssetLoader& assets, const std::string& id, PackSkin::Screen on,
                 TableParts& out, const std::atomic<bool>& cancelled);

}  // namespace pinball
