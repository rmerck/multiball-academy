#include "platform/PackSkin.hpp"

#include <algorithm>
#include <cmath>
#include <span>
#include <vector>

#include "core/pack/Json.hpp"
#include "platform/EmbeddedManifest.hpp"
#include "platform/Reduced.hpp"

namespace pinball {

void tintChrome(SDL_Surface& s, SDL_Color to) noexcept {
  for (int y = 0; y < s.h; ++y) {
    auto* p = static_cast<Uint8*>(s.pixels) + static_cast<std::ptrdiff_t>(y) * s.pitch;
    for (int x = 0; x < s.w; ++x, p += 4) {
      const float light = 0.299F * p[0] + 0.587F * p[1] + 0.114F * p[2];
      const float white = std::clamp((light - 185.0F) / 70.0F, 0.0F, 1.0F) * 0.65F;
      const std::array<Uint8, 3> t{to.r, to.g, to.b};
      for (int c = 0; c < 3; ++c) {
        const float v = light * (static_cast<float>(t[static_cast<std::size_t>(c)]) / 220.0F) *
                            (1.0F - white) +
                        static_cast<float>(p[c]) * white;
        p[c] = static_cast<Uint8>(std::clamp(v, 0.0F, 255.0F));
      }
    }
  }
}

void drawRing(SDL_Renderer* renderer, const SDL_FRect& r, float line, float radius,
              const SDL_FColor& colour) noexcept {
  constexpr int kSteps = 8;  // Of each corner.
  constexpr int kPoints = 4 * (kSteps + 1);
  radius = std::max(0.0F, std::min({radius, r.w * 0.5F, r.h * 0.5F}));
  line = std::min(line, std::min(r.w, r.h) * 0.5F);
  const float inner = std::max(0.0F, radius - line);
  std::array<SDL_Vertex, std::size_t{2} * kPoints> at{};
  std::array<int, std::size_t{6} * kPoints> order{};
  // Where each corner's arcs are centred: the outer one and the inner one.
  const auto centre = [&r](int corner, float inset, float round) {
    const bool right = corner == 0 || corner == 1;
    const bool low = corner == 1 || corner == 2;
    return SDL_FPoint{right ? r.x + r.w - inset - round : r.x + inset + round,
                      low ? r.y + r.h - inset - round : r.y + inset + round};
  };
  for (int corner = 0; corner < 4; ++corner) {
    const SDL_FPoint out = centre(corner, 0.0F, radius);
    const SDL_FPoint in = centre(corner, line, inner);
    for (int i = 0; i <= kSteps; ++i) {
      const float a = 1.5707963F * (static_cast<float>(corner - 1) +
                                    static_cast<float>(i) / static_cast<float>(kSteps));
      const float cs = std::cos(a);
      const float sn = std::sin(a);
      const int n = corner * (kSteps + 1) + i;
      const auto v = static_cast<std::size_t>(2 * n);
      at[v] = {{out.x + radius * cs, out.y + radius * sn}, colour, {0.0F, 0.0F}};
      at[v + 1] = {{in.x + inner * cs, in.y + inner * sn}, colour, {0.0F, 0.0F}};
      const int next = 2 * ((n + 1) % kPoints);
      const std::array<int, 6> two{2 * n, next, 2 * n + 1, 2 * n + 1, next, next + 1};
      std::ranges::copy(two, order.begin() + std::ptrdiff_t{6} * n);
    }
  }
  SDL_SetRenderDrawBlendMode(renderer, SDL_BLENDMODE_BLEND);
  SDL_RenderGeometry(renderer, nullptr, at.data(), static_cast<int>(at.size()), order.data(),
                     static_cast<int>(order.size()));
}

// Half the size, each pixel the average of four, weighted by how solid.
SurfacePtr halveSurface(const SDL_Surface& s) {
  SurfacePtr out(
      SDL_CreateSurface(std::max(1, s.w / 2), std::max(1, s.h / 2), SDL_PIXELFORMAT_RGBA32));
  if (!out) {
    return nullptr;
  }
  for (int y = 0; y < out->h; ++y) {
    auto* to = static_cast<Uint8*>(out->pixels) + static_cast<std::ptrdiff_t>(y) * out->pitch;
    for (int x = 0; x < out->w; ++x, to += 4) {
      std::array<int, 3> sum{};
      int alpha = 0;
      for (int j = 0; j < 2; ++j) {
        for (int i = 0; i < 2; ++i) {
          const auto* from = static_cast<const Uint8*>(s.pixels) +
                             static_cast<std::ptrdiff_t>(std::min(s.h - 1, 2 * y + j)) * s.pitch +
                             4 * static_cast<std::ptrdiff_t>(std::min(s.w - 1, 2 * x + i));
          for (int c = 0; c < 3; ++c) {
            sum[static_cast<std::size_t>(c)] += from[c] * from[3];
          }
          alpha += from[3];
        }
      }
      for (int c = 0; c < 3; ++c) {
        to[c] = static_cast<Uint8>(alpha > 0 ? sum[static_cast<std::size_t>(c)] / alpha : 0);
      }
      to[3] = static_cast<Uint8>(alpha / 4);
    }
  }
  return out;
}

namespace {

constexpr std::string_view kShared = "tables/interface/";
constexpr std::array<const char*, pack::kControls> kNames{"flip_left",  "flip_right",  "launch",
                                                          "nudge_left", "nudge_right", "pause"};
// The shadow of the design's previews: its blur for each control's width
// (flippers, launch, nudges, pause), its fall in pixels and its darkness.
constexpr std::array<float, pack::kControls> kBlur{0.03F, 0.03F, 0.044F, 0.07F, 0.07F, 0.07F};
constexpr float kShadowRight = 3.0F;
constexpr float kShadowDown = 8.0F;
constexpr float kShadowAlpha = 190.0F / 255.0F;
// Upright phones, upright tablets, wide screens, the desktop.
constexpr std::array<const char*, 4> kSurrounds{"surround_iphone", "surround_ipad",
                                                "surround_ipad_landscape", "surround_mac"};

bool shipped(std::string_view name) noexcept {
  return std::ranges::any_of(embeddedAssets(),
                             [name](const AssetEntry& e) { return std::string_view(e.name) == name; });
}

SurfacePtr decode(const std::vector<std::uint8_t>& bytes) {
  SDL_IOStream* const memory = SDL_IOFromConstMem(bytes.data(), bytes.size());
  if (memory == nullptr) {
    return nullptr;
  }
  const SurfacePtr any(SDL_LoadPNG_IO(memory, true));
  return any ? SurfacePtr(SDL_ConvertSurface(any.get(), SDL_PIXELFORMAT_RGBA32)) : nullptr;
}

// The shape of a picture as a blurred black patch, with room round it for
// the blur, three passes of a box standing in for a Gaussian.
SurfacePtr shadowOf(const SDL_Surface& s, int sigma, Uint8 shade = 0) {
  const int pad = 3 * sigma;
  const int w = s.w + 2 * pad;
  const int h = s.h + 2 * pad;
  std::vector<float> a(static_cast<std::size_t>(w) * static_cast<std::size_t>(h), 0.0F);
  const auto at = [w](int x, int y) {
    return static_cast<std::size_t>(y) * static_cast<std::size_t>(w) + static_cast<std::size_t>(x);
  };
  for (int y = 0; y < s.h; ++y) {
    const auto* from = static_cast<const Uint8*>(s.pixels) + static_cast<std::ptrdiff_t>(y) * s.pitch;
    for (int x = 0; x < s.w; ++x) {
      a[at(x + pad, y + pad)] = static_cast<float>(from[4 * x + 3]);
    }
  }
  std::vector<float> b(a.size());
  const int reach = sigma;
  const float share = 1.0F / static_cast<float>(2 * reach + 1);
  for (int pass = 0; pass < 6; ++pass) {
    const bool across = pass % 2 == 0;
    for (int y = 0; y < h; ++y) {
      for (int x = 0; x < w; ++x) {
        float sum = 0.0F;
        for (int k = -reach; k <= reach; ++k) {
          const int u = across ? x + k : x;
          const int v = across ? y : y + k;
          sum += u >= 0 && u < w && v >= 0 && v < h ? a[at(u, v)] : 0.0F;
        }
        b[at(x, y)] = sum * share;
      }
    }
    a.swap(b);
  }
  SurfacePtr out(SDL_CreateSurface(w, h, SDL_PIXELFORMAT_RGBA32));
  if (!out) {
    return nullptr;
  }
  for (int y = 0; y < h; ++y) {
    auto* to = static_cast<Uint8*>(out->pixels) + static_cast<std::ptrdiff_t>(y) * out->pitch;
    for (int x = 0; x < w; ++x, to += 4) {
      to[0] = to[1] = to[2] = shade;
      to[3] = static_cast<Uint8>(std::clamp(a[at(x, y)], 0.0F, 255.0F));
    }
  }
  return out;
}

// The board's words as the design sets them (render_text_sprite() and the
// windows of render_shows.py), all its numbers here.
namespace face {
// What the design gives no number for. The lit frame's room at the sides of a
// cabinet window, off its width, in points:
constexpr float kCabinetFrame = 18.0F;
constexpr SDL_Color kSubColour{255, 188, 36, 255};
constexpr SDL_Color kScoreColour{255, 196, 45, 255};
// A small line's halo is wider, for it to show at all.
constexpr float kSmallHaloShare = 1.0F / 5.0F;
constexpr float kSmallLine = 23.0F;  // Film pixels: below it, the small halo.
// The film's pixels to a point.
constexpr float kFilmCabinet = 1.0F;
constexpr float kFilmPhone = 1.5F;
}  // namespace face

SDL_FRect box(const screen::Rect& r) noexcept { return {r.x, r.y, r.w, r.h}; }

std::string grouped(std::uint64_t n) {
  std::string digits = std::to_string(n);
  for (std::size_t at = digits.size(); at > 3; at -= 3) {
    digits.insert(at - 3, 1, ',');
  }
  return digits;
}

// A message of more than 18 letters, split at the space nearest its middle.
std::pair<std::string_view, std::string_view> halves(std::string_view words) noexcept {
  std::size_t at = std::string_view::npos;
  if (words.size() > 18) {
    const std::size_t middle = words.size() / 2;
    for (std::size_t i = 0; i < words.size(); ++i) {
      const auto far = [middle](std::size_t p) { return p > middle ? p - middle : middle - p; };
      if (words[i] == ' ' && (at == std::string_view::npos || far(i) < far(at))) {
        at = i;
      }
    }
  }
  if (at == std::string_view::npos) {
    return {words, {}};
  }
  return {words.substr(0, at), words.substr(at + 1)};
}

// Which surround a screen of this shape has.
const char* surroundFor(const pack::DesignScreen& where) noexcept {
  if (where.mode == pack::ScreenMode::Desktop) {
    return kSurrounds[3];
  }
  if (where.mode == pack::ScreenMode::Landscape || where.mode == pack::ScreenMode::Strip) {
    return kSurrounds[2];
  }
  if (where.mode == pack::ScreenMode::Flanked || where.tablet) {
    return kSurrounds[1];
  }
  return kSurrounds[0];
}

}  // namespace

std::unique_ptr<PackSkin> PackSkin::load(const AssetLoader& assets, const std::string& table,
                                         std::span<const pack::Tone> tints, const Screen& on,
                                         Uploads& uploads, const pack::LetterRules& letters) {
  const std::string shared(kShared);
  const std::string skin = shared + table + "/";
  if (!shipped(shared + "ui.json") || !shipped(skin + "hud_strip.png")) {
    return nullptr;
  }
  const auto read = [&assets](const std::string& name) {
    const std::vector<std::uint8_t> bytes = assets.loadBytes(name);
    return std::string(bytes.begin(), bytes.end());
  };
  auto design = pack::parseInterface(read(shared + "ui.json"), table);
  const auto metrics = pack::Json::parse(read(shared + "glyphs_metrics.json"));
  if (!design || !metrics) {
    return nullptr;
  }
  std::unique_ptr<PackSkin> out(new PackSkin());
  out->design_ = std::move(*design);
  out->letters_ = letters;

  const std::size_t before = uploads.size();
  bool whole = true;
  const auto queue = [&](TexturePtr& into, SurfacePtr s) {
    whole = whole && s != nullptr;
    uploads.add(into, std::move(s));
  };
  // The soft copies of one atlas, from its quarter size; the fonts tinted
  // from it share them, and the cells they are cut into.
  const auto bake = [&](Soft& into, Font& from, const SDL_Surface& quarter) {
    const float line = from.lineHeight * 0.25F;
    const std::array<int, 3> sigma{
        std::max(1, static_cast<int>(std::lround(line * letters.haloBlur))),
        std::max(1, static_cast<int>(std::lround(line * face::kSmallHaloShare))),
        std::max(1, static_cast<int>(std::lround(line * letters.shadowBlur)))};
    const int pad = 3 * *std::ranges::max_element(sigma);
    into.pad = static_cast<float>(pad);
    constexpr int kWide = 1024;
    int x = 0;
    int y = 0;
    int row = 0;
    std::vector<std::pair<SDL_Rect, SDL_Rect>> cells;  // In the atlas, and here.
    for (auto& [key, glyph] : from.glyphs) {
      const SDL_Rect at{static_cast<int>(glyph.from.x * 0.25F),
                        static_cast<int>(glyph.from.y * 0.25F),
                        static_cast<int>(std::ceil(glyph.from.w * 0.25F)),
                        static_cast<int>(std::ceil(glyph.from.h * 0.25F))};
      const int w = at.w + 2 * pad;
      const int h = at.h + 2 * pad;
      if (x + w > kWide) {
        x = 0;
        y += row;
        row = 0;
      }
      glyph.soft = {static_cast<float>(x), static_cast<float>(y), static_cast<float>(w),
                    static_cast<float>(h)};
      cells.push_back({at, {x, y, w, h}});
      x += w;
      row = std::max(row, h);
    }
    for (std::size_t level = 0; level < into.mask.size(); ++level) {
      SurfacePtr all(SDL_CreateSurface(kWide, std::max(1, y + row), SDL_PIXELFORMAT_RGBA32));
      for (const auto& [at, to] : cells) {
        SurfacePtr one(SDL_CreateSurface(std::max(1, at.w), std::max(1, at.h),
                                         SDL_PIXELFORMAT_RGBA32));
        if (!all || !one) {
          whole = false;
          return;
        }
        SDL_SetSurfaceBlendMode(const_cast<SDL_Surface*>(&quarter), SDL_BLENDMODE_NONE);
        SDL_BlitSurface(const_cast<SDL_Surface*>(&quarter), &at, one.get(), nullptr);
        const SurfacePtr blurred = shadowOf(*one, sigma[level], 255);
        if (!blurred) {
          whole = false;
          return;
        }
        SDL_SetSurfaceBlendMode(blurred.get(), SDL_BLENDMODE_NONE);
        const int less = pad - 3 * sigma[level];
        SDL_Rect in{to.x + less, to.y + less, blurred->w, blurred->h};
        SDL_BlitSurface(blurred.get(), nullptr, all.get(), &in);
      }
      queue(into.mask[level], std::move(all));
    }
  };
  const auto font = [&](Font& into, const char* name, const SDL_Color* colour, Soft& soft,
                        bool first) {
    const pack::Json& f = (*metrics)["fonts"][name];
    into.lineHeight = std::max(1.0F, static_cast<float>(f["lineHeight"].number()));
    into.space = static_cast<float>(f["spaceAdvance"].number());
    into.tracking = static_cast<float>(f["tracking"].number());
    for (const auto& [key, g] : f["glyphs"].members()) {
      if (key.size() != 1) {
        continue;
      }
      const auto value = [&g](const char* k) { return static_cast<float>(g[k].number()); };
      into.glyphs[key.front()] = {{value("x"), value("y"), value("w"), value("h")},
                                  value("yOffset"), value("advance")};
    }
    SurfacePtr s = decode(assets.loadBytes(shared + std::string(f["file"].string())));
    if (s && colour != nullptr) {
      tintChrome(*s, *colour);
    }
    into.soft = &soft;
    for (std::size_t level = 0; level < into.atlas.size(); ++level) {
      SurfacePtr smaller = s ? halveSurface(*s) : nullptr;
      if (level == 2 && first && s) {
        bake(soft, into, *s);
      }
      queue(into.atlas[level], std::move(s));
      s = std::move(smaller);
    }
  };
  constexpr SDL_Color kMagenta{255, 125, 225, 255};
  constexpr SDL_Color kAmber{255, 215, 70, 255};
  font(out->gold_, "score_gold", nullptr, out->softGold_, true);
  font(out->cyan_, "arcade_cyan", nullptr, out->softCyan_, true);
  // The tinted copies take the plain one's cells.
  const auto tinted = [&](Font& into, const SDL_Color& colour) {
    font(into, "arcade_cyan", &colour, out->softCyan_, false);
    for (auto& [key, glyph] : into.glyphs) {
      glyph.soft = out->cyan_.glyphs[key].soft;
    }
  };
  tinted(out->magenta_, kMagenta);
  tinted(out->amber_, kAmber);
  // The popups' colours, and those of the design's own lines.
  std::vector<pack::Tone> colours(tints.begin(), tints.end());
  const auto wants = [&colours](pack::Tone tone) {
    if (std::ranges::find(colours, tone) == colours.end()) {
      colours.push_back(tone);
    }
  };
  const pack::SkinMetrics& measures = out->design_.skin;
  for (const pack::SkinText* t : {&measures.stripBallText, &measures.label, &measures.ball,
                                  &measures.mode, &measures.mission}) {
    wants(t->colour);
  }
  for (const pack::SkinText& t : measures.keys) {
    wants(t.colour);
  }
  wants(out->design_.idle.stripColour);
  wants(out->design_.idle.stripBadgeColour);
  out->tinted_.reserve(colours.size());
  for (const pack::Tone tone : colours) {
    const SDL_Color colour{tone.red, tone.green, tone.blue, 255};
    out->tinted_.emplace_back(tone, Font{});
    tinted(out->tinted_.back().second, colour);
  }

  out->assets_ = &assets;
  out->skin_ = skin;
  for (const char* surround : kSurrounds) {
    whole = whole && shipped(skin + surround + ".png");
  }
  for (const char* name : {"hud_strip", "hud_deck", "hud_deck_side", "hud_panel"}) {
    queue(out->art_[name], assets.loadSurface(skin + name + ".png"));
  }
  queue(out->art_["hud_jewels"], assets.loadSurface(shared + "hud_jewels.png"));
  if (!measures.plateAsset.empty()) {
    queue(out->art_["hud_key_plate"], assets.loadSurface(skin + "hud_key_plate.png"));
  }
  // The surround this screen shows first, so that drawing does not stop to
  // read it.
  if (whole) {
    out->surroundName_ =
        surroundFor(pack::arrange(out->design_, on.surface, on.idiom, on.tableWidth, on.tableHeight,
                                  on.tablet));
    queue(out->surround_,
          assets.loadSurface(skin + std::string(out->surroundName_) + ".png"));
  }
  for (std::size_t i = 0; i < pack::kControls; ++i) {
    for (std::size_t held = 0; held < 2; ++held) {
      Button& button = out->buttons_[i][held];
      SurfacePtr s = decode(assets.loadBytes(skin + "ctrl_" + kNames[i] +
                                             (held != 0 ? "_pressed.png" : "_normal.png")));
      button.width = s ? s->w : 0;
      for (TexturePtr& level : button.picture) {
        SurfacePtr smaller = s ? halveSurface(*s) : nullptr;
        queue(level, std::move(s));
        s = std::move(smaller);
      }
      // The smallest copy is fine enough for a blur.
      if (held == 0 && s) {
        const int sigma = std::max(1, static_cast<int>(std::lround(kBlur[i] * static_cast<float>(s->w))));
        SurfacePtr soft = shadowOf(*s, sigma);
        Shadow& shadow = out->shadows_[i];
        if (soft) {
          shadow.grow = static_cast<float>(soft->w) / static_cast<float>(s->w);
          shadow.growTall = static_cast<float>(soft->h) / static_cast<float>(s->h);
        }
        queue(shadow.texture, std::move(soft));
      }
    }
  }
  if (!whole) {
    uploads.truncate(before);
    return nullptr;
  }
  return out;
}

pack::DesignScreen PackSkin::arrange(const screen::Surface& surface, screen::Idiom idiom,
                                     float tableWidth, float tableHeight,
                                     bool tablet) const noexcept {
  pack::ArtShape shape;
  float w = 0.0F;
  float h = 0.0F;
  if (SDL_Texture* const t = buttons_[0][0].picture[0].get();
      t != nullptr && SDL_GetTextureSize(t, &w, &h)) {
    shape.flipper = h / w;
  }
  if (SDL_Texture* const t = art("hud_panel"); t != nullptr && SDL_GetTextureSize(t, &w, &h)) {
    shape.panel = w / h;
  }
  return pack::arrange(design_, surface, idiom, tableWidth, tableHeight, tablet, shape);
}

SDL_Texture* PackSkin::art(const std::string& name) const noexcept {
  const auto it = art_.find(name);
  return it == art_.end() ? nullptr : it->second.get();
}

void PackSkin::drawControl(SDL_Renderer* renderer, std::size_t which, bool held,
                           const SDL_FRect& to, float angle) const {
  const Button& button = buttons_[which][held ? 1 : 0];
  float dx = 1.0F;
  float dy = 1.0F;
  SDL_GetRenderScale(renderer, &dx, &dy);
  // The smallest copy that still has a texel for each pixel.
  std::size_t level = 0;
  while (level + 1 < button.picture.size() &&
         static_cast<float>(button.width >> (level + 1)) >= to.w * dx) {
    ++level;
  }
  renderPictureRotated(renderer, button.picture[level].get(), nullptr, &to,
                           static_cast<double>(angle), nullptr, SDL_FLIP_NONE);
}

PackSkin::Line PackSkin::layOut(const Font& font, std::string_view words) noexcept {
  Line line;
  for (const char c : words) {
    if (line.count == line.glyphs.size()) {
      break;
    }
    const char upper = c >= 'a' && c <= 'z' ? static_cast<char>(c - 'a' + 'A') : c;
    const auto it = font.glyphs.find(upper);
    if (upper == ' ') {
      line.glyphs[line.count++] = nullptr;
      line.natural += font.space;
    } else if (it != font.glyphs.end()) {
      line.glyphs[line.count++] = &it->second;
      line.natural += it->second.advance + font.tracking;
    }
  }
  return line;
}

void PackSkin::write(SDL_Renderer* renderer, const Line& line, float x, float y, float height,
                     float width, const Style& style, float alpha, float squash,
                     float squeeze) const {
  const Font& font = *style.font;
  if (line.natural <= 0.0F || alpha <= 0.0F || squash <= 0.0F) {
    return;
  }
  const float scale = std::min(height / font.lineHeight, width / (line.natural * squeeze));
  const float across = scale * squeeze;
  float dx = 0.0F;
  float dy = 0.0F;
  SDL_GetRenderScale(renderer, &dx, &dy);
  // The smallest copy of the atlas that still has a texel for each pixel.
  const float onScreen = scale * dx;
  const std::size_t level = onScreen <= 0.25F ? 2 : onScreen <= 0.5F ? 1 : 0;
  SDL_Texture* const atlas = font.atlas[level].get();
  const float shrink = 1.0F / static_cast<float>(1 << level);

  const auto draw = [&](float ox, float oy) {
    float at = x - line.natural * across * 0.5F + ox;
    const float top = y - font.lineHeight * scale * squash * 0.5F + oy;
    for (std::size_t i = 0; i < line.count; ++i) {
      const Glyph* g = line.glyphs[i];
      if (g == nullptr) {
        at += font.space * across;
        continue;
      }
      const SDL_FRect from{g->from.x * shrink, g->from.y * shrink, g->from.w * shrink,
                           g->from.h * shrink};
      const SDL_FRect to{at, top + g->drop * scale * squash, g->from.w * across,
                         g->from.h * scale * squash};
      renderPicture(renderer, atlas, &from, &to);
      at += (g->advance + font.tracking) * across;
    }
  };
  const float em = font.lineHeight * scale;
  if (film_ > 0.0F && font.soft != nullptr) {
    // The design's order: the halo, the dark edge, the shadow, the letters.
    const Soft& soft = *font.soft;
    const auto blurred = [&](SDL_Texture* mask, SDL_Color colour, float a, float ox, float oy) {
      SDL_SetTextureColorMod(mask, colour.r, colour.g, colour.b);
      SDL_SetTextureAlphaModFloat(mask, a);
      float at = x - line.natural * across * 0.5F + ox;
      const float top = y - em * squash * 0.5F + oy;
      const float pad = soft.pad * 4.0F;
      for (std::size_t i = 0; i < line.count; ++i) {
        const Glyph* g = line.glyphs[i];
        if (g == nullptr) {
          at += font.space * across;
          continue;
        }
        const SDL_FRect to{at - pad * across, top + (g->drop - pad) * scale * squash,
                           g->soft.w * 4.0F * across, g->soft.h * 4.0F * scale * squash};
        renderPicture(renderer, mask, &g->soft, &to);
        at += (g->advance + font.tracking) * across;
      }
    };
    const float tallInFilm = em * film_;
    if (style.halo) {
      blurred(soft.mask[tallInFilm < face::kSmallLine ? 1 : 0].get(), style.glow,
              (style.haloAlpha >= 0.0F ? style.haloAlpha
               : style.takeover        ? letters_.takeoverHalo
                                       : letters_.halo) *
                  alpha,
              0.0F, 0.0F);
    }
    const float edge =
        std::clamp(em * letters_.edgeShare, letters_.edgeLeast,
                   std::max(letters_.edgeLeast, letters_.edgeMost));
    SDL_SetTextureColorMod(atlas, letters_.edge.red, letters_.edge.green, letters_.edge.blue);
    // Eight copies lie over one another: each is thinner while the line fades.
    SDL_SetTextureAlphaModFloat(atlas, 1.0F - std::cbrt(1.0F - std::clamp(alpha, 0.0F, 1.0F)));
    for (const float ox : {-edge, 0.0F, edge}) {
      for (const float oy : {-edge, 0.0F, edge}) {
        if (ox != 0.0F || oy != 0.0F) {
          draw(ox, oy);
        }
      }
    }
    blurred(soft.mask[2].get(),
            {letters_.shadow.red, letters_.shadow.green, letters_.shadow.blue, 255},
            letters_.shadowAlpha * alpha, em * letters_.shadowX, em * letters_.shadowY);
    SDL_SetTextureColorMod(atlas, 255, 255, 255);
    SDL_SetTextureAlphaModFloat(atlas, alpha);
    draw(0.0F, 0.0F);
    SDL_SetTextureAlphaModFloat(atlas, 1.0F);
    return;
  }
  // A drop shadow, a neon glow around, then the letters.
  SDL_SetTextureColorMod(atlas, 0, 0, 0);
  SDL_SetTextureAlphaModFloat(atlas, 0.75F * alpha);
  draw(em * 0.04F, em * 0.08F);
  SDL_SetTextureBlendMode(atlas, SDL_BLENDMODE_ADD);
  SDL_SetTextureColorMod(atlas, style.glow.r, style.glow.g, style.glow.b);
  SDL_SetTextureAlphaModFloat(atlas, 0.14F * alpha);
  const float spread = em * 0.05F;
  for (const auto& [ox, oy] : {std::pair{-1.0F, 0.0F}, std::pair{1.0F, 0.0F}, std::pair{0.0F, -1.0F},
                               std::pair{0.0F, 1.0F}}) {
    draw(ox * spread, oy * spread);
  }
  SDL_SetTextureBlendMode(atlas, SDL_BLENDMODE_BLEND);
  SDL_SetTextureColorMod(atlas, 255, 255, 255);
  SDL_SetTextureAlphaModFloat(atlas, alpha);
  draw(0.0F, 0.0F);
  SDL_SetTextureAlphaModFloat(atlas, 1.0F);
}

void PackSkin::text(SDL_Renderer* renderer, std::string_view words, float x, float y, float height,
                    float width, const Style& style, float alpha, float squash) const {
  write(renderer, layOut(*style.font, words), x, y, height, width, style, alpha, squash);
}

void PackSkin::popup(SDL_Renderer* renderer, const Popup& what) {
  if (what.words.empty()) {
    return;
  }
  Laid& laid = laid_[what.slot % laid_.size()];
  if (laid.serial != what.serial || laid.font == nullptr) {
    // Figures in gold; words in the popup's colour.
    const char first = what.words.front();
    const Font* font = &cyan_;
    if (first == '+' || (first >= '0' && first <= '9')) {
      font = &gold_;
    } else {
      for (const auto& [tone, tinted] : tinted_) {
        if (tone == what.colour) {
          font = &tinted;
        }
      }
    }
    laid = {what.serial, font, layOut(*font, what.words), layOut(cyan_, what.sub)};
    for (const auto& [tone, tinted] : tinted_) {
      if (tone == what.accent) {
        laid.sub = layOut(tinted, what.sub);
      }
    }
  }
  const Font* sub = &cyan_;
  for (const auto& [tone, tinted] : tinted_) {
    if (tone == what.accent) {
      sub = &tinted;
    }
  }
  const SDL_Color accent{what.accent.red, what.accent.green, what.accent.blue, 255};
  const SDL_Color colour{what.colour.red, what.colour.green, what.colour.blue, 255};
  const bool two = !what.sub.empty();
  if (what.pill) {
    const float natural = laid.words.natural * what.height / laid.font->lineHeight;
    const float under = two ? laid.sub.natural * what.subHeight / sub->lineHeight : 0.0F;
    const float w = std::min(what.width, std::max(natural, under)) + what.height * 0.6F;
    const float h = what.height * 1.3F + (two ? what.subHeight * 1.2F : 0.0F);
    const SDL_FRect plate{what.x - w * 0.5F, what.y - what.height * 0.65F, w, h};
    SDL_SetRenderDrawBlendMode(renderer, SDL_BLENDMODE_BLEND);
    SDL_SetRenderDrawColor(renderer, 6, 8, 22, static_cast<Uint8>(185.0F * what.alpha));
    SDL_RenderFillRect(renderer, &plate);
    SDL_SetRenderDrawColor(renderer, accent.r, accent.g, accent.b,
                           static_cast<Uint8>(220.0F * what.alpha));
    SDL_RenderRect(renderer, &plate);
  }
  write(renderer, laid.words, what.x, what.y, what.height, what.width, {laid.font, accent},
        what.alpha);
  if (two) {
    write(renderer, laid.sub, what.x, what.y + what.height * 0.5F + what.subHeight * 0.6F,
          what.subHeight, what.width, {sub, colour}, what.alpha);
  }
}

void PackSkin::drawBack(SDL_Renderer* renderer, const pack::DesignScreen& where) {
  const char* const name = surroundFor(where);
  if (surroundName_ != name) {
    surroundName_ = name;
    surround_.reset();  // Freed before the next is read.
    surround_ = assets_->loadTexture(renderer, skin_ + name + ".png");
  }
  SDL_Texture* const t = surround_.get();
  float w = 0.0F;
  float h = 0.0F;
  if (t == nullptr || !SDL_GetTextureSize(t, &w, &h)) {
    return;
  }
  // Fills the screen, the middle of the picture kept.
  const float scale = std::max(where.surface.width / w, where.surface.height / h);
  const SDL_FRect to{(where.surface.width - w * scale) * 0.5F,
                     (where.surface.height - h * scale) * 0.5F, w * scale, h * scale};
  renderPicture(renderer, t, nullptr, &to);
}

const PackSkin::Font& PackSkin::fontOf(pack::Tone tone) const noexcept {
  for (const auto& [t, tinted] : tinted_) {
    if (t == tone) {
      return tinted;
    }
  }
  return cyan_;
}

// The design's two lines of a title (wrap_takeover_title()): one if it is a
// single word or short, else broken where the longer line is shortest and the
// two most alike.
PackSkin::Phrase PackSkin::hero(const Font& font, std::string_view words) const noexcept {
  Phrase out;
  out.whole = layOut(font, words);
  if (words.size() <= letters_.topOneLetters) {
    return out;
  }
  std::size_t at = std::string_view::npos;
  float least = 0.0F;
  for (std::size_t i = 0; i < words.size(); ++i) {
    if (words[i] != ' ') {
      continue;
    }
    const auto a = static_cast<float>(i);
    const auto b = static_cast<float>(words.size() - i - 1);
    const float score = std::max(a, b) * 2.0F + std::abs(a - b) * 0.4F;
    if (at == std::string_view::npos || score < least) {
      at = i;
      least = score;
    }
  }
  if (at != std::string_view::npos) {
    out.upper = layOut(font, words.substr(0, at));
    out.lower = layOut(font, words.substr(at + 1));
  }
  return out;
}

void PackSkin::sayTitle(SDL_Renderer* renderer, const Phrase& words, const screen::Rect& window,
                        float unit, const Style& style, float alpha, float squash,
                        float grow) const {
  const float width = window.w * 0.94F;
  const float room = std::max(
      0.0F, window.h - 2.0F * std::min(window.h * letters_.topInset, letters_.topInsetMost * unit));
  const float x = window.x + window.w * 0.5F;
  const float y = window.y + window.h * 0.5F;
  if (words.upper.count == 0) {
    write(renderer, words.whole, x, y, room * letters_.topOne * grow, width, style, alpha, squash);
    return;
  }
  const float tall = room * letters_.topTwo * grow;
  const float off = room * letters_.topApart * squash;
  write(renderer, words.upper, x, y - off, tall, width, style, alpha, squash);
  write(renderer, words.lower, x, y + off, tall, width, style, alpha, squash);
}

PackSkin::Phrase PackSkin::phrase(const Font& font, std::string_view words) noexcept {
  Phrase out;
  out.whole = layOut(font, words);
  // Broken at the space nearest its middle.
  std::size_t at = std::string_view::npos;
  const std::size_t middle = words.size() / 2;
  for (std::size_t i = 0; i < words.size(); ++i) {
    const auto far = [middle](std::size_t p) { return p > middle ? p - middle : middle - p; };
    if (words[i] == ' ' && (at == std::string_view::npos || far(i) < far(at))) {
      at = i;
    }
  }
  if (at != std::string_view::npos) {
    out.upper = layOut(font, words.substr(0, at));
    out.lower = layOut(font, words.substr(at + 1));
  }
  return out;
}

const PackSkin::Callout& PackSkin::callout(std::size_t which, const pack::BoardItem& item,
                                           bool strip, const pack::BoardRules& rules,
                                           float age) noexcept {
  Callout& callout_ = callouts_[which];
  // A strip's takeover changes its wide bay's line half way.
  const pack::StripWords bays = pack::stripWords(item, age);
  const bool takes = strip && item.replacesScore;
  const bool second = takes && bays.left != pack::stripWords(item, 0.0F).left;
  if (callout_.serial != item.serial || callout_.strip != strip || callout_.second != second) {
    const auto first = [](const pack::BoardWords& a, const pack::BoardWords& b) {
      return std::string_view(a[0] != '\0' ? a.data() : b.data());
    };
    const bool ticker = strip && !item.replacesScore;
    // A small message on a phone is its badge, one line, and no more
    // (boardModes.message_bay).
    const bool badge = ticker && item.mode == pack::BoardMode::MessageBay && item.stripBadge[0] != '\0';
    const std::string_view title = takes   ? bays.left
                                   : badge ? std::string_view(item.stripBadge.data())
                                   : strip ? first(item.stripTitle, item.title)
                                           : std::string_view(item.title.data());
    // A takeover's narrow bay has the badge alone; the strip's ticker keeps
    // its second line.
    const std::string_view sub = !strip   ? std::string_view(item.subtitle.data())
                                 : badge  ? std::string_view()
                                 : ticker ? first(item.stripSubtitle, item.subtitle)
                                          : bays.right;
    const pack::Tone one = badge    ? rules.badge
                           : ticker ? rules.ticker
                           : second ? rules.subtitle
                                    : rules.title;
    const pack::Tone two = ticker ? rules.ticker : rules.subtitle;
    callout_ = {item.serial,           strip,
                second,                phrase(fontOf(one), title),
                phrase(fontOf(two), sub), hero(fontOf(one), title)};
  }
  return callout_;
}

void PackSkin::say(SDL_Renderer* renderer, const Phrase& words, const screen::Rect& window,
                   float height, const Style& style, float alpha, float squash,
                   float grow) const {
  const float lineHeight = style.font->lineHeight;
  const float width = window.w * 0.94F;
  const auto tall = [&](const Line& line, float most) {
    return line.natural > 0.0F ? std::min(most, width * lineHeight / line.natural) : 0.0F;
  };
  const float x = window.x + window.w * 0.5F;
  const float y = window.y + window.h * 0.5F;
  const float each = std::min(height, window.h * 0.42F);  // Inside the rim.
  // One line or two is chosen at the size the words come to rest at: a slam's
  // growth must not break a line and then join it again.
  const float one = tall(words.whole, height);
  const bool whole =
      one >= 0.7F * height || std::min(tall(words.upper, each), tall(words.lower, each)) <= one;
  if (whole) {
    write(renderer, words.whole, x, y, tall(words.whole, height * grow), width, style, alpha, squash);
    return;
  }
  const float upper = tall(words.upper, each * grow);
  const float lower = tall(words.lower, each * grow);
  const float two = std::min(upper, lower);
  const float off = two * 0.52F * squash;
  write(renderer, words.upper, x, y - off, two, width, style, alpha, squash);
  write(renderer, words.lower, x, y + off, two, width, style, alpha, squash);
}

void PackSkin::sayFitted(SDL_Renderer* renderer, const Line& words, float x, float y,
                         float height, float width, float narrowest, const Style& style,
                         float alpha, float squash) const {
  const float wide = words.natural / style.font->lineHeight * height;
  const float squeeze = wide > 0.0F ? std::clamp(width / wide, narrowest, 1.0F) : 1.0F;
  write(renderer, words, x, y, height, width, style, alpha, squash, squeeze);
}

void PackSkin::sayLine(SDL_Renderer* renderer, const Line& words, const screen::Rect& window,
                       float height, float most, const Style& style, float alpha, float squash,
                       float age, bool still) const {
  constexpr float kNarrowest = 0.84F;  // minHorizontalScale.
  constexpr float kPointsASecond = 48.0F;
  constexpr float kLeadIn = 0.35F;
  const Font& font = *style.font;
  if (words.natural <= 0.0F) {
    return;
  }
  const auto capital = font.glyphs.find('H');
  const float letters = capital != font.glyphs.end() && capital->second.from.h > 0.0F
                            ? letters_.stripLeastCap * font.lineHeight / capital->second.from.h
                            : letters_.stripLeastCap;
  const float width = window.w;
  const float wanted = std::min(std::max(height, letters), most);
  const float least = std::min(letters, wanted);
  const float perPoint = words.natural / font.lineHeight;
  float tall = std::clamp(width / (perPoint * kNarrowest), least, wanted);
  if (still) {  // No scrolling with reduced motion: as small as it takes.
    tall = std::min(wanted, width / (perPoint * kNarrowest));
  }
  const float squeeze = std::clamp(width / (perPoint * tall), kNarrowest, 1.0F);
  const float wide = perPoint * tall * squeeze;
  const float over = std::max(0.0F, wide - width);
  const float shift =
      over > 0.0F ? over * 0.5F - std::clamp((age - kLeadIn) * kPointsASecond, 0.0F, over) : 0.0F;
  // Scrolling words stay inside the frame.
  SDL_Rect was{};
  const bool clipped = SDL_RenderClipEnabled(renderer) && SDL_GetRenderClipRect(renderer, &was);
  if (over > 0.5F) {
    const float edge = (window.w - width) * 0.5F;
    SDL_Rect inner{static_cast<int>(std::floor(window.x + edge)),
                   static_cast<int>(std::floor(window.y)), static_cast<int>(std::ceil(width)),
                   static_cast<int>(std::ceil(window.h))};
    if (clipped) {
      SDL_GetRectIntersection(&inner, &was, &inner);
    }
    SDL_SetRenderClipRect(renderer, &inner);
  }
  write(renderer, words, window.x + window.w * 0.5F + shift, window.y + window.h * 0.5F, tall,
        wide + 1.0F, style, alpha, squash, squeeze);
  if (over > 0.5F) {
    SDL_SetRenderClipRect(renderer, clipped ? &was : nullptr);
  }
}

namespace {

// How much of the callout is there: up with the way in, down with the way out.
float presence(const pack::LedBoard::View& view) noexcept {
  const float e = pack::eased(view.ease, view.u);
  switch (view.phase) {
    case pack::LedBoard::Phase::Enter:
      return e;
    case pack::LedBoard::Phase::Exit:
      return 1.0F - e;
    case pack::LedBoard::Phase::Hold:
      break;
  }
  return 1.0F;
}

// What a transition does to the callout, and to what it takes the place of.
struct Look {
  float alpha = 1.0F;
  float squash = 1.0F;
  float scale = 1.0F;
  float underAlpha = 0.0F;
  float underSquash = 1.0F;
  screen::Rect clip{};       // Where the callout shows,
  screen::Rect underClip{};  // and what was there before it.
};

Look lookOf(const pack::LedBoard::View& view, const screen::Rect& r, bool covers) noexcept {
  const float raw = presence(view);
  const float p = std::clamp(raw, 0.0F, 1.0F);
  Look look;
  look.clip = look.underClip = r;
  look.underAlpha = 1.0F - p;
  switch (view.transition) {
    case pack::BoardTransition::Fade:
      look.alpha = p;
      break;
    case pack::BoardTransition::ZoomSlam:
      look.alpha = std::min(1.0F, 2.0F * p);
      if (view.phase == pack::LedBoard::Phase::Enter) {
        look.scale = view.scalePeak + (1.0F - view.scalePeak) * raw;
      }
      break;
    case pack::BoardTransition::WipeLeft: {
      // In from the right edge; out to the left.
      const float w = r.w * p;
      const bool out = view.phase == pack::LedBoard::Phase::Exit;
      look.clip = {out ? r.x : r.x + r.w - w, r.y, w, r.h};
      look.underClip = {out ? r.x + w : r.x, r.y, r.w - w, r.h};
      look.underAlpha = p < 1.0F ? 1.0F : 0.0F;
      break;
    }
    case pack::BoardTransition::IrisBurst:
      // Opening from the middle.
      look.clip = {r.x + r.w * (1.0F - p) * 0.5F, r.y + r.h * (1.0F - p) * 0.5F, r.w * p, r.h * p};
      break;
    case pack::BoardTransition::VerticalFlip:
      // What was there turns away in the first half, the callout up in the second.
      look.squash = covers ? std::max(0.0F, 2.0F * p - 1.0F) : p;
      look.underSquash = std::max(0.0F, 1.0F - 2.0F * p);
      look.underAlpha = p < 0.5F ? 1.0F : 0.0F;
      break;
  }
  return look;
}

void clipTo(SDL_Renderer* renderer, const screen::Rect& r) noexcept {
  const SDL_Rect to{static_cast<int>(std::floor(r.x)), static_cast<int>(std::floor(r.y)),
                    std::max(0, static_cast<int>(std::ceil(r.w))),
                    std::max(0, static_cast<int>(std::ceil(r.h)))};
  SDL_SetRenderClipRect(renderer, &to);
}

// A neon rim's pulse: no faster than the design's photosensitivity guard.
float pulse(const pack::BoardItem& item, float age, bool reduceMotion) noexcept {
  const float hz = std::min(item.tubeHz, reduceMotion ? 1.2F : 2.2F);
  return 0.5F + 0.5F * std::cos(age * hz * 6.2831853F);
}

// How far a rounded corner cuts into a row this far from the nearer edge.
float cornerCut(float from, float radius) noexcept {
  if (from >= radius) {
    return 0.0F;
  }
  const float in = radius - std::max(0.0F, from);
  return radius - std::sqrt(std::max(0.0F, radius * radius - in * in));
}

// A filled rectangle with its corners rounded, in the colour set.
void fillRounded(SDL_Renderer* renderer, const screen::Rect& r, float radius) noexcept {
  radius = std::max(0.0F, std::min({radius, r.w * 0.5F, r.h * 0.5F}));
  const SDL_FRect middle{r.x, r.y + radius, r.w, r.h - 2.0F * radius};
  SDL_RenderFillRect(renderer, &middle);
  if (radius <= 0.0F) {
    return;
  }
  float dx = 1.0F;
  float dy = 1.0F;
  SDL_GetRenderScale(renderer, &dx, &dy);
  std::array<SDL_FRect, 128> rows{};
  const int half = std::clamp(static_cast<int>(std::ceil(radius * dy)), 1, 64);
  const float high = radius / static_cast<float>(half);
  for (int i = 0; i < half; ++i) {
    const float from = high * (static_cast<float>(i) + 0.5F);
    const float in = cornerCut(from, radius);
    const float y = high * static_cast<float>(i);
    rows[static_cast<std::size_t>(2 * i)] = {r.x + in, r.y + y, r.w - 2.0F * in, high};
    rows[static_cast<std::size_t>(2 * i + 1)] = {r.x + in, r.y + r.h - y - high, r.w - 2.0F * in,
                                                 high};
  }
  SDL_RenderFillRects(renderer, rows.data(), 2 * half);
}

// A lit window: dark glass with faint scanlines, and a rim in the callout's
// colour. Nothing bright is put behind the letters.
void glass(SDL_Renderer* renderer, const screen::Rect& r, const pack::BoardRules& rules,
           pack::Tone rim, float alpha, float glow, float radius,
           const pack::LetterRules::Weight* slim) noexcept {
  const auto level = [alpha](float a) {
    return static_cast<Uint8>(std::clamp(a * alpha, 0.0F, 255.0F));
  };
  SDL_SetRenderDrawBlendMode(renderer, SDL_BLENDMODE_BLEND);
  SDL_SetRenderDrawColor(renderer, rules.glass.red, rules.glass.green, rules.glass.blue,
                         level(static_cast<float>(rules.glassAlpha)));
  fillRounded(renderer, r, radius);
  std::array<SDL_FRect, 64> lines{};
  const float gap = std::max(3.0F, r.h / static_cast<float>(lines.size()));
  int count = 0;
  for (float y = r.y + 1.0F; y < r.y + r.h && count < static_cast<int>(lines.size()); y += gap) {
    const float in = cornerCut(std::min(y - r.y, r.y + r.h - y - 1.0F), radius);
    lines[static_cast<std::size_t>(count++)] = {r.x + in, y, r.w - 2.0F * in, 1.0F};
  }
  SDL_SetRenderDrawColor(renderer, 0, 0, 0, level(60.0F));
  SDL_RenderFillRects(renderer, lines.data(), count);
  // The design's rim (draw_led_window): 3 points at full strength, and
  // inside them 2 more at 0.35 of it.
  const auto ring = [&](float in, float line, float strength) {
    const SDL_FColor colour{static_cast<float>(rim.red) / 255.0F,
                            static_cast<float>(rim.green) / 255.0F,
                            static_cast<float>(rim.blue) / 255.0F,
                            std::clamp(strength * glow * alpha * 230.0F / 255.0F, 0.0F, 1.0F)};
    drawRing(renderer, {r.x + in, r.y + in, r.w - 2.0F * in, r.h - 2.0F * in}, line, radius - in,
             colour);
  };
  // A phone's low bar has a finer one, to leave its letters room.
  if (slim != nullptr) {
    const float in = rules.letters.stripFrameInset;
    ring(in, slim->frame, slim->frameAlpha);
    ring(in + slim->frame, slim->glow, slim->glowAlpha);
    return;
  }
  ring(1.0F, 3.0F, 1.0F);
  ring(4.0F, 2.0F, 0.35F);
}

// A cabinet window with nothing timed in it: dark glass and faint scanlines.
void restGlass(SDL_Renderer* renderer, const screen::Rect& r, const pack::LetterRules& t,
               float radius) noexcept {
  SDL_SetRenderDrawBlendMode(renderer, SDL_BLENDMODE_BLEND);
  SDL_SetRenderDrawColor(renderer, t.restFill.red, t.restFill.green, t.restFill.blue,
                         t.restAlpha);
  fillRounded(renderer, r, radius);
  if (t.restStep < 1.0F) {
    return;
  }
  std::array<SDL_FRect, 128> lines{};
  std::size_t count = 0;
  for (float y = r.y + t.restStep * 0.5F; y < r.y + r.h - 1.0F && count < lines.size();
       y += t.restStep) {
    const float in = cornerCut(std::min(y - r.y, r.y + r.h - y - 1.0F), radius);
    lines[count++] = {r.x + in, y, r.w - 2.0F * in, 1.0F};
  }
  SDL_SetRenderDrawColor(renderer, 0, 0, 0,
                         static_cast<Uint8>(std::lround(t.restDarkening * 255.0F)));
  SDL_RenderFillRects(renderer, lines.data(), static_cast<int>(count));
}

// One message as a window says it: the one up, or the one it takes over from.
template <class Words>
struct Said {
  const pack::BoardItem* item = nullptr;  // Null: none.
  const Words* words = nullptr;
  float age = 0.0F;    // Seconds since it began,
  float shown = 0.0F;  // its scene's,
  float left = 1.0F;   // and seconds still to go.
  bool covers = false;  // It takes this window.
  // On a phone's bar, how heavy it stands there; null: not on one.
  const pack::LetterRules::Weight* slim = nullptr;
};

// The board as this message's words come in: a phone's bar has its own slam.
template <class Words>
pack::LedBoard::View entering(const pack::LedBoard::View& board, const Said<Words>& said) noexcept {
  pack::LedBoard::View out = board;
  if (said.slim != nullptr && said.slim->peak >= 0.0F) {
    out.scalePeak = said.slim->peak;
  }
  return out;
}

// A message coming over another: the glass never clears between them, so the
// score never shows (messageHandoffRule).
template <class Words, class Over>
void handOver(SDL_Renderer* renderer, const PackSkin::Readout& now, const screen::Rect& r,
              float radius, const Said<Words>& said, const Said<Words>& from, const Over& over) {
  constexpr float kOut = 0.08F;  // outgoingCrossfadeSec,
  constexpr float kIn = 0.16F;
  constexpr float kStill = 0.14F;  // and both ways with reduce motion.
  const float p = std::clamp(presence(now.board), 0.0F, 1.0F);
  const float age = now.board.age;
  Look in = lookOf(entering(now.board, said), r, true);
  Look out;
  out.clip = in.underClip = r;
  const auto lit = [&](const screen::Rect& clip, const Said<Words>& who) {
    clipTo(renderer, clip);
    const float rim = 0.65F + 0.35F * pulse(*who.item, who.age, now.reduceMotion);
    glass(renderer, r, *now.rules, who.item->tube, 1.0F, rim, radius, who.slim);
  };
  if (!now.reduceMotion && now.board.transition == pack::BoardTransition::WipeLeft) {
    // A curtain across the old, frozen.
    const Look whole;
    if (in.underClip = {r.x, r.y, r.w - in.clip.w, r.h}; in.underClip.w >= 1.0F) {
      lit(in.underClip, from);
      over(from, whole);
    }
    if (in.clip.w >= 1.0F) {
      lit(in.clip, said);
      over(said, whole);
    }
    SDL_SetRenderClipRect(renderer, nullptr);
    return;
  }
  lit(r, said);
  if (now.reduceMotion) {
    out.alpha = std::max(0.0F, 1.0F - age / kStill);
    in = Look{};
    in.alpha = std::min(1.0F, age / kStill);
    in.clip = r;
  } else if (now.board.transition == pack::BoardTransition::VerticalFlip) {
    out.squash = std::max(0.0F, 1.0F - 2.0F * p);
    out.alpha = p < 0.5F ? 1.0F : 0.0F;
  } else {
    out.alpha = std::max(0.0F, 1.0F - age / kOut);
    if (now.board.transition == pack::BoardTransition::Fade) {
      in.alpha = std::min(1.0F, age / kIn);
    }
  }
  if (out.alpha > 0.0F && out.squash > 0.0F) {
    over(from, out);
  }
  if (in.clip.w >= 1.0F && in.clip.h >= 1.0F) {
    clipTo(renderer, in.clip);
    over(said, in);
  }
  SDL_SetRenderClipRect(renderer, nullptr);
}

// One window: what is there as ever, or a callout coming over it or going.
template <class Words, class Under, class Over>
void window(SDL_Renderer* renderer, const PackSkin::Readout& now, const screen::Rect& r,
            float radius, const Said<Words>& said, const Said<Words>& from, const Under& under,
            const Over& over) {
  if (!said.covers) {
    under(1.0F, 1.0F);
    return;
  }
  if (from.item != nullptr && from.covers) {
    handOver(renderer, now, r, radius, said, from, over);
    return;
  }
  const pack::BoardItem& item = *said.item;
  const Look look = lookOf(entering(now.board, said), r, true);
  if (look.underAlpha > 0.0F && look.underClip.w >= 1.0F) {
    clipTo(renderer, look.underClip);
    under(look.underAlpha, look.underSquash);
  }
  if (look.clip.w >= 1.0F && look.clip.h >= 1.0F) {
    clipTo(renderer, look.clip);
    // Every message's frame pulses, between 0.65 and 1.
    const float rim = 0.65F + 0.35F * pulse(item, now.board.age, now.reduceMotion);
    glass(renderer, r, *now.rules, item.tube, look.alpha, rim, radius, said.slim);
    over(said, look);
  }
  SDL_SetRenderClipRect(renderer, nullptr);
}

// The design's burst sprite behind the title, in the message's colour, faint
// enough to leave the letters clear: 0.62 of the window wide, turning.
void burst(SDL_Renderer* renderer, const PackSkin::Readout& now, SDL_Texture* art,
           const screen::Rect& r, float age, float alpha) noexcept {
  if (art == nullptr) {
    return;
  }
  const float side = r.w * 0.62F;
  const SDL_FRect to{r.x + (r.w - side) * 0.5F, r.y + (r.h - side) * 0.5F, side, side};
  const double angle =
      now.reduceMotion ? 0.0 : std::fmod(static_cast<double>(age) * 50.0, 360.0);
  SDL_SetTextureAlphaModFloat(art, std::clamp(0.24F * alpha, 0.0F, 1.0F));
  renderPictureRotated(renderer, art, nullptr, &to, angle, nullptr, SDL_FLIP_NONE);
  SDL_SetTextureAlphaModFloat(art, 1.0F);
}

// The room for words inside a lit window's frame: what say() and sayLine()
// take 0.94 of.
screen::Rect inside(screen::Rect r, float frame) noexcept {
  r.x += frame * 0.5F;
  r.w = std::max(0.0F, r.w - frame);
  return r;
}

SDL_Color halo(pack::Tone tone) noexcept { return {tone.red, tone.green, tone.blue, 255}; }

// The dark glass behind the status readout.
void backdrop(SDL_Renderer* renderer, const screen::Rect& r, const pack::Tone& tone,
              std::uint8_t most, float alpha, float radius) noexcept {
  if (alpha <= 0.0F) {
    return;
  }
  SDL_SetRenderDrawBlendMode(renderer, SDL_BLENDMODE_BLEND);
  SDL_SetRenderDrawColor(renderer, tone.red, tone.green, tone.blue,
                         static_cast<Uint8>(static_cast<float>(most) * alpha));
  fillRounded(renderer, r, radius);
}

// How much of the window the status readout has: all of it once it is in,
// less while it comes or goes.
float statusShare(const PackSkin::Readout& now) noexcept {
  return now.statusBoard == nullptr
             ? 0.0F
             : std::min(1.0F, now.statusBoard->now().alpha + now.statusBoard->was().alpha);
}

}  // namespace

void PackSkin::slot(SDL_Renderer* renderer, std::string_view words, const pack::DesignText& at,
                    float alpha, float squash, float grow) const {
  if (at.height > 0.0F) {
    Style style{at.gold ? &gold_ : &fontOf(at.colour), halo(at.glow)};
    if (film_ > 0.0F && at.gold) {
      style = {&gold_, face::kScoreColour};
    } else if (words == "SCORE") {
      style.halo = false;
    }
    text(renderer, words, at.x, at.y, at.height * grow, at.width, style, alpha, squash);
  }
}

// The upright bar. A callout that replaces the score takes both windows: its
// title in the wide one, its badge in the narrow one. Any other takes the
// narrow window and leaves the score.
void PackSkin::drawStripBoard(SDL_Renderer* renderer, const pack::DesignScreen& where,
                              const Readout& now) {
  film_ = face::kFilmPhone;
  const Style magenta{&magenta_, {255, 30, 175, 255}};
  const pack::DesignText& ball = where.ballText;
  const pack::BoardItem* const item = now.board.item;
  using Told = Said<Callout>;
  // The message up, and the one it is coming over, as each window takes them.
  Told said;
  Told from;
  const pack::LetterRules& letters = now.rules->letters;
  const auto weight = [&letters](const pack::BoardItem& i) {
    return &letters.stripWeights[i.mode == pack::BoardMode::Takeover      ? 2U
                                 : i.mode == pack::BoardMode::StripBanner ? 1U
                                                                          : 0U];
  };
  if (item != nullptr) {
    said = {item, &callout(0, *item, true, *now.rules, now.board.age), now.board.age,
            now.board.shown, now.board.left, false, weight(*item)};
  }
  if (const pack::BoardItem* old = now.board.from; old != nullptr) {
    from = {old, &callout(1, *old, true, *now.rules, now.board.fromAge), now.board.fromAge,
            now.board.fromShown, 0.0F, false, weight(*old)};
  }
  // The room for words in a bay: inside its frame above and below, and at the
  // sides.
  const auto tall = [&](const screen::Rect& bay) {
    return std::max(1.0F, bay.h - 2.0F * letters.stripInset);
  };
  const auto oneLine = [&](const Line& line, const screen::Rect& in, float height, float most,
                           const Style& style, float alpha, float squash, float since) {
    sayLine(renderer, line, in, height, most, style, alpha, squash, since, now.reduceMotion);
  };
  const auto wideText = inside(where.score, 2.0F * letters.stripWidePadding);
  const auto smallText = inside(where.status, 2.0F * letters.stripSmallPadding);
  const float wideTall = tall(where.score);
  const float smallTall = tall(where.status);
  // The idle hint takes both bays from a passing message.
  const bool hinting = !now.stripHint[0].empty() && (item == nullptr || item->priority <= 1);
  if (letters.stripRest) {
    pack::LetterRules rest = letters;
    rest.restFill = letters.stripRestFill;
    rest.restAlpha = letters.stripRestAlpha;
    rest.restStep = letters.stripRestStep;
    rest.restDarkening = letters.stripRestDarkening;
    restGlass(renderer, where.score, rest, where.corner);
    restGlass(renderer, where.status, rest, where.corner);
  }
  const auto takesScore = [](Told& t) { t.covers = t.item != nullptr && t.item->replacesScore; };
  takesScore(said);
  takesScore(from);
  if (hinting) {
    said.covers = from.covers = false;
  }

  window(
      renderer, now, where.score, where.corner, said, from,
      [&](float alpha, float squash) {
        if (hinting) {
          const pack::Tone tone = design_.idle.stripColour;
          oneLine(layOut(fontOf(tone), now.stripHint[0]), wideText,
                  wideTall * letters.stripWideFill, wideTall, {&fontOf(tone), halo(tone)}, alpha,
                  squash, 0.0F);
          return;
        }
        slot(renderer, grouped(now.score), where.scoreText, alpha, squash, now.scoreScale);
      },
      [&](const Told& who, const Look& look) {
        // The second text of a two-phase takeover has its own colour, and its
        // own time for scrolling.
        const bool second = who.words->second;
        oneLine(who.words->title.whole, wideText, wideTall * who.slim->wideFill * look.scale,
                wideTall,
                {&fontOf(second ? now.rules->subtitle : now.rules->title),
                 second ? face::kSubColour : halo(who.item->tube), true, true, who.slim->halo},
                look.alpha, look.squash, who.age - (second ? who.item->stripHold * 0.5F : 0.0F));
      });

  // A takeover without a badge leaves the narrow bay as it was.
  const auto takesBay = [](Told& t) {
    t.covers = t.item != nullptr && (!t.item->replacesScore || t.words->sub.whole.count > 0);
  };
  takesBay(said);
  takesBay(from);
  if (hinting) {
    said.covers = from.covers = false;
  }
  window(
      renderer, now, where.status, where.corner, said, from,
      [&](float alpha, float squash) {
        if (hinting) {
          const pack::Tone tone = design_.idle.stripBadgeColour;
          oneLine(layOut(fontOf(tone), now.stripHint[1]), smallText,
                  smallTall * letters.stripSmallFill, smallTall, {&fontOf(tone), halo(tone)},
                  alpha, squash, 0.0F);
          return;
        }
        // A plain message (a hint, a rule's word) takes this window.
        if (now.message.empty()) {
          const float share = statusShare(now);
          slot(renderer, now.status, ball, alpha * (1.0F - share), squash);
          if (share <= 0.0F) {
            return;
          }
          const pack::StatusStyle& style = now.rules->status;
          backdrop(renderer, where.status, style.glass, style.stripAlpha, alpha * share,
                   where.corner);
          for (const pack::StatusBoard::Layer* layer :
               {&now.statusBoard->was(), &now.statusBoard->now()}) {
            // At rest the ball and multiplier stand in the table's own
            // colour (idleTelemetryColorRule).
            pack::DesignText at = ball;
            if (layer->words.state != "idleTableTelemetry") {
              at.colour = at.glow =
                  layer->words.state == "hurryUpActive" ? style.hurry : style.strip;
            }
            slot(renderer, layer->words.strip, at, alpha * layer->alpha, squash);
          }
          return;
        }
        oneLine(layOut(magenta_, now.message), smallText, ball.height, smallTall, magenta, alpha,
                squash, 0.0F);
      },
      [&](const Told& who, const Look& look) {
        if (who.item->replacesScore) {
          oneLine(who.words->sub.whole, smallText, smallTall * who.slim->smallFill * look.scale,
                  smallTall, {&fontOf(now.rules->subtitle), face::kSubColour, true,
                              who.item->mode == pack::BoardMode::Takeover, who.slim->halo},
                  look.alpha, look.squash, who.age);
          return;
        }
        // The ticker: its title, the score untouched.
        const Line& line = who.words->title.whole.count > 0 ? who.words->title.whole
                                                            : who.words->sub.whole;
        const bool badge =
            who.item->mode == pack::BoardMode::MessageBay && who.item->stripBadge[0] != '\0';
        oneLine(line, smallText, smallTall * who.slim->smallFill * look.scale, smallTall,
                {&fontOf(badge ? now.rules->badge : now.rules->ticker), halo(who.item->tube), true,
                 false, who.slim->halo},
                look.alpha,
                look.squash, who.age);
      });
}

// The tall panel. A takeover has all three windows: title, payoff, then the
// rolling score over a ticker. Anything less keeps the score and the ball,
// and takes the two bays of the third window.
void PackSkin::drawPanelBoard(SDL_Renderer* renderer, const pack::DesignScreen& where,
                              const Readout& now) {
  film_ = face::kFilmCabinet;
  const pack::BoardRules& rules = *now.rules;
  const pack::LetterRules& letters = rules.letters;
  const Style gold{&gold_, {255, 200, 50, 255}};
  // The design's screens are 960 points high; its insets go by that.
  const float unit = where.surface.height / 960.0F;
  const bool divided = rules.keepBottom > rules.keepTop;
  const screen::Rect third{where.message.x, where.message.y, where.message.w,
                           where.detail.y + where.detail.h - where.message.y};
  if (letters.rest) {
    restGlass(renderer, where.score, letters, where.corner);
    restGlass(renderer, where.status, letters, where.corner);
    if (divided) {
      restGlass(renderer, where.message, letters, where.corner);
      restGlass(renderer, where.detail, letters, where.corner);
    } else {
      restGlass(renderer, third, letters, where.corner);
    }
  }
  const screen::Rect& r = where.panel;
  const float x = r.x + r.w * 0.5F;
  const Style plain{&fontOf(where.modeText.colour), halo(where.modeText.glow)};
  // The two lines of the third window stand on the policy's lines, as tall and
  // as wide as the design's mode and mission lines.
  const float high = where.modeText.height;
  const float wide = where.modeText.width;
  const auto line = [&](std::string_view words, float at, float size, float width,
                        const Style& style, float alpha, float squash) {
    text(renderer, words, x, r.y + r.h * at, std::max(10.0F, size), width, style, alpha, squash);
  };
  const pack::BoardItem* const item = now.board.item;
  using Told = Said<Callout>;
  Told up;
  Told from;
  if (item != nullptr) {
    up = {item, &callout(0, *item, false, rules, now.board.age), now.board.age,
            now.board.shown, now.board.left, false};
  }
  if (const pack::BoardItem* old = now.board.from; old != nullptr) {
    from = {old, &callout(1, *old, false, rules, now.board.fromAge), now.board.fromAge,
            now.board.fromShown, 0.0F, false};
  }
  const float shown = item != nullptr ? std::clamp(presence(now.board), 0.0F, 1.0F) : 0.0F;
  // What moves behind the words: a takeover's scene in the windows it names,
  // any other message's in the third; where there is none, its burst.
  const auto behind = [&](const Told& who, std::uint8_t window, const screen::Rect& in,
                          const Look& look, bool burstToo) {
    const bool wide = who.item->mode == pack::BoardMode::Takeover && who.item->replacesWide;
    if (who.item->scene >= 0 && now.scenes != nullptr && now.spec != nullptr) {
      const std::uint8_t windows =
          wide ? now.spec->presentation.scenes[static_cast<std::size_t>(who.item->scene)].windows
               : pack::kSceneBays;
      if ((windows & window) != 0) {
        now.scenes->draw(renderer, *now.spec, who.item->scene,
                         {in, where.corner, who.shown, who.left, look.alpha, look.squash,
                          now.reduceMotion});
      }
    } else if (burstToo && window == (wide ? pack::kSceneTitle : pack::kSceneBays)) {
      const bool current = who.item == item;
      burst(renderer, now, current ? now.boardFx : now.fromFx, in, who.age,
            current ? shown : look.alpha);
    }
  };
  // The bays of the third window, on the table's own lines.
  const pack::PanelBays bays = pack::panelBays(where, rules);
  screen::Rect upper = bays.upper;
  if (rules.keepBottom <= rules.keepTop) {
    // The words stay on their line, and inside the glass of the data's box.
    const float middle = upper.y + upper.h * 0.5F;
    const float half = std::clamp(middle - where.message.y, 0.0F, upper.h * 0.5F);
    upper.y = middle - half;
    upper.h = half * 2.0F;
  }
  const screen::Rect& lower = bays.lower;
  const std::string_view ball = item != nullptr && item->ballText[0] != '\0'
                                    ? std::string_view(item->ballText.data())
                                    : std::string_view(now.wideStatus.empty() ? now.status
                                                                              : now.wideStatus);

  const auto takesWide = [](Told& t) { t.covers = t.item != nullptr && t.item->replacesWide; };
  takesWide(up);
  takesWide(from);
  window(
      renderer, now, where.score, where.corner, up, from,
      [&](float alpha, float squash) {
        slot(renderer, "SCORE", where.scoreLabel, alpha, squash);
        slot(renderer, grouped(now.score), where.scoreText, alpha, squash, now.scoreScale);
      },
      [&](const Told& who, const Look& look) {
        behind(who, pack::kSceneTitle, where.score, look, true);
        sayTitle(renderer, who.words->hero, inside(where.score, face::kCabinetFrame), unit,
                 {&fontOf(rules.title), halo(who.item->tube), true, true}, look.alpha,
                 look.squash, look.scale);
      });

  window(
      renderer, now, where.status, where.corner, up, from,
      [&](float alpha, float squash) {
        slot(renderer, ball, where.ballText, alpha, squash);
      },
      [&](const Told& who, const Look& look) {
        behind(who, pack::kSceneSecond, where.status, look, false);
        const float h = where.status.h;
        const float room =
            h - 2.0F * std::min(h * letters.secondInset, letters.secondInsetMost * unit);
        say(renderer, who.words->sub, inside(where.status, face::kCabinetFrame),
            room * letters.secondLine,
            {&fontOf(rules.subtitle), face::kSubColour, true,
             who.item->mode == pack::BoardMode::Takeover},
            look.alpha, look.squash, look.scale);
      });
  // The third window's bays are every message's; but the idle hint takes
  // them from a passing one (the serve's "READY TO LAUNCH" loops until then).
  const bool hinting = !now.hint[0].empty() && (item == nullptr || item->priority <= 1);
  up.covers = up.item != nullptr && !hinting;
  from.covers = from.item != nullptr && !hinting;

  const auto [first, second] = halves(now.message);
  const auto upperUnder = [&](float alpha, float squash) {
        // With nothing to say, the hint if it is due, else the table's status.
        if (now.message.empty() && !now.hint[0].empty()) {
          line(now.hint[0], rules.line1Y, high, wide, plain, alpha, squash);
        } else if (now.message.empty()) {
          if (const float share = statusShare(now); share > 0.0F) {
            if (!letters.rest) {
              backdrop(renderer, upper, rules.status.glass, rules.status.wideAlpha, alpha * share,
                       where.corner);
            }
            for (const pack::StatusBoard::Layer* layer :
                 {&now.statusBoard->was(), &now.statusBoard->now()}) {
              line(layer->words.top, rules.line1Y, high, wide,
                   {&fontOf(rules.status.line1), halo(rules.status.line1)}, alpha * layer->alpha,
                   squash);
            }
          }
        } else if (second.empty()) {
          line(first, rules.line1Y, high, wide, plain, alpha, squash);
        } else {
          line(first, rules.line1Y - 0.73F * high / r.h, high, wide, plain, alpha, squash);
          line(second, rules.line1Y + 0.73F * high / r.h, high, wide, plain, alpha, squash);
        }
  };
  // The third window has at most three lines (widePanelWindow3LineRule): the
  // title on one, and what is under it on one unless its capitals would come
  // too small, when it takes two and all three are smaller.
  struct Third {
    float title = 0.0F;
    float sub = 0.0F;
    bool two = false;
  };
  const auto widthIn = [](const screen::Rect& in) {
    return std::max(0.0F, in.w - face::kCabinetFrame) * 0.94F;
  };
  const auto thirdOf = [&](const Callout& words) {
    Third out{r.h * letters.thirdTitle, r.h * letters.thirdSub};
    const Font& font = fontOf(rules.subtitle);
    const float per = words.sub.whole.natural / font.lineHeight;
    const auto capital = font.glyphs.find('H');
    if (per > 0.0F && words.sub.upper.count > 0 && capital != font.glyphs.end()) {
      const float one = std::min(out.sub, widthIn(lower) / (per * letters.thirdSubNarrowest));
      out.two = one * capital->second.from.h / font.lineHeight < letters.thirdWrapBelow;
    }
    if (out.two && words.title.whole.count > 0) {
      out.title *= letters.thirdThreeScale;
      out.sub *= letters.thirdThreeScale;
    }
    // Each stays clear of the glass's edge above and below.
    const float above = r.y + r.h * rules.line1Y - where.message.y - letters.thirdMargin;
    const float below =
        where.detail.y + where.detail.h - (r.y + r.h * rules.line2Y) - letters.thirdMargin;
    out.title = std::min(out.title, std::max(1.0F, 2.0F * above));
    const float room = std::max(1.0F, std::min(2.0F * below, lower.h));
    out.sub = std::min(out.sub, out.two ? room / 2.04F : room);
    return out;
  };
  const auto upperOver = [&](const Told& who, const Look& look) {
        if (who.item->replacesWide) {
          line(grouped(now.score), rules.line1Y, 0.8F * where.scoreText.height * now.scoreScale,
               std::min(wide, 0.94F * (upper.w - face::kCabinetFrame)), gold, look.alpha, look.squash);
          return;
        }
        sayFitted(renderer, who.words->title.whole, upper.x + upper.w * 0.5F,
                  r.y + r.h * rules.line1Y, thirdOf(*who.words).title * look.scale, widthIn(upper),
                  letters.thirdTitleNarrowest,
                  {&fontOf(rules.title), halo(who.item->tube)}, look.alpha, look.squash);
  };

  const auto lowerUnder = [&](float alpha, float squash) {
        const float share = statusShare(now);
        // The table's status readout owns this window in play; the best score
        // is not shown here (design 5.11b, showBestDuringActivePlay).
        if (now.message.empty() && !now.hint[1].empty()) {
          line(now.hint[1], rules.line2Y, where.missionText.height, where.missionText.width, plain,
               alpha, squash);
          return;
        }
        if (share <= 0.0F) {
          return;
        }
        if (!letters.rest) {
          backdrop(renderer, lower, rules.status.glass, rules.status.wideAlpha, alpha * share,
                   where.corner);
        }
        for (const pack::StatusBoard::Layer* layer :
             {&now.statusBoard->was(), &now.statusBoard->now()}) {
          const pack::Tone tone = layer->words.state == "hurryUpActive" ? rules.status.hurry
                                                                        : rules.status.line2;
          line(layer->words.bottom, rules.line2Y, where.missionText.height, where.missionText.width,
               {&fontOf(tone), halo(tone)}, alpha * layer->alpha, squash);
        }
  };
  const auto lowerOver = [&](const Told& who, const Look& look) {
        const float x = lower.x + lower.w * 0.5F;
        const float y = r.y + r.h * rules.line2Y;
        if (who.item->replacesWide) {
          const Style ticker{&fontOf(rules.ticker), halo(who.item->tube), true, true};
          sayFitted(renderer, layOut(*ticker.font, ball), x, y, r.h * letters.thirdSub,
                    widthIn(lower), letters.thirdSubNarrowest, ticker, look.alpha, look.squash);
          return;
        }
        const Phrase& sub = who.words->sub;
        if (sub.whole.count == 0) {
          return;
        }
        const Third sizes = thirdOf(*who.words);
        const Style style{&fontOf(rules.subtitle), face::kSubColour};
        const float size = sizes.sub * look.scale;
        if (!sizes.two) {
          sayFitted(renderer, sub.whole, x, y, size, widthIn(lower), letters.thirdSubNarrowest,
                    style, look.alpha, look.squash);
          return;
        }
        // Both of the two as large as the longer one allows.
        const float longer =
            std::max(sub.upper.natural, sub.lower.natural) / style.font->lineHeight;
        const float each =
            std::min(size, widthIn(lower) / std::max(0.001F, longer * letters.thirdSubNarrowest));
        const float off = each * 0.52F * look.squash;
        sayFitted(renderer, sub.upper, x, y - off, each, widthIn(lower), letters.thirdSubNarrowest,
                  style, look.alpha, look.squash);
        sayFitted(renderer, sub.lower, x, y + off, each, widthIn(lower), letters.thirdSubNarrowest,
                  style, look.alpha, look.squash);
  };

  // Every message frames the third window: one frame round all of it where
  // the panel has no ornament across it, else one each side of the ornament.
  if (item != nullptr && !divided) {
    // With no ornament, glass, frame and scene fill the data's two boxes;
    // only the words stand on the table's lines.
    window(
        renderer, now, third, where.corner, up, from,
        [&](float alpha, float squash) {
          upperUnder(alpha, squash);
          lowerUnder(alpha, squash);
        },
        [&](const Told& who, const Look& look) {
          behind(who, pack::kSceneBays, third, look, true);
          upperOver(who, look);
          lowerOver(who, look);
        });
    return;
  }
  window(renderer, now, upper, where.corner, up, from, upperUnder,
         [&](const Told& who, const Look& look) {
           behind(who, pack::kSceneBays, upper, look, true);
           upperOver(who, look);
         });
  window(renderer, now, lower, where.corner, up, from, lowerUnder,
         [&](const Told& who, const Look& look) {
           behind(who, pack::kSceneBays, lower, look, false);
           lowerOver(who, look);
         });
}

void PackSkin::drawFront(SDL_Renderer* renderer, const pack::DesignScreen& where,
                         const Readout& now) {
  const auto picture = [&](const std::string& name, const screen::Rect& r) {
    if (r.w > 0.0F) {
      const SDL_FRect to = box(r);
      renderPicture(renderer, art(name), nullptr, &to);
    }
  };
  const auto styleOf = [this](const pack::DesignText& t) {
    return Style{&fontOf(t.colour), halo(t.glow)};
  };

  // A sideways screen has a pod behind each thumb's buttons; an upright one,
  // one tray.
  const bool pods =
      where.mode == pack::ScreenMode::Landscape || where.mode == pack::ScreenMode::Strip;
  picture(pods ? "hud_deck_side" : "hud_deck", where.deck);
  if (pods) {
    picture("hud_deck_side", where.deckRight);
  }
  if (const screen::Rect& r = where.strip; r.w > 0.0F) {
    picture("hud_strip", r);
    const pack::DesignText& score = where.scoreText;
    const Style amber{&amber_, {255, 185, 30, 255}};
    // With one window for numbers, what the table says takes it over, unless
    // it has a board that says when.
    if (now.rules != nullptr) {
      drawStripBoard(renderer, where, now);
      film_ = 0.0F;  // Popups and plain tables keep their own letters.
    } else if (now.message.empty()) {
      slot(renderer, grouped(now.score), score, 1.0F, 1.0F, now.scoreScale);
    } else if (const auto [upper, lower] =
                   now.subtitle.empty()
                       ? halves(now.message)
                       : std::pair<std::string_view, std::string_view>{now.message, now.subtitle};
               lower.empty()) {
      text(renderer, upper, score.x, score.y, score.height, score.width, amber);
    } else {
      const float small = score.height * 0.65F;
      text(renderer, upper, score.x, score.y - r.h * 0.11F, small, score.width, amber);
      text(renderer, lower, score.x, score.y + r.h * 0.11F, small, score.width, amber);
    }
    if (now.rules == nullptr) {
      slot(renderer, now.status, where.ballText);
    }
  }
  if (const screen::Rect& r = where.panel; r.w > 0.0F) {
    picture("hud_panel", r);
    if (now.rules != nullptr) {
      drawPanelBoard(renderer, where, now);
      film_ = 0.0F;
    } else {
      slot(renderer, "SCORE", where.scoreLabel);
      slot(renderer, grouped(now.score), where.scoreText, 1.0F, 1.0F, now.scoreScale);
      slot(renderer, now.status, where.ballText);
      // A long message takes two lines: on one it would be too small to read.
      const auto [upper, lower] = halves(now.message);
      const pack::DesignText& mode = where.modeText;
      if (!now.subtitle.empty()) {
        // A light show's two lines, either side of the panel's ornament.
        slot(renderer, now.message, mode);
        slot(renderer, now.subtitle, where.missionText);
      } else if (lower.empty()) {
        slot(renderer, upper, mode);
      } else {
        const float apart = mode.height * 0.73F;
        text(renderer, upper, mode.x, mode.y - apart, mode.height, mode.width, styleOf(mode));
        text(renderer, lower, mode.x, mode.y + apart, mode.height, mode.width, styleOf(mode));
      }
    }
    float tw = 0.0F;
    float th = 0.0F;
    SDL_Texture* const jewels = art("hud_jewels");
    if (SDL_GetTextureSize(jewels, &tw, &th)) {
      for (std::size_t i = 0; i < pack::kJewels; ++i) {
        const screen::Rect at =
            now.rules != nullptr ? pack::jewelAt(where, *now.rules, i) : where.jewels[i];
        if (at.w <= 0.0F) {
          continue;
        }
        const pack::Jewel& jewel = now.jewels[i];
        const SDL_FRect dark{0.0F, 0.0F, th, th};
        const SDL_FRect to = box(at);
        renderPicture(renderer, jewels, &dark, &to);
        if (jewel.frame > 0 && jewel.alpha > 0.0F) {
          const SDL_FRect from{th * static_cast<float>(jewel.frame), 0.0F, th, th};
          SDL_SetTextureAlphaModFloat(jewels, std::min(1.0F, jewel.alpha));
          renderPicture(renderer, jewels, &from, &to);
          SDL_SetTextureAlphaModFloat(jewels, 1.0F);
        }
      }
    }
    if (now.keys) {
      if (SDL_Texture* const plate = art("hud_key_plate");
          plate != nullptr && where.plate.w > 0.0F) {
        const SDL_FRect to = box(where.plate);
        renderPicture(renderer, plate, nullptr, &to);
      }
      for (std::size_t i = 0; i < pack::kKeyLines; ++i) {
        slot(renderer, where.keyWords[i], where.keyText[i]);
      }
    }
  }

  float dx = 1.0F;
  float dy = 1.0F;
  SDL_GetRenderScale(renderer, &dx, &dy);
  for (std::size_t i = 0; i < pack::kControls; ++i) {
    const pack::DesignControl& c = where.controls[i];
    if (c.art.w <= 0.0F) {
      continue;
    }
    const auto id = static_cast<pack::ControlId>(i);
    const SDL_FRect to = box(c.art);
    // What sits in the bar or the backbox casts no shadow.
    bool raised = where.panel.w <= 0.0F ||
                  (id != pack::ControlId::Launch && id != pack::ControlId::Pause);
    // In the bar's socket.
    raised = raised && !(id == pack::ControlId::Pause && where.strip.w > 0.0F);
    if (const Shadow& shadow = shadows_[i]; raised) {
      const float w = to.w * shadow.grow;
      const float h = to.h * shadow.growTall;
      const SDL_FRect under{to.x + (to.w - w) * 0.5F + kShadowRight / dx,
                            to.y + (to.h - h) * 0.5F + kShadowDown / dy, w, h};
      SDL_SetTextureAlphaModFloat(shadow.texture.get(), kShadowAlpha);
      renderPictureRotated(renderer, shadow.texture.get(), nullptr, &under,
                               static_cast<double>(c.angle), nullptr, SDL_FLIP_NONE);
    }
    drawControl(renderer, i, now.held[i], to, c.angle);
  }
  // How far the plunger is drawn, along the foot of its button.
  if (const screen::Rect& r = where.control(pack::ControlId::Launch).art;
      r.w > 0.0F && now.pull > 0.0F) {
    const SDL_FRect bar{r.x + r.w * 0.15F, r.y + r.h + 2.0F, r.w * 0.7F * now.pull, 4.0F};
    SDL_SetRenderDrawBlendMode(renderer, SDL_BLENDMODE_BLEND);
    SDL_SetRenderDrawColor(renderer, 255, 214, 64, 255);
    SDL_RenderFillRect(renderer, &bar);
  }
}

}  // namespace pinball
