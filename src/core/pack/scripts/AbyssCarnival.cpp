#include "core/pack/scripts/AbyssCarnival.hpp"

#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <string>
#include <string_view>

#include "core/pack/Archive.hpp"
#include "core/pack/PackGame.hpp"

namespace pinball::pack {

namespace {

// kShots also stands for no shot. The booth counts in combos only.
enum Shot : std::size_t { Orbit, Abyss, Prism, Maw, Tidal, Ferris, kShots, Booth };
constexpr std::array<const char*, kShots> kShotNames{
    "left_orbit", "abyss_ramp", "captive_prism", "maw_lock", "tidal_coaster", "ferris_loop"};

enum Mode : std::size_t { JellyRave, CoralRush, Frenzy, Surge, Blitz, Dive, kModes };
constexpr std::array<const char*, kModes> kModeLamps{
    "lamp_mode_jelly_rave", "lamp_mode_coral_rush",  "lamp_mode_ferris_frenzy",
    "lamp_mode_prism_surge", "lamp_mode_ticket_blitz", "lamp_mode_abyss_dive"};
constexpr std::array<const char*, kModes> kModeNames{
    "JELLY RAVE",  "CORAL RUSH",   "FERRIS FRENZY",
    "PRISM SURGE", "TICKET BLITZ", "ABYSSAL DIVE"};
// The detail of mode_start:<name> and mode_complete:<name>, in Mode's order.
constexpr std::array<const char*, kModes> kModeMoments{
    "jelly_rave", "coral_rush", "ferris_frenzy", "prism_surge", "ticket_blitz", "abyss_dive"};
constexpr std::array<double, kModes> kModeSeconds{35.0, 35.0, 40.0, 30.0, 35.0, 40.0};

constexpr std::array<const char*, 4> kTick{"t", "i", "c", "k"};
constexpr std::array<const char*, 4> kRide{"r", "i", "d", "e"};
constexpr std::array<const char*, 5> kLowerLanes{"left_outlane", "left_combo", "left_safe",
                                                "right_inlane", "right_outlane"};
constexpr std::array<const char*, 2> kSpinners{"spinner_starfish", "spinner_ferris_orbit"};
constexpr std::int64_t kSurgeStart = 4'000'000;
constexpr std::int64_t kSurgeStep = 1'500'000;
constexpr std::int64_t kSurgeFloor = 500'000;
constexpr std::int64_t kSurgeDrop = 100'000;  // A second.
constexpr std::array<const char*, 3> kJaw{"drop_jaw_j", "drop_jaw_a", "drop_jaw_w"};
constexpr std::array<int, 5> kBonusSteps{2, 3, 5, 8, 10};
constexpr std::array<std::int64_t, 3> kCombo{200'000, 500'000, 1'000'000};
constexpr std::array<std::int64_t, 4> kRush{750'000, 1'500'000, 2'500'000, 4'000'000};
constexpr std::array<Shot, 4> kDive{Abyss, Maw, Tidal, Ferris};
constexpr std::int64_t kDiveStep = 350'000;  // rules.modeStepPoints.abyss_dive.
constexpr float kUnfocused = 0.15F;  // lampRendering.multiballNonTargetDotScale.
// The dots a multiball dims (rules.multiballLampFocusRule): a lamp is one of
// them if its id starts so.
constexpr std::array<std::string_view, 11> kAmbient{
    "lamp_roll_tick_", "lamp_target_ride_", "lamp_drop_jaw_",     "lamp_combo_",
    "lamp_voltage_",   "lamp_mult_",        "lamp_roll_left_",    "lamp_roll_right_",
    "lamp_plunger_",   "lamp_mode_",        "lamp_shot_"};  // Pips; see paint().
constexpr float kJawOpen = -42.0F;  // From shut, as the layout draws it.
constexpr Vec2 kKickback{35.0F, 800.0F};  // The kickback_left sensor.
// The Rising Kraken Bell-Tower. A table without it loses nothing else.
constexpr const char* kSpire = "rising_kraken_spire";
constexpr std::uint64_t kSpireFirstMark = 1'500'000;
constexpr std::uint64_t kSpireMarkEvery = 3'000'000;
constexpr int kSpireHits = 6;
constexpr double kSpireWarning = 6.0;  // Seconds: its lamps hurry.
constexpr std::size_t kSpireLamps = 6;  // The chase; the wizard lamp only flashes.
constexpr Rgb kCyan{0, 245, 255};
constexpr Rgb kGold{255, 184, 48};
// The design's lamp states (rules.lampStates): blinks a second.
constexpr double kSlowHz = 1.2;   // blink_slow
constexpr double kPulseHz = 1.2;  // pulse_smooth
constexpr double kFastHz = 2.0;   // blink_fast
// rules.kickbackRelitBlinkSec and rules.upperFlipLitHoldSec.
constexpr double kKickbackRelitSeconds = 4.0;
constexpr double kUpperFlipSeconds = 3.5;

// A blink at `hz`, in the table's colour of that name; a table without the
// colour, or no name, keeps the lamp's own.
LampStyle style(const PackGame& game, double hz, std::string_view colour = {},
                bool smooth = false) {
  LampStyle out{hz, smooth, false, {}};
  if (const Tone* tone = game.spec().findColour(colour)) {
    out.coloured = true;
    out.colour = {tone->red, tone->green, tone->blue};
  }
  return out;
}

std::string numbered(std::string_view stem, int n) {
  return std::string(stem) + std::to_string(n);
}

class AbyssCarnival final : public TableScript {
 public:
  void event(PackGame& game, std::string_view name) override;
  void step(PackGame& game) override;
  void archive(Archive& a) override;
  void resumed(PackGame& game) override { common(game); }
  // For the board's readout between callouts; it changes nothing.
  [[nodiscard]] std::string_view status(const PackGame& game,
                                        LiveValues& values) const override;

 private:
  [[nodiscard]] bool running(const PackGame& game, Mode m) const {
    return modeEnds_[m] > game.seconds();
  }
  // What an award pays, with every multiplier in it.
  [[nodiscard]] std::uint64_t worth(const PackGame& game, std::int64_t points) const {
    const int twice = showdown_ ? 2 : 1;
    const int voltage = voltage_ + (game.seconds() < spireVoltageEnds_ ? 1 : 0);
    return static_cast<std::uint64_t>(points * voltage * twice);
  }
  void score(PackGame& game, std::int64_t points) const { game.addScore(worth(game, points)); }
  // What any moment's text may ask for.
  void common(PackGame& game) const {
    game.setValue("mult", std::int64_t{voltage_ + (game.seconds() < spireVoltageEnds_ ? 1 : 0)});
    game.setValue("bonus_x", std::int64_t{bonusTimes()});
    game.setValue("locks", std::int64_t{locks_});
  }
  [[nodiscard]] int bonusTimes() const {
    return bonusStep_ == 0 ? 1 : kBonusSteps[static_cast<std::size_t>(bonusStep_ - 1)];
  }
  // Names a moment for the light shows.
  void tell(PackGame& game, std::string_view moment, std::uint64_t points = 0) const {
    common(game);
    game.raiseMoment(moment, points);
  }
  void tellTimed(PackGame& game, std::string_view moment, double seconds,
                 std::uint64_t points = 0) const {
    game.setValue("seconds", static_cast<std::int64_t>(std::ceil(std::max(0.0, seconds))));
    tell(game, moment, points);
  }
  // "mode_step:<mode>" and the like.
  void tellMode(PackGame& game, const char* kind, std::size_t mode, int count, int left,
                std::uint64_t points = 0) const {
    game.setWords("mode", kModeNames[mode]);
    game.setValue("count", std::int64_t{count});
    game.setValue("left", std::int64_t{left});
    tellTimed(game, std::string(kind) + ':' + kModeMoments[mode], modeEnds_[mode] - game.seconds(),
              points);
  }
  void lightKickback(PackGame& game) {
    if (!kickbackLit_) {
      kickbackLit_ = true;
      kickbackRelitUntil_ = game.seconds() + kKickbackRelitSeconds;
      tell(game, "kickback:lit");
    }
  }
  [[nodiscard]] std::size_t nextMode() const;
  void endWizard(PackGame& game);
  void timers(PackGame& game);
  void listen(PackGame& game, std::string_view name);
  // `moment` names it for the light shows; empty names nothing.
  void jackpot(PackGame& game, std::int64_t points, const char* text, std::string_view moment,
               std::string_view sound = "jackpot", bool flat = false) {
    const std::uint64_t before = game.score();
    game.addScore(flat ? static_cast<std::uint64_t>(points) : worth(game, points));
    if (!moment.empty()) {
      tell(game, moment, game.score() - before);
    }
    game.say(text);
    game.playSound(sound);
    game.playSprite("jackpot_ring");
    cheerUntil_ = game.seconds() + 1.5;
    // The Ringmaster cheers only jackpots and the Grand Midway Combo.
    if (moment.starts_with("jackpot:") || moment == "combo:grand") {
      octopusUntil_ = cheerUntil_;
    }
    flashAll(game, 1.2);
  }
  // The table's sound of that name, or the jackpot's.
  [[nodiscard]] static std::string_view own(const PackGame& game, std::string_view name) {
    const bool there = std::ranges::any_of(game.spec().sounds,
                                           [name](const SoundFile& s) { return s.name == name; });
    return there ? name : std::string_view("jackpot");
  }
  void flash(const PackGame& game, int flasher, double length) {
    flashUntil_[static_cast<std::size_t>(flasher)] = game.seconds() + length;
  }
  void flashAll(const PackGame& game, double length) {
    flashUntil_.fill(game.seconds() + length);
  }

  void start(PackGame& game);
  void raiseSpire(PackGame& game);
  void passScoreMarks(PackGame& game);
  bool skipScoreMarks(const PackGame& game);
  void spireHit(PackGame& game);
  void newBall(PackGame& game);
  // `loop`: the Ferris shot itself, not one of the targets beside it.
  void shot(PackGame& game, Shot which, bool loop = true, std::uint64_t paid = 0);
  void flow(PackGame& game, Shot which);
  void ferrisTarget(PackGame& game, std::string_view id);
  void ticketStep(PackGame& game);
  void mystery(PackGame& game);
  void modeDone(PackGame& game, Mode mode, std::int64_t points, const char* text);
  void spireLamps(PackGame& game) const;
  void rollover(PackGame& game, std::string_view id);
  void standup(PackGame& game, std::string_view id);
  void booth(PackGame& game);
  void startMode(PackGame& game);
  void lockBall(PackGame& game);
  void startMawMultiball(PackGame& game);
  void startFerrisMultiball(PackGame& game);
  void startShowdown(PackGame& game);
  void startWizard(PackGame& game);
  void openJaw(PackGame& game);
  void closeJaw(PackGame& game);
  void lightTick(PackGame& game, std::size_t lane);
  void stepBonus(PackGame& game, int steps);
  void mawJackpot(PackGame& game);
  void wizardJackpot(PackGame& game);
  void spinHalves(PackGame& game);
  void leftOrbit(PackGame& game);
  void lowerLane(PackGame& game, std::size_t lane);
  // A shot's base points, doubled once by a Reef Surge.
  [[nodiscard]] std::int64_t surged(const PackGame& game, std::int64_t points) {
    if (game.seconds() >= reefEnds_) {
      return points;
    }
    reefEnds_ = 0.0;
    return points * 2;
  }
  void addPod(PackGame& game, bool surges = false);  // The loop's own shot.
  void lightExtraBall(PackGame& game) {
    if (extraBalls_ < 2 && !extraBallLit_) {
      extraBallLit_ = true;
      tell(game, "extra_ball:lit");
    }
  }
  [[nodiscard]] bool nextCompletes(const PackGame& game, Shot which) const;
  void paint(PackGame& game);

  std::array<bool, 4> tick_{};
  std::array<bool, 4> ride_{};
  std::array<bool, 5> lower_{};                    // Lower lanes rolled over this ball.
  std::array<int, kSpinners.size()> halfTurns_{};  // Half turns passed, odd ones.
  std::array<int, kShots> made_{};  // This ball, for the pips.
  std::array<double, kModes> modeEnds_{};
  std::array<bool, kModes> played_{};
  std::array<double, 10> flashUntil_{};

  int bonusStep_ = 0;  // Into kBonusSteps, one past.
  std::int64_t bonus_ = 0;
  int voltage_ = 1;
  int prismHits_ = 0;
  double voltageEnds_ = 0.0;

  int combo_ = 0;
  Shot last_ = kShots;
  double comboEnds_ = 0.0;
  int grand_ = 0;  // Shots of the Grand Midway Combo made: abyss, then tidal.

  bool modeReady_ = false;
  int modeCount_ = 0;
  int mystery_ = 0;  // Prizes won: the ladder's next step.
  bool mysteryReady_ = false;
  std::array<bool, 2> booth_{};  // The booth targets hit, towards a prize,
  int boothHits_ = 0;            // and their hits towards a ticket step.
  int raveHits_ = 0;
  bool superRave_ = false;
  int rushShots_ = 0;
  Shot rushLast_ = kShots;
  int frenzyPods_ = 0;
  std::int64_t surgeValue_ = 0;
  std::int64_t surgeStart_ = 0;  // The value this countdown began at,
  int surgeSteps_ = 0;           // and the steps it has run.
  int surgeTaken_ = 0;
  int litStandups_ = 0;
  int depth_ = 0;

  int locks_ = 0;
  bool jawOpen_ = false;
  int mawStarts_ = 0;
  bool mawBall_ = false;  // Maw multiball running.
  std::int64_t mawValue_ = 1'500'000;
  int mawJackpots_ = 0;
  bool superLit_ = false;

  int pods_ = 0;
  std::array<bool, 2> addTargets_{};  // In Ferris multiball, for the add-a-ball.
  bool ferrisBall_ = false;
  bool addedBall_ = false;
  int ferrisStarts_ = 0;

  bool showdown_ = false;
  bool showdownLit_ = false;  // Qualified: the booth starts it.
  bool showdownPlayed_ = false;
  double postUpUntil_ = 0.0;

  bool wizardLit_ = false;
  bool wizard_ = false;
  double wizardEnds_ = 0.0;
  int wizardJackpots_ = 0;
  int wizardSupers_ = 0;
  bool wizardMawLit_ = false;

  bool kickbackLit_ = true;
  double kickFired_ = 0.0;
  double kickbackRelitUntil_ = 0.0;  // Its lamp blinks until then,
  double upperFlipUntil_ = 0.0;      // and the upper flipper's is held.
  bool extraBallLit_ = false;
  int extraBalls_ = 0;

  bool skillLive_ = false;  // From serve until the first thing after launch.
  bool launched_ = false;
  double blastAt_ = -100.0;
  double coasterDouble_ = 0.0;
  double cheerUntil_ = 0.0;
  double octopusUntil_ = 0.0;
  double reefEnds_ = 0.0;      // Reef Surge's 2X on the next shot.
  bool saveEnding_ = false;    // The ball save's last seconds.
  bool wizardPlayed_ = false;
  std::uint64_t wizardFrom_ = 0;  // The score the wizard mode began at.
  bool towerWarned_ = false;      // Its last seconds have been said.
  bool bonusLost_ = false;        // A tilt forfeits the ball's bonus.
  std::string music_;

  std::uint64_t spireMark_ = kSpireFirstMark;  // The next score that raises it.
  int spireHits_ = 0;                          // Since it last came up.
  double spireVoltageEnds_ = 0.0;              // Its +1X.
};

std::string_view AbyssCarnival::status(const PackGame& game, LiveValues& values) const {
  const Presentation& pres = game.spec().presentation;
  const auto put = [&values](std::string_view key, std::int64_t number) {
    values.set({key, number, {}});
  };
  const auto say = [&values](std::string_view key, std::string_view words) {
    values.set({key, 0, words});
  };
  const auto word = [&pres](std::string_view group, std::string_view name) {
    std::array<char, 64> key{};
    std::size_t n = group.copy(key.data(), 32);
    key[n++] = '.';
    n += name.copy(key.data() + n, key.size() - n);
    return pres.statusWord({key.data(), n});
  };
  const double now = game.seconds();
  const auto left = [now](double until) {
    return static_cast<std::int64_t>(std::ceil(std::max(0.0, until - now)));
  };
  put("ball", game.ball());
  put("balls", game.ballsInPlay());
  put("bonus_x", bonusStep_ == 0 ? 1 : kBonusSteps[static_cast<std::size_t>(bonusStep_ - 1)]);
  put("mult", voltage_ + (now < spireVoltageEnds_ ? 1 : 0));
  if (wizard_) {
    if (wizardSupers_ >= 2) {
      return "wizardVictoryActive";  // The laps have no time limit.
    }
    say("wizard_name", pres.statusWord("wizardWide"));
    put("seconds", left(wizardEnds_));
    say("mode_goal", word("goals", "wizard_finale"));
    return "wizardActive";
  }
  if (game.multiball()) {
    const std::string_view which = showdown_    ? "showdown"
                                   : mawBall_   ? "maw"
                                   : ferrisBall_ ? "ferris"
                                                : "";
    say("multiball_name", which.empty() ? std::string_view("MULTIBALL")
                                        : word("multiballsWide", which));
    say("multiball_short", which.empty() ? std::string_view("BALLS")
                                         : word("multiballsStrip", which));
    say("mode_goal", word("goals", showdown_ ? "showdown_multiball"
                                   : mawBall_  ? "maw_multiball"
                                               : "ferris_multiball"));
    return "multiballActive";
  }
  // The hurry-up before any other mode.
  std::size_t mode = running(game, Surge) ? static_cast<std::size_t>(Surge) : kModes;
  for (std::size_t m = 0; mode == kModes && m < kModes; ++m) {
    if (running(game, static_cast<Mode>(m))) {
      mode = m;
    }
  }
  if (mode < kModes) {
    say("mode", kModeNames[mode]);
    say("mode_short", word("modes", kModeMoments[mode]));
    say("mode_goal", word("goals", mode == JellyRave && superRave_
                                       ? std::string_view("jelly_rave_finale")
                                       : std::string_view(kModeMoments[mode])));
    put("seconds", left(modeEnds_[mode]));
    if (mode == Surge) {
      put("hurry_value", surgeValue_);
      return "hurryUpActive";
    }
    return "modeActive";
  }
  if (game.isRaised(kSpire)) {
    put("left", kSpireHits - spireHits_);
    return "risingSpireActive";
  }
  return "idleTableTelemetry";
}

void AbyssCarnival::archive(Archive& a) {
  a(tick_);
  a(ride_);
  a(lower_);
  a(halfTurns_);
  a(made_);
  a(modeEnds_);
  a(played_);
  a(flashUntil_);
  a(bonusStep_);
  a(bonus_);
  a(voltage_);
  a(prismHits_);
  a(voltageEnds_);
  a(combo_);
  a(last_);
  a(comboEnds_);
  a(grand_);
  a(modeReady_);
  a(modeCount_);
  a(mystery_);
  a(mysteryReady_);
  a(booth_);
  a(boothHits_);
  a(raveHits_);
  a(superRave_);
  a(rushShots_);
  a(rushLast_);
  a(frenzyPods_);
  a(surgeValue_);
  a(surgeStart_);
  a(surgeSteps_);
  a(surgeTaken_);
  a(litStandups_);
  a(depth_);
  a(locks_);
  a(jawOpen_);
  a(mawStarts_);
  a(mawBall_);
  a(mawValue_);
  a(mawJackpots_);
  a(superLit_);
  a(pods_);
  a(addTargets_);
  a(ferrisBall_);
  a(addedBall_);
  a(ferrisStarts_);
  a(showdown_);
  a(showdownLit_);
  a(showdownPlayed_);
  a(postUpUntil_);
  a(wizardLit_);
  a(wizard_);
  a(wizardEnds_);
  a(wizardJackpots_);
  a(wizardSupers_);
  a(wizardMawLit_);
  a(kickbackLit_);
  a(kickFired_);
  a(kickbackRelitUntil_);
  a(upperFlipUntil_);
  a(extraBallLit_);
  a(extraBalls_);
  a(skillLive_);
  a(launched_);
  a(blastAt_);
  a(coasterDouble_);
  a(cheerUntil_);
  a(octopusUntil_);
  a(reefEnds_);
  a(saveEnding_);
  a(wizardPlayed_);
  a(wizardFrom_);
  a(bonusLost_);
  a(towerWarned_);
  a(music_);
  a(spireMark_);
  a(spireHits_);
  a(spireVoltageEnds_);
  // Numbers that are used to look things up.
  if (bonusStep_ < 0 || bonusStep_ > static_cast<int>(kBonusSteps.size()) || depth_ < 0 ||
      depth_ >= static_cast<int>(kDive.size()) || combo_ < 0 ||
      combo_ > static_cast<int>(kCombo.size()) || grand_ < 0 || grand_ > 2 || rushShots_ < 0 ||
      modeCount_ < 0 || surgeSteps_ < 0 || mystery_ < 0 || boothHits_ < 0 || last_ > Booth ||
      rushLast_ > kShots ||
      spireMark_ < kSpireFirstMark || spireHits_ < 0 || spireHits_ >= kSpireHits) {
    a.fail();
  }
}

void AbyssCarnival::start(PackGame& game) {
  game.playMusic("main");
  music_ = "main";
  game.spinSprite("ferris_wheel", 6.0F);
}

// Raising one already up starts its time again and keeps its count of hits.
void AbyssCarnival::raiseSpire(PackGame& game) {
  if (!game.isRaised(kSpire)) {
    spireHits_ = 0;
    if (game.spec().findElement(kSpire) >= 0) {
      game.setValue("count", std::int64_t{0});
      game.setValue("left", std::int64_t{kSpireHits});
      tell(game, "tower_rise");
    }
  }
  towerWarned_ = false;
  game.raise(kSpire);
}

bool AbyssCarnival::skipScoreMarks(const PackGame& game) {
  if (game.score() < spireMark_) {
    return false;
  }
  spireMark_ += ((game.score() - spireMark_) / kSpireMarkEvery + 1) * kSpireMarkEvery;
  return true;
}

void AbyssCarnival::passScoreMarks(PackGame& game) {
  if (skipScoreMarks(game)) {
    raiseSpire(game);
  }
}

void AbyssCarnival::spireHit(PackGame& game) {
  // The hit pays at the multiplier there was, then adds to it.
  score(game, 500'000);
  bonus_ += 50'000;
  spireVoltageEnds_ = game.seconds() + 10.0;
  game.flashLamp("lamp_wizard_carnival");
  for (const char* id : kModeLamps) {
    game.flashLamp(id);
  }
  // A score mark passed by the spire's own points does not raise it.
  skipScoreMarks(game);
  ++spireHits_;
  common(game);
  game.setValue("count", std::int64_t{spireHits_});
  game.setValue("left", std::int64_t{kSpireHits - spireHits_});
  if (spireHits_ < kSpireHits) {
    return;
  }
  spireHits_ = 0;
  game.muteEvent();  // The hit's own callout would say none are left.
  jackpot(game, 5'000'000, "KRAKEN BELL SUPER BONUS 5,000,000", "bonus:tower_super",
          own(game, "rising_kraken_spire:super_bonus"));
  skipScoreMarks(game);
  game.lower(kSpire);
}

// The ring round the hatch chases cyan and gold while the spire is rising or
// up, and faster as its time runs out.
void AbyssCarnival::spireLamps(PackGame& game) const {
  // No chase in a multiball, whose lamps hold still.
  const bool up = game.isRaised(kSpire) && !game.multiball() && !wizard_;
  const double left = game.riserSecondsLeft(kSpire);
  const bool urgent = up && left > 0.0 && left <= kSpireWarning;
  const std::uint64_t perPlace = urgent ? 16 : 24;  // Steps: 1.7, then 2.5 passes a second.
  const std::uint64_t tick = game.stepCount() / perPlace;
  for (std::size_t i = 0; i < kSpireLamps; ++i) {
    LampRun run;
    if (up) {
      const std::uint64_t place = (i + 3 - tick % 3) % 3;
      run = {true, urgent, place == 2 ? 0.0F : 1.0F, place == 1 ? kGold : kCyan,
             i % 2 == 0 ? kCyan : kGold};
    }
    game.runLamp(kModeLamps[i], run);
  }
}

void AbyssCarnival::flow(PackGame& game, Shot which) {
  const double now = game.seconds();
  const bool inTime = now < comboEnds_;
  if (grand_ == 2 && inTime && (which == Maw || which == Booth)) {
    jackpot(game, 2'500'000, "GRAND MIDWAY COMBO 2,500,000", "combo:grand", own(game, "grand_midway_combo"));
    combo_ = static_cast<int>(kCombo.size());
  } else if (inTime && last_ != kShots && which != last_) {
    const std::uint64_t before = game.score();
    score(game, kCombo[std::min(static_cast<std::size_t>(combo_), kCombo.size() - 1)]);
    combo_ = std::min(combo_ + 1, static_cast<int>(kCombo.size()));
    tell(game, numbered("combo:", combo_), game.score() - before);
    game.say(numbered("CARNIVAL COMBO ", combo_));
    game.playSound("combo");
  } else {
    combo_ = 0;
  }
  grand_ = which == Abyss ? 1 : which == Tidal && grand_ == 1 && inTime ? 2 : 0;
  last_ = which;
  comboEnds_ = now + 5.0;
}

void AbyssCarnival::modeDone(PackGame& game, Mode mode, std::int64_t points, const char* text) {
  game.setWords("mode", kModeNames[mode]);
  jackpot(game, points, text, std::string("mode_complete:") + kModeMoments[mode],
          own(game, "mode_complete"));
}

void AbyssCarnival::newBall(PackGame& game) {
  made_.fill(0);
  tick_.fill(false);
  lower_.fill(false);
  reefEnds_ = 0.0;
  bonus_ = 0;
  bonusStep_ = 0;
  voltage_ = 1;
  spireVoltageEnds_ = 0.0;
  prismHits_ = 0;
  combo_ = 0;
  skillLive_ = true;
  launched_ = false;
  if (game.ball() == 1) {
    kickbackLit_ = true;
    kickbackRelitUntil_ = 0.0;
  }
  if (!jawOpen_) {
    closeJaw(game);
  }
}

void AbyssCarnival::openJaw(PackGame& game) {
  if (!jawOpen_) {
    game.playSound("toy_anglerfish");
  }
  jawOpen_ = true;
  for (const char* id : kJaw) {
    game.setDown(id, true);
  }
  game.turnSprite("jaw", kJawOpen);
  flash(game, 5, 1.0);
}

void AbyssCarnival::closeJaw(PackGame& game) {
  jawOpen_ = false;
  for (const char* id : kJaw) {
    game.setDown(id, false);
  }
  game.turnSprite("jaw", 0.0F);
}

void AbyssCarnival::addPod(PackGame& game, bool surges) {
  if (running(game, Frenzy)) {
    if (frenzyPods_ < 4) {
      ++frenzyPods_;
      const std::uint64_t before = game.score();
      score(game, surges ? surged(game, 600'000) : 600'000);
      if (frenzyPods_ < 4) {
        tellMode(game, "mode_step", Frenzy, frenzyPods_, 4 - frenzyPods_, game.score() - before);
      } else {
        modeDone(game, Frenzy, 3'500'000, "FOUR PODS! 3,500,000");
        modeEnds_[Frenzy] = 0.0;
      }
    }
    return;
  }
  if (!ferrisBall_ && pods_ < 4) {
    ++pods_;
    game.setValue("count", std::int64_t{pods_});
    game.setValue("left", std::int64_t{4 - pods_});
    if (pods_ == 4) {
      startFerrisMultiball(game);  // Nothing is left to say of the pods.
    } else {
      tell(game, "pod:lit");
    }
  }
}

void AbyssCarnival::ferrisTarget(PackGame& game, std::string_view id) {
  // Both targets, once a Ferris multiball, add a ball.
  if (ferrisBall_ && !addedBall_) {
    addTargets_[id.ends_with('1') ? 0 : 1] = true;
    if (addTargets_[0] && addTargets_[1]) {
      addedBall_ = true;
      const auto balls = static_cast<int>(game.ballCount()) + 1;
      game.setValue("balls", std::int64_t{balls});
      tell(game, "add_ball");
      game.startMultiball(balls);
      game.say("ADD-A-BALL");
    }
  }
  // On a table with no Ferris loop the targets stand in for it.
  const bool loop = game.spec().findElement("loop_ferris") < 0;
  if (loop) {
    flow(game, Ferris);
  }
  shot(game, Ferris, loop);
}

void AbyssCarnival::shot(PackGame& game, Shot which, bool loop, std::uint64_t paid) {
  const double now = game.seconds();
  ++made_[which];
  bonus_ += 25'000;
  // The prism is told here only when its arrow is lit.
  if (which == Abyss || which == Tidal || which == Maw || which == Prism) {
    flow(game, which);
  }

  // The Maw's own arrow is paid by lockBall, which knows about its super.
  if (mawBall_ && which != Maw) {
    mawJackpot(game);
  }
  if (wizard_ && which != Maw) {
    wizardJackpot(game);
    if (wizardSupers_ >= 2 && (which == Abyss || which == Tidal)) {
      jackpot(game, 5'000'000, "VICTORY LAP 5,000,000", "jackpot:victory");
    }
  }
  if (showdown_ && (which == Abyss || which == Tidal)) {
    jackpot(game, 3'000'000, "SHOWTIME JACKPOT", "jackpot:showdown");
  }

  int diveStep = 0;  // Told below, after the shot's own moments.
  std::uint64_t divePaid = 0;
  if (running(game, Dive) && which == kDive[static_cast<std::size_t>(depth_)] &&
      (which != Ferris || loop)) {
    ++depth_;
    game.say(numbered("", depth_ * 1000) + " METRES");
    const std::uint64_t before = game.score();
    // The loop pays nothing else here, so a Reef Surge doubles the step.
    score(game, which == Ferris ? surged(game, kDiveStep) : kDiveStep);
    if (depth_ < 4) {
      diveStep = depth_;
      divePaid = game.score() - before;
    } else {
      modeDone(game, Dive, 5'000'000, "THE DEEPEST DIVE 5,000,000");
      modeEnds_[Dive] = 0.0;
      depth_ = 0;
    }
  }
  if (running(game, CoralRush) && (which == Abyss || which == Tidal) && which != rushLast_) {
    rushLast_ = which;
    const std::int64_t value = kRush[static_cast<std::size_t>(std::min(rushShots_, 3))];
    if (++rushShots_ == 4) {
      modeDone(game, CoralRush, value, "COASTER RUSH COMPLETE");
      modeEnds_[CoralRush] = 0.0;
    } else {
      tellMode(game, "mode_step", CoralRush, rushShots_, 4 - rushShots_,
               worth(game, value));
      jackpot(game, value, "COASTER RUSH", "");
    }
  }
  if ((which == Abyss || which == Tidal) && now - blastAt_ < 5.0) {
    blastAt_ = -100.0;
    jackpot(game, 1'500'000, "SUPER SKILL SHOT 1,500,000", "skill_shot:super", own(game, "skill_shot"));
    openJaw(game);
  }

  // `paid` comes in as what the caller already paid for the shot (the Maw).
  const auto pay = [&](std::int64_t points) {
    const std::uint64_t before = game.score();
    score(game, surged(game, points));
    paid = game.score() - before;
  };
  switch (which) {
    case Orbit:
      pay(25'000);
      break;
    case Abyss:
      pay(100'000);
      flash(game, 4, 0.8);
      if (superRave_) {
        superRave_ = false;
        modeDone(game, JellyRave, 3'000'000, "SUPER RAVE 3,000,000");
      }
      break;
    case Tidal:
      pay(now < coasterDouble_ ? 250'000 : 125'000);
      flash(game, 6, 0.8);
      if (ferrisBall_) {
        jackpot(game, 2'000'000, "SKY WHEEL JACKPOT", "jackpot:ferris");
      }
      break;
    case Ferris:
      flash(game, 3, 0.6);
      // The loop is one of the six pip lanes Reef Surge doubles; the targets
      // beside it are not. It pays only in Frenzy, and a Surge waits for a
      // shot that pays.
      addPod(game, loop);
      break;
    case Prism:
    case Maw:
    case kShots:
    case Booth:
      break;
  }
  if (diveStep != 0) {
    tellMode(game, "mode_step", Dive, diveStep, 4 - diveStep, divePaid);
  }
}

void AbyssCarnival::mawJackpot(PackGame& game) {
  jackpot(game, mawValue_, "MAW JACKPOT", "jackpot:maw");
  mawValue_ += 500'000;
  const bool was = superLit_;
  superLit_ = superLit_ || ++mawJackpots_ >= 3;
  if (superLit_ && !was) {
    tell(game, "super_lit:maw", worth(game, 5'000'000));
  }
  if (superLit_) {
    openJaw(game);
  }
}

void AbyssCarnival::wizardJackpot(PackGame& game) {
  jackpot(game, 2'500'000, "CARNIVAL JACKPOT 2,500,000", "jackpot:wizard");
  if (++wizardJackpots_ % 3 == 0) {
    wizardMawLit_ = true;
    tell(game, "super_lit:wizard", worth(game, 10'000'000));
    openJaw(game);
  }
}

// Every step of the bonus multiplier sounds, however it was won.
void AbyssCarnival::stepBonus(PackGame& game, int steps) {
  bonusStep_ = std::min(bonusStep_ + steps, static_cast<int>(kBonusSteps.size()));
  game.playSound("multiplier_advance");
}

void AbyssCarnival::lightTick(PackGame& game, std::size_t lane) {
  tick_[lane] = true;
  if (std::ranges::all_of(tick_, [](bool b) { return b; })) {
    tick_.fill(false);
    stepBonus(game, 1);
    game.say(numbered("BONUS X", bonusTimes()));
    const std::uint64_t before = game.score();
    score(game, 150'000);
    tell(game, "bank:tick", game.score() - before);
  }
}

// Opens the combo window for the next major shot, without climbing the meter.
void AbyssCarnival::leftOrbit(PackGame& game) {
  const double now = game.seconds();
  shot(game, Orbit);
  if (now >= comboEnds_) {
    combo_ = 0;
  }
  grand_ = 0;
  last_ = Orbit;
  comboEnds_ = now + 5.0;
}

// The three inlanes make a Reef Surge, all five lanes a Trench Sweep.
void AbyssCarnival::lowerLane(PackGame& game, std::size_t lane) {
  lower_[lane] = true;
  const bool all = std::ranges::all_of(lower_, [](bool b) { return b; });
  if (lower_[1] && lower_[2] && lower_[3]) {
    lower_[1] = lower_[2] = lower_[3] = false;
    const std::uint64_t before = game.score();
    score(game, 100'000);
    reefEnds_ = game.seconds() + 8.0;
    game.say("REEF SURGE");
    tell(game, "lanes:reef_surge", game.score() - before);
  }
  if (all) {
    lower_.fill(false);
    const std::uint64_t before = game.score();
    score(game, 250'000);
    stepBonus(game, 1);
    game.say("TRENCH SWEEP");
    tell(game, "lanes:trench_sweep", game.score() - before);
  }
}

void AbyssCarnival::rollover(PackGame& game, std::string_view id) {
  // The skill sensors keep their own, smaller, score.
  score(game, id.starts_with("roll_skill_") ? 2'500 : 5'000);
  bonus_ += 2'500;
  for (std::size_t i = 0; i < kLowerLanes.size(); ++i) {
    if (id == std::string("roll_") + kLowerLanes[i]) {
      lowerLane(game, i);
    }
  }
  for (std::size_t i = 0; i < kTick.size(); ++i) {
    if (id == std::string("roll_tick_") + kTick[i]) {
      // The mid skill shot: into the lane that is flashing.
      if (skillLive_ && launched_ &&
          i == static_cast<std::size_t>(static_cast<int>(game.seconds() * 2.0) % 4)) {
        jackpot(game, 500'000, "SKILL SHOT 500,000", "skill_shot:lane", own(game, "skill_shot"));
        stepBonus(game, 1);
        skillLive_ = false;
      }
      lightTick(game, i);
      return;
    }
  }
  if (id == "roll_skill_soft" && skillLive_ && launched_) {
    game.setValue("seconds", std::int64_t{10});
    jackpot(game, 250'000, "SOFT PLUNGE - COASTER 2X", "skill_shot:soft", own(game, "skill_shot"));
    coasterDouble_ = game.seconds() + 10.0;
    skillLive_ = false;
  } else if (id == "roll_skill_blast" && skillLive_ && launched_) {
    blastAt_ = game.seconds();
    game.say("NOW A RAMP!");
    tellTimed(game, "skill_shot:super_armed", 5.0);
  }
}

void AbyssCarnival::standup(PackGame& game, std::string_view id) {
  const std::uint64_t unpaid = game.score();
  score(game, 15'000);
  const std::uint64_t paid = game.score() - unpaid;
  bonus_ += 5'000;
  if (running(game, Blitz)) {
    ++litStandups_;
    tellMode(game, "mode_step", Blitz, litStandups_, 0, paid);
  }
  for (std::size_t i = 0; i < kRide.size(); ++i) {
    if (id == std::string("target_ride_") + kRide[i]) {
      ride_[i] = true;
      if (std::ranges::all_of(ride_, [](bool b) { return b; })) {
        ride_.fill(false);
        lightKickback(game);
        const std::uint64_t before = game.score();
        score(game, 250'000);
        tell(game, "bank:ride", game.score() - before);
        ticketStep(game);
        raiseSpire(game);
      }
      return;
    }
  }
  if (id.starts_with("target_ferris_")) {
    ferrisTarget(game, id);
  } else if (id.starts_with("target_booth_")) {
    if (++boothHits_ >= 3) {
      boothHits_ = 0;
      ticketStep(game);
    }
    booth_[id.ends_with("left") ? 0 : 1] = true;
    if (booth_[0] && booth_[1]) {
      booth_.fill(false);
      if (!mysteryReady_) {
        tell(game, "mystery:lit");
      }
      mysteryReady_ = true;
      game.say("MYSTERY IS LIT");
    }
  }
}

void AbyssCarnival::ticketStep(PackGame& game) {
  if (!modeReady_) {
    game.setWords("mode", kModeNames[nextMode()]);
    tell(game, "mode_ready");
  }
  modeReady_ = true;
  game.say("TICKET BOOTH IS OPEN");
}

// The prizes come in turn, and round again after the fourth.
void AbyssCarnival::mystery(PackGame& game) {
  mysteryReady_ = false;
  const std::uint64_t before = game.score();
  const auto paid = [&game, before] { return game.score() - before; };
  switch (mystery_++ % 4) {
    case 0:
      jackpot(game, 500'000, "MYSTERY: 500,000 AND KICKBACK", "");
      tell(game, "mystery:1", paid());
      lightKickback(game);
      break;
    case 1:
      stepBonus(game, 2);
      postUpUntil_ = std::max(postUpUntil_, game.seconds() + 15.0);
      game.say("MYSTERY: BONUS UP AND SAVE POST");
      tell(game, "mystery:2");
      break;
    case 2: {
      jackpot(game, 1'500'000, "MYSTERY: 1,500,000 AND A LOCK", "");
      const bool lock = !game.multiball() && !wizard_;
      locks_ += lock ? 1 : 0;
      tell(game, "mystery:3", paid());
      if (lock && locks_ == 3) {
        startMawMultiball(game);
      } else if (lock) {
        tell(game, numbered("lock:", locks_));
      }
      break;
    }
    default:
      if (extraBalls_ < 2) {
        game.say("MYSTERY: EXTRA BALL LIT");
        tell(game, "mystery:4");
        lightExtraBall(game);
      } else {
        jackpot(game, 2'500'000, "MYSTERY: 2,500,000", "");
        tell(game, "mystery:4_points", paid());
      }
      break;
  }
}

std::size_t AbyssCarnival::nextMode() const {
  for (std::size_t m = 0; m < kModes; ++m) {
    if (!played_[m]) {
      return m;
    }
  }
  return static_cast<std::size_t>(modeCount_) % kModes;
}

void AbyssCarnival::startMode(PackGame& game) {
  const std::size_t m = nextMode();
  played_[m] = true;
  modeEnds_[m] = game.seconds() + kModeSeconds[m];
  modeReady_ = false;
  postUpUntil_ = std::max(postUpUntil_, game.seconds() + 10.0);
  if (++modeCount_ == 4) {
    lightExtraBall(game);
  }
  raveHits_ = 0;
  rushShots_ = 0;
  rushLast_ = kShots;
  frenzyPods_ = 0;
  surgeStart_ = kSurgeStart;
  surgeValue_ = kSurgeStart;
  surgeSteps_ = 0;
  surgeTaken_ = 0;
  litStandups_ = 0;
  depth_ = 0;
  game.say(kModeNames[m]);
  tellMode(game, "mode_start", m, 0, 0);
  game.playSound("jackpot");
  flashAll(game, 1.0);
}

void AbyssCarnival::booth(PackGame& game) {
  score(game, surged(game, 50'000));
  flash(game, 7, 0.8);
  flow(game, Booth);
  if (showdown_) {
    jackpot(game, 3'000'000, "SHOWTIME JACKPOT", "jackpot:showdown");
    return;
  }
  if (extraBallLit_) {
    extraBallLit_ = false;
    ++extraBalls_;
    game.awardExtraBall();
    game.say("EXTRA BALL");
    return;
  }
  if (wizardLit_ && !game.multiball()) {
    startWizard(game);
    return;
  }
  if (showdownLit_ && !showdownPlayed_ && !game.multiball()) {
    startShowdown(game);
    return;
  }
  if (mysteryReady_) {
    mystery(game);
  }
  if (modeReady_) {
    startMode(game);
  }
}

void AbyssCarnival::startMawMultiball(PackGame& game) {
  locks_ = 0;
  mawBall_ = true;
  mawValue_ = 1'500'000;
  mawJackpots_ = 0;
  superLit_ = false;
  openJaw(game);
  if (++mawStarts_ == 2) {
    lightExtraBall(game);
  }
  game.startMultiball(3, "maw", worth(game, 500'000));
  game.saveBall(15.0);
  saveEnding_ = false;
  jackpot(game, 500'000, "THE MAW MULTIBALL", "");
  raiseSpire(game);
}

void AbyssCarnival::startFerrisMultiball(PackGame& game) {
  pods_ = 0;
  ferrisBall_ = true;
  addedBall_ = false;
  addTargets_.fill(false);
  ++ferrisStarts_;
  game.startMultiball(2, "ferris", worth(game, 500'000));
  game.saveBall(12.0);
  saveEnding_ = false;
  jackpot(game, 500'000, "FERRIS WHEEL MULTIBALL", "");
  raiseSpire(game);
}

void AbyssCarnival::startShowdown(PackGame& game) {
  showdownPlayed_ = true;
  postUpUntil_ = game.seconds() + 20.0;
  game.startMultiball(3, "showdown", 1'000'000);
  game.saveBall(15.0);
  saveEnding_ = false;
  jackpot(game, 1'000'000, "RINGMASTER SHOWDOWN", "", "jackpot", true);
  showdown_ = true;  // It doubles what follows its own start.
  raiseSpire(game);
}

void AbyssCarnival::startWizard(PackGame& game) {
  wizard_ = true;
  wizardLit_ = false;
  wizardEnds_ = game.seconds() + 60.0;
  wizardJackpots_ = 0;
  wizardSupers_ = 0;
  wizardMawLit_ = false;
  wizardFrom_ = game.score();
  wizardPlayed_ = true;
  openJaw(game);
  game.startMultiball(3, "wizard");
  game.saveBall(20.0);
  saveEnding_ = false;
  tellTimed(game, "mode_start:wizard", wizardEnds_ - game.seconds(), worth(game, 1'000'000));
  jackpot(game, 1'000'000, "GRAND ABYSSAL CARNIVAL FINALE", "");
  raiseSpire(game);
}

void AbyssCarnival::endWizard(PackGame& game) {
  if (!wizard_) {
    return;
  }
  wizard_ = false;
  game.setValue("total", static_cast<std::int64_t>(game.score() - wizardFrom_));
  tell(game, "wizard:end");
}

void AbyssCarnival::lockBall(PackGame& game) {
  const std::uint64_t unpaid = game.score();
  score(game, surged(game, 250'000));
  bonus_ += 50'000;
  shot(game, Maw, true, game.score() - unpaid);
  // Through Maw Multiball and the Finale the mouth stays open.
  if (wizard_ && wizardMawLit_) {
    wizardMawLit_ = false;
    ++wizardSupers_;
    jackpot(game, 10'000'000, "GRAND CARNIVAL SUPER 10,000,000", "jackpot:wizard_super");
    if (wizardSupers_ == 2) {
      tell(game, "wizard:victory", worth(game, 5'000'000));  // What each lap now pays.
    }
    return;
  }
  if (mawBall_) {
    if (superLit_) {
      superLit_ = false;
      mawJackpots_ = 0;
      jackpot(game, 5'000'000, "MAW SUPER JACKPOT", "jackpot:super");
    } else {
      mawJackpot(game);
    }
    return;
  }
  if (wizard_) {
    wizardJackpot(game);
    return;
  }
  if (!game.multiball()) {
    if (++locks_ == 3) {
      startMawMultiball(game);
      return;
    }
    game.say(numbered("BALL LOCKED ", locks_));
    tell(game, numbered("lock:", locks_));
    flashAll(game, 0.6);
  }
  closeJaw(game);
}

void AbyssCarnival::event(PackGame& game, std::string_view name) {
  listen(game, name);
  // For the moment the event itself becomes.
  common(game);
}

void AbyssCarnival::listen(PackGame& game, std::string_view name) {
  const std::size_t colon = name.find(':');
  const std::string_view verb = name.substr(0, colon);
  const std::string_view id = colon == std::string_view::npos ? "" : name.substr(colon + 1);

  if (name == "start") {
    start(game);
  } else if (name == "ball") {
    newBall(game);
  } else if (name == "launch") {
    launched_ = true;
  } else if (verb == "flip") {
    // Lane change: the lit T-I-C-K lanes move with the flippers.
    if (id == "left") {
      std::ranges::rotate(tick_, tick_.begin() + 1);
      std::ranges::rotate(lower_, lower_.begin() + 1);
    } else {
      std::ranges::rotate(tick_, tick_.end() - 1);
      std::ranges::rotate(lower_, lower_.end() - 1);
    }
  } else if (verb == "rail" && id.starts_with("ramp_")) {  // Not the wire home.
    skillLive_ = skillLive_ && name == "rail:ramp_tidal_coaster";
    shot(game, id == "ramp_tidal_coaster" ? Tidal : Abyss);
  } else if (name == "enter:loop_left_orbit") {
    leftOrbit(game);
  } else if (name == "enter:loop_ferris") {
    flow(game, Ferris);
    shot(game, Ferris);
  } else if (name == "enter:spinner_ferris_orbit") {
    // Lights a pod towards multiball; Frenzy wants the loop or a target.
    if (!running(game, Frenzy)) {
      addPod(game);
    }
  } else if (verb == "spin") {
    // A whole turn: its second half, the first having been paid by spinHalves.
    score(game, running(game, Blitz) ? 75'000 + 15'000 * litStandups_ : 5'000);
  } else if (name == "enter:hole_geyser_vuk") {
    // It feeds the upper flipper once its hold is over.
    const int element = game.spec().findElement("hole_geyser_vuk");
    const float hold =
        element < 0 ? 0.0F
                    : game.spec().elements[static_cast<std::size_t>(element)].holdSeconds;
    upperFlipUntil_ = game.seconds() + static_cast<double>(hold) + kUpperFlipSeconds;
  } else if (name == "enter:hole_maw_lock") {
    skillLive_ = false;
    lockBall(game);
  } else if (name == "enter:hole_ticket_booth") {
    skillLive_ = false;
    booth(game);
  } else if (name == "enter:kickback_left") {
    if (kickbackLit_) {
      kickbackLit_ = false;
      kickFired_ = game.seconds() + 0.35;
      game.kickBalls(kKickback, 30.0F, {0.0F, -1350.0F});
      game.playSound("kickback");
      game.say("KICKBACK");
    } else {
      game.muteEvent();  // It saved no ball.
    }
  } else if (verb == "enter" && id.starts_with("roll_")) {
    rollover(game, id);
  } else if (verb == "hit" && id.starts_with("bumper_")) {
    if (running(game, JellyRave)) {
      const std::uint64_t before = game.score();
      score(game, 125'000);
      const std::uint64_t paid = game.score() - before;
      if (++raveHits_ == 18) {
        superRave_ = true;
        game.say("SUPER RAVE AT THE ABYSS RAMP");
        tellMode(game, "mode_lit", JellyRave, raveHits_, 0, worth(game, 3'000'000));
      } else if (raveHits_ < 18) {
        tellMode(game, "mode_step", JellyRave, raveHits_, 18 - raveHits_, paid);
      }
    } else {
      score(game, 25'000);
    }
    bonus_ += 1'500;
    game.playSprite("spark_" + std::string(id));
    flash(game, 2, 0.12);
  } else if (verb == "hit" && id.starts_with("sling_")) {
    score(game, 5'000);
    flash(game, id == "sling_left" ? 8 : 9, 0.12);
  } else if (verb == "hit" && id.starts_with("drop_jaw_")) {
    score(game, 30'000);
    bonus_ += 10'000;
    if (std::ranges::all_of(kJaw, [&game](const char* drop) { return game.isDown(drop); })) {
      const std::uint64_t before = game.score();
      score(game, 200'000);
      game.say("THE MAW IS OPEN");
      tell(game, "bank:jaw", game.score() - before);
      openJaw(game);
    }
  } else if (verb == "hit" && id.starts_with("target_")) {
    standup(game, id);
  } else if (name == "hit:rising_kraken_spire") {
    spireHit(game);
  } else if (name == "hit:captive_prism") {
    const std::uint64_t before = game.score();
    score(game, surged(game, 50'000));
    const std::uint64_t base = game.score() - before;
    // With its arrow lit it is a jackpot and combo shot like the others.
    if (mawBall_ || wizard_ || running(game, Surge)) {
      shot(game, Prism, false);
    } else {
      ++made_[Prism];
    }
    if (running(game, Surge) && surgeTaken_ < 3) {
      if (++surgeTaken_ == 3) {
        modeDone(game, Surge, surgeValue_, "PRISM SURGE COMPLETE");
      modeEnds_[Surge] = 0.0;
      } else {
        tellMode(game, "mode_step", Surge, surgeTaken_, 3 - surgeTaken_,
                 worth(game, surgeValue_));
        jackpot(game, surgeValue_, "PRISM SURGE", "");
        modeEnds_[Surge] = game.seconds() + kModeSeconds[Surge];
      }
      surgeStart_ += kSurgeStep;
      surgeValue_ = surgeStart_;
      surgeSteps_ = 0;
    }
    if (voltage_ == 5) {
      // At the top each bash buys time, up to the full twenty seconds.
      voltageEnds_ = std::min(voltageEnds_ + 8.0, game.seconds() + 20.0);
      tell(game, "voltage:hit", base);
    } else if (++prismHits_ % 2 == 0) {
      voltage_ = voltage_ == 1 ? 2 : voltage_ == 2 ? 3 : 5;
      voltageEnds_ = game.seconds() + 20.0;
      game.say(numbered("BIO-SURGE ", voltage_) + "X");
      tellTimed(game, numbered("voltage:", voltage_), 20.0);
    } else {
      tell(game, "voltage:hit", base);
    }
  } else if (name == "multiballEnd") {
    mawBall_ = false;
    ferrisBall_ = false;
    showdown_ = false;
    endWizard(game);
    wizardMawLit_ = false;
    superLit_ = false;
    closeJaw(game);
  } else if (name == "drain") {
    const int times = bonusStep_ == 0 ? 1 : kBonusSteps[static_cast<std::size_t>(bonusStep_ - 1)];
    const std::uint64_t before = game.score();
    game.addScore(static_cast<std::uint64_t>(bonus_ * times));
    game.setValue("base", bonus_);
    game.setValue("total", bonus_ * times);
    std::string total = std::to_string(bonus_ * times);
    for (auto at = static_cast<std::ptrdiff_t>(total.size()) - 3; at > 0; at -= 3) {
      total.insert(static_cast<std::size_t>(at), 1, ',');
    }
    // A forfeited bonus is not spoken of ("suppressBonusZeroText").
    if (!bonusLost_) {
      tell(game, "bonus", game.score() - before);
      game.say("BONUS " + total);
    }
    bonusLost_ = false;
    modeEnds_.fill(0.0);
    superRave_ = false;
    // A multiball lost all at once: single-ball play resumes with the mouth shut.
    if (mawBall_ || wizard_) {
      closeJaw(game);
    }
    endWizard(game);
    showdown_ = false;
    mawBall_ = false;
    ferrisBall_ = false;
    wizardMawLit_ = false;
    superLit_ = false;
  } else if (name == "tilt") {
    postUpUntil_ = 0.0;
    bonus_ = 0;
    bonusLost_ = true;
    modeEnds_.fill(0.0);
  }
}

void AbyssCarnival::step(PackGame& game) {
  const double now = game.seconds();
  passScoreMarks(game);
  timers(game);
  if (voltage_ > 1 && now >= voltageEnds_) {
    voltage_ = 1;
    tell(game, "voltage:end");
  }
  if (running(game, Surge)) {
    // Counted from where it began, so that no fraction is lost.
    const auto run = static_cast<std::int64_t>(++surgeSteps_);
    const auto perSecond = std::llround(1.0 / PackGame::kStepSeconds);
    surgeValue_ = std::max(kSurgeFloor, surgeStart_ - run * kSurgeDrop / perSecond);
  }
  spinHalves(game);
  bool warned = false;
  for (const Moment& moment : game.moments()) {
    warned = warned || moment.name.starts_with("tilt:warn_");
    saveEnding_ = saveEnding_ || moment.name == "ball_save:ending";
  }
  if (warned) {
    game.say("DANGER!");
  }
  saveEnding_ = saveEnding_ && game.ballSaveLit();
  // Victory Laps are untimed: multiballEnd ends them.
  if (wizard_ && wizardSupers_ < 2 && now >= wizardEnds_) {
    endWizard(game);
  }
  // Kept once earned: lighting the Finale starts the multiballs' count again.
  if (!showdownLit_ && modeCount_ >= 3 && mawStarts_ + ferrisStarts_ >= 1 && !game.multiball()) {
    showdownLit_ = true;
    tell(game, "multiball:showdown_lit");
  }
  if (std::ranges::all_of(played_, [](bool b) { return b; }) && mawStarts_ > 0 &&
      ferrisStarts_ > 0 && !wizard_) {
    wizardLit_ = true;
    tell(game, "wizard:lit");
    played_.fill(false);
    mawStarts_ = 0;
    ferrisStarts_ = 0;
  }

  const bool post = now < postUpUntil_ || game.ballSaveLit();
  if (post && game.isDown("post_reef_save")) {
    // Said with the longer of its own time and the ball save's, or not at all.
    const double left = std::max(postUpUntil_ - now, game.ballSaveSecondsLeft());
    if (left > 0.0) {
      tellTimed(game, "post:up", left);
    }
    game.playSound("post_reef_save");
  } else if (!post && !game.isDown("post_reef_save") &&
             game.spec().findElement("post_reef_save") >= 0) {
    tell(game, "post:down");
  }
  game.setDown("post_reef_save", !post);
  game.showFrame("kickback_left", now < kickFired_ ? 5 : -1);
  game.showFrame("octopus", showdown_ || wizard_ || now < octopusUntil_ ? 1 : -1);
  const bool fast = ferrisBall_ || running(game, Frenzy);
  game.spinSprite("ferris_wheel", fast ? 26.0F : 6.0F);
  if (fast && game.isDown("diverter_ferris")) {
    tell(game, "diverter:open");
    game.playSound("diverter_ferris");
  }
  game.setDown("diverter_ferris", !fast);
  game.turnSprite("diverter_ferris", fast ? 34.0F : 0.0F);

  const char* music = wizard_ ? "wizard" : game.multiball() ? "multiball" : "main";
  if (music_ != music) {
    music_ = music;
    game.playMusic(music_);
  }
  paint(game);
}

// A spinner pays for each half turn: the first half here, the whole turn when
// the engine reports it. Ticket Blitz pays by the whole turn only.
void AbyssCarnival::spinHalves(PackGame& game) {
  constexpr float kTurn = 6.2831853F;
  for (std::size_t i = 0; i < kSpinners.size(); ++i) {
    const int element = game.spec().findElement(kSpinners[i]);
    if (element < 0) {
      continue;
    }
    const float angle = game.spinnerAngle(static_cast<std::size_t>(element));
    const int passed = static_cast<int>((angle + kTurn / 2.0F) / kTurn);
    for (; halfTurns_[i] < passed; ++halfTurns_[i]) {
      if (!running(game, Blitz) && !game.tilted()) {
        score(game, 5'000);
      }
    }
  }
}

// The last seconds of things that run out. Counted in whole steps, so that
// each is said once.
void AbyssCarnival::timers(PackGame& game) {
  const double now = game.seconds();
  for (std::size_t m = 0; m < kModes; ++m) {
    if (modeEnds_[m] <= 0.0) {
      continue;
    }
    const long left = std::lround((modeEnds_[m] - now) / PackGame::kStepSeconds);
    if (left == std::lround(5.0 / PackGame::kStepSeconds)) {
      game.setWords("mode", kModeNames[m]);
      tellTimed(game, "mode_ending", 5.0);
    } else if (left == 0 && (m != JellyRave || raveHits_ < 18 || superRave_)) {
      game.setWords("mode", kModeNames[m]);
      tell(game, std::string("mode_timeout:") + kModeMoments[m]);
    }
  }
  const double tower = game.riserSecondsLeft(kSpire);
  if (!towerWarned_ && tower > 0.0 && tower <= 6.0) {
    towerWarned_ = true;
    tellTimed(game, "tower_ending", tower);
  }
}

// Whether one more hit on the lane completes something (rules.shotPipRules).
// The booth has no pips on the table.
bool AbyssCarnival::nextCompletes(const PackGame& game, Shot which) const {
  const bool coaster = running(game, CoralRush) && rushShots_ == 3 && which != rushLast_;
  switch (which) {
    case Maw:
      return (locks_ == 2 && !game.multiball() && !wizard_) || (mawBall_ && superLit_) ||
             (wizard_ && wizardMawLit_);
    case Ferris:
      return (pods_ == 3 && !ferrisBall_ && !running(game, Frenzy)) ||
             (running(game, Frenzy) && frenzyPods_ == 3) ||
             (running(game, Dive) && kDive[static_cast<std::size_t>(depth_)] == Ferris);
    case Abyss:
      return superRave_ || coaster;
    case Tidal:
      return coaster || (grand_ == 1 && game.seconds() < comboEnds_);
    case Prism:
      return running(game, Surge) && surgeTaken_ == 2;
    case Orbit:
    case kShots:
    case Booth:
      break;
  }
  return false;
}

void AbyssCarnival::paint(PackGame& game) {
  const double now = game.seconds();
  // The style is for the lamp while it blinks; a solid one keeps its own.
  // In a multiball only the jackpots blaze: the other dots glow, steady.
  const bool multi = game.multiball() || wizard_;
  const auto lamp = [this, &game, multi](std::string_view id, bool on, bool blink = false,
                                   const LampStyle& blinking = {}, bool jackpotShot = false) {
    const bool arrow = id.ends_with("_arrow");
    const bool dim =
        multi && !id.starts_with("lamp_roll_skill_") && !(arrow && jackpotShot) &&
        (std::ranges::any_of(kAmbient, [id](std::string_view p) { return id.starts_with(p); }) ||
         // A multiball's own locks or pods stay bright.
         (id.starts_with("lamp_lock_") && !mawBall_) ||
         (id.starts_with("lamp_ferris_pod_") && !ferrisBall_));
    game.setLamp(id, on ? (blink && !dim ? 2 : 1) : 0);
    LampStyle look = on && blink && !dim ? blinking : LampStyle{};
    look.level = dim ? kUnfocused : 1.0F;
    game.styleLamp(id, look);
  };
  const bool waiting = game.ballAwaitingLaunch();

  std::array<bool, kShots> hot{};
  if (mawBall_ || wizard_) {
    hot.fill(true);
    hot[Maw] = superLit_ || wizardMawLit_ || mawBall_ || wizard_;
  }
  if (running(game, Dive)) {
    hot[kDive[static_cast<std::size_t>(depth_)]] = true;
  }
  if (running(game, CoralRush)) {
    hot[Abyss] = hot[Abyss] || rushLast_ != Abyss;
    hot[Tidal] = hot[Tidal] || rushLast_ != Tidal;
  }
  if (running(game, Frenzy)) {
    hot[Orbit] = hot[Ferris] = true;
  }
  hot[Prism] = hot[Prism] || running(game, Surge);
  hot[Abyss] = hot[Abyss] || superRave_ || showdown_;
  // A combo, mode or jackpot on the ramp holds the upper flipper's lamp.
  const bool abyssLit = hot[Abyss] || (now < comboEnds_ && last_ != Abyss);
  hot[Abyss] = hot[Abyss] || now - blastAt_ < 5.0;
  hot[Tidal] = hot[Tidal] || showdown_ || ferrisBall_ || now - blastAt_ < 5.0 ||
               now < coasterDouble_;
  hot[Maw] = hot[Maw] || jawOpen_;

  for (std::size_t s = 0; s < kShots; ++s) {
    const std::size_t i = s;
    const std::string stem = std::string("lamp_shot_") + kShotNames[i];
    const bool combo = now < comboEnds_ && s != Prism && s != Orbit && s != last_;
    // A multiball or wizard jackpot blinks fast, an Attraction Mode's own
    // shot slowly, and the other hot shots as they did. Gold in the Finale
    // and cyan in the Abyssal Dive; the design names no other.
    const bool jackpotShot = mawBall_ || wizard_ ||
                             (showdown_ && (s == Abyss || s == Tidal)) ||
                             (ferrisBall_ && s == Tidal);
    const bool dive = running(game, Dive) && s == kDive[static_cast<std::size_t>(depth_)];
    const bool objective =
        dive || (running(game, CoralRush) && (s == Abyss || s == Tidal) && s != rushLast_) ||
        (running(game, Frenzy) && (s == Orbit || s == Ferris)) ||
        (running(game, Surge) && s == Prism) || (superRave_ && s == Abyss);
    // Multiball and wizard arrows keep their own painted colour.
    const std::string_view colour = !wizard_ && dive && !jackpotShot ? "cyan" : "";
    lamp(stem + "_arrow", hot[i] || combo, hot[i],
         style(game, !jackpotShot && objective ? kSlowHz : kFastHz, colour), jackpotShot);
    // All double every lane but the soft plunge, which doubles the coaster.
    const bool doubled = now < reefEnds_ || showdown_ || voltage_ > 1 ||
                         now < spireVoltageEnds_ || (s == Tidal && now < coasterDouble_);
    const bool completes = nextCompletes(game, static_cast<Shot>(s));
    lamp(stem + "_pip_1", made_[i] >= 1 || doubled);
    lamp(stem + "_pip_2", made_[i] >= 2 || completes, completes, style(game, kSlowHz));
    lamp(stem + "_pip_3", made_[i] >= 3);
  }
  for (std::size_t i = 0; i < 4; ++i) {
    const bool flashing = skillLive_ && static_cast<std::size_t>(static_cast<int>(now * 2.0) % 4) == i;
    lamp(std::string("lamp_roll_tick_") + kTick[i], tick_[i] || flashing, flashing,
         style(game, kFastHz, "cyan"));
    const bool blitz = running(game, Blitz);
    lamp(std::string("lamp_target_ride_") + kRide[i], blitz || ride_[i], blitz,
         style(game, kSlowHz, "magenta"));
  }
  for (std::size_t i = 0; i < kLowerLanes.size(); ++i) {
    lamp(std::string("lamp_roll_") + kLowerLanes[i], lower_[i]);
  }
  const LampStyle guide = style(game, kPulseHz, "gold", true);
  lamp("lamp_roll_skill_soft", skillLive_, true, guide);
  lamp("lamp_roll_skill_mid", skillLive_, true, guide);
  lamp("lamp_roll_skill_blast", skillLive_, true, guide);
  for (int i = 1; i <= 3; ++i) {
    // The next lock blinks while the mouth is open for it.
    const bool next = jawOpen_ && !game.multiball() && !wizard_ && i == locks_ + 1;
    lamp(numbered("lamp_lock_", i), mawBall_ || locks_ >= i || next, next,
         style(game, kSlowHz, "magenta"));
  }
  for (std::size_t i = 0; i < kJaw.size(); ++i) {
    static constexpr std::array<const char*, 3> kJawLamps{
        "lamp_drop_jaw_j", "lamp_drop_jaw_a", "lamp_drop_jaw_w"};
    // Solid while its target stands; all three blink once the mouth is open.
    lamp(kJawLamps[i], jawOpen_ || !game.isDown(kJaw[i]), jawOpen_,
         style(game, kFastHz, "lime"));
  }
  for (std::size_t i = 0; i < kModes; ++i) {
    const bool on = modeEnds_[i] > now;
    const bool ready = modeReady_ && i == nextMode();
    lamp(kModeLamps[i], on || ready || played_[i], on || ready,
         style(game, on ? kFastHz : kSlowHz));
  }
  lamp("lamp_wizard_carnival", wizardLit_ || wizard_ || wizardPlayed_, wizardLit_,
       style(game, kFastHz, "gold"));
  for (std::size_t i = 0; i < kBonusSteps.size(); ++i) {
    lamp(numbered("lamp_mult_", kBonusSteps[i]) + "x", static_cast<int>(i) < bonusStep_);
  }
  for (int i = 1; i <= 4; ++i) {
    lamp(numbered("lamp_plunger_pip_", i),
         waiting && (static_cast<int>(now * 8.0) % 4) == 4 - i);
  }
  lamp("lamp_kickback_ready", kickbackLit_, now < kickbackRelitUntil_,
       style(game, kSlowHz, "lime"));
  lamp("lamp_shoot_again", game.ballSaveLit() || game.extraBalls() > 0, saveEnding_,
       style(game, kFastHz, "magenta"));
  lamp("lamp_extra_ball", extraBallLit_, true, style(game, kFastHz, "gold"));
  lamp("lamp_super_jackpot", superLit_ || wizardMawLit_, true,
       style(game, kFastHz, "gold"));
  lamp("lamp_upper_flip_lit", abyssLit || now < upperFlipUntil_);
  lamp("lamp_hurry_up_left", running(game, Surge), true, style(game, kFastHz, "lime"));
  // The booth's lamp, in the order the booth gives things: the Finale, the
  // Showdown (ready or running) or an extra ball, then a prize, then a mode.
  const bool showdown = showdown_ || (showdownLit_ && !showdownPlayed_);
  const bool big = wizardLit_ || showdown || extraBallLit_ || (grand_ == 2 && now < comboEnds_);
  lamp("lamp_mystery_lit", big || mysteryReady_ || modeReady_, true,
       big             ? style(game, kFastHz, "gold")
       : mysteryReady_ ? style(game, multi ? kFastHz : kPulseHz, "magenta", true)
                       : style(game, multi ? kFastHz : kSlowHz, "uv"));
  const int volts = voltage_ >= 5 ? 3 : voltage_ - 1;
  const int pods = ferrisBall_ ? 4 : running(game, Frenzy) ? frenzyPods_ : pods_;
  for (int i = 1; i <= 3; ++i) {
    const bool armed = grand_ == 2 && now < comboEnds_;
    lamp(numbered("lamp_combo_", i), armed || (now < comboEnds_ && combo_ >= i), armed,
         style(game, kFastHz, "cyan"));
    lamp(numbered("lamp_voltage_", i), volts >= i, voltageEnds_ - now <= 4.0,
         style(game, kFastHz, "lime"));
  }
  for (int i = 1; i <= 4; ++i) {
    lamp(numbered("lamp_ferris_pod_", i), pods >= i, ferrisBall_ || running(game, Frenzy),
         style(game, kFastHz, "gold"));
  }
  spireLamps(game);
  lamp("lamp_geyser_ready", jawOpen_);

  // The deck's lights as the design's previews show them: under half up in
  // play, all up for the shows, and down for the Abyssal Dive.
  const bool show = game.multiball() || wizard_ || showdown_ || now < cheerUntil_;
  game.setDeckLight(show ? 1.0F : running(game, Dive) ? 0.225F : 0.45F);
  // A table file with its own light for each state (presentation.giBaseline)
  // is used instead; this says which state.
  bool mode = showdown_;
  for (std::size_t i = 0; i < kModes; ++i) {
    mode = mode || modeEnds_[i] > now;
  }
  game.setStage(wizard_ ? Stage::Wizard : mode ? Stage::Mode : Stage::Play);

  static constexpr std::array<const char*, 10> kFlashers{
      "flasher_top_left",    "flasher_top_right",    "flasher_reef_center",
      "flasher_ferris_crown", "flasher_abyss_ramp",  "flasher_maw_crown",
      "flasher_coaster_entry", "flasher_ticket_booth", "flasher_sling_left",
      "flasher_sling_right"};
  for (std::size_t i = 0; i < kFlashers.size(); ++i) {
    lamp(kFlashers[i], now < flashUntil_[i]);
  }
}

}  // namespace

std::unique_ptr<TableScript> makeAbyssCarnival() { return std::make_unique<AbyssCarnival>(); }

}  // namespace pinball::pack
