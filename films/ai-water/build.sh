#!/bin/sh
# AI가 마시는 물 — 한 번에 만들기: 사건 목록 → 화면(1080×1920, 24fps) → 믹스 → 합치기(−14 LUFS)
set -e
LIB=/home/claude/lemo-opuscar
HERE=$(cd "$(dirname "$0")" && pwd)
export LIB
export PATH=/home/claude/ffbin:$PATH        # ffmpeg 7 이상 (mux.sh 요구)
[ -f "$LIB/core/render/video.mjs" ] || { echo "set LIB to the library folder"; exit 1; }
cd "$LIB"
node core/render/events.mjs "$HERE" --size 1080x1920
node core/render/video.mjs "$HERE" --fps 24 --workers 2 --size 1080x1920 --out "$HERE/out/video.mp4"
"$LIB/.venv/bin/python" "$HERE/mix.py"
sh core/render/mux.sh "$HERE/out/video.mp4" "$HERE/out/mix.wav" "$HERE/ai-water.mp4" 24 1
