#include "platform/PackShell.hpp"

#include "core/pack/BoardScene.hpp"
#include "core/pack/DrawOrder.hpp"

#include <algorithm>
#include <array>
#include <cmath>
#include <atomic>
#include <cstdint>
#include <optional>
#include <span>
#include <string_view>
#include <utility>

#include "platform/DeckLight.hpp"
#include "platform/EmbeddedManifest.hpp"
#include "platform/Reduced.hpp"
#include "platform/ios/IosSystem.hpp"
#include "platform/Text.hpp"

namespace pinball {

namespace {

constexpr std::string_view kRoot = "tables/";
constexpr std::string_view kSpecFile = "/table.json";
// Of a 120 Hz frame's 8.3 ms, what making textures may take.
constexpr Uint64 kUploadNs = 4'000'000;
constexpr const char* kClassicId = "flight_academy";
constexpr const char* kClassicTitle = "Flight Academy";
constexpr SDL_Color kText{255, 255, 255, 255};
constexpr SDL_Color kQuiet{170, 180, 220, 255};
constexpr SDL_Color kAccent{255, 214, 64, 255};
constexpr SDL_FingerID kMouse = ~SDL_FingerID{0};

bool inside(const screen::Rect& r, float x, float y) noexcept {
  return r.w > 0.0F && x >= r.x && x < r.x + r.w && y >= r.y && y < r.y + r.h;
}

SDL_FRect box(const screen::Rect& r) noexcept { return {r.x, r.y, r.w, r.h}; }

void fill(SDL_Renderer* renderer, const SDL_FRect& r, Uint8 red, Uint8 green, Uint8 blue,
          Uint8 alpha = 255) {
  SDL_SetRenderDrawBlendMode(renderer, SDL_BLENDMODE_BLEND);
  SDL_SetRenderDrawColor(renderer, red, green, blue, alpha);
  SDL_RenderFillRect(renderer, &r);
}

// Text no wider than the space: the largest size up to size that fits.
void line(SDL_Renderer* renderer, std::string_view text, float x, float y, float size, float width,
          SDL_Color color, TextAlign align = TextAlign::Center) {
  while (size > 1.0F && textWidth(text, size) > width) {
    size -= 0.5F;
  }
  drawText(renderer, text, x, y, size, color, align);
}

void button(SDL_Renderer* renderer, const SDL_FRect& r, std::string_view label, bool lit) {
  fill(renderer, r, lit ? 72 : 36, lit ? 72 : 36, lit ? 140 : 88);
  SDL_SetRenderDrawColor(renderer, lit ? kAccent.r : 120, lit ? kAccent.g : 130,
                         lit ? kAccent.b : 190, 255);
  SDL_RenderRect(renderer, &r);
  line(renderer, label, r.x + r.w * 0.5F, r.y + r.h * 0.5F - 7.0F, 2.0F, r.w - 8.0F, kText);
}

Sound synthFor(std::string_view cue) noexcept {
  struct Pair {
    std::string_view name;
    Sound sound;
  };
  static constexpr Pair kPairs[] = {
      {"flipper", Sound::Flipper},     {"launch", Sound::Launch},
      {"bumper", Sound::Bumper},       {"kicker", Sound::Slingshot},
      {"target", Sound::Target},       {"sensor", Sound::Rollover},
      {"holeIn", Sound::HoleIn},       {"holeOut", Sound::HoleOut},
      {"drain", Sound::Drain},         {"nudge", Sound::Nudge},
      {"tilt", Sound::Tilt},           {"ballSaved", Sound::BallSaved},
      {"extraBall", Sound::ExtraBall}, {"gameOver", Sound::GameOver},
  };
  for (const Pair& pair : kPairs) {
    if (pair.name == cue) {
      return pair.sound;
    }
  }
  return Sound::Lit;
}

}  // namespace

std::unique_ptr<PackShell> PackShell::create(SDL_Window* window, SDL_Renderer* renderer,
                                             screen::Idiom idiom, std::string dataDirectory,
                                             bool keepScores, bool classic) {
  AssetLoader assets = AssetLoader::fromExecutableLocation();
  std::vector<Entry> entries;
  for (const AssetEntry& asset : embeddedAssets()) {
    const std::string_view name = asset.name;
    if (!name.starts_with(kRoot) || !name.ends_with(kSpecFile)) {
      continue;
    }
    const std::string id(name.substr(kRoot.size(), name.size() - kRoot.size() - kSpecFile.size()));
    std::string error;
    const auto spec = readSpec(assets, id, error);
    if (spec) {
      entries.push_back({id, spec->title});
    } else {
      SDL_LogError(SDL_LOG_CATEGORY_APPLICATION, "Table %s: %s", id.c_str(), error.c_str());
    }
  }
  if (entries.empty()) {
    return nullptr;
  }
  auto files = std::make_unique<AssetLoader>(std::move(assets));
  int width = 0;
  int height = 0;
  SDL_GetWindowSize(window, &width, &height);
  auto menus = Menus::create(*files, idiom,
                             {static_cast<float>(width), static_cast<float>(height), 0, 0, 0, 0});
  if (!menus) {
    SDL_LogError(SDL_LOG_CATEGORY_APPLICATION, "The menus' files are not usable");
    return nullptr;
  }
  auto shell = std::unique_ptr<PackShell>(
      new PackShell(window, renderer, idiom, std::move(dataDirectory), keepScores, std::move(files),
                    std::move(entries), std::move(menus)));
  shell->classic_ = classic;
  return shell;
}

PackShell::PackShell(SDL_Window* window, SDL_Renderer* renderer, screen::Idiom idiom,
                     std::string dataDirectory, bool keepScores,
                     std::unique_ptr<AssetLoader> assets, std::vector<Entry> entries,
                     std::unique_ptr<Menus> menus)
    : window_(window),
      renderer_(renderer),
      idiom_(idiom),
      dataDirectory_(std::move(dataDirectory)),
      keepScores_(keepScores),
      assets_(std::move(assets)),
      entries_(std::move(entries)),
      menus_(std::move(menus)),
      timestep_(pack::PackGame::kStepSeconds, 12) {}

void PackShell::openPicker() {
  openMenus();
  menus_->select(playingEntry_.id.empty() ? std::string_view(lastPlayed_) : std::string_view(playingEntry_.id));
  menus_->show("table_select");
}

void PackShell::openMain(bool launch) {
  openMenus();
  // Back from a table, the carousel is on it.
  if (!playingEntry_.id.empty()) {
    menus_->select(playingEntry_.id);
  }
  menus_->showTitle(launch);
  // iosLaunchScreen.handoffNote: no dark blue between that picture and the
  // main page. A phone's is upright and a tablet's is wide, as iOS has them.
  if (launch && menuJob_) {
    const screen::Surface s = surface();
    const bool wide = idiom_ == screen::Idiom::Touch ? SDL_IsTablet() : s.width > s.height;
    launchArt_ = assets_->loadTexture(renderer_, wide ? "tables/menu/launch_screen_landscape.png"
                                                      : "tables/menu/launch_screen_portrait.png");
  }
}

void PackShell::openMenus() {
  unload();
  tableJob_.reset();
  parts_.reset();
  motion_.stop();
  if (wiping_ != MenuCommand::None) {
    wipe_.stop();
    wiping_ = MenuCommand::None;
  }
  screen_ = Screen::Picker;
  refreshTables();
  menus_->model().problem.clear();
  if (!menuJob_ && !menusStarted_) {
    startMenuJob();
  }
  // Its pictures are read ahead, so that they are there when a table is chosen.
  if (!curtain_) {
    curtain_ = std::make_unique<Curtain>();
    startCurtainJob();
  }
}

void PackShell::startMenuJob() {
  menuJob_.reset();
  menusStarted_ = true;
  menus_->unready();
  menus_->uploads() = {};
  menuJob_ = std::make_unique<BackgroundJob>(
      [menus = menus_.get(), assets = assets_.get()](const std::atomic<bool>& cancelled) {
        menus->decode(*assets, cancelled);
      });
}

void PackShell::stepMenus(double seconds, bool reduceMotion) {
  if (menuJob_ && menuJob_->done()) {
    Uploads& art = menus_->uploads();
    (void)art.upload(renderer_, kUploadNs);  // A damaged picture is left out.
    if (art.done()) {
      menuJob_.reset();
      menus_->fadeFrom(std::move(launchArt_));
      menus_->ready();
    }
  }
  menus_->punch(screen_ == Screen::Loading ? motion_.view().punch : 0.0F);
  menus_->actuate(motion_.active() ? motion_.view().ring : -1.0F);
  // Asked each time: a keyboard comes and goes.
  menus_->model().hardwareKeyboard = SDL_IsTablet() && SDL_HasKeyboard();
  menus_->update(seconds, reduceMotion, surface());
  menus_->loading(screen_ == Screen::Loading && motion_.view().label > 0.0F);
}

void PackShell::pauseClassic(bool asked, int ball) {
  refreshTables();
  MenuModel& model = menus_->model();
  model.active = kClassicId;
  model.ball = ball;
  releaseControls();
  menus_->show(asked ? "pause_menu" : "pause_interrupted");
  overClassic_ = true;
}

void PackShell::guideClassic() {
  refreshTables();
  releaseControls();
  menus_->show("touch_guide");
  overClassic_ = true;
}

void PackShell::endClassic() {
  overClassic_ = false;
  releaseControls();
  menus_->hide();
}

void PackShell::classicFrame(double seconds, bool reduceMotion) {
  reduceMotion_ = reduceMotion;
  stepMenus(seconds, reduceMotion);
}

void PackShell::classicRender() {
  const screen::Surface s = surface();
  int pixels = 0;
  int unused = 0;
  SDL_SetRenderLogicalPresentation(renderer_, 0, 0, SDL_LOGICAL_PRESENTATION_DISABLED);
  SDL_GetWindowSizeInPixels(window_, &pixels, &unused);
  const float density = s.width > 0.0F && pixels > 0 ? static_cast<float>(pixels) / s.width : 1.0F;
  SDL_SetRenderScale(renderer_, density, density);
  menus_->render(renderer_);
  SDL_SetRenderScale(renderer_, 1.0F, 1.0F);
}

void PackShell::setPreferences(const Preferences& now) {
  MenuModel& model = menus_->model();
  model.sound = now.sound;
  model.music = now.music;
  model.haptics = now.haptics;
  model.hapticsAvailable = now.hapticsAvailable;
  model.volume = now.volume;
  classicSaved_ = now.classicSaved;
  guideSeen_ = now.guideSeen;
  classicBall_ = now.classicBall;
}

void PackShell::noteTable(const std::string& id, bool saved) {
  lastPlayed_ = id;
  if (saved) {
    lastSaved_ = id;
  }
  if (keepScores_) {
    (void)SaveStore(dataDirectory_, "menus-last.txt")
        .writeBytes(lastPlayed_ + '\n' + lastSaved_ + '\n');
  }
}

void PackShell::refreshTables() {
  const auto scores = [this](const std::string& file) {
    std::vector<HighScore> out;
    if (keepScores_) {
      const HighScores kept = ScoreStore(dataDirectory_, file).load();
      for (std::size_t i = 0; i < kept.size(); ++i) {
        out.push_back(kept.at(i));
      }
    }
    return out;
  };
  std::vector<MenuTable>& tables = menus_->model().tables;
  tables.clear();
  if (classic_) {
    tables.push_back(
        {kClassicId, kClassicTitle, classicSaved_, classicBall_, scores("highscores.txt")});
  }
  for (const Entry& entry : entries_) {
    MenuTable t{entry.id, entry.title, false, 0, scores("scores-" + entry.id + ".txt")};
    if (resumable(entry.id)) {
      t.saved = true;
      // One or two digits and nothing else; a damaged file says no ball.
      const std::vector<std::uint8_t> ball = savedBall(entry.id).readBytes();
      if (!ball.empty() && ball.size() <= 2 &&
          std::ranges::all_of(ball, [](std::uint8_t c) { return c >= '0' && c <= '9'; })) {
        for (const std::uint8_t c : ball) {
          t.ball = t.ball * 10 + (c - '0');
        }
      }
    }
    tables.push_back(std::move(t));
  }
  if (keepScores_) {
    const std::vector<std::uint8_t> kept = SaveStore(dataDirectory_, "menus-last.txt").readBytes();
    const std::string text(kept.begin(), kept.end());
    const std::size_t end = text.find('\n');
    if (end != std::string::npos) {
      lastPlayed_ = text.substr(0, end);
      lastSaved_ = text.substr(end + 1, text.find('\n', end + 1) - end - 1);
    }
  }
  // PLAY names the last table played; CONTINUE the last game saved, else any.
  MenuModel& model = menus_->model();
  model.lastPlayed = tables.front().id;
  model.continued.clear();
  for (const MenuTable& t : tables) {
    if (t.id == lastPlayed_) {
      model.lastPlayed = t.id;
    }
    if (t.saved && (model.continued.empty() || t.id == lastSaved_)) {
      model.continued = t.id;
    }
  }
}

bool PackShell::saved() const {
  return resumable(selected());
}

// As arrive() would find it: the same bytes, taken by the same load().
bool PackShell::resumable(const std::string& id) const {
  if (!keepScores_) {
    return false;
  }
  const std::vector<std::uint8_t> bytes = savedGame(id).readBytes();
  if (bytes.empty()) {
    return false;
  }
  auto& last = resumable_[id];
  if (last.first != bytes) {
    std::string error;
    auto spec = readSpec(*assets_, id, error);
    last = {bytes, spec && pack::PackGame(std::move(*spec)).load(bytes)};
  }
  return last.second;
}

void PackShell::resetScores() {
  scores_ = {};
  newBest_ = false;
  naming_ = false;
  if (keepScores_) {
    for (const Entry& entry : entries_) {
      (void)ScoreStore(dataDirectory_, "scores-" + entry.id + ".txt").save(HighScores{});
    }
  }
  refreshTables();
  // The classic table's scores are the App's.
  for (MenuTable& t : menus_->model().tables) {
    t.scores.clear();
  }
}

void PackShell::startCurtainJob() {
  curtainJob_.reset();
  // Here, not in the job: a texture half filled is this thread's to free.
  curtain_->uploads() = {};
  curtainJob_ = std::make_unique<BackgroundJob>(
      [art = curtain_.get(), assets = assets_.get()](const std::atomic<bool>& cancelled) {
        art->decode(*assets, cancelled);
      });
}

PackSkin::Screen PackShell::skinScreen() const noexcept {
  return {surface(), idiom_, SDL_IsTablet()};
}

void PackShell::startTableJob() {
  tableJob_.reset();
  parts_ = std::make_unique<TableParts>();
  tableJob_ = std::make_unique<BackgroundJob>(
      [out = parts_.get(), assets = assets_.get(),
       id = entries_[static_cast<std::size_t>(chosen_ - 1)].id,
       on = skinScreen()](const std::atomic<bool>& cancelled) {
        decodeTable(*assets, id, on, *out, cancelled);
      });
}

SaveStore PackShell::savedBall(const std::string& id) const {
  return SaveStore(dataDirectory_, "savedball-" + id + ".txt");
}

SaveStore PackShell::savedGame(const std::string& id) const {
  return SaveStore(dataDirectory_, "savedgame-" + id + ".bin");
}

bool PackShell::saveGame() {
  if (!keepScores_ || !game_ || game_->gameOver() || scoreKept_ ||
      (screen_ != Screen::Playing && screen_ != Screen::Paused)) {
    return false;
  }
  const std::vector<std::uint8_t> bytes = game_->save();
  // Which ball, for the list's badge: the save itself is the game's alone.
  (void)savedBall(playingEntry_.id).writeBytes(std::to_string(game_->ball()));
  noteTable(playingEntry_.id, true);
  return savedGame(playingEntry_.id)
      .writeBytes(std::string(reinterpret_cast<const char*>(bytes.data()), bytes.size()));
}

void PackShell::forgetSavedGame() {
  if (keepScores_) {
    (void)savedGame(playingEntry_.id).remove();
    (void)savedBall(playingEntry_.id).remove();
  }
}

void PackShell::suspend() {
  keepInitials();
  if (!saveGame()) {
    keepScore();
  }
}

void PackShell::unload() noexcept {
  keepInitials();  // Left unconfirmed: under the letters shown.
  naming_ = false;
  keepScore();  // Of a game given up: one that was saved is gone already.
  releaseControls();
  sound_.unload();  // Before the clips it points into.
  clips_.clear();
  textures_.clear();
  skin_.reset();
  softGlow_.reset();
  starGlow_.reset();
  flashCore_.reset();
  fxTints_.clear();
  boardArt_ = {};
  idleSince_ = -1.0;
  transition_ = nullptr;  // It points into the table.
  shows_.reset();
  trail_.reset();
  game_.reset();
  previousBalls_.fill(std::nullopt);
  previousSprites_.clear();
  music_.clear();
  showMusic_ = false;
  replay_ = false;
}

void PackShell::beginLoad(int item) {
  unload();
  chosen_ = item;
  chosenTitle_ = entries_[static_cast<std::size_t>(item - 1)].title;
  menus_->model().problem.clear();
  pauseOnArrival_ = false;
  sounds_ = 0;
  fresh_ = true;
  startTableJob();
  motion_.start(reduceMotion_);
  screen_ = Screen::Loading;
  menus_->playBall();
}

void PackShell::stepLoading(double seconds) {
  const Uint64 started = SDL_GetTicksNS();
  if (curtainJob_ && curtainJob_->done()) {
    Uploads& art = curtain_->uploads();
    if (art.finish(renderer_, kUploadNs)) {  // A damaged picture is left out.
      curtainJob_.reset();
    }
  }
  if (!motion_.active()) {
    return;
  }
  auto load = pack::LoadCurtain::Load::Ready;
  if (replay_) {
    if (curtainJob_) {
      load = pack::LoadCurtain::Load::Pending;
    }
  } else if (screen_ == Screen::Loading) {
    load = pack::LoadCurtain::Load::Pending;
    if (tableJob_->done()) {
      Uploads& art = parts_->uploads;
      const Uint64 spent = SDL_GetTicksNS() - started;
      if (parts_->ok && !curtainJob_ && spent < kUploadNs) {
        (void)art.upload(renderer_, kUploadNs - spent);
      }
      if (!parts_->ok || art.failed()) {
        load = pack::LoadCurtain::Load::Failed;
      } else if (!curtainJob_ && art.done()) {
        load = pack::LoadCurtain::Load::Ready;
      }
    }
  }
  // A frame that was held up does not throw the curtain across the screen.
  sounds_ |= motion_.step(fresh_ ? 0.0 : std::clamp(seconds, 0.0, 0.05), load);
  fresh_ = false;
  if ((sounds_ & pack::LoadCurtain::kReveal) != 0) {
    sounds_ &= ~pack::LoadCurtain::kReveal;
    if (replay_) {
      replay_ = false;
      newGame();
      if (pauseOnArrival_) {
        screen_ = Screen::Paused;
        showPause(false);
      }
    } else if (motion_.failed()) {
      loadFailed();
    } else {
      arrive();
    }
  }
  if (!curtainJob_) {
    const auto play = [this](const pack::Clip& clip) {
      if (!clip.samples.empty()) {
        sound_.mixer().play(clip, 1.0F);
      }
    };
    if ((sounds_ & pack::LoadCurtain::kPressSound) != 0) {
      play(curtain_->pressSound);
    }
    if ((sounds_ & pack::LoadCurtain::kCurtainSound) != 0) {
      play(curtain_->curtainSound);
    }
    sounds_ = 0;
  }
}

void PackShell::newGame() {
  game_->newGame();
  scoreKept_ = false;
  newBest_ = false;
  screen_ = Screen::Playing;
}

void PackShell::beginReplay() {
  if (!game_ || !curtain_) {
    return;
  }
  replay_ = true;
  chosenTitle_ = playingEntry_.title;
  pauseOnArrival_ = false;
  sounds_ = 0;
  fresh_ = true;
  motion_.start(reduceMotion_);
  screen_ = Screen::Loading;
  menus_->playBall();
}

void PackShell::loadFailed() {
  tableJob_.reset();
  parts_.reset();
  screen_ = Screen::Picker;
  menus_->model().problem = chosenTitle_ + " COULD NOT BE LOADED";
  menus_->show("table_select_error");
  if (!curtainJob_ && !curtain_->errorSound.samples.empty()) {
    sound_.mixer().play(curtain_->errorSound, 1.0F);
  }
}

void PackShell::arrive() {
  const Entry& entry = entries_[static_cast<std::size_t>(chosen_ - 1)];
  releaseControls();
  tableJob_.reset();
  const std::unique_ptr<TableParts> parts = std::move(parts_);
  playingEntry_ = entry;
  noteTable(entry.id, false);
  clips_ = std::move(parts->clips);
  textures_ = std::move(parts->textures);
  skin_ = std::move(parts->skin);
  softGlow_ = std::move(parts->softGlow);
  starGlow_ = std::move(parts->starGlow);
  flashCore_ = std::move(parts->flashCore);
  fxTints_ = std::move(parts->fxTints);
  boardArt_ = std::move(parts->boardArt);
  game_ = std::make_unique<pack::PackGame>(std::move(*parts->spec));
  lights_.reset();
  lights_.setSpots(std::move(parts->spots));
  shows_.reset();
  trail_.reset();
  tintAlpha_ = 0.0F;
  for (const std::string& warning : game_->spec().warnings) {
    SDL_LogWarn(SDL_LOG_CATEGORY_APPLICATION, "Table %s: %s", entry.id.c_str(), warning.c_str());
  }
  scoreStore_.reset();
  scores_ = {};
  if (keepScores_) {
    scoreStore_ = std::make_unique<ScoreStore>(dataDirectory_, "scores-" + entry.id + ".txt");
    scores_ = scoreStore_->load();
  }
  scoreKept_ = false;
  newBest_ = false;
  screen_ = Screen::Playing;
  // An unfinished game comes back paused, once: the file goes as it is read.
  bool unreadable = false;
  if (keepScores_) {
    SaveStore store = savedGame(entry.id);
    const std::vector<std::uint8_t> bytes = store.readBytes();
    if (!bytes.empty() && store.take() && game_->load(bytes)) {
      screen_ = Screen::Paused;
      flipped_ = true;
    } else if (!bytes.empty()) {
      (void)store.remove();
      unreadable = true;
    }
  }
  if (unreadable) {
    // Said over the table, which waits; then on as usual.
    screen_ = Screen::Paused;
    menus_->model().active = entry.id;
    menus_->show("dialog_error");
  } else {
    firstLook();
  }
  shows_.observe(*game_);
  lights_.observe(*game_, &shows_);
  roll_.reset(game_->score());
  scoreAtOnce_ = false;
  sound_.load(game_->spec(), clips_);
}

// How a table that has just arrived is first seen: paused if it was left so,
// else under the touch guide the first time, else in play.
void PackShell::firstLook(bool notice) {
  if (pauseOnArrival_) {
    screen_ = Screen::Paused;
  }
  if (screen_ == Screen::Paused) {
    showPause(false);
  } else if (idiom_ == screen::Idiom::Touch && !guideSeen_) {
    // Before the first game on a touch screen: the controls, over the table,
    // which waits.
    screen_ = Screen::Paused;
    menus_->model().active = playingEntry_.id;  // Whose controls it shows.
    menus_->show("touch_guide");
  } else if (notice) {
    menus_->leave();
  } else {
    menus_->hide();
  }
}

// All at once, for a game already on the table.
void PackShell::loadTextures() {
  textures_.clear();
  skin_.reset();
  if (!game_) {
    return;
  }
  const pack::TableSpec& spec = game_->spec();
  PackSkin::Screen on = skinScreen();
  on.tableWidth = spec.width;
  on.tableHeight = spec.height;
  TableParts parts;
  const std::atomic<bool> cancelled{false};
  decodeArt(*assets_, playingEntry_.id, spec, on, parts, cancelled);
  (void)parts.uploads.upload(renderer_, 0);
  textures_ = std::move(parts.textures);
  skin_ = std::move(parts.skin);
  softGlow_ = std::move(parts.softGlow);
  starGlow_ = std::move(parts.starGlow);
  flashCore_ = std::move(parts.flashCore);
  fxTints_ = std::move(parts.fxTints);
  boardArt_ = std::move(parts.boardArt);
}

void PackShell::reloadTextures() {
  if (curtain_) {
    startCurtainJob();
  }
  if (menusStarted_) {
    startMenuJob();
  }
  if (screen_ == Screen::Loading && !replay_) {
    startTableJob();
  } else {
    loadTextures();
  }
}

SDL_Texture* PackShell::texture(const std::string& file) const noexcept {
  const auto it = textures_.find(file);
  return it == textures_.end() ? nullptr : it->second.get();
}

void PackShell::keepScore() {
  if (!game_ || scoreKept_ || game_->score() == 0) {
    return;
  }
  scoreKept_ = true;
  newBest_ = game_->score() > scores_.best();
  place_ = scores_.submit({game_->score(), 0, kNoInitials});
  if (place_ < HighScores::kCapacity && scoreStore_) {
    (void)scoreStore_->save(scores_);
  }
}

// The score is in the table from the moment it was made; only its name waits.
void PackShell::keepInitials() {
  if (naming_ && scores_.name(place_, menus_->initials()) && scoreStore_) {
    (void)scoreStore_->save(scores_);
  }
}

void PackShell::showGameOver() {
  refreshTables();
  menus_->show("game_over_pack");
}

void PackShell::showPause(bool asked) {
  refreshTables();
  MenuModel& model = menus_->model();
  model.active = playingEntry_.id;
  model.ball = game_->ball();
  menus_->show(asked ? "pause_menu" : "pause_interrupted");
}

void PackShell::pause(bool asked) {
  releaseControls();
  (void)ios::setMotion(false);
  pauseOnArrival_ = pauseOnArrival_ || screen_ == Screen::Loading;
  if (screen_ == Screen::Playing) {
    screen_ = Screen::Paused;
    showPause(asked);
  }
  // The system may end the application without another word.
  (void)saveGame();
}

void PackShell::releaseControls() noexcept {
  // Letting go of everything is not the player letting go of the plunger.
  if (game_) {
    game_->abandonPlunger();
    latched_.plunger = false;
  }
  activationDraw_ = 0;
  touches_.clear();
  keys_ = {};
  latched_ = {};
  sense_.release();
  sound_.dropWaiting();
  flipWaiting_ = {};
}

void PackShell::setVolumes(bool sound, bool music) noexcept {
  sound_.mixer().setVolumes(sound ? 1.0F : 0.0F, sound && music ? 1.0F : 0.0F);
}

bool PackShell::hasMusic() const noexcept {
  return game_ && std::ranges::any_of(game_->spec().sounds, &pack::SoundFile::music);
}

void PackShell::addAudio(std::span<float> out) noexcept {
  sound_.mixer().render(out);
  menus_->addAudio(out);
}

screen::Surface PackShell::surface() const noexcept {
  int width = 0;
  int height = 0;
  SDL_GetWindowSize(window_, &width, &height);
  SDL_Rect safe{0, 0, width, height};
  if (!SDL_GetWindowSafeArea(window_, &safe)) {
    safe = {0, 0, width, height};
  }
  return {static_cast<float>(width),  static_cast<float>(height),
          static_cast<float>(safe.y), static_cast<float>(height - safe.y - safe.h),
          static_cast<float>(safe.x), static_cast<float>(width - safe.x - safe.w)};
}

pack::PackLayout PackShell::layout() const noexcept {
  const float w = game_ ? game_->spec().width : 768.0F;
  const float h = game_ ? game_->spec().height : 960.0F;
  if (!skin_) {
    return pack::computePackLayout(surface(), idiom_, w, h);
  }
  const pack::DesignScreen d = designed();
  pack::PackLayout out{};
  out.table = d.table;
  out.hud = d.panel.w > 0.0F ? d.panel : d.strip;
  out.side = d.panel.w > 0.0F;
  out.pause = d.control(pack::ControlId::Pause).touch;
  // A keyboard screen has no buttons: the corner of the bar pauses there.
  if (out.pause.w <= 0.0F) {
    const screen::Surface s = surface();
    out.pause = {s.width - pack::kButton, 0.0F, pack::kButton, pack::kButton};
  }
  if (idiom_ == screen::Idiom::Touch) {
    out.launch = d.control(pack::ControlId::Launch).touch;
    out.nudge = d.control(pack::ControlId::NudgeLeft).touch;
    out.nudgeRight = d.control(pack::ControlId::NudgeRight).touch;
    const screen::Surface s = surface();
    out.flipperLeft =
        pack::flipperArea(d.control(pack::ControlId::FlipLeft).touch, s, /*left=*/true);
    out.flipperRight =
        pack::flipperArea(d.control(pack::ControlId::FlipRight).touch, s, /*left=*/false);
  }
  return out;
}

pack::DesignScreen PackShell::designed() const noexcept {
  const pack::TableSpec& spec = game_->spec();
  return skin_->arrange(surface(), idiom_, spec.width, spec.height, SDL_IsTablet());
}

PackSkin::Readout PackShell::readout() const {
  PackSkin::Readout now;
  now.score = roll_.shown();
  now.scoreScale = roll_.scale();
  now.best = std::max(scores_.best(), game_->score());
  now.status = "BALL " + std::to_string(game_->ball());
  if (game_->multiplier() > 1) {
    now.status += " " + std::to_string(game_->multiplier()) + "X";
  }
  now.message = game_->message();
  now.waiting = game_->ballAwaitingLaunch();
  now.pull = game_->plungerPull();
  now.keys = idiom_ == screen::Idiom::Desktop;
  if (!shows_.boarded()) {
    if (now.message.empty() && !flipped_) {
      now.message = now.keys ? "Z AND / FLIP" : "TAP LEFT OR RIGHT";
    } else if (now.message.empty() && now.waiting && now.keys) {
      now.message = "HOLD SPACE";
    }
  } else if (const pack::IdleHints* const hints = skin_ ? &skin_->idleHints() : nullptr;
             hints != nullptr && idleSince_ >= 0.0 &&
             game_->seconds() - idleSince_ >= static_cast<double>(hints->after)) {
    // The design's idle hints (ui.json hudBehavior.idleHints), for the
    // cabinet's third window and for a phone's bar.
    const std::array<std::string, 2>& lines = now.keys ? hints->desktop : hints->touch;
    now.hint = {lines[0], lines[1]};
    const double up = game_->seconds() - idleSince_ - static_cast<double>(hints->after);
    now.stripHint = {hints->strip[static_cast<std::size_t>(up / static_cast<double>(hints->every)) % 2],
                     hints->stripBadge};
  }
  // At rest the panel's jewels count the table's lit mode lamps.
  const pack::TableSpec& spec = game_->spec();
  std::size_t lit = 0;
  for (std::size_t i = 0; i < spec.lamps.size(); ++i) {
    if (spec.lamps[i].id.starts_with("lamp_mode_") && game_->lampState(i) != 0) {
      ++lit;
    }
  }
  if (shows_.boarded()) {
    // The board says when a callout is up and for how long.
    now.rules = &spec.presentation.policy.board;
    now.board = shows_.board();
    now.reduceMotion = reduceMotion_;
    // The designed display says it all: the game's own words (BALL SAVED,
    // SHOOT AGAIN, TILT) never reach it, in the breather between two either.
    now.message.clear();
    now.statusBoard = &statusBoard_;
    // The backbox's second window says the ball and the bonus multiplier
    // ("BALL {ball}  {bonus_x}X", window2BallAndMultiplierFormat).
    pack::LiveValues values;
    (void)game_->status(values);
    if (const pack::LiveValue* const times = values.find("bonus_x"); times != nullptr) {
      now.wideStatus = "BALL " + std::to_string(game_->ball()) + "  " +
                       std::to_string(times->number) + "X";
    }
    const auto burst = [this](const pack::BoardItem* item) -> SDL_Texture* {
      if (item == nullptr || item->fxSheet < 0) {
        return nullptr;
      }
      const auto art = fxTints_.find({item->fxSheet, item->fxFrame, packedTone(item->tube)});
      return art != fxTints_.end() ? art->second.get() : nullptr;
    };
    now.boardFx = burst(now.board.item);
    now.fromFx = burst(now.board.from);
  }
  std::optional<pack::JewelPattern> jewels;
  if (const pack::Message* said = shows_.message(); said != nullptr) {
    if (!shows_.boarded() && !said->title.empty()) {
      now.message = said->title;
      now.subtitle = said->subtitle;
    }
    if (!shows_.boarded() && !said->ballText.empty()) {
      now.status = said->ballText;
    }
    jewels = said->jewels;
  }
  if (const pack::BoardItem* item = now.board.item; item != nullptr) {
    jewels = item->jewels;
    now.scenes = &boardArt_;
  }
  now.spec = &spec;
  now.jewels = pack::jewelsAt(jewels.value_or(pack::JewelPattern::Progress), game_->seconds(), lit,
                              reduceMotion_, spec.presentation.policy.jewels);
  const InputState in = input();
  now.held = {in.leftFlipper, in.rightFlipper, in.plunger, in.nudgeLeft || in.nudgeUp,
              in.nudgeRight || in.nudgeUp, false};
  for (const Touch& touch : touches_) {
    now.held[static_cast<std::size_t>(pack::ControlId::Pause)] |= touch.hold == Hold::Pause;
  }
  return now;
}

void PackShell::act(const MenuResult& result) {
  if (result.command == MenuCommand::None) {
    return;
  }
  releaseControls();
  if (overClassic_ &&
      (result.command == MenuCommand::Resume || result.command == MenuCommand::NewGame ||
       result.command == MenuCommand::Tables || result.command == MenuCommand::MainMenu)) {
    // The classic game is the App's to go on with or leave.
    request_ = result.command;
    endClassic();
    return;
  }
  const auto play = [this](const std::string& id) {
    const auto at = std::ranges::find(entries_, id, &Entry::id);
    if (at == entries_.end()) {
      // The classic table is the App's: it takes up its saved game, or
      // starts one.
      noteTable(id, false);
      request_ = MenuCommand::PlayTable;
      screen_ = Screen::Closed;
      menus_->hide();
    } else {
      beginLoad(static_cast<int>(at - entries_.begin()) + 1);
    }
  };
  switch (result.command) {
    case MenuCommand::PlayTable:
      play(result.table);
      break;
    case MenuCommand::NewTable:
      if (keepScores_) {
        (void)savedGame(result.table).remove();
        (void)savedBall(result.table).remove();
      }
      play(result.table);
      if (request_ == MenuCommand::PlayTable) {
        request_ = MenuCommand::NewTable;
      }
      break;
    case MenuCommand::Classic:
      screen_ = Screen::Closed;
      menus_->hide();
      break;
    case MenuCommand::Resume:
      // Played on, the saved copy is out of date and is not offered again.
      // The ball waits until the pause has gone (frame()).
      forgetSavedGame();
      screen_ = Screen::Playing;
      menus_->leave();
      break;
    case MenuCommand::NewGame:
      if (startWipe(result.command)) {
        menus_->leave();  // The pause goes as the wings close.
      } else {
        finish(result.command);
      }
      break;
    case MenuCommand::PlayAgain:
      beginReplay();
      break;
    case MenuCommand::Initials:
      keepInitials();
      naming_ = false;
      // The next new score starts from these letters.
      menus_->model().initials = menus_->initials();
      showGameOver();
      break;
    case MenuCommand::Tables:
    case MenuCommand::MainMenu:
      if (!startWipe(result.command)) {
        finish(result.command);
      }
      break;
    case MenuCommand::ResetScores:
      resetScores();
      request_ = result.command;
      break;
    case MenuCommand::Sound:
    case MenuCommand::Music:
    case MenuCommand::VolumeDown:
    case MenuCommand::VolumeUp:
    case MenuCommand::Haptics:
    case MenuCommand::TestHaptics:
      // The App's to do. The menu stays open.
      request_ = result.command;
      break;
    case MenuCommand::NoticeSeen:
      screen_ = Screen::Playing;
      firstLook(true);
      break;
    case MenuCommand::GuideSeen:
      guideSeen_ = true;
      request_ = result.command;
      if (overClassic_) {
        endClassic();
      } else {
        // The ball waits until the guide has gone (frame()).
        screen_ = Screen::Playing;
        menus_->leave();
      }
      break;
    case MenuCommand::PrivacyPolicy:
    case MenuCommand::Tick:
      request_ = result.command;
      break;
    case MenuCommand::None:
      break;
  }
}

std::vector<PackShell::Control> PackShell::controls() const {
  std::vector<Control> out;
  if (screen_ == Screen::Loading) {
    const screen::Surface s = surface();
    out.push_back({"LOADING " + chosenTitle_ + ".", {0.0F, 0.0F, s.width, s.height}});
    return out;
  }
  if (screen_ == Screen::Playing) {
    const pack::PackLayout where = layout();
    out.push_back({"Pause", where.pause});
    if (where.launch.w > 0.0F) {
      out.push_back({"Launch", where.launch});
      out.push_back({"Nudge", where.nudge});
      if (where.nudgeRight.w > 0.0F) {
        out.push_back({"Nudge right", where.nudgeRight});
      }
    }
    return out;
  }
  for (Menus::Control& c : menus_->controls()) {
    out.push_back({std::move(c.label), c.frame});
  }
  return out;
}

void PackShell::activate(int index) {
  if (screen_ == Screen::Loading || wiping_ != MenuCommand::None) {
    return;
  }
  if (screen_ != Screen::Playing) {
    act(menus_->activate(index));
  } else if (index == 0) {
    pause(true);
  } else if (index == 1) {
    // VoiceOver's double tap cannot be held, so it draws for itself: far
    // enough for three quarters of full speed, which leaves the lane.
    const pack::TableSpec& table = game_->spec();
    const float range = table.plungerMaxSpeed - table.plungerMinSpeed;
    const float pull =
        range > 0.0F ? (0.75F * table.plungerMaxSpeed - table.plungerMinSpeed) / range : 1.0F;
    activationDraw_ =
        std::max(1, static_cast<int>(std::ceil(static_cast<double>(std::clamp(pull, 0.0F, 1.0F)) /
                                             pack::PackGame::kStepSeconds)));
  } else if (index == 2) {
    (skin_ ? latched_.nudgeLeft : latched_.nudgeUp) = true;
  } else if (index == 3) {
    latched_.nudgeRight = true;
  }
}

void PackShell::press(SDL_FingerID finger, float x, float y, std::uint64_t ns) {
  if (screen_ == Screen::Loading || wiping_ != MenuCommand::None) {
    return;
  }
  Touch touch{finger, Hold::None};
  if (screen_ == Screen::Playing) {
    const pack::PackLayout where = layout();
    if (inside(where.pause, x, y)) {
      touch.hold = Hold::Pause;
    } else if (idiom_ == screen::Idiom::Touch) {
      if (inside(where.launch, x, y)) {
        touch.hold = Hold::Launch;
        latched_.plunger = true;
      } else if (inside(where.nudge, x, y)) {
        // Designed tables have a button for each side.
        touch.hold = skin_ ? Hold::NudgeLeft : Hold::Nudge;
        (skin_ ? latched_.nudgeLeft : latched_.nudgeUp) = true;
      } else if (inside(where.nudgeRight, x, y)) {
        touch.hold = Hold::NudgeRight;
        latched_.nudgeRight = true;
      } else if (!inside(where.hud, x, y) &&
                 (inside(where.flipperLeft, x, y) || inside(where.flipperRight, x, y))) {
        const bool left = inside(where.flipperLeft, x, y);
        touch.hold = left ? Hold::Left : Hold::Right;
        (left ? latched_.leftFlipper : latched_.rightFlipper) = true;
        sense_.touch(!left, ns);
        flipped_ = true;
      }
    }
  } else {
    touch.hold = Hold::Menu;
    menus_->pointerDown(x, y);
  }
  touches_.push_back(touch);
}

void PackShell::release(SDL_FingerID finger, float x, float y, bool cancelled) {
  const auto it = std::ranges::find(touches_, finger, &Touch::finger);
  if (it == touches_.end()) {
    return;
  }
  // The system taking the only finger off the plunger is not letting go.
  if (cancelled && it->hold == Hold::Launch && !keys_.plunger && game_ &&
      std::ranges::count(touches_, Hold::Launch, &Touch::hold) == 1) {
    game_->abandonPlunger();
    latched_.plunger = false;
  }
  const Touch touch = *it;
  touches_.erase(it);
  // A menu button acts when the finger lifts from the one it went down on.
  if (touch.hold == Hold::Menu) {
    act(menus_->pointerUp(x, y, cancelled));
  } else if (!cancelled && touch.hold == Hold::Pause && inside(layout().pause, x, y)) {
    pause(true);
  }
}

void PackShell::key(const SDL_KeyboardEvent& event) {
  const bool down = event.down;
  const auto pressed = [this, down, &event](bool right) {
    if (down && !event.repeat) {
      sense_.key(right);
    }
  };
  const auto held = [down](bool& value, bool& latch) {
    value = down;
    latch = latch || down;
  };
  if (screen_ == Screen::Playing) {
    switch (event.scancode) {
      case SDL_SCANCODE_Z:
      case SDL_SCANCODE_LSHIFT:
        held(keys_.leftFlipper, latched_.leftFlipper);
        pressed(false);
        flipped_ = true;
        return;
      case SDL_SCANCODE_SLASH:
      case SDL_SCANCODE_RSHIFT:
        held(keys_.rightFlipper, latched_.rightFlipper);
        pressed(true);
        flipped_ = true;
        return;
      case SDL_SCANCODE_SPACE:
        held(keys_.plunger, latched_.plunger);
        return;
      case SDL_SCANCODE_X:
        held(keys_.nudgeLeft, latched_.nudgeLeft);
        return;
      case SDL_SCANCODE_PERIOD:
        held(keys_.nudgeRight, latched_.nudgeRight);
        return;
      case SDL_SCANCODE_UP:
        held(keys_.nudgeUp, latched_.nudgeUp);
        return;
      default:
        break;
    }
    if (down && !event.repeat &&
        (event.key == SDLK_ESCAPE || event.key == SDLK_F3 || event.scancode == SDL_SCANCODE_P)) {
      pause(true);
    }
    return;
  }
  if (screen_ != Screen::Loading && wiping_ == MenuCommand::None) {
    act(menus_->key(event));
  }
}

void PackShell::handleEvent(const SDL_Event& event) {
  const screen::Surface s = surface();
  switch (event.type) {
    case SDL_EVENT_KEY_DOWN:
    case SDL_EVENT_KEY_UP:
      key(event.key);
      break;
    case SDL_EVENT_FINGER_DOWN:
      press(event.tfinger.fingerID, event.tfinger.x * s.width, event.tfinger.y * s.height,
            event.tfinger.timestamp);
      break;
    case SDL_EVENT_FINGER_UP:
    case SDL_EVENT_FINGER_CANCELED:
      release(event.tfinger.fingerID, event.tfinger.x * s.width, event.tfinger.y * s.height,
              event.type == SDL_EVENT_FINGER_CANCELED);
      break;
    case SDL_EVENT_MOUSE_BUTTON_DOWN:
    case SDL_EVENT_MOUSE_BUTTON_UP:
      // A mouse standing in for a finger has already come as one.
      if (idiom_ == screen::Idiom::Desktop && event.button.which != SDL_TOUCH_MOUSEID &&
          event.button.button == SDL_BUTTON_LEFT) {
        if (event.type == SDL_EVENT_MOUSE_BUTTON_DOWN) {
          press(kMouse, event.button.x, event.button.y);
        } else {
          release(kMouse, event.button.x, event.button.y, false);
        }
      }
      break;
    case SDL_EVENT_FINGER_MOTION:
      for (const Touch& touch : touches_) {
        if (touch.finger == event.tfinger.fingerID && touch.hold == Hold::Menu) {
          menus_->pointerMove(event.tfinger.x * s.width, event.tfinger.y * s.height);
        }
      }
      break;
    case SDL_EVENT_MOUSE_MOTION:
      if (idiom_ == screen::Idiom::Desktop && event.motion.which != SDL_TOUCH_MOUSEID) {
        menus_->pointerMove(event.motion.x, event.motion.y);
      }
      break;
    case SDL_EVENT_WINDOW_FOCUS_LOST:
    case SDL_EVENT_WINDOW_MINIMIZED:
    case SDL_EVENT_WILL_ENTER_BACKGROUND:
    case SDL_EVENT_TERMINATING:
      // The system may end the application without another word.
      keepInitials();
      pause();
      if (event.type == SDL_EVENT_TERMINATING) {
        suspend();
      }
      break;
    default:
      break;
  }
}

InputState PackShell::input() const noexcept {
  InputState in = keys_;
  for (const Touch& touch : touches_) {
    in.leftFlipper = in.leftFlipper || touch.hold == Hold::Left;
    in.rightFlipper = in.rightFlipper || touch.hold == Hold::Right;
    in.plunger = in.plunger || touch.hold == Hold::Launch;
    in.nudgeUp = in.nudgeUp || touch.hold == Hold::Nudge;
    in.nudgeLeft = in.nudgeLeft || touch.hold == Hold::NudgeLeft;
    in.nudgeRight = in.nudgeRight || touch.hold == Hold::NudgeRight;
  }
  // A press shorter than a frame still reaches one step.
  in.leftFlipper = in.leftFlipper || latched_.leftFlipper;
  in.rightFlipper = in.rightFlipper || latched_.rightFlipper;
  in.plunger = in.plunger || latched_.plunger || activationDraw_ > 0;
  in.nudgeLeft = in.nudgeLeft || latched_.nudgeLeft;
  in.nudgeRight = in.nudgeRight || latched_.nudgeRight;
  in.nudgeUp = in.nudgeUp || latched_.nudgeUp;
  in.leftStrength = sense_.strength(false);
  in.rightStrength = sense_.strength(true);
  return in;
}

bool PackShell::startWipe(MenuCommand command) {
  if (!curtain_ || curtainJob_) {
    return false;
  }
  wiping_ = command;
  if (command == MenuCommand::NewGame) {
    wipe_.wipe(reduceMotion_, reduceMotion_ ? 0.11 : 0.26, reduceMotion_ ? 0.04 : 0.10,
               reduceMotion_ ? 0.11 : 0.32);
  } else {
    wipe_.wipe(reduceMotion_, reduceMotion_ ? 0.12 : 0.28, reduceMotion_ ? 0.04 : 0.12,
               reduceMotion_ ? 0.12 : 0.32);
  }
  return true;
}

void PackShell::stepWipe(double seconds) {
  if (!wipe_.active()) {
    return;
  }
  // A held-up frame does not throw the wings across the screen.
  const unsigned events = wipe_.step(std::clamp(seconds, 0.0, 0.05), pack::LoadCurtain::Load::Ready);
  const auto play = [this](const pack::Clip& clip) {
    if (!clip.samples.empty()) {
      sound_.mixer().play(clip, 1.0F);
    }
  };
  if ((events & pack::LoadCurtain::kCurtainSound) != 0) {
    play(curtain_->wingsClose);
  }
  if ((events & pack::LoadCurtain::kOpenSound) != 0) {
    play(curtain_->wingsOpen);
  }
  if ((events & pack::LoadCurtain::kReveal) != 0) {
    const MenuCommand command = std::exchange(wiping_, MenuCommand::None);
    finish(command);
  }
}

void PackShell::finish(MenuCommand command) {
  if (command == MenuCommand::NewGame) {
    keepScore();
    forgetSavedGame();
    newGame();
    menus_->hide();
    return;
  }
  // The game waits for the next visit.
  if (saveGame()) {
    game_.reset();
  }
  if (command == MenuCommand::Tables) {
    openPicker();
  } else {
    openMain(false);
  }
  if (wipe_.active()) {
    menus_->settle();  // The wings open on the page as it stands.
  }
}

void PackShell::sensePresses() {
  // Running while a game is on a touch screen, so that how the device is held
  // is known before the first tap.
  const bool wanted = press::kTouchStrengthFromMotion && idiom_ == screen::Idiom::Touch &&
                      screen_ == Screen::Playing;
  sense_.setSensor(ios::setMotion(wanted));
  std::array<press::MotionSample, 32> samples{};
  const std::size_t count = ios::takeMotion(samples);
  for (std::size_t i = 0; i < count; ++i) {
    sense_.add(samples[i]);
  }
  sense_.settle(SDL_GetTicksNS());
  sound_.setPresses({sense_.strength(false), sense_.pending(false)},
                    {sense_.strength(true), sense_.pending(true)});
}

PackShell::Cues PackShell::frame(double seconds, bool reduceMotion) {
  Cues cues;
  lights_.setReduceMotion(reduceMotion);
  shows_.setReduceMotion(reduceMotion);
  trail_.setReduceMotion(reduceMotion);
  reduceMotion_ = reduceMotion;
  transitionTime_ += std::clamp(seconds, 0.0, 0.1);
  // A phone or tablet whose screen becomes a much different one (folded,
  // unfolded, turned) has moved the flippers from under the player's hands:
  // the ball waits, as on the classic table.
  const screen::Surface now = surface();
  const auto differs = [](float before, float after) {
    return std::abs(after - before) > 0.2F * std::min(before, after);
  };
  if (idiom_ == screen::Idiom::Touch && shownWidth_ > 0.0F &&
      (differs(shownWidth_, now.width) || differs(shownHeight_, now.height))) {
    pause();
  }
  shownWidth_ = now.width;
  shownHeight_ = now.height;
  stepLoading(seconds);
  stepWipe(seconds);
  stepMenus(seconds, reduceMotion);
  sound_.mixer().setPaused(screen_ == Screen::Paused);
  // As on the classic table (PauseClock): the first frame after standing
  // still, or after loading a table, adds no time.
  // The ball waits for a menu on its way out; what the player presses
  // meanwhile is kept for its first step.
  const bool halted = !game_ || screen_ == Screen::Paused || screen_ == Screen::Picker ||
                      screen_ == Screen::Loading || menus_->leaving() || wipe_.active();
  const double simulated = clock_.simulated(seconds, halted);
  if (halted) {
    (void)ios::setMotion(false);
    return cues;
  }
  const int count = timestep_.advance(simulated);
  sensePresses();
  shows_.setAttract(screen_ == Screen::Over);
  // A callout holds longer on the upright bar.
  shows_.setStrip(skin_ && designed().strip.w > 0.0F);
  for (int i = 0; i < count; ++i) {
    if (i + 1 == count) {
      keepPrevious();
    }
    const InputState in = screen_ == Screen::Playing ? input() : InputState{};
    game_->step(in);
    latched_ = {};
    cues.ballHit = std::max(cues.ballHit, game_->flipperHit());
    if (activationDraw_ > 0 && screen_ == Screen::Playing) {
      --activationDraw_;
    }
    shows_.setBest(std::max(scores_.best(), game_->score()));
    shows_.observe(*game_);
    if (!game_->ballAwaitingLaunch() || game_->plungerPull() > 0.0F) {
      idleSince_ = -1.0;
    } else if (idleSince_ < 0.0) {
      idleSince_ = game_->seconds();
    }
    for (std::size_t k = 0; k < game_->sounds().size(); ++k) {
      const std::string& cue = game_->sounds()[k];
      // "kind:element" plays the element's own sound and feels like its kind.
      const std::size_t colon = cue.find(':');
      const std::string_view kind = std::string_view(cue).substr(0, colon);
      cues.riserHit = cues.riserHit || kind == "riser";
      // A flipper's vibration is its own, by how hard it was pressed.
      if (kind == "flipper") {
        const std::string_view id = game_->soundElement(k);
        const int element = game_->spec().findElement(id);
        if (element >= 0) {
          flipWaiting_[game_->spec().elements[static_cast<std::size_t>(element)].rightSide] = true;
        } else {
          flipWaiting_[0] = flipWaiting_[0] || in.leftFlipper;
          flipWaiting_[1] = flipWaiting_[1] || in.rightFlipper;
        }
      } else {
        cues.felt |= soundBit(synthFor(kind));
      }
      // The game's synthesised sounds stand in only for a table with no
      // effects of its own: they are never mixed in with a table's.
      if (!sound_.hasEffects() && !shows_.replaces(*game_, k)) {
        cues.synth |= soundBit(synthFor(kind));
      }
    }
    sound_.step(*game_, &shows_);
    scoreAtOnce_ = scoreAtOnce_ || std::ranges::any_of(game_->moments(), [](const auto& m) {
                     return m.name == "drain" || m.name == "bonus" || m.name == "tilt" ||
                            m.name == "game_over";
                   });
    // Before any change of music, so that a new song starts as asked.
    sound_.tracks(game_->tracks());
    // A show's "stop" or own music lasts until the table's changes, or the
    // next ball.
    const bool nextBall = showMusic_ && std::ranges::any_of(game_->moments(), [](const auto& m) {
                            return m.name == "ball";
                          });
    if (game_->music() != music_ || nextBall) {
      music_ = game_->music();
      showMusic_ = false;
      sound_.music(music_);
    }
    stepShows();
  }
  // Heard and felt once the press has been measured.
  sound_.playWaiting();
  for (std::size_t side = 0; side < flipWaiting_.size(); ++side) {
    if (flipWaiting_[side] && !sense_.pending(side != 0)) {
      flipWaiting_[side] = false;
      cues.flipped[side] = sense_.strength(side != 0);
    }
  }
  statusBoard_.advance(*game_, shows_, simulated, reduceMotion);
  if (count > 0) {
    sound_.roll(game_->rolling());
  }
  rollScore(seconds);
  // The score is kept as the last ball drains: the application may be quit
  // during the count, and no unfinished game is then left behind.
  if (game_->countingOut() && !scoreKept_) {
    keepScore();
    forgetSavedGame();
  }
  if (screen_ == Screen::Playing && game_->gameOver()) {
    keepScore();
    forgetSavedGame();
    releaseControls();
    screen_ = Screen::Over;
    ++finishedGames_;
    refreshTables();
    MenuModel& model = menus_->model();
    model.active = playingEntry_.id;
    model.score = game_->score();
    model.best = scores_.best();
    model.newBest = newBest_;
    // ui.json moments: the five best of every table are asked for initials.
    naming_ = keepScores_ && place_ < HighScores::kCapacity;
    if (naming_) {
      menus_->show("initials");
    } else {
      showGameOver();
    }
  }
  return cues;
}

void PackShell::keepPrevious() {
  for (std::size_t i = 0; i < previousBalls_.size(); ++i) {
    previousBalls_[i] = game_->ballAt(i);
  }
  previousSprites_.resize(game_->spec().sprites.size());
  for (std::size_t i = 0; i < previousSprites_.size(); ++i) {
    previousSprites_[i] = game_->sprite(i);
  }
  previousStep_ = game_->stepCount();
}

void PackShell::stepShows() {
  trail_.observe(*game_, shows_.trail());
  lights_.observe(*game_, &shows_);
  for (std::size_t i = 0; i < shows_.sounds().size(); ++i) {
    sound_.showSound(shows_.sounds()[i], shows_.soundX(i));
  }
  if (const auto music = shows_.music()) {
    sound_.music(*music);
    showMusic_ = true;
  }
  // The wash comes and goes as the table's light does: never at once.
  if (deck::masked(game_->spec())) {
    // The strength is the design's, worked out as it is drawn, and this is
    // only how far the colour has come in, 0 to 1.
    tint_ = lights_.room().tint;
    tintAlpha_ = lights_.room().share;
    return;
  }
  const float wash = game_->spec().presentation.tintWash;
  float wanted = 0.0F;
  if (const auto tint = shows_.tint()) {
    tint_ = *tint;
    wanted = wash * std::max(0.25F, lights_.deck());
  }
  tintAlpha_ += std::clamp(wanted - tintAlpha_, -wash / 60.0F, wash / 24.0F);
}

void PackShell::rollScore(double seconds) {
  roll_.advance(game_->score(), seconds,
                scoreAtOnce_ || game_->countingOut() || game_->gameOver(), reduceMotion_,
                skin_ ? skin_->countUp() : pack::CountUp{});
  scoreAtOnce_ = false;
}

void PackShell::glow(float x, float y, float radius, pack::Tone colour, float alpha, bool rays,
                     bool additive) {
  SDL_Texture* const art = rays ? starGlow_.get() : softGlow_.get();
  if (art == nullptr || radius <= 0.0F || alpha <= 0.0F) {
    return;
  }
  SDL_SetTextureBlendMode(art, additive ? SDL_BLENDMODE_ADD : SDL_BLENDMODE_BLEND);
  SDL_SetTextureColorMod(art, colour.red, colour.green, colour.blue);
  SDL_SetTextureAlphaModFloat(art, std::min(1.0F, alpha));
  const SDL_FRect to{x - radius, y - radius, 2.0F * radius, 2.0F * radius};
  renderPicture(renderer_, art, nullptr, &to);
}

// The glow that breathes on the cabinet's tubes and the bulbs that chase over
// its arch (tables/render_shows.py).
void PackShell::drawBoardLights(const pack::DesignScreen& where, const PackSkin::Readout& now) {
  const screen::Rect& r = where.panel;
  if (now.rules == nullptr || r.w <= 0.0F) {
    return;
  }
  const pack::BoardItem* const item = now.board.item;
  const double t = game_->seconds();
  const auto light = [&](float x, float y, float radius, pack::Tone colour, float alpha,
                         float core, bool rays) {
    glow(x, y, radius, colour, alpha, rays, true);
    if (flashCore_) {
      const SDL_FRect middle{x - radius, y - radius, 2.0F * radius, 2.0F * radius};
      SDL_SetTextureBlendMode(flashCore_.get(), SDL_BLENDMODE_ADD);
      SDL_SetTextureAlphaModFloat(flashCore_.get(), alpha * core * 140.0F / 255.0F);
      SDL_RenderTexture(renderer_, flashCore_.get(), nullptr, &middle);
    }
  };
  // Within the flash limit whatever the design says; slow with less motion.
  const float hz = now.reduceMotion
                       ? 0.4F
                       : std::min(2.2F, item != nullptr && item->tubeHz > 0.0F ? item->tubeHz : 1.8F);
  const float pulse = 0.5F + 0.5F * static_cast<float>(std::sin(t * 6.283185307179586 *
                                                               static_cast<double>(hz)));
  if (pulse > 0.15F) {
    const pack::Tone tone = item != nullptr ? item->tube : pack::Tone{0, 245, 255};
    for (const Vec2 at : {Vec2{0.16F, 0.25F}, Vec2{0.84F, 0.25F}, Vec2{0.16F, 0.60F},
                          Vec2{0.84F, 0.60F}}) {
      light(r.x + r.w * at.x, r.y + r.h * at.y, r.h * 44.0F / 844.0F, tone, 0.45F * pulse, 0.25F,
            false);
    }
  }
  const float chase = item != nullptr && item->marqueeHz > 0.0F
                          ? item->marqueeHz
                          : game_->spec().presentation.marqueeHz;
  for (std::size_t i = 0; i < pack::kArchBulbs; ++i) {
    if (now.reduceMotion || pack::archBulbLit(i, t, chase)) {
      const float angle = (-150.0F + 20.0F * static_cast<float>(i)) * 3.14159265F / 180.0F;
      light(r.x + r.w * (0.5F + 0.34F * std::cos(angle)),
            r.y + r.h * (0.145F + 0.085F * std::sin(angle)), r.h * 22.0F / 844.0F,
            {255, 224, 96}, now.reduceMotion ? 0.65F * 0.7F : 0.65F, 0.75F, true);
    }
  }
}

void PackShell::drawFx(const SDL_FRect& area, bool underBalls) {
  const pack::TableSpec& spec = game_->spec();
  const float scale = area.w / spec.width;
  const Vec2 shake = shows_.shake() * spec.presentation.policy.kick.drawn(scale);
  for (const pack::PackShows::FxView& fx : shows_.fx()) {
    if (fx.underBalls != underBalls) {
      continue;
    }
    const pack::Sheet& sheet = spec.sheets[static_cast<std::size_t>(fx.sheet)];
    // A coloured effect's frame is baked in its colour.
    const auto baked = fx.coloured ? fxTints_.find({fx.sheet, fx.frame, packedTone(fx.colour)})
                                   : fxTints_.end();
    const bool tinted = baked != fxTints_.end() && baked->second;
    SDL_Texture* const art = tinted ? baked->second.get() : texture(sheet.image);
    float w = 0.0F;
    float h = 0.0F;
    if (art == nullptr || !SDL_GetTextureSize(art, &w, &h)) {
      continue;
    }
    const float cellW = tinted ? w : w / static_cast<float>(sheet.columns);
    const float cellH = tinted ? h : h / static_cast<float>(sheet.rows);
    const SDL_FRect from{tinted ? 0.0F : cellW * static_cast<float>(fx.frame % sheet.columns),
                         tinted ? 0.0F : cellH * static_cast<float>(fx.frame / sheet.columns),
                         cellW, cellH};
    const SDL_FRect to{area.x + (fx.at.x + shake.x - fx.width * 0.5F) * scale,
                       area.y + (fx.at.y + shake.y - fx.height * 0.5F) * scale, fx.width * scale,
                       fx.height * scale};
    SDL_SetTextureBlendMode(art, fx.additive ? SDL_BLENDMODE_ADD : SDL_BLENDMODE_BLEND);
    const pack::Tone mod = tinted ? pack::Tone{} : fx.colour;
    SDL_SetTextureColorMod(art, mod.red, mod.green, mod.blue);
    SDL_SetTextureAlphaModFloat(art, fx.alpha);
    renderPictureRotated(renderer_, art, &from, &to, static_cast<double>(fx.angle), nullptr,
                             SDL_FLIP_NONE);
    SDL_SetTextureBlendMode(art, SDL_BLENDMODE_BLEND);
    SDL_SetTextureColorMod(art, 255, 255, 255);
    SDL_SetTextureAlphaModFloat(art, 1.0F);
  }
}

void PackShell::drawPopups(const SDL_FRect& area) {
  const pack::TableSpec& spec = game_->spec();
  const float scale = area.w / spec.width;
  for (const pack::PackShows::PopupView& p : shows_.popups()) {
    PackSkin::Popup what;
    what.words = p.text;
    what.sub = p.subtext;
    what.x = area.x + p.at.x * scale;
    what.y = area.y + p.at.y * scale;
    what.height = p.size * scale;
    what.subHeight = p.subSize * scale;
    const float margin = spec.presentation.policy.margin;
    what.width = margin > 0.0F ? area.w - 2.0F * margin * scale : area.w * 0.88F;
    what.alpha = p.alpha;
    what.colour = p.colour;
    what.accent = p.accent;
    what.pill = p.pill;
    what.slot = p.slot;
    what.serial = p.serial;
    if (skin_) {
      skin_->popup(renderer_, what);
    } else {
      // A table without its own lettering.
      line(renderer_, p.text, what.x, what.y, what.height / 8.0F, what.width,
           {p.colour.red, p.colour.green, p.colour.blue, static_cast<Uint8>(p.alpha * 255.0F)});
    }
  }
}

void PackShell::drawTable(const SDL_FRect& where) {
  const pack::TableSpec& spec = game_->spec();
  const float scale = where.w / spec.width;
  lights_.setScale(scale);
  // A show's shake moves the picture, not the frame it is seen through.
  const Vec2 shake = shows_.shake() * spec.presentation.policy.kick.drawn(scale);
  const SDL_FRect area{where.x + shake.x * scale, where.y + shake.y * scale, where.w, where.h};
  const pack::Presentation& pres = spec.presentation;
  const auto place = [&](float x, float y, float w, float h) {
    return SDL_FRect{area.x + x * scale, area.y + y * scale, w * scale, h * scale};
  };
  // Draws part of a picture, moved and turned as its pose says.
  const auto posed = [&](SDL_Texture* art, const SDL_FRect* from, float x, float y, float w,
                         float h, const pack::Pose& pose) {
    const SDL_FRect to = place(x + pose.offset.x, y + pose.offset.y, w, h);
    const SDL_FPoint about{(pose.pivot.x - x) * scale, (pose.pivot.y - y) * scale};
    const double degrees = static_cast<double>(pose.angle) * 180.0 / 3.141592653589793;
    renderPictureRotated(renderer_, art, from, &to, degrees, &about, SDL_FLIP_NONE);
  };
  // The picture lies between the last two steps: without this a 165 Hz screen
  // shows the same one in a quarter of its frames, and a 120 Hz one can show
  // none or two steps a frame. Not when the snapshot is from another step (a
  // new or restored game).
  const bool between = previousStep_ + 1 == game_->stepCount() &&
                       previousSprites_.size() == spec.sprites.size();
  const auto alpha = static_cast<float>(timestep_.alpha());
  // Further than a ball can travel in a step: it was moved, so is not slid.
  const float jump = spec.ballRadius * 3.0F;
  std::array<std::optional<pack::Ball>, pack::kMaxBalls> balls{};
  for (std::size_t i = 0; i < balls.size(); ++i) {
    balls[i] = game_->ballAt(i);
    const auto& was = previousBalls_[i];
    if (!between || !balls[i] || !was ||
        std::hypot(balls[i]->shown.x - was->shown.x, balls[i]->shown.y - was->shown.y) > jump) {
      continue;
    }
    // One that is only seen in one of the two steps has the look of that step:
    // it fades where it was, and does not slide into what comes after.
    if (balls[i]->alpha <= 0.0F || was->alpha <= 0.0F) {
      const float left = std::lerp(was->alpha, balls[i]->alpha, alpha);
      if (balls[i]->alpha <= 0.0F) {
        balls[i] = was;
      }
      balls[i]->alpha = left;
      continue;
    }
    balls[i]->shown.x = std::lerp(was->shown.x, balls[i]->shown.x, alpha);
    balls[i]->shown.y = std::lerp(was->shown.y, balls[i]->shown.y, alpha);
    balls[i]->z = std::lerp(was->z, balls[i]->z, alpha);
    balls[i]->scale = std::lerp(was->scale, balls[i]->scale, alpha);
    balls[i]->alpha = std::lerp(was->alpha, balls[i]->alpha, alpha);
    balls[i]->light = std::lerp(was->light, balls[i]->light, alpha);
    if (balls[i]->tintMix <= 0.0F) {
      balls[i]->tint = was->tint;
    }
    balls[i]->tintMix = std::lerp(was->tintMix, balls[i]->tintMix, alpha);
    // The layer changes when the picture gets there, not a step before.
    balls[i]->zLayer = was->zLayer;
    balls[i]->shadowLayer = was->shadowLayer;
  }
  // A ribbon starts where its ball is drawn, not at the newest step.
  std::vector<pack::PackTrail::Streak> ribbons(trail_.ribbons().begin(), trail_.ribbons().end());
  for (pack::PackTrail::Streak& streak : ribbons) {
    if (const auto& ball = balls[streak.slot]; ball && between) {
      streak.startAt(ball->shown,
                     (1.0F - alpha) * static_cast<float>(pack::PackGame::kStepSeconds));
    }
  }
  // Flashers are drawn after both levels, over ramps and toys.
  constexpr int kOverAll = 2;
  const auto drawLamp = [&](std::size_t i) {
    const pack::Lamp& lamp = spec.lamps[i];
    pack::LampLook look = lights_.look(i);
    // A hand-over's pulse lights it for its time.
    for (const pack::Pulse& pulse : game_->pulses()) {
      const pack::LampPulse& p = *pulse.pulse;
      if (std::ranges::find(p.lamps, static_cast<int>(i)) != p.lamps.end() &&
          game_->secondsSince(pulse.born) < p.seconds && p.peak >= look.level) {
        look.level = p.peak;
        look.red = p.colour.red;
        look.green = p.colour.green;
        look.blue = p.colour.blue;
      }
    }
    const bool flasher = lamp.id.starts_with("flasher_");
    // How the table's presentation draws a lamp, over the lamp's own values.
    const bool own = pres.lamps && !flasher;
    const float offAlpha = own ? pres.unlitAlpha : lamp.offAlpha;
    const float offShade = own ? pres.unlitBrightness : lamp.offShade;
    const float onAlpha = own ? pres.litAlpha : 1.0F;
    const float extra = own ? std::max(0.0F, pres.litBrightness - 1.0F) : lamp.glow;
    if (look.level <= 0.0F && offAlpha <= 0.0F) {
      return;
    }
    SDL_Texture* const art = texture(lamp.image);
    float w = 0.0F;
    float h = 0.0F;
    if (art == nullptr || !SDL_GetTextureSize(art, &w, &h)) {
      return;
    }
    const float cellW = w / static_cast<float>(lamp.columns);
    const float cellH = h / static_cast<float>(lamp.rows);
    const SDL_FRect from{cellW * static_cast<float>(lamp.frame % lamp.columns),
                         cellH * static_cast<float>(lamp.frame / lamp.columns), cellW, cellH};
    const SDL_FRect to = place(lamp.x, lamp.y, lamp.w, lamp.h);
    const bool arrow = own && lamp.id.starts_with("lamp_shot_") && lamp.id.ends_with("_arrow");
    const float cx = to.x + to.w * 0.5F;
    const float cy = to.y + to.h * 0.5F;
    const pack::Tone tone{look.red, look.green, look.blue};
    const auto arrowHalo = [&] {
      const float radius = pres.arrowHaloRadius > 0.0F ? pres.arrowHaloRadius : pres.haloRadius;
      if (look.level > 0.0F && radius > 0.0F) {
        glow(cx, cy, to.w * 0.5F * radius, tone,
             (pres.arrowHaloRadius > 0.0F ? pres.arrowHaloAlpha : pres.haloAlpha) * look.level,
             false);
      }
    };
    // A lit shot arrow stands in a dark rim: its own shape, wider all round,
    // over its halo, which would otherwise wash the rim out.
    // The table's own rim, else the shared policy's.
    const bool mine = pres.arrowCollarPx > 0.0F;
    const float collar = mine ? pres.arrowCollarPx : pres.policy.collarPx;
    const pack::Tone edge = mine ? pres.arrowCollar : pres.policy.collar;
    const float edgeAlpha = mine ? pres.arrowCollarAlpha : pres.policy.collarAlpha;
    const bool collared = arrow && collar > 0.0F && look.level > 0.0F;
    if (collared) {
      arrowHalo();
      const float rim = collar * scale;
      const SDL_FRect wider{to.x - rim, to.y - rim, to.w + 2.0F * rim, to.h + 2.0F * rim};
      SDL_SetTextureColorMod(art, edge.red, edge.green, edge.blue);
      SDL_SetTextureAlphaModFloat(art, edgeAlpha * look.level);
      renderPictureRotated(renderer_, art, &from, &wider, static_cast<double>(lamp.angle),
                               nullptr, SDL_FLIP_NONE);
    }
    const float shade = offShade + (1.0F - offShade) * look.level;
    const auto shaded = [shade](std::uint8_t c) {
      return static_cast<std::uint8_t>(static_cast<float>(c) * shade + 0.5F);
    };
    // A flasher's dome keeps its own colours; its light's colour is the flare's.
    const pack::Tone over = flasher ? pack::Tone{} : tone;
    SDL_SetTextureColorMod(art, shaded(over.red), shaded(over.green), shaded(over.blue));
    SDL_SetTextureAlphaModFloat(art, offAlpha + (onAlpha - offAlpha) * look.level);
    renderPictureRotated(renderer_, art, &from, &to, static_cast<double>(lamp.angle),
                             nullptr, SDL_FLIP_NONE);
    if (extra > 0.0F && look.level > 0.0F) {
      SDL_SetTextureBlendMode(art, SDL_BLENDMODE_ADD);
      SDL_SetTextureAlphaModFloat(art, extra * look.level);
      renderPictureRotated(renderer_, art, &from, &to, static_cast<double>(lamp.angle),
                               nullptr, SDL_FLIP_NONE);
      SDL_SetTextureBlendMode(art, SDL_BLENDMODE_BLEND);
    }
    // The same picture may be shown elsewhere in its own colours.
    SDL_SetTextureColorMod(art, 255, 255, 255);
    SDL_SetTextureAlphaModFloat(art, 1.0F);
    if (look.level <= 0.0F) {
      return;
    }
    if (flasher) {
      const float bloom = look.bloom > 0.0F ? look.bloom : pres.bloomRadius;
      glow(cx, cy, bloom * scale, tone, pres.bloomAlpha * look.level, pres.bloomRays);
      if (flashCore_ && bloom > 0.0F) {
        // As the design adds it: 140 of 255 by the flare's 0.78 and gain 1.08.
        const float radius = bloom * scale;
        const SDL_FRect middle{cx - radius, cy - radius, 2.0F * radius, 2.0F * radius};
        SDL_SetTextureBlendMode(flashCore_.get(), SDL_BLENDMODE_ADD);
        SDL_SetTextureAlphaModFloat(flashCore_.get(), std::min(1.0F, 0.4626F * look.level));
        SDL_RenderTexture(renderer_, flashCore_.get(), nullptr, &middle);
      }
    } else if (arrow) {
      if (!collared) {
        arrowHalo();
      }
    } else if (own && pres.haloRadius > 0.0F) {
      glow(cx, cy, to.w * 0.5F * pres.haloRadius, tone, pres.haloAlpha * look.level, false);
    }
  };
  const auto lamps = [&](int level) {
    for (std::size_t i = 0; i < spec.lamps.size(); ++i) {
      const pack::Lamp& lamp = spec.lamps[i];
      if (lamp.id.starts_with("flasher_") ? level == kOverAll : lamp.layer == level) {
        drawLamp(i);
      }
    }
  };
  // A sprite, or one of the pictures it is made of.
  const auto drawSprite = [&](std::size_t i, int part) {
        const pack::Sprite& sprite = spec.sprites[i];
        pack::SpriteState state = game_->sprite(i);
        if (between) {
          const pack::Pose& was = previousSprites_[i].pose;
          pack::Pose& pose = state.pose;
          pose.offset.x = std::lerp(was.offset.x, pose.offset.x, alpha);
          pose.offset.y = std::lerp(was.offset.y, pose.offset.y, alpha);
          state.top = std::lerp(previousSprites_[i].top, state.top, alpha);
          // The short way round: a spinning sprite's angle wraps.
          pose.angle = was.angle + std::remainder(pose.angle - was.angle, 6.2831853F) * alpha;
        }
        constexpr float kRadians = 3.14159265F / 180.0F;
        if (const int frame = shows_.spriteFrame(i); frame >= 0) {
          state.frame = frame;
        }
        if (const auto angle = shows_.spriteAngle(i)) {
          state.pose.angle =
              std::lerp(state.pose.angle, *angle * kRadians, shows_.spriteAngleShare(i));
        }
        state.pose.angle += shows_.spriteSpin(i) * kRadians;
        if (reduceMotion_ && sprite.follow == pack::Sprite::Follow::Plunger) {
          // No overshoot past the rest.
          state.pose.offset.y = std::max(state.pose.offset.y, -spec.plunger.calmOvershoot);
          state.glow *= spec.plunger.glowCalm;
          if (state.bottom > 0.0F) {
            state.top = std::max(state.top, spec.plunger.springTop - spec.plunger.calmOvershoot);
          }
        }
        if (!reduceMotion_) {
          state.pose.offset.y += game_->spriteBob(i);
        }
        const pack::SpriteLayer* const own =
            part < 0 ? nullptr : &sprite.layers[static_cast<std::size_t>(part)];
        SDL_Texture* const art = texture(own == nullptr ? sprite.image : own->image);
        float w = 0.0F;
        float h = 0.0F;
        if (!state.visible || art == nullptr || !SDL_GetTextureSize(art, &w, &h)) {
          return;
        }
        if (own != nullptr) {
          SDL_SetTextureAlphaModFloat(art, own->opacity);
          if (own->additive) {
            SDL_SetTextureBlendMode(art, SDL_BLENDMODE_ADD);
          }
        }
        const float cellW = w / static_cast<float>(sprite.columns);
        const float cellH = h / static_cast<float>(sprite.rows);
        const SDL_FRect from{cellW * static_cast<float>(state.frame % sprite.columns),
                             cellH * static_cast<float>(state.frame / sprite.columns), cellW,
                             cellH};
        // Swelling, it grows about its pivot.
        const float size =
            game_->spriteSize(i) * (reduceMotion_ ? 1.0F : game_->spritePulse(i));
        if (state.bottom > 0.0F) {
          // A spring: its picture from one end to the other.
          const SDL_FRect to = place(sprite.x, state.top, sprite.w, state.bottom - state.top);
          renderPicture(renderer_, art, &from, &to);
          if (state.glow > 0.0F) {
            SDL_SetTextureBlendMode(art, SDL_BLENDMODE_ADD);
            SDL_SetTextureColorMod(art, spec.plunger.glow.red, spec.plunger.glow.green,
                                   spec.plunger.glow.blue);
            SDL_SetTextureAlphaModFloat(art, state.glow);
            renderPicture(renderer_, art, &from, &to);
            SDL_SetTextureColorMod(art, 255, 255, 255);
            SDL_SetTextureAlphaModFloat(art, 1.0F);
            SDL_SetTextureBlendMode(art, SDL_BLENDMODE_BLEND);
          }
        } else {
          posed(art, &from, sprite.pivot.x + (sprite.x - sprite.pivot.x) * size,
                sprite.pivot.y + (sprite.y - sprite.pivot.y) * size, sprite.w * size,
                sprite.h * size, state.pose);
        }
        if (own != nullptr) {
          SDL_SetTextureAlphaModFloat(art, 1.0F);
          SDL_SetTextureBlendMode(art, SDL_BLENDMODE_BLEND);
        }
  };
  const auto drawDot = [&](const pack::PackTrail::Dot& dot) {
    glow(area.x + dot.at.x * scale, area.y + dot.at.y * scale, dot.radius * scale, dot.colour,
         dot.alpha, false, dot.additive);
  };
  // A ball's ribbon: a soft halo, and a core within it.
  const auto drawStreak = [&](const pack::PackTrail::Streak& streak) {
    const std::size_t n = streak.points.size();
    if (n < 2 || streak.alpha <= 0.0F) {
      return;
    }
    const auto tone = [&streak](pack::Tone c, float alpha) {
      return SDL_FColor{static_cast<float>(c.red) / 255.0F, static_cast<float>(c.green) / 255.0F,
                        static_cast<float>(c.blue) / 255.0F, alpha * streak.alpha};
    };
    std::vector<SDL_Vertex> at;
    std::vector<int> order;
    // Three across for the halo (its edges faded out), two for the core.
    for (const bool core : {false, true}) {
      const int across = core ? 2 : 3;
      const int first = static_cast<int>(at.size());
      for (std::size_t i = 0; i < n; ++i) {
        const auto& p = streak.points[i];
        const Vec2 a = streak.points[i > 0 ? i - 1 : 0].at;
        const Vec2 b = streak.points[std::min(i + 1, n - 1)].at;
        const float length = std::hypot(b.x - a.x, b.y - a.y);
        const float nx = length > 0.0F ? -(b.y - a.y) / length : 0.0F;
        const float ny = length > 0.0F ? (b.x - a.x) / length : 0.0F;
        const float half = core ? p.core : p.outer;
        const auto put = [&](float side, SDL_FColor colour) {
          at.push_back({{area.x + (p.at.x + nx * half * side) * scale,
                         area.y + (p.at.y + ny * half * side) * scale},
                        colour,
                        {}});
        };
        if (core) {
          put(-1.0F, tone(streak.core, 1.0F));
          put(1.0F, tone(streak.core, 1.0F));
        } else {
          put(-1.0F, tone(streak.outer, 0.0F));
          put(0.0F, tone(streak.outer, 1.0F));
          put(1.0F, tone(streak.outer, 0.0F));
        }
      }
      for (int i = 0; i + 1 < static_cast<int>(n); ++i) {
        for (int j = 0; j + 1 < across; ++j) {
          const int here = first + i * across + j;
          order.insert(order.end(), {here, here + 1, here + across, here + 1, here + across + 1,
                                     here + across});
        }
      }
    }
    SDL_SetRenderDrawBlendMode(renderer_,
                               streak.additive ? SDL_BLENDMODE_ADD : SDL_BLENDMODE_BLEND);
    SDL_RenderGeometry(renderer_, nullptr, at.data(), static_cast<int>(at.size()), order.data(),
                       static_cast<int>(order.size()));
    SDL_SetRenderDrawBlendMode(renderer_, SDL_BLENDMODE_BLEND);
  };
  const pack::BallVisuals& visuals = spec.visuals;
  // Black, solid to `inner` and faded out by `outer`.
  const auto softDisc = [this](float x, float y, float inner, float outer, float alpha) {
    constexpr int kSides = 24;
    std::array<SDL_Vertex, 1 + 2 * kSides> at{};
    std::array<int, 9 * kSides> order{};
    const SDL_FColor full{0.0F, 0.0F, 0.0F, alpha};
    const SDL_FColor gone{0.0F, 0.0F, 0.0F, 0.0F};
    at[0] = {{x, y}, full, {}};
    for (int i = 0; i < kSides; ++i) {
      const float turn = 6.2831853F * static_cast<float>(i) / kSides;
      const float c = std::cos(turn);
      const float s = std::sin(turn);
      at[static_cast<std::size_t>(1 + i)] = {{x + c * inner, y + s * inner}, full, {}};
      at[static_cast<std::size_t>(1 + kSides + i)] = {{x + c * outer, y + s * outer}, gone, {}};
      const int next = (i + 1) % kSides;
      const std::array<int, 9> three{0,          1 + i,          1 + next,
                                     1 + i,      1 + kSides + i, 1 + kSides + next,
                                     1 + i,      1 + kSides + next, 1 + next};
      std::ranges::copy(three, order.begin() + 9 * i);
    }
    SDL_SetRenderDrawBlendMode(renderer_, SDL_BLENDMODE_BLEND);
    SDL_RenderGeometry(renderer_, nullptr, at.data(), static_cast<int>(at.size()), order.data(),
                       static_cast<int>(order.size()));
  };
  // A soft dark disc where the ball's shadow falls.
  const auto drawShadow = [&](const pack::Ball& ball) {
    if (!visuals.present) {
      return;
    }
    const pack::BallShadow shadow = pack::shadowAt(visuals, ball.z);
    const float alpha = std::clamp(shadow.alpha * ball.alpha, 0.0F, 1.0F);
    const float r = spec.ballRadius * ball.scale;
    if (alpha <= 0.0F || r <= 0.0F) {
      return;
    }
    softDisc(area.x + (ball.shown.x + shadow.offset.x) * scale,
             area.y + (ball.shown.y + shadow.offset.y) * scale,
             std::max(0.0F, r - shadow.blur) * scale, (r + shadow.blur) * scale, alpha);
  };
  // The ball's picture, or the part of it inside the circle that clips it.
  const auto ballPicture = [&](SDL_Texture* art, const SDL_FRect& to, const pack::Ball& ball,
                               SDL_FColor colour) {
    if (ball.clipRadius <= 0.0F) {
      SDL_SetTextureColorModFloat(art, colour.r, colour.g, colour.b);
      SDL_SetTextureAlphaModFloat(art, colour.a);
      renderPicture(renderer_, art, nullptr, &to);
      SDL_SetTextureColorMod(art, 255, 255, 255);
      SDL_SetTextureAlphaModFloat(art, 1.0F);
      return;
    }
    // The circle, cut to the picture's own square.
    constexpr int kSides = 48;
    const float cx = area.x + ball.clipAt.x * scale;
    const float cy = area.y + ball.clipAt.y * scale;
    std::vector<SDL_FPoint> shape;
    for (int i = 0; i < kSides; ++i) {
      const float turn = 6.2831853F * static_cast<float>(i) / kSides;
      shape.push_back({cx + std::cos(turn) * ball.clipRadius * scale,
                       cy + std::sin(turn) * ball.clipRadius * scale});
    }
    const auto cut = [&shape](auto inside) {
      std::vector<SDL_FPoint> kept;
      for (std::size_t i = 0; i < shape.size(); ++i) {
        const SDL_FPoint a = shape[i];
        const SDL_FPoint b = shape[(i + 1) % shape.size()];
        const float in = inside(a);
        const float on = inside(b);
        if (in >= 0.0F) {
          kept.push_back(a);
        }
        if ((in >= 0.0F) != (on >= 0.0F)) {
          const float u = in / (in - on);
          kept.push_back({a.x + (b.x - a.x) * u, a.y + (b.y - a.y) * u});
        }
      }
      shape = std::move(kept);
    };
    cut([&to](SDL_FPoint p) { return p.x - to.x; });
    cut([&to](SDL_FPoint p) { return to.x + to.w - p.x; });
    cut([&to](SDL_FPoint p) { return p.y - to.y; });
    cut([&to](SDL_FPoint p) { return to.y + to.h - p.y; });
    if (shape.size() < 3) {
      return;
    }
    std::vector<SDL_Vertex> at;
    std::vector<int> order;
    for (const SDL_FPoint p : shape) {
      at.push_back({p, colour, {(p.x - to.x) / to.w, (p.y - to.y) / to.h}});
    }
    for (int i = 1; i + 1 < static_cast<int>(at.size()); ++i) {
      order.insert(order.end(), {0, i, i + 1});
    }
    SDL_RenderGeometry(renderer_, art, at.data(), static_cast<int>(at.size()), order.data(),
                       static_cast<int>(order.size()));
  };
  // A burst a hand-over set off.
  const auto drawBurst = [&](const pack::Burst& burst) {
    const pack::PathFx& fx = *burst.fx;
    const float seconds = fx.seconds * (reduceMotion_ ? 0.75F : 1.0F);
    // Its age at the picture's moment, which lies before the newest step.
    const float age = game_->secondsSince(burst.born) -
                      (between ? (1.0F - alpha) * static_cast<float>(pack::PackGame::kStepSeconds)
                               : 0.0F);
    const float u = age / seconds;
    if (age < 0.0F || u >= 1.0F) {
      return;
    }
    const pack::Sheet& sheet = spec.sheets[static_cast<std::size_t>(fx.sheet)];
    SDL_Texture* const art = texture(sheet.image);
    float w = 0.0F;
    float h = 0.0F;
    if (art == nullptr || !SDL_GetTextureSize(art, &w, &h)) {
      return;
    }
    const int frame = fx.frames[std::min(
        fx.frames.size() - 1, static_cast<std::size_t>(u * static_cast<float>(fx.frames.size())))];
    const float cellW = w / static_cast<float>(sheet.columns);
    const float cellH = h / static_cast<float>(sheet.rows);
    const SDL_FRect from{cellW * static_cast<float>(frame % sheet.columns),
                         cellH * static_cast<float>(frame / sheet.columns), cellW, cellH};
    const float size = std::lerp(fx.scaleStart, fx.scaleEnd, u);
    const SDL_FRect to = place(burst.at.x - sheet.cellWidth * size * 0.5F,
                               burst.at.y - sheet.cellHeight * size * 0.5F, sheet.cellWidth * size,
                               sheet.cellHeight * size);
    SDL_SetTextureBlendMode(art, fx.additive ? SDL_BLENDMODE_ADD : SDL_BLENDMODE_BLEND);
    SDL_SetTextureColorMod(art, fx.colour.red, fx.colour.green, fx.colour.blue);
    SDL_SetTextureAlphaModFloat(
        art, std::lerp(fx.alphaStart, fx.alphaEnd, u) * (reduceMotion_ ? 0.5F : 1.0F));
    renderPicture(renderer_, art, &from, &to);
    SDL_SetTextureBlendMode(art, SDL_BLENDMODE_BLEND);
    SDL_SetTextureColorMod(art, 255, 255, 255);
    SDL_SetTextureAlphaModFloat(art, 1.0F);
  };
  const auto drawBall = [&](const pack::Ball& ball) {
    if (ball.alpha <= 0.0F) {
      return;
    }
    SDL_Texture* const art = texture(spec.ballImage);
    const float r = spec.ballImageSize * 0.5F * ball.scale * (reduceMotion_ ? 1.0F : ball.bounce);
    const SDL_FRect to = place(ball.shown.x - r, ball.shown.y - r, 2 * r, 2 * r);
    if (visuals.present && visuals.contrastRim > 0.0F) {
      // Its own shape in black, wider all round.
      const float rim = visuals.contrastRim * scale;
      const SDL_FRect wider{to.x - rim, to.y - rim, to.w + 2.0F * rim, to.h + 2.0F * rim};
      ballPicture(art, wider, ball, {0.0F, 0.0F, 0.0F, ball.alpha});
    }
    const auto channel = [&ball](std::uint8_t c) {
      const float mixed = std::lerp(255.0F, static_cast<float>(c), ball.tintMix) * ball.light;
      return static_cast<Uint8>(std::clamp(mixed, 0.0F, 255.0F) + 0.5F);
    };
    const auto share = [&channel](std::uint8_t c) { return static_cast<float>(channel(c)) / 255.0F; };
    const SDL_FColor own{share(ball.tint.red), share(ball.tint.green), share(ball.tint.blue),
                         ball.alpha};
    ballPicture(art, to, ball, own);
    const float lift = visuals.present ? pack::highlightAt(visuals, ball.z) : 0.0F;
    if (lift > 0.0F) {
      SDL_SetTextureBlendMode(art, SDL_BLENDMODE_ADD);
      ballPicture(art, to, ball, {own.r, own.g, own.b, lift * ball.alpha});
      SDL_SetTextureBlendMode(art, SDL_BLENDMODE_BLEND);
    }
  };
  const auto layer = [&](int level) {
    // Sprites with a negative order lie under the lamps.
    const auto sprites = [&](bool beneath) {
      for (std::size_t i = 0; i < spec.sprites.size(); ++i) {
        if (spec.sprites[i].layer == level && (spec.sprites[i].order < 0) == beneath) {
          drawSprite(i, -1);
        }
      }
    };
    sprites(true);
    lamps(level);
    sprites(false);
    if (level == 0) {
      drawFx(where, true);
    }
    for (const pack::PackTrail::Dot& dot : trail_.dots()) {
      if (dot.level == level) {
        drawDot(dot);
      }
    }
    for (const pack::PackTrail::Streak& streak : ribbons) {
      if (streak.level == level) {
        drawStreak(streak);
      }
    }
    for (const auto& ball : balls) {
      if (ball && ball->level == level) {
        drawShadow(*ball);
        drawBall(*ball);
      }
    }
  };
  // The table's own order, for one that numbers it.
  const auto numbered = [&] {
    using Kind = pack::DrawItem::Kind;
    std::vector<pack::DrawItem> items;
    pack::pictureItems(spec, items);
    items.push_back({Kind::FxUnder, pack::kLayerFxUnder});
    const auto dots = trail_.dots();
    for (std::size_t i = 0; i < dots.size(); ++i) {
      items.push_back({Kind::Trail, dots[i].zLayer - 1, static_cast<int>(i), -1,
                       static_cast<int>(i)});
    }
    const auto& streaks = ribbons;
    for (std::size_t i = 0; i < streaks.size(); ++i) {
      items.push_back({Kind::Trail, streaks[i].zLayer, static_cast<int>(i), -1,
                       static_cast<int>(i)});
    }
    for (std::size_t i = 0; i < balls.size(); ++i) {
      if (balls[i]) {
        items.push_back({Kind::Ball, balls[i]->zLayer, static_cast<int>(i), -1, 0, balls[i]->z,
                         balls[i]->shown.y});
        if (visuals.present) {
          items.push_back({Kind::Shadow, balls[i]->shadowLayer, static_cast<int>(i), -1,
                           static_cast<int>(i)});
        }
      }
    }
    for (std::size_t i = 0; i < game_->bursts().size(); ++i) {
      items.push_back({Kind::Burst, game_->bursts()[i].fx->zLayer, static_cast<int>(i), -1,
                       static_cast<int>(i)});
    }
    pack::sortDrawItems(items);
    for (const pack::DrawItem& item : items) {
      const auto index = static_cast<std::size_t>(item.index);
      switch (item.kind) {
        case Kind::Sprite:
          drawSprite(index, item.part);
          break;
        case Kind::Lamp:
          drawLamp(index);
          break;
        case Kind::Overlay:
          renderPicture(renderer_, texture(spec.overlay), nullptr, &area);
          break;
        case Kind::FxUnder:
          drawFx(where, true);
          break;
        case Kind::Trail:
          // A table draws a row of glows or a ribbon, never both.
          if (streaks.empty()) {
            drawDot(dots[index]);
          } else {
            drawStreak(streaks[index]);
          }
          break;
        case Kind::Ball:
          drawBall(*balls[index]);
          break;
        case Kind::Shadow:
          drawShadow(*balls[index]);
          break;
        case Kind::Burst:
          drawBurst(game_->bursts()[index]);
          break;
      }
    }
  };
  // Nothing of a moving part shows outside the table.
  const SDL_Rect clip{static_cast<int>(where.x), static_cast<int>(where.y),
                      static_cast<int>(std::ceil(where.w)), static_cast<int>(std::ceil(where.h))};
  SDL_SetRenderClipRect(renderer_, &clip);
  const bool masked = deck::masked(spec);
  const bool composite = !masked && pres.policy.composite && !spec.backgroundLit.empty();
  if (masked) {
    // The design's rule, its own light and its own tint: see DeckLight.hpp.
    deck::drawBase(renderer_, texture(spec.background), texture(spec.backgroundLit), area,
                   lights_.deck());
    if (tintAlpha_ > 0.0F) {
      std::array<SDL_Texture*, deck::kTintMaps> maps{};
      for (std::size_t i = 0; i < maps.size(); ++i) {
        maps[i] = texture(deck::kTintNames[i]);
      }
      deck::drawTint(renderer_, maps, area, lights_.deck(),
                     {tint_.red, tint_.green, tint_.blue, 255}, tintAlpha_);
    }
  } else if (composite) {
    // Under half: the table dimmed, with a little of its lit picture. Over:
    // from there to the lit picture, then adding it as light.
    const float deck = lights_.deck();
    const float low = std::min(1.0F, deck / 0.5F);
    const float high = std::max(0.0F, (deck - 0.5F) / 0.5F);
    SDL_Texture* const dark = texture(spec.background);
    SDL_Texture* const lit = texture(spec.backgroundLit);
    const auto dim = static_cast<Uint8>(std::lerp(0.28F, 1.0F, low) * 255.0F + 0.5F);
    SDL_SetTextureColorMod(dark, dim, dim, dim);
    renderPicture(renderer_, dark, nullptr, &area);
    SDL_SetTextureColorMod(dark, 255, 255, 255);
    SDL_SetTextureAlphaModFloat(lit, high > 0.0F ? 0.35F + 0.65F * high : 0.35F * low);
    renderPicture(renderer_, lit, nullptr, &area);
    if (high > 0.0F) {
      SDL_SetTextureBlendMode(lit, SDL_BLENDMODE_ADD);
      SDL_SetTextureAlphaModFloat(lit, 0.25F * high);
      renderPicture(renderer_, lit, nullptr, &area);
      SDL_SetTextureBlendMode(lit, SDL_BLENDMODE_BLEND);
    }
    SDL_SetTextureAlphaModFloat(lit, 1.0F);
  } else {
    renderPicture(renderer_, texture(spec.background), nullptr, &area);
  }
  if (!masked && !composite && !spec.backgroundLit.empty() && lights_.deck() > 0.0F) {
    SDL_Texture* const lit = texture(spec.backgroundLit);
    SDL_SetTextureAlphaModFloat(lit, lights_.deck());
    renderPicture(renderer_, lit, nullptr, &area);
  }
  if (!masked && tintAlpha_ > 0.0F) {
    if (SDL_Texture* const shape = texture(kShapeKey); shape != nullptr) {
      SDL_SetTextureBlendMode(shape, SDL_BLENDMODE_ADD);
      SDL_SetTextureColorMod(shape, tint_.red, tint_.green, tint_.blue);
      SDL_SetTextureAlphaModFloat(shape, tintAlpha_);
      renderPicture(renderer_, shape, nullptr, &area);
    } else if (!spec.presentation.washInShape) {
      SDL_SetRenderDrawBlendMode(renderer_, SDL_BLENDMODE_ADD);
      SDL_SetRenderDrawColor(renderer_, tint_.red, tint_.green, tint_.blue,
                             static_cast<Uint8>(tintAlpha_ * 255.0F));
      SDL_RenderFillRect(renderer_, &area);
    }
  }
  if (spec.layered) {
    numbered();
  } else {
    layer(0);
    if (!spec.overlay.empty()) {
      renderPicture(renderer_, texture(spec.overlay), nullptr, &area);
    }
    layer(1);
    lamps(kOverAll);
    for (const pack::Burst& burst : game_->bursts()) {
      drawBurst(burst);
    }
  }
  drawFx(where, false);
  drawPopups(where);
  SDL_SetRenderClipRect(renderer_, nullptr);
}

void PackShell::drawHud(const pack::PackLayout& where) {
  const screen::Rect& hud = where.hud;
  const float middle = hud.x + hud.w * 0.5F;
  const float width = hud.w - 16.0F;
  const std::string score = std::to_string(game_->score());
  std::string status = "BALL " + std::to_string(game_->ball());
  if (game_->multiplier() > 1) {
    status += "  X" + std::to_string(game_->multiplier());
  }
  if (game_->extraBalls() > 0) {
    status += "  EXTRA " + std::to_string(game_->extraBalls());
  }
  std::string_view message = game_->message();
  if (shows_.boarded()) {
    const pack::BoardItem* const item = shows_.board().item;
    message = item != nullptr ? std::string_view(item->title.data()) : std::string_view();
  }
  std::string best = "BEST " + std::to_string(std::max(scores_.best(), game_->score()));
  // Until the flippers have been found, say where they are.
  if (message.empty() && !flipped_) {
    message = idiom_ == screen::Idiom::Touch ? "TOUCH LEFT OR RIGHT TO FLIP" : "Z AND / FLIP";
  }
  const bool waiting = game_->ballAwaitingLaunch();
  if (message.empty() && waiting && idiom_ == screen::Idiom::Desktop) {
    message = "HOLD SPACE TO LAUNCH";
  }
  const float top = hud.y + (where.side ? 16.0F : std::max(2.0F, hud.h * 0.5F - 29.0F));
  line(renderer_, score, middle, top, 3.0F, width, kText);
  line(renderer_, status, middle, top + 27.0F, 2.0F, width, kQuiet);
  line(renderer_, message.empty() ? std::string_view(best) : message, middle, top + 46.0F, 2.0F,
       width, message.empty() ? kQuiet : kAccent);

  button(renderer_, box(where.pause), "II", false);
  if (where.launch.w > 0.0F) {
    button(renderer_, box(where.launch), "LAUNCH", waiting);
    const float pull = game_->plungerPull();
    if (pull > 0.0F) {
      const screen::Rect& r = where.launch;
      fill(renderer_, {r.x + 6.0F, r.y + r.h - 10.0F, (r.w - 12.0F) * pull, 4.0F}, kAccent.r,
           kAccent.g, kAccent.b);
    }
    button(renderer_, box(where.nudge), "NUDGE", false);
  }
}

void PackShell::drawTransition(float width, float height) {
  if (transition_ == nullptr || transition_->type == pack::Transition::Type::None) {
    return;
  }
  const float u = static_cast<float>(transitionTime_) / transition_->seconds;
  if (u >= 1.0F) {
    transition_ = nullptr;
    return;
  }
  // With reduce motion a slide is a fade.
  if (transition_->type == pack::Transition::Type::Fade || reduceMotion_) {
    const pack::Tone c = transition_->colour;
    const float alpha = std::clamp(1.0F - pack::eased(transition_->ease, u), 0.0F, 1.0F);
    fill(renderer_, {0.0F, 0.0F, width, height}, c.red, c.green, c.blue,
         static_cast<Uint8>(alpha * 255.0F));
  }
}

void PackShell::drawScene(float density) {
  // As the wings open the table settles back from a little larger.
  const float grown = motion_.active() ? motion_.view().scale : 1.0F;
  if (grown > 1.0F) {
    const screen::Surface s = surface();
    SDL_SetRenderScale(renderer_, density * grown, density * grown);
    const float back = (1.0F / grown - 1.0F) * 0.5F;
    const SDL_Rect port{static_cast<int>(std::lround(back * s.width)),
                        static_cast<int>(std::lround(back * s.height)),
                        static_cast<int>(std::ceil(s.width)),
                        static_cast<int>(std::ceil(s.height))};
    SDL_SetRenderViewport(renderer_, &port);
  }
  const pack::PackLayout where = layout();
  if (skin_) {
    const pack::DesignScreen d = designed();
    skin_->drawBack(renderer_, d);
    drawTable(box(where.table));
    const PackSkin::Readout now = readout();
    skin_->drawFront(renderer_, d, now);
    drawBoardLights(d, now);
  } else {
    drawTable(box(where.table));
    drawHud(where);
  }
  if (grown > 1.0F) {
    SDL_SetRenderViewport(renderer_, nullptr);
    SDL_SetRenderScale(renderer_, density, density);
  }
}

void PackShell::render() {
  // Draw in the window's own points, whatever the classic table had set.
  const screen::Surface s = surface();
  int pixels = 0;
  int unused = 0;
  SDL_SetRenderLogicalPresentation(renderer_, 0, 0, SDL_LOGICAL_PRESENTATION_DISABLED);
  SDL_GetWindowSizeInPixels(window_, &pixels, &unused);
  const float density = s.width > 0.0F && pixels > 0 ? static_cast<float>(pixels) / s.width : 1.0F;
  SDL_SetRenderScale(renderer_, density, density);
  if (screen_ == Screen::Picker) {
    // The launch picture's own night, until the menus' pictures are in.
    SDL_SetRenderDrawColor(renderer_, 7, 11, 30, 255);
  } else {
    SDL_SetRenderDrawColor(renderer_, 18, 18, 58, 255);
  }
  SDL_RenderClear(renderer_);
  if (screen_ == Screen::Picker && menuJob_ && launchArt_) {
    float w = 0.0F;
    float h = 0.0F;
    SDL_GetTextureSize(launchArt_.get(), &w, &h);
    const float k = std::max(s.width / w, s.height / h);  // Aspect fill.
    const SDL_FRect to{(s.width - w * k) * 0.5F, (s.height - h * k) * 0.5F, w * k, h * k};
    renderPicture(renderer_, launchArt_.get(), nullptr, &to);
  }
  // A change of screen the table has a transition for begins one.
  if (screen_ != drawnScreen_) {
    transition_ = nullptr;
    if (game_) {
      const pack::Transitions& all = game_->spec().transitions;
      // The pause and the end of a game move as the menus' design says.
      if (drawnScreen_ == Screen::Picker && screen_ != Screen::Closed &&
          screen_ != Screen::Loading) {
        transition_ = &all.toTable;
      }
    }
    drawnScreen_ = screen_;
    transitionTime_ = 0.0;
  }
  // The screen arriving slides in from the side the file says.
  if (transition_ != nullptr && transition_->type == pack::Transition::Type::Slide &&
      !reduceMotion_) {
    const float u = static_cast<float>(transitionTime_) / transition_->seconds;
    const float left = 1.0F - pack::eased(transition_->ease, u);
    using From = pack::Transition::From;
    const From from = transition_->from;
    const float x = from == From::Left ? -left : from == From::Right ? left : 0.0F;
    const float y = from == From::Top ? -left : from == From::Bottom ? left : 0.0F;
    const SDL_Rect port{static_cast<int>(x * s.width), static_cast<int>(y * s.height),
                        static_cast<int>(std::ceil(s.width)), static_cast<int>(std::ceil(s.height))};
    SDL_SetRenderViewport(renderer_, &port);
  }
  if (game_ && screen_ != Screen::Picker) {
    drawScene(density);
  }
  if ((screen_ != Screen::Playing || menus_->leaving()) && menus_->shown() && !menuJob_) {
    menus_->render(renderer_);
  }
  drawTransition(s.width, s.height);
  SDL_SetRenderViewport(renderer_, nullptr);
  if (motion_.active() && !curtainJob_) {
    const auto colours = menus_->theme(entries_[static_cast<std::size_t>(chosen_ - 1)].id);
    curtain_->draw(renderer_, motion_.view(), s.width, s.height, chosenTitle_, colours[0],
                   colours[1]);
  } else if (wipe_.active() && !curtainJob_) {
    curtain_->draw(renderer_, wipe_.view(), s.width, s.height, {}, {}, {});
  }
  SDL_SetRenderScale(renderer_, 1.0F, 1.0F);
}

}  // namespace pinball
