"""The Warlock: his statistics digit for digit, the rules of his spells and of his demon, his pages at level 60. See
docs/DEMONISTE.md.

python tests/warlock.py               everything that needs only the files of the addon, and the numbers of WarlockCombat.lua
                                      against the spell rows of WoWSims when .ref/forever is there
python tests/warlock.py rules pages   only these parts

Each rule is checked on one fight played event by event (E.trace), against the number of the spell rows or of the Go code of
the pinned revision, whose file is named beside it. tests/mage.py holds the bare character and the player of fights."""
import json,re,sys
import casters,mage,modules
def fights():
    vm=modules.load("WARLOCK");vm.execute(mage.FIGHT,name="tests/mage.py");vm.execute(FIGHT,name="tests/warlock.py");return vm
FIGHT=r'''
-- The spells of a log, in order, without their times or with them.
function times(list,name) local out={};for _,e in ipairs(list) do if e.name==name then out[#out+1]=e.t end end;return out end
function first(list,name,from) for _,e in ipairs(list) do if e.name==name and e.t>=(from or -100) then return e end end end
-- A tick of damage over time: base points, share of the power, then what multiplies them.
function tick(key,p,mult) local d=C.spells[key].dot;return (d.tick+d.coef*(p.sp+p.power[C.spells[key].school]))*(mult or 1) end
quiet={noCorruption=true,noImmolate=true,noSiphon=true,noDoom=true,noAmplify=true}
-- p.sp and nothing else, the same number everywhere.
function strong(n) return function(p) p.sp=n;p.power.shadow,p.power.fire=0,0 end end
'''

def statistics():
    """Every sheet of the references: Intellect, Spirit, Stamina, mana, health, power, hit, crit, haste, to the last digit."""
    vm=casters.load("WARLOCK");n=0
    # The lists of the reference use Headmaster's Charge before the fight: its sheets are read earlier. Demonic Knowledge comes
    # with the demon as the fight begins, where the sheet of the addon has it already.
    vm.execute("DeltaSimCasters.buffs.headmastersCharge={}")
    fields=dict(intellect=3,spirit=13,stamina=2,mana=30,mp5=31,sp=5,pierce=12,maxHealth=29)
    for kind in ("","varied","multi","gear"):
        for x in casters.cases("WARLOCK",kind):
            p=casters.profile(vm,"WARLOCK",x);s,q=x["Stats"],x["Pseudo"]
            want={k:s[i] for k,i in fields.items()}|dict(spellHit=q[13],spellCrit=q[15],castSpeed=q[19]*(1+s[19]/1000))
            want["sp"]+=.6*vm.globals().DeltaSimClasses.active.combat.V(p.talents,"demonicKnowledge") if p.demon else 0
            have={k:p[k] for k in want}|{k:p.power[k] for k in ("arcane","fire","frost","shadow")}
            want|=dict(arcane=s[6],fire=s[7],frost=s[8],shadow=s[11])
            assert all(abs(have[k]-v)<1e-6 for k,v in want.items()),(x["Name"],x["GearName"],x["State"],x["Race"],{k:(have[k],v) for k,v in want.items() if abs(have[k]-v)>=1e-6})
            n+=1
    print("Statistics:",n,"sheets as in WoWSims, to the last digit OK")

RULES={
# ---- clocks
"cast times":r'''
-- Bane takes half a second from Shadow Bolt, Immolate and Incinerate, two seconds from Soul Fire (talents_destruction.go).
local log=play(bare("ruin",60,{rich=true,options=quiet}))
local bolts=times(log.cast,"Shadow Bolt")
near(bolts[4]-bolts[3],2.5,"Shadow Bolt");near(first(log.landed,"Shadow Bolt").t-bolts[1],1,"twenty yards at twenty yards a second")
log=play(bare("destruction",60,{rich=true,options={noConflagrate=true,noShadowburn=true,noDoom=true,noCorruption=true}}))
local fires=times(log.cast,"Incinerate");near(fires[3]-fires[2],2,"Incinerate")
log=play(bare("ruin",60,{rich=true,options=quiet,change=function(p) p.castSpeed=1.33 end}))
bolts=times(log.cast,"Shadow Bolt");near(bolts[4]-bolts[3],1.88,"with 33 % of haste, to the millisecond")
''',
"the start":r'''
-- The first spell begins at nine tenths of its cast and of its flight before the fight, a second one a tenth of a second before
-- (prepullActions of the builds): Soul Fire takes 4 s and 24 yards a second.
local log=play(bare("destruction",30,{rich=true}))
near(log.cast[1].t,-.9*(4+20/24)+4,"Soul Fire is cast");assert(log.cast[1].name=="Soul Fire" and log.cast[2].name=="Immolate",log.cast[2].name)
near(log.cast[2].t,-.1+1.5,"Immolate");near(first(log.landed,"Soul Fire").t,-.9*(4+20/24)+4+20/24,"Soul Fire lands")
log=play(bare("ruin",30,{rich=true}));assert(log.cast[1].t==0 and log.cast[1].name=="Curse of the Elements",log.cast[1].name)
''',
# ---- blows
"plain hits":r'''
-- Base points, the share of the power, Shadow Mastery on the Shadow, Agonizing Flames on every spell of Destruction, the curse.
local p=bare("ruin",60,{rich=true,options=quiet,change=strong(500)})
near(first(play(p).landed,"Shadow Bolt").amount,hit("shadowBolt",p,1.10*1.10*1.10),"Shadow Bolt")
p=bare("destruction",60,{rich=true,change=strong(500)})
local log=play(p)
local flames,curse=1.10,1.10
near(first(log.landed,"Soul Fire").amount,hit("soulFire",p,flames),"Soul Fire, before the curse")
near(first(log.landed,"Conflagrate").amount,hit("conflagrate",p,flames*curse),"Conflagrate")
near(first(log.landed,"Shadowburn").amount,hit("shadowburn",p,flames*curse*1.20),"Shadowburn, after Conflagrate")
-- With an Immolate on the target, a quarter more (incinerate.go); Shadowburn has left its own fifth.
near(first(log.landed,"Incinerate").amount,hit("incinerate",p,flames*curse*1.25*1.20),"Incinerate")
''',
"critical strikes":r'''
-- Ruin doubles what a critical strike adds to a spell of Destruction, Pandemic to damage over time: one half more becomes twice.
local p=bare("ruin",60,{rich=true,crit=true,options={noDoom=true},change=strong(300)})
local log=play(p)
local bolt=first(log.landed,"Shadow Bolt");assert(bolt.critical);near(bolt.amount,hit("shadowBolt",p,1.10*1.10*1.10*2),"Shadow Bolt")
near(first(log.landed,"Corruption").amount,tick("corruption",p,1.10*1.10*1.10*2),"a tick of Corruption")
''',
"misses":r'''
-- 17 % against level 63, less the hit of the sheet; a spell that resists all or nothing misses a sixth of a point less for each
-- point of Spell Piercing (sim/core/spell_resistances.go, binaryHitChance).
local p=bare("destruction",180,{miss=true,options={noDoom=true},change=function(p) p.spellHit,p.pierce,p.mana=2,60,1e7 end})
local r=E.Run(p,300,1)
local function share(name) local a=r.abilities[name];return 100*a.miss/a.casts end
for name,want in pairs({Incinerate=5,Immolate=5,Shadowburn=5,Conflagrate=15,Corruption=15}) do
 local n=r.abilities[name].casts*300
 assert(math.abs(share(name)-want)<4*math.sqrt(want*(100-want)/n),name..": "..share(name).." instead of "..want)
end
''',
# ---- damage over time
"ticks":r'''
-- Six ticks of Corruption every three seconds, Improved Corruption and Shadow Mastery; the last one falls as it ends.
local p=bare("ruin",60,{rich=true,options={noDoom=true,noImmolate=true,noSiphon=true},change=strong(400)})
local log=play(p)
local cast,ticks=times(log.cast,"Corruption"),only(log.landed,"Corruption")
for i=1,6 do near(ticks[i].t,cast[1]+3*i,"tick "..i);near(ticks[i].amount,tick("corruption",p,1.10*1.10*1.10),"its damage") end
assert(cast[2]>=cast[1]+18 and cast[2]<cast[1]+18+2.6,cast[2])
-- Siphon Life: ten in thirty seconds. Immolate: five in fifteen, after its blow.
log=play(bare("ruin",60,{rich=true,change=strong(400)}))
local siphon,burn=times(log.landed,"Siphon Life"),times(log.landed,"Immolate burn")
near(siphon[2]-siphon[1],3,"Siphon Life");near(burn[5]-burn[1],12,"Immolate")
''',
"Bane of Agony":r'''
-- Half of its base for the first third, the whole, then half more; its share of the power never changes. Amplify Curse adds half
-- to all of it, the talent and Shadow Mastery a tenth each (agony.go).
local p=bare("ruin",60,{rich=true,options={noDoom=true,noCorruption=true,noImmolate=true,noSiphon=true},change=strong(300)})
local log=play(p)
local d,ticks=C.spells.baneOfAgony.dot,only(log.landed,"Bane of Agony")
for i=1,12 do
 near(ticks[i].t-ticks[1].t,2*(i-1),"tick "..i)
 near(ticks[i].amount,(d.tick*(i<=4 and .5 or i<=8 and 1 or 1.5)+d.coef*300)*1.10*1.10*1.10*1.5,"tick "..i)
end
near(ticks[13].amount,(d.tick*.5+d.coef*300)*1.10*1.10*1.10,"the next one, without Amplify Curse")
''',
"Bane of Doom":r'''
-- One blow after a minute, that waits for the end of the fight to have room; and one Bane at a time on an enemy (doom.go).
local p=bare("ruin",150,{rich=true,change=strong(300)})
local log=play(p)
local cast,blow=times(log.cast,"Bane of Doom"),only(log.landed,"Bane of Doom")
assert(#cast==2 and #blow==2);near(blow[1].t,cast[1]+60,"after a minute");near(blow[1].amount,tick("baneOfDoom",p,1.10*1.10),"its damage")
for _,e in ipairs(only(log.landed,"Bane of Agony")) do assert(e.t>blow[2].t,"two Banes at once") end
''',
"Life Tap":r'''
-- 424 mana and a point for each point of Spirit, a fifth more with the talent, a fifth more with five pieces of Demonheart (lifetap.go).
local p=bare("ruin",120,{options=quiet})
local log=play(p)
assert(#times(log.cast,"Life Tap")>10);near(log.gain[1].amount,(424+p.spirit)*1.20,"Life Tap")
p=bare("ruin",120,{options=quiet,change=function(p) p.sets[2100]=5 end});near(play(p).gain[1].amount,(424+p.spirit)*1.40,"with five pieces")
''',
"the curse":r'''
-- A tenth more from everything, once it is on the target. Kept by another Warlock, it is there from the start.
local p=bare("demoShadow",60,{rich=true,change=strong(300)})
local log=play(p)
local bolts=only(log.landed,"Shadow Bolt")
-- The Imp that is gone, the link, the Succubus that is out; Agonizing Flames and Decimation on the bolt, Improved Corruption.
local steady=1.15*1.03*1.10
local shadow,rot=steady*1.10*1.06,steady*1.02
near(bolts[1].amount,hit("shadowBolt",p,shadow),"the first one left before the curse");near(bolts[2].amount,hit("shadowBolt",p,shadow*1.10),"the next one")
p=bare("demoShadow",60,{rich=true,options={noCurse=true},target={curseOfElements=true},change=strong(300)})
log=play(p);assert(#times(log.cast,"Curse of the Elements")==0);near(first(log.landed,"Shadow Bolt").amount,hit("shadowBolt",p,shadow*1.10),"already there")
near(first(log.landed,"Corruption").amount,tick("corruption",p,rot*1.10),"a tick too")
''',
# ---- buffs
"Shadow Trance":r'''
-- Nightfall: a tick of Corruption, of Wrack or of a drain in twenty-five; the next Shadow Bolt costs no time (talents_affliction.go).
local p=bare("wrack",300,{rich=true})
local log=play(p)
local n=0
for i=2,#log.cast do local e=log.cast[i];if e.name=="Shadow Bolt" then n=n+1;assert(not log.cast[i+1] or log.cast[i+1].t-e.t>=1.5-1e-6);assert(e.t-log.cast[i-1].t>=1.5-1e-6) end end
assert(n>=3,n)
local r=E.Run(p,200,1);local ticks=r.abilities.Corruption.ticks+r.abilities.Wrack.ticks
-- One in six comes while the one before still waits for the end of the channel.
local share=(r.abilities["Shadow Bolt"].casts-1)/ticks;assert(share>.030 and share<.037,share)
''',
"Shadow Vulnerability":r'''
-- A critical Shadow Bolt: a fifth more from the Shadow for twelve seconds, a hundredth of a second later (talents_destruction.go).
local p=bare("ruin",40,{rich=true,crit=true,options={noDoom=true,noImmolate=true,noSiphon=true},change=strong(300)})
local log=play(p)
assert(#only(log.landed,"Corruption")>=10)
local lands=first(log.landed,"Shadow Bolt").t
for _,e in ipairs(only(log.landed,"Corruption")) do near(e.amount,tick("corruption",p,1.10*1.10*1.10*2*(e.t>lands and 1.20 or 1)),"Corruption at "..e.t) end
''',
"Shadow and Flame":r'''
-- Conflagrate leaves a fifth more Shadow, Shadowburn a fifth more Fire, for twenty seconds; Immolate goes on burning.
local p=bare("destruction",60,{rich=true,options={noDoom=true},change=strong(300)})
local log=play(p)
local burn,boom=first(log.landed,"Conflagrate").t,first(log.landed,"Shadowburn").t
for _,e in ipairs(only(log.landed,"Corruption")) do if e.t<20 then near(e.amount,tick("corruption",p,1.10*1.10*(e.t>burn and 1.20 or 1)),"Corruption at "..e.t) end end
for _,e in ipairs(only(log.landed,"Immolate burn")) do if e.t>2 and e.t<20 then near(e.amount,tick("immolate",p,1.10*1.10*(e.t>boom and 1.20 or 1)),"Immolate at "..e.t) end end
local blows=times(log.cast,"Conflagrate");for i=2,#blows do assert(blows[i]-blows[i-1]>=10-1e-6) end
-- Without the talent, Conflagrate puts the fire out.
p=bare("destruction",60,{rich=true,talents={shadowAndFlame=false},options={noDoom=true}});log=play(p)
local out=first(log.landed,"Conflagrate").t;local again=first(log.cast,"Immolate",out).t
for _,e in ipairs(only(log.landed,"Immolate burn")) do assert(e.t<=out or e.t>again) end
''',
"Decimation":r'''
-- Below 35 % of the health, Searing Pain and Shadow Bolt make Soul Fire two fifths faster and free of any shard (EV-0232).
local p=bare("demoFire",100,{rich=true,options=quiet})
local log=play(p)
for i,e in ipairs(log.cast) do if e.name=="Soul Fire" and i>1 then assert(e.t>=65+2.4-1e-6,e.t);near(e.t-log.cast[i-1].t,2.4,"its cast");n=(n or 0)+1 end end
assert(n>=4,n)
''',
"Demonic Brand":r'''
-- Searing Pain leaves six charges. Each hit of the demon spends one: 34 levels at one and a half, 14 to 17, 7.8 % of the power
-- (pets.go, registerDemonicBrand), and what multiplies the demon.
local p=bare("demoShadow",30,{rich=true,change=strong(500)})
local log=play(p)
local mult=1.10*1.03*1.10*1.10
-- What the demon did before the first Searing Pain leaves no mark.
local sear,late=first(log.landed,"Searing Pain").t,0
for _,e in ipairs(log.landed) do if e.t<=sear and (e.name=="Demon Attack" or e.name=="Lash of Pain") then late=late+1 end end
local n=0
for _,e in ipairs(only(log.landed,"Demonic Brand")) do n=n+1;assert(e.amount>=(51+14+.078*500)*mult-1e-6 and e.amount<=(51+17+.078*500)*mult+1e-6,e.amount) end
-- Six charges go in ten seconds or so: a hit may find none left before the next Searing Pain.
local hits=#only(log.landed,"Demon Attack")+#only(log.landed,"Lash of Pain")-late;assert(n<=hits and n>=hits-3 and n>=6,n.." of "..hits)
p=bare("demoShadow",30,{rich=true,options={noBrand=true}});assert(#only(play(p).landed,"Demonic Brand")==0)
''',
"Wrack":r'''
-- A tick each second for six, 25.2 and 35 points, 20 % of the power, 12 % more for each of the three effects on the target, which
-- tick twice as often meanwhile (wrack.go).
local p=bare("wrack",60,{rich=true,talents={nightfall=false},change=strong(300)})
local log=play(p)
local cast=first(log.cast,"Wrack").t
local ticks=only(log.landed,"Wrack")
near(ticks[1].t,cast+1,"the first tick");near(ticks[1].amount,tick("wrack",p,1.15*1.10*1.10*1.36),"its damage")
local rot={};for _,t in ipairs(times(log.landed,"Corruption")) do if t>cast and t<cast+6 then rot[#rot+1]=t end end
for i=2,#rot do near(rot[i]-rot[i-1],1.5,"Corruption during Wrack") end
assert(#rot>=3,#rot)
-- It is cut when Corruption or Bane of Agony has ended, never before two ticks.
local cut=0
for i,e in ipairs(log.cast) do if e.name=="Wrack" and log.cast[i+1] then local d=log.cast[i+1].t-e.t;assert(d>=2,d);if d<6 then cut=cut+1 end end end
assert(cut>=1,cut)
''',
# ---- the demon
"the Succubus":r'''
-- She walks sixteen yards at eight a second, strikes every two seconds and casts Lash of Pain every twelve (pets.go).
local p=bare("ruin",120,{rich=true,options=quiet,change=strong(1000)})
local log=play(p)
for _,t in ipairs(times(log.landed,"Demon Attack")) do near((t-1.875)%2>1 and (t-1.875)%2-2 or (t-1.875)%2,0,"a blow at "..t) end
local lash=times(log.landed,"Lash of Pain");assert(lash[1]>=2 and lash[1]<2.35,lash[1]);for i=2,#lash do near(lash[i]-lash[i-1],12,"Lash of Pain") end
near(first(log.landed,"Lash of Pain",20).amount,(50+.429*100)*1.10,"a tenth of his power")
-- Between .785 and 1.215 of 69.8 % of what a creature of level 60 does in two seconds, her attack power, less 17 %; armor.
local low,high=C.demons.Succubus.swing[1],C.demons.Succubus.swing[2]
near((low+high)/2,.698*2*72.54349517822266,"her blow")
for _,e in ipairs(only(log.landed,"Demon Attack")) do
 local a=5500/(5500+3731)
 assert(e.amount>=(low+(186+170)/7)*.83*a*.55-1e-6 and e.amount<=(high+(186+170)/7)*.83*a+1e-6,e.amount)
end
''',
"the Imp":r'''
-- Firebolt after Firebolt, two seconds each, sixteen yards a second, from a second before the fight; half of 44 points and 57 % of
-- its power, Improved Imp, Unholy Power, the link, Master Demonologist. It stops when its mana is gone.
local p=bare("demoFire",60,{rich=true,change=strong(1000)})
local log=play(p)
local bolts=only(log.landed,"Firebolt")
near(bolts[1].t,-1+2+1.25,"the first one");near(bolts[3].t-bolts[2].t,2,"one after the other")
near(bolts[4].amount,math.floor(44+.5)*1.30*1.10*1.03*1.10*1.10+(1.2+.571*(100+60))*1.30*1.10*1.03*1.10*1.10,"its damage")
p=bare("demoFire",300,{options={noDoom=true},talents={demonicEnergies=false},change=function(p) p.intellect=20 end});log=play(p);bolts=times(log.landed,"Firebolt")
local longest=0;for i=2,#bolts do longest=math.max(longest,bolts[i]-bolts[i-1]) end;assert(longest>8,"an Imp without mana waits: "..longest)
''',
"what it takes of him":r'''
-- Every 5.25 seconds only (core/pet.go): the power of a trinket comes late to the demon, and leaves it late.
local p=bare("demoFire",60,{rich=true,gear={[13]=18820},change=strong(500)})
local log=play(p)
local least,most=1e9,0
local bolts={};for _,e in ipairs(only(log.landed,"Firebolt")) do if e.t>4 then bolts[#bolts+1]=e end end -- under the curse
for _,e in ipairs(bolts) do least,most=math.min(least,e.amount),math.max(most,e.amount) end
local use=first(log.major,"Talisman of Ephemeral Power").t
near(most/least,(45.2+.571*(67.5+60))/(45.2+.571*(50+60)),"a tenth of 175",1e-3)
for _,e in ipairs(bolts) do if e.t-1.25>use+5.25 and e.t-1.25<use+15 then near(e.amount,most,"Firebolt at "..e.t) elseif e.t-1.25<use then near(e.amount/least,e.amount<most and 1 or most/least,"before") end end
''',
"the haste that he lends":r'''
-- A rating of haste goes whole to the blows of the demon and to its casts (pets.go, petStatInheritance), the haste of his stone to
-- its casts alone (core/pet.go, dynamicMeleeSpeedInheritance): Shard of the Defiler, 150 of rating.
local function gap(name,which,how) how.rich=true;local list=times(play(bare(which,60,how)).landed,name);return list[5]-list[4] end
local shard,stone,staff={[16]=17142},{[13603]=true},{[16]=22383}
near(gap("Firebolt","demoFire",{}),2,"the Imp",2e-3);near(gap("Firebolt","demoFire",{gear=shard}),2/1.15,"the rating, a cast",2e-3)
near(gap("Demon Attack","ruin",{}),2,"the Succubus",2e-3);near(gap("Demon Attack","ruin",{gear=shard}),2/1.15,"the rating, a blow",2e-3)
near(gap("Firebolt","demoFire",{gear=staff,consumes=stone}),2/1.02,"the stone, a cast",2e-3);near(gap("Demon Attack","ruin",{gear=staff,consumes=stone}),2,"the stone, a blow",2e-3)
''',
"the demon that is gone":r'''
-- The Imp leaves 15 % of Shadow, the Succubus 15 % of Fire, the Voidwalker 2 % of the mana every four seconds.
local function rot(gift) local p=bare("wrack",60,{rich=true,options={gift=gift},change=strong(300)});return first(play(p).landed,"Corruption").amount end
near(rot("Imp")/rot("Succubus"),1.15,"the Imp")
local p=bare("wrack",60,{options={gift="Voidwalker"}})
local log,n=play(p),0;for _,e in ipairs(log.gain) do if math.abs(e.amount-.02*p.mana)<1e-6 then n=n+1;near(e.t,4*n,"every four seconds") end end;assert(n==15,n)
-- Alone, the talent leaves him alone; with Demonic Pact another one comes.
assert(p.demon==nil and p.gift=="Voidwalker");p=bare("demoFire",10);assert(p.demon=="Imp" and p.gift=="Succubus")
''',
# ---- pieces
"sets":r'''
-- item_sets.go: Doomcaller, Plagueheart, Demoniac, Unspoken Names, the battlegrounds.
local function sheet(build,sets,options) return bare(build,60,{rich=true,options=options,change=function(p) p.sp=300;for id,n in pairs(sets) do p.sets[id]=n end end}) end
local function of(name,log) return first(log.landed,name).amount end
local a,b=play(sheet("ruin",{})),play(sheet("ruin",{[499]=5}))
near(of("Immolate",b)/of("Immolate",a),1.05,"Immolate");near(of("Immolate burn",b)/of("Immolate burn",a),1.05,"its burn")
near(first(b.cast,"Shadow Bolt").cost/first(a.cast,"Shadow Bolt").cost,.85,"the price of Shadow Bolt")
near(of("Corruption",play(sheet("ruin",{[529]=4})))/of("Corruption",a),1.12,"Corruption");near(of("Corruption",play(sheet("ruin",{[481]=3})))/of("Corruption",a),1.02,"Corruption, Demoniac")
near(of("Lash of Pain",play(sheet("ruin",{[500]=3})))/of("Lash of Pain",a),1.05,"the demon",1e-3)
local plain,quick=times(play(sheet("demoFire",{})).cast,"Immolate"),times(play(sheet("demoFire",{[391]=3})).cast,"Immolate")
near(plain[1]-quick[1],.2,"a fifth of a second less")
''',
"trinkets":r'''
-- The Black Book doubles the demon for thirty seconds (items.go), Hazza'rah's Charm of Destruction adds ten points of critical strikes.
local p=bare("demoFire",60,{rich=true,gear={[13]=19337},change=strong(300)})
local log=play(p)
local a,b=first(log.landed,"Firebolt",10).amount,first(log.landed,"Firebolt",40).amount;near(a/b,2,"The Black Book")
p=bare("wrack",60,{rich=true,gear={[13]=19337}});assert(#play(p).major==0,"nobody to double")
p=bare("ruin",20,{rich=true,options=quiet,gear={[13]=19957},change=function(p) p.spellCrit=90-1e-6 end});log=play(p)
for _,e in ipairs(only(log.landed,"Shadow Bolt")) do assert(e.critical) end
''',
"Revelation":r'''
-- The next direct spell strikes critically, and uses it up (sim/common/forever/enchants.go, EV-0149).
-- Malevolence gives five points: with five less, nothing else is ever critical.
local p=bare("ruin",300,{rich=true,options=quiet,ench={[16]=8217},gear={[16]=944},change=function(p) p.spellCrit=-5 end})
local log=play(p)
local n=0;for _,e in ipairs(only(log.landed,"Shadow Bolt")) do if e.critical then n=n+1 end end;assert(n>=3 and n<20,n)
p=bare("ruin",300,{rich=true,options=quiet,gear={[16]=944},change=function(p) p.spellCrit=-5 end})
for _,e in ipairs(play(p).landed) do assert(not e.critical) end
-- Hellfire: each second is a spell of its own. It rolls the enchant on the first enemy that it lands on, and the next second
-- strikes everybody critically, then the effect is gone: 8 seconds in 108 (OncePerCast, sim/common/forever/enchants.go).
local r=E.Run(bare("demoShadow",170,{rich=true,gear={[16]=944},ench={[16]=8217},target={count=6},change=function(p) p.spellCrit=-5 end}),60,3).abilities.Hellfire
assert(r.casts>5 and math.abs(r.crits/(r.crits+r.hits)-.08/1.08)<.008,r.crits/(r.crits+r.hits))
''',
"Touch of the Grave":r'''
-- A spell that only leaves damage over time sets it off too (sim/core/racials.go, RequireDamageComponent).
local p=bare("wrack",300,{rich=true,race="Undead",talents={nightfall=false}})
local r=E.Run(p,100,1);assert(r.abilities["Touch of the Grave"].casts+r.abilities["Touch of the Grave"].hits>5,r.abilities["Touch of the Grave"].hits)
''',
"mana of the judgement":r'''
-- 59 mana for one landed spell in two, what only leaves damage over time included; the curse and the ticks give nothing.
local p=bare("wrack",120,{rich=true,buffs={judgementOfWisdom=true}});p.mana=5000
local r=E.Run(p,1,1);local log=play(p);local n,landed=0,0
for _,e in ipairs(log.gain) do if e.amount==59 then n=n+1 end end
for _,e in ipairs(log.cast) do if e.name~="Curse of the Elements" and e.name~="Life Tap" then landed=landed+1 end end
assert(n>landed*.25 and n<landed*.75,n.." of "..landed)
''',
# ---- several enemies
"each enemy":r'''
-- A curse on each, a Bane on each, the effects of the list on each, then Hellfire from three enemies on (demo_fire_brand.build.json).
local p=bare("demoFire",90,{rich=true,target={count=4},change=strong(300)})
local log=play(p)
assert(#times(log.cast,"Curse of the Elements")==4 and #times(log.cast,"Bane of Agony")>=3)
local fire=times(log.cast,"Hellfire");assert(#fire>=3);local ticks=times(log.landed,"Hellfire")
local n=0;for _,t in ipairs(ticks) do if t>fire[1] and t<=fire[1]+15+1e-6 then n=n+1 end end;assert(n==60,n.." blows in fifteen seconds")
near(ticks[1],fire[1]+1,"a tick each second")
''',
"Siphon Life":r'''
-- The lists of the page that never name it cast it right after Corruption while thirty seconds remain, on each enemy (WarlockCombat.lua).
for _,build in ipairs({"destruction","demoFire","demoShadow"}) do for count=1,2 do
 local log=play(bare(build,100,{rich=true,talents={siphonLife=1},options={noDoom=true},target={count=count}}))
 local all=times(log.cast,"Siphon Life");assert((#all==3 or count==2 and #all==4) and all[#all]<70,build.." "..#all)
 assert(#times(play(bare(build,100,{rich=true,talents={siphonLife=1},options={noSiphon=true}})).cast,"Siphon Life")==0)
end end
''',
"Bane of Havoc":r'''
-- 15 % of what wounds the others wounds the one that holds it (bane_of_havoc.go).
local p=bare("destruction",60,{rich=true,target={count=2},change=strong(300)})
local r=E.Run(p,20,1)
local whole=0;for name,a in pairs(r.abilities) do if name~="Bane of Havoc" and not name:find("Demon") and name~="Lash of Pain" then whole=whole+a.dps end end
local havoc=r.abilities["Bane of Havoc"].dps;assert(havoc>.05*whole and havoc<.15*whole,havoc/whole)
''',
"a round":r'''
-- The other list lays the same effect on every enemy before anything else, and a Bane that misses goes to the next (strictMultidot).
local log=play(bare("ruin",60,{rich=true,target={count=4},change=strong(300)}))
local n=0;for i,e in ipairs(log.cast) do if e.name=="Corruption" then n=n+1 elseif n>0 then break end end;assert(n==4,n)
-- Enemies that leave take their effects with them.
local p=bare("ruin",60,{rich=true,target={count=4,addStart=0,addEnd=20},change=strong(300)});log=play(p)
local late={};for _,t in ipairs(times(log.landed,"Corruption")) do if t>21 then late[#late+1]=t end end
for i=2,#late do assert(late[i]-late[i-1]>=3-1e-6,"one enemy is left") end
''',
# ---- what the player decides
"habits":r'''
local names={noDoom="Bane of Doom",noCorruption="Corruption",noSiphon="Siphon Life",noImmolate="Immolate",noAmplify="Amplify Curse",noConflagrate="Conflagrate",noShadowburn="Shadowburn",noCurse="Curse of the Elements"}
for key,name in pairs(names) do
 local build=(key=="noConflagrate" or key=="noShadowburn") and "destruction" or "ruin"
 local with,without=E.Run(bare(build,150,{rich=true,change=strong(300)}),1,1).abilities[name],E.Run(bare(build,150,{rich=true,options={[key]=true},change=strong(300)}),1,1).abilities[name]
 assert(with and with.casts>0 and (not without or without.casts==0),key)
end
assert(#times(play(bare("demoFire",100,{rich=true,options={noSoul=true}})).cast,"Soul Fire")==1)
-- The books: another rank, another blow.
local p=bare("ruin",30,{rich=true,options={bookBolt=true,noCorruption=true,noImmolate=true,noSiphon=true,noDoom=true,noAmplify=true},change=strong(100)})
near(first(play(p).landed,"Shadow Bolt").amount,hit("shadowBoltBook",p,1.10*1.10*1.10),"rank 10")
''',
"lists":r'''
-- The talents choose the list; only what they can play is offered.
local D=DeltaSimClasses.active.combat
local function of(name) return DeltaSimCharacter.ParseTalentString(DeltaSimPresets[presetOf(name)].code) end
for _,name in ipairs({"wrack","ruin","demoFire","demoShadow","destruction"}) do assert(D.style({talents=of(name),options={}})==name,name) end
-- Without the talent that carries it, a list gives way to another one (docs/DEMONISTE.md).
for _,q in ipairs({{"wrack","wrack","destruction"},{"demoFire","improvedImp","demoFire"},{"demoFire","demonicBrand","demoFire"},{"demoShadow","demonicBrand","ruin"},{"destruction","shadowAndFlame","destruction"}}) do local T=of(q[1]);T[q[2]]=nil;assert(D.style({talents=T,options={}})==q[3],q[1]) end
-- Against several enemies the two lists of Affliction leave their place to the one that burns them all, and the Shadow list of Demonology to
-- the one that feeds the fire, unless he chose them.
for _,q in ipairs({{"ruin",1,"ruin"},{"ruin",2,"destruction"},{"wrack",3,"wrack"},{"wrack",4,"destruction"},{"demoShadow",2,"demoShadow"},{"demoShadow",3,"demoFire"},{"demoFire",4,"demoFire"}}) do
 local b=M.preset(presetOf(q[1]),true,"Human")
 local function list() return M.build(b,{duration=60,target={level=63,armor=3731,count=q[2]}}).options.style end
 assert(list()==q[3],q[1].." against "..q[2]);b.options.style=q[1];assert(list()==q[1])
end
-- In less than a minute, Shadow Bolts fed by Affliction are cast by the list that starts all its banes at once, that comes to several enemies
-- as soon as three are there. The length is the one that was asked for: neither the seconds drawn around it nor the clothes change it.
for _,q in ipairs({{"ruin",15,1,"wrack"},{"ruin",45,1,"wrack"},{"ruin",60,1,"ruin"},{"ruin",30,2,"destruction"},{"ruin",15,2,"wrack"},{"ruin",15,3,"destruction"},{"wrack",15,1,"wrack"},{"wrack",45,3,"destruction"},{"wrack",55,3,"wrack"},{"wrack",60,3,"wrack"},{"demoFire",15,1,"demoFire"},{"destruction",15,1,"destruction"}}) do
 local b=M.preset(presetOf(q[1]),true,"Human")
 for _,around in ipairs({0,5,10}) do for _,gear in ipairs({b.gear,{}}) do
  b.gear=gear
  local p=M.build(b,{duration=q[2],durationVariation=around,target={level=60,armor=3000,count=q[3]}})
  assert(p.options.style==q[4],q[1].." "..q[2].." s: "..p.options.style)
 end end
end
do
 local kept,b=DeltaSimDB,M.preset(presetOf("ruin"),true,"Human")
 for seconds,name in pairs({[30]="wrack",[180]="ruin"}) do DeltaSimDB={duration=seconds,target={}};assert(D.style(b)==name and D.lists(b.talents)[1]==name) end
 DeltaSimDB=kept
end
-- Whoever plays it without Wrack keeps his demon: it brings more than its sacrifice.
do
 local out,gift=D.demons({demonicSacrifice=1},"wrack",{});assert(out=="Succubus" and not gift)
 out,gift=D.demons({demonicSacrifice=1,wrack=1},"wrack",{});assert(not out and gift=="Imp")
end
assert(table.concat(D.lists(of("wrack")),",")=="wrack,ruin" and table.concat(D.lists(of("demoFire")),",")=="ruin,demoFire,demoShadow" and table.concat(D.lists(of("destruction")),",")=="ruin,destruction")
-- Every list plays with any talents, however few.
for _,name in ipairs({"wrack","ruin","demoFire","demoShadow","destruction"}) do for count=1,8,7 do
 local p=bare("ruin",60,{options={style=name},target={count=count}});p.talents={}
 local r=E.Run(p,3,1);assert(r.dps>50,name.." "..r.dps)
end end
''',
"the stone":r'''
-- The stone that he makes joins the oil, and quickens his spells by two hundredths at once.
local b=M.preset(presetOf("wrack"),false,"Human");b.gear[16],b.stones[16]=22383,20750;b.consumes={[13603]=true}
local p=M.build(b,{duration=60});assert(p.power.shadow>=21);near(p.castSpeed,1.02,"haste")
local without=M.copy(b);without.consumes={};near(p.sp,M.build(without,{duration=60}).sp,"the oil stays")
M.toggleFood(b,13701);assert(b.consumes[13701] and not b.consumes[13603],"one stone at a time")
''',
}
def rules():
    vm=fights();vm.execute('function presetOf(name) for i,b in ipairs(DeltaSimPresets) do if b.name=="WARLOCK."..name then return i end end end')
    for name,code in RULES.items():
        vm.execute("n=nil\n"+code,name=name)
    print("Rules:",len(RULES),"of them, one fight each, event by event: "+", ".join(RULES)+" OK")

# ---- the numbers of WarlockCombat.lua, written by hand, against the spell rows of the pinned revision
WORDS=dict(mage.WORDS,ALL_EFFECTS="direct")
# What the masks name beside: the critical strikes of what never wounds, the direct hit of what has none, the clock and the price
# of a blow that another spell sets off. Decimation shortens Soul Fire where the spell is made.
BESIDE={("baneOfHavoc","crit"),("corruption","direct"),("corruptionBook","direct"),("hellfire","bonus"),("hellfire","cast"),("hellfireTick","cast"),("hellfireTick","cost"),("soulFire","cd")}
DEALS={"SCHOOL_DAMAGE","WEAPON_DAMAGE","WEAPON_PERCENT_DAMAGE","NORMALIZED_WEAPON_DMG","WEAPON_DAMAGE_NOSCHOOL","HEALTH_LEECH","POWER_BURN"}
TICKS={"PERIODIC_DAMAGE","PERIODIC_LEECH","PERIODIC_DAMAGE_PERCENT","DAMAGE_SHIELD","PROC_TRIGGER_DAMAGE","PERIODIC_MANA_LEECH","POWER_BURN"}
def binary(R,i):
    """A magic spell that deals damage and does something more to an enemy resists all or nothing (spelldata/spell.go, IsBinary)."""
    head=R.head(i);deals=more=False
    for e in R.effects(i):
        kind,aura=R.kind(e);enemy=re.search(r"ImplicitTarget\{(6|15|16|22|53)\b",e)
        if kind in DEALS or aura in TICKS:deals=True
        elif kind in ("INTERRUPT_CAST","DUMMY","SCRIPT_EFFECT","ENERGIZE","CREATE_AREATRIGGER") or kind.startswith("APPLY") and aura not in ("DUMMY","PERIODIC_DUMMY",None) and enemy:more=True
    return R.number(head,"School") not in (0,1) and R.number(head,"DefenseType")==1 and deals and more
def numbers():
    """Damage, prices, clocks, talents, auras: each number is the one of its row."""
    if not (mage.FOREVER/"sim/core/spelldata/spells_auto_gen.go").exists():print("Numbers: no .ref/forever here, nothing compared");return
    R=mage.Rows();vm=fights();X=vm.globals().DeltaSimCasters;C=X["class"];seen=0;wrong=[]
    def same(what,have,want):
        nonlocal seen;seen+=1
        if abs((have or 0)-(want or 0))>2e-5*max(1,abs(want or 0)):wrong.append((what,have,want))
    # ---- spells
    spells=mage.lua(C.spells)
    for key,s in spells.items():
        i=s["id"];price=(re.search(r"Powers: +\[\]Power\{\{(.*?)\}",R.rows[i]) or ["",""])[1];span=R.of(i,"DurationMs")/1000
        for e in R.effects(i):
            kind,aura=R.kind(e);period=R.number(e,"PeriodMs")/1000
            if kind=="SCHOOL_DAMAGE":
                for field,want in dict(base=R.base(e),gain=R.gain(e),spread=R.number(e,"Variance"),coef=R.number(e,"SPCoef")).items():same((key,field),s.get(field),want)
            elif aura=="PERIODIC_DAMAGE" and key!="hellfire": # what Hellfire burns of himself
                d=s.get("dot",{})
                for field,want in dict(tick=R.base(e)+R.gain(e),coef=R.number(e,"SPCoef"),period=period,count=round(span/period)).items():same((key,"dot",field),d.get(field),want)
        if key=="lifeTap":same((key,"mana"),s["base"],R.base(R.effects(i)[0])+R.number(R.effects(i)[0],"PPL")*(60-R.number(R.effects(i)[0],"BaseLevel")))
        if "dur" in s:same((key,"dur"),s["dur"],span)
        if "every" in s:same((key,"every"),s["every"],R.number(R.effects(i)[0],"PeriodMs")/1000)
        same((key,"cost"),s.get("cost"),R.number(price,"Cost"));same((key,"share"),s.get("share"),R.number(price,"CostPct"))
        same((key,"cast"),s.get("cast"),max(0,R.of(i,"CastTimeMs"))/1000);same((key,"speed"),s.get("speed"),R.of(i,"Speed"))
        same((key,"cd"),s.get("cd"),R.of(i,"CooldownMs","CategoryCooldownMs")/1000)
        if "gcd" in s:same((key,"gcd"),s["gcd"],R.of(i,"GCDMs")/1000)
        assert bool(s.get("binary"))==binary(R,i),(key,"all or nothing",binary(R,i));seen+=1
    # ---- talents: the points of each rank, then the spells that the mask of each effect names
    have=mage.lua(C.talents);reach=set();mine={(k,f,t,n) for k,s in spells.items() for f,ts in s.get("talents",{}).items() for t,n in ts.items()}
    for t in (t for tree in json.loads((mage.FOREVER/"ui/sim/talents/trees/warlock.json").read_text(encoding="utf-8")) for t in tree["talents"]):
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
    beside={q for q in reach-mine if q[:2] not in BESIDE};assert not beside,beside
    # ---- auras
    for key,a in mage.lua(C.auras).items():
        i=a["id"]
        for field,want in dict(dur=R.of(i,"DurationMs")/1000,cd=R.of(i,"CooldownMs","CategoryCooldownMs")/1000).items():
            if field in a:same((key,field),a[field],want)
        for v in a.get("e",[]):seen+=1;(v in R.points(i)) or wrong.append((key,"points",v,R.points(i)))
    # ---- his two trinkets
    items={i["id"]:i for i in json.loads((mage.FOREVER/"assets/database/db.json").read_text(encoding="utf-8"))["items"]}
    for item in (19337,19957):
        e=X.uses[item];x=next(x for x in items[item]["itemEffects"] if "onUse" in x);use=x["onUse"]
        assert x["buffId"]==e.spell,(item,e.spell,x["buffId"])
        for field,want in dict(cd=use["cooldownMs"]/1000,category=use.get("categoryId"),categoryCd=use.get("categoryCooldownMs",0)/1000,dur=R.of(e.spell,"DurationMs")/1000).items():same((item,field),e[field],want)
    # ---- the demons, which have no row: pets.go
    text=(mage.FOREVER/"sim/warlock/pets.go").read_text(encoding="utf-8");base=(mage.FOREVER/"sim/core/base_stats_auto_gen.go").read_text(encoding="utf-8")
    second=float(re.search(r"\n\t60:\s*\{Health.*?AutoAttackDps: ([\d.]+)",base)[1]);part=dict(re.findall(r"var (\w+)SwingAverage = ([\d.]+) \*",text))
    common=text.split("func meleeDemonStats")[1].split("\n}")[0]
    models=re.findall(r"\n\tproto\.WarlockOptions_(\w+): \{\n(.*?)\n\t\},",text.split("var petModels")[1].split("\n}\n")[0],re.S);assert len(models)==4
    for name,body in models:
        def of(word,among=body,default=0):
            m=re.search(r"\b"+word+r":\s*(-?[\d.]+)",among);return float(m[1]) if m else default
        def stat(word):return of("stats."+word,default=None) if of("stats."+word,default=None) is not None else of("stats."+word,common)
        d=C.demons[name]
        same((name,"mana"),d.mana,stat("Mana")+stat("Intellect")*of("manaPerIntellect"));same((name,"power"),d.power,of("stats.AttackPower")+stat("Strength")*of("apPerStrength"))
        same((name,"flow"),d.flow,of("mp5PerOwnerIntellect"));same((name,"damage"),d.damage,of("damageMod"))
        swing=re.search(r"meleeMax:\s*(\w+)SwingAverage \* \(1 \+ ([\d.]+)\)",body)
        if swing:
            mean=float(part[swing[1]])*second*2
            for k,sign in ((1,-1),(2,1)):same((name,"blow",k),d.swing[k],mean*(1+sign*float(swing[2])))
        else:assert not d.swing,name
    assert not wrong,wrong
    print("Numbers:",seen,"numbers of WarlockCombat.lua as in the spell rows of WoWSims, and",len(mine),"links between a talent and a spell OK")

# ---- the pages at level 60
PAGES='''
local token,role,level="WARLOCK","%s",60
start();R=S.roles;W,B,P=S.workshop,S.bench,S.planner
S.state.talentString=learn(role,60);dress(60);reread();open()
assert(S.engine=="caster" and S.mana==S.class.combat and S.mana.caster and S.unit=="DPS" and not S.ep and not S.facts.available() and R.now.key==role,tostring(S.engine))
S.context.write(DeltaSimDB,"dungeon");S.changed();DeltaSimDB.iterations=100
-- What a sentence must never say to somebody who fights with spells, whatever the page. His demon is never called a familiar.
local never={"dans le dos","de dos","te fait face","coups blancs","coups automatiques","main droite et","poison","Voleur","le Chasseur","Chasseurs","Paladin","familier","Sceau","Débiter","Embuscade","combo","Attaque pernicieuse",
 "Cri de guerre","Force de la terre","Grâce aérienne","Marque de mort","à la mêlée","Éclair de givre","%%[sd]","%f[%a]nil%f[%A]","%f[%a]nan%f[%A]"}
local seen={}
function screen(where)
 S.Draw();assert(not S.lastDrawError,where..": "..tostring(S.lastDrawError));mockDrain(200000);S.Draw();assert(not S.lastDrawError,where..": "..tostring(S.lastDrawError))
 local all={}
 for _,c in ipairs(S.layout()) do for _,text in ipairs({c.text or false,c.tip or false,c.nativeTip or false}) do if text then
  text=tostring(text):gsub("|T.-|t",""):gsub("|cff%x%x%x%x%x%x",""):gsub("|r",""):gsub("Chasseur corrompu","");all[#all+1]=text -- one of the bosses
  for _,word in ipairs(never) do assert(not text:find(word),where..": "..word.." in "..text) end
  -- A key that has no sentence shows itself.
  for word in text:gmatch("%f[%a]%l+%.%a[%a%d%.]*") do assert(not word:find("^%l+%.%l+$") or DeltaSim.texts[word]==nil and not word:find("^play") and not word:find("^source") and not word:find("^demon"),where..": the key "..word) end
 end end end
 for _,q in ipairs({S.goals.error or false,S.auto.lastError or false,S.auto.lastTipError or false,S.bench.error or false,S.fight.lastError or false,P.lastError or false,S.search.lastError or false}) do assert(not q,where..": "..tostring(q)) end
 seen[where]=table.concat(all,"\\n");return seen[where]
end
local function says(where,...) for _,word in ipairs({...}) do assert(seen[where]:find(word,1,true),where.." does not say "..word) end end
local function silent(where,...) for _,word in ipairs({...}) do assert(not seen[where]:find(word,1,true),where.." says "..word) end end
E.navigate(1);screen("bags");says("bags","DPS")
local answered=0;for _,item in ipairs(S.loot.bags) do for _,row in ipairs(S.verdict.current(item).rows) do if row.margin then answered=answered+1 end end end
assert(answered>=8,answered)
for _,item in ipairs(S.loot.bags) do E.navigate(1);E.pick=item.key;screen("piece "..item.id) end
for _,slot in ipairs({1,2,5,13,16,18}) do E.navigate(1);E.pickSlot(slot);screen("slot "..slot) end
E.enter(1)
-- The fight: his spells and his demon, a spell to name each source, and the health that nobody counts.
E.navigate(3);screen("fight")
says("fight",unpack(({affliction={"Trait de l’ombre","Corruption","Wrack","10 Puissance des sorts"},demonology={"Éclair de feu","Marque démoniaque","Douleur brûlante","10 Puissance des sorts"},
 destruction={"Incinérer","Conflagration","Brûlure de l’ombre","10 Puissance des sorts"}})[role]))
says("fight","que tu attaques à distance","il suppose qu’on te soigne")
local visual,named=S.damageIcons(S.sheet),0
for name,a in pairs(S.results.abilities) do if a.dps>0 then local v=visual(name);assert(v.spell or v.id or v.icon and v.icon~="Ability_Rogue_SliceDice","no icon for "..name);named=named+1 end end
assert(named>=5,named)
S.context.write(DeltaSimDB,"solo");S.changed();screen("solo fight");S.context.write(DeltaSimDB,"dungeon");S.changed()
-- The five rooms of the workshop.
for _,q in ipairs({{"pieces",16},{"talents"},{"prep"},{"target"},{"sets"}}) do E.lab(q[1],q[2]);screen(q[1]) end
for _,aspect in ipairs({"enchant","stone"}) do E.lab("pieces",16);W.rooms.pieces.pick(16,aspect);screen(aspect) end
says("stone","dégâts des sorts","mana / 5 s");assert(not seen.stone:find("dégâts de l’arme",1,true))
W.rooms.pieces.pick(16,"enchant");W.rooms.pieces.whole=true;screen("every enchant");W.rooms.pieces.whole=nil
E.lab("prep");for _,part in ipairs({"group","drink","enemy"}) do W.rooms.prep.part=part;screen("prep "..part) end
says("prep group","Infusion de puissance","Jugement de sagesse","Aura de sélénien");says("prep drink","dégâts des sorts");silent("prep enemy","Fracasser")
-- The stones that he makes are in the preparation, beside the oil of the weapon.
local kind=W.rooms.prep.kind;W.rooms.prep.part="drink";W.rooms.prep.kind="other";screen("prep stones");W.rooms.prep.kind=kind
local stones=0;for _,row in ipairs(W.rooms.prep.rows) do local v=row.id and DeltaSimCatalog.consumes[row.id];if v and v.made then stones=stones+1 end end;assert(stones==2,stones)
E.lab("target");says("target","Ratés des sorts","Critique des sorts","Démon")
says("target",unpack(({affliction={"Priorités","Malédiction des éléments","Corruption","Siphon de vie"},demonology={"Priorités","Sacrifié","Feu de l’âme","Immolation"},destruction={"Conflagration","Brûlure de l’ombre","Corruption"}})[role]))
-- Each habit can be changed and comes back.
local list=S.mana.habits(S.sheet,function(key,negative) return {key=key,negative=negative} end,function(key,values) return {key=key,values=values} end)
assert(#list>=5,#list)
for _,o in ipairs(list) do
 if not o.values then
  local spell=o.name -- the client names it, or Texts.lua
  assert(spell or S.texts["play."..o.key] and S.texts["play."..o.key.."Tip"],o.key)
  W.change(function(b) b.options[o.key]=true end);assert(S.sheet.options[o.key]);screen("habit "..o.key);W.reset()
 else
  for _,v in ipairs(o.values) do if v[1] then W.change(function(b) b.options[o.key]=v[1] end);assert(S.sheet.options[o.key]==v[1]);screen("habit "..o.key.." "..v[1]);W.reset() end end
 end
end
-- The searches: talents, habits, the best outfit of the bags, what another place gives.
E.lab("talents");W.rooms.talents.show("best");S.search.start("talents");screen("best talents");assert(S.search.found("talents"),"no answer about talents")
W.rooms.talents.show("models");screen("known builds");W.rooms.talents.show("races");screen("races");W.rooms.talents.show("trees")
E.lab("target");W.rooms.target.tune=true;S.search.start("habits");screen("best habits");assert(S.search.found("habits"),"no answer about habits");W.rooms.target.tune=nil
E.lab("sets");W.rooms.sets.view="best";P.run();screen("best outfit");assert(#S.outfit.results>0)
W.rooms.sets.view="list";W.rooms.sets.models=true;screen("models")
-- Several enemies.
W.change(function() DeltaSimDB.target.count=3 end);screen("three enemies");E.navigate(3);screen("fight of three");says("fight of three","jusqu’à 3 cibles");DeltaSimDB.target.count=1;S.changed()
E.navigate(2);G.ask();local n=0;while G.awake and n<60000 do advance();n=n+1 end;screen("places");assert(G.ready and #G.places>4,#G.places);says("places","DPS")
for i=1,4 do E.navigate(4);E.settings=i;screen("settings "..i) end
-- A real fight beside the simulation, with a burst that was never used.
S.state.reviews={{at=1,dps=500,total=500*94,duration=94,label="Un boss",casts={[11661]=30},spells={[11661]=500*94}}};S.review.choose(1);E.navigate(3);E.real=true;S.review.compare();mockDrain(400000);screen("real fight");E.real=nil
-- A summoner that nobody measured stays open, and the effect of a trinket is told in words.
assert(DeltaSimProfiles.partialItem(14023) and not DeltaSimProfiles.partialItem(18820) and not DeltaSimProfiles.partialItem(19337))
assert(S.mana.tell(19337)=="dégâts de ton démon doublés, 30 s toutes les 5 min",S.mana.tell(19337))
-- Every command of the chat.
for _,c in ipairs({"","sacs","banque","butin","objectifs","combat","bilan","atelier","talents","preparation","boss","tenue","favoris","enchants","contexte solo","contexte donjon","contexte","verdict 17068","verdict 1","oublis","quetes",
 "role","role auto","points","stats","dps","favori 17068","run","poison mh ip6","debug","aide","reset"}) do
 printed={};SlashCmdList.DELTASIM(c);mockDrain(100000)
 for _,line in ipairs(printed) do for _,word in ipairs(never) do assert(c:find("poison") or not line:find(word),c..": "..line) end end
end
mockEvent("PLAYER_LOGOUT")
'''
def pages(role):
    """Everything a level 60 Warlock opens: names of spells, statistics of a caster, his habits, the searches. No word of a melee."""
    import classes
    vm=classes.session("WARLOCK",60)
    vm.execute(PAGES.replace("%s",role,1).replace("%%","%"),name="pages "+role)
    # The sheet comes back at the next login, with the fights.
    again=classes.session("WARLOCK",60,vm.eval("serialize(DeltaSimDB)"))
    again.execute('start();assert(S.engine=="caster" and S.roles.now.key=="%s" and S.sheet and not S.sheet.fallback)'%role)
    print("Pages of a level 60 Warlock,",role+": five pages, five rooms, every habit, the searches, a real fight, the next login OK")
def arrival():
    """From 59 to 60: statistics and the fights to come, then fights with the whole sheet, his demon in them."""
    import classes
    vm=classes.session("WARLOCK",59)
    vm.execute('''
local token,level="WARLOCK",59
start();S.state.talentString=learn("destruction",59);dress(59);reread();open()
assert(not S.engine and not S.mana and S.facts.available() and S.unit=="" and S.roles.fights())
DeltaSimDB.duration,DeltaSimDB.durationVariation=15,0
H.choose(H.builds()[3]);settle();assert(H.applies() and H.now and H.now.ref and not H.now.ref.error and H.now.ref.sp,tostring(H.lastError))
local later=0;for _,item in ipairs(S.loot.bags) do local v=S.verdict.current(item);assert(v.method=="facts" and not v.delta);if v.ahead then later=later+1;assert(v.ahead.row.unit=="DPS" and v.ahead.row.margin) end end
assert(later>0,"no answer for level 60");H.choose(nil)
levelUp(60);settle();S.state.talentString=learn("destruction",60);reread()
assert(S.engine=="caster" and S.mana and S.unit=="DPS" and S.sheet.engine=="caster" and not S.facts.available(),tostring(S.engine))
S.simulate(false,true,true);mockDrain(200000);assert(S.results and S.results.dps>100 and S.results.abilities["Demon Attack"].dps>0)
''',name="arrival")
    print("From level 59 to 60: answers for later, then the fights begin OK")

if __name__=="__main__":
    import parallel
    jobs=[("statistics",()),("numbers",()),("rules",()),("arrival",())]+[("pages",(role,)) for role in ("affliction","demonology","destruction")]
    wanted=[a for a in sys.argv[1:] if not a.startswith("-") and not a.endswith(".zip")]
    parallel.run("warlock",[j for j in jobs if not wanted or j[0] in wanted or set(j[1])&set(wanted)])
    print("Warlock OK")
