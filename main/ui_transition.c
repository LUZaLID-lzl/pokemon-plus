#include "ui_transition.h"
#include <stdint.h>

enum { CAPACITY=128, DURATION=300 };
typedef struct {
  lv_obj_t *obj;
  uint32_t start;
  int x,y,dx,dy;
  lv_opa_t opacity;
} entry;
static entry entries[CAPACITY];

static void deleted(lv_event_t *e) {
  entry *p=lv_event_get_user_data(e);
  if(lv_event_get_target(e)==p->obj)p->obj=NULL;
}
static void restore(entry *p) {
  lv_obj_set_style_translate_x(p->obj,p->x,0);
  lv_obj_set_style_translate_y(p->obj,p->y,0);
  lv_obj_set_style_opa(p->obj,p->opacity,0);
  lv_obj_remove_event_cb_with_user_data(p->obj,deleted,p);
  p->obj=NULL;
}
void pp_transition_finish(void) {
  for(unsigned i=0;i<CAPACITY;i++)if(entries[i].obj)restore(&entries[i]);
}
bool pp_transition_active(void) {
  for(unsigned i=0;i<CAPACITY;i++)if(entries[i].obj)return true;
  return false;
}
void pp_transition_tick(void) {
  uint32_t now=lv_tick_get();
  for(unsigned i=0;i<CAPACITY;i++) {
    entry *p=&entries[i];if(!p->obj)continue;
    int32_t age=(int32_t)(now-p->start);
    if(age>=DURATION){restore(p);continue;}
    /* Cubic ease-out; integer progress preserves crisp native pixel artwork. */
    unsigned left=age<=0?256:(DURATION-(unsigned)age)*256/DURATION;
    unsigned remaining=left*left*left/65536;
    lv_obj_set_style_translate_x(p->obj,p->x+p->dx*(int)remaining/256,0);
    lv_obj_set_style_translate_y(p->obj,p->y+p->dy*(int)remaining/256,0);
    lv_obj_set_style_opa(p->obj,p->opacity*(256-remaining)/256,0);
  }
}
static void enter(lv_obj_t *obj,unsigned delay,int dx,int dy) {
  for(unsigned i=0;i<CAPACITY;i++)if(!entries[i].obj) {
    entry *p=&entries[i];
    *p=(entry){.obj=obj,.start=lv_tick_get()+delay,.dx=dx,.dy=dy,
      .x=lv_obj_get_style_translate_x(obj,0),.y=lv_obj_get_style_translate_y(obj,0),
      .opacity=lv_obj_get_style_opa(obj,0)};
    lv_obj_add_event_cb(obj,deleted,LV_EVENT_DELETE,p);
    lv_obj_set_style_translate_x(obj,p->x+dx,0);
    lv_obj_set_style_translate_y(obj,p->y+dy,0);
    lv_obj_set_style_opa(obj,0,0);
    return;
  }
}
void pp_transition_object(lv_obj_t *obj) {enter(obj,0,0,12);}
static bool safe(lv_obj_t *obj,int dx,int dy) {
  if(lv_obj_has_flag(obj,LV_OBJ_FLAG_HIDDEN))return true;
  if(lv_obj_check_type(obj,&lv_button_class)) {
    lv_area_t a;lv_obj_get_coords(obj,&a);
    const int x[]={a.x1+dx-180,a.x2+dx-180},y[]={a.y1+dy-180,a.y2+dy-180};
    for(unsigned i=0;i<2;i++)for(unsigned j=0;j<2;j++)if(x[i]*x[i]+y[j]*y[j]>168*168)return false;
  }
  for(unsigned i=0;i<lv_obj_get_child_count(obj);i++)if(!safe(lv_obj_get_child(obj,i),dx,dy))return false;
  return true;
}
static void walk(lv_obj_t *parent,int direction,bool stagger,unsigned *ordinal) {
  for(unsigned i=0;i<lv_obj_get_child_count(parent);i++) {
    lv_obj_t *obj=lv_obj_get_child(parent,i);
    if(lv_obj_has_flag(obj,LV_OBJ_FLAG_HIDDEN))continue;
    int w=lv_obj_get_width(obj),h=lv_obj_get_height(obj);
    if(w>=340 && h<=180 && lv_obj_get_child_count(obj)==1 &&
       lv_obj_check_type(lv_obj_get_child(obj,0),&lv_image_class)) {
      enter(obj,28,direction*18,direction?0:12);continue;
    }
    if(w>=340 && lv_obj_get_child_count(obj)) {walk(obj,direction,stagger,ordinal);continue;}
    lv_area_t a;lv_obj_get_coords(obj,&a);
    /* Backgrounds stay anchored. Decorative pixel strokes follow their card. */
    if(w>=340 || h>=320 || w<8 || h<8)continue;
    bool dock=a.y1>=240 || (w==44 && h==44);
    unsigned delay=0;
    if(!dock && a.y1>=65) {
      delay=stagger?(*ordinal)++*28:(unsigned)(a.y1-65)/2;
      if(delay>196)delay=196;
    }
    int dx=dock?0:direction*18,dy=dock?0:direction?0:a.y1<65?6:18;
    /* Edge cards travel only as far as the physical circular safe area permits. */
    while((dx || dy) && !safe(obj,dx,dy)) {
      if(dx)dx+=dx>0?-1:1;
      if(dy)dy+=dy>0?-1:1;
    }
    enter(obj,delay,dx,dy);
  }
}
void pp_transition_tree(lv_obj_t *parent,int direction,bool stagger) {
  /* Replaced pages may delete children while a prior entrance is in flight. */
  pp_transition_finish();
  lv_obj_update_layout(parent);
  unsigned ordinal=0;walk(parent,direction,stagger,&ordinal);
}
