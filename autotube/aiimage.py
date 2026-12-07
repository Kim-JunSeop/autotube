"""Higgsfield API로 AI 그림 생성 (장당 약 $0.003).

필요한 Secrets: HF_API_KEY_ID, HF_API_KEY_SECRET  (console.higgsfield.ai 에서 발급, 달러 잔액 충전)
흐름: POST {모델 엔드포인트} → request_id → GET /requests/{id}/status 반복 → images[0].url 다운로드
"""
import os
import time
import uuid
from pathlib import Path

import requests

from .common import is_offline, log

BASE = "https://api.higgsfield.ai"
# 문서 버전에 따라 경로가 다를 수 있어 차례로 시도합니다 (404면 다음 경로)
DEFAULT_ENDPOINTS = ["/higgsfield-ai/soul/v2/standard", "/higgsfield-ai/soul/standard"]
TERMINAL = {"completed", "failed", "nsfw", "canceled"}


def available() -> bool:
    return is_offline() or bool(os.environ.get("HF_API_KEY_ID") and os.environ.get("HF_API_KEY_SECRET"))


def _headers():
    return {"Authorization": f"Key {os.environ['HF_API_KEY_ID']}:{os.environ['HF_API_KEY_SECRET']}",
            "Content-Type": "application/json"}


def _offline_image(prompt, out_path, aspect):
    from PIL import Image, ImageDraw

    from .graphics import font, wrap
    w, h = (1920, 1080) if aspect == "16:9" else (1080, 1920)
    hue = (abs(hash(prompt)) % 200) + 30
    img = Image.new("RGB", (w, h), (hue, 180, 255 - hue))
    d = ImageDraw.Draw(img)
    f = font(48)
    y = h // 3
    for line in wrap(d, "[AI 그림 자리] " + prompt[:160], f, int(w * 0.8))[:6]:
        d.text((w * 0.1, y), line, font=f, fill=(20, 20, 40))
        y += 64
    img.save(out_path)
    return str(out_path)


class HiggsfieldImages:
    """여러 장을 한 번에 요청하고 모아서 기다립니다 (순차보다 훨씬 빠름)."""

    def __init__(self, endpoints=None, resolution="2K"):
        self.endpoints = endpoints or DEFAULT_ENDPOINTS
        self.resolution = resolution
        self._endpoint = None

    def _submit(self, prompt, aspect):
        bodies = [{"prompt": prompt, "aspect_ratio": aspect, "resolution": self.resolution, "num_images": 1},
                  {"prompt": prompt, "aspect_ratio": aspect},
                  {"prompt": prompt}]
        endpoints = [self._endpoint] if self._endpoint else self.endpoints
        last = None
        for ep in endpoints:
            for body in bodies:
                for attempt in range(3):
                    hdr = dict(_headers(), **{"Idempotency-Key": str(uuid.uuid4())})
                    r = requests.post(BASE + ep, json=body, headers=hdr, timeout=60)
                    if r.status_code == 429 or r.status_code >= 500:
                        time.sleep(5 * (attempt + 1))
                        continue
                    break
                if r.status_code == 404:
                    last = f"404 {ep}"
                    break  # 다음 엔드포인트
                if r.status_code in (400, 422):
                    last = f"{r.status_code} {r.text[:300]}"
                    continue  # 더 단순한 body 로 재시도
                if r.status_code in (401, 403):
                    raise RuntimeError(f"Higgsfield 인증 실패({r.status_code}): HF_API_KEY_ID/SECRET 확인 — {r.text[:200]}")
                if r.status_code == 402:
                    raise RuntimeError("Higgsfield 잔액 부족: console.higgsfield.ai 에서 충전해 주세요")
                r.raise_for_status()
                self._endpoint = ep
                return r.json()["request_id"]
        raise RuntimeError(f"Higgsfield 요청 실패: {last}")

    def _status(self, rid):
        r = requests.get(f"{BASE}/requests/{rid}/status", headers=_headers(), timeout=30)
        r.raise_for_status()
        return r.json()

    def generate_many(self, jobs, aspect="16:9", timeout=900):
        """jobs: [(prompt, out_path)] → [out_path] (같은 순서). 실패/부적절 판정 시 한 번 더 시도."""
        if is_offline():
            return [_offline_image(p, o, aspect) for p, o in jobs]
        pending = {}
        for i, (prompt, out) in enumerate(jobs):
            pending[i] = {"rid": self._submit(prompt, aspect), "prompt": prompt, "out": out, "tries": 1}
            time.sleep(0.3)
        log(f"AI 그림 {len(jobs)}장 요청 ({self._endpoint})")
        done, start = {}, time.time()
        while pending and time.time() - start < timeout:
            time.sleep(4)
            for i in list(pending):
                job = pending[i]
                try:
                    st = self._status(job["rid"])
                except requests.RequestException as e:
                    log(f"상태 확인 오류(재시도): {e}")
                    continue
                s = st.get("status")
                if s not in TERMINAL:
                    continue
                if s == "completed" and st.get("images"):
                    url = st["images"][0]["url"]
                    with requests.get(url, stream=True, timeout=120) as resp:
                        resp.raise_for_status()
                        with open(job["out"], "wb") as f:
                            for chunk in resp.iter_content(1 << 20):
                                f.write(chunk)
                    done[i] = str(job["out"])
                    del pending[i]
                elif job["tries"] < 2:  # failed / nsfw → 표현을 순화해서 한 번 더
                    log(f"그림 {i + 1} {s} → 다시 요청")
                    safe = "wholesome, child-friendly, " + job["prompt"]
                    job.update(rid=self._submit(safe, aspect), prompt=safe, tries=job["tries"] + 1)
                else:
                    raise RuntimeError(f"AI 그림 생성 실패({s}): {st.get('error')}")
        if pending:
            raise RuntimeError(f"AI 그림 시간 초과: {len(pending)}장 미완료")
        log(f"AI 그림 {len(done)}장 완료 ({time.time() - start:.0f}초)")
        return [done[i] for i in range(len(jobs))]


def ensure_dir(p):
    Path(p).mkdir(parents=True, exist_ok=True)
    return Path(p)
