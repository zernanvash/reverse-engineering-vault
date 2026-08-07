const W = 640, H = 480;
const canvas = document.getElementById('screen');
const ctx = canvas.getContext('2d');
const startBtn = document.getElementById('startBtn');
const loadBtn = document.getElementById('loadBtn');
const statusEl = document.getElementById('status');
const stateHexEl = document.getElementById('stateHex');
const tapeEl = document.getElementById('lastTape');
const deathLogEl = document.getElementById('deathLog');
const livesEl = document.getElementById('lives');
const chipsEl = document.getElementById('chips');
const waveEl = document.getElementById('wave');
const scoreBoxEl = document.getElementById('scoreBox');

const RUNE_XOR = 0xa7;
const keys = {};

let sessionId = null;
let running = false;
let booted = false;
let deathInFlight = false;
let invulnerable = 0;
let frame = 0;
let lives = 0;
let score = 0;
let deaths = 0;
let sector = 1;
let wave = 1;
let chipsCollected = 0;
let runeA = 0x16, runeB = 0x2b, runeC = 0x64;
let player = {x: 320, y: 420, hp: 5, size: 18};
let sentries = [];
let sparks = [];
let chips = [];
let stars = [];
let deathSaves = [];

function lrc(bytes15) { return bytes15.reduce((a, b) => a ^ b, 0) & 0xff; }
function hex(bytes) { return Array.from(bytes).map(b => b.toString(16).padStart(2, '0')).join(''); }
function spaced(h) { return (h.match(/../g) || []).join(' '); }
function scoreBytes(n) { return [n & 255, (n >> 8) & 255, (n >> 16) & 255]; }
function gridX() { return Math.max(1, Math.min(18, Math.floor(player.x / 34) + 1)); }
function gridY() { return Math.max(1, Math.min(13, Math.floor(player.y / 34) + 1)); }
function trackSeal(sectorValue, x, y, scoreLo) { return (sectorValue * 19 + x * 7 + y * 13 + scoreLo) & 0xff; }
function flagsSeal(hp, sectorValue, x, y, track) { return (hp + sectorValue + x + y + track) & 0xff; }
function runeD() { return RUNE_XOR ^ runeA ^ runeB ^ runeC; }
function rand(min, max) { return min + Math.random() * (max - min); }
function clamp(n, lo, hi) { return Math.max(lo, Math.min(hi, n)); }

function buildState() {
  const gx = gridX(), gy = gridY();
  const s = new Uint8Array(16);
  s[0] = 0x4e;
  s[1] = player.hp & 255;
  s[2] = sector & 255;
  s[3] = gx & 255;
  s[4] = gy & 255;
  [s[5], s[6], s[7]] = scoreBytes(score);
  s[8] = runeA & 255;
  s[9] = runeB & 255;
  s[10] = runeC & 255;
  s[11] = runeD() & 255;
  s[12] = trackSeal(s[2], s[3], s[4], s[5]);
  s[13] = deaths & 255;
  s[14] = flagsSeal(s[1], s[2], s[3], s[4], s[12]);
  s[15] = lrc(Array.from(s.slice(0, 15)));
  return s;
}

function cabinetLine() {
  if (!booted) return 'NO SIGNAL';
  const heat = Math.min(99, Math.floor(sentrySpeed() * 12));
  return [
    `RUNNER OK   GRID ${String(gridX()).padStart(2, '0')}.${String(gridY()).padStart(2, '0')}`,
    `CHIPS ${String(chipsCollected).padStart(3, '0')}   WAVE ${String(wave).padStart(2, '0')}   HEAT ${String(heat).padStart(2, '0')}`,
    `TAPES ${String(deathSaves.length).padStart(2, '0')}   SCORE ${String(score).padStart(6, '0')}`
  ].join('\n');
}

function showHud() {
  livesEl.textContent = String(Number.isFinite(lives) ? lives : 0);
  if (chipsEl) chipsEl.textContent = String(chipsCollected);
  if (waveEl) waveEl.textContent = String(wave);
  if (scoreBoxEl) scoreBoxEl.textContent = String(score);
  stateHexEl.textContent = cabinetLine();
}

function status(msg) { statusEl.textContent = msg; }

function initStars() {
  stars = [];
  for (let i = 0; i < 80; i++) {
    stars.push({x: rand(0, W), y: rand(32, H), speed: rand(0.25, 1.1), blink: rand(0.25, 0.9)});
  }
}

function resetWorld() {
  player = {x: 320, y: 420, hp: 5, size: 18};
  score = 0;
  deaths = 0;
  sector = 1;
  wave = 1;
  frame = 0;
  invulnerable = 0;
  deathInFlight = false;
  chipsCollected = 0;
  runeA = 0x16;
  runeB = 0x2b;
  runeC = 0x64;
  sentries = [];
  sparks = [];
  deathSaves = [];
  tapeEl.value = '';
  deathLogEl.innerHTML = '<div class="empty">No tapes printed.</div>';
  initStars();
  spawnChipWave();
  showHud();
}

async function start() {
  const r = await fetch('/api/start', {method: 'POST'});
  const data = await r.json();
  if (!data.ok) {
    status(data.error || 'Cabinet refused the coin.');
    return;
  }
  sessionId = data.session_id;
  lives = Number(data.lives ?? data.lives_remaining ?? 0);
  booted = true;
  resetWorld();
  running = true;
  status('Coin accepted. Grab every chip before the sentries box you in.');
  showHud();
}

function appendDeathSave(data) {
  if (deathSaves.length === 0) deathLogEl.innerHTML = '';
  deathSaves.push(data);
  const div = document.createElement('div');
  div.className = 'save-entry';
  div.innerHTML = `
    <div class="save-title">TAPE ${String(data.death).padStart(2, '0')} · ${data.lives_remaining} LIVES LEFT</div>
    <div class="save-ct">${spaced(data.ciphertext)}</div>
  `;
  deathLogEl.prepend(div);
}

async function deathSave() {
  if (!running || invulnerable > 0 || deathInFlight) return;
  deathInFlight = true;
  invulnerable = 120;

  const stateHex = hex(buildState());
  const r = await fetch('/api/death', {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({session_id: sessionId, state_hex: stateHex})
  });
  const data = await r.json();

  lives = Number(data.lives_remaining ?? data.lives ?? lives ?? 0);
  deaths = Number(data.num_of_deaths ?? deaths);

  if (!data.ok) {
    status(data.game_over ? 'GAME OVER. No lives left.' : ('Tape punch failed: ' + data.error));
    showHud();
    if (data.game_over) running = false;
    deathInFlight = false;
    return;
  }

  tapeEl.value = data.ciphertext;
  appendDeathSave(data);
  status(`CRASH! ${lives} lives left.`);
  burst(player.x, player.y, '#ff4fd8', 22);
  player.x = 320;
  player.y = 420;
  sentries = [];
  showHud();

  if (data.game_over || lives <= 0) {
    running = false;
    status('GAME OVER. The cabinet is waiting for a restore tape.');
  }
  deathInFlight = false;
}

async function loadTape() {
  const ciphertext = tapeEl.value.trim().replace(/\s+/g, '');
  if (!sessionId) {
    status('Insert coin first.');
    return;
  }
  if (!ciphertext) {
    status('No tape inserted.');
    return;
  }
  const r = await fetch('/api/load', {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({session_id: sessionId, ciphertext})
  });
  const data = await r.json();
  if (!data.ok) {
    status('Load failed: ' + data.error);
    return;
  }
  status(data.win ? ('FLAG: ' + data.flag) : 'Tape loaded. The relic gate stays shut.');
}

function chipCountForWave() {
  return Math.min(8, 4 + Math.floor(wave / 2));
}

function spawnChipWave() {
  chips = [];
  const count = chipCountForWave();
  for (let i = 0; i < count; i++) {
    const lane = Math.floor(Math.random() * 3);
    let delta = Math.floor(rand(1, 256));
    if (delta === 0) delta = 1;
    chips.push({
      x: rand(42, W - 42),
      y: rand(62, H - 42),
      size: 15,
      lane,
      delta,
      spin: rand(0, Math.PI * 2),
      done: false
    });
  }
}

function sentrySpeed() {
  return 1.15 + Math.min(7.5, chipsCollected * 0.11 + wave * 0.08 + score / 70000);
}

function spawnSentry() {
  const edge = Math.floor(Math.random() * 4);
  let x = 0, y = 0, dx = 0, dy = 0;
  if (edge === 0) { x = rand(0, W); y = -22; dy = 1; }
  if (edge === 1) { x = rand(0, W); y = H + 22; dy = -1; }
  if (edge === 2) { x = -22; y = rand(40, H); dx = 1; }
  if (edge === 3) { x = W + 22; y = rand(40, H); dx = -1; }
  sentries.push({x, y, dx, dy, size: rand(13, 19), wobble: rand(0, Math.PI * 2)});
}

function burst(x, y, color, count) {
  for (let i = 0; i < count; i++) {
    sparks.push({x, y, vx: rand(-2.8, 2.8), vy: rand(-2.8, 2.8), life: rand(18, 42), color});
  }
}

function collectChips() {
  let collectedThisFrame = false;
  for (const chip of chips) {
    if (chip.done) continue;
    const dx = player.x - chip.x;
    const dy = player.y - chip.y;
    if (Math.hypot(dx, dy) > 24) continue;

    chip.done = true;
    collectedThisFrame = true;
    chipsCollected++;
    score += 900 + wave * 75;

    if (chip.lane === 0) runeA ^= chip.delta;
    if (chip.lane === 1) runeB ^= chip.delta;
    if (chip.lane === 2) runeC ^= chip.delta;

    if (chipsCollected % 9 === 0) sector = Math.min(8, sector + 1);
    burst(chip.x, chip.y, '#48d9ff', 14);
  }

  if (collectedThisFrame) {
    status('Relic chip collected. Sentries speeding up.');
    showHud();
  }

  if (chips.length > 0 && chips.every(c => c.done)) {
    wave++;
    score += 1200 + wave * 120;
    spawnChipWave();
    burst(W / 2, H / 2, '#ffb000', 20);
    status(`Wave ${wave}. New relic chips detected.`);
    showHud();
  }
}

function update() {
  if (!running) return;
  frame++;
  if (invulnerable > 0) invulnerable--;

  const speed = keys.Shift ? 2.1 : 3.75;
  if (keys.ArrowLeft || keys.a || keys.A) player.x -= speed;
  if (keys.ArrowRight || keys.d || keys.D) player.x += speed;
  if (keys.ArrowUp || keys.w || keys.W) player.y -= speed;
  if (keys.ArrowDown || keys.s || keys.S) player.y += speed;
  player.x = clamp(player.x, 16, W - 16);
  player.y = clamp(player.y, 38, H - 16);

  if (frame % 10 === 0) score += 1;
  if (frame % Math.max(16, 50 - Math.floor(chipsCollected / 3)) === 0) spawnSentry();

  collectChips();

  const curSpeed = sentrySpeed();
  for (let i = sentries.length - 1; i >= 0; i--) {
    const e = sentries[i];
    e.wobble += 0.05;
    e.x += e.dx * curSpeed + Math.sin(e.wobble) * 0.35;
    e.y += e.dy * curSpeed + Math.cos(e.wobble) * 0.35;
    if (e.x < -50 || e.x > W + 50 || e.y < -50 || e.y > H + 50) sentries.splice(i, 1);
    const dx = player.x - e.x;
    const dy = player.y - e.y;
    if (Math.hypot(dx, dy) < player.size + e.size && invulnerable === 0) deathSave();
  }

  for (let i = sparks.length - 1; i >= 0; i--) {
    const s = sparks[i];
    s.x += s.vx;
    s.y += s.vy;
    s.life--;
    if (s.life <= 0) sparks.splice(i, 1);
  }

  for (const star of stars) {
    star.y += star.speed;
    if (star.y > H) { star.y = 32; star.x = rand(0, W); }
  }

  if (frame % 15 === 0) showHud();
}

function drawPixelText(text, x, y, size = 14) {
  ctx.font = `${size}px "Courier New", monospace`;
  ctx.fillText(text, x, y);
}

function draw() {
  ctx.fillStyle = '#020306';
  ctx.fillRect(0, 0, W, H);

  for (const star of stars) {
    ctx.globalAlpha = star.blink;
    ctx.fillStyle = '#8fb7c5';
    ctx.fillRect(star.x, star.y, 2, 2);
  }
  ctx.globalAlpha = 1;

  ctx.strokeStyle = '#123044';
  for (let x = 0; x <= 20; x++) { ctx.beginPath(); ctx.moveTo(x * 32, 32); ctx.lineTo(x * 32, H); ctx.stroke(); }
  for (let y = 1; y <= 15; y++) { ctx.beginPath(); ctx.moveTo(0, y * 32); ctx.lineTo(W, y * 32); ctx.stroke(); }

  for (const chip of chips) if (!chip.done) {
    chip.spin += 0.04;
    const pulse = Math.sin(chip.spin) * 2;
    ctx.fillStyle = '#48d9ff';
    ctx.shadowColor = '#48d9ff';
    ctx.shadowBlur = 10;
    ctx.fillRect(chip.x - 8 - pulse / 2, chip.y - 8 - pulse / 2, 16 + pulse, 16 + pulse);
    ctx.fillStyle = '#020306';
    ctx.fillRect(chip.x - 3, chip.y - 3, 6, 6);
    ctx.shadowBlur = 0;
  }

  const heatColor = chipsCollected > 35 ? '#ff4fd8' : '#ffb000';
  for (const e of sentries) {
    ctx.fillStyle = heatColor;
    ctx.shadowColor = heatColor;
    ctx.shadowBlur = 12;
    ctx.fillRect(e.x - e.size / 2, e.y - e.size / 2, e.size, e.size);
    ctx.fillStyle = '#020306';
    ctx.fillRect(e.x - 3, e.y - 3, 6, 6);
    ctx.shadowBlur = 0;
  }

  for (const s of sparks) {
    ctx.globalAlpha = Math.max(0, s.life / 42);
    ctx.fillStyle = s.color;
    ctx.fillRect(s.x, s.y, 3, 3);
    ctx.globalAlpha = 1;
  }

  if (!running || invulnerable % 10 < 5) {
    ctx.fillStyle = '#40ff8a';
    ctx.shadowColor = '#40ff8a';
    ctx.shadowBlur = 12;
    ctx.beginPath();
    ctx.moveTo(player.x, player.y - 13);
    ctx.lineTo(player.x + 12, player.y + 11);
    ctx.lineTo(player.x - 12, player.y + 11);
    ctx.closePath();
    ctx.fill();
    ctx.shadowBlur = 0;
  }

  ctx.fillStyle = '#d8ffe6';
  drawPixelText(`LIVES ${String(Number.isFinite(lives) ? lives : 0).padStart(2, '0')}  WAVE ${String(wave).padStart(2, '0')}  CHIPS ${String(chipsCollected).padStart(3, '0')}`, 16, 24, 14);
  drawPixelText(`SCORE ${String(score).padStart(6, '0')}  HEAT ${String(Math.floor(sentrySpeed() * 12)).padStart(2, '0')}`, 380, 24, 14);

  if (!booted) {
    ctx.fillStyle = '#40ff8a';
    drawPixelText('INSERT COIN', 266, 240, 20);
  }
}

function loop() {
  update();
  draw();
  requestAnimationFrame(loop);
}

window.addEventListener('keydown', e => {
  keys[e.key] = true;
  if (['ArrowUp', 'ArrowDown', 'ArrowLeft', 'ArrowRight', ' '].includes(e.key)) e.preventDefault();
});
window.addEventListener('keyup', e => { keys[e.key] = false; });
startBtn.addEventListener('click', start);
loadBtn.addEventListener('click', loadTape);

showHud();
loop();
