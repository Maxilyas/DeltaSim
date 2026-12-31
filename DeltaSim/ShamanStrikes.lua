-- One fight of a Shaman who strikes, from behind at level 60: his swings, what sits on his weapon, Stormstrike, the shocks,
-- the lightning that Maelstrom Weapon makes instant, his totems and his mana. Below level 60 he plays what he has learned, alone in
-- front of a creature that strikes him (D.known, solo; docs/AVANT-60.md). E.Prepare and E.NewFight replace the Rogue's
-- (Engine.lua, Abilities.lua) and are built like the Warrior's: what a profile decides is settled once, everything a fight
-- reads often is a local. His numbers and his preparation are in ShamanProfiles.lua, unusual effects in Extras.lua. File
-- names in the comments are those of the reference, github.com/wowsims/forever. docs/CHAMAN.md
local class=DeltaSimClasses.active
if not class or class.key~="SHAMAN" or class.engine~="mana" then return end
local M,E,I,D=DeltaSimProfiles,DeltaSimEngine,DeltaSimItems,class.combat
local min,max,floor,ceil,huge=math.min,math.max,math.floor,math.ceil,math.huge
local MOD,MUL,snap=E.MOD,E.MUL,E.snap
-- A press is remembered during the last 0.4 s of a cooldown (spell_queueing.go). A trigger acts 10 ms later (aura_helpers.go).
-- He answers what he sees in a tenth of a second (reaction_time of his page), and a bolt flies five yards at 20 yards a second.
local QUEUE,LATER,REACT,FLIGHT=.4+1e-9,.01,.1,.25
-- His spells at level 60 (spells_auto_gen.go): base and gain with the level, spread, share of the spell power, price.
D.spells={
 bolt={id=15208,name="Lightning Bolt",school="nature",base=353,gain=8.4,spread=.1083521,coef=.714,cost=220},
 echo={id=408477,name="Lightning Bolt overload",school="nature",base=176.5,gain=4.2,spread=.1131222,coef=.357},
 chain={id=10605,name="Chain Lightning",school="nature",base=510,gain=13.2,spread=.1111111,coef=.714,cost=495,cast=2.5,cd=6},
 fork={id=408484,name="Chain Lightning overload",school="nature",base=255,gain=6.6,spread=.1149425,coef=.357},
 earth={id=10414,name="Earth Shock",school="nature",base=531,gain=0,spread=.0527307,coef=.386,cost=450,cd=6,binary=true},
 frost={id=10473,name="Frost Shock",school="frost",base=506,gain=3.6,spread=.056,coef=.386,cost=430,cd=6,binary=true},
 flame={id=10448,name="Flame Shock",school="fire",base=245,gain=8.5,coef=.214,cost=345,cd=6,tick=64,burn=.1,count=4},
 flameBook={id=29228,name="Flame Shock",school="fire",base=292,gain=0,coef=.214,cost=410,cd=6,tick=80,burn=.1,count=4},
 nova={id=408345,hit=408428,name="Fire Nova",school="fire",base=239,gain=6.5,spread=.1097852,coef=.143,cost=375,cd=10},
 magma={id=10587,hit=10581,name="Magma Totem",school="fire",base=73,gain=0,coef=.033,cost=650,dur=20},
 searing={id=10438,hit=10436,name="Searing Totem",school="fire",base=47,gain=0,spread=.2978723,coef=.017,cost=170,dur=55},
 storm={id=17364,name="Stormstrike",cost=122,cd=8},
 wind={id=10614,name="Windfury Totem",cost=250,dur=300,gust=246},
 strength={id=10442,name="Strength of Earth Totem",cost=225,dur=300,str=42},
 strengthBook={id=25361,name="Strength of Earth Totem",cost=275,dur=300,str=53},
 grace={id=10627,name="Grace of Air Totem",cost=250,dur=300,agi=77},
 graceBook={id=25359,name="Grace of Air Totem",cost=310,dur=300,agi=89},
 spring={id=10497,name="Mana Spring Totem",cost=100,dur=300,drops=10},
 tide={id=1325256,name="Mana Tide Totem",cost=60,dur=13,cd=300,drops=363},
 water={id=408510,name="Water Shield",cost=0},
 shield={id=10432,hit=26363,name="Lightning Shield",school="nature",base=178,gain=0,coef=.267,cost=370}, -- below level 60 alone
 rage={id=425336,name="Rage of the Farseer",dur=25,cd=180,haste=1.3},
 -- What sits on his weapon: attack power, fire for each second of the weapon, frost and its strikes a minute.
 windfury={id=439440,name="Windfury Weapon",ap=333},
 flametongue={id=10444,name="Flametongue Weapon",school="fire",base=28.1,gain=0,coef=.1},
 frostbrand={id=16353,name="Frostbrand Weapon",school="frost",base=158,gain=11.2,coef=.1,ppm=9,binary=true},
 rockbiter={id=16313,name="Rockbiter Weapon",ap=653},
}
local SPELLS=D.spells
-- The spells that Clearcasting pays (its class mask), and his totems.
local FOCUS={bolt=true,chain=true,earth=true,frost=true,flame=true,flameBook=true,nova=true}
local TOTEMS={"wind","strength","strengthBook","grace","graceBook","spring","tide","magma","searing"}

-- ---- below level 60
-- For each spell the last rank that this level can learn and that the client does not call unknown (ShamanStrikeRanks.lua). One of
-- which he has no rank keeps its row and says "none": nobody casts it. The numbers of a rank come after its spell, its level, its mana
-- and the last level that adds to it.
local BLOW,POWER={"base","gain","spread","coef"},{"ap","gain"}
local NUMBERS={bolt=BLOW,echo=BLOW,chain=BLOW,fork=BLOW,earth=BLOW,frost=BLOW,flame={"base","gain","coef","tick","burn"},nova={"base","gain","spread","coef","hit"},magma={"base","coef","hit"},
 searing={"base","spread","coef","dur","hit"},wind={"gust"},strength={"str"},grace={"agi"},spring={"drops"},tide={"drops"},shield={"base","hit"},windfury=POWER,rockbiter=POWER,flametongue={"base","gain"},frostbrand={"base","gain","hit"}}
local BOOKS={flameBook=true,strengthBook=true,graceBook=true}
-- What real fights take away from the row of a rank. Each fire of the second rank of Flametongue Weapon deals two points less, before the
-- talent: 1,100 hits of seven Shamans, levels 19 to 24, weapons of 2.2 to 3.6 seconds, 0 to 108 spell power (tests/low_enhancement.py). The
-- first rank has none of it; nobody has fought with the third one yet.
local LESS={[8027]=2}
local ladders=DeltaSimStrikeRanks
function D.known(p)
 local level,missing,out=p.level or 60,p.unlearned or {},{}
 for key,row in pairs(SPELLS) do
  local S,list,rank={},ladders[key],nil
  for word,v in pairs(row) do S[word]=v end
  for j=list and #list or 0,1,-1 do if list[j][2]<=level and not missing[list[j][1]] then rank=list[j];break end end
  if rank then
   S.id,S.cost=rank[1],S.cost and rank[3]
   for k,word in ipairs(NUMBERS[key]) do S[word]=rank[4+k] end
   if S.gain then S.gain=S.gain*(min(level,rank[4])-rank[2]) end
   -- What sits on a weapon is told in whole points: its attack power, its fire for each second of the weapon (effect.go, AverageAt).
   if S.ap then S.ap,S.gain=floor(S.ap+S.gain+1e-6),nil
   elseif key=="flametongue" then S.base,S.gain,S.less=floor(S.base+S.gain+1e-6)/100,0,LESS[rank[1]] end
  elseif list or BOOKS[key] then S.none=true end
  out[key]=S
 end
 return out
end
-- How he plays there: what he has learned, as half at least of those who level do it alone on one creature (docs/AVANT-60.md). Flametongue
-- on his weapon until he learns Windfury, Searing Totem and Flame Shock before level 30, Earth Shock at any level, neither Fire Nova nor
-- Lightning Shield. An option that says yes or no comes first.
local function solo(w,o,known,level)
 local function can(key) return not known[key].none end
 if not w.imbue or not can(w.imbue) then w.imbue=o.imbue~="none" and (can"windfury" and "windfury" or can"flametongue" and "flametongue" or can"rockbiter" and "rockbiter") or false end
 w.bookFlame,w.bookStrength,w.bookGrace=nil,nil,nil
 if w.air=="grace" and not can"grace" then w.air="wind" end
 if w.air=="wind" and not can"wind" then w.air=false end
 if o.fire==nil then w.fire=level<30 and "searing" end
 if w.fire=="magma" and not can"magma" then w.fire="searing" end
 if w.fire and not can(w.fire) then w.fire=false end
 w.earth,w.spring,w.bolt,w.chain=w.earth and can"strength",w.spring and can"spring",w.bolt and can"bolt",w.chain and can"chain"
 w.flame=w.flame and (o.noFlame==false or level<30) and can"flame"
 if w.shock and not can(w.shock) then w.shock=can"earth" and "earth" or false end
 w.nova=o.noNova==false and can"nova"
 w.shield=o.noShield==false and can"shield"
end
-- In a fight of his own he does what he did there: casts, by spell, in so many fights (Beta.lua). A totem of five minutes, a shield of
-- ten and what sits on his weapon were often there before it: nothing is said of them when nobody saw them.
function D.played(p,casts,fights)
 local o=p.options
 local function often(...)
  local n=0
  for _,key in ipairs({...}) do for _,rank in ipairs(ladders[key]) do n=n+(casts[rank[1]] or 0) end end
  return n>=.5*fights
 end
 o.noFlame,o.noNova=not often"flame",not often"nova"
 o.shock=often"frost" and not often"earth" and "frost" or often"earth" and "earth" or "none"
 o.fire=often"magma" and "magma" or often"searing" and "searing" or "none"
 if often"shield" then o.noShield=false end
 if p.talents.stormstrike then o.noStorm=(casts[17364] or 0)<.5*fights end
end

function E.Prepare(p)
 local T=p.talents or {}
 local function t(name) return T[name] or 0 end
 local tgt,gear,sets=p.target or {},p.equipment or {},p.sets or {}
 local c={profile=p,encounter=tgt,talents=T,race=p.race,mh=p.mh,dw=false}
 c.norm=p.mh.type=="Dagger" and 1.7 or p.mh.two and 3.3 or 2.4
 local level=p.level or 60
 local low=level<60
 local rows=low and D.known(p) or SPELLS
 c.level=level
 -- A creature of a lower level is easier to strike (target.go). At level 60 the addon counts every enemy as one of his level at least.
 local diff=min(3,(tgt.level or 63)-level)
 if not low then diff=max(0,diff) end
 c.targetLevel=tgt.level or 63
 c.mhTable=E.attackTable(diff,p.mh.skill or 0)
 c.mhTable.hit,c.mhTable.expertise=(p.hit or 0)/100,(p.expertise or 0)/100
 c.auraCritSupp=diff>=3 and E.mech.auraCritSuppression or 0
 -- A creature that he faces parries and blocks. It strikes him too, and Spirit Weapons lets him parry (talents_enhancement.go).
 c.front=tgt.front and true or false
 c.parries=c.front and tgt.strikes~=false and T.spiritWeapons and DeltaSimGrowth.parry(p,diff) or nil
 -- Its blows count: one that he dodges can bring Stormstrike back, one that lands uses a charge of his shield. He dodges as often as his
 -- Agility strikes critically, 1.7 % beside it (target.go; base_stats.go, ClassBaseDodge).
 if c.front and tgt.strikes~=false then
  local s,less=p.stats or {},.2*diff
  local def=.04*(s.def or 0)
  c.dodges=max(0,(p.agiCrit or 0)+1.7+2*(T.anticipation or 0)+(s.dodge or 0)/12+(s.dodgep or 0)+def-less)/100
  c.lands=1-max(0,5-less+def)/100-c.dodges-(c.parries or 0)
 end
 -- What his Agility gives, and the 1.7 % that every Shaman has: a boss takes nothing from these (spell_result.go, physicalCritSuppression).
 c.sheetCrit,c.agiCrit,c.perAgility=p.crit or 0,(p.agiCrit or 0)+1.7,p.perAgility or .0508
 c.spellMissBase,c.spellHit,c.spellCrit=E.mech.spellMissByLevelDiff[diff] or max(0,.04+.01*diff),(p.spellHit or 0)/100,(p.spellCrit or 0)/100
 local ways=D.ways(p.options)
 if low then solo(ways,p.options or {},rows,level) end
 -- What comes back in two minutes or more: who fights one creature after the other seldom has it. options.cooldowns says whether it is
 -- played, as for the Rogue (Abilities.lua).
 c.long=(p.options or {}).cooldowns
 if c.long==nil then c.long=not (low and c.front) end
 c.ways=ways
 -- What sits on the weapon (weapon_imbues.go), and what Elemental Weapons adds to each.
 local more=t"elementalWeapons"
 c.windPower=rows.windfury.ap*(1+(({.13,.27,.40})[more] or 0))
 c.ap=p.ap+(ways.imbue=="rockbiter" and rows.rockbiter.ap*(1+(({.07,.13,.20})[more] or 0)) or 0)
 -- The target.
 c.targetArmor,c.armorReduction=tgt.armor or 3731,tgt.armorReduction or 0
 c.armorConstant=400+85*level -- weighed against the level of who strikes (spell_resistances.go)
 c.majorArmor=tgt.exposeArmor and 2250 or 0
 c.minorArmor=(tgt.curseOfRecklessness or tgt.faerieFire) and 505 or 0
 c.sunder=tgt.sunder and not tgt.exposeArmor
 c.armorPen,c.flatPhysical=p.armorPen or 0,p.stats and p.stats.phys or 0
 c.slayer=1
 for id in pairs(D.slayer) do if (sets[id] or 0)>=3 and tgt.mob==8 then c.slayer=1.02 end end
 c.magicTaken=(tgt.curseOfElements and 1.1 or 1)*c.slayer
 c.natureTaken=c.magicTaken
 c.baseHaste,c.castSpeed=p.hasteMult or 1,p.castSpeed or 1
 -- ---- his spells, once the talents, the relic and the sets are counted: mult for the damage, crit in chances, bonus what a
 -- critical strike is worth.
 local relic=gear[18]
 c.relic=relic
 local function points(id,n) return (sets[id] or 0)>=n end
 local function worn(id) for _,slot in ipairs(M.slots) do if gear[slot]==id then return true end end end
 local spells={}
 c.spells=spells
 for key,row in pairs(rows) do
  local S={key=key,focus=FOCUS[key],crit=0,bonus=1.5+.1*t"elementalFury",mult=c.magicTaken,spread=0,gcd=1.5}
  for word,v in pairs(row) do S[word]=v end
  spells[key]=S
 end
 for _,key in ipairs({"bolt","echo","chain","fork","earth"}) do spells[key].mult=spells[key].mult*(1+.01*t"concussion") end
 local thunder=.01*((relic==228176 and 1 or 0)+(worn(280607) and 1 or 0))
 for _,key in ipairs({"bolt","echo","chain","fork"}) do
  local S=spells[key]
  S.crit=.05*t"callOfThunder"+((key=="bolt" or key=="echo") and thunder or 0)
  S.power=relic==23199 and 33 or nil
 end
 for _,key in ipairs({"flame","flameBook","nova","magma","searing"}) do spells[key].mult=spells[key].mult*(1+.05*t"callOfFlame") end
 spells.nova.mult=spells.nova.mult*(1+.1*t"trialByFire")
 spells.nova.cd,spells.magma.dur=10-2*t"trialByFire",20+10*t"trialByFire"
 for _,key in ipairs({"flametongue","frostbrand"}) do spells[key].mult=spells[key].mult*(1+.05*more) end
 local shock=0
 for id,n in pairs(D.shockCrit) do if points(id,n) then shock=.02 end end
 for _,key in ipairs({"earth","frost","flame","flameBook"}) do
  local S=spells[key]
  S.mult,S.crit,S.cd=S.mult*(relic==22395 and 1.02 or 1),S.crit+shock,6-.2*t"reverberation"
  S.cost=(S.cost-(relic==263412 and S.tick and 5 or 0))*(t"shamanisticFocus">0 and .55 or 1)
  if S.tick then S.count=S.count+t"callOfFlame"+(relic==272433 and 1 or 0) end
 end
 if relic==263412 then spells.bolt.cost=spells.bolt.cost-5 end
 for _,key in ipairs({"bolt","chain"}) do spells[key].cost=spells[key].cost*(1-.5*t"callOfThunder") end
 for _,key in ipairs({"bolt","chain","earth","frost","flame","flameBook"}) do spells[key].cost=spells[key].cost*(1-.02*t"convection") end
 spells.chain.cast=2.5-(({.17,.33,.5})[t"elementalAlacrity"] or 0)
 spells.shield.mult,spells.shield.cost=spells.shield.mult*(1+.05*t"improvedLightningShield"),spells.shield.cost*(t"shamanisticFocus">0 and .55 or 1)
 if low then spells.storm.cost=floor(.08*p.baseMana+.5) end -- a share of the mana that his level gives, 122 at level 60 (core/mana.go)
 spells.storm.cd=8-(points(2110,5) and .5 or 0)
 spells.storm.mult=worn(280604) and 1.1 or 1
 spells.spring.cost=spells.spring.cost-(worn(19609) and 20 or 0)
 for _,key in ipairs(TOTEMS) do
  local S=spells[key]
  S.cost,S.gcd=S.cost*(1-.05*t"totemicFocus")*(points(527,2) and .88 or 1),1
 end
 if worn(278238) then for _,S in pairs(spells) do if S.cost then S.cost=S.cost*.99 end end end
 -- ---- his totems beside those of the group: the stronger of two alike counts (buffs_auto_gen.go).
 local buffs=p.buffs or {}
 local given=max(buffs.strengthOfEarthTotem2 and 53 or buffs.strengthOfEarthTotem and DeltaSimProfiles.part(p,"strengthOfEarthTotem","str",42) or 0,buffs.campSharpeningWheel and 34 or 0)
 local graced=buffs.graceOfAirTotem2 and 89 or buffs.graceOfAirTotem and DeltaSimProfiles.part(p,"graceOfAirTotem","agi",77) or 0
 for _,key in ipairs({"strength","strengthBook"}) do local S=spells[key];S.gives={str=max(0,S.str-given)} end
 for _,key in ipairs({"grace","graceBook"}) do local S=spells[key];S.gives={agi=max(0,S.agi-graced)} end
 -- Mana Spring: ten points every two seconds, rounded down with its talent and its set.
 local spring=floor(spells.spring.drops*(1+.05*t"restorativeTotems")*(points(527,4) and 1.25 or 1)+1e-9)*2.5
 spells.spring.gives={mp5=max(0,spring-(buffs.manaSpringTotem and DeltaSimProfiles.part(p,"manaSpringTotem","mp5",30) or 0))}
 spells.tide.gives={mp5=spells.tide.drops*5/3}
 c.tide=T.manaTideTotem and c.long and not spells.tide.none and spells.tide
 c.windGiven=buffs.windfuryTotem
 c.wind=c.windGiven or ways.air=="wind"
 c.wisdom=buffs.judgementOfWisdom
 c.jumps=.7*(points(502,3) and 1.05 or 1)
 c.furious=points(1679,4) or points(187,5)
 c.bounty=points(185,5) or points(1667,4)
 c.stormcaller=points(501,3)
 c.mastery=120-(points(2111,5) and 30 or 0)
 c.still=worn(278970) and 15 or 0
 c.chili=p.consumes and p.consumes[12217]
 c.potion,c.drink,c.rune=p.potion,D.potions[p.potionID],p.rune and D.potions[p.rune]
 E.resolveItems(p,c)
 if not c.long then for i=#c.onUse,1,-1 do if (c.onUse[i].def.cd or 0)>=120 then table.remove(c.onUse,i) end end end
 D.hearing(p,c)
 E.listeners(c)
 -- What a strike of Windfury Weapon wakes: the same as an ability, and the bleed of Bloodmail, which counts the swings.
 c.gale={}
 for i,l in ipairs(c.hears.mhSpecial) do c.gale[i]=l end
 for _,l in ipairs(c.hears.mhWhite) do if l.pr.def.gale then c.gale[#c.gale+1]=l end end
 E.prepareExtras(c,p)
 -- Gloves of Holy Might are a row of ManaProfiles.lua here. Another Shaman's Flametongue Totem does nothing beside a Windfury
 -- Totem. An explosive goes beside the global cooldown, which Extras.lua does not know.
 c.holyGloves=nil
 if c.wind then c.flame=nil;c.extra=c.grave end
 c.throw,c.bomb=c.bomb,nil
 for id in pairs(D.unthrown) do if c.throw==DeltaSimCatalog.consumes[id] then c.throw=nil end end
 c.extraCD=c.immolation or c.juju
 c.duration,c.durationVariation=p.duration or 180,p.durationVariation or 0
 return c
end
-- What Engine.lua leaves out, because a Rogue casts nothing and has no mana: the pieces that hear a spell, and those that give
-- mana. A rate per minute counts the time of a cast, a second and a half at least (procs.go).
local own={}
for _,row in pairs(SPELLS) do own[row.name]=true end
-- The Lightning Bolt that a weapon throws is not his: it takes the name of the weapon.
local function named(def,source) return def.label and not own[def.label] and def.label or source end
function D.hearing(p,c)
 for _,pr in ipairs(c.procs) do pr.label=named(pr.def,pr.source) end
 -- casts: a spell that lands. slow: the same for the one that takes time. done: a spell that is over, landed or not. any: what a
 -- copy or the effect of a piece wakes too.
 c.casts,c.slow,c.done,c.any,c.apart={},{},{},{},{}
 local copies={}
 local function add(def,source,weapon)
  local h=def.hears
  local casts,blows=h=="spell" or h=="both" or h=="cast",h=="both" or h=="weapon" or type(h)=="table" and h.mhWhite
  if not casts and def.kind~="mana" or h=="weapon" and not weapon then return end
  if def.onlyFamily and def.onlyFamily~=p.target.family or def.mob and def.mob~=p.target.mob then return end
  if def.stats and (def.stats.haste or 0)<0 then return end
  local ppm=def.ppm
  if def.rateKey then ppm=p.rates and p.rates[def.rateKey];if not ppm or ppm<=0 then return end end
  local pr
  -- An effect that hears both is one: a single internal cooldown.
  for _,other in ipairs(c.procs) do if other.def==def then pr=other end end
  if not pr then
   local id=tostring(def.spell or source)
   copies[id]=(copies[id] or 0)+1
   if copies[id]>1 then id=id.."#"..copies[id] end
   pr={def=def,source=source,label=named(def,source),icd=def.icd or 0,key=tostring(def.spell or source),id=id}
   if blows and def.kind=="mana" then
    pr.mhWhite,pr.mhSpecial,pr.hand=true,type(h)~="table" or h.mhSpecial,h=="weapon" and "mh" or nil
    pr.mhChance,pr.ohChance=ppm and ppm*c.mh.speed/60 or def.chance or 0,0
    pr.index=#c.procs+1;c.procs[pr.index]=pr
   else c.apart[#c.apart+1]=pr end
   c.effects[#c.effects+1]=source..": "..pr.label
  end
  if casts then
   local stream=pr.id.." spell"
   local list=h=="cast" and c.done or c.casts
   list[#list+1]={pr=pr,chance=def.chance or ppm*1.5/60,stream=stream}
   if def.any then c.any[#c.any+1]=list[#list] end
   if list==c.casts then c.slow[#c.slow+1]={pr=pr,chance=def.chance or ppm*max(1.5,c.spells.chain.cast/c.castSpeed)/60,stream=stream} end
  end
 end
 local function all(row,weapon) for _,def in ipairs(row and row.procs or {}) do add(def,row.name or def.label,weapon) end end
 for _,slot in ipairs(M.slots) do
  local row=M.itemEffect(p.equipment[slot],p.target)
  all(row,slot==16)
  if row and row.manaPotion then c.manaPotion=row.manaPotion end
 end
 all(I.enchants[p.enchants and p.enchants.mh],true)
 -- Ironfoe strikes again twice as often against an Orc.
 for _,pr in ipairs(c.procs) do if pr.def.kind=="extra" then pr.mhChance=pr.mhChance*D.times(pr.def.spell,p.target) end end
 local here=M.areas(p.target)
 for _,u in ipairs(c.onUse) do
  local def=u.def
  local times=D.times(def.spell,p.target)
  if times>1 and not def.multiplier then
   def=M.copy(def)
   for _,word in ipairs({"damage","width","dot"}) do def[word]=def[word] and def[word]*times end
   if def.stats then
    def.stats=M.copy(def.stats)
    for word,n in pairs(def.stats) do def.stats[word]=n*times end
   end
   u.def=def
  end
  if def.mana then
   u.mana=def.mana
   for area,times in pairs(def.areas or {}) do if here[area] then u.mana=u.mana*times end end
   u.whole=u.mana*(1+(def.spread or 0)/2)*(def.count or 1)
  end
 end
 local worn={}
 for id in pairs(p.sets or {}) do worn[#worn+1]=id end
 table.sort(worn)
 for _,id in ipairs(worn) do
  local set=M.setEffect(id,p.target)
  for pieces=1,set and p.sets[id] or 0 do
   local bonus=set.bonuses[pieces]
   for _,def in ipairs(bonus and bonus.procs or {}) do add(def,set.name) end
  end
 end
end

function E.NewFight(c)
 local p,T,ways=c.profile,c.talents,c.ways
 local record,spells=c.record,c.spells
 local R -- the streams of the running fight (Engine.lua)
 local function roll(name) local s=R[name]*MUL%MOD;R[name]=s;return s/MOD end
 -- The tests follow a fight through E.trace: cast(t, name, price, mana left), landed(t, name, damage, critical), mana(t, gained, mana).
 local trace=E.trace

 ------------------------------------------------------------------------------
 -- What the profile decides
 ------------------------------------------------------------------------------
 local tbl,low,span,speed=c.mhTable,c.mh.min,c.mh.max-c.mh.min,c.mh.speed
 local baseAP,might,magicTaken=c.ap,c.slayer,c.magicTaken
 local bolt,storm,earth=spells.bolt,spells.storm,spells.earth
 -- Targets: the main one, and the others inside their window. A pause stops the character's own attacks.
 local crowd,targets,pauseAt,pauseEnd
 do
  local enc=c.encounter
  local from,to=enc.addStart or 0,enc.addEnd or huge
  crowd=enc.count and enc.count>=2 and min(8,floor(enc.count)) or 1
  targets=function(at)
   if crowd==1 or at<from or at>=to then return 1 end
   return crowd
  end
  pauseAt=enc.pauseAt or huge
  pauseEnd=enc.pauseAt and enc.pauseAt+(enc.pauseLen or 0) or huge
 end

 ------------------------------------------------------------------------------
 -- What a fight changes
 ------------------------------------------------------------------------------
 local t,duration
 local mhNext -- the swing
 -- The rotation: when it looks next, the spell kept for the end of a cooldown. A look that finds nothing says when another one
 -- can (soonest): idle is its time, and the looks that follow stand a reaction apart from it.
 local lookAt,queued,queueAt,queuedOn,idle,soonest
 local gcdUntil,castUntil,casting
 local castFor=1.5 -- how long the spell that he casts takes
 -- Flurry: swings left, until when, the last critical strike and whether Windfury Weapon struck it, when a swing can count.
 local flurryLeft,flurryUntil,flurryAt,flurryBy,chargeAt
 -- Maelstrom Weapon: stacks, until when, when they changed and how many he saw before.
 local stacks,stacksUntil,stackAt,stackWas
 local clearUntil,markUntil -- Clearcasting, and the mark of Stormstrike on the target
 -- What is read rarely waits in a table: the bonuses of the moment, internal cooldowns, the armor that pieces remove.
 local rare={}
 local stood={} -- until when each totem stands
 local buffAP,buffCrit,buffAgiCrit,buffHaste,phys
 local sunders,cloudAt
 local watch,extraHits -- an on-use effect counts hits; something in Extras.lua hears every hit
 -- Cached values. `stats` changes with every buff: each attack keeps its table for one value of it.
 local stats,armor,armorUntil=0
 local spellStats,spellMiss,spellCrit,sureMiss,pierced
 local sp,fire,nature,frost,deep -- the spell power of the moment, what each school adds, what strengthens every magic damage
 local endsAt -- the end of what lasts a while: found again when one of these moves
 -- Triggers wait 10 ms, first come first served: when, and what (a number of lateEvent, or the function of a buff).
 local lateAt,lateKind,lateHead,lateTail={},{},1,0
 -- What follows the current event in the same instant: Windfury strikes, one more swing (its proc).
 local thenKind,thenRoll,thenCount={},{},0
 -- Timed events in a short list: { t, fn }.
 local events,spare,eventsMoved={},{},false
 local landed,look,X -- defined below

 -- A handler keeps its event by moving its time. An event at `huge` leaves the list and is used again.
 local function schedule(at,fn,data)
  local ev=spare[#spare]
  if ev then spare[#spare]=nil else ev={} end
  ev.t,ev.fn,ev.data=snap(at),fn,data
  events[#events+1]=ev;eventsMoved=true
  return ev
 end
 -- The times written most often are snapped in place (Engine.lua, snap): a call costs more than the sum.
 local function later(kind) lateTail=lateTail+1;lateAt[lateTail],lateKind[lateTail]=floor((t+LATER)*1e6+.5)/1e6,kind end
 local function follow(kind,u) thenCount=thenCount+1;thenKind[thenCount],thenRoll[thenCount]=kind,u end
 -- Something new can be seen from `at` on: at the next of his looks after it.
 local function wake(at)
  if not idle then return end
  local one=snap(idle+REACT*max(1,ceil((at-idle)/REACT-1e-6)))
  if one<lookAt then lookAt=one end
 end

 ------------------------------------------------------------------------------
 -- Mana (core/mana.go): by tenths of a second, and to the very instant when its rate changes. Spirit gives a quarter for
 -- each of the first fifty points and an eighth beyond, but for five seconds after a payment only the share that talents
 -- let through.
 ------------------------------------------------------------------------------
 local mana,full,credited,restAt,steady,flow,share
 local scarce=.06*p.mana -- under it, the bar looks empty (c.dry, read by E.Run)
 local function credit(now,whole)
  local tick=whole and now or floor(now*10+1e-6)*.1
  local elapsed=tick-credited
  if elapsed<=0 then return end
  local rest=0
  if tick>restAt then rest=restAt>credited and tick-restAt or elapsed end
  credited=tick
  mana=mana+elapsed*steady+(rest+(elapsed-rest)*share)*flow
  if mana>full then mana=full end
 end
 local function gain(n)
  credit(t)
  mana=mana+n
  if mana>full then mana=full end
  if trace and trace.mana then trace.mana(t,n,mana) end
  wake(t)
 end
 local function spend(n)
  if n<=0 then return end
  credit(t,restAt<t)
  mana,restAt=mana-n,t+5
  if mana<scarce and not c.dry then c.dry=t end
 end
 local function rates()
  local points=p.spirit+rare.spirit
  flow,steady=min(points,50)/4+max(0,points-50)/8,(p.mp5+rare.mp5)/5
  share=min(1,p.castingRegen+(rare.regenUntil>0 and .5 or 0))
 end

 ------------------------------------------------------------------------------
 -- Speed, power and tables
 ------------------------------------------------------------------------------
 local flurry=1+.06*(T.flurry or 0)
 local function haste()
  local h=c.baseHaste*buffHaste
  if flurryLeft>0 then h=h*flurry end
  if rare.farseerUntil>t then h=h*1.3 end
  if rare.berserkingUntil>t then h=h*1.1 end
  return h
 end
 -- A haste change scales what is left of the swing by old / new speed (attack.go, UpdateSwingTimers).
 local function rescale(f) if mhNext>t then mhNext=snap(t+(mhNext-t)*f) end end
 -- A cast that says so in its row starts the swing again: an oil, a lasso, Lightning Mastery (attack.go, restartMeleeSwings; EV-0334).
 local function restart() mhNext=snap(t+speed/haste()) end
 local front=c.front
 -- Each creature strikes every two seconds: a blow that he parries brings his next swing sooner, one that he parries or dodges can end the
 -- cooldown of Stormstrike (talents_enhancement.go, Improved Stormstrike), one that lands uses his shield. When his target parries one of
 -- his, its next one comes sooner too (guarded).
 local struck,guarded -- the first one is defined with his shield
 if c.lands then
  local target
  local parries,avoids=c.parries or 0,(c.parries or 0)+c.dodges
  local lands,again=avoids+c.lands,({.5,1})[T.improvedStormstrike or 0]
  local function struckBack(ev)
   ev.t=snap(t+2)
   local u=roll("foe hit")
   if u<parries and mhNext>t then mhNext=snap(t+DeltaSimGrowth.sooner(mhNext-t,speed/haste())) end
   if u>=avoids+buffAgiCrit/100 then if u<lands then struck() end
   elseif again and (again==1 or roll("foe avoided")<again) then storm.clock.at=t;wake(t) end
  end
  guarded=function() target.t=snap(t+DeltaSimGrowth.sooner(target.t-t,2));eventsMoved=true end
  c.meet=function() for j=1,crowd do local ev=schedule(roll("foe start")*2,struckBack);if j==1 then target=ev end end end
 end
 -- Damage of the weapon with so much more attack power, for one of its two factors. Blood Fury adds a tenth.
 local function weapon(name,extra,pace)
  local s=R[name]*MUL%MOD;R[name]=s
  local ap=baseAP+buffAP
  if rare.furyUntil>t then ap=ap*1.1 end
  local damage=low+s/MOD*span+(ap+extra)/14*pace
  if rare.jujuUntil>t then return damage/1.03 end
  return damage
 end
 -- Crit chance of a melee hit with `bonus` extra crit points (spell_result.go). Crit from Agility is never suppressed; all
 -- other crit counts as aura crit, suppressed up to 1.8 points.
 local function meleeCrit(bonus)
  local pct=c.sheetCrit+buffCrit+bonus
  local aura=max(0,min(c.auraCritSupp,(pct-c.agiCrit-buffAgiCrit)/100))
  return pct/100-(tbl.critSupp+aura)
 end
 -- Yellow special: miss > dodge, then a separate crit chance of what lands (spell_outcome.go). One draw serves both: once
 -- landed, it is uniform above the misses and dodges, and its top share is the crit chance.
 -- From the front, what the target parries counts with the dodges. blocks: a blow of the weapon that it blocks lands whole and
 -- cannot be critical (OutcomeMeleeWeaponSpecialHitAndCrit).
 local function special(tbl,bonus,canCrit,noDefense,surer,blocks)
  local seen,miss,land,top,guard
  return function(u)
   if seen~=stats then
    seen=stats
    miss=max(0,tbl.miss-tbl.hit-(rare.hit+(surer or 0))/100)
    land=noDefense and miss or miss+max(0,tbl.dodge-tbl.expertise-rare.expertise/100)
    guard=land -- the parries stand above the dodges
    if front and not noDefense then land=land+max(0,tbl.parry-tbl.expertise-rare.expertise/100) end
    top=canCrit==false and 2 or 1-(1-land-(front and blocks and not noDefense and tbl.block or 0))*meleeCrit(bonus)
   end
   if u<miss then return "miss" elseif u<land then
    if guarded and u>=guard then guarded() end
    return "dodge"
   end
   return u>=top and "crits" or "hits"
  end
 end
 -- Damage multiplier of the target's armor (spell_resistances.go). In each category only the strongest debuff counts
 -- (debuffs_auto_gen.go); item debuffs of no category add.
 local function setArmor()
  local major=max(c.majorArmor,450*sunders)
  local a=max(0,c.targetArmor-c.armorReduction-max(c.minorArmor,rare.minor)-max(major,rare.major)-rare.item)
  rare.bare=a -- before his own penetration
  a=max(0,a-c.armorPen-rare.pen)
  armor,armorUntil=max(E.mech.minArmorMult,1-a/(a+c.armorConstant)),huge
 end
 -- A harmful spell: a miss chance, then a separate crit chance of what lands. Spell Piercing beyond the target's resistance
 -- pays out as damage, and helps a spell that does more than hurt to land (spell_resistances.go).
 local function spellTable()
  spellStats=stats
  local hit=c.spellMissBase-c.spellHit-(rare.hit+rare.spellHit)/100
  local points=p.pierce+rare.pierce
  spellMiss,sureMiss=max(0,hit),max(0,hit-points/600)
  local part=points/(points+499)
  pierced=part>=.01 and 1+part or 1
  spellCrit=c.spellCrit+rare.spellCrit/100
 end
 -- The spell power behind this spell. aside: on an enemy beside the first.
 local function power(S,aside)
  local n=sp+(S.school=="nature" and nature or S.school=="fire" and fire or frost)
  if rare.furyUntil>t then n=n*1.1 end
  -- What an Arcanite Dragonling leaves on the first one strengthens his fire (Extras.lua).
  if S.school=="fire" and not aside then return n+X.fire end
  return n
 end
 -- One spell of his on one enemy, settled as it leaves: nothing on a miss, else the damage and whether it is critical. aside: an
 -- enemy beside the first, where the mark of Blackhand's Breadth is not. dull: the blow of a totem, that nothing pierces.
 local function throw(S,aside,dull)
  if spellStats~=stats then spellTable() end
  local name=aside and S.hit2 or S.hit1
  local s=R[name]*MUL%MOD;R[name]=s
  local u=s/MOD
  name=aside and S.damage2 or S.damage1
  s=R[name]*MUL%MOD;R[name]=s
  local miss=S.binary and sureMiss or spellMiss
  if u<miss then return end
  local amount=(S.base+S.gain+S.coef*(power(S,aside)+(S.power or 0)))*(1+S.spread*(s/MOD-.5))*S.mult*deep
  if not dull then amount=amount*pierced end
  local crit=spellCrit+S.crit
  if aside and t<rare.markUntil then crit=crit-rare.mark/100 end
  if u>=1-(1-miss)*crit then return amount*S.bonus,true end
  return amount,false
 end
 local function deal(r,amount,crit)
  if crit then r.crits=r.crits+1 else r.hits=r.hits+1 end
  r.dmg=r.dmg+amount
  if trace and trace.landed then trace.landed(t,r.name,amount,crit) end
 end
 -- The spell of an item, a potion or an explosive (Extras.lua). physical: it rolls the same way and meets the armor instead.
 local function spell(r,base,u,always,noCrit,physical)
  if spellStats~=stats then spellTable() end
  if not always and u<spellMiss then r.miss=r.miss+1;return false end
  if physical then
   if armorUntil<0 then setArmor() end
   base=base*armor*might
  else base=base*magicTaken*deep*(always and 1 or pierced) end
  local crit=not noCrit and u>=(always and 1-spellCrit or 1-(1-spellMiss)*spellCrit)
  deal(r,crit and base*1.5 or base,crit)
  return true
 end

 ------------------------------------------------------------------------------
 -- Stat buffs of effects
 ------------------------------------------------------------------------------
 -- Adds (k = 1) or removes (k = -1) a buff's stats: Strength gives two attack power, Agility crit that the boss never
 -- suppresses, Intellect crit, mana, and with his talents attack power and spell power.
 local function apply(st,k)
  local primary=p.primaryMult or 1
  if st.int or st.spi or st.mp5 then
   credit(t,true)
   rare.spirit,rare.mp5=rare.spirit+k*(st.spi or 0)*primary,rare.mp5+k*(st.mp5 or 0)
   if st.int then
    local wits=k*st.int*p.intMult
    buffAP,sp=buffAP+wits*p.wit,sp+wits*p.mind
    rare.spellCrit=rare.spellCrit+wits*p.critPerInt
    full=full+15*wits
    if mana>full then mana=full end
   end
   rates()
  end
  -- oilPower: Frost and Shadow alone, of which only the first is one of his schools.
  sp=sp+k*(st.sp or 0)
  fire,nature,frost=fire+k*(st.fire or 0),nature+k*(st.nature or 0),frost+k*((st.frost or 0)+(st.oilPower or 0))
  rare.pierce=rare.pierce+k*(st.pierce or 0)
  phys=phys+k*(st.phys or 0)
  buffAP=buffAP+k*((st.ap or 0)+2*(st.str or 0)*primary)
  local crit,rating=(st.agi or 0)*primary*c.perAgility,(st.cr or 0)/14
  buffCrit,buffAgiCrit=buffCrit+k*((st.crit or 0)+rating+crit),buffAgiCrit+k*crit
  rare.spellCrit=rare.spellCrit+k*((st.crit or 0)+(st.sc or 0)+rating)
  rare.hit,rare.spellHit=rare.hit+k*((st.hit or 0)+(st.hr or 0)/10),rare.spellHit+k*((st.spellHit or 0)+(st.sh or 0))
  rare.expertise,rare.pen=rare.expertise+k*(st.expertise or 0),rare.pen+k*((st.armorPen or 0)+(st.arp or 0))
  stats=stats+1;armorUntil=-1
  -- The speed of his blows is not that of his spells.
  local quick=st.haste or st.mhaste or st.speed
  if quick then
   local f=(1+quick/100)^k
   buffHaste=buffHaste*f;rescale(1/f)
  end
  if st.cast then rare.cast=rare.cast*(1+st.cast/100)^k end
 end
 -- Puts up (or refreshes) a timed stat buff; stacking buffs add a stack up to their maximum.
 local buffs={}
 local buff
 do
  local function fade(ev)
   local b=ev.data
   apply(b.stats,-b.stacks)
   b.stacks=0;b.ev=nil;ev.t=huge
  end
  buff=function(key,st,dur,most)
   local b=buffs[key]
   if not b then b={stacks=0};buffs[key]=b end
   if b.stacks==0 then b.stats=st end
   if b.stacks==0 or most and most>1 and b.stacks<most then
    apply(b.stats,1);b.stacks=b.stacks+1
   end
   if b.ev then b.ev.t=snap(t+dur);eventsMoved=true
   else b.ev=schedule(t+dur,fade,b) end
  end
 end

 ------------------------------------------------------------------------------
 -- What a hit brings
 ------------------------------------------------------------------------------
 -- Flurry (talents_enhancement.go): three swings at full speed after a critical strike of any blow. A swing uses one, missed or
 -- not, and so does a strike of Windfury Weapon, half a second apart. Nothing is used in the instant that gave them, save by a
 -- strike of Windfury Weapon after a critical strike that was not one of them.
 local function raging(crit,uses,imbued)
  if crit then
   if flurryLeft==0 then endsAt=-1;rescale(1/flurry) end
   flurryLeft,flurryUntil,flurryAt,flurryBy=3,floor((t+15)*1e6+.5)/1e6,t,imbued
  elseif uses and flurryLeft>0 and t>=chargeAt and (flurryAt~=t or imbued and not flurryBy) then
   chargeAt=snap(t+.5)
   flurryLeft=flurryLeft-1
   if flurryLeft==0 then rescale(flurry) end
  end
 end
 -- Maelstrom Weapon has so many stacks now. He sees what the last tenth of a second brought only after it. Reaching the fifth raises
 -- Maelstrom Ready!, which falls with them or at the next Chain Lightning (talents_enhancement.go).
 local function stacked(n)
  if t-stackAt>=REACT-1e-9 then stackWas=stacks end
  if n==0 then rare.ready=false elseif n==5 and stacks<5 then rare.ready=true end
  stackAt,stacks=t,n
 end
 -- Every item effect that listens to this blow (Engine.lua sorts them by kind of hit). `from` is the proc whose swing this is,
 -- which never hears its own swing (extra_attack.go). `white`: a swing, from which a wound can open another one.
 local function hits(list,from,white)
  for i=1,#list do
   local l=list[i]
   local pr=l.pr
   if pr~=from then
    -- Read the roll before the internal cooldown: hit k has the same luck in both profiles.
    local name=l.stream
    local s=R[name]*MUL%MOD;R[name]=s
    local u,chance=s/MOD,l.chance
    if u<chance and t>=pr.ready then
     if pr.icd>0 then pr.ready=snap(t+pr.icd) end
     pr.fire(u/chance,white)
    end
   end
  end
 end
 local hears=c.hears
 local maelstrom=T.maelstromWeapon and (5+T.maelstromWeapon)*speed/60
 local function named(S)
  S.r=record(S.name)
  S.hit1,S.damage1,S.hit2,S.damage2=S.name.." hit",S.name.." damage",S.name.." adds",S.name.." adds damage"
  return S
 end
 do
  local wind,lasting,wise=c.wind,c.windGiven,c.wisdom
  local furious=c.furious and speed/60
  local windfury=ways.imbue=="windfury"
  -- Flametongue answers each blow with fire, Frostbrand some of them with frost.
  local lick=(ways.imbue=="flametongue" or ways.imbue=="frostbrand") and named(spells[ways.imbue])
  local chance=1
  if lick then
   if lick.ppm then chance=lick.ppm*speed/60 else lick.base=lick.base*speed-(lick.less or 0) end
  end
  local r=c.chili and record("Dragonbreath Chili")
  local function breath(u)
   rare.chiliReady=t+10
   r.casts=r.casts+1
   -- A cone: every other target rolls its own hit and crit, on a second stream.
   for j=1,targets(t) do
    if j>1 then u=roll("chili adds") end
    spell(r,65,u)
   end
  end
  -- A blow has landed. kind: 1 a swing, 2 Stormstrike, 3 a strike of Windfury Weapon, 4 the strike of Windfury Totem.
  landed=function(kind,crit,list,from)
   if flurry>1 then raging(crit,kind==1 or kind==3,kind==3) end
   local s
   if windfury then
    if kind~=3 then
     s=R.windfury*MUL%MOD;R.windfury=s
     if s/MOD<.2 and t>=rare.imbueReady then rare.imbueReady=snap(t+1.5);follow("imbue",0) end
    end
   elseif lick and (chance==1 or roll("imbue")<chance) then
    local amount,critical=throw(lick)
    lick.r.casts=lick.r.casts+1
    if amount then deal(lick.r,amount,critical) else lick.r.miss=lick.r.miss+1 end
   end
   if wind and kind<3 then
    s=R.wind*MUL%MOD;R.wind=s
    -- His own totem falls after five minutes, that of the group always stands.
    if s/MOD<.2 and t>=rare.windReady and (lasting or t<stood.air) then rare.windReady=snap(t+.1);follow("wind",0) end
   end
   if maelstrom and kind~=4 then
    s=R.maelstrom*MUL%MOD;R.maelstrom=s
    if s/MOD<maelstrom then later(3) end
   end
   if wise then
    s=R.wisdom*MUL%MOD;R.wisdom=s
    if s/MOD<.5 then later(2) end
   end
   if furious and kind==1 and roll("furious")<furious then later(5) end
   if list[1] then hits(list,from,kind==1) end
   if r then
    s=R.chili*MUL%MOD;R.chili=s
    if s/MOD<.05 and t>=rare.chiliReady then breath(s/MOD/.05) end
   end
   if rare.spent and crit then rare.spent() end
   if watch then X.landed(kind~=1) end
   if extraHits then X.hits(true,kind~=1) end
  end
 end
 -- A spell of his has landed on an enemy: what the critical strike wakes, Judgement of Wisdom, the pieces that hear spells. A
 -- spell that another one sets off is heard by none of them.
 local answered
 do
  local devastation,wise,globe,list=T.elementalDevastation,c.wisdom,T.waterShield,c.casts
  answered=function(crit,long)
   if crit then
    if devastation then later(1) end
    if globe and rare.globes>0 then later(7) end
    if rare.spent then rare.spent() end
   end
   if wise then
    local s=R["wisdom spell"]*MUL%MOD;R["wisdom spell"]=s
    if s/MOD<.5 then later(2) end
   end
   if list[1] then hits(long and c.slow or list) end
   if watch then X.landed(true) end
  end
 end

 ------------------------------------------------------------------------------
 -- Swings and the strikes of the weapon
 ------------------------------------------------------------------------------
 -- One kind of white attack: the swing, or the one more that an effect grants. Miss > dodge > glance > hit > crit. In front, a
 -- parry counts with the dodges and a blocked blow is no critical strike.
 local function attack(label,src,from)
  local r=record(label)
  local glanceLow,glanceSpan=tbl.glanceMin,tbl.glanceMax-tbl.glanceMin
  local damageRoll,glanceRoll=src.." damage",src.." glance"
  local list,missed=hears.mhWhite,hears.mhMiss
  local seen,miss,dodge,glance,top,guard
  return function(u)
   r.casts=r.casts+1
   if seen~=stats then
    seen=stats
    miss=max(0,tbl.miss-tbl.hit-rare.hit/100)
    dodge=miss+max(0,tbl.dodge-tbl.expertise-rare.expertise/100)
    guard=dodge
    if front then dodge=dodge+max(0,tbl.parry-tbl.expertise-rare.expertise/100) end
    glance=dodge+tbl.glance
    -- Crits take the top of the roll: a change of hit chance never turns one into another outcome.
    top=1-meleeCrit(0)
    if front then top=max(top,glance+tbl.block) end
   end
   if u<dodge then
    if u<miss then
     r.miss=r.miss+1
     if missed[1] then hits(missed,from) end
    else
     r.dodge=r.dodge+1
     if guarded and u>=guard then guarded() end
    end
    if flurryLeft>0 then raging(false,true) end
    return
   end
   local dmg=weapon(damageRoll,0,speed)
   if armorUntil<0 then setArmor() end
   -- A flat damage-taken bonus (Gift of Arthas) lands after the attacker's modifiers, before armor.
   dmg=((dmg+phys)*might+c.gift)*armor
   local crit=u>=top
   if u<glance then
    r.glance=r.glance+1
    dmg=dmg*(glanceLow+roll(glanceRoll)*glanceSpan);crit=false
   elseif crit then r.crits=r.crits+1;dmg=dmg*2
   else r.hits=r.hits+1 end
   r.dmg=r.dmg+dmg
   if trace and trace.landed then trace.landed(t,label,dmg,crit) end
   landed(1,crit,list,from)
  end
 end
 -- A strike with the weapon that rolls like an ability: Stormstrike, Windfury Weapon, Windfury Totem. It answers whether it
 -- landed.
 local function strike(label,src,kind,extra,pace,mult,list)
  local r=record(label)
  local outcome=special(tbl,0,nil,nil,nil,true)
  local hitRoll,damageRoll=src.." hit",src.." damage"
  return function()
   if kind>2 then r.casts=r.casts+1 end
   local s=R[hitRoll]*MUL%MOD;R[hitRoll]=s
   local result=outcome(s/MOD)
   r[result]=r[result]+1
   if result=="miss" or result=="dodge" then
    if kind==3 and flurryLeft>0 then raging(false,true,true) end
    return false
   end
   local base=weapon(damageRoll,extra,pace)
   if armorUntil<0 then setArmor() end
   local dmg=((base+phys)*might*mult+c.gift)*armor
   local crit=result=="crits"
   if crit then dmg=dmg*2 end
   r.dmg=r.dmg+dmg
   if trace and trace.landed then trace.landed(t,label,dmg,crit) end
   landed(kind,crit,list)
   return true
  end
 end
 local gust=c.wind and strike("Windfury Totem","wind",4,spells.wind.none and 0 or spells.wind.gust,speed,1,hears.mhCounted)
 local gale=ways.imbue=="windfury" and strike("Windfury Weapon","imbue",3,c.windPower,speed,1,c.gale)

 ------------------------------------------------------------------------------
 -- Item effects: pr.fire(u, white) plays one trigger (as in WarriorCombat.lua). What only swords and polearms do is not here:
 -- he wields axes, maces, staves, daggers and fists (D.plays, ShamanProfiles.lua).
 ------------------------------------------------------------------------------
 local clearItems
 do
  local debuffs,dots={},{}
  clearItems=function()
   for _,d in pairs(dots) do d.ev=nil end
   for _,d in pairs(debuffs) do d.stacks=0;d.ev=nil end
   for _,pr in ipairs(c.procs) do pr.ready=0 end
   for _,pr in ipairs(c.apart) do pr.ready=0 end
  end
  local function countDebuffs()
   local total,minor,major=0,0,0
   for _,d in pairs(debuffs) do
    if d.stacks>0 then
     local amount=d.def.amount*d.stacks
     if d.def.category=="minor" then minor=max(minor,amount)
     elseif d.def.category=="major" then major=max(major,amount)
     else total=total+amount end
    end
   end
   rare.item,rare.minor,rare.major=total,minor,major
   armorUntil=-1
  end
  local function debuffEnds(ev)
   local d=ev.data
   if t+1e-9<d.untilT then ev.t=d.untilT;return end
   d.stacks=0;d.ev=nil
   countDebuffs();ev.t=huge
  end
  -- Armor taken from the target for a while, by an effect of its own or with the blow that lands.
  local function wearing(key,def)
   local d=debuffs[key] or {stacks=0}
   debuffs[key]=d;d.def=def
   return function()
    d.stacks=min(def.stacks or 1,d.stacks+1)
    d.untilT=snap(t+def.dur)
    countDebuffs()
    if d.ev then d.ev.t=d.untilT;eventsMoved=true else d.ev=schedule(d.untilT,debuffEnds,d) end
   end
  end
  -- Item damage: a magic spell rolls spell hit and spell crit, a physical one the melee table and armor. A wound opened by a
  -- weapon is a strike of the main hand (shared_utils.go, weaponProcStrikeMask): after a white swing it rolls the effects of
  -- the weapon once more. Those that always hit can only crit.
  local function damageEffect(pr,def,r)
   local direct=def.min and def.max and def.max>0
   local from,width=def.min or 0,(def.max or 0)-(def.min or 0)
   local versus=def.versus
   local times=D.times(def.spell,p.target)
   local family=times>1 and times or def.family and def.family==c.family and def.multiplier or versus and (versus.mob and versus.mob==c.mob or versus[c.family or 0]) and versus.times
   local fatal=E.wounds.fatal[def.spell]
   local physical=def.school=="Physical"
   local damageRoll,tickRoll=pr.id.." damage",pr.id.." tick"
   local always,canCrit,torture=def.alwaysHits,def.canCrit,def.torture
   local shot=E.wounds.thrown[def.spell] or def.ranged
   local struck=pr.hand and physical and not shot
   local bonus=struck and 0 or -c.stoneCrit
   local outcome=not def.magic and special(tbl,bonus,canCrit,always or shot,always and 100)
   local wears=def.wears and wearing(pr.key,def.wears)
   local dot=def.dot
   local d=dot and (dots[pr.key] or {untilT=0,foes=1})
   if d then dots[pr.key]=d end
   -- Some reach the enemies around the first (Engine.lua, E.reach): each has its own hit, its own damage and its own critical strike.
   local reach=E.reach[def.spell]
   local jump=reach and reach.keep or 1
   local addHit,addDamage=pr.id.." adds",pr.id.." adds damage"
   local function around(ends)
    local foes,part=1,1
    if spellStats~=stats then spellTable() end
    for _=2,E.reached(reach,targets(t)) do
     part=part*jump
     local u=roll(addHit)
     if u<spellMiss then r.miss=r.miss+1
     else
      foes=foes+1
      if ends then
       local dmg=part*(from+roll(addDamage)*width)*(family or 1)*magicTaken*deep*pierced
       local crit=canCrit and u>=1-(1-spellMiss)*spellCrit
       deal(r,crit and dmg*1.5 or dmg,crit)
      end
     end
    end
    return foes
   end
   -- plain: no defense type in the game's files. It lands without a roll and crits at his bare chance alone.
   local steady_,met=E.wounds.steady[def.spell] or def.plain or def.steady,E.wounds.meets[def.spell]
   local function tick(ev)
    local dmg=dot.tick*(family or 1)*(def.magic and magicTaken*deep or physical and might or 1)
    if not steady_ then
     if def.magic then
      if spellStats~=stats then spellTable() end
      if roll(tickRoll)<spellCrit then dmg=dmg*1.5 end
     elseif roll(tickRoll)<meleeCrit(bonus) then dmg=dmg*2 end
    end
    if met then
     if armorUntil<0 then setArmor() end
     dmg=dmg/(1+met*(1-armor)/armor)
    end
    r.ticks=r.ticks+d.foes
    r.dmg=r.dmg+dmg*d.foes
    ev.t=snap(t+dot.period)
    if ev.t>d.untilT+1e-9 then ev.t=huge;d.ev=nil end
   end
   return function(u,white)
    local result="hits"
    local foes=reach and crowd>1 and around(direct) or 1
    if direct then
     local s=R[damageRoll]*MUL%MOD;R[damageRoll]=s
     local dmg=from+s/MOD*width
     if family then dmg=dmg*family end
     if torture then dmg=dmg+(rare.tortureEnd>t and rare.tortureStacks or 0) end
     if outcome then
      result=outcome(u)
      if physical then
       if armorUntil<0 then setArmor() end
       dmg=(dmg*(fatal and t>=duration*.75 and might*fatal or might)+c.gift)*armor
      else dmg=dmg*magicTaken*deep end
      if result=="crits" then dmg=dmg*2 end
     else
      if spellStats~=stats then spellTable() end
      if not always and not def.plain and u<spellMiss then result="miss"
      elseif canCrit and u>=(always and 1-spellCrit or def.plain and 1-p.baseSpellCrit/100 or 1-(1-spellMiss)*spellCrit) then result="crits";dmg=dmg*1.5 end
      dmg=dmg*magicTaken*deep*((always or def.plain) and 1 or pierced)
     end
     r[result]=r[result]+1
     if torture and result=="hits" then
      rare.tortureStacks=min(def.stacks,1+(rare.tortureEnd>t and rare.tortureStacks or 0))
      rare.tortureEnd=t+def.dur
     end
     if result~="miss" and result~="dodge" then
      r.dmg=r.dmg+dmg
      if trace and trace.landed then trace.landed(t,r.name,dmg,result=="crits") end
     end
    elseif outcome then result=outcome(u)
    elseif not always then
     if spellStats~=stats then spellTable() end
     if u<spellMiss then result="miss" end
    end
    -- Damage over time lands with its blow, or rolls for itself without one.
    if result=="miss" or result=="dodge" then
     if not direct then r[result]=r[result]+1 end
     return
    end
    if wears then wears() end
    if def.mana then gain(def.mana) end
    -- Maelstrom Weapon hears the wound too: it is a strike of the main hand (talents_enhancement.go, shared_utils.go).
    if struck and maelstrom and roll("maelstrom wound")<maelstrom then later(3) end
    if def.magic and c.any[1] then hits(c.any) end
    -- A new application ends the old one: the ticks start again (dot.go, Apply), but for the few that keep their time.
    if d and not (dot.keeps and d.ev) then
     d.untilT,d.foes=snap(t+dot.dur),foes
     if d.ev then d.ev.t=snap(t+dot.period);eventsMoved=true else d.ev=schedule(t+dot.period,tick) end
    end
    if struck and white then hits(hears.mhOwn) end
   end
  end
  local function effect(pr)
   local def,kind=pr.def,pr.def.kind
   local r=record(pr.label)
   if kind=="extra" then
    -- The swings come once the hit that granted them is over.
    pr.swing=attack("Extra Attack: "..pr.label,pr.id,pr)
    local count,again=def.count or 1,pr.id.." hit"
    return function(u)
     follow(pr,u)
     for _=2,count do follow(pr,roll(again)) end
    end
   elseif kind=="damage" then return damageEffect(pr,def,r)
   elseif kind=="frail" then
    -- The target takes more from every spell for a while (Nightfall). It never misses, and does not add up.
    local function heals(ev) deep=deep/def.times;rare.frail=nil;ev.t=huge end
    local function opens()
     r.casts=r.casts+1
     if rare.frail then rare.frail.t=snap(t+def.dur);eventsMoved=true
     else deep=deep*def.times;rare.frail=schedule(t+def.dur,heals) end
    end
    return function() later(opens) end
   elseif kind=="mana" then
    local amount=def.amount*(c.family==4 and 3 or 1)
    return function() r.casts=r.casts+1;gain(amount) end
   elseif kind=="buff" then
    local key,st,dur,most=pr.key,def.versusDemon and c.mob==2 and {ap=120} or def.stats,def.dur,def.stacks
    if def.versusMob and def.versusMob.mob==c.mob then
     st={}
     for word,n in pairs(def.stats) do st[word]=n*def.versusMob.times end
    end
    -- 10 ms after the hit: the Windfury strikes of the same instant are without it.
    local function begins()
     buff(key,st,dur,most);r.casts=r.casts+1
     if def.mana then gain(def.mana*(1+def.spread*(roll(pr.id.." mana")-.5))) end
    end
    return def.now and begins or function() later(begins) end
   elseif kind=="armor" then
    local wears=wearing(pr.key,def)
    local struck=pr.hand and E.wounds.strikes[def.spell] and special(tbl,0,false)
    return function(u,white)
     local result=struck and struck(u)
     if result=="miss" or result=="dodge" then r[result]=r[result]+1;return end
     wears();r.casts=r.casts+1
     if struck and white then hits(hears.mhOwn) end
    end
   end
   return function() end
  end
  local function ready(pr)
   local fire,enemy=effect(pr),pr.def.enemyChance
   pr.fire=enemy and function(u,white) if u<enemy then fire(u/enemy,white) end end or fire
  end
  for _,pr in ipairs(c.procs) do ready(pr) end
  for _,pr in ipairs(c.apart) do ready(pr) end
 end

 ------------------------------------------------------------------------------
 -- His spells: S.play() does what the spell does as its cast ends
 ------------------------------------------------------------------------------
 local shocks,none={at=0},{at=0} -- the three shocks share a cooldown
 for key,S in pairs(spells) do S.clock=S.cd and ((key=="earth" or key=="frost" or S.tick) and shocks or {at=0}) or none end
 storm.steady=true -- the speed of his casts does not shorten its global cooldown
 local flames={}
 do
  local surge=.1*(T.lightningOverload or 0)
  local focus=T.elementalFocus and .1
  local function marked(amount) return markUntil>t and amount*1.2 or amount end
  -- ---- Lightning Bolt: settled as it leaves, felt a quarter of a second later. Its overload is a copy that leaves as it lands,
  -- and that nothing hears save Clearcasting (electric_spell.go).
  named(bolt)
  local any=c.any
  local echo=surge>0 and named(spells.echo)
  -- Totem of the Maelstrom: half of the rate of Maelstrom Weapon, on the cast time of this very bolt, 1.5 s for an instant one. The logs say
  -- 12.5 % for these; the speed of the weapon gave 30 (item_totems.go, EV-0344).
  local relic=c.relic==272432 and T.maelstromWeapon and .5*(5+T.maelstromWeapon)/60
  local took=1.5
  local each=.03*(T.maelstromWeapon or 0)
  local flying,flash,copying,copied
  local function copyLands(ev)
   ev.t=huge
   if copying then deal(echo.r,copying,copied);markUntil=0;if any[1] then hits(any) end else echo.r.miss=echo.r.miss+1 end
  end
  local function lands(ev)
   ev.t=huge
   if not flying then bolt.r.miss=bolt.r.miss+1;return end
   deal(bolt.r,flying,flash);markUntil=0
   answered(flash)
   if relic and roll("relic")<relic*took then later(3) end
   if echo and roll("overload")<surge then
    echo.r.casts=echo.r.casts+1
    copying,copied=throw(echo)
    if copying then copying=marked(copying)*(1+each*stacks) end
    schedule(t+FLIGHT,copyLands)
    if focus and roll("focus overload")<focus then clearUntil=t+15 end
   end
  end
  bolt.play=function(length)
   took=length or 1.5
   flying,flash=throw(bolt)
   if flying then flying=marked(flying)*(1+each*stacks) end
   schedule(t+FLIGHT,lands)
  end
  -- ---- the shocks
  for _,S in ipairs({earth,spells.frost}) do
   named(S)
   S.play=function()
    local amount,crit=throw(S)
    if not amount then S.r.miss=S.r.miss+1;return end
    if S==earth then amount=marked(amount);markUntil=0 end
    deal(S.r,amount,crit)
    answered(crit)
   end
  end
  -- Flame Shock: a blow, then a burn whose ticks read the spell power of the moment and can strike critically (shocks.go).
  local S=named(ways.bookFlame and spells.flameBook or spells.flame)
  spells.flame=S
  local burn=record("Flame Shock burn")
  local list=hears.ticks
  local function tick(ev)
   local f=ev.data
   if spellStats~=stats then spellTable() end
   local s=R[f.stream]*MUL%MOD;R[f.stream]=s
   local crit=s/MOD<spellCrit+S.crit
   local amount=(S.tick+S.burn*power(S,f~=flames[1]))*S.mult*deep*(crit and S.bonus or 1)
   burn.ticks=burn.ticks+1;burn.dmg=burn.dmg+amount
   if trace and trace.landed then trace.landed(t,burn.name,amount,crit) end
   if list[1] then hits(list) end
   f.left=f.left-1
   if f.left>0 then f.beat=snap(f.beat+3);ev.t=min(f.beat,f.ends) else ev.t=huge;f.ev=nil end
  end
  for i=1,min(3,crowd) do
   local f={left=0,ends=0,beat=0,stream=i==1 and "flame tick" or "flame adds tick"}
   flames[i]=f
   -- Totem of Elders, a hundredth of a second after Fire Nova: one second more, three against a Beast, and never beyond what the
   -- shock lasts by itself. Its ticks keep their beat, and the last one falls with the burn (item_totems.go; core/dot.go, ExtendExpiry).
   f.longer=function()
    if f.left==0 then return end
    f.ends=snap(t+min(f.ends-t+(c.mob==1 and 3 or 1),12))
    f.left=max(1,ceil((f.ends-f.beat)/3-1e-6)+1)
    f.ev.t=min(f.beat,f.ends);eventsMoved=true
   end
  end
  S.play=function()
   local f=flames[rare.aim]
   local amount,crit=throw(S,rare.aim>1)
   if not amount then S.r.miss=S.r.miss+1;return end
   f.left,f.ends=S.count,snap(t+3*S.count)
   f.beat=snap(t+3)
   if f.ev then f.ev.t=f.beat;eventsMoved=true else f.ev=schedule(f.beat,tick,f) end
   deal(S.r,amount,crit)
   answered(crit)
  end
  -- ---- Stormstrike: the weapon, then a mark that makes the next lightning or Earth Shock deeper by a fifth.
  if T.stormstrike then
   local blow=strike(storm.name,"storm",2,0,c.norm,storm.mult,hears.mhSpecial)
   local regen=({.5,1})[T.improvedStormstrike or 0]
   storm.r=record(storm.name)
   storm.play=function()
    if blow() then markUntil=t+12 end
    if regen and (regen==1 or roll("regen")<regen) then later(4) end
   end
  end
  -- ---- Fire Nova burns around the fire totem that stands. Its hits are set off by another spell: only what hears those does.
  local N=named(spells.nova)
  local elders=c.relic==278963
  N.play=function()
   for j=1,targets(t) do
    local amount,crit=throw(N,j>1)
    if amount then
     deal(N.r,amount,crit)
     if elders and flames[j] then later(flames[j].longer) end
    else N.r.miss=N.r.miss+1 end
   end
  end
  -- ---- Chain Lightning, for the talents that make it worth its cast: up to three enemies, seven tenths each time.
  local C=named(spells.chain)
  local F=surge>0 and named(spells.fork)
  local amounts,crits={},{}
  local function chain(S)
   local n,part=min(3,targets(t)),1
   for j=1,n do
    local amount,crit=throw(S,j>1)
    if amount and j==1 then amount=marked(amount) end
    amounts[j],crits[j]=amount and amount*part,crit
    part=part*c.jumps
   end
   local more=0
   for j=1,n do
    if amounts[j] then
     if j==1 then markUntil=0 end
     deal(S.r,amounts[j],crits[j])
     if S==C then
      answered(crits[j],true)
      if surge>0 and roll("chain overload")<surge/3 then more=more+1 end
     end
    else S.r.miss=S.r.miss+1 end
   end
   for _=1,more do
    F.r.casts=F.r.casts+1
    chain(F)
    if focus and roll("focus fork")<focus then clearUntil,rare.forked=t+15,t end
   end
  end
  C.play=function() chain(C) end
 end

 ------------------------------------------------------------------------------
 -- His totems: one of each element
 ------------------------------------------------------------------------------
 do
  -- A Dwarf or a Troll hurts Beasts by a twentieth more, a Skyborne Elementals: Engine.lua gives it to every source at the end.
  -- The blow of a totem takes nothing from it (fire_totems.go), nor from a set against one kind of creature.
  local versus=(c.vsMob and 1.05 or 1)*c.slayer
  for _,S in ipairs({spells.magma,spells.searing}) do
   named(S)
   S.mult=S.mult/versus
   local magma=S==spells.magma
   local first,period=magma and 2 or 2.2,magma and 2 or 2.425
   -- Its bolt flies five yards at 19 yards a second: below level 60, one that is still on its way as the fight ends hurts nobody.
   local flight=c.level<60 and not magma and 5/19 or 0
   local fires -- its next pulse
   local function pulse(ev)
    -- Magma Totem strikes once more as it goes. Until it has fallen the beat runs on, for the one that may take its place.
    if t>stood.fire+(magma and 1e-6 or -1e-6) then ev.t=huge;fires=nil;return end
    if t>=0 then
     for j=1,magma and targets(t) or 1 do
      S.r.ticks=S.r.ticks+1
      local amount,crit=throw(S,j>1,true)
      if amount and t+flight<=duration then
       S.r.dmg=S.r.dmg+amount
       if trace and trace.landed then trace.landed(t,S.name,amount,crit) end
      end
     end
    end
    ev.t=snap(t+period)
   end
   S.reset=function() fires=nil end
   S.play=function()
    local standing=fires and stood.fire>=t and stood.kind==S
    stood.fire=snap(t+S.dur)
    -- The same totem dropped again keeps its beat.
    if not standing then
     if stood.pulse and stood.pulse.fn==stood.beat then stood.pulse.t=huge;eventsMoved=true end
     fires=schedule(t+first,pulse)
     stood.kind,stood.pulse,stood.beat=S,fires,pulse
    end
   end
  end
  local function totem(S,element)
   S.r=record(S.name)
   local word,n=next(S.gives)
   S.play=function()
    -- Mana Tide takes the place of Mana Spring, and the other way round.
    local b=buffs[element]
    if b and b.ev and b.stats~=S.gives then local ev=b.ev;ev.fn(ev);eventsMoved=true end
    stood[element]=snap(t+S.dur)
    if word and n>0 then buff(element,S.gives,S.dur,1) end
   end
  end
  for _,key in ipairs({"strength","strengthBook"}) do totem(spells[key],"earth") end
  for _,key in ipairs({"grace","graceBook"}) do totem(spells[key],"air") end
  totem(spells.spring,"water");totem(spells.tide,"water")
  spells.wind.play=function() stood.air=snap(t+spells.wind.dur) end
  spells.water.r=record(spells.water.name)
  spells.water.play=function() rare.globes,rare.charges=3+(c.relic==23200 and 1 or 0),0 end
  -- Lightning Shield: three charges, one for a blow that lands on him, three and a half seconds apart, and an orb never strikes
  -- critically (shields.go). One shield at a time.
  local S=ways.shield and named(spells.shield)
  spells.shield.play=function() rare.charges,rare.globes=3,0 end
  struck=function()
   if rare.globes>0 then later(7)
   elseif rare.charges>0 and t>=rare.chargeAt then
    rare.charges,rare.chargeAt=rare.charges-1,t+3.5
    local amount,crit=throw(S)
    if amount then deal(S.r,crit and amount/S.bonus or amount,false) else S.r.miss=S.r.miss+1 end
   end
  end
 end

 ------------------------------------------------------------------------------
 -- Cooldowns outside the list: worn pieces, racials, his own speed, consumables
 ------------------------------------------------------------------------------
 local cooldowns,clearUses,cdsAt
 do
  local uses=c.onUse
  local shared={} -- the cooldown a category of items shares
  local own={} -- { ready, cd, play, r }
  local function major(name,cd,play) if c.long then own[#own+1]={ready=0,cd=cd,play=play,r=record(name)} end end
  if c.race=="Orc" then major("Blood Fury",120,function() rare.furyUntil=snap(t+15) end)
  elseif c.race=="Troll" then
   major("Berserking",180,function() rescale(1/1.1);rare.berserkingUntil,endsAt=snap(t+15),-1;rare.cast=rare.cast*1.1 end)
  end
  if T.rageOfTheFarseer and ways.rage then
   local S=spells.rage
   major(S.name,S.cd,function() rescale(1/1.3);rare.farseerUntil,endsAt=snap(t+S.dur),-1 end)
  end
  if T.lightningMastery then major("Lightning Mastery",c.mastery,function() restart();rare.masteryUntil=t+15 end) end
  -- Mana Tide Totem goes before Nature's Swiftness, which waits for the end of its global cooldown (talents_restoration.go).
  if T.naturesSwiftness and c.long then major("Nature's Swiftness",180,function() rare.swift=true end);own[#own].after=c.tide end
  local function readyAt(u)
   local def=u.def
   local at=u.ready
   if def.category and def.category~=0 then at=max(at,shared[def.category] or 0) end
   return at
  end
  -- Natural Alignment Crystal: his spells hurt a fifth more, and cost as much more.
  local function unaligned(ev) deep=deep/1.2;rare.dear=false;ev.t=huge end
  -- An on-use item: its buff, its own cooldown and the cooldown its category shares (shared_utils.go, OnUseCast).
  local function useItem(u,over)
   local def=u.def
   if def.cast and not over then
    castUntil,casting=snap(t+floor(def.cast/(c.castSpeed*rare.cast)*1000+.5)/1000),u.spell
    lookAt=castUntil
    return
   end
   u.ready=snap(t+def.cd)
   if def.category and def.category~=0 then shared[def.category]=snap(t+(def.categoryCd or 0)) end
   local r=u.log
   r.casts=r.casts+1
   if u.id==13965 then rare.mark,rare.markUntil=def.stats.crit,snap(t+def.dur) end
   if def.custom=="aligned" then deep=deep*1.2;rare.dear=true;schedule(t+def.dur,unaligned);return end
   if def.custom=="mana" then
    -- At once, or so much every second.
    local left=def.count
    if left then schedule(t+def.every,function(ev) left=left-1;gain(u.mana);ev.t=left>0 and snap(t+def.every) or huge end)
    else gain(u.mana*(1+(def.spread or 0)*(roll("use"..u.id)-.5))) end
    if def.stats then buff(u.key,def.stats,def.dur,1) end
    return
   end
   if def.custom then
    X.use(def,r,"use"..u.id)
    return
   end
   if def.every then
    -- Jom Gabbar: a stack now, then one more every `every` seconds up to its maximum, for its duration.
    buff(u.key,def.stats,def.dur,def.maxStacks)
    local more=1
    schedule(t+def.every,function(ev)
     more=more+1
     local b=buffs[u.key]
     if more<=def.maxStacks and b.stacks>0 then
      apply(def.stats,1)
      b.stacks=b.stacks+1
      ev.t=snap(t+def.every)
      if ev.t>b.ev.t then ev.t=huge end
     else ev.t=huge end
    end)
   else
    buff(u.key,def.elemental and c.mob==4 and {agi=66} or def.stats,def.dur,1)
    -- The critical strike that it waited for ends it (Weakness Analyzer).
    if def.spent=="crit" then
     local b=buffs[u.key]
     rare.spent=function() rare.spent=nil;if b.ev then b.ev.t=snap(t+LATER);eventsMoved=true end end
    end
   end
  end
  for i,u in ipairs(uses) do
   u.log=record(u.label);u.key="use"..i
   -- thrown: the swing goes on during the cast, whose spell does not start it again (spelldata/attributes.go, KeepsCombatTimers).
   if u.def.cast then u.spell={key=u.key,name=u.label,cost=0,clock={at=0},thrown=not u.def.restarts,play=function() useItem(u,true) end} end
  end
  local other=c.potion and not c.drink and record(c.potion.name)
  -- Everything that is ready, then the moment of the next one. What gives mana waits until there is room for the whole of it:
  -- every look asks again.
  cooldowns=function()
   for i=1,#uses do
    if uses[i].spell and readyAt(uses[i])<=t then useItem(uses[i]);return end
   end
   if c.extraCD then X.cooldowns() end
   for i=1,#own do
    local m=own[i]
    if m.ready<=t and not (m.after and m.after.clock.at<=t and mana>=m.after.cost) then m.ready=snap(t+m.cd);m.r.casts=m.r.casts+1;m.play() end
   end
   local waits
   for i=1,#uses do
    local u=uses[i]
    if readyAt(u)<=t then if u.whole and full-mana<u.whole then waits=true else useItem(u) end end
   end
   if other and rare.potAt<=t then
    rare.potAt=t+(c.potion.cd or 120)
    other.casts=other.casts+1
    local st=c.potion.stats
    if st and next(st) and not st.sp then buff("potion",st,c.potion.duration or 30,1) else X.drink(other) end
   end
   cdsAt=other and rare.potAt or huge
   for i=1,#own do cdsAt=min(cdsAt,own[i].ready) end
   for i=1,#uses do local at=readyAt(uses[i]);if at>t and at<cdsAt then cdsAt=at end end
   if c.extraCD then cdsAt=X.wake(cdsAt) end
   if waits or cdsAt<=t then cdsAt=snap(t+(waits and REACT or .5)) end
  end
  clearUses=function()
   for k in pairs(shared) do shared[k]=nil end
   for i=1,#uses do uses[i].ready=0 end
   for i=1,#own do own[i].ready=0 end
   cdsAt=(#uses>0 or #own>0 or other or c.extraCD) and 0 or huge
  end
 end

 ------------------------------------------------------------------------------
 -- The rotation: the list of his page (defaults.siml), its lines in order
 ------------------------------------------------------------------------------
 local prologue,opens,queueGoes,castEnds,pockets,chains
 do
  local focused=T.elementalFocus and .1
  local furious,bounty,stormy,done,charmed=c.furious,c.bounty,c.stormcaller,c.done,false
  for _,u in ipairs(c.onUse) do charmed=charmed or u.def.custom=="unstable" end
  local undergrove=c.relic==278440 and c.mob==8
  -- What a spell costs now: nothing under Clearcasting, a fifth less for each stack of Maelstrom Weapon.
  local function price(S)
   if S.focus and clearUntil>t then return 0 end
   local n=S.cost
   if S==bolt and stacks>0 then n=n*(1-.2*stacks) end
   if rare.dear and S~=storm then n=n*1.2 end
   return n
  end
  -- A spell leaves: its price, its own cooldown, what it does, then what the end of a cast wakes.
  local function finish(S,cost,length)
   spend(cost)
   if S.cd then S.clock.at=snap(t+(S==spells.chain and rare.masteryUntil>t and 0 or S.cd)) end
   local whole=S==bolt and stacks==5 or S==spells.chain and rare.ready
   if S.r then S.r.casts=S.r.casts+1 end
   if trace and trace.cast then trace.cast(t,S.name,cost,mana) end
   S.play(length)
   if S.focus then
    -- Elemental Focus: one roll for each cast. The charge goes to the next one. The five stacks of Maelstrom Weapon keep it, under
    -- a Lightning Bolt as under a Chain Lightning, and so does the Chain Lightning whose overload has just given it
    -- (talents_elemental.go).
    local given
    if focused then
     local s=R.focus*MUL%MOD;R.focus=s
     given=s/MOD<focused
    end
    if given then clearUntil=t+15 elseif clearUntil>t and not whole and not (S==spells.chain and rare.forked==t) then clearUntil=0 end
    if stormy and S~=spells.nova and roll("stormcaller")<.2 then later(6) end
    if charmed then later(X.fade) end
    if done[1] then hits(done) end
    if S==bolt then if stacks>0 then stacked(0) end elseif S==spells.chain then rare.ready=false end
   end
   -- Two sets hear every spell with a price, a totem too (item_sets.go, SpellCastPPMTrigger).
   if S~=storm and S.cost>0 then
    if furious and roll("furious cast")<.025 then later(5) end
    if bounty and roll("bounty")<.025 then later(8) end
   end
   if undergrove and S.clock==shocks then storm.clock.at=storm.clock.at-.5 end
  end
  local function press(S)
   queued=nil
   local cost=price(S)
   if mana<cost then return end
   local gcd=S.gcd
   if gcd>1 and not S.steady then gcd=max(1,floor(gcd/(c.castSpeed*rare.cast)*1000+.5)/1000) end
   idle=nil
   if S.cast then
    local length=rare.swift and 0 or floor(S.cast/(c.castSpeed*rare.cast)*1000+.5)/1000
    gcdUntil=snap(t+max(gcd,length));lookAt=gcdUntil
    if length>0 then castUntil,casting,castFor=snap(t+length),S,length;return end
    rare.swift=false
   else gcdUntil=snap(t+gcd);lookAt=gcdUntil end
   finish(S,cost)
  end
  -- At the last instant of a cast that takes longer than the global cooldown, the next spell is chosen before this one lands: the
  -- target still bears its mark, and the swing still stands where it was. It goes once the spell has landed, a potion or a trinket
  -- alone ahead of it, and nothing else leaves before it (gcd.go, pickAtCastEnd; spell_queueing.go, waitsForQueuedCast).
  local choosing=false
  -- A line that can be pressed now, or kept for the end of a cooldown. Otherwise it says when it could.
  local function go(S)
   local at=S.clock.at
   if choosing and S==casting and S.cd and not (S==spells.chain and rare.masteryUntil>t) then at=t+S.cd end
   if at-t>QUEUE then
    at=at-.4
    if at<soonest then soonest=at end
    return false
   end
   local cost=price(S)
   if choosing then
    if mana-price(casting)<cost then return false end
    rare.picked,rare.pickedAt=S,max(at,t)
    return true
   end
   if mana<cost then
    local wait=t+(cost-mana)/(steady+flow)
    if wait<soonest then soonest=wait end
    return false
   end
   -- One of his looks may fall at the very end of the cooldown: it presses first (gcd.go, one look each reaction time).
   if at>t then queued,queueAt,queuedOn=S,at+1e-6,t;if at<soonest then soonest=at end else press(S) end
   return true
  end
  -- allowed() answers true, or the time from which to ask again, or nothing when an event will say it (wake).
  local function line(S,allowed)
   return function()
    if allowed then
     local at=allowed()
     if at~=true then
      if at and at<soonest then soonest=at end
      return false
     end
    end
    return go(S)
   end
  end
  -- A totem goes again two seconds before it falls.
  local function gone(element) return function() local at=stood[element]-2;return at<=t or at end end
  local first,single,several={},{},{}
  local function add(list,...) for i=1,select("#",...) do local one=select(i,...);if one then list[#list+1]=one end end end
  local air=ways.air=="wind" and spells.wind or ways.air and (ways.bookGrace and spells.graceBook or spells.grace)
  local ground=ways.earth and (ways.bookStrength and spells.strengthBook or spells.strength)
  local magma,searing=spells.magma,spells.searing
  -- Below level 60 the blows empty his shield, and he raises it again after the fight, as those who level do.
  add(first,T.waterShield and ways.water and not (c.lands and c.level<60) and line(spells.water,function() return rare.globes==0 or nil end),air and line(air,gone("air")),
   ground and line(ground,gone("earth")),ways.spring and line(spells.spring,gone("water")))
  if ways.fire=="magma" then add(first,line(magma,gone("fire")))
  elseif ways.fire then
   local one=line(searing,gone("fire"))
   local many=magma.none and one or line(magma,gone("fire"))
   add(first,function() if targets(t)>1 then return many() end return one() end)
  end
  -- The enemies without Flame Shock, the first ones alone.
  local function bare(most)
   return function()
    local soon
    for i=1,min(most,targets(t),#flames) do
     local f=flames[i]
     if f.left==0 then rare.aim=i;return true end
     if not soon or f.ends<soon then soon=f.ends end
    end
    return soon
   end
  end
  -- Five stacks of Maelstrom Weapon, as he sees them.
  local function ripe()
   if t-stackAt>=REACT-1e-9 then return stacks==5 or nil end
   return stackWas==5 or stacks==5 and stackAt+REACT or nil
  end
  -- Without the talent the list does not ask for the mark (apl_value.go: what a character does not know is left out).
  local function forks()
   if T.stormstrike then
    if markUntil<=t then return end
    if markUntil-12>t-REACT then return markUntil-12+REACT end
   end
   return mhNext-t>(rare.swift and 0 or spells.chain.cast/(c.castSpeed*rare.cast)) or nil
  end
  local chain=(T.elementalAlacrity or 0)>=3 and ways.chain and line(spells.chain,forks)
  chains=chain and crowd>1
  local shock=ways.shock and line(spells[ways.shock])
  local strikes=T.stormstrike and ways.storm and line(storm)
  local thunder=T.maelstromWeapon and ways.bolt and line(bolt,ripe)
  local nova=ways.nova and ways.fire and line(spells.nova,function() return stood.fire>t or nil end)
  add(single,ways.flame and line(spells.flame,bare(1)),strikes,thunder,shock,nova)
  add(several,chain,nova,ways.flame and line(spells.flame,bare(3)),strikes,shock,thunder)
  -- ---- what costs no time: a mana potion and a rune when the global cooldown is over (apl_actions_casting.go, majorCooldownWaits),
  -- an explosive while it runs
  local drink,rune,bomb,tide=c.drink,c.rune,c.throw,c.tide
  local potions,runes=drink and record(c.potion.name),rune and record(D.runeName(p.rune))
  -- In the last instants of its cooldown it is kept like a spell, and nothing else of the list leaves before it: every look keeps
  -- it again (spell_queueing.go, heldByQueuedSpell). It answers whether one is drunk, or "kept".
  local flask={sip=function()
   rare.potAt=t+120;potions.casts=potions.casts+1
   gain((drink[1]+roll("mana potion")*(drink[2]-drink[1]))*(1+(c.manaPotion or 0)))
  end}
  local stone={sip=function()
   rare.runeAt=t+120;runes.casts=runes.casts+1
   gain(rune[1]+roll("rune")*(rune[2]-rune[1]))
  end}
  local function drinks()
   local part=mana/full
   for j=1,2 do
    local one=j==1 and drink and part<.75 and flask or j==2 and rune and part<.70 and stone
    if one then
     local at=j==1 and rare.potAt or rare.runeAt
     if at<=t then
      if queued==one then queued=nil end
      one.sip()
      return true
     end
     if at-t<=QUEUE then
      queued,queueAt,queuedOn,rare.picked=one,at+1e-6,t,nil
      if at<soonest then soonest=at end
      return "kept"
     end
     if at-QUEUE<soonest then soonest=at-QUEUE end
    end
   end
  end
  local blast=bomb and record(bomb.name)
  local function explodes(ev)
   ev.t=huge
   for j=1,targets(t) do
    local src=j==1 and "bomb" or "bomb adds"
    spell(blast,bomb.damage*(1+(bomb.spread or 0)*(roll(src.." damage")-.5)),roll(src),bomb.plain,bomb.plain)
   end
  end
  -- It is thrown while the global cooldown covers its cast, and the swing goes on (consumable_explosives.go). One of three seconds goes
  -- whenever that cooldown runs, and holds everything but the swing until it lands (major_cooldown.go, getFirstReadyMCD).
  local spark={}
  local rocket=bomb and {name=bomb.name,clock={at=0},cost=0,thrown=true,play=function() explodes(spark) end}
  local function throws()
   if rare.bombAt>t then return false end
   local length=bomb.cast and floor(bomb.cast/(c.castSpeed*rare.cast)*1000+.5)/1000 or 0
   if gcdUntil-t<length and length<=1 then return false end
   blast.casts=blast.casts+1
   rare.bombAt=snap(t+length+(bomb.cd or 60))
   if t+length>gcdUntil then castUntil,casting=snap(t+length),rocket;lookAt=castUntil else schedule(t+length,explodes) end
   return true
  end
  pockets=bomb and true or false
  -- One reading of the list. True when something left and the list has to be read again. While the global cooldown runs, nothing
  -- of the list can go: what is chosen in its last instants is chosen again as it ends. Chain Lightning alone may be allowed then
  -- and not at the end, for the next swing comes nearer: it stays queued, and goes if the end finds nothing else.
  local function turn()
   soonest=huge
   if gcdUntil>t then
    if chains and gcdUntil-t<=QUEUE and targets(t)>1 and spells.chain.clock.at-t<=QUEUE and mana>=price(spells.chain) and forks()==true then
     queued,queueAt,queuedOn=spells.chain,max(gcdUntil,spells.chain.clock.at)+1e-6,t
    end
    return bomb and throws()
   end
   if drink or rune then
    local done=drinks()
    if done=="kept" then if cdsAt<=t then cooldowns() end;return false elseif done then return true end
   end
   local next=rare.picked
   if next then
    if cdsAt<=t then cooldowns();return true end
    if rare.pickedAt>t then soonest=min(cdsAt,rare.pickedAt);return false end
    rare.picked=nil
    press(next)
    return true
   end
   for i=1,#first do if first[i]() then return queuedOn~=t end end
   if cdsAt<=t then cooldowns();return true end
   if cdsAt<soonest then soonest=cdsAt end
   if tide and tide.clock.at<=t and mana>=tide.cost then press(tide);return true end
   local list=targets(t)>1 and several or single
   for i=1,#list do if list[i]() then return queuedOn~=t end end
   return false
  end
  -- One look (apl.go, DoNextAction): the first line that can be pressed, again and again until none can.
  look=function()
   if castUntil>t then lookAt=castUntil;return end
   idle=nil
   credit(t)
   local left=30
   while left>0 and turn() and castUntil<=t do left=left-1 end
   if lookAt<=t then
    if gcdUntil>t then lookAt=gcdUntil
    else idle=t;lookAt=soonest==huge and huge or snap(t+REACT*max(1,ceil((soonest-t)/REACT-1e-6))) end
   end
  end
  queueGoes=function()
   credit(t)
   local S=queued
   if S.sip then queued=nil;S.sip() else press(S) end
   if castUntil<=t then lookAt=t end
  end
  -- The end of a cast: what follows is chosen, then the spell lands. The swing starts again whole (attack.go, StopMeleeUntil).
  castEnds=function()
   local S,length=casting,castFor
   credit(t)
   rare.picked=nil
   if gcdUntil<=t then
    choosing=true
    local list,done=targets(t)>1 and several or single
    for i=1,#first do if first[i]() then done=true;break end end
    if not done then for i=1,#list do if list[i]() then break end end end
    choosing=false
   end
   castUntil,casting=0,nil
   if not S.thrown then mhNext,rare.swift=snap(t+speed/haste()),false end
   credit(t)
   local cost=price(S)
   if mana>=cost then finish(S,cost,length) end
   lookAt=t
  end
  -- Before the fight: Water Shield, then a totem each second from the fourth one before it.
  prologue=function(at)
   if at==-5.5 then return T.waterShield and ways.water and spells.water or ways.shield and spells.shield
   elseif at==-4 then return air elseif at==-3 then return ways.spring and spells.spring
   elseif at==-2 then return ground
   else return ways.fire and ((ways.fire=="magma" or targets(0)>1 and not magma.none) and magma or searing) end
  end
  opens=function(ev) finish(ev.data,ev.data.cost);ev.t=huge end
 end

 ------------------------------------------------------------------------------
 -- The clock
 ------------------------------------------------------------------------------
 local play
 do
  local function endClock()
   local at=stacks>0 and stacksUntil or huge
   if flurryLeft>0 and flurryUntil<at then at=flurryUntil end
   if rare.devastated>0 and rare.devastated<at then at=rare.devastated end
   if rare.regenUntil>0 and rare.regenUntil<at then at=rare.regenUntil end
   if rare.farseerUntil>0 and rare.farseerUntil<at then at=rare.farseerUntil end
   if rare.berserkingUntil>0 and rare.berserkingUntil<at then at=rare.berserkingUntil end
   if rare.rampAt<at then at=rare.rampAt end
   endsAt=at
  end
  local function ends()
   if flurryLeft>0 and flurryUntil<=t then flurryLeft=0;rescale(flurry) end
   if stacks>0 and stacksUntil<=t then stacked(0) end
   if rare.devastated>0 and rare.devastated<=t then rare.devastated=0;buffCrit=buffCrit-rare.devastation;stats=stats+1 end
   if rare.regenUntil>0 and rare.regenUntil<=t then credit(t,true);rare.regenUntil=0;rates() end
   if rare.farseerUntil>0 and rare.farseerUntil<=t then rare.farseerUntil=0;rescale(1.3) end
   if rare.berserkingUntil>0 and rare.berserkingUntil<=t then rare.berserkingUntil=0;rare.cast=rare.cast/1.1;rescale(1.1) end
   if rare.rampAt<=t then
    -- The raid's Sunder Armor: a stack every second and a half from the pull (drivers.go).
    sunders,armorUntil=min(5,sunders+1),-1
    rare.rampAt=sunders<5 and snap(t+1.5) or huge
   end
   endClock()
  end
  local furious,calling={sp=65},{nature=50}
  local function lateEvent()
   local kind=lateKind[lateHead]
   lateHead=lateHead+1
   if lateHead>lateTail then lateHead,lateTail=1,0 end
   if kind==1 then
    -- Elemental Devastation: ten seconds of critical strikes for his blows.
    if rare.devastated==0 then buffCrit=buffCrit+rare.devastation;stats=stats+1 end
    rare.devastated=snap(t+10)
    if rare.devastated<endsAt then endsAt=-1 end
   elseif kind==2 then gain(59)
   elseif kind==3 then
    stacksUntil=snap(t+30)
    if stacks<5 then
     stacked(stacks+1)
     if stacks==5 then wake(t+REACT) end
    end
    if stacksUntil<endsAt then endsAt=-1 end
   elseif kind==4 then
    if rare.regenUntil==0 then credit(t,true);rare.regenUntil=1;rates() end
    rare.regenUntil=snap(t+15)
    if rare.regenUntil<endsAt then endsAt=-1 end
   elseif kind==5 then buff("furious",furious,10,1)
   elseif kind==6 then buff("stormcaller",calling,8,1)
   elseif kind==7 then
    if rare.globes>0 and t>=rare.globeAt then
     rare.globes,rare.globeAt=rare.globes-1,t+3.5
     gain(full*.02)
    end
   elseif kind==8 then gain(200)
   else kind() end
  end
  local swing=attack("Main Hand","mh")
  local function after()
   local i=1
   while i<=thenCount do
    local kind,u=thenKind[i],thenRoll[i]
    if kind=="wind" then gust() elseif kind=="imbue" then gale();gale() else kind.swing(u) end
    i=i+1
   end
   thenCount=0
  end
  play=function()
   local yieldFrame=c.yieldFrame
   local ev,evAt,steps=nil,huge,0
   while true do
    if eventsMoved then
     ev,evAt,eventsMoved=nil,huge,false
     local i=1
     while i<=#events do
      local one=events[i]
      if one.t==huge then
       events[i]=events[#events];events[#events]=nil
       spare[#spare+1]=one
      else
       if one.t<evAt then ev,evAt=one,one.t end
       i=i+1
      end
     end
    end
    if endsAt<0 then endClock() end
    -- At one instant: what ends, the swing, the triggers, the timed events, then the rotation.
    local at,kind=endsAt,1
    if mhNext<at then at,kind=mhNext,2 end
    if lateHead<=lateTail and lateAt[lateHead]<at then at,kind=lateAt[lateHead],3 end
    if evAt<at then at,kind=evAt,4 end
    if castUntil>0 and castUntil<at then at,kind=castUntil,7 end
    if lookAt<at then at,kind=lookAt,5 end
    if queued and queueAt<at then at,kind=queueAt,6 end
    if cloudAt<=at then X.pulse(min(at,duration)) end
    if at>duration then return end
    if yieldFrame then
     steps=steps+1
     if steps%16==0 then yieldFrame() end
    end
    t=at
    if kind==2 then
     if t>=pauseAt and t<pauseEnd then mhNext=pauseEnd
     -- A swing waits for the end of the cast that starts it again.
     elseif casting and not casting.thrown then mhNext=snap(castUntil+speed/haste())
     else
      mhNext=floor((t+speed/haste())*1e6+.5)/1e6
      local s=R["mh hit"]*MUL%MOD;R["mh hit"]=s
      swing(s/MOD)
      -- What happens wakes the rotation (gcd.go, ReactToEvent): it looks now if it was about to, otherwise a reaction later. While
      -- the global cooldown runs, that look only serves an explosive.
      if lookAt<=t then look() end
      -- Chain Lightning waits for the longest time before the next swing: this one has just gone.
      if chains then wake(t) end
      if (pockets or chains) and gcdUntil>t and lookAt>t+REACT then lookAt=snap(t+REACT) end
     end
    elseif kind==3 then lateEvent()
    elseif kind==5 then if t>=pauseAt and t<pauseEnd then lookAt=pauseEnd else look() end
    elseif kind==6 then if t>=pauseAt and t<pauseEnd then queued=nil else queueGoes() end
    elseif kind==4 then
     eventsMoved=true
     ev.fn(ev)
     if ev.t==evAt then ev.t=huge end -- a handler that did not move its event is done with it
    elseif kind==7 then castEnds()
    else ends() end
    if thenCount>0 then after() end
   end
  end
 end

 ------------------------------------------------------------------------------
 -- A new fight
 ------------------------------------------------------------------------------
 local zeros={"spellCrit","hit","expertise","pen","spellHit","pierce","spirit","mp5","minor","major","item","tortureEnd","tortureStacks","mark","markUntil","windReady","imbueReady","chiliReady",
  "furyUntil","berserkingUntil","farseerUntil","jujuUntil","masteryUntil","regenUntil","devastated","globes","globeAt","charges","chargeAt","potAt","runeAt","bombAt"}
 local function clearCombat()
  for i=1,#zeros do rare[zeros[i]]=0 end
  rare.cast,rare.aim,rare.swift,rare.devastation,rare.spent,rare.frail,rare.forked,rare.picked=1,1,false,3*(T.elementalDevastation or 0),nil,nil,nil,nil
  rare.ready=false
  phys=c.flatPhysical
  buffAP,buffCrit,buffAgiCrit,buffHaste=0,0,0,1
  -- Legwraps of Gathering Flame give their fifteen points twice to who stands still, and he does from the start (items_armor.go).
  sp,fire,nature,frost,deep,rare.dear=p.sp+c.still,p.fire,p.nature,p.frost,1,false
  stats=stats+1;armorUntil=-1
  watch,extraHits,cloudAt=false,c.extra,huge
  for i=#events,1,-1 do spare[#spare+1]=events[i];events[i]=nil end
  eventsMoved=true
  for _,b in pairs(buffs) do b.stacks=0;b.ev=nil end
  for _,f in ipairs(flames) do f.left,f.ends,f.ev=0,0,nil end
  for _,S in pairs(spells) do S.clock.at=0;if S.reset then S.reset() end end
  clearItems()
  lateHead,lateTail,thenCount=1,0,0
  sunders,rare.rampAt=0,c.sunder and 0 or huge
 end
 local function clearClocks()
  gcdUntil,castUntil,casting=0,0,nil
  flurryLeft,flurryUntil,flurryAt,flurryBy,chargeAt=0,0,-9,false,0
  stacks,stacksUntil,stackAt,stackWas=0,0,-9,0
  clearUntil,markUntil,endsAt=0,0,-1
  queued,queueAt,queuedOn,idle=nil,0,-9,nil
  stood.air,stood.earth,stood.water,stood.fire,stood.kind,stood.pulse=-huge,-huge,-huge,-huge,nil,nil
  mana,full,credited,restAt=p.mana,p.mana,-5.5,-20
  rates()
  c.dry=nil
  clearUses()
 end
 X=E.Extras(c,{
  roll=roll,schedule=schedule,spell=spell,buff=buff,apply=apply,targets=targets,gain=function() end,record=record,
  now=function() return t end,left=function() return duration-t end,
  missed=function(u) if spellStats~=stats then spellTable() end return u<spellMiss end,
  critical=function(u) if spellStats~=stats then spellTable() end return u<spellCrit end,
  special=function(...) return special(c.itemTable,...) end,
  flat=function(n) phys=phys+n end,
  pierce=function(n) rare.pen=rare.pen+n;armorUntil=-1 end,
  bare=function() if armorUntil<0 then setArmor() end return rare.bare end,
  move=function(ev,at) ev.t=snap(at);eventsMoved=true end,
  power=function(n) sp=sp+(n or 0);return sp end,
  totem=function() end,juju=function(at) rare.jujuUntil=at end,
  gcd=function() return gcdUntil end,
  restart=restart,
  cloud=function(at) cloudAt=at end,
  watch=function(on) watch=on end,listen=function() extraHits=true end,
 })
 local before={-5.5,-4,-3,-2,-1}
 local boots=D.low[p.equipment[8]]
 return function()
  R=c.rng
  duration=c.duration+(c.durationVariation>0 and (roll("duration")*2-1)*c.durationVariation or 0)
  t=-5.5
  clearCombat();clearClocks();X.clear()
  if boots then schedule(duration*.75,function() apply(boots,1) end) end
  for i=1,#before do
   local S=prologue(before[i])
   if S then schedule(before[i],opens,S) end
  end
  -- The first swing leaves within a tenth of a second (attack.go, RandomizeMeleeTiming).
  lookAt,mhNext=0,floor(roll("first swing")*100)/1000
  if c.meet then c.meet() end
  play()
  return duration
 end
end
