#pragma once

#include <cstddef>
#include <cstdint>
#include <optional>
#include <span>
#include <vector>

// Reads the sound files of a table: WAV, 16 or 24 bit PCM or 32 bit float,
// one or two channels, any rate from 8 to 192 kHz. What comes out is at the
// game's rate with the file's own channels.
namespace pinball::pack {

struct Clip {
  std::vector<float> samples;  // Interleaved: left, right for two channels.
  std::uint32_t channels = 1;
  // The file's own rate, to carry loop points over.
  std::uint32_t sourceRate = 0;

  [[nodiscard]] std::size_t frames() const noexcept { return samples.size() / channels; }
};

inline constexpr int kClipRate = 48000;

[[nodiscard]] std::optional<Clip> decodeWav(std::span<const std::uint8_t> bytes);

}  // namespace pinball::pack
