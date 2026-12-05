import {useEffect, useRef} from 'react';
import {UX} from './core';

/** Layers in closing order (rule 35): one Escape press closes the frontmost open layer only. The values belong to core. */
export const LAYER = UX.LAYER;
export type Layer = (typeof LAYER)[keyof typeof LAYER];

/** Registers `close` on the core dismissal stack (`UX.dismiss`) while `active` is true. */
export function useDismiss(active: boolean, layer: number, close: () => void) {
  const latest = useRef(close);
  latest.current = close;
  useEffect(() => {
    if (!active) return;
    return UX.dismiss(layer, () => latest.current());
  }, [active, layer]);
}
