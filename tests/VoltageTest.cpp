// Voltage Fang Festival's rules (design 4.8), on a table of the test's own, and
// a game on the table as built in assets_off/: it is not offered yet.
#include <algorithm>
#include <array>
#include <cstdint>
#include <fstream>
#include <iterator>
#include <map>
#include <memory>
#include <set>
#include <string>
#include <string_view>

#include "Check.hpp"
#include "Suites.hpp"
#include "core/pack/Archive.hpp"
#include "core/pack/PackGame.hpp"
#include "core/pack/PackShows.hpp"
#include "core/pack/TableScript.hpp"

namespace pack = pinball::pack;

namespace {

// Walled, so that every ball comes down to the drain.
pack::TableSpec table(bool scripted) {
  const std::string text = std::string(R"json({"format": 1, "id": "voltage", "title": "Voltage",
"width": 640, "height": 960, "ballDiameter": 22,
)json") + (scripted ? R"("script": "voltage_fang_festival",)" : "") +
                           R"json(
"plunger": {"ball": [610, 900]},
"art": {"background": "bg.png", "ball": "ball.png"},
"designRules": {
 "rampRollback": {"awardPoints": 45000, "hypePct": 3},
 "savePostBounce": {"awardPoints": 25000, "hypePct": 2},
 "skillShot": {"overdriveBlowout": {"fullPlungeMinHoldSec": 0.9, "fullPlungeRampWindowSec": 5,
  "fullPlungeTriggerSensors": ["roll_amp_skill_3", "roll_amp_skill_2", "roll_amp_skill_1",
                               "hole_stage_vuk"]}}},
"elements": [
 {"type": "flipper", "id": "left", "button": "left", "pivot": [180,860], "length": 80,
  "baseRadius": 10, "tipRadius": 6, "restDeg": 30, "activeDeg": -30},
 {"type": "drain", "center": [320,945], "size": [640,30]},
 {"type": "wall", "points": [[2,958],[2,2],[638,2],[638,958]]},
 {"type": "wall", "points": [[590,914],[636,914]]},
 {"type": "hole", "id": "hole_kaiju_mouth", "center": [300,200], "radius": 20, "hold": 0.3,
  "exit": [300,400], "exitVelocity": [0,200]},
 {"type": "target", "id": "target_amp_a", "points": [[100,230],[100,270]]},
 {"type": "target", "id": "target_amp_m", "points": [[100,330],[100,370]]},
 {"type": "target", "id": "target_amp_p", "points": [[100,430],[100,470]]},
 {"type": "drop", "id": "drop_rok_r", "points": [[40,500],[40,520]]},
 {"type": "drop", "id": "drop_rok_o", "points": [[40,540],[40,560]]},
 {"type": "drop", "id": "drop_rok_k", "points": [[40,580],[40,600]]},
 {"type": "spinner", "id": "spinner_vinyl_record", "center": [500,500], "radius": 20},
 {"type": "riser", "id": "rising_pyro_riser", "center": [200,600], "radius": 12, "seconds": 0.36},
 {"type": "spinner", "id": "spinner_left_lightning", "center": [100,750], "radius": 20}
]})json";
  std::string error;
  auto spec = pack::loadTable(text, error);
  CHECK(error.empty());
  return spec ? std::move(*spec) : pack::TableSpec{};
}

// The rules, told what happened by hand.
struct Voltage {
  Voltage() : game(table(false)), script(pack::makeScript("voltage_fang_festival")) {
    tell("start");
    tell("ball");
  }
  // What the script paid for it.
  std::uint64_t tell(std::string_view event) {
    game.placeBall(0, {450, 600}, {});
    game.step({});
    note();
    const std::uint64_t before = game.score();
    script->event(game, event);
    script->step(game);
    note();
    return game.score() - before;
  }
  void tell(std::string_view event, int times) {
    for (int i = 0; i < times; ++i) {
      tell(event);
    }
  }
  // The plunger held so long, with the ball on it.
  void pull(double seconds) {
    for (int i = 0; i < static_cast<int>(seconds / pack::PackGame::kStepSeconds + 0.5); ++i) {
      game.placeBall(0, {610, 900}, {});
      game.step({.plunger = true});
      script->step(game);
      note();
    }
  }
  void frame() {
    game.placeBall(0, {450, 600}, {});
    game.step({});
    script->step(game);
    note();
  }
  void wait(double seconds) {
    for (int i = 0; i < static_cast<int>(seconds / pack::PackGame::kStepSeconds + 0.5); ++i) {
      frame();
    }
  }
  // Loses every ball but the first, and waits for the multiball to be over.
  void oneBall() {
    for (int i = 0; i < 6000 && (game.multiball() || game.ballCount() > 1); ++i) {
      for (std::size_t slot = 1; slot < 8; ++slot) {
        if (game.ballAt(slot)) {
          game.placeBall(slot, {320, 945}, {0, 100});
        }
      }
      frame();
    }
    CHECK(!game.multiball());
    tell("multiballEnd");
  }
  void note() {
    for (const pack::Moment& m : game.moments()) {
      ++seen[m.name];
      last[m.name] = m.points;
      if (const pack::LiveValue* perk = m.values.find("perk")) {
        perks.emplace(perk->text);
      }
      if (const pack::LiveValue* gain = m.values.find("hype_gain")) {
        gained[m.name] = gain->number;
      }
    }
  }
  [[nodiscard]] bool saw(const std::string& name) const { return seen.contains(name); }
  [[nodiscard]] int times(const std::string& name) const {
    const auto it = seen.find(name);
    return it == seen.end() ? 0 : it->second;
  }
  [[nodiscard]] std::uint64_t paid(const std::string& name) const {
    const auto it = last.find(name);
    return it == last.end() ? 0 : it->second;
  }

  // Ways to the band.
  void bass() { tell("rail:ramp_crowd_surf", 2); }
  void guitar() { tell("rail:ramp_guitar_fretboard", 2); }
  void vocals() { tell("enter:hole_kaiju_mouth", 2); }
  void fullBand() {
    bass();
    guitar();
    vocals();
    wait(2.1);
  }
  void drumSolo() { tell("hit:bumper_drum_snare", 4); }
  // The three concert milestones.
  void pyro() {
    spell();
    tell("hit:rising_pyro_riser");
  }
  void spell() {
    tell("hit:target_amp_a");
    tell("hit:target_amp_m");
    tell("hit:target_amp_p");
  }
  [[nodiscard]] std::int64_t hype() const {
    pack::LiveValues values;
    static_cast<void>(script->status(game, values));
    return values.find("hype")->number;
  }
  void duel() {
    for (int i = 0; i < 12 && !game.multiball(); ++i) {
      tell("hit:captive_guitar_pick");
    }
  }
  void winDuel() {
    duel();
    seen.erase("mode_complete:hype_duel");
    for (int i = 0; i < 9 && !saw("mode_complete:hype_duel"); ++i) {
      tell("rail:ramp_crowd_surf");
    }
    oneBall();
  }
  void band() {
    fullBand();
    drumSolo();
    oneBall();
  }
  void drain() {
    tell("drain");
    tell("ball");
  }

  pack::PackGame game;
  std::unique_ptr<pack::TableScript> script;
  std::map<std::string, int> seen;
  std::map<std::string, std::uint64_t> last;
  std::set<std::string> perks;
  std::map<std::string, std::int64_t> gained;
};

void recruits() {
  Voltage t;
  CHECK(t.tell("rail:ramp_crowd_surf") == 200'000);
  CHECK(!t.saw("mode_start:band_bass"));
  t.tell("rail:ramp_crowd_surf");
  CHECK(t.saw("mode_start:band_bass"));
  CHECK(t.paid("mode_start:band_bass") == 1'000'000);
  CHECK(t.saw("tower_rise"));
  t.tell("rail:ramp_guitar_fretboard");
  CHECK(!t.saw("mode_start:band_guitar"));
  t.tell("rail:ramp_guitar_fretboard");
  CHECK(t.saw("mode_start:band_guitar"));
  t.tell("enter:hole_kaiju_mouth");
  CHECK(!t.saw("mode_start:band_vocals"));
  t.tell("enter:hole_kaiju_mouth");
  CHECK(t.saw("mode_start:band_vocals"));
  // The third's line is heard before the band starts over it.
  CHECK(!t.saw("multiball_start:full_band"));
  t.wait(1.8);
  CHECK(!t.saw("multiball_start:full_band"));
  t.wait(0.3);
  CHECK(t.saw("multiball_start:full_band"));
  CHECK(t.game.multiball());

  // Four hits on any of A, M, P; the letters and the bank.
  Voltage a;
  a.tell("hit:target_amp_p", 3);
  CHECK(!a.saw("mode_start:band_bass"));
  a.tell("hit:target_amp_p");
  CHECK(a.saw("mode_start:band_bass") && !a.saw("bank:amp"));
  a.tell("hit:target_amp_a");
  a.tell("hit:target_amp_m");
  CHECK(a.paid("bank:amp") == 600'000);
  Voltage spelled;
  spelled.spell();
  CHECK(spelled.saw("mode_start:band_bass") && spelled.saw("tower_rise"));

  // The R-O-K bank brings the guitar.
  Voltage r;
  for (const char* id : {"drop_rok_r", "drop_rok_o", "drop_rok_k"}) {
    r.game.setDown(id, true);
    r.tell(std::string("hit:") + id);
  }
  CHECK(r.paid("bank:rok") == 500'000);
  CHECK(r.saw("mode_start:band_guitar") && r.saw("mode:backstage_lit"));

  // Later sets ask for more.
  Voltage later;
  later.band();
  later.seen.clear();
  later.tell("rail:ramp_crowd_surf", 2);
  later.tell("rail:ramp_guitar_fretboard", 2);
  later.tell("enter:hole_kaiju_mouth", 2);
  CHECK(!later.saw("mode_start:band_bass") && !later.saw("mode_start:band_guitar") &&
        !later.saw("mode_start:band_vocals"));
  later.tell("rail:ramp_crowd_surf");
  later.tell("rail:ramp_guitar_fretboard");
  later.tell("enter:hole_kaiju_mouth");
  CHECK(later.saw("mode_start:band_bass") && later.saw("mode_start:band_guitar") &&
        later.saw("mode_start:band_vocals"));
  Voltage five;
  five.band();
  five.seen.clear();
  five.tell("hit:target_amp_p", 4);
  CHECK(!five.saw("mode_start:band_bass"));
  five.tell("hit:target_amp_p");
  CHECK(five.saw("mode_start:band_bass"));
}

void relay() {
  Voltage t;
  t.fullBand();
  t.drumSolo();
  CHECK(t.paid("jackpot:solo_drums") == 5'000'000);
  t.tell("rail:ramp_crowd_surf");
  CHECK(t.paid("jackpot:solo_bass") == 6'500'000);
  t.tell("rail:ramp_guitar_fretboard");
  CHECK(t.paid("jackpot:solo_guitar") == 8'000'000);
  t.tell("enter:hole_kaiju_mouth");
  CHECK(t.paid("jackpot:solo_vocals") == 10'000'000);
  CHECK(!t.saw("jackpot:band_super"));
  t.tell("rail:ramp_guitar_fretboard");
  CHECK(t.paid("jackpot:band_super") == 20'000'000);
  // And round again, the super worth more.
  t.drumSolo();
  CHECK(t.times("jackpot:solo_drums") == 2);
  t.tell("rail:ramp_crowd_surf");
  t.tell("rail:ramp_guitar_fretboard");
  t.tell("enter:hole_kaiju_mouth");
  t.tell("hit:bumper_drum_snare");
  CHECK(t.paid("jackpot:band_super") == 25'000'000);
  t.oneBall();
  CHECK(t.saw("mode_complete:full_band"));

  // No solo, no milestone.
  Voltage none;
  none.fullBand();
  none.oneBall();
  CHECK(!none.saw("mode_complete:full_band"));
}

void multipliers() {
  Voltage t;
  // The spotlight starts on the drums: three times.
  CHECK(t.tell("hit:bumper_drum_snare") == 150'000);
  CHECK(t.tell("hit:sling_amp_right") == 18'000);
  t.tell("hit:bumper_drum_snare", 2);
  CHECK(!t.saw("mode:groove_up"));
  t.tell("hit:bumper_drum_snare");
  CHECK(t.saw("mode:groove_up"));
  CHECK(t.tell("hit:sling_amp_right") == 36'000);
  t.tell("hit:bumper_drum_snare", 12);
  CHECK(t.times("mode:groove_up") == 4);
  CHECK(t.tell("hit:sling_amp_right") == 144'000);
  // Eight times three is held to sixteen.
  CHECK(t.tell("hit:bumper_drum_snare") == 800'000);
  // A bank is neither: the pair is paid flat, then the spotlight moves on.
  t.tell("hit:target_speaker_hi");
  t.tell("hit:target_speaker_sub");
  CHECK(t.paid("bank:speakers") == 700'000);
  CHECK(t.saw("mode:spotlight_shift"));
  CHECK(t.tell("rail:ramp_crowd_surf") == 200'000 * 16);
  CHECK(t.tell("hit:bumper_drum_snare") == 400'000);
  // All of it goes with the ball.
  t.drain();
  CHECK(t.tell("hit:sling_amp_right") == 18'000);
  CHECK(t.tell("hit:bumper_drum_snare") == 150'000);
}

void combos() {
  Voltage t;
  t.tell("rail:ramp_crowd_surf");
  const std::array<std::uint64_t, 4> steps{400'000, 900'000, 1'800'000, 3'000'000};
  for (std::size_t i = 0; i < steps.size(); ++i) {
    t.tell(i % 2 == 0 ? "rail:ramp_guitar_fretboard" : "rail:ramp_crowd_surf");
    CHECK(t.paid(i == 3 ? "combo:grand" : "combo:step") == steps[i]);
  }
  CHECK(t.times("combo:step") == 3 && t.times("combo:grand") == 1);
  // Too slow is no combo.
  t.seen.clear();
  t.tell("rail:ramp_crowd_surf");
  t.wait(3.7);
  t.tell("rail:ramp_guitar_fretboard");
  CHECK(!t.saw("combo:step"));
  // The way out of the mouth is no shot, nor the spinner just after.
  Voltage s;
  s.tell("enter:hole_kaiju_mouth");
  s.tell("enter:hole_stage_vuk");
  s.tell("enter:spinner_vinyl_record");
  CHECK(!s.saw("combo:step"));
  s.wait(3.0);
  s.tell("rail:ramp_crowd_surf");
  s.tell("enter:spinner_vinyl_record");
  CHECK(s.saw("combo:step"));
}

void pyroRig() {
  Voltage t;
  t.spell();
  // Untimed, and each shot charges it.
  t.wait(60.0);
  CHECK(t.game.isRaised("rising_pyro_riser"));
  t.tell("rail:ramp_crowd_surf", 4);
  CHECK(!t.saw("tower_ending"));
  t.tell("enter:hole_soundboard_scoop");
  CHECK(t.saw("tower_ending"));
  t.tell("hit:rising_pyro_riser");
  CHECK(t.paid("bonus:tower_super") == 3'000'000);
  CHECK(!t.game.isRaised("rising_pyro_riser"));
  CHECK(t.game.ballSaveLit());
  // Never more than fifteen million; a ball more in a multiball.
  Voltage m;
  m.fullBand();
  const std::size_t balls = m.game.ballCount() + static_cast<std::size_t>(m.game.ballsQueued());
  m.tell("rail:ramp_crowd_surf", 60);
  m.tell("hit:rising_pyro_riser");
  CHECK(m.paid("bonus:tower_super") == 15'000'000);
  CHECK(m.game.ballCount() + static_cast<std::size_t>(m.game.ballsQueued()) == balls + 1);
  CHECK(m.saw("add_ball"));
  // A drain gives the charge up.
  Voltage d;
  d.spell();
  d.drain();
  d.tell("hit:rising_pyro_riser");
  CHECK(!d.saw("bonus:tower_super"));
}

void hypeDuel() {
  Voltage t;
  t.duel();
  CHECK(t.saw("multiball_start:hype_duel"));
  t.tell("rail:ramp_crowd_surf", 6);
  CHECK(t.paid("mode_complete:hype_duel") == 5'000'000);
  // Held at nothing until one ball: it cannot chain.
  t.tell("hit:captive_guitar_pick", 9);
  CHECK(t.times("multiball_start:hype_duel") == 1);

  // Half way when the clock runs out is a win of its own.
  Voltage h;
  h.duel();
  for (int i = 0; i < 24; ++i) {
    h.wait(1.0);
    h.tell("enter:hole_kaiju_mouth");
    h.tell("hit:sling_amp_right", i < 20 ? 0 : 1);
    if (h.saw("mode_complete:hype_duel") || h.saw("mode:hype_duel_fade")) {
      break;
    }
    // Six a second goes, fourteen a mouth: hold it level.
    if (i % 2 == 1) {
      h.wait(0.0);
    }
  }
  CHECK(h.saw("mode_complete:hype_duel"));

  Voltage lost;
  lost.duel();
  lost.wait(9.0);
  CHECK(lost.saw("mode:hype_duel_fade"));

  // The third bandmate in a duel waits for its end.
  Voltage q;
  q.bass();
  q.guitar();
  q.duel();
  q.vocals();
  CHECK(q.saw("mode_start:band_vocals"));
  q.wait(3.0);
  CHECK(!q.saw("multiball_start:full_band"));
  q.wait(14.0);
  CHECK(q.saw("mode:hype_duel_fade") || q.saw("mode_complete:hype_duel"));
  CHECK(q.saw("multiball_start:full_band"));

  // A tilt gives the queued band up.
  Voltage gone;
  gone.bass();
  gone.guitar();
  gone.duel();
  gone.vocals();
  gone.tell("tilt");
  gone.oneBall();
  gone.tell("drain");
  gone.tell("ball");
  gone.wait(3.0);
  CHECK(!gone.saw("multiball_start:full_band"));
  gone.seen.clear();
  gone.tell("rail:ramp_crowd_surf");
  CHECK(!gone.saw("mode_start:band_bass"));
}

void finale() {
  Voltage t;
  t.pyro();
  t.winDuel();
  CHECK(t.saw("extra_ball:lit"));
  t.tell("enter:hole_soundboard_scoop");
  CHECK(t.saw("extra_ball") && t.game.extraBalls() == 1);
  t.band();
  CHECK(t.saw("mode_complete:finale_lit"));
  t.tell("enter:hole_soundboard_scoop");
  CHECK(t.saw("mode_start:encore_finale"));
  // Round the five spots, each hit worth more.
  const std::array<const char*, 5> spots{"rail:ramp_guitar_fretboard", "rail:ramp_crowd_surf",
                                         "enter:hole_kaiju_mouth", "hit:bumper_drum_snare",
                                         "hit:captive_guitar_pick"};
  const std::array<std::uint64_t, 3> worth{6'000'000, 10'000'000, 16'000'000};
  for (std::size_t i = 0; i < worth.size(); ++i) {
    CHECK(t.tell(spots[i]) >= worth[i]);
    CHECK(t.paid("jackpot:encore_spotlight") == worth[i]);
  }
  CHECK(t.tell("hit:sling_amp_right") == 150'000);
  t.tell(spots[3]);
  CHECK(t.paid("jackpot:super") == 25'000'000);
  t.wait(46.0);
  CHECK(t.saw("mode_complete:encore_finale"));
  t.oneBall();
  // Another set of milestones: the extra ball was the only one.
  t.pyro();
  t.winDuel();
  CHECK(t.paid("bonus:encore_reserve") == 3'500'000);
  CHECK(t.saw("extra_ball:reserve_points"));
}

void backstage() {
  Voltage t;
  for (int i = 0; i < 5; ++i) {
    for (const char* id : {"hit:target_solo_1", "hit:target_solo_2", "hit:target_solo_3"}) {
      t.tell(id);
    }
    t.wait(1.0 + i);
    t.tell("enter:hole_soundboard_scoop");
    t.oneBall();
  }
  CHECK(t.times("mode_start:backstage_rider") == 5);
  CHECK(t.perks.size() == 5);
  CHECK(t.paid("bank:solo") == 650'000 || t.paid("bank:solo") == 1'300'000);
}

void endOfBall() {
  Voltage t;
  t.tell("rail:ramp_guitar_fretboard");
  t.tell("hit:target_solo_1");
  t.tell("enter:roll_left_inlane");
  t.tell("hit:bumper_drum_snare");
  t.tell("drain");
  CHECK(t.paid("bonus") == 40'000 + 12'000 + 8'000 + 6'000);
  Voltage lost;
  lost.tell("rail:ramp_guitar_fretboard");
  lost.tell("tilt");
  lost.tell("drain");
  CHECK(!lost.saw("bonus"));
}

// What the crowd is pumped by.
void hypeGains() {
  const auto gain = [](const char* event) {
    Voltage t;
    t.tell(event);
    return t.hype();
  };
  CHECK(gain("hit:target_speaker_hi") == 8);
  CHECK(gain("hit:captive_guitar_pick") == 9);
  CHECK(gain("rail:ramp_crowd_surf") == 6);
  CHECK(gain("enter:hole_soundboard_scoop") == 6);
  // A drain leaves fifteen at most.
  Voltage t;
  t.tell("hit:captive_guitar_pick", 5);
  t.drain();
  CHECK(t.hype() == 15);
}

// After a duel, won or lost, the meter stays at nothing for twenty seconds.
void duelCooldown() {
  Voltage t;
  t.duel();
  CHECK(t.game.ballSaveSecondsLeft() > 8.5 && t.game.ballSaveSecondsLeft() <= 9.0);
  t.wait(9.0);
  CHECK(t.saw("mode:hype_duel_fade"));
  t.oneBall();
  t.wait(5.0);
  t.tell("hit:captive_guitar_pick", 12);
  CHECK(t.hype() == 0 && t.times("multiball_start:hype_duel") == 1);
  t.wait(16.0);
  t.duel();
  CHECK(t.times("multiball_start:hype_duel") == 2);

  Voltage band;
  band.fullBand();
  CHECK(band.game.ballSaveSecondsLeft() > 11.5 && band.game.ballSaveSecondsLeft() <= 12.0);
}

// The first recruit raises the rig, then every second one since it last rose,
// and not for twelve seconds after it went off.
void pyroPacing() {
  Voltage t;
  t.bass();
  CHECK(t.times("tower_rise") == 1);
  t.tell("hit:rising_pyro_riser");
  t.wait(13.0);
  t.guitar();
  CHECK(t.times("tower_rise") == 1);
  t.vocals();
  CHECK(t.times("tower_rise") == 2);

  Voltage cool;
  cool.spell();
  cool.tell("hit:rising_pyro_riser");
  cool.wait(11.0);
  cool.spell();
  CHECK(cool.times("tower_rise") == 1);
  cool.wait(1.5);
  cool.spell();
  CHECK(cool.times("tower_rise") == 2);

  // One ball more a multiball; after that a save.
  Voltage m;
  m.fullBand();
  const auto balls = [&m] {
    return m.game.ballCount() + static_cast<std::size_t>(m.game.ballsQueued());
  };
  m.spell();
  m.tell("hit:rising_pyro_riser");
  m.game.saveBall(60.0);  // Keeps the multiball going through the cooldown.
  m.wait(13.0);
  const std::size_t had = balls();
  CHECK(m.game.multiball());
  m.spell();
  m.tell("hit:rising_pyro_riser");
  CHECK(m.times("bonus:tower_super") == 2 && m.times("add_ball") == 1);
  CHECK(balls() == had);
  CHECK(m.game.ballSaveSecondsLeft() > 9.5);
}

// The finale starts at once in a multiball, and tops it up to four balls.
void finaleInMultiball() {
  Voltage t;
  t.pyro();
  t.winDuel();
  t.band();
  t.wait(21.0);
  t.duel();
  CHECK(t.game.multiball());
  t.tell("enter:hole_soundboard_scoop");
  CHECK(t.saw("mode_start:encore_finale"));
  CHECK(t.game.ballCount() + static_cast<std::size_t>(t.game.ballsQueued()) == 4);
  CHECK(!t.saw("mode:hype_duel_fade"));
  CHECK(t.hype() == 0);
}

// A ramp rolled back down and the save post pay a little, and please the crowd.
void smallAwards() {
  Voltage t;
  t.tell("launch");
  std::int64_t hype = t.hype();
  CHECK(t.tell("back:ramp_crowd_surf") == 45'000);
  CHECK(t.saw("ramp_rollback"));
  CHECK(t.hype() == hype + 3);
  hype = t.hype();
  CHECK(t.tell("hit:post_encore_save") == 25'000);
  CHECK(t.hype() == hype + 2);
}

// The soundcheck by hand: flippers do not end it, a full plunge into a ramp is
// the overdrive, and the arch pays without closing it.
void plunge() {
  // The plunger held so long, the ball over this place, and a ramp so long after.
  const auto overdrive = [](double held, std::string_view over, double later) {
    Voltage t;
    t.pull(held);
    t.tell("launch");
    t.tell("flip:left");
    t.tell(over);
    t.wait(later);
    t.tell("rail:ramp_guitar_fretboard");
    return t.saw("skill_shot:super");
  };
  CHECK(overdrive(0.9, "enter:roll_amp_skill_3", 4.5));
  CHECK(overdrive(1.4, "enter:roll_amp_skill_1", 4.5));  // More than full is full.
  CHECK(overdrive(0.9, "enter:hole_stage_vuk", 4.5));
  CHECK(!overdrive(0.8, "enter:roll_amp_skill_3", 1.0));  // Not held long enough.
  CHECK(!overdrive(0.9, "enter:roll_amp_skill_3", 5.5));  // Too late.
  CHECK(!overdrive(0.9, "enter:rollover_left_out", 1.0));  // Over none of its places.

  Voltage chord;
  chord.pull(0.95);
  chord.tell("launch");
  for (const char* id :
       {"enter:roll_amp_skill_1", "enter:roll_amp_skill_2", "enter:roll_amp_skill_3"}) {
    chord.tell(id);
  }
  CHECK(chord.times("skill_shot:arch_chord") == 1);
  CHECK(chord.hype() == 15);
  CHECK(chord.gained["skill_shot:arch_chord"] == 15);  // What it says: the shot's own part.
  chord.tell("rail:ramp_crowd_surf");
  CHECK(chord.saw("skill_shot:super"));
}

// The script running as the table's own, the ball put where it has to go.
struct Played {
  Played() : game(table(true)) { step(); }
  void step() {
    game.step({});
    for (const pack::Moment& m : game.moments()) {
      ++seen[m.name];
    }
  }
  [[nodiscard]] bool saw(const std::string& name) const { return seen.contains(name); }
  void shoot(pinball::Vec2 from, pinball::Vec2 velocity) {
    game.placeBall(0, from, velocity);
    for (int i = 0; i < 60; ++i) {
      step();
    }
  }
  void wait(double seconds) {
    for (int i = 0; i < static_cast<int>(seconds / pack::PackGame::kStepSeconds); ++i) {
      game.placeBall(0, {450, 600}, {});
      step();
    }
  }
  void launch() {
    for (int i = 0; i < 90; ++i) {
      game.step({.plunger = true});
    }
    step();
  }
  void lose() {
    wait(25.0);  // Past any ball save.
    seen.erase("drain");
    for (int i = 0; i < 600 && !saw("drain"); ++i) {
      game.placeBall(0, {320, 945}, {0, 100});
      step();
    }
    CHECK(saw("drain"));
  }
  // Two bandmates, and the last ball lost: the crowd calls them back.
  void toEncore() {
    lose();
    wait(6.0);
    lose();
    wait(6.0);
    for (const float y : {250.0F, 350.0F, 450.0F}) {
      shoot({120, y}, {-600, 0});
    }
    CHECK(saw("mode_start:band_bass"));
    shoot({300, 215}, {0, -200});
    shoot({300, 215}, {0, -200});
    CHECK(saw("mode_start:band_vocals"));
    lose();
    for (int i = 0; i < 2400 && !saw("mode_start:encore_ball"); ++i) {
      step();
    }
  }
  pack::PackGame game;
  std::map<std::string, int> seen;
};

void encore() {
  Played t;
  t.toEncore();
  CHECK(t.saw("multiball_start:encore_chant"));
  CHECK(t.saw("mode_start:encore_ball"));
  CHECK(!t.game.gameOver());
  CHECK(t.game.ballSaveLit());
  t.shoot({300, 215}, {0, -200});
  CHECK(t.saw("bonus:standing_ovation"));
  t.lose();
  t.wait(8.0);
  CHECK(t.game.gameOver());

  Played tilt;
  tilt.toEncore();
  for (int i = 0; i < 3; ++i) {
    tilt.game.step({.nudgeUp = true});
    tilt.step();
  }
  CHECK(tilt.game.gameOver());
}

// Left while the crowd chants, with no ball in play: the encore still comes.
void savedInTheChant() {
  Played t;
  t.lose();
  t.wait(6.0);
  t.lose();
  t.wait(6.0);
  for (const float y : {250.0F, 350.0F, 450.0F}) {
    t.shoot({120, y}, {-600, 0});
  }
  t.shoot({300, 215}, {0, -200});
  t.shoot({300, 215}, {0, -200});
  t.lose();
  CHECK(t.game.ballCount() == 0 && !t.game.gameOver());
  const auto file = t.game.save();
  Played again;
  CHECK(again.game.load(file));
  for (int i = 0; i < 2400 && !again.saw("mode_start:encore_ball"); ++i) {
    again.step();
  }
  CHECK(again.saw("mode_start:encore_ball"));
}

// Spins of the record after the plunge: a few are gold, six are overdrive.
void soundcheck() {
  Played gold;
  gold.launch();
  for (int i = 0; i < 40 && gold.game.spinnerAngle(11) < 3.2F * 6.2831853F; ++i) {
    gold.shoot({500, 525}, {0, -500});
  }
  gold.wait(7.0);
  CHECK(gold.saw("skill_shot:soundcheck"));
  CHECK(!gold.saw("mode_start:band_bass"));
  // A and M are lit: the P alone brings the bass.
  gold.shoot({120, 450}, {-600, 0});
  CHECK(gold.saw("mode_start:band_bass"));

  Played big;
  big.launch();
  for (int i = 0; i < 80 && !big.saw("skill_shot:super"); ++i) {
    big.shoot({500, 525}, {0, -2000});
  }
  CHECK(big.saw("skill_shot:super"));
  CHECK(big.saw("mode:amp_strobe"));
  // The overdrive's line is heard before the bassist's.
  CHECK(!big.saw("mode_start:band_bass"));
  big.wait(2.1);
  CHECK(big.saw("mode_start:band_bass"));
}

// With the ball on the plunger the flippers choose the arch lane, and the
// launch keeps it.
void archChoice() {
  const std::array<const char*, 3> lamps{"lamp_roll_amp_skill_1", "lamp_roll_amp_skill_2",
                                         "lamp_roll_amp_skill_3"};
  for (int presses = 1; presses <= 3; ++presses) {
    Voltage t;
    t.game.newGame();
    const auto frame = [&t] {
      t.game.step({});
      t.script->step(t.game);
      t.note();
    };
    frame();
    CHECK(t.game.ballAwaitingLaunch());
    t.script->event(t.game, "ball");
    // From whichever lane the cycle shows, this many to the right.
    const int from = static_cast<int>(t.game.seconds() * 1.15) % 3;
    for (int i = 0; i < presses; ++i) {
      t.script->event(t.game, "flip:right");
    }
    t.script->event(t.game, "launch");
    for (int i = 0; i < 240; ++i) {
      frame();
    }
    const int chosen = (from + presses) % 3;
    for (int i = 0; i < 3; ++i) {
      if (i != chosen) {
        t.tell(std::string("enter:") + (lamps[static_cast<std::size_t>(i)] + 5));
      }
    }
    CHECK(!t.saw("skill_shot:arch_chord"));
    t.tell(std::string("enter:") + (lamps[static_cast<std::size_t>(chosen)] + 5));
    CHECK(t.saw("skill_shot:arch_chord"));
  }
}

// The design's saved fields come back; a multiball in play goes on as one.
void saved() {
  Voltage t;
  t.fullBand();
  t.tell("hit:bumper_drum_snare", 6);
  pack::Archive out;
  t.script->archive(out);
  const auto bytes = out.bytes();
  auto again = pack::makeScript("voltage_fang_festival");
  pack::Archive in(bytes);
  again->archive(in);
  CHECK(in.finished());
  pack::Archive twice;
  again->archive(twice);
  CHECK(twice.bytes() == bytes);
  t.script = std::move(again);
  t.seen.clear();
  t.frame();
  t.drumSolo();
  CHECK(t.saw("jackpot:solo_drums"));

  pack::PackGame game(table(true));
  const auto play = [](pack::PackGame& g, int from, int to) {
    for (int i = from; i < to; ++i) {
      pinball::InputState in2;
      in2.plunger = i % 600 < 90;
      in2.leftFlipper = i % 170 < 20;
      g.step(in2);
    }
  };
  play(game, 0, 6000);
  const auto file = game.save();
  CHECK(!file.empty());
  pack::PackGame loaded(table(true));
  CHECK(loaded.load(file));
  CHECK(loaded.score() == game.score());
  play(game, 6000, 7200);
  play(loaded, 6000, 7200);
  CHECK(loaded.score() == game.score());
  CHECK(loaded.ball() == game.ball());
}

// The table as built loads with every file it names, and a whole game can be
// played on it.
void builtTable() {
  const std::string folder = std::string(PINBALL_TABLES_DIR) + "/neon_monster_jam/";
  std::ifstream file(folder + "table.json");
  const std::string json{std::istreambuf_iterator<char>(file), {}};
  std::string error;
  auto spec = pack::loadTable(json, error);
  CHECK(spec.has_value());
  CHECK(error.empty());
  if (!spec) {
    return;
  }
  CHECK(spec->script == "voltage_fang_festival");
  CHECK(spec->ballSaveSeconds == 11.0F);
  for (const std::string& name : pack::tableFiles(*spec)) {
    CHECK(std::ifstream(folder + name).good());
  }
  pack::PackGame game(std::move(*spec));
  for (int i = 0; i < 600'000 && !game.gameOver(); ++i) {
    pinball::InputState in;
    in.plunger = i % 600 < 90;
    in.leftFlipper = i % 170 < 20;
    in.rightFlipper = i % 190 < 20;
    game.step(in);
  }
  CHECK(game.gameOver());
  CHECK(game.score() > 0);
}

// The table as built words every state, from its design's templates.
void statusWording() {
  const std::string folder = std::string(PINBALL_TABLES_DIR) + "/neon_monster_jam/";
  std::ifstream file(folder + "table.json");
  const std::string json{std::istreambuf_iterator<char>(file), {}};
  std::string error;
  auto spec = pack::loadTable(json, error);
  CHECK(spec.has_value());
  if (!spec) {
    return;
  }
  CHECK(spec->presentation.status.size() == 8);
  for (const char* state :
       {"wizardActive", "encoreActive", "multiballActive", "hypeDuelActive", "ampStrobeActive",
        "bandProgressActive", "risingPyroActive", "idleTableTelemetry"}) {
    CHECK(std::ranges::any_of(spec->presentation.status, [state](const auto& lines) {
      return lines.state == state && !lines.top.empty() && !lines.bottom.empty() &&
             !lines.strip.empty();
    }));
  }
  pack::PackGame game(std::move(*spec));
  pack::PackShows shows;
  game.step({});
  pack::PackShows::StatusWords said;
  CHECK(shows.status(game, said));
  CHECK(said.top == "BAND 1/4 1X");
  CHECK(said.bottom == "BUILD BAND!");
  CHECK(said.strip == "B1 1X");

  // The riser's "rising" show: the hatch opens, then the body comes up.
  const int hatch = game.spec().findSprite("rising_pyro_riser_hatch");
  const int tower = game.spec().findSprite("rising_pyro_riser_tower");
  CHECK(hatch >= 0 && tower >= 0);
  const auto frame = [&shows](int sprite) {
    return shows.spriteFrame(static_cast<std::size_t>(sprite));
  };
  game.step({});
  game.raiseMoment("tower_rise");
  shows.observe(game);
  CHECK(frame(hatch) == 1 && frame(tower) == 2);  // Open; the body still hidden.
  const auto run = [&](int steps) {
    for (int i = 0; i < steps; ++i) {
      game.step({});
      shows.observe(game);
    }
  };
  run(20);
  CHECK(frame(tower) == 3);  // "pyro_emerging", from 0.14 s.
  run(30);
  CHECK(frame(hatch) == 1 && frame(tower) == 4);  // "pyro_up_idle", from 0.36 s.

  // While the board tells the ball's end there is no status under it.
  run(600);
  CHECK(shows.status(game, said));
  game.step({});
  game.raiseMoment("drain");
  shows.observe(game);
  CHECK(shows.board().item != nullptr && !shows.status(game, said));
  run(600);
  CHECK(shows.status(game, said));
}

// The design's priority, the first that holds, and the values its words ask.
void statusStates() {
  const auto state = [](const Voltage& t, pack::LiveValues& values) {
    values = {};
    return t.script->status(t.game, values);
  };
  pack::LiveValues v;
  Voltage t;
  CHECK(state(t, v) == "idleTableTelemetry");
  t.tell("rail:ramp_crowd_surf");
  CHECK(state(t, v) == "bandProgressActive");
  CHECK(v.find("mode_goal")->text == "A-M-P -> BASS");
  t.tell("rail:ramp_crowd_surf");
  CHECK(state(t, v) == "bandProgressActive");
  CHECK(v.find("band")->number == 2);
  CHECK(v.find("mode_goal")->text == "GUITAR RAMP");
  t.guitar();
  t.vocals();
  t.wait(2.1);
  CHECK(state(t, v) == "multiballActive");
  CHECK(v.find("station")->text == "DRUMS");
  t.drumSolo();
  CHECK(state(t, v) == "multiballActive");
  CHECK(v.find("station")->text == "BASS RAMP");
  CHECK(v.find("station_short")->text == "BASS");
  CHECK(v.find("mode_goal") == nullptr);
  t.tell("rail:ramp_crowd_surf");
  t.tell("rail:ramp_guitar_fretboard");
  CHECK(state(t, v) == "multiballActive");
  CHECK(v.find("station")->text == "KAIJU");
  // With the super lit, the spotlight's station.
  t.tell("enter:hole_kaiju_mouth");
  CHECK(state(t, v) == "multiballActive");
  CHECK(v.find("station")->text == "DRUMS");

  Voltage duel;
  duel.duel();
  CHECK(state(duel, v) == "hypeDuelActive");
  CHECK(v.find("seconds")->number > 0 && v.find("seconds")->number <= 24);
  CHECK(v.find("hype")->number > 0);

  Voltage pyro;
  pyro.spell();
  CHECK(state(pyro, v) == "bandProgressActive");
  Voltage wizard;
  wizard.pyro();
  wizard.winDuel();
  wizard.band();
  CHECK(state(wizard, v) == "risingPyroActive" || state(wizard, v) == "idleTableTelemetry");
  wizard.tell("enter:hole_soundboard_scoop");
  wizard.tell("enter:hole_soundboard_scoop");
  CHECK(state(wizard, v) == "wizardActive");
  CHECK(v.find("station")->text == "GUITAR RAMP");
  CHECK(v.find("seconds")->number == 45);
}

}  // namespace

void testVoltage() {
  builtTable();
  statusWording();
  statusStates();
  recruits();
  relay();
  multipliers();
  combos();
  pyroRig();
  hypeDuel();
  finale();
  backstage();
  endOfBall();
  encore();
  savedInTheChant();
  soundcheck();
  hypeGains();
  duelCooldown();
  pyroPacing();
  finaleInMultiball();
  smallAwards();
  plunge();
  archChoice();
  saved();
}
