-- Plausible characters of a level, for the classes that cast (tools/below60/casters.py): pieces of the whole catalogue that this level wears,
-- a wand for who shoots one, the talents that real players take in each tree, or the road that the addon advises. DeltaSimArmory.extend()
-- comes first.
local M,db,C=DeltaSimProfiles,DeltaSimCatalog,DeltaSimCharacter
local class=DeltaSimClasses.active
local L={}
lowDraw=L
-- The order in which the players of the public reports take their points (logs.py), class by class, tree by tree.
local orders=({MAGE={
 frost={"improvedFrostbolt",5,"iceShards",5,"precision",3,"iceLance",1,"frostbite",3,"shatter",3,"fingersOfFrost",2,"frostChanneling",3,"coldSnap",1,"wintersChill",5,"iceBarrier",1,"improvedConeOfCold",3,"improvedBlizzard",3,"iceBlock",1,
  "arcticReach",2,"improvedChanneling",5,"arcaneConcentration",5},
 arcane={"improvedChanneling",5,"arcaneConcentration",5,"missileBarrage",2,"arcaneBlast",1,"arcaneImpact",3,"arcaneWrath",1,"arcaneMeditation",3,"presenceOfMind",1,"arcaneMind",5,"arcaneInstability",3,"arcaneSubtlety",2,"arcanePower",1,"precision",3,"accelerant",5,"incineration",5,"wandSpecialization",2},
 fire={"accelerant",5,"ignite",5,"pyroblast",1,"improvedFireBlast",2,"burningSoul",3,"heatingUp",1,"masterOfElements",3,"criticalMass",3,"improvedScorch",3,"blastWave",1,"firePower",3,"combustion",1,"incineration",5,"precision",3,"impact",3,"wandSpecialization",2,"improvedChanneling",3,"missileBarrage",2}},
WARLOCK={
 affliction={"improvedCorruption",5,"suppression",3,"improvedDrains",2,"improvedBaneOfAgony",2,"pandemic",3,"malevolence",5,"siphonLife",1,"soulSiphon",3,"nightfall",1,"shadowMastery",5,"wrack",1,"suppression",2,"amplifyCurse",1,"nightfall",1,"demonicEmbrace",5,"unholyPower",5,"felVitality",3},
 demonology={"unholyPower",5,"felVitality",3,"demonicEnergies",2,"masterSummoner",2,"improvedImp",3,"demonicBrand",3,"demonicSacrifice",1,"demonicEmbrace",1,"demonicKnowledge",3,"soulLink",1,"demonicEmbrace",1,"masterDemonologist",5,"demonicPact",1,"improvedCorruption",5,"suppression",5,"improvedLifeTap",2,"improvedBaneOfAgony",2,"pandemic",3,"demonicEmbrace",3},
 destruction={"bane",5,"aftermath",5,"ruin",5,"shadowburn",1,"conflagrate",1,"agonizingFlames",3,"fireAndBrimstone",3,"baneOfHavoc",1,"cataclysm",1,"shadowAndFlame",5,"incinerate",1,"improvedCorruption",5,"suppression",5,"improvedLifeTap",2,"improvedShadowBolt",5}},
PRIEST={
 shadow={"spiritTap",5,"improvedShadowWordPain",2,"wandSpecialization",2,"shadowReach",2,"shadowFocus",1,"mindFlay",1,"improvedMindFlay",2,"improvedMindBlast",2,"vampiricEmbrace",1,"shadowWeaving",3,"shadowFocus",1,"devouringContagion",2,"silence",1,
  "darkInspiration",2,"darkness",5,"shadowform",1,"improvedMindBlast",3,"shadowFocus",3,"twinDisciplines",5,"mentalStrength",5,"mentalAgility",3},
 -- Those reports name a few who take the talents of Smite, Discipline first, and nobody has read their fights: the order that the addon
 -- advises, then what is left.
 smite={"powerInLight",5,"twinDisciplines",5,"wandSpecialization",2,"holyPrecision",3,"mentalStrength",5,"penance",1,"holySpecialization",5,"divineFury",5,"meditation",3,"mentalAgility",3,"innerFocus",1,"twilightFocus",3,"holyNova",1,"spellWarding",1,"searingLight",2,"shadowFocus",3,"silentResolve",3}},
SHAMAN={
 elemental={"concussion",5,"elementalAlacrity",3,"callOfFlame",2,"elementalFocus",1,"convection",4,"eyeOfTheStorm",3,"trialByFire",2,"callOfThunder",1,"lightningOverload",3,"convection",1,"elementalFury",5,"lightningMastery",1,"callOfFlame",1,
  "reverberation",3,"tidalFocus",5,"ancestralKnowledge",5,"reverberation",2,"mindfulness",3}},
DRUID={
 balance={"starlightWrath",5,"naturesMajesty",2,"moonglow",3,"naturesSplendor",1,"moonAndStars",2,"genesis",2,"insectSwarm",1,"vengeance",4,"eclipse",3,"naturesGrace",1,"vengeance",1,"naturesReach",2,"genesis",3,"moonkinForm",1,"naturesFocus",5,
  "heartOfTheWild",5,"reflection",3,"naturalist",5}},
})[class.key]
function L.taken(tree,level)
 local t,left={},level-9
 for j=1,#orders[tree],2 do
  local n=math.min(left,orders[tree][j+1])
  if n>0 then t[orders[tree][j]]=(t[orders[tree][j]] or 0)+n;left=left-n end
 end
 assert(M.validTalents(t),tree..level);return t
end
-- The points of a road of the addon (Companion.lua), in its order.
function L.road(tree,level)
 for _,r in ipairs(class.roads) do if r.role==tree then
  local steps,t=DeltaSim.companion.steps(C.ParseTalentString(r.code),{},r.order),{}
  for j=1,math.min(#steps,math.max(0,level-9)) do t[steps[j].talent.key]=steps[j].rank end
  return t
 end end
end
-- The school that a tree looks for on a piece, when it does not have the name of one.
local school=({WARLOCK={affliction="shadow",demonology="shadow",destruction="fire"},PRIEST={shadow="shadow",smite="holy"},SHAMAN={elemental="nature"},DRUID={balance="arcane"}})[class.key] or {}
local function score(i,tree)
 local s=i.stats
 return (s.sp or 0)+.9*(s[school[tree] or tree] or 0)+.35*(s.int or 0)+.2*(s.spi or 0)+.1*(s.sta or 0)+.6*(s.cr or 0)+.6*(s.hr or 0)+.5*(s.mp5 or 0)+.5*(s.haste or 0)
end
local pools={}
-- What this level wears in a slot, the best first. No effect: the reference plays none under item level 40 (sim/core/item_effects.go).
local function pool(slot,level,tree)
 local key=slot..":"..level..tree
 if pools[key] then return pools[key] end
 local list={}
 for id,i in pairs(db.items) do
  local at=DeltaSimLevels[id] or 60
  if M.fits(i,slot) and at<=level and at>=math.max(1,level-(slot>=16 and 8 or 12)) and (i.ilvl or 0)<=level+7 and (i.phase or 0)<=DeltaSimSources.release.current and not M.partialItem(id)
   and not i.effects and not i.special and not DeltaSimItems.items[id] and not i.mobs and not i.areas then list[#list+1]=id end
 end
 table.sort(list,function(a,b) local x,y=score(db.items[a],tree),score(db.items[b],tree);if x~=y then return x>y end return a<b end)
 pools[key]=list
 return list
end
-- way: "road" for the talents of the addon, those of real players without it. bare: no piece but a wand. ahead: the talent points that he has
-- before his level gives them, five at most (a talent of the account). Gives the race, the talents, then
-- slot, piece, suffix, one after the other.
function L.draw(level,seed,tree,way,bare,ahead)
 local s=(seed*1299709+level*15485863+17)%2147483647
 local function u() s=s*16807%2147483647;return s/2147483647 end
 for _=1,4 do u() end
 local function pick(t,n) return t[math.floor(u()*math.min(#t,n or #t))+1] end
 local race,gear,out=pick(M.races),{},{}
 local two=u()<.5
 for _,slot in ipairs(M.slots) do
  local list=pool(slot,level,tree)
  if slot==16 or slot==17 then
   local only={}
   for _,id in ipairs(list) do
    local i=db.items[id]
    if slot==17 and not two and not (i.speed and i.low) or slot==16 and i.speed and i.low and (i.hand==4)==two then only[#only+1]=id end
   end
   if #only>0 then gear[slot]=pick(only,12) end
  elseif #list>0 and u()<(slot>=11 and slot<=14 and .5 or slot==18 and .9 or .85) then
   local id=pick(list,14)
   if M.canEquip(gear,slot,id) then gear[slot]=id end
  end
  if bare and slot~=18 then gear[slot]=nil end
  local id=gear[slot]
  local i=id and db.items[id]
  if id then out[#out+1]=slot;out[#out+1]=id;out[#out+1]=i.suffix and pick(i.suffix) or 0 end
 end
 return race,C.TalentString(way=="road" and L.road(tree,level) or L.taken(tree,level+(ahead or 0))),unpack(out)
end
