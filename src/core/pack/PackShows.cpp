#include "core/pack/PackShows.hpp"

#include <algorithm>
#include <cmath>
#include <utility>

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

// Appends a number, with commas if asked.
void number(std::uint64_t value, bool commas, std::string& into) {
  std::array<char, 32> reversed{};
  std::size_t n = 0;
  std::size_t digits = 0;
  do {
    if (commas && digits != 0 && digits % 3 == 0) {
      reversed[n++] = ',';
    }
    reversed[n++] = static_cast<char>('0' + value % 10);
    value /= 10;
    ++digits;
  } while (value != 0);
  while (n > 0) {
    into += reversed[--n];
  }
}

// Where "<event>:<part>" happened: the middle of the part.
std::optional<Vec2> placeOf(const TableSpec& spec, std::string_view name) noexcept {
  const std::size_t colon = name.find(':');
  if (colon == std::string_view::npos) {
    return std::nullopt;
  }
  const std::string_view what = name.substr(colon + 1);
  const int found = spec.findSource(name, name.substr(0, colon + 1));
  if (found < 0) {
    return std::nullopt;
  }
  const Element& e = spec.elements[static_cast<std::size_t>(found)];
  if (e.points.empty()) {
    return e.center;
  }
  // A ramp that runs on into a wire is two places.
  std::size_t first = 0;
  std::size_t end = e.points.size();
  if (!e.join.empty()) {
    float along = 0.0F;
    std::size_t turn = 0;
    while (turn + 1 < e.points.size() && along < e.joinAt - 0.5F) {
      along += std::hypot(e.points[turn + 1].x - e.points[turn].x,
                          e.points[turn + 1].y - e.points[turn].y);
      ++turn;
    }
    (what == e.join ? first : end) = what == e.join ? turn : turn + 1;
  }
  Vec2 sum{};
  for (std::size_t i = first; i < end; ++i) {
    sum = {sum.x + e.points[i].x, sum.y + e.points[i].y};
  }
  const auto n = static_cast<float>(end - first);
  return Vec2{sum.x / n, sum.y / n};
}

// '*' stands for any run of characters.
bool matches(std::string_view pattern, std::string_view name) noexcept {
  const std::size_t star = pattern.find('*');
  if (star == std::string_view::npos) {
    return pattern == name;
  }
  return name.size() + 1 >= pattern.size() && name.starts_with(pattern.substr(0, star)) &&
         name.ends_with(pattern.substr(star + 1));
}

void keep(std::string_view from, std::array<char, 48>& into) noexcept {
  const std::size_t n = std::min(from.size(), into.size() - 1);
  std::copy_n(from.begin(), n, into.begin());
  into[n] = '\0';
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
  largeCount_ = 0;
  music_.reset();
  tint_.reset();
  message_ = nullptr;
  trail_ = nullptr;
  gi_ = -1.0F;
  shake_ = {};
  pushUnits_ = 0.0F;
  firmAt_ = wholeAt_ = 0;
  step_ = 0;
  active_ = {};
  waiting_.fill({});
  bannerFree_ = 0;
  ducked_ = 0.0F;
  winners_.fill({});
  nextWinner_ = 0;
  board_.reset();
  boarded_ = false;
  tilted_ = wasTilted_ = false;
  nextLargeFx_ = 0;
  largeFxAt_ = 0;
  stirredAt_ = ambientAt_ = 0;
}

bool PackShows::playing(std::string_view id) const noexcept {
  return std::ranges::any_of(running_, [&](const Running& r) {
    return r.used && spec_ != nullptr && spec_->shows[r.show].id == id;
  });
}

void PackShows::fill(const PackGame& game, const Running& running, std::string_view text,
                     std::string& into) const {
  into.clear();
  while (!text.empty()) {
    const std::size_t open = text.find('{');
    const std::size_t close = open == std::string_view::npos ? open : text.find('}', open);
    if (close == std::string_view::npos) {
      into += text;
      return;
    }
    into += text.substr(0, open);
    const std::string_view key = text.substr(open + 1, close - open - 1);
    text.remove_prefix(close + 1);
    const bool sum = key == "points" || key == "base" || key == "total" || key == "best" ||
                     key == "pot" || key == "hurry_value";
    if (const LiveValue* value = running.values.find(key)) {
      if (!value->text.empty()) {
        into += value->text;
      } else {
        number(static_cast<std::uint64_t>(std::max<std::int64_t>(0, value->number)), sum, into);
      }
    } else if (key == "hurry_value_short") {
      // Seven characters at most: 3.4M! or 800K!
      if (const LiveValue* full = running.values.find("hurry_value")) {
        const std::int64_t v = std::max<std::int64_t>(0, full->number);
        if (v >= 1'000'000) {
          number(static_cast<std::uint64_t>(v / 1'000'000), false, into);
          into += '.';
          number(static_cast<std::uint64_t>(v / 100'000 % 10), false, into);
          into += "M!";
        } else {
          number(static_cast<std::uint64_t>(v / 1000), false, into);
          into += "K!";
        }
      }
    } else if (key == "points") {
      number(running.points, true, into);
    } else if (key == "best") {
      number(best_, true, into);
    } else if (key == "total") {
      number(game.score(), true, into);
    } else if (key == "ball") {
      number(static_cast<std::uint64_t>(game.ball()), false, into);
    } else if (key == "balls") {
      number(game.ballCount(), false, into);
    } else if (key == "extra_balls") {
      number(static_cast<std::uint64_t>(game.extraBalls()), false, into);
    }
    // Anything else no one has said: nothing stands there.
  }
}

bool PackShows::status(const PackGame& game, StatusWords& into) const {
  // While the board is telling the ball's end the table has no status, or the
  // next ball's shows through between the drain's line and the bonus.
  if (board_.holds("drain") || board_.holds("bonus")) {
    return false;
  }
  Running now;
  const std::string_view state = game.status(now.values);
  // The table's own words for the state, else the shared policy's.
  for (const auto* from :
       {&game.spec().presentation.status, &game.spec().presentation.policy.status}) {
    for (const StatusLines& lines : *from) {
      if (lines.state == state) {
        fill(game, now, lines.top, into.top);
        fill(game, now, lines.bottom, into.bottom);
        fill(game, now, lines.strip, into.strip);
        into.state = lines.state;
        return true;
      }
    }
  }
  return false;
}

void StatusBoard::advance(const PackGame& game, const PackShows& shows, double seconds,
                          bool reduceMotion) {
  const StatusStyle& style = game.spec().presentation.policy.board.status;
  if (!shows.status(game, next_)) {
    next_.state.clear();
    next_.top.clear();
    next_.bottom.clear();
    next_.strip.clear();
  }
  if (next_.state != now_.words.state) {
    // What stood goes out as the new comes in.
    const bool had = !now_.words.state.empty();
    const bool has = !next_.state.empty();
    std::swap(was_.words, now_.words);
    was_.alpha = had ? now_.alpha : 0.0F;
    now_.alpha = 0.0F;
    seconds_ = reduceMotion ? style.reduced
               : !had      ? style.appear
               : !has      ? style.leave
                           : style.change;
    from_ = was_.alpha;
    time_ = 0.0;
  }
  std::swap(now_.words, next_);
  time_ += std::max(0.0, seconds);
  const float u = seconds_ > 0.0F
                      ? std::clamp(static_cast<float>(time_) / seconds_, 0.0F, 1.0F)
                      : 1.0F;
  const float in = u * (2.0F - u);  // easeOutQuad.
  now_.alpha = now_.words.state.empty() ? 0.0F : in;
  was_.alpha = from_ * (1.0F - in);
}

bool PackShows::replaces(const PackGame& game, std::size_t cue) const noexcept {
  if (voiced_ == 0 || cue >= game.sounds().size()) {
    return false;
  }
  const std::string_view name = game.sounds()[cue];
  const std::string_view kind = name.substr(0, name.find(':'));
  // The cues the engine names otherwise than the moment.
  const std::string_view moment = kind == "ballSaved"   ? std::string_view("ball_save")
                                  : kind == "extraBall" ? std::string_view("extra_ball")
                                  : kind == "gameOver"  ? std::string_view("game_over")
                                                        : kind;
  const std::string_view element = game.soundElement(cue);
  const std::span<const Moment> moments = game.moments();
  for (std::size_t i = 0; i < moments.size() && i < 64; ++i) {
    if ((voiced_ >> i & 1U) == 0) {
      continue;
    }
    const std::string_view full = moments[i].name;
    const std::size_t colon = full.find(':');
    const std::string_view detail =
        colon == std::string_view::npos ? std::string_view() : full.substr(colon + 1);
    if (game.soundMoment(cue) == static_cast<int>(i) || full.substr(0, colon) == moment ||
        (!element.empty() && element == detail)) {
      return true;
    }
  }
  return false;
}

bool PackShows::silences(const Policy& policy, std::string_view winner,
                         std::string_view other) noexcept {
  if (winner == other) {
    return false;
  }
  return std::ranges::any_of(policy.rules, [&](const Policy::Rule& rule) {
    return matches(rule.winner, winner) &&
           std::ranges::any_of(rule.suppresses,
                               [&](const std::string& s) { return matches(s, other); });
  });
}

// Notes this step's winners, and silences what they speak over.
void PackShows::coalesce(const PackGame& game) {
  const Policy& policy = game.spec().presentation.policy;
  const std::uint64_t window = stepsOf(policy.window);
  for (const Moment& m : game.moments()) {
    const std::string_view name = m.name;
    if (std::ranges::none_of(policy.rules, [name](const Policy::Rule& rule) {
          return matches(rule.winner, name);
        })) {
      continue;
    }
    Winner& winner = winners_[nextWinner_++ % winners_.size()];
    keep(name, winner.name);
    winner.step = game.stepCount() + 1;
    for (Running& r : running_) {
      if (r.used && game.stepCount() - r.start <= window &&
          silences(policy, name, r.name.data())) {
        r.muted = true;
      }
    }
    for (Banner& b : waiting_) {
      b.used = b.used && !silences(policy, name, b.name.data());
    }
    if (active_.used && game.stepCount() + 1 - active_.began <= window &&
        silences(policy, name, active_.name.data())) {
      active_.used = false;
    }
    board_.drop([&](const BoardItem& item) { return silences(policy, name, item.name.data()); },
                game.stepCount() > window ? game.stepCount() - window : 0);
  }
}

// The show for quiet play comes and goes (Presentation::ambient).
void PackShows::quiet(const PackGame& game) {
  const Presentation::Ambient& a = spec_->presentation.ambient;
  if (a.show < 0) {
    return;
  }
  const bool on = game.ballsInPlay() > 0 && !game.ballAwaitingLaunch() && !tilted_ &&
                  !game.gameOver() && !attract_ && (a.reduced || !reduceMotion_);
  bool ends = !on;
  if (!on) {
    stirredAt_ = step_;
  }
  for (const Running& r : running_) {
    if (r.used && r.start == step_ && r.show != a.show) {
      const int priority = spec_->shows[r.show].priority;
      ends = ends || priority >= a.ends;
      stirredAt_ = priority >= a.stirs ? step_ : stirredAt_;
    }
  }
  if (ends) {
    for (Running& r : running_) {
      r.used = r.used && r.show != a.show;
    }
  } else if (step_ - stirredAt_ >= stepsOf(a.after) &&
             (ambientAt_ == 0 || step_ + 1 - ambientAt_ >= stepsOf(a.apart)) &&
             start(game, static_cast<std::size_t>(a.show), nullptr, false)) {
    ambientAt_ = step_ + 1;
  }
}

// One place: what matters more takes it, the rest wait in turn.
void PackShows::queue(const Banner& banner, const Policy& policy) noexcept {
  const auto room = std::min(static_cast<std::size_t>(std::max(0, policy.queue)), waiting_.size());
  Banner* into = nullptr;
  for (std::size_t i = 0; i < room; ++i) {
    Banner& slot = waiting_[i];
    if (!slot.used) {
      into = &slot;
      break;
    }
    if (into == nullptr || slot.priority < into->priority) {
      into = &slot;
    }
  }
  if (into != nullptr && (!into->used || into->priority < banner.priority)) {
    *into = banner;
  }
}

bool PackShows::start(const PackGame& game, std::size_t show, const Moment* moment, bool attract,
                      std::optional<Vec2> at) {
  const Show& s = game.spec().shows[show];
  Running* into = nullptr;
  for (Running& r : running_) {
    if (r.used && r.show == show) {
      if (!s.restart) {
        return false;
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
      return false;
    }
  }
  const Policy& policy = game.spec().presentation.policy;
  // The most important takes over everything.
  if (policy.present && s.priority >= 10) {
    for (Running& r : running_) {
      r.used = r.used && game.spec().shows[r.show].priority >= 10;
    }
    waiting_.fill({});
    active_.used = false;
  }
  *into = {};
  into->used = true;
  into->attract = attract;
  into->show = static_cast<std::uint16_t>(show);
  into->serial = ++serial_;
  into->start = game.stepCount();
  into->at = at;
  if (moment != nullptr) {
    keep(moment->name, into->name);
    for (const Winner& w : winners_) {
      into->muted = into->muted ||
                    (w.step != 0 && game.stepCount() + 1 - w.step <= stepsOf(policy.window) &&
                     silences(policy, w.name.data(), moment->name));
    }
    into->points = moment->points;
    into->values = moment->values;
  }
  std::size_t popup = 0;
  for (const Track& t : s.tracks) {
    if (t.kind != Track::Kind::Popup) {
      continue;
    }
    Words& words = into->words[popup++];
    if (t.text == PopupText::Literal) {
      fill(game, *into, t.words, filled_);
      copy(filled_, words);
    } else if (t.text == PopupText::Message) {
      copy(game.message(), words);
    } else if (into->points > 0) {
      filled_.clear();
      number(into->points, true, filled_);
      copy(filled_, words);
    }
    fill(game, *into, t.subwords, filled_);
    copy(filled_, into->subwords[popup - 1]);
    if (t.banner && policy.banners && !policy.popupsOff && !into->muted && words[0] != '\0') {
      Banner next;
      next.used = true;
      next.track = &t;
      next.words = words;
      next.subwords = into->subwords[popup - 1];
      next.name = into->name;
      next.at = into->at;
      next.priority = s.priority;
      next.ready = game.stepCount() + stepsOf(t.t);
      next.serial = ++serial_;
      queue(next, policy);
    }
  }
  return true;
}

// name:detail plays the shows made for exactly that; with none, the name's.
bool PackShows::trigger(const PackGame& game, const Moment& moment) {
  std::string_view name = moment.name;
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
    return false;
  }
  bool voiced = false;
  for (std::size_t i = 0; i < shows.size(); ++i) {
    if (answers(shows[i], name) && !(shows[i].notWhileTilted && (tilted_ || wasTilted_)) &&
        start(game, i, &moment, false, at)) {
      voiced = voiced || std::ranges::any_of(shows[i].tracks, [](const Track& t) {
                 return t.kind == Track::Kind::Sound;
               });
    }
  }
  return voiced;
}

void PackShows::observe(const PackGame& game) {
  const TableSpec& spec = game.spec();
  const std::uint64_t step = game.stepCount();
  if (spec_ != &spec || step < step_) {
    reset();
    spec_ = &spec;
    for (std::string* text : {&said_.title, &said_.subtitle, &said_.ballText, &filled_}) {
      text->reserve(256);
    }
    lamps_.assign(spec.lamps.size(), {});
    boarded_ = std::ranges::any_of(spec.messages,
                                   [](const Message& m) { return m.board != BoardMode::None; });
    sprites_.assign(spec.sprites.size(), {});
  }
  step_ = step;
  wasTilted_ = tilted_;
  tilted_ = game.tilted();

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
        start(game, i, nullptr, true);
      }
    }
  }
  // A callout goes with the state it speaks of ("until"), and attract's with
  // attract mode.
  board_.drop([&](const BoardItem& item) {
    const Show& s = spec.shows[item.show];
    return (!attract_ && std::ranges::find(s.triggers, "attract") != s.triggers.end()) ||
           std::ranges::any_of(game.moments(), [&](const Moment& m) {
             const std::string_view name = m.name;
             return std::ranges::find(s.until, name) != s.until.end() ||
                    std::ranges::find(s.until, name.substr(0, name.find(':'))) != s.until.end();
           });
  });
  // Either flipper dismisses a ball's bonus count, with the line that
  // announces it (rules.bonusSkipRule). After the last ball the game does.
  const bool flipped = std::ranges::any_of(game.moments(), [](const Moment& m) {
    const std::string_view name = m.name;
    return name == "flip:left" || name == "flip:right";
  });
  if (flipped && board_.holds("bonus")) {
    board_.drop([](const BoardItem& item) {
      const std::string_view name = item.name.data();
      return name == "bonus" || name == "drain";
    });
    for (Running& r : running_) {
      const std::string_view name = r.name.data();
      r.used = r.used && name != "bonus" && name != "drain";
    }
  }
  voiced_ = 0;
  coalesce(game);
  for (std::size_t i = 0; i < game.moments().size(); ++i) {
    if (trigger(game, game.moments()[i]) && i < 64) {
      voiced_ |= std::uint64_t{1} << i;
    }
  }

  quiet(game);

  std::ranges::fill(lamps_, LampOverride{});
  for (SpriteOverride& s : sprites_) {
    s.frame = -1;
    if (s.angle && s.share >= 1.0F) {
      s.held = *s.angle;
      s.released = 0;
    }
    s.angle.reset();
    s.share = 1.0F;
    s.more = 0.0F;
  }
  fxCount_ = popupCount_ = soundCount_ = 0;
  largeCount_ = 0;
  music_.reset();
  tint_.reset();
  message_ = nullptr;
  trail_ = nullptr;
  gi_ = -1.0F;
  shake_ = {};
  pushFlashes_ = false;
  shakeReach_ = 0.0F;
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
  const Policy& policy = spec.presentation.policy;
  if (policy.kick.present && !reduceMotion_) {
    shake_ = pushed(policy.kick, game.stepCount());
  }
  // Reduce motion: what a toy goes round of itself is drawn that much slower,
  // by taking back the rest of each step's turn.
  for (std::size_t i = 0; i < sprites_.size(); ++i) {
    SpriteOverride& s = sprites_[i];
    // Turned on from where it is, so that nothing jumps when the show ends.
    s.spin = std::fmod(
        s.spin + s.more * 6.0F * static_cast<float>(PackGame::kStepSeconds), 360.0F);
    const float turned = game.spriteTurned(i);
    if (reduceMotion_) {
      const float by = std::remainder(turned - s.turned, 360.0F);
      s.spin = std::fmod(s.spin - by * (1.0F - spec.presentation.toySpinScale), 360.0F);
    }
    s.turned = turned;
  }
  // A toy a show has let go of eases back to where the game has it.
  const std::uint64_t release = stepsOf(policy.toyRelease);
  for (SpriteOverride& s : sprites_) {
    if (s.angle) {
      s.released = -1;  // A show holds it.
      continue;
    }
    if (s.released < 0) {
      continue;
    }
    if (static_cast<std::uint64_t>(++s.released) >= release) {
      s.released = -1;
      continue;
    }
    s.share = 1.0F - eased(policy.toyEase, static_cast<float>(s.released) /
                                               static_cast<float>(release));
    s.angle = s.held;
  }
  banner(game);
  BoardState now;
  now.balls = game.ballsInPlay();
  now.multiball = game.multiball();
  now.wizard = game.wizard();
  now.tilted = game.tilted();
  now.over = game.gameOver();
  now.saving = game.ballSaveLit();
  now.riserUp = std::ranges::any_of(spec.elements, [&](const Element& e) {
    return e.kind == Element::Kind::Riser && game.isRaised(e.id);
  });
  board_.step(step, policy.board, reduceMotion_, now);
}

void PackShows::limitFlashes(FlashPlaces& places, std::uint64_t step, std::uint64_t apart,
                             const FlashPlaces::Coming& coming) noexcept {
  // Small effects are no flash by WCAG's area rule, unless together they are
  // no longer small.
  float small = 0.0F;
  for (std::size_t i = 0; i < largeCount_; ++i) {
    small += large_[i].large ? 0.0F : large_[i].area;
  }
  const bool crowd = small > fx::kSmallAreaShare;
  for (std::size_t i = 0; i < largeCount_; ++i) {
    const LargeFx& large = large_[i];
    float& shown = running_[large.running].alpha[large.track];
    bool& rising = running_[large.running].rising[large.track];
    float alpha = large.wanted;
    if (!large.large && !crowd) {
      rising = alpha > shown + 1.0e-4F || (rising && alpha >= shown - 1.0e-4F);
    } else if (alpha > shown + 1.0e-4F && !rising) {
      if (places.allows(large.at, step, large.large ? apart : 0, coming)) {
        places.note(large.at, step, large.large);
        rising = true;
      } else {
        alpha = shown;
      }
    } else if (alpha < shown - 1.0e-4F) {
      rising = false;
    }
    shown = alpha;
    fx_[large.view].alpha = alpha;
  }
  largeCount_ = 0;
  // What was not let is not drawn.
  const auto end = std::remove_if(fx_.begin(), fx_.begin() + static_cast<std::ptrdiff_t>(fxCount_),
                                  [](const FxView& view) { return view.alpha <= 0.0F; });
  fxCount_ = static_cast<std::size_t>(end - fx_.begin());
}

// Within a show the brighter wins; a show that matters more wins outright.
void PackShows::light(std::size_t lamp, std::uint32_t by, float level, Tone colour,
                      float bloom) noexcept {
  LampOverride& out = lamps_[lamp];
  if (!out.on || out.by != by || level >= out.level) {
    out = {true, level, bloom, colour, by};
  }
}

namespace {

// Where a track of keys has got at a step of its show: the two keys it is
// between, how far, and its level. None before the first key.
struct KeysAt {
  const LampKey& from;
  const LampKey& to;
  float share = 0.0F;
  float level = 0.0F;
};

std::optional<KeysAt> keysAt(const Track& t, std::uint64_t age) noexcept {
  std::size_t next = 0;
  while (next < t.keys.size() && stepsOf(t.keys[next].t) <= age) {
    ++next;
  }
  if (next == 0) {
    return std::nullopt;
  }
  const LampKey& a = t.keys[next - 1];
  const LampKey& b = t.keys[std::min(next, t.keys.size() - 1)];
  const float now = static_cast<float>(static_cast<double>(age) * PackGame::kStepSeconds);
  const float u = b.t > a.t ? eased(t.ease, (now - a.t) / (b.t - a.t)) : 0.0F;
  return KeysAt{a, b, u, std::clamp(a.level + (b.level - a.level) * u, 0.0F, 1.0F)};
}

}  // namespace

float PackShows::giAhead(std::uint64_t ahead) const noexcept {
  if (spec_ == nullptr || gi_ < 0.0F) {
    return -1.0F;
  }
  const Running& running = running_[giRunning_];
  const Show& show = spec_->shows[running.show];
  const std::uint64_t length = std::max<std::uint64_t>(1, stepsOf(show.seconds));
  const std::uint64_t age = step_ - running.start + ahead;
  if (age >= length && !show.loop && !running.attract) {
    return -1.0F;
  }
  const std::optional<KeysAt> at = keysAt(show.tracks[giTrack_], age % length);
  return at ? at->level : -1.0F;
}

std::uint64_t PackShows::nextPush(std::uint64_t after) const noexcept {
  if (spec_ == nullptr || reduceMotion_) {
    return 0;
  }
  const Policy::Kick& kick = spec_->presentation.policy.kick;
  if (!kick.present || kick.flash <= 0.0F) {
    return 0;
  }
  std::uint64_t first = 0;
  for (const Running& running : running_) {
    if (!running.used) {
      continue;
    }
    const Show& show = spec_->shows[running.show];
    const std::uint64_t age = step_ - running.start;
    for (const Track& t : show.tracks) {
      if (t.kind != Track::Kind::Shake || std::min(t.units, kick.most) < kick.flash) {
        continue;
      }
      const std::uint64_t at = stepsOf(t.t);
      if (at > age + after && (first == 0 || at - age < first)) {
        first = at - age;
      }
    }
  }
  return first;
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
    if (reduceMotion_ && t.stillWithout) {
      continue;
    }
    switch (t.kind) {
      case Track::Kind::Lamps:
      case Track::Kind::Gi: {
        if (t.kind == Track::Kind::Gi && running.muted) {
          break;
        }
        const std::optional<KeysAt> at = keysAt(t, age);
        if (!at) {
          break;  // Not until its first key.
        }
        const LampKey& a = at->from;
        const LampKey& b = at->to;
        const float u = at->share;
        const float level = at->level;
        if (t.kind == Track::Kind::Gi) {
          gi_ = reduceMotion_ ? t.stillLowest + (level - t.stillLowest) * t.stillShare : level;
          giRunning_ = index;
          giTrack_ = n;
          // The track's own colour before a key's; a key's runs into the
          // next one's.
          if (t.tinted) {
            tint_ = t.colour;
          } else if (a.coloured) {
            const Tone onto = b.coloured ? b.colour : a.colour;
            tint_ = Tone{between(a.colour.red, onto.red, u), between(a.colour.green, onto.green, u),
                         between(a.colour.blue, onto.blue, u)};
          } else {
            tint_.reset();
          }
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
      case Track::Kind::Rising:
        if (within) {
          for (std::size_t i = 0; i < t.sprites.size(); ++i) {
            if (stepsOf(t.offsets[i]) <= age) {
              sprites_[t.sprites[i].sprite].frame = t.sprites[i].frames.front();
            }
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
            // In place of the sprite's own spin, and of what a show that
            // matters less asks for: they do not add up.
            out.more = valueAt(t.rpm, now, t.ease) - game.spriteRpm(s.sprite);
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
        // A large one is a flash: with less motion no oftener than the limit
        // for the whole table, and otherwise each additive one as its places
        // allow
        // (limitFlashes, which keeps `shown` and `rising` then).
        float& shown = running.alpha[n];
        const bool waits = t.additive && !reduceMotion_;
        if (waits) {
        } else if (alpha > shown + 1.0e-4F && !running.rising[n]) {
          if (t.large && reduceMotion_ && step_ < nextLargeFx_ && largeFxAt_ != step_ + 1) {
            alpha = shown;
          } else {
            running.rising[n] = true;
            if (t.large && reduceMotion_) {
              largeFxAt_ = step_ + 1;
              nextLargeFx_ = step_ + fx::kMinLargeFadeSteps;
            }
          }
        } else if (alpha < shown - 1.0e-4F) {
          running.rising[n] = false;
        }
        if (!waits) {
          shown = alpha;
        }
        const int most = spec.presentation.policy.particles;
        if (alpha <= 0.0F && waits) {
          shown = 0.0F;
          running.rising[n] = false;
        }
        if (alpha > 0.0F && fxCount_ < fx_.size() &&
            (most <= 0 || fxCount_ < static_cast<std::size_t>(most))) {
          if (waits && largeCount_ < large_.size()) {
            const float widest = std::max(t.scale.t, t.scale.v);
            large_[largeCount_++] = {
                fxCount_, index, n,
                FlashPlaces::box(t.atEvent ? *running.at : t.at,
                                 {sheet.cellWidth * widest * 0.5F, sheet.cellHeight * widest * 0.5F},
                                 spec.width, spec.height),
                alpha,
                sheet.cellWidth * widest * sheet.cellHeight * widest /
                    (spec.width * spec.height),
                t.large};
          }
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
                             t.underBalls,
                             t.coloured};
        }
        break;
      }
      case Track::Kind::Shake: {
        if (reduceMotion_) {
          break;
        }
        if (const Policy::Kick& kick = spec.presentation.policy.kick; kick.present) {
          if (begins) {
            push(kick, t, game.stepCount());
          }
          break;
        }
        if (!within) {
          break;
        }
        const Presentation& p = spec.presentation;
        const float reach = t.units * std::exp(-p.shakeDecay * share);
        const Vec2 own{reach * std::sin(kTau * t.hz * since),
                       reach * p.shakeAcross * std::cos(kTau * t.hz * p.shakeRate * since)};
        if (p.policy.present) {
          // The strongest shake wins: they do not add up.
          if (reach > shakeReach_) {
            shakeReach_ = reach;
            shake = own;
          }
        } else {
          shake = {shake.x + own.x, shake.y + own.y};
        }
        shaking = true;
        break;
      }
      case Track::Kind::Popup: {
        const std::size_t which = popup++;
        const char* const words = running.words[which].data();
        const Policy& rules = spec.presentation.policy;
        const bool still = reduceMotion_ && t.moving;
        if (rules.popupsOff || !within || *words == '\0' || (still && !rules.popupFade) ||
            (t.atEvent && !running.at) || running.muted || (t.banner && rules.banners)) {
          break;
        }
        // Small ones keep out of a great banner's way.
        if (rules.banners && active_.used && active_.priority >= 7 && show.priority <= 4) {
          break;
        }
        const PopupStyle& style = t.banner ? spec.presentation.banner : spec.presentation.scorePop;
        Vec2 at = t.atEvent ? *running.at : t.at;
        float scale = 1.0F;
        float alpha = 1.0F;
        if (!t.moves.empty() && !still) {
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
        } else if (!still) {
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
                                    running.subwords[which].data(),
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
          const Message& written = spec.messages[static_cast<std::size_t>(t.message)];
          fill(game, running, written.title, said_.title);
          fill(game, running, written.subtitle, said_.subtitle);
          fill(game, running, written.ballText, said_.ballText);
          said_.jewels = written.jewels;
          message_ = &said_;
          if (begins && written.board != BoardMode::None && !running.muted) {
            post(game, running, written);
          }
        }
        break;
      case Track::Kind::Music:
        if (begins) {
          music_ = t.sound;
        }
        break;
      case Track::Kind::Sound:
        if (begins && soundCount_ < sounds_.size()) {
          soundX_[soundCount_] = running.at ? running.at->x : -1.0F;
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
  if (shaking && (!spec.presentation.policy.present || shakeReach_ > 0.0F) &&
      (shake.x != 0.0F || shake.y != 0.0F)) {
    shake_ = shake;
  }
}

namespace {
float secondsBetween(std::uint64_t from, std::uint64_t to) noexcept {
  return static_cast<float>(static_cast<double>(to - from) * PackGame::kStepSeconds);
}
float timeOut(const Policy::Kick& kick, float seconds) noexcept {
  return std::min(kick.out, seconds * kick.outShare);
}
}  // namespace

// One push at a time. A light one begins no sooner than the design allows after
// the last. A firm one waits for no light one and starts from where that one has
// the table; soon after another firm one it comes lighter. Of two at once the
// stronger is felt.
void PackShows::push(const Policy::Kick& kick, const Track& t, std::uint64_t step) noexcept {
  const bool here = pushUnits_ > 0.0F && step == pushAt_;
  const auto within = [step](std::uint64_t at, float seconds) {
    return at != 0 && at != step + 1 && step + 1 - at < stepsOf(seconds);
  };
  float units = std::min(t.units, kick.most);
  const bool firm = kick.firm > 0.0F && units >= kick.firm;
  if (firm ? within(firmAt_, kick.firmApart)
           : pushUnits_ > 0.0F && !here && step - pushAt_ < stepsOf(kick.between)) {
    return;
  }
  if (firm && within(wholeAt_, kick.firmWhole)) {
    units = std::min(units * kick.againShare, kick.againMost);
  }
  if (here && units <= pushUnits_) {
    return;
  }
  if (firm) {
    firmAt_ = step + 1;
    if (units >= kick.firm) {
      wholeAt_ = step + 1;
    }
  }
  pushFlashes_ = pushFlashes_ || (kick.flash > 0.0F && units >= kick.flash);
  if (!here) {
    pushFrom_ = pushed(kick, step).x;
  }
  pushAt_ = step;
  pushUnits_ = units;
  pushSeconds_ = std::min(t.seconds, kick.longest);
}

void PackShows::softenPush() noexcept {
  if (spec_ == nullptr || !pushFlashes_) {
    return;
  }
  const Policy::Kick& kick = spec_->presentation.policy.kick;
  pushUnits_ = std::min(pushUnits_ * kick.againShare, kick.againMost);
  pushFlashes_ = false;
  wholeAt_ = 0;
}

Vec2 PackShows::pushed(const Policy::Kick& kick, std::uint64_t step) const noexcept {
  const float since = secondsBetween(pushAt_, step);
  if (pushUnits_ <= 0.0F || since >= pushSeconds_) {
    return {};
  }
  const float out = timeOut(kick, pushSeconds_);
  const float reach =
      since < out ? std::lerp(pushFrom_, pushUnits_, since / out)
                  : pushUnits_ * std::pow(1.0F - (since - out) / (pushSeconds_ - out), kick.back);
  return {reach, reach * kick.across};
}

void PackShows::post(const PackGame& game, const Running& running, const Message& written) {
  BoardItem item;
  item.priority = game.spec().shows[running.show].priority;
  item.mode = written.board;
  item.transition = written.transition;
  item.stripTwoPhase = written.stripTwoPhase;
  item.replacesScore = written.replacesScore;
  item.replacesWide = written.replacesWide;
  item.stripHold = written.stripHold;
  item.tube = written.tube;
  item.tubeHz = written.tubeHz;
  item.fxSheet = written.fxSheet;
  item.fxFrame = written.fxFrame;
  item.scene = written.scene;
  item.marqueeHz = written.marqueeHz;
  item.jewels = written.jewels;
  item.name = running.name;
  item.show = running.show;
  item.serial = ++serial_;
  for (const Track& t : game.spec().shows[running.show].tracks) {
    if (t.kind == Track::Kind::Message) {
      item.seconds = t.seconds;
      break;
    }
  }
  const auto say = [&](const std::string& words, BoardWords& into) {
    fill(game, running, words, filled_);
    copy(filled_, into);
  };
  if (written.replacesWide && written.wideHold > 0.0F) {
    item.seconds = written.wideHold;
  }
  // A looping show's line stays up for as long as it goes round: a little
  // over one round, so that the next one finds it still there.
  if (const Show& s = game.spec().shows[running.show]; s.loop) {
    item.seconds = std::max(item.seconds, s.seconds + 0.25F);
    item.stripHold = std::max(item.stripHold, s.seconds + 0.25F);
  }
  say(written.title, item.title);
  say(written.subtitle, item.subtitle);
  say(written.ballText, item.ballText);
  say(written.stripTitle, item.stripTitle);
  say(written.stripSubtitle, item.stripSubtitle);
  say(written.stripBadge, item.stripBadge);
  board_.post(item);
}

void PackShows::banner(const PackGame& game) {
  const TableSpec& spec = game.spec();
  const Policy& policy = spec.presentation.policy;
  if (!policy.banners) {
    return;
  }
  const std::uint64_t step = game.stepCount();
  const auto lasts = [&](const Banner& b) {
    return std::max<std::uint64_t>(1, stepsOf(std::max(b.track->seconds, policy.minHold)));
  };
  if (active_.used && step + 1 - active_.began >= lasts(active_)) {
    active_.used = false;
    bannerFree_ = step + stepsOf(policy.gap);
  }
  // The one waiting that matters most, and has not gone stale.
  Banner* next = nullptr;
  for (Banner& b : waiting_) {
    b.used = b.used && step <= b.ready + stepsOf(policy.stale);
    if (b.used && b.ready <= step &&
        (next == nullptr || b.priority > next->priority ||
         (b.priority == next->priority && b.serial < next->serial))) {
      next = &b;
    }
  }
  if (next != nullptr &&
      ((!active_.used && step >= bannerFree_) || (active_.used && next->priority > active_.priority))) {
    active_ = *next;
    active_.began = step + 1;
    next->used = false;
  }
  if (!active_.used || popupCount_ >= popups_.size()) {
    ducked_ = 0.0F;
    return;
  }
  const Track& t = *active_.track;
  const PopupStyle& style = spec.presentation.banner;
  const std::uint64_t age = step + 1 - active_.began;
  const float share =
      std::clamp(static_cast<float>(age) / static_cast<float>(lasts(active_)), 0.0F, 1.0F);
  Vec2 at = t.atEvent && active_.at ? *active_.at : t.at;
  float scale = 1.0F;
  float alpha = 1.0F;
  const bool still = reduceMotion_;
  if (!still) {
    if (share < style.popIn) {
      scale = style.startScale +
              (style.overshoot - style.startScale) * eased(Ease::OutCubic, share / style.popIn);
    } else if (share < style.settle) {
      scale = style.overshoot + (1.0F - style.overshoot) * (share - style.popIn) /
                                    (style.settle - style.popIn);
    }
    at.y -= t.rise * eased(Ease::OutQuad, share);
  } else {
    alpha = std::min(alpha, static_cast<float>(age) * kSoftRise);
  }
  if (share > style.fadeFrom) {
    alpha = std::min(alpha, (1.0F - share) / (1.0F - style.fadeFrom));
  }
  // A ball near the words is to be seen through them.
  const float letters = static_cast<float>(std::string_view(active_.words.data()).size());
  const float half = std::min(spec.width - 2.0F * policy.margin, letters * t.size * 0.62F) * 0.5F;
  const float top = at.y - t.size * 0.65F;
  const float bottom =
      at.y + t.size * 0.65F + (active_.subwords[0] != '\0' ? t.size * style.subSize * 1.2F : 0.0F);
  bool near = false;
  for (std::size_t slot = 0; slot < kMaxBalls; ++slot) {
    if (const auto ball = game.ballAt(slot)) {
      const float dx = std::max(0.0F, std::abs(ball->position.x - at.x) - half);
      const float dy =
          std::max({0.0F, top - ball->position.y, ball->position.y - bottom});
      near = near || std::hypot(dx, dy) <= policy.near;
    }
  }
  const float over = near ? policy.duckIn : policy.duckOut;
  const float by =
      over > 0.0F ? static_cast<float>(PackGame::kStepSeconds) / over : 1.0F;
  ducked_ = std::clamp(ducked_ + (near ? by : -by), 0.0F, 1.0F);
  alpha = std::min(alpha, policy.opacity + (policy.duck - policy.opacity) * ducked_);
  if (alpha > 0.0F && scale > 0.0F) {
    popups_[popupCount_++] = {active_.words.data(),
                              active_.subwords.data(),
                              at,
                              t.size * scale,
                              t.size * scale * style.subSize,
                              alpha,
                              t.colour,
                              t.accent,
                              style.pill,
                              popups_.size() - 1,
                              active_.serial};
  }
}

void PackTrail::Streak::startAt(Vec2 front, float behind) {
  if (points.empty() || (points.front().at.x == front.x && points.front().at.y == front.y)) {
    return;
  }
  RibbonPoint tip = points.front();
  tip.at = front;
  tip.age = behind;
  std::erase_if(points, [behind](const RibbonPoint& p) { return p.age <= behind; });
  points.insert(points.begin(), tip);
}

void PackTrail::ribbon(const PackGame& game, const Track* show) {
  const TableSpec& spec = game.spec();
  const Ribbon& r = spec.presentation.ribbon;
  const float jump = spec.ballRadius * 3.0F;
  const auto step = static_cast<float>(PackGame::kStepSeconds);
  const auto which = static_cast<std::size_t>(game.trailStage());
  const Ribbon::Stage* const stage =
      game.trailStage() >= 0 && which < r.stages.size() ? &r.stages[which] : nullptr;
  float seconds = r.seconds * (stage != nullptr ? stage->durationMul : 1.0F);
  float strength = stage != nullptr ? stage->alphaMul : 1.0F;
  if (reduceMotion_) {
    seconds *= r.calmDuration;
    strength *= r.calmAlpha;
  }
  streakCount_ = 0;
  for (std::size_t slot = 0; slot < kMaxBalls; ++slot) {
    const std::optional<Ball> ball = game.ballAt(slot);
    std::size_t& count = counts_[slot];
    if (!ball || ball->alpha <= 0.0F) {
      count = 0;
      continue;
    }
    std::size_t& head = heads_[slot];
    auto& history = history_[slot];
    const auto phase = static_cast<std::size_t>(ball->launcher);
    if (std::exchange(phases_[slot], ball->launcher) != ball->launcher &&
        static_cast<int>(phase) == r.freshAt) {
      count = 0;
    }
    float moved = 0.0F;
    if (count > 0) {
      moved = std::hypot(ball->shown.x - history[head].x, ball->shown.y - history[head].y);
      if (moved > jump) {
        count = 0;
        moved = 0.0F;
      }
    }
    head = (head + 1) % kHistory;
    history[head] = ball->shown;
    count = std::min(count + 1, kHistory);

    const float speed = moved / step;
    float seen = 0.0F;
    if (speed > r.minSpeed) {
      seen = r.fullSpeed > r.minSpeed
                 ? std::min(1.0F, (speed - r.minSpeed) / (r.fullSpeed - r.minSpeed))
                 : 1.0F;
    }
    if (show != nullptr && moved > 0.0F) {
      seen = 1.0F;
    }
    if (seen <= 0.0F || seconds <= 0.0F || count < 2 || !r.phases[phase]) {
      continue;
    }
    RibbonTone tone = stage != nullptr ? stage->tone : r.deck;
    tone.alpha = r.deck.alpha;
    if (ball->rail >= 0 && static_cast<std::size_t>(ball->rail) < r.rails.size()) {
      const auto at = static_cast<std::size_t>(ball->rail);
      tone = ball->joined ? r.joins[at] : r.rails[at];
    } else if (ball->level > 0) {
      tone = r.ramp;
    }
    if (game.multiball() && !r.multiball.empty()) {
      tone = r.multiball[slot % r.multiball.size()];
    }
    if (show != nullptr) {
      tone.outer = show->colour;
    }
    Streak& streak = streaks_[streakCount_++];
    streak.slot = slot;
    streak.core = tone.core;
    streak.outer = tone.outer;
    streak.alpha = std::clamp(tone.alpha * seen * strength * ball->alpha, 0.0F, 1.0F);
    streak.additive = r.additive;
    streak.level = ball->level;
    streak.zLayer = ball->zLayer + r.zOffset;
    streak.points.clear();
    const auto add = [&](Vec2 at, float age) {
      const float thin = std::pow(std::max(0.0F, 1.0F - age / seconds), r.taper) * ball->scale;
      streak.points.push_back({at, r.coreWidth * 0.5F * thin, r.outerWidth * 0.5F * thin, age});
    };
    // Back through the steps remembered, between them where a moment falls,
    // and filled in so that no two points lie further apart than the data says.
    const float oldest = static_cast<float>(count - 1) * step;
    Vec2 was = history[head];
    float wasAge = 0.0F;
    add(was, 0.0F);
    for (int k = 1; k < r.maxPoints; ++k) {
      const float age = std::min({static_cast<float>(k) * r.sampleSeconds, seconds, oldest});
      if (age <= wasAge) {
        break;
      }
      const auto back = static_cast<std::size_t>(age / step);
      const float u = age / step - static_cast<float>(back);
      const Vec2 a = history[(head + kHistory - back) % kHistory];
      const Vec2 b = history[(head + kHistory - std::min(back + 1, count - 1)) % kHistory];
      const Vec2 at{std::lerp(a.x, b.x, u), std::lerp(a.y, b.y, u)};
      const int parts = std::max(
          1, static_cast<int>(std::ceil(std::hypot(at.x - was.x, at.y - was.y) / r.spacing)));
      for (int i = 1; i <= parts; ++i) {
        const float v = static_cast<float>(i) / static_cast<float>(parts);
        add({std::lerp(was.x, at.x, v), std::lerp(was.y, at.y, v)}, std::lerp(wasAge, age, v));
      }
      was = at;
      wasAge = age;
    }
  }
}

void PackTrail::observe(const PackGame& game, const Track* show) {
  const TableSpec& spec = game.spec();
  const Trail& trail = spec.presentation.trail;
  count_ = 0;
  if (spec.presentation.ribbon.present) {
    ribbon(game, show);
    return;
  }
  streakCount_ = 0;
  if (reduceMotion_) {
    reset();
    return;
  }
  // Farther in a step than any ball rolls: it has been put somewhere else.
  const float jump = spec.ballRadius * 3.0F;
  const std::size_t stride = static_cast<std::size_t>(std::max<std::uint64_t>(
      1, stepsOf(trail.sampleSeconds)));
  const auto which = static_cast<std::size_t>(game.trailStage());
  const Trail::Stage* const stage =
      game.trailStage() >= 0 && which < trail.stages.size() ? &trail.stages[which] : nullptr;
  const float strength = stage != nullptr ? stage->alpha : trail.alpha;
  for (std::size_t slot = 0; slot < kMaxBalls; ++slot) {
    const std::optional<Ball> ball = game.ballAt(slot);
    std::size_t& count = counts_[slot];
    if (!ball) {
      count = 0;
      continue;
    }
    if (ball->alpha <= 0.0F) {
      count = 0;  // Out of sight: no trail to it.
      continue;
    }
    std::size_t& head = heads_[slot];
    auto& history = history_[slot];
    float moved = 0.0F;
    if (count > 0) {
      moved = std::hypot(ball->shown.x - history[head].x, ball->shown.y - history[head].y);
      if (moved > jump) {
        count = 0;
      }
    }
    head = (head + 1) % kHistory;
    history[head] = ball->shown;
    count = std::min(count + 1, kHistory);

    Tone colour = stage != nullptr ? stage->colour : trail.colour;
    int samples = stage != nullptr ? stage->samples : trail.samples;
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
                         strength * near,
                         colour,
                         additive,
                         ball->level};
      dots_[count_ - 1].zLayer = ball->zLayer;
    }
  }
}

}  // namespace pinball::pack
