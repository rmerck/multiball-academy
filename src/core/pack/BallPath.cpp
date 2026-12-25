#include "core/pack/BallPath.hpp"

#include <algorithm>
#include <array>
#include <charconv>
#include <cmath>

#include "core/pack/Reader.hpp"

namespace pinball::pack {

namespace {

float between(float a, float b, float u) noexcept { return a + (b - a) * u; }

// "#RRGGBB".
Tone tone(Reader& r, const Json& v, std::string_view what) {
  const std::string_view hex = v.string();
  std::uint32_t value = 0;
  if (hex.size() == 7 && hex.front() == '#') {
    const auto [end, failed] = std::from_chars(hex.data() + 1, hex.data() + hex.size(), value, 16);
    if (failed == std::errc() && end == hex.data() + hex.size()) {
      return {static_cast<std::uint8_t>(value >> 16U), static_cast<std::uint8_t>(value >> 8U),
              static_cast<std::uint8_t>(value)};
    }
  }
  r.fail(std::string(what) + ": not a colour");
  return {};
}

BallVisuals readVisuals(Reader& r, const Json& v) {
  BallVisuals out;
  if (v.isNull()) {
    return out;
  }
  out.present = true;
  const auto number = [&](std::string_view key, double fallback, double most) {
    return r.optional(v[key], key, fallback, 0.0, most);
  };
  const auto point = [&](std::string_view key) {
    return v[key].isNull() ? Vec2{} : r.point(v[key], key);
  };
  out.contrastRim = number("darkContrastRimPx", 0.0, 20.0);
  out.shadowOffset = point("shadowOffsetUnits");
  out.shadowAlpha = number("shadowAlpha", 0.0, 1.0);
  out.shadowBlur = number("shadowBlurUnits", 0.0, 100.0);
  out.elevatedScale = number("elevatedScale", 1.0, 4.0);
  out.elevatedShadowOffset = v["elevatedShadowOffsetUnits"].isNull()
                                 ? out.shadowOffset
                                 : point("elevatedShadowOffsetUnits");
  out.elevatedShadowAlpha = number("elevatedShadowAlpha", static_cast<double>(out.shadowAlpha), 1.0);
  out.elevatedShadowBlur = number("elevatedShadowBlurUnits", static_cast<double>(out.shadowBlur), 100.0);
  out.elevatedHighlightLift = number("elevatedHighlightLift", 0.0, 1.0);
  out.belowDeckMinScale = number("belowDeckMinScale", 1.0, 4.0);
  out.belowDeckShadowAlpha = number("belowDeckShadowAlpha", 0.0, 1.0);
  out.shadowZLayerOffset = static_cast<int>(
      r.optional(v["shadowZLayerOffset"], "shadowZLayerOffset", 0.0, -100.0, 0.0));
  return out;
}

void readRail(Reader& r, const Json& v, Element& e) {
  if (const Json& z = v["joinZ"]; !z.isNull()) {
    e.joinZ = r.number(z, "rail.joinZ", -0.45, 1.0);
  }
  if (const Json& z = v["pathZ"]; !z.isNull()) {
    for (const Json& each : z.items()) {
      e.pathZ.push_back(r.number(each, "rail.pathZ", -0.45, 1.0));
    }
    if (e.pathZ.size() != e.points.size()) {
      r.fail("rail '" + e.id + "': pathZ and points differ in length");
      e.pathZ.clear();
    }
  }
  for (const Json& c : v["coveredSegments"].items()) {
    Covered out;
    const int last = static_cast<int>(e.points.size()) - 1;
    out.from = r.integer(c["fromIndex"], "covered.fromIndex", 0, 0, last);
    out.to = r.integer(c["toIndex"], "covered.toIndex", last, out.from, last);
    if (!c["ballTint"].isNull()) {
      out.tint = tone(r, c["ballTint"], "covered.ballTint");
      out.mix = r.optional(c["ballTintMix"], "covered.ballTintMix", 0.0, 0.0, 1.0);
    }
    out.brightness = r.optional(c["brightnessMul"], "covered.brightnessMul", 1.0, 0.0, 4.0);
    e.covered.push_back(out);
  }
}

float number(Reader& r, const Json& v, const char* key, double fallback, double low,
             double high) {
  return r.optional(v[key], key, fallback, low, high);
}

std::vector<CurveKey> readCurve(Reader& r, const Json& v, std::string_view key) {
  std::vector<CurveKey> out;
  for (const Json& each : v.items()) {
    out.push_back({r.number(each["t"], "curve.t", 0.0, 1.0),
                   r.number(each[key], "curve value", -100000.0, 100000.0)});
  }
  if (!std::ranges::is_sorted(out, {}, &CurveKey::t)) {
    r.fail("a curve's times do not run forwards");
  }
  return out;
}

PathFx readFx(Reader& r, const Json& v, const TableSpec& spec) {
  PathFx fx;
  const std::string name = r.text(v["sheet"], "fx.sheet");
  const auto sheet = std::ranges::find(spec.sheets, name, &Sheet::id);
  if (sheet == spec.sheets.end()) {
    r.fail("fx sheet that is not there: " + name);
    return fx;
  }
  fx.sheet = static_cast<int>(sheet - spec.sheets.begin());
  for (const Json& frame : v["frames"].items()) {
    const auto at = std::ranges::find(sheet->frames, frame.string());
    if (at == sheet->frames.end()) {
      r.fail("fx frame that is not there: " + std::string(frame.string()));
    } else {
      fx.frames.push_back(static_cast<int>(at - sheet->frames.begin()));
    }
  }
  if (fx.frames.empty()) {
    r.fail("fx without a frame");
  }
  if (!v["color"].isNull()) {
    fx.colour = tone(r, v["color"], "fx.color");
  }
  if (!v["pos"].isNull()) {
    fx.at = r.point(v["pos"], "fx.pos");
  }
  fx.scaleStart = number(r, v, "scaleStart", 1.0, 0.0, 100.0);
  fx.scaleEnd = number(r, v, "scaleEnd", static_cast<double>(fx.scaleStart), 0.0, 100.0);
  fx.alphaStart = number(r, v, "alphaStart", 1.0, 0.0, 1.0);
  fx.alphaEnd = number(r, v, "alphaEnd", 0.0, 0.0, 1.0);
  fx.seconds = number(r, v, "durationSec", 0.2, 0.001, 30.0);
  fx.additive = v["blend"].string() == "additive";
  fx.zLayer = r.integer(v["zLayer"], "fx.zLayer", 90, 0, 100);
  return fx;
}

// A sound the table has not got is said, and left unheard.
std::string readSoundName(Reader& r, const Json& v, TableSpec& spec) {
  std::string name = r.text(v, "sound", false);
  if (!name.empty() && std::ranges::find(spec.sounds, name, &SoundFile::name) == spec.sounds.end()) {
    spec.warnings.push_back("ball path: no sound named " + name);
  }
  return name;
}

std::vector<PathEvent> readEvents(Reader& r, const Json& v, TableSpec& spec) {
  std::vector<PathEvent> out;
  for (const Json& e : v.items()) {
    PathEvent event;
    event.t = r.number(e["t"], "event.t", 0.0, 1.0);
    event.sound = readSoundName(r, e["sound"], spec);
    event.gain = number(r, e, "gain", 1.0, 0.0, 4.0);
    if (!e["fx"].isNull()) {
      event.fx = readFx(r, e["fx"], spec);
    }
    if (const Json& pulse = e["lampPulse"]; !pulse.isNull()) {
      LampPulse p;
      for (const Json& id : pulse["ids"].items()) {
        const int lamp = spec.findLamp(id.string());
        if (lamp < 0) {
          r.fail("lampPulse names a lamp that is not there: " + std::string(id.string()));
        } else {
          p.lamps.push_back(lamp);
        }
      }
      if (!pulse["color"].isNull()) {
        p.colour = tone(r, pulse["color"], "lampPulse.color");
      }
      p.peak = number(r, pulse, "peak", 1.0, 0.0, 1.0);
      p.seconds = number(r, pulse, "durationSec", 0.2, 0.001, 30.0);
      event.lamps = std::move(p);
    }
    out.push_back(std::move(event));
  }
  return out;
}

Ease readEase(Reader& r, const Json& v) {
  constexpr std::array<std::pair<std::string_view, Ease>, 12> kNames{{
      {"linear", Ease::Linear},         {"gravityArc", Ease::Linear},
      {"easeInQuad", Ease::In},         {"easeOutQuad", Ease::OutQuad},
      {"easeInQuart", Ease::InQuart},   {"easeInCubic", Ease::InCubic},
      {"easeOutCubic", Ease::OutCubic}, {"easeInOutCubic", Ease::InOutCubic},
      {"easeOutBack", Ease::OutBack},   {"easeInOutSine", Ease::InOutSine},
      {"easeInSine", Ease::InSine},     {"easeOutSine", Ease::OutSine},
  }};
  if (v.isNull()) {
    return Ease::Linear;
  }
  const auto found =
      std::ranges::find(kNames, v.string(), &std::pair<std::string_view, Ease>::first);
  if (found == kNames.end()) {
    r.fail("easing not known: " + std::string(v.string()));
    return Ease::Linear;
  }
  return found->second;
}

Handover readHandover(Reader& r, const Json& v, TableSpec& spec) {
  Handover h;
  if (v.isNull()) {
    return h;
  }
  h.present = true;
  h.seconds = number(r, v, "durationSec", 0.0, 0.0, 30.0);
  h.preserveSpeed = v["speedMode"].string() == "preserveEntrySpeed";
  h.minSpeed = number(r, v, "minSpeedUnitsPerSec", 0.0, 0.0, 100000.0);
  h.maxSpeed = number(r, v, "maxSpeedUnitsPerSec", 100000.0,
                      static_cast<double>(h.minSpeed), 100000.0);
  h.maxDrop = number(r, v, "maxDropDistanceUnits", 0.0, 0.0, 100000.0);
  h.ease = readEase(r, v["easing"]);
  h.continues = v["continueFromVelocity"].boolean();
  for (const Json& p : v["waypoints"].items()) {
    h.way.push_back(r.point(p, "waypoints"));
  }
  if (h.way.size() > 256) {
    r.fail("too many waypoints");
  }
  h.drift = number(r, v, "velocityDriftScale", 1.0, 0.0, 4.0);
  h.blend = v["entryVelocityBlend"].string() == "preserveEntryVelocity";
  if (!v["ejectStartPoint"].isNull()) {
    h.start = r.point(v["ejectStartPoint"], "ejectStartPoint");
  }
  if (!v["targetPoint"].isNull()) {
    h.target = r.point(v["targetPoint"], "targetPoint");
  }
  h.z = readCurve(r, v["zCurve"], "z");
  h.zLayer = readCurve(r, v["zLayerCurve"], "zLayer");
  h.scale = readCurve(r, v["scaleCurve"], "scale");
  h.alpha = readCurve(r, v["alphaCurve"], "alpha");
  for (const Json& k : v["tintCurve"].items()) {
    h.tint.push_back({r.number(k["t"], "tint.t", 0.0, 1.0), tone(r, k["color"], "tint.color"),
                      r.number(k["mix"], "tint.mix", 0.0, 1.0)});
  }
  if (const Json& clip = v["clipCircle"]; !clip.isNull()) {
    h.clipCenter = r.point(clip["center"], "clipCircle.center");
    h.clipRadius = r.number(clip["radius"], "clipCircle.radius", 0.0, 100000.0);
    h.clipUntil = number(r, clip, "activeUntilT", 1.0, 0.0, 1.0);
  }
  if (const Json& settle = v["settleBounce"]; !settle.isNull()) {
    h.settleSeconds = number(r, settle, "durationSec", 0.0, 0.0, 5.0);
    h.settleScale = number(r, settle, "scaleBounce", 1.0, 0.0, 4.0);
  }
  h.events = readEvents(r, v["events"], spec);
  if (v["applyPlayfieldGravity"].boolean()) {
    h.gravity = number(r, v, "gravityUnitsPerSec2", 0.0, 0.0, 100000.0);
  }
  h.finishY = number(r, v, "finishPastY", 0.0, 0.0, 100000.0);
  h.maxSeconds = number(r, v, "maxDurationSec", 0.0, 0.0, 30.0);
  return h;
}

// Where along `points` the nearest point to `to` lies, at or past `after`.
float nearestAlong(const std::vector<Vec2>& points, Vec2 to, float after) noexcept {
  float best = after;
  float bestGap = -1.0F;
  float begins = 0.0F;
  for (std::size_t i = 0; i + 1 < points.size(); ++i) {
    const Vec2 a = points[i];
    const Vec2 b = points[i + 1];
    const float dx = b.x - a.x;
    const float dy = b.y - a.y;
    const float length = std::sqrt(dx * dx + dy * dy);
    if (length > 0.0F && begins + length > after) {
      const float least = std::clamp((after - begins) / length, 0.0F, 1.0F);
      const float u =
          std::clamp(((to.x - a.x) * dx + (to.y - a.y) * dy) / (length * length), least, 1.0F);
      const float gx = a.x + dx * u - to.x;
      const float gy = a.y + dy * u - to.y;
      const float gap = gx * gx + gy * gy;
      if (bestGap < 0.0F || gap < bestGap) {
        bestGap = gap;
        best = begins + length * u;
      }
    }
    begins += length;
  }
  return best;
}

Rollback readRollback(Reader& r, const Json& v, TableSpec& spec) {
  Rollback out;
  if (v.isNull() || !v["keepBallZLayerUntilClear"].boolean(true)) {
    return out;
  }
  out.present = true;
  out.clear = r.number(v["clearDistancePastEntryUnits"], "clearDistancePastEntryUnits", 0.0, 10000.0);
  out.dropStart = number(r, v, "zDropStartUnits", 0.0, 0.0, 10000.0);
  out.startZ = number(r, v, "startZ", 0.0, -0.45, 1.0);
  out.endZ = number(r, v, "endZ", 0.0, -0.45, 1.0);
  out.deckZLayer = r.integer(v["deckZLayer"], "deckZLayer", 20, 0, 100);
  out.landingSound = readSoundName(r, v["landingSound"], spec);
  return out;
}

HoleHandling readHole(Reader& r, const Json& v, TableSpec& spec) {
  HoleHandling out;
  if (v.isNull()) {
    return out;
  }
  out.present = true;
  out.capture = readHandover(r, v["capture"], spec);
  out.eject = readHandover(r, v["eject"], spec);
  out.deckCapture = readHandover(r, v["deckCapture"], spec);
  out.deckUnderSeconds =
      number(r, v, "deckUndergroundHoldDurationSec", 0.0, 0.0, 600.0);
  const Json& under = v["undergroundHold"];
  out.hidden = under["ballHidden"].boolean(true);
  out.undergroundEvents = readEvents(r, under["events"], spec);
  out.travelSound = readSoundName(r, under["travelSound"], spec);
  out.underSeconds = number(r, under, "durationSec", 0.0, 0.0, 600.0);
  // A sign for the far end, unless an event of the hold already shows one.
  if (!under["destinationFx"].isNull() &&
      std::ranges::none_of(out.undergroundEvents,
                           [](const PathEvent& e) { return e.fx.has_value(); })) {
    out.underFx = readFx(r, under["destinationFx"], spec);
    out.underFxAt = number(r, under, "destinationTelegraphStartFrac", 0.0, 0.0, 1.0);
  }
  if (const Json& arrival = v["subwayArrival"]; !arrival.isNull()) {
    out.arrival = true;
    out.arrivalEject = readHandover(r, arrival["eject"], spec);
    out.arrivalEvents = readEvents(r, arrival["events"], spec);
    // The wait before the lift, under whichever name it is given its events.
    for (const char* key : {"telegraph", "telegraphHold"}) {
      const Json& wait = arrival[key];
      for (PathEvent& e : readEvents(r, wait["events"], spec)) {
        out.arrivalEvents.push_back(std::move(e));
      }
      if (!wait["durationSec"].isNull()) {
        out.arrivalSeconds = number(r, wait, "durationSec", 0.0, 0.0, 30.0);
      }
      if (!wait["destinationFx"].isNull()) {
        out.destinationFx = readFx(r, wait["destinationFx"], spec);
      }
    }
    if (!arrival["destinationFx"].isNull()) {
      out.destinationFx = readFx(r, arrival["destinationFx"], spec);
    }
  }
  if (!out.destinationFx && !v["destinationFx"].isNull()) {
    out.destinationFx = readFx(r, v["destinationFx"], spec);
  }
  out.dedupeWithRamp = v["dedupeWithIncomingRampExit"].boolean();
  return out;
}

ServeWell readWell(Reader& r, const Json& v, const TableSpec& spec) {
  ServeWell well;
  if (v.isNull()) {
    return well;
  }
  // The importer names a toy's layer's sprite after its sheet.
  auto sprite = std::ranges::find(spec.sprites, r.text(v["sheet"], "sheet"), &Sprite::id);
  if (sprite == spec.sprites.end()) {
    sprite = std::ranges::find(spec.sprites, r.text(v["toyId"], "toyId"), &Sprite::id);
  }
  const auto sheet = sprite == spec.sprites.end()
                         ? spec.sheets.end()
                         : std::ranges::find(spec.sheets, sprite->image, &Sheet::image);
  if (sheet == spec.sheets.end()) {
    r.fail("wellAnimation: no toy with that sheet");
    return well;
  }
  const auto frame = [&](const Json& name) {
    const auto it = std::ranges::find(sheet->frames, r.text(name, "wellAnimation frame"));
    if (it == sheet->frames.end()) {
      r.fail("wellAnimation: no picture of that name");
      return 0;
    }
    return static_cast<int>(it - sheet->frames.begin());
  };
  well.sprite = static_cast<int>(sprite - spec.sprites.begin());
  well.rest = frame(v["defaultFrame"]);
  constexpr std::array<const char*, 3> kMoments{"onServeStart", "onBallOnRod", "onLaunch"};
  for (std::size_t i = 0; i < kMoments.size(); ++i) {
    for (const Json& key : v[kMoments[i]].items()) {
      well.lists[i].push_back({number(r, key, "tSec", 0.0, 0.0, 60.0), frame(key["frame"])});
    }
  }
  return well;
}

BallServe readServe(Reader& r, const Json& v, TableSpec& spec) {
  BallServe out;
  if (v.isNull()) {
    return out;
  }
  out.present = true;
  out.well = readWell(r, v["wellAnimation"], spec);
  out.delaySeconds = number(r, v, "postDrainDelaySec", 0.0, 0.0, 10.0);
  // The way in from the trough is the part that is a hand-over, whatever it
  // is called; or the whole.
  if (!v["durationSec"].isNull()) {
    out.roll = readHandover(r, v, spec);
  }
  for (const auto& [name, value] : v.members()) {
    if (name != "autoLaunchSequence" && !value["durationSec"].isNull()) {
      out.roll = readHandover(r, value, spec);
    }
  }
  if (const Json& a = v["autoLaunchSequence"]; !a.isNull()) {
    out.autoLaunch = true;
    out.autoServeSeconds = number(r, a, "serveDurationSec", 0.0, 0.0, 10.0);
    out.autoPullSeconds = number(r, a, "autoPullDurationSec", 0.0, 0.0, 10.0);
    out.autoPullFrac = number(r, a, "autoPullFrac", 0.0, 0.0, 1.0);
    out.autoSound = readSoundName(r, a["serveSound"], spec);
    out.autoPullEase = readEase(r, a["autoPullEasing"]);
  }
  return out;
}

PlungerWays readPlunger(Reader& r, const Json& v, TableSpec& spec) {
  PlungerWays p;
  if (v.isNull()) {
    return p;
  }
  p.present = true;
  p.restCenter = r.point(v["ballRestCenter"], "ballRestCenter");
  p.maxFollow = number(r, v, "maxFollowUnits", 0.0, 0.0, 10000.0);
  p.springBottom = number(r, v, "springAnchorBottomY", 0.0, -100000.0, 100000.0);
  p.springTop = number(r, v, "springRestTopY", 0.0, -100000.0, 100000.0);
  p.springLeast = number(r, v, "springMinHeightUnits", 0.0, 0.0, 10000.0);
  if (const Json& glow = v["springTensionGlow"];
      !glow.isNull() && glow["enabled"].boolean(true)) {
    p.glow = tone(r, glow["color"], "springTensionGlow.color");
    p.glowFrom = number(r, glow, "startPullFrac", 0.0, 0.0, 1.0);
    p.glowAlpha = number(r, glow, "maxAlpha", 0.0, 0.0, 1.0);
    p.glowCalm = number(r, glow, "reduceMotionAlphaMul", 0.4, 0.0, 1.0);
  }
  if (const Json& ticks = v["pullTicks"]; !ticks.isNull()) {
    for (const Json& t : ticks["thresholds"].items()) {
      p.ticks.push_back(r.number(t, "pullTicks.thresholds", 0.0, 1.0));
    }
    p.tickSound = readSoundName(r, ticks["sound"], spec);
    p.tickGain = number(r, ticks, "gain", 1.0, 0.0, 4.0);
    p.tickPitch = number(r, ticks, "pitchStart", 1.0, 0.1, 4.0);
    p.tickStep = number(r, ticks, "pitchStep", 0.0, -1.0, 1.0);
  }
  if (const Json& tap = v["shortTapPull"]; !tap.isNull()) {
    p.tapFrac = number(r, tap, "pullFrac", 0.0, 0.0, 1.0);
    p.tapSeconds = number(r, tap, "drawDurationSec", 0.0, 0.0, 1.0);
    p.tapEase = readEase(r, tap["easing"]);
  }
  const Json& strike = v["releaseStrike"];
  p.matchSpeed = strike["durationMode"].string() == "matchLaunchSpeed";
  p.slope = number(r, strike, "terminalSlopeFactor", 1.5707963, 0.0, 100.0);
  p.minSeconds = number(r, strike, "minDurationSec", 0.0, 0.0, 1.0);
  p.maxSeconds = number(r, strike, "maxDurationSec", 1.0, static_cast<double>(p.minSeconds), 1.0);
  p.seconds = number(r, strike, strike["durationSec"].isNull() ? "fallbackDurationSec" : "durationSec",
                     0.0, 0.0, 1.0);
  p.ease = readEase(r, strike["easing"]);
  p.impactSound = readSoundName(r, strike["impactSound"], spec);
  if (!strike["impactFx"].isNull()) {
    p.impactFx = readFx(r, strike["impactFx"], spec);
  }
  if (const Json& back = strike["rebound"]; !back.isNull()) {
    p.reboundSeconds = number(r, back, "durationSec", 0.0, 0.0, 2.0);
    p.overshoot = number(r, back, "overshootUnits", 0.0, 0.0, 1000.0);
    p.cycles = number(r, back, "dampingCycles", 0.0, 0.0, 100.0);
    p.calmOvershoot = number(r, back, "reduceMotionOvershootUnits", 0.0, 0.0, 1000.0);
  }
  return p;
}

}  // namespace

float curveAt(const std::vector<CurveKey>& keys, float t, float otherwise) noexcept {
  if (keys.empty()) {
    return otherwise;
  }
  CurveKey before = keys.front();
  for (const CurveKey& k : keys) {
    if (k.t > t) {
      return between(before.v, k.v,
                     std::clamp((t - before.t) / std::max(1e-6F, k.t - before.t), 0.0F, 1.0F));
    }
    before = k;
  }
  return before.v;
}

float stepAt(const std::vector<CurveKey>& keys, float t, float otherwise) noexcept {
  float value = otherwise;
  for (const CurveKey& k : keys) {
    if (k.t <= t) {
      value = k.v;
    }
  }
  return value;
}

float wayLength(const std::vector<Vec2>& way) noexcept {
  float total = 0.0F;
  for (std::size_t i = 1; i < way.size(); ++i) {
    const float dx = way[i].x - way[i - 1].x;
    const float dy = way[i].y - way[i - 1].y;
    total += std::sqrt(dx * dx + dy * dy);
  }
  return total;
}

Vec2 wayPoint(const std::vector<Vec2>& way, float distance) noexcept {
  if (way.empty()) {
    return {};
  }
  for (std::size_t i = 1; i < way.size(); ++i) {
    const float dx = way[i].x - way[i - 1].x;
    const float dy = way[i].y - way[i - 1].y;
    const float length = std::sqrt(dx * dx + dy * dy);
    if (distance <= length && length > 0.0F) {
      // Past its end, for an easing that overshoots, on the same line.
      const float u = i == 1 ? distance / length : std::max(0.0F, distance / length);
      return {way[i - 1].x + dx * u, way[i - 1].y + dy * u};
    }
    if (i + 1 == way.size() && length > 0.0F) {
      return {way[i - 1].x + dx * distance / length, way[i - 1].y + dy * distance / length};
    }
    distance -= length;
  }
  return way.back();
}

float secondsFor(const Handover& h, float speed, float length) noexcept {
  float seconds = h.seconds;
  if (h.preserveSpeed && length > 0.0F && speed > 0.0F) {
    seconds = std::clamp(length / std::max(1.0F, std::clamp(speed, h.minSpeed, h.maxSpeed)),
                         0.03F, 0.18F);
  }
  if (h.continues && h.maxDrop > 0.0F && speed > 0.0F) {
    seconds = std::min(seconds, h.maxDrop / speed);
  }
  return seconds;
}

float sizeAt(const BallVisuals& v, float z) noexcept {
  return z >= 0.0F ? between(1.0F, v.elevatedScale, std::min(z, 1.0F))
                   : between(1.0F, v.belowDeckMinScale, std::min(-z / kBelowDeck, 1.0F));
}

BallShadow shadowAt(const BallVisuals& v, float z) noexcept {
  if (z < 0.0F) {
    const float d = std::min(-z / (v.shadowZLayerOffset != 0 ? kShadowGone : kBelowDeck), 1.0F);
    return {v.shadowOffset, between(v.shadowAlpha, v.belowDeckShadowAlpha, d), v.shadowBlur};
  }
  const float u = std::min(z, 1.0F);
  return {{between(v.shadowOffset.x, v.elevatedShadowOffset.x, u),
           between(v.shadowOffset.y, v.elevatedShadowOffset.y, u)},
          between(v.shadowAlpha, v.elevatedShadowAlpha, u),
          between(v.shadowBlur, v.elevatedShadowBlur, u)};
}

float highlightAt(const BallVisuals& v, float z) noexcept {
  return v.elevatedHighlightLift * std::clamp(z, 0.0F, 1.0F);
}

RibbonTone ribbonTone(Reader& r, const Json& v, RibbonTone otherwise) {
  RibbonTone out = otherwise;
  if (!v["core"].isNull()) {
    out.core = tone(r, v["core"], "ballTrail.core");
  }
  if (!v["outer"].isNull()) {
    out.outer = tone(r, v["outer"], "ballTrail.outer");
  }
  out.alpha = number(r, v, "alpha", static_cast<double>(otherwise.alpha), 0.0, 1.0);
  return out;
}

// presentation.ballTrail of shape "continuous_ribbon".
void readRibbon(Reader& r, const Json& v, TableSpec& spec) {
  if (v["shape"].string() != "continuous_ribbon" ||
      (!v["enabled"].isNull() && !v["enabled"].boolean())) {
    return;
  }
  Ribbon& t = spec.presentation.ribbon;
  t.present = true;
  t.sampleSeconds = number(r, v, "sampleIntervalSec", 0.008, 0.001, 0.1);
  t.spacing = number(r, v, "maxSampleSpacingUnits", 4.0, 1.0, 1000.0);
  t.seconds = number(r, v, "trailDurationSec", 0.0, 0.0, 0.5);
  t.maxPoints = static_cast<int>(number(r, v, "maxPoints", 36.0, 2.0, 256.0));
  t.minSpeed = number(r, v, "normalMinSpeedUnitsPerSec", 0.0, 0.0, 100000.0);
  t.fullSpeed = number(r, v, "fullOpacitySpeedUnitsPerSec", static_cast<double>(t.minSpeed),
                       0.0, 100000.0);
  t.coreWidth = number(r, v, "coreWidthUnits", 0.0, 0.0, 500.0);
  t.outerWidth = number(r, v, "outerWidthUnits", 0.0, 0.0, 500.0);
  t.taper = number(r, v, "tipTaperExponent", 1.0, 0.0, 16.0);
  t.additive = v["blend"].string() == "additive";
  t.zOffset = static_cast<int>(number(r, v, "zLayerOffsetFromBall", -1.0, -100.0, 100.0));
  t.deck = ribbonTone(r, v["deckColor"], {});
  const Json& ramps = v["rampColors"];
  t.ramp = ramps["default"].isNull() ? t.deck : ribbonTone(r, ramps["default"], t.deck);
  t.rails.resize(spec.elements.size());
  t.joins.resize(spec.elements.size());
  for (std::size_t i = 0; i < spec.elements.size(); ++i) {
    const Element& e = spec.elements[i];
    if (e.kind != Element::Kind::Rail) {
      continue;
    }
    t.rails[i] = ramps[e.id].isNull() ? t.ramp : ribbonTone(r, ramps[e.id], t.ramp);
    t.joins[i] = e.join.empty() || ramps[e.join].isNull() ? t.rails[i]
                                                          : ribbonTone(r, ramps[e.join], t.ramp);
  }
  if (v["multiballDistinctColors"].boolean()) {
    for (const Json& c : v["multiballPalette"].items()) {
      if (t.multiball.size() < 16) {
        t.multiball.push_back(ribbonTone(r, c, t.deck));
      }
    }
  }
  // In the order the table's script counts its stages (PackGame::setTrailStage).
  if (const Json& stages = v["bandStageScaling"]; !stages.isNull()) {
    for (const char* name : {"drumsOnly", "twoBandmates", "threeBandmates", "fullBand",
                             "encoreFinale"}) {
      const Json& s = stages[name];
      t.stages.push_back({number(r, s, "durationMul", 1.0, 0.0, 2.0),
                          number(r, s, "alphaMul", 1.0, 0.0, 2.0), ribbonTone(r, s, t.deck)});
    }
  }
  const Json& calm = v["reduceMotion"];
  t.calmAlpha = number(r, calm, "alphaMul", 1.0, 0.0, 1.0);
  t.calmDuration = number(r, calm, "durationMul", 1.0, 0.0, 1.0);
  if (const Json& launcher = v["launcherPhases"]; !launcher.isNull()) {
    constexpr std::array<const char*, 4> kNames{"flight", "serve", "pull", "strike"};
    const Json& fresh = launcher["resetAt"];
    for (std::size_t i = 0; i < kNames.size(); ++i) {
      t.phases[i] = launcher[kNames[i]].boolean(true);
      if (fresh.string() == kNames[i]) {
        t.freshAt = static_cast<int>(i);
      }
    }
    if (!fresh.isNull() && t.freshAt < 0) {
      r.fail("ballTrail.launcherPhases.resetAt not known: " + std::string(fresh.string()));
    }
  }
}

void readBallPath(const Json& doc, TableSpec& spec, std::string& error) {
  Reader r{error};
  spec.visuals = readVisuals(r, doc["presentation"]["ballVisuals"]);
  const auto& list = doc["elements"].items();
  for (std::size_t i = 0; i < spec.elements.size() && i < list.size(); ++i) {
    Element& e = spec.elements[i];
    const Json& v = list[i];
    if (e.kind == Element::Kind::Rail) {
      readRail(r, v, e);
      e.joinOver = readHandover(r, v["joinTransition"], spec);
      e.endOver = readHandover(r, v["endTransition"], spec);
      e.rollback = readRollback(r, v["rollbackTransition"], spec);
      if (e.joinOver.present && !e.join.empty()) {
        const float whole = wayLength(e.points);
        e.joinTo = v["joinTo"].isNull()
                       ? (e.joinOver.way.empty()
                              ? e.joinAt
                              : nearestAlong(e.points, e.joinOver.way.back(), e.joinAt))
                       : r.number(v["joinTo"], "rail.joinTo", static_cast<double>(e.joinAt),
                                  static_cast<double>(whole));
      }
      spec.pathState |= e.endOver.present || e.rollback.present;
    } else if (e.kind == Element::Kind::Hole) {
      e.handling = readHole(r, v["ballHandling"], spec);
      spec.pathState |= e.handling.present;
    }
  }
  readRibbon(r, doc["presentation"]["ballTrail"], spec);
  const Json& path = doc["ballPath"];
  if (const Json& drain = path["drain"]; !drain.isNull()) {
    spec.drainOver = readHandover(r, drain["transition"].isNull() ? drain : drain["transition"], spec);
  }
  spec.serve = readServe(r, path["ballServe"], spec);
  spec.plunger = readPlunger(r, path["plunger"], spec);
  spec.pathState |= spec.drainOver.present || spec.serve.present || spec.plunger.present;
}

int ServeWell::frameAt(Moment moment, double since) const noexcept {
  int frame = rest;
  if (moment != None) {
    for (const Key& key : lists[static_cast<std::size_t>(moment) - 1U]) {
      if (static_cast<double>(key.seconds) <= since + 1e-4) {
        frame = key.frame;
      }
    }
  }
  return frame;
}

}  // namespace pinball::pack
