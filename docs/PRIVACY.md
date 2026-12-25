# Privacy policy

Multiball Academy collects no data.

- The game has no accounts, no advertising, no analytics and no third-party services.
- It makes no network connections. The one exception is a link: if you tap the privacy policy link on the About screen, the game asks the system to open this page in your web browser. The browser makes that connection, not the game, and the game sends nothing with it.
- It asks for no permissions: no camera, microphone, location, motion, Bluetooth, contacts or photos.
- While you play on a touch screen it reads the device's motion sensor, only to feel how hard you tap a flipper. The readings are used at once on the device; none is stored or sent.
- It does not track you and contains no tracking code.

## The App Store

Downloads from the App Store are handled by Apple under [Apple's privacy policy](https://www.apple.com/legal/privacy/). Apple gives developers statistics about downloads and use, and crash reports, drawn from people who have chosen in their device settings to share them. That sharing is between you and Apple; the game itself sends nothing.

## What is stored on your device

A few small files, kept in the game's own data directory and never sent anywhere:

- the high score tables, one file for each table (`scores-<table>.txt`, and `highscores.txt` for the built-in table), each with the five best scores, the rank reached and the three initials entered for each;
- while a game is left unfinished, that game (`savedgame.bin`): the score, the ball, the state of the table and where the balls were, so that it can be continued. It is written when the game goes to the background or is quit with a game in progress, and deleted when that game is continued, a new one is started, or it ends. It holds nothing about you;
- the settings (`settings.txt`): sound on or off, the volume, music on or off, haptics on or off, whether the touch-controls guide has been shown, how many games have been played to the end, and the game version for which the system's App Store rating prompt was last requested (so that it is requested at most once per version; whether anything is shown is up to the system, and the game never learns your answer). No personal data.

If the game finds a high score file or the settings file damaged or not in the form it writes, it does not use it and does not delete it: it moves it aside in the same directory under its own name with `.bad` added, such as `highscores.txt.bad` or `settings.txt.bad` (or `.bad.1` to `.bad.9` if earlier ones are still there) and starts afresh. Those copies hold nothing but what the file held. A saved game that is damaged, or was written by another version, is simply deleted.

- iPhone and iPad: inside the app's own storage, which other apps cannot read. If you back up your device with iCloud or a computer, the file is part of your own backup like the rest of the app's data.
- macOS: `~/Library/Application Support/multiball-academy/` (`highscores.txt`, `scores-<table>.txt`, `settings.txt`, `savedgame.bin` and the like). A sandboxed (Mac App Store) build keeps the same directory inside its container, `~/Library/Containers/io.github.rmerck.multiballacademy/Data/`.
- Linux: `~/.local/share/multiball-academy/` (or under `XDG_DATA_HOME` if that is set)

## Deleting it

- iPhone and iPad: delete the app. Its storage, including the high score tables, the settings, any copy set aside and any saved game, is removed with it. The high scores can also be cleared in SETTINGS (RESET HIGH SCORES).
- macOS and Linux: delete the files, and any `.bad` files beside them, or the whole `multiball-academy` directory named above. The game starts a new, empty table.

## Children

The game collects nothing from anyone, whatever their age.

## Changes

If this policy changes, the new text replaces this page, and the page's history in the repository shows what changed and when.

## Contact

Questions about this policy: open an issue at <https://github.com/rmerck/multiball-academy/issues>, or write to <dev@mrck.app>. See also [SUPPORT.md](SUPPORT.md).
