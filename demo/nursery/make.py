"""토토와 친구들 — 롱폼 3편 + 쇼츠 3편 제작.  python make.py [long|short] [cleanup|brush|share]"""
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent.parent))

from render import Ctx, intro_segment, render, song_segment, talk_segment  # noqa: E402
from autotube import graphics  # noqa: E402

ROOT = HERE.parent.parent
OUT = ROOT / "output" / "nursery"
BGM = str(ROOT / "assets" / "bgm" / "kids" / "kids_ukulele_2.mp3")
G = 880  # 롱폼 바닥선


def c(name, x, ground=G, scale=1.0, **kw):
    return dict(name=name, x=x, ground=ground, scale=scale, **kw)


# ── 롱폼 ──
def long_cleanup(ctx):
    two = [c("toto", 700, phase=0), c("momo", 1220, phase=1.5)]
    return [
        intro_segment(ctx, "bed_messy", two, "정리 정리 노래"),
        talk_segment(ctx, "bed_messy", [c("toto", 900)], [
            (None, "안녕, 친구들! 오늘도 토토랑 같이 놀아요."),
            (None, "그런데 토토 방이 장난감으로 잔뜩 어질러져 있네요."),
            ("toto", "어? 내 공룡 인형이 어디 갔지?")], bgm_path=BGM),
        talk_segment(ctx, "bed_messy", two, [
            (None, "그때 모모가 놀러 왔어요."),
            ("momo", "토토야, 같이 정리하면 금방 찾을 수 있어!"),
            ("momo", "정리 노래를 부르면서 해 보자!"),
            (None, "다 같이 불러 볼까요? 하나, 둘, 셋!")], bgm_path=BGM),
        song_segment(ctx, "bed_messy", two, "cleanup", [0]),
        song_segment(ctx, "bed_clean", two, "cleanup", [1], count_in=False),
        talk_segment(ctx, "bed_clean", [c("toto", 700, hold="dino", pose="hold"), c("momo", 1220)], [
            (None, "와! 방이 반짝반짝 깨끗해졌어요."),
            ("toto", "찾았다! 공룡 인형이 침대 밑에 있었어!"),
            (None, "놀고 난 다음에는 장난감을 제자리에! 우리 약속해요."),
            (None, "한 번 더 신나게 불러 볼까요?")], bgm_path=BGM),
        song_segment(ctx, "bed_clean", two, "cleanup", [0, 1]),
        talk_segment(ctx, "bed_clean", two, [
            (None, "오늘도 함께해 줘서 고마워요. 다음에 또 만나요, 안녕!")], bgm_path=BGM),
    ]


def long_brush(ctx):
    two = [c("toto", 660, phase=0), c("bori", 1240, phase=1.5)]
    honey = [("honey", 1530, G - 10, 0.9)]
    return [
        intro_segment(ctx, "bath", two, "치카치카 양치 노래"),
        talk_segment(ctx, "bath", two, [
            (None, "안녕, 친구들! 오늘은 보리가 꿀을 아주 맛있게 먹었대요."),
            ("bori", "냠냠, 꿀은 정말 맛있어!"),
            ("bori", "그런데 이가 끈적끈적해.")], props=honey, bgm_path=BGM),
        talk_segment(ctx, "bath", two, [
            ("toto", "단 걸 먹고 나면 이를 닦아야 해!"),
            ("toto", "우리 치카치카 노래 부르면서 같이 닦자."),
            (None, "칫솔을 들고, 다 같이 불러요!")], props=honey, bgm_path=BGM),
        song_segment(ctx, "bath", two, "brush", [0], style="brush"),
        talk_segment(ctx, "bath", two, [
            (None, "이는 아침에 일어나서, 그리고 자기 전에 꼭 닦아요."),
            (None, "두 번째 노래도 불러 볼까요?")], bgm_path=BGM),
        song_segment(ctx, "bath", two, "brush", [1], style="brush"),
        talk_segment(ctx, "bath", two, [
            ("bori", "와, 내 이가 반짝반짝해!"),
            (None, "치카치카 이 닦기, 우리도 잊지 말아요."),
            (None, "마지막으로 신나게 춤추며 불러요!")], bgm_path=BGM),
        song_segment(ctx, "bath", two, "brush", [0]),
        talk_segment(ctx, "bath", two, [(None, "다음에 또 만나요, 안녕!")], bgm_path=BGM),
    ]


def long_share(ctx):
    cakes = [("red", 760, G - 5, 0.8), ("yellow", 850, G + 15, 0.8), ("blue", 1070, G + 15, 0.8), ("green", 1160, G - 5, 0.8)]
    three = [c("momo", 470, scale=0.95, phase=0.7), c("toto", 960, scale=0.95, phase=0), c("bori", 1450, scale=0.95, phase=1.5)]
    song_cakes = [("red", 715, G, 0.75), ("yellow", 1205, G, 0.75)]
    return [
        intro_segment(ctx, "picnic", three, "나눠 먹어요 노래"),
        talk_segment(ctx, "picnic", [c("toto", 960)], [
            (None, "안녕, 친구들! 오늘은 즐거운 소풍 날이에요."),
            (None, "토토가 알록달록 컵케이크를 네 개 가져왔어요."),
            (None, "빨간색, 노란색, 파란색, 초록색! 같이 말해 볼까요?")], props=cakes, bgm_path=BGM),
        talk_segment(ctx, "picnic", three, [
            (None, "그때 모모와 보리가 다가왔어요."),
            ("momo", "와, 정말 맛있겠다!"),
            ("toto", "음... 혼자 다 먹을까?"),
            ("toto", "아니야! 같이 나눠 먹자!"),
            (None, "나눠 먹는 노래, 다 같이 불러요!")], props=cakes, bgm_path=BGM),
        song_segment(ctx, "picnic", three, "share", [0, 1, 2], props=song_cakes),
        talk_segment(ctx, "picnic", [c("momo", 470, scale=0.95, hold="red", pose="hold"), c("toto", 960, scale=0.95, hold="yellow", pose="hold"),
                                     c("bori", 1450, scale=0.95, hold="blue", pose="hold")], [
            ("momo", "고마워, 토토야!"),
            ("bori", "나눠 먹으니까 더 맛있어!"),
            (None, "친구와 나누면 기쁨도 두 배가 돼요."),
            (None, "한 번 더 불러 볼까요?")], bgm_path=BGM),
        song_segment(ctx, "picnic", three, "share", [0, 2], props=song_cakes),
        talk_segment(ctx, "picnic", three, [(None, "다음에 또 만나요, 안녕!")], bgm_path=BGM),
    ]


# ── 쇼츠 (세로) ──
VG = 1390


def vc(name, x, scale=1.25, **kw):
    return dict(name=name, x=x, ground=VG, scale=scale, **kw)


def short_cleanup(ctx):
    two = [vc("toto", 300), vc("momo", 790, phase=1.5)]
    ov = Image_open(graphics.shorts_title_png("다 같이 정리 노래", ctx.out / "st_cleanup.png", 1080, 1920, "kids"))
    return [
        talk_segment(ctx, ("bed_messy", 900, "#CDEBFF", "#D9AE7E"), two,
                     [(None, "토토랑 정리 노래 불러요!")], overlay=ov),
        song_segment(ctx, ("bed_messy", 900, "#CDEBFF", "#D9AE7E"), two, "cleanup", [0], overlay=ov),
        song_segment(ctx, ("bed_clean", 900, "#CDEBFF", "#D9AE7E"), two, "cleanup", [1], count_in=False, overlay=ov),
        talk_segment(ctx, ("bed_clean", 900, "#CDEBFF", "#D9AE7E"), two, [(None, "와, 깨끗해졌다!")], overlay=ov),
    ]


def short_brush(ctx):
    two = [vc("toto", 290), vc("bori", 795, phase=1.5)]
    ov = Image_open(graphics.shorts_title_png("치카치카 양치 노래", ctx.out / "st_brush.png", 1080, 1920, "kids"))
    bg = ("bath", 960, "#EAFBF8", "#B8E0D2")
    return [
        talk_segment(ctx, bg, two, [(None, "치카치카, 같이 이 닦아요!")], overlay=ov),
        song_segment(ctx, bg, two, "brush", [0], style="brush", overlay=ov),
        talk_segment(ctx, bg, two, [(None, "아침저녁으로 꼭 닦아요!")], overlay=ov),
    ]


def short_share(ctx):
    three = [vc("momo", 190, 0.98), vc("toto", 540, 0.98), vc("bori", 890, 0.98, phase=1.5)]
    ov = Image_open(graphics.shorts_title_png("나눠 먹어요 노래", ctx.out / "st_share.png", 1080, 1920, "kids"))
    bg = ("picnic", 960, "#7CC8F0", "#7BD389")
    return [
        talk_segment(ctx, bg, three, [(None, "컵케이크를 나눠 먹어요!")], overlay=ov),
        song_segment(ctx, bg, three, "share", [0, 1, 2], overlay=ov),
        talk_segment(ctx, bg, three, [(None, "나누면 기쁨이 두 배!")], overlay=ov),
    ]


def Image_open(p):
    from PIL import Image
    return Image.open(p).convert("RGBA")


LONGS = {"cleanup": (long_cleanup, "정리 정리 노래", "정리 정리!"),
         "brush": (long_brush, "치카치카 양치 노래", "치카치카 양치!"),
         "share": (long_share, "나눠 먹어요 노래", "나눠 먹어요!")}
SHORTS = {"cleanup": short_cleanup, "brush": short_brush, "share": short_share}


def thumb(video, t, text, out):
    frame = Path(out).with_suffix(".frame.jpg")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", str(t), "-i", str(video), "-frames:v", "1", str(frame)],
                   check=True)
    return graphics.thumbnail(str(frame), text, "토토와 친구들", out, "kids")


if __name__ == "__main__":
    kind = sys.argv[1] if len(sys.argv) > 1 else "long"
    keys = sys.argv[2:] or ["cleanup", "brush", "share"]
    for k in keys:
        if kind == "long":
            fn, title, ttext = LONGS[k]
            ctx = Ctx(OUT / f"long_{k}", 1920, 1080)
            segs = fn(ctx)
            out, dur = render(ctx, segs, f"long_{k}")
            song_t = sum(s["dur"] for s in segs[:3]) + 8
            thumb(out, song_t, ttext, ctx.out / f"long_{k}_thumb.jpg")
        else:
            ctx = Ctx(OUT / f"short_{k}", 1080, 1920)
            segs = SHORTS[k](ctx)
            out, dur = render(ctx, segs, f"short_{k}")
        print(f"{kind} {k}: {out} ({dur:.1f}s)", flush=True)
