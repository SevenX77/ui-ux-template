/* ========== 动画级别（规则 37）：自动流畅 / 性能优先 ==========
   html[data-motion] 只有两个值：full 全部动画；lite 磨砂玻璃换成不透明的 --raise，无尽的装饰动画停住（样式在 base.css）。
   设置只有两档：auto 由系统决定，系统要求减少动画或测得掉帧时为 lite；lite 由用户选定。
   Motion.init()        读出保存的设置和测量结论，写好 data-motion，返回 {setting,level,finding}
   Motion.get()         当前 {setting,level,finding}
   Motion.set(mode)     'auto' | 'lite'。切回 auto 时立刻清掉保存的掉帧结论，所以级别回到 full（系统要求减少动画时除外）
   Motion.subscribe(fn) 每次变化都收到 {setting,level,finding}；返回取消函数
   Motion.measure(run, ms)  运行 run，同时在 ms 内量相邻两帧的间隔；最大间隔超过 50ms 且设置为 auto，就记下 rough 并降到 lite。返回 Promise */
const Motion=(()=>{
  const KEY='ui_ux_motion',FINDING='ui_ux_motion_finding',ROUGH=50;
  const root=document.documentElement,subs=new Set();
  const load=k=>{try{return localStorage.getItem(k)}catch(e){return null}};
  const store=(k,v)=>{try{if(v==null)localStorage.removeItem(k);else localStorage.setItem(k,v)}catch(e){}};
  const reduced=()=>!!window.matchMedia&&matchMedia('(prefers-reduced-motion:reduce)').matches;
  let setting='auto',finding=null;
  const level=()=>setting==='lite'||finding==='rough'||reduced()?'lite':'full';
  const state=()=>({setting,level:level(),finding});
  const apply=()=>{root.dataset.motion=level();const s=state();subs.forEach(fn=>fn(s));return s};
  function init(){
    setting=load(KEY)==='lite'?'lite':'auto';
    finding=load(FINDING)==='rough'?'rough':null;
    return apply();
  }
  function set(mode){
    if(mode!=='auto'&&mode!=='lite')return state();
    setting=mode;store(KEY,mode);
    if(mode==='auto'){finding=null;store(FINDING,null)}
    return apply();
  }
  function subscribe(fn){subs.add(fn);return()=>{subs.delete(fn)}}
  function measure(run,ms=350){
    return new Promise(done=>{
      let last=performance.now(),gap=0;const end=last+ms;
      const tick=t=>{gap=Math.max(gap,t-last);last=t;if(t<end)requestAnimationFrame(tick);else{
        if(gap>ROUGH&&setting==='auto'){finding='rough';store(FINDING,'rough');apply()}
        done({gap,...state()});
      }};
      requestAnimationFrame(tick);
      if(run)run();
    });
  }
  return {init,get:state,set,subscribe,measure};
})();

/* 模块出口：HTML 模版内联时去掉这一行，React 等模版按 ES 模块导入 */
export {Motion};
