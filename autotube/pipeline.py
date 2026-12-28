"""두 채널 공통 제작 흐름: 장면 목록 → 내레이션 → 렌더 → 완성본 → 썸네일 → 업로드 → 기록."""
from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

from . import editor, graphics, notify, uploader
from .common import ROOT, is_offline, log, read_json, write_json

HISTORY = ROOT / "state" / "history.json"
KST = ZoneInfo("Asia/Seoul")


def today():
    return datetime.now(KST)


def workdir(kind):
    d = ROOT / "output" / f"{kind}-{today():%Y%m%d-%H%M}"
    d.mkdir(parents=True, exist_ok=True)
    return d


def load_history():
    h = read_json(HISTORY, {})
    h.setdefault("kids", [])
    h.setdefault("news", [])
    h.setdefault("pexels_used", [])
    return h


def save_history(h):
    if is_offline():
        return
    h["pexels_used"] = h["pexels_used"][-500:]
    h["kids"] = h["kids"][-400:]
    h["news"] = h["news"][-400:]
    write_json(HISTORY, h)


TIMINGS = {}  # name → 장면별 길이(초)
SHORTS = {"width": 1080, "height": 1920, "lead": 0.12, "gap": 0.28, "tail": 0.3}


def build_video(segments, work: Path, cfg: dict, style: str, voice: str, rate: str, bgm_dir=None,
                fmt="long", name="final"):
    """segments: [{sentences, media, overlay?, dim?}] → 완성 mp4 경로. fmt="short" 이면 세로 쇼츠."""
    common = dict(cfg["common"])
    if fmt == "short":
        common.update(SHORTS)
    scene_files, durations = [], []
    for i, seg in enumerate(segments):
        log(f"장면 {i + 1}/{len(segments)} 제작 중")
        lines = editor.narrate(seg["sentences"], voice, rate, work, f"{name}_seg{i:02d}", trim=fmt == "short")
        out, dur = editor.render_scene(seg["media"], lines, work / f"{name}_scene_{i:02d}.mp4", work, common,
                                       style, overlay_png=seg.get("overlay"), dim=seg.get("dim", 0.0))
        scene_files.append(out)
        durations.append(dur)
    TIMINGS[name] = durations  # 챕터 만들 때 사용
    final = work / f"{name}.mp4"
    editor.concat_and_finish(scene_files, final, work, common, bgm_dir, tag=name)
    return str(final)


def make_thumbnail(media: dict, text: str, badge: str, work: Path, style: str):
    if media["kind"] == "video":
        frame = graphics.extract_frame(media["path"], 1.5, work / "thumb_frame.jpg")
    else:
        frame = media["path"]
    return graphics.thumbnail(frame, text, badge, work / "thumbnail.jpg", style)


def next_publish_time(cfg, section_cfg=None):
    """config common.publish_time(예: "09:00", 한국 시간) 기준 다음 공개 시각(UTC 문자열).
    섹션에 publish_time 이 있으면 그 값(빈 값이면 예약 없이 바로 적용). 1시간 이내면 다음 날로."""
    section_cfg = section_cfg or {}
    t = section_cfg["publish_time"] if "publish_time" in section_cfg else cfg["common"].get("publish_time")
    if not t:
        return None, None
    now = today()
    if "-" in str(t):  # 날짜까지 지정된 예약
        cand = datetime.strptime(str(t), "%Y-%m-%d %H:%M").replace(tzinfo=now.tzinfo)
        lead = now + timedelta(hours=float(cfg["common"].get("publish_min_lead_hours", 1)))
        if cand < lead:
            cand = lead.replace(second=0, microsecond=0)
        return cand.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), cand
    hh, mm = (int(x) for x in str(t).split(":"))
    cand = now.replace(hour=hh, minute=mm, second=0, microsecond=0)
    if cand < now + timedelta(hours=float(cfg["common"].get("publish_min_lead_hours", 1))):
        cand += timedelta(days=1)
    return cand.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), cand


def publish(final, thumb, title, description, tags, section_cfg, cfg, upload: bool):
    """thumb=None 이면 썸네일 생략(쇼츠)."""
    if not upload:
        log("업로드 생략(--no-upload/오프라인). 결과물: " + final)
        log(f"제목: {title}\n----- 설명란 -----\n{description}\n------------------")
        import json as _json

        meta_p = Path(final).parent / "meta.json"
        meta = _json.loads(meta_p.read_text(encoding="utf-8")) if meta_p.exists() else []
        meta.append({"file": Path(final).name, "thumb": Path(thumb).name if thumb else None, "title": title,
                     "description": description, "tags": tags, "category": section_cfg.get("category_id"),
                     "channel": section_cfg.get("channel"), "made_for_kids": section_cfg.get("made_for_kids", False),
                     "privacy": section_cfg.get("privacy", cfg["common"]["privacy"])})
        meta_p.write_text(_json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
        return None
    publish_at, local = next_publish_time(cfg, section_cfg)
    privacy = section_cfg.get("privacy", cfg["common"]["privacy"])
    vid = uploader.upload(final, thumb, title, description, tags, section_cfg["category_id"],
                          section_cfg["made_for_kids"], privacy, section_cfg.get("channel"),
                          publish_at=publish_at)
    when = f"{local:%m월 %d일 %H:%M} 공개 예약" if local else privacy
    log(f"공개 설정: {when}")
    notify.send(f"✅ 업로드 완료 ({when})\n{title}\nhttps://youtu.be/{vid}\n"
                f"Studio: https://studio.youtube.com/video/{vid}/edit")
    return vid
