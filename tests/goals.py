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
function values() local t={};for _,row in ipairs(G.rows) do t[row.key]={};for s,v in pairs(row.values) do t[row.key][s]={v.n,v.delta,v.margin,v.dps,v.fresh and "new fights" or v.guess and "estimate" or v.old and "old" or "few fights"} end end return t end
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
    """Every number on the map comes from fights that did not choose the piece: twenty-four when they are clear, else more."""
    vm=rogue()
    vm.execute('''
login();open()
assert(G.ready and G.quiet and not G.blocked and G.done==G.total and #G.shown<=9 and #G.shown>=6)
local last=0
for _,p in ipairs(G.places) do assert(p.effort>=last);last=p.effort end
for _,p in ipairs(G.shown) do
 assert(p.best and not p.rough and p.best.value.fresh and p.best.value.n>=24 and p.best.value.delta>p.best.value.margin and p.gain==p.best.value.delta,G.name(p))
end
-- Somebody who killed nothing, in quest equipment: quests first, no raid within reach, nothing owned or worn.
local first=place("quests")
assert(G.recommended=="quests" and first.reach and G.at.dungeon==0)
for _,p in ipairs(G.places) do if p.tier==3 then assert(not p.reach,G.name(p)) end end
assert(place(1477).reach and not place(2017).reach and place(2017).level>place(1477).level)
local mine=G.owned()
for _,row in ipairs(G.rows) do assert(not mine[row.item.id] and not row.item.info.suffix and row.item.info.phase==1) end
for _,row in ipairs(first.pieces) do local v=row.value;assert(v.fresh and (v.n>=60 or v.n>=24 and v.delta>=1.5*v.margin) and v.delta>v.margin,row.item.name) end
-- The pieces of the recommended place, compared again like loot, on the fights that did not choose them.
for j=1,3 do
 local row=first.pieces[j]
 local plan,jobs=L.plan(L.parse("item:"..row.item.id))
 local same=0
 for _,one in ipairs(plan.rows) do
  local v=row.values[one.slot]
  if v and v.fresh then
   local worn,other=DeltaSimEngine.Run(jobs[1],v.n,S.seed+S.fresh),DeltaSimEngine.Run(jobs[one.index],v.n,S.seed+S.fresh)
   local delta,margin=S.pairedDiff(worn.samples,other.samples,v.n)
   assert(v.delta==delta and v.margin==margin and math.abs(v.dps-other.dps)<1e-6,row.item.name);same=same+1
  end
 end
 assert(same>0,row.item.name)
end
''')
    print("Numbers: fights of its own behind each place, equal to the comparison of the same piece on fresh fights, quests first OK")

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
 if row.where.shop then assert(S.path.shop(row.item.id)) end
end
-- The other faction, content that is not out and random suffixes never appear.
UnitFactionGroup=function() return "Alliance" end;again()
for _,row in ipairs(G.rows) do for _,src in pairs(row.where) do assert(src[4]==0 or src[4]==1) end;assert(row.item.info.faction~=2) end
''')
    print("Sources: finished and accepted quests, crafts bound to their maker, battlegrounds, factions OK")

def quests():
    """What the client says of a quest, once it has its data: alone, in a group, a dungeon or a raid, and its level. Nothing is
    asked for but what is on screen, and nothing is claimed before the answer."""
    vm=progression.session(27)
    vm.execute('''
worn={[16]=1935,[5]=2041,[10]=4768};mockBags[0]={};login()
local titles,tags,sizes,levels,loads,journal={},{},{},{},{},{}
C_QuestLog={IsQuestFlaggedCompleted=function() return false end,IsOnQuest=function(id) return journal[id] or false end,
 GetTitleForQuestID=function(id) return titles[id] end,RequestLoadQuestByID=function(id) loads[id]=(loads[id] or 0)+1 end,
 GetQuestTagInfo=function(id) return tags[id] and {tagID=tags[id],tagName="x"} or nil end,GetSuggestedGroupSize=function(id) return sizes[id] or 0 end,GetQuestDifficultyLevel=function(id) return levels[id] or 0 end}
local S,G,E,N=DeltaSim,DeltaSim.goals,DeltaSim.essential,DeltaSim.names
SlashCmdList.DELTASIM("");E.navigate(2);E.pickPlace("quests");S.Draw();mockDrain(60000);S.Draw()
local function number(row,key) local n=row.where[key][5];return type(n)=="table" and n[1] or n end
local function all() local t={};for _,c in ipairs(S.layout()) do if c.k=="label" then t[#t+1]=c.text end end;return table.concat(t," | ") end
-- Before any answer: no word about being alone.
local p=G.place("quests");assert(p and #p.pieces>2 and not G.place("party") and N.task(number(p.pieces[1],"quests"))==nil)
assert(all():find("La récompense est certaine.",1,true) and not all():find("Faisable en solo",1,true),all())
local asked=0;for _,n in pairs(loads) do asked=asked+n;assert(n==1) end;assert(asked>3 and asked<=52,asked)
-- Three answers: a raid, a dungeon, a group by its size. The first one waits like a raid, the others have their own place.
local raid,dungeon,group=p.pieces[1],p.pieces[2],p.pieces[3]
local a,b,c=number(raid,"quests"),number(dungeon,"quests"),number(group,"quests")
tags[a],tags[b],sizes[c],levels[b]=62,81,3,42
local function answer(id) titles[id]="Quête "..id;mockEvent("QUEST_DATA_LOAD_RESULT",id,true) end
for _,id in ipairs({a,b,c}) do assert(loads[id]==1,id);answer(id) end
assert(N.task(a)=="raid" and N.task(b)=="dungeon" and N.task(c)=="group" and N.questLevel(b)==42 and N.questLevel(c)==nil)
-- Three quests move, the search starts again once, when nothing has answered for a second.
assert(N.tasks==0);for i=1,30 do advance() end;assert(N.tasks==0);for i=1,60 do advance() end;assert(N.tasks==1,N.tasks)
mockDrain(60000);S.Draw();mockDrain(60000);S.Draw()
local function has(key,row) for _,r in ipairs((G.place(key) or {rows={}}).rows) do if r.item.id==row.item.id then return true end end return false end
assert(not has("quests",raid) and not has("party",raid) or number(raid,"quests")~=a)
assert(has("party",dungeon) and not has("quests",dungeon) and has("party",group))
local party=G.place("party");assert(party.tier==2 and party.effort>G.place("quests").effort)
E.pickPlace("party");E.all=true;S.Draw();assert(not S.lastDrawError,S.lastDrawError)
-- The whole sentence is in the tooltip: a line of the list can be too short for it.
local said={};for _,o in ipairs(S.essentialModel().map.selected.pieces) do said[o.id]=o.from end
assert(said[dungeon.item.id]=="Quête de donjon « Quête "..b.." », niveau 42" and said[group.item.id]=="Quête de groupe « Quête "..c.." »" and all():find("mais il faut être plusieurs",1,true),said[dungeon.item.id])
-- Without a tag nobody knows how many it takes, until the quest is in the journal: there the client gives the size of a group.
local solo=number(G.place("quests").pieces[1],"quests");if not titles[solo] then answer(solo) end;assert(N.task(solo)==nil)
journal[solo]=true;assert(N.task(solo)==false);journal[solo]=nil
-- Every piece of the page answered as a quest for one: only then is it said.
for round=1,30 do
 E.pickPlace("quests");S.Draw();local open=false
 for _,row in ipairs(G.place("quests").pieces) do local id=number(row,"quests");if not titles[id] or not journal[id] then journal[id]=true;answer(id);open=true end end
 for i=1,40 do advance() end;mockDrain(60000)
 if not open then break end
end
S.Draw();assert(all():find("Faisable en solo",1,true),all())
-- Secret values, a refusal and a client without these functions claim nothing.
issecretvalue=function(v) return v==62 end;assert(N.task(a)==nil);issecretvalue=nil
C_QuestLog.GetQuestTagInfo=function() error("no") end;assert(N.task(b)==nil);C_QuestLog.GetQuestTagInfo=nil;assert(N.task(b)==nil);C_QuestLog=nil;assert(N.task(b)==nil and N.questLevel(b)==nil)
assert(engineCalls==0)
''')
    print("Quests: alone, in a group, a dungeon or a raid, as the client says it, asked once for what is on screen OK")

# An ordinary outfit of level 60, dungeon pieces: more than nine places have something for it. In the best gear few do.
ORDINARY='''
local db,M=DeltaSimCatalog,DeltaSimProfiles
local list=token=="ROGUE" and DeltaSimPresets or DeltaSimClasses.active.builds
local best;for j=#list,1,-1 do if next(list[j].gear or {}) then best=list[j] end end
gearT={}
local ids={};for id,i in pairs(db.items) do if i.kind and not i.suffix and i.ilvl and i.ilvl<=57 and i.ilvl>=50 then ids[#ids+1]=id end end;table.sort(ids)
for _,id in ipairs(ids) do
 local i=db.items[id]
 for _,s in ipairs(M.slots) do
  local like=best.gear[s] and db.items[best.gear[s]]
  if (s<16 or s>17 or like and i.wt==like.wt and i.hand==like.hand) and not gearT[s] and M.fits(i,s) and M.canEquip(gearT,s,id) and (s>15 or i.stats.agi or i.stats.str or i.stats.ap or i.stats.sp) then gearT[s]=id;break end
 end
end
for _,s in ipairs({16,17,18}) do gearT[s]=gearT[s] or best.gear[s] end
function GetInventoryItemID(_,slot) return gearT[slot] end
function GetInventoryItemLink(_,slot) return gearT[slot] and mockItem(gearT[slot]) or nil end
mockBags[0]={}
'''
def on_the_map():
    """« Sur la carte », for every piece of every place of the character: the map shows its place, and never more than the nine
    that it holds. The published 0.27.0 lost the page for one piece in two."""
    vm=rogue()
    vm.execute('''token="ROGUE"'''+ORDINARY+'''
login();open();mockDrain(400000)
local S,E,G=DeltaSim,DeltaSim.essential,DeltaSim.goals
assert(#G.places>G.limit and #G.shown==G.limit and not S.lastDrawError,#G.places.." "..#G.shown)
local tried,joined=0,0
for _,slot in ipairs(DeltaSimProfiles.slots) do
 E.navigate(1);E.pickSlot(slot);S.Draw()
 local keys={};for _,o in ipairs(S.essentialModel().chart.options) do if o.place then keys[#keys+1]={o.key,o.place.key} end end
 for _,one in ipairs(keys) do
  local before={};for _,p in ipairs(G.shown) do before[p.key]=true end
  E.navigate(1);E.pickSlot(slot,one[1]);S.Draw()
  S.essentialModel().second.run();S.Draw()
  assert(not S.lastDrawError,S.lastDrawError)
  local v=S.essentialModel();assert(v.page==2 and v.map.selected and v.map.selected.key==one[2] and #G.shown<=G.limit,one[2])
  tried=tried+1;if not before[one[2]] then joined=joined+1 end
 end
end
assert(tried>60 and joined>20,tried.." "..joined)
said=tried.." pieces, "..joined.." places that the map had left out"
''')
    print("On the map: "+vm.eval("said")+", never more than nine, the page never lost OK")

def one_kind():
    """Points, statistics and damage are three kinds of places. A switch between two of them, or level 60 reached with the page
    open, leaves none of the old ones to a page that reads them as the others."""
    vm=display.session("PALADIN",first=True);g=vm.globals();g.token="PALADIN";g.mockGoals=True
    vm.execute('''
'''+ORDINARY+'''
function GetTalentInfo() return nil end;C_Traits=nil;C_SpecializationInfo=nil
mockEvent("ADDON_LOADED","DeltaSim");DeltaSimDB.characters={["Mock-1"]={talentString=DeltaSimClasses.active.builds[1].code}};DeltaSimDB.tour=nil
mockEvent("PLAYER_ENTERING_WORLD")
local S,E,G=DeltaSim,DeltaSim.essential,DeltaSim.goals
SlashCmdList.DELTASIM("");mockDrain(400000)
for round=1,2 do
 for _,use in ipairs({true,false}) do
  S.toggleMode(use);assert((S.ep~=nil)==use)
  for _,page in ipairs({2,1,2}) do
   E.navigate(page);if page==1 then E.pickSlot(16) end
   for i=1,60 do advance();S.Draw();assert(not S.lastDrawError,S.lastDrawError) end
  end
  mockDrain(400000);S.Draw();assert(not S.lastDrawError and #G.places>3 and G.ready,tostring(S.lastDrawError))
 end
end
''')
    for token,watched,points in (("ROGUE",True,False),("HUNTER",True,False),("HUNTER",False,False),("HUNTER",True,True)):
        vm=display.session(token,first=True,level=59);g=vm.globals();g.token=token;g.mockGoals=True;g.watched=watched;g.points=points
        vm.execute(ORDINARY+'''
if token~="ROGUE" then function GetTalentInfo() return nil end;C_Traits=nil;C_SpecializationInfo=nil end
mockEvent("ADDON_LOADED","DeltaSim")
local list=token=="ROGUE" and DeltaSimPresets or DeltaSimClasses.active.builds
if token=="ROGUE" then DeltaSimDB.talentString=list[1].code else DeltaSimDB.characters={["Mock-1"]={talentString=list[1].code}} end
DeltaSimDB.tour=nil;mockEvent("PLAYER_ENTERING_WORLD");for i=1,300 do advance() end
local S,E,G=DeltaSim,DeltaSim.essential,DeltaSim.goals
SlashCmdList.DELTASIM("");E.navigate(2);mockUntil(function() return G.facts and #G.places>0 end,"no place at level 59");assert(not S.lastDrawError,S.lastDrawError)
-- Asked for points before they exist: they are what level 60 brings, and the statistics of today go away all the same.
if points then SlashCmdList.DELTASIM("ep");for i=1,200 do advance() end;assert(S.ep and G.facts and not S.lastDrawError) end
if not watched then S.frame:Hide();S.frame.scripts.OnHide(S.frame) end
mockLevel=60;mockEvent("PLAYER_LEVEL_UP",60)
for i=1,watched and 900 or 0 do
 advance();if i%150==0 then E.navigate(i%300==0 and 2 or 1);E.pickSlot(i%300~=0 and 16 or nil) end
 assert(not S.lastDrawError and not G.error,"frame "..i..": "..tostring(S.lastDrawError or G.error))
end
mockDrain(400000);assert(not G.facts and S.live.level==60 and G.ready and G.quiet)
if watched then S.frame:Hide();S.frame.scripts.OnHide(S.frame) end
-- What was searched with the window closed is what the page shows, from its first drawing.
local kept=G.places;SlashCmdList.DELTASIM("");S.Draw();assert(G.places==kept and not S.lastDrawError,"thrown away by a drawing")
''')
    print("One kind: damage and points switched back and forth, level 60 with the window open, no page lost OK")

def interruptions(step):
    """The engine has one random stream: whatever interrupts the search, its numbers stay the same. step: how much of it an image holds, or a
    fast machine would be done before the first interruption. Two of them stop it at other places."""
    vm=rogue()
    vm.execute("login();open();saved=serialize(DeltaSimDB)")
    plain=vm.eval("serialize({values=values(),best=G.recommended,seed=S.seed})")
    vm=rogue()
    vm.globals().expected=vm.execute("return "+plain)
    vm.globals().mockGoals=None # the search waits for the window here
    vm.globals().step=step
    vm.execute('''
mockTicks(step);login();DeltaSimDB.goalsAuto=nil;S.seed=expected.seed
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
  -- Failed a few times on a machine under load, when each image held what the machine had time for. Never when asked to: sixty other ways to cut it,
  -- drawn by lot or regular, all gave the same numbers (31 December 2026). The message says what to look at.
  if w and w[1]==v[1] then assert(w[2]==v[2] and w[3]==v[3] and w[4]==v[4],key.." slot "..slot..": "..table.concat({tostring(v[1]),v[2],v[3],v[4],v[5]}," ").." without interruption, "..table.concat({tostring(w[1]),w[2],w[3],w[4],w[5]}," ").." with");checked=checked+1 end
 end
end
assert(checked>250 and G.recommended==expected.best,checked)
''')
    print("Interruptions, %s ms at each look at the clock: combat, closing, another page, a comparison, a tooltip: same numbers as an uninterrupted search OK"%step)

def before_the_window():
    """Out of combat and with the window closed: the worn equipment, then the search. Nothing is left when it opens."""
    vm=rogue(length=45)
    vm.execute('''
told=0
local close=DeltaSim
local login_=login
function login() login_() end
login();S.worth.watch(function() told=told+1 end)
S.context.apply("raid");assert(not S.frame or not S.frame:IsShown())
-- Gently: each frame gives two milliseconds, and a fight can only end a little later.
local frames,long=0,0
local stopped
while advance() do
 frames=frames+1
 -- Combat stops everything at once, and nothing is lost of what was finished.
 if frames==60 then
  mockCombat=true;mockEvent("PLAYER_REGEN_DISABLED");local calls=engineCalls;for i=1,30 do advance() end
  assert(engineCalls==calls and not G.running and not S.worth.holding,"a fight during a fight");mockCombat=nil;mockEvent("PLAYER_REGEN_ENABLED")
 end
 assert(frames<400000,"never at rest")
end
local w=S.worth()
assert(w and w.n==200 and not w.rough and w.dps>100 and w.margin>0 and w.fight=="Raid" and told>=2,serialize(w))
assert(G.quiet and G.ready and not G.later and G.recommended and #G.shown>5)
-- The number is the one of the worn equipment, to the last digit, whatever is tried on the sheet.
local sum=DeltaSimEngine.Run(M.build(L.baseline(),DeltaSimDB),200,S.seed);assert(math.abs(sum.dps-w.dps)<1e-9)
assert(M.equip(S.sheet,8,nil));S.changed();assert(S.worth().dps==w.dps);S.undo()
-- The window opens on finished answers.
local calls=engineCalls;SlashCmdList.DELTASIM("");local n=0;while S.busy do advance();n=n+1 end
assert(engineCalls==calls and n<5 and S.results.iterations==200 and math.abs(S.results.dps-w.dps)<1e-9,engineCalls-calls)
E.navigate(2);S.Draw();for i=1,20 do advance() end;assert(engineCalls==calls and G.settled())
-- Another fight and back: its number comes at once.
S.context.apply("solo");mockDrain();local solo=S.worth();assert(solo.fight=="Solo" and solo.dps~=w.dps)
S.context.apply("raid");assert(S.worth().dps==w.dps);mockDrain()
S.frame:Hide();mockEvent("PLAYER_LOGOUT")
''')
    saved=vm.eval("serialize(DeltaSimDB)");dps=vm.eval("S.worth().dps")
    # The next session knows the number before any fight, and another outfit makes it leave.
    vm=rogue(length=45,saved=saved);vm.globals().before=dps
    vm.execute('''
engineCalls=0;login();assert(math.abs(S.worth().dps-before)<1e-6 and engineCalls==0,engineCalls)
gearT[8]=nil;mockEvent("PLAYER_EQUIPMENT_CHANGED");assert(S.worth()==nil);mockDrain();assert(S.worth().n==200 and S.worth().dps~=before)
''')
    # Switched off, nothing runs ahead. In points and below level 60 there is no number at all.
    vm=rogue(goals=False,length=45);vm.execute("login();assert(engineCalls==0 and S.worth()==nil and not G.sign)")
    vm=rogue(length=45);vm.execute("function UnitLevel() return 27 end login();assert(engineCalls==0 and S.worth()==nil)")
    print("Before the window: the worn equipment and the search, gently, stopped by combat, remembered, switched off OK")

def memory():
    vm=rogue()
    vm.execute("login();open();mockDrain(60000);mockEvent('PLAYER_LOGOUT')")
    saved=vm.eval("serialize(DeltaSimDB)")
    size=vm.eval("#serialize(S.state.goals)");assert size<90000,size
    vm=rogue(saved=saved)
    vm.execute('''
login();engineCalls=0;SlashCmdList.DELTASIM("")
local before=engineCalls
while S.busy do advance() end;before=engineCalls;search()
assert(G.ready and engineCalls==before and G.recommended=="quests" and G.together(G.place("quests")),engineCalls-before)
-- One piece changed: what fought for the other slots only says where to start, no number is reused.
gearT[8]=nil;mockEvent("PLAYER_EQUIPMENT_CHANGED");S.Draw()
local old
search(function() if G.collected and not old and not G.sign.context.base.gear[8] then old=0;for _,row in ipairs(G.rows) do if row.value and row.value.old then old=old+1 end end end end)
assert(old and old>20,tostring(old))
for _,p in ipairs(G.shown) do assert(not p.best.value.old and p.best.value.fresh and p.best.value.n>=24,G.name(p)) end
''')
    print("Memory: next session without a fight, one piece changed OK")

def another_fight():
    vm=rogue(length=45)
    vm.execute('''
login();SlashCmdList.DELTASIM("");while S.busy do advance() end
S.context.apply("solo");S.Draw();search();mockDrain(60000)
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
  -- A random suffix is only promised where players sell it under its name.
  assert(row.item.info.phase==1 and (row.item.info.suffix~=nil)==(row.item.suffix~=nil) and (not row.item.suffix or p.key=="auction") and DeltaSimProfiles.fits(row.item.info,v.slot))
 end
 if p.reach and p.kind~="world" and p.kind~="craft" and p.kind~="auction" then best=math.max(best,p.gain) end
end
local pick=assert(G.place(G.recommended));assert(pick.reach and pick.gain>=.5*best and pick.kind~="world" and pick.kind~="craft",G.name(pick).." "..pick.gain.." "..best)
-- Dungeons follow each other by the level of their loot.
local last=0;for _,p in ipairs(G.places) do if p.kind=="dungeon" then assert(p.level>=last);last=p.level end end
for _,c in ipairs(S.layout()) do if c.k=="label" then assert(not c.text:find("%d DPS"),c.text) end end
''')
        print(token,level,"goals: pieces within reach, dungeons by level, no fight and no DPS OK")

# Every "Try it" of the equipment pages, through its button. The outfit on trial has to be the one behind the number that was
# read: the same piece, the same enchant, the same profile.
TRIALS='''
function trials(own)
 local S,L,M,E,W=DeltaSim,DeltaSim.loot,DeltaSimProfiles,DeltaSim.essential,DeltaSim.workshop
 local count={kept=0,lost=0,bare=0,goals=0,bags=0}
 local function check(o,r,where,run)
  local base,slot=L.baseline(),r.slot
  local z,err,_,lost=L.trial(base,o,slot);assert(z,err)
  local worn=S.live.ench[slot]
  assert(z.ench[slot]==(not lost and worn or nil),"the number has another enchant")
  run();mockDrain(400000)
  assert(S.sheet.gear[slot]==o.id and S.sheet.ench[slot]==z.ench[slot] and S.sheet.suffix[slot]==z.suffix[slot],where..": "..M.slotNames[slot].." "..o.name.." enchant "..tostring(S.sheet.ench[slot]).." instead of "..tostring(z.ench[slot]))
  if S.engine and S.live.level==60 then assert(S.same(M.build(S.sheet,DeltaSimDB),M.build(z,DeltaSimDB)),where..": another profile") end
  -- The page says it, in the panel and in the tooltip of the number.
  local text=S.verdict.charm(r)
  assert((text~=nil)==(worn~=nil) and (r.lost~=nil)==(lost~=nil),where..": "..tostring(text))
  if text then assert(S.verdict.origin(r):find(r.lost or r.enchant,1,true)) end
  count[lost and "lost" or worn and "kept" or "bare"]=count[lost and "lost" or worn and "kept" or "bare"]+1
  count[where]=count[where]+1
  W.reset();mockDrain(400000);assert(not W.trying() and S.sheet.ench[slot]==worn)
 end
 for _,slot in ipairs(M.slots) do
  E.navigate(1);E.enter(1);E.pickSlot(slot)
  -- The search goes on meanwhile: the list is read again after each trial.
  local seen={}
  for _=1,12 do
   local o
   for _,q in ipairs(E.model().chart.options) do if not q.own and not seen[q.key] then o=q;break end end
   if not o then break end
   seen[o.key]=true;E.choice=o.key
   local v=E.model()
   assert(v.chart.selected.key==o.key and v.action and v.action.label==S.texts["action.wear"],o.name)
   check(o.item,v.chart.selected.verdict,o.entry and "bags" or "goals",v.action.run)
  end
 end
 E.enter(1)
 for _,item in ipairs(L.bags) do
  L.select(item);mockDrain(400000)
  local v=E.model()
  local e=v.selected
  if e.item==item and v.action.label==S.texts["action.try"] then check(item,e.focus,"bags",v.action.run) end
 end
 return count
end
'''
def trials():
    """What the player tries is what was measured: the piece takes the enchant of the one it replaces, from the bags and
    from the pieces to look for, at level 60 and below. An enchant that cannot follow is said, and left on both counts."""
    vm=rogue()
    vm.execute('''
enchT=DeltaSimPresets[3].ench
-- A gun with a scope, that a thrown weapon cannot take.
gearT[18]=2099
function GetInventoryItemLink(u,s) if gearT[s] then return mockItem(gearT[s],s==18 and 664 or enchT[s]) end end
login()
local thrown
for id,i in pairs(DeltaSimCatalog.items) do if i.ranged==4 and not i.leveling and (not thrown or id<thrown) then thrown=id end end
mockBags[0]={mockItem(17068),mockItem(8250),mockItem(18821),mockItem(9492),mockItem(12590),mockItem(thrown)}
mockEvent("BAG_UPDATE_DELAYED")
open();mockDrain(400000)
'''+TRIALS+'''
assert(S.live.ench[1] and S.live.ench[16] and S.live.ench[18]==664)
local n=trials()
assert(n.kept>=12 and n.lost>=1 and n.goals>=12 and n.bags>=6,n.kept.." "..n.lost.." "..n.bare.." "..n.goals.." "..n.bags)
said=string.format("%d pieces keep the enchant, %d cannot, %d places have none",n.kept,n.lost,n.bare)
assert(not S.lastDrawError)
-- In the workshop one piece follows another: an empty place, or a piece that cannot hold the enchant, keeps it for the
-- next one, and the list counts it already.
local W,M,L,E=S.workshop,DeltaSimProfiles,S.loot,S.essential
local R=W.rooms.pieces
for _,slot in ipairs({5,10,15,16}) do
 local worn=S.live.ench[slot]
 E.lab("pieces",slot);R.pick(slot,"item");mockDrain(400000);S.Draw()
 press(S.texts["slot.remove"]);mockDrain(400000);S.Draw()
 assert(not S.sheet.gear[slot] and not S.sheet.ench[slot] and S.sheet.aside[slot]==worn,"slot "..slot)
 local row;for _,q in ipairs(R.shown) do if q.id~=S.live.gear[slot] and not row then row=q end end
 local z=M.copy(S.sheet);row.apply(z);assert(z.ench[slot]==worn and not z.aside)
 press(S.describe.name(row.id));mockDrain(400000)
 assert(S.sheet.gear[slot]==row.id and S.sheet.ench[slot]==worn and not S.sheet.aside)
 W.reset();mockDrain(60000);assert(not W.trying() and not S.sheet.aside)
end
local gun;for id,i in pairs(DeltaSimCatalog.items) do if i.ranged==3 and not i.leveling and id~=2099 and (not gun or id<gun) then gun=id end end
W.change(function(b) M.equip(b,18,mockBags[0][6] and tonumber(mockBags[0][6]:match("item:(%d+)"))) end);assert(S.sheet.gear[18] and not S.sheet.ench[18] and S.sheet.aside[18]==664)
W.change(function(b) M.equip(b,18,gun) end);assert(S.sheet.gear[18]==gun and S.sheet.ench[18]==664 and not S.sheet.aside)
-- Without an enchant by choice, the place stays without.
W.reset();W.change(function(b) b.ench[5]=nil end);W.change(function(b) M.equip(b,5,DeltaSimPresets[1].gear[5]) end);assert(S.sheet.ench[5]==nil)
W.reset();mockDrain(60000);assert(not S.lastDrawError)
''')
    print("Tried from the bags and from the goals, level 60: %s, always the profile that was measured OK"%vm.globals().said)
    # A Paladin of level 39, with a shield in the bags and an enchant on a weapon held in both hands.
    vm=display.session("PALADIN",first=True,level=39)
    vm.execute('''
local worn={[1]=3836,[3]=4705,[5]=273035,[6]=273023,[7]=7455,[8]=273042,[10]=4107,[11]=1156,[13]=273298,[15]=281305,[16]=13042}
local ench={}
function GetInventoryItemID(_,slot) return worn[slot] end
function GetInventoryItemLink(_,slot) local id=worn[slot];if id then return mockItem(id,ench[slot],id==7455 and 12755 or id==281305 and 12733 or nil) end end
mockBags[0]={mockItem(274962),mockItem(9889,nil,12735)}
UnitFactionGroup=function() return "Alliance","Alliance" end
DeltaSimDB={duration=60,durationVariation=0,iterations=200}
mockEvent("ADDON_LOADED","DeltaSim")
-- Half of the pieces have the first enchant that fits them.
for _,slot in ipairs({5,8,10,15,16}) do
 for _,e in ipairs(DeltaSimCatalog.enchants) do if not ench[slot] and DeltaSimProfiles.enchantFits(e,DeltaSimCatalog.items[worn[slot]]) then ench[slot]=e.id end end
end
mockEvent("PLAYER_ENTERING_WORLD");mockDrain(400000)
SlashCmdList.DELTASIM("");mockDrain(400000)
'''+TRIALS+'''
assert(DeltaSim.live.ench[16] and DeltaSim.live.ench[5] and DeltaSim.facts.available())
local n=trials()
assert(n.kept>=6 and n.goals>=20,n.kept.." "..n.lost.." "..n.bare.." "..n.goals.." "..n.bags)
said=string.format("%d pieces keep the enchant, %d cannot, %d places have none",n.kept,n.lost,n.bare)
assert(not DeltaSim.lastDrawError)
''')
    print("Tried by a Paladin of level 39: %s OK"%vm.globals().said)

def auction():
    """With Auctionator and gold, the pieces that another player sells are a place of the map: known price, recent, within
    the means of the character. Without a price, nothing but the greens of the levels before 60, whose suffix is what to look for."""
    HOUSE='''
asked,gold,age=0,100,1
Auctionator={API={v1={GetAuctionPriceByItemID=function(who,id) assert(who=="DeltaSim");asked=asked+1;return id%5~=0 and (id%997+1)*1000 or nil end,GetAuctionAgeByItemID=function() return age end}}}
function GetMoney() return gold*10000 end
function house()
 local G,I=DeltaSim.goals,DeltaSim.insights
 local p=assert(G.place("auction"),"no auction house");assert(p.tier==1 and p.reach and asked>0 and #p.rows>0)
 priced=0
 for _,row in ipairs(p.rows) do if greens(row) then assert(DeltaSim.live.level<60) else
  priced=priced+1
  local src=row.where.auction;assert(src[1]==10 and src[6]<=gold and I.traded(row.item.id) and row.item.id%5~=0 and math.abs(src[6]-I.price(row.item.id))<1e-9)
  assert(DeltaSim.essential.origin(src):find("Hôtel des ventes, vers ",1,true))
 end end
 assert(priced>0)
 return p
end
function greens(row) return row.item.suffix~=nil and row.item.info.suffix~=nil and row.where.auction[6]==nil end
function bare() local p=DeltaSim.goals.place("auction");for _,row in ipairs(p and p.rows or {}) do if not greens(row) then return false end end return true end
'''
    vm=display.session("ROGUE",first=True,level=27)
    vm.execute(HOUSE+'''
local api=Auctionator;Auctionator=nil
mockEvent("ADDON_LOADED","DeltaSim");DeltaSimDB.duration,DeltaSimDB.durationVariation,DeltaSimDB.lootAuto=15,0,false;mockEvent("PLAYER_ENTERING_WORLD");mockDrain(60000)
local S,G,I=DeltaSim,DeltaSim.goals,DeltaSim.insights
SlashCmdList.DELTASIM("");S.essential.navigate(2);S.Draw();mockDrain(400000)
assert(G.ready and bare() and #G.place("auction").rows>3,"nobody gave a price")
Auctionator=api
local n=0
local function search() n=n+1;mockBags[0]={mockItem(n%2==1 and 1121 or 2041)};mockEvent("BAG_UPDATE_DELAYED");S.loot.scanBags();S.Draw();mockDrain(400000);assert(G.ready and not G.error,G.error) end
search();local p=house()
-- An old price is no price, and an empty purse buys nothing.
age=30;assert(not I.price(p.rows[1].item.id));age=nil;gold=0;search();assert(bare())
assert(not S.lastDrawError)
''')
    vm=rogue()
    vm.execute(HOUSE+'login();open();E.navigate(2);S.Draw();house();assert(not S.lastDrawError)')
    print("Auction house: a known price, recent, within the means of the character, at levels 27 and 60 OK")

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

def missed(name="DRUID.bear"):
    """Against every piece of the game: the page of a slot never says "nothing better" when something is, and hardly misses the best one. A player
    wore a set, and the prize that it had on paper hid all the others (29 December 2026)."""
    from pathlib import Path
    tools=str(Path(__file__).resolve().parents[1]/"tools")
    if tools not in sys.path:sys.path.insert(0,tools)
    import advice
    token,role=(name.split(".")+[None])[:2]
    side="Horde" if token=="SHAMAN" else "Alliance"
    worn,code=advice.session(token,role,60,side,"",lang="fr").execute('''local S=DeltaSim;local b;for _,x in ipairs(S.class.builds) do if not S.roles.now or x.role==S.roles.now.key then b=b or x end end
local t={};for k,v in pairs(b.gear) do t[#t+1]=k.."="..v..(b.suffix and b.suffix[k] and "/"..b.suffix[k] or "") end;return table.concat(t,","),b.code''')
    vm=advice.session(token,role,60,side,worn,lang="fr",talents=code)
    print(name+vm.execute(r'''
local S,M,db=DeltaSim,DeltaSimProfiles,DeltaSimCatalog
local G,Q,L=S.goals,S.guess,S.loot
DeltaSimDB.lootAuto=true;DeltaSimDB.goalsAuto=true
if not S.frame:IsShown() then SlashCmdList.DELTASIM("") end
S.essential.navigate(1);S.Draw();local pools;for i=1,3000 do if G.work and G.work.pools then pools=G.work.pools;break end;pcall(mockDrain,1) end;assert(pools)
for i=1,60 do pcall(mockDrain,20000);if G.ready then break end end
assert(G.ready and not G.error,tostring(G.error or G.blocked))
local base=L.baseline();local ref=M.build(base,DeltaSimDB);local dps=S.scale(Q.dps(Q.model(ref)))
-- A place with one piece alone is read again like the others.
do local read={};for _,row in ipairs(G.rows) do read[row]=true end
 for _,pool in pairs(pools) do local row=pool[1];if #pool==1 and row.shy and not read[row] and (pool.fam<16 or pool.fam==17) then
  local item=L.parse("item:"..row.id);for _,slot in ipairs(item.slots) do local p=L.replacement(base,item,slot);local v=p and Q.tell(ref,p);assert(not v or v.delta-v.margin<=.003*dps,row.info.name.." is alone in its place, better, and was never read") end
 end end end
local ids,mine={},G.owned();for id,i in pairs(db.items) do if type(i)=="table" and i.kind and i.ilvl and not i.suffix and not mine[id] and S.planner.fitsPhase(i,S.planner.defaultPhase()) and G.from(id,nil,true) then ids[#ids+1]=id end end
table.sort(ids)
local places,left=0,{}
for _,slot in ipairs({1,2,3,15,5,9,10,6,7,8,11,13}) do
 local best,which=0,nil
 for _,id in ipairs(ids) do if M.fits(db.items[id],slot) then
  local item=L.parse("item:"..id);local p=item and L.replacement(base,item,slot);local v=p and Q.tell(ref,p)
  if v and v.delta-v.margin>best then best,which=v.delta-v.margin,id end
 end end
 local own,list=0,G.list(slot)
 for _,one in ipairs(list) do local p=L.replacement(base,one.row.item,slot);local v=p and Q.tell(ref,p);own=math.max(own,v and v.delta-v.margin or 0) end
 places=places+1
 if which and best-own>.003*dps then
  assert(#list>0,db.items[which].name.." is better, and the page says that nothing is")
  local seen;for _,row in ipairs(G.rows) do seen=seen or row.item.id==which end
  if not seen then left[#left+1]=db.items[which].name end
 end
end
assert(#left<=1,table.concat(left,", ").." never read")
return (": %d places against %d pieces of the game, %d read, never nothing better in the place of something OK"):format(places,#ids,#G.rows)'''))

def stopped(name):
    """The second look at the places (Goals.lua, widen) is stopped by a fight, another page, a closed window: it starts again and forgets nothing."""
    import shares
    def rows(cut):
        vm=shares.raider(*(name.split(".")+[None])[:2]);vm.globals().cut=cut
        return vm.execute(r'''
local S,G=DeltaSim,DeltaSim.goals
DeltaSimDB.lootAuto=true;DeltaSimDB.goalsAuto=true;S.seed=4242
if not S.frame:IsShown() then SlashCmdList.DELTASIM("") end
G.forget();S.guess.forget();S.essential.navigate(2);S.Draw()
-- Two or three pieces for each image: a fast machine would take this second look in one.
if cut then mockTicks(2) end
local ways={function() S.essential.navigate(4);S.Draw() end,function() mockCombat=true;mockEvent("PLAYER_REGEN_DISABLED") end,function() S.frame:Hide() end}
local first,next,done
for i=1,200000 do
 advance()
 if G.collected and not first then first=#G.rows;next=first+3 end
 if cut and first and #ways>0 and #G.rows>=next then
  table.remove(ways,1)();for j=1,5 do advance() end;done=(done or 0)+1
  mockCombat=nil;mockEvent("PLAYER_REGEN_ENABLED");if not S.frame:IsShown() then SlashCmdList.DELTASIM("") end;S.essential.navigate(2);S.Draw();next=#G.rows+3
 end
 if G.ready then break end
end
assert(G.ready and not G.error,tostring(G.error));assert(not cut or done==3,"stopped "..tostring(done).." times")
local ids={};for _,row in ipairs(G.rows) do ids[#ids+1]=row.key end;table.sort(ids);return first,table.concat(ids," ")''')
    first,whole=rows(False);again=rows(True)[1]
    assert whole==again,(len(whole.split()),len(again.split()))
    assert len(whole.split())>first+10
    print(name+": %d pieces, %d of them from the second look, the same when it is stopped three times OK"%(len(whole.split()),len(whole.split())-first))

def studied(name="SHAMAN.enhancement"):
    """The piece that he reads on the page of a slot has fights until its number is worth reading. The others keep theirs, and its own pieces too."""
    import shares
    vm=shares.raider(*name.split("."))
    print(vm.execute(r"""
local E,G,S=DeltaSim.essential,DeltaSim.goals,DeltaSim
DeltaSimDB.lootAuto,DeltaSimDB.goalsAuto=true,true
if not S.frame or not S.frame:IsShown() then SlashCmdList.DELTASIM("") end
local function rest() for i=1,60 do S.Draw();mockDrain(60000);if G.quiet and S.auto.idle() then return end end;error("never at rest "..tostring(G.error)) end
local read,before,most=0,{},0
for _,slot in ipairs({18,13,11,16}) do
 E.enter(1,slot);S.Draw();rest()
 local c=E.model().chart
 for _,o in ipairs(c.options) do if o.row and o.value.delta then before[o.key]={o.value.delta,o.value.n} end end
 for _,o in ipairs(c.options) do if o.row and o.value.margin and not G.known(o.value) and read<6 then
  E.choice=o.key;S.Draw();rest()
  local v=o.row.values[slot]
  assert(v.fresh and G.known(v),o.name..": "..v.delta.." give or take "..v.margin.." after "..v.n)
  assert(E.model().chart.selected.value.n==v.n and v.n<=600);read,most=read+1,math.max(most,v.n)
  -- The others did not move.
  for _,q in ipairs(E.model().chart.options) do local b=before[q.key];if b and q.key~=o.key and q.key~=E.choice and not q.row.values[slot].fresh then assert(q.value.delta==b[1] and q.value.n==b[2],q.name) end end
  before[o.key]={v.delta,v.n}
  -- Read once: the same page asks for nothing more.
  S.Draw();assert(G.quiet and not G.holding)
 end end
end
assert(read>0,"every number was known already")
return S.class.key..": "..read.." pieces read on their page, up to "..most.." fights, the others as they were OK" """))

PARTS=("studied","missed","stopped","kills","numbers","together","reach","sources","quests","on_the_map","one_kind","interruptions","before_the_window","memory","another_fight","follow","waiting","leveling","trials","auction","nearby","turned_in")
if __name__=="__main__":
    import parallel
    parallel.run("goals",[(name,args) for name in [a for a in sys.argv[1:] if a in PARTS] or PARTS for args in ([("DRUID.bear",),("PALADIN.retribution",),("PRIEST.holy",),("WARRIOR.tank",),("HUNTER",)] if name=="missed" else [("WARRIOR.tank",),("PRIEST.holy",)] if name=="stopped" else [(.2,),(1,)] if name=="interruptions" else [()])])
    print("Goals by difficulty OK")
