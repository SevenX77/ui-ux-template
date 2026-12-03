import {useEffect, useRef, type ReactNode} from 'react';

/**
 * Edit form (decision 0025, rule 38). A group of values reads as rows of label and value under a head with the group's title and an
 * Edit button; pressing it turns the group's editable values into their fields and shows Save and Cancel at the foot; Esc cancels.
 * The five states are core's: idle, editing, saving (Save busy, fields locked), refused (the form stays open, the reason under the field
 * concerned) and offline (Edit disabled, the reason as its tip). What a value is, its draft and how it is stored stay with the
 * application, which renders each row's field while `editing` holds.
 */
export type EditFormState = 'idle' | 'editing' | 'saving' | 'refused' | 'offline';

export interface EditFormProps {
  /** The group's title in the head. */
  title: ReactNode;
  state: EditFormState;
  /** The words of the three buttons. */
  words: {edit: string; save: string; cancel: string};
  /** Where set, editing is not possible now and this says why (the offline state). */
  offline?: string;
  /** The pencil's path, in a 16 × 16 box. */
  pen?: string;
  /** Opens the form; without it the group has nothing to edit and shows no Edit button. */
  onEdit?: () => void;
  onSave: () => void;
  onCancel: () => void;
  /** The rows, `EditRow`s. */
  children: ReactNode;
  className?: string;
}

const PEN = 'M10.5 3.5l2 2M3 13l.6-2.6L10.5 3.5l2 2-6.9 6.9z';

export function EditForm({title, state, words, offline, pen = PEN, onEdit, onSave, onCancel, children, className = ''}: EditFormProps) {
  const box = useRef<HTMLDivElement>(null);
  const shown = offline ? 'offline' : state;
  const open = shown === 'editing' || shown === 'saving' || shown === 'refused';
  useEffect(() => {
    if (shown === 'editing') box.current?.querySelector<HTMLElement>('.fe-rows .input')?.focus();
  }, [shown]);
  return (
    <div
      ref={box}
      className={['fe', className].filter(Boolean).join(' ')}
      data-state={shown}
      onKeyDown={(event) => {
        if (event.key !== 'Escape' || !open || shown === 'saving') return;
        // The form's Esc cancels the form only, not the drawer or dialog it stands in.
        event.stopPropagation();
        onCancel();
      }}
    >
      <div className="fe-h">
        <span className="fe-t">{title}</span>
        {onEdit && (
        <button
          type="button"
          className="btn ghost sm fe-edit"
          aria-disabled={offline ? true : undefined}
          title={offline}
          onClick={() => !offline && shown === 'idle' && onEdit()}
        >
          <svg viewBox="0 0 16 16" aria-hidden="true">
            <path d={pen} />
          </svg>
          {words.edit}
        </button>
        )}
      </div>
      <div className="fe-rows">{children}</div>
      <div className="fe-foot" hidden={!open}>
        <button type="button" className="btn ghost sm fe-cancel" disabled={shown === 'saving'} onClick={onCancel}>
          {words.cancel}
        </button>
        <button type="button" className="btn sm fe-save" aria-busy={shown === 'saving' || undefined} onClick={() => shown !== 'saving' && onSave()}>
          {words.save}
        </button>
      </div>
    </div>
  );
}

export interface EditRowProps {
  label: ReactNode;
  /** What stands after the label: a source tag, a mark. */
  extra?: ReactNode;
  /** The value at rest, or its field while the form edits. */
  children: ReactNode;
  /** Notes under the value (`.fe-note`). */
  notes?: ReactNode;
  /** A refusal of this field, under it. */
  message?: string;
  className?: string;
}

export function EditRow({label, extra, children, notes, message, className = ''}: EditRowProps) {
  return (
    <div className={['fe-row', className].filter(Boolean).join(' ')}>
      <span className="fe-l">
        {label}
        {extra}
      </span>
      <div className="fe-v">
        {children}
        {notes}
        <span className="fe-msg" role="status" hidden={!message}>
          {message}
        </span>
      </div>
    </div>
  );
}
