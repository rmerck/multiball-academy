#pragma once

#include <cstddef>
#include <cstdint>
#include <vector>

#include "core/pack/FlashPlaces.hpp"
#include "core/pack/RoomLight.hpp"

// How bright each lamp of a pack's table is drawn, and in what colour, worked
// out from the game's lamps after each step. It only reads the game. It holds
// the lamps to the light show's limits (core/LightShow.hpp): blinks at its
// pace, any place of the table brightened at most three times a second
// (core/pack/FlashPlaces.hpp), and with reduce motion nothing that
// switches: blinking lamps breathe, chases and toggling lamps hold steady,
// and flashes rise and fall softly.
namespace pinball::pack {

class PackGame;
class PackShows;
struct TableSpec;

struct LampLook {
  float level = 0.0F;  // 0 unlit to 1 fully lit.
  std::uint8_t red = 255;
  std::uint8_t green = 255;
  std::uint8_t blue = 255;
  float bloom = 0.0F;  // A show's glow round a flasher, table units.
};

class PackLights {
 public:
  void setReduceMotion(bool on) noexcept { reduceMotion_ = on; }
  [[nodiscard]] bool reduceMotion() const noexcept { return reduceMotion_; }
  // For another game or table.
  void reset() noexcept { lamps_.clear(); }
  // Of another table: spots of its picture, FlashPlaces::kSpots of each place.
  // None: every change of the light's level by a tenth counts as seen, on the
  // whole table, and of its colour none.
  void setSpots(std::vector<Spot> spots);
  // How many points of the screen a table unit is.
  void setScale(float points) noexcept { scale_ = points; }
  // The deck's lights, eased so that they never switch.
  [[nodiscard]] float deck() const noexcept { return room_.level; }
  // With their colour, which comes in over a fifth of a second and goes over
  // half of one.
  [[nodiscard]] const RoomLight& room() const noexcept { return room_; }
  // Call after every step, and once for a game just started or restored.
  // With `shows` (observed first), what they say is laid over the lamps and
  // the table's light, held to the same limits; its large effects are held to
  // them here too.
  void observe(const PackGame& game, PackShows* shows = nullptr);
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
    // As last shown, for the limit on what shows do.
    LampLook out{};
    float signal = 0.0F;
    bool rising = false;
    bool large = false;            // Its last rise was one of a large flash.
    std::uint64_t rose = 0;        // One more than the step it began.
    std::uint64_t nextRise = 0;    // No new rise before this step.
    std::uint64_t heldToShow = 0;  // Held to the limit until this step.
    LampLook show{};               // As a show last had it,
    std::uint64_t released = 0;    // and one more than the step it let go.
    Swing swing{};                 // A flasher's flashes, or a great lamp's.
  };

  // What a spot shows, followed for flashes.
  struct SpotSwing {
    Swing light{};
    Swing red{};
  };

  // Makes the room's light this, unless that is a flash too many (`ask` not:
  // it only darkens).
  bool shine(const TableSpec& spec, const RoomLight& to, bool ask);
  void limit(const PackGame& game, const FlashPlaces::Coming& coming);
  // How much of the worst field would flash a fourth time within a second if
  // these spots did now.
  [[nodiscard]] float fourths(const TableSpec& spec, const FlashPlaces::Spots& up) const noexcept;
  [[nodiscard]] FlashPlaces::Coming coming(const PackShows& shows) const noexcept;

  std::vector<Lamp> lamps_;
  std::vector<std::size_t> starting_;  // Lamps beginning a rise this step.
  FlashPlaces places_;
  std::vector<Spot> spots_;
  std::vector<Shine> shines_;  // What each would show: kept for its room.
  std::vector<SpotSwing> spotSwings_;
  float scale_ = 1.0F;
  Swing deckSwing_;
  std::uint64_t nextLarge_ = 0;  // Reduce motion: no large flash of lamps before this step.
  float showDeck_ = -1.0F;        // The light a show last asked for,
  std::uint64_t deckLet_ = 0;     // and one more than the step it let go.
  bool deckRising_ = false;
  std::uint64_t deckNextRise_ = 0;
  std::uint64_t step_ = 0;
  RoomLight room_{};
  std::uint64_t deckHeld_ = 0;  // No falling before this step.
  bool reduceMotion_ = false;
};

}  // namespace pinball::pack
