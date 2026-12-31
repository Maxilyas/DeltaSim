"""The healers: what each heal gives and costs, how they count their mana, and what the player reads.

    python tests/heals.py                  everything
    python tests/heals.py rules mana       only these parts

The Priest is here, and what every healer shares; tests/paladin_holy.py has the Paladin's own. A rule is read on a fight whose heals always give their mean, as in tests/priest.py, by a Priest who wears nothing. Its number is the one of
the spell row, or of the Go code of the pinned revision, whose file is named beside it. How close whole fights are to those of WoWSims, and
what a talent or a piece brings beside what it brings there, is measured by tests/heal_check.py."""
import json,re,sys
from pathlib import Path
import modules
FOREVER=Path(".ref/forever")
SCHOOLS,FAMILY=dict(holy=2,nature=8,frost=16),6
FIGHT=r'''
E,M,X,S=DeltaSimEngine,DeltaSimProfiles,DeltaSimCasters,DeltaSim
C,D=X.class,DeltaSimClasses.active.combat
for i,b in ipairs(DeltaSimClasses.active.builds) do _G[b.role]=_G[b.role] or i end -- his known builds by the name of their role
healer=disc or holy or restoration
-- Somebody without a single piece, alone, whose heals always give their mean. crit: "never" unless asked. power: his healing power.
function bare(seconds,how)
 how=how or {}
 for _,row in pairs(C.heals) do row.spread=0 end
 local b=M.preset(healer,false,how.race or "Human");b.loose=true
 b.talents=how.talents or {};b.gear,b.ench,b.suffix,b.stones=how.gear or {},how.ench or {},{},{};b.buffs={};b.consumes={}
 b.options=how.options or {}
 local p=M.build(b,{duration=seconds,durationVariation=0,target=M.copy(M.target)})
 assert(not p.error,p.error);p.durationVariation=0 -- one length for all, to read each instant
 p.spellCrit=how.crit and 1000 or -1000
 if how.power then p.sp=how.power end
 if how.rich then p.mana=1e7 end
 if how.change then how.change(p) end
 return p
end
-- One fight, event by event. "list" makes him cast these heals in turn instead of his own choice, as soon as each one can go.
function play(p,seed)
 local log={cast={},landed={},gain={},major={}}
 E.trace={cast=function(t,name,cost) log.cast[#log.cast+1]={t=t,name=name,cost=cost} end,
  landed=function(t,name,amount,critical) log.landed[#log.landed+1]={t=t,name=name,amount=amount,critical=critical} end,
  major=function(t,name) log.major[#log.major+1]={t=t,name=name} end,
  gain=function(t,amount) log.gain[#log.gain+1]={t=t,amount=amount} end}
 local ok,r=pcall(E.Run,p,1,seed or 1)
 E.trace=nil;assert(ok,r)
 log.r=r;return log
end
-- The only heals that he knows: the others take a minute to cast and give nothing.
local plans=D.healer.plan
function knows(names)
 D.healer.plan=names and function(options,p,k,springs)
  local kept={}
  for _,one in ipairs(options) do for _,name in ipairs(names) do if one.spell.name==name then kept[#kept+1]=one end end end
  -- One that comes back needs one that fills: a heal that gives nothing.
  local filler;for _,one in ipairs(kept) do filler=filler or not one.back end
  if not filler then for _,one in ipairs(options) do if one.spell.name=="Greater Heal" then one.heal=1e-3;kept[#kept+1]=one end end end
  return plans(kept,p,k,springs)
 end or plans
end
function only(list,name) local out={};for _,e in ipairs(list) do if e.name==name then out[#out+1]=e end end;return out end
function near(a,b,what,slack) assert(a and b and math.abs(a-b)<=(slack or 1e-6)*math.max(1,math.abs(b)),string.format("%s: %s instead of %s",what,tostring(a),tostring(b))) end
GH,FH,PH,RN,PM,PE,PW="Greater Heal","Flash Heal","Prayer of Healing","Renew","Prayer of Mending","Penance","Power Word: Shield"
'''
RULES={
"the heals":r'''
-- Points at level 60 and the share of his healing power. Nothing misses, whatever the enemy: nobody is asked.
for name,want in pairs({[GH]=1797+.857*300,[FH]=841.8+.429*300,[PH]=583+.286*300}) do
 knows({name});local log=play(bare(30,{rich=true,power=300,options={group=name==PH and 5 or nil}}))
 local list=only(log.landed,name);assert(#list>=9,name);for _,e in ipairs(list) do near(e.amount,want,name) end
end
-- A critical heal gives half as much again (sim/core/spell_outcome.go, OutcomeHealingCrit).
knows({GH});for _,e in ipairs(only(play(bare(30,{rich=true,power=300,crit=true})).landed,GH)) do near(e.amount,1.5*(1797+.857*300),"a critical heal") end
-- Prayer of Healing heals the five of his group; he leaves it aside for one person.
knows({PH});local log=play(bare(30,{rich=true,options={group=5}}));near(#only(log.landed,PH),5*#only(log.cast,PH),"five people",.1)
''',
"clocks and prices":r'''
-- Greater Heal takes three seconds, two and a half with Divine Fury; Flash Heal a second and a half. Improved Healing takes 15 % off.
knows({GH})
local log=play(bare(30,{rich=true}));near(log.cast[3].t-log.cast[2].t,3,"Greater Heal");near(log.cast[2].cost,655,"its price")
log=play(bare(30,{rich=true,talents={divineFury=5,improvedHealing=3}}));near(log.cast[3].t-log.cast[2].t,2.5,"Divine Fury");near(log.cast[2].cost,.85*655,"Improved Healing",1e-3)
knows({FH});log=play(bare(30,{rich=true}));near(log.cast[3].t-log.cast[2].t,1.5,"Flash Heal");near(log.cast[2].cost,380,"its price")
-- The books: a rank more, for more mana.
knows({GH});log=play(bare(30,{rich=true,options={bookGreaterHeal=true}}));near(log.cast[2].cost,710,"the book");near(log.landed[1].amount,1960,"its points")
''',
"Renew":r'''
-- Five ticks of 134 and a fifth of his power, three seconds apart, more with Improved Renew and Spiritual Healing (renew.go).
knows({RN});local log=play(bare(16,{rich=true,power=300}))
local r=log.r.abilities[RN];near(r.ticks,5,"five ticks");near(r.dps*16,5*(134+60),"its ticks")
assert(#only(log.cast,RN)==1+0 or #only(log.cast,RN)==2)
r=play(bare(15.5,{rich=true,power=300,talents={improvedRenew=3,spiritualHealing=3}})).r.abilities[RN];near(r.dps*15.5,5*194*1.15*1.1,"what two talents add")
-- In a group, a healer who is short of mana casts the seventh rank, for two thirds of the price, and never on somebody who already has one.
log=play(bare(60,{power=300,options={group=5}}));local dear,cheap=0,0
for _,e in ipairs(only(log.cast,RN)) do if e.cost==365 then dear=dear+1 else near(e.cost,250,"the seventh rank");cheap=cheap+1 end end
assert(cheap>dear and dear+cheap<=5*5,dear.." "..cheap)
-- One on each of the five.
log=play(bare(16,{rich=true,options={group=5}}));near(#only(log.cast,RN),5+1,"five people",.2)
''',
"Prayer of Mending":r'''
-- It heals the one who takes a blow, and jumps to the next: five times in a group, once for one person (prayer_of_mending.go).
knows({PM});local T={prayerOfMending=1}
local one,five=play(bare(25,{rich=true,talents=T,power=300})),play(bare(25,{rich=true,talents=T,power=300,options={group=5}}))
local a,b=only(one.landed,PM),only(five.landed,PM)
near(a[1].amount,413+.429*300,"a jump");near(a[1].t,.87,"the first one");near(b[2].t-b[1].t,1.55,"from one to the next")
assert(#a==#only(one.cast,PM) and #b>=2*#a,#a.." "..#b);near(one.cast[1].cost,390,"its price")
local casts=only(five.cast,PM);local gap=casts[2].t-casts[1].t;assert(gap>=10 and gap<13,gap)
''',
"Penance":r'''
-- Three bolts, the first at once, over two seconds; twelve seconds of cooldown (penance.go).
knows({PE});local log=play(bare(20,{rich=true,talents={penance=1},power=300}))
local bolts=only(log.landed,PE);near(bolts[1].amount,850+.19*300,"a bolt");near(bolts[2].t-bolts[1].t,1,"a second apart");near(bolts[3].t-bolts[1].t,2,"over two seconds")
local casts=only(log.cast,PE);local gap=casts[2].t-casts[1].t;assert(gap>=12-1e-6 and gap<15,gap)
''',
"Power Word: Shield and Weakened Soul":r'''
-- It takes 928 and a tenth of his power, never critically, and nothing but its own talent raises it (power_word_shield.go).
knows({PW});local r=play(bare(14,{rich=true,power=300,crit=true})).r.abilities[PW]
near(r.hits,1,"one shield in fifteen seconds");near(r.dps*14,958,"what it takes")
r=play(bare(14,{rich=true,power=300,talents={improvedPowerWordShield=3,spiritualHealing=3}})).r.abilities[PW];near(r.dps*14,958*1.2,"its talent")
-- Weakened Soul: fifteen seconds before the next one on the same person. In a group, the others can have one after four seconds.
near(only(play(bare(40,{rich=true})).cast,PW)[2].t,15,"Weakened Soul",.12)
near(only(play(bare(40,{rich=true,options={group=5}})).cast,PW)[2].t,4,"its cooldown",.3)
-- Renewed Hope: ten points of critical strike on who has it, and a second less for each heal (renewed_hope.go).
knows({PW,FH});local log=play(bare(40,{rich=true,talents={renewedHope=5}}));local shields=only(log.cast,PW)
assert(shields[2].t<11,shields[2].t)
''',
"Divine Aegis":r'''
-- A critical heal leaves a shield of 15 %, no more than twenty points per level.
knows({FH});local log=play(bare(30,{rich=true,crit=true,talents={divineAegis=3}}));local sum,n=0,0
for _,e in ipairs(only(log.landed,FH)) do sum=sum+e.amount;n=n+1 end
near(log.r.abilities["Divine Aegis"].dps*30,.15*sum,"15 %")
log=play(bare(30,{rich=true,crit=true,power=20000,talents={divineAegis=3}}));near(log.r.abilities["Divine Aegis"].dps*30,#only(log.landed,FH)*1200,"its limit")
''',
"Inner Focus":r'''
-- The next heal is free and critical 25 % more often; its cooldown starts once it is spent.
knows({GH});local log=play(bare(20,{rich=true,talents={innerFocus=1}}));local casts=only(log.cast,GH)
local free=0;for _,e in ipairs(casts) do if e.cost==0 then free=free+1 end end;assert(free==1,free)
assert(#only(log.cast,"Inner Focus")==1)
''',
"Litany of Light and Holy Binding":r'''
-- A heal that is not the one before gives back a tenth of its price (litany_of_light). Holy Binding: half of a Flash Heal for himself, when he is one of those he heals.
knows({RN,FH});local log=play(bare(40,{rich=true,power=800,talents={litanyOfLight=2}}));local back={}
for _,e in ipairs(log.gain) do back[e.amount]=(back[e.amount] or 0)+1 end;assert((back[38] or 0)>=2 and (back[36.5] or 0)>=1,#log.gain)
knows({FH});local r=play(bare(20,{rich=true,talents={holyBinding=1}})).r.abilities["Holy Binding"];assert(not r or r.dps==0)
r=play(bare(20,{rich=true,talents={holyBinding=1},options={group=5}})).r.abilities;near(r["Holy Binding"].dps,.5*r[FH].dps,"half of it")
''',
"Spirit":r'''
-- Spiritual Guidance: a quarter of his Spirit in healing power, that of the moment (core/stats).
local a,b=bare(10),bare(10,{talents={spiritualGuidance=5}});near(b.sp-a.sp,.25*b.spirit,"Spiritual Guidance",1e-3)
assert(a.spellHit==100 and a.pierce==0 and a.heals)
''',
}
def session(token="PRIEST.disc"):
    vm=modules.load(token);vm.execute(FIGHT,name="tests/heals.py");return vm
def rules():
    vm=session()
    for name,code in RULES.items():vm.execute(code,name=name);vm.execute("knows()")
    print("Rules:",len(RULES),"of them, one fight each, event by event: "+", ".join(RULES)+" OK")
# ---- the numbers of PriestHeal.lua, written by hand, against the spell rows of the pinned revision
OPS=dict(HEALING="direct",DAMAGE="direct",DOT="direct",EFFECT1="direct",COOLDOWN="cd",COST="cost",CASTING_TIME="cast",CRITICAL_CHANCE="crit")
def numbers(token="PRIEST.disc",tree="priest",family=FAMILY,aside=frozenset({("prayerOfMending","direct","twinDisciplines",1)}),spared=("innerFocus",),worn=()):
    """Points, prices, clocks, and the links between a talent and a heal: each number is the one of its row. aside: the links that no row
    has. spared: the talents of the rows that do something else than raise a heal, or (heal, talent) for a line that does. worn: those whose points are in the row of what they put on him."""
    if not (FOREVER/"sim/core/spelldata/spells_auto_gen.go").exists():print("Numbers: no .ref/forever here, nothing compared");return
    from mage import Rows,lua
    R=Rows();vm=modules.load(token);C=vm.globals().DeltaSimCasters["class"];seen=0;wrong=[]
    def same(what,have,want):
        nonlocal seen;seen+=1
        if abs((have or 0)-(want or 0))>2e-5*max(1,abs(want or 0)):wrong.append((what,have,want))
    heals=lua(C.heals)
    for key,s in heals.items():
        i=s["id"];price=(re.search(r"Powers: \[\]Power\{\{(.*?)\}",R.rows[i]) or ["",""])[1]
        assert R.number(R.head(i),"School")==SCHOOLS[s["school"]] and 'Name: "%s"'%s["name"].split(" (R")[0] in R.rows[i],key
        for e in R.effects(s.get("heal",i)):
            kind,aura=R.kind(e)
            if kind=="HEAL" or kind=="DUMMY" and R.number(e,"SPCoef") and "coef" in s or aura=="SCHOOL_ABSORB":
                for field,want in dict(base=R.base(e),gain=R.gain(e),spread=R.number(e,"Variance"),coef=R.number(e,"SPCoef")).items():same((key,field),s.get(field),want)
            elif aura=="PERIODIC_HEAL":
                period,dot=R.number(e,"PeriodMs")/1000,s.get("dot",s) # a totem heals by itself
                want=dict(tick=R.base(e)+R.gain(e),coef=R.number(e,"SPCoef"),period=period)
                if dot is s:want["dur"]=R.of(i,"DurationMs")/1000
                else:want["count"]=round(R.of(i,"DurationMs")/1000/period)
                for field,v in want.items():same((key,"dot",field),dot.get(field),v)
        same((key,"cost"),s.get("cost"),R.number(price,"Cost"));same((key,"cast"),s.get("cast"),max(0,R.of(i,"CastTimeMs"))/1000)
        same((key,"cd"),s.get("cd"),R.of(i,"CooldownMs","CategoryCooldownMs")/1000);same((key,"gcd"),s.get("gcd"),R.of(i,"GCDMs")/1000)
        if "category" in s:same((key,"category"),s["category"],R.of(i,"Category"))
        if "speed" in s:same((key,"speed"),s["speed"],R.of(i,"Speed"))
    # ---- talents: the points of each rank, then the heals that the mask of each effect names
    have=lua(C.talents);mine={(k,f,t,n) for k,s in heals.items() for f,ts in s.get("talents",{}).items() for t,n in ts.items()};reach=set()
    for t in (t for tree in json.loads((FOREVER/"ui/sim/talents/trees"/(tree+".json")).read_text(encoding="utf-8")) for t in tree["talents"]):
        i,key=t["spellId"],t["fieldName"];curve=R.curves.get(i,[])
        for n,values in enumerate(have.get(key,[]) if key not in worn else ()):
            for r,v in enumerate(values):
                want=[curve[n][r]] if n<len(curve) else R.points(i)
                seen+=1
                if not any(abs(abs(v)-abs(w))<.006 for w in want):wrong.append((key,n+1,r+1,v,want))
        for n,e in enumerate(R.effects(i),1):
            aura,(mask,bits)=R.kind(e)[1] or "",R.mask(e)
            field=OPS.get(R.ops.get(int(R.number(e,"Misc")))) if aura in ("ADD_PCT_MODIFIER","ADD_FLAT_MODIFIER") else None
            for name,s in heals.items():
                # A Holy Shock is cast by one spell and heals with another.
                for f,b in (R.mask(R.head(j)) for j in {s["id"],s.get("heal",s["id"])}):
                    if field and f==mask and any(b.get(w,0)&v for w,v in bits.items()):reach.add((name,field,key,n))
                if aura=="MOD_CRITICAL_HEALING_AMOUNT" and "coef" in s:reach.add((name,"bonus",key,n)) # every heal of its school
    # The heal of a Prayer of Mending carries a flag that its row does not have (prayer_of_mending.go). Inner Focus only lasts for one heal.
    assert mine-reach==aside,mine-reach
    beside={q for q in reach-mine if not {q[2],q[::2]}&set(spared)};assert not beside,beside
    assert not wrong,wrong
    print("Numbers:",seen,"numbers of %sHeal.lua as in the spell rows of WoWSims,"%tree.capitalize(),len(mine),"links between a talent and a heal OK")
def mana(token="PRIEST.disc",brief=45):
    """The three paces of Healers.lua: all his strength when it lasts, a share of it otherwise, and a statistic never costs him anything. brief: a fight
    that does not take all his mana."""
    vm=session(token)
    vm.execute(r'''
-- What he does between two casts, and the mana that he has left at the end.
local function look(role,seconds,group)
 local b=M.preset(role,false,"Undead");M.prepareRaid(b,true);b.options.group=group
 local p=M.build(b,{duration=seconds,durationVariation=0});p.durationVariation=0
 local rest,free,left=0,0,p.mana;local names={}
 E.trace={cast=function(t,name) names[name]=(names[name] or 0)+1;rest=rest+math.max(0,t-free);free=t+1.5 end,spend=function(t,amount,mana) left=mana end,gain=function(t,amount,mana) left=mana end}
 local ok,r=pcall(E.Run,p,1,3);E.trace=nil;assert(ok,r);return r,left/p.mana,names
end
for _,role in ipairs({healer,healer~=holy and holy or nil}) do
 local short,long=look(role,45),look(role,300)
 assert(short.dps>1.4*long.dps,short.dps.." "..long.dps)
 local _,kept=look(role,BRIEF);assert(kept>.1,kept) -- he does not need all of it
 _,kept=look(role,300);assert(kept<.12,kept) -- he leaves nothing
end
-- What a second of casting costs says how long he lasts: more mana lasts longer, and the strength of a heal does not depend on it.
local function facts(id,seconds)
 local b=M.preset(holy or healer,false,"Undead");M.prepareRaid(b,true);b.gear[2]=id
 return E.Run(M.build(b,{duration=seconds,durationVariation=0}),60,7)
end
local n=990100;for word,v in pairs({none=0,int=50,spi=50,mp5=10,heal=50,sc=2,haste=2}) do n=n+1;DeltaSimCatalog.items[n]={name=word,kind=2,stats={[word~="none" and word or "int"]=v},ilvl=60,q=3,phase=1};_G["ID"..word]=n end
for _,seconds in ipairs({15,45,120,240}) do
 local base=facts(IDnone,seconds)
 for _,word in ipairs({"int","spi","mp5","heal","sc","haste"}) do
  local r=facts(_G["ID"..word],seconds);local delta,margin=S.pairedDiff(base.samples,r.samples,60)
  assert(delta>=-margin,word.." "..seconds.." "..delta.." "..margin)
  if word=="mp5" then assert(r.beside.lasts.mean>=base.beside.lasts.mean and r.beside.spell.mean==base.beside.spell.mean) end
  if word=="heal" then assert(r.beside.spell.mean>base.beside.spell.mean+20 and r.beside.lasts.mean==base.beside.lasts.mean and delta>margin) end
  -- What only gives mana is worth nothing in fifteen seconds, and more than its margin in four minutes.
  if word=="mp5" and (seconds==15 or seconds==240) then assert((delta>margin)==(seconds==240),seconds.." "..delta) end
 end
end
-- Nobody knows the length of a fight to the half minute: a fifth more or less, or what the player asked for if it is more, and two pieces keep
-- their order when it is thirty seconds longer. With five seconds, the talisman won, lost, then won again. The answer of a Paladin or of a
-- Druid turns between the two, once and for good: more healing is worth less than mana as the fight goes on.
local function drawn(id,seconds,vary)
 local b=M.preset(holy or healer,false,"Human");M.prepareRaid(b,true);b.options.group=5;M.equip(b,13,id)
 return M.build(b,{duration=seconds,durationVariation=vary or 5})
end
assert(drawn(18469,180).durationVariation==36 and drawn(18469,180,60).durationVariation==60 and drawn(18469,15,0).durationVariation==3)
local before,turns,close=nil,0,DeltaSimClasses.active.key=="PALADIN" or DeltaSimClasses.active.key=="DRUID"
for _,seconds in ipairs(close and {180,210,240,270,300,330} or {240,270,300}) do
 local seal,talisman=E.Run(drawn(18469,seconds),200,7),E.Run(drawn(18371,seconds),200,7)
 local delta,margin=S.pairedDiff(seal.samples,talisman.samples,200);local clear=math.abs(delta)>margin
 if clear then turns=turns+(before==(delta<0) and 1 or 0);before=delta>0 end
 assert((clear or close) and turns<=(close and 1 or 0),seconds.." "..delta.." "..margin)
end
'''.replace("BRIEF",str(brief)),name="mana")
    print("Mana: a short fight is all strength, a long one leaves nothing, no statistic ever costs healing from 15 seconds to four minutes, two pieces never trade places twice as it lasts OK")
def sides():
    """Both sides of the class in one session: each comes back exactly as it was."""
    vm=modules.load("PRIEST.shadow")
    vm.execute(r'''
local E,M,X,D=DeltaSimEngine,DeltaSimProfiles,DeltaSimCasters,DeltaSimClasses.active.combat
local at={};for i,b in ipairs(DeltaSimClasses.active.builds) do at[b.name:match("%.(%a+)")]=at[b.name:match("%.(%a+)")] or i end
local function run(role) return E.Run(M.build(M.preset(at[role],true,"Undead"),{duration=60,durationVariation=5}),30,9).dps end
local function what() local t={};for _,o in ipairs({D,M,X}) do for k,v in pairs(o) do t[tostring(o)..k]=v end end;return t end
local first,dps=what(),run("shadow")
assert(D.turn(true) and not D.turn(true) and D.heals);local heals=run("holy");assert(D.weights[1].label=="Puissance de soin" and not next(D.debuffs) and X.idle[7734])
assert(D.turn(false) and not D.turn(false) and not D.heals);local again=what()
for k,v in pairs(first) do assert(again[k]==v,k) end;for k in pairs(again) do assert(first[k]~=nil,k) end
assert(run("shadow")==dps);D.turn(true);assert(run("holy")==heals and heals~=dps);D.turn(false)
''',name="sides")
    print("Two sides of one class: from the shadows to the light and back, nothing left behind OK")
def coverage(token="PRIEST.disc"):
    """Every piece, enchant and drink that he can wear: it is played, or the player reads that it is not."""
    vm=modules.load(token)
    n,open_,bad=vm.eval('''(function()
 local db,M,X,D,E=DeltaSimCatalog,DeltaSimProfiles,DeltaSimCasters,DeltaSimClasses.active.combat,DeltaSimEngine
 local disc;for j,b in ipairs(DeltaSimClasses.active.builds) do if b.role=="%s" then disc=disc or j end end
 local n,open,bad=0,0,{}
 local set={duration=20,durationVariation=0}
 local function try(what,change)
  local b=M.preset(disc,true,"Human");change(b)
  local ok,why=pcall(function()
   local p=M.build(b,set);assert(not p.error,p.error)
   local r=E.Run(p,2,5)
   assert(r.dps==r.dps and r.dps>0 and r.dps<1e5);for _,w in ipairs(D.aims) do local v=r.beside[w].mean;assert(v==v and v>0,w) end
  end)
  n=n+1;if not ok then bad[#bad+1]=what.." "..tostring(why) end
 end
 for id,i in pairs(db.items) do
  if not i.leveling and id<990000 and not i.suffix then
   for _,s in ipairs({16,17,18,1,2,3,15,5,9,10,6,7,8,11,13}) do if M.fits(i,s) then
    if M.partialItem(id) then open=open+1 end
    if (X.uses[id] or X.procs[id] or i.special) and M.canEquip(M.preset(disc,true,"Human").gear,s,id) then try("piece "..id,function(b) M.equip(b,s,id) end) end
    break
   end end
  end
 end
 for id in pairs(X.enchants) do try("enchant "..id,function(b) b.ench[16]=id end) end
 for id in pairs(db.consumes) do try("drink "..id,function(b) b.consumes[id]=true end) end
 for id in pairs(D.healer.open) do if db.items[id] and not M.partialItem(id) then bad[#bad+1]=id.." is not said" end end
 return n,open,table.concat(bad,"\\n")
end)()'''%token.split(".")[1])
    assert not bad,bad
    assert n>150 and open_<40,(n,open_)
    print("%d pieces, enchants and drinks played by a healer, %d pieces named as not counted OK"%(n,open_))
def screens():
    """Everything a level 60 healer opens: his answers in HPS, what a piece does to a spell and to his mana, and no word of damage."""
    import classes
    for role in ("holy","disc"):
        vm=classes.session("PRIEST",60);vm.execute(START%role+SCREENS,name="screens "+role)
        again=classes.session("PRIEST",60,vm.eval("serialize(DeltaSimDB)"))
        again.execute('start();assert(S.engine=="caster" and S.roles.now.key=="%s" and S.measure=="heal" and S.unit=="HPS" and S.sheet.engine=="caster" and S.sheet.options.group==5)'%role)
        classes.session("PRIEST",60,'{language="en"}').execute(START%role+ENGLISH,name="english "+role)
    # Below level 60 nothing fights for him: his points and his statistics, as before.
    vm=classes.session("PRIEST",59)
    vm.execute('''
start();S.state.talentString=learn("holy",59);dress(59);reread();assert(S.roles.now.key=="holy" and not S.engine and not S.mana and not S.roles.early() and S.unit=="")
levelUp(60);settle();S.state.talentString=learn("holy",60);reread();assert(S.engine=="caster" and S.unit=="HPS" and S.mana.heals and not S.ep)''',name="arrival")
    print("Pages of a level 60 healer, Discipline and Holy: healing per second, five pages, five rooms, his habits, the other side and back, both languages OK")
START=r'''
start();R,E,H,W=S.roles,S.essential,S.companion,S.workshop
DeltaSimDB.duration,DeltaSimDB.durationVariation,DeltaSimDB.iterations=180,0,60
local b;for _,x in ipairs(S.class.builds) do if x.role=="%s" then b=b or x end end
worn={};for k,v in pairs(b.gear) do worn[k]=v end
S.state.talentString=b.code;reread();SlashCmdList.DELTASIM("");mockDrain(60000);S.frame:Show()
assert(R.now.key==b.role and R.why=="talents" and S.engine=="caster" and S.measure=="heal" and S.unit=="HPS" and S.sheet and not S.ep and S.mana.heals)
-- The window says the length that his fights are played with, even when he asked for a fixed one in another role.
assert(DeltaSimDB.durationVariation==0 and S.context.current().variation==36 and S.context.around(DeltaSimDB)==36)
-- Words: every text on the screen, and what the mouse says over it. A healer reads neither DPS, nor damage, nor an enemy to strike. What
-- the game measured is damage: those pages keep their words, and so does a piece whose own text names what it gives.
local en=S.language=="en"
local never=en and {"DPS","your damage","strike","in the back","melee"} or {"DPS","tes dégâts","frapper","dans le dos","mêlée","coups blancs"}
local spared={};for key,text in pairs(S.texts) do if key:find("^real") or key:find("^log") or key:find("^history") and key~="history.since" or key:find("^review") or key:find("^share") or key:find("^side") then spared[#spared+1]=text end end
local function sound(where)
 S.Draw();assert(not S.lastDrawError,S.lastDrawError);mockDrain(400000);S.Draw();assert(not S.lastDrawError,S.lastDrawError)
 for _,c in ipairs(S.layout()) do for _,w in ipairs({c.text or "",c.tip or "",c.nativeTip or ""}) do if w~="" then
  local text=w:gsub("|T.-|t",""):gsub("|c%%x%%x%%x%%x%%x%%x%%x%%x",""):gsub("|r","")
  for _,word in ipairs(never) do if text:find(word,1,true) then
   local fine=false;for _,t in ipairs(spared) do fine=fine or #t>3 and (text:find(t,1,true) or t:find(text,1,true)) end
   assert(fine,where..": "..text)
  end end
  for word in text:gmatch("%%f[%%a]%%l+%%.%%a[%%a%%d%%.]*") do assert(not (word:find("^unit%%.") or word:find("^fight%%.") or word:find("^play%%.") or word:find("^beside%%.") or word:find("^source%%.")),where..": the key "..word) end
 end end end
end
'''
SCREENS=r'''
for page=1,5 do E.navigate(page);sound("page "..page) end
for _,room in ipairs({"pieces","talents","prep","target","sets"}) do E.lab(room);sound("room "..room) end
for part=1,4 do E.settings=part;E.navigate(4);sound("settings "..part) end
-- A staff that helps: the answer, then his strength and his mana beside it.
local item=S.loot.parse(mockItem(18608));S.loot.calculate(item,60);mockDrain(200000)
local v=S.verdict.current(item);local row=v.rows[1]
assert(row.unit=="HPS" and row.delta>row.margin and #row.beside==2 and row.beside[1].word=="spell" and row.beside[2].word=="lasts" and row.beside[1].delta>50,serialize(row))
-- Under a piece: healing per second and its bar. A third line only when a better one costs a twentieth of his strength or of his mana. With
-- Shift, both, the potion for the mana, and nothing of damage.
local function lines(short) return table.concat(S.verdict.lines(item,v,not short),"\n") end
local t=lines(true);assert(mockTold(t,"HPS") and not t:find("Mais",1,true) and not t:find("But",1,true) and not t:find(S.emblem.sides.mana,1,true),t)
t=lines(false);assert(mockTold(t,S.text("beside.spell",(S.written(string.format("%+.0f",row.beside[1].delta))))) and t:find(S.emblem.sides.mana,1,true) and not t:find("DPS",1,true) and not t:find("dégâts",1,true),t)
row.beside[1].share=-12;row.beside[1].delta=-300;assert(S.verdict.price(row)==S.text("price.spell",S.percent("-12")) and mockTold(lines(true),S.verdict.price(row)),lines(true))
row.beside[2].share,row.beside[2].delta=-20,-7;assert(S.verdict.price(row)==S.text("price.lasts",S.percent("-20")))
local kept=row.delta;row.delta,row.direction=-kept,"loss";assert(not S.verdict.price(row));row.delta,row.direction=kept,"gain"
-- What a healer does not count is said, what hurts gives nothing.
local M=DeltaSimProfiles
assert(M.partialItem(21625) and not M.partialItem(940) and not M.partialItem(18820) and not M.partialItem(13382))
-- The page of the fight: what the heals add up to, and what helps the most.
E.navigate(3);S.simulate(false,true,true);mockDrain(200000)
local m,one,top=S.essentialModel().fight,S.results.dps,0
for _,x in ipairs(m.bars) do top=top+x.value;assert(S.mana.icon(x.key or x.name,S.sheet) or true) end
assert(math.abs(top/one-1)<.02,top.." "..one)
assert(#m.weights.rows==4);for _,x in ipairs(m.weights.rows) do assert(not x.name:find("Toucher",1,true),x.name) end
assert(m.note==S.text("fight.noteHeal"),tostring(m.note))
for _,name in ipairs({"Greater Heal","Flash Heal","Prayer of Healing","Renew","Prayer of Mending","Penance","Power Word: Shield","Divine Aegis","Holy Binding"}) do assert(S.mana.icon(name,S.sheet) and S.texts["source."..name],name) end
-- Whom he heals and the books that he read: his only habits.
local seen={};for _,x in ipairs(W.rooms.target.switches()) do seen[#seen+1]=x.key end
assert(table.concat(seen," ")=="group bookGreaterHeal bookPrayerOfHealing bookRenew",table.concat(seen," "))
W.change(function(x) x.options.group=5 end);mockDrain(200000);if not S.results then S.simulate(false,true,true);mockDrain(200000) end;assert(S.results.dps>one);sound("a group")
E.lab("target");sound("room of a group")
-- The searches: talents, the best outfit of the bags, what another place gives.
E.lab("talents");W.rooms.talents.show("best");S.search.start("talents");mockDrain(400000);sound("best talents");assert(S.search.found("talents"),"no answer about talents")
W.rooms.talents.show("models");sound("known builds");W.rooms.talents.show("trees")
E.lab("sets");W.rooms.sets.view="best";S.planner.run();mockDrain(400000);sound("best outfit");W.rooms.sets.view="list"
-- The fight that he copies opens the page of a healer.
local copied=S.exchange.decode(S.exchange.fight(S.sheet,DeltaSimDB));assert(copied.player.healerPriest.options.prayerOfMendingJumps==5 and not copied.player.dpsPriest)
-- The other side of the class, and back: its own numbers, words and habits.
R.choose("shadow");mockDrain(200000);assert(S.unit=="DPS" and not S.measure and not S.mana.heals and S.text("fight.from")~=S.texts["fight.from.heal"])
assert(S.exchange.decode(S.exchange.fight(S.sheet,DeltaSimDB)).player.dpsPriest)
R.choose(nil);mockDrain(200000);assert(S.unit=="HPS" and S.measure=="heal" and S.mana.heals and S.sheet.options.group==5,tostring(S.sheet.options.group))
-- Other talents learned in the game: whom he heals stays.
for _,x in ipairs(S.class.builds) do if x.role~=R.now.key and S.roles.find(x.role).side=="heal" then S.state.talentString=x.code;break end end
reread();mockDrain(200000);assert(S.mana.heals and S.sheet.options.group==5,tostring(S.sheet.options.group))
S.state.talentString=b.code;reread();mockDrain(200000);assert(R.now.key==b.role and S.sheet.options.group==5)
-- With points, his words stay those of who heals.
S.toggleMode(true);mockDrain(100000);assert(S.unit=="EP" or S.unit=="pts");for page=1,5 do E.navigate(page);sound("points "..page) end
S.toggleMode(false);mockDrain(100000);assert(S.unit=="HPS")
for _,c in ipairs({"","sacs","objectifs","combat","atelier","talents","preparation","boss","tenue","contexte solo","contexte raid","verdict 18608","role","stats","aide"}) do SlashCmdList.DELTASIM(c);mockDrain(100000);assert(not S.lastDrawError,c) end
mockEvent("PLAYER_LOGOUT")
'''
ENGLISH=r'''
for page=1,5 do E.navigate(page);sound("page "..page) end
for _,room in ipairs({"pieces","talents","prep","target","sets"}) do E.lab(room);sound("room "..room) end
for part=1,4 do E.settings=part;E.navigate(4);sound("settings "..part) end
'''
PARTS=("rules","numbers","mana","sides","coverage","screens")
if __name__=="__main__":
    import parallel
    wanted=[a for a in sys.argv[1:] if not a.startswith("-") and not a.endswith(".zip")]
    parallel.run("heals",[(name,()) for name in PARTS if not wanted or name in wanted])
    print("Healers of level 60 OK")
