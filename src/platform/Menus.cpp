#include "platform/Menus.hpp"

#include <algorithm>
#include <cmath>
#include <numbers>
#include <utility>

#include "core/Version.hpp"
#include "core/pack/Json.hpp"
#include "core/pack/Wav.hpp"
#include "platform/About.hpp"
#include "platform/PackSkin.hpp"

namespace pinball {

namespace {

constexpr std::string_view kShared = "tables/menu/";
constexpr std::string_view kFonts = "tables/interface/";
constexpr std::string_view kClassic = "flight_academy";
constexpr std::string_view kDialog = "dialog_confirm";
constexpr float kTau = 2.0F * std::numbers::pi_v<float>;

// Durations from ui.json: menuTransitions and motion.
constexpr double kPush = 0.26;
constexpr double kPop = 0.24;
constexpr double kDialogOpen = 0.20;
constexpr double kPauseOpen = 0.20;
constexpr double kEndgame = 0.32;
constexpr double kCarousel = 0.38;
constexpr double kPressSeconds = 0.14;
constexpr double kGameOverGuard = 1.12;
constexpr double kGameOverGuardCalm = 0.30;
// audioMixPolicy.pauseDuckDb, as a gain.
constexpr float kPauseDuck = 0.398F;
constexpr float kMusicCrossfade = 0.45F;
constexpr float kVoiceFade = 0.035F;

bool pausing(std::string_view name) { return name.starts_with("pause_"); }

bool listing(std::string_view name) { return name.starts_with("table_select"); }
bool titled(std::string_view name) { return name.starts_with("title"); }
// carouselGesture: what commits a swipe, and how long the cards settle.
constexpr float kSwipeSlop = 8.0F;
constexpr float kSwipeShare = 0.22F;  // Of the card's width.
constexpr float kFlick = 420.0F;      // Points a second.
constexpr double kSettle = 0.28;
// motion.title_intro: ready for taps, and the whole of it.
constexpr double kIntroReady = 1.4;
constexpr double kIntroCalm = 0.22;

float easeOutCubic(float t) { return 1.0F - (1.0F - t) * (1.0F - t) * (1.0F - t); }

float easeOutBack(float t) {
  constexpr float c = 1.70158F;
  const float u = t - 1.0F;
  return 1.0F + (c + 1.0F) * u * u * u + c * u * u;
}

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

// The largest rectangle of the picture's own shape in the middle of `in`.
SDL_FRect fitted(SDL_Texture* art, const SDL_FRect& in) {
  float w = 0.0F;
  float h = 0.0F;
  if (art == nullptr || !SDL_GetTextureSize(art, &w, &h) || w <= 0.0F || h <= 0.0F) {
    return in;
  }
  const float s = std::min(in.w / w, in.h / h);
  return {in.x + (in.w - w * s) * 0.5F, in.y + (in.h - h * s) * 0.5F, w * s, h * s};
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
  SDL_RenderTexture(renderer, art, &from, &to);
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
void toGrey(SDL_Surface& s) {
  for (int y = 0; y < s.h; ++y) {
    auto* p = static_cast<Uint8*>(s.pixels) + static_cast<std::ptrdiff_t>(y) * s.pitch;
    for (int x = 0; x < s.w; ++x, p += 4) {
      const float light = 0.299F * p[0] + 0.587F * p[1] + 0.114F * p[2];
      p[0] = p[1] = p[2] = static_cast<Uint8>(std::min(255.0F, light * 255.0F / 220.0F));
    }
  }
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
                                  "anim_logo_sheen.png"};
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
    uploads_.add(pictures_[name], assets.loadSurface(std::string(kShared) + name));
  }

  bool ok = false;
  const pack::Json metrics =
      parseAsset(assets, std::string(kFonts) + "glyphs_metrics.json", ok);
  for (const char* name : {"arcade_cyan", "body_ice", "score_gold"}) {
    if (!ok || cancelled.load(std::memory_order_relaxed)) {
      break;
    }
    const pack::Json& f = metrics["fonts"][name];
    Font& font = fonts_[name];
    font.tinted = std::string_view(name) != "score_gold";
    font.glyphs.clear();
    font.lineHeight = std::max(1.0F, static_cast<float>(f["lineHeight"].number()));
    font.space = static_cast<float>(f["spaceAdvance"].number());
    font.tracking = static_cast<float>(f["tracking"].number());
    for (const auto& [key, g] : f["glyphs"].members()) {
      if (key.size() == 1) {
        const auto value = [&g](const char* k) { return static_cast<float>(g[k].number()); };
        font.glyphs[key.front()] = {{value("x"), value("y"), value("w"), value("h")},
                                    value("yOffset"), value("advance")};
      }
    }
    SurfacePtr s = assets.loadSurface(std::string(kFonts) + std::string(f["file"].string()));
    if (s && s->format != SDL_PIXELFORMAT_RGBA32) {
      s.reset(SDL_ConvertSurface(s.get(), SDL_PIXELFORMAT_RGBA32));
    }
    if (s && font.tinted) {
      toGrey(*s);
    }
    for (TexturePtr& level : font.atlas) {
      SurfacePtr smaller = s ? halveSurface(*s) : nullptr;
      uploads_.add(level, std::move(s));
      s = std::move(smaller);
    }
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

void Menus::ready() {
  heard_ = true;
  song_.clear();
  if (introDue_) {
    introDue_ = false;
    introAt_ = time_;
    introCues_ = 0;
  }
  if (screen() == "table_select") {
    speak("vo_select_table");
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
  if (listing(view.name)) {
    if (e.visibleWhen == "selectedTable.hasSavedGame") {
      const MenuTable* const t = table(selected());
      return t != nullptr && t->saved;
    }
    if (id.starts_with("table_pip_")) {
      // One table has no dots; from eight a counter stands for them.
      return tableCount() > 1 && tableCount() < 8 && ordinal(id) < tableCount();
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
  if (view.name == "how_to_play") {
    if (id == "btn_touch_guide") {
      return false;  // The touch guide is not built yet.
    }
    if (id.starts_with("howto_pip_")) {
      return ordinal(id) < pageCount(view);
    }
  }
  if (view.name == "settings" && !model_.hapticsAvailable &&
      (id == "lbl_toggle_haptics" || id == "toggle_haptics" || id == "btn_test_haptics")) {
    return false;
  }
  if (titled(view.name) && id == "marquee_ticker" && model_.tables.empty()) {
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
      return static_cast<std::size_t>(ordinal(id)) < count &&
             (e.kind == "score_row" || (i != nullptr && !i->ranks.empty()));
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

screen::Rect Menus::place(const View& view, const pack::MenuElement& e,
                          const screen::Rect& r) const {
  screen::Rect out = r;
  // With fewer tables than the design drew, the row of tabs and of dots
  // stays in the middle.
  const bool pip = e.id.starts_with("table_pip_");
  const bool tabbed = e.kind == "tab" && !e.action.table.empty();
  if (const pack::MenuPage* const p = page(view.name); p != nullptr && (pip || tabbed)) {
    std::vector<float> xs;
    float end = 0.0F;
    for (const pack::MenuElement& other : p->elements) {
      if (pip ? other.id.starts_with("table_pip_")
              : other.kind == "tab" && !other.action.table.empty()) {
        xs.push_back(other.rect.x);
        end = std::max(end, other.rect.x + other.rect.w);
      }
    }
    if (tabbed && xs.size() > 1 && tableCount() > 1 && tableCount() <= 4) {
      // Equal widths, the tables there are sharing the row.
      const float left = std::ranges::min(xs);
      const float gap = std::max(0.0F, (end - left - e.rect.w * static_cast<float>(xs.size())) /
                                           static_cast<float>(xs.size() - 1));
      const float n = static_cast<float>(tableCount());
      const float wide = (end - left - gap * (n - 1.0F)) / n;
      int at = 0;
      while (at + 1 < tableCount() && tableId(at) != e.action.table) {
        ++at;
      }
      const float k = wide / e.rect.w;
      out.x = left + static_cast<float>(at) * (wide + gap) + (r.x - e.rect.x) * k;
      out.w = r.w * k;
    } else if (xs.size() > 1) {
      out.x += (xs[1] - xs[0]) * 0.5F * static_cast<float>(std::max(0, 4 - tableCount()));
    }
  }
  if (e.id.starts_with("howto_pip_")) {
    if (const auto it = e.xByCount.find(std::to_string(pageCount(view))); it != e.xByCount.end()) {
      out.x = it->second;
    }
  }
  return out;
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
  put("{appVersion}", kGameVersion);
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
  if (listing(view.name)) {
    const std::string& chosen = selected();
    const MenuTable* const t = table(chosen);
    if (e.kind == "table_card_preview") {
      // Art that carries its title is not written over.
      return chosen == kClassic ? title(chosen) : std::string();
    }
    if (id == "btn_play_table") {
      return t != nullptr && t->saved ? "CONTINUE" : "PLAY TABLE";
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
      return model_.problem;
    }
  }
  if (titled(view.name)) {
    const std::string count = std::to_string(tableCount()) +
                              (tableCount() == 1 ? " TABLE" : " TABLES");
    if (e.kind == "table_card_preview") {
      return model_.lastPlayed == kClassic ? title(kClassic) : std::string();
    }
    if (id == "marquee_ticker") {
      const HighScore* top = nullptr;
      for (const MenuTable& t : model_.tables) {
        for (const HighScore& s : t.scores) {
          if (top == nullptr || s.score > top->score) {
            top = &s;
          }
        }
      }
      std::string line = count + " READY";
      if (top != nullptr) {
        line += "  -  TOP SCORE: " + std::string(top->initials.begin(), top->initials.end()) +
                " " + grouped(top->score);
      }
      return line;
    }
    if (id == "footer_text") {
      return std::string("VERSION ") + kGameVersion + "  -  " + count;
    }
    if (id == "btn_play" && slot == 1) {
      return title(model_.lastPlayed);
    }
    if (id == "btn_continue" && slot == 1) {
      const MenuTable* const t = table(model_.continued);
      std::string line = title(model_.continued);
      if (t != nullptr && t->ball > 0) {
        line += " - BALL " + std::to_string(t->ball);
      }
      return line;
    }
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
        return p[idiom_ == screen::Idiom::Desktop ? 2 : 1];
      }
    }
  }
  if (view.name == "high_scores" || view.name == "about_scores") {
    const std::string& which = tableId(view.table);
    if (id == "high_scores_table_name" || id == "about_scores_table_label") {
      return title(which);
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
  // The design's words name the creator alone; the publisher and the address
  // to write to go with them.
  if (view.name == "about_info" && id == "about_info_block" && slot == 2) {
    return std::string("SPACEJUNK HANGAR,\nBY INTERNET SPACEJUNK.\nSOLE CREATOR: RYAN MERCK.\n") +
           "ALL ART AND SOUND ARE ORIGINAL.\n" + kContactAddress;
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
  if (view.name == "game_over_pack" && id == "gameover_header") {
    if (slot == 1) {
      return title(model_.active);
    }
    if (slot == 2) {
      return grouped(model_.score);
    }
    if (slot == 3) {
      return model_.newBest ? "NEW BEST SCORE!" : "BEST " + grouped(model_.best);
    }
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
    if (atlas == nullptr) {
      return;
    }
    const float shrink = 1.0F / static_cast<float>(1 << level);
    const float natural = measure(font, words) * s;
    const float left = slot.align == 0   ? to.x
                       : slot.align == 2 ? to.x + to.w - natural
                                         : to.x + (to.w - natural) * 0.5F;
    const auto run = [&](float down) {
      float at = left;
      const float top = middle - font.lineHeight * s * 0.5F + down;
      for (char c : words) {
        c = c >= 'a' && c <= 'z' ? static_cast<char>(c - 'a' + 'A') : c;
        if (c == ' ') {
          at += font.space * s;
        } else if (const auto it = font.glyphs.find(c); it != font.glyphs.end()) {
          const Font::Glyph& g = it->second;
          const SDL_FRect from{g.from.x * shrink, g.from.y * shrink, g.from.w * shrink,
                               g.from.h * shrink};
          const SDL_FRect into{at, top + g.drop * s, g.from.w * s, g.from.h * s};
          SDL_RenderTexture(renderer, atlas, &from, &into);
          at += (g.advance + font.tracking) * s;
        }
      }
    };
    SDL_SetTextureColorMod(atlas, 3, 5, 18);
    SDL_SetTextureAlphaModFloat(atlas, 0.86F * alpha);
    run(std::max(1.0F, slot.size * scale / 18.0F));
    if (font.tinted) {
      SDL_SetTextureColorMod(atlas, slot.colour[0], slot.colour[1], slot.colour[2]);
    } else {
      SDL_SetTextureColorMod(atlas, 255, 255, 255);
    }
    SDL_SetTextureAlphaModFloat(atlas, alpha);
    run(0.0F);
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
    SDL_RenderTexture9Grid(renderer, art, nullptr, cut->second[0], cut->second[2], cut->second[1],
                           cut->second[3], border, &to);
  } else {
    SDL_RenderTexture(renderer, art, nullptr, &to);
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
  SDL_RenderTexture(renderer, art, &from, &to);
  SDL_SetTextureAlphaModFloat(art, 1.0F);
  SDL_SetTextureBlendMode(art, SDL_BLENDMODE_BLEND);
}

void Menus::drawCard(SDL_Renderer* renderer, const pack::MenuElement& e, const SDL_FRect& to,
                     float alpha, float bright) const {
  const int which = e.id == "card_prev"   ? carousel_ - 1
                    : e.id == "card_next" ? carousel_ + 1
                                          : carousel_;
  drawPicture(renderer, e.picture, to, alpha, bright);
  if (const Info* const i = info(tableId(which))) {
    cover(renderer, picture(i->art),
          {to.x + e.slot[0] * to.w, to.y + e.slot[1] * to.h, e.slot[2] * to.w, e.slot[3] * to.h},
          alpha, bright);
  }
  if (e.id != "card_hero" && e.id != "featured_table_card") {
    return;
  }
  // The marquee's bulbs, chasing round the frame at 2 steps a second.
  static constexpr std::array<std::array<float, 2>, 13> kBulbs{
      {{0.24F, 0.14F}, {0.33F, 0.10F}, {0.42F, 0.08F}, {0.50F, 0.07F}, {0.58F, 0.08F},
       {0.67F, 0.10F}, {0.76F, 0.14F}, {0.10F, 0.36F}, {0.10F, 0.56F}, {0.10F, 0.76F},
       {0.90F, 0.36F}, {0.90F, 0.56F}, {0.90F, 0.76F}}};
  constexpr std::array<int, 4> kOrder{0, 1, 2, 1};
  const float side = to.w * 0.07F;
  for (std::size_t b = 0; b < kBulbs.size(); ++b) {
    const auto step = static_cast<std::size_t>(time_ * 2.0) + b;
    drawCell(renderer, "anim_bulb_glow.png", reduceMotion_ ? 1 : kOrder[step % 4], 3, 0, 1,
             {to.x + kBulbs[b][0] * to.w - side * 0.5F, to.y + kBulbs[b][1] * to.h - side * 0.5F,
              side, side},
             alpha * (reduceMotion_ ? 0.65F : 0.8F), true);
  }
}

void Menus::drawFocus(SDL_Renderer* renderer, const SDL_FRect& to, float alpha) const {
  const float pulse =
      reduceMotion_
          ? 1.0F
          : 0.925F + 0.075F * std::sin(static_cast<float>(time_) * kTau * 0.8F);
  constexpr float kCorner = 22.0F;
  for (int corner = 0; corner < 4; ++corner) {
    const float x = corner % 2 == 0 ? to.x : to.x + to.w;
    const float y = corner < 2 ? to.y : to.y + to.h;
    drawCell(renderer, "anim_focus_corners.png", corner % 2, 2, corner / 2, 2,
             {x - kCorner * 0.5F, y - kCorner * 0.5F, kCorner, kCorner}, pulse * alpha);
  }
  if (idiom_ == screen::Idiom::Desktop) {
    // The spinning ball that marks the keyboard's place.
    const float bob =
        reduceMotion_ ? 0.0F : 2.2F * std::sin(static_cast<float>(time_) * kTau * 1.2F);
    const float side = 20.0F * fit_.scale;
    drawCell(renderer, "anim_pinball_spin.png",
             reduceMotion_ ? 0 : static_cast<int>(time_ * 8.0) % 4, 4, 0, 1,
             {to.x - 26.0F * fit_.scale, to.y + (to.h - side) * 0.5F + bob, side, side}, alpha);
  }
}

void Menus::drawElement(SDL_Renderer* renderer, const View& view, const pack::MenuElement& e,
                        int index, const Xform& how, bool isTop) const {
  if (!visible(view, e)) {
    return;
  }
  float alpha = how.alpha;
  if (e.kind == "backdrop") {
    // The whole window, filled: it does not slide with its screen.
    cover(renderer, picture(e.picture), {0.0F, 0.0F, surface_.width, surface_.height}, alpha,
          1.0F);
    if (e.veil > 0.0F) {
      veil(renderer, 5, 8, 24, e.veil * alpha * 255.0F);
    }
    return;
  }
  if (e.kind == "dim_veil") {
    veil(renderer, e.rgba[0], e.rgba[1], e.rgba[2], static_cast<float>(e.rgba[3]) * alpha);
    return;
  }
  const float cx = surface_.width * 0.5F;
  const float cy = surface_.height * 0.5F;
  const auto moved = [&](const screen::Rect& r) {
    const screen::Rect m = fit_.map(place(view, e, r));
    return SDL_FRect{cx + (m.x - cx) * how.grow + how.dx * fit_.scale, cy + (m.y - cy) * how.grow,
                     m.w * how.grow, m.h * how.grow};
  };
  SDL_FRect to = moved(e.rect);
  float scale = fit_.scale * how.grow;
  float bright = e.dim;
  float rise = 0.0F;  // Still to come up, in the design's points.
  float size = 1.0F;
  if (isTop && titled(view.name) && introTime() < kIntroReady) {
    // motion.title_intro: each part in its turn.
    double from = 0.0;
    double until = 0.4;
    float below = 0.0F;
    float small = 1.0F;
    if (reduceMotion_) {
      until = kIntroCalm;
    } else if (e.id == "title_logo") {
      from = 0.14, until = 0.72, below = -52.0F, small = 0.84F;
    } else if (e.kind == "marquee") {
      from = 0.7, until = 1.08, below = 16.0F;
    } else if (e.kind == "table_card_preview") {
      from = 0.74, until = 1.24, below = 28.0F, small = 0.9F;
    } else if (e.kind == "button" || e.kind == "label_only") {
      static constexpr std::array<std::string_view, 7> kOrder{
          "btn_continue", "btn_play",     "btn_tables", "btn_scores",
          "btn_howto",    "btn_settings", "btn_about"};
      const auto at = std::ranges::find(kOrder, std::string_view(e.id)) - kOrder.begin();
      from = std::min(0.86 + 0.065 * static_cast<double>(at), kIntroReady - 0.34);
      until = from + 0.34, below = 24.0F, small = 0.93F;
    }
    const float u =
        std::clamp(static_cast<float>((introTime() - from) / (until - from)), 0.0F, 1.0F);
    const float over = easeOutBack(u);
    alpha *= std::min(1.0F, easeOutCubic(u));
    rise = below * (1.0F - over);
    size = small + (1.0F - small) * over;
    to.y += rise * scale;
    to = shrunk(to, size);
    scale *= size;
  }
  const bool card = e.kind == "table_card_preview";
  if (card) {
    // A step of the list: the cards glide one place, the new one coming
    // forward.
    const double since = time_ - turnedAt_;
    if (isTop && swiping_) {
      to.x += drag_;
    } else if (const double settling = time_ - settledAt_;
               !reduceMotion_ && settling < kSettle) {
      to.x += settleFrom_ *
              (1.0F - easeOutCubic(static_cast<float>(settling / kSettle)));
    }
    if (!reduceMotion_ && since < kCarousel) {
      const float t = easeOutBack(static_cast<float>(since / kCarousel));
      to.x += static_cast<float>(turned_) * to.w * (1.0F - t);
      if (e.id == "card_hero") {
        const float s = 0.72F + 0.28F * t;
        to = shrunk(to, s);
        scale *= s;
        bright = std::min(1.0F, 0.65F + 0.35F * t);
      }
    } else if (reduceMotion_ && std::min(since, time_ - settledAt_) < 0.18) {
      alpha *= static_cast<float>(std::min(since, time_ - settledAt_) / 0.18);
    }
  }
  const bool pressedNow = isTop && squashed_ == index && time_ - pressedAt_ < kPressSeconds;
  if (pressedNow) {
    const float u = static_cast<float>((time_ - pressedAt_) / kPressSeconds);
    to = shrunk(to, 1.0F - (reduceMotion_ ? 0.015F : 0.045F) * std::sin(u * std::numbers::pi_v<float>));
  }

  if (card) {
    drawCard(renderer, e, to, alpha, bright);
  } else if (!e.states.empty()) {
    auto it = e.states.find(stateOf(view, e, index));
    if (it == e.states.end()) {
      it = e.states.find(std::string_view("normal"));
    }
    if (armed_ == e.id) {
      // The armed button's glow, 1.5 times a second.
      const float wave = reduceMotion_
                             ? 0.65F
                             : 0.575F + 0.275F * std::sin(static_cast<float>(time_) * kTau * 1.5F);
      drawCell(renderer, "menu_fx.png", 2, 3, 1, 2,
               {to.x - to.w * 0.1F, to.y - to.h * 0.6F, to.w * 1.2F, to.h * 2.2F}, alpha * wave,
               true);
    }
    if (it != e.states.end()) {
      drawPicture(renderer, it->second,
                  e.kind == "toggle_switch" ? fitted(picture(it->second), to) : to, alpha);
    }
  } else if (e.kind == "jewel_indicator") {
    const int n = tableCount();
    const bool lit = e.id.starts_with("howto_pip_")
                         ? ordinal(e.id) == view.page
                         : n > 0 && ordinal(e.id) == ((carousel_ % n) + n) % n;
    drawCell(renderer, e.picture, lit ? 4 : 0, 6, 0, 1, to, alpha);
  } else if (e.kind == "rank_medal") {
    int frame = e.frame;
    if (view.name == "high_scores") {
      const MenuTable* const t = table(tableId(view.table));
      const auto row = static_cast<std::size_t>(ordinal(e.id));
      frame = t != nullptr && row < t->scores.size()
                  ? std::min<int>(t->scores[row].rank, 6)
                  : 0;
    }
    drawCell(renderer, e.picture, frame, 8, 0, 1, to, alpha);
  } else if (e.kind == "animation_layer") {
    if (SDL_Texture* const art = picture(e.picture)) {
      const double turn = reduceMotion_ ? 0.0 : time_ * static_cast<double>(e.spin);
      SDL_SetTextureBlendMode(art, SDL_BLENDMODE_ADD);
      SDL_SetTextureAlphaModFloat(art, alpha);
      SDL_RenderTextureRotated(renderer, art, nullptr, &to, turn, nullptr, SDL_FLIP_NONE);
      SDL_SetTextureBlendMode(art, SDL_BLENDMODE_BLEND);
      SDL_SetTextureAlphaModFloat(art, 1.0F);
    }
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
  } else if (!e.picture.empty()) {
    // Framed pictures stretch; the others keep their shape.
    drawPicture(renderer, e.picture,
                slices_.contains(e.picture) ? to : fitted(picture(e.picture), to), alpha);
  }

  for (std::size_t i = 0; i < e.texts.size(); ++i) {
    SDL_FRect at = moved(e.texts[i].rect);
    if (card || rise != 0.0F || size != 1.0F) {
      // Moving with the card.
      const screen::Rect r = e.texts[i].rect;
      at = {to.x + (r.x - e.rect.x) / e.rect.w * to.w, to.y + (r.y - e.rect.y) / e.rect.h * to.h,
            r.w / e.rect.w * to.w, r.h / e.rect.h * to.h};
    }
    write(renderer, words(view, e, i), e.texts[i], at, scale, card ? alpha * bright : alpha);
  }
  if (pressedNow && !reduceMotion_) {
    const float u = static_cast<float>((time_ - pressedAt_) / 0.22);
    const float side = std::max(to.w, to.h) * (0.4F + 0.9F * u);
    drawCell(renderer, "menu_fx.png", 1, 3, 1, 2,
             {to.x + (to.w - side) * 0.5F, to.y + (to.h - side) * 0.5F, side, side},
             0.8F * (1.0F - u) * alpha, true);
  }
  if (e.id == "title_logo" && !reduceMotion_) {
    // The sheen: across the logo as it lands, then every 6 seconds.
    const double since = introTime() - 0.56;
    const double sweep = since < 6.0 ? since : std::fmod(since, 6.0);
    if (since >= 0.0 && sweep < 0.85) {
      const float u = static_cast<float>(sweep / 0.85);
      const float x = to.x + to.w * (-0.35F + 1.7F * u);
      const SDL_Rect clip{static_cast<int>(to.x), static_cast<int>(to.y), static_cast<int>(to.w),
                          static_cast<int>(to.h)};
      SDL_SetRenderClipRect(renderer, &clip);
      drawCell(renderer, "anim_logo_sheen.png", 0, 1, 0, 1,
               {x - to.w * 0.25F, to.y, to.w * 0.5F, to.h},
               0.92F * std::sin(u * std::numbers::pi_v<float>) * alpha, true);
      SDL_SetRenderClipRect(renderer, nullptr);
    }
    if (isTop && introTime() < kIntroReady) {
      drawTrail(renderer, to);
    }
  }
  if (isTop && keyboard_ && focus_ == index) {
    drawFocus(renderer, to, alpha);
  }
}

void Menus::drawView(SDL_Renderer* renderer, const View& view, const Xform& how,
                     bool isTop) const {
  if (const pack::MenuPage* const p = page(view.name)) {
    for (std::size_t i = 0; i < p->elements.size(); ++i) {
      drawElement(renderer, view, p->elements[i], static_cast<int>(i), how, isTop);
    }
  }
}

void Menus::render(SDL_Renderer* renderer) const {
  if (stack_.empty()) {
    return;
  }
  // Drawn last of all: from eight tables, "3 / 12" where the dots were.
  struct Counter {
    const Menus& menus;
    SDL_Renderer* renderer;
    ~Counter() {
      const pack::MenuElement* const pip = menus.element("table_pip_0");
      const int n = menus.tableCount();
      if (pip == nullptr || n < 8 || !listing(menus.screen())) {
        return;
      }
      const screen::Rect at = menus.fit_.map(pip->rect);
      pack::MenuText slot;
      slot.font = "body_ice";
      slot.size = 13.0F;
      const std::string words = std::to_string(((menus.carousel_ % n) + n) % n + 1) + " / " +
                                std::to_string(n);
      menus.write(renderer, words, slot,
                  {menus.surface_.width * 0.5F - 60.0F, at.y, 120.0F, at.h}, menus.fit_.scale,
                  1.0F);
    }
  } const counter{*this, renderer};
  // A dialog is drawn over the screen that opened it.
  const auto base = [](const std::vector<View>& s) {
    return s.size() > 1 && s.back().name == kDialog ? s.size() - 2 : s.size() - 1;
  };
  double seconds = 0.0;
  switch (change_) {
    case Change::Push:
      seconds = reduceMotion_ ? 0.15 : kPush;
      break;
    case Change::Pop:
    case Change::Fade:
      seconds = reduceMotion_ ? 0.15 : kPop;
      break;
    case Change::Dialog:
      seconds = reduceMotion_ ? 0.12 : kDialogOpen;
      break;
    case Change::Pause:
      seconds = reduceMotion_ ? 0.12 : kPauseOpen;
      break;
    case Change::Endgame:
      seconds = reduceMotion_ ? 0.18 : kEndgame;
      break;
    case Change::None:
      break;
  }
  const float t = seconds > 0.0
                      ? std::clamp(static_cast<float>((time_ - changed_) / seconds), 0.0F, 1.0F)
                      : 1.0F;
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
        in.grow = 0.92F + 0.08F * easeOutBack(t);
      } else if (change_ == Change::Pause) {
        in.grow = 0.95F + 0.05F * easeOutBack(t);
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

void Menus::begin(Change change) {
  change_ = change;
  changed_ = time_;
  shownAt_ = time_;
  pressed_ = -1;
  hover_ = -1;
  squashed_ = -1;
  armed_.clear();
  focusFirst();
  playMusic();
}

void Menus::show(std::string_view name) {
  leaving_ = stack_;
  stack_.assign(1, View{std::string(name), 0, 0});
  begin(pausing(name)              ? Change::Pause
        : name == "game_over_pack" ? Change::Endgame
                                   : Change::Fade);
  if (name == "table_select") {
    speak("vo_select_table");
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
  stack_.assign(1, View{model_.continued.empty() ? "title" : "title_continue", 0, 0});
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
  return !stack_.empty() && titled(top().name) &&
         introTime() < (reduceMotion_ ? kIntroCalm : kIntroReady);
}

// The ball that flies along the logo as it lands.
void Menus::drawTrail(SDL_Renderer* renderer, const SDL_FRect& logo) const {
  const float u = static_cast<float>((introTime() - 0.3) / 0.62);
  if (u < 0.0F) {
    return;
  }
  const auto at = [&logo](float p) {
    const float a = (1.0F - p) * (1.0F - p);
    const float b = 2.0F * (1.0F - p) * p;
    const float c = p * p;
    return SDL_FPoint{logo.x + logo.w * (a * 0.02F + b * 0.5F + c * 0.98F),
                      logo.y + logo.h * (a * 0.8F + b * 0.3F + c * 0.16F)};
  };
  const float side = 30.0F * fit_.scale;
  if (u < 1.0F) {
    const SDL_FPoint p = at(easeOutCubic(u));
    drawCell(renderer, "anim_pinball_spin.png", static_cast<int>(introTime() * 420.0 / 90.0) % 4,
             4, 0, 1, {p.x - side * 0.5F, p.y - side * 0.5F, side, side}, 1.0F);
  }
  // The spark where it strikes.
  const float hit = static_cast<float>((introTime() - 0.62) / 0.48);
  if (hit >= 0.0F && hit < 1.0F) {
    const SDL_FPoint p = at(0.86F);
    const float wide = side * 4.0F * (0.35F + hit);
    drawCell(renderer, "menu_fx.png", 1, 3, 1, 2,
             {p.x - wide * 0.5F, p.y - wide * 0.5F, wide, wide}, 0.95F * (1.0F - hit), true);
  }
}

void Menus::hide() {
  stack_.clear();
  leaving_.clear();
  armed_.clear();
  pressed_ = -1;
  hover_ = -1;
  playMusic();
}

void Menus::playBall() { speak("vo_play_ball"); }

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
  begin(change);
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
  focus_ = all.empty() ? -1 : all.front();
}

void Menus::moveFocus(int by) {
  const std::vector<int> all = focusable();
  if (all.empty()) {
    return;
  }
  const auto at = std::ranges::find(all, focus_);
  const int n = static_cast<int>(all.size());
  const int now = at == all.end() ? 0 : static_cast<int>(at - all.begin());
  focus_ = all[static_cast<std::size_t>((now + by + n) % n)];
  armed_.clear();
  sound("focus_move");
}

bool Menus::step(int delta) {
  const int next = carousel_ + delta;
  if (tableCount() < 2 || (tableCount() == 2 && (next < 0 || next > 1))) {
    sound("disabled_bump");
    return false;
  }
  carousel_ = (carousel_ + delta + tableCount()) % tableCount();
  turned_ = delta;
  turnedAt_ = time_;
  armed_.clear();
  model_.problem.clear();
  stack_.back().name = "table_select";
  sound("table_switch");
  speak("vo_table_" + selected());
  return true;
}

const pack::MenuElement* Menus::element(std::string_view id) const {
  const pack::MenuPage* const p = stack_.empty() ? nullptr : page(top().name);
  if (p == nullptr) {
    return nullptr;
  }
  const auto it = std::ranges::find(p->elements, id, &pack::MenuElement::id);
  return it == p->elements.end() ? nullptr : &*it;
}

MenuResult Menus::endSwipe(float x) {
  swiping_ = false;
  const pack::MenuElement* const hero = element("card_hero");
  if (hero == nullptr) {
    return {};
  }
  const double took = time_ - lastAt_;
  const float speed =
      took > 0.0 ? (x - lastX_) / static_cast<float>(took) / fit_.scale : 0.0F;
  const float width = hero->rect.w * fit_.scale;
  const bool far = std::abs(drag_) >= width * kSwipeShare;
  const bool flicked = std::abs(speed) >= kFlick && speed * drag_ > 0.0F;
  settleFrom_ = drag_;
  settledAt_ = time_;
  if (!far && !flicked) {
    return {};
  }
  const int way = drag_ < 0.0F ? 1 : -1;
  if (!step(way)) {
    return {};
  }
  // The card now in the middle starts where it was, one place along.
  const pack::MenuElement* const next = element("card_next");
  const float place = next != nullptr ? (next->rect.x + next->rect.w * 0.5F -
                                         hero->rect.x - hero->rect.w * 0.5F) *
                                            fit_.scale
                                      : width;
  settleFrom_ = drag_ + static_cast<float>(way) * place;
  turnedAt_ = -10.0;
  return {MenuCommand::Tick, {}};
}

void Menus::turn(int delta) {
  View& view = stack_.back();
  const int next = view.page + delta;
  if (next < 0 || next >= pageCount(view)) {
    sound("disabled_bump");
    return;
  }
  view.page = next;
  sound("page_turn");
}

void Menus::tab(int index) {
  const int n = tableCount();
  if (n == 0) {
    return;
  }
  stack_.back().table = ((index % n) + n) % n;
  stack_.back().page = 0;
  sound("page_turn");
}

// Taps still coming from play do not dismiss the end of a game.
bool Menus::guarded() const noexcept {
  return !stack_.empty() && top().name == "game_over_pack" &&
         time_ - shownAt_ < (reduceMotion_ ? kGameOverGuardCalm : kGameOverGuard);
}

MenuResult Menus::back() {
  if (stack_.empty() || guarded()) {
    return {};
  }
  const std::string name = top().name;
  if (stack_.size() > 1) {
    sound("back_close");
    pop(name == kDialog ? Change::Dialog : Change::Pop);
    return {};
  }
  if (pausing(name)) {
    sound("pause_resume");
    return {MenuCommand::Resume, {}};
  }
  if (name == "game_over_pack") {
    return {MenuCommand::Tables, {}};
  }
  if (titled(name)) {
    return {};
  }
  // A list reached from a game: back is the main page.
  sound("back_close");
  showTitle(false);
  return {};
}

int Menus::current() const {
  // The table of the game behind, else the one the list is turned to.
  if (!stack_.empty() &&
      (pausing(stack_.front().name) || stack_.front().name == "game_over_pack")) {
    for (int i = 0; i < tableCount(); ++i) {
      if (tableId(i) == model_.active) {
        return i;
      }
    }
  }
  return carousel_;
}

MenuResult Menus::press(int index) {
  if (stack_.empty() || index < 0) {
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
    return {};
  }
  const pack::MenuAction& a = e.action;
  pressedFrame_ = fit_.map(place(view, e, e.rect));
  squashed_ = index;
  pressedAt_ = time_;
  if (a.type == "confirm_two_step") {
    if (armed_ != e.id) {
      armed_ = e.id;
      sound("warning_arm");
      return {};
    }
    armed_.clear();
    if (a.command == "reset_all_high_scores") {
      sound("reset_confirmed");
      return {MenuCommand::ResetScores, {}};
    }
    sound("button_confirm");
    if (e.id == "btn_new_game") {
      return {MenuCommand::NewGame, {}};
    }
    return {e.id == "btn_tables" ? MenuCommand::Tables : MenuCommand::MainMenu, {}};
  }
  armed_.clear();
  if (titled(view.name)) {
    // PLAY, the card and CONTINUE act on their own tables.
    if (a.type == "start_table" || a.type == "resume_saved_table" ||
        a.type == "confirm_replace_save_then_start") {
      select(a.type == "resume_saved_table" ? model_.continued : model_.lastPlayed);
    }
    const MenuTable* const t = table(selected());
    if (a.type == "resume_saved_table" || a.type == "start_table" ||
        (a.type == "confirm_replace_save_then_start" && (t == nullptr || !t->saved))) {
      sound("button_confirm");
      return {MenuCommand::PlayTable, selected()};
    }
  }
  if (a.type == "push_screen") {
    if (page(a.target) != nullptr) {
      sound("button_confirm");
      push({a.target, current(), 0}, Change::Push);
      if (a.target == "table_select") {
        speak("vo_select_table");
      }
    }
  } else if (a.type == "pop_to_caller" || a.type == "pop_to_caller_or_fallback") {
    return back();
  } else if (a.type == "switch_about_tab") {
    if (a.target != view.name) {
      sound("page_turn");
      replace({a.target, view.table, 0}, Change::Fade);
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
    step(a.delta);
  } else if (a.type == "play_or_resume_selected_table") {
    model_.problem.clear();
    return {MenuCommand::PlayTable, selected()};
  } else if (a.type == "confirm_replace_save_then_start") {
    sound("pause_open");
    push({std::string(kDialog), view.table, 0}, Change::Dialog);
  } else if (a.type == "dismiss_dialog") {
    const bool confirmed = a.result == "confirm";
    sound(confirmed ? "button_confirm" : "back_close");
    pop(Change::Dialog);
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
  for (int i = static_cast<int>(p->elements.size()) - 1; i >= 0; --i) {
    const pack::MenuElement& e = p->elements[static_cast<std::size_t>(i)];
    // A veil that takes a tap takes it anywhere.
    if (pressable(top(), e) &&
        (e.kind == "dim_veil" || inside(fit_.map(place(top(), e, e.touch)), x, y))) {
      return i;
    }
  }
  return -1;
}

void Menus::pointerDown(float x, float y) {
  keyboard_ = false;
  if (introducing()) {
    skipIntro();
    pressed_ = -1;
    return;
  }
  pressed_ = elementAt(x, y);
  swiping_ = false;
  swipeable_ = false;
  const pack::MenuElement* const hero = element("card_hero");
  if (hero != nullptr && !stack_.empty() && listing(top().name) && tableCount() > 1) {
    const pack::MenuPage* const p = page(top().name);
    const screen::Rect band =
        fit_.map(p != nullptr && p->stage.h > 0.0F ? p->stage : hero->rect);
    swipeable_ = y >= band.y && y < band.y + band.h;
    downX_ = lastX_ = x;
    downY_ = y;
    lastAt_ = time_;
    drag_ = 0.0F;
  }
}

void Menus::pointerMove(float x, float y) {
  if (swipeable_ && !swiping_ && std::abs(y - downY_) > kSwipeSlop * fit_.scale &&
      std::abs(y - downY_) > std::abs(x - downX_)) {
    swipeable_ = false;  // Up or down first: not the list's to take.
  }
  if (swipeable_) {
    drag_ = x - downX_;
    if (!swiping_ && std::abs(drag_) > kSwipeSlop * fit_.scale) {
      swiping_ = true;
      pressed_ = -1;
    }
    if (time_ - lastAt_ > 0.08) {
      lastX_ = x;
      lastAt_ = time_;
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
      swiping_ = false;
      settleFrom_ = drag_;
      settledAt_ = time_;
      return {};
    }
    drag_ = x - downX_;
    return endSwipe(x);
  }
  if (cancelled || stack_.empty()) {
    return {};
  }
  const int now = elementAt(x, y);
  if (was >= 0) {
    return now == was ? press(now) : MenuResult{};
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
  if (!event.down || stack_.empty()) {
    return {};
  }
  const SDL_Keycode k = event.key;
  if (introducing()) {
    skipIntro();
    return {};
  }
  const std::string name = top().name;
  const bool confirm = k == SDLK_RETURN || k == SDLK_KP_ENTER;
  const bool pauseKey = k == SDLK_F3 || event.scancode == SDL_SCANCODE_P;
  if (name == "pause_interrupted") {
    return !event.repeat && (k == SDLK_ESCAPE || pauseKey || confirm) ? back() : MenuResult{};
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
  if (sideways && listing(name)) {
    step(way);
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
  std::string label = e.say;
  const auto fill = [&label](std::string_view key, const std::string& value) {
    if (const auto at = label.find(key); at != std::string::npos) {
      label.replace(at, key.size(), value);
    }
  };
  const std::string& which = pausing(stack_.front().name) || stack_.front().name == "game_over_pack"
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
  fill("{ON_OR_OFF}", on ? "ON" : "OFF");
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
    if (!pressable(top(), e)) {
      continue;
    }
    out.push_back({spoken(top(), e), fit_.map(place(top(), e, e.touch))});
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
    if (pressable(top(), p->elements[i]) && at++ == index) {
      return press(static_cast<int>(i));
    }
  }
  return {};
}

bool Menus::animating() const noexcept {
  if (stack_.empty()) {
    return false;
  }
  if (swiping_ || time_ - settledAt_ < kSettle || time_ - changed_ < 0.4 || time_ - turnedAt_ < kCarousel || time_ - pressedAt_ < 0.25) {
    return true;
  }
  const std::string& name = stack_.back().name;
  if (titled(name) && (introducing() || !reduceMotion_)) {
    return true;
  }
  // The bulbs, the armed glow, the starburst and the focus.
  return !reduceMotion_ &&
         (listing(name) || name == "game_over_pack" || !armed_.empty() || (keyboard_ && focus_ >= 0));
}

void Menus::sound(const std::string& name, float rate) {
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
  (void)mixer_.play(s.takes[s.last], {.gain = s.gain,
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
  // One voice: the mixer drops a lower line; an equal or higher one, which
  // the count makes the greater, takes over.
  spoken_ = (spoken_ + 1) % 1000;
  (void)mixer_.play(s.takes.front(), {.gain = s.gain,
                                      .priority = s.priority * 1000 + spoken_,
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
  reduceMotion_ = reduceMotion;
  if (surface.width != surface_.width || surface.height != surface_.height) {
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
        focusFirst();
      }
    }
    fit_ = pack::menuFit(surface_, reference_);
  }
  mixer_.setVolumes(model_.sound ? 1.0F : 0.0F, model_.music ? 1.0F : 0.0F);
  playMusic();
  // The sounds of the main page building itself, at their moments.
  if (heard_ && introducing()) {
    struct Cue {
      double at;
      const char* name;
      bool voice;
    };
    static constexpr std::array<Cue, 4> kCues{{{0.0, "title_intro", false},
                                               {0.45, "vo_multiball_academy", true},
                                               {0.62, "page_turn", false},
                                               {0.92, "focus_move", false}}};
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
