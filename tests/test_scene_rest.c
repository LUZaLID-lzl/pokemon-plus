#include "training.h"
#include <assert.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
static void init(pp_game *g,unsigned value,unsigned energy){
 pp_init(g,42);assert(pp_choose_starter(g,1)==PP_OK);
 g->pets[0].food=g->pets[0].clean=g->pets[0].health=g->pets[0].mood=value;g->pets[0].energy=energy;g->pets[0].sleeping=energy<20;
}
static void stats(const pp_pet *p,unsigned n){assert(p->food==n&&p->clean==n&&p->health==n&&p->mood==n);}
static void reload(pp_game *g){unsigned size=pp_save_size(g);void *data=malloc(size);assert(data&&pp_save_write(g,data,size,123));pp_game copy={0};assert(pp_save_read(&copy,data,size,NULL));free(data);pp_dispose(g);*g=copy;}
int main(int argc,char **argv){
 if(argc>1&&!strcmp(argv[1],"--trace")){
  unsigned values[]={0,50,99,100},energies[]={10,50,99},spans[]={0,1,599,600,601,3599,3600,28800,28801,86400};
  for(unsigned a=0;a<4;a++)for(unsigned b=0;b<3;b++)for(unsigned c=0;c<10;c++){
   pp_game g={0};init(&g,values[a],energies[b]);pp_tick(&g,spans[c],0);pp_pet *p=&g.pets[0];
   printf("[%u,%u,%u,[%u,%u,%u,%u,%u,%u,%u]]\n",values[a],energies[b],spans[c],p->food,p->clean,p->health,p->mood,p->energy,p->sleeping,g.pet_balance[0].energy_fraction);pp_dispose(&g);
  }
  return 0;
 }
 pp_game g={0};init(&g,50,50);uint32_t rng=g.rng,coins=g.coins;pp_tick(&g,599,0);stats(&g.pets[0],50);reload(&g);assert(g.care_remainder==599);pp_tick(&g,1,0);stats(&g.pets[0],51);assert(g.rng==rng&&g.coins==coins);pp_tick(&g,3000,0);stats(&g.pets[0],56);assert(g.pets[0].energy==60);uint32_t checksum=pp_checksum(&g);pp_tick(&g,0,0);assert(pp_checksum(&g)==checksum);pp_dispose(&g);
 for(unsigned value=99;value<=100;value++){init(&g,value,99);pp_tick(&g,3600,0);stats(&g.pets[0],100);assert(g.pets[0].energy==100);pp_dispose(&g);}
 init(&g,50,50);pp_tick(&g,86400,0);stats(&g.pets[0],98);assert(g.pets[0].energy==100);pp_dispose(&g);
 pp_pet expected;pp_pet_balance balance;for(unsigned varied=0;varied<2;varied++){
  init(&g,20,10);if(!varied)pp_tick(&g,28800,0);else for(unsigned n=0;n<28800;n++){pp_tick(&g,1,0);if(n==599||n==7199)reload(&g);}
  stats(&g.pets[0],68);if(!varied){expected=g.pets[0];balance=g.pet_balance[0];}else{assert(!memcmp(&g.pets[0],&expected,sizeof(expected)));assert(!memcmp(&g.pet_balance[0],&balance,sizeof(balance)));}pp_dispose(&g);
 }
 init(&g,50,50);g.pets[1]=g.pets[0];g.growth[1]=g.growth[0];g.identity[1]=g.identity[0];g.count=2;assert(pp_reserve_pet(&g,1)==PP_OK);pp_tick(&g,3600,0);pp_stored_pet stored;assert(pp_warehouse_get(&g,0,&stored));stats(&stored.pet,50);assert(stored.pet.energy==60);pp_dispose(&g);
 init(&g,50,50);pp_training t;pp_training_init(&t,123);unsigned pick=0;assert(pp_training_job_start(&t,&g,0,&pick,1)==PP_OK);pp_tick(&g,600,0);stats(&g.pets[0],50);assert(g.pets[0].energy==50);pp_training_close(&t);pp_dispose(&g);
 init(&g,50,50);g.pets[1]=g.pets[0];g.growth[1]=g.growth[0];g.identity[1]=g.identity[0];g.count=2;assert(pp_travel(&g,0)==PP_OK);pp_pet before=g.pets[0];pp_tick(&g,600,0);assert(g.pets[0].health==before.health&&g.pets[0].food==before.food&&g.pets[0].energy==before.energy);pp_dispose(&g);
 init(&g,50,50);for(unsigned i=1;i<4;i++){g.pets[i]=g.pets[0];g.growth[i]=g.growth[0];g.identity[i]=g.identity[0];}g.count=4;unsigned team[]={2,0,1};assert(pp_gym_start(&g,team)==PP_OK);pp_tick(&g,600,0);for(unsigned i=0;i<3;i++)assert(g.pets[i].health==50);stats(&g.pets[3],51);pp_dispose(&g);
 puts("PASS: scene rest10min boundary/reload, six points/hour, saturation,8h offline cap, per-second parity/sleep, warehouse energy-only, real training/travel/gym team exclusion, no coins/XP/RNG rewards");
}
