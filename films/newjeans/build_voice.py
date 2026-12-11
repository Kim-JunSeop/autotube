"""문장별 3번 목소리 wav → out/voice.wav(48k) + out/cues.json + out/clips.json
사용: python build_voice.py <script.json> <voice_dir> <film_dir> [clipspec.json] [only_ids,comma]"""
import json, sys
from pathlib import Path
import numpy as np, soundfile as sf, soxr, yaml
sys.path.insert(0, '/home/claude/autotube-repo')
from autotube.tts import speakable, voice_key

script, vdir, fdir = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
spec = json.load(open(sys.argv[4])) if len(sys.argv) > 4 else []
only = set(sys.argv[5].split(',')) if len(sys.argv) > 5 else None
cfg = yaml.safe_load(open('/home/claude/autotube-repo/config.yaml'))['free']
SR = 48000

def trim(x, thr=10 ** (-42 / 20), pad=.04):
    a = np.abs(x); idx = np.where(a > thr)[0]
    if not len(idx): return x
    i0 = max(0, idx[0] - int(pad * SR)); i1 = min(len(x), idx[-1] + int(pad * SR * 2)); return x[i0:i1]

d = json.load(open(script)); out = []; cues = []; t = .6
out.append(np.zeros(int(t * SR), np.float32))
for gi, sc in enumerate(d['scenes']):
    for si, s in enumerate(sc['sentences']):
        k = voice_key(speakable(s), cfg['voice'], cfg['rate'])
        f = vdir / f'{k}.wav'
        if not f.exists(): sys.exit(f'missing {f} for: {s}')
        x, sr = sf.read(f, dtype='float32')
        if x.ndim > 1: x = x.mean(1)
        if sr != SR: x = soxr.resample(x, sr, SR).astype(np.float32)
        x = trim(x); dur = len(x) / SR
        cues.append({'g': sc['id'], 's': si, 'text': s, 't0': round(t, 3), 't1': round(t + dur, 3)})
        out.append(x); t += dur
        last = si == len(sc['sentences']) - 1
        gap = (.75 if gi < len(d['scenes']) - 1 else 0) if last else (.15 if s.rstrip().endswith(',') else .32)
        if last and sc['id'] in ('open', 'end'): gap = 1.0
        out.append(np.zeros(int(gap * SR), np.float32)); t += gap
v = np.concatenate(out); (fdir / 'out').mkdir(exist_ok=True)
pk = np.abs(v).max(); v = v / pk * .89
sf.write(fdir / 'out/voice.wav', v, SR, subtype='PCM_24')
json.dump(cues, open(fdir / 'out/cues.json', 'w'), ensure_ascii=False, indent=0)
dur = round(cues[-1]['t1'] + 3.0, 3)
# 장면 배치: 문장 시작에 맞추고 'after'는 앞 장면 바로 뒤. 같은 묶음(장) 끝을 넘지 않게 자름
gend = {}
for c in cues: gend[c['g']] = c['t1'] + .5
clips = []; prev_end = 0
sel = [c for c in spec if (not only or c['id'] in only) and c['g'] in gend]
nom = [next(x for x in cues if x['g'] == c['g'] and x['s'] == c['s'])['t0'] + .05 for c in sel]
for i, c in enumerate(sel):
    st = max(nom[i], prev_end) if (c.get('after') or nom[i] < prev_end) else nom[i]
    lim = gend[c['g']]
    for j in range(i + 1, len(sel)):
        if sel[j]['g'] == c['g'] and not sel[j].get('after'): lim = min(lim, nom[j]); break
    dd = min(c['dur'], lim - st)
    if dd < 1.5: continue
    clips.append({'id': c['id'], 'g': c['g'], 't0': round(st, 3), 'dur': round(dd, 3), 'label': c['label'], 'src': c['src']})
    prev_end = st + dd
json.dump({'dur': dur, 'clips': clips}, open(fdir / 'out/clips.json', 'w'), ensure_ascii=False, indent=1)
fs = sum(c['dur'] for c in clips)
print(f'voice {len(v)/SR:.1f}s  cues {len(cues)}  film {dur}s  clips {len(clips)} = {fs:.1f}s ({fs/dur*100:.0f}%)')
