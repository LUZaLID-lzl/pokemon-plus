#pragma once
#include <stdbool.h>
/* A missing direction has no control and cannot wrap to the opposite end. */
static inline bool pp_page_can_move(unsigned page,unsigned pages,bool next) {
  return pages>1 && page<pages && (next?page<pages-1:page>0);
}
static inline unsigned pp_page_move(unsigned page,unsigned pages,bool next) {
  if(!pages)return 0;
  if(page>=pages)page=pages-1;
  return pp_page_can_move(page,pages,next)?(next?page+1:page-1):page;
}
