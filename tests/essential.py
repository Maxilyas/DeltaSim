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

def tour():
    """Five steps on the first opening of a new installation, nothing else to click, never twice."""
    import quests,ui
    for level in (60,27):
        for docked in (False,True):
            vm=display.session(first=True,level=level)
            vm.globals().mockTour=True
            vm.execute(display.ROGUE_LOGIN+'''
S,E,Z=DeltaSim,DeltaSim.essential,DeltaSim.tour
SlashCmdList.DELTASIM("");mockDrain(60000);S.Draw()
assert(Z.step==1 and E.page==1 and DeltaSimDB.tour)
''')
            if docked:vm.execute("local real=S.dock.active;function S.dock.active() return true end")
            quests.bind(vm)
            for step in range(1,6):
                vm.execute('''
S.Draw();assert(Z.step==%d)
local n=0
for _,c in pairs(S.layout()) do if c.k=="hit" then n=n+1;assert(c.tip=="Passer" or c.tip=="Retour" or c.tip=="Suivant" or c.tip=="C’est parti",c.tip) end;assert(c.k~="input") end
assert(n==(%d==1 and 2 or 3))'''%(step,step))
                ui.draw(None,"visite",strict=True,commands=display.checked_layout(vm,"tour"),dims=tuple(ui.s.extent()),scale=2,dry=True)
                if step==3:vm.execute('press("Retour");assert(Z.step==2);press("Suivant")')
                vm.execute('press("%s")'%("Suivant" if step<5 else "C’est parti"))
            vm.execute("assert(not Z.step and not DeltaSimDB.tour and E.page==1);S.frame:Hide();SlashCmdList.DELTASIM('');assert(not Z.step)")
            # From the settings, then left in the middle.
            vm.execute('''E.navigate(4);E.settings=3;S.Draw();press("Revoir");assert(Z.step==1);press("Suivant");press("Passer");assert(not Z.step)''')
    old=display.session(saved="{displayDefault='expert',lootAuto=true,sanctuary='told'}",first=True)
    old.globals().mockTour=True
    old.execute(display.ROGUE_LOGIN+'''SlashCmdList.DELTASIM("");assert(not DeltaSim.tour.step and not DeltaSimDB.tour and DeltaSimDB.window==24 and not DeltaSimDB.displayDefault)
local n=0;for _,line in ipairs(printed) do if line:find("une seule fenêtre",1,true) then n=n+1 end end;assert(n==1)
SlashCmdList.DELTASIM("");SlashCmdList.DELTASIM("");n=0;for _,line in ipairs(printed) do if line:find("une seule fenêtre",1,true) then n=n+1 end end;assert(n==1)''')
    print("Tour: five steps, alone on the page, once, again from the settings; an older player gets one line OK")

def advice():
    """Bags without anything to compare: the page names the most useful thing to look for, or what to do."""
    import goals
    vm=goals.rogue()
    vm.execute('''
login();SlashCmdList.DELTASIM("");S.Draw()
local v=S.essentialModel();assert(#v.items==0 and v.hint and not v.advice)
search();for i=1,5 do advance() end;S.Draw();v=S.essentialModel()
local w=assert(G.weakest())
assert(v.advice and v.advice.slot==w.slot and v.advice.id==w.row.item.id and v.advice.amount==G.amount(w) and v.weak==w.slot)
assert(seen(v.advice.name) and seen("Rien de mieux dans tes sacs"))
v.action.run();S.Draw();v=S.essentialModel();assert(E.slot==w.slot and v.chart.selected.id==w.row.item.id)
-- The loot page keeps its own words, a sheet that cannot be simulated says why.
E.enter(1);L.setSource(2);assert(not S.essentialModel().advice)
''')
    display.checked_layout(vm,"advice")
    hunter=display.session("HUNTER",first=True);hunter.globals().mockGoals=True
    hunter.execute(display.ROGUE_LOGIN.replace("mockBags[0]={mockItem(17068),mockItem(8250),mockItem(18821),mockItem(9492),mockItem(12590)}","mockBags[0]={}")+'''
local S=DeltaSim
SlashCmdList.DELTASIM("");mockDrain(60000);S.Draw()
local v=S.essentialModel()
if S.profile().error then
 assert(v.hint==S.profile().error and v.repair and not v.action)
 S.essential.navigate(2);S.Draw();for i=1,20 do advance() end;S.Draw()
 assert(S.essentialModel().map.blocked and seen("Dès que ta fiche est complète"))
 for _,c in ipairs(S.layout()) do assert(c.k~="fill" or not c.progress) end
end
''')
    print("Advice: an empty page names the weakest slot and its way out, a blocked sheet says why OK")

def together():
    """Several pieces are better one by one: one click asks what they are worth together. Every line stays reachable."""
    vm=display.session(first=True)
    vm.execute(SETUP.replace("mockBags[0]={","mockBags[0]={mockItem(15063),mockItem(17768),mockItem(12082),mockItem(13965),",1)+'''
local v=S.essentialModel()
local places=0;for _ in pairs(v.hold.better) do places=places+1 end
assert(places>1 and v.together,places)
-- The list is shorter with the button: its last line still comes with the wheel.
local all=#v.items
S.Draw();E.scroll(100);S.Draw();assert(E.first+E.rows-1==all and seen(v.items[all].name:sub(1,9)),E.first.." "..E.rows.." "..all)
E.scroll(-100);S.Draw();assert(E.first==1)
press("Et si je les mets ensemble ?");S.Draw()
assert(E.page==5 and S.workshop.room=="sets" and S.workshop.rooms.sets.view=="best" and S.ideal.scope=="mine" and S.planner.running)
for i=1,60 do if S.planner.running then mockDrain(200000) end end
S.Draw()
local O=S.outfit
assert(not S.planner.running and O.complete and #O.results>0,tostring(O.reason))
local best=O.results[1]
assert(best.delta>best.margin and #best.changes>1 and seen("pièces à changer"),#best.changes.." "..best.delta)
-- The other lists have nothing to put together, nor a score.
E.enter(1);E.setSource(3);assert(not S.essentialModel().together);E.setSource(1);assert(S.essentialModel().together)
''')
    display.checked_layout(vm,"together")
    print("Together: from several better pieces to the best outfit of the bags in one click OK")

def drop():
    """A piece carried by the mouse to the window: its answer, in the list of its bag when it comes from there, on trial in the workshop."""
    vm=display.session(first=True)
    vm.execute(SETUP+'''
local T,W,f=S.texts,S.workshop,S.frame
local cursor,back=nil,0
function GetCursorInfo() if cursor then return "item",cursor,mockItem(cursor) end end
function ClearCursor() cursor=nil;back=back+1 end
local worn=M.copy(S.live.gear)
E.navigate(4);S.Draw();cursor=17068;f.scripts.OnReceiveDrag(f);mockDrain(60000)
local v=S.essentialModel();assert(back==1 and v.page==1 and v.source==1 and v.selected.id==17068 and v.selected.focus.delta)
-- Picked up, then clicked on a button: the button does nothing.
E.navigate(1);S.Draw();for _,item in ipairs(L.bags) do assert(item.id~=13965) end;cursor=13965
local loot;for _,b in ipairs(mockFrames) do if b.deltaSimButton and b.shown and b.tip==T["items.sourceTip2"] then loot=b end end
loot.scripts.OnMouseDown(loot,"LeftButton");loot.scripts.OnClick(loot,"LeftButton");mockDrain(60000)
v=S.essentialModel();assert(back==2 and v.source==2 and v.selected.id==13965 and v.selected.focus.delta and not S.busy)
-- In the room of the pieces it goes on trial, in the place being looked at when it fits there.
E.lab("pieces",12);S.Draw();cursor=18821;f.scripts.OnMouseUp(f,"LeftButton");mockDrain(60000)
assert(back==3 and E.page==5 and S.sheet.gear[12]==18821 and #S.essentialModel().trial.items==1 and S.same(S.live.gear,worn))
E.lab("pieces",5);cursor=17068;f.scripts.OnReceiveDrag(f);mockDrain(60000);assert(W.slot()==16 and S.sheet.gear[16]==17068)
press(T["home.restore"]);mockDrain(60000);assert(not W.trying())
-- Something that nobody wears, or that is not an item: one line, or nothing at all.
cursor=118;f.scripts.OnReceiveDrag(f);assert(back==5 and S.message==T["error.link"])
function GetCursorInfo() return "money",12 end;f.scripts.OnReceiveDrag(f);f.scripts.OnMouseUp(f,"LeftButton");assert(back==5)
''')
    print("Drop: from the bags, on a button, in the workshop, not a piece OK")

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
    parallel.run("essential",[("words",()),("advice",()),("tour",()),("together",()),("drop",()),("small_screen",())])
    print("Main window against its numbers OK")
