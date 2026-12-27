-- The Priest who fights, of the Shadow or with Smite: his numbers, his talents and his lists of priorities. The clock is in CasterEngine.lua, what every
-- caster shares in Casters.lua. The numbers are those of WoWSims Forever a04b1478e8bd6305b8d318d51195fcb369f7fe2c (MIT);
-- tests/priest.py compares them with the spell rows of that revision. docs/PRETRE.md
local class=DeltaSimClasses and DeltaSimClasses.active
if not class or class.key~="PRIEST" or not class.combat then return end
local D,X=class.combat,DeltaSimCasters
local V=D.V
local C={}
X.class=C
-- talents={field={talent=effect}}: the effect of that talent, at its rank, changes this field of the spell. direct
-- multiplies the hits and the ticks, hit adds chances to land, bonus adds to what a critical strike adds, cd is in
-- thousandths of a second.
C.spells={
darkSacrifice={id=1277328,name="Dark Sacrifice",school="shadow",gcd=1.5,cd=600,category=1144,dur=15,every=3},
devouringPlague={id=19280,name="Devouring Plague",school="shadow",dot={tick=106,coef=.1,period=3,count=8},cost=985,gcd=1.5,cd=24,category=691,
 talents={direct={darkness=1,shadowform=1,twinDisciplines=2},hit={shadowFocus=1},bonus={shadowform=3},cost={devouringContagion=1,mentalAgility=1,shadowform=2}}},
holyFire={id=15261,name="Holy Fire",school="holy",base=208,spread=.2338308,coef=.75,dot={tick=15,coef=.05,period=2,count=5},cost=255,cast=3.5,gcd=1.5,
 talents={direct={searingLight=1},crit={holySpecialization=1},hit={holyPrecision=1},cast={divineFury=1},cost={mentalAgility=1}}},
holyNova={id=27801,name="Holy Nova",school="holy",base=187,spread=.1435897,coef=.107,cost=750,gcd=1.5,category=431,
 talents={direct={searingLight=1,twinDisciplines=1},crit={holySpecialization=1},hit={holyPrecision=1},cost={mentalAgility=1}}},
innerFocus={id=14751,name="Inner Focus",school="holy",cd=180},
mindBlast={id=10947,name="Mind Blast",school="shadow",base=485,gain=5.2,spread=.05415861,coef=.429,cost=350,cast=1.5,gcd=1.5,cd=8,category=19,
 talents={direct={darkness=1,shadowform=1},hit={shadowFocus=1},bonus={shadowform=3},cost={shadowform=2},cd={improvedMindBlast=1}}},
mindFlay={id=18807,name="Mind Flay",school="shadow",dot={tick=130,coef=.167,period=1,count=3},cost=205,gcd=1.5,binary=true,
 talents={direct={darkness=1,shadowform=1,twinDisciplines=2},hit={shadowFocus=1},bonus={shadowform=3},cost={shadowform=2}}},
-- Its three bolts are another spell: one as it starts, then one a second.
penance={id=1316995,name="Penance",school="holy",cost=385,gcd=1.5,cd=12,category=2414,every=1,dur=2,talents={cost={improvedHealing=1}}},
penanceBolt={id=1316993,name="Penance",school="holy",base=92,coef=.19,speed=40,
 talents={direct={searingLight=1,twinDisciplines=1},crit={holySpecialization=1},hit={holyPrecision=1}}},
shadowWordDeath={id=1309636,name="Shadow Word: Death",school="shadow",base=448,gain=10,spread=.0605,coef=.429,cost=340,gcd=1.5,cd=18,category=1169,binary=true,
 talents={direct={darkness=1,shadowform=1,twinDisciplines=1},hit={shadowFocus=1},bonus={shadowform=3},cost={shadowform=2}}},
smite={id=10934,name="Smite",school="holy",base=170,gain=6.5,spread=.1119593,coef=.714,cost=280,cast=2.5,gcd=1.5,
 talents={direct={searingLight=1},crit={holySpecialization=1},hit={holyPrecision=1},cast={divineFury=1},cost={mentalAgility=1}}},
shadowWordPain={id=10894,name="Shadow Word: Pain",school="shadow",dot={tick=127,coef=.2,period=3,count=6},cost=470,gcd=1.5,
 talents={direct={darkness=1,shadowform=1,twinDisciplines=2},hit={shadowFocus=1},bonus={shadowform=3},cost={mentalAgility=1,shadowform=2}}},
starshards={id=19305,name="Starshards",school="arcane",dot={tick=300,coef=.167,period=1,count=6},cost=350,gcd=1.5,cd=30,category=2522,
 talents={direct={twinDisciplines=2}}},
vampiricEmbrace={id=15286,name="Vampiric Embrace",school="shadow",cost=40,gcd=1.5,cd=30,dur=30,
 talents={hit={holyPrecision=1,shadowFocus=1},cost={mentalAgility=1,shadowform=2}}},
}
-- Low ranks that the list of Smite casts at level 60 too: little mana for all the spell power that their row says.
for key,one in pairs({smite={id=591,name="Smite (R2)",base=27,gain=1.5,spread=.2142857,coef=.571,cost=30,cast=2},
 holyNova={id=15237,name="Holy Nova (R1)",base=27,gain=1.2,spread=.1333333,cost=185}}) do
 for field,v in pairs(C.spells[key]) do if one[field]==nil then one[field]=v end end
 C.spells[key.."Low"]=one
end
-- Effects of each talent, rank by rank.
C.talents={
darkInspiration={{3,6,9,12,15}},
darkness={{2,4,6,8,10}},
devouringContagion={{-25,-50}},
divineFury={{-100,-200,-300,-400,-500}},
earlyDemise={{15,30}},
holyPrecision={{6,12,18}},
holySpecialization={{1,2,3,4,5}},
improvedHealing={{-5,-10,-15}},
improvedMindBlast={{-500,-1000,-1500,-2000,-2500}},
improvedMindFlay={{18,35}},
improvedShadowWordPain={{3000,6000}},
meditation={{17,33,50}},
mentalAgility={{-3,-7,-10}},
mentalStrength={{2,4,6,8,10}},
shadowFocus={{1,2,3,4,5}},
shadowWeaving={{33,67,100}},
shadowform={{10},{-50},{100}},
powerInLight={{2,4,6,8,10}},
searingLight={{2,5},{5,10}},
spiritualGuidance={{1,3,5,6,8},{5,10,15,20,25}},
twinDisciplines={{1,2,3,4,5},{1,2,3,4,5}},
wandSpecialization={{13,25}},
}
-- Auras: seconds, stacks, points of each effect.
C.auras={
darkInspiration={id=1326168,dur=10},
darkSacrifice={id=1277328,mana={320,320}},
eureka={id=1259823,e={-10,10,10}},
holyPurpose={id=1284536,dur=10},
innerFocus={id=14751,e={-100,25}},
powerInfusion={id=10060,dur=15,cd=180,share=20,e={20}},
shadowWeaving={id=15258,dur=15,stacks=5,e={3}},
}
-- The sets that only a Priest can wear, in the layout of Casters.lua (sim/priest/item_sets.go, sim/common/forever/items_sets.go).
for id,steps in pairs({
[344]={[2]={sp=23},[6]={sta=20}},
[389]={[2]={sta=20},[6]={sp=23}},
[390]={[2]={sta=20},[6]={sp=23}},
[549]={[2]={sp=23},[6]={sta=20}},
[1675]={[3]={mp5=8},[6]={sp=23}},
[2072]={[2]={sp=15},[6]={sta=20}},
[2073]={[2]={sta=20},[6]={sp=15}},
[2074]={[2]={sta=20},[6]={sp=15}},
[2075]={[2]={sp=15},[6]={sta=20}},
[2104]={[2]={spi=10},[4]={sp=9}},
[2105]={[2]={sh=1},[4]={sp=14}},
}) do X.sets[id]=steps end
X.against[2105]={[4]={mob=8,stats={sp=21}}}
X.bonuses[525]={[8]={id=28802,on="cast",chance=.05,kind="buff",spell=28804,stats={mp5=24},dur=30}}
X.bonuses[1675]={[4]={id=450576,on="cast",chance=.05,kind="mana",spell=450554,mana={200,200}}}
-- What a set changes in a spell: Finery of Infinite Wisdom, the damage of Shadow Word: Pain; Raiments of Conviction, the
-- seconds of Shadow Word: Death.
C.sets={pain={id=508,pieces=3,spell=26172,e={5}},death={id=2105,pieces=5,spell=1301706,e={-3000}}}
-- Pieces of a Priest that serve his healing, his shield or a cast that a blow delays: nothing of them changes these fights.
for _,id in ipairs({14154,17596,17608,17620,18608,19345,19594,19958,19990,23288,266153,272569,272572,272619,272812,272824,273427,273431,273445}) do X.idle[id]=true end
-- Below level 60 his spells have the last rank that he learned (PriestRanks.lua), and so has what he casts on himself before a fight: the
-- prayers of level 60 are a blessing of one person each there.
D.ranks=DeltaSimCasterRanks
D.taught={mindFlay=true,vampiricEmbrace=true,penance=true} -- the talents that teach a spell of their name
D.fires={penance="penanceBolt"}
function D.gives(p,name)
 local known=D.known(p,C.spells)
 local one=name=="powerWordFortitude" and known.powerWordFortitude or name=="prayerOfSpirit" and known.divineSpirit
 if name=="powerWordFortitude" or name=="prayerOfSpirit" then return one and {[name=="prayerOfSpirit" and "spi" or "sta"]=one.given} or {} end
end
-- The wand ends the creature until Shadowform halves the price of his spells: how many seconds of a fight. The real ones who fight hold it seven
-- to eleven seconds in twenty before level 30, three then, and hardly in that form. A whole creature, with the walk to the next one, the
-- water and the food, takes the least time with eight to twelve, and with none in the form (docs/AVANT-60.md).
local function ending(level,T) return T.shadowform and 0 or level<30 and 8 or 5 end
-- What his own fight shows (Beta.lua): the seconds that his wand shot, and the spells that he casts or does without.
local shown={noPain="shadowWordPain",noPlague="devouringPlague",noBlast="mindBlast",noDeath="shadowWordDeath",noFire="holyFire",embrace="vampiricEmbrace",penance="penance"}
function D.played(p,casts,fights)
 if p.bow then p.options.finishing=(casts[5019] or 0)*p.bow.speed/p.castSpeed/fights end
 for key,word in pairs(shown) do
  local n=0
  for _,row in ipairs(D.ranks[word]) do n=n+(casts[row[1]] or 0) end
  p.options[key]=(n<.5*fights)==(key:find("^no")~=nil)
 end
end
function D.value(T)
 return {int=V(T,"mentalStrength"),casting=V(T,"meditation")/100}
end
-- A Dwarf misses one spell less in a hundred (core/racials.go). Spiritual Guidance makes spell power of Spirit, during the
-- fight too.
function D.finish(p,b)
 if p.level<60 then
  p.options.finishing=p.bow and (p.options.finishing or ending(p.level,p.talents)) or 0
  -- One in three casts Shadow Word: Death at one creature, that wounds him too. Devouring Plague costs as much as two other spells until
  -- Devouring Contagion halves its price: half of those who have it cast it, one in four of the others.
  if p.options.noDeath==nil then p.options.noDeath=true end
  if p.options.noPlague==nil then p.options.noPlague=not p.talents.devouringContagion end
  if p.options.penance==nil then p.options.penance=true end
 end
 if b.race=="Dwarf" then p.spellHit=p.spellHit+1 end
 p.guidance=V(p.talents,"spiritualGuidance")/100
 p.sp=p.sp+p.guidance*p.spirit
end
-- The raid of the page of WoWSims: no Mana Tide, and the Dark Inspiration of a Shadow Priest is his own.
DeltaSimProfiles.raid={arcaneIntellect=true,markOfTheWild=true,powerWordFortitude=true,prayerOfSpirit=true,moonkinAura=true,greaterBlessingOfKings=true,
 greaterBlessingOfWisdom=true,manaSpringTotem=true,judgementOfWisdom=true}
-- The two prayers that a Priest casts on himself, alone or not.
D.own={prayerOfSpirit=true,powerWordFortitude=true}
-- The drinks of that page: Supreme Power, Baked Salmon, the elixirs, the potions of mana and of Spellblasting, a demonic rune.
DeltaSimProfiles.food={[13512]=true,[13935]=true,[12662]=true,[8423]=true,[9264]=true,[13454]=true,[250341]=true,[250337]=true,[250335]=true,[13444]=true,[250937]=true}

-- ---- what the pages ask
-- The list follows the talents (CasterProfiles.lua), and below level 60, where nobody has many yet, the role of the page (b.role, Beta.lua).
local follow=D.style
function D.style(b)
 if b.at and b.at<60 and not (b.options and b.options.style) then return b.role=="smite" and "smite" or "shadow" end
 return follow(b)
end
-- What was read or measured of Shadow Priests says nothing of him (Beta.lua, Proof.lua), and WoWSims has no page that plays him.
function D.who(b) return b and D.style(b)=="smite" and "PRIEST.smite" or "PRIEST" end
function D.homeless(b) return D.style(b)=="smite" end
D.uses={shadow={shadow=1},smite={holy=.5,shadow=.5}}
D.hurts={shadow=true}
-- What adds damage to the Light alone, as an enchant of gloves, says nothing to a Shadow Priest.
local drink=D.drink
function D.drink(id,row)
 local sheet=DeltaSim.sheet
 D.hurts.holy=sheet~=nil and D.style(sheet)=="smite" or nil
 return drink(id,row)
end
-- The talent counts before the misses that gear must still take away. With Smite there are two of them, one for each school.
local caps=D.caps
function D.caps(p)
 local before=p.spellHit
 p.spellHit=before+V(p.talents,"shadowFocus")
 local list=caps(p)
 if p.options.style=="smite" then
  p.spellHit=before+V(p.talents,"holyPrecision")
  list[1][1]=DeltaSim.text("caps.shadow")
  table.insert(list,1,{DeltaSim.text("caps.holy"),caps(p)[1][2]});list[5]=nil
 end
 p.spellHit=before
 return list
end
-- What the player can decide (RoomTarget.lua): how long Mind Flay lasts, then the spells that he may do without.
function D.habits(b,flag,words)
 local T,text=b.talents,DeltaSim.text
 local out={}
 local function add(...) out[#out+1]=flag(...) end
 local smites=D.style(b)=="smite"
 if smites then if T.penance then add("penance",false,1316995) end
 elseif T.mindFlay then out[1]=words("flay",{{nil,text("play.flayWhole")},{2,text("play.flayTwo")}});out[1].spell=18807 end
 add("noDeath",true,1309636);add("noPlague",true,19280)
 if T.innerFocus then add("noFocus",true,14751);if smites then out[#out].tip=text("play.focusSmiteTip") end end
 if T.vampiricEmbrace and not smites then add("embrace",false,15286);out[#out].shared=true end
 return out
end
local icons={Shoot=5019,Smite=10934,["Smite (R2)"]=591,["Holy Fire"]=15261,["Holy Fire burn"]=15261,["Holy Nova"]=27801,["Holy Nova (R1)"]=15237,Penance=1316995,["Dark Sacrifice"]=1277328,["Devouring Plague"]=19280,["Inner Focus"]=14751,["Mind Blast"]=10947,["Mind Flay"]=18807,["Power Infusion"]=10060,
 ["Shadow Word: Death"]=1309636,["Shadow Word: Pain"]=10894,Starshards=19305,["Vampiric Embrace"]=15286}
function D.icon(name) return icons[name] end
-- What a review of a real fight looks for: the spell, and the talent that gives it.
D.cooldowns={{14751,"innerFocus"}}

function D.fight(c,f,own,k)
 local p=c.profile
 local T,o=p.talents,p.options
 local BEFORE,AFTER,FREE,BUSY=D.BEFORE,D.AFTER,D.FREE,D.BUSY
 local min,max=math.min,math.max
 local spells,A=D.known(p,C.spells),C.auras
 local young,smites=p.level<60,o.style=="smite"
 local roll,now,soon=k.roll,k.now,k.soon
 local usable,ready,others,left=k.usable,k.ready,k.others,k.left
 local count,wear,shed,touch,landed=k.count,k.wear,k.shed,k.touch,k.landed

 -- ---- what the spells leave. Each shadow spell that lands weaves one more shadow around the enemy, five at most.
 local weaving=k.stack(A.shadowWeaving.stacks,A.shadowWeaving.dur)
 local thread,chance=A.shadowWeaving.e[1]/100,V(T,"shadowWeaving")/100
 local function weave() k.raise(weaving,1) end
 local function web() return 1+thread*count(weaving) end
 -- The other enemies that bear Shadow Word: Pain, five in all with the first one: each has its own web.
 local aim,webs=1,{}
 for i=2,min(5,k.crowd) do
  local one=k.stack(A.shadowWeaving.stacks,A.shadowWeaving.dur)
  webs[i]={weave=function() k.raise(one,1) end,web=function() return 1+thread*count(one) end}
 end
 local function tie(_,_,main)
  if chance>=1 or chance>0 and roll("shadow weaving")<chance then soon(main==false and webs[aim].weave or weave) end
 end
 -- What an item throws in the school of the shadows takes the talents too, and in that of the Light, Searing Light. His own
 -- Power Infusion raises all of it, as it raises his spells (sim/core/buffs, mask 126: every school but the physical one).
 local dark,light=(1+V(T,"darkness")/100)*(1+V(T,"shadowform")/100),1+V(T,"searingLight")/100
 local infused=1+A.powerInfusion.e[1]/100
 local might={mods={direct=infused,ticks=infused},dur=A.powerInfusion.dur}
 own.bolt=function(school) return (might.on and school~="physical" and infused or 1)*(school=="shadow" and dark*web() or school=="holy" and light or 1) end
 -- Mind Blast, and the last tick of a Mind Flay: more Spirit for ten seconds. Only the strongest one counts.
 local inspired=V(T,"darkInspiration")>0 and not p.buffs.darkInspiration and {stats={spirit=V(T,"darkInspiration")},dur=A.darkInspiration.dur} or nil
 local function inspire() wear(inspired) end

 -- ---- Eureka! of a Gnome: the hits and the channels hurt more and cost less, not the two diseases (core/racials.go).
 local bright,cheap=1,1
 local function web2() return web()*bright end
 local function price() return cheap end
 local eureka={dur=8,start=function() bright,cheap=1+A.eureka.e[2]/100,1+A.eureka.e[1]/100 end,fade=function() bright,cheap=1,1 end}

 -- ---- Inner Focus: the next spell is free and strikes critically more often. A channel keeps it to its end; another
 -- spell loses it as it lands, and a miss leaves it (spelldata/charges.go).
 local focused,follow=false,false
 local sure=A.innerFocus.e[2]
 -- Revelation, the enchant: the next spell is critical. Mind Flay keeps it until one of its ticks is
 -- (common/forever/enchants.go).
 local surely={dur=15}
 own.sure=function(dur) wear(surely,dur) end
 local function spent() shed(surely) end
 local function focus() return surely.on and 100 or focused and sure or 0 end
 -- Early Demise: Shadow Word: Death on a target that is low.
 local demise,low=V(T,"earlyDemise"),V(T,"earlyDemise")>0 and .8 or 2
 local function ending() return surely.on and 100 or now()>=low*f.duration and demise or 0 end
 local S={}
 local function unfocus() if focused then focused=false;S.innerFocus.clock.at=now()+S.innerFocus.cd end end

 -- ---- the spells
 local function spell(key,how) if spells[key] then S[key]=k.spell(spells[key],how) end;return S[key] end -- none: he has not learned it
 spell("mindBlast",{sure=focus,scale=web2,price=price,land=function()
  tie()
  if inspired then soon(inspire) end
 end})
 spell("shadowWordDeath",{sure=ending,scale=web2,price=price,land=tie})
 local function wears(set) return (p.sets[set.id] or 0)>=set.pieces and set.e[1] or 0 end
 if S.shadowWordDeath then S.shadowWordDeath.cd=S.shadowWordDeath.cd+wears(C.sets.death)/1000 end
 -- Damage over time reads the power, the critical strikes and the web of each instant. i: the enemy that bears it, the first by itself.
 local function leaves(key,longer,scale,i)
  local one=S[key]
  if not one then return {left=0,start=function() end,ends=function() return 0 end} end
  local d=one.row.dot
  one.leaves=(one.row.base or 0)==0 -- Holy Fire strikes before it burns
  return k.burn(d.period,d.count+(longer or 0),{name=one.leaves and one.name or one.name.." burn",stream=i and one.name.." adds" or nil,critMult=one.critMult,crit=function() return one.critStatic end,
   tick=function() return i and k.targets()<i and 0 or (d.tick+d.coef*k.spellPower(one.school))*one.mult*k.ticks()*scale() end})
 end
 local pain,plague
 local pains={}
 spell("shadowWordPain",{base=0,land=tie,act=function()
  local one=S.shadowWordPain
  if aim==1 then if touch(one) then pain.start();landed(one,0,false,true) end
  elseif k.strike(one,one.adds) then pains[aim].start();landed(one,0,false,false)
  else one.r.miss=one.r.miss+1 end
 end})
 if S.shadowWordPain then S.shadowWordPain.mult=S.shadowWordPain.mult*(1+wears(C.sets.pain)/100) end
 pain=leaves("shadowWordPain",V(T,"improvedShadowWordPain")/3000,web)
 for i=2,min(5,k.crowd) do pains[i]=leaves("shadowWordPain",V(T,"improvedShadowWordPain")/3000,webs[i].web,i) end
 spell("devouringPlague",{land=tie,act=function()
  if touch(S.devouringPlague) then plague.start();landed(S.devouringPlague,0,false,true) end
 end})
 plague=leaves("devouringPlague",0,function() return web()*(1+k.pierced()) end)
 -- Channels: each tick of Mind Flay hurts more than the one before. halt says when this one can be cut; the Mind Flay that
 -- Inner Focus makes free goes to its end (whole).
 local ramp,grown,beats=1+V(T,"improvedMindFlay")/100,1,0
 local whole=false
 local function channel(key,each,over,halt)
  local one=S[key]
  local d=one.row.dot
  one.leaves=true
  one.act=function(paid)
   local all=whole
   whole=false
   if not touch(one) then return end
   if halt and not all then own.hold=halt end
   grown,beats=1,d.count
   k.start(one,d.period,d.count,each,over,paid>0)
   landed(one,0,false,true)
  end
 end
 if T.mindFlay and spells.mindFlay then
  spell("mindFlay",{channeled=true,price=price,land=tie})
  local one,d=S.mindFlay,spells.mindFlay.dot
  channel("mindFlay",function()
   beats=beats-1
   local struck=k.wave(one,(d.tick+d.coef*k.spellPower("shadow"))*one.mult*k.ticks()*web2()*(1+k.pierced())*grown,focus())
   if struck and surely.on then soon(spent) end
   grown=grown*ramp
   if beats==0 and inspired then soon(inspire) end
  end,unfocus,o.flay and function() return beats==d.count-o.flay and S.mindBlast and S.mindBlast.clock.at<=now() end)
 end
 if p.race=="NightElf" and spells.starshards then
  spell("starshards",{channeled=true,price=price})
  local one,d=S.starshards,spells.starshards.dot
  channel("starshards",function()
   if k.wave(one,(d.tick+d.coef*k.spellPower("arcane"))*one.mult*k.ticks()*bright*(1+k.pierced()),focus()) and surely.on then soon(spent) end
  end,unfocus)
 end
 -- What a channel is worth by the second, from here to the end of the fight at most: Starshards goes when it beats Mind
 -- Flay (core/apl_values_spell.go).
 local rise=(1+ramp+ramp*ramp)/3
 local function worth(one,mult)
  local d=one.row.dot
  local n=min(d.count,math.floor((f.duration-now())/d.period+1e-9))
  return n*(d.tick+d.coef*k.spellPower(one.school))*one.mult*mult*(1+(one.critMult-1)*(k.crit()+focus())/100)/max(max(1,1.5/k.speed()),n*d.period)
 end
 if T.innerFocus and D.quick(p,spells.innerFocus and spells.innerFocus.cd or 180) then
  if not o.noFocus then spell("innerFocus",{harmful=false,act=function() focused,follow=true,true end}) end
  own.free=function() return focused end
 end
 own.landed=function(one) if focused and not one.channeled then soon(unfocus) end end
 own.done=function(one) if surely.on and (one==S.mindBlast or one==S.shadowWordDeath) then shed(surely) end end
 -- Vampiric Embrace hurts nobody: it heals the group, and costs a turn every thirty seconds.
 if T.vampiricEmbrace and o.embrace and spells.vampiricEmbrace then
  spell("vampiricEmbrace",{land=tie,act=function() if touch(S.vampiricEmbrace) then landed(S.vampiricEmbrace,0,false,true) end end})
  S.vampiricEmbrace.leaves=true
 end
 -- An Undead turns health into mana for fifteen seconds, his Spirit with it.
 if p.race=="Undead" and spells.darkSacrifice then
  local row=spells.darkSacrifice
  local n=row.dur/row.every
  local drink=k.pulses(function() k.gain(A.darkSacrifice.mana[1]+k.spirit()/n) end)
  spell("darkSacrifice",{harmful=false,act=function() drink(n,row.every) end})
 end

 -- ---- what the list looks at
 local QUEUE=.4
 local function burns(d,seconds) return d.left>0 and d.ends()-now()>=seconds end
 local useDeath,usePlague=not o.noDeath,not o.noPlague
 -- The ability of a Night Elf and that of a Gnome wait until both diseases last long enough.
 if f.racial and (p.race=="NightElf" or p.race=="Gnome") then
  local least=p.race=="NightElf" and 10 or 8
  if not smites then f.racial.fits=function() return burns(pain,least) and (not usePlague or not S.devouringPlague or burns(plague,least) or S.devouringPlague.clock.at-now()>=8) end end
  if p.race=="Gnome" then f.racial.play=function() wear(eureka) end end
 end
 -- Power Infusion on himself, without a turn.
 if T.powerInfusion and D.quick(p,A.powerInfusion.cd) then
  local a=A.powerInfusion
  local toll=math.floor(a.share*p.baseMana/100+.5)*(1+V(T,"mentalAgility")/100)
  k.major({name="Power Infusion",cd=a.cd,fits=function() return left()>=toll end,play=function() k.pay(toll);wear(might) end})
  -- The one that another Priest gives waits for the end of his own (core/buffs, registerExternalConsecutiveCDApproximation).
  if k.take("powerInfusions") then k.major({name="Power Infusion",cd=a.cd,fits=function() return not might.on end,play=function() wear(might) end}) end
 end
 local function go(one) local at=one and usable(one);if at then return one,at end end
 -- The seconds before a Mind Blast can start again. The cooldown of the running one begins as it lands.
 local function wait() return k.casting()==S.mindBlast and S.mindBlast.cd or S.mindBlast.clock.at-now() end
 own.list=function(mode)
  if mode==BUSY then return end
  local one,at
  if mode~=BEFORE then
   if follow then
    follow=false
    one,at=go(S.mindFlay);if one then whole=true;return one,at end
   end
   if S.darkSacrifice and left()<=2000 then one,at=go(S.darkSacrifice);if one then return one,at end end
   if others() then return true end
   if mode==AFTER then
    -- Inner Focus goes ahead of a Mind Flay that waits for the landing of Mind Blast.
    local calm=S.innerFocus
    if calm and not focused and k.held()==S.mindFlay and calm.clock.at<=now() then
     calm.clock.at=now()+calm.cd;calm.r.casts=calm.r.casts+1;focused,whole=true,true
     return true
    end
    return
   end
  end
  if pain.left==0 then one,at=go(S.shadowWordPain);if one then aim=1;return one,at end end
  if usePlague and plague.left==0 then one,at=go(S.devouringPlague);if one then return one,at end end
  -- The pain of the others, one after the other (defaults.siml, multidot, since 23 December 2026).
  for i=2,min(5,k.crowd>1 and k.targets() or 1) do if pains[i].left==0 then one,at=go(S.shadowWordPain);if one then aim=i;return one,at end end end
  one,at=go(S.mindBlast);if one then return one,at end
  if useDeath then one,at=go(S.shadowWordDeath);if one then return one,at end end
  if S.vampiricEmbrace then one,at=go(S.vampiricEmbrace);if one then return one,at end end
  if S.starshards and wait()>=4 and worth(S.starshards,bright)>(S.mindFlay and worth(S.mindFlay,web2()*rise) or 0) then one,at=go(S.starshards);if one then return one,at end end
  if mode==FREE and S.innerFocus and not focused then
   at=ready(S.innerFocus,QUEUE);if at then return S.innerFocus,at end
  end
  return go(S.mindFlay)
 end

 -- The page drinks its potion of mana under a quarter of the bar, under half of it against several enemies (Mana Potion).
 for _,m in ipairs(k.majors) do if m.key=="potion" then m.fits=function() return left()<=(k.targets()>1 and .5 or .25)*k.full() end end end

 -- ---- the Smite Priest (tools/kept/smite.siml, docs/PRETRE.md). Every dear spell is worth about the same for its mana, and a low rank of
 -- Smite much more: he casts them while enough is left for that one until the end.
 local flame
 if smites then
  f.after=1e-8 -- his casts and his pains beat on the same clock, 1.5 s: a tick goes before the choice of the same instant, as below level 60
  -- No enemy resists a part of what is Holy: piercing gives it nothing. Smite and Penance hurt more an enemy that Shadow Word: Pain or
  -- Holy Fire gnaws, the first one here, and of the Light only they hear Revelation.
  local lit=1+V(T,"powerInLight")/100
  local function shine() return bright*((pain.left>0 or flame.left>0) and lit or 1) end
  local function gleam() return bright end
  local function calm() return focused and sure or 0 end
  -- Learned 32 levels ago or more, a rank never sets off Insight nor Revelation (sim/core, SpellLevelShare): both low ranks here.
  for _,key in ipairs({"smite","smiteLow"}) do spell(key,{sure=focus,scale=shine,price=price,unpierced=true,worth=key=="smiteLow" and 0 or nil}) end
  spell("holyFire",{sure=calm,scale=gleam,price=price,unpierced=true,land=function() flame.start() end})
  -- A tick of Holy Fire can pay for the next Holy Nova.
  local purpose,gift={dur=A.holyPurpose.dur},V(T,"searingLight",2)/100
  flame=leaves("holyFire",0,function() if gift>0 and roll("holy purpose")<gift then soon(function() wear(purpose) end) end;return 1 end)
  for _,key in ipairs(T.holyNova and {"holyNova","holyNovaLow"} or {}) do
   spell(key,{sure=calm,scale=gleam,unpierced=true,worth=key=="holyNovaLow" and 0 or nil,price=function() return purpose.on and 0 or cheap end,act=function() k.sweep(S[key]) end,done=function() shed(purpose) end})
  end
  if T.penance then
   local bolt=spell("penanceBolt",{sure=focus,scale=shine,harmful=false,proc=true,unpierced=true})
   local row=spells.penance
   spell("penance",{channeled=true,price=price,act=function(paid)
    k.send(bolt)
    k.start(S.penance,row.every,row.dur/row.every,function() k.send(bolt) end,function() unfocus();spent() end,paid>0)
   end})
  end
  own.done=function(one) if surely.on and (one==S.smite or one==S.smiteLow or one==S.mindBlast or one==S.shadowWordDeath) then shed(surely) end end
  local remain
  local function spare(one,each) return one and left()-one.cost>=each*remain end
  -- Inner Focus pays for the plague, the dearest one, or for a Mind Blast without it, once the running cast is over.
  local dear=usePlague and S.devouringPlague or S.mindBlast
  local function calmly()
   if not S.innerFocus or focused then return end
   local a,b=ready(S.innerFocus),ready(dear)
   return a and b and max(a,b)
  end
  own.list=function(mode)
   if mode==BUSY then return end
   local one,at
   if mode~=BEFORE then
    if follow then
     follow=false
     one,at=go(dear);if one then return one,at end
    end
    if others() then return true end
    if S.darkSacrifice and k.full()-left()>=A.darkSacrifice.mana[1]*spells.darkSacrifice.dur/spells.darkSacrifice.every+k.spirit() then one,at=go(S.darkSacrifice);if one then return one,at end end
    if mode==AFTER then return end
   end
   local foes=k.targets()
   remain=f.duration-now()
   if pain.left==0 and remain>=6 then one,at=go(S.shadowWordPain);if one then aim=1;return one,at end end
   if foes>1 and S.holyNova then
    if purpose.on or foes>=5 and spare(S.holyNova,40) then one,at=go(S.holyNova);if one then return one,at end end
   end
   if remain>=6 then for i=2,min(5,foes) do if pains[i].left==0 then one,at=go(S.shadowWordPain);if one then aim=i;return one,at end end end end
   if foes>=5 then one,at=go(S.holyNovaLow);if one then return one,at end end
   if usePlague and plague.left==0 and remain>=9 then
    at=dear==S.devouringPlague and calmly()
    if at then return mode~=BEFORE and S.innerFocus or nil,at end
    if spare(S.devouringPlague,15) then one,at=go(S.devouringPlague);if one then return one,at end end
   end
   at=dear==S.mindBlast and calmly()
   if at then return mode~=BEFORE and S.innerFocus or nil,at end
   if spare(S.mindBlast,15) then one,at=go(S.mindBlast);if one then return one,at end end
   one,at=go(S.starshards);if one then return one,at end
   if useDeath and spare(S.shadowWordDeath,15) then one,at=go(S.shadowWordDeath);if one then return one,at end end
   if o.penance and spare(S.penance,15) then one,at=go(S.penance);if one then return one,at end end
   if flame.left==0 and k.casting()~=S.holyFire and spare(S.holyFire,15) then one,at=go(S.holyFire);if one then return one,at end end
   if spare(S.smite,60) then one,at=go(S.smite);if one then return one,at end end
   return go(S.smiteLow)
  end
  for _,m in ipairs(k.majors) do if m.key=="potion" then m.fits=function() return left()<=.5*k.full() end end end
 end

 -- ---- below level 60: what real Shadow Priests cast at one creature (docs/AVANT-60.md). Shadow Word: Pain opens, then Devouring Plague and
 -- Mind Blast; Mind Flay comes between, Smite before it is learned, and the wand ends it. An effect that has no time left to pay for its cast
 -- is not renewed. What comes back in three minutes stays aside. No fight of one who levels with Smite was ever read: he has the same list, with
 -- Penance and Holy Fire before a Smite that never leaves its place to Mind Flay.
 if young then
  if not smites then
   -- Smite hurts more a creature that Shadow Word: Pain gnaws.
   local lit=1+V(T,"powerInLight")/100
   spell("smite",{scale=function() return pain.left>0 and lit or 1 end})
  end
  local wand=k.wand(1+V(T,"wandSpecialization")/100)
  local finishing=wand and o.finishing or 0
  local least={pain=9,plague=12,fire=9}
  own.list=function(mode)
   if mode==BUSY then return end
   if mode~=BEFORE then
    if others() then return true end
    if mode==AFTER then return end
   end
   local one,at
   local remain=f.duration-now()
   if finishing>0 and remain<=finishing then return go(wand) end
   if not o.noPain and pain.left==0 and remain>least.pain then one,at=go(S.shadowWordPain);if one then return one,at end end
   if usePlague and plague.left==0 and remain>least.plague then one,at=go(S.devouringPlague);if one then return one,at end end
   if not o.noBlast then one,at=go(S.mindBlast);if one then return one,at end end
   if useDeath then one,at=go(S.shadowWordDeath);if one then return one,at end end
   if S.vampiricEmbrace then one,at=go(S.vampiricEmbrace);if one then return one,at end end
   if smites then
    one,at=go(S.starshards);if one then return one,at end
    if o.penance then one,at=go(S.penance);if one then return one,at end end
    if not o.noFire and flame.left==0 and k.casting()~=S.holyFire and remain>least.fire then one,at=go(S.holyFire);if one then return one,at end end
   end
   one,at=go(not smites and S.mindFlay or S.smite);if one then return one,at end
   return go(wand)
  end
 end

 -- ---- the start: a Mind Blast lands as the fight begins
 own.reset=function()
  focused,follow,whole,grown,beats,bright,cheap,aim=false,false,false,1,0,1,1,1
  k.regen()
  if young then f.distance=5 -- the creature runs to him
  elseif smites then f.distance=8;k.open(S.smite)
  else k.open(S.mindBlast) end
 end
end
