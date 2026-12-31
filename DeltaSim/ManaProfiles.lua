-- Shared input for combat and item comparisons, for each class whose engine came after the Rogue's. The EP profile
-- remains an optional view. WarriorProfiles.lua adds what only the Warrior has.
local class=DeltaSimClasses.active
if not class or not class.engine or class.engine=="rogue" then return end
if class.engines and not DeltaSimStage.enter("mana") then return end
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
-- Their types in the game: with one hand, then with two.
local single={Axe=0,Mace=4,Sword=7,Polearm=6,Staff=10,Fist=13,Dagger=15}
local double={Axe=1,Mace=5,Sword=8,Polearm=6,Staff=10,Fist=13,Dagger=15}
function M.stoneFits(i,stone)
 if not i or not i.speed or not stone or stone.kind~=6 then return false end
 local k=(i.hand==4 and double or single)[i.wt]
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
-- What two-handed weapons, staves, mail, plate and the pieces of the class do (tools/striker_effects.py, for the Warrior
-- tools/warrior_effects.py), beside the tables of what a Rogue can wear too.
-- Not for an engine of spells: it reads the pieces its own way (Casters.lua).
local info=DeltaSimEffectInfo
if class.engine~="caster" then
 for id,e in pairs(class.effects or {}) do I.items[id]=I.items[id] or e;info.tips[id]=class.tips[id] end
 for _,id in ipairs(class.harmless or {}) do info.out[id]=true end
 for _,id in ipairs(class.unrated or {}) do info.rate[id]=true end
 for id,text in pairs(class.missing or {}) do info.missing[id]=text end
end
if class.engine=="mana" then
 -- Pieces that those tables only name: a Rogue has no spell to wake them, or the file of his fights reads them by their number.
 -- A bolt of the gloves rolls like a shot (items_armor.go); both trinkets and the ring hear a spell that lands (items_trinkets.go).
 for id,e in pairs({
  [867]={name="Gloves of Holy Might",procs={{spell=1325229,label="Gloves of Holy Might",hears="both",chance=.15,icd=20,kind="damage",school="Holy",ranged=true,canCrit=true,min=100.8,max=123.2,versus={mob=8,times=3}}}},
  [21190]={name="Wrath of Cenarius",procs={{spell=25907,label="Wrath of Cenarius",hears="spell",chance=.05,kind="buff",stats={sp=132},dur=10}}},
  [22268]={name="Draconic Infused Emblem",procs={{spell=1318930,label="Draconic Infused Emblem",hears="spell",chance=.08,kind="buff",stats={sp=35},versusMob={mob=3,times=2},dur=10}}},
  [272438]={name="Weakness Analyzer",onUse={spell=1291101,label="Weakness Analyzer",cd=360,category=1141,categoryCd=20,stats={crit=5},dur=20,spent="crit"}},
  -- The cannon stands where its owner was and never walks: out of its reach for somebody who shoots, or who comes and goes.
  [13382]={name="Cannonball Runner",onUse={spell=6251,custom="guardian",summon=6251,cd=300,dur=10,category=1141,categoryCd=10,near=true,planted=true}},
 }) do I.items[id]=e end
 -- What gives mana back, at once or a little every second. The Mindtap costs Intellect meanwhile.
 local springs={
  [9397]={name="Energy Cloak",onUse={spell=1294025,label="Energy Cloak",custom="mana",mana=320,spread=.125,cd=600}},
  [11819]={name="Second Wind",onUse={spell=15604,label="Second Wind",custom="mana",mana=63,count=10,period=1,cd=900,category=2554,categoryCd=10}},
  [18371]={name="Mindtap Talisman",onUse={spell=1302205,label="Mindtap Talisman",custom="mana",mana=125,count=10,period=1,stats={int=-60},dur=120,cd=420,category=2554,categoryCd=10}},
  [20525]={name="Earthen Sigil",onUse={spell=24884,label="Earthen Sigil",custom="mana",mana=40,count=10,period=1,cd=180}},
  [23027]={name="Warmth of Forgiveness",onUse={spell=28760,label="Warmth of Forgiveness",custom="mana",mana=500,cd=180}},
  [272439]={name="Serenity Field",onUse={spell=1291103,label="Serenity Field",stats={spi=72},dur=15,cd=360,category=1141,categoryCd=15}},
  [284042]={name="Eluvi'tor",onUse={spell=1321504,label="Eluvi'tor",stats={spi=25},dur=20,cd=180}},
  -- One spell in twenty, those that go at once counted for a second and a half; and the card, on every spell that is over.
  [18321]={name="Energetic Rod",procs={{spell=1302191,label="Energetic Rod",hears="spell",chance=.05125,kind="mana",amount=48}}},
  [19288]={name="Darkmoon Card: Blue Dragon",procs={{spell=23684,label="Darkmoon Card: Blue Dragon",hears="spell",chance=.03,kind="buff",stats={spi=150},dur=15}}},
 }
 for id,e in pairs(springs) do I.items[id]=e end
 -- The prism wants a spell that hurts, the ring reads another mask: a Judgement wakes neither (items_weapons.go, harmfulSpells).
 for _,id in ipairs({5028,9419,11750,18321,22268,278229,278990}) do
  local e=I.items[id]
  if e and e.procs then e.procs[1].judged=true end
 end
 D.springs=springs
 -- What they do, in the words of the classes that cast (CasterProfiles.lua).
 S.language.follow(function()
  local function wait(s) return s<=90 and T("effect.seconds",s) or T("effect.minutes",s/60) end
  local function gains(stats)
   local l={}
   for _,word in ipairs({"int","spi"}) do if stats[word] then l[#l+1]=S.count((stats[word]>0 and "+" or "")..stats[word],T("fact."..word)) end end
   return table.concat(l,", ")
  end
  for id,e in pairs(springs) do
   local use,proc=e.onUse,e.procs and e.procs[1]
   local a=use or proc
   local text=a.stats and gains(a.stats)
   if use and not use.mana then text=T("effect.turn",text,use.dur,wait(use.cd))
   else
    if text then text=T("effect.during",text,a.dur) end
    local mana=a.mana or a.amount
    if mana then
     local half=(a.spread or 0)*mana/2
     mana=T("effect.mana",half>0 and T("effect.between",mana-half,mana+half) or mana)
     if a.count then mana=T("effect.times",a.count,mana) end
     text=text and mana..", "..text or mana
    end
    text=use and T("effect.use",text,wait(use.cd)) or T("effect.chance",math.floor(100*proc.chance+.5),text)
   end
   info.tips[id]=text
  end
 end)
 -- Cheaper spells for a moment, and mana that comes with a cure: true in the game, not counted here.
 -- The Shaman counts them himself, and a paw has no use for spell damage.
 if class.key~="SHAMAN" and class.key~="DRUID" then info.missing[278970]="+15 dégâts des sorts quand tu n’as pas bougé depuis 5 s · effet non compté" end
 info.missing[940]="Sorts moins chers pendant 12 s · effet non compté"
 info.missing[11832]="Sorts moins chers pendant 10 s · effet non compté"
 info.missing[18637]="Rend aussi du mana · la référence ne le compte pas"
 -- The enchants of a weapon that a spell wakes (common/forever/enchants.go). A Rogue casts none, so his table leaves them out.
 -- Revelation goes with the spells that it touches (PaladinCombat.lua); no spell of a Hunter wakes it in the game.
 for id,e in pairs({
  [7941]={name="Grand Arcanist",procs={{spell=1231152,label="Grand Arcanist",hears="spell",chance=.07,icd=.1,kind="buff",stats={sp=140},dur=20,mana=400}}},
  [7942]={name="Grand Sorcerer",procs={{spell=1231163,label="Grand Sorcerer",hears="spell",chance=.07,icd=.1,kind="buff",stats={sp=70},dur=20,mana=400}}},
  [8216]={name="Insight",procs={{spell=1248758,label="Insight",hears="spell",chance=.35,icd=45,kind="buff",stats={spi=0},spirit=1,dur=10}}},
  [8217]=not hunter and {name="Revelation",procs={}} or nil,
 }) do I.enchants[id]=e;info.enchOut[id]=nil end
end
-- The crown of Serpentbane is a spell of a second and a half.
if I.items[274609] then I.items[274609].onUse.cast=1.5 end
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
 -- A Hunter who strikes sharpens his weapons, one who only shoots oils his for mana. The Paladin has the stone of critical strikes.
 function D.oil(b)
  local style=(b.options or {}).style
  return not hunter and 18262 or (style=="sv_melee" or style=="sv_weave") and 12404 or 20747
 end
 -- The Oil of Immolation burns what stands within five yards: nobody that a Hunter shoots at. One that he already has can still be put away.
 if hunter then
  function D.drink(id,row)
   local b=S.sheet or {}
   return (row.kind~=12 or D.potions[id]~=nil) and (id~=8956 or (b.options or {}).style=="sv_melee" or (b.consumes or {})[id]==true)
  end
 end
end
-- At level 60 the weapons that he holds say where a Hunter who learned to strike stands: two of them stay beside the enemy, a two-handed one
-- comes for a blow between two shots. His talents alone sent one in four to the wrong place, for a quarter of his damage at worst
-- (docs/VOLEUR-CHASSEUR-PALADIN.md).
function D.detect(t,b)
 if not hunter then return t.holyShock and 3 or 1 end
 if b and (b.at or b.level or 60)>=60 and (t.striderKick or t.laceratingStrikes or t.predatorsEdge) then
  if b.gear[17] then return 7 end
  if (db.items[b.gear[16]] or {}).hand==4 then return 9 end
 end
 if t.striderKick then return 7 end
 if t.laceratingStrikes or t.predatorsEdge then return 9 end
 if t.loneWolf then return 5 end
 if t.bestialWrath or t.summonHawk then return 3 end
 return 1
end
-- The rotation of the closest known build.
function D.auto(b)
 local x=class.builds[D.detect(b.talents,b)]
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
-- A cat strikes as fast as the beast that was tamed: Faster Attack I to VII, Slower Attack II and III (sim/hunter/pets.go). Its own speed
-- says which one, once what quickens its owner is taken away, out of a fight. Nothing when the client does not say, or when no passive
-- makes that speed: something else quickens it then.
local PACES={.74,.8,1,1.17,1.25,1.33,1.43,1.54,1.67,2}
local function pace(b)
 local function speed(unit)
  local ok,s=pcall(UnitAttackSpeed,unit)
  return ok and not (issecretvalue and issecretvalue(s)) and type(s)=="number" and s>0 and s or nil
 end
 if type(UnitAttackSpeed)~="function" or InCombatLockdown and InCombatLockdown() then return end
 local hers,his,mine=speed("pet"),speed("player"),db.items[b.gear[16]]
 if not hers or not his then return end
 local quick=2/hers/((mine and mine.speed or 2)/his)
 for _,rate in ipairs(PACES) do if math.abs(quick/rate-1)<.012 then return rate~=1 and rate or nil end end
end
-- The beast at his side, by its family: what a Hunter hears of when he calls another one (UI.lua). Nothing while it is away.
-- The number of the family is the same in every language, and the client gives it after its name (UnitDocumentation.lua).
local NUMBERS={[1]="Wolf",[2]="Cat",[3]="Spider",[4]="Bear",[5]="Boar",[6]="Crocilisk",[7]="CarrionBird",[8]="Crab",[9]="Gorilla",[11]="Raptor",[12]="Tallstrider",[20]="Scorpid",[21]="Turtle",
 [24]="Bat",[25]="Hyena",[26]="BirdOfPrey",[27]="WindSerpent",[45]="CoreHound",[50]="Fox"}
local function beast()
 if not hunter or not UnitCreatureFamily then return end
 local ok,name,number=pcall(UnitCreatureFamily,"pet")
 if not ok then return end
 local secret=issecretvalue or function() end
 local known=not secret(number) and NUMBERS[number or 0]
 if known and class.families[known] then return known end
 if secret(name) or type(name)~="string" then return end
 for k,v in pairs(class.families) do if name==v.name or name:lower()==k:gsub("(%l)(%u)","%1 %2"):lower() then return k end end
end
if hunter then D.beside=beast end
function M.live(state)
 local b=inventory()
 local r=C.Read(state)
 if r.talents and next(r.talents) and M.validTalents(r.talents) then
  b.talents=r.talents
  local x=class.builds[D.detect(b.talents,b)]
  b.options={style=x.style,pet=x.pet}
 elseif not next(r.talents or {}) and (b.level or 60)<60 and C.untouched(b.level) then
  -- No point placed yet: that is a tree like another, not an unreadable one.
  b.talents,b.bare={},true;D.auto(b)
 else
  local closest=D.detect({})
  D.choose(b,closest);b.fallback=closest
 end
 b.beast=beast()
 if b.beast then
  b.options.pet=b.beast
  if b.beast=="Cat" then b.options.petSpeed=pace(b) end
 end
 b.dpsVersion=1
 return b
end
function D.migrate(b,live)
 M.migrate(b,live,function() b.talents=M.copy(live.talents);b.options=M.copy(live.options);b.fallback=live.fallback end)
end
-- Until 0.26.1 every sheet of a Paladin was for his fights, and none said so. The raid that it was prepared for tells it,
-- or the lack of the mark that his sheets carry since they fight. No other class ever fought without saying so.
if class.key=="PALADIN" then function D.older(b) return b.autoRaid~=nil or not b.dpsVersion end end
function M.rateKey(id,enchant)
 if points() then return end
 if enchant then return id==7940 and "e7940" or nil end
 if info.observed[id] then return "summon"..id end
 return info.rate[id] and id or nil
end
-- What the engine plays (ManaEngine.lua). low: the boots that help against a target that is nearly dead.
local plays={damage=true,extra=true,mana=true,armor=true,buff=true,taken=true,strike=true,whelp=true,shahram=true,form=true,frail=true}
local uses={delivery=true,guardian=true,medallion=true,badge=true,mana=true,infused=true,refocus=true}
D.low={[278501]={crit=6}}
D.grip={[278264]=2} -- hit of the off hand
local function known(x)
 if not x then return false end
 if x.bleedStrength or x.manaPotion then return true end
 if x.onUse and (uses[x.onUse.custom or 0] or x.onUse.step) then return true end
 if x.onUse and not x.onUse.stats and x.onUse.custom~="eranikus" and x.onUse.custom~="periodic" and x.onUse.custom~="damage" then return false end
 for _,a in ipairs(x.procs or {}) do
  if a.rateKey or not plays[a.kind] then return false end
 end
 return x.procs or x.onUse
end
function M.partialItem(id)
 if points() then return itemWarning(id) end
 if info.observed[id] or info.missing[id] then return true end
 if D.read and D.read[id] or D.low[id] or D.grip[id] then return false end
 return db.items[id] and db.items[id].special and not known(I.items[id]) and not info.out[id]
end
function M.partialEnchant(e)
 if points() then return enchantWarning(e) end
 return enchantWarning(e) and not known(I.enchants[e.id]) and not info.enchOut[e.id]
end
-- b.at: the level where the fights are played, 60 when it says nothing. Below it the bare character is the one of Growth.lua, and
-- every rank is one that this level can learn. b.lack: the points of weapon skill that a hand lacks. b.unlearned: the ranks that the
-- client says he has not learned, by spell.
function M.build(b,settings)
 local p=aggregate(b,settings,not points())
 if points() then return p end
 -- What only the other roles of a Paladin look at stays out of his fights.
 local vigor,tank=p.stats.hp or 0,class.key=="PALADIN" and DeltaSimFoe.on()
 if class.key=="PALADIN" and not tank then for word in pairs(p.stats) do if not DeltaSimArmory.fights[word] and word~="phys" then p.stats[word]=nil end end end
 settings=settings or {}
 local level=(not D.sheet or D.levels) and b.at or 60 -- D.levels: an engine that builds its sheet from here and knows every level
 local bare=level<60 and DeltaSimGrowth.bare(b.race,level) or nil
 p.level=level;p.unlearned=b.unlearned;p.shots=b.shots;p.race=b.race;p.duration=settings.duration or 180;p.durationVariation=settings.durationVariation or 5
 p.target=M.copy(settings.target or M.target)
 local here=M.areas(p.target)
 p.target.biomes=next(here) and here or nil;p.target.snowy=here[3]
 p.talents=M.share(b.talents);p.options=M.copy(b.options)
 if class.key=="PALADIN" then p.options.style=tank and "tank" or p.options.style~="tank" and p.options.style or nil end
 p.buffs=M.share(b.buffs);p.lived=b.lived;p.consumes=M.share(b.consumes)
 p.stones=M.copy(b.stones);p.poisons={};p.enchants={};p.rates=M.copy(settings.rates or {})
 p.equipment=M.copy(b.gear);p.ench=M.copy(b.ench)
 -- A Night Elf runs a fiftieth faster (core/racials.go).
 local pace=b.race=="NightElf" and 7.14 or 7
 p.run=pace
 local t,has=p.stats,p.talents
 local function warn(msg) p.warnings[#p.warnings+1]=msg end
 if b.fallback then warn(T("warn.model",S.modelName(class.builds[tonumber(b.fallback) or 1].name))) end
 local function add(stats)
  for k,v in pairs(stats or {}) do t[k]=(t[k] or 0)+v end
 end
 local skill,flat,hunts={},{},{}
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
   if i.skills then for k,v in pairs(i.skills) do skill[k]=(skill[k] or 0)+v end end
   local e=M.enchant(b,s)
   if e then
    flat[s]=e.flat;add(M.hunt(e,p.target,hunts))
    if s==8 then p.run=pace*(1+(runSpeed[e.id] or 0)) end
    if s>=16 then p.enchants[s==16 and "mh" or s==17 and "oh" or "bow"]=e.id end
   end
   local stone=M.stone(b.stones[s])
   if M.stoneFits(i,stone) then add(stone.stats);flat[s]=(flat[s] or 0)+(stone.flat or 0) end
  end
 end
 -- What gives attack power or critical strikes gives as much to his shots, unless it says otherwise.
 local function give(q)
  add(q)
  if q.crit and not q.rcrit then add({rcrit=q.crit}) end
  if q.ap and not q.rap then add({rap=q.ap}) end
 end
 local both=hunter and give or add
 local outfits=D.outfits and D.outfits() or db.sets
 for id,n in pairs(p.sets) do
  -- Below level 60 the statistics of the other sets are read as where nothing fights, from the spells of their bonuses (Armory.lua):
  -- only a bonus that does something else is left out, and said.
  local gives,missed=outfits[id],n>=2 and not outfits[id]
  if missed and bare and db.setGives[id] then
   local played=I.sets[id] and I.sets[id].shared and I.sets[id].bonuses or {}
   gives,missed=db.setGives[id],false
   for qty in pairs(db.setOpen[id]) do missed=missed or n>=qty and not played[qty] end
  end
  for qty,stats in pairs(gives or {}) do if n>=qty then both(M.setStats(id,qty,stats,here)) end end
  if missed then warn(T("warn.set",db.setNames[id] or T("warn.anySet"))) end
 end
 if (p.sets[2101] or 0)>=4 and p.target.mob==1 then add({ap=36,rap=36}) end
 if (p.sets[2106] or 0)>=4 and p.target.mob==8 then add({ap=36});p.slays=hunter and 36 or nil end
 if (p.sets[261] or 0)>=2 and p.target.mob==6 then both({ap=30}) end
 for k,on in pairs(b.buffs) do if on then
  local a=M.gives(b,k,p.target);if k~="trueshotAura" or not has.trueshotAura then add(a) end
  if a and a.crit then add({rcrit=a.crit}) end
 end end
 give(M.brews(b))
 for id in pairs(b.consumes) do
  local a=db.consumes[id]
  if a then
   if a.kind==1 then
    p.potion=a;p.potionID=id
    -- The armor that one of them gives helps a tank alone.
    local firm=DeltaSimFoe and DeltaSimFoe.on() and DeltaSimFoe.potions[id]
    if firm then p.potion={name=a.name,cd=a.cd,duration=a.duration,stats={firm=firm}}
    elseif not D.potions[id] and not a.damage and id~=250951 and not next(a.stats) then warn(T("warn.potion",a.name)) end
   elseif id==12450 then p.juju=true
   elseif a.kind==5 and a.damage and ((id~=13180 and id~=22151) or p.target.mob==8) then
    if a.stun and p.target.level>=63 then warn(T("warn.stun",a.name)) else p.bomb=a end
   elseif a.kind~=6 and a.kind~=12 and not M.brew(id,a) then give(a.stats) end
   local prey=a.mobs and a.mobs[p.target.mob]
   if prey then add(prey);if hunter then p.slays=(p.slays or 0)+(prey.ap or 0) end end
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
  return {type=i.wt or "Ranged",speed=i.speed,min=lo+(flat[s] or 0),max=hi+(flat[s] or 0),skill=(skill[k] or 0)-(b.lack and b.lack[s] or 0),two=i.hand==4}
 end
 p.mh,p.oh,p.bow=weapon(16),weapon(17),weapon(18)
 if D.sheet then return D.sheet(p,b,skill,skills) end
 local style=p.options.style
 if has.shieldsworn and not tank then warn(T("warn.shield")) end
 if not b.loose and not M.validTalents(has) then p.error=T("error.ranks") end
 if hunter and style~="sv_melee" and not p.bow then p.error=T("error.ranged") end
 if (not hunter or style=="sv_melee" or style=="sv_weave") and not p.mh then p.error=M.unarmed() end
 local r=bare and {0,0,0,0} or races[b.race] or races.Human -- a bare character already has what his people adds
 local times=M.times(b,p.target)
 local mult=(b.buffs.greaterBlessingOfKings and 1.10 or b.buffs.campFishBowl and 1.08 or 1)*times.all
 p.primaryMult=mult
 if times.hurt~=1 then p.hurt=times.hurt end -- all that he deals (Engine.lua, E.Run)
 local function stat(base,index,key,bonus)
  return math.floor((base+r[index]+(t[key] or 0))*mult*(1+bonus)*times[key]+1e-8)
 end
 p.strength=stat(bare and bare.str or hunter and 55 or 105,1,"str",.02*(has.divineStrength or 0))
 p.agility=stat(bare and bare.agi or hunter and 125 or 65,2,"agi",.03*(has.lightningReflexes or 0))
 p.intellect=stat(bare and bare.int or hunter and 65 or 70,3,"int",.02*(has.divineIntellect or 0))
 -- The Human Spirit: 10 % (core/racials.go).
 p.spirit=stat(bare and bare.spi or hunter and 70 or 75,4,"spi",b.race=="Human" and .10 or 0)
 -- What the level gives alone: some spells cost a share of it.
 p.baseMana=bare and bare.mana or hunter and 1720 or 1512
 p.mana=p.baseMana+20+(p.intellect-20)*15+(t.mana or 0)
 -- His health, for what an Undead takes from it (ManaEngine.lua).
 if b.race=="Undead" then p.maxHealth=(bare and bare.hp or 1381)+20+(math.floor(((bare and bare.sta or 101)+(t.sta or 0))*mult*times.sta+1e-8)-20)*15+vigor end
 p.mp5=t.mp5 or 0
 local aim=.20*(has.carefulAim or 0)*p.intellect
 p.ap=(t.ap or 0)+(hunter and ((bare and bare.ap or 100)+p.strength+p.agility+aim) or ((bare and bare.ap or 160)+2*p.strength))
 -- Trueshot Aura, at the rank of his level (HunterCombat.lua): none in a fight that is played without it (Beta.lua, B.without).
 local shot=has.trueshotAura and hunter and bare and D.known(p)
 local aura=shot and (shot.trueshot and shot.trueshot.points or 0) or has.trueshotAura and 90 or 0
 p.rap=(t.rap or 0)+(hunter and ((bare and bare.rap or 110)+2*p.agility+aim+aura) or 0)
 p.sp=(t.sp or 0)+.12*(has.championOfTheLight or 0)*p.intellect
 p.holy=t.holy or 0
 local hit=(t.hr or 0)/10+(has.surefooted or has.precision or 0)+(b.race=="Dwarf" and 1 or 0)
 -- A percentage of hit serves the blows and the shots (t.hit), or the shots alone (t.rhit).
 p.grip=D.grip[b.gear[10]]
 p.hit=hit+(t.hit or 0);p.spellHit=hit+(t.sh or 0);p.rangedHit=p.hit+(t.rhit or 0)
 local cr=(t.cr or 0)/14+(has.lethalAttacks or 0)+2*(has.conviction or 0)+(b.race=="Human" and 1 or 0)
 -- Critical strikes of a point of Agility and of Intellect, for the engine too (ManaEngine.lua).
 p.perAgility=bare and DeltaSimGrowth.agility(level) or hunter and .0189 or .0506
 p.perIntellect=bare and DeltaSimGrowth.intellect(level) or hunter and .0165 or .0167
 p.agiCrit=p.agility*p.perAgility
 p.baseCrit=hunter and 0 or .7
 p.crit=cr+p.agiCrit+p.baseCrit+(t.crit or 0)
 p.rangedCrit=p.crit-(t.crit or 0)+(t.rcrit or 0)
 p.baseSpellCrit=hunter and 3.6 or 3.5
 p.spellCrit=cr+(t.sc or 0)+p.baseSpellCrit+p.intellect*p.perIntellect
 p.expertise=(t.er or 0)/10+(t.exp or 0);p.armorPen=t.arp or 0
 -- Each piece quickens by one per cent, the counterweight of a two-handed weapon by three at once.
 p.hasteMult=(1+(t.haste or 0)/1000)*1.01^(t.speed or 0)*(b.ench[16]==34 and 1.03/1.01^3 or 1)
 if b.race:find("Skyborne") then p.hasteMult=p.hasteMult*1.02 end
 p.hasteMult=p.hasteMult*times.quick
 -- The same pieces shorten the global cooldown of his spells. The counterweight only quickens the weapon.
 p.castHaste=p.hasteMult/(b.ench[16]==34 and 1.03 or 1)
 p.hasteMult=p.hasteMult*times.swift
 p.rangedSpeed=(b.race:find("Skyborne") and 1.02 or 1)*(1+(t.haste or 0)/1000)*1.01^(t.rspeed or 0)*(hunter and bare and 1+select(2,D.supplies(p))/100 or p.options.noQuiver and 1 or 1.15)*times.quick
 if times.quick~=1 then p.quick=times.quick end -- his hawks too (HunterCombat.lua)
 if tank then D.armed(p,b) end
 return p
end
