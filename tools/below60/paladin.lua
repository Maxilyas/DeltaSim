-- Plausible Paladins of a level, for tools/below60/paladin.py: pieces of the whole catalogue that this level wears, the talents of the
-- road that the addon advises, weapons of any speed. DeltaSimArmory.extend() comes first.
local M,db,C=DeltaSimProfiles,DeltaSimCatalog,DeltaSimCharacter
local class=DeltaSimClasses.active
local L={}
lowDraw=L
-- The points of the road (Companion.lua), in its order.
function L.road(level)
 local r=class.roads[1]
 local steps,t=DeltaSim.companion.steps(C.ParseTalentString(r.code),{},r.order),{}
 for j=1,math.min(#steps,math.max(0,level-9)) do t[steps[j].talent.key]=steps[j].rank end
 return t
end
-- The road of a Paladin who takes Holy Shock at level 30.
function L.shock(level)
 local t,left={},level-9
 local order={"divineStrength",5,"reverence",2,"improvedSeals",5,"purifyingPower",2,"divineFavor",1,"holyConduit",2,"divinePrecision",2,"spiritualFocus",1,"holyShock",1,"benediction",5,"improvedJudgement",2,"conviction",3,
  "sanctifiedJudgement",3,"sealOfCommand",1,"vindication",2,"twohandedWeaponSpecialization",3,"sacredArbiter",1,"vengeance",3}
 for j=1,#order,2 do
  local n=math.min(left,order[j+1])
  if n>0 then t[order[j]]=n;left=left-n end
 end
 assert(M.validTalents(t));return t
end
-- The road with some of the five points of Champion of the Light elsewhere.
function L.champion(level,points)
 local t=L.road(level)
 local left=5-points
 t.championOfTheLight=points>0 and points or nil
 local last=t.unsealedWrath;t.unsealedWrath=nil
 for _,q in ipairs({{"vindication",3},{"unyieldingFaith",2},{"eyeForAnEye",2},{"deflection",5}}) do
  while left>0 and (t[q[1]] or 0)<q[2] do t[q[1]]=(t[q[1]] or 0)+1;left=left-1 end
 end
 t.unsealedWrath=last
 assert(M.validTalents(t) and M.points(t)==level-9);return t
end
local function score(i)
 local s=i.stats
 return 2*(s.str or 0)+1.2*(s.agi or 0)+.7*(s.sta or 0)+.5*(s.int or 0)+(s.ap or 0)+1.4*(s.sp or 0)+1.2*(s.holy or 0)+.8*(s.cr or 0)+(s.hr or 0)+.2*(s.spi or 0)+.6*(s.haste or 0)
end
local pools={}
-- What this level wears in a slot, the best first. No effect: the reference plays none under item level 40 (sim/core/item_effects.go).
local function pool(slot,level)
 local key=slot..":"..level
 if pools[key] then return pools[key] end
 local list={}
 for id,i in pairs(db.items) do
  local at=DeltaSimLevels[id] or 60
  if M.fits(i,slot) and at<=level and at>=math.max(1,level-(slot>=16 and 7 or 12)) and (i.ilvl or 0)<=level+7 and (i.phase or 0)<=DeltaSimSources.release.current and not M.partialItem(id)
   and (not DeltaSimHeavyArmor[id] or DeltaSimHeavyArmor[id]<4 or level>=40) and not i.effects and not i.special and not DeltaSimItems.items[id] and not i.mobs and not i.areas and i.ranged~=4 then list[#list+1]=id end
 end
 table.sort(list,function(a,b) local x,y=score(db.items[a]),score(db.items[b]);if x~=y then return x>y end return a<b end)
 pools[key]=list
 return list
end
-- hand: "two", "one", or nil for either. Gives the race, the talents, then slot, piece, suffix, one after the other.
function L.draw(level,seed,hand,shock,champion)
 local s=(seed*1299709+level*15485863+17)%2147483647
 local function u() s=s*16807%2147483647;return s/2147483647 end
 for _=1,4 do u() end
 local function pick(t,n) return t[math.floor(u()*math.min(#t,n or #t))+1] end
 local race,gear,out=pick({"Human","Dwarf"}),{},{}
 hand=hand or (u()<.75 and "two" or "one")
 for _,slot in ipairs(M.slots) do
  local list=pool(slot,level)
  if slot==16 or slot==17 then
   local only={}
   for _,id in ipairs(list) do
    local i=db.items[id]
    if slot==17 and i.wt=="Shield" or slot==16 and i.speed and i.low and (hand=="two")==(i.hand==4) then only[#only+1]=id end
   end
   if slot==16 then table.sort(only,function(a,b) local x,y=db.items[a],db.items[b];local p,q=(x.low+x.high)/x.speed,(y.low+y.high)/y.speed;if p~=q then return p>q end return a<b end) end
   if #only>0 and (slot==16 or hand=="one") then gear[slot]=pick(only,slot==16 and 14 or 8) end
  elseif slot~=18 and #list>0 and u()<(slot>=11 and slot<=14 and .5 or .9) then
   local id=pick(list,12)
   if M.canEquip(gear,slot,id) then gear[slot]=id end
  end
  local id=gear[slot]
  local i=id and db.items[id]
  if id then out[#out+1]=slot;out[#out+1]=id;out[#out+1]=i.suffix and pick(i.suffix) or 0 end
 end
 return race,C.TalentString(shock and L.shock(level) or champion and L.champion(level,champion) or L.road(level)),unpack(out)
end
-- The pieces of a set in the place of what he wears there.
function L.set(set,count,level)
 local ids,out,worn={},{},{}
 for id,i in pairs(db.items) do if i.set==set and (DeltaSimLevels[id] or 60)<=level then ids[#ids+1]=id end end
 table.sort(ids)
 for _,id in ipairs(ids) do for _,slot in ipairs(M.slots) do
  if #out<2*count and not worn[slot] and M.fits(db.items[id],slot) then worn[slot]=true;out[#out+1]=slot;out[#out+1]=id;break end
 end end
 return unpack(out)
end
