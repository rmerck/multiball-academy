# Voltage Fang Festival — Soundtrack, Audio & SFX Design

Original stadium-shaking **monster rooftop rock-concert** audio palette — completely distinct from Abyss Carnival's aquatic calliope and Molten Sugar Kingdom's copper candy foundry: crunchy overdriven electric guitar power chords, thundering rock drum fills, turntable vinyl scratches, sub-bass stadium amp rumble, screaming retro synth solos, and roaring crowd fireworks! Zero imitation of any real song, artist, or band.

## 1. Original Music Loops (`lyria-4`, 48 kHz 16-bit Stereo PCM WAV, equal-power seamless loop crossfade `< 0.5 dB` seam step)
1. **`audio/music_main_loop.wav` (138 BPM, E Minor Pentatonic):** Driving arena-rock groove with punchy crunchy rhythm guitar riffs, funky slap-bass lines, energetic live rock drum kit groove, bright retro keytar synth hooks, and subtle turntable scratch accents.
2. **`audio/music_multiball.wav` (158 BPM, F# Minor):** Blistering double-kick stadium thrash-rock & synthwave anthem — shredding electric guitar lead arpeggios, roaring brass/synth power stabs, furious snare rolls, and arena energy!
3. **`audio/music_wizard_mode.wav` (170 BPM, G Minor -> B-flat Major):** Colossal rooftop encore grand finale — soaring harmonized dual-lead guitars, thundering stadium percussion, fireworks swells, and euphoric victorious rock-anthem climax!

## 2. Synthesized Sound Effects (`make_audio.py`, 48 kHz 16-bit Stereo PCM WAV)
All 32 SFX files map 1:1 to EVERY Voltage Fang Festival hardware ID and core game event in `audio/audio.json`:
- `sfx_drum_snare.wav`, `sfx_drum_tom.wav`, `sfx_drum_cymbal.wav`: Distinct punchy snare crack (`bumper_drum_snare`), resonant rock tom boom (`bumper_drum_tom_l`, `bumper_drum_tom_r`), and bright metallic crash cymbal (`bumper_drum_cymbal`) for the 4-Bumper Drum-Kit Nest!
- `sfx_slingshot.wav`: Punchy guitar-amp cabinet thump + crisp power-chord mute (`sling_amp_right`).
- `sfx_spinner_vinyl.wav`: Authentic rhythmic vinyl record scratch-zip per spin (`spinner_vinyl_record`, `spinner_left_lightning`).
- `sfx_turntable_whirl.wav`: Pitch-bending DJ turntable spin-up + neon synth sweep (`toy_vinyl_turntable`).
- `sfx_ramp_guitar.wav`: Blazing ascending electric-guitar tap-shred arpeggio (`ramp_guitar_fretboard`, `rail_truss_right`).
- `sfx_ramp_crowd_surf.wav`: Whooshing stadium crowd cheer swell + high-gain harmonic dive (`ramp_crowd_surf`, `rail_truss_left`).
- `sfx_kaiju_jaw.wav`: Monster stadium synth-roar + heavy steel jaw clank (`toy_kaiju_singer`).
- `sfx_kaiju_lock.wav`: Sub-bass monster gulp + triumphant roaring power-chord triad (`hole_kaiju_mouth`).
- `sfx_stage_vuk.wav`: Pressurized pyrotechnic confetti-cannon pop (`hole_stage_vuk`).
- `sfx_soundboard_scoop.wav`: Retro synth console bleep-chord + mic feedback ping (`hole_soundboard_scoop`).
- `sfx_drop_jam_rok.wav`: Punchy distorted bass-string slap + stage-monitor clack (`drop_jam_j/a/m`, `drop_rok_r/o/k`).
- `sfx_amp_standup.wav`: Punchy overdriven guitar harmonic chime (`target_amp_a/m/p`, `target_speaker_hi/sub`, `target_solo_1..3`).
- `sfx_captive_pick.wav`: Crisp electric guitar pick harmonic pinch-squeal (`captive_guitar_pick`).
- `sfx_diverter_stage.wav`: Road-case latch clank + amp hum (`diverter_stage_right`, `gate_plunger_exit`).
- `sfx_kickback_amp.wav`: Explosive guitar-feedback laser blast + cymbal crash (`kickback_amp_left`, `post_encore_save`).
- `sfx_rollover_amp.wav`: Bright glowing electric synth-bell ping (`roll_amp_skill_1..3`, `roll_stage_1..3`, `roll_left_outlane`, `roll_left_inlane`, `roll_right_inlane`).
- `sfx_pyro_riser_rise.wav`, `sfx_pyro_riser_hit.wav`, `sfx_pyro_riser_lower.wav`: Hydraulic stage-lift rise + pyro blast, high-voltage guitar-pyro power slam, and hydraulic descent lock (`rising_pyro_riser:rise/hit/lower`).
- Core table-unique game event cues: `sfx_flip_left.wav` (`flip_left`), `sfx_flip_right.wav` (`flip_right`), `sfx_launch.wav` (`launch`), `sfx_hole_out.wav` (`holeOut`), `sfx_nudge.wav` (`nudge`), `sfx_tilt.wav` (`tilt`), `sfx_ball_saved.wav` (`ballSaved`), `sfx_extra_ball.wav` (`extraBall`).
- `sfx_jackpot.wav`, `sfx_drain.wav`, `sfx_game_over.wav`: Stadium encore power-chord fanfare, amp power-down whammy dive, and unplugged-cable finale cadence.
