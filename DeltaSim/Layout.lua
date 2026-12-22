-- Pure view descriptions. Both WoW and the offline renderer consume these same commands.
local S,db=DeltaSim,DeltaSimCatalog
local qcolor={[1]="F0F7FF",[2]="7BDFA0",[3]="79B9FF",[4]="D7A4FF",[5]="FFAC5D"}
local out={}
local function add(k,x,y,w,h,t)
 t=t or {};t.k=k;t.x=x;t.y=y;t.w=w;t.h=h;out[#out+1]=t;return t
end
local function art(asset,x,y,w,h,color) return add("art",x,y,w,h,{asset=asset,color=color}) end
local function hit(x,y,w,h,fn,tip,item,slot,spell) return add("hit",x,y,w,h,{fn=fn,tip=tip,item=item,slot=slot,spell=spell}) end
local function icon(x,y,size,i,spell,dim)
 local id=i and i.id
 local fallback=i and i.icon or (id and db.consumes[id] and db.consumes[id].icon) or (spell and DeltaSimSpellIcons[spell])
 return add("icon",x,y,size,size,{item=id,icon=fallback,spell=spell,dim=dim})
end
local kit={add=add,hit=hit,icon=icon,art=art,qcolor=qcolor}
-- Collect the drawing commands of another window with the same primitives.
function S.compose(draw)
 local previous=out
 out={}
 local ok,err=pcall(draw,kit)
 local result=out
 out=previous
 if not ok then error(err,0) end
 return result
end
-- Cut at n characters, never inside an accent.
function S.shorten(text,n)
 local i=0
 for pos in text:gmatch("()[%z\1-\127\194-\244]") do i=i+1;if i>n then return text:sub(1,pos-1).."…" end end
 return text
end
-- The main window. recovering draws its frame alone, after a page that failed.
function S.layout(recovering)
 S.wheel=nil
 return S.compose(function(ui)
  local v=S.essentialModel(recovering)
  if v then
   local X,Y=S.essentialView(ui,v)
   if S.tour.step and not recovering then S.tour.draw(ui,out,X,Y,S.dock.active()) end
  end
 end)
end
