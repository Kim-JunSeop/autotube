#!/bin/sh
# AI가 쓰는 전기와 물 — 한 번에 만들기: 사건 목록 → 화면(1920×1080, 24fps) → 믹스 → 합치기(−14 LUFS)
set -e
LIB=/home/claude/lemo-opuscar
HERE=$(cd "$(dirname "$0")" && pwd)
export LIB
export PATH=/home/claude/ffbin:$PATH        # ffmpeg 7 이상 (mux.sh 요구)
[ -f "$LIB/core/render/video.mjs" ] || { echo "set LIB to the library folder"; exit 1; }
cd "$LIB"
node core/render/events.mjs "$HERE"
node core/render/video.mjs "$HERE" --fps 24 --workers 2 --out "$HERE/out/video.mp4"
"$LIB/.venv/bin/python" "$HERE/mix.py"
sh core/render/mux.sh "$HERE/out/video.mp4" "$HERE/out/mix.wav" "$HERE/ai-long.mp4" 24 1
