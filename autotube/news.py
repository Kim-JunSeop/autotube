"""해외 뉴스 채널: 하루 1회 실행으로 롱폼 브리핑 1개 + 쇼츠 1개를 만들어 업로드."""
import json

from . import graphics, growth, newsviz
from .common import log
from .llm import generate_json
from .pipeline import (TIMINGS, build_video, load_history, make_thumbnail, publish, save_history, today,
                       workdir)
from .sources import fetch_news

SYSTEM = """당신은 한국어 해외뉴스 브리핑 채널의 기자입니다.
- 주어진 기사 목록(제목·짧은 요약)만 근거로 씁니다. 목록에 없는 사실, 추측, 의견은 넣지 않습니다.
- 원문 문장을 번역해 옮기지 말고, 핵심 사실을 이해한 뒤 완전히 당신의 문장으로 다시 씁니다.
- 중립적이고 차분한 합니다체. 한 문장은 45자 이내.
- 같은 사건을 두 번 고르지 말고, 분야(국제/경제/기술/사회)를 다양하게 고르세요.
- 사망·폭력 사건은 선정적 표현 없이 사실만.
- 화면에는 사진 대신 '핵심 숫자 카드'가 나옵니다. 각 기사마다:
  category: economy / markets / tech / climate / weather / politics / conflict / disaster / health / science / society / world 중 하나
  trend: up / down / none (숫자가 오르거나 내린 뉴스일 때만 up/down)
  key_figure: 카드에 크게 보일 핵심 숫자나 짧은 말 (12자 이내, 예: "−6,000개", "98명 사망", "23시간 거래")
  key_caption: 그 숫자를 설명하는 한 줄 (24자 이내)
  key_figure 와 key_caption 은 기사 목록에 있는 사실만 쓰세요.
- 반드시 JSON 하나만 출력하세요."""
SYSTEM += growth.script_guide()

PROMPT = """오늘 날짜: {date}
아래는 지난 하루 해외 주요 매체의 기사 목록입니다 (번호, 매체, 제목, 요약).

{items}

{hook_rules}
(뉴스는 시청자를 겁주거나 과장하지 말고, 오늘 가장 큰 소식의 핵심 사실로 궁금증을 만드세요.)

{package_rules}

이 중 가장 중요한 기사 {n}개를 골라 '롱폼 브리핑'(2~3분)과 '쇼츠'(세로 40초 안팎) 대본을 함께 쓰세요.
- 롱폼 각 story 의 sentences 는 3~5문장, sources 는 근거로 쓴 기사 번호 목록.
- 쇼츠는 롱폼 stories 중 3개를 골라 각 2문장으로 압축 (story_index 는 롱폼 stories 의 0부터 시작하는 순번).

{{
  "title": "롱폼 제목 (날짜는 빼고, 핵심 뉴스 1~2개가 드러나게, 45자 이내)",
  "title_candidates": ["제목1", "제목2", "제목3"],
  "hooks": [{{"ko": "후보", "en": "english", "specificity": 0, "address": 0, "stakes": 0, "curiosity": 0, "brevity": 0, "total": 0}}],
  "best_hook": "1위 후보 (intro 첫 문장과 같게)",
  "thumb_text": "썸네일 큰 글씨 (14자 이내)",
  "description": "영상 설명 2~3문장",
  "tags": ["태그", "... 10개"],
  "intro": ["오늘 브리핑 소개 1~2문장"],
  "stories": [{{"headline_ko": "자막 헤드라인 (28자 이내)", "category": "economy", "trend": "none",
               "key_figure": "...", "key_caption": "...", "sentences": ["..."], "sources": [0]}}],
  "outro": ["마무리 1~2문장"],
  "short": {{
    "title": "쇼츠 제목 (40자 이내)",
    "hook": "첫 문장 (예: 오늘 해외 뉴스, 40초 정리입니다.)",
    "stories": [{{"story_index": 0, "sentences": ["...", "..."]}}],
    "outro": "마지막 문장 (예: 자세한 내용은 브리핑 영상에서 확인하세요.)"
  }}
}}"""


def run(cfg, upload=True):
    sec, common = cfg["news"], cfg["common"]
    W, H = common["width"], common["height"]
    hist = load_history()
    now = today()
    recent_links = [l for h in hist["news"][-10:] for l in h.get("links", [])]

    items = fetch_news(sec["feeds"], sec["lookback_hours"], recent_links)
    if len(items) < sec["stories"]:
        raise RuntimeError(f"기사 후보가 부족합니다({len(items)}건)")
    items = items[:80]
    listing = "\n".join(f"[{i}] ({it['source']}) {it['title']} — {it['summary'][:300]}"
                        for i, it in enumerate(items))
    date_str = f"{now.month}월 {now.day}일"
    script = generate_json(
        SYSTEM,
        PROMPT.format(date=now.strftime("%Y-%m-%d"), items=listing, n=sec["stories"],
                      hook_rules=growth.HOOK_RULES, package_rules=growth.PACKAGE_RULES.format(max_title=40)),
        "news.json",
        required_keys=("title", "intro", "stories", "outro"),
    )
    script["intro"] = growth.apply_hook(script["intro"], growth.best_hook(script))
    script["thumb_text"] = growth.check_thumb(script.get("thumb_text"), "오늘의 해외뉴스")
    script["title"] = growth.choose_title(script, 42, script["thumb_text"])
    log("선정 기사: " + json.dumps([s["headline_ko"] for s in script["stories"]], ensure_ascii=False))

    work = workdir("news")
    used = set(hist["pexels_used"])
    results = {}
    total = len(script["stories"])

    # ── 롱폼 ──
    intro = graphics.title_card(f"{date_str} 해외 뉴스 브리핑", script["title"], work / "intro.jpg", W, H, "news")
    segments = [{"sentences": script["intro"], "media": {"kind": "image", "path": intro, "zoom": 1.03}}]
    first_media, used_sources = None, []

    def src_of(st):
        idxs = [i for i in st.get("sources", []) if isinstance(i, int) and 0 <= i < len(items)]
        return [items[i] for i in idxs]

    def card_media(st, name, w, h):
        srcs = src_of(st)
        label = "출처: " + ", ".join(dict.fromkeys(s["source"] for s in srcs)) if srcs else ""
        return newsviz.story_clip(work, name, w, h, st.get("category", "world"), st.get("trend", "none"),
                                  st.get("key_figure", ""), st.get("key_caption", ""), label)

    for i, st in enumerate(script["stories"]):
        media = card_media(st, f"story_{i:02d}", W, H)
        first_media = first_media or media
        overlay = graphics.headline_png(f"{i + 1}/{total}  해외 뉴스", st["headline_ko"],
                                        work / f"headline_{i:02d}.png", W, H, "news")
        segments.append({"sentences": st["sentences"], "media": media, "overlay": overlay})
        used_sources += src_of(st)
    outro = graphics.title_card(sec["outro_card"], date_str, work / "outro.jpg", W, H, "news")
    segments.append({"sentences": script["outro"], "media": {"kind": "image", "path": outro, "zoom": 1.03}})
    final = build_video(segments, work, cfg, "news", sec["voice"], sec["rate"], sec.get("bgm_dir"), name="long")
    thumb = make_thumbnail(first_media, script.get("thumb_text", ""), date_str, work, "news")

    title = f"[{date_str}] {script['title']}"
    src_lines = "\n".join(f"- {s['source']}: {s['title']}\n  {s['link']}"
                          for s in {s["link"]: s for s in used_sources}.values())
    disclaimer = ("※ 위 기사들을 참고해 채널이 직접 요약·재구성한 내용입니다.\n"
                  "🎬 그래픽: 채널 자체 제작")
    labels = ["오늘의 뉴스"] + [s["headline_ko"] for s in script["stories"]] + ["마무리"]
    description = growth.description(
        script.get("description", ""),
        body="\n".join(f"{i + 1}. {s['headline_ko']}" for i, s in enumerate(script["stories"])),
        chapter_text=growth.chapters(TIMINGS.get("long", []), labels),
        credits=f"📰 참고한 원문 기사\n{src_lines}", extra=disclaimer,
        hashtags=["해외뉴스"] + script.get("tags", [])[:2])
    tags = sec["base_tags"] + script.get("tags", [])
    results["long"] = publish(final, thumb, title, description, tags, sec, cfg, upload)

    # ── 쇼츠 ──
    short = script.get("short")
    if short and sec.get("shorts", True):
        VW, VH = 1080, 1920
        s_intro = graphics.title_card(f"{date_str} 해외뉴스", "40초 요약", work / "s_intro.jpg", VW, VH, "news")
        s_segments = [{"sentences": [short.get("hook", "오늘 해외 뉴스, 짧게 정리합니다.")],
                       "media": {"kind": "image", "path": s_intro, "zoom": 1.03}}]
        picks = [p for p in short.get("stories", []) if 0 <= p.get("story_index", -1) < total][:3]
        for k, p in enumerate(picks):
            st = script["stories"][p["story_index"]]
            media = card_media(st, f"s_story_{k}", VW, VH)
            hl = graphics.headline_png(f"{k + 1}/{len(picks)}  해외뉴스", st["headline_ko"],
                                       work / f"s_headline_{k}.png", VW, VH, "news")
            s_segments.append({"sentences": p["sentences"], "media": media, "overlay": hl})
        s_outro = graphics.title_card("자세한 내용은", "브리핑 영상에서", work / "s_outro.jpg", VW, VH, "news")
        s_segments.append({"sentences": [short.get("outro", "자세한 내용은 브리핑 영상에서 확인하세요.")],
                           "media": {"kind": "image", "path": s_outro, "zoom": 1.03}})
        s_final = build_video(s_segments, work, cfg, "news", sec["voice"], sec["rate"], sec.get("bgm_dir"),
                              fmt="short", name="short")
        s_title = f"[{date_str}] {short.get('title', script['title'])}"
        if "#shorts" not in s_title.lower():
            s_title += " #Shorts"
        s_desc = f"📰 참고한 원문 기사\n{src_lines}\n\n{disclaimer}\n#Shorts #해외뉴스"
        results["short"] = publish(s_final, None, s_title, s_desc, tags, sec, cfg, upload)

    hist["pexels_used"] += [u for u in used if u not in set(hist["pexels_used"])]
    hist["news"].append({"date": now.strftime("%Y-%m-%d"), "title": title, "video_id": results.get("long"),
                         "short_id": results.get("short"), "links": [s["link"] for s in used_sources]})
    save_history(hist)
    return {"video": final, "video_id": results.get("long"), "title": title, "ids": results}
