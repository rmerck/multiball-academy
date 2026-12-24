#include "core/pack/PackGame.hpp"

#include <box2d/box2d.h>

#include <algorithm>
#include <cmath>
#include <stdexcept>
#include <utility>

namespace pinball::pack {

namespace {

// The classic table's ball is 12 units at 100 units to the metre. A pack's
// ball is given the same size in metres, so every pack plays at the same
// scale whatever units it was drawn in.
constexpr float kBallMetres = 0.12F;
constexpr float kGravity = 9.5F;
constexpr float kMaxSpeed = 30.0F;
constexpr int kSlices = 4;
constexpr int kSubSteps = 2;
constexpr float kFlipperUp = 13.5F;
constexpr float kFlipperDown = 12.0F;
constexpr float kRadians = 3.14159265358979F / 180.0F;

constexpr std::uint32_t steps(double seconds) noexcept {
  return static_cast<std::uint32_t>(seconds / PackGame::kStepSeconds + 0.5);
}
constexpr std::uint32_t kCooldown = steps(0.08);
constexpr std::uint32_t kServeSpacing = steps(0.75);
constexpr std::uint32_t kMessageSteps = steps(2.5);
constexpr int kTiltWarnings = 2;

// Collision categories: the parts of each level, and the balls on it.
constexpr std::uint64_t kLevelBits[2] = {0x1U, 0x2U};
constexpr std::uint64_t kBallBits[2] = {0x4U, 0x8U};

// A ball meets the parts and the other balls of its own level only.
void setLevelFilter(b2ShapeId ball, int level) noexcept {
  b2Filter filter = b2Shape_GetFilter(ball);
  filter.categoryBits = kBallBits[level];
  filter.maskBits = kBallBits[level] | kLevelBits[level];
  b2Shape_SetFilter(ball, filter);
}

// A triangle wave from 0 to 1 and back once a period, eased at both ends.
float swingAt(double seconds, float period) noexcept {
  const double turns = seconds / static_cast<double>(period);
  const float t = static_cast<float>(turns - std::floor(turns));
  const float u = t < 0.5F ? t * 2.0F : 2.0F - t * 2.0F;
  return u * u * (3.0F - 2.0F * u);
}

Pose poseOf(const Motion& m, double seconds) noexcept {
  Pose pose;
  pose.pivot = m.pivot;
  switch (m.type) {
    case Motion::Type::None:
      break;
    case Motion::Type::Spin: {
      const double turned = seconds * static_cast<double>(m.speed) / 360.0;
      pose.angle = static_cast<float>(turned - std::floor(turned)) * 360.0F * kRadians;
      break;
    }
    case Motion::Type::Swing:
      pose.angle = (m.from + (m.to - m.from) * swingAt(seconds, m.period)) * kRadians;
      break;
    case Motion::Type::Slide:
      pose.offset = m.offset * swingAt(seconds, m.period);
      break;
  }
  return pose;
}

float lengthOf(b2Vec2 v) noexcept { return std::sqrt(v.x * v.x + v.y * v.y); }

}  // namespace

PackGame::PackGame(TableSpec spec) : spec_(std::move(spec)) {
  unitsPerMetre_ = spec_.ballRadius / kBallMetres;
  parts_.resize(spec_.elements.size());
  lamps_.assign(spec_.lamps.size(), 0);
  played_.assign(spec_.sprites.size(), 0);
  build();
  newGame();
}

PackGame::~PackGame() {
  if (b2World_IsValid(world_)) {
    b2DestroyWorld(world_);
  }
}

void PackGame::build() {
  b2WorldDef worldDef = b2DefaultWorldDef();
  worldDef.gravity = {0.0F, kGravity};
  worldDef.maximumLinearSpeed = kMaxSpeed;
  worldDef.enableContinuous = true;
  worldDef.restitutionThreshold = 1.5F;
  world_ = b2CreateWorld(&worldDef);
  if (!b2World_IsValid(world_)) {
    throw std::runtime_error("could not create the physics world");
  }

  const auto at = [this](Vec2 p) { return b2Vec2{metres(p.x), metres(p.y)}; };
  for (std::size_t i = 0; i < spec_.elements.size(); ++i) {
    const Element& e = spec_.elements[i];
    if (e.kind == Element::Kind::Sensor || e.kind == Element::Kind::Hole ||
        e.kind == Element::Kind::Drain) {
      continue;  // Found by position, not by collision.
    }
    b2BodyDef bodyDef = b2DefaultBodyDef();
    const bool moving = e.kind == Element::Kind::Flipper || e.motion.type != Motion::Type::None;
    bodyDef.type = moving ? b2_kinematicBody : b2_staticBody;
    bodyDef.enableSleep = false;
    // A flipper turns about its pivot; a moving part's shapes are given in
    // table units about the table's origin and the body carries the motion.
    if (e.kind == Element::Kind::Flipper) {
      bodyDef.position = b2ToPos(at(e.center));
      bodyDef.rotation = b2MakeRot(e.restDeg * kRadians);
      parts_[i].angle = e.restDeg * kRadians;
    }
    const b2BodyId body = b2CreateBody(world_, &bodyDef);
    parts_[i].body = body;

    b2ShapeDef shape = b2DefaultShapeDef();
    shape.material.friction = e.kind == Element::Kind::Flipper ? 0.6F : 0.1F;
    shape.material.restitution = e.kind == Element::Kind::Flipper ? 0.35F : e.restitution;
    shape.filter.categoryBits = kLevelBits[e.level];
    shape.filter.maskBits = kBallBits[0] | kBallBits[1];
    // The element's index rides in the shape's user data, one more than it.
    shape.userData = reinterpret_cast<void*>(static_cast<std::uintptr_t>(i + 1));  // NOLINT

    switch (e.kind) {
      case Element::Kind::Flipper: {
        const float base = metres(e.radius);
        const float tip = metres(e.tipRadius);
        const float length = metres(e.length);
        const b2Circle pivot{{0.0F, 0.0F}, base};
        const b2Circle end{{length, 0.0F}, tip};
        b2CreateCircleShape(body, &shape, &pivot);
        b2CreateCircleShape(body, &shape, &end);
        const b2Vec2 quad[4] = {{0.0F, -base}, {length, -tip}, {length, tip}, {0.0F, base}};
        const b2Hull hull = b2ComputeHull(quad, 4);
        if (hull.count == 4) {
          const b2Polygon bat = b2MakePolygon(&hull, 0.0F);
          b2CreatePolygonShape(body, &shape, &bat);
        }
        break;
      }
      case Element::Kind::Post:
      case Element::Kind::Bumper: {
        const b2Circle circle{at(e.center), metres(e.radius)};
        b2CreateCircleShape(body, &shape, &circle);
        break;
      }
      default: {
        const std::size_t count = e.points.size();
        const std::size_t segments = e.closed ? count : count - 1;
        for (std::size_t k = 0; k < segments; ++k) {
          const b2Capsule capsule{at(e.points[k]), at(e.points[(k + 1) % count]), metres(e.radius)};
          if (lengthOf(b2Sub(capsule.center2, capsule.center1)) > 0.0005F) {
            b2CreateCapsuleShape(body, &shape, &capsule);
          }
        }
        break;
      }
    }
  }

  for (std::size_t slot = 0; slot < slots_.size(); ++slot) {
    Slot& ball = slots_[slot];
    b2BodyDef bodyDef = b2DefaultBodyDef();
    bodyDef.type = b2_dynamicBody;
    bodyDef.position = b2ToPos(at(spec_.ballStart));
    bodyDef.isBullet = true;
    bodyDef.enableSleep = false;
    bodyDef.isEnabled = false;
    ball.body = b2CreateBody(world_, &bodyDef);
    b2ShapeDef shape = b2DefaultShapeDef();
    shape.density = 8.0F;
    shape.material.friction = 0.1F;
    shape.material.restitution = 0.3F;
    shape.enableContactEvents = true;
    shape.filter.categoryBits = kBallBits[0];
    shape.filter.maskBits = kBallBits[0] | kLevelBits[0];
    const b2Circle circle{{0.0F, 0.0F}, kBallMetres};
    ball.shape = b2CreateCircleShape(ball.body, &shape, &circle);
    ball.inside.assign(spec_.elements.size(), false);
  }
}

void PackGame::newGame() {
  for (Slot& ball : slots_) {
    if (ball.active) {
      b2Body_Disable(ball.body);
      ball.active = false;
    }
  }
  std::ranges::fill(lamps_, std::int8_t{0});
  std::ranges::fill(played_, std::uint64_t{0});
  for (std::size_t i = 0; i < parts_.size(); ++i) {
    if (parts_[i].down) {
      parts_[i].down = false;
      b2Body_Enable(parts_[i].body);
    }
  }
  counts_.clear();
  pending_.clear();
  sounds_.clear();
  music_.clear();
  message_.clear();
  score_ = 0;
  ball_ = 1;
  extraBalls_ = 0;
  multiplier_ = 1;
  queued_ = 0;
  warnings_ = 0;
  multiball_ = false;
  tilted_ = false;
  over_ = false;
  messageSteps_ = 0;
  pull_ = 0.0F;
  serve(0);
  saveSteps_ = steps(static_cast<double>(spec_.ballSaveSeconds));
  fire("start");
  fire("ball");
}

void PackGame::serve(std::size_t slot) { placeBall(slot, spec_.ballStart, {}, 0); }

void PackGame::placeBall(std::size_t slot, Vec2 position, Vec2 velocity, int level) {
  if (slot >= slots_.size()) {
    return;
  }
  Slot& ball = slots_[slot];
  if (!ball.active) {
    b2Body_Enable(ball.body);
    ball.active = true;
  }
  ball.hole = -1;
  ball.held = 0;
  ball.level = level == 1 ? 1 : 0;
  setLevelFilter(ball.shape, ball.level);
  b2Body_SetTransform(ball.body, b2ToPos(b2Vec2{metres(position.x), metres(position.y)}),
                      b2Rot{1.0F, 0.0F});
  b2Body_SetLinearVelocity(ball.body, {metres(velocity.x), metres(velocity.y)});
  b2Body_SetAngularVelocity(ball.body, 0.0F);
  ball.inside.assign(spec_.elements.size(), false);
}

std::size_t PackGame::ballCount() const noexcept {
  return static_cast<std::size_t>(std::ranges::count(slots_, true, &Slot::active));
}

std::vector<Ball> PackGame::balls() const {
  std::vector<Ball> out;
  for (const Slot& ball : slots_) {
    if (ball.active) {
      const b2Vec2 p = b2ToVec2(b2Body_GetPosition(ball.body));
      out.push_back({{p.x * unitsPerMetre_, p.y * unitsPerMetre_},
                     b2Rot_GetAngle(b2Body_GetRotation(ball.body)),
                     ball.level});
    }
  }
  return out;
}

bool PackGame::ballAwaitingLaunch() const noexcept {
  if (over_) {
    return false;
  }
  const float near = metres(spec_.ballRadius * 2.0F + spec_.plungerTravel);
  return std::ranges::any_of(slots_, [&](const Slot& ball) {
    // The plunger is on the playfield.
    if (!ball.active || ball.hole >= 0 || ball.level != 0) {
      return false;
    }
    const b2Vec2 p = b2ToVec2(b2Body_GetPosition(ball.body));
    const float dx = p.x - metres(spec_.ballStart.x);
    const float dy = p.y - metres(spec_.ballStart.y);
    return dx * dx + dy * dy < near * near && lengthOf(b2Body_GetLinearVelocity(ball.body)) < 0.5F;
  });
}

bool PackGame::lampLit(std::size_t lamp) const noexcept {
  if (lamp >= lamps_.size()) {
    return false;
  }
  // Blinking: four flashes a second.
  return lamps_[lamp] == 1 || (lamps_[lamp] == 2 && (steps_ / 15U) % 2U == 0U);
}

bool PackGame::dropDown(std::size_t element) const noexcept {
  return element < parts_.size() && parts_[element].down;
}

Pose PackGame::elementPose(std::size_t element) const noexcept {
  if (element >= spec_.elements.size()) {
    return {};
  }
  const Element& e = spec_.elements[element];
  if (e.kind == Element::Kind::Flipper) {
    return {{}, e.center, parts_[element].angle - e.restDeg * kRadians};
  }
  return poseOf(e.motion, static_cast<double>(steps_) * kStepSeconds);
}

SpriteState PackGame::sprite(std::size_t index) const noexcept {
  SpriteState state;
  if (index >= spec_.sprites.size()) {
    return state;
  }
  const Sprite& s = spec_.sprites[index];
  const double now = static_cast<double>(steps_) * kStepSeconds;
  if (s.follow == Sprite::Follow::Element) {
    state.pose = elementPose(static_cast<std::size_t>(s.element));
    state.visible = !dropDown(static_cast<std::size_t>(s.element));
  } else if (s.follow == Sprite::Follow::Plunger) {
    state.pose.offset = {0.0F, pull_ * spec_.plungerTravel};
  } else {
    state.pose = poseOf(s.motion, now);
    if (s.motion.type != Motion::Type::None && s.motion.type != Motion::Type::Slide) {
      state.pose.pivot = s.motion.pivot;
    }
  }

  const std::uint64_t started = played_[index];
  if (s.hiddenUntilPlayed && started == 0) {
    state.visible = false;
    return state;
  }
  if (s.frames > 1 && s.fps > 0.0F) {
    if (started != 0) {
      const double since = static_cast<double>(steps_ - (started - 1)) * kStepSeconds;
      const auto frame = static_cast<std::int64_t>(since * static_cast<double>(s.fps));
      if (s.loop) {
        state.frame = static_cast<int>(frame % s.frames);
      } else if (frame < s.frames) {
        state.frame = static_cast<int>(frame);
      } else {
        state.visible = state.visible && !s.hiddenUntilPlayed;
      }
    } else if (s.loop && s.follow == Sprite::Follow::None) {
      state.frame =
          static_cast<int>(static_cast<std::int64_t>(now * static_cast<double>(s.fps)) % s.frames);
    }
  } else if (s.hiddenUntilPlayed && started != 0 && !s.loop &&
             steps_ - (started - 1) > steps(0.5)) {
    state.visible = false;
  }
  return state;
}

void PackGame::cue(const char* name) {
  // Reported whether or not the table has a file for it: the shell plays the
  // synthesised sound where it has none, and the haptics follow every one.
  if (std::ranges::find(sounds_, name) == sounds_.end()) {
    sounds_.emplace_back(name);
  }
}

void PackGame::award(std::uint64_t points) {
  constexpr std::uint64_t kMost = 999'999'999'999ULL;
  score_ = std::min(kMost, score_ + points * static_cast<std::uint64_t>(multiplier_));
}

void PackGame::step(const InputState& input) {
  sounds_.clear();
  if (input.newGame && !previous_.newGame) {
    newGame();
    previous_ = input;
    return;
  }
  ++steps_;
  if (messageSteps_ > 0 && --messageSteps_ == 0) {
    message_.clear();
  }
  if (over_) {
    previous_ = input;
    return;
  }
  if (saveSteps_ > 0 && !ballAwaitingLaunch()) {
    --saveSteps_;
  }

  driveParts(input);
  const float slice = static_cast<float>(kStepSeconds) / kSlices;
  for (int i = 0; i < kSlices; ++i) {
    b2World_Step(world_, slice, kSubSteps);
    readContacts();
  }
  driveBalls();

  // Multiball balls come to the plunger one at a time and are launched for
  // the player.
  if (serveWait_ > 0) {
    --serveWait_;
  } else if (queued_ > 0 && !ballAwaitingLaunch()) {
    for (std::size_t slot = 0; slot < slots_.size(); ++slot) {
      if (!slots_[slot].active) {
        serve(slot);
        b2Body_SetLinearVelocity(slots_[slot].body,
                                 {metres(spec_.launchDirection.x * spec_.plungerMaxSpeed * 0.9F),
                                  metres(spec_.launchDirection.y * spec_.plungerMaxSpeed * 0.9F)});
        --queued_;
        serveWait_ = kServeSpacing;
        cue("launch");
        break;
      }
    }
  }
  if (multiball_ && queued_ == 0 && ballCount() <= 1) {
    multiball_ = false;
    fire("multiballEnd");
  }

  // Events made while events run are run in the same step, within reason.
  for (std::size_t i = 0; i < pending_.size() && i < 128; ++i) {
    const std::string event = pending_[i];
    for (const Rule& rule : spec_.rules) {
      if (rule.event != event) {
        continue;
      }
      const bool holds = std::ranges::all_of(rule.when, [this](const Condition& c) {
        switch (c.type) {
          case Condition::Type::LampOn:
          case Condition::Type::LampOff: {
            const int lamp = spec_.findLamp(c.target);
            const bool on = lamp >= 0 && lamps_[static_cast<std::size_t>(lamp)] != 0;
            return on == (c.type == Condition::Type::LampOn);
          }
          case Condition::Type::CountAtLeast: {
            const auto it = counts_.find(c.target);
            return (it == counts_.end() ? 0 : it->second) >= c.value;
          }
          case Condition::Type::Multiball:
            return multiball_;
          case Condition::Type::NoMultiball:
            return !multiball_;
        }
        return false;
      });
      if (holds && !tilted_) {
        for (const Action& action : rule.actions) {
          run(action);
        }
      }
    }
  }
  pending_.clear();
  previous_ = input;
}

void PackGame::fire(const std::string& event) { pending_.push_back(event); }

void PackGame::run(const Action& a) {
  switch (a.type) {
    case Action::Type::Score:
      award(static_cast<std::uint64_t>(a.value));
      break;
    case Action::Type::Lamp: {
      const auto lamp = static_cast<std::size_t>(spec_.findLamp(a.target));
      const bool wasOn = lamps_[lamp] != 0;
      lamps_[lamp] = static_cast<std::int8_t>(a.value);
      if (wasOn || a.value == 0) {
        break;
      }
      // lit:<prefix> happens when the last lamp of a group comes on.
      for (const Rule& rule : spec_.rules) {
        if (!rule.event.starts_with("lit:")) {
          continue;
        }
        const std::string_view prefix = std::string_view(rule.event).substr(4);
        bool all = a.target.starts_with(prefix);
        for (std::size_t i = 0; all && i < spec_.lamps.size(); ++i) {
          all = !spec_.lamps[i].id.starts_with(prefix) || lamps_[i] != 0;
        }
        if (all && std::ranges::find(pending_, rule.event) == pending_.end()) {
          fire(rule.event);
        }
      }
      break;
    }
    case Action::Type::Count:
      counts_[a.target] += a.value;
      break;
    case Action::Type::ResetCount:
      counts_[a.target] = 0;
      break;
    case Action::Type::Multiball: {
      const auto wanted = std::min<std::int64_t>(a.value, kMaxBalls);
      const auto have = static_cast<std::int64_t>(ballCount()) + queued_;
      if (wanted > have) {
        queued_ += static_cast<int>(wanted - have);
        multiball_ = true;
      }
      break;
    }
    case Action::Type::BallSave:
      saveSteps_ = steps(static_cast<double>(std::min<std::int64_t>(a.value, 600)));
      break;
    case Action::Type::Multiplier:
      multiplier_ = static_cast<int>(std::clamp<std::int64_t>(multiplier_ + a.value, 1, 10));
      break;
    case Action::Type::ExtraBall:
      extraBalls_ = std::min(extraBalls_ + 1, 3);
      cue("extraBall");
      break;
    case Action::Type::ResetDrops:
      for (std::size_t i = 0; i < parts_.size(); ++i) {
        if (parts_[i].down && spec_.elements[i].id.starts_with(a.target)) {
          parts_[i].down = false;
          b2Body_Enable(parts_[i].body);
        }
      }
      break;
    case Action::Type::Play:
      played_[static_cast<std::size_t>(spec_.findSprite(a.target))] = steps_ + 1;
      break;
    case Action::Type::Sound:
      cue(a.target.c_str());
      break;
    case Action::Type::Music:
      music_ = a.target;
      break;
    case Action::Type::Message:
      message_ = a.target;
      messageSteps_ = kMessageSteps;
      break;
  }
}

void PackGame::driveParts(const InputState& input) {
  const float dt = static_cast<float>(kStepSeconds);
  const bool left = input.leftFlipper && !tilted_;
  const bool right = input.rightFlipper && !tilted_;
  if ((left && !previous_.leftFlipper) || (right && !previous_.rightFlipper)) {
    cue("flipper");
  }
  const double next = static_cast<double>(steps_) * kStepSeconds;
  for (std::size_t i = 0; i < spec_.elements.size(); ++i) {
    const Element& e = spec_.elements[i];
    Part& part = parts_[i];
    if (part.cooldown > 0) {
      --part.cooldown;
    }
    if (e.kind == Element::Kind::Flipper) {
      const bool held = e.rightSide ? right : left;
      const float goal = (held ? e.activeDeg : e.restDeg) * kRadians;
      const float most = (held ? kFlipperUp : kFlipperDown) * dt;
      part.angle += std::clamp(goal - part.angle, -most, most);
      const b2WorldTransform target{b2ToPos(b2Vec2{metres(e.center.x), metres(e.center.y)}),
                                    b2MakeRot(part.angle)};
      b2Body_SetTargetTransform(part.body, target, dt, true);
    } else if (e.motion.type != Motion::Type::None && B2_IS_NON_NULL(part.body) && !part.down) {
      // The body's frame is the table's: turning about the pivot and then
      // sliding moves the body's origin accordingly.
      const Pose pose = poseOf(e.motion, next);
      const b2Rot turn = b2MakeRot(pose.angle);
      const b2Vec2 pivot{metres(pose.pivot.x), metres(pose.pivot.y)};
      const b2Vec2 turned = b2RotateVector(turn, pivot);
      const b2Vec2 origin{pivot.x - turned.x + metres(pose.offset.x),
                          pivot.y - turned.y + metres(pose.offset.y)};
      b2Body_SetTargetTransform(part.body, {b2ToPos(origin), turn}, dt, true);
    }
  }

  // The plunger: draw while held, launch on release.
  if (input.plunger && !tilted_) {
    pull_ = std::min(1.0F, pull_ + dt);
  } else {
    if (previous_.plunger && pull_ > 0.0F && ballAwaitingLaunch()) {
      const float speed = metres(spec_.plungerMaxSpeed * (0.75F + 0.25F * pull_));
      for (Slot& ball : slots_) {
        const b2Vec2 p = b2ToVec2(b2Body_GetPosition(ball.body));
        const float dx = p.x - metres(spec_.ballStart.x);
        const float dy = p.y - metres(spec_.ballStart.y);
        const float near = metres(spec_.ballRadius * 2.0F + spec_.plungerTravel);
        if (ball.active && ball.hole < 0 && ball.level == 0 && dx * dx + dy * dy < near * near) {
          b2Body_SetLinearVelocity(
              ball.body, {spec_.launchDirection.x * speed, spec_.launchDirection.y * speed});
          cue("launch");
        }
      }
    }
    pull_ = 0.0F;
  }

  // Nudges, and the tilt that punishes too many of them.
  const bool nudged = (input.nudgeLeft && !previous_.nudgeLeft) ||
                      (input.nudgeRight && !previous_.nudgeRight) ||
                      (input.nudgeUp && !previous_.nudgeUp);
  if (nudged && !tilted_) {
    const float side = input.nudgeLeft ? 1.3F : input.nudgeRight ? -1.3F : 0.0F;
    const float up = input.nudgeUp ? -1.7F : 0.0F;
    for (Slot& ball : slots_) {
      if (ball.active && ball.hole < 0) {
        const b2Vec2 v = b2Body_GetLinearVelocity(ball.body);
        b2Body_SetLinearVelocity(ball.body, {v.x + side, v.y + up});
      }
    }
    cue("nudge");
    // Each nudge costs five seconds of the allowance.
    warnings_ += 1;
    if (warnings_ > kTiltWarnings) {
      tilted_ = true;
      saveSteps_ = 0;
      message_ = "TILT";
      messageSteps_ = kMessageSteps;
      cue("tilt");
    }
  }
  if (warnings_ > 0 && !tilted_ && steps_ % steps(5.0) == 0) {
    --warnings_;
  }
}

void PackGame::readContacts() {
  const b2ContactEvents contacts = b2World_GetContactEvents(world_);
  for (int i = 0; i < contacts.beginCount; ++i) {
    const b2ContactBeginTouchEvent& touch = contacts.beginEvents[i];
    if (!b2Shape_IsValid(touch.shapeIdA) || !b2Shape_IsValid(touch.shapeIdB)) {
      continue;
    }
    for (const auto& [ballShape, other] :
         {std::pair{touch.shapeIdA, touch.shapeIdB}, std::pair{touch.shapeIdB, touch.shapeIdA}}) {
      const auto slot = std::ranges::find_if(
          slots_, [ballShape](const Slot& s) { return B2_ID_EQUALS(s.shape, ballShape); });
      const auto tag = reinterpret_cast<std::uintptr_t>(b2Shape_GetUserData(other));  // NOLINT
      if (slot == slots_.end() || tag == 0 || tag > spec_.elements.size()) {
        continue;
      }
      const std::size_t index = tag - 1;
      const Element& e = spec_.elements[index];
      Part& part = parts_[index];
      if (part.cooldown > 0 || part.down || e.kind == Element::Kind::Flipper || tilted_) {
        continue;
      }
      part.cooldown = kCooldown;
      if (e.kind == Element::Kind::Bumper || e.kind == Element::Kind::Kicker) {
        const b2Vec2 p = b2ToVec2(b2Body_GetPosition(slot->body));
        // Where a point of the part stands now: a moving part's body carries
        // it from where the table file puts it.
        const auto now = [this, &part](Vec2 v) {
          return b2ToVec2(b2Body_GetWorldPoint(part.body, {metres(v.x), metres(v.y)}));
        };
        b2Vec2 away{};
        if (e.kind == Element::Kind::Bumper) {
          away = b2Sub(p, now(e.center));
        } else {
          // Across the kicker's face, towards the ball's side.
          const b2Vec2 from = now(e.points[0]);
          const b2Vec2 along = b2Sub(now(e.points[1]), from);
          away = {-along.y, along.x};
          if (b2Dot(away, b2Sub(p, from)) < 0.0F) {
            away = {-away.x, -away.y};
          }
        }
        const float length = lengthOf(away);
        if (length > 0.0F) {
          const float speed = metres(e.kick);
          b2Body_SetLinearVelocity(slot->body, {away.x / length * speed, away.y / length * speed});
        }
        cue(e.kind == Element::Kind::Bumper ? "bumper" : "kicker");
      } else if (e.kind == Element::Kind::Target || e.kind == Element::Kind::Drop) {
        cue("target");
      }
      if (!e.id.empty()) {
        fire("hit:" + e.id);
      }
      if (e.kind == Element::Kind::Drop) {
        part.down = true;
        b2Body_Disable(part.body);
        const std::string& id = e.id;
        for (const Rule& rule : spec_.rules) {
          if (!rule.event.starts_with("down:")) {
            continue;
          }
          const std::string_view prefix = std::string_view(rule.event).substr(5);
          bool all = id.starts_with(prefix);
          for (std::size_t k = 0; all && k < spec_.elements.size(); ++k) {
            const Element& drop = spec_.elements[k];
            all =
                drop.kind != Element::Kind::Drop || !drop.id.starts_with(prefix) || parts_[k].down;
          }
          if (all && std::ranges::find(pending_, rule.event) == pending_.end()) {
            fire(rule.event);
          }
        }
      }
    }
  }
}

void PackGame::driveBalls() {
  for (std::size_t slot = 0; slot < slots_.size(); ++slot) {
    Slot& ball = slots_[slot];
    if (!ball.active) {
      continue;
    }
    if (ball.hole >= 0) {
      const Element& hole = spec_.elements[static_cast<std::size_t>(ball.hole)];
      if (ball.held > 0) {
        --ball.held;
        continue;
      }
      const int level = hole.toLevel.value_or(hole.level);
      const std::vector<bool> inside = ball.inside;
      b2Body_Enable(ball.body);
      placeBall(slot, hole.exit, hole.exitVelocity, level);
      // Still over the hole it came from: not taken again until it leaves.
      ball.inside = inside;
      cue("holeOut");
      continue;
    }
    const b2Vec2 p = b2ToVec2(b2Body_GetPosition(ball.body));
    const Vec2 at{p.x * unitsPerMetre_, p.y * unitsPerMetre_};
    bool lost = !std::isfinite(at.x) || !std::isfinite(at.y) || at.x < -spec_.width ||
                at.x > spec_.width * 2.0F || at.y < -spec_.height || at.y > spec_.height * 2.0F;
    for (std::size_t i = 0; !lost && i < spec_.elements.size(); ++i) {
      const Element& e = spec_.elements[i];
      if (e.kind == Element::Kind::Drain) {
        lost = e.level == ball.level && std::abs(at.x - e.center.x) <= e.size.x * 0.5F &&
               std::abs(at.y - e.center.y) <= e.size.y * 0.5F;
        continue;
      }
      if (e.kind != Element::Kind::Sensor && e.kind != Element::Kind::Hole) {
        continue;
      }
      const float dx = at.x - e.center.x;
      const float dy = at.y - e.center.y;
      const bool inside = e.level == ball.level && dx * dx + dy * dy <= e.radius * e.radius;
      const bool entered = inside && !ball.inside[i];
      ball.inside[i] = inside;
      if (!entered) {
        continue;
      }
      if (!tilted_) {
        fire("enter:" + e.id);
      }
      if (e.kind == Element::Kind::Hole) {
        ball.hole = static_cast<int>(i);
        ball.held = steps(static_cast<double>(e.holdSeconds));
        b2Body_SetLinearVelocity(ball.body, {0.0F, 0.0F});
        b2Body_SetTransform(ball.body, b2ToPos(b2Vec2{metres(e.center.x), metres(e.center.y)}),
                            b2Rot{1.0F, 0.0F});
        b2Body_Disable(ball.body);
        cue("holeIn");
        break;
      }
      cue("sensor");
      if (e.toLevel) {
        ball.level = *e.toLevel;
        setLevelFilter(ball.shape, ball.level);
      }
    }
    if (lost) {
      drain(slot);
    }
  }
}

void PackGame::drain(std::size_t slot) {
  b2Body_Disable(slots_[slot].body);
  slots_[slot].active = false;
  if (saveSteps_ > 0 && !tilted_) {
    ++queued_;
    message_ = "BALL SAVED";
    messageSteps_ = kMessageSteps;
    cue("ballSaved");
    return;
  }
  cue("drain");
  if (ballCount() > 0 || queued_ > 0) {
    return;  // Others play on.
  }
  fire("drain");
  multiball_ = false;
  tilted_ = false;
  warnings_ = 0;
  multiplier_ = 1;
  if (extraBalls_ > 0) {
    --extraBalls_;
    message_ = "SHOOT AGAIN";
    messageSteps_ = kMessageSteps;
  } else if (ball_ >= spec_.balls) {
    over_ = true;
    cue("gameOver");
    return;
  } else {
    ++ball_;
  }
  serve(slot);
  saveSteps_ = steps(static_cast<double>(spec_.ballSaveSeconds));
  fire("ball");
}

}  // namespace pinball::pack
