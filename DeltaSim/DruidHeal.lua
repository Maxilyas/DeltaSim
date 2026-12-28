-- The Druid who heals, of Restoration, at level 60: the numbers of his heals and the way he casts them. What every healer shares is in
-- Healers.lua, the clock in CasterEngine.lua, his numbers against an enemy in DruidCombat.lua. WoWSims Forever has the rows of his spells
-- (a04b1478e8bd6305b8d318d51195fcb369f7fe2c, MIT) but heals nobody with them: what they do was measured in the game (EV-0274 and EV-0020 of its
-- docs, then the heals of real raids), and tests/heal_druid.py plays those raids again, cast by cast. docs/DRUIDE.md
local class=DeltaSimClasses and DeltaSimClasses.active
if not class or class.key~="DRUID" or not class.combat or not class.combat.healer then return end
local D,X=class.combat,DeltaSimCasters
local H,C,V=D.healer,X.class,D.V
local min,max,floor,sqrt,huge=math.min,math.max,math.floor,math.sqrt,math.huge
-- part: what a low rank keeps of its coefficients at level 60, (32 + its last level - 60) / 20. The ranks that are not here are never the best one,
-- whatever his healing power, his Spirit and what mana is worth to him.
C.heals={
rejuvenation={id=9841,name="Rejuvenation",school="nature",dot={tick=161,coef=.2,period=3,count=4},cost=335,gcd=1.5},
rejuvenationBook={id=25299,name="Rejuvenation",school="nature",dot={tick=194,coef=.2,period=3,count=4},cost=360,gcd=1.5},
rejuvenationEight={id=9839,name="Rejuvenation (R8)",school="nature",dot={tick=94,coef=.2,period=3,count=4},cost=235,gcd=1.5},
rejuvenationOne={id=774,name="Rejuvenation (R1)",school="nature",part=.1,dot={tick=8,coef=.2,period=3,count=4},cost=25,gcd=1.5},
regrowth={id=9858,name="Regrowth",school="nature",base=1021,spread=.1093308,coef=.286,dot={tick=142,coef=.071,period=3,count=7},cost=525,cast=2,gcd=1.5},
regrowthSix={id=9750,name="Regrowth (R6)",school="nature",base=504,gain=23.5,spread=.1178637,coef=.286,part=.95,dot={tick=68,coef=.071,period=3,count=7},cost=305,cast=2,gcd=1.5},
regrowthOne={id=8936,name="Regrowth (R1)",school="nature",base=87,gain=9,spread=.1538462,coef=.286,part=.1,dot={tick=13,coef=.071,period=3,count=7},cost=70,cast=2,gcd=1.5},
healingTouch={id=9889,name="Healing Touch",school="nature",base=1920,gain=26.4,spread=.1650485,coef=1,cost=755,cast=3.5,gcd=1.5},
healingTouchBook={id=25297,name="Healing Touch",school="nature",base=2332,spread=.1658576,coef=1,cost=840,cast=3.5,gcd=1.5},
wildGrowth={id=1238215,name="Wild Growth",school="nature",dot={tick=97,coef=.066,period=1,count=7},cost=1050,cast=3,gcd=1.5,cd=6,category=1237},
wildGrowthTwo={id=1238214,name="Wild Growth (R2)",school="nature",dot={tick=70.4,coef=.066,period=1,count=7},cost=755,cast=3,gcd=1.5,cd=6,category=1237},
wildGrowthOne={id=408120,name="Wild Growth (R1)",school="nature",dot={tick=48,coef=.066,period=1,count=7},cost=550,cast=3,gcd=1.5,cd=6,category=1237},
swiftmend={id=18562,name="Swiftmend",school="nature",base=1,share=20,gcd=1.5,cd=15},
tranquility={id=9863,name="Tranquility",school="nature",dot={tick=285,coef=.067,period=2,count=5},cost=925,gcd=1.5,cd=300,category=46},
}
C.ranks={rejuvenation={"rejuvenation","rejuvenationEight","rejuvenationOne"},regrowth={"regrowth","regrowthSix","regrowthOne"},wildGrowth={"wildGrowth","wildGrowthTwo","wildGrowthOne"}}
for name,talents in pairs({Rejuvenation={direct={giftOfNature=2,genesis=1,improvedRejuvenation=1}},Regrowth={direct={giftOfNature=1},crit={improvedRegrowth=1}},["Healing Touch"]={direct={giftOfNature=1},cast={naturalist=1},cost={tranquilSpirit=1}},
 ["Wild Growth"]={direct={giftOfNature=2,genesis=1},cast={naturalist=1}},Tranquility={direct={genesis=1},cost={tranquilSpirit=1},cd={improvedTranquility=2}}}) do
 for _,row in pairs(C.heals) do if row.name:find(name,1,true)==1 then row.talents=talents end end
end
for name,points in pairs({giftOfNature={{2,4,6,8,10},{2,4,6,8,10}},improvedRejuvenation={{5,10,15}},improvedRegrowth={{10,20,30,40,50}},tranquilSpirit={{-2,-4,-6,-8,-10}},improvedTranquility={{-50,-100},{-30,-60}}}) do C.talents[name]=points end
-- What his idols do to a heal: seconds off the cooldown of Swiftmend, one for each heal over time that he left on that person (real raids: thirteen
-- seconds between two of them at the soonest, twelve with the other idol), a share more for a Regrowth on who bears a Rejuvenation, seconds off
-- Healing Touch, mana for each of them.
local IDOLS={[22398]={kind=5},[22399]={touch=.15},[23004]={refund=25},[272429]={shared=1},[279250]={swiftmend=3}}
local read={[249396]=true}
for id in pairs(IDOLS) do read[id],H.idle[id]=true,true end
H.own(X,"read",read)
DeltaSim.language.follow(function() for id in pairs(IDOLS) do DeltaSimEffectInfo.tips[id]=DeltaSim.texts["relic."..id] end end)
-- His sets: mana once a minute for who casts. Of the Dreamwalker, the mana that a Rejuvenation gives to somebody else (2) and more health (6) are not
-- counted; nor is a chance of more Intellect (Teachings of the Furbolgs).
H.bonuses[185]=X.bonuses[185]
H.bonuses[1667]=X.bonuses[1667]
H.unread[521]={[2]=true,[6]=true}
H.unread[2071]={[2]=true}

-- ---- how he counts his mana. A heal gives so much, for its mana and for its time. Once mana has a price, the best heal is the one that gives the
-- most each second after paying it: at no price the fastest one, at a high price the thriftiest, or nothing at all. Each pace below has its price, the
-- order that follows from it, and the mana that it takes each second. He plays the fastest pace that what he has, and what will still come back,
-- pay for until the end.
-- options: {spell=, family=, heal=, mana=, wait=, time=, rate=, on=}. rate: how many can go each second, when it is not always there, on so many people.
-- first: what lands at once, before the ticks: later in all, so many (count), so far apart (period). An end that comes before the last one takes its
-- share, and all that the last one leaves.
-- The numbers below were found by trying (docs/DRUIDE.md), and none of them is sharp. What would only come back in the last LATE seconds does not
-- count, nor do the last LAST seconds, when a heal no longer has the time to work. He takes his Innervate under LOW of his mana, then gives everything
-- as long as he has more than FLOOD. Two prices are STEP apart; the mana that one of them takes is the mean of WIDE on each side, so that he goes from
-- one pace to the next little by little. While something that gives mana waits for room, he plays HURRY paces faster: it comes back sooner. He waits up
-- to PATIENT for the last tick of somebody's heal rather than cast a lesser one: without it, casts that last a little less than usual miss it, and
-- haste costs him healing.
local LATE,LAST,LOW,FLOOD,STEP,WIDE,HURRY,PATIENT=15,12,.2,.8,1.05,4,6,.3
local function heals(one,remain)
 local fit=floor((remain-one.wait)/(one.period or 1)+1e-6)
 if fit<0 then return 0 elseif not one.count or fit>=one.count then return one.heal end
 return one.first+one.later*fit/one.count
end
local function first(a,b) if a.worth~=b.worth then return a.worth>b.worth end return a.family<b.family end
-- The best rank of each family at this price, the best family first. The list and its names are used again and again in the last seconds of a fight.
local function ordered(options,price,list,best,remain)
 for i=#list,1,-1 do best[list[i].family],list[i]=nil,nil end
 for i=1,#options do
  local one=options[i]
  one.worth=((remain and heals(one,remain) or one.heal)-price*one.mana)/one.time
  local other=best[one.family]
  if one.worth>0 and (not other or one.worth>other.worth) then best[one.family]=one end
 end
 for i=1,#options do local one=options[i];if best[one.family]==one then list[#list+1]=one end end
 table.sort(list,first)
 return list
end
-- Each of them goes as often as it can in that time, the best ones first, as long as some of it is left. Those that find all the time that they want
-- then go in another order: of two that wait, the one that comes back sooner loses more. Gives the mana that they all take each second.
local function shared(order,remain)
 local free,burn=1,0
 for i=1,#order do
  local one=order[i]
  local want=(one.rate and (remain and max(one.rate,one.on/remain) or one.rate) or huge)*one.time
  local part=min(free,want)
  one.worth=part==want and one.worth*sqrt(one.rate/one.on) or free>0 and 0 or one.worth-1e6
  free,burn=free-part,burn+part/one.time*one.mana
 end
 table.sort(order,first)
 return burn
end
function H.paces(options)
 local out,raw,top={},{},0
 for _,one in ipairs(options) do top=max(top,one.heal/max(1,one.mana)) end
 local price=0
 while price<top do
  local order=ordered(options,price,{},{})
  local burn=shared(order)
  out[#out+1],raw[#raw+1]={price=price,order=order},burn
  price=price>0 and price*STEP or .3
 end
 out[#out+1],raw[#raw+1]={price=top,order={}},0
 for i,one in ipairs(out) do
  local sum,n=0,0
  for j=max(1,i-WIDE),i+WIDE do sum,n=sum+(raw[j] or 0),n+1 end
  one.burn=sum/n
 end
 return out
end

function H.fight(c,f,own,k)
 local p=c.profile
 local T,o=p.talents,p.options
 local BEFORE,AFTER,BUSY=D.BEFORE,D.AFTER,D.BUSY
 local now,usable,wear,shed,roll=k.now,k.usable,k.wear,k.shed,k.roll
 local A,rows=C.auras,C.heals
 local people=o.group or 1
 local party=min(5,people) -- Wild Growth and Tranquility stay in one group
 local idol=IDOLS[p.equipment[18]] or {}
 local function wears(id,pieces) return (p.sets[id] or 0)>=pieces end
 local swift=false -- Nature's Swiftness: the next heal takes no time
 local surely={dur=15} -- Revelation: the next heal is critical
 own.sure=function(dur) wear(surely,dur) end
 local function sure() return surely.on and 100 or 0 end
 local function quick() return swift and 0 or 1 end
 local function power() return k.spellPower("nature") end
 local function chance(more) return min(1,max(0,(k.crit()+(more or 0))/100)) end
 local thrift=wears(521,4) and .97 or 1
 local function heal(key,how)
  local one=k.spell(rows[key],how)
  one.cost=one.cost*thrift
  return one
 end

 -- ---- Omen of Clarity: twice a minute for what the cast lasts without haste, an instant a second and a half, once in ten seconds. Wild Growth asks
 -- once for each person (EV-0020). The next heal is free.
 local clear=k.stack(1,A.clearcasting.dur)
 local omenAt=0
 local function clearing() k.raise(clear,1) end
 local function omen(seconds)
  local t=now()
  if roll("omen")<A.omen.ppm/60*seconds and t>=omenAt then omenAt=t+A.omen.icd;k.soon(clearing) end
 end
 own.free=function() return k.count(clear)>0 end
 own.begins=function() if k.count(clear)>0 then k.set(clear,0) end end

 -- ---- what stays on somebody: one Rejuvenation and one Regrowth on each, whatever the rank. A tick reads his healing power as it lands. The one that
 -- ends by itself leaves Bloom: all of his Spirit, that no talent raises.
 local bud=T.bloom and {name="Bloom",r=k.record("Bloom"),critMult=1.5,main={roll="Bloom"}} or nil
 local function trails(name)
  local list={}
  for i=1,people do
   local d={left=0,till=0}
   local drop={critMult=1.5,main={roll=name.." tick "..i}}
   local go=k.pulses(function()
    local one=d.one
    d.left=d.left-1
    drop.name,drop.r=one.name,one.r
    k.wave(drop,one.tick(one.part),one.critStatic)
    if d.left==0 and bud then k.wave(bud,k.spirit(),0) end
   end)
   d.start=function(one) d.one,d.left,d.till=one,one.count,now()+one.count*one.period;go(one.count,one.period) end
   list[i]=d
  end
  return list
 end
 local renewed,regrown=trails("Rejuvenation"),trails("Regrowth")
 local function lasting(kind,list,more,longer,how)
  local out={}
  for j,key in ipairs(C.ranks[kind]) do
   if j==1 and kind=="rejuvenation" and o.bookRejuvenation then key="rejuvenationBook" end
   local one=heal(key,how)
   local dot=one.row.dot
   local mult=one.mult*more
   one.kind,one.list,one.part=kind,list,one.row.part or 1
   one.count,one.period,one.coef=dot.count+(T.naturesSplendor and longer or 0),dot.period,one.coef*one.part
   one.tick=function(part) return (dot.tick+dot.coef*part*power())*mult*k.ticks() end
   one.act=function()
    if one.base then k.send(one) end
    list[one.goal].start(one)
   end
   if idol.kind and one.base then one.scale=function() return one.goal and renewed[one.goal].left>0 and 1+idol.kind/100 or 1 end end
   out[j]=one
  end
  return out
 end
 local rejuvenations,regrowths=lasting("rejuvenation",renewed,1,1,{}),lasting("regrowth",regrown,1+V(T,"genesis")/100,2,{sure=sure,quick=quick})
 local touch
 touch=heal(o.bookHealingTouch and "healingTouchBook" or "healingTouch",{sure=sure,quick=quick,land=wears(521,8) and function(_,critical) if critical then k.gain(.3*touch.raw) end end or nil})
 touch.castTime=touch.castTime-(idol.touch or 0)
 -- Swiftmend: at once, all that the bigger of the two would heal from its first tick to the last, with the whole coefficient whatever the rank. It takes
 -- nothing away.
 local function whole(d) return d.left>0 and d.one.count*d.one.tick(1) or 0 end
 local function carried(i) return max(whole(renewed[i]),whole(regrown[i])) end
 local mend
 if T.swiftmend then
  mend=heal("swiftmend",{worth=1,scale=function() return mend.worth end,act=function()
   local i=mend.goal
   mend.worth=carried(i)
   k.send(mend)
   if idol.shared then mend.clock.at=mend.clock.at-idol.shared*((renewed[i].left>0 and 1 or 0)+(regrown[i].left>0 and 1 or 0)) end
  end})
  mend.cost=mend.raw
  mend.cd=mend.cd-(idol.swiftmend or 0)-(wears(2112,5) and 3 or 0)
 end
 -- Wild Growth: seven heals on each, every one of them smaller than the one before by a seventh of the number of its row. Tranquility: five, all alike.
 -- Here each of them is critical, a little.
 local growths={}
 local flow={critMult=1,main={roll="Wild Growth"}}
 local grown,ripe
 local function each(one,n) local dot=one.row.dot;return party*(dot.tick*(1+n/dot.count)+dot.coef*power())*one.mult*k.ticks()*(1+chance()/2) end
 if T.wildGrowth then
  local pour=k.pulses(function()
   ripe=ripe+1
   flow.name,flow.r=grown.name,grown.r
   k.wave(flow,each(grown,4-ripe),0)
  end)
  for j,key in ipairs(C.ranks.wildGrowth) do
   local one
   one=k.spell(rows[key],{quick=quick,kind="wildGrowth",act=function() grown,ripe=one,0;pour(one.row.dot.count,one.row.dot.period) end})
   growths[j]=one
  end
 end
 local calm
 if people>1 then
  local dot=rows.tranquility.dot
  local rain={name=rows.tranquility.name,critMult=1,main={roll="Tranquility"}}
  calm=heal("tranquility",{channeled=true,act=function(paid) k.start(calm,dot.period,dot.count,function() rain.r=calm.r;k.wave(rain,each(calm,0),0) end,nil,paid>0) end})
  calm.cd=calm.cd*(1+V(T,"improvedTranquility",2)/100)
 end
 -- His own Innervate, unless he gives it.
 local innervate=o.innervate~="gift" and k.spell(C.spells.innervate,{harmful=false,act=function() wear(own.innervate) end}) or nil
 local hurry=T.naturesSwiftness and k.spell({name="Nature's Swiftness",cd=A.naturesSwiftness.cd},{harmful=false,act=function() swift=true end}) or nil

 local aim=1 -- whom the next heal is for
 own.starts=function(one) one.goal=aim end
 own.done=function(one)
  if not one.harmful then return end
  if one.kind=="wildGrowth" then for _=1,party do omen(one.castTime) end else omen(max(1.5,one.castTime)) end
  if idol.refund and one==touch then k.gain(idol.refund) end
  if one.castTime>0 then
   if surely.on and one.sure then shed(surely) end
   swift=false
  end
 end

 -- ---- what each heal gives, costs and takes, on average
 local springs=H.springs(k)
 local plan
 local function count()
  local instant,crit=max(1,k.hasted(1.5)),chance()
  local bloom=bud and k.spirit()*(1+crit/2) or 0
  local options={}
  local function put(family,one,heal,rate,first,later,count,period,on)
   local wait=k.castTime(one)
   local q={family=family,spell=one,heal=heal,mana=one.cost,wait=wait,time=max(instant,wait),rate=rate,first=first,later=later,count=count,period=period,on=on or 1}
   options[#options+1]=q
   return q
  end
  for _,list in ipairs({rejuvenations,regrowths}) do for _,one in ipairs(list) do
   local ticks=one.count*one.tick(one.part)*(1+chance(one.critStatic)/2)
   local now=one.base and k.expect(one) or 0
   put(one.kind,one,now+ticks+bloom,people/(one.period*one.count),now,ticks,one.count,one.period,people)
  end end
  -- The two heals that can go again and again on one person.
  put("again",regrowths[1],k.expect(regrowths[1]))
  put("healingTouch",touch,k.expect(touch))
  if mend then put("swiftmend",mend,max(rejuvenations[1].count*rejuvenations[1].tick(1),regrowths[1].count*regrowths[1].tick(1))*(1+crit/2),1/mend.cd) end
  for _,one in ipairs(growths) do local all=7*each(one,0);put("wildGrowth",one,all,1/(one.cd+k.castTime(one)),0,all,7,1) end
  if calm then local all=5*each(calm,0);put("tranquility",calm,all,1/calm.cd,0,all,5,2).time=10 end
  local paces=H.paces(options)
  -- The mana that comes back each second while he casts, and what an Innervate brings: his Spirit five times, whatever he casts, but not his blessings.
  local spirit,given=min(k.spirit(),50)/4+max(0,k.spirit()-50)/8,0
  local income=p.mp5/5+min(1,p.castingRegen)*spirit
  for name in pairs(p.buffs) do if D.energizes[name] and p.buffs[name] then given=given+DeltaSimProfiles.part(p,name,"mp5",DeltaSimCatalog.buffs[name].mp5 or 0) end end
  return {paces=paces,options=options,income=income,flood=20*((5-min(1,p.castingRegen))*spirit+4*(p.mp5-given)/5),heal=k.expect(touch),lasts=min(600,k.left()/max(1e-6,paces[1].burn-income))}
 end
 -- The mana of what he can still use before the last seconds, each as often as it comes back.
 local waiting -- something that gives mana is ready, and waits for room
 local function coming(t,remain)
  local all=innervate and innervate.clock.at<=t+remain-20 and plan.flood or 0
  waiting=false
  for i=1,#springs do
   local m=springs[i].m
   local wait=max(t,m.at,m.clock and m.clock.at or 0)-t
   if wait<=0 then waiting=true end
   if wait<=remain-LATE then all=all+springs[i].gives*(1+floor((remain-LATE-wait)/max(1,m.cd or 0,m.categoryCd or 0))) end
  end
  return all
 end

 -- ---- the list
 -- When can it start, so that somebody is without it once it lands? The running cast is on its way already.
 local function bare(one,t)
  local land,running,soon=t+k.castTime(one),k.casting(),nil
  for i=1,people do
   local d=one.list[i]
   if not (running and running.kind==one.kind and running.goal==i) then
    if d.left==0 or d.till<=land then aim=i;return t end
    if d.till<=land+PATIENT and (not soon or d.till-land<soon-t) then aim,soon=i,t+d.till-land end
   end
  end
  return soon
 end
 local function mended()
  local most=0
  for i=1,people do local n=carried(i);if n>most then most,aim=n,i end end
  return most>0 and now() or nil
 end
 local pace=1
 local late,named={},{}
 local open={rejuvenation=bare,regrowth=bare,swiftmend=mended}
 own.list=function(mode)
  if mode==BUSY then return end
  if mode~=BEFORE then
   if k.others() then return true end
   if mode==AFTER then return end
  end
  local t,left,full=now(),k.left(),k.full()
  local remain=f.duration-t
  if innervate and left<LOW*full and not own.innervate.on and remain>10 then local at=usable(innervate);if at then return innervate,at end end
  local paces=plan.paces
  local i=1
  if not (mode~=BEFORE and k.count(clear)>0 or own.innervate.on and left>FLOOD*full) then
   local budget=(left+coming(t,remain))/max(1,remain-LAST)+plan.income
   i=pace -- it moves little from one heal to the next
   while paces[i].burn>budget and i<#paces do i=i+1 end
   while i>1 and paces[i-1].burn<=budget do i=i-1 end
   pace=i
   if waiting then i=max(1,i-HURRY) end
  end
  local order=paces[i].order
  if remain<28 then order=ordered(plan.options,paces[i].price,late,named,remain);shared(order,remain) end
  for j=1,#order do
   local one=order[j]
   local spell,asks=one.spell,open[one.family]
   local at=usable(spell)
   aim=1
   local from=not asks and t or asks(spell,t)
   if at and from then
    if spell==touch and hurry and not swift and hurry.clock.at<=t then
     if mode==BEFORE then return end -- once the running cast is over
     return hurry,t
    end
    return spell,max(at,from)
   end
  end
 end
 local beside={}
 c.beside=beside
 own.reset=function()
  swift,omenAt,aim,pace=false,0,1,1
  for i=1,people do renewed[i].left,regrown[i].left=0,0 end
  k.regen()
  plan=plan or count()
  beside.spell,beside.lasts=plan.heal,floor(plan.lasts+.5)
 end
end

H.own(D,"habits",function(b,flag,words)
 local text=DeltaSim.text
 local own=words("innervate",{{nil,text("play.innervate.self")},{"gift",text("play.innervate.gift")}})
 own.spell,own.shared,own.on=29166,true,function(z) return z.options.innervate=="gift" end -- given, the search leaves it alone (DruidCombat.lua)
 return {H.people(words,1238215),own,flag("bookRejuvenation",false,25299,true),flag("bookHealingTouch",false,25297,true)}
end)
local icons={["Healing Touch"]=9889,Rejuvenation=9841,["Rejuvenation (R8)"]=9839,["Rejuvenation (R1)"]=774,Regrowth=9858,["Regrowth (R6)"]=9750,["Regrowth (R1)"]=8936,["Wild Growth"]=1238215,["Wild Growth (R2)"]=1238214,
 ["Wild Growth (R1)"]=408120,Swiftmend=18562,Tranquility=9863,Bloom=1328621,Innervate=29166,["Nature's Swiftness"]=17116}
local learned={Rejuvenation="bookRejuvenation",["Healing Touch"]="bookHealingTouch"}
H.own(D,"books",{bookRejuvenation=25299,bookHealingTouch=25297})
H.own(D,"icon",function(name,b) return learned[name] and b.options[learned[name]] and D.books[learned[name]] or icons[name] end)
-- A point of Spirit heals him twice as much as a point of healing in three minutes: more than what every healer shares says of it.
local priority=D.priority
H.own(D,"priority",function(v)
 local st=v.info.stats or {}
 return priority(v)+.6*(st.int or 0)+1.3*(st.spi or 0)+1.1*(st.mp5 or 0)+(IDOLS[v.id] and 30 or 0)
end)
H.own(D,"fight",H.fight)
H.own(D,"finish",function(p) H.settle(p) end)
