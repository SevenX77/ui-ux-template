/* Canvas loading indicator (decision 0022). The stack adapter owns the element; this owns its loop, clock and drawing. */
/* 视图里才转；时钟是元素上的一段 CSS 无限动画，停掉那段动画，画面就停 */
function clockOf(el){
  let a=null;
  return ()=>{if(!a||a.playState==='idle')a=el.getAnimations()[0]||null;return a?Number(a.currentTime)||0:null};
}
/* paint(time) draws the pose at that time in ms; paint(0) is the rest pose, shown out of view and with reduced motion. */
function clockLoop(el,paint){
  const time=clockOf(el);let raf=0,seen=false;
  const step=()=>{raf=0;if(!seen)return;const t=time();paint(t===null?0:t);if(t!==null)raf=requestAnimationFrame(step)};
  const start=()=>{if(!raf)raf=requestAnimationFrame(step)};
  const io=new IntersectionObserver(es=>{seen=es[es.length-1].isIntersecting;if(seen)start();else paint(0)});
  /* A scheme change repaints a still picture; a change of the motion preference starts or ends the clock. */
  const calm=matchMedia('(prefers-reduced-motion:reduce)'),again=()=>{if(seen)start();else paint(0)};
  io.observe(el);calm.addEventListener('change',again);document.addEventListener('schemechange',again);
  return ()=>{io.disconnect();seen=false;cancelAnimationFrame(raf);calm.removeEventListener('change',again);document.removeEventListener('schemechange',again)};
}
/* Dots on a turning sphere whose surface swells in a wave. p runs from 0 to 1 and the picture repeats. */
function loadingFieldFrame(p,size,o){
  const R=size/2*o.radius,golden=Math.PI*(3-Math.sqrt(5));
  return Array.from({length:o.count},(_,i)=>{
    const y=1-2*(i+.5)/o.count,ring=Math.sqrt(1-y*y),a=i*golden+p*2*Math.PI*o.turns,z=Math.sin(a)*ring;
    const swell=1+o.swell*Math.sin(2*Math.PI*(p*o.waves+y*o.pitch)),depth=(z+1)/2;
    return {x:size/2+Math.cos(a)*ring*R*swell,y:size/2+y*R*swell,r:size*(o.dotMin+(o.dotMax-o.dotMin)*depth),alpha:o.alphaMin+(1-o.alphaMin)*depth};
  });
}
function loadingField(canvas,o){
  const x=canvas.getContext('2d'),style=getComputedStyle(canvas);
  return clockLoop(canvas,t=>{
    const size=canvas.clientWidth,d=devicePixelRatio||1,w=Math.round(size*d);if(!size)return;
    if(canvas.width!==w)canvas.width=canvas.height=w;
    const period=(parseFloat(style.getPropertyValue('--t-load-field'))||0)*1000;
    x.setTransform(d,0,0,d,0,0);x.clearRect(0,0,size,size);x.fillStyle=style.color;
    for(const q of loadingFieldFrame(period?t/period%1:0,size,o)){x.globalAlpha=q.alpha;x.beginPath();x.arc(q.x,q.y,q.r,0,7);x.fill()}
  });
}
export {clockLoop,loadingFieldFrame,loadingField};
