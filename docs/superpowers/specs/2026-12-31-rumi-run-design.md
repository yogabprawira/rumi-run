# Rumi Run: design

Status: approved by the dad ("write build plan"). "(my call)" marks a choice the builder made, not something the dad asked for.

## Why
A dad wants his 4-year-old son moving, not just watching. The boy's own body is the controller. The dad hosts on his laptop and plugs it into the TV.

## Goals
- Three-lane runner, seen from behind the character. Running, jumping and side steps are read by the laptop webcam.
- Obstacles that make him jump and move.
- Soft pastel look, mostly blue and white. Real 3D models made in Blender, no stick figures.
- Warm, emotional big-sister voice (ElevenLabs v4) that uses his typed name.
- Companion mode: two people (mom, dad or a friend). Characters are picked on screen.
- Background music.
- Runs locally in fullscreen Chrome. Written in Blood wherever the browser allows.

## Non-goals
Internet hosting, accounts, leaderboards, phones, automatic look-alike characters.

## Anti-goals
- He can lose, gets scolded, or gets frustrated.
- Video of the family leaves the laptop.
- The voice sounds robotic.

## Approaches
1. **Blood server + Blood game rules (WebAssembly) + a thin JavaScript layer. Chosen, my call.** JavaScript only does what Chrome needs it for: camera, body tracking, 3D drawing, sound. Costs a small bridge between the two.
2. Blood server only, whole game in JavaScript. Simpler, but the game itself would not be Blood, which was asked for.
3. Native Blood app. Not in Chrome, and no ready-made body tracking.

### What Blood's packages cover (checked in the v0.0.26 source)
- `http`: local server. `audio`: music and sound effects. `math`, `motion`: movement and smooth animation. All used here.
- Jump, run and lane detection from body points is also written in Blood.
- No package found for: webcam access or body tracking. JavaScript fills those gaps, plus the bridge to Chrome's graphics and sound.

### What we take from Bloodlathe (github.com/Sstobo/bloodlathe, MIT, commit 18f1665)
Copied in at that commit with its licences, because the project is days old and says things will break.
- Its humanoid skeleton and recorded moves (Quaternius, CC0): Idle_Loop, Jog_Fwd_Loop, Jump_Start/Loop/Land, Dance_Loop. The wobble is ours. Walking pace and stride are fitted to child-sized bodies.
- Its Blood `model` and `moves` packages, to read .glb files and play moves.
- Its browser bridge to WebGPU (stage/engine/web). Its own drawing engine is only published compiled, so our soft pastel drawing code is written in Blood.
- Not used: its picture-to-character maker. It needs an outside image maker and gives one fixed look per character; we need swappable hair, skin and outfit colors. Characters are made in Blender on the same skeleton.
- First build step is a small proof: one character jogging in Chrome at 60 frames a second on this M1 with body tracking on. If it fails, three.js draws instead and the rest stays the same.
  **Measured 2026-12-31 on the M1, filmed stand-in, 2160x1167:** 99.9% of frames within 20 ms, 60 frames a second, 27 body readings a second. Passed; three.js isn't used.

## What he sees
Name and character screen -> stand-still check -> 3-2-1 -> run -> dance and stars -> play again.

    +--------------------------------------------------+
    |  * 12                                  [camera]  |
    |              clouds, soft blue hills             |
    |                  \    |    |    /                |
    |                 \   ~puff~  |    \               |
    |                \     |  *   |     \              |
    |               \      | (back) |    \             |
    |                  "Jump, <name>!"                 |
    +--------------------------------------------------+

## Play (my calls unless listed in Goals)
- Running on the spot moves the world. Stopping slows it to a gentle idle, and the voice invites him back.
- Low obstacles (cloud puffs, logs): jump. Tall ones (snowmen, balloons): change lane. Stars reward both. No ducking.
- Obstacles come one at a time, with a large picture cue and a voice cue well ahead.
- A bump is a wobble and a cheer. No lives, no game over.
- A run lasts 2 minutes, then a dance and a rest. It speeds up only slightly.
- If a player leaves the camera view, the game pauses until they return.
- Keyboard controls also work, for testing and for a grown-up helping.

## Characters
Boy, girl, mom, dad, with choices of hair, skin and outfit colors. Rounded toy-like shapes. Animations: idle, run, jump, wobble, cheer.

## Body tracking
- MediaPipe pose tracking (JavaScript library), running inside Chrome, for one or two people. Its files are served from the laptop.
- A stand-still check learns each player's height and center spot, so a small child and a tall dad both work.
- Jump = hips rise relative to body size. Run = legs or hips bobbing in rhythm. Lane = side step from their own center, mirrored so his left is the screen's left.
- Sensitivity sliders on a grown-up settings panel.

## Companion mode
Each player gets their own three-lane path, side by side (my call: one shared path would make two people bump into each other in the room). Stars are pooled, so it is teamwork and not a contest.

## Voice
- A set of short lines with emotion tags is made once per name, before play, then saved on the laptop. Cheers play instantly and replaying costs nothing.
- Sent to ElevenLabs: the typed names and the cheer lines. Nothing else.
- Key read from ~/.config/rumi-run/elevenlabs.key by the Blood server. Never sent to the browser or logged.
- No key or no internet: previously saved lines play. For a new name the game shows on-screen text, not a robotic voice.

## Music
An original soft loop composed and rendered with Blood's own `audio` package, no licensing. It gets quieter when the voice speaks. Separate volume controls.

## Safety and privacy
- Server listens only on this laptop (127.0.0.1). Video is never recorded or sent.
- Start screen reminds the grown-up to clear space and stand him back far enough to show his whole body.

## Checks
- Blood tests for lanes, jumps, obstacles, bumps, pausing and name handling.
- Recorded or synthetic movement tests for the tracker logic.
- Played through in Chrome in one- and two-player modes using the keyboard.
- Needs the family: real jumping and running in their room, then tuning the sliders.

## Left to the builder
Exact models, scenery, melody, cheer wording, voice choice, screen layout.
