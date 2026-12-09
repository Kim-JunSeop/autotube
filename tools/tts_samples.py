"""TTS 목소리 비교 샘플. python tools/tts_samples.py ENGINE OUT_DIR
ENGINE: supertonic / qwen-custom / qwen-design / chatterbox
각 샘플은 같은 문장, 걸린 시간·음성 길이를 timing.txt 에 남깁니다."""
import os
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from autotube.numko import speakable  # noqa: E402

LINES = [
    "지난 12월 7일 밤 10시, tvN에서 새 월화드라마가 시작됐어요.",
    "그런데 화면 속 주인공 중 한 명은, 1년 전 은퇴를 선언한 배우 조진웅이었어요.",
    "첫 방송 시청률은 4.8%. 어쩌다 여기까지 왔는지, 처음부터 따라가 볼게요.",
]
TEXT = " ".join(speakable(t) for t in LINES)
DESIGN = ("A Korean man in his 30s with a calm, trustworthy, slightly deep voice, narrating a current-affairs "
          "YouTube explainer in a natural conversational tone at a moderately brisk pace.")


def save(name, wav, sr, t0, out):
    import soundfile as sf
    import numpy as np
    wav = np.asarray(wav, dtype=np.float32).squeeze()
    p = out / f"{name}.wav"
    sf.write(p, wav, sr)
    dur = len(wav) / sr
    took = time.time() - t0
    with open(out / "timing.txt", "a") as f:
        f.write(f"{name}\t음성 {dur:.1f}초\t생성 {took:.1f}초\t(1초당 {took / max(dur, 0.1):.1f}초)\n")
    print(name, dur, took, flush=True)


def main():
    eng, out = sys.argv[1], Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    print("TEXT:", TEXT, flush=True)
    if eng == "supertonic":
        from autotube.tts import _supertonic
        import sherpa_onnx as s
        for sid, name in ((6, "4_supertonic_current_male"), (6, "ref_supertonic")):
            t0 = time.time()
            g = s.GenerationConfig()
            g.sid, g.speed, g.num_steps, g.extra = sid, 1.0, 8, {"lang": "ko"}
            a = _supertonic().generate(TEXT, g)
            save(name, a.samples, a.sample_rate, t0, out)
    elif eng.startswith("qwen"):
        import torch
        from qwen_tts import Qwen3TTSModel
        torch.set_num_threads(os.cpu_count() or 4)
        if eng == "qwen-custom":
            m = Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-1.7B-CustomVoice", device_map="cpu",
                                              dtype=torch.float32)
            print("speakers:", m.get_supported_speakers(), flush=True)
            t0 = time.time()
            wavs, sr = m.generate_custom_voice(text=TEXT, language="Korean", speaker="Sohee")
            save("1_qwen_sohee_female", wavs[0], sr, t0, out)
            t0 = time.time()
            wavs, sr = m.generate_custom_voice(text=TEXT, language="Korean", speaker="Sohee",
                                               instruct="차분하고 또박또박한 시사 해설 톤으로")
            save("1b_qwen_sohee_calm", wavs[0], sr, t0, out)
        else:
            m = Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign", device_map="cpu",
                                              dtype=torch.float32)
            t0 = time.time()
            wavs, sr = m.generate_voice_design(text=TEXT, language="Korean", instruct=DESIGN)
            save("2_qwen_design_male", wavs[0], sr, t0, out)
    elif eng == "chatterbox":
        import torch
        from chatterbox.mtl_tts import ChatterboxMultilingualTTS
        torch.set_num_threads(os.cpu_count() or 4)
        try:
            m = ChatterboxMultilingualTTS.from_pretrained(device="cpu", t3_model="v3")
        except TypeError:  # 이전 버전 패키지
            m = ChatterboxMultilingualTTS.from_pretrained(device="cpu")
        t0 = time.time()
        w = m.generate(TEXT, language_id="ko")
        save("3_chatterbox_default", w.cpu().numpy(), m.sr, t0, out)
        ref = Path(os.environ.get("REF", "")) 
        if ref.exists():
            t0 = time.time()
            w = m.generate(TEXT, language_id="ko", audio_prompt_path=str(ref))
            save("3b_chatterbox_like_current", w.cpu().numpy(), m.sr, t0, out)


if __name__ == "__main__":
    main()
