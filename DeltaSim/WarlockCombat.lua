-- The Warlock: affliction, demonology, destruction, and the demon that fights beside him. The clock is in
-- CasterEngine.lua; the numbers are here, in the layout of Casters.lua, from the spell rows of WoWSims Forever
-- e8b256906e33bcbfd9bc4af3ee9dc34d1b2371fb (MIT). The lists of priorities are those of ui/specs/warlock/dps/builds, with
-- the choices of the player as conditions. docs/DEMONISTE.md
local class=DeltaSimClasses and DeltaSimClasses.active
if not class or class.key~="WARLOCK" or not class.combat then return end
local D,X,M,E=class.combat,DeltaSimCasters,DeltaSimProfiles,DeltaSimEngine
local min,max,floor,huge=math.min,math.max,math.floor,math.huge
local C={}
X.class=C
-- talents={field={talent=effect}}, as in Casters.lua. dot: what one tick does, its share of the spell power, the seconds
-- between two of them, how many.
C.spells={
shadowBolt={id=11661,name="Shadow Bolt",school="shadow",base=251,gain=0,spread=.1081081,coef=.857,cost=370,cast=3,gcd=1.5,speed=20,
 talents={direct={shadowMastery=1,decimation=4,agonizingFlames=2},crit={malevolence=1},bonus={ruin=1},cast={bane=1},cost={cataclysm=1}}},
shadowBoltBook={id=25307,name="Shadow Bolt",school="shadow",base=268,gain=0,spread=.1098039,coef=.857,cost=380,cast=3,gcd=1.5,speed=20,
 talents={direct={shadowMastery=1,decimation=4,agonizingFlames=2},crit={malevolence=1},bonus={ruin=1},cast={bane=1},cost={cataclysm=1}}},
corruption={id=11672,name="Corruption",school="shadow",dot={tick=57,coef=.2,period=3,count=6},cost=290,cast=2,gcd=1.5,
 talents={ticks={improvedCorruption=2,shadowMastery=2},crit={malevolence=1},bonus={pandemic=1},cast={improvedCorruption=1}}},
corruptionBook={id=25311,name="Corruption",school="shadow",dot={tick=73,coef=.2,period=3,count=6},cost=340,cast=2,gcd=1.5,
 talents={ticks={improvedCorruption=2,shadowMastery=2},crit={malevolence=1},bonus={pandemic=1},cast={improvedCorruption=1}}},
immolate={id=11668,name="Immolate",school="fire",base=146,gain=0,coef=.2,dot={tick=52,coef=.13,period=3,count=5},cost=370,cast=2,gcd=1.5,binary=true,
 talents={direct={aftermath=2,agonizingFlames=2},ticks={agonizingFlames=3},bonus={ruin=1},cast={bane=1},cost={cataclysm=1}}},
immolateBook={id=25309,name="Immolate",school="fire",base=158,gain=0,coef=.2,dot={tick=55,coef=.13,period=3,count=5},cost=380,cast=2,gcd=1.5,binary=true,
 talents={direct={aftermath=2,agonizingFlames=2},ticks={agonizingFlames=3},bonus={ruin=1},cast={bane=1},cost={cataclysm=1}}},
baneOfAgony={id=11713,name="Bane of Agony",school="shadow",dot={tick=46,coef=.133,period=2,count=12},cost=215,gcd=1.5,binary=true,
 talents={ticks={improvedBaneOfAgony=1,shadowMastery=2},crit={malevolence=1},bonus={pandemic=1}}},
baneOfDoom={id=603,name="Bane of Doom",school="shadow",dot={tick=1742,coef=4,period=60,count=1},cost=300,gcd=1.5,cd=60,
 talents={ticks={shadowMastery=2},crit={malevolence=1},bonus={pandemic=1}}},
baneOfHavoc={id=1225228,name="Bane of Havoc",school="physical",share=5,gcd=1.5,talents={cost={cataclysm=1}}},
siphonLife={id=18881,name="Siphon Life",school="shadow",dot={tick=41,coef=.05,period=3,count=10},cost=365,gcd=1.5,
 talents={ticks={shadowMastery=2},crit={malevolence=1},bonus={pandemic=1}}},
wrack={id=1316697,name="Wrack",school="shadow",dot={tick=60.2,coef=.2002,period=1,count=6},cost=200,gcd=1.5,
 talents={ticks={shadowMastery=2},crit={malevolence=1},bonus={pandemic=1}}},
curseOfElements={id=1311680,name="Curse of the Elements",school="shadow",cost=200,gcd=1.5,dur=300},
lifeTap={id=11689,name="Life Tap",school="shadow",base=424,gcd=1.5},
searingPain={id=17923,name="Searing Pain",school="fire",base=114,gain=2.4,spread=.1621622,coef=.429,cost=168,cast=1.5,gcd=1.5,
 talents={direct={decimation=4,agonizingFlames=2},crit={agonizingFlames=1},bonus={ruin=1},cost={cataclysm=1}}},
soulFire={id=17924,name="Soul Fire",school="fire",base=431,gain=7.6,spread=.2247475,coef=1,cost=335,cast=6,gcd=1.5,cd=60,category=631,speed=24,
 talents={direct={agonizingFlames=2},bonus={ruin=1},cast={bane=2},cost={cataclysm=1}}},
incinerate={id=1293813,name="Incinerate",school="fire",base=217,gain=0,spread=.15,coef=.714,cost=325,cast=2.5,gcd=1.5,speed=20,binary=true,
 talents={direct={agonizingFlames=2},bonus={ruin=1},cast={bane=1},cost={cataclysm=1}}},
conflagrate={id=18932,name="Conflagrate",school="fire",base=282,gain=0,spread=.2191235,coef=.429,cost=255,gcd=1.5,cd=10,category=672,
 talents={direct={agonizingFlames=2},crit={fireAndBrimstone=2},bonus={ruin=1},cost={cataclysm=1}}},
shadowburn={id=18871,name="Shadowburn",school="shadow",base=266,gain=7.2,spread=.1092437,coef=.429,cost=365,gcd=1.5,cd=15,category=651,binary=true,
 talents={direct={shadowMastery=1,agonizingFlames=2},crit={malevolence=1},bonus={ruin=1},cost={cataclysm=1}}},
deathCoil={id=17926,name="Death Coil",school="shadow",base=454,gain=6,coef=.214,cost=600,gcd=1.5,cd=120,category=633,speed=24,binary=true,
 talents={direct={shadowMastery=1},crit={malevolence=1}}},
hellfire={id=11684,name="Hellfire",school="fire",cost=1300,gcd=1.5,dur=15,every=1,talents={cost={cataclysm=1}}},
hellfireTick={id=11682,name="Hellfire",school="fire",base=206,gain=4.2,coef=.022,talents={bonus={ruin=1}}},
firebolt={id=11763,name="Firebolt",school="fire",base=44,gain=1.2,spread=.1136364,coef=.571,cost=115,cast=2,gcd=1,speed=16,binary=true,talents={direct={improvedImp=2}}},
lashOfPain={id=11780,name="Lash of Pain",school="shadow",base=50,gain=0,coef=.429,cost=160,gcd=1.5,cd=12,category=40,
 talents={direct={improvedSayaad=1},crit={malevolence=1}}},
}
-- Effects of each talent, rank by rank.
C.talents={
aftermath={{20,40,60,80,100},{10,20,30,40,50}},
agonizingFlames={{3,7,10},{3,7,10},{3,7,10}},
amplifyCurse={{50}},
bane={{-100,-200,-300,-400,-500},{-400,-800,-1200,-1600,-2000}},
baneOfHavoc={{15}},
cataclysm={{-3,-6,-10}},
decimation={{-20,-40},{-45,-90},{35,35},{3,6}},
demonicBrand={{-17,-33,-50},{2,4,6}},
demonicEmbrace={{3,6,9,12,15}},
demonicEnergies={{8,15},{50,100}},
demonicKnowledge={{33,67,100}},
felVitality={{5,10,15},{5,10,15}},
fireAndBrimstone={{3,7,10},{8,17,25}},
improvedBaneOfAgony={{5,10}},
improvedCorruption={{-400,-800,-1200,-1600,-2000},{2,4,6,8,10}},
improvedImp={{10,20,30},{10,20,30}},
improvedLifeTap={{10,20}},
improvedSayaad={{10,20,30}},
improvedShadowBolt={{4,8,12,16,20}},
malevolence={{1,2,3,4,5}},
masterDemonologist={{2,4,6,8,10},{-2,-4,-6,-8,-10},{2,4,6,8,10},{-2,-4,-6,-8,-10}},
nightfall={{2,4}},
pandemic={{33,67,100}},
ruin={{20,40,60,80,100}},
shadowAndFlame={{4,8,12,16,20},{20,40,60,80,100},{4,8,12,16,20},{4,8,12,16,20}},
shadowMastery={{2,4,6,8,10},{2,4,6,8,10}},
soulSiphon={{4,8,12}},
suppression={{1,2,3,4,5}},
unholyPower={{2,4,6,8,10}},
}
-- Auras: seconds, stacks, points of each effect.
C.auras={
amplifyCurse={id=18288,dur=30,cd=180,e={50}},
blackBook={id=23720,dur=30,e={100}},
burningShadow={id=18789,e={15}},
decimation={id=440873,dur=10},
demonicBrand={id=1293696,dur=10},
felEnergy={id=18792,every=4,e={2}},
flame={id=426311,dur=20},
shadow={id=1293816,dur=20},
shadowTrance={id=17941,dur=10},
shadowVulnerability={id=17794,dur=12},
soulLink={id=25228,e={3}},
touchOfFire={id=18791,e={15}},
wrack={id=1316697,e={100}},
}
-- The demons (sim/warlock/pets.go, petModels): their own mana and what they take of it from their Intellect, the attack
-- power that is theirs, the share of the Warlock's Intellect that becomes mana every five seconds. swing: the least and the
-- most of one blow, every two seconds, from the damage of a creature of level 60 (CreatureStatsByLevel, 72.543495 a second);
-- damage: what multiplies all that the demon does.
local blow=2*72.54349517822266
C.demons={
Imp={id=688,mana=576+264*5,power=244,flow=.30,damage=1},
Voidwalker={id=697,mana=1066+70*11.5,power=186,flow=.10,swing={blow*.494*(1-.264),blow*.494*(1+.264)},damage=.5},
Succubus={id=712,mana=1066+70*11.5,power=186,flow=.10,swing={blow*.698*(1-.215),blow*.698*(1+.215)},damage=1},
Felhunter={id=691,mana=1066+70*11.55,power=258,flow=.10,swing={blow*.691*(1-.162),blow*.691*(1+.162)},damage=.8},
}

-- ---- what only his pieces do. The sets first: what each step adds, against whom, and the effects (sim/warlock/item_sets.go). The
-- steps that change one of his spells are read where the spell is made, below.
for id,row in pairs({
[345]={[2]={sp=23},[6]={sta=20}},
[346]={[2]={sp=23},[6]={sta=20}},
[391]={[2]={sta=20},[6]={sp=23}},
[392]={[2]={sta=20},[6]={sp=23}},
[481]={[2]={sp=12}},
[541]={[2]={sp=23},[6]={sta=20}},
[547]={[2]={sp=23},[6]={sta=20}},
[1681]={[3]={mp5=8},[6]={sp=23}},
[2100]={[2]={sh=1},[4]={sp=14}},
}) do X.sets[id]=row end
X.against[2100]={[4]={mob=4,stats={sp=21}}}
-- Immolate a fifth of a second shorter: the set, the pieces that it takes.
local swift={[345]=4,[346]=4,[391]=3,[392]=3,[541]=4,[547]=4}
X.uses[19337]={spell=23720,dur=30,cd=300,category=1141,categoryCd=30,only="WARLOCK",key="blackBook"}
X.uses[19957]={spell=24543,dur=20,cd=180,category=1141,categoryCd=20,only="WARLOCK",key="massiveDestruction"}
-- Nothing in these changes a spell of a fight: Robe of the Void heals the demon, three orbs heal him, the insignias free him from fear,
-- a shard calls a demon, the gloves of the battlegrounds keep Searing Pain from being interrupted, a neck widens Hellfire.
for _,id in ipairs({6898,14153,15107,15108,17564,17577,17584,17588,18852,18858,19605,20534,22865,23282,209615,209620,272553,272556,272796,272808}) do X.idle[id]=true end
-- The stones that he makes for his own weapon, one at a time, and the elixir that only his school drinks.
for id,stone in pairs(class.consumes or {}) do stone.group="Stone";DeltaSimCatalog.consumes[id]=stone end
DeltaSimCatalog.consumes[9264].stats.shadow=40

local A,spells,V=C.auras,C.spells,D.V
-- Below level 60 his spells and those of his demon have the last rank that he learned (WarlockRanks.lua).
D.ranks=DeltaSimCasterRanks
D.taught={siphonLife=true,wrack=true,conflagrate=true,shadowburn=true,incinerate=true} -- the talents that teach a spell of their name
function D.value(T) return {hit=V(T,"suppression"),arms=V(T,"suppression"),sta=V(T,"demonicEmbrace"),mana=V(T,"felVitality",2)} end
-- One list serves the three trees there: the logs show the same spells in each of them (docs/AVANT-60.md).
-- At 60 it follows what the talents bring to each list, about one point for one percent of its damage, as measured on characters of all kinds
-- who played the five of them. The published build that is the closest often has another heart (docs/DEMONISTE.md).
local function has(T,key) return T[key] or 0 end
-- What a fight lacks to last a minute. seconds: the length of the one that is built (CasterProfiles.lua), else the one of the settings; never
-- the one that is drawn around it.
local function short(seconds) return math.max(0,1-(seconds or DeltaSimDB and DeltaSimDB.duration or 180)/60) end
local function carried(T,seconds)
 if T.wrack then return "wrack" end
 local shadow,brand=has(T,"improvedShadowBolt"),4*has(T,"demonicBrand")
 -- Demonic Pact keeps a demon beside the gift of another one: the list of Destruction has the same for both, and gains nothing.
 local burn=8+3*has(T,"shadowAndFlame")+5*has(T,"incinerate")+has(T,"fireAndBrimstone")-5*has(T,"demonicPact")
 local ruin,dark=3+shadow+has(T,"bane"),1+shadow+brand
 local imp=brand+3*has(T,"demonicEnergies")+2*has(T,"demonicKnowledge")+has(T,"improvedImp")+has(T,"aftermath")-9
 -- In less than a minute a bane that waits for its turn comes too late. The list of Affliction starts them all at once and ends on Shadow
 -- Bolts, that he knows without Wrack: he plays it when Affliction has fed them (docs/DEMONISTE.md).
 local lacks,banes=short(seconds),-math.huge
 if lacks>0 then
  banes=shadow/2+has(T,"improvedCorruption")+DeltaSimProfiles.points(T,1)/2-14+20*lacks
  ruin,dark=ruin-30*lacks,dark-5*lacks
 end
 local most=math.max(burn,ruin,dark,imp,banes)
 return most==burn and "destruction" or most==ruin and "ruin" or most==dark and "demoShadow" or most==imp and "demoFire" or "wrack"
end
function D.style(b,seconds)
 if b.options and b.options.style then return b.options.style end
 if b.at and b.at<60 and not b.fallback then return "early" end
 return carried(b.talents or {},seconds)
end
-- Against several enemies, the two lists of Affliction stay at a distance and go on with their banes. The one of Destruction gives Bane of Havoc
-- to the second enemy, then walks to them and burns them all with Hellfire: with their own talents it does a tenth more against two. One with
-- Wrack comes to it against four: he loses a twentieth at most in a long raid fight, and wins up to a third everywhere else. In less than
-- fifty seconds he comes to it against three: a tenth more, up to a third, and a tenth less at worst for who has drunk for a raid. Who plays
-- this list without Wrack comes to it against two, as he would in a longer fight, and against three in less than half a minute. Demonic Pact
-- lets the Shadow list of Demonology lead the Imp and give the Succubus away, that feeds the same Hellfire: a tenth more from three enemies
-- on (docs/DEMONISTE.md). Who chose his list keeps it, and so does a fight where the others only come for a while.
local crowds={ruin={2,"destruction"},wrack={4,"destruction"},demoShadow={3,"demoFire","demonicPact"}}
local function among(b,style,target,seconds)
 local other=crowds[style]
 if not other then return style end
 local from,lacks=other[1],short(seconds)
 if style=="wrack" and not b.talents.wrack then from=lacks>1/2 and 3 or 2 elseif style=="wrack" and lacks>1/6 then from=3 end
 if b.options.style or target.addStart or (target.count or 1)<from or other[3] and not b.talents[other[3]] then return style end
 return other[2]
end

-- ---- what the character has with him. By list: the demon that is out, the one that he sacrificed when he can, the stone
-- on his weapon, and the share of the damage that each school makes: what a piece for one school is worth (docs/DEMONISTE.md).
local ways={"wrack","ruin","demoFire","demoShadow","destruction"}
local company={
 wrack={demon="Succubus",gift="Imp",stone=13603,shadow=1,fire=.02},
 ruin={demon="Succubus",gift="Imp",stone=13603,shadow=.91,fire=.09},
 demoFire={demon="Imp",gift="Succubus",stone=13701,shadow=.26,fire=.80},
 demoShadow={demon="Succubus",gift="Imp",stone=13603,shadow=.91,fire=.10},
 destruction={demon="Succubus",gift="Succubus",stone=13701,shadow=.35,fire=.67},
 early={demon="Imp",gift="none",stone=13603,shadow=.8,fire=.3}}
D.uses,D.scrolls={},{}
for name,one in pairs(company) do D.uses[name]={shadow=one.shadow,fire=one.fire};D.scrolls[name]=one.stone end
-- The demon that he leads, by the number of its creature. Nothing while none is out (UI.lua).
local creatures={[416]="Imp",[1860]="Voidwalker",[1863]="Succubus",[417]="Felhunter"}
function D.beside()
 local ok,id=pcall(UnitGUID,"pet")
 if ok and not (issecretvalue and issecretvalue(id)) and type(id)=="string" then return creatures[tonumber(id:match("^Pet%-%d+%-%d+%-%d+%-%d+%-(%d+)") or 0)] end
end
-- The last one that was seen, read again with the rest of his sheet: whoever just sent it away calls it back.
local led,version
local function beside()
 if version~=DeltaSim.version then version=DeltaSim.version;led=D.beside() or led end
 return led
end
-- The demon out and the demon gone (warlock.go, resolveSacrifice): the talent alone leaves him alone, Demonic Pact lets him call
-- another one. Without it he keeps his demon, that brings more than its sacrifice: only Wrack makes him give his Imp away.
function D.demons(T,style,o)
 local one=company[style] or company.ruin
 -- Below level 60 the one that is with him, else the Imp, that half of the real Warlocks lead; nobody is sacrificed by itself (docs/AVANT-60.md).
 if style=="early" then one={demon=beside() or company.early.demon,gift=company.early.gift} end
 local out,gift=o.demon or one.demon,T.demonicSacrifice and (o.gift or (T.demonicPact or T.wrack and style=="wrack") and one.gift) or nil
 if gift=="none" then gift=nil end
 if gift and not T.demonicPact then out=nil elseif gift==out then gift=nil end
 return out,gift
end
-- The group of the page of the reference: no Shaman who gives mana, no Dark Inspiration.
M.raid={arcaneIntellect=true,markOfTheWild=true,powerWordFortitude=true,prayerOfSpirit=true,moonkinAura=true,greaterBlessingOfKings=true,greaterBlessingOfWisdom=true,judgementOfWisdom=true}
-- The stone that he makes goes beside the oil, whatever the weapon.
function D.imbue(b)
 local i=DeltaSimCatalog.items[b.gear[16]]
 if not i or not i.speed then return end
 for id in pairs(b.consumes) do
  local row=DeltaSimCatalog.consumes[id]
  if row and row.made then return row end
 end
end
-- What his demon gives him before the first blow: the Stamina of Blood Pact, the spell damage of Demonic Knowledge.
function D.brings(p)
 local out=D.demons(p.talents,p.options.style,p.options)
 local pact=out=="Imp" and not p.buffs.bloodPact and (p.level>=60 and DeltaSimCatalog.buffs.bloodPact.sta or (D.known(p,spells).bloodPact or {}).given)
 return {sta=pact and floor(pact+1e-9) or nil,sp=out and p.level/100*V(p.talents,"demonicKnowledge") or nil}
end
-- ---- what the player can decide (RoomTarget.lua): the list, the demons, the curse, then the spells that he may do without
local needs={wrack=function(T) return T.wrack end,ruin=function() return true end,demoFire=function(T) return T.demonicBrand end,
 demoShadow=function(T) return T.demonicBrand end,destruction=function(T) return T.incinerate or T.conflagrate end}
-- The lists that these talents can play. The second one asks for no talent: it casts what is worth more than a Shadow Bolt.
function D.lists(T)
 local out,own={},carried(T) -- in a fight of the length that is set
 for _,name in ipairs(ways) do if name==own or needs[name](T) then out[#out+1]=name end end
 return out
end
local kin={{"Imp",688},{"Succubus",712},{"Voidwalker",697},{"Felhunter",691}}
function D.habits(b,flag,words)
 local T,text,name=b.talents,DeltaSim.text,DeltaSim.names.spell
 local style=among(b,D.style(b),DeltaSimDB.target)
 local lists={{nil,text("play.auto")}}
 for _,key in ipairs(D.lists(T)) do lists[#lists+1]={key,text("play.list."..key)} end
 local out={(#lists>2 or b.options.style) and words("style",lists) or nil}
 local function add(key,negative,spell,plain)
  local o=flag(key,negative,spell,plain)
  -- The client names the spell in its own language.
  if not plain then o.name=name(spell) or o.name end
  out[#out+1]=o
  return o
 end
 local demons,gifts={{nil,text("play.auto")}},{{nil,text("play.auto")}}
 for _,q in ipairs(kin) do
  demons[#demons+1]={q[1],text("demon."..q[1])}
  -- The Felhunter leaves health, that no spell needs.
  if q[1]~="Felhunter" then gifts[#gifts+1]={q[1],text("demon."..q[1])} end
 end
 gifts[#gifts+1]={"none",text("play.noGift")}
 if D.demons(T,style,b.options) then out[#out+1]=words("demon",demons) end
 if T.demonicSacrifice then out[#out+1]=words("gift",gifts) end
 add("noCurse",true,1311680).shared=true
 if style~="wrack" or (DeltaSimDB.target.count or 1)>1 then add("noDoom",true,603) end
 if T.amplifyCurse then add("noAmplify",true,18288) end
 add("noCorruption",true,11672)
 if T.siphonLife then add("noSiphon",true,18881) end
 if style=="ruin" or style=="demoFire" then add("noImmolate",true,11668) end
 if T.demonicBrand and style=="demoShadow" then add("noBrand",true,1293695) end
 if style=="demoFire" and T.decimation then add("noSoul",true,17924) end
 if style=="destruction" then
  if T.conflagrate then add("noConflagrate",true,18932) end
  if T.shadowburn then add("noShadowburn",true,18871) end
 end
 -- The last rank of three spells comes from a book.
 if style~="destruction" and style~="demoFire" then add("bookBolt",false,25307,true) end
 add("bookCorruption",false,25311,true)
 if style~="wrack" then add("bookImmolate",false,25309,true) end
 return out
end
-- The spell that names each source (Icons.lua), and those that the damage meter counts under another number (Review.lua).
D.books={bookBolt=25307,bookImmolate=25309,bookCorruption=25311}
local learned={["Shadow Bolt"]="bookBolt",Immolate="bookImmolate",["Immolate burn"]="bookImmolate",Corruption="bookCorruption"}
local icons={["Shadow Bolt"]=11661,Corruption=11672,Immolate=11668,["Immolate burn"]=11668,["Bane of Agony"]=11713,["Bane of Doom"]=603,["Bane of Havoc"]=1225228,["Siphon Life"]=18881,Wrack=1316697,
 ["Curse of the Elements"]=1311680,["Amplify Curse"]=18288,["Life Tap"]=11689,["Searing Pain"]=17923,["Soul Fire"]=17924,Incinerate=1293813,Conflagrate=18932,Shadowburn=18871,["Death Coil"]=17926,
 Hellfire=11684,Firebolt=11763,["Lash of Pain"]=11780,["Demonic Brand"]=1293695}
function D.icon(name,b)
 if name=="Demon Attack" then
  local out=D.demons(b.talents or {},D.style(b),b.options or {})
  for _,q in ipairs(kin) do if q[1]==out then return q[2] end end
 end
 return learned[name] and b.options[learned[name]] and D.books[learned[name]] or icons[name]
end
function D.meter(name) return name=="Hellfire" and 11682 or nil end
-- What a review of a real fight looks for: the spell, and the talent that gives it.
D.cooldowns={{18288,"amplifyCurse"}}
-- Life Tap takes health that no fight counts, Hellfire too from three enemies on: the Combat page says so (Fight.lua).
function D.toll(b,targets)
 local style=among(b,D.style(b),DeltaSimDB.target)
 return targets>2 and style~="wrack" and style~="ruin" and "fight.noteFire" or "fight.noteLife"
end
-- Only two schools are his: a drink for another one brings him nothing. Of his stones, the last rank of each: the others are
-- found by their names.
D.hurts={shadow=true,fire=true}
local drink=D.drink
function D.drink(id,row) if row.made then return id==13603 or id==13701 end return drink(id,row) end

-- The wand ends the creature until level 40: how many seconds of a fight. The real Warlock in the middle holds it two to four seconds in twenty
-- there, one in four from four to eight; a whole creature, with the walk to the next one, the water and the food, takes the least time with
-- twelve. Those who have Wrack or Demonic Brand cast to the end, whatever their level (docs/AVANT-60.md).
local function ending(level,T) return level<40 and not T.wrack and not T.demonicBrand and 5 or 0 end
-- What his own fight shows (Beta.lua): the seconds that his wand shot, and the spells that he does without.
local shown={noAgony="baneOfAgony",noCorruption="corruption",noImmolate="immolate",noSiphon="siphonLife"}
function D.played(p,casts,fights)
 if p.bow then p.options.finishing=(casts[5019] or 0)*p.bow.speed/p.castSpeed/fights end
 for key,word in pairs(shown) do
  local n=0
  for _,row in ipairs(D.ranks[word]) do n=n+(casts[row[1]] or 0) end
  p.options[key]=n<.5*fights
 end
end
function D.finish(p,b)
 local T=p.talents
 if p.level<60 then p.options.finishing=p.bow and (p.options.finishing or ending(p.level,T)) or 0 end
 p.demon,p.gift=D.demons(T,p.options.style,p.options)
 p.options.style=among(b,p.options.style,p.target,p.duration)
 -- A stone quickens the spells by two hundredths at once, where two pieces give one hundredth each.
 local stone=D.imbue(b)
 local quick=stone and stone.stats.cast
 if quick then
  p.castSpeed=p.castSpeed/1.01^quick*(1+quick/100)
  p.cast=100*(p.castSpeed-1)
 end
 -- The pace of the blows of his demon is the one of his own blows, that of its casts the one of his casts: a stone or a piece that only
 -- quickens spells leaves its blows alone (core/pet.go, dynamicMeleeSpeedInheritance). A rating of haste goes whole to both
 -- (warlock/pets.go, petStatInheritance; EV-0302).
 local out=p.demon and C.demons[p.demon]
 p.hasteMult=out and out.swing and (p.race:find("Skyborne") and 1.02 or 1)*1.01^(p.stats.speed or 0)*(1+(p.stats.haste or 0)/1000)*(p.quick or 1) or nil
 -- His own curse takes the place of the one that the raid would keep (warlock.go, NewWarlock). Nobody curses one creature of his level.
 p.hexes=not p.options.noCurse and p.level>=60
 if p.hexes then p.target.curseOfElements=nil end
end

-- The same demon at a level below 60. Its weapon is the same share of the damage of a creature of its level, and its attack power three
-- points a level and six more: read in the game at levels 20 and 30 (EV-0075, EV-0076). Nobody read its mana: a sixtieth of the last one for
-- each level. A fight of twenty seconds never ends it, and an Imp of level 20 to 24 still throws as fast after a minute in the logs.
local function young(name,model,level)
 local worth=DeltaSimGrowth.blows(level)/72.54349517822266
 return setmetatable({mana=model.mana*level/60,power=name=="Felhunter" and model.power*level/60 or 3*level+6,
  swing=model.swing and {model.swing[1]*worth,model.swing[2]*worth}},{__index=model})
end
-- ---- the demon that is out (sim/warlock/pets.go, sim/core/pet.go). It strikes and casts by itself, with a mana of its own. What
-- it takes of the Warlock is read again every 5.25 seconds only: a tenth of his spell damage, his chances to hit and to
-- strike critically, the speed of his casts. his: what the fight of the Warlock keeps for it.
local SAME=5e-10 -- two times closer than this are one instant, as in CasterEngine.lua
local BEAT,LASH=5.25,12
function D.companion(c,f,own,k,his)
 local p=c.profile
 local T,enc=p.talents,p.target
 local name=his.out
 local model=C.demons[name]
 local low=p.level<60
 if low then model=young(name,model,p.level) end
 local roll,now,soon,record,date,times,since,sheet=k.roll,k.now,k.soon,k.record,k.date,k.times,k.since,k.sheet
 local trace=E.trace and E.trace.landed
 local level=max(0,D.above(p))
 -- What multiplies all that the demon does: Unholy Power, the link, its own share, an Orc for a master, a set.
 local flesh=(1+V(T,"unholyPower")/100)*his.link*model.damage*(p.race=="Orc" and 1.05 or 1)*((p.sets[500] or 0)>=3 and 1.05 or 1)
 local magic=flesh*(1+his.tie)
 local knowledge=p.level*V(T,"demonicKnowledge")/100
 local full=model.mana*(1+V(T,"felVitality")/100)
 local wise=p.buffs.judgementOfWisdom and X.wisdom
 local held=enc.curseOfElements and 1.10 or 1 -- the curse, when somebody else keeps it
 local doubled=1 -- The Black Book
 local blows=p.hasteMult or 1

 local power,sp,hit,crit,speed,swift,flow,wits=0,0,0,0,1,1,0,0
 own.wits=function(points) wits=wits+points end
 local mana,credited,short=0,0,false
 local function breathe()
  local tick=floor(now()*10+1e-6)*.1
  if tick>credited then mana=min(full,mana+(tick-credited)*flow);credited=tick end
 end
 local swing,act,beat
 local function inherit()
  local _,chance,hits,quick=sheet()
  local x=max(k.spellPower("shadow"),k.spellPower("fire"))
  power,sp,crit,hit=model.power+.17*x,.10*x+knowledge,chance,hits
  speed=quick
  flow=(p.intellect+wits)*model.flow/5
  local s=blows*(f.berserk and f.berserk.on and 1.1 or 1)
  if s~=swift then
   -- The blow under way comes sooner, or later.
   if swing and times[swing]<huge then times[swing]=now()+(times[swing]-now())*swift/s end
   swift=s
  end
 end
 beat=date(function() local t=now();breathe();inherit();times[beat],since[beat]=t+BEAT,t end)

 -- ---- the brand that Searing Pain leaves on the target: each hit of the demon spends a charge of it
 local brand=his.brand
 local school=name=="Imp" and "fire" or "shadow"
 local scorch=record("Demonic Brand")
 local function sear()
  if brand.n==0 or now()>=brand.till then return end
  brand.n=brand.n-1
  local amount=((p.level-26)*1.5+14+3*roll("Demonic Brand damage")+.078*k.spellPower(school))*magic*doubled*held*his.hex()
  local critical=roll("Demonic Brand")*100>=100-crit
  if critical then scorch.crits=scorch.crits+1;amount=amount*1.5 else scorch.hits=scorch.hits+1 end
  scorch.dmg=scorch.dmg+amount
  if trace then trace(now(),"Demonic Brand",amount,critical) end
 end
 local function wisdom() breathe();mana=min(full,mana+wise) end
 local function land(r,label,amount,critical)
  if critical then r.crits=r.crits+1 else r.hits=r.hits+1 end
  r.dmg=r.dmg+amount
  if trace then trace(now(),label,amount,critical) end
  if wise and roll("demon wisdom")<.5 then soon(wisdom) end
  sear()
 end
 -- A spell of the demon, settled as it leaves: one draw for the hit and the critical strike, as for its master.
 local landing=level==3 and 17 or 4+D.above(p)
 local function settle(S)
  local u=roll(S.name)*100
  local miss=max(0,landing-hit)
  if u<miss then S.r.miss=S.r.miss+1;return end
  local v=1+S.spread*(roll(S.name.." damage")-.5)
  local amount=(floor(S.base*v+.5)+S.gain+S.coef*v*sp)*S.each*doubled*his.hex()
  if u>=100-(1-miss/100)*(crit+S.critStatic) then return amount*1.5,true end
  return amount,false
 end
 local function spell(key)
  local S=his.rows[key] and k.spell(his.rows[key])
  if not S then return end
  S.each=S.mult/(p.steadyMult or 1)*magic
  return S
 end

 c.theirs={["Demon Attack"]=true,Firebolt=true,["Lash of Pain"]=true,["Demonic Brand"]=true} -- not what multiplies the damage of its master (Engine.lua, E.Run)
 if model.swing then
  local r=record("Demon Attack")
  local least,span=model.swing[1],model.swing[2]-model.swing[1]
  -- Below level 60 a demon strikes critically five times in a hundred by itself, besides what it takes of its master: 27,000 blows of real ones
  -- (tools/below60/spells.py). The reference gives it none, and the fights of level 60 follow it.
  local claws=low and 5 or 0
  local gap=5*D.above(p)
  local miss,dodge=5+gap*(gap>10 and .2 or .1),5+.1*gap
  local glance=max(0,10+2*gap)
  local dull=max(.01,min(.91,1.3-.05*gap))
  local dim=min(.99,1.2-.03*gap)-dull
  local gift=enc.giftOfArthas and 8 or 0
  -- The armor of the target, without what the raid takes off it at once. Sunder Armor comes five times, one each second and a half.
  local worn=(enc.armor or 3731)-max(enc.faerieFire and 505 or 0,enc.curseOfRecklessness and 505 or 0)-(enc.armorReduction or 0)
  local constant=400+85*p.level -- 5,500 at level 60
  local function armor()
   local major=enc.exposeArmor and 2250 or 0
   if enc.sunder then major=max(major,450*min(5,1+floor(now()/1.5+1e-9))) end
   return max(.25,constant/(constant+max(0,worn-major)))
  end
  swing=date(function()
   local t=now()
   times[swing]=t+2/swift
   r.casts=r.casts+1
   local u=roll("Demon Attack")*100
   local m=max(0,miss-hit*8/17)
   if u<m then r.miss=r.miss+1
   elseif u<m+dodge then r.dodge=r.dodge+1
   else
    local amount=((least+span*roll("Demon Attack damage")+power/7)*.83*flesh*doubled+gift)*armor()
    if u<m+dodge+glance then
     r.glance=r.glance+1;r.hits=r.hits-1
     land(r,"Demon Attack",amount*(dull+dim*roll("Demon Attack glance")),false)
    elseif u>=100-(crit+claws-gap*(gap>0 and .2 or .04)-(level==3 and 1.8 or 0)) then land(r,"Demon Attack",2*amount,true)
    else land(r,"Demon Attack",amount,false) end
   end
   -- Short of mana, it looks again a moment after each blow (core/gcd.go, ReactToEvent).
   if short then local at=t+.15+.2*roll("demon thirst");if at<times[act] then times[act]=at end end
  end)
 end

 local lash=name=="Succubus" and spell("lashOfPain")
 local bolt=name=="Imp" and spell("firebolt")
 local there,back=0,0 -- when it has reached the target, when its spell comes back
 if lash then
  local cost=lash.cost
  act=date(function()
   local t=now()
   since[act]=t;short=false
   if t<there then times[act]=t+.15+.2*roll("demon look")
   elseif t<back-SAME then times[act]=back
   else
    breathe()
    if mana<cost then short=true;times[act]=t+max((cost-mana)/flow,.1);return end
    mana=mana-cost;back=t+LASH;times[act]=back
    lash.r.casts=lash.r.casts+1
    local amount,critical=settle(lash)
    if amount then land(lash.r,lash.name,amount,critical) end
   end
  end)
 elseif bolt then
  -- Real Imps leave .44 seconds between two bolts: 2.44 from one to the next, over ten thousand of them from level 15 to 34. The reference, that
  -- the fights of level 60 follow, sends them without a pause.
  local pause=p.level<60 and .44 or 0
  local cost,busy,begun=bolt.cost,false,false
  local flying,at,harm,crits=0,{},{},{}
  local fly
  fly=date(function()
   local amount,critical=harm[1],crits[1]
   flying=flying-1
   for i=1,flying do at[i],harm[i],crits[i]=at[i+1],harm[i+1],crits[i+1] end
   times[fly]=flying>0 and at[1] or huge
   land(bolt.r,bolt.name,amount,critical)
  end)
  act=date(function()
   local t=now()
   since[act]=t
   breathe()
   if busy then
    busy=false
    mana=mana-cost
    bolt.r.casts=bolt.r.casts+1
    local amount,critical=settle(bolt)
    if amount then
     flying=flying+1
     at[flying],harm[flying],crits[flying]=t+f.distance/bolt.flight,amount,critical
     if flying==1 then times[fly],since[fly]=at[1],t end
    end
   end
   if mana>=cost then times[act]=t+floor(bolt.castTime/speed*1000+.5)/1000+(begun and pause or 0);busy,begun=true,true
   else times[act]=t+max((cost-mana)/flow,.1) end
  end)
  bolt.clear=function() busy,begun,flying=false,false,0 end
 end

 -- What Life Tap gives it, and The Black Book.
 local share=V(T,"demonicEnergies",2)/100
 local book={start=function() doubled=2 end,fade=function() doubled=1 end,reset=function() doubled=1 end}
 return function(mana_) if share>0 then breathe();mana=min(full,mana+share*mana_) end end,
 -- A new fight: it is sent at `from`, and walks to the target if it strikes with its hands.
 function(from)
  wits,mana,credited,short,doubled=0,full,floor(from*10+1e-6)*.1,false,1
  swift=blows
  inherit()
  times[beat],since[beat]=BEAT*roll("heartbeat"),0
  there,back=from+(f.distance-4)/8,0
  -- Beside the target already, it strikes a moment after the first look at it.
  if swing then times[swing],since[swing]=from+(f.distance-5)/8+(low and .2*roll("demon start") or 0),-2 end
  if act then
   if bolt then bolt.clear() end
   times[act],since[act]=from,0
  end
 end,function(dur) k.wear(book,dur) end
end

-- ---- one fight. `at` is the enemy that the next number is about: the one that a spell was sent to, or that a tick wounds. The
-- first one is the target of the raid; the others are only there when the player asks for several (RoomTarget.lua).
function D.fight(c,f,own,k)
 local p=c.profile
 local T,o=p.talents,p.options
 local BEFORE,AFTER,FREE,BUSY=D.BEFORE,D.AFTER,D.FREE,D.BUSY
 local style=o.style
 local rows=D.known(p,spells)
 local low=p.level<60
 local roll,now,soon,record=k.roll,k.now,k.soon,k.record
 local wear,shed,usable,ready,others,left,shorter=k.wear,k.shed,k.usable,k.ready,k.others,k.left,k.shorter
 local date,times,since,sheet,moment=k.date,k.times,k.since,k.sheet,k.moment
 local trace=E.trace and E.trace.landed
 local react,castTime,crowd,targets=k.react,k.castTime,k.crowd,k.targets
 local out,gift=p.demon,p.gift
 -- What a set adds against one kind of creature, and the curse that another Warlock keeps on the target.
 local always=(p.steadyMult or 1)*(p.target.curseOfElements and 1.10 or 1)
 local book={shadowBolt=o.bookBolt,immolate=o.bookImmolate,corruption=o.bookCorruption}
 local at=1

 -- ---- what multiplies each school for the whole fight: the demon that is out, the one that is gone, the link with the first
 -- Master Demonologist: the two others only take less damage (talents_demonology.go).
 local tie=(out=="Imp" or out=="Succubus") and V(T,"masterDemonologist")/100 or 0
 local link=out and T.soulLink and 1+A.soulLink.e[1]/100 or 1
 local steady={shadow=link*(gift=="Imp" and 1+A.burningShadow.e[1]/100 or 1)*(out=="Succubus" and 1+tie or 1),
  fire=link*(gift=="Succubus" and 1+A.touchOfFire.e[1]/100 or 1)*(out=="Imp" and 1+tie or 1)}
 -- ---- and what moves: his curse and Shadow Vulnerability on each enemy, the two buffs of Shadow and Flame
 local cursedTo,weakTo,weakFrom,weakGone={},{},{},{}
 local shade,flare=1,1
 local points=1+V(T,"improvedShadowBolt")/100
 local function hex() return now()<cursedTo[at] and 1.10 or 1 end
 local function shadowAt(t) return (t<cursedTo[at] and 1.10 or 1)*(t<weakTo[at] and points or 1)*shade end
 local function fireAt(t) return (t<cursedTo[at] and 1.10 or 1)*flare end
 local function shadow() return shadowAt(now()) end
 local function fire() return fireAt(now()) end
 own.bolt=function(school) return school=="shadow" and steady.shadow*shadow() or school=="fire" and steady.fire*fire() or link*hex() end
 own.blast=function() return steady.fire*fire() end
 local darker,hotter=1+V(T,"shadowAndFlame",3)/100,1+V(T,"shadowAndFlame",4)/100
 local shadowed={dur=A.shadow.dur,start=function() shade=darker end,fade=function() shade=1 end,reset=function() shade=1 end}
 local flamed={dur=A.flame.dur,start=function() flare=hotter end,fade=function() flare=1 end,reset=function() flare=1 end}
 local trance,amplified,decimated={dur=A.shadowTrance.dur},{dur=A.amplifyCurse.dur},{dur=A.decimation.dur}
 local surely={dur=15} -- Revelation
 local shards=0
 local brand={n=0,till=0,from=0}
 -- When a buff came, and when it went: a player needs a moment to see either.
 local function dated(a) a.start=function() a.from=now() end;a.fade=function() a.gone=now() end end
 dated(trance);dated(decimated);dated(surely)
 local function seenOn(a) return a.on and now()-a.from>=react() end

 -- Revelation: the next spell with a direct hit strikes critically, or the next critical tick of Wrack uses it up.
 own.sure=function(dur) wear(surely,dur) end
 local function certain() return surely.on and 100 or 0 end
 own.done=function(one) if surely.on and one.sure then shed(surely) end end
 -- Hazza'rah's Charm of Destruction: ten points more for the spells of that tree, the burn of Immolate included.
 local charm={dur=20}
 local function charmed() return charm.on and 10 or 0 end
 local function surer() return certain()+charmed() end

 -- ---- the spells. aim: the enemy that a spell was sent to; want: the one that the list chose for its next cast.
 local S={}
 -- What the player does without.
 local doomed,rotten,burning,souls=not o.noDoom,not o.noCorruption,not o.noImmolate,not o.noSoul
 local havoc -- the enemy that holds Bane of Havoc
 local mirrored=crowd>1 and T.baneOfHavoc and rows.baneOfHavoc and record("Bane of Havoc")
 local copied=V(T,"baneOfHavoc")/100*E.Made(p.target.level)
 -- A share of what wounds the others wounds that one as well (bane_of_havoc.go).
 local function echo(amount)
  if havoc and at~=havoc and amount>0 and targets()>=havoc then
   mirrored.hits=mirrored.hits+1;mirrored.dmg=mirrored.dmg+copied*amount
  end
 end
 if mirrored then own.landed=function(_,amount) echo(amount) end end
 local function spell(key,how)
  local row=rows[book[key] and key.."Book" or key] or rows[key]
  if not row then return {} end -- a spell that he has not learned: no list finds it
  if row.base and how.act==nil then how.sure=row.talents.bonus and key~="incinerate" and surer or certain end
  if crowd>1 and row.speed then
   -- Spells of one kind land in the order they left.
   local leave,land,way,first,last=how.leave,how.land,{},1,0
   how.leave=function(critical) last=last+1;way[last]=at;if leave then leave(critical) end end
   how.land=function(amount,critical) at=way[first] or 1;first=first+1;if land then land(amount,critical) end end
   how.clear=function() first,last=1,0 end
  end
  local one=k.spell(row,how)
  one.mult=one.mult*(steady[one.school] or 1)
  one.aim,one.want=1,1
  S[key]=one
  return one
 end
 own.starts=function(one) one.aim=one.want or 1 end
 own.begins=function(one) at=one.aim or 1 end
 local function lands(one)
  at=one.aim
  if k.strike(one,one.main) then return true end
  one.r.miss=one.r.miss+1
  return false
 end
 local eureka=f.eureka
 -- What Eureka! leaves aside: the price of the curses and banes, the whole of Incinerate (spell 1259821, its class masks).
 local function apart() return eureka and eureka.on and 1/.9 or 1 end

 -- ---- damage over time. A tick reads the power and the multipliers of its own moment, and strikes critically with the chance of
 -- its spell; piercing gives it nothing (core/spell_resistances.go). The last tick falls as the effect ends, ahead of
 -- whatever else shares its instant (core/dot.go). q holds what the first enemy has, q[2] and the next ones the others.
 local dusk=V(T,"nightfall")/100
 local function dawn() wear(trance) end
 local heard=#c.tick>0 and k.ticked -- a piece answers to the ticks
 local dots={} -- what Soul Siphon counts and Wrack hurries
 local leaving=crowd>1 and p.target.addEnd~=nil
 local kinds={}
 -- how: ramp (what the base of a tick is multiplied by), night (whether it can bring Shadow Trance), name (its own line).
 local function dot(one,how)
  if not one then
   -- Nothing of the kind lasts on anybody.
   local none={left=0,gone=-huge,ends=0,count=0,period=1,start=function() end,stop=function() end,hurry=function() end,calm=function() end,clear=function() end}
   for i=1,crowd do none[i]=none end
   return none
  end
  local row=one.row
  local d=row.dot
  local r,stream=how.name and record(how.name) or one.r,(how.name or one.name).." tick"
  local base,coef,period,count=d.tick,d.coef,d.period,d.count
  local mult=(steady[one.school] or 1)*always*(how.mult or 1)
  for name,effect in pairs(row.talents.ticks) do mult=mult*(1+V(T,name,effect)/100) end
  local scale=one.school=="shadow" and shadowAt or fireAt
  local school,critMult=one.school,one.critMult
  local ramp,night=how.ramp,how.night and dusk>0 and dusk
  local q={period=period,count=count}
  kinds[#kinds+1]=q
  q[1]=q
  for i=2,crowd do q[i]={} end
  local main,half
  local function plan()
   local d=q
   for i=2,crowd do local e=q[i];if e.next<d.next-SAME or e.next<d.next+SAME and e.mark<d.mark then d=e end end
   q.first=d;times[main],since[main]=d.next,d.mark
  end
  local function tick(d,t)
   at=d.i
   local power,chance,more=moment(school)
   local amount=((ramp and base*ramp(d) or base)+coef*power)*d.amp*mult*more*scale(t)
   r.ticks=r.ticks+1
   local critical=roll(stream)*100<chance-(d.i>1 and k.marked() or 0)+one.critStatic+(how.sure and how.sure() or 0)
   if critical then amount=amount*critMult;r.crits=r.crits+1 end
   r.dmg=r.dmg+amount
   if trace then trace(now(),how.name or one.name,amount,critical) end
   if night and roll("nightfall")<night then soon(dawn) end
   if heard then heard(one) end
   if havoc then echo(amount) end
  end
  main=date(function()
   local d,t=q.first,now()
   -- An enemy that left takes its effects with it.
   if leaving and d.i>1 and targets()<d.i then d.left,d.next,d.gone=0,huge,t;plan();return end
   d.left=d.left-1
   if d.left>0 then d.next,d.mark=t+period,d.left==1 and -1 or t else d.next,d.gone=huge,t end
   plan()
   tick(d,t)
  end)
  function q.start(i)
   local d,t=q[i],now()
   if d.left>0 and d.next-t<SAME then d.left=d.left-1;tick(d,t) end
   d.left,d.from,d.ends,d.next,d.mark=count,t,t+count*period,t+period,count==1 and -1 or t
   plan()
  end
  function q.stop(i)
   local d=q[i]
   if d.left>0 then
    d.left,d.next,d.gone=0,huge,now()
    if half and q.hurried==d then times[half]=huge end
    plan()
   end
  end
  -- Between two ticks, while Wrack lasts (wrack.go): it comes last of what happens at its instant.
  if how.hurried then
   half=date(function()
    local d=q.hurried
    times[half]=huge
    if d.left==0 then return end
    local t=now()
    tick(d,t)
    local next=t+period
    if next<d.ends-SAME then times[half]=next;since[half]=huge end
   end)
   function q.hurry(i)
    local d=q[i]
    q.hurried=d
    if d.left==0 then return end
    local step=period/2
    local n=floor((d.ends-now())/step+1e-6)
    if n%2==0 then n=n-1 end
    if n>0 then times[half]=d.ends-n*step;since[half]=huge end
   end
   function q.calm() times[half]=huge end
  end
  function q.clear() for i=1,crowd do local d=q[i];d.i,d.left,d.from,d.ends,d.gone,d.amp,d.next,d.mark=i,0,0,0,-huge,1,huge,0 end;q.first=q end
  -- What a tick is worth on the average: base points at their mean, critical strikes counted.
  function q.worth(amp)
   local power,chance,more=moment(school)
   return (base+coef*power)*(amp or 1)*mult*more*scale(now())*(1+max(0,chance+one.critStatic+(how.sure and how.sure() or 0))/100*(critMult-1))
  end
  return q
 end
 -- A spell that only leaves an effect: it rolls its hit, and what listens to hits hears it (core/spell_result.go, DealOutcome).
 local function lay(key,leaves)
  return function()
   local one=S[key]
   if not lands(one) then return end
   leaves(at)
   k.landed(one,0,false,true);k.applied(one)
  end
 end
 local agony,doom,siphon,burn,rot
 local slow=T.wrack and rows.wrack and true
 spell("curseOfElements",{base=0,harmful=false,act=function() if lands(S.curseOfElements) then cursedTo[at]=now()+spells.curseOfElements.dur end end})
 -- One Bane at a time on an enemy: the last one takes the place of the other.
 local function lone(i,q)
  if q~=agony then agony.stop(i) end
  if q~=doom then doom.stop(i) end
  if q and havoc==i then havoc=nil end
 end
 local amp=1+V(T,"amplifyCurse")/100
 spell("baneOfAgony",{base=0,price=apart,act=lay("baneOfAgony",function(i)
  lone(i,agony);agony.start(i)
  agony[i].amp=amplified.on and amp or 1
  shed(amplified)
 end)})
 -- The base of Agony grows by thirds of its length: half, whole, half more (agony.go). A tick at the end of a third belongs to it.
 agony=dot(S.baneOfAgony,{hurried=slow,ramp=function(d)
  local past=(now()-d.from)/(spells.baneOfAgony.dot.period*spells.baneOfAgony.dot.count)
  return past<=1/3+1e-9 and .5 or past<=2/3+1e-9 and 1 or 1.5
 end})
 spell("baneOfDoom",{base=0,price=apart,act=lay("baneOfDoom",function(i) lone(i,doom);doom.start(i) end)})
 doom=dot(S.baneOfDoom,{})
 spell("corruption",{base=0,price=apart,act=lay("corruption",function(i) rot.start(i) end)})
 rot=dot(S.corruption,{night=true,hurried=slow,mult=((p.sets[529] or 0)>=4 and 1.12 or 1)*((p.sets[481] or 0)>=3 and 1.02 or 1)})
 dots[1],dots[2]=rot,agony
 if T.siphonLife and not o.noSiphon then
  spell("siphonLife",{base=0,price=apart,act=lay("siphonLife",function(i) siphon.start(i) end)})
  siphon=dot(S.siphonLife,{hurried=slow});dots[3]=siphon
 end
 if mirrored then
  spell("baneOfHavoc",{base=0,harmful=false,act=function() if lands(S.baneOfHavoc) then lone(at);havoc=at end end})
  S.baneOfHavoc.school="shadow" -- only its hit is rolled, and no spell power has its school
 end
 local doomcaller=(p.sets[499] or 0)
 spell("immolate",{scale=fire,land=function() burn.start(at) end})
 if doomcaller>=3 and S.immolate then S.immolate.mult=S.immolate.mult*1.05 end
 -- A fifth of a second less for the cast and what follows it, with four pieces of a set of the battlegrounds or three of the last.
 for id,step in pairs(swift) do
  if (p.sets[id] or 0)>=step and S.immolate then S.immolate.castTime,S.immolate.gcd=S.immolate.castTime-.2,S.immolate.gcd-.2;break end
 end
 burn=dot(S.immolate,{name="Immolate burn",sure=charmed,mult=doomcaller>=3 and 1.05 or 1})

 -- ---- the target below 35 % of its health: Shadow Bolt and Searing Pain quicken Soul Fire (talents_demonology.go, EV-0232)
 local late=V(T,"decimation")~=0 and 1-V(T,"decimation",3)/100
 local function decimate() if late and now()>=late*f.duration then decimated.gone=nil;wear(decimated) end end
 local hard=false -- the running Shadow Bolt began with a cast time: Shadow Trance stays
 local struck=1
 local function weaken()
  local t=now()
  if t>=weakTo[struck] then weakFrom[struck]=t end
  weakTo[struck]=t+A.shadowVulnerability.dur
 end
 spell("shadowBolt",{scale=shadow,quick=function() return trance.on and 0 or 1 end,leave=decimate,
  land=function(_,critical) if critical and points>1 then struck=at;soon(weaken) end end,
  done=function() if trance.on and not hard then shed(trance) end;hard=false end})
 if doomcaller>=5 and S.shadowBolt then S.shadowBolt.cost=S.shadowBolt.cost*.85 end
 local charges=V(T,"demonicBrand",2)
 spell("searingPain",{scale=fire,leave=decimate,land=function()
  if charges>0 and at==1 then
   local t=now()
   if brand.n==0 or t>=brand.till then brand.from=t end
   brand.n,brand.till=charges,t+A.demonicBrand.dur
  end
 end})
 -- A Soul Shard each, unless Decimation waives it (soul_shards.go).
 spell("soulFire",{scale=fire,quick=function() return decimated.on and 1+V(T,"decimation")/100 or 1 end,before=function() if not decimated.on then shards=shards-1 end end})
 if S.soulFire then S.soulFire.cd=S.soulFire.cd*(1+V(T,"decimation",2)/100) end
 spell("deathCoil",{scale=shadow})
 if (p.sets[481] or 0)>=5 and S.deathCoil then S.deathCoil.cd=S.deathCoil.cd*.85 end
 if T.incinerate then
  spell("incinerate",{scale=function() return fire()*(burn[at].left>0 and 1.25 or 1)*(eureka and eureka.on and 1/1.1 or 1) end,price=apart})
 end
 local keeps=V(T,"shadowAndFlame",2)/100
 local function darken() wear(shadowed) end
 local function kindle() wear(flamed) end
 local function refund() shards=min(32,shards+1) end
 if T.conflagrate and not o.noConflagrate then
  spell("conflagrate",{scale=fire,land=function()
   if roll("shadow and flame")>=keeps then burn.stop(at) end
   if darker>1 then soon(darken) end
  end})
 end
 if T.shadowburn and not o.noShadowburn then
  spell("shadowburn",{scale=shadow,before=function() shards=shards-1 end,land=function()
   if roll("shard")<keeps then soon(refund) end
   if hotter>1 then soon(kindle) end
  end})
 end
 -- Health becomes as much mana, a point for each point of Spirit more. The talent and the set raise the mana alone, one after the other:
 -- 1.44 times with both (lifetap.go, item_sets.go).
 local tap=(1+V(T,"improvedLifeTap")/100)*((p.sets[2100] or 0)>=5 and 1.20 or 1)
 local feed -- what the demon receives of it
 local worth=rows.lifeTap and rows.lifeTap.given or spells.lifeTap.base
 spell("lifeTap",{harmful=false,act=function()
  local _,_,_,_,spirit=sheet()
  local mana=(worth+spirit)*tap
  k.gain(mana)
  if feed then feed(mana) end
 end})
 -- Wrack: a channel of six seconds that doubles the pace of the three effects above.
 local seconds
 local hold
 if T.wrack and rows.wrack then
  local row=rows.wrack.dot
  local one=spell("wrack",{base=0,channeled=true,act=function(paid)
   if not lands(S.wrack) then return end
   k.landed(S.wrack,0,false,true);k.applied(S.wrack)
   seconds=0
   k.start(S.wrack,row.period,row.count,S.wrack.tick,S.wrack.over,paid>0)
   own.hold=hold
   for i=1,#dots do dots[i].hurry(at) end
  end})
  local mult=steady.shadow*always
  for name,effect in pairs(one.row.talents.ticks) do mult=mult*(1+V(T,name,effect)/100) end
  local each=V(T,"soulSiphon")/100
  one.tick=function()
   seconds=seconds+1
   at=one.aim
   local n=0
   for i=1,#dots do if dots[i][at].left>0 then n=n+1 end end
   local power,chance,more=moment("shadow")
   local amount=(row.tick+row.coef*power)*mult*more*(eureka and eureka.on and 1.1 or 1)*(1+each*n)*shadow()
   local r=one.r
   r.ticks=r.ticks+1
   local critical=roll("Wrack tick")*100<chance+one.critStatic+certain()
   if critical then amount=amount*one.critMult;r.crits=r.crits+1;shed(surely) end
   r.dmg=r.dmg+amount
   if trace then trace(now(),one.name,amount,critical) end
   if dusk>0 and roll("nightfall wrack")<dusk then soon(dawn) end
   if heard then heard(one) end
   if havoc then echo(amount) end
  end
  one.over=function() for i=1,#dots do dots[i].calm() end end
 end
 -- Hellfire: each second for fifteen, everything within reach burns, himself too: his health is never counted (hellfire.go).
 if crowd>2 and rows.hellfire then
  -- Each second is a spell of its own: Revelation, Insight and Wrath of Cenarius hear it, the other pieces do not (echo).
  local ash=spell("hellfireTick",{scale=fire,proc=true,echo=true})
  spell("hellfire",{base=0,act=function(paid)
   k.start(S.hellfire,spells.hellfire.every,spells.hellfire.dur,S.hellfire.tick,nil,paid>0)
  end}).tick=function()
   local struck=false
   for i=1,targets() do
    at=i
    local amount,critical=k.strike(ash,i==1 and ash.main or ash.adds)
    if amount then k.deal(ash,amount,critical,i==1);struck=struck or critical else ash.r.miss=ash.r.miss+1 end
   end
   if struck and surely.on then shed(surely) end
  end
 end

 -- ---- the demon
 local arise,double
 if out then feed,arise,double=D.companion(c,f,own,k,{out=out,rows=rows,link=link,tie=tie,brand=brand,hex=function() return now()<cursedTo[1] and 1.10 or 1 end}) end
 -- The Voidwalker that is gone gives back mana every four seconds.
 local energy
 if gift=="Voidwalker" then
  energy=date(function() local t=now();times[energy],since[energy]=t+A.felEnergy.every,t;k.gain(A.felEnergy.e[1]/100*k.full()) end)
 end

 -- ---- what the lists play by themselves among the trinkets, the potion and the racial ability
 local kept={}
 local function keep(...)
  for _,name in ipairs({...}) do
   for _,m in ipairs(k.majors) do
    if m.name==name then
     local fits=m.fits
     local one={m=m,open=false}
     m.fits=function() return one.open and (not fits or fits()) end
     kept[name]=one
    end
   end
  end
 end
 local function call(name)
  local one=kept[name]
  if not one then return false end
  local m=one.m
  if m.at>now() or m.clock and m.clock.at>now() then return false end
  one.open=true
  local yes=others()
  one.open=false
  return yes
 end
 local items=DeltaSimCatalog.items
 local analyzer,ephemeral,heart=items[272438].name,items[18820].name,items[249469].name
 local bottle=p.drink and DeltaSimCatalog.consumes[p.drink].name or ""
 local BLOOD,LUNG,ROAR="Blood Fury","Eureka!","Berserking"
 own.item=function(key,dur) if key=="blackBook" then double(dur) else wear(charm,dur) end end
 -- The Black Book is nothing to who has no demon beside him.
 for _,m in ipairs(k.majors) do if m.name==items[19337].name and not out then m.fits=function() return false end end end

 -- ---- Amplify Curse, never by itself
 local loud={at=0,r=T.amplifyCurse and not o.noAmplify and D.quick(p,A.amplifyCurse.cd) and record("Amplify Curse")}
 local function amplify()
  if not loud.r or loud.at>now() or amplified.on then return false end
  loud.at=now()+A.amplifyCurse.cd
  loud.r.casts=loud.r.casts+1
  wear(amplified)
  return true
 end

 -- ---- reading an enemy. While he casts the very spell, its effect counts as already there (core/apl_values_aura.go).
 local running
 local curses=p.hexes
 local function hexed(i) return now()<cursedTo[i] end
 local back -- the instant of a look that is already past (pack)
 local function lasts(d) return d.left>0 or back~=nil and d.gone>back end
 local function up(q,one,i) return lasts(q[i or 1]) or running~=nil and running==one and one.aim==(i or 1) end
 local function rest(q,one,i)
  if running and running==one and one.aim==(i or 1) then return q.count*q.period end
  local d=q[i or 1]
  return d.left>0 and d.ends-now() or 0
 end
 local function gone(q) return q.left==0 and now()-q.gone>=react() end
 local strolling=0 -- until when he walks: only what is instant can be cast
 -- The spell if it can go, sent to that enemy.
 local function go(one,mode,i)
  if mode==AFTER or mode==BUSY or not one then return end
  if strolling>0 and strolling>now() and castTime(one)>0 then return end
  local when=usable(one)
  if when then one.want=i or 1;return one,when end
 end
 local function lock() local _,_,_,speed=sheet();return max(1,floor(1.5/speed*1000+.5)/1000) end
 local function fly(one) return one.flight>0 and f.distance/one.flight or 0 end
 -- Damage for each second of casting, of a spell cast now (core/apl_values_spell.go, SpellExpectedDpet). Asked several times each
 -- time a list is read, it is kept as long as nothing that it reads has changed: `mark` says so.
 local mark,still=0,0
 local function stamp()
  local t=now()
  still=f.duration-t
  mark=k.version()*256+(t<cursedTo[1] and 1 or 0)+(t<weakTo[1] and 2 or 0)+(surely.on and 4 or 0)+(charm.on and 8 or 0)
   +(shade>1 and 16 or 0)+(flare>1 and 32 or 0)+(trance.on and 64 or 0)+(amplified.on and 128 or 0)+k.direct()/4
 end
 local function pays(one,q,amped)
  if one.mark==mark and still>one.needs then return one.pays end
  local cast=castTime(one)
  local lands=cast+fly(one)
  if lands>still then return 0 end
  at=1
  local v=(one.base>0 or one.coef>0) and k.expect(one) or 0
  local n=q and min(q.count,floor((still-lands)/q.period+1e-9)) or 0
  if q then v=v+q.worth(amped)*n end
  v=v/max(cast,lock())
  if not q or n==q.count then one.mark,one.needs,one.pays=mark,lands+n*(q and q.period or 0),v end
  return v
 end
 local function share() return left()/k.full() end
 -- What the best of the plain spells is worth, asked once each time a list is read.
 local plain
 local function other() if not plain then plain=max(pays(S.shadowBolt),pays(S.searingPain),pays(S.deathCoil)) end;return plain end
 local function agonizes()
  return doom.left==0 and agony.left==0 and (not doomed or still<60-SAME or not ready(S.baneOfDoom)) and pays(S.baneOfAgony,agony,amplified.on and amp or 1)>other()
 end
 local function rots() return pays(S.corruption,rot)>other() end
 local function drains() return pays(S.siphonLife,siphon)>other() end
 local function burns() return pays(S.immolate,burn)>other() end
 -- The abilities that wait for the last seconds of Bane of Doom, or for its absence.
 local function burst(mode,extra)
  if mode~=AFTER and mode~=FREE then return false end
  local remain=rest(doom)
  return remain<15 and call(extra) or remain<30 and call(bottle) or remain<8 and call(LUNG) or remain<15 and (call(BLOOD) or call(ROAR))
 end
 -- That group of the lists plays while a Bane of Doom lasts, or once the fight has no room for another one.
 local function closing(remain) return doom.left>0 or not doomed or (remain-5)/60<1 end
 -- Shadow Trance and Revelation as the list sees them, the time that a Shadow Bolt needs.
 local function bolting() return castTime(S.shadowBolt)+fly(S.shadowBolt) end
 local function look(mode)
  running=mode==BEFORE and k.casting() or nil
  if running==S.shadowBolt then hard=true end
 end
 local function branded() return brand.n>0 and now()<brand.till end
 -- Searing Pain keeps the brand on the target.
 local function brands()
  if charges==0 or o.noBrand or running==S.searingPain then return false end
  return not (branded() and now()-brand.from>=react()) or brand.till-now()<2.5
 end
 -- Revelation goes to a Shadow Bolt when its critical strike would bring Shadow Vulnerability (demo_shadow_brand.build.json).
 local function reveals()
  if points==1 or not seenOn(surely) or running==S.shadowBolt then return false end
  local t=now()
  local d=weakTo[1]-t
  return d<=0 and -d>=react() or d>0 and d<bolting()
 end
 local filler=S.incinerate or S.shadowBolt
 local peeking,turning=false,false

 -- ---- one enemy: the lists of ui/specs/warlock/dps/builds, line by line
 local lists={}
 function lists.ruin(mode)
  if mode==BUSY then return end
  if (mode==AFTER or mode==FREE) and others() then return true end
  plain=nil
  if mode==AFTER then if loud.r and loud.at<=now() then stamp();return agonizes() and amplify() end;return end
  look(mode)
  local one,when
  if curses and not hexed(1) then one,when=go(S.curseOfElements,mode);if one then return one,when end end
  local remain=f.duration-now()
  if doomed and remain>=60-SAME then one,when=go(S.baneOfDoom,mode);if one then return one,when end end
  if trance.on then one,when=go(S.shadowBolt,mode);if one then return one,when end end
  stamp()
  local agonyTime=agonizes()
  if agonyTime and mode==FREE and amplify() then return true end
  if agonyTime then one,when=go(S.baneOfAgony,mode);if one then return one,when end end
  if rotten and (not up(rot,S.corruption) or shorter(rest(rot,S.corruption),castTime(S.corruption))) and rots() then one,when=go(S.corruption,mode);if one then return one,when end end
  if siphon and siphon.left==0 and drains() then one,when=go(S.siphonLife,mode);if one then return one,when end end
  if burning and (not up(burn,S.immolate) or shorter(rest(burn,S.immolate),castTime(S.immolate))) and burns() then one,when=go(S.immolate,mode);if one then return one,when end end
  if share()<.30 and remain>60 then one,when=go(S.lifeTap,mode);if one then return one,when end end
  one,when=go(S.shadowBolt,mode);if one then return one,when end
  return go(S.lifeTap,mode)
 end
 function lists.wrack(mode)
  if mode==BUSY then return end
  look(mode)
  local one,when
  local remain=f.duration-now()
  if (mode==AFTER or mode==FREE) and not peeking then
   if agony.left==0 and remain>12 and amplify() then return true end
   if agony.left>0 and rot.left>0 and (not siphon or siphon.left>0) and (call(BLOOD) or call(analyzer) or call(bottle) or call(LUNG) or call(heart)) then return true end
   if others() then return true end
  end
  if mode==AFTER then return end
  if curses and not hexed(1) then one,when=go(S.curseOfElements,mode);if one then return one,when end end
  if rotten and (not up(rot,S.corruption) and remain>6 or rest(rot,S.corruption)<1.5-SAME and remain>8) then one,when=go(S.corruption,mode);if one then return one,when end end
  if agony.left==0 and remain>6 then one,when=go(S.baneOfAgony,mode);if one then return one,when end end
  if siphon and rest(siphon)<3-SAME and remain>10 then one,when=go(S.siphonLife,mode);if one then return one,when end end
  if seenOn(trance) then one,when=go(S.shadowBolt,mode);if one then return one,when end end
  if bolting()>remain then one,when=go(S.deathCoil,mode);if one then return one,when end end
  if share()<.06 and remain>15 then one,when=go(S.lifeTap,mode);if one then return one,when end end
  one,when=go(S.wrack or S.shadowBolt,mode);if one then return one,when end
  return go(S.lifeTap,mode)
 end
 function lists.demoFire(mode)
  if mode==BUSY then return end
  if (mode==AFTER or mode==FREE) and others() then return true end
  look(mode)
  local one,when
  local remain=f.duration-now()
  if mode~=AFTER then
   if curses and not hexed(1) then one,when=go(S.curseOfElements,mode);if one then return one,when end end
   if doomed and remain>60 then one,when=go(S.baneOfDoom,mode);if one then return one,when end end
   if brands() then one,when=go(S.searingPain,mode);if one then return one,when end end
   if doom.left==0 and agony.left==0 and remain>24 then one,when=go(S.baneOfAgony,mode);if one then return one,when end end
   if burning and not up(burn,S.immolate) and remain>15 then one,when=go(S.immolate,mode);if one then return one,when end end
   if rotten and not up(rot,S.corruption) and remain>18 then one,when=go(S.corruption,mode);if one then return one,when end end
   if siphon and not up(siphon,S.siphonLife) and remain>30 then one,when=go(S.siphonLife,mode);if one then return one,when end end
  end
  if closing(remain) then
   if burst(mode,ephemeral) then return true end
   if mode==AFTER then return end
   if doom.left>0 and rest(doom)<15 then one,when=go(S.searingPain,mode);if one then return one,when end end
   if (doom.left==0 or rest(doom)<22) and left()<2600 and remain>60 then one,when=go(S.lifeTap,mode);if one then return one,when end end
  end
  if mode==AFTER then return end
  if souls and seenOn(decimated) and running~=S.soulFire and remain>castTime(S.soulFire)+fly(S.soulFire) and (shards>0 or decimated.on) then one,when=go(S.soulFire,mode);if one then return one,when end end
  if castTime(S.searingPain)>remain then one,when=go(S.deathCoil,mode);if one then return one,when end end
  if share()<.35 and remain>60 then one,when=go(S.lifeTap,mode);if one then return one,when end end
  one,when=go(S.searingPain,mode);if one then return one,when end
  return go(S.lifeTap,mode)
 end
 function lists.demoShadow(mode)
  if mode==BUSY then return end
  if (mode==AFTER or mode==FREE) and others() then return true end
  look(mode)
  local one,when
  local remain=f.duration-now()
  if mode~=AFTER then
   if curses and not hexed(1) then one,when=go(S.curseOfElements,mode);if one then return one,when end end
   if doomed and remain>60 then one,when=go(S.baneOfDoom,mode);if one then return one,when end end
   if brands() then one,when=go(S.searingPain,mode);if one then return one,when end end
   if doom.left==0 and agony.left==0 and remain>24 then one,when=go(S.baneOfAgony,mode);if one then return one,when end end
   if rotten and not up(rot,S.corruption) and remain>18 then one,when=go(S.corruption,mode);if one then return one,when end end
   if siphon and not up(siphon,S.siphonLife) and remain>30 then one,when=go(S.siphonLife,mode);if one then return one,when end end
  end
  if closing(remain) then
   if burst(mode,analyzer) then return true end
   if mode==AFTER then return end
   if doom.left>0 and rest(doom)<15 then one,when=go(S.shadowBolt,mode);if one then return one,when end end
   if (doom.left==0 or rest(doom)<22) and left()<2600 and remain>60 then one,when=go(S.lifeTap,mode);if one then return one,when end end
  end
  if mode==AFTER then return end
  if reveals() then one,when=go(S.shadowBolt,mode);if one then return one,when end end
  if bolting()>remain then one,when=go(S.searingPain,mode);if one then return one,when end end
  if castTime(S.searingPain)>remain then one,when=go(S.deathCoil,mode);if one then return one,when end end
  if share()<.30 and remain>60 then one,when=go(S.lifeTap,mode);if one then return one,when end end
  one,when=go(S.shadowBolt,mode);if one then return one,when end
  return go(S.lifeTap,mode)
 end
 function lists.destruction(mode)
  if mode==BUSY then return end
  if (mode==AFTER or mode==FREE) and others() then return true end
  look(mode)
  local one,when
  local remain=f.duration-now()
  if mode~=AFTER then
   if curses and not hexed(1) then one,when=go(S.curseOfElements,mode);if one then return one,when end end
   if doomed and remain>60 then one,when=go(S.baneOfDoom,mode);if one then return one,when end end
  end
  local bare=doom.left==0 and agony.left==0 and remain>24
  if bare and (mode==AFTER or mode==FREE) and (not doomed or remain<60 or not ready(S.baneOfDoom)) and amplify() then return true end
  if mode~=AFTER then
   if bare then one,when=go(S.baneOfAgony,mode);if one then return one,when end end
   if not up(burn,S.immolate) and remain>15 then one,when=go(S.immolate,mode);if one then return one,when end end
   if rotten and not up(rot,S.corruption) and remain>18 then one,when=go(S.corruption,mode);if one then return one,when end end
   if siphon and not up(siphon,S.siphonLife) and remain>30 then one,when=go(S.siphonLife,mode);if one then return one,when end end
   if S.conflagrate and burn.left>0 then one,when=go(S.conflagrate,mode);if one then return one,when end end
   if S.shadowburn and shards>0 then one,when=go(S.shadowburn,mode);if one then return one,when end end
  end
  local cast=castTime(filler)
  if closing(remain) then
   if burst(mode,heart) then return true end
   if mode==AFTER then return end
   if doom.left>0 and rest(doom)<15 then
    if rest(burn,S.immolate)<cast-SAME then one,when=go(S.immolate,mode);if one then return one,when end end
    one,when=go(filler,mode);if one then return one,when end
   end
   if (doom.left==0 or rest(doom)<22) and left()<2600 and remain>60 then one,when=go(S.lifeTap,mode);if one then return one,when end end
  end
  if mode==AFTER then return end
  if cast+fly(filler)>remain then one,when=go(S.searingPain,mode);if one then return one,when end end
  if castTime(S.searingPain)>remain then one,when=go(S.deathCoil,mode);if one then return one,when end end
  if share()<.35 and remain>60 then one,when=go(S.lifeTap,mode);if one then return one,when end end
  if rest(burn,S.immolate)<cast-SAME then one,when=go(S.immolate,mode);if one then return one,when end end
  one,when=go(filler,mode);if one then return one,when end
  return go(S.lifeTap,mode)
 end

 -- ---- several enemies. He looks at one of them (aim) and turns to the next when the list says so, once at one instant for each
 -- of its reasons; the list is then read again from the top (core/apl_actions_misc.go).
 local packs={}
 local aim,turned=1,{}
 local function turn(why,to)
  if to==aim or turned[why]==now() then return false end
  if peeking then turning=true;return true end
  turned[why]=now();aim=to
  return true
 end
 local function after(i) return i<targets() and i+1 or 1 end
 local function baned(i) return lasts(agony[i]) or lasts(doom[i]) or havoc==i end
 local function allBaned() for i=1,targets() do if not baned(i) then return false end end;return true end
 local function allHexed() local t=now();for i=1,targets() do if t>=cursedTo[i] then return false end end;return true end
 local function whole(q,one)
  for i=1,targets() do if not up(q,one,i) then return false end end
  return true
 end
 local close=5.0001 -- where a blast around him reaches them
 local function within() return targets()>=3 and f.distance<=close and strolling<=now() end
 -- From three enemies on, he walks up to them, fifteen yards at seven yards a second.
 local function distant() return targets()>=3 and f.distance>close and strolling<=now() end
 local function stroll()
  if distant() and not k.casting() then strolling=now()+floor((f.distance-5)/7*1000)/1000;f.distance=5 end
 end
 local function played(q) return q==rot and rotten or q==burn and burning or q==siphon end
 -- The part that four of the lists share: the curse on each, then a Bane, then the other effects in their order. Gives the
 -- spell, or true when he turned.
 -- how: spells and effects in order, amplified (Amplify Curse has its place), wander (the last turn asks for nothing more).
 local function spread(mode,how,remain,near)
  local one,when
  local n=targets()
  local few=n<5
  if few then
   local bare=doom[aim].left==0 and agony[aim].left==0 and havoc~=aim
   if bare then
    if how.amplified and (mode==FREE or mode==AFTER) and not peeking and (not doomed or remain<60 or not ready(S.baneOfDoom)) and amplify() then return true end
    one,when=go(S.baneOfAgony,mode,aim);if one then return one,when end
   end
   if baned(aim) and (hexed(aim) or not curses) and not allBaned() and turn("bane",after(aim)) then return true end
  end
  local held=true
  for i=1,#how,2 do
   local spell_,q=S[how[i]],how[i+1]
   local worth=played(q) and remain>q.count*q.period and not near
   if worth and not up(q,spell_,aim) then one,when=go(spell_,mode,aim);if one then return one,when end end
   local mine=up(q,spell_,aim)
   if mine and worth and held and (hexed(aim) or not curses) and (agony[aim].left>0 or doom[aim].left>0 or not few) and not whole(q,spell_) and turn(how[i],after(aim)) then return true end
   held=held and (mine or not played(q))
  end
  if aim==1 then return end
  local done=(not curses or allHexed()) and (not few or allBaned())
  for i=1,#how,2 do
   local q=how[i+1]
   if done and not how.wander and played(q) and remain>q.count*q.period and not near then done=whole(q,S[how[i]]) end
  end
  if done and turn("main",1) then return true end
 end
 local function hexes(mode)
  if not curses then return end
  if not hexed(aim) then return go(S.curseOfElements,mode,aim) end
  if not allHexed() and turn("curse",after(aim)) then return true end
 end
 -- One list plays the effect of a line on every enemy, one after the other, before anything else, as long as it is worth it: the
 -- round (core/apl_actions_casting.go, strictMultidot).
 local round={}
 local function circle(one,q,gate,mode)
  local n,overlap,t,present=0,one.castTime>0 and castTime(one) or 0,now(),targets()
  local short=false
  for i=1,present do
   local d=q[i]
   if (d.left==0 or d.ends-t<overlap-SAME) and not (running==one and one.aim==i) then short=true;break end
  end
  if not short or not gate() then return end
  local each=max(overlap,lock())
  local last
  for i=1,present do
   local mine,remain=up(q,one,i),rest(q,one,i)
   if not mine or remain<overlap-SAME then n=n+1;round[n]=i;last=i
   elseif last and (not up(q,one,last) or remain-each<=rest(q,one,last)) then n=n+1;round[n]=i;last=i end
  end
  local spell_,when=go(one,mode,round[1])
  if not spell_ then return end
  if n>1 then round.one,round.turn,round.n,round.gate=one,2,n,gate else round.one=nil end
  return spell_,when
 end
 function packs.ruin(mode)
  if mode==BUSY then return end
  look(mode)
  local one,when
  plain=nil
  if mode~=AFTER then stamp() end
  if round.one then
   if mode==AFTER then return end
   if round.gate() then
    one,when=go(round.one,mode,round[round.turn])
    if one then
     round.turn=round.turn+1
     if round.turn>round.n then round.one=nil end
     return one,when
    end
   end
   round.one=nil
  end
  if (mode==AFTER or mode==FREE) and others() then return true end
  if mode==AFTER then if loud.r and loud.at<=now() then stamp();return agonizes() and amplify() end;return end
  if curses and not hexed(1) then one,when=go(S.curseOfElements,mode);if one then return one,when end end
  local remain=f.duration-now()
  if doomed and remain>=60-SAME then one,when=go(S.baneOfDoom,mode);if one then return one,when end end
  if trance.on then one,when=go(S.shadowBolt,mode);if one then return one,when end end
  local agonyTime=agonizes()
  if agonyTime and mode==FREE and amplify() then return true end
  -- A Bane that misses goes to the next enemy: the first one still has none.
  if agonyTime then one,when=circle(S.baneOfAgony,agony,agonizes,mode);if one then return one,when end end
  if rotten then one,when=circle(S.corruption,rot,rots,mode);if one then return one,when end end
  if siphon then one,when=circle(S.siphonLife,siphon,drains,mode);if one then return one,when end end
  if burning then one,when=circle(S.immolate,burn,burns,mode);if one then return one,when end end
  if share()<.30 and remain>60 then one,when=go(S.lifeTap,mode);if one then return one,when end end
  one,when=go(S.shadowBolt,mode);if one then return one,when end
  return go(S.lifeTap,mode)
 end
 local sick={"corruption",rot,amplified=true,wander=true}
 function packs.wrack(mode)
  look(mode)
  if (mode==AFTER or mode==FREE) and not peeking then
   if agony[aim].left==0 and f.duration-now()>12 and amplify() then return true end
   if others() then return true end
  end
  if mode==AFTER then return end
  for _=1,12 do
   local one,when=hexes(mode)
   if peeking and turning then return end
   if one~=true then
    if one then return one,when end
    local remain=f.duration-now()
    if doomed and remain>60 then one,when=go(S.baneOfDoom,mode,after(aim));if one then return one,when end end
    one,when=spread(mode,sick,remain,false)
    if peeking and turning then return end
    if one~=true then
     if one then return one,when end
     if seenOn(trance) then one,when=go(S.shadowBolt,mode,aim);if one then return one,when end end
     if bolting()>remain then one,when=go(S.deathCoil,mode,aim);if one then return one,when end end
     if share()<.06 and remain>15 then one,when=go(S.lifeTap,mode);if one then return one,when end end
     one,when=go(S.wrack or S.shadowBolt,mode,aim);if one then return one,when end
     return go(S.lifeTap,mode)
    end
   end
  end
 end
 -- The three others: the walk, Bane of Doom on the first enemy, the effects of each, then Hellfire.
 local function pass(mode,how)
  for _=1,12 do
   local one,when
   local remain=f.duration-now()
   local near=within()
   if mode~=AFTER then
    one,when=hexes(mode)
    if one and one~=true then return one,when end
   end
   if one~=true then
    -- After a cast the spell in waiting leaves with his first step: what uses no turn stays for later (core/apl.go, queuedSpellDue).
    if mode==AFTER and distant() then return end
    if mode~=AFTER then
     if mode~=BEFORE then stroll();near=within() end
     if doomed and remain>60 then one,when=go(S.baneOfDoom,mode,1);if one then return one,when end end
     if how.havoc then
      if not havoc then one,when=go(S.baneOfHavoc,mode,2);if one then return one,when end end
      if havoc==aim and turn("havoc",after(aim)) then one=true end
     elseif not near and brands() then one,when=go(S.searingPain,mode,1);if one then return one,when end end
    end
    if one~=true then
     if mode~=AFTER then one,when=spread(mode,how,remain,near) elseif how.amplified and doom[aim].left==0 and agony[aim].left==0 and havoc~=aim and targets()<5 and (not doomed or remain<60 or not ready(S.baneOfDoom)) and amplify() then return true end
     if one and one~=true then return one,when end
     if one~=true then
      if mode==BUSY then return end
      if mode~=AFTER and how.fiery then
       if S.conflagrate and burn[aim].left>0 then one,when=go(S.conflagrate,mode,aim);if one then return one,when end end
       if S.shadowburn and shards>0 then one,when=go(S.shadowburn,mode,aim);if one then return one,when end end
      end
      if closing(remain) or near then
       if burst(mode,how.extra) then return true end
       if mode==AFTER then return end
       if (doom.left==0 or rest(doom)<22) and left()<2600 and remain>60 then one,when=go(S.lifeTap,mode);if one then return one,when end end
      end
      if mode==AFTER then return end
      if how.reveal and reveals() then one,when=go(S.shadowBolt,mode,aim);if one then return one,when end end
      if near then one,when=go(S.hellfire,mode);if one then return one,when end end
      if how.soul and souls and not near and seenOn(decimated) and running~=S.soulFire and remain>castTime(S.soulFire)+fly(S.soulFire) and (shards>0 or decimated.on) then one,when=go(S.soulFire,mode,aim);if one then return one,when end end
      local main=how.main
      if main~=S.searingPain and castTime(main)+fly(main)>remain then one,when=go(S.searingPain,mode,aim);if one then return one,when end end
      if castTime(S.searingPain)>remain then one,when=go(S.deathCoil,mode,aim);if one then return one,when end end
      if share()<how.thirst and remain>60 then one,when=go(S.lifeTap,mode);if one then return one,when end end
      if how.fiery and rest(burn,S.immolate,aim)<castTime(main)-SAME then one,when=go(S.immolate,mode,aim);if one then return one,when end end
      one,when=go(main,mode,aim);if one then return one,when end
      return go(S.lifeTap,mode)
     end
    end
   end
  end
 end
 local function forget() for why in pairs(turned) do turned[why]=nil end end
 local function pack(mode,how)
  look(mode)
  if (mode==AFTER or mode==FREE) and others() then return true end
  -- These lists walk: whoever plays one goes on looking while an instant holds him, four times a second, and turns as he looks
  -- (core/apl.go, looksThroughGCD). An effect that ended a moment ago was still there at the first of these looks.
  if mode==FREE then
   local last=(react()-.15)*1.25 -- how long ago the last one was
   for i=3,0,-1 do
    back=now()-.25*i-last
    forget();pass(BUSY,how)
   end
   back=nil
   forget()
  end
  return pass(mode,how)
 end
 local ways={demoFire={"immolate",burn,"corruption",rot,extra=ephemeral,soul=true,main=S.searingPain,thirst=.35},
  demoShadow={"corruption",rot,"immolate",burn,extra=analyzer,reveal=true,main=S.shadowBolt,thirst=.30},
  destruction={"immolate",burn,"corruption",rot,amplified=true,fiery=true,havoc=mirrored and true,extra=heart,main=filler,thirst=.35}}
 for name,how in pairs(ways) do
  if siphon then how[5],how[6]="siphonLife",siphon end
  packs[name]=function(mode) return pack(mode,how) end
 end

 -- ---- below level 60: what real Warlocks cast at one creature (docs/AVANT-60.md). Bane of Agony and Corruption open nine fights out of ten,
 -- then Siphon Life for who has it and Immolate; Shadow Bolts follow, and the wand ends it. An effect that has no time left to pay for its
 -- cast is not renewed. Talents change what comes between: Wrack leaves Immolate aside; Demonic Brand is kept by Searing Pain, that takes the
 -- place of Shadow Bolt; Conflagrate and Shadowburn go off as soon as they can.
 local opening
 if low then
  local wand=k.wand(1)
  local finishing=wand and o.finishing or 0
  local least={agony=10,rot=8,siphon=15,burn=6}
  local main=S.wrack or charges>0 and not o.noBrand and S.searingPain or S.incinerate or S.shadowBolt
  -- The effect is neither there nor on its way, and there is time for it.
  local function wanted(q,one,room) return one and not up(q,one) and f.duration-now()>room end
  function lists.early(mode)
   if (mode==AFTER or mode==FREE) and not peeking and others() then return true end
   if mode==AFTER or mode==BUSY then return end
   look(mode)
   local one,when
   if finishing>0 and f.duration-now()<=finishing then return go(wand,mode) end
   if seenOn(trance) then one,when=go(S.shadowBolt,mode);if one then return one,when end end
   if not o.noAgony and wanted(agony,S.baneOfAgony,least.agony) then one,when=go(S.baneOfAgony,mode);if one then return one,when end end
   if rotten and wanted(rot,S.corruption,least.rot) then one,when=go(S.corruption,mode);if one then return one,when end end
   if siphon and wanted(siphon,S.siphonLife,least.siphon) then one,when=go(S.siphonLife,mode);if one then return one,when end end
   if burning and not S.wrack and wanted(burn,S.immolate,least.burn) then one,when=go(S.immolate,mode);if one then return one,when end end
   if S.conflagrate and burn.left>0 then one,when=go(S.conflagrate,mode);if one then return one,when end end
   if S.shadowburn and shards>0 then one,when=go(S.shadowburn,mode);if one then return one,when end end
   one,when=go(main,mode);if one then return one,when end
   -- Out of mana: the wand until level 40, his own life then or with Wrack.
   if wand and (not S.lifeTap or p.level<40 and not S.wrack) then return go(wand,mode) end
   return go(S.lifeTap,mode)
  end
  opening=function() f.distance=5 end -- the creature runs to him
 end

 local single,several=low and lists.early or lists[style] or lists.ruin,packs[style] or packs.ruin
 own.list=(crowd==1 or low) and single or function(mode)
  local n=targets()
  if n==1 then aim,havoc,round.one=1,nil,nil;return single(mode) end
  if aim>n then aim=1 end
  return several(mode)
 end
 -- The channel is cut after two seconds when Corruption or Agony has ended, unless the list would begin the channel again
 -- (aff_wrack.build.json, interruptIf; core/apl.go, shouldInterruptChannel).
 hold=function()
  if seconds<2 or not (gone(rot) or gone(agony)) or k.gcd()>now() then return false end
  peeking,turning=true,false
  local one,when=own.list(FREE)
  peeking=false
  return turning or one~=nil and one~=S.wrack and when<=now()
 end
 if style=="wrack" and not low then keep(BLOOD,analyzer,bottle,LUNG,heart)
 elseif style~="ruin" and not low then keep(BLOOD,ROAR,LUNG,bottle,style=="demoFire" and ephemeral or style=="demoShadow" and analyzer or heart) end

 -- ---- the start. All but one list begin with a long spell that lands with the first second, a second one right after, and send
 -- the demon a second ahead (prepullActions of the builds).
 local first=not low and ((style=="wrack" or style=="demoShadow") and S.shadowBolt or style~="ruin" and S.soulFire) or nil
 local second=style=="demoShadow" and S.corruption or (style=="demoFire" or style=="destruction") and S.immolate or nil
 local scene
 own.reset=function()
  k.regen()
  if opening then opening() end
  for i=1,crowd do cursedTo[i],weakTo[i],weakFrom[i]=-huge,-huge,-huge end
  for i=1,#kinds do kinds[i].clear() end
  for _,one in pairs(S) do one.aim,one.want,one.mark=1,1,nil;if one.clear then one.clear() end end
  shards,brand.n,brand.till,brand.from,loud.at,hard,running,havoc,at=32,0,0,-huge,0,false,nil,nil,1
  aim,round.one,strolling=1,nil,0
  for why in pairs(turned) do turned[why]=nil end
  if arise then arise(first and -1 or 0) end
  if energy then times[energy],since[energy]=A.felEnergy.every,0 end
  scene=0
  if first then own.prologue() end
 end
 own.prologue=function()
  scene=scene+1
  if scene==1 then k.from(-.9*(castTime(first)+fly(first)))
  elseif scene==2 then k.begin(first)
  elseif scene==3 then k.look(second and -.1 or 0)
  elseif scene==4 and second then k.begin(second) end
 end
end
