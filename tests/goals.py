"""Goals: places by difficulty, what was killed already, honest numbers, interruptions, memory.
Add --zip <archive>, or the names of functions to run."""
import sys
import display,progression,ui

ROGUE='''
gearT={[1]=19984,[2]=279859,[3]=16739,[5]=19041,[6]=17778,[7]=10742,[8]=12050,[9]=11469,[10]=16738,[11]=9533,[12]=17768,[13]=19141,[14]=2820,[15]=19121,[16]=9684,[17]=10750,[18]=20086}
function GetInventoryItemID(u,s) return gearT[s] end
function GetInventoryItemLink(u,s) if gearT[s] then return mockItem(gearT[s]) end end
mockBags[0]={}
function login()
 mockEvent("ADDON_LOADED","DeltaSim")
 local d=DeltaSimDB
 if not next(d.characters or {}) then d.talentString=DeltaSimPresets[3].code;d.duration=length or 15;d.durationVariation=0;d.lootAuto=true end
 mockEvent("PLAYER_ENTERING_WORLD");mockDrain(60000)
 S=DeltaSim;L=S.loot;I=S.insights;G=S.goals;K=S.kills;E=S.essential;M=DeltaSimProfiles
end
-- The whole search, frame by frame. stop is asked after each frame.
function search(stop,limit)
 local n=0
 while G.awake and n<(limit or 60000) do advance();n=n+1;if stop and stop() then break end end
 assert(not G.error and not S.auto.lastError,tostring(G.error)..tostring(S.auto.lastError))
 return n
end
function open() SlashCmdList.DELTASIM("");search() end
function place(name) for _,p in ipairs(G.places) do if G.name(p)==name or p.key==name then return p end end end
function values() local t={};for _,row in ipairs(G.rows) do t[row.key]={};for s,v in pairs(row.values) do t[row.key][s]={v.n,v.delta,v.margin,v.dps} end end return t end
'''
def rogue(goals=True,length=15,saved=None):
    vm=display.session(first=True,saved=saved)
    vm.globals().mockGoals,vm.globals().length=goals,length
    vm.execute(ROGUE,name="goals setup")
    return vm

STATISTICS='''
-- The Statistics tab of the character window, as its own code reads it.
local rows={}
function stat(name,quantity) rows[#rows+1]={name=name,quantity=quantity} end
function GetStatisticsCategoryList() return {900} end
function GetCategoryNumAchievements(c) assert(c==900);return #rows,0,0 end
function GetStatistic(c,j) return rows[j].quantity,false,5000+j end
function GetAchievementInfo(id) return id,rows[id-5000].name end
'''
def kills():
    vm=rogue(False)
    vm.execute(STATISTICS+'''
C_Map={GetAreaInfo=function(id) return ({[1581]="Les Mortemines",[1583]="Pic Rochenoire",[2159]="Repaire d’Onyxia"})[id] end}
stat("Edwin VanCleef kills (Deadmines)","4");stat("Victoires contre Edwin VanCleef (Mortemines)","4")
stat("Mr. Smite kills (The Deadmines)","2");stat("Victoires contre Onyxia (repaire d'Onyxia)","1")
stat("Baron Rivendare kills","3");stat("Shade of Eranikus kills (Sunken Temple)","--");stat("Shade of Eranikus kills (Sunken Temple)",nil)
stat("Fish caught","812");stat("Deaths by falling (Stormwind)","9");stat("Total raids (Trash)","5");stat("General Drakkisath kills (Pic Rochenoire)","7")
login();K.scan()
local z=K.zones
assert(z[1581].bosses==3 and z[1581].kills==10,serialize(z[1581]))
assert(z[2159].kills==1 and z[2017].kills==3 and z[1583].kills==7 and not z[1477],serialize(z))
local n=0;for _ in pairs(z) do n=n+1 end;assert(n==4,serialize(z))
-- One boss, inside the sentence of the statistic, in the language of the client too.
assert(K.count(z[1581],"Edwin VanCleef")==4 and K.count(z[1581],"Mr. Smite")==2 and not K.count(z[1581],"Gilnid") and K.count(z[2017],"Baron Rivendare")==3)
local creature=S.names.creature;S.names.creature=function(name) return name=="Lord Cobrahn" and "Edwin VanCleef" or name end
assert(K.count(z[1581],"Lord Cobrahn")==4);S.names.creature=creature
-- A fight won with the addon counts too, without counting twice what the client already knows.
function GetInstanceInfo() return "Pic Rochenoire" end
mockEvent("ENCOUNTER_END",1,"General Drakkisath",1,5,1);mockEvent("ENCOUNTER_END",2,"Warchief Rend Blackhand",1,5,0)
assert(S.state.kills[1583]["general drakkisath"]==1 and not S.state.kills[1583]["warchief rend blackhand"])
K.scan();assert(z~=K.zones and K.zones[1583].kills==7 and K.zones[1583].bosses==1)
-- Nothing readable: no error and nothing invented.
issecretvalue=function(v) return v=="7" end;K.scan();assert(K.zones[1583].kills==1)
GetStatisticsCategoryList=function() error("no") end;K.scan();assert(K.zones[1581]==nil and K.read)
GetStatisticsCategoryList=nil;K.scan();assert(K.zones[1583].kills==1)
''')
    print("Kills: statistics in two languages, victories seen, unreadable values, missing functions OK")

def numbers():
    """Every number on the map comes from sixty fights at least, others than those that chose the piece."""
    vm=rogue()
    vm.execute('''
login();open()
assert(G.ready and G.quiet and not G.blocked and G.done==G.total and #G.shown<=9 and #G.shown>=6)
local last=0
for _,p in ipairs(G.places) do assert(p.effort>=last);last=p.effort end
for _,p in ipairs(G.shown) do
 assert(p.best and not p.rough and p.best.value.n>=60 and p.best.value.delta>p.best.value.margin and p.gain==p.best.value.delta,G.name(p))
end
-- Somebody who killed nothing, in quest equipment: quests first, no raid within reach, nothing owned or worn.
local first=place("quests")
assert(G.recommended=="quests" and first.reach and G.at.dungeon==0)
for _,p in ipairs(G.places) do if p.tier==3 then assert(not p.reach,G.name(p)) end end
assert(place(1477).reach and not place(2017).reach and place(2017).level>place(1477).level)
local mine=G.owned()
for _,row in ipairs(G.rows) do assert(not mine[row.item.id] and not row.item.info.suffix and row.item.info.phase==1) end
for _,row in ipairs(first.pieces) do assert(row.value.n>=60 and row.value.delta>row.value.margin,row.item.name) end
-- The pieces of the recommended place, compared again like loot, on the fights that did not choose them.
for j=1,3 do
 local row=first.pieces[j]
 local plan,jobs=L.plan(L.parse("item:"..row.item.id))
 local worn=DeltaSimEngine.Run(jobs[1],60,S.seed+S.fresh)
 local same=0
 for _,one in ipairs(plan.rows) do
  local v=row.values[one.slot]
  if v and v.n==60 then
   local other=DeltaSimEngine.Run(jobs[one.index],60,S.seed+S.fresh)
   local delta,margin=L.itemDiff(worn.samples,other.samples,60,#jobs==3)
   assert(v.delta==delta and v.margin==margin and v.dps==other.dps,row.item.name);same=same+1
  end
 end
 assert(same>0,row.item.name)
end
''')
    print("Numbers: sixty fights behind each place, equal to the comparison of the same piece on fresh fights, quests first OK")

def together():
    """All the pieces of a place worn at once: one series of its own, exactly the fights of that outfit."""
    vm=rogue()
    vm.execute('''
login();open()
local first=G.place(G.recommended)
local all=assert(G.together(first))
assert(all.count+all.left==#first.pieces and all.n==60 and all.margin>0)
-- The same outfit built by hand gives the same number.
local z=S.sheet
local worn,sum={},0
for _,row in ipairs(first.pieces) do
 sum=sum+row.value.delta
 for _,slot in ipairs({row.value.slot,unpack(row.item.slots)}) do
  if not worn[row] and z.gear[slot]==S.sheet.gear[slot] then local t=L.trial(z,row.item,slot);if t then z,worn[row]=t,true end end
 end
end
local n=0;for slot,id in pairs(z.gear) do if id~=S.sheet.gear[slot] then n=n+1 end end
assert(n==all.count,n.." "..all.count)
local a,b=M.build(S.sheet,DeltaSimDB),M.build(z,DeltaSimDB)
local got={DeltaSimEngine.Run(a,60,S.seed+S.fresh),DeltaSimEngine.Run(b,60,S.seed+S.fresh)}
local delta,margin=S.pairedDiff(got[1].samples,got[2].samples,60)
assert(delta==all.delta and margin==all.margin,delta.." "..all.delta)
-- Gains do not add up: the page shows the measure, never the sum.
assert(math.abs(sum-all.delta)>.5)
E.navigate(2);S.Draw()
local v=S.essentialModel().map.selected
assert(v.together and v.together.count==all.count and v.together.amount==G.amount(all))
-- The place looked at comes first, and a place with one piece has no such number.
local other;for _,p in ipairs(G.shown) do if p.key~=first.key and #p.pieces>2 then other=p;break end end
assert(not G.together(other));E.pickPlace(other.key);S.Draw();search();assert(G.together(G.place(other.key)))
for _,p in ipairs(G.places) do if #p.pieces==1 then E.pickPlace(p.key);S.Draw();search();assert(not G.together(G.place(p.key)));break end end
-- Asking again costs nothing.
local calls=engineCalls;G.sign=nil;G.quiet=nil;G.wake();search();assert(G.together(G.place(other.key)) and engineCalls==calls)
''')
    low=rogue();low.execute('''function UnitLevel() return 27 end login();open();for _,p in ipairs(G.places) do assert(not G.together(p)) end''')
    print("Together: one series for the whole outfit of a place, the same as by hand, never a sum OK")

def reach():
    vm=rogue()
    vm.execute('''
login();K.read=true;open()
local function killed(zones) K.zones={};for z,n in pairs(zones) do K.zones[z]={bosses=n,kills=n,names={}} end;G.progressed() end
-- Stratholme done: the dungeons up to it and one step more are within reach, raids are not.
killed({[2017]=5})
assert(place(2017).reach and place(1477).reach and place(2057).reach and place(1583).reach and not place(16871).reach)
assert(place(G.recommended).kind=="dungeon",tostring(G.recommended))
assert(place(2017).seen.bosses==5)
-- The recommendation is the easiest place that gives three quarters of the best one within reach.
local function advice(p) return p.reach and p.kind~="world" and p.kind~="craft" end
local top=0;for _,p in ipairs(G.places) do if advice(p) then top=math.max(top,p.gain) end end
for _,p in ipairs(G.places) do
 if p.key==G.recommended then break end
 assert(not advice(p) or p.gain<.75*top or p.kind=="quests",G.name(p))
end
killed({[2017]=5,[16871]=2});assert(place(16871).reach and place(16597).reach and place(2159).reach)
killed({[2017]=5});S.state.raids=true;G.progressed();assert(place(16871).reach)
S.state.raids=false;killed({[2159]=1});assert(place(2159).reach and not place(16871).reach);S.state.raids=nil
-- A place that was visited says so, and a boss that fell is named.
killed({[1477]=2});K.zones[1477].names["shade of eranikus"]=6
E.pickPlace(1477);search();local v=S.essentialModel()
local named=0
for _,o in ipairs(v.map.selected.pieces) do if o.from=="Butin : Shade of Eranikus" then assert(o.killed==6);named=named+1 else assert(not o.killed) end end
assert(v.map.selected.key==1477 and v.map.selected.why:find("2 boss",1,true) and named>0,v.map.selected.why)
''')
    print("Reach: bosses killed, raids by history or by choice, easiest place that gives most of the gain OK")

def sources():
    vm=rogue(False)
    vm.execute('''
finished,accepted,line={},{},nil
C_QuestLog={IsQuestFlaggedCompleted=function(id) return finished[id] or false end,IsOnQuest=function(id) return accepted[id] or false end}
function GetProfessions() return line and 1 or nil end
function GetProfessionInfo(i) return "Métier",1,300,300,0,0,line end
login();DeltaSimDB.goalsAuto=true
E.navigate(2);SlashCmdList.DELTASIM("")
local function candidates() search(function() return G.collected end);local t={};for _,row in ipairs(G.rows) do t[row.item.id]=row end;return t end
local function again() G.sign=nil;G.quiet=nil;G.stop();G.wake();return candidates() end
local all=candidates()
local quest
for id,row in pairs(all) do if row.where.quests and type(row.where.quests[5])=="number" and not next(row.where,(next(row.where))) then quest=row;break end end
local number=quest.where.quests[5]
finished[number]=true;assert(not again()[quest.item.id],"a finished quest cannot give its reward again")
finished={};accepted[number]=true;assert(again()[quest.item.id] and G.accepted(number))
-- A piece bound to its maker is only proposed to that maker. So are the trinkets of engineers.
local function made(test) for id,row in pairs(again()) do local src=row.where.craft;if src and test(row,src) then return row end end end
local bound=function(_,src) return src[5]==true end
local gadget=function(row,src) return src[3]=="Ingénierie" and row.item.info.kind==12 end
assert(not made(bound) and not made(gadget))
line=202;assert(made(gadget));line=164;assert(not made(gadget))
-- Battlegrounds, reputations and raid quests ask for weeks, whatever their label.
for _,row in ipairs(G.rows) do
 local src=row.where.quests
 if src then assert(src[1]==5 and src[2]~=2597 and row.item.info.ilvl<=63 and DeltaSimSources.kind[src[2]]==nil,row.item.name) end
 if row.where.shop then assert(S.path.shop(row.where.shop[3])) end
end
-- The other faction, content that is not out and random suffixes never appear.
UnitFactionGroup=function() return "Alliance" end;again()
for _,row in ipairs(G.rows) do for _,src in pairs(row.where) do assert(src[4]==0 or src[4]==1) end;assert(row.item.info.faction~=2) end
''')
    print("Sources: finished and accepted quests, crafts bound to their maker, battlegrounds, factions OK")

def interruptions():
    """The engine has one random stream: whatever interrupts the search, its numbers stay the same."""
    vm=rogue()
    vm.execute("login();open();saved=serialize(DeltaSimDB)")
    plain=vm.eval("serialize({values=values(),best=G.recommended,seed=S.seed})")
    vm=rogue()
    vm.globals().expected=vm.execute("return "+plain)
    vm.execute('''
login();S.seed=expected.seed
-- An item in the bag to hover, and to compare by hand.
mockBags[0]={mockItem(17068)};mockEvent("BAG_UPDATE_DELAYED")
SlashCmdList.DELTASIM("");local frames=0
local function after(n) search(function() n=n-1;return n<=0 end) end
search(function() return G.running and G.collected end);after(40);assert(G.running)
-- Another addon sets the clock of the client back to zero: the page goes on, and its conditions are read again.
local timer,ahead=debugprofilestop,1e9
debugprofilestop=function() return timer()+ahead end
search(function() return G.drawn>1e8 and G.checked>1e8 end,3000);ahead=0
search(function() return G.drawn<1e8 and G.checked<1e8 end,3000);assert(G.running and G.drawn<1e8 and G.checked<1e8);debugprofilestop=timer
-- Combat hides the window. The search waits for the next opening.
mockCombat=true;mockEvent("PLAYER_REGEN_DISABLED");for i=1,5 do advance() end
assert(not S.frame:IsShown() and not G.running and not G.awake)
mockCombat=nil;mockEvent("PLAYER_REGEN_ENABLED");for i=1,20 do advance() end;assert(not G.running)
SlashCmdList.DELTASIM("");after(60);assert(G.awake)
-- A calculation asked by the player goes first.
local item=L.bags[1]
L.calculate(item,200);assert(S.busy and not G.running);while S.busy do advance() end;after(50)
-- A tooltip that needs more fights takes the engine between two series.
GameTooltip:hover(mockItem(12590));after(120);GameTooltip:Hide()
-- Another page, another tab, closed and opened again.
E.navigate(4);for i=1,10 do advance() end;assert(not G.running);E.navigate(2);S.Draw();after(30)
SlashCmdList.DELTASIM("boss");for i=1,5 do advance() end;assert(not G.running);SlashCmdList.DELTASIM("essentiel")
S.frame:Hide();for i=1,5 do advance() end;SlashCmdList.DELTASIM("");mockDrain(60000);search()
assert(G.ready and S.seed==expected.seed)
-- The bag now holds one candidate more to remove. Every other number is the same.
local now,checked=values(),0
for key,slots in pairs(expected.values) do
 for slot,v in pairs(slots) do
  local w=now[key] and now[key][slot]
  if w and w[1]==v[1] then assert(w[2]==v[2] and w[3]==v[3] and w[4]==v[4],key);checked=checked+1 end
 end
end
assert(checked>250 and G.recommended==expected.best,checked)
''')
    print("Interruptions: combat, closing, another page, a comparison, a tooltip: same numbers as an uninterrupted search OK")

def memory():
    vm=rogue()
    vm.execute("login();open();mockEvent('PLAYER_LOGOUT')")
    saved=vm.eval("serialize(DeltaSimDB)")
    size=vm.eval("#serialize(S.state.goals)");assert size<90000,size
    vm=rogue(saved=saved)
    vm.execute('''
login();engineCalls=0;SlashCmdList.DELTASIM("")
local before=engineCalls
while S.busy do advance() end;before=engineCalls;search()
assert(G.ready and engineCalls==before and G.recommended=="quests" and G.together(G.place("quests")),engineCalls-before)
-- One piece changed: the other slots only start from what they were worth, no number is reused.
gearT[8]=nil;mockEvent("PLAYER_EQUIPMENT_CHANGED");S.Draw()
local old
search(function() if G.collected and not old and not G.sign.context.base.gear[8] then old=0;for _,row in ipairs(G.rows) do if row.value and row.value.old then old=old+1 end end end end)
assert(old and old>200,tostring(old))
for _,p in ipairs(G.shown) do assert(not p.best.value.old and p.best.value.n>=60,G.name(p)) end
''')
    print("Memory: next session without a fight, one piece changed OK")

def another_fight():
    vm=rogue(length=45)
    vm.execute('''
login();SlashCmdList.DELTASIM("");while S.busy do advance() end
S.context.apply("solo");S.Draw();search()
local calls,best=engineCalls,G.recommended
-- Another kind of fight and back: nothing to compute again. A few frames of it are enough.
local sign=G.sign
S.context.apply("dungeon");S.Draw();search(function() return G.sign~=sign and G.collected and engineCalls>calls+200 end);assert(engineCalls>calls)
calls=engineCalls;S.context.apply("solo");S.Draw();search();assert(engineCalls==calls and G.recommended==best,engineCalls-calls)
''')
    print("Memory: another kind of fight and back without a new one OK")

def follow():
    vm=rogue()
    vm.execute('''
login();open();E.navigate(2);S.Draw()
assert(G.tracked()==nil)
press("Suivre")
local t=assert(G.tracked());local goal=S.state.goal
assert(goal.key=="quests" and t.place=="Quêtes" and #t.lines==4 and t.lines[1].amount:find("^%+") and not t.lines[1].done and not t.note)
-- The piece found is checked off, on the character or in a bag, and stays on the list.
local id=goal.lines[1].id
mockBags[0]={mockItem(id)};mockEvent("BAG_UPDATE_DELAYED");mockDrain(60000);S.Draw();search()
t=G.tracked();local done=0;for _,line in ipairs(t.lines) do if line.done then done=done+1;assert(line.text==DeltaSimCatalog.items[id].name) end end
assert(done==1 and #t.lines<=5)
S.Draw();press("Arrêter");assert(G.tracked()==nil and S.state.goal==nil)
''')
    print("Followed goal: lines, piece found, stopped OK")

def waiting():
    vm=rogue(False)
    vm.execute('''
login();SlashCmdList.DELTASIM("");mockDrain(60000);E.navigate(2);S.Draw();mockDrain(60000)
local v=S.essentialModel()
assert(not G.running and #G.places==0 and v.map.idle and v.empty:find("coupée",1,true))
press("Chercher");search();assert(G.ready and #G.shown>0 and not G.awake)
-- One click, one search.
gearT[8]=nil;mockEvent("PLAYER_EQUIPMENT_CHANGED");mockDrain(60000);S.Draw();mockDrain(60000);assert(not G.running and not G.awake)
''')
    print("Automatic search switched off: one click, one search OK")

def leveling():
    """Below level 60: statistics only, pieces of the right level, a place for each of them."""
    for token,level in (("ROGUE",12),("ROGUE",27),("HUNTER",27),("PALADIN",27),("ROGUE",45)):
        vm=display.session(token,first=True,level=level)
        gear,bags=progression.GEAR[token,level]
        vm.execute(progression.SETUP+"canDual=mockLevel>=10;worn=%s;mockBags[0]=%s;login();SlashCmdList.DELTASIM('');mockDrain(60000)"%(gear,bags))
        vm.execute('''
local S=DeltaSim;local G,W,F=S.goals,S.path,S.facts
S.essential.navigate(2);S.Draw();mockDrain(60000)
assert(G.ready and not G.error and #G.places>4 and engineCalls==0,tostring(G.error))
local level,best=mockLevel,0
for _,p in ipairs(G.places) do
 assert(p.kind~="raid" and p.kind~="honor",G.name(p))
 assert(not p.at or p.reach==(level>=p.at),G.name(p))
 for _,row in ipairs(p.pieces) do
  local v=row.value
  local reach=W.reach(row.item.id)
  assert(v.facts and not v.delta and reach<=level+W.ahead and v.later==(reach>level) and v.gap>0 and W.useful(v.facts,v.slot),row.item.name)
  assert(row.item.info.phase==1 and not row.item.info.suffix and DeltaSimProfiles.fits(row.item.info,v.slot))
 end
 if p.reach and p.kind~="world" and p.kind~="craft" then best=math.max(best,p.gain) end
end
local pick=assert(G.place(G.recommended));assert(pick.reach and pick.gain>=.5*best and pick.kind~="world" and pick.kind~="craft",G.name(pick).." "..pick.gain.." "..best)
-- Dungeons follow each other by the level of their loot.
local last=0;for _,p in ipairs(G.places) do if p.kind=="dungeon" then assert(p.level>=last);last=p.level end end
for _,c in ipairs(S.layout()) do if c.k=="label" then assert(not c.text:find("%d DPS"),c.text) end end
''')
        print(token,level,"goals: pieces within reach, dungeons by level, no fight and no DPS OK")

def nearby():
    """Before level 60, the quest of the journal and those of the present zone come first, never far better ones."""
    gear,bags=progression.GEAR["ROGUE",12]
    vm=display.session("ROGUE",first=True,level=12)
    vm.execute(progression.SETUP+"worn=%s;mockBags[0]=%s"%(gear,bags)+'''
accepted={};C_QuestLog={IsQuestFlaggedCompleted=function() return false end,IsOnQuest=function(id) return accepted[id] or false end}
place="Nowhere";function GetRealZoneText() return place end
login();S=DeltaSim;G,E=S.goals,S.essential
SlashCmdList.DELTASIM("");mockDrain(60000);E.navigate(2);S.Draw();mockDrain(60000)
local quests=G.place("quests")
for _,row in ipairs(quests.rows) do assert(not row.value or not row.value.near) end
-- Standing where a candidate is given: it takes the lead when the others are not clearly better.
local rows={};for _,row in ipairs(quests.rows) do if row.value and not row.value.later then rows[#rows+1]=row end end
local pick;for _,row in ipairs(rows) do for _,p in ipairs(quests.pieces) do if p~=row and p.fam==row.fam and p.value.gap>row.value.gap and p.value.gap-row.value.gap<3 and row.where.quests[2]~=p.where.quests[2] and S.biomes.of(row.where.quests[2]) then pick=pick or row end end end
if pick then
 place=S.insights.zone(pick.where.quests[2]);S.Draw();mockDrain(60000);S.Draw();quests=G.place("quests")
 local lead;for _,row in ipairs(quests.pieces) do if row.item.id==pick.item.id then lead=row end end
 assert(lead and lead.value.near==3,"the quest of this zone leads")
 E.pickPlace("quests");E.all=true;S.Draw();assert(seen("où tu es"),"named")
end
-- A quest of the journal counts wherever it is.
place="Nowhere"
local id;for _,row in ipairs(rows) do local ids=row.where.quests[5];id=id or type(ids)=="number" and ids end
accepted[id]=true;mockEvent("QUEST_ACCEPTED",id);S.Draw();mockDrain(60000);S.Draw()
local n=0;for _,row in ipairs(G.place("quests").rows) do if row.value and row.value.near then n=n+1;assert(row.value.near==6 and row.where.quests[5]==id) end end
assert(n>0)
''')
    print("Nearby: quests of the journal and of the zone first, before level 60 OK")

def turned_in():
    """A quest turned in moves its reward to the bags and closes a source: the search starts again, once."""
    vm=rogue()
    vm.execute('''
login();open();search();for i=1,5 do advance() end
assert(G.quiet and G.settled())
mockEvent("QUEST_TURNED_IN",7046,100,0);mockEvent("QUEST_TURNED_IN",7047,100,0)
assert(type(G.quests)=="function" and G.turned==2 and not G.settled())
E.navigate(2);S.Draw();search();for i=1,5 do advance() end;assert(G.quiet and G.settled())
assert(type(G.quests(G.place("quests") or G.places[1]))=="table")
''')
    print("A quest turned in: counted, the search starts again OK")

PARTS=("kills","numbers","together","reach","sources","interruptions","memory","another_fight","follow","waiting","leveling","nearby","turned_in")
if __name__=="__main__":
    import parallel
    parallel.run("goals",[(name,()) for name in [a for a in sys.argv[1:] if a in PARTS] or PARTS])
    print("Goals by difficulty OK")
