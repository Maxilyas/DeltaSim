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
for _,c in pairs(S.layout()) do assert(c.k~="hit" and c.k~="input") end
-- The words have a window of their own: same size, same place, and "Suivant" under the same point at every step.
local by,n={},0
for _,c in pairs(Z.words()) do if c.k=="hit" then n=n+1;by[c.tip]=c;assert(c.x>=0 and c.y>=0 and c.x+c.w<=Z.size[1] and c.y+c.h<=Z.size[2]) end end
assert(n==(%d==1 and 2 or %d==5 and 2 or 3))
local on=by[%d<5 and "Suivant" or "C’est parti"]
where=where or on.x..","..on.y;assert(on.x..","..on.y==where and (by["Passer"]~=nil)==(%d<5) and S.tourFrame:IsShown())
function answer(label) for _,c in pairs(Z.words()) do if c.k=="hit" and c.tip==label then c.fn("LeftButton");S.Draw();return end end;error(label) end'''%(step,step,step,step,step))
                ui.draw(None,"visite-mots",strict=True,commands=[c for c in vm.eval("DeltaSim.tour.words()").values()],dims=tuple(vm.eval("DeltaSim.tour.size").values()),scale=2,dry=True)
                ui.draw(None,"visite",strict=True,commands=display.checked_layout(vm,"tour"),dims=tuple(ui.s.extent()),scale=2,dry=True)
                if step==3:vm.execute('answer("Retour");assert(Z.step==2);answer("Suivant")')
                vm.execute('answer("%s")'%("Suivant" if step<5 else "C’est parti"))
            vm.execute("assert(not Z.step and not DeltaSimDB.tour and E.page==1 and not S.tourFrame:IsShown());S.frame:Hide();SlashCmdList.DELTASIM('');assert(not Z.step)")
            # From the settings, then left in the middle.
            vm.execute('''E.navigate(4);E.settings=3;S.Draw();press("Revoir");assert(Z.step==1);S.frame:Hide();S.paintTour();assert(not S.tourFrame:IsShown());S.open();assert(S.tourFrame:IsShown());answer("Suivant");answer("Passer");assert(not Z.step)''')
    old=display.session(saved="{displayDefault='expert',lootAuto=true,sanctuary='told'}",first=True)
    old.globals().mockTour=True
    old.execute(display.ROGUE_LOGIN+'''SlashCmdList.DELTASIM("");assert(not DeltaSim.tour.step and not DeltaSimDB.tour and DeltaSimDB.window==24 and not DeltaSimDB.displayDefault)
local n=0;for _,line in ipairs(printed) do if line:find("une seule fenêtre",1,true) then n=n+1 end end;assert(n==1)
SlashCmdList.DELTASIM("");SlashCmdList.DELTASIM("");n=0;for _,line in ipairs(printed) do if line:find("une seule fenêtre",1,true) then n=n+1 end end;assert(n==1)''')
    print("Tour: five steps, alone on the page, once, again from the settings; an older player gets one line OK")

def estimates():
    """A piece that waits for its fights shows its estimate in grey: no sign, no count, no gain announced."""
    vm=display.session(first=True)
    # The window opens at once: no fight was played yet.
    vm.execute(display.ROGUE_LOGIN.replace("mockDrain(60000)","for i=1,3 do advance() end"),name="login")
    vm.execute('''
local S=DeltaSim;local E,V=S.essential,S.verdict
SlashCmdList.DELTASIM("");S.stop();S.Draw()
local model=S.essentialModel
local waiting=0
function S.essentialModel(...)
 local v=model(...)
 waiting=0
 for _,e in ipairs(v.items or {}) do for _,r in ipairs(e.rows or {}) do if not r.delta and not r.view then r.guess={delta=12.34,margin=9};waiting=waiting+1 end end end
 return v
end
S.Draw();assert(not S.lastDrawError,S.lastDrawError)
local v=S.essentialModel();assert(waiting>0 and #v.hold.gains==0 and not v.sub:find("sont mieux",1,true),v.sub)
local grey,sign=0
for _,c in ipairs(S.layout()) do
 if c.k=="label" and c.text:find("^≈ ?%+12") then grey=grey+1;assert(c.color~="3FE04A" and c.color~="FFFFFF",c.color) end
end
assert(grey>1 and seen(S.texts["answer.guess"]) and seen(S.texts["answer.guessNote"]:match("^[^:]+:")),grey)
''')
    print("Estimates: grey, beside a piece that waits, and nothing else says it is better OK")

def advice():
    """Bags without anything to compare: the page names the most useful thing to look for, or what to do."""
    import goals
    # The search ran before the window: the ten bare pieces are what this character can do today, and the page opens on them.
    # Without that search, the page says that it is looking.
    vm=goals.rogue();vm.execute('login();SlashCmdList.DELTASIM("");S.Draw();local v=S.essentialModel();assert(#v.items==1 and v.selected==v.items[1] and #v.selected.charms==10 and v.selected.focus.delta>30 and not v.advice)')
    vm=goals.rogue(goals=False)
    vm.execute('''
login();DeltaSimDB.goalsAuto=nil;SlashCmdList.DELTASIM("");S.Draw()
local v=S.essentialModel();assert(#v.items==1 and v.items[1].free and v.hint and not v.advice)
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
    vm.execute(SETUP.replace("mockBags[0]={","mockBags[0]={mockItem(15063),mockItem(17768),mockItem(12082),mockItem(19377),",1)+'''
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

def free():
    """What the character can do without a new piece. Its fights come last, with the window closed, and nothing is told
    before the gain is beyond its margin. The numbers are those of a direct simulation of both outfits."""
    LOGIN='''
ids={};for id,p in pairs(DeltaSimData.poisonEnchants) do ids[p.kind..p.rank]=id end
C_PaperDollInfo=C_PaperDollInfo or {}
C_PaperDollInfo.GetTemporaryEnchantmentInfo=function(slot) local id=ids[slot==16 and mh or slot==17 and oh or ""];return id and {enchantID=id} or {} end
'''
    READY='''
S,M,E,W,K=DeltaSim,DeltaSimProfiles,DeltaSim.essential,DeltaSim.workshop,DeltaSim.tips
DeltaSimDB.goalsAuto=true
function rest() S.worth.wake();mockDrain(400000);assert(not S.worth.lastError and not S.worth.awake and not S.lastDrawError,S.worth.lastError or S.lastDrawError) end
function row(key) for _,e in ipairs(K.rows()) do if e.key=="tip/"..key then return e end end end
'''
    vm=display.session("ROGUE",first=True)
    vm.globals().mockGoals=True
    vm.execute('mh,oh="DP5","DP5"'+LOGIN+display.ROGUE_LOGIN+READY+'''
assert(not S.frame);rest()
-- The same poison on both blades: another pair is better, and the page says which one.
local e=assert(row("poison"),"no advice for two Deadly Poisons")
local r=e.focus
assert(S.verdict.answer(r)=="up" and r.samples==K.firm and r.delta>r.margin and r.delta>=K.least and #K.rows()<=3)
local base=S.loot.baseline();base.poisons={mh={kind="DP",rank=5},oh={kind="DP",rank=5}}
local other=M.copy(base);e.apply(other)
assert(not S.same(other.poisons,base.poisons))
local a,b=DeltaSimEngine.Run(M.build(base,DeltaSimDB),r.samples,S.seed),DeltaSimEngine.Run(M.build(other,DeltaSimDB),r.samples,S.seed)
local delta,margin=S.pairedDiff(a.samples,b.samples,r.samples)
assert(math.abs(delta-r.delta)<1e-9 and math.abs(margin-r.margin)<1e-9,"not the numbers of a direct simulation")
-- It stands above the bags, and the piece that was read at first stays the one that is read.
SlashCmdList.DELTASIM("");rest();E.navigate(1);S.Draw()
local v=S.essentialModel()
assert(v.items[1].free and not v.selected.free and seen("Avec ce que tu portes déjà")==S.native.tone.up)
press(e.name);v=S.essentialModel();assert(v.selected.key==e.key and seen("Ce serait mieux") and seen("Aujourd’hui"))
display=S.layout()
-- Tried like a piece: the sheet changes, nothing of the character does, and one click goes back.
press("Essayer sans l’équiper");mockDrain(60000)
assert(S.same(S.sheet.poisons,other.poisons) and S.live.poisons.mh.rank==5 and S.live.poisons.oh.kind=="DP")
W.undo();mockDrain(60000)
press("Voir dans l’atelier");assert(E.page==5 and W.room=="pieces" and W.rooms.pieces.aspect=="poison")
-- A click on a piece leaves the advice.
E.navigate(1);press(S.loot.bags[1].name);assert(not S.essentialModel().selected.free)
-- Without an enchant: shoulders, whose enchants come with a later phase, and a bow that this Rogue never draws. No scope changes
-- his damage: nothing is said.
assert(#K.bare()==0 and not S.live.ench[3] and not S.live.ench[18] and not row("bare"))
-- No poison on either blade: they last half an hour, nothing is said.
mh,oh=nil,nil;S.read();assert(not S.live.poisons.mh and not row("poison"));rest();assert(not row("poison"))
-- The best pair is on: nothing to say either.
mh,oh=other.poisons.mh.kind..other.poisons.mh.rank,other.poisons.oh.kind..other.poisons.oh.rank;S.read();rest();assert(not row("poison"))
-- One hand only.
oh=nil;S.read();rest();e=row("poison");assert(e and not e.now[2].id and e.after[2].id)
S.Draw();assert(not S.lastDrawError)
saved=mockSaved and mockSaved() or nil
''')
    display.checked_layout(vm,"free")
    # Both weapons the wrong way round, and a switch that stops everything.
    vm=display.session("ROGUE",first=True)
    vm.globals().mockGoals=True
    vm.execute('''
local p=DeltaSimPresets[3]
local a,b=p.gear[16],p.gear[17]
-- A slow blade in the off hand, a fast one in the main hand.
local slow,fast
for id,i in pairs(DeltaSimCatalog.items) do
 if i.low and not i.leveling and not i.ranged and i.wt=="Sword" and DeltaSimProfiles.fits(i,16) and DeltaSimProfiles.fits(i,17) then
  local dps=(i.low+i.high)/2/i.speed
  if i.speed>=2.6 and (not slow or dps>slow.dps) then slow={id=id,dps=dps} end
  if i.speed<=1.8 and (not fast or dps<fast.dps) and i.q>=3 then fast={id=id,dps=dps} end
 end
end
p.gear[16],p.gear[17]=fast.id,slow.id;p.ench[16],p.ench[17]=1900,1900
'''+display.ROGUE_LOGIN.replace("d.durationVariation=0","d.durationVariation=0;d.goalsAuto=false")+READY.replace("DeltaSimDB.goalsAuto=true","")+'''
S.worth.wake();mockDrain(60000);assert(not row("hands") and not (S.worth.record() or {}).tips,"switched off")
DeltaSimDB.goalsAuto=true;rest()
local e=assert(row("hands"),"no advice for a fast blade in the main hand")
assert(e.now[1].id==S.live.gear[16] and e.after[1].id==S.live.gear[17] and e.focus.delta>e.focus.margin)
SlashCmdList.DELTASIM("");rest();E.navigate(1);press(e.name);press("Essayer sans l’équiper");mockDrain(60000)
assert(S.sheet.gear[16]==S.live.gear[17] and S.sheet.gear[17]==S.live.gear[16] and S.sheet.ench[16]==S.live.ench[17])
assert(S.same(S.sheet.poisons,S.loot.baseline().poisons),"a poison belongs to the hand")
''')
    print("Free advice: poisons, weapons swapped, enchants missing, same numbers as a direct simulation, tried and undone OK")

def bare():
    """The pieces without an enchant: the best one for each, measured with the window closed, then all of them at once. A place
    that nothing improves is not told. The list of the workshop keeps to these pieces."""
    LOGIN=display.ROGUE_LOGIN.replace("d.durationVariation=0","d.durationVariation=0;d.goalsAuto=false")
    vm=display.session("ROGUE",first=True)
    vm.globals().mockGoals=True
    vm.execute('''
local ench=DeltaSimPresets[3].ench
was={[9]=ench[9],[10]=ench[10],[15]=ench[15]}
assert(was[9] and was[10] and was[15]);ench[9],ench[10],ench[15]=nil,nil,nil
Auctionator={API={v1={GetAuctionPriceByItemID=function() return 20000 end}}}
C_TradeSkillUI={GetRecipeSchematic=function(id) return {reagentSlotSchematics={{required=true,quantityRequired=4,reagents={{itemID=10940}}}}} end}
'''+LOGIN+'''
S,M,E,W,K=DeltaSim,DeltaSimProfiles,DeltaSim.essential,DeltaSim.workshop,DeltaSim.tips
function rest() S.worth.wake();mockDrain(600000);assert(not S.worth.lastError and not S.worth.awake and not S.lastDrawError,S.worth.lastError or S.lastDrawError) end
function row() for _,e in ipairs(K.rows()) do if e.key=="tip/bare" then return e end end end
-- Nothing is measured when the search is off: the pieces, and the way to their list.
local e=assert(row());assert(not e.focus and e.go and #e.charms==5 and not e.charms[1].enchant and not e.charms[1].wait)
SlashCmdList.DELTASIM("");E.navigate(1);E.tip=e.key;assert(seen("Voir") and seen(S.names.of(S.live.gear[9])))
for _,c in ipairs(S.layout()) do assert(c.k~="label" or c.text~="…","a number that nobody measures") end
S.frame:Hide();DeltaSimDB.goalsAuto=true;assert(row().charms[1].wait);rest()
e=assert(row(),"no advice for three bare pieces")
local r=e.focus
-- The shoulders, whose enchants come with a later phase, and the bow that nobody draws left the list. The three others are there
-- with their best enchant.
assert(#e.charms==3 and r and r.delta>r.margin and r.samples==K.firm and e.name:find("^3 "))
local base=S.loot.baseline();local other=M.copy(base);e.apply(other)
for _,c in ipairs(e.charms) do assert(c.enchant and c.sure and c.price=="8,0 po" and other.ench[c.slot]==c.enchant.id and not base.ench[c.slot],c.slot) end
local a,b=DeltaSimEngine.Run(M.build(base,DeltaSimDB),r.samples,S.seed),DeltaSimEngine.Run(M.build(other,DeltaSimDB),r.samples,S.seed)
local delta,margin=S.pairedDiff(a.samples,b.samples,r.samples)
assert(math.abs(delta-r.delta)<1e-9 and math.abs(margin-r.margin)<1e-9,"not the numbers of a direct simulation")
-- As good as what this character had there, or better.
local old=M.copy(base);for slot,id in pairs(was) do old.ench[slot]=id end
local c=DeltaSimEngine.Run(M.build(old,DeltaSimDB),r.samples,S.seed)
local gap,room=S.pairedDiff(c.samples,b.samples,r.samples);assert(gap>-room-.5,gap.." "..room)
-- On the page: above the bags, each piece with its number, and the piece that was read at first stays.
SlashCmdList.DELTASIM("");E.tip=nil;rest();E.navigate(1);S.Draw()
local v=S.essentialModel();assert(v.items[1].key=="tip/bare" and not v.selected.free)
press(e.name);display=S.layout()
for _,c in ipairs(e.charms) do assert(seen(S.describe.enchant(c.enchant)),c.slot) end
-- One click opens the list of a place, another one the list of the three places.
press("Voir dans l’atelier")
local R=W.rooms.pieces
assert(E.page==5 and R.aspect=="enchant" and R.whole=="bare")
local places={};for _,q in ipairs(R.shown) do places[q.slot]=true end
assert(places[9] and places[10] and places[15] and not places[1] and not places[16] and seen("Manquants"))
press("Partout");assert(R.whole==true);places={};for _,q in ipairs(R.shown) do places[q.slot]=true end;assert(places[1] and places[16])
E.navigate(1);press("Essayer sans l’équiper");assert((S.message or ""):find("À l’essai : 3 enchantements",1,true),S.message);mockDrain(60000)
for slot in pairs(was) do assert(S.sheet.ench[slot]==other.ench[slot] and not S.live.ench[slot]) end
W.undo();mockDrain(60000)
-- The numbers come back with the character, without a fight.
local list=DeltaSimDB.characters;local saved=S.worth.record().tips;local n=0;for key in pairs(saved) do if key:find("^charm") then n=n+1 end end;assert(n>6)
''')
    display.checked_layout(vm,"bare")
    print("Bare pieces: the best enchant of each, together as in a direct simulation, tried, and the list that keeps to them OK")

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
 function tip:SetPoint(a,relative,_,x,y)self.anchor,self.corner,self.x,self.y=relative,a,x,y end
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
assert(a.anchor==frame,"no room beside the page: beside the button")
-- With room on the left, over the character, both tooltips leave the page alone and stand at the height of the button.
function UIParent:GetWidth()return 1400 end
function S.frame:GetLeft()return 900 end
function S.frame:GetRight()return 1500 end
function S.frame:GetEffectiveScale()return self.scale end
function frame:GetTop()return 500 end
frame.scripts.OnEnter(frame)
assert(a.anchor==UIParent and a.corner=="TOPRIGHT" and b.anchor==a and math.abs(a.x-((900+S.paneX)*S.frame.scale-6))<1e-6 and math.abs(a.y-500*S.frame.scale)<1e-6)
frame.scripts.OnLeave(frame)
-- A button whose tooltip would only repeat its label stays silent, and still knows the mouse.
local quiet;for _,f in ipairs(mockFrames) do if f.kind=="Button" and f.shown and f.echo and not f.itemID then quiet=f end end
assert(quiet);GameTooltip.shown=false;quiet.scripts.OnEnter(quiet);assert(not GameTooltip.shown and not S.hovered());quiet.scripts.OnLeave(quiet)
-- Every page and room takes the same place.
local w,h=S.extent()
for _,cmd in ipairs({"atelier","boss","combat","reglages","sacs"}) do SlashCmdList.DELTASIM(cmd);S.stop();local a,b=S.extent();assert(a==w and b==h and S.frame.scale<.8 and not S.lastDrawError,cmd) end
''')
    print("Small screen: 820x560, native tooltips of both pieces, same size on every page OK")

if __name__=="__main__":
    import parallel
    parallel.run("essential",[("words",()),("advice",()),("tour",()),("together",()),("drop",()),("free",()),("bare",()),("estimates",()),("small_screen",())])
    print("Main window against its numbers OK")
