/* ========== 表单行为（F4 三层编辑，决议 0026、0028）==========
   这个模块只管改值时的三件小事，不依赖任何框架，React 与普通 HTML 页面共用：
   Forms.imeSafe(handler)           包一层键盘处理：输入法正在组字（中文、日文）时不触发，所以组字时按回车或 Esc 不会提前保存或取消
   Forms.autoResize(textarea)       多行输入框随内容增高，宽度不变；高度等于内容，所以和阅读态的文字同高。返回清理函数
   Forms.commitLater(commit, ms)    第一层控件的延迟提交：连续改动只提交最后一次。返回 {push(value), flush(), cancel()}
   Forms.COMMIT_MS                  默认等待时间 */
const Forms=(()=>{
  const COMMIT_MS=300;
  const composing=e=>e.isComposing||e.keyCode===229;
  function imeSafe(handler){
    return e=>{if(composing(e.nativeEvent||e))return;return handler(e)};
  }
  function autoResize(el){
    if(!el)return()=>{};
    const fit=()=>{el.style.height='auto';el.style.height=el.scrollHeight+'px'};
    fit();
    el.addEventListener('input',fit);
    // 只在宽度变化时重新量高度；自己改高度不会再触发，避免 ResizeObserver 循环
    let width=el.offsetWidth;
    const sized=typeof ResizeObserver==='function'?new ResizeObserver(()=>{if(el.offsetWidth!==width){width=el.offsetWidth;requestAnimationFrame(fit)}}):null;
    if(sized)sized.observe(el);
    return()=>{el.removeEventListener('input',fit);if(sized)sized.disconnect()};
  }
  function commitLater(commit,ms=COMMIT_MS){
    let timer=0,pending=false,value;
    const run=()=>{timer=0;if(!pending)return;pending=false;commit(value)};
    return{
      push(next){value=next;pending=true;clearTimeout(timer);timer=setTimeout(run,ms)},
      flush(){clearTimeout(timer);run()},
      cancel(){clearTimeout(timer);timer=0;pending=false}
    };
  }
  return{COMMIT_MS,imeSafe,autoResize,commitLater};
})();

/* 模块出口：按 ES 模块导入 */
export {Forms};
