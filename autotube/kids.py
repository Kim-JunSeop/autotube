"""키즈 채널: 하루 1회 실행으로 롱폼 1개 + 쇼츠 1개를 만들어 업로드."""
from . import graphics, growth
from .common import log
from .llm import generate_json
from .pipeline import (TIMINGS, build_video, load_history, make_thumbnail, publish, save_history,
                       today, workdir)
from .sources import get_media

SYSTEM = """당신은 4~8세 어린이를 위한 한국어 교육 유튜브 채널의 작가입니다.
- 말투: 다정한 해요체. 쉬운 단어. 한 문장은 35자 이내.
- 사실만 말하세요. 확실하지 않은 숫자나 주장은 쓰지 마세요.
- 무섭거나 폭력적인 묘사(사냥 장면의 잔인함 등), 위험한 행동 따라하기는 금지.
- 매번 구성에 변화를 주세요. 롱폼 본문 장면 중 하나는 꼭 '퀴즈' 장면(질문 → "잠깐 생각해 볼까요?" → 정답)으로 만드세요.
- subject_en 은 오늘 주인공의 영어 이름 한 단어입니다 (예: "octopus", "giraffe", "penguin"). 스톡 영상 사이트에 영상이 많은, 눈에 보이는 대상으로 정하세요.
- 모든 search_en 은 subject_en 으로 시작하고, 그 주인공이 실제로 화면에 보이는 장면이어야 합니다 (예: "octopus swimming", "octopus tentacles close up").
  비유나 추상적인 장면(예: "squeeze", "lime", "small gap")은 쓰지 마세요. 사람 얼굴이 주인공인 검색어도 피하세요.
- 반드시 JSON 하나만 출력하세요."""

PROMPT = """오늘의 주제 영역: {theme}
최근에 이미 다룬 주제(겹치지 않게): {recent}

{bench}

{hook_rules}

{package_rules}

위 영역에서 새로운 세부 주제 하나를 정해, 같은 주제로 '롱폼'과 '쇼츠' 대본을 함께 쓰세요.
- 롱폼: 본문 scenes {n}개, 각 장면 sentences 2~4문장 (약 2~3분)
- 쇼츠: 세로 영상 40초 안팎. 첫 문장은 궁금증을 일으키는 질문(후킹). scenes 4~5개, 각 1~2문장, 전체 7~9문장.
  마지막 문장은 "긴 영상에서 더 만나요" 같은 안내.

{{
  "topic": "세부 주제 (예: 문어)",
  "subject_en": "주인공 영어 한 단어 (예: octopus)",
  "title": "롱폼 유튜브 제목 (50자 이내, 호기심을 끄는 문장, 이모지 최대 1개)",
  "title_candidates": ["제목1", "제목2", "제목3"],
  "hooks": [{{"ko": "후보", "en": "english", "specificity": 0, "address": 0, "stakes": 0, "curiosity": 0, "brevity": 0, "total": 0}}],
  "best_hook": "1위 후보 (intro 첫 문장과 같게)",
  "thumb_text": "썸네일 큰 글씨 (12자 이내, 퀴즈 정답을 드러내지 말 것)",
  "description": "영상 설명 3~4문장 (부모님이 읽는다고 생각하고)",
  "tags": ["태그", "... 10개"],
  "intro": ["인사와 오늘 주제 소개 2~3문장"],
  "scenes": [{{"chapter": "챕터 이름 (12자 이내)", "search_en": "english stock footage query", "sentences": ["...", "..."]}}],
  "outro": ["오늘 배운 것 한 줄 정리", "다음에 또 만나요 인사"],
  "short": {{
    "hook_title": "화면 위에 계속 떠 있을 질문형 문구 (12자 이내)",
    "title": "쇼츠 제목 (40자 이내)",
    "description": "쇼츠 설명 1~2문장",
    "scenes": [{{"search_en": "english stock footage query", "sentences": ["..."]}}]
  }}
}}"""


def _credits(media_list):
    return "\n".join(f"- {c['credit']} {c['url']}".rstrip() for c in media_list if c.get("url"))


def run(cfg, upload=True):
    """config 의 kids.mode 에 따라 AI 그림 동화(ai) 또는 스톡 영상 상식(stock)."""
    from . import aiimage, kids_ai
    if cfg["kids"].get("mode", "stock") == "ai":
        if aiimage.available():
            return kids_ai.run(cfg, upload)
        log("HF_API_KEY_ID/SECRET 이 없어 스톡 영상 모드로 대신 만듭니다")
    return run_stock(cfg, upload)


def run_stock(cfg, upload=True):
    sec, common = cfg["kids"], cfg["common"]
    W, H = common["width"], common["height"]
    hist = load_history()
    now = today()
    theme = sec["themes"][now.timetuple().tm_yday % len(sec["themes"])]
    recent = [h["topic"] for h in hist["kids"][-60:]]
    log(f"키즈 — 주제 영역: {theme}")

    bench = growth.benchmark_block(growth.benchmark(f"{theme} 어린이", "YT_REFRESH_TOKEN_KIDS"))
    script = generate_json(
        SYSTEM,
        PROMPT.format(theme=theme, recent=", ".join(recent) or "없음", n=sec["scenes"], bench=bench,
                      hook_rules=growth.HOOK_RULES, package_rules=growth.PACKAGE_RULES.format(max_title=45)),
        "kids.json",
        required_keys=("title", "intro", "scenes", "outro"),
    )
    script["intro"] = growth.apply_hook(script["intro"], growth.best_hook(script))
    script["thumb_text"] = growth.check_thumb(script.get("thumb_text"), script.get("topic", ""))
    script["title"] = growth.choose_title(script, 50, script["thumb_text"])
    log(f"제목: {script['title']} / 썸네일: {script['thumb_text']}")
    work = workdir("kids")
    subject = (script.get("subject_en") or "").strip().split(" ")[0] or None
    used = set(hist["pexels_used"])
    hashtags = " ".join(f"#{t.replace(' ', '')}" for t in script.get("tags", [])[:3])
    tags = sec["base_tags"] + script.get("tags", [])
    results = {}

    # ── 롱폼 ──
    segments = [{"sentences": script["intro"], "zoom": 1.03,
                 "media": {"kind": "image", "zoom": 1.03,
                           "path": graphics.title_card(script["title"], "", work / "intro.jpg", W, H, "kids")}}]
    long_media = []
    for i, sc in enumerate(script["scenes"]):
        media = get_media(sc["search_en"], used, work, i, subject=subject)
        long_media.append(media)
        segments.append({"sentences": sc["sentences"], "media": media})
    outro = graphics.title_card(sec["outro_card"], script.get("topic", ""), work / "outro.jpg", W, H, "kids")
    segments.append({"sentences": script["outro"], "media": {"kind": "image", "path": outro, "zoom": 1.03}})
    final = build_video(segments, work, cfg, "kids", sec["voice"], sec["rate"], sec.get("bgm_dir"), name="long")
    thumb = make_thumbnail(long_media[0], script.get("thumb_text", script["topic"]), "어린이 상식", work, "kids")
    labels = ["인트로"] + [sc.get("chapter") or "" for sc in script["scenes"]] + ["마무리"]
    desc = growth.description(
        script.get("description", ""), body=f"📚 오늘의 주제: {script.get('topic', '')}",
        chapter_text=growth.chapters(TIMINGS.get("long", []), labels),
        credits=f"🎬 영상 소재: Pixabay·Pexels (무료 라이선스)\n{_credits(long_media)}",
        extra="🎙 내레이션은 AI 음성으로 제작되었습니다.", hashtags=script.get("tags", []))
    results["long"] = publish(final, thumb, script["title"], desc, tags, sec, cfg, upload)

    # ── 쇼츠 ──
    short = script.get("short")
    if short and sec.get("shorts", True):
        title_png = graphics.shorts_title_png(short.get("hook_title", script["topic"]), work / "short_title.png",
                                              1080, 1920, "kids")
        s_segments, s_media = [], []
        for i, sc in enumerate(short["scenes"]):
            media = get_media(sc["search_en"], used, work, i, portrait=True, subject=subject)
            s_media.append(media)
            s_segments.append({"sentences": sc["sentences"], "media": media, "overlay": title_png})
        s_final = build_video(s_segments, work, cfg, "kids", sec["voice"], sec["rate"], sec.get("bgm_dir"),
                              fmt="short", name="short")
        s_desc = (f"{short.get('description', '')}\n\n🎬 영상 소재\n{_credits(s_media)}\n"
                  f"🎙 AI 음성 내레이션\n#Shorts {hashtags}")
        s_title = short.get("title", script["title"])
        if "#shorts" not in s_title.lower():
            s_title = f"{s_title} #Shorts"
        results["short"] = publish(s_final, None, s_title, s_desc, tags, sec, cfg, upload)

    hist["pexels_used"] += [u for u in used if u not in set(hist["pexels_used"])]
    hist["kids"].append({"date": now.strftime("%Y-%m-%d"), "theme": theme, "topic": script.get("topic", ""),
                         "title": script["title"], "video_id": results.get("long"),
                         "short_id": results.get("short")})
    save_history(hist)
    return {"video": final, "video_id": results.get("long"), "title": script["title"], "ids": results}
