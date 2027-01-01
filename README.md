# Rumi Run

Run on the spot, jump and step to the side in front of the laptop: the child on the TV does the same.

**Just play:** get the file for your computer from [Releases](https://github.com/yogabprawira/rumi-run/releases/latest) and unpack it. You need a webcam and a current Google Chrome, nothing else. Then open the file in the table.

- **Mac** (Apple chip, macOS 15 or newer): the first time, macOS refuses. Click Done, then System Settings, Privacy & Security, Open Anyway.
- **Windows**: unpack the whole zip first. If "Windows protected your PC" appears: More info, Run anyway.
- **Linux**: 64-bit, Ubuntu 24.04, Debian 13 or newer.

**Play** (the download, or this folder after the one-time setup below)

| | |
|---|---|
| Mac | double-click `play.command` |
| Linux | `./play.command` in a terminal |
| Windows | double-click `play.bat` |

It starts the game on this computer and opens Chrome at http://localhost:8080. Allow the camera. Close the terminal window to stop. The first start takes longer and needs internet.

**Before you start:** clear the floor, put the laptop near the TV, and stand back until the camera sees the feet. With two players, player one stands on the left.

**Too hard or too easy?** Hold the ⚙ in the corner for two seconds: how high a jump must be, how lively running must be, how wide a side step must be, the volumes, and which camera.

**Without the camera:** arrows and Space, hold W to run. Second player: J, L and I, hold K to run. Esc goes back to the start.

**Her voice** comes from ElevenLabs, once for each new name (about 15 seconds, about 600 letters of credit; two names cost about 900). After that it is on this laptop and needs no internet. The key is only ever sent to ElevenLabs. The camera's picture never leaves Chrome.

## Setup, once for each computer (not for the download)

Made and tested on a Mac with an M1. **Linux and Windows have not been tried yet**; Blood itself calls its Windows version experimental.

You need a webcam, a current Google Chrome, Git, [Blood](https://github.com/anomalyco/blood) 0.0.26, and this whole folder. Copy the folder with `web/assets/voice` in it and the voice clips already made come along.

### Mac (macOS 15 or newer, Apple chip)

```sh
xcode-select --install
curl -fsSL https://blood-lang.org/install.sh | sh
```

Open a new terminal, then:

```sh
blood toolchain install 0.0.26
blood toolchain default 0.0.26
```

### Linux (64-bit, processor from about 2013 or newer)

Install Clang 16 or newer, curl 8.3 or newer and Git. On Ubuntu 24.04 or Debian 13:

```sh
sudo apt install clang lld curl git
curl -fsSL https://blood-lang.org/install.sh | sh
```

Open a new terminal, then:

```sh
blood toolchain install 0.0.26
blood toolchain default 0.0.26
```

Chrome draws the game with WebGPU, which is newer on Linux than elsewhere: Intel graphics from about 2020 need Chrome 144, NVIDIA needs Chrome 147 with Wayland and a driver from 2024 or later. If the page says there is no WebGPU, look at `chrome://gpu`.

### Windows (10 or 11, 64-bit)

1. Install [Git](https://git-scm.com/download/win), [LLVM](https://github.com/llvm/llvm-project/releases) 16 or newer (let it add itself to PATH), and [Visual Studio Build Tools](https://visualstudio.microsoft.com/downloads/) with "Desktop development with C++".
2. In PowerShell:

```powershell
curl.exe -fsSLo install.ps1 https://raw.githubusercontent.com/anomalyco/blood/HEAD/tools/install/install.ps1
powershell -ExecutionPolicy Bypass -File install.ps1 -Version 0.0.26
```

Her voice needs curl 8.3 or newer: `curl.exe --version` tells, and Windows Update brings it.

### Her voice (optional)

Without a key everything works, but her words are written on the screen. To hear her, put your ElevenLabs key, and nothing else, in this file and save:

```sh
mkdir -p ~/.config/rumi-run && nano ~/.config/rumi-run/elevenlabs.key && chmod 600 ~/.config/rumi-run/elevenlabs.key
```

On Windows, in PowerShell:

```powershell
mkdir -Force "$HOME\.config\rumi-run"; notepad "$HOME\.config\rumi-run\elevenlabs.key"
```

### If it doesn't start

- **`blood` is not found:** open a new terminal; on Windows, sign out and in again.
- **Port 8080 is taken:** another program uses it. Close that one.
- **No camera:** click the icon left of the address in Chrome and allow it. On a Mac also look at System Settings, Privacy & Security, Camera; on Windows at Settings, Privacy, Camera.

## For whoever changes it

`rules/` movement and game rules · `game/` the game loop · `draw/` WebGPU drawing · `server/` files and voice · `tunes/` music and effects · `art/` Blender characters · `web/` the page.

- `./build.sh` after a change in `rules`, `game` or `draw` (on Windows in Git Bash)
- `blood check && blood test`
- `./release.sh` packs the game for computers like this one into `dist/`; run it once on a Mac, on Linux and on Windows (in Git Bash)
- `gh release create v1.0.0 dist/rumi-run-*` puts it on GitHub; from the other computers, `gh release upload v1.0.0 dist/rumi-run-*` adds theirs
- `blender -b -P art/make.py` after a change of the characters, then `node art/check.mjs`
- `blood run tunes.main` after a change of the music
- http://localhost:8080/?film (or `?film=two`) plays with a filmed stand-in instead of the camera

Libraries and where they come from: `vendor/`, `web/vendor/SOURCES.md`.
