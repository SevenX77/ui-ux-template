import {useEffect, useRef} from 'react';
import data from '@core/dist/assistant.json';
import riv from '@core/dist/assistant.riv?url';
import wasm from '@core/vendor/rive/rive.wasm?url';
import {Assistant as engine} from '@core/behavior/assistant.js';

export type AssistantMode = keyof typeof data.stills;
const load = () => import('@core/vendor/rive/canvas_advanced.mjs').then(module => ({runtime: module.default, wasm, riv}));
/** The assistant's avatar (decision 0022, rule 31). `label` names the state for assistive technology. */
export function AssistantAvatar({mode, label, id}: {mode: AssistantMode; label: string; id?: string}) {
  const host = useRef<HTMLDivElement>(null), avatar = useRef<ReturnType<typeof engine.mount> | null>(null), first = useRef(mode);
  useEffect(() => {avatar.current = engine.mount(host.current!, {data, load, mode: first.current}); return () => {avatar.current?.dispose(); avatar.current = null;};}, []);
  useEffect(() => {first.current = mode; avatar.current?.set(mode);}, [mode]);
  return <div className="asst av-l" id={id} role="img" aria-label={label} ref={host} />;
}
/** A state's still pose at list size. */
export function AssistantStill({mode}: {mode: AssistantMode}) {
  return <div className="asst av-s" aria-hidden="true"><div className="av-still" dangerouslySetInnerHTML={{__html: data.stills[mode]}} /></div>;
}
