import assert from 'node:assert/strict';
import {execFileSync} from 'node:child_process';
import {fileURLToPath} from 'node:url';
import fs from 'node:fs';
import {createTraining} from '../web/training.mjs';
import {trainingReward,balance} from '../web/balance-rules.mjs';
assert.equal(balance.training.xpMultiplier,2);
const cases=[
 [20,20,50,50,0],[20,20,90,90,0],[20,20,30,30,0],
 [20,9,50,50,0],[20,11,50,50,0],[20,60,50,50,0],
 [59,60,50,50,1179],[60,60,50,50,0],[1,1,50,50,0],
 [1,4,50,50,0],[1,40,50,50,0],[1,40,90,90,0],[1,60,50,50,0],
 [20,15,50,50,0],[20,14,50,50,0],[20,10,50,50,0],[40,40,90,90,0],[60,40,90,90,0]
],rows=[];
for(const [c,[level,enemy,food,mood,xp]] of cases.entries())for(let count=1;count<=3;count++)for(let outcome=0;outcome<=count+1;outcome++){
 const win=outcome===count+1,defeated=win?count:outcome,party=[];let total=0;
 for(let p=0;p<count;p++){
  const old={level,xp,food,mood,health:90,clean:90,energy:100,xpFraction:350000+p*100000};
  const reward=trainingReward(old,level,enemy,defeated,count,win,!win);let after=level,progress=xp+reward.xp;
  while(after<60&&progress>=20*after){progress-=20*after;after++}
  party.push([after,after===60?0:progress,reward.changes.xpFraction,reward.changes.energy,reward.changes.health]);total+=reward.xp;
 }
 rows.push([c,count,Number(win),defeated,total,party]);
}
const manifest=JSON.parse(fs.readFileSync(new URL('../web/manifest.json',import.meta.url)));
for(let variant=0;variant<2;variant++)for(let loss=0;loss<2;loss++){
 const levels=[55,40,1],enemies=[[40,40,40],[31,35,40]][variant],micro=[[5720000,28600000,28600000],[4840000,24200000,24200000]][variant];
 const pets=levels.map((level,i)=>({id:String(i),art:1,level,xp:0,health:90,food:90,clean:90,mood:90,energy:100})),actual=[];
 const t=createTraining({manifest,getPets:()=>pets,grant:(ids,xp,changes)=>{const p=pets.find(p=>p.id===ids[0]);p.xp+=xp;while(p.level<60&&p.xp>=20*p.level){p.xp-=20*p.level;p.level++}Object.assign(p,changes);actual.push([xp,changes.xpFraction,p.level,p.xp])}});
 t.start(3,pets.map(p=>p.id));Object.assign(t.state,{phase:'result',win:!loss,claimed:false,foes:enemies.map((level,i)=>({level,hp:!loss||i<2?0:1}))});t.state.party.forEach(p=>p.hp=loss?0:1);
 assert(t.claim());actual.forEach(([xp,fraction],i)=>{const amount=loss?Math.floor(micro[i]*2/15):micro[i];assert.equal(xp,Math.floor(amount/1000000));assert.equal(fraction,amount%1000000)});
 rows.push(['mixed',variant,loss,t.state.xp,actual]);const before=structuredClone(pets);assert(t.claim());assert.deepEqual(pets,before);
}
const native=execFileSync(fileURLToPath(new URL('./build/test_training_xp',import.meta.url)),['--trace'],{encoding:'utf8'}).trim().split('\n').map(JSON.parse);
assert.deepEqual(rows,native);
console.log(`PASS: ${rows.length} training XP cases exactly match native claims, including post-level-up fractional cap and previously saved carry`);
