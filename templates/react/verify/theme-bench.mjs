/** Theme-switch latency and rapid-click stress benchmark (decision 0029).
 * Serves the built React handbook (dist/) over HTTP, or opens the single-file templates/html/ui-handbook.html,
 * and clicks the bar's theme buttons with real mouse coordinates. For each switch it records, inside the page,
 * the time from pointerdown to the second animation frame after <html data-scheme> changes ("input to settled
 * frame"), the time until every ::view-transition animation has ended ("reveal end") and the number of CSS transitions
 * running one frame after the change, plus the frame rate and longest frame gap from the change to the reveal end. A stress pass then
 * clicks 20 times at fixed gaps and reports renderer crashes, page errors and whether the last click won.
 * Usage: node verify/theme-bench.mjs [--chrome <path>] [--gpu] [--single] [--dist <dir>] [--rounds N] [--json out.json]
 * Default browser: Playwright's pinned Chromium with --disable-gpu (decision 0018), as verify/check.mjs uses. */
import {createServer} from 'node:http';
import {readFile, stat, writeFile} from 'node:fs/promises';
import {fileURLToPath, pathToFileURL} from 'node:url';
import path from 'node:path';
import {chromium} from 'playwright-core';
import {requireBrowser} from '../parity/browser.mjs';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const DIST = path.resolve(process.argv.includes('--dist') ? process.argv[process.argv.indexOf('--dist') + 1] : path.resolve(HERE, '../dist'));
const SINGLE = path.resolve(HERE, '../../html/ui-handbook.html');
const arg = name => {const i = process.argv.indexOf(name); return i > 0 ? process.argv[i + 1] : undefined;};
const flag = name => process.argv.includes(name);
const ROUNDS = Number(arg('--rounds') || 5);
const ORDER = ['pure', 'aurora', 'neon', 'paper', 'ember', 'prism'];
const GAPS = [250, 120, 50];
const STRESS = 20;

const types = {'.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.json': 'application/json', '.webp': 'image/webp', '.png': 'image/png', '.wasm': 'application/wasm', '.riv': 'application/octet-stream', '.svg': 'image/svg+xml'};
function serve(root) {
  const server = createServer(async (request, response) => {
    let file = path.join(root, decodeURIComponent(new URL(request.url, 'http://x').pathname));
    try {if ((await stat(file)).isDirectory()) file = path.join(file, 'index.html');} catch { /* 404 below */ }
    try {response.writeHead(200, {'content-type': types[path.extname(file)] || 'application/octet-stream'}).end(await readFile(file));}
    catch {response.writeHead(404).end();}
  });
  return new Promise(resolve => server.listen(0, '127.0.0.1', () => resolve(server)));
}

const stats = list => {const s = [...list].sort((a, b) => a - b), q = p => s[Math.min(s.length - 1, Math.ceil(p * s.length) - 1)]; return {n: s.length, median: +q(.5).toFixed(1), p95: +q(.95).toFixed(1), max: +s[s.length - 1].toFixed(1)};};

// In-page probe: pointerdown time, scheme mutation, two frames after it, and the end of every view-transition animation.
const PROBE = () => {
  const log = window.__bench = [];
  let pending = null;
  document.addEventListener('pointerdown', () => {pending = {down: performance.now()};}, true);
  new MutationObserver(() => {
    const entry = pending || {down: NaN}; pending = null;
    entry.scheme = document.documentElement.dataset.scheme; entry.commit = performance.now(); log.push(entry);
    requestAnimationFrame(() => {entry.cssTransitions = document.getAnimations().filter(a => a instanceof CSSTransition).length; requestAnimationFrame(() => {entry.frame2 = performance.now();});});
    let frames = 0, gap = 0, last = performance.now();
    const tick = () => {const now = performance.now(); gap = Math.max(gap, now - last); last = now; frames++; if (entry.revealEnd === undefined) requestAnimationFrame(tick); else {entry.fps = frames / (entry.revealEnd - entry.commit) * 1000; entry.gap = gap;}};
    requestAnimationFrame(tick);
    const settle = () => {
      const running = document.getAnimations().filter(a => a.effect?.pseudoElement?.startsWith('::view-transition') && a.playState === 'running');
      if (running.length) Promise.all(running.map(a => a.finished.catch(() => {}))).then(() => requestAnimationFrame(settle));
      else entry.revealEnd = performance.now();
    };
    requestAnimationFrame(settle);
  }).observe(document.documentElement, {attributes: true, attributeFilter: ['data-scheme']});
};

async function open(page, base) {
  await page.goto(`${base}#scheme=prism&lang=zh`, {waitUntil: 'load'});
  await page.waitForSelector('#foundations .fnd-axiom', {state: 'visible', timeout: 30000});
  await page.evaluate(() => document.fonts.ready);
  await page.waitForTimeout(800);
  await page.evaluate(PROBE);
}

const centre = async (page, scheme) => {const box = await page.locator(`#barT button[data-s=${scheme}]`).boundingBox(); return {x: box.x + box.width / 2, y: box.y + box.height / 2};};

async function latency(page) {
  const points = Object.fromEntries(await Promise.all(ORDER.map(async s => [s, await centre(page, s)])));
  for (let round = 0; round < ROUNDS; round++) for (const scheme of ORDER) {
    await page.mouse.click(points[scheme].x, points[scheme].y);
    await page.waitForFunction(s => {const e = window.__bench.at(-1); return e && e.scheme === s && e.frame2 && e.gap !== undefined;}, scheme, {timeout: 10000});
    await page.waitForTimeout(150);
  }
  const log = await page.evaluate(() => window.__bench);
  return {settledFrame: stats(log.map(e => e.frame2 - e.down)), inputToCommit: stats(log.map(e => e.commit - e.down)), commitToFrame2: stats(log.map(e => e.frame2 - e.commit)), revealEnd: stats(log.map(e => e.revealEnd - e.down)), cssTransitions: stats(log.map(e => e.cssTransitions)), revealFps: stats(log.map(e => e.fps)), revealMaxFrameGap: stats(log.map(e => e.gap))};
}

async function stress(page, gap) {
  const points = Object.fromEntries(await Promise.all(ORDER.map(async s => [s, await centre(page, s)])));
  let last = null;
  for (let i = 0; i < STRESS; i++) {last = ORDER[i % ORDER.length]; await page.mouse.click(points[last].x, points[last].y); await page.waitForTimeout(gap);}
  const settled = await page.waitForFunction(s => document.documentElement.dataset.scheme === s && !document.getAnimations().some(a => a.effect?.pseudoElement?.startsWith('::view-transition')), last, {timeout: 5000}).then(() => true, () => false);
  return {gap, last, final: await page.evaluate(() => document.documentElement.dataset.scheme), settled};
}

const chrome = arg('--chrome');
const executable = await requireBrowser(chrome);
const browser = await chromium.launch({executablePath: executable, args: flag('--gpu') ? [] : ['--disable-gpu']});
const server = flag('--single') ? null : await serve(DIST);
const base = server ? `http://127.0.0.1:${server.address().port}/index.html` : pathToFileURL(SINGLE).href;
const report = {browser: executable, version: browser.version(), gpu: flag('--gpu'), target: server ? 'dist' : 'single', rounds: ROUNDS};
try {
  const context = await browser.newContext({viewport: {width: 1440, height: 1080}, reducedMotion: 'no-preference'});
  const page = await context.newPage();
  const errors = [];
  page.on('pageerror', e => errors.push(e.message));
  page.on('console', m => {if (m.type() === 'error') errors.push(m.text());});
  await open(page, base);
  report.latency = await latency(page);
  report.stress = [];
  for (const gap of GAPS) {
    const crashed = new Promise(resolve => page.once('crash', () => resolve('crash')));
    const outcome = await Promise.race([stress(page, gap), crashed]).catch(error => ({gap, error: error.message}));
    report.stress.push(outcome === 'crash' ? {gap, crash: true} : outcome);
    if (outcome === 'crash' || outcome.error) break;
  }
  report.errors = errors;
  await context.close();
} finally {
  await browser.close();
  server?.close();
}
console.log(JSON.stringify(report, null, 2));
if (arg('--json')) await writeFile(arg('--json'), JSON.stringify(report, null, 2) + '\n');
