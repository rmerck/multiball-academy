#include "core/pack/Wav.hpp"

#include <algorithm>
#include <bit>
#include <cmath>
#include <cstring>
#include <numbers>

namespace pinball::pack {

namespace {

std::uint32_t word(std::span<const std::uint8_t> b, std::size_t at, int count) noexcept {
  std::uint32_t value = 0;
  for (int i = 0; i < count; ++i) {
    value |= std::uint32_t{b[at + static_cast<std::size_t>(i)]} << (8U * static_cast<unsigned>(i));
  }
  return value;
}

bool tag(std::span<const std::uint8_t> b, std::size_t at, const char* name) noexcept {
  return std::memcmp(b.data() + at, name, 4) == 0;
}

// A windowed sinc, for files that are not at the game's rate: kTaps either
// side of the wanted point, tabled at kPhases places between two samples.
constexpr int kTaps = 16;
constexpr int kPhases = 512;

std::vector<float> sincTable(double cutoff) {
  std::vector<float> table(static_cast<std::size_t>((kPhases + 1) * kTaps * 2));
  for (int p = 0; p <= kPhases; ++p) {
    float* const row = table.data() + static_cast<std::ptrdiff_t>(p) * kTaps * 2;
    double sum = 0.0;
    for (int k = 0; k < kTaps * 2; ++k) {
      const double x = static_cast<double>(k - (kTaps - 1)) - static_cast<double>(p) / kPhases;
      const double turn = std::numbers::pi * x / kTaps;
      const double window = 0.42 + 0.5 * std::cos(turn) + 0.08 * std::cos(2.0 * turn);
      const double angle = std::numbers::pi * cutoff * x;
      const double value = (x == 0.0 ? 1.0 : std::sin(angle) / angle) * window;
      row[k] = static_cast<float>(value);
      sum += value;
    }
    for (int k = 0; k < kTaps * 2; ++k) {
      row[k] = static_cast<float>(static_cast<double>(row[k]) / sum);
    }
  }
  return table;
}

}  // namespace

std::optional<Clip> decodeWav(std::span<const std::uint8_t> b) {
  if (b.size() < 12 || !tag(b, 0, "RIFF") || !tag(b, 8, "WAVE")) {
    return std::nullopt;
  }
  std::uint32_t format = 0;
  std::uint32_t channels = 0;
  std::uint32_t rate = 0;
  std::uint32_t bits = 0;
  std::span<const std::uint8_t> data;
  std::size_t at = 12;
  while (at + 8 <= b.size()) {
    const std::size_t size = word(b, at + 4, 4);
    const std::size_t body = at + 8;
    if (size > b.size() - body) {
      return std::nullopt;
    }
    if (tag(b, at, "fmt ") && size >= 16) {
      format = word(b, body, 2);
      channels = word(b, body + 2, 2);
      rate = word(b, body + 4, 4);
      bits = word(b, body + 14, 2);
      // The extensible form names the real format further on.
      if (format == 0xFFFEU && size >= 26) {
        format = word(b, body + 24, 2);
      }
    } else if (tag(b, at, "data")) {
      data = b.subspan(body, size);
    }
    at = body + size + (size % 2U);
  }
  const bool pcm = format == 1U && (bits == 16U || bits == 24U);
  const bool floating = format == 3U && bits == 32U;
  if ((!pcm && !floating) || channels < 1U || channels > 2U || rate < 8000U || rate > 192000U ||
      data.empty()) {
    return std::nullopt;
  }
  const std::size_t width = bits / 8U;
  const std::size_t frame = width * channels;
  const std::size_t frames = data.size() / frame;
  if (frames == 0) {
    return std::nullopt;
  }
  const auto sample = [&](std::size_t index, std::uint32_t c) {
    const std::size_t p = index * frame + c * width;
    if (floating) {
      const float v = std::bit_cast<float>(word(data, p, 4));
      // A NaN or a wild value becomes silence.
      return v >= -4.0F && v <= 4.0F ? v : 0.0F;
    }
    const std::uint32_t raw = word(data, p, static_cast<int>(width));
    const auto shifted = static_cast<std::int32_t>(raw << (32U - bits));
    return static_cast<float>(shifted) / 2147483648.0F;
  };

  Clip clip;
  clip.channels = channels;
  clip.sourceRate = rate;
  const std::size_t out =
      static_cast<std::size_t>(std::uint64_t{frames} * std::uint64_t{kClipRate} / rate);
  clip.samples.resize(out * channels);
  if (rate == static_cast<std::uint32_t>(kClipRate)) {
    for (std::size_t i = 0; i < out; ++i) {
      for (std::uint32_t c = 0; c < channels; ++c) {
        clip.samples[i * channels + c] = sample(i, c);
      }
    }
    return clip;
  }
  const std::vector<float> table =
      sincTable(std::min(1.0, static_cast<double>(kClipRate) / static_cast<double>(rate)));
  const auto last = static_cast<std::int64_t>(frames) - 1;
  for (std::size_t i = 0; i < out; ++i) {
    // Position in the source, in whole frames and a fraction of one.
    const std::uint64_t scaled = std::uint64_t{i} * rate;
    const auto index = static_cast<std::int64_t>(scaled / kClipRate);
    const std::uint64_t phase = (scaled % kClipRate) * kPhases;
    const auto row = static_cast<std::size_t>(phase / kClipRate) * kTaps * 2;
    const float part = static_cast<float>(phase % kClipRate) / static_cast<float>(kClipRate);
    for (std::uint32_t c = 0; c < channels; ++c) {
      float sum = 0.0F;
      for (int k = 0; k < kTaps * 2; ++k) {
        // Past either end the end sample stands for what is missing.
        const std::int64_t from = std::clamp<std::int64_t>(index + k - (kTaps - 1), 0, last);
        const float near = table[row + static_cast<std::size_t>(k)];
        const float far = part > 0.0F ? table[row + static_cast<std::size_t>(k + kTaps * 2)] : near;
        sum += sample(static_cast<std::size_t>(from), c) * (near + (far - near) * part);
      }
      clip.samples[i * channels + c] = sum;
    }
  }
  return clip;
}

}  // namespace pinball::pack
