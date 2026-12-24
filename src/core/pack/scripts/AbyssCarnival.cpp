#include "core/pack/scripts/AbyssCarnival.hpp"

#include <algorithm>
#include <array>
#include <cstdint>
#include <string>
#include <string_view>

#include "core/pack/Archive.hpp"
#include "core/pack/PackGame.hpp"

namespace pinball::pack {

namespace {

enum Shot : std::size_t { Orbit, Abyss, Prism, Maw, Tidal, Ferris, kShots };
constexpr std::array<const char*, kShots> kShotNames{
    "left_orbit", "abyss_ramp", "captive_prism", "maw_lock", "tidal_coaster", "ferris_loop"};

enum Mode : std::size_t { JellyRave, CoralRush, Frenzy, Surge, Blitz, Dive, kModes };
constexpr std::array<const char*, kModes> kModeLamps{
    "lamp_mode_jelly_rave", "lamp_mode_coral_rush",  "lamp_mode_ferris_frenzy",
    "lamp_mode_prism_surge", "lamp_mode_ticket_blitz", "lamp_mode_abyss_dive"};
constexpr std::array<const char*, kModes> kModeNames{
    "JELLYFISH RAVE", "CORAL COASTER RUSH", "FERRIS FRENZY",
    "PRISM SURGE",    "TICKET BLITZ",       "ABYSSAL DIVE"};
constexpr std::array<double, kModes> kModeSeconds{35.0, 35.0, 40.0, 30.0, 35.0, 40.0};

constexpr std::array<const char*, 4> kTick{"t", "i", "c", "k"};
constexpr std::array<const char*, 4> kRide{"r", "i", "d", "e"};
constexpr std::array<const char*, 3> kJaw{"drop_jaw_j", "drop_jaw_a", "drop_jaw_w"};
constexpr std::array<int, 7> kBonusSteps{2, 3, 4, 5, 6, 8, 10};
constexpr std::array<std::int64_t, 4> kCombo{150'000, 350'000, 750'000, 1'500'000};
constexpr std::array<std::int64_t, 4> kRush{750'000, 1'500'000, 2'500'000, 4'000'000};
constexpr std::array<Shot, 4> kDive{Orbit, Abyss, Maw, Tidal};
constexpr float kJawOpen = -42.0F;  // From shut, as the layout draws it.
constexpr Vec2 kKickback{34.0F, 834.0F};
// The Rising Kraken Bell-Tower. A table without it loses nothing else.
constexpr const char* kSpire = "rising_kraken_spire";
constexpr std::uint64_t kSpireFirstMark = 1'500'000;
constexpr std::uint64_t kSpireMarkEvery = 3'000'000;
constexpr int kSpireHits = 6;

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
  void jackpot(PackGame& game, std::int64_t points, const char* text,
               std::string_view sound = "jackpot") {
    score(game, points);
    game.say(text);
    game.playSound(sound);
    game.playSprite("jackpot_ring");
    cheerUntil_ = game.seconds() + 1.5;
    flashAll(game, 1.2);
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
  void spireHit(PackGame& game);
  void newBall(PackGame& game);
  void shot(PackGame& game, Shot which);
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
  void lightExtraBall() {
    if (extraBalls_ < 2) {
      extraBallLit_ = true;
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
  bool grandReady_ = false;  // The abyss ramp was the last shot.

  bool modeReady_ = false;
  int modeCount_ = 0;
  int ticketSteps_ = 0;
  int mystery_ = 0;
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
  a(grandReady_);
  a(modeReady_);
  a(modeCount_);
  a(ticketSteps_);
  a(mystery_);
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
  a(music_);
  a(spireMark_);
  a(spireHits_);
  a(spireVoltageEnds_);
  // Numbers that are used to look things up.
  if (bonusStep_ < 0 || bonusStep_ > static_cast<int>(kBonusSteps.size()) || depth_ < 0 ||
      depth_ >= static_cast<int>(kDive.size()) || combo_ < 0 || combo_ > 4 || rushShots_ < 0 ||
      modeCount_ < 0 || mystery_ < 0 || last_ > kShots || rushLast_ > kShots ||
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
  }
  game.raise(kSpire);
}

void AbyssCarnival::passScoreMarks(PackGame& game) {
  if (game.score() < spireMark_) {
    return;
  }
  spireMark_ += ((game.score() - spireMark_) / kSpireMarkEvery + 1) * kSpireMarkEvery;
  raiseSpire(game);
}

void AbyssCarnival::spireHit(PackGame& game) {
  // The hit pays at the multiplier there was, then adds to it.
  score(game, 500'000);
  spireVoltageEnds_ = game.seconds() + 10.0;
  if (++spireHits_ < kSpireHits) {
    return;
  }
  spireHits_ = 0;
  constexpr std::string_view kOwn = "rising_kraken_spire:super_bonus";
  const bool own = std::ranges::any_of(game.spec().sounds,
                                       [kOwn](const SoundFile& s) { return s.name == kOwn; });
  jackpot(game, 5'000'000, "KRAKEN BELL SUPER BONUS 5,000,000",
          own ? kOwn : std::string_view("jackpot"));
  // A score mark passed by these points is passed while it is still up, so it
  // does not bring the spire straight back.
  passScoreMarks(game);
  game.lower(kSpire);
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
    if (frenzyPods_ < 6) {
      ++frenzyPods_;
      score(game, 500'000);
      if (frenzyPods_ == 6) {
        jackpot(game, 3'500'000, "SIX PODS! 3,500,000");
        modeEnds_[Frenzy] = 0.0;
      }
    }
    return;
  }
  if (ferrisBall_) {
    if (!addedBall_) {
      addedBall_ = true;
      game.startMultiball(static_cast<int>(game.ballCount()) + 1);
      game.say("ADD-A-BALL");
    }
    return;
  }
  if (pods_ < 8 && ++pods_ == 8) {
    startFerrisMultiball(game);
  }
}

void AbyssCarnival::shot(PackGame& game, Shot which) {
  const double now = game.seconds();
  ++made_[which];
  bonus_ += 10'000;

  // Flow combos: two different major shots within five seconds.
  if (which != Prism) {
    if (last_ != kShots && which != last_ && now < comboEnds_) {
      if (grandReady_ && which == Tidal) {
        jackpot(game, 2'500'000, "GRAND MIDWAY COMBO 2,500,000");
        combo_ = 4;
      } else {
        score(game, kCombo[static_cast<std::size_t>(std::min(combo_, 3))]);
        combo_ = std::min(combo_ + 1, 4);
        game.say(numbered("CARNIVAL COMBO ", combo_));
      }
    } else {
      combo_ = 0;
    }
    grandReady_ = which == Abyss;
    last_ = which;
    comboEnds_ = now + 5.0;
  }

  if (mawBall_ && which != Maw) {
    jackpot(game, mawValue_, "MAW JACKPOT");
    mawValue_ += 500'000;
    superLit_ = superLit_ || ++mawJackpots_ >= 3;
    if (superLit_) {
      openJaw(game);
    }
  }
  if (wizard_ && which != Maw) {
    jackpot(game, 2'500'000, "CARNIVAL JACKPOT 2,500,000");
    if (++wizardJackpots_ % 3 == 0) {
      wizardMawLit_ = true;
      openJaw(game);
    }
    if (wizardSupers_ >= 2 && (which == Abyss || which == Tidal)) {
      jackpot(game, 5'000'000, "VICTORY LAP 5,000,000");
    }
  }
  if (showdown_ && (which == Abyss || which == Tidal)) {
    jackpot(game, 3'000'000, "SHOWTIME JACKPOT");
  }

  if (running(game, Dive) && which == kDive[static_cast<std::size_t>(depth_)]) {
    ++depth_;
    game.say(numbered("", depth_ * 1000) + " METRES");
    if (depth_ == 4) {
      jackpot(game, 5'000'000, "THE DEEPEST DIVE 5,000,000");
      modeEnds_[Dive] = 0.0;
      depth_ = 0;
    }
  }
  if (running(game, CoralRush) && (which == Abyss || which == Tidal) && which != rushLast_) {
    rushLast_ = which;
    jackpot(game, kRush[static_cast<std::size_t>(std::min(rushShots_, 3))], "COASTER RUSH");
    if (++rushShots_ == 4) {
      modeEnds_[CoralRush] = 0.0;
    }
  }
  if (running(game, Frenzy) && (which == Orbit || which == Ferris)) {
    addPod(game);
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
        jackpot(game, 3'000'000, "SUPER RAVE 3,000,000");
      }
      break;
    case Tidal:
      score(game, now < coasterDouble_ ? 150'000 : 75'000);
      flash(game, 6, 0.8);
      if (now - blastAt_ < 4.0) {
        blastAt_ = -100.0;
        jackpot(game, 1'500'000, "SUPER SKILL SHOT 1,500,000");
        openJaw(game);
      }
      if (ferrisBall_) {
        jackpot(game, 2'000'000, "SKY WHEEL JACKPOT");
      }
      break;
    case Ferris:
      flash(game, 3, 0.6);
      if (!running(game, Frenzy)) {
        addPod(game);
      }
      break;
    case Prism:
    case Maw:
    case kShots:
      break;
  }
}

void AbyssCarnival::lightTick(PackGame& game, std::size_t lane) {
  tick_[lane] = true;
  if (std::ranges::all_of(tick_, [](bool b) { return b; })) {
    tick_.fill(false);
    bonusStep_ = std::min(bonusStep_ + 1, static_cast<int>(kBonusSteps.size()));
    game.say(numbered("BONUS X", kBonusSteps[static_cast<std::size_t>(bonusStep_ - 1)]));
    score(game, 100'000);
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
        jackpot(game, 500'000, "SKILL SHOT 500,000");
        bonusStep_ = std::min(bonusStep_ + 1, static_cast<int>(kBonusSteps.size()));
        skillLive_ = false;
      }
      lightTick(game, i);
      return;
    }
  }
  if (id == "roll_skill_soft" && skillLive_ && launched_) {
    jackpot(game, 250'000, "SOFT PLUNGE - COASTER 2X");
    coasterDouble_ = game.seconds() + 10.0;
    skillLive_ = false;
  } else if (id == "roll_skill_blast" && skillLive_ && launched_) {
    blastAt_ = game.seconds();
    game.say("NOW THE TIDAL COASTER!");
  }
}

void AbyssCarnival::standup(PackGame& game, std::string_view id) {
  score(game, 5'000);
  bonus_ += 2'000;
  if (running(game, Blitz)) {
    ++litStandups_;
  }
  for (std::size_t i = 0; i < kRide.size(); ++i) {
    if (id == std::string("target_ride_") + kRide[i]) {
      ride_[i] = true;
      if (std::ranges::all_of(ride_, [](bool b) { return b; })) {
        ride_.fill(false);
        modeReady_ = true;
        kickbackLit_ = true;
        score(game, 100'000);
        game.say("RIDE! TICKET BOOTH IS OPEN");
        raiseSpire(game);
      }
      return;
    }
  }
  if (id.starts_with("target_ferris_")) {
    shot(game, Ferris);
  }
}

void AbyssCarnival::startMode(PackGame& game) {
  int next = -1;
  for (int m = 0; m < static_cast<int>(kModes) && next < 0; ++m) {
    if (!played_[static_cast<std::size_t>(m)]) {
      next = m;
    }
  }
  if (next < 0) {
    next = modeCount_ % static_cast<int>(kModes);
  }
  const auto m = static_cast<std::size_t>(next);
  played_[m] = true;
  modeEnds_[m] = game.seconds() + kModeSeconds[m];
  modeReady_ = false;
  postUpUntil_ = game.seconds() + 8.0;
  if (++modeCount_ == 4) {
    lightExtraBall();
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
  game.playSound("jackpot");
  flashAll(game, 1.0);
}

void AbyssCarnival::booth(PackGame& game) {
  score(game, 25'000);
  flash(game, 7, 0.8);
  if (showdown_) {
    jackpot(game, 3'000'000, "SHOWTIME JACKPOT");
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
  if (modeReady_) {
    startMode(game);
    return;
  }
  if (++ticketSteps_ < 4) {
    game.say(numbered("TICKET STEP ", ticketSteps_));
    return;
  }
  ticketSteps_ = 0;
  // Mystery prizes come round in turn, so a game can be replayed exactly.
  switch (mystery_++ % 4) {
    case 0:
      jackpot(game, 500'000, "MYSTERY: 500,000");
      modeReady_ = true;
      break;
    case 1:
      game.saveBall(20.0);
      game.say("MYSTERY: BALL SAVE");
      break;
    case 2:
      bonusStep_ = std::min(bonusStep_ + 1, static_cast<int>(kBonusSteps.size()));
      kickbackLit_ = true;
      game.say("MYSTERY: BONUS AND KICKBACK");
      break;
    default:
      lightExtraBall();
      modeReady_ = true;
      game.say("MYSTERY: EXTRA BALL LIT");
      break;
  }
}

void AbyssCarnival::startMawMultiball(PackGame& game) {
  locks_ = 0;
  mawBall_ = true;
  mawValue_ = 1'500'000;
  mawJackpots_ = 0;
  superLit_ = false;
  if (++mawStarts_ == 2) {
    lightExtraBall();
  }
  game.startMultiball(3);
  game.saveBall(12.0);
  jackpot(game, 500'000, "THE MAW MULTIBALL");
  raiseSpire(game);
}

void AbyssCarnival::startFerrisMultiball(PackGame& game) {
  pods_ = 0;
  ferrisBall_ = true;
  addedBall_ = false;
  ++ferrisStarts_;
  game.startMultiball(2);
  game.saveBall(10.0);
  jackpot(game, 500'000, "FERRIS WHEEL MULTIBALL");
  raiseSpire(game);
}

void AbyssCarnival::startShowdown(PackGame& game) {
  showdown_ = true;
  showdownPlayed_ = true;
  postUpUntil_ = game.seconds() + 20.0;
  game.startMultiball(3);
  game.saveBall(20.0);
  jackpot(game, 1'000'000, "RINGMASTER SHOWDOWN");
  raiseSpire(game);
}

void AbyssCarnival::startWizard(PackGame& game) {
  wizard_ = true;
  wizardLit_ = false;
  wizardEnds_ = game.seconds() + 60.0;
  wizardJackpots_ = 0;
  wizardSupers_ = 0;
  wizardMawLit_ = false;
  game.startMultiball(3);
  game.saveBall(20.0);
  jackpot(game, 1'000'000, "GRAND ABYSSAL CARNIVAL FINALE");
  raiseSpire(game);
}

void AbyssCarnival::lockBall(PackGame& game) {
  score(game, 100'000);
  bonus_ += 10'000;
  shot(game, Maw);
  if (wizard_ && wizardMawLit_) {
    wizardMawLit_ = false;
    ++wizardSupers_;
    jackpot(game, 10'000'000, "GRAND CARNIVAL SUPER 10,000,000");
    closeJaw(game);
    return;
  }
  if (mawBall_) {
    if (superLit_) {
      superLit_ = false;
      mawJackpots_ = 0;
      jackpot(game, 5'000'000, "MAW SUPER JACKPOT");
    } else {
      jackpot(game, mawValue_, "MAW JACKPOT");
    }
    closeJaw(game);
    return;
  }
  if (!game.multiball() && !wizard_) {
    if (++locks_ == 3) {
      startMawMultiball(game);
    } else {
      game.say(numbered("BALL LOCKED ", locks_));
      flashAll(game, 0.6);
    }
  }
  closeJaw(game);
}

void AbyssCarnival::event(PackGame& game, std::string_view name) {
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
      game.playSound("kickback_left");
      game.say("KICKBACK");
    }
  } else if (verb == "enter" && id.starts_with("roll_")) {
    rollover(game, id);
  } else if (verb == "hit" && id.starts_with("bumper_")) {
    if (running(game, JellyRave)) {
      score(game, 125'000);
      if (++raveHits_ == 18) {
        superRave_ = true;
        game.say("SUPER RAVE AT THE ABYSS RAMP");
      }
    } else {
      score(game, 1'000);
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
      openJaw(game);
    }
  } else if (verb == "hit" && id.starts_with("target_")) {
    standup(game, id);
  } else if (name == "hit:rising_kraken_spire") {
    spireHit(game);
  } else if (name == "hit:captive_prism") {
    score(game, 25'000);
    ++made_[Prism];
    if (running(game, Surge) && surgeTaken_ < 3) {
      jackpot(game, surgeValue_, "PRISM SURGE");
      ++surgeTaken_;
      surgeValue_ += 1'500'000;
      modeEnds_[Surge] = game.seconds() + kModeSeconds[Surge];
    }
    if (++prismHits_ % 2 == 0) {
      voltage_ = voltage_ == 1 ? 2 : voltage_ == 2 ? 3 : 5;
      voltageEnds_ = game.seconds() + 20.0;
      game.say(numbered("VOLTAGE ", voltage_) + "X");
    }
  } else if (name == "multiballEnd") {
    mawBall_ = false;
    ferrisBall_ = false;
    showdown_ = false;
    wizard_ = false;
    wizardMawLit_ = false;
    superLit_ = false;
    closeJaw(game);
  } else if (name == "drain") {
    const int times = bonusStep_ == 0 ? 1 : kBonusSteps[static_cast<std::size_t>(bonusStep_ - 1)];
    game.addScore(static_cast<std::uint64_t>(bonus_ * times));
    game.say("BONUS " + std::to_string(bonus_ * times));
    modeEnds_.fill(0.0);
    superRave_ = false;
    wizard_ = false;
    showdown_ = false;
    mawBall_ = false;
    ferrisBall_ = false;
  } else if (name == "tilt") {
    bonus_ = 0;
    modeEnds_.fill(0.0);
  }
}

void AbyssCarnival::step(PackGame& game) {
  const double now = game.seconds();
  passScoreMarks(game);
  if (voltage_ > 1 && now >= voltageEnds_) {
    voltage_ = 1;
  }
  if (running(game, Surge)) {
    // A hundred thousand a second runs off the hurry-up.
    surgeValue_ = std::max<std::int64_t>(100'000, surgeValue_ - 100'000 / 120);
  }
  if (wizard_ && now >= wizardEnds_) {
    wizard_ = false;
  }
  if (std::ranges::all_of(played_, [](bool b) { return b; }) && mawStarts_ > 0 &&
      ferrisStarts_ > 0 && !wizard_) {
    wizardLit_ = true;
    played_.fill(false);
    mawStarts_ = 0;
    ferrisStarts_ = 0;
  }

  const bool post = now < postUpUntil_ || game.ballSaveLit();
  if (post && game.isDown("post_reef_save")) {
    game.playSound("post_reef_save");
  }
  game.setDown("post_reef_save", !post);
  game.showFrame("kickback_left", now < kickFired_ ? 5 : -1);
  game.showFrame("octopus", showdown_ || wizard_ || now < cheerUntil_ ? 1 : -1);
  const bool fast = ferrisBall_ || running(game, Frenzy);
  game.spinSprite("ferris_wheel", fast ? 26.0F : 6.0F);
  if (fast && game.isDown("diverter_ferris")) {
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
  hot[Tidal] = hot[Tidal] || showdown_ || ferrisBall_ || now - blastAt_ < 4.0 ||
               now < coasterDouble_;
  hot[Maw] = hot[Maw] || jawOpen_;

  for (std::size_t s = 0; s < kShots; ++s) {
    const std::size_t i = s;
    const std::string stem = std::string("lamp_shot_") + kShotNames[i];
    const bool combo = now < comboEnds_ && s != Prism && s != last_;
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
  lamp("lamp_mystery_lit", ticketSteps_ == 3, true);
  lamp("lamp_geyser_ready", jawOpen_, true);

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
