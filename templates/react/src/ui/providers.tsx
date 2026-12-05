import {createContext, useCallback, useContext, useLayoutEffect, useMemo, useRef, useState, type ReactNode} from 'react';
import {flushSync} from 'react-dom';
import themesData from '@core/tokens/themes.json';
import dictionary from '@core/dist/dictionary.json';
import chrome from '@core/content/chrome.json';
import {LANG, tr, useDictionary} from '@core/i18n/i18n.js';
import {transitionLanguage} from '@core/behavior/ux.js';
import {UX} from './core';
import {Motion} from '@core/behavior/motion.js';

useDictionary(dictionary);
// The motion level of rule 37 is set on <html> before the first render, as the HTML template does on load.
Motion.init();
export type Language = 'zh' | 'en';
export type Theme = typeof themesData.themes[number];
type ThemeEvent = {clientX: number; clientY: number};
const read = (key: string) => {try {return new URLSearchParams(location.hash.slice(1)).get(key) || localStorage.getItem(key);} catch {return null;}};
const save = (key: string, value: string) => {try {localStorage.setItem(key, value);} catch { /* Storage can be unavailable in embedded projects. */ }};
type ThemeActions = {setScheme: (scheme: string, event?: ThemeEvent) => void; togglePair: () => void};
type ThemeValue = ThemeActions & {scheme: string; themes: Theme[]; pairs: Theme[][]};
const pairs = themesData.themes.filter(theme => theme.mode === 'light').map(theme => [theme, themesData.themes.find(pair => pair.id === theme.pair)!]);
const ThemeContext = createContext<ThemeValue | null>(null);
// Components that only change the theme read the stable actions, so a theme change does not re-render them.
const ThemeActionsContext = createContext<ThemeActions | null>(null);
const nextFrame = (fn: () => void) => requestAnimationFrame(() => fn());
export function ThemeProvider({children}: {children: ReactNode}) {
  const [scheme, update] = useState(() => {const saved = read('scheme'); return themesData.themes.some(theme => theme.id === saved) ? saved! : themesData.default;});
  // current is the scheme on the page; wanted is the latest request. A view transition applies wanted when its
  // update runs, so the last click wins even when a later request is applied before an earlier transition's update.
  const current = useRef(scheme), wanted = useRef(scheme);
  const apply = useCallback(() => {
    const next = wanted.current;
    if (next === current.current) return;
    // UX.retheme starts no colour transitions, so hundreds of them do not restyle every frame of the reveal;
    // the sliding indicators and theme cards still move.
    UX.retheme(() => {document.documentElement.dataset.scheme = next; current.current = next; flushSync(() => update(next));});
    save('scheme', next);
    // Canvas and Rive listeners repaint after the transition has captured its snapshot, not inside it.
    nextFrame(() => document.dispatchEvent(new Event('schemechange')));
  }, []);
  const setScheme = useCallback((next: string, event?: ThemeEvent) => {
    if (next === wanted.current || !themesData.themes.some(theme => theme.id === next)) return;
    wanted.current = next;
    if (!event) {apply(); return;}
    const x = event.clientX, y = event.clientY;
    const radius = Math.hypot(Math.max(x, innerWidth - x), Math.max(y, innerHeight - y));
    // UX.transition applies at once, without a view transition, when one is running, motion is lite or reduced, or the API is missing.
    UX.transition(apply).ready.then(() => document.documentElement.animate({clipPath: [chrome.themeTransition.start.replaceAll('{x}', String(x)).replaceAll('{y}', String(y)), `circle(${radius}px at ${x}px ${y}px)`]}, {...chrome.themeTransition, pseudoElement: '::view-transition-new(root)'})).catch(() => {});
  }, [apply]);
  const togglePair = useCallback(() => {const theme = themesData.themes.find(theme => theme.id === wanted.current)!; setScheme(theme.pair);}, [setScheme]);
  useLayoutEffect(() => {document.documentElement.dataset.scheme = scheme;}, [scheme]);
  useLayoutEffect(() => {window.setScheme = setScheme; window.switchTheme = setScheme; return () => {delete window.setScheme; delete window.switchTheme;};}, [setScheme]);
  const actions = useMemo(() => ({setScheme, togglePair}), [setScheme, togglePair]);
  const value = useMemo(() => ({scheme, themes: themesData.themes, pairs, ...actions}), [scheme, actions]);
  return <ThemeActionsContext.Provider value={actions}><ThemeContext.Provider value={value}>{children}</ThemeContext.Provider></ThemeActionsContext.Provider>;
}
export function useTheme() {const value = useContext(ThemeContext); if (!value) throw new Error('Wrap the page in ThemeProvider.'); return value;}
export function useThemeActions() {const value = useContext(ThemeActionsContext); if (!value) throw new Error('Wrap the page in ThemeProvider.'); return value;}
type LanguageValue = {lang: Language; t: (text: string) => string; setLanguage: (language: Language, now?: boolean) => void};
const LanguageContext = createContext<LanguageValue | null>(null);
export function LanguageProvider({children}: {children: ReactNode}) {
  const requested = useRef<Language>(read('lang') === 'en' ? 'en' : 'zh');
  // HTML measures the source-language layout before applying the saved locale.
  // Keep both phases in React state, including native first-layout quirks.
  const [lang, update] = useState<Language>('zh');
  useLayoutEffect(() => {if (requested.current !== 'zh') update(requested.current);}, []);
  const current = useRef(lang); current.current = lang;
  LANG.cur = lang; document.documentElement.lang = lang;
  const setLanguage = useCallback((next: Language, now = false) => {
    if (next !== 'zh' && next !== 'en') return;
    if (next === current.current && !now) return;
    transitionLanguage(() => {LANG.cur = next; document.documentElement.lang = next; current.current = next; flushSync(() => update(next)); save('lang', next); document.dispatchEvent(new Event('langchange'));}, now);
  }, []);
  useLayoutEffect(() => {window.setLang = setLanguage; return () => {delete window.setLang;};}, [setLanguage]);
  const t = useCallback((text: string) => tr(text), [lang]);
  return <LanguageContext.Provider value={{lang, t, setLanguage}}>{children}</LanguageContext.Provider>;
}
export function useLanguage() {const value = useContext(LanguageContext); if (!value) throw new Error('Wrap the page in LanguageProvider.'); return value;}
export function UIProvider({children}: {children: ReactNode}) {return <ThemeProvider><LanguageProvider>{children}</LanguageProvider></ThemeProvider>;}

declare global {
  interface Window {
    setScheme?: (scheme: string, event?: ThemeEvent) => void;
    switchTheme?: (scheme: string, event?: ThemeEvent) => void;
    setLang?: (language: Language, now?: boolean) => void;
    UX?: typeof UX;
    segScan?: () => void;
  }
}
