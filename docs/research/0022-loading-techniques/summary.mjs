/* Derives every figure of decision 0022, Part 1, from a raw bench file: node summary.mjs results.json */
import {readFileSync} from 'node:fs';
const d = JSON.parse(readFileSync(process.argv[2], 'utf8'));
const med = a => {const s = [...a].sort((x, y) => x - y), m = s.length >> 1; return s.length % 2 ? s[m] : (s[m - 1] + s[m]) / 2};
const arms = [...new Set(d.runs.map(r => r.arm))].sort(), of = (arm, kind) => d.runs.filter(r => r.arm === arm && r.kind === kind);
const range = a => `${med(a).toFixed(1)} (${Math.min(...a).toFixed(1)}–${Math.max(...a).toFixed(1)})`;
console.log(`browser ${d.browserVersion}, ${d.startedFor}, ${d.spec.replicates} replicates, ${d.spec.copies} copies, ${d.spec.steadyMs} ms steady\n`);
console.log('| arm | main thread ms | of it script ms | of it style+layout ms | renderer CPU ms | GPU process CPU ms | longest still time, busy ms | longest still time, unloaded ms | changed frames in the second half of the windows, busy / unloaded | share kept | verdict |\n| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |');
for (const arm of arms) {
  const s = of(arm, 'steady'), worst = k => of(arm, k).map(r => med(r.gaps)), late = k => of(arm, k).reduce((a, r) => a + r.late, 0), share = late('busy') / late('unloaded');
  console.log(`| ${arm} | ${range(s.map(r => r.taskMs))} | ${med(s.map(r => r.scriptMs)).toFixed(1)} | ${med(s.map(r => r.styleMs + r.layoutMs)).toFixed(1)} | ${range(s.map(r => r.rendererCpuMs))} | ${range(s.map(r => r.gpuCpuMs))} | ${range(worst('busy'))} | ${range(worst('unloaded'))} | ${late('busy')} / ${late('unloaded')} | ${arm.startsWith('control') ? '' : share.toFixed(2)} | ${arm.startsWith('control') ? 'control' : share >= .7 ? 'survives' : share <= .3 ? 'stalls' : 'no conclusion'} |`);
}
const heavy = of('control-heavy', 'steady'), most = Math.max(...arms.filter(a => !a.startsWith('control')).flatMap(a => of(a, 'steady').map(r => r.taskMs)));
console.log(`\ncontrol-heavy: script ms / (8 ms × frames) = ${heavy.map(r => (r.scriptMs / (d.spec.heavyMs * r.heavyFrames)).toFixed(2)).join(' ')}; its least main-thread time ${Math.min(...heavy.map(r => r.taskMs)).toFixed(0)} ms against at most ${most.toFixed(0)} ms in any arm`);
console.log('control-static changed frames (first picture included):', of('control-static', 'busy').concat(of('control-static', 'unloaded')).map(r => r.changed).join(' '));
console.log('page errors:', d.runs.reduce((a, r) => a + r.errors.length, 0));
