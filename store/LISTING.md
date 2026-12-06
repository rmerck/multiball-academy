# App Store listing

The text for the App Store Connect record of Multiball Academy 2.0, iPhone and iPad, and what the account holder sets there by hand. Each field below is pasted as it stands; the limits are App Store Connect's.

Nothing in this file is sent anywhere by a script. Submitting is done in App Store Connect by the account holder.

## Record

| Field | Value |
|---|---|
| Name (30) | Multiball Academy |
| Bundle ID | io.github.rmerck.multiballacademy |
| Version | 2.0.0 |
| Primary category | Games, Arcade |
| Secondary category | Games, Simulation |
| Price | Free |
| Availability | All countries and regions, the European Union included |
| In-app purchases | None |
| Age rating | 4+ (no objectionable content of any kind; no web access, no user content, no gambling) |
| Copyright | 2026 Ryan Merck |
| Support URL | https://github.com/rmerck/multiball-academy/blob/main/docs/SUPPORT.md |
| Privacy Policy URL | https://github.com/rmerck/multiball-academy/blob/main/docs/PRIVACY.md |
| Marketing URL | (none) |

No email address is given anywhere in the listing. The support page is the contact.

## Subtitle (30)

```
A flight academy pinball table
```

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

MADE FOR TOUCH
Hold anywhere on the left or right half of the screen to flip. Launch, nudge and pause buttons sit under your thumbs. It plays in portrait on iPhone, beside its panel on the unfolded iPhone Duo, and in any orientation and window size on iPad. A game you leave is kept and can be continued later.

NO ADS. NO ACCOUNTS.
The game is free. It has no ads, no in-app purchases, no accounts and no tracking, makes no network connections and asks for no permissions. Your high scores and settings stay on your device.

Haptics on iPhone, VoiceOver for the menus and the About screen, and flashes kept within safe limits.
```

## Keywords (100)

```
pinball,arcade,flipper,multiball,table,retro,flight,pilot,plane,offline,classic,jackpot,tilt
```

## What's new in this version (4000)

```
A new, original flight-academy table with two multiballs, a two-ball Dogfight, six sorties and Altitude levels from FL100 to FL500.
```

## App Privacy

Data collection: **Data Not Collected**. The game has no analytics, advertising, accounts or third-party code and makes no network connections (docs/PRIVACY.md). The privacy manifest in the bundle (packaging/ios/PrivacyInfo.xcprivacy) declares the same.

## App Review information

Sign-in required: no. Contact name and phone: the account holder's own, entered in App Store Connect (they are shown to Apple only, never on the store).

Notes for the reviewer:

```
Multiball Academy is a free pinball game with no accounts, ads, in-app purchases, network access or permissions.

To play: tap PLAY, then tap anywhere to close the touch controls guide. Hold LAUNCH and let go to shoot the ball. Hold anywhere on the left or right half of the screen to raise that flipper. The pause button (top) opens the menu.

The PRIVACY POLICY button on the About screen asks the system to open the policy page in the browser; the game itself makes no connection.
```

## Screenshots

All under store/screenshots/, framed PNGs (RGB, no alpha, no metadata chunks) at the native size of each set. The contact sheet store/screenshots/contact.png shows all of them.

| # | File | Caption | What the frame shows |
|---|------|---------|----------------------|
| 01 | 01-multiball.png | THREE BALLS AT ONCE | Squadron multiball just started: SQUADRON MULTIBALL on the display, three balls on the table |
| 02 | 02-hangar.png | LOCK IT IN THE HANGAR | BALL 1 LOCKED, a ball parked in the Hangar, a new ball on the plunger |
| 03 | 03-course.png | SIX SORTIES TO FLY | the Gunnery sortie running (HIT THE BANDIT in the course window), ball in play |
| 04 | 04-graduation.png | FLY THE AIR SHOW | the Air Show, the graduation round, reached in play: AIR SHOW on the display, three balls |
| 05 | 05-table.png | ONE ORIGINAL TABLE | a new game: LAUNCH THE BALL, ball on the plunger |
| 06 | 06-about.png | NO ADS. NO ACCOUNTS. | the ABOUT tab: privacy statement, version 2.0.0, BUILD 5, PRIVACY POLICY |

| Set | Simulator | Size | Files |
|-----|-----------|------|-------|
| iphone-6.3 | iPhone 18 Pro | 1206 x 2622 | 01 to 06 |
| iphone-6.9 | iPhone 18 Pro Max | 1320 x 2868 | 01 to 06 |
| ipad-13 | iPad Pro 13-inch (M5) | 2064 x 2752 | 01 to 06 |
| duo-outer | iPhone Duo, outer display | 1398 x 2034 | 05-table.png |
| duo-inner | iPhone Duo, inner display (unfolded, landscape) | 2853 x 2007 | 01-multiball.png, 05-table.png |

How they were made: every frame is the Release build 5 app running in the simulator with the real rules; nothing in the gameplay is drawn or composited. The table and About frames come from a fresh launch. For the multiball, Hangar, sortie and Air Show frames, the reflex bot from tests/bots played whole games on pinball_core (built with the same build number). A short time before each moment, the game was written as an ordinary save file with save::encode. Each save was checked by restoring it in a fresh game and playing on with no buttons until the moment came again. The save was then copied into the app's container and resumed with CONTINUE, and the moment happened live in the app. tools/store/capture.sh burst recorded each one, the best frame was picked by eye, and tools/store/compose.py batch added the caption band and backdrop. The Air Show is a genuine one the bot reached, so the COMBO 3X fallback was not needed.

The iPhone Duo inner frames were taken with the simulated hinge open (flat), where the game lays out its table beside the panel in landscape; App Store Connect takes them at 2853 x 2007. The small square in the left margin of those frames is the game's left flipper pad, drawn as an outline where the margin is too narrow for a key.

## Owner checklist in App Store Connect

Done by the account holder before submitting:

- [ ] Pricing and Availability: price Free; select all countries and regions, every EU country included.
- [ ] Business, Compliance: answer the Digital Services Act trader question. "Not a trader" fits a personal, non-commercial project and publishes nothing; a trader's contact details (an email, a phone number and an address) are shown on the EU product page.
- [ ] App Privacy: Data Not Collected.
- [ ] Age rating questionnaire: none of the content applies (4+).
- [ ] Support and privacy URLs above both load.
- [ ] Every field above pasted, the screenshots uploaded, the build 5 binary chosen.
- [ ] Export compliance: answered by the bundle (ITSAppUsesNonExemptEncryption in Info.plist); no question should appear.

Note: docs/SUPPORT.md and docs/PRIVACY.md, which the URLs above point to, still give a contact email. Remove it there if no email should be public at all.
