#pragma once

#include <SDL3/SDL.h>

#include <cstddef>

// Drawing a picture much smaller than it is. Linear sampling reads four
// texels, so from half the size on it steps over fine lines, and SDL's
// renderer has no mipmaps. These draw from a copy halved as often as the
// picture is still at least twice the size it is drawn at.
//
// A copy is made the first time it is needed, by the GPU (one draw, never
// again), and belongs to the texture: it goes when the texture does. Only
// pictures actually drawn that small cost memory, at most a third more each.
// The source rectangle and the nine-slice insets are given in the pixels of
// the picture itself, whichever copy is drawn; its colour and alpha mods and
// blend mode apply as they are set.
//
// Sizes are told from the render scale: not for a renderer with a logical
// presentation, which scales again after it.
namespace pinball {

bool renderPicture(SDL_Renderer* renderer, SDL_Texture* texture, const SDL_FRect* from,
                   const SDL_FRect* to);
bool renderPictureRotated(SDL_Renderer* renderer, SDL_Texture* texture, const SDL_FRect* from,
                          const SDL_FRect* to, double angle, const SDL_FPoint* center,
                          SDL_FlipMode flip);
// SDL_RenderTexture9Grid of the whole picture.
bool renderPictureNine(SDL_Renderer* renderer, SDL_Texture* texture, float left, float right,
                       float top, float bottom, float scale, const SDL_FRect& to);

// The bytes of the copies alive now, for measuring.
[[nodiscard]] std::size_t reducedBytes() noexcept;

}  // namespace pinball
