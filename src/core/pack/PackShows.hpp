#pragma once

#include <array>
#include <cstddef>
#include <cstdint>
#include <optional>
#include <span>
#include <string>
#include <string_view>
#include <vector>

#include "core/Vec2.hpp"
#include "core/pack/FlashPlaces.hpp"
#include "core/pack/LedBoard.hpp"
#include "core/pack/PackGame.hpp"
#include "core/pack/ShowSpec.hpp"

// Plays a table's light shows (docs/TABLES.md). Like PackLights it only reads
// the game: call observe() after every step, then ask what to show. All it
// answers follows from the steps observed, so the same game gives the same
// shows. Nothing is saved, and nothing here changes the game. After the first
// step on a table it does not allocate.
namespace pinball::pack {

inline constexpr std::size_t kMaxPlaying = 16;
inline constexpr std::size_t kMaxFxViews = 64;
inline constexpr std::size_t kMaxShowSounds = 16;

class PackShows {
 public:
  struct LampOverride {
    bool on = false;
    float level = 0.0F;
    float bloom = 0.0F;  // A flasher's, in table units.
    Tone colour{};
    std::uint32_t by = 0;  // Which playing show.
  };
  struct FxView {
    int sheet = 0;
    int frame = 0;
    Vec2 at{};
    float width = 0.0F;  // Table units.
    float height = 0.0F;
    float alpha = 0.0F;
    float angle = 0.0F;
    Tone colour{};
    bool additive = false;
    bool underBalls = false;
    bool coloured = false;  // The track names `colour` (tintedFx); else as it is.
  };
  struct PopupView {
    std::string_view text;
    std::string_view subtext;
    Vec2 at{};
    float size = 0.0F;  // Table units.
    float subSize = 0.0F;
    float alpha = 0.0F;
    Tone colour{};
    Tone accent{};
    bool pill = false;
    // The same while the words are the same: what a caller may cache them by.
    std::size_t slot = 0;  // Below kMaxPlaying * kMaxPopupTracks.
    std::uint32_t serial = 0;
  };

  void setReduceMotion(bool on) noexcept { reduceMotion_ = on; }
  // While nobody plays: shows triggered by "attract" loop.
  void setAttract(bool on) noexcept { attract_ = on; }
  // The best score kept, for {best}.
  void setBest(std::uint64_t score) noexcept { best_ = score; }
  // Whether the game's cue at this place in sounds() gives way: a show that
  // began in the step just observed, for what the cue is about, has a sound
  // of its own.
  [[nodiscard]] bool replaces(const PackGame& game, std::size_t cue) const noexcept;
  // A show with a sound of its own began for the moment at this place.
  [[nodiscard]] bool voiced(std::size_t moment) const noexcept {
    return moment < 64 && (voiced_ >> moment & 1U) != 0;
  }
  // For another game or table.
  void reset() noexcept;
  void observe(const PackGame& game);
  // Without reduce motion the step's large effects wait here to be let: a
  // rise begins only where its places allow (PackLights calls this once it
  // has let the lights). `apart` as FlashPlaces::allows.
  void limitFlashes(FlashPlaces& places, std::uint64_t step, std::uint64_t apart,
                    const FlashPlaces::Coming& coming = {}) noexcept;

  // One per lamp of the table.
  [[nodiscard]] std::span<const LampOverride> lamps() const noexcept { return lamps_; }
  // The table's light, or below 0 when no show says, and its tint if any.
  [[nodiscard]] float gi() const noexcept { return gi_; }
  [[nodiscard]] std::optional<Tone> tint() const noexcept { return tint_; }
  [[nodiscard]] Vec2 shake() const noexcept { return shake_; }
  // Whether a push began at this step, or was raised, that is firm enough to be
  // seen as a flash (and the table counts those).
  [[nodiscard]] bool pushFlashes() const noexcept { return pushFlashes_; }
  // That push comes lighter instead, as a second firm one soon after another
  // does, and is no flash: where the table has had those of this second.
  void softenPush() noexcept;
  // As the shows under way go on: the table's light `ahead` steps from now
  // (below 0 when the show that has it will be over), and how many steps it is
  // to the first such push more than `after` steps from now (0: none).
  [[nodiscard]] float giAhead(std::uint64_t ahead) const noexcept;
  [[nodiscard]] std::uint64_t nextPush(std::uint64_t after) const noexcept;
  [[nodiscard]] std::span<const FxView> fx() const noexcept {
    return std::span(fx_).first(fxCount_);
  }
  [[nodiscard]] std::span<const PopupView> popups() const noexcept {
    return std::span(popups_).first(popupCount_);
  }
  // Indices into TableSpec::sounds, to start this step.
  [[nodiscard]] std::span<const int> sounds() const noexcept {
    return std::span(sounds_).first(soundCount_);
  }
  // Where across the table what set off sounds()[i] happened; below zero: at
  // no one part.
  [[nodiscard]] float soundX(std::size_t i) const noexcept {
    return i < soundCount_ ? soundX_[i] : -1.0F;
  }
  // Music a show asks for this step: an index into TableSpec::sounds, or -1
  // for silence.
  [[nodiscard]] std::optional<int> music() const noexcept { return music_; }
  // The frame a show puts a sprite on, or -1.
  [[nodiscard]] int spriteFrame(std::size_t sprite) const noexcept {
    return sprite < sprites_.size() ? sprites_[sprite].frame : -1;
  }
  // The angle a show holds a sprite at, in degrees.
  [[nodiscard]] std::optional<float> spriteAngle(std::size_t sprite) const noexcept {
    return sprite < sprites_.size() ? sprites_[sprite].angle : std::nullopt;
  }
  // How much of that angle: less than 1 while it goes back to the game's.
  [[nodiscard]] float spriteAngleShare(std::size_t sprite) const noexcept {
    return sprite < sprites_.size() ? sprites_[sprite].share : 0.0F;
  }
  // How far shows have turned a spinning sprite beyond its own spin, degrees.
  [[nodiscard]] float spriteSpin(std::size_t sprite) const noexcept {
    return sprite < sprites_.size() ? sprites_[sprite].spin : 0.0F;
  }
  // The script's status readout, its values said: false if it has nothing to
  // say now. The strings keep their room for the next call.
  struct StatusWords {
    std::string state;
    std::string top;
    std::string bottom;
    std::string strip;
  };
  [[nodiscard]] bool status(const PackGame& game, StatusWords& into) const;
  // The LED board: what is up on it, and which of its two shapes is drawn.
  [[nodiscard]] LedBoard::View board() const noexcept { return board_.view(); }
  void setStrip(bool strip) noexcept { board_.setStrip(strip); }
  // Whether the table's display lines are for an LED board.
  [[nodiscard]] bool boarded() const noexcept { return boarded_; }
  // The score display's lines while a show has some.
  [[nodiscard]] const Message* message() const noexcept { return message_; }
  // The trail a show asks for while it lasts.
  [[nodiscard]] const Track* trail() const noexcept { return trail_; }
  [[nodiscard]] bool playing(std::string_view id) const noexcept;

 private:
  struct Running {
    bool used = false;
    bool attract = false;
    std::uint16_t show = 0;
    std::uint32_t serial = 0;
    std::uint64_t start = 0;  // The step it began.
    std::optional<Vec2> at;   // Where the event that began it happened.
    std::uint64_t points = 0;
    LiveValues values;
    std::array<std::array<char, kMaxPopupText + 1>, kMaxPopupTracks> words{};
    std::array<std::array<char, kMaxPopupText + 1>, kMaxPopupTracks> subwords{};
    std::array<float, kMaxTracks> alpha{};  // Fx: as last drawn,
    std::array<bool, kMaxTracks> rising{};  // and on its way up.
    std::array<char, 48> name{};  // What began it.
    bool muted = false;           // Another thing has the light and the words.
  };
  // A banner waiting for its place, or in it.
  struct Banner {
    bool used = false;
    const Track* track = nullptr;
    std::array<char, kMaxPopupText + 1> words{};
    std::array<char, kMaxPopupText + 1> subwords{};
    std::array<char, 48> name{};
    std::optional<Vec2> at;
    int priority = 0;
    std::uint64_t ready = 0;  // The step it may first show.
    std::uint64_t began = 0;  // One more than the step it did.
    std::uint32_t serial = 0;
  };
  // A moment that silences others, lately.
  struct Winner {
    std::array<char, 48> name{};
    std::uint64_t step = 0;  // One more than when.
  };
  struct SpriteOverride {
    int frame = -1;
    std::optional<float> angle;
    float share = 1.0F;
    float held = 0.0F;  // The last angle a show held it at,
    int released = -1;  // and the steps since it let go.
    float spin = 0.0F;
    float more = 0.0F;    // What the show that matters most turns it by, in
                          // rpm over its own.
    float turned = 0.0F;  // The game's own spin when last seen.
  };

  // Whether it did begin.
  bool start(const PackGame& game, std::size_t show, const Moment* moment, bool attract,
             std::optional<Vec2> at = std::nullopt);
  // True if a show with a sound of its own began.
  bool trigger(const PackGame& game, const Moment& moment);
  // `text` with each {key} said.
  void fill(const PackGame& game, const Running& running, std::string_view text,
            std::string& into) const;
  void play(const PackGame& game, Running& running, std::size_t index);
  void push(const Policy::Kick& kick, const Track& t, std::uint64_t step) noexcept;
  [[nodiscard]] Vec2 pushed(const Policy::Kick& kick, std::uint64_t step) const noexcept;
  [[nodiscard]] static bool silences(const Policy& policy, std::string_view winner,
                                     std::string_view other) noexcept;
  void coalesce(const PackGame& game);
  void quiet(const PackGame& game);
  void queue(const Banner& banner, const Policy& policy) noexcept;
  void banner(const PackGame& game);
  void post(const PackGame& game, const Running& running, const Message& written);
  void light(std::size_t lamp, std::uint32_t by, float level, Tone colour, float bloom) noexcept;

  const TableSpec* spec_ = nullptr;
  std::array<Running, kMaxPlaying> running_{};
  std::vector<LampOverride> lamps_;
  std::vector<SpriteOverride> sprites_;
  std::array<FxView, kMaxFxViews> fx_{};
  // The additive effects of this step, waiting to be let: each large one, and
  // the small ones where together they make a large area.
  struct LargeFx {
    std::size_t view = 0;  // Into fx_.
    std::size_t running = 0;
    std::size_t track = 0;
    FlashPlaces::Mask at;
    float wanted = 0.0F;
    float area = 0.0F;  // Its share of the table.
    bool large = false;
  };
  std::array<LargeFx, kMaxFxViews> large_{};
  std::size_t largeCount_ = 0;
  std::array<PopupView, kMaxPlaying * kMaxPopupTracks> popups_{};
  std::array<int, kMaxShowSounds> sounds_{};
  std::array<float, kMaxShowSounds> soundX_{};  // Beside sounds_.
  std::size_t fxCount_ = 0;
  std::size_t popupCount_ = 0;
  std::size_t soundCount_ = 0;
  std::optional<int> music_;
  std::optional<Tone> tint_;
  const Message* message_ = nullptr;
  Message said_;  // The message with its values said.
  LedBoard board_;
  bool boarded_ = false;
  bool tilted_ = false;     // As of this step,
  bool wasTilted_ = false;  // and the one before: a drain ends the tilt.
  std::string filled_;
  std::uint64_t best_ = 0;
  Banner active_;
  std::array<Banner, 8> waiting_{};
  std::uint64_t bannerFree_ = 0;  // No new banner before this step.
  float ducked_ = 0.0F;           // 0 clear to 1 out of a ball's way.
  std::array<Winner, 8> winners_{};
  std::size_t nextWinner_ = 0;
  std::uint64_t voiced_ = 0;  // A bit for each moment of the step observed.
  const Track* trail_ = nullptr;
  float gi_ = -1.0F;
  std::size_t giRunning_ = 0;  // Whose it is: into running_, and of that show
  std::size_t giTrack_ = 0;    // the track.
  Vec2 shake_{};
  bool pushFlashes_ = false;
  float shakeReach_ = 0.0F;
  // The push the table was last given, and where it was then.
  std::uint64_t pushAt_ = 0;
  float pushUnits_ = 0.0F;  // 0: none yet.
  float pushFrom_ = 0.0F;
  float pushSeconds_ = 0.0F;
  // One more than the step of the last firm one, and of the last that came whole.
  std::uint64_t firmAt_ = 0;
  std::uint64_t wholeAt_ = 0;
  std::uint64_t step_ = 0;
  std::uint64_t nextLargeFx_ = 0;
  std::uint64_t largeFxAt_ = 0;  // One more than the step of the last.
  std::uint64_t stirredAt_ = 0;  // Presentation::ambient: since when it is quiet,
  std::uint64_t ambientAt_ = 0;  // and one more than the step it last began.
  std::uint32_t serial_ = 0;
  bool reduceMotion_ = false;
  bool attract_ = false;
};

// The glows that trail each ball (Presentation::trail).
class PackTrail {
 public:
  static constexpr std::size_t kHistory = 128;  // Steps remembered: about a second.
  struct Dot {
    Vec2 at{};
    float radius = 0.0F;
    float alpha = 0.0F;
    Tone colour{};
    bool additive = true;
    int level = 0;
    int zLayer = 20;  // Its ball's.
  };

  // A table's ribbon: one for each ball fast enough, from the ball back.
  struct RibbonPoint {
    Vec2 at{};
    float core = 0.0F;  // Half widths here.
    float outer = 0.0F;
    float age = 0.0F;  // Seconds behind the newest step.
  };
  struct Streak {
    // Starts it at the ball as drawn, `behind` seconds short of the newest
    // step: what lies ahead of there is dropped.
    void startAt(Vec2 front, float behind);
    std::size_t slot = 0;  // Its ball's.
    std::vector<RibbonPoint> points;
    Tone core{};
    Tone outer{};
    float alpha = 0.0F;
    bool additive = true;
    int level = 0;
    int zLayer = 19;
  };

  void setReduceMotion(bool on) noexcept { reduceMotion_ = on; }
  void reset() noexcept {
    counts_.fill(0);
    streakCount_ = 0;
  }
  // Empty on a table without a ribbon.
  [[nodiscard]] std::span<const Streak> ribbons() const noexcept {
    return std::span(streaks_).first(streakCount_);
  }
  // `show` is the trail a show asks for just now, if any.
  void observe(const PackGame& game, const Track* show = nullptr);
  // Farthest from its ball first. Empty with reduce motion or no trail.
  [[nodiscard]] std::span<const Dot> dots() const noexcept { return std::span(dots_).first(count_); }

 private:
  std::array<std::array<Vec2, kHistory>, kMaxBalls> history_{};
  std::array<std::size_t, kMaxBalls> counts_{};
  std::array<std::size_t, kMaxBalls> heads_{};
  std::array<Dot, kMaxBalls * 32> dots_{};
  std::size_t count_ = 0;
  std::array<Streak, kMaxBalls> streaks_{};
  std::array<LauncherPhase, kMaxBalls> phases_{};  // Of the step before.
  std::size_t streakCount_ = 0;
  bool reduceMotion_ = false;
  void ribbon(const PackGame& game, const Track* show);
};

// The status readout as it is drawn: what stands now, and what it took over
// from while that fades out. A value that ticks changes in place.
class StatusBoard {
 public:
  struct Layer {
    PackShows::StatusWords words;
    float alpha = 0.0F;
  };
  void advance(const PackGame& game, const PackShows& shows, double seconds, bool reduceMotion);
  [[nodiscard]] const Layer& now() const noexcept { return now_; }
  [[nodiscard]] const Layer& was() const noexcept { return was_; }

 private:
  Layer now_;
  Layer was_;
  PackShows::StatusWords next_;
  double time_ = 0.0;
  float seconds_ = 0.0F;
  float from_ = 0.0F;
};

}  // namespace pinball::pack
