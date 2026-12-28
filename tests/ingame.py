"""What the player sees outside the windows of DeltaSim: signs on the bags, the followed goal, tooltips.

The bag and bank frames repeat what Bags.lua reads in the interface source of the client 1.60.1:
Blizzard_UIPanels_Game/Mainline/ContainerFrame.lua, Mainline/BankFrameTemplates.lua and Camelot/BankFrame.xml. The bank of
the client 1.60.2 (Camelot/BankPanel.lua, Blizzard_PaginatedContainerGrid/Grid.lua) is played too. The slots of other bag addons
repeat what Bagnon 12.1.20, BetterBags (branch of December 2026) and ElvUI do with the template of the game.
Add --zip <archive> to test a release. Pictures go to apercus/ingame-*.png."""
import sys
from lupa.lua51 import LuaRuntime
import classes,display,progression,ui

# The client writes on its frames, an addon must not: a write, a script or a call that would store a value
# from outside the client stops the test.
CLIENT="""
local secure=false
local function client(fn)
 return function(...)
  local was=secure;secure=true
  local r={pcall(fn,...)}
  secure=was
  if not r[1] then error(r[2],0) end
  return unpack(r,2,table.maxn(r))
 end
end
local function own(what) if not secure then error("an addon "..what.." on a frame of the game",3) end end
function hooksecurefunc(t,name,fn)
 if type(t)=="string" then t,name,fn=_G,t,name end
 local old=t[name];assert(type(old)=="function",name)
 local function hooked(...)
  local r={old(...)}
  local was=secure;secure=false;fn(...);secure=was
  return unpack(r,1,table.maxn(r))
 end
 if t==_G then _G[name]=hooked else local was=secure;secure=true;t[name]=hooked;secure=was end
end
textures={}
local base={}
function base:IsShown() return self.shown end
function base:IsVisible() return self.shown and (not self.parent or self.parent:IsVisible()) end
function base:GetParent() return self.parent end
function base:GetID() return self.id end
function base:Show() own("shows");self.shown=true end
function base:Hide() own("hides");self.shown=false end
function base:SetScript() own("sets a script") end
function base:CreateTexture(_,layer,_,sub)
 assert(not secure and not textures[self],"one texture for each button")
 local t={layer=layer,sub=sub,shown=true}
 function t:SetTexture(file) self.file=file end
 function t:SetSize(w,h) self.w,self.h=w,h end
 function t:SetPoint(...) self.point={...} end
 function t:SetTexCoord(...) self.crop={...} end
 function t:Show() self.shown=true end
 function t:Hide() self.shown=false end
 textures[self]=t
 return t
end
local function frame(parent,mixin)
 local data={parent=parent,shown=false,id=0}
 return setmetatable({},{__index=function(_,k) if data[k]~=nil then return data[k] end;if mixin and mixin[k]~=nil then return mixin[k] end;return base[k] end,
  __newindex=function(_,k,v) own("writes "..k);data[k]=v end})
end
-- A pool hands its buttons out in another order every time.
local function pool(parent,mixin)
 local p={free={},active={}}
 function p:Acquire() local b=table.remove(self.free) or frame(parent,mixin);self.active[#self.active+1]=b;return b end
 function p:ReleaseAll() for _,b in ipairs(self.active) do b.shown=false;self.free[#self.free+1]=b end;self.active={} end
 function p:EnumerateActive() local i=0;return function() i=i+1;return self.active[i] end end
 return p
end
Slot={}
function Slot:GetBagID() return self.bagID or self:GetParent():GetID() end
Bag={}
function Bag:GetBagSize() if self.size==nil then self.size=C_Container.GetContainerNumSlots(self:GetID()) end;return self.size end
function Bag:EnumerateValidItems() self:GetBagSize();return ipairs(self.Items) end
NUM_CONTAINER_FRAMES=7
local names={"ContainerFrameCombinedBags"}
for i=1,7 do names[#names+1]="ContainerFrame"..i end
for _,name in ipairs(names) do
 local f=frame(nil,Bag);_G[name]=f
 client(function() f.itemButtonPool=pool(f,Slot);f.Items={} end)()
end
function ContainerFrameUtil_EnumerateContainerFrames() own("fills the list of bags") end
SetItemButtonCount=client(function(b,n) b.count=n end)
local kept=SetItemButtonCount
ContainerFrame_GenerateFrame=client(function(f,size,id)
 f.id=id;f.size=size
 f.itemButtonPool:ReleaseAll();f.Items={}
 for bag=(f==ContainerFrameCombinedBags and 4 or id),(f==ContainerFrameCombinedBags and 0 or id),-1 do
  for slot=C_Container.GetContainerNumSlots(bag),1,-1 do
   local b=f.itemButtonPool:Acquire()
   f.Items[#f.Items+1]=b;b.bagID=bag;b.id=slot;b.containerFrame=f;b:Show()
   SetItemButtonCount(b,1)
  end
 end
 f:Show()
end)
closeBags=client(function() for _,name in ipairs(names) do _G[name]:Hide() end end)
function openBags(combined)
 closeBags()
 if combined then ContainerFrame_GenerateFrame(ContainerFrameCombinedBags,0,0);return end
 for bag=0,4 do if C_Container.GetContainerNumSlots(bag)>0 then ContainerFrame_GenerateFrame(_G["ContainerFrame"..bag+1],C_Container.GetContainerNumSlots(bag),bag) end end
end
-- The template of its slots is the one of every item button: it has the function of a bag, that answers nothing.
BankSlot={}
function BankSlot:GetBagID() return self.bagID end
function BankSlot:GetBankTabID() return self.bankTabID end
function BankSlot:GetContainerSlotID() return self.containerSlotID end
local PAGE=4
local Panel={currentPage=1}
function Panel:GetSelectedTabID() return 6 end
function Panel:EnumerateValidItems() return self.itemButtonPool:EnumerateActive() end
local lay=client(function(self)
 self.itemButtonPool:ReleaseAll()
 local n=0
 for tab=6,7 do for slot=1,C_Container.GetContainerNumSlots(tab) do
  n=n+1
  if n>(self.currentPage-1)*PAGE and n<=self.currentPage*PAGE then
   local b=self.itemButtonPool:Acquire();b.bankTabID=tab;b.containerSlotID=slot;b:Show();SetItemButtonCount(b,1)
  end
 end end
end)
-- 1.60.2: the panel has no such function any more. Its grid hands the buttons out by itself, then draws the ends of the bags.
local Grid={}
function Grid:LayoutBagEndDividers() end
if not nextBank then Panel.GenerateItemSlotsForSelectedTab=lay end
BankFrame=frame(nil)
client(function()
 local p=frame(BankFrame,Panel);BankFrame.BankPanel=p;p.itemButtonPool=pool(p,BankSlot);p.shown=true
 if nextBank then p.PaginatedContainerGrid=frame(p,Grid) end
end)()
bankPage=client(function(n)
 local p=BankFrame.BankPanel
 BankFrame:Show();p.currentPage=n
 if nextBank then lay(p);p.PaginatedContainerGrid:LayoutBagEndDividers() else p:GenerateItemSlotsForSelectedTab() end
end)
closeBank=client(function() BankFrame:Hide() end)
-- ---- Another bag addon. kind: "bagnon" gives a slot the bag of a proxy, keeps the link on it, and draws every slot at each
-- opening; "betterbags" draws a second button under the one that is clicked, and nothing again for a piece that has not moved;
-- "elvui" keeps the function of the client from its own start, "elvui-first" from before the start of DeltaSim.
foreign={}
local window,count,style
local function picture(link) return tonumber(link and link:match("item:(%d+)")) or 134400 end
local function icon(b) local t={};function t:GetTextureFileID() return b.drawn end;b.icon=t end
local fill=client(function(bag,slot,link)
 local b=window.slots[bag][slot]
 if style=="betterbags" and b.link==link and b.drawn then return end
 b.link=link;b.drawn=picture(link)
 if style=="bagnon" then b.info={hyperlink=link} end
 count(b,link and 1 or 0)
end)
function redraw(owner)
 for bag=0,4 do for slot=1,C_Container.GetContainerNumSlots(bag) do
  local link=C_Container.GetContainerItemLink(bag,slot)
  if owner then link=owner[bag.."/"..slot] or link end
  fill(bag,slot,link)
 end end
end
local Module={UpdateSlot=function(_,f,bag,slot) kept(f.Bags[bag][slot],1) end}
if elvFirst then ElvUI={{GetModule=function(_,name) return name=="Bags" and Module or nil end}} end
function otherAddon(kind)
 style,count=kind,kind=="elvui" and SetItemButtonCount or function(...) SetItemButtonCount(...) end
 if kind=="elvui-first" then count=function(b) local bag,slot=foreign[b]:match("(%d+)/(%d+)");Module.UpdateSlot(Module,{Bags=window.slots},tonumber(bag),tonumber(slot)) end end
 client(function()
  local top=frame(nil);top.shown=true
  window=frame(top);window.slots={}
  for bag=0,4 do
   window.slots[bag]={}
   local proxy=frame(window);proxy.id=bag;proxy.shown=true
   for slot=1,C_Container.GetContainerNumSlots(bag) do
    local holder=proxy
    if kind=="betterbags" then holder=frame(window);holder.id=bag;holder.shown=true;local top=frame(holder,Slot);top.id=slot;top.shown=true end
    local b=frame(holder,Slot);b.id=slot;b.shown=true;icon(b)
    window.slots[bag][slot]=b;foreign[b]=bag.."/"..slot
   end
  end
  -- The slots it makes in advance, each in a holder that nothing shows yet.
  for slot=1,kind=="betterbags" and 90 or 0 do
   local holder=frame(nil);holder.id=1
   local b=frame(holder,Slot);b.id=slot;b.shown=true;icon(b);count(b,0)
  end
 end)()
end
-- A frame made inside the window hears that it opens.
ears={}
function hear()
 local make=CreateFrame
 CreateFrame=function(kind,name,parent,...) local f=make(kind,name,parent,...);if parent then ears[f]=parent end;return f end
end
openOther=client(function(owner)
 window:Show()
 local was=secure;secure=false
 for f,host in pairs(ears) do if host:IsVisible() and f.scripts.OnShow then f.scripts.OnShow(f) end end
 secure=was
 if style=="bagnon" then redraw(owner) end
end)
closeOther=client(function() window:Hide() end)
-- The sign on each slot on screen: its name in the atlas, or "-".
function signs()
 local out={}
 local function look(b,bag,slot)
  local t,face=textures[b],"-"
  if t and t.shown then
   assert(t.file=="Interface\\\\AddOns\\\\DeltaSim\\\\Art\\\\native.tga" and t.layer=="OVERLAY" and t.sub==3)
   for _,k in ipairs({"up","same","check","mixed","none"}) do
    local p=DeltaSimNative["mark_"..k]
    if t.crop[1]==p[1] and t.crop[2]==p[2] and t.crop[3]==p[3] and t.crop[4]==p[4] then face=k end
   end
   assert(face~="-","unknown sign")
  end
  out[bag.."/"..slot]=face
 end
 for _,name in ipairs(names) do
  local f=_G[name]
  if type(f)=="table" and f:IsVisible() then for _,b in ipairs(f.Items) do look(b,b.bagID,b.id) end end
 end
 for b,at in pairs(foreign) do if b:IsVisible() then look(b,at:match("(%d+)/(%d+)")) end end
 if BankFrame:IsVisible() then for b in BankFrame.BankPanel:EnumerateValidItems() do look(b,b.bankTabID,b.containerSlotID) end end
 return out
end
function row(bag) local t,all={},signs();for slot=1,#mockBags[bag] do t[slot]=all[bag.."/"..slot] or "?" end;return table.concat(t," ") end
function lit() for _,face in pairs(signs()) do if face~="-" then return true end end return false end
"""

def session(level=60,token="ROGUE",client=CLIENT,setup=progression.SETUP):
    """A client whose frames exist before the addon loads, as in the game."""
    vm=LuaRuntime(unpack_returned_tuples=True)
    vm.execute(ui.read("tests/mock.lua"))
    g=vm.globals();g.token,g.mockLevel,g.mockSavedAsIs=token,level,True
    vm.execute('function UnitClass()return "Localized",token end function UnitLevel()return mockLevel end')
    if client:vm.execute(client,name="client")
    for f in ui.read("DeltaSim/DeltaSim.toc").splitlines():
        if f.endswith(".lua"):vm.execute(ui.read("DeltaSim/"+f),name=f)
    for f in ("loot_mock","auto_mock","display"):vm.execute(ui.read("tests/%s.lua"%f),name=f)
    if setup and level<60:vm.execute(setup,name="setup")
    return vm

LOGIN="""
mockBags[0]={mockItem(17068),mockItem(8250),mockItem(18821),mockItem(9492)}
mockBags[1]={mockItem(15063),mockItem(9999999),mockItem(17068,1900)}
mockEvent("ADDON_LOADED","DeltaSim")
DeltaSimDB.talentString=DeltaSimPresets[3].code;DeltaSimDB.duration=45;DeltaSimDB.durationVariation=0
"""
AGREE="""
-- Each sign says what the answer about the best slot says, and nothing about the rest.
function agree()
 local S,V=DeltaSim,DeltaSim.verdict
 local n=0
 for where,face in pairs(signs()) do
  local bag,slot=where:match("^(%d+)/(%d+)$")
  local link=C_Container.GetContainerItemLink(tonumber(bag),tonumber(slot))
  local item=link and S.loot.parse(link)
  for _,list in ipairs({S.loot.bags,S.loot.bank}) do for _,known in ipairs(list) do if item and known.key==item.key then item=known end end end
  local want="-"
  if item then
   local v=V.of(item,item.result)
   local r=v.rows[v.best or 1]
   local answer,word=V.answer(r)
   if answer=="up" or answer=="same" and word~="Pareil" then want=({["À vérifier"]="check",["Incertain"]="mixed"})[word] or answer end
   if r.delta and not r.settled then want="-" end
  end
  assert(face==want,where.." "..tostring(link).." : "..face.." instead of "..want);n=n+1
 end
 return n
end
"""

def level_sixty():
    vm=session()
    vm.execute(LOGIN+AGREE+"""
local S=DeltaSim
-- Bags open at login: no sign before an answer, and opening them computes nothing.
openBags();assert(not lit() and not S.live and engineCalls==0)
mockEvent("PLAYER_ENTERING_WORLD")
local steps,seen={},{}
for i=1,60000 do
 local busy=advance()
 assert(not S.bags.lastError and not S.auto.lastError,S.bags.lastError or S.auto.lastError)
 local now=row(0).." | "..row(1);if now~=steps[#steps] then steps[#steps+1]=now end -- every frame: a fast machine answers in a few
 if not busy then break end
end
-- They came one by one, each right as soon as it was there.
assert(#steps>=3 and steps[1]=="- - - - | - - -",table.concat(steps,"\\n"))
assert(agree()==7 and row(0)=="up - same check" and row(1)=="- - up",row(0).." | "..row(1))
-- The same in one combined bag, and after another opening that deals the buttons again.
local calls=engineCalls
for i=1,3 do
 openBags(true);assert(agree()==7 and row(0)=="up - same check" and row(1)=="- - up")
 openBags();assert(agree()==7 and row(0)=="up - same check" and row(1)=="- - up")
end
assert(engineCalls==calls)
-- A piece that moves takes its sign along before the bags are read again.
mockBags[0][1],mockBags[0][2]=mockBags[0][2],mockBags[0][1]
mockEvent("BAG_UPDATE_DELAYED");advance();assert(row(0)=="- up same check",row(0));mockDrain(60000);assert(agree()==7)
-- New equipment voids the answers: the signs leave at once, then the new ones arrive.
local read,link=GetInventoryItemID,GetInventoryItemLink
GetInventoryItemID=function(u,k) if k==16 then return 17068 end;return read(u,k) end
GetInventoryItemLink=function(u,k) if k==16 then return mockItem(17068) end;return link(u,k) end
mockEvent("PLAYER_EQUIPMENT_CHANGED",16);advance();assert(not lit(),row(0))
mockDrain(60000);assert(agree()==7)
GetInventoryItemID,GetInventoryItemLink=read,link;mockEvent("PLAYER_EQUIPMENT_CHANGED",16);mockDrain(60000)
assert(row(0)=="- up same check")
-- Switched off, no sign is left, and none comes back until it is switched on.
S.bags.set(false);assert(not lit() and DeltaSimDB.bagMarks==false)
openBags(true);mockEvent("BAG_UPDATE_DELAYED");mockDrain(60000);assert(not lit())
S.bags.set(true);advance();assert(agree()==7 and row(0)=="- up same check")
-- A fight removes them before anything can move. A bag opened meanwhile shows none, then they return.
openBags();mockCombat=true;mockEvent("PLAYER_REGEN_DISABLED");assert(not lit())
calls=engineCalls
openBags();S.bags.refresh();mockEvent("BAG_UPDATE_DELAYED");for i=1,5 do advance() end;assert(not lit() and engineCalls==calls)
mockCombat=false;mockEvent("PLAYER_REGEN_ENABLED");mockDrain(60000);assert(agree()==7 and row(0)=="- up same check")
-- No bag open: nothing is even scheduled.
closeBags();S.bags.refresh();assert(not advance())
""")
    vm=session()
    vm.execute(LOGIN+AGREE+"""
-- Automatic comparisons off: only a piece compared by hand carries a sign.
DeltaSimDB.lootAuto=false
mockEvent("PLAYER_ENTERING_WORLD");mockDrain(60000)
local S=DeltaSim
openBags();SlashCmdList.DELTASIM("sacs");mockDrain(60000);S.loot.pick=nil
local before=row(0)
S.loot.select(S.loot.bags[4]);mockDrain(60000)
assert(before=="- - - -" and row(0)=="- - - check" and agree(),before.." > "..row(0))
S.changed("x");for i=1,3 do advance() end;assert(not lit(),row(0))
""")
    print("Bag signs at level 60: they follow the answers, moves, new gear, combined bags, fights and the switch, no fight simulated for them OK")

def bank(coming=False):
    vm=session(client=("nextBank=true;" if coming else "")+CLIENT)
    vm.execute(LOGIN+AGREE+"""
mockBags[6]={mockItem(17068),mockItem(8250),mockItem(19120)};mockBags[7]={mockItem(9492),mockItem(12590),mockItem(17068)}
mockEvent("PLAYER_ENTERING_WORLD");mockDrain(60000)
local S=DeltaSim
bankPage(1);mockEvent("BANKFRAME_OPENED");openBags(true);mockDrain(60000)
assert(agree()==11 and signs()["6/1"]=="up" and signs()["6/2"]=="-" and signs()["7/1"]=="check" and row(0)=="up - same check")
-- The second page deals the same buttons to other slots. Its signs are right in the same instant.
local calls=engineCalls
bankPage(2);assert(agree()==9 and signs()["7/3"]=="up" and signs()["7/2"]=="same" and not signs()["6/1"])
bankPage(1);assert(agree()==11 and signs()["6/1"]=="up" and engineCalls==calls)
-- They stay: what the client writes on each slot is not taken for another addon.
for i=1,3 do advance() end;assert(agree()==11 and signs()["6/1"]=="up" and signs()["7/1"]=="check" and S.bags.told():find("slots 11+0",1,true),S.bags.told())
S.bags.set(false);assert(not lit());S.bags.set(true);advance();assert(agree()==11)
closeBank();mockEvent("BANKFRAME_CLOSED");mockDrain(60000);assert(agree()==7 and not S.bags.lastError)
""")
    print("Bank signs%s: every page, together with the bags, gone when it closes OK"%(", client 1.60.2" if coming else ""))

def untaught():
    """What a class can never learn says nothing: the game writes it in red. What nobody knows says that it is unread."""
    # Class and kind for the client, then who may be told that the catalog does not have it.
    kinds={"dagger":(2,15,"ROGUE MAGE"),"two-handed sword":(2,8,"PALADIN"),"staff":(2,10,"MAGE"),"mail":(4,3,"PALADIN"),"plate":(4,4,"PALADIN"),"leather":(4,2,"PALADIN ROGUE"),"cloth":(4,1,"PALADIN ROGUE MAGE"),"libram":(4,7,"PALADIN"),"shield":(4,6,"PALADIN"),"ring":(4,0,"PALADIN ROGUE MAGE")}
    for token in ("PALADIN","ROGUE","MAGE"):
        vm=classes.session(token,42)
        for name,(group,kind,who) in kinds.items():
            told=vm.eval('''(function() C_Item=C_Item or {};C_Item.GetItemInfoInstant=function(id) return id,"","","INVTYPE_CHEST",1,%d,%d end;return tostring(DeltaSim.facts.taught("item:9999999")) end)()'''%(group,kind))
            assert told==("true" if token in who.split() else "false"),"%s, %s: %s"%(token,name,told)
        assert vm.eval('(function() C_Item.GetItemInfoInstant=function() error("refused") end;return DeltaSim.facts.taught("item:1")==nil end)()')
    print("A dagger for a Paladin, plate for a Rogue: no word about the database OK")
def bag_addons():
    """The same signs on the slots of Bagnon, BetterBags and ElvUI, and none on what is not in the player's own bags."""
    for kind in ("bagnon","betterbags","elvui","elvui-first"):
        vm=session(client=("elvFirst=true;" if kind=="elvui-first" else "")+CLIENT)
        vm.globals().style=kind
        vm.execute(LOGIN+AGREE+"""
local info=C_Container.GetContainerItemInfo
C_Container.GetContainerItemInfo=function(bag,slot)
 local link=C_Container.GetContainerItemLink(bag,slot)
 return link and {hyperlink=link,stackCount=1,iconFileID=tonumber(link:match("item:(%d+)"))}
end
hear();otherAddon(style)
local S=DeltaSim
local function fine() assert(not S.bags.lastError and not S.auto.lastError,S.bags.lastError or S.auto.lastError) end
-- Its slots are drawn while the window is closed: nothing is computed, nothing is lit.
redraw();for i=1,3 do advance() end;assert(engineCalls==0);fine()
mockEvent("PLAYER_ENTERING_WORLD")
openOther();assert(not lit() and engineCalls==0)
mockDrain(60000);fine();assert(agree()==7 and row(0)=="up - same check" and row(1)=="- - up",row(0).." | "..row(1))
assert(S.bags.told()=="slots 0+7, signs 4",S.bags.told())
-- The buttons of the bag bar count their free slots with the same function: they are no slots.
local bar={IsBackpack=function() return false end,GetBagID=function() return 0 end,GetID=function() return 1 end,IsVisible=function() return true end,IsShown=function() return true end};SetItemButtonCount(bar,12)
S.bags.refresh();for i=1,3 do advance() end;assert(S.bags.told()=="slots 0+7, signs 4",S.bags.told())
local ears0=0;for _ in pairs(ears) do ears0=ears0+1 end
-- Closed then opened again with nothing moved: lit in the image after, with no fight simulated for it.
local calls=engineCalls
for i=1,3 do closeOther();S.bags.refresh();advance();openOther();advance();assert(agree()==7 and row(0)=="up - same check") end
-- A piece that moves takes its sign along.
mockBags[0][1],mockBags[0][2]=mockBags[0][2],mockBags[0][1]
redraw();mockEvent("BAG_UPDATE_DELAYED");advance();assert(row(0)=="- up same check",row(0));mockDrain(60000);assert(agree()==7)
-- A fight: the signs leave, a window opened meanwhile stays bare, and closed until the end it finds them when it opens.
mockCombat=true;mockEvent("PLAYER_REGEN_DISABLED");assert(not lit())
closeOther();openOther();redraw();for i=1,5 do advance() end;assert(not lit())
closeOther();mockCombat=false;mockEvent("PLAYER_REGEN_ENABLED");mockDrain(60000)
openOther();advance();assert(agree()==7 and row(0)=="- up same check",row(0))
-- Off and on.
S.bags.set(false);advance();assert(not lit());closeOther();openOther();advance();assert(not lit())
S.bags.set(true);advance();assert(agree()==7 and lit());fine()
-- The bags of another character in the same slots: neither the arrow of the first piece nor any other on what is not his.
if style=="bagnon" then
 closeOther();openOther({["0/2"]=mockItem(19120),["0/3"]=mockItem(9492),["1/3"]=mockItem(17068,1897)});advance()
 local s=signs();assert(s["0/2"]=="-" and s["0/3"]=="-" and s["1/3"]=="-" and s["0/4"]=="check",row(0).." | "..row(1))
else
 redraw({["0/2"]=mockItem(19120),["0/3"]=mockItem(9492)});advance()
 local s=signs();assert(s["0/2"]=="-" and s["0/3"]=="-" and s["0/4"]=="check" and s["1/3"]=="up",row(0).." | "..row(1))
end
-- He gains a level while the bags are open: the links of the client change, the addon keeps those of its last drawing.
if style=="bagnon" then
 openOther();advance();assert(agree()==7)
 for b in pairs(foreign) do if b.info and b.info.hyperlink then b.info.hyperlink=b.info.hyperlink..":59" end end
 S.bags.refresh();advance();assert(agree()==7 and lit())
end
-- One listener for the window, whatever the number of times it opened.
local n=0;for f in pairs(ears) do if f.scripts.OnShow then n=n+1 end end;assert(n==1,n)
fine()
""")
    print("Bag signs in Bagnon, BetterBags and ElvUI: opened, closed, moved, in a fight, another character OK")

def leveling():
    vm=session(27)
    vm.execute(AGREE+"""
worn={[16]=776,[17]=14151,[5]=2041,[8]=1121,[10]=1978,[11]=1156}
-- An uncertain one, a clear loss, a gain on an empty slot, another weapon type, the piece worn, one for later, casters only.
mockBags[0]={mockItem(273805),mockItem(4768),mockItem(252447),mockItem(16886),mockItem(1156),mockItem(8250),mockItem(118)}
openBags();login()
local S,V=DeltaSim,DeltaSim.verdict
assert(row(0)=="mixed - up check - - -" and agree()==7 and engineCalls==0,row(0))
-- The level that unlocks a piece brings its sign.
mockBags[0][6]=mockItem(720);mockBags[0][1]=mockItem(17068)
DeltaSimDB.talentString=DeltaSimPresets[3].code;DeltaSimDB.duration=15;DeltaSimDB.durationVariation=0
mockLevel=60;mockEvent("PLAYER_LEVEL_UP",60);mockEvent("BAG_UPDATE_DELAYED");mockDrain(200000);assert(agree()==7 and engineCalls>0)
""")
    print("Bag signs below level 60: gain, trade-off, another weapon type, later and loss, no fight OK")

def points():
    vm=session(token="HUNTER")
    vm.execute(AGREE+display.CLASS_LOGIN.replace("useEP or nil","true")+"""
local S=DeltaSim
assert(S.ep and engineCalls==0)
openBags();assert(agree()==4 and lit(),row(0))
""")
    print("Bag signs in points: the score answers OK")

def other_addons():
    # No bag frame at all, frames of another shape under the same names, and a client without hooks.
    for client in ("","ContainerFrame1=true;ContainerFrameCombinedBags={IsVisible=function() return true end};BankFrame=CreateFrame('Frame')",
            "ContainerFrame1={IsVisible=function() return true end,Items={{},{}}};BankFrame={BankPanel={IsVisible=function() return true end}};function hooksecurefunc() error('no') end;function ContainerFrame_GenerateFrame() end"):
        vm=session(client=client)
        vm.execute(LOGIN+"""
mockEvent("PLAYER_ENTERING_WORLD");mockDrain(60000)
local S=DeltaSim
S.bags.refresh();mockDrain(10);S.bags.set(false);S.bags.set(true);mockDrain(10)
assert(S.loot.bags[1].result.best and not S.auto.lastError)
for _,line in ipairs(printed) do assert(not line:find("Bags.lua",1,true),line) end
""")
    print("None of these frames, or others under the same names: no sign and no error OK")

GOAL="""
goal={place="Temple d’Atal’Hakkar",note="Dans tes quêtes",lines={
 {text="Dragon’s Call",where="Ombre d’Éranikus",amount="+38",tone="up"},
 {text="Eranikus de poche",amount="+27",tone="up"},
 {text="Capuche de la Moisson",where="Jammal’an le prophète",amount="+4",tone="same"},
 {text="Anneau d’Atal’alarion",done=true}}}
asked=0
DeltaSim.goals=DeltaSim.goals or {}
function DeltaSim.goals.tracked() asked=asked+1;return goal end
-- Places on a screen of 1365 by 768, as the client gives them, for the frames of DeltaSim.
function UIParent:GetWidth() return 1365 end
function UIParent:GetHeight() return 768 end
function UIParent:GetEffectiveScale() return 1 end
local create=CreateFrame
function CreateFrame(kind,name,...)
 local f=create(kind,name,...)
 function f:EnableMouse(on) self.mouse=on end
 if kind=="Frame" and name then
  local x,y,w,h,s=0,0,1,1,1
  local set=f.SetSize
  function f:SetSize(a,b) set(self,a,b);w,h=a,b end
  function f:SetScale(n) s=n end
  function f:GetScale() return s end
  function f:GetEffectiveScale() return s end
  function f:SetPoint(corner,parent,other,a,b)
   self.corner={corner,other,a,b}
   x=(corner:find("RIGHT") and 1365/s-w or 0)+(a or 0);y=(b or 0)
  end
  function f:GetLeft() return x end
  function f:GetRight() return x+w end
  function f:GetTop() return 768/s+y end
  function f:GetBottom() return 768/s+y-h end
  function f:StartMoving() assert(not self.dragged);self.dragged=true end
  function f:StopMovingOrSizing() self.dragged=nil end
  function f:SetUserPlaced(on) self.userPlaced=on end
  function f:SetFrameStrata(n) self.strata=n end
  -- Where the player lets it go, from the upper left of the screen.
  function f:leave(a,b) x=a/s;y=-b/s end
  f.strings={}
  function f:CreateFontString() local t=create("FontString");self.strings[#self.strings+1]=t;return t end
 end
 return f
end
function up() local f=DeltaSim.trackerFrame;assert(not DeltaSim.trackerError,DeltaSim.trackerError);return f~=nil and f:IsShown() end
function area() return DeltaSim.tracker.area end
-- What is written on the screen now, not what the goal says.
function words()
 local t={}
 for _,z in ipairs(DeltaSim.trackerFrame.strings) do if z.shown then t[#t+1]=(z.text:gsub("|cff%x%x%x%x%x%x",""):gsub("|r","")) end end
 return table.concat(t,"\\n")
end
"""

def tracker():
    vm=session()
    vm.execute(LOGIN+"""
-- The goals are written elsewhere. Without them nothing shows and nothing breaks.
mockEvent("PLAYER_ENTERING_WORLD");mockDrain(60000)
local S=DeltaSim
assert(not S.trackerFrame and not S.tracker.lastError);S.tracker.draw();S.tracker.set(false);S.tracker.set(true);assert(not S.trackerFrame)
local module=S.goals
S.goals=nil;S.tracker.draw();S.goals={};S.tracker.draw();S.goals={tracked=function() return nil end};S.tracker.draw();assert(not S.trackerFrame)
S.goals={tracked=function() error("broken") end};S.tracker.draw();assert(not S.trackerFrame and tostring(S.tracker.lastError):find("broken"))
S.goals=module
"""+GOAL+"""
S.tracker.draw();assert(up())
local f=S.trackerFrame
assert(f.strata=="LOW" and not f.mouse and area() and not area().scripts.OnUpdate and not f.scripts.OnUpdate)
local check="|TInterface\\\\AddOns\\\\DeltaSim\\\\Art\\\\tick.tga:14:14:0:0:64:64:0:64:0:64:200:192:178|t "
assert(words()=="Objectif DeltaSim\\nTemple d’Atal’Hakkar\\nDans tes quêtes\\nDragon’s Call  +38\\nOmbre d’Éranikus\\nEranikus de poche  +27\\nCapuche de la Moisson  +4\\nJammal’an le prophète\\n"..check.."Anneau d’Atal’alarion  obtenu",words())
-- Colours follow the answer, and a finished line is grey, with its check mark and its word.
local tone,native=S.native.tone,S.native
for _,c in ipairs((S.trackerLayout(goal))) do
 if c.k=="label" then
  if c.text:find("Dragon’s",1,true) then assert(c.color==native.ink and c.text:find("|cff"..tone.up.."+38|r",1,true) and c.shadow) end
  if c.text:find("Moisson",1,true) then assert(c.text:find("|cff"..tone.same.."+4|r",1,true)) end
  if c.text:find("obtenu",1,true) then assert(c.color~=native.ink and not c.text:find("|cff",1,true)) end
 end
end
-- By default: right side, at the height of the objectives of the game and on their left, clear of the minimap.
assert(f.corner[1]=="TOPRIGHT" and f.corner[3]==-257 and f.corner[4]==-240)
ObjectiveTrackerFrame={GetLeft=function() return 1000 end,GetEffectiveScale=function() return 1 end}
S.tracker.drawn=nil;S.tracker.draw();assert(f.corner[3]==-357,"bars on the right push the objectives, and this text with them")
ObjectiveTrackerFrame.GetLeft=function() return 20 end
S.tracker.drawn=nil;S.tracker.draw();assert(f.corner[3]==-14,"the player moved the objectives to the left: the place is free")
ObjectiveTrackerFrame=nil;S.tracker.drawn=nil;S.tracker.draw()
-- Nothing new, nothing drawn.
local n=0;local paint=S.paintTracker;S.paintTracker=function(...) n=n+1;return paint(...) end
mockEvent("BAG_UPDATE_DELAYED");mockEvent("PLAYER_EQUIPMENT_CHANGED",3);assert(n==0)
goal.lines[1].amount="+40";S.tracker.draw();assert(n==1 and up())
S.paintTracker=paint
-- Dragged, and found again at the next session, from the corner it is closest to.
area().scripts.OnDragStart(area());assert(f.dragged)
goal.lines[1].amount="+41";S.tracker.draw();assert(f.dragged,"a drawing does not take it from the hand")
f:leave(1100,300);area().scripts.OnDragStop(area())
local p=DeltaSimDB.trackerPoint
assert(not f.dragged and p[1]=="TOPRIGHT" and p[2]==1100+288-1365 and p[3]==-300 and f.userPlaced==false,serialize(p))
assert(f.corner[1]=="TOPRIGHT" and f.corner[3]==p[2] and f.corner[4]==-300)
area().scripts.OnDragStart(area());f:leave(40,500);area().scripts.OnDragStop(area())
p=DeltaSimDB.trackerPoint;assert(p[1]=="TOPLEFT" and p[2]==40 and p[3]==-500)
-- Windows at 80 %: the place on the screen stays the same.
DeltaSimDB.windowScale=.8;S.tracker.draw();assert(math.abs(f.corner[3]*f:GetScale()-40)<1e-9 and f:GetScale()==.8);DeltaSimDB.windowScale=nil;S.tracker.draw()
-- A click opens the goals, a right click puts this goal aside. The same goal stays aside after a reload.
local page;local go=S.essential.navigate;S.essential.navigate=function(i) page=i;return go(i) end
area().scripts.OnClick(area(),"LeftButton");assert(page==2 and S.frame:IsShown() and not S.lastDrawError);S.frame:Hide();S.essential.navigate=go
area().scripts.OnClick(area(),"RightButton");assert(not up() and printed[#printed]:find("quand tu en suis un autre",1,true))
S.tracker.draw();mockEvent("BAG_UPDATE_DELAYED");assert(not up())
goal.lines[2].done=true;S.tracker.draw();assert(not up(),"a piece obtained is not a new goal")
goal.lines[#goal.lines+1]={text="Autre pièce",amount="+3",tone="same"};S.tracker.draw();assert(not up(),"new numbers are not a new goal")
goal.place="Uldaman";S.tracker.draw();assert(up())
area().scripts.OnClick(area(),"RightButton");assert(not up());S.tracker.set(true);assert(up())
-- The switch.
S.tracker.set(false);assert(not up() and DeltaSimDB.tracker==false);S.tracker.draw();assert(not up());S.tracker.set(true);assert(up())
-- The goal is done or dropped, then another one is followed.
local kept=goal;goal=nil;S.tracker.draw();assert(not up());goal=kept;S.tracker.draw();assert(up())
area().scripts.OnClick(area(),"RightButton")
""")
    saved=display.logout(vm)
    vm=session()
    vm.globals().DeltaSimDB=vm.execute("return "+saved)
    vm.execute(GOAL+"""
goal.place="Uldaman";goal.lines={{text="Dragon’s Call",amount="+41",tone="up"},{text="Autre pièce"}}
mockEvent("ADDON_LOADED","DeltaSim");mockEvent("PLAYER_ENTERING_WORLD");mockDrain(60000)
local S=DeltaSim
S.read();S.tracker.draw();assert(not up(),"put aside before the reload")
goal.place="Zul’Farrak";S.tracker.draw();assert(up())
local f=S.trackerFrame;assert(f.corner[1]=="TOPLEFT" and f.corner[3]==40 and f.corner[4]==-500)
""")
    print("Tracker: content, colours, place, drag, saved place, click, put aside, switch, no goals module OK")

def tracker_reads():
    """The goal answers from what DeltaSim has read, a moment after the events of the game."""
    vm=session()
    vm.execute(LOGIN+GOAL+"""
local S,V=DeltaSim,DeltaSimDB
function S.goals.tracked()
 if not S.live then return end
 local mine={};for _,v in ipairs(S.loot.bags) do mine[v.id]=true end
 return {place="Cœur du Magma",lines={{text="Quick Strike Ring",amount="+14",tone="up",done=mine[18821]},{text="Eskhandar’s Pelt",amount="+5",tone="up",done=mine[18204]}}}
end
mockBags={[0]={mockItem(8250)},[1]={}}
-- At login the text comes back by itself, once the character is read.
mockEvent("PLAYER_ENTERING_WORLD");assert(not up() and not S.live)
mockDrain(60000);assert(S.live and up() and words():find("Quick Strike Ring  +14",1,true) and not words():find("obtenu",1,true),words())
-- Looted with the window closed: checked off as soon as the bags are read, not at the event after.
assert(not S.frame or not S.frame:IsShown())
mockBags[0][2]=mockItem(18821);mockEvent("BAG_UPDATE_DELAYED");mockDrain(60000)
assert(words():find("Quick Strike Ring  obtenu",1,true) and words():find("Eskhandar’s Pelt  +5",1,true),words())
-- A goal that breaks stops neither the reading of the character nor the comparisons.
S.goals.tracked=function() return {place={},lines={{text="x"}}} end
assert(S.read()==true and S.tracker.lastError);S.auto.lastError=nil
mockBags[0][3]=mockItem(17068);mockEvent("BAG_UPDATE_DELAYED");mockDrain(60000);assert(not S.auto.lastError and S.auto.cached("17068/0"))
""")
    # Automatic comparisons off: the bags stay unread, the character is enough.
    vm=session()
    vm.execute(LOGIN+GOAL+"""
local S=DeltaSim
DeltaSimDB.lootAuto=false
function S.goals.tracked() return S.live and goal or nil end
mockEvent("PLAYER_ENTERING_WORLD");S.read();assert(up())
""")
    print("Tracker after a login and after a loot, from what DeltaSim reads; a broken goal stops nothing OK")

def tracker_fight():
    vm=session()
    vm.execute(LOGIN+GOAL+"""
mockEvent("PLAYER_ENTERING_WORLD");mockDrain(60000)
local S=DeltaSim
assert(up() and asked>0)
local f=S.trackerFrame
-- In a fight the text stays, the mouse goes through it, and nothing is read or drawn before the end.
area().scripts.OnDragStart(area())
mockCombat=true;mockEvent("PLAYER_REGEN_DISABLED")
assert(up() and not f.dragged and area().mouse==false)
local n=asked;local before=f.corner
goal.lines[1].amount="+99";S.tracker.draw();mockEvent("BAG_UPDATE_DELAYED");mockEvent("PLAYER_EQUIPMENT_CHANGED",3)
area().scripts.OnClick(area(),"RightButton");area().scripts.OnClick(area(),"LeftButton");area().scripts.OnDragStart(area());for i=1,20 do advance() end
assert(asked==n and up() and not f.dragged and f.corner==before and not (S.frame and S.frame:IsShown()))
mockCombat=false;mockEvent("PLAYER_REGEN_ENABLED");assert(asked>n and up() and area().mouse==true)
-- The loot window and the list of pieces to wear open on this side. The text leaves them the place.
DeltaSimDB.trackerPoint=nil;S.tracker.drawn=nil;S.tracker.draw()
mockStart(1,mockItem(17068),40);for i=1,40 do advance() end
assert(S.rollFrame:IsShown() and not up())
goal.lines[1].amount="+12";S.tracker.draw();assert(not up())
mockEnd(1);for i=1,40 do advance() end;assert(not S.rollFrame:IsShown() and up())
-- Placed elsewhere by the player, it has no reason to leave.
DeltaSimDB.trackerPoint={"TOPLEFT",40,-500};S.tracker.drawn=nil;S.tracker.draw()
mockStart(2,mockItem(17068),40);for i=1,40 do advance() end;assert(S.rollFrame:IsShown() and up());mockEnd(2)
""")
    # Very long names, five lines at most, and no text out of its box.
    vm.execute("""
goal={place=("Profondeurs de Rochenoire "):rep(3),note=("Une note bien trop longue "):rep(4),lines={}}
for i=1,7 do goal.lines[i]={text=("Épaulières d’écailles "):rep(3),where=("Général Angerforge "):rep(4),amount="+123",tone=i%2==0 and "none" or "up",done=i==5} end
DeltaSim.tracker.draw();assert(up())
local list,w,h=DeltaSim.trackerLayout(goal)
local hits,last=0,0
for _,c in ipairs(list) do
 assert(c.x>=0 and c.y>=0 and c.x+c.w<=w+.01 and c.y+c.h<=h+.01,c.k)
 if c.k=="hit" then hits=hits+1 elseif c.k=="label" then assert(c.y>=last-.01,"lines overlap");last=c.y+c.h-2.01 end
end
assert(hits==1 and select(2,words():gsub("+123",""))==4 and words():find("obtenu",1,true))
""")
    if ui.FONTS:
        bind(vm)
        ui.draw(None,"ingame-objectif-long",strict=True,commands=list(vm.eval("(DeltaSim.trackerLayout(goal))").values()),dims=(288,vm.eval("select(3,DeltaSim.trackerLayout(goal))")),scale=2)
    print("Tracker in a fight, beside the small windows and with the longest texts OK")

def bind(vm):
    g=vm.globals();ui.l,ui.g,ui.s=vm,g,g.DeltaSim

def plain_width(text):
    """Six units a letter and the pictures at their size: enough to see where a line ends."""
    return sum(q.w if isinstance(q,ui.Inline) else 6*len(q) for q,_ in ui.spans(text or "","#FFFFFF"))

def tooltips():
    vm=session()
    g=vm.globals();g.mockWidth=plain_width
    vm.execute(LOGIN+"""
DeltaSimDB.duration=15
mockBags[1]={mockItem(15063),mockItem(12590),mockItem(13965)}
mockEvent("PLAYER_ENTERING_WORLD");mockDrain(60000)
local tip=GameTooltip
function words(i) local l=tip.lines[i];return l and (l.text:gsub("|T.-|t ?",""):gsub("|cff%x%x%x%x%x%x",""):gsub("|r","")) end
-- Never seen before: the places are held from the first moment, and the price of another addon comes below.
tip:hover(mockItem(19019),"GetLootItem")
assert(tip:NumLines()==6 and words(4)=="Calcul en cours…" and words(5)=="" and words(6)=="Combats simulés avec tes réglages",tip:body())
local wide=mockWidth(tip.lines[5].text)
tip:AddLine("Prix à l’hôtel des ventes")
local grew
for i=1,60000 do
 local busy=advance()
 assert(tip.lines[1].text=="Native item" and tip.lines[2].text=="Other addon" and tip.lines[7].text=="Prix à l’hôtel des ventes","only our lines change")
 assert(not DeltaSim.auto.lastTipError,DeltaSim.auto.lastTipError)
 if words(4):find("Estimation en cours",1,true) then grew=true end
 if not busy then break end
end
-- The answer, its gauge and its precision took the places that were held. The other hand came after the price.
assert(grew and words(3)=="" and words(5)=="" and words(6):find("^À [%d,]+ DPS près, avec tes réglages$"),tip:body())
-- One line a hand, with the picture of the weapon that it holds.
for _,i in ipairs({4,8}) do assert(words(i):find(" DPS$") and tip.lines[i].text:find("|TInterface\\\\Icons",1,true),tip:body()) end;assert(tip:NumLines()==8,tip:body())
-- Another addon rewrites one of ours: from then on none of them is touched.
tip:hover(mockItem(18814),"GetLootItem");tip.lines[4]:SetText("Réécrit ailleurs");mockDrain(60000)
assert(words(4)=="Réécrit ailleurs" and words(6)=="Combats simulés avec tes réglages")
-- A tie keeps the same three lines, and Shift gives the details then takes them back.
tip:hover(mockItem(15063))
assert(words(4)=="Pareil" and words(6)=="Aucun écart de DPS, avec tes réglages" and tip:NumLines()==6,tip:body())
function IsShiftKeyDown()return true end
mockEvent("MODIFIER_STATE_CHANGED","LSHIFT",1);assert(mockTold(tip:body(),"Pareil") and not mockTold(tip:body(),"combats") and tip:NumLines()>6,tip:body())
function IsShiftKeyDown()return false end
mockEvent("MODIFIER_STATE_CHANGED","LSHIFT",0);for i=7,tip:NumLines() do assert(tip.lines[i].text=="") end
-- A followed piece says so after the precision.
DeltaSim.insights.toggle(15063);assert(words(6)=="Aucun écart de DPS, avec tes réglages   Suivie",tip:body());DeltaSim.insights.toggle(15063)
""")
    # Every number ends where the gauge ends, whatever the length of the words.
    for item in (17068,8250,18821,9492,12590,13965):
        vm.execute("GameTooltip:hover(mockItem(%d))"%item)
        lines=vm.eval("GameTooltip:body()").split("\n")
        gauge=[t for t in lines if "native.tga:10:" in t]
        assert len(gauge)==1 and lines[2]==gauge[0],lines
        end=plain_width(gauge[0])
        numbers=[t for t in lines if t.endswith("DPS|r")]
        assert numbers and all(end-1.01<=plain_width(t)<=end+1 for t in numbers),(end,[plain_width(t) for t in numbers],lines)
        assert abs(plain_width(lines[0])-end)<=1,"the thin line has the width of the gauge"
    # A client that cannot measure: the number follows the words.
    g.mockWidth=None
    vm=session();vm.execute(LOGIN+'DeltaSimDB.duration=15;mockEvent("PLAYER_ENTERING_WORLD");mockDrain(60000);GameTooltip:hover(mockItem(17068))')
    first=vm.eval("GameTooltip:body()").split("\n")[1]
    assert "|r   |cff" in first and "spacer" not in first
    # Drawn like the game does: files, places in the atlas and tints are checked by ui.Inline.
    if ui.FONTS:pictures()
    print("Tooltips: places held while waiting, only our own lines, numbers aligned on the gauge, tie, details and favourite OK")

QUALITY={0:"#9D9D9D",1:"#FFFFFF",2:"#1EFF00",3:"#5CA4FF",4:"#C58BFF",5:"#FF8000"}
def shot(vm,item,shift=False,suffix=0):
    """A piece of the bags, with the answer that was ready before the hover."""
    g=vm.globals();g.link=vm.eval("mockItem(%d,0,%d)"%(item,suffix) if suffix else "mockItem(%d)"%item)
    vm.execute("function IsShiftKeyDown()return %s end;GameTooltip:hover(link)"%str(shift).lower())
    v=vm.eval("DeltaSim.loot.parse(link)");slot=vm.eval("DeltaSimProfiles.slotNames")[v.slots[1]]
    lines=vm.eval("GameTooltip:body()").split("\n");vm.execute("GameTooltip:Hide()")
    while lines and not lines[-1]:lines.pop()
    word=vm.eval("DeltaSim.texts['weapon.%s']"%v.info.wt) if v.info.wt else ""
    return ui.tooltip(v.name,QUALITY[v.info.q],[(slot,(word or "").capitalize())],lines)
def sheet(name,rows,gap=24,ground="#2A3438"):
    from PIL import Image
    wide=max(sum(t.width+gap for t in r) for r in rows)+gap;tall=sum(max(t.height for t in r)+gap for r in rows)+gap
    out=Image.new("RGB",(wide,tall),ground);y=gap
    for r in rows:
        x=gap
        for t in r:out.paste(t,(x,y));x+=t.width+gap
        y+=max(t.height for t in r)+gap
    ui.Path("apercus").mkdir(exist_ok=True);out.save("apercus/%s.png"%name)
def bag_picture(vm,name,title,columns):
    """The slots of the game, 37 wide and 5 apart, with the signs where the addon put them."""
    from PIL import Image,ImageDraw
    from glyphs import glyph
    scale,size,step=3,37,42
    slots=[(bag,slot,vm.eval("mockBags[%d][%d]"%(bag,slot))) for bag in (0,1) for slot in range(1,vm.eval("#(mockBags[%d] or {})"%bag)+1)]
    rows=-(-len(slots)//columns)
    img=Image.new("RGB",((columns*step+24)*scale,(rows*step+52)*scale),"#17130F");p=ImageDraw.Draw(img)
    p.rectangle((0,0,img.width-1,img.height-1),outline="#6E5F43",width=2*scale)
    p.text((img.width/2,20*scale),title,font=ui.letters(13*scale),anchor="mm",fill="#FFD21A")
    signs=vm.eval("signs()")
    for i,(bag,slot,link) in enumerate(slots):
        x,y=(14+i%columns*step)*scale,(40+i//columns*step)*scale
        vm.globals().link=link
        v=vm.eval("DeltaSim.loot.parse(link)")
        p.rectangle((x,y,x+size*scale-1,y+size*scale-1),"#0C0A08",outline="#3A332A",width=scale)
        if v:
            img.paste(glyph(size*scale,v.info.kind,v.info.wt or "",v.id,False).resize((size*scale,)*2),(x,y))
            p.rectangle((x,y,x+size*scale-1,y+size*scale-1),outline=QUALITY[v.info.q],width=2*scale)
        face=signs["%d/%d"%(bag,slot)]
        if face!="-":
            t=vm.execute("for b,t in pairs(textures) do if b:IsVisible() and b.bagID==%d and b.id==%d and t.shown then return t end end"%(bag,slot))
            box=[round(t.crop[k]*1024) for k in (1,3,2,4)]
            assert t.point[1]=="TOPRIGHT" and t.point[3]=="TOPRIGHT"
            tile=ui.inline("|TInterface/AddOns/DeltaSim/Art/native.tga:%d:%d:0:0:1024:1024:%d:%d:%d:%d:255:255:255|t"%(t.h,t.w,box[0],box[2],box[1],box[3])).picture(scale)
            img.paste(tile,(x+(size-t.w+t.point[4])*scale,y-t.point[5]*scale),tile)
    ui.Path("apercus").mkdir(exist_ok=True);img.save("apercus/%s.png"%name)
def pictures():
    vm=session();vm.globals().mockWidth=ui.game_width
    vm.execute(LOGIN+"""
-- The shoulders of the preset wait in the bags, a weaker pair is worn.
better=DeltaSimPresets[3].gear[3]
local read,link=GetInventoryItemID,GetInventoryItemLink
GetInventoryItemID=function(u,k) if k==3 then return 8250 end;return read(u,k) end
GetInventoryItemLink=function(u,k) if k==3 then return mockItem(8250) end;return link(u,k) end
mockBags[0]={mockItem(17068),mockItem(15063),mockItem(18821),mockItem(9492),mockItem(118),mockItem(better),mockItem(12590),mockItem(19019)}
mockBags[1]={mockItem(13965),mockItem(18814),mockItem(118),mockItem(10108)}
mockEvent("PLAYER_ENTERING_WORLD");mockDrain(60000);SlashCmdList.DELTASIM("contexte donjon");mockDrain(200000)
openBags(true)
""")
    bag_picture(vm,"ingame-sacs","Sac à dos",4)
    sheet("ingame-infobulles",[[shot(vm,vm.eval("better")),shot(vm,17068),shot(vm,18821)],[shot(vm,18814),shot(vm,9492),shot(vm,15063)]])
    sheet("ingame-infobulles-maj",[[shot(vm,17068,True),shot(vm,9492,True)]])
    # The followed goal on a bright landscape, where text is hardest to read.
    from PIL import Image,ImageFilter
    vm.execute(GOAL+"DeltaSim.tracker.draw();assert(up())");bind(vm)
    high=vm.eval("select(3,DeltaSim.trackerLayout(goal))")
    ground=Image.radial_gradient("L").resize((288*2,high*2)).filter(ImageFilter.GaussianBlur(20))
    ground=Image.merge("RGB",[ground.point(lambda v,a=a,b=b:int(a+(b-a)*v/255)) for a,b in ((150,64),(196,110),(170,92))])
    ui.draw(None,"ingame-objectif",strict=True,commands=list(vm.eval("(DeltaSim.trackerLayout(goal))").values()),dims=(288,high),scale=2,ground=ground)
    vm=progression.session(27);vm.globals().mockWidth=ui.game_width
    vm.execute("""worn={[16]=776,[17]=14151,[5]=2041,[8]=1121,[10]=1978,[11]=1156,[12]=6332}
mockBags[0]={mockItem(1935),mockItem(720),mockItem(252447),mockItem(8250),mockItem(4768)};login()""")
    sheet("ingame-infobulles-27",[[shot(vm,1935),shot(vm,252447)],[shot(vm,720),shot(vm,8250),shot(vm,4768)]])

if __name__=="__main__":
    import parallel
    parallel.run("ingame",[("bank",(True,))]+[(n,()) for n in ("level_sixty","bank","bag_addons","untaught","leveling","points","other_addons","tooltips","tracker","tracker_reads","tracker_fight")])
    print("In the game: tooltips, bags and tracker OK")
