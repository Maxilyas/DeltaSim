-- Shared input for combat and item comparisons. The EP profile remains an optional view.
local class=DeltaSimClasses.active
if not class or class.engine~="mana" then return end
local M,C,db,I=DeltaSimProfiles,DeltaSimCharacter,DeltaSimCatalog,DeltaSimItems
local hunter=class.key=="HUNTER"
local D={hunter=hunter}
class.combat=D;class.mode="simulation";class.unit="DPS"
DeltaSimPresets=class.builds
local inventory,aggregate=M.live,M.build
local itemWarning,enchantWarning=M.partialItem,M.partialEnchant
local function points() return DeltaSim and DeltaSim.ep end
-- Run speed of the boot enchants (spells 13889 and 1328947), which the hybrid Hunter's walks use.
local runSpeed={[911]=.04,[8737]=.08}
local races={Human={0,0,0,0},Orc={3,-3,-3,3},Dwarf={2,-4,-1,-1},NightElf={-3,5,0,0},Undead={-1,-2,-2,5},
 Troll={1,2,-4,1},HighOrderSkyborne={-3,4,4,-3},WindshaperSkyborne={-4,3,-1,3},Gnome={-5,3,3,0}}
local skills={Axe=1,Mace=3,Sword=5,Polearm=7,Staff=8,Dagger=9,Fist=10}
function M.stoneFits(i,stone)
 if not i or not i.speed or not stone or stone.kind~=6 then return false end
 local k=({Axe=i.hand==4 and 1 or 0,Mace=i.hand==4 and 5 or 4,Sword=i.hand==4 and 8 or 7,Polearm=6,Staff=10,Fist=13,Dagger=15})[i.wt]
 return k and (not stone.mask or math.floor(stone.mask/2^k)%2==1)
end
local names=hunter and {"Maîtrise des bêtes","Précision","Survie"} or {"Sacré","Protection","Vindicte"}
D.trees=names
M.raid.arcaneIntellect=true
db.buffs.prayerOfSpirit={spi=40}
-- The shared catalog row holds the four attributes the Rogue uses; the mark raises Spirit as well.
db.buffs.markOfTheWild=M.copy(db.buffs.markOfTheWild);db.buffs.markOfTheWild.spi=16
db.buffs.greaterBlessingOfWisdom={mp5=40}
db.buffs.manaSpringTotem={mp5=25}
db.buffs.trueshotAura={rap=90}
D.potions={[13444]={1350,2250},[13443]={900,1500},[6149]={700,900},[3827]={455,585},[3385]={280,360},[2455]={140,180}}
M.food={[13444]=true,[250943]=true,[250937]=true,[13452]=true,[12450]=true,[12451]=true,[12460]=true}
class.sharedSets=db.sets
if db.sets[261] and db.sets[261][3] then db.sets[261][3].rcrit=1 end
db.sets[361]={[2]={agi=20}}
db.sets[2101]={[2]={speed=1,rspeed=1},[4]={ap=24,rap=24}}
db.sets[2106]={[2]={speed=1,rspeed=1},[4]={ap=24,rap=24}}
db.sets[1673]={[3]={mp5=8},[6]={sp=23}}
function M.raidMode(b,enable)
 b.buffs=M.copy(enable and M.raid or {})
 b.consumes={};b.stones={};b.poisons={};b.autoRaid=enable
end
M.prepareRaid=M.raidMode
function D.detect(t)
 if not hunter then return t.holyShock and 3 or 1 end
 if t.striderKick then return 7 end
 if t.laceratingStrikes or t.predatorsEdge then return 9 end
 if t.loneWolf then return 5 end
 if t.bestialWrath or t.summonHawk then return 3 end
 return 1
end
-- The rotation of the closest known build.
function D.auto(b)
 local x=class.builds[D.detect(b.talents)]
 b.options={style=x.style,pet=x.pet}
end
function D.choose(b,i)
 local x=class.builds[i]
 b.talents=C.ParseTalentString(x.code)
 b.options={style=x.style,pet=x.pet}
 b.fallback=nil;b.needsTalents=nil;b.dpsVersion=1
end
function M.preset(index,raid,race)
 local x=class.builds[index]
 local b={gear=M.copy(x.gear),ench=M.copy(x.ench),suffix={},name=x.name,level=60,race=race or "Human"}
 D.choose(b,index);M.raidMode(b,raid);return b
end
function M.live(state)
 local b=inventory()
 local r=C.Read(state)
 if r.talents and next(r.talents) and M.validTalents(r.talents) then
  b.talents=r.talents
  local x=class.builds[D.detect(b.talents)]
  b.options={style=x.style,pet=x.pet}
 else
  D.choose(b,1);b.fallback=true
 end
 if hunter and UnitCreatureFamily then
  local ok,name=pcall(UnitCreatureFamily,"pet")
  if ok and not (issecretvalue and issecretvalue(name)) and name then
   for k,v in pairs(class.families) do
    if name==v.name or name==k:gsub("(%l)(%u)","%1 %2") then b.options.pet=k end
   end
  end
 end
 b.dpsVersion=1
 return b
end
function D.migrate(b,live)
 if not b or b.dpsVersion then return end
 b.talents=M.copy(live.talents);b.options=M.copy(live.options);b.fallback=live.fallback
 b.dpsVersion=1;M.raidMode(b,true)
end
function M.rateKey(id,enchant)
 if points() then return end
 if enchant then return id==7940 and "e7940" or nil end
 if DeltaSimEffectInfo.observed[id] then return "summon"..id end
 return DeltaSimEffectInfo.rate[id] and id or nil
end
local function known(x)
 if not x then return false end
 if x.bleedStrength or x.manaPotion then return true end
 if x.onUse and (x.onUse.custom=="delivery" or x.onUse.step) then return true end
 if x.onUse and not x.onUse.stats and x.onUse.custom~="eranikus" and x.onUse.custom~="periodic" and x.onUse.custom~="damage" then return false end
 for _,a in ipairs(x.procs or {}) do
  if a.rateKey or (a.kind~="damage" and a.kind~="extra" and a.kind~="mana" and a.kind~="armor" and a.kind~="buff") then return false end
 end
 return x.procs or x.onUse
end
function M.partialItem(id)
 if points() then return itemWarning(id) end
 if id==284050 then return hunter end
 if DeltaSimEffectInfo.observed[id] or DeltaSimEffectInfo.missing[id] then return true end
 return db.items[id] and db.items[id].special and id~=23203 and not known(I.items[id]) and not DeltaSimEffectInfo.out[id]
end
function M.partialEnchant(e)
 if points() then return enchantWarning(e) end
 return enchantWarning(e) and not known(I.enchants[e.id]) and not DeltaSimEffectInfo.enchOut[e.id]
end
function M.build(b,settings)
 local p=aggregate(b)
 if points() then return p end
 settings=settings or {}
 p.level=60;p.race=b.race;p.duration=settings.duration or 180;p.durationVariation=settings.durationVariation or 5
 p.target=M.copy(settings.target or M.target)
 local here=M.areas(p.target)
 p.target.biomes=next(here) and here or nil;p.target.snowy=here[3]
 p.talents=M.copy(b.talents);p.options=M.copy(b.options);p.buffs=M.copy(b.buffs);p.consumes=M.copy(b.consumes)
 p.stones=M.copy(b.stones);p.poisons={};p.enchants={};p.rates=M.copy(settings.rates or {})
 p.equipment=M.copy(b.gear);p.ench=M.copy(b.ench);p.run=7
 local t,T=p.stats,p.talents
 local function warn(msg) p.warnings[#p.warnings+1]=msg end
 if b.fallback then warn("Talents illisibles. Modèle "..class.builds[1].name.." utilisé.") end
 local function add(stats)
  for k,v in pairs(stats or {}) do t[k]=(t[k] or 0)+v end
 end
 local skill,flat={},{}
 for _,s in ipairs(M.slots) do
  local i=db.items[b.gear[s]]
  if M.fits(i,s) then
   if b.gear[s]==276743 and p.target.bleeding then add({str=I.items[276743].bleedStrength}) end
   local key=M.rateKey(b.gear[s])
   if key or b.ench[s]==7940 then
    local notes={}
    for _,k in ipairs({key or false,b.ench[s]==7940 and "e7940" or false}) do
     if k then
      local value=p.rates[k]
      local title=k=="e7940" and "Grand Crusader" or i.name
      local summon=type(k)=="string" and k~="e7940"
      notes[#notes+1]=title.." · "..(value and ("hypothèse "..value..(summon and " dégâts" or " / min")) or (summon and "invocation à mesurer" or "taux inconnu"))
     end
    end
    if p.partial[s]=="Effet spécial non chiffré" then
     for j,msg in ipairs(p.warnings) do if msg==M.slotNames[s].."   ·   "..p.partial[s] then table.remove(p.warnings,j);break end end
    end
    p.partial[s]=table.concat(notes," · ");warn(p.partial[s])
   end
   if i.petBonus then p.petBonus=(p.petBonus or 1)*1.03 end
   if i.mobs then add(i.mobs[p.target.mob]) end
   M.areaStats(i,here,add)
   for k,v in pairs(i.skills or {}) do skill[k]=(skill[k] or 0)+v end
   local e=M.enchant(b,s)
   if e then
    flat[s]=e.flat
    if s==8 then p.run=7*(1+(runSpeed[e.id] or 0)) end
    if s>=16 then p.enchants[s==16 and "mh" or s==17 and "oh" or "bow"]=e.id end
   end
   local stone=db.consumes[b.stones[s]]
   if M.stoneFits(i,stone) then add(stone.stats);flat[s]=(flat[s] or 0)+(stone.flat or 0) end
  end
 end
 for id,n in pairs(p.sets) do
  for qty,stats in pairs(db.sets[id] or {}) do if n>=qty then add(M.setStats(id,qty,stats,here)) end end
  if n>=2 and not db.sets[id] then warn((db.setNames[id] or "Ensemble").." · bonus non simulé.") end
 end
 if (p.sets[2101] or 0)>=4 and p.target.mob==1 then add({ap=36,rap=36}) end
 if (p.sets[2106] or 0)>=4 and p.target.mob==8 then add({ap=36}) end
 if (p.sets[261] or 0)>=2 and p.target.mob==6 then add({ap=30}) end
 for k,on in pairs(b.buffs) do if on then
  local a=db.buffs[k];if k~="trueshotAura" or not T.trueshotAura then add(a) end
  if a and a.crit then add({rcrit=a.crit}) end
 end end
 for id in pairs(b.consumes) do
  local a=db.consumes[id]
  if a then
   if a.kind==1 then
    p.potion=a;p.potionID=id
    if not D.potions[id] and not a.damage and id~=250951 and not next(a.stats) then warn(a.name.." · potion sans effet simulé.") end
   elseif id==12450 then p.juju=true
   elseif a.kind==5 and a.damage and ((id~=13180 and id~=22151) or p.target.mob==8) then p.bomb=a
   elseif a.kind~=6 and a.kind~=12 then
    add(a.stats)
    if a.stats and a.stats.crit and not a.stats.rcrit then add({rcrit=a.stats.crit}) end
    if a.stats and a.stats.ap and not a.stats.rap then add({rap=a.stats.ap}) end
   end
   if a.mobs then add(a.mobs[p.target.mob]) end
   for _,z in ipairs(a.zone or {}) do for _,zone in ipairs(z.zoneIds) do if zone==p.target.zone then add(z.stats) end end end
  end
 end
 local function weapon(s)
  local i=db.items[b.gear[s]]
  if not M.fits(i,s) or not i.speed or i.speed<=0 or not i.low or (not skills[i.wt] and s~=18) then return end
  local lo,hi=i.low,i.high
  local suf=i.suffix and db.suffixes[b.suffix[s]]
  if i.reduced and suf and suf.caster then lo=i.reduced.weaponDamageMin or lo;hi=i.reduced.weaponDamageMax or hi end
  local k=skills[i.wt]
  if i.hand==4 and k and k<=5 then k=k+1 end
  if s==18 then k=10+i.ranged end
  return {type=i.wt or "Ranged",speed=i.speed,min=lo+(flat[s] or 0),max=hi+(flat[s] or 0),skill=skill[k] or 0,two=i.hand==4}
 end
 p.mh,p.oh,p.bow=weapon(16),weapon(17),weapon(18)
 local style=p.options.style
 if T.shieldsworn then warn("Spécialisation bouclier · les dégâts réactifs aux blocages ne sont pas simulés.") end
 if not b.loose and not M.validTalents(T) then p.error="Vérifie les rangs et prérequis des talents." end
 if hunter and style~="sv_melee" and not p.bow then p.error="Choisis une arme à distance." end
 if (not hunter or style=="sv_melee" or style=="sv_weave") and not p.mh then p.error="Choisis une arme en main droite." end
 local r=races[b.race] or races.Human
 local mult=b.buffs.greaterBlessingOfKings and 1.10 or b.buffs.campFishBowl and 1.08 or 1
 p.primaryMult=mult
 local function stat(base,index,key,bonus)
  return math.floor((base+r[index]+(t[key] or 0))*mult*(1+bonus)+1e-8)
 end
 p.strength=stat(hunter and 55 or 105,1,"str",.02*(T.divineStrength or 0))
 p.agility=stat(hunter and 125 or 65,2,"agi",.03*(T.lightningReflexes or 0))
 p.intellect=stat(hunter and 65 or 70,3,"int",.02*(T.divineIntellect or 0))
 -- The Human Spirit: 10 % (core/racials.go).
 p.spirit=stat(hunter and 70 or 75,4,"spi",b.race=="Human" and .10 or 0)
 p.mana=(hunter and 1720 or 1512)+20+(p.intellect-20)*15
 p.mp5=t.mp5 or 0
 local aim=.20*(T.carefulAim or 0)*p.intellect
 p.ap=(t.ap or 0)+(hunter and (100+p.strength+p.agility+aim) or (160+2*p.strength))
 p.rap=(t.rap or 0)+(hunter and (110+2*p.agility+aim+(T.trueshotAura and 90 or 0)) or 0)
 p.sp=(t.sp or 0)+.12*(T.championOfTheLight or 0)*p.intellect
 p.holy=t.holy or 0
 local hit=(t.hr or 0)/10+(T.surefooted or T.precision or 0)+(b.race=="Dwarf" and 1 or 0)
 p.hit=hit+(t.hit or 0);p.spellHit=hit+(t.sh or 0);p.rangedHit=hit+(t.rhit or t.hit or 0)
 local cr=(t.cr or 0)/14+(T.lethalAttacks or 0)+2*(T.conviction or 0)+(b.race=="Human" and 1 or 0)
 p.agiCrit=p.agility*(hunter and .0189 or .0506)
 p.crit=cr+p.agiCrit+(hunter and 0 or .7)+(t.crit or 0)
 p.rangedCrit=p.crit-(t.crit or 0)+(t.rcrit or 0)
 p.spellCrit=cr+(t.sc or 0)+(hunter and (3.6+p.intellect*.0165) or (3.5+p.intellect*.0167))
 p.expertise=(t.er or 0)/10+(t.exp or 0);p.armorPen=t.arp or 0
 p.hasteMult=(1+(t.haste or 0)/1000)*1.01^(t.speed or 0)
 if b.race:find("Skyborne") then p.hasteMult=p.hasteMult*1.02 end
 p.rangedSpeed=(b.race:find("Skyborne") and 1.02 or 1)*(1+(t.haste or 0)/1000)*1.01^(t.rspeed or 0)*(p.options.noQuiver and 1 or 1.15)
 return p
end
