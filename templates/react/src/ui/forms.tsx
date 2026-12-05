import {useCallback, useEffect, useId, useLayoutEffect, useMemo, useRef, useState, type KeyboardEvent, type ReactNode} from 'react';
import {Button, Dialog, DialogTrigger, Group, Input, NumberField, Popover} from 'react-aria-components';
import {Forms, UX} from './core';

/*
 * F4 three-tier editing bindings (decisions 0026 and 0028). The design lives in core/styles/forms.css and overlays.css and the
 * timing in core/behavior/forms.js; react-aria-components supplies only keyboard, focus and IME behaviour.
 * Tier I   InspectorRow + useAiValue (+ UnitNumber): the control is the reading; a change commits after a short pause.
 * Tier II  ProseEdit: only the clicked passage becomes a same-size field. GuardFold: second-order constraints fold into one
 *          line and open in an anchored frosted popover.
 * Tier III uses react-aria-components Form, TextField, Label, Input, Text and FieldError directly with the .frm/.fld classes.
 */

export type CommitStatus = 'ready' | 'saving' | 'saved';

/** A Tier I value proposed by AI: `change` commits after Forms.COMMIT_MS, `override` says it differs from AI, `restore` returns it. */
export function useAiValue<T>(ai: T, onCommit?: (value: T) => void, ms: number = Forms.COMMIT_MS) {
  const [value, setValue] = useState<T>(ai);
  const [status, setStatus] = useState<CommitStatus>('ready');
  const latest = useRef(onCommit);
  latest.current = onCommit;
  const queue = useMemo(() => Forms.commitLater((next: T) => {latest.current?.(next); setStatus('saved');}, ms), [ms]);
  useEffect(() => () => queue.flush(), [queue]);
  const change = useCallback((next: T) => {setValue(next); setStatus('saving'); queue.push(next);}, [queue]);
  return {value, change, status, override: !Object.is(value, ai), restore: () => change(ai)};
}

/** The combined status of several Tier I values: saving while any saves, saved once any saved, otherwise ready. */
export function commitStatus(...all: CommitStatus[]): CommitStatus {
  return all.includes('saving') ? 'saving' : all.includes('saved') ? 'saved' : 'ready';
}

/** One aligned inspector row: label column, the control itself, and a Restore AI action that holds its place. */
export function InspectorRow({label, override, overrideLabel, restoreLabel, onRestore, id, children}: {
  label: ReactNode;
  override?: boolean;
  overrideLabel?: string;
  restoreLabel: ReactNode;
  onRestore: () => void;
  id?: string;
  children: ReactNode;
}) {
  return <div className="insp-row" data-override={override || undefined} data-row={id}>
    <span className="insp-k"><i className="insp-override" title={override ? overrideLabel : undefined} aria-label={override ? overrideLabel : undefined} role={override ? 'img' : undefined} /><span>{label}</span></span>
    <div className="insp-ctrl">{children}</div>
    <button type="button" className="insp-restore" onClick={onRestore} disabled={!override} aria-hidden={!override || undefined}>{restoreLabel}</button>
  </div>;
}

/** An exact number with a unit: react-aria-components NumberField (keyboard, wheel and IME safe) in the core .num-field look. */
export function UnitNumber({label, value, onChange, min, max, step = 1, unit, decrementLabel, incrementLabel}: {
  label: string;
  value: number;
  onChange: (value: number) => void;
  min?: number;
  max?: number;
  step?: number;
  unit?: ReactNode;
  decrementLabel?: string;
  incrementLabel?: string;
}) {
  return <>
    <NumberField aria-label={label} value={value} minValue={min} maxValue={max} step={step} onChange={next => {if (!Number.isNaN(next)) onChange(next);}}>
      <Group className="num-field"><Button slot="decrement" aria-label={decrementLabel}>−</Button><Input /><Button slot="increment" aria-label={incrementLabel}>+</Button></Group>
    </NumberField>
    {unit !== undefined && <span className="num-unit">{unit}</span>}
  </>;
}

/**
 * Tier II first-order prose: reads as text; a click, Enter or Space turns only this passage into an auto-sizing field with the
 * same type metrics, so neighbours do not move. Enter or leaving saves, Shift+Enter adds a line, Esc cancels (UX.dismiss).
 */
export function ProseEdit({value, onSave, label, hint}: {value: string; onSave: (value: string) => void; label: string; hint?: ReactNode}) {
  const [editing, setEditing] = useState(false);
  const [draft, setDraft] = useState(value);
  const area = useRef<HTMLTextAreaElement>(null);
  const settled = useRef(false);
  const hintId = useId();
  const finish = useCallback((save: boolean) => {
    if (settled.current) return;
    settled.current = true;
    const text = area.current?.value ?? '';
    if (save && text.trim() && text !== value) onSave(text);
    setEditing(false);
  }, [onSave, value]);
  useLayoutEffect(() => {
    const el = area.current;
    if (!editing || !el) return;
    settled.current = false;
    el.focus();
    el.setSelectionRange(el.value.length, el.value.length);
    const unsize = Forms.autoResize(el);
    const undismiss = UX.dismiss(UX.LAYER.panel, () => finish(false));
    return () => {unsize(); undismiss();};
  }, [editing, finish]);
  const open = () => {setDraft(value); setEditing(true);};
  const keys = Forms.imeSafe((event: KeyboardEvent<HTMLTextAreaElement>) => {
    if (event.key === 'Enter' && (!event.shiftKey || event.metaKey || event.ctrlKey)) {event.preventDefault(); finish(true);}
  });
  return <div>
    {editing
      ? <textarea ref={area} className="prose-edit" rows={1} value={draft} aria-label={label} aria-describedby={hint ? hintId : undefined} onChange={event => setDraft(event.target.value)} onBlur={() => finish(true)} onKeyDown={keys} />
      : <div className="prose-edit" role="button" tabIndex={0} aria-label={label} aria-describedby={hint ? hintId : undefined} onClick={open} onKeyDown={event => {if (event.key === 'Enter' || event.key === ' ') {event.preventDefault(); open();}}}>{value}</div>}
    {hint && <div className="prose-hint" id={hintId}>{hint}</div>}
  </div>;
}

export type GuardWords = {label: string; must: string; avoid: string; none: string; edit: string; add: string; remove: string; close: string; sep: string; colon: string};

/**
 * Tier II second-order guardrails: one quiet summary line (须有 · 忌, must · avoid) that opens an anchored frosted popover.
 * Edits show in the summary at once; Esc (on the core dismissal stack) or a click outside closes it.
 */
export function GuardFold({must, avoid, onChange, words, offset}: {
  must: string[];
  avoid: string[];
  onChange: (next: {must: string[]; avoid: string[]}) => void;
  words: GuardWords;
  offset?: number;
}) {
  const [open, setOpen] = useState(false);
  useEffect(() => open ? UX.dismiss(UX.LAYER.popover, () => setOpen(false)) : undefined, [open]);
  const line = (list: string[]) => list.length ? list.join(words.sep) : words.none;
  const section = (key: 'must' | 'avoid', title: string, list: string[]) => {
    const add = Forms.imeSafe((event: KeyboardEvent<HTMLInputElement>) => {
      if (event.key !== 'Enter') return;
      event.preventDefault();
      const text = event.currentTarget.value.trim();
      if (!text || list.includes(text)) return;
      onChange({must, avoid, [key]: [...list, text]});
      event.currentTarget.value = '';
    });
    return <div className="guard-sec" data-guard={key}>
      <span className="lab">{title}</span>
      <div className="guard-tags">{list.map(item => <span className="tag" key={item}>{item}<button type="button" className="tag-x" aria-label={`${words.remove} ${item}`} onClick={() => onChange({must, avoid, [key]: list.filter(other => other !== item)})}>×</button></span>)}</div>
      <input className="input" placeholder={words.add} aria-label={`${title} · ${words.add}`} onKeyDown={add} />
    </div>;
  };
  return <DialogTrigger isOpen={open} onOpenChange={setOpen}>
    <Button className="guard-fold" aria-label={`${words.edit}: ${words.must}${words.colon}${line(must)}; ${words.avoid}${words.colon}${line(avoid)}`}>
      <span><b>{words.must}</b>{words.colon}{line(must)} · <b>{words.avoid}</b>{words.colon}{line(avoid)}</span><i aria-hidden="true">▾</i>
    </Button>
    <Popover className="ov-pop" placement="bottom start" offset={offset} isKeyboardDismissDisabled>
      <Dialog className="ov-dialog" aria-label={words.label}>
        <div className="ov-dialog-h"><b>{words.label}</b><button type="button" className="ov-close" aria-label={words.close} onClick={() => setOpen(false)}>✕</button></div>
        {section('must', words.must, must)}
        {section('avoid', words.avoid, avoid)}
      </Dialog>
    </Popover>
  </DialogTrigger>;
}
