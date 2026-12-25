#pragma once

#include <SDL3/SDL.h>

#include <array>
#include <atomic>
#include <cstdint>
#include <map>
#include <memory>
#include <optional>
#include <span>
#include <string>
#include <string_view>
#include <vector>

#include "core/HighScores.hpp"
#include "core/InitialsEntry.hpp"
#include "core/ScreenLayout.hpp"
#include "core/pack/ClipMixer.hpp"
#include "core/pack/MenuDesign.hpp"
#include "platform/Assets.hpp"
#include "platform/Uploads.hpp"

// The designed menus (assets/tables/menu/): choosing a table, the pause
// console, high scores, how to play, settings, about, the end of a game and
// the dialogs. It draws what the design lays out, keeps which screen is up
// and what has the focus, plays the menus' music, effects and announcer, and
// hands back what the player asked for. It does nothing to the game itself.
namespace pinball::pack {
struct DesignScreen;
}

namespace pinball {

struct MenuTable {
  std::string id;
  std::string title;  // For a table the design's catalogue does not have.
  bool saved = false;
  int ball = 0;  // The saved game's; 0 if not known.
  std::vector<HighScore> scores;
};

// What the screens show, kept up to date by the owner.
struct MenuModel {
  std::vector<MenuTable> tables;  // In the order of the design's catalogue.
  bool sound = true;
  bool music = true;
  bool haptics = true;
  bool hapticsAvailable = false;
  // An iPad with a keyboard attached: How to Play teaches its keys too.
  bool hardwareKeyboard = false;
  int volume = 8;
  // The game on the table behind a pause or a game over.
  // The table PLAY on the main page starts, and the saved game CONTINUE
  // takes up (empty: none, and the main page has no CONTINUE).
  std::string lastPlayed;
  std::string continued;
  std::string active;
  int ball = 0;
  std::uint64_t score = 0;
  std::uint64_t best = 0;
  bool newBest = false;
  std::string problem;  // Why the last table chosen did not load.
  Initials initials{'A', 'A', 'A'};  // Where the initials screen starts.
};

enum class MenuCommand : std::uint8_t {
  None,
  PlayTable,  // Play `table`, resuming its saved game if it has one.
  NewTable,   // Confirmed: forget `table`'s saved game and start anew.
  Classic,    // Back to the classic table's own title.
  Resume,
  NewGame,
  Tables,  // Save and leave for the table list.
  MainMenu,
  PlayAgain,
  Sound,
  Music,
  PrivacyPolicy,  // Open it in the browser.
  GuideSeen,  // The touch guide over a table was dismissed.
  Tick,  // A swipe turned the list: a light tap in the hand.
  VolumeDown,
  VolumeUp,
  Haptics,
  TestHaptics,
  ResetScores,
  Initials,  // The initials screen is done: take initials().
  NoticeSeen,  // The notice that a saved game could not be read was dismissed.
};

struct MenuResult {
  MenuCommand command = MenuCommand::None;
  std::string table;
};

class Menus {
 public:
  // Null if the menus' files are not usable.
  [[nodiscard]] static std::unique_ptr<Menus> create(const AssetLoader& assets,
                                                     screen::Idiom idiom,
                                                     const screen::Surface& surface);

  // Reads and decodes the pictures and sounds; may run off the main thread.
  // Nothing is drawn until the uploads it leaves are made.
  void decode(const AssetLoader& assets, const std::atomic<bool>& cancelled);
  [[nodiscard]] Uploads& uploads() noexcept { return uploads_; }
  // The job is done and its pictures uploaded: the menus may be drawn and
  // heard. unready() before decoding again (the graphics device came back).
  void ready();
  void unready() noexcept {
    heard_ = false;
    launchArt_.reset();
  }
  // The picture that stood there while the menus were read: it fades out as
  // the main page builds itself.
  void fadeFrom(TexturePtr launch) noexcept { launchArt_ = std::move(launch); }
  // The loading loop, while the curtain's label is up.
  void loading(bool on) noexcept;
  // Where the last button pressed was, for the curtain's ring.
  [[nodiscard]] screen::Rect pressedFrame() const noexcept { return pressedFrame_; }

  // Shows a screen of the design as the root: "table_select", "pause_menu",
  // "pause_interrupted", "initials" or "game_over_pack".
  void show(std::string_view screen);
  // The main page: "title", or "title_continue" while a game is saved.
  // `launch`: the application has just opened, and the page builds itself
  // (the design's title_intro), from the moment its pictures are in.
  void showTitle(bool launch);
  // Nothing of the menus is on screen: their music fades out.
  void hide();
  // As hide(), after the screen's own way out (motion pause_exit and
  // dialog_close). Meanwhile it takes no input and leaving() says so; the
  // owner holds the ball until then.
  void leave();
  [[nodiscard]] bool leaving() const noexcept { return change_ == Change::Leave && shown(); }
  // A press acts on the page: its pictures are in and its intro is over.
  [[nodiscard]] bool takingPresses() const noexcept { return shown() && !introducing(); }
  // How far the curtain's card_punch_bloom is, 0 to 1; 0 with none.
  void punch(float through) noexcept { punch_ = through; }
  // Its button_actuate ring, how far through; negative with none.
  void actuate(float through) noexcept { actuate_ = through; }
  // A screen's colours: primary, secondary, accent.
  using Rgb = std::array<std::uint8_t, 3>;
  [[nodiscard]] std::array<Rgb, 3> theme(std::string_view table) const;
  // The page just shown stands there at once: something else reveals it.
  void settle() noexcept {
    leaving_.clear();
    change_ = Change::None;
    changed_ = -10.0;
  }
  // The curtain goes over the menu: "Play Ball!".
  void playBall();
  [[nodiscard]] bool shown() const noexcept { return !stack_.empty(); }
  [[nodiscard]] std::string_view screen() const noexcept;
  [[nodiscard]] MenuModel& model() noexcept { return model_; }
  // The letters of the initials screen, as they stand.
  [[nodiscard]] const Initials& initials() const noexcept { return entry_.letters(); }

  void update(double seconds, bool reduceMotion, const screen::Surface& surface);
  void render(SDL_Renderer* renderer) const;

  // In the window's points.
  void pointerDown(float x, float y);
  [[nodiscard]] MenuResult pointerUp(float x, float y, bool cancelled);
  void pointerMove(float x, float y);
  [[nodiscard]] MenuResult key(const SDL_KeyboardEvent& key);

  // What VoiceOver finds: the buttons on screen.
  struct Control {
    std::string label;
    screen::Rect frame;
  };
  [[nodiscard]] std::vector<Control> controls() const;
  // The words of the page on top, as they are written now. For tests.
  [[nodiscard]] std::vector<std::string> written() const;
  [[nodiscard]] MenuResult activate(int index);

  void addAudio(std::span<float> out) noexcept { mixer_.render(out); }
  [[nodiscard]] bool sounding() const noexcept { return mixer_.busy(); }
  // Something on screen is moving.
  [[nodiscard]] bool animating() const noexcept;

  // The table the list is turned to.
  [[nodiscard]] const std::string& selected() const noexcept;
  void select(std::string_view table);

 private:
  struct Font {
    // The design tints a letter's brightness with the text's colour and leaves
    // its highlights (tint_rgba): the part that takes the colour and the part
    // added over it, each whole, halved and halved again.
    std::array<TexturePtr, 3> atlas;
    std::array<TexturePtr, 3> hot;
    // A soft light round each letter, at a quarter of the atlas's size; null
    // for the small type, which has none.
    TexturePtr glow;
    TexturePtr shadow;  // Each letter's soft shadow, at the same size.
    struct Glyph {
      SDL_FRect from{};
      float drop = 0.0F;
      float advance = 0.0F;
      SDL_FRect glow{};
      SDL_FRect shadow{};
    };
    std::map<char, Glyph> glyphs;
    float lineHeight = 1.0F;
    float space = 0.0F;
    float tracking = 0.0F;
  };
  struct Sfx {
    std::vector<pack::Clip> takes;
    float gain = 1.0F;
    float pan = 0.0F;
    float jitter = 0.0F;
    int priority = 3;
    double minInterval = 0.045;
    pack::Duck duck{};
    std::size_t loopStart = 0;
    std::size_t loopEnd = 0;
    std::size_t last = 0;
    double played = -10.0;
  };
  struct Info {
    std::string id;
    std::string title;
    std::string tagline;
    std::string art;
    std::vector<std::string> ranks;
    std::array<std::uint8_t, 3> wash{26, 120, 255};  // The theme's light.
    // The two colours of the bulbs round its card, taken by turns.
    std::array<std::array<std::uint8_t, 3>, 2> bulbs{{{255, 210, 110}, {70, 225, 255}}};
    std::array<Rgb, 3> theme{{{0, 240, 255}, {255, 58, 216}, {110, 255, 232}}};
  };
  struct View {
    std::string name;
    int table = 0;  // Of the scores and the how-to tabs.
    int page = 0;   // Of how-to and the licences.
    double shownAt = 0.0;  // When it came up: it keeps this while it leaves.
  };
  // Where and how strongly one screen is drawn during a change.
  struct Xform {
    float alpha = 1.0F;
    float dx = 0.0F;
    float grow = 1.0F;
    // A tab's content apart from the cabinet and the tabs about it.
    float contentDx = 0.0F;
    float contentAlpha = 1.0F;
    bool contentOnly = false;
    float dy = 0.0F;  // Still to come up, in the design's points.
    // The words that turn with a page, apart from the rest of it.
    float pageDx = 0.0F;
    float pageAlpha = 1.0F;
    bool pagedOnly = false;
  };
  // How a part of GAME OVER arrives.
  struct Arrival {
    float alpha = 1.0F;
    float rise = 0.0F;
    float size = 1.0F;
  };
  // The cells of menu_fx.png.
  enum class Fx : std::uint8_t { Comet, Spark, Confetti, Glint, Ring, Bloom };
  // A picture of the table behind the touch guide.
  struct Still {
    SurfacePtr surface;
    TexturePtr texture;
    screen::Rect at;
    float angle = 0.0F;
    bool whole = false;  // Fills the window.
  };
  enum class Change : std::uint8_t {
    None,
    Push,
    Pop,
    Dialog,
    DialogClose,
    Pause,
    Endgame,
    Fade,
    Tab,    // Between a page's tabs: only the content moves.
    Page,   // A page turned: only its words move.
    Handover,  // Initials to GAME OVER: the console stays.
    Leave,  // The last screen going, back to the table.
  };
  // How long the change under way takes.
  [[nodiscard]] double changeSeconds() const noexcept;

  Menus() = default;

  [[nodiscard]] const pack::MenuPage* page(std::string_view name) const;
  [[nodiscard]] const View& top() const noexcept { return stack_.back(); }
  [[nodiscard]] double shownFor() const noexcept {
    return stack_.empty() ? 0.0 : time_ - top().shownAt;
  }
  [[nodiscard]] const Info* info(std::string_view id) const;
  [[nodiscard]] const MenuTable* table(std::string_view id) const;
  [[nodiscard]] int tableCount() const noexcept { return static_cast<int>(model_.tables.size()); }
  [[nodiscard]] const std::string& tableId(int index) const;

  [[nodiscard]] bool visible(const View& view, const pack::MenuElement& e) const;
  // Whether the table whose scores are up has ranks.
  [[nodiscard]] bool ranked(const View& view) const;
  [[nodiscard]] bool enabled(const View& view, const pack::MenuElement& e) const;
  [[nodiscard]] bool pressable(const View& view, const pack::MenuElement& e) const;
  // Where the element is, in the reference screen's points.
  [[nodiscard]] screen::Rect place(const View& view, const pack::MenuElement& e,
                                   const screen::Rect& r) const;
  [[nodiscard]] std::string words(const View& view, const pack::MenuElement& e,
                                  std::size_t slot) const;
  [[nodiscard]] std::string stateOf(const View& view, const pack::MenuElement& e,
                                    int index) const;
  [[nodiscard]] std::string spoken(const View& view, const pack::MenuElement& e) const;
  [[nodiscard]] std::vector<int> focusable() const;
  [[nodiscard]] int elementAt(float x, float y) const;

  void drawView(SDL_Renderer* renderer, const View& view, const Xform& how, bool isTop) const;
  void drawElement(SDL_Renderer* renderer, const View& view, const pack::MenuElement& e,
                   int index, const Xform& how, bool isTop) const;
  [[nodiscard]] SDL_Texture* picture(std::string_view name) const;
  // The carousel's cards, where the finger or the spring has them.
  void drawCards(SDL_Renderer* renderer, const pack::MenuPage& on, float alpha, float rise,
                 float size, bool isTop) const;
  // `side`: 0 in the middle, 1 at the side (smaller, darker, tinted).
  // One pass of the row; drawCards() makes several where the stage's edges fade.
  void drawCardRow(SDL_Renderer* renderer, const pack::MenuPage& on, float alpha, float rise,
                   float size, bool isTop) const;
  void drawCard(SDL_Renderer* renderer, const pack::MenuPage& on, int which, const SDL_FRect& to,
                float alpha, float side, float pan) const;
  void drawHalo(SDL_Renderer* renderer, const pack::MenuPage& on, float alpha) const;
  void drawToast(SDL_Renderer* renderer) const;
  // The glow atlas of a font whose glyphs are read, from its picture.
  // Every letter's shape blurred (sigma in atlas texels), its place kept in
  // `cell` of the glyph.
  [[nodiscard]] static SurfacePtr bakeSoft(const SDL_Surface& atlas, Font& font, float sigma,
                                           SDL_FRect Font::Glyph::*cell, float strength);
  void drawDots(SDL_Renderer* renderer, const View& view, float alpha) const;
  void drawBulbs(SDL_Renderer* renderer, const std::string& table, const SDL_FRect& card,
                 float alpha) const;
  void drawRing(SDL_Renderer* renderer) const;  // Of the last button pressed.
  // MenuFx.cpp.
  void fx(SDL_Renderer* renderer, Fx sprite, float cx, float cy, float w, float h, float alpha,
          const Rgb* tint = nullptr, double angle = 0.0, bool flip = false) const;
  void drawMotes(SDL_Renderer* renderer, float alpha) const;
  void drawLogoHalo(SDL_Renderer* renderer, const SDL_FRect& logo, float alpha) const;
  void drawLogoLights(SDL_Renderer* renderer, const SDL_FRect& logo, float alpha) const;
  void drawFlourish(SDL_Renderer* renderer, const SDL_FRect& bar, float alpha) const;
  void drawToggle(SDL_Renderer* renderer, int which, bool on, bool usable, const SDL_FRect& rect,
                  float alpha) const;
  void drawVolumeLights(SDL_Renderer* renderer, const SDL_FRect& first, float wide,
                        float alpha) const;
  // `row`: above the control, not to its left.
  void drawMarker(SDL_Renderer* renderer, const SDL_FRect& to, float alpha, bool row) const;
  void drawTabGlow(SDL_Renderer* renderer, const SDL_FRect& tab, float alpha) const;
  void drawDialogFlare(SDL_Renderer* renderer) const;
  void drawConfetti(SDL_Renderer* renderer) const;
  void drawCheer(SDL_Renderer* renderer, const View& view, const pack::MenuElement& e,
                 const SDL_FRect& to, float alpha, bool behind) const;
  [[nodiscard]] Arrival arrival(const View& view, const pack::MenuElement& e) const;
  void loadSnapshot(const std::string& table, const pack::DesignScreen& where);
  void drawSnapshot(SDL_Renderer* renderer, float alpha) const;
  // Nothing is being played behind the screens: they are over the main page.
  [[nodiscard]] bool noLiveTable() const noexcept;
  // motion.control_feedback.disabled_tap: the element a press could not work.
  void bump(int index);
  void bump(std::string_view action, int delta);
  void setFocus(int index);  // The marker glides there.
  void cardArt(const SurfacePtr& frame);  // The shadow and tint of a card.
  // How far the cards are from their places, in the window's points.
  [[nodiscard]] float carouselOffset() const noexcept;
  [[nodiscard]] float carouselSpacing() const noexcept;  // Of the top screen.
  [[nodiscard]] float carouselSpacing(const pack::MenuPage* on) const noexcept;
  // The page's name follows the table in the middle of it.
  [[nodiscard]] std::string mainName() const;
  void arrange();
  void fitTabs();  // A tab for every table, and the strip's arrows from five.
  // The touch guide for this table's controls on this screen, in place of the
  // reference screen's page.
  void buildGuide(const std::string& table);
  // Where a side card's SAVED pill stands, as drawn at `to`.
  [[nodiscard]] SDL_FRect savedPill(const pack::MenuPage& on, const pack::MenuElement& card,
                                    const pack::MenuElement& hero, const SDL_FRect& to) const;
  [[nodiscard]] float tabScroll(const View& view) const;
  void drawFocus(SDL_Renderer* renderer, const SDL_FRect& to, float alpha, bool row) const;
  void drawPicture(SDL_Renderer* renderer, const std::string& name, const SDL_FRect& to,
                   float alpha, float bright = 1.0F) const;
  void drawCell(SDL_Renderer* renderer, std::string_view sheet, int column, int columns,
                int row, int rows, const SDL_FRect& to, float alpha, bool additive = false) const;
  void write(SDL_Renderer* renderer, std::string_view text, const pack::MenuText& slot,
             const SDL_FRect& to, float scale, float alpha) const;
  [[nodiscard]] static float measure(const Font& font, std::string_view text);
  [[nodiscard]] static std::vector<std::string> wrap(const Font& font, std::string_view text,
                                                     float width);
  // The licence text as the pages of the current screen's bay.
  [[nodiscard]] const std::vector<std::string>& licencePages() const;
  void placeSolo();
  [[nodiscard]] bool listed(const View& view, const pack::MenuElement& e) const;
  bool dismissError();
  static void ring(SDL_Renderer* renderer, const SDL_FRect& jewel, float stroke, float alpha);
  [[nodiscard]] int pageCount(const View& view) const;

  [[nodiscard]] int current() const;
  [[nodiscard]] MenuResult press(int index);
  [[nodiscard]] MenuResult pressed(int index);
  [[nodiscard]] bool guarded() const noexcept;
  [[nodiscard]] bool naming() const noexcept;  // The initials screen is up.
  [[nodiscard]] MenuResult typed(const SDL_KeyboardEvent& key);
  // The index of the element so named on the top screen, or -1.
  [[nodiscard]] int indexOf(std::string_view id) const;
  // The sounds of a new high score, at their moments.
  void celebrate();
  [[nodiscard]] MenuResult back();
  // How long the main page has been building; past the design's length
  // when it is built.
  [[nodiscard]] double introTime() const noexcept;
  [[nodiscard]] bool introducing() const noexcept;
  void skipIntro() noexcept { introAt_ = -10.0; introDue_ = false; }
  void push(View view, Change change);
  void pop(Change change);
  void replace(View view, Change change);
  void begin(Change change);
  void focusFirst();
  void moveFocus(int step);
  bool step(int delta);      // The carousel; false if it cannot go that way.
  // The list's cards follow a finger (carouselGesture).
  // Of the top screen, and of any page: a screen under a dialog or one that
  // is leaving is drawn from its own.
  [[nodiscard]] const pack::MenuElement* element(std::string_view id) const;
  [[nodiscard]] static const pack::MenuElement* element(const pack::MenuPage* page,
                                                        std::string_view id);
  [[nodiscard]] MenuResult endSwipe(float x);
  void turn(int delta);      // A page.
  void tab(int index);       // A table's tab.

  void sound(const std::string& name, float rate = 1.0F, float level = 1.0F);
  void speak(const std::string& name);
  void playMusic();

  screen::Idiom idiom_ = screen::Idiom::Desktop;
  pack::MenuReference reference_{};
  // The reference screen's pixels to a point, as the design is drawn.
  [[nodiscard]] float designPixels() const noexcept {
    return reference_.name.starts_with("desktop") ? 1.0F
           : reference_.name.starts_with("ipad")  ? 2.0F
                                                  : 3.0F;
  }
  pack::MenuDevice device_;
  // The touch guide as built, in the reference screen's points, and its table.
  std::optional<pack::MenuPage> guide_;
  std::string guideTable_;
  pack::MenuFit fit_{};
  screen::Surface surface_{};
  const AssetLoader* assets_ = nullptr;
  MenuModel model_;
  std::vector<Info> catalog_;
  // By table: title, on a touch screen, with a keyboard.
  std::map<std::string, std::vector<std::array<std::string, 3>>, std::less<>> howTo_;
  std::map<std::string, std::array<float, 4>, std::less<>> slices_;

  Uploads uploads_;
  std::map<std::string, TexturePtr, std::less<>> pictures_;
  std::map<std::string, Font, std::less<>> fonts_;
  std::map<std::string, Sfx, std::less<>> sounds_;
  pack::ClipMixer mixer_;
  bool heard_ = false;
  std::string song_;
  std::uint32_t random_ = 0x9e3779b9U;
  int spoken_ = 0;
  bool selectDue_ = false;  // "Select your table" waits for the sounds.

  std::vector<View> stack_;
  std::vector<View> leaving_;  // What was up before the change under way.
  Change change_ = Change::None;
  double changed_ = 0.0;
  int carousel_ = 0;  // The list's table.
  bool swipeable_ = false;  // The finger went down on the cards' band.
  bool swiping_ = false;    // And has moved far enough to drag them.
  float downX_ = 0.0F;
  float downY_ = 0.0F;
  float drag_ = 0.0F;
  float lastX_ = 0.0F;  // Where the finger was a moment ago, for its speed.
  double lastAt_ = 0.0;
  float settleFrom_ = 0.0F;  // The cards' way still to go after a swipe.
  double settledAt_ = -10.0;
  double turnedAt_ = -10.0;
  int focus_ = -1;    // An element of the top screen.
  int pressed_ = -1;
  int hover_ = -1;
  screen::Rect pressedFrame_{};
  bool keyboard_ = false;  // The keyboard has been used: show the focus.
  std::string armed_;      // A button that waits for a second press.
  double time_ = 0.0;
  double problemAt_ = 0.0;  // When the load error came up.
  double toastAt_ = -10.0;  // RESET HIGH SCORES was done.
  double pressedAt_ = -10.0;
  int squashed_ = -1;
  double ringAt_ = -10.0;  // The ring round pressedFrame_, over any screen.
  double shakenAt_ = -10.0;
  int shaken_ = -1;
  screen::Rect focusFrom_{};  // Where the focus's marker glides from.
  double focusAt_ = -10.0;
  float punch_ = 0.0F;
  float actuate_ = -1.0F;
  double tabAt_ = -10.0;       // A tab was chosen.
  int tabWay_ = 1;             // 1: to a later tab; -1: to an earlier one.
  TexturePtr launchArt_;
  int pageWay_ = 0;            // Which way the page turned.
  double flourishAt_ = -10.0;  // The carousel stepped, and which way.
  int flourishWay_ = 0;
  // The settings as last seen, and when each switch was thrown.
  std::array<bool, 3> toggleSeen_{};
  std::array<double, 3> toggledAt_{-10.0, -10.0, -10.0};
  int volumeSeen_ = -1;
  int volumeFrom_ = 0;
  double volumeAt_ = -10.0;
  mutable std::vector<Still> snapshot_;  // Textures are made as they are drawn.
  int overCues_ = 0;  // GAME OVER's later sounds made.
  bool fromInitials_ = false;  // GAME OVER follows the name: its score stands.
  bool reduceMotion_ = false;
  InitialsEntry entry_;
  int cheered_ = 0;         // How many of the new score's cues have been made.
  double tickAt_ = 0.0;     // The next tick of the score counting up.
  double introAt_ = -10.0;  // When the main page began to build.
  bool introDue_ = false;   // It waits for the pictures.
  int introCues_ = 0;       // How many of its sounds have been made.
  // The licences as pages, and the width they were wrapped to.
  mutable std::vector<std::string> licences_;
  mutable float licenceWidth_ = 0.0F;
};

}  // namespace pinball
