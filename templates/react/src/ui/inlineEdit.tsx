import {useLayoutEffect, useRef, useState, type CSSProperties} from 'react';
import {LAYER, useDismiss} from './dismiss';

/**
 * The one in-place text edit (`.ie`, rule 33 and decision 0023). A short field becomes editable in place, keeping its font,
 * size and position; Enter or a click outside saves the trimmed text, Escape cancels. A long field is a text box that
 * saves on blur or Ctrl/Cmd+Enter.
 */
export function InlineEdit({value, onSave, mode = 'short', label, id, style}: {
  value: string;
  onSave: (value: string) => void;
  mode?: 'short' | 'long';
  label?: string;
  id?: string;
  style?: CSSProperties;
}) {
  const ref = useRef<HTMLSpanElement>(null);
  const [editing, setEditing] = useState(false);
  const before = useRef(value);
  const end = (save: boolean) => {
    const el = ref.current;
    if (!el || !editing) return;
    const text = el.textContent?.trim() ?? '';
    if (save && text && text !== before.current.trim()) onSave(text);
    else el.textContent = before.current;
    setEditing(false);
  };
  useDismiss(editing, LAYER.panel, () => end(false));
  // The text is written here, not as React children: the browser owns the text node while it is edited.
  useLayoutEffect(() => {if (!editing && ref.current && ref.current.textContent !== value) ref.current.textContent = value;}, [value, editing]);
  if (mode === 'long') {
    return <textarea className="ie" aria-label={label} id={id} style={style} defaultValue={value}
      onFocus={event => {before.current = event.currentTarget.value;}}
      onBlur={event => {const text = event.currentTarget.value; if (text !== before.current) onSave(text);}}
      onKeyDown={event => {
        if (event.nativeEvent.isComposing) return;
        if (event.key === 'Enter' && (event.ctrlKey || event.metaKey)) {event.preventDefault(); event.currentTarget.blur();}
        if (event.key === 'Escape') {event.currentTarget.value = before.current; event.currentTarget.blur();}
      }} />;
  }
  const begin = () => {
    if (editing) return;
    before.current = ref.current?.textContent ?? value;
    setEditing(true);
    requestAnimationFrame(() => ref.current?.focus());
  };
  return <span ref={ref} className={'ie' + (editing ? ' on' : '')} data-ie="short" role="textbox" tabIndex={0} aria-label={label} id={id} style={style}
    contentEditable={editing ? true : undefined} suppressContentEditableWarning
    onClick={begin} onBlur={() => end(true)}
    onKeyDown={event => {
      if (event.nativeEvent.isComposing || event.key !== 'Enter') return;
      event.preventDefault();
      if (editing) end(true); else begin();
    }} />;
}
