#!/bin/sh
# Packs the game for computers without Blood, for the kind of computer this runs on: dist/rumi-run-<name>.(tar.gz|zip)
set -e
cd "$(dirname "$0")"
case "$(uname -s)-$(uname -m)" in
  Darwin-arm64) name=mac exe=rumi-run play=play.command ;;
  Linux-x86_64) name=linux exe=rumi-run play=play.command ;;
  MINGW*-x86_64|MSYS*-x86_64) name=windows exe=rumi-run.exe play=play.bat ;;
  *) echo "no release for this computer"; exit 1 ;;
esac
curl -s -o /dev/null http://localhost:8080/ && { echo "close the running game first"; exit 1; }
out=dist/$name/rumi-run
rm -rf "dist/$name" && mkdir -p "$out/licenses"
blood build server.main --release -o "$out/$exe"
# only what git knows: web/assets/voice has the children's names in it
git ls-files web | tar -cf - -T - | tar -xf - -C "$out"
cp "$play" "$out/"
cp vendor/BLOODLATHE-* library/parts/humanoid/LICENSE-quaternius.txt "$out/licenses/"
# Windows has these only after some other program brought them
[ $name != windows ] || cp /c/Windows/System32/vcruntime140.dll /c/Windows/System32/vcruntime140_1.dll "$out/"

# does it serve the game from its own folder?
(cd "$out" && exec "./$exe") & pid=$!
trap 'kill $pid 2>/dev/null || true' EXIT
curl -fsS --retry 20 --retry-delay 1 --retry-connrefused -o /dev/null http://localhost:8080/
curl -fsS http://localhost:8080/out/web/game.wasm | cmp - web/out/web/game.wasm
kill $pid

if [ $name = windows ]; then (cd dist/windows && 7z a -bso0 ../rumi-run-windows.zip rumi-run)
else tar -czf "dist/rumi-run-$name.tar.gz" -C "dist/$name" rumi-run; fi
echo "ok: dist/rumi-run-$name"
