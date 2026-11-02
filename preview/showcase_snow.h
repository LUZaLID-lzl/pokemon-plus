/* Snow film fixture. Compiled only by tools/capture_snow_showcase.py into an
 * isolated host executable; the normal preview and firmware do not include it. */
static bool snow_release;
static void showcase_setup(const char *kind,unsigned *page) {
  if(!strcmp(kind,"training")) {
    for(unsigned n=0;n<game.count;n++)game.growth[n].level=44;
    return;
  }
  if(!strcmp(kind,"fishing"))return;
  gym_fixture();game.count=3;game.coins=1250;game.scene=5;
  game.scenes=(1u<<PP_SCENES)-1u;
  memset(game.inventory,0,sizeof(game.inventory));
  for(unsigned i=0;i<3;i++) {
    game.pets[i].species=i+1;game.growth[i]=(pp_growth){.level=12};
    game.pets[i].food=85;game.pets[i].clean=90;game.pets[i].mood=90;
    game.pets[i].health=100;game.pets[i].energy=95;game.pets[i].sleeping=0;
  }
  game.evolution_declined=0;
  game.inventory[0]=2;game.inventory[1]=1;game.inventory[3]=1;
  if(!strcmp(kind,"care")){game.pets[0].food=20;*page=2;}
  else if(!strcmp(kind,"egg")){game.inventory[5]=1;*page=2;}
  else if(!strcmp(kind,"scenes")){game.scene=0;*page=9;}
  else if(!strcmp(kind,"shop"))*page=3;
  else *page=0;
  pp_ui_scene_fx_preview(true);pp_ui_scene_fx_enabled(true);
  assert(pp_valid(&game));
}
static void showcase_step(const char *kind,unsigned i,lv_indev_t *input) {
  if(!strcmp(kind,"shop")) {
    if(i==18)tap(input,100,112,40);
    if(i==46)tap(input,180,180,40);
  }else if(!strcmp(kind,"care")) {
    if(i==18){tap_bag_item(input,0,40);assert(pp_ui_page()==0&&game.drop_active);}
  }else if(!strcmp(kind,"egg")) {
    if(i==18){tap_bag_item(input,5,40);assert(pp_ui_page()==0&&game.egg_end);}
    if(i==70){assert(pp_shake(&game)==PP_OK);pp_ui_refresh();}
  }else if(!strcmp(kind,"scenes")) {
    if(i==20||i==38||i==56||i==74||i==92)tap(input,320,180,40);
    if(i==112){assert(pp_ui_scene_selected()==5);tap(input,180,278,40);assert(game.scene==5&&pp_ui_page()==0);}
  }else if(!strcmp(kind,"fishing")) {
    if(snow_release){pressed=false;lv_indev_read(input);snow_release=false;}
    pp_fishing f=pp_fishing_view_probe();
    if(i==18||(f.phase==PP_FISH_REEL&&f.needle+3>=f.target&&f.needle<=f.target)) {
      point=(lv_point_t){180,276};pressed=true;lv_indev_read(input);snow_release=true;
    }
  }
  pp_ui_clock("10:08");
  unsigned mode=!strcmp(kind,"fishing")?pp_fishing_view_probe().phase:
                !strcmp(kind,"training")?pp_training_view_mode():pp_ui_page();
  printf("FILM_FRAME {\"i\":%u,\"mode\":%u,\"scene\":%u,\"coins\":%lu,\"drop\":%u,\"food\":%u,\"caught\":%u}\n",
    i,mode,game.scene,(unsigned long)game.coins,game.drop_active,
    game.pets[0].food,!strcmp(kind,"fishing")?pp_fishing_view_probe().caught:0);
}
