"""화면(video.mp4) 위에 실제 장면 클립을 패널 자리에 얹는다 → out/comp.mp4
사용: python composite.py <film_dir> <x> <y>"""
import json, subprocess, sys
from pathlib import Path
d = Path(sys.argv[1]); X, Y = sys.argv[2], sys.argv[3]
clips = json.load(open(d / 'out/clips.json'))['clips']
args = ['/home/claude/ffbin/ffmpeg', '-hide_banner', '-loglevel', 'error', '-i', str(d / 'out/video.mp4')]
fl = []; last = '0:v'
for i, c in enumerate(clips, 1):
    args += ['-i', str(d / 'clips' / f"{c['id']}.mp4")]
    t0, t1 = c['t0'], c['t0'] + c['dur']
    fl.append(f"[{i}:v]trim=0:{c['dur']:.3f},setpts=PTS-STARTPTS+{t0:.3f}/TB[c{i}]")
    fl.append(f"[{last}][c{i}]overlay={X}:{Y}:eof_action=pass:enable='between(t,{t0:.3f},{t1:.3f})'[o{i}]")
    last = f'o{i}'
args += ['-filter_complex', ';'.join(fl), '-map', f'[{last}]', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '14', '-pix_fmt', 'yuv420p', '-y', str(d / 'out/comp.mp4')]
subprocess.run(args, check=True); print('comp ok', len(clips))
