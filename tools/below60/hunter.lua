-- Plausible Hunters of a level, for tools/below60/hunter.py: pieces of the whole catalogue that this level wears, the talents of five
-- ways to play, bows of any speed. DeltaSimArmory.extend() comes first.
local M,db,C=DeltaSimProfiles,DeltaSimCatalog,DeltaSimCharacter
local L={}
lowDraw=L
-- The talents of each way, in the order that a level takes them. beast is the road of the addon, with his hawks from level 25 on.
local ways={
 beast={"deadlyAspects",5,"focusedFire",2,"enduranceTraining",3,"unleashedFury",5,"summonHawk",1,"bestialSwiftness",1,"ferocity",5,"intimidation",1,"bestialDiscipline",2,"frenzy",5,"bestialWrath",1,"lethalAttacks",5,"carefulAim",5,
  "rapidKilling",2,"efficiency",3,"trueshotAura",1,"mortalShots",4},
 shot={"lethalAttacks",5,"carefulAim",5,"improvedArcaneShot",3,"rapidKilling",2,"trueshotAura",1,"mortalShots",5,"rapidRecuperation",2,"efficiency",2,"rangedWeaponSpecialization",5,"sniperShot",1,"improvedStings",3,"barrage",3,"deadlyAspects",5,
  "focusedFire",2,"improvedTracking",5,"improvedArcaneShot",2},
 lone={"lethalAttacks",5,"carefulAim",5,"loneWolf",1,"improvedStings",3,"efficiency",1,"trueshotAura",1,"mortalShots",5,"rapidKilling",2,"rapidRecuperation",2,"rangedWeaponSpecialization",5,"sniperShot",1,"efficiency",4,"deadlyAspects",5,
  "improvedTracking",5,"barrage",3,"hawkEye",3},
 strike={"improvedTracking",5,"savageStrikes",2,"survivalist",3,"cleverTraps",2,"surefooted",3,"predatorsEdge",5,"exposePrey",2,"striderKick",1,"resourcefulness",2,"lightningReflexes",5,"laceratingStrikes",1,"survivalTactics",2,"deadlyAspects",5,
  "focusedFire",2,"survivalistsDiscipline",2,"enduranceTraining",3,"unleashedFury",5,"bestialSwiftness",1},
 weave={"improvedTracking",5,"savageStrikes",2,"survivalist",3,"surefooted",3,"cleverTraps",2,"predatorsEdge",5,"exposePrey",2,"striderKick",1,"resourcefulness",2,"lethalAttacks",5,"lightningReflexes",5,"laceratingStrikes",1,"carefulAim",5,
  "improvedStings",3,"rapidKilling",2,"mortalShots",5},
}
L.styles={beast="bm",shot="mm",lone="sv",strike="sv_melee",weave="sv_weave"}
function L.talents(way,level)
 local t,left,order={},math.max(0,level-9),ways[way]
 for j=1,#order,2 do
  local n=math.min(left,order[j+1])
  if n>0 then t[order[j]]=(t[order[j]] or 0)+n;left=left-n end
 end
 assert(M.validTalents(t) and M.points(t)==level-9,way.." "..level);return t
end
local function score(i)
 local s=i.stats
 return 2*(s.agi or 0)+.5*(s.str or 0)+.7*(s.sta or 0)+.8*(s.int or 0)+.8*(s.ap or 0)+(s.rap or 0)+.8*(s.cr or 0)+(s.hr or 0)+.3*(s.spi or 0)+.6*(s.haste or 0)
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
   and (not DeltaSimHeavyArmor[id] or DeltaSimHeavyArmor[id]<3 or level>=40) and not i.effects and not i.special and not DeltaSimItems.items[id] and not i.mobs and not i.areas then list[#list+1]=id end
 end
 table.sort(list,function(a,b) local x,y=score(db.items[a]),score(db.items[b]);if x~=y then return x>y end return a<b end)
 pools[key]=list
 return list
end
local function force(id) local i=db.items[id];return (i.low+i.high)/i.speed end
-- hands: "two", "dual", "one", "bare" or nil for any. Gives the race, the talents, then slot, piece, suffix, one after the other.
function L.draw(way,level,seed,hands)
 local s=(seed*1299709+level*15485863+17)%2147483647
 local function u() s=s*16807%2147483647;return s/2147483647 end
 for _=1,4 do u() end
 local function pick(t,n) return t[math.floor(u()*math.min(#t,n or #t))+1] end
 local race,gear,out=pick({"Dwarf","NightElf","Orc","Troll","Tauren","Human"}),{},{}
 hands=hands or pick({"two","two","dual"})
 for _,slot in ipairs(M.slots) do
  local list=pool(slot,level)
  if slot>=16 then
   local only={}
   for _,id in ipairs(list) do
    local i=db.items[id]
    if i.speed and i.low and (slot==18 or slot==16 and (hands=="two")==(i.hand==4) or slot==17 and hands=="dual" and i.hand~=4) then only[#only+1]=id end
   end
   table.sort(only,function(a,b) local p,q=force(a),force(b);if p~=q then return p>q end return a<b end)
   if #only>0 and (slot==18 or hands~="bare") then gear[slot]=pick(only,12) end
  elseif #list>0 and u()<(slot>=11 and slot<=14 and .5 or .9) then
   local id=pick(list,12)
   if M.canEquip(gear,slot,id) then gear[slot]=id end
  end
  local id=gear[slot]
  local i=id and db.items[id]
  if id then out[#out+1]=slot;out[#out+1]=id;out[#out+1]=i.suffix and pick(i.suffix) or 0 end
 end
 return race,C.TalentString(L.talents(way,level)),unpack(out)
end
-- count pieces of a set, one for each slot, that this level wears.
function L.set(set,count,level)
 local ids,out,worn={},{},{}
 for id,i in pairs(db.items) do if i.set==set and (DeltaSimLevels[id] or 60)<=level then ids[#ids+1]=id end end
 table.sort(ids)
 for _,id in ipairs(ids) do for _,slot in ipairs(M.slots) do
  if #out<2*count and not worn[slot] and M.fits(db.items[id],slot) then worn[slot]=true;out[#out+1]=slot;out[#out+1]=id;break end
 end end
 return unpack(out)
end
