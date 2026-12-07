"""데모용 오리지널 일러스트 (기린 이야기). SVG로 그려 rsvg-convert로 PNG 변환."""
import math
import random
import subprocess
from pathlib import Path

W, H, GROUND = 1920, 1080, 900
FONT = "Noto Sans CJK KR"

BODY = "#F7C948"
SPOT = "#D9822B"
DARK = "#7A4A24"
SNOUT = "#FBE3A6"


def svg(content, defs=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">'
            f"<defs>{defs}</defs>{content}</svg>")


def to_png(svg_text, out):
    out = Path(out)
    src = out.with_suffix(".svg")
    src.write_text(svg_text, encoding="utf-8")
    subprocess.run(["rsvg-convert", "-w", str(W), "-h", str(H), "-o", str(out), str(src)], check=True)
    return str(out)


# ───────────────────────── 배경 ─────────────────────────
def acacia(x, y, s=1.0, dark="#5E8C31", light="#7DB043"):
    return f'''<g transform="translate({x},{y}) scale({s})">
  <path d="M -10 0 C -6 -80 -14 -150 0 -230 L 14 -230 C 6 -150 14 -80 12 0 Z" fill="#6B4423"/>
  <path d="M 2 -200 C -40 -240 -90 -250 -130 -262" stroke="#6B4423" stroke-width="12" fill="none" stroke-linecap="round"/>
  <path d="M 6 -205 C 50 -245 100 -255 140 -268" stroke="#6B4423" stroke-width="12" fill="none" stroke-linecap="round"/>
  <ellipse cx="0" cy="-275" rx="230" ry="48" fill="{dark}"/>
  <ellipse cx="-90" cy="-292" rx="120" ry="36" fill="{light}"/>
  <ellipse cx="80" cy="-298" rx="130" ry="38" fill="{light}"/>
  <ellipse cx="0" cy="-310" rx="110" ry="30" fill="{light}"/>
</g>'''


def savanna(trees=True, water=False, tree_x=1500, tree_s=1.0):
    defs = '''<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">
  <stop offset="0" stop-color="#7CC8F0"/><stop offset="0.75" stop-color="#FDF3D3"/></linearGradient>
<radialGradient id="sun" cx="0.5" cy="0.5" r="0.5"><stop offset="0.55" stop-color="#FFD166"/>
  <stop offset="1" stop-color="#FFD166" stop-opacity="0"/></radialGradient>'''
    rnd = random.Random(7)
    grass = "".join(
        f'<path d="M {x} {y} q -6 -22 -14 -30 M {x} {y} q 2 -26 0 -36 M {x} {y} q 8 -20 16 -28" '
        f'stroke="#B8862E" stroke-width="4" fill="none" stroke-linecap="round"/>'
        for x, y in [(rnd.randint(0, W), rnd.randint(GROUND + 20, H - 10)) for _ in range(40)])
    c = f'''<rect width="{W}" height="{H}" fill="url(#sky)"/>
<circle cx="1640" cy="190" r="170" fill="url(#sun)"/><circle cx="1640" cy="190" r="85" fill="#FFD166"/>
<path d="M 0 720 C 300 640 520 690 780 650 C 1060 610 1300 690 1560 640 C 1720 610 1840 650 1920 640 L 1920 {GROUND} L 0 {GROUND} Z" fill="#CFDD8E"/>
<path d="M 0 800 C 400 760 800 800 1200 770 C 1500 750 1750 790 1920 770 L 1920 {H} L 0 {H} Z" fill="#E9C46A"/>
<rect y="{GROUND}" width="{W}" height="{H - GROUND}" fill="#DDB054"/>
{acacia(260, 735, 0.35, "#9DB86A", "#B5CC82")}{acacia(1180, 700, 0.28, "#9DB86A", "#B5CC82")}
{grass}'''
    if water:
        c += f'<ellipse cx="960" cy="{GROUND + 40}" rx="330" ry="55" fill="#4FA3D9"/>' \
             f'<ellipse cx="930" cy="{GROUND + 30}" rx="230" ry="26" fill="#7CC4EC"/>'
    if trees:
        c += acacia(tree_x, GROUND + 5, tree_s)
    return svg(c, defs)


def clouds():
    def cloud(x, y, s):
        return (f'<g transform="translate({x},{y}) scale({s})" fill="#FFFFFF" opacity="0.95">'
                '<ellipse cx="0" cy="0" rx="90" ry="40"/><circle cx="-40" cy="-20" r="45"/>'
                '<circle cx="25" cy="-35" r="55"/><circle cx="75" cy="-5" r="38"/></g>')
    return svg(cloud(330, 170, 1.0) + cloud(980, 120, 0.8) + cloud(1350, 300, 0.6) + cloud(720, 330, 0.5))


def quiz_bg():
    cx, cy, n = W / 2, H / 2 - 60, 28
    rays = ""
    for i in range(n):
        a0, a1 = 2 * math.pi * i / n, 2 * math.pi * (i + 0.5) / n
        rays += (f'<path d="M {cx} {cy} L {cx + 2000 * math.cos(a0)} {cy + 2000 * math.sin(a0)} '
                 f'L {cx + 2000 * math.cos(a1)} {cy + 2000 * math.sin(a1)} Z" fill="#FFB347" opacity="0.55"/>')
    dots = "".join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="#FFFFFF" opacity="0.5"/>'
                   for x, y, r in [(180, 160, 26), (1720, 220, 34), (260, 860, 30), (1660, 880, 22), (1500, 120, 14)])
    return svg(f'<rect width="{W}" height="{H}" fill="#FF8C42"/>{rays}{dots}')


# ───────────────────────── 기린 ─────────────────────────
def _blob(cx, cy, r, rnd):
    pts = []
    for k in range(6):
        a = 2 * math.pi * k / 6 + rnd.uniform(-0.25, 0.25)
        rr = r * rnd.uniform(0.75, 1.15)
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a) * 0.9))
    d = "M " + " L ".join(f"{x:.1f} {y:.1f}" for x, y in pts) + " Z"
    return f'<path d="{d}" fill="{SPOT}" stroke="{SPOT}" stroke-width="7" stroke-linejoin="round"/>'


def giraffe(x, y, s=1.0, neck=12, head=0, pose="stand", tongue=False, bones=False, seed=1,
            flip=False, uid="g"):
    """(x,y)=발이 닿는 땅 위치. neck=목 기울기(도), head=머리 기울기(도)."""
    rnd = random.Random(seed)
    drop = 28 if pose == "spread" else 0
    sx = -s if flip else s

    # 다리
    legs = ""
    leg_defs = [(-100, 0), (-68, 0), (58, 0), (92, 0)]
    if pose == "spread":
        leg_defs = [(-100, 0), (-68, 0), (40, 24), (100, -28)]
    for i, (lx, ang) in enumerate(leg_defs):
        top = -270 + drop
        length = -top if ang == 0 else (-top) / math.cos(math.radians(ang))
        legs += (f'<g transform="rotate({ang},{lx},{top})">'
                 f'<rect x="{lx - 13}" y="{top}" width="26" height="{length}" rx="12" fill="{BODY}"/>'
                 f'<rect x="{lx - 14}" y="{top + length - 18}" width="28" height="18" rx="6" fill="{DARK}"/>'
                 f'<circle cx="{lx}" cy="{top + length * 0.55}" r="11" fill="{SPOT}" opacity="0.6"/></g>')

    by = -300 + drop
    body_spots = "".join(_blob(bx + rnd.uniform(-8, 8), byy + rnd.uniform(-8, 8), rnd.uniform(18, 24), rnd)
                         for bx in range(-150, 160, 52) for byy in range(by - 80, by + 90, 50))
    clip_b = f'{uid}_cb'
    clip_n = f'{uid}_cn'
    neck_path = "M -40 12 L 40 12 L 22 -330 L -20 -330 Z"
    neck_spots = "".join(_blob(nx + rnd.uniform(-6, 6), ny, rnd.uniform(14, 19), rnd)
                         for ny in range(-10, -340, -46) for nx in (-16, 20))

    t_head = ""
    if tongue:
        t_head += (f'<path d="M 96 6 C 135 14 162 -10 150 -52" stroke="#6B3D7A" stroke-width="14" '
                   f'fill="none" stroke-linecap="round"/>')
    head_g = f'''<g transform="translate(2,-330) rotate({head})">
  <line x1="-6" y1="-30" x2="-16" y2="-74" stroke="{BODY}" stroke-width="11" stroke-linecap="round"/>
  <line x1="10" y1="-32" x2="6" y2="-78" stroke="{BODY}" stroke-width="11" stroke-linecap="round"/>
  <circle cx="-16" cy="-76" r="10" fill="{DARK}"/><circle cx="6" cy="-80" r="10" fill="{DARK}"/>
  <ellipse cx="-30" cy="-26" rx="24" ry="10" fill="{BODY}" transform="rotate(-25,-30,-26)"/>
  <ellipse cx="-30" cy="-26" rx="14" ry="5" fill="#F4A6A6" transform="rotate(-25,-30,-26)"/>
  {t_head}
  <ellipse cx="32" cy="-8" rx="64" ry="34" fill="{BODY}"/>
  <ellipse cx="78" cy="0" rx="26" ry="24" fill="{SNOUT}"/>
  <ellipse cx="86" cy="-8" rx="4" ry="6" fill="{DARK}"/>
  <path d="M 66 14 Q 80 22 96 14" stroke="{DARK}" stroke-width="4" fill="none" stroke-linecap="round"/>
  <circle cx="18" cy="-18" r="10" fill="#2B2B2B"/><circle cx="21" cy="-21" r="3.5" fill="#FFFFFF"/>
  <path d="M 8 -27 l -6 -7 M 14 -29 l -2 -9 M 21 -29 l 2 -9" stroke="#2B2B2B" stroke-width="3" stroke-linecap="round"/>
  <ellipse cx="40" cy="4" rx="10" ry="6" fill="#F4A6A6" opacity="0.7"/>
</g>'''
    bone_marks = ""
    if bones:
        for k in range(7):
            ny = -30 - k * 44
            bone_marks += (f'<circle cx="2" cy="{ny}" r="21" fill="#FFFFFF" stroke="{DARK}" stroke-width="4"/>'
                           f'<text x="2" y="{ny + 10}" font-family="{FONT}" font-weight="900" font-size="28" '
                           f'text-anchor="middle" fill="#E4572E">{k + 1}</text>')
    neck_g = f'''<g transform="translate(88,{-330 + drop}) rotate({neck})">
  <clipPath id="{clip_n}"><path d="{neck_path}"/></clipPath>
  <path d="{neck_path}" fill="{BODY}"/>
  <g clip-path="url(#{clip_n})">{neck_spots}</g>
  <path d="M -40 12 L -20 -330" stroke="{DARK}" stroke-width="14" stroke-linecap="round"/>
  {bone_marks}
  {head_g}
</g>'''
    tail = (f'<path d="M -140 {by - 15} Q -172 {by + 40} -166 {by + 100}" stroke="{BODY}" stroke-width="9" '
            f'fill="none" stroke-linecap="round"/><ellipse cx="-166" cy="{by + 108}" rx="9" ry="16" fill="{DARK}"/>')
    body = f'''<clipPath id="{clip_b}"><ellipse cx="-5" cy="{by}" rx="145" ry="74"/></clipPath>
<ellipse cx="-5" cy="{by}" rx="145" ry="74" fill="{BODY}"/>
<g clip-path="url(#{clip_b})">{body_spots}</g>'''
    shadow = f'<ellipse cx="0" cy="6" rx="190" ry="16" fill="#000000" opacity="0.12"/>'
    return (f'<g transform="translate({x},{y}) scale({sx},{s})">{shadow}{tail}{legs}{neck_g}{body}</g>')


def person(x, y, h, shirt="#3A86FF"):
    u = h / 100.0
    return (f'<g transform="translate({x},{y}) scale({u})">'
            f'<rect x="-14" y="-46" width="12" height="46" rx="6" fill="#33415C"/>'
            f'<rect x="2" y="-46" width="12" height="46" rx="6" fill="#33415C"/>'
            f'<rect x="-20" y="-82" width="40" height="42" rx="14" fill="{shirt}"/>'
            f'<circle cx="0" cy="-90" r="13" fill="#F2C7A5"/>'
            f'<path d="M -13 -94 Q 0 -110 13 -94" fill="#3D2B1F"/></g>')


def label(x, y, text, size=46, color="#2B2B2B", bg="#FFFFFF", anchor="middle"):
    w = size * 0.95 * len(text) * 0.62 + size
    rx = x - w / 2 if anchor == "middle" else x
    return (f'<rect x="{rx}" y="{y - size * 1.05}" width="{w}" height="{size * 1.5}" rx="{size * 0.45}" '
            f'fill="{bg}" opacity="0.95"/>'
            f'<text x="{rx + w / 2}" y="{y}" font-family="{FONT}" font-weight="900" font-size="{size}" '
            f'text-anchor="middle" fill="{color}">{text}</text>')


def fg(content):
    return svg(content)
