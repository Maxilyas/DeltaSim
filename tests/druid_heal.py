"""The Druid who heals: what each of his heals gives and costs, the way he counts his mana, and what the player reads.

    python tests/druid_heal.py                  everything
    python tests/druid_heal.py rules screens    only these parts

What every healer shares is read by tests/heals.py, whose parts are played here with him. A number is the one of the spell row, or what was measured
in the game: EV-0274 and EV-0020 of docs/evidence in the reference, whose code heals nobody. How close whole fights are to those of real Druids is
measured by tests/heal_druid.py."""
import sys
import heals,modules
TOKEN,FAMILY="DRUID.restoration",7
WORDS=r'''
HT,RJ,R8,R1,RG,G6,G1,WG,W2,W1,SM,TQ,BL,IN,NS="Healing Touch","Rejuvenation","Rejuvenation (R8)","Rejuvenation (R1)","Regrowth","Regrowth (R6)","Regrowth (R1)","Wild Growth","Wild Growth (R2)","Wild Growth (R1)","Swiftmend","Tranquility","Bloom","Innervate","Nature's Swiftness"
function worn(slot,id) return function(p) p.equipment[slot]=id end end
function set(id,n) return function(p) p.sets[id]=n end end
-- One heal alone, on somebody who has nothing: the others are taken out of the list.
function without(names,play)
 local keep={};for _,name in ipairs(names) do keep[name]=true end
 local H=D.healer;local paces=H.paces
 H.paces=function(options) for i=#options,1,-1 do local one=options[i];if not keep[one.spell.name] or one.family=="again" then table.remove(options,i) end end;return paces(options) end
 local ok,out=pcall(play);H.paces=paces;assert(ok,out);return out
end
function alone(seconds,how,...) how.rich=how.rich~=false;return without({...},function() return play(bare(seconds,how)) end) end
-- The share of its casts that Clearcasting made free, over many fights.
function free(name,how)
 local n,k=0,0;how.rich=true
 without({name},function() E.trace={cast=function(_,what,cost) if what==name then n=n+1;if cost==0 then k=k+1 end end end};E.Run(bare(120,how),300,3);E.trace=nil end)
 return k/n
end
'''
RULES={
"heals over time":r'''
-- Points of a tick and the share of his healing power, three seconds apart; a low rank keeps a tenth of its share at level 60 (EV-0274, EV-0243).
for _,q in ipairs({{RJ,161,.2,4,335},{R8,94,.2,4,235},{R1,8,.02,4,25}}) do
 local log=alone(13,{power=500},q[1]);local list=only(log.landed,q[1])
 assert(#list==q[4],q[1].." "..#list);for j,e in ipairs(list) do near(e.amount,q[2]+q[3]*500,q[1]);if j>1 then near(e.t-list[j-1].t,3,"a tick",1e-3) end end
 near(only(log.cast,q[1])[1].cost,q[5],q[1])
end
-- Regrowth heals at once, then seven times.
for _,q in ipairs({{RG,1021,.286,142,.071,525},{G6,527.5,.286*.95,68,.071*.95,305},{G1,96,.0286,13,.0071,70}}) do
 local log=alone(24,{power=500},q[1]);local list=only(log.landed,q[1])
 assert(#list>=8,q[1].." "..#list);near(list[1].amount,q[2]+q[3]*500,q[1].." at once");for j=2,8 do near(list[j].amount,q[4]+q[5]*500,q[1].." tick") end
 near(only(log.cast,q[1])[1].cost,q[6],q[1]);near(list[1].t,2,"its cast",.01)
end
''',
"his talents":r'''
-- Gift of Nature on what heals at once and on ticks, Genesis on ticks alone, Improved Rejuvenation; Nature's Splendor: one tick more, or two.
local all={giftOfNature=5,genesis=5,improvedRejuvenation=3,naturesSplendor=1,naturesMajesty=2}
local log=alone(16,{power=500,talents=all},RJ);local list=only(log.landed,RJ);assert(#list==5);near(list[1].amount,1.1*1.1*1.15*261,RJ)
log=alone(30,{power=500,talents=all},RG);list=only(log.landed,RG);assert(#list>=10);near(list[1].amount,1.1*(1021+143),RG);near(list[2].amount,1.21*(142+35.5),RG.." tick")
-- Improved Regrowth: fifty points more of critical strike, on its ticks too. A critical heal gives half as much again.
local n,k=0,0
without({RG},function() E.trace={landed=function(_,_,amount) n=n+1;if amount>1.4*(1021+143) or amount<400 and amount>1.4*177.5 then k=k+1 end end};E.Run(bare(120,{power=500,rich=true,talents={improvedRegrowth=5},change=function(p) p.spellCrit=10 end}),100,3);E.trace=nil end)
assert(math.abs(k/n-.6)<.02,k/n)
near(1.5*(1021+143),only(alone(24,{power=500,crit=true},RG).landed,RG)[1].amount,"critical")
-- Naturalist: half a second off Healing Touch and Wild Growth, never off Regrowth. Tranquil Spirit: a tenth of the price.
log=alone(30,{power=500,talents={naturalist=5,tranquilSpirit=5}},HT);list=only(log.cast,HT);near(list[3].t-list[2].t,3,HT);near(list[1].cost,.9*755,HT)
near(only(log.landed,HT)[1].amount,1946.4+500,HT)
''',
"Bloom":r'''
-- All of his Spirit when the last tick has come, and nothing of a talent; nothing for one that was renewed before.
local log=alone(40,{power=500,talents={bloom=1,giftOfNature=5,genesis=5}},RJ);local list=only(log.landed,BL)
local spirit=bare(10,{talents={bloom=1}}).spirit
assert(#list==3,#list);for j,e in ipairs(list) do near(e.amount,spirit,BL);near(e.t,only(log.landed,RJ)[4*j].t,"with the last tick",1e-3) end
assert(#only(alone(40,{power=500},RJ).landed,BL)==0)
''',
"Swiftmend":r'''
-- All that the bigger of the two would heal, with the whole share of his healing power whatever the rank, and nothing is taken away. A fifth of his bare mana.
local mend={swiftmend=1,naturesSplendor=1}
local log=alone(40,{power=500,talents=mend},RJ,SM);local list=only(log.landed,SM);near(list[1].amount,5*(161+100),SM);near(only(log.cast,SM)[1].cost,249,"its price")
near(only(log.cast,SM)[2].t-only(log.cast,SM)[1].t,15,"its cooldown",.3);assert(#only(log.landed,RJ)>=12)
near(only(alone(20,{power=500,talents=mend},R1,SM).landed,SM)[1].amount,5*(8+100),"on the first rank")
near(only(alone(20,{power=500,talents=mend},RG,SM).landed,SM)[1].amount,9*(142+35.5),"on a Regrowth")
assert(#only(alone(20,{power=500,talents=mend},HT,SM).cast,SM)==0,"on nobody")
''',
"Wild Growth and Tranquility":r'''
-- Seven heals on the five of his group, each of them smaller by a seventh of the number of its row; six seconds between two of them.
local five={group=5}
for _,q in ipairs({{WG,97,1050},{W2,70.4,755},{W1,48,550}}) do
 local log=alone(14,{power=500,talents={wildGrowth=1},options=five,change=function(p) p.spellCrit=0 end},q[1]);local list=only(log.landed,q[1])
 assert(#list>=7);for j=1,7 do near(list[j].amount,5*(q[2]*(1+(4-j)/7)+33),q[1].." "..j);if j>1 then near(list[j].t-list[j-1].t,1,"a second",1e-3) end end
 local cast=only(log.cast,q[1]);near(cast[1].cost,q[3],q[1]);near(cast[2].t-cast[1].t,9,"cast and cooldown",.3)
end
local log=alone(200,{power=500,talents={improvedTranquility=2,giftOfNature=5,genesis=5},options=five,change=function(p) p.spellCrit=0 end},TQ);local list=only(log.landed,TQ)
near(list[1].amount,5*1.1*(285+33.5),TQ);assert(#list%5==0);near(list[2].t-list[1].t,2,"two seconds",1e-3);near(only(log.cast,TQ)[2].t-only(log.cast,TQ)[1].t,120,"every two minutes",.5)
''',
"Omen of Clarity":r'''
-- Twice a minute for the time of the cast, once in ten seconds; Wild Growth asks for each of the five (EV-0020). The next heal is free, whatever it is.
-- A tenth of a minute without another, so a Healing Touch of three seconds and a half: one in ten and a half; a Wild Growth out of three and a half.
local touch,wild,far=free(HT,{power=500}),free(WG,{power=500,talents={wildGrowth=1},options={group=5}}),free(RG,{power=500})
assert(math.abs(touch-.0946)<.008 and math.abs(wild-.29)<.02 and far==0,touch.." "..wild.." "..far) -- it waits fifteen seconds, a Regrowth twenty-one
''',
"his mana":r'''
-- A short fight is all strength. In a long one, lower ranks and what gives the most for its mana; the first rank of Rejuvenation for Bloom.
local b=M.preset(restoration,false,"Tauren");M.prepareRaid(b,true)
local function casts(seconds,group) local x=M.copy(b);x.options.group=group;local p=M.build(x,{duration=seconds,durationVariation=0});p.durationVariation=0;return play(p,3) end
local short,long=casts(45),casts(300)
assert(#only(short.cast,HT)>=8 and #only(long.cast,HT)/300<.6*#only(short.cast,HT)/45,#only(short.cast,HT).." "..#only(long.cast,HT))
local five=casts(300,5);assert(#only(five.cast,RG)+#only(five.cast,G6)>30 and #only(five.cast,R1)>30 and #only(casts(45,5).cast,R1)<=5,#only(five.cast,R1))
-- One Innervate, under a fifth of his mana, unless he gives it.
assert(#only(five.cast,IN)==1);b.options.innervate="gift";assert(#only(casts(300,5).cast,IN)==0);b.options.innervate=nil
-- The dearest pace first, then less and less mana, down to nothing.
local H,kept=D.healer,nil;local paces=H.paces;H.paces=function(o) kept=paces(o);return kept end;casts(60,5);H.paces=paces
assert(#kept>20 and kept[#kept].burn<20);for j=2,#kept do assert(kept[j].burn<=kept[j-1].burn+1e-9 and kept[j].price>kept[j-1].price) end
''',
"his pieces":r'''
-- Five idols: seconds off Swiftmend, a twentieth more for a Regrowth on who bears a Rejuvenation, Healing Touch faster or giving mana back.
local mend={swiftmend=1,naturesSplendor=1}
local function gap(id,...) local list=only(alone(60,{power=500,talents=mend,change=id and worn(18,id)},...).cast,SM);return list[3].t-list[2].t end
near(gap(279250,RJ,SM),12,"Idol of Swiftness",.4);near(gap(272429,RJ,SM),14,"Idol of Synthesis, one heal",.4);near(gap(272429,RJ,RG,SM),13,"Idol of Synthesis, two",.6)
local list=only(alone(40,{power=500,change=worn(18,22398)},RJ,RG).landed,RG);local most,least=0,1e9;for _,e in ipairs(list) do if e.amount>800 then most,least=math.max(most,e.amount),math.min(least,e.amount) end end
near(most,1.05*(1021+143),"Idol of Rejuvenation")
list=only(alone(30,{power=500,talents={naturalist=5},change=worn(18,22399)},HT).cast,HT);near(list[3].t-list[2].t,2.85,"Idol of Health",.01)
local log=alone(30,{power=500,change=worn(18,23004)},HT);local n=0;for _,e in ipairs(log.gain) do if math.abs(e.amount-25)<.01 then n=n+1 end end;assert(n==#only(log.cast,HT),n)
-- The Dreamwalker: three in a hundred off the price, and three tenths of it back for a critical Healing Touch. The Grovekeeper: Swiftmend three seconds sooner.
near(only(alone(13,{power=500,change=set(521,4)},RJ).cast,RJ)[1].cost,.97*335,"four pieces")
log=alone(30,{power=500,crit=true,change=set(521,8)},HT);n=0;for _,e in ipairs(log.gain) do if math.abs(e.amount-.3*755)<.01 then n=n+1 end end;assert(n==#only(log.landed,HT),"eight pieces "..n)
local soon=only(alone(60,{power=500,talents=mend,change=set(2112,5)},RJ,SM).cast,SM);near(soon[3].t-soon[2].t,12,"five pieces",.4)
''',
}
def rules():
    vm=heals.session(TOKEN);vm.execute(WORDS)
    for name,code in RULES.items():vm.execute(code,name=name)
    print("Rules:",len(RULES),"of them, one fight each, event by event: "+", ".join(RULES)+" OK")
def numbers():
    # Nature's Swiftness takes the time of one heal alone. Two lines are for the ticks of a Regrowth, which its fight raises apart. The masks of the rows
    # name Swiftmend and Tranquility for Gift of Nature, and Swiftmend for Genesis: in the game neither moves for them (EV-0274).
    regrowth=("regrowth","regrowthSix","regrowthOne")
    heals.numbers(TOKEN,"druid",FAMILY,frozenset(),("naturesSwiftness",*((key,name) for key in regrowth for name in ("giftOfNature","genesis")),("swiftmend","giftOfNature"),("swiftmend","genesis"),("tranquility","giftOfNature")),("moonkinForm",))
def mana():heals.mana(TOKEN,20) # with Healing Touch alone, his mana is gone in half a minute
def coverage():heals.coverage(TOKEN)
def sides():
    """Four roles that fight, two engines: whatever the way he goes from one to another in one session, each comes back as it was."""
    vm=modules.load("DRUID")
    vm.execute(r'''
local M,class=DeltaSimProfiles,DeltaSimClasses.active
local at={};for i,b in ipairs(class.builds) do at[b.role]=at[b.role] or i end
local function run(role)
 if class.combat.turn then class.combat.turn(false) end -- as DeltaSim/Roles.lua does it
 DeltaSimStage.play(role);if class.combat.turn and (role=="restoration" or role=="bear") then class.combat.turn(role=="restoration" or DeltaSim.roles.find("bear")) end
 local b=M.preset(at[role],true,"NightElf");M.prepareRaid(b,true);return DeltaSimEngine.Run(M.build(b,{duration=60,durationVariation=5}),30,9).dps,b
end
local first,sheets={},{}
for _,role in ipairs({"balance","restoration","cat"}) do first[role],sheets[role]=run(role)
 assert(class.engine==(role=="cat" and "mana" or "caster"),tostring(class.engine))
end
assert(first.restoration~=first.balance and sheets.restoration.consumes[249869] and not sheets.balance.consumes[249869] and not sheets.restoration.buffs.judgementOfWisdom)
for _,role in ipairs({"balance","cat","restoration","balance","restoration","cat","balance"}) do assert(run(role)==first[role],role) end
''',name="sides")
    print("Two engines: Balance, Restoration and the cat one after the other in every order, nothing left behind OK")
def screens():
    """Everything a level 60 Druid who heals opens: his answers in HPS, his habits, his page of WoWSims, and no word of damage."""
    import classes
    vm=classes.session("DRUID",60);vm.execute(heals.START%"restoration"+SCREENS,name="screens")
    again=classes.session("DRUID",60,vm.eval("serialize(DeltaSimDB)"))
    again.execute('start();assert(S.engine=="caster" and S.roles.now.key=="restoration" and S.measure=="heal" and S.unit=="HPS" and S.sheet.engine=="caster" and S.sheet.options.group==5)')
    classes.session("DRUID",60,'{language="en"}').execute(heals.START%"restoration"+heals.ENGLISH,name="english")
    vm=classes.session("DRUID",59)
    vm.execute('''
start();S.state.talentString=learn("restoration",59);dress(59);reread();assert(S.roles.now.key=="restoration" and not S.engine and not S.mana and not S.roles.early() and S.unit=="")
levelUp(60);settle();S.state.talentString=learn("restoration",60);reread();assert(S.engine=="caster" and S.unit=="HPS" and S.mana.heals and not S.ep)''',name="arrival")
    print("Pages of a level 60 Druid who heals: healing per second, five pages, five rooms, his habits, Balance, the cat, the bear and back, both languages OK")
SCREENS=r'''
for page=1,5 do E.navigate(page);sound("page "..page) end
for _,room in ipairs({"pieces","talents","prep","target","sets"}) do E.lab(room);sound("room "..room) end
for part=1,4 do E.settings=part;E.navigate(4);sound("settings "..part) end
-- A staff that helps: more strength, and his mana beside it.
local item=S.loot.parse(mockItem(266152));S.loot.calculate(item,60);mockDrain(200000)
local v=S.verdict.current(item);local row=v.rows[1]
assert(row.unit=="HPS" and row.delta>row.margin and #row.beside==2 and row.beside[1].word=="spell" and row.beside[1].delta>30 and row.beside[2].word=="lasts",serialize(row))
-- What only serves who strikes is worth nothing here, what nobody counts is said, and an idol says what it does.
local M=DeltaSimProfiles
assert(M.partialItem(266153) and M.partialItem(8346) and not M.partialItem(867) and not M.partialItem(22398))
for _,id in ipairs({22398,22399,23004,272429,279250}) do assert(S.texts["relic."..id] and DeltaSimEffectInfo.tips[id]==S.texts["relic."..id],id) end
E.navigate(3);S.simulate(false,true,true);mockDrain(200000)
local m,one,top=S.essentialModel().fight,S.results.dps,0
for _,x in ipairs(m.bars) do top=top+x.value end
assert(math.abs(top/one-1)<.02,top.." "..one)
assert(#m.weights.rows==4 and m.note:find(S.text("fight.noteHeal"),1,true),tostring(m.note))
-- The "?" beside an answer says that no simulator heals with him, and what stands in its place.
assert(S.verdict.origin(row):find("Aucun simulateur de référence",1,true) and S.verdict.origin(row):find("sur 168 combats",1,true),S.verdict.origin(row))
for _,name in ipairs({"Healing Touch","Rejuvenation","Rejuvenation (R8)","Rejuvenation (R1)","Regrowth","Regrowth (R6)","Regrowth (R1)","Wild Growth","Wild Growth (R2)","Wild Growth (R1)","Swiftmend","Tranquility","Bloom","Innervate"}) do assert(S.mana.icon(name,S.sheet) and S.texts["source."..name:gsub(" %(R%d%)","")],name) end
local seen={};for _,x in ipairs(W.rooms.target.switches()) do seen[#seen+1]=x.key end
assert(table.concat(seen," ")=="group innervate bookRejuvenation bookHealingTouch",table.concat(seen," "))
W.change(function(x) x.options.group=5;x.options.bookRejuvenation=true end);mockDrain(200000);if not S.results then S.simulate(false,true,true);mockDrain(200000) end;assert(S.results.dps>one);sound("a group")
assert(S.mana.icon("Rejuvenation",S.sheet)==25299)
E.lab("target");sound("room of a group")
S.search.start("habits");mockDrain(400000);sound("best habits");assert(S.search.found("habits"),"no answer about habits")
E.lab("talents");W.rooms.talents.show("best");S.search.start("talents");mockDrain(400000);sound("best talents");assert(S.search.found("talents"),"no answer about talents")
W.rooms.talents.show("models");sound("known builds");W.rooms.talents.show("trees")
E.lab("sets");W.rooms.sets.view="best";S.planner.run();mockDrain(400000);sound("best outfit");W.rooms.sets.view="list"
local copied=S.exchange.decode(S.exchange.fight(S.sheet,DeltaSimDB));assert(copied.player.restorationDruid and not copied.player.balanceDruid)
-- The three other roles of the class, and back: their own numbers, words and habits.
local own=S.sheet.options.group
for _,o in ipairs({{"balance","caster","balanceDruid","DPS"},{"cat","mana","feralCatDruid","DPS"},{"bear","mana","feralBearDruid"},{"balance","caster","balanceDruid","DPS"}}) do
 R.choose(o[1]);mockDrain(200000)
 assert((not o[4] or S.unit==o[4]) and S.unit~="HPS" and S.engine==o[2] and S.sheet.engine==o[2] and S.measure~="heal" and not S.mana.heals and S.text("fight.from")~=S.texts["fight.from.heal"],o[1].." "..S.unit.." "..tostring(S.engine))
 assert(S.exchange.decode(S.exchange.fight(S.sheet,DeltaSimDB)).player[o[3]],o[3])
 for _,x in ipairs(W.rooms.target.switches()) do assert(x.key~="group" and x.key~="bookRejuvenation",x.key) end
 R.choose(nil);mockDrain(200000)
 assert(S.unit=="HPS" and S.measure=="heal" and S.mana.heals and S.engine=="caster" and S.sheet.engine=="caster" and S.sheet.options.group==own,o[1].." and back "..tostring(S.sheet.options.group))
end
S.toggleMode(true);mockDrain(100000);assert(S.unit=="EP" or S.unit=="pts" or S.unit=="HPS");for page=1,5 do E.navigate(page);sound("points "..page) end
S.toggleMode(false);mockDrain(100000);assert(S.unit=="HPS")
for _,c in ipairs({"","sacs","objectifs","combat","atelier","talents","preparation","boss","tenue","contexte solo","contexte raid","verdict 22398","role","stats","aide"}) do SlashCmdList.DELTASIM(c);mockDrain(100000);assert(not S.lastDrawError,c) end
mockEvent("PLAYER_LOGOUT")
'''
PARTS=("rules","numbers","mana","sides","coverage","screens")
if __name__=="__main__":
    import parallel
    wanted=[a for a in sys.argv[1:] if not a.startswith("-") and not a.endswith(".zip")]
    parallel.run("druid_heal",[(name,()) for name in PARTS if not wanted or name in wanted])
    print("The Druid who heals OK")
