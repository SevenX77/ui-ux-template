import {useSyncExternalStore} from 'react';
import {Motion} from '@core/behavior/motion.js';
import {useLanguage} from './providers';

export type MotionSetting = 'auto' | 'lite';
export type MotionState = {setting: MotionSetting; level: 'full' | 'lite'; finding: 'rough' | null};

let snapshot: MotionState | null = null;
// One stable object per state, so React re-renders only when the motion state really changes.
const read = (): MotionState => {
  const now = Motion.get() as MotionState;
  if (!snapshot || snapshot.setting !== now.setting || snapshot.level !== now.level || snapshot.finding !== now.finding) snapshot = now;
  return snapshot;
};
const subscribe = (listener: () => void) => Motion.subscribe(() => listener());

/** The motion level of rule 37: `setting` is what the person chose, `level` what the page draws. */
export function useMotion() {
  const state = useSyncExternalStore(subscribe, read);
  return {...state, set: (mode: MotionSetting) => Motion.set(mode) as MotionState};
}

/** The one binary Auto/Performance switch: checked is Auto, unchecked is Lite. */
export function MotionSwitch({label, id}: {label: string; id?: string}) {
  const {setting, set} = useMotion();
  const {t} = useLanguage();
  return <button className="switch" role="switch" aria-checked={setting === 'auto'} aria-label={t(label)} id={id} onClick={() => set(setting === 'auto' ? 'lite' : 'auto')} />;
}

export {Motion};
