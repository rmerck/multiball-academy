#pragma once

#include <box2d/id.h>

#include <array>
#include <cstddef>
#include <cstdint>
#include <map>
#include <span>
#include <string>
#include <vector>

#include "core/Input.hpp"
#include "core/pack/TableSpec.hpp"

// A game on a table read from a file. Advanced in fixed steps; the same
// input always gives the same game. No SDL, so it is tested headless.
namespace pinball::pack {

struct Ball {
  Vec2 position{};  // Table units.
  float angle = 0.0F;
  int level = 0;
};

// Where a part is now: how far it has moved and turned (radians) from where
// the table file puts it, about `pivot`.
struct Pose {
  Vec2 offset{};
  Vec2 pivot{};
  float angle = 0.0F;
};

struct SpriteState {
  bool visible = true;
  int frame = 0;
  Pose pose{};
};

class PackGame {
 public:
  static constexpr double kStepSeconds = 1.0 / 120.0;

  explicit PackGame(TableSpec spec);
  ~PackGame();
  PackGame(const PackGame&) = delete;
  PackGame& operator=(const PackGame&) = delete;

  [[nodiscard]] const TableSpec& spec() const noexcept { return spec_; }

  void newGame();
  void step(const InputState& input);

  [[nodiscard]] std::uint64_t score() const noexcept { return score_; }
  [[nodiscard]] int ball() const noexcept { return ball_; }  // 1 based.
  [[nodiscard]] int extraBalls() const noexcept { return extraBalls_; }
  [[nodiscard]] int multiplier() const noexcept { return multiplier_; }
  [[nodiscard]] bool gameOver() const noexcept { return over_; }
  [[nodiscard]] bool tilted() const noexcept { return tilted_; }
  [[nodiscard]] bool ballSaveLit() const noexcept { return saveSteps_ > 0; }
  [[nodiscard]] const std::string& message() const noexcept { return message_; }
  [[nodiscard]] bool ballAwaitingLaunch() const noexcept;
  [[nodiscard]] float plungerPull() const noexcept { return pull_; }  // 0 to 1.
  [[nodiscard]] std::size_t ballCount() const noexcept;
  [[nodiscard]] std::vector<Ball> balls() const;

  [[nodiscard]] bool lampLit(std::size_t lamp) const noexcept;
  [[nodiscard]] bool dropDown(std::size_t element) const noexcept;
  [[nodiscard]] Pose elementPose(std::size_t element) const noexcept;
  [[nodiscard]] SpriteState sprite(std::size_t index) const noexcept;

  // Sound names asked for by the latest step, and the music last asked for.
  [[nodiscard]] std::span<const std::string> sounds() const noexcept { return sounds_; }
  [[nodiscard]] const std::string& music() const noexcept { return music_; }

  // For tests: puts a ball somewhere, moving.
  void placeBall(std::size_t slot, Vec2 position, Vec2 velocity, int level = 0);

 private:
  struct Slot {
    b2BodyId body{};
    b2ShapeId shape{};
    bool active = false;
    int level = 0;
    int hole = -1;             // The hole holding it.
    std::uint32_t held = 0;    // Steps left.
    std::vector<bool> inside;  // Per element: already in this sensor or hole.
  };
  struct Part {
    b2BodyId body{};
    bool down = false;           // Drop.
    float angle = 0.0F;          // Flipper.
    std::uint32_t cooldown = 0;  // Bumper, kicker, target.
  };

  [[nodiscard]] float metres(float units) const noexcept { return units / unitsPerMetre_; }
  void build();
  void serve(std::size_t slot);
  void drain(std::size_t slot);
  void driveParts(const InputState& input);
  void driveBalls();
  void readContacts();
  void fire(const std::string& event);
  void run(const Action& action);
  void cue(const char* name);
  void award(std::uint64_t points);

  TableSpec spec_;
  float unitsPerMetre_ = 100.0F;
  b2WorldId world_{};
  std::array<Slot, kMaxBalls> slots_{};
  std::vector<Part> parts_;            // One per element.
  std::vector<std::int8_t> lamps_;     // 0 off, 1 on, 2 blink.
  std::vector<std::uint64_t> played_;  // Per sprite: one more than the step Play started it.
  std::map<std::string, std::int64_t> counts_;
  std::vector<std::string> sounds_;
  std::vector<std::string> pending_;  // Events waiting to be run.
  std::string music_;
  std::string message_;
  InputState previous_;
  std::uint64_t steps_ = 0;
  std::uint64_t score_ = 0;
  std::uint32_t saveSteps_ = 0;
  std::uint32_t messageSteps_ = 0;
  float pull_ = 0.0F;
  int ball_ = 1;
  int extraBalls_ = 0;
  int multiplier_ = 1;
  int queued_ = 0;  // Multiball balls still to serve.
  std::uint32_t serveWait_ = 0;
  int warnings_ = 0;
  bool multiball_ = false;
  bool tilted_ = false;
  bool over_ = false;
};

}  // namespace pinball::pack
