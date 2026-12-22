-- Names in the language of the game. The catalog is in English: the client is asked for the pieces and
-- the quests that are on screen, once each, and the window is drawn again when the answers come.
local S,db=DeltaSim,DeltaSimCatalog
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
-- One drawing for all the answers of an instant.
local function again()
 if due then return end
 due=.2
 frame:SetScript("OnUpdate",function(self,dt)
  due=due-dt
  if due>0 then return end
  due=nil;self:SetScript("OnUpdate",nil)
  if S.Draw then S.Draw() end
  if S.tracker then S.tracker.draw() end
 end)
end
for _,event in ipairs({"ITEM_DATA_LOAD_RESULT","QUEST_DATA_LOAD_RESULT"}) do pcall(frame.RegisterEvent,frame,event) end
frame:SetScript("OnEvent",function(_,event,id,ok)
 if issecretvalue and issecretvalue(id) then return end
 local list=event=="QUEST_DATA_LOAD_RESULT" and asked.quest or asked.item
 if ok and list[id]==true then list[id]="known";again() end
end)
