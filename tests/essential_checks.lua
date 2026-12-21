local S,v=DeltaSim,mockView
local live,result=S.live,S.results
local function seen(text)
 for _,cmd in ipairs(S.layout()) do
  if cmd.k=="label" and cmd.text:find(text,1,true) then return cmd.color end
 end
end
v.navigate(2);S.Draw()
assert(seen("Gain probable")=="69ECA6" and seen("Écart incertain")=="FFD183")
clickAt(640,515);assert(v.selected.focus.slot==17)
clickAt(872,656);assert(v.tried==17)
clickAt(652,333);assert(v.selected.focus.slot==16)
clickAt(144,490);assert(seen("Perte probable")=="FF8689")
clickAt(103,117);assert(seen("Aucun objet à afficher") and not v.selected)
clickAt(217,118);assert(v.selected)
local pick=v.selected
local r=pick.focus
local delta,margin=r.delta,r.margin
r.delta=margin
assert(not seen("Gain probable"))
r.delta=0;r.margin=0
assert(seen("Identique"))
r.delta=delta;r.margin=margin;r.partial=true
assert(seen("Calcul partiel") and not seen("Gain probable"))
r.partial=nil;r.samples=nil
assert(seen("Données manquantes") and not seen("Gain probable"))
r.unit="EP"
assert(seen("Gain en EP"))
r.unit="DPS";r.samples=60
clickAt(253,45)
local orig=pick.name
pick.name=string.rep("Épée d’étoiles ",8)
assert(seen("…"))
pick.name=orig
-- Enter a real pooled hit region. The native item and inventory calls must
-- describe the same hand, including the original item link, at reduced scale.
local frame,create=nil,CreateFrame
function UIParent:GetEffectiveScale()return 1 end
function UIParent:GetWidth()return 820 end
function UIParent:GetHeight()return 560 end
function S.frame:SetScale(n) self.scale=n end
function CreateFrame(kind,id,...)
 if kind~="GameTooltip" then return create(kind,id,...) end
 local tip={}
 function tip:SetOwner(b)self.owner=b end
 function tip:SetScale(n)self.scale=n end
 function tip:ClearAllPoints()end
 function tip:SetPoint(a,relative)self.anchor=relative end
 function tip:GetWidth()return 298 end
 function tip:GetHeight()return 374 end
 function tip:ClearLines()self.slot=nil;self.link=nil end
 function tip:SetHyperlink(link)self.link=link end
 function tip:SetInventoryItem(unit,slot)assert(unit=="player");self.slot=slot end
 function tip:NumLines()return (self.link or self.slot) and 1 or 0 end
 function tip:AddLine()end
 function tip:Show()self.shown=true end
 function tip:Hide()self.shown=false end
 _G[id]=tip
 return tip
end
S.open();assert(S.frame.scale<.8)
for _,f in ipairs(mockFrames) do
 if f.kind=="Button" and f.shown and f.itemID==pick.id and f.slot==16 then frame=f;break end
end
assert(frame)
function frame:GetEffectiveScale()return S.frame.scale end
function frame:GetLeft()return self.x end
function frame:GetRight()return self.x+self.w end
frame.scripts.OnEnter(frame)
local a,b=DeltaSimPreviewTooltip,DeltaSimWornTooltip
assert(a.shown and b.shown and a.link==pick.link and b.slot==16 and b.anchor==a)
assert((a:GetWidth()+b:GetWidth()+24)*a.scale<=frame.x*S.frame.scale+.001)
frame.scripts.OnLeave(frame);assert(not a.shown and not b.shown)
clickAt(66,659);assert(v.restored)
clickAt(881,35);assert(not S.essentialModel and seen("Préparation"))
assert(S.results==result and S.live==live and not S.lastDrawError and not S.busy)
print("Essential: navigation, verdicts, both hands, preview link, 820x560 and return to Expert OK")
