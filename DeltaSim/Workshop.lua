-- The workshop: put anything on the sheet and see at once what it is worth. Five rooms share the
-- page (Room*.lua). Every change is computed immediately, can be undone, and stays out of the game.
local S,M,db=DeltaSim,DeltaSimProfiles,DeltaSimCatalog
local F,T,L=S.native,S.text,S.loot
local W={room="pieces",rooms={},order={"pieces","talents","prep","target","sets"}}
S.workshop=W
local function combat() return InCombatLockdown() or UnitAffectingCombat("player") end
-- Is this page on screen?
function W.open() return S.essential and S.essential.page==5 and S.display.shown()=="essential" and S.frame and S.frame:IsShown() or false end
local function here() local room=W.rooms[W.room];return room end
function W.enter(room)
 local next=room and W.rooms[room] and room or W.room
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
local function same(a,b)
 for _,key in ipairs({"gear","ench","suffix","talents"}) do if not S.same(a[key],b[key]) then return false end end
 return true
end
-- Is something on trial?
function W.trying() return S.sheet and S.live and not same(S.sheet,W.real()) or false end
-- The profile of the real character, for the difference shown with every total. Nil when it is the same.
function W.own(p)
 if not S.live or not W.trying() then return end
 local q=M.build(W.real(),DeltaSimDB)
 if q.error or S.same(p,q) then return end
 return q
end
function W.ready() return S.live and S.live.level==60 and not S.ep and not S.profile().error end
function W.run() if W.ready() then S.simulate(false,true,true) end end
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
 S.undo();W.run()
end
function W.reset()
 if combat() or not W.trying() then return end
 S.replace(W.real());S.message=T("work.back");W.run()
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
   add({key="slot"..slot,slot=slot,aspect="item",id=id,name=id and S.describe.name(id) or T("work.taken"),run=function(z)
    local ok,err=M.equip(z,slot,old)
    if not ok then return err end
    z.ench[slot],z.suffix[slot]=real.ench[slot],real.suffix[slot]
   end})
  end
  if b.ench[slot]~=real.ench[slot] and (not whole or b.ench[slot]) then
   local e=M.enchant(b,slot)
   add({key="ench"..slot,slot=slot,aspect="enchant",enchant=e,name=e and S.journal.enchantName(e) or T("work.noEnchant"),run=function(z)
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

-- ---- the page
function W.model(v)
 v.title=T("page.work")
 local names={}
 for i,key in ipairs(W.order) do
  if W.rooms[key] then names[#names+1]={key=key,label=T("room."..key),tip=T("room."..key.."Tip"),on=key==W.room,run=function() W.enter(key) end} end
 end
 v.rooms=names
 v.sub=S.message or T("room."..W.room.."Tip")
 v.undo=#S.past>0 and W.undo or nil
 v.trying=W.trying()
 if v.trying then v.reset=W.reset end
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
