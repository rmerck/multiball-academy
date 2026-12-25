#include "platform/PackSkin.hpp"

#include <algorithm>
#include <cmath>
#include <span>
#include <vector>

#include "core/pack/Json.hpp"
#include "platform/EmbeddedManifest.hpp"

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
SurfacePtr shadowOf(const SDL_Surface& s, int sigma) {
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
      to[0] = to[1] = to[2] = 0;
      to[3] = static_cast<Uint8>(std::clamp(a[at(x, y)], 0.0F, 255.0F));
    }
  }
  return out;
}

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
  if (where.mode == pack::ScreenMode::Landscape) {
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
                                         Uploads& uploads) {
  const std::string shared(kShared);
  const std::string skin = shared + table + "/";
  if (!shipped(shared + "ui.json") || !shipped(skin + "hud_strip.png")) {
    return nullptr;
  }
  const auto read = [&assets](const std::string& name) {
    const std::vector<std::uint8_t> bytes = assets.loadBytes(name);
    return std::string(bytes.begin(), bytes.end());
  };
  auto design = pack::parseInterface(read(shared + "ui.json"));
  const auto metrics = pack::Json::parse(read(shared + "glyphs_metrics.json"));
  if (!design || !metrics) {
    return nullptr;
  }
  std::unique_ptr<PackSkin> out(new PackSkin());
  out->design_ = std::move(*design);

  const std::size_t before = uploads.size();
  bool whole = true;
  const auto queue = [&](TexturePtr& into, SurfacePtr s) {
    whole = whole && s != nullptr;
    uploads.add(into, std::move(s));
  };
  const auto font = [&](Font& into, const char* name, const SDL_Color* colour) {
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
    for (TexturePtr& level : into.atlas) {
      SurfacePtr smaller = s ? halveSurface(*s) : nullptr;
      queue(level, std::move(s));
      s = std::move(smaller);
    }
  };
  constexpr SDL_Color kMagenta{255, 125, 225, 255};
  constexpr SDL_Color kLime{180, 255, 65, 255};
  constexpr SDL_Color kAmber{255, 215, 70, 255};
  font(out->gold_, "score_gold", nullptr);
  font(out->cyan_, "arcade_cyan", nullptr);
  font(out->magenta_, "arcade_cyan", &kMagenta);
  font(out->lime_, "arcade_cyan", &kLime);
  font(out->amber_, "arcade_cyan", &kAmber);
  out->tinted_.reserve(tints.size());
  for (const pack::Tone tone : tints) {
    const SDL_Color colour{tone.red, tone.green, tone.blue, 255};
    out->tinted_.emplace_back(tone, Font{});
    font(out->tinted_.back().second, "arcade_cyan", &colour);
  }

  out->assets_ = &assets;
  out->skin_ = skin;
  for (const char* surround : kSurrounds) {
    whole = whole && shipped(skin + surround + ".png");
  }
  for (const char* name : {"hud_strip", "hud_deck", "hud_panel"}) {
    queue(out->art_[name], assets.loadSurface(skin + name + ".png"));
  }
  queue(out->art_["hud_jewels"], assets.loadSurface(shared + "hud_jewels.png"));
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
  SDL_RenderTextureRotated(renderer, button.picture[level].get(), nullptr, &to,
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
                     float width, const Style& style, float alpha, float squash) {
  const Font& font = *style.font;
  if (line.natural <= 0.0F || alpha <= 0.0F || squash <= 0.0F) {
    return;
  }
  const float scale = std::min(height / font.lineHeight, width / line.natural);
  float dx = 0.0F;
  float dy = 0.0F;
  SDL_GetRenderScale(renderer, &dx, &dy);
  // The smallest copy of the atlas that still has a texel for each pixel.
  const float onScreen = scale * dx;
  const std::size_t level = onScreen <= 0.25F ? 2 : onScreen <= 0.5F ? 1 : 0;
  SDL_Texture* const atlas = font.atlas[level].get();
  const float shrink = 1.0F / static_cast<float>(1 << level);

  const auto draw = [&](float ox, float oy) {
    float at = x - line.natural * scale * 0.5F + ox;
    const float top = y - font.lineHeight * scale * squash * 0.5F + oy;
    for (std::size_t i = 0; i < line.count; ++i) {
      const Glyph* g = line.glyphs[i];
      if (g == nullptr) {
        at += font.space * scale;
        continue;
      }
      const SDL_FRect from{g->from.x * shrink, g->from.y * shrink, g->from.w * shrink,
                           g->from.h * shrink};
      const SDL_FRect to{at, top + g->drop * scale * squash, g->from.w * scale,
                         g->from.h * scale * squash};
      SDL_RenderTexture(renderer, atlas, &from, &to);
      at += (g->advance + font.tracking) * scale;
    }
  };
  // A drop shadow, a neon glow around, then the letters.
  const float em = font.lineHeight * scale;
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
  SDL_RenderTexture(renderer, t, nullptr, &to);
}

const PackSkin::Font& PackSkin::fontOf(pack::Tone tone) const noexcept {
  for (const auto& [t, tinted] : tinted_) {
    if (t == tone) {
      return tinted;
    }
  }
  return cyan_;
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

const PackSkin::Callout& PackSkin::callout(const pack::BoardItem& item, bool strip,
                                           const pack::BoardRules& rules, float age) noexcept {
  // A strip's takeover changes its wide bay's line half way.
  const pack::StripWords bays = pack::stripWords(item, age);
  const bool takes = strip && item.replacesScore;
  const bool second = takes && bays.left != pack::stripWords(item, 0.0F).left;
  if (callout_.serial != item.serial || callout_.strip != strip || callout_.second != second) {
    const auto first = [](const pack::BoardWords& a, const pack::BoardWords& b) {
      return std::string_view(a[0] != '\0' ? a.data() : b.data());
    };
    const bool ticker = strip && !item.replacesScore;
    const std::string_view title = takes   ? bays.left
                                   : strip ? first(item.stripTitle, item.title)
                                           : std::string_view(item.title.data());
    // A takeover's narrow bay has the badge alone; the strip's ticker keeps
    // its second line.
    const std::string_view sub = !strip   ? std::string_view(item.subtitle.data())
                                 : ticker ? first(item.stripSubtitle, item.subtitle)
                                          : bays.right;
    const pack::Tone one = ticker ? rules.ticker : rules.title;
    const pack::Tone two = ticker ? rules.ticker : rules.subtitle;
    callout_ = {item.serial, strip, second, phrase(fontOf(one), title), phrase(fontOf(two), sub)};
  }
  return callout_;
}

void PackSkin::say(SDL_Renderer* renderer, const Phrase& words, const screen::Rect& window,
                   float height, const Style& style, float alpha, float squash) {
  const float lineHeight = style.font->lineHeight;
  const float width = window.w * 0.94F;
  const auto tall = [&](const Line& line, float most) {
    return line.natural > 0.0F ? std::min(most, width * lineHeight / line.natural) : 0.0F;
  };
  const float x = window.x + window.w * 0.5F;
  const float y = window.y + window.h * 0.5F;
  const float one = tall(words.whole, height);
  const float each = std::min(height, window.h * 0.46F);
  const float two = std::min(tall(words.upper, each), tall(words.lower, each));
  if (one >= 0.7F * height || two <= one) {
    write(renderer, words.whole, x, y, one, width, style, alpha, squash);
    return;
  }
  write(renderer, words.upper, x, y - two * 0.52F * squash, two, width, style, alpha, squash);
  write(renderer, words.lower, x, y + two * 0.52F * squash, two, width, style, alpha, squash);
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

// A lit window: dark glass with faint scanlines, and a rim in the callout's
// colour. Nothing bright is put behind the letters.
void glass(SDL_Renderer* renderer, const screen::Rect& r, const pack::BoardRules& rules,
           pack::Tone rim, float alpha, float glow) noexcept {
  const auto level = [alpha](float a) {
    return static_cast<Uint8>(std::clamp(a * alpha, 0.0F, 255.0F));
  };
  SDL_SetRenderDrawBlendMode(renderer, SDL_BLENDMODE_BLEND);
  SDL_SetRenderDrawColor(renderer, rules.glass.red, rules.glass.green, rules.glass.blue,
                         level(static_cast<float>(rules.glassAlpha)));
  const SDL_FRect pane = box(r);
  SDL_RenderFillRect(renderer, &pane);
  std::array<SDL_FRect, 64> lines{};
  const float gap = std::max(3.0F, r.h / static_cast<float>(lines.size()));
  int count = 0;
  for (float y = r.y + 1.0F; y < r.y + r.h && count < static_cast<int>(lines.size()); y += gap) {
    lines[static_cast<std::size_t>(count++)] = {r.x, y, r.w, 1.0F};
  }
  SDL_SetRenderDrawColor(renderer, 0, 0, 0, level(60.0F));
  SDL_RenderFillRects(renderer, lines.data(), count);
  for (int i = 0; i < 3; ++i) {
    const auto in = static_cast<float>(i);
    const SDL_FRect edge{r.x + in, r.y + in, r.w - 2.0F * in, r.h - 2.0F * in};
    SDL_SetRenderDrawColor(renderer, rim.red, rim.green, rim.blue,
                           level(glow * (255.0F - 80.0F * in)));
    SDL_RenderRect(renderer, &edge);
  }
}

// One window: what is there as ever, or a callout coming over it or going.
template <class Under, class Over>
void window(SDL_Renderer* renderer, const PackSkin::Readout& now, const screen::Rect& r,
            bool covered, const Under& under, const Over& over) {
  if (!covered) {
    under(1.0F, 1.0F);
    return;
  }
  const pack::BoardItem& item = *now.board.item;
  const Look look = lookOf(now.board, r, true);
  if (look.underAlpha > 0.0F && look.underClip.w >= 1.0F) {
    clipTo(renderer, look.underClip);
    under(look.underAlpha, look.underSquash);
  }
  if (look.clip.w >= 1.0F && look.clip.h >= 1.0F) {
    clipTo(renderer, look.clip);
    const float rim = item.mode == pack::BoardMode::Takeover
                          ? 0.55F + 0.45F * pulse(item, now.board.age, now.reduceMotion)
                          : 0.8F;
    glass(renderer, r, *now.rules, item.tube, look.alpha, rim);
    over(look);
  }
  SDL_SetRenderClipRect(renderer, nullptr);
}

// The design's burst sprite, faint enough to leave the letters clear.
void burst(SDL_Renderer* renderer, const PackSkin::Readout& now, const screen::Rect& r,
           float alpha) noexcept {
  if (now.boardFx == nullptr) {
    return;
  }
  const float most = std::max(r.w, r.h);
  const float side =
      now.reduceMotion ? most : most * (0.6F + 0.4F * std::min(1.0F, now.board.age / 0.5F));
  const SDL_FRect to{r.x + (r.w - side) * 0.5F, r.y + (r.h - side) * 0.5F, side, side};
  SDL_SetTextureBlendMode(now.boardFx, SDL_BLENDMODE_ADD);
  SDL_SetTextureColorMod(now.boardFx, 255, 255, 255);
  SDL_SetTextureAlphaModFloat(now.boardFx, std::clamp(0.3F * alpha, 0.0F, 1.0F));
  SDL_RenderTexture(renderer, now.boardFx, &now.boardFxFrom, &to);
  SDL_SetTextureAlphaModFloat(now.boardFx, 1.0F);
  SDL_SetTextureBlendMode(now.boardFx, SDL_BLENDMODE_BLEND);
}

SDL_Color halo(pack::Tone tone) noexcept { return {tone.red, tone.green, tone.blue, 255}; }

// The dark glass behind the status readout.
void backdrop(SDL_Renderer* renderer, const screen::Rect& r, const pack::Tone& tone,
              std::uint8_t most, float alpha) noexcept {
  if (alpha <= 0.0F) {
    return;
  }
  const SDL_FRect area{r.x, r.y, r.w, r.h};
  SDL_SetRenderDrawBlendMode(renderer, SDL_BLENDMODE_BLEND);
  SDL_SetRenderDrawColor(renderer, tone.red, tone.green, tone.blue,
                         static_cast<Uint8>(static_cast<float>(most) * alpha));
  SDL_RenderFillRect(renderer, &area);
}

// How much of the window the status readout has: all of it once it is in,
// less while it comes or goes.
float statusShare(const PackSkin::Readout& now) noexcept {
  return now.statusBoard == nullptr
             ? 0.0F
             : std::min(1.0F, now.statusBoard->now().alpha + now.statusBoard->was().alpha);
}

}  // namespace

// The upright bar. A callout that replaces the score takes both windows: its
// title in the wide one, its badge in the narrow one. Any other takes the
// narrow window and leaves the score.
void PackSkin::drawStripBoard(SDL_Renderer* renderer, const pack::DesignScreen& where,
                              const Readout& now) {
  const Style gold{&gold_, {255, 200, 50, 255}};
  const Style magenta{&magenta_, {255, 30, 175, 255}};
  const screen::Rect& r = where.strip;
  const float y = r.y + r.h * 0.585F;
  const pack::BoardItem* const item = now.board.item;
  const bool both = item != nullptr && item->replacesScore;
  const bool takeover = item != nullptr && item->mode == pack::BoardMode::Takeover;
  const float shown =
      item != nullptr ? std::clamp(presence(now.board), 0.0F, 1.0F) : 0.0F;
  const Callout* const words = item != nullptr ? &callout(*item, true, *now.rules, now.board.age) : nullptr;

  window(
      renderer, now, where.score, both,
      [&](float alpha, float squash) {
        text(renderer, grouped(now.score), r.x + r.w * 0.328F, y, r.h * 0.42F * now.scoreScale,
             r.w * 0.46F, gold, alpha, squash);
      },
      [&](const Look& look) {
        if (takeover) {
          burst(renderer, now, where.score, shown);
        }
        say(renderer, words->title, where.score,
            where.score.h * (takeover ? 0.95F : 0.75F) * look.scale,
            {&fontOf(now.rules->title), halo(item->tube)},
            look.alpha, look.squash);
      });

  window(
      renderer, now, where.status,
      // A takeover without a badge leaves the narrow bay as it was.
      item != nullptr && (!both || words->sub.whole.count > 0),
      [&](float alpha, float squash) {
        // A plain message (a hint, a rule's word) takes this window.
        if (now.message.empty()) {
          const float share = statusShare(now);
          text(renderer, now.status, r.x + r.w * 0.733F, y, r.h * 0.25F, r.w * 0.21F, magenta,
               alpha * (1.0F - share), squash);
          if (share <= 0.0F) {
            return;
          }
          const pack::StatusStyle& style = now.rules->status;
          backdrop(renderer, where.status, style.glass, style.stripAlpha, alpha * share);
          for (const pack::StatusBoard::Layer* layer :
               {&now.statusBoard->was(), &now.statusBoard->now()}) {
            const pack::Tone tone = layer->words.state == "hurryUpActive" ? style.hurry
                                    : layer->words.state == "idleTableTelemetry" ? style.idle
                                                                                 : style.strip;
            text(renderer, layer->words.strip, r.x + r.w * 0.733F, y, r.h * 0.25F, r.w * 0.21F,
                 {&fontOf(tone), halo(tone)}, alpha * layer->alpha, squash);
          }
          return;
        }
        say(renderer, phrase(magenta_, now.message), where.status, r.h * 0.25F, magenta, alpha,
            squash);
      },
      [&](const Look& look) {
        if (both) {
          say(renderer, words->sub, where.status, where.status.h * 0.62F * look.scale,
              {&fontOf(now.rules->subtitle), halo(item->tube)}, look.alpha, look.squash);
          return;
        }
        // The ticker: both lines, the score untouched.
        const Style style{&fontOf(now.rules->ticker), halo(item->tube)};
        screen::Rect half = where.status;
        half.h *= words->sub.whole.count > 0 ? 0.5F : 1.0F;
        say(renderer, words->title, half, half.h * 0.85F, style, look.alpha, look.squash);
        if (words->sub.whole.count > 0) {
          half.y += half.h;
          say(renderer, words->sub, half, half.h * 0.85F, style, look.alpha, look.squash);
        }
      });
}

// The tall panel. A takeover has all three windows: title, payoff, then the
// rolling score over a ticker. Anything less keeps the score and the ball,
// and takes the two bays of the third window.
void PackSkin::drawPanelBoard(SDL_Renderer* renderer, const pack::DesignScreen& where,
                              const Readout& now) {
  const pack::BoardRules& rules = *now.rules;
  const Style gold{&gold_, {255, 200, 50, 255}};
  const Style cyan{&cyan_, {0, 240, 255, 255}};
  const Style magenta{&magenta_, {255, 30, 175, 255}};
  const Style lime{&lime_, {180, 255, 25, 255}};
  const screen::Rect& r = where.panel;
  const float x = r.x + r.w * 0.5F;
  const auto line = [&](std::string_view words, float at, float size, float width,
                        const Style& style, float alpha, float squash) {
    text(renderer, words, x, r.y + r.h * at, std::max(10.0F, r.h * size), r.w * width, style, alpha,
         squash);
  };
  const pack::BoardItem* const item = now.board.item;
  const bool all = item != nullptr && item->replacesWide;
  const float shown = item != nullptr ? std::clamp(presence(now.board), 0.0F, 1.0F) : 0.0F;
  const Callout* const words = item != nullptr ? &callout(*item, false, rules, now.board.age) : nullptr;
  // The bays of the third window, on the table's own lines.
  const pack::PanelBays bays = pack::panelBays(where, rules);
  const screen::Rect& upper = bays.upper;
  const screen::Rect& lower = bays.lower;
  const std::string_view ball = item != nullptr && item->ballText[0] != '\0'
                                    ? std::string_view(item->ballText.data())
                                    : std::string_view(now.status);

  window(
      renderer, now, where.score, all,
      [&](float alpha, float squash) {
        line("SCORE", 0.195F, 0.022F, 0.44F, cyan, alpha, squash);
        line(grouped(now.score), 0.254F, 0.056F * now.scoreScale, 0.48F, gold, alpha, squash);
      },
      [&](const Look& look) {
        burst(renderer, now, where.score, shown);
        say(renderer, words->title, where.score, r.h * 0.069F * look.scale,
            {&fontOf(rules.title), halo(item->tube)}, look.alpha, look.squash);
      });

  window(
      renderer, now, where.status, all,
      [&](float alpha, float squash) {
        line(ball, 0.418F, 0.032F, 0.46F, magenta, alpha, squash);
      },
      [&](const Look& look) {
        say(renderer, words->sub, where.status, r.h * 0.046F * look.scale,
            {&fontOf(rules.subtitle), halo(item->tube)}, look.alpha, look.squash);
      });

  const auto [first, second] = halves(now.message);
  window(
      renderer, now, upper, item != nullptr,
      [&](float alpha, float squash) {
        // With nothing to say, the table's status.
        if (now.message.empty()) {
          if (const float share = statusShare(now); share > 0.0F) {
            backdrop(renderer, upper, rules.status.glass, rules.status.wideAlpha, alpha * share);
            for (const pack::StatusBoard::Layer* layer :
                 {&now.statusBoard->was(), &now.statusBoard->now()}) {
              line(layer->words.top, rules.line1Y, 0.028F, 0.48F,
                   {&fontOf(rules.status.line1), halo(rules.status.line1)}, alpha * layer->alpha,
                   squash);
            }
          }
        } else if (second.empty()) {
          line(first, rules.line1Y, 0.028F, 0.48F, lime, alpha, squash);
        } else {
          line(first, rules.line1Y - 0.019F, 0.026F, 0.48F, lime, alpha, squash);
          line(second, rules.line1Y + 0.019F, 0.026F, 0.48F, lime, alpha, squash);
        }
      },
      [&](const Look& look) {
        if (all) {
          line(grouped(now.score), rules.line1Y, 0.044F * now.scoreScale, 0.48F, gold, look.alpha,
               look.squash);
          return;
        }
        say(renderer, words->title, upper, r.h * 0.032F * look.scale,
            {&fontOf(rules.title), halo(item->tube)}, look.alpha, look.squash);
      });

  const bool below = item != nullptr && (all || words->sub.whole.count > 0);
  window(
      renderer, now, lower, below,
      [&](float alpha, float squash) {
        const float share = statusShare(now);
        line("BEST", rules.line2Y - 0.035F, 0.020F, 0.44F, cyan, alpha * (1.0F - share), squash);
        line(grouped(now.best), rules.line2Y, 0.023F, 0.48F, gold, alpha * (1.0F - share), squash);
        if (share <= 0.0F) {
          return;
        }
        backdrop(renderer, lower, rules.status.glass, rules.status.wideAlpha, alpha * share);
        for (const pack::StatusBoard::Layer* layer :
             {&now.statusBoard->was(), &now.statusBoard->now()}) {
          const pack::Tone tone = layer->words.state == "hurryUpActive" ? rules.status.hurry
                                                                        : rules.status.line2;
          // 11.5 points to the first line's 13.
          line(layer->words.bottom, rules.line2Y, 0.028F * 11.5F / 13.0F, 0.48F,
               {&fontOf(tone), halo(tone)}, alpha * layer->alpha, squash);
        }
      },
      [&](const Look& look) {
        if (all) {
          const Style ticker{&fontOf(rules.ticker), halo(item->tube)};
          say(renderer, phrase(*ticker.font, ball), lower, r.h * 0.032F, ticker, look.alpha,
              look.squash);
          return;
        }
        say(renderer, words->sub, lower, r.h * 0.030F * look.scale,
            {&fontOf(rules.subtitle), halo(item->tube)}, look.alpha, look.squash);
      });
}

void PackSkin::drawFront(SDL_Renderer* renderer, const pack::DesignScreen& where,
                         const Readout& now) {
  const Style gold{&gold_, {255, 200, 50, 255}};
  const Style cyan{&cyan_, {0, 240, 255, 255}};
  const Style magenta{&magenta_, {255, 30, 175, 255}};
  const Style lime{&lime_, {180, 255, 25, 255}};
  const Style amber{&amber_, {255, 185, 30, 255}};
  const auto picture = [&](const std::string& name, const screen::Rect& r) {
    if (r.w > 0.0F) {
      const SDL_FRect to = box(r);
      SDL_RenderTexture(renderer, art(name), nullptr, &to);
    }
  };

  picture("hud_deck", where.deck);
  if (const screen::Rect& r = where.strip; r.w > 0.0F) {
    picture("hud_strip", r);
    const float y = r.y + r.h * 0.585F;
    // With one window for numbers, what the table says takes it over, unless
    // it has a board that says when.
    if (now.rules != nullptr) {
      drawStripBoard(renderer, where, now);
    } else if (now.message.empty()) {
      text(renderer, grouped(now.score), r.x + r.w * 0.328F, y, r.h * 0.42F * now.scoreScale,
           r.w * 0.46F, gold);
    } else if (const auto [upper, lower] =
                   now.subtitle.empty()
                       ? halves(now.message)
                       : std::pair<std::string_view, std::string_view>{now.message, now.subtitle};
               lower.empty()) {
      text(renderer, upper, r.x + r.w * 0.328F, y, r.h * 0.34F, r.w * 0.47F, amber);
    } else {
      text(renderer, upper, r.x + r.w * 0.328F, y - r.h * 0.11F, r.h * 0.22F, r.w * 0.47F, amber);
      text(renderer, lower, r.x + r.w * 0.328F, y + r.h * 0.11F, r.h * 0.22F, r.w * 0.47F, amber);
    }
    if (now.rules == nullptr) {
      text(renderer, now.status, r.x + r.w * 0.733F, y, r.h * 0.25F, r.w * 0.21F, magenta);
    }
  }
  if (const screen::Rect& r = where.panel; r.w > 0.0F) {
    picture("hud_panel", r);
    const float x = r.x + r.w * 0.5F;
    const auto line = [&](std::string_view words, float at, float size, float width,
                          const Style& style) {
      text(renderer, words, x, r.y + r.h * at, std::max(10.0F, r.h * size), r.w * width, style);
    };
    if (now.rules != nullptr) {
      drawPanelBoard(renderer, where, now);
    } else {
      line("SCORE", 0.195F, 0.022F, 0.44F, cyan);
      line(grouped(now.score), 0.254F, 0.056F * now.scoreScale, 0.48F, gold);
      line(now.status, 0.418F, 0.032F, 0.46F, magenta);
      // A long message takes two lines: on one it would be too small to read.
      const auto [upper, lower] = halves(now.message);
      if (!now.subtitle.empty()) {
        // A light show's two lines, either side of the panel's ornament.
        line(now.message, 0.564F, 0.026F, 0.46F, lime);
        line(now.subtitle, 0.678F, 0.022F, 0.46F, amber);
      } else if (lower.empty()) {
        line(upper, 0.562F, 0.028F, 0.48F, lime);
      } else {
        line(upper, 0.545F, 0.026F, 0.48F, lime);
        line(lower, 0.583F, 0.026F, 0.48F, lime);
      }
      // The second line takes the best score's place while it is there.
      if (now.subtitle.empty()) {
        line("BEST", 0.645F, 0.020F, 0.44F, cyan);
        line(grouped(now.best), 0.680F, 0.023F, 0.48F, gold);
      }
    }
    float tw = 0.0F;
    float th = 0.0F;
    SDL_Texture* const jewels = art("hud_jewels");
    if (SDL_GetTextureSize(jewels, &tw, &th)) {
      for (std::size_t i = 0; i < pack::kJewels; ++i) {
        const std::size_t colour = 1 + (i + static_cast<std::size_t>(now.jewelShift)) % 5;
        const SDL_FRect from{now.jewels[i] ? th * static_cast<float>(colour) : 0.0F, 0.0F, th, th};
        const SDL_FRect to =
            box(now.rules != nullptr ? pack::jewelAt(where, *now.rules, i) : where.jewels[i]);
        SDL_RenderTexture(renderer, jewels, &from, &to);
      }
    }
    if (now.keys) {
      float at = 0.832F;
      for (const char* words : {"[Z] / [/]  FLIP", "[SPACE]  LAUNCH", "[X] / [.]  NUDGE", "[ESC]  PAUSE"}) {
        line(words, at, 0.021F, 0.56F, cyan);
        at += 0.032F;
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
    SDL_FRect to = box(c.art);
    // What sits in the bar or the backbox casts no shadow.
    bool raised = where.panel.w <= 0.0F ||
                  (id != pack::ControlId::Launch && id != pack::ControlId::Pause);
    if (const screen::Rect& r = where.strip; id == pack::ControlId::Pause && r.w > 0.0F) {
      // In the bar's socket, as large as the design's previews draw it; what
      // a finger can hit is larger.
      const float side = r.h * 0.64F;
      to = {r.x + r.w * 0.905F - side * 0.5F, r.y + r.h * 0.585F - side * 0.5F, side, side};
      raised = false;
    }
    if (const Shadow& shadow = shadows_[i]; raised) {
      const float w = to.w * shadow.grow;
      const float h = to.h * shadow.growTall;
      const SDL_FRect under{to.x + (to.w - w) * 0.5F + kShadowRight / dx,
                            to.y + (to.h - h) * 0.5F + kShadowDown / dy, w, h};
      SDL_SetTextureAlphaModFloat(shadow.texture.get(), kShadowAlpha);
      SDL_RenderTextureRotated(renderer, shadow.texture.get(), nullptr, &under,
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
