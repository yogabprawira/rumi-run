# Rumi Run

Run on the spot, jump and step to the side in front of the laptop: the child on the TV does the same.

**Play:** double-click `play.command`. It starts the game on this laptop and opens Chrome at http://localhost:8080. Allow the camera. Close the small black window to stop.

**Before you start:** clear the floor, put the laptop near the TV, and stand back until the camera sees the feet. With two players, player one stands on the left.

**Too hard or too easy?** Hold the ⚙ in the corner for two seconds: how high a jump must be, how lively running must be, how wide a side step must be, the volumes, and which camera.

**Without the camera:** arrows and Space, hold W to run. Second player: J, L and I, hold K to run. Esc goes back to the start.

**Her voice** comes from ElevenLabs, once for each new name (about 15 seconds, about 600 letters of credit; two names cost about 900). After that it is on this laptop and needs no internet. The key is in `~/.config/rumi-run/elevenlabs.key` and is only ever sent to ElevenLabs. The camera's picture never leaves Chrome.

## For whoever changes it

`rules/` movement and game rules · `game/` the game loop · `draw/` WebGPU drawing · `server/` files and voice · `tunes/` music and effects · `art/` Blender characters · `web/` the page.

- `./build.sh` after a change in `rules`, `game` or `draw`
- `blood check && blood test`
- `blender -b -P art/make.py` after a change of the characters, then `node art/check.mjs`
- `blood run tunes.main` after a change of the music
- http://localhost:8080/?film (or `?film=two`) plays with a filmed stand-in instead of the camera

Libraries and where they come from: `vendor/`, `web/vendor/SOURCES.md`.
