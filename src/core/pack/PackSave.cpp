// A game in progress, to bytes and back (docs/TABLES.md, "Saved games").
#include <box2d/box2d.h>

#include <algorithm>

#include "core/pack/Archive.hpp"
#include "core/pack/PackGame.hpp"
#include "core/pack/TableScript.hpp"

namespace pinball::pack {

namespace {

// Raise when anything written here or by a script changes.
constexpr std::uint32_t kFormat = 5;
constexpr std::uint32_t kMagic = 0x4B50424DU;  // "MBPK"
constexpr std::size_t kChecksumBytes = 8;

std::uint64_t hashed(std::span<const std::uint8_t> bytes) noexcept {
  std::uint64_t hash = 0xCBF29CE484222325ULL;  // FNV-1a.
  for (const std::uint8_t byte : bytes) {
    hash = (hash ^ byte) * 0x100000001B3ULL;
  }
  return hash;
}

// What of the table a saved game depends on: a game is resumed only on the
// table it was saved on.
std::uint64_t fingerprint(TableSpec spec) {
  Archive a;
  a(spec.id);
  a(spec.script);
  a(spec.width);
  a(spec.height);
  a(spec.ballRadius);
  for (Element& e : spec.elements) {
    a(e.kind);
    a(e.id);
    a(e.level);
    a(e.center.x);
    a(e.center.y);
    a(e.radius);
    for (Vec2& p : e.points) {
      a(p.x);
      a(p.y);
    }
  }
  for (Lamp& lamp : spec.lamps) {
    a(lamp.id);
  }
  for (Sprite& sprite : spec.sprites) {
    a(sprite.id);
  }
  // Only where there are songs in tracks: other tables' saves stand.
  for (SoundFile& sound : spec.sounds) {
    for (Stem& stem : sound.stems) {
      a(sound.name);
      a(stem.name);
    }
  }
  return hashed(a.bytes());
}

// Where a body is and how it moves. A part or ball out of play stays out.
void body(Archive& a, b2BodyId id) {
  bool enabled = b2Body_IsEnabled(id);
  b2Vec2 position = b2ToVec2(b2Body_GetPosition(id));
  b2Rot turn = b2Body_GetRotation(id);
  b2Vec2 velocity = b2Body_GetLinearVelocity(id);
  float spin = b2Body_GetAngularVelocity(id);
  a(enabled);
  a(position.x);
  a(position.y);
  a(turn.c);
  a(turn.s);
  a(velocity.x);
  a(velocity.y);
  a(spin);
  if (!a.reading() || !a.ok()) {
    return;
  }
  if (!b2IsNormalizedRot(turn)) {
    a.fail();
    return;
  }
  b2Body_Enable(id);
  b2Body_SetTransform(id, b2ToPos(position), turn);
  if (b2Body_GetType(id) != b2_staticBody) {
    b2Body_SetLinearVelocity(id, velocity);
    b2Body_SetAngularVelocity(id, spin);
  }
  if (!enabled) {
    b2Body_Disable(id);
  }
}

}  // namespace

void PackGame::archive(Archive& a) {
  for (Slot& ball : slots_) {
    a(ball.active);
    a(ball.level);
    a(ball.hole);
    a(ball.held);
    a.fixed(ball.inside);
    a(ball.was.x);
    a(ball.was.y);
    a(ball.rested.x);
    a(ball.rested.y);
    a(ball.still);
    a(ball.searches);
    a(ball.trap.x);
    a(ball.trap.y);
    a(ball.rail);
    a(ball.diverted);
    a(ball.along);
    a(ball.speed);
    a(ball.reached);
    body(a, ball.body);
    std::uint64_t mask = b2Shape_GetFilter(ball.shape).maskBits;
    a(mask);
    if (a.reading() && a.ok()) {
      b2Filter filter = b2Shape_GetFilter(ball.shape);
      filter.maskBits = mask;
      b2Shape_SetFilter(ball.shape, filter);
    }
    const int elements = static_cast<int>(spec_.elements.size());
    if (ball.level < 0 || ball.level > 1 || ball.hole < -1 || ball.hole >= elements ||
        ball.rail < -1 || ball.rail >= elements) {
      a.fail();
    }
    if (!a.ok()) {
      return;
    }
  }
  for (Part& part : parts_) {
    a(part.lift);
    a(part.height);
    a(part.stays);
    a(part.down);
    a(part.angle);
    a(part.cooldown);
    a(part.struck);
    a(part.diverted);
    a(part.spin);
    a(part.spinSpeed);
    a(part.turns);
    if (B2_IS_NON_NULL(part.body)) {
      body(a, part.body);
    }
    if (part.lift > Lift::Lowering || !a.ok()) {
      a.fail();
      return;
    }
  }
  for (Look& look : looks_) {
    a(look.angle);
    a(look.target);
    a(look.spin);
    a(look.rpm);
    a(look.frame);
    if (a.reading()) {
      look.turned = look.turnSteps = 0;
      look.paced = look.paceSteps = 0;
    }
    if (look.frame < -1) {
      a.fail();
    }
  }
  a.fixed(lamps_);
  a.fixed(played_);

  std::vector<std::pair<std::string, std::int64_t>> counts(counts_.begin(), counts_.end());
  counts.resize(a.size(counts.size(), 4096));
  for (auto& [name, count] : counts) {
    a(name);
    a(count);
  }
  pending_.resize(a.size(pending_.size(), 4096));
  for (std::string& event : pending_) {
    a(event);
  }
  if (a.reading()) {
    counts_ = {counts.begin(), counts.end()};
  }

  a(music_);
  // Nothing on a table with no song in tracks. A restored song starts from
  // its beginning with these already in force.
  for (TrackSet& track : tracks_) {
    a(track.on);
  }
  a(message_);
  a(previous_.leftFlipper);
  a(previous_.rightFlipper);
  a(previous_.plunger);
  a(previous_.nudgeLeft);
  a(previous_.nudgeRight);
  a(previous_.nudgeUp);
  a(previous_.newGame);
  a(steps_);
  a(score_);
  a(saveSteps_);
  a(overSteps_);
  a(messageSteps_);
  a(pull_);
  a(ball_);
  a(extraBalls_);
  a(multiplier_);
  a(queued_);
  a(serveWait_);
  a(warnings_);
  a(multiball_);
  a(tilted_);
  a(over_);
  if (script_) {
    script_->archive(a);
  }
  // Hand-overs under way, on a table that has any. A game saved before the
  // table had them ends here, and begins with none.
  if (!spec_.pathState) {
    return;
  }
  if (a.reading() && a.finished()) {
    for (Slot& ball : slots_) {
      ball.over = Over::None;  // Not one the new game had begun.
      ball.subway = false;
      ball.back = -1;
    }
    for (Part& part : parts_) {
      part.lastOut = 0;
    }
    pending_speed_ = 0.0F;
    strike_ = {};
    return;
  }
  const int elements = static_cast<int>(spec_.elements.size());
  for (Slot& ball : slots_) {
    a(ball.over);
    a(ball.element);
    a(ball.age);
    a(ball.total);
    a(ball.delay);
    a(ball.from.x);
    a(ball.from.y);
    a(ball.flight.x);
    a(ball.flight.y);
    a(ball.ramped);
    a(ball.deck);
    a(ball.lead);
    a(ball.subway);
    a(ball.saved);
    a(ball.back);
    if (!a.ok()) {
      return;
    }
    const auto kind = [&](int element, Element::Kind wanted) {
      return element >= 0 && element < elements &&
             spec_.elements[static_cast<std::size_t>(element)].kind == wanted;
    };
    const bool rail = ball.over == Over::Deck || ball.over == Over::Into;
    const bool hole = ball.over == Over::Eject || ball.over == Over::Arrival;
    if (ball.over > Over::Auto || (rail && !kind(ball.element, Element::Kind::Rail)) ||
        (hole && !kind(ball.element, Element::Kind::Hole)) ||
        (ball.back != -1 && !kind(ball.back, Element::Kind::Rail)) || ball.total > 36000U ||
        ball.delay > ball.total) {
      a.fail();
      return;
    }
  }
  for (Part& part : parts_) {
    a(part.lastOut);
  }
  a(pending_speed_);
  a(pendingPull_);
  a(strike_.on);
  a(strike_.autoBall);
  a(strike_.age);
  a(strike_.tap);
  a(strike_.blow);
  a(strike_.back);
  a(strike_.from);
  a(strike_.pulled);
  a(strike_.speed);
  if (spec_.serve.well.sprite >= 0) {
    a(wellList_);
    a(wellSince_);
    if (wellList_ > ServeWell::Launch || wellSince_ > steps_) {
      a.fail();
      return;
    }
  }
  if (strike_.age > 36000U || strike_.tap > 36000U || strike_.blow > 36000U ||
      strike_.back > 36000U) {
    a.fail();
  }
}

std::vector<std::uint8_t> PackGame::save() {
  Archive a;
  std::uint32_t magic = kMagic;
  std::uint32_t format = kFormat;
  std::uint64_t table = fingerprint(spec_);
  a(magic);
  a(format);
  a(table);
  archive(a);
  const std::uint64_t sum = hashed(a.bytes());
  for (unsigned i = 0; i < kChecksumBytes; ++i) {
    a.bytes().push_back(static_cast<std::uint8_t>(sum >> (i * 8U)));
  }
  return std::move(a.bytes());
}

bool PackGame::load(std::span<const std::uint8_t> bytes) {
  if (bytes.size() <= kChecksumBytes) {
    return false;
  }
  const auto content = bytes.first(bytes.size() - kChecksumBytes);
  std::uint64_t sum = 0;
  for (unsigned i = 0; i < kChecksumBytes; ++i) {
    sum |= static_cast<std::uint64_t>(bytes[content.size() + i]) << (i * 8U);
  }
  if (sum != hashed(content)) {
    return false;
  }
  Archive a(content);
  std::uint32_t magic = 0;
  std::uint32_t format = 0;
  std::uint64_t table = 0;
  a(magic);
  a(format);
  a(table);
  if (!a.ok() || magic != kMagic || format != kFormat || table != fingerprint(spec_)) {
    return false;
  }
  newGame();
  archive(a);
  if (!a.finished()) {
    newGame();
    return false;
  }
  momentCount_ = 0;
  values_.count = 0;
  stage_ = Stage::Play;
  sounds_.clear();
  cuesAt_.clear();
  bursts_.clear();
  pulses_.clear();
  // A ball the player has yet to launch is announced again, for the shows
  // that wait with it.
  if (!over_ && !multiball_ && !tilted_ && queued_ == 0 && ballAwaitingLaunch()) {
    if (script_) {
      script_->resumed(*this);
    }
    raiseMoment("ball");
  }
  return true;
}

}  // namespace pinball::pack
