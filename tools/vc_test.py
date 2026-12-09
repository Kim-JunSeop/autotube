"""목소리 빠르게 만들기 실험.
A) Supertonic 으로 빠르게 읽고 → Chatterbox 음색 변환(VC)으로 3번 목소리 입히기
B) Chatterbox 로 한 문장씩 직접 읽기(잘림 방지)
python tools/vc_test.py st OUT          (Supertonic 문장별 wav)
python tools/vc_test.py cb SRC_DIR OUT  (VC + 문장별 TTS)"""
import os
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from autotube.numko import speakable  # noqa: E402

LINES = [
    "지난 12월 7일 밤 10시, tvN에서 새 월화드라마가 시작됐어요.",
    "제목은 두 번째 시그널.",
    "그런데 화면 속 주인공 중 한 명은,",
    "1년 전 은퇴를 선언한 배우 조진웅이었어요.",
    "편집 없이, 거의 그대로 나왔거든요.",
    "첫 방송 시청률은 4.8%.",
    "2016년 첫 시즌 첫 회보다 낮았죠.",
    "어쩌다 여기까지 왔는지, 처음부터 따라가 볼게요.",
]
REF = Path(__file__).resolve().parent.parent / "assets" / "voices" / "narrator_ref.wav"


def log(out, msg):
    print(msg, flush=True)
    with open(out / "timing.txt", "a") as f:
        f.write(msg + "\n")


def main():
    import numpy as np
    import soundfile as sf
    mode = sys.argv[1]
    if mode == "st":
        out = Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
        from autotube.tts import _supertonic
        import sherpa_onnx as s
        t0 = time.time()
        for i, t in enumerate(LINES):
            g = s.GenerationConfig()
            g.sid, g.speed, g.num_steps, g.extra = 6, 1.0, 8, {"lang": "ko"}
            a = _supertonic().generate(speakable(t), g)
            sf.write(out / f"st_{i:02d}.wav", np.asarray(a.samples, dtype=np.float32), a.sample_rate)
        log(out, f"supertonic {len(LINES)}문장 {time.time() - t0:.1f}초")
        return
    src, out = Path(sys.argv[2]), Path(sys.argv[3]); out.mkdir(parents=True, exist_ok=True)
    import torch
    torch.set_num_threads(os.cpu_count() or 4)
    gap = lambda sr: np.zeros(int(sr * 0.35), dtype=np.float32)  # noqa: E731

    # A) 음색 변환
    from chatterbox.vc import ChatterboxVC
    vc = ChatterboxVC.from_pretrained("cpu")
    t0, parts, total = time.time(), [], 0.0
    for i in range(len(LINES)):
        w = vc.generate(audio=str(src / f"st_{i:02d}.wav"), target_voice_path=str(REF))
        w = w.squeeze().cpu().numpy().astype(np.float32)
        parts += [w, gap(vc.sr)]
        total += len(w) / vc.sr
    took = time.time() - t0
    sf.write(out / "5_supertonic_to_voice3.wav", np.concatenate(parts), vc.sr)
    log(out, f"A 음색변환: 음성 {total:.1f}초 / 생성 {took:.1f}초 (1초당 {took / total:.2f}초)")

    # B) 문장별 직접 TTS (기본 목소리 = 3번)
    from chatterbox.mtl_tts import ChatterboxMultilingualTTS
    try:
        m = ChatterboxMultilingualTTS.from_pretrained(device="cpu", t3_model="v3")
    except TypeError:
        m = ChatterboxMultilingualTTS.from_pretrained(device="cpu")
    t0, parts, total = time.time(), [], 0.0
    for t in LINES:
        w = m.generate(speakable(t), language_id="ko").squeeze().cpu().numpy().astype(np.float32)
        parts += [w, gap(m.sr)]
        total += len(w) / m.sr
    took = time.time() - t0
    sf.write(out / "6_voice3_sentencewise.wav", np.concatenate(parts), m.sr)
    log(out, f"B 문장별 직접: 음성 {total:.1f}초 / 생성 {took:.1f}초 (1초당 {took / total:.2f}초)")


if __name__ == "__main__":
    main()
