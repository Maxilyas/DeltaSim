-- Plausible Shamans who strike, of a level, for tools/below60/enhancement.py: pieces of the whole catalogue that this level wears, the
-- talents of those who level (docs/AVANT-60.md), or any that the trees allow. DeltaSimArmory.extend() comes first.
local M,db,C=DeltaSimProfiles,DeltaSimCatalog,DeltaSimCharacter
local L={}
lowDraw=L
-- In the order of the players who level (tools/below60/logs.json), then what they take once the tree gives nothing more: Restoration,
-- with its shield of water, or Elemental.
local ways={
 usual={"thunderingStrikes",5,"ancestralKnowledge",2,"mentalDexterity",3,"elementalWeapons",3,"shamanisticFocus",1,"ancestralKnowledge",3,"stormstrike",1,"improvedGhostWolf",2,"flurry",3,"improvedStormstrike",2,"mentalQuickness",2,
  "maelstromWeapon",5,"spiritWeapons",1,"rageOfTheFarseer",1,"flurry",5,"tidalFocus",5,"mindfulness",3,"totemicFocus",2,"waterShield",1},
 thunder={"thunderingStrikes",5,"ancestralKnowledge",5,"mentalDexterity",3,"elementalWeapons",3,"shamanisticFocus",1,"stormstrike",1,"flurry",5,"improvedStormstrike",2,"mentalQuickness",2,"maelstromWeapon",5,"concussion",5,
  "elementalDevastation",3,"callOfFlame",2,"elementalFocus",1,"spiritWeapons",1,"rageOfTheFarseer",1}}
function L.way(name,level)
 local t,left={},math.max(0,level-9)
 local order=ways[name]
 for j=1,#order,2 do
  local n=math.min(left,order[j+1]-(t[order[j]] or 0))
  if n>0 then t[order[j]]=(t[order[j]] or 0)+n;left=left-n end
 end
 assert(M.validTalents(t),name.." "..level);return t
end
-- Any talents, one legal point after another, most of them in the two trees that deal damage.
function L.any(level,seed)
 local function u() seed=seed*16807%2147483647;return seed/2147483647 end
 for _=1,5 do u() end
 local trees,t,n=DeltaSimData.talentTrees,{},0
 for _=1,6000 do
  if n>=level-9 then break end
  local own=trees[u()<.15 and 3 or u()<.3 and 1 or 2].talents
  local v=own[math.floor(u()*#own)+1]
  local had=t[v.key]
  if (had or 0)<v.max then
   t[v.key]=(had or 0)+1
   if M.validTalents(t) then n=n+1 else t[v.key]=had end
  end
 end
 return t
end
local function score(i)
 local s=i.stats
 return 2*(s.str or 0)+1.2*(s.agi or 0)+.8*(s.int or 0)+.5*(s.sta or 0)+.3*(s.spi or 0)+(s.ap or 0)+.6*(s.sp or 0)+(s.cr or 0)+(s.hr or 0)+(s.haste or 0)
end
local pools={}
-- What this level wears in a slot, the best first. No effect unless asked: the reference plays none under item level 40
-- (sim/core/item_effects.go).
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
-- hand: "two", "shield", "staff" or "one". Gives the race, the talents, then slot, piece, suffix, one after the other.
function L.draw(level,seed,hand,way,race)
 local s=(seed*1299709+level*15485863+17)%2147483647
 local function u() s=s*16807%2147483647;return s/2147483647 end
 for _=1,4 do u() end
 local function pick(t,n) return t[math.floor(u()*math.min(#t,n or #t))+1] end
 local gear,out={},{}
 race=race or pick({"Orc","Dwarf","Tauren","Troll","WindshaperSkyborne"})
 for _,slot in ipairs(M.slots) do
  local list=pool(slot,level)
  if slot==16 or slot==17 then
   local only={}
   for _,id in ipairs(list) do
    local i=db.items[id]
    local arm=i.speed and i.low
    if slot==16 and arm and (hand=="two" and i.hand==4 and i.wt~="Staff" or hand=="staff" and i.wt=="Staff" or (hand=="shield" or hand=="one") and i.hand~=4) or slot==17 and hand=="shield" and i.wt=="Shield" then only[#only+1]=id end
   end
   if slot==16 then table.sort(only,function(a,b) local x,y=db.items[a],db.items[b];local p,q=(x.low+x.high)/x.speed,(y.low+y.high)/y.speed;if p~=q then return p>q end return a<b end) end
   if #only>0 then
    for _=1,20 do local id=pick(only,14);if M.canEquip(gear,slot,id) then gear[slot]=id;break end end
   end
  elseif #list>0 and u()<(slot>=11 and slot<=14 and .5 or .9) then
   local id=pick(list,12)
   if M.canEquip(gear,slot,id) then gear[slot]=id end
  end
  local id=gear[slot]
  local i=id and db.items[id]
  if id then out[#out+1]=slot;out[#out+1]=id;out[#out+1]=i.suffix and pick(i.suffix) or 0 end
 end
 return race,C.TalentString(way=="any" and L.any(level,seed*37+level*1000+5) or L.way(way,level)),unpack(out)
end
