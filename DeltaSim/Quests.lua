-- Compare the choices of a quest next to the quest giver. A click of the player on a card marks the same reward in the
-- window of the game, as a click there does. Nothing here accepts a quest or hands it in: that button stays the game's.
local S,M=DeltaSim,DeltaSimProfiles
local L,V=S.loot,S.verdict
local T=S.text
local Q={entries={}}
S.quests=Q
local frame=CreateFrame("Frame")
local function combat() return InCombatLockdown() or UnitAffectingCombat("player") end
local function plain(v) return not (issecretvalue and issecretvalue(v)) end
local function read(f,...)
 if type(f)~="function" then return end
 local r={pcall(f,...)}
 if not r[1] then return end
 for i=2,table.maxn(r) do if not plain(r[i]) then return end end
 return unpack(r,2,table.maxn(r))
end
-- The window opens for who asked for it. Without it the answers are in the tooltips, and a sign stands on the reward to take (Signs.lua).
local function wanted() return DeltaSimDB and DeltaSimDB.questPopup==true end

-- Counted differences by number. Both lists start from the same worn equipment.
local function numbers(e)
 local t={}
 for _,fact in ipairs(e.list or {}) do if fact.delta and not fact.neutral then t[fact.key]=fact.delta end end
 return S.roles.total(t)
end
-- True when a brings at least as much as b on every counted number and more on one. The blows of a weapon are written in
-- whole points: under a third of a point a second, two weapons are the same one. The three of the Whirlwind quest are.
local function dominates(a,b)
 if a.slot~=b.slot or a.plain or b.plain then return false end
 local x,y=numbers(a),numbers(b)
 local keys,more={},false
 for k in pairs(x) do keys[k]=true end
 for k in pairs(y) do keys[k]=true end
 for k in pairs(keys) do
  local d=(x[k] or 0)-(y[k] or 0)
  if k=="dps" and math.abs(d)<.35 then d=0 end
  if d<-1e-9 then return false end
  if d>1e-9 then more=true end
 end
 return more
end
Q.dominates=dominates
-- What a brings over b, as the two questions of Path.lua: does it kill faster (or heal better), does it hold longer.
local function against(a,b)
 local x,y,list,mute={},{},{},{}
 for _,fact in ipairs(a.list or {}) do if fact.delta then x[fact.key]=fact.delta;mute[fact.key]=fact.neutral end end
 for _,fact in ipairs(b.list or {}) do if fact.delta then y[fact.key]=fact.delta;x[fact.key]=x[fact.key] or 0;mute[fact.key]=fact.neutral end end
 S.roles.total(x);S.roles.total(y)
 for key in pairs(y) do x[key]=x[key] or 0 end
 for key,v in pairs(x) do if math.abs(v-(y[key] or 0))>1e-9 then list[#list+1]={key=key,delta=v-(y[key] or 0),neutral=S.roles.now and mute[key] or nil} end end
 return S.path.sides(list)
end
local tradeoff={mixed=true,type=true,armor=true,effect=true}
-- Pure. Each entry has kind="read" (with its comparison), "unread" or "other", and may carry
-- usable=false and price. Returns the reading of the whole offer and the entry to point at.
function Q.decide(entries)
 local gains,trades,later,keeps,open={},{},{},{},0
 -- Reasons not to sell yet: a weapon still to learn, or an answer for level 60 that is on its way.
 local hold=false
 local waiting,refused,compared=false,0,0
 local simulated=false
 for i,e in ipairs(entries) do
  if e.loading then waiting=true
  elseif e.kind=="unread" and e.usable~=false then open=open+1
  -- The client also calls a piece unusable when only its level is missing.
  elseif e.kind=="read" and (e.usable~=false or e.later) then
   compared=compared+1
   if e.waiting then waiting=true
   elseif e.blocked then open=open+1
   else
    if e.delta then simulated=true end
    if e.keep then keeps[#keeps+1]=i end
    if e.untrained or e.unsure or e.also then hold=true end
    if e.later then if e.direction=="gain" then later[#later+1]=i end
    elseif e.direction=="gain" and not e.partial then gains[#gains+1]=i
    elseif tradeoff[e.open] or e.partial or e.direction=="uncertain" then trades[#trades+1]=i end
   end
  end
 end
 local out={open=open,trades=#trades}
 -- Nothing but answers that an unread effect leaves open: something to check, not to weigh.
 out.check=#trades>0
 for _,i in ipairs(trades) do out.check=out.check and entries[i].open=="effect" end
 if waiting then out.status="waiting";return out end
 if compared==0 then out.status="unread" end
 if #gains>0 and simulated then
  -- Simulated differences can be ordered. The first is clear when its whole interval is above the others.
  local best=gains[1]
  for _,i in ipairs(gains) do if entries[i].delta>entries[best].delta then best=i end end
  local low=entries[best].delta-(entries[best].margin or 0)
  local clear=true
  for i,e in ipairs(entries) do
   if i~=best and e.usable~=false and e.delta and not e.later and e.delta+(e.margin or 0)>=low then clear=false end
  end
  out.pick=best;out.status=clear and "best" or "lead"
  return out
 end
 if #gains==1 then out.pick=gains[1];out.status="only";return out end
 if #gains>1 then
  for _,i in ipairs(gains) do
   local all=true
   for _,j in ipairs(gains) do if i~=j and not dominates(entries[i],entries[j]) then all=false end end
   if all then out.pick=i;out.status="best";return out end
  end
  -- No piece beats the others on every number: their balances do (W.tilt, Path.lua), when one brings more at the least than any other
  -- at the most. They are all counted in the same points, whatever the place.
  local best
  for _,i in ipairs(gains) do
   local t=entries[i].tilt
   if not t then best=nil;break end
   if not best or t.gap>entries[best].tilt.gap then best=i end
  end
  for _,i in ipairs(best and gains or {}) do if i~=best and best and entries[i].tilt.high>=entries[best].tilt.low then best=nil end end
  if best then out.pick=best;out.status="best";return out end
  out.count=#gains;out.status="several"
  -- Two pieces for one place, one stronger, the other tougher: that is the choice to make.
  local a,b=entries[gains[1]],entries[gains[2]]
  if #gains==2 and a.slot==b.slot and not (a.plain or b.plain) then
   local kill,hold=against(a,b)
   local job=S.path.job()
   if kill=="gain" and hold=="loss" then out.sides={[gains[1]]=job,[gains[2]]="hold"}
   elseif kill=="loss" and hold=="gain" then out.sides={[gains[1]]="hold",[gains[2]]=job} end
  end
  return out
 end
 -- Nothing better today, but better at level 60: the reward to take, or to choose among.
 if #keeps>0 then out.status,out.count,out.pick="keep",#keeps,#keeps==1 and keeps[1] or nil;return out end
 if #trades>0 then out.status=simulated and "flat" or "trade";return out end
 if #later>0 then out.pick=#later==1 and later[1] or nil;out.status="later";return out end
 if out.status=="unread" and open>0 then return out end
 -- Nothing helps the character. Then, and only when every piece was read, the vendor price can decide.
 out.status=open>0 and "unread" or "none"
 if open==0 and not hold then
  local best,known=nil,true
  for i,e in ipairs(entries) do
   if not e.price then known=false
   elseif e.price>0 and (not best or e.price>entries[best].price) then best=i end
  end
  if known and best then out.sell=best end
 end
 return out
end

-- One reward of the open quest frame. kind is "choice", or "reward" for what is given in any case.
local function choice(i,kind)
 local name,icon,count,quality,usable,id=read(GetQuestItemInfo,kind,i)
 local link=read(GetQuestItemLink,kind,i)
 if id and not link and C_Item and C_Item.RequestLoadItemDataByID then pcall(C_Item.RequestLoadItemDataByID,id) end
 if type(link)~="string" or link=="" then return {index=i,id=id,loading=true,name=name,texture=icon,count=count or 1} end
 local item=L.parse(link)
 local e={index=i,id=item and item.id or id,link=link,name=name~="" and name or item and item.name,texture=icon,
  count=count or 1,quality=quality}
 if usable~=nil then e.usable=usable and true or false end
 if item then
  item.origin=T("quest.origin")
  -- The client knows whether this character may wear the piece, armor type included.
  if e.usable then item.proven=true;if item.result and item.result.facts then item.result=nil end end
  e.item=item;e.kind="read"
 else e.kind=S.facts.equippable(link) and "unread" or "other" end
 return e
end
local function price(e)
 if e.price~=nil or not e.link then return end
 local get=C_Item and C_Item.GetItemInfo or GetItemInfo
 local _,_,_,_,_,_,_,_,_,_,value=read(get,e.link)
 if type(value)=="number" then e.price=value*(e.count or 1) end
end
-- Copy the current comparison of a choice into the fields read by Q.decide.
local function refresh(e)
 price(e)
 if e.kind~="read" then return end
 local item=e.item
 local r=S.auto.latest(item)
 -- While more fights run, the finished answer stays on screen.
 if r and r.best and not r.preview and not r.interrupted then e.done=r
 elseif e.done and r and r.preview and S.comparing==item then r=e.done end
 local v=V.of(item,r)
 local row=v.rows[v.best or 1]
 e.verdict,e.row=v,row
 e.slot,e.direction,e.open,e.partial,e.tilt=row.slot,row.direction,row.open,false,row.tilt
 e.delta,e.margin,e.list,e.plain,e.later=row.delta,row.margin,row.facts,row.plain,row.cause=="level_item" or nil
 e.required=v.required
 e.ahead,e.keep,e.untrained=v.ahead,v.ahead and v.ahead.keep or nil,row.cause=="untrained" or nil
 e.unsure=S.auto.reads(item) or nil
 e.waiting=v.status=="pending" or v.status=="stopped" or row.delta and row.method=="simulation" and not row.settled or nil
 e.blocked=nil
 -- What is no gain for this role can be one for another: a reason to look twice, and not to sell. Once for each answer.
 local plan=v.method=="facts" and row.facts and not e.later and not e.untrained and e.usable~=false and row.direction~="gain" and item.result or nil
 if e.asked~=plan then
  e.asked,e.also,e.more=plan,nil,nil
  if plan then e.also,e.more=S.roles.other(item) end
 end
 if v.method=="facts" then e.waiting=nil;if not row.facts and row.status=="missing" then e.blocked=true end
 else
  e.partial=row.partial
  if not row.delta and (row.status=="missing" or row.status=="unavailable") then e.blocked=true end
 end
end
function Q.state()
 for _,e in ipairs(Q.entries) do refresh(e) end
 return Q.decide(Q.entries)
end
-- With nothing to choose, only a piece of equipment is worth a window.
local function shown()
 return Q.active and not Q.closed and (wanted() or Q.asked) and (#Q.entries>1 or Q.single and Q.gear and #Q.entries>0) and not combat() and not (Q.aside and S.frame and S.frame:IsShown())
end
-- The button of the game behind one of these rewards, while its window waits for a choice (QuestInfo.lua, QuestFrame.lua).
-- None for a quest that is only offered, nor when another addon stands in place of that window.
local function find(e)
 local f=QuestInfoFrame
 if type(QuestInfoItem_OnClick)~="function" or not f or not f.chooseItems or f.questLog or not QuestFrameRewardPanel:IsVisible() then return end
 for _,b in ipairs(f.rewardsFrame.RewardButtons) do if b.type=="choice" and b:GetID()==e.index and b:IsVisible() then return b end end
end
local function button(e)
 if not Q.active or Q.offered or Q.single or not DeltaSimDB or DeltaSimDB.questClick==false then return end
 local ok,b=pcall(find,e)
 return ok and b or nil
end
function Q.selectable(e) return button(e)~=nil end
-- What the game holds as chosen, whichever window was clicked.
function Q.chosen(e) return button(e)~=nil and QuestInfoFrame.itemChoice==e.index end
function Q.draw()
 if S.signs then S.signs.quest() end
 if not S.paintQuest then return end
 if not shown() then S.paintQuest(nil);return end
 S.paintQuest(Q.entries)
end
-- More fights for a finished answer: asked by the player, or because chance still decides the
-- number or the slot. This window stays open while the player reads it.
local function extend(e)
 local r=e.item.result
 if e.usable==false or not r or not r.best or not r.n or r.final then return end
 if e.refine and r.n<e.refine then return e.refine end
 return S.auto.further(r)
end
-- The next comparison to run. Level 60 uses the same sixty fights as a click in the bags.
local function pending()
 for _,e in ipairs(Q.entries) do
  if e.kind=="read" and (not e.item.result or e.item.result.interrupted) then return e,60 end
 end
 -- The answer with the fewest fights first, so that all of them settle together.
 local first,fights
 for _,e in ipairs(Q.entries) do
  local n=e.kind=="read" and extend(e)
  if n and (not first or n<fights) then first,fights=e,n end
 end
 return first,fights
end
local function collect()
 local n=read(GetNumQuestChoices) or 0
 local list,loading,gear={},false,false
 local function gather(kind,count,single)
  for i=1,math.min(count,8) do
   -- A reward can also be a currency on this client.
   if read(GetQuestItemInfoLootType,kind,i)~=1 then
    local e=choice(i,kind)
    e.given=kind=="reward" or nil
    local old=Q.entries[#list+1]
    if old and old.link and old.link==e.link then e=old end
    if e.loading then loading=true end
    if e.kind=="read" or e.kind=="unread" then gear=true end
    -- A potion given at the end has nothing to say beside a pair of gloves.
    if not single or e.kind~="other" and not e.loading then list[#list+1]=e end
   end
  end
 end
 Q.single=n<2
 gather("choice",n,Q.single)
 if Q.single then gather("reward",read(GetNumQuestRewards) or 0,true) end
 Q.entries=list;Q.loading=loading;Q.gear=gear
end
-- The window, or the signs alone, wait for these comparisons.
local function working() return shown() or Q.active and not Q.closed and S.signs.wanted() and #Q.entries>0 and not combat() end
local elapsed,waited=0,0
local function tick(self,dt)
 elapsed=elapsed+dt
 if elapsed<.12 then return end
 waited=waited+elapsed;elapsed=0
 -- Closed, switched off or in combat: nothing left to do until something wakes it again.
 if not working() then self:SetScript("OnUpdate",nil);Q.draw();return end
 if Q.loading and waited<20 then collect() end
 if not Q.gear and not Q.loading then self:SetScript("OnUpdate",nil);return end
 local e,n=pending()
 if e and not S.busy and not (n>60 and S.auto.improve("quest",e.item,n)) then L.calculate(e.item,n) end
 Q.draw()
 if not Q.loading and not pending() and not S.busy then
  for _,x in ipairs(Q.entries) do if x.price==nil and waited<20 then return end end
  self:SetScript("OnUpdate",nil)
 end
end
local function wake() elapsed=.12;frame:SetScript("OnUpdate",tick) end
function Q.close()
 Q.active,Q.closed,Q.asked,Q.loading,Q.single,Q.offered,Q.aside,Q.marked=nil,nil,nil,nil,nil,nil,nil,nil
 for _,e in ipairs(Q.entries) do if e.item and S.comparing==e.item then S.stop() end end
 Q.entries={}
 S.auto.improve("quest",nil)
 frame:SetScript("OnUpdate",nil)
 Q.draw()
end
-- A click in the window of the game shows on the card as well.
local heard
local function hear()
 if heard or type(hooksecurefunc)~="function" or type(QuestInfoItem_OnClick)~="function" then return end
 heard=pcall(hooksecurefunc,"QuestInfoItem_OnClick",function() if Q.active then Q.draw() end end)
end
local function start(offer)
 Q.close()
 if not S.supported() or not DeltaSimDB then return end
 hear()
 -- The game hides some rewards until the end. Do not reveal them in the offer.
 if offer and C_QuestLog and C_QuestLog.ShouldShowQuestRewards then
  local id=read(GetQuestID)
  if id and read(C_QuestLog.ShouldShowQuestRewards,id)==false then return end
 end
 -- offered: he has not accepted the quest yet. The rewards say whether it is worth doing, and the choice comes at its end.
 Q.active,Q.offered=true,offer or nil;waited=0
 collect()
 if #Q.entries>1 or Q.gear or Q.loading then wake() end
 -- From level 50 on, the rewards also fight as if the character were level 60.
 if S.companion.applies() then S.auto.collect() end
end
function Q.dismiss()
 Q.closed=true
 S.auto.improve("quest",nil)
 for _,e in ipairs(Q.entries) do if e.item and S.comparing==e.item then S.stop() end end
 Q.draw()
end
local function most() return math.max(1000,DeltaSimDB.iterations or 0) end
function Q.refine()
 for _,e in ipairs(Q.entries) do if e.kind=="read" and e.delta and e.usable~=false then e.refine=most() end end
 wake()
end
function Q.refinable()
 for _,e in ipairs(Q.entries) do
  local r=e.kind=="read" and e.usable~=false and e.item.result
  if r and r.best and r.n and not r.final and r.n<most() then return true end
 end
 return false
end
function Q.refining()
 for _,e in ipairs(Q.entries) do
  if e.kind=="read" and e.item.result and (extend(e) or e.done and S.comparing==e.item) then return true end
 end
 return false
end
-- The click of the player on a card.
function Q.choose(e)
 local b=not combat() and button(e)
 if not b then return end
 Q.marked=true
 pcall(QuestInfoItem_OnClick,b)
 Q.draw()
end
-- The page of one reward, the others in the list beside it. Two windows of this size do not fit side by side: this one
-- steps aside, and comes back when the page closes.
function Q.detail(e)
 if not e.item or combat() then return end
 for j=#Q.entries,1,-1 do
  local other=Q.entries[j]
  if other~=e and other.kind=="read" and other.usable~=false then L.record(other.item,T("quest.origin")) end
 end
 L.record(e.item,T("quest.origin"))
 L.open(2,nil,e.item)
 Q.aside=S.frame and S.frame:IsShown() or nil
 Q.draw()
end
function Q.back()
 if not Q.aside then return end
 Q.aside=nil
 if Q.active then wake();Q.draw() end
end
function Q.command(arg)
 if arg=="on" or arg=="off" then DeltaSimDB.questPopup=arg=="on" end
 if arg=="off" then Q.asked=nil end
 -- In front of a quest, the command opens its window this once.
 if arg=="" and Q.active then Q.asked,Q.closed,Q.aside=true,nil,nil;wake() end
 if arg~="" or not Q.active then print("|cffffd100DeltaSim|r "..T(wanted() and "quest.on" or "quest.off")) end
 Q.draw()
end
-- Money in words: icons would need the client's own formatter.
function Q.money(value)
 local parts={}
 for _,unit in ipairs({{10000,"gold"},{100,"silver"},{1,"copper"}}) do
  local n=math.floor(value/unit[1]);value=value-n*unit[1]
  if n>0 then parts[#parts+1]=T("money."..unit[2],n) end
 end
 return #parts>0 and table.concat(parts," ") or T("money.copper",0)
end
for _,event in ipairs({"QUEST_DETAIL","QUEST_COMPLETE","QUEST_PROGRESS","QUEST_GREETING","QUEST_FINISHED","QUEST_ITEM_UPDATE",
 "ITEM_DATA_LOAD_RESULT","PLAYER_REGEN_DISABLED","PLAYER_REGEN_ENABLED","ADDON_ACTION_FORBIDDEN","ADDON_ACTION_BLOCKED"}) do frame:RegisterEvent(event) end
-- A quest that an item or a place starts: the game puts it in the list of objectives and closes it at once, without its window
-- (QuestFrame.lua). There is nothing to read until the player opens it there.
local function elsewhere(item)
 if type(item)=="number" and item~=0 then return true end
 if type(QuestGetAutoAccept)~="function" or type(QuestIsFromAreaTrigger)~="function" then return false end
 local ok,place=pcall(function() return QuestGetAutoAccept() and QuestIsFromAreaTrigger() end)
 return ok and place and true or false
end
frame:SetScript("OnEvent",function(_,event,who)
 if event=="ADDON_ACTION_FORBIDDEN" or event=="ADDON_ACTION_BLOCKED" then
  -- The client would not hand the quest in after a choice made here: the player clicks the reward in its window, which
  -- settles it, and DeltaSim leaves that window alone from then on.
  if who~="DeltaSim" or not Q.marked or DeltaSimDB.questClick==false then return end
  DeltaSimDB.questClick=false
  print("|cffffd100DeltaSim|r "..T("quest.refused"))
  Q.draw()
 elseif event=="QUEST_DETAIL" and elsewhere(who) then Q.close()
 elseif event=="QUEST_DETAIL" or event=="QUEST_COMPLETE" then start(event=="QUEST_DETAIL")
 elseif event=="QUEST_FINISHED" or event=="QUEST_PROGRESS" or event=="QUEST_GREETING" then Q.close()
 elseif not Q.active then return
 elseif event=="PLAYER_REGEN_DISABLED" then frame:SetScript("OnUpdate",nil);Q.draw()
 elseif event=="PLAYER_REGEN_ENABLED" then waited=0;wake()
 -- The list itself can arrive after the window opened.
 elseif event=="QUEST_ITEM_UPDATE" then waited=0;collect();wake()
 elseif Q.loading then waited=0;wake() end
end)
-- Equipment, level or talents changed while the quest is open: the old answers are void.
function Q.invalidate()
 for _,e in ipairs(Q.entries) do if e.item then e.item.result=nil end;e.refine,e.done=nil,nil end
 if Q.active and not combat() then wake() end
end
