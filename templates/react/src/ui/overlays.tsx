import {useEffect, useLayoutEffect, useRef, useState, useSyncExternalStore, type CSSProperties, type ReactNode} from 'react';
import {createPortal} from 'react-dom';
import chrome from '@core/content/chrome.json';
import {useLanguage} from './providers';
import {LAYER, useDismiss} from './dismiss';
import {usePresence} from './presence';

type ModalContent = ReactNode | (() => ReactNode);
let content: ModalContent = null;
let returnFocus: HTMLElement | null = null;
const modalListeners = new Set<() => void>();
const notifyModal = () => modalListeners.forEach(listener => listener());
export function openModal(node: ModalContent) {
  if (!content) returnFocus = document.activeElement as HTMLElement;
  content = node; notifyModal();
}
export function closeModal() {
  if (!content) return;
  content = null; notifyModal();
  const target = returnFocus?.isConnected && !(returnFocus as HTMLButtonElement).disabled ? returnFocus : returnFocus?.closest('[data-cmp]')?.querySelector<HTMLElement>('button:not([disabled]),input') || document.querySelector<HTMLElement>('#barIn button');
  target?.focus(); returnFocus = null;
}
export function ModalHost() {
  const node = useSyncExternalStore(listener => {modalListeners.add(listener); return () => {modalListeners.delete(listener);};}, () => content);
  const ref = useRef<HTMLDivElement>(null);
  const {t} = useLanguage();
  // Escape closes the modal through the core dismissal stack (rule 35).
  useDismiss(!!node, LAYER.modal, closeModal);
  const stops = () => [...(ref.current?.querySelectorAll<HTMLElement>('button:not([disabled]),a[href],input:not([disabled]),textarea,[tabindex]:not([tabindex="-1"])') || [])].filter(el => el.getClientRects().length && getComputedStyle(el).visibility !== 'hidden');
  useLayoutEffect(() => {if (node) (stops()[0] || ref.current)?.focus();}, [node]);
  useEffect(() => {
    if (!node) return;
    const key = (e: KeyboardEvent) => {if (!content) return; if (e.key !== 'Tab') return; const all = stops(), first = all[0] || ref.current!, last = all.at(-1) || first; if (e.shiftKey && (document.activeElement === first || !all.includes(document.activeElement as HTMLElement))) {e.preventDefault(); last.focus();} else if (!e.shiftKey && (document.activeElement === last || !all.includes(document.activeElement as HTMLElement))) {e.preventDefault(); first.focus();}};
    const focus = (e: FocusEvent) => {if (content && !ref.current?.contains(e.target as Node)) (stops()[0] || ref.current)?.focus();};
    document.addEventListener('keydown', key); document.addEventListener('focusin', focus);
    return () => {document.removeEventListener('keydown', key); document.removeEventListener('focusin', focus);};
  }, [node]);
  return <div className={'scrim' + (node ? ' show' : '')} id="scrim" onMouseDown={e => {if (e.target === e.currentTarget) closeModal();}}><div id="scrimIn" ref={ref} role={node ? 'dialog' : undefined} aria-modal={node ? true : undefined} aria-label={node ? t('预览') : undefined} tabIndex={node ? -1 : undefined}>{typeof node === 'function' ? node() : node}</div></div>;
}
type Toast = {id: number; text: string; out: boolean};
let nextToast = 0;
const toastListeners = new Set<(text: string) => void>();
export function toast(text: string) {toastListeners.forEach(listener => listener(text));}
export function ToastHost() {
  const [items, setItems] = useState<Toast[]>([]);
  const {t} = useLanguage();
  useEffect(() => {
    const timers = new Set<ReturnType<typeof setTimeout>>();
    const receive = (text: string) => {const id = nextToast++; setItems(items => [...items, {id, text, out: false}]); timers.add(setTimeout(() => {setItems(items => items.map(item => item.id === id ? {...item, out: true} : item)); timers.add(setTimeout(() => setItems(items => items.filter(item => item.id !== id)), chrome.toast.exitDuration));}, chrome.toast.duration));};
    toastListeners.add(receive); return () => {toastListeners.delete(receive); timers.forEach(clearTimeout);};
  }, []);
  return <div className="toast-host" id="toasts">{items.map(item => <div key={item.id} className={'toast' + (item.out ? ' out' : '')}>{t(item.text)}</div>)}</div>;
}

const EXIT_MODAL = 260;
const EXIT_MENU = 200;
const EDGE = 12;
const stopsIn = (box: HTMLElement | null) => [...(box?.querySelectorAll<HTMLElement>('button:not([disabled]),a[href],input:not([disabled]),textarea,[tabindex]:not([tabindex="-1"])') ?? [])].filter(el => el.getClientRects().length && getComputedStyle(el).visibility !== 'hidden');

/**
 * A named dialog on the template's scrim with an exit (decision 0023, rule 35). `wide` locks a fixed height so switching tabs
 * never moves it, `fullscreen` fills the window, and `dockClear` keeps it clear of a persistent dock below.
 */
export function DialogHost<T extends string>({name, label, wide, fullscreen = false, dockClear, onClose, children}: {
  name: T | null;
  label: (name: T) => string;
  wide?: (name: T) => boolean;
  fullscreen?: boolean;
  dockClear?: number;
  onClose: () => void;
  children: (name: T) => ReactNode;
}) {
  const {value} = usePresence(name, EXIT_MODAL);
  const box = useRef<HTMLDivElement>(null);
  const returnTo = useRef<HTMLElement | null>(null);
  useDismiss(name !== null, LAYER.modal, onClose);
  useEffect(() => {
    if (name === null) return;
    returnTo.current = document.activeElement as HTMLElement | null;
    box.current?.focus({preventScroll: true});
    const onKey = (event: KeyboardEvent) => {
      if (event.key !== 'Tab') return;
      const all = stopsIn(box.current), first = all[0] ?? box.current!, last = all[all.length - 1] ?? first, at = document.activeElement as HTMLElement;
      if (event.shiftKey && (at === first || !all.includes(at))) {event.preventDefault(); last.focus();}
      else if (!event.shiftKey && (at === last || !box.current?.contains(at))) {event.preventDefault(); first.focus();}
    };
    document.addEventListener('keydown', onKey);
    return () => {document.removeEventListener('keydown', onKey); if (returnTo.current?.isConnected) returnTo.current.focus({preventScroll: true});};
  }, [name]);
  const size = value ? [wide?.(value) ? 'scrim-wide' : '', fullscreen ? 'scrim-full' : ''].filter(Boolean).join(' ') : '';
  return <div className={'scrim' + (dockClear !== undefined ? ' docked' : '') + (value ? ' show' : '') + (value && name === null ? ' out' : '')}
    style={dockClear !== undefined ? {'--dock-clear': dockClear + 'px'} as CSSProperties : undefined}
    onMouseDown={event => {if (event.target === event.currentTarget) onClose();}}>
    {value && <div key={value} className={size || undefined} data-surface={value} ref={box} role="dialog" aria-modal="true" aria-label={label(value)} tabIndex={-1}>
      <div className="panel">{children(value)}</div>
    </div>}
  </div>;
}

export interface MenuPoint {x: number; y: number}
/** `below-end` hangs the menu under its control with both right edges aligned. */
export type MenuSide = 'below' | 'below-end' | 'right' | 'point';

/** A frosted portal menu anchored to a control or a point; it closes on Escape (menu layer), an outside press or window blur. */
export function Menu({open, anchor, side, label, className = '', onClose, children}: {
  open: boolean;
  anchor: HTMLElement | MenuPoint | null;
  side: MenuSide;
  label: string;
  className?: string;
  onClose: () => void;
  children: ReactNode;
}) {
  const {value, shown} = usePresence<true>(open ? true : null, EXIT_MENU);
  const last = useRef(children);
  if (open) last.current = children;
  const ref = useRef<HTMLDivElement>(null);
  const [place, setPlace] = useState<CSSProperties>({});
  useDismiss(open, LAYER.menu, onClose);
  const mounted = value !== null;
  useLayoutEffect(() => {
    const menu = ref.current, from = anchor;
    if (!open || !menu || !from) return;
    const put = () => {
      const w = menu.offsetWidth, h = menu.offsetHeight;
      let x: number, y: number, origin: string;
      if (from instanceof HTMLElement) {
        const r = from.getBoundingClientRect();
        x = side === 'right' ? r.right + EDGE : side === 'below-end' ? r.right - w : r.left;
        y = side === 'right' ? r.top + r.height / 2 - h / 2 : r.bottom + 8;
        origin = side === 'right' ? 'left center' : side === 'below-end' ? 'top right' : 'top left';
      } else {x = from.x; y = from.y; origin = 'top left';}
      const left = Math.round(Math.max(EDGE, Math.min(x, innerWidth - w - EDGE))), top = Math.round(Math.max(EDGE, Math.min(y, innerHeight - h - EDGE)));
      setPlace(now => now.left === left && now.top === top && now.transformOrigin === origin ? now : {left, top, transformOrigin: origin});
    };
    put();
    const observer = new ResizeObserver(put);
    observer.observe(menu);
    return () => observer.disconnect();
  }, [open, mounted, anchor, side]);
  useEffect(() => {if (!mounted) setPlace(now => Object.keys(now).length ? {} : now);}, [mounted]);
  useEffect(() => {
    if (!open) return;
    const outside = (event: PointerEvent) => {
      const target = event.target as Node;
      if (ref.current?.contains(target)) return;
      if (anchor instanceof HTMLElement && anchor.contains(target)) return;
      onClose();
    };
    addEventListener('pointerdown', outside, true); addEventListener('blur', onClose);
    return () => {removeEventListener('pointerdown', outside, true); removeEventListener('blur', onClose);};
  }, [open, anchor, onClose]);
  if (!value) return null;
  return createPortal(<div ref={ref} className={`menu pop fixed ${className}${shown ? ' show' : ''}`} style={place} role="menu" aria-label={label} onContextMenu={event => event.preventDefault()}>{open ? children : last.current}</div>, document.body);
}

/** One entry of a portal menu. */
export function MenuItem({icon, on, aside, disabled, onClick, children}: {icon?: ReactNode; on?: boolean; aside?: ReactNode; disabled?: boolean; onClick: () => void; children: ReactNode}) {
  return <button type="button" role="menuitem" className={'mi' + (on ? ' on' : '')} aria-current={on || undefined} disabled={disabled} onClick={onClick}>{icon}<span>{children}</span>{aside}</button>;
}

const Chevron = () => <svg width="13" height="13" viewBox="0 0 16 16" aria-hidden="true"><path d="M6 3.5 10.5 8 6 12.5" fill="none" stroke="currentColor" strokeWidth="1.6" strokeLinecap="round" strokeLinejoin="round" /></svg>;

/** A menu entry that opens a further menu beside it, on hover or with a click. Siblings share which one is open. */
export function SubMenu({id, openId, onOpen, icon, label, aside, children}: {id: string; openId: string | null; onOpen: (id: string | null) => void; icon?: ReactNode; label: ReactNode; aside?: ReactNode; children: ReactNode}) {
  const open = openId === id;
  const host = useRef<HTMLElement>(null), panel = useRef<HTMLElement>(null), hovered = useRef(false);
  const [place, setPlace] = useState({flip: false, shift: 0});
  useLayoutEffect(() => {
    if (!open || !host.current || !panel.current) return;
    const at = host.current.getBoundingClientRect(), {offsetWidth: w, offsetHeight: h} = panel.current;
    setPlace({flip: at.right + w + EDGE > innerWidth && at.left - w > EDGE, shift: Math.min(0, innerHeight - EDGE - h - at.top)});
  }, [open]);
  return <section ref={host} className="menu-sub-host" onPointerEnter={event => {if (event.pointerType !== 'mouse') return; hovered.current = true; onOpen(id);}} onPointerLeave={() => {hovered.current = false;}}>
    <button type="button" role="menuitem" className={'mi' + (open ? ' open' : '')} aria-haspopup="menu" aria-expanded={open} onClick={() => onOpen(open && !hovered.current ? null : id)}>{icon}<span>{label}</span>{aside}<Chevron /></button>
    {open && <section ref={panel} className={'menu-sub' + (place.flip ? ' flip' : '')} role="menu" style={{top: place.shift}}>{children}</section>}
  </section>;
}

/** One value out of many, behind a frosted menu. */
export function Picker({label, value, options, onPick}: {label: string; value: string; options: Array<{value: string; label: string}>; onPick: (value: string) => void}) {
  const [open, setOpen] = useState(false);
  const button = useRef<HTMLButtonElement>(null);
  const close = useRef(() => setOpen(false)).current;
  return <>
    <button ref={button} type="button" className="picker" aria-haspopup="menu" aria-expanded={open} onClick={() => setOpen(v => !v)}><span>{label}</span><b>{options.find(option => option.value === value)?.label ?? value}</b></button>
    <Menu open={open} anchor={button.current} side="below" label={label} className="menu-scroll" onClose={close}>
      {options.map(option => <MenuItem key={option.value} on={option.value === value} onClick={() => {onPick(option.value); setOpen(false);}}>{option.label}</MenuItem>)}
    </Menu>
  </>;
}
