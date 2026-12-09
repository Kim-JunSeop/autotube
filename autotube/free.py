"""FREE 채널: 사용자가 준 아이디어 1개 → 대본·영상·업로드까지 자동.

python run.py free --idea "아이디어" [--format auto|long|short]
python run.py free            # ideas/ 폴더에서 아직 안 만든 아이디어 파일을 모두 처리
"""
import re
from pathlib import Path

from . import graphics, growth, visuals
from .common import ROOT, log
from .llm import generate_json
from .pipeline import (TIMINGS, build_video, load_history, make_thumbnail, publish, save_history, today,
                       workdir)
from .sources import get_media

IDEAS_DIR = ROOT / "ideas"

SYSTEM = """당신은 한국어 유튜브 채널의 작가 겸 PD입니다. 사용자가 준 아이디어 하나로 바로 올릴 영상 대본을 씁니다.
- 아이디어의 의도를 최우선으로 지키되, 시청자가 끝까지 보게 만드는 구성(훅 → 전개 → 반전/핵심 → 마무리)으로 씁니다.
- 아이디어에 [팩트]/[출처]가 주어지면 그 사실만 근거로 쓰고, 연구 대상(사람/동물·추출물)과 한계를 정확히 구분해 말하세요.
- 사실은 확실한 것만. 모르는 숫자·인용·통계는 지어내지 마세요. 의견은 의견이라고 말하세요.
- 실존 인물 비방, 저작권 있는 캐릭터·노래·영화 장면 재현, 의료·투자 단정 조언은 쓰지 마세요.
- 문장은 말하듯 짧게 (한 문장 35자 이내). 자막으로 그대로 나갑니다.
- search_en: 무료 스톡 영상 사이트에서 실제로 찾을 수 있는, 눈에 보이는 장면의 영어 검색어 2~3단어
  (예: "city night traffic", "hands typing laptop", "mountain sunrise"). 추상어(success, idea)는 피하세요.
  실존 인물·브랜드·로고가 주인공인 장면은 피하세요.
- 반드시 JSON 하나만 출력하세요."""
SYSTEM += growth.script_guide()

PROMPT = """아이디어: {idea}
형식: {fmt_rule}

{bench}

{hook_rules}

{package_rules}

{{
  "format": "long 또는 short",
  "topic": "한 줄 주제",
  "hooks": [{{"ko": "후보", "en": "english", "specificity": 0, "address": 0, "stakes": 0, "curiosity": 0, "brevity": 0, "total": 0}}],
  "best_hook": "1위 후보 (첫 장면 첫 문장과 같게)",
  "title": "제목",
  "title_candidates": ["제목1", "제목2", "제목3"],
  "thumb_text": "썸네일 문구 (롱폼) / 화면 위 고정 질문 (쇼츠), 14자 이내",
  "description": "설명란 첫 두 줄 — 검색될 핵심 키워드 포함 요약",
  "tags": ["태그", "... 10개"],
  "category_id": "22(인물·블로그) 24(엔터) 15(동물) 27(교육) 28(과학기술) 25(뉴스) 26(노하우) 중 하나",
  "fallback_en": "어느 장면에도 어울리는 일반 검색어 1~2단어",
  "sources": ["아이디어에 출처가 적혀 있으면 '기관/저자, 연도, 제목' 형태로 그대로 옮기기. 없으면 빈 목록"],
  "scenes": [{{"chapter": "챕터 이름(롱폼만, 12자 이내)", "search_en": "visible scene query", "sentences": ["..."]}}],
  "short": {{"hook_title": "쇼츠 화면 위 고정 질문 14자 이내", "title": "쇼츠 제목 40자 이내", "description": "1~2문장",
            "scenes": [{{"search_en": "visible scene query", "sentences": ["..."]}}]}}
}}
format 이 long 이면 short 도 반드시 채우세요: 같은 내용을 35~50초 세로 쇼츠로 압축(scenes 4~6개, 각 1~2문장, 첫 문장 = 훅,
마지막 = 핵심 결론 한 줄 + "자세한 건 채널 롱폼에서"). format 이 short 면 short 는 null."""

FORMAT_RULES = {
    "long": "롱폼 가로 영상, 약 3~5분: scenes 8~12개, 각 3~5문장. 첫 장면 = 훅 + 오늘 볼 내용 예고, 마지막 장면 = 요약 + 구독 한마디.",
    "short": "쇼츠 세로 영상, 약 35~50초: scenes 5~7개, 각 1~2문장. 첫 문장 = 훅(질문/반전), 마지막 = 한 줄 결론.",
    "auto": "아이디어에 맞게 long 또는 short 중 하나를 고르고 format 에 적으세요. 한 가지 놀라운 사실·짧은 팁이면 short, "
            "설명·비교·순위·이야기면 long. 고른 형식의 규칙: [long] " + "{long}" + " [short] " + "{short}",
}


def _fmt_rule(fmt):
    if fmt in ("long", "short"):
        return FORMAT_RULES[fmt]
    return FORMAT_RULES["auto"].format(long=FORMAT_RULES["long"], short=FORMAT_RULES["short"])


def parse_idea_file(path: Path):
    """ideas/*.txt — 맨 위에 'format: short', 'publish: 2026-12-09 09:00'(한국 시간) 줄을 둘 수 있음."""
    text = path.read_text(encoding="utf-8").strip()
    fmt, publish_at = "auto", None
    while True:
        m = re.match(r"^\s*(format|형식)\s*[:=]\s*(auto|long|short|롱폼|쇼츠)\s*\n", text, re.I)
        if m:
            fmt = {"롱폼": "long", "쇼츠": "short"}.get(m.group(2), m.group(2).lower())
            text = text[m.end():].strip()
            continue
        m = re.match(r"^\s*(publish|공개)\s*[:=]\s*(\d{4}-\d{2}-\d{2} \d{2}:\d{2})\s*\n", text, re.I)
        if m:
            publish_at = m.group(2)
            text = text[m.end():].strip()
            continue
        break
    return text, fmt, publish_at


def pending_ideas(hist):
    done = {h.get("file") for h in hist.get("free", [])}
    if not IDEAS_DIR.exists():
        return []
    return [p for p in sorted(IDEAS_DIR.glob("*.txt")) if p.name not in done and p.read_text(encoding="utf-8").strip()]


def _credit_text(media_list):
    """사진(위키미디어 공용, 라이선스 표기 필수)과 스톡 영상 출처를 나눠 적습니다."""
    seen, photos, stock = set(), [], []
    for m in media_list:
        if not m.get("url") or m["url"] in seen:
            continue
        seen.add(m["url"])
        (photos if m.get("source") == "commons" else stock).append(f"- {m['credit']} {m['url']}")
    out = ""
    if photos:
        out += "📷 사진 (위키미디어 공용)\n" + "\n".join(photos) + "\n\n"
    if stock:
        out += "🎬 영상 소재 (Pixabay·Pexels 무료 라이선스)\n" + "\n".join(stock)
    return out.strip()


def make(cfg, idea, fmt="auto", upload=True, source_file=None, publish_at=None, script=None):
    sec, common = cfg["free"], cfg["common"]
    hist = load_history()
    hist.setdefault("free", [])
    now = today()
    log(f"FREE 아이디어: {idea[:80]} (형식 {fmt})")

    if script is not None:
        log("직접 쓴 대본 사용 (생성 생략)")
    else:
        bench = growth.benchmark_block(growth.benchmark(idea[:40], "YT_REFRESH_TOKEN_FREE"))
        script = generate_json(SYSTEM, PROMPT.format(
            idea=idea, fmt_rule=_fmt_rule(fmt), bench=bench, hook_rules=growth.HOOK_RULES,
            package_rules=growth.PACKAGE_RULES.format(max_title=50)), "free.json", required_keys=("scenes", "title"))
    if fmt in ("long", "short"):
        script["format"] = fmt
    is_short = script.get("format") == "short"
    script["scenes"][0]["sentences"] = growth.apply_hook(script["scenes"][0]["sentences"], growth.best_hook(script))
    script["thumb_text"] = growth.check_thumb(script.get("thumb_text"), script.get("topic", "")[:14])
    title = growth.choose_title(script, 45 if is_short else 60, None if is_short else script["thumb_text"])
    log(f"형식: {'쇼츠' if is_short else '롱폼'} / 제목: {title} / 썸네일: {script['thumb_text']}")

    log("대본:\n" + "\n".join(f"[{sc.get('chapter') or i + 1}] " + " ".join(sc["sentences"])
                                 for i, sc in enumerate(script["scenes"])))
    work = workdir("free")
    used = set(hist["pexels_used"])
    fallback = (script.get("fallback_en") or "").strip() or None
    style = sec.get("style", "news")
    overlay = graphics.shorts_title_png(script["thumb_text"], work / "title.png", 1080, 1920, style) if is_short else None

    segments, media_list = [], []
    for i, sc in enumerate(script["scenes"]):
        q = sc.get("search_en") or fallback or "city"
        media = visuals.scene_visual(sc, work, i, *((1080, 1920) if is_short else (1920, 1080)))
        if media is None:
            try:
                media = get_media(q, used, work, i, portrait=is_short, subject=sc.get("subject"))
            except RuntimeError:
                if not fallback:
                    raise
                media = get_media(fallback, used, work, i, portrait=is_short, subject=sc.get("subject"))
        media_list.append(media)
        seg = {"sentences": sc["sentences"], "media": media}
        if overlay:
            seg["overlay"] = overlay
        segments.append(seg)

    name = "short" if is_short else "long"
    final = build_video(segments, work, cfg, style, sec["voice"], sec["rate"], sec.get("bgm_dir"),
                        fmt="short" if is_short else "long", name=name)
    credits = _credit_text(media_list)
    chapter_text = "" if is_short else growth.chapters(TIMINGS.get(name, []),
                                                       [sc.get("chapter") or "" for sc in script["scenes"]])
    tags_ht = (["Shorts"] if is_short else []) + script.get("tags", [])
    refs = [r for r in script.get("sources", []) if r and "출처가 적혀" not in r]
    ref_text = ("📚 참고 자료\n" + "\n".join(f"- {r}" for r in refs) + "\n\n") if refs else ""
    desc = growth.description(script.get("description", ""), chapter_text=chapter_text,
                              credits=f"{ref_text}{credits}".strip(),
                              hashtags=tags_ht)
    if is_short and "#shorts" not in title.lower():
        title += " #Shorts"
    thumb = None if is_short else make_thumbnail(media_list[int(script.get("thumb_scene", 0))], script["thumb_text"], sec.get("badge", ""), work, style)
    section = dict(sec)
    if publish_at:
        section["publish_time"] = publish_at
        section["privacy"] = "private"  # 예약 공개는 비공개 + publishAt
    if str(script.get("category_id", "")).strip() in {"15", "22", "24", "25", "26", "27", "28"}:
        section["category_id"] = str(script["category_id"]).strip()
    vid = publish(final, thumb, title, desc, sec.get("base_tags", []) + script.get("tags", []), section, cfg, upload)

    # ── 롱폼이면 같은 내용의 쇼츠도 ──
    short_vid = None
    sh = script.get("short") if not is_short else None
    if sh and sh.get("scenes") and sec.get("shorts", True):
        try:
            s_hook = growth.check_thumb(sh.get("hook_title"), script["thumb_text"])
            s_overlay = graphics.shorts_title_png(s_hook, work / "s_title.png", 1080, 1920, style)
            s_segments, s_media = [], []
            for i, sc in enumerate(sh["scenes"]):
                q = sc.get("search_en") or fallback or "city"
                m = visuals.scene_visual(sc, work, 100 + i, 1080, 1920)
                if m is None:
                    try:
                        m = get_media(q, used, work, 100 + i, portrait=True, subject=sc.get("subject"))
                    except RuntimeError:
                        m = get_media(fallback or "city", used, work, 100 + i, portrait=True,
                                      subject=sc.get("subject"))
                s_media.append(m)
                s_segments.append({"sentences": sc["sentences"], "media": m, "overlay": s_overlay})
            s_final = build_video(s_segments, work, cfg, style, sec["voice"], sec["rate"], sec.get("bgm_dir"),
                                  fmt="short", name="short")
            s_title = (sh.get("title") or title)[:45]
            if "#shorts" not in s_title.lower():
                s_title += " #Shorts"
            s_desc = growth.description(sh.get("description", ""), credits=(ref_text + _credit_text(s_media)).strip(),
                                        hashtags=["Shorts"] + script.get("tags", [])[:2])
            short_vid = publish(s_final, None, s_title, s_desc, sec.get("base_tags", []) + script.get("tags", []),
                                section, cfg, upload)
        except Exception as e:  # noqa: BLE001 — 쇼츠가 실패해도 롱폼은 이미 올라감
            log(f"쇼츠 제작 실패(롱폼은 정상): {e}")

    hist = load_history()  # 여러 개 연속 처리 시 최신 기록 위에 추가
    hist.setdefault("free", [])
    hist["pexels_used"] += [u for u in used if u not in set(hist["pexels_used"])]
    hist["free"].append({"date": now.strftime("%Y-%m-%d %H:%M"), "file": source_file, "idea": idea[:200],
                         "format": "short" if is_short else "long", "title": title, "video_id": vid,
                         "short_id": short_vid})
    save_history(hist)
    return {"video": final, "video_id": vid, "title": title, "ids": {name: vid}}


def run(cfg, upload=True, idea=None, fmt="auto", script_file=None):
    if script_file:
        import json

        sc = json.loads(Path(script_file).read_text(encoding="utf-8"))
        return make(cfg, sc.get("topic", ""), sc.get("format", fmt), upload, source_file=Path(script_file).name,
                    script=sc)
    if idea:
        return make(cfg, idea, fmt, upload)
    hist = load_history()
    block = hist.get("free_upload_block_until")
    if upload and block and today().isoformat() < block:
        log(f"채널 하루 업로드 한도에 걸려 {block} 이후에 이어서 처리합니다.")
        return {"title": "업로드 한도 대기", "ids": {}}
    files = pending_ideas(hist)
    limit = int(cfg["free"].get("max_ideas_per_run", 4))
    if len(files) > limit:
        log(f"새 아이디어 {len(files)}개 중 {limit}개만 오늘 처리 (채널 하루 업로드 한도). 나머지는 다음 실행에.")
        files = files[:limit]
    if not files:
        log("처리할 새 아이디어가 없습니다 (ideas/*.txt).")
        return {"title": "새 아이디어 없음", "ids": {}}
    results = []
    for p in files:
        text, f, when = parse_idea_file(p)
        try:
            results.append(make(cfg, text, f if fmt == "auto" else fmt, upload, source_file=p.name, publish_at=when))
        except Exception as e:  # noqa: BLE001 — 하나 실패해도 나머지 아이디어는 계속
            import traceback

            traceback.print_exc()
            log(f"아이디어 실패({p.name}): {e}")
            if "exceeded the number of videos" in str(e):
                from datetime import timedelta

                h = load_history()
                h["free_upload_block_until"] = (today() + timedelta(hours=24)).isoformat()
                save_history(h)
                log("채널 하루 업로드 한도 도달 → 24시간 뒤 다음 정기 실행에서 이어서 합니다.")
                break
    if not results:
        if load_history().get("free_upload_block_until"):
            return {"title": "업로드 한도 대기", "ids": {}}
        raise RuntimeError("아이디어를 하나도 처리하지 못했습니다")
    return {"title": " / ".join(r["title"] for r in results), "ids": {}, "all": results}
