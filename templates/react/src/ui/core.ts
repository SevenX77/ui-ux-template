// Import the generated tokens and every core stylesheet in the canonical cascade order of core/build.py STYLE_ORDER (decision 0028).
import '@core/dist/tokens.css';
import '@core/styles/base.css';
import '@core/styles/forms.css';
import '@core/styles/overlays.css';
import '@core/styles/nav.css';
import '@core/styles/scenes.css';
import '@core/styles/more.css';
import '@core/styles/sf.css';
import '@core/styles/data.css';
import '@core/styles/advanced.css';
import gallery from '@core/dist/gallery.json';

const sf = import.meta.glob('@core/content/assets/sf/*.webp', {eager: true, query: '?url', import: 'default'}) as Record<string, string>;
const web = import.meta.glob('@core/content/assets/gallery/*.webp', {eager: true, query: '?url', import: 'default'}) as Record<string, string>;
for (const [path, url] of Object.entries(sf).sort(([a], [b]) => a.localeCompare(b))) {
  const stem = path.split('/').pop()!.replace(/\.webp$/, '');
  document.documentElement.style.setProperty(`--sf-${stem}`, `url("${url}")`);
}
gallery.forEach((item, i) => {
  const path = Object.keys(web).find(key => key.endsWith('/' + item.f));
  if (path) document.documentElement.style.setProperty(`--w${i}`, `url("${web[path]}")`);
});
// ES modules are singletons: every binding uses these one engine instances.
export {UX, whenSeen, countUp, revealAll} from '@core/behavior/ux.js';
export {Motion} from '@core/behavior/motion.js';
export {Forms} from '@core/behavior/forms.js';
export {Float} from '@core/behavior/float.js';
