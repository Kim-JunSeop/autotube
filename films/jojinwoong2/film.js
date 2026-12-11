// 조진웅과 두 번째 시그널의 1년 — Visual Investigation 스타일, 1920×1080, 30fps
// 어두운 조사 책상: 기사 발췌(재조판) · 날짜 판독값 · 주장/반박 카드 · 데이터 · 마지막 증거 지도. 인물 사진·드라마 장면 없음.
import { clamp, seg, eo, lerp, hash } from '/core/lib.js';

const W = 1920, H = 1080;
const C = { ground: '#0B0C0E', panel: '#141619', hair: '#2E3238', text: '#ECEAE4', sec: '#8B9097', tick: '#4A4F57', acc: '#FF4A2E', paper: '#E4E0D4', ink: '#1D1D1B' };
const KR = '"Noto Sans KR"', SERIF = '"Noto Serif KR"', MONO = '"IBM Plex Mono"';

const CUES = await (await fetch('out/cues.json')).json();
const OLD = (await (await fetch('old_script.json')).json()).scenes;   // 기사 발췌 데이터
const CLIPS = await (await fetch('out/clips.json')).json();            // 드라마 장면 구간 (영상 합성은 ffmpeg)
const SC = {}; for (const c of CUES) { (SC[c.g] ||= { t0: c.t0, t1: c.t1, L: [] }); SC[c.g].t1 = c.t1; SC[c.g].L.push(c); }
const S = k => SC[k];
const Ln = (k, m) => SC[k].L[Math.min(m, SC[k].L.length - 1)];
const DUR = +(CUES[CUES.length - 1].t1 + 2.6).toFixed(3);
const clip = k => OLD[k].card;
const SCN = Object.keys(SC).map(k => ({ id: k }));

const allText = CUES.map(c => c.text).join('') + JSON.stringify(OLD) + '기사발췌재조판보도인정부인조사보드시청자의판단증거지도무전과거현재대본작가시즌정지방영촬영후반작업완료적용불가테스트제작발표회없음비판기대새로합류부작최종회회차배우형사프로파일러잇는사람교화징벌주장반박법조문소년법조항닐슨코리아전국유료플랫폼일간스포츠보도→←·…✕✓■●○—“”‘’「」%.,:?!()0123456789';
for (const f of [`700 60px ${KR}`, `500 30px ${KR}`, `500 30px ${SERIF}`, `400 22px ${MONO}`, `600 80px ${MONO}`]) await document.fonts.load(f, allText);
await document.fonts.ready;

const cv = document.getElementById('c'), g = cv.getContext('2d');
let TXT = [], EV = [];
const ev = (t, type, extra = {}) => EV.push({ t: +t.toFixed(3), type, ...extra });

// ———————— 기본 도구 ————————
const inA = (t, t0, t1 = 1e9) => t < t0 || t >= t1 ? 0 : Math.min(1, (t - t0) / .1);
function flash(t, t0, x, y, w, h) { const f = 1 - seg(t, t0, t0 + .13); if (t >= t0 && f > 0) { g.globalAlpha = f * .55; g.fillStyle = '#fff'; g.fillRect(x, y, w, h); g.globalAlpha = 1; } }
function text(s, x, y, font, color, a = 1, align = 'left', report = true) {
  if (a <= .01) return 0; g.globalAlpha = a; g.font = font; g.fillStyle = color; g.textAlign = align; g.textBaseline = 'alphabetic'; g.fillText(s, x, y);
  const w = g.measureText(s).width, sz = parseFloat(font.split(' ')[1]); const x0 = align === 'left' ? x : align === 'right' ? x - w : x - w / 2;
  if (report && a > .5) TXT.push({ id: s.slice(0, 12), text: s, x0, y0: y - sz, x1: x0 + w, y1: y + sz * .25 });
  g.globalAlpha = 1; return w;
}
const width = (s, font) => { g.font = font; return g.measureText(s).width; };
function rect(x, y, w, h, fill, stroke, a = 1, lw = 1, dash) { if (a <= .01) return; g.globalAlpha = a; if (fill) { g.fillStyle = fill; g.fillRect(x, y, w, h); } if (stroke) { g.strokeStyle = stroke; g.lineWidth = lw; g.setLineDash(dash || []); g.strokeRect(x + .5, y + .5, w - 1, h - 1); g.setLineDash([]); } g.globalAlpha = 1; }
function line(pts, a, color = C.acc, w = 2, prog = 1, dash) {
  if (a <= .01 || prog <= 0) return; g.globalAlpha = a; g.strokeStyle = color; g.lineWidth = w; g.setLineDash(dash || []); g.beginPath();
  let tot = 0; const segs = []; for (let i = 1; i < pts.length; i++) { const d = Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]); segs.push(d); tot += d; }
  let left = tot * prog; g.moveTo(...pts[0]);
  for (let i = 1; i < pts.length && left > 0; i++) { const d = segs[i - 1], f = Math.min(1, left / d); g.lineTo(lerp(pts[i - 1][0], pts[i][0], f), lerp(pts[i - 1][1], pts[i][1], f)); left -= d; }
  g.stroke(); g.setLineDash([]); g.globalAlpha = 1;
}
function circle(cx, cy, r, t, t0, a = 1) { const p = eo(seg(t, t0, t0 + .5)); if (p <= 0) return; g.globalAlpha = a; g.strokeStyle = C.acc; g.lineWidth = 2.5; g.beginPath(); g.arc(cx, cy, r, -Math.PI / 2, -Math.PI / 2 + p * Math.PI * 2); g.stroke(); g.globalAlpha = 1; }
function tag(x, y, s, a) { if (a <= .01) return; rect(x, y - 14, 6, 12, C.acc, null, a); text(s, x + 14, y - 3, `400 20px ${MONO}`, C.sec, a); }
function wrap(s, font, maxW) {
  g.font = font; const out = []; let cur = '', start = 0, i = 0;
  const words = s.split(/(\s+)/);
  for (const w of words) { const nx = cur + w; if (g.measureText(nx).width > maxW && cur.trim()) { out.push({ s: cur.replace(/\s+$/, ''), start }); start = i; cur = w.replace(/^\s+/, ''); if (cur !== w) start += w.length - cur.length; } else cur = nx; i += w.length; }
  if (cur) out.push({ s: cur, start }); return out;
}
// 기사 발췌 카드 (재조판). hl 구절은 빨간 형광으로 왼쪽에서 오른쪽으로 칠함
function paper(t, t0, x, y, w, d, opt = {}) {
  const a = inA(t, t0, opt.until); if (a <= .01) return 0;
  const pad = 30, fT = `700 ${opt.ts || 30}px ${KR}`, fB = `500 ${opt.bs || 27}px ${SERIF}`, iw = w - pad * 2;
  const tl = wrap(d.title || '', fT, iw), body = (d.lines || []).map(s => wrap(s, fB, iw));
  const lhT = (opt.ts || 30) * 1.42, lhB = (opt.bs || 27) * 1.62;
  const h = pad + 34 + tl.length * lhT + 16 + body.reduce((s, b) => s + b.length * lhB + 10, 0) + pad - 10;
  rect(x, y, w, h, C.paper, null, a);
  text(`기사 발췌 · ${d.site} · ${d.date}`, x + pad, y + pad + 14, `400 19px ${MONO}`, 'rgba(29,29,27,.62)', a, 'left', false);
  const hlP = opt.hlT != null ? eo(seg(t, opt.hlT, opt.hlT + .7)) : 0;
  const drawBlock = (lines, font, lh, y0) => {
    lines.forEach((ln, li) => {
      const yy = y0 + li * lh;
      if (hlP > 0) for (const ph of d.hl || []) {
        let idx = (lines.full || '').indexOf(ph); if (idx < 0) continue;
        const s0 = Math.max(idx, ln.start), s1 = Math.min(idx + ph.length, ln.start + ln.s.length); if (s1 <= s0) continue;
        g.font = font; const x0 = x + pad + g.measureText(ln.s.slice(0, s0 - ln.start)).width, x1 = x + pad + g.measureText(ln.s.slice(0, s1 - ln.start)).width;
        g.globalAlpha = a * .6; g.globalCompositeOperation = 'multiply'; g.fillStyle = C.acc; g.fillRect(x0 - 2, yy - lh * .62, (x1 - x0 + 4) * hlP, lh * .78); g.globalCompositeOperation = 'source-over'; g.globalAlpha = 1;
      }
      text(ln.s, x + pad, yy, font, C.ink, a);
    });
  };
  tl.full = d.title || ''; let yy = y + pad + 34 + lhT * .8;
  drawBlock(tl, fT, lhT, yy); yy += tl.length * lhT + 16;
  body.forEach((b, i) => { b.full = d.lines[i]; drawBlock(b, fB, lhB, yy + lhB * .55); yy += b.length * lhB + 10; });
  flash(t, t0, x, y, w, h); return h;
}
function panel(t, t0, x, y, w, h, opt = {}) { const a = inA(t, t0, opt.until); if (a <= .01) return 0; rect(x, y, w, h, C.panel, opt.dash ? C.acc : C.hair, a, 1, opt.dash); flash(t, t0, x, y, w, h); return a; }
function readout(t, t0, s, sub, x = 60, y = 150, until) { const a = inA(t, t0, until); if (a <= .01) return; text(s, x, y, `600 84px ${MONO}`, C.text, a); if (sub) text(sub, x + 4, y + 40, `400 22px ${MONO}`, C.sec, a); flash(t, t0, x, y - 76, width(s, `600 84px ${MONO}`), 90); }
function heading(t, t0, s, x, y, size = 64, color = C.text, until) { const a = inA(t, t0, until); if (a <= .01) return 0; const w = text(s, x, y, `700 ${size}px ${KR}`, color, a); flash(t, t0, x, y - size, w, size * 1.2); return w; }
function lower3(t, t0, name, sub, x, y, until) { const a = inA(t, t0, until); if (a <= .01) return; rect(x, y - 44, 8, 64, C.acc, null, a); text(name, x + 26, y, `700 44px ${KR}`, C.text, a); if (sub) text(sub, x + 28, y + 34, `400 22px ${MONO}`, C.sec, a); flash(t, t0, x, y - 46, 520, 86); }
function quoteCard(t, t0, s, by, x, y, w, until, hlT) {
  const a = inA(t, t0, until); if (a <= .01) return 0; const f = `500 42px ${SERIF}`, ls = wrap(s, f, w - 80); const h = 70 + ls.length * 64 + 60;
  rect(x, y, w, h, C.panel, C.hair, a); text('“', x + 26, y + 70, `500 80px ${SERIF}`, C.acc, a, 'left', false);
  ls.forEach((l, i) => text(l.s, x + 56, y + 92 + i * 64, f, C.text, a));
  const hp = hlT != null ? eo(seg(t, hlT, hlT + .6)) : 0; if (hp > 0) line([[x + 56, y + 108 + (ls.length - 1) * 64], [x + 56 + (w - 120) * hp, y + 108 + (ls.length - 1) * 64]], a, C.acc, 3);
  tag(x + 56, y + h - 18, by, a); flash(t, t0, x, y, w, h); return h;
}
function chip(t, t0, s, x, y, opt = {}) { const a = inA(t, t0, opt.until); if (a <= .01) return [x, y, 0, 0]; const f = `${opt.weight || 500} ${opt.size || 30}px ${KR}`, w = width(s, f) + 40, h = (opt.size || 30) + 30;
  rect(x, y, w, h, opt.fill || C.panel, opt.stroke || C.hair, a, opt.lw || 1, opt.dash); text(s, x + 20, y + h / 2 + (opt.size || 30) * .36, f, opt.color || C.text, a); flash(t, t0, x, y, w, h); return [x, y, w, h]; }
function tick(x, y, a) { if (a <= .01) return; rect(x, y, 34, 34, C.acc, null, a); line([[x + 8, y + 18], [x + 15, y + 25], [x + 27, y + 10]], a, '#fff', 3.5); }
function cross(x, y, a, s = 34) { if (a <= .01) return; rect(x, y, s, s, null, C.acc, a, 2.5); line([[x + 9, y + 9], [x + s - 9, y + s - 9]], a, C.acc, 3); line([[x + s - 9, y + 9], [x + 9, y + s - 9]], a, C.acc, 3); }
// 무전 파형 (schematic)
function wave(t, t0, x, y, w, amp, color, dur = 1.2, seed = 1, a0 = 1) {
  const p = seg(t, t0, t0 + dur); if (p <= 0) return; g.globalAlpha = a0; g.strokeStyle = color; g.lineWidth = 2; g.beginPath();
  const n = Math.floor(240 * p); for (let i = 0; i <= n; i++) { const u = i / 240, xx = x + u * w; const env = Math.sin(Math.PI * u) ** .6; const yy = y + amp * env * (Math.sin(u * 60 + seed + t * 4) * .6 + (hash(i * 3.1 + seed + Math.floor(t * 12)) - .5) * .8); i ? g.lineTo(xx, yy) : g.moveTo(xx, yy); }
  g.stroke(); g.globalAlpha = 1;
}
// 일반 무전기 선화 (schematic, 특정 소품 아님)
function radio(t, t0, x, y, s = 1, until) {
  const a = inA(t, t0, until); if (a <= .01) return; g.globalAlpha = a; g.strokeStyle = C.text; g.lineWidth = 2.2;
  g.beginPath(); g.roundRect(x, y + 90 * s, 150 * s, 300 * s, 18 * s); g.stroke();
  g.beginPath(); g.moveTo(x + 30 * s, y + 90 * s); g.lineTo(x + 30 * s, y); g.stroke();
  g.beginPath(); g.roundRect(x + 22 * s, y - 6 * s, 16 * s, 24 * s, 4 * s); g.stroke();
  for (let i = 0; i < 7; i++) { g.beginPath(); g.moveTo(x + 30 * s, y + (130 + i * 16) * s); g.lineTo(x + 120 * s, y + (130 + i * 16) * s); g.stroke(); }
  g.beginPath(); g.roundRect(x + 30 * s, y + 260 * s, 90 * s, 50 * s, 6 * s); g.stroke();
  g.beginPath(); g.arc(x + 110 * s, y + 105 * s, 8 * s, 0, 7); g.stroke();
  g.globalAlpha = 1; const blink = Math.floor(t * 2) % 2 === 0 ? 1 : .25; rect(x + 108 * s, y + 340 * s, 14 * s, 14 * s, C.acc, null, a * blink);
  text('무전기 · schematic', x, y + 430 * s, `400 18px ${MONO}`, C.tick, a, 'left', false); flash(t, t0, x - 10, y - 10, 170 * s, 420 * s);
}

// ———————— 장면 배치 ————————
const SECTIONS = [];
const ORDER = CUES.reduce((a, c) => (a.includes(c.g) ? a : [...a, c.g]), []);
const nextT0 = id => { const i = ORDER.indexOf(id); return i + 1 < ORDER.length ? S(ORDER[i + 1]).t0 - .05 : DUR + 1; };
const sec = (k, fn) => SECTIONS.push({ t0: S(k).t0 - .05, fn });
// 드라마 장면 패널: 페이지는 테두리와 출처만 그리고, 장면은 ffmpeg가 이 자리에 얹는다
const P = { x: 580, y: 120, w: 1280, h: 720 };
function footPanel(t, t0) { const a = inA(t, t0); rect(P.x - 1, P.y - 1, P.w + 2, P.h + 2, '#000', C.hair, a); tag(P.x, P.y - 14, 'tvN 〈시그널〉(2016) · 장면 인용 · 원음 없음', a); }
const LX = 60;
sec('hook', t => {
  footPanel(t, S('hook').t0);
  const a = inA(t, S('hook').t0 + .2); if (a > .01) { text('“거기도', LX, 360, `500 64px ${SERIF}`, C.text, a); text('그럽니까?”', LX, 450, `500 64px ${SERIF}`, C.text, a); tag(LX, 500, '이재한의 대사', a); }
  lower3(t, Ln('hook', 2).t0, '조진웅', '배우 · 이재한 역', LX, 680);
});
sec('open', t => {
  readout(t, S('open').t0, '2026.12.07 22:00', 'tvN · 「두번째 시그널」 1회', 60, 170);
  paper(t, S('open').t0 + .3, 980, 120, 860, clip(0), { hlT: Ln('open', 1).t0 + .4 });
  const a = inA(t, Ln('open', 1).t0); if (a > .01) { text('1년 전 은퇴한 배우', 60, 420, `700 56px ${KR}`, C.text, a); text('편집 없이 출연', 60, 500, `700 56px ${KR}`, C.acc, a); flash(t, Ln('open', 1).t0, 60, 360, 560, 160); }
  heading(t, Ln('open', 2).t0, '형사 이재한, 그리고 배우 조진웅의 1년', 60, 800, 54);
});
sec('radio', t => {
  footPanel(t, S('radio').t0);
  heading(t, S('radio').t0 + .2, '시그널', LX, 230, 72);
  const a = inA(t, S('radio').t0 + .5); text('2016.01.22 – 03.12', LX, 290, `600 30px ${MONO}`, C.sec, a); text('tvN · 16부작', LX, 336, `400 26px ${MONO}`, C.sec, a);
  chip(t, Ln('radio', 1).t0, '극본 김은희', LX, 400, { size: 30 }); chip(t, Ln('radio', 1).t0 + .3, '연출 김원석', LX, 480, { size: 30 });
  radio(t, Ln('radio', 2).t0, LX + 60, 600, .55);
});
sec('two', t => {
  footPanel(t, S('two').t0);
  lower3(t, S('two').t0 + .1, '박해영', '이제훈 · 현재의 프로파일러', LX, 260);
  lower3(t, S('two').t0 + .8, '이재한', '조진웅 · 과거의 형사', LX, 400);
  const a = inA(t, S('two').t0 + .8); wave(t, S('two').t0 + 1.0, LX + 20, 320, 420, 16, C.acc, 1.0, 3, a);
  chip(t, Ln('two', 1).t0, '미제사건을 함께 푼다', LX, 470, { size: 28 });
  lower3(t, Ln('two', 2).t0, '차수현', '김혜수 · 두 시간을 잇는 형사', LX, 640);
});
sec('cases', t => {
  footPanel(t, S('cases').t0); heading(t, S('cases').t0, '사건들', LX, 230, 64);
  [[0, '어린이 유괴 사건'], [1, '경기남부 연쇄살인'], [1, '대도 사건'], [1, '홍원동 사건'], [1, '인주 사건']].forEach(([m, s], i) => chip(t, Ln('cases', m).t0 + (i ? (i - 1) * .7 : .2), s, LX, 290 + i * 96, { size: 30 }));
  const a = inA(t, Ln('cases', 2).t0); if (a > .01) text('실제 사건을 떠올리게 한 이야기', LX, 800, `500 28px ${KR}`, C.acc, a);
});
sec('jaehan', t => {
  footPanel(t, S('jaehan').t0); heading(t, S('jaehan').t0, '형사 이재한', LX, 230, 64);
  [[1, '돈도 배경도 없는 사람 편'], [2, '윗선의 압력에도 수사'], [3, '끝까지 진실을 쫓는다']].forEach(([m, s], i) => chip(t, Ln('jaehan', m).t0, s, LX, 300 + i * 110, { size: 30, stroke: i === 0 ? C.acc : C.hair }));
});
sec('success', t => {
  footPanel(t, S('success').t0);
  const a = inA(t, S('success').t0 + .2); if (a > .01) { text('5.4%', LX, 300, `600 76px ${MONO}`, C.sec, a); text('→', LX + 220, 296, `600 60px ${MONO}`, C.sec, a); }
  const b = inA(t, S('success').t0 + 1.6); if (b > .01) text('12.5%', LX, 400, `600 96px ${MONO}`, C.acc, b);
  tag(LX, 450, '닐슨코리아 · 1회 → 최종회', inA(t, S('success').t0 + .2));
  chip(t, Ln('success', 1).t0, '백상예술대상 3관왕', LX, 520, { size: 30 });
  chip(t, Ln('success', 2).t0, 'tvN10 어워즈 대상 · 조진웅', LX, 620, { size: 30, stroke: C.acc });
});
sec('report', t => {
  readout(t, S('report').t0, '2025.12.05', '보도 · 디스패치 (경향신문 인용)', 60, 170);
  paper(t, S('report').t0 + .3, 60, 280, 820, clip(8), { hlT: Ln('report', 1).t0 + .4 });
  const X = 980; const a = inA(t, Ln('report', 1).t0); text('보도된 내용', X, 250, `700 40px ${KR}`, C.text, a); tag(X, 290, '의혹 · 보도 기준', a);
  [[1, '고교 시절 중범죄로 소년보호처분'], [2, '차량 절도 · 무면허 운전'], [2, '성폭행 연루 의혹']].forEach(([m, s], i) => chip(t, Ln('report', m).t0 + (i === 2 ? 1.2 : .2), s, X, 330 + i * 110, { size: 32, stroke: i === 2 ? C.acc : C.hair, dash: i === 2 ? [8, 6] : null }));
});
sec('agency', t => {
  heading(t, S('agency').t0, '소속사의 답', 60, 150, 56); tag(64, 200, '경향신문 · 2025.12.07', inA(t, S('agency').t0));
  [['보도', '소년보호처분 의혹 · 범죄 연루 의혹', S('agency').t0 + .1, C.sec], ['인정', '“미성년 시절 잘못한 행동이 있었던 것은 사실”', S('agency').t0 + .6, C.text], ['부인', '“성폭행 관련 행위와는 무관”', Ln('agency', 1).t0, C.text]].forEach(([h, s, ti, col], i) => {
    const x = 60 + i * 610, y = 280, w = 580, a = panel(t, ti, x, y, w, 360); if (!a) return;
    text(h, x + 30, y + 64, `700 44px ${KR}`, i === 0 ? C.sec : C.acc, a); if (i === 1) tick(x + w - 64, y + 34, a); if (i === 2) cross(x + w - 64, y + 34, a);
    wrap(s, `500 34px ${SERIF}`, w - 60).forEach((l, j) => text(l.s, x + 30, y + 140 + j * 52, `500 34px ${SERIF}`, col, a));
  });
});
sec('retire', t => {
  readout(t, S('retire').t0, '2025.12.06', '보도 다음 날 · 조진웅 입장문', 60, 170);
  quoteCard(t, Ln('retire', 1).t0 - .2, OLD[11].card.text, '입장문 · 경향신문 2025.12.07 보도', 60, 290, 1100, undefined, Ln('retire', 1).t0 + .6);
  const a2 = inA(t, Ln('retire', 1).t0 + 1.6); if (a2 > .01) { text('21', 1300, 560, `600 260px ${MONO}`, C.acc, a2); text('년', 1660, 560, `700 80px ${KR}`, C.acc, a2); line([[1300, 650], [1820, 650]], a2, C.hair, 2); text('2004 데뷔', 1300, 690, `400 22px ${MONO}`, C.sec, a2); text('2025 은퇴', 1820, 690, `400 22px ${MONO}`, C.acc, a2, 'right'); flash(t, Ln('retire', 1).t0 + 1.6, 1290, 330, 540, 380); }
});
sec('debate', t => {
  heading(t, S('debate').t0, '장발장 논쟁', 60, 150, 56);
  tag(64, 230, '주장', inA(t, Ln('debate', 1).t0)); paper(t, Ln('debate', 1).t0, 60, 250, 860, clip(13), { hlT: Ln('debate', 1).t0 + .8, bs: 25, ts: 28 });
  tag(1004, 230, '반박', inA(t, Ln('debate', 2).t0)); paper(t, Ln('debate', 2).t0, 1000, 250, 860, clip(15), { hlT: Ln('debate', 2).t0 + .8, bs: 25, ts: 28 });
  const a = inA(t, Ln('debate', 3).t0); if (a > .01) { text('교화', 560, 880, `700 96px ${KR}`, C.text, a); text('vs', 830, 870, `600 40px ${MONO}`, C.sec, a); text('징벌', 960, 880, `700 96px ${KR}`, C.acc, a); flash(t, Ln('debate', 3).t0, 540, 770, 640, 140); }
});
sec('s2', t => {
  const poster = t >= Ln('s2', 3).t0 - .05;
  if (!poster) {
    readout(t, S('s2').t0, '2025.12 → 2026.11.06', '「두번째 시그널」 · tvN 개국 20주년 특별기획', 60, 170);
    [['촬영', 'done'], ['후반 작업', 'stop'], ['방영', 'stop']].forEach(([s, st], i) => { const x = 60 + i * 400, y = 300, a = panel(t, S('s2').t0 + .3 + i * .3, x, y, 340, 150); if (!a) return; text(s, x + 30, y + 92, `700 44px ${KR}`, C.text, a); if (st === 'done') tick(x + 270, y + 58, a); });
    const pa = inA(t, Ln('s2', 1).t0); if (pa > .01) { rect(730, 345, 20, 56, C.acc, null, pa); rect(760, 345, 20, 56, C.acc, null, pa); chip(t, Ln('s2', 1).t0, '방영 무기한 연기', 60, 520, { size: 40, weight: 700, stroke: C.acc, color: C.acc, lw: 3 }); }
    const bx = 1320; [[Ln('s2', 2).t0, 'AI 인물 교체 테스트'], [Ln('s2', 2).t0 + 1.4, '연기 · 서사 흐름에 한계'], [Ln('s2', 2).t0 + 2.8, '최종 적용 안 함']].forEach(([ti, s], i) => { const y = 300 + i * 150; chip(t, ti, s, bx, y, { size: 32, stroke: i === 2 ? C.acc : C.hair, color: i === 2 ? C.acc : C.text }); if (i) line([[bx + 40, y - 50], [bx + 40, y]], inA(t, ti), C.hair, 2); });
    tag(bx, 280, 'iMBC 연예 · 2026.11.06', inA(t, Ln('s2', 2).t0));
  } else {
    readout(t, Ln('s2', 3).t0, '2026.12.03', '캐릭터 포스터 공개 · 주간경향 보도', 60, 170);
    ['김혜수', '이제훈', '안재홍', '조진웅'].forEach((n, i) => { const x = 100 + i * 440, y = 280, miss = i === 3; const a = panel(t, Ln('s2', 3).t0 + i * .2, x, y, 360, 420, { dash: miss ? [10, 8] : null }); if (!a) return; text(miss ? '없음' : '포스터', x + 180, y + 200, `400 22px ${MONO}`, miss ? C.acc : C.tick, a, 'center', false); text(n, x + 180, y + 380, `700 40px ${KR}`, miss ? C.acc : C.text, a, 'center'); if (miss) cross(x + 163, y + 230, a, 34); });
    chip(t, Ln('s2', 3).t0 + 1.6, '제작발표회 · 열리지 않음', 100, 770, { size: 34, stroke: C.acc });
  }
});
sec('rating', t => {
  readout(t, S('rating').t0, '2026.12.07', '1·2회 연속 방송', 60, 170); tag(64, 250, '닐슨코리아 · 전국 유료플랫폼 (일간스포츠 보도)', inA(t, S('rating').t0));
  const items = OLD[23].card.items, X = 640, Wb = 1100, maxV = 14;
  items.forEach(([n, v], i) => { const ti = i < 2 ? S('rating').t0 + .3 + i * .4 : i === 2 ? S('rating').t0 + 1.2 : Ln('rating', 1).t0; const a = inA(t, ti); if (a <= .01) return;
    const y = 330 + i * 130, p = eo(seg(t, ti, ti + .7)), hot = i < 2; text(n, X - 30, y + 52, `500 32px ${KR}`, hot ? C.text : C.sec, a, 'right');
    rect(X, y + 14, Wb * v / maxV * p, 56, hot ? C.acc : '#3A3F46', null, a); text(v.toFixed(1) + '%', X + Wb * v / maxV * p + 20, y + 56, `600 40px ${MONO}`, hot ? C.acc : C.text, a); flash(t, ti, X, y + 14, Wb * v / maxV, 56); });
  if (t > Ln('rating', 1).t0 + .6) { const a = inA(t, Ln('rating', 1).t0 + .6); const xh = X + Wb * 12.5 / maxV / 2; line([[xh, 300], [xh, 860]], a, C.acc, 2, eo(seg(t, Ln('rating', 1).t0 + .6, Ln('rating', 1).t0 + 1.2)), [10, 8]); text('시즌 1 최종회의 절반', xh + 14, 880, `500 30px ${KR}`, C.acc, a); }
});
sec('react', t => {
  heading(t, S('react').t0, '엇갈린 반응', 60, 150, 56);
  let a = panel(t, S('react').t0 + .1, 60, 230, 880, 520); if (a) text('비판', 100, 300, `700 44px ${KR}`, C.acc, a);
  chip(t, S('react').t0 + .3, '정의로운 형사 역할에 몰입하기 어렵다', 100, 350, { size: 32 }); tag(104, 450, '머니투데이 2026.12.08', inA(t, S('react').t0 + .3));
  a = panel(t, Ln('react', 1).t0, 980, 230, 880, 520); if (a) text('작품은 작품으로', 1020, 300, `700 44px ${KR}`, C.text, a);
  chip(t, Ln('react', 1).t0 + .2, '10년을 기다린 작품', 1020, 350, { size: 32 }); chip(t, Ln('react', 1).t0 + .6, '김혜수 · 이제훈, 작품을 봐야', 1020, 470, { size: 32 }); tag(1024, 570, '시청자 반응 (보도 인용)', inA(t, Ln('react', 1).t0 + .6));
});
sec('end', t => {
  footPanel(t, S('end').t0); heading(t, S('end').t0, '다시, 무전기', LX, 230, 60);
  chip(t, Ln('end', 1).t0, '드라마: 과거를 바꿀 기회', LX, 320, { size: 30 });
  chip(t, Ln('end', 2).t0, '현실: 과거는 바뀌지 않는다', LX, 420, { size: 30, stroke: C.acc, color: C.acc });
});
sec('concl', t => {
  footPanel(t, S('concl').t0);
  text('결론', LX, 230, `700 40px ${KR}`, C.acc, inA(t, S('concl').t0));
  heading(t, S('concl').t0 + .4, '과거에서 온 신호로', LX, 330, 50); heading(t, S('concl').t0 + .4, '시작하는 드라마,', LX, 400, 50);
  heading(t, Ln('concl', 1).t0, '이번엔 주인공의 과거가', LX, 520, 50); heading(t, Ln('concl', 1).t0 + 1.0, '먼저 신호를 보냈다', LX, 590, 50, C.acc);
  wave(t, Ln('concl', 1).t0 + 1.4, LX, 680, 480, 20, C.acc, 1.6, 11);
  const a = inA(t, Ln('concl', 2).t0); if (a > .01) text('남은 판단은 시청자의 몫', LX, 790, `500 32px ${KR}`, C.sec, a);
});
// ———————— 자막 ————————
const FS = `700 36px ${KR}`, SUBS = [];
for (const c of CUES) {
  const words = c.text.split(' '), parts = []; let cur = '';
  for (const wd of words) { const nx = cur ? cur + ' ' + wd : wd; if (width(nx, FS) > 1500 && cur) { parts.push(cur); cur = wd; } else cur = nx; } parts.push(cur);
  const tot = parts.reduce((s, p) => s + p.length, 0); let tt = c.t0; for (const p of parts) { const d = (c.t1 - c.t0) * p.length / tot; SUBS.push({ text: p, t0: tt, t1: tt + d }); tt += d; }
}
function subtitles(t) {
  for (let j = 0; j < SUBS.length; j++) { const c = SUBS[j], nx = SUBS[j + 1]; const end = nx ? Math.min(Math.max(c.t1 + .3, c.t0 + 1.0), nx.t0) : c.t1 + .6;
    if (t < c.t0 || t >= end) continue; g.save(); g.shadowColor = 'rgba(0,0,0,.95)'; g.shadowBlur = 10; text(c.text, W / 2, 1000, FS, C.text, 1, 'center', false); g.restore(); }
}

// 소리 사건: 장면 요소가 들어올 때(종이·클릭), 강조선(연필), 장 전환(쿵)
for (const k of ORDER) ev(S(k).t0, 'cut');
for (const k of ['open', 'report', 'debate']) ev(S(k).t0 + .4, 'paper');
for (const k of ['open', 'report', 'retire', 's2', 'rating']) ev(S(k).t0, 'readout');

window.DUR = DUR;
window.render = t => { g.clearRect(0, 0, W, H); g.fillStyle = C.ground; g.fillRect(0, 0, W, H); TXT = [];
  let cur = SECTIONS[0]; for (const s of SECTIONS) if (t >= s.t0) cur = s; cur.fn(t); subtitles(t); };
window.TEXTS = t => { window.render(t); return TXT; };
window.EV = EV.sort((a, b) => a.t - b.t);
window.render(0);
window.READY = true;
