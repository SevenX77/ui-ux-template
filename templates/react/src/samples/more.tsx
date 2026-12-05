import {useEffect, useLayoutEffect, useRef, useState, type CSSProperties, type RefObject, type PointerEvent as ReactPointerEvent} from 'react';
import c from '@core/content/more.json';
import {streamFrame, clampEffort, effortAt, effortTransform, filterCommands, commandIndex, clampCommandIndex, formatClock, scrubIndex, scrubState, odometerParts, randomOdometer, heatCells, sliceCells, sliceState, blurParts, silverPosition, nextMode, waveIconIndex, createMorphState, morphFrame, createRingsState, ringsFrame, ringsHover, dotsFrame} from '@core/behavior/more.js';
import {Component, Tool, Segmented, UX, useLanguage, useThemeActions, toast, AssistantAvatar, AssistantStill, type AssistantMode} from '../ui';

type Colors = Record<string, string>;
type CanvasDraw = (context: CanvasRenderingContext2D, width: number, height: number, time: number, colors: Colors) => void;
// This adapter owns only browser measurement, visibility and drawing commands.
// All shape, colour selection and animation equations are supplied by core.
function useCanvasFrame(ref: RefObject<HTMLCanvasElement>, draw: CanvasDraw) {
 const latest = useRef(draw); latest.current = draw;
 useEffect(() => {
  const canvas = ref.current!, context = canvas.getContext('2d')!; let visible = false, frame = 0;
  const paint = (time: number) => {
   if (!visible) return;
   const bounds = canvas.getBoundingClientRect(), density = devicePixelRatio || 1;
   // The original checks width only, including when height alone changes.
   if (canvas.width !== Math.round(bounds.width * density)) {canvas.width = bounds.width * density; canvas.height = bounds.height * density;}
   context.setTransform(density, 0, 0, density, 0, 0); context.clearRect(0, 0, bounds.width, bounds.height);
   const style = getComputedStyle(document.documentElement), colors = Object.fromEntries(c.drawing.colorNames.map(name => [name, style.getPropertyValue('--' + name).trim()]));
   latest.current(context, bounds.width, bounds.height, time, colors); frame = requestAnimationFrame(paint);
  };
  const observer = new IntersectionObserver(entries => {visible = entries[0].isIntersecting; cancelAnimationFrame(frame); if (visible) frame = requestAnimationFrame(paint);});
  observer.observe(canvas); return () => {observer.disconnect(); visible = false; cancelAnimationFrame(frame);};
 }, []);
}
type Reply = [string, string, string, string[]];
type Command = typeof c.commands[number];
function AssistantSample() {
 const {t} = useLanguage(), a = c.assistant, [at, setAt] = useState(0), mode = a.modes[at];
 return <><div className="sub">{t(a.sub)}<small>{t(a.hint)}</small></div>
  <div className="bento" data-scope="assistant">
   <Component className="card s7 av-card"><div className="between"><b>{t(a.title)}</b><span className="tag on" id="avT">{t(mode.label)}</span></div><AssistantAvatar id="asst" mode={mode.mode as AssistantMode} label={t(mode.aria)} /><Segmented id="avSeg">{a.modes.map((m, i) => <button key={m.mode} className={i === at ? 'on' : ''} data-av={i} onClick={() => setAt(i)}>{t(m.label)}</button>)}</Segmented><p className="xs mute" id="avN">{t(mode.note)}</p></Component>
   <Component className="card s5"><span className="lab">{t(a.stillTitle)}</span><div id="avStills">{a.modes.map(m => <div className="av-row" key={m.mode}><AssistantStill mode={m.mode as AssistantMode} /><div><b className="sm">{t(m.label)}</b><p className="xs mute">{t(m.note)}</p></div></div>)}</div><p className="note">{t(a.stillNote)}</p></Component>
  </div></>;
}
export function More() {
 const {lang, t} = useLanguage(), {setScheme} = useThemeActions(), translate = useRef(t); translate.current = t;
 const replies = c.replies as unknown as Reply[];
 const [replyIndex, setReplyIndex] = useState(0), [streamText, setStreamText] = useState(''), [streamDone, setStreamDone] = useState(false);
 const streamRef = useRef<HTMLParagraphElement>(null), replyCursor = useRef(0), activeReply = useRef(0), streamTimer = useRef<ReturnType<typeof setInterval> | null>(null), streamFinished = useRef(false);
 const [effort, setEffort] = useState(c.defaults.effort), [effortTouched, setEffortTouched] = useState(false), [voiceOn, setVoiceOn] = useState(false), [voiceLabel, setVoiceLabel] = useState(c.labels.voiceInitial), [voiceSeconds, setVoiceSeconds] = useState(0);
 const voiceTimer = useRef<ReturnType<typeof setInterval> | null>(null), elapsed = useRef(0);
 const [query, setQuery] = useState(''), [commands, setCommands] = useState<Command[]>(() => filterCommands(c.commands, '', t)), [selectedCommand, setCommandIndex] = useState(0), [commandExpanded, setCommandExpanded] = useState(false);
 const commandRef = useRef<HTMLInputElement>(null), commandComponent = useRef<HTMLElement>(null);
 const [holding, setHolding] = useState(false), [packOpen, setPackOpen] = useState(false), holdTimer = useRef<ReturnType<typeof setTimeout> | null>(null);
 const [scrubAt, setScrubIndex] = useState(c.defaults.scrub), scrubRef = useRef<HTMLDivElement>(null), scrub = scrubState(scrubAt, c);
 const [parameters, setParameters] = useState(c.params.map(param => param.value)), [pillOpen, setPillOpen] = useState(false), [pillTouched, setPillTouched] = useState(false), pillButton = useRef<HTMLButtonElement>(null), pillCopy = useRef<HTMLButtonElement>(null);
 const [cardShown, setCardShown] = useState(false), [linkCopied, setLinkCopied] = useState(false), [odometer, setOdometer] = useState(c.odometer.initial), [heatLabel, setHeatLabel] = useState(c.labels.heat), [ticket, setTicket] = useState('1'), [silver, setSilver] = useState<string | undefined>();
 const [sliceMode, setSliceMode] = useState(0), [sliceTouched, setSliceTouched] = useState(false), [blurVersion, setBlurVersion] = useState(0), blurRef = useRef<HTMLParagraphElement>(null);
 const dotsRef = useRef<HTMLCanvasElement>(null), morphRef = useRef<HTMLCanvasElement>(null), ringsRef = useRef<HTMLCanvasElement>(null), pointer = useRef({x: c.defaults.pointer, y: c.defaults.pointer}), morphState = useRef(createMorphState()), ringState = useRef(createRingsState());
 const timeouts = useRef<ReturnType<typeof setTimeout>[]>([]), reply = replies[replyIndex];
 const later = (callback: () => void, delay: number) => {const timer = setTimeout(callback, delay); timeouts.current.push(timer); return timer;};
 const playStream = () => {
  if (streamTimer.current !== null) clearInterval(streamTimer.current);
  const selected = replyCursor.current; activeReply.current = selected; replyCursor.current = nextMode(selected, replies.length);
  setReplyIndex(selected); setStreamText(''); setStreamDone(false); streamFinished.current = false;
  let position = 0;
  streamTimer.current = setInterval(() => {
   const frame = streamFrame(translate.current(replies[selected][0]), ++position); setStreamText(frame.text);
   if (frame.done) {if (streamTimer.current !== null) clearInterval(streamTimer.current); streamTimer.current = null; streamFinished.current = true; setStreamDone(true);}
  }, c.timing.stream);
 };
 const effortFromPointer = (event: ReactPointerEvent<HTMLDivElement>) => {const bounds = event.currentTarget.getBoundingClientRect(); setEffortTouched(true); setEffort(effortAt((event.clientX - bounds.left) / bounds.width, c));};
 const toggleVoice = () => {
  if (voiceTimer.current !== null) {clearInterval(voiceTimer.current); voiceTimer.current = null; setVoiceOn(false); setVoiceLabel(c.labels.voiceEnd); return;}
  setVoiceOn(true); setVoiceLabel(c.labels.voiceStart); elapsed.current = 0;
  voiceTimer.current = setInterval(() => {elapsed.current++; setVoiceSeconds(elapsed.current);}, c.timing.voice);
 };
 const updateCommands = (value: string) => {setQuery(value); setCommandIndex(0); setCommands(filterCommands(c.commands, value, translate.current));};
 const runCommand = (command: Command | undefined) => {
  if (!command) return; UX.blur(commandComponent.current!.closest('[data-scope]')); commandRef.current?.blur();
  if (command.action === 'scheme') setScheme(command.value);
  else {document.getElementById(command.value)?.scrollIntoView({behavior: matchMedia('(prefers-reduced-motion:reduce)').matches ? 'auto' : 'smooth'}); document.getElementById('fileQ')?.focus();}
  toast(translate.current(command.label));
 };
 const endHold = () => {if (holdTimer.current !== null) clearTimeout(holdTimer.current); holdTimer.current = null; setHolding(false);};
 const beginHold = (event?: ReactPointerEvent<HTMLButtonElement>) => {
  if (holdTimer.current !== null || event && event.button > 0) return;
  if (event && event.pointerId != null) event.currentTarget.setPointerCapture(event.pointerId);
  setHolding(true); holdTimer.current = later(() => {holdTimer.current = null; setPackOpen(value => !value); setHolding(false);}, c.timing.hold);
 };
 const copyText = async (value: string) => {try {await navigator.clipboard.writeText(value); return true;} catch {toast(translate.current(c.labels.copyFailed)); return false;}};
 const copyInvitation = async () => {if (!await copyText(c.labels.invitation)) return; toast(translate.current(c.labels.copied)); later(() => setPillOpen(false), c.timing.pill);};
 const copyLink = async () => {if (!await copyText(location.origin + location.pathname + '#more')) return; setLinkCopied(true); later(() => setLinkCopied(false), c.timing.copy);};
 const moveDots = (event: ReactPointerEvent<HTMLElement>) => {const bounds = dotsRef.current!.getBoundingClientRect(); pointer.current = {x: event.clientX - bounds.left, y: event.clientY - bounds.top};};
 const leaveDots = () => {pointer.current = {x: c.defaults.pointer, y: c.defaults.pointer};};
 useCanvasFrame(dotsRef, (context, width, height, time, colors) => {dotsFrame(width, height, time, colors, pointer.current).forEach((cell: {fill: string; x: number; y: number; width: number; height: number}) => {context.fillStyle = cell.fill; context.fillRect(cell.x, cell.y, cell.width, cell.height);});});
 useCanvasFrame(morphRef, (context, width, height, time, colors) => {morphFrame(width, height, time, colors, morphState.current).forEach((cell: {fill: string; x: number; y: number; width: number; height: number}) => {context.fillStyle = cell.fill; context.fillRect(cell.x, cell.y, cell.width, cell.height);});});
 useCanvasFrame(ringsRef, (context, width, height, time, colors) => {const frame = ringsFrame(width, height, time, colors, ringState.current); context.lineWidth = frame.lineWidth; frame.rings.forEach((ring: {stroke: string; alpha: number; x: number; y: number; rx: number; ry: number; rotation: number; start: number; end: number}) => {context.strokeStyle = ring.stroke; context.globalAlpha = ring.alpha; context.beginPath(); context.ellipse(ring.x, ring.y, ring.rx, ring.ry, ring.rotation, ring.start, ring.end); context.stroke();}); context.globalAlpha = frame.finalAlpha;});
 useEffect(() => {const observer = new IntersectionObserver((entries, current) => {if (entries[0].isIntersecting) {playStream(); current.disconnect();}}); observer.observe(streamRef.current!); return () => observer.disconnect();}, []);
 useEffect(() => {if (streamFinished.current) setStreamText(t(replies[activeReply.current][0]));}, [lang]);
 useLayoutEffect(() => {
  const component = commandComponent.current!, input = commandRef.current!;
  const focused = (event: Event) => {if (event.target === component) setCommandExpanded(true);};
  const blurred = (event: Event) => {if (event.target === component) {setCommandExpanded(false); input.blur();}};
  component.addEventListener('ux:focus', focused); component.addEventListener('ux:blur', blurred);
  return () => {component.removeEventListener('ux:focus', focused); component.removeEventListener('ux:blur', blurred);};
 }, []);
 useEffect(() => {const key = (event: KeyboardEvent) => {if ((event.ctrlKey || event.metaKey) && event.key.toLowerCase() === 'k') {event.preventDefault(); commandRef.current?.focus(); commandRef.current?.scrollIntoView({block: 'center', behavior: 'smooth'});}}; addEventListener('keydown', key); return () => removeEventListener('keydown', key);}, []);
 useLayoutEffect(() => {if (!pillTouched) return; if (pillOpen) pillCopy.current?.focus(); else pillButton.current?.focus();}, [pillOpen, pillTouched]);
 useLayoutEffect(() => {const element = blurRef.current!; element.classList.remove('blur-on'); void element.offsetWidth; element.classList.add('blur-on');}, [blurVersion, lang]);
 useEffect(() => {const observer = new IntersectionObserver((entries, current) => {if (entries[0].isIntersecting) {setBlurVersion(value => value + 1); current.disconnect();}}); observer.observe(blurRef.current!); return () => observer.disconnect();}, []);
 useEffect(() => {later(() => setOdometer(c.odometer.next), c.timing.odometer); return () => {timeouts.current.forEach(clearTimeout); if (streamTimer.current !== null) clearInterval(streamTimer.current); if (voiceTimer.current !== null) clearInterval(voiceTimer.current); if (holdTimer.current !== null) clearTimeout(holdTimer.current);};}, []);
 return (<section className="wrap sec" id="more">
  <div className="sec-h"><div><div className="k">{t(c.text.t0)}</div><h2>{t(c.text.t1)}</h2></div><p>{t(c.text.t2)}</p></div>
  <div className="sub">{t(c.text.t3)}<small>{t(c.text.t4)}</small></div>
  <div className="bento" data-scope="ai">
    <Component className="card m-stream s6"><div className="between"><b>{t(c.text.t5)}</b><div className="row" style={c.styles.s0 as CSSProperties}><span className="tag" id="confTag"><i className="dotc" style={{background: `var(--${reply[2]})`}} />{t(c.labels.confidence + reply[1])}</span><button className="btn sec2 sm" id="regen" data-tool="" onClick={playStream}>{t(c.text.t7)}</button></div></div><p className={"stream-t" + (streamDone ? " done" : "")} id="streamT" ref={streamRef} data-noi18n="">{streamText}</p><div className="row" id="chips" style={c.styles.s2 as CSSProperties}>{streamDone && reply[3].map((label, index) => <button className="chip" key={index} onClick={playStream}>{t(label)}</button>)}</div></Component>
    <Component className="card m-eff s3"><div className="between"><span className="sm"><span className="mute">{t(c.text.t8)}</span> <b id="effV">{c.efforts[effort][0]}</b></span><span className="tip mute xs" data-tip={t(c.attrs.a0)}>{t(c.text.t10)}</span></div><div className="between xs mute" style={c.styles.s3 as CSSProperties}><span>{t(c.text.t11)}</span><span>{t(c.text.t12)}</span></div><div className="eff" id="eff" role="slider" tabIndex={0} aria-label={c.labels.effort} aria-valuemin={c.defaults.effort} aria-valuemax={c.efforts.length - 1} aria-valuenow={effort} onPointerDown={event => {if (event.button !== 0) return; event.currentTarget.setPointerCapture(event.pointerId); effortFromPointer(event);}} onPointerMove={event => {if (event.currentTarget.hasPointerCapture(event.pointerId)) effortFromPointer(event);}} onKeyDown={event => {if (event.key === 'ArrowRight' || event.key === 'ArrowLeft') {event.preventDefault(); setEffortTouched(true); setEffort(value => clampEffort(value + (event.key === 'ArrowRight' ? 1 : -1), c));}}}>{c.efforts.map((_, index) => <b key={index} />)}<i className="eff-thumb" id="effT" style={effortTouched ? {transform: effortTransform(effort)} : undefined} /></div><div className="xs mute" style={c.styles.s4 as CSSProperties} id="effN">{t(c.efforts[effort][1])}</div></Component>
    <Component className={"m-voice voice s3" + (voiceOn ? " on" : "")} id="voice"><div className="voice-glow"></div><div className="voice-in"><span className="sm b" id="vS">{t(voiceLabel)}</span><div className="row" style={c.styles.s5 as CSSProperties}><span className="tag" style={c.styles.s6 as CSSProperties}>{t(c.text.t15)}</span><span style={c.styles.s7 as CSSProperties}></span><span className="mono xs" id="vT">{formatClock(voiceSeconds)}</span><button className="btn ico" id="vB" aria-label={t(c.labels.voiceAria)} onClick={toggleVoice}>{voiceOn ? c.labels.voiceOn : c.labels.voiceOff}</button></div></div></Component>
    <Component className="s5" style={c.styles.s8 as CSSProperties} nofocus hold ref={commandComponent}><span className="lab">{t(c.text.t18)}</span><div className="cmd" id="cmd"><input className="cmd-i" id="cmdI" ref={commandRef} placeholder={t(c.labels.commandPlaceholder)} aria-label={t(c.labels.commandAria)} aria-controls="cmdL" aria-expanded={commandExpanded} value={query} onChange={event => updateCommands(event.target.value)} onFocus={() => commandComponent.current && UX.focus(commandComponent.current)} onKeyDown={event => {if (event.key === 'Escape') {UX.blur(commandComponent.current!.closest('[data-scope]'));} const count = commands.length; if ((event.key === 'ArrowDown' || event.key === 'ArrowUp') && count) {event.preventDefault(); const next = commandIndex(selectedCommand, event.key === 'ArrowDown' ? 1 : -1, count), matches = filterCommands(c.commands, query, translate.current); setCommands(matches); setCommandIndex(clampCommandIndex(next, matches.length));} if (event.key === 'Enter') {event.preventDefault(); runCommand(commands[selectedCommand]);}}} /><div id="cmdL" onMouseDown={event => event.preventDefault()}>{commands.length ? commands.map((command, index) => <button className={'cmd-r ' + (index === selectedCommand ? 'on' : '')} data-i={index} data-c={c.commands.indexOf(command)} key={command.label} onMouseEnter={() => setCommandIndex(index)} onClick={() => runCommand(command)}><span>{t(command.label)}</span><kbd>{command.keys}</kbd></button>) : <div className="cmd-empty sm mute">{t(c.labels.noCommands)}</div>}</div></div><div className="cmd-rc" id="cmdRc"><span className="lab" style={c.styles.s9 as CSSProperties}>{t(c.labels.recent)}</span>{c.recentCommands.map(label => <button key={label} onClick={() => {updateCommands(t(label)); commandRef.current?.focus();}}>{t(label)}</button>)}</div></Component>
    <Component className={"m-radar s3" + (holding ? " holding" : "")} id="radar"><div className="ring"></div><div className="ring r2"></div><div className="ring r3"></div><div className={"pack" + (packOpen ? " open" : "")} id="pack"><span className="xs mono" style={c.styles.s10 as CSSProperties}>{t(c.text.t22)}</span><b>{t(c.text.t23)}</b></div><button className={"btn sec2 sm hold" + (holding ? " down" : "")} id="hold" onPointerDown={beginHold} onPointerUp={endHold} onPointerCancel={endHold} onBlur={endHold} onContextMenu={event => event.preventDefault()} onKeyDown={event => {if ((event.key === " " || event.key === "Enter") && !event.repeat) {event.preventDefault(); beginHold();}}} onKeyUp={endHold}>{t(packOpen ? c.labels.holdingClose : c.labels.holdingOpen)}</button></Component>
    <Component className="card s4" live><div className="between"><b>{t(c.text.t25)}</b><span className="xs mute">{t(c.text.t26)}</span></div><div className="scrub" id="scrub" onPointerMove={event => {const bounds = scrubRef.current!.getBoundingClientRect(); setScrubIndex(scrubIndex((event.clientX - bounds.left) / bounds.width, c));}}><div className="scrub-y"><b className="big" id="sY">{scrub.year}</b><span className="xs mute" id="sT">{t(scrub.label)}</span></div><div className="scrub-b" id="sB" ref={scrubRef}>{scrub.bars.map((bar: {height: string; on: boolean}, index: number) => <i className={bar.on ? "on" : ""} style={{height: bar.height}} key={index} />)}</div></div></Component>
    <Component className="card s4"><span className="lab">{t(c.text.t29)}</span><div id="params">{c.params.map((param, index) => <div className="par" key={param.name}><div className="between"><span className="mute">{param.name}</span><span className="val">{parameters[index] + param.unit}</span></div><input className="slider" type="range" value={parameters[index]} aria-label={param.name} style={c.stylesExtra.paramSlider as CSSProperties} onChange={event => setParameters(values => values.map((value, at) => at === index ? Number(event.target.value) : value))} /></div>)}</div></Component>
    <Component className="card s3" style={c.styles.s11 as CSSProperties}><button className="pill-dl" id="pillDl" ref={pillButton} style={pillTouched ? (pillOpen ? c.stylesExtra.copyHidden : c.stylesExtra.copyShown) as CSSProperties : undefined} onClick={() => {setPillTouched(true); setPillOpen(true);}}><span id="pdT">{t(c.labels.invitationReady)}</span><i>{c.labels.downloadIcon}</i></button><div className="pill-open" id="pillOpen" style={pillTouched ? (pillOpen ? c.stylesExtra.copyShown : c.stylesExtra.copyHidden) as CSSProperties : undefined}><span className="ph">{t(c.labels.invitationCode)}</span><span className="code">{c.labels.invitation}<button className="btn sm" id="pillCopy" ref={pillCopy} onClick={copyInvitation}>{t(c.labels.copy)}</button></span></div><button className="tact">{t(c.text.t35)}</button></Component>
    <Component className="card s3" style={c.styles.s12 as CSSProperties}><div className="xs mute">{t(c.text.t36)}</div><div className="secret"><span className="mono" id="cn">{cardShown ? c.labels.cardShown : c.labels.cardHidden}</span><button className="btn ghost ico sm" id="cnB" aria-label={t(cardShown ? c.labels.cardHide : c.labels.cardShow)} onClick={() => setCardShown(value => !value)}>{c.labels.revealIcon}</button></div><div className="secret"><span className="sm" id="cp">{t(linkCopied ? c.labels.copied : c.labels.copyLink)}</span><Tool className="btn ghost ico sm" id="cpB" aria-label={t(c.labels.copy)} onClick={copyLink}>{linkCopied ? c.labels.copySuccess : c.labels.copyIcon}</Tool></div></Component>
    <Component className="card s2" style={c.styles.s13 as CSSProperties} live onPointerMove={moveDots} onPointerLeave={leaveDots}><canvas id="dots" style={c.styles.s14 as CSSProperties} ref={dotsRef} /><span className="tag on" style={c.styles.s15 as CSSProperties}>{t(c.text.t41)}</span></Component>
  </div>
  <AssistantSample />
  <div className="sub">{t(c.text.t42)}<small>{t(c.text.t43)}</small></div>
  <div className="bento" id="ideas" data-scope="ideas">
    <Component className="vol blinds s4" style={c.styles.s16 as CSSProperties} id="odoCard" onClick={() => setOdometer(randomOdometer(Math.random(), c))} live nofocus><i className="tick a"></i><i className="tick b"></i><i className="tick c"></i><i className="tick d"></i><div className="between" style={c.styles.s17 as CSSProperties}><span className="mono xs" style={c.styles.s18 as CSSProperties}>{t(c.text.t44)}</span><span className="xs" style={c.styles.s10 as CSSProperties} data-tool="">{t(c.text.t45)}</span></div><div className="huge" style={c.styles.s19 as CSSProperties}>{t(c.text.t46)}<span id="odo">{odometerParts(odometer).map((part: {char: string; digit: boolean; transform: string}, index: number) => part.digit ? <span className="odo" key={index}><i style={{transform: part.transform}}>{[...c.odometer.digits].map(digit => <span key={digit}>{digit}</span>)}</i></span> : <span key={index}>{part.char}</span>)}</span></div></Component>
    <Component className="card s4" live nofocus><div className="between"><b>{t(c.text.t47)}</b><span className="xs mute" id="heatT">{t(heatLabel)}</span></div><div className="heat" id="heat" onMouseOver={event => {const value = (event.target as HTMLElement).dataset.v; if (value) setHeatLabel(value + c.labels.heatTotal);}} onMouseLeave={() => setHeatLabel(c.labels.heat)}>{heatCells().map((cell: {value: number; opacity: string}, index: number) => <i data-v={cell.value} key={index} style={{opacity: cell.opacity}} />)}</div></Component>
    <Component className="s4" nofocus><div className="ticket"><div className="tk-cover" id="tkCover" style={{background: c.ticketBackgrounds[ticket as keyof typeof c.ticketBackgrounds]}} /><div className="tk-stub"><b style={c.styles.s20 as CSSProperties}>{t(c.text.t49)}</b><span>{t(c.text.t50)}<br />{t(c.text.t51)}</span><div className="barcode"></div></div></div><Segmented id="tkSeg" data-seg="" style={c.styles.s4 as CSSProperties} data-tool="" value={ticket} onChange={setTicket}>{c.ticketTabs.map(tab => <button key={tab.value} className={ticket === tab.value ? "on" : ""} data-v={tab.value} onClick={() => setTicket(tab.value)}>{t(tab.label)}</button>)}</Segmented></Component>
    <Component className="s3" live nofocus><div className="silver" id="silver" onPointerMove={event => {const bounds = event.currentTarget.getBoundingClientRect(); setSilver(silverPosition((event.clientX - bounds.left) / bounds.width));}} style={silver === undefined ? undefined : {"--sx": silver} as CSSProperties}><span>{t(c.text.t55)}</span><b>{t(c.text.t56)}</b></div></Component>
    <Component className="card s5" style={c.styles.s21 as CSSProperties} live nofocus><canvas className="mcv" id="morph" ref={morphRef} onClick={() => {morphState.current.mode = nextMode(morphState.current.mode, c.drawing.morphModes);}} /><div className="between xs mute" style={c.styles.s22 as CSSProperties}><span>{t(c.text.t57)}</span><span id="morphN">{t(c.text.t45)}</span></div></Component>
    <Component className="card s4" style={c.styles.s21 as CSSProperties} live nofocus><canvas className="mcv" id="rings" ref={ringsRef} onMouseEnter={() => ringsHover(ringState.current, true)} onMouseLeave={() => ringsHover(ringState.current, false)} /><div className="xs mute" style={c.styles.s22 as CSSProperties}>{t(c.text.t58)}</div></Component>
    <Component className="card s5" style={c.styles.s21 as CSSProperties} live nofocus><div className="slice" id="slice" onClick={() => {setSliceTouched(true); setSliceMode(mode => nextMode(mode, c.drawing.sliceModes));}}>{sliceCells(c).map((cell: {c: number; r: number; backgroundPosition: string}, index: number) => <i data-c={cell.c} data-r={cell.r} key={index} style={{backgroundPosition: cell.backgroundPosition, ...sliceTouched ? sliceState(sliceMode, cell.c, cell.r) : {}}} />)}</div><div className="between xs mute" style={c.styles.s22 as CSSProperties}><span>{t(c.text.t59)}</span><span>{t(c.text.t45)}</span></div></Component>
    <Component className="card s4" style={c.styles.s23 as CSSProperties} nofocus><b className="sm">{t(c.text.t60)}</b><p className="blurin" id="blurin" style={c.styles.s24 as CSSProperties} ref={blurRef} data-noi18n="">{blurParts(t(c.labels.blur)).map((part: string, index: number) => <span key={index} style={{"--n": index} as CSSProperties}>{part}</span>)}</p><button className="btn sec2 sm" id="blurGo" style={c.styles.s25 as CSSProperties} onClick={() => setBlurVersion(value => value + 1)}>{t(c.text.t61)}</button></Component>
    <Component className="card s3 wave" id="waveCard" style={c.styles.s26 as CSSProperties} live nofocus><b className="sm">{t(c.text.t62)}</b><div className="icong" id="iconw" style={c.styles.s27 as CSSProperties}>{Array.from({length: c.counts.waveIcons}, (_, index) => <i key={index} style={{"--n": waveIconIndex(index)} as CSSProperties} />)}</div><span className="xs mute">{t(c.text.t63)}</span></Component>
  </div>
  <div className="sub">{t(c.text.t64)}<small>{t(c.text.t65)}</small></div>
  <div className="tiles" data-scope="tiles">
    <Component className="card tile" nofocus><svg viewBox={c.attrs.a11} width={c.attrs.a12}><path d={c.attrs.a13} fill={c.attrs.a14}></path></svg><span className="xs mute">{t(c.text.t66)}</span></Component>
    <Component className="card tile" nofocus><div className="icong" id="icong">{Array.from({length: c.counts.icons}, (_, index) => <i key={index} />)}</div><span className="xs mute">{t(c.text.t67)}</span></Component>
    <Component className="card tile" nofocus><div className="stack"><i></i><i></i><i></i></div><span className="xs mute">{t(c.text.t68)}</span></Component>
    <Component className="card tile" nofocus><div className="vol" style={c.styles.s28 as CSSProperties}></div><span className="xs mute">{t(c.text.t69)}</span></Component>
    <Component className="card tile" nofocus><div className="steps" id="steps">{c.steps.map((height, index) => <i style={{height: height + "%"}} key={index} />)}</div><span className="xs mute">{t(c.text.t70)}</span></Component>
  </div>
</section>);
}
