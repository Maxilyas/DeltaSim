-- The goal the player follows, as plain text on the screen: a place and what to get there.
-- S.goals.tracked says what, this file says where and when. During a fight the text stays, the mouse
-- goes through it and none of this runs.
local S,F,T=DeltaSim,DeltaSim.native,DeltaSim.text
local K={}
S.tracker=K
local W,PAD,GREY=244,22,"A39C90"
local LIMIT=5
-- The check mark of a finished line, written in the text like its word.
local CHECK="|TInterface\\AddOns\\DeltaSim\\Art\\tick.tga:14:14:0:0:64:64:0:64:0:64:200:192:178|t "
local function combat() return InCombatLockdown() or UnitAffectingCombat("player") end

-- ---- what it looks like. Returns the height it takes.
local function view(ui,goal)
 F.text(ui,PAD,PAD,W,21,T("tracker.title"),F.gold,15)
 ui.add("fill",PAD,PAD+23,W,1.4,{color="8D7436"})
 local y=PAD+29
 local function line(text,color,size,h,x) F.text(ui,PAD+(x or 0),y,W-(x or 0),h,text,color,size);y=y+h end
 line(S.shorten(goal.place or "",30),F.gold,13,18)
 if goal.note then line(S.shorten(goal.note,35),F.dim,11,15);y=y+1 end
 for j=1,math.min(LIMIT,#goal.lines) do
  local v=goal.lines[j]
  if v.done then line(CHECK..S.shorten(v.text or "",21).."  "..T("tracker.done"),GREY,13,18)
  else
   -- So many letters at most, and never wider than the line: some letters are twice as wide as others.
   line(F.fit(S.shorten(v.text or "",v.amount and 26 or 30),13,W-(v.amount and F.width("  "..v.amount,13) or 0))..(v.amount and "  |cff"..(F.tone[v.tone] or F.dim)..v.amount.."|r" or ""),F.ink,13,18)
   if v.where then y=y-2;line(S.shorten(v.where,33),F.dim,11,15,8) end
  end
 end
 y=y+PAD
 -- A shade under the letters, with no edge to see: this is text on the landscape, not a panel.
 for j=0,2 do F.nine(ui,"skin1","glow",j*8,j*8,W+2*PAD-j*16,y-j*16,{32,32},1,"000000",.17) end
 return y
end
function S.trackerLayout(goal)
 local h
 local list=S.compose(function(ui)
  h=view(ui,goal)
  ui.hit(PAD,PAD,W,h-2*PAD,K.click,T("tracker.title").."\n"..T("tracker.tip"))
 end)
 return list,W+2*PAD,h
end

-- ---- where it stands
-- The game keeps its own objectives on the right edge, 260 wide and 260 under the top, below the map.
-- This text starts at the same height, on their left. Without them there, the place is free.
local COLUMN,TOP,SPACE=265,-262+PAD,14-PAD
local function ratio(f) return f:GetEffectiveScale()/UIParent:GetEffectiveScale() end
local function column()
 local q=ObjectiveTrackerFrame
 local ok,left=pcall(function() return q:GetLeft()*ratio(q) end)
 if not ok or type(left)~="number" or issecretvalue and issecretvalue(left) then return COLUMN+SPACE end
 local width=UIParent:GetWidth()
 return left>width/2 and width-left+SPACE or PAD+SPACE
end
local function place(f)
 local own=DeltaSimDB.trackerPoint
 local scale=f.GetScale and f:GetScale() or 1
 f:ClearAllPoints()
 if type(own)=="table" and type(own[2])=="number" and type(own[3])=="number" then
  local corner=own[1]=="TOPLEFT" and "TOPLEFT" or "TOPRIGHT"
  f:SetPoint(corner,UIParent,corner,own[2]/scale,own[3]/scale)
 else f:SetPoint("TOPRIGHT",UIParent,"TOPRIGHT",-column()/scale,TOP/scale) end
end
-- Kept from the nearest upper corner: the text grows downward, and the screen can change size.
local function remember(f)
 local n=ratio(f)
 local left,right,top=f:GetLeft()*n,f:GetRight()*n,f:GetTop()*n
 local width,height=UIParent:GetWidth(),UIParent:GetHeight()
 DeltaSimDB.trackerPoint=left+right>width and {"TOPRIGHT",right-width,top-height} or {"TOPLEFT",left,top-height}
end
local function drop()
 if not K.moving then return end
 K.moving=nil
 local f=S.trackerFrame
 f:StopMovingOrSizing()
 -- The client would keep a place of its own for this window.
 if f.SetUserPlaced then pcall(f.SetUserPlaced,f,false) end
 if pcall(remember,f) then place(f) end
end
-- Called after each drawing with the window and the area that takes the clicks.
function K.ready(f,area)
 if K.area~=area then
  K.area=area
  f:EnableMouse(false)
  area:RegisterForDrag("LeftButton")
  area:SetScript("OnDragStart",function() if not combat() then K.moving=true;f:StartMoving() end end)
  area:SetScript("OnDragStop",drop)
 end
 if not K.moving then place(f) end
end

-- ---- when it shows
local function goal()
 if not DeltaSimDB or DeltaSimDB.tracker==false or not S.goals or type(S.goals.tracked)~="function" then return end
 local ok,g=pcall(S.goals.tracked)
 if not ok then K.lastError=g;return end
 if type(g)=="table" and type(g.lines)=="table" then return g end
end
-- A right click puts this goal aside, for this character, until another one is followed. The place names
-- the goal: its pieces change with the numbers.
local function store() return S.state or K end
local function aside(g)
 local s=store()
 if s.trackerAside~=(g.place or "") then s.trackerAside=nil end
 return s.trackerAside~=nil
end
local function edges(f)
 local s=f:GetEffectiveScale()
 return f:GetLeft()*s,f:GetRight()*s,f:GetTop()*s,f:GetBottom()*s
end
-- The small windows of DeltaSim open on this side too. The text leaves them the place.
local function covered()
 for _,f in ipairs({S.rollFrame or false,S.reminderFrame or false,S.questFrame or false}) do
  if f and f:IsShown() then
   local ok,l,r,t,b=pcall(edges,f)
   local own,l2,r2,t2,b2=pcall(edges,S.trackerFrame)
   if ok and own and l<r2 and l2<r and b<t2 and b2<t then return true end
  end
 end
 return false
end
function K.yield()
 local f=S.trackerFrame
 if not f or not K.goal then return end
 if covered() then f:Hide() else f:Show() end
end
for _,name in ipairs({"paintRoll","paintReminder","paintQuest"}) do
 local paint=S[name]
 S[name]=function(...) paint(...);K.yield() end
end
local function signature(g)
 local t={g.place or "",g.note or "",tostring(DeltaSimDB.windowScale)}
 for _,v in ipairs(g.lines) do
  for _,k in ipairs({"text","where","amount","tone","done"}) do t[#t+1]=tostring(v[k]) end
 end
 return table.concat(t,"\1")
end
local function draw()
 local g=goal()
 if g and aside(g) then g=nil end
 local now=g and signature(g)
 if now~=K.drawn then
  K.goal=g
  S.paintTracker(g)
  K.drawn=now
 end
 K.yield()
end
-- Cheap when nothing changed: each reading of the bags calls it. A fight ends with one.
function K.draw()
 if combat() then return end
 local ok,err=pcall(draw)
 if not ok then K.lastError=err end
end
-- The goal speaks of the character, who is read a moment after the login and after each change.
local read=S.read
function S.read(reset)
 local ok=read(reset)
 if ok then K.draw() end
 return ok
end
function K.set(on)
 DeltaSimDB.tracker=on and true or false
 store().trackerAside=nil
 K.draw()
end
function K.click(button)
 if combat() then return end
 if button=="RightButton" then
  if not K.goal then return end
  store().trackerAside=K.goal.place or ""
  K.draw()
  print("|cffffd100DeltaSim|r "..T("tracker.aside"))
  return
 end
 if (not S.live or S.stale) and not S.read() then return end
 S.display.opening();S.essential.navigate(2);S.open();S.total()
end
local frame=CreateFrame("Frame")
for _,event in ipairs({"PLAYER_ENTERING_WORLD","PLAYER_REGEN_DISABLED","PLAYER_REGEN_ENABLED","BAG_UPDATE_DELAYED","PLAYER_EQUIPMENT_CHANGED"}) do
 frame:RegisterEvent(event)
end
frame:SetScript("OnEvent",function(_,event)
 if event=="PLAYER_REGEN_DISABLED" then
  drop()
  if K.area then K.area:EnableMouse(false) end
  return
 end
 if event=="PLAYER_REGEN_ENABLED" and K.area then K.area:EnableMouse(true) end
 if S.supported() then K.draw() end
end)
