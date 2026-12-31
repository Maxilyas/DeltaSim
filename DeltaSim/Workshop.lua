-- The workshop: put anything on the sheet and see at once what it is worth. Five rooms share the
-- page (Room*.lua). Every change is computed immediately, can be undone, and stays out of the game.
local S,M,db=DeltaSim,DeltaSimProfiles,DeltaSimCatalog
local F,T,L=S.native,S.text,S.loot
local W={room="pieces",rooms={},order={"pieces","talents","prep","target","sets"}}
S.workshop=W
local function combat() return InCombatLockdown() or UnitAffectingCombat("player") end
-- Is this page on screen?
function W.open() return S.essential and S.essential.page==5 and S.frame and S.frame:IsShown() or false end
local function here() return W.rooms[W.room] end
-- A buff or a target means nothing to a sum of points, nor below level 60 where nothing is
-- simulated. room.needs says so: "fights", "sixty", "simulation". Without an engine, whole outfits need
-- points and the talents only show the way to a build.
function W.useful(key)
 local room=W.rooms[key]
 if not room then return false end
 local sixty=S.live and S.live.level==60
 if not S.engine then return room.needs~="fights" and (room.needs~="sixty" or S.ep~=nil) end
 if room.needs=="fights" then return sixty and not S.ep elseif room.needs=="sixty" then return sixty elseif room.needs=="simulation" then return not S.ep or not sixty end
 return true
end
function W.enter(room)
 local next=room and W.useful(room) and room or W.useful(W.room) and W.room or "pieces"
 if W.inside and next~=W.room then W.leave() end
 W.room=next
 if not W.inside then W.inside=true;if here() and here().enter then here().enter() end end
end
function W.leave()
 if W.inside and here() and here().leave then here().leave() end
 W.inside=nil;S.bench.close()
end

-- ---- what the character really has: worn equipment and learned talents, under the same preparation
function W.real()
 local b=L.baseline()
 local live=S.live
 if not live.unreadable and not live.fallback and next(live.talents or {}) and not S.same(live.talents,b.talents) then
  b.talents=M.copy(live.talents);b.needsTalents=nil
  if S.mana then b.options=M.copy(live.options)
  else b.options.useSnD,b.options.backstab,b.options.ambush,b.options.ambushVanish,b.options.ambushGhost=nil,nil,nil,nil,nil end
 end
 return b
end
-- Is something on trial? What W.real would change, without making it: every drawing asks.
function W.trying()
 local b,live=S.sheet,S.live
 if not b or not live then return false end
 for _,key in ipairs({"gear","ench","suffix"}) do if not S.same(b[key],live[key]) then return true end end
 return not live.unreadable and not live.fallback and next(live.talents or {})~=nil and not S.same(live.talents,b.talents)
end
-- The profile of the real character, for the difference shown with every total. Nil when it is the same.
function W.own(p)
 if not S.live or not W.trying() then return end
 local q=M.build(W.real(),DeltaSimDB)
 if q.error or S.same(p,q) then return end
 return q
end
function W.ready() return S.live and S.beta.plays() and not S.ep and not S.profile().error end
-- What was just said stays readable until the new total is there.
function W.run()
 local said=S.message
 if W.ready() then S.simulate(false,true,true);S.message=S.message or said end
end
-- One change of the sheet. The function returns an error text to refuse it.
function W.change(fn,message)
 if combat() or not S.sheet then return false end
 local b=M.copy(S.sheet)
 local err=fn(b)
 if err then S.message=err;return false end
 S.replace(b);S.message=message
 W.run()
 return true
end
-- One change of the fight: target, length, options kept outside the sheet.
function W.fight(fn,message)
 if combat() then return end
 fn(DeltaSimDB);S.encounter.normalize(DeltaSimDB)
 S.changed(message);W.run()
end
function W.undo()
 if #S.past==0 or combat() then return end
 W.rooms.prep.back(S.past[#S.past])
 S.undo();W.run()
end
function W.reset()
 if combat() or not W.trying() then return end
 S.replace(W.real());S.message=T("work.back");W.run()
end
-- One place back to what the character wears, with its enchantment. A weapon held in both hands takes the other hand
-- along, and a single ring that changed finger takes the other finger.
local twin={[11]=12,[12]=11,[13]=14,[14]=13}
function W.mine(z,slot)
 local live,other=S.live,twin[slot]
 local function two(b) return (DeltaSimCatalog.items[b.gear[16]] or {}).hand==4 end
 local list={slot}
 if (slot==16 or slot==17) and (two(live) or two(z)) then list={16,17}
 elseif other and live.gear[slot] and z.gear[other]==live.gear[slot] then
  list={slot,other};z.gear[slot],z.gear[other]=nil,nil
 end
 for _,s in ipairs(list) do
  local ok,err=M.equip(z,s,live.gear[s])
  if not ok then return err end
  z.ench[s],z.suffix[s]=live.ench[s],live.suffix[s]
 end
end
function W.back(slot) return W.change(function(z) return W.mine(z,slot) end,T("work.mine",M.slotNames[slot])) end
-- Is something of this place on trial?
function W.tried(slot)
 local b,live=S.sheet,S.live
 return b.gear[slot]~=live.gear[slot] or b.ench[slot]~=live.ench[slot] or b.suffix[slot]~=live.suffix[slot]
end

-- What differs from the real character, one line per change, each with the way back.
function W.changes()
 local list={}
 if not S.sheet or not S.live then return list end
 local b,real=S.sheet,W.real()
 local function add(change) list[#list+1]=change end
 for _,slot in ipairs(M.slots) do
  local id,old=b.gear[slot],real.gear[slot]
  local whole=id~=old or b.suffix[slot]~=real.suffix[slot]
  if whole then
   add({key="slot"..slot,slot=slot,aspect="item",id=id,old=old,name=id and S.describe.name(id) or T("work.taken",M.slotNames[slot]),run=function(z) return W.mine(z,slot) end})
  end
  if b.ench[slot]~=real.ench[slot] and (not whole or b.ench[slot]) then
   local e=M.enchant(b,slot)
   add({key="ench"..slot,slot=slot,aspect="enchant",enchant=e,name=e and S.describe.enchant(e) or T("work.noEnchant"),run=function(z)
    local worn=z.ench[slot]
    z.ench[slot]=real.ench[slot]
    if z.ench[slot] and not M.enchant(z,slot) then z.ench[slot]=worn;return T("work.enchantStays") end
   end})
  end
 end
 if not S.same(b.talents,real.talents) then
  add({key="talents",aspect="talents",name=T("work.talents",M.points(b.talents,1),M.points(b.talents,2),M.points(b.talents,3)),run=function(z) z.talents,z.options,z.needsTalents=M.copy(real.talents),M.copy(real.options),nil end})
 end
 return list
end

-- ---- one line of a list: a picture, a name, what it brings. Shared by the rooms.
local whole=S.signed
W.number=whole
W.LINE=46
-- What a value says in a tooltip: the number, its margin, the fights behind it, and its limits.
function W.explain(v)
 if not v or v.same then return "" end
 local text=whole(v.delta).." "..S.unit
 if v.margin and v.margin>0 then text=text.."   ·   "..T("tip.margin",S.written(string.format("%.1f",v.margin))) end
 if v.n>0 then text=text.."   ·   "..T("tip.samples",v.n) end
 local why=S.verdict.because(v)
 return text..(why and "\n"..why or "")..(v.more and "\n"..v.more or "")..(v.note and "\n"..v.note or "")
end
-- The same value for the block of a tooltip (Hover.lua). place: its slot and the piece that leaves it, when it is about one. key: the
-- sentence that says what the number is about, whose number goes to the end of the line. o: where it comes from, what a click does.
function W.answer(v,o,place,old,key,...)
 o=o or {}
 if not v or v.same or not v.delta then return o end
 local row=S.verdict.value(v,place,S.verdict.env())
 row.old={id=old}
 -- Its own words come once.
 o.row,o.more=row,(v.more or "")..(o.more and "\n"..o.more or "")
 local n=select("#",...)
 if key then
  local said={...};said[n+1]="\1"
  local words=T(key,unpack(said,1,n+1)):gsub("\194\160"," "):match("^(.-)%s*\1")
  o.words=words:gsub("%s*·$",""):gsub("%s*:$","")
 end
 return o
end
-- New numbers must not take a line from under the mouse: while it is over the list, the lines keep their places and
-- the new ones come last. The order follows as soon as the mouse is elsewhere.
function W.steady(room,id,shown)
 if S.hovered() and room.steady==id and room.order then
  local at,n={},#room.order
  for j,key in ipairs(room.order) do at[key]=j end
  for j,row in ipairs(shown) do at[row.key]=at[row.key] or n+j end
  table.sort(shown,function(a,b) return at[a.key]<at[b.key] end)
  S.hold()
 end
 room.steady,room.order=id,{}
 for j,row in ipairs(shown) do room.order[j]=row.key end
 return shown
end
-- The scale of a list: its biggest difference fills the gauge.
function W.scale(rows)
 local full=0
 for _,row in ipairs(rows) do local v=row.value;if v and (v.n>=S.bench.first or S.ep) or not v and row.guess then full=math.max(full,math.abs((v or row.guess).delta)) end end
 return math.max(1,full*1.05)
end
-- right is where the numbers end. Dimmed, a number still waits for more fights. guess is what the row is estimated at
-- before them: grey as well, with its sign of "about", and no word of better or worse.
function W.value(ui,v,right,y,h,full,wide,guess)
 if not v then
  if guess and wide~=0 then F.gauge(ui,right-72-(wide or 118),y+h/2-5,wide or 118,10,"none",guess.delta,guess.margin,full) end
  local text=guess and "≈"..whole(guess.delta) or "…"
  local size;text,size=F.snug(text,#text>5 and 15 or 17,66)
  F.text(ui,right-66,y,66,h,text,F.dim,size,"RIGHT");return
 end
 local text,color,rough=W.note(v)
 if wide~=0 then F.gauge(ui,right-72-(wide or 118),y+h/2-5,wide or 118,10,rough and "none" or S.bench.face(v),v.delta,v.margin or 0,full) end
 local size;text,size=F.snug(text,rough and #text>5 and 15 or 17,66)
 F.text(ui,right-66,y,66,h,text,color,size,"RIGHT")
end
-- The short number of a value and its color. A few fights only point somewhere: "≈", without a color.
function W.note(v)
 if not v then return "…",F.dim end
 local rough=v.n>0 and v.n<S.bench.firm
 if math.abs(v.delta)<.05 then return "=",F.dim,rough end
 return (rough and "≈" or "")..whole(v.delta),rough and F.dim or F.tone[S.bench.face(v)],rough
end
-- The answer of a search: a sign, what to do and what it brings, then how sure it is. without: nothing worth a change
-- was found, the title says so on two lines. rough: the search goes on, the number has no colour yet.
function W.head(ui,x,y,w,value,title,without,text,rough)
 local face=S.bench.face(value)
 local check=face=="same" and value.note and math.abs(value.delta)>(value.margin or 0)
 F.mark(ui,without and "same" or rough and "none" or check and "check" or face,x+30,y+30,30)
 local number,unit=not without and whole(value.delta) or "",math.ceil(F.width(S.unit,12))+6
 local room=without and 86 or math.ceil(F.width(number,26))+unit+4
 local size=without and 14 or 18
 if not without then title,size=F.snug(title,size,w-74-room,12) end
 F.text(ui,x+54,y+12,w-74-room,36,title,(without or rough) and F.ink or F.tone[face],size,nil,without and 2 or nil)
 if not without then
  F.text(ui,x+w-10-room,y+8,room-4-unit,36,number,rough and F.dim or F.tone[face],26,"RIGHT")
  F.text(ui,x+w-14-unit,y+20,unit,20,S.unit,F.dim,12,"RIGHT")
 end
 text,size=F.snug(text,12,w-28)
 F.text(ui,x+14,y+50,w-28,20,text,F.dim,size)
end
-- "+12 DPS, à 2,1 près, sur 200 combats."
function W.precise(v)
 return T("items.precise",whole(v.delta).." "..S.unit,S.around(v.margin or 0),S.whole(v.n or 0))
end
function W.picture(ui,q,x,y,size,color)
 if q.spell or q.enchant then
  F.stretch(ui,"skin4","rim",x,y,size,size,color or "7E9ED6")
  local e=q.enchant
  ui.icon(x+3,y+3,size-6,e and {icon=e.icon} or nil,q.spell or e.apply).product=e and e.product
 elseif q.id then F.slot(ui,x,y,size,{id=q.id,icon=q.icon},color)
 else F.empty(ui,x,y,size) end
end
-- The window over a long list: the lines on screen are measured first.
function W.window(ui,room,rows,x,y,w,h,line)
 local shown=math.floor((h-8)/W.LINE)
 room.first=math.max(1,math.min(room.first or 1,math.max(1,#rows-shown+1)))
 F.well(ui,x,y,w,h)
 local seen={}
 for j=0,shown-1 do seen[#seen+1]=rows[room.first+j] end
 S.bench.look(seen)
 local full=W.scale(rows)
 for j,row in ipairs(seen) do line(row,x+5,y+4+(j-1)*W.LINE,w-18,full) end
 F.scroll(ui,x+w-8,y+4,h-8,room.first,shown,#rows,function(step) room.first=room.first+step end)
 if #rows==0 then F.text(ui,x+40,y+60,w-80,60,T("slot.none"),F.dim,15,"CENTER",2) end
end

-- ---- the page
function W.model(v)
 if not W.useful(W.room) then W.enter("pieces") end
 v.title=T("page.work")
 local names={}
 for i,key in ipairs(W.order) do
  if W.useful(key) then names[#names+1]={key=key,label=T("room."..key),tip=T("room."..key.."Tip"),on=key==W.room,run=function() if key~=W.room then S.message=nil end;W.enter(key) end} end
 end
 v.rooms=names
 v.sub=S.message or here().hint and here().hint() or T("room."..W.room..(W.room=="talents" and W.rooms.talents.walking() and "Road" or "").."Tip")
 v.undo=#S.past>0 and W.undo or nil
 v.trying=W.trying()
end
local HEAD=38
function W.draw(ui,X,Y,w,h,v)
 local n=#v.rooms
 local wide=math.floor((w-(n-1)*6)/n)
 for i,room in ipairs(v.rooms) do F.button(ui,X+(i-1)*(wide+6),Y,wide,30,room.label,room.run,room.on and "red" or "dark",room.tip,14) end
 local room=here()
 if room then room.draw(ui,X,Y+HEAD,w,h-HEAD,v) end
end
-- A click on the character chooses the place to work on.
function W.pickSlot(slot)
 W.enter("pieces")
 if W.rooms.pieces then W.rooms.pieces.pick(slot) end
end
function W.slot() return W.room=="pieces" and W.rooms.pieces and W.rooms.pieces.slot or nil end
