-- Names in the language of the game. The catalog is in English: the client is asked for the pieces, the
-- quests and the creatures that are on screen, and the window is drawn again when the answers come.
local S,db,D=DeltaSim,DeltaSimCatalog,DeltaSimSources
local N={}
S.names=N
local frame=CreateFrame("Frame")
local asked,due={item={},quest={}},nil
local function read(space,fn,id)
 if type(space)~="table" or type(space[fn])~="function" or type(id)~="number" then return end
 local ok,text=pcall(space[fn],id)
 if ok and type(text)=="string" and not (issecretvalue and issecretvalue(text)) and text~="" then return text end
end
local function request(kind,space,fn,id)
 if asked[kind][id] or type(space)~="table" or type(space[fn])~="function" then return end
 asked[kind][id]=true
 pcall(space[fn],id)
end
-- The name the client knows right now, nil otherwise.
function N.item(id) return read(C_Item,"GetItemNameByID",id) end
function N.of(id)
 local i=db.items[id] or db.consumes[id]
 return N.item(id) or i and i.name
end
function N.spell(id) return read(C_Spell,"GetSpellName",id) end
-- Which rank of it: "Rang 3", in the words of the client.
function N.rank(id) return read(C_Spell,"GetSpellSubtext",id) end
-- The name of an equipment set.
function N.set(id) return read(C_Item,"GetItemSetInfo",id) or db.setNames[id] end
-- A piece with a random suffix, under its whole name: "Cape de magistrat de l’aigle".
function N.suffixed(id,sid)
 local ok,text
 if type(C_Item)=="table" and type(C_Item.GetItemInfo)=="function" then ok,text=pcall(C_Item.GetItemInfo,"item:"..id..string.rep(":",12).."1:"..sid) end
 local bare=N.item(id)
 if ok and type(text)=="string" and not (issecretvalue and issecretvalue(text)) and text~="" and (not bare or text~=bare and text:find(bare,1,true)) then return text end
 return N.of(id).." "..db.suffixes[sid].name
end
-- The suffix alone, when the client gives both names.
function N.suffix(id,sid)
 local whole,bare=N.suffixed(id,sid),N.item(id)
 local rest=bare and whole:sub(1,#bare+1)==bare.." " and whole:sub(#bare+2) or ""
 return rest~="" and rest or db.suffixes[sid].name
end
-- Called for every piece that is drawn.
function N.ask(id) if type(id)=="number" and not asked.item[id] and not N.item(id) then request("item",C_Item,"RequestLoadItemDataByID",id) end end
-- ids is one quest number or the versions of one quest. label is the name in the catalog.
function N.quest(ids,label)
 local id=type(ids)=="table" and ids[1] or ids
 if type(id)~="number" then return label end
 local text=read(C_QuestLog,"GetTitleForQuestID",id)
 if not text then request("quest",C_QuestLog,"RequestLoadQuestByID",id) end
 return text or label
end
-- The same question without a name to write. True when it was asked now.
function N.expect(ids)
 local id=type(ids)=="table" and ids[1] or ids
 if type(id)~="number" or asked.quest[id] or read(C_QuestLog,"GetTitleForQuestID",id) then return false end
 request("quest",C_QuestLog,"RequestLoadQuestByID",id)
 return asked.quest[id]~=nil
end
-- What a quest asks for: "group", "dungeon" or "raid", false when the player can do it alone, nil while nobody can tell. The
-- client only gives the size of a group for a quest of the journal (QuestInfo.lua): for the others no tag says nothing. This
-- asks for nothing: N.quest and N.expect do. The numbers are those of Enum.QuestTag.
local tags={[1]="group",[62]="raid",[81]="dungeon",[85]="dungeon",[88]="raid",[89]="raid"}
local function number(fn,id)
 if type(C_QuestLog[fn])~="function" then return end
 local ok,n=pcall(C_QuestLog[fn],id)
 return ok and type(n)=="number" and not (issecretvalue and issecretvalue(n)) and n or nil
end
function N.task(ids)
 local id=type(ids)=="table" and ids[1] or ids
 if not read(C_QuestLog,"GetTitleForQuestID",id) or type(C_QuestLog.GetQuestTagInfo)~="function" then return end
 local ok,info=pcall(C_QuestLog.GetQuestTagInfo,id)
 if not ok or info~=nil and type(info)~="table" then return end
 local tag=info and info.tagID
 if issecretvalue and issecretvalue(tag) then return end
 if tags[tag] or (number("GetSuggestedGroupSize",id) or 0)>1 then return tags[tag] or "group" end
 local on=type(C_QuestLog.IsOnQuest)=="function" and {pcall(C_QuestLog.IsOnQuest,id)} or {}
 if on[1] and not (issecretvalue and issecretvalue(on[2])) and on[2]==true then return false end
end
-- The level that a quest is made for.
function N.questLevel(ids)
 local id=type(ids)=="table" and ids[1] or ids
 local level=read(C_QuestLog,"GetTitleForQuestID",id) and number("GetQuestDifficultyLevel",id)
 return level and level>0 and level or nil
end
-- How many answers changed the place of a quest: the goals start again (Goals.lua).
N.tasks=0
-- How many pieces and quests the client loaded, asked from here or not: what was written before is written again (Essential.lua).
N.heard=0
-- One drawing for all the answers of an instant. A quest that changes its place starts the search again: once, when no other
-- one has answered for a second.
local moved
local function again()
 if due then return end
 due=.2
 frame:SetScript("OnUpdate",function(self,dt)
  if due then due=due-dt end
  if moved then moved=moved-dt;if moved<=0 then moved=nil;N.tasks=N.tasks+1;due=0 end end
  if due and due<=0 then
   due=nil
   if S.Draw then S.Draw() end
   if S.tracker then S.tracker.draw() end
  end
  if not due and not moved then self:SetScript("OnUpdate",nil) end
 end)
end
-- Creatures and factions. The client knows the creatures it has met and asks the server for the others, once:
-- three readings a second apart, then the name of the catalog stays. English clients have nothing to ask.
local english=GetLocale and (GetLocale()=="enUS" or GetLocale()=="enGB")
local called,wait,waiting={},CreateFrame("Frame"),false
local function meet(id)
 local ask=C_TooltipInfo and C_TooltipInfo.GetHyperlink
 local ok,data=pcall(ask,"unit:Creature-0-0-0-0-"..id.."-0000000000")
 local line=ok and type(data)=="table" and type(data.lines)=="table" and data.lines[1]
 local text=type(line)=="table" and line.leftText
 if type(text)=="string" and not (issecretvalue and issecretvalue(text)) and text~="" and text~=UNKNOWN and text~=UNKNOWNOBJECT then return text end
end
local function listen()
 if waiting or InCombatLockdown() then return end
 waiting=true
 local left=1
 wait:SetScript("OnUpdate",function(self,dt)
  left=left-dt
  if left>0 then return end
  left=1
  -- A fight stops the readings. The next drawing takes them up again.
  local open=false
  if InCombatLockdown() then self:SetScript("OnUpdate",nil);waiting=false;return end
  for name,state in pairs(called) do
   if type(state)=="number" then
    local text=meet(D.npcs[name])
    called[name]=text or state>1 and state-1 or false
    if text then again() elseif called[name] then open=true end
   end
  end
  if not open then self:SetScript("OnUpdate",nil);waiting=false end
 end)
end
function N.creature(name)
 local id=not english and D.npcs[name]
 if not id then return name end
 local state=called[name]
 if state==nil and C_TooltipInfo and type(C_TooltipInfo.GetHyperlink)=="function" and not InCombatLockdown() then
  state=meet(id) or 3
  called[name]=state
 end
 if type(state)=="number" then listen() end
 return type(state)=="string" and state or name
end
function N.faction(name)
 local id=not english and D.factions[name]
 local ask=id and C_Reputation and C_Reputation.GetFactionDataByID
 if type(ask)~="function" then return name end
 local ok,data=pcall(ask,id)
 local text=ok and type(data)=="table" and data.name
 return type(text)=="string" and not (issecretvalue and issecretvalue(text)) and text~="" and text or name
end
-- Who gives the piece of a source row.
function N.giver(src) return src[1]==8 and N.faction(src[3]) or (src[1]<=3 or src[1]==6) and N.creature(src[3]) or src[3] end
for _,event in ipairs({"ITEM_DATA_LOAD_RESULT","QUEST_DATA_LOAD_RESULT"}) do pcall(frame.RegisterEvent,frame,event) end
frame:SetScript("OnEvent",function(_,event,id,ok)
 if issecretvalue and issecretvalue(id) then return end
 local list=event=="QUEST_DATA_LOAD_RESULT" and asked.quest or asked.item
 if ok then N.heard=N.heard+1 end
 if ok and list[id]==true then
  list[id]="known"
  if list==asked.quest and (moved or N.task(id)) then moved=1 end
  again()
 end
end)
