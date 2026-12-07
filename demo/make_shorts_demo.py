"""데모: 세로 쇼츠 2개 (키즈 '기린 혀는 무슨 색?', 해외뉴스 1분 요약)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import kids_art as A  # noqa: E402
import make_news_demo as N  # noqa: E402
from autotube import graphics  # noqa: E402
from autotube.common import load_config, log, run  # noqa: E402
from autotube.pipeline import build_video  # noqa: E402

VW, VH = 1080, 1920
OUT = Path(__file__).resolve().parent.parent / "output" / "demo-shorts"
OUT.mkdir(parents=True, exist_ok=True)


# ── 키즈: 가로 일러스트를 세로로 다시 그리기(벡터라 선명) ──
def vertical(svg_text, cx, top_fill=None):
    old = f'width="{A.W}" height="{A.H}" viewBox="0 0 {A.W} {A.H}"'
    svg_text = svg_text.replace(old, f'width="{VW}" height="{VH}" viewBox="{cx - 405} -360 810 1440"')
    if top_fill:  # 위로 넓어진 하늘 채우기
        i = svg_text.index("</defs>") + 7
        svg_text = svg_text[:i] + f'<rect x="-3000" y="-400" width="8000" height="402" fill="{top_fill}"/>' + svg_text[i:]
    return svg_text


def vpng(svg_text, out):
    src = Path(out).with_suffix(".svg")
    src.write_text(svg_text, encoding="utf-8")
    run(["rsvg-convert", "-w", VW, "-h", VH, "-o", out, src])
    return str(out)


def animate_k(name, cx, bg_svg, fg_svg, fg_alt=None, top="#7CC8F0", cloud=True, dur=20):
    ins = ["-loop", "1", "-i", vpng(vertical(bg_svg, cx, top), OUT / f"{name}_bg.png")]
    f, i, cur = [], 1, "0:v"
    if cloud:
        ins += ["-loop", "1", "-i", vpng(vertical(A.clouds(), cx), OUT / f"{name}_cl.png")]
        f.append(f"[{cur}][{i}:v]overlay=x='30*sin(2*PI*t/14)':y=0[c]")
        cur, i = "c", i + 1
    ins += ["-loop", "1", "-i", vpng(vertical(fg_svg, cx), OUT / f"{name}_fg.png")]
    f.append(f"[{cur}][{i}:v]overlay=x='4*sin(2*PI*t/4)':y='3*sin(2*PI*t/3.2)'[g]")
    cur, i = "g", i + 1
    if fg_alt:
        ins += ["-loop", "1", "-i", vpng(vertical(fg_alt, cx), OUT / f"{name}_fg2.png")]
        f.append(f"[{cur}][{i}:v]overlay=x='4*sin(2*PI*t/4)':y='3*sin(2*PI*t/3.2)':enable='lt(mod(t,2.2),1.1)'[g2]")
        cur, i = "g2", i + 1
    out = OUT / f"{name}.mp4"
    run(["ffmpeg", *ins, "-filter_complex", ";".join(f) + f";[{cur}]format=yuv420p[v]", "-map", "[v]",
         "-t", dur, "-r", 30, "-c:v", "libx264", "-preset", "veryfast", "-crf", 20, out])
    return {"kind": "video", "path": str(out)}


def kids_short(cfg):
    G = A.GROUND
    sec = cfg["kids"]
    title = graphics.shorts_title_png("기린 혀는 무슨 색?", OUT / "k_title.png", VW, VH, "kids")
    g_t = lambda t: A.giraffe(420, 1950, 2.3, neck=8, head=-14, tongue=t, seed=7, uid="gt")  # noqa: E731
    branch = ('<path d="M 1920 40 C 1650 90 1400 170 1130 250" stroke="#6B4423" stroke-width="22" fill="none" stroke-linecap="round"/>'
              + "".join(f'<ellipse cx="{x}" cy="{y}" rx="46" ry="20" fill="#7DB043" transform="rotate({r},{x},{y})"/>'
                        for x, y, r in [(1120, 270, -30), (1190, 300, 20), (1260, 200, -40), (1330, 250, 25)]))
    tree = A.acacia(1250, G + 5, 2.2)
    g_eat = lambda t: A.giraffe(700, G, 0.95, neck=20, head=-12, tongue=t, seed=6)  # noqa: E731
    segs = [
        (animate_k("k1", 560, A.savanna(trees=False), A.fg(A.giraffe(520, G, 0.95, neck=14, seed=3))),
         ["기린 혀는 무슨 색일까요?", "분홍색? 아니면 빨간색?"]),
        (animate_k("k2", 930, A.savanna(trees=False), A.fg(branch + g_t(False)), A.fg(branch + g_t(True))),
         ["정답은 짙은 보라색이에요!", "길이도 50센티미터 가까이 될 만큼 길어요."]),
        (animate_k("k3", 860, A.savanna(trees=False), A.fg(tree + g_eat(False)), A.fg(tree + g_eat(True))),
         ["이 긴 혀로 높은 나무의 잎을 감아서 먹는답니다."]),
        (animate_k("k4", 800, A.savanna(trees=False), A.fg(A.giraffe(700, G, 1.05, neck=6, bones=True, seed=9))),
         ["그럼 기린 목뼈는 몇 개일까요?", "정답은 일곱 개! 우리랑 똑같아요."]),
        (animate_k("k5", 640, A.savanna(trees=False),
                   A.fg(A.giraffe(470, G, 0.9, neck=14, seed=15, uid="go") + A.giraffe(820, G, 0.42, neck=8, seed=16, uid="gp"))),
         ["기린 이야기, 긴 영상에서 더 만나요!"]),
    ]
    segments = [{"media": m, "sentences": s, "overlay": title} for m, s in segs]
    return build_video(segments, OUT, cfg, "kids", sec["voice"], sec["rate"], sec.get("bgm_dir"),
                       fmt="short", name="kids_short")


# ── 뉴스: 세로 모션그래픽 카드 ──
def vbg(accent):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{VW}" height="{VH}"><defs>'
            '<linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#16233F"/>'
            '<stop offset="1" stop-color="#070B16"/></linearGradient></defs>'
            f'<rect width="{VW}" height="{VH}" fill="url(#g)"/>'
            f'<circle cx="900" cy="420" r="520" fill="{accent}" opacity="0.12"/>'
            f'<circle cx="120" cy="1650" r="420" fill="#3A86FF" opacity="0.08"/></svg>')


def vgrid():
    l = "".join(f'<line x1="{x}" y1="0" x2="{x}" y2="{VH}" stroke="#FFFFFF" stroke-opacity="0.05" stroke-width="2"/>'
                for x in range(0, VW + 160, 80))
    l += "".join(f'<line x1="0" y1="{y}" x2="{VW + 160}" y2="{y}" stroke="#FFFFFF" stroke-opacity="0.05" stroke-width="2"/>'
                 for y in range(0, VH, 80))
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{VW + 160}" height="{VH}">{l}</svg>'


def vcard(icon, big, captions, source, big2=None):
    t = N.text
    s = ('<rect x="70" y="560" width="940" height="620" rx="36" fill="#FFFFFF" fill-opacity="0.06" '
         'stroke="#FFFFFF" stroke-opacity="0.12" stroke-width="2"/>')
    s += f'<g transform="translate(390,590) scale(0.72)">{icon}</g>'
    y = 960
    s += t(540, y, big, 92, N.RED if big.startswith("−") else N.TEXT, 900, "middle")
    if big2:
        y += 100
        s += t(540, y, big2, 92, N.RED, 900, "middle")
    for c in captions[:1]:
        y += 62
        s += t(540, y, c, 40, N.SUB, 700, "middle")
    s += t(990, 1160, source, 26, "#7D879C", 500, "end")
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{VW}" height="{VH}"><g transform="translate(0,-110)">{s}</g></svg>'


def animate_n(name, bg_png, card_svg=None, dur=20):
    grid = OUT / "vgrid.png"
    if not grid.exists():
        (OUT / "vgrid.svg").write_text(vgrid(), encoding="utf-8")
        run(["rsvg-convert", "-o", grid, OUT / "vgrid.svg"])
    ins = ["-loop", "1", "-i", bg_png, "-loop", "1", "-i", grid]
    f = ["[0:v][1:v]overlay=x='-mod(t*18,80)':y=0[a]"]
    cur = "a"
    if card_svg:
        cp = OUT / f"{name}_card.png"
        (OUT / f"{name}_card.svg").write_text(card_svg, encoding="utf-8")
        run(["rsvg-convert", "-o", cp, OUT / f"{name}_card.svg"])
        ins += ["-loop", "1", "-i", cp]
        f.append("[2:v]format=rgba,fade=t=in:st=0.1:d=0.5:alpha=1[cd];[a][cd]overlay=x=0:y='max(0,40-90*t)'[b]")
        cur = "b"
    out = OUT / f"{name}.mp4"
    run(["ffmpeg", *ins, "-filter_complex", ";".join(f) + f";[{cur}]format=yuv420p[v]", "-map", "[v]",
         "-t", dur, "-r", 30, "-c:v", "libx264", "-preset", "veryfast", "-crf", 20, out])
    return {"kind": "video", "path": str(out)}


def news_short(cfg):
    sec = cfg["news"]
    intro = graphics.title_card("이번 주 해외뉴스", "1분 요약 · 12월 첫째 주", OUT / "n_intro.jpg", VW, VH, "news")
    segments = [{"media": animate_n("n0", intro), "sentences": ["이번 주 해외 뉴스, 1분 안에 정리해 드립니다."]}]
    picks = [
        (0, ["미국 11월 일자리가 예상과 달리 6천 개 줄었습니다.", "실업률은 4.0%로 소폭 낮아졌습니다."]),
        (1, ["AI 성장 둔화 우려에 엔비디아 주가가 7% 넘게 떨어졌습니다.", "나스닥 지수도 장 초반 1.4% 내렸습니다."]),
        (2, ["세계기상기구는 지금의 엘니뇨가 1950년 이후 가장 강하다고 밝혔습니다.",
             "내년 3월까지 이어질 가능성은 거의 100%입니다."]),
    ]
    for k, (idx, sents) in enumerate(picks):
        st = N.STORIES[idx]
        bgp = OUT / f"n_bg{k}.png"
        (OUT / f"n_bg{k}.svg").write_text(vbg(st["accent"]), encoding="utf-8")
        run(["rsvg-convert", "-o", bgp, OUT / f"n_bg{k}.svg"])
        hl = graphics.headline_png(f"{k + 1}/3  해외뉴스", st["headline"], OUT / f"n_hl{k}.png", VW, VH, "news")
        card = vcard(st["icon"], st["big"], st["captions"], st["source"], st.get("big2"))
        segments.append({"media": animate_n(f"n{k + 1}", str(bgp), card), "overlay": hl, "sentences": sents})
    outro = graphics.title_card("자세한 내용은", "주간 브리핑 영상에서", OUT / "n_outro.jpg", VW, VH, "news")
    segments.append({"media": animate_n("n9", outro), "sentences": ["자세한 내용은 주간 브리핑 영상에서 확인하세요."]})
    return build_video(segments, OUT, cfg, "news", sec["voice"], sec["rate"], sec.get("bgm_dir"),
                       fmt="short", name="news_short")


if __name__ == "__main__":
    cfg = load_config()
    which = sys.argv[1:] or ["kids", "news"]
    if "kids" in which:
        log("키즈 쇼츠: " + kids_short(cfg))
    if "news" in which:
        log("뉴스 쇼츠: " + news_short(cfg))
