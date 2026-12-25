#include <SDL3/SDL.h>
#include <SDL3/SDL_main.h>

#include <cstdio>
#include <cstdlib>
#include <exception>
#include <string_view>

#include "core/Args.hpp"
#include "platform/App.hpp"

namespace {

void printUsage() {
  std::fputs("Usage: pinball [--frames N] [--touch]"
#ifndef NDEBUG
             " [--scene NAME]"
#endif
             "\n"
             "  --frames N   exit after N frames (1..1000000), for automated tests\n"
             "  --touch      the touch screen's layout and controls, in a window;\n"
             "               the mouse stands in for a finger\n"
#ifndef NDEBUG
             "  --scene NAME start in a staged moment for screenshots (debug builds):\n"
             "               table, multiball, hangar, course or graduation\n"
#endif
             ,
             stderr);
}

}  // namespace

int main(int argc, char* argv[]) {
  pinball::AppOptions options;

  for (int i = 1; i < argc; ++i) {
    const std::string_view arg = argv[i];
    if (arg == "--frames" && i + 1 < argc) {
      options.frameLimit = pinball::parseFrameLimit(argv[++i]);
      if (!options.frameLimit) {
        printUsage();
        return EXIT_FAILURE;
      }
    } else if (arg == "--touch") {
      options.idiom = pinball::screen::Idiom::Touch;
#ifndef NDEBUG
    } else if (arg == "--scene" && i + 1 < argc) {
      // Debug builds only, as on iOS: a release build has no staged games.
      options.scene = pinball::parseScene(argv[++i]);
      if (!options.scene) {
        printUsage();
        return EXIT_FAILURE;
      }
#endif
    } else {
      printUsage();
      return EXIT_FAILURE;
    }
  }

  int exitCode = EXIT_FAILURE;
  try {
    options.openLink = [](const char* url) { return SDL_OpenURL(url); };
    const auto app = pinball::App::create(options);
    if (app) {
      exitCode = app->run();
    }
  } catch (const std::exception& e) {
    // No exception may leave main: report and exit cleanly.
    std::fprintf(stderr, "Fatal: %s\n", e.what());
    exitCode = EXIT_FAILURE;
  } catch (...) {
    std::fputs("Fatal: unknown error\n", stderr);
    exitCode = EXIT_FAILURE;
  }
  SDL_Quit();
  return exitCode;
}
