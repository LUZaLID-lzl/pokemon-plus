/* Real LVGL timing, pointer navigation and deletion during active entrances. */
static lv_obj_t *transition_tile(unsigned index) {
  unsigned found=0;
  for(unsigned i=0;i<lv_obj_get_child_count(lv_screen_active());i++) {
    lv_obj_t *obj=lv_obj_get_child(lv_screen_active(),i);
    if(lv_obj_check_type(obj,&lv_button_class) && lv_obj_get_width(obj)==64 &&
       lv_obj_get_height(obj)==64 && found++==index)return obj;
  }
  return NULL;
}
static void transition_capture(const char *folder,const char *name) {
  if(!folder)return;
  char path[640];snprintf(path,sizeof(path),"%s/%s.ppm",folder,name);screenshot(path);
}
static void transition_smoke_run(const char *folder) {
  lv_indev_t *in=lv_indev_create();lv_indev_set_type(in,LV_INDEV_TYPE_POINTER);lv_indev_set_read_cb(in,pointer);
  pp_ui_open(0);pump(600);pp_ui_open(1);
  if(pp_ui_app_page()){tap(in,40,180,80);pump(600);pp_ui_open(0);pp_ui_open(1);}
  uint32_t checksum=pp_checksum(&game),rng=game.rng,reads=pp_image_probe().file_reads;
  lv_obj_t *first=transition_tile(0),*last=transition_tile(8);assert(first&&last);
  assert(pp_transition_active() && lv_obj_get_style_opa(first,0)==0 && lv_obj_get_style_translate_y(first,0)==18);
  transition_capture(folder,"apps-000");
  pump(140);
  assert(lv_obj_get_style_opa(first,0)>lv_obj_get_style_opa(last,0));
  assert(lv_obj_get_style_translate_y(first,0)<lv_obj_get_style_translate_y(last,0));
  transition_capture(folder,"apps-140");pump(120);transition_capture(folder,"apps-260");
  pump(340);assert(!pp_transition_active());
  assert(lv_obj_get_style_opa(first,0)==255 && !lv_obj_get_style_translate_y(last,0));
  transition_capture(folder,"apps-600");check_safe_buttons(lv_screen_active());
  assert(pp_checksum(&game)==checksum && game.rng==rng && pp_image_probe().file_reads==reads);
  pp_ui_open(1);assert(!pp_transition_active());
  game.revision++;pp_ui_refresh();pump(200);assert(!pp_transition_active());game.revision--;pp_ui_refresh();pump(200);
  tap(in,320,180,80);first=transition_tile(0);assert(pp_ui_app_page()==1 && pp_transition_active());
  assert(lv_obj_get_style_translate_x(first,0)>0);pump(600);
  tap(in,40,180,80);first=transition_tile(0);assert(lv_obj_get_style_translate_x(first,0)<0);
  /* Rebuild many kinds of page before any one animation can finish. */
  const unsigned pages[]={16,2,9,11,15,8,4,24,14,1};
  for(unsigned round=0;round<4;round++)for(unsigned i=0;i<sizeof(pages)/sizeof(pages[0]);i++) {
    pp_ui_open(pages[i]);pump(30);
  }
  pump(600);assert(!pp_transition_active());
  assert(pp_checksum(&game)==checksum && game.rng==rng);
  pp_ui_open(9);assert(pp_transition_active());pp_ui_screen(false);
  assert(!pp_transition_active());pump(2000);pp_ui_screen(true);assert(!pp_transition_active());
  for(unsigned scene=0;scene<PP_SCENES;scene++) {
    game.scene=scene;game.scenes|=1u<<scene;pp_ui_open(0);
    unsigned frame_reads=pp_image_probe().file_reads;uint32_t frame_checksum=pp_checksum(&game);pump(600);
    assert(pp_image_probe().file_reads==frame_reads && pp_checksum(&game)==frame_checksum);
    assert(!pp_transition_active());check_safe_buttons(lv_screen_active());
  }
  /* A partially transparent widget must return to its original opacity. */
  lv_obj_t *sample=lv_obj_create(lv_screen_active());lv_obj_set_style_opa(sample,93,0);
  lv_obj_set_style_translate_y(sample,3,0);pp_transition_object(sample);pump(100);
  assert(lv_obj_get_style_opa(sample,0)<93);pp_transition_finish();
  assert(lv_obj_get_style_opa(sample,0)==93 && lv_obj_get_style_translate_y(sample,0)==3);
  pp_transition_object(sample);lv_obj_delete(sample);pump(600);assert(!pp_transition_active());
  /* Scene switching above is fixture-only; no gameplay or asset reads in frames. */
  assert(game.rng==rng);
  printf("PASS: transitions: stagger, directional paging, refresh stability, 40 interrupted pages, 13 scenes, screen off, opacity restoration, deleted targets; initial checksum %u\n",checksum);
  if(folder) {
    pp_ui_open(0);pp_ui_open(1);
    for(unsigned i=0;i<24;i++){char name[40];snprintf(name,sizeof(name),"app-frame-%03u",i);transition_capture(folder,name);pump(33);}
  }
  lv_indev_delete(in);
}
