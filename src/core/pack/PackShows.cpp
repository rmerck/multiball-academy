#include "core/pack/PackShows.hpp"

#include <algorithm>
#include <cmath>

#include "core/LightShow.hpp"

namespace pinball::pack {

namespace {

// Reduce motion: how fast a picture comes and goes, a step.
constexpr float kSoftRise = 1.0F / 24.0F;
constexpr float kTau = 6.28318531F;

std::uint64_t stepsOf(float seconds) noexcept {
  return static_cast<std::uint64_t>(static_cast<double>(seconds) / PackGame::kStepSeconds + 0.5);
}

// The value of a run of keys at a time; the first and last hold outside them.
float valueAt(const std::vector<Key>& keys, float t, Ease ease) noexcept {
  std::size_t next = 0;
  while (next < keys.size() && keys[next].t <= t) {
    ++next;
  }
  if (next == 0) {
    return keys.front().v;
  }
  if (next == keys.size()) {
    return keys.back().v;
  }
  const Key& a = keys[next - 1];
  const Key& b = keys[next];
  return a.v + (b.v - a.v) * eased(ease, (t - a.t) / (b.t - a.t));
}

float mix(Key range, float u) noexcept { return range.t + (range.v - range.t) * u; }

std::uint8_t between(std::uint8_t a, std::uint8_t b, float u) noexcept {
  return static_cast<std::uint8_t>(std::clamp(
      static_cast<float>(a) + (static_cast<float>(b) - static_cast<float>(a)) * u + 0.5F, 0.0F,
      255.0F));
}

// Which of the frames, `since` seconds after the track began.
std::uint16_t frameAt(const std::vector<std::uint16_t>& frames, float fps, float since) noexcept {
  const auto n = static_cast<std::size_t>(std::max(0.0F, since * fps));
  return frames[n % frames.size()];
}

using Words = std::array<char, kMaxPopupText + 1>;

void grouped(std::uint64_t value, Words& into) noexcept {
  std::array<char, 32> reversed{};
  std::size_t n = 0;
  std::size_t digits = 0;
  do {
    if (digits != 0 && digits % 3 == 0) {
      reversed[n++] = ',';
    }
    reversed[n++] = static_cast<char>('0' + value % 10);
    value /= 10;
    ++digits;
  } while (value != 0);
  for (std::size_t i = 0; i < n; ++i) {
    into[i] = reversed[n - 1 - i];
  }
  into[n] = '\0';
}

// Where "<event>:<part>" happened: the middle of the part.
std::optional<Vec2> placeOf(const TableSpec& spec, std::string_view name) noexcept {
  const std::size_t colon = name.find(':');
  if (colon == std::string_view::npos) {
    return std::nullopt;
  }
  const int found = spec.findElement(name.substr(colon + 1));
  if (found < 0) {
    return std::nullopt;
  }
  const Element& e = spec.elements[static_cast<std::size_t>(found)];
  if (e.points.empty()) {
    return e.center;
  }
  Vec2 sum{};
  for (const Vec2& p : e.points) {
    sum = {sum.x + p.x, sum.y + p.y};
  }
  const auto n = static_cast<float>(e.points.size());
  return Vec2{sum.x / n, sum.y / n};
}

void copy(std::string_view from, Words& into) noexcept {
  const std::size_t n = std::min(from.size(), kMaxPopupText);
  std::copy_n(from.begin(), n, into.begin());
  into[n] = '\0';
}

}  // namespace

void PackShows::reset() noexcept {
  for (Running& r : running_) {
    r.used = false;
  }
  spec_ = nullptr;
  fxCount_ = popupCount_ = soundCount_ = 0;
  music_.reset();
  tint_.reset();
  message_ = nullptr;
  trail_ = nullptr;
  gi_ = -1.0F;
  shake_ = {};
  step_ = 0;
  nextLargeFx_ = 0;
  largeFxAt_ = 0;
}

bool PackShows::playing(std::string_view id) const noexcept {
  return std::ranges::any_of(running_, [&](const Running& r) {
    return r.used && spec_ != nullptr && spec_->shows[r.show].id == id;
  });
}

void PackShows::start(const PackGame& game, std::size_t show, std::uint64_t points, bool attract,
                      std::optional<Vec2> at) {
  const Show& s = game.spec().shows[show];
  Running* into = nullptr;
  for (Running& r : running_) {
    if (r.used && r.show == show) {
      if (!s.restart) {
        return;
      }
      into = &r;
      break;
    }
    if (!r.used && into == nullptr) {
      into = &r;
    }
  }
  if (into == nullptr) {
    // Full: the least important, oldest first, makes way unless it matters more.
    for (Running& r : running_) {
      const int priority = game.spec().shows[r.show].priority;
      if (into == nullptr || priority < game.spec().shows[into->show].priority ||
          (priority == game.spec().shows[into->show].priority && r.serial < into->serial)) {
        into = &r;
      }
    }
    if (game.spec().shows[into->show].priority > s.priority) {
      return;
    }
  }
  *into = {};
  into->used = true;
  into->attract = attract;
  into->show = static_cast<std::uint16_t>(show);
  into->serial = ++serial_;
  into->start = game.stepCount();
  into->at = at;
  std::size_t popup = 0;
  for (const Track& t : s.tracks) {
    if (t.kind != Track::Kind::Popup) {
      continue;
    }
    Words& words = into->words[popup++];
    if (t.text == PopupText::Literal) {
      copy(t.words, words);
    } else if (t.text == PopupText::Message) {
      copy(game.message(), words);
    } else if (points > 0) {
      grouped(points, words);
    }
  }
}

// name:detail plays the shows made for exactly that; with none, the name's.
void PackShows::trigger(const PackGame& game, std::string_view name, std::uint64_t points) {
  const std::optional<Vec2> at = placeOf(game.spec(), name);
  const std::vector<Show>& shows = game.spec().shows;
  const auto answers = [](const Show& s, std::string_view what) {
    return std::ranges::find(s.triggers, what) != s.triggers.end();
  };
  if (std::ranges::none_of(shows, [&](const Show& s) { return answers(s, name); })) {
    name = name.substr(0, name.find(':'));
  }
  // "attract" is the shell's to say (setAttract).
  if (name == "attract") {
    return;
  }
  for (std::size_t i = 0; i < shows.size(); ++i) {
    if (answers(shows[i], name)) {
      start(game, i, points, false, at);
    }
  }
}

void PackShows::observe(const PackGame& game) {
  const TableSpec& spec = game.spec();
  const std::uint64_t step = game.stepCount();
  if (spec_ != &spec || step < step_) {
    reset();
    spec_ = &spec;
    lamps_.assign(spec.lamps.size(), {});
    sprites_.assign(spec.sprites.size(), {});
  }
  step_ = step;

  for (Running& r : running_) {
    if (!r.used) {
      continue;
    }
    const Show& s = spec.shows[r.show];
    const bool over = !r.attract && !s.loop && step - r.start >= stepsOf(s.seconds);
    const bool told = std::ranges::any_of(game.moments(), [&](const Moment& m) {
      const std::string_view name = m.name;
      return std::ranges::find(s.until, name) != s.until.end() ||
             std::ranges::find(s.until, name.substr(0, name.find(':'))) != s.until.end();
    });
    if (over || told || (r.attract && !attract_)) {
      r.used = false;
    }
  }
  if (attract_) {
    for (std::size_t i = 0; i < spec.shows.size(); ++i) {
      const Show& s = spec.shows[i];
      if (std::ranges::find(s.triggers, "attract") != s.triggers.end() &&
          std::ranges::none_of(running_,
                               [i](const Running& r) { return r.used && r.show == i; })) {
        start(game, i, 0, true);
      }
    }
  }
  for (const Moment& m : game.moments()) {
    trigger(game, m.name, m.points);
  }

  std::ranges::fill(lamps_, LampOverride{});
  for (SpriteOverride& s : sprites_) {
    s.frame = -1;
    s.angle.reset();
  }
  fxCount_ = popupCount_ = soundCount_ = 0;
  music_.reset();
  tint_.reset();
  message_ = nullptr;
  trail_ = nullptr;
  gi_ = -1.0F;
  shake_ = {};
  // The least important first, so that what matters more is laid over it.
  std::array<std::size_t, kMaxPlaying> order{};
  std::size_t count = 0;
  for (std::size_t i = 0; i < running_.size(); ++i) {
    if (running_[i].used) {
      order[count++] = i;
    }
  }
  std::sort(order.begin(), order.begin() + static_cast<std::ptrdiff_t>(count),
            [&](std::size_t a, std::size_t b) {
              const int pa = spec.shows[running_[a].show].priority;
              const int pb = spec.shows[running_[b].show].priority;
              return pa != pb ? pa < pb : running_[a].serial < running_[b].serial;
            });
  for (std::size_t k = 0; k < count; ++k) {
    play(game, running_[order[k]], order[k]);
  }
}

// Within a show the brighter wins; a show that matters more wins outright.
void PackShows::light(std::size_t lamp, std::uint32_t by, float level, Tone colour,
                      float bloom) noexcept {
  LampOverride& out = lamps_[lamp];
  if (!out.on || out.by != by || level >= out.level) {
    out = {true, level, bloom, colour, by};
  }
}

void PackShows::play(const PackGame& game, Running& running, std::size_t index) {
  const TableSpec& spec = game.spec();
  const Show& show = spec.shows[running.show];
  const std::uint64_t length = std::max<std::uint64_t>(1, stepsOf(show.seconds));
  const std::uint64_t age = (game.stepCount() - running.start) % length;
  const float now = static_cast<float>(static_cast<double>(age) * PackGame::kStepSeconds);
  if (age == 0) {  // Each time round a loop starts clean.
    running.alpha.fill(0.0F);
    running.rising.fill(false);
  }
  Vec2 shake{};
  bool shaking = false;
  std::size_t popup = 0;
  for (std::size_t n = 0; n < show.tracks.size(); ++n) {
    const Track& t = show.tracks[n];
    const std::uint64_t from = stepsOf(t.t);
    const std::uint64_t to = from + stepsOf(t.seconds);
    const bool within = age >= from && age < to;
    const float since = now - t.t;
    const float share = t.seconds > 0.0F ? std::clamp(since / t.seconds, 0.0F, 1.0F) : 1.0F;
    // A thing that happens at a time happens even at the very end.
    const bool begins = age == std::min(from, length - 1);
    switch (t.kind) {
      case Track::Kind::Lamps:
      case Track::Kind::Gi: {
        std::size_t next = 0;
        while (next < t.keys.size() && stepsOf(t.keys[next].t) <= age) {
          ++next;
        }
        if (next == 0) {
          break;  // Not until its first key.
        }
        const LampKey& a = t.keys[next - 1];
        const LampKey& b = t.keys[std::min(next, t.keys.size() - 1)];
        const float u = b.t > a.t ? eased(t.ease, (now - a.t) / (b.t - a.t)) : 0.0F;
        const float level = std::clamp(a.level + (b.level - a.level) * u, 0.0F, 1.0F);
        if (t.kind == Track::Kind::Gi) {
          gi_ = level;
          tint_ = t.tinted ? std::optional(t.colour) : std::nullopt;
          break;
        }
        for (const std::uint16_t lamp : t.lamps) {
          const Lamp& own = spec.lamps[lamp];
          const Tone tint{own.red, own.green, own.blue};
          const Tone first = a.coloured ? a.colour : tint;
          const Tone second = b.coloured ? b.colour : tint;
          light(lamp, running.serial, level,
                {between(first.red, second.red, u), between(first.green, second.green, u),
                 between(first.blue, second.blue, u)},
                t.bloom);
        }
        break;
      }
      case Track::Kind::Wave:
        for (int repeat = 0; repeat < t.repeats; ++repeat) {
          const float base = t.t + static_cast<float>(repeat) * t.interval;
          if (now < base) {
            break;
          }
          for (std::size_t i = 0; i < t.lamps.size(); ++i) {
            const auto turn = static_cast<std::size_t>(repeat) + t.ranks[i];
            if (t.alternating && turn % 2 != 0) {
              continue;
            }
            const std::uint64_t lit = stepsOf(base + t.offsets[i]);
            const std::uint64_t full = lit + stepsOf(t.hold);
            const std::uint64_t gone = full + stepsOf(t.fadeOut);
            if (age < lit || age >= std::max(gone, lit + 1)) {
              continue;
            }
            const float level =
                age < full || gone == full
                    ? 1.0F
                    : 1.0F - static_cast<float>(age - full) / static_cast<float>(gone - full);
            const Lamp& own = spec.lamps[t.lamps[i]];
            const Tone colour = t.palette.empty() ? Tone{own.red, own.green, own.blue}
                                                  : t.palette[turn % t.palette.size()];
            light(t.lamps[i], running.serial, level * t.level, colour, t.bloom);
          }
        }
        break;
      case Track::Kind::Sprite:
        if (within) {
          for (const SpriteFrames& s : t.sprites) {
            sprites_[s.sprite].frame = s.frames.empty() ? spec.sprites[s.sprite].frame
                                                        : frameAt(s.frames, t.fps, since);
          }
        }
        break;
      case Track::Kind::Toy:
        if (!within) {
          break;
        }
        for (const SpriteFrames& s : t.sprites) {
          SpriteOverride& out = sprites_[s.sprite];
          if (!t.angle.empty()) {
            out.angle = valueAt(t.angle, now, t.ease);
          }
          if (!t.rpm.empty() && !reduceMotion_) {
            // In place of the sprite's own spin, so that nothing jumps when
            // the show ends.
            const float more = valueAt(t.rpm, now, t.ease) - game.spriteRpm(s.sprite);
            out.spin = std::fmod(
                out.spin + more * 6.0F * static_cast<float>(PackGame::kStepSeconds), 360.0F);
          }
        }
        break;
      case Track::Kind::Fx: {
        if (!within || (t.atEvent && !running.at)) {
          break;
        }
        const Sheet& sheet = spec.sheets[static_cast<std::size_t>(t.sheet)];
        float alpha = mix(t.alpha, share);
        if (reduceMotion_) {
          const float in = static_cast<float>(age - from + 1) * kSoftRise;
          const float out = static_cast<float>(to - age) * kSoftRise;
          alpha = std::min({alpha, in, out});
        }
        // A large one is a flash of the table: no oftener than the limit.
        float& shown = running.alpha[n];
        if (alpha > shown + 1.0e-4F && !running.rising[n]) {
          if (t.large && step_ < nextLargeFx_ && largeFxAt_ != step_ + 1) {
            alpha = shown;
          } else {
            running.rising[n] = true;
            if (t.large) {
              largeFxAt_ = step_ + 1;
              nextLargeFx_ = step_ + (reduceMotion_ ? fx::kMinLargeFadeSteps
                                                    : fx::kMinLargeFlashSteps);
            }
          }
        } else if (alpha < shown - 1.0e-4F) {
          running.rising[n] = false;
        }
        shown = alpha;
        if (alpha > 0.0F && fxCount_ < fx_.size()) {
          // With reduce motion it neither grows nor turns.
          const float at = reduceMotion_ ? 1.0F : share;
          const float scale = mix(t.scale, eased(t.eases ? t.ease : Ease::OutQuad, at));
          fx_[fxCount_++] = {t.sheet,
                             frameAt(t.frames, t.fps, since),
                             t.atEvent ? *running.at : t.at,
                             sheet.cellWidth * scale,
                             sheet.cellHeight * scale,
                             alpha,
                             mix(t.rotate, at),
                             t.coloured ? t.colour : Tone{},
                             t.additive,
                             t.underBalls};
        }
        break;
      }
      case Track::Kind::Shake: {
        if (!within || reduceMotion_) {
          break;
        }
        const Presentation& p = spec.presentation;
        const float reach = t.units * std::exp(-p.shakeDecay * share);
        shake.x += reach * std::sin(kTau * t.hz * since);
        shake.y += reach * p.shakeAcross * std::cos(kTau * t.hz * p.shakeRate * since);
        shaking = true;
        break;
      }
      case Track::Kind::Popup: {
        const std::size_t which = popup++;
        const char* const words = running.words[which].data();
        if (!within || *words == '\0' || (reduceMotion_ && t.moving) ||
            (t.atEvent && !running.at)) {
          break;
        }
        const PopupStyle& style = t.banner ? spec.presentation.banner : spec.presentation.scorePop;
        Vec2 at = t.atEvent ? *running.at : t.at;
        float scale = 1.0F;
        float alpha = 1.0F;
        if (!t.moves.empty()) {
          std::size_t next = 0;
          while (next < t.moves.size() && t.moves[next][0] <= now) {
            ++next;
          }
          const auto& a = t.moves[next == 0 ? 0 : next - 1];
          const auto& b = t.moves[std::min(next, t.moves.size() - 1)];
          const float u = b[0] > a[0] ? eased(t.ease, (now - a[0]) / (b[0] - a[0])) : 0.0F;
          at = {at.x + a[1] + (b[1] - a[1]) * u, at.y + a[2] + (b[2] - a[2]) * u};
          alpha = a[3] + (b[3] - a[3]) * u;
          scale = a[4] + (b[4] - a[4]) * u;
        } else {
          // The style's own arrival: grow, settle, rise and fade.
          if (t.eases && share < style.settle) {
            scale = style.startScale +
                    (1.0F - style.startScale) * eased(t.ease, share / style.settle);
          } else if (share < style.popIn) {
            scale = style.startScale + (style.overshoot - style.startScale) *
                                           eased(Ease::OutCubic, share / style.popIn);
          } else if (share < style.settle) {
            scale = style.overshoot + (1.0F - style.overshoot) * (share - style.popIn) /
                                          (style.settle - style.popIn);
          }
          if (share > style.fadeFrom) {
            alpha = (1.0F - share) / (1.0F - style.fadeFrom);
          }
          at.y -= t.rise * eased(Ease::OutQuad, share);
        }
        if (reduceMotion_) {
          scale = 1.0F;
          alpha = std::min({alpha, static_cast<float>(age - from + 1) * kSoftRise,
                            static_cast<float>(to - age) * kSoftRise});
        }
        if (alpha > 0.0F && scale > 0.0F && popupCount_ < popups_.size()) {
          popups_[popupCount_++] = {words,
                                    t.subwords,
                                    at,
                                    t.size * scale,
                                    t.size * scale * style.subSize,
                                    std::min(1.0F, alpha),
                                    t.colour,
                                    t.accent,
                                    style.pill,
                                    index * kMaxPopupTracks + which,
                                    running.serial};
        }
        break;
      }
      case Track::Kind::Message:
        if (within) {
          message_ = &spec.messages[static_cast<std::size_t>(t.message)];
        }
        break;
      case Track::Kind::Music:
        if (begins) {
          music_ = t.sound;
        }
        break;
      case Track::Kind::Sound:
        if (begins && soundCount_ < sounds_.size()) {
          sounds_[soundCount_++] = t.sound;
        }
        break;
      case Track::Kind::Trail:
        if (within) {
          trail_ = &t;
        }
        break;
    }
  }
  if (shaking) {
    shake_ = shake;
  }
}

void PackTrail::observe(const PackGame& game, const Track* show) {
  const TableSpec& spec = game.spec();
  const Trail& trail = spec.presentation.trail;
  count_ = 0;
  if (reduceMotion_) {
    reset();
    return;
  }
  // Farther in a step than any ball rolls: it has been put somewhere else.
  const float jump = spec.ballRadius * 3.0F;
  const std::size_t stride = static_cast<std::size_t>(std::max<std::uint64_t>(
      1, stepsOf(trail.sampleSeconds)));
  for (std::size_t slot = 0; slot < kMaxBalls; ++slot) {
    const std::optional<Ball> ball = game.ballAt(slot);
    std::size_t& count = counts_[slot];
    if (!ball) {
      count = 0;
      continue;
    }
    std::size_t& head = heads_[slot];
    auto& history = history_[slot];
    float moved = 0.0F;
    if (count > 0) {
      moved = std::hypot(ball->position.x - history[head].x, ball->position.y - history[head].y);
      if (moved > jump) {
        count = 0;
      }
    }
    head = (head + 1) % kHistory;
    history[head] = ball->position;
    count = std::min(count + 1, kHistory);

    Tone colour = trail.colour;
    int samples = trail.samples;
    float width = trail.width;
    bool additive = trail.additive;
    bool drawn = trail.present &&
                 moved >= trail.minSpeed * static_cast<float>(PackGame::kStepSeconds);
    if (trail.present && ball->level > 0) {
      colour = trail.rampColour;
      drawn = true;
    }
    if (trail.present && game.multiball() && !trail.multiball.empty()) {
      colour = trail.multiball[slot % trail.multiball.size()];
      drawn = true;
    }
    if (show != nullptr) {
      colour = show->colour;
      samples = show->length;
      width = show->width;
      additive = show->additive;
      drawn = true;
    }
    if (!drawn) {
      continue;
    }
    for (int k = samples; k >= 1; --k) {
      const std::size_t back = static_cast<std::size_t>(k) * stride;
      if (back >= count) {
        continue;
      }
      const float near = 1.0F - static_cast<float>(k) / static_cast<float>(samples + 1);
      dots_[count_++] = {history[(head + kHistory - back) % kHistory],
                         width * (0.3F + 0.75F * near),
                         trail.alpha * near,
                         colour,
                         additive,
                         ball->level};
    }
  }
}

}  // namespace pinball::pack
