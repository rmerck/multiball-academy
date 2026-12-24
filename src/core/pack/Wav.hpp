#pragma once

#include <cstddef>
#include <cstdint>
#include <optional>
#include <span>
#include <vector>

// Reads the sound files of a table: WAV, 16 or 24 bit PCM or 32 bit float,
// one or two channels, any rate from 8 to 192 kHz. What comes out is mono at
// the game's rate, since the game's output is mono.
namespace pinball::pack {

struct Clip {
  std::vector<float> samples;
  // The file's own rate, to carry loop points over.
  std::uint32_t sourceRate = 0;
};

inline constexpr int kClipRate = 48000;

[[nodiscard]] std::optional<Clip> decodeWav(std::span<const std::uint8_t> bytes);

}  // namespace pinball::pack
