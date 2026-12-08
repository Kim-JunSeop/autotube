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
    raw = text[start:end + 1]
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        try:  # 문장 속 따옴표 등으로 살짝 깨진 JSON 고치기
            from json_repair import repair_json

            fixed = repair_json(raw, return_objects=True)
            if isinstance(fixed, dict) and fixed:
                return fixed
        except ImportError:
            pass
        raise

JSON_RULE = ("\n\n[출력 형식] JSON 하나만 출력하세요. 문자열 안에서는 큰따옴표(\")를 쓰지 말고 "
             "작은따옴표(')나 「」를 쓰세요. 코드블록·설명 문장 없이 JSON만.")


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
            max_tokens=16000,
            system=system + JSON_RULE,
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


def generate_json_images(system: str, prompt: str, images, offline_sample: str, required_keys=()):
    """이미지(장면 격자 등)를 함께 보여 주고 JSON 대본을 받습니다."""
    import base64

    if is_offline():
        log(f"[offline] 샘플 대본 사용: samples/{offline_sample}")
        return json.loads((ROOT / "samples" / offline_sample).read_text(encoding="utf-8"))
    import anthropic

    content = []
    for p in images:
        data = base64.standard_b64encode(open(p, "rb").read()).decode()
        content.append({"type": "image", "source": {"type": "base64", "media_type": "image/jpeg", "data": data}})
    content.append({"type": "text", "text": prompt})
    client = anthropic.Anthropic()
    model = os.environ.get("ANTHROPIC_MODEL", DEFAULT_MODEL)
    last_err = None
    for attempt in range(3):
        msg = client.messages.create(model=model, max_tokens=16000, system=system + JSON_RULE,
                                     messages=[{"role": "user", "content": content}])
        text = "".join(b.text for b in msg.content if getattr(b, "type", "") == "text")
        try:
            data = _extract_json(text)
            missing = [k for k in required_keys if k not in data]
            if missing:
                raise ValueError(f"누락된 키: {missing}")
            return data
        except ValueError as e:
            last_err = e
            log(f"대본 JSON 파싱 실패({attempt + 1}/3): {e}")
    raise RuntimeError(f"Claude 응답을 JSON으로 읽지 못했습니다: {last_err}")
