/* ========== 浮层定位（F2 第四层，决议 0027、0028）==========
   给没有 React 的页面用：把一个浮层（.ov-pop、.ov-menu、.ov-tip）锚在触发它的元素旁边，并挂进 UX.dismiss 退场栈。
   React 页面用 react-aria-components 的 Popover，外观同样来自 overlays.css。
   Float.place(trigger, floating, {placement, gap})  按位置放好：placement 为 'bottom-start' | 'bottom-end' | 'top-start' | 'top-end'；
                                                     下方放不下就翻到上方，左右夹在视口里。写好 data-placement，返回实际位置
   Float.open(trigger, floating, {placement, gap, layer, onClose})  显示浮层：进场时写 data-entering，下一帧去掉；
                                                     Esc（一次只关最前面一层）或点浮层和触发元素以外的地方就关闭。返回 close 函数
   浮层元素需要 class="ov-float ov-pop"（或 ov-menu），初始 hidden。 */
import {UX} from './ux.js';

const Float=(()=>{
  const EDGE=12,GAP=6,OUT=180;
  function place(trigger,floating,{placement='bottom-start',gap=GAP}={}){
    const t=trigger.getBoundingClientRect(),f=floating.getBoundingClientRect();
    const vw=innerWidth,vh=innerHeight;
    let [side,align]=placement.split('-');
    if(side==='bottom'&&t.bottom+gap+f.height>vh-EDGE&&t.top-gap-f.height>=EDGE)side='top';
    else if(side==='top'&&t.top-gap-f.height<EDGE&&t.bottom+gap+f.height<=vh-EDGE)side='bottom';
    let x=align==='end'?t.right-f.width:t.left;
    x=Math.min(Math.max(EDGE,x),Math.max(EDGE,vw-EDGE-f.width));
    const y=side==='top'?t.top-gap-f.height:t.bottom+gap;
    floating.style.left=Math.round(x)+'px';floating.style.top=Math.round(y)+'px';
    floating.dataset.placement=side;
    return side+'-'+(align||'start');
  }
  function open(trigger,floating,{placement,gap,layer=UX.LAYER.popover,onClose}={}){
    floating.hidden=false;delete floating.dataset.exiting;
    floating.dataset.entering='';
    place(trigger,floating,{placement,gap});
    requestAnimationFrame(()=>requestAnimationFrame(()=>{delete floating.dataset.entering}));
    trigger.setAttribute('aria-expanded','true');
    const follow=()=>place(trigger,floating,{placement,gap});
    addEventListener('resize',follow);addEventListener('scroll',follow,true);
    const outside=e=>{if(!floating.contains(e.target)&&!trigger.contains(e.target))close()};
    document.addEventListener('pointerdown',outside,true);
    let off=UX.dismiss(layer,()=>close()),closed=false;
    function close(){
      if(closed)return;closed=true;off();
      removeEventListener('resize',follow);removeEventListener('scroll',follow,true);
      document.removeEventListener('pointerdown',outside,true);
      trigger.setAttribute('aria-expanded','false');
      floating.dataset.exiting='';
      setTimeout(()=>{floating.hidden=true;delete floating.dataset.exiting},OUT);
      if(onClose)onClose();
    }
    return close;
  }
  return{place,open};
})();

/* 模块出口：按 ES 模块导入 */
export {Float};
