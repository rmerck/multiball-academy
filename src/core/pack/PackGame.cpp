#include "core/pack/DrawOrder.hpp"
#include "core/pack/PackGame.hpp"

#include <box2d/box2d.h>

#include <algorithm>
#include <charconv>
#include <cmath>
#include <numbers>
#include <stdexcept>
#include <utility>

#include "core/pack/TableScript.hpp"

namespace pinball::pack {

namespace {

// The classic table's ball is 12 units at 100 units to the metre. A pack's
// ball is given the same size in metres, so every pack plays at the same
// scale whatever units it was drawn in.
constexpr float kBallMetres = 0.12F;
constexpr float kGravity = 9.5F;
constexpr float kMaxSpeed = 30.0F;
constexpr float kBallSpeedCap = 2750.0F;  // Table units a second.
constexpr int kSlices = 4;
constexpr int kSubSteps = 2;
constexpr float kFlipperUp = 24.0F;  // A real flipper's stroke is some 35 ms.
constexpr float kFlipperDown = 12.0F;
constexpr float kRadians = 3.14159265358979F / 180.0F;

constexpr std::uint32_t steps(double seconds) noexcept {
  return static_cast<std::uint32_t>(seconds / PackGame::kStepSeconds + 0.5);
}
constexpr std::uint32_t kCooldown = steps(0.08);
constexpr std::uint32_t kServeSpacing = steps(0.75);
constexpr std::uint32_t kMessageSteps = steps(2.5);
constexpr int kTiltWarnings = 2;
constexpr std::size_t kMaxMoments = 64;  // In one step.

// Collision categories: the parts of each level, and the balls on it.
constexpr std::uint64_t kLevelBits[2] = {0x1U, 0x2U};
constexpr std::uint64_t kFirstGateBit = 0x10U;  // One each for one-way walls.
constexpr float kTurn = 6.28318530717959F;
constexpr float kRailLeast = 120.0F;  // Units a second once over the crest.
constexpr float kSpinDecay = 0.985F;  // Of a spinner's speed, each step.
constexpr float kTurnRate = 420.0F;
constexpr float kKickerSpeed = 90.0F;  // Units a second into a slingshot to fire it.
constexpr std::uint32_t kStuckSteps = 720;  // Six seconds in one place.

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

struct PathPoint {
  Vec2 at{};
  Vec2 heading{0.0F, -1.0F};
  bool past = false;  // Beyond the end.
};

PathPoint along(const std::vector<Vec2>& path, float distance) noexcept {
  PathPoint out{path.front(), {0.0F, -1.0F}, false};
  float left = std::max(0.0F, distance);
  for (std::size_t i = 1; i < path.size(); ++i) {
    const Vec2 a = path[i - 1];
    const float dx = path[i].x - a.x;
    const float dy = path[i].y - a.y;
    const float length = std::sqrt(dx * dx + dy * dy);
    if (length <= 0.0F) {
      continue;
    }
    out.heading = {dx / length, dy / length};
    if (left <= length) {
      out.at = {a.x + out.heading.x * left, a.y + out.heading.y * left};
      return out;
    }
    left -= length;
  }
  out.at = path.back();
  out.past = true;
  return out;
}

float lengthOf(const std::vector<Vec2>& path) noexcept {
  float length = 0.0F;
  for (std::size_t i = 1; i < path.size(); ++i) {
    length += std::hypot(path[i].x - path[i - 1].x, path[i].y - path[i - 1].y);
  }
  return length;
}

}  // namespace

PackGame::PackGame(TableSpec spec) : spec_(std::move(spec)) {
  unitsPerMetre_ = spec_.ballRadius / kBallMetres;
  parts_.resize(spec_.elements.size());
  lamps_.assign(spec_.lamps.size(), 0);
  runs_.assign(spec_.lamps.size(), {});
  styles_.assign(spec_.lamps.size(), {});
  flashed_.assign(spec_.lamps.size(), 0);
  played_.assign(spec_.sprites.size(), 0);
  looks_.assign(spec_.sprites.size(), {});
  build();
  newGame();
}

const Json& PackGame::rule(std::string_view path) const noexcept {
  const Json* at = &spec_.designRules;
  while (!path.empty()) {
    const std::size_t dot = path.find('.');
    const std::string_view name = path.substr(0, dot);
    path.remove_prefix(dot == std::string_view::npos ? path.size() : dot + 1);
    if (!at->isArray()) {
      at = &(*at)[name];
      continue;
    }
    std::size_t index = 0;
    const auto [end, failed] = std::from_chars(name.data(), name.data() + name.size(), index);
    if (failed != std::errc() || end != name.data() + name.size() || index >= at->items().size()) {
      static const Json kNone;
      return kNone;
    }
    at = &at->items()[index];
  }
  return *at;
}

PackGame::~PackGame() {
  if (b2World_IsValid(world_)) {
    b2DestroyWorld(world_);
  }
}

void PackGame::build() {
  b2WorldDef worldDef = b2DefaultWorldDef();
  worldDef.gravity = {0.0F, kGravity};
  worldDef.maximumLinearSpeed = std::min(kMaxSpeed, metres(kBallSpeedCap));
  worldDef.enableContinuous = true;
  worldDef.restitutionThreshold = 1.5F;
  world_ = b2CreateWorld(&worldDef);
  if (!b2World_IsValid(world_)) {
    throw std::runtime_error("could not create the physics world");
  }

  const auto at = [this](Vec2 p) { return b2Vec2{metres(p.x), metres(p.y)}; };
  const b2BodyDef anchorDef = b2DefaultBodyDef();
  anchor_ = b2CreateBody(world_, &anchorDef);
  std::uint64_t gateBit = kFirstGateBit;
  for (std::size_t i = 0; i < spec_.elements.size(); ++i) {
    const Element& e = spec_.elements[i];
    if (e.kind == Element::Kind::Sensor || e.kind == Element::Kind::Hole ||
        e.kind == Element::Kind::Drain || e.kind == Element::Kind::Rail ||
        e.kind == Element::Kind::Spinner) {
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
    if (e.kind == Element::Kind::Captive) {
      bodyDef.type = b2_dynamicBody;
      bodyDef.position = b2ToPos(at(e.center));
      bodyDef.isBullet = true;
    }
    const b2BodyId body = b2CreateBody(world_, &bodyDef);
    parts_[i].body = body;

    b2ShapeDef shape = b2DefaultShapeDef();
    shape.material.friction = e.kind == Element::Kind::Flipper ? 0.6F : 0.1F;
    shape.material.restitution = e.kind == Element::Kind::Flipper ? 0.35F : e.restitution;
    shape.filter.categoryBits = kLevelBits[e.level];
    shape.filter.maskBits = kBallBits[0] | kBallBits[1];
    if (e.kind == Element::Kind::OneWay) {
      shape.filter.categoryBits = gateBit;
      shape.filter.maskBits = kBallBits[e.level];
      gateBit <<= 1U;
    }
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
      case Element::Kind::Riser: {
        if (e.points.empty()) {
          const b2Circle circle{at(e.center), metres(e.radius)};
          b2CreateCircleShape(body, &shape, &circle);
        }
        for (std::size_t k = 0; k < e.points.size(); ++k) {
          const b2Capsule side{at(e.points[k]), at(e.points[(k + 1) % e.points.size()]),
                               metres(e.radius)};
          b2CreateCapsuleShape(body, &shape, &side);
        }
        break;
      }
      case Element::Kind::Post:
      case Element::Kind::Bumper: {
        const b2Circle circle{at(e.center), metres(e.radius)};
        b2CreateCircleShape(body, &shape, &circle);
        break;
      }
      case Element::Kind::Captive: {
        shape.density = 8.0F;
        shape.filter.maskBits = kBallBits[e.level];
        const b2Circle circle{{0.0F, 0.0F}, metres(e.radius)};
        parts_[i].shape = b2CreateCircleShape(body, &shape, &circle);
        // It slides along the line between its two points and no further.
        const b2Vec2 line{metres(e.points[1].x - e.points[0].x),
                          metres(e.points[1].y - e.points[0].y)};
        const float travel = std::max(0.001F, lengthOf(line));
        const b2Rot axis{line.x / travel, line.y / travel};
        b2PrismaticJointDef joint = b2DefaultPrismaticJointDef();
        joint.base.bodyIdA = anchor_;
        joint.base.bodyIdB = body;
        joint.base.localFrameA = {at(e.points[0]), axis};
        joint.base.localFrameB = {{0.0F, 0.0F}, axis};
        joint.enableLimit = true;
        joint.lowerTranslation = 0.0F;
        joint.upperTranslation = travel;
        b2CreatePrismaticJoint(world_, &joint);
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

std::size_t PackGame::track(std::string_view song, std::string_view stem) const noexcept {
  for (const SoundFile& sound : spec_.sounds) {
    if (sound.name != song) {
      continue;
    }
    for (std::size_t i = 0; i < sound.stems.size(); ++i) {
      if (sound.stems[i].name == stem) {
        return sound.firstStem + i;
      }
    }
  }
  return tracks_.size();
}

void PackGame::setTrack(std::string_view song, std::string_view stem, bool on, At at,
                        float fadeSeconds) {
  if (const std::size_t i = track(song, stem); i < tracks_.size()) {
    tracks_[i] = {on, at, fadeSeconds};
  }
}

bool PackGame::trackOn(std::string_view song, std::string_view stem) const noexcept {
  const std::size_t i = track(song, stem);
  return i < tracks_.size() && tracks_[i].on;
}

void PackGame::newGame() {
  for (Slot& ball : slots_) {
    if (ball.active) {
      b2Body_Disable(ball.body);
      ball.active = false;
    }
  }
  std::ranges::fill(lamps_, std::int8_t{0});
  std::ranges::fill(runs_, LampRun{});
  std::ranges::fill(styles_, LampStyle{});
  deckLight_ = 0.0F;
  stage_ = Stage::Play;
  momentCount_ = 0;
  std::ranges::fill(flashed_, std::uint64_t{0});
  std::ranges::fill(played_, std::uint64_t{0});
  std::ranges::fill(looks_, Look{});
  for (std::size_t i = 0; i < parts_.size(); ++i) {
    const Element& e = spec_.elements[i];
    Part& part = parts_[i];
    setBallDown(i, e.startsDown || e.kind == Element::Kind::Riser);
    part.lift = Lift::Down;
    part.height = 0.0F;
    part.stays = 0;
    part.cooldown = 0;
    part.struck = 0;
    part.diverted = false;
    part.spin = 0.0F;
    part.spinSpeed = 0.0F;
    part.turns = 0;
    if (e.kind == Element::Kind::Captive) {
      b2Body_SetTransform(part.body, b2ToPos(b2Vec2{metres(e.center.x), metres(e.center.y)}),
                          b2Rot{1.0F, 0.0F});
      b2Body_SetLinearVelocity(part.body, {0.0F, 0.0F});
    }
  }
  steps_ = 0;
  previous_ = {};
  bursts_.clear();
  pulses_.clear();
  pending_speed_ = 0.0F;
  pendingPull_ = 0.0F;
  strike_ = {};
  wellList_ = ServeWell::None;
  wellSince_ = 0;
  for (Slot& ball : slots_) {
    ball.over = Over::None;
    ball.subway = false;
    ball.back = -1;
  }
  for (Part& part : parts_) {
    part.lastOut = 0;
  }
  tracks_.clear();
  for (const SoundFile& sound : spec_.sounds) {
    for (const Stem& stem : sound.stems) {
      tracks_.push_back({stem.on});
    }
  }
  script_ = spec_.script.empty() ? nullptr : makeScript(spec_.script);
  counts_.clear();
  pending_.clear();
  sounds_.clear();
  cuesAt_.clear();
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
  overSteps_ = 0;
  drainedBall_ = 0;
  lastBall_ = false;
  messageSteps_ = 0;
  pull_ = 0.0F;
  unplayed_ = true;
  serve(0);
  saveSteps_ = steps(static_cast<double>(spec_.ballSaveSeconds));
  fire("start");
  fire("ball");
}

void PackGame::serve(std::size_t slot) { serveInto(slot, false, false); }

void PackGame::placeBall(std::size_t slot, Vec2 position, Vec2 velocity, int level) {
  if (slot >= slots_.size()) {
    return;
  }
  Slot& ball = slots_[slot];
  // A ball in a hole or on a rail is out of the world until it is placed.
  if (!ball.active || !b2Body_IsEnabled(ball.body)) {
    b2Body_Enable(ball.body);
    ball.active = true;
  }
  ball.hole = -1;
  ball.held = 0;
  ball.rail = -1;
  ball.over = Over::None;
  ball.ramped = false;
  ball.subway = false;
  ball.back = -1;
  ball.rested = position;
  ball.still = 0;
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
  for (std::size_t i = 0; i < slots_.size(); ++i) {
    if (const std::optional<Ball> ball = ballAt(i)) {
      out.push_back(*ball);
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
    if (ball.active && ball.over == Over::Serve) {
      return true;
    }
    if (!ball.active || blocked(ball) || ball.hole >= 0 || ball.rail >= 0 || ball.level != 0) {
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
  // Blinking: twice a second, as on the classic table.
  return lamps_[lamp] == 1 || (lamps_[lamp] == 2 && (steps_ / 30U) % 2U == 0U);
}

int PackGame::lampState(std::size_t lamp) const noexcept {
  return lamp < lamps_.size() ? lamps_[lamp] : 0;
}

const LampRun& PackGame::lampRun(std::size_t lamp) const noexcept {
  static constexpr LampRun kNone{};
  return lamp < runs_.size() ? runs_[lamp] : kNone;
}

const LampStyle& PackGame::lampStyle(std::size_t lamp) const noexcept {
  static constexpr LampStyle kNone{};
  return lamp < styles_.size() ? styles_[lamp] : kNone;
}

std::uint64_t PackGame::lampFlashed(std::size_t lamp) const noexcept {
  return lamp < flashed_.size() ? flashed_[lamp] : 0;
}

void PackGame::runLamp(std::string_view id, const LampRun& run) {
  if (const int found = spec_.findLamp(id); found >= 0) {
    runs_[static_cast<std::size_t>(found)] = run;
  }
}

void PackGame::styleLamp(std::string_view id, const LampStyle& style) {
  if (const int found = spec_.findLamp(id); found >= 0) {
    styles_[static_cast<std::size_t>(found)] = style;
  }
}

void PackGame::flashLamp(std::string_view id) {
  if (const int found = spec_.findLamp(id); found >= 0) {
    flashed_[static_cast<std::size_t>(found)] = steps_ + 1;
  }
}

double PackGame::riserSecondsLeft(std::string_view id) const noexcept {
  const int found = spec_.findElement(id);
  return found < 0 ? 0.0
                   : static_cast<double>(parts_[static_cast<std::size_t>(found)].stays) *
                         kStepSeconds;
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
  if (e.kind == Element::Kind::Captive) {
    const b2Vec2 p = b2ToVec2(b2Body_GetPosition(parts_[element].body));
    return {{p.x * unitsPerMetre_ - e.center.x, p.y * unitsPerMetre_ - e.center.y}, {}, 0.0F};
  }
  return poseOf(e.motion, seconds());
}

float PackGame::spinnerAngle(std::size_t element) const noexcept {
  return element < parts_.size() ? parts_[element].spin : 0.0F;
}

SpriteState PackGame::sprite(std::size_t index) const noexcept {
  SpriteState state;
  if (index >= spec_.sprites.size()) {
    return state;
  }
  const Sprite& s = spec_.sprites[index];
  const Look& look = looks_[index];
  const double now = seconds();
  int shown = s.frame;
  bool turnsItself = false;
  if (s.follow == Sprite::Follow::Element) {
    const auto i = static_cast<std::size_t>(s.element);
    const Element& e = spec_.elements[i];
    const Part& part = parts_[i];
    state.pose = elementPose(i);
    turnsItself = e.kind == Element::Kind::Flipper || e.motion.type != Motion::Type::None;
    state.visible = !part.down || s.downFrame >= 0;
    if (e.kind == Element::Kind::Riser) {
      // Its frames run from down to up, and its picture may travel as well.
      // While down it is hidden unless it has a picture of its own there.
      state.visible = part.height > 0.0F || s.downFrame >= 0;
      state.pose.offset = {e.rise.x * part.height, e.rise.y * part.height};
      // A hit frame among them is for hits, not one of the steps on the way up.
      int last = s.frames - 1;
      if (s.hitFrame > s.frame && s.hitFrame <= s.frame + last) {
        last = s.hitFrame - s.frame - 1;
      }
      shown = s.frame + static_cast<int>(part.height * static_cast<float>(last) + 0.5F);
      if (part.height <= 0.0F && s.downFrame >= 0) {
        shown = s.downFrame;
      }
      if (part.lift == Lift::Lowering && e.hatchClose >= 0.0F) {
        // The hatch stands open until the obstacle is nearly home, then all
        // of its pictures are those of it down.
        const auto own = std::ranges::find(spec_.sheets, s.image, &Sheet::image);
        const bool hatch =
            s.downFrame >= 0 && own != spec_.sheets.end() &&
            s.downFrame < static_cast<int>(own->frames.size()) &&
            own->frames[static_cast<std::size_t>(s.downFrame)].starts_with("hatch_");
        if (part.height <= e.hatchClose) {
          shown = s.downFrame >= 0 ? s.downFrame : shown;
          state.visible = s.downFrame >= 0;
        } else if (hatch) {
          shown = s.frame + last;
        }
      }
    }
    if (e.kind == Element::Kind::Spinner) {
      const float turned = part.spin / kTurn;
      shown = static_cast<int>((turned - std::floor(turned)) * static_cast<float>(s.frames)) %
              s.frames;
    }
    if (e.kind == Element::Kind::Flipper && s.pressedFrame >= 0 && !tilted_ &&
        (e.rightSide ? previous_.rightFlipper : previous_.leftFlipper)) {
      shown = s.pressedFrame;
    }
    if (s.hitFrame >= 0 && part.struck != 0 &&
        steps_ - (part.struck - 1) < steps(static_cast<double>(s.hitSeconds))) {
      shown = s.hitFrame;
    }
    if (part.down && s.downFrame >= 0 && e.kind != Element::Kind::Riser) {
      shown = s.downFrame;
    }
  } else if (s.follow == Sprite::Follow::Plunger && spec_.plunger.present && s.frames > 1) {
    // The spring is its first picture, stretched between its two ends.
    const PlungerWays& p = spec_.plunger;
    state.bottom = p.springBottom;
    state.top = std::min(p.springTop + plungerDraw(), p.springBottom - p.springLeast);
    const float pull = plungerShare();
    if (p.glowAlpha > 0.0F && pull > p.glowFrom && p.glowFrom < 1.0F) {
      state.glow = p.glowAlpha * (pull - p.glowFrom) / (1.0F - p.glowFrom);
    }
  } else if (s.follow == Sprite::Follow::Plunger) {
    // One frame slides with the plunger; several show a spring closing.
    if (s.frames > 1) {
      shown = std::min(s.frames - 1, static_cast<int>(pull_ * static_cast<float>(s.frames)));
    } else {
      state.pose.offset = {0.0F, spec_.plunger.present ? plungerDraw() : pull_ * spec_.plungerTravel};
    }
  } else {
    state.pose = poseOf(s.motion, now);
    turnsItself = s.motion.type == Motion::Type::Spin || s.motion.type == Motion::Type::Swing;
  }
  if (!turnsItself) {
    state.pose.pivot = s.pivot;
  }
  state.pose.angle += (s.angle + look.angle + look.spin) * kRadians;
  if (s.lamp >= 0 && s.litFrame >= 0 && lampLit(static_cast<std::size_t>(s.lamp))) {
    shown = s.litFrame;
  }
  state.frame = shown;

  const std::uint64_t started = played_[index];
  if (s.hiddenUntilPlayed && started == 0) {
    state.visible = false;
    return state;
  }
  if (s.frames > 1 && s.fps > 0.0F && s.follow == Sprite::Follow::None && s.lamp < 0) {
    if (started != 0) {
      const double since = static_cast<double>(steps_ - (started - 1)) * kStepSeconds;
      const auto frame = static_cast<std::int64_t>(since * static_cast<double>(s.fps));
      if (s.loop) {
        state.frame = s.frame + static_cast<int>(frame % s.frames);
      } else if (frame < s.frames) {
        state.frame = s.frame + static_cast<int>(frame);
      } else {
        state.visible = state.visible && !s.hiddenUntilPlayed;
      }
    } else if (s.loop) {
      state.frame = s.frame + static_cast<int>(static_cast<std::int64_t>(
                                  now * static_cast<double>(s.fps)) %
                              s.frames);
    }
  } else if (s.hiddenUntilPlayed && started != 0 && !s.loop &&
             steps_ - (started - 1) > steps(0.25)) {
    state.visible = false;
  }
  if (static_cast<int>(index) == spec_.serve.well.sprite) {
    // A new game stands before its first step until the player taps: shut.
    const auto moment =
        steps_ == 0 ? ServeWell::None : static_cast<ServeWell::Moment>(wellList_);
    state.frame = spec_.serve.well.frameAt(
        moment, static_cast<double>(steps_ - wellSince_) * kStepSeconds);
  }
  if (look.frame >= 0) {
    state.frame = look.frame % s.frames;
  }
  return state;
}

void PackGame::cue(std::string_view name, float speed, float x) {
  // Reported whether or not the table has a file for it: the shell plays what
  // the table has, and the haptics follow every one.
  const auto found = std::ranges::find(sounds_, name);
  if (found == sounds_.end()) {
    sounds_.emplace_back(name);
    cuesAt_.push_back({speed, x});
    cueElement_.emplace_back();
    cueMoment_.push_back(-1);
  } else {
    CueAt& at = cuesAt_[static_cast<std::size_t>(found - sounds_.begin())];
    at.speed = std::max(at.speed, speed);
  }
}

void PackGame::cue(std::string_view kind, std::string_view element, float speed, float rate) {
  const bool own = !element.empty() && hasSound(element);
  float x = -1.0F;
  if (const int found = spec_.findElement(element); !element.empty() && found >= 0) {
    const Element& e = spec_.elements[static_cast<std::size_t>(found)];
    x = e.center.x;
    if (!e.points.empty() && e.kind != Element::Kind::Rail) {
      x = 0.0F;
      for (const Vec2 p : e.points) {
        x += p.x / static_cast<float>(e.points.size());
      }
    }
  }
  const std::size_t before = sounds_.size();
  cue(own ? std::string(kind) + ':' + std::string(element) : std::string(kind), speed, x);
  if (sounds_.size() > before) {
    cuesAt_.back().rate = rate;
    // The table's own id, which outlives the step.
    const int found = spec_.findElement(element);
    if (found >= 0) {
      cueElement_.back() = spec_.elements[static_cast<std::size_t>(found)].id;
    }
  }
}

Rolling PackGame::rolling() const noexcept {
  Rolling rolling;
  for (const Slot& ball : slots_) {
    if (!ball.active || blocked(ball) || ball.hole >= 0) {
      continue;
    }
    const b2Vec2 p = b2ToVec2(b2Body_GetPosition(ball.body));
    if (ball.rail >= 0) {
      if (std::abs(ball.speed) > rolling.railSpeed) {
        rolling.railSpeed = std::abs(ball.speed);
        rolling.railX = p.x * unitsPerMetre_;
        rolling.rail = ball.rail;
        const Element& on = spec_.elements[static_cast<std::size_t>(ball.rail)];
        rolling.onJoin = !ball.diverted && !on.join.empty() && ball.along >= on.joinAt;
      }
      continue;
    }
    const b2Vec2 v = b2Body_GetLinearVelocity(ball.body);
    const float speed = lengthOf(v) * unitsPerMetre_;
    if (speed > rolling.speed) {
      rolling.speed = speed;
      rolling.x = p.x * unitsPerMetre_;
    }
  }
  return rolling;
}

bool PackGame::hasSound(std::string_view name) const noexcept {
  return std::ranges::any_of(
      spec_.sounds, [name](const SoundFile& s) { return !s.music && s.name == name; });
}

void PackGame::playSound(std::string_view name) {
  const std::size_t before = sounds_.size();
  // Cues are read as "kind:name", split at the first colon, so a sound whose
  // own name has one is given a kind in front.
  if (name.find(':') != std::string_view::npos) {
    cue("sound:" + std::string(name));
  } else {
    cue(name);
  }
  if (sounds_.size() > before && momentCount_ > scriptFrom_) {
    cueMoment_.back() = static_cast<int>(momentCount_ - 1);
  }
}

void PackGame::cueRiser(std::string_view kind, const std::string& id, std::string_view what,
                        float speed) {
  const std::string name = id + ':' + std::string(what);
  if (hasSound(name)) {
    const Element& e = spec_.elements[static_cast<std::size_t>(spec_.findElement(id))];
    cue(std::string(kind) + ':' + name, speed, e.center.x);
  } else {
    cue(kind, id, speed);
  }
}

void PackGame::award(std::uint64_t points) {
  constexpr std::uint64_t kMost = 999'999'999'999ULL;
  const std::uint64_t before = score_;
  score_ = std::min(kMost, score_ + points * static_cast<std::uint64_t>(multiplier_));
  // score:<n> happens as the score reaches n.
  for (const Rule& rule : spec_.rules) {
    if (!rule.event.starts_with("score:")) {
      continue;
    }
    std::uint64_t mark = 0;
    for (const char d : std::string_view(rule.event).substr(6)) {
      mark = mark * 10U + static_cast<std::uint64_t>(d - '0');
    }
    if (before < mark && score_ >= mark &&
        std::ranges::find(pending_, rule.event) == pending_.end()) {
      fire(rule.event);
    }
  }
}

LightState PackGame::lightState() const noexcept {
  return over_                    ? LightState::Over
         : tilted_                ? LightState::Tilt
         : stage_ == Stage::Wizard ? LightState::Wizard
         : multiball_             ? LightState::Multiball
         : stage_ == Stage::Mode  ? LightState::Mode
         : ballAwaitingLaunch()   ? LightState::Waiting
                                  : LightState::Play;
}

void PackGame::raiseMoment(std::string_view name, std::uint64_t points) {
  if (momentCount_ >= kMaxMoments) {
    return;
  }
  if (momentCount_ == moments_.size()) {
    moments_.emplace_back();
  }
  // The strings keep their room from one step to the next.
  Moment& moment = moments_[momentCount_++];
  moment.name.assign(name);
  moment.points = points;
  moment.values = values_;
}

std::optional<Ball> PackGame::ballAt(std::size_t slot) const {
  if (slot >= slots_.size() || !slots_[slot].active) {
    return std::nullopt;
  }
  const Slot& ball = slots_[slot];
  const b2Vec2 p = b2ToVec2(b2Body_GetPosition(ball.body));
  Ball out{{p.x * unitsPerMetre_, p.y * unitsPerMetre_},
           b2Rot_GetAngle(b2Body_GetRotation(ball.body)),
           ball.level, static_cast<int>(slot)};
  view(ball, out);
  return out;
}

void PackGame::step(const InputState& input) {
  sounds_.clear();
  flipperHit_ = -1.0F;
  cuesAt_.clear();
  cueElement_.clear();
  cueMoment_.clear();
  momentCount_ = 0;
  values_.count = 0;
  scriptFrom_ = 0;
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
  if (overSteps_ > 0) {
    countOut(input);
    return;
  }
  drainedBall_ = 0;
  lastBall_ = false;
  if (saveSteps_ > 0 && !ballAwaitingLaunch() &&
      std::ranges::none_of(slots_,
                           [](const Slot& b) { return b.active && b.over == Over::Auto; }) &&
      !(strike_.autoBall && striking())) {
    if (--saveSteps_ == steps(3.0) && !tilted_) {
      setValue("seconds", std::int64_t{3});
      raiseMoment("ball_save:ending");
    }
  }
  turnLooks();
  driveParts(input);
  for (Slot& ball : slots_) {
    if (ball.active) {
      const b2Vec2 v = b2Body_GetLinearVelocity(ball.body);
      ball.was = {v.x * unitsPerMetre_, v.y * unitsPerMetre_};
    }
  }
  const float slice = static_cast<float>(kStepSeconds) / kSlices;
  for (int i = 0; i < kSlices; ++i) {
    b2World_Step(world_, slice, kSubSteps);
    readContacts();
  }
  driveOvers();
  driveRails();
  partRailBalls();
  driveRisers();
  driveBalls();
  driveCaptives();
  searchForStuckBalls(input);
  // A ball seen out of the lane has been played.
  if (unplayed_ && std::ranges::any_of(slots_, [this](const Slot& b) {
        return b.active && !inLane(b) && b.over != Over::Drain;
      })) {
    unplayed_ = false;
  }

  // Multiball balls come to the plunger one at a time and are launched for
  // the player.
  if (serveWait_ > 0) {
    --serveWait_;
  } else if (queued_ > 0 && !ballAwaitingLaunch() &&
             (!spec_.serve.autoLaunch ||
              (laneClear() && !strike_.on && std::ranges::none_of(slots_, [](const Slot& b) {
                 return b.active && blocked(b) && b.over != Over::Drain;
               })))) {
    for (std::size_t slot = 0; slot < slots_.size(); ++slot) {
      if (!slots_[slot].active) {
        serveInto(slot, false, true);
        --queued_;
        serveWait_ = kServeSpacing;
        if (slots_[slot].over != Over::Auto) {
          fireAuto(slot);
        }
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
    const std::uint64_t before = score_;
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
    muted_ = false;
    scriptFrom_ = momentCount_;
    runScript(event);
    if (!muted_) {
      raiseMoment(event, score_ - before);
      // Its words name the ball that drained, not the one now being served.
      if (event == "drain" && drainedBall_ > 0 && momentCount_ > 0) {
        moments_[momentCount_ - 1].values.set({"ball", drainedBall_, {}});
      }
    }
  }
  pending_.clear();
  if (script_) {
    scriptFrom_ = momentCount_;
    script_->step(*this);
  }
  previous_ = input;
  if (lastBall_) {
    // The design: the end of ball bonus runs to completion before game over,
    // after the line that announces it (show_overlap_policy.json).
    lastBall_ = false;
    const double wait = bonusCountSeconds();
    if (wait <= 0.0) {
      endGame();
      return;
    }
    overSteps_ = steps(wait);
  }
}

double PackGame::bonusCountSeconds() const noexcept {
  const BoardRules& board = spec_.presentation.policy.board;
  const bool counted =
      board.bonusSeconds > 0.0F &&
      std::ranges::any_of(moments(), [](const Moment& m) { return m.name == "bonus"; });
  if (!counted) {
    return 0.0;
  }
  float wait = board.bonusSeconds;
  for (const Show& show : spec_.shows) {
    if (std::ranges::find(show.triggers, "drain") == show.triggers.end()) {
      continue;
    }
    for (const Track& track : show.tracks) {
      if (track.kind == Track::Kind::Message) {
        wait += track.seconds;
        break;
      }
    }
  }
  return static_cast<double>(wait);
}

void PackGame::serveLastBall() {
  if (over_ || ballCount() > 0) {
    return;
  }
  serveInto(0, false, true);
  saveSteps_ = 0;
  if (slots_[0].over != Over::Auto) {
    fireAuto(0);
  }
}

// The rod is let go: the ball leaves when the strike has been made, no
// sooner, at the speed the pull already set.
void PackGame::release(float speed, float pull, bool automatic) {
  const PlungerWays& p = spec_.plunger;
  if (!p.present) {
    launch(speed);
    return;
  }
  strike_ = {};
  strike_.on = true;
  strike_.autoBall = automatic;
  strike_.from = pull;
  strike_.pulled = pull;
  strike_.speed = speed;
  if (!automatic && pull < p.tapFrac) {
    strike_.pulled = p.tapFrac;
    strike_.tap = steps(static_cast<double>(p.tapSeconds));
  }
  const float units = speed * unitsPerMetre_;
  float travel = strike_.pulled * spec_.plungerTravel;
  if (p.maxFollow > 0.0F) {
    travel = std::min(travel, p.maxFollow);
  }
  const float seconds = p.matchSpeed && units > 0.0F
                            ? std::clamp(p.slope * travel / units, p.minSeconds, p.maxSeconds)
                            : p.seconds;
  strike_.blow = std::max(1U, steps(static_cast<double>(seconds)));
  strike_.back = steps(static_cast<double>(p.reboundSeconds));
  // A ball not yet at rest on the rod is not on it: it goes at once, from
  // where it is, and the rod strikes under it.
  if (!automatic &&
      std::ranges::none_of(slots_, [this](const Slot& b) { return onPlunger(b); })) {
    launch(speed);
    strike_.speed = 0.0F;  // Sent.
  }
}

bool PackGame::striking() const noexcept {
  return strike_.on && strike_.age < strike_.tap + strike_.blow;
}

void PackGame::driveStrike() {
  if (!strike_.on) {
    return;
  }
  ++strike_.age;
  const PlungerWays& p = spec_.plunger;
  if (strike_.age == strike_.tap + strike_.blow) {
    pathCue(p.impactSound, 1.0F, spec_.ballStart.x);
    if (p.impactFx) {
      burst(*p.impactFx, p.restCenter);
    }
    if (strike_.autoBall) {
      // Whatever it has done meanwhile, so long as it is still in reach.
      const float reach = metres(spec_.ballRadius * 2.0F + spec_.plungerTravel);
      for (Slot& ball : slots_) {
        const b2Vec2 at = b2ToVec2(b2Body_GetPosition(ball.body));
        const float dx = at.x - metres(spec_.ballStart.x);
        const float dy = at.y - metres(spec_.ballStart.y);
        if (ball.active && !blocked(ball) && ball.hole < 0 && ball.rail < 0 && ball.level == 0 &&
            dx * dx + dy * dy < reach * reach) {
          b2Body_SetLinearVelocity(ball.body, {spec_.launchDirection.x * strike_.speed,
                                               spec_.launchDirection.y * strike_.speed});
        }
      }
      cue("launch");
    } else if (strike_.speed > 0.0F) {
      launch(strike_.speed);
    }
  }
  if (strike_.age >= strike_.tap + strike_.blow + strike_.back) {
    strike_.on = false;
  }
}

bool PackGame::onPlunger(const Slot& ball) const noexcept {
  if (!ball.active || blocked(ball) || ball.hole >= 0 || ball.rail >= 0 || ball.level != 0) {
    return false;
  }
  const b2Vec2 p = b2ToVec2(b2Body_GetPosition(ball.body));
  const b2Vec2 v = b2Body_GetLinearVelocity(ball.body);
  const float dx = p.x - metres(spec_.ballStart.x);
  const float dy = p.y - metres(spec_.ballStart.y);
  const float near = metres(spec_.ballRadius * 2.0F);
  return dx * dx + dy * dy < near * near && v.x * v.x + v.y * v.y < 0.25F;
}

float PackGame::plungerDraw() const noexcept {
  const PlungerWays& p = spec_.plunger;
  const float travel = spec_.plungerTravel;
  const auto held = [&](float pull) {
    const float units = pull * travel;
    return p.maxFollow > 0.0F ? std::min(units, p.maxFollow) : units;
  };
  if (!strike_.on) {
    // A ball served by the game itself is drawn back before the strike.
    const std::uint32_t roll = steps(static_cast<double>(spec_.serve.autoServeSeconds));
    for (const Slot& ball : slots_) {
      if (ball.active && ball.over == Over::Auto && ball.age >= roll && ball.total > roll) {
        const float u = static_cast<float>(ball.age - roll) / static_cast<float>(ball.total - roll);
        return held(spec_.serve.autoPullFrac * eased(spec_.serve.autoPullEase, u));
      }
    }
    return held(pull_);
  }
  const Strike& s = strike_;
  if (s.age < s.tap) {
    const float u = static_cast<float>(s.age) / static_cast<float>(s.tap);
    return held(std::lerp(s.from, s.pulled, eased(p.tapEase, u)));
  }
  if (s.age < s.tap + s.blow) {
    const float u = static_cast<float>(s.age - s.tap) / static_cast<float>(s.blow);
    return held(s.pulled) * (1.0F - eased(p.ease, u));
  }
  if (s.back == 0) {
    return 0.0F;
  }
  // Past its rest and back, dying away.
  const float u = static_cast<float>(s.age - s.tap - s.blow) / static_cast<float>(s.back);
  return -p.overshoot * std::exp(-4.5F * u) * std::sin(6.2831853F * p.cycles * u);
}

float PackGame::plungerShare() const noexcept {
  return spec_.plungerTravel > 0.0F
             ? std::clamp(plungerDraw() / spec_.plungerTravel, 0.0F, 1.0F)
             : 0.0F;
}

// The game's own launch, of a ball it served by itself.
void PackGame::fireAuto(std::size_t slot) {
  if (spec_.plunger.present) {
    const float pull = spec_.serve.autoLaunch ? spec_.serve.autoPullFrac : 0.0F;
    release(metres(spec_.plungerMaxSpeed * 0.9F), pull, true);
    return;
  }
  b2Body_SetLinearVelocity(slots_[slot].body,
                           {metres(spec_.launchDirection.x * spec_.plungerMaxSpeed * 0.9F),
                            metres(spec_.launchDirection.y * spec_.plungerMaxSpeed * 0.9F)});
  cue("launch");
}

void PackGame::launch(float speed) {
  for (Slot& ball : slots_) {
    const b2Vec2 p = b2ToVec2(b2Body_GetPosition(ball.body));
    const float dx = p.x - metres(spec_.ballStart.x);
    const float dy = p.y - metres(spec_.ballStart.y);
    const float near = metres(spec_.ballRadius * 2.0F + spec_.plungerTravel);
    if (ball.active && !blocked(ball) && ball.hole < 0 && ball.level == 0 &&
        dx * dx + dy * dy < near * near) {
      b2Body_SetLinearVelocity(ball.body,
                               {spec_.launchDirection.x * speed, spec_.launchDirection.y * speed});
      cue("launch", speed * unitsPerMetre_, spec_.ballStart.x);
      wellPlay(ServeWell::Launch);
      fire("launch");
    }
  }
}

void PackGame::finishGame() {
  if (!over_) {
    endGame();
  }
}

void PackGame::turnLooks() {
  for (Look& look : looks_) {
    if (look.turned < look.turnSteps) {
      ++look.turned;
      look.angle = look.from + (look.target - look.from) *
                                   eased(look.ease, static_cast<float>(look.turned) /
                                                        static_cast<float>(look.turnSteps));
    } else {
      const float most = kTurnRate * static_cast<float>(kStepSeconds);
      look.angle += std::clamp(look.target - look.angle, -most, most);
    }
    if (look.paced < look.paceSteps) {
      ++look.paced;
      look.pace = std::lerp(look.paceFrom, look.rpm,
                            eased(look.paceEase, static_cast<float>(look.paced) /
                                                     static_cast<float>(look.paceSteps)));
    } else {
      look.pace = look.rpm;
    }
    look.spin = std::fmod(look.spin + look.pace * 6.0F * static_cast<float>(kStepSeconds), 360.0F);
  }
}

void PackGame::endGame() {
  overSteps_ = 0;
  over_ = true;
  cue("gameOver");
  raiseMoment("game_over");
}

// No ball is in play and no rule hears anything: the parts come to rest, and a
// flipper pressed afresh skips what is left.
void PackGame::countOut(const InputState& input) {
  const bool skipped = (input.leftFlipper && !previous_.leftFlipper) ||
                       (input.rightFlipper && !previous_.rightFlipper);
  turnLooks();
  driveParts(InputState{});
  const float slice = static_cast<float>(kStepSeconds) / kSlices;
  for (int i = 0; i < kSlices; ++i) {
    b2World_Step(world_, slice, kSubSteps);
  }
  previous_ = input;
  if (skipped || --overSteps_ == 0) {
    endGame();
  }
}

std::string_view PackGame::status(LiveValues& values) const {
  return script_ && !over_ && !tilted_ ? script_->status(*this, values) : std::string_view();
}

void PackGame::fire(const std::string& event) { pending_.push_back(event); }

void PackGame::run(const Action& a) {
  switch (a.type) {
    case Action::Type::Score:
      award(static_cast<std::uint64_t>(a.value));
      break;
    case Action::Type::Lamp:
      setLamp(a.target, static_cast<int>(a.value));
      break;
    case Action::Type::Count:
      counts_[a.target] += a.value;
      break;
    case Action::Type::ResetCount:
      counts_[a.target] = 0;
      break;
    case Action::Type::Multiball:
      startMultiball(static_cast<int>(a.value));
      break;
    case Action::Type::BallSave:
      saveBall(static_cast<double>(a.value));
      break;
    case Action::Type::Multiplier:
      addMultiplier(static_cast<int>(a.value));
      break;
    case Action::Type::ExtraBall:
      awardExtraBall();
      break;
    case Action::Type::ResetDrops:
      for (std::size_t i = 0; i < parts_.size(); ++i) {
        if (parts_[i].down && spec_.elements[i].id.starts_with(a.target)) {
          setBallDown(i, false);
        }
      }
      break;
    case Action::Type::Play:
      played_[static_cast<std::size_t>(spec_.findSprite(a.target))] = steps_ + 1;
      break;
    case Action::Type::Raise:
      raise(a.target);
      break;
    case Action::Type::Lower:
      lower(a.target);
      break;
    case Action::Type::Sound:
      playSound(a.target);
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

void PackGame::runScript(const std::string& event) {
  if (script_ && !tilted_) {
    script_->event(*this, event);
  }
}

void PackGame::setBallDown(std::size_t element, bool down) {
  Part& part = parts_[element];
  if (part.down == down || B2_IS_NULL(part.body)) {
    part.down = down && B2_IS_NON_NULL(part.body);
    return;
  }
  part.down = down;
  if (down) {
    b2Body_Disable(part.body);
  } else {
    b2Body_Enable(part.body);
  }
}

void PackGame::setLamp(std::string_view id, int state) {
  const int found = spec_.findLamp(id);
  if (found < 0) {
    return;
  }
  const auto lamp = static_cast<std::size_t>(found);
  const bool wasOn = lamps_[lamp] != 0;
  lamps_[lamp] = static_cast<std::int8_t>(std::clamp(state, 0, 2));
  if (wasOn || state == 0) {
    return;
  }
  // lit:<prefix> happens when the last lamp of a group comes on.
  for (const Rule& rule : spec_.rules) {
    if (!rule.event.starts_with("lit:")) {
      continue;
    }
    const std::string_view prefix = std::string_view(rule.event).substr(4);
    bool all = id.starts_with(prefix);
    for (std::size_t i = 0; all && i < spec_.lamps.size(); ++i) {
      all = !spec_.lamps[i].id.starts_with(prefix) || lamps_[i] != 0;
    }
    if (all && std::ranges::find(pending_, rule.event) == pending_.end()) {
      fire(rule.event);
    }
  }
}

bool PackGame::lampOn(std::string_view id) const noexcept {
  const int found = spec_.findLamp(id);
  return found >= 0 && lamps_[static_cast<std::size_t>(found)] != 0;
}

void PackGame::say(std::string text) {
  message_ = std::move(text);
  messageSteps_ = kMessageSteps;
}

void PackGame::saveBall(double length) {
  saveSteps_ = steps(std::clamp(length, 0.0, 600.0));
}

void PackGame::startMultiball(int ballsInPlay, std::string_view detail, std::uint64_t points) {
  const int wanted = std::min(ballsInPlay, static_cast<int>(kMaxBalls));
  const int have = static_cast<int>(ballCount()) + queued_;
  setValue("balls", std::int64_t{std::max(wanted, have)});
  if (!detail.empty()) {
    raiseMoment("multiball_start:" + std::string(detail), points);
  } else if (wanted > have && !multiball_) {
    raiseMoment("multiball_start");
  }
  if (wanted > have) {
    queued_ += wanted - have;
    multiball_ = true;
  }
}

void PackGame::addMultiplier(int by) { multiplier_ = std::clamp(multiplier_ + by, 1, 10); }

void PackGame::awardExtraBall() {
  extraBalls_ = std::min(extraBalls_ + 1, 3);
  cue("extraBall");
  raiseMoment("extra_ball");
}

void PackGame::setDown(std::string_view id, bool down) {
  if (const int found = spec_.findElement(id); found >= 0) {
    setBallDown(static_cast<std::size_t>(found), down);
  }
}

bool PackGame::isDown(std::string_view id) const noexcept {
  const int found = spec_.findElement(id);
  return found >= 0 && parts_[static_cast<std::size_t>(found)].down;
}

void PackGame::setDiverted(std::string_view railId, bool diverted) {
  if (const int found = spec_.findElement(railId); found >= 0) {
    parts_[static_cast<std::size_t>(found)].diverted = diverted;
  }
}

float PackGame::kickSpeed(std::string_view id, float otherwise) const noexcept {
  const int found = spec_.findElement(id);
  if (found < 0) {
    return otherwise;
  }
  const float kick = spec_.elements[static_cast<std::size_t>(found)].kick;
  return kick > 0.0F ? kick : otherwise;
}

void PackGame::kickBalls(Vec2 at, float radius, Vec2 velocity) {
  for (Slot& ball : slots_) {
    if (!ball.active || blocked(ball) || ball.hole >= 0 || ball.rail >= 0) {
      continue;
    }
    const b2Vec2 p = b2ToVec2(b2Body_GetPosition(ball.body));
    const float dx = p.x * unitsPerMetre_ - at.x;
    const float dy = p.y * unitsPerMetre_ - at.y;
    if (dx * dx + dy * dy <= radius * radius) {
      b2Body_SetLinearVelocity(ball.body, {metres(velocity.x), metres(velocity.y)});
      cue("kicker");
    }
  }
}

void PackGame::turnSprite(std::string_view id, float degrees, Turn how) {
  const int found = spec_.findSprite(id);
  if (found < 0) {
    return;
  }
  Look& look = looks_[static_cast<std::size_t>(found)];
  if (look.target == degrees) {
    return;
  }
  look.from = look.angle;
  look.target = degrees;
  look.turned = 0;
  look.turnSteps = static_cast<std::uint32_t>(steps(static_cast<double>(how.seconds)));
  look.ease = how.ease;
}

void PackGame::spinSprite(std::string_view id, float rpm, Turn how) {
  const int found = spec_.findSprite(id);
  if (found < 0 || looks_[static_cast<std::size_t>(found)].rpm == rpm) {
    return;
  }
  Look& look = looks_[static_cast<std::size_t>(found)];
  look.paceFrom = look.pace;
  look.rpm = rpm;
  look.paced = 0;
  look.paceSteps = static_cast<std::uint32_t>(steps(static_cast<double>(how.seconds)));
  look.paceEase = how.ease;
}

void PackGame::bobSprite(std::string_view id, float units, float hertz) {
  if (const int found = spec_.findSprite(id); found >= 0) {
    looks_[static_cast<std::size_t>(found)].bob = units;
    looks_[static_cast<std::size_t>(found)].bobHertz = hertz;
  }
}

void PackGame::pulseSprite(std::string_view id, float share, float hertz) {
  if (const int found = spec_.findSprite(id); found >= 0) {
    looks_[static_cast<std::size_t>(found)].pulse = share;
    looks_[static_cast<std::size_t>(found)].pulseHertz = hertz;
  }
}

// Up and down between -1 and 1, so many times a second.
float PackGame::swing(float hertz) const noexcept {
  const double rounds = seconds() * static_cast<double>(hertz);
  return std::sin(static_cast<float>(rounds - std::floor(rounds)) * kTurn);
}

float PackGame::spriteBob(std::size_t sprite) const noexcept {
  return sprite < looks_.size() ? looks_[sprite].bob * swing(looks_[sprite].bobHertz) : 0.0F;
}

float PackGame::spritePulse(std::size_t sprite) const noexcept {
  return sprite < looks_.size() ? 1.0F + looks_[sprite].pulse * swing(looks_[sprite].pulseHertz)
                                : 1.0F;
}

void PackGame::swellSprite(std::string_view id, float size, float seconds) {
  if (const int found = spec_.findSprite(id); found >= 0) {
    Look& look = looks_[static_cast<std::size_t>(found)];
    look.size = size;
    look.swellAt = steps_ + 1;
    look.swellSteps = static_cast<std::uint32_t>(steps(static_cast<double>(seconds)));
  }
}

float PackGame::spriteSize(std::size_t sprite) const noexcept {
  if (sprite >= looks_.size() || looks_[sprite].swellAt == 0) {
    return 1.0F;
  }
  const Look& look = looks_[sprite];
  const std::uint64_t age = steps_ + 1 - look.swellAt;
  if (age >= look.swellSteps) {
    return 1.0F;
  }
  // Out and back.
  const float at = static_cast<float>(age) / static_cast<float>(look.swellSteps);
  return 1.0F + (look.size - 1.0F) * std::sin(at * std::numbers::pi_v<float>);
}

void PackGame::showFrame(std::string_view id, int frame) {
  if (const int found = spec_.findSprite(id); found >= 0) {
    looks_[static_cast<std::size_t>(found)].frame = frame;
  }
}

void PackGame::playSprite(std::string_view id) {
  if (const int found = spec_.findSprite(id); found >= 0) {
    played_[static_cast<std::size_t>(found)] = steps_ + 1;
  }
}

void PackGame::raise(std::string_view id) {
  const int found = spec_.findElement(id);
  if (found < 0 || spec_.elements[static_cast<std::size_t>(found)].kind != Element::Kind::Riser) {
    return;
  }
  Part& part = parts_[static_cast<std::size_t>(found)];
  if (part.lift == Lift::Down || part.lift == Lift::Lowering) {
    part.lift = Lift::Waiting;
  }
  // Raising one that is up starts its time again.
  part.stays = steps(static_cast<double>(spec_.elements[static_cast<std::size_t>(found)].holdSeconds));
}

void PackGame::lower(std::string_view id) {
  const int found = spec_.findElement(id);
  if (found < 0 || spec_.elements[static_cast<std::size_t>(found)].kind != Element::Kind::Riser) {
    return;
  }
  const auto i = static_cast<std::size_t>(found);
  Part& part = parts_[i];
  if (part.lift == Lift::Down || part.lift == Lift::Lowering) {
    return;
  }
  const bool moved = part.lift != Lift::Waiting || part.height > 0.0F;
  part.lift = moved ? Lift::Lowering : Lift::Down;
  if (moved) {
    // Out of the way once low enough (at once, unless the table says): a ball
    // against it then rolls on over the lid.
    if (part.height <= spec_.elements[i].solidUntil) {
      setBallDown(i, true);
    }
    cueRiser("riserDown", spec_.elements[i].id, "lower");
  }
}

bool PackGame::isRaised(std::string_view id) const noexcept {
  const int found = spec_.findElement(id);
  if (found < 0) {
    return false;
  }
  const Lift lift = parts_[static_cast<std::size_t>(found)].lift;
  return lift == Lift::Waiting || lift == Lift::Rising || lift == Lift::Up;
}

float PackGame::riserHeight(std::size_t element) const noexcept {
  return element < parts_.size() ? parts_[element].height : 0.0F;
}

// Whether a ball there would touch the riser's opening.
bool PackGame::covers(const Element& riser, Vec2 at) const noexcept {
  const std::vector<Vec2>& outline = riser.opening.empty() ? riser.points : riser.opening;
  // `radius` thickens the solid outline only, not an opening given apart.
  const float clear = spec_.ballRadius + (riser.opening.empty() ? riser.radius : 0.0F) + 2.0F;
  const auto squared = [](float x, float y) { return x * x + y * y; };
  if (outline.empty()) {
    const float reach = riser.radius + spec_.ballRadius + 2.0F;
    return squared(at.x - riser.center.x, at.y - riser.center.y) < reach * reach;
  }
  bool inside = false;
  for (std::size_t k = 0; k < outline.size(); ++k) {
    const Vec2 a = outline[k];
    const Vec2 b = outline[(k + 1) % outline.size()];
    const float dx = b.x - a.x;
    const float dy = b.y - a.y;
    const float length = dx * dx + dy * dy;
    const float t = length > 0.0F
                        ? std::clamp(((at.x - a.x) * dx + (at.y - a.y) * dy) / length, 0.0F, 1.0F)
                        : 0.0F;
    if (squared(at.x - a.x - dx * t, at.y - a.y - dy * t) < clear * clear) {
      return true;
    }
    if ((a.y > at.y) != (b.y > at.y) && at.x < a.x + dx * (at.y - a.y) / dy) {
      inside = !inside;
    }
  }
  return inside;
}

bool PackGame::ballDueOn(const Element& riser) const noexcept {
  return std::ranges::any_of(slots_, [&](const Slot& ball) {
    if (!ball.active) {
      return false;
    }
    if (ball.hole >= 0) {
      const Element& hole = spec_.elements[static_cast<std::size_t>(ball.hole)];
      return hole.toLevel.value_or(hole.level) == riser.level && covers(riser, hole.exit);
    }
    if (ball.rail >= 0) {
      // Off the far end, or, short of the crest, perhaps back out of the mouth.
      const Element& rail = spec_.elements[static_cast<std::size_t>(ball.rail)];
      const std::vector<Vec2>& path = ball.diverted ? rail.altPoints : rail.points;
      const bool mouth = riser.level == 0 && ball.along < rail.crest && covers(riser, path.front());
      if (!ball.diverted && !rail.into.empty()) {
        const Element& hole = spec_.elements[static_cast<std::size_t>(spec_.findElement(rail.into))];
        return mouth ||
               (hole.toLevel.value_or(hole.level) == riser.level && covers(riser, hole.exit));
      }
      return mouth || (riser.level == 0 && covers(riser, path.back()));
    }
    return false;
  });
}

// Whether any ball is on the riser's opening, or about to be put there.
bool PackGame::ballOver(const Element& riser) const noexcept {
  const bool resting = std::ranges::any_of(slots_, [&](const Slot& ball) {
    if (!ball.active || ball.hole >= 0 || ball.rail >= 0 || ball.level != riser.level) {
      return false;
    }
    const b2Vec2 p = b2ToVec2(b2Body_GetPosition(ball.body));
    return covers(riser, {p.x * unitsPerMetre_, p.y * unitsPerMetre_});
  });
  return resting || ballDueOn(riser);
}

void PackGame::driveRisers() {
  for (std::size_t i = 0; i < parts_.size(); ++i) {
    const Element& e = spec_.elements[i];
    if (e.kind != Element::Kind::Riser) {
      continue;
    }
    Part& part = parts_[i];
    const float by = static_cast<float>(kStepSeconds) / e.riseSeconds;
    if (part.lift == Lift::Waiting && !ballOver(e)) {
      part.lift = Lift::Rising;
      setBallDown(i, false);
      if (part.height <= 0.0F) {
        cueRiser("riserUp", e.id, "rise");
      }
    } else if (part.lift == Lift::Rising && ballDueOn(e)) {
      // A ball has since gone into a hole or onto a rail that lets it out
      // here: stand aside where it is, and go on once that ball has left.
      part.lift = Lift::Waiting;
      setBallDown(i, true);
    } else if (part.lift == Lift::Rising) {
      part.height = std::min(1.0F, part.height + by);
      if (part.height >= 1.0F) {
        part.lift = Lift::Up;
        fire("up:" + e.id);
      }
    } else if (part.lift == Lift::Up && part.stays > 0 && !multiball_ && --part.stays == 0) {
      lower(e.id);
    } else if (part.lift == Lift::Lowering) {
      part.height = std::max(0.0F, part.height - by);
      if (part.height <= e.solidUntil) {
        setBallDown(i, true);
      }
      if (part.height <= 0.0F) {
        part.lift = Lift::Down;
        fire("sunk:" + e.id);
      }
    }
  }
}

void PackGame::partRailBalls() {
  constexpr float kBounce = 0.3F;  // A ball's own, as on the deck.
  const float apart = spec_.ballRadius * 2.0F;
  for (std::size_t i = 0; i < slots_.size(); ++i) {
    for (std::size_t j = i + 1; j < slots_.size(); ++j) {
      Slot& a = slots_[i];
      Slot& b = slots_[j];
      if (!a.active || !b.active || a.rail < 0 || a.rail != b.rail || a.diverted != b.diverted ||
          std::abs(a.along - b.along) >= apart) {
        continue;
      }
      Slot& behind = a.along < b.along ? a : b;
      Slot& ahead = &behind == &a ? b : a;
      // Only the one behind is moved, so no crossing ahead is skipped.
      behind.along = std::max(0.0F, ahead.along - apart);
      if (behind.speed > ahead.speed) {
        const float first = behind.speed;
        behind.speed = 0.5F * ((1.0F - kBounce) * first + (1.0F + kBounce) * ahead.speed);
        ahead.speed = 0.5F * ((1.0F + kBounce) * first + (1.0F - kBounce) * ahead.speed);
      }
      const Element& e = spec_.elements[static_cast<std::size_t>(behind.rail)];
      const PathPoint here =
          along(behind.diverted ? e.altPoints : e.points, behind.along);
      b2Body_SetTransform(behind.body, b2ToPos(b2Vec2{metres(here.at.x), metres(here.at.y)}),
                          b2Rot{1.0F, 0.0F});
    }
  }
}

void PackGame::driveRails() {
  const float dt = static_cast<float>(kStepSeconds);
  for (std::size_t slot = 0; slot < slots_.size(); ++slot) {
    Slot& ball = slots_[slot];
    if (!ball.active || ball.rail < 0) {
      continue;
    }
    const auto index = static_cast<std::size_t>(ball.rail);
    const Element& e = spec_.elements[index];
    const std::vector<Vec2>& path = ball.diverted ? e.altPoints : e.points;
    ball.speed += ball.along < e.crest ? -e.climb * dt : e.climb * dt;
    if (ball.along >= e.crest) {
      ball.speed = std::max(ball.speed, kRailLeast);
    }
    ball.speed = std::clamp(ball.speed, -e.maxSpeed, e.maxSpeed);
    const float was = ball.along;
    ball.along += ball.speed * dt;
    ball.reached = std::max(ball.reached, ball.along);
    // Where a ramp runs on into its wire.
    const bool runsOn = !ball.diverted && !e.join.empty();
    if (runsOn && was < e.joinAt && ball.along >= e.joinAt && !tilted_) {
      fire("rail:" + e.id);
    }
    if (runsOn && e.joinOver.present && e.joinTo > e.joinAt && ball.along > was &&
        ball.along >= e.joinAt && was < e.joinTo) {
      const float span = e.joinTo - e.joinAt;
      const PathPoint now = along(path, ball.along);
      pathEvents(e.joinOver.events, was < e.joinAt ? -1.0F : (was - e.joinAt) / span,
                 std::min(1.0F, (ball.along - e.joinAt) / span), now.at);
    }
    if (!ball.diverted && !e.into.empty() && e.endOver.present && ball.over != Over::Into) {
      // The hand-over is of the last stretch, into the hole.
      const Vec2 a = path[path.size() - 2];
      const Vec2 b = path.back();
      const float last = lengthOf(path) - std::sqrt((b.x - a.x) * (b.x - a.x) +
                                                    (b.y - a.y) * (b.y - a.y));
      if (was < last && ball.along >= last) {
        overInto(ball, index);
      }
    }
    const PathPoint here = along(path, ball.along);
    const bool back = ball.along <= 0.0F && ball.speed < 0.0F;
    if (!back && !here.past) {
      b2Body_SetTransform(ball.body, b2ToPos(b2Vec2{metres(here.at.x), metres(here.at.y)}),
                          b2Rot{1.0F, 0.0F});
      continue;
    }
    if (!back && !ball.diverted && !e.into.empty()) {
      // The far end is in a hole, which has the ball from here.
      const auto hole = static_cast<std::size_t>(spec_.findElement(e.into));
      const float arrived = std::abs(ball.speed);
      ball.rail = -1;
      ball.level = spec_.elements[hole].level;
      setLevelFilter(ball.shape, ball.level);
      ball.inside.assign(spec_.elements.size(), false);
      ball.inside[hole] = true;
      if (!tilted_) {
        fire("rail:" + e.id);
      }
      // Too short a last stretch to have begun on the way: it begins now.
      if (e.endOver.present && ball.over != Over::Into) {
        ball.speed = arrived;
        overInto(ball, index);
      }
      holdBall(slot, hole, arrived, true);
      // Off a rail it was going the rail's way, whatever its body says.
      ball.flight = {here.heading.x * arrived, here.heading.y * arrived};
      continue;
    }
    // Off one end or the other, rolling on the way it was going.
    const PathPoint end = back ? along(path, 0.0F) : here;
    const float speed = ball.speed;
    const bool diverted = ball.diverted;
    // The rest of this step's way is not lost: the ball runs on by it.
    const float most = std::abs(speed) * dt;
    const float rest = std::clamp(back ? ball.along : ball.along - lengthOf(path), -most, most);
    placeBall(slot, {end.at.x + end.heading.x * rest, end.at.y + end.heading.y * rest},
              {end.heading.x * speed, end.heading.y * speed}, 0);
    ball.inside[index] = true;
    if (!back && !diverted) {
      overDeck(ball, index, std::abs(speed));
    } else if (back && e.rollback.present) {
      ball.back = static_cast<int>(index);
    }
    if (!back && !tilted_) {
      fire("rail:" + (runsOn ? e.join : e.id));
    } else if (back) {
      rolledBack(index, ball.reached / (runsOn ? e.joinAt : lengthOf(path)));
    }
  }
}

// A ball is off a ramp the way it came, having been `part` of the way up it.
// The design says how far is worth telling, and how often (rampRollback).
void PackGame::rolledBack(std::size_t rail, float part) {
  const Json& told = rule("rampRollback");
  if (tilted_ || !told.isObject() || parts_[rail].cooldown > 0 ||
      part < static_cast<float>(told["minAlongFrac"].number(0.2))) {
    return;
  }
  parts_[rail].cooldown = steps(std::clamp(told["cooldownSec"].number(0.8), 0.0, 60.0));
  fire("back:" + spec_.elements[rail].id);
}

void PackGame::driveCaptives() {
  // A one-way wall is there only for a ball that has got past it.
  std::uint64_t gateBit = kFirstGateBit;
  for (const Element& e : spec_.elements) {
    if (e.kind != Element::Kind::OneWay) {
      continue;
    }
    for (Slot& ball : slots_) {
      if (!ball.active || ball.hole >= 0 || ball.rail >= 0 || ball.level != e.level) {
        continue;
      }
      const b2Vec2 p = b2ToVec2(b2Body_GetPosition(ball.body));
      const float side = (p.x * unitsPerMetre_ - e.points[0].x) * e.pass.x +
                         (p.y * unitsPerMetre_ - e.points[0].y) * e.pass.y;
      b2Filter filter = b2Shape_GetFilter(ball.shape);
      const std::uint64_t before = filter.maskBits;
      if (side > spec_.ballRadius) {
        filter.maskBits |= gateBit;
      } else if (side < 0.0F) {
        filter.maskBits &= ~gateBit;
      }
      if (filter.maskBits != before) {
        b2Shape_SetFilter(ball.shape, filter);
      }
    }
    gateBit <<= 1U;
  }
  for (std::size_t i = 0; i < parts_.size(); ++i) {
    Part& part = parts_[i];
    if (spec_.elements[i].kind != Element::Kind::Spinner || part.spinSpeed <= 0.0F) {
      continue;
    }
    part.spin += part.spinSpeed * static_cast<float>(kStepSeconds);
    part.spinSpeed = part.spinSpeed * kSpinDecay;
    if (part.spinSpeed < 2.0F) {
      part.spinSpeed = 0.0F;
      part.climb = 0;
    }
    for (const int turns = static_cast<int>(part.spin / kTurn); part.turns < turns;) {
      ++part.turns;
      const Presentation& look = spec_.presentation;
      const float climbed =
          std::min(look.spinnerHighest, look.spinnerClimb * static_cast<float>(part.climb++));
      cue("spinner", spec_.elements[i].id, part.spinSpeed * 14.0F, std::exp2(climbed / 12.0F));
      if (!tilted_) {
        fire("spin:" + spec_.elements[i].id);
      }
    }
  }
}

// A ball that has come to rest somewhere it cannot leave is shaken loose, as
// a machine's ball search would, and in the end brought back to the plunger.
void PackGame::searchForStuckBalls(const InputState& input) {
  const bool held = input.leftFlipper || input.rightFlipper;
  for (std::size_t slot = 0; slot < slots_.size(); ++slot) {
    Slot& ball = slots_[slot];
    if (!ball.active || blocked(ball) || ball.hole >= 0 || ball.rail >= 0) {
      continue;
    }
    const b2Vec2 p = b2ToVec2(b2Body_GetPosition(ball.body));
    const Vec2 at{p.x * unitsPerMetre_, p.y * unitsPerMetre_};
    const float dx = at.x - ball.rested.x;
    const float dy = at.y - ball.rested.y;
    const float sx = at.x - spec_.ballStart.x;
    const float sy = at.y - spec_.ballStart.y;
    const float reach = spec_.ballRadius * 2.0F + spec_.plungerTravel;
    // Waiting on the plunger, or caught on a raised flipper, is not stuck.
    if (held || sx * sx + sy * sy < reach * reach ||
        dx * dx + dy * dy > spec_.ballRadius * spec_.ballRadius) {
      ball.rested = at;
      ball.still = 0;
      continue;
    }
    if (++ball.still < kStuckSteps) {
      continue;
    }
    ball.still = 0;
    // The count runs on while it keeps coming to rest in the same trap.
    const float tx = at.x - ball.trap.x;
    const float ty = at.y - ball.trap.y;
    if (tx * tx + ty * ty > 36.0F * spec_.ballRadius * spec_.ballRadius) {
      ball.searches = 0;
      ball.trap = at;
    }
    if (++ball.searches > 3) {
      ball.searches = 0;
      placeBall(slot, spec_.ballStart, {}, 0);
    } else {
      const float side = ball.searches % 2 == 0 ? -1.6F : 1.6F;
      b2Body_SetLinearVelocity(ball.body, {side, -2.6F});
      cue("nudge");
    }
  }
}

void PackGame::driveParts(const InputState& input) {
  const float dt = static_cast<float>(kStepSeconds);
  const bool left = input.leftFlipper && !tilted_;
  const bool right = input.rightFlipper && !tilted_;
  if ((left && !previous_.leftFlipper) || (right && !previous_.rightFlipper)) {
    // The pressed flippers' own sounds, or one plain click if none has one.
    bool own = false;
    for (const Element& e : spec_.elements) {
      if (e.kind == Element::Kind::Flipper &&
          (e.rightSide ? right && !previous_.rightFlipper : left && !previous_.leftFlipper) &&
          std::ranges::any_of(spec_.sounds,
                              [&e](const SoundFile& s) { return !s.music && s.name == e.id; })) {
        own = true;
        cue("flipper", e.id);
      }
    }
    if (!own) {
      cue("flipper");
    }
  }
  if (left && !previous_.leftFlipper) {
    fire("flip:left");
  }
  if (right && !previous_.rightFlipper) {
    fire("flip:right");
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
      // Read every step, so a press may grow stronger or weaker mid-swing.
      float speed = e.returnSpeed > 0.0F ? e.returnSpeed : kFlipperDown;
      if (held) {
        const float strength = e.rightSide ? input.rightStrength : input.leftStrength;
        const float share = strength > 0.0F ? std::min(strength, 1.0F) : 0.0F;
        speed = e.upSpeedMax > 0.0F
                    ? std::lerp(e.upSpeedMin, e.upSpeedMax, std::pow(share, e.upSpeedExponent))
                    : kFlipperUp;
      }
      const float most = speed * dt;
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

  // The plunger: draw while held, launch on release. It works on a tilted
  // table too: a ball still on it has to leave, to drain and end the tilt.
  const bool busy = striking();
  if (input.plunger && !busy) {
    const float was = pull_;
    pull_ = std::min(1.0F, pull_ + dt);
    const PlungerWays& p = spec_.plunger;
    for (std::size_t i = 0; i < p.ticks.size(); ++i) {
      if (was < p.ticks[i] && pull_ >= p.ticks[i]) {
        const std::size_t before = sounds_.size();
        pathCue(p.tickSound, p.tickGain, spec_.ballStart.x);
        if (sounds_.size() > before) {
          cuesAt_.back().rate = p.tickPitch + p.tickStep * static_cast<float>(i);
        }
      }
    }
  } else {
    if (!busy && previous_.plunger && pull_ > 0.0F && ballAwaitingLaunch()) {
      const float speed = metres(spec_.plungerMinSpeed +
                                 (spec_.plungerMaxSpeed - spec_.plungerMinSpeed) * pull_);
      // A launch that rolls back has used none of the ball save.
      if (saveSteps_ > 0) {
        saveSteps_ = std::max(saveSteps_, steps(static_cast<double>(spec_.ballSaveSeconds)));
      }
      // Let go while the ball is still rolling in: it is launched when there.
      if (std::ranges::any_of(slots_,
                              [](const Slot& b) { return b.active && b.over == Over::Serve; })) {
        pending_speed_ = speed;
        pendingPull_ = pull_;
      } else {
        release(speed, pull_, false);
      }
    }
    pull_ = 0.0F;
  }

  // Nudges, and the tilt that punishes too many of them.
  const bool nudged = (input.nudgeLeft && !previous_.nudgeLeft) ||
                      (input.nudgeRight && !previous_.nudgeRight) ||
                      (input.nudgeUp && !previous_.nudgeUp);
  if (nudged && !tilted_) {
    // A new ball that has not left the launcher cannot be tilted away.
    const bool fresh = unplayed_ && queued_ == 0 && ballCount() == 1 &&
                       std::ranges::any_of(slots_, [this](const Slot& b) { return inLane(b); });
    const float side = input.nudgeLeft ? 1.3F : input.nudgeRight ? -1.3F : 0.0F;
    const float up = input.nudgeUp ? -1.7F : 0.0F;
    for (Slot& ball : slots_) {
      if (ball.active && !blocked(ball) && ball.hole < 0 && ball.rail < 0) {
        const b2Vec2 v = b2Body_GetLinearVelocity(ball.body);
        b2Body_SetLinearVelocity(ball.body, {v.x + side, v.y + up});
      }
    }
    cue("nudge");
    raiseMoment("nudge");
    // Each nudge costs five seconds of the allowance.
    warnings_ += fresh ? 0 : 1;
    if (warnings_ > kTiltWarnings) {
      tilted_ = true;
      saveSteps_ = 0;
      if (script_) {
        script_->event(*this, "tilt");
      }
      message_ = "TILT";
      messageSteps_ = kMessageSteps;
      cue("tilt");
      raiseMoment("tilt");
      takeBack();
    } else if (!fresh) {
      raiseMoment(warnings_ == 1 ? "tilt:warn_1" : "tilt:warn_2");
    }
  }
  if (warnings_ > 0 && !tilted_ &&
      steps_ % steps(static_cast<double>(spec_.tiltDecaySeconds)) == 0) {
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
      if (e.kind == Element::Kind::Flipper) {
        // The step is solved: this is the speed it leaves with.
        flipperHit_ = std::max(flipperHit_,
                               lengthOf(b2Body_GetLinearVelocity(slot->body)) * unitsPerMetre_);
        if (script_ && script_->hearsTouches() && !tilted_) {
          fire("touch:" + e.id);
        }
        continue;
      }
      if (part.cooldown > 0 || part.down || tilted_) {
        continue;
      }
      // A riser still coming up is solid, but only one that is up is struck.
      if (e.kind == Element::Kind::Riser && part.lift != Lift::Up) {
        continue;
      }
      // Where a point of the part stands now: a moving part's body carries it
      // from where the table file puts it.
      const auto now = [this, &part](Vec2 v) {
        return b2ToVec2(b2Body_GetWorldPoint(part.body, {metres(v.x), metres(v.y)}));
      };
      if (e.kind == Element::Kind::Kicker) {
        // A slingshot needs to be struck: a ball leaning on one stays put.
        const b2Vec2 from = now(e.points[0]);
        const b2Vec2 along = b2Sub(now(e.points[1]), from);
        const b2Vec2 face{-along.y, along.x};
        const float length = lengthOf(face);
        const float into = std::abs(slot->was.x * face.x + slot->was.y * face.y);
        // Nor do its ends, where the rubber turns over a post.
        const b2Vec2 off = b2Sub(b2ToVec2(b2Body_GetPosition(slot->body)), from);
        const float where =
            length <= 0.0F ? 0.0F : b2Dot(off, along) / (length * length);
        if (into < kKickerSpeed * length || where < 0.1F || where > 0.9F) {
          continue;
        }
      }
      if (e.kind == Element::Kind::Post && e.minRebound > 0.0F) {
        // Off the post no slower than the table says.
        const b2Vec2 p = b2Body_GetPosition(slot->body);
        b2Vec2 away{p.x - metres(e.center.x), p.y - metres(e.center.y)};
        const float length = lengthOf(away);
        if (length > 0.0F) {
          away = {away.x / length, away.y / length};
          const b2Vec2 v = b2Body_GetLinearVelocity(slot->body);
          const float more = metres(e.minRebound) - b2Dot(v, away);
          if (more > 0.0F) {
            b2Body_SetLinearVelocity(slot->body, {v.x + away.x * more, v.y + away.y * more});
          }
        }
      }
      part.cooldown = kCooldown;
      part.struck = steps_ + 1;
      const float strike = std::sqrt(slot->was.x * slot->was.x + slot->was.y * slot->was.y);
      const bool throws = e.kind == Element::Kind::Bumper || e.kind == Element::Kind::Kicker ||
                          (e.kind == Element::Kind::Riser && e.kick > 0.0F);
      if (throws) {
        const b2Vec2 p = b2ToVec2(b2Body_GetPosition(slot->body));
        b2Vec2 away{};
        if (e.kind == Element::Kind::Bumper) {
          away = b2Sub(p, now(e.center));
        } else if (e.kind == Element::Kind::Riser) {
          // From its middle: the centre of a circle, or of an outline's points.
          Vec2 middle = e.center;
          if (!e.points.empty()) {
            middle = {};
            for (const Vec2 q : e.points) {
              middle = {middle.x + q.x, middle.y + q.y};
            }
            const auto count = static_cast<float>(e.points.size());
            middle = {middle.x / count, middle.y / count};
          }
          away = b2Sub(p, now(middle));
        } else {
          // Across the kicker's face, towards the ball's side.
          const b2Vec2 from = now(e.points[0]);
          const b2Vec2 along = b2Sub(now(e.points[1]), from);
          away = {-along.y, along.x};
          if (b2Dot(away, b2Sub(p, from)) < 0.0F) {
            away = {-away.x, -away.y};
          }
        }
        if (e.kind != Element::Kind::Kicker) {
          // A real bumper never throws quite straight: without this a ball can
          // bounce between one and a lane above it for ever.
          const float lean = static_cast<float>(static_cast<int>(steps_ % 7U) - 3) * 0.06F;
          away = {away.x - away.y * lean, away.y + away.x * lean};
        }
        const float length = lengthOf(away);
        if (length > 0.0F) {
          const float speed = metres(e.kick);
          b2Body_SetLinearVelocity(slot->body, {away.x / length * speed, away.y / length * speed});
        }
        if (e.kind != Element::Kind::Riser) {
          cue(e.kind == Element::Kind::Bumper ? "bumper" : "kicker", e.id, strike);
        }
      } else if (e.kind == Element::Kind::Target || e.kind == Element::Kind::Drop ||
                 e.kind == Element::Kind::Captive) {
        cue("target", e.id, strike);
      }
      if (e.kind == Element::Kind::Riser && (throws || hasSound(e.id + ":hit"))) {
        cueRiser("bumper", e.id, "hit", strike);
      }
      if (!e.id.empty()) {
        fire("hit:" + e.id);
      }
      if (e.kind == Element::Kind::Drop) {
        setBallDown(index, true);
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
    if (!ball.active || blocked(ball) || ball.rail >= 0) {
      continue;
    }
    if (ball.hole >= 0) {
      const Element& hole = spec_.elements[static_cast<std::size_t>(ball.hole)];
      if (ball.held > 0) {
        // A lift does not begin toward a ball that is in the way.
        const HoldPlan now = holdPlan(ball);
        if (now.eject > 0 && ball.held == now.eject + 1 &&
            mustWait(static_cast<std::size_t>(ball.hole))) {
          continue;
        }
        --ball.held;
        holdEvents(ball, holdPlan(ball).total - std::min(ball.held, holdPlan(ball).total));
        continue;
      }
      const auto from = static_cast<std::size_t>(ball.hole);
      if (mustWait(from)) {
        continue;
      }
      const HoldPlan plan = holdPlan(ball);
      const int level = hole.toLevel.value_or(hole.level);
      const std::vector<bool> inside = ball.inside;
      placeBall(slot, hole.exit, hole.exitVelocity, level);
      // Still over the hole it came from: not taken again until it leaves.
      ball.inside = inside;
      released(ball, from, plan.arrival, plan.eject > 0);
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
      if (e.kind == Element::Kind::Rail) {
        const float dx = at.x - e.center.x;
        const float dy = at.y - e.center.y;
        const bool inside = e.level == ball.level && dx * dx + dy * dy <= e.radius * e.radius;
        if (!inside) {
          ball.inside[i] = false;
          continue;
        }
        const bool diverted = parts_[i].diverted && !e.altPoints.empty();
        const Vec2 heading = along(diverted ? e.altPoints : e.points, 0.0F).heading;
        const b2Vec2 v = b2Body_GetLinearVelocity(ball.body);
        const float speed = (v.x * heading.x + v.y * heading.y) * unitsPerMetre_;
        // Taken only by a ball arriving up it, and only once until it leaves.
        if (ball.inside[i] || speed < std::max(1.0F, e.minSpeed)) {
          continue;
        }
        ball.inside[i] = true;
        ball.over = Over::None;
        ball.back = -1;
        ball.rail = static_cast<int>(i);
        ball.diverted = diverted;
        ball.along = ball.reached = 0.0F;
        ball.speed = std::min(speed, e.maxSpeed);
        ball.level = 1;
        b2Body_SetLinearVelocity(ball.body, {0.0F, 0.0F});
        b2Body_Disable(ball.body);
        cue("rail", e.id, speed);
        if (!tilted_) {
          fire("enter:" + e.id);
        }
        break;
      }
      if (e.kind == Element::Kind::Spinner) {
        const float dx = at.x - e.center.x;
        const float dy = at.y - e.center.y;
        const bool inside = e.level == ball.level && dx * dx + dy * dy <= e.radius * e.radius;
        if (inside && !ball.inside[i]) {
          const float speed = lengthOf(b2Body_GetLinearVelocity(ball.body)) * unitsPerMetre_;
          parts_[i].spinSpeed = std::min(60.0F, speed / 14.0F);
          // Only a shot going up the table counts as made.
          if (b2Body_GetLinearVelocity(ball.body).y < 0.0F && !tilted_) {
            fire("enter:" + e.id);
          }
        }
        ball.inside[i] = inside;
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
      const float arrived = lengthOf(b2Body_GetLinearVelocity(ball.body)) * unitsPerMetre_;
      if (e.kind == Element::Kind::Hole) {
        holdBall(slot, i, arrived);
        break;
      }
      parts_[i].struck = steps_ + 1;
      if (!tilted_) {
        fire("enter:" + e.id);
      }
      cue("sensor", e.id, arrived);
      if (e.toLevel) {
        ball.level = *e.toLevel;
        setLevelFilter(ball.shape, ball.level);
      }
    }
    if (lost) {
      const bool saved = saveSteps_ > 0 && !tilted_;
      // A ball over the drain is seen rolling into it; one gone from the
      // table altogether is not.
      if (spec_.drainOver.present && std::isfinite(at.x) && std::isfinite(at.y) &&
          at.y < spec_.height * 2.0F) {
        ball.from = at;
        const b2Vec2 v = b2Body_GetLinearVelocity(ball.body);
        ball.flight = {v.x * unitsPerMetre_, v.y * unitsPerMetre_};
        ball.saved = saved;
        ball.back = -1;
        b2Body_SetLinearVelocity(ball.body, {0.0F, 0.0F});
        b2Body_Disable(ball.body);
        startOver(ball, Over::Drain, -1, drainSteps(at, ball.flight));
      } else {
        drain(slot, saved);
      }
    }
  }
}

void PackGame::holdBall(std::size_t slot, std::size_t hole, float arrived, bool fromRamp) {
  Slot& ball = slots_[slot];
  const Element& e = spec_.elements[hole];
  parts_[hole].struck = steps_ + 1;
  if (!tilted_) {
    fire("enter:" + e.id);
  }
  // Where and how it was caught, for the way in. It came over the deck unless
  // a ramp brought it, or it is above the deck's reach.
  Ball before{};
  view(ball, before);
  ball.deck = !fromRamp && before.z <= kDeckHeight;
  const b2Vec2 p = b2ToVec2(b2Body_GetPosition(ball.body));
  const b2Vec2 v = b2Body_GetLinearVelocity(ball.body);
  ball.from = {p.x * unitsPerMetre_, p.y * unitsPerMetre_};
  ball.flight = {v.x * unitsPerMetre_, v.y * unitsPerMetre_};
  ball.ramped = ball.over == Over::Into;
  if (ball.over != Over::Into || !e.handling.dedupeWithRamp) {
    ball.over = Over::None;
  }
  ball.back = -1;
  ball.hole = static_cast<int>(hole);
  ball.held = steps(static_cast<double>(e.holdSeconds));
  holdEvents(ball, 0);
  b2Body_SetLinearVelocity(ball.body, {0.0F, 0.0F});
  b2Body_SetTransform(ball.body, b2ToPos(b2Vec2{metres(e.center.x), metres(e.center.y)}),
                      b2Rot{1.0F, 0.0F});
  b2Body_Disable(ball.body);
  cue("holeIn", e.id, arrived);
}

void PackGame::drain(std::size_t slot, bool saved) {
  b2Body_Disable(slots_[slot].body);
  slots_[slot].active = false;
  slots_[slot].over = Over::None;
  if (saved) {
    ++queued_;
    if (spec_.serve.present) {
      serveWait_ = std::max(serveWait_, steps(static_cast<double>(spec_.serve.delaySeconds)));
    }
    message_ = "BALL SAVED";
    messageSteps_ = kMessageSteps;
    cue("ballSaved");
    raiseMoment("ball_save");
    return;
  }
  cue("drain");
  if (ballCount() > 0 || queued_ > 0) {
    return;  // Others play on.
  }
  endBall(slot);
}

// The last ball is gone: the bonus, then the next ball or the end of the game.
void PackGame::endBall(std::size_t slot) {
  fire("drain");
  drainedBall_ = ball_;
  multiball_ = false;
  tilted_ = false;
  warnings_ = 0;
  multiplier_ = 1;
  if (extraBalls_ > 0) {
    --extraBalls_;
    message_ = "SHOOT AGAIN";
    messageSteps_ = kMessageSteps;
    raiseMoment("shoot_again");
  } else if (ball_ >= spec_.balls) {
    lastBall_ = true;
    saveSteps_ = 0;
    return;
  } else {
    ++ball_;
  }
  serveInto(slot, true, false);
  unplayed_ = true;
  saveSteps_ = steps(static_cast<double>(spec_.ballSaveSeconds));
  fire("ball");
}

// Whether a ball is in the shooter lane, or on its way into it.
bool PackGame::inLane(const Slot& ball) const noexcept {
  if (ball.active && (ball.over == Over::Serve || ball.over == Over::Auto)) {
    return true;
  }
  if (!ball.active || blocked(ball) || ball.hole >= 0 || ball.rail >= 0 || ball.level != 0) {
    return false;
  }
  const b2Vec2 p = b2ToVec2(b2Body_GetPosition(ball.body));
  return std::abs(p.x * unitsPerMetre_ - spec_.ballStart.x) < 2.0F * spec_.ballRadius;
}

// A tilt ends the ball save at once: a saved ball on its way down the drain,
// waiting, on its way to the launcher or on it is lost, as is an extra ball
// that has not been sent yet.
void PackGame::takeBack() {
  bool taken = queued_ > 0;
  queued_ = 0;
  serveWait_ = 0;
  bool draining = false;
  for (Slot& ball : slots_) {
    if (ball.active && ball.over == Over::Drain) {
      ball.saved = false;
      draining = true;
    } else if (ball.active && (ball.over == Over::Serve || ball.over == Over::Auto ||
                               onPlunger(ball))) {
      b2Body_Disable(ball.body);
      ball.active = false;
      ball.over = Over::None;
      pending_speed_ = 0.0F;
      strike_ = {};
      taken = true;
    }
  }
  // With nothing left in play the ball ends here; one still rolling down the
  // drain ends it when it gets there.
  if (taken && !draining && ballCount() == 0) {
    endBall(0);
  }
}

}  // namespace pinball::pack
