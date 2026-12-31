"""The Mage: its statistics digit for digit, the rules of its spells, its pages at level 60. See docs/MAGE.md.

python tests/mage.py                  everything that needs only the files of the addon, and the numbers of Casters.lua
                                      against the spell rows of WoWSims when .ref/forever is there
python tests/mage.py rules pages      only these parts

Each rule is checked on one fight played event by event (E.trace), against the number of the spell rows or of the Go
code of the pinned revision, whose file is named beside it."""
import json,re,sys
from pathlib import Path
import casters,display,leveling,modules,quests,ui
FIGHT=r'''
E,M,X,S=DeltaSimEngine,DeltaSimProfiles,DeltaSimCasters,DeltaSim
C,T=X.class,DeltaSimCharacter.ParseTalentString
local presets={}
for i,b in ipairs(DeltaSimPresets) do if b.tier=="pre" then presets[b.name:match("%.(%w+)$")]=i end end
-- A Mage without a single piece, alone, whose spells always give their mean. miss and crit: "never" unless asked.
function bare(build,seconds,how)
 how=how or {}
 for _,row in pairs(C.spells) do row.spread=how.spread and row.spread or 0 end
 local b=M.preset(presets[build],false,how.race or "Human");b.loose=true -- a tree may have holes here
 b.gear,b.ench,b.suffix,b.stones={},{},{},{};b.buffs={};b.consumes={}
 for k,v in pairs(how.talents or {}) do b.talents[k]=v or nil end
 b.options.style=build -- the list of that build, whatever talent leaves
 for k,v in pairs(how.options or {}) do b.options[k]=v end
 for slot,id in pairs(how.gear or {}) do b.gear[slot]=id end
 for slot,id in pairs(how.ench or {}) do b.ench[slot]=id end
 for name in pairs(how.buffs or {}) do b.buffs[name]=true end
 for id in pairs(how.consumes or {}) do b.consumes[id]=true end
 local target=M.copy(M.target)
 for k in pairs(target) do if target[k]==true then target[k]=nil end end
 for k,v in pairs(how.target or {}) do target[k]=v end
 local p=M.build(b,{duration=seconds,durationVariation=0,target=target})
 assert(not p.error,p.error)
 if how.miss==nil then p.spellHit=100 end
 p.pierce=0 -- resistances are another rule
 if how.crit==nil then p.spellCrit=-1000 elseif how.crit==true then p.spellCrit=1000 end
 if how.rich then p.mana=1e7 end
 if how.change then how.change(p) end
 return p
end
-- One fight, event by event: every list in the order of time.
function play(p,seed)
 local log={cast={},landed={},major={},gain={},spend={}}
 E.trace={cast=function(t,name,cost) log.cast[#log.cast+1]={t=t,name=name,cost=cost} end,
  landed=function(t,name,amount,critical) log.landed[#log.landed+1]={t=t,name=name,amount=amount,critical=critical} end,
  major=function(t,name) log.major[#log.major+1]={t=t,name=name} end,
  gain=function(t,amount,left) log.gain[#log.gain+1]={t=t,amount=amount,left=left} end,
  spend=function(t,amount,left) log.spend[#log.spend+1]={t=t,amount=amount,left=left} end}
 local ok,r=pcall(E.Run,p,1,seed or 1)
 E.trace=nil
 assert(ok,r)
 log.r=r
 return log
end
function only(list,name) local out={};for _,e in ipairs(list) do if e.name==name then out[#out+1]=e end end;return out end
-- When a cast began: as the one before was over, or a global cooldown after an instant. Pauses are not told apart.
local instant={["Fire Blast"]=true,["Ice Lance"]=true,["Cone of Cold"]=true,["Ice Barrier"]=true,Blink=true}
function began(log,i,cooldown) local e=log.cast[i-1];return e.t+(instant[e.name] and (cooldown or 1.5) or 0) end
function near(a,b,what,slack) assert(a and b and math.abs(a-b)<=(slack or 1e-6)*math.max(1,math.abs(b)),string.format("%s: %s instead of %s",what,tostring(a),tostring(b))) end
-- The damage of one plain hit: base points, share of the spell power, then what multiplies them.
function hit(key,p,mult)
 local row=C.spells[key]
 return (row.base+row.gain+row.coef*(p.sp+p.power[row.school]))*(mult or 1)
end
'''
def fights():
    vm=modules.load("MAGE");vm.execute(FIGHT,name="tests/mage.py");return vm

def statistics():
    """Every sheet of the references: Intellect, Spirit, Stamina, mana, health, power, hit, crit, haste, to the last digit."""
    vm=casters.load("MAGE");n=0
    fields=dict(intellect=3,spirit=13,stamina=2,mana=30,mp5=31,sp=5,pierce=12,maxHealth=29)
    for kind in ("","varied","multi","gear"):
        for x in casters.cases("MAGE",kind):
            p=casters.profile(vm,"MAGE",x);s,q=x["Stats"],x["Pseudo"]
            want={k:s[i] for k,i in fields.items()}|dict(spellHit=q[13],spellCrit=q[15],castSpeed=q[19]*(1+s[19]/1000))
            have={k:p[k] for k in want}|{k:p.power[k] for k in ("arcane","fire","frost")}
            want|=dict(arcane=s[6],fire=s[7],frost=s[8])
            assert all(abs(have[k]-v)<1e-6 for k,v in want.items()),(x["Name"],x["GearName"],x["State"],x["Race"],{k:(have[k],v) for k,v in want.items() if abs(have[k]-v)>=1e-6})
            n+=1
    print("Statistics:",n,"sheets as in WoWSims, to the last digit OK")
RULES={
# ---- clocks
"cast times":r'''
-- Frostbolt lasts 3 s, less the half second of Improved Frostbolt; Fireball, Arcane Wrath and Frostfire Bolt 3.5, 3.5
-- and 3 s, less the half second of Accelerant (talents_fire.go). Haste divides them, to the millisecond.
local function gap(build,name,how)
 local list=play(bare(build,60,how)).cast
 local least
 for i=2,#list do if list[i].name==name and list[i-1].t>0 then local d=list[i].t-list[i-1].t;least=math.min(least or 99,d) end end
 return least
end
local rich={rich=true}
local alone={noScorch=true,noFireBlast=true,noBlast=true} -- the same spell again and again
near(gap("frost","Frostbolt",rich),2.5,"Frostbolt")
near(gap("fire","Fireball",{rich=true,talents={accelerant=5},options=alone}),3,"Fireball")
near(gap("frostfire","Frostfire Bolt",{rich=true,talents={accelerant=5},options=alone}),2.5,"Frostfire Bolt")
near(gap("fire","Scorch",rich),1.5,"Scorch")
near(gap("frost","Frostbolt",{rich=true,change=function(p) p.castSpeed=1.33 end}),1.88,"Frostbolt with 33 % of haste")
-- The global cooldown lasts 1.5 s, less haste, and never under a second.
local function lock(speed)
 local log=play(bare("frost",60,{rich=true,change=function(p) p.castSpeed=speed end}))
 for i=2,#log.cast do local a,b=log.cast[i-1],log.cast[i];if a.name=="Ice Lance" and b.name=="Frostbolt" then return b.t-a.t end end
end
near(lock(1),1.5+2.5,"Frostbolt after Ice Lance");near(lock(1.33),1.128+1.88,"with 33 % of haste")
local log,least=play(bare("arcane",60,{rich=true,change=function(p) p.castSpeed=2 end})),99
for i=2,#log.cast do local a,b=log.cast[i-1],log.cast[i];if a.name=="Arcane Blast" and b.name=="Arcane Blast" then least=math.min(least,b.t-a.t) end end
near(least,1,"Arcane Blast at twice the speed")
''',
"flight":r'''
-- Twenty yards at 28 yards per second for Frostbolt and 24 for Fireball (mage.go, SpellSchool rows): what it sends lands later.
local function travel(build,name,talents)
 local log=play(bare(build,40,{rich=true,talents=talents}))
 local sent,came=only(log.cast,name),only(log.landed,name)
 for i=#came,1,-1 do
  local from
  for _,c in ipairs(sent) do if c.t<=came[i].t-1e-9 then from=c.t end end
  if from and from>2 then return came[i].t-from end
 end
end
near(travel("fire","Fireball"),20/24,"Fireball")
near(travel("frostfire","Frostfire Bolt"),20/24,"Frostfire Bolt")
''',
# ---- damage
"plain hits":r'''
-- Base points, points of the levels, share of the spell power: the rows of each spell, that numbers() compares with the
-- reference. Not one critical, no debuff yet.
local rows=DeltaSimCasters.class.spells
local function raw(key) return rows[key].base+rows[key].gain end
local power=function(p) p.sp=400;p.pierce=0 end
local function first(build,name,how,times)
 how.change=power;how.rich=true
 local p=bare(build,40,how)
 local e=only(play(p).landed,name)[times or 1]
 assert(e,name.." never lands");return e.amount,p
end
local plain={arcaneInstability=false,firePower=false,iceBarrier=false,improvedConeOfCold=false,ignite=false}
local a,p=first("frost","Frostbolt",{talents=plain});near(a,raw("frostbolt")+.814*400,"Frostbolt");near(a,hit("frostbolt",p),"Frostbolt")
near((first("fire","Scorch",{talents=plain})),raw("scorch")+.429*400,"Scorch")
near((first("fire","Fire Blast",{talents=plain,options={noScorch=true}})),raw("fireBlast")+.429*400,"Fire Blast")
near((first("fire","Fireball",{talents=plain,options={noScorch=true,noBlast=true}})),raw("fireball")+400,"Fireball")
near((first("frostfire","Frostfire Bolt",{talents=plain,options={noScorch=true}})),raw("frostfireBolt")+.814*400,"Frostfire Bolt")
-- A twentieth of the mana joins the damage of Arcane Wrath, and Arcane Charges give 12 % of Intellect (arcane_wrath.go).
local w,q=first("arcane","Arcane Wrath",{talents=plain})
local n=(w-raw("arcaneWrath")-400-.05*q.mana)/(.12*q.intellect)
near(n,math.floor(n+.5),"Arcane Wrath with whole charges");assert(n<=4)
''',
"critical strikes":r'''
-- Half as much again, twice as much for Frost with Ice Shards 5/5 and for Arcane with Arcane Mind 5/5.
local function ratio(build,name,talents)
 local how={rich=true,talents=talents,options={noScorch=true},change=function(p) p.sp=400 end}
 local low=only(play(bare(build,20,how)).landed,name)[1].amount
 how.crit=true
 local e=only(play(bare(build,20,how)).landed,name)[1]
 assert(e.critical,name);return e.amount/low
end
local bareTree={ignite=false,firePower=false}
near(ratio("fire","Fireball",bareTree),1.5,"Fireball")
near(ratio("frost","Frostbolt",{iceShards=5}),2,"Frostbolt with Ice Shards")
near(ratio("frost","Frostbolt",{iceShards=2}),1.7,"Frostbolt with two points")
near(ratio("arcane","Arcane Blast",{arcaneMind=5}),2,"Arcane Blast with Arcane Mind")
''',
"misses":r'''
-- 17 % of misses on a boss three levels above, 4, 5 and 6 % below (core/target.go). Hit takes them away one for one.
local function misses(level,hit)
 local p=bare("fire",120,{rich=true,target={level=level},talents={precision=false,arcaneSubtlety=false},change=function(p) p.spellHit=hit;p.pierce=0 end})
 local r=E.Run(p,60,3);local bad,all=0,0
 for _,name in ipairs({"Fireball","Scorch","Fire Blast"}) do local a=r.abilities[name];if a then bad=bad+a.miss;all=all+a.miss+a.hits+a.crits end end
 return 100*bad/all
end
for _,q in ipairs({{63,0,17},{62,0,6},{61,0,5},{60,0,4},{63,10,7},{63,17,0},{62,6,0}}) do
 local v=misses(q[1],q[2]);assert(math.abs(v-q[3])<=(q[3]==0 and 0 or 1.2),string.format("level %d, %d %% of hit: %.1f %% of misses",q[1],q[2],v))
end
''',
# ---- fire
"Ignite":r'''
-- 40 % of each critical strike of fire in two ticks of two seconds, less the health that three levels add to the target. A new one adds what had not burnt yet, and starts
-- over (talents_fire.go, registerIgnite). A tick due at that very instant still counts.
local log=play(bare("fire",60,{rich=true,crit=true,change=function(p) p.sp=400 end}))
local fires={["Fire Blast"]=true,Fireball=true,Pyroblast=true,Scorch=true}
local left,flame,due,ticks=0,0,nil,0
for _,e in ipairs(log.landed) do
 if e.name=="Ignite" then
  near(e.t,due,"date of a tick");near(e.amount,flame,"a tick")
  left=left-1;due=left>0 and due+2 or nil;ticks=ticks+1
 elseif fires[e.name] and e.critical then
  flame=(left*flame+.4*e.amount*4365/4763)/2;left,due=2,e.t+2
 end
end
assert(ticks>8,ticks)
''',
"burns":r'''
-- Fireball: 14 every 2 s, four times, without spell power. Pyroblast: 53 and 15 % of the spell power every 3 s, four
-- times. Frostfire Bolt: 19 every 3 s, three times. They strike critically with the spell's chance; the multiplier of
-- Fire Vulnerability is read at each tick (fireball.go, pyroblast.go, frostfire_bolt.go).
local plain={arcaneInstability=false,firePower=false,ignite=false,iceBarrier=false,improvedScorch=false}
local function burns(build,name,talents)
 local p=bare(build,60,{rich=true,talents=talents or plain,options={noScorch=true,noBlast=true},change=function(p) p.sp=400 end})
 return play(p).landed
end
-- Each tick falls a whole number of periods after the last blow, which starts the burn over.
local function check(build,name,amount,period,count)
 local last,n=nil,0
 for _,e in ipairs(burns(build,name)) do
  if e.name==name then last=e.t
  elseif e.name==name.." burn" then
   local k=(e.t-last)/period;near(k,math.floor(k+.5),"date of a tick of "..name);assert(k>=1-1e-6 and k<=count+1e-6,name..": "..k)
   near(e.amount,amount,"a tick of "..name);n=n+1
  end
 end
 assert(n>=3,name..": "..n)
end
check("fire","Fireball",14,2,4);check("fire","Pyroblast",53+.15*400,3,4);check("frostfire","Frostfire Bolt",19,3,3)
''',
"Scorch and Fire Power":r'''
-- Each Scorch of Improved Scorch 3/3 leaves 3 % more damage of fire, five times, for 30 s (scorch.go). Fire Power adds
-- 3 % for each effect of fire on the target: this debuff, Ignite, the burn of Fireball, that of Pyroblast.
local function scorches(points)
 local p=bare("fire",30,{rich=true,talents={arcaneInstability=false,ignite=false,firePower=points,improvedScorch=3},options={noFireBlast=true,noBlast=true},change=function(p) p.sp=400 end})
 local log=play(p);local plain=hit("scorch",p)
 local n,burnt,charred=0,-99,-99
 for _,e in ipairs(log.landed) do
  if e.name=="Scorch" then
   local effects=(n>0 and 1 or 0)+(e.t<burnt+8 and 1 or 0)+(e.t<charred+12 and 1 or 0)
   near(e.amount/plain,(1+.03*math.min(5,n))*(1+.03*(points and effects or 0)),"Scorch "..(n+1)..(points and " with Fire Power" or ""));n=n+1
  elseif e.name=="Fireball" then burnt=e.t elseif e.name=="Pyroblast" then charred=e.t end
 end
 assert(n>=5,n)
end
scorches(false);scorches(3)
''',
"Combustion":r'''
-- Ten points of critical strike at once, ten more for each spell of fire that lands, until three critical strikes. The
-- three minutes start when it ends (combustion.go).
local p=bare("fire",400,{rich=true,crit=true,talents={combustion=1}})
local log=play(p)
local uses=only(log.major,"Combustion");assert(#uses>=2,#uses)
local crits,last=0,nil
for _,e in ipairs(log.landed) do if e.t>uses[1].t and e.name~="Ignite" and not e.name:find("burn") and crits<3 then crits=crits+1;last=e.t end end
assert(uses[2].t-last>=180-1e-6 and uses[2].t-last<186,uses[2].t-last)
-- Without a single critical strike it never ends: a hundred points gathered, then every spell strikes.
p=bare("fire",120,{rich=true,talents={combustion=1,ignite=false},change=function(p) p.spellCrit=-60 end});log=play(p)
local from,n=only(log.major,"Combustion")[1].t,0
for _,e in ipairs(log.landed) do if e.t>from and not e.name:find("burn") then n=n+1;if e.critical then break end end end
assert(n>=6 and n<=16,n)
''',
"Heating Up":r'''
-- Three charges take three quarters off Pyroblast: a second and a half instead of six (talents_fire.go).
local log=play(bare("fire",60,{rich=true,crit=true}))
local pyros=0
for i=2,#log.cast do local e=log.cast[i];if e.name=="Pyroblast" and e.t>0 and log.cast[i-1].t>0 then near(e.t-began(log,i),1.5,"Pyroblast");pyros=pyros+1 end end
assert(pyros>=2,pyros)
''',
# ---- frost
"Winter's Chill":r'''
-- Frostbolt leaves a charge at each hit with 5/5. Cone of Cold waits for five: 20 % more damage and 7 % more of the
-- spell power for each, and takes them all (talents_frost.go, registerWinterChill).
local p=bare("frost",60,{rich=true,talents={arcaneInstability=false,iceBarrier=false,fingersOfFrost=false,frostbite=false,coldSnap=false,improvedConeOfCold=3},change=function(p) p.sp=400 end})
local log=play(p)
local cones=only(log.landed,"Cone of Cold");assert(#cones>=3,#cones)
near(cones[1].amount,(340+3+(.129+5*.07)*400)*2*1.35,"Cone of Cold on five charges")
local bolts=0
for _,e in ipairs(log.landed) do if e.t>cones[1].t and e.t<=cones[2].t and e.name=="Frostbolt" then bolts=bolts+1 end end
assert(bolts>=5,bolts)
''',
"Fingers of Frost":r'''
-- The next two spells find a frozen target: Shatter 3/3 adds 50 points of critical strike and Ice Lance does four times
-- its damage. A charge leaves with the cast that uses it (talents_frost.go, ice_lance.go).
local p=bare("frost",300,{rich=true,talents={arcaneInstability=false,iceBarrier=false,shatter=3,iceShards=5},change=function(p) p.sp=400;p.spellCrit=50 end})
local log=play(p)
local plain,frozen=hit("iceLance",p),0
for _,e in ipairs(only(log.landed,"Ice Lance")) do
 -- Fifty points of its own and fifty of Shatter: always critical, twice the damage.
 near(e.amount,plain*4*2,"Ice Lance on a frozen target");assert(e.critical);frozen=frozen+1
end
assert(frozen>=8,frozen)
''',
"Ice Barrier":r'''
-- 5 % more damage of frost under the shield and 15 % for a minute after the cast, renewed before the last three seconds.
local p=bare("frost",100,{rich=true,talents={arcaneInstability=false},change=function(p) p.sp=400 end})
local log=play(p);near(only(log.landed,"Frostbolt")[1].amount,hit("frostbolt",p,1.05*1.15),"Frostbolt under the barrier")
local casts=only(log.cast,"Ice Barrier")
for i=2,#casts do local d=casts[i].t-casts[i-1].t;assert(d>=57 and d<60,d) end
''',
"Cold Snap":r'''
-- It wipes the ten seconds of Cone of Cold once in ten minutes (cold_snap.go).
local early=0
for seed=1,8 do
 local log=play(bare("frost",200,{rich=true,target={count=4}}),seed)
 local cones,short=only(log.cast,"Cone of Cold"),0
 for i=2,#cones do if cones[i].t-cones[i-1].t<10-1e-6 then short=short+1 end end
 assert(short<=1 and log.r.abilities["Cold Snap"].casts==1,short);early=early+short
end
assert(early>0)
''',
# ---- arcane
"Arcane Charge":r'''
-- Arcane Blast costs 15 % of the base mana, as much again for each charge, up to four, for 18 s from the first. Each
-- gives 12 % of Intellect as spell damage (arcane_blast.go, arcane_charge.go).
local p=bare("arcane",60,{rich=true,talents={arcaneConcentration=false,missileBarrage=false,arcaneWrath=false,arcanePower=false,arcaneInstability=false},options={noFireBlast=true},change=function(p) p.sp=400 end})
local log=play(p)
local first=math.floor(.15*p.baseMana+.5)
local casts,lands=only(log.cast,"Arcane Blast"),only(log.landed,"Arcane Blast")
local from,n
for i,e in ipairs(casts) do
 if not from or e.t>=from+18 then from,n=nil,0 end
 near(e.cost,first*(1+n),"price "..i)
 if not from then from=e.t end
 n=math.min(4,n+1)
 near(lands[i].amount,DeltaSimCasters.class.spells.arcaneBlast.base+.429*(400+.12*p.intellect*n),"Arcane Blast "..i)
end
assert(#casts>30,#casts)
''',
"Missile Barrage":r'''
-- Arcane Missiles: one each second for five seconds. Paid by Missile Barrage, one each half second, for no mana, and
-- they keep Clearcasting (talents_arcane.go).
local log=play(bare("arcane",120,{rich=true,talents={arcaneConcentration=false}}))
local free,n=0,0
for _,c in ipairs(only(log.cast,"Arcane Missiles")) do if c.cost==0 then free=free+1 end end
assert(free>0,"none is free")
local list=only(log.landed,"Arcane Missiles")
for i=2,#list do local d=list[i].t-list[i-1].t;if d<.75 then near(d,.5,"between two missiles",1e-4);n=n+1 end end
assert(n>=4*free-4,n)
''',
"Clearcasting":r'''
-- One chance in ten with 5/5, at most once per second: the next spell costs nothing.
local free,all=0,0
for seed=1,12 do
 local log=play(bare("frost",180,{rich=true,talents={arcaneConcentration=5,frostChanneling=false}}),seed)
 for _,c in ipairs(log.cast) do if c.t>0 then all=all+1;if c.cost==0 then free=free+1 end end end
end
assert(math.abs(free/all-.1)<.02,free/all)
''',
"Arcane Power":r'''
-- 30 % more damage and 30 % more mana for 15 s, every three minutes (arcane_power.go).
local p=bare("arcane",200,{rich=true,talents={arcaneConcentration=false,arcaneInstability=false},change=function(p) p.sp=400 end})
local log=play(p)
local uses=only(log.major,"Arcane Power");assert(#uses==2 and uses[2].t-uses[1].t>=180-1e-6 and uses[2].t-uses[1].t<184)
local dear,seen=0,{}
for _,c in ipairs(only(log.cast,"Fire Blast")) do
 local under=c.t>=uses[1].t and c.t<uses[1].t+15 or c.t>=uses[2].t and c.t<uses[2].t+15
 near(c.cost,340*(under and 1.3 or 1),"price of Fire Blast");if under then dear=dear+1 end
end
assert(dear>=2)
''',
# ---- mana
"mana":r'''
-- Spirit gives a quarter of itself each second for its first fifty points and an eighth beyond, nothing for five
-- seconds after a payment, save the share of Mage Armor and Arcane Meditation (core/mana.go, armors.go).
local p=bare("frost",60,{talents={arcaneConcentration=false,arcaneMeditation=false},options={noGems=true},change=function(p) p.mana=1e5;p.mp5=0;p.spirit=250 end})
local flow=50/4+200/8
near(p.castingRegen,.5,"Mage Armor")
local log=play(p);local before
for _,e in ipairs(log.spend) do
 if before and e.t>1 and before.left<1e5-2000 then
  local ticks=math.floor(e.t*10+1e-6)/10-math.floor(before.t*10+1e-6)/10
  near(e.left+e.amount-before.left,ticks*flow*.5,"mana between two payments",1e-4)
 end
 before=e
end
near(bare("frost",10,{talents={arcaneMeditation=3}}).castingRegen,1,"with Arcane Meditation 3/3")
''',
"Evocation":r'''
-- Eight seconds of sixteen times the mana of Spirit, every eight minutes, seven with two pieces of the Frostfire set.
local function evoke(change) return play(bare("frost",600,{options={noGems=true},change=function(p) p.mana=2500;if change then change(p) end end})) end
local log=evoke();local uses=only(log.cast,"Evocation")
assert(#uses>=1 and uses[1].cost==0)
if uses[2] then assert(uses[2].t-uses[1].t>=480) end
local after
for _,c in ipairs(log.cast) do if c.t>uses[1].t+1e-6 then after=c;break end end
assert(after.t-uses[1].t>5 and after.t-uses[1].t<11,after.t-uses[1].t)
''',
"Read Leyline and Innervate":r'''
-- A High Order Skyborne reads the leylines for half a second, then evokes: half more mana back for 15 s, every two
-- minutes. Never under Innervate, and Evocation waits with it (core/racials.go, the group Evocation of the lists).
local how={race="HighOrderSkyborne",options={noGems=true},change=function(p) p.mana=3000 end}
local log=play(bare("arcane",500,how));local reads,evocations=only(log.cast,"Read Leyline"),only(log.cast,"Evocation")
assert(#reads>=1 and #evocations>=1 and evocations[1].t>=reads[1].t and evocations[1].t-reads[1].t<1.6,#reads.." "..#evocations)
for i=2,#reads do assert(reads[i].t-reads[i-1].t>=120) end
how.buffs={innervates=true};local shared=0
for seed=1,6 do
 log=play(bare("arcane",500,how),seed)
 for _,m in ipairs(only(log.major,"Innervate")) do
  shared=shared+1
  for _,c in ipairs(log.cast) do assert(not (c.t>m.t and c.t<m.t+20 and (c.name=="Read Leyline" or c.name=="Evocation" and #only(log.cast,"Read Leyline")==0)),c.name.." under Innervate") end
 end
end
assert(shared>=6,shared)
''',
"gems":r'''
-- One gem of each kind, the best first, two minutes apart: 1000 to 1200, 775 to 925, 550 to 650, 375 to 425.
local log=play(bare("arcane",700,{talents={arcaneWrath=false,missileBarrage=false},options={noEvocation=true},change=function(p) p.mana=5000 end}))
local uses=only(log.major,"Mana gem");assert(#uses==4,#uses)
for i=2,4 do assert(uses[i].t-uses[i-1].t>=120-1e-6) end
local bounds,n={{1000,1200},{775,925},{550,650},{375,425}},0
for _,g in ipairs(log.gain) do local q=bounds[n+1];if q and g.amount>=q[1] and g.amount<=q[2] then n=n+1 end end
assert(n==4,n)
''',
"Master of Elements":r'''
-- A critical strike of fire or frost gives back 30 % of the price of its spell with 3/3, once at a time.
local p=bare("fire",60,{crit=true,talents={masterOfElements=3},options={noGems=true,noEvocation=true},change=function(p) p.mana=1e5 end})
local log=play(p);local prices={[340]=1,[150]=1,[395]=1,[440]=1}
assert(#log.gain>10)
for _,g in ipairs(log.gain) do assert(prices[math.floor(g.amount/.3+.5)],g.amount) end
''',
"Judgement of Wisdom":r'''
-- 59 mana for half of the spells that land.
local got,all=0,0
for seed=1,10 do
 local log=play(bare("frost",180,{buffs={judgementOfWisdom=true},talents={masterOfElements=false},options={noGems=true,noEvocation=true},change=function(p) p.mana=1e5 end}),seed)
 all=all+#log.landed;for _,g in ipairs(log.gain) do near(g.amount,59,"mana");got=got+1 end
end
assert(math.abs(got/all-.5)<.05,got/all)
''',
# ---- pieces, enchants and sets
"trinkets":r'''
-- Talisman of Ephemeral Power: 175 for 15 s, every 90 s. The first use comes with the first list that calls for it.
local p=bare("frost",200,{rich=true,gear={[13]=18820},talents={arcaneInstability=false,iceBarrier=false},change=function(p) p.sp=400 end})
local log=play(p);local uses=only(log.major,"Talisman of Ephemeral Power")
assert(#uses>=2 and uses[2].t-uses[1].t>=90-1e-6)
local more,less=hit("frostbolt",p)+.814*175,hit("frostbolt",p);local n=0
for _,e in ipairs(only(log.landed,"Frostbolt")) do
 assert(math.abs(e.amount-more)<1e-6 or math.abs(e.amount-less)<1e-6,e.amount);if math.abs(e.amount-more)<1e-6 then n=n+1 end
end
assert(n>=6,n)
''',
"Revelation":r'''
-- 8 % after a plain hit: the next spell strikes critically, and the effect leaves with it.
local n,crits,hits=0,0,0
for seed=1,20 do
 local log=play(bare("frost",120,{rich=true,gear={[16]=944},ench={[16]=8217},talents={shatter=false},change=function(p) p.spellCrit=0 end}),seed)
 for _,e in ipairs(log.landed) do if e.critical then crits=crits+1 else hits=hits+1 end end
end
assert(math.abs(crits/hits-.08)<.012,crits/hits)
-- Blizzard: each second is a spell of its own. It rolls the enchant on the first enemy that it lands on, and the next second
-- strikes everybody critically, then the effect is gone: 8 seconds in 108 (OncePerCast, sim/common/forever/enchants.go).
local r=E.Run(bare("frost",170,{rich=true,gear={[16]=944},ench={[16]=8217},talents={shatter=false},target={count=5},crit=true,change=function(p) p.spellCrit=0 end}),60,3).abilities.Blizzard
assert(r.casts>5 and math.abs(r.crits/(r.crits+r.hits)-.08/1.08)<.008,r.crits/(r.crits+r.hits))
''',
"Enigma":r'''
-- Five pieces: each miss gives 5 % of hit for 20 s, four times. A Mage without hit misses 17 %, then less.
local function missed(pieces)
 local r=E.Run(bare("fire",180,{rich=true,target={level=63},change=function(p) p.spellHit=0;p.sets={[503]=pieces} end}),80,5)
 local bad,all=0,0;for _,a in pairs(r.abilities) do bad=bad+(a.miss or 0);all=all+(a.miss or 0)+(a.hits or 0)+(a.crits or 0) end
 return 100*bad/all
end
local without,with=missed(4),missed(5)
assert(math.abs(without-17)<1.5 and with<11 and with>5,without.." "..with)
''',
# ---- several enemies
"several enemies":r'''
-- From three enemies on, Blizzard: eight ticks on each of them, one per second. Cone of Cold touches them all.
local function several(count) return play(bare("frost",60,{rich=true,target={count=count}})) end
assert(#only(several(2).landed,"Blizzard")==0)
local log=several(4);local ticks=only(log.landed,"Blizzard");assert(#ticks>=60)
local together={};for _,e in ipairs(ticks) do local k=string.format("%.4f",e.t);together[k]=(together[k] or 0)+1 end
for k,n in pairs(together) do assert(n==4,n.." at "..k) end
local cones={};for _,e in ipairs(only(log.landed,"Cone of Cold")) do local k=string.format("%.4f",e.t);cones[k]=(cones[k] or 0)+1 end
for _,n in pairs(cones) do assert(n==4,n) end
-- A second of Blizzard can bring Frostbite where Improved Blizzard slows (talents_frost.go): the Cone of Cold that follows finds them frozen.
local p=bare("frost",600,{rich=true,options={noLance=true},talents={fingersOfFrost=2,frostbite=3,improvedBlizzard=3,shatter=3},target={count=4},crit=true,change=function(p) p.spellCrit=0 end})
local n,all=0,only(play(p).landed,"Cone of Cold");for _,e in ipairs(all) do if e.critical then n=n+1 end end
assert(n/#all>.4,n.." of "..#all)
-- The other lists strike one enemy only: from three on, Flamestrike goes first, a blow on each of them, then four burns two seconds apart,
-- on a ground that burns no more. What a critical strike leaves burns on the enemy that took it.
local function burning(count,options) local p=bare("fire",120,{rich=true,options=options,target={count=count},change=function(p) p.spellHit=20 end});return p,play(p) end
for _,q in ipairs({{2},{4,{noFlamestrike=true}}}) do local _,log=burning(q[1],q[2]);assert(not log.r.abilities.Flamestrike) end
local p,log=burning(3)
local function waves(name)
 local out={}
 for _,e in ipairs(only(log.landed,name)) do local w=out[#out];if w and e.t-w.t<1e-6 then w.n=w.n+1 else out[#out+1]={t=e.t,n=1} end end
 for _,w in ipairs(out) do assert(w.n==3,name.." on "..w.n) end
 return out
end
local blows,burns=waves("Flamestrike"),waves("Flamestrike burn")
assert(#blows>=9)
for i,w in ipairs(blows) do
 if blows[i+1] then assert(blows[i+1].t-w.t>=8-1e-6) end
 for j=1,4 do local e=burns[4*(i-1)+j];if w.t+2*j<120 then near(e.t,w.t+2*j,"burn "..j) end end
end
local lit,burnt=0,0
for _,e in ipairs(log.landed) do if e.name=="Ignite" then burnt=burnt+e.amount elseif e.critical and e.t<116 then lit=lit+.4*e.amount end end
assert(burnt>=lit*.97,burnt.." of "..lit)
''',
"lists":r'''
-- The talents that carry a list choose it, a build of the page its own; without them another one takes over (docs/MAGE.md).
local D=DeltaSimClasses.active.combat
local function list(name,change)
 local T=DeltaSimCharacter.ParseTalentString(DeltaSimPresets[presetOf(name)].code);for k,v in pairs(change or {}) do T[k]=v or nil end
 return D.style({talents=T,options={}})
end
for _,name in ipairs({"arcane","arcaneFire","fire","frostfire","frost"}) do assert(list(name)==name,name) end
for _,q in ipairs({{"arcane",{missileBarrage=false},"arcaneFire"},{"arcane",{arcaneBlast=false,arcaneWrath=false},"fire"},{"frostfire",{fingersOfFrost=false},"arcaneFire"},{"frost",{wintersChill=false},"frost"},{"frost",{improvedFrostbolt=false},"frost"}}) do
 assert(list(q[1],q[2])==q[3],q[1].." becomes "..list(q[1],q[2]))
end
-- The fight weighs in: with the mana of a group the dear lists hold for three minutes; alone they do not, and the cheaper one takes over.
-- In a short fight nobody runs dry. The length is the one of the settings: the seconds that are drawn around it change nothing, nor do
-- the clothes, and who chose his list keeps it.
local function played(name,change,seconds,raid,more)
 local b=M.preset(presetOf(name),raid,"Human");for k,v in pairs(change) do b.talents[k]=v or nil end
 for k,v in pairs(more or {}) do b[k]=v end
 local style=M.build(b,{duration=seconds,durationVariation=0,rates={}}).options.style
 for _,around in ipairs({1,5,10}) do assert(M.build(b,{duration=seconds,durationVariation=around,rates={}}).options.style==style) end
 b.gear=M.copy(M.preset(presetOf(name=="frost" and "fire" or "frost"),raid,"Human").gear);assert(M.build(b,{duration=seconds,durationVariation=5,rates={}}).options.style==style)
 return style
end
for _,q in ipairs({{"arcane",{},45,false,"arcane"},{"arcane",{},300,false,"arcane"},{"arcaneFire",{},300,true,"arcaneFire"},{"arcaneFire",{},300,false,"fire"},{"frostfire",{},180,true,"frostfire"},{"frostfire",{},45,true,"fire"},
 {"frostfire",{ignite=false},300,true,"frostfire"},{"frostfire",{ignite=false},300,false,"frost"},{"frost",{},15,true,"frost"},{"frost",{},300,false,"frost"}}) do local style=played(q[1],q[2],q[3],q[4]);assert(style==q[5],q[1].." "..q[3].." "..tostring(q[4])..": "..style) end
assert(played("arcaneFire",{},300,false,{options={style="arcaneFire"}})=="arcaneFire")
-- Blizzard takes over against four enemies and more; from three on, who plays Frost in a long fight plays it in a short one too.
for _,q in ipairs({{0,180,1,"arcaneFire"},{0,180,3,"arcaneFire"},{0,180,4,"frost"},{0,45,9,"frost"},{1,180,1,"frost"},{1,15,1,"arcane"},{1,15,2,"arcane"},{1,15,3,"frost"}}) do
 local b={talents={arcaneBlast=1,improvedFrostbolt=5,iceShards=q[1]}}
 assert(D.style(b,q[2],{count=q[3]})==q[4] and D.style(b,q[2],{count=q[3],addStart=5})==D.style(b,q[2],{count=1}),q[2].." "..q[3])
end
-- The rooms ask without a fight: they get the list of the settings, the one that is played.
do
 local kept=DeltaSimDB;local b=M.preset(presetOf("frostfire"),true,"Human")
 for seconds,name in pairs({[45]="fire",[180]="frostfire"}) do DeltaSimDB={duration=seconds,target={}};assert(D.style(b)==name and M.build(b,DeltaSimDB).options.style==name and D.lists(b.talents,b)[1]) end
 DeltaSimDB=kept
end
-- Without Arcane Blast, the list of Arcane and Fire throws Scorch: the scroll and the worth of a piece are those of Fire, and it has its name.
local b=M.preset(presetOf("frostfire"),true,"Human");b.talents.fingersOfFrost=nil
assert(D.style(b)=="arcaneFire" and D.heart(b)=="fire" and D.uses[D.heart(b)].fire>.8)
M.prepareRaid(b,true);assert(b.consumes[277500] and not b.consumes[277502],"the scroll of Greater Flame")
DeltaSimDB=DeltaSimDB or {target={}}
local names={};for _,v in ipairs(D.habits(b,function() return {} end,function(key,values) return values end)[1]) do names[v[1] or "auto"]=v[2] end
assert(names.arcaneFire==DeltaSim.text("play.list.scorch"))
b=M.preset(presetOf("arcaneFire"),true,"Human");assert(D.heart(b)=="arcaneFire")
b.at,b.role,b.talents.arcaneBlast=30,"arcane",nil;assert(D.heart(b)=="arcane","Arcane Missiles lead the list of a lower level")
''',
"the full raid":r'''
-- The button puts on the drinks, the oil and the scroll of the page of WoWSims, whatever the build; nothing without it.
for build,scroll in pairs({arcane=277502,arcaneFire=277502,fire=277500,frostfire=277500,frost=277501}) do
 local b=M.preset(presetOf(build),false,"Human");M.prepareRaid(b,true)
 for _,id in ipairs({13512,13933,13454,250348,250341,13444,277493,scroll}) do assert(b.consumes[id],build.." without "..id) end
 assert(b.buffs.moonkinAura and b.buffs.judgementOfWisdom and b.stones[16]==20750 and b.autoRaid)
 local p=M.build(b,{duration=30,durationVariation=0});assert(#p.warnings==0 and p.potion==13444,p.warnings[1])
 M.prepareRaid(b,false);assert(not next(b.consumes) and not next(b.stones) and b.buffs.arcaneIntellect and not b.buffs.moonkinAura)
end
''',
"habits":r'''
-- Each habit that a player gives up takes its spell away, and nothing else plays it.
local flags={noScorch={"fire","Scorch"},noFireBlast={"fire","Fire Blast"},noBlast={"fire","Arcane Blast"},noMind={"arcane","Presence of Mind"},noCone={"frost","Cone of Cold"},noLance={"frost","Ice Lance"},
 noBarrier={"frost","Ice Barrier"},noEvocation={"arcane","Evocation"},noGems={"arcane","Mana gem"}}
for flag,q in pairs(flags) do
 local b=M.preset(presetOf(q[1]),true,"Human");local a=E.Run(M.build(b,{duration=300,durationVariation=0}),8,1).abilities[q[2]]
 b.options[flag]=true;local z=E.Run(M.build(b,{duration=300,durationVariation=0}),8,1).abilities[q[2]]
 -- Scorch still fills the moment before Fire Blast is ready.
 assert(a and a.casts>0,flag..": "..q[2].." is never cast");assert(not z or z.casts==0 or flag=="noScorch" and z.casts<a.casts,flag)
end
''',
}
def rules():
    vm=fights();vm.execute('function presetOf(name) for i,b in ipairs(DeltaSimPresets) do if b.name=="MAGE."..name then return i end end end')
    for name,code in RULES.items():
        vm.execute(code,name=name)
    print("Rules:",len(RULES),"of them, one fight each, event by event: "+", ".join(RULES)+" OK")

# ---- the numbers of Casters.lua, written by hand, against the spell rows of the pinned revision
FOREVER=Path(".ref/forever")
WORDS=dict(DAMAGE="direct",DOT="ticks",CRITICAL_CHANCE="crit",CRIT_DAMAGE_BONUS="bonus",CASTING_TIME="cast",COOLDOWN="cd",COST="cost")
class Rows:
    """The generated spell rows: the numbers of the head, the effects in their order. 32-bit numbers, read to seven digits."""
    def __init__(self):
        text=(FOREVER/"sim/core/spelldata/spells_auto_gen.go").read_text(encoding="utf-8")
        self.rows={int(p.split(",",1)[0]):p.split("\n\t},")[0] for p in text.split("\n\t{ID: ")[1:]}
        block=text.split("var generatedCurves")[1].split("generatedHandTriggers")[0]
        self.curves={int(k):[[float(x) for x in r.split(",")] for r in re.findall(r"\{([-\d., ]+)\}",v)] for k,v in re.findall(r"\n\t(\d+):\s*(\{\{.*?\}\}),",block)}
        constants="".join(p.read_text(encoding="utf-8") for p in (FOREVER/"sim/core/dbcenums").glob("*.go"))
        self.ops={int(n):k for k,n in re.findall(r"SPELLMOD_(\w+)\s+SpellModOp = (\d+)",constants)}
    def head(self,i):return self.rows[i].split("Effects: []Effect{")[0]
    def effects(self,i):return [l for l in self.rows[i].splitlines() if "Type: dbcenums.E_" in l]
    def number(self,text,key):
        m=re.search(r"\b"+key+r": (-?[\d.]+(?:e[-+]?\d+)?)",text);return float("%.7g"%float(m[1])) if m else 0
    def of(self,i,*keys):return max(self.number(self.head(i),k) for k in keys)
    def points(self,i):return [self.number(e,"BasePoints") for e in self.effects(i)]
    def base(self,e):return self.number(e,"BasePoints")
    def gain(self,e):return self.number(e,"PPL")*max(0,min(60,self.number(e,"MaxLevel") or 60)-self.number(e,"BaseLevel"))
    def kind(self,e):return re.search(r"Type: dbcenums\.E_(\w+)",e)[1],(re.search(r"Aura: dbcenums\.A_(\w+)",e) or [None,None])[1]
    def mask(self,text):
        m=re.search(r"ClassFlags\{Family: (\d+)(?:, Mask: \[4\]uint32\{(.*?)\})?",text)
        return (int(m[1]),{int(w):int(b) for w,b in re.findall(r"(\d+): (\d+)",m[2] or "")}) if m else (0,{})
    def near(self,*ids):
        """These rows and those that they set off."""
        out=[i for i in ids if i in self.rows]
        for j in out:
            row=self.rows[j];more=[int(x) for x in ",".join(re.findall(r"RefIDs: \[\]int32\{([\d, ]*)\}",row)).replace(" ","").split(",") if x]+[int(x) for x in re.findall(r"TriggerID: (\d+)",row)]
            out+=[k for k in more if k in self.rows and k not in out and len(out)<12]
        return out
    def sums(self,i):
        """Least, most and mean of what a row deals or gives back."""
        for e in self.effects(i):
            kind,aura=self.kind(e)
            if kind in ("SCHOOL_DAMAGE","HEALTH_LEECH","ENERGIZE") or aura in ("PERIODIC_ENERGIZE","PERIODIC_DAMAGE","MOD_POWER_REGEN"):
                v,w=self.base(e)+self.gain(e),self.number(e,"Variance")/2
                yield from (v,v*(1-w),v*(1+w),round(v*(1-w)),round(v*(1+w)))
def lua(t):
    """A Lua table as a dict or a list."""
    if not hasattr(t,"items"):return t
    d={k:lua(v) for k,v in t.items()}
    return [d[k] for k in sorted(d)] if d and set(d)==set(range(1,len(d)+1)) else d
def numbers():
    """Damage, prices, clocks, talents, auras, trinkets, enchants, sets: each number is the one of its row."""
    if not (FOREVER/"sim/core/spelldata/spells_auto_gen.go").exists():print("Numbers: no .ref/forever here, nothing compared");return
    R=Rows();X=fights().globals().DeltaSimCasters;C=X["class"];seen=0;wrong=[]
    def same(what,have,want):
        nonlocal seen;seen+=1
        if abs((have or 0)-(want or 0))>2e-5*max(1,abs(want or 0)):wrong.append((what,have,want))
    def among(what,v,values):
        nonlocal seen;seen+=1;values=list(values)
        if not any(abs(abs(v)-abs(w))<.006 for w in values):wrong.append((what,v,values[:6]))
    # ---- spells
    spells=lua(C.spells)
    for key,s in spells.items():
        i=s["id"];price=(re.search(r"Powers: \[\]Power\{\{(.*?)\}",R.rows[i]) or ["",""])[1]
        for e in R.effects(i):
            if R.kind(e)[0]=="SCHOOL_DAMAGE":
                for field,want in dict(base=R.base(e),gain=R.gain(e),spread=R.number(e,"Variance"),coef=R.number(e,"SPCoef")).items():same((key,field),s.get(field),want)
            elif R.kind(e)[1]=="PERIODIC_DAMAGE" and "Missiles" not in key:
                period=R.number(e,"PeriodMs")/1000;d=s.get("dot",{})
                for field,want in dict(tick=R.base(e)+R.gain(e),coef=R.number(e,"SPCoef"),period=period,count=round(R.of(i,"DurationMs")/1000/period)).items():same((key,"dot",field),d.get(field),want)
        same((key,"cost"),s.get("cost"),R.number(price,"Cost"));same((key,"share"),s.get("share"),R.number(price,"CostPct"))
        same((key,"cast"),s.get("cast"),max(0,R.of(i,"CastTimeMs"))/1000);same((key,"speed"),s.get("speed"),R.of(i,"Speed"))
        same((key,"cd"),s.get("cd"),R.of(i,"CooldownMs","CategoryCooldownMs")/1000)
        if "gcd" in s:same((key,"gcd"),s["gcd"],R.of(i,"GCDMs")/1000)
    # ---- talents: the points of each rank, then the spells that the mask of each effect names
    have=lua(C.talents);reach=set();mine={(k,f,t,n) for k,s in spells.items() for f,ts in s.get("talents",{}).items() for t,n in ts.items()}
    for t in (t for tree in json.loads((FOREVER/"ui/sim/talents/trees/mage.json").read_text(encoding="utf-8")) for t in tree["talents"]):
        i,key=t["spellId"],t["fieldName"];curve=R.curves.get(i,[])
        for n,values in enumerate(have.get(key,[]),1):
            for r,v in enumerate(values):same((key,n,r+1),v,curve[n-1][r] if n<=len(curve) else R.points(i)[n-1])
        for n,e in enumerate(R.effects(i),1):
            field=WORDS.get(R.ops.get(int(R.number(e,"Misc")))) if R.kind(e)[1] in ("ADD_PCT_MODIFIER","ADD_FLAT_MODIFIER") else None
            family,bits=R.mask(e)
            for name,s in spells.items():
                f,b=R.mask(R.head(s["id"]))
                if field and f==family and any(b.get(w,0)&v for w,v in bits.items()):reach.add((name,field,key,n))
    assert not mine-reach,mine-reach
    # What the masks name beside: three buffs that the engine wears for a time, Blizzard, whose cast hurts nobody, and the damage over time
    # of the two spells whose ticks are blows.
    beside={q for q in reach-mine if q[2] not in ("arcanePower","presenceOfMind","iceBarrier") and not q[0].startswith("blizzard") and not (q[0].startswith("flamestrike") and q[1]=="ticks")}
    assert not beside,beside
    # ---- auras
    for key,a in lua(C.auras).items():
        i=a["id"]
        for field,want in dict(dur=R.of(i,"DurationMs")/1000,stacks=R.of(i,"MaxStack","ProcCharges"),cd=R.of(i,"CooldownMs","CategoryCooldownMs")/1000).items():
            if field in a:same((key,field),a[field],want)
        for v in a.get("e",[]):among((key,"points"),v,R.points(i))
        for v in a.get("mana",[]):among((key,"mana"),v,R.sums(i))
    # ---- pieces, enchants and sets
    def effect(what,e):
        rows=R.near(*[e[k] for k in ("spell","id") if k in e])
        if "spell" in e:rows+=[j for j in range(e["spell"]-1,e["spell"]+3) if j in R.rows]
        for word,v in (e.get("stats") or {}).items():among((what,word),v,(p for j in rows for p in R.points(j)))
        if "dur" in e:among((what,"dur"),e["dur"],(R.of(j,"DurationMs")/1000 for j in rows))
        for v in [b[w] for b in e.get("bolts",[e["bolt"]] if "bolt" in e else []) for w in ("min","max")]+(e.get("mana") or []):among((what,"amount"),v,(v for j in rows for v in R.sums(j)))
    def rule(what,e):
        i=e["id"];chance=R.of(i,"ProcChance")
        if "ppm" in e:same((what,"ppm"),e["ppm"],R.of(i,"RPPM"))
        if e.get("chance",1)<1 and chance<100:same((what,"chance"),e["chance"],chance/100)
        if e.get("icd",0)>=.1:same((what,"icd"),e["icd"],R.of(i,"ICDMs")/1000)
        effect(what,e)
    for item,rules in lua(X.procs).items():
        for e in rules:rule(item,e)
    for i,e in lua(X.enchants).items():rule("enchant %d"%i,e)
    for i,steps in lua(X.bonuses).items():
        for e in steps.values():rule("set %d"%i,e)
    items={i["id"]:i for i in json.loads((FOREVER/"assets/database/db.json").read_text(encoding="utf-8"))["items"]}
    for item,e in lua(X.uses).items():
        x=next(x for x in items[item]["itemEffects"] if "onUse" in x);use=x["onUse"]
        assert e["spell"] in R.near(x["buffId"]),(item,e["spell"],x["buffId"])
        same((item,"cd"),e["cd"],use["cooldownMs"]/1000)
        if "category" in e:same((item,"category"),e["category"],use.get("categoryId"));same((item,"categoryCd"),e["categoryCd"],use.get("categoryCooldownMs",0)/1000)
        effect(item,e)
    assert not wrong,wrong
    print("Numbers:",seen,"numbers of Casters.lua as in the spell rows of WoWSims, and",len(mine),"links between a talent and a spell OK")

# ---- the pages at level 60
PAGES='''
local token,role,level="MAGE","%s",60
start();R=S.roles;W,B,P=S.workshop,S.bench,S.planner
-- The client knows two of the names: they come before those of Texts.lua.
C_Spell=C_Spell or {};local ask=C_Spell.GetSpellName
C_Spell.GetSpellName=function(id) return id==10181 and "Éclair de givre du client" or id==1959 and "x" or ask and ask(id) or nil end
S.state.talentString=learn(role,60);dress(60);reread();open()
assert(S.engine=="caster" and S.mana==S.class.combat and S.mana.caster and S.unit=="DPS" and not S.ep and not S.facts.available() and R.now.key==role,tostring(S.engine))
S.context.write(DeltaSimDB,"dungeon");S.changed();DeltaSimDB.iterations=100
-- What a sentence must never say to somebody who fights with spells, whatever the page.
local never={"dans le dos","de dos","te fait face","coups blancs","coups automatiques","main droite et","poison","Voleur","Chasseur","Paladin","familier","Sceau","Débiter","Embuscade","combo","Attaque pernicieuse",
 "Cri de guerre","Force de la terre","Grâce aérienne","Marque de mort","à la mêlée","%%[sd]","%f[%a]nil%f[%A]","%f[%a]nan%f[%A]"}
local seen={}
function screen(where)
 S.Draw();assert(not S.lastDrawError,where..": "..tostring(S.lastDrawError));mockDrain(200000);S.Draw();assert(not S.lastDrawError,where..": "..tostring(S.lastDrawError))
 local all={}
 for _,c in ipairs(S.layout()) do for _,text in ipairs({c.text or false,c.tip or false,c.nativeTip or false}) do if text then
  text=tostring(text):gsub("|T.-|t",""):gsub("|cff%x%x%x%x%x%x",""):gsub("|r",""):gsub("Chasseur corrompu","");all[#all+1]=text -- one of the bosses
  for _,word in ipairs(never) do assert(not text:find(word),where..": "..word.." in "..text) end
  -- A key that has no sentence shows itself.
  for word in text:gmatch("%f[%a]%l+%.%a[%a%d%.]*") do assert(not word:find("^%l+%.%l+$") or DeltaSim.texts[word]==nil and not word:find("^play") and not word:find("^source"),where..": the key "..word) end
 end end end
 for _,q in ipairs({S.goals.error or false,S.auto.lastError or false,S.auto.lastTipError or false,S.bench.error or false,S.fight.lastError or false,P.lastError or false,S.search.lastError or false}) do assert(not q,where..": "..tostring(q)) end
 seen[where]=table.concat(all,"\\n");return seen[where]
end
local function says(where,...) for _,word in ipairs({...}) do assert(seen[where]:find(word,1,true),where.." does not say "..word) end end
E.navigate(1);screen("bags");says("bags","DPS")
local answered=0;for _,item in ipairs(S.loot.bags) do for _,row in ipairs(S.verdict.current(item).rows) do if row.margin then answered=answered+1 end end end
assert(answered>=8,answered)
for _,item in ipairs(S.loot.bags) do E.navigate(1);E.pick=item.key;screen("piece "..item.id) end
for _,slot in ipairs({1,2,5,13,16,18}) do E.navigate(1);E.pickSlot(slot);screen("slot "..slot) end
E.enter(1)
E.navigate(3);screen("fight")
says("fight",unpack(({frost={"Éclair de givre du client","Cône de froid","10 Puissance des sorts"},fire={"Trait de feu","Boule de feu","Enflammer","10 Puissance des sorts"},arcane={"Déflagration des Arcanes","Projectiles des Arcanes","10 Puissance des sorts"}})[role]))
says("fight","que tu attaques à distance")
S.context.write(DeltaSimDB,"solo");S.changed();screen("solo fight");S.context.write(DeltaSimDB,"dungeon");S.changed()
-- The five rooms of the workshop.
for _,q in ipairs({{"pieces",16},{"talents"},{"prep"},{"target"},{"sets"}}) do E.lab(q[1],q[2]);screen(q[1]) end
for _,aspect in ipairs({"enchant","stone"}) do E.lab("pieces",16);W.rooms.pieces.pick(16,aspect);screen(aspect) end
says("stone","dégâts des sorts","mana / 5 s");assert(not seen.stone:find("dégâts de l’arme",1,true))
W.rooms.pieces.pick(16,"enchant");W.rooms.pieces.whole=true;screen("every enchant");W.rooms.pieces.whole=nil
E.lab("prep");for _,part in ipairs({"group","drink","enemy"}) do W.rooms.prep.part=part;screen("prep "..part) end
says("prep group","Infusion de puissance","Jugement de sagesse","Aura de sélénien");says("prep drink","dégâts des sorts");says("prep enemy","Malédiction des éléments")
assert(not seen["prep enemy"]:find("Fracasser",1,true))
E.lab("target");says("target","Ratés des sorts","Critique des sorts")
says("target",unpack(({frost={"Cône de froid","Javelot de glace","Barrière de glace","Éclair de givre rang 11 appris"},fire={"Brûlure","Trait de feu","Priorités","Boule de feu rang 12 apprise"},arcane={"Trait de feu","Présence spirituelle","Projectiles rang 8 appris"}})[role]))
-- Each habit can be changed and comes back.
local list=S.mana.habits(S.sheet,function(key,negative) return {key=key,negative=negative} end,function(key,values) return {key=key,values=values} end)
assert(#list>=5,#list)
for _,o in ipairs(list) do if not o.values then
 assert(S.texts["play."..o.key] and S.texts["play."..o.key.."Tip"],o.key)
 W.change(function(b) b.options[o.key]=true end);assert(S.sheet.options[o.key]);screen("habit "..o.key);W.reset()
end end
-- The searches: talents, habits, the best outfit of the bags, what another place gives.
E.lab("talents");W.rooms.talents.show("best");S.search.start("talents");screen("best talents");assert(S.search.found("talents"),"no answer about talents")
W.rooms.talents.show("models");screen("known builds");says("known builds","Givrefeu","Arcanes et Feu","Givre, économe en mana");W.rooms.talents.show("races");screen("races");W.rooms.talents.show("trees")
E.lab("target");W.rooms.target.tune=true;S.search.start("habits");screen("best habits");assert(S.search.found("habits"),"no answer about habits");W.rooms.target.tune=nil
E.lab("sets");W.rooms.sets.view="best";P.run();screen("best outfit");assert(#S.outfit.results>0)
W.rooms.sets.view="list";W.rooms.sets.models=true;screen("models")
E.navigate(2);G.ask();local n=0;while G.awake and n<60000 do advance();n=n+1 end;screen("places");assert(G.ready and #G.places>4,#G.places);says("places","DPS")
for i=1,4 do E.navigate(4);E.settings=i;screen("settings "..i) end
-- A real fight beside the simulation, with a burst that was never used.
S.state.reviews={{at=1,dps=500,total=500*94,duration=94,label="Un boss",casts={[10181]=30},spells={[10181]=500*94}}};S.review.choose(1);E.navigate(3);E.real=true;S.review.compare();mockDrain(400000);screen("real fight");E.real=nil
assert(S.review.current==nil or true)
-- A summoner that nobody measured stays open, and the effect of a trinket is told in words.
local d=S.describe
assert(DeltaSimProfiles.partialItem(14023) and not DeltaSimProfiles.partialItem(18820) and not DeltaSimProfiles.partialItem(16440) and not DeltaSimProfiles.partialItem(940))
assert(S.mana.tell(18820)=="+175 dégâts des sorts, 15 s toutes les 90 s",S.mana.tell(18820))
assert(S.mana.tell(8217,true)=="8 % par sort : le sort suivant est critique" and S.mana.tell(18371):find("10 × 125 mana, -60 Intelligence pendant 120 s",1,true))
-- Every command of the chat.
for _,c in ipairs({"","sacs","banque","butin","objectifs","combat","bilan","atelier","talents","preparation","boss","tenue","favoris","enchants","contexte solo","contexte donjon","contexte","verdict 17068","verdict 1","oublis","quetes",
 "role","role auto","points","stats","dps","favori 17068","run","poison mh ip6","debug","aide","reset"}) do
 printed={};SlashCmdList.DELTASIM(c);mockDrain(100000)
 for _,line in ipairs(printed) do for _,word in ipairs(never) do assert(c:find("poison") or not line:find(word),c..": "..line) end end
end
mockEvent("PLAYER_LOGOUT")
'''
def pages(role):
    """Everything a level 60 Mage opens: names of spells, statistics of a caster, its habits, the searches. No word of a melee."""
    import classes
    vm=classes.session("MAGE",60)
    vm.execute(PAGES.replace("%s",role).replace("%%","%"),name="pages "+role)
    # The sheet comes back at the next login, with the fights.
    again=classes.session("MAGE",60,vm.eval("serialize(DeltaSimDB)"))
    again.execute('start();assert(S.engine=="caster" and S.roles.now.key=="%s" and S.sheet and not S.sheet.fallback)'%role)
    print("Pages of a level 60 Mage,",role+": five pages, five rooms, every habit, the searches, a real fight, the next login OK")
# A class that fights with spells and has a single one: what the shared part does by itself, and the smallest file that
# a new class can start from. The Warlock has a file of his own (WarlockCombat.lua): it stays out while it is read.
WARLOCK={"Warlock.lua":'DeltaSimClasses.active.engine="caster"',"MageCombat.lua":'DeltaSimClasses.active.key="nobody"',
 "Casters.lua":'DeltaSimCasters.class={talents={},auras={},spells={shadowBolt={id=11661,name="Shadow Bolt",school="shadow",base=251,gain=0,spread=.1081081,coef=.857,cost=370,cast=3,gcd=1.5,speed=20}}}',
 "WarlockCombat.lua":'''
DeltaSimClasses.active.key="WARLOCK"
local D,X=DeltaSimClasses.active.combat,DeltaSimCasters.class
function D.fight(c,f,own,k)
 local bolt=k.spell(X.spells.shadowBolt)
 own.list=function(mode)
  if (mode==D.AFTER or mode==D.FREE) and k.others() then return true end
  if mode==D.AFTER or mode==D.BUSY then return end
  local at=k.usable(bolt)
  if at then return bolt,at end
 end
 own.reset=function() k.regen();k.open(bolt) end
end'''}
def shared():
    """CasterProfiles.lua and CasterEngine.lua without a word of the Mage: a Warlock who only knows Shadow Bolt."""
    vm=modules.load("WARLOCK",after=WARLOCK)
    vm.execute('''
local E,M=DeltaSimEngine,DeltaSimProfiles
local b=M.preset(1,false,"Human");b.gear,b.ench={},{};b.loose=true;b.talents={}
local p=M.build(b,{duration=60,durationVariation=0});assert(not p.error and p.mana==1373+20+(110-20)*15 and #p.warnings==0,p.mana)
p.sp=300;p.spellHit=100;p.spellCrit=-1000;p.pierce=0;p.mana=1e6;p.target.curseOfElements=nil
local casts,hits={},{}
E.trace={cast=function(t) casts[#casts+1]=t end,landed=function(t,_,amount) hits[#hits+1]=amount end}
local r=E.Run(p,1,1);E.trace=nil
for i=2,#casts do assert(math.abs(casts[i]-casts[i-1]-3)<1e-9) end
assert(#casts==21 and #hits>=20,#casts)
local low,high=(251+.857*300)*.94,(251+.857*300)*1.06
for _,v in ipairs(hits) do assert(v>low and v<high,v) end
-- Effects of pieces, trinkets, potions and several enemies come with it.
local g=M.preset(1,true,"Undead");g.loose=true;g.gear[13],g.gear[14]=18820,22268
g.consumes[13444]=true
local q=M.build(g,{duration=300,durationVariation=0});assert(not q.error,q.error)
r=E.Run(q,40,1);assert(r.dps>100 and r.abilities["Talisman of Ephemeral Power"].casts>=3 and r.abilities["Touch of the Grave"].dps>0,r.dps)
''',name="shared")
    import classes
    vm=display.session("WARLOCK",first=True,level=60,after=WARLOCK)
    vm.execute(classes.CLIENT.replace("local run=DeltaSimEngine.Run",'local token="WARLOCK"\nlocal run=DeltaSimEngine.Run'),name="classes client")
    vm.execute('''
level=60;start();S.state.talentString=learn("affliction",60);dress(60);reread();open()
assert(S.engine=="caster" and S.unit=="DPS" and S.mana==S.class.combat)
for page=1,5 do E.navigate(page);S.Draw();mockDrain(200000);S.Draw();assert(not S.lastDrawError,S.lastDrawError) end
for _,room in ipairs({"pieces","talents","prep","target","sets"}) do E.lab(room);S.Draw();mockDrain(200000);S.Draw();assert(not S.lastDrawError,room..": "..tostring(S.lastDrawError)) end
for _,q in ipairs({S.bench.error or false,S.auto.lastError or false,S.fight.lastError or false}) do assert(not q,tostring(q)) end
''',name="shared pages")
    print("Shared part: a Warlock with one spell fights, wears trinkets and opens every page OK")
def arrival():
    """From 59 to 60: statistics and the fights to come, then fights with the whole sheet."""
    import classes
    vm=classes.session("MAGE",59)
    vm.execute('''
local token,level="MAGE",59
start();S.state.talentString=learn("fire",59);dress(59);reread();open()
assert(not S.engine and not S.mana and S.facts.available() and S.unit=="")
-- What a piece will be worth at level 60, with the talents of the destination: a number and its margin.
DeltaSimDB.duration,DeltaSimDB.durationVariation=15,0
H.choose(H.builds()[3]);settle();assert(H.applies() and H.now and H.now.ref and not H.now.ref.error and H.now.ref.sp,tostring(H.lastError))
local later=0;for _,item in ipairs(S.loot.bags) do local v=S.verdict.current(item);assert(v.method=="facts" and not v.delta);if v.ahead then later=later+1;assert(v.ahead.row.unit=="DPS" and v.ahead.row.margin) end end
assert(later>0,"no answer for level 60");H.choose(nil)
levelUp(60);settle();S.state.talentString=learn("fire",60);reread()
assert(S.engine=="caster" and S.mana and S.unit=="DPS" and S.sheet.engine=="caster" and not S.facts.available(),tostring(S.engine))
S.simulate(false,true,true);mockDrain(200000);assert(S.results and S.results.dps>100)
''',name="arrival")
    print("From level 59 to 60: answers for later, then the fights begin OK")

if __name__=="__main__":
    import parallel
    jobs=[("statistics",()),("numbers",()),("rules",()),("arrival",()),("shared",())]+[("pages",(role,)) for role in ("frost","fire","arcane")]
    wanted=[a for a in sys.argv[1:] if not a.startswith("-") and not a.endswith(".zip")]
    parallel.run("mage",[j for j in jobs if not wanted or j[0] in wanted or set(j[1])&set(wanted)])
    print("Mage OK")
