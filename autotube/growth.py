"""조회수 높이는 장치 (업리카 유튜브 스킬의 장점을 직접 구현).
- 후킹: 공식 기반 후보 5개 + 5가지 기준 점수 → 1위로 영상 시작          (yt-script)
- 포장: 제목 후보 중 잘림·중복·모호함 검사를 통과한 것 선택, 썸네일 문구 점검 (yt-package)
- 설명란: 첫 두 줄 핵심어, 챕터 자동 생성, 해시태그 3개                (yt-seo · yt-chapters)
- 벤치마크: 최근 30일 같은 분야에서 '조회수 ÷ 구독자'가 높은 영상 제목     (yt-viral · yt-benchmark)
"""
import os
import re
from datetime import datetime, timedelta, timezone

from .common import log

# ── 1. 후킹 ──
HOOK_RULES = """[후킹 규칙 — 영상의 첫 문장]
- 아래 공식 중에서 골라 후보 5개를 서로 다른 공식으로 만드세요:
  질문형("~할까요?") / 의외의 숫자("문어 심장은 3개!") / 만약에 / 반전("사실은 ~가 아니에요") /
  직접 부르기("너도 ~해 본 적 있지?") / 손해 경고("이걸 모르면 ~") / 비밀 공개("~의 비밀") /
  비교("~보다 ~가 더") / 카운트다운("딱 3가지만") / 오해 깨기("~라고 알고 있죠? 아니에요")
- 각 후보를 영어로 옮긴 문장 기준으로 0~100점 채점: specificity(구체성), address(시청자를 직접 부름),
  stakes(안 보면 손해/얻는 것), curiosity(궁금증), brevity(짧음). total = 다섯 점수 평균.
  (한글 문장은 점수가 부정확하므로 영어 번역으로 채점하는 것이 규칙입니다)
- 가장 total 이 높은 후보를 best_hook 으로 고르고, 영상 첫 문장을 best_hook 과 똑같이 시작하세요.
- 사실이 아닌 과장·낚시(없는 내용 약속)는 금지. 아동용이면 겁주는 표현 금지."""

HOOK_JSON = '''"hooks": [{{"ko": "후보", "en": "english", "specificity": 0, "address": 0, "stakes": 0, "curiosity": 0, "brevity": 0, "total": 0}}],
  "best_hook": "1위 후보(한국어)",'''

# ── 2. 포장 ──
PACKAGE_RULES = """[제목·썸네일 규칙]
- title_candidates 3개: 앞 30자 안에 핵심어, 모바일에서 잘리지 않게 {max_title}자 이내, 서로 다른 공식.
- 썸네일 문구는 제목을 반복하지 말고 보완(제목이 '무엇', 썸네일은 '왜/결과'). 14자 이내.
- 숫자·대비·질문 중 하나를 쓰되, 영상에 없는 내용을 약속하지 마세요."""

PACKAGE_JSON = '''"title_candidates": ["제목1", "제목2", "제목3"],'''


def best_hook(script):
    hooks = script.get("hooks") or []
    for h in hooks:
        if "total" not in h:
            keys = ("specificity", "address", "stakes", "curiosity", "brevity")
            h["total"] = sum(float(h.get(k, 0)) for k in keys) / 5
    if hooks:
        top = max(hooks, key=lambda h: float(h.get("total", 0)))
        log("후킹 후보: " + " | ".join(f"{h.get('ko')}({float(h.get('total', 0)):.0f})" for h in hooks))
        return script.get("best_hook") or top.get("ko")
    return script.get("best_hook")


def apply_hook(sentences, hook):
    """첫 문장이 best_hook 으로 시작하지 않으면 맨 앞에 넣습니다."""
    if not hook:
        return sentences
    norm = lambda s: re.sub(r"\W", "", s)  # noqa: E731
    if sentences and norm(sentences[0]).startswith(norm(hook)[:10]):
        return sentences
    return [hook] + list(sentences)


def _title_ok(t, max_len, thumb):
    issues = []
    if len(t) > max_len:
        issues.append("길이")
    if thumb and re.sub(r"\W", "", thumb) and re.sub(r"\W", "", thumb) in re.sub(r"\W", "", t):
        issues.append("썸네일과 중복")
    if re.search(r"(.)\1{3,}", t) or t.count("!") > 2:
        issues.append("과한 반복")
    return issues


def choose_title(script, max_len=50, thumb=None):
    cands = [c for c in (script.get("title_candidates") or []) if c] + ([script["title"]] if script.get("title") else [])
    for c in cands:
        if not _title_ok(c, max_len, thumb):
            return c
    best = cands[0] if cands else "오늘의 영상"
    log(f"제목 규칙 미통과 → 줄여서 사용: {best}")
    return best if len(best) <= max_len else best[: max_len - 1].rstrip() + "…"


def check_thumb(text, fallback):
    text = (text or "").strip() or fallback
    return text if len(text) <= 16 else text[:15] + "…"


# ── 3. 설명란 · 챕터 ──
def _ts(sec):
    sec = int(sec)
    return f"{sec // 60:02d}:{sec % 60:02d}"


def chapters(durations, labels, min_len=10):
    """유튜브 챕터 규칙: 00:00 시작, 3개 이상, 각 10초 이상. 너무 짧은 구간은 앞 챕터에 합칩니다."""
    rows, t = [], 0.0
    for d, lab in zip(durations, labels):
        if lab and (not rows or t - rows[-1][0] >= min_len):
            rows.append([t, lab])
        elif lab and rows and rows[-1][1] in ("인트로", "시작", "오프닝"):
            rows[-1][1] = lab  # 너무 짧은 인트로는 다음 챕터 이름으로 대체
        t += d
    if not rows:
        return ""
    rows[0][0] = 0
    if len(rows) > 1 and t - rows[-1][0] < min_len:
        rows.pop()
    if len(rows) < 3:
        return ""
    return "\n".join(f"{_ts(st)} {lab}" for st, lab in rows)


def description(summary, body="", chapter_text="", credits="", hashtags=(), extra=""):
    """첫 두 줄 = 검색에 걸리는 요약, 그다음 챕터·본문·출처, 해시태그는 3개만."""
    parts = [summary.strip()]
    if chapter_text:
        parts.append("⏱ 챕터\n" + chapter_text)
    if body:
        parts.append(body.strip())
    if credits:
        parts.append(credits.strip())
    if extra:
        parts.append(extra.strip())
    tags = list(dict.fromkeys(f"#{t.replace(' ', '').lstrip('#')}" for t in hashtags if t))[:3]
    if tags:
        parts.append(" ".join(tags))
    return "\n\n".join(p for p in parts if p)


# ── 4. 벤치마크 (조회수 ÷ 구독자) ──
def benchmark(query, channel_env="YT_REFRESH_TOKEN_KIDS", days=30, top=8):
    """최근 {days}일 '{query}' 영상 중 채널 크기 대비 많이 본 영상 제목. 실패하면 빈 목록."""
    try:
        import requests
        from google.auth.transport.requests import Request
        from google.oauth2.credentials import Credentials

        tok = os.environ.get(channel_env) or next((v for k, v in os.environ.items()
                                                   if k.startswith("YT_REFRESH_TOKEN") and v), None)
        if not tok:
            return []
        creds = Credentials(None, refresh_token=tok, client_id=os.environ["YT_CLIENT_ID"],
                            client_secret=os.environ["YT_CLIENT_SECRET"], token_uri="https://oauth2.googleapis.com/token")
        creds.refresh(Request())
        h = {"Authorization": f"Bearer {creds.token}"}
        after = (datetime.now(timezone.utc) - timedelta(days=days)).strftime("%Y-%m-%dT%H:%M:%SZ")
        s = requests.get("https://www.googleapis.com/youtube/v3/search", headers=h, timeout=20, params={
            "part": "snippet", "q": query, "type": "video", "order": "viewCount", "publishedAfter": after,
            "regionCode": "KR", "relevanceLanguage": "ko", "maxResults": 25}).json()
        ids = [i["id"]["videoId"] for i in s.get("items", [])]
        if not ids:
            return []
        vs = requests.get("https://www.googleapis.com/youtube/v3/videos", headers=h, timeout=20,
                          params={"part": "snippet,statistics", "id": ",".join(ids)}).json().get("items", [])
        chs = {v["snippet"]["channelId"] for v in vs}
        cs = requests.get("https://www.googleapis.com/youtube/v3/channels", headers=h, timeout=20,
                          params={"part": "statistics", "id": ",".join(chs)}).json().get("items", [])
        subs = {c["id"]: max(1, int(c["statistics"].get("subscriberCount", 0) or 0)) for c in cs}
        rows = []
        for v in vs:
            views = int(v["statistics"].get("viewCount", 0))
            ratio = views / subs.get(v["snippet"]["channelId"], 1)
            rows.append((ratio, views, v["snippet"]["title"]))
        rows.sort(reverse=True)
        out = [f"{t} (조회 {vw:,}, 구독자 대비 {r:.1f}배)" for r, vw, t in rows if r >= 1][:top]
        log(f"벤치마크 '{query}': {len(out)}개")
        return out
    except Exception as e:  # noqa: BLE001 — 참고용이라 실패해도 제작은 계속
        log(f"벤치마크 생략({query}): {e}")
        return []


def benchmark_block(rows):
    if not rows:
        return ""
    return ("[참고: 최근 30일 같은 분야에서 채널 크기보다 많이 본 영상 제목 — 주제·제목 공식만 참고하고 베끼지 마세요]\n"
            + "\n".join(f"- {r}" for r in rows))


def script_guide():
    """prompts/script_guide.md (사용자가 준 숏폼 나레이션 작법)를 대본 프롬프트에 붙일 형태로.
    출력 형식(8번)은 JSON 지시와 겹치므로 빼고, 채널별 시청자·말투 설정이 우선이라고 밝혀 둡니다."""
    from .common import ROOT

    p = ROOT / "prompts" / "script_guide.md"
    if not p.exists():
        return ""
    t = p.read_text(encoding="utf-8")
    a, b = t.find("8. 출력 형식"), t.find("9. 예시")
    if a >= 0 and b > a:
        t = t[:a] + t[b:]
    return ("\n\n[나레이션 작법 가이드 — 모든 문장에 적용]\n"
            "아래 가이드의 말투·금지 패턴·TTS 읽기·수익 정책·자체 점검을 지키세요. "
            "단, 시청자 연령·길이·말투·출력 형식은 위 채널 설정과 아래 JSON 지시가 우선입니다. "
            "숫자는 아라비아 숫자로 쓰세요(예: 1년 전, 2026년, 4.8%, 3개, 밤 10시). 자막엔 숫자 그대로 나오고, "
            "음성은 자동으로 한글 읽기(일 년, 사 점 팔 퍼센트, 세 개, 열 시)로 바뀝니다. 이 숫자 규칙이 가이드의 숫자 한글 표기보다 우선입니다. "
            "채널 주인의 경험담은 지어내지 마세요.\n\n" + t)
