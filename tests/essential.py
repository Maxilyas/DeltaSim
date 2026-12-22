"""The main window against its numbers: words, long names, native tooltips on a small screen. Add --zip <archive>."""
import display

SETUP=display.ROGUE_LOGIN+'''
S,L,V,E,M=DeltaSim,DeltaSim.loot,DeltaSim.verdict,DeltaSim.essential,DeltaSimProfiles
SlashCmdList.DELTASIM("essentiel");mockDrain(60000)
if not (S.frame and S.frame:IsShown()) then SlashCmdList.DELTASIM("") end
mockDrain(60000)
for _,item in ipairs(L.bags) do if item.id==17068 then weapon=item end end
L.select(weapon);mockDrain(60000);S.Draw()
'''
def words():
    """The sign and the word follow the numbers, whatever the state that comes with them."""
    vm=display.session(first=True)
    vm.execute(SETUP+'''
local tone=S.native.tone
local v=S.essentialModel()
assert(v.selected.id==17068 and seen("C’est mieux")==tone.up)
-- Both hands: the other one is a click away.
local slot=v.selected.focus.slot
press("Aussi possible   ·   "..M.slotNames[slot==16 and 17 or 16]);assert(S.essentialModel().selected.focus.slot~=slot)
press("Aussi possible   ·   "..M.slotNames[slot]);assert(S.essentialModel().selected.focus.slot==slot)
local r=weapon.result
local row=r.best
local delta,margin=row.delta,row.margin
row.delta=margin;assert(not seen("C’est mieux") and seen("Trop proche")==tone.same)
row.delta,row.margin=0,0;assert(not seen("C’est mieux") and seen("Pareil"))
row.delta,row.margin=-delta,margin;assert(seen("Moins bien")==tone.down and not seen("C’est mieux"))
row.delta=delta;row.note="Un effet de cet objet n’est pas chiffré.";r.slotNotes=true
assert(seen("À vérifier")==tone.same and not seen("C’est mieux") and seen("Un effet de cet objet"))
row.note,r.slotNotes=nil,nil;assert(seen("C’est mieux"))
-- The same piece on the page of its slot: its height, its gauge and its sentence use the same numbers.
E.pickSlot(row.slot);v=S.essentialModel()
local o=v.chart.selected;assert(o.id==17068 and o.value.delta==delta and o.value.margin==margin and o.verdict.delta==delta)
E.enter(1)
-- A name longer than any item is cut, never drawn over its neighbor.
local name=weapon.name
weapon.name=string.rep("Épée d’étoiles ",8);display=S.layout();assert(seen("…"));weapon.name=name
''')
    display.checked_layout(vm,"words")
    print("Words: gain, too close, same, loss, incomplete, both hands, one slot, long name OK")

def small_screen():
    """The native tooltips of both pieces, at a reduced scale, beside a real pooled click region."""
    vm=display.session(first=True)
    vm.execute(SETUP+'''
local pick=S.essentialModel().selected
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
S.Draw();assert(S.frame.scale<.8 and S.frame.scale*S.extent()<=820)
for _,f in ipairs(mockFrames) do
 if f.kind=="Button" and f.shown and f.itemID==pick.id and f.slot==pick.focus.slot then frame=f end
end
assert(frame)
function frame:GetEffectiveScale()return S.frame.scale end
function frame:GetLeft()return self.x end
function frame:GetRight()return self.x+self.w end
frame.scripts.OnEnter(frame)
local a,b=DeltaSimPreviewTooltip,DeltaSimWornTooltip
assert(a.shown and b.shown and a.link==pick.link and b.slot==pick.focus.slot)
frame.scripts.OnLeave(frame);assert(not a.shown and not b.shown)
-- Every page and room takes the same place.
local w,h=S.extent()
for _,cmd in ipairs({"atelier","boss","combat","reglages","sacs"}) do SlashCmdList.DELTASIM(cmd);S.stop();local a,b=S.extent();assert(a==w and b==h and S.frame.scale<.8 and not S.lastDrawError,cmd) end
''')
    print("Small screen: 820x560, native tooltips of both pieces, same size on every page OK")

if __name__=="__main__":
    import parallel
    parallel.run("essential",[("words",()),("small_screen",())])
    print("Main window against its numbers OK")
