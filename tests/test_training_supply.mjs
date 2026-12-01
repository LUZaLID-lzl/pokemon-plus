import assert from 'node:assert/strict';
import fs from 'node:fs';
import {execFileSync} from 'node:child_process';
import {trainingSupply} from '../web/training-supply.mjs';
import {createTrainingJob,trainingDurationMs} from '../web/training-job.mjs';
import {createEvolutionDemo} from '../web/evolution-choice.js';
const fields=['food','clean','health','mood','energy'];
const samples=execFileSync(new URL('./build/test_training_supply',import.meta.url).pathname,['--trace'],{encoding:'utf8'}).trim().split('\n').map(JSON.parse);
for(const [tarot,sleep,stock,value,count,expected,remaining] of samples){
 const p=Object.fromEntries(fields.map(f=>[f,value]));p.sleeping=!!sleep;
 const inventory=Array(9).fill(0);for(let i=0;i<5;i++)inventory[i]=stock;inventory[8]=stock===3?1:0;
 const {changes,used}=trainingSupply(p,inventory,!!tarot),actual={...p,...changes};
 assert.deepEqual([...fields.map(f=>actual[f]),+!!actual.sleeping],expected);
 assert.deepEqual([...inventory.slice(0,5).map((v,i)=>v-used[i]),inventory[8]-used[8]],remaining);assert.equal(used.reduce((a,b)=>a+b,0),count);
}
const manifest=JSON.parse(fs.readFileSync(new URL('../web/manifest.json',import.meta.url)));
function setup(){
 const values=new Map();let fail=false;const storage={getItem:k=>values.get(k)||null,setItem(k,v){if(fail)throw Error('quota');values.set(k,v)}};
 const demo=createEvolutionDemo({storage,roster:manifest.pets,chains:manifest.evolution.chains}),pet=demo.add(1,12);
 let enabled=true;
 const opts={manifest,getPets:()=>demo.state.pets,getActiveIds:()=>demo.state.active,commit:(s,r)=>demo.trainingCommit(s,r),getInventory:()=>({coins:demo.state.coins,items:demo.state.trainingItems}),getSupplyInventory:()=>({items:demo.state.trainingItems.map((v,i)=>i===8?demo.state.treeEssences:v)}),autoSupply:()=>enabled,seed:123,now:()=>0};
 Object.assign(pet,{nature:0,ivs:[15,15,15,15,15,15],trainingBattles:0,xpFraction:0});demo.state.careWall=0;
 const t=createTrainingJob(opts);t.start(0,[pet.id]);
 return {demo,pet,t,opts,storage,setFail:v=>fail=v,setEnabled:v=>enabled=v};
}
{
 const x=setup(),{demo,pet,t}=x;
 demo.trainingCommit(demo.state.training,{items:[1,0,0,0,0,0,0,0,1],xp:[{ids:[pet.id],xp:0,changes:{food:19,health:29}}]});
 const before=t.snapshot(),saved=structuredClone(demo.state);x.setFail(true);assert.throws(()=>t.advance(40),/quota/);assert.deepEqual(t.snapshot(),before);assert.deepEqual(demo.state,saved);
 x.setFail(false);t.advance(40);assert.equal(demo.state.trainingItems[0],0);assert.equal(demo.state.treeEssences,0);assert.equal(demo.state.pets[0].health,100);assert.equal(demo.state.pets[0].food,100);
 const reloaded=createEvolutionDemo({storage:x.storage,roster:manifest.pets,chains:manifest.evolution.chains});assert.equal(reloaded.state.treeEssences,demo.state.treeEssences);assert.deepEqual(reloaded.state.trainingItems,demo.state.trainingItems);assert.deepEqual(reloaded.state.training,demo.state.training);
 const resumed=createTrainingJob({...x.opts,saved:demo.state.training});resumed.advance(40);assert.equal(demo.state.treeEssences,0);assert.equal(demo.state.trainingItems[0],0);
 const persistent=structuredClone(demo.state);assert.throws(()=>demo.trainingCommit(demo.state.training,{items:[-1],xp:[{ids:[pet.id],xp:5}]}),/道具/);assert.deepEqual(demo.state,persistent);
 // Bought essence has no trainingItems[8] shadow, and is still consumable.
 demo.trainingCommit(demo.state.training,{items:Array.from({length:9},(_,i)=>i===8?1:0)});demo.state.trainingItems[8]=0;
 demo.trainingCommit(demo.state.training,{items:Array.from({length:9},(_,i)=>i===8?-1:0)});assert.equal(demo.state.treeEssences,0);
 assert.throws(()=>demo.trainingCommit(demo.state.training,{items:Array.from({length:9},(_,i)=>i===8?-1:0)}),/道具/);
}
{
 const x=setup();x.demo.trainingCommit(x.demo.state.training,{items:[2],xp:[{ids:[x.pet.id],xp:0,changes:{food:19}}]});
 x.setEnabled(false);x.t.advance(40);assert.equal(x.demo.state.trainingItems[0],2);assert.equal(x.demo.state.pets[0].food,19);
 x.setEnabled(true);x.t.advance(40);assert.equal(x.demo.state.trainingItems[0],1);assert.equal(x.demo.state.pets[0].food,59);
}
{
 const x=setup();x.demo.trainingCommit(x.demo.state.training,{xp:[{ids:[x.pet.id],xp:0,changes:{food:19}}]});x.t.advance(40);assert.equal(x.t.job.status,2);assert.equal(x.t.job.elapsedMs,0);assert.equal(x.t.job.wallAt,0);assert(x.demo.state.trainingItems.every(v=>v===0));
}
let expected;
for(const varied of [false,true]){
 const x=setup();x.demo.trainingCommit(x.demo.state.training,{items:[100,100,0,100,100,0,0,0,30]});let t=x.t,n=0;const spans=[17,51,233,1000,59999];
 let boundaries=0;assert.equal(trainingDurationMs,10800000);
 while(t.job.status===1){
  const before=t.job.elapsedMs;t.advance(varied?spans[n++%5]:60000);
  for(let hour=1;hour<=2;hour++)if(before<hour*3600000&&t.job.elapsedMs>=hour*3600000){assert.equal(t.job.status,1);t.checkpoint();t=createTrainingJob({...x.opts,saved:x.demo.state.training});assert.equal(t.job.status,1);boundaries++}
  if(varied&&n%101===0){t.checkpoint();t=createTrainingJob({...x.opts,saved:x.demo.state.training})}
 }
 assert.equal(boundaries,2);assert.equal(t.job.lootChecks,180);
 assert.equal(t.job.elapsedMs,trainingDurationMs);
 const result={snapshot:t.snapshot(),state:structuredClone(x.demo.state)};
 // IDs are randomly generated by the demo; compare the actual persistent values.
 const id=x.pet.id;let normalized=JSON.parse(JSON.stringify(result).replaceAll(id,'pet'));
 if(!varied)expected=normalized;else assert.deepEqual(normalized,expected);
 const once=structuredClone(x.demo.state);t.advance(trainingDurationMs);assert.deepEqual(x.demo.state,once);
}
console.log(`PASS: ${samples.length} C/Web supply cases, live toggle, real stock, essence shadow, insufficient stop, atomic rollback/retry, reload and sliced three-hour jobs`);
