local S,M,E=DeltaSim,DeltaSimProfiles,DeltaSimEngine
local L,A=S.loot,S.essential
-- A click on one piece of the list.
local function choose(v)
 for _,c in ipairs(S.layout()) do if c.k=="hit" and c.fn and c.link==v.link then clickAt(c.x+1,c.y+1);return end end
 error("not in the list: "..v.name)
end
local main=press
local function clicked(x,y)
 for _,cmd in ipairs(S.rollLayout(assert(L.active))) do
  if cmd.k=="hit" and cmd.fn and x>=cmd.x and x<cmd.x+cmd.w and y>=cmd.y and y<cmd.y+cmd.h then cmd.fn();return end
 end
 error("Missing roll control")
end
-- Press a control by the first words of its tooltip, at the point where the player clicks.
local function press(tip)
 for _,cmd in ipairs(S.rollLayout(assert(L.active))) do
  if cmd.k=="hit" and cmd.fn and cmd.tip and cmd.tip:find(tip,1,true)==1 then clicked(cmd.x+cmd.w/2,cmd.y+cmd.h/2);return end
 end
 error("Missing roll control "..tip)
end
local function noAction() error("Unexpected game action") end
RollOnLoot=noAction;EquipItemByName=noAction;PickupContainerItem=noAction
DeltaSimDB.duration=45;DeltaSimDB.iterations=200;DeltaSimDB.lootPopup=true
S.newSeed()
local worn=S.live.gear[16]
local oldResult=S.results
local edited=M.copy(S.sheet)
assert(M.equip(edited,16,19019))
S.replace(edited)
local sheet=M.copy(edited)
SlashCmdList.DELTASIM("sacs")
assert(A.page==1 and #L.bags==8 and not L.pick)
assert(L.bags[3].ench==1508 and L.bags[8].suffix==12718)
local pref,base=L.plan(L.bags[1])
assert(base[1].equipment[16]==worn and base[2].equipment[16]==17068 and base[3].equipment[17]==17068)
assert(base[1].enchants.mh==1900 and base[2].enchants.mh==1900 and base[3].enchants.oh==1900)
assert(base[2].stones[16]==18262 and base[2].poisons.mh.kind==sheet.poisons.mh.kind)
local _,ring=L.plan(L.bags[2])
assert(ring[2].equipment[11]==280212 and ring[3].equipment[12]==280212)
local _,head=L.plan(L.bags[3]);assert(head[2].equipment[1]==278488 and head[2].ap>0)
local unique=L.plan(L.parse(mockItem(11815)))
assert(unique.rows[2].error and unique.rows[1].index==2)
local trinket=L.plan(L.bags[4])
assert(#trinket.rows==2 and trinket.rows[1].slot==13 and trinket.rows[2].slot==14)
local suffix=L.plan(L.bags[8]);assert(not suffix.error and #suffix.notes==0)
assert(L.plan(L.parse(mockItem(15603))).error)
assert(not L.parse(nil) and not L.parse(mockItem(12217)) and not L.parse("spell:17068"))
local original=E.RunIteration
local calls=0
E.RunIteration=function(c) calls=calls+1;return original(c) end
choose(L.bags[1])
assert(S.busy and S.comparing==L.pick)
local preview
while S.busy do
 advance()
 if L.pick.result.preview then
  assert(L.pick.result.n==12);preview=true
 end
end
assert(preview and calls==180 and S.same(S.sheet,sheet) and S.results==oldResult)
assert(L.pick.result.n==60 and L.pick.result.best)
local fast=L.pick.result
L.calculate(L.pick,200);mockFinish()
assert(calls==600 and L.pick.result.n==200)
E.RunIteration=original
local a=E.Run(base[1],200,S.seed)
for _,row in ipairs(L.pick.result.rows) do
 local b=E.Run(base[row.index],200,S.seed)
 local delta,margin=S.pairedDiff(a.samples,b.samples)
 assert(math.abs(delta-row.delta)<1e-8 and row.margin>=margin and row.dps==b.dps)
end
assert(fast.n==60 and S.same(S.sheet,sheet) and worn==S.live.gear[16])
assert(L.pick.result.rows[1].ench==1900)
assert(L.pick.result.rows[2].ench==1900)
-- The main hand, whichever of the two is announced, goes on the sheet with the enchant of the worn axe.
if S.essentialModel().selected.focus.slot~=16 then main("Aussi possible   ·   "..M.slotNames[16]) end
main("Essayer sans l’équiper");mockFinish()
assert(S.sheet.gear[16]==17068 and S.sheet.ench[16]==1900 and S.live.gear[16]==worn)
S.undo();assert(S.same(S.sheet,sheet))
SlashCmdList.DELTASIM("sacs")
choose(L.bags[2])
mockBags[0][2]=mockItem(12590,2564)
mockEvent("BAG_UPDATE_DELAYED")
assert(not L.pick and not S.busy and L.bags[2].id==12590)
-- Delayed item data, exact link including the enchantment in the native tooltip.
mockBags[0][2]=""
local read=C_Container.GetContainerItemLink
C_Container.GetContainerItemLink=function(b,s) if s~=2 or b~=0 then return read(b,s) end end
C_Container.GetContainerItemID=function()return 12590 end
local requested={}
C_Item={RequestLoadItemDataByID=function(id) requested[id]=true end}
mockEvent("BAG_UPDATE_DELAYED")
assert(requested[12590])
C_Container.GetContainerItemLink=read
local link="|cffa335ee|H"..mockItem(12590,2564).."|h[Hurlevent]|h|r"
mockBags[0][2]=link
mockEvent("ITEM_DATA_LOAD_RESULT",12590,true)
assert(L.bags[2].name=="Hurlevent" and L.bags[2].ench==2564)
local itemTip
local kept=GameTooltip
GameTooltip={Hide=function()end,Show=function()end,SetOwner=function()end,ClearLines=function()end,NumLines=function()return 0 end,AddLine=function()end,SetInventoryItem=function()end,SetHyperlink=function(_,l)itemTip=l end}
for _,f in ipairs(mockFrames) do if f.kind=="Button" and f.shown and f.link==link then f.scripts.OnEnter(f);break end end
assert(itemTip==link or DeltaSimPreviewTooltip and DeltaSimPreviewTooltip.link==link)
GameTooltip=kept;C_Item=nil
-- Non-roll loot and a link pasted after a slash command.
function GetNumLootItems()return 2 end
function GetLootSlotLink(k)return mockItem(k==1 and 17068 or 12217) end
mockEvent("LOOT_READY");mockEvent("LOOT_OPENED")
assert(#L.recent==1 and L.recent[1].id==17068 and not L.active)
SlashCmdList.DELTASIM("butin "..link);mockFinish()
assert(L.pick.name=="Hurlevent" and L.pick.link==link and L.pick.result.n==60)
SlashCmdList.DELTASIM("butin item:9999999")
assert(not L.pick and S.message)
S.frame:Hide()
-- First uncached roll while the main window is closed.
mockStart(1,nil,32);mockStep()
assert(not L.active)
mockRolls[1].link=mockItem(17068)
mockStep();mockFinish()
assert(L.active.id==1 and S.rollFrame:IsShown() and not S.frame:IsShown() and L.active.seconds==32)
assert(L.active.item.result.n==60)
press("Prolonge le calcul");mockFinish()
assert(L.active.item.result.n==200)
mockStart(2,mockItem(280212),40);mockStart(3,mockItem(12217),40);mockStep()
assert(#L.rolls==2 and L.active.id==1)
mockTime=mockTime+4;mockStep();assert(L.active.seconds==28)
press("Objet suivant");mockFinish();assert(L.active.id==2 and L.active.item.result.n==60)
press("Ouvre la comparaison");mockFinish()
assert(S.frame:IsShown() and A.page==1 and L.pick.id==280212 and L.source==2)
press("Ferme cette comparaison")
assert(L.active.id==1 and not mockRolls[2].canceled)
mockEnd(1);mockEnd(2);mockEnd(3);mockStep()
assert(not L.active and not S.rollFrame:IsShown() and #L.rolls==0 and L.pick.origin=="Jet terminé")
main("Réglages");main("Au moment d’un jet de butin");assert(DeltaSimDB.lootPopup==false)
mockStart(4,mockItem(17068),30);mockStep()
assert(not S.rollFrame:IsShown() and not S.busy)
mockEnd(4);main("Au moment d’un jet de butin")
assert(DeltaSimDB.lootPopup)
-- Don't show anything or start simulations during combat. Reopen for live rolls only.
S.frame:Hide();mockCombat=true;mockEvent("PLAYER_REGEN_DISABLED")
mockStart(5,mockItem(12590),33);mockStep()
assert(not S.busy and not S.rollFrame:IsShown())
mockCombat=false;mockEvent("PLAYER_REGEN_ENABLED");mockStep()
assert(L.active.id==5 and S.rollFrame:IsShown())
mockCombat=true;mockEvent("PLAYER_REGEN_DISABLED")
assert(not S.busy and not S.rollFrame:IsShown())
mockCombat=false;mockEvent("PLAYER_REGEN_ENABLED");mockStep();mockFinish()
assert(L.active.item.result.n==60)
mockTime=mockTime+40;mockStep()
assert(not L.active and not S.rollFrame:IsShown() and #L.rolls==0)
mockEnd(5)
assert(S.same(S.sheet,sheet) and S.live.gear[16]==worn)
assert(not S.rollError and not S.lastDrawError and not advance())
GetLootSlotLink=nil;GetNumLootItems=nil;C_Container=nil;DeltaSimDB.duration=180
S.open();S.restore();S.Draw()
echo("Bags, equipped baseline, linked items, exact tooltips, dual slots, identical enchants, precision, roll queue, expiration, combat and no inventory actions OK")
