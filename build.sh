#!/bin/sh
# Rebuild BLOODTIDE: film + score + live wasm (see README "Rebuild everything").
set -e
cd "$(dirname "$0")"
export PATH="$HOME/.local/bin:/tmp/bloodbin:$PATH"
bloodw build --release -o tide
./tide audio out/score.wav
mkdir -p out/scenes out/parts
for s in 0 1 2 3 4 5 6; do ./tide film $s out/scenes/s$s.rgb 540 960 & done; wait
for i in 0 1 2 3; do python3 tools/compose.py part $((i*240)) 240 out/parts/p$i.rgb & done; wait
cat out/parts/p0.rgb out/parts/p1.rgb out/parts/p2.rgb out/parts/p3.rgb > out/final.rgb
ffmpeg -y -loglevel error -f rawvideo -pix_fmt rgb24 -s 1080x1920 -r 30 -i out/final.rgb -i out/score.wav   -c:v libx264 -preset slow -crf 15 -pix_fmt yuv420p -profile:v high -level 4.2 -movflags +faststart   -c:a aac -b:a 256k -ar 48000 -shortest out/bloodtide.mp4
bloodw build live --target wasm32-unknown-unknown --emit cdylib -o live/tide.wasm
python3 tools/build_live.py
echo "built: out/bloodtide.mp4, live/index.html"
