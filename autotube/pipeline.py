"""두 채널 공통 제작 흐름: 장면 목록 → 내레이션 → 렌더 → 완성본 → 썸네일 → 업로드 → 기록."""
from datetime import datetime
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


SHORTS = {"width": 1080, "height": 1920, "lead": 0.12, "gap": 0.18, "tail": 0.35}


def build_video(segments, work: Path, cfg: dict, style: str, voice: str, rate: str, bgm_dir=None,
                fmt="long", name="final"):
    """segments: [{sentences, media, overlay?, dim?}] → 완성 mp4 경로. fmt="short" 이면 세로 쇼츠."""
    common = dict(cfg["common"])
    if fmt == "short":
        common.update(SHORTS)
    scene_files = []
    for i, seg in enumerate(segments):
        log(f"장면 {i + 1}/{len(segments)} 제작 중")
        lines = editor.narrate(seg["sentences"], voice, rate, work, f"{name}_seg{i:02d}")
        out, _ = editor.render_scene(seg["media"], lines, work / f"{name}_scene_{i:02d}.mp4", work, common,
                                     style, overlay_png=seg.get("overlay"), dim=seg.get("dim", 0.0))
        scene_files.append(out)
    final = work / f"{name}.mp4"
    editor.concat_and_finish(scene_files, final, work, common, bgm_dir, tag=name)
    return str(final)


def make_thumbnail(media: dict, text: str, badge: str, work: Path, style: str):
    if media["kind"] == "video":
        frame = graphics.extract_frame(media["path"], 1.5, work / "thumb_frame.jpg")
    else:
        frame = media["path"]
    return graphics.thumbnail(frame, text, badge, work / "thumbnail.jpg", style)


def publish(final, thumb, title, description, tags, section_cfg, cfg, upload: bool):
    """thumb=None 이면 썸네일 생략(쇼츠)."""
    if not upload:
        log("업로드 생략(--no-upload/오프라인). 결과물: " + final)
        return None
    vid = uploader.upload(final, thumb, title, description, tags, section_cfg["category_id"],
                          section_cfg["made_for_kids"], cfg["common"]["privacy"], section_cfg.get("channel"))
    notify.send(f"✅ 업로드 완료 ({cfg['common']['privacy']})\n{title}\nhttps://youtu.be/{vid}\n"
                f"Studio: https://studio.youtube.com/video/{vid}/edit")
    return vid
