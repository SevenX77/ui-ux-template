import type {CSSProperties, ReactNode} from 'react';

/** A shimmer placeholder that holds a known layout (rule 33). */
export function Skeleton({style, className = ''}: {style?: CSSProperties; className?: string}) {
  return <div className={('skel ' + className).trim()} style={style} aria-hidden="true" />;
}

/**
 * A media box that holds its aspect ratio before the picture arrives (rule 33): shimmer while waiting, the picture fades in,
 * a named fallback when there is none.
 */
export function MediaBox({src, alt = '', ratio, empty, label, style, onLoad}: {
  src?: string | null;
  alt?: string;
  ratio?: string;
  empty?: ReactNode;
  label?: string;
  style?: CSSProperties;
  onLoad?: () => void;
}) {
  const waiting = src === undefined;
  return <div className="media-box" style={{...(ratio ? {aspectRatio: ratio} : null), ...style}} aria-busy={waiting || undefined} aria-label={label}>
    {waiting ? <div className="media-skel" /> : src ? <img src={src} alt={alt} onLoad={onLoad} /> : <div className="media-empty">{empty}</div>}
  </div>;
}

/** A whole region or page that waits, or failed with a retry (rules 33 and 37). */
export function StageWait({children, title, action}: {children?: ReactNode; title?: ReactNode; action?: ReactNode}) {
  return <div className="stage-wait" aria-busy={!action || undefined}><div className="stage-wait-card">{children}{title && <b>{title}</b>}{action}</div></div>;
}

/** A status pill whose geometry never moves as its value changes (rule 34). */
export function StatusPill({state = 'on', name, value, unit, width, tag = true}: {
  state?: 'on' | 'bad' | 'wait' | null;
  name?: ReactNode;
  value: ReactNode;
  unit?: ReactNode;
  width?: string;
  tag?: boolean;
}) {
  return <span className={(tag ? 'tag ' : '') + 'status-pill'} style={width ? {'--pill-w': width} as CSSProperties : undefined}>
    {state && <i className={'dotc ' + state} />}{name !== undefined && <span>{name}</span>}<b>{value}</b>{unit !== undefined && <span>{unit}</span>}
  </span>;
}
