-- The native tooltips of a piece on trial and of the worn one: from the bags to the character, on every width of
-- screen, while the client loads the item, and on a button that changes its item.
local function findModel() for _,f in ipairs(mockFrames) do if f.kind=="DressUpModel" then return f end end end
local S,M,T=DeltaSim,DeltaSimProfiles,DeltaSim.texts
local W,E,R=S.workshop,S.essential,S.workshop.rooms.pieces
S.restore();DeltaSimDB.lootAuto=false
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
 function t:SetScript(name,fn)self.script=self.script or {};self.script[name]=fn end
 function t:SetItemByID(id)
  self.id=id;self.info={getterName="GetItemByID"}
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
 function t:SetSpellByID(id)self.spell=id;self.id=id;self.info={getterName="GetSpellByID"} end
 function t:GetPrimaryTooltipInfo()return self.info end
 function t:SetInventoryItem(u,k)assert(u=="player");self.slot=k end
 return t
end
GameTooltip,ShoppingTooltip1,ShoppingTooltip2=tip(),tip(),tip()
GameTooltip.supportsItemComparison=true
-- The client rewrites its own tooltips with this script, that the template does not carry.
function GameTooltip_OnUpdate() end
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
local oldDuration=DeltaSimDB.duration
DeltaSimDB.duration=15
for _,case in ipairs({{1,16},{1,17},{2,12},{4,13}}) do
 SlashCmdList.DELTASIM("sacs")
 local item=S.loot.bags[case[1]]
 S.loot.select(item);mockFinish();S.Draw()
 if S.essentialModel().selected.focus.slot~=case[2] then press(T["items.also"].."   ·   "..M.slotNames[case[2]]) end
 press(T["items.numbers"]);mockDrain(60000)
 assert(E.page==5 and W.room=="pieces" and R.slot==case[2] and S.sheet.gear[case[2]]==item.id and S.live.gear[case[2]]~=item.id)
 local cell=find(function(b)return b.itemID==item.id and b.slot==case[2] and b.w==50 end)
 for _,coords in ipairs({{1920,380},{1920,1810},{820,368},{660,260}}) do
  width=coords[1];locate(cell,coords[2])
  cell.scripts.OnEnter(cell);checkPair(case[2],item.id)
  cell.scripts.OnLeave(cell);assert(not private[1].shown and not private[2].shown)
 end
 width=1920;press(T["work.undo"]);assert(S.sheet.gear[case[2]]==S.live.gear[case[2]])
end
DeltaSimDB.duration=oldDuration
S.restore();E.lab("pieces",16);S.Draw();mockDrain(60000);S.Draw()
local f=find(function(b)return b.inventory==16 end)
f.scripts.OnEnter(f);assert(private[1].slot==16 and private[1].shown and not private[2].shown and not ShoppingTooltip1.shown)
f.scripts.OnLeave(f)
local ready,asked=false,{}
C_Item={IsItemDataCachedByID=function()return ready end,RequestLoadItemDataByID=function(id)asked[id]=true end}
f=find(function(b)return b.slot==16 and b.itemID~=original and b.x>660 end)
local requested=f.itemID
locate(f,550)
f.IsMouseOver=function()return true end
f.scripts.OnEnter(f)
assert(asked[requested] and private[1].text and not private[1].id)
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
-- A recycled button cannot leave either member of a pair behind. The mouse still over it reads the new piece.
R.first=8;S.Draw()
assert(f.itemID~=requested);checkPair(16,f.itemID)
f.IsMouseOver=function()return false end
R.first=1;S.Draw()
assert(f.itemID==requested and not private[1].shown and not private[2].shown)
f.scripts.OnEnter(f);checkPair(16,requested)
f.scripts.OnLeave(f);assert(not private[1].shown and not private[2].shown)
-- One click tries the piece on the preview of the character, and never on the character itself.
f.scripts.OnClick(f,"LeftButton")
assert(S.busy and S.sheet.gear[16]==requested and S.live.gear[16]==original)
mockDrain(60000)
assert(S.results.dps>0 and S.results.elapsed>=0 and S.results.gain and E.page==5)
local model=findModel()
assert(model.unit=="player" and model.preview.MAINHANDSLOT=="item:"..requested)
model.scripts.OnMouseWheel(model,1);assert(model.zoom>0)
model.scripts.OnMouseDown(model,"RightButton");assert(model.zoom==0)
press(T["work.undo"]);assert(S.sheet.gear[16]==original)
W.change(function(b) M.equip(b,16,requested) end);press(T["home.restore"]);assert(S.sheet.gear[16]==original and not W.trying())
-- Three pieces of an outfit that the client did not know answer together: the character is dressed again once.
ready=false;asked={}
local drawn,draw=0,S.Draw
W.change(function(b) M.equip(b,16,requested);b.gear[1],b.gear[5]=278488,280879 end);S.stop()
assert(asked[requested] and asked[278488] and asked[280879] and model:IsShown())
S.Draw=function() drawn=drawn+1;return draw() end
ready=true;for id in pairs(asked) do mockEvent("ITEM_DATA_LOAD_RESULT",id,true) end
S.bench.close();assert(drawn==0);advance();S.Draw=draw;assert(drawn==1,drawn)
W.reset();mockDrain(60000)
-- A potion too.
W.enter("prep");W.rooms.prep.part="drink";S.Draw()
f=find(function(b)return b.itemID and DeltaSimCatalog.consumes[b.itemID] and not DeltaSimCatalog.items[b.itemID] end)
f.scripts.OnEnter(f);assert(private[1].id==f.itemID and not GameTooltip.shown);f.scripts.OnLeave(f)
-- The effect of an item arrives late too: only the tooltip of the piece itself is written again, with what DeltaSim adds.
assert(private[1].script.OnUpdate==GameTooltip_OnUpdate and not private[2].script)
W.enter("pieces");R.pick(16,"item");mockFinish();S.Draw()
f=find(function(b)return b.itemID and b.nativeTip and b.nativeTip~="" and not b.inventory and DeltaSimCatalog.items[b.itemID] end)
if f then
 f.scripts.OnEnter(f)
 local piece=private[1];local words=piece.text
 assert(piece.id==f.itemID and words and piece.info.rebuildPostCall)
 piece:ClearLines();piece.id=f.itemID;piece.info.rebuildPostCall(piece);assert(piece.text==words and piece.shown)
 f.scripts.OnLeave(f)
end
assert(f,"no piece with a tooltip of ours")
-- The description of a talent arrives late: the client writes it again, and what DeltaSim says of it stays.
W.enter("talents");S.Draw()
f=find(function(b)return b.spellID and b.nativeTip and b.nativeTip~="" end)
f.scripts.OnEnter(f)
local own=private[1]
local said=own.text
assert(own.spell==f.spellID and said and not GameTooltip.shown)
own:ClearLines();own.id=f.spellID;own.info.rebuildPostCall(own);assert(own.text==said)
f.scripts.OnLeave(f)
own:ClearLines();own.info.rebuildPostCall(own);assert(not own.text,"lines on the tooltip of another area")
-- A few words: beside what they are about, and outside of the page along its edges, when the screen has room there. The page is
-- 1000 wide, from 600 to 1600.
E.navigate(3);S.Draw();mockDrain(60000);S.Draw()
width=2560
S.frame.GetEffectiveScale=function() return 1 end
S.frame.GetLeft=function() return 600-(S.paneX or 0) end;S.frame.GetRight=function() return 1600 end
f=find(function(b) return b.tip and not b.itemID and not b.spellID and not b.inventory and not b.echo and b.home==S.frame end)
f.GetTop=function() return 500 end
local held
own.SetPoint=function(self,...) held={...} end
local function stands(x)
 held=nil;locate(f,x);f.scripts.OnEnter(f)
 assert(own.shown and own.text and not GameTooltip.shown);f.scripts.OnLeave(f);assert(not own.shown)
 return held and held[1],held and held[4]
end
local corner,at=stands(1510);assert(corner=="TOPLEFT" and at==1606,tostring(corner).." "..tostring(at))
corner,at=stands(610);assert(corner=="TOPRIGHT" and at==594,tostring(corner).." "..tostring(at))
assert(not stands(1100),"in the middle of the page")
width=1700;assert(not stands(1510),"no room on the right of the page")
width=1920;own.SetPoint=nil
S.frame.GetLeft,S.frame.GetRight,S.frame.GetEffectiveScale=nil,nil,nil
assert(not S.lastDrawError)
CreateFrame=create;UIParent.GetWidth=oldWidth;UIParent.GetEffectiveScale=nil
echo("Bag to character, dual slots, automatic comparison, narrow screens, asynchronous tooltips and undo OK")
