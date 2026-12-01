#include "game.h"
#include <assert.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static pp_game fresh(unsigned seed,unsigned scene,unsigned level) {
  pp_game g;pp_init(&g,seed);assert(pp_choose_starter(&g,1)==PP_OK);
  g.scene=scene;g.scenes|=1u<<scene;g.growth[0].level=level;return g;
}
static unsigned dex(unsigned national) {
  for(unsigned d=0;d<PP_DEX_COUNT;d++)if(pp_pokedex[d].national_id==national)return d;
  assert(0);return 0;
}
static unsigned ceiling(unsigned d) {
  const pp_dex_entry *form=&pp_pokedex[d];
  for(unsigned i=0;i<PP_EVOLUTIONS;i++) {
    const pp_evolution_template *step=&pp_evolutions[i];
    if(step->species==form->species && step->from_stage==form->stage && step->level)return step->level;
  }
  return PP_MAX_LEVEL;
}
static void pending(pp_game *g,unsigned national,bool alert) {
  g->wild=(pp_wild_state){.phase=PP_WILD_PENDING,.dex=dex(national),.level=60,
    .scene=g->scene,.next_at=alert?PP_WILD_STEP_MARK:0,.escape_at=UINT64_MAX};
  g->wild_queue=1;g->wild_visible_left=180;assert(pp_valid(g));
}
static void roundtrip(pp_game *g) {
  unsigned bytes=pp_save_size(g);void *data=malloc(bytes);assert(data);
  assert(pp_save_write(g,data,bytes,123));pp_game loaded={0};int64_t wall=0;
  assert(pp_save_read(&loaded,data,bytes,&wall)&&wall==123);
  assert(pp_checksum(g)==pp_checksum(&loaded));pp_dispose(g);*g=loaded;free(data);
}
int main(int argc,char **argv) {
  bool samples=argc==2&&!strcmp(argv[1],"--caps"),seen[PP_DEX_COUNT]={0};
  /* Every ordinary form, including item evolutions and final forms. Old
   * pending saves remain readable and normalize before the first battle. */
  for(unsigned d=0;d<PP_DEX_COUNT;d++) {
    if(pp_is_legendary(pp_pokedex[d].national_id))continue;
    pp_game g=fresh(1,0,60);pending(&g,pp_pokedex[d].national_id,true);
    roundtrip(&g);unsigned rng=g.rng,revision=g.revision;
    pp_wild_scene(&g,true);assert(g.wild.level==ceiling(d));
    assert(g.wild.dex==d&&g.rng==rng&&g.wild_visible_left==180&&g.wild_queue==1);
    assert(g.revision==revision+(ceiling(d)<60));
    revision=g.revision;pp_wild_scene(&g,true);assert(g.revision==revision);
    roundtrip(&g);assert(g.wild.level==ceiling(d));
    if(samples)printf("%u %u\n",pp_pokedex[d].national_id,g.wild.level);
    pp_dispose(&g);
  }
  if(samples)return 0;
  const unsigned levels[]={1,7,10,16,18,30,32,36,55,60};unsigned encounters=0;
  for(unsigned scene=0;scene<12;scene++)for(unsigned l=0;l<sizeof(levels)/sizeof(*levels);l++)
    for(unsigned seed=1;seed<=128;seed++) {
      pp_game g=fresh(seed,scene,levels[l]);g.wild_queue=1;pp_wild_scene(&g,true);
      assert(g.wild.phase==PP_WILD_PENDING&&pp_valid(&g));
      unsigned d=g.wild.dex;assert(g.wild.level<=levels[l]&&g.wild.level<=ceiling(d));
      assert(pp_habitat_has(scene,pp_pokedex[d].species));
      if(levels[l]==60)seen[d]=true;
      pp_dispose(&g);encounters++;
    }
  for(unsigned d=0;d<PP_DEX_COUNT;d++)if(!pp_is_legendary(pp_pokedex[d].national_id))assert(seen[d]);
  /* Equality is allowed: the cap is the evolution level, not level minus one. */
  const unsigned forms[]={4,5,6,10,11,12,25,26,63,64,65,133,134,135,136,147,148,149};
  const unsigned expected[]={16,36,60,7,10,60,60,60,16,60,60,60,60,60,60,30,55,60};
  for(unsigned i=0;i<sizeof(forms)/sizeof(*forms);i++) {
    pp_game g=fresh(1,0,60);pending(&g,forms[i],true);
    assert(pp_wild_reveal(&g)==PP_OK&&g.wild.level==expected[i]);pp_dispose(&g);
  }
  /* An already opened legacy encounter is capped at start; capture and save
   * retain both the displayed level and the exact original form. */
  pp_game g=fresh(2,4,60);pending(&g,4,false);unsigned rng=g.rng;
  g.pets[0].sleeping=1;unsigned checksum=pp_checksum(&g);
  assert(pp_wild_start(&g,0)==PP_NOT_READY&&pp_checksum(&g)==checksum);
  g.pets[0].sleeping=0;assert(pp_wild_start(&g,0)==PP_OK);
  assert(g.wild.level==16&&g.enemy_max_hp==56+5*16&&g.rng==rng);
  g.enemy_hp=1;pp_tick(&g,3,0);assert(g.wild.phase==PP_WILD_WON);
  g.balls=1;assert(pp_wild_capture(&g)==PP_OK&&g.count==2);
  assert(g.growth[1].level==16&&!g.growth[1].stage&&pp_art_id(&g,1)==2);
  roundtrip(&g);assert(g.growth[1].level==16&&g.wild.level==16);pp_dispose(&g);
  /* Never rewrite the levels/HP of a battle that was already running. */
  g=fresh(3,0,60);pending(&g,4,false);assert(pp_wild_start(&g,0)==PP_OK);
  g.wild.level=60;g.enemy_hp=g.enemy_max_hp=356;checksum=pp_checksum(&g);
  assert(pp_valid(&g));pp_wild_scene(&g,true);assert(pp_checksum(&g)==checksum);pp_dispose(&g);
  printf("PASS: %u natural encounters, every ordinary form cap, item/final exceptions, legacy pending saves, exact capture, and active battle preservation\n",encounters);
}
