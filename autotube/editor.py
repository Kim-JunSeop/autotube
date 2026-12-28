"""ffmpeg 기반 자동 편집: 장면 렌더 → 이어붙이기 → BGM/음량 정리."""
import random
from pathlib import Path

from .common import ROOT, log, probe_duration, run
from .graphics import subtitle_png
from .tts import synthesize

LEAD = 0.35   # 장면 시작 전 여백(초)
GAP = 0.35    # 문장 사이 쉼
TAIL = 0.6    # 장면 끝 여백

ENC = ["-c:v", "libx264", "-preset", "veryfast", "-crf", "21", "-pix_fmt", "yuv420p",
       "-c:a", "aac", "-b:a", "192k", "-ar", "44100", "-ac", "2"]


def trim_silence(path, keep=0.06):
    """음성 파일 앞뒤의 빈 소리를 잘라 냅니다 (문장 사이 쉼은 GAP 으로만 조절). 말 중간 쉼표는 그대로."""
    path = Path(path)
    tmp = path.with_name(path.stem + "_t" + path.suffix)
    one = f"silenceremove=start_periods=1:start_threshold=-42dB:start_silence={keep}"
    run(["ffmpeg", "-i", str(path), "-af", f"{one},areverse,{one},areverse", "-b:a", "192k", str(tmp)])
    if probe_duration(tmp) > 0.3:
        tmp.replace(path)


def narrate(sentences, voice, rate, work: Path, prefix: str, trim=False):
    """문장마다 음성 파일을 만들고 (문장, 음성경로, 길이) 리스트 반환."""
    out = []
    for i, text in enumerate(sentences):
        p = work / f"{prefix}_s{i:02d}.mp3"
        synthesize(text, voice, rate, p)
        if trim:
            trim_silence(p)
        out.append((text, str(p), probe_duration(p)))
    return out


def render_scene(media: dict, lines, out_path, work: Path, cfg_common: dict, style: str,
                 overlay_png=None, dim=0.0):
    """배경(영상/사진) + 문장별 자막 + 내레이션 → 장면 mp4."""
    W, H, FPS = cfg_common["width"], cfg_common["height"], cfg_common["fps"]
    out_path = str(out_path)

    lead = cfg_common.get("lead", LEAD)
    gap = cfg_common.get("gap", GAP)
    tail = cfg_common.get("tail", TAIL)
    # 타임라인 계산
    t, timeline = lead, []
    for text, audio, dur in lines:
        timeline.append((text, audio, t, t + dur))
        t += dur + gap
    total = t - gap + tail

    inputs, filters = [], []
    if media["kind"] == "video":
        inputs += ["-stream_loop", "-1", "-i", media["path"]]
        filters.append(f"[0:v]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},"
                       f"setsar=1,fps={FPS},format=yuv420p[bg0]")
    else:  # 사진: 천천히 가로 패닝(켄 번스 느낌)
        z = media.get("zoom", 1.18)  # 타이틀 카드는 1.03 정도로 살짝만
        BW, BH = int(W * z) // 2 * 2, int(H * z) // 2 * 2
        direction = random.choice(["(iw-ow)*t/{T}", "(iw-ow)*(1-t/{T})"]).format(T=f"{total:.2f}")
        inputs += ["-loop", "1", "-framerate", str(FPS), "-i", media["path"]]
        filters.append(f"[0:v]scale={BW}:{BH}:force_original_aspect_ratio=increase,crop={BW}:{BH},"
                       f"crop={W}:{H}:x='{direction}':y='(ih-oh)/2',setsar=1,fps={FPS},format=yuv420p[bg0]")
    cur = "bg0"
    if dim > 0:
        filters.append(f"[{cur}]drawbox=x=0:y=0:w=iw:h=ih:color=black@{dim}:t=fill[dim]")
        cur = "dim"

    idx = 1
    # 음성 입력
    a_labels = []
    for i, (_, audio, _, _) in enumerate(timeline):
        inputs += ["-i", audio]
        pad = gap if i < len(timeline) - 1 else tail
        filters.append(f"[{idx}:a]aresample=44100,aformat=sample_fmts=fltp:channel_layouts=stereo,"
                       f"apad=pad_dur={pad}[a{i}]")
        a_labels.append(f"[a{i}]")
        idx += 1
    lead_ms = int(lead * 1000)
    filters.append("".join(a_labels) + f"concat=n={len(a_labels)}:v=0:a=1,"
                   f"adelay={lead_ms}|{lead_ms},atrim=0:{total:.3f}[aout]")

    # 상단 오버레이(뉴스 헤드라인 등)
    if overlay_png:
        inputs += ["-i", overlay_png]
        filters.append(f"[{cur}][{idx}:v]overlay=0:0[ov]")
        cur, idx = "ov", idx + 1

    # 문장별 자막
    for i, (text, _, start, end) in enumerate(timeline):
        png = work / f"{Path(out_path).stem}_sub{i:02d}.png"
        subtitle_png(text, png, W, H, style)
        inputs += ["-i", str(png)]
        nxt = f"v{i}"
        filters.append(f"[{cur}][{idx}:v]overlay=0:0:enable='between(t,{start:.3f},{end + gap * 0.9:.3f})'[{nxt}]")
        cur, idx = nxt, idx + 1

    run(["ffmpeg", *inputs, "-filter_complex", ";".join(filters),
         "-map", f"[{cur}]", "-map", "[aout]", "-t", f"{total:.3f}", "-r", str(FPS), *ENC, out_path])
    return out_path, total


def concat_and_finish(scene_files, out_path, work: Path, cfg_common: dict, bgm_dir=None, tag="final"):
    """장면 이어붙이기 → BGM 깔기 → 음량 표준화(-14 LUFS)."""
    lst = work / f"{tag}_concat.txt"
    lst.write_text("".join(f"file '{Path(p).resolve()}'\n" for p in scene_files), encoding="utf-8")
    joined = work / f"{tag}_joined.mp4"
    run(["ffmpeg", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", joined])
    total = probe_duration(joined)

    bgm_dir = ROOT / (bgm_dir or cfg_common.get("bgm_dir", "assets/bgm"))
    tracks = sorted(p for ext in ("mp3", "m4a", "wav") for p in bgm_dir.rglob(f"*.{ext}"))
    if not cfg_common.get("bgm", True):
        tracks = []  # 배경음악 끔
    fade_st = max(0.0, total - 3)
    if tracks:
        bgm = random.choice(tracks)
        log(f"BGM: {bgm.name}")
        vol = cfg_common.get("bgm_volume", 0.1)
        fc = (f"[1:a]volume={vol},afade=t=in:d=2,afade=t=out:st={fade_st:.2f}:d=3[b];"
              f"[0:a][b]amix=inputs=2:duration=first:dropout_transition=0,volume=2,"
              f"loudnorm=I=-14:TP=-1.5:LRA=11[a]")
        run(["ffmpeg", "-i", joined, "-stream_loop", "-1", "-i", bgm, "-filter_complex", fc,
             "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
             "-ar", "44100", "-t", f"{total:.3f}", "-movflags", "+faststart", out_path])
    else:
        run(["ffmpeg", "-i", joined, "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-c:v", "copy",
             "-c:a", "aac", "-b:a", "192k", "-ar", "44100", "-movflags", "+faststart", out_path])
    log(f"완성 영상: {out_path} ({probe_duration(out_path):.1f}초)")
    return str(out_path)
