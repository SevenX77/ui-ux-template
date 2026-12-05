import {useEffect, useRef, useState, type ReactNode} from 'react';

/**
 * @deprecated Since Core 2.0.0. Decision 0026 replaces the one edit form for every group with the F4 three-tier editing
 * architecture: Tier I direct inspector controls (`InspectorRow`, `useAiValue`, `UnitNumber`), Tier II progressive prose and
 * popover guardrails (`ProseEdit`, `GuardFold`) and Tier III transactional commit forms. `EditForm` stays exported only until
 * downstream consumers finish their Wave 3 migration; do not use it in new work.
 *
 * Edit form (decision 0025, rule 38). A group of values reads as rows of label and value under a head with the group's title and a
 * small Edit icon; pressing it turns the group's editable values into form fields (label over its control) and shows Save and Cancel
 * at the foot; Esc cancels the form only. With `fold` the group is a card of its own (`.cfg`) whose head folds it away; an open form
 * never folds. The five states are core's: idle, editing, saving (Save busy, fields locked), refused (the form stays open, the reason
 * under the field concerned) and offline (Edit disabled, the reason as its tip). What a value is, its draft and how it is stored stay
 * with the application, which renders each row's field while `editing` holds.
 */
export type EditFormState = 'idle' | 'editing' | 'saving' | 'refused' | 'offline';

export interface EditFormProps {
  /** The group's title in the head. */
  title: ReactNode;
  state: EditFormState;
  /** The words of the three buttons; `edit` is the Edit icon's name and tip. */
  words: {edit: string; save: string; cancel: string};
  /** Where set, editing is not possible now and this says why (the offline state). */
  offline?: string;
  /** The pencil's path, in a 16 × 16 box. */
  pen?: string;
  /** The group is a card whose head folds it; `true` starts open, `'closed'` starts folded. */
  fold?: boolean | 'closed';
  /** Opens the form; without it the group has nothing to edit and shows no Edit icon. */
  onEdit?: () => void;
  onSave: () => void;
  onCancel: () => void;
  /** The rows, `EditRow`s. */
  children: ReactNode;
  className?: string;
}

const PEN = 'M10.5 3.5l2 2M3 13l.6-2.6L10.5 3.5l2 2-6.9 6.9z';

/** @deprecated Since Core 2.0.0: use the F4 three-tier editing bindings of decision 0026 (see the note at the top of this file). */
export function EditForm({title, state, words, offline, pen = PEN, fold, onEdit, onSave, onCancel, children, className = ''}: EditFormProps) {
  const box = useRef<HTMLDivElement>(null);
  const shown = offline ? 'offline' : state;
  const open = shown === 'editing' || shown === 'saving' || shown === 'refused';
  const [unfolded, setUnfolded] = useState(fold !== 'closed');
  const expanded = !fold || unfolded || open;
  useEffect(() => {
    if (shown === 'editing') box.current?.querySelector<HTMLElement>('.fe-rows .input')?.focus();
  }, [shown]);
  useEffect(() => {
    const node = box.current;
    if (!node || !open || shown === 'saving') return;
    // The form's Esc cancels the form only, not the drawer or dialog it stands in.
    const onKey = (event: KeyboardEvent) => {
      if (event.key !== 'Escape') return;
      event.stopPropagation();
      onCancel();
    };
    node.addEventListener('keydown', onKey);
    return () => node.removeEventListener('keydown', onKey);
  }, [open, shown, onCancel]);
  const edit = onEdit && (
    <button
      type="button"
      className="fe-edit"
      aria-label={words.edit}
      title={offline ?? words.edit}
      aria-disabled={offline ? true : undefined}
      onClick={() => {
        if (offline || shown !== 'idle') return;
        setUnfolded(true);
        onEdit();
      }}
    >
      <svg viewBox="0 0 16 16" aria-hidden="true">
        <path d={pen} />
      </svg>
    </button>
  );
  const body = (
    <>
      <div className="fe-rows">{children}</div>
      <div className="fe-foot" hidden={!open}>
        <button type="button" className="btn ghost sm fe-cancel" disabled={shown === 'saving'} onClick={onCancel}>
          {words.cancel}
        </button>
        <button type="button" className="btn sm fe-save" aria-busy={shown === 'saving' || undefined} onClick={() => shown !== 'saving' && onSave()}>
          {words.save}
        </button>
      </div>
    </>
  );
  return (
    <div
      ref={box}
      className={['fe', fold ? 'cfg' : '', fold && expanded ? 'open' : '', className].filter(Boolean).join(' ')}
      data-state={shown}
    >
      {fold ? (
        <>
          <div className="fe-h cfg-h">
            <button type="button" className="cfg-toggle" aria-expanded={expanded} onClick={() => !open && setUnfolded(!unfolded)}>
              <span className="fe-t">{title}</span>
              <span className="cfg-chev" aria-hidden="true">
                ⌄
              </span>
            </button>
            {edit}
          </div>
          <div className="cfg-b">
            <div>
              <div className="in">{body}</div>
            </div>
          </div>
        </>
      ) : (
        <>
          <div className="fe-h">
            <span className="fe-t">{title}</span>
            {edit}
          </div>
          {body}
        </>
      )}
    </div>
  );
}

export interface EditRowProps {
  label: ReactNode;
  /** What stands after the label: a mark, a restore action. */
  extra?: ReactNode;
  /** The label's tip: where the value comes from. */
  tip?: string;
  /** The value at rest, or its field while the form edits. */
  children: ReactNode;
  /** Notes under the value (`.fe-note`), folded at rest behind `notesLabel` when that is given. */
  notes?: ReactNode;
  notesLabel?: string;
  /** Shows the notes unfolded (while the form edits). */
  notesShown?: boolean;
  /** A refusal of this field, under it. */
  message?: string;
  className?: string;
}

/** @deprecated Since Core 2.0.0: use the F4 three-tier editing bindings of decision 0026 (see the note at the top of this file). */
export function EditRow({label, extra, tip, children, notes, notesLabel, notesShown, message, className = ''}: EditRowProps) {
  const [notesOpen, setNotesOpen] = useState(false);
  const hasNotes = Array.isArray(notes) ? notes.some(Boolean) : Boolean(notes);
  const unfolded = notesOpen || Boolean(notesShown);
  return (
    <div className={['fe-row', className].filter(Boolean).join(' ')}>
      <span className="fe-l" title={tip}>
        {label}
        {extra}
      </span>
      <div className="fe-v">
        {children}
        {hasNotes && notesLabel ? (
          <div className={unfolded ? 'fe-notes open' : 'fe-notes'}>
            {!notesShown && (
              <button type="button" className="fe-notes-t" aria-expanded={unfolded} onClick={() => setNotesOpen(!notesOpen)}>
                {notesLabel}
                <span className="fe-notes-chev" aria-hidden="true">
                  ⌄
                </span>
              </button>
            )}
            {unfolded && <div className="fe-notes-b">{notes}</div>}
          </div>
        ) : (
          notes
        )}
        <span className="fe-msg" role="status" hidden={!message}>
          {message}
        </span>
      </div>
    </div>
  );
}
