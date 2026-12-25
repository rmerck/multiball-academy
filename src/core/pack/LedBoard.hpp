#pragma once

#include <array>
#include <cstddef>
#include <cstdint>
#include <optional>
#include <string_view>

#include "core/pack/ShowSpec.hpp"

// The LED status board's message queue (the design's show_overlap_policy.json,
// channels.hud and priorityTiers): which callout is up, which wait, and how
// far each is into its transition. What a callout says comes from a show's
// "message" track. It does not allocate.
namespace pinball::pack {

inline constexpr std::size_t kBoardQueue = 8;

using BoardWords = std::array<char, kMaxPopupText + 1>;

struct BoardItem {
  int priority = 0;  // The show's: the design's tier.
  BoardMode mode = BoardMode::MessageBay;
  BoardTransition transition = BoardTransition::Fade;
  bool stripTwoPhase = false;  // The strip's title, then its second line.
  bool replacesScore = false;  // On the portrait strip,
  bool replacesWide = false;   // and on the wide panel.
  float seconds = 0.0F;        // Up on a wide panel,
  float stripHold = 0.0F;      // and on a portrait strip.
  BoardWords title{};
  BoardWords subtitle{};
  BoardWords ballText{};
  BoardWords stripTitle{};
  BoardWords stripSubtitle{};
  BoardWords stripBadge{};
  Tone tube{};  // The LED tint,
  float tubeHz = 0.0F;
  int fxSheet = -1;  // and the burst on the board, if any.
  int fxFrame = 0;
  int scene = -1;          // The moving scene behind it,
  float marqueeHz = 0.0F;  // and the arch bulbs' chase; 0: the table's.
  std::optional<JewelPattern> jewels;
  std::array<char, 48> name{};  // The moment that raised it.
  std::uint16_t show = 0;
  std::uint32_t serial = 0;  // One per callout.
  bool carried = false;      // Earned before the ball's end, and said after it.
  std::uint64_t asked = 0;   // The step it was raised.
};

// What the table is up to, for whether a message is still true.
struct BoardState {
  int balls = 1;  // With those still to be served.
  bool multiball = false;
  bool wizard = false;
  bool tilted = false;
  bool over = false;
  bool saving = false;
  bool riserUp = false;
};

// What a phone's strip says of a callout that takes the score's place, `age`
// seconds in: the wide bay's one line and the narrow bay's badge (empty: the
// narrow bay keeps what it had).
struct StripWords {
  std::string_view left;
  std::string_view right;
};
[[nodiscard]] StripWords stripWords(const BoardItem& item, float age) noexcept;

class LedBoard {
 public:
  enum class Phase : std::uint8_t { Enter, Hold, Exit };
  struct View {
    const BoardItem* item = nullptr;  // Null: the board shows the score.
    Phase phase = Phase::Hold;
    float u = 1.0F;    // How far through this phase, 0 to 1.
    float age = 0.0F;  // Seconds since it began.
    // The transition in effect: a fade with reduce motion.
    BoardTransition transition = BoardTransition::Fade;
    Ease ease = Ease::Linear;
    float scalePeak = 1.0F;
    // Seconds its scene has run, and is still to: saying a looping message
    // again leaves it going.
    float shown = 0.0F;
    float left = 0.0F;
    // While it comes in over another message, that one, frozen as it was: the
    // score never shows between two (messageHandoffRule).
    const BoardItem* from = nullptr;
    float fromAge = 0.0F;
    float fromShown = 0.0F;
  };

  void reset() noexcept;
  // Whether a callout of that moment is up or waiting.
  [[nodiscard]] bool holds(std::string_view name) const noexcept;
  // Which time a callout holds for.
  void setStrip(bool strip) noexcept { strip_ = strip; }
  // Raised in the step under way; taken or turned away by step().
  void post(const BoardItem& item) noexcept;
  void step(std::uint64_t step, const BoardRules& rules, bool reduceMotion,
            const BoardState& now = {}) noexcept;
  // Removes what `gone` says of; what is up only if it began no earlier than
  // `since`.
  template <class Gone>
  void drop(Gone gone, std::uint64_t since = 0) noexcept {
    keepIf(incoming_, incomingCount_, gone);
    keepIf(waiting_, waitingCount_, gone);
    if (up_ && began_ >= since && gone(current_)) {
      up_ = false;
    }
    if (handed_ && gone(from_)) {
      handed_ = false;
    }
  }
  [[nodiscard]] View view() const noexcept { return view_; }
  [[nodiscard]] std::size_t waiting() const noexcept { return waitingCount_; }

 private:
  using Items = std::array<BoardItem, kBoardQueue>;
  template <class Gone>
  static void keepIf(Items& items, std::size_t& count, Gone gone) noexcept {
    std::size_t kept = 0;
    for (std::size_t i = 0; i < count; ++i) {
      if (!gone(items[i])) {
        items[kept++] = items[i];
      }
    }
    count = kept;
  }
  void admit(BoardItem item, const BoardRules& rules, std::uint64_t step) noexcept;
  void remove(std::size_t at) noexcept;
  void begin(const BoardItem& item, std::uint64_t step) noexcept;
  [[nodiscard]] float holdOf(const BoardItem& item) const noexcept;
  [[nodiscard]] float hold() const noexcept { return holdOf(current_); }
  [[nodiscard]] bool overlong(const BoardItem& next, const BoardRules& rules,
                              std::uint64_t step) const noexcept;

  Items incoming_{};
  Items waiting_{};  // In the order they came.
  std::size_t incomingCount_ = 0;
  std::size_t waitingCount_ = 0;
  BoardItem current_{};
  BoardItem from_{};
  bool handed_ = false;  // current_ took over from from_.
  float fromAge_ = 0.0F;
  float fromShown_ = 0.0F;
  std::uint64_t shownSince_ = 0;
  // A phone's score is not hidden for longer than the design allows: since
  // when it has been, and since when it is seen again. Seen for less than the
  // breather, it counts as hidden all along.
  std::uint64_t hiddenSince_ = 0;
  std::uint64_t seenSince_ = 0;
  bool hidden_ = false;
  bool ran_ = false;
  bool counting_ = false;    // No ball left: game over is on its way.
  std::uint64_t last_ = 0;  // The step before this one.
  bool up_ = false;
  std::uint64_t began_ = 0;
  bool strip_ = false;
  View view_{};
};

}  // namespace pinball::pack
