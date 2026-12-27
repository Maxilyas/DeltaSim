"""The Priest who fights with Smite: his statistics digit for digit, the rules of his spells, his list. See docs/PRETRE.md. The numbers of
PriestCombat.lua and the pages at level 60 are in tests/priest.py.

python tests/smite.py                 everything
python tests/smite.py rules           only this part
python tests/smite.py edits talents   the changes of his page (tools/kept/smite.siml) behind tests/smite_talents_refs.json (or habits), for
                                      RS_EDITS of tools/caster_bench.go

Each rule is checked on one fight played event by event (E.trace), as in tests/priest.py."""
import sys
import modules,priest
from priest import gaps,statistics
TOKEN="PRIEST.smite"
PAGE="525235031030001001-30515100002-3"
TALENTS=dict(powerInLight=dict(powerInLight=0),twinDisciplines=dict(twinDisciplines=0),holyPrecision=dict(holyPrecision=0),mentalStrength=dict(mentalStrength=0),
    mentalAgility=dict(mentalAgility=0),innerFocus=dict(innerFocus=0),meditation=dict(meditation=0),powerInfusion=dict(powerInfusion=0),holySpecialization=dict(holySpecialization=0),
    divineFury=dict(divineFury=0),searingLight=dict(searingLight=0),shadowFocus0=dict(shadowFocus=0),shadowFocus5=dict(shadowFocus=5),spiritualGuidance=dict(spiritualGuidance=5),
    mindBlast=dict(improvedMindBlast=5),shadowWordPain=dict(improvedShadowWordPain=2),darkInspiration=dict(darkInspiration=5),shadowWeaving=dict(shadowWeaving=3),
    devouringContagion=dict(devouringContagion=2),earlyDemise=dict(earlyDemise=2),darkness=dict(darkness=5))
# The talents of the two healing pages, for a healer who wants to know what he deals.
HEALERS=dict(disc="005005031330011531-335020030301",holy="00500502103-33505003030121531")
FOCUS="strict_sequence(cast inner_focus, cast devouring_plague)\n      if not dot(devouring_plague).is_active\n      and remaining_time >= 9s"
PLAGUE="cast devouring_plague\n      if not dot(devouring_plague).is_active\n      and remaining_time >= 9s\n      and spare(890)"
# WoWSims casts Inner Focus by itself where the page does not name it: without the plague it pays for a Mind Blast, and without the talent for nothing.
HABITS=dict(noDeath=("cast shadow_word_death if spare(340)","# none"),noPlague=(FOCUS,"strict_sequence(cast inner_focus, cast mind_blast)",PLAGUE,"# none"),penance=("# cast penance","cast penance"))
# Without Inner Focus the sequence of the page would cast the plague whatever is left, and the plague has half its price with Devouring Contagion.
BESIDE=dict(innerFocus=(FOCUS,"# none"),devouringContagion=("spare(890)","spare(445)"))
def edits(kind):
    """What RS_EDITS of tools/caster_bench.go must say to write one of the two files again."""
    if kind=="habits":return ";;".join("|".join((name,*change)) for name,change in HABITS.items())
    C=modules.load("PRIEST").globals().DeltaSimCharacter;out=[]
    for name,change in TALENTS.items():
        T=C.ParseTalentString(PAGE)
        for k,v in change.items():T[k]=v or None
        out.append("|".join((name,PAGE,C.TalentString(T),*BESIDE.get(name,()))))
    out+=["|".join((name,PAGE,code,*BESIDE.get(name,()))) for name,code in HEALERS.items()]
    return ";;".join(out)
# What the rules of tests/priest.py use, with his sheet and his spells.
LIGHT=r'''
for i,b in ipairs(DeltaSimClasses.active.builds) do if b.name=="PRIEST.smite" then shadow=i end end
SM,SL,HF,HB,HN,HL,PE="Smite","Smite (R2)","Holy Fire","Holy Fire burn","Holy Nova","Holy Nova (R1)","Penance"
KEYS={[MB]="mindBlast",[SWP]="shadowWordPain",[SWD]="shadowWordDeath",[DP]="devouringPlague",[SM]="smite",[SL]="smiteLow",[HF]="holyFire",[HB]="holyFire",[HN]="holyNova",[HL]="holyNovaLow",[PE]="penanceBolt"}
QUICK={[SWP]=1.05,[SWD]=1.05,[DP]=1.05,[HN]=1.05,[HL]=1.05,[PE]=1.05} -- Twin Disciplines 5/5, on what has no cast
-- The damage of one plain hit, or of one tick: Searing Light 2/2 on the Light, then what multiplies it.
function hit(name,p,mult)
 local row=C.spells[KEYS[name]]
 local power=p.sp+p.power[row.school]
 local plain=(row.dot and row.base==nil or name==HB) and row.dot.tick+row.dot.coef*power or row.base+(row.gain or 0)+row.coef*power
 return plain*(row.school=="holy" and 1.05 or 1)*(QUICK[name] or 1)*(mult or 1)
end
-- Whether one of his two pains gnaws the enemy at this instant: Shadow Word: Pain for eighteen seconds, Holy Fire for ten after it lands.
function lit(log,t)
 for _,e in ipairs(log.cast) do if e.name==SWP and t>e.t+1e-9 and t<=e.t+18+1e-9 then return true end end
 for _,e in ipairs(log.landed) do if e.name==HF and t>e.t+1e-9 and t<=e.t+10+1e-9 then return true end end
 return false
end
plain={powerInfusion=false,innerFocus=false}
'''
RULES={
"cast times":r'''
-- The fight opens with a Smite that lands at once. Divine Fury 5/5 takes half a second off Smite and Holy Fire, haste divides what is left, to
-- the millisecond (sim/core/cast.go).
for _,speed in ipairs({1,1.3}) do
 local log=play(bare(90,{rich=true,talents=plain,change=function(p) p.castSpeed=speed end}))
 assert(log.landed[1].name==SM and log.landed[1].t==0,log.landed[1].name)
 local want,seen={[SM]=2,[HF]=3,[MB]=1.5},{}
 for name,seconds in pairs(want) do
  for _,e in ipairs(only(log.landed,name)) do if e.t>0 then
   local best=1e9;for _,c in ipairs(log.cast) do if c.t<=e.t+1e-9 then best=math.min(best,math.abs(e.t-c.t),math.abs(e.t-c.t-math.floor(seconds/speed*1000+.5)/1000)) end end
   assert(best<1e-6,name.." at "..e.t);seen[name]=true
  end end
  assert(seen[name],name)
 end
 local before
 for i=2,#log.cast do local a,b=log.cast[i-1],log.cast[i];if a.name==SM and b.name==SM then near(b.t-a.t,math.floor(2/speed*1000+.5)/1000,"two Smites");before=true end end
 assert(before)
end
''',
"plain hits":r'''
-- Base points, points of the levels, share of the spell power, then Searing Light 2/2 on what is Holy, Twin Disciplines on what has no cast.
-- Power in Light: a tenth more for Smite while one of his pains gnaws the enemy, nothing for Holy Fire (talents_discipline.go).
local p=bare(120,{rich=true,talents=plain,change=function(p) p.sp=300;p.power.holy=40;p.power.shadow=20 end})
local log,dim=play(p),0
for _,e in ipairs(log.landed) do near(e.amount,hit(e.name,p,e.name==SM and lit(log,e.t) and 1.1 or 1),e.name.." at "..e.t);if e.name==SM and not lit(log,e.t) then dim=dim+1 end end
assert(#only(log.landed,HF)>=5 and #only(log.landed,SM)>=15 and dim>=1)
near(hit(SM,p),(170+6.5+.714*340)*1.05,SM);near(hit(HB,p),(15+.05*340)*1.05,HB);near(hit(SL,p),(27+1.5+.571*340)*1.05,SL)
''',
"critical strikes":r'''
-- One and a half, for the Light as for the shadows without their form, and for what burns.
local function first(name,crit) local p=bare(40,{rich=true,crit=crit,talents=plain,change=function(p) p.sp=300 end});return only(play(p).landed,name)[2].amount end
for _,name in ipairs({SM,HB,SWP}) do near(first(name,true)/first(name,nil),1.5,name) end
-- Holy Specialization gives five points to what is Holy alone.
local function share(points) local r=E.Run(bare(180,{rich=true,crit=false,talents=with(plain,{holySpecialization=points>0 and points}),change=function(p) p.spellCrit=20 end}),200,5).abilities;return 100*r[SM].crits/r[SM].casts,100*r[MB].crits/r[MB].casts end
local a,b=share(5);assert(math.abs(a-25)<2 and math.abs(b-20)<3,a.." "..b)
''',
"Holy Fire":r'''
-- One blow, then five ticks two seconds apart, and it waits for the last of them (holy_fire.go).
local log=play(bare(90,{rich=true,talents=plain}))
local casts,ticks=only(log.landed,HF),only(log.landed,HB)
assert(#casts>=5)
for i,e in ipairs(casts) do
 for n=1,5 do if e.t+2*n<=90 then near(ticks[(i-1)*5+n].t,e.t+2*n,"tick "..n) end end
 if casts[i+1] then assert(casts[i+1].t>=e.t+10+3-1e-6,casts[i+1].t-e.t) end
end
''',
"prices":r'''
-- Mental Agility 3/3 takes a tenth off what has no long cast and off Smite; Improved Healing takes 15 % off Penance alone.
local want={[SM]=252,[HF]=229.5,[SWP]=423,[DP]=886.5,[MB]=350,[SWD]=340,[PE]=385}
local function paid(talents) local seen={};for _,e in ipairs(play(bare(60,{rich=true,talents=with(plain,talents or {}),options={penance=true}})).cast) do if e.cost>0 then seen[e.name]=e.cost end end;return seen end
local seen=paid();for name,cost in pairs(want) do near(seen[name],cost,name) end
near(paid({improvedHealing=3})[PE],385*.85,PE)
''',
"Penance":r'''
-- Only for who asks at level 60. Three bolts, the first as it starts, then one a second, that fly 8 yards at 40 yards a second; once in twelve
-- seconds (penance.go).
assert(#only(play(bare(60,{rich=true})).cast,PE)==0)
local p=bare(100,{rich=true,talents=plain,options={penance=true},change=function(p) p.sp=300;p.castSpeed=1.25 end})
local log=play(p)
local casts,bolts=only(log.cast,PE),only(log.landed,PE)
assert(#casts>=6)
for i,e in ipairs(casts) do
 for n=0,2 do if e.t+n+.2<=100 then local b=bolts[(i-1)*3+n+1];near(b.t,e.t+n+.2,"bolt "..n);near(b.amount,hit(PE,p,lit(log,b.t) and 1.1 or 1),"bolt "..n) end end
 if casts[i+1] then assert(casts[i+1].t-e.t>=12-1e-6) end
end
''',
"Inner Focus":r'''
-- Free, and 25 % more critical strikes, for Devouring Plague, his dearest spell; for Mind Blast when he does without the plague. What starts as
-- that one lands is free too: the charge leaves a hundredth of a second later (spelldata/charges.go).
for name,options in pairs({[DP]={},[MB]={noPlague=true}}) do
 local log,n=play(bare(400,{rich=true,options=options})),0
 for i,e in ipairs(log.cast) do if e.name=="Inner Focus" then n=n+1;assert(log.cast[i+1].name==name and log.cast[i+1].cost==0,log.cast[i+1].name)
  elseif e.cost==0 then assert(log.cast[i-1].name=="Inner Focus" or name==MB and log.cast[i-1].name==MB and log.cast[i-1].cost==0 and log.cast[i-1].t==e.t,e.name) end end
 assert(n>=2,n)
end
''',
"the reserve":r'''
-- A dear spell goes when 15 mana for each second left stay behind it, the last rank of Smite when 60 do, and its second rank otherwise: thirty
-- mana, for four fifths of the share of spell power (tools/kept/smite.siml).
local each={[SM]=60,[HF]=15,[MB]=15,[SWD]=15,[DP]=15}
local dear,low=0,0
for _,full in ipairs({4000,9000}) do
 local log=play(bare(180,{talents=plain,change=function(p) p.mana=full;p.maxMana=full;p.mp5=0;p.spirit=150 end}))
 local last
 for _,e in ipairs(log.spend) do
  for _,c in ipairs(log.cast) do if math.abs(c.t-e.t)<1e-6 and math.abs(c.cost-e.amount)<1e-6 and c.t>0 and each[c.name] then
   -- The choice was made up to two seconds before a cast ends and pays, with less time behind it.
   local long=({[SM]=2,[HF]=3,[MB]=1.5})[c.name] or 0
   assert(e.left+45*long>=each[c.name]*(180-e.t)-1e-6,c.name.." at "..e.t.." leaves "..e.left);dear=dear+1
  end end
 end
 low=low+#only(log.cast,SL)
end
assert(dear>=12 and low>=100,dear.." "..low)
-- With mana for all of it, the second rank never comes.
assert(#only(play(bare(120,{rich=true})).cast,SL)==0)
''',
"several enemies":r'''
-- Shadow Word: Pain on the first five. A tick of Holy Fire pays one time in ten for the next Holy Nova, within ten seconds. Five enemies or more:
-- the first rank of the Nova takes the place of Smite, for all of them (talents_holy.go, holy_nova.go).
local free,ticks=0,0
for seed=1,12 do
 local log=play(bare(170,{rich=true,talents=plain,target={count=2}}),seed)
 local list=only(log.cast,HN);ticks=ticks+#only(log.landed,HB)
 for _,e in ipairs(list) do
  assert(e.cost==0,"a Nova that is paid against two");free=free+1
  local since=99;for _,b in ipairs(only(log.landed,HB)) do if b.t<e.t+1e-9 then since=e.t-b.t end end
  assert(since<=10,since)
 end
 assert(#only(log.cast,HL)==0)
end
assert(free/ticks>.05 and free/ticks<.15,free.." of "..ticks)
local many=play(bare(60,{talents=plain,target={count=8},change=function(p) p.mana=9000;p.maxMana=9000 end}))
local full,small=only(many.cast,HN),only(many.cast,HL)
assert(#full>=2 and #small>=2 and full[#full].t<small[#small].t and #only(many.cast,SWP)>=5 and #only(many.cast,SM)==1,#full.." "..#small)
assert(#only(play(bare(17,{rich=true,target={count=3}})).cast,SWP)==3,"each enemy bears it")
''',
"Power Infusion":r'''
-- A fifth more, for fifteen seconds, for what his items throw as for his spells: here a trinket that every blow sets off, and the opening
-- Smite lands before the infusion. The one of another Priest follows his own and never adds to it (sim/core/buffs).
local rule=X.procs[278304][1];local kept,rate=rule.bolts,rule.ppm;rule.bolts,rule.ppm={{school="nature",min=100,max=100},{school="arcane",min=100,max=100}},1e6
local function thrown(talents) local a=E.Run(bare(14,{rich=true,gear={[13]=278304},talents=talents}),1,3).abilities["Prism of Duality"];return a.dmg,a.hits end
local more,n=thrown({innerFocus=false});local plain_,m=thrown(plain);rule.bolts,rule.ppm=kept,rate
assert(n==m and n>=5,n);near(more/plain_,(1+1.2*(n-1))/n,"what the trinket throws")
local at={};for _,e in ipairs(play(bare(100,{rich=true,buffs={powerInfusions=true}})).major) do if e.name=="Power Infusion" then at[#at+1]=e.t end end
assert(#at==2 and at[1]==0 and at[2]>=15 and at[2]<18,table.concat(at," "))
''',
"misses":r'''
-- Holy Precision 3/3 finds what a boss resists of the Light, Shadow Focus 3/5 three points of it for the shadows (spell_resistances.go).
local function missed(talents) local r=E.Run(bare(180,{rich=true,miss=true,target={level=63},talents=with(plain,talents),change=function(p) p.spellHit=0 end}),200,3).abilities
 return function(name) return 100*r[name].miss/r[name].casts end end
local a,b=missed({}),missed({holyPrecision=false,shadowFocus=false})
assert(a(SM)==0 and a(HF)==0 and math.abs(a(MB)-14)<3 and math.abs(b(SM)-17)<2 and math.abs(b(MB)-17)<3,a(SM).." "..a(MB).." "..b(SM).." "..b(MB))
''',
"piercing":r'''
-- Nobody resists a part of what is Holy: piercing raises Mind Blast and leaves Smite, Holy Fire and its burn alone.
local function first(pierce) return play(bare(60,{rich=true,talents=plain,change=function(p) p.sp=300;p.pierce=pierce end})) end
local a,b=first(0),first(100)
for name,more in pairs({[SM]=0,[HF]=0,[HB]=0,[MB]=100/599,[SWD]=100/599}) do near(only(b.landed,name)[1].amount/only(a.landed,name)[1].amount,1+more,name) end
''',
"Revelation":r'''
-- The enchant, here at each blow instead of eight times in a hundred: of the Light only Smite and Penance hear it (common/forever/enchants.go).
local rule=X.enchants[8217];rule.chance=1
local log=play(bare(200,{rich=true,crit=false,gear={[16]=278229},ench={[16]=8217},talents=plain,change=function(p) p.spellCrit=-5 end}))
local poor=play(bare(60,{crit=false,gear={[16]=278229},ench={[16]=8217},talents=plain,change=function(p) p.spellCrit=-5;p.mana=400;p.maxMana=400;p.mp5=100 end}))
rule.chance=.08
local lucky=0;for _,e in ipairs(only(poor.landed,SL)) do if e.critical then lucky=lucky+1 end end
assert(#only(poor.landed,SL)>=15 and lucky<=#only(poor.landed,SM)+#only(poor.landed,HF),"a rank learned at level 6 sets it off")
local seen={}
for _,e in ipairs(log.landed) do if e.critical then seen[e.name]=(seen[e.name] or 0)+1 end end
assert(seen[SM]>=10 and not seen[HF] and not seen[HB],tostring(seen[SM]))
''',
"what comes back":r'''
-- The potion under half of the bar. An Undead gives his health for mana as soon as the bar can hold all of it.
local p=bare(300,{consumes={[13444]=true},change=function(p) p.mana=6000;p.maxMana=6000;p.mp5=0;p.spirit=60 end})
local log,had=play(p),nil
for _,e in ipairs(log.gain) do if e.amount>1000 then had=had or e.left-e.amount end end
assert(had and had<=3000+1e-6 and had>1800,tostring(had))
local p=bare(120,{race="Undead",change=function(p) p.mana=6000;p.maxMana=6000;p.mp5=0;p.spirit=100 end})
local log=play(p)
local cast=only(log.cast,"Dark Sacrifice");assert(#cast==1)
local left=6000;for _,e in ipairs(log.spend) do if e.t<=cast[1].t+1e-9 then left=e.left end end
assert(6000-left>=1700-1e-6 and cast[1].t<60,6000-left)
''',
"habits":r'''
-- Each habit that a player gives up takes its spell away, and nothing else plays it. His page asks for those that are his.
for flag,name in pairs({noDeath=SWD,noPlague=DP,noFocus="Inner Focus"}) do
 local b=M.preset(shadow,true,"Human");local a=E.Run(M.build(b,{duration=60,durationVariation=0}),8,1).abilities[name]
 b.options[flag]=true;local z=E.Run(M.build(b,{duration=60,durationVariation=0}),8,1).abilities[name]
 assert(a and a.casts>0,flag..": "..name.." is never cast");assert(not z or z.casts==0,flag)
end
local D,said=DeltaSimClasses.active.combat,{}
for _,h in ipairs(D.habits(M.preset(shadow,true,"Human"),function(key) return {key=key} end,function(key) return {key=key} end)) do said[#said+1]=h.key end
assert(table.concat(said," ")=="penance noDeath noPlague noFocus",table.concat(said," "))
-- The abilities of an empty talent tree do not stop the fight: what is left is played.
local b=M.preset(shadow,false,"Human");b.talents={powerInLight=1};b.loose=true
local r=E.Run(M.build(b,{duration=60,durationVariation=0}),4,1);assert(r.abilities[SL].casts>0 and r.abilities[SWP].casts>0)
''',
}
# ---- the pages at level 60, with the words that no caster must read there (tests/priest.py)
PAGES=r'''
E.navigate(1);screen("bags");says("bags","DPS")
for _,item in ipairs(S.loot.bags) do E.navigate(1);E.pick=item.key;screen("piece "..item.id) end
for _,slot in ipairs({2,5,13,16,18}) do E.navigate(1);E.pickSlot(slot);screen("slot "..slot) end
E.enter(1);E.navigate(3);screen("fight")
says("fight","Châtiment","Flammes sacrées","Attaque mentale","Mot de l’ombre : Douleur","Mot de l’ombre : Mort","Peste dévorante")
assert(not seen.fight:find("Fouet mental",1,true))
S.context.write(DeltaSimDB,"raid");S.changed();screen("raid fight");says("raid fight","Châtiment (rang 2)");S.context.write(DeltaSimDB,"dungeon");S.changed()
for _,name in ipairs({"Smite","Smite (R2)","Holy Fire","Holy Nova","Holy Nova (R1)","Penance"}) do assert(S.mana.icon(name,S.sheet),name) end
for _,q in ipairs({{"pieces",16},{"talents"},{"prep"},{"target"},{"sets"}}) do E.lab(q[1],q[2]);screen(q[1]) end
for _,aspect in ipairs({"enchant","stone"}) do E.lab("pieces",16);W.rooms.pieces.pick(16,aspect);screen(aspect) end
-- What each school misses by itself: of the Light, nothing with Holy Precision.
says("target","Ratés du Sacré","Ratés de l’Ombre","Critique des sorts","Mot de l’ombre : Mort","Peste dévorante","Focalisation améliorée","Avant Peste dévorante, qui devient gratuite")
local p=S.profile();p.spellHit=0;p.target=DeltaSimProfiles.copy(p.target);p.target.level=63
local caps=S.mana.caps(p);assert(caps[1][2]==0 and caps[2][2]==14,caps[1][2].." "..caps[2][2])
for _,o in ipairs(S.mana.habits(S.sheet,function(key) return {key=key} end)) do
 assert(S.texts["play."..o.key] and S.texts["play."..o.key.."Tip"],o.key)
 W.change(function(b) b.options[o.key]=true end);assert(S.sheet.options[o.key]);screen("habit "..o.key);W.reset()
end
E.lab("talents");W.rooms.talents.show("best");S.search.start("talents");screen("best talents");assert(S.search.found("talents"),"no answer about talents")
W.rooms.talents.show("models");screen("known builds");says("known builds","Ombre","Châtiment");W.rooms.talents.show("trees")
E.lab("target");W.rooms.target.tune=true;S.search.start("habits");screen("best habits");assert(S.search.found("habits"),"no answer about habits");W.rooms.target.tune=nil;W.reset()
E.lab("sets");W.rooms.sets.view="best";P.run();screen("best outfit");assert(#S.outfit.results>0)
-- No page of WoWSims plays him: his whole fight is not offered to it, his outfit is.
W.rooms.sets.view="trade";screen("trade");assert(not seen.trade:find("Tout le combat",1,true) and seen.trade:find("Emporter cette tenue",1,true))
for i=1,4 do E.navigate(4);E.settings=i;screen("settings "..i) end
-- What his role is worth beside the other one is told where he chooses it, and nowhere else.
for _,role in ipairs(R.list) do assert((R.about(role):find("la moitié des dégâts d’une Ombre",1,true)~=nil)==(role.key=="smite"),role.key) end
local proof=DeltaSimProof["PRIEST.smite"];assert(S.beta.who()=="PRIEST.smite" and proof and S.beta.among()==nil)
-- With the talents of the other one, his fights are those of the other one: the list follows the talents, as for every caster.
S.state.talentString=learn("shadow",60);reread();R.choose("smite");mockDrain(100000);assert(S.engine=="caster" and S.mana.style(S.sheet)=="shadow" and S.beta.who()=="PRIEST")
mockEvent("PLAYER_LOGOUT")
'''
def pages():
    """Everything a level 60 Priest who fights with Smite opens, then the next login."""
    import classes
    vm=classes.session("PRIEST",60)
    head,_,_=priest.PAGES.partition('E.navigate(1);screen("bags")')
    vm.execute(head.replace('"PRIEST","shadow",60','"PRIEST","smite",60')+PAGES,name="pages smite")
    vm=classes.session("PRIEST",30)
    vm.execute('''local S=DeltaSim;for _,role in ipairs(S.roles.list) do local said=S.roles.about(role);assert(not said:find("la moitié des dégâts",1,true) and (said:find("aussi vite qu’une Ombre",1,true)~=nil)==(role.key=="smite"),said) end''')
    print("Pages of a level 60 Smite Priest: five pages, five rooms, every habit, the searches, what his role is worth OK")
def rules():
    vm=priest.fights(TOKEN);vm.execute(LIGHT,name="tests/smite.py");priest.rules(vm,RULES)
if __name__=="__main__":
    if sys.argv[1:2]==["edits"]:print(edits(sys.argv[2]));sys.exit()
    import parallel
    wanted=[a for a in sys.argv[1:] if not a.startswith("-") and not a.endswith(".zip")]
    parallel.run("smite",[(name,args) for name,args in (("pages",()),("rules",()),("gaps",(TOKEN,)),("statistics",(TOKEN,))) if not wanted or name in wanted])
    print("Smite Priest OK")
