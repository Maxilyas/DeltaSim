-- The answer on the windows of the game: the reward to take, the piece put to the dice. The small sign of the bags (Bags.lua), read
-- from finished comparisons. Nothing is chosen and nothing is rolled: the tooltip of the piece says how much.
local S=DeltaSim
local G={}
S.signs=G
local function combat() return InCombatLockdown() or UnitAffectingCombat("player") end
-- The same switch as in the bags. Without the automatic comparisons there is nothing to read.
function G.wanted() return DeltaSimDB and DeltaSimDB.bagMarks~=false and DeltaSimDB.lootAuto and true or false end
-- Pure. d: what Quests.lua reads in the whole offer. faces: the sign of each reward against what is worn. One arrow for a choice, on
-- the piece to take. When several are better and none is ahead, each one is to be looked at.
function G.offer(d,faces,n)
 local out={}
 if n<2 then out[1]=faces[1];return out end
 if d.status=="waiting" then return out end
 for i=1,n do
  if d.pick then out[i]=i==d.pick and (faces[i] or "up") or nil
  elseif faces[i] then out[i]=faces[i]=="up" and "mixed" or faces[i] end
 end
 return out
end
local drawn={}
local function clear(list) for b in pairs(list) do S.bags.mark(b);list[b]=nil end end
-- The buttons of the rewards belong to the quest frame of the game, whether the quest is offered or handed in (QuestInfo.lua).
local function buttons()
 local f=QuestInfoFrame
 local list=type(f)=="table" and type(f.rewardsFrame)=="table" and f.rewardsFrame.RewardButtons
 return type(list)=="table" and list or {}
end
local function quest()
 clear(drawn)
 local Q=S.quests
 if not Q.active or not G.wanted() or combat() or #Q.entries==0 then return end
 local d,faces=Q.state(),{}
 for i,e in ipairs(Q.entries) do if e.kind=="read" and e.usable~=false and not e.waiting then faces[i]=S.bags.face(e.item) end end
 local signs=G.offer(d,faces,#Q.entries)
 for i,e in ipairs(Q.entries) do
  for _,b in ipairs(signs[i] and buttons() or {}) do
   if b.type==(e.given and "reward" or "choice") and b.objectType~="currency" and b:GetID()==e.index and b:IsVisible() then S.bags.mark(b,signs[i],b.Icon);drawn[b]=true end
  end
 end
end
function G.quest()
 local ok,err=pcall(quest)
 if not ok then G.lastError=err end
end
-- Four windows of the game at most, each with the number of its roll, or one list of them for who plays with a gamepad (GroupLootFrame.lua).
local rolls={}
local function shake(f)
 if type(f)~="table" or not f.rollID or not f.IconFrame or not f:IsShown() then return end
 for _,r in ipairs(S.loot.rolls) do
  local face=r.id==f.rollID and r.item and S.bags.face(r.item)
  if face then S.bags.mark(f.IconFrame,face);rolls[f.IconFrame]=true end
 end
end
local function roll()
 clear(rolls)
 if not G.wanted() then return end
 for i=1,4 do shake(_G["GroupLootFrame"..i]) end
 local pad=GamepadGroupLootRollFrame
 if type(pad)=="table" and pad.ScrollBox and pad:IsShown() then pad.ScrollBox:ForEachFrame(shake) end
end
function G.rolls()
 local ok,err=pcall(roll)
 if not ok then G.lastError=err end
end
function G.draw() if S.quests.active then G.quest() end;if #S.loot.rolls>0 then G.rolls() end end
