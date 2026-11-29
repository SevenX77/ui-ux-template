/* Assistant avatar (decision 0022): a Rive state machine on a canvas, with a still pose per state underneath.
   data   core/dist/assistant.json: the states in order, the still poses, the blend time and the colour names
   load   () => Promise of {runtime, wasm, riv}: Rive's module factory, and the addresses of its WebAssembly and of assistant.riv
   Assistant.mount(host,{data,load,mode}) returns {set(mode),dispose()}. The host carries .asst and its accessible name. */
import {clockLoop} from './loading.js';
const Assistant=(()=>{
  const calm=matchMedia('(prefers-reduced-motion:reduce)');
  let shared=null;
  /* One runtime for every avatar of the page. A failure is kept: the still pose is then the avatar. */
  const open=load=>shared=shared||load().then(async s=>{
    const bytes=await (await fetch(s.riv)).arrayBuffer();
    return {rive:await s.runtime({locateFile:()=>s.wasm}),bytes:new Uint8Array(bytes)};
  });
  /* A computed sRGB colour as ARGB: rgb(r, g, b[, a]) or color(srgb r g b[ / a]). A colour of alpha 0 keeps its hue,
     which a gradient needs; reading back a painted pixel would lose it. */
  function argb(css){
    const n=css.replace(/^color\(srgb/,'').match(/-?[\d.]+(?:e-?\d+)?/g).map(Number),k=css.startsWith('color(')?255:1;
    return [Math.round((n[3]??1)*255),...n.slice(0,3).map(v=>Math.max(0,Math.min(255,Math.round(v*k))))];
  }
  function mount(host,{data,load,mode}){
    const still=document.createElement('div'),canvas=document.createElement('canvas'),probe=document.createElement('i');
    still.className='av-still';canvas.className='av-live';probe.className='av-probe';host.replaceChildren(still,canvas,probe);
    let now=mode||data.states[0],live=null,gone=false;
    const pose=()=>{still.innerHTML=data.stills[now];host.dataset.mode=now};pose();
    const colors=()=>data.colors.map(name=>{probe.style.color=`var(--av-${name})`;return [name,argb(getComputedStyle(probe).color)]});
    function play({rive,bytes}){
      return rive.load(bytes).then(file=>{
        if(gone){file.delete();return}
        const board=()=>{const a=file.defaultArtboard(),m=new rive.StateMachineInstance(a.stateMachineByIndex(0),a),v=file.defaultArtboardViewModel(a).defaultInstance();a.bindViewModelInstance(v);m.bindViewModelInstance(v);return {a,m,v,input:m.input(0).asNumber()}};
        const renderer=rive.makeRenderer(canvas);let b=board(),last=-1,dirty=true;
        const put=()=>{b.input.value=data.states.indexOf(now);dirty=true};
        const tint=()=>{colors().forEach(([name,c])=>b.v.color(name).argb(...c));dirty=true};
        /* The clock went back or starts anew: a fresh machine, already blended into the current state. */
        const restart=()=>{b.m.delete();b.a.delete();b=board();put();tint();b.m.advanceAndApply(0);b.m.advanceAndApply(data.mix)};
        restart();document.addEventListener('schemechange',tint);
        const stop=clockLoop(canvas,t=>{
          const w=canvas.clientWidth,d=devicePixelRatio||1,n=Math.round(w*d);if(!w)return;
          if(canvas.width!==n){canvas.width=canvas.height=n;dirty=true}
          if(t===last&&!dirty)return;
          if(t<last||t===0)restart();else b.m.advanceAndApply((t-last)/1000);
          last=t;dirty=false;
          renderer.clear();renderer.save();renderer.align(rive.Fit.contain,rive.Alignment.center,{minX:0,minY:0,maxX:n,maxY:n},b.a.bounds);
          b.a.draw(renderer);renderer.restore();rive.resolveAnimationFrame();
          host.classList.add('on');
        });
        live={put,end(){stop();document.removeEventListener('schemechange',tint);host.classList.remove('on');b.m.delete();b.a.delete();renderer.delete();file.delete()}};
      });
    }
    const motion=()=>{
      if(calm.matches){if(live){live.end();live=null}return}
      if(!live)open(load).then(s=>{if(!gone&&!live&&!calm.matches)return play(s)}).catch(e=>{console.warn('Assistant avatar: the still pose stays, the runtime did not load.',e)});
    };
    calm.addEventListener('change',motion);motion();
    return {set(m){if(!data.stills[m]||m===now)return;now=m;pose();if(live)live.put()},dispose(){gone=true;calm.removeEventListener('change',motion);if(live)live.end();live=null;host.replaceChildren()}};
  }
  return {mount};
})();
export {Assistant};
