"""한국어 내레이션 생성.

voice 설정 형식
- "supertonic:1"        → 오프라인 Supertonic 3 음성 (무료, 인터넷 불필요). 숫자는 목소리 번호
                          0~4 여성, 5~9 남성
- "ko-KR-SunHiNeural"  → Microsoft edge-tts (무료, 인터넷 필요)
rate: "+5%" / "-5%" 처럼 말 속도
"""
import asyncio
import os
import time
from pathlib import Path

from .common import ROOT, is_offline, log, run
from .numko import speakable

_ST = None


def _speed(rate: str) -> float:
    try:
        return 1.0 + float(rate.strip().rstrip("%")) / 100.0
    except (ValueError, AttributeError):
        return 1.0


def _supertonic():
    global _ST
    if _ST is None:
        import sherpa_onnx as s

        m = Path(os.environ.get("AUTOTUBE_SUPERTONIC_DIR", ROOT / "models" / "supertonic3"))
        if not (m / "vocoder.onnx").exists():
            raise RuntimeError(f"Supertonic 모델이 없습니다: {m}  →  python tools/get_supertonic.py 실행")
        _ST = s.OfflineTts(s.OfflineTtsConfig(model=s.OfflineTtsModelConfig(
            supertonic=s.OfflineTtsSupertonicModelConfig(
                duration_predictor=str(m / "duration_predictor.onnx"),
                text_encoder=str(m / "text_encoder.onnx"),
                vector_estimator=str(m / "vector_estimator.onnx"),
                vocoder=str(m / "vocoder.onnx"),
                tts_json=str(m / "tts.json"),
                unicode_indexer=str(m / "unicode_indexer.bin"),
                voice_style=str(m / "voice.bin")),
            num_threads=max(1, os.cpu_count() or 1))))
    return _ST


def _supertonic_save(text, sid, speed, out_path):
    import numpy as np
    import sherpa_onnx as s
    import soundfile as sf

    g = s.GenerationConfig()
    g.sid, g.speed, g.num_steps, g.extra = sid, speed, 8, {"lang": "ko"}
    audio = _supertonic().generate(text, g)
    x = np.asarray(audio.samples, dtype=np.float32)
    wav = str(out_path) + ".wav"
    sf.write(wav, x, audio.sample_rate)
    run(["ffmpeg", "-i", wav, "-ar", "44100", "-ac", "2", "-b:a", "192k", out_path])
    os.remove(wav)


async def _edge_save(text, voice, rate, out_path):
    import edge_tts

    await edge_tts.Communicate(text, voice, rate=rate).save(out_path)


def voice_key(spoken: str, voice: str, rate: str) -> str:
    """음색 변환 캐시 이름 (읽을 문장 + 목소리 + 속도)."""
    import hashlib
    return hashlib.sha1(f"{voice}|{rate}|{spoken}".encode("utf-8")).hexdigest()[:20]


def synthesize(text: str, voice: str, rate: str, out_path) -> str:
    out_path = str(out_path)
    text = speakable(text)  # 자막은 숫자 그대로, 음성은 한글 읽기
    cache = os.environ.get("AUTOTUBE_VOICE_CACHE")
    if cache:  # 미리 3번 목소리로 바꿔 둔 음성이 있으면 그걸 씀
        hit = Path(cache) / f"{voice_key(text, voice, rate)}.wav"
        if hit.exists():
            run(["ffmpeg", "-i", str(hit), "-af", "volume=1.0", "-ar", "44100", "-ac", "2", "-b:a", "192k", out_path])
            return out_path
        log(f"음색 캐시 없음 → 기본 목소리: {text[:30]}")
    if is_offline():
        dur = max(1.2, len(text) * 0.11)
        run(["ffmpeg", "-f", "lavfi", "-i", f"sine=frequency=440:duration={dur:.2f}",
             "-af", "volume=0.05", "-ar", "44100", "-ac", "2", out_path])
        return out_path

    if voice.startswith("supertonic"):
        sid = int(voice.split(":")[1]) if ":" in voice else 1
        _supertonic_save(text, sid, _speed(rate), out_path)
        return out_path

    for attempt in range(4):
        try:
            asyncio.run(_edge_save(text, voice, rate, out_path))
            if os.path.exists(out_path) and os.path.getsize(out_path) > 1000:
                return out_path
            raise RuntimeError("빈 음성 파일")
        except Exception as e:  # 네트워크 일시 오류 재시도
            log(f"TTS 재시도 {attempt + 1}/4: {e}")
            time.sleep(3 * (attempt + 1))
    raise RuntimeError(f"TTS 실패: {text[:30]}")
