#!/bin/sh
# Builds the game for Chrome into web/out/web.
set -e
cd "$(dirname "$0")"
mkdir -p web/out/web
blood build game.start --target wasm32-unknown-unknown --emit cdylib -o web/out/web/game.wasm
rm -rf web/draw && mkdir web/draw && cp draw/*.wgsl web/draw/
cp library/parts/humanoid/humanoid.moves web/assets/
