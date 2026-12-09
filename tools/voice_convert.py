"""3번 목소리 준비 2단계: 나눠 받은 문장들에 3번 음색을 입힙니다 (Chatterbox 음색 변환).
python tools/voice_convert.py PREP_DIR SHARD_INDEX OUT_DIR"""
import json
import os
import sys
import time
from pathlib import Path

import numpy as np
import soundfile as sf
import torch
from chatterbox.vc import ChatterboxVC

REF = Path(__file__).resolve().parent.parent / "assets" / "voices" / "narrator_ref.wav"


def main():
    prep, idx, out = Path(sys.argv[1]), int(sys.argv[2]), Path(sys.argv[3])
    out.mkdir(parents=True, exist_ok=True)
    torch.set_num_threads(os.cpu_count() or 4)
    keys = json.load(open(prep / "shards.json"))[idx]
    vc = ChatterboxVC.from_pretrained("cpu")
    t0 = time.time()
    for k in keys:
        w = vc.generate(audio=str(prep / f"{k}.wav"), target_voice_path=str(REF))
        sf.write(out / f"{k}.wav", w.squeeze().cpu().numpy().astype(np.float32), vc.sr)
    print(f"shard {idx}: {len(keys)}문장 {time.time() - t0:.0f}초")


if __name__ == "__main__":
    main()
