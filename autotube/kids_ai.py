"""키즈 AI 그림 모드: 롱폼 = 고정 캐릭터 동화 1편, 쇼츠 = '만약에?' 과학 상상 1편.
그림은 Higgsfield(장당 약 $0.003), 대본은 Claude, 음성·편집·업로드는 기존 파이프라인."""
from . import graphics
from .aiimage import HiggsfieldImages
from .common import log
from .llm import generate_json
from .pipeline import build_video, load_history, make_thumbnail, publish, save_history, today, workdir

STORY_SYSTEM = """당신은 4~8세 어린이용 한국어 애니메이션 동화 시리즈의 작가입니다.
- 시리즈: "{series}". 등장인물은 아래 캐릭터만 사용합니다 (새 캐릭터 금지, 단 이름 없는 동물 친구 1명 정도는 가능).
{cast}
- 구성: 평범한 하루 → 작은 문제 발생 → 함께 생각 → 한 번 실패 → 서로 도와 해결 → 해피엔딩 → 오늘의 교훈 한 줄.
- 말투: 다정한 해요체 내레이션 + 짧은 대사(예: 토리가 말했어요. "같이 해 보자!"). 한 문장 35자 이내.
- 무섭거나 위험한 장면, 따라 하면 위험한 행동, 괴롭힘 묘사는 금지. 따뜻하고 밝게.
- 각 장면의 image_en 은 그림 생성용 영어 묘사입니다: 장소, 행동, 표정, 구도를 구체적으로.
  캐릭터 외모는 쓰지 마세요(시스템이 자동으로 붙입니다). 그림 안에 글자·간판·말풍선이 들어가지 않게 하세요.
- 반드시 JSON 하나만 출력하세요."""

STORY_PROMPT = """최근 에피소드(겹치지 않게): {recent}

새 에피소드 1편을 쓰세요. scenes 는 {n}개, 각 장면 sentences 2~4문장 (전체 약 2~3분).
첫 장면은 인사와 오늘 이야기 소개, 마지막 장면은 교훈과 "다음에 또 만나요" 인사.

{{
  "episode_title": "에피소드 제목 (20자 이내)",
  "title": "유튜브 제목 (50자 이내, 시리즈 이름 포함, 이모지 최대 1개)",
  "thumb_text": "썸네일 큰 글씨 (12자 이내)",
  "description": "영상 설명 3~4문장 (부모님 대상, 오늘의 교훈 포함)",
  "tags": ["태그", "... 10개"],
  "lesson": "오늘의 교훈 한 문장",
  "scenes": [{{"characters": ["tori"], "image_en": "english scene description", "sentences": ["...", "..."]}}]
}}"""

WHATIF_SYSTEM = """당신은 6~10세 어린이를 위한 '만약에?' 과학 상상 쇼츠 작가입니다.
- 형식: "만약 ~라면?" 상상 상황을 실제 과학 원리에 맞게 쉽게 보여 줍니다. 상상인 부분과 사실인 부분을 헷갈리지 않게.
- 아이가 겁먹을 만한 재난·죽음·파멸 묘사는 피합니다 (예: 블랙홀이 지구를 삼킨다 X). 신기하고 재미있는 쪽으로.
- 세로 영상 약 35초: scenes 5~6개, 각 1~2문장(한 문장 30자 이내). 첫 문장은 질문으로 시작.
- 마지막 장면: "실제로는 ~이라서 걱정 없어요" 같은 사실 확인 + "다음 만약에도 기대해 주세요!".
- image_en: 세로 그림 생성용 영어 묘사 (아이들이 등장해도 되지만 실존 인물·브랜드·글자는 넣지 마세요).
- 반드시 JSON 하나만 출력하세요."""

WHATIF_PROMPT = """최근 주제(겹치지 않게): {recent}

새 '만약에?' 쇼츠 1편을 쓰세요.
{{
  "hook_title": "화면 위에 계속 뜰 질문 (14자 이내, 예: 중력이 사라진다면?)",
  "title": "쇼츠 제목 (40자 이내)",
  "description": "설명 1~2문장",
  "tags": ["태그", "... 8개"],
  "scenes": [{{"image_en": "english vertical illustration description", "sentences": ["..."]}}]
}}"""


def _cast(chars):
    return "\n".join(f"  - {c['id']} ({c['name_ko']}): {c['personality']}" for c in chars)


def run(cfg, upload=True):
    sec = cfg["kids"]
    ai = sec["ai"]
    W, H = cfg["common"]["width"], cfg["common"]["height"]
    hist = load_history()
    hist.setdefault("whatif", [])
    now = today()
    work = workdir("kids")
    hf = HiggsfieldImages(resolution=ai.get("resolution", "2K"))
    chars = {c["id"]: c for c in ai["characters"]}
    results = {}

    # ── 롱폼: 캐릭터 동화 ──
    recent = [h.get("episode", h.get("topic", "")) for h in hist["kids"][-40:]]
    story = generate_json(
        STORY_SYSTEM.format(series=ai["series_name"], cast=_cast(ai["characters"])),
        STORY_PROMPT.format(recent=", ".join(r for r in recent if r) or "없음", n=ai.get("story_scenes", 9)),
        "kids_story.json", required_keys=("title", "scenes"))
    log(f"동화: {story.get('episode_title')}")
    jobs = []
    for i, sc in enumerate(story["scenes"]):
        looks = "; ".join(chars[c]["look_en"] for c in sc.get("characters", []) if c in chars)
        prompt = f"{ai['story_style_en']}. {looks}. Scene: {sc['image_en']}. No text, no letters, no speech bubbles."
        jobs.append((prompt, work / f"story_{i:02d}.png"))
    images = hf.generate_many(jobs, aspect="16:9")
    segments = [{"sentences": sc["sentences"], "media": {"kind": "image", "path": img, "zoom": 1.12}}
                for sc, img in zip(story["scenes"], images)]
    final = build_video(segments, work, cfg, "kids", sec["voice"], sec["rate"], sec.get("bgm_dir"), name="long")
    thumb = make_thumbnail({"kind": "image", "path": images[min(2, len(images) - 1)]},
                           story.get("thumb_text", story.get("episode_title", "")), ai["series_name"], work, "kids")
    tags = sec["base_tags"] + [ai["series_name"], "동화", "애니메이션"] + story.get("tags", [])
    desc = (f"{story.get('description', '')}\n\n🌟 오늘의 교훈: {story.get('lesson', '')}\n\n"
            f"🎨 그림: AI 생성(Higgsfield) · 🎙 내레이션: AI 음성\n"
            f"#{ai['series_name'].replace(' ', '')} #동화 #유아교육")
    results["long"] = publish(final, thumb, story["title"], desc, tags, sec, cfg, upload)

    # ── 쇼츠: 만약에? ──
    if sec.get("shorts", True):
        recent_w = [h.get("hook", "") for h in hist["whatif"][-60:]]
        wi = generate_json(WHATIF_SYSTEM, WHATIF_PROMPT.format(recent=", ".join(recent_w) or "없음"),
                           "kids_whatif.json", required_keys=("hook_title", "scenes"))
        log(f"만약에: {wi['hook_title']}")
        wjobs = [(f"{ai['whatif_style_en']}. Scene: {sc['image_en']}. No text, no letters.",
                  work / f"whatif_{i:02d}.png") for i, sc in enumerate(wi["scenes"])]
        wimgs = hf.generate_many(wjobs, aspect="9:16")
        title_png = graphics.shorts_title_png(wi["hook_title"], work / "whatif_title.png", 1080, 1920, "kids")
        s_segments = [{"sentences": sc["sentences"], "overlay": title_png,
                       "media": {"kind": "image", "path": img, "zoom": 1.10}}
                      for sc, img in zip(wi["scenes"], wimgs)]
        s_final = build_video(s_segments, work, cfg, "kids", sec["voice"], sec["rate"], sec.get("bgm_dir"),
                              fmt="short", name="short")
        s_title = wi.get("title", wi["hook_title"])
        if "#shorts" not in s_title.lower():
            s_title += " #Shorts"
        s_desc = (f"{wi.get('description', '')}\n\n🎨 그림: AI 생성(Higgsfield) · 🎙 AI 음성\n"
                  "#Shorts #만약에 #과학 #어린이")
        results["short"] = publish(s_final, None, s_title, s_desc, tags[:6] + wi.get("tags", []), sec, cfg, upload)
        hist["whatif"].append({"date": now.strftime("%Y-%m-%d"), "hook": wi["hook_title"],
                               "video_id": results.get("short")})

    hist["kids"].append({"date": now.strftime("%Y-%m-%d"), "episode": story.get("episode_title", ""),
                         "title": story["title"], "video_id": results.get("long"), "short_id": results.get("short")})
    save_history(hist)
    return {"video": final, "video_id": results.get("long"), "title": story["title"], "ids": results}
