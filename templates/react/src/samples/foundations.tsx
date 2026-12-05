import {useRef, useState, type CSSProperties, type FormEvent} from 'react';
import {FieldError, Form, Input, Label, Text, TextField} from 'react-aria-components';
import c from '@core/content/foundations.json';
import {useLanguage, useIndicators, Segmented, StatusPill, InspectorRow, UnitNumber, ProseEdit, GuardFold, useAiValue, commitStatus} from '../ui';

/*
 * 00 / FOUNDATIONS (decision 0026): the four axioms, the L0–L4 attention ladder, the five-layer app frame and an interactive
 * side-by-side of the F4 three editing tiers, then the derivation steps and the veto gate. Copy and specimen data live in
 * core/content/foundations.json; every visual value lives in core/styles (advanced.css and forms.css).
 */

const media = (n: number): CSSProperties => ({backgroundImage: `var(--w${n})`});

function Axioms() {
  const {t} = useLanguage();
  return <div className="bento" data-scope="fnd-axioms">
    {c.axioms.map(axiom => <article key={axiom.id} className="card s3 fnd-axiom" data-cmp="" data-nofocus="" data-axiom={axiom.id}>
      <span className="fnd-id">{axiom.id}</span><b>{t(axiom.name)}</b><p>{t(axiom.law)}</p>
    </article>)}
  </div>;
}

function Ladder() {
  const {t} = useLanguage(), s = c.specimen;
  const specimen: Record<string, JSX.Element> = {
    L0: <><div className="fnd-media" style={media(s.media)} role="img" aria-label={t(s.role)} /></>,
    L1: <><span className="fnd-value">{t(s.role)}</span><button type="button" className="btn sm">{t(s.primary)}</button></>,
    L2: <><span className="fnd-meta">{t(s.label)}</span><b className="sm num-t">{s.value}</b><button type="button" className="btn sec2 sm">{t(s.secondary)}</button><span className="tag">{t(s.tag)}</span></>,
    L3: <><i className="fnd-grip" aria-hidden="true" /><span className="fnd-ph">{t(s.placeholder)}</span><button type="button" className="btn ghost ico sm" aria-label={t(s.close)}>✕</button></>,
    L4: <span className="fnd-prov tip" data-tip={t(s.provenanceTip)} tabIndex={0}><i aria-hidden="true">▸</i>{t(s.provenance)}</span>,
  };
  return <div className="card s7">
    <div className="lab">{t(c.text.ladder)}</div>
    <div className="fnd-ladder" data-scope="fnd-ladder">{c.levels.map(level => <div key={level.id} className="fnd-lv" data-cmp="" data-live="" data-nofocus="" data-level={level.id}>
      <span className="fnd-id">{level.id}</span>
      <div className="fnd-lv-t"><b>{t(level.name)}</b><span>{t(level.role)}</span></div>
      <div className="fnd-spec">{specimen[level.id]}</div>
    </div>)}</div>
    <p className="note">{t(c.text.ladderNote)}</p>
  </div>;
}

function Frame() {
  const {t} = useLanguage(), l = c.frameLabels;
  return <div className="card s5" data-cmp="" data-nofocus="">
    <div className="lab">{t(c.text.frame)}</div>
    <div className="fnd-frame" role="img" aria-label={t(c.text.frame)}>
      <div className="fnd-f fnd-f-rail">2</div>
      <div className="fnd-f fnd-f-stage" style={media(c.specimen.media)}><span>1 · {t(l.stage)}</span></div>
      <div className="fnd-f fnd-f-insp">3<i /><i /><i /></div>
      <div className="fnd-f fnd-f-foot">2 · {t(l.status)}</div>
      <div className="fnd-f-float">4 · {t(l.float)}</div>
      <div className="fnd-f-copilot">5 · {t(l.copilot)}</div>
    </div>
    <ol className="fnd-legend">{c.frameLayers.map(layer => <li key={layer.n}><b>{layer.n}</b><span>{t(layer.name)}</span></li>)}</ol>
    <p className="note">{t(c.text.frameNote)}</p>
  </div>;
}

function TierOne() {
  const {t} = useLanguage(), x = c.tier1, ref = useRef<HTMLElement>(null);
  const shot = useAiValue(x.shot.options[x.shot.ai]);
  const warmth = useAiValue(x.warmth.ai);
  const height = useAiValue(x.height.ai);
  const length = useAiValue(x.length.ai);
  const subs = useAiValue(x.subs.ai);
  useIndicators(ref, [shot.value]);
  const status = commitStatus(shot.status, warmth.status, height.status, length.status, subs.status);
  const row = {restoreLabel: t(x.restore), overrideLabel: t(x.override)};
  return <article className="card s4 fnd-tier" data-cmp="" id="fnd-tier1" ref={ref}>
    <TierHead tier={x} />
    <div className="insp-card">
      <div className="insp-head"><b>{t(x.head)}</b><StatusPill state={status === 'saved' ? 'on' : 'wait'} value={t(status === 'saving' ? x.saving : status === 'saved' ? x.saved : x.ready)} width={c.layout.pillWidth} /></div>
      <InspectorRow id="shot" label={t(x.shot.k)} override={shot.override} onRestore={shot.restore} {...row}>
        <Segmented options={x.shot.options.map(option => ({value: option, label: t(option)}))} value={shot.value} onChange={shot.change} role="group" aria-label={t(x.shot.k)} />
      </InspectorRow>
      <InspectorRow id="warmth" label={t(x.warmth.k)} override={warmth.override} onRestore={warmth.restore} {...row}>
        <span className="fnd-meta">{t(x.warmth.ends[0])}</span>
        <input className="slider" type="range" min={x.warmth.min} max={x.warmth.max} step={1} value={warmth.value} aria-label={t(x.warmth.k)} onChange={event => warmth.change(Number(event.target.value))} />
        <span className="fnd-meta">{t(x.warmth.ends[1])}</span>
        <output className="insp-val">{warmth.value > 0 ? '+' + warmth.value : warmth.value}</output>
      </InspectorRow>
      <InspectorRow id="height" label={t(x.height.k)} override={height.override} onRestore={height.restore} {...row}>
        <UnitNumber label={t(x.height.k)} value={height.value} onChange={height.change} min={x.height.min} max={x.height.max} unit={x.height.unit} decrementLabel={t(c.words.decrement)} incrementLabel={t(c.words.increment)} />
      </InspectorRow>
      <InspectorRow id="length" label={t(x.length.k)} override={length.override} onRestore={length.restore} {...row}>
        <UnitNumber label={t(x.length.k)} value={length.value} onChange={length.change} min={x.length.min} max={x.length.max} unit={x.length.unit} decrementLabel={t(c.words.decrement)} incrementLabel={t(c.words.increment)} />
      </InspectorRow>
      <InspectorRow id="subs" label={t(x.subs.k)} override={subs.override} onRestore={subs.restore} {...row}>
        <button type="button" className="switch" role="switch" aria-checked={subs.value} aria-label={t(x.subs.k)} onClick={() => subs.change(!subs.value)} />
      </InspectorRow>
    </div>
  </article>;
}

function TierTwo() {
  const {lang, t} = useLanguage(), x = c.tier2;
  const [prose, setProse] = useState<string | null>(null);
  const [guard, setGuard] = useState<{must: string[]; avoid: string[]} | null>(null);
  // Sample values stay in their Chinese source form until edited, so a language switch re-translates them.
  const shownGuard = guard ?? {must: x.must.map(t), avoid: x.avoid.map(t)};
  return <article className="card s4 fnd-tier" data-cmp="" id="fnd-tier2">
    <TierHead tier={x} />
    <div>
      <div className="lab">{t(x.proseLabel)}</div>
      <ProseEdit value={prose ?? t(x.prose)} onSave={setProse} label={t(x.proseLabel)} hint={t(x.hint)} />
    </div>
    <div>
      <div className="lab">{t(x.guardLabel)}</div>
      <GuardFold must={shownGuard.must} avoid={shownGuard.avoid} onChange={setGuard} offset={c.layout.popoverOffset}
        words={{label: t(x.guardLabel), must: t(x.mustK), avoid: t(x.avoidK), none: t(x.none), edit: t(x.edit), add: t(x.add), remove: t(x.remove), close: t(x.close), sep: c.words.sep[lang], colon: c.words.colon[lang]}} />
    </div>
  </article>;
}

function TierThree() {
  const {t} = useLanguage(), x = c.tier3;
  const [name, setName] = useState(''), [brief, setBrief] = useState('');
  const [invalid, setInvalid] = useState(false), [created, setCreated] = useState<string | null>(null);
  const nameInput = useRef<HTMLInputElement>(null);
  const submit = (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    if (!name.trim()) {setInvalid(true); setCreated(null); nameInput.current?.focus(); return;}
    setCreated(name.trim()); setName(''); setBrief(''); setInvalid(false);
  };
  const cancel = () => {setName(''); setBrief(''); setInvalid(false); setCreated(null);};
  return <article className="card s4 fnd-tier" data-cmp="" id="fnd-tier3">
    <TierHead tier={x} />
    <Form className="frm" onSubmit={submit} validationBehavior="aria" aria-label={t(x.head)}>
      <b className="sm">{t(x.head)}</b>
      <TextField className="fld" name="name" value={name} onChange={value => {setName(value); if (value.trim()) setInvalid(false);}} isInvalid={invalid}>
        <Label className="fld-lbl">{t(x.name)}</Label>
        <Input ref={nameInput} className="input" placeholder={t(x.namePh)} aria-required="true" />
        <Text slot="description" className="fld-desc">{t(x.nameDesc)}</Text>
        <div className="fld-msg"><FieldError className="fld-err">{t(x.required)}</FieldError></div>
      </TextField>
      <TextField className="fld" name="brief" value={brief} onChange={setBrief}>
        <Label className="fld-lbl">{t(x.brief)}</Label>
        <Input className="input" placeholder={t(x.briefPh)} />
      </TextField>
      <div className="frm-foot"><span className="fld-desc frm-status" role="status">{created ? t(x.created) + created : ''}</span><button type="button" className="btn ghost sm" onClick={cancel}>{t(x.cancel)}</button><button type="submit" className="btn sm">{t(x.submit)}</button></div>
    </Form>
  </article>;
}

function TierHead({tier}: {tier: {n: string; title: string; when: string}}) {
  const {t} = useLanguage();
  return <div className="fnd-tier-h"><div><span className="tag">{t(tier.n)}</span><b>{t(tier.title)}</b></div><p>{t(tier.when)}</p></div>;
}

export function Foundations() {
  const {t} = useLanguage();
  return <section className="wrap sec" id="foundations">
    <div className="sec-h"><div><div className="k">{c.text.k}</div><h2>{t(c.text.title)}</h2></div><p>{t(c.text.lead)}</p></div>
    <div className="sub">{t(c.text.axioms)}</div>
    <Axioms />
    <div className="sub">{t(c.text.ladder)} · {t(c.text.frame)}</div>
    <div className="bento" data-scope="fnd-structure"><Ladder /><Frame /></div>
    <div className="sub">{t(c.text.editing)}<small>{t(c.text.editingNote)}</small></div>
    <div className="bento" data-scope="fnd-editing" id="fnd-editing"><TierOne /><TierTwo /><TierThree /></div>
    <div className="sub">{t(c.text.gate)}</div>
    <div className="bento" data-scope="fnd-gate">
      <article className="card s4" data-cmp="" data-nofocus=""><div className="lab">{t(c.text.derive)}</div>
        <ol className="fnd-steps">{c.steps.map(step => <li key={step.id}><span className="fnd-id">{step.id}</span><div><b>{t(step.name)}</b><span>{t(step.say)}</span></div></li>)}</ol>
      </article>
      <article className="card s8" data-cmp="" data-nofocus=""><div className="lab">{t(c.text.veto)}</div>
        <ol className="fnd-gate">{c.gateItems.map(item => <li key={item}>{t(item)}</li>)}</ol>
      </article>
    </div>
  </section>;
}
