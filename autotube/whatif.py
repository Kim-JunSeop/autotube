"""'만약에?' 과학 상상 쇼츠 (세로 약 35초). 대본은 Claude, 화면은 무료 스톡 영상(Pixabay)."""
from . import graphics, growth
from .common import log
from .llm import generate_json
from .pipeline import build_video, load_history, publish, save_history, today, workdir
from .sources import get_media

SYSTEM = """당신은 6~10세 어린이를 위한 '만약에?' 과학 상상 쇼츠 작가입니다.
- 형식: "만약 ~라면?" 상상 상황을 실제 과학 원리에 맞게 쉽게 설명합니다. 상상과 사실을 헷갈리지 않게 말하세요.
- 아이가 겁먹을 만한 재난·죽음·파멸 묘사는 피합니다 (예: 블랙홀이 지구를 삼킨다 X). 신기하고 재미있는 쪽으로.
- 확실하지 않은 숫자나 주장은 쓰지 마세요.
- 세로 영상 약 35초: scenes 5~6개, 각 1~2문장(한 문장 30자 이내). 첫 문장은 질문으로 시작.
- 마지막 장면: "실제로는 ~라서 걱정 없어요" 같은 사실 확인 + "다음 만약에도 기대해 주세요!".
- search_en: 무료 스톡 영상 사이트에서 실제로 찾을 수 있는, 눈에 보이는 장면의 영어 검색어 2~3단어
  (예: "astronaut floating", "ocean waves", "earth from space", "kids jumping"). 추상적인 말(gravity, imagine)은 피하세요.
  실존 인물·브랜드·로고가 주인공인 장면은 피하세요.
- 반드시 JSON 하나만 출력하세요."""
SYSTEM += growth.script_guide()

PROMPT = """최근 주제(겹치지 않게): {recent}

{bench}

{hook_rules}
(쇼츠 첫 문장 = best_hook = 질문. 1.5초 안에 궁금하게.)

{package_rules}

새 '만약에?' 쇼츠 1편을 쓰세요.
{{
  "hooks": [{{"ko": "후보", "en": "english", "specificity": 0, "address": 0, "stakes": 0, "curiosity": 0, "brevity": 0, "total": 0}}],
  "best_hook": "1위 후보 (첫 장면 첫 문장과 같게)",
  "title_candidates": ["제목1", "제목2", "제목3"],
  "thumb_text": "hook_title과 같게",
  "hook_title": "화면 위에 계속 뜰 질문 (14자 이내, 예: 중력이 사라진다면?)",
  "title": "쇼츠 제목 (40자 이내)",
  "description": "설명 1~2문장",
  "tags": ["태그", "... 8개"],
  "fallback_en": "어느 장면에도 어울리는 일반 검색어 1~2단어 (예: space, ocean, earth)",
  "scenes": [{{"search_en": "visible scene query", "sentences": ["..."]}}]
}}"""


def run(cfg, upload=True):
    sec = cfg["whatif"]
    hist = load_history()
    hist.setdefault("whatif", [])
    now = today()
    recent = [h.get("hook", "") for h in hist["whatif"][-80:]]
    bench = growth.benchmark_block(growth.benchmark("만약에 과학 쇼츠", "YT_REFRESH_TOKEN_NEWS"))
    script = generate_json(SYSTEM, PROMPT.format(
        recent=", ".join(r for r in recent if r) or "없음", bench=bench, hook_rules=growth.HOOK_RULES,
        package_rules=growth.PACKAGE_RULES.format(max_title=40)),
        "kids_whatif.json", required_keys=("hook_title", "scenes"))
    script["scenes"][0]["sentences"] = growth.apply_hook(script["scenes"][0]["sentences"], growth.best_hook(script))
    script["hook_title"] = growth.check_thumb(script.get("hook_title"), "만약에?")
    log(f"만약에: {script['hook_title']}")
    work = workdir("whatif")
    used = set(hist["pexels_used"])
    title_png = graphics.shorts_title_png(script["hook_title"], work / "title.png", 1080, 1920, "kids")
    fallback = (script.get("fallback_en") or "").strip() or None

    segments, media_list = [], []
    for i, sc in enumerate(script["scenes"]):
        q = sc.get("search_en") or sc.get("image_en") or fallback or "science"
        try:
            media = get_media(q, used, work, i, portrait=True)
        except RuntimeError:
            if not fallback:
                raise
            media = get_media(fallback, used, work, i, portrait=True)
        media_list.append(media)
        segments.append({"sentences": sc["sentences"], "media": media, "overlay": title_png})

    final = build_video(segments, work, cfg, "kids", sec["voice"], sec["rate"], sec.get("bgm_dir"),
                        fmt="short", name="short")
    title = growth.choose_title(script, 40) or script["hook_title"]
    if "#shorts" not in title.lower():
        title += " #Shorts"
    credits = "\n".join(f"- {m['credit']} {m['url']}".rstrip() for m in media_list if m.get("url"))
    desc = growth.description(script.get("description", ""), credits=f"🎬 영상 소재 (무료 라이선스)\n{credits}",
                              hashtags=["Shorts", "만약에", "어린이과학"])
    tags = sec["base_tags"] + script.get("tags", [])
    vid = publish(final, None, title, desc, tags, sec, cfg, upload)

    hist["pexels_used"] += [u for u in used if u not in set(hist["pexels_used"])]
    hist["whatif"].append({"date": now.strftime("%Y-%m-%d"), "hook": script["hook_title"], "video_id": vid})
    save_history(hist)
    return {"video": final, "video_id": vid, "title": title, "ids": {"short": vid}}
