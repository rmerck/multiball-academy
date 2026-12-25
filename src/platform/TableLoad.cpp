#include "platform/TableLoad.hpp"

#include <SDL3/SDL.h>

#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <cstring>
#include <string_view>
#include <utility>
#include <vector>

#include "core/pack/SoundBoard.hpp"
#include "platform/DeckLight.hpp"

namespace pinball {

namespace {

constexpr std::string_view kRoot = "tables/";
constexpr std::string_view kSpecFile = "/table.json";

// The design's glow: a wide soft fall-off with a hot middle, and for a
// flasher a star of rays.
SurfacePtr glowOf(bool star) {
  constexpr int kSide = 256;
  SurfacePtr out(SDL_CreateSurface(kSide, kSide, SDL_PIXELFORMAT_RGBA32));
  if (!out) {
    return nullptr;
  }
  for (int y = 0; y < kSide; ++y) {
    auto* p = static_cast<Uint8*>(out->pixels) + static_cast<std::ptrdiff_t>(y) * out->pitch;
    for (int x = 0; x < kSide; ++x, p += 4) {
      const float half = (kSide - 1) * 0.5F;
      const float dx = (static_cast<float>(x) - half) / half;
      const float dy = (static_cast<float>(y) - half) / half;
      const float d = std::hypot(dx, dy);
      // A flasher's middle is hotter.
      float g = std::exp(-d * d / 0.22F) * 0.72F +
                std::exp(-d * d / 0.045F) * (star ? 0.78F : 0.45F);
      if (star) {
        const float a = std::atan2(dy, dx);
        g += (std::pow(std::abs(std::cos(a * 2.0F)), 14.0F) +
              std::pow(std::abs(std::cos(a * 2.0F + 0.7854F)), 18.0F) * 0.65F) *
             std::exp(-d * d / 0.38F) * 0.6F;
      }
      g *= std::clamp(1.0F - d, 0.0F, 1.0F);
      p[0] = p[1] = p[2] = 255;
      p[3] = static_cast<Uint8>(std::clamp(g, 0.0F, 1.0F) * 255.0F);
    }
  }
  return out;
}

// The white that the design lays over a flare's middle (make_radial_glow).
SurfacePtr flashCoreOf() {
  constexpr int kSide = 128;
  SurfacePtr out(SDL_CreateSurface(kSide, kSide, SDL_PIXELFORMAT_RGBA32));
  if (!out) {
    return nullptr;
  }
  for (int y = 0; y < kSide; ++y) {
    auto* p = static_cast<Uint8*>(out->pixels) + static_cast<std::ptrdiff_t>(y) * out->pitch;
    for (int x = 0; x < kSide; ++x, p += 4) {
      const float half = (kSide - 1) * 0.5F;
      const float d2 = ((static_cast<float>(x) - half) * (static_cast<float>(x) - half) +
                        (static_cast<float>(y) - half) * (static_cast<float>(y) - half)) /
                       (half * half);
      p[0] = p[1] = p[2] = 255;
      p[3] = static_cast<Uint8>(std::exp(-d2 / 0.025F) * 255.0F);
    }
  }
  return out;
}

// Every frame that a coloured effect shows, in its colour, so that nothing is
// worked out pixel by pixel while the table plays.
void decodeFxTints(const AssetLoader& assets, const std::string& folder,
                   const pack::TableSpec& spec, TableParts& out,
                   const std::atomic<bool>& cancelled) {
  std::map<int, SurfacePtr> sheets;
  for (const pack::Show& show : spec.shows) {
    for (const pack::Track& track : show.tracks) {
      // And the burst a message puts on the board, in the message's colour.
      const pack::Message* const said =
          track.kind == pack::Track::Kind::Message && track.message >= 0
              ? &spec.messages[static_cast<std::size_t>(track.message)]
              : nullptr;
      const bool burst = said != nullptr && said->fxSheet >= 0;
      if (!burst && (track.kind != pack::Track::Kind::Fx || !track.coloured)) {
        continue;
      }
      const int which = burst ? said->fxSheet : track.sheet;
      const pack::Tone colour = burst ? said->tube : track.colour;
      const std::vector<std::uint16_t> one(1, static_cast<std::uint16_t>(burst ? said->fxFrame : 0));
      const pack::Sheet& sheet = spec.sheets[static_cast<std::size_t>(which)];
      for (const std::uint16_t frame : burst ? one : track.frames) {
        if (cancelled.load(std::memory_order_relaxed)) {
          return;
        }
        const FxTint key{which, frame, packedTone(colour)};
        if (out.fxTints.contains(key)) {
          continue;
        }
        SurfacePtr& whole = sheets[which];
        if (!whole) {
          SurfacePtr in = assets.loadSurface(folder + sheet.image);
          whole.reset(in ? SDL_ConvertSurface(in.get(), SDL_PIXELFORMAT_RGBA32) : nullptr);
          if (!whole) {
            out.uploads.add(out.fxTints[key], nullptr);  // Counts as a failure.
            continue;
          }
        }
        const int w = whole->w / sheet.columns;
        const int h = whole->h / sheet.rows;
        SurfacePtr cell(SDL_CreateSurface(w, h, SDL_PIXELFORMAT_RGBA32));
        if (cell) {
          const int left = w * (frame % sheet.columns);
          const int top = h * (frame / sheet.columns);
          for (int y = 0; y < h && top + y < whole->h; ++y) {
            const auto* from = static_cast<const Uint8*>(whole->pixels) +
                               static_cast<std::ptrdiff_t>(top + y) * whole->pitch +
                               static_cast<std::ptrdiff_t>(left) * 4;
            auto* to = static_cast<Uint8*>(cell->pixels) +
                       static_cast<std::ptrdiff_t>(y) * cell->pitch;
            for (int x = 0; x < w; ++x, from += 4, to += 4) {
              const pack::Tone tone =
                  pack::tintedFx(colour, {from[0], from[1], from[2]});
              to[0] = tone.red;
              to[1] = tone.green;
              to[2] = tone.blue;
              to[3] = from[3];
            }
          }
        }
        out.uploads.add(out.fxTints[key], std::move(cell));
      }
    }
  }
}

// The two pictures of the table and the tint's maps: see DeckLight.hpp. A
// picture that is missing or does not fit is counted as a failure.
void decodeDeck(const AssetLoader& assets, const std::string& folder, const pack::TableSpec& spec,
                TableParts& out) {
  const auto rgba = [&](const std::string& file) {
    SurfacePtr s = assets.loadSurface(folder + file);
    if (s && s->format != SDL_PIXELFORMAT_RGBA32) {
      s.reset(SDL_ConvertSurface(s.get(), SDL_PIXELFORMAT_RGBA32));
    }
    return s;
  };
  SurfacePtr background = rgba(spec.background);
  SurfacePtr lit = rgba(spec.backgroundLit);
  const SurfacePtr mask = assets.loadSurface(folder + spec.giMask);
  std::array<SurfacePtr, deck::kTintMaps> maps;
  if (background && lit && mask && !deck::bake(*background, *lit, *mask, maps)) {
    SDL_LogError(SDL_LOG_CATEGORY_APPLICATION, "Table %s: its light mask cannot be used",
                 spec.id.c_str());
    lit.reset();
  }
  if (!mask) {
    lit.reset();
  }
  if (background && lit) {
    out.spots = deck::spotsOf(*background, *lit, spec);
  }
  out.uploads.add(out.textures[spec.background], std::move(background));
  out.uploads.add(out.textures[spec.backgroundLit], std::move(lit));
  for (std::size_t i = 0; i < maps.size(); ++i) {
    out.uploads.addIndexed(out.textures[deck::kTintNames[i]], std::move(maps[i]));
  }
}

}  // namespace

std::optional<pack::TableSpec> readSpec(const AssetLoader& assets, const std::string& id,
                                        std::string& error) {
  const std::vector<std::uint8_t> bytes =
      assets.loadBytes(std::string(kRoot) + id + std::string(kSpecFile));
  auto spec = pack::loadTable(
      std::string_view(reinterpret_cast<const char*>(bytes.data()), bytes.size()), error);
  if (spec && spec->id != id) {
    error = "the table's id is not its folder's name";
    return std::nullopt;
  }
  return spec;
}

void decodeArt(const AssetLoader& assets, const std::string& id, const pack::TableSpec& spec,
               const PackSkin::Screen& on, TableParts& out,
               const std::atomic<bool>& cancelled) {
  out.ok = false;
  // Every colour a popup is written in.
  std::vector<pack::Tone> tints;
  for (const pack::Show& show : spec.shows) {
    for (const pack::Track& track : show.tracks) {
      if (track.kind != pack::Track::Kind::Popup) {
        continue;
      }
      for (const pack::Tone tone : {track.colour, track.accent}) {
        if (std::ranges::find(tints, tone) == tints.end()) {
          tints.push_back(tone);
        }
      }
    }
  }
  // And the LED board's.
  const pack::BoardRules& board = spec.presentation.policy.board;
  const pack::StatusStyle& status = board.status;
  for (const pack::Tone tone : {board.title, board.subtitle, board.ticker, status.line1,
                                status.line2, status.strip, status.idle, status.hurry}) {
    if (std::ranges::find(tints, tone) == tints.end()) {
      tints.push_back(tone);
    }
  }
  out.skin = PackSkin::load(assets, id, tints, on, out.uploads, board.letters);
  out.uploads.add(out.softGlow, glowOf(false));
  out.uploads.add(out.starGlow, glowOf(true));
  out.uploads.add(out.flashCore, flashCoreOf());
  const std::string folder = std::string(kRoot) + id + "/";
  decodeFxTints(assets, folder, spec, out, cancelled);
  out.boardArt.decode(assets, folder, spec, out.uploads, cancelled);
  const bool masked = deck::masked(spec);
  for (const std::string& file : pack::tableFiles(spec)) {
    if (cancelled.load(std::memory_order_relaxed)) {
      return;
    }
    // The mask is used up in loading, with the two pictures it lies between.
    if (file == spec.giMask ||
        (masked && (file == spec.background || file == spec.backgroundLit))) {
      continue;
    }
    if (file.ends_with(".png")) {
      out.uploads.add(out.textures[file], assets.loadSurface(folder + file));
    }
  }
  if (masked && !cancelled.load(std::memory_order_relaxed)) {
    decodeDeck(assets, folder, spec, out);
  } else if (spec.presentation.washInShape) {
    if (SurfacePtr art = assets.loadSurface(folder + spec.background)) {
      SurfacePtr white(SDL_ConvertSurface(art.get(), SDL_PIXELFORMAT_RGBA32));
      if (white) {
        for (int y = 0; y < white->h; ++y) {
          auto* p = static_cast<Uint8*>(white->pixels) + static_cast<std::ptrdiff_t>(y) * white->pitch;
          for (int x = 0; x < white->w; ++x, p += 4) {
            // The design's "raveTint": as much of the colour as the surface
            // reflects, so that black paint stays black.
            const float light = (0.299F * static_cast<float>(p[0]) +
                                 0.587F * static_cast<float>(p[1]) +
                                 0.114F * static_cast<float>(p[2])) /
                                255.0F;
            const float share = std::clamp((light - 0.028F) / 0.24F, 0.03F, 1.0F);
            p[0] = p[1] = p[2] = static_cast<Uint8>(share * 255.0F);
          }
        }
        out.uploads.add(out.textures[kShapeKey], std::move(white));
      }
    }
  }
  out.ok = !out.uploads.failed();
}

void decodeTable(const AssetLoader& assets, const std::string& id, PackSkin::Screen on,
                 TableParts& out, const std::atomic<bool>& cancelled) {
  std::string error;
  out.spec = readSpec(assets, id, error);
  if (!out.spec) {
    SDL_LogError(SDL_LOG_CATEGORY_APPLICATION, "Table %s: %s", id.c_str(), error.c_str());
    return;
  }
  const std::string folder = std::string(kRoot) + id + "/";
  // Every take, band and layer, not only each sound's first file.
  for (const std::string& file : pack::tableFiles(*out.spec)) {
    if (cancelled.load(std::memory_order_relaxed)) {
      return;
    }
    if (!file.ends_with(".wav")) {
      continue;
    }
    auto clip = pack::decodeWav(assets.loadBytes(folder + file));
    if (!clip) {
      SDL_LogError(SDL_LOG_CATEGORY_APPLICATION, "Sound %s of table %s is not usable",
                   file.c_str(), id.c_str());
      return;
    }
    out.clips.emplace(file, std::move(*clip));
  }
  if (const std::string problem = pack::stemProblem(*out.spec, out.clips); !problem.empty()) {
    SDL_LogError(SDL_LOG_CATEGORY_APPLICATION, "Table %s: %s", id.c_str(), problem.c_str());
    return;
  }
  on.tableWidth = out.spec->width;
  on.tableHeight = out.spec->height;
  decodeArt(assets, id, *out.spec, on, out, cancelled);
}

}  // namespace pinball
