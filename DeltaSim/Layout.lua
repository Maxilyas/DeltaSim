-- Pure view descriptions. Both WoW and the offline renderer consume these same commands.
local S,db=DeltaSim,DeltaSimCatalog
local qcolor={[1]="F0F7FF",[2]="7BDFA0",[3]="79B9FF",[4]="D7A4FF",[5]="FFAC5D"}
local out={}
-- A page is hundreds of commands, drawn four times a second while a search runs. The tables of a drawing that is on screen serve for
-- the next one, by kind: a table keeps the places of its fields. out: how many of a kind left since then.
local spare,blank={},nil
local function command(k)
 local pile=spare[k]
 if not pile then pile={n=0,out=0};spare[k]=pile end
 pile.out=pile.out+1
 local n=pile.n
 if n==0 then return {} end
 local t=pile[n]
 pile[n],pile.n=nil,n-1
 return t
end
S.command=command
-- Called once each command of the list has its region (Widgets.lua): nothing reads them after that.
function S.recycle(list)
 for i=#list,1,-1 do
  local t=list[i]
  local pile=spare[t.k]
  if pile and pile.out>0 then
   for name in pairs(t) do t[name]=nil end
   pile.out,pile.n=pile.out-1,pile.n+1
   pile[pile.n]=t
  end
  list[i]=nil
 end
 for _,pile in pairs(spare) do pile.out=0 end
 blank=list
end
-- A closed window keeps none.
function S.unload() spare,blank={},nil end
local function add(k,x,y,w,h,t)
 t=t or {};t.k=k;t.x=x;t.y=y;t.w=w;t.h=h;out[#out+1]=t;return t
end
local function art(asset,x,y,w,h,color) return add("art",x,y,w,h,{asset=asset,color=color}) end
local function hit(x,y,w,h,fn,tip,item,slot,spell)
 local t=command("hit")
 t.fn,t.tip,t.item,t.slot,t.spell=fn,tip,item,slot,spell
 return add("hit",x,y,w,h,t)
end
local function icon(x,y,size,i,spell,dim)
 local id=i and i.id
 local t=command("icon")
 t.item,t.spell,t.dim=id,spell,dim
 t.icon=i and i.icon or (id and db.consumes[id] and db.consumes[id].icon) or (spell and DeltaSimSpellIcons[spell])
 return add("icon",x,y,size,size,t)
end
local kit={add=add,hit=hit,icon=icon,art=art,qcolor=qcolor}
-- Collect the drawing commands of another window with the same primitives.
function S.compose(draw)
 local previous=out
 out,blank=blank or {},nil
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
 S.native.unroll()
 return S.compose(function(ui)
  local v=S.essentialModel(recovering)
  if v then
   local X,Y=S.essentialView(ui,v)
   if S.tour.step and not recovering then S.tour.draw(ui,out,X,Y) end
  end
 end)
end
