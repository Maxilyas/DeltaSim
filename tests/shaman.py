"""The Shaman who casts: his statistics digit for digit, the rules of his spells and totems, his pages at level 60. See
docs/CHAMAN.md.

python tests/shaman.py                everything that needs only the files of the addon, and the numbers of ShamanCombat.lua
                                      against the spell rows of WoWSims when .ref/forever is there
python tests/shaman.py rules pages    only these parts

Each rule is checked on one fight played event by event (E.trace), against the number of the spell rows or of the Go code
of the pinned revision, whose file is named beside it: sim/shaman, unless said. tests/mage.py checks what every class that
casts shares: misses, potions, mana, Judgement of Wisdom."""
import json,re,sys
import casters,mage,modules
FIGHT=mage.FIGHT+r'''
A=C.auras
rich={rich=true}
-- The options that leave one spell, cast again and again.
bolts={noFlame=true,noChain=true,noMastery=true,noFireTotem=true,noSpring=true,noGroupTotems=true,noTide=true,noWater=true}
quiet={lightningOverload=false,elementalFocus=false,concussion=false}
function with(...) local out={};for _,t in ipairs({...}) do for k,v in pairs(t) do out[k]=v end end;return out end
function without(t,...) local out=with(t);for _,k in ipairs({...}) do out[k]=nil end;return out end
-- The shortest time between a cast of this name and the one before, once the fight has begun.
function gap(log,name)
 local least=99
 for i=2,#log.cast do if log.cast[i].name==name and log.cast[i-1].t>0 then least=math.min(least,log.cast[i].t-log.cast[i-1].t) end end
 return least
end
function power(p) p.sp=400 end
function whole(v,what) near(v,math.floor(v+.5),what,1e-6) end
'''
def fights():
    vm=modules.load("SHAMAN");vm.execute(FIGHT,name="tests/shaman.py");return vm

def statistics():
    """Every sheet of the references: Intellect, Spirit, Stamina, mana, health, power, hit, crit, haste, to the last digit."""
    vm=casters.load("SHAMAN");n=0
    # WoWSims swings Headmaster's Charge five seconds before the fight, so its sheet does not hold it; the addon's does.
    vm.execute("charge=DeltaSimCasters.buffs.headmastersCharge")
    fields=dict(intellect=3,spirit=13,stamina=2,mana=30,mp5=31,sp=5,pierce=12,maxHealth=29)
    for kind in ("","varied","multi","gear"):
        for x in casters.cases("SHAMAN",kind):
            vm.execute("DeltaSimCasters.buffs.headmastersCharge=%s"%("{}" if x["Gear"]["items"][14].get("id")==13937 else "charge"))
            p=casters.profile(vm,"SHAMAN",x);s,q=x["Stats"],x["Pseudo"]
            want={k:s[i] for k,i in fields.items()}|dict(spellHit=q[13],spellCrit=q[15],castSpeed=q[19]*(1+s[19]/1000))
            have={k:p[k] for k in want}|{k:p.power[k] for k in ("fire","nature","frost")}
            want|=dict(fire=s[7],nature=s[10],frost=s[8])
            assert all(abs(have[k]-v)<1e-6 for k,v in want.items()),(x["Name"],x["GearName"],x["State"],x["Race"],{k:(have[k],v) for k,v in want.items() if abs(have[k]-v)>=1e-6})
            assert not list(p.warnings.values()),(x["Name"],x["GearName"],list(p.warnings.values()))
            n+=1
    print("Statistics:",n,"sheets as in WoWSims, to the last digit OK")

RULES={
# ---- clocks
"cast times":r'''
-- Two and a half seconds, less the half second of Elemental Alacrity 3/3. Haste divides them, to the millisecond.
local alone={rich=true,options=bolts}
near(gap(play(bare("elemental",60,alone)),"Lightning Bolt"),2,"Lightning Bolt")
near(gap(play(bare("elemental",60,with(alone,{talents={elementalAlacrity=false}}))),"Lightning Bolt"),2.5,"without Elemental Alacrity")
near(gap(play(bare("elemental",60,with(alone,{change=function(p) p.castSpeed=1.33 end}))),"Lightning Bolt"),1.504,"with 33 % of haste")
near(gap(play(bare("elemental",60,with(alone,{options=without(bolts,"noChain")}))),"Chain Lightning"),2,"Chain Lightning")
-- A totem costs a second, a shock a second and a half, less haste, never under a second.
local log=play(bare("elemental",120,{rich=true,options=without(bolts,"noFlame","noFireTotem")}))
for i=2,#log.cast do local a,b=log.cast[i-1],log.cast[i]
 if a.t>0 and b.name=="Lightning Bolt" and (a.name=="Flame Shock" or a.name=="Searing Totem") then near(b.t-a.t,2+(a.name=="Flame Shock" and 1.5 or 1),"after "..a.name,2e-3) end
end
''',
"flight":r'''
-- Twenty yards at twenty yards per second. The overload leaves as the bolt lands, and flies as long (lightning_bolt.go).
local log=play(bare("elemental",40,{rich=true,options=bolts,talents={lightningOverload=3}}))
local sent,came,more=only(log.cast,"Lightning Bolt"),only(log.landed,"Lightning Bolt"),only(log.landed,"Lightning Bolt overload")
for i,e in ipairs(came) do near(e.t-sent[i].t,1,"a bolt") end
assert(#more>=2,#more)
for _,e in ipairs(more) do local from;for _,b in ipairs(came) do if math.abs(e.t-b.t-1)<1e-6 then from=b end end;assert(from,"no bolt a second before the overload at "..e.t) end
''',
# ---- damage
"plain hits":r'''
-- Base points, points of the levels, share of the spell power: the rows of each spell, without a talent.
local none={concussion=false,callOfFlame=false,lightningOverload=false}
local function first(name,options,talents,count)
 local p=bare("elemental",40,{rich=true,talents=with(none,talents or {}),options=options,change=power,target={count=count}})
 local e=only(play(p).landed,name)[1];assert(e,name.." never lands");return e.amount
end
near(first("Lightning Bolt",bolts),353+8.4+.714*400,"Lightning Bolt")
near(first("Chain Lightning",without(bolts,"noChain")),510+13.2+.714*400,"Chain Lightning")
near(first("Lightning Bolt overload",bolts,{lightningOverload=3}),177+4.2+.357*400,"an overload")
near(first("Flame Shock",without(bolts,"noFlame")),245+8.5+.214*400,"Flame Shock")
near(first("Flame Shock burn",without(bolts,"noFlame")),64+.1*400,"a tick of Flame Shock")
near(first("Searing Totem",without(bolts,"noFireTotem")),47+.017*400,"Searing Totem")
near(first("Magma Totem",without(bolts,"noFireTotem"),nil,2),73+.033*400,"Magma Totem")
near(first("Fire Nova",without(bolts,"noFireTotem"),{trialByFire=false},2),239+6.5+.143*400,"Fire Nova")
near(first("Flame Shock",with(without(bolts,"noFlame"),{bookFlame=true})),292+.214*400,"Flame Shock, rank 6")
near(first("Flame Shock burn",with(without(bolts,"noFlame"),{bookFlame=true})),80+.1*400,"a tick of rank 6")
-- Concussion 5/5: 5 % for lightning. Call of Flame 3/3: 15 % for Flame Shock, its burn, fire totems and Fire Nova. Trial by
-- Fire 2/2: 20 % more for Fire Nova.
near(first("Lightning Bolt",bolts,{concussion=5}),(353+8.4+.714*400)*1.05,"Concussion")
near(first("Flame Shock burn",without(bolts,"noFlame"),{callOfFlame=3}),(64+.1*400)*1.15,"Call of Flame on a tick")
near(first("Searing Totem",without(bolts,"noFireTotem"),{callOfFlame=3}),(47+.017*400)*1.15,"Call of Flame on a totem")
near(first("Fire Nova",without(bolts,"noFireTotem"),{callOfFlame=3,trialByFire=2},2),(239+6.5+.143*400)*1.15*1.2,"Fire Nova with both")
''',
"critical strikes":r'''
-- Half as much again, twice as much with Elemental Fury 5/5: lightning, its overloads, Flame Shock, its ticks, the totems.
local function strongest(name,talents,crit)
 local options=without(bolts,"noFlame","noFireTotem","noChain")
 local p=bare("elemental",60,{rich=true,crit=crit,talents=with({lightningOverload=3},talents),options=options,change=power})
 return only(play(p).landed,name)[1].amount
end
for _,name in ipairs({"Lightning Bolt","Lightning Bolt overload","Chain Lightning","Flame Shock","Flame Shock burn","Searing Totem"}) do
 local plain=strongest(name,{})
 near(strongest(name,{elementalFury=5},true)/plain,2,name.." with Elemental Fury");near(strongest(name,{elementalFury=false},true)/plain,1.5,name.." without")
end
''',
"piercing":r'''
-- What pierces the resistances adds to a spell, not to a tick nor to the blow of a totem (fire_totems.go, core/spell_resistances.go).
local function first(name,pierce)
 local p=bare("elemental",30,{rich=true,options=without(bolts,"noFlame","noFireTotem"),change=function(p) p.sp=400;p.pierce=pierce end})
 return only(play(p).landed,name)[1].amount
end
for name,times in pairs({["Lightning Bolt"]=1+50/549,["Flame Shock"]=1+50/549,["Flame Shock burn"]=1,["Searing Totem"]=1}) do near(first(name,50)/first(name,0),times,name) end
''',
"creatures":r'''
-- A Troll and a Dwarf hurt Beasts by a twentieth more, a Skyborne Elementals; the totems do not, Fire Nova does (core/racials.go,
-- fire_totems.go). Measured on the whole fight: Engine.lua adds it at the end.
local function damage(race,mob)
 local r=play(bare("elemental",60,{rich=true,race=race,options=without(bolts,"noFlame","noFireTotem"),target={mob=mob,count=2},change=power})).r
 return r.abilities
end
for race,mob in pairs({Troll=1,Dwarf=1,WindshaperSkyborne=4}) do
 local a,b=damage(race,mob),damage(race,7)
 for name,times in pairs({["Lightning Bolt"]=1.05,["Flame Shock burn"]=1.05,["Magma Totem"]=1,["Fire Nova"]=1.05}) do near(a[name].dps/b[name].dps,times,race.." "..name) end
end
assert(M.build(M.preset(1,false,"Dwarf"),{}).spellHit-M.build(M.preset(1,false,"Orc"),{}).spellHit==1,"a Dwarf hits one time in a hundred more")
''',
# ---- lightning
"Lightning Overload":r'''
-- Three bolts in ten that land with 3/3, a third of that for each blow of Chain Lightning. An overload gives no overload.
local function share(name,options,points)
 local all,more=0,0
 for seed=1,40 do
  local log=play(bare("elemental",120,{rich=true,options=options,talents={lightningOverload=points}}),seed)
  all=all+#only(log.landed,name);more=more+#only(log.landed,name.." overload")
 end
 return more/all
end
for _,q in ipairs({{3,.30},{2,.20},{1,.10}}) do local v=share("Lightning Bolt",bolts,q[1]);assert(math.abs(v-q[2])<.03,q[1].." points: "..v) end
local v=share("Chain Lightning",without(bolts,"noChain"),3);assert(math.abs(v-.10)<.03,v)
''',
"what an overload sets off":r'''
-- It is a proc: Judgement of Wisdom, the globes of Water Shield and the pieces answer to the bolt alone (electric_spell.go). Only
-- Insight and Revelation hear it (Attributes 3, Can Proc From Procs).
local options=without(bolts,"noWater")
local got,bolt,more=0,0,0
for seed=1,10 do
 local log=play(bare("elemental",180,{rich=true,options=options,buffs={judgementOfWisdom=true}}),seed)
 got=got+#log.gain;bolt=bolt+#only(log.landed,"Lightning Bolt");more=more+#only(log.landed,"Lightning Bolt overload")
end
assert(math.abs(got/bolt-.5)<.04 and more>.2*bolt,got.." "..bolt.." "..more)
-- Every blow is plain: a critical strike can only come from Revelation, which rolls 8 % of them all, overloads too.
local crits,plain=0,0
for seed=1,30 do for _,e in ipairs(play(bare("elemental",120,{rich=true,options=bolts,gear={[16]=278229},ench={[16]=8217},change=function(p) p.spellCrit=-5 end}),seed).landed) do
 if e.name:find("^Lightning") then if e.critical then crits=crits+1 else plain=plain+1 end end
end end
assert(crits/plain>.07 and crits/plain<.105,crits/plain) -- one Revelation strikes with the bolt that uses it, sometimes with an overload too
''',
"Elemental Focus":r'''
-- One chance in ten per cast of lightning, of a shock or of Fire Nova, and per overload that leaves. The next of them costs
-- nothing; the cast that gave it keeps it. A totem neither gives nor uses it (talents_elemental.go).
local free,all=0,0
for seed=1,20 do
 local log=play(bare("elemental",180,{rich=true,options=without(bolts,"noFlame","noFireTotem"),talents={lightningOverload=false}}),seed)
 for _,c in ipairs(log.cast) do
  if c.name=="Lightning Bolt" or c.name=="Flame Shock" then all=all+1;if c.cost==0 then free=free+1 end elseif c.name~="Water Shield" then assert(c.cost>0,c.name.." is free") end
 end
end
assert(math.abs(free/all-.1)<.02,free/all)
local plenty=0
for seed=1,20 do for _,c in ipairs(play(bare("elemental",180,{rich=true,options=bolts}),seed).cast) do if c.cost==0 then plenty=plenty+1 end end end
local bolt=20*180/2;assert(plenty/bolt>.115 and plenty/bolt<.15,"with the overloads: "..plenty/bolt)
-- Every roll wins: the first cast is paid, all the others are free.
C.talents.elementalFocus[1][1]=100
local log=play(bare("elemental",30,{rich=true,options=bolts}));C.talents.elementalFocus[1][1]=10
assert(log.cast[1].cost>0);for i=2,#log.cast do assert(log.cast[i].cost==0,i) end
''',
"Lightning Mastery":r'''
-- As soon as Flame Shock burns, then every two minutes: for 15 s Lightning Bolt lasts half a second less. Chain Lightning
-- starts no cooldown then: left out on one enemy, chained on several (talents_elemental.go, defaults.siml).
local log=play(bare("elemental",150,{rich=true,options={noFireTotem=true,noTide=true}}))
local uses,shock=only(log.cast,"Lightning Mastery"),only(log.cast,"Flame Shock")
assert(#uses==2 and uses[1].t>shock[1].t and uses[2].t-uses[1].t>=120-1e-6 and uses[2].t-uses[1].t<123,uses[1].t)
local from,quick,slow=uses[1].t,0,0
for i=2,#log.cast do local a,b=log.cast[i-1],log.cast[i]
 if a.name=="Lightning Bolt" and b.name=="Lightning Bolt" then
  local d=b.t-a.t
  if a.t>from and a.t<from+15 then near(d,1.5,"under Lightning Mastery");quick=quick+1 elseif a.t>from+15 and b.t<uses[2].t then near(d,2,"after it");slow=slow+1 end
 end
 if b.name=="Chain Lightning" then assert(b.t<from+2.3 or b.t>from+15,"Chain Lightning at "..b.t) end
end
assert(quick>=6 and slow>=10,quick.." "..slow)
log=play(bare("elemental",20,{rich=true,options={noFireTotem=true,noTide=true,noFlame=true},target={count=3}}))
from=only(log.cast,"Lightning Mastery")[1].t;local chained=0
for _,c in ipairs(only(log.cast,"Chain Lightning")) do if c.t>from and c.t<from+15 then chained=chained+1 end end
assert(chained>=6,chained)
''',
"Chain Lightning":r'''
-- Three enemies at most, 70 % of the blow before for each jump, all at one instant (chain_lightning.go). Three pieces of the
-- Gathering Storm: each jump keeps a twentieth more.
local function jumps(count,sets)
 local p=bare("elemental",40,{rich=true,talents=quiet,options=without(bolts,"noChain"),target={count=count},change=function(p) p.sp=400;p.sets=sets or p.sets end})
 local log=play(p);local out={}
 for _,e in ipairs(only(log.landed,"Chain Lightning")) do if math.abs(e.t-only(log.landed,"Chain Lightning")[1].t)<1e-9 then out[#out+1]=e.amount end end
 return out
end
local whole=510+13.2+.714*400
for count,n in pairs({[1]=1,[2]=2,[3]=3,[8]=3}) do local list=jumps(count);assert(#list==n,#list);for i,v in ipairs(list) do near(v,whole*.7^(i-1),"jump "..i) end end
for i,v in ipairs(jumps(3,{[502]=3})) do near(v,whole*(.7*1.05)^(i-1),"jump "..i.." of the set") end
-- Without Lightning Mastery a single target gets it as long as the mana pays for Lightning Bolts until the end.
local function chains(mana) return #only(play(bare("elemental",120,{talents={lightningMastery=false},options=without(bolts,"noChain"),change=function(p) p.mana=mana end})).cast,"Chain Lightning") end
assert(chains(1e7)==15 and chains(3000)<8 and chains(3000)>0,chains(3000))
''',
# ---- Flame Shock
"Flame Shock":r'''
-- Three seconds between two ticks, four of them, three more with Call of Flame 3/3, one more with the Burning Totem. It is
-- cast again once the last has struck, never before (shocks.go, defaults.siml).
local function burns(gear,points)
 local log=play(bare("elemental",90,{rich=true,gear=gear,talents={callOfFlame=points},options=without(bolts,"noFlame")}))
 local casts,ticks=only(log.cast,"Flame Shock"),only(log.landed,"Flame Shock burn")
 local n=0
 for _,e in ipairs(ticks) do if e.t<casts[2].t+1e-9 then n=n+1;near((e.t-casts[1].t)/3,n,"date of a tick") end end
 assert(casts[2].t>=ticks[n].t-1e-9 and casts[2].t<ticks[n].t+2.5,casts[2].t.." after "..ticks[n].t)
 return n
end
assert(burns({},false)==4 and burns({},3)==7 and burns({[18]=272433},3)==8)
-- A tick reads the power of the moment, and strikes critically with the chance of the spell.
local log=play(bare("elemental",60,{rich=true,gear={[13]=18820},options=without(bolts,"noFlame"),talents={callOfFlame=false},change=power}))
local seen={};for _,e in ipairs(only(log.landed,"Flame Shock burn")) do seen[string.format("%.1f",e.amount)]=true end
assert(seen["104.0"] and seen["121.5"],"64 + 10 % of 400, then of 575")
''',
# ---- totems
"the start":r'''
-- Water Shield, then a totem each second from the fourth one before the fight, all paid before it (defaults.siml, prepull).
local log=play(bare("elemental",30,{}))
local want={{"Strength of Earth Totem",-4,225},{"Windfury Totem",-3,250},{"Mana Spring Totem",-2,100},{"Searing Totem",-1,170}}
for i,q in ipairs(want) do local c=log.cast[i];assert(c.name==q[1],c.name);near(c.t,q[2],c.name);near(c.cost,q[3]*.75,"price of "..c.name) end
assert(log.cast[5].name=="Chain Lightning" and math.abs(log.cast[5].t-2)<1e-6)
assert(play(bare("elemental",30,{target={count=2}})).cast[4].name=="Magma Totem")
''',
"Searing Totem":r'''
-- Fifty-five seconds: a first blow after 2.2 s, then one every 2.425 s, that fly at 19 yards a second. A new one once the
-- player has seen it go (fire_totems.go).
local log=play(bare("elemental",120,{rich=true,options=without(bolts,"noFireTotem")}))
local casts,blows=only(log.cast,"Searing Totem"),only(log.landed,"Searing Totem")
for i=1,22 do near(blows[i].t,casts[1].t+2.2+(i-1)*2.425+20/19,"blow "..i) end
assert(blows[23].t>casts[2].t and casts[2].t>=casts[1].t+55.15 and casts[2].t<casts[1].t+58,casts[2].t)
''',
"Magma Totem and Fire Nova":r'''
-- Twenty seconds, forty with Trial by Fire 2/2: every two seconds on every enemy, the last time as it goes. Fire Nova bursts
-- around it, six seconds apart with that talent instead of ten.
local function several(points)
 local log=play(bare("elemental",100,{rich=true,talents={trialByFire=points,elementalFocus=false},options=without(bolts,"noFireTotem"),target={count=4}}))
 local casts,blows=only(log.cast,"Magma Totem"),only(log.landed,"Magma Totem");local n=0
 for _,e in ipairs(blows) do if e.t<casts[2].t+1e-9 then n=n+1;whole((e.t-casts[1].t)/2,"date of a blow") end end
 local novas=only(log.cast,"Fire Nova")
 assert(#only(log.landed,"Fire Nova")==4*#novas and #only(log.cast,"Searing Totem")==0)
 local least=99;for i=2,#novas do least=math.min(least,novas[i].t-novas[i-1].t) end
 return n/4,least
end
local n,wait=several(false);assert(n==10 and wait>=10-1e-6 and wait<12,n.." "..wait)
n,wait=several(2);assert(n==20 and wait>=6-1e-6 and wait<8,n.." "..wait)
''',
"Mana Spring and Mana Tide":r'''
-- Ten points of mana every two seconds, a quarter more with Restorative Totems 5/5, rounded down. Below half of the mana,
-- Mana Tide takes its place for 13 s: 363 points every three seconds. Then Mana Spring comes back (totems.go).
local function steady(options,talents,buffs)
 local p=bare("elemental",60,{options=with(bolts,options),talents=with({elementalFocus=false,mindfulness=false},talents or {}),buffs=buffs,change=function(p) p.mana=1e5;p.mp5=0;p.spirit=0 end})
 local list=play(p).spend;local a,b=list[8],list[20]
 local seconds=math.floor(b.t*10+1e-6)/10-math.floor(a.t*10+1e-6)/10
 local spent=0;for i=9,20 do spent=spent+list[i].amount end
 return (b.left-a.left+spent)/seconds*5
end
near(steady({}),0,"without a totem",1e-3);near(steady({noSpring=false}),25,"Mana Spring",1e-3)
near(steady({noSpring=false},{restorativeTotems=5}),30,"with Restorative Totems",1e-3)
local log=play(bare("elemental",100,{change=function(p) p.mana=4000;p.mp5=0;p.spirit=0 end}))
local tide=only(log.cast,"Mana Tide Totem");assert(#tide==1,#tide)
local springs=only(log.cast,"Mana Spring Totem");assert(#springs==2 and springs[2].t>=tide[1].t+13.15 and springs[2].t<tide[1].t+16,#springs)
local before,after,spent=nil,nil,0
for _,e in ipairs(log.spend) do
 if e.t>=tide[1].t-1e-9 and not before then before=e elseif before and e.t<tide[1].t+13 then after=e;spent=spent+e.amount end
end
local seconds=math.floor(after.t*10+1e-6)/10-math.floor(before.t*10+1e-6)/10
local got=0;for _,g in ipairs(log.gain) do if g.t>before.t and g.t<=after.t then got=got+g.amount end end
near((after.left-before.left+spent-got)/seconds,363/3,"mana each second",2e-2)
''',
"the group's own totems":r'''
-- Another Shaman's Mana Spring and his own count once: the stronger one (core/buffs). Tested on the sheet and on the fight.
local function flow(buffs,talents)
 local p=bare("elemental",40,{rich=false,options=without(bolts,"noSpring"),talents=with({elementalFocus=false,mindfulness=false},talents or {}),buffs=buffs,change=function(p) p.mana=1e5;p.spirit=0 end})
 local list=play(p).spend;local a,b=list[5],list[15];local spent=0;for i=6,15 do spent=spent+list[i].amount end
 return (b.left-a.left+spent)/(math.floor(b.t*10+1e-6)/10-math.floor(a.t*10+1e-6)/10)*5
end
near(flow({manaSpringTotem=true}),30,"the group's, improved",1e-3);near(flow({}),25,"his own",1e-3);near(flow({manaSpringTotem=true},{restorativeTotems=5}),30,"both",1e-3)
assert(not M.raid.manaSpringTotem and not M.raid.manaTideTotems)
''',
"Water Shield":r'''
-- Three globes: a critical blow of lightning or of Flame Shock takes one and gives back 2 % of the mana, 3.5 s apart. Ticks,
-- overloads and totems take none (shields.go). The Totem of Sustaining adds a globe.
local function globes(gear)
 local p=bare("elemental",60,{crit=true,gear=gear,options={noTide=true},change=function(p) p.mana=9000 end})
 local log=play(p);for _,g in ipairs(log.gain) do near(g.amount,.02*9000,"a globe") end
 for i=2,#log.gain do assert(log.gain[i].t-log.gain[i-1].t>=3.5-1e-6) end
 return #log.gain,log.gain[1].t
end
local n,at=globes();assert(n==3,n);near(at,2.01,"the first, a hundredth of a second after Chain Lightning")
assert(globes({[18]=23200})==4)
''',
"prices":r'''
-- Call of Thunder halves lightning, Convection takes 2 % a point off lightning and shocks, Shamanistic Focus 45 % off shocks,
-- Totemic Focus 5 % a point off totems, two pieces of the Earthshatterer 12 %. They multiply each other.
local function price(name,talents,how)
 how=how or {};how.rich=true;how.talents=with({elementalFocus=false},talents)
 local log=play(bare("elemental",60,how));return only(log.cast,name)[1].cost
end
near(price("Lightning Bolt",{convection=3,callOfThunder=1}),220*.5*.94,"Lightning Bolt")
near(price("Chain Lightning",{convection=5,callOfThunder=1}),495*.5*.90,"Chain Lightning")
near(price("Flame Shock",{convection=4,shamanisticFocus=1}),345*.92*.55,"Flame Shock")
near(price("Searing Totem",{totemicFocus=5}),170*.75,"Searing Totem")
near(price("Searing Totem",{totemicFocus=5},{change=function(p) p.sets={[527]=2} end}),170*.75*.88,"two pieces of the Earthshatterer")
near(price("Fire Nova",{totemicFocus=5},{target={count=3}}),375,"Fire Nova")
''',
"mana to the instant":r'''
-- Once the five seconds are over, all of the mana of Spirit counts, to the very moment of the next payment and not to the
-- tenth of a second before (core/mana.go, SpendCost and creditRegenUntil).
local p=bare("elemental",120,{options=with(bolts,{noLowRank=true}),talents={elementalFocus=false,mindfulness=false},change=function(p) p.mana=900;p.mp5=50;p.spirit=250 end})
near(p.castingRegen,0,"nothing while he casts")
local log=play(p);local seen,from,before=0
for _,e in ipairs(log.spend) do
 local over=before and e.t-before.t>5
 if over then
  near(e.left+e.amount-before.left,10*(e.t-from)+(50/4+200/8)*(e.t-before.t-5),"mana between two payments");seen=seen+1
 end
 -- A payment within the five seconds counts what came to the last tenth of a second.
 from,before=over and e.t or math.floor(e.t*10+1e-6)/10,e
end
assert(seen>=4,seen)
''',
"low mana":r'''
-- Under a fifth of the mana, rank 8 takes the place of the last one: 160 points instead of 220 (defaults.siml).
local log=play(bare("elemental",120,{options={noTide=true},change=function(p) p.mana=3500;p.mp5=0 end}));local left,low=nil,0
for i,c in ipairs(log.cast) do if c.name=="Lightning Bolt (R8)" then low=low+1 end end
assert(low>=5,low)
near(only(play(bare("elemental",120,{options={noTide=true},talents={elementalFocus=false,concussion=false},change=function(p) p.mana=3500;p.mp5=0;p.sp=400 end})).landed,"Lightning Bolt (R8)")[1].amount,240+7.5+.714*400,"rank 8")
''',
"Mental Quickness and Nature's Swiftness":r'''
-- 30 % of Intellect as spell damage with 2/2, a trinket's too. Nature's Swiftness makes one bolt in three minutes instant.
local a,b=bare("elemental",10,{talents={mentalQuickness=2}}),bare("elemental",10)
near(a.sp-b.sp,.3*a.intellect,"Mental Quickness")
local log=play(bare("elemental",200,{rich=true,options=bolts,talents={naturesSwiftness=1}}))
local uses=only(log.major,"Nature's Swiftness");assert(#uses==2 and uses[2].t-uses[1].t>=180-1e-6)
for _,use in ipairs(uses) do
 local at;for i,c in ipairs(log.cast) do if math.abs(c.t-use.t)<1e-6 then at=i end end
 assert(at,"no bolt at once");near(log.cast[at+1].t-use.t,1.5+2,"the bolt after the instant one")
end
''',
# ---- pieces and sets
"relics":r'''
-- The totem of the ranged slot (item_totems.go, items.go), and a claw that does the same.
local none={concussion=false,callOfFlame=false,lightningOverload=3}
local function first(name,gear,options)
 return only(play(bare("elemental",40,{rich=true,gear=gear,talents=none,options=options or without(bolts,"noFlame","noChain"),change=power})).landed,name)[1].amount
end
local bolt,chain,shock,tick,more=353+8.4+.714*400,510+13.2+.714*400,245+8.5+.214*400,64+.1*400,177+4.2+.357*400
near(first("Lightning Bolt",{[18]=23199}),bolt+.714*33,"Totem of the Storm");near(first("Chain Lightning",{[18]=23199}),chain+.714*33,"on Chain Lightning")
near(first("Lightning Bolt overload",{[18]=23199}),more+.357*33,"on an overload");near(first("Flame Shock",{[18]=23199}),shock,"not on Flame Shock")
near(first("Flame Shock",{[18]=22395}),shock*1.02,"Totem of Rage");near(first("Flame Shock burn",{[18]=22395}),tick*1.02,"on its ticks");near(first("Lightning Bolt",{[18]=22395}),bolt,"not on lightning")
local function price(name,gear) return only(play(bare("elemental",40,{rich=true,gear=gear,talents={elementalFocus=false}})).cast,name)[1].cost end
near(price("Lightning Bolt",{[18]=263412}),215*.5*.94,"Totem of Charged Flames");near(price("Flame Shock",{[18]=263412}),340*.94,"on Flame Shock");near(price("Chain Lightning",{[18]=263412}),495*.5*.94,"not on Chain Lightning")
near(price("Mana Spring Totem",{[2]=19609}),80*.75,"Unmarred Vision of Voodress");near(price("Lightning Bolt",{[10]=278238}),220*.5*.94*.99,"Thornrot Treads")
near(bare("elemental",10,{gear={[18]=249398}}).castingRegen,.58,"Polished Driftwood Icon")
-- One point of critical strike for Lightning Bolt alone.
for _,gear in ipairs({{[18]=228176},{[16]=280607}}) do
 local crits,all=0,0
 for seed=1,60 do for _,e in ipairs(only(play(bare("elemental",180,{rich=true,gear=gear,options=bolts,talents={callOfThunder=false},change=function(p) p.spellCrit=0 end}),seed).landed,"Lightning Bolt")) do all=all+1;if e.critical then crits=crits+1 end end end
 assert(crits/all>.005 and crits/all<.016,crits/all)
end
''',
"sets":r'''
-- Stormcaller's Garb, three pieces: 50 points of nature for 8 s, one cast in five of lightning or of a shock. The Spiritcaller's
-- Storm, five pieces: Lightning Mastery comes back thirty seconds sooner.
local more,all=0,0
for seed=1,20 do for _,e in ipairs(only(play(bare("elemental",120,{rich=true,options=bolts,talents=quiet,change=function(p) p.sp=400;p.sets={[501]=3} end}),seed).landed,"Lightning Bolt")) do
 local n=(e.amount-(353+8.4+.714*400))/(.714*50);whole(n,"Stormcaller's Wrath");all=all+1;more=more+n
end end
assert(more/all>.5 and more/all<.68,more/all) -- four bolts fit in its eight seconds: 1-.8^4
local uses=only(play(bare("elemental",150,{rich=true,change=function(p) p.sets={[2111]=5} end})).cast,"Lightning Mastery")
assert(#uses==2 and uses[2].t-uses[1].t>=90-1e-6 and uses[2].t-uses[1].t<93)
-- The Five Thunders, four pieces: 65 points of spell power for 10 s, once a minute of cast. A totem counts, it costs mana.
local n=0
for seed=1,60 do for _,e in ipairs(only(play(bare("elemental",60,{rich=true,options=bolts,talents=quiet,change=function(p) p.sp=400;p.sets={[1679]=4} end}),seed).landed,"Lightning Bolt")) do
 local k=(e.amount-(353+8.4+.714*400))/(.714*65);whole(k,"The Furious Storm");n=n+k
end end
assert(n/60>3.4 and n/60<5.2,n/60)
''',
"trinkets":r'''
-- Natural Alignment Crystal: a fifth more damage and a fifth more mana for 20 s, totems too. Talisman of Ascendance: 40 points
-- for each blow that lands, five times, a bolt already on its way included.
local log=play(bare("elemental",100,{rich=true,gear={[13]=19344},options=without(bolts,"noFireTotem"),talents=with(quiet,{callOfFlame=false}),change=power}))
local at=only(log.major,"Natural Alignment Crystal")[1].t
for _,e in ipairs(log.landed) do
 local totem=e.name=="Searing Totem"
 local plain,left=totem and 47+.017*400 or 353+8.4+.714*400,e.t-(totem and 20/19 or 1)-at
 if math.abs(left-20)>1e-6 then near(e.amount,plain*(left<20 and 1.2 or 1),e.name.." "..left) end
end
for _,c in ipairs(only(log.cast,"Lightning Bolt")) do if math.abs(c.t-at-20)>1e-6 then near(c.cost,220*.5*.94*(c.t<at+20 and 1.2 or 1),"price") end end
log=play(bare("elemental",90,{rich=true,gear={[13]=22678},options=bolts,talents=quiet,change=power}))
local uses=only(log.major,"Talisman of Ascendance");assert(#uses==2,#uses)
for k,use in ipairs(uses) do
 local n=0
 for _,c in ipairs(only(log.cast,"Lightning Bolt")) do
  -- The blows that landed between its use and this cast, a hundredth of a second ago at least.
  if c.t>use.t+1e-6 and c.t<use.t+20-1e-6 then
   local landed=0;for _,e in ipairs(log.landed) do if e.t>use.t-.01+1e-6 and e.t<=c.t-.01+1e-6 then landed=landed+1 end end
   for _,e in ipairs(log.landed) do if math.abs(e.t-c.t-1)<1e-6 then near(e.amount,353+8.4+.714*(400+40*math.min(5,landed)),"after "..landed.." blows");n=n+1 end end
  end
 end
 assert(n>=8,n)
end
''',
"cooldowns that are waited for":r'''
-- A potion and a rune have a line of their own: below 80 and 70 % of the mana, each once in two minutes. Less than .4 s before
-- it is back, a spell waits for it (core/apl.go). Nothing is drunk twice at once.
local late=0
for seed=1,20 do
 local b=M.preset(1,false,"Troll");b.consumes[13444],b.consumes[12662]=true,true
 local p=M.build(b,{duration=280,durationVariation=0});local log=play(p,seed)
 for name,limit in pairs({["Major Mana Potion"]=.8,["Demonic Rune"]=.7}) do
  local uses=only(log.cast,name);assert(#uses>=2,name..": "..#uses)
  for i=2,#uses do local d=uses[i].t-uses[i-1].t;assert(d>=120-1e-6,d);if d<120.01 then late=late+1 end end
 end
 local racial=only(log.cast,"Berserking");assert(#racial==2 and racial[2].t-racial[1].t>=180-1e-6,#racial)
end
assert(late>=1,"never waited for")
''',
"the full raid":r'''
-- The button puts on the buffs, the drinks and the oil of the page of WoWSims, whatever the talents; nothing without it.
for _,index in ipairs({1,3}) do
 local b=M.preset(index,false,"Troll");M.prepareRaid(b,true)
 for _,id in ipairs({13512,13935,13454,250343,6373,250338,250341,250335,8423,12662,13444,250937}) do assert(b.consumes[id],"without "..id) end
 assert(b.buffs.moonkinAura and b.buffs.judgementOfWisdom and b.stones[16]==20750 and b.autoRaid)
 local p=M.build(b,{duration=30,durationVariation=0});assert(#p.warnings==0 and p.potion==13444 and p.rune==12662 and p.drink==250937,p.warnings[1])
 M.prepareRaid(b,false);assert(not next(b.consumes) and not next(b.stones) and not b.buffs.moonkinAura)
end
''',
"habits":r'''
-- Each habit that a player gives up takes its spell away, and nothing else plays it.
local flags={noFlame="Flame Shock",noChain="Chain Lightning",noMastery="Lightning Mastery",noFireTotem="Searing Totem",noSpring="Mana Spring Totem",noTide="Mana Tide Totem",noGroupTotems="Windfury Totem"}
local function played(change,count)
 local b=M.preset(1,true,"Orc");if change then change(b) end
 return E.Run(M.build(b,{duration=200,durationVariation=0,target=with(M.target,{count=count})}),8,1)
end
local all=played()
for flag,name in pairs(flags) do
 local z=played(function(b) b.options[flag]=true end)
 assert(all.abilities[name].casts>0 and (not z.abilities[name] or z.abilities[name].casts==0),flag);assert(z.dps~=all.dps,flag)
end
assert(played(nil,3).abilities["Fire Nova"].casts>0 and not (played(function(b) b.options.noNova=true end,3).abilities["Fire Nova"] or {casts=0}).casts~=0)
-- The burst does not wait for a Flame Shock that never comes.
assert(played(function(b) b.options.noFlame=true end).abilities["Lightning Mastery"].casts>=2)
-- Every habit has its words in the workshop.
DeltaSimDB=DeltaSimDB or {};DeltaSimDB.target=M.copy(M.target);DeltaSimDB.target.count=2
local list=class_habits(M.preset(1,true,"Orc"))
for _,o in ipairs(list) do assert(S.texts["play."..o] and S.texts["play."..o.."Tip"],o) end
assert(#list>=10,#list)
''',
"what is told as not counted":r'''
-- Two relics ask for what these fights do not hold. What burns within a few yards reaches nobody from twenty: it stays in the bag, and
-- the page says why. The boomerang leaves the hand once in this fight.
local function warned(gear,talents,count)
 local b=M.preset(1,true,"Orc");for slot,id in pairs(gear) do b.gear[slot]=id end;for k,v in pairs(talents or {}) do b.talents[k]=v end;b.loose=true
 local p=M.build(b,{target=with(M.target,{count=count})});assert(not p.error,p.error);return p.partial[next(gear)]
end
assert(not warned({[18]=278963}) and warned({[18]=278963},nil,3),"Totem of Elders")
assert(not warned({[18]=272432}) and warned({[18]=272432},{maelstromWeapon=1}),"Totem of the Maelstrom")
for id,slot in pairs({[744]=13,[13171]=13,[14134]=15,[11905]=14}) do
 local r=E.Run(bare("elemental",100,{rich=true,gear={[slot]=id}}),2,1).abilities[DeltaSimCatalog.items[id].name]
 local near=DeltaSimClasses.active.combat.tell(id):find("20 mètres",1,true)~=nil
 assert(not warned({[slot]=id}) and (r and r.casts or 0)==(id==11905 and 1 or 0) and near==(id~=11905),id)
end
for _,id in ipairs({23199,228176,22395,272433,263412,249398,23200,22345,22396,23005,249443,272431,278440,279249}) do assert(not warned({[18]=id}),id) end
''',
}
def rules():
    vm=fights()
    vm.execute('function class_habits(b) local out={};DeltaSimClasses.active.combat.habits(b,function(key) out[#out+1]=key;return key end);return out end')
    wanted=[a for a in sys.argv[1:] if a in RULES]
    for name,code in RULES.items():
        if not wanted or name in wanted:vm.execute(code,name=name)
    print("Rules:",len(wanted or RULES),"of them, one fight each, event by event: "+", ".join(wanted or RULES)+" OK")

# ---- the numbers of ShamanCombat.lua, written by hand, against the spell rows of the pinned revision
def numbers():
    """Damage, prices, clocks, talents, auras, sets, relics: each number is the one of its row."""
    if not (mage.FOREVER/"sim/core/spelldata/spells_auto_gen.go").exists():print("Numbers: no .ref/forever here, nothing compared");return
    R=mage.Rows();X=fights().globals().DeltaSimCasters;C=X["class"];seen=0;wrong=[]
    def same(what,have,want):
        nonlocal seen;seen+=1
        if abs((have or 0)-(want or 0))>2e-5*max(1,abs(want or 0)):wrong.append((what,have,want))
    # ---- spells
    spells=mage.lua(C.spells)
    schools={4:"fire",8:"nature",16:"frost"}
    for key,s in spells.items():
        i=s["id"];price=(re.search(r"Powers: \[\]Power\{\{(.*?)\}",R.rows[i]) or ["",""])[1]
        for e in R.effects(i):
            if R.kind(e)[0]=="SCHOOL_DAMAGE":
                for field,want in dict(base=R.base(e),gain=R.gain(e),spread=R.number(e,"Variance"),coef=R.number(e,"SPCoef")).items():same((key,field),s.get(field),want)
                if R.number(e,"ChainTargets"):same((key,"targets"),3,R.number(e,"ChainTargets"));same((key,"jump"),.7,R.number(e,"ChainAmp"))
            elif R.kind(e)[1]=="PERIODIC_DAMAGE":
                period=R.number(e,"PeriodMs")/1000
                for field,want in dict(tick=R.base(e)+R.gain(e),coef=R.number(e,"SPCoef"),period=period,count=round(R.of(i,"DurationMs")/1000/period)).items():same((key,"dot",field),s["dot"][field],want)
        assert s["school"]==schools[int(R.number(R.head(i),"School"))],key
        same((key,"cost"),s.get("cost"),R.number(price,"Cost"));same((key,"cast"),s.get("cast"),max(0,R.of(i,"CastTimeMs"))/1000);same((key,"speed"),s.get("speed"),R.of(i,"Speed"))
        same((key,"cd"),s.get("cd"),R.of(i,"CooldownMs","CategoryCooldownMs")/1000);same((key,"gcd"),s.get("gcd"),R.of(i,"GCDMs")/1000)
        if "cd" in s:same((key,"category"),s["category"],R.of(i,"Category"))
        if "dur" in s:same((key,"dur"),s["dur"],R.of(i,"DurationMs")/1000)
        # A low rank keeps a share of a chance that counts levels: only rank 8 of Lightning Bolt is that low.
        same((key,"share of its level"),.8 if key in ("lightningBolt8","overload8") else 1,max(0,min(1,(R.of(i,"SpellLevel")+32-60)/20)))
    # ---- talents: the points of each rank, then the spells that the mask of each effect names
    have=mage.lua(C.talents);reach=set();mine={(k,f,t,n) for k,s in spells.items() for f,ts in s.get("talents",{}).items() for t,n in ts.items()}
    for t in (t for tree in json.loads((mage.FOREVER/"ui/sim/talents/trees/shaman.json").read_text(encoding="utf-8")) for t in tree["talents"]):
        i,key=t["spellId"],t["fieldName"];curve=R.curves.get(i,[])
        for n,values in enumerate(have.get(key,[]),1):
            for r,v in enumerate(values):same((key,n,r+1),v,curve[n-1][r] if n<=len(curve) else R.points(i)[n-1])
        for n,e in enumerate(R.effects(i),1):
            field=mage.WORDS.get(R.ops.get(int(R.number(e,"Misc")))) if R.kind(e)[1] in ("ADD_PCT_MODIFIER","ADD_FLAT_MODIFIER") else None
            family,bits=R.mask(e)
            for name,s in spells.items():
                f,b=R.mask(R.head(s["id"]))
                if field and f==family and any(b.get(w,0)&v for w,v in bits.items()):reach.add((name,field,key,n))
    assert not mine-reach,mine-reach
    # What the masks name beside: a price or a cast for a copy that has none, two abilities that the engine wears for a time, and
    # talents that multiply a blow for a spell that deals none itself.
    copies={"overload","overload8","chainOverload","fireNovaBlast"}
    beside={q for q in reach-mine if not (q[0] in copies and q[1] in ("cost","cast","cd")) and q[2] not in ("lightningMastery","naturesSwiftness") and not (q[0]=="fireNova" and q[1] in ("direct","crit","bonus"))}
    assert not beside,beside
    # ---- auras
    for key,a in mage.lua(C.auras).items():
        i=a["id"]
        for field,want in dict(dur=R.of(i,"DurationMs")/1000,stacks=R.of(i,"MaxStack","ProcCharges"),cd=R.of(i,"CooldownMs","CategoryCooldownMs")/1000,icd=R.of(i,"ICDMs")/1000,chance=R.of(i,"ProcChance")).items():
            if field in a:same((key,field),a[field],want)
        for n,v in enumerate(a.get("e",[])):same((key,"points",n),v,R.points(i)[n])
        if "every" in a:same((key,"every"),a["every"],R.number(R.effects(i)[0],"PeriodMs")/1000)
    # ---- what only he can wear: the rows that the pieces name, and the points that ShamanCombat.lua plays
    items={i["id"]:i for i in json.loads((mage.FOREVER/"assets/database/db.json").read_text(encoding="utf-8"))["items"]}
    for item,points in {23199:33,228176:1,22395:2,272433:3000,263412:-5,249398:8,280607:1,19609:-20,278238:-1,23200:1,272432:50,278963:1000}.items():
        row=next(e["buffId"] for e in items[item]["itemEffects"]);same((item,"points"),points,R.points(row)[0])
    crystal=mage.lua(X.uses[19344]);use=next(e["onUse"] for e in items[19344]["itemEffects"])
    same("crystal",20,R.points(crystal["spell"])[0]);same("crystal price",20,R.points(crystal["spell"])[2]);same("crystal cd",crystal["cd"],use["cooldownMs"]/1000);same("crystal dur",crystal["dur"],R.of(crystal["spell"],"DurationMs")/1000)
    for set_id,steps in {185:5,187:5,1679:4}.items():
        e=mage.lua(X.bonuses[set_id])[steps];same((set_id,"ppm"),e["ppm"],R.of(e["id"],"RPPM"))
        same((set_id,"amount"),(e.get("mana") or [e.get("stats",{}).get("sp")])[0],R.points(e["spell"])[0])
        if "dur" in e:same((set_id,"dur"),e["dur"],R.of(e["spell"],"DurationMs")/1000)
    assert not wrong,wrong
    print("Numbers:",seen,"numbers of ShamanCombat.lua as in the spell rows of WoWSims, and",len(mine),"links between a talent and a spell OK")


# ---- the pages at level 60
PAGES='''
local token,role,level="SHAMAN","elemental",60
start();R=S.roles;W,B,P=S.workshop,S.bench,S.planner
-- The client knows one of the names: it comes before that of Texts.lua, except for an overload, that shares the name of its bolt.
C_Spell=C_Spell or {};local ask=C_Spell.GetSpellName
C_Spell.GetSpellName=function(id) return (id==15208 or id==10392) and "Éclair du client" or id==408438 and "Surcharge du client" or ask and ask(id) or nil end
S.state.talentString=learn(role,60);dress(60);reread();open()
assert(S.engine=="caster" and S.mana==S.class.combat and S.mana.caster and S.unit=="DPS" and not S.ep and not S.facts.available() and R.now.key==role,tostring(S.engine))
S.context.write(DeltaSimDB,"dungeon");S.changed();DeltaSimDB.iterations=100
-- What a sentence must never say to somebody who fights with spells, whatever the page.
local never={"dans le dos","de dos","coups blancs","coups automatiques","main droite et","poison","Voleur","Chasseur","Paladin","familier","Sceau","Débiter","Embuscade","combo","Attaque pernicieuse",
 "Cri de guerre","Grâce aérienne","Marque de mort","à la mêlée","Évocation","Déflagration","%%[sd]","%f[%a]nil%f[%A]","%f[%a]nan%f[%A]"}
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
for _,slot in ipairs({1,2,5,13,16,17,18}) do E.navigate(1);E.pickSlot(slot);screen("slot "..slot) end
says("slot 18","Totem")
E.enter(1)
-- Where the damage comes from: an overload is a source of its own, the burn of Flame Shock is part of it, a totem is there.
E.navigate(3);screen("fight")
says("fight","Éclair du client","Surcharge d’Éclair","Chaîne d’éclairs","Horion de flammes","Totem incendiaire","10 Puissance des sorts","que tu attaques à distance")
assert(not seen.fight:find("burn",1,true) and not seen.fight:find("Surcharge du client",1,true))
local icons=S.damageIcons(S.sheet);for name,a in pairs(S.results.abilities) do if a.dps>0 then local v=icons(name);assert(v.spell or v.id or name=="Touch of the Grave",name.." has no icon of its own") end end
S.context.write(DeltaSimDB,"solo");S.changed();screen("solo fight");S.context.write(DeltaSimDB,"dungeon");S.changed()
-- The five rooms of the workshop.
for _,q in ipairs({{"pieces",16},{"talents"},{"prep"},{"target"},{"sets"}}) do E.lab(q[1],q[2]);screen(q[1]) end
for _,aspect in ipairs({"enchant","stone"}) do E.lab("pieces",16);W.rooms.pieces.pick(16,aspect);screen(aspect) end
says("stone","dégâts des sorts","mana / 5 s");assert(not seen.stone:find("dégâts de l’arme",1,true))
-- Every relic has a number: what it does is fought, and told in words.
E.lab("pieces",18);screen("relics");local shown=0
for _,row in ipairs(W.rooms.pieces.shown) do if row.id then shown=shown+1;assert(not DeltaSimProfiles.partialItem(row.id),row.id) end end
assert(shown>=8,shown);says("relics","+33 dégâts pour Éclair et Chaîne d’éclairs.")
E.lab("prep");for _,part in ipairs({"group","drink","enemy"}) do W.rooms.prep.part=part;screen("prep "..part) end
says("prep group","Infusion de puissance","Jugement de sagesse","Totem de vague de mana");says("prep drink","dégâts des sorts");says("prep enemy","Malédiction des éléments")
assert(not seen["prep drink"]:find("dégâts d’Ombre",1,true) and not seen["prep drink"]:find("dégâts de Givre",1,true),"an elixir of a school that he does not cast")
E.lab("target");says("target","Ratés des sorts","Critique des sorts","Maîtrise de la foudre","Totem Fontaine de mana","Bouclier d’eau","Horion de flammes rang 6 appris")
assert(not seen.target:find("Priorités",1,true),"one list of priorities is no choice")
-- Each habit can be changed and comes back.
local list=S.mana.habits(S.sheet,function(key,negative) return {key=key,negative=negative} end)
assert(#list>=9,#list)
for _,o in ipairs(list) do
 assert(S.texts["play."..o.key] and S.texts["play."..o.key.."Tip"],o.key)
 W.change(function(b) b.options[o.key]=true end);assert(S.sheet.options[o.key]);screen("habit "..o.key)
 W.change(function(b) b.options[o.key]=nil end)
end
-- The searches: talents, habits, the best outfit of the bags, what another place gives.
E.lab("talents");W.rooms.talents.show("best");S.search.start("talents");screen("best talents");assert(S.search.found("talents"),"no answer about talents")
W.rooms.talents.show("models");screen("known builds");says("known builds","Élémentaire, focalisation");assert(not seen["known builds"]:find("Amélioration ",1,true));W.rooms.talents.show("races");screen("races");W.rooms.talents.show("trees")
E.lab("target");W.rooms.target.tune=true;S.search.start("habits");screen("best habits");assert(S.search.found("habits"),"no answer about habits");W.rooms.target.tune=nil
E.lab("sets");W.rooms.sets.view="best";P.run();screen("best outfit");assert(#S.outfit.results>0)
W.rooms.sets.view="list";W.rooms.sets.models=true;screen("models")
E.navigate(2);G.ask();local n=0;while G.awake and n<60000 do advance();n=n+1 end;screen("places");assert(G.ready and #G.places>4,#G.places);says("places","DPS")
for i=1,4 do E.navigate(4);E.settings=i;screen("settings "..i) end
-- A real fight beside the simulation, with a burst that was never used.
S.state.reviews={{at=1,dps=500,total=500*94,duration=94,label="Un boss",casts={[15208]=30},spells={[15208]=500*94}}};S.review.choose(1);E.navigate(3);E.real=true;S.review.compare();mockDrain(400000);screen("real fight");E.real=nil
-- A summoner that nobody measured stays open, and what a trinket does is told in words.
assert(DeltaSimProfiles.partialItem(14023) and not DeltaSimProfiles.partialItem(19344) and DeltaSimProfiles.partialItem(940))
assert(S.mana.tell(19344)=="+20 % de dégâts, sorts 20 % plus chers, 20 s toutes les 5 min",S.mana.tell(19344))
-- Several enemies: Fire Nova joins the habits, Magma Totem the damage.
DeltaSimDB.target.count=4;S.changed();E.lab("target");screen("several");says("several","Nova de feu");E.navigate(3);screen("several fight");says("several fight","Totem de magma","Nova de feu");DeltaSimDB.target.count=nil;S.changed()
-- Points instead of fights for who asks: WoWSims publishes weights for him, the first caster of the addon who has both.
S.toggleMode(true);mockDrain(100000);assert(S.ep and S.unit=="EP" and S.engine=="caster")
for page=1,4 do E.navigate(page);screen("points "..page) end
says("points 1"," EP");E.pickSlot(18);screen("points relic")
for _,room in ipairs({"pieces","talents","prep","target","sets"}) do E.lab(room,room=="pieces" and 16 or nil);screen("points "..room) end
S.toggleMode(false);mockDrain(100000);assert(not S.ep and S.unit=="DPS" and S.engine=="caster")
-- The one who strikes has an engine of his own (tests/enhancement.py). The one who heals counts what he heals (tests/shaman_heal.py).
R.choose("enhancement");mockDrain(100000);assert(R.now.key=="enhancement" and S.engine=="mana" and not S.mana.caster and S.unit=="DPS")
R.choose("restoration");mockDrain(100000);assert(R.now.key=="restoration" and S.engine=="caster" and S.mana.heals and S.unit=="HPS")
E.navigate(1);S.Draw();assert(not S.lastDrawError,S.lastDrawError)
R.choose(nil);mockDrain(100000);assert(R.now.key==role and S.engine=="caster" and S.unit=="DPS")
for _,c in ipairs({"","sacs","objectifs","combat","bilan","atelier","talents","preparation","boss","tenue","contexte solo","contexte donjon","verdict 17068","quetes","role","points","dps","debug","aide"}) do
 printed={};SlashCmdList.DELTASIM(c);mockDrain(100000)
 for _,line in ipairs(printed) do for _,word in ipairs(never) do assert(c:find("poison") or not line:find(word),c..": "..line) end end
end
mockEvent("PLAYER_LOGOUT")
'''
def pages():
    """Everything a level 60 Elemental opens: names of spells, statistics of a caster, his habits, the searches, the relics."""
    import classes
    vm=classes.session("SHAMAN",60)
    vm.execute(PAGES,name="pages")
    # The sheet comes back at the next login, with the fights.
    again=classes.session("SHAMAN",60,vm.eval("serialize(DeltaSimDB)"))
    again.execute('start();assert(S.engine=="caster" and S.roles.now.key=="elemental" and S.sheet and not S.sheet.fallback)')
    print("Pages of a level 60 Elemental: five pages, five rooms, every habit, the relics, the searches, a real fight, points on request, the two other roles, the next login OK")
def arrival():
    """From 59 to 60: statistics and the fights to come, then fights with the whole sheet. Talents that the client hides."""
    import classes
    vm=classes.session("SHAMAN",59)
    vm.execute('''
local token,level="SHAMAN",59
start();S.state.talentString=learn("elemental",59);dress(59);reread();open()
assert(not S.engine and not S.mana and S.facts.available() and S.unit=="" and S.roles.fights())
-- What a piece will be worth at level 60, with the talents of the destination: a number and its margin.
DeltaSimDB.duration,DeltaSimDB.durationVariation=15,0
for _,b in ipairs(H.builds()) do if b.role=="elemental" then H.choose(b);break end end
settle();assert(H.applies() and H.now and H.now.ref and not H.now.ref.error and H.now.ref.sp,tostring(H.lastError))
local later=0;for _,item in ipairs(S.loot.bags) do local v=S.verdict.current(item);assert(v.method=="facts" and not v.delta);if v.ahead then later=later+1;assert(v.ahead.row.unit=="DPS" and v.ahead.row.margin) end end
assert(later>0,"no answer for level 60");H.choose(nil)
levelUp(60);settle();S.state.talentString=learn("elemental",60);reread()
assert(S.engine=="caster" and S.mana and S.unit=="DPS" and S.sheet.engine=="caster" and not S.facts.available(),tostring(S.engine))
S.simulate(false,true,true);mockDrain(200000);assert(S.results and S.results.dps>100)
''',name="arrival")
    # The client hides the talents: the known build of the role that he chose stands in, and the page says it.
    vm=classes.session("SHAMAN",60)
    vm.execute('''
start();S.state.talentString=nil;S.roles.choose("elemental");mockDrain(60000);dress(60);reread()
assert(S.engine=="caster" and S.live.fallback and S.live.talents.lightningOverload and not S.live.talents.maelstromWeapon)
local said;for _,w in ipairs(DeltaSimProfiles.build(S.sheet,DeltaSimDB).warnings) do if w:find("Talents illisibles",1,true) and w:find("Élémentaire",1,true) then said=true end end
assert(said,"nothing says that these talents are not his")
''',name="hidden talents")
    print("From level 59 to 60: answers for later, then the fights begin, and hidden talents are told OK")

if __name__=="__main__":
    import parallel
    jobs=[(name,()) for name in ("statistics","numbers","rules","pages","arrival")]
    wanted=[a for a in sys.argv[1:] if not a.startswith("-") and not a.endswith(".zip")]
    parallel.run("shaman",[j for j in jobs if not wanted or j[0] in wanted])
    print("Shaman OK")
