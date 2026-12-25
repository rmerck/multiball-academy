// Voltage Fang Festival, "Build the Monster Band". The numbers are the
// design's (layout.json "rules", design.md). Where the design does not settle
// something it is marked "GAP" for its designer and, where the rules can run
// without it, left out.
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
constexpr const char* kSong = "main";
constexpr float kStemFade = 0.22F;  // rules.musicLayers.beatQuantizedFadeMs
// Two beats at 148 a minute: audio.json fadeOutBeats.
constexpr float kStemFadeOut = 0.81F;

// Stations of the band, in the order the spotlight goes round them.
enum Station : int { Drums = 0, BassMan, GuitarMan, Singer, kStations };
constexpr std::array<const char*, kStations> kStationNames{"DRUMS", "BASS", "GUITAR", "VOCALS"};
// The finale's spotlight goes round these.
enum Spot : int { GuitarRamp = 0, CrowdRamp, Kaiju, Snare, Pick, kSpots };
constexpr std::array<const char*, kSpots> kSpotNames{"GUITAR RAMP", "CROWD RAMP", "REX",
                                                     "DRUMS", "GUITAR PICK"};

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
constexpr Vec2 kKickbackAt{64.0F, 848.0F};
constexpr float kKickbackSpeed = 1380.0F;

constexpr std::array<int, 5> kGroove{1, 2, 4, 6, 8};
constexpr int kDrumHitsPerStep = 10;
constexpr std::array<int, 6> kBonusTimes{1, 2, 3, 4, 6, 8};
constexpr std::array<std::int64_t, 3> kCombo{300'000, 750'000, 1'800'000};
constexpr double kComboSeconds = 3.6;
constexpr std::array<std::int64_t, 4> kSoloPoints{1'400'000, 1'800'000, 2'200'000, 2'600'000};
constexpr std::array<const char*, 4> kSoloMoments{"jackpot:solo_drums", "jackpot:solo_bass",
                                                  "jackpot:solo_guitar", "jackpot:solo_vocals"};
constexpr int kDrumSoloHits = 4;
constexpr std::int64_t kBandSuper = 6'000'000;
constexpr std::int64_t kBandSuperStep = 1'500'000;
constexpr std::array<std::int64_t, 3> kPyroHits{550'000, 1'100'000, 3'400'000};
constexpr double kPyroSeconds = 18.0;
constexpr double kPyroEnding = 5.0;
constexpr std::array<std::int64_t, 4> kFinaleJackpots{2'000'000, 3'500'000, 5'000'000,
                                                      7'500'000};
constexpr double kFinaleSeconds = 45.0;
constexpr double kSpotSeconds = 8.0;
constexpr double kDuelSeconds = 24.0;
constexpr double kChantSeconds = 3.24;
constexpr double kEncoreSeconds = 15.0;
constexpr std::int64_t kOvation = 3'000'000;
constexpr double kSkillSeconds = 6.0;
constexpr double kArchHz = 1.15;
constexpr double kHypeIdle = 5.0;
constexpr double kHypeDecay = 2.0;

enum Perk : int { InstantBandmate, AmpStrobe, PyroRig, ShieldGroove, CrowdSurf, kPerks };
constexpr std::array<const char*, kPerks> kPerkNames{
    "INSTANT BANDMATE", "AMP STROBE 2X", "PYRO RIG LIVE", "SHIELD + GROOVE", "CROWD SURF 1.5M"};
constexpr std::array<std::int64_t, kPerks> kPerkPoints{750'000, 500'000, 450'000, 550'000,
                                                       1'500'000};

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

 private:
  // What a switch is worth with the groove and the 2X timers in it.
  [[nodiscard]] std::int64_t twice(const PackGame& game) const {
    // The encore's 2X is "all shots". GAP: what the Amp Strobe's "2X scoring"
    // covers; it doubles the same shots here, and no jackpot or flat award.
    return (game.seconds() < strobeUntil_ ? 2 : 1) * (encore_ ? 2 : 1);
  }
  void base(PackGame& game, std::int64_t points) const {
    game.addScore(static_cast<std::uint64_t>(
        points * kGroove[static_cast<std::size_t>(groove_)] * twice(game)));
  }
  static void flat(PackGame& game, std::int64_t points) {
    game.addScore(static_cast<std::uint64_t>(points));
  }
  [[nodiscard]] int band() const { return 1 + count(recruited_); }
  void common(PackGame& game) const {
    game.setValue("band", std::int64_t{band()});
    game.setValue("hype", static_cast<std::int64_t>(hype_));
    game.setValue("mult", std::int64_t{kGroove[static_cast<std::size_t>(groove_)]});
    game.setValue("bonus_x", std::int64_t{kBonusTimes[static_cast<std::size_t>(bonusStep_)]});
    game.setValue("canisters", std::int64_t{pyroHits_});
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
  void tellSeconds(PackGame& game, std::string_view moment, double seconds) const {
    game.setValue("seconds", static_cast<std::int64_t>(std::ceil(std::max(0.0, seconds))));
    tell(game, moment);
  }

  void newBall(PackGame& game);
  void drained(PackGame& game);
  void tilted(PackGame& game);
  // A switch scored: the finale pays it its own way. `spot` is its place in
  // the finale's round, or -1.
  void hit(PackGame& game, std::int64_t points, int spot = -1);
  // Hype from a shot: `normal` in single play, `duel` while the duel runs.
  void pump(PackGame& game, double normal, double duel);
  void combo(PackGame& game, Shot shot);
  void station(PackGame& game, Station which);
  void progress(PackGame& game, Mate mate);
  void recruit(PackGame& game, Mate mate, bool paid = true);
  void resetBand(PackGame& game);
  void milestone(PackGame& game, int which);
  void addGroove(PackGame& game);
  void addBonusX() { bonusStep_ = std::min(bonusStep_ + 1, static_cast<int>(kBonusTimes.size()) - 1); }
  void lightRider(PackGame& game) {
    riderLit_ = true;
    tell(game, "mode:backstage_lit");
  }
  void armKickback(PackGame& game) {
    if (!kickback_) {
      kickback_ = true;
      tell(game, "mode:kickback_lit");
    }
  }
  void raisePyro(PackGame& game);
  void lowerPyro(PackGame& game);
  void pyroHit(PackGame& game);
  void rokDrop(PackGame& game, std::size_t which);
  void ampTarget(PackGame& game, std::size_t which);
  void soloTarget(PackGame& game, std::size_t which);
  void speaker(PackGame& game, std::size_t which);
  void rok(PackGame& game);
  void amp(PackGame& game);
  void rotateSpotlight(PackGame& game);
  void post(PackGame& game, double seconds);
  void postDown(PackGame& game);
  void divert(PackGame& game, bool open);
  void scoop(PackGame& game);
  void backstage(PackGame& game);
  void startFullBand(PackGame& game);
  void endFullBand(PackGame& game, bool finished);
  void startDuel(PackGame& game);
  void endDuel(PackGame& game, bool won);
  void startFinale(PackGame& game);
  void endFinale(PackGame& game, bool finished);
  void spinners(PackGame& game);
  void timers(PackGame& game);
  void toys(PackGame& game);
  void paint(PackGame& game) const;

  // The band.
  std::array<bool, kMates> recruited_{};
  std::array<int, kMates> progress_{};
  int recruitedEver_ = 0;  // A bit per bandmate recruited this game.
  int bandCycle_ = 0;      // Full Band Multiballs started this game.
  bool fullBandDue_ = false;
  bool fullBand_ = false;
  int solo_ = 0;  // Steps of the relay done; 4: the super is lit; 5: had.
  int drumSolo_ = 0;
  std::uint64_t fullBandFrom_ = 0;

  // Multipliers, bonus and combos.
  int groove_ = 0;  // Into kGroove.
  int drumHits_ = 0;
  int bonusStep_ = 0;  // Into kBonusTimes.
  double strobeUntil_ = 0.0;
  int combo_ = 0;
  int lastShot_ = NoShot;
  double comboUntil_ = 0.0;
  int ramps_ = 0;  // This ball, for the bonus:
  int drops_ = 0;
  int standups_ = 0;
  int rollovers_ = 0;
  int drums_ = 0;
  int slams_ = 0;
  bool bonusLost_ = false;

  // Hype and the spotlight.
  double hype_ = 0.0;
  double hypeIdle_ = 0.0;  // Since it was last pumped.
  bool duel_ = false;
  double duelUntil_ = 0.0;
  std::uint64_t duelFrom_ = 0;
  int spotlight_ = -1;  // A Station; -1 until it first turns.
  int turns_ = 0;       // Spinner turns towards the next rotation.

  // The pyro rig, post, diverter and kickback.
  int pyroHits_ = 0;
  double pyroUntil_ = 0.0;  // 0 until it is up.
  bool pyroWarned_ = false;
  bool pyroLive_ = false;
  double postUntil_ = 0.0;
  bool diverterOpen_ = false;
  bool kickback_ = true;
  double kickedAt_ = -10.0;
  std::array<bool, 3> ampHit_{};
  std::array<bool, 3> soloHit_{};
  std::array<bool, 2> speakerHit_{};
  std::array<bool, 3> stageHit_{};
  std::array<double, 3> laneFlash_{};
  double rokResetAt_ = 0.0;

  // Backstage, extra ball, milestones and the finale.
  bool riderLit_ = false;
  int bag_ = 0;  // A bit per perk already dealt from this bag.
  int milestones_ = 0;  // A bit each: full band, sold out, pyro.
  bool extraLit_ = false;
  bool extraDone_ = false;
  bool finaleLit_ = false;
  bool finale_ = false;
  double finaleUntil_ = 0.0;
  std::uint64_t finaleFrom_ = 0;
  int spot_ = 0;  // A Spot.
  double spotUntil_ = 0.0;
  int finaleHits_ = 0;

  // The skill shot.
  bool skillArmed_ = false;
  double skillUntil_ = 0.0;
  int skillTurns_ = 0;

  // The last ball's encore.
  bool chantUsed_ = false;
  double chantAt_ = 0.0;    // When the chant begins, or 0.
  double launchAt_ = 0.0;   // When the encore ball is launched, or 0.
  bool encore_ = false;     // The 2X timer is running.
  bool encoreBall_ = false; // The ball in play is the encore's.
  double encoreUntil_ = 0.0;
  int ovations_ = 0;  // A bit per station paid.

  // Little things.
  std::array<int, 2> halfTurns_{};
  bool fed_ = false;  // The kaiju swallowed it: the VUK is not a shot.
  bool gateArmed_ = false;
  bool cheering_ = false;
};

void VoltageFang::archive(Archive& a) {
  a(recruited_);
  a(progress_);
  a(recruitedEver_);
  a(bandCycle_);
  a(fullBandDue_);
  a(fullBand_);
  a(solo_);
  a(drumSolo_);
  a(fullBandFrom_);
  a(groove_);
  a(drumHits_);
  a(bonusStep_);
  a(strobeUntil_);
  a(combo_);
  a(lastShot_);
  a(comboUntil_);
  a(ramps_);
  a(drops_);
  a(standups_);
  a(rollovers_);
  a(drums_);
  a(slams_);
  a(bonusLost_);
  a(hype_);
  a(hypeIdle_);
  a(duel_);
  a(duelUntil_);
  a(duelFrom_);
  a(spotlight_);
  a(turns_);
  a(pyroHits_);
  a(pyroUntil_);
  a(pyroWarned_);
  a(pyroLive_);
  a(postUntil_);
  a(diverterOpen_);
  a(kickback_);
  a(kickedAt_);
  a(ampHit_);
  a(soloHit_);
  a(speakerHit_);
  a(stageHit_);
  a(laneFlash_);
  a(rokResetAt_);
  a(riderLit_);
  a(bag_);
  a(milestones_);
  a(extraLit_);
  a(extraDone_);
  a(finaleLit_);
  a(finale_);
  a(finaleUntil_);
  a(finaleFrom_);
  a(spot_);
  a(spotUntil_);
  a(finaleHits_);
  a(skillArmed_);
  a(skillUntil_);
  a(skillTurns_);
  a(chantUsed_);
  a(chantAt_);
  a(launchAt_);
  a(encore_);
  a(encoreBall_);
  a(encoreUntil_);
  a(ovations_);
  a(halfTurns_);
  a(fed_);
  a(gateArmed_);
  a(cheering_);
  // Numbers that are used to look things up.
  if (groove_ < 0 || groove_ >= static_cast<int>(kGroove.size()) || bonusStep_ < 0 ||
      bonusStep_ >= static_cast<int>(kBonusTimes.size()) || combo_ < 0 || combo_ > 3 ||
      solo_ < 0 || solo_ > 5 || spotlight_ < -1 || spotlight_ >= kStations || spot_ < 0 ||
      spot_ >= kSpots || pyroHits_ < 0 || pyroHits_ >= static_cast<int>(kPyroHits.size()) ||
      finaleHits_ < 0 || bag_ < 0 || bag_ >= (1 << kPerks) || drumHits_ < 0 || turns_ < 0 ||
      bandCycle_ < 0 || !(hype_ >= 0.0 && hype_ <= 100.0)) {
    a.fail();
  }
}

void VoltageFang::newBall(PackGame& game) {
  for (std::size_t i = 0; i < kRok.size(); ++i) {
    game.setDown(kRok[i], false);
  }
  rokResetAt_ = 0.0;
  skillArmed_ = true;
  skillUntil_ = 0.0;
  skillTurns_ = 0;
  fed_ = false;
}

void VoltageFang::hit(PackGame& game, std::int64_t points, int spot) {
  if (!finale_) {
    base(game, points);
    return;
  }
  if (spot != spot_) {
    flat(game, 50'000);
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
  hypeIdle_ = 0.0;
  if (duel_) {
    hype_ = std::min(100.0, hype_ + duel);
    if (hype_ >= 100.0) {
      endDuel(game, true);
    }
    return;
  }
  if (normal <= 0.0) {
    return;
  }
  const double before = hype_;
  hype_ = std::min(100.0, hype_ + normal);
  // Only one multiball at a time: it waits one short of full.
  if (hype_ >= 100.0 && (game.multiball() || finale_ || fullBandDue_ || encoreBall_)) {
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
  // GAP: whether one shot twice running chains. It does not here.
  if (combo_ > 0 && now < comboUntil_ && shot != lastShot_) {
    ++combo_;
    const std::uint64_t before = game.score();
    base(game, kCombo[static_cast<std::size_t>(combo_ - 2)]);
    game.setValue("count", std::int64_t{combo_});
    game.setValue("points", static_cast<std::int64_t>(game.score() - before));
    const bool grand = combo_ == 4;
    tell(game, grand ? "combo:grand" : "combo:step", game.score() - before);
    if (grand) {
      combo_ = 0;
    }
  } else {
    combo_ = 1;
  }
  lastShot_ = shot;
  comboUntil_ = now + kComboSeconds;
}

// A shot at one of the band: its solo, the super, or the encore's ovation.
void VoltageFang::station(PackGame& game, Station which) {
  game.setWords("station", kStationNames[static_cast<std::size_t>(which)]);
  if (encore_ && (ovations_ >> which & 1) == 0) {
    ovations_ |= 1 << which;
    award(game, "bonus:standing_ovation", kOvation);
  }
  if (!fullBand_) {
    return;
  }
  if (solo_ == 4) {
    // GAP: whether and when the relay starts again after the super; nothing
    // more is lit. GAP: what "each cycle" counts; multiballs started here.
    award(game, "jackpot:band_super", kBandSuper + kBandSuperStep * (bandCycle_ - 1));
    solo_ = 5;
  } else if (which == solo_) {
    if (which == Drums && ++drumSolo_ < kDrumSoloHits) {
      return;
    }
    award(game, kSoloMoments[static_cast<std::size_t>(solo_)],
          kSoloPoints[static_cast<std::size_t>(solo_)]);
    ++solo_;
  }
}

void VoltageFang::progress(PackGame& game, Mate mate) {
  // GAP: whether shots recruit during the encore; they do not.
  if (recruited_[mate] || encoreBall_ || chantAt_ > 0.0) {
    return;
  }
  const bool later = bandCycle_ > 0;
  const int needed = mate == Vocals ? (later ? 2 : 1) : (later ? 3 : 2);
  if (mate == Vocals) {
    game.raiseMoment("lock:kaiju_charge");
  }
  if (++progress_[mate] >= needed) {
    recruit(game, mate);
    return;
  }
  game.setWords("station", kStationNames[mate + 1]);
  game.setValue("left", std::int64_t{needed - progress_[mate]});
  tell(game, "mode:band_progress");
}

void VoltageFang::recruit(PackGame& game, Mate mate, bool paid) {
  if (recruited_[mate]) {
    return;
  }
  recruited_[mate] = true;
  progress_[mate] = 0;
  recruitedEver_ |= 1 << mate;
  game.setTrack(kSong, kStems[mate], true, At::Beat, kStemFade);
  if (paid) {
    flat(game, 750'000);
  }
  tell(game, kRecruitMoments[mate], paid ? 750'000 : 0);
  const int mates = count(recruited_);
  if (mates == 3) {
    fullBandDue_ = true;
  }
  if (mates == 2) {
    raisePyro(game);
  }
}

void VoltageFang::resetBand(PackGame& game) {
  for (std::size_t i = 0; i < kMates; ++i) {
    if (recruited_[i]) {
      game.setTrack(kSong, kStems[i], false, At::Beat, kStemFadeOut);
    }
  }
  recruited_.fill(false);
  progress_.fill(0);
  fullBandDue_ = false;
}

void VoltageFang::milestone(PackGame& game, int which) {
  if ((milestones_ >> which & 1) != 0) {
    return;
  }
  milestones_ |= 1 << which;
  const int earned = std::popcount(static_cast<unsigned>(milestones_));
  if (earned == 2) {
    if (extraDone_) {
      award(game, "bonus:encore_reserve", 2'500'000);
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

void VoltageFang::raisePyro(PackGame& game) {
  // A strict fuse: one already up is left as it is.
  if (pyroLive_) {
    return;
  }
  pyroLive_ = true;
  pyroHits_ = 0;
  pyroUntil_ = 0.0;
  pyroWarned_ = false;
  game.raise(kPyro);
  game.setValue("left", std::int64_t{3});
  tellSeconds(game, "tower_rise", kPyroSeconds);
}

void VoltageFang::lowerPyro(PackGame& game) {
  game.lower(kPyro);
  pyroLive_ = false;
  pyroHits_ = 0;
  pyroUntil_ = 0.0;
}

void VoltageFang::pyroHit(PackGame& game) {
  if (!pyroLive_) {
    return;
  }
  ++slams_;
  hit(game, 0);
  if (pyroHits_ + 1 < static_cast<int>(kPyroHits.size())) {
    flat(game, kPyroHits[static_cast<std::size_t>(pyroHits_)]);
    ++pyroHits_;
    return;
  }
  // The curtain blast: the sweep of both banks, a groove step, a milestone.
  lowerPyro(game);
  addGroove(game);
  award(game, "bonus:tower_super", kPyroHits.back());
  for (std::size_t i = 0; i < kRok.size(); ++i) {
    if (!game.isDown(kRok[i])) {
      game.setDown(kRok[i], true);
      if (std::ranges::all_of(kRok, [&game](const char* id) { return game.isDown(id); })) {
        rok(game);
      }
      break;
    }
  }
  if (const auto unhit = std::ranges::find(ampHit_, false); unhit != ampHit_.end()) {
    *unhit = true;
    if (count(ampHit_) == 3) {
      amp(game);
    }
  }
  milestone(game, 2);
}

void VoltageFang::rok(PackGame& game) {
  base(game, 220'000);
  addBonusX();
  game.setValue("points", std::int64_t{220'000});
  tell(game, "bank:rok");
  lightRider(game);
  if (!encoreBall_) {
    recruit(game, Guitar);
  }
  rokResetAt_ = game.seconds() + 0.6;
}

void VoltageFang::amp(PackGame& game) {
  ampHit_.fill(false);
  base(game, 300'000);
  game.setValue("points", std::int64_t{300'000});
  tell(game, "bank:amp");
  if (!encoreBall_) {
    recruit(game, Bass);
  }
}

void VoltageFang::rokDrop(PackGame& game, std::size_t) {
  ++drops_;
  hit(game, 20'000);
  pump(game, 0.0, 4.0);
  if (std::ranges::all_of(kRok, [&game](const char* id) { return game.isDown(id); }) &&
      rokResetAt_ == 0.0) {
    rok(game);
  }
}

void VoltageFang::ampTarget(PackGame& game, std::size_t which) {
  ++standups_;
  hit(game, 14'000);
  pump(game, 0.0, 4.0);
  ampHit_[which] = true;
  if (count(ampHit_) == 3) {
    amp(game);
  }
}

void VoltageFang::soloTarget(PackGame& game, std::size_t which) {
  ++standups_;
  hit(game, 14'000);
  pump(game, 0.0, 4.0);
  soloHit_[which] = true;
  if (count(soloHit_) == 3) {
    soloHit_.fill(false);
    base(game, 340'000);
    game.setValue("points", std::int64_t{340'000});
    tell(game, "bank:solo");
    armKickback(game);
    lightRider(game);
  }
}

void VoltageFang::speaker(PackGame& game, std::size_t which) {
  ++standups_;
  hit(game, 16'000);
  pump(game, 14.0, 4.0);
  speakerHit_[which] = true;
  if (count(speakerHit_) == 2) {
    speakerHit_.fill(false);
    base(game, 360'000);
    game.setValue("points", std::int64_t{360'000});
    tell(game, "bank:speakers");
    rotateSpotlight(game);
  }
}

// Round the stations of those who are in the band. GAP: what its "3X"
// triples (a station's base, its recruit, its solo or all its scoring), so it
// is shown and nothing is tripled.
void VoltageFang::rotateSpotlight(PackGame& game) {
  int next = spotlight_;
  for (int i = 0; i < kStations; ++i) {
    next = (next + 1) % kStations;
    if (next == Drums || recruited_[static_cast<std::size_t>(next - 1)]) {
      break;
    }
  }
  spotlight_ = next;
  game.setWords("station", kStationNames[static_cast<std::size_t>(next)]);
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

// GAP: the design also opens it for a spotlight "on the Vinyl
// Turntable", which is none of the spotlight's four stations. Only the duel
// opens it here.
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

void VoltageFang::backstage(PackGame& game) {
  riderLit_ = false;
  if (bag_ == (1 << kPerks) - 1) {
    bag_ = 0;
  }
  // The only clock a script has, stirred, chooses among what is left.
  std::uint64_t mixed = game.stepCount() * 0x9E3779B97F4A7C15ULL;
  mixed ^= mixed >> 29;
  int pick = static_cast<int>(mixed % static_cast<std::uint64_t>(
                                          kPerks - std::popcount(static_cast<unsigned>(bag_))));
  int perk = 0;
  for (; perk < kPerks; ++perk) {
    if ((bag_ >> perk & 1) == 0 && pick-- == 0) {
      break;
    }
  }
  bag_ |= 1 << perk;
  std::int64_t points = kPerkPoints[static_cast<std::size_t>(perk)];
  if (perk == InstantBandmate && fullBand_) {
    points = 1'200'000;
  } else if (perk == PyroRig && pyroLive_) {
    points = 900'000;
  }
  game.setWords("perk", kPerkNames[static_cast<std::size_t>(perk)]);
  award(game, "mode_start:backstage_rider", points);
  switch (perk) {
    case InstantBandmate:
      // GAP: whether the recruit's 750,000 is paid beside the perk's; it is not.
      if (!fullBand_) {
        const auto next = std::ranges::find(recruited_, false);
        if (next != recruited_.end()) {
          recruit(game, static_cast<Mate>(next - recruited_.begin()), false);
        }
      }
      break;
    case AmpStrobe:
      strobeUntil_ = game.seconds() + 18.0;
      tellSeconds(game, "mode:amp_strobe", 18.0);
      break;
    case PyroRig:
      raisePyro(game);
      break;
    case ShieldGroove:
      post(game, 16.0);
      addGroove(game);
      addBonusX();
      break;
    default:
      pump(game, 35.0, 0.0);
      break;
  }
}

void VoltageFang::scoop(PackGame& game) {
  if (finaleLit_ && !game.multiball() && !encoreBall_) {
    startFinale(game);
    return;
  }
  if (finale_) {
    hit(game, 0);
  } else if (extraLit_) {
    extraLit_ = false;
    extraDone_ = true;
    game.awardExtraBall();
  } else if (riderLit_) {
    backstage(game);
  } else {
    base(game, 60'000);
    pump(game, 10.0, 4.0);
  }
}

void VoltageFang::startFullBand(PackGame& game) {
  fullBandDue_ = false;
  fullBand_ = true;
  ++bandCycle_;
  solo_ = 0;
  drumSolo_ = 0;
  fullBandFrom_ = game.score();
  common(game);
  game.startMultiball(3, "full_band");
  game.saveBall(14.0);
  armKickback(game);
  raisePyro(game);
}

void VoltageFang::endFullBand(PackGame& game, bool finished) {
  fullBand_ = false;
  if (finished) {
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
  hype_ = 75.0;
  common(game);
  game.setValue("seconds", static_cast<std::int64_t>(kDuelSeconds));
  game.startMultiball(2, "hype_duel");
  game.saveBall(10.0);
  divert(game, true);
}

void VoltageFang::endDuel(PackGame& game, bool won) {
  duel_ = false;
  divert(game, false);
  if (won) {
    // GAP: where the meter stands after a win; it is left as it was.
    award(game, "mode_complete:hype_duel", 4'200'000);
    milestone(game, 1);
  } else {
    hype_ = 25.0;
    game.setValue("total", static_cast<std::int64_t>(game.score() - duelFrom_));
    tell(game, "mode:hype_duel_fade");
  }
}

void VoltageFang::startFinale(PackGame& game) {
  finaleLit_ = false;
  finale_ = true;
  finaleUntil_ = game.seconds() + kFinaleSeconds;
  finaleFrom_ = game.score();
  finaleHits_ = 0;
  spot_ = GuitarRamp;
  spotUntil_ = game.seconds() + kSpotSeconds;
  common(game);
  game.setValue("seconds", static_cast<std::int64_t>(kFinaleSeconds));
  game.setValue("balls", std::int64_t{4});
  game.startMultiball(4);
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
  resetBand(game);
}

void VoltageFang::tilted(PackGame& game) {
  bonusLost_ = true;
  strobeUntil_ = 0.0;
  combo_ = 0;
  if (fullBand_) {
    endFullBand(game, false);
  }
  if (duel_) {
    duel_ = false;
    hype_ = 25.0;
  }
  if (finale_) {
    endFinale(game, false);
  }
  encore_ = false;
  skillArmed_ = false;
  skillUntil_ = 0.0;
  divert(game, false);
  lowerPyro(game);
  postUntil_ = 0.0;
  game.setDown(kPost, true);
}

void VoltageFang::drained(PackGame& game) {
  // Balls lost together end a multiball without its own event.
  if (fullBand_) {
    endFullBand(game, true);
  }
  if (duel_) {
    endDuel(game, false);
  }
  if (finale_) {
    endFinale(game, true);
  }
  const bool wasEncore = encoreBall_;
  encore_ = false;
  encoreBall_ = false;
  if (!wasEncore && !bonusLost_) {
    const std::int64_t sum = ramps_ * 20'000 + count(recruited_) * 45'000 + drops_ * 6'500 +
                             standups_ * 4'500 + rollovers_ * 3'000 + drums_ * 1'500 +
                             slams_ * 45'000;
    const int times = kBonusTimes[static_cast<std::size_t>(bonusStep_)];
    flat(game, sum * times);
    game.setValue("base", sum);
    game.setValue("total", sum * times);
    tell(game, "bonus", static_cast<std::uint64_t>(sum * times));
    // Once a game, the crowd calls a band of three or more back.
    if (game.lastBallDrained() && !chantUsed_ &&
        std::popcount(static_cast<unsigned>(recruitedEver_)) >= 2) {
      chantUsed_ = true;
      chantAt_ = game.seconds() + game.bonusCountSeconds();
      game.deferEnd();
    }
  }
  bonusLost_ = false;
  groove_ = 0;
  drumHits_ = 0;
  bonusStep_ = 0;
  strobeUntil_ = 0.0;
  combo_ = 0;
  ramps_ = drops_ = standups_ = rollovers_ = drums_ = slams_ = 0;
  hype_ = std::min(hype_, 25.0);
  divert(game, false);
  lowerPyro(game);
  postDown(game);
}

void VoltageFang::event(PackGame& game, std::string_view name) {
  if (name == "start") {
    game.playMusic("main");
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
    if (fullBand_) {
      endFullBand(game, true);
    }
    if (duel_) {
      endDuel(game, false);
    }
    if (finale_) {
      endFinale(game, true);
    }
    return;
  }
  if (name == "launch") {
    gateArmed_ = true;
    if (skillArmed_) {
      skillArmed_ = false;
      skillUntil_ = game.seconds() + kSkillSeconds;
      skillTurns_ = 0;
    }
    return;
  }
  if (name.starts_with("flip:")) {
    // "Cancels on first flipper", taken at its word: spins not yet paid are
    // lost. GAP: whether 4 to 9 spins should be paid at the flip, without
    // which the gold soundcheck asks for no flip in six seconds.
    skillUntil_ = 0.0;
    skillTurns_ = 0;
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
      hit(game, 6'500, id == "bumper_drum_snare" ? Snare : -1);
      if (++drumHits_ >= kDrumHitsPerStep) {
        drumHits_ = 0;
        addGroove(game);
      }
      pump(game, 0.0, 4.0);
      station(game, Drums);
    } else if (id == "sling_amp_right") {
      hit(game, 3'000);
      pump(game, 0.0, 4.0);
    } else if (const int rokAt = placeOf(kRok, id); rokAt >= 0) {
      rokDrop(game, static_cast<std::size_t>(rokAt));
    } else if (const int ampAt = placeOf(kAmp, id); ampAt >= 0) {
      ampTarget(game, static_cast<std::size_t>(ampAt));
    } else if (const int soloAt = placeOf(kSolo, id); soloAt >= 0) {
      soloTarget(game, static_cast<std::size_t>(soloAt));
    } else if (const int speakerAt = placeOf(kSpeakers, id); speakerAt >= 0) {
      speaker(game, static_cast<std::size_t>(speakerAt));
    } else if (id == "captive_guitar_pick") {
      hit(game, 45'000, Pick);
      pump(game, 16.0, 4.0);
    } else if (id == kPyro) {
      pyroHit(game);
    }
    return;
  }

  if (what == "rail") {
    const bool guitar = id == "ramp_guitar_fretboard";
    if (!guitar && id != "ramp_crowd_surf") {
      return;
    }
    ++ramps_;
    hit(game, 90'000, guitar ? GuitarRamp : CrowdRamp);
    // The truss return is the far end of the same path.
    game.raiseMoment(guitar ? "rail:rail_truss_left" : "rail:rail_truss_right");
    station(game, guitar ? GuitarMan : BassMan);
    progress(game, guitar ? Guitar : Bass);
    pump(game, 10.0, 18.0);
    combo(game, guitar ? ShotGuitar : ShotCrowd);
    return;
  }

  if (what == "enter") {
    if (const int arch = placeOf(kArch, id); arch >= 0) {
      ++rollovers_;
      hit(game, 6'000);
      pump(game, 0.0, 4.0);
      const int lit = static_cast<int>(game.seconds() * kArchHz) % 3;
      if (skillUntil_ > game.seconds() && arch == lit) {
        skillUntil_ = 0.0;
        award(game, "skill_shot:arch_chord", 550'000);
        pump(game, 25.0, 0.0);
      }
    } else if (const int stage = placeOf(kStage, id); stage >= 0) {
      ++rollovers_;
      hit(game, 6'000);
      pump(game, 0.0, 4.0);
      if (!pyroLive_) {
        stageHit_[static_cast<std::size_t>(stage)] = true;
        if (count(stageHit_) == 3) {
          stageHit_.fill(false);
          base(game, 160'000);
          addBonusX();
          game.setValue("points", std::int64_t{160'000});
          tell(game, "bank:stage_lights");
        }
      }
    } else if (const int lane = placeOf(kLower, id); lane >= 0) {
      ++rollovers_;
      hit(game, 6'000);
      pump(game, 0.0, 4.0);
      laneFlash_[static_cast<std::size_t>(lane)] = game.seconds() + 0.35;
    } else if (id == kKickback) {
      if (kickback_) {
        kickback_ = false;
        kickedAt_ = game.seconds();
        game.kickBalls(kKickbackAt, 26.0F, {0.0F, -kKickbackSpeed});
        game.showFrame(kKickback, 1);
      } else {
        game.muteEvent();  // Its sound and show are for a save.
      }
    } else if (placeOf(kSpinners, id) >= 0) {
      if (finale_) {
        hit(game, 0);  // GAP: per pass or per half turn; per pass.
      }
      combo(game, id == kSpinners[0] ? ShotLeftSpin : ShotVinyl);
    } else if (id == "hole_kaiju_mouth") {
      fed_ = true;
      game.raiseMoment("lock:kaiju_fed");
      if (finaleLit_ && !game.multiball() && !encoreBall_) {
        startFinale(game);
        return;
      }
      hit(game, 80'000, Kaiju);
      station(game, Singer);
      progress(game, Vocals);
      pump(game, 0.0, 22.0);
      combo(game, ShotKaiju);
    } else if (id == "hole_stage_vuk") {
      if (fed_) {
        fed_ = false;  // Only on its way out.
        return;
      }
      hit(game, 45'000);
      pump(game, 0.0, 4.0);
      combo(game, ShotVuk);
    } else if (id == "hole_soundboard_scoop") {
      scoop(game);
    }
  }
}

// Spinners pay by the half turn, and their whole turns move the spotlight and
// count for the soundcheck.
void VoltageFang::spinners(PackGame& game) {
  constexpr float kTurn = 6.2831853F;
  for (std::size_t i = 0; i < kSpinners.size(); ++i) {
    const int element = game.spec().findElement(kSpinners[i]);
    if (element < 0) {
      continue;
    }
    const float angle = game.spinnerAngle(static_cast<std::size_t>(element));
    // A turn is counted as its second half passes.
    for (; halfTurns_[i] < static_cast<int>(angle / (kTurn / 2.0F)); ++halfTurns_[i]) {
      if (game.tilted()) {
        continue;
      }
      if (!finale_) {
        base(game, 3'500);
      }
      pump(game, 3.0, 3.0);
      if (halfTurns_[i] % 2 == 0) {
        continue;
      }
      // GAP: "every 8 spinner turns" (layout.json) or half-turns (design.md);
      // turns, of either spinner.
      if (i == 1 && skillUntil_ > game.seconds() && ++skillTurns_ == 10) {
        skillUntil_ = game.seconds();
      }
      if (++turns_ >= 8) {
        turns_ = 0;
        rotateSpotlight(game);
      }
    }
  }
}

void VoltageFang::timers(PackGame& game) {
  const double now = game.seconds();
  if (skillUntil_ > 0.0 && now >= skillUntil_) {
    skillUntil_ = 0.0;
    if (skillTurns_ >= 4) {
      const bool super = skillTurns_ >= 10;
      award(game, super ? "skill_shot:super" : "skill_shot:soundcheck",
            super ? 1'750'000 : 950'000);
      recruit(game, Bass);
      if (super) {
        strobeUntil_ = now + 15.0;
        tellSeconds(game, "mode:amp_strobe", 15.0);
      }
    }
    skillTurns_ = 0;
  }
  if (rokResetAt_ > 0.0 && now >= rokResetAt_) {
    rokResetAt_ = 0.0;
    for (const char* id : kRok) {
      game.setDown(id, false);
    }
  }
  if (!duel_ && !game.ballAwaitingLaunch() && !encoreBall_) {
    hypeIdle_ += PackGame::kStepSeconds;
    if (hypeIdle_ > kHypeIdle) {
      hype_ = std::max(0.0, hype_ - kHypeDecay * PackGame::kStepSeconds);
    }
  }
  if (duel_) {
    hype_ = std::max(0.0, hype_ - 8.0 * PackGame::kStepSeconds);
    if (hype_ <= 0.0) {
      endDuel(game, false);
    } else if (now >= duelUntil_) {
      endDuel(game, true);
    }
  }
  if (pyroLive_) {
    // The fuse burns from when the rig is up, multiball or not.
    const int element = game.spec().findElement(kPyro);
    if (pyroUntil_ == 0.0) {
      if (element >= 0 && game.riserHeight(static_cast<std::size_t>(element)) >= 1.0F) {
        pyroUntil_ = now + kPyroSeconds;
      }
    } else if (now >= pyroUntil_) {
      lowerPyro(game);
    } else if (!pyroWarned_ && now >= pyroUntil_ - kPyroEnding) {
      pyroWarned_ = true;
      tellSeconds(game, "tower_ending", kPyroEnding);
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
  if (encore_ && now >= encoreUntil_ && launchAt_ == 0.0) {
    encore_ = false;
    tell(game, "mode:encore_expired");
  }
}

void VoltageFang::toys(PackGame& game) {
  const bool big = fullBand_ || duel_ || finale_;
  game.spinSprite("toy_vinyl_platter", big ? 48.0F : 14.0F);
  game.turnSprite("toy_vinyl_tonearm", big ? 22.0F : 0.0F);
  const bool toggle = (fullBand_ || duel_ || finale_) &&
                      static_cast<int>(game.seconds() * 1.8 * 2.0) % 2 == 0;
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
  const double now = game.seconds();
  if (chantAt_ > 0.0 && now >= chantAt_) {
    chantAt_ = 0.0;
    launchAt_ = now + kChantSeconds;
    common(game);
    game.setValue("band", std::int64_t{1 + std::popcount(static_cast<unsigned>(recruitedEver_))});
    game.setValue("seconds", std::int64_t{3});
    game.raiseMoment("multiball_start:encore_chant");
  }
  // A tilt while the crowd chants ends the game: there is no ball to drain.
  if ((chantAt_ > 0.0 || launchAt_ > 0.0) && game.tilted()) {
    chantAt_ = launchAt_ = 0.0;
    game.finishGame();
    return;
  }
  if (launchAt_ > 0.0 && now >= launchAt_) {
    launchAt_ = 0.0;
    encore_ = true;
    encoreBall_ = true;
    encoreUntil_ = now + kEncoreSeconds;
    ovations_ = 0;
    game.serveLastBall();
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
  if (!game.gameOver() && !game.tilted()) {
    spinners(game);
    timers(game);
    if (fullBandDue_ && !game.multiball() && !finale_ && !encoreBall_) {
      startFullBand(game);
    }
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

  const auto wanted = [this](Mate m) { return !recruited_[m] && !encoreBall_; };
  const auto soloIs = [this](int step) { return fullBand_ && (solo_ == step || solo_ == 4); };
  const auto spotIs = [this](Spot s) { return finale_ && spot_ == s; };
  const auto arrow = [&](const char* id, bool pulse, bool steady) {
    lamp(id, pulse || steady, pulse ? 2.0 : 0.0);
  };
  const auto ovation = [this](Station s) { return encore_ && (ovations_ >> s & 1) == 0; };

  arrow("lamp_shot_crowd_ramp_arrow",
        wanted(Bass) || soloIs(1) || spotIs(CrowdRamp) || ovation(BassMan), spotlight_ == BassMan);
  arrow("lamp_shot_guitar_ramp_arrow",
        wanted(Guitar) || soloIs(2) || spotIs(GuitarRamp) || ovation(GuitarMan),
        spotlight_ == GuitarMan);
  const bool kaijuLit = wanted(Vocals) || soloIs(3) || spotIs(Kaiju) || ovation(Singer);
  arrow("lamp_shot_kaiju_mouth_arrow", kaijuLit || finaleLit_, spotlight_ == Singer);
  arrow("lamp_shot_soundboard_arrow", finaleLit_, false);
  arrow("lamp_shot_rok_bank_arrow", wanted(Guitar), false);
  lamp("lamp_kaiju_open", kaijuLit, 2.0);

  const auto pips = [&](const std::string& stem, int reached) {
    lamp(stem + "1", reached >= 1);
    lamp(stem + "2", reached >= 2);
  };
  pips("lamp_shot_crowd_ramp_pip_", progress_[Bass]);
  pips("lamp_shot_guitar_ramp_pip_", progress_[Guitar]);
  pips("lamp_shot_kaiju_mouth_pip_", progress_[Vocals]);
  const int down = static_cast<int>(
      std::ranges::count_if(kRok, [&game](const char* id) { return game.isDown(id); }));
  pips("lamp_shot_rok_bank_pip_", down);
  // The soundboard's pips have nothing to count in the design.
  pips("lamp_shot_soundboard_pip_", 0);

  // GAP: which of the left column's five lamps is which milestone and which
  // hype tier. None is lit until the design says.
  lamp("lamp_mult_2x", groove_ >= 1);
  lamp("lamp_mult_4x", groove_ >= 2);
  lamp("lamp_mult_6x", groove_ >= 3);
  lamp("lamp_mult_8x", groove_ >= 4);
  lamp("lamp_mode_kaiju_roar",
       !chantUsed_ && std::popcount(static_cast<unsigned>(recruitedEver_)) >= 2);
  lamp("lamp_wizard_encore", finaleLit_ || finale_, 2.0);

  lamp("lamp_lock_1", recruited_[Bass], fullBand_ ? 2.0 : 0.0);
  lamp("lamp_lock_2", recruited_[Guitar], fullBand_ ? 2.0 : 0.0);
  lamp("lamp_lock_3", recruited_[Vocals], fullBand_ ? 2.0 : 0.0);
  const int charge = recruited_[Vocals] ? 0 : progress_[Vocals];
  lamp("lamp_kaiju_charge_1", charge >= 1 || spotIs(Kaiju));
  lamp("lamp_kaiju_charge_2", charge >= 2 || spotIs(Kaiju));
  lamp("lamp_kaiju_charge_3", spotIs(Kaiju));

  for (std::size_t i = 0; i < 3; ++i) {
    static constexpr std::array<const char*, 3> kDropLamps{
        "lamp_drop_rok_r", "lamp_drop_rok_o", "lamp_drop_rok_k"};
    static constexpr std::array<const char*, 3> kAmpLamps{
        "lamp_target_amp_a", "lamp_target_amp_m", "lamp_target_amp_p"};
    static constexpr std::array<const char*, 3> kSoloLamps{
        "lamp_target_solo_1", "lamp_target_solo_2", "lamp_target_solo_3"};
    lamp(kDropLamps[i], !game.isDown(kRok[i]));
    lamp(kAmpLamps[i], ampHit_[i], count(ampHit_) == 2 ? 2.0 : 0.0);
    lamp(kSoloLamps[i], soloHit_[i], count(soloHit_) == 2 ? 2.0 : 0.0);
  }
  lamp("lamp_target_speaker_hi", speakerHit_[0] || duel_, duel_ ? 2.0 : 0.0);
  lamp("lamp_target_speaker_sub", speakerHit_[1] || duel_, duel_ ? 2.0 : 0.0);

  const int archLit = static_cast<int>(now * kArchHz) % 3;
  lamp("lamp_roll_amp_skill_1", (waiting || skillUntil_ > now) && archLit == 0);
  lamp("lamp_roll_amp_skill_2", (waiting || skillUntil_ > now) && archLit == 1);
  lamp("lamp_roll_amp_skill_3", (waiting || skillUntil_ > now) && archLit == 2);

  const std::array<const char*, 3> stageLamps{"lamp_roll_stage_1", "lamp_roll_stage_2",
                                              "lamp_roll_stage_3"};
  for (std::size_t i = 0; i < 3; ++i) {
    const bool armed = static_cast<int>(i) >= pyroHits_;
    lamp(stageLamps[i], pyroLive_ ? armed : stageHit_[i]);
    // Gold while they count canisters, blue while they count rollovers.
    if (pyroLive_) {
      game.styleLamp(stageLamps[i], LampStyle{0.0, false, true, {255, 232, 0}});
    } else {
      game.styleLamp(stageLamps[i], LampStyle{0.0, false, true, {0, 216, 255}});
    }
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
  lamp("lamp_extra_ball", extraLit_ || riderLit_, 2.0);
  lamp("lamp_super_jackpot", (fullBand_ && solo_ == 4) || (encore_ && ovations_ != 15), 2.0);
  lamp("lamp_vinyl_boost", hype_ >= 50.0 || duel_, duel_ ? 2.0 : 0.0);
  lamp("lamp_captive_boost", spotIs(Pick) || (!duel_ && !finale_ && hype_ + 16.0 >= 100.0));

  // The chase up the lane while the ball waits on the plunger.
  const int chase = static_cast<int>(now / 0.11) % 4;
  const std::array<const char*, 4> pipsUp{"lamp_plunger_pip_1", "lamp_plunger_pip_2",
                                          "lamp_plunger_pip_3", "lamp_plunger_pip_4"};
  for (std::size_t i = 0; i < pipsUp.size(); ++i) {
    lamp(pipsUp[i], waiting && static_cast<int>(i) == chase);
  }
}

}  // namespace

std::unique_ptr<TableScript> makeVoltageFang() { return std::make_unique<VoltageFang>(); }

}  // namespace pinball::pack
