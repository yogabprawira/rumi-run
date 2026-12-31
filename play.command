#!/bin/sh
# Double-click to play. Close this window to stop.
cd "$(dirname "$0")"
export PATH="$PATH:$HOME/.blood/bin:$HOME/.local/bin:/opt/homebrew/bin:/usr/local/bin"
[ -f web/out/web/game.wasm ] || ./build.sh || exit 1
(for i in $(seq 60); do curl -s -o /dev/null http://localhost:8080/ && break; sleep 0.5; done; open -a "Google Chrome" http://localhost:8080/) &
curl -s -o /dev/null http://localhost:8080/ || exec blood run server.main
