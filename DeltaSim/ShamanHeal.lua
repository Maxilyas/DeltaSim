-- The Shaman who heals, of Restoration, at level 60: the numbers of his heals and the way he casts them. What every healer shares is in
-- Healers.lua, the clock in CasterEngine.lua, his numbers against an enemy and those of his totems in ShamanCombat.lua. The numbers are those of
-- WoWSims Forever a04b1478e8bd6305b8d318d51195fcb369f7fe2c (MIT); tests/heals.py compares them with the spell rows of that revision, and
-- tests/heal_shaman.py the fights with its own. docs/CHAMAN.md
local class=DeltaSimClasses and DeltaSimClasses.active
if not class or class.key~="SHAMAN" or not class.combat or not class.combat.healer then return end
local M,D,X=DeltaSimProfiles,class.combat,DeltaSimCasters
local H,C,V=D.healer,X.class,D.V
local min,max,floor,huge=math.min,math.max,math.floor,math.huge
C.heals={
healingWave={id=10396,name="Healing Wave",school="nature",base=1344,gain=22,spread=.1325137,coef=.857,cost=560,cast=3,gcd=1.5},
healingWaveBook={id=25357,name="Healing Wave",school="nature",base=1615,spread=.1325648,coef=.857,cost=620,cast=3,gcd=1.5},
healingWaveEight={id=10395,name="Healing Wave (R8)",school="nature",base=972,gain=23.5,spread=.1373626,coef=.857,cost=440,cast=3,gcd=1.5},
lesserHealingWave={id=10468,name="Lesser Healing Wave",school="nature",base=820,spread=.1090909,coef=.429,cost=380,cast=1.5,gcd=1.5},
chainHeal={id=10623,name="Chain Heal",school="nature",base=490,gain=16.5,spread=.1322034,coef=.714,cost=405,cast=2.5,gcd=1.5},
chainHealTwo={id=10622,name="Chain Heal (R2)",school="nature",base=335,gain=14,spread=.137931,coef=.714,cost=315,cast=2.5,gcd=1.5},
riptide={id=1239243,name="Riptide",school="nature",dot={tick=161,coef=.2,period=3,count=5},cost=230,gcd=1.5,cd=8,category=1228},
riptideTwo={id=1239242,name="Riptide (R2)",school="nature",dot={tick=115,coef=.2,period=3,count=5},cost=180,gcd=1.5,cd=8,category=1228},
riptideOne={id=408521,name="Riptide (R1)",school="nature",dot={tick=89,coef=.2,period=3,count=5},cost=150,gcd=1.5,cd=8,category=1228},
healingStream={id=10463,heal=10461,name="Healing Stream Totem",school="frost",tick=11,coef=.022,period=2,cost=80,gcd=1,dur=300},
}
local wave={direct={healingWay=1,purification=1},crit={tidalMastery=1},cast={improvedHealingWave=1,purification=3},cost={tidalFocus=1}}
for _,key in ipairs({"healingWave","healingWaveBook","healingWaveEight"}) do C.heals[key].talents=wave end
C.heals.lesserHealingWave.talents={direct={purification=1},crit={tidalMastery=1},cost={tidalFocus=1}}
C.heals.chainHeal.talents={direct={purification=1},crit={tidalMastery=1},cast={purification=3},cost={tidalFocus=1}}
C.heals.chainHealTwo.talents=C.heals.chainHeal.talents
for _,key in ipairs({"riptide","riptideTwo","riptideOne"}) do C.heals[key].talents={direct={purification=2},crit={tidalMastery=1},cost={tidalFocus=1}} end
C.heals.healingStream.talents={direct={restorativeTotems=2},cost={totemicFocus=1}}
for name,points in pairs({healingWay={{8,17,25}},improvedHealingWave={{-100,-200,-300,-400,-500}},purification={{2,4,6,8,10},{2,4,6,8,10},{-100,-200,-300,-400,-500}},tidalMastery={{1,2,3,4,5}}}) do C.talents[name]=points end
C.talents.restorativeTotems[2]={10,20,30,40,50}
local RELIC={tides=22345,life=22396,flowing=23005,tidal=272431,urgency=279249,sustaining=23200,icon=249398}
local CLAW,VISION,BOOTS,HEART=280605,19609,278238,249473
-- What is read by number in his fight, and what gives nothing to who heals: a blow, a mirror, a seed that points to a flower.
local read={[CLAW]=true,[VISION]=true,[BOOTS]=true,[HEART]=true}
for _,id in pairs(RELIC) do read[id]=true end
for id in pairs(read) do H.idle[id]=true end
for _,id in ipairs({867,277844,277910}) do H.idle[id]=true end
H.own(X,"read",read)
DeltaSim.language.follow(function()
 local tips,texts=DeltaSimEffectInfo.tips,DeltaSim.texts
 for _,id in pairs(RELIC) do tips[id]=texts["relic."..id] end
 tips[CLAW]=texts["relic.280605"]
end)
-- His sets: mana or healing power, once a minute on average for who casts. Of the Earthshatterer, what helps somebody else (6) and what asks for
-- Lightning Shield, which leaves no room for Water Shield (8), are not counted.
H.bonuses[185]=X.bonuses[185]
H.bonuses[187]={[5]={id=450626,on="cast",ppm=1,every=true,kind="buff",spell=27775,stats={heal=65},dur=10}}
H.bonuses[1679]={[4]=H.bonuses[187][5]}
H.unread[527]={[6]=true,[8]=true}

-- ---- how he counts his mana. While what he has and what will still come back before the end pay for the heal that gives the most each second, he
-- gives everything: EASE of its price is enough, for his Riptides cost less and his critical heals give some back. Otherwise each heal is the one
-- that gives the most for its mana, as soon as he can pay for it: nothing is worth keeping, and a potion drunk early is back in time. What would
-- only come back in the last LATE seconds does not count.
local EASE,LATE=.8,15
-- options: {spell=, heal=, mana=, time=}, the heals that he can cast again and again. The answer: strong and low, the spell that gives the most each
-- second and the one that gives the most for its mana; the strength of the first (heal), the seconds that his mana would last if he chained it
-- (lasts), and the mana that he needs for each second left to give everything (pace).
function H.plan(options,p,k,springs)
 local strong,low
 for _,one in ipairs(options) do
  if not strong or one.heal/one.time>strong.heal/strong.time then strong=one end
  if not low or one.heal/one.mana>low.heal/low.mana then low=one end
 end
 local burn=max(1e-6,H.burn(strong.mana,strong.time,p,k))
 return {springs=springs,strong=strong.spell,low=low.spell,rate=strong.heal/strong.time,heal=strong.heal,lasts=min(600,k.left()/burn),pace=burn-(1-EASE)*strong.mana/strong.time}
end
function H.fight(c,f,own,k)
 local p=c.profile
 local T,o=p.talents,p.options
 local BEFORE,AFTER,BUSY=D.BEFORE,D.AFTER,D.BUSY
 local now,usable,wear,shed=k.now,k.usable,k.wear,k.shed
 local A,rows=C.auras,C.spells
 local people=o.group or 1
 local relic=p.equipment[18]
 local function wears(id,pieces) return (p.sets[id] or 0)>=pieces end
 local function has(id) for _,slot in ipairs(M.slots) do if p.equipment[slot]==id then return true end end end
 local light=has(BOOTS) and .99 or 1
 local wits=V(T,"mentalQuickness")/100
 if wits>0 then own.wits=function(n) k.buff({heal=wits*n},1) end end
 local S={}
 local swift=false -- Nature's Swiftness: the next heal takes no time
 local surely={dur=15} -- Revelation: the next heal is critical
 -- Dormant Heart of the Mountain: each Healing Wave gives healing power to the next heals.
 local heart=(p.equipment[13]==HEART or p.equipment[14]==HEART) and {stats={heal=40},dur=15}
 own.sure=function(dur) wear(surely,dur) end
 local function sure() return surely.on and 100 or 0 end
 local function quick() return swift and 0 or 1 end
 local function heal(key,how)
  local one=k.spell(C.heals[key],how)
  one.cost=one.cost*light
  S[key]=one
  return one
 end
 -- ---- the heals
 local big,thrifty=heal(o.bookHealingWave and "healingWaveBook" or "healingWave",{kind="wave",sure=sure,quick=quick}),heal("healingWaveEight",{kind="wave",sure=sure,quick=quick})
 local lesser=heal("lesserHealingWave",{kind="lesser",sure=sure,quick=quick})
 if relic==RELIC.tidal then big.cost,thrifty.cost=big.cost*.95,thrifty.cost*.95 end
 if relic==RELIC.urgency then lesser.critStatic=lesser.critStatic+4 end
 if relic==RELIC.life then lesser.gain=lesser.gain+80 end -- the reference gives it nothing yet; its text says as much as that of its twin (23006)
 if has(CLAW) then for _,one in ipairs({big,thrifty,lesser}) do one.critStatic=one.critStatic+2 end end
 -- Riptide: what stays on somebody, one of each rank at most, and eight seconds between two casts of any rank (EV-0281).
 local tides,ranks,aim={},{},1
 if T.riptide then
  for r,key in ipairs({"riptide","riptideTwo","riptideOne"}) do
   local one=heal(key,{kind="riptide"})
   local dot=one.row.dot
   if relic==RELIC.tides then one.cost=one.cost*.95 end
   if wears(2109,5) then one.cd=one.cd-1 end
   one.on={}
   one.act=function() one.on[aim].start() end
   one.tick=function() return (dot.tick+dot.coef*k.spellPower("nature"))*one.mult*k.ticks() end
   for i=1,people do
    local d=k.burn(dot.period,dot.count,{name=one.name,stream=i>1 and one.name.." "..i or nil,critMult=one.critMult,crit=function() return one.critStatic end,tick=one.tick})
    one.on[i]=d;tides[#tides+1]=d
   end
   ranks[r]=one
  end
 end
 -- Is somebody still under a Riptide at that instant?
 local function bathed(at) for i=1,#tides do if tides[i].left>0 and tides[i].ends()>at then return true end end end
 -- Chain Heal goes to somebody under a Riptide, which stays: half as much again for the three that it heals.
 local chain,short
 if people>1 then
  local function act(one)
   return function()
    local share=bathed(now()) and 1.5 or 1
    for i=1,min(3,people) do
     local amount,critical=k.strike(one,i==1 and one.main or one.adds)
     k.deal(one,amount*share,critical,i==1)
     share=share*.5
    end
   end
  end
  chain,short=heal("chainHeal",{kind="chain",sure=sure,quick=quick}),heal("chainHealTwo",{kind="chain",sure=sure,quick=quick})
  for _,one in ipairs({chain,short}) do one.act=act(one);if wears(501,5) then one.castTime=one.castTime-.4 end end
 end

 -- ---- his totems of water, one at a time
 local thrift=wears(527,2) and 1+A.totemSet.e[1]/100 or 1
 local stood=-huge
 local function totem(row,act,less)
  local one=k.spell(row,{harmful=false})
  one.cost=one.cost*(one.raw-(less or 0))/one.raw*thrift*light
  one.act=function() stood=now()+row.dur;act() end
  return one
 end
 local cheap=has(VISION) and 20 or 0
 local spring={dur=rows.manaSpring.dur}
 do
  local mine=floor(A.manaSpring.e[1]*(1+V(T,"restorativeTotems")/100)*(wears(527,4) and 1+A.springSet.e[1]/100 or 1)+1e-9)*2.5
  spring.stats={mp5=max(0,mine-(p.buffs.manaSpringTotem and X.buffs.manaSpringTotem.mp5 or 0))}
 end
 local water,stopped
 if o.waterTotem=="stream" then
  local row=C.heals.healingStream
  local r=k.record(row.name)
  local pour,dry=k.pulses(function()
   -- Each of these small heals can be critical: here all of them are, a little.
   local amount=people*(row.tick+row.coef*k.spellPower("frost"))*S.stream.mult*k.ticks()*(1+k.crit()/100*(S.stream.critMult-1))
   r.ticks=r.ticks+people;r.dmg=r.dmg+amount
  end)
  water=totem(row,function() pour(row.dur/row.period,row.period) end,cheap)
  S.stream,stopped=water,dry
 else water=totem(rows.manaSpring,function() wear(spring) end,cheap) end
 local tidal={dur=rows.manaTide.dur,stats={mp5=A.manaTide.e[1]*5/A.manaTide.every}}
 local ebb=A.manaTide.e[1]*floor(rows.manaTide.dur/A.manaTide.every)
 local tide=T.manaTideTotem and totem(rows.manaTide,function()
  if stopped then stopped() else shed(spring) end
  wear(tidal)
 end) or nil
 -- ---- Water Shield: three globes, one for each critical heal, 2 % of the mana, 3.5 s apart
 local globes,globeAt,most=0,-huge,A.waterShield.stacks+(relic==RELIC.sustaining and 1 or 0)
 local function drink() k.gain(k.full()*A.waterMana.e[1]/100) end
 local shield=T.waterShield and k.spell({name="Water Shield",school="nature",gcd=1.5},{harmful=false,act=function() globes=most end}) or nil
 own.landed=function(_,_,critical)
  if critical and globes>0 and now()>=globeAt then
   globes=globes-1;globeAt=now()+A.waterShield.icd
   k.soon(drink)
  end
 end
 own.done=function(one)
  if not one.kind then return end
  if one.kind~="riptide" then
   if surely.on then shed(surely) end
   swift=false
  end
  if relic==RELIC.flowing and one==lesser then k.gain(10) end
  if heart and one.kind=="wave" then wear(heart) end
 end
 local calm=T.naturesSwiftness and k.spell({name="Nature's Swiftness",cd=A.naturesSwiftness.cd},{harmful=false,act=function() swift=true end}) or nil

 -- ---- the list
 local springs=H.springs(k)
 local plan
 local function count()
  local instant=max(1,k.hasted(1.5))
  local options={}
  for _,one in ipairs({big,thrifty,lesser,chain,short}) do
   -- Chain Heal: the second person receives half of it, the third a quarter.
   local reach=one.kind=="chain" and 1.75*(T.riptide and 1.5 or 1) or 1
   options[#options+1]={spell=one,heal=reach*k.expect(one),mana=one.cost,time=max(instant,k.castTime(one))}
  end
  local plan=H.plan(options,p,k,springs)
  -- Riptide: the rank that heals the most, and those that heal the most for their mana, the best one first.
  if #ranks>0 then
   local function whole(one) return one.row.dot.count*one.tick()*(1+(k.crit()+one.critStatic)/100*(one.critMult-1)) end
   plan.wave,plan.waves=ranks[1],{ranks[1],ranks[2],ranks[3]}
   plan.surge=whole(ranks[1])/instant>plan.rate
   table.sort(plan.waves,function(a,b) return whole(a)/a.cost>whole(b)/b.cost end)
  end
  return plan
 end
 -- The mana of what he can still use before the last LATE seconds, each as often as it comes back, and the mana of what waits for him now. His Mana
 -- Tide is not in it: it goes as soon as he will need it, once nothing else waits, for the rest comes back sooner.
 local function coming(t,remain)
  local all,here=0,0
  for i=1,#springs do
   local m=springs[i].m
   local wait=max(t,m.at,m.clock and m.clock.at or 0)-t
   if wait<=remain-LATE then all=all+springs[i].gives*(1+floor((remain-LATE-wait)/max(1,m.cd or 0,m.categoryCd or 0))) end
   if wait<=0 then here=here+springs[i].gives end
  end
  return all,here
 end
 local function usher(one) local at=one and usable(one);if at then return one,at end end
 local function wash(one)
  for i=1,people do if one.on[i].left==0 then aim=i;return usher(one) end end
 end
 own.list=function(mode)
  if mode==BUSY then return end
  if mode~=BEFORE then
   if k.others() then return true end
   if mode==AFTER then return end
  end
  local t,left=now(),k.left()
  local remain=f.duration-t
  local all,here=coming(t,remain)
  local ease=left+all+(tide and tide.clock.at<=t+remain-LATE and ebb or 0)>=plan.pace*remain
  local one,at
  if tide and left+all<plan.pace*remain and here==0 and remain>rows.manaTide.dur and k.full()-left>=ebb then one,at=usher(tide) end
  if not one and stood<=t and remain>30 then one,at=usher(water) end
  if not one and shield and globes==0 and not ease and remain>10 then one,at=usher(shield) end
  if one then return one,at end
  -- Nature's Swiftness, when he gives everything and can pay for a heal: the strongest one that he has the mana for, at once.
  if swift then
   one,at=usher(plan.strong)
   if not one then one,at=usher(plan.low) end
   return one,at
  end
  if calm and ease and calm.clock.at<=t and left>=min(plan.strong.cost,plan.low.cost) then
   if mode==BEFORE then return end -- once the running cast is over
   return calm,t
  end
  -- A Riptide needs three ticks.
  if plan.wave and remain>9 then
   if not ease then
    one,at=wash(plan.waves[1])
    if not one and people==1 then one,at=wash(plan.waves[2]) end
   elseif plan.surge or plan.strong==chain and not bathed(t+k.castTime(chain)) then one,at=wash(plan.wave) end
   if one then return one,at end
  end
  if ease then one,at=usher(plan.strong) end
  if not one then one,at=usher(plan.low) end
  return one,at
 end
 -- ---- before the fight: Water Shield, then his totem of water
 local scene=0
 local beside={}
 c.beside=beside
 own.reset=function()
  scene,swift,globes,globeAt,stood=0,false,0,-huge,-huge
  k.regen();k.from(-2.5)
  plan=plan or count()
  beside.spell,beside.lasts=plan.heal,floor(plan.lasts+.5)
 end
 own.prologue=function()
  scene=scene+1
  if scene==1 then if shield then globes=most end else k.begin(water) end
  k.look(scene==1 and -1 or 0)
 end
end

H.own(D,"habits",function(b,flag,words)
 local text=DeltaSim.text
 local out={words("group",{{nil,text("play.groupOne")},{5,text("play.groupFive")}},nil,nil,true),words("waterTotem",{{nil,text("play.waterSpring")},{"stream",text("play.waterStream")}}),flag("bookHealingWave",false,25357,true)}
 out[1].spell,out[2].spell=10623,10497
 return out
end)
local icons={["Healing Wave"]=10396,["Healing Wave (R8)"]=10395,["Lesser Healing Wave"]=10468,["Chain Heal"]=10623,["Chain Heal (R2)"]=10622,Riptide=1239243,["Riptide (R2)"]=1239242,["Riptide (R1)"]=408521,
 ["Healing Stream Totem"]=10463,["Mana Spring Totem"]=10497,["Mana Tide Totem"]=1325256,["Water Shield"]=408510,["Nature's Swiftness"]=16188}
H.own(D,"icon",function(name,b) return name=="Healing Wave" and b.options.bookHealingWave and 25357 or icons[name] end)
H.own(D,"books",{bookHealingWave=25357})
H.own(D,"fight",H.fight)
H.own(D,"finish",function(p)
 if p.equipment[18]==RELIC.icon then p.castingRegen=p.castingRegen+.08 end
 H.settle(p)
 p.sp=p.sp+V(p.talents,"mentalQuickness")/100*p.intellect
end)
