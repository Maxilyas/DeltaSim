-- « Combinaisons », beside the best outfit in the workshop: the pieces to tick on the left, the table of the outfits that they make on
-- the right (Combos.lua).
local S,M,db=DeltaSim,DeltaSimProfiles,DeltaSimCatalog
local F,T,B,W,D,C,L=S.native,S.text,S.bench,S.workshop,S.describe,S.combos,S.loot
local LEFT,LINE,ROW=330,36,42
local pair={[11]=12,[13]=14}
-- Asked by each drawing: counted again when something moved.
local stamp,ticked,count,ready,shown
local function moved()
 local now=(S.version or 0).."|"..#L.bags.."|"..(L.bankOpen and #L.bank or -1).."|"..tostring(C.turn)
 if stamp==now then return end
 stamp,ticked,shown=now,{},nil
 count,ready=C.count(),C.ready()
end
local function places(ui,x,y)
 for j,slot in ipairs(M.slots) do
  local id,f=S.live.gear[slot],C.family(slot)
  local px,py=x+(j-1)%9*34,y+math.floor((j-1)/9)*36
  local i=db.items[id]
  if C.slot==f then F.stretch(ui,"skin4","rim",px-2,py-2,35,35,F.gold) end
  if id then F.slot(ui,px,py,31,{id=id,icon=i and i.icon},i and ui.qcolor[i.q]) else F.empty(ui,px,py,31) end
  ticked[f]=ticked[f] or C.ticked(f)
  local mine=(S.live.gear[f] and 1 or 0)+(pair[f] and S.live.gear[pair[f]] and 1 or 0)
  -- How many are in the running here, once there is a choice.
  if f==slot and ticked[f]>math.max(1,mine) then
   ui.add("fill",px+15,py+17,16,14,{color="0A0908",alpha=.85})
   F.text(ui,px+13,py+15,20,18,ticked[f],F.gold,13,"CENTER")
  end
  ui.hit(px,py,33,34,function() C.slot,C.line,C.query=f,1,nil;shown=nil end,M.slotNames[slot].."\n"..T(S.many(ticked[f]) and "combo.tickeds" or "combo.ticked1",ticked[f]))
 end
end
local function list()
 if shown then return shown end
 if (C.query or "")~="" then shown=C.find(C.slot,C.query) else
  shown=C.owned(C.slot)
  -- What he wears first, then what is ticked, then the rest in the order of the bags.
  local at={};for j,o in ipairs(shown) do at[o]=(o.worn and 0 or C.on(C.slot,o.key) and 1000 or 2000)+j end
  table.sort(shown,function(a,b) return at[a]<at[b] end)
 end
 return shown
end
local function box(ui,x,y,on)
 F.stretch(ui,"skin4","rim",x,y,16,16,on and F.gold or "8A8172")
 if on then ui.add("edge",x+4,y+4,8,8,{color=F.gold}) end
end
local function left(ui,X,Y,h)
 local w=LEFT-28
 F.well(ui,X,Y,LEFT,h)
 local any=S.state.picks~=nil
 F.text(ui,X+14,Y+8,any and w-104 or w,24,F.fit(T("combo.title"),15,any and w-104 or w),F.gold,15)
 if any then F.button(ui,X+LEFT-110,Y+7,96,24,T("combo.clear"),function() C.clear();shown=nil end,"dark",T("combo.clearTip"),12) end
 places(ui,X+13,Y+40)
 F.input(ui,X+14,Y+116,w,28,"combo",C.query or "",function(text) C.query,C.line,shown=text,1,nil end,function(text) C.query,C.line,shown=text,1,nil end,T("combo.search"))
 local rows,fit=list(),5
 C.line=math.max(1,math.min(C.line,math.max(1,#rows-fit+1)))
 for j=0,fit-1 do
  local o=rows[C.line+j]
  if not o then break end
  local y=Y+150+j*LINE
  local on=C.on(C.slot,o.key)
  F.well(ui,X+14,y,w-8,LINE-3,on)
  box(ui,X+22,y+8,on)
  F.slot(ui,X+44,y+3,27,{id=o.id,icon=o.info.icon},ui.qcolor[o.info.q])
  local name=o.suffix and S.names.suffix and S.names.suffix(o.id,o.suffix) or D.name(o.id)
  F.text(ui,X+78,y+1,w-86,18,F.fit(name,13,w-88),ui.qcolor[o.info.q],13)
  F.text(ui,X+78,y+16,w-86,16,F.fit(o.worn and T("biome.worn") or o.origin or "",11,w-88),F.dim,11)
  ui.hit(X+14,y,w-8,LINE-3,function() C.toggle(C.slot,o.key);shown=(C.query or "")~="" and shown or nil end,name.."\n"..(o.worn and T("biome.worn") or o.origin or ""),o.id)
 end
 if #rows==0 then F.text(ui,X+24,Y+170,w-20,60,T((C.query or "")~="" and "slot.none" or "combo.empty"),F.dim,13,"CENTER",3) end
 F.scroll(ui,X+LEFT-14,Y+150,fit*LINE-6,C.line,fit,#rows,function(step) C.line=C.line+step end)
 local running=C.running()
 local y=Y+336
 if running then
  F.text(ui,X+14,y-2,w,20,T("combo.running",C.total or 0),F.gold,13)
  F.timer(ui,X+14,y+20,w,10,C.progress())
 elseif C.reason then F.text(ui,X+14,y-4,w,36,C.reason,F.tone.same,12,nil,2)
 else
  for j,n in ipairs(C.amounts) do
   F.button(ui,X+14+(j-1)*(w/2+3),y,w/2-3,28,T("combo.fights",S.whole(n)),function() if C.amount~=n then C.stop();C.amount=n end end,C.amount==n and "red" or "dark",T("combo.fightsTip"),13)
  end
 end
 local fine=ready and count<=C.limit
 F.button(ui,X+14,Y+h-50,w,38,running and T("action.stop") or not ready and T("combo.none") or not fine and T("combo.over",S.whole(count)) or T((C.results and "combo.again" or "combo.start")..(count==1 and "1" or ""),S.whole(count)),function()
  if running then C.stop() else C.start() end
 end,fine and not running and "red" or "dark",fine and T("combo.startTip") or not ready and T("combo.few") or T("combo.many",S.whole(count),C.limit),15)
end
-- The pieces of one outfit that the others do not have, by their names.
local function named(q)
 if q.worn then return T("combo.worn") end
 local t={}
 -- One new trinket beside the first of those that he wears, or beside the second: two outfits. Both names of a pair, as soon as one of them moves.
 local new={}
 for _,slot in ipairs(q.changes) do new[slot]=true;if slot>=11 and slot<=14 then new[slot%2==1 and slot+1 or slot-1]=true end end
 for _,slot in ipairs(C.moving) do
  local id=(new[slot] or #C.moving<=2) and q.base.gear[slot]
  if id then t[#t+1]=D.name(id) end
 end
 -- A blade for one hand in the place of one for two: what the other hand could hold is not in the number.
 local main=db.items[q.base.gear[16]]
 if main and main.low and main.hand~=4 and not q.base.gear[17] and S.live.gear[16]~=q.base.gear[16] then t[#t+1]=T("combo.bare") end
 return table.concat(t," + ")
end
C.named=named
-- Two gains that differ by less than one are two gains when the fights tell them apart.
local function gain(q)
 if math.abs(q.delta)<.05 then return "=" end
 return S.comma(string.format(q.margin<1 and math.abs(q.delta)<99.95 and "%+.1f" or math.abs(q.delta)<9.95 and "%+.1f" or "%+.0f",q.delta))
end
local function right(ui,X,Y,w,h)
 F.well(ui,X,Y,w,h)
 local rows=C.results
 if not rows then
  F.mark(ui,"none",X+w/2,Y+130,44)
  F.text(ui,X+36,Y+168,w-72,90,T(C.running() and "best.wait" or "combo.how"),F.ink,15,"CENTER",4);return
 end
 local top=rows[1]
 local none=top.worn
 local value={delta=top.delta,margin=top.margin,n=top.n,note=top.note}
 W.head(ui,X,Y,w,value,T(none and "combo.already" or "combo.best"),none,(C.ties or 1)>1 and T("combo.ties",C.ties) or W.precise(top))
 local fit=math.floor((h-80-52)/ROW)
 C.first=math.max(1,math.min(C.first,math.max(1,#rows-fit+1)))
 local icons=math.min(4,#C.moving)
 for j=0,fit-1 do
  local at=C.first+j
  local q=rows[at]
  if not q then break end
  local y=Y+78+j*ROW
  F.well(ui,X+10,y,w-26,ROW-4,at==C.pick)
  F.text(ui,X+14,y,26,ROW-4,q.tied and 1 or at,q.tied and F.gold or F.dim,q.tied and 16 or 13,"CENTER")
  for k=1,icons do
   local slot=C.moving[k]
   local id=q.base.gear[slot]
   local i=db.items[id]
   if id then F.slot(ui,X+42+(k-1)*34,y+4,30,{id=id,icon=i and i.icon},i and ui.qcolor[i.q]) else F.empty(ui,X+42+(k-1)*34,y+4,30) end
  end
  local from=X+48+icons*34
  local room=X+w-104-from
  local text=named(q)
  local lines=F.rows(text,12,room)
  if lines>1 then F.text(ui,from,y+2,room,ROW-8,F.lay(text,12,room,2),q.worn and F.dim or F.ink,12,nil,2)
  else F.text(ui,from,y,room,ROW-4,text,q.worn and F.dim or F.ink,12) end
  local face=q.worn and "same" or B.face({delta=q.delta,margin=q.margin})
  local number=q.worn and "=" or gain(q)
  F.text(ui,X+w-102,y+(number=="=" and 0 or 1),78,number=="=" and ROW-4 or 22,number,F.tone[face],16,"RIGHT")
  if number~="=" then F.text(ui,X+w-102,y+20,78,16,"± "..S.around(q.margin),F.dim,11,"RIGHT") end
  local told={text}
  for _,slot in ipairs(q.changes) do local id=q.base.gear[slot];told[#told+1]=M.slotNames[slot].." : "..(id and D.name(id) or T("best.free")) end
  if not q.worn then told[#told+1]=W.precise(q) end
  if q.note then told[#told+1]=q.note end
  ui.hit(X+10,y,w-26,ROW-4,function() C.pick=at end,table.concat(told,"\n",#q.changes>0 and 2 or 1))
 end
 F.scroll(ui,X+w-9,Y+78,fit*ROW-6,C.first,fit,#rows,function(step) C.first=C.first+step end)
 local q=rows[C.pick or 1]
 if q and not q.worn then
  F.text(ui,X+16,Y+h-46,w-190,36,F.lay(T("combo.chosen",C.pick or 1),12,w-190,2),F.dim,12,nil,2)
  F.button(ui,X+w-164,Y+h-46,148,36,T("best.wear"),function() W.change(function(b) W.rooms.sets.wear(b,q.base) end,T("best.worn")) end,"red",T("sets.tryTip"),13)
 end
end
-- From the list of the items of one place: the same place here. Only where fights compare whole outfits.
function C.able() return S.engine~=nil and not S.ep and S.live~=nil and S.live.level==60 end
function C.open(slot)
 W.enter("sets");W.rooms.sets.view="combos"
 C.slot,C.line,C.query=C.family(slot),1,nil;shown=nil
end
function C.draw(ui,X,Y,w,h)
 C.follow();moved()
 left(ui,X,Y,h)
 right(ui,X+LEFT+8,Y,w-LEFT-8,h)
end
