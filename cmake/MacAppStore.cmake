# The Mac App Store build of the macOS application, for the pinball target
# that CMakeLists.txt has just created as a bundle. Included only when
# PINBALL_MAS_TEAM_ID is set, which CMakeLists.txt allows on macOS with the
# Xcode generator and the pinned dependencies alone. The application is the
# ordinary macOS one (same Info.plist, icon, bundle identifier and assets);
# what differs is that Xcode builds, seals and signs it, for the App Store,
# inside the App Sandbox. tools/macos/archive.sh drives it.

# Resources: the assets as a folder (copied unchanged, so every file still
# matches the SHA-256 compiled into the game) at Contents/Resources/assets,
# where SDL_GetBasePath() points, and the privacy manifest. Both are copied
# by Xcode's own build phase, before the bundle is signed. The pinball_assets
# and pinball_sign targets of the ordinary build, which copy and sign after
# Xcode has finished, are left out of this one (CMakeLists.txt).
set(pinball_mas_resources
  ${CMAKE_SOURCE_DIR}/assets
  ${CMAKE_SOURCE_DIR}/packaging/macos/PrivacyInfo.xcprivacy)
target_sources(pinball PRIVATE ${pinball_mas_resources})
set_source_files_properties(${pinball_mas_resources} PROPERTIES
  MACOSX_PACKAGE_LOCATION Resources)

set_target_properties(pinball PROPERTIES
  XCODE_ATTRIBUTE_PRODUCT_BUNDLE_IDENTIFIER ${PINBALL_BUNDLE_ID}
  XCODE_ATTRIBUTE_MARKETING_VERSION ${PROJECT_VERSION}
  XCODE_ATTRIBUTE_CURRENT_PROJECT_VERSION ${PINBALL_BUILD_NUMBER}
  # An archive holds the application and nothing else. (CMakeLists.txt sets
  # SKIP_INSTALL for every other target.)
  XCODE_ATTRIBUTE_SKIP_INSTALL NO
  XCODE_ATTRIBUTE_INSTALL_PATH "/Applications"
  # Signing: Xcode's automatic signing for the team, with the App Sandbox
  # (packaging/macos/AppStore.entitlements) and the hardened runtime. The
  # export re-signs with the Mac App Store certificate and profile.
  XCODE_ATTRIBUTE_CODE_SIGN_STYLE Automatic
  XCODE_ATTRIBUTE_DEVELOPMENT_TEAM ${PINBALL_MAS_TEAM_ID}
  XCODE_ATTRIBUTE_CODE_SIGN_IDENTITY "Apple Development"
  XCODE_ATTRIBUTE_CODE_SIGN_ENTITLEMENTS ${CMAKE_SOURCE_DIR}/packaging/macos/AppStore.entitlements
  XCODE_ATTRIBUTE_ENABLE_APP_SANDBOX YES
  XCODE_ATTRIBUTE_ENABLE_HARDENED_RUNTIME YES
  XCODE_ATTRIBUTE_OTHER_CODE_SIGN_FLAGS "--timestamp"
  # Both architectures in every configuration, not only the active one.
  XCODE_ATTRIBUTE_ONLY_ACTIVE_ARCH NO)

# A Release application: the debug information goes to a .dSYM beside the
# bundle, for reading crash reports, and the executable is stripped, so it
# carries no symbol names and no path of the machine that built it.
# (CMakeLists.txt adds -g to the Release flags for this.)
set_target_properties(pinball PROPERTIES
  "XCODE_ATTRIBUTE_GCC_GENERATE_DEBUGGING_SYMBOLS[variant=Release]" YES
  "XCODE_ATTRIBUTE_DEBUG_INFORMATION_FORMAT[variant=Release]" "dwarf-with-dsym"
  "XCODE_ATTRIBUTE_DEPLOYMENT_POSTPROCESSING[variant=Release]" YES
  "XCODE_ATTRIBUTE_STRIP_INSTALLED_PRODUCT[variant=Release]" YES
  "XCODE_ATTRIBUTE_STRIP_STYLE[variant=Release]" all
  "XCODE_ATTRIBUTE_SEPARATE_STRIP[variant=Release]" YES)
