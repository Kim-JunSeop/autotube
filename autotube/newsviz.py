"""뉴스용 모션그래픽 배경: 분야별 아이콘 + 핵심 숫자 카드 + 움직이는 격자.
실제 장소·인물 사진을 쓰지 않으므로 엉뚱한 화면으로 오해를 부를 일이 없습니다."""
import html
import math
from pathlib import Path

from .common import run
from .graphics import FONT_CANDIDATES, font

FONT = "Noto Sans CJK KR"
RED, WHITE, SUB, GREY = "#E63946", "#FFFFFF", "#AEB8CC", "#7D879C"


# ── 아이콘 (420x410 영역) ──
def _bars(trend):
    s = '<line x1="10" y1="300" x2="410" y2="300" stroke="#AEB8CC" stroke-width="4"/>'
    for i, h in enumerate([150, 175, 120, 160, 140]):
        s += f'<rect x="{25 + i * 64}" y="{300 - h}" width="44" height="{h}" rx="8" fill="#4A90E2"/>'
    if trend == "down":
        s += f'<rect x="345" y="300" width="44" height="60" rx="8" fill="{RED}"/>'
        s += f'<path d="M 360 120 L 360 230 M 330 200 L 360 235 L 390 200" stroke="{RED}" stroke-width="12" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
    else:
        s += '<rect x="345" y="70" width="44" height="230" rx="8" fill="#06D6A0"/>'
    return s


def _line(trend):
    pts = [(10, 120), (70, 100), (130, 140), (190, 110), (250, 190), (310, 230), (390, 330)]
    col = RED
    if trend != "down":
        pts = [(x, 420 - y) for x, y in pts]
        col = "#06D6A0"
    d = "M " + " L ".join(f"{x} {y}" for x, y in pts)
    s = "".join(f'<line x1="10" y1="{y}" x2="410" y2="{y}" stroke="#FFFFFF" stroke-opacity="0.1" stroke-width="2"/>' for y in (80, 180, 280, 380))
    s += f'<path d="{d}" stroke="{col}" stroke-width="12" fill="none" stroke-linejoin="round" stroke-linecap="round"/>'
    return s


def _chip(_):
    s = '<rect x="110" y="100" width="200" height="200" rx="24" fill="#2A3B5F" stroke="#7B61FF" stroke-width="8"/>'
    for k in range(4):
        o = 130 + k * 45
        s += (f'<line x1="{o}" y1="60" x2="{o}" y2="100" stroke="#7B61FF" stroke-width="8"/>'
              f'<line x1="{o}" y1="300" x2="{o}" y2="340" stroke="#7B61FF" stroke-width="8"/>'
              f'<line x1="70" y1="{o}" x2="110" y2="{o}" stroke="#7B61FF" stroke-width="8"/>'
              f'<line x1="310" y1="{o}" x2="350" y2="{o}" stroke="#7B61FF" stroke-width="8"/>')
    s += f'<text x="210" y="225" font-family="{FONT}" font-weight="900" font-size="72" fill="#FFFFFF" text-anchor="middle">AI</text>'
    return s


def _globe(_):
    s = '<circle cx="210" cy="205" r="180" fill="#1F6FB2"/>'
    s += '<ellipse cx="160" cy="215" rx="120" ry="60" fill="#FF7B54" opacity="0.85"/>'
    s += '<ellipse cx="150" cy="215" rx="60" ry="30" fill="#E63946"/>'
    s += '<path d="M 300 90 C 340 120 360 160 360 200 L 300 230 Z" fill="#6BBF59"/>'
    s += '<path d="M 20 395 q 30 -20 60 0 t 60 0 t 60 0 t 60 0 t 60 0 t 60 0" stroke="#7CC4EC" stroke-width="8" fill="none"/>'
    return s


def _world(_):
    s = '<circle cx="210" cy="205" r="180" fill="none" stroke="#4A90E2" stroke-width="10"/>'
    s += '<ellipse cx="210" cy="205" rx="80" ry="180" fill="none" stroke="#4A90E2" stroke-width="6"/>'
    for y in (115, 205, 295):
        w = math.sqrt(max(0, 180 ** 2 - (y - 205) ** 2))
        s += f'<line x1="{210 - w}" y1="{y}" x2="{210 + w}" y2="{y}" stroke="#4A90E2" stroke-width="6"/>'
    return s


def _columns(_):
    s = '<path d="M 60 140 L 210 60 L 360 140 Z" fill="#3A86FF"/>'
    for x in (85, 155, 225, 295):
        s += f'<rect x="{x}" y="160" width="40" height="170" rx="6" fill="#AEC6FF"/>'
    s += '<rect x="50" y="340" width="320" height="34" rx="8" fill="#3A86FF"/>'
    return s


def _alert(_):
    s = f'<path d="M 210 50 L 380 360 L 40 360 Z" fill="none" stroke="{RED}" stroke-width="16" stroke-linejoin="round"/>'
    s += f'<rect x="198" y="150" width="24" height="120" rx="12" fill="{RED}"/><circle cx="210" cy="310" r="16" fill="{RED}"/>'
    return s


def _cross(_):
    return ('<circle cx="210" cy="205" r="170" fill="#06D6A0" opacity="0.2"/>'
            '<rect x="170" y="85" width="80" height="240" rx="16" fill="#06D6A0"/>'
            '<rect x="90" y="165" width="240" height="80" rx="16" fill="#06D6A0"/>')


def _atom(_):
    s = '<circle cx="210" cy="205" r="26" fill="#FFB703"/>'
    for a in (0, 60, 120):
        s += f'<ellipse cx="210" cy="205" rx="170" ry="62" fill="none" stroke="#FFB703" stroke-width="8" transform="rotate({a},210,205)"/>'
    return s


def _people(_):
    s = ""
    for x, sc in ((130, 0.8), (290, 0.8), (210, 1.0)):
        s += (f'<g transform="translate({x},220) scale({sc})"><circle cx="0" cy="-70" r="45" fill="#8E9AAF"/>'
              f'<path d="M -85 120 Q -85 -10 0 -10 Q 85 -10 85 120 Z" fill="#8E9AAF"/></g>')
    return s


def _heat(_):
    s = '<circle cx="300" cy="110" r="70" fill="#FFB703"/>'
    for k in range(8):
        a = k * math.pi / 4
        s += (f'<line x1="{300 + 92 * math.cos(a):.0f}" y1="{110 + 92 * math.sin(a):.0f}" x2="{300 + 120 * math.cos(a):.0f}" '
              f'y2="{110 + 120 * math.sin(a):.0f}" stroke="#FFB703" stroke-width="10" stroke-linecap="round"/>')
    s += '<rect x="110" y="60" width="70" height="260" rx="35" fill="#FFFFFF"/><circle cx="145" cy="335" r="62" fill="#FFFFFF"/>'
    s += f'<rect x="128" y="150" width="34" height="190" rx="17" fill="{RED}"/><circle cx="145" cy="335" r="45" fill="{RED}"/>'
    return s


CATEGORIES = {  # 분야: (강조색, 아이콘)
    "economy": ("#4A90E2", _bars), "markets": ("#E63946", _line), "tech": ("#7B61FF", _chip),
    "climate": ("#FF7B54", _globe), "weather": ("#FFB703", _heat), "politics": ("#3A86FF", _columns),
    "conflict": ("#E63946", _alert), "disaster": ("#E63946", _alert), "health": ("#06D6A0", _cross),
    "science": ("#FFB703", _atom), "society": ("#8E9AAF", _people), "world": ("#4A90E2", _world),
}


def _fit(text, max_w, size, min_size):
    """글자가 카드 폭을 넘지 않도록 크기를 줄입니다."""
    from PIL import Image, ImageDraw
    d = ImageDraw.Draw(Image.new("L", (10, 10)))
    while size > min_size and d.textlength(text, font=font(size)) > max_w:
        size -= 4
    return size


def _t(x, y, s, size, color=WHITE, weight=900, anchor="start"):
    return (f'<text x="{x}" y="{y}" font-family="{FONT}" font-weight="{weight}" font-size="{size}" '
            f'fill="{color}" text-anchor="{anchor}">{html.escape(s)}</text>')


def _svg(W, H, body, defs=""):
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}"><defs>{defs}</defs>{body}</svg>'


def _png(svg_text, out):
    out = Path(out)
    out.with_suffix(".svg").write_text(svg_text, encoding="utf-8")
    run(["rsvg-convert", "-o", out, out.with_suffix(".svg")])
    return str(out)


def _bg(W, H, accent):
    vertical = H > W
    c1 = (int(W * 0.83), int(H * 0.22), int(min(W, H) * 0.48))
    c2 = (int(W * 0.12), int(H * 0.88), int(min(W, H) * 0.40))
    return _svg(W, H, f'''<rect width="{W}" height="{H}" fill="url(#g)"/>
<circle cx="{c1[0]}" cy="{c1[1]}" r="{c1[2]}" fill="{accent}" opacity="{0.12 if vertical else 0.10}"/>
<circle cx="{c2[0]}" cy="{c2[1]}" r="{c2[2]}" fill="#3A86FF" opacity="0.08"/>''',
                '<linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#16233F"/>'
                '<stop offset="1" stop-color="#070B16"/></linearGradient>')


def _grid(W, H):
    l = "".join(f'<line x1="{x}" y1="0" x2="{x}" y2="{H}" stroke="#FFFFFF" stroke-opacity="0.05" stroke-width="2"/>'
                for x in range(0, W + 160, 80))
    l += "".join(f'<line x1="0" y1="{y}" x2="{W + 160}" y2="{y}" stroke="#FFFFFF" stroke-opacity="0.05" stroke-width="2"/>'
                 for y in range(0, H, 80))
    return _svg(W + 160, H, l)


def _card(W, H, category, trend, big, caption, source):
    accent, icon = CATEGORIES.get(category, CATEGORIES["world"])
    big_col = RED if (trend == "down" or big.strip().startswith(("−", "-"))) else WHITE
    if H > W:  # 세로 쇼츠
        s = ('<rect x="70" y="450" width="940" height="620" rx="36" fill="#FFFFFF" fill-opacity="0.06" '
             'stroke="#FFFFFF" stroke-opacity="0.12" stroke-width="2"/>')
        s += f'<g transform="translate(390,480) scale(0.72)">{icon(trend)}</g>'
        bs = _fit(big, 860, 96, 52)
        s += _t(540, 850, big, bs, big_col, 900, "middle")
        cs = _fit(caption, 860, 42, 28)
        s += _t(540, 925, caption, cs, SUB, 700, "middle")
        s += _t(990, 1050, source, 26, GREY, 500, "end")
    else:
        s = ('<rect x="150" y="302" width="1620" height="470" rx="36" fill="#FFFFFF" fill-opacity="0.06" '
             'stroke="#FFFFFF" stroke-opacity="0.12" stroke-width="2"/>')
        s += f'<g transform="translate(200,332)">{icon(trend)}</g>'
        bs = _fit(big, 1000, 110, 56)
        s += _t(720, 500, big, bs, big_col)
        cs = _fit(caption, 1000, 46, 30)
        s += _t(722, 580, caption, cs, SUB, 700)
        s += _t(1740, 752, source, 28, GREY, 500, "end")
    return _svg(W, H, s)


def story_clip(work, name, W, H, category="world", trend="none", big="", caption="", source="", dur=40):
    """한 기사용 움직이는 배경 클립 (카드가 서서히 떠오르고 격자가 흐름)."""
    work = Path(work)
    category = category if category in CATEGORIES else "world"
    accent = CATEGORIES[category][0]
    bg = _png(_bg(W, H, accent), work / f"{name}_bg.png")
    grid = work / f"grid_{W}x{H}.png"
    if not grid.exists():
        _png(_grid(W, H), grid)
    ins = ["-loop", "1", "-i", bg, "-loop", "1", "-i", grid]
    f = ["[0:v][1:v]overlay=x='-mod(t*18,80)':y=0[a]"]
    cur = "a"
    if big:
        card = _png(_card(W, H, category, trend, big, caption, source), work / f"{name}_card.png")
        ins += ["-loop", "1", "-i", card]
        f.append("[2:v]format=rgba,fade=t=in:st=0.2:d=0.6:alpha=1[cd];[a][cd]overlay=x=0:y='max(0,40-80*t)'[b]")
        cur = "b"
    out = work / f"{name}.mp4"
    run(["ffmpeg", *ins, "-filter_complex", ";".join(f) + f";[{cur}]format=yuv420p[v]", "-map", "[v]",
         "-t", dur, "-r", 30, "-c:v", "libx264", "-preset", "veryfast", "-crf", 20, out])
    return {"kind": "video", "path": str(out), "id": f"mg-{name}", "credit": "", "url": ""}


assert FONT_CANDIDATES  # graphics 모듈 폰트 설정 공유
