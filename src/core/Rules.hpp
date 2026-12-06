#pragma once

#include <algorithm>
#include <array>
#include <cstddef>
#include <cstdint>
#include <string_view>

#include "core/Courses.hpp"
#include "core/DisplayText.hpp"
#include "core/Levers.hpp"
#include "core/Progression.hpp"
#include "core/Sound.hpp"
#include "core/TableLayout.hpp"

namespace pinball {

namespace save {
struct RulesRecord;
}  // namespace save

// Point values. Every award is multiplied by overdrive unless it says "as
// stated".
namespace points {
inline constexpr std::uint64_t kSlingshot = 250;
inline constexpr std::uint64_t kSpin = 500;
inline constexpr std::uint64_t kBumper = 1'000;
inline constexpr std::uint64_t kReturnLane = 1'000;  // Each W-I-N-G lane.
inline constexpr std::uint64_t kBayDoor = 2'000;
inline constexpr std::uint64_t kBayDoorAgain = 500;  // A door already marked.
inline constexpr std::uint64_t kBayDoorsOpen = 10'000;
inline constexpr std::uint64_t kTarget = 2'500;
inline constexpr std::uint64_t kBothTargets = 10'000;
inline constexpr std::uint64_t kRollCallLane = 3'000;
inline constexpr std::uint64_t kRollCallComplete = 15'000;
inline constexpr std::uint64_t kWingComplete = 20'000;
inline constexpr std::uint64_t kBriefingRoom = 5'000;
inline constexpr std::uint64_t kBriefingRepeat = 1'000;  // Again on a ball, nothing lit.
inline constexpr std::uint64_t kRightOutlane = 5'000;
inline constexpr std::uint64_t kKickback = 5'000;
inline constexpr std::uint64_t kRamp = 6'000;
inline constexpr std::uint64_t kCircuit = 10'000;
inline constexpr std::uint64_t kHangar = 10'000;
// The second to the fifth shot of a combo chain.
inline constexpr std::array<std::uint64_t, 4> kCombo{20'000, 40'000, 80'000, 150'000};
// As stated, times the ball number.
inline constexpr std::uint64_t kSkillShot = 25'000;
inline constexpr std::uint64_t kSkillShotOtherLane = 5'000;
inline constexpr std::uint64_t kSuperSkillShot = 75'000;
inline constexpr std::uint64_t kTurboBonus = 25'000;
// The jackpot ladder: the last value repeats.
inline constexpr std::array<std::uint64_t, 4> kJackpot{50'000, 75'000, 100'000, 150'000};
inline constexpr std::uint64_t kSuperJackpot = 500'000;
// An extra ball that cannot be given (as stated).
inline constexpr std::uint64_t kExtraBallBeyondLimit = 100'000;
inline constexpr std::uint64_t kExamShot = 100'000;
inline constexpr std::uint64_t kVictoryLap = 50'000;
inline constexpr std::uint64_t kCommencement = 1'000'000;  // As stated.
// End-of-ball bonus, as stated, times the bonus multiplier.
inline constexpr std::uint64_t kBonusCourse = 20'000;
inline constexpr std::uint64_t kBonusLock = 10'000;
inline constexpr std::uint64_t kBonusCombo = 5'000;
inline constexpr std::uint64_t kBonusLaneSet = 5'000;
inline constexpr std::uint64_t kBonusSwitch = 250;
inline constexpr int kBonusSwitchCap = 400;
inline constexpr std::uint64_t kMaxScore = 999'999'999'999ULL;
// Concept A (G5).
inline constexpr std::uint64_t kTaxiLetter = 1'000;
inline constexpr std::uint64_t kTaxiComplete = 25'000;
inline constexpr std::uint64_t kAceLetter = 5'000;
inline constexpr std::uint64_t kAceComplete = 50'000;  // Then 25,000 more each time.
inline constexpr std::uint64_t kGForce = 2'500;         // Each G.
inline constexpr std::uint64_t kGForceTop = 50'000;     // 5G.
inline constexpr std::uint64_t kFlapsLetter = 250;
inline constexpr std::uint64_t kFlapsComplete = 10'000;
inline constexpr std::uint64_t kDroneHit = 1'000;
inline constexpr std::uint64_t kBanditDown = 25'000;
inline constexpr std::uint64_t kCatShot = 5'000;
inline constexpr std::uint64_t kDeckDrain = 1'000;
inline constexpr std::uint64_t kPylon = 2'500;
inline constexpr std::uint64_t kPylonJackpotAdd = 25'000;  // To the next jackpot.
inline constexpr std::uint64_t kDogfightJackpot = 100'000;
inline constexpr std::uint64_t kWingsShot = 100'000;  // 2X of an Air Show shot.
}  // namespace points

// The numbers that set the pace of a game. Tuned against the rule rows of
// the acceptance suite (tests/AcceptanceMain.cpp).
namespace tuning {
// The turbo (SCRAMBLE) meter fills at this, then at this much more each
// time (150, 950, 1750). Build 4 (owner: multiball came too easily, games
// ran too long): at 60 and 200 more, concept A's three spinners and CAT
// SHOT filled the first meter in a median 44 s in 99 percent of games and
// there were two a game. Now the first is earned in most games after a
// minute and a half or so (C3a: at least 60 percent of games, under
// 120 s), and a second one is a long way off.
inline constexpr int kTurboMeterFirst = 150;
inline constexpr int kTurboMeterStep = 800;
inline constexpr int kTurboPerBumper = 1;
inline constexpr int kTurboPerSpin = 1;
inline constexpr int kTurboPerTarget = 5;
inline constexpr int kTurboExtraCredit = 15;
// Ramp shots that relight the Briefing room after a course, and after the
// third course of a game.
inline constexpr int kRampsForBriefing = 2;
inline constexpr int kRampsForBriefingLater = 3;
inline constexpr int kRampsForGraduation = 3;
// For the first bank of a game any three door hits open the Hangar: a hit
// on a door already marked marks the next one.
inline constexpr bool kFirstBankAnyThreeHits = false;
// For the first Academy multiball of a game the Hangar stays open after
// this many of its locks: 2 is three Hangar shots after one door bank, 1 is
// a second bank before the shot that starts it, 0 a bank for every shot.
// Later multiballs always need a bank for every shot. (At 2, two games in
// three had an Academy multiball; at 0, one in eight.)
inline constexpr int kFirstMultiballOpenLocks = 0;
// The lock is lit by this many completed bay-door banks (a CAT SHOT counts
// as one). G5: 3 (Squadron had been in 96.8% of games). Build 4: 6, for
// C3b (15 to 40 percent of games; at 3 it was 60 to 65, and with the
// build 4 geometry's longer balls 37 at 5).
inline constexpr int kBanksPerLock = 6;
inline constexpr int kJackpotsForSuper = 3;
// At FL100; the Altitude's ballSaveScale shortens it (2 s at FL500).
// Build 4: 10 s was the second longest lever on a game's length (with no
// saver at all the median game was 85 s shorter); quick drains are fewer
// now (the geometry), so a shorter saver gives back less. A ball cannot
// reach the drain in its first 2 or 3 s, so at FL500 it is all but gone.
inline constexpr double kBallSaveSeconds = 5.0;
inline constexpr double kExtraCreditSaveSeconds = 10.0;
// The grace that starts a multiball (a ball lost in it is given back).
// Build 4: 6 and 10 s before.
inline constexpr double kTurboGraceSeconds = 3.0;
inline constexpr double kAcademyGraceSeconds = 6.0;
inline constexpr double kGraduationGraceSeconds = 30.0;
inline constexpr double kComboSeconds = 4.0;
inline constexpr double kOverdriveSeconds = 20.0;
inline constexpr double kSuperSkillSeconds = 5.0;
// The sortie won that lights the extra ball (with the first five-shot combo
// chain of a game). Build 4: the fourth; it was the third, and with one
// extra ball in every second game a game ran some 80 s longer.
inline constexpr int kSortiesForExtraBall = 4;
// A circuit: the mouth crossed going up at this speed or more, then the top
// of the arch or a roll call lane by the same ball within this long.
inline constexpr float kCircuitMinSpeed = 900.0F;
inline constexpr double kCircuitSeconds = 2.5;
// Concept A (G5).
// Bandit armour: hits that knock the drone down, plus the Altitude's
// extraHits (3, 4, 4, 5, 6); the Air Show finale's drone takes this many.
inline constexpr int kDroneArmourBase = 3;
inline constexpr int kFinaleArmour = 9;
// The scramble meter: what a made CAT SHOT adds to it (two of them fill the
// first meter, as the concept's "CAT SHOT twice").
inline constexpr int kTurboPerCatShot = 30;
inline constexpr int kTurboPerDroneHit = 3;
// Ramp shots that light the Flight Deck's diverter.
inline constexpr int kRampsForDeck = 2;
// A second Mission scoop this soon after one that paid pays a quarter.
inline constexpr double kMissionRepeatSeconds = 20.0;
// Sorties qualified by their own shots: after this many sorties have been
// started in a round, each qualifier asks for twice as many.
inline constexpr int kSortiesBeforeHarder = 2;
// F-L-A-P-S letters time out at FL300 and above (Knobs::guardsUp), after
// this long times the Altitude's timerScale.
inline constexpr double kFlapsLetterSeconds = 20.0;
// The captive ball: a strike at least this fast is worth 2G.
inline constexpr float kGForceHardSpeed = 600.0F;
inline constexpr int kGForceForDogfight = 3;
inline constexpr int kGForceTop = 5;
}  // namespace tuning

// How a ball came to drain.
struct DrainInfo {
  // Within table::kEjectSaveSeconds of being returned by the Briefing room
  // or the Hangar: the short save after an eject applies.
  bool afterEject = false;
};

// What Game tells the rules about the balls, once a step, before the step's
// events. Together the four may never pass table::kMaxBalls.
struct TableStatus {
  int live = 1;    // On the table and not locked: free, held or on the plunger.
  int free = 0;    // Of those, the ones in play and not in a hold: on the playfield.
  int queued = 0;  // Asked for and not yet served.
  int locked = 0;  // In the Hangar's bays (until each has left).
};

// The seven major shots, from left to right.
enum class Shot : std::uint8_t {
  CircuitLeft,
  Runway,
  Hangar,
  Briefing,
  Turbine,
  Skyway,
  CircuitRight,
};
inline constexpr std::size_t kShotCount = 7;

// Where points came from, for the balance report.
enum class Feature : std::uint8_t {
  Slingshots,
  Bumpers,
  Spinner,
  TurboTargets,
  RollCall,
  ReturnLanes,  // W-I-N-G, right outlane, kickback.
  Ramps,
  Circuits,
  BayDoors,
  Hangar,
  Briefing,
  SkillShot,
  Combos,
  Course1,
  Course2,
  Course3,
  Course4,
  Course5,
  Course6,
  Jackpots,
  SuperJackpot,
  TurboBonus,
  ExtraCredit,
  ExtraBall,
  Graduation,
  Bonus,
};
inline constexpr std::size_t kFeatureCount = 26;
[[nodiscard]] std::string_view featureName(Feature feature) noexcept;

enum class LampState : std::uint8_t { Off, On, Blink, FastBlink };

// Concept A's names: Turbo is SCRAMBLE MULTIBALL (the scramble meter's second
// ball), Academy is SQUADRON MULTIBALL (two balls locked in the Hangar, the
// third starts it), Graduation is the AIR SHOW, Dogfight the DOGFIGHT
// sortie's second ball.
enum class Multiball : std::uint8_t { None, Turbo, Academy, Graduation, Dogfight };

// The end-of-ball bonus as it was last tallied.
struct BonusTally {
  std::uint64_t courses = 0;
  std::uint64_t locks = 0;
  std::uint64_t combos = 0;
  std::uint64_t lanes = 0;
  std::uint64_t switches = 0;
  int multiplier = 1;
  std::uint64_t total = 0;  // The sum times the multiplier: what was paid.
};

class Rules;
// Concept A's lamps (the ladders, the altimeter, F-L-A-P-S, the deck): what
// Rules::lampState answers for them, from the rules' public queries alone.
[[nodiscard]] LampState conceptLampState(const Rules& rules, table::LampId lamp) noexcept;

// The rules of the game: scoring, balls, sorties, multiball and messages.
// Concept A (docs/RULES.md): the code's "course" is a sortie, "Briefing" the
// Mission scoop, "circuit" a loop, "Turbine" the Afterburner lane, "turbo"
// the scramble meter, "Graduation" the Air Show.
// It knows nothing about physics. Game tells it what the balls did and how
// many there are, asks it what the table should do (doors, kickback, balls
// to launch, locks to let go), and the display asks it what to show.
//
// The game in short (docs/RULES.md is the player's version): three balls.
// The Briefing room starts one of six timed courses; passing them earns
// rank; all six light Graduation Day. The turbo meter (bumpers, spinner,
// turbo targets) launches a second ball. The three bay doors open the
// Hangar, which locks two balls and starts a three-ball multiball with the
// third. Shots made one after another are combos; the roll call lanes light
// overdrive, which multiplies the playfield.
class Rules {
 public:
  static constexpr int kBallsPerGame = 3;
  static constexpr int kLocksNeeded = 2;
  static constexpr int kMaxExtraBalls = 1;      // Awarded in a game.
  static constexpr int kMaxExtraBallsHeld = 1;  // Waiting to be played.
  static constexpr int kMaxBonusMultiplier = 5;
  static constexpr int kMaxOverdrive = 3;
  static constexpr int kMaxCombo = 5;
  // A drain this soon after the ball entered play is returned.
  static constexpr double kBallSaveSeconds = tuning::kBallSaveSeconds;
  // The saver's lamp blinks fast for its last seconds.
  static constexpr double kBallSaveWarningSeconds = 3.0;
  static constexpr double kMessageSeconds = 3.0;
  // A message that has others waiting behind it stays this long.
  static constexpr double kQueuedMessageSeconds = 0.9;
  // Tilt: each nudge adds one unit of heat, which cools at one unit per
  // kTiltCoolSeconds. Reaching kTiltLimit tilts the table for the rest of
  // the ball. The limit sits just under three so that three nudges inside
  // about a second tilt, while occasional nudges never do.
  static constexpr double kTiltLimit = 2.5;
  static constexpr double kTiltCoolSeconds = 2.5;
  // The doors come back up this long after the Hangar has returned a ball
  // with nothing to keep them down.
  static constexpr double kDoorRaiseSeconds = 0.5;
  // A ball that lights the kickback from the left outlane's own switch is
  // not the ball it saves: the kickback is armed this long afterwards.
  static constexpr double kKickbackArmSeconds = 1.5;

  enum class DrainResult : std::uint8_t { BallSaved, NextBall, ShootAgain, GameOver };
  // What the Hangar does with a ball that has entered it. Eject: returns it
  // after the usual hold. Lock: keeps it in a bay, in view (Game answers
  // with onBallLocked, or onLockRefused if it cannot). StartMultiball:
  // returns it and lets every locked ball go after it.
  enum class HoleResult : std::uint8_t { Eject, Lock, StartMultiball };
  // What the rules want done with the bay doors.
  enum class DoorCommand : std::uint8_t { None, Drop, Raise };
  // What the rules want done with the balls in the bays. Release: every
  // locked ball leaves, bay by bay, by the Hangar's exit.
  enum class LockCommand : std::uint8_t { None, Release };
  using DrainInfo = pinball::DrainInfo;

  explicit Rules(double stepSeconds) noexcept;

  // Begins a new game: ball one, score zero.
  void startGame() noexcept;

  // --- A game saved and resumed (core/Snapshot.hpp, core/GameSave.cpp) -------
  // Everything that carries the game on. The message showing and the sounds
  // of the step are left out.
  [[nodiscard]] save::RulesRecord record() const noexcept;
  // Puts a recorded game back, field for field; no message shows. The
  // record must be save::valid() (decode() makes sure of it).
  void restore(const save::RulesRecord& record) noexcept;

  // --- What the table tells the rules ---------------------------------------
  // The balls, once a step, before the step's events.
  void setTable(const TableStatus& status) noexcept;
  // A flipper button went down. They move the lit lanes (and the skill
  // shot's lane) one place left or right.
  void onFlipper(bool right) noexcept;

  // What a ball did. Indices are into the TableLayout arrays; out of range
  // values are ignored. ball is the ball's slot. Nothing scores once the
  // game is over or while the table is tilted.
  void onBumper(std::size_t index) noexcept;
  void onSlingshot(std::size_t index) noexcept;
  void onTarget(std::size_t index) noexcept;
  void onDropTarget(std::size_t index) noexcept;
  // Revision 3, phase 1 stubs. The training drone was hit: returns true when
  // that hit knocks it down. A stand-up (T-A-X-I 0 to 3) was hit at a speed.
  // The captive ball reached its switch (the G-meter), moving at a speed.
  bool onDrone() noexcept;
  void onStandup(std::size_t index, float speed) noexcept;
  void onCaptiveBall(float speed) noexcept;
  int droneHits() const noexcept { return droneHits_; }
  // Hits that knock the drone down now (the Altitude adds armour; the Air
  // Show finale's drone has its own).
  int droneArmour() const noexcept;
  // --- Concept A --------------------------------------------------------------
  // The Skyway's diverter sends its next ball to the Flight Deck: lit by
  // kRampsForDeck ramps, by the super skill shot's window and all through
  // a Scramble multiball; or always or never when forced for measuring
  // (setDeckPolicy: 0 rules, 1 always, 2 never).
  bool deckLit() const noexcept {
    return deckPolicy_ == 1 ||
           (deckPolicy_ == 0 && !gameOver_ &&
            (deckLit_ || superSkillSteps_ > 0 || turboMultiball_));
  }
  void setDeckPolicy(int policy) noexcept { deckPolicy_ = policy < 0 || policy > 2 ? 0 : policy; }
  // The pylon is wanted up: during a sortie, Wings Ceremony or a multiball
  // (a hit adds time to the sortie or value to the next jackpot), or forced
  // for measuring (setPylonPolicy: 0 rules, 1 always up, 2 never).
  bool pylonWanted() const noexcept {
    return pylonPolicy_ == 1 ||
           (pylonPolicy_ == 0 && !gameOver_ &&
            (multiballRunning() || courseRunning() || wingsRunning()));
  }
  void setPylonPolicy(int policy) noexcept { pylonPolicy_ = policy < 0 || policy > 2 ? 0 : policy; }
  void onPylon() noexcept;
  // F-L-A-P-S: letters lit this ball.
  bool flapLit(std::size_t letter) const noexcept {
    return letter < flapsLit_.size() && flapsLit_[letter];
  }
  // T-A-X-I (stand-ups 0 to 3) and the deck's A-C-E (stand-ups 4 to 6).
  bool taxiLit(std::size_t letter) const noexcept {
    return letter < taxiLit_.size() && taxiLit_[letter];
  }
  bool aceLit(std::size_t letter) const noexcept {
    return letter < aceLit_.size() && aceLit_[letter];
  }
  // A-C-E has been spelt (one of the Air Show's requirements).
  bool aceDone() const noexcept { return aceDone_; }
  // The G-meter: 0 to tuning::kGForceTop.
  int gForce() const noexcept { return gForce_; }
  // A sortie's qualifier has been met: the Mission starts it.
  bool courseQualified(std::size_t index) const noexcept {
    return index < kCourseCount && ready_[index];
  }
  // Qualifying shots still needed for a sortie (0 once qualified).
  int qualifyRemaining(std::size_t index) const noexcept;
  // Wings Ceremony (the mini-wizard: every sortie started).
  bool wingsLit() const noexcept;
  bool wingsRunning() const noexcept { return wingsSteps_ > 0 && !gameOver_; }
  double wingsSecondsLeft() const noexcept { return secondsOf(wingsSteps_); }
  // The Air Show's finale: the Bandit is down and the Hangar is lit.
  bool finaleHangarLit() const noexcept {
    return gradStage_ == GradStage::Commencement && finaleBanditDown_;
  }
  // DOGFIGHT: a drone hit has lit the Hangar's dogfight jackpot.
  bool dogfightJackpotLit() const noexcept;
  void onRollover(std::size_t index, std::size_t ball = 0) noexcept;
  // A ball was taken by a hole (Game tells it from the physics state, once
  // per capture). The answer matters for the Hangar only; any other hole
  // returns its ball whatever is said.
  HoleResult onHole(std::size_t index, std::size_t ball = 0) noexcept;
  // A hole returned a ball to the table.
  void onEject(std::size_t index) noexcept;
  // A ball crossed a sensor line (table::kSensors). The spinner's line is
  // also counted out as spins.
  void onSensor(std::size_t index, int direction, float speed, std::size_t ball = 0) noexcept;
  // The spinner turned once.
  void onSpin() noexcept;
  // The kickback took a ball and is spent.
  void onKickback() noexcept;
  // The kickback has set its ball down on the table again. While it carries
  // one its lamp flashes.
  void onKickbackReturned() noexcept;
  // A ball was locked in a bay (0 or 1). served: no other ball was in play,
  // so a new one has been put on the plunger for the player.
  void onBallLocked(std::size_t bay, bool served) noexcept;
  // The Hangar was told to lock a ball (HoleResult::Lock) and could not:
  // both bays are taken. The ball is returned like any other.
  void onLockRefused() noexcept;
  // A locked ball has left its bay and is back on the table.
  void onLockReleased(std::size_t bay) noexcept;
  // The bay doors dropped, or came back up.
  void onDoorBank(bool up) noexcept;
  // A ball drained while others played on. Returns whether it is owed back
  // (Game then serves and launches another).
  bool onBallLost(const DrainInfo& info) noexcept;
  // A launched ball has left the lane and entered play.
  void onBallInPlay() noexcept;
  // The ball is back on the plunger without having drained (Game's fail-safe
  // for a lost ball). It is out of play until launched again: nudges stop
  // counting, and a tilt is cleared so that the plunger works. Nothing is
  // scored or forfeited and the ball number stays.
  void onBallReturned() noexcept;
  // The last ball on the table went down the drain. Says what happens next;
  // whatever it is, Game puts a ball on the plunger.
  DrainResult onDrain(const DrainInfo& info = {}) noexcept;
  // The player shoved the table. Returns true if the shove should move the
  // ball: false once tilted or when the game is over.
  bool onNudge() noexcept;
  // Once per simulation step. allBallsHeld: every ball in play is in a
  // timed hold (a hole, a ramp's rail, the kickback), none free or waiting
  // on the plunger; overdrive's clock stands still for it.
  void tick(bool allBallsHeld = false) noexcept;

  // --- What the rules want of the table. Game asks every step. ---------------
  // The command is given once: asking clears it.
  DoorCommand takeDoorCommand() noexcept;
  // Whether the kickback should fire for the next ball in its pocket.
  bool kickbackLit() const noexcept {
    return kickbackLit_ && kickbackArmSteps_ == 0 && !gameOver_ && !tilted_;
  }
  // Balls to launch from the lane without the player. Asking clears it.
  // Game asks for each one in turn and reports each it cannot have (the
  // table holds three already) with onBallRefused, in the same step: the
  // ones not refused by the next setTable() are taken as served. A full
  // turbo meter learns this way whether it is TURBO MULTIBALL or TURBO
  // BONUS.
  int takeBallRequests() noexcept;
  void onBallRefused() noexcept;
  // Of the balls taken and not yet answered, the ones a full turbo meter
  // asked for: the only requests the table may refuse. (Any other is made
  // only when there is room.)
  int turboBallsAsked() const noexcept { return turboRequestsInFlight_; }
  // What to do with the locked balls. The command is given once: asking
  // clears it.
  LockCommand takeLockCommand() noexcept;

  // --- For the bench ---------------------------------------------------------
  // Lights the kickback, or puts it out.
  void setKickbackLit(bool lit) noexcept { kickbackLit_ = lit; }
  // One ball at a time: with this off the Hangar never locks, a full turbo
  // meter pays its bonus and Graduation Day cannot start. For measuring the
  // table itself with a single ball.
  void setMultiballEnabled(bool enabled) noexcept { multiballEnabled_ = enabled; }
  // With this off no drained ball is given back by the ball saver or a
  // multiball's grace (the short save after an eject stays). For measuring
  // how balls leave the table.
  void setBallSaveEnabled(bool enabled) noexcept { ballSaveEnabled_ = enabled; }
  // Completed bay-door banks that light the lock (tuning::kBanksPerLock in
  // play): 1 for tests and benches of the bank and the lock themselves.
  void setBanksPerLock(int banks) noexcept { banksPerLock_ = std::clamp(banks, 1, tuning::kBanksPerLock); }
  // The Altitude never below this level (0 to progression::kTopLevel), now
  // and at every new game: for measuring each level's table with the bots,
  // and for the tools' stills.
  void setAltitudeFloor(int level) noexcept { altitude_.setFloor(level); }
  // With this off the Altitude stays at its floor whatever is done: for
  // testing a rule at one level.
  void setProgressionEnabled(bool enabled) noexcept { progressionEnabled_ = enabled; }

  // --- What to show ----------------------------------------------------------
  std::uint64_t score() const noexcept { return score_; }
  int ball() const noexcept { return ball_; }
  bool gameOver() const noexcept { return gameOver_; }
  // Tilted: the controls are dead and nothing scores until the ball drains.
  bool tilted() const noexcept { return tilted_; }
  // Tilt heat as a fraction of the limit, 0 to 1. Drives a warning light.
  double tiltWarning() const noexcept { return tiltHeat_ / kTiltLimit; }
  // A drain now would be returned by the ball saver or a multiball's grace.
  bool ballSaveActive() const noexcept {
    return !gameOver_ && !tilted_ && ballSaveEnabled_ && (saverSteps_ > 0 || graceSteps_ > 0);
  }
  double ballSaveSecondsLeft() const noexcept { return secondsOf(saverSteps_); }
  // Between entering play and draining (or being returned to the plunger).
  bool ballInPlay() const noexcept { return ballInPlay_; }
  // Index into the rank names (core/Courses.hpp), 0 to kRankCount - 1.
  std::size_t rank() const noexcept { return rank_; }

  // Skill shot: offered while a ball waits for the player's plunge.
  bool skillShotOffered() const noexcept { return skillOffered_ && !gameOver_; }
  // The roll call lane that blinks for it, 0 to 2.
  std::size_t skillShotLane() const noexcept { return skillLane_; }
  bool superSkillShotLit() const noexcept { return superSkillSteps_ > 0; }

  // Lanes and targets.
  bool rollCallLit(std::size_t lane) const noexcept { return lane < 3 && rollCallLit_[lane]; }
  // The letters W, I, N, G: 0 to 3, left to right.
  bool wingLit(std::size_t letter) const noexcept { return letter < 4 && wingLit_[letter]; }
  bool turboTargetLit(std::size_t index) const noexcept {
    return index < turboTargetLit_.size() && turboTargetLit_[index];
  }
  // The kickback's lamp (kickbackLit() is whether it would fire this step).
  bool kickbackLamp() const noexcept { return kickbackLit_ && !gameOver_; }
  // The kickback is carrying a ball back to the table.
  bool kickbackFiring() const noexcept { return kickbackRides_ > 0 && !gameOver_; }

  // Bay doors and the lock.
  bool doorMarked(std::size_t index) const noexcept {
    return index < doorMarked_.size() && doorMarked_[index];
  }
  // The Hangar would lock a ball now (or, with two locked, start multiball).
  bool lockLit() const noexcept;
  int locksHeld() const noexcept { return locksHeld_; }
  static constexpr int locksNeeded() noexcept { return kLocksNeeded; }

  // Turbo meter.
  int turboMeter() const noexcept { return turboMeter_; }
  int turboGoal() const noexcept { return turboGoal_; }
  double turboFraction() const noexcept {
    return static_cast<double>(turboMeter_) / static_cast<double>(turboGoal_);
  }

  // Multiball.
  Multiball multiball() const noexcept;
  // Balls in the game that are not locked: on the table or about to be.
  int ballsLive() const noexcept;
  // What the next jackpot pays, before overdrive.
  std::uint64_t jackpotValue() const noexcept;
  bool jackpotLit(Shot shot) const noexcept;
  bool multiballJackpotLit() const noexcept;
  bool superJackpotLit() const noexcept { return superLit_; }
  double graceSecondsLeft() const noexcept { return secondsOf(graceSteps_); }

  // Combos: how many shots the chain has, 0 with no chain running, to 5.
  int comboLevel() const noexcept { return comboSteps_ > 0 ? comboChain_ : 0; }

  // Overdrive: the playfield multiplier, 1 to 3.
  int overdrive() const noexcept { return overdrive_; }
  bool overdriveLit() const noexcept { return overdriveLit_; }
  double overdriveSecondsLeft() const noexcept { return secondsOf(overdriveSteps_); }

  // Courses. A running course's index (CourseId), or kCourseCount for none.
  std::size_t course() const noexcept { return course_; }
  bool courseRunning() const noexcept { return course_ < kCourseCount; }
  bool coursePassed(std::size_t index) const noexcept {
    return index < kCourseCount && coursePassed_[index];
  }
  int coursesPassed() const noexcept;
  // The course the Briefing room would start now (its lamp blinks).
  std::size_t courseOffered() const noexcept { return courseBlink_; }
  // The Briefing room is lit to start a course.
  bool briefingLit() const noexcept;
  // Ramp shots still needed to light it again; 0 when it is lit.
  int rampsForBriefing() const noexcept;
  // The name for the course window: the running course, GRADUATION DAY, or
  // nothing.
  std::string_view courseName() const noexcept;
  // The goal line for the course window. Never empty while a game runs.
  std::string_view goalText() const noexcept;
  // How many of the goal are still to go; 0 when there is no count to show.
  int goalRemaining() const noexcept;
  double courseSecondsLeft() const noexcept { return secondsOf(courseSteps_); }
  // TURBINE THEORY's pass award as it stands; 0 for any other course.
  std::uint64_t hurryUpValue() const noexcept;
  // NAVIGATION's lit shot; meaningful only while that course runs.
  Shot navigationShot() const noexcept { return navShot_; }

  // Graduation Day.
  bool graduationLit() const noexcept;
  bool graduationRunning() const noexcept { return gradStage_ != GradStage::None; }
  // Exam shots still to make: 7 to 0.
  int examShotsLeft() const noexcept;
  bool examShotMade(Shot shot) const noexcept { return examMade_[std::to_underlying(shot)]; }
  // Times Graduation Day has been completed in this game.
  int graduations() const noexcept { return graduations_; }

  // Progression (core/Progression.hpp): the Altitude level, 0 (FL100) to
  // progression::kTopLevel (FL500). It climbs one level for each course
  // passed and to the top when Graduation Day is completed, and never falls
  // within a game. What the table is to do at it: altitudeKnobs(). These
  // rules read none of the knobs: the level drives the light show, and the
  // table layer applies its own knobs (devices, timers, guards) as it is
  // built, so this table plays exactly as tuned at every level.
  int altitude() const noexcept { return altitude_.level(); }
  int flightLevel() const noexcept { return progression::flightLevel(altitude_.level()); }
  const progression::Knobs& altitudeKnobs() const noexcept { return altitude_.knobs(); }

  // Awards waiting at the Briefing room.
  bool extraBallLit() const noexcept { return extraBallsLit_ > 0; }
  bool extraCreditLit() const noexcept { return extraCreditLit_; }
  // Extra balls waiting to be played.
  int extraBalls() const noexcept { return extraBallsHeld_; }

  // End-of-ball bonus: the multiplier now, and the last tally.
  int bonusMultiplier() const noexcept { return bonusMultiplier_; }
  const BonusTally& bonusTally() const noexcept { return bonusTally_; }
  // What the bonus would be if the ball ended now, before the multiplier.
  std::uint64_t bonusSoFar() const noexcept;

  // What a lamp does (table::kLamps).
  LampState lampState(table::LampId lamp) const noexcept;
  // The lamp on a bay door's face (table::kDropTargets order): lit once the
  // door is marked; the doors still to hit blink while HANGAR SAFETY asks
  // for them.
  LampState doorLampState(std::size_t door) const noexcept;

  // The ramp RAMP RUNS wants next (Runway or Skyway); meaningful only while
  // it runs.
  Shot rampRunsShot() const noexcept { return navShot_; }

  // Points earned from each feature this game.
  std::uint64_t scoreFrom(Feature feature) const noexcept {
    return featureScore_[std::to_underlying(feature)];
  }
  // Counts for the balance report, this game.
  int turboMultiballs() const noexcept { return turboMultiballs_; }
  int academyMultiballs() const noexcept { return academyMultiballs_; }
  int coursesStarted() const noexcept { return coursesStarted_; }
  int wingsCeremonies() const noexcept { return wingsCeremonies_; }
  int jackpotsCollected() const noexcept { return jackpotsCollected_; }

  // Sounds the rules asked for since the last call. Calling it clears them.
  SoundSet takeSounds() noexcept {
    const SoundSet sounds = sounds_;
    sounds_ = 0;
    return sounds;
  }

  // Text for the message display. Empty when there is nothing to say.
  std::string_view message() const noexcept { return message_.view(); }
  // What it says once the last ball has drained. It names no key: how a new
  // game is started depends on the device, so the platform adds that.
  static constexpr display::Message kGameOverMessage{"GAME OVER"};

 private:
  enum class GradStage : std::uint8_t { None, Exam, Commencement, VictoryLaps };
  static constexpr std::size_t kNoCourse = kCourseCount;
  static constexpr std::uint8_t kNoShot = 0xFF;

  void award(std::uint64_t points, Feature feature, bool timesOverdrive = true) noexcept;
  // Every message is checked against the display when it is compiled. say
  // shows it now, in place of anything showing or waiting; sayThen shows it
  // after what is showing and waiting.
  void say(const display::Text& text) noexcept;
  void sayThen(const display::Text& text) noexcept;
  // After a message said in this same step, otherwise now: for the lesser
  // of two things one shot did.
  void sayAlso(const display::Text& text) noexcept;
  void cue(Sound sound) noexcept { sounds_ |= soundBit(sound); }
  bool dead() const noexcept { return gameOver_ || tilted_; }
  std::uint32_t stepsFor(double seconds) const noexcept;
  double secondsOf(std::uint32_t steps) const noexcept {
    return static_cast<double>(steps) * stepSeconds_;
  }
  std::uint64_t nextRandom() noexcept;

  // A ball is on the plunger for the player.
  void offerSkillShot() noexcept;
  // What every new ball starts with and without.
  void beginBall() noexcept;
  // Any switch closed.
  void noteSwitch() noexcept;
  void rotateLanes(bool right) noexcept;
  void addTurbo(int amount) noexcept;
  // One more live ball, but never past the table's three in all.
  void addLiveBall() noexcept;
  void turboFull() noexcept;
  // The table's answer to a full meter's ball.
  void turboBallServed() noexcept;
  void turboBallRefused() noexcept;
  void lightOverdrive() noexcept;
  void startOverdrive() noexcept;
  void lightKickback(bool fromLeftOutlane) noexcept;
  void addBonusMultiplier() noexcept;
  void lightExtraBall() noexcept;
  void collectExtraBall() noexcept;
  void collectExtraCredit() noexcept;

  // A major shot was made: courses, Graduation Day and jackpots hear of it.
  void majorShot(Shot shot) noexcept;
  // A flow shot was made: the combo chain.
  void flowShot(Shot shot) noexcept;
  void rampMade(Shot shot) noexcept;
  // Progression: up this many Altitude levels, said on the display.
  void climb(int levels) noexcept;
  void circuitMade(Shot shot) noexcept;
  void jackpot() noexcept;

  // Balls the game has or is about to have, locked ones included.
  int ballsInGame() const noexcept;
  bool multiballRunning() const noexcept { return multiball() != Multiball::None; }
  void endMultiball(bool announce) noexcept;
  void startGraduation() noexcept;
  void endGraduation() noexcept;

  std::size_t nextUnpassed(std::size_t from) const noexcept;
  bool allCoursesPassed() const noexcept;
  void startCourse() noexcept;
  void courseStep(CourseId id) noexcept;
  void passCourse() noexcept;
  void failCourse() noexcept;
  void courseOver() noexcept;
  void hopNavigation() noexcept;
  // Concept A (G5).
  void qualifyCourse(CourseId id, int amount = 1) noexcept;
  int qualifyNeeded(std::size_t index) const noexcept;
  bool airShowReady() const noexcept;
  void checkAirShow() noexcept;
  void startWings() noexcept;
  void endWings() noexcept;
  void banditDown() noexcept;
  // A bay-door bank completed (or a CAT SHOT): toward lighting the lock.
  void addBank() noexcept;
  void loopMade(Shot shot) noexcept;
  std::uint32_t courseStepsFor(double seconds) const noexcept;
  bool navigable(Shot shot) const noexcept;

  // Whether the rules want the bay doors down now.
  bool doorsWantedDown() const noexcept;
  void markAllDoors() noexcept;
  void payBonus() noexcept;
  void clearModes() noexcept;

  double stepSeconds_;
  std::uint64_t score_ = 0;
  std::array<std::uint64_t, kFeatureCount> featureScore_{};
  int ball_ = 1;
  bool gameOver_ = false;
  bool tilted_ = false;
  double tiltHeat_ = 0.0;
  bool ballInPlay_ = false;
  std::size_t rank_ = 0;
  TableStatus status_{};
  // Ball requests not yet taken by Game, and taken but not yet in a status;
  // of each, how many a full turbo meter made.
  int ballRequests_ = 0;
  int requestsInFlight_ = 0;
  int turboRequests_ = 0;
  int turboRequestsInFlight_ = 0;
  LockCommand lockCommand_ = LockCommand::None;
  bool multiballEnabled_ = true;
  bool ballSaveEnabled_ = true;
  int droneHits_ = 0;

  // Ball saver, grace, extra balls.
  // The ball on the plunger has not had its saver yet: it starts when the
  // ball enters play.
  bool saverArmable_ = false;
  std::uint32_t saverSteps_ = 0;
  std::uint32_t graceSteps_ = 0;
  int extraBallsLit_ = 0;
  int extraBallsHeld_ = 0;
  int extraBallsAwarded_ = 0;

  // Skill shot.
  bool skillOffered_ = false;
  std::size_t skillLane_ = 1;
  std::uint32_t superSkillSteps_ = 0;

  // Lanes, targets, kickback.
  std::array<bool, 3> rollCallLit_{};
  std::array<bool, 4> wingLit_{};
  std::array<bool, table::kTargets.size()> turboTargetLit_{};
  bool kickbackLit_ = true;
  std::uint32_t kickbackArmSteps_ = 0;
  // Balls the kickback is carrying.
  int kickbackRides_ = 0;
  bool extraCreditLit_ = false;

  // Turbo meter.
  int turboMeter_ = 0;
  int turboGoal_ = tuning::kTurboMeterFirst;

  // Bay doors and lock.
  std::array<bool, table::kDropTargets.size()> doorMarked_{};
  // The bank is down because its three doors were marked.
  bool doorsOpen_ = false;
  // The first bank of the game has not been opened yet.
  bool firstBank_ = true;
  // The last command given: the doors are, or are about to be, down.
  bool doorsDown_ = false;
  DoorCommand doorCommand_ = DoorCommand::None;
  std::uint32_t doorRaiseSteps_ = 0;
  // Balls the Hangar has taken and not yet returned (locked ones aside).
  int hangarHolding_ = 0;
  int locksHeld_ = 0;
  // Which bays hold a ball, for their lamps: the bays need not fill or
  // empty in the order of the count.
  std::array<bool, kLocksNeeded> bayFull_{};
  // Locked balls told to go and not yet out.
  int releasesPending_ = 0;

  // Multiball.
  bool turboMultiball_ = false;
  bool academyMultiball_ = false;
  std::size_t jackpotIndex_ = 0;
  int jackpotsTowardSuper_ = 0;
  bool superLit_ = false;
  int turboMultiballs_ = 0;
  int academyMultiballs_ = 0;
  int jackpotsCollected_ = 0;

  // Combos.
  std::uint8_t comboShot_ = kNoShot;
  int comboChain_ = 0;
  std::uint32_t comboSteps_ = 0;
  bool fiveComboMade_ = false;

  // Overdrive.
  bool overdriveLit_ = false;
  int overdrive_ = 1;
  std::uint32_t overdriveSteps_ = 0;

  // Circuits: for each ball, the side whose mouth it went up (0 left, 1
  // right) and the steps it has left to finish.
  struct CircuitTry {
    std::uint8_t side = 0;
    std::uint32_t steps = 0;
  };
  std::array<CircuitTry, table::kMaxBalls> circuits_{};

  // Courses.
  std::array<bool, kCourseCount> coursePassed_{};
  std::size_t course_ = kNoCourse;
  std::size_t courseBlink_ = 0;
  bool courseLit_ = true;
  int rampsNeeded_ = 0;
  int coursesEnded_ = 0;
  int coursesStarted_ = 0;
  // Passes in this game, every round counted (for the bonus).
  int coursePasses_ = 0;
  std::uint32_t courseSteps_ = 0;
  std::uint32_t courseElapsedSteps_ = 0;
  int courseProgress_ = 0;
  bool courseSecondPart_ = false;  // HANGAR SAFETY: the doors are down.
  Shot navShot_ = Shot::CircuitLeft;
  std::uint32_t navSteps_ = 0;

  // Graduation Day.
  GradStage gradStage_ = GradStage::None;
  bool gradLit_ = false;
  int gradRampsNeeded_ = 0;
  std::array<bool, kShotCount> examMade_{};
  int graduations_ = 0;
  bool commencementThisTime_ = false;
  progression::Altitude altitude_;
  bool progressionEnabled_ = true;

  // Bonus, for the ball in play.
  bool briefingVisited_ = false;
  int combosThisBall_ = 0;
  int laneSetsThisBall_ = 0;
  int switchesThisBall_ = 0;
  int bonusMultiplier_ = 1;
  BonusTally bonusTally_{};

  // The display: what shows now and what waits behind it.
  static constexpr std::size_t kMessageQueue = 8;
  display::Text message_{};
  std::uint32_t messageSteps_ = 0;
  bool messageFresh_ = false;  // Said since the last step.
  std::array<display::Text, kMessageQueue> waiting_{};
  std::size_t waitingCount_ = 0;

  // Concept A (G1 stubs).
  bool deckLit_ = false;
  int deckPolicy_ = 0;
  int pylonPolicy_ = 0;
  std::array<bool, 5> flapsLit_{};

  // Concept A (G5).
  std::array<bool, 4> taxiLit_{};
  std::array<bool, 3> aceLit_{};
  bool aceDone_ = false;
  int aceSets_ = 0;
  int gForce_ = 0;
  int deckRamps_ = 0;
  // The ball (slot) on the CAT SHOT's ride: the Hangar locks it.
  std::uint8_t catBall_ = 0xFF;
  std::uint32_t flapsSteps_ = 0;
  std::uint32_t missionRepeatSteps_ = 0;
  std::array<int, kCourseCount> qualify_{};
  std::array<bool, kCourseCount> ready_{};
  std::array<bool, kCourseCount> courseTried_{};
  std::uint8_t lastLoop_ = kNoShot;
  bool dogfightMultiball_ = false;
  std::uint32_t wingsSteps_ = 0;
  bool wingsDone_ = false;
  int wingsCeremonies_ = 0;
  bool finaleBanditDown_ = false;
  std::uint64_t jackpotAdd_ = 0;
  int banks_ = 0;
  int banksPerLock_ = levers::lever(levers::Lever::BanksPerLock, tuning::kBanksPerLock);

  // The rules' own source of chance: the same events give the same game.
  std::uint64_t random_ = 0xD1B54A32D192ED03ULL;
  SoundSet sounds_ = 0;
};

}  // namespace pinball
