"""The window hung on the game's character window: places, clicks, closing, every way out. Add --zip <archive>.
Draws apercus/fiche.png when the preview fonts are there (tools/preview_fonts.sh).

The client below resolves anchors, scales, visibility, frame levels, mouse and keyboard like the real one. Its
character window has the sizes and the functions of Blizzard_UIPanels_Game/Camelot (CharacterFrame.xml and .lua,
PaperDollFrame.xml and .lua) and of the panel manager. It refuses what a real client refuses to an addon: a field
or a script written on a game frame, a panel opened in combat, an unknown event or template."""
import display,ui
from lupa.lua51 import LuaRuntime

# The last one is 2560 x 1080 without a chosen scale: wide enough for anything, so its height decides.
SIZES=((1365,768),(1024,768),(1707,960),(1920,1080),(2560,1080),(1820,768))
CLIENT=r'''
local base=getmetatable(CreateFrame("Frame")).__index
table.remove(mockFrames)
local first=CreateFrame
local st=setmetatable({},{__mode="k"})
mockState=st
inside,secure=0,false          -- depth of game code, and whether the player started it
blocked,mockErrors,created={},{},0
mockScale=mockScale or 1
local function report(e) mockErrors[#mockErrors+1]=tostring(e) end
-- Addon code called by the game: never trusted, and its errors never reach the game.
local function foreign(fn,...)
 local depth,trust,args=inside,secure,{n=select("#",...),...}
 inside,secure=0,false
 local r={xpcall(function() return fn(unpack(args,1,args.n)) end,report)}
 inside,secure=depth,trust
 return unpack(r,2)
end
local function native(fn)
 return function(...)
  inside=inside+1
  local r={pcall(fn,...)}
  inside=inside-1
  if not r[1] then error(r[2],0) end
  return unpack(r,2)
 end
end
local order={BACKGROUND=1,LOW=2,MEDIUM=3,HIGH=4,DIALOG=5,FULLSCREEN=6,FULLSCREEN_DIALOG=7,TOOLTIP=8}
local function eff(f)
 local s=st[f]
 if f==UIParent then return mockScale end
 return s.scale*(s.parent and eff(s.parent) or mockScale)
end
local function side(v,low,high,a,b) if v==low then return a elseif v==high then return b end return (a+b)/2 end
local function parts(p) return p:find("LEFT") and "LEFT" or p:find("RIGHT") and "RIGHT" or "MID",p:find("TOP") and "TOP" or p:find("BOTTOM") and "BOTTOM" or "MID" end
-- Edges in screen units, or nothing for a frame that was never placed.
local function rect(f)
 if f==UIParent then return 0,screenW*mockScale,0,screenH*mockScale end
 local s=st[f];local k=eff(f)
 if #s.points==0 then return end
 local L,R,CX,T,B,CY
 for _,p in ipairs(s.points) do
  local l,r,b,t=rect(p[2] or s.parent or UIParent)
  if not l then return end
  local px,py=parts(p[1]);local rx,ry=parts(p[3])
  local x,y=side(rx,"LEFT","RIGHT",l,r)+p[4]*k,side(ry,"BOTTOM","TOP",b,t)+p[5]*k
  if px=="LEFT" then L=x elseif px=="RIGHT" then R=x else CX=x end
  if py=="TOP" then T=y elseif py=="BOTTOM" then B=y else CY=y end
 end
 local w,h=s.w*k,s.h*k
 if L and not R then R=L+w elseif R and not L then L=R-w elseif not L then L,R=CX-w/2,CX+w/2 end
 if T and not B then B=T-h elseif B and not T then T=B+h elseif not T then B,T=CY-h/2,CY+h/2 end
 return L,R,B,T
end
mockRect=function(f) local l,r,b,t=rect(f);if l then return l/mockScale,r/mockScale,b/mockScale,t/mockScale end end
function base:GetLeft() local l=rect(self);return l and l/eff(self) end
function base:GetRight() local _,r=rect(self);return r and r/eff(self) end
function base:GetBottom() local _,_,b=rect(self);return b and b/eff(self) end
function base:GetTop() local _,_,_,t=rect(self);return t and t/eff(self) end
function base:GetCenter() local l,r,b,t=rect(self);if l then return (l+r)/2/eff(self),(b+t)/2/eff(self) end end
function base:GetWidth() local l,r=rect(self);return l and (r-l)/eff(self) or st[self].w end
function base:GetHeight() local l,_,b,t=rect(self);return l and (t-b)/eff(self) or st[self].h end
function base:GetEffectiveScale() return eff(self) end
function base:GetScale() return st[self].scale end
function base:SetScale(n) assert(n>0,"Invalid scale");st[self].scale=n end
function base:SetSize(w,h) assert(type(w)=="number" and type(h)=="number" and w>0 and h>0,"Invalid widget dimensions");st[self].w,st[self].h=w,h end
function base:SetWidth(w) st[self].w=w end
function base:ClearAllPoints() st[self].points={} end
function base:SetPoint(point,rel,to,x,y)
 if type(rel)~="table" and rel~=nil and type(rel)~="number" then rel=_G[rel] end
 if type(rel)=="number" then rel,to,x,y=nil,nil,rel,to end
 local s=st[self]
 for i,p in ipairs(s.points) do if p[1]==point then table.remove(s.points,i);break end end
 local z=rel
 while z do assert(z~=self,"Cannot anchor to a region dependent on it");z=st[z] and st[z].parent end
 s.points[#s.points+1]={point,rel,to or point,x or 0,y or 0}
end
function base:GetPoint(i) local p=st[self].points[i or 1];if p then return p[1],p[2] or st[self].parent,p[3],p[4],p[5] end end
function base:GetNumPoints() return #st[self].points end
function base:SetAllPoints(f) st[self].points={{"TOPLEFT",f,"TOPLEFT",0,0},{"BOTTOMRIGHT",f,"BOTTOMRIGHT",0,0}} end
function base:GetParent() return st[self].parent end
function base:IsShown() return st[self].shown end
local function visible(f) while f do if not st[f].shown then return false end;f=st[f].parent end;return true end
function base:IsVisible() return visible(self) end
local function run(f,name,...)
 local s=st[f]
 local fn=f.scripts[name]
 if fn then if s.game then fn(f,...) else foreign(fn,f,...) end end
 for _,h in ipairs(s.hooks[name] or {}) do foreign(h,f,...) end
end
local function each(f,out) out[#out+1]=f;for _,c in ipairs(st[f].children) do if st[c].shown then each(c,out) end end;return out end
function base:Show()
 local s=st[self]
 if s.shown then return end
 s.shown=true;rawset(self,"shown",true)
 if visible(self) then for _,f in ipairs(each(self,{})) do run(f,"OnShow") end end
end
function base:Hide()
 local s=st[self]
 if not s.shown then return end
 local list=visible(self) and each(self,{}) or {}
 s.shown=false;rawset(self,"shown",false)
 for _,f in ipairs(list) do run(f,"OnHide") end
end
function base:SetShown(v) if v then self:Show() else self:Hide() end end
function base:SetScript(name,fn) self.scripts[name]=fn end
function base:GetScript(name) return self.scripts[name] end
function base:HookScript(name,fn) local h=st[self].hooks;h[name]=h[name] or {};table.insert(h[name],fn);return true end
local function strata(f) return st[f].strata or st[f].parent and strata(st[f].parent) or "MEDIUM" end
local function level(f)
 local s=st[f]
 local lift,p=s.lift or 0,s.parent
 local own=s.level or p and (p==UIParent and 1 or level(p)+1) or 0
 if s.level then while p do lift=lift+(st[p].lift or 0);p=st[p].parent end end
 return own+lift
end
function base:SetFrameStrata(v) assert(order[v],v);st[self].strata=v end
function base:GetFrameStrata() return strata(self) end
function base:SetFrameLevel(n) local s=st[self];local lift,p=0,s.parent;while p do lift=lift+(st[p].lift or 0);p=st[p].parent end;s.level=n-lift end
function base:GetFrameLevel() return level(self) end
function base:SetToplevel(v) st[self].top=v end
function base:Raise()
 local high=0
 for f,s in pairs(st) do if f~=self and strata(f)==strata(self) and not s.region then
  local p,own=f,false
  while p do if p==self then own=true end;p=st[p].parent end
  if not own then high=math.max(high,level(f)) end
 end end
 st[self].lift=0;st[self].lift=math.max(0,high+1-level(self))
end
function base:EnableMouse(v) st[self].mouse=v and true or false end
function base:EnableKeyboard(v) st[self].keyboard=v and true or false end
function base:RegisterForClicks(...) local t={};for i=1,select("#",...) do local v=select(i,...);if v then t[v]=true end end;st[self].clicks=t end
function base:RegisterForDrag(...) st[self].drag=(...)~=nil end
local function restricted(name) if mockCombat and inside==0 then blocked[#blocked+1]=name;return true end end
function base:SetPassThroughButtons(...) if not restricted("SetPassThroughButtons") then st[self].through={};for i=1,select("#",...) do st[self].through[select(i,...)]=true end end end
-- A frame that is only pointed at: every click goes to what is under it.
function base:SetMouseClickEnabled(v) st[self].through=v and {} or {LeftButton=true,RightButton=true} end
function base:SetPropagateKeyboardInput(v) if not restricted("SetPropagateKeyboardInput") then st[self].propagate=v end end
function base:GetPropagateKeyboardInput() return st[self].propagate or false end
function base:UnregisterAllEvents() self.events={} end
unknownEvents={}
function base:RegisterEvent(e) if unknownEvents[e] then error("Attempt to register unknown event \""..e.."\"") end;self.events[e]=true end
function base:StartMoving() st[self].moving=true end
function base:StopMovingOrSizing()
 if not st[self].moving then return end
 st[self].moving=nil
 local l,_,_,t=rect(self);local k=eff(self)
 st[self].points={{"TOPLEFT",nil,"TOPLEFT",(l+(mockDX or 0)*mockScale)/k,(t+(mockDY or 0)*mockScale-screenH*mockScale)/k}}
end
function base:SetTexture(v) st[self].file,st[self].solid=v,nil end
function base:SetColorTexture(r,g,b,a) st[self].file,st[self].solid=nil,{r,g,b,a or 1} end
function base:SetTexCoord(...) st[self].crop={...} end
function base:SetVertexColor(r,g,b,a) st[self].tint={r,g,b,a or 1} end
function base:SetFont(f,n) st[self].size=n end
function base:SetTextColor(r,g,b) st[self].color={r,g,b} end
function base:SetText(t) rawset(self,"text",t) end
local function region(parent,kind,layer,sub)
 local f=CreateFrame(kind,nil,parent)
 local s=st[f];s.region=kind;s.layer=layer or "ARTWORK";s.sub=sub or 0;s.mouse=nil
 return f
end
function base:CreateTexture(_,layer,_,sub) return region(self,"Texture",layer,sub) end
function base:CreateFontString(_,layer) return region(self,"FontString",layer) end
templates={InsecureKeyboardInputPropagatorTemplate=function(f) st[f].propagate=true end,GameTooltipTemplate=function() end}
-- Reads and children are free on a game frame. Everything else belongs to the game.
local open={}
for name in ("GetLeft GetRight GetTop GetBottom GetCenter GetWidth GetHeight GetEffectiveScale GetScale IsShown IsVisible GetFrameLevel GetFrameStrata GetParent HookScript"):gmatch("%S+") do open[name]=true end
function CreateFrame(kind,name,parent,template)
 assert(template==nil or templates[template],"Couldn't find inherited node \""..tostring(template).."\"")
 if kind=="GameTooltip" then return first(kind,name) end
 local f=first(kind,name)
 st[f]={parent=parent,children={},points={},w=0,h=0,scale=1,shown=true,hooks={},through={},mouse=kind=="Button",clicks={LeftButtonUp=true}}
 if parent then table.insert(st[parent].children,f) end
 if inside==0 then created=created+1 end
 if template then templates[template](f) end
 return f
end
UIParent=first("Frame","UIParent")
st[UIParent]={children={},points={},w=0,h=0,scale=1,shown=true,hooks={},through={}}
-- Only what is visible runs, as in the client.
function advance(elapsed)
 local running=false
 for _,f in ipairs(mockFrames) do
  if f.scripts.OnUpdate and st[f] and visible(f) then
   if st[f].parent~=DeltaSim.frame or not DeltaSim.frame then running=true end
   foreign(f.scripts.OnUpdate,f,elapsed or .017)
  end
 end
 if hovered or pointerX then point(pointerX,pointerY) end
 return running
end
function mockEvent(e,...)
 for _,f in ipairs(mockFrames) do if f.events[e] and f.scripts.OnEvent then foreign(f.scripts.OnEvent,f,e,...) end end
end

-- ---- mouse and keyboard
local function under(x,y,wants)
 local best
 for i,f in ipairs(mockFrames) do
  local s=st[f]
  if s and not s.region and wants(s) and visible(f) then
   local l,r,b,t=mockRect(f)
   if l and x>=l and x<=r and y>=b and y<=t then
    local key=order[strata(f)]*1e6+level(f)*100+i/1e6
    if not best or key>best[1] then best={key,f} end
   end
  end
 end
 return best and best[2]
end
function base:IsMouseOver() if not pointerX then return false end;local l,r,b,t=mockRect(self);return l and pointerX>=l and pointerX<=r and pointerY>=b and pointerY<=t end
function point(x,y)
 pointerX,pointerY=x,y
 local f=x and under(x,y,function(s) return s.mouse end)
 if f~=hovered then
  local old=hovered;hovered=f
  if old then run(old,"OnLeave") end
  if f then run(f,"OnEnter") end
 end
 return f
end
function tap(x,y,button)
 point(x,y);point(x,y)
 local f=under(x,y,function(s) return s.mouse and not s.through[button] end)
 if f then
  local p=f
  while p do if st[p].top then base.Raise(p) end;p=st[p].parent end
  if st[f].clicks[button.."Up"] then secure=st[f].game or false;run(f,"OnClick",button);secure=false end
 end
 return f
end
function pull(x,y)
 point(x,y);point(x,y)
 local f=under(x,y,function(s) return s.mouse end)
 if f and st[f].drag then secure=st[f].game or false;run(f,"OnDragStart","LeftButton");secure=false end
 return f
end
function middle(f) local l,r,b,t=mockRect(f);return (l+r)/2,(b+t)/2 end
local bindings={ESCAPE="TOGGLEGAMEMENU",C="TOGGLECHARACTER0",W="MOVEFORWARD"}
function GetBindingFromClick(k) return bindings[k] or "" end
heard={}
function key(k)
 local list={}
 for i,f in ipairs(mockFrames) do local s=st[f];if s and s.keyboard and visible(f) then list[#list+1]={order[strata(f)]*1e6+level(f)*100,f} end end
 table.sort(list,function(a,b) return a[1]>b[1] end)
 for _,e in ipairs(list) do
  run(e[2],"OnKeyDown",k)
  if not st[e[2]].propagate then return "addon" end
 end
 secure=true
 heard[#heard+1]=bindings[k] or k
 if k=="ESCAPE" then ToggleGameMenu() elseif k=="C" then ToggleCharacter("PaperDollFrame") end
 secure=false
 return "game"
end

-- ---- the panel manager and the character window of WoW Forever
local function guard(f,name)
 st[f].game=true
 setmetatable(f,{__index=function(_,k)
  local m=base[k]
  if m and inside==0 and not open[k] then error("the addon called "..k.." on "..tostring(name),2) end
  return m
 end,__newindex=function(t,k,v)
  if inside==0 then error("the addon wrote "..tostring(k).." on "..tostring(name),2) end
  rawset(t,k,v)
 end})
 return f
end
local function game(kind,name,parent,w,h)
 inside=inside+1
 local f=guard(CreateFrame(kind,name,parent),name)
 f:SetSize(w or 1,h or 1)
 inside=inside-1
 return f
end
inside=inside+1
registered=0
if not noRegistry then
 EventRegistry={lists={}}
 function EventRegistry:RegisterCallback(event,fn,owner)
  assert(type(event)=="string" and type(fn)=="function" and type(owner)=="table")
  if registryFails then error("registry closed") end
  self.lists[event]=self.lists[event] or {};self.lists[event][owner]=fn;registered=registered+1
  return owner
 end
 function EventRegistry:TriggerEvent(event,...) for owner,fn in pairs(self.lists[event] or {}) do foreign(fn,owner,...) end end
end
local panels={}
GetUIPanel=function(k) return panels[k] end
local function arrange()
 local c=panels.left
 if c then c:ClearAllPoints();c:SetPoint("TOPLEFT",UIParent,"TOPLEFT",16,math.min(-10,-116+math.max(0,140-(screenH-116-c:GetHeight()))));c:Raise() end
 local m=panels.center
 if m then m:ClearAllPoints();m:SetPoint("TOPLEFT",UIParent,"TOPLEFT",16+(c and c:GetWidth()+82 or 0)+32,-116);m:Raise() end
end
arrange=native(arrange);mockArrange=arrange
openings=0
ShowUIPanel=native(function(f)
 if f:IsShown() then return end
 if not secure and f==CharacterFrame then openings=openings+1 end
 if mockCombat and not secure then blocked[#blocked+1]="ShowUIPanel";return end
 if panelsClosed then return end
 if panels.left and panels.left~=f then
  -- No room for two: the first one closes, as the game does.
  if 16+panels.left:GetWidth()+82+32+f:GetWidth()>screenW-80 then local old=panels.left;panels.left=f;old:Hide() else panels.center=f end
 else panels.left=f end
 arrange();f:Show()
end)
HideUIPanel=native(function(f)
 if not f or not f:IsShown() then return end
 if mockCombat and not secure then blocked[#blocked+1]="HideUIPanel";return end
 for k,v in pairs(panels) do if v==f then panels[k]=nil end end
 f:Hide()
 if panels.center and not panels.left then panels.left,panels.center=panels.center,nil end
 arrange()
end)
UISpecialFrames=UISpecialFrames or {}
CloseAllWindows=native(function()
 local found
 for _,k in ipairs({"left","center"}) do if panels[k] then found=true;HideUIPanel(panels[k]) end end
 for _,n in ipairs(UISpecialFrames) do local f=_G[n];if f and f:IsShown() then found=true;f:Hide() end end
 return found
end)
menuShown=0
dialog,menu,casting,targeting=nil,nil,nil,nil
StaticPopup_IsAnyDialogShown=function() return dialog~=nil end
Menu={GetManager=function() return {GetOpenMenu=function() return menu end} end}
UnitCastingInfo=function() return casting end
UnitChannelInfo=function() end
SpellIsTargeting=function() return targeting or false end
InRepairMode=function() return hammer or false end
ToggleGameMenu=native(function()
 if dialog then dialog=nil elseif menu then menu=nil elseif casting then casting=nil elseif targeting then targeting=nil;mockEvent("CURRENT_SPELL_CAST_CHANGED",true)
 elseif not CloseAllWindows() then menuShown=menuShown+1 end
end)
local c=game("Frame","CharacterFrame",UIParent,338,424)
c:SetToplevel(true);c:EnableMouse(true)
st[c].shown=false
local function picture(on) local t={shown=on};function t:Show() self.shown=true end;function t:SetShown(v) self.shown=v and true or false end;return t end
function hooksecurefunc(t,name,fn)
 if type(t)=="string" then t,name,fn=_G,t,name end
 local old=t[name];inside=inside+1;t[name]=function(...) local r={old(...)};foreign(fn,...);return unpack(r) end;inside=inside-1
end
local function pane(name,w) local f=game("Frame","CharacterFrame"..name,c,w,1);c[name]=f;return f end
pane("LeftPaneHost",398):SetPoint("TOPLEFT",c,"TOPLEFT",0,-20);c.LeftPaneHost:SetPoint("BOTTOMLEFT",c,"BOTTOMLEFT",0,0)
pane("RightPaneHost",233):SetPoint("TOPLEFT",c.LeftPaneHost,"TOPRIGHT",0,0);c.RightPaneHost:SetPoint("BOTTOMLEFT",c.LeftPaneHost,"BOTTOMRIGHT",0,0)
c.CloseButton=game("Button","CharacterFrameCloseButton",c,24,24);c.CloseButton:SetPoint("TOPRIGHT",c,"TOPRIGHT",1,0);c.CloseButton:SetFrameLevel(510)
c.RightPaneToggleButton=game("Button","CharacterFrameRightPaneToggleButton",c,28,28);c.RightPaneToggleButton:SetPoint("TOPRIGHT",c.LeftPaneHost,"TOPRIGHT",-6,-6);c.RightPaneToggleButton:SetFrameLevel(510)
c.ModeTabs=game("Frame","CharacterFrameModeTabs",c,64,384);c.ModeTabs:SetPoint("TOPLEFT",c,"TOPRIGHT",0,-30)
c.ModeTabs.Tabs={}
for i=1,6 do
 local tab=game("Frame","CharacterFrameModeTab"..i,c.ModeTabs,64,62);tab:EnableMouse(true)
 tab.frameName=({"PaperDollFrame","ReputationFrame","SkillsFrame"})[i];tab.SelectedTexture=picture(i==1)
 c.ModeTabs.Tabs[i]=tab
end
c.RightPaneHost.StoneBg=picture(true)
c.SetPortraitToSpecIcon=native(function() emblem="spec" end)
c.UpdateTabLayout=native(function()
 local last
 for _,tab in ipairs(c.ModeTabs.Tabs) do
  tab:ClearAllPoints()
  if tab:IsShown() then
   if last then tab:SetPoint("TOPLEFT",last,"BOTTOMLEFT",0,-2) else tab:SetPoint("TOPLEFT",c.ModeTabs,"TOPLEFT",0,0) end
   last=tab
  end
 end
end)
c.UpdateTabLayout()
CHARACTERFRAME_SUBFRAMES={"PaperDollFrame","ReputationFrame","SkillsFrame"}
CHARACTER_FRAME_WIDTH,CHARACTER_FRAME_COLLAPSED_WIDTH=631,398
for _,name in ipairs(CHARACTERFRAME_SUBFRAMES) do
 local f=game("Frame",name,c);f:SetAllPoints(c);f:EnableMouse(true)
 if name~="PaperDollFrame" then st[f].shown=false end
end
local info=game("Frame","PaperDollLevelInfo",PaperDollFrame,220,20);info:SetPoint("CENTER",c.LeftPaneHost,"TOP",0,-20);info:SetFrameStrata("HIGH");info:SetFrameLevel(520)
-- The buttons that turn the model, shown at each opening: five of 32 units, one over the other by 6, and nothing in the first 4 of each edge.
local turn=game("Frame","PaperDollModelControls",PaperDollFrame,136,32);turn:SetPoint("TOP",c.LeftPaneHost,"TOP",0,-40)
local items=game("Frame","PaperDollItemsFrame",PaperDollFrame);items:SetAllPoints(PaperDollFrame);items:SetFrameLevel(100)
local set=game("Frame","GearManagerPopupFrame",PaperDollFrame,525,495);set:SetPoint("TOPLEFT",PaperDollFrame,"TOPRIGHT",0,5);set:SetFrameLevel(50);set:EnableMouse(true);st[set].shown=false
local ids={Head=1,Neck=2,Shoulder=3,Shirt=4,Chest=5,Waist=6,Legs=7,Feet=8,Wrist=9,Hands=10,Finger0=11,Finger1=12,Trinket0=13,Trinket1=14,Back=15,MainHand=16,SecondaryHand=17,Ranged=18,Tabard=19}
used,linked,flyouts,cursor={}, {}, {}, nil
function GetCursorInfo() if cursor then return "item",cursor end end
function CursorHasItem() return cursor~=nil end
local held={}
function IsModifierKeyDown() return next(held)~=nil end
function IsShiftKeyDown() return held.LSHIFT or false end
function IsModifiedClick(what) if what=="SHOWITEMFLYOUT" then return held.LALT or false end;return next(held)~=nil end
function hold(k,down) held[k]=down or nil;mockEvent("MODIFIER_STATE_CHANGED",k,down and 1 or 0) end
function HandleModifiedItemClick(link) if held.LSHIFT or held.LCTRL then linked[#linked+1]=link;return true end end
function take(id) cursor=id;mockEvent("CURSOR_CHANGED",id==nil,id and 1 or 0,0,0) end
smithed={}
local function click(self,button)
 local id=self.id
 if IsModifiedClick() then HandleModifiedItemClick(GetInventoryItemLink("player",id));return end
 if button=="RightButton" then used[#used+1]=id;return end
 if targeting then smithed[#smithed+1]="poison "..id;targeting=nil;mockEvent("CURRENT_SPELL_CAST_CHANGED",false)
 elseif hammer then smithed[#smithed+1]="repair "..id
 elseif cursor then take(nil)
 else take(GetInventoryItemID("player",id) or 0) end
end
local function slotFrame(name)
 local f=game("Button","Character"..name.."Slot",items,37,37)
 f.id=ids[name];f:RegisterForClicks("LeftButtonUp","RightButtonUp");f:RegisterForDrag("LeftButton")
 function f:GetID() return self.id end
 f:SetScript("OnClick",native(click));f:SetScript("OnDragStart",native(function(self) click(self,"LeftButton") end))
 f:SetScript("OnEnter",native(function(self) gameTip=self.id;if held.LALT then flyouts[#flyouts+1]=self.id end end))
 f:SetScript("OnLeave",native(function() gameTip=nil end))
 local arrow=game("Button",nil,f,16,32);f.popoutButton=arrow
 arrow:SetScript("OnClick",native(function() flyouts[#flyouts+1]="arrow "..f.id end));st[arrow].shown=false
 return f
end
local function column(names,point,x)
 local last
 for _,name in ipairs(names) do
  local f=slotFrame(name)
  if last then f:SetPoint("TOPLEFT",last,"BOTTOMLEFT",0,-6) else f:SetPoint(point,c.LeftPaneHost,point,x,-60) end
  if x>0 then f.popoutButton:SetPoint("LEFT",f,"RIGHT",5,0) else f.popoutButton:SetPoint("RIGHT",f,"LEFT",-5,0) end
  last=f
 end
end
column({"Head","Neck","Shoulder","Back","Chest","Shirt","Tabard","Wrist"},"TOPLEFT",24)
column({"Hands","Waist","Legs","Feet","Finger0","Finger1","Trinket0","Trinket1"},"TOPRIGHT",-20)
local last
for _,name in ipairs({"MainHand","SecondaryHand","Ranged"}) do
 local f=slotFrame(name)
 if last then f:SetPoint("TOPLEFT",last,"TOPRIGHT",6,0) else f:SetPoint("BOTTOM",c.LeftPaneHost,"BOTTOM",-60,30) end
 f.popoutButton:SetPoint("BOTTOM",f,"TOP",0,5);last=f
end
-- The stone, the emblem and the lit tab are those of the page that ToggleCharacter named.
c.RefreshDisplay=native(function()
 c:SetSize(c.rightPaneCollapsed and 398 or 631,484)
 local on=c.activeSubframe=="PaperDollFrame"
 c.RightPaneHost.StoneBg:SetShown(on);emblem=on and "spec" or "face"
 for _,tab in ipairs(c.ModeTabs.Tabs) do tab.SelectedTexture:SetShown(tab.frameName~=nil and tab.frameName==c.activeSubframe) end
end)
c.ToggleRightPane=native(function() c.rightPaneCollapsed=not c.rightPaneCollapsed;c.RightPaneHost:SetShown(not c.rightPaneCollapsed);c.RefreshDisplay();arrange() end)
-- What an addon makes the game write keeps its mark. The game that reads it is not trusted any more, and the health of the
-- player is hidden from such a caller (UnitHealth, SecretReturns): an error in CharacterFrame.lua, OnShow.
c.ShowSubFrame=native(function(tab) c.activeSubframe=tab;if not secure then blocked[#blocked+1]="a mark on CharacterFrame.activeSubframe" end;for _,n in ipairs(CHARACTERFRAME_SUBFRAMES) do _G[n]:SetShown(n==tab) end end)
c:SetScript("OnShow",native(function() c.RefreshDisplay();if EventRegistry then EventRegistry:TriggerEvent("CharacterFrame.Show") end end))
c:SetScript("OnHide",native(function() if EventRegistry then EventRegistry:TriggerEvent("CharacterFrame.Hide") end end))
c.CloseButton:SetScript("OnClick",native(function() HideUIPanel(c) end))
c.RightPaneToggleButton:SetScript("OnClick",native(function() c.ToggleRightPane() end))
ToggleCharacter=native(function(tab,onlyShow)
 local sub=_G[tab]
 if c:IsShown() then
  if sub:IsShown() then if not onlyShow then HideUIPanel(c) end else c.ShowSubFrame(tab) end
 else c.ShowSubFrame(tab);ShowUIPanel(c) end
 c.RefreshDisplay()
end)
inside=inside-1
theirs=#st[c].children
-- The quest window of the game, on the left like the character window.
QuestFrame=game("Frame","QuestFrame",UIParent,338,496);st[QuestFrame].shown=false
function quest(on) secure=true;if on then ShowUIPanel(QuestFrame) else HideUIPanel(QuestFrame) end;secure=false end
function stats(on) inside=inside+1;if (not c.rightPaneCollapsed)~=on then c.ToggleRightPane() end;inside=inside-1 end
function move(x,y) inside=inside+1;c:ClearAllPoints();c:SetPoint("TOPLEFT",UIParent,"TOPLEFT",x,-y);inside=inside-1 end
function tabs(on) inside=inside+1;c.ModeTabs:SetShown(on);inside=inside-1 end
function pets(on) inside=inside+1;items:SetShown(not on);info:SetShown(not on);inside=inside-1 end
function sets(on) inside=inside+1;GearManagerPopupFrame:SetShown(on);inside=inside-1 end
-- An action bar on the right of the screen, in the same strata as the windows.
MultiBarRight=game("Frame","MultiBarRight",UIParent,40,420);inside=inside+1;MultiBarRight:SetPoint("RIGHT",UIParent,"RIGHT",-40,0);MultiBarRight:SetFrameLevel(30);MultiBarRight:EnableMouse(true);inside=inside-1
function player(tab) secure=true;ToggleCharacter(tab or "PaperDollFrame");secure=false end
function clean() assert(#mockErrors==0,table.concat(mockErrors,"\n"));assert(#blocked==0,table.concat(blocked," ")) end
'''
# What a tooltip of the client answers. Loaded after the addon, whose modules only keep the name.
TIPS=r'''
local function tip()
 local t={}
 function t:SetOwner(b) self.owner=b;self.slot,self.item,self.lines=nil,nil,{} end
 function t:IsOwned(b) return self.owner==b end
 function t:GetOwner() return self.owner end
 function t:SetScale() end
 function t:ClearAllPoints() end
 function t:SetPoint() end
 function t:GetWidth() return 280 end
 function t:GetHeight() return 300 end
 function t:ClearLines() self.lines={} end
 function t:SetHyperlink(link) self.item=link;self.lines={link} end
 function t:SetItemByID(id) self.item=id;self.lines={id} end
 function t:SetInventoryItem(_,slot) if GetInventoryItemID("player",slot) then self.slot=slot;self.lines={"worn "..slot} end end
 function t:NumLines() return #self.lines end
 function t:AddLine(s) self.lines[#self.lines+1]=s end
 function t:SetText(s) self.lines={s} end
 function t:Show() self.shown=true end
 function t:Hide() self.shown=false end
 function t:body() return self.shown and (table.concat(self.lines,"\n"):gsub("\194\160"," ")) or "" end
 return t
end
GameTooltip=tip()
-- The words of the tooltip that DeltaSim opens.
function told() assert(GameTooltip:body()=="","that of the game stays free");return DeltaSimPreviewTooltip and DeltaSimPreviewTooltip:body() or "" end
local create=CreateFrame
function CreateFrame(kind,name,...)
 if kind=="GameTooltip" then _G[name]=tip();return _G[name] end
 return create(kind,name,...)
end
'''
LOGIN=r'''
S=DeltaSim
mockBags[0]={}
worn={}
for slot,id in pairs(DeltaSimPresets[3].gear) do worn[slot]=id end
GetInventoryItemID=function(_,s) return worn[s] end
GetInventoryItemLink=function(_,s) return worn[s] and mockItem(worn[s]) or nil end
mockEvent("ADDON_LOADED","DeltaSim")
-- No comparison and no search of its own in the background: every wait of these tests is for the window.
-- The words of the guided tour stand over the character: tests/essential.py has them.
do local d=DeltaSimDB;d.tour=nil;d.talentString=DeltaSimPresets[3].code;d.lootAuto=false;d.goalsAuto=false;d.duration=15;d.durationVariation=0;d.iterations=10 end
mockEvent("PLAYER_ENTERING_WORLD")
function settle() for i=1,4000 do if not advance() and not S.busy then break end end;for i=1,8 do advance(.05) end end
function dsim(arg) SlashCmdList.DELTASIM(arg or "");settle() end
settle()
-- The size and the signs of the test, whatever the pages of the addon ask for. page() and given=nil leave them theirs.
do
 local layout,extent=S.layout,S.extent
 function page(w,h) S.extent=function() if w then return w,h end return extent() end end
 S.layout=function(...) local out=layout(...);if given~=nil then S.dockSlots=given or nil end;return out end
end
-- Every slot, and what its click must do.
clicks={}
function signs(change)
 local t={}
 for _,slot in ipairs(DeltaSimProfiles.slots) do
  t[slot]={id=worn[slot],fn=function(button) clicks[#clicks+1]={slot,button} end}
 end
 if change then change(t) end
 given=t;S.Draw()
 return t
end
-- Our button over a slot is the child of that slot that the addon made.
function sign(slot)
 local names={"Head","Neck","Shoulder",0,"Chest","Waist","Legs","Feet","Wrist","Hands","Finger0","Finger1","Trinket0","Trinket1","Back","MainHand","SecondaryHand","Ranged"}
 local f=_G["Character"..names[slot].."Slot"]
 for _,c in ipairs(mockState[f].children) do if c.deltaSimButton then return c,f end end
 return nil,f
end
function visibleSigns() local n=0;for _,slot in ipairs(DeltaSimProfiles.slots) do local b=sign(slot);if b and b:IsVisible() then n=n+1 end end;return n end
function badge() for _,c in ipairs(mockState[CharacterFrame].children) do if c.deltaSimButton then return c end end end
-- What the worn equipment is worth, under the line of the game that gives the level.
function tag() for _,c in ipairs(PaperDollLevelInfo and mockState[PaperDollLevelInfo].children or {}) do if c.deltaSimButton then return c end end end
-- The GearScore, on the page of the equipment (tests/gearscore.py).
function corner() for _,c in ipairs(PaperDollItemsFrame and mockState[PaperDollItemsFrame].children or {}) do if c.deltaSimButton then return c end end end
function apart(a,b) local l,r,d,t=mockRect(a);local x,y,z,w=mockRect(b);return r<=x+1e-6 or y<=l+1e-6 or t<=z+1e-6 or w<=d+1e-6 end
-- Inside the screen, and never over the character window, its tabs or our button.
function placed(what)
 local l,r,b,t=mockRect(S.frame)
 assert(l>=-1e-6 and r<=screenW+1e-6 and b>=-1e-6 and t<=screenH+1e-6,string.format("%s: outside the screen %.1f %.1f %.1f %.1f",what,l,r,b,t))
 assert(apart(S.frame,CharacterFrame),what..": over the character window")
 if CharacterFrame.ModeTabs:IsShown() then assert(apart(S.frame,CharacterFrame.ModeTabs),what..": over the side tabs") end
 if badge() then assert(apart(S.frame,badge()),what..": over our button") end
end
function free(what)
 assert(S.frame:IsVisible() and not S.dock.active(),what..": still hanging")
 local p,rel=S.frame:GetPoint(1)
 assert(rel==UIParent and S.frame:GetNumPoints()==1 and S.frame:GetFrameStrata()=="DIALOG",what..": not a free window")
 assert(math.abs(S.frame:GetScale()-math.min(S.ownScale(),(screenW-14)/(S.extent()),(screenH-14)/select(2,S.extent())))<1e-6,what..": scale")
 assert(not S.lastDrawError,S.lastDrawError)
 -- And the player can move it.
 mockDX,mockDY=30,-20
 S.frame.scripts.OnDragStart(S.frame);S.frame.scripts.OnDragStop(S.frame)
 local l=mockRect(S.frame);assert(select(2,S.frame:GetPoint(1))==UIParent and l,what..": cannot be moved")
end
'''

def client(size=(1920,1080),token="ROGUE",saved=None,before="",level=60):
    """A client whose player is at the login screen, then in the world. `before` prepares the client itself."""
    vm=LuaRuntime(unpack_returned_tuples=True)
    g=vm.globals()
    vm.execute(ui.read("tests/mock.lua"),name="mock")
    g.token,g.mockSavedAsIs,g.mockLevel=token,True,level
    vm.execute('function UnitClass()return "Localized",token end function UnitLevel()return mockLevel end')
    g.screenW,g.screenH=size
    vm.execute(before)
    vm.execute(CLIENT,name="client")
    for f in ui.read("DeltaSim/DeltaSim.toc").splitlines():
        if not f.endswith(".lua"):continue
        if f=="Dock.lua":vm.execute("beforeDock={#mockFrames,created}")
        vm.execute(ui.read("DeltaSim/"+f),name=f)
        if f=="Dock.lua":vm.execute("afterDock={#mockFrames,created}")
    for f in ("tests/loot_mock.lua","tests/auto_mock.lua"):vm.execute(ui.read(f),name=f)
    vm.execute(display.HELPERS+TIPS,name="helpers")
    if saved:g.DeltaSimDB=vm.execute("return "+saved)
    vm.execute(LOGIN,name="login")
    return vm

def run(vm,code):
    try:vm.execute(code+"\nclean()",name="dock")
    except Exception as e:raise AssertionError(str(e)+"\nDuring the test: "+str(vm.eval('table.concat(mockErrors,"\\n").." "..table.concat(blocked," ")'))) from None

def login():
    """Nothing but two requests to be told, until the player opens something."""
    vm=client()
    run(vm,'''
assert(afterDock[1]==beforeDock[1] and afterDock[2]==beforeDock[2],"a frame was created while loading")
assert(registered==2 and not S.dock.active() and not S.frame)
assert(#mockState[CharacterFrame].children==theirs and not CharacterFrame:IsShown() and not next(mockState[CharacterFrame].hooks))
for _,f in ipairs(mockFrames) do
 if f.events.CURSOR_CHANGED or f.events.CURRENT_SPELL_CAST_CHANGED then error("an event of the slots is listened to") end
end
for _,slot in ipairs(DeltaSimProfiles.slots) do assert(not sign(slot)) end
-- The player opens the character window: our button is there, in the column of the tabs, on nothing of the game.
player()
local b=assert(badge(),"no button on the character window")
assert(b:IsVisible() and not S.frame and not S.dock.active() and visibleSigns()==0)
local function clear(f,what) assert(apart(b,f),"our button covers "..what) end
for i,tab in ipairs(CharacterFrame.ModeTabs.Tabs) do clear(tab,"tab "..i) end
clear(CharacterFrame.CloseButton,"the cross");clear(CharacterFrame.RightPaneToggleButton,"the arrow");clear(CharacterFrame,"the window")
local l,r,d,t=mockRect(b);local tl,tr=mockRect(CharacterFrame.ModeTabs);local _,_,cd=mockRect(CharacterFrame)
assert(l>=tl and r<=tr and d>=cd,"outside the column")
-- Fewer tabs: it follows the last one.
inside=1;CharacterFrame.ModeTabs.Tabs[6]:Hide();CharacterFrame.UpdateTabLayout();inside=0
player();player()
local _,_,low=mockRect(CharacterFrame.ModeTabs.Tabs[5]);local _,_,_,top=mockRect(b)
assert(math.abs(low-6-top)<1e-6)
-- It says its name and what it opens, opens DeltaSim, and closes it.
local x,y=middle(b)
point(x,y);assert(told():gsub("\\194\\160"," ")==("DeltaSim\\n"..S.text("dock.what")):gsub("\\194\\160"," "),told());point(5,5);assert(told()=="")
tap(x,y,"LeftButton");settle();assert(S.frame:IsVisible() and S.dock.active() and CharacterFrame:IsShown());placed("from the button")
x,y=middle(b)
tap(x,y,"LeftButton");assert(not S.frame:IsShown() and CharacterFrame:IsShown())
''')
    vm=client(token="MONK")
    run(vm,'player();assert(not badge() and CharacterFrame:IsShown());dsim();assert(not S.frame)')
    print("Login: no frame, no event, no hook. Button at the first opening, clear of the game's controls OK")

GEOMETRY='''
-- Before its first opening the character window has neither its place nor its real width.
dsim();assert(S.dock.active() or openings==0,"the character window opened for nothing the first time")
S.frame:Hide();if CharacterFrame:IsShown() then player() end
local tried,hung=0,0
for _,whole in ipairs({1,.64,.71}) do
 mockScale=whole
 for _,wide in ipairs({true,false}) do
  for _,side in ipairs({true,false}) do
   for _,scale in ipairs({1,.8,1.1}) do
    for _,size in ipairs({{},{1128,768},{985,830},{760,640}}) do
     DeltaSimDB.windowScale=scale;page(size[1],size[2])
     tabs(side);stats(wide)
     local what=string.format("%dx%d x%s %s %s scale %s page %s",screenW,screenH,whole,wide and "open" or "folded",side and "tabs" or "no tabs",scale,size[1] or "now")
     local before=openings
     S.open();settle();tried=tried+1
     local w,h=S.extent()
     -- The room there is, computed apart from the addon: 16 from the left, 64 of tabs or 49 for our button.
     local right=16+(wide and 631 or 398)+(side and 64 or badge() and 49 or 0)
     local most=math.min(scale,(screenW-8-right-4)/w,(screenH-16)/h)
     if most>=.62 then
      assert(S.dock.active(),what..": should hang at "..most)
      assert(math.abs(S.frame:GetScale()-most)<1e-6,what..": "..S.frame:GetScale().." instead of "..most)
      assert(CharacterFrame:IsShown() and S.frame:GetFrameStrata()=="MEDIUM")
      placed(what);hung=hung+1
      -- Level with the character window when the screen is high enough.
      local _,_,_,top=mockRect(S.frame);local _,_,_,theirs=mockRect(CharacterFrame)
      theirs=theirs+(S.view and S.view.blank or 0)*most
      assert(math.abs(top-theirs)<1e-6 or theirs-h*most<8,what..": tops")
     else
      assert(not S.dock.active() and not CharacterFrame:IsShown() and openings==before,what..": the character window opened for nothing")
      free(what)
     end
     S.frame:Hide();if CharacterFrame:IsShown() then player() end
    end
   end
  end
 end
end
mockScale=1;DeltaSimDB.windowScale=nil
return tried,hung
'''
def geometry(w,h):
    vm=client((w,h))
    tried,hung=vm.execute(GEOMETRY.replace("return tried,hung","clean() return tried,hung"),name="geometry")
    print("%4d x %4d: %d of %d arrangements hang, all inside the screen and clear of the character window OK"%(w,h,hung,tried))

def moving():
    """The character window folds, moves, loses its tabs or changes scale under our window."""
    vm=client((1707,960))
    run(vm,'''
page(1128,768);dsim();assert(S.dock.active());placed("start")
-- What the page leaves empty over its stone goes higher than the character window: the stone is level with it.
local view=S.view or {}
local was=view.blank
S.view=view;view.blank=12;S.Draw();placed("margin")
do local _,_,_,t=mockRect(S.frame);local _,_,_,u=mockRect(CharacterFrame);assert(math.abs(t-12*S.frame:GetScale()-u)<1e-6,"the stone is not level") end
move(16,4);advance(.2);assert(S.dock.active());placed("against the top of the screen");move(16,116);advance(.2)
view.blank=was;S.Draw()
local s=S.frame:GetScale()
stats(false);advance(.2);assert(S.dock.active() and S.frame:GetScale()>s);placed("folded")
local l=mockRect(S.frame)
tabs(false);advance(.2);placed("without tabs");assert(mockRect(S.frame)<l)
tabs(true);advance(.2);placed("tabs back");assert(math.abs(mockRect(S.frame)-l)<1e-6)
mockScale=.8;advance(.2);placed("another scale")
mockScale=1;screenW,screenH=1365,768;mockArrange();advance(.2);assert(S.dock.active());placed("smaller screen")
screenW,screenH=1707,960;mockArrange();advance(.2);placed("bigger screen")
-- Another addon carries it away. Ours follows, and changes side when there is more room there.
for _,x in ipairs({40,120,200}) do move(x,60);advance(.2);if S.dock.active() then placed("moved to "..x);assert(mockRect(S.frame)>x) end end
move(1707-398-64-8,90);advance(.2);assert(S.dock.active());placed("on the right of the screen")
local _,r=mockRect(S.frame);local cl=mockRect(CharacterFrame)
assert(r<=cl-13,"the bronze of its left side is covered")
-- In the middle, no side is large enough: a free window, that hangs again as soon as it can.
move(650,90);advance(.2)
assert(not S.dock.active() and CharacterFrame:IsShown() and S.frame:IsShown() and S.frame:GetFrameStrata()=="DIALOG")
assert(math.abs(S.frame:GetScale()-math.min(1,(screenH-14)/select(2,S.extent())))<1e-6 and select(2,S.frame:GetPoint(1))==UIParent)
for i=1,5 do advance(.2) end;assert(not S.dock.active())
move(16,116);advance(.2);assert(S.dock.active());placed("room again")
-- Even when it comes back at once to the very same place.
move(650,90);advance(.2);assert(not S.dock.active());move(16,116);advance(.2);assert(S.dock.active())
-- Not when the player has put the free window somewhere.
move(650,90);advance(.2);free("lost");move(16,116);advance(.2);assert(not S.dock.active())
local x,y=mockRect(S.frame);S.frame:Hide();S.open();settle();assert(S.dock.active());placed("asked again")
-- It finds the place the player gave it when it hangs no more.
DeltaSimDB.docked=false;S.Draw();assert(not S.dock.active());local p,rel,to,a,b=S.frame:GetPoint(1);assert(p=="TOPLEFT" and rel==UIParent)
-- While it hangs, the window does not move.
DeltaSimDB.docked=nil;S.Draw();assert(S.dock.active())
S.frame.scripts.OnDragStart(S.frame);assert(not mockState[S.frame].moving)
-- The gear set window of the game opens where ours hangs: it comes in front of it.
sets(true);tap(100,screenH-300,"LeftButton");local f=tap(700,screenH-300,"LeftButton");assert(f==GearManagerPopupFrame,"covered by ours")
-- And ours comes back in front when it is clicked, as it is above the action bars from the start.
local l,r,b,t=mockRect(S.frame);local _,edge=mockRect(GearManagerPopupFrame)
assert(l<edge and r>edge+20,"nothing to compare");tap(edge+10,t-3,"LeftButton");f=tap(l+3,t-3,"LeftButton");assert(f==S.frame,"behind a window it was clicked in front of")
sets(false)
''')
    run(client((1707,960)),'''
page(1128,768);dsim();local x,y=middle(MultiBarRight);local l,r=mockRect(S.frame);assert(x<r and x>l)
local f=tap(x,y,"LeftButton");while f and f~=S.frame do f=f:GetParent() end;assert(f==S.frame,"behind the action bars")
''')
    # Another addon puts the character window back where the player left it, in the middle: no room after all.
    vm=client((1707,960))
    run(vm,'''
local show=CharacterFrame.scripts.OnShow
CharacterFrame.scripts.OnShow=function(...) show(...);if keepsPlace then move(650,90) end end
keepsPlace=true
page(1128,768);dsim();assert(openings==1 and not CharacterFrame:IsShown());free("moved at its opening")
-- Known from then on: it is not opened again for nothing, unless its usual place would do.
keepsPlace=false;S.frame:Hide();dsim();assert(S.dock.active());placed("usual place")
''')
    print("Folding, tabs, scale, screen, another addon, both sides, lost and found room OK")

CASES={
 "no character window":"CharacterFrame=nil","no equipment page":"PaperDollFrame=nil","no function to open it":"ShowUIPanel=nil","no function to close it":"HideUIPanel=nil",
 "one slot missing":"CharacterRangedSlot=nil","another slot missing":"CharacterHeadSlot=nil",
 "it never opens":"panelsClosed=true","opening fails":"ShowUIPanel=function() error('refused') end",
 "no place read":"inside=1;function CharacterFrame:GetLeft() end;inside=0","place fails":"inside=1;function CharacterFrame:GetTop() error('secret') end;inside=0",
 "scale fails":"inside=1;function CharacterFrame:GetEffectiveScale() error('secret') end;inside=0",
 "size fails":"local own=S.extent;S.extent=function() if S.dock.active() then error('size') end return own() end",
 "strata fails":"inside=1;function CharacterFrame:GetFrameStrata() error('strata') end;inside=0",
 "no frame for the events":"fail='Frame'","no signs":"fail='Button'",
 "a sign left half built":"local b=getmetatable(CreateFrame('Frame')).__index;local set=b.SetFont;function b:SetFont(...) if mockState[self].parent.deltaSimButton then error('font') end;return set(self,...) end",
}
SOFT={
 "no levels":"local make=CreateFrame;function CreateFrame(...) local f=make(...);if inside==0 then rawset(f,'Raise',false);rawset(f,'SetToplevel',false) end;return f end",
 "unknown events":"for _,e in ipairs({'CURSOR_CHANGED','CURRENT_SPELL_CAST_CHANGED','MODIFIER_STATE_CHANGED','PLAYER_REGEN_DISABLED'}) do unknownEvents[e]=true end",
 "events refused beforehand":"C_EventUtils={IsEventValid=function(e) return e~='CURRENT_SPELL_CAST_CHANGED' end};unknownEvents.CURRENT_SPELL_CAST_CHANGED=true",
 "no keyboard template":"templates.InsecureKeyboardInputPropagatorTemplate=nil",
 "keyboard cannot be shared":"templates.InsecureKeyboardInputPropagatorTemplate=function() end;local b=getmetatable(CreateFrame('Frame')).__index;function b:SetPropagateKeyboardInput() end",
 "no right button":"local b=getmetatable(CreateFrame('Frame')).__index;b.SetPassThroughButtons=nil",
 "right button refused":"local b=getmetatable(CreateFrame('Frame')).__index;function b:SetPassThroughButtons() error('refused') end",
 "no cursor functions":"GetCursorInfo=nil;CursorHasItem=nil;SpellIsTargeting=nil;InRepairMode=nil;IsModifierKeyDown=nil;GetUIPanel=nil;GetBindingFromClick=nil",
}
def ways_out():
    """Each missing frame and each error leaves a normal window, without a message to the player."""
    for name,code in CASES.items():
        vm=client()
        run(vm,'''
local create=CreateFrame
function CreateFrame(kind,id,parent,...)
 if fail=="Button" and parent and mockState[parent] and mockState[parent].game then error("no button") end
 if fail=="Frame" and kind=="Frame" and not parent and S.frame then error("no frame") end
 return create(kind,id,parent,...)
end
'''+code+'''
given={};for _,slot in ipairs(DeltaSimProfiles.slots) do given[slot]={id=worn[slot],fn=function() end} end
dsim()
free("%s")
S.frame:Hide();dsim();assert(S.frame:IsVisible() and not S.dock.active());S.Draw();for i=1,20 do advance(.05) end
assert(S.frame:IsVisible() and not S.lastDrawError)
-- Nothing of ours is left over the slots: the game answers there.
if CharacterFrame and CharacterFrame:IsShown() and CharacterHeadSlot and CharacterRangedSlot then
 assert(visibleSigns()==0);local _,f=sign(5);local x,y=middle(f);tap(x,y,"RightButton");assert(used[1]==5,"our button is still over the slot")
end
for _,line in ipairs(printed) do assert(not line:find("|cffff948b",1,true),line) end
'''%name)
    for name,code in SOFT.items():
        vm=client()
        run(vm,code+'''
dsim();assert(S.dock.active(),"%s");placed("%s");signs();assert(visibleSigns()==17)
local b,f=sign(16);local x,y=middle(f)
tap(x,y,"LeftButton");assert(#clicks==1 and clicks[1][1]==16)
assert(key("W")=="game","a key is held back")
'''%(name,name))
        if name in ("no keyboard template","keyboard cannot be shared"):
            run(vm,'assert(key("ESCAPE")=="game" and not S.frame:IsShown() and not CharacterFrame:IsShown())')
        if "right button" in name:
            run(vm,'local b,f=sign(13);local x,y=middle(f);tap(x,y,"RightButton");assert(clicks[2][1]==13 and clicks[2][2]=="RightButton")')
    # An error while waiting for more room is met once, not ten times a second.
    vm=client((1707,960))
    run(vm,'''
page(1128,768);dsim();move(650,90);advance(.2);assert(not S.dock.active() and S.frame:IsShown())
local n=0
inside=1;function PaperDollFrame:IsVisible() n=n+1;error("secret") end;inside=0
for i=1,10 do advance(.2) end;assert(n==1 and S.frame:IsShown() and S.dockError,n)
''')
    # Our button on the character window fails: it is not there, and that is all.
    vm=client()
    run(vm,'''
local b=getmetatable(CreateFrame("Frame")).__index;local make=b.CreateTexture
function b:CreateTexture(name,layer,...) if layer=="ARTWORK" and self.deltaSimButton and mockState[self].parent==CharacterFrame then error("art") end;return make(self,name,layer,...) end
player();assert(not badge() or not badge():IsVisible());local n=#mockState[CharacterFrame].children
player();player();assert(#mockState[CharacterFrame].children==n,"one more at each opening");dsim();assert(S.dock.active());placed("without the button")
''')
    for before in ("noRegistry=true","registryFails=true"):
        vm=client(before=before)
        run(vm,'''
player();assert(not badge());player()
dsim();assert(S.dock.active() and badge());placed("hooks")
player();assert(not CharacterFrame:IsShown() and not S.frame:IsShown() and not S.dock.active())
dsim();assert(S.dock.active());assert(#mockState[CharacterFrame].hooks.OnHide==1)
''')
    print(len(CASES),"missing frames and errors give a free window,",len(SOFT)+2,"missing functions only cost what they gave OK")

def closing():
    vm=client()
    run(vm,'''
local function open() if not S.frame or not S.frame:IsShown() then dsim() end;assert(S.dock.active() and CharacterFrame:IsShown());signs();assert(visibleSigns()==17) end
-- Closing theirs closes ours: the key, then the cross.
open();player();assert(not S.frame:IsShown() and not S.dock.active())
open();local x,y=middle(CharacterFrame.CloseButton);tap(x,y,"LeftButton")
assert(not CharacterFrame:IsShown() and not S.frame:IsShown() and not S.dock.active())
-- Closing ours leaves theirs, without our signs.
open();S.frame:Hide();assert(CharacterFrame:IsShown() and visibleSigns()==0 and not S.dock.active() and S.frame:GetFrameStrata()=="DIALOG")
-- Escape closes ours first, then theirs, then calls the menu of the game.
open();assert(key("ESCAPE")=="addon" and not S.frame:IsShown() and CharacterFrame:IsShown() and visibleSigns()==0)
assert(key("ESCAPE")=="game" and not CharacterFrame:IsShown() and menuShown==0)
assert(key("ESCAPE")=="game" and menuShown==1)
-- A dialog, a menu, a cast or a poison waiting for its weapon keep their Escape.
for _,name in ipairs({"dialog","menu","casting","targeting"}) do
 open();_G[name]="something"
 assert(key("ESCAPE")=="game" and _G[name]==nil and S.frame:IsShown() and S.dock.active(),name)
 assert(key("ESCAPE")=="addon" and not S.frame:IsShown() and CharacterFrame:IsShown(),name)
end
-- Every other key reaches the game, before, during and after.
open();heard={}
for _,k in ipairs({"W","1","ENTER"}) do assert(key(k)=="game",k) end
assert(#heard==3 and S.dock.active());assert(key("C")=="game" and not CharacterFrame:IsShown() and not S.frame:IsShown())
-- A free window keeps the Escape of the game.
DeltaSimDB.docked=false;dsim();assert(not S.dock.active() and S.frame:IsShown());assert(key("W")=="game")
player();assert(key("ESCAPE")=="game" and not S.frame:IsShown() and not CharacterFrame:IsShown());DeltaSimDB.docked=nil
-- Alt+Z hides everything: the character window did not close.
open();UIParent:Hide();assert(CharacterFrame:IsShown() and S.frame:IsShown());UIParent:Show();settle();assert(S.dock.active() and S.frame:IsVisible());placed("back from Alt+Z")
CloseAllWindows();assert(not S.frame:IsShown() and not S.dock.active())
open();UIParent:Hide();CloseAllWindows();UIParent:Show();assert(not S.frame:IsShown());open();placed("closed under Alt+Z")
-- Nothing of ours runs or listens once the window is closed.
open();S.frame:Hide()
for _,f in ipairs(mockFrames) do
 local s=mockState[f]
 if s and s.parent==S.frame and f.scripts.OnUpdate then error("an OnUpdate is left") end
 assert(not f.events.CURSOR_CHANGED and not f.events.CURRENT_SPELL_CAST_CHANGED and not s.keyboard)
end
''')
    print("Closing from both sides, Escape in the order of the game, other keys untouched, nothing left running OK")

def pages():
    vm=client(token="HUNTER")
    run(vm,'''
dsim();signs();assert(visibleSigns()==17)
player("ReputationFrame");advance(.2);assert(visibleSigns()==0 and S.frame:IsVisible() and S.dock.active())
S.Draw();assert(visibleSigns()==0)
player("PaperDollFrame");advance(.2);assert(PaperDollFrame:IsVisible() and visibleSigns()==17)
player("SkillsFrame");assert(visibleSigns()==0);player("PaperDollFrame");assert(visibleSigns()==17)
-- The page of the pet hides the slots of the hunter.
pets(true);assert(visibleSigns()==0);S.Draw();assert(visibleSigns()==0);pets(false);assert(visibleSigns()==17)
-- Opened while another page is on screen: the player keeps it, and our window hangs when the equipment comes back.
S.frame:Hide();player("ReputationFrame");assert(ReputationFrame:IsVisible());dsim();assert(not S.dock.active() and ReputationFrame:IsVisible() and S.frame:IsVisible())
player("PaperDollFrame");advance(.2);signs();assert(S.dock.active() and PaperDollFrame:IsVisible() and visibleSigns()==17)
-- The same when the character window was closed on that page.
S.frame:Hide();player("ReputationFrame");player("ReputationFrame");assert(not CharacterFrame:IsShown());dsim();assert(not S.dock.active() and not CharacterFrame:IsShown())
player();advance(.2);signs();assert(S.dock.active() and visibleSigns()==17)
-- No signs, no overlay.
given=false;S.Draw();assert(visibleSigns()==0)
-- And without room, the player stays on the page he was reading.
page(1128,768);S.frame:Hide();player("ReputationFrame");move(650,90);dsim();assert(not S.dock.active() and S.frame:IsShown() and ReputationFrame:IsVisible() and not PaperDollFrame:IsVisible())
''')
    print("Reputation, skills, pet: signs only over the slots OK")

def clicking():
    vm=client()
    run(vm,'''
dsim();signs()
for n,slot in ipairs(DeltaSimProfiles.slots) do
 local b,f=sign(slot);local x,y=middle(f)
 assert(f.id==slot,"wrong frame for slot "..slot)
 tap(x,y,"LeftButton");assert(#clicks==n and clicks[n][1]==slot and clicks[n][2]=="LeftButton",slot)
 -- The right button uses the piece, as always.
 tap(x,y,"RightButton");assert(#clicks==n and used[n]==slot,slot)
 -- Our button has the size of the slot, no more: the small arrows beside it still answer.
 local l,r,d,t=mockRect(b);local a,c,e,g=mockRect(f);assert(l==a and r==c and d==e and t==g)
 inside=1;f.popoutButton:Show();inside=0
 x,y=middle(f.popoutButton);tap(x,y,"LeftButton");assert(flyouts[#flyouts]=="arrow "..slot and #clicks==n)
 inside=1;f.popoutButton:Hide();inside=0
end
assert(cursor==nil and CharacterShirtSlot)
local x,y=middle(CharacterShirtSlot);tap(x,y,"LeftButton");assert(cursor);take(nil)
clicks,used,flyouts={},{},{}
-- Held keys: the slot of the game answers by itself.
local _,f=sign(16);x,y=middle(f)
for _,k in ipairs({"LSHIFT","LCTRL"}) do
 hold(k,true);tap(x,y,"LeftButton");assert(#linked==1 and linked[1]==GetInventoryItemLink("player",16) and #clicks==0 and gameTip==16,k);linked={};hold(k,false)
end
point(x,y);assert(gameTip==nil);hold("LALT",true);advance();assert(flyouts[1]==16 and gameTip==16);hold("LALT",false);advance();assert(gameTip==nil)
-- Without the news of a held key, our own code does the same.
local b=sign(16);b.scripts.OnClick(b,"LeftButton");assert(#clicks==1);clicks={}
C_Item={GetItemInfo=function(id) return "x",mockItem(id) end}
IsModifierKeyDown=function() return false end;hold("LSHIFT",true);tap(x,y,"LeftButton");assert(#linked==1 and linked[1]==GetInventoryItemLink("player",16) and #clicks==0);hold("LSHIFT",false)
''')
    run(vm,'''
-- A piece on the cursor: the slots are the game's until it is put down.
local _,f=sign(5);local x,y=middle(f)
take(17068);assert(visibleSigns()==0);tap(x,y,"LeftButton");assert(cursor==nil and visibleSigns()==17 and #clicks==0)
-- Drawings in between change nothing to it.
take(17068);S.Draw();assert(visibleSigns()==0);take(nil);assert(visibleSigns()==17)
-- A poison waits for its weapon.
targeting="Poison";mockEvent("CURRENT_SPELL_CAST_CHANGED",false);assert(visibleSigns()==0)
local _,w=sign(16);local a,b=middle(w);tap(a,b,"LeftButton");assert(smithed[1]=="poison 16" and visibleSigns()==17 and #clicks==0)
-- The hammer of the smith makes no event: the pointer is enough.
hammer=true;tap(a,b,"LeftButton");assert(smithed[2]=="repair 16" and #clicks==0 and visibleSigns()==0)
hammer=nil;advance(.2);assert(visibleSigns()==17)
-- Dragging a piece away: the first gesture opens the slot, the second is the game's.
pull(a,b);assert(cursor==nil);pull(a,b);assert(cursor==worn[16] and visibleSigns()==0)
take(nil);point(5,5);advance(.2);tap(a,b,"LeftButton");assert(#clicks==1 and clicks[1][1]==16 and cursor==nil)
-- The signs of the addon's own pages, when they hand some over: each slot answers, and the window stays where it is.
given=nil;S.dockSlots=nil;S.Draw()
if S.dockSlots then
 for _,slot in ipairs(DeltaSimProfiles.slots) do
  local _,f=sign(slot);local x,y=middle(f);tap(x,y,"LeftButton");settle()
  assert(cursor==nil and not S.lastDrawError and S.dock.active() and visibleSigns()==17,slot);placed("slot "..slot)
 end
end
''')
    run(vm,'''
-- A piece on trial hides the worn one: the right button is ours there, and the game's again once it is gone.
local _,f=sign(17);local x,y=middle(f);local uses,n=#used,#clicks
signs(function(t) t[17].tried={id=17068,quality=4} end);n=#clicks
tap(x,y,"RightButton");assert(#used==uses and #clicks==n+1 and clicks[#clicks][1]==17 and clicks[#clicks][2]=="RightButton")
signs();n=#clicks;tap(x,y,"RightButton");assert(#used==uses+1 and #clicks==n)
-- The same with the pages of the addon: a slot left empty says so on the character, and gets its piece back.
given=nil;S.dockSlots=nil;local M,W=DeltaSimProfiles,S.workshop
W.change(function(z) local ok,err=M.equip(z,17,nil);if not ok then return err end end);S.Draw();settle()
local b=sign(17);assert(b.word:IsShown() and not S.sheet.gear[17] and S.live.gear[17])
tap(x,y,"RightButton");settle();assert(S.sheet.gear[17]==S.live.gear[17] and not W.trying() and not sign(17).word:IsShown() and #used==uses+1)
''')
    print("17 slots: left to DeltaSim, right to the game or back from a trial, held keys, cursor, poison, hammer and drag OK")

def worth():
    """What the worn equipment is worth, under the level of the character: only with a number, clear of the slots, gone with its page."""
    vm=client()
    run(vm,'''
local S,given=DeltaSim
getmetatable(S.worth).__call=function() return given end
player();assert(not tag(),"a frame before the first number");player()
given={dps=923.6,margin=1.24,n=200,fight="Raid"}
player();local b=assert(tag());assert(b:IsVisible() and b.word.text=="924 DPS   ·   Raid",b.word.text)
-- Under the line of the game, inside the window, on no slot and no button.
local l,r,d,t=mockRect(b);local a,c,e,g=mockRect(PaperDollLevelInfo);local wl,wr=mockRect(CharacterFrame)
assert(t<=e+3.001 and math.abs((l+r)/2-(a+c)/2)<.01 and l>wl and r<wr)
for _,slot in ipairs(DeltaSimProfiles.slots) do local _,f=sign(slot);assert(apart(b,f),slot) end
assert(apart(b,CharacterFrame.RightPaneToggleButton) and apart(b,CharacterFrame.CloseButton))
local _,_,_,turn=mockRect(PaperDollModelControls);assert(d>=turn-4 and t<=(e+g)/2-6,"over the buttons of the model or the letters of the level")
point(middle(b));assert(told():find("± 1,2",1,true) and told():find("200 combats",1,true),told());point(5,5)
-- Not settled yet: it looks like it.
given={dps=1204,n=24,rough=true};S.dock.tag();assert(b.word.text=="≈ 1 204 DPS",b.word.text)
-- The page of the pet, another page, no number any more, the choice of the player.
pets(true);assert(not b:IsVisible());pets(false);assert(b:IsVisible())
given=nil;S.dock.tag();assert(not b:IsVisible());given={dps=900};S.dock.tag();assert(b:IsVisible())
DeltaSimDB.sheetWorth=false;S.dock.tag();assert(not b:IsVisible());DeltaSimDB.sheetWorth=nil;S.dock.tag();assert(b:IsVisible())
''')
    run(vm,'''
local S=DeltaSim
local x,y=middle(tag());if not (S.frame and S.frame:IsShown()) then tap(x,y,"LeftButton");settle() end
assert(S.frame:IsShown() and S.dock.active())
''')
    # The real number: the last total of the worn equipment, there at once after a login, silent for another one.
    vm=client()
    run(vm,'''
local S=DeltaSim
DeltaSimDB.iterations=60
player();assert(not tag());player()
dsim();settle();mockDrain(60000);assert(S.results.dps and not S.results.preview)
local b=assert(tag());local dps=S.results.dps
assert(b:IsVisible() and S.worth().dps==dps and b.word.text:find(S.whole(dps).." DPS",1,true),b.word.text)
-- A trial does not change it: it is about what is worn.
S.workshop.change(function(z) local ok,err=DeltaSimProfiles.equip(z,17,nil);if not ok then return err end end);settle();mockDrain(60000)
assert(S.results.gain and S.results.dps~=dps and S.worth().dps==dps and b.word.text:find(S.whole(dps).." DPS",1,true))
S.workshop.reset();settle();mockDrain(60000)
-- Another fight has its own number, which comes by itself. Back to it later, its number is still there.
DeltaSimDB.goalsAuto=nil
S.context.apply("solo");assert(not S.worth());S.dock.tag();assert(not b:IsVisible())
mockDrain(60000);local solo=S.worth();assert(solo.fight=="Solo" and solo.dps~=dps and b:IsVisible() and b.word.text:find("Solo",1,true))
S.context.apply("raid");mockDrain(60000);S.context.apply("solo");assert(S.worth().dps==solo.dps and S.worth().n>=solo.n)
-- Another outfit has none yet.
S.live.gear[13]=nil;S.version=S.version+1;assert(not S.worth());S.frame:Hide()
''')
    # In combat nothing is created, and a missing line of the game changes nothing.
    vm=client();run(vm,'getmetatable(DeltaSim.worth).__call=function() return {dps=900} end;mockCombat=true;player();assert(#mockState[PaperDollLevelInfo].children==0);player();mockCombat=false;player();assert(#mockState[PaperDollLevelInfo].children==1)')
    vm=client();run(vm,'getmetatable(DeltaSim.worth).__call=function() return {dps=900} end;PaperDollLevelInfo=nil;player();assert(badge() and not DeltaSim.dockError);dsim();assert(DeltaSim.dock.active())')
    print("Worth: under the level, with a number only, away with its page, a click opens DeltaSim OK")

def first():
    """/dsim before the player ever pressed the key of his character: the window of the game looks as it does with it."""
    vm=client()
    run(vm,'''
local c=CharacterFrame
local function whole(what)
 local lit={};for i,tab in ipairs(c.ModeTabs.Tabs) do if tab.SelectedTexture.shown then lit[#lit+1]=i end end
 assert(c.RightPaneHost.StoneBg.shown and emblem=="spec" and table.concat(lit," ")=="1",what..": "..tostring(c.RightPaneHost.StoneBg.shown).." "..tostring(emblem).." tab "..table.concat(lit," "))
end
dsim();assert(S.dock.active() and c.activeSubframe==nil);whole("opened by DeltaSim")
secure=true;ToggleCharacter("PaperDollFrame",true);secure=false;whole("a click on its tab")
secure=true;ToggleCharacter("ReputationFrame",true);secure=false
assert(not c.RightPaneHost.StoneBg.shown and emblem=="face" and c.ModeTabs.Tabs[2].SelectedTexture.shown and not c.ModeTabs.Tabs[1].SelectedTexture.shown,"another page keeps its own look")
player();whole("back to the equipment");player();player();whole("opened by its key");clean()
''')
    print("Opened by DeltaSim before its own key: the same stone, emblem and tab as with it, nothing written on the frames of the game OK")

def reading():
    """A number that settles under a mouse that does not move: the client sends no OnEnter, the tooltip stays and follows."""
    vm=client()
    run(vm,'''
DeltaSimDB.docked=false;DeltaSimDB.iterations=60
dsim("atelier");S.workshop.rooms.pieces.pick(13,"item");S.Draw()
local row
for _,f in ipairs(mockFrames) do if f.deltaSimButton and f:IsVisible() and f.itemID and f.itemID~=S.sheet.gear[13] and f.slot==13 and not f.inventory then row=row or f end end
point(middle(row))
local piece=row.itemID
local tip,before=DeltaSimPreviewTooltip,row.tip
assert(hovered==row and tip:IsOwned(row) and tip.shown)
for i=1,4000 do
 advance()
 assert(hovered==row and tip.shown,"the tooltip closed under the mouse")
 if row.tip~=before then break end
end
assert(row.itemID==piece,"another line came under the mouse")
assert(row.tip~=before and tip:body():find((row.nativeTip:match("[^\\n]+$"):gsub("\\194\\160"," ")),1,true),"no number came")
point(5,5);assert(not tip.shown)
for i=1,400 do advance() end
assert(not tip.shown,"a tooltip nobody asked for")
''')
    print("Reading: a tooltip follows the numbers under the mouse, and none comes back alone OK")

def drawing():
    """What each sign shows, and its tooltip."""
    vm=client()
    run(vm,'''
dsim()
C_Item={GetItemInfo=function(id) return "x",mockItem(id) end,GetItemIconByID=function(id) return 1000+id end,GetItemQualityColor=function(q) return q/10,0,0 end}
signs(function(t)
 t[16].selected=true;t[16].tip="3 pièces sont mieux.";t[13].lit=true;t[13].mark="up";t[1].dim=true;t[2].dim=true;t[2].selected=true
 t[11].mark="same";t[12].mark="down";t[17].tried={id=17068,quality=4};t[18].tried={};t[10].fn=nil;t[9]=nil;t[3].mark="nonsense"
 t[13].better={id=8250,quality=3};t[17].better={id=8250,quality=3} -- on trial, the picture of the trial is enough
end)
local function on(b,k) return b[k]:IsShown() end
local function look(slot,want) local b=sign(slot);for _,k in ipairs({"gold","veil","mark","icon","rim","word","plate"}) do assert(on(b,k)==(want:find(k,1,true)~=nil),slot.." "..k) end;return b end
look(16,"gold");look(13,"gold mark");look(1,"veil");look(2,"gold");look(5,"")
look(3,"")
local up,same,down=look(13,"gold mark"),look(11,"mark"),look(12,"mark")
local A=DeltaSimNative
for name,b in pairs({mark_up=up,mark_same=same,mark_down=down}) do for i=1,4 do assert(mockState[b.mark].crop[i]==A[name][i],name) end end
-- On a piece that he wears, an arrow alone would say that this one is better: the picture of the better one that he owns is under it, in its color.
assert(on(up,"other") and on(up,"edge") and mockState[up.other].file==9250 and mockState[up.edge].tint[1]==.3 and up.mark:GetWidth()<same.mark:GetWidth())
for _,b in ipairs({same,down,sign(17)}) do if type(b)=="table" and b.other then assert(not on(b,"other") and not on(b,"edge")) end end
-- An arrow goes past its slot, onto the gold of the one above: it stays in front.
for _,slot in ipairs(DeltaSimProfiles.slots) do local b=sign(slot);if b then assert(mockState[up.mark].parent:GetFrameLevel()>b:GetFrameLevel()) end end
local try=look(17,"icon rim word plate");assert(mockState[try.icon].file==18068 and mockState[try.rim].tint[1]==.4 and try.word.text=="Essai")
look(18,"icon word plate")
assert(visibleSigns()==16 and not (sign(9) and sign(9):IsVisible()))
-- The game keeps a slot that has nothing to do.
local _,f=sign(10);local x,y=middle(f);tap(x,y,"LeftButton");assert(#clicks==0 and cursor==worn[10]);take(nil)
-- Tooltips: the piece worn with our line, the piece tried beside the one worn, an empty slot by its name.
_,f=sign(16);x,y=middle(f);point(x,y)
local tip=DeltaSimPreviewTooltip;assert(tip.shown and tip.slot==16 and tip:body():find("3 pièces sont mieux.",1,true),tip:body())
_,f=sign(17);x,y=middle(f);point(x,y);assert(tip.item==mockItem(17068) or tip.item==17068,tostring(tip.item));assert(tip:body():find("Rien n’est équipé",1,true) and DeltaSimWornTooltip.shown and DeltaSimWornTooltip.slot==17)
point(5,5);assert(not tip.shown and not DeltaSimWornTooltip.shown)
_,f=sign(16);x,y=middle(f);point(x,y);assert(tip.shown);S.frame:Hide();assert(not tip.shown,"a tooltip is left behind")
dsim();worn[2]=nil;signs();_,f=sign(2);x,y=middle(f);point(x,y);local body=told();assert(body=="Cou",body)
-- New words under the pointer: the old ones go.
signs(function(t) t[2].tip="Autre chose" end);assert(told()=="")
-- A tried piece keeps its own link, even with a key held.
signs(function(t) t[17].tried={id=17068,quality=4} end)
_,f=sign(17);x,y=middle(f);hold("LSHIFT",true);tap(x,y,"LeftButton");assert(#linked==1 and linked[1]==mockItem(17068) and #clicks==0);hold("LSHIFT",false)
tap(x,y,"LeftButton");assert(clicks[#clicks][1]==17);pull(x,y);pull(x,y);assert(cursor==nil,"a tried piece was dragged as if it were worn")
''')
    print("Gold, arrow, veil and try, tooltips of the piece worn and tried OK")

def fighting():
    vm=client()
    run(vm,'''
dsim();signs();assert(visibleSigns()==17)
mockCombat=true;mockEvent("PLAYER_REGEN_DISABLED")
assert(not S.frame:IsShown() and visibleSigns()==0 and CharacterFrame:IsShown() and not S.dock.active())
S.Draw();S.open();assert(not S.dock.active() and visibleSigns()==0);assert(select(2,S.frame:GetPoint(1))==UIParent);S.frame:Hide()
-- The player closes and opens the character window in the middle of the fight.
player();assert(not CharacterFrame:IsShown());player();assert(CharacterFrame:IsShown() and visibleSigns()==0)
dsim();assert(not S.frame:IsShown() and printed[#printed]:find("hors combat",1,true))
mockCombat=false;mockEvent("PLAYER_REGEN_ENABLED")
dsim();signs();assert(S.dock.active() and visibleSigns()==17)
-- The signs alone, if the window stayed: the news of the fight is enough.
S.frame.Hide=function() end;mockCombat=true;mockEvent("PLAYER_REGEN_DISABLED");assert(visibleSigns()==0);S.frame.Hide=nil
S.Draw();advance(.2);assert(visibleSigns()==0 and S.dock.active());mockCombat=false;mockEvent("PLAYER_REGEN_ENABLED");assert(visibleSigns()==17)
-- And without that news, a tenth of a second later.
mockCombat=true;assert(visibleSigns()==17);advance(.2);assert(visibleSigns()==0);mockCombat=false;advance(.2);assert(visibleSigns()==17)
''')
    # First opening of the character window during a fight: nothing is created then.
    vm=client()
    run(vm,'''
mockCombat=true;local n=created
player();assert(not badge() and created==n);player();mockCombat=false
player();assert(badge())
''')
    print("Combat: signs gone, no call that the client refuses, the character window stays the player's OK")

def drawings():
    vm=client()
    run(vm,'''
-- Every page and every room hangs, wherever a command leads first.
for _,word in ipairs({"","up","combat","reglages","atelier","modeles","preparation","boss","tenues"}) do
 dsim(word);signs();assert(S.dock.active() and visibleSigns()==17 and not S.lastDrawError,word);placed("page "..word)
 S.frame:Hide();player();dsim(word);assert(S.dock.active() and CharacterFrame:IsShown() and visibleSigns()==17,word);placed("page "..word.." first")
end
-- The page answers for where the window is, from its very first drawing.
S.frame:Hide();player()
local layout,seen=S.layout,{}
S.layout=function(...) seen[#seen+1]=S.dock.active();return layout(...) end
S.open();assert(seen[1]==true and #seen==1);S.Draw();assert(#seen==2)
DeltaSimDB.docked=false;S.Draw();assert(#seen==4 and seen[4]==false,"laid out again once free");DeltaSimDB.docked=nil;S.Draw();assert(#seen==6 and seen[6]==true)
S.layout=layout
-- An error in a page: what is left of it stays where it is, without the signs of the page before.
local own=S.essentialView
S.essentialView=function(ui,v) if v.page==4 then error("page") end;return own(ui,v) end
S.essential.navigate(4);S.Draw()
assert(S.lastDrawError and S.dock.active() and S.frame:IsVisible() and visibleSigns()==0);placed("failed page")
S.essentialView=own;S.essential.navigate(1);S.Draw();assert(not S.lastDrawError and S.dock.active() and visibleSigns()==17)
-- A page smaller beside the character than alone: each place gets its own size, from the first drawing.
S.extent=function() if S.dock.active() then return 1300,900 end return 1128,768 end
local function sized(w,h) assert(mockState[S.frame].w==w and mockState[S.frame].h==h,mockState[S.frame].w) end
S.Draw();sized(1300,900);assert(math.abs(S.frame:GetScale()-(1920-8-16-631-64-4)/1300)<1e-6);placed("own size")
DeltaSimDB.docked=false;S.Draw();sized(1128,768);free("alone");DeltaSimDB.docked=nil;S.Draw();sized(1300,900);placed("own size again")
S.frame:Hide();player();S.open();sized(1300,900);placed("own size at once")
''')
    print("Every page and room hangs, first drawing, a failed page, a size for each place OK")

def beside():
    """A quest, a merchant or a bank on screen is never pushed away to hang."""
    for size in ((1024,768),(1920,1080)):
        vm=client(size)
        run(vm,'''
quest(true);assert(QuestFrame:IsShown());dsim()
assert(QuestFrame:IsShown() and not CharacterFrame:IsShown());free("beside a quest");S.frame:Hide()
quest(false);dsim();assert(S.dock.active()==(screenW>1100))
''')
    run(client(),'''
-- Refused at its very first opening. The quest closed, the character window opens: ours joins it.
quest(true);dsim();assert(not S.dock.active() and S.frame:IsShown())
quest(false);player();advance(.2);assert(S.dock.active());placed("joined after a refusal")
''')
    vm=client((1920,1080))
    run(vm,'''
-- The player opened both: it hangs on the right of the second one if there is room.
page(760,640)
quest(true);player();assert(CharacterFrame:IsShown() and QuestFrame:IsShown());dsim();assert(S.dock.active());placed("third in line")
-- Free, then the player opens the character window: they join.
S.frame:Hide();player();quest(false);quest(true);dsim();assert(not S.dock.active());quest(false);player();advance(.2)
assert(S.dock.active());placed("joined")
''')
    # Alone beside a window of the game, it leaves it clear when the screen has room, and covers as little of it as it can when it has not.
    for size,room in (((1920,1080),True),((1024,768),False)):
        vm=client(size)
        run(vm,'''
page(900,560)
local function centre() local l,r=mockRect(S.frame);return math.abs((l+r)/2-screenW/2)<1 end
quest(true);dsim();assert(not S.dock.active())
local l,r,b,t=mockRect(S.frame);local _,edge=mockRect(QuestFrame)
assert(l>=0 and r<=screenW and math.abs((b+t)/2-screenH/2)<1,l.." "..r)
if ROOM then assert(apart(S.frame,QuestFrame),l.." "..edge) else assert(r>screenW-10 and l<edge,l.." "..r) end
-- The quest closed, the next opening is in the middle again.
S.frame:Hide();quest(false);DeltaSimDB.docked=false;dsim();assert(not S.dock.active() and centre(),"back in the middle")
-- The player's own place is his.
S.frame.scripts.OnDragStart(S.frame);S.frame.scripts.OnDragStop(S.frame);local kept=mockRect(S.frame)
S.frame:Hide();quest(true);dsim();assert(math.abs(mockRect(S.frame)-kept)<1e-6,"he had moved it")
clean()
'''.replace("ROOM","true" if room else "false"))
    # Two windows of the game: both stay clear, or the first one alone.
    run(client((2400,1080)),'''
page(700,560);DeltaSimDB.docked=false
quest(true);player();assert(CharacterFrame:IsShown() and QuestFrame:IsShown());dsim()
assert(apart(S.frame,QuestFrame) and apart(S.frame,CharacterFrame));S.frame:Hide()
page(1500,560);dsim();local l,r=mockRect(S.frame);local first,second=mockRect(QuestFrame),mockRect(CharacterFrame)
assert(r<=screenW and apart(S.frame,first<second and QuestFrame or CharacterFrame),l.." "..r)
''')
    print("The windows of the game keep their place, and ours opens beside them when there is room OK")

def layers():
    """Two windows of the addon at one level of the screen mixed their pictures and their texts: a player's picture, 23 December
    2026. The last one opened or clicked stands whole in front of the other."""
    vm=client()
    run(vm,'''
DeltaSimDB.docked=false;dsim();free("free")
local function levels(f)
 local low,high=1e9,0
 local function walk(q)
  if mockState[q].region then return end
  low,high=math.min(low,q:GetFrameLevel()),math.max(high,q:GetFrameLevel())
  for _,c in ipairs(mockState[q].children) do walk(c) end
 end
 walk(f);return low,high
end
local function over(a,b,what)
 local low,_=levels(a);local _,high=levels(b)
 assert(a:GetFrameStrata()==b:GetFrameStrata() and low>high,what..": "..low.." and "..high)
end
local roll={item=S.loot.parse(mockItem(17068)),seconds=40};roll.item.origin="Butin"
S.paintRoll(roll);local small=S.rollFrame
assert(small and small:IsShown(),S.rollError);over(small,S.frame,"a small window opens over the page")
-- A click on what is seen of the page brings it whole in front. The small one is drawn again every second: it stays behind.
local l,r,b,t=mockRect(S.frame);tap(l+12,b+12,"LeftButton");over(S.frame,small,"the page was clicked")
roll.seconds=39;S.paintRoll(roll);over(S.frame,small,"the seconds of a roll")
S.paintRoll(nil);S.paintRoll(roll);over(small,S.frame,"another roll")
-- What the player asks for comes in front, whatever stood there.
S.open();over(S.frame,small,"the page was asked for")
l,r,b,t=mockRect(small);tap(r-12,t-12,"LeftButton");over(small,S.frame,"the small window was clicked")
-- Hanging beside the character it is among the windows of the game, under the small ones. Free again, the same rule.
S.frame:Hide();DeltaSimDB.docked=nil;dsim();assert(S.dock.active() and small:GetFrameStrata()=="DIALOG" and S.frame:GetFrameStrata()~="DIALOG")
S.frame:Hide();DeltaSimDB.docked=false;dsim();over(S.frame,small,"free again")
''')
    print("Layers: a window opened, clicked, drawn again or free again never mixes with another OK")

def relog():
    vm=client()
    run(vm,'DeltaSimDB.docked=false;dsim();assert(not CharacterFrame:IsShown());free("not wanted");given={[16]={fn=function() end}};S.Draw();assert(visibleSigns()==0)')
    saved=vm.execute('mockEvent("PLAYER_LOGOUT");return serialize(DeltaSimDB)')
    vm=client(saved=saved)
    run(vm,'''
assert(DeltaSimDB.docked==false and not S.dock.wanted())
player();assert(badge());player()
dsim();assert(not CharacterFrame:IsShown());free("second login")
-- The setting takes effect at the next drawing, both ways.
DeltaSimDB.docked=true;S.Draw();assert(S.dock.active() and CharacterFrame:IsShown());placed("wanted again")
DeltaSimDB.docked=false;S.Draw();assert(not S.dock.active() and S.frame:IsVisible())
DeltaSimDB.docked=nil;assert(S.dock.wanted())
''')
    print("Second login with a free window, and the setting both ways OK")

REGIONS=r'''
-- Every texture and text of a frame of ours, from back to front, where the client would draw it.
function regions(f,out)
 local ranks=({BACKGROUND=0,BORDER=1,ARTWORK=2,OVERLAY=3})
 out=out or {}
 for i,z in ipairs(mockState[f].children) do
  local s=mockState[z]
  if not s.region then regions(z,out)
  elseif s.layer~="HIGHLIGHT" and z:IsVisible() then
   local l,r,b,t=mockRect(z)
   out[#out+1]={rank=f:GetFrameLevel()*1000+ranks[s.layer]*100+s.sub*10+i/100,l=l,r=r,top=screenH-t,low=screenH-b,file=s.file,crop=s.crop,tint=s.tint,solid=s.solid,text=z.text,size=s.size,color=s.color}
  end
 end
 table.sort(out,function(a,b) return a.rank<b.rank end)
 return out
end
'''
def picture(name="fiche",size=(1707,960),before=""):
    """The character window as a plain dark rectangle, our window and our signs from what the addon really placed."""
    import quests
    from io import BytesIO
    from PIL import Image,ImageDraw,ImageFont
    from glyphs import glyph
    if not ui.FONTS:return
    vm=client(size)
    vm.execute(REGIONS+before)
    run(vm,'''
-- The page with its answers, not the visit of a new player.
DeltaSimDB.tour=nil;DeltaSimDB.lootAuto=true;DeltaSimDB.duration=15
mockBags[0]={mockItem(17068),mockItem(8250),mockItem(18821),mockItem(12590),mockItem(15063)};mockEvent("BAG_UPDATE_DELAYED");mockDrain(60000)
dsim();mockDrain(60000);S.Draw()
if not S.worth or not S.worth() then S.worth=function() return {dps=S.results.dps,margin=1,n=200,fight=S.text("context.raid")} end end;S.dock.tag()
C_Item=C_Item or {};C_Item.GetItemQualityColor=function(q) return unpack(({[3]={0,.44,.87},[4]={.64,.21,.93}})[q]) end
C_Item.GetItemInfo=function(link)
 local id=DeltaSimCharacter.LinkParts(link);local i=DeltaSimCatalog.items[id];if not i then return end
 local place=({"HEAD","NECK","SHOULDER","CLOAK","CHEST","WRIST","HAND","WAIST","LEGS","FEET","FINGER","TRINKET","WEAPON"})[i.kind] or "RANGED"
 return i.name,link,i.q,i.ilvl,0,"","",1,"INVTYPE_"..(i.hand==4 and "2HWEAPON" or place),0,0,4,2
end
S.gearscore.show();assert(corner():IsVisible())
signs(function(t)
 for _,v in pairs(t) do v.dim=true end
 for slot,mark in pairs({[16]="up",[13]="up",[11]="same",[8]="down"}) do t[slot].dim=nil;t[slot].lit=slot==13 or nil;t[slot].mark=mark end -- the arrow and the picture of what he owns, then the arrow alone
 t[16].better={id=17075,quality=4};t[7].dim=nil;t[7].mark="up";t[7].better={id=15062,quality=3};t[16].selected=true;t[5].dim=nil;t[10].dim=nil;t[17].dim=nil;t[17].tried={id=17075,quality=4};t[14].dim=nil;t[14].tried={id=13965,quality=3};t[14].mark="up"
end)
placed("picture")
''')
    quests.bind(vm);g,s=ui.g,ui.s
    dims=tuple(s.extent());ui.draw(None,name+"-page",strict=True,commands=list(s.layout().values()),dims=dims,scale=2)
    Z=2
    img=Image.new("RGB",(size[0]*Z,size[1]*Z),"#2B2622");p=ImageDraw.Draw(img)
    def face(n):return ImageFont.truetype(str(ui.FONTS/"Marcellus-Regular.ttf"),round(n*Z))
    def rect(f):
        l,r,b,t=g.mockRect(f)
        return [round(l*Z),round((size[1]-t)*Z),round(r*Z),round((size[1]-b)*Z)]
    def box(f,fill,edge=None,w=1):p.rectangle(rect(f),fill,edge,w*Z)
    # The game, plain on purpose.
    box(g.CharacterFrame,"#1F1C19","#6F6048",2);box(g.CharacterFrame.RightPaneHost,"#191714","#3D362B")
    x0,y0,x1,_=rect(g.CharacterFrame);p.text(((x0+x1)/2,y0+10*Z),"Personnage (fenêtre du jeu)",font=face(12),anchor="mm",fill="#D8CFBE")
    for i,tab in enumerate(g.CharacterFrame.ModeTabs.Tabs.values()):
        l,t,r,b=rect(tab);p.rectangle((l,t,r-11*Z,b),"#2A2621" if i else "#3A342B","#6F6048",Z)
    for f,text in ((g.CharacterFrameCloseButton,"×"),(g.CharacterFrameRightPaneToggleButton,"<")):
        box(f,"#5A1F18","#8A6A4A");l,t,r,b=rect(f);p.text(((l+r)/2,(t+b)/2),text,font=face(15),anchor="mm",fill="#FFD21A")
    quality={1:"#FFFFFF",2:"#1EFF00",3:"#0070DD",4:"#A335EE",5:"#FF8000"}
    names="Head Neck Shoulder Shirt Chest Waist Legs Feet Wrist Hands Finger0 Finger1 Trinket0 Trinket1 Back MainHand SecondaryHand Ranged Tabard".split()
    items=g.DeltaSimCatalog["items"]
    for slot,n in enumerate(names,1):
        f=g["Character"+n+"Slot"];l,t,r,b=rect(f);p.rectangle((l-3*Z,t-3*Z,r+3*Z,b+3*Z),"#0E0C0A","#6F6048",Z)
        worn=items[g.worn[slot]] if g.worn[slot] else None
        if worn:
            img.paste(glyph(r-l,worn.kind,worn.wt or "",g.worn[slot],False),(l,t));p.rectangle((l,t,r,b),None,quality[int(worn.q)],2*Z)
    # Ours.
    l,t,r,b=rect(s.frame);page=Image.open("apercus/"+name+"-page.png").convert("RGB").resize((r-l,b-t),Image.Resampling.LANCZOS);img.paste(page,(l,t))
    def ours(f,tried=None):
        for z in vm.globals().regions(f).values():
            at=(round(z.l*Z),round(z.top*Z));w,h=max(1,round((z.r-z.l)*Z)),max(1,round((z.low-z.top)*Z))
            if z.text:p.text((at[0]+w/2,(z.top+z.low)/2*Z),z.text,font=face(z.size*1.06),anchor="mm",fill=tuple(round(c*255) for c in z.color.values()) if z.color else "#FFFFFF");continue
            if z.solid:tex=Image.new("RGBA",(w,h),tuple(round(c*255) for c in z.solid.values()))
            elif "Icons" in str(z.file):tex=glyph(w,items[tried].kind,items[tried].wt or "",tried,False).convert("RGBA").resize((w,h))
            else:
                f="DeltaSim/Art/"+z.file.split("\\")[-1]
                tex=Image.open(BytesIO(ui.archive.read(f)) if ui.archive else f).convert("RGBA")
                if z.crop:tex=tex.crop([round(v*k) for v,k in zip((z.crop[1],z.crop[3],z.crop[2],z.crop[4]),tex.size*2)])
                tex=tex.resize((w,h),Image.Resampling.LANCZOS)
                if z.tint:
                    from PIL import ImageChops
                    tex=ImageChops.multiply(tex,Image.new("RGBA",tex.size,tuple(round(c*255) for c in z.tint.values())))
            img.paste(tex,at,tex)
    ours(g.badge())
    l,t,r,b=rect(g.PaperDollLevelInfo);p.text(((l+r)/2,(t+b)/2),"Niveau 60 Voleur",font=face(13),anchor="mm",fill="#FFD21A");ours(g.tag());ours(g.corner())
    for slot in s.dockSlots:
        v=s.dockSlots[slot];sign=g.sign(slot);ours(sign[0] if isinstance(sign,tuple) else sign,(v.tried or v.better) and (v.tried or v.better).id)
    img.save("apercus/"+name+".png")
    print("Picture: apercus/%s.png, page at %.0f %%"%(name,s.frame.GetScale(s.frame)*100))

if __name__=="__main__":
    import parallel
    parallel.run("dock",[("login",()),("ways_out",())]+[("geometry",s) for s in SIZES]+[(n,()) for n in ("moving","closing","pages","clicking","worth","first","reading","drawing","fighting","drawings","beside","layers","relog","picture")])
    print("Character window OK")
