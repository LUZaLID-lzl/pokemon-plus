// Shared bounded paging for visible arrows and their hit targets.
export const pageCanMove=(page,pages,next)=>pages>1&&page>=0&&page<pages&&(next?page<pages-1:page>0);
export function pageMove(page,pages,next){
 if(pages<1)return 0;
 page=Math.max(0,Math.min(page,pages-1));
 return pageCanMove(page,pages,next)?page+(next?1:-1):page;
}
