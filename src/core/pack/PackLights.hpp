#pragma once

#include <cstddef>
#include <cstdint>
#include <vector>

// How bright each lamp of a pack's table is drawn, and in what colour, worked
// out from the game's lamps after each step. It only reads the game. It holds
// the lamps to the light show's limits (core/LightShow.hpp): blinks at its
// pace, a flash at most once in a while, and with reduce motion nothing that
// switches: blinking lamps breathe, chases and toggling lamps hold steady,
// and flashes rise and fall softly.
namespace pinball::pack {

class PackGame;

struct LampLook {
  float level = 0.0F;  // 0 unlit to 1 fully lit.
  std::uint8_t red = 255;
  std::uint8_t green = 255;
  std::uint8_t blue = 255;
};

class PackLights {
 public:
  void setReduceMotion(bool on) noexcept { reduceMotion_ = on; }
  [[nodiscard]] bool reduceMotion() const noexcept { return reduceMotion_; }
  // For another game or table.
  void reset() noexcept { lamps_.clear(); }
  // The deck's lights, eased so that they never switch.
  [[nodiscard]] float deck() const noexcept { return deck_; }
  // Call after every step, and once for a game just started or restored.
  void observe(const PackGame& game);
  [[nodiscard]] LampLook look(std::size_t lamp) const noexcept;

 private:
  struct Lamp {
    float level = 0.0F;
    LampLook shown{};
    bool flashOn = false;         // A flasher the limiter has let light.
    std::uint64_t heldUntil = 0;  // Reduce motion: no dark before this step.
    std::uint64_t nextFlash = 0;  // No new flash before this step.
    std::uint64_t seen = 0;       // The latest flash asked for,
    std::uint64_t began = 0;      // and one more than the step one began.
  };

  std::vector<Lamp> lamps_;
  std::uint64_t step_ = 0;
  float deck_ = 0.0F;
  std::uint64_t deckHeld_ = 0;  // No falling before this step.
  bool reduceMotion_ = false;
};

}  // namespace pinball::pack
