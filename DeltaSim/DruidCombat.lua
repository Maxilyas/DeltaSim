-- The Druid who fights with spells: Balance. The clock is in CasterEngine.lua, the sheet in CasterProfiles.lua, what every
-- caster shares in Casters.lua. His own numbers are here, in the layout of that file, from the spell rows of WoWSims Forever
-- e8b256906e33bcbfd9bc4af3ee9dc34d1b2371fb (MIT): tests/druid.py compares them. The list of priorities is the one of its page
-- (ui/specs/druid/balance/defaults.siml), with the choices of the player as conditions. docs/DRUIDE.md
local class=DeltaSimClasses and DeltaSimClasses.active
if not class or class.key~="DRUID" or not class.combat then return end
local D,S,M=class.combat,DeltaSimCasters,DeltaSimProfiles
local V=D.V
local min,max=math.min,math.max
local C={}
S.class=C
C.spells={
hurricane={id=17402,name="Hurricane",school="nature",cost=1495,gcd=1.5,dur=10,every=1,talents={cost={moonglow=1}}},
hurricaneTick={id=1278759,name="Hurricane",school="nature",base=132,gain=0,coef=.03,binary=true,
 talents={direct={genesis=2,naturalist=2,moonkinForm=1},bonus={vengeance=1}}},
innervate={id=29166,name="Innervate",school="nature",share=5,gcd=1.5,cd=360,dur=20},
insectSwarm={id=24977,name="Insect Swarm",school="nature",base=0,gain=0,coef=0,binary=true,dot={tick=31,coef=.158,period=2,count=6},cost=160,gcd=1.5,
 talents={ticks={genesis=1,naturalist=2,moonkinForm=1},longer={naturesSplendor=3},bonus={vengeance=1},cost={moonglow=1}}},
moonfire={id=9835,name="Moonfire",school="arcane",base=135,gain=4.6,spread=.1560976,coef=.15,dot={tick=60,coef=.13,period=3,count=4},cost=375,gcd=1.5,
 talents={direct={moonAndStars=2,naturalist=2,moonkinForm=1},ticks={genesis=1,moonAndStars=3,naturalist=2,moonkinForm=1},longer={naturesSplendor=1},
  crit={moonAndStars=1},bonus={vengeance=1},cost={moonglow=1}}},
starfire={id=9876,name="Starfire",school="arcane",base=471,gain=6.4,spread=.1649485,coef=1,cost=315,cast=3.5,gcd=1.5,
 talents={direct={naturalist=2,moonkinForm=1},bonus={vengeance=1},cast={starlightWrath=1},cost={moonglow=1}}},
starfireBook={id=25298,name="Starfire",school="arcane",base=533,gain=0,spread=.162963,coef=1,cost=340,cast=3.5,gcd=1.5,
 talents={direct={naturalist=2,moonkinForm=1},bonus={vengeance=1},cast={starlightWrath=1},cost={moonglow=1}}},
wrath={id=9912,name="Wrath",school="nature",base=91,gain=6,spread=.112,coef=.571,cost=120,cast=2,gcd=1.5,speed=20,
 talents={direct={naturalist=2,moonkinForm=1},crit={eclipse=5},bonus={vengeance=1},cast={starlightWrath=1},cost={starlightWrath=2,moonglow=1}}},
}
-- Effects of each talent, rank by rank. The one of Moonkin Form is that of the passive it wears (24905).
C.talents={
dreamstate={{20,40,60,80,100}},
eclipse={{0,0,0},{-170,-330,-500},{2,2,2},{7,13,20},{7,13,20}},
genesis={{2,4,6,8,10},{2,4,6,8,10}},
heartOfTheWild={{2,4,6,8,10}},
livingSpirit={{5,10,15}},
moonAndStars={{5,10},{5,10},{5,10}},
moonglow={{-8,-17,-25}},
moonkinForm={{10}},
naturalist={{-100,-200,-300,-400,-500},{2,4,6,8,10}},
naturesMajesty={{2,4}},
naturesReach={{10,20},{2,4},{2,4}},
naturesSplendor={{3000},{6000},{2000}},
reflection={{17,33,50}},
starlightWrath={{-100,-200,-300,-400,-500},{-10,-20,-30,-40,-50}},
vengeance={{20,40,60,80,100}},
}
-- Auras: seconds, stacks, points of each effect. chance: times a minute.
C.auras={
clearcasting={id=16870,dur=15},
eclipse={id=408255,dur=15,stacks=4},
moonkinAura={id=24907,e={3}},
moonkinForm={id=24858,e={100,-50}},
naturesGrace={id=16886,dur=3,e={10,-10}},
naturesSwiftness={id=17116,cd=180},
omen={id=16864,ppm=2,icd=10},
}
local A,spells=C.auras,C.spells
-- ---- the sets that he can wear and a Mage cannot, in the words of Casters.lua: statistics, more against one kind of
-- creature, what a cast sets off. tests/druid.py asks the reference for each.
for id,steps in pairs({
[121]={[5]={sh=2}},
[143]={[2]={sh=2}},
[144]={[2]={sp=20}},
[162]={[2]={int=10}},
[185]={[3]={sp=18},[6]={mp5=8}},
[381]={[6]={sta=20}},
[382]={[6]={sta=20}},
[397]={[2]={sta=20}},
[398]={[2]={sta=20}},
[471]={[2]={sta=5}},
[472]={[2]={sta=5},[3]={sc=1}},
[479]={[2]={mp5=4}},
[486]={[2]={sta=5}},
[488]={[2]={sta=5},[3]={sc=1}},
[539]={[2]={sp=15},[6]={sta=20}},
[551]={[2]={sp=15},[6]={sta=20}},
[1667]={[3]={mp5=8},[6]={sp=23}},
[2076]={[2]={sta=20},[6]={sp=15}},
[2077]={[2]={sta=20},[6]={sp=15}},
[2078]={[2]={sta=20},[6]={sp=23}},
[2079]={[2]={sta=20},[6]={sp=23}},
[2080]={[2]={sp=23},[6]={sta=20}},
[2081]={[2]={sp=23},[6]={sta=20}},
[2112]={[2]={spi=10},[4]={sp=9}},
[2114]={[2]={sh=1},[4]={sp=14}},
[2115]={[2]={cast=1}},
[2136]={[3]={sta=15}},
}) do S.sets[id]=steps end
S.against[2114]={[4]={mob=2,stats={sp=21}}}
-- The Blood Tiger only helps a leatherworker, and nobody asks who is one: said as not counted, as for the Warrior.
S.unread[442]={[2]=true}
local bounty={id=450608,on="cast",ppm=1,kind="mana",spell=27782,mana={200,200}}
S.bonuses[185]={[5]=bounty}
S.bonuses[1667]={[4]=bounty}
-- What his own pieces change in his spells (sim/druid/item_idols.go, items.go, item_armor.go): points of critical strike for
-- Wrath and Starfire, spell damage for Moonfire alone, more Spirit, mana for one Wrath in two that lands, seconds of Insect
-- Swarm, then seconds that a critical Wrath adds to it, more of them on a beast. The sentence of each is "relic." and its number.
C.pieces={
[19613]={id=24433,crit=2},
[23197]={id=28854,moonfire=33},
[249396]={id=1248751,spi=5},
[249441]={id=1248996,spell=1302521,chance=.5,mana=35},
[272430]={id=1291061,swarm=2},
[278460]={id=1307400,extends=1,beast=2},
}
-- Sets that change a spell: Starfire of the Haruspex, Insect Swarm of the Grovekeeper.
C.steps={[479]={[5]={id=24480,starfire=3}},[2114]={[5]={id=1301242,swarm=4}}}
D.setTexts={[185]={[5]="bonus.bounty"},[479]={[5]="bonus.haruspex"},[1667]={[4]="bonus.bounty"},[2114]={[5]="bonus.grovekeeper"}}
-- Pieces with an effect that changes no spell of these fights: the blow of a weapon that nobody uses, claws, healing, stealth,
-- lost control. What is counted above has nothing left to say either.
for _,id in ipairs({1726,2243,3194,4264,7730,8345,9423,9449,11608,12243,12528,12796,12802,13057,16397,16448,16496,16555,17073,18853,18863,19323,19340,19955,22397,22398,22399,
 22863,23004,23198,23280,209617,209624,220606,263411,272427,272428,272429,272464,272520,272614,272709,272757,273368,273377,273382,273391,273399,273411,273419,273817,273819,273841,275645,
 278202,278264,278969,279250,279251,285332,288900}) do S.idle[id]=true end
for id in pairs(C.pieces) do S.idle[id],S.read[id]=true,true end
DeltaSim.language.follow(function() for id in pairs(C.pieces) do DeltaSimEffectInfo.tips[id]=DeltaSim.text("relic."..id) end end)
-- What the talents give outside of a fight. His form brings an aura of critical strikes. Three buffs of a group give the same
-- one, and the strongest alone counts (LeaderOfThePackCategory, sim/core/buffs).
local auras={"moonkinAura","leaderOfThePack","campChair"}
local function aura(b)
 local most=0
 for _,name in ipairs(auras) do if (b.buffs or {})[name] then most=max(most,DeltaSimCatalog.buffs[name].sc or 0) end end
 return max(0,A.moonkinAura.e[1]-most)
end
function D.value(T,b)
 local idol=C.pieces[b.gear[18]]
 return {int=V(T,"heartOfTheWild"),spi=(1+V(T,"livingSpirit")/100)*(1+(idol and idol.spi or 0)/100)*100-100,hit=V(T,"naturesReach",3),casting=V(T,"reflection")/100,
  crit=V(T,"naturesMajesty")+(T.moonkinForm and aura(b) or 0)}
end
-- What he casts on himself before a fight.
D.own={markOfTheWild=true}
-- Below level 60 his spells and that blessing have the last rank that he learned (DruidRanks.lua).
D.ranks=DeltaSimCasterRanks
D.taught={insectSwarm=true} -- the talent that teaches a spell of its name
function D.gives(p,name)
 local rank=name=="markOfTheWild" and D.known(p,C.spells).markOfTheWild
 return name=="markOfTheWild" and {int=rank and rank.given or 0,spi=rank and rank.given or 0,sta=rank and rank.given or 0} or nil
end
-- What his own fight shows (Beta.lua): the spells that he does without.
local shown={noMoonfire="moonfire",noSwarm="insectSwarm",noStarfire="starfire"}
function D.played(p,casts,fights)
 for key,word in pairs(shown) do
  local n=0
  for _,row in ipairs(D.ranks[word]) do n=n+(casts[row[1]] or 0) end
  p.options[key]=n<.5*fights
 end
end
-- He casts his own Innervate, and the list drinks under a share of the mana.
D.innervates=true
D.thirst={potion=.8,rune=.7}
-- The share of the damage that each school makes, for what a piece is roughly worth (the weights of the page).
D.uses={balance={arcane=.62,nature=.38}}
-- What his page drinks, eats and throws. Its list drinks a potion of mana, or one of spell damage when the mana is high: the
-- two stand side by side.
M.food={[13512]=true,[13933]=true,[13454]=true,[250343]=true,[250337]=true,[250341]=true,[8423]=true,[12662]=true,[13444]=true,[250937]=true,[260814]=true}
local rivals=M.rivals
function M.rivals(b,id)
 local out={}
 for _,k in ipairs(rivals(b,id)) do
  local two=DeltaSimCatalog.consumes[k].kind==1 and DeltaSimCatalog.consumes[id].kind==1
  if not (two and (D.potions[k]==nil)~=(D.potions[id]==nil)) then out[#out+1]=k end
 end
 return out
end
-- An idol has no statistic: its effect gives it a place among the pieces that are tried first.
local priority=D.priority
function D.priority(v) return priority(v)+(C.pieces[v.id] and 30 or 0) end
-- What only raises a school that he does not cast does nothing for him.
D.hurts={arcane=true,nature=true}

-- ---- what the player can decide (RoomTarget.lua)
function D.habits(b,flag,words)
 local T,out=b.talents,{}
 local function add(...) out[#out+1]=flag(...) end
 add("noMoonfire",true,9835)
 if T.insectSwarm then add("noSwarm",true,24977) end
 add("noStarfire",true,9876)
 -- On himself, given to somebody who keeps a part of it for him (dreamstate, innervate.go), or never. Once he gives it, the search
 -- of the best habits leaves it alone.
 local say=DeltaSim.text
 local gift=words("innervate",{{nil,say("play.innervate.self")},{"gift",say("play.innervate.gift")},{"never",say("play.never")}})
 gift.spell,gift.shared,gift.on=29166,true,function(z) return z.options.innervate=="gift" end
 out[#out+1]=gift
 if (DeltaSimDB.target.count or 1)>3 then add("noHurricane",true,17402) end
 -- The last rank of Starfire comes from a book.
 add("bookStarfire",false,25298,true)
 return out
end
D.books={bookStarfire=25298}
local icons={Wrath=9912,Moonfire=9835,["Moonfire burn"]=9835,["Insect Swarm"]=24977,["Insect Swarm burn"]=24977,Hurricane=17402,Innervate=29166,["Read Leyline"]=1259705}
function D.icon(name,b) return name=="Starfire" and (b.options.bookStarfire and 25298 or 9876) or icons[name] end
-- The damage meter counts the blows of Hurricane under another number (Review.lua).
function D.meter(name) return name=="Hurricane" and 1278759 or nil end

function D.fight(c,f,own,k)
 local p=c.profile
 local T,o=p.talents,p.options
 local BEFORE,AFTER,FREE,BUSY=D.BEFORE,D.AFTER,D.FREE,D.BUSY
 local roll,now,soon=k.roll,k.now,k.soon
 local count,set,raise,seen,seenUp=k.count,k.set,k.raise,k.seen,k.seenUp
 local wear,usable,ready,others,left=k.wear,k.usable,k.ready,k.others,k.left
 local full=k.full
 local crowd=k.crowd
 -- A spell that he has not learned keeps its row of level 60 there: the list below level 60 only casts what he knows.
 local young=p.level<60
 local spells,known=spells,young and D.known(p,C.spells) or C.spells
 if young then spells=setmetatable({},{__index=function(_,key) return known[key] or C.spells[key] end}) end
 local form=T.moonkinForm
 local cursed=p.target.curseOfElements and 1.10 or 1
 -- What an item deals on its own: Naturalist raises every school, the form two of them.
 local whole=1+V(T,"naturalist",2)/100
 local feathers=1+V(T,"moonkinForm")/100
 own.blast=function() return whole end
 own.bolt=function(school) return whole*((school=="arcane" or school=="nature") and feathers or 1) end

 -- ---- Nature's Grace: a critical strike of a spell, ticks and Hurricane aside, shortens what is cast in the next three
 -- seconds, and the global cooldown of his own spells a tenth more (sim/druid/talents_balance.go)
 local grace={stats={cast=A.naturesGrace.e[1]},dur=A.naturesGrace.dur}
 local brisk=1+A.naturesGrace.e[2]/100
 own.brisk=function(one) return grace.on and one.quickened and brisk or 1 end
 if T.naturesGrace then
  local before=own.crit
  local function graced() wear(grace) end
  own.crit=function() if before then before() end;soon(graced) end
 end

 -- ---- Omen of Clarity: twice a minute for what the cast lasts without haste, an instant a second and a half, once in ten
 -- seconds; twice as often in his form. The next spell is free, Wrath and Innervate aside: they leave it (omen_of_clarity.go)
 local clear=k.stack(1,A.clearcasting.dur)
 local rate=p.level<20 and 0 or A.omen.ppm/60*(form and 1+A.moonkinForm.e[1]/100 or 1) -- it is taught at level 20
 local pause=A.omen.icd*(form and 1+A.moonkinForm.e[2]/100 or 1)
 local omenAt=0
 local function clearing() raise(clear,1) end
 local function omen(seconds)
  local t=now()
  if roll("omen")<rate*seconds and t>=omenAt then omenAt=t+pause;soon(clearing) end
 end
 own.free=function(one) return one.freed and count(clear)>0 end

 -- ---- Eclipse: each Wrath that will land leaves two charges as it is cast, up to four, and each takes half a second off a
 -- Starfire. One goes with every Starfire, whether it lands or not.
 local eclipse=k.stack(A.eclipse.stacks,A.eclipse.dur)
 local given=V(T,"eclipse",3)
 local sooner=-V(T,"eclipse",2)/1000

 -- ---- Revelation, an enchant: the next Wrath, Starfire or Moonfire strikes critically, or the next blow of Hurricane on each
 -- enemy; Insect Swarm leaves it (sim/common/forever/enchants.go)
 local surely={dur=15}
 local function revealed() return surely.on and 100 or 0 end
 local function spent() k.shed(surely) end
 own.sure=function(dur) wear(surely,dur) end

 -- ---- the spells
 local s={}
 local idol,neck=C.pieces[p.equipment[18]] or {},C.pieces[p.equipment[2]] or {}
 -- What the pieces of a set add to a spell.
 local function dressed(word)
  local sum=0
  for id,steps in pairs(C.steps) do for n,one in pairs(steps) do if (p.sets[id] or 0)>=n then sum=sum+(one[word] or 0) end end end
  return sum
 end
 local function spell(key,how)
  how.quickened,how.freed,how.sure=true,key~="wrath",key~="insectSwarm" and revealed or nil
  s[key]=k.spell(spells[key],how)
  return s[key]
 end
 local swarms,moonfires
 -- The idol of the Wild Court: a critical Wrath makes Insect Swarm last longer, never longer than a new one.
 local more=idol.extends and idol.extends+(p.target.mob==1 and idol.beast or 0) or 0
 local function extended() swarms[1].extend(more) end
 local function repaid() k.gain(idol.mana) end
 local wrath=spell("wrath",{leave=given>0 and function() raise(eclipse,given) end or nil,land=function(_,critical)
  if critical and more>0 and swarms then soon(extended) end
  if idol.mana and roll("idol")<idol.chance then soon(repaid) end
 end})
 local starfire=k.spell(spells[o.bookStarfire and not young and "starfireBook" or "starfire"],{quickened=true,freed=true,sure=revealed,
  done=function() local n=count(eclipse);if n>0 then set(eclipse,n-1) end end})
 wrath.critStatic=wrath.critStatic+(neck.crit or 0)
 starfire.critStatic=starfire.critStatic+(neck.crit or 0)+dressed("starfire")
 local long=starfire.castTime
 starfire.quick=function() return count(eclipse)>0 and (long-sooner)/long or 1 end
 wrath.seconds=function() return wrath.castTime end
 -- Nature's Swiftness, out of his form only: the next Wrath takes no time (natures_swiftness.go).
 if T.naturesSwiftness and not form and D.quick(p,A.naturesSwiftness.cd) then
  local swift={dur=math.huge}
  k.major({name="Nature's Swiftness",cd=A.naturesSwiftness.cd,play=function() wear(swift) end})
  wrath.quick=function() return swift.on and 0 or 1 end
  wrath.done=function() k.shed(swift) end
 end
 starfire.seconds=function() return count(eclipse)>0 and long-sooner or long end

 -- ---- damage over time, on four enemies at most. A tick reads the power of the moment and never asks again whether it lands.
 local reach=min(4,crowd)
 local function product(row,field)
  local names,n={},1
  for name in pairs(row.talents[field] or {}) do names[#names+1]=name end
  table.sort(names)
  for _,name in ipairs(names) do n=n*(1+V(T,name,row.talents[field][name])/100) end
  return n
 end
 local function trail(one,row,name,longer,piercing)
  local d=row.dot
  local seconds=d.count*d.period+longer
  local extra=one.power and one.power() or 0
  for talent,effect in pairs(row.talents.longer or {}) do seconds=seconds+V(T,talent,effect)/1000 end
  local mult=product(row,"ticks")*cursed*(p.steadyMult or 1)
  local list={}
  for i=1,reach do
   list[i]=k.burn(d.period,math.floor(seconds/d.period+.5),{name=name,stream=i>1 and name.." adds" or nil,critMult=one.critMult,crit=function() return one.critStatic end,
    tick=function()
     if i>1 and k.targets()<i then return 0 end
     return (d.tick+d.coef*(k.spellPower(row.school)+extra))*mult*k.ticks()*(piercing and 1+k.pierced() or 1)
    end})
  end
  return list
 end
 local aim=1
 local moonfire=spell("moonfire",{seconds=function() return 1.5 end,power=idol.moonfire and function() return idol.moonfire end or nil,
  act=function() k.send(s.moonfire,aim>1 and s.moonfire.adds or nil) end,
  leave=function() moonfires[aim].start() end})
 moonfires=trail(moonfire,spells.moonfire,"Moonfire burn",0)
 local swarm
 if T.insectSwarm then
  swarm=spell("insectSwarm",{seconds=function() return 1.5 end,act=function()
   -- It only asks whether it lands: what follows never strikes at once.
   local one=s.insectSwarm
   local landed=k.strike(one,aim>1 and one.adds or one.main)
   if landed then swarms[aim].start();k.deal(one,0,false,true) else one.r.miss=one.r.miss+1 end
  end})
  swarms=trail(swarm,spells.insectSwarm,"Insect Swarm burn",(idol.swarm or 0)+dressed("swarm"),true)
 end
 -- Hurricane: a channel of ten seconds, a blow a second on everybody, sooner with haste.
 -- Each second is a spell of its own: Revelation, Insight and Wrath of Cenarius hear it, the other pieces do not (echo).
 spell("hurricaneTick",{harmful=false,unpierced=true,proc=true,echo=true})
 local storm=spell("hurricane",{channeled=true,act=function(paid)
  local n=k.targets()
  for i=1,n do k.landed(s.hurricane,0,false,i==1,1) end
  for _=1,n do omen(1.5) end
  local period=k.hasted(1)
  k.start(s.hurricane,period,math.floor(spells.hurricane.dur/period+.5),function() if k.sweep(s.hurricaneTick) and surely.on then spent() end end,nil,paid>0)
 end})
 -- Given to somebody else, Dreamstate keeps a share of it (innervate.go). The strongest of two counts alone, so a share cast under
 -- the one of another Druid only gives what is left of it afterwards.
 local gift=o.innervate=="gift"
 local share=gift and V(T,"dreamstate")>0 and own.flood(V(T,"dreamstate")/100)
 local flow,later=own.innervate,0
 own.share=share or nil
 if share then
  local fade=flow.fade
  flow.fade=function() fade();if later>now() then wear(share,later-now()) end end
 end
 local innervate=k.spell(spells.innervate,{harmful=false,act=function()
  if not gift then wear(flow) elseif share and flow.on then later=now()+share.dur elseif share then wear(share) end
  if form then omen(1.5) end
 end})

 -- ---- what every spell does as it starts and as it lands
 own.begins=function(one) if one.freed and count(clear)>0 then set(clear,0) end end
 own.landed=function(one) if one.seconds and not one.proc then omen(one.seconds()) end end
 own.done=function(one) if surely.on and one.sure and not one.channeled then spent() end end

 -- ---- the list of priorities
 local useMoonfire,useSwarm,useStarfire,useInnervate,useStorm=not o.noMoonfire,swarm and not o.noSwarm,not o.noStarfire,o.innervate~="never",not o.noHurricane
 -- Below level 60, one creature after the other (docs/AVANT-60.md): the same list, Starfire all the time for who has no Eclipse. Of nine real
 -- Druids without it, six cast Starfire, four of them half of the time or more, and a creature takes 6 to 10 % less time so. No Moonfire in
 -- the last seconds, and nothing that comes back in minutes.
 local last=2.5
 if young then
  useMoonfire,useSwarm,useStarfire=useMoonfire and known.moonfire,useSwarm and known.insectSwarm,useStarfire and known.starfire
  useInnervate,useStorm,last=D.quick(p,spells.innervate.cd),false,-1
 end
 local function bare(list)
  local n=min(reach,k.targets())
  for i=1,n do if list[i].left==0 then return i end end
 end
 local function go(one) local when=usable(one);if when then return one,when end end
 own.list=function(mode)
  if mode==AFTER or mode==FREE then
   if others() then return true end
   if useInnervate and left()<.4*full() and (gift or not own.innervate.on) then local one,at=go(innervate);if one then return one,at end end
  end
  if mode==AFTER or mode==BUSY then return end
  local one,at
  local rest=f.duration-now()
  local enemies=k.targets()
  if useStorm and (enemies>=5 or enemies==4 and not (useMoonfire and bare(moonfires)) and not (useSwarm and bare(swarms))) then one,at=go(storm);if one then return one,at end end
  if useMoonfire and rest<=last then one,at=go(moonfire);if one then aim=1;return one,at end end
  if rest>8 then
   local on=useMoonfire and bare(moonfires)
   if on then one,at=go(moonfire);if one then aim=on;return one,at end end
   on=useSwarm and bare(swarms)
   if on then one,at=go(swarm);if one then aim=on;return one,at end end
  end
  if useStarfire then
   local running=k.casting()
   local lit
   -- Without the talent there is nothing to wait for: the list casts it all the time.
   if given==0 then lit=true
   elseif running==starfire then lit=seen(eclipse)>=2
   else lit=seenUp(eclipse) or running==wrath and k.miss(wrath)<=1e-9 end
   if lit then one,at=go(starfire);if one then return one,at end end
  end
  return go(wrath)
 end

 -- ---- the start: two Wraths, the first of which lands with the pull. A High Order Skyborne reads the leylines before.
 local energized={dur=15,start=function() k.boost(1.5) end,fade=function() k.boost(1/1.5) end}
 local leyline
 if p.race=="HighOrderSkyborne" then
  leyline=k.spell({id=1259705,name="Read Leyline",school="arcane",cast=.5,gcd=1.5,cd=120},{harmful=false,act=function() wear(energized) end})
  own.innervated=function() k.shed(energized) end
 end
 local scene=0
 own.reset=function()
  scene,omenAt,aim,later=0,0,1,0
  k.regen()
  if young then f.distance=5 else own.prologue() end -- the creature runs to him
 end
 own.prologue=function()
  scene=scene+1
  -- The time of the first Wrath is written without the rounding of its cast.
  local lead=wrath.castTime/p.castSpeed+20/wrath.flight-.05
  if scene==1 then
   if leyline then k.from(-lead-k.hasted(1.5)-.05) else scene=3;k.from(-lead) end
  elseif scene==2 then k.begin(leyline)
  elseif scene==3 then k.look(-lead)
  else k.begin(wrath) end
 end
 if young then own.prologue=nil end
end
