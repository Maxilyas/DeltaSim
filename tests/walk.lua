-- A walk through every view of the addon, for tests/english.py: pages, rooms, small windows, tooltips and
-- chat lines. steps(token,level,mode) returns a coroutine. Each step is a name, a kind and what is on screen: the
-- drawing commands of a window with its size, or lines of text. Nothing here looks for a word on screen, so that the
-- same walk runs in every language.
local clockTime=0
-- A clock of its own: the same walk always takes the same frames.
function debugprofilestop() clockTime=clockTime+.4;return clockTime end
function UnitName() return "Elara" end
local calm=function(n) for i=1,n or 40 do advance() end end
local function pump(limit)
 local S=DeltaSim
 local n=0
 while (S.busy or S.bench.awake or S.goals.awake or S.auto.done<S.auto.total) and n<(limit or 40000) do advance();n=n+1 end
 for i=1,30 do advance() end
end
local function settle(limit)
 local S=DeltaSim
 pump(limit)
 for _,part in ipairs({"auto","bench","goals","fight","ideal","reminders","companion","tracker"}) do
  local x=S[part] and (S[part].lastError or S[part].lastTipError or type(S[part].error)=="string" and S[part].error)
  assert(not x,part.." "..tostring(x))
 end
 assert(not S.lastDrawError,tostring(S.lastDrawError))
end
walkSettle=settle
-- ---- the equipment of each level: something for every slot that the class can wear, and bags with every kind of answer
local function outfit(level)
 local db,M=DeltaSimCatalog,DeltaSimProfiles
 local need=setmetatable({},{__index=function(_,id) return DeltaSimLevels[id] or 60 end})
 local best,spare={},{}
 local pool={}
 local both={}
 for id,i in pairs(db.items) do both[id]=i end
 -- The pieces of the levels before 60 join the catalogue at the login (Armory.lua): asked a little earlier here.
 if level<60 then DeltaSimArmory.extend();for id,i in pairs(db.items) do both[id]=i end end
 for id,i in pairs(both) do if i.ilvl and not i.faction then pool[#pool+1]=id end end
 table.sort(pool)
 for _,slot in ipairs(M.slots) do
  local list={}
  for _,id in ipairs(pool) do
   local i=both[id]
   if M.fits(i,slot) and need[id]<=level and (level>=60 or i.ilvl<=level+3) then list[#list+1]=id end
  end
  table.sort(list,function(a,b) if both[a].ilvl~=both[b].ilvl then return both[a].ilvl>both[b].ilvl end return a<b end)
  local at=math.max(1,math.ceil(#list*.3))
  if #list>0 and (level>10 or slot==16 or slot==5 or slot==8) then best[slot]=list[at] end
  spare[slot]=list
 end
 return best,spare,both,pool,need
end
local function secondHand(both,best)
 if best[16] and both[best[16]].hand==4 then best[17]=nil end
end
function mockWorld(token,level)
 mockLevel=level
 local M=DeltaSimProfiles
 local best,spare,both,pool,need=outfit(level)
 worn,enchant={},{}
 if level==60 then
  local p=DeltaSimPresets[token=="ROGUE" and 3 or 1]
  worn,enchant=M.copy(p.gear),M.copy(p.ench)
  worn[13]=nil;enchant[13]=nil
 else worn=best;secondHand(both,worn) end
 function GetInventoryItemID(_,s) return worn[s] end
 function GetInventoryItemLink(_,s)
  local i=both[worn[s]]
  return worn[s] and mockItem(worn[s],enchant[s],i and i.suffix and i.suffix[1]) or nil
 end
 function UnitFactionGroup() return "Alliance" end
 function CanDualWield() return level>=10 end
 -- One better, one weaker and one for later in several places, then what cannot be compared.
 local bag={}
 local function put(id) if id and #bag<16 then bag[#bag+1]=mockItem(id,0,both[id].suffix and both[id].suffix[1]) end end
 for _,slot in ipairs({16,5,18,11,13,10,17}) do local list=spare[slot];put(list[1]);if slot<17 then put(list[math.ceil(#list*.8)]) end end
 for _,id in ipairs(pool) do local i=both[id];if need[id]>level and need[id]<=level+4 and M.fits(i,8) then put(id);break end end
 if level==60 then for _,id in ipairs({17068,19120,18821}) do if both[id] then table.insert(bag,1,mockItem(id)) end end end
 if level>=50 and level<60 then for _,id in ipairs({17068,8250,18821}) do if both[id] then table.insert(bag,1,mockItem(id)) end end end
 mockBags={[0]=bag}
 mockBanked={}
 for _,slot in ipairs({6,7,15}) do local list=spare[slot];if list[1] then mockBanked[#mockBanked+1]=mockItem(list[1],0,both[list[1]].suffix and both[list[1]].suffix[1]) end end
 walkPool={spare=spare,both=both,need=need}
end
-- ---- the client: talents to place, techniques to learn, weapon skills, prices, quests
local taught={[13]={1766,1856},[28]={1766,1856,8647},[46]={1766},[58]={1766}}
function mockClient(token)
 local free=2
 local C=mockWords
 C_ClassTalents={HasUnspentTalentPoints=function() return free>0,free,0 end}
 C_SpellBook={GetCurrentLevelSpells=function(level) return taught[level] end,IsSpellKnown=function() return false end}
 local spells={[1766]=C.kick,[1856]=C.vanish,[8647]=C.expose}
 C_Spell={GetSpellName=function(id) return spells[id] end,GetSpellSubtext=function(id) return spells[id] and C.rank or "" end}
 C_SkillInfo={GetSkillLineInfoByID=function(id) local w=C.skills[id];return w and {skillID=id,name=w,rank=id%2==0 and 1 or mockLevel*5,maxRank=mockLevel*5,modifier=0} or nil end}
 C_PlayerInfo={CanUseItem=function(id) local i=DeltaSimCatalog.items[id];return not (i and i.wt=="Mace" and token=="ROGUE") end}
 Auctionator={API={v1={GetAuctionPriceByItemID=function(_,id) return id%5~=0 and (id%977+1)*300 or nil end}}}
 C_TradeSkillUI={GetRecipeSchematic=function(id) return {reagentSlotSchematics={{required=true,quantityRequired=id%5+1,reagents={{itemID=10940+id%7}}}}} end}
 C_Item=C_Item or {}
 C_Item.GetItemInfoInstant=function(link)
  local id=tonumber(tostring(link):match("item:(%d+)"))
  return id,"","",DeltaSimCatalog.items[id] and "INVTYPE_HAND" or id==99999 and "INVTYPE_FEET" or "",0,4,2
 end
 C_Item.GetItemInfo=function(link)
  local id=tonumber(tostring(link):match("item:(%d+)")) or tonumber(link)
  return "x",link,2,10,DeltaSimLevels[id] or 0,"","",1,"INVTYPE_HAND",0,1234*(1+id%9)
 end
 C_QuestLog={ShouldShowQuestRewards=function() return true end,IsOnQuest=function(id) return id%3==0 end,IsQuestFlaggedCompleted=function(id) return id%7==0 end}
 QuestFrame=CreateFrame("Frame","QuestFrame");QuestFrame:Hide()
 offer,given={},{}
 function GetQuestID() return 777 end
 function GetNumQuestChoices() return #offer end
 function GetNumQuestRewards() return #given end
 local function pool(kind) return kind=="choice" and offer or given end
 function GetQuestItemInfoLootType() return 0 end
 function GetQuestItemInfo(kind,i) local id=pool(kind)[i];return (DeltaSimCatalog.items[id] or {}).name or "Thing "..id,134400,1,2,true,id end
 function GetQuestItemLink(kind,i) return mockItem(pool(kind)[i],0,(DeltaSimCatalog.items[pool(kind)[i]] or {}).suffix and DeltaSimCatalog.items[pool(kind)[i]].suffix[1]) end
end
-- ---- the walk. visit gives one screen to the test.
local yield=coroutine.yield
local S
local function main(name) S.Draw();assert(not S.lastDrawError,name..": "..tostring(S.lastDrawError));local w,h=S.extent();yield(name,"window",S.layout(),w,h) end
local function lines(name,list) yield(name,"text",list) end
local printedBefore=0
local function said(name)
 local t={}
 for j=printedBefore+1,#printed do t[#t+1]=printed[j] end
 printedBefore=#printed
 if #t>0 then lines(name,t) end
end
local function small(name)
 if S.reminderFrame and S.reminderFrame:IsShown() then assert(not S.reminderError,S.reminderError);local w,h=S.reminders.size(#S.reminders.rows);yield(name.." card","window",S.reminderLayout(S.reminders.rows),w,h) end
 if S.questFrame and S.questFrame:IsShown() then assert(not S.questError,S.questError);local w,h=S.quests.size(#S.quests.entries);yield(name.." quest","window",S.questLayout(S.quests.entries),w,h) end
 if S.rollFrame and S.rollFrame:IsShown() then assert(not S.rollError,S.rollError);yield(name.." roll","window",S.rollLayout(S.loot.active),S.rollSize[1],S.rollSize[2]) end
 local g=S.goals.tracked and S.goals.tracked()
 if g and S.trackerFrame and S.trackerFrame:IsShown() then assert(not S.trackerError,S.trackerError);local list,w,h=S.trackerLayout(g);yield(name.." tracker","window",list,w,h) end
end
local function tip(name,link)
 for _,shift in ipairs({false,true}) do
  function IsShiftKeyDown() return shift end
  GameTooltip:hover(link);calm(60);settle()
  lines(name..(shift and " +" or ""),{GameTooltip:body()})
  GameTooltip:Hide()
 end
 IsShiftKeyDown=nil
end
local function equipment(low)
 local E=S.essential
 E.navigate(1);main("gear")
 for j=1,3 do E.setSource(j);main("gear source "..j) end
 E.setSource(1)
 local n=#(S.essentialModel().items or {})
 for j=1,n do local e=S.essentialModel().items[j];if e then e.open();main("gear piece "..j);for k,row in ipairs(S.essentialModel().selected and S.essentialModel().selected.rows or {}) do if k==2 then row.choose();main("gear piece "..j.." other") end end end end
 for _,slot in ipairs({16,1,13,18,5}) do
  E.enter(1);E.pickSlot(slot);main("slot "..slot);settle()
  main("slot "..slot.." settled")
  local options=S.essentialModel().chart.options
  for j,o in ipairs(options) do if j<=(slot==16 and 9 or 2) then o.open();main("slot "..slot.." option "..j) end end
 end
 E.enter(1)
end
local function goals()
 local E=S.essential
 E.navigate(2);main("goals");settle();main("goals settled")
 local map=S.essentialModel().map
 for j=1,#map.places do
  S.essentialModel().map.places[j].open();main("goals place "..j)
  E.all=true;main("goals place "..j.." all");E.scroll(8);main("goals place "..j.." all further");E.all=nil;E.first=1
 end
 local place=S.essentialModel().map.places[1]
 if place then S.goals.follow(place.key);main("goals followed");small("goals");S.goals.follow(place.key) end
end
-- The way of the character: the first point, then steps of every kind, each one chosen.
local function way(level)
 local E,H,X,M=S.essential,S.history,S.exchange,DeltaSimProfiles
 function GetAverageItemLevel() return level+2,level+1,level+1 end
 S.read();if not H.kind() then return end
 E.navigate(3);main("fight and way");E.face("past");main("way of one");settle();main("way of one settled")
 local function pack(changes) local o={gear=M.copy(S.live.gear),ench=M.copy(S.live.ench),suffix=M.copy(S.live.suffix)};for slot,id in pairs(changes) do o.gear[slot]=id or nil;o.ench[slot],o.suffix[slot]=nil,nil end;return X.pack(o) end
 local all={[1]=false,[2]=false,[3]=false,[7]=false,[8]=false,[9]=false}
 local steps={{},{[10]=false},{[16]=999999},{[10]=false},all,{[5]=999998}}
 S.state.levels,S.state.history={},{}
 for j,changes in ipairs(steps) do
  S.state.levels[10+j]={i=9+j%4,o=pack(changes)}
  if level==60 then S.state.history[j]={at=j*86400*40,o=pack(changes),t=j==4 and DeltaSimPresets[S.class.key=="ROGUE" and 1 or 2].code or nil} end
 end
 local calendar=date
 function date(_,at) local n=math.floor((at or 0)/86400);return {year=1970,month=math.floor(n/30)%12+1,day=n%30+1} end
 main("way waiting");settle();main("way")
 local function each(name) local n=0;for _,c in ipairs(S.layout()) do if c.k=="hit" and c.fn and c.h>250 then n=n+1;c.fn();main(name.." "..n) end end end
 each("way step")
 if level==60 then H.before=true;main("way before 60");each("way level");H.before=nil end
 S.state.levels,S.state.history,H.key=nil,nil,nil
 date=calendar
 E.face()
end
-- The real fights at any level, and the logbook: nothing yet, one fight, a whole level with two weapons and a pet, the text to
-- copy, and the DPS of each level.
local function dealt(level)
 local E,R,L,H=S.essential,S.review,S.logbook,S.history
 E.navigate(3);E.face("real");main("real of "..level)
 S.state.reviews={{at=1,label="Vieux sanglier",dps=36.4,total=728,duration=20,source="1/20/728",spells={[0]=400,[1752]=212.5,[99999999]=20},swings={[0]=8,[1]=11,[2]=0},casts={[1752]=3},pet={[0]=70,[17253]=25.5},petCasts={[17253]=2}}}
 R.choose(1);main("real one fight")
 -- One that he healed beside it, whatever he plays today; then, for who heals at level 60, with his mana and real healers.
 local copy=DeltaSimProfiles.copy
 local sheet=S.sheet and S.engine and copy(S.sheet)
 local function healed(left) return {at=1,label="Ancient of Decay of the old forest",dps=1476.4,total=1476.4*214,duration=214,heals=true,boss=true,crowd=true,left=left,carried={12,10},snapshot=sheet and {sheet=sheet,target=copy(DeltaSimDB.target)} or nil,
  spells={[9841]=90000,[25903]=66000,[1313381]=99,[99999999]=20},casts={[9841]=31,[20930]=17,[1240827]=1}} end
 for _,left in ipairs({1,.12,.03,false}) do
  table.insert(S.state.reviews,1,healed(left or nil));R.choose(1);main("real healed, left "..tostring(left))
  if left==1 then R.compare();settle();main("real healed, compared") end
 end
 lines("real sentences of who heals",{S.share.fight(S.state.reviews[1]),S.share.fight({dps=402,duration=94,label="?",heals=true})})
 while #S.state.reviews>1 do table.remove(S.state.reviews,1) end;R.choose(1)
 L.set(true);main("log on")
 local rows,levels={},{}
 for j=1,14 do rows[j]=(j%2+1)..";"..level..";elite;1190;1;1;"..(12+j)..";"..(300+20*j)..";0="..(150+j)..",1752=90/2,p0=40,p17253=30/2;6/8/0" end
 for _,at in ipairs({math.max(1,level-2),math.max(1,level-1),level}) do levels[at]={12,240,at*300,5000,at*at*8000,at*6200,at,at*2} end
 -- The same fights, healed, for who heals.
 if R.heals() then for j=1,#rows do rows[j]="s"..rows[j] end end
 S.state.log={on=true,last=2,rows=rows,levels=levels,heals=levels,sheets={level..";;16=2140;;;ap=90",level..";;16=10823;;;ap=99"}}
 L.known=nil;R.whole=true;main("log level")
 lines("real sentences of "..level,{S.share.fight(L.level(level,R.heals())),S.share.fight(S.state.reviews[1])})
 E.navigate(1);settle();main("gear with a measured DPS");E.navigate(3);E.face("real")
 R.copy=true;main("log copy");R.confirm="book";main("log clear");R.copy,R.confirm=nil,nil
 if H.kind() then
  E.face("past");H.real=true;main("way of the DPS")
  for _,c in ipairs(S.layout()) do if c.k=="hit" and c.fn and c.h>250 then c.fn();main("way of the DPS, a level") end end
  if level==60 then H.before=true;main("way of the DPS before 60");H.before=nil end
  H.real,H.key=nil,nil
 end
 S.state.log,S.state.reviews,R.row,R.whole=nil,nil,nil,nil
 E.face()
end
local function combat(level)
 local E=S.essential
 E.navigate(3);main("fight waiting");settle();main("fight")
 way(level);dealt(level)
 -- A class without an engine has a page for its roles instead.
 -- With the beta, the first of his roles that fights ends this page.
 if not S.engine then for j=1,#S.roles.list do if S.engine then break end;S.roles.choose(S.roles.list[j].key);settle();main("role "..j);E.navigate(1);settle();main("gear as role "..j);E.navigate(3) end;S.roles.choose(nil);return end
 if level==60 and not S.ep then
  S.simulate(true,true,true);settle();main("fight weights")
  for _,c in ipairs(S.essentialModel().contexts or {}) do c.run();settle();main("fight "..c.label) end
  E.real=true;main("real empty")
  local R=S.review
  R.form=true;R.error=nil;main("real form")
  R.dps,R.seconds="x","5";R.manual();main("real form error")
  R.dps,R.seconds="432,5","95";R.manual();main("real manual")
  S.state.reviews[1].spells={[0]=9000,[11294]=12000,[13750]=100};R.compare();settle();main("real compared")
  S.state.reviews[1].model=300;main("real above")
  local r=S.state.reviews[1];lines("real sentences",{S.share.fight(r),S.share.fight({dps=1402,duration=94,label="Onyxia",boss=true}),S.share.fight({dps=402,duration=94,label="?"})})
  S.state.reviews[1].warn=nil;S.state.reviews[1].source="x";main("real check")
  R.import(true);main("real import");R.confirm="list";main("real sure");R.confirm=nil
  S.state.reviews[1].duration=2000;R.compare();main("real too long")
  E.real=nil
 end
end
local function settings()
 local E=S.essential
 E.navigate(4)
 for j=1,5 do E.settings=j;main("settings "..j) end
end
local function workshop(level)
 local E,W=S.essential,S.workshop
 -- One of the long searches (Search.lua), its first frames, its first answer, then its end.
 local function seek(name,kind)
  local Q,P=S.search,S.planner
  Q.start(kind);for j=1,3 do advance() end;main(name.." starting")
  local n=0;while P.running and not Q[kind].best and n<60000 do advance();n=n+1 end
  main(name.." so far");while P.running do advance() end
  assert(not P.lastError,P.lastError);main(name.." done")
 end
 E.navigate(5);main("workshop")
 local P,Z=W.rooms.pieces,W.rooms
 for _,q in ipairs({{16,"item"},{16,"enchant"},{16,"poison"},{16,"stone"},{17,"stone"},{10,"enchant"},{8,"item"},{13,"item"},{18,"item"}}) do
  W.enter("pieces");P.pick(q[1],q[2]);main("pieces "..q[1].." "..q[2].." waiting");settle();main("pieces "..q[1].." "..q[2])
 end
 P.pick(16,"item")
 for _,f in ipairs({"easy","mine","wish","all"}) do P.filter=f;main("pieces "..f);settle();main("pieces "..f.." settled") end
 P.query="zzzz";main("pieces nothing");P.query=""
 local rows=P.shown or {}
 main("pieces again")
 for _,row in ipairs(P.shown) do if row.apply and not (row.value and row.value.same) and row.id~=S.sheet.gear[16] then W.change(row.apply);settle();main("trial");break end end
 P.pick(16,"suffix");main("pieces suffix")
 S.insights.toggle(P.shown[1] and P.shown[1].id or 1);said("wish")
 P.filter="wish";main("pieces wish one");settle();main("pieces wish settled");P.filter="all"
 W.change(function(z) local ok,err=DeltaSimProfiles.equip(z,16,nil);if not ok then return err end end);settle();main("slot emptied")
 W.undo();settle();main("undone")
 if S.engine and level==60 and not S.ep then
  P.pick(9,"enchant");P.whole=true;main("whole");settle();main("whole settled");P.gold=true;main("whole by gold");P.whole,P.gold=nil,nil
 end
 W.reset();settle();main("reset")
 if W.useful("talents") then
  local T=Z.talents
  W.enter("talents");main("talents waiting");settle();main("talents")
  if T.walking() then
   T.view="list";main("destinations")
   local list=S.companion.builds();S.companion.choose(list[2]);T.view="trees";main("road")
   S.companion.choose(list[#list]);main("road 2")
   S.companion.edit(DeltaSimData.talentTrees[1].talents[1],1);main("road edited")
   S.message=S.companion.edit(DeltaSimData.talentTrees[1].talents[#DeltaSimData.talentTrees[1].talents],1);main("road refused");S.message=nil
   S.state.road={code="99999999999999",name="Ancienne"};main("road lost");S.companion.choose(nil);main("road none")
   S.companion.choose(list[1])
  else
   T.models=true;main("models waiting");settle();main("models");T.models=nil;T.races=true;settle();main("races");T.races=nil
   W.change(function(b) b.talents={} end);main("talents empty");settle()
   main("talents empty settled");W.undo();settle()
   T.show("best");settle();main("best talents");seek("best talents","talents")
   for j=1,#S.search.found("talents").answers do T.pick=j;main("best talents "..j);T.first=99;main("best talents "..j.." further");T.first=1 end
   S.search.start("talents");for j=1,9 do advance() end;S.search.stop();S.search.lock(next(S.sheet.talents));S.search.lock(next(S.sheet.talents));main("best talents stopped")
   for key in pairs(S.sheet.talents) do S.search.keep[key]=true end;seek("best talents kept","talents");S.search.keep={};T.show("trees")
  end
 end
 if W.useful("prep") then
  local R=Z.prep
  W.enter("prep")
  for _,p in ipairs({"group","drink","enemy"}) do R.part=p;main("prep "..p.." waiting");settle();main("prep "..p) end
  R.part="drink"
  for _,k in ipairs({"potion","elixir","food","other"}) do R.kind=k;R.first=1;main("prep "..k);R.first=9;main("prep "..k.." further") end
  R.query="a";main("prep query");R.query="";R.kind="all";R.first=1;R.part="group"
  W.change(function(b) DeltaSimProfiles.prepareRaid(b,true,S.state) end,S.text("prep.raidDone"));settle();main("prep raid")
 end
 if W.useful("target") then
  local R=Z.target
  W.enter("target");main("target waiting");settle();main("target");R.first=9;main("target further");R.first=1
  W.fight(function(d) d.target.count=5;d.target.pauseLen=5;d.target.bleeding=true end);settle();main("target many")
  W.fight(function(d) d.target.count=nil;d.target.pauseLen=nil;d.followTarget=true end);main("target followed")
  for j=1,#DeltaSimProfiles.mobNames do W.fight(function(d) d.target.mob=j-1;d.target.family=nil end);main("target creature "..j) end
  for j=1,#S.encounter.presets do S.encounter.select(j);main("target preset "..j) end
  R.where=true;main("places waiting");settle();main("places")
  for key in pairs({forest=1}) do for id,b in ipairs(S.biomes.list) do W.fight(function(d) S.biomes.clear(d.target);S.biomes.set(d.target,id,true) end);main("place "..b.key) end end
  W.fight(function(d) S.biomes.clear(d.target) end);R.where=nil
  if S.mana and S.mana.hunter then R.pets=true;main("pets waiting");settle();main("pets");R.pets=nil end
  R.tune=true;main("habits");seek("habits","habits")
  W.change(function(b) if S.class.key=="PALADIN" then b.options.seal,b.options.noHammer="righteous",true elseif S.class.key=="HUNTER" then b.options.noAimed,b.options.style=true,"sv_melee" else b.options.useSnD,b.options.evisCP=false,3 end end)
  settle();seek("habits to change","habits");R.tune=nil;W.undo()
  S.context.apply("raid");settle()
 end
 if W.useful("sets") then
  local R=Z.sets
  W.enter("sets");main("sets waiting");settle();main("sets")
  R.keep();main("sets kept");R.models=true;main("sets models waiting");settle();main("sets models")
  for _,row in ipairs(R.shown) do R.key=row.key;main("sets "..row.key) end
  R.sure=R.key;main("sets sure");R.sure=nil;R.models=false
  -- The outfit of another player, and every reason why it cannot be read.
  local view,who=S.inspect.view,{unit="target",guid="Player-1-0002",name="Kaelis",class=S.text("class."..S.class.key),level=60}
  for _,why in ipairs({"none","self","class","enemy","hidden","open","far","refused","slow","reading","silent","gone","empty","again","ready"}) do
   S.inspect.view=function() return why~="none" and why~="hidden" and who or nil,why~="ready" and why or nil,why=="far" or why=="again" or why=="ready" end
   main("strip "..why)
  end
  S.inspect.view=view
  local twin=DeltaSimPresets[1]
  local o={name="Kaelis",guid=who.guid,gear=DeltaSimProfiles.copy(twin.gear),ench=DeltaSimProfiles.copy(twin.ench),suffix={},miss={[1]=true},read=16,bare=1}
  o.gear[1]=nil;S.inspect.seen={o};R.meet(o);main("other waiting");settle();main("other");R.line=6;main("other further");R.line=1
  lines("outfit sentences",{S.share.outfit(R.picked) or "",S.share.outfit({name="x",outfit={},shown={gear={}},parts={},talents=true,value={n=200,delta=2,margin=5}}) or "",S.share.outfit({trial=true,name="x",outfit={},shown={gear={}},parts={},value={n=200,delta=20,margin=5,note="?"}}) or ""})
  local n=#S.state.saved
  R.adopt(R.picked);main("other kept");settle();lines("kept",{S.share.outfit(R.picked) or ""})
  if #S.state.saved>n then table.remove(S.state.saved,1) end;R.key,R.stamp=nil,(R.stamp or 0)+1
  R.view="trade";main("trade")
  local text=S.exchange.export(S.sheet)
  for j,typed in ipairs({text,"nonsense",'{"class":"mage","gear":{"items":[{"id":1}]}}','{"gear":{"items":[{"id":1}]}}'}) do
   local got,why=S.exchange.import(typed)
   if got then
    for _,c in ipairs(S.layout()) do if c.k=="input" and c.key=="import" then c.fn(typed) end end;settle()
   else R.report=why end
   main("trade "..j)
  end
  for _,got in ipairs({{read=2,unknown=1,enchants=1},{read=1,unknown=3,enchants=2,talents={}}}) do
   local import=S.exchange.import
   S.exchange.import=function() got.gear,got.ench,got.suffix=DeltaSimProfiles.copy(S.sheet.gear),{},{};return got end
   for _,c in ipairs(S.layout()) do if c.k=="input" and c.key=="import" then c.fn("x") end end
   S.exchange.import=import;settle();main("trade counted "..got.read)
  end
  W.undo();W.undo();settle()
  if not S.ep then
   R.view="best";main("best")
   for _,scope in ipairs(S.ideal.scopes) do S.ideal.choose(scope);main("best "..scope) end
   S.ideal.choose("mine");S.ideal.start();for j=1,6 do advance() end;main("best running")
   local n=0;while (S.planner.running or S.ideal.waiting) and n<20000 do advance();n=n+1 end
   settle();main("best found");R.line=4;main("best further")
   if S.outfit.results and #S.outfit.results>1 then S.outfit.index=2;main("best second") end
   S.outfit.reason="?"
  end
  R.leave()
 end
 W.reset();settle()
end
local function rewards(level)
 local spare,both,need=walkPool.spare,walkPool.both,walkPool.need
 local function ask(name,list,sure)
  if sure then offer,given={},list else offer,given=list,{} end
  QuestFrame:Show();mockEvent("QUEST_COMPLETE");calm(6);small(name.." early");calm(80);settle();small(name)
  QuestFrame:Hide();mockEvent("QUEST_FINISHED");calm(5)
 end
 local list={}
 for _,slot in ipairs({5,10,16,8,7,11}) do list[#list+1]=spare[slot] and spare[slot][slot==10 and #spare[slot] or 1] end
 ask("quest six",list)
 ask("quest three",{list[1],list[2],list[3]})
 ask("quest two",{list[2],118})
 for j,id in ipairs(list) do ask("quest one "..j,{id}) end
 ask("quest given",{list[1],list[2]},true);ask("quest given one",{list[2]},true);ask("quest potion",{118})
 local later;for id,i in pairs(both) do if i.ilvl and (need[id] or 0)>level and (need[id] or 0)<=level+3 and i.kind==8 and (not later or id<later) then later=id end end
 if later then ask("quest later",{later});ask("quest later two",{later,list[2]}) end
end
local function rolls(level)
 local spare=walkPool.spare
 for j,id in ipairs({spare[16][1],spare[13][1] or spare[5][1],spare[5][#spare[5]],spare[11][1] or spare[7][1]}) do
  local i=walkPool.both[id]
  mockStart(j,mockItem(id,0,i.suffix and i.suffix[1]),60);calm(14);small("roll "..j.." early");calm(400);small("roll "..j)
  if j%2==0 then mockEnd(j-1);mockEnd(j) end
  calm(14)
 end
end
local commands={"","sacs","banque","butin","butin item:17068:0:0:0:0:0:0","butin x","objectifs","ameliorations","combat","bilan","atelier","talents","preparation","boss","tenue","favoris","enchants","reglages",
 "contexte solo","contexte donjon","contexte raid","contexte perso","contexte x","contexte","verdict item:17068:0:0:0:0:0:0","verdict 17068","verdict","verdict 1","oublis","oublis off","oublis on","oublis tout","quetes on","quetes off","quetes",
 "auto on","auto off","auto on","auto x","role","role auto","role x","points","stats","points","favori 17068","favori 17068","favori","fresh","run","talents x","poison mh x","poison xx","poison mh ip6","poison oh auto","debug","dps","ep","ep","dps","reset","xyz","poids"}
local function chat()
 for _,c in ipairs(commands) do SlashCmdList.DELTASIM(c);settle();said("/dsim "..c);main("after /dsim "..c);small("after /dsim "..c) end
end
-- A dungeon entered, a drop that is followed.
local function world()
 local where="Azeroth"
 local real=GetInstanceInfo
 function GetInstanceInfo() return where,"party" end
 for _,name in ipairs({"The Deadmines","Stratholme","Zul'Farrak","Blackrock Spire","Molten Core"}) do
  where=name;mockEvent("ZONE_CHANGED_NEW_AREA");calm(120);settle();said("enters "..name)
 end
 GetInstanceInfo=real
 mockCombat=true;SlashCmdList.DELTASIM("");said("in combat");DeltaSim_OnAddonMenu(nil,"LeftButton");said("in combat, menu");mockCombat=nil
 local t={}
 local owner={};local tipOld=GameTooltip
 GameTooltip={SetOwner=function() end,AddLine=function(_,x) t[#t+1]=x end,Show=function() end,Hide=function() end}
 DeltaSim_OnAddonMenuEnter(nil,owner);GameTooltip=tipOld;lines("menu",t);lines("binding",{BINDING_NAME_DELTASIM_TOGGLE})
end
local function tour()
 local Z=S.tour
 S.essential.navigate(1);Z.start()
 for j=1,Z.count do Z.step=j;S.essential.navigate(j==4 and 2 or 1);main("tour "..j) end
 Z.stop()
end
-- What the catalogue can write, whatever is on screen: every item, enchant, consumable, buff, set, source, effect,
-- refusal and creature of the class.
local function sorted(t) local list={};for k in pairs(t) do list[#list+1]=k end;table.sort(list,function(a,b) return tostring(a)<tostring(b) end);return list end
local function content()
 local M,db,W,I=DeltaSimProfiles,DeltaSimCatalog,S.describe,S.insights
 local function add(list,text) if text~=nil and text~="" then list[#list+1]=tostring(text) end end
 local t={};for _,k in ipairs(sorted(S.texts)) do if S.texts[k]~=nil then t[#t+1]=k.."="..S.texts[k] end end;yield("the texts","keys",t)
 t={}
 for _,list in ipairs({M.slotNames,M.mobNames}) do for j=1,#list do add(t,list[j]) end end
 for _,id in ipairs(sorted(db.items)) do
  local i=db.items[id]
  add(t,W.item(i));add(t,S.biomes.note(id,DeltaSimDB.target))
  for _,sid in ipairs(i.suffix or {}) do add(t,W.suffix(i,db.suffixes[sid])) end
  for _,src in ipairs(I.where(id)) do add(t,I.label(src));if src[1]~=9 then add(t,S.essential.origin(src)) end end
 end
 lines("items",t);t={}
 for _,sid in ipairs(sorted(db.setNames)) do
  local piece;for _,id in ipairs(sorted(db.items)) do if db.items[id].set==sid then piece=piece or id end end
  for n=0,8 do if piece then add(t,W.sets({[sid]=n},piece));for _,line in ipairs(S.setChanges({[sid]=n},{[sid]=n+1},nil,piece) or {}) do add(t,line) end;for _,line in ipairs(S.setChanges({[sid]=n+1},{[sid]=n},piece,nil) or {}) do add(t,line) end end end
  for n=2,8 do add(t,S.biomes.setNote(sid,n,DeltaSimDB.target)) end
 end
 lines("sets",t);t={}
 for _,e in ipairs(db.enchants) do add(t,W.enchant(e));add(t,W.bonus(e)) end
 add(t,W.enchant());add(t,W.bonus())
 for _,id in ipairs(sorted(db.consumes)) do add(t,W.consume(id,db.consumes[id])) end
 for _,p in ipairs(W.poisons) do add(t,p.name) end
 for _,q in ipairs(W.buffs) do add(t,q[2]);add(t,W.buffTips[q[1]]) end
 lines("enchants, consumables and buffs",t);t={}
 for _,kind in ipairs({"tips","missing","enchTips"}) do for _,id in ipairs(sorted(DeltaSimEffectInfo[kind] or {})) do local text=DeltaSimEffectInfo[kind][id];if type(text)=="string" then add(t,S.note and S.note(text) or text) end end end
 lines("effects",t);t={}
 -- What a sheet says of itself with each piece that is not wholly simulated, with and without a rate of the player.
 local base=M.copy(S.sheet)
 for _,rates in ipairs({false,true}) do
  for _,id in ipairs(sorted(db.items)) do
   if M.partialItem(id) or db.items[id].suffix and id%7==0 then
    for _,slot in ipairs(M.slots) do if M.fits(db.items[id],slot) then
     local b=M.copy(base);b.gear[slot]=id;b.suffix[slot]=nil
     local d=M.copy(DeltaSimDB);d.rates=rates and setmetatable({},{__index=function() return 2.5 end}) or {}
     d.rates=rates and {[M.rateKey(id) or 0]=2.5} or {}
     local p=M.build(b,d);for _,w in ipairs(p.warnings) do add(t,w) end;add(t,p.error)
     for _,sl in ipairs(M.slots) do add(t,p.partial and p.partial[sl]) end
     break
    end end
   end
  end
 end
 for _,change in ipairs({function(b) b.gear[16]=nil end,function(b) b.gear[18]=nil end,function(b) b.gear[5]=99999999 end,function(b) b.ench[5]=99999999 end,function(b) b.talents={} end,function(b) b.race="Pandaren" end,
  function(b) b.stones[16]=18262;b.gear[16]=b.gear[5] end,function(b) b.fallback=true end,function(b) for id in pairs(db.consumes) do b.consumes[id]=true end end,
  function(b) b.talents={Mutilate=1} end,function(b) b.talents={shieldsworn=1} end,function(b) b.options.backstab=true end,function(b) b.gear={} end}) do
  local b=M.copy(base);change(b);local ok,p=pcall(M.build,b,DeltaSimDB)
  if ok then for _,w in ipairs(p.warnings) do add(t,w) end;add(t,p.error) end
 end
 for _,slot in ipairs(M.slots) do for _,id in ipairs(sorted(db.items)) do if id%11==0 or db.items[id].unique or db.items[id].limit then for _,g in ipairs({{},{[16]=id,[17]=id,[11]=id,[13]=id,[12]=id}}) do local ok,why=M.canEquip(g,slot,id);add(t,why) end end end end
 for _,tr in ipairs(DeltaSimData.talentTrees) do for _,v in ipairs(tr.talents) do
  for _,have in ipairs({{},base.talents}) do for _,d in ipairs({1,-1}) do local b=M.copy(base);b.talents=M.copy(have);local ok,why=M.rank(b,v,d);add(t,why) end end
  local ok,why=M.validTalents({[v.key]=9});add(t,why)
 end end
 local all={};for _,tr in ipairs(DeltaSimData.talentTrees) do for _,v in ipairs(tr.talents) do all[v.key]=v.max end end
 local ok,why=M.validTalents(all);add(t,why)
 for _,id in ipairs(sorted(db.consumes)) do local b=M.copy(base);local n=0;for _,o in ipairs(sorted(db.consumes)) do if db.consumes[o].kind==11 and n<3 then b.consumes[o]=true;n=n+1 end end;local ok,why=M.toggleFood(b,id);add(t,why) end
 lines("refusals and limits",t);t={}
 for _,name in ipairs({"Main Hand","Off Hand","Extra Attack: Sinister Strike","Deadly Poison (R4)","Pet Attack","Hawk"}) do add(t,(S.sourceName(name,{}))) end
 for _,k in ipairs(sorted(S.texts)) do local base=k:match("^source%.(.+)$");if base and base~="rank" and not tonumber(base) then add(t,(S.sourceName(base,{}))) end end
 for _,key in ipairs({"solo","dungeon","raid"}) do S.context.apply(key);local c=S.context.current();add(t,S.message);if c then add(t,S.context.label(c,true));add(t,S.context.tip(c)) end end
 for j=1,4 do S.insights.preset(j);add(t,S.message) end
 for j=1,#S.encounter.presets do S.encounter.select(j);add(t,S.message);add(t,S.encounter.label(DeltaSimDB.target));if not S.ep and mockLevel==60 then for _,c in ipairs(S.encounter.caps(S.profile())) do add(t,c[1].." "..c[2]) end end end
 DeltaSimDB.target.count=3;DeltaSimDB.target.pauseLen=10;add(t,S.encounter.label(DeltaSimDB.target));DeltaSimDB.target.count=nil;DeltaSimDB.target.pauseLen=nil
 for _,n in ipairs({0,7,100,10000,12345,1234567}) do add(t,S.quests.money(n)) end
 for _,b in ipairs(S.companion.builds()) do add(t,b.name) end
 for _,race in ipairs(M.races) do add(t,S.workshop.rooms.talents.people(race)) end
 -- One line of statistics of every kind.
 for _,k in ipairs({"dps","agi","str","ap","rap","cr","crit","rcrit","hr","hit","rhit","er","haste","speed","rspeed","arp","phys","sta","hp","armorValue","int","spi","mp5","sp","holy","sc","fire","nature","pierce","unskilled",
  "heal","arcane","frost","shadow","feral","feralSkill","sh","cast","exp","holyHit","def","dodge","dodgep","parry","parryp","block","blockp","blockv","hp5","mana","resArcane","resFire","resFrost","resNature","resShadow"}) do
  for _,v in ipairs({4,-1.5}) do local f={key=k,delta=v,low=k=="dps" and 10.5 or nil,high=20};add(t,S.facts.text(f));add(t,S.facts.cell(f).text) end
 end
 for _,f in ipairs({{key="weaponSpeed",from=2.5,to=1.8,neutral=true},{key="offHand",neutral=true},{key="skill",name="X",rank=1,max=150,neutral=true}}) do add(t,S.facts.text(f));add(t,S.facts.cell(f).text) end
 for _,a in ipairs({"Dagger","Sword","Mace","Axe","Fist","Polearm","Staff","Shield","OffHand"}) do add(t,S.facts.text({key="weaponType",from=a,neutral=true})) end
 for _,slot in ipairs(M.slots) do add(t,S.yours(slot));for _,id in ipairs(sorted(db.items)) do if id%5==0 and M.fits(db.items[id],slot) then add(t,S.yours(slot,id)) end end end
 lines("words",t)
end
-- Every answer in the words of the tooltip, of the chat and of the small windows, on plans made by hand.
local function answers()
 local V,M=S.verdict,DeltaSimProfiles
 local t={}
 local item=S.loot.bags[1]
 if not item then return end
 for _,slot in ipairs({16,5,13,18}) do
  for _,old in ipairs({S.live.gear[slot] or false,false}) do
   for _,q in ipairs({{12.34,3.2},{4.44,1.1},{-25.6,4},{-3.3,1},{2,5},{0,0},{38,12},{9.97,2},{0.04,0.01}}) do
    for _,more in ipairs({{},{note="?"},{note="?",floor="gain"},{note="?",floor="loss"},{preview=true,n=20},{interrupted=true,n=20}}) do
     local r={rows={},notes={},slotNotes=true,n=more.n or 200,dps=700,score=700,preview=more.preview,interrupted=more.interrupted,common=more.note and {"??"} or nil}
     local row={slot=slot,old=old or nil,delta=q[1],margin=q[2],dps=700+q[1],score=700+q[1],note=more.note,floor=more.floor,causes={{"Sinister Strike",q[1]*.6},{"Main Hand",q[1]*.3}},details={}}
     r.rows[1]=row;r.best=row
     local fake=setmetatable({slots={slot}},{__index=item})
     local env={method=S.ep and "score" or "simulation",unit=S.unit,context=S.context.current(),profile=S.ep and S.ep.profile().name or nil}
     local v=V.item(fake,r,env)
     v.favorite=q[1]==38 or nil
     t[#t+1]=S.share.piece(v.rows[1],item) or ""
     for _,line in ipairs(V.lines(fake,v,true)) do t[#t+1]=line end
     for _,line in ipairs(V.lines(fake,v,false,true)) do t[#t+1]=line end
     t[#t+1]=V.origin(v.rows[1]);t[#t+1]=(S.insights.summary(r,row) or "");for _,line in ipairs(S.insights.detailLines(r,row)) do t[#t+1]=line end
     t[#t+1]=S.small.exact(v.rows[1]) or "";t[#t+1]=S.small.sure(v.rows[1],V.label(v.rows[1]));t[#t+1]=S.small.place(v.rows[1]);t[#t+1]=S.workshop.explain({delta=q[1],margin=q[2],n=r.n,note=more.note,causes=row.causes})
     local open=S.loot.active
     S.loot.active={id=1,item=setmetatable({result=r,slots={slot},origin=item.origin or "x"},{__index=item}),expires=1e9,seconds=30,whole=60}
     if not S.facts.available() then for _,c in ipairs(S.rollLayout(S.loot.active)) do if c.text or c.tip then t[#t+1]=(c.text or "").." / "..(c.tip or "") end end end
     S.loot.active=open
    end
   end
  end
 end
 for _,code in ipairs({"level","dual","talents","suffix","worn_unknown","worn_suffix","enchant_pending","enchant_unknown","engine","enchant","stopped"}) do
  local v=V.item(item,{error="X",code=code},{method="simulation",unit="DPS"})
  for _,line in ipairs(V.lines(item,v,true)) do t[#t+1]=line end
 end
 -- Each of the refusals of Loot.trial, in the words it keeps.
 local base=S.loot.baseline()
 local slot=item.slots[1]
 for _,change in ipairs({function(b) b.gear[slot]=99999999 end,function(b) b.pendingLinks={[slot]=1} end,function(b) b.gear[slot]=b.gear[slot] or item.id;b.ench[slot]=99999999 end}) do
  local b=M.copy(base);b.gear[slot]=b.gear[slot] or item.id;change(b)
  local _,why=S.loot.trial(b,item,slot);t[#t+1]=why or ""
 end
 lines("answers",t)
end
function walk(token,level,mode,parts)
 S=DeltaSim
 return coroutine.wrap(function()
  mockWorld(token,level);mockClient(token)
  mockEvent("ADDON_LOADED","DeltaSim")
  local d=DeltaSimDB
  d.duration=15;d.durationVariation=0;d.iterations=40;d.lootAuto=true;d.budget=8;d.goalsAuto=true
  -- Small series: the walk looks at words, the other tests at numbers.
  S.bench.first,S.bench.firm,S.bench.last,S.bench.limit=2,3,4,8
  S.goals.firm,S.goals.tries=12,{weapon=1,other=1,offhand=1,ring=1,armor=1}
  -- The talents of the role that is asked, when the class has them.
  local learned=DeltaSimPresets[1].code
  for _,b in ipairs(DeltaSimPresets) do if b.role==mode then learned=b.code;break end end
  if not S.engine then d.talentString=level==60 and learned or nil end
  if token=="ROGUE" then d.talentString=level==60 and DeltaSimPresets[3].code or level>=27 and "0053-32" or nil end
  mockEvent("PLAYER_ENTERING_WORLD");settle();said("login")
  if level==60 and S.sheet.needsTalents and token~="ROGUE" then S.replace(DeltaSimProfiles.preset(1,true,S.sheet.race)) end
  if mode=="EP" and not S.ep then S.toggleMode(true) end
  -- Before level 60, a tank and a healer have their own answer: it asks for their talents.
  local role=level<60 and d.beta and S.roles.list and S.roles.find(mode)
  if role and role.side~="kill" then
   local have={}
   for j,step in ipairs((S.companion.steps(DeltaSimCharacter.ParseTalentString(learned),{}))) do if j<=level-9 then have[step.talent.key]=step.rank end end
   S.state.talentString=DeltaSimCharacter.TalentString(have);S.read(true);settle()
  end
  -- A role that the engine of the class leaves out ("holy", "tank"), or the only one that has it ("balance").
  if S.roles.list and S.roles.find(mode) then S.roles.choose(mode);settle() end
  -- Before level 60 the two shields ask for their damage, the bear for how long he holds.
  if level<60 and mode=="tank" then S.roles.aim("damage");settle() end
  local on={};for _,p in ipairs(parts) do on[p]=true end
  SlashCmdList.DELTASIM("");main("first");settle();said("opening")
  if on.tips then for j,link in ipairs(mockBags[0]) do tip("tip "..j,link) end;for _,s in ipairs({16,5}) do if worn[s] then tip("tip worn "..s,GetInventoryItemLink("player",s)) end end;tip("tip unknown",mockItem(99999)) end
  if on.gear then equipment();tour() end
  if on.goals then goals() end
  if on.fight then combat(level) end
  if on.settings then settings() end
  if on.workshop then workshop(level) end
  if on.bank then mockBags[6]=mockBanked;mockEvent("BANKFRAME_OPENED");settle();S.essential.navigate(1);S.essential.setSource(3);main("bank");if level<60 then mockEvent("BANKFRAME_CLOSED");settle();main("bank closed") end end
  if on.level and level<60 then
   S.frame:Hide()
   mockLevel=level+1;mockEvent("PLAYER_LEVEL_UP",level+1);calm(200);settle();small("level up");said("level up")
   -- The step to 60 has tests of its own.
   mockLevel=math.min(59,level+3);mockEvent("PLAYER_LEVEL_UP",mockLevel);calm(200);settle();small("two levels");said("two levels")
  end
  if on.quests then rewards(mockLevel) end
  if on.rolls then rolls(mockLevel) end
  if on.answers and (S.engine or S.ep) then answers() end
  if on.content then content() end
  if on.chat then chat();world() end
 end)
end
