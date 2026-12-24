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
    "JELLYFISH RAVE", "CORAL COASTER RUSH", "FERRIS FRENZY",
    "PRISM SURGE",    "TICKET BLITZ",       "ABYSSAL DIVE"};
// The detail of mode_start:<name> and mode_complete:<name>, in Mode's order.
constexpr std::array<const char*, kModes> kModeMoments{
    "jelly_rave", "coral_rush", "ferris_frenzy", "prism_surge", "ticket_blitz", "abyss_dive"};
constexpr std::array<double, kModes> kModeSeconds{35.0, 35.0, 40.0, 30.0, 35.0, 40.0};

constexpr std::array<const char*, 4> kTick{"t", "i", "c", "k"};
constexpr std::array<const char*, 4> kRide{"r", "i", "d", "e"};
constexpr std::array<const char*, 3> kJaw{"drop_jaw_j", "drop_jaw_a", "drop_jaw_w"};
constexpr std::array<int, 5> kBonusSteps{2, 3, 5, 8, 10};
constexpr std::array<std::int64_t, 3> kCombo{200'000, 500'000, 1'000'000};
constexpr std::array<std::int64_t, 4> kRush{750'000, 1'500'000, 2'500'000, 4'000'000};
constexpr std::array<Shot, 4> kDive{Abyss, Maw, Tidal, Ferris};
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

std::string numbered(std::string_view stem, int n) {
  return std::string(stem) + std::to_string(n);
}

class AbyssCarnival final : public TableScript {
 public:
  void event(PackGame& game, std::string_view name) override;
  void step(PackGame& game) override;
  void archive(Archive& a) override;

 private:
  [[nodiscard]] bool running(const PackGame& game, Mode m) const {
    return modeEnds_[m] > game.seconds();
  }
  void score(PackGame& game, std::int64_t points) const {
    const int twice = showdown_ ? 2 : 1;
    const int voltage = voltage_ + (game.seconds() < spireVoltageEnds_ ? 1 : 0);
    game.addScore(static_cast<std::uint64_t>(points * voltage * twice));
  }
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
      tell(game, "kickback:lit");
    }
  }
  [[nodiscard]] std::size_t nextMode() const;
  void endWizard(PackGame& game);
  void timers(PackGame& game);
  void listen(PackGame& game, std::string_view name);
  // `moment` names it for the light shows; empty names nothing.
  void jackpot(PackGame& game, std::int64_t points, const char* text, std::string_view moment,
               std::string_view sound = "jackpot") {
    const std::uint64_t before = game.score();
    score(game, points);
    if (!moment.empty()) {
      tell(game, moment, game.score() - before);
    }
    game.say(text);
    game.playSound(sound);
    game.playSprite("jackpot_ring");
    cheerUntil_ = game.seconds() + 1.5;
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
  void shot(PackGame& game, Shot which, bool loop = true);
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
  void addPod(PackGame& game);
  void lightExtraBall(PackGame& game) {
    if (extraBalls_ < 2 && !extraBallLit_) {
      extraBallLit_ = true;
      tell(game, "extra_ball:lit");
    }
  }
  void paint(PackGame& game);

  std::array<bool, 4> tick_{};
  std::array<bool, 4> ride_{};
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
  bool extraBallLit_ = false;
  int extraBalls_ = 0;

  bool skillLive_ = false;  // From serve until the first thing after launch.
  bool launched_ = false;
  double blastAt_ = -100.0;
  double coasterDouble_ = 0.0;
  double cheerUntil_ = 0.0;
  std::uint64_t wizardFrom_ = 0;  // The score the wizard mode began at.
  bool towerWarned_ = false;      // Its last seconds have been said.
  std::string music_;

  std::uint64_t spireMark_ = kSpireFirstMark;  // The next score that raises it.
  int spireHits_ = 0;                          // Since it last came up.
  double spireVoltageEnds_ = 0.0;              // Its +1X.
};

void AbyssCarnival::archive(Archive& a) {
  a(tick_);
  a(ride_);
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
  a(extraBallLit_);
  a(extraBalls_);
  a(skillLive_);
  a(launched_);
  a(blastAt_);
  a(coasterDouble_);
  a(cheerUntil_);
  a(wizardFrom_);
  a(music_);
  a(spireMark_);
  a(spireHits_);
  a(spireVoltageEnds_);
  // Numbers that are used to look things up.
  if (bonusStep_ < 0 || bonusStep_ > static_cast<int>(kBonusSteps.size()) || depth_ < 0 ||
      depth_ >= static_cast<int>(kDive.size()) || combo_ < 0 ||
      combo_ > static_cast<int>(kCombo.size()) || grand_ < 0 || grand_ > 2 || rushShots_ < 0 ||
      modeCount_ < 0 || mystery_ < 0 || boothHits_ < 0 || last_ > Booth || rushLast_ > kShots ||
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
  jackpot(game, 5'000'000, "KRAKEN BELL SUPER BONUS 5,000,000", "bonus:tower_super",
          own(game, "rising_kraken_spire:super_bonus"));
  skipScoreMarks(game);
  game.lower(kSpire);
}

// The ring round the hatch chases cyan and gold while the spire is rising or
// up, and faster as its time runs out.
void AbyssCarnival::spireLamps(PackGame& game) const {
  const bool up = game.isRaised(kSpire);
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
  }
  closeJaw(game);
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

void AbyssCarnival::addPod(PackGame& game) {
  if (running(game, Frenzy)) {
    if (frenzyPods_ < 4) {
      ++frenzyPods_;
      const std::uint64_t before = game.score();
      score(game, 600'000);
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
    tell(game, "pod:lit");
    if (pods_ == 4) {
      startFerrisMultiball(game);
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

void AbyssCarnival::shot(PackGame& game, Shot which, bool loop) {
  const double now = game.seconds();
  ++made_[which];
  bonus_ += 10'000;
  if (which == Abyss || which == Tidal || which == Maw) {
    flow(game, which);
  }

  if (mawBall_ && which != Maw) {
    jackpot(game, mawValue_, "MAW JACKPOT", "jackpot:maw");
    mawValue_ += 500'000;
    const bool was = superLit_;
    superLit_ = superLit_ || ++mawJackpots_ >= 3;
    if (superLit_ && !was) {
      tell(game, "super_lit:maw");
    }
    if (superLit_) {
      openJaw(game);
    }
  }
  if (wizard_ && which != Maw) {
    jackpot(game, 2'500'000, "CARNIVAL JACKPOT 2,500,000", "jackpot:wizard");
    if (++wizardJackpots_ % 3 == 0) {
      wizardMawLit_ = true;
      tell(game, "super_lit:wizard");
      openJaw(game);
    }
    if (wizardSupers_ >= 2 && (which == Abyss || which == Tidal)) {
      jackpot(game, 5'000'000, "VICTORY LAP 5,000,000", "jackpot:victory");
    }
  }
  if (showdown_ && (which == Abyss || which == Tidal)) {
    jackpot(game, 3'000'000, "SHOWTIME JACKPOT", "jackpot:showdown");
  }

  if (running(game, Dive) && which == kDive[static_cast<std::size_t>(depth_)] &&
      (which != Ferris || loop)) {
    ++depth_;
    game.say(numbered("", depth_ * 1000) + " METRES");
    if (depth_ < 4) {
      tellMode(game, "mode_step", Dive, depth_, 4 - depth_);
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
               static_cast<std::uint64_t>(value));
      jackpot(game, value, "COASTER RUSH", "");
    }
  }
  if ((which == Abyss || which == Tidal) && now - blastAt_ < 5.0) {
    blastAt_ = -100.0;
    jackpot(game, 1'500'000, "SUPER SKILL SHOT 1,500,000", "skill_shot:super", own(game, "skill_shot"));
    openJaw(game);
  }

  switch (which) {
    case Orbit:
      score(game, 25'000);
      break;
    case Abyss:
      score(game, 50'000);
      flash(game, 4, 0.8);
      if (superRave_) {
        superRave_ = false;
        modeDone(game, JellyRave, 3'000'000, "SUPER RAVE 3,000,000");
      }
      break;
    case Tidal:
      score(game, now < coasterDouble_ ? 150'000 : 75'000);
      flash(game, 6, 0.8);
      if (ferrisBall_) {
        jackpot(game, 2'000'000, "SKY WHEEL JACKPOT", "jackpot:ferris");
      }
      break;
    case Ferris:
      flash(game, 3, 0.6);
      addPod(game);
      break;
    case Prism:
    case Maw:
    case kShots:
    case Booth:
      break;
  }
}

void AbyssCarnival::lightTick(PackGame& game, std::size_t lane) {
  tick_[lane] = true;
  if (std::ranges::all_of(tick_, [](bool b) { return b; })) {
    tick_.fill(false);
    bonusStep_ = std::min(bonusStep_ + 1, static_cast<int>(kBonusSteps.size()));
    game.say(numbered("BONUS X", kBonusSteps[static_cast<std::size_t>(bonusStep_ - 1)]));
    const std::uint64_t before = game.score();
    score(game, 100'000);
    tell(game, "bank:tick", game.score() - before);
    game.playSound("multiplier_advance");
  }
}

void AbyssCarnival::rollover(PackGame& game, std::string_view id) {
  score(game, 2'500);
  bonus_ += 1'000;
  for (std::size_t i = 0; i < kTick.size(); ++i) {
    if (id == std::string("roll_tick_") + kTick[i]) {
      // The mid skill shot: into the lane that is flashing.
      if (skillLive_ && launched_ &&
          i == static_cast<std::size_t>(static_cast<int>(game.seconds() * 2.0) % 4)) {
        jackpot(game, 500'000, "SKILL SHOT 500,000", "skill_shot:lane", own(game, "skill_shot"));
        bonusStep_ = std::min(bonusStep_ + 1, static_cast<int>(kBonusSteps.size()));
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
  score(game, 5'000);
  bonus_ += 2'000;
  if (running(game, Blitz)) {
    ++litStandups_;
    tellMode(game, "mode_step", Blitz, litStandups_, 0);
  }
  for (std::size_t i = 0; i < kRide.size(); ++i) {
    if (id == std::string("target_ride_") + kRide[i]) {
      ride_[i] = true;
      if (std::ranges::all_of(ride_, [](bool b) { return b; })) {
        ride_.fill(false);
        lightKickback(game);
        const std::uint64_t before = game.score();
        score(game, 100'000);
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
      bonusStep_ = std::min(bonusStep_ + 2, static_cast<int>(kBonusSteps.size()));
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
  postUpUntil_ = game.seconds() + 8.0;
  if (++modeCount_ == 4) {
    lightExtraBall(game);
  }
  raveHits_ = 0;
  rushShots_ = 0;
  rushLast_ = kShots;
  frenzyPods_ = 0;
  surgeValue_ = 4'000'000;
  surgeTaken_ = 0;
  litStandups_ = 0;
  depth_ = 0;
  game.say(kModeNames[m]);
  tellMode(game, "mode_start", m, 0, 0);
  game.playSound("jackpot");
  flashAll(game, 1.0);
}

void AbyssCarnival::booth(PackGame& game) {
  score(game, 25'000);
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
  if (!showdownPlayed_ && modeCount_ >= 3 && mawStarts_ + ferrisStarts_ >= 1 &&
      !game.multiball()) {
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
  if (++mawStarts_ == 2) {
    lightExtraBall(game);
  }
  game.startMultiball(3, "maw");
  game.saveBall(12.0);
  jackpot(game, 500'000, "THE MAW MULTIBALL", "");
  raiseSpire(game);
}

void AbyssCarnival::startFerrisMultiball(PackGame& game) {
  pods_ = 0;
  ferrisBall_ = true;
  addedBall_ = false;
  addTargets_.fill(false);
  ++ferrisStarts_;
  game.startMultiball(2, "ferris");
  game.saveBall(10.0);
  jackpot(game, 500'000, "FERRIS WHEEL MULTIBALL", "");
  raiseSpire(game);
}

void AbyssCarnival::startShowdown(PackGame& game) {
  showdown_ = true;
  showdownPlayed_ = true;
  postUpUntil_ = game.seconds() + 20.0;
  game.startMultiball(3, "showdown");
  game.saveBall(20.0);
  jackpot(game, 1'000'000, "RINGMASTER SHOWDOWN", "");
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
  game.startMultiball(3, "wizard");
  game.saveBall(20.0);
  tellTimed(game, "mode_start:wizard", wizardEnds_ - game.seconds());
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
  score(game, 100'000);
  bonus_ += 10'000;
  shot(game, Maw);
  if (wizard_ && wizardMawLit_) {
    wizardMawLit_ = false;
    ++wizardSupers_;
    const std::uint64_t before = game.score();
    jackpot(game, 10'000'000, "GRAND CARNIVAL SUPER 10,000,000", "jackpot:wizard_super");
    if (wizardSupers_ == 2) {
      tell(game, "wizard:victory", game.score() - before);
    }
    closeJaw(game);
    return;
  }
  if (mawBall_) {
    if (superLit_) {
      superLit_ = false;
      mawJackpots_ = 0;
      jackpot(game, 5'000'000, "MAW SUPER JACKPOT", "jackpot:super");
    } else {
      jackpot(game, mawValue_, "MAW JACKPOT", "jackpot:maw");
    }
    closeJaw(game);
    return;
  }
  if (!game.multiball() && !wizard_) {
    if (++locks_ == 3) {
      startMawMultiball(game);
    } else {
      game.say(numbered("BALL LOCKED ", locks_));
      tell(game, numbered("lock:", locks_));
      flashAll(game, 0.6);
    }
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
    } else {
      std::ranges::rotate(tick_, tick_.end() - 1);
    }
  } else if (verb == "rail") {
    skillLive_ = skillLive_ && name == "rail:ramp_tidal_coaster";
    shot(game, id == "ramp_tidal_coaster" ? Tidal : Abyss);
  } else if (name == "enter:spinner_starfish") {
    shot(game, Orbit);
  } else if (name == "enter:loop_ferris") {
    flow(game, Ferris);
    shot(game, Ferris);
  } else if (name == "enter:spinner_ferris_orbit") {
    // Lights a pod towards multiball; Frenzy wants the loop or a target.
    if (!running(game, Frenzy)) {
      addPod(game);
    }
  } else if (verb == "spin") {
    score(game, running(game, Blitz) ? 75'000 + 15'000 * litStandups_ : 1'000);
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
      score(game, 125'000);
      if (++raveHits_ == 18) {
        superRave_ = true;
        game.say("SUPER RAVE AT THE ABYSS RAMP");
        tellMode(game, "mode_lit", JellyRave, raveHits_, 0);
      } else if (raveHits_ < 18) {
        tellMode(game, "mode_step", JellyRave, raveHits_, 18 - raveHits_);
      }
    } else {
      score(game, 25'000);
    }
    bonus_ += 500;
    game.playSprite("spark_" + std::string(id));
    flash(game, 2, 0.12);
  } else if (verb == "hit" && id.starts_with("sling_")) {
    score(game, 500);
    flash(game, id == "sling_left" ? 8 : 9, 0.12);
  } else if (verb == "hit" && id.starts_with("drop_jaw_")) {
    score(game, 15'000);
    bonus_ += 3'000;
    if (std::ranges::all_of(kJaw, [&game](const char* drop) { return game.isDown(drop); })) {
      score(game, 100'000);
      game.say("THE MAW IS OPEN");
      tell(game, "bank:jaw", 100'000);
      openJaw(game);
    }
  } else if (verb == "hit" && id.starts_with("target_")) {
    standup(game, id);
  } else if (name == "hit:rising_kraken_spire") {
    spireHit(game);
  } else if (name == "hit:captive_prism") {
    score(game, 25'000);
    // While every arrow is lit, the prism's pays like the others.
    if (mawBall_ || wizard_) {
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
                 static_cast<std::uint64_t>(surgeValue_));
        jackpot(game, surgeValue_, "PRISM SURGE", "");
        modeEnds_[Surge] = game.seconds() + kModeSeconds[Surge];
      }
      surgeValue_ += 1'500'000;
    }
    if (++prismHits_ % 2 == 0) {
      voltage_ = voltage_ == 1 ? 2 : voltage_ == 2 ? 3 : 5;
      voltageEnds_ = game.seconds() + 20.0;
      game.say(numbered("VOLTAGE ", voltage_) + "X");
      tellTimed(game, numbered("voltage:", voltage_), 20.0);
    } else {
      tell(game, "voltage:hit", 25'000);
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
    tell(game, "bonus", game.score() - before);
    std::string total = std::to_string(bonus_ * times);
    for (auto at = static_cast<std::ptrdiff_t>(total.size()) - 3; at > 0; at -= 3) {
      total.insert(static_cast<std::size_t>(at), 1, ',');
    }
    game.say("BONUS " + total);
    modeEnds_.fill(0.0);
    superRave_ = false;
    endWizard(game);
    showdown_ = false;
    mawBall_ = false;
    ferrisBall_ = false;
    wizardMawLit_ = false;
    superLit_ = false;
  } else if (name == "tilt") {
    bonus_ = 0;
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
    // A hundred thousand a second runs off the hurry-up.
    surgeValue_ = std::max<std::int64_t>(100'000, surgeValue_ - 100'000 / 120);
  }
  if (wizard_ && now >= wizardEnds_) {
    endWizard(game);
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
    tellTimed(game, "post:up", postUpUntil_ - now);
    game.playSound("post_reef_save");
  } else if (!post && !game.isDown("post_reef_save") &&
             game.spec().findElement("post_reef_save") >= 0) {
    tell(game, "post:down");
  }
  game.setDown("post_reef_save", !post);
  game.showFrame("kickback_left", now < kickFired_ ? 5 : -1);
  game.showFrame("octopus", showdown_ || wizard_ || now < cheerUntil_ ? 1 : -1);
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

void AbyssCarnival::paint(PackGame& game) {
  const double now = game.seconds();
  const auto lamp = [&game](std::string_view id, bool on, bool blink = false) {
    game.setLamp(id, on ? (blink ? 2 : 1) : 0);
  };
  const bool waiting = game.ballAwaitingLaunch();

  std::array<bool, kShots> hot{};
  if (mawBall_ || wizard_) {
    hot.fill(true);
    hot[Maw] = superLit_ || wizardMawLit_ || mawBall_;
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
  hot[Abyss] = hot[Abyss] || now - blastAt_ < 5.0;
  hot[Tidal] = hot[Tidal] || showdown_ || ferrisBall_ || now - blastAt_ < 5.0 ||
               now < coasterDouble_;
  hot[Maw] = hot[Maw] || jawOpen_;

  for (std::size_t s = 0; s < kShots; ++s) {
    const std::size_t i = s;
    const std::string stem = std::string("lamp_shot_") + kShotNames[i];
    const bool combo = now < comboEnds_ && s != Prism && s != Orbit && s != last_;
    lamp(stem + "_arrow", hot[i] || combo, hot[i]);
    for (int pip = 1; pip <= 3; ++pip) {
      lamp(stem + "_pip_" + std::to_string(pip), made_[i] >= pip);
    }
  }
  for (std::size_t i = 0; i < 4; ++i) {
    const bool flashing = skillLive_ && static_cast<std::size_t>(static_cast<int>(now * 2.0) % 4) == i;
    lamp(std::string("lamp_roll_tick_") + kTick[i], tick_[i] || flashing, flashing);
    lamp(std::string("lamp_target_ride_") + kRide[i], ride_[i]);
  }
  lamp("lamp_roll_skill_soft", skillLive_, true);
  lamp("lamp_roll_skill_mid", skillLive_, true);
  lamp("lamp_roll_skill_blast", skillLive_, true);
  for (int i = 1; i <= 3; ++i) {
    lamp(numbered("lamp_lock_", i), locks_ >= i || mawBall_, mawBall_);
  }
  for (std::size_t i = 0; i < kJaw.size(); ++i) {
    static constexpr std::array<const char*, 3> kJawLamps{
        "lamp_drop_jaw_j", "lamp_drop_jaw_a", "lamp_drop_jaw_w"};
    lamp(kJawLamps[i], game.isDown(kJaw[i]));
  }
  for (std::size_t i = 0; i < kModes; ++i) {
    const bool on = modeEnds_[i] > now;
    lamp(kModeLamps[i], on || played_[i], on);
  }
  lamp("lamp_wizard_carnival", wizardLit_ || wizard_, true);
  for (std::size_t i = 0; i < kBonusSteps.size(); ++i) {
    lamp(numbered("lamp_mult_", kBonusSteps[i]) + "x", static_cast<int>(i) < bonusStep_);
  }
  for (int i = 1; i <= 4; ++i) {
    lamp(numbered("lamp_plunger_pip_", i),
         waiting && (static_cast<int>(now * 8.0) % 4) == 4 - i);
  }
  lamp("lamp_kickback_ready", kickbackLit_);
  lamp("lamp_shoot_again", game.ballSaveLit() || game.extraBalls() > 0, game.ballSaveLit());
  lamp("lamp_extra_ball", extraBallLit_, true);
  lamp("lamp_super_jackpot", superLit_ || wizardMawLit_, true);
  lamp("lamp_upper_flip_lit", hot[Tidal] || hot[Ferris], true);
  lamp("lamp_hurry_up_left", running(game, Surge), true);
  lamp("lamp_mystery_lit", mysteryReady_, modeReady_);
  const int volts = voltage_ >= 5 ? 3 : voltage_ - 1;
  const int pods = ferrisBall_ ? 4 : running(game, Frenzy) ? frenzyPods_ : pods_;
  for (int i = 1; i <= 3; ++i) {
    lamp(numbered("lamp_combo_", i), now < comboEnds_ && combo_ >= i);
    lamp(numbered("lamp_voltage_", i), volts >= i);
  }
  for (int i = 1; i <= 4; ++i) {
    lamp(numbered("lamp_ferris_pod_", i), pods >= i, ferrisBall_);
  }
  spireLamps(game);
  lamp("lamp_geyser_ready", jawOpen_, true);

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
