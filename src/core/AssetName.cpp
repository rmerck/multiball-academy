#include "core/AssetName.hpp"

#include <algorithm>
#include <array>
#include <cstddef>

namespace pinball {

namespace {

constexpr std::size_t kMaxAssetNameLength = 128;
// Pictures, and the table files and sounds of the tables in tables/.
constexpr std::array<std::string_view, 3> kExtensions{".png", ".json", ".wav"};

// Names Windows treats as devices whatever the directory or extension.
constexpr bool isReservedStem(std::string_view stem) noexcept {
  constexpr std::array<std::string_view, 4> kDevices{"con", "prn", "aux", "nul"};
  if (std::ranges::find(kDevices, stem) != kDevices.end()) {
    return true;
  }
  if (stem.size() == 4 && (stem.starts_with("com") || stem.starts_with("lpt"))) {
    return stem[3] >= '0' && stem[3] <= '9';
  }
  return false;
}

constexpr bool isAllowedChar(char c) noexcept {
  return (c >= 'a' && c <= 'z') || (c >= '0' && c <= '9') || c == '_' || c == '-' || c == '.' ||
         c == '/';
}

}  // namespace

bool isSafeAssetName(std::string_view name) noexcept {
  const auto extension = std::ranges::find_if(
      kExtensions, [name](std::string_view e) { return name.ends_with(e); });
  if (extension == kExtensions.end() || name.size() <= extension->size() ||
      name.size() > kMaxAssetNameLength ||
      (*extension != ".png" && !name.starts_with("tables/"))) {
    return false;
  }

  std::size_t componentStart = 0;
  for (std::size_t i = 0; i <= name.size(); ++i) {
    if (i < name.size() && !isAllowedChar(name[i])) {
      return false;
    }
    if (i == name.size() || name[i] == '/') {
      const std::string_view component = name.substr(componentStart, i - componentStart);
      // Rejects empty components (leading, trailing or doubled '/'), "." and
      // "..", hidden files, and components with a trailing dot.
      if (component.empty() || component.front() == '.' || component.back() == '.') {
        return false;
      }
      // Two dots in a row are never needed and are refused wherever they sit.
      if (component.contains("..")) {
        return false;
      }
      // Portability: refuse names Windows aliases to devices.
      if (isReservedStem(component.substr(0, component.find('.')))) {
        return false;
      }
      componentStart = i + 1;
    }
  }
  return true;
}

}  // namespace pinball
