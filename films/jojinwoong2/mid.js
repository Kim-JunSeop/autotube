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
