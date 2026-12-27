"""The Balance Druid: his statistics digit for digit, the rules of his spells, his pages at level 60. See docs/DRUIDE.md.

python tests/druid.py                  everything that needs only the files of the addon, and the numbers of DruidCombat.lua
                                       against the spell rows of WoWSims when .ref/forever is there
python tests/druid.py rules pages      only these parts

Each rule is checked on one fight played event by event (E.trace), against the number of the spell rows or of the Go
code of the pinned revision, whose file is named beside it. The Mage's test lends its tools (tests/mage.py)."""
import json,re,sys
from pathlib import Path
import casters,mage,modules
FIGHT=mage.FIGHT+r'''
-- A Tauren: a people without any number of its own here, but for its health. plain: no talent but those that are asked.
local dressed=bare
function bare(seconds,how)
 how=how or {};how.race=how.race or "Tauren"
 local asked=how.talents or {}
 if how.plain then
  how.talents={}
  for _,tree in ipairs(DeltaSimData.talentTrees) do for _,v in ipairs(tree.talents) do how.talents[v.key]=false end end
  for k,v in pairs(asked) do how.talents[k]=v end
 end
 return dressed("balance",seconds,how)
end
-- What a tick deals: the power that it reads, then what multiplies it.
function tick(key,p,mult) local d,row=C.spells[key].dot,C.spells[key];return (d.tick+d.coef*(p.sp+p.power[row.school]))*(mult or 1) end
-- The gaps between two casts of one name in a row.
function gaps(log,name) local out={};for i=2,#log.cast do local a,b=log.cast[i-1],log.cast[i];if a.name==name and b.name==name and a.t>0 then out[#out+1]=b.t-a.t end end;return out end
function least(list) local n;for _,v in ipairs(list) do n=math.min(n or v,v) end;return n end
quiet={noMoonfire=true,noSwarm=true,innervate="never"} -- Wrath and Starfire alone
function with(options,more) local o={};for k,v in pairs(options) do o[k]=v end;for k,v in pairs(more or {}) do o[k]=v end;return o end
'''
def fights():
    vm=modules.load("DRUID");vm.execute(FIGHT,name="tests/druid.py");return vm

FIELDS=dict(intellect=3,spirit=13,stamina=2,mana=30,mp5=31,sp=5,arcane=6,nature=10,pierce=12,maxHealth=29)
def statistics():
    """Every sheet of the references to the last digit, then each set and each buff on a bare Druid. The staff of the pre-raid
    outfit is used before a fight: the sheet of the reference does not hold it yet, the addon counts it from the start."""
    vm=casters.load("DRUID");n=0;g=vm.globals()
    staff=dict(g.DeltaSimCasters.buffs.headmastersCharge.items());assert staff=={"int":20},staff
    g.DeltaSimCasters.buffs.headmastersCharge=vm.table_from({})
    for kind in ("","varied","multi","gear","ways"):
        for x in casters.cases("DRUID",kind):
            p=casters.profile(vm,"DRUID",x);s,q=x["Stats"],x["Pseudo"]
            want={k:s[i] for k,i in FIELDS.items()}|dict(spellHit=q[13],spellCrit=q[15],castSpeed=q[19]*(1+s[19]/1000))
            # The crit of an idol, a necklace or a set for one spell alone is not part of a sheet.
            wrong={k:(p[k],v) for k,v in want.items() if abs(p[k]-v)>=1e-6}
            assert not wrong,(x["Name"],x["GearName"],x["State"],x["Race"],x.get("Way"),wrong)
            n+=1
    vm.execute('''
function bareSheet(sets,buff)
 local M=DeltaSimProfiles;local b=M.preset(1,false,"NightElf");b.loose=true;b.talents={}
 b.gear,b.ench,b.suffix,b.stones,b.consumes={},{},{},{},{};b.buffs={[buff or 1]=buff and true or nil}
 local count=M.setCounts;M.setCounts=function() return sets or {} end
 local p=M.build(b,{duration=60,durationVariation=0});M.setCounts=count;assert(not p.error,p.error);return p
end''')
    known=json.loads(Path("tests/druid_effects_refs.json").read_text(encoding="utf-8"))
    fields=[k for k in known["base"] if k!="haste"]
    read=lambda p:{k:p[k] for k in fields}
    base=read(g.bareSheet());assert all(abs(base[k]-known["base"][k])<1e-4 for k in fields),base
    g.DeltaSimCasters.buffs.headmastersCharge=vm.table_from(staff)
    for kind,ask in (("sets",lambda k:g.bareSheet(vm.table_from({int(k.split()[0]):int(k.split()[1])}))),("buffs",lambda k:g.bareSheet(None,k))):
        for k,want in known[kind].items():
            have=read(ask(k));wrong={w:(have[w]-base[w],want.get(w,0)) for w in fields if abs(have[w]-base[w]-want.get(w,0))>1e-3}
            assert not wrong,(kind,k,wrong)
    # Each step of a set that does more than a statistic is played, announced as not counted, or known to change nothing here.
    db,X=g.DeltaSimCatalog,g.DeltaSimCasters
    for k in known["sets"]:
        i,step=map(int,k.split())
        if db.setOpen[i] and db.setOpen[i][step]:
            told=any(t[i] and t[i][step] for t in (X.bonuses,X.unread,X.against,X["class"].steps))
            assert told or (i,step) in SILENT,(k,db.setNames[i])
    print("Statistics:",n,"sheets as in WoWSims, to the last digit;",len(known["sets"]),"steps of sets and",len(known["buffs"]),"buffs on a bare Druid OK")
# What these steps do has no place in a fight of Balance: blows of a weapon, healing, energy, forms, what comes when he is struck.
SILENT={(121,3),(122,2),(141,3),(142,2),(142,3),(161,3),(161,4),(161,5),(183,5),(184,5),(185,4),(261,2),(479,3),(493,5),(494,3),(521,4),(1667,5),
 (2112,3),(2112,5),(2113,3),(2113,4),(2113,5),(2114,3),(2115,3),(2115,4),(2115,5),(2136,4),(2136,5)}
RULES={
# ---- clocks
"cast times":r'''
-- Wrath lasts 2 s and Starfire 3.5 s, half a second less each with Starlight Wrath 5/5 (starlightWrath, talents_balance.go).
-- Haste divides them, to the millisecond, and the global cooldown never falls under a second.
local alone=with(quiet,{noStarfire=true})
local function gap(name,how) return least(gaps(play(bare(60,how)),name)) end
near(gap("Wrath",{plain=true,rich=true,options=alone}),2,"Wrath")
near(gap("Wrath",{plain=true,rich=true,options=alone,talents={starlightWrath=5}}),1.5,"Wrath with Starlight Wrath")
near(gap("Wrath",{plain=true,rich=true,options=alone,talents={starlightWrath=2}}),1.8,"Wrath with two points")
near(gap("Starfire",{plain=true,rich=true,options=quiet}),3.5,"Starfire, all the time without Eclipse")
near(gap("Starfire",{plain=true,rich=true,options=quiet,talents={starlightWrath=5}}),3,"Starfire with Starlight Wrath")
near(gap("Wrath",{plain=true,rich=true,options=alone,change=function(p) p.castSpeed=1.33 end}),1.504,"Wrath with 33 % of haste")
near(gap("Wrath",{plain=true,rich=true,options=alone,talents={starlightWrath=5},change=function(p) p.castSpeed=2 end}),1,"Wrath at twice the speed")
''',
"flight":r'''
-- Wrath flies twenty yards at twenty yards per second, Starfire and Moonfire strike as the cast ends (Speed of the rows).
local log=play(bare(40,{plain=true,rich=true,talents={eclipse=3}}))
local sent,came=only(log.cast,"Wrath"),only(log.landed,"Wrath")
for i=1,#came do near(came[i].t-sent[i].t,1,"Wrath "..i) end
for _,name in ipairs({"Starfire","Moonfire"}) do
 sent,came=only(log.cast,name),only(log.landed,name);assert(#came>=2,name)
 for i=1,#came do near(came[i].t,sent[i].t,name.." "..i) end
end
''',
"the start":r'''
-- Two Wraths before the pull: the first leaves so that it lands five hundredths of a second after it, the second follows
-- (prepull of defaults.siml). A High Order Skyborne reads the leylines before, and the global cooldown of that spell passes.
local log=play(bare(20,{plain=true,rich=true}))
near(log.cast[1].t,-.95,"end of the first Wrath");near(only(log.landed,"Wrath")[1].t,.05,"the first Wrath lands")
near(log.cast[2].t,1.05,"end of the second Wrath")
log=play(bare(20,{plain=true,rich=true,race="HighOrderSkyborne",change=function(p) p.castSpeed=1 end}))
assert(log.cast[1].name=="Read Leyline" and log.cast[2].name=="Wrath")
near(log.cast[2].t,-.95,"Wrath after the leylines");near(log.cast[1].t,-2.95-1.5-.05+.5,"the leylines")
''',
# ---- damage
"plain hits":r'''
-- Base points, points of the levels, share of the spell power: the rows of each spell. Not one critical, no talent.
local p=bare(60,{plain=true,rich=true,talents={eclipse=3,insectSwarm=1},change=function(p) p.sp=400;p.power.nature=30;p.power.arcane=50 end})
local log=play(p)
near(only(log.landed,"Wrath")[1].amount,97+.571*430,"Wrath");near(only(log.landed,"Starfire")[1].amount,477.4+450,"Starfire")
near(only(log.landed,"Moonfire")[1].amount,139.6+.15*450,"Moonfire")
near(only(log.landed,"Moonfire burn")[1].amount,60+.13*450,"a tick of Moonfire");near(only(log.landed,"Insect Swarm burn")[1].amount,31+.158*430,"a tick of Insect Swarm")
for key,name in pairs({wrath="Wrath",starfire="Starfire",moonfire="Moonfire"}) do near(only(log.landed,name)[1].amount,hit(key,p),name) end
''',
"damage of the talents":r'''
-- Naturalist 10 % on everything, Moonkin Form 10 % on nature and arcane, Moon and Stars 10 % on Moonfire and its ticks, Genesis
-- 10 % on ticks (talents_balance.go, talents_restoration.go, forms.go). They multiply each other.
local function all(talents,mult)
 talents.eclipse,talents.insectSwarm=3,1
 local p=bare(60,{plain=true,rich=true,talents=talents,change=function(p) p.sp=400 end})
 local log=play(p)
 near(only(log.landed,"Wrath")[1].amount,hit("wrath",p,mult.nature),"Wrath");near(only(log.landed,"Starfire")[1].amount,hit("starfire",p,mult.arcane),"Starfire")
 near(only(log.landed,"Moonfire")[1].amount,hit("moonfire",p,mult.arcane*mult.moon),"Moonfire")
 near(only(log.landed,"Moonfire burn")[1].amount,tick("moonfire",p,mult.arcane*mult.moon*mult.ticks),"a tick of Moonfire")
 near(only(log.landed,"Insect Swarm burn")[1].amount,tick("insectSwarm",p,mult.nature*mult.ticks),"a tick of Insect Swarm")
end
all({naturalist=5},{nature=1.1,arcane=1.1,moon=1,ticks=1})
all({moonkinForm=1},{nature=1.1,arcane=1.1,moon=1,ticks=1})
all({moonAndStars=2},{nature=1,arcane=1,moon=1.1,ticks=1})
all({genesis=5},{nature=1,arcane=1,moon=1,ticks=1.1})
all({naturalist=3,moonkinForm=1,moonAndStars=1,genesis=2},{nature=1.06*1.1,arcane=1.06*1.1,moon=1.05,ticks=1.04})
''',
"critical strikes":r'''
-- Half as much again, twice as much with Vengeance 5/5, ticks included: they strike critically too (vengeance, dot.go).
local function ratio(name,talents)
 talents.eclipse,talents.insectSwarm=3,1
 local how={plain=true,rich=true,talents=talents,change=function(p) p.sp=400 end}
 local low=only(play(bare(40,how)).landed,name)[1].amount
 how={plain=true,rich=true,talents=talents,crit=true,change=function(p) p.sp=400 end}
 return only(play(bare(40,how)).landed,name)[1].amount/low
end
for _,name in ipairs({"Wrath","Starfire","Moonfire","Moonfire burn","Insect Swarm burn"}) do
 near(ratio(name,{}),1.5,name);near(ratio(name,{vengeance=5}),2,name.." with Vengeance");near(ratio(name,{vengeance=2}),1.7,name.." with two points")
end
''',
"misses":r'''
-- 17 % of misses on a boss three levels above, 4, 5 and 6 % below (core/target.go). Hit takes them away one for one. Insect
-- Swarm lands or not, whole: six points of Spell Piercing are worth one of hit for it (core/spell_resistances.go).
local function misses(level,hit,names,pierce)
 local p=bare(120,{plain=true,rich=true,target={level=level},talents={eclipse=3,insectSwarm=1},miss=true,change=function(p) p.spellHit=hit end})
 p.pierce=pierce or 0
 local r=E.Run(p,300,3);local bad,all=0,0
 for _,name in ipairs(names) do local a=r.abilities[name];bad=bad+a.miss;all=all+a.miss+a.hits+a.crits end
 return 100*bad/all
end
for _,q in ipairs({{63,0,17},{62,0,6},{61,0,5},{60,0,4},{63,10,7},{63,17,0}}) do
 local v=misses(q[1],q[2],{"Wrath","Starfire","Moonfire"});assert(math.abs(v-q[3])<=(q[3]==0 and 0 or .8),string.format("level %d, %d %% of hit: %.1f %% of misses",q[1],q[2],v))
end
local dull,sharp=misses(63,0,{"Insect Swarm"}),misses(63,0,{"Insect Swarm"},60)
assert(math.abs(dull-17)<2 and math.abs(sharp-7)<1.5,dull.." "..sharp)
''',
"piercing":r'''
-- A partial resistance is worth its mean: 60 points of piercing give 60/559 more damage. The ticks of Insect Swarm take all
-- of it, those of Moonfire none (insect_swarm.go, moonfire.go).
local function dealt(pierce)
 local p=bare(40,{plain=true,rich=true,talents={eclipse=3,insectSwarm=1},change=function(p) p.sp=400;p.pierce=pierce end})
 p.pierce=pierce;return play(p).landed
end
local dull,sharp=dealt(0),dealt(60)
for name,want in pairs({Wrath=1+60/559,Starfire=1+60/559,Moonfire=1+60/559,["Moonfire burn"]=1,["Insect Swarm burn"]=1+60/559}) do
 near(only(sharp,name)[1].amount/only(dull,name)[1].amount,want,name)
end
''',
# ---- damage over time
"damage over time":r'''
-- Moonfire: a tick every 3 s, four times, one more with Nature's Splendor. Insect Swarm: every 2 s, six times, one more. Each
-- is cast again as soon as it ends, never before, and no more in the last eight seconds (multidot of the list).
for _,q in ipairs({{"Moonfire","Moonfire burn",3,4},{"Insect Swarm","Insect Swarm burn",2,6}}) do
 for _,more in ipairs({0,1}) do
  local log=play(bare(90,{plain=true,rich=true,talents={eclipse=3,insectSwarm=1,naturesSplendor=more==1 and 1 or false}}))
  local name,burn,period,count=q[1],q[2],q[3],q[4]+more
  local casts,ticks=only(log.cast,name),only(log.landed,burn)
  local from,n=nil,0
  for _,e in ipairs(ticks) do
   local at;for _,c in ipairs(casts) do if c.t<e.t-1e-9 then at=c.t end end
   if at~=from then assert(from==nil or n==count,name.." ends after "..n.." ticks");from,n=at,0 end
   n=n+1;near(e.t,from+n*period,"tick "..n.." of "..name)
  end
  for i=2,#casts do if casts[i].t<82 then local wait=casts[i].t-casts[i-1].t-count*period;assert(wait>-1e-6 and wait<3.6,name.." again after "..wait) end end
  for _,c in ipairs(casts) do assert(90-c.t>8 or name=="Moonfire" and 90-c.t<=2.5,name.." at "..c.t) end
 end
end
''',
"the last Moonfire":r'''
-- With two seconds and a half left, a last Moonfire strikes at once: nothing else ends in time (defaults.siml).
local found=0
for seconds=40,46 do
 local log=play(bare(seconds,{plain=true,rich=true,talents={eclipse=3}}))
 local casts=only(log.cast,"Moonfire");if seconds-casts[#casts].t<=2.5 then found=found+1 end
end
assert(found>=5,found)
''',
# ---- Eclipse
"Eclipse":r'''
-- A Wrath that lands leaves two charges as its cast ends, four at most, for fifteen seconds; each Starfire takes one, and is
-- half a second shorter while there is one (registerEclipse, talents_balance.go).
local p=bare(120,{plain=true,rich=true,options=quiet,talents={eclipse=3,starlightWrath=5}})
local log=play(p)
local charges,sooner=0,0
for i,c in ipairs(log.cast) do
 local before=log.cast[i-1]
 if c.name=="Starfire" then
  assert(charges>0,"a Starfire without a charge at "..c.t)
  if before.name=="Starfire" then near(c.t-before.t,2.5,"Starfire under Eclipse");sooner=sooner+1 end
  charges=charges-1
 elseif c.name=="Wrath" then charges=math.min(4,charges+2) end
end
assert(sooner>10,sooner)
-- A point or two: 17 and 33 hundredths of a second.
for rank,want in pairs({3.33,3.17}) do
 log=play(bare(60,{plain=true,rich=true,options=quiet,talents={eclipse=rank}}))
 for i=2,#log.cast do if log.cast[i].name=="Starfire" and log.cast[i-1].name=="Starfire" then near(log.cast[i].t-log.cast[i-1].t,want,"Starfire with "..rank.." points");break end end
end
-- A Wrath that misses leaves nothing: without a charge, no Starfire.
log=play(bare(60,{plain=true,rich=true,options=quiet,talents={eclipse=3},miss=true,change=function(p) p.spellHit=-1000 end}))
assert(#only(log.cast,"Starfire")==0 and #only(log.cast,"Wrath")>20)
''',
"Eclipse on Wrath":r'''
-- Twenty points of critical strike for Wrath alone with 3/3 (fifth effect of 408248).
local log=play(bare(120,{plain=true,rich=true,options=quiet,talents={eclipse=3},crit=false,change=function(p) p.spellCrit=80 end}))
for _,e in ipairs(only(log.landed,"Wrath")) do assert(e.critical) end
local n=0;for _,e in ipairs(only(log.landed,"Starfire")) do if not e.critical then n=n+1 end end;assert(n>0)
''',
# ---- Nature's Grace and Omen of Clarity
"Nature's Grace":r'''
-- A critical strike of a spell gives 10 % of cast speed for three seconds, and takes a tenth off the global cooldown of his own
-- spells: Starfire in 3/1.1 s, an instant holds 1.5×0.9/1.1 s (registerNaturesGrace). Ticks set nothing off.
local how={plain=true,rich=true,options=quiet,talents={starlightWrath=5,naturesGrace=1},crit=true}
local g=gaps(play(bare(60,how)),"Starfire");near(least(g),2.727,"Starfire in a row of critical strikes")
how={plain=true,rich=true,talents={eclipse=3,insectSwarm=1,naturesGrace=1},crit=true}
local log=play(bare(60,how));local short=0
for i=2,#log.cast do local a,b=log.cast[i-1],log.cast[i]
 if a.name=="Moonfire" and b.name=="Insect Swarm" and a.t>2 then near(b.t-a.t,1.227,"the cooldown after Moonfire");short=short+1 end end
assert(short>=2,short)
-- A Wrath lasts its two seconds when nothing but ticks struck critically in the three seconds before it began.
local p=bare(170,{plain=true,rich=true,options={noStarfire=true},talents={insectSwarm=1,naturesGrace=1},crit=false,change=function(p) p.spellCrit=30 end})
log=play(p);local calm=0
for i=2,#log.cast do local a,b=log.cast[i-1],log.cast[i]
 if a.name=="Wrath" and b.name=="Wrath" and a.t>0 then
  local struck,ticked=false,false
  for _,e in ipairs(log.landed) do if e.t>a.t-3.1 and e.t<=a.t then struck=struck or e.critical;ticked=ticked or e.name=="Moonfire burn" and e.amount>1.2*tick("moonfire",p) or e.name=="Insect Swarm burn" and e.amount>1.2*tick("insectSwarm",p) end end
  if not struck then near(b.t-a.t,2,"Wrath at "..a.t);if ticked then calm=calm+1 end end
 end
end
assert(calm>=5,calm)
''',
"Omen of Clarity":r'''
-- Twice a minute for the time of the cast, an instant a second and a half, haste aside; once in ten seconds at most. In Moonkin
-- Form twice as often, once in five (omen_of_clarity.go, forms.go). The next spell costs nothing, Wrath aside.
local function free(form)
 local count,seconds,last,gap=0,0,nil,99
 for seed=1,30 do
  local log=play(bare(170,{plain=true,rich=true,options=quiet,talents={moonkinForm=form or false},change=function(p) p.castSpeed=1.3 end}),seed)
  last=nil
  for _,c in ipairs(log.cast) do
   seconds=seconds+(c.name=="Starfire" and 3.5 or 2)
   if c.name=="Starfire" and c.cost==0 then count=count+1;if last then gap=math.min(gap,c.t-last) end;last=c.t end
   assert(c.name~="Wrath" or c.cost>0,"a free Wrath")
  end
 end
 return count/(seconds/60),gap
end
local plain,wait=free();local moon,wait2=free(1)
-- The cooldown of the effect hides some: a little under two and four.
assert(plain>1.4 and plain<2.05 and wait>9 and moon>2.6 and moon<4.05 and wait2>4.5 and wait2<9,plain.." "..wait.." "..moon.." "..wait2)
-- Without it, no Starfire is free: its price is the one of the row, less Moonglow.
local log=play(bare(60,{plain=true,rich=true,options=quiet,talents={moonglow=3}}));local paid=0
for _,c in ipairs(only(log.cast,"Starfire")) do if c.cost>0 then near(c.cost,315*.75,"price of Starfire");paid=paid+1 end end;assert(paid>8)
''',
# ---- mana
"mana":r'''
-- Spirit gives a quarter of itself each second for its first fifty points and an eighth beyond, nothing for five seconds after
-- a payment, save the half of Reflection 3/3 (core/mana.go, reflection).
local function flow(reflection)
 -- Wrath alone: Clearcasting pays no other spell, and a spell that costs nothing would let the five seconds pass.
 local p=bare(60,{plain=true,options=with(quiet,{noStarfire=true}),talents={reflection=reflection or false},change=function(p) p.mana=1e5;p.mp5=0;p.spirit=250 end})
 near(p.castingRegen,reflection and .5 or 0,"Reflection")
 local log,before=play(p),nil
 for _,e in ipairs(log.spend) do
  if before and e.t>1 and before.left<1e5-2000 then
   local ticks=math.floor(e.t*10+1e-6)/10-math.floor(before.t*10+1e-6)/10
   near(e.left+e.amount-before.left,ticks*(50/4+200/8)*p.castingRegen,"mana between two payments",1e-4)
  end
  before=e
 end
end
flow();flow(3)
''',
"Innervate":r'''
-- Under 40 % of the mana, for himself: five times the Spirit, whole while casting, for twenty seconds, once in six minutes, for
-- 5 % of the base mana (innervate.go). Under 80 % the potion of mana, under 70 % the rune, else the potion of spell damage.
local p=bare(400,{plain=true,talents={eclipse=3},change=function(p) p.mana=6000;p.mp5=0;p.spirit=250 end})
local log=play(p);local uses=only(log.cast,"Innervate");assert(#uses>=1 and uses[1].cost==math.floor(.05*p.baseMana+.5),#uses)
for i=2,#uses do assert(uses[i].t-uses[i-1].t>=360) end
local at=uses[1].t;local before
-- What comes back from a payment to the next: counted to the tenth of a second, and up to this very instant when the aura starts,
-- which changes the rate (core/mana.go).
local function tenth(t) return math.floor(t*10+1e-6)/10 end
local function between(a,b,rate,usual) return a>at+1e-9 and (tenth(b)-tenth(a))*rate or b>at+1e-9 and (at-tenth(at))*usual+(tenth(b)-at)*rate or 0 end
for _,e in ipairs(log.spend) do
 if e.t<at-1e-9 then assert(e.left+e.amount>=.4*6000-400,"later than it could at "..e.t) end
 if before and before.t>=at-1e-9 and e.t<=at+20 then
  near(e.left+e.amount-before.left,between(before.t,e.t,(50/4+200/8)*5,0),"mana under Innervate",1e-3)
 end
 before=e
end
-- Given to somebody else, it comes back for a fifth of its two effects with each point of Dreamstate, for nothing without it.
for points=0,5 do
 p=bare(400,{plain=true,talents={eclipse=3,dreamstate=points>0 and points or false,reflection=3},options={innervate="gift"},change=function(p) p.mana=6000;p.mp5=0;p.spirit=250 end})
 log=play(p);uses=only(log.cast,"Innervate");assert(#uses>=1,"never given");at,before=uses[1].t,nil
 local part,n=points/5,0
 for _,e in ipairs(log.spend) do
  if before and before.t>=at-1e-9 and e.t<=at+20 then
   near(e.left+e.amount-before.left,between(before.t,e.t,(50/4+200/8)*(1+4*part)*math.min(1,.5+part),(50/4+200/8)*.5),"mana with "..points.." points",1e-3);n=n+1
  end
  before=e
 end
 assert(n>=4,n)
end
-- The one of another Druid comes at 1000 mana (driveInnervates, sim/core/buffs/drivers.go), never while a part of his own runs, and
-- the strongest of two alone counts (InnervatesCategory). What comes back, in times what Spirit gives, between two payments of one
-- window: closer than five seconds, so that only what goes on while casting is seen. A payment after more than five counts the mana
-- up to its very instant, and so does the start of the window.
local function rates(log,spirit,from,to)
 local out,before,counted={},nil,0
 for _,e in ipairs(log.spend) do
  local upto=before and e.t-before.t>5 and e.t or tenth(e.t)
  if e.t>=from then upto=math.max(upto,from) end
  if before and before.t>from+1e-9 and e.t<to-1e-9 and e.t-before.t<5 and upto>counted then out[#out+1]=(e.left+e.amount-before.left)/(upto-counted)/spirit end
  before,counted=e,upto
 end
 assert(#out>0,"no payment between "..from.." and "..to);return out
end
local function other(mana,spirit,options)
 return play(bare(400,{plain=true,buffs={innervates=true},talents={eclipse=3,dreamstate=2,reflection=3},options=options,change=function(p) p.mana=mana;p.mp5=0;p.spirit=spirit end}))
end
local function lastLeft(log,at) local n;for _,e in ipairs(log.spend) do if e.t<=at+1e-9 then n=e.left end end;return n end
for _,how in ipairs({"never","gift","self"}) do
 log=other(6000,250,{innervate=how~="self" and how or nil})
 local mine,theirs=only(log.cast,"Innervate")[1],only(log.major,"Innervate")[1]
 assert(theirs and lastLeft(log,theirs.t)<=1000 and (how=="never")==(mine==nil),how)
 if mine then assert(theirs.t>=mine.t+20-1e-9,"two at once, "..how) end
 for _,v in ipairs(rates(log,50/4+200/8,theirs.t,theirs.t+20)) do near(v,5,"theirs, "..how,1e-3) end
 for _,v in ipairs(rates(log,50/4+200/8,theirs.t+20,400)) do near(v,.5,"after theirs, "..how,1e-3) end
end
-- With little mana theirs comes first. The share of the one that he then gives waits behind it, for what is left of its own time.
log=other(1500,100,{innervate="gift"})
local mine,theirs=only(log.cast,"Innervate")[1],only(log.major,"Innervate")[1]
assert(mine and theirs and mine.t>theirs.t and mine.t<theirs.t+20,"the share under theirs")
for _,v in ipairs(rates(log,50/4+50/8,theirs.t,theirs.t+20)) do near(v,5,"theirs above the share",1e-3) end
for _,v in ipairs(rates(log,50/4+50/8,theirs.t+20,mine.t+20)) do near(v,2.6*.9,"the share after theirs",1e-3) end
for _,v in ipairs(rates(log,50/4+50/8,mine.t+20,350)) do near(v,.5,"after both",1e-3) end
''',
"two kinds of potions":r'''
-- One potion in two minutes: of mana under 80 %, of spell damage above (47 for 30 s). The rune under 70 % (defaults.siml).
local p=bare(300,{plain=true,talents={eclipse=3},consumes={[13444]=true,[250937]=true,[12662]=true},change=function(p) p.mana=9000;p.mp5=0;p.spirit=250;p.sp=400 end})
local log=play(p);local mana,might,rune=only(log.major,"Major Mana Potion"),only(log.major,"Major Spellblasting Potion"),only(log.major,"Demonic Rune")
assert(#might>=1 and #mana>=1 and #rune>=1,#might.." "..#mana.." "..#rune)
local all={};for _,list in ipairs({mana,might}) do for _,m in ipairs(list) do all[#all+1]=m.t end end;table.sort(all)
for i=2,#all do assert(all[i]-all[i-1]>=120-1e-6,all[i]-all[i-1]) end
local function left(t) local n=9000;for _,e in ipairs(log.spend) do if e.t<=t+1e-9 then n=e.left end end;return n end
assert(left(might[1].t)>=.8*9000-1,"spell damage with little mana");assert(left(mana[1].t)<.8*9000 and left(rune[1].t)<.7*9000)
local during=0;for _,e in ipairs(only(log.landed,"Starfire")) do local on=e.t>might[1].t and e.t<might[1].t+30
 near(e.amount,hit("starfire",p)+(on and 47 or 0),"Starfire at "..e.t);if on then during=during+1 end end;assert(during>=2)
''',
"Judgement of Wisdom":r'''
-- 59 mana for half of the spells that land; ticks give nothing.
local got,all=0,0
for seed=1,10 do
 local log=play(bare(170,{plain=true,buffs={judgementOfWisdom=true},options={innervate="never"},talents={eclipse=3,insectSwarm=1},change=function(p) p.mana=1e5 end}),seed)
 for _,e in ipairs(log.landed) do if not e.name:find("burn") then all=all+1 end end
 for _,g in ipairs(log.gain) do near(g.amount,59,"mana");got=got+1 end
end
assert(math.abs(got/all-.5)<.05,got/all)
''',
# ---- his pieces
"idols":r'''
-- Each idol alone (item_idols.go): 33 points of spell damage for Moonfire, two seconds more for Insect Swarm, 5 % of Spirit, 35
-- mana for one Wrath in two that lands.
local base={plain=true,rich=true,talents={eclipse=3,insectSwarm=1},change=function(p) p.sp=400 end}
local function wearing(id) local how={};for k,v in pairs(base) do how[k]=v end;how.gear={[18]=id};return bare(60,how) end
local p=wearing(23197);local log=play(p)
near(only(log.landed,"Moonfire")[1].amount,hit("moonfire",p)+.15*33,"Moonfire with the idol of the Moon");near(only(log.landed,"Moonfire burn")[1].amount,tick("moonfire",p)+.13*33,"its tick")
near(only(log.landed,"Starfire")[1].amount,hit("starfire",p),"Starfire")
log=play(wearing(272430));local casts,ticks=only(log.cast,"Insect Swarm"),only(log.landed,"Insect Swarm burn")
local n=0;for _,e in ipairs(ticks) do if e.t>casts[1].t and e.t<=casts[2].t+1e-9 then n=n+1 end end;assert(n==7,n)
local a,b=wearing(249396),bare(60,base);assert(a.spirit==math.floor(b.spirit*1.05+1e-8) or math.abs(a.spirit-b.spirit*1.05)<=1,a.spirit.." "..b.spirit)
local got,sent=0,0
for seed=1,20 do log=play(wearing(249441),seed);for _,g in ipairs(log.gain) do near(g.amount,35,"mana of the idol");got=got+1 end;sent=sent+#only(log.landed,"Wrath") end
assert(math.abs(got/sent-.5)<.08,got/sent)
''',
"the idol of the Wild Court":r'''
-- A critical Wrath makes Insect Swarm last one second longer, three on a beast, never longer than a new one. An end between two
-- ticks deals a whole one (item_idols.go, dot.go).
local function swarm(mob,crit)
 local p=bare(60,{plain=true,rich=true,gear={[18]=278460},target={mob=mob},options={noMoonfire=true,noStarfire=true,innervate="never"},talents={insectSwarm=1},crit=crit})
 local log=play(p);local casts,ticks=only(log.cast,"Insect Swarm"),only(log.landed,"Insect Swarm burn")
 local first={};for _,e in ipairs(ticks) do if casts[2]==nil or e.t<=casts[2].t+1e-9 then first[#first+1]=e.t-casts[1].t end end
 return first,log,casts,p
end
local plain=swarm(6,nil);assert(#plain==6 and math.abs(plain[6]-12)<1e-9)
for mob,more in pairs({[6]=1,[1]=3}) do
 local ticks,log,casts,p=swarm(mob,true)
 -- The end, from the critical Wraths that landed while it lasted.
 local till=casts[1].t+12
 for _,e in ipairs(only(log.landed,"Wrath")) do local t=e.t+.01;if e.critical and t>casts[1].t and t<till and (not casts[2] or t<casts[2].t) then till=math.min(till+more,t+12) end end
 near(casts[1].t+ticks[#ticks],math.min(till,60),"the end on a creature "..mob,.02);assert(#ticks>6,#ticks)
 for _,e in ipairs(only(log.landed,"Insect Swarm burn")) do near(e.amount,tick("insectSwarm",p,1.5),"a whole tick") end
end
''',
"his sets":r'''
-- 200 mana once a minute for what the casts last (450608); three points of critical strike for Starfire (24480); four seconds
-- more for Insect Swarm (1301242). The necklace of the kelp: two points for Wrath and Starfire (24433).
local function sets(list,how) how.change=function(p) p.sets=list;p.sp=400;if how.points then p.spellCrit=how.points end end;return how end
local got,seconds=0,0
for seed=1,30 do
 local log=play(bare(170,sets({[185]=5},{plain=true,options={innervate="never"},talents={eclipse=3},change=true,mana=true})),seed)
 for _,g in ipairs(log.gain) do near(g.amount,200,"mana of the set");got=got+1 end
 for i=2,#log.cast do local c=log.cast[i];if c.t>0 then seconds=seconds+(c.name=="Moonfire" and 1.5 or c.name=="Wrath" and 2 or c.t-log.cast[i-1].t) end end
end
assert(math.abs(got/(seconds/60)-1)<.2,got/(seconds/60))
local log=play(bare(60,sets({[2114]=5},{plain=true,rich=true,talents={eclipse=3,insectSwarm=1}})))
local casts,n=only(log.cast,"Insect Swarm"),0;for _,e in ipairs(only(log.landed,"Insect Swarm burn")) do if e.t>casts[1].t and e.t<=casts[2].t+1e-9 then n=n+1 end end;assert(n==8,n)
-- Up to a hundred, every blow is critical; one spell that the piece does not name still fails.
local function plainly(name,points,pieces,neck)
 local n=0
 for seed=1,60 do
  local log=play(bare(60,{plain=true,rich=true,gear={[2]=neck},talents={starlightWrath=5},options={noStarfire=name=="Wrath"},crit=false,change=function(p) p.sets=pieces;p.spellCrit=points end}),seed)
  for _,e in ipairs(only(log.landed,name)) do if not e.critical then n=n+1 end end
 end
 return n
end
assert(plainly("Starfire",97,{[479]=5})==0 and plainly("Starfire",97,{[479]=4})>0 and plainly("Wrath",97,{[479]=5})>0)
assert(plainly("Starfire",98,{},19613)==0 and plainly("Wrath",98,{},19613)==0 and plainly("Moonfire",98,{},19613)>0 and plainly("Wrath",98,{})>0)
''',
"Revelation":r'''
-- 8 % after a plain hit, ticks aside: the next Wrath, Starfire or Moonfire strikes critically and takes the effect with it. Insect
-- Swarm leaves it, and its ticks (sim/common/forever/enchants.go, revelationDirectHits).
for _,name in ipairs({"Starfire","Wrath"}) do
 local crits,hits=0,0
 for seed=1,60 do
  local log=play(bare(120,{plain=true,rich=true,gear={[16]=944},ench={[16]=8217},talents={insectSwarm=1},options={noMoonfire=true,noStarfire=name=="Wrath"},crit=false,change=function(p) p.spellCrit=0 end}),seed)
  for _,e in ipairs(only(log.landed,name)) do if e.critical then crits=crits+1 else hits=hits+1 end end
 end
 assert(math.abs(crits/hits-.08)<.014,name.." "..crits/hits)
end
-- Hurricane: each second is a spell of its own. It rolls the enchant on the first enemy that it lands on, and the next second
-- strikes everybody critically, then the effect is gone: 8 seconds in 108 (OncePerCast, sim/common/forever/enchants.go).
local r=E.Run(bare(170,{plain=true,rich=true,gear={[16]=944},ench={[16]=8217},options={noMoonfire=true,noSwarm=true},target={count=6},crit=false,change=function(p) p.spellCrit=0 end}),60,3).abilities.Hurricane
assert(r.casts>5 and math.abs(r.crits/(r.crits+r.hits)-.08/1.08)<.008,r.crits/(r.crits+r.hits))
''',
"other pieces":r'''
-- The Moonshadow Stave sends one bolt of 91 a time, arcane or shadow (items_weapons.go). What burns around its wearer reaches
-- nobody at twenty yards: the flask, the lighter and the cloak are never used (RadiusMax). His bolts and bombs take Naturalist,
-- those of arcane and nature the form as well.
local plain=bare(170,{plain=true,rich=true,gear={[16]=22458}});local arcane,shadow=0,0
local r=E.Run(plain,40,1).abilities["Moonshadow Stave"];near(r.dmg/r.hits,91,"one bolt")
local both=E.Run(bare(170,{plain=true,rich=true,gear={[16]=22458},talents={naturalist=5,moonkinForm=1}}),200,1).abilities["Moonshadow Stave"]
near(both.dmg/both.hits,91*1.1*1.05,"a bolt with Naturalist and the form",.01)
for id,slot in pairs({[744]=13,[13171]=13,[14134]=15}) do assert(DeltaSimCatalog.items[id],id)
 local r=E.Run(bare(100,{plain=true,rich=true,gear={[slot]=id}}),2,1).abilities[DeltaSimCatalog.items[id].name];assert(r==nil or r.casts==0,id) end
local function bomb(talents) local a=E.Run(bare(170,{plain=true,rich=true,consumes={[260814]=true},talents=talents}),300,1).abilities["SAF-T Clever Dynamite"];return a.dmg/a.hits end
near(bomb({naturalist=5})/bomb({}),1.1,"a bomb with Naturalist")
-- Linken's Boomerang takes half a second to throw, whatever the haste, and its blow meets the armor that two Sunder Armor and the
-- curse leave as it leaves the hand, after the 8 points of Gift of Arthas (CastTimeMs, core/spell_resistances.go).
local how={plain=true,rich=true,gear={[13]=11905},options=with(quiet,{noStarfire=true}),target={sunder=true,curseOfRecklessness=true,giftOfArthas=true,armor=3731}}
local log=play(bare(100,how));local use=only(log.major,"Linken's Boomerang")[1];local late=0
local wraths=only(log.cast,"Wrath")
for i=3,#wraths do local gap=wraths[i].t-wraths[i-1].t;if math.abs(gap-2)>1e-6 then near(gap,2.5,"Wrath after the boomerang");late=late+1 end end;assert(use and late==1,late)
local r=E.Run(bare(100,how),400,1).abilities["Linken's Boomerang"];near(r.dmg/r.hits,(150+8)*5500/(5500+3731-505-900),"the blow of the boomerang",.02)
''',
"Nature's Swiftness":r'''
-- Out of his form only: the next Wrath takes no time, once in three minutes (natures_swiftness.go).
local log=play(bare(200,{plain=true,rich=true,talents={naturesSwiftness=1}}));local uses=only(log.major,"Nature's Swiftness")
assert(#uses==2 and uses[2].t-uses[1].t>=180-1e-6)
local quick=0;for i=2,#log.cast do local a,b=log.cast[i-1],log.cast[i];if b.name=="Wrath" and math.abs(b.t-uses[1].t)<4 and b.t-a.t<1.6 then quick=quick+1 end end
log=play(bare(200,{plain=true,rich=true,talents={naturesSwiftness=1,moonkinForm=1}}));assert(#only(log.major,"Nature's Swiftness")==0)
''',
# ---- several enemies
"several enemies":r'''
-- Moonfire then Insect Swarm on each of the first four, one after the other. From five on, Hurricane: ten seconds, a blow a second
-- on everybody; with four, once both burn on all of them (defaults.siml, hurricane.go).
local function several(count,how) how=how or {};how.plain,how.rich,how.target=true,true,{count=count};how.talents=how.talents or {eclipse=3,insectSwarm=1};return play(bare(60,how)) end
local log=several(3);assert(#only(log.cast,"Hurricane")==0)
local first={};for i=2,8 do first[#first+1]=log.cast[i].name end
local moons,swarms=0,0;for _,name in ipairs(first) do if name=="Moonfire" then moons=moons+1;assert(swarms==0) elseif name=="Insect Swarm" then swarms=swarms+1 end end
assert(moons==3 and swarms==3,table.concat(first," "))
log=several(8);assert(#only(log.cast,"Moonfire")<=1 and #only(log.cast,"Insect Swarm")==0)
local blows,together=only(log.landed,"Hurricane"),{};for _,e in ipairs(blows) do if e.amount>0 then local k=string.format("%.3f",e.t);together[k]=(together[k] or 0)+1 end end
local n=0;for k,v in pairs(together) do n=n+1;assert(v==8,v.." at "..k) end;assert(n>=45,n)
local casts=only(log.cast,"Hurricane");for i=2,#casts do local d=casts[i].t-casts[i-1].t;assert(d>=10-1e-6 and d<10.7,d) end
log=several(4,{talents={eclipse=3,insectSwarm=1,naturesSplendor=1}});casts=only(log.cast,"Hurricane");assert(#casts>=1,"no Hurricane on four")
for _,name in ipairs({"Moonfire","Insect Swarm"}) do local k=0;for _,c in ipairs(only(log.cast,name)) do if c.t<casts[1].t then k=k+1 end end;assert(k==4,name.." "..k) end
''',
"Hurricane":r'''
-- 132 and 3 % of the spell power a blow, with Genesis, Naturalist and the form; haste brings the blows closer and keeps the ten
-- seconds: as many blows as periods that fit, rounded (hurricane.go).
local p=bare(60,{plain=true,rich=true,target={count=6},talents={genesis=5,naturalist=5,moonkinForm=1},change=function(p) p.sp=400 end})
local log=play(p);local e;for _,q in ipairs(only(log.landed,"Hurricane")) do if q.amount>0 then e=e or q end end
near(e.amount,(132+.03*400)*1.1*1.1*1.1,"a blow of Hurricane")
p=bare(60,{plain=true,rich=true,target={count=6},change=function(p) p.castSpeed=1.3 end});log=play(p)
local casts,times=only(log.cast,"Hurricane"),{};for _,q in ipairs(only(log.landed,"Hurricane")) do if q.amount>0 and q.t>casts[1].t and q.t<casts[2].t+1e-9 then times[q.t]=true end end
local n=0;for _ in pairs(times) do n=n+1 end;assert(n==13,n)
''',
# ---- what the player decides
"the full raid":r'''
-- The button puts on what his page drinks, eats and throws, and an oil on the staff; nothing without it. Two potions stand side
-- by side, one of each kind.
local index;for i,b in ipairs(DeltaSimPresets) do if b.name=="DRUID.balance" and b.tier=="pre" then index=i end end
local b=M.preset(index,false,"Tauren");M.prepareRaid(b,true)
for _,id in ipairs({13512,13933,13454,250343,250337,250341,8423,12662,13444,250937,260814}) do assert(b.consumes[id],id) end
assert(b.buffs.moonkinAura and b.buffs.judgementOfWisdom and b.buffs.markOfTheWild and b.stones[16]==20750 and b.autoRaid)
local p=M.build(b,{duration=30,durationVariation=0});assert(#p.warnings==0 and p.potion==13444 and p.drink==250937 and p.rune==12662 and p.bomb,p.warnings[1])
M.toggleFood(b,250936);assert(b.consumes[250936] and b.consumes[13444] and not b.consumes[250937])
M.prepareRaid(b,false);assert(not next(b.consumes) and not next(b.stones) and b.buffs.markOfTheWild and not b.buffs.moonkinAura)
-- His own aura counts once, with the raid's or without.
local function crit(buff,form) local z=M.preset(index,false,"Tauren");z.loose=true;z.buffs={[buff or 1]=buff and true or nil};z.talents.moonkinForm=form;return M.build(z,{duration=30}).spellCrit end
near(crit(nil,1),crit("moonkinAura",1),"his aura");near(crit(nil,1)-crit(nil,nil),3,"three points");near(crit("moonkinAura",nil),crit("moonkinAura",1),"without his form")
-- Leader of the Pack and the chair of a camp are the same aura: the strongest alone (TestGeneratedCritAurasShareOneCategory).
near(crit(nil,1),crit("leaderOfThePack",1),"Leader of the Pack");near(crit(nil,1),crit("campChair",1),"the chair");near(crit("campChair",nil)-crit(nil,nil),2,"the chair alone")
''',
"habits":r'''
-- Each habit that a player gives up takes its spell away, and nothing else plays it. The book gives Starfire its last rank.
local index;for i,b in ipairs(DeltaSimPresets) do if b.name=="DRUID.balance" and b.tier=="pre" then index=i end end
local flags={noMoonfire={"Moonfire",1},noSwarm={"Insect Swarm",1},noStarfire={"Starfire",1},innervate={"Innervate",1},noHurricane={"Hurricane",6}}
for flag,q in pairs(flags) do
 local t=M.copy(M.target);if q[2]>1 then t.count=q[2] end
 local set={duration=300,durationVariation=0,target=t}
 local b=M.preset(index,true,"Tauren");local a=E.Run(M.build(b,set),8,1).abilities[q[1]]
 b.options[flag]=flag~="innervate" or "never";local z=E.Run(M.build(b,set),8,1).abilities[q[1]]
 assert(a and a.casts>0,flag..": "..q[1].." is never cast");assert(not z or z.casts==0,flag)
end
local p=bare(60,{plain=true,rich=true,options={bookStarfire=true},talents={eclipse=3},change=function(p) p.sp=400 end})
local log=play(p);near(only(log.landed,"Starfire")[1].amount,533+400,"Starfire of the book");near(only(log.cast,"Starfire")[1].cost,340,"its price")
''',
"the list of a player":r'''
-- What the player can switch off: Insect Swarm only when he knows it, Hurricane from four enemies on.
local D=DeltaSimClasses.active.combat
local function keys(talents) local t={};local function one(key) return {key=key} end;for _,o in ipairs(D.habits({talents=talents,options={}},one,one)) do t[#t+1]=o.key end;return table.concat(t," ") end
DeltaSimDB=DeltaSimDB or {};DeltaSimDB.target={count=1}
assert(keys({insectSwarm=1})=="noMoonfire noSwarm noStarfire innervate bookStarfire",keys({insectSwarm=1}))
DeltaSimDB.target={count=4};assert(keys({})=="noMoonfire noStarfire innervate noHurricane bookStarfire",keys({}));DeltaSimDB.target=nil
''',
}
def rules(*names):
    vm=fights()
    for name,code in RULES.items():
        if not names or name in names:vm.execute(code,name=name)
    print("Rules:",len(RULES),"of them, one fight each, event by event: "+", ".join(RULES)+" OK")

# ---- the numbers of DruidCombat.lua, written by hand, against the spell rows of the pinned revision
WORDS=dict(mage.WORDS,DURATION="longer")
# These two raise every spell of a school, not the spells of a list: the passive of the form is a row of its own.
WHOLE={"naturalist":None,"moonkinForm":24905}
def numbers():
    """Damage, prices, clocks, talents, auras, idols and sets: each number is the one of its row, each link the one of a mask."""
    if not (mage.FOREVER/"sim/core/spelldata/spells_auto_gen.go").exists():print("Numbers: no .ref/forever here, nothing compared");return
    R=mage.Rows();X=fights().globals().DeltaSimCasters;C=X["class"];seen=0;wrong=[]
    def same(what,have,want):
        nonlocal seen;seen+=1
        if abs((have or 0)-(want or 0))>2e-5*max(1,abs(want or 0)):wrong.append((what,have,want))
    def among(what,v,values):
        nonlocal seen;seen+=1;values=list(values)
        if not any(abs(abs(v)-abs(w))<.006 for w in values):wrong.append((what,v,values[:6]))
    spells=mage.lua(C.spells)
    for key,s in spells.items():
        i=s["id"];price=(re.search(r"Powers: \[\]Power\{\{(.*?)\}",R.rows[i]) or ["",""])[1]
        for e in R.effects(i):
            if R.kind(e)[0]=="SCHOOL_DAMAGE":
                for field,want in dict(base=R.base(e),gain=R.gain(e),spread=R.number(e,"Variance"),coef=R.number(e,"SPCoef")).items():same((key,field),s.get(field),want)
            elif R.kind(e)[1]=="PERIODIC_DAMAGE":
                period=R.number(e,"PeriodMs")/1000;d=s.get("dot",{})
                for field,want in dict(tick=R.base(e)+R.gain(e),coef=R.number(e,"SPCoef"),period=period,count=round(R.of(i,"DurationMs")/1000/period)).items():same((key,"dot",field),d.get(field),want)
        same((key,"cost"),s.get("cost"),R.number(price,"Cost"));same((key,"share"),s.get("share"),R.number(price,"CostPct"))
        same((key,"cast"),s.get("cast"),max(0,R.of(i,"CastTimeMs"))/1000);same((key,"speed"),s.get("speed"),R.of(i,"Speed"))
        same((key,"cd"),s.get("cd"),R.of(i,"CooldownMs","CategoryCooldownMs")/1000)
        for field,word in (("gcd","GCDMs"),("dur","DurationMs")):
            if field in s:same((key,field),s[field],R.of(i,word)/1000)
    # ---- talents: the points of each rank, then the spells that the mask of each effect names
    have=mage.lua(C.talents);reach=set();mine={(k,f,t,n) for k,s in spells.items() for f,ts in s.get("talents",{}).items() for t,n in ts.items()}
    for t in (t for tree in json.loads((mage.FOREVER/"ui/sim/talents/trees/druid.json").read_text(encoding="utf-8")) for t in tree["talents"]):
        i,key=WHOLE.get(t["fieldName"]) or t["spellId"],t["fieldName"];curve=R.curves.get(i,[])
        for n,values in enumerate(have.get(key,[]),1):
            for r,v in enumerate(values):
                if key=="moonkinForm":among((key,n,r+1),v,R.points(i))
                else:same((key,n,r+1),v,curve[n-1][r] if n<=len(curve) else R.points(i)[n-1])
        for n,e in enumerate(R.effects(i),1):
            field=WORDS.get(R.ops.get(int(R.number(e,"Misc")))) if R.kind(e)[1] in ("ADD_PCT_MODIFIER","ADD_FLAT_MODIFIER") else None
            family,bits=R.mask(e)
            for name,s in spells.items():
                f,b=R.mask(R.head(s["id"]))
                if field and f==family and any(b.get(w,0)&v for w,v in bits.items()):reach.add((name,field,key,n))
    linked={q for q in mine if q[2] not in WHOLE}
    assert not linked-reach,linked-reach
    # What the masks name beside: the cast of Hurricane hurts nobody and its blows cost nothing, and the engine plays Nature's
    # Swiftness by itself.
    beside=reach-linked;assert beside=={("hurricane","bonus","vengeance",1),("hurricane","direct","genesis",2),("hurricaneTick","cost","moonglow",1),("wrath","cast","naturesSwiftness",1)},beside
    for key,s in spells.items():
        for field,strikes in (("direct",s.get("base")),("ticks","dot" in s)):
            assert set(s.get("talents",{}).get(field,{}))&set(WHOLE)==(set(WHOLE) if strikes else set()),(key,field)
    # ---- auras, idols, the necklace, the steps of his sets
    for key,a in mage.lua(C.auras).items():
        i=a["id"]
        for field,want in dict(dur=R.of(i,"DurationMs")/1000,stacks=R.of(i,"MaxStack","ProcCharges"),cd=R.of(i,"CooldownMs","CategoryCooldownMs")/1000,ppm=R.of(i,"RPPM"),icd=R.of(i,"ICDMs")/1000).items():
            if field in a:same((key,field),a[field],want)
        for v in a.get("e",[]):among((key,"points"),v,(p for j in R.near(i) for p in R.points(j)))
    steps=[(i,n,e) for i,rows in mage.lua(C.steps).items() for n,e in rows.items()]
    for what,e in list(mage.lua(C.pieces).items())+[("set %d %d"%(i,n),e) for i,n,e in steps]:
        rows=R.near(*[e[k] for k in ("id","spell") if k in e]);points=[p for j in rows for p in R.points(j)]
        for word in ("crit","moonfire","spi","mana","starfire","extends","beast"):
            if word in e:among((what,word),e[word],points+[p/1000 for p in points])
        if "swarm" in e:among((what,"swarm"),1000*e["swarm"],points)
        if "chance" in e:same((what,"chance"),e["chance"],R.of(e["id"],"ProcChance")/100)
    bounty=mage.lua(X.bonuses[185])[5];assert mage.lua(X.bonuses[1667])[4]==bounty
    same(("bounty","ppm"),bounty["ppm"],R.of(bounty["id"],"RPPM"))
    for v in bounty["mana"]:among(("bounty","mana"),v,(v for j in R.near(bounty["id"],bounty["spell"]) for v in R.sums(j)))
    assert not wrong,wrong
    print("Numbers:",seen,"numbers of DruidCombat.lua as in the spell rows of WoWSims, and",len(linked),"links between a talent and a spell OK")

# ---- the pages at level 60
PAGES='''
local token,role,level="DRUID","balance",60
start();R=S.roles;W,B,P=S.workshop,S.bench,S.planner
-- The client knows one of the names: it comes before that of Texts.lua.
C_Spell=C_Spell or {};local ask=C_Spell.GetSpellName
C_Spell.GetSpellName=function(id) return id==9876 and "Feu stellaire du client" or ask and ask(id) or nil end
S.state.talentString=learn(role,60);dress(60);reread();open()
assert(S.engine=="caster" and S.mana==S.class.combat and S.mana.caster and S.unit=="DPS" and not S.ep and not S.facts.available() and R.now.key==role,tostring(S.engine))
S.context.write(DeltaSimDB,"dungeon");S.changed();DeltaSimDB.iterations=100
-- What a sentence must never say to somebody who fights with spells, whatever the page.
local never={"dans le dos","de dos","coups blancs","coups automatiques","main droite et","poison","Voleur","Chasseur","Paladin","%f[%a]Mage%f[%A]","familier","Sceau","Débiter","Embuscade","combo","Attaque pernicieuse",
 "Cri de guerre","Force de la terre","Grâce aérienne","Marque de mort","à la mêlée","DeltaSim ne simule pas","%%[sd]","%f[%a]nil%f[%A]","%f[%a]nan%f[%A]"}
local seen={}
function screen(where)
 S.Draw();assert(not S.lastDrawError,where..": "..tostring(S.lastDrawError));mockDrain(200000);S.Draw();assert(not S.lastDrawError,where..": "..tostring(S.lastDrawError))
 local all={}
 for _,c in ipairs(S.layout()) do for _,text in ipairs({c.text or false,c.tip or false,c.nativeTip or false}) do if text then
  text=tostring(text):gsub("|T.-|t",""):gsub("|cff%x%x%x%x%x%x",""):gsub("|r",""):gsub("Chasseur corrompu","");all[#all+1]=text -- one of the bosses
  for _,word in ipairs(never) do assert(not text:find(word),where..": "..word.." in "..text) end
  -- A key that has no sentence shows itself.
  for word in text:gmatch("%f[%a]%l+%.%a[%a%d%.]*") do assert(not word:find("^%l+%.%l+$") or DeltaSim.texts[word]==nil and not word:find("^play") and not word:find("^source") and not word:find("^bonus") and not word:find("^relic"),where..": the key "..word) end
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
E.navigate(3);screen("fight");says("fight","Feu stellaire du client","Colère","Éclat lunaire","Essaim d’insectes","10 Puissance des sorts","que tu attaques à distance")
-- Each source has its picture.
for _,name in ipairs({"Starfire","Wrath","Moonfire","Insect Swarm","Hurricane","Innervate"}) do assert(S.mana.icon(name,S.sheet),name) end
S.context.write(DeltaSimDB,"solo");S.changed();screen("solo fight");S.context.write(DeltaSimDB,"dungeon");S.changed()
-- The five rooms of the workshop.
for _,q in ipairs({{"pieces",18},{"pieces",16},{"talents"},{"prep"},{"target"},{"sets"}}) do E.lab(q[1],q[2]);screen(q[1]..tostring(q[2] or "")) end
-- His idols are compared by fights, and each one says what it does.
E.lab("pieces",18);screen("idols");says("idols","Idole")
for id in pairs(DeltaSimCasters.class.pieces) do assert(S.texts["relic."..id] and DeltaSimEffectInfo.tips[id]==S.texts["relic."..id],id) end
local measured=0;for _,q in ipairs(W.rooms.pieces.rows) do if q.value and q.value.margin then measured=measured+1 end end;assert(measured>=5,measured)
for _,aspect in ipairs({"enchant","stone"}) do E.lab("pieces",16);W.rooms.pieces.pick(16,aspect);screen(aspect) end
says("stone","dégâts des sorts","mana / 5 s");assert(not seen.stone:find("dégâts de l’arme",1,true))
E.lab("prep");for _,part in ipairs({"group","drink","enemy"}) do W.rooms.prep.part=part;screen("prep "..part) end
says("prep group","Infusion de puissance","Jugement de sagesse","Aura de sélénien");says("prep drink","dégâts des sorts");says("prep enemy","Malédiction des éléments")
assert(not seen["prep enemy"]:find("Fracasser",1,true))
-- An elixir of nature is offered, those of fire and of shadow are not.
W.rooms.prep.part="drink";screen("prep drink");local offered={};for _,q in ipairs(W.rooms.prep.rows) do offered[q.id]=true end
assert(offered[250343] and offered[250937] and offered[13444] and not offered[21546] and not offered[9264])
E.lab("target");says("target","Ratés des sorts","Critique des sorts","Éclat lunaire","Essaim d’insectes","Feu stellaire","Innervation","Sur toi","À un autre","Jamais","Feu stellaire rang 7 appris")
-- Each habit can be changed and comes back.
local list=W.rooms.target.switches()
assert(#list==5,#list)
W.fight(function(d) d.target.count=6 end);screen("several enemies");says("several enemies","Ouragan");list=W.rooms.target.switches();assert(#list==6)
for _,o in ipairs(list) do
 assert(S.texts["play."..o.key] and S.texts["play."..o.key.."Tip"],o.key)
 for _,v in ipairs(o.values or {{true}}) do
  W.change(function(b) if o.values then o.write(b,v[1]) else b.options[o.key]=v[1] end end);assert(S.sheet.options[o.key]==v[1]);screen("habit "..o.key..tostring(v[1]));W.reset()
 end
end
W.fight(function(d) d.target.count=nil end)
-- The searches: talents, habits, the best outfit of the bags, the outfit to aim for, what another place gives.
E.lab("talents");W.rooms.talents.show("best");S.search.start("talents");screen("best talents");assert(S.search.found("talents"),"no answer about talents")
W.rooms.talents.show("models");screen("known builds")
for _,q in ipairs(W.rooms.talents.rows) do assert(q.name=="Tes talents" or q.name=="Équilibre",q.name) end
W.rooms.talents.show("races");screen("races");says("races","Tauren","Elfe de la nuit","Skyborne");assert(not seen.races:find("Gnome",1,true));W.rooms.talents.show("trees")
E.lab("target");W.rooms.target.tune=true;S.search.start("habits");screen("best habits");assert(S.search.found("habits"),"no answer about habits");W.rooms.target.tune=nil
E.lab("sets");W.rooms.sets.view="best";P.run();screen("best outfit");assert(#S.outfit.results>0)
W.rooms.sets.view="list";W.rooms.sets.models=true;screen("models")
local n=0;for _,q in ipairs(W.rooms.sets.rows) do if q.model then n=n+1;assert(q.name:find("Équilibre"),q.name) end end;assert(n==2,n)
E.navigate(2);G.ask();n=0;while G.awake and n<60000 do advance();n=n+1 end;screen("places");assert(G.ready and #G.places>4,#G.places);says("places","DPS")
for i=1,4 do E.navigate(4);E.settings=i;screen("settings "..i) end
-- A real fight beside the simulation. He has no burst to be reminded of: an Innervate that he never used can be somebody's.
S.state.reviews={{at=1,dps=500,total=500*94,duration=94,label="Un boss",casts={[9876]=30},spells={[9876]=500*94}}};S.review.choose(1);E.navigate(3);E.real=true;S.review.compare();mockDrain(400000);screen("real fight");assert(not seen["real fight"]:find("Aucune utilisation observée",1,true));E.real=nil
-- The sets that change a spell say it, a summoner that nobody measured stays open.
local d=S.describe
assert(DeltaSimProfiles.partialItem(14023) and not DeltaSimProfiles.partialItem(272430) and not DeltaSimProfiles.partialItem(22397) and not DeltaSimProfiles.partialItem(19613))
local text=d.sets({[2114]=5},280998);assert(text:find("Essaim d’insectes dure 4 s de plus",1,true) and text:find("1 % toucher des sorts",1,true) or text:find("toucher des sorts",1,true),text)
assert(d.sets({[185]=5},16706):find("200 points de mana",1,true) and d.sets({[479]=5},19838):find("critique pour Feu stellaire",1,true))
-- Every command of the chat.
for _,c in ipairs({"","sacs","banque","butin","objectifs","combat","bilan","atelier","talents","preparation","boss","tenue","favoris","enchants","contexte solo","contexte donjon","contexte","verdict 17068","verdict 1","oublis","quetes",
 "role","role auto","points","stats","dps","favori 17068","run","poison mh ip6","debug","aide","reset"}) do
 printed={};SlashCmdList.DELTASIM(c);mockDrain(100000)
 for _,line in ipairs(printed) do for _,word in ipairs(never) do assert(c:find("poison") or not line:find(word),c..": "..line) end end
end
-- The two roles that nothing fights for keep their statistics and their points, without a DPS anywhere, and the same number is
-- there when he comes back. The cat has fights of his own (tests/cat.py).
S.auto.set(false);S.seed=234;S.stop();S.simulate(false,true);mockDrain(200000);local dps=S.results.dps
for name,points in pairs({bear=true,restoration=false}) do
 R.choose(name);mockDrain(100000)
 assert(not S.engine and not S.mana and (S.ep~=nil)==points and S.unit==(points and "pts" or "") and not S.sheet.engine,name)
 for page=1,5 do
  E.navigate(page);mockDrain(60000);S.Draw();assert(not S.lastDrawError,S.lastDrawError)
  for _,c in ipairs(S.layout()) do for _,word in ipairs({c.text or "",c.tip or ""}) do assert(not word:find("DPS",1,true) or word:find("Équilibre",1,true) or word:find("Chat",1,true),name.." "..page.." "..word) end end
 end
end
R.choose(nil);mockDrain(100000);assert(S.engine=="caster" and S.unit=="DPS" and S.sheet.engine=="caster" and S.sheet.autoRaid and R.now.key=="balance")
S.context.write(DeltaSimDB,"dungeon");S.changed();S.seed=234;S.stop();S.simulate(false,true);mockDrain(200000);assert(math.abs(S.results.dps-dps)<1e-6,S.results.dps.." after "..dps)
-- WoWSims publishes weights for him: his points are one click away in the settings, on every page, and the fights come back.
S.toggleMode(true);mockDrain(100000);assert(S.ep and S.unit=="EP" and S.engine=="caster",S.unit)
for page=1,5 do E.navigate(page);screen("points "..page) end;says("points 3","D’où vient ton score","Score de toucher","Dégâts des sorts")
S.toggleMode(false);mockDrain(100000);assert(not S.ep and S.unit=="DPS");S.seed=234;S.stop();S.simulate(false,true);mockDrain(200000);assert(math.abs(S.results.dps-dps)<1e-6,S.results.dps.." after the points")
S.auto.set(true);mockEvent("PLAYER_LOGOUT")
'''
def pages():
    """Everything a level 60 Balance Druid opens: names of spells, idols, his habits, the searches, and the three other roles."""
    import classes
    vm=classes.session("DRUID",60)
    vm.execute(PAGES,name="pages")
    # The sheet comes back at the next login, with the fights.
    again=classes.session("DRUID",60,vm.eval("serialize(DeltaSimDB)"))
    again.execute('start();assert(S.engine=="caster" and S.roles.now.key=="balance" and S.sheet and not S.sheet.fallback)')
    # Talents that nobody can read name the usual role of the class, a cat with his usual build. A Balance chosen by hand gets a
    # build of his own.
    blind=classes.session("DRUID",60)
    blind.execute('''
start();R=S.roles;assert(S.live.fallback and R.now.key=="cat" and S.engine=="mana" and S.class.builds[S.live.fallback].style=="cat",R.now.key)
R.choose("balance");mockDrain(60000);S.read(true)
assert(S.engine=="caster" and S.live.fallback and DeltaSimCharacter.TalentString(S.live.talents)==S.class.builds[1].code)
local p=S.profile();local said;for _,w in ipairs(p.warnings) do said=said or w:find("Équilibre",1,true) end;assert(not p.error and said,"the stand-in is not said")''')
    print("Pages of a level 60 Druid: five pages, five rooms, idols, every habit, the searches, a real fight, the three other roles, unreadable talents OK")
def arrival():
    """From 59 to 60: statistics and the fights to come, then fights with the whole sheet."""
    import classes
    vm=classes.session("DRUID",59)
    vm.execute('''
local token,level="DRUID",59
start();S.state.talentString=learn("balance",59);dress(59);reread();open()
assert(S.roles.now.key=="balance" and not S.engine and not S.mana and S.facts.available() and S.unit=="" and S.roles.fights())
-- What a piece will be worth at level 60, with the talents of the destination: a number and its margin.
DeltaSimDB.duration,DeltaSimDB.durationVariation=15,0
local mine;for _,b in ipairs(H.builds()) do if b.role=="balance" then mine=mine or b end end
H.choose(mine);settle();assert(H.applies() and H.now and H.now.ref and not H.now.ref.error and H.now.ref.sp,tostring(H.lastError))
local later=0;for _,item in ipairs(S.loot.bags) do local v=S.verdict.current(item);assert(v.method=="facts" and not v.delta);if v.ahead then later=later+1;assert(v.ahead.row.unit=="DPS" and v.ahead.row.margin) end end
assert(later>0,"no answer for level 60");H.choose(nil)
levelUp(60);settle();S.state.talentString=learn("balance",60);reread()
assert(S.engine=="caster" and S.mana and S.unit=="DPS" and S.sheet.engine=="caster" and not S.facts.available(),tostring(S.engine))
S.simulate(false,true,true);mockDrain(200000);assert(S.results and S.results.dps>100)
-- A bear reaches level 60 with his points, as before.
S.roles.choose("bear");mockDrain(60000);assert(not S.engine and S.ep and S.unit=="pts")
''',name="arrival")
    print("From level 59 to 60: answers for later, then the fights begin OK")

if __name__=="__main__":
    import parallel
    jobs=[(n,()) for n in ("statistics","numbers","rules","arrival","pages")]
    wanted=[a for a in sys.argv[1:] if not a.startswith("-") and not a.endswith(".zip")]
    parallel.run("druid",[j for j in jobs if not wanted or j[0] in wanted])
    print("Druid OK")
