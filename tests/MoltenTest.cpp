// Molten Sugar Kingdom's rules (src/core/pack/scripts/MoltenSugar.cpp), on the
// table as built in assets/tables/.
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <fstream>
#include <iterator>
#include <memory>
#include <set>
#include <string>
#include <string_view>
#include <vector>

#include "Check.hpp"
#include "Suites.hpp"
#include "core/pack/Archive.hpp"
#include "core/pack/PackGame.hpp"
#include "core/pack/PackShows.hpp"
#include "core/pack/TableScript.hpp"

namespace {

using namespace pinball;

pack::TableSpec shipped(bool scripted = false) {
  std::ifstream file(std::string(PINBALL_TABLES_DIR) +
                     "/molten_sugar_kingdom/table.json");
  const std::string json{std::istreambuf_iterator<char>(file), {}};
  std::string error;
  auto spec = pack::loadTable(json, error);
  CHECK(spec.has_value());
  CHECK(error.empty());
  if (!spec) {
    return {};
  }
  if (!scripted) {
    spec->script.clear();  // The test tells the script itself.
  }
  return std::move(*spec);
}

constexpr Vec2 kSafe{450.0F, 700.0F};

// The rules, told what happened by hand.
struct Molten {
  Molten() : game(shipped()), script(pack::makeScript("molten_sugar_kingdom")) {
    tell("start");
    tell("ball");
  }
  // What the event scored, the thermometer's step awards aside (they are
  // checked on their own). `told` holds the moments it raised.
  std::uint64_t tell(std::string_view event) {
    const std::size_t from = game.moments().size();
    const std::uint64_t before = game.score();
    script->event(game, event);
    script->step(game);
    told.clear();
    const auto moments = game.moments();
    for (std::size_t i = from; i < moments.size(); ++i) {
      told.push_back(moments[i]);
      seen.emplace(moments[i].name);
    }
    std::uint64_t steps = 0;
    for (const pack::Moment& m : told) {
      if (m.name == "thermometer_step") {
        steps += m.points;
      }
    }
    return game.score() - before - steps;
  }
  std::uint64_t times(std::string_view event, int n) {
    std::uint64_t scored = 0;
    for (int i = 0; i < n; ++i) {
      scored += tell(event);
    }
    return scored;
  }
  void wait(double seconds) {
    const int steps = static_cast<int>(std::lround(seconds / pack::PackGame::kStepSeconds));
    for (int i = 0; i < steps; ++i) {
      game.placeBall(0, kSafe, {});
      game.step({});
      script->step(game);
      for (const pack::Moment& m : game.moments()) {
        seen.emplace(m.name);
      }
    }
  }
  [[nodiscard]] bool saw(const std::string& name) const { return seen.contains(name); }
  [[nodiscard]] bool said(std::string_view name) const {
    return std::ranges::any_of(told, [name](const pack::Moment& m) { return m.name == name; });
  }
  // A value the last event's moment of that name carried, or -1.
  [[nodiscard]] std::int64_t value(std::string_view moment, std::string_view key) const {
    for (const pack::Moment& m : told) {
      if (m.name == moment) {
        const pack::LiveValue* v = m.values.find(key);
        return v != nullptr ? v->number : -1;
      }
    }
    return -1;
  }
  [[nodiscard]] bool on(std::string_view lamp) const { return game.lampOn(lamp); }
  [[nodiscard]] bool raised() const { return game.isRaised("rising_lava_anvil"); }

  // Shots.
  void caramel() { times("rail:ramp_licorice_spiral", 3); }
  void magma() { times("hit:bumper_lava_orange", 8); }
  void citrus() { times("hit:target_caldera_1", 4); }
  void bank() {
    for (const char* drop : {"drop_fud_f", "drop_fud_u", "drop_fud_d"}) {
      game.setDown(drop, true);
      tell(std::string("hit:") + drop);
    }
  }
  std::uint64_t bake() {
    std::uint64_t scored = 0;
    for (const char* t : {"target_bake_b", "target_bake_a", "target_bake_k", "target_bake_e"}) {
      scored += tell(std::string("hit:") + t);
    }
    return scored;
  }
  void golem() {
    tell("hit:target_golem_left_fist");
    tell("hit:target_golem_chest_core");
    tell("hit:target_golem_right_fist");
  }
  // Two batches poured, a Shatter played out and the anvil struck.
  void qualify() {
    caramel();
    magma();
    tell("enter:hole_cauldron_pour");
    golem();
    tell("multiballEnd");
    tell("hit:rising_lava_anvil");
    drainBalls();
    tell("ball");
    wait(0.1);
  }
  // Loses every ball but the one the test places.
  void drainBalls() {
    const auto& elements = game.spec().elements;
    const auto hole = std::ranges::find(elements, pack::Element::Kind::Drain, &pack::Element::kind);
    for (int i = 0; i < 6000 && (game.ballsInPlay() > 1 || game.multiball()); ++i) {
      if (i % 2400 == 0) {
        game.saveBall(0.0);
      }
      const auto balls = game.balls();
      for (const pack::Ball& b : balls) {
        // One already over the drain is left to finish its way down it.
        if (b.slot != 0 && b.position.y < hole->center.y - hole->radius) {
          game.placeBall(static_cast<std::size_t>(b.slot), hole->center, {0.0F, 100.0F});
        }
      }
      game.saveBall(0.0);
      game.placeBall(0, kSafe, {});
      game.step({});
      script->step(game);
      for (const pack::Moment& m : game.moments()) {
        seen.emplace(m.name);
      }
    }
    CHECK(game.ballsInPlay() <= 1);
  }

  pack::PackGame game;
  std::unique_ptr<pack::TableScript> script;
  std::vector<pack::Moment> told;
  std::set<std::string, std::less<>> seen;
};

void everydayPoints() {
  Molten t;
  CHECK(t.tell("hit:bumper_lava_orange") == 45'000);
  CHECK(t.tell("hit:bumper_lower_kicker") == 55'000);
  CHECK(t.tell("enter:roll_left_wing_feed") == 50'000);
  CHECK(t.tell("enter:roll_left_escape") == 75'000);
  CHECK(t.tell("enter:roll_right_funnel") == 65'000);
  CHECK(t.tell("enter:roll_right_outlane") == 100'000);
  CHECK(t.tell("enter:hole_chocolate_vuk") == 125'000);
  CHECK(t.tell("enter:hole_cauldron_pour") == 200'000);
  CHECK(t.tell("enter:hole_overboil_vent") == 150'000);
  CHECK(t.tell("hit:target_caldera_2") == 95'000);
  CHECK(t.tell("hit:target_bake_b") == 75'000);
  CHECK(t.tell("hit:target_bake_b") == 30'000);
  CHECK(t.tell("hit:drop_fud_f") == 90'000);
  CHECK(t.tell("enter:roll_hot_h") == 60'000);
  CHECK(t.tell("enter:roll_hot_h") == 25'000);
  CHECK(t.tell("enter:roll_gauge_low") == 40'000);
  CHECK(t.tell("rail:ramp_cauldron_jump") == 300'000);
  Molten ramp;
  CHECK(ramp.tell("rail:ramp_licorice_spiral") == 250'000 + 75'000);
  CHECK(!ramp.said("rail:rail_caramel_cross"));  // The game's to say, at its end.
}

// A ramp rolled back down and the save post pay a little, and heat the magma.
void smallAwards() {
  Molten t;
  CHECK(t.tell("back:ramp_cauldron_jump") == 50'000);
  CHECK(t.said("ramp_rollback"));
  CHECK(t.tell("hit:post_magma_save") == 25'000);
  // Four and one of the hundred; the first step is at 25.
  CHECK(!t.saw("thermometer_step"));
  t.times("back:ramp_cauldron_jump", 4);
  t.times("hit:post_magma_save", 3);
  CHECK(!t.saw("thermometer_step"));  // 24.
  t.tell("hit:post_magma_save");
  CHECK(t.value("thermometer_step", "thermo") == 25);
}

void batches() {
  Molten t;
  t.tell("rail:ramp_licorice_spiral");
  CHECK(t.value("batch_progress", "left") == 2);
  CHECK(t.value("batch_progress", "count") == 0);
  t.tell("rail:ramp_licorice_spiral");
  CHECK(!t.raised());
  t.tell("rail:ramp_licorice_spiral");
  CHECK(t.said("batch_ready"));
  CHECK(t.said("tower_rise"));
  CHECK(t.raised());
  t.times("hit:bumper_lava_orange", 7);
  CHECK(t.value("batch_progress", "left") == 1);
  t.tell("hit:bumper_lava_orange");
  CHECK(t.said("batch_ready"));
  t.times("hit:target_caldera_1", 3);
  CHECK(!t.said("batch_ready"));
  t.tell("hit:target_caldera_1");
  CHECK(t.said("batch_ready"));
  // Royal Fudge takes both banks, and one twice is not enough.
  t.bake();
  CHECK(!t.said("batch_ready"));
  t.wait(2.0);
  t.bake();
  CHECK(!t.said("batch_ready"));
  t.bank();
  CHECK(t.said("batch_ready"));
}

void pours() {
  Molten t;
  t.caramel();
  // One batch, no heat, no temper: the first base and the pot.
  CHECK(t.tell("enter:hole_cauldron_pour") == 2'000'000 + 3'000'000);
  CHECK(t.said("batch_poured"));
  CHECK(t.value("batch_poured", "total_x") == 1);
  CHECK(!t.raised() || t.game.riserHeight(0) >= 0.0F);
  CHECK(t.on("lamp_batch_caramel_glaze"));
  // A poured batch does not fill again until all four are.
  t.tell("rail:ramp_licorice_spiral");
  CHECK(!t.said("batch_progress"));
  // Heat 2 and temper 3 make 4X of the second base, and the pot the anvil fed.
  t.magma();
  t.tell("enter:hole_overboil_vent");
  t.times("hit:rising_lava_anvil", 2);
  CHECK(t.tell("enter:hole_cauldron_pour") == 2'500'000 * 4 + 4'000'000);
  CHECK(t.value("batch_poured", "heat") == 2);
  CHECK(t.value("batch_poured", "temper") == 3);
  // All is reset by it.
  CHECK(!t.on("lamp_overboil_2x"));
  CHECK(!t.on("lamp_anvil_strike_1") || t.raised());
  t.citrus();
  CHECK(t.tell("enter:hole_cauldron_pour") == 3'000'000 + 3'000'000);
  t.bake();
  t.bank();
  t.wait(2.0);
  CHECK(t.tell("enter:hole_cauldron_pour") == 3'500'000 + 3'000'000);
  // The fourth empties the cycle: caramel fills again, at the first base.
  // (The thermometer is full by now, so the pour's points are read alone.)
  t.caramel();
  t.tell("enter:hole_cauldron_pour");
  CHECK(t.value("batch_poured", "points") == 2'000'000 + 3'000'000);
}

void royalBlend() {
  Molten t;
  t.caramel();
  t.magma();
  CHECK(t.tell("enter:hole_cauldron_pour") == (2'000'000 + 2'500'000) * 3 / 2 + 3'000'000);
  CHECK(t.said("batch_royal_blend"));
  CHECK(t.value("batch_royal_blend", "blend") == 2);
  // Four at once at 8X would be over the cap; the pot is on top of it.
  Molten most;
  most.caramel();
  most.magma();
  most.citrus();
  most.bake();
  most.bank();
  most.times("enter:hole_overboil_vent", 3);
  most.times("hit:rising_lava_anvil", 4);
  CHECK(most.saw("bonus:golden_temper"));
  CHECK(most.tell("enter:hole_cauldron_pour") == 60'000'000 + 5'000'000);
  CHECK(most.value("batch_royal_blend", "total_x") == 8);
}

void overboil() {
  Molten t;
  t.caramel();
  CHECK(t.tell("enter:hole_overboil_vent") == 250'000);
  CHECK(t.value("batch_overboil", "heat") == 2);
  CHECK(t.value("batch_overboil", "seconds") == 15);
  CHECK(t.on("lamp_overboil_2x"));
  t.wait(5.0);
  t.tell("enter:hole_overboil_vent");
  t.tell("enter:hole_overboil_vent");
  CHECK(t.on("lamp_overboil_6x") && !t.on("lamp_overboil_2x") && !t.on("lamp_overboil_4x"));
  t.wait(3.0);
  // At 4X a visit pays and leaves the timer alone.
  CHECK(t.tell("enter:hole_overboil_vent") == 250'000);
  CHECK(t.value("batch_overboil", "heat") == 4);
  CHECK(t.value("batch_overboil", "seconds") == 12);
  t.seen.clear();
  t.wait(7.9);
  CHECK(!t.saw("batch_boilover_warn"));
  t.wait(0.2);
  CHECK(t.saw("batch_boilover_warn"));
  CHECK(!t.saw("batch_boilover"));
  t.wait(4.0);
  CHECK(t.saw("batch_boilover"));
  CHECK(!t.on("lamp_overboil_6x"));
  // The batch is still ready, at 1X.
  CHECK(t.tell("enter:hole_cauldron_pour") == 5'000'000);
}

void anvil() {
  Molten t;
  t.caramel();
  CHECK(t.tell("hit:rising_lava_anvil") == 500'000);
  CHECK(t.value("hit:rising_lava_anvil", "temper") == -1);  // The engine's moment.
  t.times("hit:rising_lava_anvil", 2);
  CHECK(!t.saw("bonus:golden_temper"));
  CHECK(t.tell("hit:rising_lava_anvil") == 500'000 + 5'000'000);
  CHECK(t.said("bonus:golden_temper"));
  CHECK(t.said("multiball_start:forge_spark"));
  CHECK(t.game.ballsInPlay() == 2);
  // Once, and the anvil stays up, however many balls are lost.
  CHECK(t.tell("hit:rising_lava_anvil") == 500'000);
  t.tell("multiballEnd");
  t.wait(1.0);
  CHECK(t.raised());
  CHECK(t.tell("enter:hole_cauldron_pour") == 2'000'000 * 5 + 3'000'000 + 5 * 500'000);
  CHECK(!t.raised());
}

void shatter() {
  Molten t;
  CHECK(t.tell("hit:target_golem_left_fist") == 120'000);
  CHECK(t.value("golem_armor_crack", "count") == 1);
  CHECK(t.value("golem_armor_crack", "left") == 2);
  t.tell("hit:target_golem_chest_core");
  CHECK(t.tell("hit:target_golem_right_fist") == 120'000 + 750'000);
  CHECK(t.said("multiball_start:shatter"));
  CHECK(t.game.ballsInPlay() == 3);
  CHECK(t.on("lamp_golem_shattered"));
  // The two gold lanes, going round.
  CHECK(t.tell("rail:ramp_licorice_spiral") >= 2'200'000);
  CHECK(t.said("jackpot:shard"));
  t.tell("rail:ramp_licorice_spiral");
  CHECK(!t.said("jackpot:shard"));
  CHECK(t.tell("hit:target_golem_left_fist") == 3'600'000);
  CHECK(t.said("jackpot:core"));
  // The core doubles the next gold one, once.
  t.tell("enter:roll_lava_arch");
  CHECK(t.value("jackpot:shard", "points") == 4'400'000);
  t.tell("hit:bumper_lava_orange");  // The lanes have gone round to the bumpers.
  CHECK(t.value("jackpot:shard", "points") == 2'200'000);
  t.times("hit:target_golem_left_fist", 2);
  CHECK(t.tell("hit:target_golem_left_fist") == 3'600'000 + 2'500'000);  // The fourth.
  CHECK(t.value("golem_wave_regen", "wave") == 2);
  // The new wave is cracked again before the core opens; it pays the same.
  CHECK(t.tell("hit:target_golem_left_fist") == 120'000);
  t.tell("hit:target_golem_chest_core");
  t.tell("hit:target_golem_right_fist");
  CHECK(!t.said("multiball_start:shatter"));
  CHECK(t.tell("hit:target_golem_right_fist") == 3'600'000);
  t.tell("multiballEnd");
  CHECK(!t.on("lamp_golem_shattered"));
  CHECK(t.on("lamp_target_golem_left_fist"));
  // The wave stays for the game, and cracks for the next ball.
  t.drainBalls();
  t.tell("hit:target_golem_left_fist");
  t.tell("drain");
  t.tell("ball");
  t.tell("hit:target_golem_chest_core");
  CHECK(t.value("golem_armor_crack", "count") == 2);
}

void thermometerAndCaldera() {
  Molten t;
  // Bumpers 2% each: 25, 50 and 75 pay as they are passed.
  t.times("hit:bumper_lemon_rogue", 12);
  CHECK(!t.saw("thermometer_step"));
  CHECK(t.tell("hit:bumper_lemon_rogue") == 45'000);
  CHECK(t.value("thermometer_step", "points") == 150'000);
  CHECK(t.value("thermometer_step", "thermo") == 25);
  t.times("hit:bumper_lemon_rogue", 37);  // 100%.
  CHECK(t.saw("caldera_primed"));
  CHECK(t.saw("diverter_open"));
  CHECK(t.raised());
  CHECK(t.on("lamp_thermo_4"));
  CHECK(t.tell("enter:roll_lava_arch") == 120'000 + 800'000);
  CHECK(t.said("multiball_start:caldera"));
  CHECK(t.game.ballsInPlay() == 2);
  t.tell("hit:rising_lava_anvil");  // Temper 2.
  CHECK(t.tell("rail:ramp_cauldron_jump") == 300'000 + 2'000'000 * 2);
  CHECK(t.value("jackpot:volcano", "temper") == 2);
  t.times("rail:ramp_cauldron_jump", 4);
  t.tell("rail:ramp_cauldron_jump");  // The sixth lit shot.
  CHECK(t.said("caldera_escalate"));
  CHECK(t.game.ballsInPlay() == 3);
  t.tell("rail:ramp_cauldron_jump");
  CHECK(t.value("jackpot:volcano", "points") == 4'000'000 * 2);
  t.times("rail:ramp_cauldron_jump", 30);
  CHECK(t.game.ballsInPlay() == 5);
  CHECK(t.value("jackpot:volcano", "points") == 8'000'000 * 2);
  // Nothing fills the thermometer meanwhile; its end empties it.
  t.tell("multiballEnd");
  CHECK(!t.on("lamp_thermo_1"));
  t.tell("rail:ramp_cauldron_jump");
  CHECK(!t.said("jackpot:volcano"));

  // With Shatter running, three balls at most.
  Molten both;
  both.times("hit:bumper_lemon_rogue", 40);
  both.golem();  // Three plates, 6%, and three balls for Shatter.
  both.times("hit:bumper_lemon_rogue", 7);
  both.tell("rail:ramp_licorice_spiral");
  CHECK(both.said("multiball_start:caldera"));
  CHECK(both.game.ballsInPlay() == 3);
  both.times("rail:ramp_cauldron_jump", 12);
  CHECK(both.game.ballsInPlay() == 3);
}

void sugarChain() {
  Molten t;
  t.tell("touch:flip_left");
  t.tell("rail:ramp_licorice_spiral");
  t.tell("touch:flip_right");
  CHECK(t.tell("enter:spinner_peppermint_gorge") == 250'000);
  CHECK(t.value("combo:chain_2x", "chain") == 2);
  CHECK(t.on("lamp_chain_2x") && !t.on("lamp_chain_3x"));
  t.tell("touch:flip_left_wing");
  CHECK(t.tell("enter:hole_overboil_vent") == 150'000 + 500'000);
  CHECK(t.said("combo:chain_3x"));
  t.tell("touch:flip_mid_right");
  t.tell("hit:captive_sugar_cube");
  CHECK(t.value("combo:chain_5x", "points") == 1'000'000);
  t.tell("touch:flip_left");
  t.tell("enter:roll_lava_arch");
  CHECK(t.value("combo:chain_8x", "points") == 2'000'000);
  t.tell("touch:flip_right");
  t.tell("enter:hole_overboil_vent");
  CHECK(t.value("combo:chain_8x", "points") == 3'000'000);
  t.tell("touch:flip_left");
  t.tell("enter:roll_lava_arch");
  CHECK(t.value("combo:chain_8x", "points") == 3'000'000);
  // The same side again, the same shot, or too late: it starts over.
  t.tell("enter:spinner_peppermint_gorge");
  CHECK(!t.said("combo:chain_8x"));
  t.tell("touch:flip_right");
  t.tell("enter:spinner_peppermint_gorge");
  CHECK(!t.said("combo:chain_2x"));
  t.tell("touch:flip_left");
  t.wait(5.1);
  CHECK(!t.on("lamp_chain_2x"));
  t.tell("enter:roll_lava_arch");
  CHECK(!t.said("combo:chain_2x"));
}

void hotAndBonus() {
  Molten t;
  t.tell("enter:roll_hot_h");
  t.tell("enter:roll_hot_o");
  CHECK(t.tell("enter:roll_hot_t") == 60'000 + 500'000);
  CHECK(t.value("bank:hot", "bonus_x") == 2);
  CHECK(t.on("lamp_mult_2x") && !t.on("lamp_roll_hot_h"));
  t.times("enter:roll_lava_arch", 3);
  CHECK(t.value("bank:hot", "bonus_x") == 4);
  // The bonus: what this ball made, times the yield.
  t.tell("rail:ramp_licorice_spiral");
  t.tell("hit:bumper_lava_orange");
  t.tell("hit:target_bake_b");
  CHECK(t.tell("drain") == (100'000 + 75'000 + 15'000 + 30'000) * 4);
  CHECK(t.value("bonus", "bonus_x") == 4);
  CHECK(!t.on("lamp_mult_2x"));
  t.tell("ball");
  CHECK(t.tell("drain") == 100'000);
  // Its cap, before the yield.
  Molten most;
  most.times("rail:ramp_cauldron_jump", 40);
  CHECK(most.tell("drain") == 2'500'000);
}

// A real spinner: ten half turns light a letter and fill the candy.
void spinner() {
  Molten t;
  const auto& elements = t.game.spec().elements;
  const auto found = std::ranges::find(elements, "spinner_peppermint_gorge", &pack::Element::id);
  CHECK(found != elements.end());
  const std::uint64_t before = t.game.score();
  for (int spin = 0; spin < 3; ++spin) {
    t.game.placeBall(0, {found->center.x, found->center.y}, {0.0F, -800.0F});
    t.game.step({});
    t.script->step(t.game);
    t.wait(4.0);
  }
  const auto turned = t.game.spinnerAngle(static_cast<std::size_t>(found - elements.begin()));
  const int halves = static_cast<int>(turned / 3.14159265F);
  CHECK(halves >= 10);
  CHECK(t.game.score() - before >= static_cast<std::uint64_t>(halves) * 35'000);
  CHECK(t.on("lamp_roll_hot_h"));
}

void banksAndKicker() {
  Molten t;
  CHECK(!t.on("lamp_kickback_ready"));
  t.tell("enter:kickback_caramel_left");
  CHECK(t.tell("enter:kickback_caramel_left") == 0);
  t.bank();
  CHECK(t.value("bank:fud", "seconds") == 8);
  CHECK(t.saw("post_up"));
  CHECK(!t.game.isDown("post_magma_save"));
  t.wait(1.3);
  CHECK(!t.game.isDown("drop_fud_f"));
  t.wait(6.6);
  CHECK(!t.saw("post_down"));
  t.wait(0.3);
  CHECK(t.saw("post_down"));
  CHECK(t.game.isDown("post_magma_save"));
  CHECK(t.bake() == 4 * 75'000 + 650'000);
  CHECK(t.saw("bank:bake"));
  CHECK(t.on("lamp_kickback_ready"));
  t.wait(1.3);
  CHECK(!t.on("lamp_target_bake_b"));
  CHECK(t.tell("enter:kickback_caramel_left") == 250'000);
  CHECK(!t.on("lamp_kickback_ready"));
  CHECK(t.tell("enter:kickback_caramel_left") == 0);

  // Every third hit of the cube arms it too, and each opens the gate.
  Molten cube;
  CHECK(cube.tell("hit:captive_sugar_cube") == 150'000);
  CHECK(cube.value("forge_pot_feed", "pot") == 3'350'000);
  CHECK(!cube.game.isDown("diverter_lava_gate") == false);
  cube.wait(8.1);
  CHECK(!cube.game.isDown("diverter_lava_gate"));
  cube.tell("hit:captive_sugar_cube");
  CHECK(!cube.on("lamp_kickback_ready"));
  cube.tell("drain");  // The count is kept.
  cube.tell("ball");
  cube.tell("hit:captive_sugar_cube");
  CHECK(cube.on("lamp_kickback_ready"));
}

// Draws the plunger that long, the script watching, and lets go.
void plunge(Molten& t, double seconds) {
  const int steps = static_cast<int>(std::lround(seconds / pack::PackGame::kStepSeconds));
  InputState drawn;
  drawn.plunger = true;
  for (int i = 0; i < steps; ++i) {
    t.game.placeBall(0, kSafe, {});
    t.game.step(drawn);
    t.script->step(t.game);
  }
  t.tell("launch");
}

// Chooses a gauge zone (0 low, 1 mid, 2 high) with the right flipper.
void choose(Molten& t, int zone) {
  t.game.placeBall(0, t.game.spec().ballStart, {});
  for (int i = 0; i < 3 && !t.on(std::array{"lamp_roll_gauge_low", "lamp_roll_gauge_mid",
                                            "lamp_roll_gauge_high"}
                                     .at(static_cast<std::size_t>(zone)));
       ++i) {
    t.tell("flip:right");
  }
}

void skillShots() {
  // The hold decides: the band of the locked zone pays.
  constexpr std::array<double, 3> kIn{0.45, 0.65, 0.9};
  for (int zone = 0; zone < 3; ++zone) {
    for (int held = 0; held < 3; ++held) {
      Molten t;
      choose(t, zone);
      plunge(t, kIn.at(static_cast<std::size_t>(held)));
      const bool paid = t.tell("hit:bumper_lava_orange") == 45'000 + 750'000;
      CHECK(paid == (zone == held));
      CHECK(t.saw("skill_shot:sweet_spot") == (zone == held));
    }
  }
  // Too soft is no band at all.
  Molten soft;
  choose(soft, 0);
  plunge(soft, 0.2);
  CHECK(soft.tell("hit:bumper_lava_orange") == 45'000);
  // Or the ball crosses the locked zone's own sensor first, however long held.
  Molten crossed;
  choose(crossed, 1);
  plunge(crossed, 0.2);
  CHECK(crossed.tell("enter:roll_gauge_low") == 40'000);
  CHECK(crossed.tell("enter:roll_gauge_mid") == 40'000 + 750'000);
  Molten hot;
  choose(hot, 2);
  plunge(hot, 0.2);
  CHECK(hot.tell("enter:roll_hot_t") == 60'000 + 750'000);
  // A lower switch ends that chance.
  Molten down;
  choose(down, 1);
  plunge(down, 0.2);
  down.tell("hit:bumper_lava_orange");
  CHECK(down.tell("enter:roll_gauge_mid") == 40'000);
  // The zone locks as the draw begins: neither the sweep nor a flipper moves it.
  Molten sweep;  // Begins low; held past the low zone's 1.2 s turn.
  plunge(sweep, 1.5);
  CHECK(!sweep.on("lamp_roll_gauge_mid"));
  CHECK(sweep.on("lamp_roll_gauge_low"));
  Molten locked;
  choose(locked, 1);
  locked.game.placeBall(0, locked.game.spec().ballStart, {});
  InputState drawing;
  drawing.plunger = true;
  locked.game.step(drawing);
  locked.script->step(locked.game);
  locked.tell("flip:right");
  CHECK(locked.on("lamp_roll_gauge_mid"));
  plunge(locked, 0.65);
  CHECK(locked.tell("hit:bumper_lava_orange") == 45'000 + 750'000);

  // The pips show the band being held.
  Molten pips;
  pips.game.placeBall(0, pips.game.spec().ballStart, {});
  InputState drawn;
  drawn.plunger = true;
  const auto held = [&pips, &drawn](int steps) {
    for (int i = 0; i < steps; ++i) {
      pips.game.step(drawn);
      pips.script->step(pips.game);
    }
    int lit = 0;
    for (const char* pip : {"lamp_plunger_pip_1", "lamp_plunger_pip_2", "lamp_plunger_pip_3",
                            "lamp_plunger_pip_4"}) {
      lit += pips.on(pip) ? 1 : 0;
    }
    return lit;
  };
  CHECK(held(48) == 1);  // 0.4 s is low: pip 1 from 0.30 s, pip 2 from 0.43 s.
  CHECK(held(12) == 2);  // 0.5 s.
  CHECK(held(24) == 3);  // 0.7 s.
  CHECK(held(36) == 4);  // 1.0 s.

  // A full plunge, up the jump within 5 s.
  Molten snap;
  plunge(snap, 0.9);
  CHECK(snap.on("lamp_mid_right_lit"));
  snap.wait(4.5);
  snap.tell("touch:flip_mid_right");
  CHECK(snap.tell("rail:ramp_cauldron_jump") >= 300'000 + 1'750'000);
  CHECK(snap.said("skill_shot:forge_snap"));
  CHECK(snap.said("batch_ready"));
  CHECK(snap.on("lamp_kickback_ready"));
  // Or up the spiral, whatever was touched.
  Molten spiral;
  plunge(spiral, 0.9);
  spiral.tell("touch:flip_left");
  spiral.tell("rail:ramp_licorice_spiral");
  CHECK(spiral.said("skill_shot:forge_snap"));
  spiral.tell("rail:ramp_licorice_spiral");
  CHECK(!spiral.said("skill_shot:forge_snap"));  // Once.
  Molten late;
  plunge(late, 0.9);
  late.wait(5.1);
  late.tell("rail:ramp_licorice_spiral");
  CHECK(!late.said("skill_shot:forge_snap"));
  Molten half;
  plunge(half, 0.7);
  CHECK(!half.on("lamp_mid_right_lit"));
  half.tell("rail:ramp_licorice_spiral");
  CHECK(!half.said("skill_shot:forge_snap"));
  Molten other;  // Off any flipper, and off as many as it takes.
  plunge(other, 0.9);
  other.tell("touch:flip_left");
  other.tell("touch:flip_mid_right");
  other.tell("touch:flip_left");
  other.tell("rail:ramp_cauldron_jump");
  CHECK(other.said("skill_shot:forge_snap"));

  // The whole way through the game: the draw, the release and the sensors.
  for (const int steps : {48, 108}) {
    pack::PackGame game(shipped(true));
    std::set<std::string> seen;
    const auto run = [&game, &seen](const InputState& in, int n) {
      for (int i = 0; i < n; ++i) {
        game.step(in);
        for (const pack::Moment& m : game.moments()) {
          seen.insert(m.name);
        }
      }
    };
    run({}, 12);
    InputState pull;
    pull.plunger = true;
    run(pull, steps);
    run({}, 360);
    // The sweep starts low: a low hold pays. A full one does not, though it
    // crosses the low sensor, as every launch does.
    CHECK(seen.contains("skill_shot:sweet_spot") == (steps == 48));
  }
}

void extraBalls() {
  Molten t;
  t.caramel();
  t.magma();
  t.tell("enter:hole_cauldron_pour");
  CHECK(!t.saw("extra_ball:lit"));
  t.citrus();
  t.tell("enter:hole_cauldron_pour");
  CHECK(t.saw("extra_ball:lit"));
  CHECK(t.on("lamp_extra_ball"));
  t.tell("enter:hole_overboil_vent");
  CHECK(t.game.extraBalls() == 1);
  CHECK(!t.on("lamp_extra_ball"));
  // One a game: two Shatters then pay the reserve.
  const auto twoShatters = [](Molten& game) {
    for (int i = 0; i < 2; ++i) {
      game.golem();
      game.tell("multiballEnd");
      game.drainBalls();
    }
  };
  CHECK(!t.saw("extra_ball:reserve_points"));
  twoShatters(t);
  CHECK(t.saw("extra_ball:reserve_points"));
  CHECK(!t.on("lamp_extra_ball"));
  // A lit one not collected goes with the ball.
  Molten lost;
  twoShatters(lost);
  CHECK(lost.on("lamp_extra_ball"));
  lost.tell("drain");
  CHECK(!lost.on("lamp_extra_ball"));
}

void tiltAndDrain() {
  Molten t;
  t.caramel();
  t.tell("enter:hole_overboil_vent");
  t.times("hit:rising_lava_anvil", 4);  // 5X, pot 5M.
  t.bank();
  t.tell("tilt");
  CHECK(!t.raised());
  CHECK(t.game.isDown("post_magma_save"));
  CHECK(t.tell("drain") == 0);  // No bonus.
  CHECK(!t.saw("bonus"));
  t.tell("ball");
  // Half the pot, never under three million; heat and temper at 1X.
  CHECK(t.tell("enter:hole_cauldron_pour") == 2'000'000 + 3'000'000);

  // The pot's half is kept when it is over the floor.
  Molten pot;
  pot.caramel();
  pot.times("hit:captive_sugar_cube", 10);  // 6.5M.
  pot.tell("drain");
  pot.tell("ball");
  CHECK(pot.tell("enter:hole_cauldron_pour") >= 2'000'000 + 3'250'000);

  // A ready batch carries over, and lets the anvil up on the first switch.
  Molten carry;
  carry.caramel();
  carry.tell("drain");
  CHECK(!carry.raised());
  carry.wait(1.0);
  carry.tell("ball");
  CHECK(!carry.raised());
  carry.tell("launch");
  carry.tell("hit:target_bake_b");
  CHECK(carry.raised());
  // Or 0.8 s after the launch.
  Molten later;
  later.caramel();
  later.tell("drain");
  later.wait(1.0);
  later.tell("ball");
  later.tell("launch");
  later.wait(0.7);
  CHECK(!later.raised());
  later.wait(0.2);
  CHECK(later.raised());

  // Cracks, batch progress and the thermometer stay.
  Molten keep;
  keep.tell("rail:ramp_licorice_spiral");
  keep.tell("hit:target_golem_left_fist");
  keep.tell("drain");
  keep.tell("ball");
  keep.tell("rail:ramp_licorice_spiral");
  CHECK(keep.value("batch_progress", "left") == 1);
  keep.tell("hit:target_golem_chest_core");
  CHECK(keep.value("golem_armor_crack", "count") == 2);
}

// How a lamp blinks: 0 if it is not blinking.
double blinks(const Molten& t, std::string_view lamp) {
  const int at = t.game.spec().findLamp(lamp);
  CHECK(at >= 0);
  const auto i = static_cast<std::size_t>(at);
  return at >= 0 && t.game.lampState(i) == 2 ? t.game.lampStyle(i).hz : 0.0;
}

// The five gold lanes of Shatter, two at a time, in the design's order.
void shatterLanes() {
  constexpr std::array<const char*, 5> kLamps{
      "lamp_shot_licorice_ramp_arrow", "lamp_shot_cauldron_jump_arrow",
      "lamp_shot_cauldron_arch_arrow", "lamp_shot_overboil_vent_arrow",
      "lamp_shot_gorge_bumpers_arrow"};
  Molten t;
  t.golem();
  const auto lit = [&t, &kLamps](std::size_t a, std::size_t b) {
    for (std::size_t i = 0; i < kLamps.size(); ++i) {
      CHECK((blinks(t, kLamps[i]) == 2.0) == (i == a || i == b));
    }
  };
  const auto collects = [&t](std::string_view event) {
    t.tell(event);
    return t.said("jackpot:shard");
  };
  lit(0, 1);
  CHECK(!collects("enter:roll_lava_arch"));
  CHECK(collects("rail:ramp_cauldron_jump"));
  lit(2, 3);
  // The cauldron is no lane of Shatter's.
  CHECK(!collects("enter:hole_cauldron_pour"));
  CHECK(!collects("enter:hole_cauldron_pour"));
  CHECK(collects("enter:hole_overboil_vent"));
  lit(4, 0);
  CHECK(!collects("hit:bumper_lemon_rogue"));
  CHECK(!collects("hit:bumper_lower_kicker"));
  CHECK(collects("hit:bumper_berry_pink"));
  lit(1, 2);
  CHECK(collects("enter:roll_lava_arch"));
  lit(3, 4);
  CHECK(collects("hit:bumper_mint_turq"));
  lit(0, 1);
  CHECK(collects("rail:ramp_licorice_spiral"));
  lit(2, 3);
}

// All three golem targets, both ramps and the anvil hit the boss.
void bossShots() {
  Molten t;
  t.qualify();
  t.tell("enter:hole_overboil_vent");
  int hp = 100;
  for (const char* shot :
       {"hit:target_golem_left_fist", "hit:target_golem_chest_core",
        "hit:target_golem_right_fist", "rail:ramp_licorice_spiral", "rail:ramp_cauldron_jump",
        "hit:rising_lava_anvil"}) {
    CHECK(t.tell(shot) == 15'000'000);
    hp -= 10;
    CHECK(t.value("jackpot:eruption", "hp") == hp);
  }
}

// Candy Cataclysm: the two ramps pay 40,000,000 and raise the multiplier;
// every other switch pays 250,000 times it.
void cataclysmSwitches() {
  Molten t;
  t.qualify();
  t.tell("enter:hole_overboil_vent");
  t.bake();  // Arms the kicker.
  t.times("hit:rising_lava_anvil", 10);
  CHECK(t.saw("mode_complete:eruption_victory"));
  const std::array<const char*, 9> others{
      "hit:target_golem_chest_core", "hit:target_golem_left_fist", "hit:rising_lava_anvil",
      "enter:hole_cauldron_pour",    "enter:hole_overboil_vent",   "enter:roll_lava_arch",
      "hit:captive_sugar_cube",      "hit:target_caldera_1",       "enter:hole_chocolate_vuk"};
  for (const char* other : others) {
    CHECK(t.tell(other) == 250'000);
    CHECK(!t.said("jackpot:victory_lap"));
  }
  CHECK(t.tell("rail:ramp_licorice_spiral") == 40'000'000);
  CHECK(t.value("jackpot:victory_lap", "frenzy_x") == 2);
  for (const char* other : others) {
    CHECK(t.tell(other) == 500'000);
  }
  CHECK(t.tell("enter:kickback_caramel_left") == 500'000);
  CHECK(t.tell("rail:ramp_cauldron_jump") == 40'000'000);
  CHECK(t.value("jackpot:victory_lap", "frenzy_x") == 3);
  CHECK(t.tell("hit:target_golem_chest_core") == 750'000);
}

// Every hit on the four lit shots pays the Volcano Jackpot and counts to six.
void volcanoShots() {
  Molten t;
  t.times("hit:bumper_lemon_rogue", 50);
  t.tell("enter:roll_lava_arch");
  CHECK(t.said("multiball_start:caldera"));
  // The jump is last: the cauldron entry that ends it is the same shot.
  const std::array<const char*, 6> shots{"enter:roll_lava_arch",      "enter:hole_cauldron_pour",
                                         "rail:ramp_licorice_spiral", "enter:roll_lava_arch",
                                         "enter:hole_cauldron_pour",  "rail:ramp_cauldron_jump"};
  for (std::size_t i = 0; i < shots.size(); ++i) {
    CHECK(!t.said("caldera_escalate"));
    t.tell(shots[i]);
    CHECK(t.value("jackpot:volcano", "points") == 2'000'000);
  }
  CHECK(t.said("caldera_escalate"));
  t.tell("hit:rising_lava_anvil");
  t.tell("enter:roll_lava_arch");
  CHECK(t.value("jackpot:volcano", "points") == 4'000'000 * 2);
}

// With one already lit, a further threshold pays the reserve: none waits.
void oneExtraBallLit() {
  Molten t;
  const auto shatter = [&t] {
    t.golem();
    t.tell("multiballEnd");
    t.drainBalls();
  };
  shatter();
  CHECK(!t.on("lamp_extra_ball"));
  shatter();
  CHECK(t.on("lamp_extra_ball"));
  shatter();
  t.golem();
  CHECK(t.saw("extra_ball:reserve_points"));
  t.tell("multiballEnd");
  t.drainBalls();
  t.tell("enter:hole_overboil_vent");
  CHECK(t.game.extraBalls() == 1);
  CHECK(!t.on("lamp_extra_ball"));
  // One earned is the most: the next threshold lights none.
  shatter();
  shatter();
  CHECK(!t.on("lamp_extra_ball"));
}

// What {count} and {left} say, and how often the spinner says them.
void batchProgress() {
  Molten t;
  t.caramel();
  t.tell("hit:target_caldera_1");
  CHECK(t.value("batch_progress", "count") == 1);
  CHECK(t.value("batch_progress", "left") == 3);
  t.tell("enter:hole_cauldron_pour");
  t.tell("hit:target_caldera_1");
  CHECK(t.value("batch_progress", "count") == 1);  // Poured counts too.
  CHECK(t.value("batch_progress", "left") == 2);

  Molten spun;
  const auto& elements = spun.game.spec().elements;
  const auto found = std::ranges::find(elements, "spinner_peppermint_gorge", &pack::Element::id);
  CHECK(found != elements.end());
  std::vector<double> said;
  double readyAt = -1.0;
  int halves = 0;
  for (int i = 0; i < 12'000 && readyAt < 0.0; ++i) {
    if (i % 900 == 0) {
      spun.game.placeBall(0, found->center, {0.0F, -1600.0F});
    } else if (i % 900 > 60) {
      spun.game.placeBall(0, kSafe, {});
    }
    spun.game.step({});
    spun.script->step(spun.game);
    for (const pack::Moment& m : spun.game.moments()) {
      if (m.name == "batch_progress") {
        said.push_back(spun.game.seconds());
      } else if (m.name == "batch_ready") {
        readyAt = spun.game.seconds();
      }
    }
  }
  halves = static_cast<int>(
      spun.game.spinnerAngle(static_cast<std::size_t>(found - elements.begin())) / 3.14159265F);
  CHECK(halves >= 20);
  CHECK(said.size() >= 2);
  CHECK(said.size() < 19);
  for (std::size_t i = 1; i < said.size(); ++i) {
    CHECK(said[i] - said[i - 1] >= 0.749);
  }
  CHECK(readyAt >= 0.0);  // Not held back.

  // Other shots are not held back.
  Molten two;
  two.tell("hit:target_caldera_1");
  two.tell("hit:target_caldera_1");
  CHECK(two.said("batch_progress"));
}

// Citrus Candy's arrow and crystals, and which flipper a shot is from.
void citrusArrow() {
  constexpr const char* kVent = "lamp_shot_overboil_vent_arrow";
  Molten t;
  t.wait(0.1);
  CHECK(blinks(t, kVent) == 1.2);
  CHECK(blinks(t, "lamp_target_caldera_1") == 1.2);
  CHECK(blinks(t, "lamp_target_caldera_2") == 1.2);
  // Shatter's fast blink has it while the vent is one of its lanes.
  t.golem();
  t.tell("rail:ramp_licorice_spiral");
  CHECK(blinks(t, kVent) == 2.0);
  CHECK(blinks(t, "lamp_target_caldera_1") == 1.2);
  t.tell("multiballEnd");
  CHECK(blinks(t, kVent) == 1.2);
  t.citrus();
  CHECK(blinks(t, kVent) == 0.0);
  CHECK(!t.on("lamp_target_caldera_2"));
  t.tell("enter:hole_cauldron_pour");
  CHECK(blinks(t, kVent) == 0.0);
  CHECK(!t.on("lamp_target_caldera_2"));
}

void lastFlipper() {
  Molten t;
  t.tell("touch:flip_left");
  t.tell("rail:ramp_licorice_spiral");
  t.tell("touch:flip_right");
  t.tell("touch:flip_left_wing");
  t.tell("enter:roll_lava_arch");
  CHECK(!t.said("combo:chain_2x"));
  t.tell("touch:flip_left");
  t.tell("touch:flip_mid_right");
  t.tell("enter:hole_overboil_vent");
  CHECK(t.said("combo:chain_2x"));
}

// A game saved in the middle of a ball goes on to pay what it would have.
void resumedBonus() {
  Molten t;
  t.times("rail:ramp_cauldron_jump", 2);
  t.times("hit:bumper_lava_orange", 3);
  t.caramel();
  t.tell("enter:hole_cauldron_pour");
  t.tell("hit:target_bake_b");
  t.tell("hit:target_bake_a");
  t.game.setDown("drop_fud_f", true);
  t.tell("hit:drop_fud_f");
  t.tell("hit:rising_lava_anvil");
  t.tell("enter:roll_lava_arch");
  t.golem();
  t.tell("multiballEnd");
  t.drainBalls();
  pack::Archive out;
  t.script->archive(out);
  Molten other;
  CHECK(other.game.load(t.game.save()));
  pack::Archive in(out.bytes());
  other.script->archive(in);
  CHECK(in.finished());
  other.script->resumed(other.game);
  CHECK(other.game.isDown("drop_fud_f"));
  // The letters already hit stay hit: the other two finish the bank.
  Molten same;
  CHECK(same.game.load(t.game.save()));
  pack::Archive again(out.bytes());
  same.script->archive(again);
  for (Molten* m : {&other, &same}) {
    m->tell("hit:target_bake_k");
    m->tell("hit:target_bake_e");
    CHECK(m->saw("bank:bake"));
  }
  const std::uint64_t whole = [&] {
    t.tell("hit:target_bake_k");
    t.tell("hit:target_bake_e");
    return t.tell("drain");
  }();
  CHECK(whole > 100'000);
  CHECK(other.tell("drain") == whole);
  // Batches poured and Shatters started still count toward the extra balls.
  other.tell("ball");
  other.golem();
  CHECK(other.saw("extra_ball:lit"));
}

// Timers go on with what they had left, and a chain with its step and side.
void resumedTimers() {
  Molten t;
  t.caramel();
  t.tell("enter:hole_overboil_vent");
  t.wait(8.0);
  t.tell("touch:flip_left");
  t.tell("enter:roll_lava_arch");
  t.tell("touch:flip_right");
  t.tell("enter:spinner_peppermint_gorge");
  t.tell("touch:flip_left");
  t.tell("hit:captive_sugar_cube");  // The third step; it holds the diverter open.
  t.wait(2.0);
  pack::Archive out;
  t.script->archive(out);
  Molten other;
  CHECK(other.game.load(t.game.save()));
  pack::Archive in(out.bytes());
  other.script->archive(in);
  CHECK(in.finished());
  other.script->resumed(other.game);
  other.tell("touch:flip_right");
  other.tell("enter:hole_overboil_vent");
  CHECK(other.value("combo:chain_5x", "chain") == 4);
  other.seen.clear();
  CHECK(other.game.isDown("diverter_lava_gate"));
  other.wait(6.1);  // 8 s from the cube, 2 of them gone before the save.
  CHECK(!other.game.isDown("diverter_lava_gate"));
  other.wait(9.0);
  CHECK(other.saw("batch_boilover"));
}

void wizard() {
  Molten t;
  t.caramel();
  t.magma();
  t.tell("enter:hole_cauldron_pour");  // A blend of two counts as two.
  t.golem();
  t.tell("hit:rising_lava_anvil");
  t.wait(0.1);
  CHECK(!t.saw("wizard_lit"));  // Not during a multiball.
  t.tell("multiballEnd");
  t.drainBalls();
  t.wait(0.1);
  CHECK(t.saw("wizard_lit"));
  CHECK(t.on("lamp_wizard_eruption"));
  // The thermometer holds at 99.
  t.times("hit:bumper_lemon_rogue", 30);
  CHECK(!t.saw("caldera_primed"));
  t.tell("enter:hole_overboil_vent");
  CHECK(t.said("mode_start:wizard"));
  CHECK(t.value("mode_start:wizard", "hp") == 100);
  CHECK(t.game.ballsInPlay() == 5);
  CHECK(t.raised());
  CHECK(t.game.lightState() == pack::LightState::Wizard);
  // No pours, no armour: the golem is the boss.
  t.citrus();
  CHECK(t.tell("enter:hole_cauldron_pour") == 200'000);
  CHECK(t.tell("hit:target_golem_left_fist") == 15'000'000);
  CHECK(t.value("jackpot:eruption", "hp") == 90);
  CHECK(t.tell("rail:ramp_licorice_spiral") == 15'000'000);
  t.times("hit:rising_lava_anvil", 7);
  CHECK(!t.saw("jackpot:crown_supernova"));
  CHECK(t.tell("rail:ramp_cauldron_jump") == 15'000'000 + 75'000'000);
  CHECK(t.saw("mode_complete:eruption_victory"));
  // Candy Cataclysm: switches pay the frenzy, major shots 40M and step it.
  CHECK(t.tell("hit:bumper_lava_orange") == 250'000);
  CHECK(t.tell("rail:ramp_licorice_spiral") == 40'000'000);
  CHECK(t.value("jackpot:victory_lap", "frenzy_x") == 2);
  CHECK(t.tell("hit:bumper_lava_orange") == 500'000);
  t.times("rail:ramp_licorice_spiral", 5);
  CHECK(t.tell("hit:target_golem_left_fist") == 1'000'000);
  t.wait(40.0);
  t.drainBalls();
  CHECK(!t.saw("wizard_end"));
  t.wait(5.1);
  CHECK(t.saw("wizard_end"));
  CHECK(!t.saw("wizard:failed"));
  CHECK(!t.raised());
  CHECK(!t.on("lamp_wizard_eruption"));
  CHECK(t.tell("hit:bumper_lava_orange") == 45'000);

  // Balls down to one with the boss alive: failed, and all to earn again.
  Molten lost;
  lost.qualify();
  CHECK(lost.saw("wizard_lit"));
  lost.tell("rail:ramp_cauldron_jump");
  CHECK(lost.said("mode_start:wizard"));
  lost.tell("hit:rising_lava_anvil");
  lost.tell("multiballEnd");
  CHECK(lost.said("wizard:failed"));
  CHECK(!lost.raised());
  lost.drainBalls();
  lost.seen.clear();
  lost.wait(1.0);
  CHECK(!lost.saw("wizard_lit"));

  // Balls still out when the Cataclysm ends play on until one is left.
  Molten out;
  out.qualify();
  out.tell("rail:ramp_cauldron_jump");
  out.times("rail:ramp_cauldron_jump", 10);
  CHECK(out.saw("mode_complete:eruption_victory"));
  out.game.saveBall(60.0);
  out.wait(45.1);
  CHECK(out.game.ballsInPlay() > 1);
  CHECK(!out.saw("wizard_end"));
  CHECK(out.tell("hit:bumper_lava_orange") == 90'000);  // Scoring is as usual again.
  out.tell("multiballEnd");
  CHECK(out.said("wizard_end"));
  CHECK(!out.raised());
}

void statusReadout() {
  pack::PackGame game(shipped(true));
  pack::PackShows shows;
  game.step({});
  pack::PackShows::StatusWords said;
  CHECK(shows.status(game, said));
  CHECK(said.top == "POUR 4 BATCHES");
  CHECK(said.bottom == "POT 3,000,000");
  CHECK(said.strip == "B1 1X");
  Molten t;
  t.caramel();
  pack::LiveValues values;
  CHECK(t.script->status(t.game, values) == "batchActive");
  t.tell("enter:hole_overboil_vent");
  CHECK(t.script->status(t.game, values) == "overboilActive");
  t.golem();
  CHECK(t.script->status(t.game, values) == "shatterActive");
}

// The readout fades in, crosses over, keeps a ticking value in place, and
// goes; less motion only shortens it.
void statusFades() {
  pack::PackGame game(shipped(true));
  pack::PackShows shows;
  pack::StatusBoard board;
  game.step({});
  board.advance(game, shows, 0.09, false);
  CHECK(board.now().words.state == "idleTableTelemetry");
  CHECK(board.now().alpha > 0.7F && board.now().alpha < 0.8F);  // Half of 0.18 s.
  CHECK(board.was().alpha == 0.0F);
  board.advance(game, shows, 0.09, false);
  CHECK(board.now().alpha == 1.0F);
  // A game with no script says nothing: what stood leaves, in the 0.08 s of
  // less motion.
  pack::PackGame other(shipped());
  other.step({});
  board.advance(other, shows, 0.02, true);
  CHECK(board.now().words.state.empty());
  CHECK(board.was().alpha > 0.0F && board.was().alpha < 1.0F);
  board.advance(other, shows, 0.1, true);
  CHECK(board.was().alpha == 0.0F);
}

// The shared policy's style.
void statusStyle() {
  const pack::TableSpec spec = shipped(true);
  const pack::StatusStyle& style = spec.presentation.policy.board.status;
  CHECK(style.line1 == pack::Tone({214, 252, 255}));
  CHECK(style.hurry == pack::Tone({184, 255, 0}));
  CHECK(style.wideAlpha == 0xB8);
  CHECK(style.stripAlpha == 0xCC);
  CHECK(spec.presentation.policy.collarPx == 2.5F);
  CHECK(std::abs(spec.presentation.policy.collarAlpha - 0.78F) < 0.001F);
}

// What the table as built says to the game.
void builtTable() {
  const pack::TableSpec spec = shipped(true);
  CHECK(spec.script == "molten_sugar_kingdom");
  CHECK(spec.ballSaveSeconds == 11.0F);
  CHECK(spec.tiltDecaySeconds == 5.5F);
  CHECK(spec.presentation.status.size() == 9);
  for (const char* state :
       {"wizardActive", "cataclysmActive", "multiballActive", "shatterActive", "calderaActive",
        "overboilActive", "batchActive", "risingAnvilActive", "idleTableTelemetry"}) {
    CHECK(std::ranges::any_of(spec.presentation.status, [state](const auto& lines) {
      return lines.state == state && !lines.bottom.empty();
    }));
  }
  const auto silenced = [&spec](std::string_view winner, std::string_view other) {
    return std::ranges::any_of(spec.presentation.policy.rules, [&](const auto& rule) {
      return rule.winner == winner &&
             std::ranges::find(rule.suppresses, other) != rule.suppresses.end();
    });
  };
  CHECK(silenced("batch_poured", "enter:hole_cauldron_pour"));
  CHECK(silenced("multiball_start:shatter", "golem_armor_crack"));
  CHECK(silenced("mode_start:wizard", "multiball_start:caldera"));
}

// A ball meeting a flipper is told to a script that asks, and makes no noise.
void touches() {
  pack::PackGame game(shipped(true));
  const int flipper = game.spec().findElement("flip_left");
  CHECK(flipper >= 0);
  const pack::Element& e = game.spec().elements[static_cast<std::size_t>(flipper)];
  game.step({});
  game.placeBall(0, {e.center.x + 30.0F, e.center.y - 40.0F}, {0.0F, 200.0F});
  bool heard = false;
  for (int i = 0; i < 240; ++i) {
    game.step({});
    for (const pack::Moment& m : game.moments()) {
      heard |= m.name.starts_with("touch:");
    }
  }
  CHECK(!heard);
}

// The same play gives the same game, and a saved one goes on as it was.
void playedAndSaved() {
  const auto play = [](pack::PackGame& game, int from, int to) {
    for (int i = from; i < to; ++i) {
      InputState in;
      in.plunger = i % 600 < 100;
      in.leftFlipper = i % 97 < 12;
      in.rightFlipper = i % 83 < 11;
      game.step(in);
    }
  };
  pack::PackGame first(shipped(true));
  pack::PackGame second(shipped(true));
  play(first, 0, 12000);
  play(second, 0, 12000);
  CHECK(first.score() == second.score());
  CHECK(first.score() > 0);
  const std::vector<std::uint8_t> saved = first.save();
  CHECK(second.save() == saved);
  pack::PackGame third(shipped(true));
  CHECK(third.load(saved));
  CHECK(third.save() == saved);
  // (A restored game's physics is not the original's to the last bit, so it
  // is not asked to score the same from here on.)
  play(third, 12000, 18000);
  play(first, 12000, 18000);
  play(second, 12000, 18000);
  CHECK(first.score() == second.score());
  CHECK(first.save() == second.save());

  // What the rules remember goes through an archive whole.
  Molten t;
  t.caramel();
  t.magma();
  t.golem();
  pack::Archive out;
  t.script->archive(out);
  pack::Archive in(out.bytes());
  Molten other;
  other.script->archive(in);
  CHECK(in.finished());
  pack::Archive again;
  other.script->archive(again);
  CHECK(again.bytes() == out.bytes());
}

}  // namespace

void testMolten() {
  smallAwards();
  builtTable();
  statusStyle();
  statusFades();
  everydayPoints();
  batches();
  pours();
  royalBlend();
  overboil();
  anvil();
  shatter();
  thermometerAndCaldera();
  sugarChain();
  hotAndBonus();
  spinner();
  banksAndKicker();
  skillShots();
  extraBalls();
  shatterLanes();
  bossShots();
  cataclysmSwitches();
  volcanoShots();
  oneExtraBallLit();
  batchProgress();
  citrusArrow();
  lastFlipper();
  resumedBonus();
  resumedTimers();
  tiltAndDrain();
  wizard();
  statusReadout();
  touches();
  playedAndSaved();
}
