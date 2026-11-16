// Visual overlays keep the actual controls and hit targets anchored throughout.
export const entranceDuration=300;
export function entranceSample(age,delay=0,direction=0) {
 const progress=Math.max(0,Math.min(1,(age-delay)/entranceDuration));
 const rest=(1-progress)**3;
 return {opacity:1-rest,x:Math.round(direction*18*rest),y:Math.round((direction?0:18)*rest)};
}
export function createUITransitions({canvas,shot,stage,motion,background}) {
 const overlay=document.createElement('canvas');overlay.width=overlay.height=360;
 overlay.className='ui-entrance';overlay.setAttribute('aria-hidden','true');overlay.hidden=true;
 stage.append(overlay);
 const ctx=overlay.getContext('2d');ctx.imageSmoothingEnabled=false;
 let generation=0,raf=0,animation=null,source=null;
 function finish() {
  generation++;cancelAnimationFrame(raf);animation?.cancel();animation=null;
  if(source)source.style.visibility='';source=null;overlay.hidden=true;
  stage.dataset.transition='idle';
 }
 function start({cards=[],direction=0}={}) {
  finish();if(motion.matches||document.hidden)return;
  const token=generation;source=canvas.hidden?shot:canvas;
  // Cached and freshly loaded firmware frames both enter only after decoding.
  if(source===shot && (!shot.complete||!shot.naturalWidth)) {
   shot.addEventListener('load',()=>{if(token===generation)paint(cards,direction)},{once:true});
   return;
  }
  paint(cards,direction);
 }
 function paint(cards,direction) {
  if(!source)return;
  stage.dataset.transition='entering';
  const bounds=source.getBoundingClientRect(),frameBounds=stage.getBoundingClientRect();
  Object.assign(overlay.style,{left:`${bounds.left-frameBounds.left}px`,top:`${bounds.top-frameBounds.top}px`,width:`${bounds.width}px`,height:`${bounds.height}px`});
  if(!cards.length) {
   animation=source.animate([{opacity:.15,transform:`translate(${direction*12}px,${direction?0:8}px)`},{opacity:1,transform:'translate(0,0)'}],{duration:280,easing:'cubic-bezier(.22,1,.36,1)'});
   animation.onfinish=finish;return;
  }
  const started=performance.now(),token=generation;
  source.style.visibility='hidden';overlay.hidden=false;
  const frame=now=>{
   if(token!==generation)return;
   const age=now-started;
   ctx.globalAlpha=1;ctx.clearRect(0,0,360,360);ctx.drawImage(source,0,0,360,360);
   // Restore the actual resident menu art beneath each independently moving tile.
   for(const {x,y,size} of cards) {
    ctx.fillStyle='#09141e';ctx.fillRect(x,y,size,size);
    if(background.complete&&background.naturalWidth)ctx.drawImage(background,x,y,size,size,x,y,size,size);
   }
   cards.forEach(({x,y,size},i)=>{
    const sample=entranceSample(age,Math.min(196,i*28),direction);
    ctx.globalAlpha=sample.opacity;
    ctx.drawImage(source,x,y,size,size,x+sample.x,y+sample.y,size,size);
   });
   ctx.globalAlpha=1;
   if(age>=entranceDuration+196)finish();else raf=requestAnimationFrame(frame);
  };
  frame(started);
 }
 motion.addEventListener('change',finish);
 document.addEventListener('visibilitychange',()=>{if(document.hidden)finish()});
 return {start,finish};
}
