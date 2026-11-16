#pragma once
#include "lvgl.h"

/* Presentation only, driven by the existing UI clock. No images or timers. */
void pp_transition_tree(lv_obj_t *parent, int direction, bool stagger);
void pp_transition_object(lv_obj_t *obj);
void pp_transition_tick(void);
void pp_transition_finish(void);
bool pp_transition_active(void);
