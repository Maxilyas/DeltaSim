-- Leveling suggestions: catalog pieces whose numbers beat the worn one, with a known place to
-- find them. Same reading as the tooltip (Facts.lua). No fight, no score, no estimated DPS.
local S,M,db,D=DeltaSim,DeltaSimProfiles,DeltaSimCatalog,DeltaSimSources
local F,T=S.facts,S.text
local W={rows={},ahead=5,perSlot=2}
S.path=W
local worker=CreateFrame("Frame")
local function combat() return InCombatLockdown() or UnitAffectingCombat("player") end
local function clock() return debugprofilestop and debugprofilestop() or GetTime()*1000 end
local function redraw() if S.tab==8 and S.Draw then S.Draw() end end
-- Dungeon, open world with a zone, craft, quest and vendor. World drops have no place to go to.
-- Honor and reputation rewards depend on a rank that is not read.
local kinds={[1]=true,[3]=true,[4]=true,[5]=true,[6]=true}
-- A suggestion must raise at least one number the class fights with. Stamina or Intelligence
-- alone would fill the list with cloth for casters. These are categories, not weights.
local offense=({
 ROGUE={dps=true,agi=true,str=true,ap=true,cr=true,crit=true,hr=true,hit=true,er=true,haste=true,speed=true,phys=true},
 HUNTER={dps=true,agi=true,ap=true,rap=true,cr=true,crit=true,rcrit=true,hr=true,hit=true,rhit=true,haste=true,speed=true,rspeed=true},
 PALADIN={dps=true,str=true,ap=true,cr=true,crit=true,hr=true,hit=true,er=true,haste=true,speed=true},
})[S.class and S.class.key] or {}
local function useful(r,slot)
 local fights,harder=false,false
 for _,fact in ipairs(r.list or {}) do
  if fact.delta and fact.delta>0 and not fact.neutral and offense[fact.key] then fights=true end
  if fact.key=="dps" and fact.slot==slot and fact.delta>0 then harder=true end
 end
 -- A weapon can hit harder and cost a stat. That trade-off is worth showing, named as such.
 return r.direction=="gain" and fights or r.open=="mixed" and harder
end
W.useful=useful
local function faction()
 local f=UnitFactionGroup and UnitFactionGroup("player")
 return f=="Alliance" and 1 or f=="Horde" and 2 or nil
end
local function source(id,side)
 for _,src in ipairs(D.items[id] or {}) do
  if kinds[src[1]] and (src[1]~=3 or src[2]~=0) and (src[4]==0 or not side or src[4]==side) then return src end
 end
end
-- Level at which the piece is within reach. Nine catalog items in ten ask for their item level
-- minus five. Quest rewards often state level 1 or nothing, so the higher of the two is used.
function W.reach(id)
 local i=db.items[id]
 local required=DeltaSimLevels[id]
 if not i or not i.ilvl then return nil,required end
 return math.max(required or 0,i.ilvl-5),required
end
function W.stop()
 worker:SetScript("OnUpdate",nil);W.running=nil
end
local function signature()
 local l=S.live
 return {gear=M.copy(l.gear),ench=M.copy(l.ench),suffix=M.copy(l.suffix),level=l.level,phase=S.planner.defaultPhase(),dual=F.dual()}
end
function W.fresh() return W.context~=nil and S.live~=nil and S.same(W.context,signature()) end
local function search(pause)
 local level,side,phase=S.live.level,faction(),W.context.phase
 local base=S.loot.baseline()
 local before=F.total(base)
 -- The off hand needs proof of Dual Wield: the client says so, or a weapon is already there.
 local off=db.items[base.gear[17]]
 local two=F.dual() or off and off.low and true or false
 local pools={}
 for _,slot in ipairs(M.slots) do pools[slot]={now={},soon={}} end
 for id,i in pairs(db.items) do
  local reach=W.reach(id)
  -- A random suffix is not known before the piece drops, so it cannot be promised here.
  if reach and reach<=level+W.ahead and not i.suffix and S.planner.fitsPhase(i,phase) and (not side or not i.faction or i.faction==side) then
   local src=source(id,side)
   if src then
    for _,slot in ipairs(M.slots) do
     local worn=db.items[base.gear[slot]]
     if M.fits(i,slot) and (slot~=17 or two or not i.low) and base.gear[slot]~=id and i.ilvl>(worn and worn.ilvl or 0) then
      local pool=pools[slot][reach<=level and "now" or "soon"]
      pool[#pool+1]={id=id,info=i,src=src,reach=reach}
     end
    end
   end
  end
  pause()
 end
 local rows,taken={},{}
 for _,slot in ipairs(M.slots) do
  local worn=db.items[base.gear[slot]]
  for _,when in ipairs({"now","soon"}) do
   local pool=pools[slot][when]
   table.sort(pool,function(a,b) if a.info.ilvl~=b.info.ilvl then return a.info.ilvl>b.info.ilvl end return a.id<b.id end)
   local found=0
   for _,q in ipairs(pool) do
    if found>=(when=="now" and W.perSlot or 1) then break end
    if not taken[q.id] then
     local item={id=q.id,info=q.info}
     local r=F.row(base,before,item,slot)
     if not r.error and useful(r,slot) then
      found=found+1;taken[q.id]=true
      rows[#rows+1]={v={id=q.id,info=q.info,name=q.info.name,slots={slot}},slot=slot,row=r,src=q.src,reach=q.reach,
       later=when=="soon",gap=q.info.ilvl-(worn and worn.ilvl or 0)}
     end
     pause()
    end
   end
  end
 end
 -- Usable now first, then by the distance in item level with the worn piece.
 table.sort(rows,function(a,b)
  if a.later~=b.later then return b.later end
  if a.later and a.reach~=b.reach then return a.reach<b.reach end
  if a.gap~=b.gap then return a.gap>b.gap end
  return a.v.id<b.v.id
 end)
 return rows
end
function W.run()
 if combat() or not S.live or not F.available() then return end
 W.stop()
 W.context=signature();W.rows={};W.error=nil
 local deadline,checks=0,0
 local function pause()
  checks=checks+1
  if checks%16==0 and clock()>=deadline then coroutine.yield() end
 end
 W.running=coroutine.create(function() return search(pause) end)
 worker:SetScript("OnUpdate",function()
  if combat() then W.stop();W.context=nil;return end
  deadline=clock()+(DeltaSimDB.budget or 5)
  local ok,rows=coroutine.resume(W.running)
  if not ok then W.error=rows;W.stop();redraw();return end
  if rows then W.rows=rows;W.stop();redraw() end
 end)
 redraw()
end
-- Opening the page refreshes a list made for other gear or another level.
function W.open() if F.available() and not W.running and not W.fresh() then W.run() end end
