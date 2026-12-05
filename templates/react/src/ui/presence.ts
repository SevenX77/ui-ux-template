import { useEffect, useState } from 'react';

/**
 * Keeps the last non-null value rendered for `ms` after it becomes null, so an
 * overlay can play its exit. `shown` turns true one frame after mounting, so
 * the enter transition has a start state.
 */
export function usePresence<T>(value: T | null, ms: number): { value: T | null; shown: boolean } {
  const [kept, setKept] = useState<T | null>(value);
  const [shown, setShown] = useState(false);
  const isOpen = value !== null;
  if (value !== null && value !== kept) setKept(value);
  useEffect(() => {
    if (isOpen) {
      let second = 0;
      const first = requestAnimationFrame(() => {
        second = requestAnimationFrame(() => setShown(true));
      });
      return () => {
        cancelAnimationFrame(first);
        cancelAnimationFrame(second);
      };
    }
    setShown(false);
    const timer = setTimeout(() => setKept(null), ms);
    return () => clearTimeout(timer);
  }, [isOpen, ms]);
  return { value: value ?? kept, shown: isOpen && shown };
}
