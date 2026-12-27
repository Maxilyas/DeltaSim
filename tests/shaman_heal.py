"""The Shaman who heals: what each of his heals gives and costs, the way he casts them, and what the player reads.

    python tests/shaman_heal.py                  everything
    python tests/shaman_heal.py rules screens    only these parts

What every healer shares is read by tests/heals.py, whose parts are played here with him. A number is the one of the spell row, or of the Go
code of the pinned revision, whose file is named beside it. How close whole fights are to those of WoWSims is measured by tests/heal_shaman.py."""
import sys
import heals,modules
TOKEN,FAMILY="SHAMAN.restoration",11
WORDS=r'''
HW,H8,LW,CH,RT,R2,ST,SP,TI,WS,NS="Healing Wave","Healing Wave (R8)","Lesser Healing Wave","Chain Heal","Riptide","Riptide (R2)","Healing Stream Totem","Mana Spring Totem","Mana Tide Totem","Water Shield","Nature's Swiftness"
quick={improvedHealingWave=5}
function gap(log,name) local list=only(log.cast,name);assert(#list>=3,name.." "..#list);return list[3].t-list[2].t end
function worn(slot,id) return function(p) p.equipment[slot]=id end end
function set(id,n) return function(p) p.sets[id]=n end end
'''
RULES={
"the heals":r'''
-- Points at level 60 and the share of his healing power. With all the mana that he wants, the heal that gives the most each second: Lesser
-- Healing Wave without any talent, Healing Wave once its talent makes it shorter, Chain Heal for a group. The eighth rank when his mana has to last.
local function all(log,name,want,cost) local list=only(log.landed,name);assert(#list>=9,name.." "..#list);for _,e in ipairs(list) do near(e.amount,want,name) end;near(only(log.cast,name)[1].cost,cost,name) end
all(play(bare(30,{rich=true,power=300})),LW,820+.429*300,380)
all(play(bare(30,{rich=true,power=300,talents=quick})),HW,1366+.857*300,560)
all(play(bare(30,{rich=true,power=300,talents=quick,options={bookHealingWave=true}})),HW,1615+.857*300,620)
all(play(bare(300,{power=600,talents=quick})),H8,995.5+.857*600,440)
-- A critical heal gives half as much again (sim/core/spell_outcome.go).
all(play(bare(30,{rich=true,crit=true,power=300,talents=quick})),HW,1.5*(1366+.857*300),560)
''',
"clocks and prices":r'''
near(gap(play(bare(30,{rich=true})),LW),1.5,LW);near(gap(play(bare(30,{rich=true,power=300,talents=quick})),HW),2.5,HW)
near(gap(play(bare(30,{rich=true,power=300,talents={improvedHealingWave=5,purification=5}})),HW),2,"Purification")
near(only(play(bare(30,{rich=true,power=300,talents={improvedHealingWave=5,tidalFocus=5}})).cast,HW)[1].cost,.9*560,"Tidal Focus")
''',
"Purification, Healing Way, Mental Quickness":r'''
local one=only(play(bare(30,{rich=true,power=300,talents={improvedHealingWave=5,purification=5,healingWay=3}})).landed,HW)[1];near(one.amount,1.25*1.10*(1366+.857*300),HW)
local a,b=bare(10),bare(10,{talents={mentalQuickness=2}});near(b.sp-a.sp,.3*b.intellect,"Mental Quickness",1e-3)
''',
"Chain Heal":r'''
-- Half of it on the second person, a quarter on the third, three at most (chain_heal.go); half as much again for all of them on who bears a
-- Riptide, which stays there (riptide.go). For one person he leaves it aside.
local function group(talents) local log=play(bare(40,{rich=true,power=1500,talents=talents,options={group=5}}));return only(log.landed,CH),log end
local list=group({});assert(#list%3==0 and #list>=30);for j,share in ipairs({1,.5,.25,1}) do near(list[j].amount,share*(506.5+.714*1500),"jump "..j) end
local list,log=group({riptide=1});for j=1,3 do near(list[j].amount,1.5*({1,.5,.25})[j]*(506.5+.714*1500),"on a Riptide, jump "..j) end
assert(#only(log.cast,RT)>=3 and #only(log.landed,RT)>=10);for _,e in ipairs(list) do assert(e.amount>1.4*.25*(506.5+.714*1500)) end
near(only(log.cast,CH)[3].t-only(log.cast,CH)[2].t,2.5,CH)
assert(#only(play(bare(30,{rich=true,power=600})).cast,CH)==0)
''',
"Riptide":r'''
-- Five ticks, three seconds apart, eight seconds between two casts whatever the rank; two ranks stay on one person (EV-0281).
local log=play(bare(100,{power=600,talents={improvedHealingWave=5,riptide=1}}));local drops,casts=only(log.landed,RT),{}
near(drops[1].amount,161+.2*600,RT);near(only(log.landed,R2)[1].amount,115+.2*600,R2);near(drops[2].t-drops[1].t,3,"a tick",1e-3)
near(only(log.cast,RT)[1].cost,230,RT);near(only(log.cast,R2)[1].cost,180,R2)
for _,e in ipairs(log.cast) do if e.name:find("^Riptide") then casts[#casts+1]=e.t end end
assert(#casts>=8);for i=2,#casts do assert(casts[i]-casts[i-1]>=8-1e-6) end
''',
"Water Shield":r'''
-- Three globes: a critical heal takes one and gives back 2 % of his mana, once every three seconds and a half. He puts it back when his mana counts.
local log=play(bare(20,{rich=true,crit=true,talents={improvedHealingWave=5,waterShield=1}}));near(#log.gain,3,"globes");near(log.gain[1].amount,2e5,"2 %")
for i=2,3 do assert(log.gain[i].t-log.gain[i-1].t>=3.5-1e-6) end;assert(#only(log.cast,WS)==0)
log=play(bare(20,{rich=true,crit=true,talents={improvedHealingWave=5,waterShield=1},change=worn(18,23200)}));near(#log.gain,4,"Totem of Sustaining")
local long=play(bare(300,{crit=true,power=600,talents={improvedHealingWave=5,waterShield=1}}));local shields=#only(long.cast,WS);assert(shields>=2 and #long.gain>3*shields and #long.gain<=3*shields+3,shields.." "..#long.gain)
''',
"his totems of water":r'''
-- Mana Spring before the fight; Mana Tide takes its place for twelve seconds, then Mana Spring stands again (totems.go).
local log=play(bare(120,{power=600,talents={improvedHealingWave=5,manaTideTotem=1},change=function(p) p.mana=6000 end}));local first=log.cast[1]
assert(first.name==SP and first.t<0);near(first.cost,100,SP)
local tide=only(log.cast,TI);assert(#tide==1);local back=only(log.cast,SP)[2];assert(back.t>=tide[1].t+12 and back.t<tide[1].t+16,back.t.." "..tide[1].t)
assert(#only(play(bare(60,{rich=true,talents={manaTideTotem=1}})).cast,TI)==0)
-- Healing Stream: each two seconds on the five of his group.
log=play(bare(60,{rich=true,power=600,options={group=5,waterTotem="stream"},change=function(p) p.spellCrit=0 end}));assert(log.cast[1].name==ST and #only(log.cast,SP)==0)
near(log.r.abilities[ST].dps,5*(11+.022*600)/2,ST,.04)
''',
"Nature's Swiftness":r'''
-- The next heal takes no time, once every three minutes, when he gives everything.
local log=play(bare(200,{rich=true,power=300,talents={improvedHealingWave=5,naturesSwiftness=1}}));local list=only(log.cast,NS)
assert(#list==2 and list[2].t-list[1].t>=180);near(only(log.landed,HW)[1].t,list[1].t,"at once",.01);near(only(log.landed,HW)[2].t-list[1].t,4,"the next one takes its time",.01)
assert(#only(play(bare(30,{rich=true,power=1500,talents={naturesSwiftness=1},options={group=5}})).cast,CH)>=10)
''',
"his way of counting":r'''
-- A short fight is all strength. In a long one the heals that give the most for their mana, and a Riptide each time that it can go.
local b=M.preset(restoration,false,"Troll");M.prepareRaid(b,true)
local function casts(seconds,group) local x=M.copy(b);x.options.group=group;local p=M.build(x,{duration=seconds,durationVariation=0});p.durationVariation=0;return play(p,3) end
local short,long=casts(20),casts(300)
assert(#only(short.cast,HW)>=7 and #only(short.cast,H8)==0 and #only(long.cast,H8)>#only(long.cast,HW),#only(short.cast,HW).." "..#only(long.cast,H8))
assert(#only(long.cast,RT)+#only(long.cast,R2)+#only(long.cast,"Riptide (R1)")>20)
local five=casts(300,5);assert(#only(five.cast,CH)+#only(five.cast,"Chain Heal (R2)")>2*(#only(five.cast,HW)+#only(five.cast,H8)))
''',
"his pieces":r'''
-- Seven relics, a claw, a necklace, boots, a trinket, and the sets that change a price or a clock.
local function lesser(how) how=how or {};how.rich,how.power=true,300;local log=play(bare(30,how));return only(log.landed,LW)[1].amount,log end
near(lesser({change=worn(18,22396)})-lesser(),80,"Totem of Life")
local _,log=lesser({change=worn(18,23005)});near(#log.gain,#only(log.landed,LW),"Totem of Flowing Water",.1);near(log.gain[1].amount,10,"its mana")
near(only(play(bare(30,{rich=true,power=300,talents=quick,change=worn(18,272431)})).cast,HW)[1].cost,.95*560,"Tidal Totem")
near(only(play(bare(200,{power=600,talents={riptide=1},change=worn(18,22345)})).cast,RT)[1].cost,.95*230,"Totem of Tides")
near(only(play(bare(30,{rich=true,power=300,talents=quick,change=worn(8,278238)})).cast,HW)[1].cost,.99*560,"Thornrot Treads",1e-3)
near(play(bare(30,{rich=true,change=worn(2,19609)})).cast[1].cost,80,"Unmarred Vision of Voodress")
-- Four in a hundred for Lesser Healing Wave, two for the claw: over many of them, with no other chance.
local function crits(slot,id) local n,k=0,0;for seed=1,12 do for _,e in ipairs(play(bare(200,{rich=true,change=function(p) p.spellCrit=0;if id then p.equipment[slot]=id end end}),seed).landed) do n=n+1;k=k+(e.critical and 1 or 0) end end;return 100*k/n end
local none,urgency,claw=crits(),crits(18,279249),crits(16,280605);assert(none<.5 and math.abs(urgency-4-none)<1.2 and math.abs(claw-2-none)<1,none.." "..urgency.." "..claw)
-- Dormant Heart of the Mountain: forty points of healing after each Healing Wave.
local heart=only(play(bare(30,{rich=true,power=300,talents=quick,change=worn(13,249473)})).landed,HW);near(heart[2].amount-heart[1].amount,.857*40,"Dormant Heart")
-- Chain Heal four tenths of a second faster, totems an eighth cheaper, Riptide a second sooner.
near(gap(play(bare(30,{rich=true,power=1500,options={group=5},change=set(501,5)})),CH),2.1,"five pieces")
near(play(bare(30,{rich=true,change=set(527,2)})).cast[1].cost,88,"two pieces")
local sooner=play(bare(100,{power=600,talents={improvedHealingWave=5,riptide=1},change=set(2109,5)}));local last,least=nil,99
for _,e in ipairs(sooner.cast) do if e.name:find("^Riptide") then if last then least=math.min(least,e.t-last) end;last=e.t end end;assert(least>=7-1e-6 and least<8,least)
''',
}
def rules():
    vm=heals.session(TOKEN);vm.execute(WORDS)
    for name,code in RULES.items():vm.execute(code,name=name)
    print("Rules:",len(RULES),"of them, one fight each, event by event: "+", ".join(RULES)+" OK")
def numbers():
    # Nature's Swiftness takes the time of one heal alone; a Riptide has no first heal for the first line of Purification to raise.
    heals.numbers(TOKEN,"shaman",FAMILY,frozenset(),("naturesSwiftness",*((key,"purification") for key in ("riptide","riptideTwo","riptideOne"))))
def mana():heals.mana(TOKEN)
def coverage():heals.coverage(TOKEN)
def sides():
    """Three roles that fight, two engines: whatever the way he goes from one to another in one session, each comes back as it was."""
    vm=modules.load("SHAMAN")
    vm.execute(r'''
local M,class=DeltaSimProfiles,DeltaSimClasses.active
local at={};for i,b in ipairs(class.builds) do at[b.role]=at[b.role] or i end
local function run(role)
 if role~="restoration" and class.combat.turn then class.combat.turn(false) end -- as DeltaSim/Roles.lua does it
 DeltaSimStage.play(role);if role=="restoration" then class.combat.turn(true) end
 local b=M.preset(at[role],true,"Troll");M.prepareRaid(b,true);return DeltaSimEngine.Run(M.build(b,{duration=60,durationVariation=5}),30,9).dps,b
end
local first,sheets={},{}
for _,role in ipairs({"elemental","restoration","enhancement"}) do first[role],sheets[role]=run(role)
 assert(class.engine==(role=="enhancement" and "mana" or "caster"),tostring(class.engine));assert((class.combat.heals or false)==(role=="restoration"),role)
end
assert(first.restoration~=first.elemental and sheets.restoration.consumes[249869] and not sheets.enhancement.consumes[249869] and not sheets.restoration.buffs.judgementOfWisdom)
for _,role in ipairs({"elemental","enhancement","restoration","elemental","restoration","enhancement","elemental"}) do assert(run(role)==first[role],role) end
''',name="sides")
    print("Three roles, two engines: Elemental, Restoration and Enhancement one after the other in every order, nothing left behind OK")
def screens():
    """Everything a level 60 Shaman who heals opens: his answers in HPS, his habits, his page of WoWSims, and no word of damage."""
    import classes
    vm=classes.session("SHAMAN",60);vm.execute(heals.START%"restoration"+SCREENS,name="screens")
    again=classes.session("SHAMAN",60,vm.eval("serialize(DeltaSimDB)"))
    again.execute('start();assert(S.engine=="caster" and S.roles.now.key=="restoration" and S.measure=="heal" and S.unit=="HPS" and S.sheet.engine=="caster" and S.sheet.options.group==5)')
    classes.session("SHAMAN",60,'{language="en"}').execute(heals.START%"restoration"+heals.ENGLISH,name="english")
    vm=classes.session("SHAMAN",59)
    vm.execute('''
start();S.state.talentString=learn("restoration",59);dress(59);reread();assert(S.roles.now.key=="restoration" and not S.engine and not S.mana and not S.roles.early() and S.unit=="")
levelUp(60);settle();S.state.talentString=learn("restoration",60);reread();assert(S.engine=="caster" and S.unit=="HPS" and S.mana.heals and not S.ep)''',name="arrival")
    print("Pages of a level 60 Shaman who heals: healing per second, five pages, five rooms, his habits, Elemental, Enhancement and back, both languages OK")
SCREENS=r'''
for page=1,5 do E.navigate(page);sound("page "..page) end
for _,room in ipairs({"pieces","talents","prep","target","sets"}) do E.lab(room);sound("room "..room) end
for part=1,4 do E.settings=part;E.navigate(4);sound("settings "..part) end
-- A mace that helps: more strength, and his mana beside it.
local item=S.loot.parse(mockItem(21839));S.loot.calculate(item,60);mockDrain(200000)
local v=S.verdict.current(item);local row=v.rows[1]
assert(row.unit=="HPS" and row.delta>row.margin and #row.beside==2 and row.beside[1].word=="spell" and row.beside[1].delta>50 and row.beside[2].word=="lasts",serialize(row))
-- What only serves who strikes is worth nothing here, what nobody counts is said, and a relic says what it does.
local M=DeltaSimProfiles
assert(M.partialItem(266153) and M.partialItem(8346) and not M.partialItem(867) and not M.partialItem(22396))
for _,id in ipairs({22345,22396,23005,272431,279249,23200,249398,280605}) do assert(S.texts["relic."..id] and DeltaSimEffectInfo.tips[id]==S.texts["relic."..id],id) end
E.navigate(3);S.simulate(false,true,true);mockDrain(200000)
local m,one,top=S.essentialModel().fight,S.results.dps,0
for _,x in ipairs(m.bars) do top=top+x.value end
assert(math.abs(top/one-1)<.02,top.." "..one)
assert(#m.weights.rows==4 and m.note:find(S.text("fight.noteHeal"),1,true),tostring(m.note))
-- The "?" beside an answer says that nobody published his outfit.
assert(S.verdict.origin(row):find("n’a pas de tenue",1,true),S.verdict.origin(row))
for _,name in ipairs({"Healing Wave","Healing Wave (R8)","Lesser Healing Wave","Chain Heal","Chain Heal (R2)","Riptide","Riptide (R2)","Riptide (R1)","Healing Stream Totem"}) do assert(S.mana.icon(name,S.sheet) and S.texts["source."..name:gsub(" %(R%d%)","")],name) end
local seen={};for _,x in ipairs(W.rooms.target.switches()) do seen[#seen+1]=x.key end
assert(table.concat(seen," ")=="group waterTotem bookHealingWave",table.concat(seen," "))
W.change(function(x) x.options.group=5;x.options.bookHealingWave=true end);mockDrain(200000);if not S.results then S.simulate(false,true,true);mockDrain(200000) end;assert(S.results.dps>one);sound("a group")
assert(S.mana.icon("Healing Wave",S.sheet)==25357)
E.lab("target");sound("room of a group")
E.lab("talents");W.rooms.talents.show("best");S.search.start("talents");mockDrain(400000);sound("best talents");assert(S.search.found("talents"),"no answer about talents")
W.rooms.talents.show("models");sound("known builds");W.rooms.talents.show("trees")
E.lab("sets");W.rooms.sets.view="best";S.planner.run();mockDrain(400000);sound("best outfit");W.rooms.sets.view="list"
local copied=S.exchange.decode(S.exchange.fight(S.sheet,DeltaSimDB));assert(copied.player.restorationShaman and not copied.player.elementalShaman)
-- The two other roles of the class, and back: their own numbers, words and habits.
local own=S.sheet.options.group
for _,o in ipairs({{"elemental","caster","elementalShaman"},{"enhancement","mana","enhancementShaman"},{"elemental","caster","elementalShaman"}}) do
 R.choose(o[1]);mockDrain(200000)
 assert(S.unit=="DPS" and S.engine==o[2] and S.sheet.engine==o[2] and not S.measure and not S.mana.heals and S.text("fight.from")~=S.texts["fight.from.heal"] and S.text("origin.proof")==S.texts["origin.proof"],o[1].." "..S.unit.." "..tostring(S.engine))
 assert(S.exchange.decode(S.exchange.fight(S.sheet,DeltaSimDB)).player[o[3]],o[3])
 for _,x in ipairs(W.rooms.target.switches()) do assert(x.key~="group" and x.key~="waterTotem",x.key) end
 R.choose(nil);mockDrain(200000)
 assert(S.unit=="HPS" and S.measure=="heal" and S.mana.heals and S.engine=="caster" and S.sheet.engine=="caster" and S.sheet.options.group==own,o[1].." and back "..tostring(S.sheet.options.group))
end
S.toggleMode(true);mockDrain(100000);assert(S.unit=="EP" or S.unit=="pts" or S.unit=="HPS");for page=1,5 do E.navigate(page);sound("points "..page) end
S.toggleMode(false);mockDrain(100000);assert(S.unit=="HPS")
for _,c in ipairs({"","sacs","objectifs","combat","atelier","talents","preparation","boss","tenue","contexte solo","contexte raid","verdict 22396","role","stats","aide"}) do SlashCmdList.DELTASIM(c);mockDrain(100000);assert(not S.lastDrawError,c) end
mockEvent("PLAYER_LOGOUT")
'''
PARTS=("rules","numbers","mana","sides","coverage","screens")
if __name__=="__main__":
    import parallel
    wanted=[a for a in sys.argv[1:] if not a.startswith("-") and not a.endswith(".zip")]
    parallel.run("shaman_heal",[(name,()) for name in PARTS if not wanted or name in wanted])
    print("The Shaman who heals OK")
