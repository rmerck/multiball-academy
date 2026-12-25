#pragma once

#include <array>
#include <cstddef>
#include <cstdint>
#include <optional>
#include <string>
#include <vector>

#include "core/Vec2.hpp"

// Authored light shows, the table's presentation values and screen
// transitions, as a table file gives them (docs/TABLES.md, "Light shows").
// What an effect does comes from the file; nothing is played unless the file
// says so.
namespace pinball::pack {

class Json;
struct TableSpec;

inline constexpr std::size_t kMaxShows = 256;
inline constexpr std::size_t kMaxTracks = 24;      // In one show.
inline constexpr std::size_t kMaxPopupTracks = 4;  // In one show.
inline constexpr std::size_t kMaxKeys = 64;        // In one track.
inline constexpr std::size_t kMaxPopupText = 47;

struct Tone {
  std::uint8_t red = 255;
  std::uint8_t green = 255;
  std::uint8_t blue = 255;
  friend bool operator==(const Tone&, const Tone&) = default;
};

// A pixel of an effect's picture in a track's colour, as the design's renderer
// has it: as bright as the pixel was (and a third more) in that colour, its
// near-white middle kept toward white.
[[nodiscard]] Tone tintedFx(Tone colour, Tone pixel) noexcept;

// How a value goes from one key to the next.
enum class Ease : std::uint8_t {
  Linear,
  Step,
  In,
  Out,
  InOut,
  InOutSine,
  OutQuad,
  OutCubic,
  InOutQuad,
  InCubic,
  InOutCubic,
  OutQuart,
  Elastic,
  OutBack,  // Passes its end and comes back.,
  InQuart,
  InSine,
  OutSine,
};

// 0 to 1 between two keys, to how far the value has gone.
[[nodiscard]] float eased(Ease ease, float u) noexcept;

struct Key {
  float t = 0.0F;
  float v = 0.0F;
};

struct LampKey {
  float t = 0.0F;
  float level = 0.0F;
  bool coloured = false;  // Otherwise the lamp's own tint.
  Tone colour{};
};

// A named sheet of the design's pictures.
struct Sheet {
  std::string id;
  std::string image;
  int columns = 1;
  int rows = 1;
  float cellWidth = 0.0F;  // Table units at scale 1.
  float cellHeight = 0.0F;
  std::vector<std::string> frames;  // Names, in the sheet's order.
};

// How a kind of popup looks and arrives.
struct PopupStyle {
  float size = 28.0F;     // Table units, the height of the words.
  float subSize = 0.48F;  // The second line's, as a share of the first's.
  bool pill = false;      // A dark plate behind.
  float startScale = 0.4F;
  float overshoot = 1.18F;
  float popIn = 0.16F;     // Shares of the popup's time: grown to overshoot by,
  float settle = 0.30F;    // at rest by,
  float fadeFrom = 0.78F;  // and fading from.
};

// The LED status board (the design's channels.hud).
enum class BoardMode : std::uint8_t { None, MessageBay, StripBanner, Takeover };
enum class BoardTransition : std::uint8_t { WipeLeft, ZoomSlam, IrisBurst, VerticalFlip, Fade };
inline constexpr std::size_t kBoardTransitions = 5;

// The readout that stands between callouts while one of the script's states
// holds (baselineStatusDisplay): the wide panel's two lines and the portrait
// strip's narrow bay, with {values} to be filled in.
struct StatusLines {
  std::string state;
  std::string top;
  std::string bottom;
  std::string strip;
};

// How that readout is drawn ("style").
struct StatusStyle {
  Tone line1{214, 252, 255};
  Tone line2{255, 244, 166};
  Tone strip{255, 244, 166};
  Tone idle{214, 252, 255};
  Tone hurry{184, 255, 0};
  Tone glass{3, 6, 16};
  std::uint8_t wideAlpha = 184;
  std::uint8_t stripAlpha = 204;
  float appear = 0.18F;  // Seconds: in, from one state to another, and out,
  float change = 0.14F;
  float leave = 0.16F;
  float reduced = 0.08F;  // and any of them with less motion.
};

// The lettering and the sizes of the designed display (channels.hud:
// ledTextStyling, ledTextSizing, cabinetWindow1TitleWrapRule,
// widePanelWindow3LineRule and phoneStripMessageFrameSpec). What is here is
// what the design says, for a table that does not say.
struct LetterRules {
  // The dark edge, the coloured halo and the shadow; "line" is the letters'
  // line height.
  Tone edge{3, 5, 14};
  float edgeShare = 0.045F;
  float edgeLeast = 1.0F;  // Points.
  float edgeMost = 2.5F;
  float halo = 0.72F;  // How solid, and on a takeover.
  float takeoverHalo = 0.86F;
  float haloBlur = 0.14F;
  Tone shadow{2, 4, 12};
  float shadowAlpha = 0.78F;
  float shadowX = 0.045F;
  float shadowY = 0.072F;
  float shadowBlur = 0.08F;
  // The cabinet's top window: its inset, and shares of what is left.
  float topInset = 0.10F;       // Of the window's height,
  float topInsetMost = 6.0F;    // and no more, on a screen 960 high.
  float topOne = 0.72F;
  float topTwo = 0.45F;
  float topApart = 0.24F;
  std::size_t topOneLetters = 9;  // As short as this stays on one line.
  float secondInset = 0.12F;    // The second window, likewise.
  float secondInsetMost = 5.0F;
  float secondLine = 0.66F;
  // The third: heights as shares of the cabinet's.
  float thirdTitle = 0.030F;
  float thirdSub = 0.026F;
  float thirdTitleNarrowest = 0.80F;
  float thirdSubNarrowest = 0.84F;
  float thirdWrapBelow = 7.8F;  // Points of capitals.
  float thirdThreeScale = 0.88F;
  float thirdMargin = 3.0F;  // Points.
  // A phone's bar.
  float stripFrame = 1.8F;
  float stripGlow = 1.2F;
  float stripGlowAlpha = 0.35F;
  float stripFrameInset = 1.5F;
  float stripWidePadding = 4.5F;
  float stripSmallPadding = 3.0F;
  float stripInset = 2.0F;  // Above and below.
  float stripWideFill = 0.78F;
  float stripSmallFill = 0.74F;
  float stripLeastCap = 10.0F;
  // How heavy a message stands on a phone's bar, by its board mode
  // (phoneStripMessageFrameSpec.tierEmphasis): a small one, a banner and a
  // takeover. Where the design says nothing, the bar's own measures above.
  struct Weight {
    float wideFill = 0.78F;  // The letters' share of a bay's inner height.
    float smallFill = 0.74F;
    float frame = 1.8F;  // Points.
    float frameAlpha = 1.0F;
    float glow = 1.2F;
    float glowAlpha = 0.35F;
    float halo = -1.0F;  // Round the letters; below 0: as any line's.
    float peak = -1.0F;  // A zoom slam's size at first; below 0: the show's.
  };
  std::array<Weight, 3> stripWeights{};
  // The cabinet's windows at rest (cabinetWindowsAtRest): dark glass with
  // faint scanlines.
  bool rest = true;
  Tone restFill{3, 6, 16};
  std::uint8_t restAlpha = 184;
  float restStep = 4.0F;  // Points from one scanline to the next; 0: none.
  float restDarkening = 0.14F;
  // The same in a phone bar's two windows (phoneStripWindowsAtRest).
  bool stripRest = false;
  Tone stripRestFill{3, 6, 16};
  std::uint8_t stripRestAlpha = 184;
  float stripRestStep = 4.0F;
  float stripRestDarkening = 0.14F;
};

struct BoardRules {
  struct Motion {
    float enter = 0.16F;
    float exit = 0.14F;
    Ease ease = Ease::OutQuad;
    float scalePeak = 1.0F;
  };
  std::array<Motion, kBoardTransitions> motion{};
  int queue = 3;
  bool dedup = true;
  float minHold = 0.45F;
  // The same before one of its own tier takes its place, by tier
  // (sameTierArbitrationByTier). Below zero: never, it waits.
  std::array<float, 12> equalHold{0.45F, 0.45F, 0.45F, 0.45F, 0.45F, 0.45F,
                                  -1.0F, -1.0F, -1.0F, -1.0F, -1.0F, -1.0F};
  // Tiers up to this never wait behind a greater one; 4 where the design lets
  // tiers 5 and 6 wait (queueWhenBelowActive).
  int passing = 5;
  // Of the lowest tier in a full queue the oldest goes (queueOverflowRule);
  // not so, the newest.
  bool dropsOldest = false;
  // And before one of a greater tier does: tiers up to 4, 5 and 6, and from 7
  // on a wide panel and on a phone's strip (higherTierPreemptionRule).
  std::array<float, 4> greaterHold{0.45F, 0.45F, 0.45F, 0.45F};
  // With more than one ball in play, or in a finale, tier 5 leaves the board
  // alone (tier5MultiballQuietRule).
  bool quietMultiball = false;
  // A phone's score is hidden for no longer than this in one piece, and then
  // seen for this long before it is hidden again
  // (phoneStripScoreVisibilityRule).
  float mostHidden = 3.6F;
  float breath = 1.2F;
  bool breathPauses = false;  // What waits for that does not grow old.
  // The longest a message may wait for its turn, by tier, and for some by the
  // moment that raised it (maxQueueWaitSecByTier). Below zero: no limit.
  std::array<float, 12> mostWait{-1.0F, -1.0F, -1.0F, -1.0F, -1.0F, -1.0F,
                                 -1.0F, -1.0F, -1.0F, -1.0F, -1.0F, -1.0F};
  std::vector<std::pair<std::string, float>> waits;
  // Of these moments only the newest waits (sameFamilyQueueCollapse).
  std::vector<std::string> families;
  // What a moment makes untrue of what waits (purgeQueuedOnArrival): moments
  // by name, and all up to a tier.
  struct Purge {
    std::vector<std::string> arrivals;
    std::vector<std::string> gone;
    int tier = 0;
  };
  std::vector<Purge> purges;
  // What the table must be up to for a message still to be said
  // (dequeueTruthGuards): bits of Truth.
  enum Truth : std::uint16_t {
    kOneBall = 1U,
    kInPlay = 2U,
    kNoMultiball = 4U,
    kNoWizard = 8U,
    kNoTilt = 16U,
    kNotOver = 32U,
    kSaving = 64U,
    kRiserUp = 128U,
    kRiserDown = 256U,
  };
  struct Guard {
    std::vector<std::string> names;
    int tier = 0;
    std::uint16_t needs = 0;
  };
  std::vector<Guard> guards;
  bool bonusFirst = true;
  // How long the end of ball bonus is left to run before game over; 0: none.
  float bonusSeconds = 0.0F;
  // Where a wide panel's two lines are, as shares of its height, and the
  // ornament between them.
  float line1Y = 0.562F;
  float line2Y = 0.678F;
  float keepTop = 0.604F;
  float keepBottom = 0.638F;
  // The jewels on a wide panel, likewise; below zero: where the layout has
  // them. Some painted panels have no bulbs for them.
  float bulbsY = -1.0F;
  bool hasBulbs = true;
  // The letters' own colours over the dark glass of a lit window
  // ("contrastRule"); a callout's tint is only its rim and halo.
  Tone title{255, 253, 245};
  Tone subtitle{255, 244, 166};
  Tone ticker{214, 252, 255};
  // A badge alone beside a phone's score (soloRightBayBadgeColorHex).
  Tone badge{214, 252, 255};
  Tone glass{3, 6, 16};
  std::uint8_t glassAlpha = 217;
  StatusStyle status;
  LetterRules letters;
};

// The jewel strip's words (channels.hud.jewelPatterns).
enum class JewelPattern : std::uint8_t { Off, Chase, ChaseFast, Progress, Burst, Strobe, Fade };

// A moving scene behind a message, on the cabinet's windows
// (presentation.boardAnimations). Keys are seconds into the cycle; places
// are shares of the window, sizes of its height.
struct SceneSprite {
  int sheet = 0;
  std::vector<std::uint16_t> frames;
  float rate = 0.0F;  // Frames a second.
  std::vector<Key> x;
  std::vector<Key> y;
  std::vector<Key> scale;
  std::vector<Key> rotate;
  std::vector<Key> alpha;
  Ease ease = Ease::Linear;
  bool additive = false;
  bool tinted = false;  // In `tint` (tintedFx); else as it is.
  Tone tint{};
  float order = 0.0F;  // zOrder.
};

// The windows a takeover's scene is for, as bits.
inline constexpr std::uint8_t kSceneTitle = 1;  // window1: the score's.
inline constexpr std::uint8_t kSceneSecond = 2;
inline constexpr std::uint8_t kSceneBays = 4;  // window3.

struct BoardScene {
  std::string name;
  std::uint8_t windows = kSceneTitle;
  float scrim = 0.0F;  // Dark cushion under the words (darkenCenterScrimAlpha).
  float alpha = 1.0F;  // widePanelAlpha.
  bool loop = true;
  float cycle = 1.0F;
  float stillAt = 0.0F;  // With reduce motion.
  float stillAlpha = 0.5F;
  float fadeIn = 0.0F;
  float fadeOut = 0.0F;
  std::vector<SceneSprite> sprites;  // Back to front.
};

// A line or two for the score display.
struct Message {
  std::string title;
  std::string subtitle;
  std::string ballText;
  std::optional<JewelPattern> jewels;
  float marqueeHz = 0.0F;  // The arch bulbs' while it is up; 0: the table's.
  int scene = -1;          // "boardAnim": into Presentation::scenes.
  // For the LED board; None: the plain display's two lines.
  BoardMode board = BoardMode::None;
  BoardTransition transition = BoardTransition::Fade;
  bool stripTwoPhase = false;  // On a strip the title, then the second line.
  bool replacesScore = false;  // On a portrait strip,
  bool replacesWide = false;   // and on a wide panel: all three windows.
  float wideHold = 0.0F;       // 0: the track's seconds.
  float stripHold = 1.2F;
  std::string stripTitle;
  std::string stripSubtitle;
  std::string stripBadge;  // For the strip's narrow window.
  Tone tube{0, 245, 255};
  float tubeHz = 0.0F;
  int fxSheet = -1;  // "boardFx": a frame of a sheet.
  int fxFrame = 0;
};

struct Trail {
  bool present = false;
  float minSpeed = 0.0F;  // Units a second, on the playfield.
  Tone colour{};
  Tone rampColour{};
  std::vector<Tone> multiball;  // By ball.
  int samples = 7;
  float alpha = 0.38F;
  float width = 16.0F;
  float sampleSeconds = 0.016F;
  bool additive = true;
  // What takes its place while the table's rules say so (PackGame::trailStage).
  struct Stage {
    Tone colour{};
    int samples = 7;
    float alpha = 0.38F;
  };
  std::vector<Stage> stages;
};

// What the launcher is doing with a ball: served, drawn back (or at rest on the
// rod), struck, or nothing, as it is anywhere else on the table.
enum class LauncherPhase : std::uint8_t { Flight, Serve, Pull, Strike };

// presentation.ballTrail of shape "continuous_ribbon": one tapered streak
// behind each ball, a core within a soft halo.
struct RibbonTone {
  Tone core{};
  Tone outer{};
  float alpha = 1.0F;
};

struct Ribbon {
  bool present = false;
  float sampleSeconds = 0.008F;
  float spacing = 4.0F;  // Furthest two points of it lie apart, table units.
  float seconds = 0.0F;  // How far back it reaches,
  int maxPoints = 36;    // in this many moments at most.
  float minSpeed = 0.0F;  // Seen above this speed,
  float fullSpeed = 0.0F;  // fully from this one.
  float coreWidth = 0.0F;
  float outerWidth = 0.0F;
  float taper = 1.0F;
  bool additive = true;
  int zOffset = -1;  // From its ball's place in the drawing order.
  RibbonTone deck;
  RibbonTone ramp;  // On a rail with no colour of its own.
  std::vector<RibbonTone> rails;  // By element: on the rail,
  std::vector<RibbonTone> joins;  // and past where it runs on.
  std::vector<RibbonTone> multiball;  // By ball.
  struct Stage {
    float durationMul = 1.0F;
    float alphaMul = 1.0F;
    RibbonTone tone;
  };
  std::vector<Stage> stages;
  float calmAlpha = 1.0F;  // With reduced motion.
  float calmDuration = 1.0F;
  // By LauncherPhase: whether a ball has a ribbon in it, and the one that
  // starts it afresh, nothing from before left in it (-1: none does).
  std::array<bool, 4> phases{true, true, true, true};
  int freshAt = -1;
};

// Over and Waiting (for the launch) are lit as Attract and Play where neither
// the table nor the policy says otherwise.
enum class LightState : std::uint8_t { Attract, Play, Mode, Multiball, Wizard, Tilt, Over, Waiting };
inline constexpr std::size_t kLightStates = 8;

// How shows share the table (the design's show_overlap_policy.json, as
// "showPolicy"). Without one, none of this is done.
struct Policy {
  bool present = false;
  // Seconds a channel takes to go back to the live game after a show.
  float giRelease = 0.0F;
  float lampRelease = 0.0F;
  float toyRelease = 0.0F;
  Ease giEase = Ease::OutQuad;
  Ease lampEase = Ease::OutQuad;
  Ease toyEase = Ease::OutCubic;
  bool composite = false;  // The table's light is made as the formula says.
  int particles = 0;       // Effects at once; 0: the engine's own.
  // One banner at a time, the rest waiting.
  bool banners = false;
  int queue = 2;
  float stale = 3.0F;
  float gap = 0.0F;
  float minHold = 0.0F;
  float margin = 0.0F;   // Units clear at each side.
  float opacity = 1.0F;  // A banner's most,
  float near = 0.0F;     // and with a ball this close to it,
  float duck = 1.0F;     // this,
  float duckIn = 0.0F;   // reached in this long
  float duckOut = 0.0F;  // and left in this.
  // Reduce motion: a moving popup fades where it is instead of being left out.
  bool popupFade = false;
  // Nothing is written over the playfield.
  bool popupsOff = false;
  // The table shakes as one push out and back (cameraShake's
  // "single_recoil_kick"); not so, it rattles.
  struct Kick {
    bool present = false;
    float most = 3.2F;      // Table units,
    float longest = 0.22F;  // and seconds.
    float out = 0.035F;     // Out in this long,
    float outShare = 0.25F;  // at most this much of it all;
    float back = 2.2F;      // then back, as what is left of the time to this.
    float across = 0.42F;   // Its up and down for its side to side.
    float between = 0.5F;   // From the start of one to the next, at least.
    // One of `firm` units or more (0: they are all alike) waits for no lighter
    // one, only for the last firm one: `firmApart` seconds at the least, and
    // within `firmWhole` it is `againShare` of itself, `againMost` at the most.
    float firm = 0.0F;
    float firmApart = 0.5F;
    float firmWhole = 1.0F;
    float againShare = 0.48F;
    float againMost = 2.8F;
    // How far the strongest goes on the screen, in points; 0: as far as it does.
    float mostPoints = 0.0F;
    // From so many units on it counts as a flash of the whole table, for which
    // the lights make room (the guard's budget); 0: none does.
    float flash = 0.0F;

    // The part of every push that is drawn where a table unit is `scale` points.
    [[nodiscard]] float drawn(float scale) const noexcept {
      return mostPoints > 0.0F && most * scale > mostPoints ? mostPoints / (most * scale) : 1.0F;
    }
  } kick;
  BoardRules board;
  // Changes a second of the jewel strip's two chases, and with reduce motion.
  struct JewelRates {
    double chase = 4.5;
    double chaseStill = 1.5;
    double fast = 9.0;
    double fastStill = 2.0;
  } jewels;
  // Status lines for states a table's own readout does not word.
  std::vector<StatusLines> status;
  // The dark edge round a lit shot arrow, in table units; 0: none.
  float collarPx = 0.0F;
  Tone collar{3, 7, 20};
  float collarAlpha = 0.0F;
  // Of two things within `window` seconds, the winner silences the others'
  // light, popups and display lines. '*' stands for any run of characters.
  struct Rule {
    std::string winner;
    std::vector<std::string> suppresses;
  };
  std::vector<Rule> rules;
  float window = 0.0F;
};

struct Presentation {
  // The table's light in each state; below 0: the script says.
  std::array<float, kLightStates> gi{-1.0F, -1.0F, -1.0F, -1.0F, -1.0F, -1.0F, -1.0F, -1.0F};
  [[nodiscard]] float light(LightState state) const noexcept {
    const float own = gi[static_cast<std::size_t>(state)];
    return own >= 0.0F                     ? own
           : state == LightState::Over    ? gi[static_cast<std::size_t>(LightState::Attract)]
           : state == LightState::Waiting ? gi[static_cast<std::size_t>(LightState::Play)]
                                          : own;
  }
  float tintWash = 0.14F;  // A gi tint's strength as added light.
  // The background is clear round the table: the wash keeps to what is painted.
  bool washInShape = false;
  bool lamps = false;      // lampRendering was given.
  float unlitAlpha = 0.0F;
  float unlitBrightness = 1.0F;
  float litAlpha = 1.0F;
  float litBrightness = 1.0F;
  float haloRadius = 0.0F;  // For the lamp's half width; 0: no halo.
  float haloAlpha = 0.0F;
  float arrowHaloRadius = 0.0F;  // A shot arrow's own; 0: the others'.
  float arrowHaloAlpha = 0.0F;
  // A dark rim round a lit shot arrow, table units wide; 0: none.
  float arrowCollarPx = 0.0F;
  Tone arrowCollar{};
  float arrowCollarAlpha = 0.0F;
  float bloomRadius = 0.0F;  // A lit flasher's, when no show says; 0: none.
  float bloomAlpha = 0.88F;
  bool bloomRays = true;
  // Reduce motion may only be made gentler than the engine's own.
  float fadeSeconds = 0.0F;
  float maxFlashHz = 0.0F;
  float maxLargeFlashHz = 0.0F;
  float toySpinScale = 1.0F;  // Of the speed a toy goes round at of itself.
  // A spinner's sound climbs so many semitones with each turn, up to so many.
  float spinnerClimb = 0.0F;
  float spinnerHighest = 0.0F;
  float shakeDecay = 3.2F;  // exp(-decay * share of the time).
  float shakeAcross = 0.72F;  // Its up and down for its side to side,
  float shakeRate = 1.17F;    // and how much quicker that is.
  PopupStyle scorePop{};
  PopupStyle banner{38.0F, 0.48F, true};
  float marqueeHz = 2.0F;  // The panel's arch bulbs at rest.
  std::vector<BoardScene> scenes;
  Trail trail;
  Ribbon ribbon;
  std::vector<StatusLines> status;
  // Names the script's states are told by ("shortNames", "modeGoals"), as
  // {"modes.jelly_rave", "JELLY"}.
  std::vector<std::pair<std::string, std::string>> statusWords;
  [[nodiscard]] std::string_view statusWord(std::string_view key) const noexcept {
    for (const auto& [name, word] : statusWords) {
      if (name == key) {
        return word;
      }
    }
    return {};
  }
  Vec2 ringCenter{-1.0F, -1.0F};  // What "clockwise" goes round; below 0: the default.
  // A show for quiet play (rules.ambientPlayShow): with a ball in play it comes
  // once `after` seconds have gone by in which no show of `stirs` or more
  // began, `apart` seconds from its last at the least, and one of `ends` or
  // more ends it.
  struct Ambient {
    int show = -1;  // None.
    float after = 1.8F;
    float apart = 2.4F;
    int stirs = 3;
    int ends = 3;
    bool reduced = true;  // With reduce motion too.
  } ambient;
  Policy policy;
};

enum class PopupText : std::uint8_t { Literal, Score, Message };

// A sprite a track speaks for, and the frames it runs through there.
struct SpriteFrames {
  std::uint16_t sprite = 0;
  std::vector<std::uint16_t> frames;
};

struct Track {
  enum class Kind : std::uint8_t {
    Lamps,  // Keys.
    Wave,   // Lamps or flashers one after another.
    Gi,
    Fx,
    Sprite,
    Rising,  // A riser's pictures, one state after another.
    Toy,
    Shake,
    Popup,
    Message,
    Music,
    Sound,
    Trail,
  };
  Kind kind = Kind::Lamps;
  float t = 0.0F;  // From the show's start.
  float seconds = 0.0F;
  Ease ease = Ease::Linear;
  bool eases = false;  // The file said which.
  // With reduce motion: not at all, or (Gi) going from its lowest level only
  // this share of the way.
  bool stillWithout = false;
  float stillLowest = 0.0F;
  float stillShare = 1.0F;

  std::vector<std::uint16_t> lamps;  // Lamps, Wave: which, in their order.
  std::vector<LampKey> keys;         // Lamps; Gi uses the levels.
  bool tinted = false;               // Gi.
  // Wave: when each of `lamps` lights from t, and its place in the palette.
  std::vector<float> offsets;
  std::vector<std::uint16_t> ranks;
  float hold = 0.0F;
  float fadeOut = 0.0F;
  int repeats = 1;
  float interval = 0.0F;
  bool alternating = false;  // Every other one, then the rest.
  float level = 1.0F;
  float bloom = 0.0F;
  std::vector<Tone> palette;  // One colour, several, or the lamps' own.
  Tone colour{};              // Gi tint, fx, popup, trail.
  bool coloured = false;

  // Fx.
  int sheet = -1;
  std::vector<std::uint16_t> frames;  // Frames to run through; one holds.
  float fps = 0.0F;
  Vec2 at{};
  bool atEvent = false;  // Fx, Popup: at the part whose event started the show.
  Key scale{1.0F, 1.0F};  // From, to.
  Key alpha{1.0F, 1.0F};
  Key rotate{};  // Degrees.
  bool additive = false;
  bool underBalls = false;
  bool large = false;  // Big enough to count as a flash (LightShow.hpp).

  // Sprite and Toy. Rising: each entry puts one sprite on one frame from
  // `offsets`' time (from the show's start) on.
  std::vector<SpriteFrames> sprites;
  std::vector<Key> angle;  // Degrees.
  std::vector<Key> rpm;

  // Shake.
  float units = 0.0F;
  float hz = 26.0F;

  // Popup.
  PopupText text = PopupText::Literal;
  std::string words;
  std::string subwords;
  Tone accent{};
  bool banner = false;
  float size = 0.0F;
  float rise = 0.0F;
  std::vector<std::array<float, 5>> moves;  // t, x, y, alpha, scale.
  bool moving = false;

  int message = -1;  // Index into TableSpec::messages.
  int sound = -1;    // Sound, Music: into TableSpec::sounds; Music: -1 stops.

  // Trail.
  float width = 0.0F;
  int length = 0;
};

struct Show {
  std::string id;
  std::vector<std::string> triggers;
  std::vector<std::string> until;  // Names that end it.
  float seconds = 0.0F;
  bool loop = false;
  bool restart = true;  // Started again while playing: from the top, or let be.
  int priority = 0;
  bool notWhileTilted = false;  // "respectTiltLock": a tilted ball's end.
  std::vector<Track> tracks;
};

struct Transition {
  enum class Type : std::uint8_t { None, Fade, Slide };
  enum class From : std::uint8_t { Left, Right, Top, Bottom };
  Type type = Type::None;
  float seconds = 0.0F;
  Ease ease = Ease::Linear;
  From from = From::Bottom;
  Tone colour{18, 18, 58};  // The shell's own backdrop.
};

struct Transitions {
  Transition toTable;   // "picker->table"
  Transition pause;     // "pause"
  Transition gameOver;  // "gameOver"
};

// Reads "colors", "lampGroups", "sheets", "aliases", "shows", "presentation"
// and "transitions" into a table whose other parts are already read. Says in
// error what is wrong; what is merely not playable goes to spec.warnings.
void readShows(const Json& doc, TableSpec& spec, std::string& error);

}  // namespace pinball::pack
