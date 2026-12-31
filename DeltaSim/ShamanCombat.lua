-- The Shaman who casts: lightning, Flame Shock, his own totems. The clock is in CasterEngine.lua; the numbers of the class
-- stand here, in the layout of Casters.lua. D.fight prepares a profile and leaves in `own` what the engine calls. The list
-- of priorities is that of WoWSims Forever (ui/specs/shaman/elemental/defaults.siml), with the choices of the player as
-- conditions. docs/CHAMAN.md
local class=DeltaSimClasses and DeltaSimClasses.active
if not class or class.key~="SHAMAN" or not class.combat then return end
local M,D,X=DeltaSimProfiles,class.combat,DeltaSimCasters
local min,max,floor,huge=math.min,math.max,math.floor,math.huge
local C={}
X.class=C
-- Rows of WoWSims Forever e8b256906e33bcbfd9bc4af3ee9dc34d1b2371fb (MIT): tests/shaman.py compares them.
C.spells={
chainLightning={id=10605,name="Chain Lightning",school="nature",base=510,gain=13.2,spread=.1111111,coef=.714,cost=495,cast=2.5,gcd=1.5,cd=6,category=85,
 talents={direct={concussion=1},crit={callOfThunder=1},bonus={elementalFury=1},cast={elementalAlacrity=1},cost={callOfThunder=2,convection=1}}},
chainOverload={id=408484,name="Chain Lightning",school="nature",base=255,gain=6.6,spread=.1149425,coef=.357,
 talents={direct={concussion=1},crit={callOfThunder=1},bonus={elementalFury=1}}},
earthShock={id=10414,name="Earth Shock",school="nature",base=531,gain=0,spread=.0527307,coef=.386,cost=450,gcd=1.5,cd=6,category=19,
 talents={direct={concussion=1},bonus={elementalFury=1},cost={convection=1,shamanisticFocus=1},cd={reverberation=1}}},
fireNova={id=408345,name="Fire Nova",school="fire",cost=375,gcd=1.5,cd=10,category=35,talents={cd={trialByFire=2}}},
fireNovaBlast={id=408428,name="Fire Nova",school="fire",base=239,gain=6.5,spread=.1097852,coef=.143,
 talents={direct={callOfFlame=1,trialByFire=1},bonus={elementalFury=1}}},
flameShock={id=10448,name="Flame Shock",school="fire",base=245,gain=8.5,coef=.214,dot={tick=64,coef=.1,period=3,count=4},cost=345,gcd=1.5,cd=6,category=19,
 talents={direct={callOfFlame=1},ticks={callOfFlame=2},bonus={elementalFury=1},cost={convection=1,shamanisticFocus=1},cd={reverberation=1}}},
flameShockBook={id=29228,name="Flame Shock",school="fire",base=292,gain=0,coef=.214,dot={tick=80,coef=.1,period=3,count=4},cost=410,gcd=1.5,cd=6,category=19,
 talents={direct={callOfFlame=1},ticks={callOfFlame=2},bonus={elementalFury=1},cost={convection=1,shamanisticFocus=1},cd={reverberation=1}}},
lightningBolt={id=15208,name="Lightning Bolt",school="nature",base=353,gain=8.4,spread=.1083521,coef=.714,cost=220,cast=2.5,gcd=1.5,speed=20,
 talents={direct={concussion=1},crit={callOfThunder=1},bonus={elementalFury=1},cast={elementalAlacrity=1},cost={callOfThunder=2,convection=1}}},
lightningBolt8={id=10392,name="Lightning Bolt",school="nature",base=240,gain=7.5,spread=.1137124,coef=.714,cost=160,cast=2.5,gcd=1.5,speed=20,
 talents={direct={concussion=1},crit={callOfThunder=1},bonus={elementalFury=1},cast={elementalAlacrity=1},cost={callOfThunder=2,convection=1}}},
magmaTotem={id=10587,name="Magma Totem",school="fire",cost=650,gcd=1,dur=20,talents={cost={totemicFocus=1}}},
magmaPulse={id=10581,name="Magma Totem",school="fire",base=73,gain=0,coef=.033,talents={direct={callOfFlame=1},bonus={elementalFury=1}}},
manaSpring={id=10497,name="Mana Spring Totem",school="frost",cost=100,gcd=1,dur=300,talents={cost={totemicFocus=1}}},
manaTide={id=1325256,name="Mana Tide Totem",school="frost",cost=60,gcd=1,cd=300,category=591,dur=13,talents={cost={totemicFocus=1}}},
overload={id=408477,name="Lightning Bolt",school="nature",base=176.5,gain=4.2,spread=.1131222,coef=.357,speed=20,
 talents={direct={concussion=1},crit={callOfThunder=1},bonus={elementalFury=1}}},
overload8={id=408474,name="Lightning Bolt",school="nature",base=120,gain=3.75,spread=.114094,coef=.357,cast=3,speed=20,
 talents={direct={concussion=1},crit={callOfThunder=1},bonus={elementalFury=1}}},
searingAttack={id=10436,name="Searing Totem",school="fire",base=47,gain=0,spread=.2978723,coef=.017,cast=2.2,speed=19,talents={direct={callOfFlame=1},bonus={elementalFury=1}}},
searingTotem={id=10438,name="Searing Totem",school="fire",cost=170,gcd=1,dur=55,talents={cost={totemicFocus=1}}},
strengthOfEarth={id=10442,name="Strength of Earth Totem",school="nature",cost=225,gcd=1,dur=300,talents={cost={totemicFocus=1}}},
windfuryTotem={id=10614,name="Windfury Totem",school="nature",cost=250,gcd=1,dur=300,talents={cost={totemicFocus=1}}},
}
C.talents={
ancestralKnowledge={{2,4,6,8,10}},
callOfFlame={{5,10,15},{5,10,15},{3000,6000,9000}},
callOfThunder={{5},{-50}},
concussion={{1,2,3,4,5}},
convection={{-2,-4,-6,-8,-10}},
elementalAlacrity={{-170,-330,-500}},
elementalFocus={{10}},
elementalFury={{20,40,60,80,100}},
lightningOverload={{10,20,30}},
maelstromWeapon={{-20,-20,-20,-20,-20},{6,7,8,9,10},{5,5,5,5,5},{1,3,5,7,9}},
mentalQuickness={{15,30},{15,30}},
mindfulness={{17,33,50}},
restorativeTotems={{5,10,15,20,25}},
reverberation={{-200,-400,-600,-800,-1000}},
shamanisticFocus={{-45}},
thunderingStrikes={{1,2,3,4,5}},
tidalFocus={{-2,-4,-6,-8,-10},{1,2,3,4,5},{1,2,3,4,5}},
totemicFocus={{-5,-10,-15,-20,-25}},
trialByFire={{10,20},{-2000,-4000},{10000,20000}},
}
-- Seconds, stacks, points of each effect. The rows that Mana Spring, Mana Tide and Water Shield set off hold the mana.
C.auras={
clearcasting={id=16246,dur=15},
gatheringStorm={id=26123,e={5}},
lightningMastery={id=16166,dur=15,cd=120,e={-500,-100}},
manaSpring={id=10494,e={10}},
manaTide={id=1325257,every=3,e={363}},
masterySet={id=1301711,e={-30000}},
naturesSwiftness={id=16188,cd=180},
stormcaller={id=26121,dur=8,e={50}},
stormcallerSet={id=26119,chance=20},
totemSet={id=28818,e={-12}},
springSet={id=29171,e={25}},
waterMana={id=408511,e={2}},
waterShield={id=408510,dur=600,stacks=3,icd=3.5},
}
-- ---- what only he can wear. The statistics of each step of a set come from the reference (caster_bench, RS_EFFECTS).
for id,steps in pairs({
[1]={[5]={sc=1}},
[121]={[5]={sh=2}},
[123]={[5]={cr=21}},
[143]={[2]={sh=2}},
[144]={[2]={sp=20}},
[162]={[2]={int=10}},
[163]={[5]={sh=1}},
[185]={[3]={sp=18},[6]={mp5=8}},
[186]={[6]={mp5=8}},
[187]={[3]={sp=18},[6]={mp5=8}},
[301]={[6]={sta=20}},
[386]={[2]={sta=20}},
[442]={[2]={sc=1}},
[443]={[3]={mp5=12}},
[469]={[2]={sta=5}},
[470]={[2]={sta=5},[3]={sc=1}},
[471]={[2]={sta=5}},
[472]={[2]={sta=5},[3]={sc=1}},
[476]={[2]={mp5=4}},
[483]={[2]={sta=5}},
[484]={[2]={sta=5}},
[486]={[2]={sta=5}},
[488]={[2]={sta=5},[3]={sc=1}},
[489]={[2]={sh=1}},
[490]={[2]={mp5=3}},
[491]={[3]={sp=28}},
[538]={[6]={sta=20}},
[1679]={[3]={mp5=8},[6]={sp=23}},
[2088]={[6]={sta=20}},
[2089]={[2]={sta=20}},
[2090]={[2]={sp=15},[6]={sta=20}},
[2091]={[2]={sta=20},[6]={sp=15}},
[2092]={[2]={sp=15},[6]={sta=20}},
[2093]={[2]={sta=20},[6]={sp=15}},
[2094]={[2]={sp=23},[6]={sta=20}},
[2095]={[2]={sta=20},[6]={sp=23}},
[2096]={[2]={sp=23},[6]={sta=20}},
[2097]={[2]={sta=20},[6]={sp=23}},
[2109]={[2]={spi=10},[4]={sp=9}},
[2110]={[2]={cast=1}},
[2111]={[2]={sh=1},[4]={sp=14}},
[2136]={[3]={sta=15}},
}) do X.sets[id]=steps end
X.shocks={[301]=4,[538]=4,[2088]=4,[2090]=4,[2092]=4,[2094]=4,[2096]=4,[386]=3,[2089]=3,[2091]=3,[2093]=3,[2095]=3,[2097]=3}
X.against[535]={[3]={mob=8,times=1.02}}
X.against[2111]={[4]={mob=4,stats={sp=21}}}
-- every: any spell with a price counts, a totem too.
X.bonuses[185]={[5]={id=450608,on="cast",ppm=1,every=true,kind="mana",spell=27782,mana={200,200}}}
X.bonuses[187]={[5]={id=450626,on="cast",ppm=1,every=true,kind="buff",spell=27775,stats={sp=65},dur=10}}
X.bonuses[1679]={[4]={id=450626,on="cast",ppm=1,every=true,kind="buff",spell=27775,stats={sp=65},dur=10}}
X.uses[19344]={spell=23734,dur=20,cd=300,category=1141,categoryCd=20,key="natureAligned"}
X.uses[22678].lands=true -- a bolt on its way as the talisman is used counts too
-- Read by number below: totems of the ranged slot, a claw, a necklace, boots.
local RELIC={storm=23199,thunder=228176,rage=22395,burning=272433,charged=263412,icon=249398,maelstrom=272432,elders=278963,sustaining=23200}
for _,id in pairs(RELIC) do X.idle[id],X.read[id]=true,true end
for _,id in ipairs({280607,19609,278238}) do X.idle[id],X.read[id]=true,true end
-- What the pages say of them, and of the crystal.
DeltaSim.language.follow(function()
 local tips,texts=DeltaSimEffectInfo.tips,DeltaSim.texts
 for id in pairs(X.read) do tips[id]=texts["relic."..id] end
 tips[280607],tips[19609],tips[278238]=texts["relic.228176"],texts["effect.cheapSpring"],texts["effect.cheapSpells"]
 tips[19344]=D.tell(19344)
end)
-- What changes nothing for him: the blow of a weapon that he never swings, what answers to a hit that he takes or to his
-- death, heals, runs (the last three lines) or belongs to Stormstrike. Lightning Shield never strikes: nobody hits him.
for _,id in ipairs({1168,1204,1318,1979,2243,2299,3194,4264,5443,6907,7717,7726,7730,7747,7753,8367,9404,9423,9449,9458,9486,11607,11608,11726,11861,12528,12641,12769,12796,
 13016,13243,13375,17073,18168,18825,18826,18845,19169,19323,19956,21134,22191,22194,22198,22345,22396,23005,209625,249443,251533,272431,272591,272838,273046,273293,273817,273841,
 273842,274290,274430,274608,275649,278216,278264,278440,279249,280604,280605,286982,288900,3416,18047,266153,
 16518,16573,22857,272484,272538,272609,273336,273344,273355,274176,274183,274192,274198,274206,274217,
 20050,20051,20091,20092,20111,20121,20122,20129,20154,20155,20156,20182,20199,20200,20202,20210}) do X.idle[id]=true end
-- The preparation of his page (defaults.siml). He brings his own Mana Spring and his own Mana Tide.
M.raid.manaSpringTotem,M.raid.manaTideTotems=nil,nil
M.food={[13512]=true,[13935]=true,[13454]=true,[250343]=true,[6373]=true,[250338]=true,[250341]=true,[250335]=true,[8423]=true,[12662]=true,[13444]=true,[250937]=true}

-- ---- the sheet
local V=D.V
function D.value(T)
 return {int=V(T,"ancestralKnowledge"),crit=V(T,"thunderingStrikes"),hit=V(T,"tidalFocus",3)+V(T,"maelstromWeapon",4),casting=V(T,"mindfulness")/100}
end
function D.finish(p,b,warn)
 local relic=p.equipment[18]
 if b.race=="Dwarf" then p.spellHit=p.spellHit+1 end -- racials.go, Artisan's Precision
 p.sp=p.sp+V(p.talents,"mentalQuickness",2)/100*p.intellect
 if relic==RELIC.icon then p.castingRegen=p.castingRegen+.08 end
 -- Two totems ask for what these fights do not hold: Maelstrom Weapon, and a Flame Shock that Fire Nova makes longer.
 if relic==RELIC.maelstrom and (p.talents.maelstromWeapon or 0)>0 or relic==RELIC.elders and (p.target.count or 1)>1 then
  p.partial[18]=DeltaSim.text("part.effect");warn(M.slotNames[18].."   ·   "..p.partial[18])
 end
end
-- Below level 60 his spells have the last rank that he learned (ShamanRanks.lua), an overload that of the bolt that it doubles.
D.ranks=DeltaSimCasterRanks
local twins={lightningBolt="overload",chainLightning="chainOverload"}
local function learned(p)
 local known=D.known(p,C.spells)
 for word,copy in pairs(twins) do
  known[copy]=nil
  for j,q in ipairs(D.ranks[word]) do
   if known[word] and known[word].id==q[1] then
    local r=D.ranks[copy][j]
    known[copy]=setmetatable({id=r[1],base=r[6],gain=max(0,min(p.level,r[4])-r[2])*r[7],spread=r[8],coef=r[9]},{__index=C.spells[copy]})
   end
  end
 end
 if known.searingTotem then known.searingTotem.dur=known.searingTotem.given end
 return known
end
-- What his own fight shows (Beta.lua): the spells that he does without.
local shown={noFlame="flameShock",noChain="chainLightning",noEarth="earthShock",noFireTotem="searingTotem"}
function D.played(p,casts,fights)
 for key,word in pairs(shown) do
  local n=0
  for _,row in ipairs(D.ranks[word]) do n=n+(casts[row[1]] or 0) end
  p.options[key]=n<.5*fights
 end
end
-- An elemental Shaman who spares his mana strikes with his weapon after a shock or a totem, never between two bolts: three times in twenty
-- seconds up to level 34 among the real ones, not at all later (docs/AVANT-60.md). These fights cast without a pause: they have no such
-- blow, and this is the share of the damage of a weapon that the others get from it, misses and armor counted.
function D.blows(level) return level<35 and .28 or 0 end
-- ---- what the pages ask. One list of priorities, whatever the talents.
function D.style() return "elemental" end
function D.lists() return {"elemental"} end
D.uses={elemental={nature=.85,fire=.15}}
D.hurts={fire=true,nature=true}
D.books={bookFlame=29228}
D.cooldowns={{16166,"lightningMastery"}}
function D.habits(b,flag)
 local T,out=b.talents,{}
 local function add(...) out[#out+1]=flag(...) end
 add("noFlame",true,10448);add("noChain",true,10605)
 if T.lightningMastery then add("noMastery",true,16166) end
 add("noLowRank",true,10392);add("noFireTotem",true,10438)
 if (DeltaSimDB.target.count or 1)>1 then add("noNova",true,408345) end
 add("noSpring",true,10497)
 if T.manaTideTotem then add("noTide",true,1325256) end
 if T.waterShield then add("noWater",true,408510) end
 add("noGroupTotems",true,10442)
 add("bookFlame",false,29228,true)
 return out
end
local icons={["Earth Shock"]=10414,["Lightning Bolt"]=15208,["Lightning Bolt (R8)"]=10392,["Lightning Bolt overload"]=408438,["Chain Lightning"]=10605,["Chain Lightning overload"]=408438,["Flame Shock"]=10448,["Flame Shock burn"]=10448,
 ["Fire Nova"]=408345,["Searing Totem"]=10438,["Magma Totem"]=10587,["Strength of Earth Totem"]=10442,["Windfury Totem"]=10614,["Mana Spring Totem"]=10497,["Mana Tide Totem"]=1325256,
 ["Lightning Mastery"]=16166,["Nature's Swiftness"]=16188,["Blood Fury"]=20572,Berserking=20554}
function D.icon(name,b)
 if b.options.bookFlame and (name=="Flame Shock" or name=="Flame Shock burn") then return D.books.bookFlame end
 return icons[name]
end

function D.fight(c,f,own,k)
 local p=c.profile
 local T,o=p.talents,p.options
 local BEFORE,AFTER,BUSY=D.BEFORE,D.AFTER,D.BUSY
 local roll,now,soon,react=k.roll,k.now,k.soon,k.react
 local wear,shed,usable,ready,others,left,full,targets=k.wear,k.shed,k.usable,k.ready,k.others,k.left,k.full,k.targets
 local A,rows=C.auras,C.spells
 -- A spell that he has not learned keeps its row of level 60 there: the list below level 60 only casts what he knows.
 local young=p.level<60
 local known=young and learned(p) or nil
 if young then rows=setmetatable({},{__index=function(_,key) return known[key] or C.spells[key] end}) end
 local relic,sets=p.equipment[18],p.sets
 local function has(id) for _,slot in ipairs(M.slots) do if p.equipment[slot]==id then return true end end end
 local function points(id,step) return (sets[id] or 0)>=step end
 local cursed=p.target.curseOfElements and 1.10 or 1
 local always=p.steadyMult or 1
 -- A Dwarf or a Troll hurts Beasts by a twentieth more, a Skyborne Elementals. Engine.lua gives it to every source at the end:
 -- the blow of a totem, which takes nothing from it, gives it back here.
 local versus=c.vsMob and 1.05 or 1

 -- ---- what lasts a while
 local clear={dur=A.clearcasting.dur} -- the next spell costs nothing
 local surely={dur=15} -- Revelation: the next spell strikes critically
 local aligned={mods={direct=1.2,ticks=1.2,price=1.2},dur=20} -- Natural Alignment Crystal
 local swift=false -- Nature's Swiftness
 local storm -- Lightning Mastery
 local stormAt=-huge
 own.sure=function(dur) wear(surely,dur) end
 own.item=function(key,dur) if key=="natureAligned" then wear(aligned,dur) end end
 own.bolt=function() return aligned.on and 1.2 or 1 end
 local wits=V(T,"mentalQuickness",2)/100
 if wits>0 then own.wits=function(n) k.buff({sp=wits*n},1) end end
 local function sure() return surely.on and 100 or 0 end

 -- ---- Elemental Focus: one roll per cast, a miss included, and one per overload as it leaves. What a cast gives, or its
 -- own overload, is not for that very cast (talents_elemental.go, applyElementalFocus).
 local focus=V(T,"elementalFocus")/100
 local fresh=false
 own.free=focus>0 and function() return clear.on end or nil
 local function echoed()
  if focus>0 and roll("clearcasting overload")<focus then wear(clear);return true end
 end

 -- ---- the spells
 local S={}
 local function spell(key,how,row)
  S[key]=k.spell(row or rows[key],how)
  return S[key]
 end
 -- A price less so many points, before the percents.
 local function cheaper(one,less,times)
  if one.raw>0 then one.cost=one.cost*(one.raw-less)/one.raw*(times or 1);one.raw=one.raw-less end
 end
 -- Lightning. Its overload is a copy that lands by itself, and the pieces of the caster do not hear it.
 local surge=V(T,"lightningOverload")/100
 local charged=relic==RELIC.storm and function() return 33 end or nil
 local thunder=(relic==RELIC.thunder and 1 or 0)+(has(280607) and 1 or 0)
 local quicker=1
 local function quick() return swift and 0 or storm and storm.on and quicker or 1 end
 local function bolt(key,name,worth)
  local copy=spell(key=="lightningBolt" and "overload" or "overload8",{name="Lightning Bolt overload",harmful=false,proc=true,echo=true,sure=sure,power=charged,worth=worth})
  local one=spell(key,{name=name,sure=sure,power=charged,quick=quick,worth=worth,land=function()
   if surge>0 and roll("overload")<surge then k.send(copy);echoed() end
  end})
  copy.critStatic,one.critStatic=copy.critStatic+thunder,one.critStatic+thunder
  if relic==RELIC.charged then cheaper(one,5) end
  return one
 end
 local LB=bolt("lightningBolt","Lightning Bolt")
 -- Rank 8 is of level 44: it keeps four fifths of a chance that counts levels (aura_helpers.go, SpellLevelShare).
 local weak=bolt("lightningBolt8","Lightning Bolt (R8)",.8)
 quicker=(LB.castTime+A.lightningMastery.e[1]/1000)/LB.castTime
 -- Chain Lightning: every hit is drawn before any lands, then its overloads leave, each on as many enemies.
 local keep=.7*(points(502,3) and 1+A.gatheringStorm.e[1]/100 or 1)
 local amounts,crits={},{}
 local function chain(one,copy)
  local n,share=min(3,targets()),1
  for i=1,n do
   local amount,critical=k.strike(one,i==1 and one.main or one.adds)
   amounts[i],crits[i]=amount and amount*share,critical
   share=share*keep
  end
  local more=0
  for i=1,n do
   if amounts[i] then
    k.deal(one,amounts[i],crits[i],i==1)
    if copy and surge>0 and roll("chain overload")<surge/3 then more=more+1 end
   else one.r.miss=one.r.miss+1 end
  end
  for _=1,more do
   chain(copy)
   if echoed() then fresh=true end
  end
 end
 local fork=spell("chainOverload",{name="Chain Lightning overload",harmful=false,proc=true,echo=true,sure=sure,power=charged})
 local CL=spell("chainLightning",{sure=sure,power=charged,quick=function() return swift and 0 or 1 end,act=function() chain(S.chainLightning,fork) end})
 local wait=CL.cd

 -- ---- Flame Shock: a blow, then a burn that reads the spell power at each tick and can strike critically
 local flames={}
 local aim=1
 local burning=o.bookFlame and not young and rows.flameShockBook or rows.flameShock
 local rage=relic==RELIC.rage and 1.02 or 1
 local FS=spell("flameShock",{sure=sure,land=function() flames[aim].start() end},burning)
 FS.mult=FS.mult*rage
 -- What he wears in the arenas: his shocks strike critically 2 % more often, once whatever he wears (item_sets_auto_gen.go).
 for id,step in pairs(X.shocks) do if points(id,step) then FS.critStatic=FS.critStatic+2;break end end
 if relic==RELIC.charged then cheaper(FS,5) end
 do
  local d=burning.dot
  local mult=(1+V(T,"callOfFlame",2)/100)*rage*cursed*always
  local count=d.count+(V(T,"callOfFlame",3)/1000+(relic==RELIC.burning and 3 or 0))/d.period
  for i=1,min(3,k.crowd) do
   flames[i]=k.burn(d.period,count,{name="Flame Shock burn",critMult=FS.critMult,crit=function() return FS.critStatic end,
    tick=function() return ((d.tick+d.coef*k.spellPower("fire"))*mult*k.ticks()+d.coef*k.taken()*cursed) end})
  end
 end

 -- ---- his totems: one of each element, and what each does for him
 local stood={}
 local thrift=points(527,2) and 1+A.totemSet.e[1]/100 or 1
 local function dear() return aligned.on and 1.2 or 1 end
 local function totem(key,element,act)
  local one=spell(key,{harmful=false,price=dear,act=function()
   stood[element]=now()+rows[key].dur
   if act then act() end
  end})
  cheaper(one,key=="manaSpring" and has(19609) and 20 or 0,thrift)
  return one
 end
 local function blow(key,how)
  how.name,how.harmful,how.proc,how.dull=rows[key].name,false,true,true
  local one=spell(key,how)
  one.mult=one.mult/always/versus -- a set against one kind of creature is not for a totem either
  return one
 end
 -- Searing Totem strikes 2.2 s after it stands, then every 2.425 s. Magma Totem strikes every two seconds, the last time as it
 -- goes (fire_totems.go).
 local dart=blow("searingAttack",{})
 local shots=k.pulses(function() k.send(dart) end)
 local period=dart.row.cast+.225
 local searing=totem("searingTotem","fire",function() shots(floor((rows.searingTotem.dur-dart.row.cast)/period)+1,period,dart.row.cast) end)
 local wave=blow("magmaPulse",{})
 local waves=k.pulses(function() if now()>=0 then k.sweep(wave) end end)
 local lava=rows.magmaTotem.dur+V(T,"trialByFire",3)/1000
 local magma=totem("magmaTotem","fire",function() stood.fire=now()+lava;waves(lava/2,2) end)
 local nova=blow("fireNovaBlast",{sure=sure})
 nova.dull,nova.echo,nova.mult=false,true,nova.mult*always*versus
 local FN=spell("fireNova",{act=function() k.sweep(nova) end})
 -- Mana Spring: ten points every two seconds, rounded down with its talent and its set. The group's own counts once.
 local spring={dur=rows.manaSpring.dur}
 do
  local mine=floor(A.manaSpring.e[1]*(1+V(T,"restorativeTotems")/100)*(points(527,4) and 1+A.springSet.e[1]/100 or 1)+1e-9)*2.5
  spring.stats={mp5=math.max(0,mine-(p.buffs.manaSpringTotem and DeltaSimProfiles.part(p,"manaSpringTotem","mp5",X.buffs.manaSpringTotem.mp5 or 0) or 0))}
 end
 local tidal={dur=rows.manaTide.dur,stats={mp5=A.manaTide.e[1]*5/A.manaTide.every}}
 local MS=totem("manaSpring","water",function() wear(spring) end)
 local MT=T.manaTideTotem and not o.noTide and totem("manaTide","water",function() shed(spring);wear(tidal) end) or nil
 local earth=totem("strengthOfEarth","earth")
 local air=totem("windfuryTotem","air")
 if has(278238) then for _,one in pairs(S) do cheaper(one,0,.99) end end

 -- ---- Water Shield: three globes, one for each critical blow of a spell of his, 2 % of the mana, 3.5 s apart
 local globes,globeAt=0,-huge
 local function drink() k.gain(full()*A.waterMana.e[1]/100) end
 -- ---- Stormcaller's Garb, three pieces: one cast of lightning or of a shock in five
 local wrath=points(501,3) and {dur=A.stormcaller.dur,stats={nature=A.stormcaller.e[1]}} or nil
 local function angry() wear(wrath) end
 own.landed=function(one,_,critical)
  if critical and globes>0 and not one.proc and now()>=globeAt then
   globes=globes-1;globeAt=now()+A.waterShield.icd
   soon(drink)
  end
 end
 own.done=function(one)
  if not one.harmful then return end
  local kept=fresh
  fresh=false
  if focus>0 then
   if roll("clearcasting")<focus then wear(clear);kept=true end
   if clear.on and not kept then shed(clear) end
  end
  if surely.on then shed(surely) end
  if swift and one.castTime>0 then swift=false end
  if wrath and one~=FN and roll("stormcaller")<A.stormcallerSet.chance/100 then soon(angry) end
 end

 -- ---- the abilities beside the spells. Those that have a line of their own wait for it.
 local function line(m) return m and k.spell({name=m.name,cd=m.cd or m.categoryCd,category=m.category},{harmful=false,act=m.play}) end
 local potion,rune=line(k.take("potion")),line(k.take("rune"))
 local mastery
 if T.lightningMastery then
  -- Chain Lightning starts no cooldown while it lasts.
  storm={dur=A.lightningMastery.dur,start=function() stormAt=now();CL.cd=0 end,fade=function() CL.cd=wait end,reset=function() CL.cd=wait end}
  if not o.noMastery then
   mastery=line({name="Lightning Mastery",cd=A.lightningMastery.cd+(points(2111,5) and A.masterySet.e[1]/1000 or 0),play=function() wear(storm) end})
  end
 end
 local racial=line(k.take("bloodFury") or k.take("berserking"))
 if T.naturesSwiftness and D.quick(p,A.naturesSwiftness.cd) then k.major({name="Nature's Swiftness",cd=A.naturesSwiftness.cd,play=function() swift=true end}) end

 -- ---- the list of priorities (defaults.siml)
 -- A line that names a cooldown goes ahead of the spell in waiting. Less than .4 s before it is back, it is waited for.
 local function call(one)
  local at=ready(one)
  if not at then return end
  if at>now() then while others() do end;return one,at end
  if k.held()==one then return one,at end -- it was waited for: the engine starts it
  k.begin(one)
  return true
 end
 local function go(one)
  local at=usable(one)
  if at then return one,at end
 end
 local function gone(element) return stood[element]+react()<=now() end
 local useShock,useChain,useNova,useLow=not o.noFlame,not o.noChain,not o.noNova,not o.noLowRank
 local useFire,useSpring,useGroup=not o.noFireTotem,not o.noSpring,not o.noGroupTotems
 -- The page names Lightning Mastery in the line of Chain Lightning. Who does not have it casts it at a single target as long as his mana
 -- pays for a Lightning Bolt after the other until the end: it costs twice as much for a fifth more damage.
 local thrifty=not T.lightningMastery
 local function rich() return left()>=(f.duration-now())/k.castTime(LB)*k.cost(LB) end
 own.list=function(mode)
  if mode==BUSY then return end
  local one,at
  local many=targets()>1
  if mode~=BEFORE then
   local share=left()/full()
   if potion and share<.80 then one,at=call(potion);if one then return one,at end end
   if rune and share<.70 then one,at=call(rune);if one then return one,at end end
   -- Mana Tide takes the place of the spell in waiting: a totem uses the global cooldown.
   if MT and share<.50 then one,at=go(MT);if one then return one,at end end
  end
  if mode~=AFTER then
   if useGroup and gone("earth") then one,at=go(earth);if one then return one,at end end
   if useFire and gone("fire") then one,at=go(many and magma or searing);if one then return one,at end end
   if useSpring and gone("water") then one,at=go(MS);if one then return one,at end end
   if useGroup and gone("air") then one,at=go(air);if one then return one,at end end
  end
  if mode~=BEFORE then
   if others() then return true end
   if many or flames[1].left>0 or not useShock then
    if mastery then one,at=call(mastery);if one then return one,at end end
    if racial then one,at=call(racial);if one then return one,at end end
   end
  end
  if mode==AFTER then return end
  -- At a single target it waits for nothing: another Lightning Bolt goes while its cooldown ends (30 December 2026).
  if useChain and (many or (not thrifty or rich()) and not (storm and storm.on and now()-stormAt>=react())) then
   one,at=go(CL)
   if one and (many or at<=now()) then return one,at end
  end
  if many and useNova and stood.fire>now() then one,at=go(FN);if one then return one,at end end
  if useShock then
   for i=1,min(#flames,targets()) do
    if flames[i].left==0 then
     at=usable(FS)
     if at then aim=i;return FS,at end
     break
    end
   end
  end
  if useLow and left()/full()<.20 then one,at=go(weak);if one then return one,at end end
  return go(LB)
 end

 -- ---- below level 60: what the few real elemental Shamans of the reports cast at one creature (docs/AVANT-60.md). Flame Shock opens, then
 -- Chain Lightning and Lightning Bolt; until level 30 Earth Shock comes between two Flame Shocks and Searing Totem stands beside them.
 if young then
  local ES=spell("earthShock",{sure=sure})
  local function mine(word,one) return known[word] and one or nil end
  local bolt_,chain_,flame,earth_,fire=mine("lightningBolt",LB),useChain and mine("chainLightning",CL),useShock and mine("flameShock",FS),not o.noEarth and p.level<30 and mine("earthShock",ES),useFire and p.level<30 and mine("searingTotem",searing)
  own.list=function(mode)
   if mode==BUSY then return end
   if mode~=BEFORE then
    if others() then return true end
    if mode==AFTER then return end
   end
   local one,at
   local remain=f.duration-now()
   if flame and flames[1].left==0 and remain>6 then one,at=go(flame);if one then aim=1;return one,at end end
   if fire and gone("fire") and remain>8 then one,at=go(fire);if one then return one,at end end
   -- An Earth Shock would hold the next Flame Shock back: it waits until the burn lasts longer than their cooldown.
   if earth_ and (not flame or flames[1].left>0 and flames[1].ends()-now()>=earth_.cd or remain<=6) then one,at=go(earth_);if one then return one,at end end
   if chain_ then one,at=go(chain_);if one then return one,at end end
   if bolt_ then return go(bolt_) end
  end
 end

 -- ---- the start: Water Shield, then a totem each second from the fourth one before the fight. The first blow leaves at zero.
 local scene=0
 own.reset=function()
  scene,swift,fresh,aim,stormAt,globes,globeAt=0,false,false,1,-huge,0,-huge
  stood.earth,stood.air,stood.fire,stood.water=-huge,-huge,-huge,-huge
  k.regen()
  if young then f.distance=5 else k.from(-5.5) end -- the creature runs to him
 end
 own.prologue=function()
  scene=scene+1
  if scene==1 then
   if T.waterShield and not o.noWater then globes=A.waterShield.stacks+(relic==RELIC.sustaining and 1 or 0) end
  else
   local one
   if scene==2 then one=useGroup and earth elseif scene==3 then one=useGroup and air elseif scene==4 then one=useSpring and MS
   elseif scene==5 then one=useFire and (k.crowd>1 and (p.target.addStart or 0)<=0 and magma or searing) end
   if one then k.begin(one) end
  end
  k.look(min(0,scene-5))
 end
 if young then own.prologue=nil end
end
