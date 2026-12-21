local S,M,db=RogueSim,RogueSimProfiles,RogueSimCatalog
local P,I,J=S.planner,S.insights,S.journal
local equipped=M.preset(3,true)
equipped.ench[16]=803
function GetInventoryItemID(unit,slot) return equipped.gear[slot] end
function GetInventoryItemLink(unit,slot) if equipped.gear[slot] then return mockItem(equipped.gear[slot],equipped.ench[slot]) end end
mockEvent("ADDON_LOADED","RogueSim")
local d=RogueSimDB
d.duration=15;d.durationVariation=0;d.iterations=60
d.talentString=RogueSimPresets[3].code
mockEvent("PLAYER_ENTERING_WORLD");mockDrain()
local function finish()
 mockDrain(40000)
 assert(not S.busy and not P.running and not S.lastDrawError and not P.lastError,S.lastDrawError or P.lastError)
end
local seen={}
for _,e in ipairs(db.enchants) do
 assert(e.apply and e.apply>0 and e.phase and e.icon)
 if e.id==2564 then seen[e.apply]=e end
end
assert(seen[25080].phase==RogueSimSources.release.unknown and seen[23800].phase==1)
local keys={}
Auctionator={API={v1={GetAuctionPriceByItemID=function(_,id) keys[id]=true;return 10000 end}}}
local a=I.cost(seen[25080]);local gloves=keys
keys={}
local b=I.cost(seen[23800])
assert(a and b and not S.same(keys,gloves),"Wrong reagent recipe")
P.open(1)
clickAt(70,354);assert(P.picker=="zone")
clickAt(528,226);assert(P.zoneType==2)
for _,c in ipairs(S.layout()) do
 if c.key=="journalZone" then c.update("onyxia") end
end
assert(P.zoneText=="onyxia")
clickAt(677,280);assert(P.zone==2159 and not P.picker)
P.query="17068";P.run();finish();assert(#P.rows>0)
clickAt(87,389);assert(P.picker=="phase")
clickAt(575,375);assert(P.phase==RogueSimSources.release.current and not P.picker)
clickAt(87,389);clickAt(816,375);assert(P.phase==0)
clickAt(87,389,"RightButton");assert(P.phase==RogueSimSources.release.current)
clickAt(77,318);clickAt(310,306)
assert(P.source==2 and P.zone==2159)
clickAt(70,354);clickAt(932,181);assert(not P.picker and P.zone==2159)
clickAt(70,318);clickAt(310,469);assert(P.zone==0 and P.source==8)
J.select("source",9);assert(P.source==9 and P.availability==0)
J.select("availability",3);assert(P.source==0)
P.open(5);P.query="17068";P.run();finish()
assert(P.rows[1].area==2159)
clickAt(310,240);finish()
assert(P.mode==1 and P.zone==2159)
clickAt(310,177);finish();assert(P.mode==5 and P.zone==0)
local old=GameTooltip
local t={texts={}}
function UIParent:GetEffectiveScale()return 1 end
function t:GetWidth()return 300 end
function t:GetHeight()return 425 end
function t:ClearAllPoints()end
function t:SetPoint()end
function t:ClearLines() self.texts={} end
function t:SetOwner(b)self.owner=b end
function t:Show()self.shown=true end
function t:Hide()self.shown=false end
function t:SetSpellByID(id) self.spell=id;self.texts[1]="Native recipe" end
function t:SetInventoryItem(unit,slot)self.slot=slot;self.texts[1]="Equipped" end
function t:SetText(text)self.texts[1]=text end
function t:NumLines()return #self.texts end
function t:AddLine(text) self.texts[#self.texts+1]=text end
GameTooltip=t
local textures={}
C_Spell={GetSpellTexture=function(id) textures[id]=true;return id end}
P.open(3);P.slot=16;P.query="Crusader";P.phase=1;P.run();finish()
local function hover(x,y)
 for _,f in ipairs(mockFrames) do
  if f.shown and f.kind=="Button" and f.x==x and f.y==y and f.scripts.OnEnter then
   f.GetLeft=function()return x end
   f.GetRight=function()return x+70 end
   f.GetEffectiveScale=function()return 1 end
   f.scripts.OnEnter(f);return f
  end
 end
 error("Missing hover "..x)
end
local proposal=hover(462,219)
assert(proposal.spellID==20034 and textures[20034] and not textures[20007] and t.spell==20034)
assert(t:NumLines()==1 and t.texts[1]=="Native recipe")
hover(270,219);assert(RogueSimPreviewTooltip.slot==16)
hover(686,219);assert(t.texts[1]:find("Composants") and not t.texts[1]:find("combats"))
hover(778,219);assert(t.texts[1]:find("combats") and not t.texts[1]:find("Composants"))
-- Long labels use the real product, recipe or sword tooltip. An unloaded item
-- must still show the full name and all stats, including the final one.
function t:SetItemByID(id)
 self.item=id
 self.texts[1]=id==252488 and "Forceful Rugged Armor Kit" or db.items[id].name
end
local function proposalFor(slot,id)
 P.slot=slot;P.query=tostring(id);P.run();finish()
 assert(P.rows[1].ench.id==id)
 return hover(462,219)
end
local kit=proposalFor(7,8491)
assert(kit.itemID==252488 and t.item==252488 and t.texts[1]=="Forceful Rugged Armor Kit")
local oldItems=C_Item
C_Item={IsItemDataCachedByID=function() return false end}
hover(462,219)
assert(t.texts[1]:find("Forceful Rugged Armor Kit",1,true) and t.texts[1]:find("+10 PA",1,true))
C_Item=oldItems
local chest=proposalFor(5,928)
assert(chest.spellID==13941 and t.spell==13941)
local bonus=J.bonus(P.rows[1].ench)
assert(t.texts[#t.texts]==bonus and bonus:find("+3 Intelligence",1,true))
P.open(5);P.query="278224";P.run();finish()
local sword=hover(367,263)
assert(sword.itemID==278224 and RogueSimPreviewTooltip.item==278224)
assert(sword.slot==P.rows[1].best.slot and RogueSimWornTooltip.slot==sword.slot)
assert(RogueSimPreviewTooltip.supportsItemComparison==false)
C_Item={IsItemDataCachedByID=function() return false end}
hover(367,263)
assert(RogueSimPreviewTooltip.texts[1]:find(db.items[278224].name,1,true))
C_Item=oldItems
GameTooltip=old;C_Spell=nil;UIParent.GetEffectiveScale=nil
local before=M.copy(S.sheet)
SlashCmdList.ROGUESIM("modeles");finish()
assert(S.buildView and #S.buildRows==7 and S.builds.n==60 and not S.builds.partial and S.same(S.sheet,before))
local n,prev=0,math.huge
for _,v in ipairs(S.buildRows) do
 if v.job then
  assert(v.dps<=prev and v.margin>=0);n=n+1;prev=v.dps
 else assert(v.error) end
end
assert(n>0 and n<7)
local chosen=S.buildRows[1]
S.builds.choose(chosen.index)
assert(S.tab==3 and S.same(before.gear,S.sheet.gear) and S.same(before.poisons,S.sheet.poisons))
assert(S.same(S.sheet.talents,M.preset(chosen.index,true).talents))
assert(math.abs(RogueSimEngine.Run(S.profile(),60,S.seed).dps-chosen.dps)<.00001)
print("Journal: list filters, zone navigation, separate native enchant and cost tooltips, recipe phases, all compatible talent models OK")
