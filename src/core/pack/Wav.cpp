#include "core/pack/Wav.hpp"

#include <algorithm>
#include <bit>
#include <cstring>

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
  const auto sample = [&](std::size_t index) {
    float sum = 0.0F;
    for (std::uint32_t c = 0; c < channels; ++c) {
      const std::size_t p = index * frame + c * width;
      float v = 0.0F;
      if (floating) {
        v = std::bit_cast<float>(word(data, p, 4));
        // A NaN or a wild value becomes silence.
        v = v >= -4.0F && v <= 4.0F ? v : 0.0F;
      } else {
        const std::uint32_t raw = word(data, p, static_cast<int>(width));
        const auto shifted = static_cast<std::int32_t>(raw << (32U - bits));
        v = static_cast<float>(shifted) / 2147483648.0F;
      }
      sum += v;
    }
    return sum / static_cast<float>(channels);
  };

  Clip clip;
  clip.sourceRate = rate;
  const std::size_t out =
      static_cast<std::size_t>(std::uint64_t{frames} * std::uint64_t{kClipRate} / rate);
  clip.samples.resize(out);
  for (std::size_t i = 0; i < out; ++i) {
    // Position in the source, in whole frames and a fraction of one.
    const std::uint64_t scaled = std::uint64_t{i} * rate;
    const auto index = static_cast<std::size_t>(scaled / kClipRate);
    const float part = static_cast<float>(scaled % kClipRate) / static_cast<float>(kClipRate);
    const float a = sample(index);
    const float c = sample(std::min(index + 1, frames - 1));
    clip.samples[i] = a + (c - a) * part;
  }
  return clip;
}

}  // namespace pinball::pack
