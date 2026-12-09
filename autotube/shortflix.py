"""SHORTFLIX: 영화 명장면 해설 쇼츠.
- classic : 퍼블릭 도메인 고전 영화 명장면 + 한국어 해설 (원본 소리는 쓰지 않음)
- cc      : CC-BY 공개 영화(블렌더 재단 등) 명장면 + 한국어 해설 + 출처 표기
python run.py shortflix --mode classic|cc [--no-upload]
"""
import random
from pathlib import Path

from PIL import Image, ImageDraw

from . import films, graphics, growth
from .common import ROOT, log, probe_duration
from .common import run as sh
from .llm import generate_json_images
from .pipeline import load_history, publish, save_history, today, workdir
from .tts import synthesize

W, H = 1080, 1920

# ───────────────────────── 고전·CC 영화 해설 쇼츠 ─────────────────────────
FILM_SYSTEM = """당신은 한국어 '영화 명장면 해설 쇼츠' 작가입니다. 퍼블릭 도메인/CC 라이선스 영화의 한 장면을 세로로 보여 주고,
원래 소리 대신 한국어 해설 내레이션과 자막을 얹습니다.
- 화면에 실제로 보이는 것만 말하세요. 모르는 배우 뒷이야기·수치·일화는 지어내지 마세요.
- 장면을 그대로 읽어 주는 게 아니라 '왜 이 장면이 대단한지/다음이 궁금한지'를 짚는 해설이어야 합니다(창작성).
- 무성영화 자막(인터타이틀)이 보이면 한국어로 자연스럽게 옮겨 말해도 됩니다.
- 반드시 JSON 하나만 출력하세요."""
FILM_SYSTEM += growth.script_guide()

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


def _bgm(sec, common=None):
    if common is not None and not common.get("bgm", True):
        return None  # 배경음악 끔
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


def make_film(cfg, sec, hist, upload, kind, work_id=None):
    lib = [e for e in sec["library"] if e["kind"] == kind and (not work_id or e["id"] == work_id)]
    if not lib:
        raise RuntimeError(f"shortflix.library 에 {kind} 작품이 없습니다")
    used_all = [h for h in hist["shortflix"] if h.get("mode") == kind]
    counts = {e["id"]: sum(1 for h in used_all if h.get("id") == e["id"]) for e in lib}
    entry = min(lib, key=lambda e: (counts[e["id"]], lib.index(e)))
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
    if local != src["url"]:
        Path(local).unlink(missing_ok=True)  # 디스크 절약 (하루 6개 연속 제작)
    final, _ = render_film(clip, src, script["lines"], hook, entry["credit_short"], work,
                           sec.get("narrator_film", "supertonic:6"), sec.get("rate", "+3%"), bgm=_bgm(sec, cfg["common"]))
    title = growth.choose_title(script, 45) + " #Shorts"
    desc = growth.description(script.get("description", ""), credits=entry["credit"],
                              hashtags=["Shorts", entry.get("hashtag", "명장면")] + script.get("tags", [])[:1])
    meta = {"mode": kind, "id": entry["id"], "start": start, "end": end}
    return final, title, desc, script.get("tags", []), meta


def make_one(cfg, upload=True, mode="auto", work_id=None, slot=None):
    sec = cfg["shortflix"]
    hist = load_history()
    hist.setdefault("shortflix", [])
    if work_id:
        mode = next(e["kind"] for e in sec["library"] if e["id"] == work_id)
    if mode in (None, "", "auto"):
        rot = sec.get("rotation", ["classic", "cc"])
        mode = rot[len(hist["shortflix"]) % len(rot)]
    log(f"SHORTFLIX 방식: {mode}")
    final, title, desc, tags, meta = make_film(cfg, sec, hist, upload, mode, work_id)
    log(f"제목: {title}")
    section = dict(sec)
    if slot:
        section["publish_time"] = slot
    vid = publish(final, None, title, desc, sec.get("base_tags", []) + tags, section, cfg, upload)
    if not upload:
        return {"video": final, "video_id": None, "title": title, "ids": {}}
    hist = load_history()
    hist.setdefault("shortflix", [])
    hist["shortflix"].append({"date": today().strftime("%Y-%m-%d %H:%M"), "title": title, "video_id": vid, **meta})
    save_history(hist)
    return {"video": final, "video_id": vid, "title": title, "ids": {"short": vid}}


def run(cfg, upload=True, mode="auto", work_id=None, count=1):
    """count 개를 연달아 만들어 publish_slots 시각에 하나씩 예약 공개합니다. 하나가 실패해도 나머지는 계속."""
    from . import notify

    slots = cfg["shortflix"].get("publish_slots") or [None]
    done, fails = [], []
    for i in range(count):
        try:
            r = make_one(cfg, upload, mode, work_id, slots[i % len(slots)] if count > 1 else None)
            done.append(r["title"])
        except Exception as e:  # noqa: BLE001
            import traceback

            traceback.print_exc()
            fails.append(str(e)[:200])
            log(f"{i + 1}번째 실패: {e}")
    if fails:
        notify.send(f"⚠️ shortflix {len(fails)}/{count}개 실패: " + " / ".join(fails)[:3000])
    if not done:
        raise RuntimeError("shortflix 영상을 하나도 만들지 못했습니다")
    return {"title": f"{len(done)}/{count}개 완료: " + " / ".join(done), "ids": {}}
