"""Claude API로 대본(JSON)을 생성합니다."""
import json
import os
import re

from .common import ROOT, is_offline, log

DEFAULT_MODEL = "claude-sonnet-5-5"


def _extract_json(text: str):
    text = re.sub(r"^```(?:json)?|```$", "", text.strip(), flags=re.M)
    start, end = text.find("{"), text.rfind("}")
    if start < 0 or end < 0:
        raise ValueError("JSON을 찾지 못했습니다")
    return json.loads(text[start:end + 1])


def generate_json(system: str, prompt: str, offline_sample: str, required_keys=()):
    if is_offline():
        log(f"[offline] 샘플 대본 사용: samples/{offline_sample}")
        return json.loads((ROOT / "samples" / offline_sample).read_text(encoding="utf-8"))

    import anthropic

    client = anthropic.Anthropic()  # ANTHROPIC_API_KEY 환경변수 사용
    model = os.environ.get("ANTHROPIC_MODEL", DEFAULT_MODEL)
    last_err = None
    for attempt in range(3):
        msg = client.messages.create(
            model=model,
            max_tokens=8000,
            system=system,
            messages=[{"role": "user", "content": prompt}],
        )
        text = "".join(b.text for b in msg.content if getattr(b, "type", "") == "text")
        try:
            data = _extract_json(text)
            missing = [k for k in required_keys if k not in data]
            if missing:
                raise ValueError(f"누락된 키: {missing}")
            return data
        except ValueError as e:  # json.JSONDecodeError 포함
            last_err = e
            log(f"대본 JSON 파싱 실패({attempt + 1}/3): {e}")
    raise RuntimeError(f"Claude 응답을 JSON으로 읽지 못했습니다: {last_err}")
