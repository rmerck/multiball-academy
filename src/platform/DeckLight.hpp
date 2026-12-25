#pragma once

#include <SDL3/SDL.h>

#include <array>
#include <cstddef>
#include <vector>

#include "core/pack/RoomLight.hpp"
#include "core/pack/TableSpec.hpp"
#include "platform/Assets.hpp"

// The design's rule for the table's light ("compositeFormula" in its show
// policy), for a table that ships the mask of where the light falls:
//
//   blend = gi * mask;  base = lerp(background, backgroundLit, blend)
//   if gi < 0.35:  base *= 0.42 + 0.58 * gi / 0.35
//   lum = dot(base, (0.299, 0.587, 0.114)) on a scale of 0 to 1
//   surf = clamp((lum - 0.028) / 0.24, 0.03, 1)
//   base += 0.26 * max(0.30, gi) * mask * surf * tint
//
// No shaders and no work on pixels after loading. The blend is exact, to the
// renderer's rounding: the mask is put into the lit picture's alpha. The tint's
// weight, mask * surf, is not a straight line in gi, so it is baked at a few
// levels of gi (one byte a pixel) and the two either side are added in
// proportion: that is the one approximation.
namespace pinball::deck {

inline constexpr std::array<float, 4> kTintLevels{0.10F, 0.30F, 0.55F, 0.90F};
inline constexpr std::size_t kTintMaps = kTintLevels.size();
// The names the maps' textures go by, beside the table's files. ':' is not
// allowed in a file's name, so none can be meant.
inline constexpr std::array<const char*, kTintMaps> kTintNames{"tint:0", "tint:1", "tint:2",
                                                               "tint:3"};

// Whether a table's light is made this way.
[[nodiscard]] bool masked(const pack::TableSpec& spec) noexcept;

// Puts the mask (its red) into `lit`'s alpha and makes the tint's maps. The
// two pictures are RGBA32 and all three one size; false if not, or if memory
// runs out.
[[nodiscard]] bool bake(const SDL_Surface& background, SDL_Surface& lit, const SDL_Surface& mask,
                        std::array<SurfacePtr, kTintMaps>& maps);

// Spots of the two pictures (`lit` baked) for the limit on flashes
// (PackLights::setSpots): of each place of the table as many as it wants, those
// in the middle of its shares when put in order of what the light does to them.
[[nodiscard]] std::vector<pack::Spot> spotsOf(const SDL_Surface& background,
                                              const SDL_Surface& lit,
                                              const pack::TableSpec& spec);

// The table at this much light.
void drawBase(SDL_Renderer* renderer, SDL_Texture* background, SDL_Texture* lit,
              const SDL_FRect& area, float gi);

// A show's colour over it; `share`, 0 to 1, is how far it has come in.
void drawTint(SDL_Renderer* renderer, const std::array<SDL_Texture*, kTintMaps>& maps,
              const SDL_FRect& area, float gi, SDL_Color tint, float share);

}  // namespace pinball::deck
