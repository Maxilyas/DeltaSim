"""The whole window, one page and one room after the other: the commands that lead there, every text in
its box with the longest names, and one random stream whatever the player does. Nothing touches the game.
Add --zip <archive> to test a release, or the names of functions to run."""
import sys
import display,progression,scenarios,ui,workshop

# Anything that equips, buys, rolls, sends, or answers a quest is recorded, then stops the test.
GUARD="touched=nil\nfor _,name in ipairs({%s}) do if not name:find('_') then _G[name]=function() touched=name;error('The addon touched the game: '..name) end end end\n"%",".join('"%s"'%n for n in scenarios.FORBIDDEN)

GO='''
S,M=DeltaSim,DeltaSimProfiles
E,W,L,B,G,T,O,P=S.essential,S.workshop,S.loot,S.bench,S.goals,S.texts,S.outfit,S.planner
function go(text) SlashCmdList.DELTASIM(text);assert(not S.lastDrawError,text..": "..tostring(S.lastDrawError)) end
function at(page,room) assert(S.frame:IsShown() and E.page==page and (not room or W.room==room),"page "..E.page.." room "..W.room) end
function said(from) return table.concat(printed,"\\n",(from or 0)+1) end
'''
COMMANDS=GUARD+display.ROGUE_LOGIN+GO+'''
DeltaSimDB.iterations=60;DeltaSimDB.duration=15
local d=DeltaSimDB
local R=W.rooms.pieces
-- The first command of the session opens the window with a number on its way, whatever the page it names.
go("objectifs");at(2);assert(S.busy);mockDrain(60000);assert(S.results)
-- One check for each word of the help line. The line itself says which words must be here.
local checks={
 ["/dsim"]=function() S.frame:Show();go("");assert(not S.frame:IsShown());go("");assert(S.frame:IsShown()) end,
 sacs=function() go("sacs");at(1);assert(L.source==1 and #L.bags==5) end,
 objectifs=function() go("objectifs");at(2) end,
 combat=function() E.navigate(3);E.face("past");go("combat");at(3);assert(not E.real and not E.past) end,
 bilan=function() go("bilan");at(3);assert(E.real and seen(T["real.title"]));go("combat");assert(not E.real) end,
 progression=function() go("progression");at(3);assert(E.past and seen(T["history.title"]));go("bilan");assert(E.real and not E.past);go("progression");go("combat");assert(not E.past) end,
 atelier=function() go("atelier");at(5,"pieces") end,
 talents=function()
  go("talents");at(5,"talents")
  local code=DeltaSimPresets[1].code
  go("talents "..code);assert(DeltaSimCharacter.TalentString(S.live.talents)==code and S.state.talentString==code)
  local n=#printed;go("talents 999");assert(#printed==n+1 and S.state.talentString==code)
  go("talents auto");assert(not S.state.talentString);S.state.talentString=DeltaSimPresets[3].code;S.restore()
 end,
 preparation=function() go("preparation");at(5,"prep") end,
 boss=function() go("boss");at(5,"target") end,
 tenue=function() go("tenue");at(5,"sets");assert(W.rooms.sets.view=="best" and seen(T["best.title"])) end,
 favoris=function() S.state.wishes={[17068]=true};R.query="zzz";go("favoris");at(5,"pieces");assert(R.aspect=="item" and #R.rows>0);for _,q in ipairs(R.rows) do assert(q.id==17068) end;R.filter="all" end,
 reglages=function() go("reglages");at(4) end,
 contexte=function()
  for _,q in ipairs({{"solo","solo"},{"donjon","dungeon"},{"raid","raid"}}) do go("contexte "..q[1]);assert(S.context.current().key==q[2]) end
  d.duration=33;S.changed();go("contexte solo");go("contexte perso");assert(S.context.current().key=="custom" and d.duration==33);d.duration=15;S.changed()
 end,
 verdict=function() local n=#printed;go("verdict "..mockItem(17068));mockDrain(60000);assert(said(n):find("DPS",1,true)) end,
 butin=function() go("butin "..mockItem(18821));mockDrain(60000);at(1);assert(L.source==2 and L.pick.id==18821 and L.pick.result.best);go("butin");at(1);assert(L.source==2) end,
 banque=function() go("banque");at(1);assert(L.source==3) end,
 quetes=function() go("quetes off");assert(d.questPopup==false);go("quetes on");assert(d.questPopup) end,
 oublis=function() go("oublis off");assert(d.reminders==false);go("oublis on");assert(d.reminders);go("oublis tout") end,
 auto=function() go("auto off");assert(not d.lootAuto);go("auto on");assert(d.lootAuto);go("auto");assert(not d.lootAuto);go("auto");assert(d.lootAuto);local n=#printed;go("auto peut-être");assert(#printed==n+1 and d.lootAuto);mockDrain(60000) end,
 run=function() S.stop();S.changed();local n=#printed;go("run");assert(S.busy or S.results,"a total that is known comes at once");mockDrain(60000);assert(S.results and said(n):find("DPS",1,true)) end,
 fresh=function() local seed=S.seed;go("fresh");assert(S.seed~=seed and S.busy);mockDrain(60000);assert(S.results) end,
 poison=function() go("poison mh dp4");assert(S.sheet.poisons.mh.kind=="DP" and S.sheet.poisons.mh.rank==4);go("poison oh ip6");assert(S.sheet.poisons.oh.kind=="IP");local n=#printed;go("poison mh zz9");go("poison xx ip6");assert(#printed==n+2 and S.sheet.poisons.mh.kind=="DP");go("poison mh auto");assert(not S.state.poisonMH) end,
 reset=function() W.change(function(b) M.equip(b,16,19019) end);S.stop();go("reset");assert(S.sheet.gear[16]==S.live.gear[16]) end,
 debug=function() local n=#printed;go("debug");assert(said(n):find("Talents ",1,true)) end,
}
local n=#printed
go("aide")
local help=said(n):gsub("|c%x%x%x%x%x%x%x%x",""):gsub("|r",""):gsub("^DeltaSim ","")
local words=0
for word in (help..", "):gmatch("([^%s,]+)[^,]*, ") do words=words+1;assert(checks[word],"nothing checks "..word);checks[word]();S.stop();checks[word.."!"]=true end
for word in pairs(checks) do assert(word:find("!$") or checks[word.."!"],word.." is not on the help line") end
assert(words>=25,words)
-- The words of older versions lead somewhere sensible.
for _,q in ipairs({{"expert",5,"pieces"},{"essentiel",1},{"up",2},{"ameliorations",2},{"modeles",5,"talents"},{"profils",5,"talents"},{"poids",3},{"weights",3},{"duos",5,"sets"},{"enchants",5,"pieces"},{"tenues",5,"sets"},{"personnage",1},{"réglages",4},{"préparation",5,"prep"},{"pièces",5,"pieces"},{"objectif",2},{"sac",1}}) do
 E.navigate(q[2]==4 and 1 or 4);go(q[1]);at(q[2],q[3]);S.stop()
end
go("modeles");assert(W.rooms.talents.models and seen(T["talent.modelsNote"]:sub(1,20)));go("enchants");assert(R.aspect=="enchant")
go("duos");assert(W.rooms.sets.view=="best")
n=#printed;go("affichage expert");assert(#printed==n+1 and said(n):find("/dsim",1,true),"an unknown word prints the help")
go("favori 19019");assert(S.insights.has(19019));go("favori 19019");assert(not S.insights.has(19019));n=#printed;go("perf");assert(#printed==n+1,"an error nobody was told: "..said(n))
S.auto.lastTipError="Auto.lua:1: a|b";n=#printed;go("perf");assert(#printed==n+2 and said(n):find("Tooltip|r   Auto.lua:1: a||b",1,true));S.auto.lastTipError=nil
-- In combat nothing opens and nothing changes.
S.stop();S.frame:Hide();local db=serialize(d);mockCombat=true
for word in pairs(checks) do n=#printed;SlashCmdList.DELTASIM(word=="/dsim" and "" or word:gsub("!$",""));assert(not S.frame:IsShown() and #printed==n+1 and not S.busy,word) end
mockCombat=false;assert(serialize(d)==db and not touched)
'''
# The same words for a character that has no simulation: the nearest page, never an error.
POOR=GO+'''
for _,word in ipairs({"","sacs","objectifs","combat","bilan","progression","atelier","talents","preparation","boss","tenue","favoris","reglages","butin","banque","run","fresh","debug","reset","expert","up","modeles","poids","duos","enchants","contexte raid","verdict 17068"}) do
 go(word);S.stop();S.Draw();assert(not S.lastDrawError,word)
 if word~="" and S.frame and S.frame:IsShown() then for i=1,10 do advance() end end
end
go("boss");at(5);assert(W.useful(W.room));go("tenue");at(5);assert(W.useful(W.room))
'''
def commands():
    vm=display.session(first=True)
    vm.execute(COMMANDS,name="commands")
    for token in ("HUNTER","PALADIN"):
        vm=display.session(token);vm.globals().useEP=True
        vm.execute(GUARD+display.CLASS_LOGIN+POOR+"assert(S.ep and engineCalls==0 and not touched)",name="commands in points")
    vm=display.session(first=True,level=27)
    vm.execute(GUARD+progression.SETUP+"worn=%s;mockBags[0]=%s;login()"%progression.GEAR["ROGUE",27]+POOR+"assert(engineCalls==0 and not touched)",name="commands at level 27")
    vm=display.session("MONK",first=True)
    vm.execute('mockEvent("ADDON_LOADED","DeltaSim");mockEvent("PLAYER_ENTERING_WORLD");for _,w in ipairs({"","atelier","sacs","expert"}) do SlashCmdList.DELTASIM(w) end;assert(not DeltaSim.frame and #printed>=4)')
    print("Commands: every word of the help line, those of older versions, in points, at level 27, in combat, another class OK")

STREAM=GUARD+'''
-- One fight at a time: a fight that ends must be the last one that started. A series thrown away never ends.
local fight,current=DeltaSimEngine.RunIteration,nil
mixed,fights=nil,0
DeltaSimEngine.RunIteration=function(c)
 local me={}
 current=me;fights=fights+1
 local r=fight(c)
 if current~=me then mixed=mixed or debug.traceback("two calculations share the random stream",2) end
 return r
end
'''+display.ROGUE_LOGIN.replace("duration=45","duration=15")+GO+'''
DeltaSimDB.iterations=60;DeltaSimDB.budget=3;DeltaSimDB.goalsAuto=true
local X,I=DeltaSimEngine,S.insights
local R=W.rooms.pieces
go("");local seed
local function frames(n) for i=1,n do advance() end end
local function sound(what)
 assert(not mixed,mixed)
 assert(not S.auto.lastError and not S.auto.lastTipError and not B.error and not G.error and not S.fight.lastError and not S.lastDrawError and not P.lastError and not touched,what)
end
-- A walk through every page and room, with the mouse on a piece, new loot, other bags, a fight in the game.
local random=2024
local function dice(n) random=(random*1103515245+12345)%2147483648;return math.floor(random/65536)%n+1 end
local bagged={mockItem(17068),mockItem(8250),mockItem(18821),mockItem(9492),mockItem(12590)}
local hovered={17068,19019,12590,18814,8250}
local doors={}
for page=1,4 do doors[#doors+1]=function() E.navigate(page) end end
for _,room in ipairs(W.order) do doors[#doors+1]=function() E.lab(room) end end
doors[#doors+1]=function() E.navigate(1);E.pickSlot(16) end
doors[#doors+1]=function() R.pick(({13,17,15})[dice(3)],dice(2)==1 and "item" or "enchant");E.lab("pieces") end
doors[#doors+1]=function() E.lab("prep");W.rooms.prep.part=({"group","drink","enemy"})[dice(3)] end
doors[#doors+1]=function() E.lab("talents");W.rooms.talents.models=dice(2)==1 or nil end
doors[#doors+1]=function() E.lab("target");W.rooms.target.where=dice(2)==1 or nil end
doors[#doors+1]=function() E.lab("sets");W.rooms.sets.view="best";if not P.running then P.run() end end
-- The outfit of another player in the list, and the way of the character: outfits that fight again.
local function other(changes) local o=M.copy(S.live.gear);for slot,id in pairs(changes) do o[slot]=id end;return o end
S.inspect.seen={{name="Kaelis",guid="Player-1-0002",gear=other({[16]=17068,[13]=11815,[3]=15058}),ench={[16]=1900},suffix={},miss={},read=17,bare=0}}
S.state.history={};for j,changes in ipairs({{[16]=12590},{[16]=19019},{[16]=12590,[13]=11815},{[3]=15058}}) do S.state.history[j]={at=j*7200-90000,o=S.exchange.pack({gear=other(changes),ench={},suffix={}})} end
doors[#doors+1]=function() E.lab("sets");W.rooms.sets.view,W.rooms.sets.key="list","setseenPlayer-1-0002" end
doors[#doors+1]=function() E.navigate(3);E.face("past") end
doors[#doors+1]=function() E.lab("talents");W.rooms.talents.show("best");S.search.start("talents") end
doors[#doors+1]=function() E.lab("target");W.rooms.target.tune=true;S.search.start("habits") end
local acts={
 function() GameTooltip:hover(mockItem(hovered[dice(#hovered)])) end,function() GameTooltip:Hide() end,
 function() if S.busy then S.stop() end;S.simulate(false,true,true) end,function() if S.busy then S.stop() end end,
 function() mockBags[0]={unpack(bagged,1,2+dice(3))};mockEvent("BAG_UPDATE_DELAYED") end,
 function() mockStart(700+dice(90),mockItem(({19019,18814,17068})[dice(3)]),20+dice(20)) end,
 function() for id in pairs(mockRolls) do mockEnd(id) end end,
 function() mockCombat=true;mockEvent("PLAYER_REGEN_DISABLED");frames(dice(3));mockCombat=false;mockEvent("PLAYER_REGEN_ENABLED");S.open() end,
 function() S.frame:Hide();frames(dice(3));S.open() end,
 function() local item=L.bags[dice(math.max(1,#L.bags))];if item then L.calculate(item,60) end end,
}
frames(30);seed=S.seed
for step=1,420 do
 if step%3==0 then acts[dice(#acts)]() else doors[(step*7+dice(3))%#doors+1]() end
 S.Draw();frames(dice(12));mockTime=mockTime+.2;sound("step "..step)
end
for id in pairs(mockRolls) do mockEnd(id) end;GameTooltip:Hide();mockBags[0]=bagged;mockEvent("BAG_UPDATE_DELAYED")
assert(S.seed==seed and fights>3000,fights)
-- Everything rests. What was measured in the middle of all this is what the engine gives alone.
local near=function(a,b,what) assert(math.abs(a-b)<1e-8,what..": "..a.." instead of "..b) end
-- fresh: the leaders of a search are measured on fights that did not choose them.
local function pair(ref,p,n,fresh) local luck=seed+(fresh and S.fresh or 0);local a,b=X.Run(ref,n,luck),X.Run(p,n,luck);local delta,margin=S.pairedDiff(a.samples,b.samples,n);return delta,margin,a.dps,b.dps end
local done={}
local function count(k) done[k]=(done[k] or 0)+1 end
go("objectifs");mockDrain(200000);sound("goals")
assert(G.ready)
for _,row in ipairs(G.rows) do
 local plan,jobs=L.plan(L.parse("item:"..row.item.id))
 for _,one in ipairs(plan.rows) do
  local v=row.values[one.slot]
  if v and one.index and v.fresh and not v.old and (done.goals or 0)<12 then
   local a,b=X.Run(jobs[1],v.n,seed+S.fresh),X.Run(jobs[one.index],v.n,seed+S.fresh)
   -- One slot, chosen by other fights: one comparison.
   local delta,margin=S.pairedDiff(a.samples,b.samples,v.n)
   near(v.delta,delta,row.item.name);near(v.margin,margin,row.item.name);near(v.dps,b.dps,row.item.name);count("goals")
  end
 end
end
for _,item in ipairs(L.bags) do
 local r,jobs=item.result,select(2,L.plan(item))
 for _,row in ipairs(r.rows) do if row.index then
  local delta,margin,base,dps=pair(jobs[1],jobs[row.index],r.n)
  near(row.delta,delta,item.name);near(row.dps,dps,item.name);near(r.dps,base,item.name);count("bags")
 end end
end
local function settings() local d=DeltaSimDB;return {duration=d.duration,durationVariation=d.durationVariation,target=M.copy(d.target),rates=M.copy(d.rates)} end
local function measured(name)
 S.Draw();mockDrain(200000);sound(name)
 local n=0
 for _,row in ipairs(B.rows) do
  local v=row.value
  if v and not v.same and v.n>=B.firm and n<5 then
   local b,f=M.copy(B.base),settings()
   if row.base then row.base(b,f) end
   local z,g=M.copy(b),M.copy(f);assert(not row.apply(z,g))
   local delta,margin=pair(M.build(b,f),M.build(z,g),v.n)
   near(v.delta,delta,name.." "..row.key);near(v.margin,margin,name.." "..row.key);n=n+1
  end
 end
 assert(n>=2,name.." "..n);count(name)
end
for _,q in ipairs({{"pieces",function() R.pick(16,"item") end},{"pieces",function() R.pick(15,"enchant") end},{"talents",function() W.rooms.talents.models=nil end},{"talents",function() W.rooms.talents.models=true end},
 {"prep",function() W.rooms.prep.part="group" end},{"prep",function() W.rooms.prep.part="drink" end},{"target",function() W.rooms.target.where=nil end}}) do
 E.lab(q[1]);q[2]();measured(q[1])
end
E.lab("sets");W.rooms.sets.view,W.rooms.sets.key="list","setseenPlayer-1-0002";measured("another outfit")
E.navigate(3);E.face("past");measured("the way")
-- The talents and the habits, alone after all that: the numbers of the engine for the sheet against each answer.
for _,q in ipairs({{"talents","talents",function() W.rooms.talents.show("best") end},{"target","habits",function() W.rooms.target.where,W.rooms.target.tune=nil,true end}}) do
 E.lab(q[1]);q[3]();S.Draw();mockDrain(200000);S.search.start(q[2]);mockDrain(400000);sound(q[2])
 for _,a in ipairs(S.search.found(q[2]).answers) do
  local z=M.copy(S.sheet);z.talents,z.options=a.talents,a.options
  near(a.delta,(pair(S.profile(),M.build(z,DeltaSimDB),a.n,true)),q[2].." "..a.name)
 end
end
E.lab("sets");W.rooms.sets.view="best";P.run();mockDrain(400000);sound("best")
local best=O.results[1]
near(best.delta,(pair(M.build(L.baseline(),DeltaSimDB),M.build(best.base,DeltaSimDB),best.n,true)),"best outfit")
go("combat");mockDrain(400000);sound("combat")
near(S.results.dps,X.Run(S.profile(),60,seed).dps,"the sheet")
for _,t in ipairs(S.fight.model().contexts) do
 local d=settings();d.customContext=DeltaSimDB.customContext
 if not t.on then S.context.write(d,t.key) end
 -- The chosen one shows what is worn with every fight played for it, in the window or behind it.
 assert(t.n>=60 and (t.on or t.n==60),t.label)
 near(t.value,X.Run(M.build(S.sheet,d),t.n,seed).dps,t.label);count("fights")
end
assert(S.weights and #S.weights==6 and done.goals>=5 and done.bags>=7 and done.fights>=3 and not S.busy,("%d weights, %d goals, %d bags, %d fights"):format(#(S.weights or {}),done.goals or 0,done.bags or 0,done.fights or 0))
assert(S.same(S.live.gear,S.sheet.gear) and not touched)
return fights
'''
def stream():
    """Whatever the player opens, hovers or interrupts, two series never share the random stream, and
    every number is the one of an uninterrupted series."""
    vm=display.session(first=True);vm.globals().mockGoals=True
    n=vm.execute(STREAM,name="stream")
    print("One random stream: 420 steps through every page and room,",n,"fights, every number checked against the engine alone OK")

LONG='''
-- Longer than any name of the game, in the language of the client.
local piece="Épaulières de grand seigneur de guerre du Haut Ordre renforcées"
C_Item=C_Item or {}
C_Item.GetItemNameByID=function(id) return piece end
C_Item.RequestLoadItemDataByID=C_Item.RequestLoadItemDataByID or function() end
C_Spell={GetSpellName=function(id) return "Attaque extraordinairement longue" end}
C_Map={GetAreaInfo=function(id) return "Sanctuaire englouti des profondeurs de Rochenoire" end}
local log=C_QuestLog or {}
C_QuestLog=setmetatable({GetTitleForQuestID=function(id) return "La dernière heure du général des profondeurs, deuxième partie" end},{__index=log})
function UnitName() return "Maxilyassandrine" end
function GetAverageItemLevel() return 24.6,23.2,23.2 end
function date(format,at) local n=math.floor((at or 0)/86400);return {year=1970,month=n%12+1,day=n%28+1} end
'''
VIEWS='''
views={}
local function add(name,fn) views[#views+1]={name=name,fn=fn} end
local EP,sixty=S.ep,S.live.level==60
local function whole(f) return function() f();S.Draw() end end
for source=1,3 do add("sacs "..source,function() E.navigate(1);E.setSource(source) end) end
for j=1,#L.bags do add("objet "..j,function() E.navigate(1);E.setSource(1);local e=S.essentialModel().items[j];if e then e.open() end;E.first=j end) end
for _,slot in ipairs({1,11,13,16,17,18}) do add("emplacement "..slot,function() E.enter(1);E.pickSlot(slot) end) end
add("lieux",function() E.navigate(2) end)
for j=1,#G.shown do add("lieu "..j,function() E.navigate(2);E.all=nil;E.place=G.shown[j] and G.shown[j].key end);add("pièces du lieu "..j,function() E.navigate(2);E.place=G.shown[j] and G.shown[j].key;E.all=true end) end
add("combat",function() E.navigate(3);E.real=nil end)
if sixty and not EP then
 add("vrais combats vides",function() S.state.reviews=nil;S.review.row=nil;E.real=true end)
 add("vrais combats",function()
  local spells={};for id=1,14 do spells[11290+id]=1000*id end
  S.state.reviews={}
  for j=1,10 do S.state.reviews[j]={at=1,dps=800+j,total=48060,duration=61.5+j,label="Seigneur des profondeurs de Rochenoire",spells=spells} end
  S.review.choose(1);E.real=true
 end)
 add("vrais combats, erreur",function() S.review.error="Dernier combat illisible : données protégées ou absentes. Tu peux saisir ton DPS." end)
 add("vrais combats, simulés",function() S.stop();S.review.compare();mockFinish() end)
 add("vrais combats, saisie",function() S.review.form=true end)
end
-- The way of the character: one outfit, then many, with every piece changed at one step.
if S.history.kind() then
 add("progression, un point",function() S.review.form=nil;E.navigate(3);E.face("past") end)
 add("progression",function()
  local function kept(j) local o={gear=M.copy(S.live.gear),ench={},suffix={}};if j%3==0 then for _,slot in ipairs(M.slots) do o.gear[slot]=nil end;o.gear[16]=S.live.gear[16];o.gear[18]=S.live.gear[18] elseif j%3==1 then o.gear[1]=900000+j end;return S.exchange.pack(o) end
  S.state.history,S.state.levels={},{}
  for j=1,24 do S.state.history[j]={at=86400*9*j,o=kept(j)} end
  for level=10,59 do S.state.levels[level]={i=level%7+level,o=kept(level)} end
  E.navigate(3);E.face("past")
 end)
 add("progression, une marche",function() local list=S.layout();for _,c in ipairs(list) do if c.k=="hit" and c.fn and c.h>250 then c.fn();break end end end)
 if sixty then add("progression, avant le niveau 60",function() S.history.before=true end) end
end
for i=1,4 do add("réglages "..i,function() S.history.before=nil;S.review.form=nil;E.navigate(4);E.settings=i end) end
local function room(key,name,fn) if W.useful(key) then add("atelier "..name,function() E.lab(key);fn() end) end end
local R=W.rooms
for _,slot in ipairs({1,13,16,17,18}) do for _,aspect in ipairs({"item","enchant","stone","poison"}) do room("pieces","pièces "..slot.." "..aspect,function() R.pieces.pick(slot,aspect) end) end end
for _,filter in ipairs({"easy","mine","wish"}) do room("pieces","filtre "..filter,function() R.pieces.pick(16,"item");R.pieces.filter=filter end) end
room("pieces","rien",function() R.pieces.filter="all";R.pieces.query="zzz" end)
room("pieces","enchantements partout",function() R.pieces.query="";R.pieces.pick(16,"enchant");R.pieces.whole=true end)
room("pieces","suffixe",function() R.pieces.whole=nil;W.change(function(b) b.gear[15]=10108;b.suffix[15]=nil end);S.stop();R.pieces.pick(15,"suffix") end)
room("pieces","essais",function()
 W.change(function(b) for _,slot in ipairs({1,3,5,7,8,9,10}) do for id,i in pairs(DeltaSimCatalog.items) do if b.gear[slot]~=id and not i.suffix and M.fits(i,slot) and M.canEquip(b.gear,slot,id) then M.equip(b,slot,id);break end end end end);S.stop();R.pieces.pick(1,"item")
end)
room("talents","arbres",function() R.talents.models,R.talents.races=nil,nil end)
room("talents","spés",function() S.state.saved={M.copy(S.sheet)};S.state.saved[1].name="Ma tenue de raid pour les profondeurs";R.talents.models=true end)
room("talents","races",function() R.talents.models=nil;R.talents.races=true end)
if sixty and not EP then
 room("talents","meilleurs talents",function() R.talents.races=nil;R.talents.show("best") end)
 room("talents","meilleurs talents, réponse",function() R.talents.show("best");S.search.start("talents");for i=1,30000 do if not P.running then break end;advance() end end)
 room("talents","tout gardé",function() for key in pairs(S.sheet.talents) do S.search.keep[key]=true end end)
end
if not sixty then
 room("talents","destinations",function() R.talents.races=nil;R.talents.view="list" end)
 for j,b in ipairs(S.companion.builds()) do room("talents","voie "..j,function() S.companion.choose(b);R.talents.view="trees" end) end
 room("talents","voie oubliée",function() S.companion.choose(nil);R.talents.view="trees" end)
end
for _,part in ipairs({"group","drink","enemy"}) do room("prep","préparation "..part,function() R.prep.part=part end) end
room("prep","sans rien",function() W.change(function(b) M.prepareRaid(b,false) end);S.stop() end)
room("target","adversaire",function() W.change(function(b) M.prepareRaid(b,true,S.state) end);S.stop();R.target.where,R.target.pets=nil,nil end)
room("target","adversaires",function() W.fight(function(d) d.target.count=8;d.target.addStart=5;d.target.pauseLen=5;d.duration=1200 end);S.stop() end)
room("target","lieu",function() W.fight(function(d) d.target.count=1;d.target.pauseLen=0;d.duration=15 end);S.stop();R.target.where=true end)
if S.class.key=="HUNTER" then room("target","familiers",function() R.target.where=nil;R.target.pets=true end) end
if not EP then
 room("target","habitudes",function() S.search.keep={};R.target.where,R.target.pets=nil,nil;W.change(function(b) if S.mana then b.options.noHammer,b.options.noAimed,b.options.noRapid=true,true,true else b.options.useSnD,b.options.evisCP=false,3 end end);S.stop();R.target.tune=true;S.search.start("habits") end)
 room("target","habitudes, réponse",function() R.target.tune=true;S.search.start("habits");for i=1,30000 do if not P.running then break end;advance() end end)
end
room("sets","tenues",function() R.target.where,R.target.pets=nil,nil;R.sets.view="list" end)
room("sets","tenue d’un autre",function()
 local o={name="Maxilyassandrine",guid="Player-1-0002",gear=M.copy(DeltaSimPresets[1].gear),ench=M.copy(DeltaSimPresets[1].ench),suffix={},miss={[1]=true,[2]=true},read=15,bare=3}
 o.gear[1],o.gear[2]=nil,nil;S.inspect.seen={o};R.sets.meet(o)
end)
room("sets","modèles",function() R.sets.models=true end)
room("sets","échange",function() R.sets.view="trade";R.sets.report="3 pièces, 2 inconnues, 1 enchantement laissé de côté, talents lus." end)
if not EP then
 room("sets","meilleure",function() R.target.tune=nil;R.sets.view="best" end)
 room("sets","meilleure, réponse",function() R.sets.view="best";P.run();for i=1,4000 do if not P.running then break end;advance() end end)
 room("sets","meilleure, talents et habitudes",function() R.sets.view="best";O.whole=true;P.forget();P.run();for i=1,30000 do if not P.running then break end;advance() end;O.whole=nil end)
 room("sets","meilleure du jeu",function() S.ideal.choose("all") end)
end
add("retour",function() E.navigate(1) end)
'''
def pages(token,level,ep=False,docked=False):
    """Every page, every room and every view of them, computing then settled: nothing outside the window, no
    text cut or over another one, no click area over another one, with names longer than those of the game."""
    vm=display.session(token,first=True,level=level)
    g=vm.globals();g.useEP=ep;g.mockGoals=True
    if level<60:
        gear,bags=progression.GEAR[token,level]
        vm.execute(progression.SETUP+"worn=%s;mockBags[0]=%s;login()"%(gear,bags),name="login")
    else:
        vm.execute((display.ROGUE_LOGIN if token=="ROGUE" else display.CLASS_LOGIN).replace("duration=45","duration=15"),name="login")
    vm.execute(GUARD+GO+LONG+"DeltaSimDB.iterations=60;DeltaSimDB.goalsAuto=true;S.state.wishes={[17068]=true,[18821]=true};go('');if S.sheet.needsTalents then S.replace(M.preset(1,true,S.sheet.race)) end",name="long names")
    if docked:vm.execute("function DeltaSim.dock.active() return true end")
    vm.execute("E.navigate(2);S.Draw();mockDrain(200000)")
    vm.execute(VIEWS,name="views")
    n=vm.eval("#views")
    for i in range(1,n+1):
        name=vm.eval("views[%d].name"%i)
        vm.execute("views[%d].fn();S.Draw()"%i,name=name)
        for state in ("computing","settled"):
            if ui.FONTS:workshop.picture(vm,"%s %d %s, %s"%(token,level,name,state))
            else:display.checked_layout(vm,name)
            vm.execute("for i=1,25 do advance() end;S.Draw();assert(not S.lastDrawError,S.lastDrawError)",name=name)
    # What is left of a page that broke: its frame and the tabs.
    if ui.FONTS:ui.draw(None,"page interrompue",commands=list(vm.eval("S.layout(true)").values()),dims=tuple(vm.eval("{S.extent()}").values()),scale=2,dry=True)
    vm.execute("assert(not touched and (S.live.level==60 or engineCalls==0) and (not S.ep or engineCalls==0))")
    print(token,"level",level,"in points" if ep else "","beside the character window" if docked else "","·",n,"views, every text in its box, nothing over anything OK")

JOBS=[("commands",()),("stream",())]+[("pages",a) for a in (("ROGUE",60),("HUNTER",60),("PALADIN",60),("WARRIOR",60),("MAGE",60),("PRIEST",60),("SHAMAN",60),("DRUID",60),("WARLOCK",60),("HUNTER",60,True),("PALADIN",60,True),("WARRIOR",60,True),("ROGUE",60,False,True),("ROGUE",27),("HUNTER",27),("PALADIN",27),("ROGUE",1))]
if __name__=="__main__":
    import parallel
    names=[a for a in sys.argv[1:] if a in {j[0] for j in JOBS}]
    parallel.run("window",[j for j in JOBS if not names or j[0] in names])
    print("The whole window OK")
