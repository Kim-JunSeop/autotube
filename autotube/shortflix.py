"""SHORTFLIX: 드라마 쇼츠 3가지 방식.
- classic : 퍼블릭 도메인 고전 영화 명장면 + 한국어 해설 (원본 소리는 쓰지 않음)
- cc      : CC-BY 공개 영화(블렌더 재단 등) 명장면 + 한국어 해설 + 출처 표기
- original: 채널 오리지널 메신저 숏드라마 (대본 Claude, 목소리 AI)
python run.py shortflix --mode classic|cc|original [--no-upload]
"""
import random
from pathlib import Path

from PIL import Image, ImageDraw

from . import chatdrama, films, graphics, growth
from .common import ROOT, log, probe_duration
from .common import run as sh
from .llm import generate_json, generate_json_images
from .pipeline import load_history, publish, save_history, today, workdir
from .tts import synthesize

W, H = 1080, 1920
FEMALE, MALE = ["supertonic:2", "supertonic:3", "supertonic:4", "supertonic:0"], \
               ["supertonic:6", "supertonic:7", "supertonic:8", "supertonic:5"]

# ───────────────────────── 오리지널 메신저 드라마 ─────────────────────────
DRAMA_SYSTEM = """당신은 한국어 '메신저 숏드라마' 작가입니다. 화면에는 두 사람(또는 세 사람)의 채팅만 보이고, 각 줄을 성우가 읽습니다.
- 길이 40~60초: messages 12~18개. 한 메시지 32자 이내, 말하듯 짧게.
- 첫 메시지 = 이야기 속 인물의 실제 대사로 된 훅(바로 궁금해지는 상황). 시청자에게 말 거는 문장("너도 ~한 적 있지?")은 메시지에 쓰지 말고 hook_title 에만. 중간에 긴장 → 마지막 1~2줄에 반전(웃기거나 뭉클하거나 사이다).
- 반전은 앞 대사에 단서가 있어야 하고, 억지 막장·혐오·선정·폭력·범죄 미화는 금지. 실존 인물·브랜드·앱 이름 금지.
- from 값: "me"(주인공), 상대 인물 키(예: "mom", "boss", "ex"), "sys"(장면 전환 안내, 예: "3시간 후") — sys 는 0~2번만.
- "..." 같은 말없음표만 있는 메시지는 최대 1번.
- 반드시 JSON 하나만 출력하세요."""

DRAMA_PROMPT = """장르: {genre}
최근에 쓴 이야기(겹치지 않게): {recent}

{hook_rules}

{package_rules}

{{
  "hooks": [{{"ko": "후보", "en": "english", "specificity": 0, "address": 0, "stakes": 0, "curiosity": 0, "brevity": 0, "total": 0}}],
  "best_hook": "1위 후보",
  "hook_title": "화면 상단 고정 제목 14자 이내 (첫 메시지와 다르게, 궁금증)",
  "title": "쇼츠 제목", "title_candidates": ["...", "...", "..."],
  "description": "설명 1~2문장 (스포일러 없이)",
  "tags": ["태그 8개"],
  "contact_name": "대화방 이름 (상대 이름이나 관계)",
  "characters": {{"me": {{"name": "나", "gender": "male|female"}}, "상대키": {{"name": "표시 이름", "gender": "male|female"}}}},
  "messages": [{{"from": "상대키", "text": "..."}}, {{"from": "me", "text": "..."}}]
}}"""

GENRES = ["가족 반전 감동", "연애 반전 코미디", "직장 사이다", "친구 우정 반전", "이웃 미스터리(무섭지 않게)",
          "중고거래 반전 코미디", "보이스피싱 역관광(예방 메시지)", "첫 출근 해프닝", "할머니 손주 감동", "소개팅 반전"]


def make_original(cfg, sec, hist, upload):
    recent = [h.get("title", "") for h in hist["shortflix"] if h.get("mode") == "original"][-30:]
    genre = GENRES[len([h for h in hist["shortflix"] if h.get("mode") == "original"]) % len(GENRES)]
    script = generate_json(DRAMA_SYSTEM, DRAMA_PROMPT.format(
        genre=genre, recent=", ".join(recent) or "없음", hook_rules=growth.HOOK_RULES,
        package_rules=growth.PACKAGE_RULES.format(max_title=40)), "shortflix_drama.json",
        required_keys=("messages", "characters"))
    chars = script["characters"]
    voices, f_i, m_i = {"sys": sec.get("narrator", "supertonic:1")}, 0, 0
    for key, c in chars.items():
        if c.get("gender", "").startswith("f"):
            voices[key] = FEMALE[f_i % len(FEMALE)]
            f_i += 1
        else:
            voices[key] = MALE[m_i % len(MALE)]
            m_i += 1
    script["names"] = {k: c.get("name", k) for k, c in chars.items()}
    script["hook_title"] = growth.check_thumb(script.get("hook_title"), "이 대화의 결말은?")
    log(f"메신저 드라마({genre}): {script['hook_title']}")
    work = workdir("shortflix")
    bgm = _bgm(sec)
    final, _ = chatdrama.render(script, work, voices, sec.get("rate", "+3%"), bgm=bgm)
    title = growth.choose_title(script, 45) + " #Shorts"
    desc = growth.description(script.get("description", ""),
                              extra="📱 채널 오리지널 숏드라마 · 모든 인물과 이야기는 허구입니다.\n🎙 목소리는 AI 음성입니다.",
                              hashtags=["Shorts", "숏드라마"] + script.get("tags", [])[:1])
    return final, title, desc, script.get("tags", []), {"mode": "original", "genre": genre}


# ───────────────────────── 고전·CC 영화 해설 쇼츠 ─────────────────────────
FILM_SYSTEM = """당신은 한국어 '영화 명장면 해설 쇼츠' 작가입니다. 퍼블릭 도메인/CC 라이선스 영화의 한 장면을 세로로 보여 주고,
원래 소리 대신 한국어 해설 내레이션과 자막을 얹습니다.
- 화면에 실제로 보이는 것만 말하세요. 모르는 배우 뒷이야기·수치·일화는 지어내지 마세요.
- 장면을 그대로 읽어 주는 게 아니라 '왜 이 장면이 대단한지/다음이 궁금한지'를 짚는 해설이어야 합니다(창작성).
- 무성영화 자막(인터타이틀)이 보이면 한국어로 자연스럽게 옮겨 말해도 됩니다.
- 반드시 JSON 하나만 출력하세요."""

PICK_PROMPT = """영화: {title} ({year}) / 전체 {length}초.
위 격자 이미지는 이 영화를 {step}초 간격으로 캡처한 장면입니다(왼쪽 위 노란 숫자 = 시각 mm:ss 또는 h:mm:ss).
이미 쓴 구간(겹치지 않게): {used}
{avoid}
쇼츠로 만들 가장 '훅'이 강한 연속 구간 하나를 고르세요: 길이 {min_len}~{max_len}초, 한 장면/한 사건이 시작과 끝을 갖도록.
액션·반전·감정이 화면만 봐도 전달되는 곳을 우선. 오프닝 타이틀·엔딩 크레딧·검은 화면은 제외.
{{"start": 초(숫자), "end": 초(숫자), "what": "무슨 일이 벌어지는지 한 줄", "why": "고른 이유"}}"""

NARR_PROMPT = """영화: {title} ({year}). 고른 구간: {start:.0f}~{end:.0f}초 (길이 {dur:.0f}초). 내용 메모: {what}
위 격자는 이 구간을 {step}초 간격으로 캡처한 것입니다(노란 숫자 = 원본 시각).

{hook_rules}

{package_rules}

이 구간 위에 얹을 한국어 해설을 쓰세요.
- lines: 4~8줄, 각 30자 이내. t = 구간 시작 기준 몇 초에 그 줄을 말할지(0부터, 장면 흐름에 맞게). 한 줄 읽는 데 약 0.2초/글자.
  첫 줄(t=0)은 훅. 마지막 줄은 여운 또는 "다음 장면이 궁금하면 구독" 대신 자연스러운 마무리 한마디.
- 전체 내레이션이 구간 길이 안에 들어가야 합니다.
{{
  "hooks": [{{"ko": "후보", "en": "english", "specificity": 0, "address": 0, "stakes": 0, "curiosity": 0, "brevity": 0, "total": 0}}],
  "best_hook": "1위 (첫 줄과 같게)",
  "hook_title": "화면 상단 고정 제목 14자 이내",
  "title": "쇼츠 제목", "title_candidates": ["...", "...", "..."],
  "description": "설명 1~2문장", "tags": ["태그 8개"],
  "lines": [{{"t": 0, "text": "..."}}]
}}"""


def _bgm(sec):
    d = ROOT / sec.get("bgm_dir", "assets/bgm/news")
    files = sorted(d.glob("*.mp3")) if d.exists() else []
    return str(random.choice(files)) if files else None


def _text_png(text, out, y, size=58, color=(255, 255, 255), stroke=7, max_lines=2, align_center=True):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    fnt = graphics.font(size)
    lines = graphics.wrap(d, graphics.clean(text), fnt, 960)[:max_lines]
    for l in lines:
        tw = d.textlength(l, font=fnt)
        d.text(((W - tw) / 2 if align_center else 60, y), l, font=fnt, fill=color, stroke_width=stroke,
               stroke_fill=(0, 0, 0))
        y += int(size * 1.3)
    img.save(out)
    return str(out)


def render_film(clip, info, lines, hook, credit, work, voice, rate, bgm=None, out_name="short.mp4"):
    """clip(무음 가로 영상) → 세로 쇼츠: 흐린 배경 + 가운데 영상 + 상단 제목 + 해설 자막 + 하단 출처."""
    work = Path(work)
    src_w, src_h = info.get("width") or 0, info.get("height") or 0
    if not (src_w and src_h):
        out = sh(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height",
                   "-of", "csv=p=0", str(clip)]).strip().split(",")
        src_w, src_h = int(out[0]), int(out[1])
    ar = src_w / src_h
    zoom = 1.4 if ar > 2.0 else 1.15 if ar > 1.6 else 1.0
    fw = int(W * zoom) // 2 * 2
    fh = int(fw / ar) // 2 * 2
    fy = max(470, 900 - fh // 2)
    sub_y = fy + fh + 50

    # 해설 음성 배치
    clip_d = probe_duration(clip)
    placed, prev_end = [], 0.0
    for i, ln in enumerate(lines):
        p = work / f"n_{i:02d}.mp3"
        synthesize(ln["text"], voice, rate, p)
        d = probe_duration(p)
        st = max(float(ln.get("t", 0)), prev_end + 0.15 if placed else 0.3)
        placed.append((ln["text"], str(p), st, st + d))
        prev_end = st + d
    total = max(clip_d, prev_end + 0.8)

    title_png = _text_png(hook, work / "title.png", 170, size=84, color=(255, 214, 10), stroke=9)
    credit_png = _text_png(credit, work / "credit.png", 1800, size=24, color=(200, 200, 210), stroke=3, max_lines=2)
    subs = [(_text_png(t, work / f"sub_{i:02d}.png", sub_y), st, en) for i, (t, _, st, en) in enumerate(placed)]

    inputs = ["-i", str(clip), "-i", title_png, "-i", credit_png]
    for s, _, _ in subs:
        inputs += ["-i", s]
    a0 = 3 + len(subs)
    for _, p, _, _ in placed:
        inputs += ["-i", p]
    pad = max(0.0, total - clip_d)
    fc = [f"[0:v]fps=30,tpad=stop_mode=clone:stop_duration={pad:.2f},split[a][b]",
          f"[a]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},boxblur=24:2,eq=brightness=-0.22[bg]",
          f"[b]scale={fw}:{fh},crop={min(fw, W)}:{fh}[fg]",
          f"[bg][fg]overlay=(W-w)/2:{fy}[v0]", "[v0][1:v]overlay=0:0[v1]", "[v1][2:v]overlay=0:0[v2]"]
    last = "v2"
    for k, (_, st, en) in enumerate(subs):
        fc.append(f"[{last}][{3 + k}:v]overlay=0:0:enable='between(t,{st:.2f},{en + 0.25:.2f})'[s{k}]")
        last = f"s{k}"
    amix = []
    for k, (_, _, st, _) in enumerate(placed):
        ms = int(st * 1000)
        fc.append(f"[{a0 + k}:a]adelay={ms}|{ms},aformat=channel_layouts=stereo[n{k}]")
        amix.append(f"[n{k}]")
    fc.append(f"{''.join(amix)}amix=inputs={len(amix)}:normalize=0:duration=longest,apad[nar]")
    if bgm:
        inputs += ["-stream_loop", "-1", "-i", bgm]
        fc.append(f"[{a0 + len(placed)}:a]volume=0.12,afade=t=out:st={total - 1.5:.2f}:d=1.5[bg_a]")
        fc.append("[nar][bg_a]amix=inputs=2:normalize=0:duration=first,loudnorm=I=-14:TP=-1.5:LRA=11[aout]")
    else:
        fc.append("[nar]loudnorm=I=-14:TP=-1.5:LRA=11[aout]")
    out = work / out_name
    sh(["ffmpeg", *inputs, "-filter_complex", ";".join(fc), "-map", f"[{last}]", "-map", "[aout]",
         "-t", f"{total:.2f}", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
         "-c:a", "aac", "-b:a", "192k", "-ar", "44100", str(out)])
    log(f"영화 해설 쇼츠 완성: {out} ({total:.1f}초)")
    return str(out), total


def make_film(cfg, sec, hist, upload, kind):
    lib = [e for e in sec["library"] if e["kind"] == kind]
    if not lib:
        raise RuntimeError(f"shortflix.library 에 {kind} 작품이 없습니다")
    used_all = [h for h in hist["shortflix"] if h.get("mode") == kind]
    entry = lib[len(used_all) % len(lib)]
    used = [f"{h['start']:.0f}~{h['end']:.0f}" for h in used_all if h.get("id") == entry["id"]]
    src = films.archive_source(entry["id"], entry.get("file"))
    work = workdir("shortflix")
    local = films.local_copy(src, work)
    length = src["length"]
    lo, hi = entry.get("skip_start", 0), length - entry.get("skip_end", 0)
    step = max(6, round((hi - lo) / 110))
    sheets = films.contact_sheets(local, lo, hi, step, work, "all", cols=5, rows=6, width=288)
    pick = generate_json_images(FILM_SYSTEM, PICK_PROMPT.format(
        title=entry["title_en"], year=entry.get("year", ""), length=int(length), step=step,
        used=", ".join(used) or "없음", avoid=entry.get("avoid", ""), min_len=sec.get("min_len", 35),
        max_len=sec.get("max_len", 55)), [p for p, _ in sheets], "shortflix_pick.json", required_keys=("start", "end"))
    start, end = float(pick["start"]), float(pick["end"])
    end = min(max(end, start + sec.get("min_len", 35)), start + sec.get("max_len", 55), hi)
    log(f"고른 구간: {start:.0f}~{end:.0f}초 — {pick.get('what', '')}")
    dstep = 2 if end - start <= 60 else 3
    detail = films.contact_sheets(local, start, end, dstep, work, "seg", cols=5, rows=6, width=384)
    script = generate_json_images(FILM_SYSTEM, NARR_PROMPT.format(
        title=entry["title_en"], year=entry.get("year", ""), start=start, end=end, dur=end - start,
        what=pick.get("what", ""), step=dstep, hook_rules=growth.HOOK_RULES,
        package_rules=growth.PACKAGE_RULES.format(max_title=40)), [p for p, _ in detail],
        "shortflix_film.json", required_keys=("lines",))
    hook = growth.check_thumb(script.get("hook_title"), entry.get("title_ko", ""))
    log("해설:\n" + "\n".join(f"  {ln['t']}s {ln['text']}" for ln in script["lines"]))
    clip = films.cut(local, start, end - start, work / "clip.mp4")
    final, _ = render_film(clip, src, script["lines"], hook, entry["credit_short"], work,
                           sec.get("narrator_film", "supertonic:6"), sec.get("rate", "+3%"), bgm=_bgm(sec))
    title = growth.choose_title(script, 45) + " #Shorts"
    desc = growth.description(script.get("description", ""), credits=entry["credit"],
                              extra="🎙 해설은 채널이 직접 쓰고 AI 음성으로 읽었습니다. 원본 음향은 사용하지 않았습니다.",
                              hashtags=["Shorts", entry.get("hashtag", "명장면")] + script.get("tags", [])[:1])
    meta = {"mode": kind, "id": entry["id"], "start": start, "end": end}
    return final, title, desc, script.get("tags", []), meta


def run(cfg, upload=True, mode="auto"):
    sec = cfg["shortflix"]
    hist = load_history()
    hist.setdefault("shortflix", [])
    if mode in (None, "", "auto"):
        rot = sec.get("rotation", ["original", "classic", "original", "cc"])
        mode = rot[len(hist["shortflix"]) % len(rot)]
    log(f"SHORTFLIX 방식: {mode}")
    if mode == "original":
        final, title, desc, tags, meta = make_original(cfg, sec, hist, upload)
    else:
        final, title, desc, tags, meta = make_film(cfg, sec, hist, upload, mode)
    log(f"제목: {title}")
    vid = publish(final, None, title, desc, sec.get("base_tags", []) + tags, sec, cfg, upload)
    if not upload:
        return {"video": final, "video_id": None, "title": title, "ids": {}}
    hist = load_history()
    hist.setdefault("shortflix", [])
    hist["shortflix"].append({"date": today().strftime("%Y-%m-%d %H:%M"), "title": title, "video_id": vid, **meta})
    save_history(hist)
    return {"video": final, "video_id": vid, "title": title, "ids": {"short": vid}}
