"""The Shaman who strikes: his statistics digit for digit, the rules of his blows, spells, totems and mana, his pages at
level 60. See docs/CHAMAN.md.

python tests/enhancement.py                everything that needs only the files of the addon, and the numbers of
                                           ShamanStrikes.lua against the spell rows of WoWSims when .ref/forever is there
python tests/enhancement.py rules pages    only these parts
python tests/enhancement.py asks 220 7     a list of characters, for the bench: RS_KIND=sheets writes their statistics
                                           in tests/enhancement_sheets.json (tools/enhancement_bench.go)
python tests/enhancement.py asks 120 3 1   each with a fight: RS_KIND=any plays them in tests/enhancement_any_refs.json

Each rule is read on one fight played event by event (E.trace) with a fixed luck: every draw of a purpose gives the same
number, or the same few in turn. He holds a mace made for the test, and the target has no armor. The file of the pinned
revision is named beside each rule: sim/shaman, unless said. How close whole fights are: tests/enhancement_check.py."""
import json,re,sys
from pathlib import Path
import modules
import enhancement_check as check
FIGHT=r'''
E,M,D=DeltaSimEngine,DeltaSimProfiles,DeltaSimClasses.active.combat
db=DeltaSimCatalog.items
-- 150 on the average for two hands, three seconds. Then a weapon for one hand.
db[990001]={name="Slow",kind=13,hand=4,wt="Mace",speed=3,low=100,high=200,stats={},ilvl=60,q=3,phase=1}
db[990002]={name="Quick",kind=13,hand=2,wt="Axe",speed=1.5,low=50,high=100,stats={},ilvl=60,q=3,phase=1}
local streams=E.Streams
function near(a,b,what,by) assert(type(a)=="number" and math.abs(a-b)<=(by or 1e-6)*math.max(1,math.abs(b)),("%s: %s, expected %s"):format(what,tostring(a),tostring(b))) end
-- What he can leave aside: only the swings are left. with() puts lines back.
quiet={imbue="none",air="none",fire="none",shock="none",noFlame=true,noStorm=true,noBolt=true,noNova=true,noChain=true,noEarth=true,noSpring=true,noWater=true,noRage=true}
function with(...) local out={};for _,t in ipairs({...}) do for k,v in pairs(t) do out[k]=v end end;return out end
function but(t,...) local out=with(t);for _,k in ipairs({...}) do out[k]=nil end;return out end
-- o: talents, options, gear, buffs, consumes, race, target, seconds, luck, usual, change(profile). rich: mana for ever.
function play(o)
 o=o or {}
 local b={gear={[16]=990001},ench=o.ench or {},suffix={},talents=o.talents or {},options=o.options or quiet,buffs={},consumes={},stones=o.stones or {},poisons={},race=o.race or "Tauren",level=60,loose=true}
 for slot,id in pairs(o.gear or {}) do b.gear[slot]=id end
 for _,k in ipairs(o.buffs or {}) do b.buffs[k]=true end
 for _,k in ipairs(o.consumes or {}) do b.consumes[k]=true end
 local p=M.build(b,{duration=o.seconds or 60,durationVariation=0,target=with({level=63,armor=0},o.target or {})})
 assert(not p.error,p.error)
 -- Nothing misses, nothing is dodged, nothing is critical by itself.
 p.hit,p.spellHit,p.expertise,p.crit,p.agiCrit,p.spellCrit,p.ap,p.sp=9,18,7,0,0,0,1400,400
 if o.rich then p.mana=1e6 end
 if o.change then o.change(p) end
 local drawn,luck={},o.luck or {}
 E.Streams=function()
  return setmetatable({},{__index=function(_,name)
   local q=luck[name] or name=="first swing" and 0 or name:find("damage") and .5 or o.usual or .7
   if type(q)=="table" then drawn[name]=(drawn[name] or 0)+1;q=q[math.min(#q,drawn[name])] end
   return state(q)
  end,__newindex=function() end})
 end
 local log={cast={},landed={},mana={},p=p}
 E.trace={cast=function(t,name,cost,left) log.cast[#log.cast+1]={t=t,name=name,cost=cost,left=left} end,
  landed=function(t,name,amount,crit) log.landed[#log.landed+1]={t=t,name=name,amount=amount,crit=crit} end,
  mana=function(t,n,left) log.mana[#log.mana+1]={t=t,n=n,left=left} end}
 log.r=E.Run(p,1,7)
 E.Streams,E.trace=streams,nil
 return log
end
function only(list,name) local out={};for _,e in ipairs(list) do if e.name==name then out[#out+1]=e end end;return out end
function first(log,name) return assert(only(log.landed,name)[1],name.." never lands").amount end
-- The time between each cast of this name and the next, from the start of the fight.
function gaps(log,name) local out,l={},only(log.cast,name);for i=2,#l do if l[i-1].t>=0 then out[#out+1]=l[i].t-l[i-1].t end end;assert(#out>0,name.." is not cast twice");return out end
function each(list,want,what,by) for i,v in ipairs(list) do near(v,want,what.." "..i,by or 1e-4) end end
'''
RULES={
# ---- clocks
"before the fight":r'''
-- Windfury, Mana Spring, Strength of Earth and Magma, a second apart from the fourth one before the fight; Water Shield first,
-- for who has it (ui/specs/shaman/enhancement/defaults.siml). A first swing within a tenth of a second (core/attack.go).
local log=play({options={},talents={waterShield=1}})
for i,q in ipairs({{-5.5,"Water Shield",0},{-4,"Windfury Totem",250},{-3,"Mana Spring Totem",100},{-2,"Strength of Earth Totem",225},{-1,"Magma Totem",650}}) do
 local e=log.cast[i];assert(e.name==q[2],e.name);near(e.t,q[1],q[2]);near(e.cost,q[3],"price of "..q[2])
end
near(only(log.landed,"Main Hand")[1].t,0,"the first swing");near(only(play({luck={["first swing"]=.999}}).landed,"Main Hand")[1].t,.099,"the latest one")
''',
"global cooldown":r'''
-- A spell takes a second and a half, less the speed of his casts and never under a second; Stormstrike a whole one; a totem one
-- second (core/cast.go, stormstrike.go, totems.go).
local function after(name,next,speed)
 local log=play({rich=true,talents={stormstrike=1},options=but(quiet,"shock","noStorm","noFlame"),change=function(p) p.castSpeed=speed end})
 for i=2,#log.cast do if log.cast[i-1].name==name and log.cast[i].name==next then return log.cast[i].t-log.cast[i-1].t end end
end
near(after("Flame Shock","Stormstrike",1),1.5,"a shock",1e-5);near(after("Flame Shock","Stormstrike",1.2),1.25,"a shock with 20 % of speed",1e-5);near(after("Flame Shock","Stormstrike",3),1,"never under a second",1e-5)
local log=play({rich=true,talents={stormstrike=1},options=but(quiet,"noStorm","noNova","fire"),change=function(p) p.castSpeed=1.2 end})
local l=log.cast;for i=2,#l do if l[i-1].name=="Stormstrike" and l[i].name=="Fire Nova" and l[i-1].t<5 then near(l[i].t-l[i-1].t,1.5,"Stormstrike",1e-5) end end
''',
"cooldowns":r'''
-- Shocks share six seconds, a fifth less for each point of Reverberation. Stormstrike 8 s, Fire Nova 10 s, two less for each point
-- of Trial by Fire (shocks.go, stormstrike.go, fire_totems.go, talents_elemental.go). A press waits for the last .4 s (core/spell_queueing.go).
each(gaps(play({rich=true,options=but(quiet,"shock")}),"Earth Shock"),6,"a shock")
each(gaps(play({rich=true,talents={reverberation=5},options=but(quiet,"shock")}),"Earth Shock"),5,"with Reverberation")
each(gaps(play({rich=true,talents={stormstrike=1},options=but(quiet,"noStorm")}),"Stormstrike"),8,"Stormstrike")
each(gaps(play({rich=true,options=but(quiet,"noNova","fire")}),"Fire Nova"),10,"Fire Nova",1e-3)
each(gaps(play({rich=true,talents={trialByFire=2},options=but(quiet,"noNova","fire")}),"Fire Nova"),6,"with Trial by Fire",1e-3)
local log=play({rich=true,options=but(quiet,"shock","noFlame")})
local last;for _,e in ipairs(log.cast) do if last then assert(e.t-last>=6-1e-6,"two shocks "..e.t-last.." s apart") end;last=e.t end
''',
"the list":r'''
-- One target: Flame Shock, Stormstrike, a full Maelstrom, Earth Shock, Fire Nova. Several: Fire Nova, Flame Shock on three of them,
-- Stormstrike, Earth Shock (ui/specs/shaman/enhancement/defaults.siml).
local function order(count) local out={};for _,e in ipairs(play({rich=true,talents={stormstrike=1},options={},target={count=count}}).cast) do if e.t>=0 and #out<4 then out[#out+1]=e.name end end;return table.concat(out,", ") end
assert(order()=="Flame Shock, Stormstrike, Fire Nova, Earth Shock",order());assert(order(3)=="Fire Nova, Flame Shock, Stormstrike, Flame Shock",order(3))
''',
"chain lightning":r'''
-- Its two seconds must fit before the next swing as it is chosen. That is up to .4 s before the global cooldown or its own one ends,
-- and it goes then even if the swing has come too near: this one waits for the end of the cast and starts again whole
-- (core/apl_values_auto_attacks.go, core/spell_queueing.go, core/attack.go).
local fits,late,twice=0,0,0
for haste=1.1,1.5,.02 do
 local log=play({rich=true,talents={stormstrike=1,elementalAlacrity=3,lightningMastery=1},options=but(quiet,"noStorm","noChain","shock","noFlame"),target={count=2},change=function(p) p.hasteMult=haste end})
 local casts,blows,before=only(log.cast,"Chain Lightning"),only(log.landed,"Main Hand")
 for _,e in ipairs(casts) do
  local from,last=e.t-2,nil;for _,b in ipairs(blows) do if b.t<=from+1e-6 then last=b.t end end
  local left=last+3/haste-from
  -- What follows is chosen as the cast ends, before the spell lands: the target still bears its mark. While Lightning Mastery lasts
  -- it goes again, when the swing that waited is a whole one away (core/gcd.go, pickAtCastEnd).
  if before and math.abs(from-before)<.01 then assert(from<15,"after its time");twice=twice+1
  elseif left>2 then fits=fits+1 else late=late+1;assert(left>1.6-1e-6,("%.2f before the next swing"):format(left)) end
  before=e.t
 end
end
assert(fits>20 and late>0 and twice>0,fits.." "..late.." "..twice)
for _,gap in ipairs(gaps(play({rich=true,talents={stormstrike=1,elementalAlacrity=3},options=but(quiet,"noStorm","noChain"),target={count=2}}),"Chain Lightning")) do assert(gap>=6-1e-6,"its cooldown "..gap) end
-- Who has no Stormstrike casts it without a mark. What follows a cast is chosen before the swing starts again: a second before the
-- next one there is no time for another, and Fire Nova goes, although the swing is three seconds away once the spell has landed.
do
 local log=play({rich=true,talents={elementalAlacrity=3,lightningMastery=1},options=but(quiet,"noChain","noNova","fire"),target={count=2},seconds=12})
 local l={};for _,e in ipairs(log.cast) do if e.t>=0 then l[#l+1]=e end end
 assert(l[1].name=="Chain Lightning" and l[2].name=="Fire Nova" and l[3].name~="Fire Nova");near(l[1].t,2,"no mark is asked",1e-4);near(l[2].t,2,"at its end",1e-4)
end
-- Its overload may give Clearcasting: this cast does not take it, the next spell does (talents_elemental.go, applyElementalFocus).
local function free(luck)
 local log=play({rich=true,talents={stormstrike=1,elementalAlacrity=3,lightningOverload=5,elementalFocus=1},options=but(quiet,"noStorm","noChain","shock"),target={count=2},seconds=30,luck=luck})
 for i,e in ipairs(log.cast) do if e.name=="Chain Lightning" then for j=i+1,#log.cast do if log.cast[j].name=="Earth Shock" then return log.cast[j].cost end end end end
end
near(free({["chain overload"]=0,["focus fork"]=0,focus=.99}),0,"the spell after an overload");assert(free({["chain overload"]=.99,focus=.99})>100,"without one")
''',
"magma totem":r'''
-- A blow every two seconds from its first drop, the last one as it goes. Dropped again two seconds before, it keeps its beat.
-- Trial by Fire: ten seconds more a point (fire_totems.go).
local log=play({rich=true,options=but(quiet,"fire")})
local l=only(log.landed,"Magma Totem");near(l[1].t,1,"the first blow");for i=2,#l do near(l[i].t-l[i-1].t,2,"a blow") end
each(gaps(log,"Magma Totem"),18,"dropped again");near(only(log.cast,"Magma Totem")[2].t,17,"for the first time")
near(only(play({rich=true,talents={trialByFire=2},options=but(quiet,"fire")}).cast,"Magma Totem")[2].t,37,"with Trial by Fire")
-- One that comes back after the last blow of the other, and before it has fallen, keeps the beat too.
-- Here the mana comes late: at 17.5 s, then at 37.2 s for a totem that falls at 37.5.
log=play({options=but(quiet,"fire"),change=function(p) p.mana,p.spirit,p.mp5=690,0,165 end,seconds=45});l=only(log.cast,"Magma Totem")
near(l[2].t,17.5,"the second one",1e-6);near(l[3].t,37.2,"the third",1e-6);for i,e in ipairs(only(log.landed,"Magma Totem")) do near(e.t,2*i-1,"its blow "..i) end
-- Searing Totem strikes 2.2 s after it stands, then every 2.425 s.
l=only(play({rich=true,options=with(quiet,{fire="searing"})}).landed,"Searing Totem");near(l[1].t,1.2,"Searing Totem");near(l[2].t-l[1].t,2.425,"its blows")
''',
"totems that fall":r'''
-- Five minutes: each goes again two seconds before it falls, if the mana is there. Without it Windfury Totem falls, and gives
-- nothing more (totems.go, buffs/drivers.go). That of the group always stands.
local function strikes(rich,buffs)
 local log=play({rich=rich,seconds=310,options=but(quiet,"air"),buffs=buffs,luck={wind=.1},change=function(p) if not rich then p.mana,p.spirit=250,0 end end})
 return only(log.landed,"Windfury Totem"),only(log.cast,"Windfury Totem")
end
local l,c=strikes(true);assert(l[#l].t>305 and #c==2 and math.abs(c[2].t-294)<.2,#c.." "..c[#c].t)
l,c=strikes(false);assert(#c==1 and l[#l].t<=296 and l[#l].t>290,l[#l].t)
l=strikes(false,{"windfuryTotem"});assert(l[#l].t>305,l[#l].t)
''',
"flame shock":r'''
-- Four ticks, three seconds apart; one more for each point of Call of Flame, one more with Burning Totem. The next one goes as
-- the last tick falls (shocks.go, talents_elemental.go, item_totems.go).
local function burn(talents,relic)
 local log=play({rich=true,talents=talents,options=but(quiet,"noFlame"),gear={[18]=relic}})
 local l,c=only(log.landed,"Flame Shock burn"),only(log.cast,"Flame Shock")
 for i=1,3 do near(l[i].t,3*i,"a tick") end
 return c[2].t
end
-- Totem of Elders: each Fire Nova that lands gives it a second more, three against a Beast, and never more than twelve to live, even
-- when Call of Flame had given it nine. The ticks keep their beat, and a short one falls with the burn (core/dot.go, ExtendExpiry).
local function elders(mob,upto)
 local log=play({rich=true,talents={callOfFlame=3,trialByFire=2},options=but(quiet,"noFlame","noNova","fire"),gear={[18]=278963},target={mob=mob},seconds=upto})
 local t={};for _,e in ipairs(only(log.landed,"Flame Shock burn")) do t[#t+1]=("%.2f"):format(e.t) end
 local n={};for _,e in ipairs(only(log.cast,"Fire Nova")) do n[#n+1]=("%.2f"):format(e.t) end;return table.concat(t," "),table.concat(n," ")
end
local t,n=elders(nil,17);assert(t=="3.00 6.00 9.00 12.00 15.00 15.51" and n=="1.50 7.50 13.50",t.." / "..n);t=elders(1,17);assert(t=="3.00 6.00 9.00 12.00 15.00",t)
near(burn({}),12,"four ticks",1e-2);near(burn({callOfFlame=3}),21,"Call of Flame",1e-2);near(burn({},272433),15,"Burning Totem",1e-2)
''',
# ---- damage
"blows":r'''
-- The weapon and a fourteenth of the attack power for each second: its speed for a swing, 3.3 s for Stormstrike with two hands,
-- 2.4 with one (core/spell_result.go, stormstrike.go).
local log=play({talents={stormstrike=1},options=but(quiet,"noStorm")})
near(first(log,"Main Hand"),150+100*3,"a swing");near(first(log,"Stormstrike"),150+100*3.3,"Stormstrike")
near(first(play({talents={stormstrike=1},options=but(quiet,"noStorm"),gear={[16]=990002}}),"Stormstrike"),75+100*2.4,"Stormstrike with one hand")
near(first(play({luck={["mh hit"]=.999},change=function(p) p.crit=20 end}),"Main Hand"),900,"a critical swing")
local glance=first(play({luck={["mh hit"]=.2,["mh glance"]=.5}}),"Main Hand")/450;assert(glance>.6 and glance<.7,glance)
-- A boss takes 4.8 points of critical strikes from what he wears, and only 3 from the 1.7 of every Shaman and what Agility gives
-- (core/spell_result.go, physicalCritSuppression): 6 are left of 10.8, 1 of 4.
local function crit(own,worn,u) return only(play({change=function(p) p.agiCrit=own;p.crit=1.7+own+worn end,luck={["mh hit"]=u}}).landed,"Main Hand")[1].crit end
assert(crit(2.3,0,.995) and not crit(2.3,0,.985) and crit(2.3,6.8,.945) and not crit(2.3,6.8,.935),"critical strikes against a boss")
-- Gift of Arthas adds 8 to every blow. Blood Fury: a tenth more attack power and spell power for 15 s (core/racials.go).
near(first(play({target={giftOfArthas=true}}),"Main Hand"),458,"Gift of Arthas");near(only(play({race="Orc"}).landed,"Main Hand")[2].amount,150+1540/14*3,"Blood Fury")
''',
"windfury weapon":r'''
-- One blow in five gives two more, once every second and a half: 333 attack power, 13, 27 or 40 % more with Elemental Weapons
-- (weapon_imbues.go, talents_enhancement.go). Windfury Totem: one more, 246, whatever the imbue (buffs/drivers.go).
for rank,times in pairs({[0]=1,1.13,1.27,1.4}) do near(first(play({talents={elementalWeapons=rank},options=but(quiet,"imbue"),luck={windfury=.19}}),"Windfury Weapon"),150+(1400+333*times)/14*3,"rank "..rank) end
local log=play({options=but(quiet,"imbue"),luck={windfury=.19},gear={[16]=990002},change=function(p) p.hasteMult=1.6 end})
local l,s=only(log.landed,"Windfury Weapon"),only(log.landed,"Main Hand")
for i=1,#l,2 do near(l[i].t,l[i+1].t,"two strikes");if l[i+2] then assert(l[i+2].t-l[i].t>=1.5-1e-6) end end
assert(#l<2*#s and #l>=2*math.floor(#s/2),#l.." for "..#s);assert(not next(only(play({options=but(quiet,"imbue"),luck={windfury=.21}}).landed,"Windfury Weapon")))
near(first(play({buffs={"windfuryTotem"},luck={wind=.19}}),"Windfury Totem"),150+(1400+246)/14*3,"Windfury Totem")
''',
"other imbues":r'''
-- Flametongue: 28.1 for each second of the weapon and a tenth of the spell power, at every blow. Frostbrand: nine a minute, 169.2.
-- Five per cent more a point of Elemental Weapons. Rockbiter: 653 attack power (weapon_imbues.go).
local log=play({options=with(quiet,{imbue="flametongue"})});near(first(log,"Flametongue Weapon"),28.1*3+40,"Flametongue");assert(#only(log.landed,"Flametongue Weapon")==#only(log.landed,"Main Hand"))
near(first(play({talents={elementalWeapons=3},options=with(quiet,{imbue="flametongue"})}),"Flametongue Weapon"),(28.1*3+40)*1.15,"with Elemental Weapons")
near(first(play({options=with(quiet,{imbue="frostbrand"}),luck={imbue=.44}}),"Frostbrand Weapon"),169.2+40,"Frostbrand");assert(not next(only(play({options=with(quiet,{imbue="frostbrand"}),luck={imbue=.46}}).landed,"Frostbrand Weapon")))
for rank,times in pairs({[0]=1,1.07,1.13,1.2}) do near(first(play({talents={elementalWeapons=rank},options=with(quiet,{imbue="rockbiter"})}),"Main Hand"),150+(1400+653*times)/14*3,"Rockbiter "..rank) end
''',
"spells":r'''
-- Base points, points of the levels, share of the spell power: the rows of each spell (spells_auto_gen.go).
local function hit(name,options,o) return first(play(with({rich=true,options=options},o or {})),name) end
near(hit("Earth Shock",but(quiet,"shock")),531+.386*400,"Earth Shock");near(hit("Frost Shock",with(quiet,{shock="frost"})),509.6+.386*400,"Frost Shock")
near(hit("Flame Shock",but(quiet,"noFlame")),253.5+.214*400,"Flame Shock");near(hit("Flame Shock burn",but(quiet,"noFlame")),64+40,"a tick")
near(hit("Flame Shock",with(but(quiet,"noFlame"),{bookFlame=true})),292+.214*400,"rank 6");near(hit("Flame Shock burn",with(but(quiet,"noFlame"),{bookFlame=true})),80+40,"a tick of rank 6")
near(hit("Fire Nova",but(quiet,"noNova","fire")),245.5+.143*400,"Fire Nova");near(hit("Magma Totem",but(quiet,"fire")),73+.033*400,"Magma Totem");near(hit("Searing Totem",with(quiet,{fire="searing"})),47+.017*400,"Searing Totem")
-- Concussion: lightning and Earth Shock, a point each. Call of Flame: five each for his fire. Trial by Fire: Fire Nova, ten each.
near(hit("Earth Shock",but(quiet,"shock"),{talents={concussion=5}}),685.4*1.05,"Concussion");near(hit("Frost Shock",with(quiet,{shock="frost"}),{talents={concussion=5}}),664,"not for Frost Shock")
for name,want in pairs({["Flame Shock"]=253.5+.214*400,["Flame Shock burn"]=104,["Magma Totem"]=86.2,["Fire Nova"]=(245.5+.143*400)*1.2}) do near(hit(name,but(quiet,"noFlame","noNova","fire"),{talents={callOfFlame=3,trialByFire=2}}),want*1.15,name.." with Call of Flame") end
''',
"what strengthens a spell":r'''
-- Curse of Elements: a tenth. What pierces the resistances adds to a spell, not to a tick nor to the blow of a totem
-- (core/spell_resistances.go, fire_totems.go). Half as much again on a critical strike, a fifth more a point of Elemental Fury.
local options=but(quiet,"shock","noFlame","fire")
local function all(o) local log=play(with({rich=true,options=options},o));local out={};for _,name in ipairs({"Earth Shock","Flame Shock","Flame Shock burn","Magma Totem"}) do out[name]=first(log,name) end;return out end
local plain,cursed,sharp=all({}),all({target={curseOfElements=true}}),all({change=function(p) p.pierce=50 end})
for name,v in pairs(plain) do near(cursed[name]/v,1.1,"Curse of Elements on "..name);near(sharp[name]/v,(name=="Earth Shock" or name=="Flame Shock") and 1+50/549 or 1,"piercing for "..name) end
local hot=function(p) p.spellCrit=20 end
local lucky={["flame tick"]=.01}
for name,v in pairs(all({usual=.999,luck=lucky,change=hot})) do near(v/plain[name],1.5,"a critical "..name) end
for name,v in pairs(all({usual=.999,luck=lucky,change=hot,talents={elementalFury=5}})) do near(v/plain[name],2,"with Elemental Fury "..name) end
''',
"stormstrike's mark":r'''
-- The next lightning or Earth Shock is a fifth stronger, once, for 12 s. Frost Shock and Fire Nova are not (stormstrike.go).
local log=play({rich=true,talents={stormstrike=1,reverberation=5},options=but(quiet,"shock","noStorm")})
local l,s=only(log.landed,"Earth Shock"),only(log.landed,"Stormstrike");assert(l[1].t>s[1].t and l[2].t<s[2].t)
near(l[1].amount/685.4,1.2,"after Stormstrike");near(l[2].amount/685.4,1,"one charge")
near(first(play({rich=true,talents={stormstrike=1},options=with(but(quiet,"noStorm"),{shock="frost"})}),"Frost Shock"),664,"Frost Shock")
''',
# ---- talents
"maelstrom weapon":r'''
-- (5 + rank) charges a minute, counted on the speed of the weapon: one blow in two here. Five of them make a Lightning Bolt instant
-- and free, 15 % stronger each at the last rank. He sees the fifth a tenth of a second later (talents_enhancement.go).
local options=but(quiet,"noBolt")
local log=play({rich=true,talents={maelstromWeapon=5},options=options,luck={maelstrom=.49}})
local b,s,l=only(log.cast,"Lightning Bolt"),only(log.landed,"Main Hand"),only(log.landed,"Lightning Bolt")
near(b[1].cost,0,"free");assert(b[1].t-s[5].t>=.11-1e-6 and b[1].t-s[5].t<.3,b[1].t-s[5].t);near(l[1].t-b[1].t,.25,"its flight");near(l[1].amount,(361.4+.714*400)*1.75,"its damage")
assert(b[2].t>s[10].t and b[2].t<s[11].t,"the charges start again");assert(#only(play({rich=true,talents={maelstromWeapon=5},options=options,luck={maelstrom=.51}}).cast,"Lightning Bolt")==0,"one blow in two")
-- Stormstrike and Windfury Weapon give some, the strike of a Windfury Totem none.
log=play({rich=true,talents={maelstromWeapon=5,stormstrike=1},options=but(quiet,"noBolt","noStorm","imbue"),luck={maelstrom=.49,windfury=.1}});assert(only(log.cast,"Lightning Bolt")[1].t<only(log.landed,"Main Hand")[2].t+.5)
log=play({rich=true,talents={maelstromWeapon=5},options=options,buffs={"windfuryTotem"},luck={maelstrom=.49,wind=.1}});near(only(log.cast,"Lightning Bolt")[1].t,b[1].t,"not the totem")
-- Totem of the Maelstrom: a bolt that lands gives one, half as often, on the cast time of the bolt: 12.5 % for an instant one.
log=play({rich=true,talents={maelstromWeapon=5},options=options,gear={[18]=272432},luck={maelstrom=.49,relic=.124}});b=only(log.cast,"Lightning Bolt");s=only(log.landed,"Main Hand");assert(b[2].t<s[10].t,"one blow less")
log=play({rich=true,talents={maelstromWeapon=5},options=options,gear={[18]=272432},luck={maelstrom=.49,relic=.126}});assert(only(log.cast,"Lightning Bolt")[2].t>only(log.landed,"Main Hand")[10].t,"not more than 12.5 %")
''',
"flurry":r'''
-- A critical blow quickens the next three swings, 6 % a point (talents_enhancement.go).
local log=play({talents={flurry=5},luck={["mh hit"]={.999,.7}},change=function(p) p.crit=20 end})
local l=only(log.landed,"Main Hand");for i,want in ipairs({3/1.3,3/1.3,3/1.3,3,3}) do near(l[i+1].t-l[i].t,want,"swing "..i,1e-4) end
near(only(play({talents={flurry=2},luck={["mh hit"]=.999},change=function(p) p.crit=20 end}).landed,"Main Hand")[3].t,2*3/1.12,"two points",1e-4)
''',
"elemental devastation":r'''
-- A critical spell gives his blows 3 % of critical strikes a point, for ten seconds (talents_elemental.go).
local log=play({rich=true,seconds=20,talents={elementalDevastation=3},options=but(quiet,"shock"),target={level=60},luck={["mh hit"]=.9,["Earth Shock hit"]={.999,.7}},change=function(p) p.crit,p.agiCrit,p.spellCrit=5,5,20 end})
for _,e in ipairs(only(log.landed,"Main Hand")) do assert(e.crit==(e.t>0 and e.t<10),e.t) end
''',
"elemental focus":r'''
-- One cast in ten makes the next spell free. The bolt of a full Maelstrom keeps the charge (talents_elemental.go).
local log=play({rich=true,talents={elementalFocus=1},options=but(quiet,"shock"),luck={focus={.09,.11}}})
local l=only(log.cast,"Earth Shock");near(l[1].cost,450,"the first");near(l[2].cost,0,"the next one");near(l[3].cost,450,"then as before")
-- A Chain Lightning keeps it as well when five stacks have just been reached (Maelstrom Ready!, talents_enhancement.go): that one and
-- the next spell are free. The following one takes it, although the five are still there.
log=play({rich=true,talents={elementalAlacrity=3,maelstromWeapon=5,elementalFocus=1},options=but(quiet,"noChain","shock"),target={count=2},luck={maelstrom=0,focus={.99,.99,.99,.05,.99,.05,.99,.99}},seconds=27})
local chain,shock=only(log.cast,"Chain Lightning"),only(log.cast,"Earth Shock")
for i,q in ipairs({{495,450},{495,450},{0,0},{0,450}}) do near(chain[i].cost,q[1],"the chain "..i);near(shock[i].cost,q[2],"the shock "..i) end
''',
"prices":r'''
-- Flat points first, then the percents one by one (core/mana.go, talents_enhancement.go, talents_elemental.go, talents_restoration.go).
local function price(name,options,o) return only(play(with({rich=true,options=options},o or {})).cast,name)[1].cost end
near(price("Earth Shock",but(quiet,"shock")),450,"Earth Shock");near(price("Earth Shock",but(quiet,"shock"),{talents={shamanisticFocus=1,convection=5}}),450*.55*.9,"both talents")
near(price("Flame Shock",but(quiet,"noFlame"),{gear={[18]=263412}}),340,"Totem of Charged Flames");near(price("Fire Nova",but(quiet,"noNova","fire"),{talents={convection=5}}),375,"Fire Nova")
near(price("Magma Totem",but(quiet,"fire"),{talents={totemicFocus=5}}),650*.75,"Totemic Focus");near(price("Stormstrike",but(quiet,"noStorm"),{talents={stormstrike=1}}),122,"Stormstrike")
near(price("Mana Spring Totem",but(quiet,"noSpring"),{gear={[2]=19609}}),80,"a necklace");near(price("Earth Shock",but(quiet,"shock"),{gear={[8]=278238}}),445.5,"boots")
''',
"mana":r'''
-- Spirit gives a quarter of a point each second up to fifty, an eighth beyond, but for five seconds after a spell only the share that
-- talents let through. Improved Stormstrike lets half through for 15 s (core/mana.go, talents_enhancement.go).
local function left(talents,change)
 local log=play({talents=with({stormstrike=1},talents),options=but(quiet,"noStorm"),seconds=30,change=function(p) p.spirit,p.mp5,p.castingRegen=100,0,0;if change then change(p) end end})
 local l=only(log.cast,"Stormstrike");return l[3].left-l[2].left+122
end
near(left({}),3*(12.5+6.25),"three seconds of eight",1e-2);near(left({},function(p) p.mp5=25 end),3*18.75+8*5,"mana every five seconds",1e-2)
near(left({},function(p) p.castingRegen=.5 end),(3+2.5)*18.75,"half of it while casting",1e-2);near(left({improvedStormstrike=2}),(3+2.5)*18.75,"Improved Stormstrike",2e-2)
''',
"water shield":r'''
-- Three globes, one for each critical spell: 2 % of the mana, 3.5 s apart. Cast again once they are gone (shields.go).
local log=play({talents={waterShield=1},options=but(quiet,"shock","noWater"),usual=.999,change=function(p) p.spellCrit,p.mana,p.spirit=20,20000,0 end})
local c,s=only(log.cast,"Water Shield"),only(log.cast,"Earth Shock")
for i=1,3 do near(log.mana[i].n,400,"a globe");near(log.mana[i].t-s[i].t,.01,"a hundredth of a second later",1e-3) end
assert(c[2].t>s[3].t and c[2].t<s[4].t+1.6,"the next shield");assert(#log.mana>=6)
''',
"a creature that he faces":r'''
-- It strikes every two seconds (core/target.go). A blow that he dodges ends the cooldown of Stormstrike, one time in two with a single
-- point of Improved Stormstrike (talents_enhancement.go). One that lands takes a globe of Water Shield, 3.5 s apart (shields.go).
local function storms(points,front,hit,again)
 return gaps(play({rich=true,seconds=30,talents={stormstrike=1,improvedStormstrike=points},options=but(quiet,"noStorm"),target={front=front},luck={["foe hit"]=hit,["foe avoided"]=again,["foe start"]=.5}}),"Stormstrike")
end
local dodged,landed=.005,.5
each(storms(2,nil,dodged),8,"somebody else has it in front of him");each(storms(2,true,landed),8,"every blow lands");each(storms(nil,true,dodged),8,"without the talent")
for i,want in ipairs({1.5,1.5,2,2,2}) do near(storms(2,true,dodged)[i],want,"every blow is dodged, both points "..i,.1) end
near(storms(1,true,dodged,.49)[4],2,"one point, luck",1e-3);each(storms(1,true,dodged,.51),8,"one point, no luck")
local function globes(front) return play({talents={waterShield=1},options=but(quiet,"noWater"),target={front=front},luck={["foe hit"]=landed,["foe start"]=.5},change=function(p) p.mana,p.spirit=20000,0 end}).mana end
local l=globes(true);assert(#globes()==0 and #l>=6);for i=1,2 do near(l[i].n,400,"a globe");near(l[i+1].t-l[i].t,4,"the second blow after it",1e-3) end
-- When it parries his swing, its next blow comes four tenths of its pause sooner, never under two tenths (core/attack.go, applyParryHaste).
local function strikes(roll) return play({talents={waterShield=1},options=but(quiet,"noWater"),target={front=true},luck={["foe hit"]=landed,["foe start"]=.5,["mh hit"]=roll},change=function(p) p.mana,p.spirit=20000,0 end}).mana[1].t end
near(strikes(.7),1.01,"its first blow",1e-3);near(strikes(.01),.41,"after a parry",1e-3)
''',
"rage of the farseer":r'''
-- 30 % of speed for 25 s, every three minutes (talents_enhancement.go). Berserking a tenth for 15 s, his casts too (core/racials.go).
local l=only(play({talents={rageOfTheFarseer=1},options=but(quiet,"noRage")}).landed,"Main Hand");near(l[2].t-l[1].t,3/1.3,"quicker",1e-4);near(l[#l].t-l[#l-1].t,3,"then as before",1e-4)
l=only(play({race="Troll"}).landed,"Main Hand");near(l[2].t-l[1].t,3/1.1,"Berserking",1e-4)
''',
"judgement of wisdom":r'''
-- 59 mana for one blow in two and one spell in two, a hundredth of a second later. Not for the blow of a totem, nor for Fire Nova
-- (buffs/drivers.go).
local function count(options,luck) local log=play({buffs={"judgementOfWisdom"},options=options,luck=luck,talents={stormstrike=1},change=function(p) p.mana=20000;p.spirit=0 end});for _,e in ipairs(log.mana) do near(e.n,59,"a gain") end;return #log.mana,log end
-- What the last instant of the fight wakes comes after it.
local function before(list) local n=0;for _,e in ipairs(list) do if e.t<59.99 then n=n+1 end end;return n end
local n,log=count(quiet,{wisdom=.49});assert(n==before(only(log.landed,"Main Hand")),n);assert(count(quiet,{wisdom=.51})==0)
n,log=count(but(quiet,"shock"),{["wisdom spell"]=.49});assert(n==before(only(log.landed,"Earth Shock")),n);assert(count(but(quiet,"fire","noNova"),{["wisdom spell"]=.49})==0)
''',
"drinks":r'''
-- A mana potion under 75 % of the mana, a rune under 70 %, each every two minutes (defaults.siml), at a look that finds the global
-- cooldown over (core/apl_actions_casting.go, majorCooldownWaits). An explosive while it runs, a minute after its end; one that would
-- start it itself never goes (core/major_cooldown.go, getFirstReadyMCD).
local log=play({options={},consumes={13444,12662},seconds=170,talents={stormstrike=1},change=function(p) p.mana=9000 end,luck={["mana potion"]=.5,rune=.5}})
local a,b;for _,e in ipairs(log.mana) do if math.abs(e.n-1800)<1e-6 then a=a or e elseif math.abs(e.n-1200)<1e-6 then b=b or e end end
assert(a and b and a.left-1800<.75*9000 and a.left-1800>.6*9000 and b.left-1200<.7*9000,"under their share")
assert(log.r.abilities["Major Mana Potion"].casts==2 and log.r.abilities["Demonic Rune"].casts<=2)
for _,e in ipairs({a,b}) do for _,c in ipairs(log.cast) do assert(c.t<=0 or c.t>=e.t or e.t>=c.t+(c.name=="Stormstrike" and 1.5 or c.name:find("Totem") and 1 or 1.5)-1e-6,"during the global cooldown at "..e.t) end end
-- In the last four tenths of its cooldown the second one is kept, and nothing leaves before it (core/spell_queueing.go).
local second;for _,e in ipairs(log.mana) do if math.abs(e.n-1800)<1e-6 and e.t>a.t+1 then second=e.t end end
near(second,a.t+120,"the second one",1e-3);for _,c in ipairs(log.cast) do assert(c.t<second-.4 or c.t>=second-1e-3,c.name.." at "..c.t) end
-- Once each time, even when a look falls at the very end of the cooldown.
local r=play({consumes={13444},talents={trialByFire=2},options=but(quiet,"fire"),change=function(p) p.mana,p.spirit,p.mp5=2500,0,0 end,seconds=130}).r;assert(r.abilities["Major Mana Potion"].casts==2,r.abilities["Major Mana Potion"].casts)
log=play({rich=true,consumes={260814},options=but(quiet,"shock"),seconds=130});assert(log.r.abilities["SAF-T Clever Dynamite"].casts==3 or log.r.abilities["SAF-T Clever Dynamite"].casts==2)
log=play({rich=true,consumes={1127},options=but(quiet,"shock"),seconds=60});assert(not log.r.abilities["Flash Bundle"] or log.r.abilities["Flash Bundle"].casts==0);assert(not D.drink(1127,DeltaSimCatalog.consumes[1127]))
''',
# ---- several enemies
"several enemies":r'''
-- Magma Totem and Fire Nova strike all of them, Flame Shock burns on three, each with its own luck (fire_totems.go, shocks.go).
local log=play({rich=true,options=but(quiet,"fire","noNova","noFlame"),target={count=4},seconds=30})
local n=0;for _,e in ipairs(only(log.landed,"Magma Totem")) do if e.t==1 then n=n+1 end end;assert(n==4,n)
local t=only(log.landed,"Fire Nova")[1].t;n=0;for _,e in ipairs(only(log.landed,"Fire Nova")) do if e.t==t then n=n+1 end end;assert(n==4,n)
local seen={};for _,e in ipairs(only(log.landed,"Flame Shock burn")) do seen[#seen+1]=e.t end;n=0;for _,x in ipairs(seen) do if x<12 then n=n+1 end end;assert(#only(log.cast,"Flame Shock")>=3 and n==4,n) -- the second one burns beside the first
-- Chain Lightning: three enemies, seven tenths of the last one each time, after Stormstrike and before the next swing, for who has
-- the three points of Elemental Alacrity (chain_lightning.go, defaults.siml). The swing starts again after it (core/attack.go).
log=play({rich=true,talents={stormstrike=1,elementalAlacrity=3},options=but(quiet,"noStorm","noChain"),target={count=4},gear={[16]=990001},seconds=40})
local c,l=only(log.cast,"Chain Lightning"),only(log.landed,"Chain Lightning");assert(#c>=2 and #l==3*#c,#c.." "..#l)
near(l[1].amount,(523.2+.714*400)*1.2,"the first, marked");near(l[2].amount/(523.2+.714*400),.7,"the second");near(l[3].amount/l[2].amount,.7,"the third")
for _,e in ipairs(c) do for _,s in ipairs(only(log.landed,"Main Hand")) do assert(s.t<=e.t-2+1e-6 or s.t>=e.t+3-1e-6,"a swing during the cast at "..s.t) end end
''',
# ---- pieces
"totems of the ranged slot":r'''
-- item_totems.go: shocks 2 %, 33 spell power for lightning, a point of critical strikes for the bolts, Fire Nova that makes Flame
-- Shock longer, a shock that brings Stormstrike back against the undead.
near(first(play({rich=true,options=but(quiet,"shock"),gear={[18]=22395}}),"Earth Shock"),685.4*1.02,"Totem of Rage")
local log=play({rich=true,talents={maelstromWeapon=5},options=but(quiet,"noBolt"),luck={maelstrom=.4},gear={[18]=23199}});near(first(log,"Lightning Bolt"),(361.4+.714*433)*1.75,"Totem of the Storm")
local function bolt(relic) return only(play({rich=true,talents={maelstromWeapon=5},options=but(quiet,"noBolt"),luck={maelstrom=.4,["Lightning Bolt hit"]=.895},gear={[18]=relic},change=function(p) p.spellCrit=10 end}).landed,"Lightning Bolt")[1].crit end
assert(bolt(228176) and not bolt(nil),"Totem of Thunder")
local function burns(relic,mob) local log=play({rich=true,seconds=40,options=but(quiet,"noFlame","noNova","fire"),gear={[18]=relic},target={mob=mob}});return only(log.cast,"Flame Shock")[2].t end
assert(burns(278963)>burns(nil)+.9 and burns(278963,1)>burns(278963)+1.9,"Totem of Elders")
each(gaps(play({rich=true,talents={stormstrike=1},options=but(quiet,"shock","noStorm"),gear={[18]=278440},target={mob=8},seconds=20}),"Stormstrike"),7.5,"Totem of The Undergrove",1e-3)
local claw=db[280604];near(first(play({rich=true,talents={stormstrike=1},options=but(quiet,"noStorm"),gear={[16]=280604}}),"Stormstrike"),1.1*((claw.low+claw.high)/2+100*(claw.hand==4 and 3.3 or 2.4)),"Rage of the Storm")
''',
"sets":r'''
-- item_sets.go, and the two procs of sim/common/forever/items_sets.go that hear any spell with a price, a totem too.
local function wear(id,n) return function(p) p.sets[id]=n end end
local function dress(o,id,n) local f=o.change;o.change=function(p) if f then f(p) end;p.sets[id]=n end;return play(o) end
each(gaps(dress({rich=true,talents={stormstrike=1},options=but(quiet,"noStorm")},2110,5),"Stormstrike"),7.5,"Spiritcaller's Rage")
near(only(dress({rich=true,options=but(quiet,"fire")},527,2).cast,"Magma Totem")[1].cost,650*.88,"Earthshatterer")
local log=dress({rich=true,options=but(quiet,"shock"),luck={stormcaller=.19}},501,3);near(only(log.landed,"Earth Shock")[2].amount,531+.386*450,"Stormcaller's Garb")
log=dress({rich=true,options=but(quiet,"shock"),luck={["furious cast"]=.024}},187,5);near(only(log.landed,"Earth Shock")[2].amount,531+.386*465,"The Furious Storm from a spell")
log=dress({rich=true,options=but(quiet,"shock"),luck={furious=.04}},1679,4);near(only(log.landed,"Earth Shock")[2].amount,531+.386*465,"The Furious Storm from a swing")
log=dress({options=but(quiet,"shock"),luck={bounty=.024},change=function(p) p.mana=20000;p.spirit=0 end},185,5);near(log.mana[1].n,200,"Nature's Bounty")
local function crit(id,n) return only(dress({rich=true,options=but(quiet,"shock"),luck={["Earth Shock hit"]=.885},change=function(p) p.spellCrit=10 end},id,n).landed,"Earth Shock")[1].crit end
assert(crit(538,4) and not crit(538,3),"shocks of the arenas")
near(first(dress({rich=true,options=but(quiet,"shock"),target={mob=8}},535,3),"Earth Shock"),685.4*1.02,"against the undead")
''',
"what a spell or mana wakes":r'''
-- Natural Alignment Crystal: his spells hurt a fifth more and cost as much more, for 20 s (stat_bonus_cds_auto_gen.go).
local log=play({rich=true,options=but(quiet,"shock"),gear={[13]=19344}});local l,c=only(log.landed,"Earth Shock"),only(log.cast,"Earth Shock")
near(l[1].amount,685.4*1.2,"the crystal");near(c[1].cost,540,"its price");near(l[5].amount,685.4,"then as before");near(first(log,"Main Hand"),450,"not the blows")
-- What gives mana waits until there is room for the whole of it (shared/spell_data_energize.go).
log=play({options=but(quiet,"shock"),gear={[13]=23027},change=function(p) p.mana=20000;p.spirit=0 end});assert(#log.mana==1 and only(log.cast,"Earth Shock")[2].t<=log.mana[1].t,"after the second shock");near(log.mana[1].n,500,"Warmth of Forgiveness")
-- Nightfall: 15 % more from every spell for five seconds.
log=play({rich=true,options=but(quiet,"fire"),gear={[16]=19169},luck={["23605mh mh"]={.01,.99}},seconds=20});l=only(log.landed,"Magma Totem");near(l[1].amount/l[5].amount,1.15,"Nightfall");near(l[4].amount,l[5].amount,"five seconds")
-- The Zandalarian Hero Charm: 204 spell power, a twelfth less for each spell cast; what a spell sets off takes nothing (items_trinkets.go).
log=play({rich=true,options=but(quiet,"shock","noFlame"),gear={[13]=19950},seconds=19});l=only(log.landed,"Earth Shock");near(l[1].amount,685.4+.386*(204-17),"after Flame Shock");near(l[2].amount,l[1].amount-.386*17,"one more")
-- Smokey's Lighter burns all of them (stat_bonus_cds_auto_gen.go, spells_auto_gen.go).
local function smoke(count) return play({gear={[13]=13171},target={count=count},seconds=20}).r.abilities["Smokey's Lighter"].dmg end;near(smoke(3),3*smoke(1),"three enemies",.2)
-- Frozen Heart of the Mountain: Frost and Shadow alone.
near(first(play({rich=true,options=but(quiet,"shock"),gear={[13]=249469}}),"Earth Shock"),685.4,"not Nature");near(first(play({rich=true,options=with(but(quiet,"shock"),{shock="frost"}),gear={[13]=249469}}),"Frost Shock")-first(play({rich=true,options=with(quiet,{shock="frost"})}),"Frost Shock"),.386*29,"Frost")
-- Serpentbane Crown is a cast of a second and a half that leaves the swing alone (core/spelldata/attributes.go, KeepsCombatTimers).
log=play({gear={[1]=274609},luck={["first swing"]=.5}});l=only(log.landed,"Main Hand");near(l[1].t,.05,"the first swing",.002);near(l[2].t-l[1].t,3,"the second one")
''',
"weapon effects":r'''
-- An effect that reaches the enemy beside the first, stronger against some creatures. A wound is a blow for Maelstrom Weapon.
local function cleave(count,mob) local log=play({gear={[16]=278217},luck={["1306622mh mh"]=.01},target={count=count,mob=mob}});local l,n=only(log.landed,"Rotcleaver"),0;for _,e in ipairs(l) do if e.t==l[1].t then n=n+1 end end;return n,l[1].amount end
local n,a=cleave();assert(n==1);n=cleave(3);assert(n==2,n);local _,b=cleave(nil,8);near(b/a,3,"against the undead")
local options=but(quiet,"noBolt")
local function bolt(luck) return only(play({rich=true,talents={maelstromWeapon=5},options=options,gear={[16]=13285},luck=with({maelstrom=.4},luck)}).cast,"Lightning Bolt")[1].t end
assert(bolt({["17407mh mh"]=.01,["maelstrom wound"]=.4})<bolt({["17407mh mh"]=.01,["maelstrom wound"]=.99})-3,"a wound gives a charge")
''',
"creatures":r'''
-- A Dwarf and a Troll hurt Beasts by a twentieth more, a Skyborne Elementals; the blow of a totem takes nothing from it (core/racials.go).
local function damage(race,mob) return play({rich=true,race=race,options=but(quiet,"shock","fire"),target={mob=mob}}).r.abilities end
for race,mob in pairs({Dwarf=1,WindshaperSkyborne=4}) do local a,b=damage(race,mob),damage(race,7);for name,times in pairs({["Main Hand"]=1.05,["Earth Shock"]=1.05,["Magma Totem"]=1}) do near(a[name].dps/b[name].dps,times,race.." "..name) end end
''',
"habits":r'''
-- Each line of the list leaves with its option, and what it does with it. The words that nobody chose are those of the page.
local usual=D.ways({});assert(usual.imbue=="windfury" and usual.air=="wind" and usual.fire=="magma" and usual.shock=="earth" and usual.earth and usual.spring and usual.flame and usual.storm and usual.bolt and usual.nova and usual.rage)
local everything={stormstrike=1,maelstromWeapon=5,rageOfTheFarseer=1,waterShield=1}
for option,name in pairs({noFlame="Flame Shock",noStorm="Stormstrike",noBolt="Lightning Bolt",noNova="Fire Nova",noEarth="Strength of Earth Totem",noSpring="Mana Spring Totem",noWater="Water Shield",noRage="Rage of the Farseer"}) do
 local function casts(options) local a=play({rich=true,talents=everything,options=options,luck={maelstrom=.4}}).r.abilities[name];return a and a.casts or 0 end
 assert(casts({})>0 and casts({[option]=true})==0,option)
end
for key,q in pairs({air={"Windfury Totem","grace","Grace of Air Totem"},fire={"Magma Totem","searing","Searing Totem"},shock={"Earth Shock","frost","Frost Shock"}}) do
 local function casts(value,name) return #only(play({rich=true,options={[key]=value}}).cast,name) end
 assert(casts(nil,q[1])>0 and casts(q[2],q[1])==0 and casts(q[2],q[3])>0 and casts("none",q[1])==0 and casts("none",q[3])==0,key)
end
-- Agility and Strength of his own totems, the better of two alike.
local function blow(options,buffs) return first(play({options=options,buffs=buffs}),"Main Hand") end
near(blow(but(quiet,"noEarth"))-blow(quiet),2*42/14*3,"Strength of Earth");near(blow(but(quiet,"noEarth"),{"strengthOfEarthTotem"})-blow(quiet,{"strengthOfEarthTotem"}),0,"beside that of the group")
near(blow(with(but(quiet,"noEarth"),{bookStrength=true}))-blow(quiet),2*53/14*3,"rank 5")
''',
}
# ---- the sheet
# Where the reference keeps each statistic.
FIELDS=dict(strength=("Stats",0),agility=("Stats",1),intellect=("Stats",3),sp=("Stats",5),pierce=("Stats",12),spirit=("Stats",13),ap=("Stats",14),armorPen=("Stats",20),mana=("Stats",30),mp5=("Stats",31),
 hit=("Pseudo",12),spellHit=("Pseudo",13),crit=("Pseudo",14),spellCrit=("Pseudo",15),expertise=("Pseudo",27))
def differs(p,x):
    """What the addon says of a character beside the reference: every field that is not the same to the last digit."""
    want={k:x[z][i] for k,(z,i) in FIELDS.items()}
    want.update(hasteMult=1+x["Pseudo"][20]/100,castSpeed=1+x["Pseudo"][22]/100)
    have={k:p[k] or 0 for k in want}
    # The reference adds the power of every spell to that of a school.
    for word,i in (("fire",7),("frost",8),("nature",10)):have[word],want[word]=p[word],x["Stats"][i]
    return {k:(have[k],v) for k,v in want.items() if abs(have[k]-v)>1e-6}
def statistics():
    """Every case of the references, then characters in random pieces, buffs, drinks and talents: attack power, power of the
    spells, mana, hit, critical strikes, haste, to the last digit."""
    vm=modules.load(check.TOKEN);n=0
    for name in check.FILES:
        for x in json.loads(Path("tests/enhancement%s_refs.json"%("_"+name if name!="refs" else "")).read_text(encoding="utf-8")):
            # What a piece gives against one kind of creature is in the fights of the reference, not on its sheet.
            p=check.profile(vm,dict(x,Mob=0));bad=differs(p,x);assert not bad,(name,x["GearName"],x["State"],x["Race"],bad);n+=1
    many=json.loads(Path("tests/enhancement_sheets.json").read_text(encoding="utf-8"))
    for j,x in enumerate(many):bad=differs(check.character(vm,x["Settings"]),x);assert not bad,(j,x["Settings"]["player"]["race"],bad)
    print("Statistics:",n,"sheets of the references and",len(many),"characters at random as in WoWSims, to the last digit OK")
def asks(count=200,seed=1,fight=0):
    """Characters for the bench: every piece he can wear is there before one comes back. No kind of creature: what a piece gives
    against one is not on the sheet of the reference, only in its fights. With `fight`, each has one of his own: how long, how
    many, which creature, what weakens it; a potion, a rune, an explosive, an oil or a stone; and only what the addon counts."""
    import random
    rng=random.Random(seed);vm=modules.load(check.TOKEN);g=vm.globals();M,db=g.DeltaSimProfiles,g.DeltaSimCatalog;t=vm.table_from;items=db["items"];D=g.DeltaSimClasses.active.combat
    # Under level 40 the reference leaves the effects of most weapons asleep, and the addon counts them, as the Energy Cloak (9397). It
    # drinks from a tankard for which one has to sit (4696), the addon does not. It knows nothing of the Totem of Sustaining (23200).
    counted=lambda k:not fight or not M.partialItem(k) and not M.rateKey(k) and k not in (9397,4696,23200) and not (items[k].low and (g.DeltaSimLevels[k] or 60)<40)
    slots=list(M.slots.values());by={s:sorted(k for k in items.keys() if M.fits(items[k],s) and counted(k)) for s in slots};left={s:set(by[s]) for s in slots}
    trees=json.loads(Path(".ref/forever/ui/sim/talents/trees/shaman.json").read_text(encoding="utf-8"));out=[]
    kinds=lambda *q:[k for k in sorted(db.consumes.keys()) if db.consumes[k].kind in q]
    while len(out)<count:
        gear,worn,two={},[],rng.random()<.7
        for s in slots:
            right=lambda k:(items[k].hand==4)==two if s==16 else items[k].wt in ("Shield","OffHand") if s==17 else True
            pool=[k for k in sorted(left[s]) if right(k)] or [k for k in by[s] if right(k)];one={}
            if not (s==17 and two) and rng.random()>=(0 if fight and s==16 else .03):
                k=rng.choice(pool);can=M.canEquip(t(gear),s,k)
                if (can[0] if isinstance(can,tuple) else can):
                    gear[s]=k;left[s].discard(k);one=dict(id=k);fit=[e.id for e in db.enchants.values() if M.enchantFits(e,items[k]) and not (fight and M.partialEnchant(e))]
                    if fit and rng.random()<.8:one["enchant"]=rng.choice(fit)
                    if items[k].suffix:one["randomSuffix"]=rng.choice(list(items[k].suffix.values()))
            worn.append(one)
        b=t(dict(buffs=t({}),consumes=t({})))
        for name in (*check.RAID,*check.PARTY,*check.OWN):
            if rng.random()<.18 and not b.buffs[name]:M.toggleBuff(b,name)
        for id,x in sorted(db.consumes.items()):
            if (x.kind in (2,3,4,11,13) or id in (12217,12451,12460,5206,12450,8410,8412,8423,8424,9088)) and not x.only and rng.random()<.12:M.toggleFood(b,id)
        c={}
        for id in sorted(b.consumes.keys()):
            kind=db.consumes[id].kind
            if kind==2:c["flaskId"]=id
            elif kind==3 and id!=12217:c["foodId"]=id
            else:c.setdefault("elixirIds" if kind==11 else "extraIds",[]).append(id)
        given=lambda names:{f:v for n,(f,v) in names.items() if b.buffs[n]}
        code="-".join("".join(str(rng.choice([0,q["maxPoints"],rng.randint(0,q["maxPoints"])])) for q in tree["talents"]) for tree in trees)
        row=dict(player=dict(race="Race"+rng.choice(list(M.races.values())),equipment=dict(items=worn),talentsString=code,consumables=c,buffs=given(check.OWN),profession1="Leatherworking",profession2="Tailoring",
         enhancementShaman=dict(options=dict(classOptions=dict(imbueMh=rng.choice(sorted(check.SITS)))))),raidBuffs=given(check.RAID),partyBuffs=given(check.PARTY),debuffs={})
        if fight:
            row["player"]["profession1"]="Engineering" # who throws an explosive
            for word,pool,chance in (("resourcePotId",[k for k in kinds(1) if D.potions[k]],.5),("conjuredId",[12662,20520],.4),("explosiveId",[k for k in kinds(5) if db.consumes[k].damage and D.drink(k,db.consumes[k])],.3),
                                     ("mhImbueId",[k for k in kinds(6) if M.stoneFits(items[gear[16]],db.consumes[k])] if 16 in gear else [],.6)):
                if pool and rng.random()<chance:c[word]=rng.choice(pool)
            row["debuffs"]={f:v for n,(f,v) in check.DEBUFFS.items() if rng.random()<.6}
            one=dict(level=rng.choice([60,61,62,63,63,63]),mobType=rng.randint(0,9))
            row["encounter"]=dict(duration=rng.randint(30,240),targets=[one]*(1 if rng.random()<.6 else rng.randint(2,6)))
            if any(check.character(vm,row).warnings.values()):continue
        out.append(row)
    return out
def fights():
    """The addon with the tools above. state(u): what a stream holds when its next draw is u."""
    vm=modules.load(check.TOKEN);E=vm.globals().DeltaSimEngine;mod,mul=int(E.MOD),int(E.MUL);back=pow(mul,-1,mod)
    vm.globals().state=lambda u:round(u*mod)*back%mod
    vm.execute(FIGHT,name="tests/enhancement.py");return vm
def rules(*names):
    vm=fights();wrong=[]
    for name,code in RULES.items():
        if names and name not in names:continue
        try:vm.execute(code,name=name)
        except Exception as e:wrong.append("%s: %s"%(name,str(e).splitlines()[0]))
    assert not wrong,"\n".join(wrong)
    print("Rules:",len(names or RULES),"of them on fights played event by event OK")
# ---- the numbers of his spells
# What each kind of change of a talent does to a spell: the field of E.Prepare, and its value from what the row says.
CHANGES=dict(DAMAGE=("mult",lambda v,x:v*(1+x/100)),COST=("cost",lambda v,x:v*(1+x/100)),COOLDOWN=("cd",lambda v,x:v+x/1000),CASTING_TIME=("cast",lambda v,x:v+x/1000),
 DURATION=("dur",lambda v,x:v+x/1000),CRITICAL_CHANCE=("crit",lambda v,x:v+x/100),CRIT_DAMAGE_BONUS=("bonus",lambda v,x:v+x/200))
BLOW=("mult","crit","bonus")
# Rows that a row does not name: the attack power of Windfury Weapon, and what Flametongue Weapon adds for each second of the weapon.
GUST,EMBER=16361,16344
def numbers():
    """Damage, prices and clocks of ShamanStrikes.lua as in the spell rows, and what each talent changes, spell by spell."""
    import mage
    if not (mage.FOREVER/"sim/core/spelldata/spells_auto_gen.go").exists():print("Numbers: no .ref/forever here, nothing compared");return
    R=mage.Rows();vm=modules.load(check.TOKEN);spells=mage.lua(vm.globals().DeltaSimClasses.active.combat.spells);seen=0;wrong=[]
    def same(what,have,want):
        nonlocal seen;seen+=1
        if abs((have or 0)-(want or 0))>2e-5*max(1,abs(want or 0)):wrong.append((what,have,want))
    def effect(i,*kinds):return next((e for j in R.near(i) for e in R.effects(j) if set(R.kind(e))&set(kinds)),None)
    for key,s in spells.items():
        i=s["id"];price=(re.search(r"Powers: \[\]Power\{\{(.*?)\}",R.rows[i]) or ["",""])[1]
        # Stormstrike costs a share of the mana of a bare Shaman, 1 520, in whole points (core/base_stats_auto_gen.go).
        if "cost" in s:same((key,"cost"),s["cost"],R.number(price,"Cost") or round(15.20*R.number(price,"CostPct")))
        if "cd" in s:same((key,"cd"),s["cd"],R.of(i,"CooldownMs","CategoryCooldownMs")/1000)
        if "dur" in s:same((key,"dur"),s["dur"],R.of(i,"DurationMs")/1000)
        if "cast" in s:same((key,"cast"),s["cast"],R.of(i,"CastTimeMs")/1000)
        if "ppm" in s:same((key,"ppm"),s["ppm"],R.of(i,"RPPM"))
        hit=effect(s.get("hit",i),"SCHOOL_DAMAGE")
        if "base" in s:
            for field,want in dict(base=R.base(hit),gain=R.gain(hit),spread=R.number(hit,"Variance"),coef=R.number(hit,"SPCoef")).items():
                if key=="flametongue" and field=="base":e=R.effects(EMBER)[0];want=(R.base(e)+R.gain(e))/100
                same((key,field),s.get(field),want)
        if "tick" in s:
            e=effect(i,"PERIODIC_DAMAGE");period=R.number(e,"PeriodMs");assert period==3000,key
            for field,want in dict(tick=R.base(e)+R.gain(e),burn=R.number(e,"SPCoef"),count=R.of(i,"DurationMs")/period).items():same((key,field),s[field],want)
        for field,kind in dict(str="MOD_STAT",agi="MOD_STAT",ap="MOD_ATTACK_POWER").items():
            if field in s:e=effect(GUST if key=="windfury" else i,kind);same((key,field),s[field],R.base(e)+R.gain(e))
        if "haste" in s:same((key,"haste"),s["haste"],1+R.base(effect(i,"MOD_MELEE_RANGED_HASTE_2"))/100)
    # ---- talents: what the masks of each row name, and nothing else
    vm.execute('''
local M,E=DeltaSimProfiles,DeltaSimEngine
function prepared(talents)
 local p=M.build({gear={[16]=18828},ench={},suffix={},talents=talents,options={},buffs={},consumes={},stones={},poisons={},race="Tauren",level=60,loose=true},{duration=60,durationVariation=0})
 assert(not p.error,p.error);return E.Prepare(p)
end''')
    def state(**talents):
        c=vm.globals().prepared(vm.table_from(talents));out={}
        for key in spells:
            q=c.spells[key]
            for field in ("cost","cd","cast","dur"):out[key,field]=q[field]
            for field in BLOW:out[key,field]=q[field] if "base" in spells[key] else None
            if q.tick:out[key,"dur"]=q.count*3
        out["windfury","ap"]=c.windPower;out["spring","mp5"]=c.spells.spring.gives.mp5;return out
    bare=state();links=0
    # Three that he wears for a time, or that another spell carries: they are played event by event (rules).
    later={"lightningMastery","naturesSwiftness"}
    for t in (t for tree in json.loads((mage.FOREVER/"ui/sim/talents/trees/shaman.json").read_text(encoding="utf-8")) for t in tree["talents"]):
        i,name=t["spellId"],t["fieldName"]
        if name in later:continue
        for n in range(1,t["maxPoints"]+1):
            want=dict(bare);value=lambda k:R.curves[i][k][n-1] if i in R.curves else R.points(i)[k]
            for k,e in enumerate(R.effects(i)):
                change=CHANGES.get(R.ops.get(int(R.number(e,"Misc")))) if R.kind(e)[1] in ("ADD_PCT_MODIFIER","ADD_FLAT_MODIFIER") else None
                if not change:continue
                family,bits=R.mask(e);field,done=change
                for key,s in spells.items():
                    f,b=R.mask(R.head(s.get("hit",s["id"]) if field in BLOW else s["id"]))
                    if f==family and want[key,field] is not None and any(b.get(w,0)&v for w,v in bits.items()):want[key,field]=done(want[key,field],value(k));links+=1
            # An imbue is an enchant: its attack power is in the order of the row (weapon_imbues.go). Mana Spring counts whole points.
            if name=="elementalWeapons":want["windfury","ap"]*=1+value(2)/100
            want["shield","crit"]=bare["shield","crit"] # an orb of Lightning Shield never strikes critically (shields.go)
            if name=="restorativeTotems":want["spring","mp5"]=int(10*(1+value(0)/100)+1e-9)*2.5
            have=state(**{name:n})
            for q in want:same((name,n)+q,have[q],want[q])
    assert not wrong,wrong[:20]
    print("Numbers:",seen,"numbers of ShamanStrikes.lua as in the spell rows of WoWSims,",links,"changes by a talent among them OK")


# ---- the pages at level 60
PAGES='''
local token,role,level="SHAMAN","enhancement",60
start();R=S.roles;W,B,P=S.workshop,S.bench,S.planner
S.state.talentString=learn(role,60);dress(60);reread();open()
assert(S.engine=="mana" and S.mana==S.class.combat and S.mana.key=="SHAMAN.enhancement" and not S.mana.caster and S.unit=="DPS" and not S.ep and not S.facts.available() and R.now.key==role,tostring(S.engine))
S.context.write(DeltaSimDB,"dungeon");S.changed();DeltaSimDB.iterations=100
-- What a sentence must never say to a Shaman who holds one weapon and strikes, whatever the page.
local never={"poison","Voleur","Chasseur","Paladin","familier","Sceau","Débiter","Embuscade","combo","Attaque pernicieuse","main gauche","Marque de mort","Évocation","Déflagration","que tu attaques à distance",
 "Surcharge","%%[sd]","%f[%a]nil%f[%A]","%f[%a]nan%f[%A]"}
local seen={}
function screen(where)
 S.Draw();assert(not S.lastDrawError,where..": "..tostring(S.lastDrawError));mockDrain(200000);S.Draw();assert(not S.lastDrawError,where..": "..tostring(S.lastDrawError))
 local all={}
 for _,c in ipairs(S.layout()) do for _,text in ipairs({c.text or false,c.tip or false,c.nativeTip or false}) do if text then
  text=tostring(text):gsub("|T.-|t",""):gsub("|cff%x%x%x%x%x%x",""):gsub("|r",""):gsub("Chasseur corrompu","");all[#all+1]=text -- one of the bosses
  for _,word in ipairs(never) do assert(not text:find(word),where..": "..word.." in "..text) end
  -- A key that has no sentence shows itself.
  for word in text:gmatch("%f[%a]%l+%.%a[%a%d%.]*") do assert(not word:find("^%l+%.%l+$") or DeltaSim.texts[word]==nil and not word:find("^play") and not word:find("^source") and not word:find("^imbue"),where..": the key "..word) end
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
says("slot 18","Totem")
E.enter(1)
-- Where the damage comes from: his weapon, what sits on it, his spells, his totems. Each has its icon.
E.navigate(3);screen("fight");says("fight","Arme Furie-des-vents","Frappe-tempête","Éclair","Horion de terre","Horion de flammes","Totem de magma","Nova de feu")
assert(not seen.fight:find("burn",1,true))
local icons=S.damageIcons(S.sheet);for name,a in pairs(S.results.abilities) do if a.dps>0 then local v=icons(name);assert(v.spell or v.id or name=="Touch of the Grave",name.." has no icon of its own") end end
S.context.write(DeltaSimDB,"solo");S.changed();screen("solo fight");S.context.write(DeltaSimDB,"dungeon");S.changed()
-- The five rooms of the workshop.
for _,q in ipairs({{"pieces",16},{"talents"},{"prep"},{"target"},{"sets"}}) do E.lab(q[1],q[2]);screen(q[1]) end
for _,aspect in ipairs({"enchant","stone"}) do E.lab("pieces",16);W.rooms.pieces.pick(16,aspect);screen(aspect) end
-- Which imbue suits his weapon: each one is fought beside the one it wears, and none is chosen for him.
E.lab("pieces",16);W.rooms.pieces.pick(16,"imbue");screen("imbue");says("imbue","Furie-des-vents","Langue de feu","Arme de givre","Croque-roc")
-- Every relic has a number, or says that its effect is not counted.
E.lab("pieces",18);screen("relics");local shown=0
for _,row in ipairs(W.rooms.pieces.shown) do if row.id then shown=shown+1;assert(not DeltaSimProfiles.partialItem(row.id),row.id) end end
assert(shown>=8,shown)
E.lab("prep");for _,part in ipairs({"group","drink","enemy"}) do W.rooms.prep.part=part;screen("prep "..part) end
says("prep group","Bénédiction","Cri de guerre");says("prep enemy","Fracasser armure","Malédiction des éléments")
W.rooms.prep.part="group";S.Draw();local wise;for _,row in ipairs(W.rooms.prep.rows) do if row.buff=="judgementOfWisdom" then wise=row end end;assert(wise and wise.text~="","the mana that a judgement gives")
E.lab("target");screen("target")
-- Each habit can be changed and comes back.
local list=S.mana.habits(S.sheet,function(key,negative) return {key=key,negative=negative} end,function(key,values) return {key=key,values=values} end)
assert(#list>=12,#list)
for _,o in ipairs(list) do
 assert(S.texts["play."..o.key] and S.texts["play."..o.key.."Tip"],o.key)
 for _,v in ipairs(o.values and {o.values[2][1],o.values[#o.values][1]} or {true}) do
  W.change(function(b) b.options[o.key]=v end);assert(S.sheet.options[o.key]==v);screen("habit "..o.key.." "..tostring(v))
 end
 W.change(function(b) b.options[o.key]=nil end)
end
-- The searches: talents, habits, the best outfit of the bags, what another place gives.
E.lab("talents");W.rooms.talents.show("best");S.search.start("talents");screen("best talents");assert(S.search.found("talents"),"no answer about talents")
W.rooms.talents.show("models");screen("known builds");says("known builds","Amélioration");assert(not seen["known builds"]:find("Élémentaire, focalisation",1,true));W.rooms.talents.show("races");screen("races");W.rooms.talents.show("trees")
E.lab("target");W.rooms.target.tune=true;S.search.start("habits");screen("best habits");assert(S.search.found("habits"),"no answer about habits");W.rooms.target.tune=nil
E.lab("sets");W.rooms.sets.view="best";P.run();screen("best outfit");assert(#S.outfit.results>0)
W.rooms.sets.view="list";W.rooms.sets.models=true;screen("models")
E.navigate(2);G.ask();local n=0;while G.awake and n<60000 do advance();n=n+1 end;screen("places");assert(G.ready and #G.places>4,#G.places);says("places","DPS")
for i=1,4 do E.navigate(4);E.settings=i;screen("settings "..i) end
-- A real fight beside the simulation, with a burst that was never used.
S.state.reviews={{at=1,dps=500,total=500*94,duration=94,label="Un boss",casts={[17364]=11},spells={[17364]=200*94,[6603]=300*94}}};S.review.choose(1);E.navigate(3);E.real=true;S.review.compare();mockDrain(400000);screen("real fight");says("real fight","Rage of the Farseer");E.real=nil
-- What nobody measured is named, and what a trinket does is told in words.
assert(DeltaSimProfiles.partialItem(14023) and not DeltaSimProfiles.partialItem(19344) and DeltaSimProfiles.partialItem(940))
-- Several enemies: the page of the fight says so.
DeltaSimDB.target.count=4;S.changed();E.lab("target");screen("several");E.navigate(3);screen("several fight");says("several fight","Totem de magma","Nova de feu");DeltaSimDB.target.count=nil;S.changed()
-- Points instead of fights for who asks.
S.toggleMode(true);mockDrain(100000);assert(S.ep and S.unit=="EP" and S.engine=="mana")
for page=1,4 do E.navigate(page);screen("points "..page) end
says("points 1"," EP");E.pickSlot(18);screen("points relic")
for _,room in ipairs({"pieces","talents","prep","target","sets"}) do E.lab(room,room=="pieces" and 16 or nil);screen("points "..room) end
S.toggleMode(false);mockDrain(100000);assert(not S.ep and S.unit=="DPS" and S.engine=="mana")
-- The two other roles have an engine of their own, and he comes back to his.
R.choose("elemental");mockDrain(100000);assert(R.now.key=="elemental" and S.engine=="caster" and S.mana.caster and S.mana.key~="SHAMAN.enhancement" and S.unit=="DPS")
R.choose("restoration");mockDrain(100000);assert(R.now.key=="restoration" and S.engine=="caster" and S.mana.heals and S.unit=="HPS");E.navigate(1);S.Draw();assert(not S.lastDrawError,S.lastDrawError)
R.choose(nil);mockDrain(100000);assert(R.now.key==role and S.engine=="mana" and S.mana.key=="SHAMAN.enhancement" and S.unit=="DPS")
for _,c in ipairs({"","sacs","objectifs","combat","bilan","atelier","talents","preparation","boss","tenue","contexte solo","contexte donjon","verdict 17068","quetes","role","points","dps","debug","aide"}) do
 printed={};SlashCmdList.DELTASIM(c);mockDrain(100000)
 for _,line in ipairs(printed) do for _,word in ipairs(never) do assert(c:find("poison") or not line:find(word),c..": "..line) end end
end
mockEvent("PLAYER_LOGOUT")
'''
def pages():
    """Everything a level 60 Shaman who strikes opens: the sources of his damage, his imbues, his habits, the searches, the relics."""
    import classes
    vm=classes.session("SHAMAN",60)
    vm.execute(PAGES,name="pages")
    # The sheet comes back at the next login, with the fights.
    again=classes.session("SHAMAN",60,vm.eval("serialize(DeltaSimDB)"))
    again.execute('start();assert(S.engine=="mana" and S.mana.key=="SHAMAN.enhancement" and S.roles.now.key=="enhancement" and S.sheet and not S.sheet.fallback)')
    print("Pages of a level 60 Enhancement: five pages, five rooms, the imbues, every habit, the relics, the searches, a real fight, points on request, the two other roles, the next login OK")
def arrival():
    """From 59 to 60: statistics and the fights to come, then fights with the whole sheet. Talents that the client hides."""
    import classes
    vm=classes.session("SHAMAN",59)
    vm.execute('''
local token,level="SHAMAN",59
start();S.state.talentString=learn("enhancement",59);dress(59);reread();open()
assert(not S.engine and not S.mana and S.facts.available() and S.unit=="" and S.roles.now.key=="enhancement")
-- What a piece will be worth at level 60, with the talents of the destination: a number and its margin.
DeltaSimDB.duration,DeltaSimDB.durationVariation=15,0
for _,b in ipairs(H.builds()) do if b.role=="enhancement" then H.choose(b);break end end
settle();assert(H.applies() and H.now and H.now.ref and not H.now.ref.error and H.now.ref.ap,tostring(H.lastError))
local later=0;for _,item in ipairs(S.loot.bags) do local v=S.verdict.current(item);assert(v.method=="facts" and not v.delta);if v.ahead then later=later+1;assert(v.ahead.row.unit=="DPS" and v.ahead.row.margin) end end
assert(later>0,"no answer for level 60");H.choose(nil)
levelUp(60);settle();S.state.talentString=learn("enhancement",60);reread()
assert(S.engine=="mana" and S.mana and S.mana.key=="SHAMAN.enhancement" and S.unit=="DPS" and S.sheet.engine=="mana" and not S.facts.available(),tostring(S.engine))
S.simulate(false,true,true);mockDrain(200000);assert(S.results and S.results.dps>100)
''',name="arrival")
    # The client hides the talents: the known build of the role that he chose stands in, and the page says it.
    vm=classes.session("SHAMAN",60)
    vm.execute('''
start();S.state.talentString=nil;S.roles.choose("enhancement");mockDrain(60000);dress(60);reread()
assert(S.engine=="mana" and S.live.fallback and S.live.talents.maelstromWeapon and not S.live.talents.lightningOverload)
local said;for _,w in ipairs(DeltaSimProfiles.build(S.sheet,DeltaSimDB).warnings) do if w:find("Talents illisibles",1,true) and w:find("Amélioration",1,true) then said=true end end
assert(said,"nothing says that these talents are not his")
-- The role that heals gets a build that heals.
S.roles.choose("restoration");mockDrain(60000);reread();assert(S.engine=="caster" and S.mana.heals and S.live.fallback and S.live.talents.riptide and not S.live.talents.maelstromWeapon,"a build that does not heal")
''',name="hidden talents")
    print("From level 59 to 60: answers for later, then the fights begin, and hidden talents are told OK")

if __name__=="__main__":
    import parallel
    wanted=[a for a in sys.argv[1:] if not a.startswith("-") and not a.endswith(".zip")]
    if wanted[:1]==["rule"]:rules(*wanted[1:]);sys.exit()
    if wanted[:1]==["asks"]:print(json.dumps(asks(*map(int,wanted[1:]))));sys.exit()
    jobs=[(name,()) for name in ("statistics","numbers","rules","pages","arrival")]
    parallel.run("enhancement",[j for j in jobs if not wanted or j[0] in wanted])
    print("Enhancement OK")
