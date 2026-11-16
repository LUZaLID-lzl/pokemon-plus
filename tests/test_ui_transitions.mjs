import assert from 'node:assert/strict';
import {entranceSample,createUITransitions} from '../web/ui-transitions.mjs';
import {appMenuPosition} from '../web/menu-preview.mjs';

assert.deepEqual(entranceSample(-10),{opacity:0,x:0,y:18});
assert.deepEqual(entranceSample(600,196),{opacity:1,x:0,y:0});
for(const direction of [-1,0,1]) {
 let previous=0;
 for(let age=0;age<=600;age+=10) {
  const sample=entranceSample(age,56,direction);
  assert(sample.opacity>=previous && sample.opacity<=1);previous=sample.opacity;
  assert(Math.abs(sample.x)<=18 && sample.y>=0 && sample.y<=18);
 }
}
assert(entranceSample(140,0).opacity>entranceSample(140,196).opacity);

// Exercise cancellation and delayed screenshot loads without browser storage.
let now=1000,frames=new Map(),sequence=0,draws=0;
const listeners=new Map(),events=new Map();
const context={clearRect(){},fillRect(){},drawImage(){draws++}};
const rect={left:12,top:12,width:262,height:262};
function element(){return {style:{},hidden:false,complete:true,naturalWidth:360,
 getBoundingClientRect:()=>rect,setAttribute(){},getContext:()=>context,
 addEventListener:(name,fn)=>listeners.set(name,fn),
 animate(){return {cancel(){this.cancelled=true}}}}}
globalThis.document={hidden:false,createElement:element,addEventListener:(name,fn)=>events.set(name,fn)};
globalThis.requestAnimationFrame=fn=>{frames.set(++sequence,fn);return sequence};
globalThis.cancelAnimationFrame=id=>frames.delete(id);
const motion={matches:false,addEventListener:(name,fn)=>events.set(name,fn)};
const canvas=element(),shot=element(),stage={dataset:{},append(x){this.overlay=x},getBoundingClientRect:()=>({left:0,top:0})};
const ui=createUITransitions({canvas,shot,stage,motion,background:element()});
const cards=Array.from({length:9},(_,i)=>appMenuPosition(0,i));
ui.start({cards});assert.equal(stage.dataset.transition,'entering');
assert.equal(canvas.style.visibility,'hidden');assert(draws>9);
ui.finish();assert.equal(canvas.style.visibility,'');assert.equal(frames.size,0);assert(stage.overlay.hidden);
canvas.hidden=true;shot.complete=false;ui.start({cards});const stale= listeners.get('load');
ui.finish();stale();assert(stage.overlay.hidden);assert.equal(stage.dataset.transition,'idle');
shot.complete=true;ui.start({cards});assert.equal(shot.style.visibility,'hidden');
motion.matches=true;events.get('change')();assert.equal(shot.style.visibility,'');assert.equal(frames.size,0);
ui.start({cards});assert.equal(stage.dataset.transition,'idle');
motion.matches=false;canvas.hidden=false;ui.start();assert.equal(stage.dataset.transition,'entering');
document.hidden=true;events.get('visibilitychange')();assert.equal(stage.dataset.transition,'idle');
assert.equal(canvas.style.visibility,'');
console.log('PASS: UI entrance timing, stagger, directions, anchored overlay, rapid cancellation, stale images, reduced motion and hidden-page cleanup');
