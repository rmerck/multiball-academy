#pragma once

#include <cstdint>

// The way from the menu to a table being read in the background:
// tools/art/interface/ui.json, motion.screen_transitions.table_launch. Times
// and places only; platform/Curtain draws them.
namespace pinball::pack {

class LoadCurtain {
 public:
  enum class Load : std::uint8_t { Pending, Ready, Failed };

  // What step() says happened, as bits.
  static constexpr unsigned kPressSound = 1U;    // sfx_play_start
  static constexpr unsigned kCurtainSound = 2U;  // sfx_transition_curtain
  static constexpr unsigned kReveal = 4U;        // Put the table (or the menu again) underneath.
  static constexpr unsigned kOpenSound = 8U;     // sfx_transition_wings_open (wipe only).

  // The picture of the latest step.
  struct View {
    float leftX = -0.55F;   // Each wing's left edge, in screen widths.
    float rightX = 1.05F;
    bool wings = false;
    float veil = 0.0F;      // Reduce motion: the midnight veil, 0 to 1.
    float ball = 0.0F;      // The spinning pinball, 0 to 1.
    float degrees = 0.0F;   // Its turn.
    float aura = 0.0F;      // The glow on the seam.
    float label = 0.0F;     // "LOADING TABLE..." and the table's name.
    float ring = -1.0F;     // The press's ring: how far through, -1 none.
    float glint = -1.0F;    // The seam's impact, likewise.
    float sparks = -1.0F;
    float bloom = -1.0F;
    float scale = 1.0F;     // Of the table as the wings open.
    float punch = 0.0F;     // card_punch_bloom, how far through (not eased).
    bool covered = false;   // Nothing underneath shows.
  };

  static constexpr double kActuate = 0.14;
  static constexpr double kRing = 0.30;  // button_actuate.ringFx, from the press.
  static constexpr double kClose = 0.36;
  static constexpr double kMinHold = 0.28;
  static constexpr double kLabelAfter = 0.35;
  static constexpr double kLabelIn = 0.18;
  static constexpr double kLabelLeast = 0.40;
  static constexpr double kLabelOut = 0.12;
  static constexpr double kOpen = 0.34;
  static constexpr double kErrorOpen = 0.28;
  static constexpr double kFade = 0.22;       // Reduce motion, each way.
  static constexpr double kFadeHold = 0.25;

  void start(bool reduceMotion) noexcept;
  // The wings alone, between two screens (table_to_menu, pause_new_game): they
  // close, hold and open, with kReveal as they begin to open. Its sounds are
  // kCurtainSound as they close and kOpenSound as they open.
  void wipe(bool reduceMotion, double close, double hold, double open) noexcept;
  // Moves on by dt seconds, told how the load stands.
  unsigned step(double dt, Load load) noexcept;
  void stop() noexcept { phase_ = Phase::Idle; view_ = {}; }
  [[nodiscard]] bool active() const noexcept { return phase_ != Phase::Idle; }
  [[nodiscard]] bool failed() const noexcept { return failed_; }
  [[nodiscard]] bool reduceMotion() const noexcept { return reduce_; }
  [[nodiscard]] const View& view() const noexcept { return view_; }

 private:
  enum class Phase : std::uint8_t { Idle, Closing, Closed, Leaving, Opening };

  void look() noexcept;

  Phase phase_ = Phase::Idle;
  bool reduce_ = false;
  bool failed_ = false;
  bool pressed_ = false;  // The sounds already asked for.
  bool closing_ = false;
  double wipeClose_ = 0.0;  // Set: a wipe, with these times.
  double wipeHold_ = 0.0;
  double wipeOpen_ = 0.0;
  double time_ = 0.0;     // Since the press.
  double since_ = 0.0;    // When the phase began.
  double closedAt_ = 0.0;
  double labelAt_ = -1.0;  // -1: the label has not been shown.
  View view_;
};

}  // namespace pinball::pack
