// Voltage Fang Festival, "Build the Monster Band". The rules and numbers are
// the design's, version 4.8 (layout.json "rules", design.md). What 4.8 changed
// is read from the table's copy of the rules, with the same numbers as fallback.
#include "core/pack/scripts/VoltageFang.hpp"

#include <algorithm>
#include <array>
#include <bit>
#include <cmath>
#include <cstddef>
#include <cstdint>
#include <string>
#include <string_view>

#include "core/pack/Archive.hpp"
#include "core/pack/PackGame.hpp"

namespace pinball::pack {

namespace {

// The bandmates to recruit. Sparks and his drums are there from the start.
enum Mate : std::size_t { Bass, Guitar, Vocals, kMates };
constexpr std::array<const char*, kMates> kStems{"bass", "guitar", "lead"};
constexpr std::array<const char*, kMates> kRecruitMoments{
    "mode_start:band_bass", "mode_start:band_guitar", "mode_start:band_vocals"};
constexpr std::array<const char*, kMates> kMateNames{"BASS", "GUITAR", "VOCALS"};
// The bandmate goals, as the design's sharedPlaceholderBindings words them.
constexpr std::array<const char*, kMates> kMateGoals{"A-M-P -> BASS", "GUITAR RAMP", "KAIJU MOUTH"};
constexpr const char* kSong = "main";
constexpr float kStemFade = 0.22F;  // rules.musicLayers.beatQuantizedFadeMs
// Two beats at 148 a minute: audio.json fadeOutBeats.
constexpr float kStemFadeOut = 0.81F;
constexpr std::int64_t kRecruitPoints = 1'000'000;
// The longest of the recruits' and the skill shot's spoken lines, so that the
// next one does not cut it off.
constexpr double kLineSeconds = 2.0;

// The 3X spotlight's stations, in the order it goes round them.
enum Station : int { NoStation = -1, Drums = 0, BassRamp, GuitarRamp, KaijuVinyl, kStations };
constexpr std::array<const char*, kStations> kStationNames{"DRUMS", "BASS RAMP", "GUITAR RAMP",
                                                           "KAIJU+VINYL"};
constexpr std::array<const char*, kStations> kStationShort{"DRUMS", "BASS", "GUITR", "KAIJU"};
// The finale's spotlight goes round these.
enum Spot : int { NoSpot = -1, SpotGuitar = 0, SpotCrowd, SpotKaiju, SpotSnare, SpotPick, kSpots };
constexpr std::array<const char*, kSpots> kSpotNames{"GUITAR RAMP", "CROWD RAMP", "KAIJU", "DRUMS",
                                                     "PICK"};

enum Shot : int { NoShot = -1, ShotCrowd, ShotGuitar, ShotKaiju, ShotLeftSpin, ShotVinyl, ShotVuk };

constexpr std::array<const char*, 3> kRok{"drop_rok_r", "drop_rok_o", "drop_rok_k"};
constexpr std::array<const char*, 3> kAmp{"target_amp_a", "target_amp_m", "target_amp_p"};
constexpr std::array<const char*, 3> kSolo{"target_solo_1", "target_solo_2", "target_solo_3"};
constexpr std::array<const char*, 2> kSpeakers{"target_speaker_hi", "target_speaker_sub"};
constexpr std::array<const char*, 3> kArch{"roll_amp_skill_1", "roll_amp_skill_2",
                                           "roll_amp_skill_3"};
constexpr std::array<const char*, 3> kStage{"roll_stage_1", "roll_stage_2", "roll_stage_3"};
constexpr std::array<const char*, 3> kLower{"roll_left_outlane", "roll_left_inlane",
                                            "roll_right_inlane"};
constexpr std::array<const char*, 2> kSpinners{"spinner_left_lightning", "spinner_vinyl_record"};
constexpr std::array<const char*, 2> kCheering{"char_blue_guitarist", "char_yellow_drummer"};

constexpr const char* kPyro = "rising_pyro_riser";
constexpr const char* kPost = "post_encore_save";
constexpr const char* kDiverter = "diverter_stage_right";
constexpr const char* kKickback = "kickback_amp_left";
constexpr const char* kMouth = "hole_kaiju_mouth";
constexpr const char* kVuk = "hole_stage_vuk";
constexpr double kHoldSlack = 1e-4;  // The draw is summed step by step.
constexpr Vec2 kKickbackAt{64.0F, 848.0F};
constexpr float kKickbackSpeed = 1160.0F;

// rules.points
constexpr std::int64_t kBumper = 50'000;
constexpr std::int64_t kSling = 18'000;
constexpr std::int64_t kDrop = 60'000;
constexpr std::int64_t kRokBank = 500'000;
constexpr std::int64_t kAmpEach = 35'000;
constexpr std::int64_t kAmpBank = 600'000;
constexpr std::int64_t kSoloEach = 35'000;
constexpr std::int64_t kSoloBank = 650'000;
constexpr std::int64_t kSpeakerEach = 40'000;
constexpr std::int64_t kSpeakerPair = 700'000;
constexpr std::int64_t kRollover = 25'000;
constexpr std::int64_t kStageSet = 400'000;
constexpr std::int64_t kHalfTurn = 6'000;
constexpr std::int64_t kCaptive = 125'000;
constexpr std::int64_t kRamp = 200'000;
constexpr std::int64_t kMouthShot = 180'000;
constexpr std::int64_t kVukShot = 120'000;
constexpr std::int64_t kScoop = 150'000;

constexpr std::array<int, 5> kGroove{1, 2, 4, 6, 8};
constexpr int kDrumHitsPerStep = 4;
constexpr std::int64_t kSpotTimes = 3;
constexpr std::int64_t kCombinedCap = 16;  // maxCombinedPlayfieldMultiplier
constexpr std::array<int, 6> kBonusTimes{1, 2, 3, 4, 6, 8};
constexpr std::array<std::int64_t, 4> kCombo{400'000, 900'000, 1'800'000, 3'000'000};
constexpr double kComboSeconds = 3.6;
constexpr double kSubwaySeconds = 2.5;
constexpr std::array<std::int64_t, 4> kSoloPoints{5'000'000, 6'500'000, 8'000'000, 10'000'000};
constexpr std::array<const char*, 4> kSoloMoments{"jackpot:solo_drums", "jackpot:solo_bass",
                                                  "jackpot:solo_guitar", "jackpot:solo_vocals"};
constexpr int kDrumSoloHits = 4;
constexpr std::int64_t kBandSuper = 20'000'000;
constexpr std::int64_t kBandSuperStep = 5'000'000;
constexpr std::int64_t kPyroBase = 1'500'000;
constexpr std::int64_t kPyroCharge = 300'000;
constexpr std::int64_t kPyroMax = 15'000'000;
constexpr std::int64_t kPyroAlert = 3'000'000;  // Five shots' charge.
constexpr double kPyroSave = 10.0;
constexpr std::array<std::int64_t, 4> kFinaleJackpots{6'000'000, 10'000'000, 16'000'000,
                                                      25'000'000};
constexpr std::int64_t kFinaleSwitch = 150'000;
constexpr double kFinaleSeconds = 45.0;
constexpr double kSpotSeconds = 8.0;
constexpr double kDuelSeconds = 24.0;
constexpr double kDuelDrain = 6.0;
constexpr std::int64_t kDuelWin = 5'000'000;
constexpr std::int64_t kDuelSurvive = 3'000'000;
constexpr double kChantSeconds = 3.24;
constexpr double kEncoreSeconds = 15.0;
constexpr double kEncoreSave = 8.0;
constexpr std::int64_t kOvation = 4'500'000;
constexpr std::int64_t kReserve = 3'500'000;
constexpr std::int64_t kGold = 950'000;
constexpr std::int64_t kOverdrive = 1'750'000;
constexpr std::int64_t kOverdriveFull = 2'500'000;
constexpr std::int64_t kChord = 550'000;
constexpr double kHypeIdle = 5.0;
constexpr double kHypeDecay = 2.0;
constexpr double kHypeAfterDrain = 15.0;  // resetsOnBallDrain's floor.
// Recruits since the pyro rose, before it ever has: the first one raises it.
constexpr int kNeverRisen = 100;
constexpr double kStrobeSkill = 15.0;
constexpr double kStrobeRider = 18.0;
constexpr double kStrobeMax = 24.0;

enum Perk : int { InstantBandmate, AmpStrobe, PyroRig, ShieldGroove, CrowdSurf, kPerks };
constexpr std::array<const char*, kPerks> kPerkNames{
    "INSTANT BANDMATE", "AMP STROBE 2X", "PYRO BANK +1.5M", "SHIELD + GROOVE", "CROWD SURF 2.0M"};
constexpr std::array<std::int64_t, kPerks> kPerkPoints{1'000'000, 750'000, 600'000, 750'000,
                                                       2'000'000};

// Where a name is among others, or -1.
template <std::size_t N>
int placeOf(const std::array<const char*, N>& names, std::string_view name) {
  for (std::size_t i = 0; i < N; ++i) {
    if (name == names[i]) {
      return static_cast<int>(i);
    }
  }
  return -1;
}

double number(const PackGame& game, std::string_view path, double fallback) {
  return game.rule(path).number(fallback);
}

template <std::size_t N>
int count(const std::array<bool, N>& set) {
  return static_cast<int>(std::ranges::count(set, true));
}

class VoltageFang final : public TableScript {
 public:
  void event(PackGame& game, std::string_view name) override;
  void step(PackGame& game) override;
  void archive(Archive& a) override;
  void resumed(PackGame& game) override { common(game); }
  [[nodiscard]] std::string_view status(const PackGame& game, LiveValues& values) const override;

 private:
  // The encore's ball has 2X on everything for its first seconds, and the
  // finale and the encore switch other features off.
  [[nodiscard]] int twice() const { return (strobe_ > 0.0 ? 2 : 1) * (encore_ ? 2 : 1); }
  [[nodiscard]] bool spotting(Station station) const {
    return station != NoStation && station == spotlight_ && !finale_ && !encoreBall_;
  }
  // A single shot: the groove, the spotlight and the 2X together, up to the cap.
  [[nodiscard]] std::int64_t times(Station station) const {
    const std::int64_t all = std::int64_t{kGroove[static_cast<std::size_t>(groove_)]} * twice() *
                             (spotting(station) ? kSpotTimes : 1);
    return std::min(all, kCombinedCap);
  }
  static void flat(PackGame& game, std::int64_t points) {
    game.addScore(static_cast<std::uint64_t>(points));
  }
  [[nodiscard]] int band() const { return 1 + count(recruited_); }
  [[nodiscard]] int everCount() const {
    return std::popcount(static_cast<unsigned>(recruitedEver_));
  }
  void common(PackGame& game) const {
    game.setValue("band", std::int64_t{band()});
    game.setValue("hype", static_cast<std::int64_t>(hype_));
    game.setValue("mult", std::int64_t{kGroove[static_cast<std::size_t>(groove_)]});
    game.setValue("bonus_x", std::int64_t{kBonusTimes[static_cast<std::size_t>(bonusStep_)]});
  }
  void tell(PackGame& game, std::string_view moment, std::uint64_t points = 0) const {
    common(game);
    game.raiseMoment(moment, points);
  }
  // A flat award and the moment that shows it.
  void award(PackGame& game, std::string_view moment, std::int64_t points) const {
    flat(game, points);
    game.setValue("points", points);
    tell(game, moment, static_cast<std::uint64_t>(points));
  }
  // A bank's bonus: the 2X timers double it, the groove and spotlight do not.
  void bank(PackGame& game, std::string_view moment, std::int64_t points) const {
    award(game, moment, points * twice());
  }
  void tellSeconds(PackGame& game, std::string_view moment, double seconds) const {
    game.setValue("seconds", static_cast<std::int64_t>(std::ceil(std::max(0.0, seconds))));
    tell(game, moment);
  }

  void restore(PackGame& game);
  void newBall(PackGame& game);
  void drained(PackGame& game);
  void tilted(PackGame& game);
  void multiballOver(PackGame& game);
  // A switch scored. `station` is the spotlight's station it belongs to and
  // `spot` its place in the finale's round, which pays its own way.
  void hit(PackGame& game, std::int64_t points, Station station = NoStation, Spot spot = NoSpot);
  // Hype from a shot: `normal` in single play, `duel` while the duel runs.
  void pump(PackGame& game, double normal, double duel = 2.0);
  void combo(PackGame& game, Shot shot);
  // A shot at one of the band: its solo, the super, or the encore's ovation.
  void station(PackGame& game, int which);
  void charge(PackGame& game);
  void progress(PackGame& game, Mate mate);
  void recruit(PackGame& game, Mate mate, bool paid = true);
  void recruitNext(PackGame& game);
  void resetBand(PackGame& game);
  void milestone(PackGame& game, int which);
  void reserve(PackGame& game);
  void addGroove(PackGame& game);
  void addBonusX() {
    bonusStep_ = std::min(bonusStep_ + 1, static_cast<int>(kBonusTimes.size()) - 1);
  }
  void strobe(PackGame& game, double seconds);
  void lightRider(PackGame& game) {
    if (!encoreBall_) {
      riderLit_ = true;
      tell(game, "mode:backstage_lit");
    }
  }
  void armKickback(PackGame& game) {
    if (!kickback_) {
      kickback_ = true;
      tell(game, "mode:kickback_lit");
    }
  }
  void raisePyro(PackGame& game, bool forced = false);
  void lowerPyro(PackGame& game);
  void detonate(PackGame& game);
  void rokDrop(PackGame& game);
  void ampTarget(PackGame& game, std::size_t which);
  void soloTarget(PackGame& game, std::size_t which);
  void speaker(PackGame& game, std::size_t which);
  void rotateSpotlight(PackGame& game);
  void post(PackGame& game, double seconds);
  void postDown(PackGame& game);
  void divert(PackGame& game, bool open);
  void mouth(PackGame& game);
  void scoop(PackGame& game);
  void backstage(PackGame& game);
  void startFullBand(PackGame& game);
  void endFullBand(PackGame& game, bool finished);
  void startDuel(PackGame& game);
  void endDuel(PackGame& game, std::int64_t won);
  void startFinale(PackGame& game);
  void endFinale(PackGame& game, bool finished);
  void skill(PackGame& game, bool overdrive);
  void fullPlunge(PackGame& game, std::string_view at);
  void small(PackGame& game, const std::string& what);
  // The lit lane of the roof arch: the player's choice, or the cycle's.
  [[nodiscard]] int archLane(const PackGame& game) const {
    if (archPick_ >= 0) {
      return archPick_;
    }
    return static_cast<int>(game.seconds() * number(game, "skillShot.archCycleHz", 1.15)) % 3;
  }
  [[nodiscard]] bool finaleCanStart(const PackGame& game) const {
    return finaleLit_ && !encoreBall_ &&
           (game.rule("grandFinale.startsDuringMultiball").boolean(true) ||
            (!game.multiball() && !fullBandDue_));
  }
  void coolHype(const PackGame& game) {
    hypeCooldown_ = number(game, "crowdHypeDuel.postDuelCooldownSec", 20.0);
  }
  void spinners(PackGame& game);
  void timers(PackGame& game);
  void toys(PackGame& game);
  void paint(PackGame& game) const;

  // The band.
  std::array<bool, kMates> recruited_{};
  std::array<int, 2> rampCounts_{};  // Crowd surf, then fretboard.
  int ampHits_ = 0;                  // Any of A, M or P.
  int kaijuHits_ = 0;
  int recruitedEver_ = 0;  // A bit per bandmate recruited this game.
  int bandCycle_ = 0;      // Full Band Multiballs started this game.
  bool fullBandDue_ = false;
  double fullBandWait_ = 0.0;
  bool afterDuel_ = false;  // The duel is over: the band need not wait.
  bool fullBand_ = false;
  int solo_ = 0;  // Steps of the relay done; 4: the super is lit.
  int drumSolo_ = 0;
  int supers_ = 0;  // Had in this multiball.
  bool soloDone_ = false;
  std::uint64_t fullBandFrom_ = 0;
  double recruitIn_ = 0.0;  // The overdrive's bandmate, after its line.

  // Multipliers, bonus and combos.
  int groove_ = 0;  // Into kGroove.
  int drumHits_ = 0;
  int bonusStep_ = 0;    // Into kBonusTimes.
  double strobe_ = 0.0;  // Seconds left.
  int combo_ = 0;
  int lastShot_ = NoShot;
  double comboUntil_ = 0.0;
  double subwayUntil_ = 0.0;  // The vinyl spinner is not a shot until then.
  // This ball, for the bonus.
  int ramps_ = 0;
  int mates_ = 0;
  int drops_ = 0;
  int standups_ = 0;
  int rollovers_ = 0;
  int drums_ = 0;
  int slams_ = 0;
  bool bonusLost_ = false;

  // Hype and the spotlight.
  double hype_ = 0.0;
  double hypeIdle_ = 0.0;      // Since it was last pumped.
  double hypeCooldown_ = 0.0;  // Seconds left after a duel, at nothing.
  bool hypeHeld_ = false;      // At nothing, after a win, until one ball.
  bool duel_ = false;
  double duelUntil_ = 0.0;
  std::uint64_t duelFrom_ = 0;
  int spotlight_ = Drums;
  int turns_ = 0;  // Half turns towards the next rotation.

  // The pyro rig, post, diverter and kickback.
  bool pyroLive_ = false;
  std::int64_t pyroBank_ = 0;
  double pyroCooldown_ = 0.0;  // Seconds left after a detonation.
  int recruitsSincePyro_ = kNeverRisen;
  int pyroAddBalls_ = 0;  // Given in this multiball.
  double postUntil_ = 0.0;
  bool diverterOpen_ = false;
  bool kickback_ = true;
  double kickedAt_ = -10.0;
  std::array<bool, 3> rokDown_{};
  std::array<bool, 3> ampHit_{};
  std::array<bool, 3> soloHit_{};
  std::array<bool, 2> speakerHit_{};
  std::array<bool, 3> stageHit_{};
  std::array<double, 3> laneFlash_{};
  double rokResetAt_ = 0.0;

  // Backstage, extra ball, milestones and the finale.
  bool riderLit_ = false;
  int bag_ = 0;         // A bit per perk already dealt from this bag.
  int milestones_ = 0;  // A bit each: full band, sold out, pyro.
  bool extraLit_ = false;
  int extraBallsAwarded_ = 0;
  bool finaleLit_ = false;
  bool finale_ = false;
  double finaleUntil_ = 0.0;
  std::uint64_t finaleFrom_ = 0;
  int spot_ = 0;  // A Spot.
  double spotUntil_ = 0.0;
  int finaleHits_ = 0;

  // The skill shot.
  bool skillArmed_ = false;
  double skillUntil_ = 0.0;  // The soundcheck is open until then; 0: not.
  double chordUntil_ = 0.0;
  double plungeUntil_ = 0.0;          // A ramp until then makes a full plunge count.
  double pulled_ = 0.0;               // How long the plunger was held for this launch.
  std::array<int, 2> skillHalves_{};  // Each spinner's, since the launch.
  int archPick_ = -1;                 // -1: the cycle's.

  // The last ball's encore.
  bool chantUsed_ = false;
  double chantAt_ = 0.0;     // When the chant begins, or 0.
  double launchAt_ = 0.0;    // When the encore ball is launched, or 0.
  bool encore_ = false;      // The 2X timer is running.
  bool encoreBall_ = false;  // The ball in play is the encore's.
  double encoreUntil_ = 0.0;
  int ovations_ = 0;  // A bit per station paid.

  // Little things.
  std::array<int, 2> halfTurns_{};
  bool fed_ = false;  // The kaiju swallowed it: the VUK is not a shot.
  bool gateArmed_ = false;
  bool cheering_ = false;
  bool loaded_ = false;  // A saved game was just read: see restore().
};

// The design's rules.saveAndResume.savedFields, and nothing else. The score
// and the ball are the game's own to keep.
void VoltageFang::archive(Archive& a) {
  a(extraBallsAwarded_);
  a(bonusStep_);
  a(groove_);
  a(drumHits_);
  a(recruitedEver_);
  a(recruited_);  // currentBandRoster
  a(bandCycle_);
  a(fullBandDue_);
  a(milestones_);
  a(hype_);
  a(spotlight_);
  a(turns_);
  a(strobe_);
  a(rampCounts_);
  a(ampHits_);
  a(kaijuHits_);
  a(rokDown_);  // dropBankStates
  a(ampHit_);   // standupBankStates, three banks of them
  a(soloHit_);
  a(speakerHit_);
  a(extraLit_);  // litAwards, three
  a(riderLit_);
  a(finaleLit_);
  a(bag_);
  a(kickback_);
  a(pyroLive_);
  a(pyroBank_);
  a(chantUsed_);
  a(ramps_);  // endOfBallBonusCounts
  a(mates_);
  a(drops_);
  a(standups_);
  a(rollovers_);
  a(drums_);
  a(slams_);
  a(hypeCooldown_);
  a(pyroAddBalls_);
  a(pyroCooldown_);
  a(recruitsSincePyro_);
  // Numbers that are used to look things up.
  if (groove_ < 0 || groove_ >= static_cast<int>(kGroove.size()) || bonusStep_ < 0 ||
      bonusStep_ >= static_cast<int>(kBonusTimes.size()) || spotlight_ < 0 ||
      spotlight_ >= kStations || bag_ < 0 || bag_ >= (1 << kPerks) || drumHits_ < 0 || turns_ < 0 ||
      bandCycle_ < 0 || !(hype_ >= 0.0 && hype_ <= 100.0) ||
      !(strobe_ >= 0.0 && strobe_ <= kStrobeMax) || pyroBank_ < 0 || pyroBank_ > kPyroMax ||
      !(hypeCooldown_ >= 0.0 && hypeCooldown_ <= 600.0) ||
      !(pyroCooldown_ >= 0.0 && pyroCooldown_ <= 600.0) || pyroAddBalls_ < 0 ||
      recruitsSincePyro_ < 0 || recruitsSincePyro_ > kNeverRisen) {
    a.fail();
  }
  loaded_ = loaded_ || a.reading();
}

// What is not saved follows from what is, and from the balls the game put
// back. (The duel's clock and the solo relay's place are not among the saved
// fields: the duel is not taken up again, and the relay starts at the drums.)
void VoltageFang::restore(PackGame& game) {
  loaded_ = false;
  for (std::size_t i = 0; i < kSpinners.size(); ++i) {
    const int element = game.spec().findElement(kSpinners[i]);
    if (element >= 0) {
      halfTurns_[i] =
          static_cast<int>(game.spinnerAngle(static_cast<std::size_t>(element)) / 3.14159265F);
    }
  }
  skillArmed_ = game.ballAwaitingLaunch();
  // The crowd only calls once, so a ball after that is the encore's, and with
  // no ball at all it was still calling.
  if (chantUsed_ && game.ballCount() == 0 && game.ballsQueued() == 0 && !game.gameOver()) {
    chantAt_ = game.seconds();
  } else {
    encoreBall_ = chantUsed_;
  }
  // All three milestones and the finale no longer lit: it is being played.
  if (milestones_ == 7 && !finaleLit_ && game.multiball()) {
    finale_ = true;
    finaleUntil_ = game.seconds() + kFinaleSeconds;
    spotUntil_ = game.seconds() + kSpotSeconds;
    finaleFrom_ = game.score();
  } else if (count(recruited_) == 3 && !fullBandDue_ && game.multiball()) {
    fullBand_ = true;
    fullBandFrom_ = game.score();
  }
}

void VoltageFang::newBall(PackGame& game) {
  for (std::size_t i = 0; i < kRok.size(); ++i) {
    game.setDown(kRok[i], false);
  }
  rokDown_.fill(false);
  rokResetAt_ = 0.0;
  spotlight_ = Drums;
  skillArmed_ = true;
  skillUntil_ = 0.0;
  chordUntil_ = 0.0;
  plungeUntil_ = 0.0;
  archPick_ = -1;
  fed_ = false;
  // Music stopped by a tilt starts again, with the band as it stands.
  game.playMusic(kSong);
}

void VoltageFang::hit(PackGame& game, std::int64_t points, Station station, Spot spot) {
  if (!finale_) {
    flat(game, points * times(station));
    return;
  }
  if (spot == NoSpot || spot != spot_) {
    flat(game, kFinaleSwitch);
    return;
  }
  const auto top = static_cast<int>(kFinaleJackpots.size()) - 1;
  const int step = std::min(finaleHits_, top);
  game.setWords("station", kSpotNames[static_cast<std::size_t>(spot_)]);
  award(game, step == top ? "jackpot:super" : "jackpot:encore_spotlight",
        kFinaleJackpots[static_cast<std::size_t>(step)]);
  ++finaleHits_;
  spot_ = (spot_ + 1) % kSpots;
  spotUntil_ = game.seconds() + kSpotSeconds;
}

void VoltageFang::pump(PackGame& game, double normal, double duel) {
  if (encoreBall_) {
    return;  // The meter is frozen.
  }
  hypeIdle_ = 0.0;
  if (duel_) {
    hype_ = std::min(100.0, hype_ + duel);
    if (hype_ >= 100.0) {
      endDuel(game, kDuelWin);
    }
    return;
  }
  if (normal <= 0.0 || hypeHeld_ || hypeCooldown_ > 0.0) {
    return;
  }
  const double before = hype_;
  hype_ = std::min(100.0, hype_ + normal);
  // Only one multiball at a time: it waits one short of full.
  if (hype_ >= 100.0 && (game.multiball() || finale_ || fullBandDue_)) {
    hype_ = 99.0;
  }
  if (hype_ >= 100.0) {
    startDuel(game);
  } else if ((before < 50.0 && hype_ >= 50.0) || (before < 75.0 && hype_ >= 75.0)) {
    tell(game, "mode:hype_up");
  }
}

void VoltageFang::combo(PackGame& game, Shot shot) {
  const double now = game.seconds();
  // The same shot again starts over.
  if (combo_ > 0 && now < comboUntil_ && shot != lastShot_) {
    ++combo_;
    game.setValue("count", std::int64_t{combo_});
    const bool grand = combo_ == static_cast<int>(kCombo.size()) + 1;
    award(game, grand ? "combo:grand" : "combo:step", kCombo[static_cast<std::size_t>(combo_ - 2)]);
    if (grand) {
      combo_ = 0;
    }
  } else {
    combo_ = 1;
  }
  lastShot_ = shot;
  comboUntil_ = now + kComboSeconds;
}

void VoltageFang::station(PackGame& game, int which) {
  // Stations here are the band: drums, then the bandmates.
  static constexpr std::array<const char*, 4> kNames{"DRUMS", "BASS", "GUITAR", "VOCALS"};
  game.setWords("station", kNames[static_cast<std::size_t>(which)]);
  if (encore_ && (ovations_ >> which & 1) == 0) {
    ovations_ |= 1 << which;
    award(game, "bonus:standing_ovation", kOvation);
  }
  if (!fullBand_) {
    return;
  }
  if (solo_ == 4) {
    award(game, "jackpot:band_super", kBandSuper + kBandSuperStep * supers_);
    ++supers_;
    solo_ = 0;
    drumSolo_ = 0;
  } else if (which == solo_) {
    if (which == 0 && ++drumSolo_ < kDrumSoloHits) {
      return;
    }
    award(game, kSoloMoments[static_cast<std::size_t>(solo_)],
          kSoloPoints[static_cast<std::size_t>(solo_)]);
    ++solo_;
    soloDone_ = true;
  }
}

// The pyro rig's passive charge, a shot at a time.
void VoltageFang::charge(PackGame& game) {
  if (!pyroLive_ || pyroBank_ >= kPyroMax) {
    return;
  }
  const std::int64_t before = pyroBank_;
  pyroBank_ = std::min(kPyroMax, pyroBank_ + kPyroCharge);
  if (before < kPyroAlert && pyroBank_ >= kPyroAlert) {
    game.setValue("points", pyroBank_);
    tell(game, "tower_ending");
  }
}

void VoltageFang::progress(PackGame& game, Mate mate) {
  // Recruiting is paused in the finale and on the encore's ball.
  if (recruited_[mate] || encoreBall_ || finale_ || chantAt_ > 0.0) {
    return;
  }
  const bool later = bandCycle_ > 0;
  int& had = mate == Vocals ? kaijuHits_ : rampCounts_[mate];
  const int needed = later ? 3 : 2;
  if (mate == Vocals) {
    game.raiseMoment("lock:kaiju_charge");
  }
  if (++had >= needed) {
    recruit(game, mate);
    return;
  }
  game.setWords("station", kMateNames[mate]);
  game.setValue("left", std::int64_t{needed - had});
  tell(game, "mode:band_progress");
}

void VoltageFang::recruit(PackGame& game, Mate mate, bool paid) {
  if (recruited_[mate] || encoreBall_ || finale_) {
    return;
  }
  recruited_[mate] = true;
  recruitedEver_ |= 1 << mate;
  ++mates_;
  game.setTrack(kSong, kStems[mate], true, At::Beat, kStemFade);
  if (paid) {
    flat(game, kRecruitPoints);
    game.setValue("points", kRecruitPoints);
  }
  tell(game, kRecruitMoments[mate], paid ? kRecruitPoints : 0);
  if (count(recruited_) == 3) {
    fullBandDue_ = true;
    fullBandWait_ = kLineSeconds;
  }
  // The first recruit raises the pyro, and then every second one since it
  // last rose.
  recruitsSincePyro_ = std::min(kNeverRisen, recruitsSincePyro_ + 1);
  if (recruitsSincePyro_ >=
      static_cast<int>(number(game, "pyroRiser.recruitsRequiredToReRaise", 2))) {
    raisePyro(game);
  }
}

void VoltageFang::recruitNext(PackGame& game) {
  const auto next = std::ranges::find(recruited_, false);
  if (next != recruited_.end()) {
    recruit(game, static_cast<Mate>(next - recruited_.begin()));
  }
}

void VoltageFang::resetBand(PackGame& game) {
  for (std::size_t i = 0; i < kMates; ++i) {
    if (recruited_[i]) {
      game.setTrack(kSong, kStems[i], false, At::Beat, kStemFadeOut);
    }
  }
  recruited_.fill(false);
  rampCounts_.fill(0);
  ampHits_ = 0;
  kaijuHits_ = 0;
  fullBandDue_ = false;
  recruitIn_ = 0.0;
}

void VoltageFang::reserve(PackGame& game) {
  award(game, "bonus:encore_reserve", kReserve);
  // The reserve's spoken line.
  game.raiseMoment("extra_ball:reserve_points");
}

void VoltageFang::milestone(PackGame& game, int which) {
  if ((milestones_ >> which & 1) != 0) {
    return;
  }
  milestones_ |= 1 << which;
  const int earned = std::popcount(static_cast<unsigned>(milestones_));
  if (earned == 2) {
    if (extraBallsAwarded_ > 0) {
      reserve(game);
    } else {
      extraLit_ = true;
      game.raiseMoment("extra_ball:lit");
    }
  } else if (earned == 3) {
    finaleLit_ = true;
    tell(game, "mode_complete:finale_lit");
  }
}

void VoltageFang::addGroove(PackGame& game) {
  if (groove_ + 1 < static_cast<int>(kGroove.size())) {
    ++groove_;
    tell(game, "mode:groove_up");
  }
}

void VoltageFang::strobe(PackGame& game, double seconds) {
  strobe_ = std::min(kStrobeMax, strobe_ + seconds);
  tellSeconds(game, "mode:amp_strobe", strobe_);
}

// `forced`: the rider's perk raises it at once, cooled down or not.
void VoltageFang::raisePyro(PackGame& game, bool forced) {
  if (pyroLive_ || encoreBall_ || (!forced && pyroCooldown_ > 0.0)) {
    return;
  }
  recruitsSincePyro_ = 0;
  pyroLive_ = true;
  pyroBank_ = kPyroBase;
  game.raise(kPyro);
  tell(game, "tower_rise");
}

void VoltageFang::lowerPyro(PackGame& game) {
  game.lower(kPyro);
  pyroLive_ = false;
  pyroBank_ = 0;
}

void VoltageFang::detonate(PackGame& game) {
  if (!pyroLive_) {
    return;
  }
  ++slams_;
  const std::int64_t blast = pyroBank_;
  lowerPyro(game);
  pyroCooldown_ = number(game, "pyroRiser.pyroRaiseCooldownSec", 12.0);
  award(game, "bonus:tower_super", blast);
  if (game.multiball() &&
      pyroAddBalls_ < static_cast<int>(number(game, "pyroRiser.maxPyroAddBallsPerMultiball", 1))) {
    ++pyroAddBalls_;
    game.startMultiball(static_cast<int>(game.ballCount()) + game.ballsQueued() + 1);
    game.raiseMoment("add_ball");
  } else {
    game.saveBall(std::max(kPyroSave, game.ballSaveSecondsLeft()));
  }
  milestone(game, 2);
}

void VoltageFang::rokDrop(PackGame& game) {
  ++drops_;
  charge(game);
  hit(game, kDrop, GuitarRamp);
  pump(game, 0.0);
  for (std::size_t i = 0; i < kRok.size(); ++i) {
    rokDown_[i] = game.isDown(kRok[i]);
  }
  if (count(rokDown_) == 3 && rokResetAt_ == 0.0) {
    bank(game, "bank:rok", kRokBank);
    addBonusX();
    lightRider(game);
    recruit(game, Guitar);
    rokResetAt_ = game.seconds() + 0.6;
  }
}

void VoltageFang::ampTarget(PackGame& game, std::size_t which) {
  ++standups_;
  charge(game);
  hit(game, kAmpEach, BassRamp);
  pump(game, 0.0);
  ampHit_[which] = true;
  if (!recruited_[Bass] && !encoreBall_ && !finale_) {
    ++ampHits_;
  }
  const bool spelled = count(ampHit_) == 3;
  if (spelled) {
    ampHit_.fill(false);
    bank(game, "bank:amp", kAmpBank);
  }
  if (spelled || ampHits_ >= (bandCycle_ > 0 ? 5 : 4)) {
    recruit(game, Bass);
  }
  if (spelled) {
    raisePyro(game);
  }
}

void VoltageFang::soloTarget(PackGame& game, std::size_t which) {
  ++standups_;
  charge(game);
  hit(game, kSoloEach);
  pump(game, 0.0);
  soloHit_[which] = true;
  if (count(soloHit_) == 3) {
    soloHit_.fill(false);
    bank(game, "bank:solo", kSoloBank);
    armKickback(game);
    lightRider(game);
  }
}

void VoltageFang::speaker(PackGame& game, std::size_t which) {
  ++standups_;
  charge(game);
  hit(game, kSpeakerEach, Drums);
  pump(game, number(game, "crowdHypeDuel.gains.djSpeaker", 8.0));
  speakerHit_[which] = true;
  if (count(speakerHit_) == 2) {
    speakerHit_.fill(false);
    // Paid before the spotlight moves on.
    bank(game, "bank:speakers", kSpeakerPair);
    rotateSpotlight(game);
  }
}

void VoltageFang::rotateSpotlight(PackGame& game) {
  if (finale_ || encoreBall_) {
    return;
  }
  spotlight_ = (spotlight_ + 1) % kStations;
  game.setWords("station", kStationNames[static_cast<std::size_t>(spotlight_)]);
  game.setWords("station_short", kStationShort[static_cast<std::size_t>(spotlight_)]);
  tell(game, "mode:spotlight_shift");
}

void VoltageFang::post(PackGame& game, double seconds) {
  postUntil_ = std::max(postUntil_, game.seconds() + seconds);
  game.setDown(kPost, false);
  tellSeconds(game, "mode:post_up", seconds);
}

void VoltageFang::postDown(PackGame& game) {
  if (postUntil_ > 0.0) {
    postUntil_ = 0.0;
    game.setDown(kPost, true);
    tell(game, "mode:post_down");
  }
}

void VoltageFang::divert(PackGame& game, bool open) {
  if (open == diverterOpen_) {
    return;
  }
  diverterOpen_ = open;
  game.setDown(kDiverter, !open);
  game.turnSprite(kDiverter, open ? 30.0F : 0.0F);  // 116 to 146 degrees.
  if (open) {
    tell(game, "mode:diverter_open");
  }
}

void VoltageFang::mouth(PackGame& game) {
  fed_ = true;
  game.raiseMoment("lock:kaiju_fed");
  if (finaleCanStart(game)) {
    startFinale(game);
    return;
  }
  hit(game, kMouthShot, KaijuVinyl, SpotKaiju);
  station(game, 3);
  progress(game, Vocals);
  pump(game, 0.0, 14.0);
  combo(game, ShotKaiju);
}

void VoltageFang::backstage(PackGame& game) {
  riderLit_ = false;
  if (bag_ == (1 << kPerks) - 1) {
    bag_ = 0;
  }
  // The only clock a script has, stirred, chooses among what is left.
  std::uint64_t mixed = game.stepCount() * 0x9E3779B97F4A7C15ULL;
  mixed ^= mixed >> 29;
  int pick = static_cast<int>(
      mixed % static_cast<std::uint64_t>(kPerks - std::popcount(static_cast<unsigned>(bag_))));
  int perk = 0;
  for (; perk < kPerks; ++perk) {
    if ((bag_ >> perk & 1) == 0 && pick-- == 0) {
      break;
    }
  }
  bag_ |= 1 << perk;
  std::int64_t points = kPerkPoints[static_cast<std::size_t>(perk)];
  const bool wholeBand = fullBand_ || count(recruited_) == 3;
  if (perk == InstantBandmate && wholeBand) {
    points = 2'000'000;
  }
  game.setWords("perk", kPerkNames[static_cast<std::size_t>(perk)]);
  award(game, "mode_start:backstage_rider", points);
  switch (perk) {
    case InstantBandmate:
      // The perk's points are the recruit's: paid once.
      if (const auto next = std::ranges::find(recruited_, false);
          !wholeBand && next != recruited_.end()) {
        recruit(game, static_cast<Mate>(next - recruited_.begin()), false);
      }
      break;
    case AmpStrobe:
      strobe(game, kStrobeRider);
      break;
    case PyroRig:
      if (pyroLive_) {
        pyroBank_ = std::min(kPyroMax, pyroBank_ + kPyroBase);
      } else {
        raisePyro(game, true);
      }
      break;
    case ShieldGroove:
      post(game, 16.0);
      addGroove(game);
      addBonusX();
      break;
    default:
      pump(game, number(game, "crowdHypeDuel.gains.backstageCrowdSurfPerk", 20.0), 0.0);
      break;
  }
}

// The design's order: the finale, the extra ball, a perk, the plain scoop.
void VoltageFang::scoop(PackGame& game) {
  charge(game);
  if (finaleCanStart(game)) {
    startFinale(game);
  } else if (finale_) {
    hit(game, 0);
  } else if (extraLit_) {
    extraLit_ = false;
    if (encoreBall_) {
      reserve(game);
    } else {
      ++extraBallsAwarded_;
      game.awardExtraBall();
    }
  } else if (riderLit_ && !encoreBall_) {
    backstage(game);
  } else {
    hit(game, kScoop);
    pump(game, number(game, "crowdHypeDuel.gains.soundboardBase", 6.0));
  }
}

void VoltageFang::startFullBand(PackGame& game) {
  fullBandDue_ = false;
  afterDuel_ = false;
  fullBand_ = true;
  ++bandCycle_;
  solo_ = 0;
  drumSolo_ = 0;
  supers_ = 0;
  soloDone_ = false;
  pyroAddBalls_ = 0;
  rampCounts_.fill(0);
  ampHits_ = 0;
  kaijuHits_ = 0;
  fullBandFrom_ = game.score();
  common(game);
  game.startMultiball(3, "full_band");
  game.saveBall(number(game, "ballSaveSeconds.fullBandMultiball", 12.0));
  armKickback(game);
}

void VoltageFang::endFullBand(PackGame& game, bool finished) {
  fullBand_ = false;
  if (finished && soloDone_) {
    game.setValue("total", static_cast<std::int64_t>(game.score() - fullBandFrom_));
    tell(game, "mode_complete:full_band");
    milestone(game, 0);
  }
  resetBand(game);
}

void VoltageFang::startDuel(PackGame& game) {
  duel_ = true;
  duelFrom_ = game.score();
  duelUntil_ = game.seconds() + kDuelSeconds;
  hype_ = 50.0;
  pyroAddBalls_ = 0;
  common(game);
  game.setValue("seconds", static_cast<std::int64_t>(kDuelSeconds));
  game.startMultiball(2, "hype_duel");
  game.saveBall(number(game, "ballSaveSeconds.hypeDuelMultiball", 9.0));
}

void VoltageFang::endDuel(PackGame& game, std::int64_t won) {
  duel_ = false;
  afterDuel_ = fullBandDue_;
  // A second duel cannot chain: the meter starts over, and after a win it
  // stays there until one ball is left.
  hype_ = 0.0;
  coolHype(game);
  if (won > 0) {
    hypeHeld_ = true;
    award(game, "mode_complete:hype_duel", won);
    milestone(game, 1);
  } else {
    game.setValue("total", static_cast<std::int64_t>(game.score() - duelFrom_));
    tell(game, "mode:hype_duel_fade");
  }
}

void VoltageFang::startFinale(PackGame& game) {
  // A multiball in play ends here, and the finale takes its balls over.
  if (fullBand_) {
    endFullBand(game, true);
  }
  if (duel_) {
    duel_ = false;
    hype_ = 0.0;
    coolHype(game);
  }
  afterDuel_ = false;
  pyroAddBalls_ = 0;
  finaleLit_ = false;
  finale_ = true;
  finaleUntil_ = game.seconds() + kFinaleSeconds;
  finaleFrom_ = game.score();
  finaleHits_ = 0;
  spot_ = SpotGuitar;
  spotUntil_ = game.seconds() + kSpotSeconds;
  common(game);
  game.setValue("seconds", static_cast<std::int64_t>(kFinaleSeconds));
  const int balls = static_cast<int>(number(game, "grandFinale.topUpBallsTo", 4));
  game.setValue("balls", std::int64_t{balls});
  game.startMultiball(balls);
  game.raiseMoment("mode_start:encore_finale");
  game.saveBall(18.0);
  post(game, 18.0);
}

void VoltageFang::endFinale(PackGame& game, bool finished) {
  finale_ = false;
  if (finished) {
    game.setValue("total", static_cast<std::int64_t>(game.score() - finaleFrom_));
    tell(game, "mode_complete:encore_finale");
  }
  milestones_ = 0;
  // A Full Band that was waiting when the finale cut in is not lost.
  if (!(finished && fullBandDue_)) {
    resetBand(game);
  }
}

void VoltageFang::multiballOver(PackGame& game) {
  if (fullBand_) {
    endFullBand(game, true);
  }
  if (duel_) {
    endDuel(game, 0);
  }
  if (finale_) {
    endFinale(game, true);
  }
}

void VoltageFang::tilted(PackGame& game) {
  bonusLost_ = true;
  strobe_ = 0.0;
  combo_ = 0;
  recruitIn_ = 0.0;
  if (fullBand_) {
    endFullBand(game, false);
  }
  // A queued Full Band is forfeited like one in play.
  if (fullBandDue_) {
    resetBand(game);
  }
  if (duel_) {
    duel_ = false;
    hype_ = 0.0;
    coolHype(game);
  }
  if (finale_) {
    endFinale(game, false);
  }
  encore_ = false;
  skillArmed_ = false;
  skillUntil_ = 0.0;
  chordUntil_ = 0.0;
  plungeUntil_ = 0.0;
  divert(game, false);
  lowerPyro(game);
  postUntil_ = 0.0;
  game.setDown(kPost, true);
  game.playMusic("");
}

void VoltageFang::drained(PackGame& game) {
  // Balls lost together end a multiball without its own event.
  multiballOver(game);
  // The overdrive's bandmate was earned.
  if (recruitIn_ > 0.0) {
    recruitIn_ = 0.0;
    recruitNext(game);
  }
  const bool wasEncore = encoreBall_;
  encore_ = false;
  encoreBall_ = false;
  if (!wasEncore && !bonusLost_) {
    const std::int64_t sum = ramps_ * 40'000 + mates_ * 120'000 + drops_ * 15'000 +
                             standups_ * 12'000 + rollovers_ * 8'000 + drums_ * 6'000 +
                             slams_ * 250'000;
    const int by = kBonusTimes[static_cast<std::size_t>(bonusStep_)];
    flat(game, sum * by);
    game.setValue("base", sum);
    game.setValue("total", sum * by);
    tell(game, "bonus", static_cast<std::uint64_t>(sum * by));
    // Once a game, the crowd calls the band back.
    if (game.lastBallDrained() && !chantUsed_ && everCount() >= 2) {
      chantUsed_ = true;
      chantAt_ = game.seconds() + game.bonusCountSeconds();
      game.deferEnd();
    }
  }
  bonusLost_ = false;
  groove_ = 0;
  drumHits_ = 0;
  bonusStep_ = 0;
  strobe_ = 0.0;
  combo_ = 0;
  ramps_ = mates_ = drops_ = standups_ = rollovers_ = drums_ = slams_ = 0;
  hype_ = std::min(hype_, kHypeAfterDrain);
  hypeHeld_ = false;
  spotlight_ = Drums;
  divert(game, false);
  lowerPyro(game);
  postDown(game);
}

void VoltageFang::event(PackGame& game, std::string_view name) {
  if (name == "start") {
    game.playMusic(kSong);
    game.spinSprite("toy_vinyl_platter", 14.0F);
    game.spinSprite("toy_kaiju_throat", 14.0F);
    game.setDown(kDiverter, true);
    game.setDown(kPost, true);
    return;
  }
  if (name == "ball") {
    newBall(game);
    return;
  }
  if (name == "tilt") {
    tilted(game);
    return;
  }
  if (name == "drain") {
    drained(game);
    return;
  }
  if (name == "multiballEnd") {
    multiballOver(game);
    return;
  }
  if (name == "launch") {
    gateArmed_ = true;
    if (skillArmed_) {
      skillArmed_ = false;
      // The arch lane lit at the launch stays lit.
      archPick_ = archLane(game);
      skillUntil_ = game.seconds() + number(game, "skillShot.windowSec", 6.0);
      chordUntil_ = skillUntil_;
      plungeUntil_ = 0.0;
      skillHalves_.fill(0);
    }
    return;
  }
  if (name.starts_with("flip:")) {
    if (game.rule("skillShot.cancelsOnFirstFlipper").boolean(false)) {
      skillUntil_ = chordUntil_ = plungeUntil_ = 0.0;
    }
    // With the ball on the plunger the flippers move the lit arch lane.
    if (skillArmed_ && game.ballAwaitingLaunch() &&
        game.rule("skillShot.flipperSelectableArchBeforeLaunch").boolean(true)) {
      archPick_ = (archLane(game) + (name == "flip:left" ? 2 : 1)) % 3;
    }
    // Either flipper skips the bonus count, the last ball's too.
    if (chantAt_ > 0.0) {
      chantAt_ = game.seconds();
    }
    return;
  }
  const std::size_t colon = name.find(':');
  if (colon == std::string_view::npos) {
    return;
  }
  const std::string_view what = name.substr(0, colon);
  const std::string_view id = name.substr(colon + 1);

  if (what == "hit") {
    if (id.starts_with("bumper_")) {
      ++drums_;
      charge(game);
      hit(game, kBumper, Drums, id == "bumper_drum_snare" ? SpotSnare : NoSpot);
      if (++drumHits_ >= kDrumHitsPerStep) {
        drumHits_ = 0;
        addGroove(game);
      }
      pump(game, 0.0);
      station(game, 0);
    } else if (id == "sling_amp_right") {
      hit(game, kSling);
      pump(game, 0.0);
    } else if (placeOf(kRok, id) >= 0) {
      rokDrop(game);
    } else if (const int ampAt = placeOf(kAmp, id); ampAt >= 0) {
      ampTarget(game, static_cast<std::size_t>(ampAt));
    } else if (const int soloAt = placeOf(kSolo, id); soloAt >= 0) {
      soloTarget(game, static_cast<std::size_t>(soloAt));
    } else if (const int speakerAt = placeOf(kSpeakers, id); speakerAt >= 0) {
      speaker(game, static_cast<std::size_t>(speakerAt));
    } else if (id == "captive_guitar_pick") {
      charge(game);
      hit(game, kCaptive, NoStation, SpotPick);
      pump(game, number(game, "crowdHypeDuel.gains.captivePick", 9.0));
    } else if (id == kPyro) {
      detonate(game);
    } else if (id == kPost) {
      small(game, "savePostBounce");
    }
    return;
  }

  if (what == "back") {
    small(game, "rampRollback");
    tell(game, "ramp_rollback");
    return;
  }

  if (what == "rail") {
    const bool guitar = id == "ramp_guitar_fretboard";
    if (!guitar && id != "ramp_crowd_surf") {
      return;
    }
    ++ramps_;
    charge(game);
    hit(game, kRamp, guitar ? GuitarRamp : BassRamp, guitar ? SpotGuitar : SpotCrowd);
    station(game, guitar ? 2 : 1);
    progress(game, guitar ? Guitar : Bass);
    pump(game, number(game, "crowdHypeDuel.gains.ramp", 6.0), 10.0);
    combo(game, guitar ? ShotGuitar : ShotCrowd);
    // A full plunge into a ramp.
    if (skillUntil_ > 0.0 && plungeUntil_ > game.seconds()) {
      skill(game, true);
    }
    return;
  }

  if (what == "enter") {
    if (const int arch = placeOf(kArch, id); arch >= 0) {
      ++rollovers_;
      hit(game, kRollover);
      pump(game, 0.0);
      if (chordUntil_ > game.seconds() && arch == archLane(game)) {
        chordUntil_ = 0.0;  // The soundcheck stays open.
        flat(game, kChord);
        // Told once the meter has it: `hype` is then where it stands, and
        // `hype_gain` what this shot has put there, nothing while it is held.
        const double before = hype_;
        const bool dueling = duel_;
        pump(game, number(game, "crowdHypeDuel.gains.archSkillShot", 15.0), 0.0);
        const double now = duel_ && !dueling ? 100.0 : hype_;  // Full: the duel is on.
        const double gain = std::max(0.0, now - before);
        game.setValue("hype_gain", static_cast<std::int64_t>(std::lround(gain)));
        game.setValue("points", kChord);
        tell(game, "skill_shot:arch_chord", static_cast<std::uint64_t>(kChord));
      }
      fullPlunge(game, id);
    } else if (const int stage = placeOf(kStage, id); stage >= 0) {
      ++rollovers_;
      hit(game, kRollover);
      pump(game, 0.0);
      if (!pyroLive_) {
        stageHit_[static_cast<std::size_t>(stage)] = true;
        if (count(stageHit_) == 3) {
          stageHit_.fill(false);
          bank(game, "bank:stage_lights", kStageSet);
          addBonusX();
        }
      }
    } else if (const int lane = placeOf(kLower, id); lane >= 0) {
      ++rollovers_;
      hit(game, kRollover);
      pump(game, 0.0);
      laneFlash_[static_cast<std::size_t>(lane)] = game.seconds() + 0.35;
    } else if (id == kKickback) {
      if (kickback_) {
        kickback_ = false;
        kickedAt_ = game.seconds();
        game.kickBalls(kKickbackAt, 26.0F,
                       {0.0F, -game.kickSpeed(kKickback, kKickbackSpeed)});
        game.showFrame(kKickback, 5);
      } else {
        game.muteEvent();  // Its sound and show are for a save.
      }
    } else if (placeOf(kSpinners, id) >= 0) {
      charge(game);
      if (finale_) {
        hit(game, 0);  // Its half turns pay nothing more.
      }
      const bool vinyl = id == kSpinners[1];
      if (!vinyl || game.seconds() >= subwayUntil_) {
        combo(game, vinyl ? ShotVinyl : ShotLeftSpin);
      }
    } else if (id == kMouth) {
      mouth(game);
    } else if (id == kVuk) {
      fullPlunge(game, id);
      charge(game);
      if (fed_) {
        // Only on its way out of the mouth: the subway is no shot.
        fed_ = false;
        const int vuk = game.spec().findElement(kVuk);
        const double held =
            vuk >= 0 ? static_cast<double>(
                           game.spec().elements[static_cast<std::size_t>(vuk)].holdSeconds)
                     : 0.0;
        subwayUntil_ = game.seconds() + held + kSubwaySeconds;
        return;
      }
      hit(game, kVukShot, KaijuVinyl);
      pump(game, 0.0);
      combo(game, ShotVuk);
    } else if (id == "hole_soundboard_scoop") {
      scoop(game);
    }
  }
}

// What the design pays for a thing that is no shot: points and some hype.
void VoltageFang::small(PackGame& game, const std::string& what) {
  hit(game, static_cast<std::int64_t>(number(game, what + ".awardPoints", 0.0)));
  pump(game, number(game, what + ".hypePct", 0.0));
}

// A plunge held long enough is a full one once the ball has crossed one of the
// design's places: a ramp then counts for so long from when it leaves there.
void VoltageFang::fullPlunge(PackGame& game, std::string_view at) {
  const Json& rule = game.rule("skillShot.overdriveBlowout");
  const auto here = [at](const Json& place) { return place.string("") == at; };
  if (skillUntil_ <= game.seconds() ||
      pulled_ + kHoldSlack < rule["fullPlungeMinHoldSec"].number(0.9) ||
      std::ranges::none_of(rule["fullPlungeTriggerSensors"].items(), here)) {
    return;
  }
  const int hole = at == kVuk ? game.spec().findElement(kVuk) : -1;
  const double held =
      hole >= 0 ? static_cast<double>(
                      game.spec().elements[static_cast<std::size_t>(hole)].holdSeconds)
                : 0.0;
  plungeUntil_ = game.seconds() + held + rule["fullPlungeRampWindowSec"].number(5.0);
}

void VoltageFang::skill(PackGame& game, bool overdrive) {
  skillUntil_ = 0.0;
  plungeUntil_ = 0.0;
  if (!overdrive) {
    award(game, "skill_shot:soundcheck", kGold);
    if (!recruited_[Bass]) {
      ampHit_[0] = ampHit_[1] = true;
    }
    return;
  }
  game.setValue("seconds", static_cast<std::int64_t>(kStrobeSkill));
  award(game, "skill_shot:super", kOverdrive);
  strobe(game, kStrobeSkill);
  if (count(recruited_) == 3) {
    flat(game, kOverdriveFull);
  } else {
    recruitIn_ = kLineSeconds;
  }
}

// Spinners pay by the half turn, which also move the spotlight; whole turns
// pump the crowd and count for the soundcheck.
void VoltageFang::spinners(PackGame& game) {
  constexpr float kHalf = 3.14159265F;
  for (std::size_t i = 0; i < kSpinners.size(); ++i) {
    const int element = game.spec().findElement(kSpinners[i]);
    if (element < 0) {
      continue;
    }
    const float angle = game.spinnerAngle(static_cast<std::size_t>(element));
    for (; halfTurns_[i] < static_cast<int>(angle / kHalf); ++halfTurns_[i]) {
      if (game.tilted()) {
        continue;
      }
      const bool vinyl = i == 1;
      if (!finale_) {
        flat(game, kHalfTurn * times(vinyl ? KaijuVinyl : NoStation));
      }
      // A turn is counted as its second half passes.
      if (halfTurns_[i] % 2 != 0) {
        pump(game, number(game, "crowdHypeDuel.gains.spinnerFullRevolution", 2.0));
      }
      // Either spinner's own turns count for the soundcheck.
      if (skillUntil_ > game.seconds() &&
          ++skillHalves_[i] ==
              static_cast<int>(number(game, "skillShot.overdriveBlowout.halfTurnsRequired", 10))) {
        skill(game, true);
      }
      if (!finale_ && !encoreBall_ && ++turns_ >= 16) {
        turns_ = 0;
        rotateSpotlight(game);
      }
    }
  }
}

void VoltageFang::timers(PackGame& game) {
  const double now = game.seconds();
  // Gold waits while a full plunge can still become the overdrive.
  if (skillUntil_ > 0.0 && now >= skillUntil_ && now >= plungeUntil_) {
    skillUntil_ = 0.0;
    if (std::ranges::max(skillHalves_) >=
        static_cast<int>(number(game, "skillShot.soundcheckGold.halfTurnsRequired.0", 4))) {
      skill(game, false);
    }
  }
  hypeCooldown_ = std::max(0.0, hypeCooldown_ - PackGame::kStepSeconds);
  pyroCooldown_ = std::max(0.0, pyroCooldown_ - PackGame::kStepSeconds);
  if (!game.multiball()) {
    pyroAddBalls_ = 0;
  }
  strobe_ = std::max(0.0, strobe_ - PackGame::kStepSeconds);
  fullBandWait_ = std::max(0.0, fullBandWait_ - PackGame::kStepSeconds);
  if (recruitIn_ > 0.0) {
    recruitIn_ -= PackGame::kStepSeconds;
    if (recruitIn_ <= 0.0) {
      recruitNext(game);
    }
  }
  if (rokResetAt_ > 0.0 && now >= rokResetAt_) {
    rokResetAt_ = 0.0;
    rokDown_.fill(false);
    for (const char* id : kRok) {
      game.setDown(id, false);
    }
  }
  if (!game.multiball()) {
    hypeHeld_ = false;
  }
  if (duel_) {
    hype_ = std::max(0.0, hype_ - kDuelDrain * PackGame::kStepSeconds);
    if (hype_ <= 0.0) {
      endDuel(game, 0);
    } else if (now >= duelUntil_) {
      endDuel(game, hype_ >= 50.0 ? kDuelSurvive : 0);
    }
  } else if (!game.ballAwaitingLaunch() && !encoreBall_) {
    hypeIdle_ += PackGame::kStepSeconds;
    if (hypeIdle_ > kHypeIdle) {
      hype_ = std::max(0.0, hype_ - kHypeDecay * PackGame::kStepSeconds);
    }
  }
  if (postUntil_ > 0.0 && now >= postUntil_) {
    postDown(game);
  }
  if (finale_) {
    if (now >= finaleUntil_) {
      endFinale(game, true);
    } else if (now >= spotUntil_) {
      spot_ = (spot_ + 1) % kSpots;
      spotUntil_ = now + kSpotSeconds;
    }
  }
  if (encore_ && now >= encoreUntil_) {
    encore_ = false;
    tell(game, "mode:encore_expired");
  }
}

void VoltageFang::toys(PackGame& game) {
  // presentation.continuousToyMotion: the record goes faster with every one of
  // the band who is there, and presentation.ballTrails: so do the balls' trails.
  static constexpr std::array<float, 4> kRecord{14.0F, 24.0F, 36.0F, 48.0F};
  static constexpr PackGame::Turn kRecordPace{.seconds = 0.65F, .ease = Ease::OutCubic};
  static constexpr PackGame::Turn kArmPace{.seconds = 0.45F, .ease = Ease::InOutSine};
  const bool big = fullBand_ || duel_ || finale_;
  const int here = fullBand_ ? 4 : std::clamp(band(), 1, 4);
  game.spinSprite("toy_vinyl_platter",
                  duel_     ? 78.0F
                  : finale_ ? kRecord.back()
                            : kRecord[static_cast<std::size_t>(here - 1)],
                  kRecordPace);
  game.setTrailStage(finale_ ? 4 : here - 1);
  game.bobSprite("toy_kaiju_head", 2.0F, 0.65F);
  game.turnSprite("toy_vinyl_tonearm", big ? 22.0F : 0.0F, kArmPace);
  const bool toggle = big && static_cast<int>(game.seconds() * 1.8 * 2.0) % 2 == 0;
  if (toggle != cheering_) {
    cheering_ = toggle;
    for (const char* id : kCheering) {
      game.showFrame(id, toggle ? 1 : -1);
    }
  }
  if (kickedAt_ > 0.0 && game.seconds() - kickedAt_ > 0.3) {
    kickedAt_ = -10.0;
    game.showFrame(kKickback, -1);
  }
}

void VoltageFang::step(PackGame& game) {
  if (loaded_) {
    restore(game);
  }
  const double now = game.seconds();
  // A tilt gives up the encore: the game is over.
  if ((chantAt_ > 0.0 || launchAt_ > 0.0 || encoreBall_) && game.tilted()) {
    chantAt_ = launchAt_ = 0.0;
    encore_ = false;
    game.finishGame();
    return;
  }
  if (chantAt_ > 0.0 && now >= chantAt_) {
    chantAt_ = 0.0;
    launchAt_ = now + kChantSeconds;
    common(game);
    game.setValue("band", std::int64_t{1 + everCount()});
    game.setValue("seconds", std::int64_t{3});
    game.raiseMoment("multiball_start:encore_chant");
  }
  if (launchAt_ > 0.0 && now >= launchAt_) {
    launchAt_ = 0.0;
    encore_ = true;
    encoreBall_ = true;
    encoreUntil_ = now + kEncoreSeconds;
    ovations_ = 0;
    game.serveLastBall();
    game.saveBall(kEncoreSave);
    tellSeconds(game, "mode_start:encore_ball", kEncoreSeconds);
  }
  if (gateArmed_) {
    for (std::size_t slot = 0; slot < 8; ++slot) {
      const auto ball = game.ballAt(slot);
      if (ball && ball->position.x > 450.0F && ball->position.y < 596.0F) {
        gateArmed_ = false;
        game.raiseMoment("gate_plunger_exit");
        break;
      }
    }
  }
  // The plunger's draw, which is gone by the time the launch is heard. It is
  // full after a second.
  if (skillArmed_) {
    pulled_ = static_cast<double>(game.plungerPull());
  }
  if (!game.gameOver() && !game.tilted()) {
    spinners(game);
    timers(game);
    // A queued band waits for its recruit's line, a ball in play, and every
    // other multiball but a duel just over.
    if (fullBandDue_ && fullBandWait_ <= 0.0 && !duel_ && !finale_ && !encoreBall_ &&
        (game.multiball() ? afterDuel_ : !game.ballAwaitingLaunch())) {
      startFullBand(game);
    }
    divert(game, duel_ || spotting(KaijuVinyl));
  }
  toys(game);
  paint(game);
}

void VoltageFang::paint(PackGame& game) const {
  const double now = game.seconds();
  const bool waiting = game.ballAwaitingLaunch();
  const auto lamp = [&game](std::string_view id, bool on, double hz = 0.0, bool smooth = true) {
    game.setLamp(id, on ? (hz > 0.0 ? 2 : 1) : 0);
    game.styleLamp(id, on && hz > 0.0 ? LampStyle{hz, smooth, false, {}} : LampStyle{});
  };

  const bool locked = encoreBall_ || finale_;
  const auto wanted = [this, locked](Mate m) { return !recruited_[m] && !locked; };
  const auto soloIs = [this](int step) { return fullBand_ && (solo_ == step || solo_ == 4); };
  const auto spotIs = [this](Spot s) { return finale_ && spot_ == s; };
  const auto arrow = [&](const char* id, bool pulse, bool steady) {
    lamp(id, pulse || steady, pulse ? 2.0 : 0.0);
  };
  const auto ovation = [this](int s) { return encore_ && (ovations_ >> s & 1) == 0; };

  arrow("lamp_shot_crowd_ramp_arrow", wanted(Bass) || soloIs(1) || spotIs(SpotCrowd) || ovation(1),
        spotting(BassRamp));
  arrow("lamp_shot_guitar_ramp_arrow",
        wanted(Guitar) || soloIs(2) || spotIs(SpotGuitar) || ovation(2), spotting(GuitarRamp));
  const bool kaijuLit = wanted(Vocals) || soloIs(3) || spotIs(SpotKaiju) || ovation(3);
  arrow("lamp_shot_kaiju_mouth_arrow", kaijuLit || finaleLit_, spotting(KaijuVinyl));
  // The soundboard's arrow and pips are the finale's and the rider's.
  lamp("lamp_shot_soundboard_arrow", finaleLit_ || riderLit_, 2.0);
  lamp("lamp_shot_soundboard_pip_1", riderLit_, 2.0);
  lamp("lamp_shot_soundboard_pip_2", riderLit_, 2.0);
  arrow("lamp_shot_rok_bank_arrow", wanted(Guitar), false);
  lamp("lamp_kaiju_open", kaijuLit, 2.0);

  const auto pips = [&](const std::string& stem, int reached) {
    lamp(stem + "1", reached >= 1);
    lamp(stem + "2", reached >= 2);
  };
  pips("lamp_shot_crowd_ramp_pip_", rampCounts_[Bass]);
  pips("lamp_shot_guitar_ramp_pip_", rampCounts_[Guitar]);
  pips("lamp_shot_kaiju_mouth_pip_", kaijuHits_);
  pips("lamp_shot_rok_bank_pip_", count(rokDown_));

  // rules.milestoneLampMap
  const auto reached = [this](int which) { return (milestones_ >> which & 1) != 0; };
  lamp("lamp_mode_stage_dive", reached(0) || fullBand_, fullBand_ ? 2.0 : 0.0);
  lamp("lamp_mode_guitar_shred", reached(1) || duel_, duel_ ? 2.0 : 0.0);
  lamp("lamp_mode_drum_solo", reached(2) || pyroLive_, pyroLive_ ? 2.0 : 0.0);
  lamp("lamp_mode_vinyl_scratch", hype_ >= 50.0, hype_ >= 75.0 ? 2.0 : 0.0);
  lamp("lamp_mode_amp_overload", strobe_ > 0.0, 2.0);
  lamp("lamp_mult_2x", groove_ >= 1);
  lamp("lamp_mult_4x", groove_ >= 2);
  lamp("lamp_mult_6x", groove_ >= 3);
  lamp("lamp_mult_8x", groove_ >= 4);
  lamp("lamp_mode_kaiju_roar", !chantUsed_ && everCount() >= 2);
  lamp("lamp_wizard_encore", finaleLit_ || finale_, 2.0);

  lamp("lamp_lock_1", recruited_[Bass], fullBand_ ? 2.0 : 0.0);
  lamp("lamp_lock_2", recruited_[Guitar], fullBand_ ? 2.0 : 0.0);
  lamp("lamp_lock_3", recruited_[Vocals], fullBand_ ? 2.0 : 0.0);
  const int kaiju = recruited_[Vocals] ? 0 : kaijuHits_;
  lamp("lamp_kaiju_charge_1", kaiju >= 1 || spotIs(SpotKaiju));
  lamp("lamp_kaiju_charge_2", kaiju >= 2 || spotIs(SpotKaiju));
  lamp("lamp_kaiju_charge_3", spotIs(SpotKaiju));

  const bool drumSolo = fullBand_ && solo_ == 0;
  const bool opening = !recruited_[Bass] && bandCycle_ == 0 && game.ball() == 1;
  for (std::size_t i = 0; i < 3; ++i) {
    static constexpr std::array<const char*, 3> kDropLamps{"lamp_drop_rok_r", "lamp_drop_rok_o",
                                                           "lamp_drop_rok_k"};
    static constexpr std::array<const char*, 3> kAmpLamps{"lamp_target_amp_a", "lamp_target_amp_m",
                                                          "lamp_target_amp_p"};
    static constexpr std::array<const char*, 3> kSoloLamps{
        "lamp_target_solo_1", "lamp_target_solo_2", "lamp_target_solo_3"};
    lamp(kDropLamps[i], !rokDown_[i]);
    lamp(kAmpLamps[i], ampHit_[i] || opening, opening || count(ampHit_) == 2 ? 2.0 : 0.0);
    lamp(kSoloLamps[i], soloHit_[i], count(soloHit_) == 2 ? 2.0 : 0.0);
  }
  lamp("lamp_target_speaker_hi", speakerHit_[0] || drumSolo, drumSolo ? 2.0 : 0.0);
  lamp("lamp_target_speaker_sub", speakerHit_[1] || drumSolo, drumSolo ? 2.0 : 0.0);
  lamp("lamp_vinyl_boost", hype_ >= 50.0 || drumSolo, drumSolo ? 2.0 : 0.0);
  lamp("flasher_vuk_right", drumSolo, 2.0);
  lamp("flasher_scoop_r", drumSolo, 2.0);

  const int archLit = archLane(game);
  lamp("lamp_roll_amp_skill_1", (waiting || chordUntil_ > now) && archLit == 0);
  lamp("lamp_roll_amp_skill_2", (waiting || chordUntil_ > now) && archLit == 1);
  lamp("lamp_roll_amp_skill_3", (waiting || chordUntil_ > now) && archLit == 2);

  // Blue for the rollovers while the rig is down, gold for its charge while up.
  const auto shots = static_cast<int>((pyroBank_ - kPyroBase) / kPyroCharge);
  const int charged = shots >= 3 ? 3 : (shots + 1) / 2;
  const std::array<const char*, 3> stageLamps{"lamp_roll_stage_1", "lamp_roll_stage_2",
                                              "lamp_roll_stage_3"};
  for (std::size_t i = 0; i < 3; ++i) {
    const bool full = pyroLive_ && shots >= 5;
    const bool on = pyroLive_ ? full || static_cast<int>(i) < charged : stageHit_[i];
    const bool solo = drumSolo && i == 2;
    game.setLamp(stageLamps[i], solo || full ? 2 : (on ? 1 : 0));
    const Rgb colour = pyroLive_ || solo ? Rgb{255, 232, 0} : Rgb{0, 216, 255};
    game.styleLamp(stageLamps[i], LampStyle{solo || full ? 2.0 : 0.0, true, true, colour});
  }

  const std::array<const char*, 3> lanes{"lamp_roll_left_outlane", "lamp_roll_left_inlane",
                                         "lamp_roll_right_inlane"};
  for (std::size_t i = 0; i < 3; ++i) {
    lamp(lanes[i], true);
    const int at = game.spec().findLamp(lanes[i]);
    if (at >= 0) {
      const Lamp& own = game.spec().lamps[static_cast<std::size_t>(at)];
      const Rgb colour{own.red, own.green, own.blue};
      game.runLamp(lanes[i], {true, false, laneFlash_[i] > now ? 1.0F : 0.6F, colour, colour});
    }
  }
  lamp("lamp_kickback_ready", kickback_);
  const bool saving = game.ballSaveLit();
  lamp("lamp_shoot_again", saving || game.extraBalls() > 0, saving ? 2.0 : 0.0);
  lamp("lamp_extra_ball", extraLit_, 2.0);
  lamp("lamp_super_jackpot", (fullBand_ && solo_ == 4) || (encore_ && ovations_ != 15), 2.0);
  const double pick = number(game, "crowdHypeDuel.gains.captivePick", 9.0);
  lamp("lamp_captive_boost",
       spotIs(SpotPick) || (!duel_ && !finale_ && hypeCooldown_ <= 0.0 && hype_ + pick >= 100.0));

  // The chase up the lane while the ball waits on the plunger.
  const int chase = static_cast<int>(now / 0.11) % 4;
  const std::array<const char*, 4> pipsUp{"lamp_plunger_pip_1", "lamp_plunger_pip_2",
                                          "lamp_plunger_pip_3", "lamp_plunger_pip_4"};
  for (std::size_t i = 0; i < pipsUp.size(); ++i) {
    lamp(pipsUp[i], waiting && static_cast<int>(i) == chase);
  }
}

// The design's baselineStatusPriority, the first that holds.
std::string_view VoltageFang::status(const PackGame& game, LiveValues& values) const {
  const auto put = [&values](std::string_view key, std::int64_t number) {
    values.set({key, number, {}});
  };
  const auto say = [&values](std::string_view key, std::string_view words) {
    values.set({key, 0, words});
  };
  const double now = game.seconds();
  const auto left = [&put, now](double until) {
    put("seconds", static_cast<std::int64_t>(std::ceil(std::max(0.0, until - now))));
  };
  const auto next = std::ranges::find(recruited_, false);
  const bool wanting = next != recruited_.end();
  put("ball", game.ball());
  put("balls", game.ballsInPlay());
  put("band", band());
  put("mult", kGroove[static_cast<std::size_t>(groove_)]);
  put("bonus_x", kBonusTimes[static_cast<std::size_t>(bonusStep_)]);
  put("hype", static_cast<std::int64_t>(hype_));
  if (wanting) {
    say("mode_goal", kMateGoals[static_cast<std::size_t>(next - recruited_.begin())]);
  }
  if (finale_) {
    left(finaleUntil_);
    say("station", kSpotNames[static_cast<std::size_t>(spot_)]);
    return "wizardActive";
  }
  if (encore_) {
    left(encoreUntil_);
    return "encoreActive";
  }
  if (fullBand_) {
    // The solo relay's next station. With the super lit every one of the
    // band's pays it, so the spotlight's is named.
    const auto at = static_cast<std::size_t>(solo_ < 4 ? solo_ : spotlight_);
    static constexpr std::array<const char*, kStations> kNext{"DRUMS", "BASS RAMP", "GUITAR RAMP",
                                                              "KAIJU"};
    say("station", kNext[at]);
    say("station_short", kStationShort[at]);
    return "multiballActive";
  }
  if (duel_) {
    left(duelUntil_);
    return "hypeDuelActive";
  }
  if (strobe_ > 0.0) {
    put("seconds", static_cast<std::int64_t>(std::ceil(strobe_)));
    return "ampStrobeActive";
  }
  const bool begun = band() > 1 || ampHits_ > 0 || kaijuHits_ > 0 ||
                     std::ranges::any_of(rampCounts_, [](int n) { return n > 0; });
  if (wanting && begun && !encoreBall_) {
    return "bandProgressActive";
  }
  if (pyroLive_) {
    put("points", pyroBank_);
    return "risingPyroActive";
  }
  return "idleTableTelemetry";
}

}  // namespace

std::unique_ptr<TableScript> makeVoltageFang() { return std::make_unique<VoltageFang>(); }

}  // namespace pinball::pack
