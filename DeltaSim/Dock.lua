-- Hangs the window beside the game's character window and lays our signs over its equipment slots.
-- DeltaSim never depends on it: a missing frame, an error, combat or too little room leaves the free
-- window. The game's frames are read, opened through the panel manager of the game and given children.
-- Nothing of theirs is replaced or written to, and nothing happens before the player opens the
-- character window or DeltaSim.
local S,M=DeltaSim,DeltaSimProfiles
local T=S.text
local K={}
S.dock=K
local ART="Interface\\AddOns\\DeltaSim\\Art\\"
-- Under LEAST the texts are too small to read. EDGE stays free along the screen. The bronze of the
-- character window passes its left side by 13 units. The column of side tabs already ends in a blank.
local LEAST,EDGE,NEAR,FAR=.62,8,4,14
local parts={"Head","Neck","Shoulder",nil,"Chest","Waist","Legs","Feet","Wrist","Hands","Finger0","Finger1","Trinket0","Trinket1","Back","MainHand","SecondaryHand","Ranged"}
-- active: our window hangs. held: it was moved and must be given back its own place. asked: this page
-- has had its try. lost: it would hang with more room. broken: an error closed this road until the next login.
local active,held,asked,lost,broken=false,false,false,false,false
local told,opened,seen,aside,slots,badge,worth,eye,ears,keys
local home,over={},{}
local show
local function combat() return InCombatLockdown() or UnitAffectingCombat("player") end
local function host(slot) return _G["Character"..parts[slot].."Slot"] end

-- ---- places, all in the units of UIParent whatever the scale of a frame. Nothing if it was never placed.
local function box(f)
 local l,r,t=f:GetLeft(),f:GetRight(),f:GetTop()
 if not l or not r or not t then return end
 local k=f:GetEffectiveScale()/UIParent:GetEffectiveScale()
 return l*k,r*k,t*k
end
-- From left to right, the character window with what stands outside its right edge.
local function taken()
 local l,r=box(CharacterFrame)
 if not l then return end
 local function beside(f)
  if not f or not f:IsShown() then return end
  local _,edge=box(f)
  r=math.max(r,edge or r)
 end
 beside(CharacterFrame.ModeTabs);beside(badge)
 return l,r
end
local function screen()
 local x,y=UIParent:GetLeft() or 0,UIParent:GetBottom() or 0
 return x+EDGE,x+UIParent:GetWidth()-EDGE,y+EDGE,y+UIParent:GetHeight()-EDGE
end
-- The largest scale beside something that goes from l to r, and whether it is on its left.
local function room(l,r)
 local w,h=S.extent()
 local x0,x1,y0,y1=screen()
 local own=S.ownScale()
 local most=math.min(own,(y1-y0)/h)
 local right,left=math.min(most,(x1-r-NEAR)/w),math.min(most,(l-FAR-x0)/w)
 local s=math.max(right,left)
 if s>=math.min(LEAST,own) then return s,left>right end
end
local function measure()
 local l,r=taken()
 local _,_,t=box(CharacterFrame)
 return table.concat({l or 0,r or 0,t or 0,UIParent:GetWidth(),UIParent:GetHeight(),UIParent:GetEffectiveScale(),PaperDollFrame:IsVisible() and 1 or 0}," ")
end
-- Tops level when the screen is high enough, else as high as it takes. A page that keeps an empty
-- margin around its stone says how much in S.view.blank: the stone is what has to be level.
local function fit()
 local l,r=taken()
 local s,left
 if l and CharacterFrame:IsShown() then s,left=room(l,r) end
 if not s then return false end
 local a,b,top=box(CharacterFrame)
 local _,h=S.extent()
 local _,_,y0,y1=screen()
 local blank=S.view and S.view.blank or 0
 local x,y=left and l-FAR-a or r+NEAR-b,math.max(y0+h*s,math.min(y1,top+blank*s))-top
 local f=S.frame
 held=true
 f:SetScale(s);f:ClearAllPoints()
 f:SetPoint(left and "TOPRIGHT" or "TOPLEFT",CharacterFrame,left and "TOPLEFT" or "TOPRIGHT",x/s,y/s)
 seen=measure()
 return true
end
-- Opening the character window pushes away the quest, the merchant or the bank already on screen.
local function crowded()
 for _,place in ipairs({"left","center","right","doublewide","fullscreen"}) do
  local f=GetUIPanel and GetUIPanel(place)
  if f and f:IsShown() then return true end
 end
 return false
end
-- Alone, our window opens in the middle of the screen, on the list of the auction house that the player reads (1 January 2027). It goes right,
-- as far as it takes to clear what the game shows, or as the screen allows. Too many windows: the first one, where he works, stays clear.
-- Where he dragged it, it stays.
function K.aside()
 local f=S.frame
 if active or not f or f.moved or combat() or not GetUIPanel then return end
 local x0,x1=screen()
 local s=f:GetScale()
 local wide=f:GetWidth()*s
 local first,all
 for _,place in ipairs({"left","doublewide","center","right"}) do
  local g=GetUIPanel(place)
  local _,r
  if g and g:IsShown() then _,r=box(g) end
  if r then first=first or r;all=math.max(all or r,r) end
 end
 if not first then return end
 local middle=(x0+x1-wide)/2
 local x=math.max(middle,all+NEAR)
 if x+wide>x1 then x=math.max(middle,math.min(x1-wide,first+NEAR)) end
 f.aside=true
 f:ClearAllPoints();f:SetPoint("LEFT",UIParent,"LEFT",(x-x0+EDGE)/s,0)
end
-- Opening it to find no room would only flash. It opens at 16 from the edge, or where it was last.
-- Before its first opening it has neither a place nor its real width.
local function hopeful()
 local c=CharacterFrame
 local l,r=taken()
 local own=c.rightPaneCollapsed and CHARACTER_FRAME_COLLAPSED_WIDTH or CHARACTER_FRAME_WIDTH or c:GetWidth()
 local wide=l and r-l or (own+(c.ModeTabs and c.ModeTabs:GetWidth() or 0))*c:GetEffectiveScale()/UIParent:GetEffectiveScale()
 local x=(UIParent:GetLeft() or 0)+16
 return room(x,x+wide) or l and room(l,r) and true or false
end

-- ---- our signs over the slots
-- The cursor carries something, a poison or an enchantment waits for its piece, the smith's hammer is
-- out: the next click on a slot belongs to the game.
local function busy()
 return GetCursorInfo and GetCursorInfo()~=nil or CursorHasItem and CursorHasItem()
  or SpellIsTargeting and SpellIsTargeting() or InRepairMode and InRepairMode() or false
end
-- Held keys give the slots back to the game too: link in chat, dressing room, list of pieces under Alt.
function show()
 local on=slots and not combat() and not busy()
 local free=IsModifierKeyDown and IsModifierKeyDown()
 for slot,b in pairs(over) do
  local v=on and slots[slot]
  local there=v and true or false
  local open=there and v.fn and (v.tried or not free) and slot~=aside and true or false
  if b.open~=open then
   if not open then b.leave(b) end
   b.open=open;b:EnableMouse(open)
  end
  if b.there~=there then b.there=there;b:SetShown(there) end
 end
end
local function piece(b,name,sub,w,h,at,x,y)
 local p=DeltaSimNative[name]
 local z=b:CreateTexture(nil,"ARTWORK",nil,sub)
 z:SetTexture(ART.."native.tga");z:SetTexCoord(p[1],p[2],p[3],p[4])
 z:SetSize(w,h);z:SetPoint("CENTER",b,at or "CENTER",x or 0,y or 0)
 return z
end
K.piece=piece
local function overlay(slot)
 local base=host(slot)
 local b=S.area(base)
 local w=base:GetWidth()
 -- Known at once: half built by an error, it must still be taken away from the slot.
 b.there,b.open,b.leave=true,true,b:GetScript("OnLeave")
 over[slot]=b
 -- Exactly the slot: the small arrows of the equipment sets stand right beside it.
 b:SetAllPoints(base);b:SetFrameLevel(base:GetFrameLevel()+8)
 b.icon=b:CreateTexture(nil,"ARTWORK",nil,0);b.icon:SetAllPoints(b);b.icon:SetTexCoord(.07,.93,.07,.93)
 b.rim=piece(b,"rim",1,w+2,w+2)
 b.veil=b:CreateTexture(nil,"ARTWORK",nil,2);b.veil:SetPoint("CENTER",b,"CENTER",0,0);b.veil:SetSize(w+4,w+4);b.veil:SetColorTexture(.03,.03,.02,.66)
 b.plate=piece(b,"plate",3,w-3,12,"BOTTOM",0,7.5)
 b.gold=piece(b,"select",4,w*50/37,w*50/37)
 -- The mark goes past the slot. A frame of its own keeps it above the gold of the slot over it.
 local front=CreateFrame("Frame",nil,b)
 front:SetAllPoints(b);front:SetFrameLevel(b:GetFrameLevel()+2)
 -- The better piece that he owns stands in the corner, and the arrow on it (v.better).
 b.other=front:CreateTexture(nil,"ARTWORK",nil,0);b.other:SetSize(16,16);b.other:SetPoint("CENTER",front,"TOPRIGHT",-4,-4);b.other:SetTexCoord(.07,.93,.07,.93)
 b.edge=piece(front,"rim",1,20,20,"TOPRIGHT",-4,-4)
 b.mark=piece(front,"mark_up",2,20,21,"TOPRIGHT",-3,-3)
 b.word=b:CreateFontString(nil,"OVERLAY")
 b.word:SetFont(STANDARD_TEXT_FONT,9,"");b.word:SetTextColor(1,1,1);b.word:SetPoint("CENTER",b.plate,"CENTER",0,0);b.word:SetText(T("dock.try"))
 local enter=b:GetScript("OnEnter")
 -- Nothing tells that the hammer is out: look once more before taking the pointer.
 b:SetScript("OnEnter",function(self) if busy() then show() else enter(self) end end)
 -- A piece that is dragged away belongs to the game: this slot is open to it until the pointer leaves.
 b:RegisterForDrag("LeftButton")
 b:SetScript("OnDragStart",function() if slots and not slots[slot].tried then aside=slot;show() end end)
 -- The right button uses the piece, as always. Refused in combat, where nothing is created.
 if b.SetPassThroughButtons then b.passes=pcall(b.SetPassThroughButtons,b,"RightButton") end
 if b.passes then b:RegisterForClicks("LeftButtonUp") end
 -- The stick of a gamepad must not stop on both.
 if SmartNavigation_MarkFrameIgnored then pcall(SmartNavigation_MarkFrameIgnored,b) end
 return b
end
local function picture(try)
 local tex=try.id and C_Item and C_Item.GetItemIconByID and C_Item.GetItemIconByID(try.id)
 if tex and tex~=0 and tex~=134400 then return tex end
 return "Interface\\Icons\\"..(try.icon or "INV_Misc_QuestionMark")
end
local function rim(z,quality)
 local r,g,l=1,1,1
 if quality and C_Item and C_Item.GetItemQualityColor then r,g,l=C_Item.GetItemQualityColor(quality) end
 z:SetVertexColor(r,g,l)
end
local function dress()
 for _,slot in ipairs(M.slots) do
  local v=slots[slot]
  if v then
   local b=over[slot] or overlay(slot)
   local try=v.tried
   local gold=v.selected or v.lit
   local p=v.mark and DeltaSimNative["mark_"..v.mark]
   -- A piece on trial hides the worn one: there, the right button brings the worn one back.
   if b.passes and try then b.passes=false;pcall(b.SetPassThroughButtons,b);b:RegisterForClicks("LeftButtonUp","RightButtonUp")
   elseif b.passes==false and not try and pcall(b.SetPassThroughButtons,b,"RightButton") then b.passes=true;b:RegisterForClicks("LeftButtonUp") end
   b.icon:SetShown(try and true or false);b.plate:SetShown(try and true or false);b.word:SetShown(try and true or false)
   b.rim:SetShown(try and try.id and true or false)
   if try and try.id then
    b.icon:SetTexture(picture(try))
    rim(b.rim,try.quality)
   -- The try leaves this place empty.
   elseif try then b.icon:SetColorTexture(.06,.05,.04) end
   b.veil:SetShown(v.dim and not gold and true or false)
   b.gold:SetShown(gold and true or false)
   b.mark:SetShown(p and true or false)
   local other=p and not try and v.better or nil
   b.other:SetShown(other and true or false);b.edge:SetShown(other and true or false)
   if other then b.other:SetTexture(picture(other));rim(b.edge,other.quality) end
   if p then
    b.mark:SetTexCoord(p[1],p[2],p[3],p[4])
    b.mark:SetSize(other and 14 or 20,other and 15 or 21);b.mark:ClearAllPoints();b.mark:SetPoint("CENTER",b.mark:GetParent(),"TOPRIGHT",other and 1 or -3,other and -15 or -3)
   end
   local say=try and T("dock.tryTip")..(v.tip and "\n"..v.tip or "") or v.tip or ""
   local tip=M.slotNames[slot]..(say~="" and "\n"..say or "")
   local id,worn=v.id,slot
   if try then id,worn=try.id,nil end
   if b.tip~=tip or b.itemID~=id or b.inventory~=worn then b.leave(b) end
   b.action,b.tip,b.nativeTip,b.itemID,b.inventory,b.slot=v.fn,tip,say,id,worn,slot
   b.link=try and try.link or not try and GetInventoryItemLink("player",slot) or nil
  end
 end
end

-- ---- what is listened to while the window hangs, and only then
local signals={"CURSOR_CHANGED","CURRENT_SPELL_CAST_CHANGED","MODIFIER_STATE_CHANGED","PLAYER_REGEN_DISABLED"}
local function hear(on)
 if not ears then
  if not on then return end
  ears=CreateFrame("Frame")
  ears:SetScript("OnEvent",function(_,e) if e=="PLAYER_REGEN_DISABLED" then slots=nil end;show() end)
 end
 for _,e in ipairs(signals) do
  if not on then pcall(ears.UnregisterEvent,ears,e)
  elseif not C_EventUtils or C_EventUtils.IsEventValid(e) then pcall(ears.RegisterEvent,ears,e) end
 end
end
-- The game answers Escape in this order: a dialog, a menu, a cast, and only then the windows, all of
-- them at once. Ours closes alone, after the first three.
local function waiting()
 local menus=Menu and Menu.GetManager and Menu.GetManager()
 return StaticPopup_IsAnyDialogShown and StaticPopup_IsAnyDialogShown() or menus and menus:GetOpenMenu()
  or DropDownList1 and DropDownList1:IsShown() or SpellIsTargeting and SpellIsTargeting()
  or UnitCastingInfo and UnitCastingInfo("player") or UnitChannelInfo and UnitChannelInfo("player")
end
local function escape(self,key)
 local bound=GetBindingFromClick and GetBindingFromClick(key) or key=="ESCAPE" and "TOGGLEGAMEMENU"
 if bound~="TOGGLEGAMEMENU" or not active or combat() then return end
 local ok,first=pcall(waiting)
 if not ok or first then return end
 self:SetPropagateKeyboardInput(false)
 S.frame:Hide()
end
local function listen(on)
 if keys==nil and on then
  local ok,f=pcall(CreateFrame,"Frame",nil,S.frame,"InsecureKeyboardInputPropagatorTemplate")
  keys=ok and f and f.SetPropagateKeyboardInput and f.GetPropagateKeyboardInput and f or false
  if keys then keys:SetAllPoints(S.frame);keys:SetScript("OnKeyDown",escape) end
 end
 if not keys then return end
 if on then keys:SetPropagateKeyboardInput(true) end
 -- Every other key must reach the game. Without that certainty this frame stays deaf.
 keys:EnableKeyboard(on and keys:GetPropagateKeyboardInput() and true or false)
end
local watch
local function fail(err)
 broken,lost,S.dockError=true,false,err
 if active then K.detach();S.Draw() else watch(false) end
end
-- No event tells that the character window moved, that its tabs changed or that the hammer is out.
local function look()
 if combat() then show();return end
 if active then
  if not CharacterFrame:IsShown() then S.frame:Hide();return end
  if measure()~=seen and not K.place() then S.Draw();return end
  if aside and not over[aside]:IsMouseOver() then aside=nil end
  show()
 elseif lost and not S.frame.moved and K.wanted() and PaperDollFrame:IsVisible() then
  local now=measure()
  if now~=seen then
   seen=now
   if K.attach() then S.Draw() end
  end
 end
end
local function tick(self,elapsed)
 self.wait=self.wait-elapsed
 if self.wait>0 then return end
 self.wait=.1
 local ok,err=pcall(look)
 if not ok then fail(err) end
end
-- A child of our window: it sleeps as soon as the window is closed.
function watch(on)
 if on and not eye then eye=CreateFrame("Frame",nil,S.frame) end
 if eye then eye.wait=0;eye:SetScript("OnUpdate",on and tick or nil) end
end

-- ---- our button, in the column of the side tabs, under the last one. The inspect window of the game has the same
-- column (Inspect.lua): the button looks the same there, and stands at the same place.
function K.face(b)
 b:SetSize(40,40);b:RegisterForClicks("LeftButtonUp")
 piece(b,"button_dark",0,40,40)
 local z=b:CreateTexture(nil,"ARTWORK",nil,1)
 z:SetTexture(ART.."mark.tga");z:SetVertexColor(1,.82,.10);z:SetSize(24,24);z:SetPoint("CENTER",b,"CENTER",0,1)
end
-- low: how far down its window, when it shows no tab.
function K.foot(b,window,low)
 local column=window.ModeTabs
 local last=column
 for _,tab in ipairs(column and column.Tabs or {}) do if tab:IsShown() then last=tab end end
 b:ClearAllPoints()
 if column and column:IsShown() then b:SetPoint("TOPLEFT",last,"BOTTOMLEFT",9,-6)
 else b:SetPoint("TOPLEFT",window,"TOPRIGHT",9,-low) end
end
local function sign()
 local c=CharacterFrame
 if not badge then
  if combat() or not S.supported() then return end
  local b=S.area(c)
  badge=b
  K.face(b)
  b.tip=T("dock.name").."\n"..T("dock.what")
  b.action=function() SlashCmdList.DELTASIM("") end
 end
 K.foot(badge,c,420)
end
-- What the worn equipment is worth in the chosen fight, under the level of the character. It hangs from the line of the
-- game, and leaves with it when the page of the pet takes its place. Nothing without a number: only the
-- beta gives one below level 60.
local function tag()
 local host=PaperDollLevelInfo
 local v=host and DeltaSimDB and DeltaSimDB.sheetWorth~=false and S.worth and S.worth() or nil
 if not worth then
  if not v or combat() or not S.supported() then return end
  worth=S.area(host)
  -- Between the letters of that line and the buttons that turn the model: 24 units, the empty edge of the buttons included.
  worth:SetSize(100,16);worth:SetPoint("TOP",host,"BOTTOM",0,3);worth:RegisterForClicks("LeftButtonUp")
  worth.back=piece(worth,"plate",0,100,16)
  local z=worth:CreateTexture(nil,"ARTWORK",nil,1)
  z:SetTexture(ART.."mark.tga");z:SetVertexColor(1,.82,.10);z:SetSize(12,12);z:SetPoint("LEFT",worth,"LEFT",7,0)
  worth.word=worth:CreateFontString(nil,"OVERLAY")
  worth.word:SetFont(STANDARD_TEXT_FONT,12,"");worth.word:SetPoint("LEFT",worth,"LEFT",20,0);worth.word:SetPoint("RIGHT",worth,"RIGHT",-6,0);worth.word:SetJustifyH("CENTER")
  worth.action=function() SlashCmdList.DELTASIM("") end
 end
 worth:SetShown(v and true or false)
 if not v then return end
 local text=((v.rough or v.beta) and "≈ " or "")..S.figure(v.dps).." "..S.whose()..(v.fight and "   ·   "..v.fight or "")
 local wide=math.ceil(S.native.width(text,12))+30
 worth:SetSize(wide,16);worth.back:SetSize(wide,16)
 worth.word:SetText(text)
 if v.rough then worth.word:SetTextColor(.72,.68,.61) else worth.word:SetTextColor(1,1,1) end
 local real=S.beta.crowd(v.dps)
 worth.tip=T(v.beta and "dock.worthBeta" or "dock.worth")..(real and " "..real or "")..(v.margin and "\n"..T("tip.margin",S.comma(string.format("%.1f",math.max(.1,v.margin)))) or "")..(v.n and v.n>0 and "   ·   "..T("tip.samples",v.n) or "")
 worth.nativeTip=worth.tip
end
-- Nothing is made before the player opens the character window.
function K.tag()
 if not CharacterFrame or not CharacterFrame:IsShown() then return end
 local ok,err=pcall(tag)
 if not ok then S.dockError=err;if worth then worth:Hide() end end
end
local function shown()
 K.tag();S.gearscore.show()
 local ok,err=pcall(sign)
 if ok then return end
 S.dockError=err
 if badge then badge:Hide() end
end
-- Alt+Z hides the whole interface: the character window is still open then.
local function hidden()
 if active and S.frame:IsShown() and not CharacterFrame:IsShown() then S.frame:Hide() end
end

-- ---- taking hold, letting go
-- Opened by ShowUIPanel before the player ever pressed its key, the window does not know which page it shows: no stone behind its small
-- tabs, no side tab lit, the face of the player for its emblem (CharacterFrame.lua, RefreshDisplay). They are drawn after the
-- game, on its pictures only: nothing is written on its frames.
local function finish()
 local c=CharacterFrame
 if c.activeSubframe~=nil or not PaperDollFrame:IsShown() then return end
 local stone=c.RightPaneHost and c.RightPaneHost.StoneBg
 if stone then stone:Show() end
 local tab=c.ModeTabs and c.ModeTabs.Tabs and c.ModeTabs.Tabs[1]
 if tab and tab.SelectedTexture then tab.SelectedTexture:Show() end
 if c.SetPortraitToSpecIcon then c:SetPortraitToSpecIcon() end
end
local finished
local function hang()
 local c,p=CharacterFrame,PaperDollFrame
 if not c or not p or not ShowUIPanel or not HideUIPanel then return false end
 for _,slot in ipairs(M.slots) do if not host(slot) then return false end end
 if not told then told=true;c:HookScript("OnShow",shown);c:HookScript("OnHide",hidden) end
 lost=true
 if not p:IsVisible() then
  -- Another page is on screen, or was the last one: it stays the player's. Ours is free, and hangs once the
  -- equipment is back. Closed: it only opens for a chance to hang.
  -- Never ToggleCharacter: run by an addon it leaves its mark on CharacterFrame.activeSubframe. The game reads that
  -- while it opens the window (CharacterFrame.lua, OnShow), then writes on the health bar of the player, and stops
  -- with an error on a value that addons may not read, again at each change of health. ShowUIPanel goes through the
  -- secure delegate of the game and writes nothing.
  if c:IsShown() or not p:IsShown() or crowded() or not hopeful() then seen=nil;return false end
  if c.activeSubframe==nil and not finished and type(hooksecurefunc)=="function" and type(c.RefreshDisplay)=="function" then
   finished=true;hooksecurefunc(c,"RefreshDisplay",function() pcall(finish) end)
  end
  opened=true;ShowUIPanel(c)
  if not p:IsVisible() then return false end
 end
 shown()
 local f=S.frame
 home={f:GetPoint(1)}
 if not fit() then return false end
 lost=false
 -- Among the game's own windows: the bags and the equipment sets come in front when they are clicked.
 f:SetFrameStrata(c:GetFrameStrata())
 if f.SetToplevel and f.Raise then f:SetToplevel(true);f:Raise() end
 hear(true);listen(true);watch(true)
 return true
end
local function release()
 if held then
  held=false
  local f=S.frame
  f:ClearAllPoints()
  if home[1] then f:SetPoint(home[1],home[2],home[3],home[4],home[5]) else f:SetPoint("CENTER") end
  f:SetFrameStrata("DIALOG")
 end
 hear(false);listen(false);watch(lost)
end
function K.wanted() return not DeltaSimDB or DeltaSimDB.docked~=false end
function K.active() return active end
function K.detach()
 slots=nil;show()
 if not active then return end
 active=false;aside=nil
 local ok,err=pcall(release)
 if not ok then broken=true;S.dockError=err end
end
function K.attach()
 if active then return K.place() end
 lost,opened=false,false
 asked=K.wanted()
 if not asked or broken or not S.frame or combat() then return false end
 -- The size of the page answers for the place the window is about to take.
 active=true
 local ok,done=pcall(hang)
 if ok and done then S.frame.moved=nil;return true end
 if not ok then broken,lost,S.dockError=true,false,done end
 K.detach()
 if opened then pcall(HideUIPanel,CharacterFrame) end
 return false
end
function K.place()
 if not active then return false end
 if combat() then return true end
 local ok,done=pcall(fit)
 if ok and done then return true end
 if ok then lost,seen=true,nil else broken=true;S.dockError=done end
 K.detach()
 return false
end
-- Called at each drawing. True when the window just took hold of the character window or let go of
-- it: the page has to be laid out again.
function K.follow()
 local was=active
 if not K.wanted() then asked,lost=false,false;K.detach();watch(false)
 elseif active then K.place()
 elseif not asked then K.attach() end
 return active~=was
end
function K.paint(list)
 slots=active and not combat() and list or nil
 if slots then
  local ok,err=pcall(dress)
  if not ok then fail(err);return end
 end
 show()
end
-- All that is done at login: ask to be told when the character window opens or closes.
if EventRegistry and EventRegistry.RegisterCallback then
 told=pcall(EventRegistry.RegisterCallback,EventRegistry,"CharacterFrame.Show",shown,K)
  and pcall(EventRegistry.RegisterCallback,EventRegistry,"CharacterFrame.Hide",hidden,K)
end
