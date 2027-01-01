#!/bin/sh
# Mac: double-click to play. Linux: ./play.command. Close this window to stop.
cd "$(dirname "$0")"
export PATH="$PATH:$HOME/.blood/bin:$HOME/.local/bin:/opt/homebrew/bin:/usr/local/bin"
[ "$(uname)" = Darwin ] && xattr -dr com.apple.quarantine . 2>/dev/null # a download: ask about this file only, not about each
[ -f web/out/web/game.wasm ] || ./build.sh || exit 1
show() {
  [ "$(uname)" = Darwin ] && { open -a "Google Chrome" "$1"; return; }
  for b in google-chrome google-chrome-stable chromium chromium-browser xdg-open; do command -v $b >/dev/null && { $b "$1" >/dev/null 2>&1; return; }; done
}
(for i in $(seq 240); do curl -s -o /dev/null http://localhost:8080/ && break; sleep 0.5; done; show http://localhost:8080/) &
curl -s -o /dev/null http://localhost:8080/ && exit
[ -x ./rumi-run ] && exec ./rumi-run # the released game: no Blood needed
exec blood run server.main
