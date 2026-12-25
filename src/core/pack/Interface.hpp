#pragma once

#include <array>
#include <cstddef>
#include <cstdint>
#include <optional>
#include <string>
#include <string_view>
#include <vector>

#include "core/pack/ShowSpec.hpp"
#include "core/ScreenLayout.hpp"

// The designed interface (assets/tables/interface/ui.json): where the table, the
// score display and the controls go on each reference screen, and how that
// carries to screens of other sizes. Everything is in points.
namespace pinball::pack {

// Strip is a wide window too small for the backbox: the score bar across the
// top and a side pod at each side of the table.
enum class ScreenMode : unsigned char { Desktop, Landscape, Strip, Flanked, Docked, Overlay };

enum class ControlId : unsigned char { FlipLeft, FlipRight, Launch, NudgeLeft, NudgeRight, Pause };
inline constexpr std::size_t kControls = 6;
inline constexpr std::size_t kJewels = 6;

inline constexpr std::size_t kKeyLines = 4;

// One line of words on the score bar or the backbox: its centre, its letters'
// height and the width it must fit in. A line the screen does not have has no
// height.
struct DesignText {
  float x = 0.0F;
  float y = 0.0F;
  float height = 0.0F;
  float width = 0.0F;
  bool gold = false;  // The gold figures, as drawn; else the lettering in colour.
  Tone colour{};
  Tone glow{};
};

// The same as shares of the bar or the backbox.
struct SkinText {
  float x = 0.5F;
  float y = 0.5F;
  float height = 0.0F;
  float width = 0.0F;
  bool gold = false;
  Tone colour{};
  Tone glow{};
  float least = 0.0F;  // Points the letters are never smaller than (backbox).
};

using Share = std::array<float, 4>;  // x, y, w, h as shares.

// A table's own measures (ui.json tableSkins.<table>), for a screen the design
// does not list. The values here are Abyss Carnival's.
struct SkinMetrics {
  Share stripScore{0.068F, 0.39F, 0.5026F, 0.416F};
  Share stripStatus{0.625F, 0.39F, 0.239F, 0.416F};
  std::array<float, 2> stripPause{0.924F, 0.5984F};
  float stripPauseSize = 0.68F;  // Of the bar's height.
  SkinText stripScoreText{0.3193F,          0.598F, 0.34F, 0.46F, true, {255, 232, 128},
                          {255, 200, 50}};
  SkinText stripBallText{0.7445F,          0.5965F, 0.24F, 0.195F, false, {255, 130, 230},
                         {255, 30, 175}};
  // Score, status, mode and mission windows of the backbox.
  std::array<Share, 4> panelBays{{{0.232F, 0.164F, 0.536F, 0.138F},
                                  {0.236F, 0.376F, 0.528F, 0.080F},
                                  {0.236F, 0.526F, 0.528F, 0.080F},
                                  {0.236F, 0.638F, 0.528F, 0.090F}}};
  SkinText label{0.5F, 0.195F, 0.022F, 0.44F, false, {155, 246, 255}, {0, 240, 255}};
  SkinText score{0.5F, 0.254F, 0.056F, 0.48F, true, {255, 232, 128}, {255, 200, 50}};
  SkinText ball{0.5F, 0.418F, 0.032F, 0.46F, false, {255, 120, 225}, {255, 25, 180}, 12.0F};
  SkinText mode{0.5F, 0.566F, 0.026F, 0.48F, false, {180, 255, 65}, {180, 255, 25}, 11.5F};
  SkinText mission{0.5F, 0.680F, 0.023F, 0.48F, false, {255, 215, 70}, {255, 185, 30}, 10.5F};
  // The keyboard's list of keys, and the plate under it, if it has one.
  Share plate{0.185F, 0.805F, 0.630F, 0.150F};
  std::string plateAsset;
  std::array<SkinText, kKeyLines> keys{
      {{0.5F, 0.832F, 0.021F, 0.56F, false, {155, 246, 255}, {0, 230, 255}},
       {0.5F, 0.864F, 0.021F, 0.56F, false, {155, 246, 255}, {0, 230, 255}},
       {0.5F, 0.896F, 0.021F, 0.56F, false, {155, 246, 255}, {0, 230, 255}},
       {0.5F, 0.928F, 0.021F, 0.56F, false, {155, 246, 255}, {0, 230, 255}}}};
  std::array<std::string, kKeyLines> keyWords{"[Z] / [/]  FLIP", "[SPACE]  LAUNCH",
                                              "[X] / [.]  NUDGE", "[ESC]  PAUSE"};
  // The status jewels; none where the diameter is 0.
  float jewelY = 0.742F;
  float jewelSize = 0.060F;
  std::array<float, kJewels> jewelX{0.325F, 0.395F, 0.465F, 0.535F, 0.605F, 0.675F};
  // Where launch and pause stand in the backbox of a wide screen.
  std::array<float, 2> launch{0.375F, 0.878F};
  std::array<float, 2> pause{0.665F, 0.878F};
};

struct DesignControl {
  screen::Rect art{};    // Where the picture is drawn, before it is turned.
  screen::Rect touch{};  // What a finger can hit.
  float angle = 0.0F;  // Degrees, clockwise.
};

// One screen's arrangement. A part the screen does not have is empty.
struct DesignScreen {
  ScreenMode mode = ScreenMode::Docked;
  bool tablet = false;
  screen::Surface surface{};
  screen::Rect table{};
  screen::Rect strip{};  // The score bar of upright screens.
  screen::Rect deck{};   // The console behind the thumb buttons; the left pod.
  screen::Rect deckRight{};  // The right pod of a sideways screen.
  screen::Rect panel{};  // The score backbox of wide screens.
  screen::Rect score{};
  screen::Rect status{};
  screen::Rect message{};  // Panel only.
  screen::Rect detail{};   // Panel only.
  std::array<screen::Rect, kJewels> jewels{};
  std::array<DesignControl, kControls> controls{};
  // The corner radius of dark glass laid in the bar's or the backbox's windows.
  float corner = 0.0F;
  DesignText scoreLabel;  // Backbox only.
  DesignText scoreText;
  DesignText ballText;
  DesignText modeText;     // Backbox only.
  DesignText missionText;  // Backbox only.
  // A keyboard screen's list of keys, and the plate under it (no width: none).
  std::array<DesignText, kKeyLines> keyText{};
  std::array<std::string, kKeyLines> keyWords;
  screen::Rect plate{};

  [[nodiscard]] const DesignControl& control(ControlId id) const noexcept {
    return controls[static_cast<std::size_t>(id)];
  }
};

// The wide panel's two bays, each centred on the table's line and clear of the
// ornament between them, and where its jewels go.
struct PanelBays {
  screen::Rect upper;
  screen::Rect lower;
};
[[nodiscard]] PanelBays panelBays(const DesignScreen& where, const BoardRules& rules) noexcept;
// Empty (no width) on a panel with no bulbs.
[[nodiscard]] screen::Rect jewelAt(const DesignScreen& where, const BoardRules& rules,
                                   std::size_t jewel) noexcept;

// How to play, said while a ball waits untouched at the plunger
// (hudBehavior.idleHints): the cabinet's third window has two lines; a phone's
// bar takes turns at two in its wide bay, with a word in the small one.
struct IdleHints {
  float after = 4.0F;  // Seconds.
  std::array<std::string, 2> touch{"HOLD SIDES TO FLIP", "HOLD TO LAUNCH"};
  std::array<std::string, 2> desktop{"Z / FLIP  X . NUDGE", "HOLD SPACE TO LAUNCH"};
  std::array<std::string, 2> strip{"HOLD TO LAUNCH", "SIDES TO FLIP"};
  float every = 2.0F;  // Seconds each of the two is up.
  std::string stripBadge = "LAUNCH!";
  Tone stripColour{155, 246, 255};
  Tone stripBadgeColour{255, 232, 128};
};

// How the score shown catches up with the score (hudBehavior.scoreCountUp):
// by how far behind it is, so long, and swelling so much as it starts.
struct CountUp {
  struct Tier {
    double most = 0.0;  // Points behind, at the most.
    float seconds = 0.0F;
    float peak = 1.0F;
  };
  bool enabled = true;
  // Seconds from one change of the number to the next, at the least (0: every
  // frame), and the points behind under which a change goes all the way.
  float every = 0.0F;
  double snap = 0.0;
  std::array<Tier, 3> tiers{{{99'999.0, 0.18F, 1.07F},
                             {999'999.0, 0.34F, 1.17F},
                             {1.0e18, 0.52F, 1.26F}}};
};

// The score as the display shows it, counting up to the score as it is.
class ScoreRoll {
 public:
  // Shows a score, with no count.
  void reset(std::uint64_t score) noexcept;
  // atOnce: a ball drained, its bonus, a tilt or the game's end. still: with
  // reduced motion.
  void advance(std::uint64_t score, double seconds, bool atOnce, bool still,
               const CountUp& how) noexcept;
  [[nodiscard]] std::uint64_t shown() const noexcept {
    return static_cast<std::uint64_t>(shown_);
  }
  [[nodiscard]] float scale() const noexcept { return scale_; }

 private:
  double shown_ = 0.0;
  double from_ = 0.0;
  double to_ = 0.0;
  double age_ = 0.0;
  double lasts_ = 0.0;
  double since_ = 1.0e9;  // The number last changed so many seconds ago.
  float peak_ = 1.0F;
  float scale_ = 1.0F;
};

struct InterfaceDesign {
  CountUp countUp;
  IdleHints idle;
  std::vector<DesignScreen> screens;
  SkinMetrics skin;
  float aspect = 2.0F / 3.0F;  // The playfield's width for its height.
};

// The design for this table: its own screens where ui.json gives it some
// (tableSkins.<table>.layouts), else the shared ones.
[[nodiscard]] std::optional<InterfaceDesign> parseInterface(std::string_view json,
                                                            std::string_view table = {});

// The pictures' height for their width (flippers) and width for their height
// (the backbox), which the arrangement is sized around.
struct ArtShape {
  float flipper = 399.0F / 720.0F;
  float panel = 1040.0F / 2019.0F;
};

// The design's own solver (compute_maximized_layout in its build_interface.py),
// which made the reference screens of ui.json, for a surface of any size.
// A tablet's controls keep clear of its bottom corners.
[[nodiscard]] DesignScreen solve(const screen::Surface& surface, screen::Idiom idiom, bool tablet,
                                 float tableWidth, float tableHeight, const ArtShape& art = {},
                                 const SkinMetrics& skin = {}) noexcept;

// The arrangement for this surface and a table of this shape: a reference
// screen gets its own from ui.json, any other is solved. A desktop surface
// keeps at least the insets of the design's desktop screen.
[[nodiscard]] DesignScreen arrange(const InterfaceDesign& design, const screen::Surface& surface,
                                   screen::Idiom idiom, float tableWidth, float tableHeight,
                                   bool tablet = false, const ArtShape& art = {}) noexcept;

// The same for the design's own playfield shape (its playfieldAspectRatio),
// where the table itself is not loaded.
[[nodiscard]] DesignScreen arrange(const InterfaceDesign& design, const screen::Surface& surface,
                                   screen::Idiom idiom, bool tablet, const ArtShape& art) noexcept;

}  // namespace pinball::pack
