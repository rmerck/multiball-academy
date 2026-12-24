# Abyss Carnival — Audio, Music & Sound Design

**Table ID:** `abyss_carnival`  
**Audio Format:** Delivered in `tools/art/tables/abyss_carnival/audio/` as **48 kHz, 16-bit PCM WAV** (music tracks in stereo; SFX in stereo/mono as appropriate), indexed in `audio/audio.json` with exact sample loop points, integrated loudness (LUFS / peak dBFS), and gameplay trigger IDs.

---

## 1. Musical Identity

**Abyss Carnival** fuses **early-1990s arcade FM/wavetable pinball spectacle** with a **bioluminescent underwater Victorian funfair**: sparkling calliope organ chimes, rubbery electric-cyan synth basslines, punchy crisp arcade drum machines, brassy fairground fanfares, and shimmering liquid-chorus arpeggios. 100% original compositions — zero imitation of any existing game, film, or band.

### Soundtrack Tracks (Seamless Loops)

| File | Event / State | Tempo & Meter | Key & Mode | Instrumentation & Arrangement | Loop Design |
|---|---|---|---|---|---|
| `music_main_loop.wav` | Normal playfield play, Attraction Mode background | **136 BPM**, 4/4 | **D Dorian** | Bubbly FM electric-piano & marimba ostinato, bouncy octave synth-bass, playful brass-and-calliope carnival lead motif, crisp gated-snare arcade drums, sparkling sonar ping countermelody | Clean seamless beat-aligned loop (`audio.json` exact sample start/end), target `-14.0 LUFS` |
| `music_multiball.wav` | **Feeding Frenzy**, **Tidal Surge**, and **Carousel Chaos** Multiballs | **152 BPM**, 4/4 | **E Minor / Phrygian bursts** | Driving double-time synth bass, urgent swirling calliope-brass stabs, blazing electric-lead arpeggios, shimmering hi-hat cascades, deep sub-bass pulse on downbeats | High-energy seamless loop, target `-12.5 LUFS` |
| `music_wizard_mode.wav` | **GRAND ABYSS PARADE** Wizard Mode | **162 BPM**, 4/4 | **F# Minor -> A Major** triumph lift | Full carnival fanfare brass swells, triumphant blazing arcade synth melody, rapid harmonic arpeggio fireworks, thunderous timpani-meets-arcade-kick percussion, glittering bell chimes | Climax-sustaining seamless loop, target `-12.0 LUFS` |

---

## 2. Sound Effects Catalogue

All SFX live in `audio/` at **48 kHz WAV** and are designed for tight zero-latency pinball feel (instant transient attack `< 3 ms`, clean decay tails that cut through music without muddying the low end).

| File | Trigger Event (`layout.json` / `design.md`) | Sonic Shape & Synthesis Spec |
|---|---|---|
| `sfx_bumper_jelly.wav` | `bumper_jelly_cyan/magenta/lime/uv` | Electric bioluminescent "zapp-boing!" — snappy 800->180 Hz resonant sine pitch-drop + bubbly watery FM harmonic burst + crisp 3.5 kHz glass chime transient (~210 ms) |
| `sfx_slingshot.wav` | `slingshot_left/right` | Taut pneumatic arcade rubber snap + bright rising marimba-brass double-chirp (~160 ms) |
| `sfx_ramp_whoosh.wav` | `ramp_coral_coaster`, `ramp_abyss_drop`, `ramp_pier_diverter` | Sweeping liquid-neon filter whoosh rising across 300 Hz -> 4.2 kHz accompanied by sparkling ascending glass-bell arpeggio (~750 ms) |
| `sfx_anglerfish_jaw.wav` | `toy_anglerfish` jaw opening / bash hit | Heavy riveted brass-gear groan + cavernous low-pass sub-bass sea-monster gulp (120 -> 45 Hz) + crackling electric-lime neon arc (~680 ms) |
| `sfx_ball_lock.wav` | `hole_maw_lock` (Ball 1 / Ball 2 locked) | Satisfying mechanical ratchet-clunk into a dramatic rising 4-note brass-and-bell carnival fanfare in D Dorian with shimmering underwater reverb (~1.15 s) |
| `sfx_jackpot.wav` | Multiball Jackpot / Super Jackpot (`lamp_super_jackpot`) | Explosive arcade brass chord stab + rapid gleaming xylophone/FM-bell waterfall + celebratory neon laser sweep (~1.45 s) |
| `sfx_spinner_tick.wav` | `spinner_left_orbit`, `spinner_center_jelly` | Ultra-crisp 45 ms metallic brass-starfish click with watery pitch sparkle (code pitches up sequentially per spin!) |
| `sfx_drop_target.wav` | `drop_maw_*`, `drop_ride_*` | Punchy wooden-brass carnival booth knock + glassy harmonic pop (~140 ms) |
| `sfx_standup_target.wav` | `standup_*` (`C-A-R-N-I-V-A-L`, `F-U-N`) | Bright crystalline shell ping with quick pitch envelope (~130 ms) |
| `sfx_captive_nautilus.wav` | `captive_nautilus` | Resonant hollow conch-shell / submarine sonar bell strike with ascending harmonic ring (~360 ms) |
| `sfx_kickback.wav` | `kickback_left` | Pressurized hydraulic piston punch + upward electric aqua laser whip (~320 ms) |
| `sfx_drain.wav` | Ball past `drainY` | Comic-dramatic descending bubbling trombone-synth glissando (440 -> 70 Hz) dissolving into rising underwater bubbles (~1.10 s) |
| `sfx_game_over.wav` | Final ball drained, Game Over | Wistful descending fairground calliope cadence resolving onto a deep resonant ocean-trench gong & fading bubble shimmer (~2.40 s) |

---

## 3. Voice Callout Script (Reference for Future Speech / TTS Integration)

Delivered here as exact lines & emotional delivery notes for the Octopus Ringmaster carnival barker (theatrical, buoyant, gravelly-playful underwater showman with light cavernous chamber reverb):
- **Skill Shot:** *"Step right up — bullseye in the deep!"*
- **Maw Jaw Opens:** *"Open wide! Feed the Maw!"*
- **Ball Locked (1 / 2):** *"Pearl one swallowed!"* / *"Two down the hatch — one more for frenzy!"*
- **Feeding Frenzy Multiball:** *"FEEDING FRENZY! ALL HANDS ON THE FLIPPERS!"*
- **Tidal Surge Multiball:** *"MAXIMUM VOLTAGE! TIDAL SURGE!"*
- **Carousel Chaos Multiball:** *"HOLD ONTO YOUR HATS — CAROUSEL CHAOS!"*
- **Pier Deck Open:** *"Ride the Abyss to the Pier Deck!"*
- **Jackpot / Super Jackpot:** *"COLOSSAL JACKPOT!"* / *"SUPER JACKPOT FROM THE TRENCH!"*
- **Grand Abyss Parade:** *"LADIES AND LEVIATHANS — THE GRAND ABYSS PARADE!"*
- **Tilt:** *"Easy there, sailor — don't rock the carnival!"*
- **Game Over:** *"The tide rolls out... come back to the Abyss!"*
