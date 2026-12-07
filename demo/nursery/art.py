"""토토와 친구들 — 오리지널 캐릭터·소품·배경 (SVG). 모든 디자인은 이 채널 자체 제작."""
import math
import subprocess
from pathlib import Path

FONT = "Noto Sans CJK KR"
SKIN, HAIR = "#FFD9B8", "#6B4226"


def svg(w, h, body, defs=""):
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}"><defs>{defs}</defs>{body}</svg>'


def png(svg_text, out, w=None, h=None):
    out = Path(out)
    out.with_suffix(".svg").write_text(svg_text, encoding="utf-8")
    cmd = ["rsvg-convert", "-o", str(out), str(out.with_suffix(".svg"))]
    if w:
        cmd[1:1] = ["-w", str(w)]
    if h:
        cmd[1:1] = ["-h", str(h)]
    subprocess.run(cmd, check=True)
    return str(out)


def _arm(sx, sy, angle, length, width, color, hand=SKIN, sleeve=None):
    s = (f'<g transform="rotate({angle},{sx},{sy})">'
         f'<rect x="{sx - width / 2}" y="{sy - 6}" width="{width}" height="{length + 6}" rx="{width / 2}" fill="{color}"/>')
    if sleeve:
        s += f'<rect x="{sx - width / 2 - 3}" y="{sy - 8}" width="{width + 6}" height="{length * 0.38}" rx="{width / 2}" fill="{sleeve}"/>'
    s += f'<circle cx="{sx}" cy="{sy + length}" r="{width * 0.62}" fill="{hand}"/></g>'
    return s


def hand_pos(sx, sy, angle, length):
    a = math.radians(angle)
    return sx - length * math.sin(a), sy + length * math.cos(a)


# ── 캐릭터 ──
# pose: idle / wave / dance / hold / brush ,  mouth: closed / open
ARMS = {
    "toto": {"L": (140, 350), "R": (280, 350), "len": 118, "w": 34},
    "momo": {"L": (122, 385), "R": (258, 385), "len": 92, "w": 28},
    "bori": {"L": (118, 385), "R": (302, 385), "len": 104, "w": 40},
}
POSES = {  # (왼팔 각도, 오른팔 각도)
    "idle": (18, -18), "wave": (18, -128), "dance": (122, -122), "dance2": (100, -142), "dance3": (142, -100),
    "hold": (-38, 38), "brush": (18, 142), "brush2": (18, 134),
}
SIZE = {"toto": (420, 640), "momo": (380, 600), "bori": (420, 620)}


def _toto(pose, mouth):
    L, R = POSES[pose]
    A = ARMS["toto"]
    arms = (_arm(*A["L"], L, A["len"], A["w"], SKIN, sleeve="#E63946")
            + _arm(*A["R"], R, A["len"], A["w"], SKIN, sleeve="#E63946"))
    body = '''<clipPath id="shirt"><rect x="135" y="330" width="150" height="145" rx="40"/></clipPath>
<rect x="165" y="505" width="36" height="98" rx="16" fill="SKIN"/><rect x="220" y="505" width="36" height="98" rx="16" fill="SKIN"/>
<ellipse cx="181" cy="610" rx="34" ry="17" fill="#2B70C9"/><ellipse cx="240" cy="610" rx="34" ry="17" fill="#2B70C9"/>
<rect x="142" y="448" width="136" height="72" rx="26" fill="#3A86FF"/>
<rect x="135" y="330" width="150" height="145" rx="40" fill="#E63946"/>
<g clip-path="url(#shirt)" fill="#FFFFFF"><rect x="120" y="362" width="180" height="15"/><rect x="120" y="397" width="180" height="15"/><rect x="120" y="432" width="180" height="15"/></g>
<circle cx="210" cy="345" r="16" fill="#FFFFFF"/>'''.replace("SKIN", SKIN)
    face = f'''<circle cx="72" cy="215" r="25" fill="{SKIN}"/><circle cx="348" cy="215" r="25" fill="{SKIN}"/>
<circle cx="210" cy="200" r="142" fill="{SKIN}"/>
<path d="M 70 200 Q 72 62 210 55 Q 348 62 350 200 Q 315 118 210 122 Q 112 118 70 200 Z" fill="{HAIR}"/>
<path d="M 200 60 q 18 -46 50 -26 q -22 -2 -22 28" fill="none" stroke="{HAIR}" stroke-width="13" stroke-linecap="round"/>
<ellipse cx="160" cy="208" rx="17" ry="23" fill="#3B2416"/><ellipse cx="260" cy="208" rx="17" ry="23" fill="#3B2416"/>
<circle cx="166" cy="199" r="7" fill="#FFFFFF"/><circle cx="266" cy="199" r="7" fill="#FFFFFF"/>
<path d="M 142 172 q 18 -10 36 0 M 242 172 q 18 -10 36 0" stroke="{HAIR}" stroke-width="6" fill="none" stroke-linecap="round"/>
<ellipse cx="132" cy="250" rx="24" ry="14" fill="#FF9AA2" opacity="0.7"/><ellipse cx="288" cy="250" rx="24" ry="14" fill="#FF9AA2" opacity="0.7"/>
<path d="M 204 236 q 6 6 12 0" stroke="#E0A080" stroke-width="5" fill="none" stroke-linecap="round"/>'''
    if mouth == "open":
        face += ('<path d="M 180 258 Q 210 308 240 258 Z" fill="#8B2E2E"/>'
                 '<ellipse cx="210" cy="285" rx="14" ry="8" fill="#FF7B8A"/>')
    else:
        face += '<path d="M 182 262 Q 210 288 238 262" stroke="#8B2E2E" stroke-width="6" fill="none" stroke-linecap="round"/>'
    if pose.startswith("brush"):
        return body + _arm(*A["L"], L, A["len"], A["w"], SKIN, sleeve="#E63946") + face + \
            _arm(*A["R"], R, A["len"], A["w"], SKIN, sleeve="#E63946")
    return body + arms + face


def _momo(pose, mouth):
    L, R = POSES[pose]
    A = ARMS["momo"]
    W, O = "#FFFFFF", "#E9E2E2"
    s = f'''<ellipse cx="160" cy="580" rx="38" ry="18" fill="{W}" stroke="{O}" stroke-width="4"/>
<ellipse cx="222" cy="580" rx="38" ry="18" fill="{W}" stroke="{O}" stroke-width="4"/>
<ellipse cx="190" cy="455" rx="84" ry="105" fill="{W}" stroke="{O}" stroke-width="4"/>
<path d="M 112 470 Q 190 410 268 470 L 285 560 Q 190 590 95 560 Z" fill="#FF8FAB"/>
<circle cx="150" cy="505" r="8" fill="#FFFFFF"/><circle cx="190" cy="520" r="8" fill="#FFFFFF"/><circle cx="230" cy="505" r="8" fill="#FFFFFF"/>'''
    s += _arm(*A["L"], L, A["len"], A["w"], W, hand=W) + _arm(*A["R"], R, A["len"], A["w"], W, hand=W)
    s += f'''<ellipse cx="150" cy="105" rx="30" ry="92" fill="{W}" stroke="{O}" stroke-width="4" transform="rotate(-12,150,105)"/>
<ellipse cx="150" cy="110" rx="15" ry="68" fill="#FFC2D1" transform="rotate(-12,150,110)"/>
<ellipse cx="232" cy="105" rx="30" ry="92" fill="{W}" stroke="{O}" stroke-width="4" transform="rotate(12,232,105)"/>
<ellipse cx="232" cy="110" rx="15" ry="68" fill="#FFC2D1" transform="rotate(12,232,110)"/>
<circle cx="190" cy="265" r="108" fill="{W}" stroke="{O}" stroke-width="4"/>
<path d="M 240 170 l -32 -22 l 0 44 Z M 240 170 l 32 -22 l 0 44 Z" fill="#FF5C8A"/><circle cx="240" cy="170" r="11" fill="#FF2E6E"/>
<ellipse cx="152" cy="262" rx="14" ry="19" fill="#2B2B2B"/><ellipse cx="228" cy="262" rx="14" ry="19" fill="#2B2B2B"/>
<circle cx="157" cy="254" r="5" fill="#FFFFFF"/><circle cx="233" cy="254" r="5" fill="#FFFFFF"/>
<ellipse cx="128" cy="298" rx="20" ry="11" fill="#FF9AA2" opacity="0.7"/><ellipse cx="252" cy="298" rx="20" ry="11" fill="#FF9AA2" opacity="0.7"/>
<path d="M 180 288 L 200 288 L 190 299 Z" fill="#FF7B9C"/>'''
    if mouth == "open":
        s += '<ellipse cx="190" cy="318" rx="16" ry="14" fill="#8B2E2E"/><ellipse cx="190" cy="325" rx="9" ry="5" fill="#FF7B8A"/>'
    else:
        s += '<path d="M 174 306 q 8 10 16 0 q 8 10 16 0" stroke="#8B2E2E" stroke-width="5" fill="none" stroke-linecap="round"/>'
    return s


def _bori(pose, mouth):
    L, R = POSES[pose]
    A = ARMS["bori"]
    B, BL = "#A0673A", "#E8C39E"
    s = f'''<ellipse cx="160" cy="596" rx="44" ry="22" fill="{B}"/><ellipse cx="260" cy="596" rx="44" ry="22" fill="{B}"/>
<ellipse cx="160" cy="598" rx="22" ry="11" fill="{BL}"/><ellipse cx="260" cy="598" rx="22" ry="11" fill="{BL}"/>
<ellipse cx="210" cy="462" rx="110" ry="125" fill="{B}"/>
<path d="M 118 455 L 302 455 L 312 560 Q 210 600 108 560 Z" fill="#43A047"/>
<rect x="150" y="380" width="24" height="90" rx="10" fill="#43A047"/><rect x="246" y="380" width="24" height="90" rx="10" fill="#43A047"/>
<circle cx="162" cy="460" r="10" fill="#FFD166"/><circle cx="258" cy="460" r="10" fill="#FFD166"/>
<rect x="175" y="485" width="70" height="44" rx="10" fill="#2E7D32"/>'''
    brush = pose.startswith("brush")
    s += _arm(*A["L"], L, A["len"], A["w"], B, hand=B) + ("" if brush else _arm(*A["R"], R, A["len"], A["w"], B, hand=B))
    s += f'''<circle cx="112" cy="128" r="40" fill="{B}"/><circle cx="308" cy="128" r="40" fill="{B}"/>
<circle cx="112" cy="128" r="22" fill="{BL}"/><circle cx="308" cy="128" r="22" fill="{BL}"/>
<circle cx="210" cy="225" r="118" fill="{B}"/>
<ellipse cx="210" cy="272" rx="58" ry="44" fill="{BL}"/>
<ellipse cx="210" cy="250" rx="20" ry="13" fill="#3B2416"/>
<circle cx="168" cy="205" r="13" fill="#2B2B2B"/><circle cx="252" cy="205" r="13" fill="#2B2B2B"/>
<circle cx="172" cy="200" r="5" fill="#FFFFFF"/><circle cx="256" cy="200" r="5" fill="#FFFFFF"/>
<ellipse cx="142" cy="250" rx="18" ry="10" fill="#FF9AA2" opacity="0.55"/><ellipse cx="278" cy="250" rx="18" ry="10" fill="#FF9AA2" opacity="0.55"/>'''
    if mouth == "open":
        s += '<path d="M 188 272 Q 210 312 232 272 Z" fill="#8B2E2E"/><ellipse cx="210" cy="294" rx="11" ry="6" fill="#FF7B8A"/>'
    else:
        s += '<path d="M 210 263 v 10 M 192 280 q 18 14 36 0" stroke="#3B2416" stroke-width="5" fill="none" stroke-linecap="round"/>'
    if brush:
        s += _arm(*A["R"], R, A["len"], A["w"], B, hand=B)
    return s


DRAW = {"toto": _toto, "momo": _momo, "bori": _bori}


def character(name, pose="idle", mouth="closed", prop=None):
    """prop: 'brush' → 칫솔을 입 쪽 손에 쥔 모습."""
    w, h = SIZE[name]
    body = DRAW[name](pose, mouth)
    if prop == "brush" and pose.startswith("brush"):
        A = ARMS[name]
        hx, hy = hand_pos(*A["R"], POSES[pose][1], A["len"])
        body += (f'<g transform="translate({hx},{hy}) rotate(-8)">'
                 f'<rect x="-6" y="-8" width="92" height="16" rx="8" fill="#3A86FF"/>'
                 f'<rect x="-38" y="-10" width="36" height="20" rx="5" fill="#FFFFFF" stroke="#BFD7FF" stroke-width="3"/></g>')
    return svg(w, h, body)


def hands(name, pose):
    A = ARMS[name]
    L, R = POSES[pose]
    return hand_pos(*A["L"], L, A["len"]), hand_pos(*A["R"], R, A["len"])


# ── 소품 ──
def cupcake(color):
    cols = {"red": "#EF476F", "yellow": "#FFD166", "blue": "#4CC9F0", "green": "#06D6A0"}
    c = cols[color]
    return svg(160, 170, f'''<path d="M 30 92 L 130 92 L 116 165 L 44 165 Z" fill="#F4A261"/>
<path d="M 50 92 L 56 165 M 80 92 L 80 165 M 110 92 L 104 165" stroke="#E07A3F" stroke-width="5"/>
<path d="M 20 96 Q 18 50 55 48 Q 60 20 80 22 Q 100 20 106 48 Q 142 50 140 96 Z" fill="{c}"/>
<circle cx="80" cy="22" r="14" fill="#D62828"/>
<circle cx="50" cy="72" r="4" fill="#FFFFFF"/><circle cx="92" cy="62" r="4" fill="#FFFFFF"/><circle cx="112" cy="80" r="4" fill="#FFFFFF"/>''')


def note_sprite(color="#FF6B9A"):
    return svg(90, 110, f'''<ellipse cx="30" cy="86" rx="24" ry="17" fill="{color}" transform="rotate(-20,30,86)"/>
<rect x="48" y="10" width="9" height="78" fill="{color}"/><path d="M 52 10 q 30 8 30 34 q -10 -14 -30 -14 Z" fill="{color}"/>''')


def dino_plush():
    return svg(190, 170, '''<ellipse cx="95" cy="110" rx="62" ry="45" fill="#7BC67E"/>
<circle cx="150" cy="70" r="34" fill="#7BC67E"/><circle cx="160" cy="62" r="6" fill="#2B2B2B"/>
<path d="M 40 70 l 14 -22 l 12 20 l 14 -24 l 12 22 l 14 -20 l 10 22" fill="#4CAF50"/>
<path d="M 35 120 q -30 0 -30 30 q 20 -12 40 -8 Z" fill="#7BC67E"/>
<rect x="60" y="140" width="22" height="26" rx="8" fill="#5FAF62"/><rect x="110" y="140" width="22" height="26" rx="8" fill="#5FAF62"/>''')


def honey_jar():
    return svg(150, 170, '''<rect x="25" y="40" width="100" height="120" rx="30" fill="#F4A300"/>
<rect x="20" y="22" width="110" height="28" rx="10" fill="#C77D00"/>
<rect x="45" y="80" width="60" height="40" rx="8" fill="#FFF3C4"/>
<text x="75" y="110" font-family="Noto Sans CJK KR" font-weight="900" font-size="26" text-anchor="middle" fill="#C77D00">꿀</text>''')


# ── 배경 (1920x1080) ──
W, H = 1920, 1080


def _toys(messy):
    if messy:
        items = [(380, 900, "#EF476F"), (520, 930, "#FFD166"), (1250, 905, "#4CC9F0"), (1430, 940, "#06D6A0"),
                 (700, 960, "#9B5DE5")]
        s = "".join(f'<rect x="{x}" y="{y}" width="70" height="70" rx="10" fill="{c}" transform="rotate({(i * 23) % 40 - 20},{x + 35},{y + 35})"/>'
                    for i, (x, y, c) in enumerate(items))
        s += '<circle cx="1080" cy="960" r="48" fill="#FF6B6B"/><path d="M 1036 950 q 44 22 88 0" stroke="#FFFFFF" stroke-width="10" fill="none"/>'
        s += '<rect x="600" y="1000" width="120" height="26" rx="6" fill="#3A86FF" transform="rotate(-12,660,1013)"/>'
        s += '<rect x="1520" y="990" width="110" height="24" rx="6" fill="#FFB703" transform="rotate(15,1575,1002)"/>'
        return s
    s = '<rect x="80" y="790" width="300" height="190" rx="16" fill="#E76F51"/><rect x="80" y="790" width="300" height="40" rx="12" fill="#F4A261"/>'
    s += "".join(f'<rect x="{x}" y="{y}" width="64" height="64" rx="10" fill="{c}"/>'
                 for x, y, c in [(100, 730, "#EF476F"), (172, 730, "#FFD166"), (244, 730, "#4CC9F0"), (136, 668, "#06D6A0")])
    s += '<circle cx="335" cy="745" r="44" fill="#FF6B6B"/>'
    return s


def bedroom(messy=True):
    stars = "".join(f'<text x="{x}" y="{y}" font-size="34" fill="#FFFFFF" opacity="0.7">★</text>'
                    for x, y in [(150, 120), (420, 260), (760, 140), (1180, 230), (1500, 110), (1800, 300), (300, 480), (980, 420)])
    body = f'''<rect width="{W}" height="{H}" fill="url(#wall)"/>{stars}
<rect x="1180" y="150" width="420" height="330" rx="24" fill="#FFFFFF"/><rect x="1200" y="170" width="380" height="290" rx="14" fill="#9EDCF7"/>
<circle cx="1300" cy="260" r="40" fill="#FFFFFF"/><circle cx="1340" cy="250" r="50" fill="#FFFFFF"/><circle cx="1390" cy="265" r="36" fill="#FFFFFF"/>
<rect x="1385" y="170" width="10" height="290" fill="#FFFFFF"/><rect x="1200" y="310" width="380" height="10" fill="#FFFFFF"/>
<rect x="60" y="300" width="330" height="22" rx="6" fill="#C68B59"/><rect x="60" y="440" width="330" height="22" rx="6" fill="#C68B59"/>
<rect x="80" y="220" width="40" height="80" rx="4" fill="#EF476F"/><rect x="125" y="230" width="34" height="70" rx="4" fill="#118AB2"/><rect x="164" y="214" width="44" height="86" rx="4" fill="#06D6A0"/>
<rect y="760" width="{W}" height="{H - 760}" fill="url(#floor)"/>
<ellipse cx="960" cy="930" rx="520" ry="95" fill="#FFB4C6" opacity="0.8"/>
<rect x="1460" y="560" width="420" height="250" rx="30" fill="#8ECAE6"/><rect x="1440" y="520" width="40" height="300" rx="14" fill="#C68B59"/>
<rect x="1860" y="600" width="40" height="220" rx="14" fill="#C68B59"/><rect x="1480" y="540" width="140" height="70" rx="30" fill="#FFFFFF"/>
{_toys(messy)}'''
    defs = ('<linearGradient id="wall" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#CDEBFF"/><stop offset="1" stop-color="#E8F6FF"/></linearGradient>'
            '<linearGradient id="floor" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#E9C49A"/><stop offset="1" stop-color="#D9AE7E"/></linearGradient>')
    return svg(W, H, body, defs)


def bathroom():
    tiles = "".join(f'<rect x="{x}" y="{y}" width="118" height="118" rx="6" fill="#DFF5F2" stroke="#C3E8E2" stroke-width="4"/>'
                    for x in range(0, W, 120) for y in range(0, 760, 120))
    body = f'''<rect width="{W}" height="{H}" fill="#EAFBF8"/>{tiles}
<ellipse cx="960" cy="300" rx="230" ry="190" fill="#FFFFFF"/><ellipse cx="960" cy="300" rx="205" ry="165" fill="#BDE7F5"/>
<path d="M 860 230 l 60 -60 M 900 260 l 80 -80" stroke="#FFFFFF" stroke-width="14" stroke-linecap="round" opacity="0.7"/>
<rect x="560" y="560" width="800" height="70" rx="20" fill="#FFFFFF"/><ellipse cx="960" cy="575" rx="200" ry="30" fill="#D6EEF5"/>
<rect x="940" y="500" width="40" height="70" rx="10" fill="#B0BEC5"/><rect x="930" y="490" width="80" height="22" rx="10" fill="#B0BEC5"/>
<rect x="620" y="630" width="680" height="130" rx="20" fill="#FFD6A5"/>
<rect x="1160" y="470" width="70" height="95" rx="14" fill="#FF8FAB"/>
<rect x="1172" y="400" width="12" height="90" rx="6" fill="#3A86FF"/><rect x="1200" y="390" width="12" height="100" rx="6" fill="#FFB703"/>
<rect x="1500" y="300" width="160" height="300" rx="20" fill="#FFB4C6"/><rect x="1490" y="290" width="180" height="20" rx="10" fill="#C68B59"/>
<rect y="760" width="{W}" height="{H - 760}" fill="#B8E0D2"/>'''
    return svg(W, H, body)


def picnic():
    body = f'''<rect width="{W}" height="{H}" fill="url(#sky)"/>
<circle cx="1650" cy="170" r="85" fill="#FFD166"/>
<path d="M 0 640 C 300 560 600 620 960 580 C 1300 545 1600 610 1920 570 L 1920 {H} L 0 {H} Z" fill="#A8E6A1"/>
<path d="M 0 760 C 400 720 900 760 1300 735 C 1600 718 1800 745 1920 735 L 1920 {H} L 0 {H} Z" fill="#7BD389"/>
<rect x="190" y="380" width="46" height="300" rx="16" fill="#8D6E63"/>
<circle cx="213" cy="330" r="130" fill="#57CC99"/><circle cx="130" cy="390" r="90" fill="#38A3A5"/><circle cx="300" cy="390" r="95" fill="#38A3A5"/>
<g transform="translate(960,900) scale(1,0.38) rotate(45)"><rect x="-430" y="-430" width="860" height="860" fill="#FFFFFF"/>
{''.join(f'<rect x="{-430 + i * 108}" y="-430" width="54" height="860" fill="#EF476F" opacity="0.75"/>' for i in range(8))}
{''.join(f'<rect x="-430" y="{-430 + i * 108}" width="860" height="54" fill="#EF476F" opacity="0.45"/>' for i in range(8))}</g>
{''.join(f'<circle cx="{x}" cy="{y}" r="10" fill="{c}"/>' for x, y, c in [(420, 820, "#FFFFFF"), (1500, 800, "#FFD166"), (1700, 900, "#FFFFFF"), (300, 960, "#FFB4C6")])}'''
    defs = '<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#7CC8F0"/><stop offset="1" stop-color="#E8F7FF"/></linearGradient>'
    return svg(W, H, body, defs)


def vertical(svg_text, cx, top_fill, y0=-360, bottom_fill=None):
    """가로 배경을 쇼츠용 세로로 다시 그림 (벡터라 선명). 넓어진 위/아래 빈 곳은 지정 색으로 채움."""
    old = f'width="{W}" height="{H}" viewBox="0 0 {W} {H}"'
    new = f'width="1080" height="1920" viewBox="{cx - 405} {y0} 810 1440"'
    s = svg_text.replace(old, new)
    i = s.index("</defs>") + 7
    fill = f'<rect x="-3000" y="-1500" width="8000" height="1502" fill="{top_fill}"/>'
    if bottom_fill:
        fill += f'<rect x="-3000" y="{H - 2}" width="8000" height="1600" fill="{bottom_fill}"/>'
    return s[:i] + fill + s[i:]
