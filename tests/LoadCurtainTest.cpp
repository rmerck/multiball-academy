// The way from the menu to a table, against the designed times
// (tools/art/interface/ui.json, motion.screen_transitions.table_launch).
#include <cmath>

#include "Check.hpp"
#include "Suites.hpp"
#include "core/pack/LoadCurtain.hpp"

namespace {

using pinball::pack::LoadCurtain;
using Load = LoadCurtain::Load;

constexpr double kStep = 0.01;

struct Run {
  double curtain = -1.0;  // When each thing happened, in seconds.
  double label = -1.0;
  double labelGone = -1.0;
  double reveal = -1.0;
  double done = -1.0;
  int presses = 0;
  int curtains = 0;
  bool failed = false;
};

// A load that ends as `outcome` after `seconds`.
Run run(double seconds, Load outcome, bool reduceMotion = false) {
  LoadCurtain c;
  c.start(reduceMotion);
  Run r;
  for (int i = 0; i < 1000 && c.active(); ++i) {
    const double t = i * kStep;
    const unsigned events = c.step(i == 0 ? 0.0 : kStep, t + 1e-9 >= seconds ? outcome : Load::Pending);
    if ((events & LoadCurtain::kPressSound) != 0) {
      ++r.presses;
    }
    if ((events & LoadCurtain::kCurtainSound) != 0) {
      ++r.curtains;
      r.curtain = t;
    }
    if ((events & LoadCurtain::kReveal) != 0) {
      r.reveal = t;
      r.failed = c.failed();
    }
    if (c.view().label > 0.0F && r.label < 0.0) {
      r.label = t;
    }
    if (r.label >= 0.0 && r.labelGone < 0.0 && c.view().label <= 0.0F) {
      r.labelGone = t;
    }
    if (!c.active()) {
      r.done = t;
    }
  }
  return r;
}

bool near(double a, double b) { return std::abs(a - b) <= 0.025; }

void testFastLoad() {
  const Run r = run(0.0, Load::Ready);
  CHECK(r.presses == 1);
  CHECK(r.curtains == 1);
  CHECK(near(r.curtain, 0.14));
  // Closed at 0.50 and held 0.28 however fast the load was; no words.
  CHECK(near(r.reveal, 0.78));
  CHECK(r.label < 0.0);
  CHECK(near(r.done, 1.12));
  CHECK(!r.failed);
}

// card_punch_bloom runs from 0.08 to 0.48 s, and not with reduced motion.
void testPunch() {
  LoadCurtain c;
  c.start(false);
  float at = 0.0F;
  double t = 0.0;
  const auto to = [&](double when) {
    for (; t + 1e-9 < when; t += kStep) {
      (void)c.step(kStep, Load::Pending);
    }
    return c.view().punch;
  };
  CHECK(to(0.07) == 0.0F);
  at = to(0.28);
  CHECK(at > 0.45F && at < 0.55F);
  CHECK(to(0.49) == 1.0F);
  c.start(true);
  t = 0.0;
  CHECK(to(0.20) == 0.0F);
}

void testSlowLoad() {
  // Ready before the words are due: none.
  const Run quick = run(0.82, Load::Ready);
  CHECK(quick.label < 0.0);
  CHECK(near(quick.reveal, 0.82));
  // Words 0.35 after closing, held 0.40 though the load ended at once.
  const Run r = run(0.90, Load::Ready);
  CHECK(near(r.label, 0.86));
  CHECK(near(r.reveal, 0.85 + 0.40 + 0.12));
  CHECK(near(r.done, r.reveal + 0.34));
  const Run slow = run(3.0, Load::Ready);
  CHECK(near(slow.reveal, 3.12));
}

void testFailure() {
  const Run r = run(0.0, Load::Failed);
  CHECK(r.failed);
  CHECK(near(r.reveal, 0.78 + 0.12));
  CHECK(near(r.done, r.reveal + 0.28));
}

void testReduceMotion() {
  const Run r = run(0.0, Load::Ready, true);
  CHECK(near(r.curtain, 0.0));
  CHECK(near(r.reveal, 0.22 + 0.25));
  CHECK(near(r.done, 0.22 + 0.25 + 0.22));
  LoadCurtain c;
  c.start(true);
  for (int i = 0; i < 40; ++i) {
    (void)c.step(kStep, Load::Pending);
    CHECK(!c.view().wings);
    CHECK(c.view().degrees == 0.0F && c.view().scale == 1.0F && c.view().ring < 0.0F);
  }
}

void testWings() {
  LoadCurtain c;
  c.start(false);
  CHECK(!c.view().wings);
  (void)c.step(0.50, Load::Pending);
  CHECK(c.view().wings && c.view().covered);
  CHECK(c.view().leftX == 0.0F && c.view().rightX == 0.5F);
  (void)c.step(0.25, Load::Pending);
  CHECK(std::abs(c.view().degrees - 90.0F) < 1.0F);
  c.stop();
  CHECK(!c.active());
  CHECK(c.step(kStep, Load::Ready) == 0);
}

}  // namespace

void testLoadCurtain() {
  testFastLoad();
  testPunch();
  testSlowLoad();
  testFailure();
  testReduceMotion();
  testWings();
}
