/** Single-source real-Chromium verification (decision 0027 D2).
 * Loads the built React handbook (dist/, over HTTP) and the generated single-file templates/html/ui-handbook.html (from file://),
 * then checks: zero console and page errors, the template version, no horizontal overflow and a visible #foundations across
 * every scheme, zh/en and 1440/390 widths, --ink2 contrast as rendered, the F4 three-tier interactions with 0px shifts,
 * status-pill steadiness, the motion switch, the layered Escape order of UX.dismiss, and rapid theme and language switching
 * by real mouse clicks (decision 0029): no renderer crash, no error, and the last click wins. The rapid pass also runs in the
 * installed stable Chrome (CHROME_STABLE, or the default macOS path) when one is present, because the Chrome 158 crash it guards
 * against does not reproduce in the pinned build; a missing stable Chrome is reported as SKIP. Screenshots go to verify/out/.
 * The browser is Playwright's pinned Chromium build (decision 0018). Exit code 0 only when every check passes. */
import {createServer} from 'node:http';
import {readFile, mkdir, stat} from 'node:fs/promises';
import {fileURLToPath, pathToFileURL} from 'node:url';
import path from 'node:path';
import {chromium} from 'playwright-core';
import {requireBrowser} from '../parity/browser.mjs';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const TEMPLATE = path.resolve(HERE, '..');
const REPO = path.resolve(TEMPLATE, '../..');
const DIST = path.join(TEMPLATE, 'dist');
const SINGLE = path.join(REPO, 'templates/html/ui-handbook.html');
const OUT = path.join(HERE, 'out');
const VERSION = (await readFile(path.join(REPO, 'core/VERSION'), 'utf8')).trim();

// Test oracles, fixed before observation; not template styling.
const SPEC = Object.freeze({
  schemes: ['prism', 'aurora', 'pure', 'neon', 'paper', 'ember'],
  languages: ['zh', 'en'],
  viewports: [{width: 1440, height: 1080}, {width: 390, height: 844}],
  overflowTolerance: 1,
  shiftTolerance: 1,
  ink2Contrast: 4.5,
  commitWait: 700,
  rapidGaps: [250, 120, 50],
  rapidClicks: 13,
  paintTransitions: 12, // the six theme cards keep their transitions (decision 0029 D4); 432 ran before it
  settleTimeout: 8000,
  shots: [['prism', 1440], ['aurora', 1440], ['pure', 1440], ['neon', 1440], ['prism', 390], ['aurora', 390]],
});

const results = [];
const errors = [];
const pass = (name, ok, detail = '') => {results.push({name, ok, detail}); console.log(`${ok ? 'PASS' : 'FAIL'}  ${name}${detail ? '  ' + detail : ''}`);};

const types = {'.html': 'text/html', '.js': 'text/javascript', '.mjs': 'text/javascript', '.css': 'text/css', '.json': 'application/json', '.webp': 'image/webp', '.png': 'image/png', '.wasm': 'application/wasm', '.riv': 'application/octet-stream', '.svg': 'image/svg+xml'};
function serve(root) {
  const server = createServer(async (request, response) => {
    const url = new URL(request.url, 'http://x');
    let file = path.join(root, decodeURIComponent(url.pathname));
    if (!file.startsWith(root)) {response.writeHead(403).end(); return;}
    try {if ((await stat(file)).isDirectory()) file = path.join(file, 'index.html');} catch { /* missing: 404 below */ }
    let body;
    try {body = await readFile(file);} catch {response.writeHead(404).end(); return;}
    response.writeHead(200, {'content-type': types[path.extname(file)] || 'application/octet-stream'}).end(body);
  });
  return new Promise(resolve => server.listen(0, '127.0.0.1', () => resolve(server)));
}

function watch(page, target) {
  page.on('console', message => {if (message.type() === 'error') errors.push(`${target} console: ${message.text()}`);});
  page.on('pageerror', error => errors.push(`${target} pageerror: ${error.message}`));
}

async function open(page, base, {scheme = 'prism', lang = 'zh'} = {}) {
  await page.goto('about:blank');
  await page.goto(`${base}#scheme=${scheme}&lang=${lang}`, {waitUntil: 'load'});
  try {await page.waitForSelector('#foundations .fnd-axiom', {state: 'visible', timeout: 30000});}
  catch (error) {await page.screenshot({path: path.join(OUT, 'open-failure.png')}).catch(() => {}); throw new Error(`#foundations did not appear at ${page.url()}: ${errors.slice(-3).join(' | ')}`, {cause: error});}
  await page.waitForFunction(([s, l]) => document.documentElement.dataset.scheme === s && document.documentElement.lang === l, [scheme, lang], {timeout: 10000});
  await page.evaluate(() => document.fonts.ready);
}

const rect = (page, selector) => page.locator(selector).first().evaluate(el => {const r = el.getBoundingClientRect(); return {x: r.x, y: r.y, w: r.width, h: r.height};});
const near = (a, b) => Math.abs(a - b) <= SPEC.shiftTolerance;

async function matrix(page, target, base) {
  for (const viewport of SPEC.viewports) {
    await page.setViewportSize(viewport);
    for (const scheme of SPEC.schemes) for (const lang of SPEC.languages) {
      await open(page, base, {scheme, lang});
      const m = await page.evaluate(() => {
        const lum = c => {const [r, g, b] = c.match(/[\d.]+/g).slice(0, 3).map(Number).map(v => {v /= 255; return v <= .03928 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4;}); return .2126 * r + .7152 * g + .0722 * b;};
        const ratio = (a, b) => {const [x, y] = [lum(a), lum(b)].sort((p, q) => q - p); return (x + .05) / (y + .05);};
        const label = document.querySelector('#fnd-tier1 .insp-k>span'), card = document.querySelector('#fnd-tier1');
        const foundations = document.querySelector('#foundations').getBoundingClientRect();
        return {scroll: document.documentElement.scrollWidth, inner: innerWidth, visible: foundations.height > 0 && foundations.width > 0,
          ink2: ratio(getComputedStyle(label).color, getComputedStyle(card).backgroundColor), lang: document.documentElement.lang,
          title: document.querySelector('#foundations h2').textContent};
      });
      const tag = `${target} ${scheme} ${lang} ${viewport.width}`;
      pass(`no horizontal overflow · ${tag}`, m.scroll <= m.inner + SPEC.overflowTolerance, `${m.scroll} <= ${m.inner}`);
      pass(`#foundations visible · ${tag}`, m.visible && m.title === (lang === 'zh' ? '设计理念' : 'Foundations'), m.title);
      pass(`--ink2 label contrast >= 4.5 on the card · ${tag}`, m.ink2 >= SPEC.ink2Contrast, m.ink2.toFixed(2));
      if (target === 'single' && SPEC.shots.some(([s, w]) => s === scheme && w === viewport.width) && lang === 'zh') {
        // Sections reveal as they scroll into view, so pass through the whole section before the screenshot.
        await page.evaluate(async () => {
          const box = document.querySelector('#foundations').getBoundingClientRect(), top = box.top + scrollY;
          for (let y = top; y < top + box.height; y += innerHeight / 2) {scrollTo(0, y); await new Promise(done => setTimeout(done, 120));}
        });
        await page.waitForTimeout(900);
        await page.locator('#foundations').screenshot({path: path.join(OUT, `foundations-${scheme}-${viewport.width}.png`)});
      }
    }
  }
}

async function tierOne(page, target) {
  const card = '#fnd-tier1', row = id => `${card} [data-row=${id}]`;
  const before = await rect(page, card), pill = await rect(page, `${card} .status-pill`);
  await page.locator(`${row('shot')} .seg button`).first().click();
  await page.waitForSelector(`${row('shot')}[data-override]`);
  const during = await rect(page, `${card} .status-pill`);
  await page.waitForTimeout(SPEC.commitWait);
  const saved = await page.locator(`${card} .status-pill b`).textContent();
  const after = await rect(page, card), pillAfter = await rect(page, `${card} .status-pill`);
  pass(`${target} tier I: segmented change marks the override dot`, await page.locator(`${row('shot')} .insp-override`).evaluate(el => getComputedStyle(el).visibility === 'visible'));
  pass(`${target} tier I: card height shift 0px`, near(before.h, after.h), `${before.h} -> ${after.h}`);
  pass(`${target} tier I: status pill 0px shift through saving and saved`, [during, pillAfter].every(r => near(r.x, pill.x) && near(r.w, pill.w)), `x ${pill.x}/${during.x}/${pillAfter.x} w ${pill.w}/${during.w}/${pillAfter.w}`);
  pass(`${target} tier I: change commits and reports saved`, /已保存|Saved/.test(saved), saved);
  await page.locator(`${row('height')} button[slot=increment]`).click();
  pass(`${target} tier I: unit stepper marks the override`, await page.locator(`${row('height')}[data-override]`).count() === 1, await page.locator(`${row('height')} input`).inputValue());
  await page.hover(row('shot'));
  await page.locator(`${row('shot')} .insp-restore`).click();
  await page.waitForSelector(`${row('shot')}:not([data-override])`);
  pass(`${target} tier I: Restore AI clears the override`, await page.locator(`${row('shot')}[data-override]`).count() === 0);
  const end = await rect(page, card);
  pass(`${target} tier I: card height unchanged after restore`, near(before.h, end.h), `${before.h} -> ${end.h}`);
}

async function tierTwo(page, target) {
  const card = '#fnd-tier2', next = `${card} .guard-fold`;
  // Positions are measured against the card, so a focus scroll of the page does not count as a shift.
  const within = async selector => {const [a, b] = [await rect(page, selector), await rect(page, card)]; return {x: a.x - b.x, y: a.y - b.y, w: a.w, h: a.h};};
  const sibling = await within(next), prose = await within(`${card} div.prose-edit`);
  await page.locator(`${card} div.prose-edit`).click();
  await page.waitForSelector(`${card} textarea.prose-edit`);
  const field = await within(`${card} textarea.prose-edit`), moved = await within(next);
  pass(`${target} tier II: prose opens in place (same box)`, near(field.x, prose.x) && near(field.w, prose.w) && near(field.h, prose.h), `h ${prose.h} -> ${field.h}`);
  pass(`${target} tier II: sibling rows do not move`, near(sibling.y, moved.y), `${sibling.y} -> ${moved.y}`);
  await page.keyboard.press('End');
  await page.keyboard.type('（已改）');
  await page.keyboard.press('Enter');
  await page.waitForSelector(`${card} div.prose-edit`);
  pass(`${target} tier II: Enter saves the prose`, (await page.locator(`${card} div.prose-edit`).textContent()).includes('（已改）'));
  await page.locator(`${card} div.prose-edit`).click();
  await page.keyboard.type('不要');
  await page.keyboard.press('Escape');
  await page.waitForSelector(`${card} div.prose-edit`);
  pass(`${target} tier II: Escape cancels the prose edit`, !(await page.locator(`${card} div.prose-edit`).textContent()).includes('不要'));

  await page.locator(next).click();
  const dialog = page.locator('.ov-pop [role=dialog]');
  await dialog.waitFor({state: 'visible'});
  await page.waitForTimeout(250);
  const box = await page.locator('.ov-pop').evaluate(el => ({glass: getComputedStyle(el).backdropFilter, parent: el.parentElement === document.body || el.closest('[data-react-aria-top-layer]') !== null || !el.closest('#fnd-tier2')}));
  pass(`${target} tier II: guardrail popover opens as a portal with frosted glass`, box.parent && /blur/.test(box.glass), box.glass);
  if (target === 'single') await page.screenshot({path: path.join(OUT, 'foundations-popover-open.png'), clip: await page.locator(card).evaluate(el => {const r = el.getBoundingClientRect(); return {x: Math.max(0, r.x - 20), y: Math.max(0, r.y - 20), width: r.width + 380, height: r.height + 320};})});
  await page.locator('.ov-pop [data-guard=must] input').fill('短发');
  await page.keyboard.press('Enter');
  pass(`${target} tier II: guardrail edit shows in the folded line at once`, (await page.locator(next).textContent()).includes('短发'));
  await page.keyboard.press('Escape');
  await dialog.waitFor({state: 'detached'});
  pass(`${target} tier II: Escape closes the popover and keeps the edit`, (await page.locator(next).textContent()).includes('短发'));
  await page.locator(next).click();
  await dialog.waitFor({state: 'visible'});
  await page.mouse.click(5, 5);
  await dialog.waitFor({state: 'detached'});
  pass(`${target} tier II: an outside click closes the popover`, true);
}

async function tierThree(page, target) {
  const card = '#fnd-tier3';
  const before = await rect(page, card);
  await page.locator(`${card} button[type=submit]`).click();
  const error = page.locator(`${card} .fld-err`);
  await error.waitFor({state: 'visible'});
  const invalid = await page.locator(`${card} input[name=name]`).getAttribute('aria-invalid');
  const focused = await page.evaluate(() => document.activeElement?.getAttribute('name'));
  const during = await rect(page, card);
  pass(`${target} tier III: empty required field shows an inline error`, invalid === 'true' && /请填写|Enter a project/.test(await error.textContent()), String(invalid));
  pass(`${target} tier III: the first error takes focus`, focused === 'name', String(focused));
  pass(`${target} tier III: the error slot is reserved (0px card shift)`, near(before.h, during.h), `${before.h} -> ${during.h}`);
  await page.locator(`${card} input[name=name]`).fill('城南旧事');
  await page.locator(`${card} button[type=submit]`).click();
  await page.waitForFunction(selector => document.querySelector(selector)?.textContent.includes('城南旧事'), `${card} .frm-status`);
  pass(`${target} tier III: a valid submit succeeds and clears the error`, await error.count() === 0);
}

async function engine(page, target) {
  // Status pill steadiness in #controls: every reading keeps the pill's position and width.
  await page.locator('#wtProbe').scrollIntoViewIfNeeded();
  const pill = '#wtProbe ~ .status-pill, .status-pill:has(~ #wtProbe)';
  const first = await rect(page, pill), seen = [];
  for (let i = 0; i < 4; i++) {await page.locator('#wtProbe').click(); seen.push(await rect(page, pill));}
  pass(`${target} status pill 0px shift across readings`, seen.every(r => near(r.x, first.x) && near(r.w, first.w)), seen.map(r => r.w.toFixed(1)).join('/'));
  // Motion switch: Performance first sets data-motion=lite; Auto returns to full.
  await page.locator('#mtSwitch').click();
  const lite = await page.evaluate(() => document.documentElement.dataset.motion);
  await page.locator('#mtSwitch').click();
  const full = await page.evaluate(() => document.documentElement.dataset.motion);
  pass(`${target} motion switch toggles full/lite`, lite === 'lite' && full === 'full', `${lite} -> ${full}`);
  // Layered Escape: each press closes only the frontmost layer (menu > popover > modal > drawer).
  const order = await page.evaluate(async () => {
    const UX = window.UX, closed = [];
    const offs = ['drawer', 'modal', 'popover', 'menu'].map(name => UX.dismiss(UX.LAYER[name], () => {closed.push(name); offs[['drawer', 'modal', 'popover', 'menu'].indexOf(name)]();}));
    for (let i = 0; i < 4; i++) document.body.dispatchEvent(new KeyboardEvent('keydown', {key: 'Escape', bubbles: true}));
    return closed;
  });
  pass(`${target} UX.dismiss closes one layer per Escape in order`, order.join('>') === 'menu>popover>modal>drawer', order.join('>'));
}

// Rapid switching (decision 0029): real-coordinate clicks on the bar, the last of which must win, with no crash and no error.
const VT_RUNNING = "document.getAnimations().some(a => a.effect?.pseudoElement?.startsWith('::view-transition'))";
async function rapid(page, target) {
  await page.setViewportSize(SPEC.viewports[0]);
  await page.evaluate(() => scrollTo(0, 0));
  // The bar re-centres when the language changes its labels, so each click aims at the button where it is now.
  const selector = key => SPEC.languages.includes(key) ? `.seg button[data-l=${key}]` : `#barT button[data-s=${key}]`;
  const click = async key => {const box = await page.locator(selector(key)).boundingBox(); await page.mouse.click(box.x + box.width / 2, box.y + box.height / 2);};
  let crashed = false;
  page.once('crash', () => {crashed = true;});
  // Settled means the expected state holds, and still holds after a pause, so a late replayed click cannot pass unseen.
  const holds = (scheme, lang) => page.waitForFunction(`document.documentElement.dataset.scheme === ${JSON.stringify(scheme)} && document.documentElement.lang === ${JSON.stringify(lang)} && !(${VT_RUNNING})`, null, {timeout: SPEC.settleTimeout}).then(() => true, () => false);
  const settle = async (scheme, lang) => await holds(scheme, lang) && (await page.waitForTimeout(SPEC.commitWait), await holds(scheme, lang));
  const run = async (label, sequence, gap) => {
    const before = errors.length;
    let scheme = await page.evaluate(() => document.documentElement.dataset.scheme), lang = await page.evaluate(() => document.documentElement.lang);
    for (const key of sequence) {
      if (crashed) break;
      await click(key).catch(() => {});
      if (SPEC.languages.includes(key)) {
        lang = key;
        // A language change re-centres the bar by about 19px. Like a person, the next click aims at the bar as it is shown,
        // so it waits until the language has applied; theme clicks between language clicks stay rapid.
        await page.waitForFunction(`document.documentElement.lang === ${JSON.stringify(key)}`, null, {timeout: SPEC.settleTimeout}).catch(() => {});
      } else scheme = key;
      await page.waitForTimeout(gap);
    }
    const settled = !crashed && await settle(scheme, lang);
    const final = crashed ? 'crashed' : await page.evaluate(() => `${document.documentElement.dataset.scheme}/${document.documentElement.lang}`);
    pass(`${target} ${label}: no crash, no error, last click wins`, !crashed && settled && errors.length === before, `want ${scheme}/${lang}, got ${final}`);
    return !crashed;
  };
  // One click: the theme change starts no colour transitions, and the bar's indicator still slides (rule 19).
  // Sampled one frame after the scheme changes: the view transition first captures the old page, which takes a while here.
  const changed = page.evaluate(`new Promise(done => new MutationObserver((_, o) => {o.disconnect(); requestAnimationFrame(() => {
    const t = document.getAnimations().filter(a => a instanceof CSSTransition);
    done({paint: t.filter(a => /color|background|shadow|border|outline|fill|stroke/.test(a.transitionProperty)).length,
      slide: t.some(a => a.effect?.target?.matches('#barT>.seg-ind') && a.transitionProperty === 'transform')});
  });}).observe(document.documentElement, {attributes: true, attributeFilter: ['data-scheme']}))`);
  await click('neon');
  const motion = await changed;
  pass(`${target} a theme click runs no colour transitions and keeps the indicator slide`, motion.paint <= SPEC.paintTransitions && motion.slide, JSON.stringify(motion));
  await settle('neon', await page.evaluate(() => document.documentElement.lang));
  const themes = Array.from({length: SPEC.rapidClicks}, (_, i) => SPEC.schemes[(i + 1) % SPEC.schemes.length]);
  const mixed = Array.from({length: SPEC.rapidClicks}, (_, i) => i % 3 === 2 ? SPEC.languages[(i / 3 | 0) % 2 ? 0 : 1] : SPEC.schemes[(i + 2) % SPEC.schemes.length]);
  for (const gap of SPEC.rapidGaps) if (!await run(`rapid theme clicks every ${gap}ms`, themes, gap)) return;
  for (const gap of SPEC.rapidGaps) if (!await run(`rapid theme and language clicks every ${gap}ms`, mixed, gap)) return;
  // Lite motion applies a theme at once, with no view transition.
  await page.evaluate(() => {document.documentElement.dataset.motion = 'lite';});
  await click('ember');
  const lite = await page.evaluate(`({scheme: document.documentElement.dataset.scheme, transition: ${VT_RUNNING}})`);
  await run('rapid theme clicks under lite motion every 50ms', themes, 50);
  pass(`${target} lite motion switches the theme at once with no view transition`, lite.scheme === 'ember' && !lite.transition, JSON.stringify(lite));
  await page.evaluate(() => {document.documentElement.dataset.motion = 'full';});
  await click(SPEC.languages[0]);
  await settle(await page.evaluate(() => document.documentElement.dataset.scheme), SPEC.languages[0]);
}

async function stable(targets) {
  const file = process.env.CHROME_STABLE || '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';
  try {await stat(file);} catch {console.log(`SKIP  rapid switching in stable Chrome: none at ${file}`); return;}
  const real = await chromium.launch({executablePath: file});
  try {
    for (const [target, base] of targets) {
      const context = await real.newContext({viewport: SPEC.viewports[0], reducedMotion: 'no-preference'});
      const page = await context.newPage();
      watch(page, `stable ${target}`);
      await open(page, base);
      await rapid(page, `Chrome ${real.version()} ${target}`);
      await context.close().catch(() => {});
    }
  } finally {await real.close();}
}

async function phone(page, target) {
  await page.setViewportSize({width: 1440, height: 1080});
  await page.locator('[data-dev=phone]').click();
  const frame = page.frameLocator('#devFrame');
  await frame.locator('#foundations .fnd-axiom').first().waitFor({state: 'visible', timeout: 30000});
  pass(`${target} phone preview loads the same page in its frame`, true);
  await page.locator('[data-dev=web]').click();
}

// --disable-gpu: on an Intel Mac the pinned Chromium's headless GPU path stalls the page's main thread (observed 2026-12-05,
// with and without the Foundations section); software compositing renders the same CSS, including backdrop-filter.
async function starter(base) {
  // The zero-React starter reads core/dist/studio.css and the core ES modules straight from the repository.
  const context = await browser.newContext({viewport: SPEC.viewports[0]});
  const page = await context.newPage();
  watch(page, 'starter');
  await page.goto(base, {waitUntil: 'load'});
  await page.waitForSelector('#theme button', {timeout: 15000});
  const sheet = await page.evaluate(() => [...document.styleSheets].map(sheet => sheet.href || '').filter(Boolean));
  pass('starter loads core/dist/studio.css only', sheet.length === 1 && sheet[0].endsWith('/core/dist/studio.css'), sheet.join(' '));
  pass('starter has no React', await page.evaluate(() => !document.querySelector('#root') && !('React' in window)));
  const before = await rect(page, '#inspector');
  await page.locator('[data-row=shot] .seg button[data-v="近景"]').click();
  await page.waitForSelector('[data-row=shot][data-override]');
  await page.waitForFunction(() => document.querySelector('#saved b').textContent === '已保存');
  pass('starter tier I commits and marks the override with 0px shift', near(before.h, (await rect(page, '#inspector')).h));
  await page.hover('[data-row=shot]');
  await page.locator('[data-row=shot] .insp-restore').click();
  pass('starter Restore AI clears the override', await page.locator('[data-row=shot][data-override]').count() === 0);
  await page.locator('#lang [data-lang=en]').click();
  await page.waitForFunction(() => document.documentElement.lang === 'en');
  await page.waitForTimeout(400);
  pass('starter switches to English from the core dictionary', (await page.locator('h1').textContent()) === 'Appears on demand.', await page.locator('h1').textContent());
  await page.locator('#theme button[data-scheme=pure]').click();
  const switched = await page.waitForFunction(() => document.documentElement.dataset.scheme === 'pure', null, {timeout: 5000}).then(() => true, () => false);
  pass('starter switches within the theme pair', switched, await page.evaluate(() => document.documentElement.dataset.scheme));
  await context.close();
}

const browser = await chromium.launch({executablePath: await requireBrowser(), args: ['--disable-gpu']});
await mkdir(OUT, {recursive: true});
const server = await serve(DIST), repo = await serve(REPO);
const targets = [['dist', `http://127.0.0.1:${server.address().port}/index.html`], ['single', pathToFileURL(SINGLE).href]];
try {
  for (const [target, base] of targets) {
    const context = await browser.newContext({viewport: SPEC.viewports[0], reducedMotion: 'no-preference'});
    const page = await context.newPage();
    watch(page, target);
    await open(page, base);
    const version = await page.locator('meta[name="ui-template-version"]').getAttribute('content');
    pass(`${target} meta ui-template-version is ${VERSION}`, version === VERSION, String(version));
    if (target === 'single') {
      const external = [];
      page.on('request', request => {if (!/^(data|blob|file|about):/.test(request.url())) external.push(request.url());});
      await open(page, base);
      pass('single file makes no network request', external.length === 0, external.slice(0, 3).join(' '));
    }
    await matrix(page, target, base);
    await page.setViewportSize(SPEC.viewports[0]);
    await open(page, base, {scheme: 'prism', lang: 'zh'});
    await page.locator('#fnd-editing').scrollIntoViewIfNeeded();
    await tierOne(page, target);
    await tierTwo(page, target);
    await tierThree(page, target);
    await engine(page, target);
    await phone(page, target);
    await open(page, base, {scheme: 'prism', lang: 'zh'});
    await rapid(page, target);
    await context.close();
  }
  await starter(`http://127.0.0.1:${repo.address().port}/templates/html/starter.html`);
  await stable(targets);
} catch (error) {
  pass('verification ran to completion', false, error.stack || String(error));
} finally {
  await browser.close();
  for (const each of [server, repo]) {each.closeAllConnections(); each.close();}
}
pass('zero console errors and page errors', errors.length === 0, errors.slice(0, 5).join(' | '));
const failed = results.filter(r => !r.ok);
console.log(`\n${results.length - failed.length}/${results.length} checks passed; screenshots in ${path.relative(REPO, OUT)}`);
process.exit(failed.length ? 1 : 0);
