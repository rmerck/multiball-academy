# App Store listing: macOS

The macOS version of Multiball Academy 2.0, a second platform on the same App Store Connect record as the iPhone and iPad version (the same bundle identifier, Universal Purchase). What the record shares across platforms (name, subtitle, categories, price, availability, age rating, App Privacy, privacy policy URL) is as in [LISTING.md](LISTING.md) and is not repeated here. The fields below belong to the macOS version alone. Each is pasted as it stands.

Nothing in this file is sent anywhere by a script.

## Version

| Field | Value |
|---|---|
| Platform | macOS |
| Version | 2.0.0 |
| Build | 1 (tools/macos/archive.sh, docs/BUILDING.md) |
| Minimum macOS | 12.0, Apple silicon and Intel |
| Copyright | 2026 Ryan Merck |
| Support URL | https://github.com/rmerck/multiball-academy/blob/main/docs/SUPPORT.md |
| Marketing URL | (none) |

## Promotional text (170)

```
Fly six sorties, climb from FL100 to FL500 and earn your wings. Two multiballs, a two-ball Dogfight, one table. Free, with no ads, no in-app purchases and no tracking.
```

## Description (4000)

```
Multiball Academy is a flight academy on a pinball table. You have three balls to fly six sorties, earn rank, climb from FL100 to FL500 and, if you are good enough, earn your wings and fly the Air Show.

ONE ORIGINAL TABLE
Seven shots: two loops round the arch, the Runway and Skyway ramps, the Hangar behind its bay doors, the Afterburner lane and the Mission scoop. The Flight Deck, a mini-playfield with its own flipper. R-A-D lanes for the skill shot, jets, a captive G-FORCE ball, a kickback and a Bandit drone that patrols the field.

MULTIBALL
Lock balls in the Hangar for Squadron multiball. Fill the boost meter for Scramble. Pull 3G on the G-FORCE ball to light DOGFIGHT, a two-ball sortie. Jackpots, a super jackpot and the Air Show finale for the best pilots.

SIX SORTIES AND RANK
Each sortie is a timed task, started at the Mission scoop. Pass them to climb the ranks from Rookie, and to climb the Altitude: every level makes the table busier and harder, with faster devices, shorter clocks and the lights moving from day blue to night violet.

MADE FOR THE KEYBOARD
Z and / flip, Space pulls the plunger, X, . and Up nudge the table. P pauses. The whole table and its panel sit side by side in a window of any size or in full screen, sharp on a Retina display. A game you leave is kept and can be continued later.

NO ADS. NO ACCOUNTS.
The game is free. It has no ads, no in-app purchases, no accounts and no tracking, makes no network connections and asks for no permissions. Your high scores and settings stay on your Mac.

A native app for Apple silicon and Intel Macs. Flashes kept within safe limits, and the title's animation follows Reduce Motion.
```

## Keywords (100)

```
pinball,arcade,flipper,multiball,table,retro,flight,pilot,plane,offline,classic,jackpot,tilt
```

## What's new in this version (4000)

Not asked for a first macOS version.

## App Review information

Sign-in required: no. Contact: the account holder's own, as for iOS.

Notes for the reviewer:

```
Multiball Academy is a free pinball game with no accounts, ads, in-app purchases, network access or permissions. It runs in the App Sandbox and keeps its scores, settings and saved game in its container.

To play: press Return on PLAY (arrow keys and Return choose in the menus; F2 also starts a game). Press any key to close the controls guide. Hold Space and let go to shoot the ball. Z raises the left flipper and / the right one. P (or F3) pauses; Esc twice in a pause goes back to the main menu. The About item in the application menu, or F1, opens the About screen.

On a Mac laptop the F keys need the fn key unless they are set as standard function keys; every F-key action also has the keys above.
```

## Screenshots

Under store/screenshots/mac/, 2880 x 1800 (16:10), RGB PNGs with the IHDR, IDAT and IEND chunks only, in this order, with the captions of the iOS set (tools/store/shots.txt):

| # | File | Caption |
|---|------|---------|
| 01 | 01-multiball.png | THREE BALLS AT ONCE |
| 02 | 02-hangar.png | LOCK IT IN THE HANGAR |
| 03 | 03-course.png | SIX SORTIES TO FLY |
| 04 | 04-graduation.png | FLY THE AIR SHOW |
| 05 | 05-table.png | ONE ORIGINAL TABLE |
| 06 | 06-about.png | NO ADS. NO ACCOUNTS. |

How they were made: each frame is the desktop game, drawn by the game's own renderer through pinball_snapshot at two pixels to the point (`pinball_snapshot 30 <name>.png <scene> --idiom desktop --layout 1280x960@2`, the About frame from the `about-info` state), from the staged scenes of core/Scenes.hpp, which set up each moment under the real rules. tools/store/compose.py batch then put each on the backdrop under its caption, in the `mac` set. The About frame shows BUILD 1, the macOS build number.

## Owner checklist in App Store Connect

- [ ] Add the macOS platform to the Multiball Academy record (the app's page, the "+" beside the iOS version, macOS), version 2.0.0.
- [ ] Every field above pasted and the six screenshots uploaded.
- [ ] Build 1 chosen, after it has processed.
- [ ] Shared settings unchanged and still right for the Mac: price Free; every country and region but China mainland, the EU included; not a trader; App Privacy Data Not Collected; age rating 4+.
- [ ] Export compliance: answered by the bundle (ITSAppUsesNonExemptEncryption); no question should appear.
