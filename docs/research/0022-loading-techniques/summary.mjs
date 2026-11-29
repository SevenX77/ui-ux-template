/* Derives every figure of decision 0022, Part 1, from a raw bench file: node summary.mjs results.json */
import {readFileSync} from 'node:fs';
const d = JSON.parse(readFileSync(process.argv[2], 'utf8'));
const med = a => {const s = [...a].sort((x, y) => x - y), m = s.length >> 1; return s.length % 2 ? s[m] : (s[m - 1] + s[m]) / 2};
const arms = [...new Set(d.runs.map(r => r.arm))].sort(), of = (arm, kind) => d.runs.filter(r => r.arm === arm && r.kind === kind);
const range = a => `${med(a).toFixed(1)} (${Math.min(...a).toFixed(1)}–${Math.max(...a).toFixed(1)})`;
console.log(`browser ${d.browserVersion}, ${d.startedFor}, ${d.spec.replicates} replicates, ${d.spec.copies} copies, ${d.spec.steadyMs} ms steady\n`);
console.log('| arm | main thread ms | of it script ms | of it style+layout ms | renderer CPU ms | GPU process CPU ms | longest still time, busy ms | longest still time, unloaded ms |\n| --- | --- | --- | --- | --- | --- | --- | --- |');
for (const arm of arms) {
  const s = of(arm, 'steady'), worst = k => of(arm, k).map(r => med(r.gaps));
  console.log(`| ${arm} | ${range(s.map(r => r.taskMs))} | ${med(s.map(r => r.scriptMs)).toFixed(1)} | ${med(s.map(r => r.styleMs + r.layoutMs)).toFixed(1)} | ${range(s.map(r => r.rendererCpuMs))} | ${range(s.map(r => r.gpuCpuMs))} | ${range(worst('busy'))} | ${range(worst('unloaded'))} |`);
}
console.log('\npage errors:', d.runs.reduce((a, r) => a + r.errors.length, 0));
