"""3번 목소리 준비 1단계: 대본의 모든 문장을 지금 목소리(Supertonic)로 빠르게 읽어 둡니다.
python tools/voice_prep.py SCRIPT.json OUT_DIR SECTION(free) MAX_SHARDS
결과: OUT_DIR/<key>.wav, OUT_DIR/shards.json (서버별 나눔), GitHub 출력 shards=[0,1,...]"""
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import numpy as np  # noqa: E402
import soundfile as sf  # noqa: E402
import yaml  # noqa: E402

from autotube import growth  # noqa: E402
from autotube.numko import speakable  # noqa: E402
from autotube.tts import _speed, _supertonic, voice_key  # noqa: E402


def sentences(script):
    sc = json.loads(json.dumps(script))
    sc["scenes"][0]["sentences"] = growth.apply_hook(sc["scenes"][0]["sentences"], growth.best_hook(sc))
    out = [t for s in sc["scenes"] for t in s["sentences"]]
    for s in (sc.get("short") or {}).get("scenes", []):
        out += s["sentences"]
    return out


def main():
    import sherpa_onnx as so
    script = json.load(open(sys.argv[1], encoding="utf-8"))
    out, section, max_shards = Path(sys.argv[2]), sys.argv[3], int(sys.argv[4])
    out.mkdir(parents=True, exist_ok=True)
    cfg = yaml.safe_load(open("config.yaml", encoding="utf-8"))[section]
    voice, rate = cfg["voice"], cfg["rate"]
    sid = int(voice.split(":")[1]) if ":" in voice else 1
    items, seen = [], set()
    for t in sentences(script):
        spoken = speakable(t)
        k = voice_key(spoken, voice, rate)
        if k in seen:
            continue
        seen.add(k)
        g = so.GenerationConfig()
        g.sid, g.speed, g.num_steps, g.extra = sid, _speed(rate), 8, {"lang": "ko"}
        a = _supertonic().generate(spoken, g)
        x = np.asarray(a.samples, dtype=np.float32)
        sf.write(out / f"{k}.wav", x, a.sample_rate)
        items.append((k, len(x) / a.sample_rate))
    total = sum(d for _, d in items)
    n = max(1, min(max_shards, round(total / 35)))  # 서버 1대당 약 35초 분량
    shards = [[] for _ in range(n)]
    loads = [0.0] * n
    for k, d in sorted(items, key=lambda x: -x[1]):
        i = loads.index(min(loads))
        shards[i].append(k)
        loads[i] += d
    json.dump(shards, open(out / "shards.json", "w"))
    print(f"문장 {len(items)}개, 음성 {total:.0f}초 → 서버 {n}대")
    with open(os.environ.get("GITHUB_OUTPUT", "/dev/null"), "a") as f:
        f.write(f"shards={json.dumps(list(range(n)))}\n")


if __name__ == "__main__":
    main()
