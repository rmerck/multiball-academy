#include "core/pack/PackLayout.hpp"

#include <algorithm>

namespace pinball::pack {

namespace {

using screen::Rect;

// The largest rectangle of the table's shape inside area, centred.
Rect fit(Rect area, float width, float height) noexcept {
  const float scale = std::min(area.w / width, area.h / height);
  const float w = width * scale;
  const float h = height * scale;
  return {area.x + (area.w - w) * 0.5F, area.y + (area.h - h) * 0.5F, w, h};
}

}  // namespace

Rect flipperArea(const Rect& button, const screen::Surface& s, bool left) noexcept {
  if (button.w <= 0.0F || button.h <= 0.0F) {
    return {};
  }
  const float middle = s.width * 0.5F;
  const float top = std::max(0.0F, button.y - kFlipperSlack);
  const float height = std::max(0.0F, s.height - s.safeBottom - top);
  if (left) {
    return {0.0F, top, std::min(middle, button.x + button.w + kFlipperSlack), height};
  }
  const float from = std::max(middle, button.x - kFlipperSlack);
  return {from, top, std::max(0.0F, s.width - from), height};
}

PackLayout computePackLayout(const screen::Surface& s, screen::Idiom idiom, float tableWidth,
                             float tableHeight) noexcept {
  const Rect safe{s.safeLeft, s.safeTop, std::max(1.0F, s.width - s.safeLeft - s.safeRight),
                  std::max(1.0F, s.height - s.safeTop - s.safeBottom)};
  const float tw = std::max(1.0F, tableWidth);
  const float th = std::max(1.0F, tableHeight);
  const bool touch = idiom == screen::Idiom::Touch;
  const float right = safe.x + safe.w;
  const float bottom = safe.y + safe.h;

  // Above: a bar over the table and, for touch, a row of buttons under it.
  const float barHeight = std::clamp(safe.h * 0.09F, kButton, 112.0F);
  const float rowHeight = touch ? kButton + 2.0F * kPadding : 0.0F;
  const Rect above{safe.x, safe.y + barHeight, safe.w,
                   std::max(1.0F, safe.h - barHeight - rowHeight)};
  const Rect stacked = fit(above, tw, th);

  // Beside: a column each side of the table.
  const float column = std::clamp(safe.w * 0.22F, 2.0F * kButton, 320.0F);
  const Rect middle{safe.x + column, safe.y, std::max(1.0F, safe.w - 2.0F * column), safe.h};
  const Rect between = fit(middle, tw, th);

  PackLayout out{};
  out.side = between.h > stacked.h;
  if (out.side) {
    out.table = between;
    out.hud = {safe.x, safe.y, column, std::min(safe.h - 2.0F * kButton, 320.0F)};
    out.pause = {right - kButton - kPadding, safe.y + kPadding, kButton, kButton};
    if (touch) {
      out.launch = {right - kButton - kPadding, bottom - kButton - kPadding, kButton, kButton};
      out.nudge = {safe.x + kPadding, bottom - kButton - kPadding, kButton, kButton};
    }
  } else {
    out.table = stacked;
    out.hud = {safe.x, safe.y, safe.w - kButton - 2.0F * kPadding, barHeight};
    out.pause = {right - kButton - kPadding, safe.y + (barHeight - kButton) * 0.5F, kButton,
                 kButton};
    if (touch) {
      const float row = bottom - kButton - kPadding;
      out.nudge = {safe.x + kPadding, row, kButton, kButton};
      out.launch = {right - kButton - kPadding, row, kButton, kButton};
    }
  }
  // No flippers are drawn here: each half of the screen, above the band
  // below the safe area.
  if (touch) {
    const float half = s.width * 0.5F;
    out.flipperLeft = {0.0F, 0.0F, half, bottom};
    out.flipperRight = {half, 0.0F, s.width - half, bottom};
  }
  return out;
}

}  // namespace pinball::pack
