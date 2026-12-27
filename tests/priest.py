"""The Shadow Priest: his statistics digit for digit, the rules of his spells, his pages at level 60. See docs/PRETRE.md.

python tests/priest.py                everything that needs only the files of the addon, and the numbers of PriestCombat.lua
                                      against the spell rows of WoWSims when .ref/forever is there
python tests/priest.py rules pages    only these parts
python tests/priest.py edits talents  the changes of the page behind tests/priest_talents_refs.json (or habits), for RS_EDITS of
                                      tools/caster_bench.go

Each rule is checked on one fight played event by event (E.trace), against the number of the spell rows or of the Go
code of the pinned revision, whose file is named beside it."""
import json,re,sys
from pathlib import Path
import casters,modules
from check import luck
FIGHT=r'''
E,M,X,S=DeltaSimEngine,DeltaSimProfiles,DeltaSimCasters,DeltaSim
C=X.class
-- A Priest without a single piece, alone, whose spells always give their mean. miss and crit: "never" unless asked.
function bare(seconds,how)
 how=how or {}
 for _,row in pairs(C.spells) do row.usual=row.usual or row.spread or 0;row.spread=how.spread and row.usual or 0 end
 local b=M.preset(shadow,false,how.race or "Human");b.loose=true -- a tree may have holes here
 b.gear,b.ench,b.suffix,b.stones={},{},{},{};b.buffs={};b.consumes={}
 for k,v in pairs(how.talents or {}) do b.talents[k]=v or nil end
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
for i,b in ipairs(DeltaSimClasses.active.builds) do if b.name=="PRIEST.shadow" and b.tier=="pre" then shadow=i end end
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
function near(a,b,what,slack) assert(a and b and math.abs(a-b)<=(slack or 1e-6)*math.max(1,math.abs(b)),string.format("%s: %s instead of %s",what,tostring(a),tostring(b))) end
MB,MF,SWP,SWD,DP,SS,VE="Mind Blast","Mind Flay","Shadow Word: Pain","Shadow Word: Death","Devouring Plague","Starshards","Vampiric Embrace"
KEYS={[MB]="mindBlast",[MF]="mindFlay",[SWP]="shadowWordPain",[SWD]="shadowWordDeath",[DP]="devouringPlague",[SS]="starshards"}
-- Darkness 5/5, Shadowform, Twin Disciplines 5/5: ten percent, ten percent, and five for the spells without a cast.
SHADE=1.10*1.10
-- The damage of one plain hit, or of one tick: base points, share of the spell power, then what multiplies them.
function hit(name,p,mult)
 local row=C.spells[KEYS[name]]
 local power=p.sp+p.power[row.school]
 local plain=row.dot and row.dot.tick+row.dot.coef*power or row.base+row.gain+row.coef*power
 return plain*(row.school=="shadow" and SHADE or 1)*(name==MB and 1 or 1.05)*(mult or 1)
end
-- Nothing that grows during the fight: neither the web nor Dark Inspiration.
still={shadowWeaving=false,darkInspiration=false}
function with(...) local t={};for _,one in ipairs({...}) do for k,v in pairs(one) do t[k]=v end end;return t end
'''
def fights():
    vm=modules.load("PRIEST");vm.execute(FIGHT,name="tests/priest.py");return vm

# ---- the changes of the page of WoWSims, one at a time: talents, then habits. The names are those of the files.
PAGE="00530200103-3-50042201251312051"
TALENTS=dict(twinDisciplines=dict(twinDisciplines=0),mentalStrength=dict(mentalStrength=0),meditation=dict(meditation=0),innerFocus=dict(innerFocus=0),mentalAgility=dict(mentalAgility=3),
    shadowFocus=dict(shadowFocus=0),mindBlast0=dict(improvedMindBlast=0),mindBlast5=dict(improvedMindBlast=5),shadowWordPain=dict(improvedShadowWordPain=0),
    mindFlay=dict(mindFlay=0,improvedMindFlay=0),mindFlay0=dict(improvedMindFlay=0),mindFlay1=dict(improvedMindFlay=1),darkInspiration=dict(darkInspiration=0),
    shadowWeaving0=dict(shadowWeaving=0),shadowWeaving1=dict(shadowWeaving=1),devouringContagion=dict(devouringContagion=0),darkness=dict(darkness=0),shadowform=dict(shadowform=0),
    earlyDemise=dict(earlyDemise=2),spiritualGuidance=dict(spiritualGuidance=5),powerInfusion=dict(powerInfusion=1,shadowform=0),
    starshards=dict(darkness=0,improvedMindFlay=0,shadowform=0)) # a Night Elf, whose own channel then beats Mind Flay
HABITS=dict(noDeath=("cast shadow_word_death","# none"),noPlague=("cast devouring_plague if not dot(devouring_plague).is_active","# none"),
    embrace=("# cast vampiric_embrace","cast vampiric_embrace"),flay=("until or($MF3)","until or($MF3, $MF2 and spell(mind_blast).is_ready)"))
def edits(kind):
    """What RS_EDITS of tools/caster_bench.go must say to write one of the two files again."""
    if kind=="habits":return ";;".join("|".join((name,*change)) for name,change in HABITS.items())
    C=modules.load("PRIEST").globals().DeltaSimCharacter;out=[]
    for name,change in TALENTS.items():
        T=C.ParseTalentString(PAGE)
        for k,v in change.items():T[k]=v or None
        out.append("|".join((name,PAGE,C.TalentString(T),*(("race human","race night_elf") if name=="starshards" else ()))))
    return ";;".join(out)
FILES=("","varied","multi","gear","talents","habits")
def statistics():
    """Every sheet of the references: Intellect, Spirit, Stamina, mana, health, power, hit, crit, haste, to the last digit."""
    vm=casters.load("PRIEST");M=vm.globals().DeltaSimProfiles;X=vm.globals().DeltaSimCasters;n=0
    fields=dict(intellect=3,spirit=13,stamina=2,mana=30,mp5=31,sp=5,pierce=12,maxHealth=29)
    # The staff of the pre-raid outfit is used three seconds before the fight, once WoWSims has written its sheet.
    staff=dict(X.buffs.headmastersCharge.items());assert staff=={"int":20};X.buffs.headmastersCharge=vm.table()
    for kind in FILES:
        for x in casters.cases("PRIEST",kind):
            p=casters.profile(vm,"PRIEST",x);s,q=x["Stats"],x["Pseudo"]
            want={k:s[i] for k,i in fields.items()}|dict(spellHit=q[13],spellCrit=q[15],castSpeed=q[19]*(1+s[19]/1000))
            have={k:p[k] for k in want}|{k:p.power[k] for k in ("arcane","fire","frost","holy","nature","shadow")}
            want|=dict(arcane=s[6],fire=s[7],frost=s[8],holy=s[9],nature=s[10],shadow=s[11])
            assert all(abs(have[k]-v)<1e-6 for k,v in want.items()),(kind,x["GearName"],x["State"],x["Race"],{k:(have[k],v) for k,v in want.items() if abs(have[k]-v)>=1e-6})
            n+=1
    print("Statistics:",n,"sheets as in WoWSims, to the last digit OK")
RULES={
# ---- clocks
"cast times":r'''
-- The fight opens with a Mind Blast that lands at once. It lasts 1.5 s, and an instant keeps the hands busy as long: haste
-- divides both, to the millisecond, and an instant never takes less than a second (sim/core/cast.go).
for _,speed in ipairs({1,1.2,2}) do
 local log=play(bare(120,{rich=true,change=function(p) p.castSpeed=speed end}))
 local cast,lock=math.floor(1.5/speed*1000+.5)/1000,math.max(1,math.floor(1.5/speed*1000+.5)/1000)
 assert(log.cast[1].name==MB and log.cast[1].t==0 and log.cast[2].name==SWP)
 local pairs2,blast=0,0
 for i=3,#log.cast do
  local a,b=log.cast[i-1],log.cast[i]
  if a.name==MB then blast=a.t end
  if a.name==SWP or a.name==DP or a.name==SWD then
   if b.name==MB then if blast+6<=a.t+lock then near(b.t-a.t,lock+cast,"Mind Blast after "..a.name);pairs2=pairs2+1 end
   elseif b.name~="Inner Focus" and b.t-a.t<lock+1e-6 then near(b.t-a.t,lock,b.name.." after "..a.name);pairs2=pairs2+1 end
  end
 end
 assert(pairs2>=8,pairs2)
end
''',
"Mind Flay":r'''
-- Three ticks one second apart, that no haste brings closer, and each hurts 35 % more than the one before with Improved Mind Flay 2/2
-- (mind_flay.go). The next spell waits a tenth to a quarter of a second once the channel is over (sim/core/dot.go).
for rank,rise in pairs({[0]=1,[1]=1.18,[2]=1.35}) do
 local p=bare(100,{rich=true,talents=with(still,{improvedMindFlay=rank>0 and rank}),change=function(p) p.castSpeed=1.3;p.sp=300 end})
 local log=play(p)
 local ticks,n,waits=only(log.landed,MF),0,0
 for i,e in ipairs(log.cast) do if e.name==MF and e.t<95 then
  for j=1,3 do n=n+1;near(ticks[n].t,e.t+j,"date of tick "..j);near(ticks[n].amount,hit(MF,p,rise^(j-1)),"tick "..j) end
  local after=log.cast[i+1]
  local rest=after.t-(after.name==MB and 1.154 or 0)-e.t-3
  assert(rest>=.1-1e-6 and rest<=.25+1e-6,after.name..": "..rest);waits=waits+1
 end end
 assert(waits>=15,waits)
end
''',
"Mind Flay cut short":r'''
-- Cut at two ticks when Mind Blast is ready then, and only then. The one that Inner Focus makes free goes to its end, as the
-- reference casts it outside of its rule (defaults.siml, core/apl.go).
local cut,whole,free=0,0,0
local log=play(bare(300,{rich=true,options={flay=2}}))
local ticks,blast=only(log.landed,MF),-1
for i,e in ipairs(log.cast) do
 if e.name==MB then blast=e.t elseif e.name==MF and e.t<295 then
  local n=0;for _,tick in ipairs(ticks) do if tick.t>e.t+1e-6 and tick.t<=e.t+3+1e-6 then n=n+1 end end
  local ready=blast+C.spells.mindBlast.cd-2<=e.t+2+1e-9 -- 8 s, less the two of Improved Mind Blast 4/5
  if e.cost==0 then free=free+1;assert(n==3,"a free one was cut") elseif ready then cut=cut+1;assert(n==2 and log.cast[i+1].name==MB,n) else whole=whole+1;assert(n==3,n) end
 end
end
assert(cut>=5 and whole>=20 and free>=1,cut.." "..whole.." "..free)
-- Without the choice, no channel is cut.
local log=play(bare(100,{rich=true}));local a,b=#only(log.cast,MF),#only(log.landed,MF);assert(b>=3*a-3)
''',
# ---- damage
"plain hits":r'''
-- Base points, points of the levels, share of the spell power, then Darkness, Shadowform and Twin Disciplines: Mind Blast alone
-- has no Twin Disciplines, as it has a cast (talents_discipline.go). Not one critical, no web on the enemy.
local p=bare(60,{rich=true,talents=still,change=function(p) p.sp=400;p.power.shadow=50 end})
local log=play(p)
for _,name in ipairs({MB,SWD,SWP,DP}) do
 local list=only(log.landed,name);assert(#list>=3,name)
 for _,e in ipairs(list) do near(e.amount,hit(name,p),name) end
end
near(hit(MB,p),(485+5.2+.429*450)*1.21,"Mind Blast");near(hit(SWP,p),(127+.2*450)*1.21*1.05,"Shadow Word: Pain")
-- Without the form nor the talents, the spell as it is written.
local q=bare(60,{rich=true,talents=with(still,{darkness=false,shadowform=false,twinDisciplines=false}),change=function(p) p.sp=400 end})
near(only(play(q).landed,SWD)[1].amount,448+10+.429*400,"Shadow Word: Death")
''',
"critical strikes":r'''
-- In Shadowform a critical strike of the shadows is worth two hits, ticks included; one and a half without it (talents_shadow.go).
-- What the enemy suffers over time strikes critically like the rest.
local function ratio(name,talents)
 local how=function(crit) return {rich=true,crit=crit,talents=with(still,talents or {}),change=function(p) p.sp=400 end} end
 return only(play(bare(40,how(true))).landed,name)[1].amount/only(play(bare(40,how(nil))).landed,name)[1].amount
end
for _,name in ipairs({MB,MF,SWP,SWD,DP}) do near(ratio(name),2,name);near(ratio(name,{shadowform=false}),1.5,name.." without the form") end
''',
"what lasts":r'''
-- Shadow Word: Pain: eight ticks with its talent 2/2, one every three seconds. Devouring Plague: eight. Neither is cast again
-- before its last tick, and each tick reads the spell power of its instant: a trinket raises those that fall under it.
local p=bare(170,{rich=true,talents=still,gear={[13]=18820},change=function(p) p.sp=300 end})
local log=play(p)
local under=log.major[1].t;assert(log.major[1].name=="Talisman of Ephemeral Power")
for name,count in pairs({[SWP]=8,[DP]=8}) do
 local casts,ticks=only(log.cast,name),only(log.landed,name)
 for i,e in ipairs(casts) do
  local last=casts[i+1] and casts[i+1].t or 1e9
  local n=0
  for _,tick in ipairs(ticks) do if tick.t>e.t+1e-6 and tick.t<=last+1e-6 then
   n=n+1;near(tick.t,e.t+3*n,name.." tick "..n)
   local strong=false
   for _,m in ipairs(log.major) do strong=strong or m.name=="Talisman of Ephemeral Power" and tick.t>=m.t and tick.t<m.t+15 end
   near(tick.amount,hit(name,strong and setmetatable({sp=p.sp+175},{__index=p}) or p),name..(strong and " under the trinket" or ""))
  end end
  if casts[i+1] then assert(n==count and last>=e.t+3*count-1e-6,name..": "..n) end
 end
 assert(#casts>=5,#casts)
end
''',
"the pain of the others":r'''
-- Shadow Word: Pain on the first five enemies, one after the other, after Devouring Plague and before Mind Blast (defaults.siml,
-- multidot). Each has its own eight ticks and its own web, that only this spell weaves: 3 % for the fifteen seconds that follow.
local p=bare(60,{rich=true,talents={darkInspiration=false},target={count=8},change=function(p) p.sp=400 end})
local log=play(p)
local casts=only(log.cast,SWP)
assert(log.cast[2].name==SWP and log.cast[3].name==DP);for i=4,7 do assert(log.cast[i].name==SWP,log.cast[i].name) end
assert(log.cast[8].name==MB or log.cast[8].name==SWD,log.cast[8].name)
for i=1,5 do
 near(casts[i].t,({0,3,4.5,6,7.5})[i],"cast "..i)
 local wait=casts[i+5].t-casts[i].t;assert(wait>=24-1e-6 and wait<=28,"cast again after "..wait) -- once a Mind Flay is over
end
-- The third and the fifth enemy suffer at the same half seconds, together from the fourth tick on.
for k=0,5 do
 local at,have,want=7.5+3*k,{},{}
 for _,e in ipairs(only(log.landed,SWP)) do if math.abs(e.t-at)<1e-6 then have[#have+1]=e.amount end end
 for _,i in ipairs({3,5}) do if at>casts[i].t+1 then want[#want+1]=hit(SWP,p,at-casts[i].t<=15.01 and 1.03 or 1) end end
 table.sort(have);table.sort(want);assert(#have==#want,at..": "..#have)
 for i,amount in ipairs(want) do near(have[i],amount,"a tick at "..at) end
end
-- Two enemies: the second alone is added. One enemy, or while the others are away: nothing changes.
assert(#only(play(bare(23,{rich=true,target={count=2}})).cast,SWP)==2 and #only(play(bare(23,{rich=true})).cast,SWP)==1)
''',
"Shadow Weaving":r'''
-- Each shadow spell that lands weaves 3 % more, five times at most, from the hundredth of a second that follows. A tick weaves nothing
-- but reads the web. Fifteen seconds after the last spell it falls (talents_shadow.go).
local p=bare(100,{rich=true,talents={darkInspiration=false},target={pauseAt=30,pauseLen=30},change=function(p) p.sp=400 end})
local log=play(p)
local seen={}
for _,e in ipairs(log.landed) do if e.name~=MF then
 local n,last=0,-99
 for _,c in ipairs(log.cast) do if c.t<=e.t-.01+1e-9 and KEYS[c.name] then if c.t-last>15 then n=0 end;n=math.min(5,n+1);last=c.t end end
 if e.t-last>=15.01 then n=0 end
 near(e.amount,hit(e.name,p,1+.03*n),e.name.." under "..n);seen[n]=true
end end
for _,n in ipairs({0,2,3,4,5}) do assert(seen[n],n.." threads were never seen") end -- the first two spells land together
-- One point in three weaves one time in three.
local r=0;for seed=1,60 do local log=play(bare(20,{rich=true,talents={darkInspiration=false,shadowWeaving=1},change=function(p) p.sp=400 end}),seed);local e=only(log.landed,SWD)[1];r=r+(e.amount/hit(SWD,p)-1)/.03 end
assert(math.abs(r/60-1)<.45,r/60) -- three spells land before it, a third of a thread each
''',
"Dark Inspiration":r'''
-- Mind Blast, then the last tick of each Mind Flay: 15 % more Spirit for ten seconds. Spiritual Guidance 5/5 turns 8 % of the
-- Spirit into spell power, which shows it (talents_holy.go: a stat that depends on another moves with it).
local p=bare(60,{rich=true,talents={shadowWeaving=false,spiritualGuidance=5},change=function(p) p.sp=400+.08*250;p.spirit=250 end})
assert(math.abs(p.guidance-.08)<1e-9)
local log=play(p)
local more=.08*.15*250
near(only(log.landed,MB)[1].amount,hit(MB,p),"the first Mind Blast")
near(only(log.landed,SWD)[1].amount,hit(SWD,setmetatable({sp=p.sp+more},{__index=p})),"Shadow Word: Death, inspired")
-- The Priest does not add to the one that another gives him.
local q=bare(60,{rich=true,buffs={darkInspiration=true},talents={shadowWeaving=false,spiritualGuidance=5}})
near(only(play(q).landed,SWD)[1].amount,hit(SWD,q),"with the one of another Priest")
''',
"prices":r'''
-- Shadowform halves each shadow spell; Devouring Contagion 2/2 halves the plague again; Mental Agility 3/3 takes a tenth off the two
-- diseases (talents_shadow.go, talents_discipline.go).
local want={[MB]=175,[MF]=102.5,[SWP]=235,[SWD]=170,[DP]=246.25}
local function paid(talents) local seen={};for _,e in ipairs(play(bare(40,{rich=true,talents=talents})).cast) do if e.cost>0 then seen[e.name]=e.cost end end;return seen end
for name,cost in pairs(paid()) do near(cost,want[name],name) end
local cheap=paid({mentalAgility=3});near(cheap[SWP],211.5,SWP);near(cheap[DP],221.625,DP);near(cheap[MF],102.5,MF);near(cheap[SWD],170,SWD)
''',
"Inner Focus":r'''
-- Free, and 25 % more critical strikes for the Mind Flay that follows: with 80 % already, all its ticks are. The cooldown of three
-- minutes begins as the channel ends (spelldata/charges.go).
local free,normal,dates=0,0,{}
for seed=1,6 do
 local log=play(bare(420,{rich=true,crit=false,change=function(p) p.spellCrit=80 end}),seed)
 local ticks=only(log.landed,MF)
 for i,e in ipairs(log.cast) do if e.name==MF and e.t<415 then
  local all=true
  for _,tick in ipairs(ticks) do if tick.t>e.t+1e-6 and tick.t<=e.t+3+1e-6 then all=all and tick.critical end end
  if e.cost==0 then free=free+1;assert(all,"a tick that is not critical");dates[#dates+1]=e.t else normal=normal+(all and 0 or 1) end
 end end
end
assert(free>=12 and normal>50,free.." "..normal)
-- One that misses keeps it for the next spell: a free Mind Blast, and the Mind Flay that starts as it lands, a hundredth of a second
-- before the charge leaves.
local again=0
for seed=1,60 do
 local log=play(bare(20,{rich=true,miss=true,target={level=63},change=function(p) p.spellHit=0 end}),seed)
 for i,e in ipairs(log.cast) do if e.name==MF and e.cost==0 then
  local ticks=0;for _,tick in ipairs(only(log.landed,MF)) do if tick.t>e.t+1e-6 and tick.t<=e.t+1+1e-6 then ticks=ticks+1 end end
  local after,follows=log.cast[i+1],log.cast[i+2]
  if ticks==0 then again=again+1;assert(after.name==MB and after.cost==0 and follows.name==MF and follows.cost==0,after.name) else assert(after.cost>0,after.name) end
  break
 end end
end
assert(again>=3,again)
for i=2,#dates do if dates[i]>dates[i-1] then assert(dates[i]-dates[i-1]>=183-1e-6 and dates[i]-dates[i-1]<200,dates[i]-dates[i-1]) end end
''',
"Early Demise":r'''
-- 30 % more critical strikes for Shadow Word: Death under 20 % of health, that is over the last fifth of the fight.
local before,after,sure=0,0,0
for seed=1,8 do for _,e in ipairs(only(play(bare(200,{rich=true,crit=false,talents={earlyDemise=2},change=function(p) p.spellCrit=70 end}),seed).landed,SWD)) do
 if e.t>=160 then after=after+1;assert(e.critical,e.t) else before=before+1;sure=sure+(e.critical and 1 or 0) end
end end
assert(after>=8 and sure<before*.9 and sure>before*.5,sure.." of "..before)
''',
# ---- mana
"mana while casting":r'''
-- Spirit gives a quarter per second for the first fifty points and an eighth beyond; half of it goes on with Meditation 3/3. After
-- five seconds without paying it all comes back, up to the very instant of the next payment (core/mana.go, SpendCost).
local function between(p)
 local log=play(p);local list=log.spend
 return list,(50/4+(p.spirit-50)/8)
end
local p=bare(60,{talents={darkInspiration=false,innerFocus=false},change=function(p) p.mana=1e5;p.mp5=0;p.spirit=250 end})
local list,flow=between(p);local n=0
for i=3,#list do local a,b=list[i-1],list[i];if b.t<50 then
 local ticks=math.floor(b.t*10+1e-6)/10-math.floor(a.t*10+1e-6)/10
 near(b.left+b.amount-a.left,ticks*flow*.5,"mana between two payments",1e-4);n=n+1
end end
assert(n>=15,n)
-- Out of mana, with neither channel nor plague: whole rests between the spells.
local p=bare(300,{talents={darkInspiration=false,innerFocus=false,mindFlay=false,meditation=false},options={noPlague=true},change=function(p) p.mana=900;p.mp5=0;p.spirit=80 end})
local list,flow=between(p);local n=0
for i=3,#list do local a,b,c=list[i-2],list[i-1],list[i];if b.t-a.t>5.2 and c.t-b.t>5.2 then near(c.left+c.amount-b.left,(c.t-b.t-5)*flow,"mana of a rest",1e-6);n=n+1 end end
assert(n>=3,n)
''',
"the potion of mana":r'''
-- Major Mana Potion under a quarter of the bar against one enemy, under half of it against several (defaults.siml, Mana Potion).
for count,share in pairs({[1]=.25,[2]=.5,[5]=.5}) do
 local p=bare(400,{consumes={[13444]=true},target={count=count},change=function(p) p.mana=6000;p.mp5=0;p.spirit=60 end})
 local log=play(p)
 local drunk=only(log.major,"Major Mana Potion")[1];assert(drunk,"no potion against "..count)
 local had
 for _,e in ipairs(log.gain) do if e.amount>1000 then had=had or e.left-e.amount end end
 -- One spell takes the bar under its share, never two.
 assert(had<=6000*share+1e-6 and had>6000*share-250,count..": "..had)
end
''',
"Judgement of Wisdom":r'''
-- 59 mana, one time in two, for each spell that lands. A tick gives none.
local got,all=0,0
for seed=1,8 do
 local log=play(bare(180,{buffs={judgementOfWisdom=true},change=function(p) p.mana=1e5 end}),seed)
 for _,e in ipairs(log.cast) do if KEYS[e.name] and e.t<179.9 then all=all+1 end end
 for _,e in ipairs(log.gain) do near(e.amount,59,"mana");got=got+1 end
end
assert(math.abs(got/all-.5)<.05,got.." of "..all)
''',
# ---- misses, resistances
"misses":r'''
-- Shadow Focus 5/5 takes five points off the seventeen that a boss resists. Mind Flay and Shadow Word: Death land whole or not at all:
-- piercing serves their hit first, six points for one percent. A Mind Flay that misses costs its turn, not its three seconds
-- (spell_resistances.go).
local function missed(talents,pierce)
 local r=E.Run(bare(180,{rich=true,miss=true,target={level=63},talents=talents,change=function(p) p.spellHit=0;p.pierce=pierce end}),300,3).abilities
 local out={};for _,name in ipairs({MB,MF,SWP,SWD,DP}) do local a=r[name];out[name]=100*a.miss/a.casts end;return out
end
local a,b,c=missed({},0),missed({shadowFocus=false},0),missed({},72)
for name,v in pairs(a) do assert(math.abs(v-12)<2.4,name.." "..v);assert(math.abs(b[name]-17)<2.7,name.." "..b[name]) end
assert(c[MF]==0 and c[SWD]==0 and c[MB]>9 and c[SWP]>8 and c[DP]>8,c[MF].." "..c[SWD].." "..c[MB])
local log=play(bare(180,{rich=true,miss=true,target={level=63},change=function(p) p.spellHit=0 end}),2)
local quick=0
for i=2,#log.cast do local x,y=log.cast[i-1],log.cast[i];if x.name==MF and y.name~=MB and y.t-x.t<2 then quick=quick+1;near(y.t-x.t,1.5,"after a miss") end end
assert(quick>=1,quick)
''',
"piercing":r'''
-- What piercing takes back of the resistances raises every hit, and the ticks of Mind Flay and Devouring Plague. Those of Shadow
-- Word: Pain do not take it (EV-0142 of the reference).
local function first(pierce) local p=bare(60,{rich=true,talents=still,change=function(p) p.sp=400;p.pierce=pierce end});return play(p) end
local a,b=first(0),first(100)
for _,name in ipairs({MB,SWD,MF,DP}) do near(only(b.landed,name)[1].amount/only(a.landed,name)[1].amount,1+100/599,name) end
near(only(b.landed,SWP)[1].amount/only(a.landed,SWP)[1].amount,1,SWP)
''',
# ---- each people
"Dark Sacrifice":r'''
-- An Undead with 2000 mana or less gives his health for 320 mana, and a fifth of his Spirit, every three seconds for fifteen; once in
-- ten minutes (dark_sacrifice.go).
local p=bare(120,{race="Undead",change=function(p) p.mana=2600;p.mp5=0;p.spirit=100 end,talents={darkInspiration=false}})
local log=play(p)
local cast=only(log.cast,"Dark Sacrifice");assert(#cast==1 and cast[1].cost==0)
local left;for _,e in ipairs(log.spend) do if e.t<=cast[1].t+1e-9 then left=e.left end end;assert(left<=2000,left)
assert(#log.gain==5);for i,e in ipairs(log.gain) do near(e.t,cast[1].t+3*i,"date "..i);near(e.amount,320+20,"mana") end
assert(#only(play(bare(120,{race="Undead",rich=true})).cast,"Dark Sacrifice")==0)
''',
"Elune's Light, Eureka!":r'''
-- Both wait until the two diseases last ten seconds more, or eight for a Gnome (or until the plague cannot come back before eight).
local function first(race,name,options)
 local log=play(bare(60,{rich=true,race=race,options=options,talents={darkInspiration=false}}));local at
 for _,e in ipairs(log.major) do if e.name==name then at=at or e.t end end
 assert(at,name.." is never used");return at,log
end
for race,q in pairs({NightElf={"Elune's Light",10},Gnome={"Eureka!",8}}) do
 local at,log=first(race,q[1])
 local pain,plague=-99,-99
 for _,e in ipairs(log.cast) do if e.t<=at+1e-9 then if e.name==SWP then pain=e.t elseif e.name==DP then plague=e.t end end end
 assert(pain+24-at>=q[2] and (plague+24-at>=q[2]) and at>=1.5,race.." "..at)
 -- Who gives up the plague waits for the other disease alone.
 assert(first(race,q[1],{noPlague=true})<=1.5+1e-6)
end
-- Eureka!: the blows and the channel hurt 10 % more and cost 10 % less for eight seconds, not the two diseases (core/racials.go).
local at,log=first("Gnome","Eureka!")
local p=bare(60,{rich=true,race="Gnome",talents={darkInspiration=false}})
local seen={}
local function under(t) return t>at-1e-9 and t<at+8 end
local prices={[MB]=175,[MF]=102.5,[SWP]=235,[SWD]=170,[DP]=246.25}
for _,e in ipairs(log.cast) do if prices[e.name] and e.cost>0 then
 local less=under(e.t) and e.name~=SWP and e.name~=DP
 near(e.cost,prices[e.name]*(less and .9 or 1),e.name.." at "..e.t);if under(e.t) then seen[e.name]=true end
end end
local strong=0
for _,e in ipairs(log.landed) do if e.name==SWD or e.name==SWP then
 local n=0;for _,c in ipairs(log.cast) do if c.t<=e.t-.01+1e-9 and KEYS[c.name] then n=math.min(5,n+1) end end
 local more=e.name==SWD and under(e.t);near(e.amount,hit(e.name,p,(1+.03*n)*(more and 1.1 or 1)),e.name.." at "..e.t);strong=strong+(more and 1 or 0)
end end
assert(strong>=1)
''',
"Starshards":r'''
-- A Night Elf channels them when they beat Mind Flay by the second and Mind Blast is four seconds away: never with the talents and
-- the spell power of a Shadow Priest in a raid, but well without Darkness, the form and the rise of Mind Flay. Six ticks, one per
-- second, in the school of the Arcane: no web and no form for them (starshards.go, core/apl_values_spell.go).
assert(#only(play(bare(120,{race="NightElf",rich=true,crit=false,change=function(p) p.sp=400;p.spellCrit=15 end})).cast,SS)==0)
local p=bare(120,{race="NightElf",rich=true,crit=false,talents=with(still,{darkness=false,improvedMindFlay=false,shadowform=false}),change=function(p) p.sp=300;p.power.arcane=40;p.spellCrit=0 end})
local log=play(p)
local casts,ticks,blast=only(log.cast,SS),only(log.landed,SS),0
assert(#casts>=2,#casts)
for i,e in ipairs(casts) do
 for _,c in ipairs(log.cast) do if c.name==MB and c.t<=e.t then blast=c.t end end
 assert(blast+6-e.t>=4-1e-6 and e.cost==350,blast.." "..e.t)
 if casts[i-1] then assert(e.t-casts[i-1].t>=30-1e-6) end
end
for i,e in ipairs(ticks) do near(e.t,casts[math.ceil(i/6)].t+(i-1)%6+1,"date");near(e.amount,(300+.167*340)*1.05*(e.critical and 1.5 or 1),"a tick") end
''',
# ---- what a talent, an enchant or a set adds
"Power Infusion":r'''
-- 20 % more damage for fifteen seconds, for a fifth of the bare mana. In Shadowform too: it is a stance (core/shapeshift.go).
assert(#only(play(bare(60,{rich=true,talents={powerInfusion=1}})).major,"Power Infusion")==1)
local p=bare(60,{rich=true,talents=with(still,{powerInfusion=1,shadowform=false}),change=function(p) p.sp=400 end})
local log=play(p)
local major=only(log.major,"Power Infusion");assert(#major==1)
for _,e in ipairs(only(log.landed,MB)) do near(e.amount,hit(MB,p,(e.t>=major[1].t and e.t<major[1].t+15 and e.t>0 and 1.2 or 1)/1.1),"Mind Blast at "..e.t) end
local paid=false;for _,e in ipairs(log.spend) do paid=paid or math.abs(e.amount-275)<1e-6 end;assert(paid,"its price: 20 % of 1376")
''',
"Vampiric Embrace":r'''
-- Only for who asks: every thirty seconds, a turn and twenty mana. It hurts nobody, and weaves one more shadow (vampiric_embrace.go).
assert(#only(play(bare(100,{rich=true})).cast,VE)==0)
local log=play(bare(100,{rich=true,options={embrace=true}}))
local casts=only(log.cast,VE);assert(#casts==4,#casts)
for i,e in ipairs(casts) do near(e.cost,20,"price");if i>1 then assert(e.t-casts[i-1].t>=30-1e-6) end end
assert(#only(log.landed,VE)==0)
''',
"Revelation":r'''
-- The enchant, here at each blow instead of eight times in a hundred: the next Mind Blast or Shadow Word: Death is critical, or the
-- next tick of Mind Flay, which leaves the others as they are. A critical blow gives nothing (common/forever/enchants.go).
local rule=X.enchants[8217];assert(rule.chance==.08);rule.chance=1
local struck={}
for _,channel in ipairs({1,false}) do
 local log=play(bare(300,{rich=true,crit=false,gear={[16]=278229},ench={[16]=8217},talents={innerFocus=false,mindFlay=channel},change=function(p) p.spellCrit=0 end}))
 local on,since=false,0
 for _,e in ipairs(log.landed) do
  if e.name==SWP or e.name==DP then assert(not e.critical,e.name)
  elseif e.name==MB or e.name==SWD or e.name==MF then
   local now=on and e.t>=since+.01 -- it comes a hundredth of a second after the blow
   assert(e.critical==now,e.name.." at "..e.t)
   if now then struck[e.name]=(struck[e.name] or 0)+1;on=false elseif e.name~=MF then on,since=true,e.t end
  end
 end
end
rule.chance=.08
assert(struck[MB]>=5 and struck[SWD]>=2 and struck[MF]>=15)
''',
"sets":r'''
-- Raiments of Conviction, five pieces: Shadow Word: Death comes back three seconds sooner. Finery of Infinite Wisdom, three: 5 % on
-- Shadow Word: Pain (item_sets.go).
local function least(pieces)
 local list,d=only(play(bare(300,{rich=true,change=function(p) p.sets={[2105]=pieces} end})).cast,SWD),99
 for i=2,#list do d=math.min(d,list[i].t-list[i-1].t) end;return d
end
assert(least(4)>=18-1e-6 and least(5)>=15-1e-6 and least(5)<18,least(4).." "..least(5))
local function pain(pieces) local p=bare(60,{rich=true,talents=still,change=function(p) p.sp=400;p.sets={[508]=pieces} end});return only(play(p).landed,SWP)[1].amount end
near(pain(3)/pain(2),1.05,"Shadow Word: Pain")
''',
"the reach of an item":r'''
-- A Priest stays at twenty yards: a lighter that reaches fifteen stays in the bag. The boomerang takes half a second to throw, when
-- nothing else is cast (core/spell.go, InRange).
local log=play(bare(60,{rich=true,gear={[13]=13171}}));assert(#log.major==0,log.major[1] and log.major[1].name)
assert(S.mana==nil or DeltaSimClasses.active.combat.tell(13171):find("15",1,true))
local log=play(bare(60,{rich=true,gear={[13]=11905}}))
local thrown=only(log.major,"Linken's Boomerang");assert(#thrown==1)
local before,after;for _,e in ipairs(log.cast) do if e.name~="Linken's Boomerang" then if e.t<=thrown[1].t+1e-9 then before=e elseif not after then after=e end end end
near(after.t-(after.name==MB and 1.5 or 0)-thrown[1].t,.5,after.name.." after the throw",1e-4)
''',
"bombs":r'''
-- Shadowform is a stance, in which a hand still throws a bomb (core/shapeshift.go).
for id,name in pairs({[18641]="Dense Dynamite",[10646]="Goblin Sapper Charge"}) do
 local p=bare(60,{rich=true,consumes={[id]=true}});assert(p.bomb and #p.warnings==0,p.warnings[1])
 assert(play(p).r.abilities[name].casts==1,name)
end
''',
"the full raid":r'''
-- The button puts on the drinks and the oil of the page of WoWSims; nothing without it.
local b=M.preset(shadow,false,"Human");M.prepareRaid(b,true)
for _,id in ipairs({13512,13935,12662,8423,9264,13454,250341,250337,250335,13444,250937}) do assert(b.consumes[id],id) end
assert(b.buffs.moonkinAura and b.buffs.judgementOfWisdom and not b.buffs.manaTideTotems and not b.buffs.darkInspiration and b.stones[16]==20750 and b.autoRaid)
local p=M.build(b,{duration=30,durationVariation=0});assert(#p.warnings==0 and p.potion==13444 and p.rune==12662 and p.drink==250937,p.warnings[1])
M.prepareRaid(b,false);assert(not next(b.consumes) and not next(b.stones) and b.buffs.prayerOfSpirit and b.buffs.powerWordFortitude and not b.buffs.moonkinAura)
''',
"habits":r'''
-- Each habit that a player gives up takes its spell away, and nothing else plays it.
for flag,name in pairs({noDeath=SWD,noPlague=DP,noFocus="Inner Focus"}) do
 local b=M.preset(shadow,true,"Human");local a=E.Run(M.build(b,{duration=300,durationVariation=0}),8,1).abilities[name]
 b.options[flag]=true;local z=E.Run(M.build(b,{duration=300,durationVariation=0}),8,1).abilities[name]
 assert(a and a.casts>0,flag..": "..name.." is never cast");assert(not z or z.casts==0,flag)
end
-- The abilities of an empty talent tree do not stop the fight: what is left is played.
local r=E.Run(bare(60,{rich=true,talents={mindFlay=false,innerFocus=false,shadowform=false,vampiricEmbrace=false}}),4,1);assert(r.abilities[MB].casts>0 and not (r.abilities[MF] and r.abilities[MF].casts>0))
''',
}
def rules():
    vm=fights()
    for name,code in RULES.items():
        vm.execute(code,name=name)
    print("Rules:",len(RULES),"of them, one fight each, event by event: "+", ".join(RULES)+" OK")

def gaps():
    """Each talent and each habit alone, as the reference plays its page with that change: the numbers of a thousand fights, less
    than 1 % apart, and a change that counts goes the same way in both."""
    vm=casters.load("PRIEST");g=vm.globals();worst=0;n=0
    for kind in ("talents","habits"):
        base=None
        for x in casters.cases("PRIEST",kind):
            r=g.DeltaSimEngine.Run(casters.profile(vm,"PRIEST",x),1000,luck("PRIEST",x["Name"],x["Duration"],x["State"]));e=100*(r.dps/x["DPS"]-1)
            base=base or (r.dps,x["DPS"]);mine,theirs=r.dps-base[0],x["DPS"]-base[1]
            print("%-19s %7.1f vs %7.1f %+5.2f%%   change %+7.1f vs %+7.1f"%(x["GearName"],r.dps,x["DPS"],e,mine,theirs))
            assert abs(e)<1 and (abs(theirs)<5 or mine*theirs>0),x["GearName"]
            worst=max(worst,abs(e));n+=1
    print("Talents and habits:",n,"rows as in WoWSims, %.2f%% apart at most OK"%worst)
# ---- the numbers of PriestCombat.lua, written by hand, against the spell rows of the pinned revision
FOREVER=Path(".ref/forever")
SCHOOLS=dict(holy=2,fire=4,nature=8,frost=16,shadow=32,arcane=64)
OPS=dict(DAMAGE="direct",DOT="direct",RESIST_MISS_CHANCE="hit",CRIT_DAMAGE_BONUS="bonus",COOLDOWN="cd",COST="cost",CASTING_TIME="cast",CRITICAL_CHANCE="crit")
def numbers():
    """Damage, prices, clocks, talents, auras, sets: each number is the one of its row, each talent touches the spells that its row
    names. The trinkets and the enchants that every caster shares are in tests/mage.py."""
    if not (FOREVER/"sim/core/spelldata/spells_auto_gen.go").exists():print("Numbers: no .ref/forever here, nothing compared");return
    from mage import Rows,lua
    R=Rows();vm=fights();X=vm.globals().DeltaSimCasters;C=X["class"];seen=0;wrong=[]
    def same(what,have,want):
        nonlocal seen;seen+=1
        if abs((have or 0)-(want or 0))>2e-5*max(1,abs(want or 0)):wrong.append((what,have,want))
    def among(what,v,values):
        nonlocal seen;seen+=1;values=list(values)
        if not any(abs(abs(v)-abs(w))<.006 for w in values):wrong.append((what,v,values[:6]))
    spells=lua(C.spells)
    for key,s in spells.items():
        i=s["id"];price=(re.search(r"Powers: \[\]Power\{\{(.*?)\}",R.rows[i]) or ["",""])[1]
        for e in R.effects(i):
            kind,aura=R.kind(e)
            if kind=="SCHOOL_DAMAGE":
                for field,want in dict(base=R.base(e),gain=R.gain(e),spread=R.number(e,"Variance"),coef=R.number(e,"SPCoef")).items():same((key,field),s.get(field),want)
            elif aura in ("PERIODIC_DAMAGE","PERIODIC_LEECH"):
                period=R.number(e,"PeriodMs")/1000;d=s.get("dot",{})
                for field,want in dict(tick=R.base(e)+R.gain(e),coef=R.number(e,"SPCoef"),period=period,count=round(R.of(i,"DurationMs")/1000/period)).items():same((key,"dot",field),d.get(field),want)
        same((key,"cost"),s.get("cost"),R.number(price,"Cost"));same((key,"cast"),s.get("cast"),max(0,R.of(i,"CastTimeMs"))/1000)
        same((key,"cd"),s.get("cd"),R.of(i,"CooldownMs","CategoryCooldownMs")/1000);same((key,"gcd"),s.get("gcd"),R.of(i,"GCDMs")/1000)
        if "dur" in s:same((key,"dur"),s["dur"],R.of(i,"DurationMs")/1000)
        assert "school" in s and (key=="innerFocus" or R.number(R.head(i),"School")==SCHOOLS[s["school"]]),key
    # ---- talents: the points of each rank, then the spells that each effect names, by its mask or by its school
    have=lua(C.talents);mine={(k,f,t) for k,s in spells.items() for f,ts in s.get("talents",{}).items() for t in ts};reach=set()
    for t in (t for tree in json.loads((FOREVER/"ui/sim/talents/trees/priest.json").read_text(encoding="utf-8")) for t in tree["talents"]):
        i,key=t["spellId"],t["fieldName"];curve=R.curves.get(i,[])
        for n,values in enumerate(have.get(key,[])):
            for r,v in enumerate(values):among((key,n+1,r+1),v,[curve[n][r]] if n<len(curve) else R.points(i))
        for e in R.effects(i):
            aura,(family,bits)=R.kind(e)[1] or "",R.mask(e);misc=int(R.number(e,"Misc"))
            field=OPS.get(R.ops.get(misc)) if aura in ("ADD_PCT_MODIFIER","ADD_FLAT_MODIFIER") else dict(MOD_DAMAGE_PERCENT_DONE="direct",MOD_POWER_COST_SCHOOL_PCT="cost").get(aura)
            for name,s in spells.items():
                f,b=R.mask(R.head(s["id"]))
                hit=misc&SCHOOLS[s["school"]] if aura.startswith("MOD_") else f==family and any(b.get(w,0)&v for w,v in bits.items())
                if field and hit:reach.add((name,field,key))
    assert not mine-reach,mine-reach
    # What the rows name beside: buffs that the engine wears for a time, the shots of a wand, spells that cost nothing or hurt nobody.
    idle={"darkSacrifice","innerFocus"}
    beside={q for q in reach-mine if q[2] not in ("innerFocus","powerInfusion","wandSpecialization") and q[0] not in idle and not (q[0]=="vampiricEmbrace" and q[1] in ("direct","bonus"))}
    assert not beside,beside
    # ---- auras and sets
    for key,a in lua(C.auras).items():
        i=a["id"]
        for field,want in dict(dur=R.of(i,"DurationMs")/1000,stacks=R.of(i,"MaxStack"),cd=R.of(i,"CooldownMs","CategoryCooldownMs")/1000).items():
            if field in a:same((key,field),a[field],want)
        if "share" in a:same((key,"share"),a["share"],R.number(re.search(r"Powers: \[\]Power\{\{(.*?)\}",R.rows[i])[1],"CostPct"))
        for v in a.get("e",[])+a.get("mana",[]):among((key,"points"),v,R.points(i))
    sets=json.loads((FOREVER/"assets/database/tooltips.json").read_text(encoding="utf-8"))["sets"];mineToo={344,389,390,549,1675,2072,2073,2074,2075,2104,2105}
    def bonus(i,step):return [spell for n,spell in sets[str(i)]["b"] if n==step]
    for i in mineToo:
        for step,stats in lua(X.sets[i]).items() if isinstance(lua(X.sets[i]),dict) else enumerate(lua(X.sets[i]),1):
            for word,v in stats.items():among((i,step,word),v,(p for spell in bonus(i,step) for p in R.points(spell)))
    among((2105,"undead"),X.against[2105][4].stats.sp,(p for spell in bonus(2105,4) for p in R.points(spell)));assert X.against[2105][4].mob==8
    for a in lua(C.sets).values():
        assert a["spell"] in bonus(a["id"],a["pieces"]),a;among((a["id"],"points"),a["e"][0],R.points(a["spell"]))
    for i,step in ((525,8),(1675,4)):
        e=lua(X.bonuses[i][step]);assert e["id"] in bonus(i,step),e;same((i,"chance"),e["chance"],R.of(e["id"],"ProcChance")/100)
        for v in list((e.get("stats") or {}).values())+(e.get("mana") or []):among((i,"amount"),v,R.points(e["spell"]))
        if "dur" in e:same((i,"dur"),e["dur"],R.of(e["spell"],"DurationMs")/1000)
    # ---- Shadowform, the form 28, is a stance: what names no form leaves in it, a bomb and Power Infusion too (core/shapeshift.go)
    assert int(re.search(r"stanceForms uint64 = (0x[0-9a-f]+)",(FOREVER/"sim/core/dbcenums/forms_auto_gen.go").read_text(encoding="utf-8"))[1],16)>>27&1
    assert not wrong,wrong
    print("Numbers:",seen,"numbers of PriestCombat.lua as in the spell rows of WoWSims,",len(mine),"links between a talent and a spell OK")

# ---- the pages at level 60
PAGES='''
local token,role,level="PRIEST","shadow",60
start();R=S.roles;W,B,P=S.workshop,S.bench,S.planner
-- The client knows one of the names: it comes before that of Texts.lua.
C_Spell=C_Spell or {};local ask=C_Spell.GetSpellName
C_Spell.GetSpellName=function(id) return id==18807 and "Fouet mental du client" or ask and ask(id) or nil end
S.state.talentString=learn(role,60);dress(60);reread();open()
assert(S.engine=="caster" and S.mana==S.class.combat and S.mana.caster and S.unit=="DPS" and not S.ep and not S.facts.available() and R.now.key==role,tostring(S.engine))
S.context.write(DeltaSimDB,"dungeon");S.changed();DeltaSimDB.iterations=100
-- What a sentence must never say to somebody who fights with spells, whatever the page.
local never={"dans le dos","de dos","coups blancs","coups automatiques","main droite et","poison","Voleur","Chasseur","Paladin","Mage ","familier","Sceau","Débiter","Embuscade","combo","Attaque pernicieuse",
 "Cri de guerre","Force de la terre","Grâce aérienne","Marque de mort","à la mêlée","brûlure","%%[sd]","%f[%a]nil%f[%A]","%f[%a]nan%f[%A]"}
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
says("fight","Fouet mental du client","Attaque mentale","Mot de l’ombre : Douleur","Mot de l’ombre : Mort","Peste dévorante","10 Puissance des sorts","que tu attaques à distance")
-- Each source has the icon of its spell.
for _,row in ipairs({"Mind Blast","Mind Flay","Shadow Word: Pain","Shadow Word: Death","Devouring Plague","Starshards","Inner Focus","Dark Sacrifice","Vampiric Embrace","Power Infusion"}) do assert(S.mana.icon(row,S.sheet),row) end
S.context.write(DeltaSimDB,"solo");S.changed();screen("solo fight");S.context.write(DeltaSimDB,"dungeon");S.changed()
-- The five rooms of the workshop.
for _,q in ipairs({{"pieces",16},{"talents"},{"prep"},{"target"},{"sets"}}) do E.lab(q[1],q[2]);screen(q[1]) end
for _,aspect in ipairs({"enchant","stone"}) do E.lab("pieces",16);W.rooms.pieces.pick(16,aspect);screen(aspect) end
says("stone","dégâts des sorts","mana / 5 s");assert(not seen.stone:find("dégâts de l’arme",1,true))
E.lab("prep");for _,part in ipairs({"group","drink","enemy"}) do W.rooms.prep.part=part;screen("prep "..part) end
says("prep group","Infusion de puissance","Jugement de sagesse","Aura de sélénien");says("prep drink","dégâts d’Ombre");says("prep enemy","Malédiction des éléments")
for _,word in ipairs({"dégâts de Feu","dégâts de Givre","dégâts des Arcanes","Dense Dynamite"}) do assert(not seen["prep drink"]:find(word,1,true),word.." for a Shadow Priest") end
E.lab("target");says("target","Ratés des sorts","Critique des sorts","Fouet mental","Entier","Coupé à 2","Mot de l’ombre : Mort","Peste dévorante","Focalisation améliorée","Étreinte vampirique")
W.rooms.target.more=true;screen("several enemies");W.rooms.target.more=nil;says("several enemies","Tu poses Mot de l’ombre : Douleur sur cinq au plus, tes autres sorts n’en frappent qu’une")
-- What the talent gives is taken off the spells that miss.
local miss=S.mana.caps(S.profile())[1][2];local bare=S.profile();bare.talents={};assert(math.abs(S.mana.caps(bare)[1][2]-miss-5)<1e-9 or miss==0,miss)
-- Each habit can be changed and comes back.
local list=S.mana.habits(S.sheet,function(key,negative) return {key=key,negative=negative} end,function(key,values) return {key=key,values=values} end)
assert(#list==5,#list)
for _,o in ipairs(list) do
 assert(S.texts["play."..o.key] and S.texts["play."..o.key.."Tip"],o.key)
 W.change(function(b) b.options[o.key]=o.values and 2 or true end);assert(S.sheet.options[o.key]);screen("habit "..o.key);W.reset()
end
-- The searches: talents, habits, the best outfit of the bags, what another place gives. One that helps the group stays as it is.
E.lab("talents");W.rooms.talents.show("best");S.search.start("talents");screen("best talents");assert(S.search.found("talents"),"no answer about talents")
W.rooms.talents.show("models");screen("known builds");says("known builds","Ombre");W.rooms.talents.show("races");screen("races");W.rooms.talents.show("trees")
W.change(function(b) b.options.embrace=true end)
E.lab("target");W.rooms.target.tune=true;S.search.start("habits");screen("best habits");assert(S.search.found("habits"),"no answer about habits")
for _,a in ipairs(S.search.found("habits")) do for _,h in ipairs(a.habits or {}) do assert(h.name~="Étreinte vampirique","the search took the healing of the group away") end end
W.rooms.target.tune=nil;W.reset()
E.lab("sets");W.rooms.sets.view="best";P.run();screen("best outfit");assert(#S.outfit.results>0)
W.rooms.sets.view="list";W.rooms.sets.models=true;screen("models")
E.navigate(2);G.ask();local n=0;while G.awake and n<60000 do advance();n=n+1 end;screen("places");assert(G.ready and #G.places>4,#G.places);says("places","DPS")
for i=1,4 do E.navigate(4);E.settings=i;screen("settings "..i) end
-- A real fight beside the simulation.
S.state.reviews={{at=1,dps=500,total=500*94,duration=94,label="Un boss",casts={[18807]=20,[10947]=12},spells={[18807]=300*94,[10947]=200*94}}};S.review.choose(1);E.navigate(3);E.real=true;S.review.compare();mockDrain(400000);screen("real fight");E.real=nil
-- A summoner that nobody measured stays open, what serves other spells is said to change nothing, and the effect of a trinket is told in words.
local M=DeltaSimProfiles
assert(M.partialItem(14023) and not M.partialItem(18820) and not M.partialItem(18608) and not M.partialItem(272812) and M.partialItem(940))
assert(S.mana.tell(18820)=="+175 dégâts des sorts, 15 s toutes les 90 s",S.mana.tell(18820))
assert(S.mana.tell(13171):find("à 15 mètres au plus : le combat simulé commence à 20 mètres",1,true),S.mana.tell(13171))
-- Every command of the chat.
for _,c in ipairs({"","sacs","banque","butin","objectifs","combat","bilan","atelier","talents","preparation","boss","tenue","favoris","enchants","contexte solo","contexte donjon","contexte","verdict 17068","verdict 1","oublis","quetes",
 "role","role auto","points","stats","dps","favori 17068","run","debug","aide","reset"}) do
 printed={};SlashCmdList.DELTASIM(c);mockDrain(100000)
 for _,line in ipairs(printed) do for _,word in ipairs(never) do assert(not line:find(word),c..": "..line) end end
end
-- The one who smites keeps his points, and their statistics beside: no fight, no DPS on any page. Those who heal have their own side (tests/heals.py).
for _,name in ipairs({"smite"}) do
 R.choose(name);mockDrain(100000);assert(R.now.key==name and not S.engine and not S.mana and S.ep and S.unit=="pts" and not R.fights(),name)
 for page=1,5 do E.navigate(page);S.Draw();mockDrain(60000);S.Draw();for _,c in ipairs(S.layout()) do assert(not (c.text and tostring(c.text):find("DPS",1,true)),name.." page "..page..": "..tostring(c.text)) end end
 R.method(true);mockDrain(60000);assert(not S.ep and not S.engine and S.facts.available() and S.unit=="",name);R.method(nil)
end
for _,name in ipairs({"disc","holy"}) do R.choose(name);mockDrain(100000);assert(R.now.key==name and S.engine=="caster" and S.mana.heals and not S.ep and S.unit=="HPS" and R.fights(),name) end
R.choose("shadow");mockDrain(100000);assert(S.engine=="caster" and S.unit=="DPS" and not S.mana.heals)
mockEvent("PLAYER_LOGOUT")
'''
def pages():
    '''Everything a level 60 Shadow Priest opens: names of spells, statistics of a caster, his habits, the searches. The role without fights.'''
    import classes
    vm=classes.session("PRIEST",60)
    vm.execute(PAGES,name="pages shadow")
    # The sheet comes back at the next login, with the fights.
    again=classes.session("PRIEST",60,vm.eval("serialize(DeltaSimDB)"))
    again.execute('start();assert(S.engine=="caster" and S.roles.now.key=="shadow" and S.sheet and not S.sheet.fallback)')
    print("Pages of a level 60 Shadow Priest: five pages, five rooms, every habit, the searches, a real fight, a role without fights, two who heal, the next login OK")
def arrival():
    '''From 59 to 60: statistics and the fights to come, then fights with the whole sheet, for who heals too.'''
    import classes
    vm=classes.session("PRIEST",59)
    vm.execute('''
local token,level="PRIEST",59
start();S.state.talentString=learn("shadow",59);dress(59);reread();open()
assert(not S.engine and not S.mana and S.facts.available() and S.unit=="" and S.roles.fights())
-- What a piece will be worth at level 60, with the talents of the destination: a number and its margin.
DeltaSimDB.duration,DeltaSimDB.durationVariation=15,0
local way;for _,b in ipairs(H.builds()) do if b.role=="shadow" and not way then way=b end end
H.choose(way);settle();assert(H.applies() and H.now and H.now.ref and not H.now.ref.error and H.now.ref.sp,tostring(H.lastError))
local later=0;for _,item in ipairs(S.loot.bags) do local v=S.verdict.current(item);assert(v.method=="facts" and not v.delta);if v.ahead then later=later+1;assert(v.ahead.row.unit=="DPS" and v.ahead.row.margin) end end
assert(later>0,"no answer for level 60");H.choose(nil)
levelUp(60);settle();S.state.talentString=learn("shadow",60);reread()
assert(S.engine=="caster" and S.mana and S.unit=="DPS" and S.sheet.engine=="caster" and not S.facts.available(),tostring(S.engine))
S.simulate(false,true,true);mockDrain(200000);assert(S.results and S.results.dps>50)
''',name="arrival")
    vm=classes.session("PRIEST",59)
    vm.execute('start();S.state.talentString=learn("holy",59);dress(59);reread();levelUp(60);settle();S.state.talentString=learn("holy",60);reread();assert(S.roles.now.key=="holy" and S.engine=="caster" and S.mana.heals and not S.ep and S.unit=="HPS");S.simulate(false,true,true);mockDrain(200000);assert(S.results and S.results.dps>50 and S.results.beside.spell)',name="arrival of a healer")
    print("From level 59 to 60: answers for later, then the fights begin, for who hurts and for who heals OK")

if __name__=="__main__":
    if sys.argv[1:2]==["edits"]:print(edits(sys.argv[2]));sys.exit()
    import parallel
    wanted=[a for a in sys.argv[1:] if not a.startswith("-") and not a.endswith(".zip")]
    parallel.run("priest",[(name,()) for name in ("pages","rules","gaps","statistics","numbers","arrival") if not wanted or name in wanted])
    print("Priest OK")
