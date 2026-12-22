"""F4 · Display choice, combat context and Essentiel controller across mock client sessions.

Each session is a new Lua machine, as after a login. Add --zip <archive> to test a release.
--make-save rebuilds tests/saved_0182.lua by running the v0.18.2 sources from Git."""
import subprocess,sys
from pathlib import Path
import modules,ui
from lupa.lua51 import LuaRuntime

V0182="295f62bb27b45a70e928f16b69a12a76a7fbddf8"
HELPERS=ui.read("tests/display.lua")

def session(token="ROGUE",saved=None,first=False,guid="Mock-1",level=60,source=None):
    """A logged-out client. `source` reads the addon files of another revision."""
    if source:
        vm=LuaRuntime(unpack_returned_tuples=True)
        vm.execute(ui.read("tests/mock.lua"))
        for f in source("DeltaSim/DeltaSim.toc").splitlines():
            if f.endswith(".lua"):vm.execute(source("DeltaSim/"+f),name=f)
        for f in ("tests/loot_mock.lua","tests/auto_mock.lua"):vm.execute(ui.read(f),name=f)
    else:
        vm=modules.load(token)
    g=vm.globals()
    g.mockGuid,g.mockLevel,g.mockSavedAsIs=guid,level,first
    vm.execute("function UnitGUID()return mockGuid end function UnitLevel()return mockLevel end")
    if saved:g.DeltaSimDB=vm.execute("return "+saved)
    vm.execute(HELPERS,name="tests/display.lua")
    return vm

def run(vm,code,name="display"):
    return vm.execute(code,name=name)

def checked_layout(vm,name):
    """Every command stays inside the window and no two click regions overlap."""
    g=vm.globals()
    s=g.DeltaSim
    s.Draw()
    assert not s.lastDrawError,(name,s.lastDrawError)
    hits=[]
    cmds=list(s.layout().values())
    wide,high=s.extent()
    for c in cmds:
        assert c.x>=0 and c.y>=0 and c.x+c.w<=wide+.01 and c.y+c.h<=high+.01,(name,c.k,c.text,c.x,c.y,c.w,c.h)
        if c.k=="hit":
            for o in hits:
                assert (c.x>=o.x+o.w or o.x>=c.x+c.w or c.y>=o.y+o.h or o.y>=c.y+c.h),(name,c.tip,o.tip)
            hits.append(c)
    return cmds

ROGUE_LOGIN='''
mockBags[0]={mockItem(17068),mockItem(8250),mockItem(18821),mockItem(9492),mockItem(12590)}
mockEvent("ADDON_LOADED","DeltaSim")
local d=DeltaSimDB
if not next(d.characters or {}) then d.talentString=DeltaSimPresets[3].code;d.duration=45;d.durationVariation=0 end
mockEvent("PLAYER_ENTERING_WORLD");mockDrain(60000)
'''

def first_install():
    vm=session(first=True)
    run(vm,ROGUE_LOGIN+'''
local S=DeltaSim
local D,V,L=S.display,S.verdict,S.loot
assert(DeltaSimDB.displayDefault=="essential" and DeltaSimDB.lootAuto)
assert(not S.frame and S.live and D.essential() and not D.chosen() and D.shown()=="essential")
assert(S.auto.done==S.auto.total and S.auto.total==5)
-- The answer is on the tooltip before the window was ever opened.
local tip=GameTooltip
for j,item in ipairs(L.bags) do
 tip:hover(item.link);mockDrain(60000)
 local v=V.current(item)
 local body=tip:body()
 assert(v.delta and v.samples and v.samples>=24,item.name)
 -- A thin line, the answer, the gauge, the precision, what is left out, then the other slot.
 local best=v.rows[v.best]
 assert(tip:NumLines()==2+4+(best.partial and 1 or 0)+(#item.slots==1 and 0 or 1),body)
 local first=body:match("^[^\\n]+\\n([^\\n]+)")
 assert(first:find((V.phrase(best)),1,true) and first:find(best.delta<0 and "-%d+[%d,]* DPS|r$" or "+%d+[%d,]* DPS|r$"),body)
 assert(#item.slots==1 or first:find(DeltaSimProfiles.slotNames[v.slot],1,true),body)
 assert(body:find("À [%d,]+ DPS près, avec tes réglages") and not body:find("combats",1,true) and not body:find("±",1,true),body)
 -- Shift adds the precision, the enchant used, the reasons and the context.
 function IsShiftKeyDown()return true end
 mockEvent("MODIFIER_STATE_CHANGED","LSHIFT",1)
 local long=tip:body()
 assert(long:find(v.samples.." combats",1,true) and long:find("± ",1,true) and long:find("Contexte",1,true),long)
 assert(long:find(V.label(v),1,true) and long:find(V.amount(v),1,true) and long:find(DeltaSimProfiles.slotNames[v.slot],1,true),long)
 function IsShiftKeyDown()return false end
 mockEvent("MODIFIER_STATE_CHANGED","LSHIFT",0)
 -- The lines added for the detail are emptied, as in the expert tooltip.
 assert(tip:body():gsub("\\n+$","")==body)
 tip:Hide()
end
assert(not S.frame)
local calls=engineCalls
SlashCmdList.DELTASIM("");mockDrain(60000)
assert(S.frame:IsShown() and not S.lastDrawError and S.results and not S.busy)
local v=assert(S.essentialModel())
assert(v.page==1 and v.unit=="DPS" and v.value==S.results.dps and v.level==60 and v.class=="Voleur")
assert(v.subtitle:find(DeltaSimDB.iterations.." combats",1,true),v.subtitle)
assert(#v.contexts>=3 and v.contexts[1].label=="Solo" and v.contexts[1].tip:find("niveau 63",1,true) and v.action and v.action.run and not v.reset)
for _,slot in ipairs(DeltaSimProfiles.slots) do
 local data=v.slots[slot]
 assert(data.id==S.live.gear[slot] and (not data.id or data.inventory==slot) and not data.changed)
end
assert(seen("Ton équipement") and not seen("Préparation"))
for _,line in ipairs(printed) do assert(not line:find("Nouvelle fenêtre",1,true),line) end
assert(not D.chosen() and DeltaSimDB.characters["Mock-1"].display==nil)
''')
    cmds=checked_layout(vm,"first install")
    assert any(c.k=="model" for c in cmds)
    saved=logout(vm)
    again=session(saved=saved)
    run(again,ROGUE_LOGIN+'''
local S=DeltaSim
assert(DeltaSimDB.displayDefault=="essential" and S.display.essential() and not S.display.chosen())
SlashCmdList.DELTASIM("");mockDrain(60000)
assert(S.essentialModel() and seen("Ton équipement"))
''')
    print("First install: Essentiel by default, verdict on the tooltip before the window, model and reconnection OK")
    return saved

def installs():
    two_characters(first_install())

def logout(vm):
    return run(vm,'mockEvent("PLAYER_LOGOUT");return serialize(DeltaSimDB)')

def two_characters(saved):
    first=session(saved=saved)
    run(first,ROGUE_LOGIN+'''
local S=DeltaSim
SlashCmdList.DELTASIM("expert");mockDrain(60000)
assert(S.display.current()=="expert" and S.display.chosen() and S.state.display=="expert")
assert(DeltaSimDB.displayDefault=="essential" and not S.essentialModel() and seen("Préparation"))
''')
    saved=logout(first)
    other=session(saved=saved,guid="Mock-2")
    run(other,ROGUE_LOGIN+'''
local S=DeltaSim
assert(S.display.essential() and not S.display.chosen())
SlashCmdList.DELTASIM("");mockDrain(60000)
assert(S.essentialModel() and S.state~=DeltaSimDB.characters["Mock-1"])
assert(DeltaSimDB.characters["Mock-1"].display=="expert" and DeltaSimDB.characters["Mock-2"].display==nil)
''')
    saved=logout(other)
    back=session(saved=saved)
    run(back,ROGUE_LOGIN+'''
local S=DeltaSim
SlashCmdList.DELTASIM("");mockDrain(60000)
assert(S.display.current()=="expert" and not S.essentialModel() and seen("Préparation"))
SlashCmdList.DELTASIM("affichage essentiel")
assert(S.display.essential() and S.essentialModel() and DeltaSimDB.characters["Mock-2"].display==nil)
SlashCmdList.DELTASIM("affichage")
assert(printed[#printed]:find("Essentiel",1,true))
''')
    print("Two characters: one choice each, kept across logins, account default untouched OK")

# The same steps run on the v0.18.2 sources when the fixture is built and on the
# current sources in the test. Everything they produce must be identical.
OLD_SESSION='''
mockBags[0]={mockItem(17068),mockItem(8250),mockItem(18821)}
mockEvent("ADDON_LOADED","DeltaSim")
local d=DeltaSimDB
if not d.characters then
 d.talentString=DeltaSimPresets[3].code
 d.duration=120;d.durationVariation=0;d.iterations=60;d.budget=8
 d.target.armor=3400;d.target.level=62;d.target.faerieFire=true;d.target.count=2
 DeltaSim.encounter.normalize(d)
end
mockEvent("PLAYER_ENTERING_WORLD");mockDrain(60000)
local S,M=DeltaSim,DeltaSimProfiles
local tip=GameTooltip
tip:hover(mockBags[0][1]);mockDrain(60000)
local body=tip:body()
tip:Hide()
SlashCmdList.DELTASIM("");mockDrain(60000)
local first=not S.state.wishes
if first then
 M.toggleBuff(S.sheet,"battleShout");S.changed()
 S.insights.toggle(8250)
 S.state.saved=S.state.saved or {}
 local copy=M.copy(S.sheet);copy.name="Raid sans cri"
 table.insert(S.state.saved,copy)
 S.simulate(false,true);mockDrain(60000)
end
local dps,samples=S.results.dps,S.results.iterations
local tab,labels=S.tab,{}
for _,c in ipairs(S.layout()) do if c.k=="label" and c.y>=60 and c.y<100 then labels[#labels+1]=c.text end end
mockEvent("PLAYER_LOGOUT")
return serialize({saved=DeltaSimDB,dps=dps,samples=samples,body=body,calls=engineCalls,tab=tab,tabs=labels})
'''

def make_save():
    def old(path):
        return subprocess.check_output(["git","show",V0182+":"+path]).decode("utf-8-sig")
    first=session(source=old,first=True)
    first.execute(OLD_SESSION)
    saved=first.eval("serialize(DeltaSimDB)")
    second=session(source=old,saved=saved,first=True)
    two=second.execute(OLD_SESSION)
    sys.path.insert(0,"tools")
    import eol
    text=("-- Saved variables written by the v0.18.2 sources ("+V0182[:7]+") in the mock client, and what\n"
          "-- the same sources produce at the next login. Rebuild with python tests/display.py --make-save.\n"
          "return {saved="+saved+",\nrelog="+two+"}\n")
    eol.write("tests/saved_0182.lua",text,crlf=True)
    print("tests/saved_0182.lua rebuilt from",V0182[:7])

def legacy_save():
    fixture=ui.read("tests/saved_0182.lua")
    vm=session(first=True)
    vm.globals().fixture=vm.execute(fixture)
    vm.execute('DeltaSimDB=DeltaSimProfiles.copy(fixture.saved);DeltaSimDB.displayDefault,DeltaSimDB.sanctuary="essential","told";DeltaSimDB.characters["Mock-1"].display="expert";DeltaSimDB.characters["Mock-1"].sanctuary=true')
    report=vm.execute(OLD_SESSION)
    vm.globals().report=vm.execute("return "+report)
    run(vm,'''
local S=DeltaSim
local old,new=fixture.relog,report
-- A character that chose the nine tabs since 0.23 keeps them, with every number, tooltip line and saved value of 0.18.2.
assert(DeltaSimDB.displayDefault=="essential" and S.display.current()=="expert" and S.display.chosen())
assert(new.tab==old.tab and S.same(new.tabs,old.tabs) and #new.tabs==9,#new.tabs)
-- Every roll has its own stream since docs/MOTEUR.md: the same sheet gives the same DPS within the noise of sixty fights,
-- never the same digits. Over 3 000 fights the two engines are 1.8 DPS apart, 1.2 standard errors.
assert(new.samples==old.samples and math.abs(new.dps-old.dps)<35,new.dps.." vs "..old.dps)
assert(new.body==old.body,new.body.."\\n"..old.body)
local added={displayDefault="essential",sanctuary="told",goalsAuto=false}
for k,v in pairs(added) do assert(new.saved[k]==v,k);new.saved[k]=nil end
-- A later version may refuse the comparisons memorized by 0.18.2 and compute them again.
local state,was=new.saved.characters["Mock-1"],old.saved.characters["Mock-1"]
local build=S.auto.inputs().build
assert(state.display=="expert" and state.sanctuary);state.display,state.sanctuary=nil,nil
if build~=was.lootMemo.context.build then
 assert(new.calls>old.calls)
 new.calls=old.calls
 state.lootMemo.context.build=was.lootMemo.context.build
 if state.plannerMemo then state.plannerMemo.context.build=was.plannerMemo.context.build end
end
assert(new.calls==old.calls,new.calls.." vs "..old.calls)
assert(S.same(new.saved,old.saved),difference(new.saved,old.saved))
assert(state.wishes[8250] and #state.saved==1 and state.saved[1].name=="Raid sans cri" and not state.sheet.buffs.battleShout)
assert(new.saved.target.armor==3400 and new.saved.target.count==2 and new.saved.duration==120 and new.saved.budget==8)
-- The new window is named once, in the chat, and never forced on such a character.
local notices=0
for _,line in ipairs(printed) do if line:find("Nouvelle fenêtre principale",1,true) then notices=notices+1 end end
assert(notices==0,notices)
S.frame:Hide();SlashCmdList.DELTASIM("");mockDrain(60000)
for _,line in ipairs(printed) do if line:find("Nouvelle fenêtre principale",1,true) then notices=notices+1 end end
assert(notices==0 and not S.essentialModel())
''')
    # Everyone else moves to the main window once, with the same sheet, settings and results.
    vm=session(first=True)
    vm.globals().fixture=vm.execute(fixture)
    vm.execute("DeltaSimDB=DeltaSimProfiles.copy(fixture.saved)")
    vm.globals().report=vm.execute("return "+vm.execute(OLD_SESSION))
    run(vm,'''
local S=DeltaSim
local old,new=fixture.relog,report
assert(DeltaSimDB.displayDefault=="essential" and DeltaSimDB.sanctuary=="told" and S.display.essential() and not S.display.chosen())
assert(S.essentialModel() and math.abs(new.dps-old.dps)<35 and new.samples==old.samples and new.tab==1)
local state,was=new.saved.characters["Mock-1"],old.saved.characters["Mock-1"]
assert(S.same(state.sheet,was.sheet),difference(state.sheet,was.sheet));assert(S.same(state.saved,was.saved) and S.same(state.wishes,was.wishes))
for k,v in pairs(old.saved) do if k~="characters" then assert(S.same(new.saved[k],v),k) end end
local notices=0
for _,line in ipairs(printed) do if line:find("Nouvelle fenêtre principale",1,true) then notices=notices+1 end end
assert(notices==1,notices)
SlashCmdList.DELTASIM("expert");assert(not S.essentialModel() and S.display.chosen() and #(function() local t={};for _,c in ipairs(S.layout()) do if c.k=="label" and c.y>=60 and c.y<100 then t[#t+1]=c end end;return t end)()==9)
-- A choice of the nine tabs is not undone at the next login.
mockEvent("PLAYER_LOGOUT");S.display.init(DeltaSimDB);assert(S.display.current()=="expert")
''')
    # Reported in game, 22 December 2026: "nothing changed". The nine tabs had been chosen before the main
    # window existed. It opens once for such a character too, then its next choice is kept.
    vm=session(first=True)
    vm.globals().fixture=vm.execute(fixture)
    vm.execute('DeltaSimDB=DeltaSimProfiles.copy(fixture.saved);DeltaSimDB.sanctuary="told";DeltaSimDB.displayDefault="essential";DeltaSimDB.characters["Mock-1"].display="expert"')
    run(vm,ROGUE_LOGIN+'''
local S=DeltaSim
SlashCmdList.DELTASIM("");mockDrain(60000)
assert(S.essentialModel() and seen("Ton équipement") and not S.display.chosen())
local told=0;for _,line in ipairs(printed) do if line:find("Nouvelle fenêtre principale",1,true) then told=told+1 end end;assert(told==1,told)
press("Réglages");assert(seen("DeltaSim "..S.auto.build))
SlashCmdList.DELTASIM("expert");assert(not S.essentialModel() and seen(S.auto.build))
S.frame:Hide();SlashCmdList.DELTASIM("");mockDrain(60000);assert(S.display.current()=="expert" and not S.essentialModel())
''')
    print("Saved variables of 0.18.2: a chosen Expert kept, the others moved once, same DPS, tooltip, calls and saved file as 0.18.2 itself OK")

def round_trip():
    vm=session()
    run(vm,ROGUE_LOGIN+'''
local S,M=DeltaSim,DeltaSimProfiles
local D,L,P=S.display,S.loot,S.planner
DeltaSimDB.iterations=60
SlashCmdList.DELTASIM("expert");mockDrain(60000)
S.insights.toggle(8250)
assert(M.equip(S.sheet,16,19019));S.changed()
M.toggleBuff(S.sheet,"battleShout");S.changed()
S.state.saved={M.copy(S.sheet)}
S.simulate(false,true);mockDrain(60000)
L.open(1);L.select(L.bags[1]);mockDrain(60000)
P.open(1);P.query="8250";P.run();mockDrain(60000)
S.tab=5;S.Draw()
local function picture()
 return {db=M.copy(DeltaSimDB),sheet=M.copy(S.sheet),live=M.copy(S.live),seed=S.seed,tab=S.tab,slot=S.slot,mode=S.mode,
  page=S.page,query=S.query,source=L.source,rows=#P.rows,known=M.copy(P.known)}
end
local before=picture()
local results,previous,pick,plan,first=S.results,S.previous,L.pick,L.bags[1].result,P.rows[1]
local bagResults={}
for j,item in ipairs(L.bags) do bagResults[j]=item.result end
-- A hover may refine a noisy comparison. Let it finish before counting fights.
GameTooltip:hover(L.bags[2].link);mockDrain(60000)
for j,item in ipairs(L.bags) do bagResults[j]=item.result end
local calls=engineCalls
local expert=GameTooltip:body()
assert(expert:find(" combats",1,true) and expert:find("± ",1,true) and expert:find("Épaules",1,true),expert)
-- To Essentiel: nothing is recomputed, the sheet is the same table and the tooltip changes its wording only.
assert(D.set("essential") and D.essential() and S.tab==1 and S.essentialModel())
local short=GameTooltip:body():gsub("\\n+$","")
assert(select(2,short:gsub("\\n",""))==3 and short:find("Moins bien que tes épaulières",1,true) and not short:find("combats",1,true),short)
assert(S.essentialModel().value==results.dps)
mockDrain(60000)
assert(engineCalls==calls and not S.busy and not P.running)
-- And back: the expert tab, the results and every saved value are the ones left behind.
assert(D.set("expert") and S.tab==5 and not S.essentialModel())
assert(GameTooltip:body():gsub("\\n+$","")==expert,GameTooltip:body())
GameTooltip:Hide()
mockDrain(60000)
local after=picture()
before.db.characters["Mock-1"].display=nil;after.db.characters["Mock-1"].display=nil
assert(S.same(before,after),difference(before,after))
assert(S.results==results and S.previous==previous and L.pick==pick and L.bags[1].result==plan and P.rows[1]==first)
for j,item in ipairs(L.bags) do assert(item.result==bagResults[j],j) end
assert(engineCalls==calls and S.state.wishes[8250] and #S.state.saved==1 and S.sheet.gear[16]==19019 and not S.sheet.buffs.battleShout)
-- The pages of the main window never move the tab of the nine others.
S.tab=3;D.set("essential");assert(S.tab==1)
for page=1,4 do S.essential.navigate(page);S.Draw();assert(S.tab==1 and S.essentialModel().page==page) end
S.essential.navigate(1);D.set("expert");assert(S.tab==3)
assert(engineCalls==calls)
''')
    print("Round trip: sheet, talents, preparation, favorites, saves, results, caches and tab kept, no new fight OK")

MID_RUN='''
local S,M=DeltaSim,DeltaSimProfiles
local D,L,P=S.display,S.loot,S.planner
DeltaSimDB.iterations=1000
SlashCmdList.DELTASIM("auto off")
local out={}
local function flip(steps)
 if not toggle then return end
 for i=1,steps do advance() end
 assert(S.busy or P.running,"nothing running at the change")
 local progress=S.progress
 D.toggle()
 assert((S.busy or P.running) and S.progress==progress)
 for i=1,3 do advance() end
 D.toggle()
 assert(S.busy or P.running)
end
SlashCmdList.DELTASIM("");flip(1);mockDrain(60000)
out.dps,out.stdev,out.n=S.results.dps,S.results.stdev,S.results.iterations
L.open(1);L.bags[1].result=nil;L.select(L.bags[1]);flip(1);mockDrain(60000)
assert(L.bags[1].result.n==60)
L.calculate(L.bags[1],1000);flip(2);mockDrain(60000)
out.rows={}
for j,row in ipairs(L.bags[1].result.rows) do out.rows[j]={row.delta,row.margin,row.dps,L.bags[1].result.n} end
P.open(1);P.query="12590";P.run();flip(1);mockDrain(60000)
out.plan={}
for j,q in ipairs(P.rows) do out.plan[j]={q.slot,q.value.delta,q.value.margin,q.value.n} end
out.calls=engineCalls
return serialize(out)
'''

def change_during_calculation():
    reports=[]
    for toggle in (False,True):
        vm=session()
        vm.globals().toggle=toggle
        reports.append(run(vm,ROGUE_LOGIN+MID_RUN))
    vm=session()
    vm.globals().a,vm.globals().b=vm.execute("return "+reports[0]),vm.execute("return "+reports[1])
    run(vm,'''
assert(#a.rows==2 and #a.plan>0 and a.n==1000)
assert(DeltaSim.same(a,b),difference(a,b))
''')
    print("Change during a sheet series, a loot comparison and an analysis: no interruption, identical results and calls OK")

SAME='''
local S,M=DeltaSim,DeltaSimProfiles
local L,V,P=S.loot,S.verdict,S.planner
if essential then SlashCmdList.DELTASIM("essentiel") else SlashCmdList.DELTASIM("expert") end
mockDrain(60000)
assert(S.display.current()==(essential and "essential" or "expert") and (S.essentialModel()~=nil)==essential)
local out={seed=S.seed,unit=S.unit,items={},plan={}}
if S.ep then out.score=S.profile().score else out.dps,out.stdev,out.n=S.results.dps,S.results.stdev,S.results.iterations end
for j,item in ipairs(L.bags) do
 GameTooltip:hover(item.link);mockDrain(60000);GameTooltip:Hide()
 local r=item.result or S.auto.cached(item.key)
 local v=V.current(item)
 local rows={}
 for k,row in ipairs(r.rows) do rows[k]={row.slot,row.delta,row.margin,row.dps or row.score,v.rows[k].status,row.error} end
 out.items[j]={item.id,r.n,r.dps or r.score,rows,v.status,v.slot,v.delta,v.margin,v.samples}
end
if essential then S.display.advanced(8) end
P.open(1)
mockDrain(200000)
for j=1,math.min(8,#P.rows) do
 local q=P.rows[j]
 out.plan[j]={q.v.id,q.slot,q.value and q.value.delta,q.value and q.value.margin,q.value and q.value.n}
end
out.calls=engineCalls
return serialize(out)
'''
CLASS_LOGIN='''
local x=DeltaSim.class.builds[1]
function UnitName()return "Elara" end
function GetInventoryItemID(unit,slot)return x.gear[slot] end
function GetInventoryItemLink(unit,slot)if x.gear[slot] then return mockItem(x.gear[slot],x.ench[slot]) end end
mockBags[0]={mockItem(12082),mockItem(11926),mockItem(15062),mockItem(17075)}
DeltaSimDB={duration=45,durationVariation=0,iterations=60,displayDefault="expert",
 characters={["Mock-1"]={talentString=x.code,useEP=useEP or nil}}}
mockEvent("ADDON_LOADED","DeltaSim");mockEvent("PLAYER_ENTERING_WORLD");mockDrain(200000)
'''

def same_result(token,ep):
    reports=[]
    for essential in (False,True):
        vm=session(token)
        vm.globals().essential,vm.globals().useEP=essential,ep
        reports.append(run(vm,(ROGUE_LOGIN if token=="ROGUE" else CLASS_LOGIN)+SAME))
    vm=session()
    vm.globals().a,vm.globals().b=vm.execute("return "+reports[0]),vm.execute("return "+reports[1])
    run(vm,'''
assert(#a.items>=4 and a.seed==b.seed)
assert(DeltaSim.same(a,b),difference(a,b))
''')
    print(token,"EP" if ep else "DPS","· same sheet, seed and conditions: identical results, verdicts and calls in both displays")

NAVIGATION='''
local S,M=DeltaSim,DeltaSimProfiles
local D,L,P,E=S.display,S.loot,S.planner,S.essential
DeltaSimDB.iterations=60
SlashCmdList.DELTASIM("essentiel");mockDrain(60000)
local function model() S.Draw();assert(not S.lastDrawError,S.lastDrawError);return assert(S.essentialModel()) end
local v=model()
-- Équipement: the sentence counts the clear gains of the bags, and the list starts with them.
local gains=0
for _,item in ipairs(L.bags) do local r=S.verdict.current(item);if r.direction=="gain" and not r.partial then gains=gains+1 end end
assert(v.page==1 and v.value==S.results.dps and v.selected and v.selected.focus.direction=="gain" and #v.items==5 and v.source==1)
assert(gains>0 and #v.hold.gains==gains and v.sub:find(gains>1 and "^"..gains.." pièces que tu possèdes sont mieux" or "^1 pièce que tu possèdes est mieux"),v.sub)
for _,item in ipairs(L.bags) do
 local other=S.verdict.current(item)
 if other.direction=="gain" and not other.partial then assert(other.delta<=v.items[1].verdict.delta) end
end
-- The character wears the answer: an arrow where something better is owned, a question where it is close.
for _,slot in ipairs(M.slots) do
 local m=v.marks[slot]
 assert((m.mark=="up")==(v.hold.better[slot]~=nil) and m.fn and not m.lit and not m.dim and not m.selected,slot)
end
-- Gains first, both hands kept, and a try on the simulated sheet only.
local last=1
for _,e in ipairs(v.items) do
 local r=({gain=1,uncertain=2,loss=5,equal=4})[e.verdict.direction] or 6
 if e.verdict.partial then r=2 end
 assert(r>=last,e.name);last=r
end
local weapon
for _,e in ipairs(v.items) do if e.id==17068 then weapon=e end end
assert(#weapon.rows==2 and weapon.rows[1].slot==16 and weapon.rows[2].slot==17 and weapon.focus==weapon.rows[weapon.verdict.best])
for _,row in ipairs(weapon.rows) do
 assert(row.old.id==S.live.gear[row.slot] and row.old.enchantInfo.id==S.live.ench[row.slot] and row.samples and row.margin and row.unit=="DPS")
end
weapon.open();v=model()
assert(L.pick==weapon.item and v.selected.id==17068)
local other=v.selected.rows[v.selected.focus.slot==16 and 2 or 1]
other.choose();v=model()
assert(v.selected.focus.slot==other.slot and v.selected.focus.selected and not v.selected.rows[other.slot==16 and 2 or 1].selected)
v.selected.rows[v.selected.verdict.best].choose();v=model()
local slot=v.selected.focus.slot
assert(v.action.label=="Essayer sur la fiche")
local talents,buffs,wornGear=M.copy(S.sheet.talents),M.copy(S.sheet.buffs),M.copy(S.live.gear)
press("Essayer sur la fiche");mockDrain(60000)
v=model()
assert(v.page==1 and S.sheet.gear[slot]==17068 and S.live.gear[slot]~=17068 and S.same(S.live.gear,wornGear))
assert(v.slots[slot].changed and v.slots[slot].slot==slot and not v.slots[slot].inventory and v.gear[slot]==17068 and v.marks[slot].tried.id==17068)
assert(v.reset and v.value==S.results.dps and S.results.delta and seen("essai") and seen("DPS avec la tenue essayée"))
-- Back to the worn equipment. Talents and preparation are not reset.
M.toggleBuff(S.sheet,"battleShout");S.changed();S.simulate(false,true);mockDrain(60000)
buffs=M.copy(S.sheet.buffs)
press("Remettre ma vraie tenue");mockDrain(60000)
v=model()
assert(S.sheet.gear[slot]==S.live.gear[slot] and not v.reset and v.slots[slot].inventory==slot and seen("DPS avec ta tenue"))
assert(S.same(S.sheet.talents,talents) and S.same(S.sheet.buffs,buffs) and not S.sheet.buffs.battleShout and v.value==S.results.dps)
-- One slot: a click on the character shows what is owned for it, a second click goes back.
E.pickSlot(16);v=model()
assert(v.page==1 and v.chart and v.chart.slot==16 and v.title=="Main droite" and v.marks[16].selected and not v.items)
assert(#v.chart.options>0 and v.chart.selected and v.chart.selected.tier==0 and v.back)
for _,o in ipairs(v.chart.options) do assert(o.verdict.slot==16 and o.value.delta>0,o.name) end
press("Mes objets");v=model();assert(v.items and not v.chart)
E.pickSlot(16);E.pickSlot(16);assert(model().items);E.pickSlot(16);E.pickSlot(15);assert(model().chart.slot==15)
E.navigate(1)
-- Sources: recent loot, then a closed and an open bank.
press("Butin");v=model()
assert(v.source==2 and L.source==2)
press("Banque");v=model()
assert(v.source==3 and #v.items==0 and v.empty:find("banque",1,true))
mockBags[6]={mockItem(19120)}
mockEvent("BANKFRAME_OPENED");mockDrain(60000);v=model()
assert(#v.items==1 and v.items[1].id==19120 and v.items[1].focus.delta)
mockEvent("BANKFRAME_CLOSED");mockDrain(60000)
-- Advanced shortcuts open the expert window for a visit. The choice stays Essentiel.
SlashCmdList.DELTASIM("boss")
assert(S.tab==5 and D.essential() and D.visiting() and not S.essentialModel() and seen("Préparation"))
S.frame:Hide();SlashCmdList.DELTASIM("");mockDrain(60000)
assert(not D.visiting() and S.tab==1 and S.essentialModel())
SlashCmdList.DELTASIM("tenue");mockDrain(400000)
assert(S.tab==8 and P.mode==6 and D.visiting() and not S.essentialModel())
SlashCmdList.DELTASIM("sacs");assert(not D.visiting() and S.essentialModel().page==1 and S.essentialModel().items)
for _,q in ipairs({{"up",2},{"objectifs",2},{"combat",3},{"reglages",4},{"sacs",1}}) do
 SlashCmdList.DELTASIM(q[1]);mockDrain(60000);assert(S.essentialModel().page==q[2] and not D.visiting() and not P.running and not S.lastDrawError,q[1])
end
SlashCmdList.DELTASIM("poids");mockDrain(200000)
assert(S.tab==2 and D.visiting() and S.weights)
SlashCmdList.DELTASIM("essentiel")
assert(not D.visiting() and S.tab==1 and S.essentialModel())
D.advanced(4);S.Draw();assert(S.tab==4 and seen("Préparation") and D.shown()=="expert")
D.leave();assert(S.tab==1 and S.essentialModel() and D.shown()=="essential")
-- A link in the chat opens the list on that piece, whatever the page.
E.navigate(4);SlashCmdList.DELTASIM("butin "..mockItem(18821));mockDrain(60000);v=model()
assert(v.page==1 and v.source==2 and v.selected.id==18821 and v.selected.focus.delta)
-- A sheet that cannot be simulated names what to fix and opens the right expert tab.
local kept=M.copy(S.sheet.talents)
S.sheet.talents={};S.sheet.needsTalents=true;S.changed()
v=model()
assert(v.value==nil and v.missing:find("talents",1,true) and v.repair.label=="Choisir mes talents")
press("Choisir mes talents")
assert(S.tab==3 and D.visiting() and D.essential() and seen("Préparation"))
S.sheet.talents=kept;S.sheet.needsTalents=nil;S.changed()
SlashCmdList.DELTASIM("essentiel");mockDrain(60000)
assert(S.essentialModel() and S.tab==1)
-- The settings lead to the nine tabs.
press("Réglages");press("Mode expert");press("Passer en expert")
assert(D.current()=="expert" and S.state.display=="expert" and seen("Préparation"))
-- Both expert headers carry the way back, from a visit as from a choice.
clickAt(600,30)
assert(D.essential() and S.tab==1 and S.essentialModel())
SlashCmdList.DELTASIM("boss");assert(D.visiting() and S.tab==5)
clickAt(600,30)
assert(D.essential() and not D.visiting() and S.tab==1 and S.essentialModel())
press("Réglages");press("Mode expert");press("Passer en expert")
assert(D.current()=="expert")
'''

def navigation():
    vm=session()
    run(vm,ROGUE_LOGIN+NAVIGATION)
    for page in (1,2,3,4):
        run(vm,'DeltaSim.display.set("essential");DeltaSim.essential.navigate(%d);mockDrain(200000)'%page)
        checked_layout(vm,"essential page %d"%page)
    for slot in (1,11,13,16,17,18):
        run(vm,'DeltaSim.essential.enter(1);DeltaSim.essential.pickSlot(%d);mockDrain(60000)'%slot)
        checked_layout(vm,"slot %d"%slot)
    print("Main window: list, one slot, both hands, try and reset, sources, bank, shortcuts, repair and return OK")

CONTEXTS='''
local S,M=DeltaSim,DeltaSimProfiles
local X,D=S.context,S.display
local d=DeltaSimDB
SlashCmdList.DELTASIM("essentiel");mockDrain(60000)
d.duration,d.durationVariation=180,5
d.target=M.copy(M.target);S.changed()
local c=X.current()
assert(c.key=="raid" and c.level==63 and c.targets==1 and c.raidBuffs and c.raidDebuffs and #c.warnings==0)
assert(X.recommended(60)=="raid" and X.recommended(27)=="solo")
-- The player's own encounter survives a tour of the named fights.
d.target.armor=4100;d.target.count=3;d.target.mob=8;d.target.faerieFire=true;d.duration=95;d.durationVariation=7
S.encounter.normalize(d);S.changed()
local own={duration=d.duration,variation=d.durationVariation,follow=d.followTarget,target=M.copy(d.target)}
local sheet=M.copy(S.sheet)
assert(X.current().key=="custom" and X.label(X.current()):find("Personnalisé",1,true))
local seen={}
for step=1,4 do
 local v=assert(S.essentialModel())
 for _,c in ipairs(v.contexts) do assert(c.tip:find("armure",1,true) and c.on==(({Solo="solo",Donjon="dungeon",Raid="raid",Perso="custom"})[c.label]==X.current().key),c.label) end
 press(({"Solo","Donjon","Raid","Perso"})[step]);mockDrain(60000)
 local now=X.current()
 seen[step]=now.key
 assert(S.same(S.sheet,sheet),"preparation or sheet changed by a context")
 assert(S.results and not S.busy)
 if now.key~="custom" then
  -- A named fight takes the armor of a creature of its level. Debuffs stay as the player set them.
  assert(d.target.armor==DeltaSimCreatures[d.target.level].armor and d.target.faerieFire and not d.target.count and not d.target.mob)
 end
end
assert(table.concat(seen," ")=="solo dungeon raid custom",table.concat(seen," "))
assert(S.same(own,{duration=d.duration,variation=d.durationVariation,follow=d.followTarget,target=d.target}),difference(own.target,d.target))
-- Solo with raid support is allowed and said.
SlashCmdList.DELTASIM("contexte solo")
c=X.current()
assert(c.key=="solo" and c.level==60 and c.armor==3566 and c.duration==15 and #c.warnings==2 and S.same(S.sheet,sheet))
assert(printed[#printed]:find("affaiblissements",1,true),printed[#printed])
SlashCmdList.DELTASIM("contexte donjon");assert(X.current().key=="dungeon" and X.current().armor==3677 and #X.current().warnings==0)
SlashCmdList.DELTASIM("contexte raid");assert(X.current().key=="raid" and X.current().armor==3731)
SlashCmdList.DELTASIM("contexte perso");assert(X.current().key=="custom" and d.target.count==3 and d.duration==95)
SlashCmdList.DELTASIM("contexte nimportequoi");assert(X.current().key=="custom")
-- The scenario buttons of the Combat tab and the named contexts are the same settings.
S.insights.preset(1);assert(X.current().key=="raid")
S.insights.preset(2);assert(X.current().key=="dungeon")
S.insights.preset(3);assert(X.current().key=="solo")
S.insights.preset(4);assert(X.current().key=="custom")
d.followTarget=true;assert(X.current().key=="custom" and X.current().follow)
'''

SETTINGS='''
local S,M=DeltaSim,DeltaSimProfiles
local D,E=S.display,S.essential
local d=DeltaSimDB
SlashCmdList.DELTASIM("essentiel");mockDrain(60000)
local function row(title)
 local v=assert(S.essentialModel());assert(v.page==4 and v.settings)
 for _,r in ipairs(v.settings.rows) do if r.title==title then return r end end
 error("no row "..title)
end
-- A switch shows what the option is worth, and changes that option only.
local function flip(title,get)
 local all=M.copy(d);local was=get()
 assert(row(title).on==was,title);press(title);assert(get()==not was and row(title).on==not was,title)
 press(title);assert(get()==was and S.same(all,d),title..": "..tostring(difference(all,d)))
end
for _,k in ipairs({"lootPopup","questPopup","reminders"}) do assert(d[k]~=false);d[k]=true end
press("Réglages");assert(S.essentialModel().page==4 and S.tab==1 and seen("Quand veux-tu être prévenu ?"))
flip("Au moment d’un jet de butin",function() return d.lootPopup~=false end)
flip("Devant une récompense de quête",function() return d.questPopup~=false end)
flip("À la montée de niveau",function() return d.reminders~=false end)
local on=d.lootAuto
press("Dans les infobulles");assert(d.lootAuto==not on);press("Dans les infobulles");assert(d.lootAuto==on);mockDrain(60000)
-- The fights are those of /dsim contexte. The player's own encounter comes back.
press("Mon combat")
for _,q in ipairs({{"Oui",true},{"Non",false},{"Auto",nil}}) do press(q[1]);assert(S.state.raids==q[2]);for _,o in ipairs(row("Conseiller des raids").options) do assert(o.on==(o.label==q[1])) end end
local own=M.copy(d.target);d.target.armor=4100;S.encounter.normalize(d);S.changed()
assert(S.context.current().key=="custom" and seen("Perso"))
for _,q in ipairs({{"Solo","solo"},{"Donjon","dungeon"},{"Raid","raid"},{"Perso","custom"}}) do
 press(q[1]);assert(S.context.current().key==q[2] and S.essentialModel().page==4);mockDrain(60000);assert(S.results and not S.busy)
end
assert(d.target.armor==4100);d.target=own;S.encounter.normalize(d);S.changed()
-- Size of the windows, for this one and the small ones.
press("Affichage")
for _,q in ipairs({{"80 %",.8},{"110 %",1.1},{"100 %",1}}) do press(q[1]);assert(d.windowScale==q[2]) end
press("Calcul")
press("1000");assert(d.iterations==1000);press("500");assert(d.iterations==500);press("200");assert(d.iterations==200)
assert(d.goalsAuto==false);press("Chercher où trouver mieux");assert(d.goalsAuto==true);press("Chercher où trouver mieux");assert(d.goalsAuto==false)
press("Douce");assert(d.budget==3);press("Rapide");assert(d.budget==8);press("Normale");assert(d.budget==5)
-- Every advanced tab opens from here for a visit, then the main window comes back.
local reached={}
local function visit(menu,title,label)
 press("Réglages");press(menu)
 for _,q in ipairs(row(title).options) do if q.label==label then q.run() end end
 S.Draw();mockDrain(200000);assert(not S.lastDrawError and D.visiting() and not S.essentialModel() and seen("Préparation"),label)
 reached[S.tab]=true;D.back();S.Draw();assert(S.essentialModel().page==4 and not D.visiting())
end
visit("Mon combat","Boss, cibles et durée","Ouvrir");visit("Mon combat","Préparation","Ouvrir");visit("Mon combat","Talents","Ouvrir")
visit("Mode expert","Résultats","Dégâts");visit("Mode expert","Résultats","Bilan");visit("Mode expert","Personnage","Talents")
visit("Mode expert","Personnage","Préparation");visit("Mode expert","Modèles","Modèles");visit("Mode expert","Modèles","Tenue");visit("Mode expert","Recherche avancée","Ouvrir")
for _,t in ipairs({2,3,4,5,6,8,9}) do assert(reached[t],"tab "..t) end
press("Équipement");mockDrain(60000);local id=S.essentialModel().selected.id
press("Tous les chiffres");assert(S.tab==7 and D.visiting() and S.loot.pick.id==id);D.back();S.Draw()
-- Leaving the settings never leaves them open behind another page.
press("Réglages");press("Objectifs");assert(S.essentialModel().page==2)
press("Réglages");SlashCmdList.DELTASIM("sacs");assert(S.essentialModel().page==1)
-- The window opens again where it was closed.
press("Réglages");S.frame:Hide();SlashCmdList.DELTASIM("");mockDrain(60000);assert(S.essentialModel().page==4)
press("Mode expert");press("Passer en expert");assert(D.current()=="expert" and seen("Préparation"))
D.back();assert(S.essentialModel().page==4)
'''

def settings():
    vm=session()
    run(vm,ROGUE_LOGIN+SETTINGS)
    for i in range(1,6):
        run(vm,'DeltaSim.essential.navigate(4);DeltaSim.essential.settings=%d'%i)
        checked_layout(vm,"settings %d"%i)
    vm=session("HUNTER")
    vm.globals().useEP=False
    run(vm,CLASS_LOGIN+'''
local S=DeltaSim
SlashCmdList.DELTASIM("essentiel");mockDrain(60000)
press("Réglages");press("Calcul");assert(seen("Méthode") and not S.ep)
press("EP");assert(S.ep and S.essentialModel().page==4 and not seen("Combats simulés"))
press("Mon combat");assert(seen("Comparaison par points") and not seen("Solo"))
press("Calcul");press("DPS");mockDrain(60000);assert(not S.ep and seen("Combats simulés"))
''')
    checked_layout(vm,"hunter settings")
    print("Settings: every switch, fight, size, precision and method, nine tabs reachable, nothing left open OK")

def immediate_client():
    """The answer to an item request arrives inside the scan of the bags. The comparisons must go on."""
    vm=session(first=True)
    run(vm,'''
local asked=0
C_Item=C_Item or {}
C_Item.RequestLoadItemDataByID=function(id) asked=asked+1;assert(asked<200,"request loop");mockEvent("ITEM_DATA_LOAD_RESULT",id,true) end
mockBags[0]={mockItem(17068),mockItem(8250),mockItem(15603),mockItem(12590)}
mockEvent("ADDON_LOADED","DeltaSim");DeltaSimDB.talentString=DeltaSimPresets[3].code
mockEvent("PLAYER_ENTERING_WORLD");mockDrain(60000)
local A=DeltaSim.auto
assert(asked>0 and not A.lastError,A.lastError);assert(A.total==4 and A.done==A.total,A.done.."/"..A.total)
''')
    print("Item data answered inside the scan: no loop, no lost comparison OK")

def front_page():
    """From the login on: "the best" is only written once every piece of the bags is settled."""
    vm=session(first=True)
    run(vm,ROGUE_LOGIN.replace("mockDrain(60000)","")+'''
local S=DeltaSim
SlashCmdList.DELTASIM("")
local states,last={},nil
for i=1,20000 do
 advance()
 if i<30 or i%25==0 then
  S.Draw();assert(not S.lastDrawError,S.lastDrawError)
  local v=S.essentialModel()
  local open=0
  for _,item in ipairs(S.loot.bags) do local s=S.verdict.current(item).status;if s=="pending" or s=="stopped" then open=open+1 end end
  local title=v.sub:gsub("%. Clique.*$","."):gsub("^%d+ pièces? encore à comparer","N encore à comparer")
  if not S.loot.scanned then assert(title=="Je regarde ce que contiennent tes sacs.",title) end
  if open>0 then assert(not title:find("Tu portes déjà le meilleur",1,true) and not title:find("Rien à comparer",1,true),title.." with "..open.." open") end
  if title~=last then states[#states+1]=title.." ("..open..")";last=title end
  if not S.busy and open==0 then break end
 end
end
assert(#states>=2 and states[1]=="N encore à comparer. (5)" and last=="1 pièce que tu possèdes est mieux.",table.concat(states," > "))
''')
    # Nothing better, nothing comparable, comparisons switched off, talents missing.
    for bags,before,title in (("mockItem(8250)","","Tu portes déjà le meilleur"),("","","Rien à comparer"),
            ("mockItem(8250),mockItem(17068)","DeltaSimDB.lootAuto=false;","Comparaison automatique coupée"),
            ("mockItem(8250)","NEEDS=true","Choisis tes talents ou charge un modèle.")):
        vm=session(first=True)
        run(vm,'mockBags[0]={%s};mockEvent("ADDON_LOADED","DeltaSim");DeltaSimDB.talentString=DeltaSimPresets[3].code;%s mockEvent("PLAYER_ENTERING_WORLD");mockDrain(60000);SlashCmdList.DELTASIM("");mockDrain(60000)'%(bags,before))
        run(vm,'if NEEDS then DeltaSim.sheet.talents={};DeltaSim.sheet.needsTalents=true;DeltaSim.changed() end;DeltaSim.Draw();assert(not DeltaSim.lastDrawError,DeltaSim.lastDrawError);assert(seen("%s"),"%s")'%(title,title))
        checked_layout(vm,title)
    print("Front page: no conclusion before the last comparison, and a way forward when there is nothing to show OK")

def contexts():
    vm=session()
    run(vm,ROGUE_LOGIN+CONTEXTS)
    for token in ("HUNTER","PALADIN"):
        vm=session(token)
        vm.globals().useEP=True
        run(vm,CLASS_LOGIN+'''
local S=DeltaSim
SlashCmdList.DELTASIM("essentiel");mockDrain(60000)
assert(S.ep and S.context.current()==nil and not S.context.apply("raid") and not S.context.cycle())
local v=assert(S.essentialModel())
assert(v.unit=="EP" and v.value==S.profile().score and not v.contexts and v.subtitle:find(S.ep.profile().name,1,true) and seen("EP avec ta tenue"))
local d=DeltaSimProfiles.copy(DeltaSimDB.target)
SlashCmdList.DELTASIM("contexte raid")
assert(S.same(d,DeltaSimDB.target))
GameTooltip:hover(mockBags[0][1]);mockDrain(60000)
local body=GameTooltip:body()
assert(body:find(" EP",1,true) and body:find("sans combat simulé",1,true) and not body:find("DPS",1,true) and not body:find("±",1,true) and not body:find("combats",1,true),body)
function IsShiftKeyDown()return true end
mockEvent("MODIFIER_STATE_CHANGED","LSHIFT",1)
body=GameTooltip:body()
assert(not body:find("±",1,true) and not body:find("combats",1,true) and body:find("Statistiques seules",1,true),body)
function IsShiftKeyDown()return false end
GameTooltip:Hide()
S.essential.navigate(1);mockDrain(60000);S.Draw()
v=S.essentialModel()
assert(#v.items>0 and not S.lastDrawError)
for _,e in ipairs(v.items) do
 for _,row in ipairs(e.rows) do assert(row.unit=="EP" and row.margin==nil and row.samples==nil and row.method=="score") end
end
for _,c in ipairs(S.layout()) do assert(not (c.text or ""):find("DPS",1,true) and not (c.text or ""):find("combats",1,true),c.text) end
''')
        checked_layout(vm,token+" EP")
    print("Contexts: classification, lossless cycle, preparation untouched, scenario parity, score without a fight OK")

def examples():
    vm=session()
    run(vm,ROGUE_LOGIN)
    vm.globals().examples=vm.execute(ui.read("tests/verdict_examples.lua"),name="tests/verdict_examples.lua")
    vm.execute(ui.read("tests/verdict_contract.lua"),name="tests/verdict_contract.lua")
    checked_layout(vm,"verdict examples")

if __name__=="__main__":
    if "--make-save" in sys.argv:
        make_save()
        raise SystemExit
    import parallel
    parallel.run("display",[("same_result",(t,ep)) for t,ep in (("ROGUE",False),("HUNTER",False),("HUNTER",True),("PALADIN",False),("PALADIN",True))]+
        [(name,()) for name in ("installs","legacy_save","round_trip","change_during_calculation","navigation","front_page","immediate_client","settings","contexts","examples")])
    print("F4 display, context, controller and verdict contract OK")
