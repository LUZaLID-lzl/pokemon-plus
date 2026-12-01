import assert from 'node:assert/strict';
import fs from 'node:fs';
import {spawnSync} from 'node:child_process';
import {wildLevelLimit,wildEncounterLevel,createWildPreview} from '../web/wild-preview.mjs';
import {createEvolutionDemo} from '../web/evolution-choice.js';
const read=path=>JSON.parse(fs.readFileSync(new URL(path,import.meta.url)));
const roster=read('../assets/pet-roster.json'),chains=read('../assets/evolution.json').chains;
const c=spawnSync(new URL('./build/test_wild_evolution',import.meta.url).pathname,['--caps'],{encoding:'utf8'});
assert.equal(c.status,0,c.stderr);
const caps=new Map(c.stdout.trim().split('\n').map(line=>line.split(' ').map(Number)));
assert.equal(caps.size,146);
let checks=0;
for(const form of roster){
 if(!caps.has(form.nationalId))continue;
 assert.equal(wildLevelLimit(form,chains),caps.get(form.nationalId),form.name);
 const chain=chains.find(c=>c.species===form.species),index=chain?.nationalIds.indexOf(form.nationalId)??0;
 const minimum=chain&&!chain.branches?Math.max(1,...(chain.levels||[]).slice(0,index)):1;
 for(let level=1;level<=60;level++)for(const random of [0,.5,.999999,1]){
  const actual=wildEncounterLevel(form,chains,level,()=>random);
  if(level<minimum)assert.equal(actual,null);
  else{
   assert(Number.isInteger(actual)&&actual>=minimum&&actual<=level&&actual<=caps.get(form.nationalId),`${form.name} Lv.${level}: ${actual}`);
   if(random===1)assert.equal(actual,Math.min(level,caps.get(form.nationalId)));
  }
  checks++;
 }
}
for(const [national,cap] of [[4,16],[5,36],[6,60],[10,7],[11,10],[12,60],[25,60],[63,16],[64,60],[133,60],[147,30],[148,55],[149,60]]){
 const form=roster.find(p=>p.nationalId===national);
 assert.equal(wildEncounterLevel(form,chains,60,()=>1),cap);
}
const data=new Map(),storage={getItem:k=>data.get(k)??null,setItem:(k,v)=>data.set(k,v)};
const form=roster.find(p=>p.nationalId===10),encounter={art:form.id,level:wildEncounterLevel(form,chains,60,()=>1)};
const open=()=>createWildPreview({storage,onSpawn:()=>({...encounter}),random:()=>0});
let wild=open();assert(wild.enter());assert.deepEqual(wild.encounter,{art:form.id,level:7});
assert(wild.reveal());wild=open();assert.equal(wild.phase,'pending');assert.deepEqual(wild.encounter,encounter);
assert(wild.confirm());wild=open();assert.equal(wild.phase,'pending');assert.deepEqual(wild.encounter,encounter);
const demo=createEvolutionDemo({storage,roster,chains,now:()=>0});
const caught=demo.add(wild.encounter.art,wild.encounter.level);
assert.equal(caught.art,form.id);assert.equal(caught.level,7);
const restored=createEvolutionDemo({storage,roster,chains,now:()=>0});
assert.equal(restored.state.pets.find(p=>p.id===caught.id).level,7);
// The scheduler still accepts old art-only encounter records.
data.clear();wild=createWildPreview({storage,onSpawn:()=>form.id,random:()=>0});wild.enter();
wild=open();assert.equal(wild.encounter,form.id);
assert.equal(Math.min(8,wildLevelLimit(roster[wild.encounter],chains)),7);
console.log(`PASS: ${checks} Web level bounds, 146 C/Web form caps, numeric legacy records, exact encounter/capture levels and reload`);
