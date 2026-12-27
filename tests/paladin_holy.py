"""The Paladin who heals: what each of his heals gives and costs, the way he casts them, and what the player reads.

    python tests/paladin_holy.py                  everything
    python tests/paladin_holy.py rules screens    only these parts

What every healer shares is read by tests/heals.py, whose parts are played here with him. A number is the one of the spell row, or of the Go
code of the pinned revision, whose file is named beside it. How close whole fights are to those of WoWSims is measured by tests/heal_paladin.py."""
import sys
import heals,modules
TOKEN,FAMILY="PALADIN.holy",10
WORDS='HL,FL,F5,HS,LV,DF="Holy Light","Flash of Light","Flash of Light (R5)","Holy Shock","Light\'s Vigil","Divine Favor"'
RULES={
"the heals":r'''
-- Points at level 60 and the share of his healing power. With all the mana that he wants, Holy Light; Flash of Light when it is the one that
-- makes Holy Light quick; its fifth rank when his mana has to last.
local quick={infusionOfLight=2}
local function all(log,name,want,cost) local list=only(log.landed,name);assert(#list>=9,name.." "..#list);for _,e in ipairs(list) do near(e.amount,want,name) end;near(only(log.cast,name)[1].cost,cost,name) end
all(play(bare(30,{rich=true,power=300})),HL,1243+.714*300,580)
all(play(bare(30,{rich=true,power=300,options={bookHolyLight=true}})),HL,1580+.714*300,660)
all(play(bare(30,{rich=true,power=300,talents=quick})),FL,308.2+.429*300,140)
all(play(bare(300,{power=300,talents=quick})),F5,234+.429*300,115)
local log=play(bare(35,{rich=true,power=300,talents={holyShock=1}}));local shocks,casts=only(log.landed,HS),only(log.cast,HS)
assert(#shocks>=3 and #shocks==#casts);near(shocks[1].amount,768+.429*300,HS);near(casts[1].cost,325,HS);assert(casts[2].t-casts[1].t>=10-1e-6)
-- A critical heal gives half as much again, and Holy Power raises that half by as much (sim/core/spell_outcome.go, talents_holy.go).
for _,e in ipairs(only(play(bare(30,{rich=true,crit=true})).landed,HL)) do near(e.amount,1.5*1243,"a critical heal") end
for _,e in ipairs(only(play(bare(30,{rich=true,crit=true,talents={holyPower=5}})).landed,HL)) do near(e.amount,1.75*1243,"Holy Power") end
''',
"clocks":r'''
-- Holy Light takes two seconds and a half, Flash of Light one and a half.
local log=play(bare(30,{rich=true}));near(log.cast[3].t-log.cast[2].t,2.5,HL)
log=play(bare(30,{rich=true,talents={infusionOfLight=2}}));near(log.cast[3].t-log.cast[2].t,1.5,FL)
''',
"Oath of Light and Healing Light":r'''
-- So many points more on who bears the Oath, all of them for the fifth rank of Flash of Light too, and Healing Light raises the whole (oath_of_light.go).
local T={oathOfLight=1,healingLight=3}
near(play(bare(30,{rich=true,power=300,talents=T})).landed[1].amount,1.12*(1243+600+.714*300),HL)
T.infusionOfLight=2;near(play(bare(30,{rich=true,power=300,talents=T})).landed[1].amount,1.12*(308.2+350+.429*300),FL)
near(only(play(bare(300,{power=300,talents=T})).landed,F5)[1].amount,1.12*(234+350+.429*300),F5)
T.holyShock=1;near(only(play(bare(30,{rich=true,power=300,talents=T})).landed,HS)[1].amount,1.12*(768+600+.429*300),HS)
-- Boundless Light helps a Holy Shock on who does not bear it: thirty points of critical strike.
local function crits(talents) local n,list=0,only(play(bare(200,{rich=true,talents=talents,change=function(p) p.spellCrit=70 end})).landed,HS);for _,e in ipairs(list) do n=n+(e.critical and 1 or 0) end;assert(#list>=15);return n/#list end
assert(crits({holyShock=1,boundlessLight=2})==1 and crits({holyShock=1,boundlessLight=2,oathOfLight=1})<.95)
''',
"Infusion of Light":r'''
-- A critical Flash of Light: Holy Light in a second and a half for fifteen seconds, however many he casts. No Holy Light prolongs it.
local log=play(bare(40,{rich=true,crit=true,talents={infusionOfLight=2}}));local run,longest=0,0
for i=2,#log.cast do local e,gap=log.cast[i],log.cast[i].t-log.cast[i-1].t
 if e.name==HL then run=run+1;near(gap,1.5,"a quick Holy Light",1e-3) else assert(e.name==FL);run=0 end
 longest=math.max(longest,run)
end
assert(longest>=9 and longest<=11,longest)
''',
"Illumination":r'''
-- Seven tenths of the price come back with each critical heal, whatever a talent took off that price (illumination.go).
local log=play(bare(20,{rich=true,crit=true,talents={illumination=5}}));assert(#log.gain>=6);for _,e in ipairs(log.gain) do near(e.amount,.7*580,"its share") end
log=play(bare(20,{rich=true,talents={illumination=5}}));assert(#log.gain==0)
-- Three points: three times in five.
log=play(bare(300,{rich=true,crit=true,talents={illumination=3}}));local part=#log.gain/#only(log.cast,HL);assert(part>.45 and part<.75,part)
''',
"Divine Favor":r'''
-- 4 % of the mana of his level, no global cooldown, two minutes. At ease, he keeps it for a Holy Shock: critical, it makes the next Holy Lights quick.
local T={divineFavor=1,infusionOfLight=2,holyShock=1}
local log=play(bare(130,{rich=true,talents=T,change=function(p) p.spellCrit=0 end}));local list=only(log.cast,DF);near(#list,2,"two of them");near(list[1].cost,60.48,"its price",.01);assert(list[2].t-list[1].t>=120 and list[2].t-list[1].t<132)
local first=only(log.landed,HS)[1];assert(first.critical and math.abs(first.t-list[1].t)<.01,tostring(first.critical).." "..first.t.." "..list[1].t);near(first.amount,1.5*768,"critical");assert(not only(log.landed,HS)[2].critical)
local quick=0;for _,e in ipairs(only(log.cast,HL)) do if e.t<first.t+17 then quick=quick+1 end end;assert(quick>=9,quick)
-- When he counts, he waits for a Holy Light that is quick already; without Infusion of Light, any Holy Light.
log=play(bare(300,{talents={divineFavor=1,infusionOfLight=2}}));assert(#only(log.cast,DF)==0)
log=play(bare(60,{rich=true,talents={divineFavor=1},change=function(p) p.spellCrit=0 end}));assert(only(log.landed,HL)[1].critical and not only(log.landed,HL)[2].critical)
''',
"Light's Vigil":r'''
-- The next Holy Shock on who bears it heals the five of his party beside, and comes back at once (lights_vigil.go). For one person he leaves it aside.
local T={holyShock=1,lightsVigil=1}
local log=play(bare(14,{rich=true,power=300,talents=T,options={group=5}}));local at=only(log.cast,LV)[1];near(at.cost,1070,"its price")
local heals,shocks=only(log.landed,LV),only(log.cast,HS);assert(#heals%5==0 and #heals>=5);near(heals[1].amount,704+.143*300,"a heal of the Vigil")
assert(#shocks>=2 and shocks[1].t<=at.t+1.6 and shocks[2].t-shocks[1].t<1.6,#shocks)
assert(#only(play(bare(14,{rich=true,talents=T})).cast,LV)==0)
''',
"his way of counting":r'''
-- A short fight is all strength: Holy Light and the last rank. A long one: the fifth rank, and he rests in one go when even that is too much.
local b=M.preset(holy,false,"Human");M.prepareRaid(b,true)
local function casts(seconds,change) local x=M.copy(b);if change then change(x) end;local p=M.build(x,{duration=seconds,durationVariation=0});p.durationVariation=0;return play(p,3) end
local short,long=casts(20),casts(240)
assert(#only(short.cast,F5)==0 and #only(short.cast,HL)>=8 and #only(long.cast,F5)>10*#only(long.cast,FL),#only(short.cast,HL).." "..#only(long.cast,F5))
local alone=casts(240,function(x) x.buffs,x.consumes={},{} end);local rests,most=0,0
for i=2,#alone.cast do local gap=alone.cast[i].t-alone.cast[i-1].t;if gap>3 then rests=rests+1;most=math.max(most,gap) end end
assert(rests>=3 and most>8 and most<25,rests.." "..most)
''',
"his pieces":r'''
-- Three librams, gloves, boots and the sets that change a price, a clock or a heal.
local T={infusionOfLight=2,holyShock=1}
local function one(how) how.rich,how.power=true,300;local log=play(bare(35,how));return log,only(log.landed,FL)[1],only(log.cast,HS) end
local _,plain=one({talents=T});local _,more=one({talents=T,gear={[18]=23006}});near(more.amount-plain.amount,83,"Libram of Light")
near(play(bare(30,{rich=true,gear={[18]=272436}})).cast[1].cost,.95*580,"Libram of the cheap Holy Light")
near(play(bare(30,{rich=true,gear={[8]=278238}})).cast[1].cost,.99*580,"Thornrot Treads",1e-3)
-- After a Holy Shock and its global cooldown, the next Holy Light alone is two tenths faster.
local log=play(bare(35,{rich=true,talents={holyShock=1},gear={[18]=228175}}));local after=only(log.landed,HS)[2].t;local lights={}
for _,e in ipairs(only(log.landed,HL)) do if e.t>after then lights[#lights+1]=e.t end end
near(lights[1]-after-1.5,2.3,"Libram of Holy Alacrity",.01);near(lights[2]-lights[1],2.5,"the one after",.01)
local function shocks(gear) local list=only(play(bare(60,{rich=true,talents=T,gear=gear})).cast,HS);return (list[#list].t-list[1].t)/(#list-1) end
assert(shocks({[10]=273913,[1]=280936,[3]=273914,[5]=280934,[7]=273912})<shocks({})-.5)
''',
}
def rules():
    vm=heals.session(TOKEN);vm.execute(WORDS)
    for name,code in RULES.items():vm.execute(code,name=name)
    print("Rules:",len(RULES),"of them, one fight each, event by event: "+", ".join(RULES)+" OK")
def numbers():
    heals.numbers(TOKEN,"paladin",FAMILY,frozenset(),("divineFavor",))
def mana():heals.mana(TOKEN)
def coverage():heals.coverage(TOKEN)
def sides():
    """Retribution, then Holy, then Retribution again in one session: two engines, and each comes back as it was."""
    vm=modules.load("PALADIN")
    vm.execute(r'''
local E,M,S=DeltaSimEngine,DeltaSimProfiles,DeltaSim
local at={};for i,b in ipairs(DeltaSimClasses.active.builds) do at[b.role]=at[b.role] or i end
local class=DeltaSimClasses.active
local function run(role) DeltaSimStage.play(role);local b=M.preset(at[role],true,"Human");M.prepareRaid(b,true);return DeltaSimEngine.Run(M.build(b,{duration=60,durationVariation=5}),30,9).dps,b end
local blows,one=run("retribution");assert(class.engine=="mana" and not class.combat.heals)
local cures,two=run("holy");assert(class.engine=="caster" and class.combat.heals and class.combat.weights[1].label=="Puissance de soin" and not next(class.combat.debuffs))
-- What he prepares for a raid is not what a fighter drinks.
assert(two.consumes[249869] and not one.consumes[249869] and one.buffs.greaterBlessingOfMight and not two.buffs.greaterBlessingOfMight)
assert(run("retribution")==blows and run("tank")~=nil and class.engine=="mana" and run("holy")==cures and cures~=blows)
''',name="sides")
    print("Two engines of one class: from Retribution to Holy and back, nothing left behind OK")
def screens():
    """Everything a level 60 Paladin who heals opens: his answers in HPS, his habits, his page of WoWSims, and no word of damage."""
    import classes
    vm=classes.session("PALADIN",60);vm.execute(heals.START%"holy"+SCREENS,name="screens")
    again=classes.session("PALADIN",60,vm.eval("serialize(DeltaSimDB)"))
    again.execute('start();assert(S.engine=="caster" and S.roles.now.key=="holy" and S.measure=="heal" and S.unit=="HPS" and S.sheet.engine=="caster")')
    classes.session("PALADIN",60,'{language="en"}').execute(heals.START%"holy"+heals.ENGLISH,name="english")
    vm=classes.session("PALADIN",59)
    vm.execute('''
start();S.state.talentString=learn("holy",59);dress(59);reread();assert(S.roles.now.key=="holy" and not S.engine and not S.mana and not S.roles.early() and S.unit=="")
levelUp(60);settle();S.state.talentString=learn("holy",60);reread();assert(S.engine=="caster" and S.unit=="HPS" and S.mana.heals and not S.ep)''',name="arrival")
    print("Pages of a level 60 Paladin who heals: healing per second, five pages, five rooms, his habits, Retribution and back, both languages OK")
SCREENS=r'''
for page=1,5 do E.navigate(page);sound("page "..page) end
for _,room in ipairs({"pieces","talents","prep","target","sets"}) do E.lab(room);sound("room "..room) end
for part=1,4 do E.settings=part;E.navigate(4);sound("settings "..part) end
-- His libram for Flash of Light: more strength, no more mana.
local item=S.loot.parse(mockItem(23006));S.loot.calculate(item,60);mockDrain(200000)
local v=S.verdict.current(item);local row=v.rows[1]
assert(row.unit=="HPS" and row.delta>row.margin and #row.beside==2 and row.beside[1].word=="spell" and row.beside[1].delta>50 and row.beside[2].word=="lasts",serialize(row))
-- What only serves who strikes is worth nothing here, and what nobody counts is said.
local M=DeltaSimProfiles
assert(M.partialItem(23201) and not M.partialItem(23203) and not M.partialItem(23006))
for _,id in ipairs({23006,228175,272436,279248,23203}) do assert(DeltaSimEffectInfo.tips[id]==S.texts["relic."..id],id) end
E.navigate(3);S.simulate(false,true,true);mockDrain(200000)
local m,one,top=S.essentialModel().fight,S.results.dps,0
for _,x in ipairs(m.bars) do top=top+x.value end
assert(math.abs(top/one-1)<.02,top.." "..one)
assert(#m.weights.rows==4 and m.note:find(S.text("fight.noteHeal"),1,true),tostring(m.note))
-- The "?" beside an answer says that nobody published his list.
assert(S.verdict.origin(row):find("ordre de sorts",1,true),S.verdict.origin(row))
for _,name in ipairs({"Holy Light","Flash of Light","Flash of Light (R5)","Holy Shock","Light's Vigil"}) do assert(S.mana.icon(name,S.sheet) and S.texts["source."..name],name) end
local seen={};for _,x in ipairs(W.rooms.target.switches()) do seen[#seen+1]=x.key end
assert(table.concat(seen," ")=="group bookHolyLight",table.concat(seen," "))
W.change(function(x) x.options.group=5;x.options.bookHolyLight=true end);mockDrain(200000);if not S.results then S.simulate(false,true,true);mockDrain(200000) end;sound("a group")
assert(S.mana.icon("Holy Light",S.sheet)==25292)
E.lab("target");sound("room of a group")
E.lab("talents");W.rooms.talents.show("best");S.search.start("talents");mockDrain(400000);sound("best talents");assert(S.search.found("talents"),"no answer about talents")
W.rooms.talents.show("models");sound("known builds");W.rooms.talents.show("trees")
E.lab("sets");W.rooms.sets.view="best";S.planner.run();mockDrain(400000);sound("best outfit");W.rooms.sets.view="list"
local copied=S.exchange.decode(S.exchange.fight(S.sheet,DeltaSimDB));assert(copied.player.holyPaladin and not copied.player.retributionPaladin)
-- The other side of the class, and back: its own numbers, words and habits.
R.choose("retribution");mockDrain(200000);assert(S.unit=="DPS" and S.engine=="mana" and not S.measure and not S.mana.heals and S.text("fight.from")~=S.texts["fight.from.heal"] and S.text("origin.proof")==S.texts["origin.proof"])
assert(S.exchange.decode(S.exchange.fight(S.sheet,DeltaSimDB)).player.retributionPaladin)
R.choose("tank");mockDrain(200000);assert(S.unit~="HPS" and S.measure~="heal")
R.choose(nil);mockDrain(200000);assert(S.unit=="HPS" and S.measure=="heal" and S.mana.heals and S.sheet.engine=="caster" and S.sheet.options.group==5)
S.toggleMode(true);mockDrain(100000);assert(S.unit=="EP" or S.unit=="pts" or S.unit=="HPS");for page=1,5 do E.navigate(page);sound("points "..page) end
S.toggleMode(false);mockDrain(100000);assert(S.unit=="HPS")
for _,c in ipairs({"","sacs","objectifs","combat","atelier","talents","preparation","boss","tenue","contexte solo","contexte raid","verdict 23006","role","stats","aide"}) do SlashCmdList.DELTASIM(c);mockDrain(100000);assert(not S.lastDrawError,c) end
mockEvent("PLAYER_LOGOUT")
'''
PARTS=("rules","numbers","mana","sides","coverage","screens")
if __name__=="__main__":
    import parallel
    wanted=[a for a in sys.argv[1:] if not a.startswith("-") and not a.endswith(".zip")]
    parallel.run("paladin_holy",[(name,()) for name in PARTS if not wanted or name in wanted])
    print("The Paladin who heals OK")
