#include "core/pack/DrawOrder.hpp"

#include <algorithm>
#include <string_view>
#include <tuple>

namespace pinball::pack {

void pictureItems(const TableSpec& spec, std::vector<DrawItem>& out) {
  using Kind = DrawItem::Kind;
  int order = 0;
  for (int level = 0; level < 2; ++level) {
    // As without numbers: beneath the lamps, the lamps, the rest.
    const auto sprites = [&](bool beneath) {
      for (std::size_t i = 0; i < spec.sprites.size(); ++i) {
        const Sprite& s = spec.sprites[i];
        if (s.layer != level || (s.order < 0) != beneath) {
          continue;
        }
        int own = s.zLayer;
        if (own < 0) {
          // Flashers' domes and the bursts over the table come last, but not a
          // dome that stands on the deck: a ball in its way goes over it.
          const std::string_view id = s.id;
          own = level == 1 && (id.starts_with("flasher_") || id.starts_with("spark_") ||
                               id == "jackpot_ring")
                    ? kLayerFxOver
                : level == 1 ? kLayerToyOver
                : beneath    ? kLayerUnderBall
                             : kLayerBall;
        }
        ++order;
        if (s.layers.empty()) {
          out.push_back({Kind::Sprite, own, static_cast<int>(i), -1, order});
          continue;
        }
        for (std::size_t p = 0; p < s.layers.size(); ++p) {
          out.push_back({Kind::Sprite, s.layers[p].zLayer, static_cast<int>(i),
                         static_cast<int>(p), order});
        }
      }
    };
    sprites(true);
    for (std::size_t i = 0; i < spec.lamps.size(); ++i) {
      const Lamp& lamp = spec.lamps[i];
      if (lamp.layer != level) {
        continue;
      }
      out.push_back({Kind::Lamp,
                     level == 0                        ? kLayerUnderBall
                     : lamp.id.starts_with("flasher_") ? kLayerFxOver
                                                       : kLayerToyOver,
                     static_cast<int>(i), -1, ++order});
    }
    sprites(false);
    if (level == 0 && !spec.overlay.empty()) {
      out.push_back({Kind::Overlay, kLayerOverlay, 0, -1, ++order});
    }
  }
}

void sortDrawItems(std::vector<DrawItem>& items) {
  const auto kind = [](DrawItem::Kind k) {
    // Shadows under what shares their number, pictures, then what moves.
    return k == DrawItem::Kind::Shadow                                       ? 0
           : k == DrawItem::Kind::FxUnder                                    ? 2
           : k == DrawItem::Kind::Trail                                      ? 3
           : k == DrawItem::Kind::Ball                                       ? 4
           : k == DrawItem::Kind::Burst                                      ? 5
                                                                             : 1;
  };
  std::ranges::stable_sort(items, [&kind](const DrawItem& a, const DrawItem& b) {
    return std::tuple(a.zLayer, kind(a.kind), a.order, a.z, a.y) <
           std::tuple(b.zLayer, kind(b.kind), b.order, b.z, b.y);
  });
}

}  // namespace pinball::pack
