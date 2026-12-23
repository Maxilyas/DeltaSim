-- A client for tests/clicks.py: what a player can do, and a game that forgets, answers late or not at all. chance(p) and
-- pick(n) draw from the numbers of the run; token, level and wear say who plays.
local db,M=DeltaSimCatalog,DeltaSimProfiles
local builds=token=="ROGUE" and DeltaSimPresets or DeltaSimClasses.active.builds
local best for j=#builds,1,-1 do if next(builds[j].gear or {}) then best=builds[j] end end
local ids,worn,enchant,suffix={},{},{},{}
local function some() return ids[pick(#ids)] end
-- Any piece on any slot that takes it: an outfit that nobody would wear, and that some do.
function dress()
 ids,worn,enchant,suffix={},{},{},{}
 for id,i in pairs(db.items) do if i.kind then ids[#ids+1]=id end end;table.sort(ids)
 if wear=="nothing" then return end
 if wear=="outfit" and mockLevel==60 and best then for slot,id in pairs(best.gear) do worn[slot],enchant[slot]=id,(best.ench or {})[slot] end return end
 for try=1,400 do
  local id=some();local i=db.items[id]
  for _,slot in ipairs(M.slots) do if M.fits(i,slot) and not worn[slot] and (wear~="little" or chance(.5)) then
   worn[slot]=id;if i.suffix and chance(.7) then suffix[slot]=-i.suffix[pick(#i.suffix)] end
   break
  end end
 end
 -- Pieces and an enchant that no database has.
 if wear=="unknown" then worn[1],worn[16],enchant[5]=9999991,9999992,77777 end
end
function fill()
 mockBags={}
 for bag=0,3 do mockBags[bag]={};for i=1,pick(10) do
  local id=some();local x=db.items[id]
  mockBags[bag][i]=mockItem(id,0,x.suffix and chance(.8) and -x.suffix[pick(#x.suffix)] or 0)
 end end
end

-- ---- what the game answers
-- An item is unknown until it was asked for and its data came, then it stays known, but for the time of a warm cache.
local loaded,asked={},{}
local function number(x) return tonumber(x) or tonumber(tostring(x):match("item:(%d+)")) end
local function ready(x) local id=number(x);if loaded[id]==nil and not warm then asked[id]=true;return false end;return id~=nil end
function arrive()
 for id in pairs(asked) do if chance(.6) then asked[id]=nil;loaded[id]=true;mockEvent("ITEM_DATA_LOAD_RESULT",id,true);mockEvent("GET_ITEM_INFO_RECEIVED",id,true) end end
end
-- The other answers hang on the question and on the moment: the same one twice in a row, another one later.
moment=0
local function maybe(p,...)
 local h=moment*31+7
 for i=1,select("#",...) do for c in tostring((select(i,...))):gmatch(".") do h=(h*33+c:byte())%1000003 end end
 return (h*7919%1000)/1000<p
end
local function unless(p,kind,value) return function(id) if maybe(p,kind,id) then return nil end return value(id) end end
local function nothing() end
function GetInventoryItemID(_,slot) return worn[slot] end
function GetInventoryItemLink(_,slot) if worn[slot] and ready(worn[slot]) then return mockItem(worn[slot],enchant[slot],suffix[slot] or 0) end end
if token~="ROGUE" then function GetTalentInfo() return nil end;C_Traits=nil;C_SpecializationInfo=nil end
C_Item={
 GetItemNameByID=function(id) return ready(id) and "Objet "..number(id) or nil end,
 GetItemInfo=function(id)
  if not ready(id) then return end
  local n=number(id)
  return "Objet "..n,"|cffffffff|Hitem:"..n..":::::::|h[Objet "..n.."]|h|r",1,20,n%60,"Armure","Cuir",1,"INVTYPE_HEAD",132,n%3*400,4,2
 end,
 GetItemInfoInstant=function(id) return number(id),"Armure","Cuir","INVTYPE_HEAD",132,4,2 end,
 GetItemIconByID=function(id) return ready(id) and 134400 or nil end,
 IsItemDataCachedByID=function(id) return ready(id) end,RequestLoadItemDataByID=function(id) asked[number(id)]=true end,
 GetItemQualityColor=function() return 1,1,1,"ffffffff" end,
 GetItemSetInfo=unless(.5,"set",function(id) return "Ensemble "..id end),
 GetItemUniquenessByID=function(id) if ready(id) then return false end end}
C_Spell={GetSpellName=unless(.1,"spell",function(id) return "Sort "..tostring(id) end),GetSpellTexture=unless(.1,"picture",function() return 136 end),GetSpellSubtext=unless(.5,"rank",function() return "Rang 2" end)}
C_PlayerInfo={CanUseItem=function(id) return maybe(.5,"use",id) end}
C_SkillInfo={GetSkillLineInfoByID=unless(.3,"line",function(id)
 return {skillID=id,name="Compétence "..id,rank=maybe(.1,"skill",id) and 0 or 5*mockLevel-id%20,maxRank=5*mockLevel,modifier=0}
end)}
C_ClassTalents={HasUnspentTalentPoints=function() local n=moment%4;return n>0,n,0 end,GetActiveConfigID=nothing}
C_SpellBook={GetCurrentLevelSpells=function(l) return {100+l,200+l} end,IsSpellKnown=function(id) return maybe(.5,"known",id) end}
C_QuestLog={
 IsQuestFlaggedCompleted=function(id) return maybe(.1,"done",id) end,IsOnQuest=function(id) return maybe(.1,"on",id) end,
 GetTitleForQuestID=unless(.5,"title",function(id) return "Quête "..id end),RequestLoadQuestByID=nothing,ShouldShowQuestRewards=function() return true end,
 GetQuestTagInfo=unless(.5,"tag",function(id) return {tagID=({1,62,81,41})[id%4+1],tagName="Groupe"} end),
 GetSuggestedGroupSize=function(id) return id%4 end,GetQuestDifficultyLevel=function(id) return id%60 end}
C_Map={GetAreaInfo=unless(.1,"area",function(id) return "Zone "..id end)}
C_TooltipInfo={GetHyperlink=unless(.5,"link",function() return {lines={{leftText="Créature"}}} end),
 GetInventoryItem=function() return {lines={{leftText="12 - 20 Dégâts",rightText="Vitesse 2.60"}}} end}
C_Reputation={GetFactionDataByID=unless(.5,"faction",function(id) return {name="Faction "..id} end)}
Auctionator={API={v1={
 GetAuctionPriceByItemID=function(who,id) assert(type(who)=="string" and type(id)=="number");return id%5>1 and id%900*1000 or nil end,
 GetAuctionAgeByItemID=function(_,id) return id%7>1 and id%10 or nil end}}}
local side=chance(.5) and "Alliance" or "Horde"
function UnitFactionGroup() return side end
function GetProfessions() return 1,2 end
function GetProfessionInfo() return "Forge",1,300,300,0,0,164 end
function GetMoney() return 3000*10000 end
function GetAverageItemLevel() return 50,49.2 end
function CanDualWield() return mockLevel>=20 end
function GetInstanceInfo() if moment%2==0 then return "Zone 209","party" end return "Azeroth","none" end
function GetRealZoneText() return "Zone 12" end
function GetSubZoneText() return "" end
-- A quest window, a corpse, another player.
rewards={}
function GetQuestItemInfo(_,i) return "Récompense",132,1,2,maybe(.5,"usable",rewards[i]),rewards[i] end
function GetQuestItemLink(_,i) if ready(rewards[i]) then return mockItem(rewards[i]) end end
function GetQuestItemInfoLootType() return 0 end
function GetNumQuestChoices() return #rewards end
function GetNumQuestRewards() return 0 end
function GetQuestID() return 77 end
function GetNumLootItems() return 2 end
function GetLootSlotLink() return mockItem(some()) end
function GetActiveLootRollIDs() return {} end
function UnitExists() return moment%3>0 end
function UnitIsPlayer() return true end
function UnitCanAttack() return false end
function UnitIsDeadOrGhost() return false end
function CanInspect() return moment%5>0 end
function CheckInteractDistance() return moment%2>0 end
NotifyInspect,ClearInspectPlayer,date=nothing,nothing,os.date
-- The frames of the game refuse what the real ones refuse.
local function add(to,methods) for name,fn in pairs(methods) do if not rawget(to,name) then to[name]=fn end end end
for _,tip in ipairs({GameTooltip,ItemRefTooltip}) do add(tip,{
 SetOwner=function(t,o) t.owner=o end,IsOwned=function(t,o) return t.owner==o end,ClearLines=function(t) t.lines={} end,SetScale=nothing,SetPoint=nothing,ClearAllPoints=nothing,
 GetWidth=function() return 220 end,GetHeight=function() return 180 end,GetPrimaryTooltipInfo=function(t) t.info=t.info or {};return t.info end,
 SetText=function(t,text,r) assert(type(text)=="string" and type(r)=="number");t.lines={};t:AddLine(text) end,
 SetHyperlink=function(t,link) assert(type(link)=="string");t:AddLine("objet") end,SetItemByID=function(t,id) assert(type(id)=="number");t:AddLine("objet") end,
 SetSpellByID=function(t,id) assert(type(id)=="number");t:AddLine("sort") end,SetInventoryItem=function(t,_,slot) if worn[slot] then t:AddLine("porté") end end}) end
local methods=getmetatable(CreateFrame("Frame")).__index
local size=methods.SetSize
function methods.SetSize(f,w,h)
 assert(type(w)=="number" and type(h)=="number" and w>0 and h>0,"a size of "..tostring(w).." by "..tostring(h).." for "..tostring(f.kind).." "..tostring(f.text))
 return size(f,w,h)
end
-- A frame that is hidden says so, as in the game: the visit of the first opening closes with its window.
local hide=methods.Hide
function methods.Hide(f)
 local was=f.shown
 hide(f)
 if was and f.scripts and f.scripts.OnHide then f.scripts.OnHide(f) end
end
local function always(...) local v={...};return function() return unpack(v) end end
for name,fn in pairs({GetEffectiveScale=always(1),GetScale=always(1),GetLeft=always(700),GetRight=always(1500),GetTop=always(900),GetBottom=always(200),GetWidth=always(100),GetHeight=always(100),
 GetCenter=always(1100,500),GetPoint=always("CENTER"),IsMouseOver=function() return chance(.3) end,IsVisible=function(f) return f.shown end,
 SetMaxLines=nothing,SetShadowColor=nothing,SetShadowOffset=nothing,SetUserPlaced=nothing}) do methods[name]=methods[name] or fn end
add(UIParent,{GetEffectiveScale=always(1),GetLeft=always(0),GetBottom=always(0)})

-- ---- what the player does
function reward() rewards={};for i=1,pick(4) do rewards[i]=some() end;mockEvent(chance(.5) and "QUEST_DETAIL" or "QUEST_COMPLETE") end
local rolls=0
function roll(over) if over then if rolls>0 then mockEnd(rolls) end else rolls=rolls+1;mockStart(rolls,mockItem(some()),30) end end
function hover() GameTooltip:hover(mockItem(some())) end
function late() mockEvent("ITEM_DATA_LOAD_RESULT",some(),true) end
function fight() mockCombat=true;mockEvent("PLAYER_REGEN_DISABLED");for i=1,3 do advance() end;mockCombat=nil;mockEvent("PLAYER_REGEN_ENABLED") end
function grow() if mockLevel<60 then mockLevel=mockLevel+1;mockEvent("PLAYER_LEVEL_UP",mockLevel) end end
function wait() arrive();for i=1,pick(60) do mockTime=mockTime+.017;advance() end end
function scroll() local f=DeltaSim.frame;if f and f.shown and f.scripts.OnMouseWheel then f.scripts.OnMouseWheel(f,chance(.5) and 1 or -1) end end
-- Any area of any window on screen, hovered or not, with either button.
function click()
 local S=DeltaSim
 local open={};for _,f in ipairs({S.frame or false,S.rollFrame or false,S.questFrame or false,S.reminderFrame or false,S.tourFrame or false}) do if f and f.shown then open[#open+1]=f end end
 if #open==0 then return "nothing" end
 local home,list=chance(.7) and open[1] or open[pick(#open)],{}
 for _,f in ipairs(mockFrames) do if f.deltaSimButton and f.shown and f.home==home then list[#list+1]=f end end
 if #list==0 then return "nothing" end
 local b=list[pick(#list)]
 local said=tostring(b.tip or b.nativeTip or "?"):gsub("%s+"," ")
 if chance(.5) then b.scripts.OnEnter(b) end
 if b.scripts.OnMouseDown then b.scripts.OnMouseDown(b) end
 b.scripts.OnClick(b,chance(.9) and "LeftButton" or "RightButton")
 if b.scripts.OnLeave then b.scripts.OnLeave(b) end
 return said
end
-- What went wrong: an error that DeltaSim kept, or one that it wrote in the chat.
local shouted
print=function(...) for i=1,select("#",...) do local s=tostring((select(i,...)));if s:find("ff948b",1,true) or s:find("%.lua:") then shouted=s end end end
function wrong()
 local S=DeltaSim
 for name,v in pairs({page=S.lastDrawError or false,answers=S.auto.lastError or false,tooltip=S.auto.lastTipError or false,guess=S.auto.lastGuessError or false,bags=S.bags.lastError or false,
  goals=S.goals.error or false,bench=S.bench.error or false,outfit=S.planner.lastError or false,fight=S.fight.lastError or false,companion=S.companion.lastError or false,
  card=S.reminders.error or S.reminderError or false,tracker=S.tracker.lastError or S.trackerError or false,dock=S.dockError or false,inspect=S.inspect.lastError or false,history=S.history.lastError or false,
  quest=S.questError or false,roll=S.rollError or false,worth=S.worth.lastError or false,chat=shouted or false}) do if v then return name..": "..tostring(v) end end
end
dress();fill()
mockEvent("ADDON_LOADED","DeltaSim")
if mockLevel==60 and best and chance(.8) then
 if token=="ROGUE" then DeltaSimDB.talentString=best.code else DeltaSimDB.characters=DeltaSimDB.characters or {};DeltaSimDB.characters["Mock-1"]={talentString=best.code} end
end
mockEvent("PLAYER_ENTERING_WORLD")
