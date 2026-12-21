local function findModel() for _,f in ipairs(mockFrames) do if f.kind=="DressUpModel" then return f end end end
local S,M=DeltaSim,DeltaSimProfiles
S.restore()
clickAt(190,566);assert(S.tab==1 and S.editSlot)
local original=S.live.gear[16]
local function find(pred)
 for _,f in ipairs(mockFrames) do if f.shown and f.kind=="Button" and pred(f) then return f end end
 error("Missing tooltip hit region")
end
local create=CreateFrame
local private={}
local width=1920
local oldWidth=UIParent.GetWidth
function UIParent:GetWidth()return width end
function UIParent:GetEffectiveScale()return 1 end
local function tip()
 local t={scale=1,span=315}
 function t:SetOwner(b)self.owner=b end
 function t:Hide()
  self.shown=false
  if self==GameTooltip then ShoppingTooltip1:Hide();ShoppingTooltip2:Hide() end
 end
 function t:IsShown()return self.shown end
 function t:IsOwned(b)return self.owner==b end
 function t:Show()self.shown=true end
 function t:SetScale(scale)self.scale=scale end
 function t:GetWidth()return self.span end
 function t:GetHeight()return 412 end
 function t:GetLeft()return self.x or 480 end
 function t:GetRight()return self:GetLeft()+self.span*self.scale end
 function t:ClearAllPoints()self.x=nil end
 function t:SetPoint(point,b,relative,x,y)
  self.x=(relative=="TOPRIGHT" and b:GetRight() or b:GetLeft())+x*self.scale
  if point=="TOPRIGHT" then self.x=self.x-self.span*self.scale end
  self.x=math.max(0,math.min(self.x,width-self.span*self.scale))
 end
 function t:ClearLines()self.text=nil;self.id=nil;self.slot=nil end
 function t:NumLines()return (self.id or self.slot) and 1 or 0 end
 function t:SetText(s)self.text=s end
 function t:AddLine(s)self.text=s end
 function t:SetItemByID(id)
  self.id=id
  -- With automatic comparison, the client can anchor two worn items side by side.
  -- Re-anchoring only the first at the primary tip puts it on top of the second.
  if self.supportsItemComparison then
   ShoppingTooltip2:SetPoint("TOPLEFT",self,"TOPRIGHT",5,0)
   ShoppingTooltip1:SetPoint("TOPLEFT",ShoppingTooltip2,"TOPRIGHT",5,0)
   ShoppingTooltip1:Show();ShoppingTooltip2:Show()
  end
 end
 function t:SetHyperlink(link)
  self.link=link
  self:SetItemByID(tonumber(link:match("item:(%d+)")))
 end
 function t:SetSpellByID(id)self.spell=id;self.id=id end
 function t:SetInventoryItem(u,k)assert(u=="player");self.slot=k end
 return t
end
GameTooltip,ShoppingTooltip1,ShoppingTooltip2=tip(),tip(),tip()
GameTooltip.supportsItemComparison=true
function CreateFrame(kind,name,parent,template)
 if kind=="GameTooltip" and template=="GameTooltipTemplate" then
  local t=tip();private[#private+1]=t;_G[name]=t;return t
 end
 return create(kind,name,parent,template)
end
local function locate(f,x)
 f.GetEffectiveScale=function()return 1 end
 f.GetLeft=function()return x end
 f.GetRight=function()return x+70 end
end
local function checkPair(slot,id)
 assert(not (ShoppingTooltip1.shown and ShoppingTooltip2.shown and
   ShoppingTooltip1:GetLeft()<ShoppingTooltip2:GetRight() and ShoppingTooltip2:GetLeft()<ShoppingTooltip1:GetRight()),
   "overlapping Equipped tooltips")
 assert(not ShoppingTooltip1.shown and not ShoppingTooltip2.shown and not GameTooltip.shown)
 assert(#private==2 and private[1].shown and private[2].shown)
 assert(private[1].id==id and private[2].slot==slot)
 assert(private[1]:GetRight()<private[2]:GetLeft() or private[2]:GetRight()<private[1]:GetLeft())
end
-- Repeat the complete bag → try on → character hover sequence for two-slot items.
S.editSlot=nil
local oldDuration=DeltaSimDB.duration
DeltaSimDB.duration=15
for _,case in ipairs({{1,1,16},{1,2,17},{2,2,12},{4,1,13}}) do
 SlashCmdList.DELTASIM("sacs")
 local item=S.loot.bags[case[1]]
 clickAt(100,233+(case[1]-1)*51);mockFinish()
 clickAt(928,350+(case[2]-1)*73);mockFinish()
 assert(S.tab==1 and S.sheet.gear[case[3]]==item.id)
 local cell=find(function(b)return b.itemID==item.id and b.slot==case[3] end)
 for _,coords in ipairs({{1920,380},{1920,1810},{820,368},{660,260}}) do
  width=coords[1];locate(cell,coords[2])
  cell.scripts.OnEnter(cell);checkPair(case[3],item.id)
  cell.scripts.OnLeave(cell);assert(not private[1].shown and not private[2].shown)
 end
 width=1920;S.undo();S.Draw()
end
DeltaSimDB.duration=oldDuration
S.restore();S.Draw()
clickAt(190,566)
local f=find(function(b)return b.inventory==16 end)
f.scripts.OnEnter(f);assert(private[1].slot==16 and private[1].shown and not private[2].shown and not ShoppingTooltip1.shown)
f.scripts.OnLeave(f)
local ready,requested=false
C_Item={IsItemDataCachedByID=function()return ready end,RequestLoadItemDataByID=function(id)requested=id end}
f=find(function(b)return b.slot==16 and b.itemID~=original end)
locate(f,550)
f.IsMouseOver=function()return true end
f.scripts.OnEnter(f)
assert(requested==f.itemID and private[1].text and not private[1].id)
-- A late response cannot restore a stale pair once its button is hidden.
f.scripts.OnHide(f)
ready=true
mockEvent("ITEM_DATA_LOAD_RESULT",requested,true)
assert(not private[1].shown and not private[2].shown)
ready=false
f.scripts.OnEnter(f)
ready=true
mockEvent("ITEM_DATA_LOAD_RESULT",requested,true)
checkPair(16,requested)
-- A recycled button cannot leave either member of a pair behind.
S.page=2;S.Draw()
assert(not private[1].shown and not private[2].shown)
S.page=1;S.Draw()
assert(f.itemID==requested)
f.scripts.OnEnter(f);checkPair(16,requested)
f.scripts.OnLeave(f);assert(not private[1].shown and not private[2].shown)
f.scripts.OnClick(f,"RightButton")
assert(S.busy and S.tab==1 and S.sheet.gear[16]==requested and S.live.gear[16]==original)
while advance() do end
assert(S.results.dps>0 and S.results.elapsed>=0 and S.tab==1 and S.editSlot)
local model=findModel()
assert(model.unit=="player" and model.preview.MAINHANDSLOT=="item:"..requested)
model.scripts.OnMouseWheel(model,1);assert(model.zoom>0)
model.scripts.OnMouseDown(model,"RightButton");assert(model.zoom==0)
clickAt(186,560,"RightButton");assert(S.sheet.gear[16]==original)
clickAt(510,26);assert(S.sheet.gear[16]==requested)
clickAt(869,26);assert(S.sheet.gear[16]==original and not S.editSlot)
clickAt(186,560)
S.mode=2;S.Draw()
f=find(function(b)return b.spellID and not b.itemID end)
f.scripts.OnEnter(f);assert(GameTooltip.spell==f.spellID);f.scripts.OnLeave(f)
S.tab=4;S.Draw()
f=find(function(b)return b.itemID and DeltaSimCatalog.consumes[b.itemID] and not DeltaSimCatalog.items[b.itemID] end)
f.scripts.OnEnter(f);assert(GameTooltip.id==f.itemID);f.scripts.OnLeave(f)
CreateFrame=create;UIParent.GetWidth=oldWidth;UIParent.GetEffectiveScale=nil
C_Item=nil;GameTooltip=nil;ShoppingTooltip1=nil;ShoppingTooltip2=nil;C_Container=nil
S.restore();S.tab=1;S.mode=1
print("Bag to character, dual slots, automatic comparison, narrow screens, asynchronous tooltips and undo OK")
