-- Shared input for combat and item comparisons, for each class whose engine came after the Rogue's. The EP profile
-- remains an optional view. WarriorProfiles.lua adds what only the Warrior has.
local class=DeltaSimClasses.active
if not class or not class.engine or class.engine=="rogue" then return end
local M,C,db,I=DeltaSimProfiles,DeltaSimCharacter,DeltaSimCatalog,DeltaSimItems
local S,T=DeltaSim,DeltaSim.text
local hunter=class.key=="HUNTER"
local D={hunter=hunter}
class.combat=D;class.mode="simulation";class.unit="DPS"
DeltaSimPresets=class.builds
local inventory,aggregate=M.live,M.build
local itemWarning,enchantWarning=M.partialItem,M.partialEnchant
local function points() return DeltaSim and DeltaSim.ep end
-- Run speed of the boot enchants (spells 13889 and 1328947), which the hybrid Hunter's walks use.
local runSpeed={[911]=.04,[8737]=.08}
local races={Human={0,0,0,0},Orc={3,-3,-3,3},Dwarf={2,-4,-1,-1},NightElf={-3,5,0,0},Undead={-1,-2,-2,5},Tauren={5,-5,-5,2},
 Troll={1,2,-4,1},HighOrderSkyborne={-3,4,4,-3},WindshaperSkyborne={-4,3,-1,3},Gnome={-5,3,3,0}}
local skills={Axe=1,Mace=3,Sword=5,Polearm=7,Staff=8,Dagger=9,Fist=10}
function M.stoneFits(i,stone)
 if not i or not i.speed or not stone or stone.kind~=6 then return false end
 local k=({Axe=i.hand==4 and 1 or 0,Mace=i.hand==4 and 5 or 4,Sword=i.hand==4 and 8 or 7,Polearm=6,Staff=10,Fist=13,Dagger=15})[i.wt]
 return k and (not stone.mask or math.floor(stone.mask/2^k)%2==1)
end
if class.engine=="mana" then
 M.raid.arcaneIntellect=true
 db.buffs.prayerOfSpirit={spi=40}
 -- The shared catalog row holds the four attributes the Rogue uses; the mark raises Spirit as well.
 db.buffs.markOfTheWild=M.copy(db.buffs.markOfTheWild);db.buffs.markOfTheWild.spi=16
 db.buffs.greaterBlessingOfWisdom={mp5=40}
 db.buffs.manaSpringTotem={mp5=25}
 db.buffs.trueshotAura={rap=90}
 -- What the shared catalogue leaves out of the consumables, because only a class with mana uses it.
 for word,rows in pairs({mana={[13511]=2000},holy={[21546]=40},mp5={[20745]=5,[20747]=10,[250336]=10,[250339]=3,[250340]=6,[250341]=20},
  spi={[1181]=3,[1712]=7,[4424]=11,[7806]=2,[7807]=2,[7808]=2,[8424]=25,[10306]=15,[11584]=2,[13447]=18,[13813]=10,[16971]=12,[17197]=2,[17198]=2,[18284]=25,[19318]=10,
   [249871]=1,[249872]=3,[249873]=5,[249874]=10,[249875]=15,[249876]=20,[250338]=25,[250344]=3,[250345]=6,[250346]=10,[250347]=18,[250348]=25}}) do
  for id,n in pairs(rows) do db.consumes[id].stats[word]=n end
 end
end
D.potions={[13444]={1350,2250},[13443]={900,1500},[6149]={700,900},[3827]={455,585},[3385]={280,360},[2455]={140,180}}
class.sharedSets=db.sets
if db.sets[261] and db.sets[261][3] then db.sets[261][3].rcrit=1 end
db.sets[361]={[2]={agi=20}}
db.sets[2101]={[2]={speed=1,rspeed=1},[4]={ap=24,rap=24}}
db.sets[2106]={[2]={speed=1,rspeed=1},[4]={ap=24,rap=24}}
db.sets[1673]={[3]={mp5=8},[6]={sp=23}}
function M.raidMode(b,enable)
 b.buffs=M.copy(enable and M.raid or {})
 b.consumes={};b.stones={};b.poisons={};b.kept=nil;b.autoRaid=enable
end
-- The whole preparation of the reference's page (its builds): what each class drinks and eats, and what goes on its
-- weapons.
function M.prepareRaid(b,enable)
 M.raidMode(b,enable)
 if not enable then return end
 b.consumes=M.copy(M.food)
 local oil=D.oil(b)
 for _,slot in ipairs({16,17}) do if M.stoneFits(db.items[b.gear[slot]],db.consumes[oil]) then b.stones[slot]=oil end end
end
if class.engine=="mana" then
 -- One potion a fight here: mana, which brings these two classes ten times what attack power does.
 M.food=hunter and {[274274]=true,[250072]=true,[13452]=true,[9206]=true,[250341]=true,[12460]=true,[8412]=true,[12217]=true,[10646]=true,[13444]=true}
  or {[13512]=true,[13933]=true,[13452]=true,[13454]=true,[21546]=true,[250341]=true,[12460]=true,[12451]=true,[8410]=true,[12217]=true,[10646]=true,[13444]=true}
 -- A Hunter who strikes sharpens his weapons, one who only shoots oils his for mana. The Paladin's oil strikes.
 function D.oil(b)
  local style=(b.options or {}).style
  return not hunter and 3824 or (style=="sv_melee" or style=="sv_weave") and 12404 or 20747
 end
end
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
 local b={gear=M.copy(x.gear),ench=M.copy(x.ench),suffix={},name=S.modelName(x.name),level=60,race=race or "Human"}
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
-- Until 0.26.1 every sheet of a Paladin was for his fights, and none said so. The raid that it was prepared for tells it,
-- or the lack of the mark that his sheets carry since they fight.
if class.roles and class.engine=="mana" then function D.older(b) return b.autoRaid~=nil or not b.dpsVersion end end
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
 local p=aggregate(b,settings,not points())
 if points() then return p end
 -- What only the other roles of a Paladin look at stays out of his fights.
 if class.key=="PALADIN" then for word in pairs(p.stats) do if not DeltaSimArmory.fights[word] then p.stats[word]=nil end end end
 settings=settings or {}
 p.level=60;p.race=b.race;p.duration=settings.duration or 180;p.durationVariation=settings.durationVariation or 5
 p.target=M.copy(settings.target or M.target)
 local here=M.areas(p.target)
 p.target.biomes=next(here) and here or nil;p.target.snowy=here[3]
 p.talents=M.copy(b.talents);p.options=M.copy(b.options);p.buffs=M.copy(b.buffs);p.consumes=M.copy(b.consumes)
 p.stones=M.copy(b.stones);p.poisons={};p.enchants={};p.rates=M.copy(settings.rates or {})
 p.equipment=M.copy(b.gear);p.ench=M.copy(b.ench);p.run=7
 local t,has=p.stats,p.talents
 local function warn(msg) p.warnings[#p.warnings+1]=msg end
 if b.fallback then warn(T("warn.model",S.modelName(class.builds[tonumber(b.fallback) or 1].name))) end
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
      notes[#notes+1]=T("warn.about",title,value and T(summon and "warn.assumedDamage" or "warn.assumed",value) or T(summon and "warn.unmeasured" or "warn.unknown"))
     end
    end
    if p.partial[s]==T("part.effect") then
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
  if n>=2 and not db.sets[id] then warn(T("warn.set",db.setNames[id] or T("warn.anySet"))) end
 end
 if (p.sets[2101] or 0)>=4 and p.target.mob==1 then add({ap=36,rap=36}) end
 if (p.sets[2106] or 0)>=4 and p.target.mob==8 then add({ap=36}) end
 if (p.sets[261] or 0)>=2 and p.target.mob==6 then add({ap=30}) end
 for k,on in pairs(b.buffs) do if on then
  local a=db.buffs[k];if k~="trueshotAura" or not has.trueshotAura then add(a) end
  if a and a.crit then add({rcrit=a.crit}) end
 end end
 local function give(q)
  add(q)
  if q.crit and not q.rcrit then add({rcrit=q.crit}) end
  if q.ap and not q.rap then add({rap=q.ap}) end
 end
 give(M.brews(b))
 for id in pairs(b.consumes) do
  local a=db.consumes[id]
  if a then
   if a.kind==1 then
    p.potion=a;p.potionID=id
    if not D.potions[id] and not a.damage and id~=250951 and not next(a.stats) then warn(T("warn.potion",a.name)) end
   elseif id==12450 then p.juju=true
   elseif a.kind==5 and a.damage and ((id~=13180 and id~=22151) or p.target.mob==8) then
    if a.stun and p.target.level>=63 then warn(T("warn.stun",a.name)) else p.bomb=a end
   elseif a.kind~=6 and a.kind~=12 and not M.brew(id,a) then give(a.stats) end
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
 if D.sheet then return D.sheet(p,b,skill,skills) end
 local style=p.options.style
 if has.shieldsworn then warn(T("warn.shield")) end
 if not b.loose and not M.validTalents(has) then p.error=T("error.ranks") end
 if hunter and style~="sv_melee" and not p.bow then p.error=T("error.ranged") end
 if (not hunter or style=="sv_melee" or style=="sv_weave") and not p.mh then p.error=T("error.mainHand") end
 local r=races[b.race] or races.Human
 local mult=b.buffs.greaterBlessingOfKings and 1.10 or b.buffs.campFishBowl and 1.08 or 1
 p.primaryMult=mult
 local function stat(base,index,key,bonus)
  return math.floor((base+r[index]+(t[key] or 0))*mult*(1+bonus)+1e-8)
 end
 p.strength=stat(hunter and 55 or 105,1,"str",.02*(has.divineStrength or 0))
 p.agility=stat(hunter and 125 or 65,2,"agi",.03*(has.lightningReflexes or 0))
 p.intellect=stat(hunter and 65 or 70,3,"int",.02*(has.divineIntellect or 0))
 -- The Human Spirit: 10 % (core/racials.go).
 p.spirit=stat(hunter and 70 or 75,4,"spi",b.race=="Human" and .10 or 0)
 p.mana=(hunter and 1720 or 1512)+20+(p.intellect-20)*15+(t.mana or 0)
 p.mp5=t.mp5 or 0
 local aim=.20*(has.carefulAim or 0)*p.intellect
 p.ap=(t.ap or 0)+(hunter and (100+p.strength+p.agility+aim) or (160+2*p.strength))
 p.rap=(t.rap or 0)+(hunter and (110+2*p.agility+aim+(has.trueshotAura and 90 or 0)) or 0)
 p.sp=(t.sp or 0)+.12*(has.championOfTheLight or 0)*p.intellect
 p.holy=t.holy or 0
 local hit=(t.hr or 0)/10+(has.surefooted or has.precision or 0)+(b.race=="Dwarf" and 1 or 0)
 -- A percentage of hit serves the blows and the shots (t.hit), or the shots alone (t.rhit).
 p.hit=hit+(t.hit or 0);p.spellHit=hit+(t.sh or 0);p.rangedHit=p.hit+(t.rhit or 0)
 local cr=(t.cr or 0)/14+(has.lethalAttacks or 0)+2*(has.conviction or 0)+(b.race=="Human" and 1 or 0)
 p.agiCrit=p.agility*(hunter and .0189 or .0506)
 p.crit=cr+p.agiCrit+(hunter and 0 or .7)+(t.crit or 0)
 p.rangedCrit=p.crit-(t.crit or 0)+(t.rcrit or 0)
 p.baseSpellCrit=hunter and 3.6 or 3.5
 p.spellCrit=cr+(t.sc or 0)+p.baseSpellCrit+p.intellect*(hunter and .0165 or .0167)
 p.expertise=(t.er or 0)/10+(t.exp or 0);p.armorPen=t.arp or 0
 p.hasteMult=(1+(t.haste or 0)/1000)*1.01^(t.speed or 0)
 if b.race:find("Skyborne") then p.hasteMult=p.hasteMult*1.02 end
 p.rangedSpeed=(b.race:find("Skyborne") and 1.02 or 1)*(1+(t.haste or 0)/1000)*1.01^(t.rspeed or 0)*(p.options.noQuiver and 1 or 1.15)
 return p
end
