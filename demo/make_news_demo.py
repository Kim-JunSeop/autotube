"""데모: 해외 뉴스 주간 브리핑 — 실제 보도(2026년 12월 3~4일)를 새 문장으로 요약 + 모션그래픽 + 오프라인 음성."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import kids_art as A  # noqa: E402  (svg/to_png 헬퍼 재사용)
from autotube import graphics  # noqa: E402
from autotube.common import load_config, log, run  # noqa: E402
from autotube.pipeline import build_video, make_thumbnail  # noqa: E402

W, H = 1920, 1080
F = A.FONT
OUT = Path(__file__).resolve().parent.parent / "output" / "demo-news"
OUT.mkdir(parents=True, exist_ok=True)
RED, NAVY, TEXT, SUB = "#E63946", "#14213D", "#FFFFFF", "#AEB8CC"


def bg_svg(accent):
    return A.svg(f'''<rect width="{W}" height="{H}" fill="url(#g)"/>
<circle cx="1650" cy="260" r="520" fill="{accent}" opacity="0.10"/>
<circle cx="260" cy="980" r="420" fill="#3A86FF" opacity="0.08"/>''',
                 '<linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#16233F"/>'
                 '<stop offset="1" stop-color="#070B16"/></linearGradient>')


def grid_svg():
    lines = "".join(f'<line x1="{x}" y1="0" x2="{x}" y2="{H}" stroke="#FFFFFF" stroke-opacity="0.05" stroke-width="2"/>'
                    for x in range(0, W + 160, 80))
    lines += "".join(f'<line x1="0" y1="{y}" x2="{W + 160}" y2="{y}" stroke="#FFFFFF" stroke-opacity="0.05" stroke-width="2"/>'
                     for y in range(0, H, 80))
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{W + 160}" height="{H}">{lines}</svg>'


def text(x, y, s, size, color=TEXT, weight=900, anchor="start"):
    return (f'<text x="{x}" y="{y}" font-family="{F}" font-weight="{weight}" font-size="{size}" '
            f'fill="{color}" text-anchor="{anchor}">{s}</text>')


def card(icon, big, captions, source, big2=None):
    s = f'<rect x="150" y="330" width="1620" height="470" rx="36" fill="#FFFFFF" fill-opacity="0.06" stroke="#FFFFFF" stroke-opacity="0.12" stroke-width="2"/>'
    s += f'<g transform="translate(200,360)">{icon}</g>'
    y = 470
    s += text(720, y, big, 104, RED if big.startswith(("−", "-")) else TEXT)
    if big2:
        y += 120
        s += text(720, y, big2, 104, RED if big2.startswith(("−", "-")) or "−" in big2 else TEXT)
    for c in captions:
        y += 72
        s += text(722, y, c, 44, SUB, 700)
    s += text(1740, 780, source, 28, "#7D879C", 500, "end")
    return A.svg(f'<g transform="translate(0,-28)">{s}</g>')


# ── 아이콘 (420x410 영역) ──
def icon_jobs():
    bars = [(0, 150), (1, 175), (2, 120), (3, 160), (4, 140)]
    s = '<line x1="10" y1="300" x2="410" y2="300" stroke="#AEB8CC" stroke-width="4"/>'
    for i, h in bars:
        s += f'<rect x="{25 + i * 64}" y="{300 - h}" width="44" height="{h}" rx="8" fill="#4A90E2"/>'
    s += f'<rect x="{25 + 5 * 64}" y="300" width="44" height="60" rx="8" fill="{RED}"/>'
    s += text(347, 395, "11월", 34, SUB, 700, "middle")
    s += f'<path d="M 360 120 L 360 230 M 330 200 L 360 235 L 390 200" stroke="{RED}" stroke-width="12" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
    return s


def icon_stocks():
    pts = [(10, 120), (70, 100), (130, 140), (190, 110), (250, 190), (310, 230), (390, 330)]
    d = "M " + " L ".join(f"{x} {y}" for x, y in pts)
    s = "".join(f'<line x1="10" y1="{y}" x2="410" y2="{y}" stroke="#FFFFFF" stroke-opacity="0.1" stroke-width="2"/>' for y in (80, 180, 280, 380))
    s += f'<path d="{d}" stroke="{RED}" stroke-width="12" fill="none" stroke-linejoin="round" stroke-linecap="round"/>'
    s += f'<path d="M 350 335 L 395 335 L 395 290" stroke="{RED}" stroke-width="12" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
    s += '<rect x="40" y="270" width="150" height="110" rx="14" fill="#2A3B5F"/>'
    s += text(115, 345, "AI", 60, "#FFFFFF", 900, "middle")
    return s


def icon_elnino():
    s = '<circle cx="210" cy="205" r="180" fill="#1F6FB2"/>'
    s += '<ellipse cx="160" cy="215" rx="120" ry="60" fill="#FF7B54" opacity="0.85"/>'
    s += '<ellipse cx="150" cy="215" rx="60" ry="30" fill="#E63946"/>'
    s += '<path d="M 300 90 C 340 120 360 160 360 200 L 300 230 Z" fill="#6BBF59"/>'
    s += '<path d="M 60 110 C 90 90 110 110 100 150 L 50 160 Z" fill="#6BBF59"/>'
    s += '<path d="M 20 395 q 30 -20 60 0 t 60 0 t 60 0 t 60 0 t 60 0 t 60 0" stroke="#7CC4EC" stroke-width="8" fill="none"/>'
    return s


def icon_heat():
    s = '<circle cx="300" cy="110" r="70" fill="#FFB703"/>'
    for k in range(8):
        a = k * math.pi / 4
        s += (f'<line x1="{300 + 92 * math.cos(a)}" y1="{110 + 92 * math.sin(a)}" x2="{300 + 120 * math.cos(a)}" '
              f'y2="{110 + 120 * math.sin(a)}" stroke="#FFB703" stroke-width="10" stroke-linecap="round"/>')
    s += '<rect x="110" y="60" width="70" height="260" rx="35" fill="#FFFFFF"/>'
    s += '<circle cx="145" cy="335" r="62" fill="#FFFFFF"/>'
    s += f'<rect x="128" y="150" width="34" height="190" rx="17" fill="{RED}"/><circle cx="145" cy="335" r="45" fill="{RED}"/>'
    for y in (100, 140, 180, 220):
        s += f'<line x1="185" y1="{y}" x2="210" y2="{y}" stroke="#AEB8CC" stroke-width="5"/>'
    return s


def animate(name, bg_png, card_png=None, headline_png=None, dur=30):
    grid = OUT / "grid.png"
    if not grid.exists():
        (OUT / "grid.svg").write_text(grid_svg(), encoding="utf-8")
        run(["rsvg-convert", "-o", grid, OUT / "grid.svg"])
    args = ["-loop", "1", "-i", bg_png, "-loop", "1", "-i", grid]
    f = ["[0:v][1:v]overlay=x='-mod(t*18,80)':y=0[a]"]
    cur, i = "a", 2
    if card_png:
        args += ["-loop", "1", "-i", card_png]
        f.append(f"[{i}:v]format=rgba,fade=t=in:st=0.2:d=0.6:alpha=1[cd];[{cur}][cd]overlay=x=0:y='max(0,40-80*t)'[b]")
        cur, i = "b", i + 1
    out = OUT / f"{name}.mp4"
    run(["ffmpeg", *args, "-filter_complex", ";".join(f) + f";[{cur}]format=yuv420p[v]", "-map", "[v]",
         "-t", str(dur), "-r", "30", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", out])
    return {"kind": "video", "path": str(out)}


STORIES = [
    dict(headline="미국 11월 일자리, 예상 깨고 6천 개 감소", accent="#4A90E2", icon=icon_jobs(),
         big="−6,000개", captions=["미국 11월 비농업 일자리 증감", "시장 예상 약 +9만 개 · 실업률 4.0%"],
         source="출처: Asharq Al-Awsat (2026.12.4)",
         sentences=["미국의 11월 비농업 일자리가 6천 개 줄어든 것으로 집계됐습니다.",
                    "시장에서는 9만 개 안팎의 증가를 예상했는데, 오히려 감소한 겁니다.",
                    "10월 증가 폭도 14만 4천 개로 하향 조정됐습니다.",
                    "다만 실업률은 4.1%에서 4.0%로 소폭 낮아졌습니다."]),
    dict(headline="AI 성장 둔화 우려에 기술주 약세", accent=RED, icon=icon_stocks(),
         big="나스닥 −1.4%", big2="엔비디아 −7.3%", captions=["12월 4일 뉴욕증시 장 초반"],
         source="출처: Asharq Al-Awsat (2026.12.4)",
         sentences=["같은 날 뉴욕 증시에서는 기술주가 약세를 보였습니다.",
                    "장 초반 나스닥 지수는 1.4% 내렸고, 엔비디아 주가는 7% 넘게 떨어졌습니다.",
                    "오픈AI가 4분기 매출 목표에 미치지 못했다는 월스트리트저널 보도가 나오면서, AI 성장세가 꺾일 수 있다는 우려가 커졌습니다.",
                    "투자자들은 전날 상원 청문회에 나온 젠슨 황 엔비디아 최고경영자의 답변도 주시했습니다."]),
    dict(headline="WMO, 역대 최강 엘니뇨 내년 봄까지 지속 전망", accent="#FF7B54", icon=icon_elnino(),
         big="1950년 이후 최강", captions=["내년 3월까지 이어질 가능성 거의 100%", "3~5월까지 이어질 확률 80%"],
         source="출처: Reuters (2026.12.3)",
         sentences=["세계기상기구는 지금의 엘니뇨가 1950년 관측 이래 가장 강하다고 밝혔습니다.",
                    "이 현상이 내년 3월까지 이어질 가능성은 거의 100%로 제시됐습니다.",
                    "3월에서 5월 사이까지 계속될 확률도 80%에 이릅니다.",
                    "기구는 폭염과 홍수, 가뭄 같은 극한 기상 위험이 길어질 수 있다고 경고했습니다."]),
    dict(headline="프랑스, 올해 관측 사상 가장 더운 해", accent="#FFB703", icon=icon_heat(),
         big="연평균 15°C", captions=["2026년, 프랑스 기상 관측 이래 최고"],
         source="출처: Reuters (2026.12.3)",
         sentences=["프랑스 기상청은 올해가 기상 관측을 시작한 이래 가장 더운 해였다고 발표했습니다.",
                    "올해 프랑스의 연평균 기온은 섭씨 15도로 집계됐습니다."]),
]


def main():
    cfg = load_config()
    sec = cfg["news"]
    segments = []

    intro_png = graphics.title_card("12월 첫째 주 해외 뉴스", "미국 고용 · 기술주 · 엘니뇨 · 프랑스 폭염",
                                    OUT / "intro.jpg", W, H, "news")
    segments.append({"media": animate("intro", intro_png),
                     "sentences": ["안녕하십니까, 해외 뉴스 브리핑입니다.",
                                   "이번 주 세계 경제와 기후 소식 네 가지를 정리했습니다."]})
    for k, st in enumerate(STORIES):
        bg = A.to_png(bg_svg(st["accent"]), OUT / f"bg{k}.png")
        cd = A.to_png(card(st["icon"], st["big"], st["captions"], st["source"], st.get("big2")), OUT / f"card{k}.png")
        hl = graphics.headline_png(f"{k + 1}/{len(STORIES)}  해외 뉴스", st["headline"], OUT / f"hl{k}.png", W, H, "news")
        segments.append({"media": animate(f"story{k}", bg, cd), "overlay": hl, "sentences": st["sentences"]})

    outro_png = graphics.title_card("다음 브리핑에서 만나요", "구독과 알림 설정을 해 주세요", OUT / "outro.jpg", W, H, "news")
    segments.append({"media": animate("outro", outro_png),
                     "sentences": ["이번 주 해외 뉴스 브리핑은 여기까지입니다.", "다음 브리핑에서 다시 뵙겠습니다."]})
    log(f"장면 {len(segments)}개 배경 완성")
    final = build_video(segments, OUT, cfg, "news", sec["voice"], sec["rate"], sec.get("bgm_dir"))
    frame = OUT / "thumb_src.png"
    run(["ffmpeg", "-y", "-i", segments[2]["media"]["path"], "-ss", "2", "-frames:v", "1", frame])
    make_thumbnail({"kind": "image", "path": str(frame)}, "AI 우려에 기술주 급락", "12월 첫째 주", OUT, "news")
    log("완료: " + final)


if __name__ == "__main__":
    main()
