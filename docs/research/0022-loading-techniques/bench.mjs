/* Measures one loading indicator drawn in several techniques, in the pinned parity Chromium.
   Design, metrics and thresholds: registration-2.md. Run from anywhere:
     node bench.mjs --out qualification.json --qualify     short live check of every element
     node bench.mjs --out results.json                      the registered run
   Writes raw per-run numbers only; summary.mjs derives every reported figure from them. */
import {createRequire} from 'node:module';
import {writeFile} from 'node:fs/promises';
import {createHash} from 'node:crypto';
import {fileURLToPath} from 'node:url';
import path from 'node:path';
const HERE = path.dirname(fileURLToPath(import.meta.url));
const require = createRequire(path.resolve(HERE, '../../../templates/react/package.json'));
const {chromium} = require('playwright-core');

const arg = name => {const i = process.argv.indexOf('--' + name); return i < 0 ? undefined : process.argv[i + 1]};
const QUALIFY = process.argv.includes('--qualify');
const S = {seed: 22, copies: 20, size: 28, stroke: 3, colour: '#4d71d7', durationMs: 1200, viewport: {width: 240, height: 200},
  steadyMs: QUALIFY ? 3000 : 10000, busyMs: QUALIFY ? 3000 : 6000, warmMs: 1000, replicates: QUALIFY ? 1 : 5, busyFor: 200, busyEvery: 500, heavyMs: 8};

const R = (S.size - S.stroke) / 2, C = 2 * Math.PI * R, ARC = C * .75;
const svg = (attr, inner = '') => `<svg class="b" ${attr} viewBox="0 0 ${S.size} ${S.size}"><circle cx="${S.size / 2}" cy="${S.size / 2}" r="${R}" fill="none" stroke="${S.colour}" stroke-width="${S.stroke}" stroke-linecap="round" stroke-dasharray="${ARC} ${C}" ${inner}/></svg>`;
const canvas = '<canvas class="b"></canvas>';
const draw = `const D=devicePixelRatio,S=${S.size},paint=(x,t)=>{x.setTransform(D,0,0,D,0,0);x.clearRect(0,0,S,S);x.translate(S/2,S/2);x.rotate(t/${S.durationMs}*2*Math.PI);x.beginPath();x.arc(0,0,${R},0,1.5*Math.PI);x.lineWidth=${S.stroke};x.lineCap='round';x.strokeStyle='${S.colour}';x.stroke()};`;
const canvasInit = `const cs=[...document.querySelectorAll('canvas')].map(c=>{c.width=c.height=S*D;return c.getContext('2d')});`;
const spin = `@keyframes spin{to{transform:rotate(1turn)}}`;
/* Every arm draws the same 28px, 3px-stroke, 270-degree arc in the same colour, one turn per 1.2s. */
const ARMS = {
  'control-static': {item: svg(''), css: ''},
  'control-heavy': {item: svg(''), css: '', js: `window.__n=0;(function f(){window.__n++;const e=performance.now()+${S.heavyMs};while(performance.now()<e);requestAnimationFrame(f)})()`},
  'css-transform': {item: '<i class="b ring"></i>', css: `${spin}.ring{display:block;border-radius:50%;background:conic-gradient(${S.colour} 75%,transparent 0);mask:radial-gradient(farthest-side,transparent calc(100% - ${S.stroke}px),#000 calc(100% - ${S.stroke}px));animation:spin ${S.durationMs}ms linear infinite}`},
  'svg-css-transform': {item: svg(''), css: `${spin}svg{animation:spin ${S.durationMs}ms linear infinite}`},
  'svg-css-paint': {item: svg(''), css: `@keyframes dash{to{stroke-dashoffset:${-C}}}circle{animation:dash ${S.durationMs}ms linear infinite}`},
  'svg-js': {item: svg(''), css: '', js: `const es=[...document.querySelectorAll('circle')];(function f(t){for(const e of es)e.setAttribute('transform','rotate('+t/${S.durationMs}*360+' ${S.size / 2} ${S.size / 2})');requestAnimationFrame(f)})(0)`},
  'canvas-js': {item: canvas, css: '', js: `${draw}${canvasInit}(function f(t){for(const x of cs)paint(x,t);requestAnimationFrame(f)})(0)`},
  'canvas-worker': {item: canvas, css: '', js: `const code=${JSON.stringify(`const devicePixelRatio=DPR;${draw}onmessage=e=>{const cs=e.data.map(c=>c.getContext('2d'));(function f(t){for(const x of cs)paint(x,t);requestAnimationFrame(f)})(0)}`)}.replace('DPR',devicePixelRatio);const w=new Worker(URL.createObjectURL(new Blob([code])));const os=[...document.querySelectorAll('canvas')].map(c=>{c.width=c.height=${S.size}*devicePixelRatio;return c.transferControlToOffscreen()});w.postMessage(os,os)`},
};
const page = arm => `<!doctype html><meta charset="utf-8"><style>body{margin:8px;background:#fff;display:grid;grid-template-columns:repeat(5,${S.size}px);gap:8px}.b{display:block;width:${S.size}px;height:${S.size}px}${ARMS[arm].css}</style>${ARMS[arm].item.repeat(S.copies)}<script>${ARMS[arm].js || ''}</script>`;
const wait = ms => new Promise(r => setTimeout(r, ms));
function rng(seed) {return () => {seed = (seed * 1664525 + 1013904223) >>> 0; return seed / 2 ** 32}}
const random = rng(S.seed), shuffle = a => {a = [...a]; for (let i = a.length - 1; i > 0; i--) {const j = Math.floor(random() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]} return a};

const browser = await chromium.launch({executablePath: process.env.CHROME_EXECUTABLE || chromium.executablePath(), headless: true});
const root = await browser.newBrowserCDPSession();
const gpu = await root.send('SystemInfo.getInfo').catch(e => ({error: String(e)}));
const cpu = async () => {const {processInfo} = await root.send('SystemInfo.getProcessInfo'); const sum = t => processInfo.filter(p => p.type === t).reduce((a, p) => a + p.cpuTime, 0); return {gpu: sum('GPU'), renderer: sum('renderer')}};
async function open(arm) {
  const context = await browser.newContext({viewport: S.viewport, deviceScaleFactor: 2}), p = await context.newPage(), errors = [];
  p.on('pageerror', e => errors.push(String(e)));
  await p.setContent(page(arm)); await wait(S.warmMs);
  const cdp = await context.newCDPSession(p); await cdp.send('Performance.enable');
  return {p, cdp, errors, close: () => context.close()};
}
async function steady(arm) {
  const s = await open(arm), get = async () => Object.fromEntries((await s.cdp.send('Performance.getMetrics')).metrics.map(m => [m.name, m.value]));
  const count = () => s.p.evaluate(() => window.__n ?? null);
  const na = await count(), a = await get(), ca = await cpu(); await wait(S.steadyMs); const b = await get(), cb = await cpu(), nb = await count(); await s.close();
  const d = k => (b[k] - a[k]) * 1000, secs = b.Timestamp - a.Timestamp;
  return {arm, kind: 'steady', heavyFrames: na === null ? null : nb - na, seconds: secs, taskMs: d('TaskDuration'), scriptMs: d('ScriptDuration'), styleMs: d('RecalcStyleDuration'), layoutMs: d('LayoutDuration'),
    rendererCpuMs: (cb.renderer - ca.renderer) * 1000, gpuCpuMs: (cb.gpu - ca.gpu) * 1000, errors: s.errors};
}
async function busy(arm, load) {
  const s = await open(arm), frames = [];
  s.cdp.on('Page.screencastFrame', f => {frames.push({t: f.metadata.timestamp * 1000, h: createHash('sha1').update(f.data).digest('hex')}); s.cdp.send('Page.screencastFrameAck', {sessionId: f.sessionId}).catch(() => {})});
  await s.cdp.send('Page.startScreencast', {format: 'png', everyNthFrame: 1}); await wait(300);
  await s.p.evaluate(({every, dur, load}) => {window.__busy = []; window.__timer = setInterval(() => {const a = performance.now(); if (load) while (performance.now() < a + dur); window.__busy.push([performance.timeOrigin + a, performance.timeOrigin + a + dur])}, every)}, {every: S.busyEvery, dur: S.busyFor, load});
  await wait(S.busyMs);
  const windows = await s.p.evaluate(() => {clearInterval(window.__timer); return window.__busy});
  await wait(300); await s.cdp.send('Page.stopScreencast').catch(() => {}); await s.close();
  const seen = []; for (const f of frames.sort((a, b) => a.t - b.t)) if (!seen.length || seen.at(-1).h !== f.h) seen.push(f);
  /* Longest time inside each busy window during which the picture did not change, window edges included. */
  const gaps = windows.map(([a, b]) => {const ts = [a, ...seen.map(f => f.t).filter(t => t > a && t < b), b]; return Math.max(...ts.slice(1).map((t, i) => t - ts[i]))});
  const inside = windows.map(([a, b]) => seen.filter(f => f.t > a && f.t < b).length);
  /* Changed pictures in the second half of each window: nothing submitted before the block can still arrive there. */
  const late = windows.map(([a, b]) => seen.filter(f => f.t >= (a + b) / 2 && f.t < b).length).reduce((x, y) => x + y, 0);
  return {arm, kind: load ? 'busy' : 'unloaded', windows: windows.length, frames: frames.length, changed: seen.length, gaps, inside, late, errors: s.errors};
}
const runs = [];
for (let r = 0; r < S.replicates; r++) for (const arm of shuffle(Object.keys(ARMS))) for (const f of [() => steady(arm), () => busy(arm, true), () => busy(arm, false)]) {
  const row = {replicate: r, ...await f()}; runs.push(row); console.error(r, arm, row.kind, row.kind === 'steady' ? row.taskMs.toFixed(0) : Math.max(...row.gaps).toFixed(0));
}
const self = createHash('sha256').update(await (await import('node:fs/promises')).readFile(fileURLToPath(import.meta.url))).digest('hex');
await writeFile(path.resolve(HERE, arg('out') || 'results.json'), JSON.stringify({startedFor: QUALIFY ? 'qualification' : 'registered run', finishedAt: new Date().toISOString(), benchSha256: self, spec: S, browserVersion: browser.version(),
  gpu: gpu.gpu ? {devices: gpu.gpu.devices, featureStatus: gpu.gpu.featureStatus} : gpu, model: gpu.modelName, runs}, null, 1) + '\n');
await browser.close();
