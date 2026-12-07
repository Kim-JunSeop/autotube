"""데모: 키즈 영상 '기린의 비밀' — 오리지널 일러스트 + 오프라인 음성 + 자동 편집."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import kids_art as A  # noqa: E402
from autotube.common import load_config, log, run  # noqa: E402
from autotube.pipeline import build_video, make_thumbnail  # noqa: E402

TITLE = "기린은 왜 목이 길까? 🦒 키다리 친구 기린의 비밀"
OUT = Path(__file__).resolve().parent.parent / "output" / "demo-kids"
OUT.mkdir(parents=True, exist_ok=True)


def body(svg_text):
    return svg_text[svg_text.index("</defs>") + 7:svg_text.rindex("</svg>")]


def animate(name, bg_svg, fg_svg, fg_alt_svg=None, bounce_svg=None, cloud=True, sway=True, dur=30):
    """정지 레이어들을 겹쳐 30초짜리 움직이는 배경 클립을 만듭니다."""
    bg = A.to_png(bg_svg, OUT / f"{name}_bg.png")
    layers = [("-loop", "1", "-i", bg)]
    if cloud:
        layers.append(("-loop", "1", "-i", A.to_png(A.clouds(), OUT / "clouds.png")))
    fgp = A.to_png(fg_svg, OUT / f"{name}_fg.png")
    layers.append(("-loop", "1", "-i", fgp))
    if fg_alt_svg:
        layers.append(("-loop", "1", "-i", A.to_png(fg_alt_svg, OUT / f"{name}_fg2.png")))
    if bounce_svg:
        layers.append(("-loop", "1", "-i", A.to_png(bounce_svg, OUT / f"{name}_bounce.png")))
    args = [a for l in layers for a in l]

    f, i, cur = [], 1, "0:v"
    if cloud:
        f.append(f"[{cur}][{i}:v]overlay=x='40*sin(2*PI*t/14)':y='6*sin(2*PI*t/9)'[c]")
        cur, i = "c", i + 1
    yexpr = "'3*sin(2*PI*t/3.2)'" if sway else "0"
    f.append(f"[{cur}][{i}:v]overlay=x='4*sin(2*PI*t/4)':y={yexpr}[g]")
    cur, i = "g", i + 1
    if fg_alt_svg:   # 혀 내밀기 등 두 장면 번갈아
        f.append(f"[{cur}][{i}:v]overlay=x='4*sin(2*PI*t/4)':y={yexpr}:enable='lt(mod(t,2.6),1.3)'[g2]")
        cur, i = "g2", i + 1
    if bounce_svg:   # 통통 튀는 물음표 등
        f.append(f"[{cur}][{i}:v]overlay=x=0:y='-22*abs(sin(2*PI*t/1.6))'[b]")
        cur, i = "b", i + 1
    out = OUT / f"{name}.mp4"
    run(["ffmpeg", *args, "-filter_complex", ";".join(f) + f";[{cur}]format=yuv420p[v]", "-map", "[v]",
         "-t", str(dur), "-r", "30", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", out])
    return {"kind": "video", "path": str(out)}


def panel(x, y, w, h, lines, sizes, colors, bg="#FFFFFF"):
    s = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="40" fill="{bg}" opacity="0.94"/>'
    total = sum(sz * 1.3 for sz in sizes)
    ty = y + (h - total) / 2
    for line, sz, col in zip(lines, sizes, colors):
        ty += sz * 1.12
        s += (f'<text x="{x + w / 2}" y="{ty}" font-family="{A.FONT}" font-weight="900" font-size="{sz}" '
              f'text-anchor="middle" fill="{col}">{line}</text>')
        ty += sz * 0.18
    return s


def build_scenes():
    G = A.GROUND
    sc = []

    # 0. 인트로
    fg = A.giraffe(520, G, 0.95, neck=14, seed=3) + panel(
        980, 250, 820, 400, ["키다리 친구", "기린의 비밀"], [96, 110], ["#E4572E", "#2B2B2B"])
    sc.append(("intro", animate("s0", A.savanna(trees=False), A.fg(fg)),
               ["안녕하세요, 친구들!",
                "오늘은 동물 친구 중에서 키가 제일 큰 기린을 만나 볼 거예요.",
                "기린의 신기한 비밀, 함께 알아볼까요?"]))

    # 1. 키
    stack = "".join(A.person(1180, G - k * 252, 250, c) for k, c in enumerate(["#3A86FF", "#06D6A0", "#EF476F"]))
    bar = (f'<line x1="1450" y1="{G}" x2="1450" y2="140" stroke="#2B2B2B" stroke-width="8" stroke-linecap="round"/>'
           f'<line x1="1425" y1="140" x2="1475" y2="140" stroke="#2B2B2B" stroke-width="8"/>'
           f'<line x1="1425" y1="{G}" x2="1475" y2="{G}" stroke="#2B2B2B" stroke-width="8"/>'
           + A.label(1600, 540, "약 5m", 64, "#E4572E") + A.label(1180, 120, "아빠 키 × 3", 48, "#2B2B2B"))
    sc.append(("tall", animate("s1", A.savanna(trees=False), A.fg(A.giraffe(720, G, 1.0, neck=10, seed=4) + stack + bar)),
               ["기린은 세상에서 키가 가장 큰 동물이에요.",
                "다 자란 기린은 키가 5미터쯤 돼요.",
                "아빠 키를 세 번 쌓은 것만큼 크답니다!"]))

    # 2. 먹기
    g_eat = lambda t: A.giraffe(700, G, 0.95, neck=20, head=-12, tongue=t, seed=6)  # noqa: E731
    tree = A.acacia(1250, G + 5, 2.2)
    sc.append(("eat", animate("s2", A.savanna(trees=False), A.fg(tree + g_eat(False)), A.fg(tree + g_eat(True))),
               ["기린은 높은 나무에 달린 잎을 좋아해요.",
                "긴 목 덕분에 다른 동물이 닿지 않는 높은 잎도 먹을 수 있어요.",
                "아카시아 나뭇잎은 기린이 제일 좋아하는 먹이예요."]))

    # 3. 혀 (클로즈업)
    branch = ('<path d="M 1920 40 C 1650 90 1400 170 1130 250" stroke="#6B4423" stroke-width="22" fill="none" stroke-linecap="round"/>'
              + "".join(f'<ellipse cx="{x}" cy="{y}" rx="46" ry="20" fill="#7DB043" transform="rotate({r},{x},{y})"/>'
                        for x, y, r in [(1120, 270, -30), (1190, 300, 20), (1260, 200, -40), (1330, 250, 25),
                                        (1450, 150, -20), (1520, 200, 30), (1650, 110, -35), (1750, 140, 25)]))
    g_t = lambda t: A.giraffe(420, 1950, 2.3, neck=8, head=-14, tongue=t, seed=7, uid="gt")  # noqa: E731
    sc.append(("tongue", animate("s3", A.savanna(trees=False), A.fg(branch + g_t(False)), A.fg(branch + g_t(True))),
               ["기린의 혀를 본 적 있나요?",
                "기린의 혀는 아주 길어서 50센티미터 가까이 된대요.",
                "색깔은 짙은 보라색이랍니다."]))

    # 4. 퀴즈 문제
    q_card = panel(560, 200, 1100, 430, ["퀴즈!", "기린의 목뼈는", "몇 개일까요?"], [70, 84, 84],
                   ["#E4572E", "#2B2B2B", "#2B2B2B"])
    qmark = (f'<text x="1760" y="420" font-family="{A.FONT}" font-weight="900" font-size="220" fill="#FFFFFF" '
             f'stroke="#2B2B2B" stroke-width="8" text-anchor="middle">?</text>')
    sc.append(("quiz", animate("s4", A.quiz_bg(), A.fg(A.giraffe(300, G + 60, 0.75, neck=-6, head=10, seed=8) + q_card),
                               bounce_svg=A.fg(qmark), cloud=False),
               ["자, 여기서 퀴즈!",
                "기린의 긴 목에는 뼈가 몇 개 있을까요?",
                "하나, 둘, 셋... 잠깐 생각해 볼까요?"]))

    # 5. 퀴즈 정답
    ans = A.label(1430, 330, "정답: 7개!", 88, "#FFFFFF", "#E4572E") + A.label(1430, 470, "사람 목뼈도 7개", 52, "#2B2B2B")
    sc.append(("answer", animate("s5", A.savanna(trees=False), A.fg(A.giraffe(700, G, 1.05, neck=6, bones=True, seed=9) + ans)),
               ["정답은 바로 일곱 개예요!",
                "사람의 목뼈도 일곱 개니까, 개수는 우리랑 똑같아요.",
                "대신 기린은 뼈 하나하나가 아주 길답니다."]))

    # 6. 무늬
    two = A.giraffe(600, G, 0.9, neck=18, seed=11, uid="ga") + A.giraffe(1340, G, 0.9, neck=18, seed=23, flip=True, uid="gb")
    sc.append(("spots", animate("s6", A.savanna(trees=False), A.fg(two)),
               ["기린 몸에는 멋진 무늬가 있어요.",
                "이 무늬는 기린마다 모두 달라요.",
                "우리 손가락 지문처럼 말이에요!"]))

    # 7. 물 마시기
    sc.append(("drink", animate("s7", A.savanna(trees=False, water=True),
                                A.fg(A.giraffe(640, G, 0.95, pose="spread", neck=130, head=-40, seed=12)), sway=False),
               ["키가 큰 기린은 물 마시기가 조금 힘들어요.",
                "앞다리를 양옆으로 쫙 벌리고 고개를 숙여야 하거든요.",
                "그래서 나뭇잎에 든 물기로 목을 축이기도 해요."]))

    # 8. 아기 기린
    heart = ('<path d="M 1010 470 c -30 -40 -90 -10 -60 40 l 60 60 l 60 -60 c 30 -50 -30 -80 -60 -40 z" fill="#EF476F"/>')
    fam = A.acacia(1680, G + 5, 0.9) + A.giraffe(620, G, 0.95, neck=28, head=22, seed=13, uid="gm") + A.giraffe(1150, G, 0.45, neck=10, seed=14, flip=True, uid="gk")
    sc.append(("baby", animate("s8", A.savanna(trees=False), A.fg(fam), bounce_svg=A.fg(heart)),
               ["아기 기린은 태어날 때부터 키가 커요.",
                "갓 태어난 아기 기린도 어른 사람 키만큼 크답니다.",
                "태어나서 한 시간쯤 지나면 일어서서 걸을 수 있어요."]))

    # 9. 아웃트로
    fg9 = (A.giraffe(470, G, 0.9, neck=14, seed=15, uid="go") + A.giraffe(820, G, 0.42, neck=8, seed=16, uid="gp")
           + panel(1040, 260, 760, 380, ["오늘도 함께해 줘서", "고마워요!"], [70, 96], ["#2B2B2B", "#E4572E"]))
    sc.append(("outro", animate("s9", A.savanna(trees=False), A.fg(fg9)),
               ["오늘은 키다리 친구 기린의 비밀을 알아봤어요.",
                "기린의 목뼈는 몇 개였는지 기억나나요?",
                "맞아요, 일곱 개! 다음에 또 만나요. 안녕!"]))
    return sc


def main():
    cfg = load_config()
    sec = cfg["kids"]
    scenes = build_scenes()
    log(f"장면 {len(scenes)}개 배경 완성")
    segments = [{"sentences": s, "media": m} for _, m, s in scenes]
    final = build_video(segments, OUT, cfg, "kids", sec["voice"], sec["rate"], sec.get("bgm_dir"))
    thumb_media = {"kind": "image", "path": str(OUT / "thumb_src.png")}
    run(["ffmpeg", "-y", "-i", scenes[5][1]["path"], "-ss", "1", "-frames:v", "1", thumb_media["path"]])
    make_thumbnail(thumb_media, "기린 목뼈는 몇 개?", "어린이 상식", OUT, "kids")
    log("완료: " + final)


if __name__ == "__main__":
    main()
