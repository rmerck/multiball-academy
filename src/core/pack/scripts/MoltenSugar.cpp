// Molten Sugar Kingdom, the volcanic candy foundry. The numbers are the
// design's (layout.json "rules" and design.md, 3.7d). Where the design does not
// settle something it is marked "GAP" for its designer, with what was chosen.
#include "core/pack/scripts/MoltenSugar.hpp"

#include <algorithm>
#include <array>
#include <cmath>
#include <cstddef>
#include <cstdint>
#include <string_view>

#include "core/pack/Archive.hpp"
#include "core/pack/PackGame.hpp"

namespace pinball::pack {

namespace {

enum Batch : std::size_t { Caramel, Magma, Citrus, Fudge, kBatches };
constexpr std::array<const char*, kBatches> kBatchNames{"CARAMEL GLAZE", "MAGMA BRITTLE",
                                                        "CITRUS CANDY", "ROYAL FUDGE"};
constexpr std::array<const char*, kBatches> kBatchLamps{
    "lamp_batch_caramel_glaze", "lamp_batch_magma_brittle", "lamp_batch_citrus_crystals",
    "lamp_batch_royal_fudge"};
constexpr std::array<std::int64_t, kBatches> kBases{2'000'000, 2'500'000, 3'000'000, 3'500'000};
constexpr std::int64_t kBlendCap = 60'000'000;
constexpr std::int64_t kPotStart = 3'000'000;

// What makes a shot for the Sugar Chain.
enum class Shot : int { None = -1, Licorice, Jump, Arch, Cauldron, Vent, Spinner, Golem, Captive };
constexpr std::array<std::int64_t, 5> kChain{250'000, 500'000, 1'000'000, 2'000'000, 3'000'000};
constexpr std::array<const char*, 4> kChainMoments{"combo:chain_2x", "combo:chain_3x",
                                                   "combo:chain_5x", "combo:chain_8x"};
constexpr std::array<const char*, 4> kChainLamps{"lamp_chain_2x", "lamp_chain_3x",
                                                 "lamp_chain_5x", "lamp_chain_8x"};
constexpr double kChainSeconds = 5.0;

// The playfield's lit corridors, by their lamps' names.
enum Corridor : std::size_t { CauldronArch, Gorge, Licorice, GolemCore, Jump, Vent, kCorridors };
constexpr std::array<const char*, kCorridors> kCorridorNames{
    "cauldron_arch", "gorge_bumpers", "licorice_ramp", "golem_core", "cauldron_jump",
    "overboil_vent"};
// Where Shatter's gold lanes go round, two at a time (the design's pool, in its
// order). The golem's own is left out: its core is the other jackpot. The arch
// stands for the lava arch alone, not the cauldron behind it.
constexpr std::array<Corridor, 5> kShardLanes{Licorice, Jump, CauldronArch, Vent, Gorge};

constexpr std::array<const char*, 5> kBumpers{"bumper_lava_orange", "bumper_berry_pink",
                                              "bumper_mint_turq", "bumper_lemon_rogue",
                                              "bumper_lower_kicker"};
constexpr std::array<const char*, 3> kGolem{"target_golem_left_fist", "target_golem_chest_core",
                                            "target_golem_right_fist"};
constexpr std::array<const char*, 3> kGolemLamps{"lamp_target_golem_left_fist",
                                                 "lamp_target_golem_chest_core",
                                                 "lamp_target_golem_right_fist"};
constexpr std::array<const char*, 3> kFud{"drop_fud_f", "drop_fud_u", "drop_fud_d"};
constexpr std::array<const char*, 3> kFudLamps{"lamp_drop_fud_f", "lamp_drop_fud_u",
                                               "lamp_drop_fud_d"};
constexpr std::array<const char*, 4> kBake{"target_bake_b", "target_bake_a", "target_bake_k",
                                           "target_bake_e"};
constexpr std::array<const char*, 4> kBakeLamps{"lamp_target_bake_b", "lamp_target_bake_a",
                                                "lamp_target_bake_k", "lamp_target_bake_e"};
constexpr std::array<const char*, 2> kCaldera{"target_caldera_1", "target_caldera_2"};
constexpr std::array<const char*, 2> kCalderaLamps{"lamp_target_caldera_1",
                                                   "lamp_target_caldera_2"};
constexpr std::array<const char*, 3> kHot{"roll_hot_h", "roll_hot_o", "roll_hot_t"};
constexpr std::array<const char*, 3> kHotLamps{"lamp_roll_hot_h", "lamp_roll_hot_o",
                                               "lamp_roll_hot_t"};
constexpr std::array<const char*, 3> kGauge{"roll_gauge_low", "roll_gauge_mid",
                                            "roll_gauge_high"};
constexpr std::array<const char*, 3> kGaugeLamps{"lamp_roll_gauge_low", "lamp_roll_gauge_mid",
                                                 "lamp_roll_gauge_high"};
constexpr std::array<int, 6> kYield{1, 2, 4, 6, 9, 12};
constexpr std::array<const char*, 5> kYieldLamps{"lamp_mult_2x", "lamp_mult_4x", "lamp_mult_6x",
                                                 "lamp_mult_9x", "lamp_mult_12x"};
constexpr std::array<const char*, 3> kHeatLamps{"lamp_overboil_2x", "lamp_overboil_4x",
                                                "lamp_overboil_6x"};
constexpr std::array<const char*, 4> kTemperLamps{"lamp_anvil_strike_1", "lamp_anvil_strike_2",
                                                  "lamp_anvil_strike_3", "lamp_anvil_strike_4"};
constexpr std::array<const char*, 4> kThermoLamps{"lamp_thermo_1", "lamp_thermo_2",
                                                  "lamp_thermo_3", "lamp_thermo_4"};
constexpr std::array<const char*, 4> kPlungerLamps{"lamp_plunger_pip_1", "lamp_plunger_pip_2",
                                                   "lamp_plunger_pip_3", "lamp_plunger_pip_4"};

constexpr const char* kAnvil = "rising_lava_anvil";
constexpr const char* kPost = "post_magma_save";
constexpr const char* kDiverter = "diverter_lava_gate";
constexpr float kDiverterTurn = 76.0F;  // From 32 degrees to 108.
// How the toys move: presentation.toyMotion, and the gear's speeds in toys.
constexpr PackGame::Turn kDiverterPace{0.12F, Ease::OutCubic};
constexpr PackGame::Turn kCrownPace{0.24F, Ease::OutBack};
constexpr float kCrownOpen = -28.0F;
constexpr const char* kKickback = "kickback_caramel_left";
constexpr const char* kSpinner = "spinner_peppermint_gorge";
constexpr Vec2 kKickbackAt{104.0F, 774.0F};
constexpr Vec2 kKickbackWay{0.96F, 0.28F};

constexpr double kSpinnerSaysEvery = 0.75;  // Seconds between its batch callouts.
constexpr double kOverboilSeconds = 15.0;
constexpr double kOverboilWarn = 4.0;
constexpr double kPostSeconds = 8.0;
constexpr double kDivertSeconds = 8.0;
constexpr double kBankSeconds = 1.2;
constexpr double kAnvilAfterLaunch = 0.8;
// The launch skill shots go by rules.skillShotSweetSpot and skillShotForgeSnap.
constexpr double kGaugeZoneSeconds = 1.2;  // targetSelection: one zone's turn.
constexpr double kHoldSlack = 1e-4;        // The draw is summed step by step.
struct HoldBand {
  const char* min;
  const char* max;
  const char* sensors;
  double from;
  double to;
};
constexpr std::array<HoldBand, 3> kBands{{
    {"skillShotSweetSpot.holdBandsSec.low.minSec", "skillShotSweetSpot.holdBandsSec.low.maxSec",
     "skillShotSweetSpot.spatialFallbackSensors.low", 0.30, 0.56},
    {"skillShotSweetSpot.holdBandsSec.mid.minSec", "skillShotSweetSpot.holdBandsSec.mid.maxSec",
     "skillShotSweetSpot.spatialFallbackSensors.mid", 0.56, 0.78},
    {"skillShotSweetSpot.holdBandsSec.high.minSec", "skillShotSweetSpot.holdBandsSec.high.maxSec",
     "skillShotSweetSpot.spatialFallbackSensors.high", 0.78, 1.00},
}};
constexpr double kShatterSave = 8.0;
constexpr double kCalderaSave = 8.0;
constexpr double kSparkSave = 8.0;
constexpr double kWizardSave = 22.0;
constexpr double kFrenzySeconds = 45.0;
constexpr int kMostBalls = 5;
constexpr int kMostInOverlap = 3;  // While Shatter and Caldera run together.
constexpr int kExtraBallsMost = 1;
constexpr int kCoreHitsAWave = 4;
// magmaThermometer.incrementsPct: what each thing adds to the thermometer.
constexpr int kHeatBumper = 2;
constexpr int kHeatHalfTurn = 1;
constexpr int kHeatTarget = 2;  // Standups, drops and the captive cube.
constexpr int kHeatShot = 4;    // Ramps and holes.
constexpr int kHeatChain = 5;
constexpr int kHeatVentAlone = 4;  // overboilNoBatchReadyAward.
constexpr std::int64_t kReserve = 4'500'000;

// Where the finale stands.
enum class Finale : int { None, Battle, Frenzy, Cooldown };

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

class MoltenSugar final : public TableScript {
 public:
  void event(PackGame& game, std::string_view name) override;
  void step(PackGame& game) override;
  void archive(Archive& a) override;
  void resumed(PackGame& game) override { common(game); }
  [[nodiscard]] bool hearsTouches() const noexcept override { return true; }
  [[nodiscard]] std::string_view status(const PackGame& game,
                                        LiveValues& values) const override;

 private:
  static void pay(PackGame& game, std::int64_t points) {
    game.addScore(static_cast<std::uint64_t>(points));
  }
  // An everyday switch: in the Cataclysm each pays its frenzy instead.
  void everyday(PackGame& game, std::int64_t points) const {
    pay(game, finale_ == Finale::Frenzy ? 250'000 * std::int64_t{frenzy_} : points);
  }
  [[nodiscard]] int total() const { return heat_ + temper_ - 1; }
  [[nodiscard]] bool anyReady() const { return count(ready_) > 0; }
  [[nodiscard]] bool primed() const { return thermo_ >= 100 && !caldera_; }
  [[nodiscard]] bool hot(const PackGame& game) const {
    return overboilUntil_ > 0.0 || game.multiball();
  }
  [[nodiscard]] bool golemOpen() const {
    return shatter_ && count(cracked_) == static_cast<int>(cracked_.size());
  }
  void common(PackGame& game) const {
    game.setValue("heat", std::int64_t{heat_});
    game.setValue("temper", std::int64_t{temper_});
    game.setValue("total_x", std::int64_t{total()});
    game.setValue("pot", pot_);
    game.setValue("wave", std::int64_t{wave_});
    game.setValue("thermo", std::int64_t{thermo_});
    game.setValue("hp", std::int64_t{hp_});
    game.setValue("bonus_x", std::int64_t{kYield[static_cast<std::size_t>(yield_)]});
  }
  void tell(PackGame& game, std::string_view moment, std::uint64_t points = 0) const {
    common(game);
    game.raiseMoment(moment, points);
  }
  // A flat award and the moment that shows it.
  void award(PackGame& game, std::string_view moment, std::int64_t points) const {
    pay(game, points);
    game.setValue("points", points);
    tell(game, moment, static_cast<std::uint64_t>(points));
  }

  void newBall(PackGame& game);
  void drained(PackGame& game);
  void tilted(PackGame& game);
  // Anything on the lower playfield: it settles the plunge and lets the anvil
  // up for a new ball.
  void lower(PackGame& game);
  void small(PackGame& game, const std::string& what);
  // The gauge zone a pull beginning now would lock.
  [[nodiscard]] int target(const PackGame& game) const;
  void choose(const PackGame& game, std::string_view side);
  void launched(PackGame& game);
  // The plunger's draw, which is gone by the time the launch is heard.
  void plunger(const PackGame& game);
  // A sensor past the lane: the launch band or the zone's own sensor pays.
  void passed(PackGame& game, std::string_view id);
  void settleSkill(PackGame& game);
  void paySkill(PackGame& game);
  void touched(PackGame& game, std::string_view flipper);
  void hit(PackGame& game, std::string_view id);
  void entered(PackGame& game, std::string_view id);
  void rail(PackGame& game, std::string_view id);
  void bumper(PackGame& game, std::size_t which);
  void golem(PackGame& game, std::size_t which);
  void fudDrop(PackGame& game);
  void bake(PackGame& game, std::size_t which);
  void cube(PackGame& game);
  void anvil(PackGame& game);
  void cauldron(PackGame& game);
  void vent(PackGame& game);
  void arch(PackGame& game);
  void halfTurn(PackGame& game);
  void letter(PackGame& game);
  void hotLetters(PackGame& game);
  // Progress for a batch. `each` is what one of this source gives.
  void fill(PackGame& game, Batch which, int pct, int each, std::int64_t points = 0,
            bool spun = false);
  [[nodiscard]] int lowestIncomplete() const;
  void pour(PackGame& game);
  void stoke(PackGame& game);
  void heatUp(PackGame& game, int pct);
  void chain(PackGame& game, Shot shot);
  void corridor(PackGame& game, Corridor which);
  void shard(PackGame& game, Corridor which);
  void volcano(PackGame& game);
  void raiseAnvil(PackGame& game);
  void lowerAnvil(PackGame& game);
  void armKickback(PackGame& game);
  void lightExtra(PackGame& game);
  // True if this shot began the finale.
  bool startWizard(PackGame& game);
  bool startCaldera(PackGame& game);
  void startShatter(PackGame& game);
  void endShatter();
  void endCaldera();
  void bossHit(PackGame& game);
  void victoryLap(PackGame& game);
  // A ramp in the finale: a boss hit, or in the Cataclysm a victory lap.
  bool finaleShot(PackGame& game);
  void endWizard(PackGame& game, bool won);
  void spinner(PackGame& game);
  void timers(PackGame& game);
  void mechanisms(PackGame& game);
  void paint(PackGame& game) const;

  // The batches.
  std::array<int, kBatches> progress_{};
  std::array<bool, kBatches> ready_{};
  std::array<bool, kBatches> poured_{};  // In this cycle of four.
  int batchesTotal_ = 0;                 // Poured this game.
  // The multipliers and the pot.
  int heat_ = 1;
  double overboilUntil_ = 0.0;
  bool overboilWarned_ = false;
  int temper_ = 1;
  std::int64_t pot_ = kPotStart;
  // The thermometer and Caldera Overflow.
  int thermo_ = 0;
  bool caldera_ = false;
  int calderaShots_ = 0;
  int calderaLevel_ = 1;
  // The golem and Shatter.
  std::array<bool, 3> cracked_{};
  bool shatter_ = false;
  int shatters_ = 0;  // Started this game.
  int wave_ = 1;
  int coreHits_ = 0;
  bool doubled_ = false;
  int lane_ = 0;  // Into kShardLanes: the first of the two lit.
  std::array<bool, 2> laneLit_{};
  // The finale.
  int wizardBatches_ = 0;
  bool shatterDone_ = false;
  bool forged_ = false;
  bool wizardLit_ = false;
  Finale finale_ = Finale::None;
  int hp_ = 100;
  int frenzy_ = 1;
  double frenzyUntil_ = 0.0;
  std::uint64_t wizardFrom_ = 0;
  // Sugar Chain.
  int chain_ = 0;
  double chainUntil_ = 0.0;
  int chainShot_ = static_cast<int>(Shot::None);
  int side_ = -1;  // The flipper side the ball last came from.
  int chainSide_ = -1;
  // H-O-T and the bonus.
  std::array<bool, 3> hot_{};
  int yield_ = 0;  // Into kYield.
  int spinCount_ = 0;
  int halfTurns_ = 0;
  int ramps_ = 0;  // This ball, for the bonus:
  int batches_ = 0;
  int targets_ = 0;
  int bumpers_ = 0;
  int spins_ = 0;
  int strikes_ = 0;
  bool bonusLost_ = false;
  std::array<int, kCorridors> shots_{};
  // Banks, mechanisms and the kicker.
  std::array<bool, 4> baked_{};
  std::array<bool, 2> fudge_{};  // B-A-K-E and F-U-D have given their half.
  std::array<bool, 2> calderaHit_{};
  bool fudCleared_ = false;
  double bakeResetAt_ = 0.0;
  double fudResetAt_ = 0.0;
  double postUntil_ = 0.0;
  bool postUp_ = false;
  double divertUntil_ = 0.0;
  bool diverterOpen_ = false;
  bool kickback_ = false;
  int cubes_ = 0;  // Towards the kickback, round three.
  // When the spinner last announced a batch's progress.
  double spinnerSaidAt_ = -100.0;
  // Extra balls.
  int extraLit_ = 0;
  int extraEarned_ = 0;
  // The plunge.
  bool armed_ = false;      // A ball waits to be launched.
  int choice_ = -1;         // The zone a flipper chose; else it sweeps.
  int aim_ = -1;            // The zone locked while the plunger is drawn.
  float held_ = 0.0F;       // Seconds it has been drawn.
  int gauge_ = -1;          // The locked zone, until the launch is settled.
  int band_ = -1;           // The band the launch was held for.
  double launchedAt_ = -100.0;
  bool full_ = false;       // A full plunge: a Forge Snap may still come.
  bool snapping_ = false;   // Only flip_mid_right touched since the launch.
  bool snapTouched_ = false;
  bool anvilDue_ = false;   // A new ball lets the anvil up once it is in play.
  bool fromJump_ = false;   // The next cauldron entry ends a Cauldron Jump.
};

void MoltenSugar::archive(Archive& a) {
  a(progress_);
  a(ready_);
  a(poured_);
  a(batchesTotal_);
  a(spinnerSaidAt_);
  a(heat_);
  a(overboilUntil_);
  a(overboilWarned_);
  a(temper_);
  a(pot_);
  a(thermo_);
  a(caldera_);
  a(calderaShots_);
  a(calderaLevel_);
  a(cracked_);
  a(shatter_);
  a(shatters_);
  a(wave_);
  a(coreHits_);
  a(doubled_);
  a(lane_);
  a(laneLit_);
  a(wizardBatches_);
  a(shatterDone_);
  a(forged_);
  a(wizardLit_);
  a(finale_);
  a(hp_);
  a(frenzy_);
  a(frenzyUntil_);
  a(wizardFrom_);
  a(chain_);
  a(chainUntil_);
  a(chainShot_);
  a(side_);
  a(chainSide_);
  a(hot_);
  a(yield_);
  a(spinCount_);
  a(halfTurns_);
  a(ramps_);
  a(batches_);
  a(targets_);
  a(bumpers_);
  a(spins_);
  a(strikes_);
  a(bonusLost_);
  a(shots_);
  a(baked_);
  a(calderaHit_);
  a(fudCleared_);
  a(bakeResetAt_);
  a(fudResetAt_);
  a(postUntil_);
  a(postUp_);
  a(divertUntil_);
  a(diverterOpen_);
  a(kickback_);
  a(cubes_);
  a(extraLit_);
  a(extraEarned_);
  a(armed_);
  a(choice_);
  a(aim_);
  a(held_);
  a(gauge_);
  a(band_);
  a(launchedAt_);
  a(full_);
  a(fudge_);
  a(snapping_);
  a(snapTouched_);
  a(anvilDue_);
  a(fromJump_);
  // Numbers that are used to look things up.
  if (heat_ < 1 || heat_ > 4 || temper_ < 1 || temper_ > 5 || yield_ < 0 ||
      yield_ >= static_cast<int>(kYield.size()) || chain_ < 0 || thermo_ < 0 || thermo_ > 100 ||
      calderaLevel_ < 1 || calderaLevel_ > 4 || wave_ < 1 || lane_ < 0 ||
      lane_ >= static_cast<int>(kShardLanes.size()) || frenzy_ < 1 || frenzy_ > 4 || hp_ < 0 ||
      hp_ > 100 || finale_ < Finale::None || finale_ > Finale::Cooldown || gauge_ < -1 ||
      gauge_ > 2 || choice_ < -1 || choice_ > 2 || aim_ < -1 || aim_ > 2 || band_ < -1 ||
      band_ > 2 || pot_ < 0 ||
      std::ranges::any_of(progress_, [](int p) { return p < 0 || p > 100; })) {
    a.fail();
  }
}

void MoltenSugar::event(PackGame& game, std::string_view name) {
  const std::size_t colon = name.find(':');
  const std::string_view what = name.substr(0, colon);
  const std::string_view id = colon == std::string_view::npos ? "" : name.substr(colon + 1);
  if (what == "touch") {
    game.muteEvent();  // Only the rules care which flipper it was.
    touched(game, id);
  } else if (name == "ball") {
    newBall(game);
  } else if (what == "flip") {
    choose(game, id);
  } else if (name == "launch") {
    launched(game);
  } else if (name == "tilt") {
    tilted(game);
  } else if (name == "drain") {
    drained(game);
  } else if (name == "multiballEnd") {
    endShatter();
    endCaldera();
    if (finale_ == Finale::Battle) {
      endWizard(game, false);
    } else if (finale_ == Finale::Cooldown) {
      endWizard(game, true);
    }
  } else if (what == "hit") {
    hit(game, id);
  } else if (what == "enter") {
    entered(game, id);
  } else if (what == "rail") {
    rail(game, id);
  } else if (what == "back") {
    small(game, "rampRollback");
    tell(game, "ramp_rollback");
  }
  common(game);
}

void MoltenSugar::step(PackGame& game) {
  plunger(game);
  if (!game.tilted()) {
    spinner(game);
    timers(game);
  }
  mechanisms(game);
  paint(game);
}

void MoltenSugar::newBall(PackGame& game) {
  armed_ = true;
  choice_ = aim_ = gauge_ = band_ = -1;
  held_ = 0.0F;
  full_ = false;
  snapping_ = false;
  side_ = -1;
  fromJump_ = false;
  bakeResetAt_ = fudResetAt_ = 0.0;
  baked_ = {};
  calderaHit_ = {};
  fudCleared_ = false;
  for (const char* drop : kFud) {
    game.setDown(drop, false);
  }
  anvilDue_ = anyReady() || thermo_ >= 100;
}

void MoltenSugar::touched(PackGame& game, std::string_view flipper) {
  side_ = flipper == "flip_left" || flipper == "flip_left_wing" ? 0 : 1;
  if (flipper == "flip_mid_right") {
    snapTouched_ = true;
  } else {
    snapping_ = false;
  }
  // The ball has come down: what it reached is what it reached.
  if (gauge_ >= 0) {
    settleSkill(game);
  }
}

void MoltenSugar::lower(PackGame& game) {
  if (gauge_ >= 0) {
    settleSkill(game);
  }
  if (anvilDue_) {
    anvilDue_ = false;
    raiseAnvil(game);
  }
}

int MoltenSugar::target(const PackGame& game) const {
  return choice_ >= 0 ? choice_ : static_cast<int>(game.seconds() / kGaugeZoneSeconds) % 3;
}

void MoltenSugar::choose(const PackGame& game, std::string_view side) {
  if (!armed_ || aim_ >= 0 || !game.ballAwaitingLaunch()) {
    return;
  }
  // GAP: a flipper's choice stops the sweep for this ball, left going down the
  // gauge and right going up it.
  choice_ = (target(game) + (side == "left" ? 2 : 1)) % 3;
}

void MoltenSugar::plunger(const PackGame& game) {
  if (!armed_) {
    return;
  }
  const float pull = game.plungerPull();
  if (pull <= 0.0F) {
    aim_ = -1;  // Let go of by the system: nothing was fired.
  } else if (aim_ < 0) {
    aim_ = target(game);
  }
  held_ = pull;
}

void MoltenSugar::launched(PackGame& game) {
  if (!armed_) {
    return;
  }
  armed_ = false;
  launchedAt_ = game.seconds();
  gauge_ = aim_ >= 0 ? aim_ : target(game);
  const double held = static_cast<double>(held_) + kHoldSlack;
  band_ = -1;
  for (std::size_t i = 0; i < kBands.size(); ++i) {
    if (held >= game.rule(kBands[i].min).number(kBands[i].from)) {
      band_ = static_cast<int>(i);
    }
  }
  full_ = held >= game.rule("skillShotForgeSnap.minPlungeHoldSec").number(0.78);
  snapping_ = true;
  snapTouched_ = false;
  aim_ = choice_ = -1;
  held_ = 0.0F;
}

void MoltenSugar::passed(PackGame& game, std::string_view id) {
  if (gauge_ < 0) {
    return;
  }
  bool own = false;
  for (const Json& sensor :
       game.rule(kBands[static_cast<std::size_t>(gauge_)].sensors).items()) {
    own |= sensor.string("") == id;
  }
  if (own || band_ == gauge_) {
    paySkill(game);
  }
}

// A lower switch or a flipper: the ball is down, and only the band can pay.
void MoltenSugar::settleSkill(PackGame& game) {
  if (band_ == gauge_) {
    paySkill(game);
  }
  gauge_ = -1;
}

void MoltenSugar::paySkill(PackGame& game) {
  gauge_ = -1;
  const int lowest = lowestIncomplete();
  if (lowest >= 0) {
    game.setWords("batch", kBatchNames[static_cast<std::size_t>(lowest)]);
  } else {
    game.setWords("batch", "FOUNDRY POT");
  }
  pot_ += 500'000;
  award(game, "skill_shot:sweet_spot", 750'000);
  if (lowest >= 0) {
    fill(game, static_cast<Batch>(lowest), 50, 50);
  }
}

void MoltenSugar::hit(PackGame& game, std::string_view id) {
  if (const int b = placeOf(kBumpers, id); b >= 0) {
    lower(game);
    bumper(game, static_cast<std::size_t>(b));
  } else if (const int g = placeOf(kGolem, id); g >= 0) {
    lower(game);
    golem(game, static_cast<std::size_t>(g));
  } else if (placeOf(kFud, id) >= 0) {
    lower(game);
    fudDrop(game);
  } else if (const int k = placeOf(kBake, id); k >= 0) {
    lower(game);
    bake(game, static_cast<std::size_t>(k));
  } else if (const int c = placeOf(kCaldera, id); c >= 0) {
    lower(game);
    calderaHit_[static_cast<std::size_t>(c)] = true;
    everyday(game, 95'000);
    ++targets_;
    fill(game, Citrus, 25, 25, 95'000);
    heatUp(game, kHeatTarget);
  } else if (id == "captive_sugar_cube") {
    lower(game);
    cube(game);
  } else if (id == kAnvil) {
    lower(game);
    anvil(game);
  } else if (id == kPost) {
    small(game, "savePostBounce");
  }
}

// What the design pays for a thing that is no shot: points and some heat.
void MoltenSugar::small(PackGame& game, const std::string& what) {
  const auto points =
      static_cast<std::int64_t>(game.rule(what + ".awardPoints").number());
  everyday(game, points);
  game.setValue("points", points);
  heatUp(game, static_cast<int>(game.rule(what + ".thermometerPct").number()));
}

void MoltenSugar::entered(PackGame& game, std::string_view id) {
  if (placeOf(kGauge, id) >= 0 || placeOf(kHot, id) >= 0 || id == "roll_lava_arch") {
    passed(game, id);
  }
  if (const int g = placeOf(kGauge, id); g >= 0) {
    everyday(game, 40'000);
    game.flashLamp(kGaugeLamps[static_cast<std::size_t>(g)]);
  } else if (const int h = placeOf(kHot, id); h >= 0) {
    const auto at = static_cast<std::size_t>(h);
    everyday(game, hot_[at] ? 25'000 : 60'000);
    hot_[at] = true;
    hotLetters(game);
  } else if (id == "roll_lava_arch") {
    arch(game);
  } else if (id == "roll_left_wing_feed") {
    lower(game);
    everyday(game, 50'000);
    game.flashLamp("lamp_roll_left_wing_feed");
  } else if (id == "roll_left_escape") {
    lower(game);
    everyday(game, 75'000);
    game.flashLamp("lamp_roll_left_escape");
  } else if (id == "roll_right_funnel") {
    lower(game);
    everyday(game, 65'000);
    game.flashLamp("lamp_roll_right_funnel");
  } else if (id == "roll_right_outlane") {
    lower(game);
    everyday(game, 100'000);
    game.flashLamp("lamp_roll_right_outlane");
  } else if (id == kKickback) {
    if (!kickback_) {
      game.muteEvent();
      return;
    }
    kickback_ = false;
    const std::int64_t points =
        finale_ == Finale::Frenzy ? 250'000 * std::int64_t{frenzy_} : 250'000;
    pay(game, points);
    game.setValue("points", points);
    const float speed = game.kickSpeed(kKickback, 1350.0F);
    game.kickBalls(kKickbackAt, 30.0F, {kKickbackWay.x * speed, kKickbackWay.y * speed});
  } else if (id == "hole_cauldron_pour") {
    lower(game);
    cauldron(game);
  } else if (id == "hole_overboil_vent") {
    lower(game);
    vent(game);
  } else if (id == "hole_chocolate_vuk") {
    everyday(game, 125'000);
    heatUp(game, kHeatShot);
  } else if (id == kSpinner) {
    lower(game);
    chain(game, Shot::Spinner);
  }
}

void MoltenSugar::rail(PackGame& game, std::string_view id) {
  const bool licorice = id == "ramp_licorice_spiral";
  if (!licorice && id != "ramp_cauldron_jump") {
    return;
  }
  lower(game);
  ++ramps_;
  // A full plunge into the spiral by any road, and into the jump too if the
  // design lets any flipper send it; else only one touch off flip_mid_right.
  const bool any = game.rule("skillShotForgeSnap.allowAnyFlipperWithinWindow").boolean();
  const bool snap = full_ && (any || licorice || (snapping_ && snapTouched_)) &&
                    game.seconds() - launchedAt_ <=
                        game.rule("skillShotForgeSnap.windowSec").number(5.0);
  if (!licorice) {
    fromJump_ = true;
  }
  const bool wizard = startWizard(game);
  const bool boss = !wizard && finaleShot(game);
  if (!boss) {
    everyday(game, licorice ? 250'000 : 300'000);
    if (licorice) {
      // The wireform home is part of the same rail; the game says when the
      // ball is at its end.
      pay(game, 75'000);
    }
  }
  if (snap) {
    full_ = false;
    const int lowest = lowestIncomplete();
    game.setWords("batch", lowest >= 0 ? kBatchNames[static_cast<std::size_t>(lowest)]
                                       : "FOUNDRY POT");
    if (lowest < 0) {
      pot_ += 1'000'000;
    }
    award(game, "skill_shot:forge_snap", 1'750'000);
    if (lowest >= 0) {
      fill(game, static_cast<Batch>(lowest), 100, 100);
    }
    armKickback(game);
  }
  const Corridor lane = licorice ? Licorice : Jump;
  corridor(game, lane);
  if (licorice) {
    fill(game, Caramel, 34, 34, 250'000);
  }
  const bool erupted = !wizard && !boss && startCaldera(game);
  if (!wizard && !boss && !erupted) {
    shard(game, lane);
    volcano(game);
  }
  chain(game, licorice ? Shot::Licorice : Shot::Jump);
  if (!erupted) {
    heatUp(game, kHeatShot);
  }
}

void MoltenSugar::bumper(PackGame& game, std::size_t which) {
  const bool lowerKicker = which == 4;
  const std::int64_t points = lowerKicker ? (fudCleared_ ? 110'000 : 55'000)
                                          : (hot(game) ? 90'000 : 45'000);
  everyday(game, points);
  ++bumpers_;
  fill(game, Magma, 13, 13, points);
  heatUp(game, kHeatBumper);
  if (which < 3) {
    corridor(game, Gorge);
    shard(game, Gorge);
  }
}

void MoltenSugar::golem(PackGame& game, std::size_t which) {
  corridor(game, GolemCore);
  // All three golem targets are the boss in the finale.
  if (finale_ == Finale::Battle) {
    bossHit(game);
  } else if (finale_ != Finale::None) {
    everyday(game, 120'000);
  } else if (golemOpen()) {
    doubled_ = true;
    ++coreHits_;
    game.setValue("left", std::int64_t{kCoreHitsAWave - coreHits_ % kCoreHitsAWave});
    award(game, "jackpot:core", 3'600'000);
    if (coreHits_ % kCoreHitsAWave == 0) {
      // GAP: after a new wave the core is shut until the plates are cracked
      // again, as "regenerates Armor Wave N+1" reads.
      ++wave_;
      cracked_ = {};
      award(game, "golem_wave_regen", 2'500'000);
    }
  } else if (!cracked_[which]) {
    cracked_[which] = true;
    const int broken = count(cracked_);
    pay(game, 120'000);
    game.setValue("count", std::int64_t{broken});
    game.setValue("left", std::int64_t{3 - broken});
    game.setValue("points", 120'000);
    tell(game, "golem_armor_crack", 120'000);
    if (broken == 3 && !shatter_) {
      startShatter(game);
    }
  } else {
    pay(game, 120'000);
  }
  ++targets_;
  chain(game, Shot::Golem);
  heatUp(game, kHeatTarget);
}

void MoltenSugar::fudDrop(PackGame& game) {
  everyday(game, 90'000);
  ++targets_;
  heatUp(game, kHeatTarget);
  if (fudResetAt_ > 0.0 ||
      !std::ranges::all_of(kFud, [&game](const char* drop) { return game.isDown(drop); })) {
    return;
  }
  fudResetAt_ = game.seconds() + kBankSeconds;
  fudCleared_ = true;
  postUntil_ = game.seconds() + kPostSeconds;
  game.setValue("seconds", std::int64_t{8});
  award(game, "bank:fud", 600'000);
  if (!fudge_[1]) {
    fudge_[1] = true;
    fill(game, Fudge, 50, 50, 600'000);
  }
}

void MoltenSugar::bake(PackGame& game, std::size_t which) {
  const bool lit = baked_[which] || bakeResetAt_ > 0.0;
  everyday(game, lit ? 30'000 : 75'000);
  ++targets_;
  heatUp(game, kHeatTarget);
  if (lit) {
    return;
  }
  baked_[which] = true;
  if (count(baked_) < 4) {
    return;
  }
  bakeResetAt_ = game.seconds() + kBankSeconds;
  award(game, "bank:bake", 650'000);
  armKickback(game);
  if (!fudge_[0]) {
    fudge_[0] = true;
    fill(game, Fudge, 50, 50, 650'000);
  }
}

void MoltenSugar::cube(PackGame& game) {
  everyday(game, 150'000);
  ++targets_;
  pot_ += 350'000;
  game.setValue("points", 150'000);
  tell(game, "forge_pot_feed", 150'000);
  divertUntil_ = game.seconds() + kDivertSeconds;
  cubes_ = (cubes_ + 1) % 3;
  if (cubes_ == 0) {
    armKickback(game);
  }
  chain(game, Shot::Captive);
  heatUp(game, kHeatTarget);
}

void MoltenSugar::anvil(PackGame& game) {
  if (finale_ == Finale::Battle) {
    bossHit(game);
    return;
  }
  if (finale_ == Finale::Frenzy) {
    everyday(game, 500'000);  // A switch like the rest: only the ramps are laps.
    return;
  }
  pay(game, 500'000);
  game.setValue("points", 500'000);
  pot_ += 500'000;
  forged_ = true;
  ++strikes_;
  if (temper_ >= 5) {
    return;
  }
  ++temper_;
  if (temper_ < 5) {
    return;
  }
  award(game, "bonus:golden_temper", 5'000'000);
  // One ball more, up to the most there may be.
  game.setValue("seconds", static_cast<std::int64_t>(kSparkSave));
  game.startMultiball(std::min(kMostBalls, game.ballsInPlay() + 1), "forge_spark");
  game.saveBall(kSparkSave);
}

void MoltenSugar::cauldron(PackGame& game) {
  const bool jumped = fromJump_;
  fromJump_ = false;
  if (startWizard(game) || finale_ != Finale::None) {
    everyday(game, 200'000);
  } else if (anyReady()) {
    pour(game);
  } else {
    everyday(game, 200'000);
  }
  if (jumped) {
    return;  // The ramp that fed it was the shot.
  }
  corridor(game, CauldronArch);
  volcano(game);
  chain(game, Shot::Cauldron);
  heatUp(game, kHeatShot);
}

void MoltenSugar::vent(PackGame& game) {
  if (extraLit_ > 0) {
    --extraLit_;
    ++extraEarned_;
    game.awardExtraBall();
  }
  int warm = kHeatShot;
  if (startWizard(game) || finale_ != Finale::None) {
    everyday(game, 150'000);
  } else if (anyReady()) {
    stoke(game);
  } else {
    everyday(game, 150'000);
    warm = kHeatVentAlone;
  }
  corridor(game, Vent);
  shard(game, Vent);
  chain(game, Shot::Vent);
  heatUp(game, warm);
}

void MoltenSugar::arch(PackGame& game) {
  everyday(game, 120'000);
  letter(game);
  corridor(game, CauldronArch);
  if (!startCaldera(game)) {
    shard(game, CauldronArch);
    volcano(game);
  }
  chain(game, Shot::Arch);
}

void MoltenSugar::halfTurn(PackGame& game) {
  const std::int64_t points = hot(game) ? 70'000 : 35'000;
  everyday(game, points);
  ++spins_;
  fill(game, Citrus, 5, 5, points, true);
  heatUp(game, kHeatHalfTurn);
  // Ten half turns a letter (rules.hotBonusMultiplier; How to Play says ten
  // spins).
  if (++spinCount_ >= 10) {
    spinCount_ = 0;
    letter(game);
  }
}

void MoltenSugar::letter(PackGame& game) {
  const auto unlit = std::ranges::find(hot_, false);
  if (unlit != hot_.end()) {
    *unlit = true;
  }
  hotLetters(game);
}

void MoltenSugar::hotLetters(PackGame& game) {
  if (count(hot_) < 3) {
    return;
  }
  hot_ = {};
  yield_ = std::min(yield_ + 1, static_cast<int>(kYield.size()) - 1);
  award(game, "bank:hot", 500'000);
}

void MoltenSugar::fill(PackGame& game, Batch which, int pct, int each, std::int64_t points,
                       bool spun) {
  if (poured_[which] || ready_[which]) {
    return;
  }
  progress_[which] = std::min(100, progress_[which] + pct);
  game.setWords("batch", kBatchNames[which]);
  if (progress_[which] >= 100) {
    ready_[which] = true;
    tell(game, "batch_ready");
    raiseAnvil(game);
    return;
  }
  // A fast spinner would say it over and over; a ready batch is never held.
  if (spun) {
    if (game.seconds() - spinnerSaidAt_ < kSpinnerSaysEvery) {
      return;
    }
    spinnerSaidAt_ = game.seconds();
  }
  // {count}: batches ready or poured this cycle. {left}: how many more of this
  // shot fill this one.
  int filled = 0;
  for (std::size_t i = 0; i < kBatches; ++i) {
    filled += ready_[i] || poured_[i] ? 1 : 0;
  }
  game.setValue("count", std::int64_t{filled});
  game.setValue("left", std::int64_t{(100 - progress_[which] + each - 1) / each});
  game.setValue("points", points);
  tell(game, "batch_progress", static_cast<std::uint64_t>(points));
}

int MoltenSugar::lowestIncomplete() const {
  int lowest = -1;
  for (std::size_t i = 0; i < kBatches; ++i) {
    if (!ready_[i] && !poured_[i] &&
        (lowest < 0 || progress_[i] < progress_[static_cast<std::size_t>(lowest)])) {
      lowest = static_cast<int>(i);
    }
  }
  return lowest;
}

void MoltenSugar::pour(PackGame& game) {
  const int blend = count(ready_);
  auto at = static_cast<std::size_t>(count(poured_));
  std::int64_t base = 0;
  std::size_t first = kBatches;
  for (std::size_t i = 0; i < kBatches; ++i) {
    if (!ready_[i]) {
      continue;
    }
    first = std::min(first, i);
    base += kBases[std::min(at, kBases.size() - 1)];
    ++at;
    ready_[i] = false;
    progress_[i] = 0;
    poured_[i] = true;
  }
  if (poured_[Fudge]) {
    fudge_ = {};
  }
  std::int64_t points = base * total();
  if (blend > 1) {
    // 1 + 0.5 for each batch after the first.
    points = std::min(kBlendCap, points * (blend + 1) / 2);
  }
  points += pot_;
  game.setWords("batch", kBatchNames[std::min<std::size_t>(first, kBatches - 1)]);
  game.setValue("blend", std::int64_t{blend});
  // The words are of the pour that was made, before the forge is reset.
  award(game, blend > 1 ? "batch_royal_blend" : "batch_poured", points);
  if (count(poured_) == static_cast<int>(kBatches)) {
    poured_ = {};
  }
  batches_ += blend;
  wizardBatches_ += blend;
  for (int i = 0; i < blend; ++i) {
    if (++batchesTotal_ % 3 == 0) {
      lightExtra(game);
    }
  }
  heat_ = 1;
  overboilUntil_ = 0.0;
  temper_ = 1;
  pot_ = kPotStart;
  lowerAnvil(game);
}

void MoltenSugar::stoke(PackGame& game) {
  const bool most = heat_ >= 4;
  if (!most) {
    ++heat_;
    overboilUntil_ = game.seconds() + kOverboilSeconds;
    overboilWarned_ = false;
  }
  for (std::size_t i = 0; i < kBatches; ++i) {
    if (ready_[i]) {
      game.setWords("batch", kBatchNames[i]);
      break;
    }
  }
  game.setValue("seconds", static_cast<std::int64_t>(std::ceil(
                               std::max(0.0, overboilUntil_ - game.seconds()))));
  award(game, "batch_overboil", 250'000);
}

void MoltenSugar::heatUp(PackGame& game, int pct) {
  if (caldera_ || finale_ != Finale::None) {
    return;
  }
  const int cap = wizardLit_ ? 99 : 100;
  const int was = thermo_;
  if (was >= cap) {
    return;
  }
  thermo_ = std::min(cap, was + pct);
  constexpr std::array<std::int64_t, 3> kSteps{150'000, 300'000, 450'000};
  for (int i = 0; i < 3; ++i) {
    const int mark = 25 * (i + 1);
    if (was < mark && thermo_ >= mark) {
      pay(game, kSteps[static_cast<std::size_t>(i)]);
      game.setValue("points", kSteps[static_cast<std::size_t>(i)]);
      common(game);
      game.setValue("thermo", std::int64_t{mark});
      game.raiseMoment("thermometer_step",
                       static_cast<std::uint64_t>(kSteps[static_cast<std::size_t>(i)]));
    }
  }
  if (thermo_ >= 100) {
    tell(game, "caldera_primed");
    raiseAnvil(game);
  }
}

void MoltenSugar::chain(PackGame& game, Shot shot) {
  if (side_ < 0) {
    return;  // Not off a flipper: a plunge is no shot of anyone's.
  }
  const bool next = chain_ > 0 && game.seconds() < chainUntil_ && side_ != chainSide_ &&
                    static_cast<int>(shot) != chainShot_;
  chain_ = next ? chain_ + 1 : 1;
  chainUntil_ = game.seconds() + kChainSeconds;
  chainShot_ = static_cast<int>(shot);
  chainSide_ = side_;
  if (chain_ < 2) {
    return;
  }
  game.setValue("chain", std::int64_t{chain_});
  award(game, kChainMoments[static_cast<std::size_t>(std::min(chain_ - 2, 3))],
        kChain[static_cast<std::size_t>(std::min(chain_ - 2, 4))]);
  heatUp(game, kHeatChain);
}

void MoltenSugar::corridor(PackGame& /*game*/, Corridor which) { ++shots_[which]; }

void MoltenSugar::shard(PackGame& game, Corridor which) {
  if (!shatter_) {
    return;
  }
  const auto size = static_cast<int>(kShardLanes.size());
  for (int i = 0; i < 2; ++i) {
    if (!laneLit_[static_cast<std::size_t>(i)] ||
        kShardLanes[static_cast<std::size_t>((lane_ + i) % size)] != which) {
      continue;
    }
    const std::int64_t points = doubled_ ? 4'400'000 : 2'200'000;
    doubled_ = false;
    lane_ = (lane_ + 2) % size;
    award(game, "jackpot:shard", points);
    return;
  }
}

void MoltenSugar::volcano(PackGame& game) {
  if (!caldera_) {
    return;
  }
  // Every lit shot pays the jackpot of the level reached, and counts to six.
  game.setValue("balls", std::int64_t{game.ballsInPlay()});
  award(game, "jackpot:volcano", 2'000'000 * std::int64_t{calderaLevel_} * temper_);
  if (++calderaShots_ % 6 != 0) {
    return;
  }
  calderaLevel_ = std::min(calderaLevel_ + 1, 4);
  const int most = shatter_ ? kMostInOverlap : kMostBalls;
  if (game.ballsInPlay() < most) {
    game.startMultiball(game.ballsInPlay() + 1);
  }
  game.setValue("balls", std::int64_t{game.ballsInPlay()});
  tell(game, "caldera_escalate");
}

void MoltenSugar::raiseAnvil(PackGame& game) {
  if (!game.isRaised(kAnvil)) {
    game.raise(kAnvil);
    tell(game, "tower_rise");
  }
}

void MoltenSugar::lowerAnvil(PackGame& game) {
  anvilDue_ = false;
  if (game.isRaised(kAnvil)) {
    game.lower(kAnvil);
  }
}

void MoltenSugar::armKickback(PackGame& game) {
  if (!kickback_) {
    kickback_ = true;
    tell(game, "kickback_lit");
  }
}

void MoltenSugar::lightExtra(PackGame& game) {
  // One is lit at a time: a threshold met meanwhile pays the reserve.
  if (extraLit_ > 0 || extraEarned_ >= kExtraBallsMost) {
    award(game, "extra_ball:reserve_points", kReserve);
    return;
  }
  ++extraLit_;
  tell(game, "extra_ball:lit");
}

bool MoltenSugar::startWizard(PackGame& game) {
  if (!wizardLit_ || finale_ != Finale::None || game.multiball()) {
    return false;
  }
  wizardLit_ = false;
  finale_ = Finale::Battle;
  hp_ = 100;
  frenzy_ = 1;
  wizardFrom_ = game.score();
  game.setStage(Stage::Wizard);
  game.setValue("balls", std::int64_t{kMostBalls});
  game.setValue("seconds", std::int64_t{22});
  tell(game, "mode_start:wizard");
  game.startMultiball(kMostBalls);
  game.saveBall(kWizardSave);
  raiseAnvil(game);
  return true;
}

bool MoltenSugar::startCaldera(PackGame& game) {
  if (!primed() || wizardLit_ || finale_ != Finale::None) {
    return false;
  }
  caldera_ = true;
  calderaShots_ = 0;
  calderaLevel_ = 1;
  divertUntil_ = 0.0;
  pay(game, 800'000);
  game.setValue("points", 800'000);
  common(game);
  // With another multiball running it adds one ball, three at most.
  const int now = game.ballsInPlay();
  game.startMultiball(game.multiball() ? std::min(kMostInOverlap, now + 1) : 2, "caldera", 800'000);
  game.saveBall(kCalderaSave);
  return true;
}

void MoltenSugar::startShatter(PackGame& game) {
  shatter_ = true;
  shatterDone_ = true;
  coreHits_ = 0;
  doubled_ = false;
  lane_ = 0;
  laneLit_ = {true, true};
  pay(game, 750'000);
  game.setValue("points", 750'000);
  common(game);
  game.startMultiball(3, "shatter", 750'000);
  game.saveBall(kShatterSave);
  if (++shatters_ % 2 == 0) {
    lightExtra(game);
  }
}

void MoltenSugar::endShatter() {
  if (shatter_) {
    shatter_ = false;
    cracked_ = {};
    doubled_ = false;
    coreHits_ = 0;
    laneLit_ = {};
  }
}

void MoltenSugar::endCaldera() {
  if (caldera_) {
    caldera_ = false;
    thermo_ = 0;
    divertUntil_ = 0.0;
  }
}

bool MoltenSugar::finaleShot(PackGame& game) {
  if (finale_ == Finale::Battle) {
    bossHit(game);
    return true;
  }
  if (finale_ == Finale::Frenzy) {
    victoryLap(game);
    return true;
  }
  return false;
}

void MoltenSugar::bossHit(PackGame& game) {
  hp_ = std::max(0, hp_ - 10);
  award(game, "jackpot:eruption", 15'000'000);
  if (hp_ > 0) {
    return;
  }
  award(game, "jackpot:crown_supernova", 75'000'000);
  finale_ = Finale::Frenzy;
  frenzyUntil_ = game.seconds() + kFrenzySeconds;
  frenzy_ = 1;
  // What the Cataclysm's card says a switch is worth, and how often over.
  game.setValue("points", 250'000);
  game.setValue("frenzy_x", std::int64_t{1});
  game.setValue("seconds", std::int64_t{45});
  tell(game, "mode_complete:eruption_victory");
}

void MoltenSugar::victoryLap(PackGame& game) {
  frenzy_ = std::min(frenzy_ + 1, 4);
  game.setValue("frenzy_x", std::int64_t{frenzy_});
  award(game, "jackpot:victory_lap", 40'000'000);
}

void MoltenSugar::endWizard(PackGame& game, bool won) {
  finale_ = Finale::None;
  wizardBatches_ = 0;
  shatterDone_ = false;
  forged_ = false;
  wizardLit_ = false;
  game.setStage(Stage::Play);
  game.setValue("total", static_cast<std::int64_t>(game.score() - wizardFrom_));
  tell(game, won ? "wizard_end" : "wizard:failed");
  lowerAnvil(game);
}

void MoltenSugar::tilted(PackGame& game) {
  bonusLost_ = true;
  heat_ = 1;
  overboilUntil_ = 0.0;
  temper_ = 1;
  chain_ = 0;
  gauge_ = -1;
  full_ = false;
  snapping_ = false;
  postUntil_ = 0.0;
  divertUntil_ = 0.0;
  lowerAnvil(game);
}

void MoltenSugar::drained(PackGame& game) {
  if (!bonusLost_) {
    const std::int64_t base = std::min<std::int64_t>(
        2'500'000, 100'000 + 75'000 * std::int64_t{ramps_} + 250'000 * std::int64_t{batches_} +
                       30'000 * std::int64_t{targets_} + 15'000 * std::int64_t{bumpers_} +
                       10'000 * std::int64_t{spins_} + 100'000 * std::int64_t{strikes_});
    const std::int64_t bonus = base * kYield[static_cast<std::size_t>(yield_)];
    pay(game, bonus);
    game.setValue("base", base);
    game.setValue("total", bonus);
    common(game);
    game.raiseMoment("bonus", static_cast<std::uint64_t>(bonus));
  }
  bonusLost_ = false;
  // Multiballs whose last balls went together say nothing of it.
  endShatter();
  endCaldera();
  if (finale_ != Finale::None) {
    endWizard(game, hp_ == 0);
  }
  heat_ = 1;
  overboilUntil_ = 0.0;
  temper_ = 1;
  lowerAnvil(game);
  chain_ = 0;
  hot_ = {};
  yield_ = 0;
  spinCount_ = 0;
  ramps_ = batches_ = targets_ = bumpers_ = spins_ = strikes_ = 0;
  shots_ = {};
  postUntil_ = 0.0;
  divertUntil_ = 0.0;
  kickback_ = false;
  extraLit_ = 0;
  gauge_ = -1;
  snapping_ = false;
  pot_ = std::max(kPotStart, (pot_ + 1) / 2);
}

void MoltenSugar::spinner(PackGame& game) {
  constexpr float kHalfTurn = 3.14159265F;
  const int element = game.spec().findElement(kSpinner);
  if (element < 0) {
    return;
  }
  const float angle = game.spinnerAngle(static_cast<std::size_t>(element));
  for (; halfTurns_ < static_cast<int>(angle / kHalfTurn); ++halfTurns_) {
    halfTurn(game);
  }
}

void MoltenSugar::timers(PackGame& game) {
  const double now = game.seconds();
  if (overboilUntil_ > 0.0) {
    const double left = overboilUntil_ - now;
    for (std::size_t i = 0; i < kBatches; ++i) {
      if (ready_[i]) {
        game.setWords("batch", kBatchNames[i]);
        break;
      }
    }
    if (left <= 0.0) {
      overboilUntil_ = 0.0;
      heat_ = 1;
      tell(game, "batch_boilover");
    } else if (left <= kOverboilWarn && !overboilWarned_) {
      overboilWarned_ = true;
      game.setValue("seconds", std::int64_t{4});
      tell(game, "batch_boilover_warn");
    }
  }
  if (anvilDue_ && !armed_ && now - launchedAt_ >= kAnvilAfterLaunch) {
    anvilDue_ = false;
    raiseAnvil(game);
  }
  if (finale_ == Finale::Frenzy && now >= frenzyUntil_) {
    finale_ = Finale::Cooldown;
    if (game.ballsInPlay() <= 1) {
      endWizard(game, true);
    }
  }
  if (fudResetAt_ > 0.0 && now >= fudResetAt_) {
    fudResetAt_ = 0.0;
    for (const char* drop : kFud) {
      game.setDown(drop, false);
    }
  }
  if (bakeResetAt_ > 0.0 && now >= bakeResetAt_) {
    bakeResetAt_ = 0.0;
    baked_ = {};
  }
  // The finale waits for any multiball to be over before it is offered.
  if (!wizardLit_ && finale_ == Finale::None && wizardBatches_ >= 2 && shatterDone_ && forged_ &&
      !game.multiball()) {
    wizardLit_ = true;
    thermo_ = std::min(thermo_, 99);
    tell(game, "wizard_lit");
  }
}

// The post and the diverter follow what the rules say of them.
void MoltenSugar::mechanisms(PackGame& game) {
  const double now = game.seconds();
  const bool post = now < postUntil_;
  if (post != postUp_) {
    postUp_ = post;
    if (post) {
      game.setValue("seconds", std::int64_t{8});
    }
    tell(game, post ? "post_up" : "post_down");
  }
  game.setDown(kPost, !post);
  game.spinSprite("toy_peppermint_gear", game.multiball() ? 14.0F : 7.0F);
  game.pulseSprite("toy_cauldron", 0.05F, 1.3F);
  // The golem's crown is off its core for as long as the core can be hit.
  game.turnSprite("toy_sugar_golem_crown",
                  golemOpen() || finale_ == Finale::Battle ? kCrownOpen : 0.0F, kCrownPace);
  const bool open = !game.tilted() && (now < divertUntil_ || primed());
  if (open != diverterOpen_) {
    diverterOpen_ = open;
    game.turnSprite(kDiverter, open ? kDiverterTurn : 0.0F, kDiverterPace);
    if (open) {
      tell(game, "diverter_open");
    }
  }
  game.setDown(kDiverter, open);
}

std::string_view MoltenSugar::status(const PackGame& game, LiveValues& values) const {
  const auto put = [&values](std::string_view key, std::int64_t number) {
    values.set({key, number, {}});
  };
  const double now = game.seconds();
  put("hp", hp_);
  put("balls", game.ballsInPlay());
  put("pot", pot_);
  put("heat", heat_);
  put("temper", temper_);
  put("wave", wave_);
  put("ball", game.ball());
  put("bonus_x", kYield[static_cast<std::size_t>(yield_)]);
  put("frenzy_x", frenzy_);
  if (finale_ == Finale::Battle) {
    return "wizardActive";
  }
  if (finale_ == Finale::Frenzy) {
    put("seconds", static_cast<std::int64_t>(std::ceil(std::max(0.0, frenzyUntil_ - now))));
    return "cataclysmActive";
  }
  if (shatter_) {
    return "shatterActive";
  }
  if (caldera_) {
    put("left", 6 - calderaShots_ % 6);
    return "calderaActive";
  }
  if (game.multiball()) {
    return "multiballActive";
  }
  if (overboilUntil_ > 0.0) {
    put("seconds", static_cast<std::int64_t>(std::ceil(std::max(0.0, overboilUntil_ - now))));
    return "overboilActive";
  }
  if (anyReady()) {
    return "batchActive";
  }
  if (game.isRaised(kAnvil)) {
    return "risingAnvilActive";
  }
  return "idleTableTelemetry";
}

void MoltenSugar::paint(PackGame& game) const {
  const double now = game.seconds();
  const bool dark = game.tilted();
  constexpr double kFast = 2.0;
  constexpr double kPulse = 1.2;
  // 0 off, 1 steady, 2 blinking at `hz`.
  const auto lamp = [&game, dark](std::string_view id, int state, double hz = 0.0,
                                  bool smooth = false) {
    game.styleLamp(id, state == 2 ? LampStyle{hz, smooth, false, {}} : LampStyle{});
    game.setLamp(id, dark ? 0 : state);
  };
  const auto steady = [&lamp](std::string_view id, bool on) { lamp(id, on ? 1 : 0); };
  const auto blink = [&lamp](std::string_view id, bool on, double hz = kFast) {
    lamp(id, on ? 2 : 0, hz);
  };
  const bool chaining = chain_ > 0 && now < chainUntil_;
  const bool waiting = game.ballAwaitingLaunch();

  // The shot arrows and their pips.
  std::array<bool, kCorridors> fast{};
  std::array<bool, kCorridors> slow{};
  if (shatter_) {
    for (int i = 0; i < 2; ++i) {
      if (laneLit_[static_cast<std::size_t>(i)]) {
        fast[kShardLanes[static_cast<std::size_t>(lane_ + i) % kShardLanes.size()]] = true;
      }
    }
  }
  if (caldera_) {
    fast[Licorice] = fast[Jump] = fast[CauldronArch] = true;
  }
  if (finale_ == Finale::Battle) {
    fast[GolemCore] = fast[Licorice] = fast[Jump] = true;
  } else if (finale_ == Finale::None && anyReady()) {
    fast[CauldronArch] = fast[Jump] = true;
  }
  const auto filling = [this](Batch b) {
    return !ready_[b] && !poured_[b] && progress_[b] > 0;
  };
  slow[Licorice] = filling(Caramel);
  slow[Gorge] = filling(Magma);
  // The spinner is on the vent's lane, so its arrow asks for Citrus Candy from
  // nothing on; a fast blink takes it over.
  const bool citrusWanted = !ready_[Citrus] && !poured_[Citrus];
  slow[Vent] = citrusWanted;
  constexpr std::array<Shot, kCorridors> kShotOf{Shot::Cauldron, Shot::None,   Shot::Licorice,
                                                 Shot::Golem,    Shot::Jump,   Shot::Vent};
  for (std::size_t c = 0; c < kCorridors; ++c) {
    const std::string_view name = kCorridorNames[c];
    std::array<char, 48> id{};
    const auto named = [&id, name](std::string_view end) {
      std::size_t n = 0;
      for (const std::string_view part : {std::string_view("lamp_shot_"), name, end}) {
        n += part.copy(id.data() + n, id.size() - n);
      }
      return std::string_view(id.data(), n);
    };
    const bool primedForChain = chaining && static_cast<int>(kShotOf[c]) != chainShot_ &&
                                kShotOf[c] != Shot::None;
    lamp(named("_arrow"), fast[c] || slow[c] ? 2 : primedForChain ? 1 : 0,
         fast[c] ? kFast : kPulse);
    lamp(named("_pip_1"), shots_[c] >= 1 ? (caldera_ ? 2 : 1) : 0, kPulse, true);
    lamp(named("_pip_2"), shots_[c] >= 2 ? (caldera_ ? 2 : 1) : 0, kPulse, true);
  }

  for (std::size_t i = 0; i < kBatches; ++i) {
    lamp(kBatchLamps[i], poured_[i] ? 1 : ready_[i] || progress_[i] > 0 ? 2 : 0,
         ready_[i] ? kFast : kPulse, !ready_[i]);
  }
  const bool boiling = overboilUntil_ > 0.0 && overboilUntil_ - now <= kOverboilWarn;
  for (int i = 0; i < 3; ++i) {
    lamp(kHeatLamps[static_cast<std::size_t>(i)], heat_ == i + 2 ? (boiling ? 2 : 1) : 0, kFast);
  }
  for (int i = 0; i < 4; ++i) {
    const bool on = thermo_ >= 25 * (i + 1) || caldera_;
    lamp(kThermoLamps[static_cast<std::size_t>(i)],
         on ? (caldera_ || thermo_ >= 100 ? 2 : 1) : 0, kPulse, true);
  }
  lamp("lamp_wizard_eruption", finale_ != Finale::None ? 1 : wizardLit_ ? 2 : 0, kFast);
  for (std::size_t i = 0; i < 3; ++i) {
    steady(kGolemLamps[i], !cracked_[i]);
  }
  blink("lamp_golem_shattered", golemOpen() || finale_ == Finale::Battle);
  const bool up = game.isRaised(kAnvil);
  const int chase = static_cast<int>(now * 8.0) % 4;
  for (int i = 0; i < 4; ++i) {
    steady(kTemperLamps[static_cast<std::size_t>(i)], temper_ >= i + 2 || (up && chase == i));
  }
  for (std::size_t i = 0; i < 3; ++i) {
    steady(kFudLamps[i], game.isDown(kFud[i]));
    steady(kHotLamps[i], hot_[i]);
  }
  for (std::size_t i = 0; i < 4; ++i) {
    steady(kBakeLamps[i], baked_[i]);
  }
  for (std::size_t i = 0; i < 2; ++i) {
    lamp(kCalderaLamps[i], calderaHit_[i] ? 1 : citrusWanted ? 2 : 0, kPulse, true);
  }
  for (std::size_t i = 0; i < 3; ++i) {
    const int lit = armed_ && waiting ? (aim_ >= 0 ? aim_ : target(game)) : gauge_;
    steady(kGaugeLamps[i], lit == static_cast<int>(i));
  }
  steady("lamp_roll_left_escape", kickback_);
  steady("lamp_kickback_ready", kickback_);
  const bool saved = game.ballSaveLit();
  lamp("lamp_shoot_again", saved ? (game.ballSaveSecondsLeft() <= 3.0 ? 2 : 1) : 0, kFast);
  blink("lamp_extra_ball", extraLit_ > 0);
  for (int i = 0; i < 5; ++i) {
    steady(kYieldLamps[static_cast<std::size_t>(i)], yield_ > i);
  }
  for (int i = 0; i < 4; ++i) {
    const bool on = chaining && chain_ >= i + 2;
    lamp(kChainLamps[static_cast<std::size_t>(i)],
         on ? (chainUntil_ - now <= 1.2 ? 2 : 1) : 0, kFast);
  }
  lamp("lamp_forge_pot_1", pot_ >= 10'000'000 ? 1 : pot_ >= 4'000'000 ? 2 : 0, kPulse, true);
  lamp("lamp_forge_pot_2", pot_ >= 10'000'000 ? 1 : pot_ >= 7'000'000 ? 2 : 0, kPulse, true);
  // A chase while the ball waits; drawn, the band the hold has reached: two
  // pips for low, three for mid, four for high.
  int pips = 0;
  if (armed_ && held_ > 0.0F) {
    const double held = static_cast<double>(held_) + kHoldSlack;
    const std::array<double, 4> marks{
        game.rule(kBands[0].min).number(kBands[0].from),
        (game.rule(kBands[0].min).number(kBands[0].from) +
         game.rule(kBands[0].max).number(kBands[0].to)) /
            2.0,
        game.rule(kBands[1].min).number(kBands[1].from),
        game.rule(kBands[2].min).number(kBands[2].from)};
    pips = static_cast<int>(
        std::ranges::count_if(marks, [held](double mark) { return held >= mark; }));
  }
  for (int i = 0; i < 4; ++i) {
    steady(kPlungerLamps[static_cast<std::size_t>(i)],
           armed_ && held_ > 0.0F ? i < pips : waiting && static_cast<int>(now * 6.0) % 4 == i);
  }
  blink("lamp_mid_right_lit",
        anyReady() || (full_ && now - launchedAt_ <=
                                    game.rule("skillShotForgeSnap.windowSec").number(5.0)));
  blink("lamp_super_jackpot", (shatter_ && doubled_) || (caldera_ && calderaLevel_ >= 4) ||
                                  (finale_ == Finale::Battle && hp_ <= 10));
}

}  // namespace

std::unique_ptr<TableScript> makeMoltenSugar() { return std::make_unique<MoltenSugar>(); }

}  // namespace pinball::pack
