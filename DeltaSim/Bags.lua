-- A small sign on the bag and bank slots of the game, for the pieces DeltaSim has already compared:
-- a green arrow for a clear gain, a blue one for a gain in another outfit of the player (Wardrobe.lua), an amber sign for one worth
-- a look. It reads finished results and never
-- computes one. Another bag addon shows other frames than these: no sign there.
local S,C=DeltaSim,DeltaSimCharacter
local L,V=S.loot,S.verdict
local B={}
S.bags=B
local frame=CreateFrame("Frame")
-- One texture for each button that ever carried a sign. Nothing is written on the button itself.
local marks,blue=setmetatable({},{__mode="k"}),setmetatable({},{__mode="k"})
local function combat() return InCombatLockdown() or UnitAffectingCombat("player") end
local function wanted() return DeltaSimDB and DeltaSimDB.bagMarks~=false end
-- "up", "other" for another outfit, one of the amber signs, "none" for later, or nil. The best slot answers, once its fights are over.
function B.face(item,env)
 local v=V.current(item,env)
 local row=v.rows[v.best or 1]
 -- Worth nothing today, but not to be sold: it is clearly better at level 60.
 if v.ahead and v.ahead.keep then return "none" end
 if not row or row.delta and not row.settled then return end
 local face=V.answer(row)
 if face~="up" and S.wardrobe.serves(item) then return "other" end
 if face=="up" or face=="same" and row.direction~="equal" and row.open~="aside" then return V.badge(row) end
end
-- The bags and the bank panel of the game that are on screen.
local function shown()
 local list={}
 local function add(f) if type(f)=="table" and f.IsVisible and f:IsVisible() then list[#list+1]=f end end
 add(ContainerFrameCombinedBags)
 for i=1,tonumber(NUM_CONTAINER_FRAMES) or 7 do add(_G["ContainerFrame"..i]) end
 add(type(BankFrame)=="table" and BankFrame.BankPanel)
 return list
end
-- Buttons are read one by one, from the list the frame holds. The client's own search for a slot
-- fills its tables on the way: done from an addon, that would taint the bags.
local function each(f,run)
 if type(f.Items)=="table" then
  for _,b in ipairs(f.Items) do run(b,b:GetBagID(),b:GetID()) end
 elseif f.GetSelectedTabID and f.EnumerateValidItems then
  for b in f:EnumerateValidItems() do run(b,b:GetBankTabID(),b:GetContainerSlotID()) end
 end
end
local function pieces()
 local t={}
 for _,list in ipairs({L.bags,L.bank}) do for _,item in ipairs(list) do t[item.key]=item end end
 return t
end
local function linkAt(bag,slot)
 local get=C_Container and C_Container.GetContainerItemLink or GetContainerItemLink
 if type(get)~="function" or not bag or not slot then return end
 local ok,link=pcall(get,bag,slot)
 if ok and type(link)=="string" and not (issecretvalue and issecretvalue(link)) then return link end
end
-- anchor: the picture on a button that is wider than it.
local function mark(button,face,anchor)
 local t=marks[button]
 if not face then if t then t:Hide() end;return end
 if not t then
  -- Above the border of the item, under the veil that a search puts over it.
  t=button:CreateTexture(nil,"OVERLAY",nil,3)
  t:SetTexture("Interface\\AddOns\\DeltaSim\\Art\\native.tga")
  t:SetSize(17,18);t:SetPoint("TOPRIGHT",anchor or button,"TOPRIGHT",4,4)
  marks[button]=t
 end
 local other=face=="other"
 local p=DeltaSimNative["mark_"..(other and "up" or face)]
 t:SetTexCoord(p[1],p[2],p[3],p[4])
 -- The same arrow in blue, and back to its own green for the next piece of this slot.
 if other or blue[t] then blue[t]=other or nil;t:SetDesaturated(other);t:SetVertexColor(other and .45 or 1,other and .75 or 1,1) end
 t:Show()
end
B.mark=mark
-- What a slot holds now decides, not what the last scan saw there: a piece that moves takes its sign along.
local function paint(list)
 local on=wanted()
 local known=on and pieces()
 local env=on and V.env()
 for _,f in ipairs(list) do
  each(f,function(button,bag,slot)
   local link=on and linkAt(bag,slot)
   local id,_,suffix
   if link then id,_,suffix=C.LinkParts(link) end
   local item=id and known[id.."/"..(suffix or 0)]
   mark(button,item and B.face(item,env))
  end)
 end
end
local function draw(list)
 if combat() or #list==0 then return end
 local ok,err=pcall(paint,list)
 if not ok then B.lastError=err end
end
local function clear() for _,t in pairs(marks) do t:Hide() end end
local function later(self) self:SetScript("OnUpdate",nil);draw(shown()) end
-- At most one drawing for each frame, and none while no bag is open.
function B.refresh()
 S.announce()
 if S.signs then S.signs.draw() end
 if not combat() and #shown()>0 then frame:SetScript("OnUpdate",later) end
end
function B.set(on)
 DeltaSimDB.bagMarks=on and true or false
 if not on then clear() end
 B.refresh()
end
-- Opening a bag or turning a page of the bank hands the same buttons out to other slots. From the client 1.60.2 on, the bank
-- lays them on a grid that no longer asks its panel: the last thing it does for a page is to draw the ends of the bags.
if type(hooksecurefunc)=="function" then
 if type(ContainerFrame_GenerateFrame)=="function" then
  pcall(hooksecurefunc,"ContainerFrame_GenerateFrame",function(f) draw({f}) end)
 end
 local panel=type(BankFrame)=="table" and BankFrame.BankPanel
 if panel and type(panel.GenerateItemSlotsForSelectedTab)=="function" then
  pcall(hooksecurefunc,panel,"GenerateItemSlotsForSelectedTab",function(f) draw({f}) end)
 end
 local grid=panel and panel.PaginatedContainerGrid
 if type(grid)=="table" and type(grid.LayoutBagEndDividers)=="function" then
  pcall(hooksecurefunc,grid,"LayoutBagEndDividers",function() draw({panel}) end)
 end
end
-- In a fight nothing is read, and a bag can be opened again: no sign is better than one on the wrong slot.
for _,event in ipairs({"BAG_UPDATE_DELAYED","PLAYER_REGEN_DISABLED","PLAYER_REGEN_ENABLED"}) do frame:RegisterEvent(event) end
frame:SetScript("OnEvent",function(self,event)
 if event=="PLAYER_REGEN_DISABLED" then self:SetScript("OnUpdate",nil);clear() else B.refresh() end
end)
