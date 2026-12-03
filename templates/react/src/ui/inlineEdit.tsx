import {useEffect, useLayoutEffect, useRef, useState, type ReactNode} from 'react';

/**
 * In-place edit (decision 0024, rule 38). The value is its own trigger: a click or Enter opens a field that covers the value's own
 * box, so nothing around it moves; Enter or leaving saves, Esc cancels. A chooser that does not fit the box (a list, a slider) opens
 * as a floating panel under the value instead. The five states of a save are core's: idle, saving (the new value dimmed in place),
 * saved, refused (the old value back and the reason under it) and offline (the trigger disabled, the reason as its tip).
 */
export type InlineEditState = 'idle' | 'editing' | 'saving' | 'saved' | 'refused' | 'offline';

export interface InlineEditChooser {
  /** The value the chooser opens on. */
  value: string;
  /** Saves `next`; the panel closes. */
  commit: (next: string) => void;
  /** Closes the panel without saving. */
  cancel: () => void;
}

export interface InlineEditProps {
  /** The value at rest, as text; it is also what the field opens with. */
  value: string;
  /** The field's accessible name. */
  label: string;
  /** Stores `next`; a rejection's message is shown under the value and the old value returns. */
  onSave: (next: string) => Promise<void>;
  /** Where set, editing is not possible now and this says why (the offline state). */
  disabled?: string;
  /** A field of several lines: Enter saves, Shift+Enter breaks the line. */
  multiline?: boolean;
  /** Digits in table figures. */
  numeric?: boolean;
  /** What the value shows at rest, where it is more than its text. */
  children?: ReactNode;
  /** How a value being saved shows in place, where its text is not what a person reads (a chooser's choice). */
  format?: (pending: string) => ReactNode;
  /** A chooser in a floating panel instead of the text field. */
  chooser?: (control: InlineEditChooser) => ReactNode;
  /** The pencil's path, in a 16 × 16 box. */
  pen?: string;
  className?: string;
  /** Told whenever the state changes, so a cell can show its source (for example `Manual` once saved). */
  onState?: (state: InlineEditState) => void;
}

const PEN = 'M10.5 3.5l2 2M3 13l.6-2.6L10.5 3.5l2 2-6.9 6.9z';

export function InlineEdit({value, label, onSave, disabled, multiline, numeric, children, format, chooser, pen = PEN, className = '', onState}: InlineEditProps) {
  const [state, setState] = useState<InlineEditState>(disabled ? 'offline' : 'idle');
  const [draft, setDraft] = useState(value);
  // The value being saved stands in place of the stored one until the save ends.
  const [pending, setPending] = useState<string | null>(null);
  const [refusal, setRefusal] = useState('');
  const trigger = useRef<HTMLButtonElement>(null);
  const field = useRef<HTMLInputElement & HTMLTextAreaElement>(null);
  const box = useRef<HTMLDivElement>(null);
  const live = useRef(true);
  useEffect(() => {
    // Set again on every mount: a development remount runs the cleanup once before the component stays.
    live.current = true;
    return () => void (live.current = false);
  }, []);
  useEffect(() => {
    setState((now) => (disabled ? 'offline' : now === 'offline' ? 'idle' : now));
  }, [disabled]);
  useEffect(() => onState?.(state), [state]);
  useLayoutEffect(() => {
    if (state === 'editing' && !chooser) {
      field.current?.focus();
      field.current?.select();
    }
  }, [state, chooser]);
  // A floating chooser closes on a press outside it.
  useEffect(() => {
    if (state !== 'editing' || !chooser) return;
    const outside = (event: PointerEvent) => {
      if (!box.current?.contains(event.target as Node)) setState('idle');
    };
    document.addEventListener('pointerdown', outside, true);
    return () => document.removeEventListener('pointerdown', outside, true);
  }, [state, chooser]);

  const open = () => {
    if (disabled || state === 'saving' || state === 'editing') return;
    setDraft(value);
    setRefusal('');
    setState('editing');
  };
  const close = (next: string | null) => {
    if (state !== 'editing') return;
    trigger.current?.focus();
    const text = next?.trim() ?? '';
    if (next === null || text === value.trim() || (!text && !multiline)) {
      setState(refusal ? 'refused' : 'idle');
      return;
    }
    setPending(text);
    setState('saving');
    onSave(text).then(
      () => {
        if (!live.current) return;
        setPending(null);
        setRefusal('');
        setState('saved');
      },
      (error: unknown) => {
        if (!live.current) return;
        setPending(null);
        setRefusal(error instanceof Error ? error.message : String(error));
        setState('refused');
      },
    );
  };

  const Field = multiline ? 'textarea' : 'input';
  return (
    <div ref={box} className={['ie', chooser ? 'ie-choose' : '', className].filter(Boolean).join(' ')} data-state={state}>
      <button
        ref={trigger}
        type="button"
        className="ie-v"
        aria-label={chooser || format ? label : `${label} ${pending ?? value}`}
        aria-disabled={disabled ? true : undefined}
        aria-busy={state === 'saving' || undefined}
        title={disabled || undefined}
        onClick={open}
      >
        <span className={numeric ? 'ie-t num-t' : 'ie-t'}>{pending !== null ? (format ? format(pending) : pending) : (children ?? value)}</span>
        <svg className="ie-pen" viewBox="0 0 16 16" aria-hidden="true">
          <path d={pen} />
        </svg>
      </button>
      {state === 'editing' && !chooser && (
        <Field
          ref={field}
          className={numeric ? 'input ie-in num-t' : 'input ie-in'}
          aria-label={label}
          value={draft}
          onChange={(event) => setDraft(event.target.value)}
          onBlur={() => close(draft)}
          onKeyDown={(event) => {
            if (event.key === 'Escape') {
              event.preventDefault();
              event.stopPropagation();
              close(null);
            } else if (event.key === 'Enter' && !(multiline && event.shiftKey) && !event.nativeEvent.isComposing) {
              event.preventDefault();
              close(draft);
            }
          }}
        />
      )}
      {state === 'editing' && chooser && (
        <div
          className="ie-pop"
          role="dialog"
          aria-label={label}
          onKeyDown={(event) => {
            if (event.key === 'Escape') {
              event.preventDefault();
              event.stopPropagation();
              close(null);
            }
          }}
        >
          {chooser({value, commit: (next) => close(next), cancel: () => close(null)})}
        </div>
      )}
      <span className="ie-msg" role="status" hidden={state !== 'refused' || !refusal}>
        {state === 'refused' ? refusal : ''}
      </span>
    </div>
  );
}
