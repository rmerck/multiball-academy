// The ball's way about a table as its data tells it (docs/TABLES.md, "The
// ball's path"): the hand-overs, and how each ball is to be drawn. Where a
// ball comes out of anything, and how fast, is PackGame.cpp's and is not
// touched here: a hand-over may only make it later.
#include <box2d/box2d.h>

#include <algorithm>
#include <cmath>

#include "core/pack/DrawOrder.hpp"
#include "core/pack/PackGame.hpp"

namespace pinball::pack {

namespace {

constexpr std::uint32_t stepsOf(double seconds) noexcept {
  return static_cast<std::uint32_t>(seconds / PackGame::kStepSeconds + 0.5);
}
// Between two balls let out of one hole, by the design.
constexpr std::uint32_t kEjectStagger = stepsOf(0.40);
// A ball this far below the rod's rest is still in the shooter lane.
constexpr float kLaneClear = 60.0F;

float apart(Vec2 a, Vec2 b) noexcept {
  return std::sqrt((a.x - b.x) * (a.x - b.x) + (a.y - b.y) * (a.y - b.y));
}

// The curves of a hand-over at `t` of the way, laid over a ball.
void laid(const Handover& h, float t, Ball& out) noexcept {
  out.z = curveAt(h.z, t, out.z);
  out.zLayer = static_cast<int>(stepAt(h.zLayer, t, static_cast<float>(out.zLayer)));
  out.scale = curveAt(h.scale, t, 1.0F);
  out.alpha *= curveAt(h.alpha, t, 1.0F);
  if (!h.tint.empty()) {
    TintKey a = h.tint.front();
    TintKey b = a;
    for (const TintKey& k : h.tint) {
      b = k;
      if (k.t > t) {
        break;
      }
      a = k;
    }
    const float u = b.t > a.t ? std::clamp((t - a.t) / (b.t - a.t), 0.0F, 1.0F) : 0.0F;
    const auto mixed = [u](std::uint8_t from, std::uint8_t to) {
      return static_cast<std::uint8_t>(std::lerp(static_cast<float>(from), static_cast<float>(to), u) +
                                       0.5F);
    };
    out.tint = {mixed(a.colour.red, b.colour.red), mixed(a.colour.green, b.colour.green),
                mixed(a.colour.blue, b.colour.blue)};
    out.tintMix = std::lerp(a.mix, b.mix, u);
  }
  if (h.clipRadius > 0.0F && t <= h.clipUntil && out.zLayer < kLayerBall) {
    out.clipAt = h.clipCenter;
    out.clipRadius = h.clipRadius;
  }
}

// The way a hand-over takes from where the ball really is: its first waypoint
// only stands for that place.
std::vector<Vec2> fromHere(const Handover& h, Vec2 here, Vec2 otherwise) {
  std::vector<Vec2> way{here};
  if (h.way.size() > 1) {
    way.insert(way.end(), h.way.begin() + 1, h.way.end());
  } else {
    way.push_back(h.target.value_or(h.way.empty() ? otherwise : h.way.front()));
  }
  return way;
}

// Where a ball that came from `from` at `flight` is, `t` of a hand-over
// `seconds` long: into a hole, or down the drain.
Vec2 comingIn(const Handover& h, float t, float seconds, Vec2 from, Vec2 flight, Vec2 rest) {
  if (h.continues) {
    // Its own speed and direction, as far as the data lets it.
    const float speed = std::sqrt(flight.x * flight.x + flight.y * flight.y) * h.drift;
    float far = speed * seconds * t;
    if (h.maxDrop > 0.0F) {
      far = std::min(far, h.maxDrop);
    }
    const float per = speed > 0.0F ? far * h.drift / speed : 0.0F;
    const float fall = 0.5F * h.gravity * (seconds * t) * (seconds * t);
    return {from.x + flight.x * per, from.y + flight.y * per + fall};
  }
  if (h.blend || h.preserveSpeed) {
    // Leaves as it was going and comes to rest at the goal. Its start is held
    // to three times the way, so that it never shoots past.
    const Vec2 goal = h.target.value_or(h.way.empty() ? rest : h.way.back());
    Vec2 pull{flight.x * seconds, flight.y * seconds};
    const float size = std::sqrt(pull.x * pull.x + pull.y * pull.y);
    const float most = 3.0F * apart(from, goal);
    if (size > most) {
      pull = {pull.x * most / size, pull.y * most / size};
    }
    const float t2 = t * t;
    const float t3 = t2 * t;
    const float a = 2.0F * t3 - 3.0F * t2 + 1.0F;
    const float b = t3 - 2.0F * t2 + t;
    const float c = 3.0F * t2 - 2.0F * t3;
    return {a * from.x + b * pull.x + c * goal.x, a * from.y + b * pull.y + c * goal.y};
  }
  const std::vector<Vec2> way = fromHere(h, from, rest);
  return wayPoint(way, eased(h.ease, t) * wayLength(way));
}

// A way out of a hole that begins where the data says, not in the middle.
std::vector<Vec2> wayOut(const Handover& h, const Element& hole) {
  std::vector<Vec2> way = h.way;
  if (way.size() < 2) {
    if (!h.start) {
      return way;
    }
    way = {hole.center, hole.exit};
  }
  if (h.start) {
    way.front() = *h.start;
  }
  return way;
}

// Whether the way out is made after the ball is let go, over its own flight.
bool madeAfter(const Handover& h, const Element& hole) noexcept {
  return h.present && (h.continues || (!h.way.empty() && apart(h.way.back(), hole.exit) > 1.0F));
}

}  // namespace

// The steps a ball lost at `from` with `flight` takes to be out of sight.
std::uint32_t PackGame::drainSteps(Vec2 from, Vec2 flight) const noexcept {
  const Handover& h = spec_.drainOver;
  if (h.finishY <= 0.0F || !h.continues) {
    return std::max(1U, stepsOf(static_cast<double>(h.seconds)));
  }
  const float longest = h.maxSeconds > 0.0F ? h.maxSeconds : h.seconds;
  const std::uint32_t most = std::max(1U, stepsOf(static_cast<double>(longest)));
  std::uint32_t n = 1;
  while (n < most && comingIn(h, 1.0F, static_cast<float>(n) * static_cast<float>(kStepSeconds),
                              from, flight, from)
                             .y < h.finishY) {
    ++n;
  }
  return n;
}

void PackGame::pathCue(std::string_view name, float gain, float x) {
  if (name.empty()) {
    return;
  }
  const std::size_t before = sounds_.size();
  cue(name, -1.0F, x);
  if (sounds_.size() > before) {
    cuesAt_.back().gain = gain;
  }
}

void PackGame::burst(const PathFx& fx, Vec2 at) {
  if (bursts_.size() < 64) {
    bursts_.push_back({&fx, fx.at.value_or(at), steps_});
  }
}

// The events after `from` of the way, up to and with `to`.
void PackGame::pathEvents(const std::vector<PathEvent>& events, float from, float to, Vec2 at) {
  for (const PathEvent& e : events) {
    if (e.t <= from || e.t > to) {
      continue;
    }
    pathCue(e.sound, e.gain, at.x);
    if (e.fx) {
      burst(*e.fx, at);
    }
    if (e.lamps && pulses_.size() < 64) {
      pulses_.push_back({&*e.lamps, steps_});
    }
  }
}

const Handover* PackGame::overOf(const Slot& ball) const noexcept {
  const auto element = [&]() -> const Element& {
    return spec_.elements[static_cast<std::size_t>(ball.element)];
  };
  switch (ball.over) {
    case Over::None:
      return nullptr;
    case Over::Deck:
    case Over::Into:
      return &element().endOver;
    case Over::Eject:
      return &element().handling.eject;
    case Over::Arrival:
      return &element().handling.arrivalEject;
    case Over::Drain:
      return &spec_.drainOver;
    case Over::Serve:
    case Over::Auto:
      return &spec_.serve.roll;
  }
  return nullptr;
}

// A ball that is rolling in, rolling out or being served is in nothing's way.
bool PackGame::blocked(const Slot& ball) noexcept {
  return ball.over == Over::Drain || ball.over == Over::Serve || ball.over == Over::Auto;
}

void PackGame::startOver(Slot& ball, Over over, int element, std::uint32_t total) {
  ball.over = over;
  ball.element = element;
  ball.age = 0;
  ball.delay = 0;
  ball.total = total;
  if (over == Over::Auto) {
    pathCue(spec_.serve.autoSound, 1.0F, spec_.ballStart.x);
  }
  if (const Handover* h = overOf(ball); h != nullptr && over != Over::Auto) {
    const b2Vec2 p = b2ToVec2(b2Body_GetPosition(ball.body));
    pathEvents(h->events, -1.0F, 0.0F, {p.x * unitsPerMetre_, p.y * unitsPerMetre_});
  }
}

// A ball off the far end of a rail to the table: the hand-over is laid over it
// as it flies.
void PackGame::overDeck(Slot& ball, std::size_t rail, float speed) {
  const Handover& h = spec_.elements[rail].endOver;
  if (!h.present) {
    return;
  }
  const float length = wayLength(h.way);
  const float seconds = secondsFor(h, speed, length);
  startOver(ball, Over::Deck, static_cast<int>(rail), std::max(1U, stepsOf(static_cast<double>(seconds))));
}

// A ball about to go into a hole off a rail: from where the path's last point
// but one is passed.
void PackGame::overInto(Slot& ball, std::size_t rail) {
  const Element& e = spec_.elements[rail];
  const float seconds = secondsFor(e.endOver, std::abs(ball.speed), wayLength(e.endOver.way));
  startOver(ball, Over::Into, static_cast<int>(rail), std::max(1U, stepsOf(static_cast<double>(seconds))));
  ball.pace = std::abs(ball.speed);
  // What this step ran past where the last stretch begins is not lost.
  const float last = wayLength(e.points) - apart(e.points[e.points.size() - 2], e.points.back());
  ball.lead = std::clamp(ball.along - last, 0.0F,
                         std::abs(ball.speed) * static_cast<float>(kStepSeconds));
}

PackGame::HoldPlan PackGame::holdPlan(const Slot& ball) const noexcept {
  const Element& e = spec_.elements[static_cast<std::size_t>(ball.hole)];
  const HoleHandling& h = e.handling;
  HoldPlan plan;
  plan.total = stepsOf(static_cast<double>(e.holdSeconds));
  if (!h.present) {
    return plan;
  }
  plan.arrival = ball.subway && h.arrival;
  const Handover& eject = plan.arrival ? h.arrivalEject : h.eject;
  // A lift that goes nowhere is made while the ball is still held; one with a
  // way out, or that keeps the ball's speed, lies over the ball once it is out.
  plan.after = madeAfter(eject, e);
  const Handover& in = captureOf(ball);
  if (!plan.arrival && in.present && !(h.dedupeWithRamp && ball.ramped)) {
    const float speed = std::sqrt(ball.flight.x * ball.flight.x + ball.flight.y * ball.flight.y);
    const std::vector<Vec2> way = fromHere(in, ball.from, e.center);
    plan.capture = std::min(
        plan.total,
        stepsOf(static_cast<double>(secondsFor(in, speed, wayLength(way)))));
  }
  if (eject.present && !plan.after) {
    plan.eject = std::min(plan.total - plan.capture, stepsOf(static_cast<double>(eject.seconds)));
  }
  return plan;
}

const Handover& PackGame::captureOf(const Slot& ball) const noexcept {
  const HoleHandling& h = spec_.elements[static_cast<std::size_t>(ball.hole)].handling;
  return ball.deck && h.deckCapture.present ? h.deckCapture : h.capture;
}

// Sounds and bursts of a hole's phases, the hold `done` steps along.
void PackGame::holdEvents(Slot& ball, std::uint32_t done) {
  const Element& e = spec_.elements[static_cast<std::size_t>(ball.hole)];
  const HoleHandling& h = e.handling;
  if (!h.present) {
    return;
  }
  const HoldPlan plan = holdPlan(ball);
  const auto phase = [&](const std::vector<PathEvent>& events, std::uint32_t begins,
                         std::uint32_t length) {
    if (length == 0 || done < begins || done > begins + length) {
      return false;
    }
    const float per = 1.0F / static_cast<float>(length);
    const std::uint32_t in = done - begins;
    pathEvents(events, in == 0 ? -1.0F : static_cast<float>(in - 1) * per,
               static_cast<float>(in) * per, e.center);
    return in == 0;
  };
  (void)phase(captureOf(ball).events, 0, plan.capture);
  const std::uint32_t under = plan.total - plan.capture - plan.eject;
  // The events' times are of the wait the data names, within what there is.
  const auto named = [under](float seconds) {
    return seconds > 0.0F ? std::min(under, stepsOf(static_cast<double>(seconds))) : under;
  };
  if (plan.arrival) {
    if (phase(h.arrivalEvents, 0, named(h.arrivalSeconds)) && h.destinationFx) {
      burst(*h.destinationFx, e.center);
    }
  } else {
    const std::uint32_t length =
        named(ball.deck && h.deckUnderSeconds > 0.0F ? h.deckUnderSeconds : h.underSeconds);
    if (phase(h.undergroundEvents, plan.capture, length)) {
      pathCue(h.travelSound, 1.0F, e.center.x);
    }
    if (h.underFx && done == plan.capture + static_cast<std::uint32_t>(
                                                h.underFxAt * static_cast<float>(length))) {
      burst(*h.underFx, e.center);
    }
    if (done == 0 && !h.arrival && h.destinationFx) {
      burst(*h.destinationFx, e.center);
    }
  }
  // A lift made while the ball is still held is where it is seen to come out.
  if (plan.eject > 0 && done == plan.total - plan.eject && !tilted_) {
    fire("out:" + e.id);
  }
  (void)phase((plan.arrival ? h.arrivalEject : h.eject).events, plan.total - plan.eject, plan.eject);
}

// A ball has been let out of a hole.
void PackGame::released(Slot& ball, std::size_t hole, bool arrival, bool seen) {
  const Element& e = spec_.elements[hole];
  parts_[hole].lastOut = steps_;
  // Unless its lift already said so.
  if (!seen && !tilted_) {
    fire("out:" + e.id);
  }
  const HoleHandling& h = e.handling;
  ball.over = Over::None;  // What led it in is over.
  // To another hole by the subway?
  ball.subway = h.present && std::ranges::any_of(spec_.elements, [&e](const Element& other) {
    return &other != &e && other.kind == Element::Kind::Hole && other.center.x == e.exit.x &&
           other.center.y == e.exit.y;
  });
  const Handover& eject = arrival ? h.arrivalEject : h.eject;
  if (!ball.subway && h.present && madeAfter(eject, e)) {
    const float speed = std::sqrt(e.exitVelocity.x * e.exitVelocity.x +
                                  e.exitVelocity.y * e.exitVelocity.y);
    startOver(ball, arrival ? Over::Arrival : Over::Eject, static_cast<int>(hole),
              std::max(1U, stepsOf(static_cast<double>(
                               secondsFor(eject, speed, wayLength(eject.way))))));
  }
}

bool PackGame::mustWait(std::size_t hole) const noexcept {
  const Element& e = spec_.elements[hole];
  if (!e.handling.present || (e.exitVelocity.x == 0.0F && e.exitVelocity.y == 0.0F)) {
    return false;
  }
  if (parts_[hole].lastOut > 0 && steps_ - parts_[hole].lastOut < kEjectStagger) {
    return true;
  }
  // Never into a ball that lies where this one would come out.
  const int level = e.toLevel.value_or(e.level);
  return std::ranges::any_of(slots_, [&](const Slot& ball) {
    if (!ball.active || blocked(ball) || ball.hole >= 0 || ball.rail >= 0 || ball.level != level) {
      return false;
    }
    const b2Vec2 p = b2ToVec2(b2Body_GetPosition(ball.body));
    return apart({p.x * unitsPerMetre_, p.y * unitsPerMetre_}, e.exit) < 2.0F * spec_.ballRadius;
  });
}

bool PackGame::laneClear() const noexcept {
  const float rest = spec_.ballStart.y + spec_.ballRadius;
  return std::ranges::none_of(slots_, [&](const Slot& ball) {
    if (!ball.active || ball.hole >= 0 || ball.rail >= 0 || ball.level != 0) {
      return false;
    }
    const b2Vec2 p = b2ToVec2(b2Body_GetPosition(ball.body));
    return std::abs(p.x * unitsPerMetre_ - spec_.ballStart.x) < 2.0F * spec_.ballRadius &&
           p.y * unitsPerMetre_ > rest - kLaneClear;
  });
}

// A ball for the plunger: rolled in from the trough, if the table says how.
void PackGame::wellPlay(ServeWell::Moment moment) noexcept {
  if (spec_.serve.well.sprite >= 0) {
    wellList_ = moment;
    wellSince_ = steps_;
  }
}

void PackGame::serveInto(std::size_t slot, bool drained, bool automatic) {
  placeBall(slot, spec_.ballStart, {}, 0);
  const BallServe& s = spec_.serve;
  if (!s.present || (automatic ? !s.autoLaunch : !s.roll.present)) {
    wellPlay(ServeWell::OnRod);  // No way in: it lies there already.
    return;
  }
  Slot& ball = slots_[slot];
  b2Body_Disable(ball.body);
  const std::uint32_t delay = drained ? stepsOf(static_cast<double>(s.delaySeconds)) : 0U;
  if (automatic) {
    ball.delay = 0;
    wellPlay(ServeWell::ServeStart);
    startOver(ball, Over::Auto, -1,
              std::max(1U, stepsOf(static_cast<double>(s.autoServeSeconds)) +
                               stepsOf(static_cast<double>(s.autoPullSeconds))));
    return;
  }
  ball.delay = delay;
  ball.over = Over::Serve;
  ball.element = -1;
  ball.age = 0;
  ball.total = delay + std::max(1U, stepsOf(static_cast<double>(s.roll.seconds)));
  if (delay == 0) {
    wellPlay(ServeWell::ServeStart);
    pathEvents(s.roll.events, -1.0F, 0.0F, spec_.ballStart);
  }
}

// The ball is in the lane: it is the world's again.
void PackGame::arrived(std::size_t slot) {
  Slot& ball = slots_[slot];
  const bool automatic = ball.over == Over::Auto;
  ball.over = Over::None;
  placeBall(slot, spec_.ballStart, {}, 0);
  if (!automatic) {
    wellPlay(ServeWell::OnRod);
  }
  if (automatic) {
    fireAuto(slot);
  } else if (pending_speed_ > 0.0F) {
    const float speed = pending_speed_;
    pending_speed_ = 0.0F;
    release(speed, pendingPull_, false);
  }
}

// Ages every hand-over by a step.
void PackGame::driveOvers() {
  driveStrike();
  std::erase_if(bursts_, [this](const Burst& b) {
    return static_cast<double>(steps_ - b.born) * kStepSeconds > static_cast<double>(b.fx->seconds);
  });
  std::erase_if(pulses_, [this](const Pulse& p) {
    return static_cast<double>(steps_ - p.born) * kStepSeconds >
           static_cast<double>(p.pulse->seconds);
  });
  for (std::size_t slot = 0; slot < slots_.size(); ++slot) {
    Slot& ball = slots_[slot];
    if (!ball.active) {
      continue;
    }
    rollingBack(ball);
    if (ball.over == Over::None) {
      continue;
    }
    ++ball.age;
    if (ball.over == Over::Serve && ball.delay > 0 && ball.age == ball.delay) {
      wellPlay(ServeWell::ServeStart);
    } else if (ball.over == Over::Auto &&
               ball.age == std::max(1U, stepsOf(static_cast<double>(spec_.serve.autoServeSeconds)))) {
      wellPlay(ServeWell::OnRod);
    }
    const b2Vec2 p = b2ToVec2(b2Body_GetPosition(ball.body));
    const Vec2 at{p.x * unitsPerMetre_, p.y * unitsPerMetre_};
    const Handover& h = *overOf(ball);
    const std::uint32_t begins = ball.over == Over::Serve ? ball.delay : 0U;
    const std::uint32_t length =
        ball.over == Over::Auto
            ? std::max(1U, stepsOf(static_cast<double>(spec_.serve.autoServeSeconds)))
            : std::max(1U, ball.total - begins);
    if (ball.age >= begins && ball.age - begins <= length) {
      const float per = 1.0F / static_cast<float>(length);
      const std::uint32_t in = ball.age - begins;
      pathEvents(h.events, in == 0 ? -1.0F : static_cast<float>(in - 1) * per,
                 static_cast<float>(in) * per, at);
    }
    if (ball.age < ball.total) {
      continue;
    }
    switch (ball.over) {
      case Over::Drain:
        ball.over = Over::None;
        drain(slot, ball.saved);
        break;
      case Over::Serve:
      case Over::Auto:
        arrived(slot);
        break;
      case Over::Deck:
        if (ball.age >= ball.total + stepsOf(static_cast<double>(h.settleSeconds))) {
          ball.over = Over::None;
        }
        break;
      case Over::Into:
        break;  // Kept while the hole holds it, to say what it came in by.
      default:
        ball.over = Over::None;
        break;
    }
  }
}

// A ball on its way out of a ramp's mouth keeps the ramp's place until clear.
void PackGame::rollingBack(Slot& ball) {
  if (ball.back < 0) {
    return;
  }
  const Element& e = spec_.elements[static_cast<std::size_t>(ball.back)];
  const b2Vec2 p = b2ToVec2(b2Body_GetPosition(ball.body));
  const Vec2 at{p.x * unitsPerMetre_, p.y * unitsPerMetre_};
  if (ball.rail >= 0 || ball.hole >= 0 || apart(at, e.points.front()) >= 2.0F * e.rollback.clear ||
      pastMouth(e, at) >= e.rollback.clear) {
    ball.back = -1;
    pathCue(e.rollback.landingSound, 1.0F, at.x);
  }
}

float PackGame::pastMouth(const Element& rail, Vec2 at) noexcept {
  const Vec2 a = rail.points[1];
  const Vec2 b = rail.points[0];
  const float length = apart(a, b);
  return length > 0.0F ? ((at.x - b.x) * (b.x - a.x) + (at.y - b.y) * (b.y - a.y)) / length : 0.0F;
}

// How the ball in a place is to be drawn.
void PackGame::view(const Slot& ball, Ball& out) const {
  out.shown = out.position;
  out.zLayer = ball.level > 0 ? kLayerRailBall : kLayerBall;
  if (ball.rail >= 0) {
    const Element& on = spec_.elements[static_cast<std::size_t>(ball.rail)];
    out.rail = ball.rail;
    out.joined = !ball.diverted && !on.join.empty() && ball.along >= on.joinAt;
    viewOnRail(ball, out);
  }
  if (ball.back >= 0) {
    const Element& e = spec_.elements[static_cast<std::size_t>(ball.back)];
    const Rollback& back = e.rollback;
    const float gone = pastMouth(e, out.position);
    if (gone < back.clear) {
      out.zLayer = e.ballZLayer >= 0 ? e.ballZLayer : kLayerRailBall;
      const float u = back.clear > back.dropStart
                          ? std::clamp((gone - back.dropStart) / (back.clear - back.dropStart), 0.0F,
                                       1.0F)
                          : 0.0F;
      out.z = std::lerp(back.startZ, back.endZ, u);
    } else {
      out.zLayer = back.deckZLayer;
    }
  }
  if (ball.hole >= 0) {
    viewInHole(ball, out);
  } else if (ball.subway) {
    out.alpha = 0.0F;  // Between the holes.
  }
  viewOver(ball, out);
  out.launcher = launcherPhase(ball);
  if (spec_.plunger.present) {
    viewOnPlunger(ball, out);
  }
  if (spec_.visuals.present) {
    out.scale *= sizeAt(spec_.visuals, out.z);
    if (const int behind = spec_.visuals.shadowZLayerOffset; behind != 0) {
      out.shadowLayer = std::min(out.shadowLayer, out.zLayer + behind);
    }
  }
}

LauncherPhase PackGame::launcherPhase(const Slot& ball) const noexcept {
  if (ball.over == Over::Serve) {
    return LauncherPhase::Serve;
  }
  if (ball.over == Over::Auto) {
    return ball.age < stepsOf(static_cast<double>(spec_.serve.autoServeSeconds))
               ? LauncherPhase::Serve
               : LauncherPhase::Pull;
  }
  if (!onPlunger(ball)) {
    return LauncherPhase::Flight;
  }
  return striking() && strike_.age >= strike_.tap ? LauncherPhase::Strike : LauncherPhase::Pull;
}

// The ball sits on the rod's tip and rides it down and back.
void PackGame::viewOnPlunger(const Slot& ball, Ball& out) const noexcept {
  const Vec2 rest = spec_.plunger.restCenter;
  if (onPlunger(ball)) {
    out.shown = {rest.x, rest.y + std::max(0.0F, plungerDraw())};
    return;
  }
  if (ball.active && ball.over == Over::Auto &&
      ball.age >= stepsOf(static_cast<double>(spec_.serve.autoServeSeconds))) {
    out.shown = {rest.x, rest.y + plungerDraw()};  // Drawn back with the rod.
  }
}

void PackGame::viewOnRail(const Slot& ball, Ball& out) const noexcept {
  const Element& e = spec_.elements[static_cast<std::size_t>(ball.rail)];
  const bool wire = !ball.diverted && !e.join.empty() && ball.along >= e.joinAt;
  if (const int own = wire ? e.joinBallZLayer : e.ballZLayer; own >= 0) {
    out.zLayer = own;
  }
  // Its shadow falls on the bed it rides.
  if (const int bed = wire ? e.joinZLayer : e.zLayer; bed >= 0) {
    out.shadowLayer = bed + 1;
  }
  if (ball.diverted) {
    return;
  }
  const std::size_t last = e.points.size() - 1;
  std::size_t i = 0;
  float part = ball.along;
  float length = 0.0F;
  while (true) {
    length = apart(e.points[i], e.points[i + 1]);
    if (part <= length || i + 1 == last) {
      break;
    }
    part -= length;
    ++i;
  }
  const float u = length > 0.0F ? std::clamp(part / length, 0.0F, 1.0F) : 0.0F;
  if (!e.pathZ.empty()) {
    // Short of the join, the point there is the ramp's own.
    float to = e.pathZ[i + 1];
    if (!wire && !e.join.empty() && e.joinZ &&
        std::abs(ball.along - part + length - e.joinAt) <= 0.5F) {
      to = *e.joinZ;
    }
    out.z = std::lerp(e.pathZ[i], to, u);
  }
  const float at = static_cast<float>(i) + u;
  for (const Covered& c : e.covered) {
    if (at >= static_cast<float>(c.from) && at <= static_cast<float>(c.to)) {
      out.tint = c.tint;
      out.tintMix = c.mix;
      out.light = c.brightness;
    }
  }
  // Where it runs on, the hand-over shows the way, over the same stretch of
  // the ride and so at the ball's own speed.
  const Handover& h = e.joinOver;
  if (h.present && !e.join.empty() && ball.along >= e.joinAt && ball.along < e.joinTo) {
    const float t = (ball.along - e.joinAt) / (e.joinTo - e.joinAt);
    if (!h.way.empty()) {
      out.shown = wayPoint(h.way, eased(h.ease, t) * wayLength(h.way));
    }
    out.zLayer = e.ballZLayer >= 0 ? e.ballZLayer : out.zLayer;
    laid(h, t, out);
  }
}

void PackGame::viewInHole(const Slot& ball, Ball& out) const {
  const Element& e = spec_.elements[static_cast<std::size_t>(ball.hole)];
  const HoleHandling& h = e.handling;
  if (!h.present) {
    return;
  }
  const HoldPlan plan = holdPlan(ball);
  const std::uint32_t done = plan.total - std::min(ball.held, plan.total);
  if (done < plan.capture) {
    const float t = static_cast<float>(done) / static_cast<float>(plan.capture);
    const Handover& in = captureOf(ball);
    out.shown = comingIn(in, t,
                         static_cast<float>(plan.capture) * static_cast<float>(kStepSeconds),
                         ball.from, ball.flight, e.center);
    laid(in, t, out);
  } else if (plan.eject > 0 && done >= plan.total - plan.eject) {
    const Handover& eject = plan.arrival ? h.arrivalEject : h.eject;
    const float t = static_cast<float>(done - (plan.total - plan.eject)) /
                    static_cast<float>(plan.eject);
    if (const std::vector<Vec2> way = wayOut(eject, e); !way.empty()) {
      out.shown = wayPoint(way, eased(eject.ease, t) * wayLength(way));
    }
    laid(eject, t, out);
  } else if (h.hidden) {
    out.alpha = 0.0F;
  }
}

void PackGame::viewOver(const Slot& ball, Ball& out) const {
  const Handover* const h = overOf(ball);
  if (h == nullptr) {
    return;
  }
  const auto share = [](std::uint32_t age, std::uint32_t total) {
    return total == 0 ? 1.0F
                      : std::min(1.0F, static_cast<float>(age) / static_cast<float>(total));
  };
  switch (ball.over) {
    case Over::None:
      return;
    case Over::Into: {
      if (ball.age >= ball.total) {
        if (ball.hole >= 0 && spec_.elements[static_cast<std::size_t>(ball.hole)].handling.present) {
          return;  // The hole's own say.
        }
      }
      const float t = share(ball.age, ball.total);
      if (!h->way.empty()) {
        const float length = wayLength(h->way);
        const float lead = std::min(ball.lead, length);
        const float rest = length - lead;
        float gone = eased(h->ease, t) * rest;
        if (h->blend) {
          // Goes in as fast as it came and comes to rest at the way's end. Its
          // start is held to three times the way, so that it never shoots past.
          const float pull = std::min(
              ball.pace * static_cast<float>(ball.total) * static_cast<float>(kStepSeconds),
              3.0F * rest);
          const float t2 = t * t;
          const float t3 = t2 * t;
          gone = (t3 - 2.0F * t2 + t) * pull + (3.0F * t2 - 2.0F * t3) * rest;
        }
        out.shown = wayPoint(h->way, lead + gone);
      }
      out.alpha = 1.0F;
      laid(*h, t, out);
      return;
    }
    case Over::Deck: {
      if (ball.age < ball.total) {
        laid(*h, share(ball.age, ball.total), out);
      } else if (h->settleSeconds > 0.0F) {
        const float u = share(ball.age - ball.total, stepsOf(static_cast<double>(h->settleSeconds)));
        out.bounce = 1.0F + (h->settleScale - 1.0F) * std::sin(3.14159265F * u);
      }
      return;
    }
    case Over::Eject:
    case Over::Arrival: {
      const float t = share(ball.age, ball.total);
      const Element& e = spec_.elements[static_cast<std::size_t>(ball.element)];
      // Its own flight, from where the data has the way out begin, or along
      // the way given: both give over to the flight by the end.
      if (h->continues && h->start) {
        out.shown.x += (h->start->x - e.center.x) * (1.0F - t);
        out.shown.y += (h->start->y - e.center.y) * (1.0F - t);
      } else if (!h->continues) {
        const std::vector<Vec2> way = wayOut(*h, e);
        const Vec2 on = wayPoint(way, eased(h->ease, t) * wayLength(way));
        out.shown = {std::lerp(on.x, out.shown.x, t), std::lerp(on.y, out.shown.y, t)};
      }
      laid(*h, t, out);
      return;
    }
    case Over::Drain: {
      const float t = share(ball.age, ball.total);
      out.shown = comingIn(*h, t, static_cast<float>(ball.total) * static_cast<float>(kStepSeconds),
                           ball.from, ball.flight, ball.from);
      // A way that ends at a place keeps its curves' own time.
      laid(*h,
           h->finishY > 0.0F && h->seconds > 0.0F
               ? std::min(1.0F, static_cast<float>(ball.age) * static_cast<float>(kStepSeconds) /
                                    h->seconds)
               : t,
           out);
      return;
    }
    case Over::Serve: {
      const float t = ball.age <= ball.delay ? 0.0F
                                             : share(ball.age - ball.delay, ball.total - ball.delay);
      if (!h->way.empty()) {
        out.shown = wayPoint(h->way, eased(h->ease, t) * wayLength(h->way));
      }
      laid(*h, t, out);
      // Still in the trough. A new game stands before its first step until
      // the player taps.
      if (ball.age < ball.delay || steps_ == 0) {
        out.alpha = 0.0F;
      }
      return;
    }
    case Over::Auto: {
      const std::uint32_t roll = stepsOf(static_cast<double>(spec_.serve.autoServeSeconds));
      const float t = share(ball.age, roll);
      if (ball.age < roll && !h->way.empty()) {
        out.shown = wayPoint(h->way, eased(h->ease, t) * wayLength(h->way));
      }
      laid(*h, t, out);
      return;
    }
  }
}

}  // namespace pinball::pack
