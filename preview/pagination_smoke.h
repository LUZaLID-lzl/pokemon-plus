/* Actual LVGL controls, including absent edge hit targets and all interior pages. */
static unsigned pagination_arrows(lv_obj_t *parent) {
  unsigned mask=0;
  for(unsigned i=0;i<lv_obj_get_child_count(parent);i++) {
    lv_obj_t *obj=lv_obj_get_child(parent,i);lv_area_t a;lv_obj_get_coords(obj,&a);
    if(lv_obj_is_visible(obj)&&lv_obj_has_flag(obj,LV_OBJ_FLAG_CLICKABLE)&&
       lv_obj_get_width(obj)==44&&lv_obj_get_height(obj)==44&&a.y1==158) {
      if(a.x1==18)mask|=1;
      if(a.x1==298)mask|=2;
    }
    mask|=pagination_arrows(obj);
  }
  return mask;
}
static void pagination_check(unsigned index,unsigned total) {
  lv_obj_update_layout(lv_screen_active());
  unsigned expected=(index?1:0)|(index+1<total?2:0);
  if(pagination_arrows(lv_screen_active())!=expected)
    fprintf(stderr,"paging page %u/%u: mask %u expected %u\n",index+1,total,pagination_arrows(lv_screen_active()),expected);
  assert(pagination_arrows(lv_screen_active())==expected);
  check_safe_buttons(lv_screen_active());
}
static void pagination_walk(lv_indev_t *in,unsigned total,const char *name,const char *folder) {
  uint32_t checksum=pp_checksum(&game);unsigned page=pp_ui_page();pump(100);
  pagination_check(0,total);tap(in,40,180,80);pagination_check(0,total);
  if(folder){char path[640];snprintf(path,sizeof(path),"%s/%s-first.ppm",folder,name);screenshot(path);}
  for(unsigned i=1;i<total;i++){tap(in,320,180,80);pagination_check(i,total);}
  tap(in,320,180,80);pagination_check(total-1,total);
  if(folder){char path[640];snprintf(path,sizeof(path),"%s/%s-last.ppm",folder,name);screenshot(path);}
  for(unsigned i=total-1;i>0;i--){tap(in,40,180,80);pagination_check(i-1,total);}
  assert(pp_ui_page()==page&&pp_checksum(&game)==checksum);
  printf("PASS: %s: %u pages, both directions, absent edge hit targets, safe bounds, unchanged game\n",name,total);
}
static void pagination_smoke_run(const char *folder) {
  lv_indev_t *in=lv_indev_create();lv_indev_set_type(in,LV_INDEV_TYPE_POINTER);lv_indev_set_read_cb(in,pointer);
  pp_ui_open(1);if(pp_ui_app_page())tap(in,40,180,80);pagination_walk(in,2,"apps",folder);
  pp_ui_open(9);pagination_walk(in,PP_SCENES,"scenes",folder);
  pp_ui_open(1);tap_app(in,2);pagination_walk(in,PP_GYM_COUNT,"gyms",folder);
  pp_ui_open(15);pagination_walk(in,(PP_DEX_COUNT+9)/10,"pokedex",folder);
  pp_ui_open(8);pagination_walk(in,(PP_COLLECTION+63)/64,"collection",folder);
  tap(in,274,92,80);pagination_walk(in,1,"collection-special",folder);
  pp_ui_open(16);pagination_walk(in,1,"warehouse-single",folder);
  game.coins=100000;
  while(game.count+pp_warehouse_count(&game)<22)assert(pp_test_hatch(&game)==PP_OK);
  pp_ui_open(16);pagination_walk(in,3,"warehouse",folder);
  /* Five companions fit on one page; reserves cannot be selected for training. */
  pp_ui_open(33);pagination_walk(in,PP_TRAINING_SCENES,"training-scenes",folder);
  tap(in,180,276,80);assert(pp_training_view_mode()==1);pagination_walk(in,1,"training-party",folder);
  pp_ui_open(31);tap(in,320,158,80);assert(pp_fishing_view_mode()==1);
  pagination_walk(in,(pp_warehouse_count(&game)+5)/6,"fishing-party",folder);
  tap(in,180,312,80);tap(in,320,202,80);assert(pp_fishing_view_mode()==2);
  pagination_walk(in,(PP_FISH_COUNT+5)/6,"fish-dex",folder);
  pp_ui_open(2);pagination_walk(in,1,"bag-single",folder);
  for(unsigned i=0;i<PP_SHOP_ITEMS;i++)if(pp_item_enabled(i))assert(pp_buy(&game,i)==PP_OK);
  for(unsigned i=0;i<PP_LEGEND_COUNT;i++)game.legend.eggs[i]=1;
  pp_ui_open(2);pagination_walk(in,2,"bag",folder);
  /* Inventory shrinking from the last page must not leave stale arrows. */
  tap(in,320,180,80);memset(game.legend.eggs,0,sizeof(game.legend.eggs));pp_ui_open(2);pagination_check(0,1);
  puts("PASS: pagination inventory shrink and single-page controls");lv_indev_delete(in);
}
