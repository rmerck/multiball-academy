#include "platform/Menus.hpp"

#include "core/pack/Balance.hpp"
#include "platform/MenuEase.hpp"
#include "platform/MenuFit.hpp"
#include "platform/Tinted.hpp"

#include <algorithm>
#include <cmath>
#include <numbers>
#include <utility>

#include "core/PngHeader.hpp"
#include "core/Version.hpp"
#include "core/pack/Interface.hpp"
#include "core/pack/Json.hpp"
#include "core/pack/TouchGuide.hpp"
#include "core/pack/Wav.hpp"
#include "platform/About.hpp"
#include "platform/PackSkin.hpp"
#include "platform/Reduced.hpp"

namespace pinball {

namespace {

constexpr std::string_view kShared = "tables/menu/";
constexpr std::string_view kInterface = "tables/interface/";
constexpr std::string_view kClassic = "flight_academy";
constexpr std::string_view kDialog = "dialog_confirm";
constexpr std::string_view kSavedNotice = "dialog_error";
constexpr float kTau = 2.0F * std::numbers::pi_v<float>;

// Durations from ui.json: menuTransitions and motion.
constexpr double kPush = 0.26;
constexpr double kPop = 0.24;
constexpr double kDialogOpen = 0.20;
constexpr double kPauseOpen = 0.20;
constexpr double kEndgame = 0.30;  // playfield_to_endgame
constexpr float kEndgameOver = 1.15F;
constexpr float kEndgameRise = 24.0F;
constexpr double kPageTurn = 0.16;
constexpr float kPageSlide = 24.0F;
constexpr double kHandover = 0.22;  // initials_to_game_over
constexpr double kGuideDismiss = 0.22;
constexpr double kGuideDismissCalm = 0.14;
constexpr double kPressSeconds = 0.14;
// motion.control_feedback: button_press.ringFx, disabled_tap, focus_hover.
constexpr double kRingSeconds = 0.22;
constexpr double kShakeSeconds = 0.14;
constexpr double kGlide = 0.14;
// motion.screen_transitions: dialog_close, tab_switch, pause_exit.
constexpr double kDialogClose = 0.14;
constexpr double kDialogCloseCalm = 0.10;
constexpr double kTabSwitch = 0.18;
constexpr double kTabSwitchCalm = 0.10;
constexpr double kPauseClose = 0.16;
constexpr double kPauseCloseCalm = 0.10;
constexpr float kDialogShrink = 0.06F;
constexpr float kPauseShrink = 0.05F;
constexpr float kTabSlide = 18.0F;
constexpr float kHeroPunch = 0.15F;  // table_launch.card_punch_bloom
constexpr float kPunchOver = 1.3F;   // and its easingOvershoot.
constexpr float kBulbsReach = 0.25F;  // Of the way to the next card's place.
// motion.control_feedback.danger_armed_pulse.glowColorRgb
constexpr std::array<std::uint8_t, 3> kDanger{255, 140, 32};
// motion.control_feedback.focus_hover.
constexpr std::array<std::uint8_t, 3> kCornerTint{255, 245, 175};
constexpr float kCornerBoost = 1.35F;
constexpr float kCornerShare = 0.46F;  // Of the control's height,
constexpr float kCornerLeast = 22.0F;  // within these.
constexpr float kCornerMost = 32.0F;
constexpr float kCornerOut = 6.0F;
constexpr float kPlateOut = 4.0F;
constexpr float kPlateBorder = 2.5F;
constexpr float kPlateRadius = 16.0F;
constexpr std::array<float, 3> kPlate{255.0F / 255.0F, 224.0F / 255.0F, 96.0F / 255.0F};
constexpr std::array<std::uint8_t, 3> kPlateHalo{80, 238, 255};
constexpr float kRowNeighbour = 36.0F;  // desktopFocusMarker.horizontalRowPlacement.
constexpr double kGameOverGuard = 0.90;
constexpr double kGameOverGuardCalm = 0.30;
// moments.initialsInputGuardSec, and motion.celebrations.new_high_score.
constexpr double kInitialsGuard = 0.90;
constexpr double kInitialsGuardCalm = 0.30;
constexpr double kDrumsFrom = 0.42;
constexpr double kDrumStagger = 0.06;
constexpr double kDrumSeconds = 0.26;
constexpr double kOkFrom = 0.62;
constexpr float kDrumRise = 26.0F;
constexpr double kCountFrom = 0.22;
constexpr double kCountUntil = 1.65;
constexpr double kPunchSeconds = 0.26;
constexpr float kPunch = 0.16F;
// How much of the design's night blue lies over a card at the side.
constexpr float kNightBlue = 0.08F;
constexpr double kTickFrom = 0.30;
constexpr double kTickUntil = 1.58;
constexpr double kTickEvery = 0.085;
constexpr float kTickGain = 0.30F;
// audioMixPolicy.pauseDuckDb, as a gain.
constexpr float kPauseDuck = 0.398F;
constexpr float kMusicCrossfade = 0.45F;
constexpr float kVoiceFade = 0.035F;

bool pausing(std::string_view name) { return name.starts_with("pause_"); }

// The main page, under each of its names (ui.json: table_select is unifiedWith
// title).
bool mainPage(std::string_view name) {
  return name.starts_with("title") || name.starts_with("table_select");
}
// carouselGesture: what commits a swipe, and how long the cards settle.
constexpr float kSwipeSlop = 8.0F;
constexpr float kSwipeShare = 0.22F;  // Of the card's width.
constexpr float kFlick = 420.0F;      // Points a second.
constexpr double kSettle = 0.28;
// menuTransitions.app_launch_to_title and motion.title_intro: ready for taps,
// the last of the buttons in place, and the whole with reduced motion.
constexpr double kIntroReady = 0.36;
constexpr double kIntroWhole = 0.70;
constexpr double kIntroCalm = 0.20;
// carouselGesture: the axis lock, the ends of a list of two, and the spring.
constexpr float kAxisRatio = 1.25F;
constexpr int kTrophyFrame = 7;  // rank_medals.png
// ui.json: one table's halo is stronger; how long a load error stays.
constexpr float kSoloHalo = 0.1F;
constexpr double kErrorSeconds = 4.5;
// motion.screen_transitions.toast_slide.
constexpr double kToastIn = 0.22;
constexpr double kToastHold = 2.8;
constexpr double kToastOut = 0.18;
constexpr double kToastCalm = 0.14;  // In and out, faded only.
constexpr float kToastRise = 22.0F;
// The letters' glow: a blur of a tenth of the letter's height, at 75 of 255.
constexpr int kGlowStep = 4;  // Atlas texels to one of the glow's.
constexpr float kGlowAlpha = 75.0F / 255.0F;
constexpr float kRubber = 0.32F;
constexpr float kOverscroll = 56.0F;
constexpr float kSpringStiffness = 340.0F;
constexpr double kCrossfade = 0.18;
constexpr float kParallax = 0.18F;
// Where the launch picture has the crest, as a part of its height (ui.json
// iosLaunchScreen's pictures).
constexpr float kLaunchCrest = 0.44F;

float easeOutCubic(float t) { return ease::outCubic(t); }
float easeInCubic(float t) { return ease::inCubic(t); }

std::string grouped(std::uint64_t value) {
  std::string digits = std::to_string(value);
  for (int at = static_cast<int>(digits.size()) - 3; at > 0; at -= 3) {
    digits.insert(static_cast<std::size_t>(at), 1, ',');
  }
  return digits;
}

// The number an id ends in, as in "score_row_3".
int ordinal(const std::string& id) { return id.empty() ? 0 : id.back() - '0'; }

bool inside(const screen::Rect& r, float x, float y) {
  return r.w > 0.0F && x >= r.x && x < r.x + r.w && y >= r.y && y < r.y + r.h;
}

SDL_FRect shrunk(const SDL_FRect& r, float by) {
  return {r.x + r.w * (1.0F - by) * 0.5F, r.y + r.h * (1.0F - by) * 0.5F, r.w * by, r.h * by};
}

// Fills `to` with the picture, cutting off what does not fit.
void cover(SDL_Renderer* renderer, SDL_Texture* art, const SDL_FRect& to, float alpha,
           float bright) {
  float w = 0.0F;
  float h = 0.0F;
  if (art == nullptr || !SDL_GetTextureSize(art, &w, &h) || w <= 0.0F || h <= 0.0F) {
    return;
  }
  const float s = std::max(to.w / w, to.h / h);
  const SDL_FRect from{(w - to.w / s) * 0.5F, (h - to.h / s) * 0.5F, to.w / s, to.h / s};
  const auto shade = static_cast<Uint8>(std::clamp(bright, 0.0F, 1.0F) * 255.0F);
  SDL_SetTextureColorMod(art, shade, shade, shade);
  SDL_SetTextureAlphaModFloat(art, std::clamp(alpha, 0.0F, 1.0F));
  renderPicture(renderer, art, &from, &to);
  SDL_SetTextureColorMod(art, 255, 255, 255);
  SDL_SetTextureAlphaModFloat(art, 1.0F);
}

void veil(SDL_Renderer* renderer, Uint8 red, Uint8 green, Uint8 blue, float alpha) {
  SDL_SetRenderDrawBlendMode(renderer, SDL_BLENDMODE_BLEND);
  SDL_SetRenderDrawColor(renderer, red, green, blue,
                         static_cast<Uint8>(std::clamp(alpha, 0.0F, 255.0F)));
  SDL_RenderFillRect(renderer, nullptr);
}

// Keeps the chrome of the lettering as grey, so that a colour can be laid
// over it as it is drawn.
// Splits a glyph atlas as the design's tint does it (tint_rgba): in place, the
// grey that the text's colour multiplies; returned, what is added over it.
SurfacePtr splitTint(SDL_Surface& s) {
  SurfacePtr added(SDL_CreateSurface(s.w, s.h, SDL_PIXELFORMAT_RGBA32));
  if (!added) {
    return added;
  }
  for (int y = 0; y < s.h; ++y) {
    auto* p = static_cast<Uint8*>(s.pixels) + static_cast<std::ptrdiff_t>(y) * s.pitch;
    auto* q = static_cast<Uint8*>(added->pixels) + static_cast<std::ptrdiff_t>(y) * added->pitch;
    for (int x = 0; x < s.w; ++x, p += 4, q += 4) {
      const float light = 0.299F * static_cast<float>(p[0]) +
                          0.587F * static_cast<float>(p[1]) +
                          0.114F * static_cast<float>(p[2]);
      const float white = 0.65F * std::clamp((light - 185.0F) / 70.0F, 0.0F, 1.0F);
      for (int c = 0; c < 3; ++c) {
        q[c] = static_cast<Uint8>(static_cast<float>(p[c]) * white);
      }
      q[3] = p[3];
      p[0] = p[1] = p[2] =
          static_cast<Uint8>(std::min(255.0F, light * (1.0F - white) * 255.0F / 220.0F));
    }
  }
  return added;
}

pack::Json parseAsset(const AssetLoader& assets, const std::string& name, bool& ok) {
  const std::vector<std::uint8_t> bytes = assets.loadBytes(name);
  auto parsed = pack::Json::parse(
      std::string_view(reinterpret_cast<const char*>(bytes.data()), bytes.size()));
  ok = parsed.has_value();
  return ok ? std::move(*parsed) : pack::Json{};
}

std::optional<pack::MenuDevice> readDevice(const AssetLoader& assets, std::string_view name) {
  const std::vector<std::uint8_t> bytes =
      assets.loadBytes(std::string(kShared) + std::string(name) + ".json");
  return pack::parseMenuDevice(
      std::string_view(reinterpret_cast<const char*>(bytes.data()), bytes.size()));
}

// The outline of a rounded rectangle, `line` wide, inside r.
void drawFrame(SDL_Renderer* renderer, const SDL_FRect& r, float line, float radius,
               const SDL_FColor& colour) {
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
      const float a = std::numbers::pi_v<float> * 0.5F *
                      (static_cast<float>(corner - 1) +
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

}  // namespace

std::unique_ptr<Menus> Menus::create(const AssetLoader& assets, screen::Idiom idiom,
                                     const screen::Surface& surface) {
  std::unique_ptr<Menus> out(new Menus());
  out->idiom_ = idiom;
  out->assets_ = &assets;
  out->surface_ = surface;
  out->reference_ = pack::menuReference(surface, idiom);
  out->fit_ = pack::menuFit(surface, out->reference_);
  auto device = readDevice(assets, out->reference_.name);
  bool ok = false;
  const pack::Json shared = parseAsset(assets, std::string(kShared) + "menu.json", ok);
  if (!device || !ok) {
    return nullptr;
  }
  out->device_ = std::move(*device);
  for (const pack::Json& t : shared["tables"].items()) {
    Info info{std::string(t["id"].string()), std::string(t["title"].string()),
              std::string(t["tagline"].string()), std::string(t["art"].string()), {}};
    for (const pack::Json& rank : t["ranks"].items()) {
      info.ranks.emplace_back(rank.string());
    }
    for (std::size_t i = 0; i < 3 && i < t["wash"].items().size(); ++i) {
      info.wash[i] = static_cast<std::uint8_t>(t["wash"].items()[i].number());
    }
    for (std::size_t n = 0; n < 2 && n < t["bulbs"].items().size(); ++n) {
      const pack::Json& colour = t["bulbs"].items()[n];
      for (std::size_t i = 0; i < 3 && i < colour.items().size(); ++i) {
        info.bulbs[n][i] = static_cast<std::uint8_t>(colour.items()[i].number());
      }
    }
    for (std::size_t n = 0; n < info.theme.size() && n < t["theme"].items().size(); ++n) {
      const pack::Json& colour = t["theme"].items()[n];
      for (std::size_t i = 0; i < 3 && i < colour.items().size(); ++i) {
        info.theme[n][i] = static_cast<std::uint8_t>(colour.items()[i].number());
      }
    }
    out->catalog_.push_back(std::move(info));
  }
  for (const auto& [id, pages] : shared["howTo"].members()) {
    for (const pack::Json& p : pages.items()) {
      if (p.items().size() >= 3) {
        out->howTo_[id].push_back({std::string(p.items()[0].string()),
                                   std::string(p.items()[1].string()),
                                   std::string(p.items()[2].string())});
      }
    }
  }
  for (const auto& [name, v] : shared["slices"].members()) {
    for (std::size_t i = 0; i < 4 && i < v.items().size(); ++i) {
      out->slices_[name][i] = static_cast<float>(v.items()[i].number());
    }
  }
  for (const auto& [name, s] : shared["sounds"].members()) {
    Sfx& into = out->sounds_[name];
    into.gain = static_cast<float>(s["gain"].number(1.0));
    into.pan = static_cast<float>(s["pan"].number());
    into.jitter = static_cast<float>(s["pitchJitter"].number());
    into.priority = static_cast<int>(s["priority"].number(3.0));
    into.minInterval = s["minIntervalSec"].number(0.045);
    const pack::Json& duck = s["duck"];
    into.duck = {static_cast<float>(duck["db"].number()),
                 static_cast<float>(duck["attack"].number()),
                 static_cast<float>(duck["release"].number())};
    if (s["loop"].items().size() >= 2) {
      into.loopStart = static_cast<std::size_t>(s["loop"].items()[0].number());
      into.loopEnd = static_cast<std::size_t>(s["loop"].items()[1].number());
    }
  }
  out->mixer_.setCrossfade(kMusicCrossfade);
  out->mixer_.setLimits(24, 1, kVoiceFade);
  return out;
}

void Menus::decode(const AssetLoader& assets, const std::atomic<bool>& cancelled) {
  // Every picture the screens of this reference name, and the sheets.
  std::vector<std::string> wanted{"hud_jewels.png",         "rank_medals.png",
                                  "anim_focus_corners.png", "anim_celebration_burst.png",
                                  "anim_bulb_glow.png",     "anim_pinball_spin.png",
                                  "menu_fx.png",            "volume_lamps.png",
                                  "anim_logo_sheen.png",    "toggle_track_off.png",
                                  "toggle_track_on.png",    "toggle_knob_off.png",
                                  "toggle_knob_on.png"};
  // Of every reference screen: a fold or a turn changes which is in use.
  for (const std::string_view screen : pack::kMenuReferences) {
    if (const auto device = readDevice(assets, screen)) {
      for (const auto& [name, p] : device->pages) {
        for (const pack::MenuElement& e : p.elements) {
          if (!e.picture.empty()) {
            wanted.push_back(e.picture);
          }
          for (const auto& [state, file] : e.states) {
            wanted.push_back(file);
          }
        }
      }
    }
  }
  for (const Info& t : catalog_) {
    wanted.push_back(t.art);
  }
  std::ranges::sort(wanted);
  const auto repeats = std::ranges::unique(wanted);
  wanted.erase(repeats.begin(), repeats.end());
  for (const std::string& name : wanted) {
    if (cancelled.load(std::memory_order_relaxed)) {
      return;
    }
    SurfacePtr loaded = assets.loadSurface(std::string(kShared) + name);
    if (name == "table_card_frame.png") {
      cardArt(loaded);
    }
    uploads_.add(pictures_[name], std::move(loaded));
  }
  // The theme's glow behind the hero card, as the design's renderer mixes it:
  // the soft light of menu_fx.png, coloured by each table.
  SurfacePtr fx = assets.loadSurface(std::string(kShared) + "menu_fx.png");
  if (fx && fx->format != SDL_PIXELFORMAT_RGBA32) {
    fx.reset(SDL_ConvertSurface(fx.get(), SDL_PIXELFORMAT_RGBA32));
  }
  for (const Info& t : catalog_) {
    if (!fx || cancelled.load(std::memory_order_relaxed)) {
      break;
    }
    const int cell = fx->w / 3;
    const int down = fx->h / 2;
    SurfacePtr glow(SDL_CreateSurface(cell, down, SDL_PIXELFORMAT_RGBA32));
    for (int y = 0; glow && y < down; ++y) {
      const auto* from = static_cast<const Uint8*>(fx->pixels) +
                         static_cast<std::ptrdiff_t>(y + down) * fx->pitch +
                         static_cast<std::ptrdiff_t>(2 * cell) * 4;
      auto* to = static_cast<Uint8*>(glow->pixels) + static_cast<std::ptrdiff_t>(y) * glow->pitch;
      for (int x = 0; x < cell; ++x, from += 4, to += 4) {
        for (std::size_t c = 0; c < 3; ++c) {
          to[c] = static_cast<Uint8>(std::min(255.0F, static_cast<float>(from[c]) * 0.40F +
                                                          static_cast<float>(t.wash[c]) * 0.65F));
        }
        to[3] = static_cast<Uint8>(static_cast<float>(from[3]) * 0.36F);
      }
    }
    uploads_.add(pictures_["halo_" + t.id], std::move(glow));
  }

  // The bulbs in each table's two colours, and the armed button's amber.
  SurfacePtr bulbs = assets.loadSurface(std::string(kShared) + "anim_bulb_glow.png");
  if (bulbs && bulbs->format != SDL_PIXELFORMAT_RGBA32) {
    bulbs.reset(SDL_ConvertSurface(bulbs.get(), SDL_PIXELFORMAT_RGBA32));
  }
  for (const Info& t : catalog_) {
    if (!bulbs || cancelled.load(std::memory_order_relaxed)) {
      break;
    }
    const SDL_Rect all{0, 0, bulbs->w, bulbs->h};
    uploads_.add(pictures_["bulb_a_" + t.id], tinted(bulbs.get(), all, t.bulbs[0]));
    uploads_.add(pictures_["bulb_b_" + t.id], tinted(bulbs.get(), all, t.bulbs[1]));
  }
  if (fx && !cancelled.load(std::memory_order_relaxed)) {
    // The light's brightness alone, for a tint to colour (fx()).
    uploads_.add(pictures_["fx_lum"], tinted(fx.get(), {0, 0, fx->w, fx->h}, {255, 255, 255}));
    const SDL_Rect bloom{2 * (fx->w / 3), fx->h / 2, fx->w / 3, fx->h / 2};
    uploads_.add(pictures_["glow_danger"], tinted(fx.get(), bloom, kDanger));
  }
  // The focus's corners in their warm white, as the design lifts them.
  SurfacePtr corners = assets.loadSurface(std::string(kShared) + "anim_focus_corners.png");
  if (corners && corners->format != SDL_PIXELFORMAT_RGBA32) {
    corners.reset(SDL_ConvertSurface(corners.get(), SDL_PIXELFORMAT_RGBA32));
  }
  if (corners && !cancelled.load(std::memory_order_relaxed)) {
    for (int y = 0; y < corners->h; ++y) {
      auto* p = static_cast<Uint8*>(corners->pixels) +
                static_cast<std::ptrdiff_t>(y) * corners->pitch;
      for (int x = 0; x < corners->w; ++x, p += 4) {
        const float light = 0.299F * static_cast<float>(p[0]) + 0.587F * static_cast<float>(p[1]) +
                            0.114F * static_cast<float>(p[2]);
        for (std::size_t c = 0; c < 3; ++c) {
          const float mixed = static_cast<float>(p[c]) * 0.45F +
                              light * static_cast<float>(kCornerTint[c]) / 255.0F * 0.85F;
          p[c] = static_cast<Uint8>(std::min(255.0F, mixed * kCornerBoost));
        }
      }
    }
    uploads_.add(pictures_["focus_corners"], std::move(corners));
  }

  bool ok = false;
  const pack::Json metrics =
      parseAsset(assets, std::string(kInterface) + "glyphs_metrics.json", ok);
  for (const char* name : {"arcade_cyan", "body_ice", "score_gold"}) {
    if (!ok || cancelled.load(std::memory_order_relaxed)) {
      break;
    }
    const pack::Json& f = metrics["fonts"][name];
    Font& font = fonts_[name];
    font.glyphs.clear();
    font.lineHeight = std::max(1.0F, static_cast<float>(f["lineHeight"].number()));
    font.space = static_cast<float>(f["spaceAdvance"].number());
    font.tracking = static_cast<float>(f["tracking"].number());
    for (const auto& [key, g] : f["glyphs"].members()) {
      if (key.size() == 1) {
        const auto value = [&g](const char* k) { return static_cast<float>(g[k].number()); };
        font.glyphs[key.front()] = {{value("x"), value("y"), value("w"), value("h")},
                                    value("yOffset"), value("advance"), {}, {}};
      }
    }
    SurfacePtr s = assets.loadSurface(std::string(kInterface) + std::string(f["file"].string()));
    if (s && s->format != SDL_PIXELFORMAT_RGBA32) {
      s.reset(SDL_ConvertSurface(s.get(), SDL_PIXELFORMAT_RGBA32));
    }
    // The small type has no glow.
    if (s && std::string_view(name) != "body_ice") {
      uploads_.add(font.glow, bakeSoft(*s, font, font.lineHeight / 10.0F, &Font::Glyph::glow,
                                       kGlowAlpha));
    }
    // menu_builder's letter shadow: blurred by an eighteenth of the line.
    if (s) {
      uploads_.add(font.shadow,
                   bakeSoft(*s, font, font.lineHeight / 18.0F, &Font::Glyph::shadow, 1.0F));
    }
    SurfacePtr added = s ? splitTint(*s) : nullptr;
    const auto levels = [this](std::array<TexturePtr, 3>& into, SurfacePtr whole) {
      for (TexturePtr& level : into) {
        SurfacePtr smaller = whole ? halveSurface(*whole) : nullptr;
        uploads_.add(level, std::move(whole));
        whole = std::move(smaller);
      }
    };
    levels(font.atlas, std::move(s));
    levels(font.hot, std::move(added));
  }

  const pack::Json shared = parseAsset(assets, std::string(kShared) + "menu.json", ok);
  for (auto& [name, sfx] : sounds_) {
    // Once: a clip may be sounding when the pictures are read again.
    if (!sfx.takes.empty()) {
      continue;
    }
    for (const pack::Json& file : shared["sounds"][name]["files"].items()) {
      if (cancelled.load(std::memory_order_relaxed)) {
        return;
      }
      if (auto clip =
              pack::decodeWav(assets.loadBytes(std::string(kShared) + std::string(file.string())))) {
        sfx.takes.push_back(std::move(*clip));
      }
    }
  }
}

SurfacePtr Menus::bakeSoft(const SDL_Surface& atlas, Font& font, float blur,
                           SDL_FRect Font::Glyph::*place, float strength) {
  // Blurred at a quarter of the size: three passes of a box make the curve.
  const float sigma = blur / kGlowStep;
  const int radius = std::max(1, static_cast<int>(std::lround(
                                     (std::sqrt(4.0F * sigma * sigma + 1.0F) - 1.0F) * 0.5F)));
  const int pad = 3 * radius;
  constexpr int kWide = 1024;
  int x = 0;
  int y = 0;
  int row = 0;
  for (auto& [c, g] : font.glyphs) {
    const int w = (static_cast<int>(g.from.w) + kGlowStep - 1) / kGlowStep + 2 * pad;
    const int h = (static_cast<int>(g.from.h) + kGlowStep - 1) / kGlowStep + 2 * pad;
    if (x + w > kWide) {
      x = 0;
      y += row;
      row = 0;
    }
    g.*place = {static_cast<float>(x), static_cast<float>(y), static_cast<float>(w),
              static_cast<float>(h)};
    x += w;
    row = std::max(row, h);
  }
  SurfacePtr out(SDL_CreateSurface(kWide, std::max(1, y + row), SDL_PIXELFORMAT_RGBA32));
  if (!out) {
    return out;
  }
  SDL_FillSurfaceRect(out.get(), nullptr, 0);
  std::vector<float> cell;
  std::vector<float> pass;
  for (const auto& [c, g] : font.glyphs) {
    const int w = static_cast<int>((g.*place).w);
    const int h = static_cast<int>((g.*place).h);
    cell.assign(static_cast<std::size_t>(w) * static_cast<std::size_t>(h), 0.0F);
    pass = cell;
    const int left = static_cast<int>(g.from.x);
    const int top = static_cast<int>(g.from.y);
    for (int sy = 0; sy < static_cast<int>(g.from.h) && top + sy < atlas.h; ++sy) {
      const auto* from = static_cast<const Uint8*>(atlas.pixels) +
                         static_cast<std::ptrdiff_t>(top + sy) * atlas.pitch +
                         static_cast<std::ptrdiff_t>(left) * 4;
      for (int sx = 0; sx < static_cast<int>(g.from.w) && left + sx < atlas.w; ++sx) {
        cell[static_cast<std::size_t>((sy / kGlowStep + pad) * w + sx / kGlowStep + pad)] +=
            static_cast<float>(from[sx * 4 + 3]) / (kGlowStep * kGlowStep);
      }
    }
    // One direction at a time: `lines` of `length`, `step` apart in the line.
    const auto box = [radius](const std::vector<float>& from, std::vector<float>& to, int lines,
                              int length, int stride, int step) {
      for (int line = 0; line < lines; ++line) {
        const int start = line * stride;
        float sum = 0.0F;
        for (int i = -radius; i < length; ++i) {
          if (i + radius < length) {
            sum += from[static_cast<std::size_t>(start + (i + radius) * step)];
          }
          if (i - radius - 1 >= 0) {
            sum -= from[static_cast<std::size_t>(start + (i - radius - 1) * step)];
          }
          if (i >= 0) {
            to[static_cast<std::size_t>(start + i * step)] =
                sum / static_cast<float>(2 * radius + 1);
          }
        }
      }
    };
    for (int i = 0; i < 3; ++i) {
      box(cell, pass, h, w, w, 1);
      box(pass, cell, w, h, 1, w);
    }
    for (int gy = 0; gy < h; ++gy) {
      auto* to = static_cast<Uint8*>(out->pixels) +
                 static_cast<std::ptrdiff_t>(static_cast<int>((g.*place).y) + gy) * out->pitch +
                 static_cast<std::ptrdiff_t>((g.*place).x) * 4;
      for (int gx = 0; gx < w; ++gx, to += 4) {
        to[0] = to[1] = to[2] = 255;
        to[3] = static_cast<Uint8>(std::clamp(
            cell[static_cast<std::size_t>(gy * w + gx)] * strength, 0.0F, 255.0F));
      }
    }
  }
  return out;
}

void Menus::ready() {
  heard_ = true;
  song_.clear();
  if (introDue_) {
    introDue_ = false;
    introAt_ = time_;
    introCues_ = 0;
  }
  if (std::exchange(selectDue_, false)) {
    if (tableCount() > 1) {
      speak("vo_select_table");
    }
  }
  playMusic();
}

void Menus::loading(bool on) noexcept {
  const auto it = sounds_.find(std::string_view("loading_spin"));
  if (!heard_ || it == sounds_.end() || it->second.takes.empty()) {
    return;
  }
  mixer_.setLoop(0, on && model_.sound ? &it->second.takes.front() : nullptr, it->second.gain);
}

const pack::MenuPage* Menus::page(std::string_view name) const {
  if (name == "touch_guide" && guide_) {
    return &*guide_;
  }
  const auto it = device_.pages.find(name);
  return it == device_.pages.end() ? nullptr : &it->second;
}

const Menus::Info* Menus::info(std::string_view id) const {
  const auto it = std::ranges::find(catalog_, id, &Info::id);
  return it == catalog_.end() ? nullptr : &*it;
}

const MenuTable* Menus::table(std::string_view id) const {
  const auto it = std::ranges::find(model_.tables, id, &MenuTable::id);
  return it == model_.tables.end() ? nullptr : &*it;
}

const std::string& Menus::tableId(int index) const {
  static const std::string none;
  const int n = tableCount();
  return n == 0 ? none : model_.tables[static_cast<std::size_t>(((index % n) + n) % n)].id;
}

const std::string& Menus::selected() const noexcept { return tableId(carousel_); }

void Menus::select(std::string_view id) {
  for (int i = 0; i < tableCount(); ++i) {
    if (tableId(i) == id) {
      carousel_ = i;
    }
  }
}

std::string_view Menus::screen() const noexcept {
  return stack_.empty() ? std::string_view{} : std::string_view(stack_.back().name);
}

int Menus::pageCount(const View& view) const {
  if (view.name == "how_to_play") {
    const auto it = howTo_.find(tableId(view.table));
    return it == howTo_.end() ? 0 : static_cast<int>(it->second.size());
  }
  if (view.name == "about_licences") {
    return static_cast<int>(licencePages().size());
  }
  return 0;
}

const std::vector<std::string>& Menus::licencePages() const {
  const pack::MenuPage* const p = page("about_licences");
  const auto font = fonts_.find(std::string_view("body_ice"));
  if (p == nullptr || font == fonts_.end()) {
    static const std::vector<std::string> blank(1);
    return blank;
  }
  for (const pack::MenuElement& e : p->elements) {
    if (e.id != "licence_body" || e.texts.empty()) {
      continue;
    }
    const pack::MenuText& slot = e.texts.front();
    // Made again only when the bay changes.
    if (!licences_.empty() && licenceWidth_ == slot.rect.w) {
      break;
    }
    licenceWidth_ = slot.rect.w;
    licences_.assign(1, {});
    const float scale = slot.size / font->second.lineHeight;
    float used = 0.0F;
    for (const std::string& line : wrap(font->second, licenceText(), slot.rect.w / scale)) {
      const float tall = slot.lineHeight * (line.empty() ? 0.65F : 1.0F);
      if (used + tall > slot.rect.h && !licences_.back().empty()) {
        licences_.emplace_back();
        used = 0.0F;
      }
      licences_.back() += line + '\n';
      used += tall;
    }
    break;
  }
  if (licences_.empty()) {
    licences_.assign(1, {});
  }
  return licences_;
}

bool Menus::visible(const View& view, const pack::MenuElement& e) const {
  const std::string& id = e.id;
  if (e.kind == "tab" && !e.action.table.empty()) {
    return tableCount() > 1 && table(e.action.table) != nullptr;
  }
  if (mainPage(view.name)) {
    if (e.visibleWhen == "selectedTable.hasSavedGame") {
      const MenuTable* const t = table(selected());
      return t != nullptr && t->saved;
    }
    if (id.starts_with("table_pip_")) {
      // One element stands for the row, or the counter; one table has neither.
      return ordinal(id) == 0 && tableCount() > 1;
    }
    if (id == "card_prev" || id == "card_next" || e.action.type == "carousel_step") {
      if (tableCount() == 2 && e.kind == "table_card_preview") {
        // Two tables: the neighbour is on its real side only.
        return id == "card_prev" ? carousel_ == 1 : carousel_ == 0;
      }
      return tableCount() > 1;
    }
    if (id == "error_banner") {
      return !model_.problem.empty();
    }
  }
  if (e.action.type == "tab_strip_step") {
    return tableCount() >= 5;
  }
  if (view.name == "how_to_play") {
    if (id == "howto_ipad_keyboard_bar") {
      // Page 1 has the touch guide's button where the others have the keys
      // (ipadExternalKeyboardRule).
      return model_.hardwareKeyboard && view.page >= 1;
    }
    if (id == "btn_touch_guide") {
      return idiom_ == screen::Idiom::Touch && view.page == 0;
    }
    if (id.starts_with("howto_pip_")) {
      return ordinal(id) < pageCount(view);
    }
  }
  if (view.name == "settings" && !model_.hapticsAvailable &&
      (id == "lbl_toggle_haptics" || id == "toggle_haptics" || id == "btn_test_haptics")) {
    return false;
  }
  if (view.name == "about_info" && id == "btn_privacy_policy") {
    return !std::string_view(kPrivacyUrl).empty();
  }
  if (view.name == "high_scores" || view.name == "about_scores") {
    const std::string& which = tableId(view.table);
    const MenuTable* const t = table(which);
    const std::size_t count = t != nullptr ? t->scores.size() : 0;
    if (e.kind == "score_row" || e.kind == "rank_medal") {
      const Info* const i = info(which);
      // A table without ranks has the champion's trophy on its top row only.
      return static_cast<std::size_t>(ordinal(id)) < count &&
             (e.kind == "score_row" || (i != nullptr && !i->ranks.empty()) || ordinal(id) == 0);
    }
    if (e.kind == "rank_label") {
      const Info* const i = info(which);
      return i != nullptr && !i->ranks.empty() && static_cast<std::size_t>(ordinal(id)) < count;
    }
    if (e.kind == "conditional_label") {
      return count == 0;
    }
  }
  if (view.name == "game_over_pack" && e.visibleWhen == "isNewBest") {
    return model_.newBest;
  }
  return true;
}

bool Menus::ranked(const View& view) const {
  const Info* const i = info(tableId(view.table));
  return i != nullptr && !i->ranks.empty();
}

bool Menus::enabled(const View& view, const pack::MenuElement& e) const {
  if (e.action.type == "carousel_step" && tableCount() == 2) {
    // No wrapping with two.
    const int next = carousel_ + e.action.delta;
    return next >= 0 && next < 2;
  }
  if (e.id == "btn_vol_minus") {
    return model_.volume > 0;
  }
  if (e.id == "btn_vol_plus") {
    return model_.volume < 10;
  }
  if (e.id == "btn_test_haptics") {
    return model_.haptics;
  }
  if (e.action.type == "howto_page_step" || e.action.type == "licence_page_step") {
    const int next = view.page + e.action.delta;
    return next >= 0 && next < pageCount(view);
  }
  return true;
}

bool Menus::pressable(const View& view, const pack::MenuElement& e) const {
  // The veil already takes every tap meant for the words over it.
  const bool covered = e.kind == "label_only" && e.action.type == "resume_gameplay";
  return e.pressable() && !covered && visible(view, e);
}

// What VoiceOver finds: the buttons, and the main page's middle card.
bool Menus::listed(const View& view, const pack::MenuElement& e) const {
  return pressable(view, e) || (mainPage(view.name) && e.id == "card_hero");
}

// The strip of tabs keeps the active one in its middle.
float Menus::tabScroll(const View& view) const {
  const pack::MenuPage* const p = page(view.name);
  const int n = tableCount();
  if (p == nullptr || n < 5) {
    return 0.0F;
  }
  const float wide = p->tabs.minWidth;
  const float all = static_cast<float>(n) * (wide + p->tabs.gap) - p->tabs.gap;
  const float middle =
      static_cast<float>(((view.table % n) + n) % n) * (wide + p->tabs.gap) + wide * 0.5F;
  return std::clamp(middle - p->tabs.window.w * 0.5F, 0.0F,
                    std::max(0.0F, all - p->tabs.window.w));
}

screen::Rect Menus::place(const View& view, const pack::MenuElement& e,
                          const screen::Rect& r) const {
  screen::Rect out = r;
  const pack::MenuPage* const p = page(view.name);
  if (p != nullptr && p->tabs.bar.w > 0.0F && e.kind == "tab" && !e.action.table.empty()) {
    int at = 0;
    while (at + 1 < tableCount() && tableId(at) != e.action.table) {
      ++at;
    }
    // Up to four tables share the bar; from five they scroll between arrows.
    const bool strip = tableCount() >= 5;
    const float n = static_cast<float>(std::max(1, tableCount()));
    const float wide =
        strip ? p->tabs.minWidth : (p->tabs.bar.w - p->tabs.gap * (n - 1.0F)) / n;
    const float left = strip ? p->tabs.window.x - tabScroll(view) : p->tabs.bar.x;
    const float k = wide / e.rect.w;
    out.x = left + static_cast<float>(at) * (wide + p->tabs.gap) + (r.x - e.rect.x) * k;
    out.w = r.w * k;
  }
  if (e.id.starts_with("howto_pip_")) {
    if (const auto it = e.xByCount.find(std::to_string(pageCount(view))); it != e.xByCount.end()) {
      out.x = it->second;
    }
  }
  return out;
}

// ui.json modularTableScaling: with one table the main card and what hangs
// under it, and the two pages without tabs, stand elsewhere. Done once;
// harmless again.
void Menus::placeSolo() {
  if (tableCount() != 1) {
    return;
  }
  for (auto& [name, p] : device_.pages) {
    for (pack::MenuElement& e : p.elements) {
      const screen::Rect to = e.alone;
      const screen::Rect from = e.rect;
      if (to.w <= 0.0F || from.w <= 0.0F || from.h <= 0.0F ||
          (to.x == from.x && to.y == from.y && to.w == from.w && to.h == from.h)) {
        continue;
      }
      for (std::size_t n = 0; n < e.texts.size(); ++n) {
        screen::Rect& t = e.texts[n].rect;
        t = n < e.aloneTexts.size()
                ? e.aloneTexts[n]
                : screen::Rect{to.x + (t.x - from.x) * to.w / from.w,
                               to.y + (t.y - from.y) * to.h / from.h, t.w * to.w / from.w,
                               t.h * to.h / from.h};
      }
      e.rect = e.touch = to;
    }
  }
}

void Menus::fitTabs() {
  for (const std::string_view name : {"high_scores", "how_to_play"}) {
    const auto found = device_.pages.find(name);
    if (found == device_.pages.end() || found->second.tabs.bar.w <= 0.0F) {
      continue;
    }
    std::vector<pack::MenuElement>& all = found->second.elements;
    const auto tabbed = std::ranges::find_if(all, [](const pack::MenuElement& e) {
      return e.kind == "tab" && !e.action.table.empty();
    });
    if (tabbed == all.end()) {
      continue;
    }
    const pack::MenuElement like = *tabbed;
    for (const MenuTable& t : model_.tables) {
      // A table the design drew no tab for.
      if (std::ranges::none_of(all, [&t](const pack::MenuElement& e) {
            return e.kind == "tab" && e.action.table == t.id;
          })) {
        pack::MenuElement tab = like;
        tab.id = "tab_" + t.id;
        tab.action.table = t.id;
        tab.order = -1;
        tab.say = t.title + " TAB.";
        if (!tab.texts.empty()) {
          tab.texts.front().words = t.title.substr(0, t.title.find(' '));
        }
        all.push_back(std::move(tab));
      }
    }
    if (tableCount() >= 5 && std::ranges::none_of(all, [](const pack::MenuElement& e) {
          return e.action.type == "tab_strip_step";
        })) {
      for (std::size_t way = 0; way < 2; ++way) {
        const std::string side = way == 0 ? "prev" : "next";
        pack::MenuElement arrow;
        arrow.id = (name == "high_scores" ? "btn_scores_tab_" : "btn_howto_tab_") + side;
        arrow.kind = "icon_button";
        arrow.rect = arrow.touch =
            way == 0 ? found->second.tabs.previous : found->second.tabs.next;
        for (const char* state : {"normal", "focused", "pressed", "disabled"}) {
          arrow.states.emplace(state, "btn_icon_" + side + "_" + state + ".png");
        }
        arrow.say = found->second.tabs.say[way];
        arrow.action.type = "tab_strip_step";
        arrow.action.delta = way == 0 ? -1 : 1;
        all.push_back(std::move(arrow));
      }
    }
  }
}

std::string Menus::mainName() const {
  if (!model_.problem.empty()) {
    return "table_select_error";
  }
  const MenuTable* const t = table(selected());
  return t != nullptr && t->saved ? "title_continue" : "title";
}

void Menus::arrange() {
  if (stack_.empty() || !mainPage(stack_.front().name)) {
    return;
  }
  const std::string name = mainName();
  if (stack_.front().name == name) {
    return;
  }
  // The same button keeps the focus, if the new layout has it.
  const pack::MenuPage* const was = page(stack_.front().name);
  const std::string held = stack_.size() == 1 && was != nullptr && focus_ >= 0 &&
                                   focus_ < static_cast<int>(was->elements.size())
                               ? was->elements[static_cast<std::size_t>(focus_)].id
                               : std::string();
  stack_.front().name = name;
  if (stack_.size() > 1) {
    return;
  }
  pressed_ = -1;
  hover_ = -1;
  squashed_ = -1;
  focusFirst();
  if (const pack::MenuPage* const now = page(name); now != nullptr && !held.empty()) {
    for (std::size_t i = 0; i < now->elements.size(); ++i) {
      if (now->elements[i].id == held) {
        focus_ = static_cast<int>(i);
      }
    }
  }
}

std::string Menus::words(const View& view, const pack::MenuElement& e, std::size_t slot) const {
  const std::string& id = e.id;
  std::string own = e.texts[slot].words;
  // The design's templates: what it counts, filled in.
  const auto put = [&own](std::string_view key, const std::string& value) {
    if (const auto at = own.find(key); at != std::string::npos) {
      own.replace(at, key.size(), value);
    }
  };
  if (tableCount() == 1 && slot == 0 && !e.one.empty()) {
    own = e.one;
  }
  // How to Play from the pause says Escape goes back, and F2 does nothing.
  if (slot == 1 && e.two.size() == 3) {
    const bool paused = !stack_.empty() && pausing(stack_.front().name);
    if (paused) {
      own = e.two[tableCount() > 1 ? 2 : 1];
    } else if (tableCount() > 1) {
      own = e.two[0];
    }
  }
  put("{appVersion}", kGameVersion);
  put("{tableCountSuffix}",
      tableCount() == 1 ? std::string() : "  -  " + std::to_string(tableCount()) + " TABLES");
  put("{tableCount}", std::to_string(tableCount()));
  const auto title = [this](std::string_view which) -> std::string {
    const Info* const i = info(which);
    if (i != nullptr) {
      return i->title;
    }
    const MenuTable* const t = table(which);
    return t != nullptr ? t->title : std::string(which);
  };
  if (const auto armed = e.labels.find(std::string_view("confirm"));
      armed != e.labels.end() && armed_ == id) {
    return armed->second;
  }
  if (mainPage(view.name)) {
    const std::string& chosen = selected();
    const MenuTable* const t = table(chosen);
    if (id == "btn_play" && slot == 1) {
      return title(chosen);
    }
    if (id == "btn_continue" && slot == 1) {
      return t != nullptr && t->ball > 0 ? "BALL " + std::to_string(t->ball) : title(chosen);
    }
    if (id == "saved_game_badge") {
      return t != nullptr && t->ball > 0 ? "SAVED - BALL " + std::to_string(t->ball) : "SAVED";
    }
    const std::string best = t != nullptr && !t->scores.empty()
                                 ? "BEST: " + grouped(t->scores.front().score)
                                 : "NO HIGH SCORE YET";
    if (id == "table_meta_bar") {
      const Info* const i = info(chosen);
      std::string line = i != nullptr ? i->tagline : std::string();
      // Where the design has no line of its own for the best score, it
      // shares the bar.
      const pack::MenuPage* const p = page(view.name);
      if (p != nullptr && std::ranges::find(p->elements, "table_best_score",
                                            &pack::MenuElement::id) == p->elements.end()) {
        line += "  -  " + best;
      }
      return line;
    }
    if (id == "table_best_score") {
      return best;
    }
    if (id == "error_banner") {
      // Where the design's own words are two lines, the name has the first.
      std::string said = model_.problem;
      if (const auto at = said.find(" COULD NOT"); own.find('\n') != std::string::npos &&
                                                   at != std::string::npos) {
        said[at] = '\n';
      }
      return said;
    }
  }
  if (view.name == "touch_guide" && id == "dismiss_prompt" && stack_.size() > 1) {
    return "TAP ANYWHERE TO GO BACK";
  }
  if (view.name == "how_to_play") {
    if (id == "howto_table_name") {
      return title(tableId(view.table));
    }
    const auto it = howTo_.find(tableId(view.table));
    if (it != howTo_.end() && view.page < static_cast<int>(it->second.size())) {
      const auto& p = it->second[static_cast<std::size_t>(view.page)];
      if (id == "page_subtitle") {
        return p[0];
      }
      if (id == "howto_body") {
        // With a keyboard, on the desktop or attached to an iPad, the page
        // written for it. Only an iPad's page has the bar.
        const pack::MenuPage* const on = page(view.name);
        const bool attached = model_.hardwareKeyboard && on != nullptr &&
                              std::ranges::find(on->elements, "howto_ipad_keyboard_bar",
                                                &pack::MenuElement::id) != on->elements.end();
        return p[idiom_ == screen::Idiom::Desktop || attached ? 2 : 1];
      }
    }
  }
  if (view.name == "high_scores" || view.name == "about_scores") {
    const std::string& which = tableId(view.table);
    if (id == "high_scores_table_name" || id == "about_scores_table_label") {
      return title(which);
    }
    if (e.kind == "rank_label") {
      const auto row = static_cast<std::size_t>(ordinal(id));
      const MenuTable* const t = table(which);
      const Info* const i = info(which);
      return t != nullptr && i != nullptr && !i->ranks.empty() && row < t->scores.size()
                 ? i->ranks[std::min<std::size_t>(t->scores[row].rank, i->ranks.size() - 1)]
                 : std::string();
    }
    if (e.kind == "score_row") {
      const auto row = static_cast<std::size_t>(ordinal(id));
      const MenuTable* const t = table(which);
      if (t == nullptr || row >= t->scores.size()) {
        return {};
      }
      const HighScore& s = t->scores[row];
      if (slot == 0) {
        return std::to_string(row + 1) + ". " + std::string(s.initials.begin(), s.initials.end());
      }
      if (slot == 1) {
        return grouped(s.score);
      }
      const Info* const i = info(which);
      return i != nullptr && !i->ranks.empty()
                 ? i->ranks[std::min<std::size_t>(s.rank, i->ranks.size() - 1)]
                 : std::string();
    }
  }
  if (view.name == "settings" || view.name == "pause_menu") {
    const auto onOff = [](bool on) { return on ? "ON" : "OFF"; };
    if (id == "lbl_toggle_sound" || id == "btn_quick_sound") {
      return std::string("SOUND: ") + onOff(model_.sound);
    }
    if (id == "lbl_toggle_music" || id == "btn_quick_music") {
      return std::string("MUSIC: ") + onOff(model_.music);
    }
    if (id == "lbl_toggle_haptics") {
      return std::string("HAPTICS: ") + onOff(model_.haptics);
    }
    if (id == "lbl_volume") {
      return "VOL " + std::to_string(model_.volume);
    }
    if (id == "pause_table_name") {
      return title(model_.active) + "  -  BALL " + std::to_string(model_.ball);
    }
  }
  if (view.name == "about_info" && id == "about_info_block" && slot == 1) {
    return std::string("VERSION ") + kGameVersion + "   -   BUILD " + std::string(kBuildNumber);
  }
  if (view.name == "about_licences") {
    const std::vector<std::string>& pages = licencePages();
    const int at = std::clamp(view.page, 0, static_cast<int>(pages.size()) - 1);
    if (id == "licence_page_num") {
      return "PAGE " + std::to_string(at + 1) + " OF " + std::to_string(pages.size());
    }
    if (id == "licence_body") {
      return pages[static_cast<std::size_t>(at)];
    }
  }
  if (view.name == "initials") {
    if (e.kind == "initials_slot") {
      return std::string(1, entry_.letters()[static_cast<std::size_t>(ordinal(id))]);
    }
    if (id == "initials_header" && slot == 1) {
      // The score counts up to itself.
      const double u = std::clamp((time_ - view.shownAt - kCountFrom) / (kCountUntil - kCountFrom),
                                  0.0, 1.0);
      const double left = (1.0 - u) * (1.0 - u) * (1.0 - u) * (1.0 - u);
      return grouped(reduceMotion_ || u >= 1.0
                         ? model_.score
                         : static_cast<std::uint64_t>(static_cast<double>(model_.score) *
                                                      (1.0 - left)));
    }
  }
  if (view.name == "game_over_pack" && id == "gameover_header") {
    if (slot == 1) {
      return title(model_.active);
    }
    if (slot == 2) {
      // It counts up from nothing, unless the initials screen just did.
      const float u = ease::share(time_ - view.shownAt, 0.12, 0.60);
      return grouped(reduceMotion_ || fromInitials_ || u >= 1.0F
                         ? model_.score
                         : static_cast<std::uint64_t>(static_cast<double>(model_.score) *
                                                      static_cast<double>(ease::outQuart(u))));
    }
    if (slot == 3) {
      return model_.newBest ? "NEW BEST SCORE!" : "BEST " + grouped(model_.best);
    }
  }
  if (view.name == kSavedNotice) {
    put("{tableTitle}", title(model_.active));
    put("{dialogTitle}", e.texts.front().words);
  }
  if (view.name == kDialog && id == "dialog_copy" && slot == 1) {
    return "STARTING A NEW GAME WILL CLEAR YOUR SAVED BALL ON " + title(selected()) + ".";
  }
  return own;
}

std::string Menus::stateOf(const View& view, const pack::MenuElement& e, int index) const {
  const bool isTop = !stack_.empty() && &view == &stack_.back();
  const bool down = isTop && pressed_ == index;
  const bool focused = isTop && ((keyboard_ && focus_ == index) || hover_ == index);
  if (!enabled(view, e)) {
    return "disabled";
  }
  if (e.kind == "toggle_switch") {
    const bool on = e.id == "toggle_sound"   ? model_.sound
                    : e.id == "toggle_music" ? model_.music
                                             : model_.haptics;
    return std::string(on ? "on_" : "off_") + (down      ? "pressed"
                                               : focused ? "focused"
                                                         : "normal");
  }
  if (armed_ == e.id && e.states.contains(std::string_view("confirm"))) {
    return focused ? "confirm_focused" : "confirm";
  }
  if (down) {
    return "pressed";
  }
  if (focused) {
    return "focused";
  }
  if (e.kind == "tab") {
    const bool active = e.action.type == "switch_about_tab" ? e.action.target == view.name
                                                            : e.action.table == tableId(view.table);
    return active ? "active_normal" : "inactive_normal";
  }
  if (e.kind == "initials_slot") {
    // The letter being chosen keeps its lit plate; the glow behind it
    // breathes (initials_active_slot_pulse).
    const bool active = static_cast<std::size_t>(ordinal(e.id)) == entry_.cursor();
    return active ? "selected" : "normal";
  }
  // The dialog's CONFIRM is drawn armed.
  return e.state == "confirm" ? "confirm" : "normal";
}

float Menus::measure(const Font& font, std::string_view text) {
  float width = 0.0F;
  for (char c : text) {
    c = c >= 'a' && c <= 'z' ? static_cast<char>(c - 'a' + 'A') : c;
    if (c == ' ') {
      width += font.space;
    } else if (const auto it = font.glyphs.find(c); it != font.glyphs.end()) {
      width += it->second.advance + font.tracking;
    }
  }
  return width;
}

std::vector<std::string> Menus::wrap(const Font& font, std::string_view text, float width) {
  std::vector<std::string> lines;
  std::size_t start = 0;
  while (start <= text.size()) {
    const std::size_t end = std::min(text.find('\n', start), text.size());
    std::string_view paragraph = text.substr(start, end - start);
    // Lines evened as the design breaks them; one with a word wider than the
    // bay (a web address) is filled and cut as below.
    std::vector<std::string_view> words;
    bool fit = true;
    for (std::string_view rest = paragraph; !rest.empty();) {
      const std::size_t space = std::min(rest.find(' '), rest.size());
      if (space > 0) {
        words.push_back(rest.substr(0, space));
        fit = fit && measure(font, words.back()) <= width;
      }
      rest.remove_prefix(std::min(rest.size(), space + 1));
    }
    if (fit) {
      for (std::string& line : pack::balanceLines(
               std::span<const std::string_view>(words), width,
               [&font](std::string_view line) { return measure(font, line); })) {
        lines.push_back(std::move(line));
      }
      start = end + 1;
      continue;
    }
    std::string line;
    while (!paragraph.empty()) {
      const std::size_t space = std::min(paragraph.find(' '), paragraph.size());
      const std::string_view word = paragraph.substr(0, space);
      paragraph.remove_prefix(std::min(paragraph.size(), space + 1));
      std::string longer = line.empty() ? std::string(word) : line + ' ' + std::string(word);
      if (!line.empty() && measure(font, longer) > width) {
        lines.push_back(std::move(line));
        line = word;
      } else {
        line = std::move(longer);
      }
      // A word wider than the bay (a web address) goes over to the next line.
      while (line.size() > 1 && measure(font, line) > width) {
        std::size_t fits = line.size() - 1;
        while (fits > 1 && measure(font, std::string_view(line).substr(0, fits)) > width) {
          --fits;
        }
        // An address breaks after a slash where one is far enough along.
        if (const std::size_t slash = line.rfind('/', fits - 1);
            slash != std::string::npos && (slash + 1) * 2 >= fits) {
          fits = slash + 1;
        }
        lines.push_back(line.substr(0, fits));
        line.erase(0, fits);
      }
    }
    lines.push_back(std::move(line));
    start = end + 1;
  }
  return lines;
}

void Menus::write(SDL_Renderer* renderer, std::string_view text, const pack::MenuText& slot,
                  const SDL_FRect& to, float scale, float alpha) const {
  const auto found = fonts_.find(slot.font);
  if (found == fonts_.end() || text.empty() || alpha <= 0.0F) {
    return;
  }
  const Font& font = found->second;
  const float size = slot.size * scale / font.lineHeight;
  float dx = 1.0F;
  float dy = 1.0F;
  SDL_GetRenderScale(renderer, &dx, &dy);
  const auto line = [&](std::string_view words, float middle, float s) {
    const std::size_t level = s * dx <= 0.25F ? 2 : s * dx <= 0.5F ? 1 : 0;
    SDL_Texture* const atlas = font.atlas[level].get();
    SDL_Texture* const hot = font.hot[level].get();
    if (atlas == nullptr || hot == nullptr) {
      return;
    }
    const float shrink = 1.0F / static_cast<float>(1 << level);
    const float natural = measure(font, words) * s;
    const float left = slot.align == 0   ? to.x
                       : slot.align == 2 ? to.x + to.w - natural
                                         : to.x + (to.w - natural) * 0.5F;
    const float top = middle - font.lineHeight * s * 0.5F;
    const auto each = [&](const auto& draw) {
      float at = left;
      for (char c : words) {
        c = c >= 'a' && c <= 'z' ? static_cast<char>(c - 'a' + 'A') : c;
        if (c == ' ') {
          at += font.space * s;
        } else if (const auto it = font.glyphs.find(c); it != font.glyphs.end()) {
          draw(it->second, at);
          at += (it->second.advance + font.tracking) * s;
        }
      }
    };
    const auto run = [&](SDL_Texture* from, float down) {
      each([&](const Font::Glyph& g, float at) {
        const SDL_FRect source{g.from.x * shrink, g.from.y * shrink, g.from.w * shrink,
                               g.from.h * shrink};
        const SDL_FRect into{at, top + down + g.drop * s, g.from.w * s, g.from.h * s};
        renderPicture(renderer, from, &source, &into);
      });
    };
    const auto coloured = [&](SDL_Texture* from) {
      SDL_SetTextureColorMod(from, slot.colour[0], slot.colour[1], slot.colour[2]);
      SDL_SetTextureAlphaModFloat(from, alpha);
    };
    // A baked cell about each letter, `dx` and `down` from it.
    const auto soft = [&](SDL_Texture* from, SDL_FRect Font::Glyph::*place, float aside,
                          float down) {
      each([&](const Font::Glyph& g, float at) {
        const SDL_FRect& cell = g.*place;
        const float out = (cell.w * kGlowStep - g.from.w) * 0.5F;
        const float pad = std::floor(out / kGlowStep) * kGlowStep;
        const SDL_FRect into{at + aside - pad * s, top + down + (g.drop - pad) * s,
                             cell.w * kGlowStep * s, cell.h * kGlowStep * s};
        renderPicture(renderer, from, &cell, &into);
      });
    };
    if (font.shadow) {
      // Two of the design's pixels aside, and as many or more down.
      const float two = 2.0F * fit_.scale / designPixels();
      SDL_SetTextureColorMod(font.shadow.get(), 3, 5, 18);
      SDL_SetTextureAlphaModFloat(font.shadow.get(), alpha);
      soft(font.shadow.get(), &Font::Glyph::shadow, two,
           std::max(two, s * font.lineHeight / 18.0F));
    }
    if (font.glow) {
      coloured(font.glow.get());
      soft(font.glow.get(), &Font::Glyph::glow, 0.0F, 0.0F);
    }
    coloured(atlas);
    run(atlas, 0.0F);
    SDL_SetTextureBlendMode(hot, SDL_BLENDMODE_ADD);
    SDL_SetTextureAlphaModFloat(hot, alpha);
    run(hot, 0.0F);
  };
  if (!slot.wrap) {
    const float natural = measure(font, text);
    line(text, to.y + to.h * 0.5F, natural > 0.0F ? std::min(size, to.w / natural) : size);
    return;
  }
  float y = to.y;
  for (const std::string& words : wrap(font, text, to.w / size)) {
    if (!words.empty() && y + slot.size * scale > to.y + to.h + 4.0F) {
      break;
    }
    line(words, y + slot.size * scale * 0.5F, size);
    y += slot.lineHeight * scale * (words.empty() ? 0.65F : 1.0F);
  }
}

SDL_Texture* Menus::picture(std::string_view name) const {
  const auto it = pictures_.find(name);
  return it == pictures_.end() ? nullptr : it->second.get();
}

void Menus::drawPicture(SDL_Renderer* renderer, const std::string& name, const SDL_FRect& to,
                        float alpha, float bright) const {
  SDL_Texture* const art = picture(name);
  if (art == nullptr || alpha <= 0.0F) {
    return;
  }
  const auto shade = static_cast<Uint8>(std::clamp(bright, 0.0F, 1.0F) * 255.0F);
  SDL_SetTextureColorMod(art, shade, shade, shade);
  SDL_SetTextureAlphaModFloat(art, std::min(1.0F, alpha));
  if (const auto cut = slices_.find(name); cut != slices_.end()) {
    float w = 0.0F;
    float h = 0.0F;
    SDL_GetTextureSize(art, &w, &h);
    // ui.json nineSlicePolicy: the corners keep their shape.
    const float border = std::min(to.w / std::max(1.0F, w), to.h / std::max(1.0F, h));
    renderPictureNine(renderer, art, cut->second[0], cut->second[2], cut->second[1],
                      cut->second[3], border, to);
  } else {
    renderPicture(renderer, art, nullptr, &to);
  }
  SDL_SetTextureColorMod(art, 255, 255, 255);
  SDL_SetTextureAlphaModFloat(art, 1.0F);
}

void Menus::drawCell(SDL_Renderer* renderer, std::string_view sheet, int column, int columns,
                     int row, int rows, const SDL_FRect& to, float alpha, bool additive) const {
  SDL_Texture* const art = picture(sheet);
  float w = 0.0F;
  float h = 0.0F;
  if (art == nullptr || alpha <= 0.0F || !SDL_GetTextureSize(art, &w, &h)) {
    return;
  }
  const float cw = w / static_cast<float>(columns);
  const float ch = h / static_cast<float>(rows);
  const SDL_FRect from{cw * static_cast<float>(column), ch * static_cast<float>(row), cw, ch};
  SDL_SetTextureBlendMode(art, additive ? SDL_BLENDMODE_ADD : SDL_BLENDMODE_BLEND);
  SDL_SetTextureAlphaModFloat(art, std::min(1.0F, alpha));
  renderPicture(renderer, art, &from, &to);
  SDL_SetTextureAlphaModFloat(art, 1.0F);
  SDL_SetTextureBlendMode(art, SDL_BLENDMODE_BLEND);
}

// From the card's frame: a white shape of the whole card, to tint it with,
// and the soft shadow under it (menu_builder.py's recipe).
void Menus::cardArt(const SurfacePtr& frame) {
  SurfacePtr art(frame ? SDL_ConvertSurface(frame.get(), SDL_PIXELFORMAT_RGBA32) : nullptr);
  if (!art) {
    return;
  }
  const int w = art->w;
  const int h = art->h;
  const int pad = std::max(4, w * 45 / 1000);
  const int wide = w + pad * 2;
  const int tall = h + pad * 2;
  std::vector<float> soft(static_cast<std::size_t>(wide) * static_cast<std::size_t>(tall));
  const auto at = [&soft, wide](int x, int y) -> float& {
    return soft[static_cast<std::size_t>(y) * static_cast<std::size_t>(wide) +
                static_cast<std::size_t>(x)];
  };
  SurfacePtr white(SDL_CreateSurface(w, h, SDL_PIXELFORMAT_RGBA32));
  SurfacePtr shadow(SDL_CreateSurface(wide, tall, SDL_PIXELFORMAT_RGBA32));
  if (!white || !shadow) {
    return;
  }
  for (int y = 0; y < h; ++y) {
    const auto* from = static_cast<const Uint8*>(art->pixels) +
                       static_cast<std::ptrdiff_t>(y) * art->pitch;
    auto* to = static_cast<Uint8*>(white->pixels) + static_cast<std::ptrdiff_t>(y) * white->pitch;
    for (int x = 0; x < w; ++x, from += 4, to += 4) {
      // The frame, and the art in its window.
      const bool window =
          x >= w * 16 / 100 && x < w * 84 / 100 && y >= h * 28 / 100 && y < h * 84 / 100;
      const Uint8 a = window ? 255 : from[3];
      to[0] = to[1] = to[2] = 255;
      to[3] = a;
      if (y + pad + pad / 3 < tall) {
        at(x + pad, y + pad + pad / 3) = static_cast<float>(a) * 0.68F;
      }
    }
  }
  // Three passes of a box, across and down: near enough a Gaussian.
  const int reach = std::max(2, pad / 2);
  std::vector<float> line;
  const auto blur = [&](int count, int length, bool down) {
    line.resize(static_cast<std::size_t>(length));
    for (int n = 0; n < count; ++n) {
      const auto cell = [&](int i) -> float& { return down ? at(n, i) : at(i, n); };
      for (int i = 0; i < length; ++i) {
        line[static_cast<std::size_t>(i)] = cell(i);
      }
      float sum = 0.0F;
      for (int i = -reach; i < length; ++i) {
        if (i + reach < length) {
          sum += line[static_cast<std::size_t>(i + reach)];
        }
        if (i - reach - 1 >= 0) {
          sum -= line[static_cast<std::size_t>(i - reach - 1)];
        }
        if (i >= 0) {
          cell(i) = sum / static_cast<float>(2 * reach + 1);
        }
      }
    }
  };
  for (int pass = 0; pass < 3; ++pass) {
    blur(tall, wide, false);
    blur(wide, tall, true);
  }
  for (int y = 0; y < tall; ++y) {
    auto* to = static_cast<Uint8*>(shadow->pixels) + static_cast<std::ptrdiff_t>(y) * shadow->pitch;
    for (int x = 0; x < wide; ++x, to += 4) {
      to[0] = 4;
      to[1] = 6;
      to[2] = 18;
      to[3] = static_cast<Uint8>(std::clamp(at(x, y), 0.0F, 255.0F));
    }
  }
  uploads_.add(pictures_["card_shape"], std::move(white));
  uploads_.add(pictures_["card_shadow"], std::move(shadow));
}

float Menus::carouselOffset() const noexcept {
  if (swiping_) {
    return drag_;
  }
  const double s = time_ - settledAt_;
  if (reduceMotion_ || s >= kSettle) {
    return 0.0F;
  }
  // A critically damped spring.
  const float w = std::sqrt(kSpringStiffness) * static_cast<float>(s);
  return settleFrom_ * (1.0F + w) * std::exp(-w);
}

float Menus::carouselSpacing() const noexcept {
  return carouselSpacing(stack_.empty() ? nullptr : page(top().name));
}

float Menus::carouselSpacing(const pack::MenuPage* on) const noexcept {
  const pack::MenuElement* const hero = element(on, "card_hero");
  const pack::MenuElement* const next = element(on, "card_next");
  if (hero == nullptr || next == nullptr) {
    return std::max(1.0F, surface_.width);
  }
  return std::max(1.0F, (next->rect.x + next->rect.w * 0.5F - hero->rect.x - hero->rect.w * 0.5F) *
                            fit_.scale);
}

void Menus::drawCard(SDL_Renderer* renderer, const pack::MenuPage& on, int which,
                     const SDL_FRect& to, float alpha, float side, float pan) const {
  const pack::MenuElement* const hero = element(&on, "card_hero");
  const pack::MenuElement* const next = element(&on, "card_next");
  if (hero == nullptr || next == nullptr) {
    return;
  }
  const Info* const i = info(tableId(which));
  float w = 0.0F;
  float h = 0.0F;
  SDL_Texture* const frame = picture(hero->picture);
  SDL_Texture* const shadow = picture("card_shadow");
  if (shadow != nullptr && frame != nullptr && SDL_GetTextureSize(frame, &w, &h)) {
    float sw = 0.0F;
    float sh = 0.0F;
    SDL_GetTextureSize(shadow, &sw, &sh);
    const float px = (sw - w) * 0.5F * to.w / w;
    const float py = (sh - h) * 0.5F * to.h / h;
    const SDL_FRect under{to.x - px, to.y - py, to.w + px * 2.0F, to.h + py * 2.0F};
    SDL_SetTextureAlphaModFloat(shadow, std::min(1.0F, alpha));
    renderPicture(renderer, shadow, nullptr, &under);
  }
  // Darker at the side, then a little of the design's indigo over that.
  const float shade = (1.0F + (next->dim - 1.0F) * side) * (1.0F - kNightBlue * side);
  const SDL_FRect slot{to.x + hero->slot[0] * to.w, to.y + hero->slot[1] * to.h,
                       hero->slot[2] * to.w, hero->slot[3] * to.h};
  if (i != nullptr) {
    // The art drifts a little behind its frame as the card is moved.
    const float drift = pan * kParallax;
    SDL_Rect clip{static_cast<int>(slot.x), static_cast<int>(slot.y),
                  static_cast<int>(std::ceil(slot.w)), static_cast<int>(std::ceil(slot.h))};
    SDL_Rect outer{};
    const bool within =
        SDL_RenderClipEnabled(renderer) && SDL_GetRenderClipRect(renderer, &outer);
    if (within && !SDL_GetRectIntersection(&clip, &outer, &clip)) {
      clip.w = clip.h = 0;
    }
    SDL_SetRenderClipRect(renderer, &clip);
    cover(renderer, picture(i->art),
          {slot.x - std::abs(drift) - drift, slot.y, slot.w + 2.0F * std::abs(drift), slot.h},
          alpha, shade);
    SDL_SetRenderClipRect(renderer, within ? &outer : nullptr);
  }
  drawPicture(renderer, hero->picture, to, alpha, shade);
  if (SDL_Texture* const shape = picture("card_shape"); shape != nullptr && side > 0.0F) {
    const auto tint = [&](std::size_t c) {
      return static_cast<Uint8>(static_cast<float>(next->shade[c]) * kNightBlue * side);
    };
    SDL_SetTextureColorMod(shape, tint(0), tint(1), tint(2));
    SDL_SetTextureBlendMode(shape, SDL_BLENDMODE_ADD);
    SDL_SetTextureAlphaModFloat(shape, std::min(1.0F, alpha));
    renderPicture(renderer, shape, nullptr, &to);
  }
}

void Menus::drawCards(SDL_Renderer* renderer, const pack::MenuPage& on, float alpha, float rise,
                      float size, bool isTop) const {
  const pack::MenuElement* const next = element(&on, "card_next");
  // A table being launched leaves the stage, its neighbours gone.
  if (next == nullptr || next->fade <= 0.0F || on.stage.w <= 0.0F || (isTop && punch_ > 0.0F)) {
    drawCardRow(renderer, on, alpha, rise, size, isTop);
    return;
  }
  // The stage's two edges, each in eight steps.
  constexpr int kSteps = 8;
  const screen::Rect stage = fit_.map(on.stage);
  const float fade = next->fade * fit_.scale;
  const float step = fade / kSteps;
  for (int band = -kSteps; band <= kSteps; ++band) {
    float left = stage.x + fade;
    float wide = stage.w - 2.0F * fade;
    float solid = 1.0F;
    if (band != 0) {
      const int k = std::abs(band) - 1;  // From the outer edge.
      left = band < 0 ? stage.x + static_cast<float>(k) * step
                      : stage.x + stage.w - static_cast<float>(k + 1) * step;
      wide = step;
      solid = (static_cast<float>(k) + 0.5F) / kSteps;
    }
    const int from = static_cast<int>(std::lround(left));
    const SDL_Rect clip{from, 0, static_cast<int>(std::lround(left + wide)) - from,
                        static_cast<int>(std::ceil(surface_.height))};
    SDL_SetRenderClipRect(renderer, &clip);
    drawCardRow(renderer, on, alpha * solid, rise, size, isTop);
  }
  SDL_SetRenderClipRect(renderer, nullptr);
}

void Menus::drawCardRow(SDL_Renderer* renderer, const pack::MenuPage& on, float alpha, float rise,
                        float size, bool isTop) const {
  const pack::MenuElement* const hero = element(&on, "card_hero");
  const pack::MenuElement* const previous = element(&on, "card_prev");
  const pack::MenuElement* const next = element(&on, "card_next");
  if (hero == nullptr || previous == nullptr || next == nullptr) {
    return;
  }
  const float offset = isTop ? carouselOffset() : 0.0F;
  const float spacing = carouselSpacing(&on);
  const float shift = offset / spacing;
  // motion.table_launch card_punch_bloom: the middle card comes forward and
  // everything else, its neighbours too, goes.
  const float punched = isTop ? ease::outBack(punch_, kPunchOver) : 0.0F;
  const float others = std::clamp(1.0F - punched, 0.0F, 1.0F);
  if (isTop && reduceMotion_ && time_ - turnedAt_ < kCrossfade) {
    alpha *= static_cast<float>((time_ - turnedAt_) / kCrossfade);
  }
  // Farthest first, so that the middle card lies over its neighbours.
  std::array<int, 5> places{-2, 2, -1, 1, 0};
  std::ranges::stable_sort(places, std::greater{},
                           [shift](int r) { return std::abs(static_cast<float>(r) + shift); });
  // Where the design keeps the cards to one side of a fold.
  if (next->clip.w > 0.0F) {
    const screen::Rect m = fit_.map(next->clip);
    const SDL_Rect pane{0, 0, static_cast<int>(std::lround(m.x + m.w)),
                        static_cast<int>(std::ceil(surface_.height))};
    SDL_SetRenderClipRect(renderer, &pane);
  }
  const int n = tableCount();
  for (const int r : places) {
    const int which = carousel_ + r;
    // One table has no neighbours; two have one each, on its own side.
    if (r != 0 && (n < 2 || (n == 2 && (which < 0 || which > 1)))) {
      continue;
    }
    // The ones beyond the neighbours only come in while the cards move.
    if (std::abs(r) == 2 && offset == 0.0F) {
      continue;
    }
    const float u = static_cast<float>(r) + shift;
    const screen::Rect& edge = (u < 0.0F ? previous : next)->rect;
    const float side = std::min(1.0F, std::abs(u));
    const float past = std::max(0.0F, std::abs(u) - 1.0F) * (u < 0.0F ? -1.0F : 1.0F);
    const auto between = [side](float a, float b) { return a + (b - a) * side; };
    const screen::Rect m = fit_.map({between(hero->rect.x, edge.x), between(hero->rect.y, edge.y),
                                     between(hero->rect.w, edge.w), between(hero->rect.h, edge.h)});
    const float grown = r == 0 ? size * (1.0F + kHeroPunch * punched) : size;
    const float seen = r == 0 ? alpha : alpha * others;
    const SDL_FRect to =
        shrunk({m.x + past * spacing, m.y + rise * fit_.scale, m.w, m.h}, grown);
    // A pass for one strip of a fading edge draws only the cards that reach it.
    if (SDL_Rect strip{}; SDL_RenderClipEnabled(renderer) &&
                          SDL_GetRenderClipRect(renderer, &strip) &&
                          (to.x - to.w * 0.2F > static_cast<float>(strip.x + strip.w) ||
                           to.x + to.w * 1.2F < static_cast<float>(strip.x))) {
      continue;
    }
    if (r == 0 && isTop && punch_ > 0.0F) {
      // card_punch_bloom: the table's light swells behind its card.
      const float through = std::clamp(punched, 0.0F, 1.0F);
      const float wide = std::max(to.w, to.h);
      const float cx = to.x + to.w * 0.5F;
      const float cy = to.y + to.h * 0.5F;
      const float big = wide * std::lerp(1.8F, 2.35F, punched);
      const Info* const i = info(tableId(which));
      const auto colours = theme(tableId(which));
      if (i != nullptr) {
        fx(renderer, Fx::Bloom, cx, cy, big, big, alpha * std::lerp(0.35F, 0.8F, through),
           &i->wash);
      }
      fx(renderer, Fx::Bloom, cx, cy, wide * 1.15F, wide * 1.15F,
         alpha * std::lerp(0.16F, 0.34F, through), &colours[1]);
    }
    drawCard(renderer, on, which, to, seen, side, offset);
    if (const MenuTable* const t = table(tableId(which));
        std::abs(r) == 1 && offset == 0.0F && t != nullptr && t->saved) {
      const SDL_FRect pill = savedPill(on, u < 0.0F ? *previous : *next, *hero, to);
      SDL_SetRenderDrawBlendMode(renderer, SDL_BLENDMODE_BLEND);
      SDL_SetRenderDrawColorFloat(renderer, 0.02F, 0.06F, 0.08F, 0.88F * seen);
      SDL_RenderFillRect(renderer, &pill);
      SDL_SetRenderDrawColorFloat(renderer, 96.0F / 255.0F, 1.0F, 168.0F / 255.0F, seen);
      SDL_RenderRect(renderer, &pill);
      pack::MenuText slot;
      slot.font = "body_ice";
      slot.size = pill.h * 0.62F / fit_.scale;
      slot.colour = {96, 255, 168};
      write(renderer, "SAVED", slot, pill, fit_.scale, seen);
    }
    // Art that does not carry its title has it written on the card.
    if (const Info* const i = info(tableId(which)); tableId(which) == kClassic &&
                                                    i != nullptr && !hero->texts.empty()) {
      const screen::Rect t = hero->texts.front().rect;
      write(renderer, i->title, hero->texts.front(),
            {to.x + (t.x - hero->rect.x) / hero->rect.w * to.w,
             to.y + (t.y - hero->rect.y) / hero->rect.h * to.h, t.w / hero->rect.w * to.w,
             t.h / hero->rect.h * to.h},
            to.w / hero->rect.w, seen * (1.0F + (next->dim - 1.0F) * side));
    }
    // Lit while the card is less than a quarter of the way to the next place.
    if (std::abs(u) < kBulbsReach) {
      drawBulbs(renderer, tableId(which), to, seen);
    }
  }
  SDL_SetRenderClipRect(renderer, nullptr);
}

// motion.title_ambient marquee_perimeter_bulbs, as the design's renderer draws
// them (menu_motion.py draw_card_bulbs): each a sine of its own, twice a
// second, in the table's two colours by turns.
void Menus::drawBulbs(SDL_Renderer* renderer, const std::string& id, const SDL_FRect& card,
                      float alpha) const {
  static constexpr std::array<std::array<float, 2>, 13> kBulbs{
      {{0.24F, 0.14F}, {0.33F, 0.10F}, {0.42F, 0.08F}, {0.50F, 0.07F}, {0.58F, 0.08F},
       {0.67F, 0.10F}, {0.76F, 0.14F}, {0.10F, 0.36F}, {0.10F, 0.56F}, {0.10F, 0.76F},
       {0.90F, 0.36F}, {0.90F, 0.56F}, {0.90F, 0.76F}}};
  for (std::size_t b = 0; b < kBulbs.size(); ++b) {
    const auto around = [&](float side) {
      return SDL_FRect{card.x + kBulbs[b][0] * card.w - side * 0.5F,
                       card.y + kBulbs[b][1] * card.h - side * 0.5F, side, side};
    };
    if (reduceMotion_) {
      // Steady and warm.
      drawCell(renderer, "anim_bulb_glow.png", 1, 3, 0, 1, around(card.w * 0.07F), alpha * 0.65F,
               true);
      continue;
    }
    const double phase = std::fmod(time_ * 2.0 - static_cast<double>(b) * 0.077 + 2.0, 1.0);
    const float wave = 0.5F + 0.5F * std::sin(static_cast<float>(phase) * kTau);
    const float bright = 0.35F + 0.65F * wave;
    const SDL_FRect to = around(card.w * std::lerp(0.066F, 0.094F, bright));
    const std::string sheet = (b % 2 == 0 ? "bulb_a_" : "bulb_b_") + id;
    // The sheet's middle and bright frames, one turning into the other.
    drawCell(renderer, sheet, 1, 3, 0, 1, to, alpha * bright * 0.85F * (1.0F - wave), true);
    drawCell(renderer, sheet, 2, 3, 0, 1, to, alpha * bright * 0.85F * wave, true);
  }
}

SDL_FRect Menus::savedPill(const pack::MenuPage& on, const pack::MenuElement& card,
                           const pack::MenuElement& hero, const SDL_FRect& to) const {
  const screen::Rect at = fit_.map(card.rect);
  screen::Rect pill{};
  if (fit_.scale == 1.0F && fit_.x == 0.0F && fit_.y == 0.0F && card.pill.w > 0.0F) {
    pill = card.pill;  // A listed screen's own.
  } else {
    float nav = surface_.height - surface_.safeBottom;
    for (const pack::MenuElement& e : on.elements) {
      if (e.action.type == "carousel_step" && e.kind != "table_card_preview") {
        nav = std::min(nav, fit_.map(e.rect).y);
      }
    }
    pill = pack::savedPill(at, fit_.map(hero.rect),
                           {surface_.safeLeft, surface_.safeTop,
                            surface_.width - surface_.safeLeft - surface_.safeRight,
                            surface_.height - surface_.safeTop - surface_.safeBottom},
                           nav);
  }
  // With the card, as it is drawn.
  const float sx = to.w / std::max(1.0F, at.w);
  const float sy = to.h / std::max(1.0F, at.h);
  return {to.x + (pill.x - at.x) * sx, to.y + (pill.y - at.y) * sy, pill.w * sx, pill.h * sy};
}

void Menus::drawHalo(SDL_Renderer* renderer, const pack::MenuPage& on, float alpha) const {
  const pack::MenuElement* const hero = element(&on, "card_hero");
  if (hero == nullptr) {
    return;
  }
  const screen::Rect m = fit_.map(hero->rect);
  const float side = std::max(m.w, m.h) * 1.85F;
  const SDL_FRect to{m.x + (m.w - side) * 0.5F, m.y + (m.h - side) * 0.5F, side, side};
  // themeHaloWash: a slow pulse, and one theme's light turning into the next's.
  const float pulse =
      reduceMotion_ ? 1.0F
                    : (0.49F + 0.07F * std::sin(static_cast<float>(time_) * kTau * 0.45F)) / 0.48F;
  const float shift = std::clamp(carouselOffset() / carouselSpacing(&on), -1.0F, 1.0F);
  const auto one = [&](int which, float strength) {
    SDL_Texture* const art = picture("halo_" + tableId(which));
    if (art != nullptr && strength > 0.0F) {
      SDL_SetTextureAlphaModFloat(art, std::min(1.0F, alpha * strength * pulse));
      renderPicture(renderer, art, nullptr, &to);
    }
  };
  one(carousel_, 1.0F - std::abs(shift));
  if (tableCount() == 1) {
    one(carousel_, kSoloHalo);  // Added light: the one table has the hall.
  }
  one(carousel_ + (shift < 0.0F ? 1 : -1), std::abs(shift));
  // neon_tube_breath's hero_card_tube_halo, behind the card in its table's
  // wash: once in 3 s, 0.75 s ahead of the logo's.
  const float wave =
      reduceMotion_
          ? 0.5F
          : 0.5F - 0.5F * std::cos(static_cast<float>(std::fmod((time_ + 0.75) / 3.0, 1.0)) * kTau);
  const auto breath = [&](int which, float strength) {
    if (const Info* const i = info(tableId(which)); i != nullptr && strength > 0.0F) {
      fx(renderer, Fx::Bloom, m.x + m.w * 0.5F, m.y + m.h * 0.48F, m.w * 1.55F, m.h * 1.55F,
         alpha * strength * std::lerp(0.18F, 0.34F, wave), &i->wash);
    }
  };
  breath(carousel_, 1.0F - std::abs(shift));
  breath(carousel_ + (shift < 0.0F ? 1 : -1), std::abs(shift));
}

// The saved game's emerald ring (#60FFA8) round a jewel.
void Menus::ring(SDL_Renderer* renderer, const SDL_FRect& jewel, float stroke, float alpha) {
  constexpr int kSides = 24;
  std::array<SDL_FPoint, kSides + 1> points{};
  SDL_SetRenderDrawBlendMode(renderer, SDL_BLENDMODE_BLEND);
  SDL_SetRenderDrawColorFloat(renderer, 96.0F / 255.0F, 1.0F, 168.0F / 255.0F, alpha);
  for (float wider = 0.0F; wider < stroke; wider += 0.5F) {
    const float radius = jewel.w * 0.5F + 1.0F + wider;
    for (int i = 0; i <= kSides; ++i) {
      const float a = kTau * static_cast<float>(i) / kSides;
      points[static_cast<std::size_t>(i)] = {jewel.x + jewel.w * 0.5F + radius * std::cos(a),
                                             jewel.y + jewel.h * 0.5F + radius * std::sin(a)};
    }
    SDL_RenderLines(renderer, points.data(), static_cast<int>(points.size()));
  }
}

void Menus::drawDots(SDL_Renderer* renderer, const View& view, float alpha) const {
  const pack::MenuPage* const p = page(view.name);
  const int n = tableCount();
  if (p == nullptr || n < 2) {
    return;
  }
  const int at = ((carousel_ % n) + n) % n;
  if (n >= 8) {
    const screen::Rect m = fit_.map(p->dots.counter);
    const SDL_FRect to{m.x, m.y, m.w, m.h};
    drawPicture(renderer, "marquee_bar.png", to, alpha);
    pack::MenuText slot;
    slot.font = "body_ice";
    slot.size = p->dots.counterSize;
    write(renderer, std::to_string(at + 1) + " / " + std::to_string(n), slot, to, fit_.scale, alpha);
    return;
  }
  const float row = static_cast<float>(n) * p->dots.size + static_cast<float>(n - 1) * p->dots.gap;
  for (int i = 0; i < n; ++i) {
    const screen::Rect m =
        fit_.map({p->dots.centre - row * 0.5F + static_cast<float>(i) * (p->dots.size + p->dots.gap),
                  p->dots.y, p->dots.size, p->dots.size});
    drawCell(renderer, "hud_jewels.png", i == at ? 4 : 0, 6, 0, 1, {m.x, m.y, m.w, m.h}, alpha);
    if (const float u = ease::share(time_, flourishAt_, 0.28);
        i == at && !reduceMotion_ && u < 1.0F) {
      const float side = m.w * 2.8F * ease::peak(u, 0.25F, 0.9F, 0.0F);
      const auto colours = theme(selected());
      fx(renderer, Fx::Glint, m.x + m.w * 0.5F, m.y + m.h * 0.5F, side, side,
         alpha * ease::peak(u, 0.0F, 0.95F, 0.0F), &colours[2]);
    }
    if (const MenuTable* const t = table(tableId(i)); t != nullptr && t->saved) {
      ring(renderer, {m.x, m.y, m.w, m.h}, 2.0F * fit_.scale, alpha);
    }
  }
}

void Menus::drawFocus(SDL_Renderer* renderer, const SDL_FRect& to, float alpha,
                      bool row) const {
  const float wave =
      reduceMotion_ ? 0.5F : 0.5F + 0.5F * std::sin(static_cast<float>(time_) * kTau * 0.8F);
  const float point = fit_.scale;
  // The glow plate: a soft halo, and a golden-white line in a cyan one.
  fx(renderer, Fx::Bloom, to.x + to.w * 0.5F, to.y + to.h * 0.5F, to.w * 1.18F, to.h * 1.85F,
     alpha * std::lerp(0.18F, 0.34F, wave), &kPlateHalo);
  const auto outline = [&](float out, float line, float radius, std::array<float, 3> colour,
                           float solid) {
    drawFrame(renderer, {to.x - out, to.y - out, to.w + 2.0F * out, to.h + 2.0F * out}, line,
              radius, {colour[0], colour[1], colour[2], solid * alpha});
  };
  const float shown = std::lerp(0.58F, 0.88F, wave);
  outline((kPlateOut + 2.0F) * point, (kPlateBorder + 2.0F) * point,
          (kPlateRadius + 2.0F) * point,
          {kPlateHalo[0] / 255.0F, kPlateHalo[1] / 255.0F, kPlateHalo[2] / 255.0F},
          shown * 0.72F);
  outline(kPlateOut * point, kPlateBorder * point, kPlateRadius * point, kPlate, shown);
  const float side =
      std::clamp(to.h / std::max(0.001F, point) * kCornerShare, kCornerLeast, kCornerMost) * point;
  const float out = kCornerOut * point;
  const float pulse = reduceMotion_ ? 1.0F : std::lerp(0.85F, 1.0F, wave);
  for (int corner = 0; corner < 4; ++corner) {
    const float x = corner % 2 == 0 ? to.x - out : to.x + to.w + out - side;
    const float y = corner < 2 ? to.y - out : to.y + to.h + out - side;
    const SDL_FRect at{x, y, side, side};
    drawCell(renderer, "focus_corners", corner % 2, 2, corner / 2, 2, at, pulse * alpha);
    drawCell(renderer, "focus_corners", corner % 2, 2, corner / 2, 2, at, 0.45F * pulse * alpha,
             true);
  }
  if (idiom_ == screen::Idiom::Desktop) {
    drawMarker(renderer, to, alpha, row);
  }
}

void Menus::drawElement(SDL_Renderer* renderer, const View& view, const pack::MenuElement& e,
                        int index, const Xform& how, bool isTop) const {
  const bool card = e.kind == "table_card_preview";
  // The three cards are drawn as one, at the middle one's turn.
  if (card ? e.id != "card_hero" : !visible(view, e)) {
    return;
  }
  const bool paged = e.id == "howto_body" || e.id == "page_subtitle" || e.id == "licence_body" ||
                     e.id == "licence_page_num";
  if (how.pagedOnly && !paged) {
    return;
  }
  float alpha = how.alpha;
  const bool building = isTop && mainPage(view.name) && introTime() < kIntroWhole;
  const auto part = [this](double from, double until) {
    return std::clamp(static_cast<float>((introTime() - from) / (until - from)), 0.0F, 1.0F);
  };
  if (e.kind == "backdrop") {
    // The whole window, filled: it does not slide with its screen.
    SDL_FRect all{0.0F, 0.0F, surface_.width, surface_.height};
    if (building && !reduceMotion_) {
      all = shrunk(all, 1.02F - 0.02F * easeOutCubic(part(0.0, 0.45)));
    }
    cover(renderer, picture(e.picture), all, alpha, 1.0F);
    if (e.veil > 0.0F) {
      veil(renderer, 5, 8, 24, e.veil * alpha * 255.0F);
    }
    // launchScreenFadeOut: the still launch picture goes off the backdrop.
    if (building && launchArt_) {
      const float gone = easeOutCubic(part(0.0, reduceMotion_ ? 0.20 : 0.28));
      if (gone < 1.0F) {
        cover(renderer, launchArt_.get(), {0.0F, 0.0F, surface_.width, surface_.height},
              (reduceMotion_ ? 1.0F : 0.52F) * (1.0F - gone), 1.0F);
      }
    }
    if (mainPage(view.name)) {
      if (const pack::MenuPage* const p = page(view.name)) {
        drawHalo(renderer, *p, building ? alpha * part(0.08, 0.45) : alpha);
        drawMotes(renderer, alpha * (building ? part(0.45, kIntroWhole) : 1.0F) *
                                std::clamp(1.0F - ease::outBack(punch_, kPunchOver), 0.0F, 1.0F));
      }
    }
    return;
  }
  if (e.kind == "dim_veil") {
    veil(renderer, e.rgba[0], e.rgba[1], e.rgba[2], static_cast<float>(e.rgba[3]) * alpha);
    return;
  }
  // table_launch.card_punch_bloom: all but the backdrop and the card goes.
  if (!card && isTop && punch_ > 0.0F && mainPage(view.name)) {
    alpha *= std::clamp(1.0F - ease::outBack(punch_, kPunchOver), 0.0F, 1.0F);
  }
  // disabled_tap: -4, 4, -2 and home again, in points.
  float shake = 0.0F;
  if (isTop && !reduceMotion_ && shaken_ == index && time_ - shakenAt_ < kShakeSeconds) {
    static constexpr std::array<float, 5> kShake{0.0F, -4.0F, 4.0F, -2.0F, 0.0F};
    const float along = static_cast<float>((time_ - shakenAt_) / kShakeSeconds) * 4.0F;
    const auto leg = static_cast<std::size_t>(std::clamp(along, 0.0F, 3.0F));
    shake = std::lerp(kShake[leg], kShake[leg + 1],
                      easeOutCubic(along - static_cast<float>(leg)));
  }
  if (paged) {
    alpha *= how.pageAlpha;
  }
  const float aside = how.dx + (paged ? how.pageDx : 0.0F) + shake;
  const float cx = surface_.width * 0.5F;
  const float cy = surface_.height * 0.5F;
  const auto moved = [&](const screen::Rect& r) {
    const screen::Rect m = fit_.map(place(view, e, r));
    return SDL_FRect{cx + (m.x - cx) * how.grow + aside * fit_.scale,
                     cy + (m.y - cy) * how.grow + how.dy * fit_.scale, m.w * how.grow,
                     m.h * how.grow};
  };
  SDL_FRect to = moved(e.rect);
  float scale = fit_.scale * how.grow;
  float rise = 0.0F;  // Still to come up, in the design's points.
  float size = 1.0F;
  if (building) {
    // motion.title_intro: each part in its turn.
    if (reduceMotion_) {
      alpha *= part(0.0, kIntroCalm);
    } else if (e.id == "title_logo") {
      // It comes from where the launch picture has the crest.
      const float u = easeOutCubic(part(0.0, 0.40));
      const bool phone = idiom_ == screen::Idiom::Touch &&
                         std::min(surface_.width, surface_.height) < 700.0F;
      const float wide = phone ? 1290.0F : 2732.0F;
      const float tall = phone ? 2796.0F : 2048.0F;
      const float k = std::max(surface_.width / wide, surface_.height / tall);
      const float crest = surface_.height * 0.5F + (kLaunchCrest - 0.5F) * tall * k;
      to.y += (crest - (to.y + to.h * 0.5F)) * (1.0F - u);
      to = shrunk(to, 1.08F - 0.08F * u);
    } else {
      static constexpr std::array<std::string_view, 7> kOrder{
          "btn_continue", "btn_new_game",  "btn_play", "btn_scores",
          "btn_howto",    "btn_settings", "btn_about"};
      const auto at = std::ranges::find(kOrder, std::string_view(e.id)) - kOrder.begin();
      const bool button = at < static_cast<std::ptrdiff_t>(kOrder.size());
      // The buttons one after another; the cards and what goes with them.
      const double from = button ? 0.14 + 0.045 * static_cast<double>(at) : 0.08;
      const float u = part(from, button ? from + 0.28 : 0.45);
      const float over = ease::outBack(u, button ? 1.1F : 1.2F);
      alpha *= u;
      rise = (button ? 18.0F : 26.0F) * (1.0F - over);
      const float small = button ? 0.95F : 0.92F;
      size = small + (1.0F - small) * over;
      to.y += rise * scale;
      to = shrunk(to, size);
      scale *= size;
    }
  }
  if (isTop) {
    const Arrival in = arrival(view, e);
    alpha *= in.alpha;
    if (in.rise != 0.0F || in.size != 1.0F) {
      rise = in.rise;
      size = in.size;
      to.y += rise * scale;
      to = shrunk(to, size);
      scale *= size;
    }
  }
  // motion.new_high_score: the letter drums, then OK, spring up in turn.
  const double onScreen = time_ - view.shownAt;
  if (view.name == "initials" && !reduceMotion_) {
    const bool drum = e.kind == "initials_slot" || e.id.starts_with("btn_letter_");
    if (drum || e.id == "btn_ok") {
      const double from = drum ? kDrumsFrom + kDrumStagger * ordinal(e.id) : kOkFrom;
      const float u = std::clamp(static_cast<float>((onScreen - from) / kDrumSeconds), 0.0F, 1.0F);
      alpha *= u;
      rise = kDrumRise * (1.0F - ease::outBack(u, 1.2F));
      to.y += rise * scale;
    }
  }
  if (card) {
    if (const pack::MenuPage* const p = page(view.name)) {
      drawCards(renderer, *p, alpha, rise, size, isTop);
    }
    return;
  }
  if (e.id == "table_pip_0") {
    drawDots(renderer, view, alpha);
    return;
  }
  const bool pressedNow = isTop && squashed_ == index && time_ - pressedAt_ < kPressSeconds;
  if (pressedNow) {
    const float u = static_cast<float>((time_ - pressedAt_) / kPressSeconds);
    to = shrunk(to, 1.0F - (reduceMotion_ ? 0.015F : 0.045F) * std::sin(u * std::numbers::pi_v<float>));
  }

  if (e.id == "title_logo") {
    drawLogoHalo(renderer, to, alpha);
  }
  drawCheer(renderer, view, e, to, alpha, true);
  if (e.kind == "toggle_switch") {
    const int which = e.id == "toggle_sound" ? 0 : e.id == "toggle_music" ? 1 : 2;
    const std::array<bool, 3> on{model_.sound, model_.music, model_.haptics};
    drawToggle(renderer, which, on[static_cast<std::size_t>(which)], enabled(view, e), to, alpha);
  } else if (!e.states.empty()) {
    auto it = e.states.find(stateOf(view, e, index));
    if (it == e.states.end()) {
      it = e.states.find(std::string_view("normal"));
    }
    if (armed_ == e.id) {
      // The armed button's glow, 1.5 times a second, kept off its neighbours.
      const float wave = reduceMotion_
                             ? 0.48F
                             : 0.40F + 0.18F * std::sin(static_cast<float>(time_) * kTau * 1.5F);
      const float out = 14.0F * fit_.scale;
      const float over = 8.0F * fit_.scale;
      const SDL_Rect clip{static_cast<int>(std::floor(to.x - out)),
                          static_cast<int>(std::floor(to.y - over)),
                          static_cast<int>(std::ceil(to.w + 2.0F * out)),
                          static_cast<int>(std::ceil(to.h + 2.0F * over))};
      SDL_SetRenderClipRect(renderer, &clip);
      drawCell(renderer, "glow_danger", 0, 1, 0, 1,
               {to.x - to.w * 0.04F, to.y - to.h * 0.19F, to.w * 1.08F, to.h * 1.38F},
               alpha * wave, true);
      SDL_SetRenderClipRect(renderer, nullptr);
    }
    if (it != e.states.end()) {
      drawPicture(renderer, it->second, to, alpha);
    }
  } else if (e.kind == "jewel_indicator") {
    const bool lit = ordinal(e.id) == view.page;
    drawCell(renderer, e.picture, lit ? 4 : 0, 6, 0, 1, to, alpha);
    // page_turn.activePipGlint.
    if (const float u = ease::share(time_, changed_, 0.2);
        lit && isTop && change_ == Change::Page && !reduceMotion_ && u < 1.0F) {
      static constexpr Rgb kPip{160, 248, 255};
      const float side = to.w * 2.6F * ease::peak(u, 0.25F, 0.95F, 0.0F);
      fx(renderer, Fx::Glint, to.x + to.w * 0.5F, to.y + to.h * 0.5F, side, side,
         alpha * ease::peak(u, 0.0F, 0.88F, 0.0F), &kPip);
    }
  } else if (e.kind == "rank_medal") {
    int frame = e.frame;
    if (view.name == "high_scores") {
      const MenuTable* const t = table(tableId(view.table));
      const auto row = static_cast<std::size_t>(ordinal(e.id));
      const Info* const i = info(tableId(view.table));
      frame = i == nullptr || i->ranks.empty()            ? kTrophyFrame
              : t != nullptr && row < t->scores.size() ? std::min<int>(t->scores[row].rank, 6)
                                                       : 0;
    }
    drawCell(renderer, e.picture, frame, 8, 0, 1, to, alpha);
  } else if (e.kind == "animation_layer") {
    if (SDL_Texture* const art = picture(e.picture)) {
      // The trophy's star turns 14 degrees a second.
      const double turn = reduceMotion_ ? 0.0
                          : time_ * (e.id == "celebration_burst" ? 14.0
                                                                 : static_cast<double>(e.spin));
      if (view.name == "initials") {
        // The starburst opens behind the trophy.
        if (reduceMotion_) {
          alpha *= 0.65F;
        } else {
          const float u = std::clamp(static_cast<float>((onScreen - 0.12) / 0.44), 0.0F, 1.0F);
          alpha *= 0.92F * u;
          to = shrunk(to, 0.2F + 0.8F * ease::outBack(u, 1.3F));
        }
      }
      SDL_SetTextureBlendMode(art, SDL_BLENDMODE_ADD);
      SDL_SetTextureAlphaModFloat(art, alpha);
      renderPictureRotated(renderer, art, nullptr, &to, turn, nullptr, SDL_FLIP_NONE);
      SDL_SetTextureBlendMode(art, SDL_BLENDMODE_BLEND);
      SDL_SetTextureAlphaModFloat(art, 1.0F);
    }
  } else if (e.stem[3] > 0.0F) {
    // The pointer from a callout's plate down to its button, then the plate.
    const screen::Rect designed = fit_.map(e.rect);
    const float point = designed.w / std::max(1.0F, e.rect.w);
    const float x = to.x + to.w * 0.5F;
    const float from = to.y + to.h - 2.0F * point;
    const float end = fit_.map(screen::Rect{0.0F, e.stem[3], 0.0F, 0.0F}).y - 2.0F * point +
                      to.y - designed.y;
    if (end > from + 4.0F * point) {
      SDL_SetRenderDrawBlendMode(renderer, SDL_BLENDMODE_BLEND);
      SDL_SetRenderDrawColor(renderer, static_cast<Uint8>(e.stem[0]),
                             static_cast<Uint8>(e.stem[1]), static_cast<Uint8>(e.stem[2]),
                             static_cast<Uint8>(std::clamp(alpha, 0.0F, 1.0F) * 235.0F));
      const SDL_FRect line{x - 1.1F * point, from, 2.2F * point, end - from};
      SDL_RenderFillRect(renderer, &line);
      const float head = 4.5F * point;
      const int rows = std::max(1, static_cast<int>(head * 1.5F));
      for (int row = 0; row < rows; ++row) {
        const float half = head * (1.0F - static_cast<float>(row) / static_cast<float>(rows));
        const SDL_FRect slice{x - half, end - head + static_cast<float>(row), half * 2.0F, 1.0F};
        SDL_RenderFillRect(renderer, &slice);
      }
    }
    drawPicture(renderer, e.picture,
                slices_.contains(e.picture) ? to : fitted(picture(e.picture), to), alpha);
  } else if (!e.cut.empty()) {
    // A flipper zone's glow, left out where a button of its own wins the
    // touch (ui.json zoneCutoutRectsPt).
    std::vector<SDL_FRect> pieces{to};
    const screen::Rect designed = fit_.map(e.rect);
    for (const screen::Rect& r : e.cut) {
      const screen::Rect m = fit_.map(r);
      const SDL_FRect hole{m.x + to.x - designed.x, m.y + to.y - designed.y, m.w, m.h};
      std::vector<SDL_FRect> rest;
      for (const SDL_FRect& a : pieces) {
        const float left = std::max(a.x, hole.x);
        const float right = std::min(a.x + a.w, hole.x + hole.w);
        const float top = std::max(a.y, hole.y);
        const float bottom = std::min(a.y + a.h, hole.y + hole.h);
        if (left >= right || top >= bottom) {
          rest.push_back(a);
          continue;
        }
        for (const SDL_FRect& piece : {SDL_FRect{a.x, a.y, a.w, top - a.y},
                                      SDL_FRect{a.x, bottom, a.w, a.y + a.h - bottom},
                                      SDL_FRect{a.x, top, left - a.x, bottom - top},
                                      SDL_FRect{right, top, a.x + a.w - right, bottom - top}}) {
          if (piece.w > 0.0F && piece.h > 0.0F) {
            rest.push_back(piece);
          }
        }
      }
      pieces = std::move(rest);
    }
    for (const SDL_FRect& a : pieces) {
      const SDL_Rect clip{static_cast<int>(std::lround(a.x)), static_cast<int>(std::lround(a.y)),
                          static_cast<int>(std::lround(a.x + a.w) - std::lround(a.x)),
                          static_cast<int>(std::lround(a.y + a.h) - std::lround(a.y))};
      SDL_SetRenderClipRect(renderer, &clip);
      drawPicture(renderer, e.picture,
                  slices_.contains(e.picture) ? to : fitted(picture(e.picture), to), alpha);
    }
    SDL_SetRenderClipRect(renderer, nullptr);
  } else if (e.kind == "volume_meter") {
    drawPicture(renderer, e.picture, to, alpha);
    const float wide = e.inner[2] * to.w / 10.0F;
    for (int lamp = 0; lamp < 10; ++lamp) {
      const int frame = lamp >= model_.volume ? 0 : lamp >= 7 ? 2 : 1;
      drawCell(renderer, "volume_lamps.png", frame, 3, 0, 1,
               {to.x + e.inner[0] * to.w + (static_cast<float>(lamp) + 0.11F) * wide,
                to.y + e.inner[1] * to.h, wide * 0.78F, e.inner[3] * to.h},
               alpha);
    }
    drawVolumeLights(renderer,
                     {to.x + e.inner[0] * to.w, to.y + e.inner[1] * to.h, wide, e.inner[3] * to.h},
                     wide, alpha);
    const double since = time_ - volumeAt_;
    if (!reduceMotion_ && since < 0.16 && model_.volume > 0 && model_.volume > volumeFrom_) {
      // The lamp just lit swells and settles.
      const float pop =
          1.0F + 0.22F * std::sin(static_cast<float>(since / 0.16) * std::numbers::pi_v<float>);
      const int lamp = model_.volume - 1;
      drawCell(renderer, "volume_lamps.png", lamp >= 7 ? 2 : 1, 3, 0, 1,
               shrunk({to.x + e.inner[0] * to.w + (static_cast<float>(lamp) + 0.11F) * wide,
                       to.y + e.inner[1] * to.h, wide * 0.78F, e.inner[3] * to.h},
                      pop),
               alpha);
    }
  } else if (!e.picture.empty()) {
    // Framed pictures stretch; the others keep their shape.
    drawPicture(renderer, e.picture,
                slices_.contains(e.picture) ? to : fitted(picture(e.picture), to), alpha);
  }

  if (!e.frames.empty()) {
    const screen::Rect designed = fit_.map(e.rect);
    for (const pack::MenuFrame& f : e.frames) {
      const screen::Rect m = fit_.map(f.rect);
      drawFrame(renderer, {m.x + to.x - designed.x, m.y + to.y - designed.y, m.w, m.h},
                f.width * fit_.scale, f.radius * fit_.scale,
                {static_cast<float>(f.colour[0]) / 255.0F, static_cast<float>(f.colour[1]) / 255.0F,
                 static_cast<float>(f.colour[2]) / 255.0F, f.opacity * alpha});
    }
  }

  // headerFadeIn, subtitleFadeIn and hintFadeIn (ui.json motion.celebrations).
  const auto fades = [this, onScreen](double from) {
    return easeOutCubic(ease::share(onScreen, reduceMotion_ ? 0.0 : from, 0.20));
  };
  for (std::size_t i = 0; i < e.texts.size(); ++i) {
    float shownAlpha = alpha;
    if (view.name == "game_over_pack" && e.id == "gameover_header" && i != 2) {
      shownAlpha *= fades(i < 2 ? 0.10 : 0.34);
    } else if (view.name == "initials" && e.id == "initials_header" && i == 0) {
      shownAlpha *= fades(0.14);
    } else if (view.name == "initials" && e.id == "initials_hint") {
      shownAlpha *= fades(0.62);
    }
    screen::Rect slot = e.texts[i].rect;
    // ui.json rankFreeLayoutRule: with no rank under it, the score stands in
    // the middle of its row.
    if (e.kind == "score_row" && i == 1 && !ranked(view)) {
      slot.y = e.rect.y + (e.rect.h - slot.h) * 0.5F;
    }
    SDL_FRect at = moved(slot);
    if (rise != 0.0F || size != 1.0F || (building && e.id == "title_logo")) {
      // Moving with its element.
      const screen::Rect r = e.texts[i].rect;
      at = {to.x + (r.x - e.rect.x) / e.rect.w * to.w, to.y + (r.y - e.rect.y) / e.rect.h * to.h,
            r.w / e.rect.w * to.w, r.h / e.rect.h * to.h};
    }
    pack::MenuText words_ = e.texts[i];
    float grow = 1.0F;
    if (e.kind == "initials_slot") {
      // The design's colours: its first slot's for the letter being chosen,
      // the others' for the rest.
      const bool active = static_cast<std::size_t>(ordinal(e.id)) == entry_.cursor();
      if (const pack::MenuElement* const like =
              element(page(view.name), active ? "initials_slot_0" : "initials_slot_1");
          like != nullptr && !like->texts.empty()) {
        words_.colour = like->texts.front().colour;
      }
    } else if (e.id == "gameover_header" && i == 2 && !reduceMotion_ && fromInitials_) {
      // lockInPulseFromInitials.
      const float u = ease::share(onScreen, 0.0, 0.20);
      if (u < 1.0F) {
        grow = 1.0F + 0.08F * std::sin(easeOutCubic(u) * std::numbers::pi_v<float>);
        at = shrunk(at, grow);
      }
    } else if (e.id == "gameover_header" && i == 2 && !reduceMotion_ && model_.newBest) {
      const float u = ease::share(onScreen, 0.72, 0.22);
      if (u > 0.0F && u < 1.0F) {
        grow = 1.0F + 0.12F * std::sin(u * std::numbers::pi_v<float>);
        at = shrunk(at, grow);
      }
    } else if (e.id == "initials_header" && i == 1 && !reduceMotion_) {
      // The count lands with a punch.
      const double u = (onScreen - kCountUntil) / kPunchSeconds;
      if (u > 0.0 && u < 1.0) {
        grow = 1.0F + kPunch * std::sin(static_cast<float>(u) * std::numbers::pi_v<float>);
        at = shrunk(at, grow);
      }
    }
    if (!e.sayOn.empty() && enabled(view, e)) {
      words_.colour = e.colourOn;
    }
    write(renderer, words(view, e, i), words_, at, scale * grow, shownAlpha);
  }
  if (e.id == "title_logo") {
    drawLogoLights(renderer, to, alpha);
  }
  drawCheer(renderer, view, e, to, alpha, false);
  if (e.id == "table_meta_bar" && isTop) {
    drawFlourish(renderer, to, alpha);
  }
  if (e.kind == "tab" && isTop &&
      (e.action.type == "switch_about_tab" ? e.action.target == view.name
                                           : e.action.table == tableId(view.table))) {
    drawTabGlow(renderer, to, alpha);
  }
  if (isTop && keyboard_ && focus_ == index) {
    SDL_FRect mark = to;
    if (!reduceMotion_ && time_ - focusAt_ < kGlide) {
      const float u = easeOutCubic(static_cast<float>((time_ - focusAt_) / kGlide));
      mark = {std::lerp(focusFrom_.x, to.x, u), std::lerp(focusFrom_.y, to.y, u),
              std::lerp(focusFrom_.w, to.w, u), std::lerp(focusFrom_.h, to.h, u)};
    }
    // Where another button is close on the left, the ball stands above.
    bool row = false;
    if (const pack::MenuPage* const p = page(view.name)) {
      for (const int other : focusable()) {
        const pack::MenuElement& o = p->elements[static_cast<std::size_t>(other)];
        if (other == index) {
          continue;
        }
        const screen::Rect a = fit_.map(place(view, o, o.rect));
        const float gap = to.x - (a.x + a.w);
        row = row || (gap > -1.0F && gap <= kRowNeighbour * fit_.scale && a.y < to.y + to.h &&
                      to.y < a.y + a.h);
      }
    }
    drawFocus(renderer, mark, alpha, row);
  }
}

void Menus::drawView(SDL_Renderer* renderer, const View& view, const Xform& how,
                     bool isTop) const {
  const pack::MenuPage* const p = page(view.name);
  if (p == nullptr) {
    return;
  }
  const bool strip = tableCount() >= 5 && p->tabs.window.w > 0.0F;
  const auto draw = [&](bool tabs, const Xform& as) {
    for (std::size_t i = 0; i < p->elements.size(); ++i) {
      const pack::MenuElement& e = p->elements[i];
      if ((strip && e.kind == "tab" && !e.action.table.empty()) != tabs) {
        continue;
      }
      // What every one of ABOUT's tabs has stays put as they change.
      const bool frame = e.kind == "backdrop" || e.kind == "dim_veil" || e.kind == "cabinet" ||
                         e.kind == "tab" || e.id == "btn_close";
      if (frame && as.contentOnly) {
        continue;
      }
      Xform mine = as;
      if (!frame) {
        mine.dx += as.contentDx;
        mine.alpha *= as.contentAlpha;
      }
      drawElement(renderer, view, e, static_cast<int>(i), mine, isTop);
    }
  };
  draw(false, how);
  if (!strip) {
    return;
  }
  // The window the tabs scroll in, fading over its 18 points at each end, in
  // six steps.
  constexpr int kSteps = 6;
  const screen::Rect w = fit_.map(p->tabs.window);
  const float fade = p->tabs.fade * fit_.scale;
  const float step = fade / kSteps;
  for (int band = -kSteps; band <= kSteps; ++band) {
    float left = w.x + fade;
    float wide = w.w - 2.0F * fade;
    Xform faded = how;
    if (band != 0) {
      const int k = std::abs(band) - 1;  // From the outer edge.
      left = band < 0 ? w.x + static_cast<float>(k) * step
                      : w.x + w.w - static_cast<float>(k + 1) * step;
      wide = step;
      faded.alpha *= (static_cast<float>(k) + 0.5F) / kSteps;
    }
    const int from = static_cast<int>(std::lround(left));
    const SDL_Rect clip{from, static_cast<int>(w.y),
                        static_cast<int>(std::lround(left + wide)) - from,
                        static_cast<int>(std::ceil(w.h))};
    SDL_SetRenderClipRect(renderer, &clip);
    draw(true, faded);
    SDL_SetRenderClipRect(renderer, nullptr);
  }
}

double Menus::changeSeconds() const noexcept {
  switch (change_) {
    case Change::Push:
      return reduceMotion_ ? 0.15 : kPush;
    case Change::Pop:
    case Change::Fade:
      return reduceMotion_ ? 0.15 : kPop;
    case Change::Dialog:
      return reduceMotion_ ? 0.12 : kDialogOpen;
    case Change::DialogClose:
      if (!leaving_.empty() && leaving_.back().name == "touch_guide") {
        return reduceMotion_ ? kGuideDismissCalm : kGuideDismiss;
      }
      return reduceMotion_ ? kDialogCloseCalm : kDialogClose;
    case Change::Pause:
      return reduceMotion_ ? 0.12 : kPauseOpen;
    case Change::Endgame:
      return reduceMotion_ ? 0.18 : kEndgame;
    case Change::Tab:
      return reduceMotion_ ? kTabSwitchCalm : kTabSwitch;
    case Change::Page:
      return reduceMotion_ ? kTabSwitchCalm : kPageTurn;
    case Change::Handover:
      return reduceMotion_ ? 0.14 : kHandover;
    case Change::Leave:
      if (!stack_.empty() && stack_.back().name == "touch_guide") {
        return reduceMotion_ ? kGuideDismissCalm : kGuideDismiss;
      }
      if (!stack_.empty() && pausing(stack_.front().name)) {
        return reduceMotion_ ? kPauseCloseCalm : kPauseClose;
      }
      return reduceMotion_ ? kDialogCloseCalm : kDialogClose;
    case Change::None:
      break;
  }
  return 0.0;
}

void Menus::render(SDL_Renderer* renderer) const {
  if (stack_.empty()) {
    return;
  }
  // A dialog is drawn over the screen that opened it.
  const auto base = [](const std::vector<View>& s) {
    return s.size() > 1 && s.back().name == kDialog ? s.size() - 2 : s.size() - 1;
  };
  const double seconds = changeSeconds();
  const float t = seconds > 0.0
                      ? std::clamp(static_cast<float>((time_ - changed_) / seconds), 0.0F, 1.0F)
                      : 1.0F;
  // A screen on its way out: it fades and draws back a little.
  const auto closing = [this, t](float shrink) {
    Xform out;
    out.alpha = 1.0F - (reduceMotion_ ? t : easeInCubic(t));
    if (!reduceMotion_) {
      out.grow = 1.0F - shrink * easeInCubic(t);
    }
    return out;
  };
  // The touch guide asked for from the main page has a table behind it.
  if (top().name == "touch_guide" && noLiveTable()) {
    drawSnapshot(renderer, 1.0F);
  }
  const auto whole = [&](const std::vector<View>& s, const Xform& how, bool live) {
    for (std::size_t i = base(s); i < s.size(); ++i) {
      drawView(renderer, s[i], how, live && i + 1 == s.size());
    }
  };
  // touch_guide_dismiss: it fades and comes a little nearer.
  const auto lifting = [this, t] {
    Xform out;
    out.alpha = 1.0F - (reduceMotion_ ? t : easeOutCubic(t));
    out.grow = reduceMotion_ ? 1.0F : 1.0F + 0.03F * easeOutCubic(t);
    return out;
  };
  if (change_ == Change::Leave) {
    const bool paused = pausing(stack_.front().name);
    whole(stack_,
          top().name == "touch_guide" ? lifting()
                                      : closing(paused ? kPauseShrink : kDialogShrink),
          true);
  } else if (change_ == Change::DialogClose && t < 1.0F && !leaving_.empty()) {
    // The page behind stays as it is.
    whole(stack_, Xform{}, true);
    if (leaving_.back().name == "touch_guide" && noLiveTable()) {
      drawSnapshot(renderer, lifting().alpha);  // The table goes with it.
    }
    drawView(renderer, leaving_.back(),
             leaving_.back().name == "touch_guide" ? lifting() : closing(kDialogShrink), false);
  } else if (change_ == Change::Page && t < 1.0F && !leaving_.empty()) {
    const float eased = easeOutCubic(t);
    const float way = reduceMotion_ ? 0.0F : static_cast<float>(pageWay_) * kPageSlide;
    Xform in;
    in.pageAlpha = eased;
    in.pageDx = way * (1.0F - eased);
    Xform out;
    out.pageAlpha = 1.0F - eased;
    out.pageDx = -way * eased;
    out.pagedOnly = true;
    whole(stack_, in, true);
    drawView(renderer, leaving_.back(), out, false);
  } else if (change_ == Change::Handover && t < 1.0F && !leaving_.empty()) {
    const auto since = time_ - changed_;
    const float gone = reduceMotion_ ? easeOutCubic(t) : easeOutCubic(ease::share(since, 0.0, 0.16));
    const float come = reduceMotion_ ? gone : easeOutCubic(ease::share(since, 0.04, 0.18));
    Xform in;
    in.contentAlpha = come;
    in.contentDx = reduceMotion_ ? 0.0F : kPageSlide * (1.0F - come);
    Xform out;
    out.contentAlpha = 1.0F - gone;
    out.contentDx = reduceMotion_ ? 0.0F : -kPageSlide * gone;
    out.contentOnly = true;
    whole(stack_, in, true);
    drawView(renderer, leaving_.back(), out, false);
  } else if (change_ == Change::Tab && t < 1.0F && !leaving_.empty()) {
    const float eased = easeOutCubic(t);
    // The old content goes as the new one comes, both the way the tabs lie.
    const float way = reduceMotion_ ? 0.0F : static_cast<float>(tabWay_) * kTabSlide;
    Xform in;
    in.contentAlpha = eased;
    in.contentDx = way * (1.0F - eased);
    Xform out;
    out.contentAlpha = 1.0F - eased;
    out.contentDx = -way * eased;
    out.contentOnly = true;
    whole(stack_, in, true);
    drawView(renderer, leaving_.back(), out, false);
  } else {
    Xform in;
    if (t < 1.0F) {
      const float eased = easeOutCubic(t);
      in.alpha = eased;
      Xform out;
      out.alpha = 1.0F - eased;
      if (!reduceMotion_) {
        if (change_ == Change::Push || change_ == Change::Pop) {
          const float way = change_ == Change::Push ? 1.0F : -1.0F;
          in.dx = 36.0F * way * (1.0F - eased);
          out.dx = -36.0F * way * eased;
        } else if (change_ == Change::Dialog) {
          in.grow = 0.92F + 0.08F * ease::outBack(t, 1.35F);
        } else if (change_ == Change::Pause) {
          in.grow = 0.95F + 0.05F * ease::outBack(t, 1.25F);
        } else if (change_ == Change::Endgame) {
          const float over = ease::outBack(t, kEndgameOver);
          in.grow = 0.94F + 0.06F * over;
          in.dy = kEndgameRise * (1.0F - over);
          in.alpha = std::clamp(over, 0.0F, 1.0F);
        }
      }
      if (!leaving_.empty() && change_ != Change::Dialog) {
        for (std::size_t i = base(leaving_); i < leaving_.size(); ++i) {
          drawView(renderer, leaving_[i], out, false);
        }
      }
    }
    for (std::size_t i = base(stack_); i < stack_.size(); ++i) {
      const bool top = i + 1 == stack_.size();
      const bool held = change_ == Change::Dialog && !top;
      drawView(renderer, stack_[i], held ? Xform{} : in, top);
    }
  }
  drawDialogFlare(renderer);
  drawConfetti(renderer);
  drawRing(renderer);
  drawToast(renderer);
}

// button_press.ringFx: it outlasts the press's squash, and the screen if the
// press opened another.
void Menus::drawRing(SDL_Renderer* renderer) const {
  // table_launch.button_actuate: the table's colour, about the button pressed.
  if (actuate_ >= 0.0F && actuate_ < 1.0F) {
    const float out = ease::outExpo(actuate_);
    const float side = pressedFrame_.h * 2.2F * std::lerp(0.45F, 1.85F, out);
    const auto colours = theme(selected());
    fx(renderer, Fx::Ring, pressedFrame_.x + pressedFrame_.w * 0.5F,
       pressedFrame_.y + pressedFrame_.h * 0.5F, side, side, 0.95F * (1.0F - out),
       colours.data());
  }
  const double since = time_ - ringAt_;
  if (reduceMotion_ || since >= kRingSeconds) {
    return;
  }
  // easeOutExpo, to the very end. 1.65 of the button's height at scale 1.
  const float u = ease::outExpo(static_cast<float>(since / kRingSeconds));
  const float side = pressedFrame_.h * 1.65F * (0.4F + 0.9F * u);
  static constexpr Rgb kRing{110, 245, 255};
  fx(renderer, Fx::Ring, pressedFrame_.x + pressedFrame_.w * 0.5F,
     pressedFrame_.y + pressedFrame_.h * 0.5F, side, side, 0.8F * (1.0F - u), &kRing);
}

void Menus::drawToast(SDL_Renderer* renderer) const {
  const pack::MenuPage* const p = page("toast_banner");
  const double since = time_ - toastAt_;
  const double in = reduceMotion_ ? kToastCalm : kToastIn;
  const double out = reduceMotion_ ? kToastCalm : kToastOut;
  if (p == nullptr || since >= in + kToastHold + out) {
    return;
  }
  float alpha = 1.0F;
  float rise = 0.0F;
  if (since < in) {
    alpha = easeOutCubic(static_cast<float>(since / in));
    rise = 1.0F - alpha;
  } else if (since > in + kToastHold) {
    rise = easeOutCubic(static_cast<float>((since - in - kToastHold) / out));
    alpha = 1.0F - rise;
  }
  const float up = reduceMotion_ ? 0.0F : kToastRise * rise;
  for (const pack::MenuElement& e : p->elements) {
    const auto at = [&](const screen::Rect& r) {
      const screen::Rect m = fit_.map({r.x, r.y - up, r.w, r.h});
      return SDL_FRect{m.x, m.y, m.w, m.h};
    };
    drawPicture(renderer, e.picture, at(e.rect), alpha);
    for (const pack::MenuText& t : e.texts) {
      write(renderer, t.words, t, at(t.rect), fit_.scale, alpha);
    }
  }
}

void Menus::begin(Change change) {
  change_ = change;
  changed_ = time_;
  cheered_ = 0;
  tickAt_ = kTickFrom;
  if (!stack_.empty()) {
    stack_.back().shownAt = time_;
  }
  pressed_ = -1;
  hover_ = -1;
  squashed_ = -1;
  shaken_ = -1;
  focusAt_ = -10.0;
  armed_.clear();
  focusFirst();
  playMusic();
}

// True if there was a banner to take down.
bool Menus::dismissError() {
  if (model_.problem.empty()) {
    return false;
  }
  model_.problem.clear();
  arrange();
  return true;
}

// The design's arrangement of the table's controls on this screen, as play has
// it, and the guide's plates about them. A table the interface does not have
// (the classic one) keeps the designed page.
void Menus::buildGuide(const std::string& table) {
  guide_.reset();
  guideTable_ = table;
  const auto found = device_.pages.find(std::string_view("touch_guide"));
  if (idiom_ == screen::Idiom::Desktop || found == device_.pages.end()) {
    return;
  }
  const std::string skin = std::string(kInterface) + table + "/";
  const auto size = [this](const std::string& name) {
    const std::vector<std::uint8_t> bytes = assets_->loadBytes(name);
    return parsePngHeader(bytes.data(), bytes.size());
  };
  const auto flipper = size(skin + "ctrl_flip_left_normal.png");
  const auto panel = size(skin + "hud_panel.png");
  if (!flipper || !panel) {
    return;
  }
  const std::vector<std::uint8_t> bytes = assets_->loadBytes(std::string(kInterface) + "ui.json");
  const auto design = pack::parseInterface(std::string(bytes.begin(), bytes.end()), table);
  if (!design) {
    return;
  }
  const pack::ArtShape art{
      static_cast<float>(flipper->height) / static_cast<float>(flipper->width),
      static_cast<float>(panel->width) / static_cast<float>(panel->height)};
  const pack::DesignScreen where =
      pack::arrange(*design, surface_, idiom_, SDL_IsTablet(), art);
  snapshot_.clear();
  if (noLiveTable()) {
    loadSnapshot(table, where);
  }
  pack::MenuPage built = pack::touchGuide(where, found->second);
  // Made in the window's points; menus are kept in the reference screen's, and
  // so it comes out on the window exactly as made.
  const float k = 1.0F / fit_.scale;
  const auto back = [this, k](screen::Rect& r) {
    r = {(r.x - fit_.x) * k, (r.y - fit_.y) * k, r.w * k, r.h * k};
  };
  for (pack::MenuElement& e : built.elements) {
    back(e.rect);
    back(e.touch);
    for (pack::MenuText& t : e.texts) {
      back(t.rect);
      t.size *= k;
      t.lineHeight *= k;
    }
    for (pack::MenuFrame& f : e.frames) {
      back(f.rect);
      f.width *= k;
      f.radius *= k;
    }
    if (e.stem[3] > 0.0F) {
      e.stem[3] = (e.stem[3] - fit_.y) * k;
    }
  }
  guide_ = std::move(built);
}

void Menus::show(std::string_view name) {
  if (name == "touch_guide") {
    buildGuide(model_.active);
  }
  problemAt_ = time_;
  leaving_ = stack_;
  stack_.assign(1, View{mainPage(name) ? mainName() : std::string(name), 0, 0});
  if (name == "touch_guide") {
    snapshot_.clear();  // There is a table being played behind it.
  }
  if (name == "initials") {
    entry_ = InitialsEntry(model_.initials);
  }
  overCues_ = 0;
  fromInitials_ =
      name == "game_over_pack" && !leaving_.empty() && leaving_.back().name == "initials";
  if (name == "touch_guide") {
    // It comes over the table: the page it was chosen from is gone, and must
    // not show through the curtain as it opens.
    leaving_.clear();
  }
  begin(name == kSavedNotice                             ? Change::Dialog
        : pausing(name)                                  ? Change::Pause
        : name == "game_over_pack" && !leaving_.empty() && leaving_.back().name == "initials"
            ? Change::Handover
        : name == "game_over_pack" || name == "initials" ? Change::Endgame
                                                         : Change::Fade);
  if (name == "table_select") {
    selectDue_ = !heard_;
    if (tableCount() > 1) {
      speak("vo_select_table");
    }
  } else if (pausing(name)) {
    sound("pause_open");
  } else if (name == "game_over_pack") {
    sound("game_over_curtain");
    speak("vo_game_over");
  }
}

void Menus::showTitle(bool launch) {
  leaving_ = stack_;
  select(model_.lastPlayed);
  stack_.assign(1, View{mainName(), 0, 0});
  begin(Change::Fade);
  if (launch) {
    leaving_.clear();
    changed_ = -10.0;
    introCues_ = 0;
    introAt_ = time_;
    introDue_ = !heard_;
  }
}

double Menus::introTime() const noexcept {
  return introDue_ ? 0.0 : time_ - introAt_;
}

bool Menus::introducing() const noexcept {
  return !stack_.empty() && mainPage(top().name) &&
         introTime() < (reduceMotion_ ? kIntroCalm : kIntroReady);
}

void Menus::hide() {
  stack_.clear();
  toastAt_ = -10.0;
  ringAt_ = -10.0;
  change_ = Change::None;
  leaving_.clear();
  armed_.clear();
  pressed_ = -1;
  hover_ = -1;
  playMusic();
}

void Menus::leave() {
  if (stack_.empty()) {
    return;
  }
  change_ = Change::Leave;
  changed_ = time_;
  pressed_ = -1;
  hover_ = -1;
  armed_.clear();
}

void Menus::playBall() { speak("vo_play_ball"); }

void Menus::setFocus(int index) {
  const pack::MenuPage* const p = stack_.empty() ? nullptr : page(top().name);
  if (p != nullptr && focus_ >= 0 && focus_ < static_cast<int>(p->elements.size()) &&
      index != focus_) {
    const pack::MenuElement& from = p->elements[static_cast<std::size_t>(focus_)];
    focusFrom_ = fit_.map(place(top(), from, from.rect));
    focusAt_ = time_;
  }
  focus_ = index;
}

void Menus::bump(int index) {
  shaken_ = index;
  shakenAt_ = time_;
}

void Menus::bump(std::string_view action, int delta) {
  const pack::MenuPage* const p = stack_.empty() ? nullptr : page(top().name);
  for (std::size_t i = 0; p != nullptr && i < p->elements.size(); ++i) {
    const pack::MenuElement& e = p->elements[i];
    if (e.action.type == action && e.action.delta == delta && e.kind != "table_card_preview") {
      bump(static_cast<int>(i));
    }
  }
}

void Menus::push(View view, Change change) {
  leaving_ = stack_;
  stack_.push_back(std::move(view));
  begin(change);
}

void Menus::pop(Change change) {
  if (stack_.size() < 2) {
    return;
  }
  leaving_ = stack_;
  stack_.pop_back();
  // A screen come back to has had its entrance, and its guard.
  const double shown = stack_.back().shownAt;
  begin(change);
  stack_.back().shownAt = shown;
}

void Menus::replace(View view, Change change) {
  leaving_ = stack_;
  stack_.back() = std::move(view);
  begin(change);
}

std::vector<int> Menus::focusable() const {
  std::vector<int> out;
  const pack::MenuPage* const p = stack_.empty() ? nullptr : page(top().name);
  if (p == nullptr) {
    return out;
  }
  for (std::size_t i = 0; i < p->elements.size(); ++i) {
    const pack::MenuElement& e = p->elements[i];
    if (e.order >= 0 && pressable(top(), e)) {
      out.push_back(static_cast<int>(i));
    }
  }
  std::ranges::stable_sort(out, {}, [p](int i) {
    return p->elements[static_cast<std::size_t>(i)].order;
  });
  return out;
}

void Menus::focusFirst() {
  const std::vector<int> all = focusable();
  focus_ = naming()        ? indexOf("btn_ok")
           : all.empty()   ? -1
                           : all.front();
}

int Menus::indexOf(std::string_view id) const {
  const pack::MenuElement* const e = element(id);
  return e == nullptr ? -1 : static_cast<int>(e - page(top().name)->elements.data());
}

bool Menus::naming() const noexcept { return !stack_.empty() && top().name == "initials"; }

// The initials screen's keys (menuKeyboardMap, and its own hint): letters
// type themselves, Left and Right move between them, Up and Down step one,
// Enter and Escape are done.
MenuResult Menus::typed(const SDL_KeyboardEvent& event) {
  const SDL_Keycode k = event.key;
  // The last ball drains with fingers still on the keys.
  if (guarded() || (event.mod & (SDL_KMOD_CTRL | SDL_KMOD_GUI | SDL_KMOD_ALT)) != 0) {
    return {};
  }
  hover_ = -1;
  if (k == SDLK_TAB) {
    keyboard_ = true;
    moveFocus((event.mod & SDL_KMOD_SHIFT) != 0 ? -1 : 1);
    const pack::MenuElement& e = page(top().name)->elements[static_cast<std::size_t>(focus_)];
    if (e.kind == "initials_slot") {
      entry_.select(static_cast<std::size_t>(ordinal(e.id)));
    }
    return {};
  }
  if (k == SDLK_RETURN || k == SDLK_KP_ENTER || k == SDLK_ESCAPE) {
    if (event.repeat) {
      return {};
    }
    // Enter on an arrow the player tabbed to presses it.
    if (k != SDLK_ESCAPE && keyboard_ && focus_ >= 0 &&
        page(top().name)->elements[static_cast<std::size_t>(focus_)].id.starts_with(
            "btn_letter_")) {
      return press(focus_);
    }
    return press(indexOf("btn_ok"));
  }
  // Letters are matched by what the key types, so they follow the layout.
  if (k >= SDLK_A && k <= SDLK_Z) {
    if (event.repeat) {
      return {};
    }
    entry_.type(static_cast<char>('A' + static_cast<int>(k - SDLK_A)));
  } else if (k == SDLK_UP) {
    entry_.next();
  } else if (k == SDLK_DOWN) {
    entry_.previous();
  } else if (k == SDLK_LEFT || k == SDLK_BACKSPACE) {
    entry_.left();
  } else if (k == SDLK_RIGHT) {
    entry_.right();
  } else {
    return {};
  }
  keyboard_ = true;
  setFocus(indexOf("btn_ok"));
  sound("initials_step");
  return {};
}

void Menus::celebrate() {
  const double since = shownFor();
  if (cheered_ == 0) {
    cheered_ = 1;
    sound("new_high_score");
  }
  if (cheered_ == 1 && since >= 0.18) {
    cheered_ = 2;
    speak("vo_new_high_score");
  }
  while (!reduceMotion_ && tickAt_ <= since && tickAt_ < kTickUntil) {
    sound("initials_step", 1.0F, kTickGain);
    tickAt_ += kTickEvery;
  }
  if (cheered_ == 2 && since >= kCountUntil) {
    cheered_ = 3;
    sound("initials_lock");
  }
}

void Menus::moveFocus(int by) {
  const std::vector<int> all = focusable();
  if (all.empty()) {
    return;
  }
  const auto at = std::ranges::find(all, focus_);
  const int n = static_cast<int>(all.size());
  const int now = at == all.end() ? 0 : static_cast<int>(at - all.begin());
  setFocus(all[static_cast<std::size_t>((now + by + n) % n)]);
  armed_.clear();
  sound("focus_move");
}

bool Menus::step(int delta) {
  const int next = carousel_ + delta;
  if (tableCount() < 2 || (tableCount() == 2 && (next < 0 || next > 1))) {
    sound("disabled_bump");
    bump("carousel_step", delta);
    return false;
  }
  // From wherever the cards are, the spring takes them to their new places.
  settleFrom_ = carouselOffset() + static_cast<float>(delta) * carouselSpacing();
  settledAt_ = time_;
  swiping_ = false;
  carousel_ = (carousel_ + delta + tableCount()) % tableCount();
  turnedAt_ = flourishAt_ = time_;
  flourishWay_ = delta;
  armed_.clear();
  model_.problem.clear();
  arrange();
  sound("table_switch");
  speak("vo_table_" + selected());
  return true;
}

const pack::MenuElement* Menus::element(std::string_view id) const {
  return element(stack_.empty() ? nullptr : page(top().name), id);
}

const pack::MenuElement* Menus::element(const pack::MenuPage* p, std::string_view id) {
  if (p == nullptr) {
    return nullptr;
  }
  const auto it = std::ranges::find(p->elements, id, &pack::MenuElement::id);
  return it == p->elements.end() ? nullptr : &*it;
}

MenuResult Menus::endSwipe(float x) {
  const pack::MenuElement* const hero = element("card_hero");
  const double took = time_ - lastAt_;
  const float speed =
      took > 0.0 ? (x - lastX_) / static_cast<float>(took) / fit_.scale : 0.0F;
  settleFrom_ = drag_;
  settledAt_ = time_;
  swiping_ = false;
  if (hero == nullptr) {
    return {};
  }
  const bool far = std::abs(drag_) >= hero->rect.w * fit_.scale * kSwipeShare;
  const bool flicked = std::abs(speed) >= kFlick && speed * drag_ > 0.0F;
  if ((!far && !flicked) || !step(drag_ < 0.0F ? 1 : -1)) {
    return {};
  }
  return {MenuCommand::Tick, {}};
}

void Menus::turn(int delta) {
  View& view = stack_.back();
  const int next = view.page + delta;
  if (next < 0 || next >= pageCount(view)) {
    sound("disabled_bump");
    bump(view.name == "how_to_play" ? "howto_page_step" : "licence_page_step", delta);
    return;
  }
  leaving_ = stack_;
  view.page = next;
  change_ = Change::Page;
  changed_ = time_;
  pageWay_ = delta;
  sound("page_turn");
}

void Menus::tab(int index) {
  const int n = tableCount();
  if (n == 0) {
    return;
  }
  if (const int which = ((index % n) + n) % n; which != stack_.back().table) {
    leaving_ = stack_;
    tabWay_ = which > stack_.back().table ? 1 : -1;
    stack_.back().table = which;
    stack_.back().page = 0;
    change_ = Change::Tab;
    changed_ = tabAt_ = time_;
  }
  sound("page_turn");
}

// Taps still coming from play do not dismiss the end of a game.
bool Menus::guarded() const noexcept {
  if (naming()) {
    return shownFor() < (reduceMotion_ ? kInitialsGuardCalm : kInitialsGuard);
  }
  return !stack_.empty() && top().name == "game_over_pack" &&
         shownFor() < (reduceMotion_ ? kGameOverGuardCalm : kGameOverGuard);
}

MenuResult Menus::back() {
  if (stack_.empty() || guarded()) {
    return {};
  }
  const std::string name = top().name;
  if (stack_.size() > 1) {
    sound("back_close");
    // touch_guide_dismiss fades it as a dialog closes.
    pop(name == kDialog || name == "touch_guide" ? Change::DialogClose : Change::Pop);
    return {};
  }
  if (pausing(name)) {
    sound("pause_resume");
    return {MenuCommand::Resume, {}};
  }
  if (name == "game_over_pack") {
    return {MenuCommand::Tables, {}};
  }
  if (name == kSavedNotice) {
    sound("back_close");
    return {MenuCommand::NoticeSeen, {}};
  }
  if (name == "touch_guide") {
    sound("button_confirm");
    return {MenuCommand::GuideSeen, {}};
  }
  return {};
}

int Menus::current() const {
  // The table of the game behind, else the one the list is turned to.
  if (!stack_.empty() &&
      (pausing(stack_.front().name) || stack_.front().name == "game_over_pack" ||
       stack_.front().name == "initials")) {
    for (int i = 0; i < tableCount(); ++i) {
      if (tableId(i) == model_.active) {
        return i;
      }
    }
  }
  return carousel_;
}

// A press that starts a table has the curtain's ring, not the button's.
MenuResult Menus::press(int index) {
  MenuResult out = pressed(index);
  if (out.command == MenuCommand::PlayTable || out.command == MenuCommand::NewTable ||
      out.command == MenuCommand::PlayAgain) {
    ringAt_ = -10.0;
  }
  return out;
}

MenuResult Menus::pressed(int index) {
  if (stack_.empty() || index < 0 || leaving() || introDue_) {
    return {};
  }
  const View view = top();
  const pack::MenuPage* const p = page(view.name);
  if (p == nullptr || index >= static_cast<int>(p->elements.size())) {
    return {};
  }
  if (guarded()) {
    return {};
  }
  const pack::MenuElement& e = p->elements[static_cast<std::size_t>(index)];
  if (!pressable(view, e)) {
    return {};
  }
  if (!enabled(view, e)) {
    sound("disabled_bump");
    bump(index);
    return {};
  }
  const pack::MenuAction& a = e.action;
  pressedFrame_ = fit_.map(place(view, e, e.rect));
  squashed_ = index;
  pressedAt_ = time_;
  ringAt_ = time_;
  if (a.type == "confirm_two_step") {
    if (armed_ != e.id) {
      armed_ = e.id;
      sound("warning_arm");
      return {};
    }
    armed_.clear();
    if (a.command == "reset_enabled_table_high_scores") {
      sound("reset_confirmed");
      toastAt_ = time_;
      return {MenuCommand::ResetScores, {}};
    }
    sound("button_confirm");
    if (e.id == "btn_new_game") {
      return {MenuCommand::NewGame, {}};
    }
    return {MenuCommand::MainMenu, {}};
  }
  armed_.clear();
  if (a.type == "initials_slot" || a.type == "initials_letter") {
    entry_.select(static_cast<std::size_t>(ordinal(e.id)));
    if (a.delta > 0) {
      entry_.next();
    } else if (a.delta < 0) {
      entry_.previous();
    }
    sound("initials_step");
    return {};
  }
  if (a.type == "commit_initials_and_open_game_over") {
    sound("initials_lock");
    return {MenuCommand::Initials, {}};
  }
  if (mainPage(view.name)) {
    // PLAY, CONTINUE and NEW GAME act on the table in the middle.
    const MenuTable* const t = table(selected());
    if (a.type == "resume_saved_table" || a.type == "start_table" ||
        (a.type == "confirm_replace_save_then_start" && (t == nullptr || !t->saved))) {
      sound("button_confirm");
      model_.problem.clear();
      return {MenuCommand::PlayTable, selected()};
    }
  }
  if (a.type == "dismiss_touch_guide_by_context") {
    return back();
  }
  if (a.type == "push_screen") {
    if (page(a.target) != nullptr) {
      sound("button_confirm");
      // The guide is of the controls of the table whose page asks for it.
      if (a.target == "touch_guide") {
        const int which = view.name == "how_to_play" ? view.table : current();
        buildGuide(tableId(which));
        push({a.target, which, 0}, Change::Push);
      } else {
        push({a.target, current(), 0}, Change::Push);
      }
    }
  } else if (a.type == "pop_to_caller" || a.type == "pop_to_caller_or_fallback") {
    return back();
  } else if (a.type == "switch_about_tab") {
    if (a.target != view.name) {
      sound("page_turn");
      // The tabs stand in the page's order.
      const auto shown = std::ranges::find_if(p->elements, [&view](const pack::MenuElement& t) {
        return t.action.type == "switch_about_tab" && t.action.target == view.name;
      });
      tabWay_ = shown - p->elements.begin() < index ? 1 : -1;
      replace({a.target, view.table, 0}, Change::Tab);
      tabAt_ = time_;
    }
  } else if (a.type == "select_scores_table" || a.type == "select_howto_table") {
    for (int i = 0; i < tableCount(); ++i) {
      if (tableId(i) == a.table) {
        tab(i);
      }
    }
  } else if (a.type == "howto_page_step" || a.type == "licence_page_step") {
    turn(a.delta);
  } else if (a.type == "carousel_step") {
    return {step(a.delta) ? MenuCommand::Tick : MenuCommand::None, {}};
  } else if (a.type == "tab_strip_step") {
    tab(view.table + a.delta);
  } else if (a.type == "play_or_resume_selected_table") {
    model_.problem.clear();
    return {MenuCommand::PlayTable, selected()};
  } else if (a.type == "confirm_replace_save_then_start") {
    sound("pause_open");
    push({std::string(kDialog), view.table, 0}, Change::Dialog);
  } else if (a.type == "dismiss_dialog" && view.name == kSavedNotice) {
    return back();
  } else if (a.type == "dismiss_dialog") {
    const bool confirmed = a.result == "confirm";
    sound(confirmed ? "button_confirm" : "back_close");
    pop(Change::DialogClose);
    if (confirmed) {
      return {MenuCommand::NewTable, selected()};
    }
  } else if (a.type == "toggle_setting") {
    const bool sounds = a.key == "soundEnabled";
    const bool tune = a.key == "musicEnabled";
    const bool now = sounds ? model_.sound : tune ? model_.music : model_.haptics;
    sound(now ? "toggle_off" : "toggle_on");
    return {sounds ? MenuCommand::Sound : tune ? MenuCommand::Music : MenuCommand::Haptics, {}};
  } else if (a.type == "adjust_volume") {
    // motion.control_feedback.volume_slider: the tick rises with the level.
    sound("volume_step", 0.88F + 0.28F * static_cast<float>(model_.volume + a.delta) / 10.0F);
    return {a.delta > 0 ? MenuCommand::VolumeUp : MenuCommand::VolumeDown, {}};
  } else if (a.type == "trigger_test_haptic") {
    return {MenuCommand::TestHaptics, {}};
  } else if (a.type == "resume_gameplay") {
    sound("pause_resume");
    return {MenuCommand::Resume, {}};
  } else if (a.type == "start_table") {
    return {MenuCommand::PlayAgain, {}};
  } else if (a.type == "navigate_root") {
    sound("button_confirm");
    return {a.target == "table_select" ? MenuCommand::Tables : MenuCommand::MainMenu, {}};
  } else if (a.type == "open_url") {
    sound("button_confirm");
    // The App has the only way out of the game (AppOptions::openLink).
    return {MenuCommand::PrivacyPolicy, {}};
  }
  return {};
}

int Menus::elementAt(float x, float y) const {
  const pack::MenuPage* const p = stack_.empty() ? nullptr : page(top().name);
  if (p == nullptr) {
    return -1;
  }
  const bool strip = tableCount() >= 5 && p->tabs.window.w > 0.0F;
  for (int i = static_cast<int>(p->elements.size()) - 1; i >= 0; --i) {
    const pack::MenuElement& e = p->elements[static_cast<std::size_t>(i)];
    // A tab scrolled out of the window is not there to be pressed.
    if (strip && e.kind == "tab" && !e.action.table.empty() &&
        !inside(fit_.map(p->tabs.window), x, y)) {
      continue;
    }
    // A veil that takes a tap takes it anywhere; so does the guide's prompt.
    if (pressable(top(), e) &&
        (e.kind == "dim_veil" || e.action.type == "dismiss_touch_guide_by_context" ||
         inside(fit_.map(place(top(), e, e.touch)), x, y))) {
      return i;
    }
  }
  return -1;
}

void Menus::pointerDown(float x, float y) {
  if (leaving()) {
    return;
  }
  keyboard_ = false;
  (void)dismissError();
  if (introducing()) {
    // Until the pictures are in there is no page to have touched, and its
    // intro has not begun to be skipped.
    if (!introDue_) {
      skipIntro();
    }
    pressed_ = -1;
    return;
  }
  pressed_ = elementAt(x, y);
  swiping_ = false;
  swipeable_ = false;
  downX_ = lastX_ = x;
  downY_ = y;
  lastAt_ = time_;
  drag_ = 0.0F;
  const pack::MenuElement* const hero = element("card_hero");
  const pack::MenuPage* const p = stack_.empty() ? nullptr : page(top().name);
  if (hero != nullptr && p != nullptr && mainPage(top().name) && tableCount() > 1) {
    const screen::Rect band = fit_.map(p->stage.h > 0.0F ? p->stage : hero->rect);
    // The arrows keep their own touches.
    const bool arrow =
        pressed_ >= 0 &&
        p->elements[static_cast<std::size_t>(pressed_)].action.type == "carousel_step";
    swipeable_ = !arrow && y >= band.y && y < band.y + band.h;
  }
}

void Menus::pointerMove(float x, float y) {
  if (swipeable_) {
    const float dx = x - downX_;
    const float dy = y - downY_;
    const float slop = kSwipeSlop * fit_.scale;
    if (!swiping_) {
      if (std::abs(dx) >= slop && std::abs(dx) > kAxisRatio * std::abs(dy)) {
        swiping_ = true;
        pressed_ = -1;
      } else if (std::abs(dy) >= slop && std::abs(dx) <= kAxisRatio * std::abs(dy)) {
        swipeable_ = false;  // Up or down first: not the carousel's to take.
      }
    }
    if (swiping_) {
      // Past the end of a list of two it gives only a little.
      const bool end = tableCount() == 2 && (carousel_ == 0 ? dx > 0.0F : dx < 0.0F);
      drag_ = end ? std::clamp(dx * kRubber, -kOverscroll * fit_.scale, kOverscroll * fit_.scale)
                  : dx;
      if (time_ - lastAt_ > 0.08) {
        lastX_ = x;
        lastAt_ = time_;
      }
    }
  }
  if (idiom_ == screen::Idiom::Desktop) {
    const int over = elementAt(x, y);
    if (over >= 0) {
      keyboard_ = false;
    }
    hover_ = over;
  }
}

MenuResult Menus::pointerUp(float x, float y, bool cancelled) {
  const int was = std::exchange(pressed_, -1);
  swipeable_ = false;
  if (swiping_) {
    if (cancelled) {
      settleFrom_ = drag_;
      settledAt_ = time_;
      swiping_ = false;
      return {};
    }
    return endSwipe(x);
  }
  if (cancelled || stack_.empty() || leaving()) {
    return {};
  }
  const int now = elementAt(x, y);
  if (was >= 0) {
    return now == was ? press(now) : MenuResult{};
  }
  // A tap on a card at the side brings it to the middle.
  if (now < 0 && mainPage(top().name)) {
    for (const auto& [id, way] : {std::pair{"card_prev", -1}, std::pair{"card_next", 1}}) {
      const pack::MenuElement* const c = element(id);
      const bool there = tableCount() > 2 ||
                         (tableCount() == 2 && carousel_ == (way < 0 ? 1 : 0));
      if (c != nullptr && there && inside(fit_.map(c->rect), x, y) &&
          inside(fit_.map(c->rect), downX_, downY_)) {
        return {step(way) ? MenuCommand::Tick : MenuCommand::None, {}};
      }
    }
  }
  // A tap beside the pause console goes back to the game.
  if (now < 0 && top().name == "pause_menu") {
    if (const pack::MenuPage* const p = page("pause_menu")) {
      for (const pack::MenuElement& e : p->elements) {
        if (e.kind == "cabinet" && !inside(fit_.map(e.rect), x, y)) {
          return back();
        }
      }
    }
  }
  return {};
}

MenuResult Menus::key(const SDL_KeyboardEvent& event) {
  if (!event.down || stack_.empty() || leaving()) {
    return {};
  }
  const SDL_Keycode k = event.key;
  if (introducing()) {
    // As for a touch: keys wait for the pictures.
    if (!introDue_) {
      skipIntro();
    }
    return {};
  }
  const std::string name = top().name;
  if (naming()) {
    return typed(event);
  }
  const bool confirm = k == SDLK_RETURN || k == SDLK_KP_ENTER;
  const bool pauseKey = k == SDLK_F3 || event.scancode == SDL_SCANCODE_P;
  if (name == "pause_interrupted") {
    return !event.repeat && (k == SDLK_ESCAPE || pauseKey || confirm) ? back() : MenuResult{};
  }
  // Nothing on the guide takes the focus: any of these dismisses it.
  if (name == "touch_guide") {
    return !event.repeat && (k == SDLK_ESCAPE || confirm || k == SDLK_SPACE) ? back()
                                                                             : MenuResult{};
  }
  // Escape only takes the error's banner down; any other key does that and
  // then what it does.
  if (dismissError() && k == SDLK_ESCAPE) {
    return {};
  }
  if (mainPage(name) && !event.repeat) {
    if (event.scancode == SDL_SCANCODE_T && tableCount() > 1) {
      // Round again from the last of two.
      const int way = tableCount() == 2 && carousel_ == 1 ? -1 : 1;
      return {step(way) ? MenuCommand::Tick : MenuCommand::None, {}};
    }
    if (k == SDLK_F2) {
      // CONTINUE where there is a saved game, PLAY where there is none.
      sound("button_confirm");
      return {MenuCommand::PlayTable, selected()};
    }
    if (k == SDLK_F1) {
      if (const pack::MenuPage* const p = page(name)) {
        const auto about = std::ranges::find(p->elements, "btn_about", &pack::MenuElement::id);
        if (about != p->elements.end()) {
          return press(static_cast<int>(about - p->elements.begin()));
        }
      }
    }
  }
  if (event.scancode == SDL_SCANCODE_M && !event.repeat) {
    return {MenuCommand::Sound, {}};
  }
  if (event.scancode == SDL_SCANCODE_N && !event.repeat) {
    return {MenuCommand::Music, {}};
  }
  if (!event.repeat &&
      (k == SDLK_ESCAPE || k == SDLK_BACKSPACE || (name == "pause_menu" && pauseKey))) {
    return back();
  }
  const bool sideways = k == SDLK_LEFT || k == SDLK_RIGHT;
  const bool arrow = sideways || k == SDLK_UP || k == SDLK_DOWN || k == SDLK_TAB;
  const bool select = confirm || k == SDLK_SPACE;
  const bool fresh = !keyboard_;
  if (arrow || select) {
    keyboard_ = true;
    hover_ = -1;
  }
  const int way = k == SDLK_LEFT ? -1 : 1;
  if (sideways && mainPage(name)) {
    return {step(way) ? MenuCommand::Tick : MenuCommand::None, {}};
  } else if (sideways && (name == "how_to_play" || name == "about_licences")) {
    turn(way);
  } else if (sideways && name == "settings") {
    const pack::MenuPage* const p = page(name);
    if (p != nullptr && focus_ >= 0) {
      const pack::MenuElement& e = p->elements[static_cast<std::size_t>(focus_)];
      if (e.kind == "toggle_switch" && !event.repeat) {
        const bool on = e.id == "toggle_sound"   ? model_.sound
                        : e.id == "toggle_music" ? model_.music
                                                 : model_.haptics;
        return on == (way > 0) ? MenuResult{} : press(focus_);
      }
      if (e.action.type == "adjust_volume") {
        for (std::size_t i = 0; i < p->elements.size(); ++i) {
          if (p->elements[i].action.type == "adjust_volume" && p->elements[i].action.delta == way) {
            return press(static_cast<int>(i));
          }
        }
      }
    }
    moveFocus(way);
  } else if ((k == SDLK_LEFTBRACKET || k == SDLK_RIGHTBRACKET) &&
             (name == "how_to_play" || name == "high_scores")) {
    tab(top().table + (k == SDLK_LEFTBRACKET ? -1 : 1));
  } else if (arrow) {
    // The first press only shows where the focus is.
    if (!fresh) {
      const bool back_ = k == SDLK_UP || k == SDLK_LEFT ||
                         (k == SDLK_TAB && (event.mod & SDL_KMOD_SHIFT) != 0);
      moveFocus(back_ ? -1 : 1);
    }
  } else if (select && !event.repeat) {
    return press(focus_);
  }
  return {};
}

// What VoiceOver says of a button: the design's words for it, filled in.
std::string Menus::spoken(const View& view, const pack::MenuElement& e) const {
  if (const auto armed = e.labels.find(std::string_view("confirm"));
      armed != e.labels.end() && armed_ == e.id) {
    return armed->second;
  }
  std::string label = tableCount() == 1 && !e.sayOne.empty() ? e.sayOne : e.say;
  if (!e.sayOn.empty() && enabled(view, e)) {
    label = e.sayOn;
  }
  const auto fill = [&label](std::string_view key, const std::string& value) {
    if (const auto at = label.find(key); at != std::string::npos) {
      label.replace(at, key.size(), value);
    }
  };
  const std::string& which = pausing(stack_.front().name) ||
                                     stack_.front().name == "game_over_pack" || naming()
                                 ? model_.active
                                 : selected();
  const Info* const i = info(which);
  const bool on = e.id.ends_with("sound")   ? model_.sound
                  : e.id.ends_with("music") ? model_.music
                                            : model_.haptics;
  const auto named = [this](const std::string& id) {
    const Info* const found = info(id);
    return found != nullptr ? found->title : id;
  };
  const MenuTable* const saved = table(model_.continued);
  fill("{lastPlayedTableTitle}", named(model_.lastPlayed));
  fill("{savedTableTitle}", named(model_.continued));
  fill("{savedBall}", std::to_string(saved != nullptr ? saved->ball : 0));
  fill("{tableTitle}", i != nullptr ? i->title : which);
  fill("{selectedTableTitle}", i != nullptr ? i->title : which);
  fill("{appVersion}", kGameVersion);
  const MenuTable* const shown = table(which);
  if (tableCount() == 1 && !e.saySaved.empty() && shown != nullptr && shown->saved) {
    label = e.saySaved;
    fill("{tableTitle}", i != nullptr ? i->title : which);
    fill("{savedBall}", std::to_string(shown->ball));
  }
  fill("{tagline}", i != nullptr ? i->tagline : std::string());
  fill("{bestScoreOrNoScore}", shown != nullptr && !shown->scores.empty()
                                   ? "BEST: " + grouped(shown->scores.front().score)
                                   : "NO HIGH SCORE YET");
  fill("{savedBallIfAny}", shown != nullptr && shown->saved
                               ? "SAVED GAME, BALL " + std::to_string(shown->ball)
                               : std::string("NO SAVED GAME"));
  fill("{activeIndex1Based}", std::to_string(current() + 1));
  fill("{tableCount}", std::to_string(tableCount()));
  if (e.id == "card_prev" || e.id == "card_next") {
    const std::string& beside = tableId(carousel_ + (e.id == "card_prev" ? -1 : 1));
    fill("{prevTableTitle}", named(beside));
    fill("{nextTableTitle}", named(beside));
  }
  fill("{ON_OR_OFF}", on ? "ON" : "OFF");
  static constexpr std::array<std::string_view, 3> kLetters{"{letter_1}", "{letter_2}",
                                                            "{letter_3}"};
  for (std::size_t n = 0; n < kLetters.size(); ++n) {
    fill(kLetters[n], std::string(1, entry_.letters()[n]));
  }
  fill("{volume}", std::to_string(model_.volume));
  return label.empty() && !e.texts.empty() ? words(view, e, 0) : label;
}

std::vector<Menus::Control> Menus::controls() const {
  std::vector<Control> out;
  const pack::MenuPage* const p = stack_.empty() ? nullptr : page(top().name);
  if (p == nullptr) {
    return out;
  }
  for (const pack::MenuElement& e : p->elements) {
    if (!listed(top(), e)) {
      continue;
    }
    out.push_back({spoken(top(), e), fit_.map(place(top(), e, e.touch))});
  }
  return out;
}

std::vector<std::string> Menus::written() const {
  std::vector<std::string> out;
  const pack::MenuPage* const p = stack_.empty() ? nullptr : page(top().name);
  if (p == nullptr) {
    return out;
  }
  for (const pack::MenuElement& e : p->elements) {
    if (!visible(top(), e)) {
      continue;
    }
    for (std::size_t slot = 0; slot < e.texts.size(); ++slot) {
      out.push_back(words(top(), e, slot));
    }
  }
  return out;
}

MenuResult Menus::activate(int index) {
  const pack::MenuPage* const p = stack_.empty() ? nullptr : page(top().name);
  if (p == nullptr) {
    return {};
  }
  int at = 0;
  for (std::size_t i = 0; i < p->elements.size(); ++i) {
    if (listed(top(), p->elements[i]) && at++ == index) {
      return press(static_cast<int>(i));
    }
  }
  return {};
}

bool Menus::animating() const noexcept {
  if (stack_.empty()) {
    return false;
  }
  if (leaving() || swiping_ || (naming() && shownFor() < kCountUntil + kPunchSeconds) ||
      time_ - settledAt_ < kSettle || time_ - changed_ < 0.4 ||
      time_ - turnedAt_ < kCrossfade || time_ - pressedAt_ < 0.25 ||
      time_ - toastAt_ < kToastIn + kToastHold + kToastOut || time_ - tabAt_ < 0.3 ||
      time_ - flourishAt_ < 0.4 || time_ - volumeAt_ < 0.25 || time_ - toggledAt_[0] < 0.35 ||
      time_ - toggledAt_[1] < 0.35 || time_ - toggledAt_[2] < 0.35 ||
      (!stack_.empty() && top().name == "game_over_pack" && shownFor() < 1.4)) {
    return true;
  }
  const std::string& name = stack_.back().name;
  if (mainPage(name) && (introTime() < kIntroWhole || !reduceMotion_)) {
    return true;
  }
  // The bulbs, the armed glow, the starburst and the focus.
  return !reduceMotion_ &&
         (name == "game_over_pack" || name == "initials" || !armed_.empty() || (keyboard_ && focus_ >= 0));
}

void Menus::sound(const std::string& name, float rate, float level) {
  const auto it = sounds_.find(name);
  if (!heard_ || !model_.sound || it == sounds_.end() || it->second.takes.empty()) {
    return;
  }
  Sfx& s = it->second;
  if (time_ - s.played < s.minInterval) {
    return;
  }
  s.played = time_;
  random_ = random_ * 1664525U + 1013904223U;
  // Never the take just played.
  const std::size_t n = s.takes.size();
  s.last = n < 2 ? 0 : (s.last + 1 + (random_ >> 16U) % (n - 1)) % n;
  const float spread = static_cast<float>((random_ >> 8U) % 2001U) / 1000.0F - 1.0F;
  (void)mixer_.play(s.takes[s.last], {.gain = s.gain * level,
                                      .pan = s.pan,
                                      .rate = rate * (1.0F + spread * s.jitter),
                                      .priority = s.priority,
                                      .duck = s.duck});
}

void Menus::speak(const std::string& name) {
  const auto it = sounds_.find(name);
  if (!heard_ || !model_.sound || it == sounds_.end() || it->second.takes.empty()) {
    return;
  }
  const Sfx& s = it->second;
  // One voice: the mixer gives it only to a greater number. A table's name
  // counts up, so the newest takes over from the one before; any other line
  // sits above every name of its priority, so that an equal one is dropped.
  const bool browsing = name.starts_with("vo_table_");
  spoken_ = (spoken_ + 1) % 900000;
  (void)mixer_.play(s.takes.front(), {.gain = s.gain,
                                      .priority = s.priority * 1000000 +
                                                  (browsing ? spoken_ : 999999),
                                      .callout = true,
                                      .duck = s.duck});
}

void Menus::playMusic() {
  if (!heard_) {
    return;
  }
  std::string want;
  for (auto it = stack_.rbegin(); it != stack_.rend(); ++it) {
    const pack::MenuPage* const p = page(it->name);
    if (p != nullptr && p->music != "inherit") {
      want = p->music == "none" ? std::string() : p->music;
      break;
    }
  }
  // The guide over a table is as quiet as the game it waits on; the music of
  // the launch comes in a quarter of a second after it.
  if (!stack_.empty() && stack_.front().name == "touch_guide") {
    want.clear();
  }
  if (!stack_.empty() && mainPage(stack_.front().name) && introTime() < 0.25) {
    return;
  }
  const bool quiet = !stack_.empty() && pausing(stack_.front().name);
  const std::string key = want + (quiet ? "/quiet" : "");
  if (key == song_) {
    return;
  }
  song_ = key;
  const auto it = sounds_.find(want);
  if (it == sounds_.end() || it->second.takes.empty()) {
    mixer_.setMusic(nullptr, 0.0F);
    return;
  }
  const Sfx& s = it->second;
  mixer_.setMusic(&s.takes.front(), s.gain * (quiet ? kPauseDuck : 1.0F), s.loopStart, s.loopEnd);
}

void Menus::update(double seconds, bool reduceMotion, const screen::Surface& surface) {
  time_ += std::clamp(seconds, 0.0, 0.1);
  if (time_ - problemAt_ >= kErrorSeconds) {
    (void)dismissError();
  }
  reduceMotion_ = reduceMotion;
  if (surface.width != surface_.width || surface.height != surface_.height ||
      surface.safeTop != surface_.safeTop || surface.safeBottom != surface_.safeBottom ||
      surface.safeLeft != surface_.safeLeft || surface.safeRight != surface_.safeRight) {
    surface_ = surface;
    // A fold or a turn may suit another reference screen better. Its pictures
    // are the same files.
    const pack::MenuReference next = pack::menuReference(surface, idiom_);
    if (next.name != reference_.name) {
      if (auto device = readDevice(*assets_, next.name)) {
        device_ = std::move(*device);
        reference_ = next;
        armed_.clear();
        pressed_ = -1;
        hover_ = -1;
        leaving_.clear();
        fitTabs();
        placeSolo();
        focusFirst();
      }
    }
    fit_ = pack::menuFit(surface_, reference_);
    if (guide_) {
      buildGuide(guideTable_);
    }
  }
  fitTabs();
  placeSolo();
  arrange();
  mixer_.setVolumes(model_.sound ? 1.0F : 0.0F, model_.music ? 1.0F : 0.0F);
  if (leaving() && time_ - changed_ >= changeSeconds()) {
    hide();
  }
  playMusic();
  if (naming()) {
    celebrate();
  }
  // Switches and lamps move from where they were last seen.
  const std::array<bool, 3> on{model_.sound, model_.music, model_.haptics};
  for (std::size_t i = 0; i < on.size(); ++i) {
    if (volumeSeen_ >= 0 && on[i] != toggleSeen_[i]) {
      toggledAt_[i] = time_;
    }
  }
  toggleSeen_ = on;
  if (model_.volume != volumeSeen_) {
    if (volumeSeen_ >= 0) {
      volumeFrom_ = volumeSeen_;
      volumeAt_ = time_;
    } else {
      volumeFrom_ = model_.volume;
    }
    volumeSeen_ = model_.volume;
  }
  if (!stack_.empty() && top().name == "game_over_pack") {
    if (overCues_ == 0 && shownFor() >= 0.64) {
      overCues_ = 1;
      if (model_.newBest) {
        sound("initials_lock", 1.0F, 0.72F);
      }
    }
    if (overCues_ == 1 && shownFor() >= 0.72) {
      overCues_ = 2;
      sound("page_turn", 1.0F, 0.45F);
    }
  }
  // The sounds of the launch, at their moments.
  if (heard_ && !stack_.empty() && mainPage(top().name) && introTime() < 1.0) {
    struct Cue {
      double at;
      const char* name;
      bool voice;
    };
    static constexpr std::array<Cue, 2> kCues{
        {{0.0, "title_intro", false}, {0.30, "vo_multiball_academy", true}}};
    while (introCues_ < static_cast<int>(kCues.size()) &&
           introTime() >= kCues[static_cast<std::size_t>(introCues_)].at) {
      const Cue& cue = kCues[static_cast<std::size_t>(introCues_++)];
      if (cue.voice) {
        speak(cue.name);
      } else if (!reduceMotion_) {
        sound(cue.name);
      }
    }
  }
}

}  // namespace pinball
