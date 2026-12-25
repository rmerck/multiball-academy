#pragma once

#include <SDL3/SDL.h>

#include <map>
#include <memory>
#include <cstdint>
#include <span>
#include <string>
#include <utility>
#include <vector>

#include "core/FixedTimestep.hpp"
#include "core/Feedback.hpp"
#include "core/Input.hpp"
#include "core/Press.hpp"
#include "core/LoopPolicy.hpp"
#include "core/ScreenLayout.hpp"
#include "core/Sound.hpp"
#include "core/pack/SoundBoard.hpp"
#include "core/pack/PackGame.hpp"
#include "core/pack/PackLayout.hpp"
#include "core/pack/PackLights.hpp"
#include "core/pack/PackShows.hpp"
#include "platform/Assets.hpp"
#include "platform/BackgroundJob.hpp"
#include "platform/Curtain.hpp"
#include "platform/Menus.hpp"
#include "platform/PackSkin.hpp"
#include "platform/SaveStore.hpp"
#include "platform/ScoreStore.hpp"
#include "platform/TableLoad.hpp"

// Everything for the tables that come from files (assets/tables/<id>/): the
// list to choose from, and playing the one chosen. The classic table stays
// the App's own; while this is open the App hands it the events, the frames
// and the picture. With no such table in the build there is no shell at all.
namespace pinball {

// Whether this build offers Flight Academy (PINBALL_FLIGHT_ACADEMY).
inline constexpr bool kFlightAcademy = PINBALL_FLIGHT_ACADEMY != 0;

class PackShell {
 public:
  struct Entry {
    std::string id;
    std::string title;
  };
  // The sounds of the latest frames, for the App's mixer (those the table
  // has no file for) and for its haptics (all of them).
  struct Cues {
    SoundSet synth = 0;
    SoundSet felt = 0;
    // A flipper went up, pressed this hard (by side, left first); below zero:
    // it did not.
    std::array<float, 2> flipped{-1.0F, -1.0F};
    float ballHit = -1.0F;  // A ball met a flipper, at this speed.
    bool riserHit = false;
  };

  [[nodiscard]] static std::unique_ptr<PackShell> create(SDL_Window* window, SDL_Renderer* renderer,
                                                         screen::Idiom idiom,
                                                         std::string dataDirectory,
                                                         bool keepScores,
                                                         bool classic = kFlightAcademy);

  // What VoiceOver finds: the buttons on screen, in the window's points.
  struct Control {
    std::string label;
    screen::Rect frame;
  };
  [[nodiscard]] std::vector<Control> controls() const;
  // Presses the control at this place in controls().
  void activate(int index);

  // The player's choices as the menus show them.
  struct Preferences {
    bool sound = true;
    bool music = true;
    bool haptics = true;
    bool hapticsAvailable = false;
    int volume = 8;
    // The classic table's saved game.
    bool classicSaved = false;
    int classicBall = 0;
    bool guideSeen = false;  // The touch guide has been dismissed once.
  };
  void setPreferences(const Preferences& now);
  // A change of those choices, or of the classic table's scores, that the
  // menus asked for since the last call; MenuCommand::None if none.
  [[nodiscard]] MenuCommand takeRequest() noexcept { return std::exchange(request_, MenuCommand::None); }
  // The table the list is turned to, and whether it has a saved game.
  [[nodiscard]] const std::string& selected() const noexcept { return menus_->selected(); }
  [[nodiscard]] bool saved() const;
  // The loaded table's game, or null. For tests to watch the ball.
  [[nodiscard]] const pack::PackGame* game() const noexcept { return game_.get(); }
  // The menus' pictures and sounds are in.
  [[nodiscard]] bool menusReady() const noexcept { return !menuJob_; }

  // The designed pause over the classic table, which the App draws itself:
  // it hands the menus its input and frames while they are up, and takes
  // what they ask for (takeRequest).
  void pauseClassic(bool asked, int ball);
  void guideClassic();  // The designed touch guide over the classic table.
  void endClassic();
  [[nodiscard]] bool overClassic() const noexcept { return overClassic_; }
  void classicFrame(double seconds, bool reduceMotion);
  // Over the classic table's frame; the caller restores its presentation.
  void classicRender();
  [[nodiscard]] bool menusStill() const { return !menuJob_ && !menus_->animating(); }

  [[nodiscard]] bool open() const noexcept { return screen_ != Screen::Closed; }
  void openPicker();
  // The main page; `launch` when the application has just opened.
  void openMain(bool launch);
  // False once the player has chosen the classic table.
  void handleEvent(const SDL_Event& event);
  // Steps the game by the time that has passed.
  Cues frame(double seconds, bool reduceMotion);
  void render();
  // Adds the table's own sounds to what is already in out (interleaved
  // stereo) and limits the sum.
  void addAudio(std::span<float> out) noexcept;
  // The table's mixer has more to give the device.
  [[nodiscard]] bool sounding() const noexcept {
    return sound_.mixer().busy() || menus_->sounding();
  }
  [[nodiscard]] bool hasMusic() const noexcept;
  [[nodiscard]] bool playing() const noexcept { return screen_ == Screen::Playing; }
  // Table games played to their end, for the review prompt.
  [[nodiscard]] std::uint32_t finishedGames() const noexcept { return finishedGames_; }
  // The main page is up, with no game behind it.
  [[nodiscard]] bool onMainPage() const noexcept {
    return screen_ == Screen::Picker && menus_->screen().starts_with("title");
  }
  // The menus are up and a press acts on them.
  [[nodiscard]] bool menusTakingPresses() const noexcept {
    return screen_ == Screen::Picker && menus_->takingPresses();
  }
  // A table has been chosen and is being read.
  [[nodiscard]] bool loading() const noexcept { return screen_ == Screen::Loading; }
  // Nothing on screen moves, and nothing is being read, until the next event.
  [[nodiscard]] bool still() const noexcept {
    return (screen_ == Screen::Picker || screen_ == Screen::Paused) && !motion_.active() &&
           !curtainJob_ && !menuJob_ && !menus_->animating();
  }
  void setVolumes(bool sound, bool music) noexcept;
  // Stops the game where it is. `asked`: the player wants the pause menu;
  // otherwise the game was interrupted.
  void pause(bool asked = false);
  // Every texture died with the graphics device.
  void reloadTextures();
  // The application is closing: an unfinished game is saved for next time,
  // or, where it cannot be, its score is kept.
  void suspend();
  // What fingers and keys hold now.
  [[nodiscard]] InputState input() const noexcept;

 private:
  enum class Screen : std::uint8_t { Closed, Picker, Loading, Playing, Paused, Over };
  std::uint32_t finishedGames_ = 0;
  // What a finger or the mouse went down on.
  enum class Hold : std::uint8_t { None, Left, Right, Launch, Nudge, NudgeLeft, NudgeRight, Pause, Menu };
  struct Touch {
    SDL_FingerID finger = 0;
    Hold hold = Hold::None;
  };

  PackShell(SDL_Window* window, SDL_Renderer* renderer, screen::Idiom idiom,
            std::string dataDirectory, bool keepScores, std::unique_ptr<AssetLoader> assets,
            std::vector<Entry> entries, std::unique_ptr<Menus> menus);

  [[nodiscard]] screen::Surface surface() const noexcept;
  [[nodiscard]] pack::PackLayout layout() const noexcept;
  // What both of the above do before their screen is shown.
  void openMenus();
  // Which table was played last and which game was saved last, kept between
  // runs.
  void noteTable(const std::string& id, bool saved);
  // Does what a menu asked for.
  void act(const MenuResult& result);
  // Closes the wings over the screen before `command` is done; false if they
  // cannot be drawn and it should be done now.
  bool startWipe(MenuCommand command);
  void stepWipe(double seconds);
  void finish(MenuCommand command);  // What the wings covered.
  // The tables, their saved games and scores, as the menus show them.
  void refreshTables();
  void startMenuJob();
  void stepMenus(double seconds, bool reduceMotion);
  void resetScores();
  // Reads the table in the background while the curtain closes over the
  // menu; arrive() or loadFailed() follows.
  void beginLoad(int item);  // 1 + its place in entries_.
  void startTableJob();
  void startCurtainJob();
  [[nodiscard]] PackSkin::Screen skinScreen() const noexcept;
  // The textures and the curtain's next moment.
  void stepLoading(double seconds);
  void arrive();
  // PLAY AGAIN: the curtain closes over the end of the game, and a new one is
  // under it as it opens.
  void beginReplay();
  // A new game of the table already loaded.
  void newGame();
  // `notice`: the unreadable save's notice is up, and closes as dialogs do.
  void firstLook(bool notice = false);
  void loadFailed();
  void unload() noexcept;
  // Keeps the score of a game being given up or finished.
  void keepScore();
  [[nodiscard]] SaveStore savedGame(const std::string& id) const;
  [[nodiscard]] SaveStore savedBall(const std::string& id) const;
  void showPause(bool asked);
  // Saves the game on screen if it is unfinished. False if there is none or
  // it could not be written.
  bool saveGame();
  void forgetSavedGame();
  void loadTextures();
  void press(SDL_FingerID finger, float x, float y, std::uint64_t ns = 0);
  // The motion sensor's readings, and the presses they settle.
  void sensePresses();
  void release(SDL_FingerID finger, float x, float y, bool cancelled);
  void key(const SDL_KeyboardEvent& key);
  void releaseControls() noexcept;
  void drawTable(const SDL_FRect& area);
  // Remembers where everything is before a frame's last step, so that the
  // picture can be drawn part-way between that step and the one before it.
  void keepPrevious();
  void drawHud(const pack::PackLayout& where);
  void drawScene(float density);
  // One step's light shows: what they play and what they make heard.
  void stepShows();
  void rollScore(double seconds);
  // A round glow of light, `radius` points, centred on (x, y).
  void drawBoardLights(const pack::DesignScreen& where, const PackSkin::Readout& now);
  void glow(float x, float y, float radius, pack::Tone colour, float alpha, bool rays,
            bool additive = true);
  void drawFx(const SDL_FRect& area, bool underBalls);
  void drawPopups(const SDL_FRect& area);
  void drawTransition(float width, float height);
  [[nodiscard]] pack::DesignScreen designed() const noexcept;
  [[nodiscard]] PackSkin::Readout readout() const;
  [[nodiscard]] SDL_Texture* texture(const std::string& file) const noexcept;

  SDL_Window* window_;
  SDL_Renderer* renderer_;
  screen::Idiom idiom_;
  std::string dataDirectory_;
  bool keepScores_;
  // Whether this file is a game of the table's that would be resumed.
  [[nodiscard]] bool resumable(const std::string& id) const;
  // Puts the initials screen's letters to the score waiting for them.
  void keepInitials();
  void showGameOver();
  bool classic_ = kFlightAcademy;  // Flight Academy is offered.
  // What resumable() last read of each table, and what it found.
  mutable std::map<std::string, std::pair<std::vector<std::uint8_t>, bool>> resumable_;
  std::unique_ptr<AssetLoader> assets_;  // The menus keep its address.
  std::vector<Entry> entries_;

  // Each job is declared after what it writes, so it is stopped first.
  std::unique_ptr<Curtain> curtain_;
  std::unique_ptr<BackgroundJob> curtainJob_;  // Null once its textures are made.
  std::unique_ptr<TableParts> parts_;
  std::unique_ptr<BackgroundJob> tableJob_;
  std::unique_ptr<Menus> menus_;
  std::unique_ptr<BackgroundJob> menuJob_;  // Null once the menus are ready.
  // The picture iOS showed while the app started, until the menus are in.
  TexturePtr launchArt_;
  pack::LoadCurtain motion_;
  // The wings between a table's menus and the main one, and what waits under
  // them (None once it is done).
  pack::LoadCurtain wipe_;
  MenuCommand wiping_ = MenuCommand::None;
  bool menusStarted_ = false;
  int chosen_ = 0;  // The table being loaded: 1 + its place in entries_.
  MenuCommand request_ = MenuCommand::None;
  std::string lastPlayed_;
  std::string lastSaved_;
  bool classicSaved_ = false;
  bool guideSeen_ = false;
  bool overClassic_ = false;
  int classicBall_ = 0;
  std::string chosenTitle_;
  unsigned sounds_ = 0;  // The curtain's, waiting to be played.
  bool fresh_ = false;   // The curtain has yet to take its first step.
  bool replay_ = false;  // The curtain is up for PLAY AGAIN: nothing is read.
  bool pauseOnArrival_ = false;

  Screen screen_ = Screen::Closed;
  Entry playingEntry_;
  std::unique_ptr<pack::PackGame> game_;
  std::map<std::string, TexturePtr> textures_;
  std::unique_ptr<PackSkin> skin_;  // Null: the plain display and buttons.
  std::map<std::string, pack::Clip> clips_;  // By file.
  pack::PackLights lights_;
  pack::SoundBoard sound_;
  pack::PackShows shows_;
  pack::StatusBoard statusBoard_;
  pack::PackTrail trail_;
  TexturePtr softGlow_;
  TexturePtr starGlow_;
  TexturePtr flashCore_;
  std::map<FxTint, TexturePtr> fxTints_;
  mutable BoardArt boardArt_;  // Draws into its own target.
  float tintAlpha_ = 0.0F;  // A show's wash over the table, eased.
  pack::Tone tint_{};
  bool showMusic_ = false;  // A show has set the music.
  pack::ScoreRoll roll_;
  bool scoreAtOnce_ = false;  // A step since the last frame ended the count.
  bool reduceMotion_ = false;
  Screen drawnScreen_ = Screen::Closed;
  const pack::Transition* transition_ = nullptr;
  double transitionTime_ = 0.0;
  std::unique_ptr<ScoreStore> scoreStore_;
  HighScores scores_;
  FixedTimestep timestep_;
  PauseClock clock_;
  std::array<std::optional<pack::Ball>, pack::kMaxBalls> previousBalls_{};
  std::vector<pack::SpriteState> previousSprites_;
  std::uint64_t previousStep_ = 0;  // The step count they were taken at.
  std::vector<Touch> touches_;
  press::PressSense sense_;
  std::array<bool, 2> flipWaiting_{};  // A flipper went up, not yet felt.
  InputState keys_;
  InputState latched_;  // Presses the game has not stepped on yet.
  int activationDraw_ = 0;  // Steps left of an accessibility activation's draw.
  std::string music_;
  std::string problem_;  // Why the last table chosen did not load.
  // The screen as last seen, to notice a fold or a turn.
  float shownWidth_ = 0.0F;
  float shownHeight_ = 0.0F;
  bool scoreKept_ = false;
  bool newBest_ = false;
  // The last score's place in the table, and whether it waits for a name.
  std::size_t place_ = HighScores::kCapacity;
  bool naming_ = false;
  bool flipped_ = false;  // The player has found the flippers.
  double idleSince_ = -1.0;  // Table seconds since the ball lay at the plunger.
};

}  // namespace pinball
