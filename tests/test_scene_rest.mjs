import assert from 'node:assert/strict';
import fs from 'node:fs';
import {execFileSync} from 'node:child_process';
import {fileURLToPath} from 'node:url';
import {webcrypto} from 'node:crypto';
import {createEvolutionDemo} from '../web/evolution-choice.js';
globalThis.crypto??=webcrypto;
const manifest=JSON.parse(fs.readFileSync(new URL('../web/manifest.json',import.meta.url)));
function fixture(value=50,energy=50){let raw=null,now=0,fail=false;const storage={getItem:()=>raw,setItem:(k,v)=>{if(fail)throw Error('quota');raw=v}};const open=()=>createEvolutionDemo({storage,roster:manifest.pets,chains:manifest.evolution.chains,now:()=>now});let demo=open();const p=demo.add(1);demo.setActive([p.id]);Object.assign(p,{food:value,clean:value,health:value,mood:value,energy,sleeping:energy<20});return {demo,p,open,setTime:t=>now=t,setFail:v=>fail=v,get raw(){return raw}}}
const native=execFileSync(fileURLToPath(new URL('./build/test_scene_rest',import.meta.url)),['--trace'],{encoding:'utf8'}).trim().split('\n').map(JSON.parse);
for(const [value,energy,seconds,expected] of native){const x=fixture(value,energy);x.setTime(seconds*1000);x.demo.advanceCare();const p=x.demo.state.pets[0];assert.deepEqual([p.food,p.clean,p.health,p.mood,p.energy,+p.sleeping,p.energyFraction||0],expected)}
const x=fixture();x.setTime(599000);x.demo.advanceCare();assert.equal(x.demo.state.pets[0].health,50);let demo=x.open();x.setTime(600000);demo.advanceCare();assert.equal(demo.state.pets[0].health,51);x.setTime(3600000);demo.advanceCare();assert.equal(demo.state.pets[0].health,56);const before=structuredClone(demo.state);demo.advanceCare();assert.deepEqual(demo.state,before);
x.setTime(4200000);x.setFail(true);assert.throws(()=>demo.advanceCare(),/quota/);assert.deepEqual(demo.state,before);x.setFail(false);demo.advanceCare();assert.equal(demo.state.pets[0].health,57);
const busy=fixture();busy.setTime(600000);busy.demo.advanceCare({busyIds:[busy.p.id]});assert.equal(busy.demo.state.pets[0].health,50);assert.equal(busy.demo.state.pets[0].energy,50);busy.setTime(1200000);busy.demo.advanceCare();assert.equal(busy.demo.state.pets[0].health,51);
const stored=fixture();const other=stored.demo.add(2);stored.demo.setActive([other.id]);stored.setTime(3600000);stored.demo.advanceCare();assert.equal(stored.demo.state.pets[0].health,50);assert.equal(stored.demo.state.pets[0].energy,60);
console.log(`PASS:${native.length} C/Web scene rest cases, saved partial interval, no repeat, busy exclusion, warehouse energy-only and atomic rollback/retry`);
