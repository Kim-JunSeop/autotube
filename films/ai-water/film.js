// AI가 마시는 물 — Data Physicalization, 1080×1920 쇼츠
// render(t): 물 조각·아크릴 판이 시간에 따라 쌓이고(결정적), 카메라 키프레임, 2D 오버레이(읽기 표시·판정·자막)
import * as THREE from 'three';
import { RGBELoader } from 'three/addons/loaders/RGBELoader.js';
import { clamp, seg, eo, ei, lerp, hash, track } from '/core/lib.js';

const W = 1080, H = 1920;
const Q = new URLSearchParams(location.search);
const LITE = Q.get('lite') === '1';
const INK = '#1c1d20', INK2 = 'rgba(28,29,32,.62)', ACC = '#d4521c', BGC = '#c4beb4';
const KR = '"Noto Sans KR"', NUM = 'Inter', MONO = '"IBM Plex Mono"';

// ———————— 대사 타이밍 (out/cues.json: 음성 파일 길이로 만든 실제 타이밍) ————————
const LINES = [
  'AI한테 질문 하나 하면, 물이 얼마나 들까요?',
  '오픈AI는 질문 1개에 0.32mL라고 밝혔습니다.',
  '티스푼으로 치면 15분의 1 정도죠.',
  '그런데 2023년 미국 연구는, 질문 20개에서 50개에 물 500mL가 든다고 계산했습니다.',
  '질문 50개로 맞춰 보면, 16mL 대 500mL.',
  '30배가 넘게 차이가 납니다.',
  '차이는 계산 범위입니다.',
  '연구 쪽은 발전소가 전기를 만들 때 쓰는 물까지 셌거든요.',
  '이번엔 회사 하나를 볼까요?',
  '구글은 2024년에 물 81억 갤런을 썼습니다.',
  '2025년엔 109억 갤런, 1년 새 34% 늘었습니다.',
  '질문 하나는 작아도, 모이면 이만큼 쌓입니다.',
  '그래서 중요한 건, 그 물이 어느 동네에서 나오느냐입니다.',
];
let CUES = null;
try { const r = await fetch('out/cues.json'); if (r.ok) CUES = await r.json(); } catch (e) {}
if (!CUES) { let t = .4; CUES = LINES.map((text, i) => { const d = .9 + text.length * .085, c = { i, text, t0: t, t1: t + d }; t += d + .35; return c; }); }
const L = i => CUES[i];
const END_HOLD = 1.6;
const DUR = +(L(12).t1 + END_HOLD).toFixed(3);

// ———————— 세트 치수 ————————
const A = { x: 0, z: 2.0, w: 1.5, d: .8, h: .06 }, YA = A.h;        // 앞 돌판: 1장 = 10mL
const B = { x: 0, z: -1.2, w: 2.7, d: 1.45, h: .1 }, YB = B.h;     // 뒤 호두나무판: 1개 = 1억 갤런
const PA = .32, THA = .02, PB = .62, THB = .026, BRASS_EVERY = 10;
const DROP = { x: 0, z: 2.27, r: .055, h: .008 };
const PUCK = { x: 0, z: -.76, r: .34, h: .05 };
const PUCK_YAW = Q.has('py') ? +Q.get('py') : 1.5;
const STACKS = {
  oa:  { base: A, x: -.38, z: A.z, size: PA, th: THA, n: 2,   mat: 'frost', y0: YA },   // 오픈AI 기준 16mL (질문 50개)
  re:  { base: A, x: .38,  z: A.z, size: PA, th: THA, n: 50,  mat: 'teal',  y0: YA },   // 연구 기준 500mL (질문 50개)
  g24: { base: B, x: -.72, z: B.z, size: PB, th: THB, n: 81,  mat: 'frost', y0: YB },   // 구글 2024 81억 갤런
  g25: { base: B, x: .72,  z: B.z, size: PB, th: THB, n: 109, mat: 'teal',  y0: YB },   // 구글 2025 109억 갤런
};

// ———————— 쌓는 일정 (놓인 시각은 시간의 순수 함수) ————————
const T = {
  drop: L(0).t0 + .35,
  re: [L(3).t0 + .5, Math.max(L(3).t1 - .2, L(3).t0 + 2.6)],
  oa: L(4).t0 + .25,
  suck: L(8).t0 - .45,
  g24: [L(9).t0 + .15, L(9).t0 + 1.9],
  g25c: [L(10).t0 + .05, L(10).t0 + 1.0],
  feedStep: .07,
  puck: L(12).t0 + 1.0,
};
const PIECES = [], EVENTS = [];
function cascade(s, key, t0, t1, n0 = 0, n1 = s.n) {
  for (let k = n0; k < n1; k++) {
    const land = t0 + (t1 - t0) * Math.pow((k - n0 + 1) / (n1 - n0), .85);
    PIECES.push({ s, key, k, land, t0: land - .12, mode: 'c' });
  }
}
cascade(STACKS.re, 're', ...T.re);
for (let k = 0; k < 2; k++) PIECES.push({ s: STACKS.oa, key: 'oa', k, land: T.oa + k * .28, t0: T.oa + k * .28 - .4, mode: 'd' });
cascade(STACKS.g24, 'g24', ...T.g24);
cascade(STACKS.g25, 'g25', ...T.g25c, 0, 81);
T.feed0 = T.g25c[1] + .45;
for (let k = 81; k < 109; k++) { const t0 = T.feed0 + (k - 81) * T.feedStep; PIECES.push({ s: STACKS.g25, key: 'g25', k, t0, land: t0 + .38, mode: 'd' }); }
T.feedEnd = T.feed0 + 27 * T.feedStep + .38;
for (const p of PIECES) {
  p.brass = (p.k + 1) % BRASS_EVERY === 0;
  const id = p.k + { oa: 0, re: 100, g24: 300, g25: 500 }[p.key];
  p.jx = (hash(id * 1.31) - .5) * .006; p.jz = (hash(id * 2.17) - .5) * .006; p.ja = (hash(id * 3.7) - .5) * .03;
  p.shade = .92 + hash(id * 5.3) * .1;
  const big = p.s.base === B;
  EVENTS.push({ t: +p.land.toFixed(3), type: p.brass ? 'brass' : p.s.mat === 'teal' ? 'acr' : 'frost', big, feed: p.mode === 'd' });
}
const landed = (key, t) => { let c = 0; for (const p of PIECES) if (p.key === key && p.land <= t) c++; return c; };
const topOf = (key, t) => { const s = STACKS[key]; return s.y0 + landed(key, t) * s.th; };

// ———————— 렌더러 ————————
await Promise.all([`500 48px ${KR}`, `700 64px ${KR}`, `200 150px ${NUM}`, `300 60px ${NUM}`, `400 24px ${MONO}`, `500 26px ${MONO}`]
  .map(f => document.fonts.load(f, '가나다라마바사아자차카타파하 0123456789.%mL억갤런놋쇠장개질문오픈AI연구구글발표기준계산범위')));
const allText = LINES.join('') + '질문개오픈발표기준티스푼의연구리버사이드놋쇠장억갤런구글년차이계산범위방법비공개발전소물까지포함배넘게어디서마시는?·=~()+%';
await document.fonts.load(`500 48px ${KR}`, allText); await document.fonts.load(`700 64px ${KR}`, allText);
await document.fonts.ready;

const renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
renderer.setPixelRatio(1); renderer.setSize(W, H);
renderer.toneMapping = THREE.NeutralToneMapping; renderer.toneMappingExposure = 1.06;
renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
document.getElementById('stage').appendChild(renderer.domElement);
const scene = new THREE.Scene(); scene.background = new THREE.Color(BGC); scene.fog = new THREE.Fog(new THREE.Color(BGC), 14, 30);
const camera = new THREE.PerspectiveCamera(40, W / H, .03, 60);

const hdr = await new RGBELoader().loadAsync('/core/assets/polyhaven/photo_studio_loft_hall_2k.hdr');
hdr.mapping = THREE.EquirectangularReflectionMapping;
scene.environment = hdr; scene.environmentIntensity = .75; scene.environmentRotation = new THREE.Euler(0, 1.2, 0);
const key = new THREE.DirectionalLight('#fff1dc', 3.0); key.position.set(-5.5, 4.2, 3.2); key.castShadow = true;
key.shadow.mapSize.set(LITE ? 1024 : 2048, LITE ? 1024 : 2048);
Object.assign(key.shadow.camera, { left: -3.6, right: 3.6, top: 4.2, bottom: -3.6, near: .5, far: 18 });
key.shadow.bias = -.00015; key.shadow.normalBias = .004; key.shadow.radius = 3;
key.target.position.set(0, .8, .3);
const rim = new THREE.DirectionalLight('#b9d2ff', 2.0); rim.position.set(5, 3, -5);
const rim2 = new THREE.DirectionalLight('#c6dbff', 1.0); rim2.position.set(4.5, 2.4, 6);
const topL = new THREE.DirectionalLight('#eef2f8', .45); topL.position.set(1.5, 8, 3);
scene.add(key, key.target, rim, rim2, topL);

const TL = new THREE.TextureLoader();
const tex = async (u, srgb, rx, ry) => { const t = await TL.loadAsync(u); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 8; t.repeat.set(rx, ry); if (srgb) t.colorSpace = THREE.SRGBColorSpace; return t; };
const [wD, wN, wR] = await Promise.all([tex('/core/assets/polyhaven/walnut_diff.jpg', true, 1.4, .8), tex('/core/assets/polyhaven/walnut_nor.jpg', false, 1.4, .8), tex('/core/assets/polyhaven/walnut_rough.jpg', false, 1.4, .8)]);

const floor = new THREE.Mesh(new THREE.PlaneGeometry(80, 80), new THREE.MeshStandardMaterial({ color: '#bfb8ad', roughness: .95 }));
floor.rotation.x = -Math.PI / 2; floor.receiveShadow = true; scene.add(floor);

// 받침대 상판 각인 (선·라벨을 캔버스로 그려 알파 맵으로)
function inlay(base, draw, color) {
  const C = 2048, c = document.createElement('canvas'); c.width = C; c.height = Math.round(C * base.d / base.w);
  const x = c.getContext('2d'); x.strokeStyle = x.fillStyle = '#fff';
  const px = (wx, wz) => [(wx - base.x + base.w / 2) / base.w * c.width, (wz - base.z + base.d / 2) / base.d * c.height];
  draw(x, px, c.width / base.w);
  const t = new THREE.CanvasTexture(c); t.anisotropy = 8;
  const m = new THREE.Mesh(new THREE.PlaneGeometry(base.w, base.d), new THREE.MeshStandardMaterial({ color, alphaMap: t, transparent: true, roughness: .55, polygonOffset: true, polygonOffsetFactor: -2, depthWrite: false }));
  m.rotation.x = -Math.PI / 2; m.position.set(base.x, base.h + .0005, base.z); m.receiveShadow = true; scene.add(m);
}
const slab = (base, top, side) => { const m = new THREE.Mesh(new THREE.BoxGeometry(base.w, base.h, base.d), [side, side, top, side, side, side]); m.position.set(base.x, base.h / 2, base.z); m.castShadow = m.receiveShadow = true; scene.add(m); };
const stone = new THREE.MeshStandardMaterial({ color: '#4a4c4f', roughness: .62, metalness: 0 });
const walnut = new THREE.MeshStandardMaterial({ map: wD, normalMap: wN, roughnessMap: wR, roughness: 1, color: '#a88d78', normalScale: new THREE.Vector2(.6, .6) });
slab(A, stone, stone); slab(B, walnut, walnut);
const sq = (x, px, s, half, dash) => { const [a0, b0] = px(s.x - half, s.z - half), [a1, b1] = px(s.x + half, s.z + half); x.setLineDash(dash || []); x.strokeRect(a0, b0, a1 - a0, b1 - b0); x.setLineDash([]); };
inlay(A, (x, px, u) => {
  x.lineWidth = 3; sq(x, px, STACKS.oa, PA / 2 + .03, [14, 10]); sq(x, px, STACKS.re, PA / 2 + .03);
  x.font = `500 ${Math.round(.05 * u)}px ${MONO}`; x.textAlign = 'center'; x.textBaseline = 'middle';
  let [a, b] = px(STACKS.oa.x, A.z + .3); x.fillText('OPENAI · 50Q', a, b);
  [a, b] = px(STACKS.re.x, A.z + .3); x.fillText('UCR 2023 · 50Q', a, b);
  x.font = `400 ${Math.round(.036 * u)}px ${MONO}`; [a, b] = px(A.x + A.w / 2 - .08, A.z - .34); x.textAlign = 'right'; x.fillText('1 PLATE = 10 mL', a, b);
  x.lineWidth = 2; const [c0, d0] = px(A.x - A.w / 2 + .03, A.z - A.d / 2 + .03), [c1, d1] = px(A.x + A.w / 2 - .03, A.z + A.d / 2 - .03); x.strokeRect(c0, d0, c1 - c0, d1 - d0);
}, '#d9dcdc');
inlay(B, (x, px, u) => {
  x.lineWidth = 4; sq(x, px, STACKS.g24, PB / 2 + .04, [18, 12]); sq(x, px, STACKS.g25, PB / 2 + .04);
  x.font = `500 ${Math.round(.075 * u)}px ${MONO}`; x.textAlign = 'center'; x.textBaseline = 'middle';
  let [a, b] = px(STACKS.g24.x, B.z + .5); x.fillText('2024', a, b);
  [a, b] = px(STACKS.g25.x, B.z + .5); x.fillText('2025', a, b);
  x.font = `400 ${Math.round(.045 * u)}px ${MONO}`; x.textAlign = 'left'; [a, b] = px(B.x - B.w / 2 + .1, B.z - .58); x.fillText('1 BLOCK = 100,000,000 gal', a, b);
  x.lineWidth = 3; const [c0, d0] = px(B.x - B.w / 2 + .05, B.z - B.d / 2 + .05), [c1, d1] = px(B.x + B.w / 2 - .05, B.z + B.d / 2 - .05); x.strokeRect(c0, d0, c1 - c0, d1 - d0);
}, '#efe4cf');

// 재질: 서리 낀 흰 아크릴(적은 쪽·이전 해) / 청록 아크릴(많은 쪽·최근 해) / 놋쇠(10번째)
const MAT = {
  frost: new THREE.MeshPhysicalMaterial({ color: '#cfdde2', roughness: .34, metalness: 0, clearcoat: 1, clearcoatRoughness: .1, sheen: .3, sheenColor: new THREE.Color('#ffffff') }),
  teal: new THREE.MeshPhysicalMaterial({ color: '#79c3c7', roughness: .2, metalness: 0, clearcoat: 1, clearcoatRoughness: .05, specularIntensity: 1, ior: 1.49 }),
  brass: new THREE.MeshStandardMaterial({ color: '#d2b07a', metalness: 1, roughness: .27 }),
};
const groups = {};
for (const p of PIECES) { p.g = (p.brass ? 'brass' : p.s.mat) + (p.s.base === B ? 'B' : 'A'); (groups[p.g] ||= []).push(p); p.idx = groups[p.g].length - 1; }
const meshes = {};
for (const g in groups) {
  const big = g.endsWith('B'), sz = big ? PB : PA, th = big ? THB : THA;
  const m = new THREE.InstancedMesh(new THREE.BoxGeometry(sz, th * .97, sz), MAT[g.slice(0, -1)], groups[g].length);
  m.castShadow = m.receiveShadow = true; m.frustumCulled = false;
  for (const p of groups[g]) m.setColorAt(p.idx, new THREE.Color(p.shade, p.shade, p.shade));
  m.instanceColor.needsUpdate = true; scene.add(m); meshes[g] = m;
}
// 질문 1개 = 0.32mL: 앞쪽 작은 물 조각
const drop = new THREE.Mesh(new THREE.CylinderGeometry(DROP.r, DROP.r, DROP.h, 64), MAT.teal); drop.castShadow = true; scene.add(drop);
// 마지막 물체: 놋쇠 퍽 "어디서?"
const pc = document.createElement('canvas'); pc.width = pc.height = 1024; { const x = pc.getContext('2d');
  x.fillStyle = '#fff'; x.fillRect(0, 0, 1024, 1024); x.strokeStyle = x.fillStyle = '#3b2a12';
  x.lineWidth = 5; x.beginPath(); x.arc(512, 512, 470, 0, 7); x.stroke(); x.lineWidth = 2; x.beginPath(); x.arc(512, 512, 446, 0, 7); x.stroke();
  for (let a = 0; a < 120; a++) { const g = a / 120 * Math.PI * 2, r1 = a % 10 ? 428 : 410; x.lineWidth = a % 10 ? 2 : 4; x.beginPath(); x.moveTo(512 + 446 * Math.sin(g), 512 + 446 * Math.cos(g)); x.lineTo(512 + r1 * Math.sin(g), 512 + r1 * Math.cos(g)); x.stroke(); }
  x.textAlign = 'center'; x.font = `700 230px ${KR}`; x.fillText('어디서?', 512, 600); x.font = `500 50px ${MONO}`; x.fillText('WATER · 2025', 512, 330); }
const ptex = new THREE.CanvasTexture(pc); ptex.colorSpace = THREE.SRGBColorSpace; ptex.anisotropy = 8;
const puck = new THREE.Mesh(new THREE.CylinderGeometry(PUCK.r, PUCK.r, PUCK.h, 128), [MAT.brass, new THREE.MeshStandardMaterial({ color: '#dcbd86', map: ptex, metalness: 1, roughness: .26 }), MAT.brass]);
puck.castShadow = puck.receiveShadow = true; scene.add(puck);

const M4 = new THREE.Matrix4(), QQ = new THREE.Quaternion(), E = new THREE.Euler(), P = new THREE.Vector3(), ONE = new THREE.Vector3(1, 1, 1), ZERO = new THREE.Vector3();
function pose(p, t) {
  if (t < p.t0) return M4.compose(P.set(0, -5, 0), QQ.identity(), ZERO);
  const s = p.s; let y = s.y0 + s.th * (p.k + .5), yaw = p.ja, tilt = 0;
  const u = seg(t, p.t0, p.land);
  if (p.mode === 'c') y += .08 * (1 - eo(u));
  else { const f = Math.pow(1 - u, 5); y += (s.base === B ? .9 : .45) * f; yaw += (hash(p.k * 13.7) > .5 ? 1 : -1) * (.4 + hash(p.k * 2.9) * .3) * f; tilt = (hash(p.k * 5.1) - .5) * .12 * f; }
  P.set(s.x + p.jx, y, s.z + p.jz); QQ.setFromEuler(E.set(tilt, yaw, tilt * .6, 'YXZ')); return M4.compose(P, QQ, ONE);
}
function updateSet(t) {
  for (const p of PIECES) meshes[p.g].setMatrixAt(p.idx, pose(p, t));
  for (const g in meshes) meshes[g].instanceMatrix.needsUpdate = true;
  const u = seg(t, T.drop - .5, T.drop);
  drop.visible = t > T.drop - .5;
  drop.position.set(DROP.x, YA + DROP.h / 2 + .35 * (1 - u * u) + (t > T.drop ? .006 * Math.exp(-(t - T.drop) * 9) * Math.abs(Math.sin((t - T.drop) * 26)) : 0), DROP.z);
  const v = seg(t, T.puck - .55, T.puck);
  puck.visible = t > T.puck - .55;
  let y = YB + PUCK.h / 2 + 2.4 * (1 - v * v); if (t > T.puck) { const b = t - T.puck; y += .014 * Math.exp(-b * 9) * Math.abs(Math.sin(b * 26)); }
  puck.position.set(PUCK.x, y, PUCK.z); puck.rotation.set(0, PUCK_YAW + (1 - eo(v)) * .9, 0);
}

// ———————— 카메라: 한 번의 연속 테이크 [위치 x,y,z, 바라보는 점 x,y,z] ————————
const reTop = STACKS.re.y0 + 50 * THA, g24Top = YB + 81 * THB, g25Top = YB + 109 * THB;
const CAMK = [
  [0, [.15, .19, 2.78, 0, .085, 2.2]],                                             // 1 매크로: 빈 돌판, 물 조각
  [L(2).t1, [.08, .17, 2.64, 0, .075, 2.2]],                                    // 2 천천히 밀고 들어감
  [L(3).t0 + .3, [1.1, .6, 4.2, .3, .25, 2.0]],
  [T.re[1], [1.3, reTop + .75, 4.7, .3, reTop - .5, 2.0]],                        // 3 쌓이는 꼭대기를 따라 상승
  [L(4).t0 + .3, [.6, 1.6, 5.6, 0, .52, 2.0]],                                    // 4 3/4 고정 구도, 두 더미
  [L(5).t1, [.55, 1.58, 5.5, 0, .52, 2.0]],
  [L(6).t0 + .2, [-.85, 1.05, 5.45, 0, .5, 2.0]],                                 // 5 낮게 옆으로 트래킹
  [L(7).t1, [.85, 1.05, 5.45, 0, .5, 2.0]],
  [L(8).t0 + .2, [.6, 1.6, 5.8, 0, .6, 1.2]],
  [L(8).t1 + .3, [1.6, 4.0, 8.2, 0, .9, -.6]],                                    // 6 시그니처: 뒤로·위로 크게 빠지며 받침대 B 공개
  [T.g24[0] + .2, [2.8, 1.6, 3.2, -.55, .85, -1.2]],                              // 7 2024 기둥, 꼭대기를 따라
  [T.g24[1], [2.95, g24Top + .6, 3.45, -.45, g24Top - 1.1, -1.2]],
  [T.g25c[1], [3.9, 2.7, 3.0, .35, 1.6, -1.2]],                                    // 8 2025: 81까지 → 28개 피드
  [T.feedEnd, [4.2, g25Top + .9, 3.3, .3, g25Top - 1.3, -1.2]],
  [L(11).t0 + .4, [3.6, 6.0, 7.2, 0, 1.0, .3]],                                   // 9 전체가 하나의 설치물
  [T.puck - .7, [3.3, 6.3, 6.7, 0, .85, .1]],
  [DUR, [2.8, 6.9, 6.0, 0, .75, -.2]],                                            // 10 퍽 착지 뒤 천천히
];
const CAM = track(CAMK);
function setCamera(t) { const c = CAM(t); camera.position.set(c[0], c[1], c[2]); camera.lookAt(c[3], c[4], c[5]); camera.updateMatrixWorld(); }
const proj = (x, y, z) => { const p = new THREE.Vector3(x, y, z).project(camera); return [(p.x + 1) / 2 * W, (1 - p.y) / 2 * H, p.z]; };

// ———————— 2D 오버레이 ————————
const ov = document.getElementById('ov'), g = ov.getContext('2d');
let TXT = [], REPORT = true;
function text(id, s, x, y, font, color, a = 1, align = 'left', report = s) {
  if (a <= .01) return 0;
  g.globalAlpha = a; g.font = font; g.fillStyle = color; g.textAlign = align; g.fillText(s, x, y);
  const w = g.measureText(s).width, sz = parseFloat(font.split(' ')[1]);
  const x0 = align === 'left' ? x : align === 'right' ? x - w : x - w / 2;
  if (REPORT && a > .5) TXT.push({ id, text: report, x0, y0: y - sz, x1: x0 + w, y1: y + sz * .25 });
  g.globalAlpha = 1; return w;
}
const width = (s, font) => { g.font = font; return g.measureText(s).width; };
function line(pts, a, color = INK, w = 1.6) { if (a <= .01) return; g.globalAlpha = a; g.strokeStyle = color; g.lineWidth = w; g.beginPath(); pts.forEach(([x, y], i) => i ? g.lineTo(x, y) : g.moveTo(x, y)); g.stroke(); g.globalAlpha = 1; }
function dot(x, y, a, color = INK, r = 4) { if (a <= .01) return; g.globalAlpha = a; g.fillStyle = color; g.beginPath(); g.arc(x, y, r, 0, Math.PI * 2); g.fill(); g.globalAlpha = 1; }
function plate(x, y, w, h, a) { if (a <= .01) return; g.globalAlpha = a * .86; g.fillStyle = '#efebe4'; g.beginPath(); g.roundRect(x, y, w, h, 6); g.fill(); g.globalAlpha = 1; }
function swatch(x, y, mat, a) { if (a <= .01) return; g.globalAlpha = a; g.fillStyle = { frost: '#cfdde2', teal: '#79c3c7', brass: '#d2b07a' }[mat]; g.strokeStyle = INK; g.lineWidth = 1; g.fillRect(x, y - 18, 18, 18); g.strokeRect(x + .5, y - 17.5, 17, 17); g.globalAlpha = 1; }
const fade = (t, a, b, fi = .3, fo = .3) => Math.min(seg(t, a, a + fi), 1 - seg(t, b - fo, b));

// 읽기 표시: 물체 위 점 → 선 → 판(재질 견본, 설명 줄, 큰 숫자+단위)
function reading(id, anchor, box, tag, mat, val, unit, a, opt = {}) {
  if (a <= .01) return;
  const [ax, ay] = anchor, k = eo(a), fV = `${opt.w || 300} ${opt.size || 84}px ${NUM}`, fU = `500 30px ${MONO}`, fT = `500 30px ${KR}`;
  const wv = width(val, fV), wu = width(unit, fU), wt = 28 + width(tag, fT), tw = Math.max(wv + 12 + wu, wt), h = (opt.size || 84) + 62;
  const x0 = clamp(box[0], 50, W - 50 - tw), y0 = clamp(box[1], 470, 1290 - h);
  plate(x0 - 18, y0 - 14, tw + 36, h + 18, a);
  const lx = ax < x0 ? x0 - 18 : ax > x0 + tw ? x0 + tw + 18 : ax, ly = ay < y0 ? y0 - 14 : y0 + h + 4;
  dot(ax, ay, a); line([[ax, ay], [lerp(ax, lx, k), lerp(ay, ly, k)]], a * .85);
  swatch(x0, y0 + 30, mat, a); text(id + 't', tag, x0 + 28, y0 + 30, fT, INK2, a);
  const w = text(id + 'v', val, x0 - 4, y0 + h - 12, fV, opt.color || INK, a, 'left', opt.report || val);
  text(id + 'u', unit, x0 + w + 12, y0 + h - 16, fU, opt.color || INK2, a);
}
function verdict(id, s, a, y = 560) { if (a <= .01) return; const x = 70, f = `700 64px ${KR}`, w = width(s, f); plate(x - 26, y - 82, w + 52, 116, a); line([[x, y + 20], [x + w * eo(a), y + 20]], a, ACC, 3); text(id, s, x, y, f, ACC, a); }
function note(id, s, anchor, x, y, a) { if (a <= .01) return; const f = `500 34px ${KR}`, w = width(s, f); const x0 = clamp(x, 50, W - 50 - w); plate(x0 - 16, y - 46, w + 32, 64, a); dot(anchor[0], anchor[1], a, ACC); line([[anchor[0], anchor[1]], [clamp(anchor[0], x0, x0 + w), y + 18]], a * .8, ACC, 1.6); text(id, s, x0, y, f, INK, a); }

// 자막: 한 줄만, 너무 길면 글자 수 비율로 나눈 여러 큐
const FS = `500 50px ${KR}`, SUB_X = 70, SUB_Y = 1440, SUB_SAFE = 940;
const SUBS = [];
for (const c of CUES) {
  const words = c.text.split(' '), parts = []; let cur = '';
  for (const wd of words) { const nx = cur ? cur + ' ' + wd : wd; if (width(nx, FS) > SUB_SAFE && cur) { parts.push(cur); cur = wd; } else cur = nx; }
  parts.push(cur);
  const tot = parts.reduce((s, p) => s + p.length, 0); let t = c.t0;
  for (const p of parts) { const d = (c.t1 - c.t0) * p.length / tot; SUBS.push({ text: p, t0: t, t1: t + d, line: c.i }); t += d; }
}
function subtitles(t) {
  for (let j = 0; j < SUBS.length; j++) {
    const c = SUBS[j], nx = SUBS[j + 1];
    const end = nx ? Math.min(Math.max(c.t1 + .3, c.t0 + 1.0), nx.t0) : c.t1 + .5;
    const a = seg(t, c.t0 - .06, c.t0 + .06) * (1 - seg(t, end - .06, end));
    if (a <= .01) continue;
    const w = width(c.text, FS);
    g.globalAlpha = a * .8; const gr = g.createLinearGradient(SUB_X - 30, 0, SUB_X + w + 120, 0);
    gr.addColorStop(0, 'rgba(236,232,224,.94)'); gr.addColorStop(.8, 'rgba(236,232,224,.8)'); gr.addColorStop(1, 'rgba(236,232,224,0)');
    g.fillStyle = gr; g.fillRect(SUB_X - 30, SUB_Y - 62, w + 150, 88); g.globalAlpha = 1;
    line([[SUB_X - 14, SUB_Y - 50], [SUB_X - 14, SUB_Y + 14]], a, INK, 3);
    const save = REPORT; REPORT = false; text('sub', c.text, SUB_X, SUB_Y, FS, INK, a); REPORT = save;
  }
}
window.SUBCHECK = { safe: SUB_SAFE, cues: SUBS.map(c => ({ text: c.text, w: Math.round(width(c.text, FS)), ok: width(c.text, FS) <= SUB_SAFE })), ok: SUBS.every(c => width(c.text, FS) <= SUB_SAFE) };

const SRC1 = '자료: 샘 올트먼 블로그(2025.06) · 리 외, UC리버사이드(2023)';
const SRC2 = '자료: 구글 환경보고서 2025·2026';
function overlay(t) {
  g.clearRect(0, 0, W, H); TXT = [];
  // 상단 제목 (쇼츠)
  text('hook', 'AI가 마시는 물?', W / 2, 250, `700 72px ${KR}`, INK, 1, 'center');
  // 출처 줄
  text('src1', SRC1, W - 50, 330, `500 24px ${KR}`, INK2, fade(t, L(1).t0, L(8).t0 + .4), 'right');
  text('src2', SRC2, W - 50, 330, `500 24px ${KR}`, INK2, seg(t, L(9).t0, L(9).t0 + .3), 'right');

  // ① 질문 1개 = 0.32mL (물 조각)
  {
    const a = fade(t, L(1).t0, L(3).t0 + .6);
    const [x, y] = proj(DROP.x, YA + DROP.h, DROP.z);
    reading('drop', [x, y], [x - 260, y - 540], '오픈AI 발표 · 질문 1개', 'teal', '0.32', 'mL', a);
    const b = fade(t, L(2).t0, L(3).t0 + .6);
    if (b > .01) { const f = `500 40px ${KR}`, s = '= 티스푼의 1/15', w = width(s, f), x0 = clamp(x - 260, 50, W - 50 - w); plate(x0 - 18, y - 330, w + 36, 66, b); text('tsp', s, x0, y - 284, f, INK, b); }
  }
  // ② 단위: 1장 = 10mL, 놋쇠 = 100mL (쌓이는 동안)
  {
    const a = fade(t, T.re[0] + .2, L(4).t0 + .1);
    if (a > .01) {
      const s = STACKS.re, e = k => proj(s.x - PA / 2, s.y0 + THA * (k + .5), s.z + PA / 2);
      const n = landed('re', t);
      const p1 = e(0); const x = 60, f = `500 38px ${KR}`;
      if (n >= 1) { plate(x - 16, 1000, width('1장 = 10mL', f) + 32, 62, a); text('u1', '1장 = 10mL', x, 1044, f, INK, a); line([[x + width('1장 = 10mL', f) + 16, 1030], [p1[0] - 8, p1[1]]], a * .8); dot(p1[0], p1[1], a); }
      if (n >= 10) { const p2 = e(9), a2 = a * seg(t, PIECES.find(p => p.key === 're' && p.k === 9).land, PIECES.find(p => p.key === 're' && p.k === 9).land + .3);
        plate(x - 16, 900, width('놋쇠 1장 = 100mL', f) + 32, 62, a2); text('u2', '놋쇠 1장 = 100mL', x, 944, f, INK, a2); line([[x + width('놋쇠 1장 = 100mL', f) + 16, 930], [p2[0] - 8, p2[1]]], a2 * .8); dot(p2[0], p2[1], a2); }
    }
  }
  // ③ 연구 500mL (쌓이는 동안 카운터는 놓인 판 수를 따라감)
  {
    const a = fade(t, L(3).t0 + .6, L(8).t0 + .3);
    const n = landed('re', t), [x, y] = proj(STACKS.re.x, topOf('re', t), STACKS.re.z);
    reading('re', [x, y], [x + 40, y - 330], '연구 기준 · 질문 50개', 'teal', String(n * 10), 'mL', a, { report: '500' });
  }
  // ④ 오픈AI 기준 16mL (질문 50개)
  {
    const a = fade(t, L(4).t0 + .5, L(8).t0 + .3);
    const [x, y] = proj(STACKS.oa.x, topOf('oa', t), STACKS.oa.z);
    reading('oa', [x, y], [x - 300, y - 300], '오픈AI 기준 · 질문 50개', 'frost', '16', 'mL', a);
  }
  verdict('v30', '30배 넘게 차이', fade(t, L(4).t1 - .25, L(6).t0 + .4, .3, .25), 560);
  verdict('vscope', '차이 = 계산 범위', fade(t, L(6).t0 + .4, L(8).t0 + .2, .3, .3), 560);
  {
    const a = fade(t, L(7).t0 + .1, L(8).t0 + .2);
    const pr = proj(STACKS.re.x + PA / 2, STACKS.re.y0 + 30 * THA, STACKS.re.z + PA / 2), po = proj(STACKS.oa.x - PA / 2, STACKS.oa.y0 + THA, STACKS.oa.z + PA / 2);
    note('n_re', '발전소에서 쓰는 물까지 포함', pr, pr[0] - 200, 1250, a);
    note('n_oa', '계산 방법 비공개', po, 60, 1150, a * seg(t, L(7).t0 + .5, L(7).t0 + .8));
  }
  // ⑤ 구글 2024
  {
    const a = fade(t, L(9).t0 + .4, L(11).t0 + 2.0);
    const n = landed('g24', t), [x, y] = proj(STACKS.g24.x, topOf('g24', t), STACKS.g24.z);
    reading('g24', [x, y], [x - 330, y - 250], '구글 2024년 물 소비', 'frost', String(n), '억 갤런', a, { report: '81' });
    const b = fade(t, L(9).t0 + .2, L(10).t0 + .4);
    if (b > .01) { const f = `500 38px ${KR}`, s = '블록 1개 = 1억 갤런'; plate(54, 1194, width(s, f) + 32, 62, b); text('u3', s, 70, 1238, f, INK, b); }
  }
  // ⑥ 구글 2025: 카운터는 놓인 블록 수, 피드가 끝난 뒤 +34%
  {
    const a = fade(t, L(10).t0 + .2, L(11).t0 + 2.0);
    const n = landed('g25', t), [x, y] = proj(STACKS.g25.x, topOf('g25', t), STACKS.g25.z);
    reading('g25', [x, y], [x - 200, y - 330], '구글 2025년 물 소비', 'teal', String(n), '억 갤런', a, { report: '109', color: n > 81 ? ACC : INK });
    verdict('v34', '1년 새 +34%', fade(t, T.feedEnd + .15, L(11).t0 + 2.2), 1250);
  }
  // ⑦ 마지막: 퍽 캡션
  {
    const a = seg(t, T.puck + .2, T.puck + .55);
    if (a > .01) { const [px, py] = proj(PUCK.x, YB + PUCK.h, PUCK.z - PUCK.r * .85); const f = `700 58px ${KR}`, s = '그 물은 어느 동네에서?', w = width(s, f);
      plate(70 - 24, 470 - 76, w + 48, 108, a); text('end', s, 70, 470, f, ACC, a); line([[70 + w * .5, 490], [lerp(70 + w * .5, px, eo(a)), lerp(490, py - 10, eo(a))]], a, ACC, 2); dot(px, py - 10, a, ACC, 5); }
  }
  subtitles(t);
}

window.DUR = DUR;
window.render = t => { updateSet(t); setCamera(t); renderer.render(scene, camera); overlay(t); };
window.TEXTS = t => { window.render(t); return TXT; };
window.EV = [...EVENTS,
  { t: T.drop, type: 'drop' },
  { t: T.suck, type: 'suck', d: T.g24[0] - T.suck },
  { t: L(8).t0 + .1, type: 'whoosh', d: 1.8, v: .6 },
  { t: T.puck - .7, type: 'suck', d: .7 }, { t: T.puck, type: 'puck' },
].sort((a, b) => a.t - b.t);
window.render(0);
window.READY = true;
