import {useEffect, useRef} from 'react';
import controls from '@core/content/controls.json';
import {loadingField} from '@core/behavior/loading.js';
import {useLanguage} from './providers';

const {shapes, field, name} = controls.loading;
export type LoadingKind = 'ring' | 'dots' | 'bars' | 'line' | 'draw' | 'field';
function Field() {
  const ref = useRef<HTMLCanvasElement>(null);
  useEffect(() => loadingField(ref.current!, field), []);
  return <canvas ref={ref} />;
}
/** One loading indicator (decision 0022, rule 30). `small` is the 16px form inside a control. */
export function Loading({kind, small}: {kind: LoadingKind; small?: boolean}) {
  const {t} = useLanguage();
  return <span className={`ld ld-${kind}${small ? ' sm' : ''}`} role="progressbar" aria-label={t(name)}>{
    kind === 'ring' ? <svg viewBox={shapes.viewBox} aria-hidden="true">{['ld-t', 'ld-a'].map(part => <circle key={part} className={part} {...shapes.ring} pathLength={1} />)}</svg>
    : kind === 'draw' ? <svg viewBox={shapes.viewBox} aria-hidden="true">{['ld-t', 'ld-a'].map(part => <path key={part} className={part} d={shapes.draw} pathLength={1} />)}</svg>
    : kind === 'field' ? <Field />
    : Array.from({length: shapes.parts[kind]}, (_, i) => <i key={i} />)
  }</span>;
}
